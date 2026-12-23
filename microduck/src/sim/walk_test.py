# SPDX-License-Identifier: GPL-3.0-or-later

"""Headless walking test: no robot, window or GPU needed.

Runs the same observer and walking policy as the real robot against the MuJoCo duck model,
then checks that it stays upright, moves in the commanded direction and stays below the
overcurrent cut-off. The "speed" column shows how much of the commanded speed it reaches; it is
reported, not judged, because it depends on how the policy was trained.

Usage:
    make sim-test
    PYTHONPATH=src uv run --group sim src/sim/walk_test.py --vin 6.0 --video walk.gif
"""

import argparse
import math
import sys

import mujoco
import numpy as np

from constants import BAM_VIN, MOTOR_TO_ID, OVERCURRENT_CUTOFF_A
from imu_reader import quat_apply_inverse
from input.input_source import UserInput
from moves.move import MotorCommand, MoveState
from moves.walk import WalkMove
from observer import Observation, Observer
from sim.mujoco_controller import TRUNK_BODY, MuJoCoController

DT = 0.02
SETTLE_S = 2.0
# name: (vx m/s, vy m/s, vtheta rad/s)
SCENARIOS = {
    "stand": (0.0, 0.0, 0.0),
    "forward": (0.25, 0.0, 0.0),
    "backward": (-0.25, 0.0, 0.0),
    "left": (0.0, 0.15, 0.0),
    "right": (0.0, -0.15, 0.0),
    "turn left": (0.0, 0.0, 0.75),
    "turn right": (0.0, 0.0, -0.75),
}


def run(cmd, seconds, vin, push=0.0, frames=None, renderer=None, camera=None):
    ctrl = MuJoCoController(
        headless=True, vin=vin, delay_act_steps=3, delay_vel_ticks=1, delay_gyro_ticks=1, delay_quat_ticks=1
    )
    observer = Observer(ctrl)
    walk = WalkMove(controller=ctrl)
    walk.state = MoveState.STARTING
    vx, vy, wz = cmd
    vel, current, min_up = [], [], 1.0
    trunk = mujoco.mj_name2id(ctrl.model, mujoco.mjtObj.mjOBJ_BODY, TRUNK_BODY)

    for tick in range(int((SETTLE_S + seconds) / DT)):
        t = tick * DT
        state = observer.read_state(DT)
        state.time_s = t
        moving = t >= SETTLE_S
        user = UserInput(velocity={"vx": vx, "vy": vy, "vtheta": wz} if moving else {"vx": 0.0, "vy": 0.0, "vtheta": 0.0})
        obs = Observation(robot_state=state, user_input=user)
        command = MotorCommand()
        if walk.state == MoveState.STARTING:
            walk.on_start(obs, command)
        else:
            walk.step(obs, command)
        if push and moving and tick % 100 == 0:
            ctrl.data.qvel[1] += push * (1 if tick % 200 else -1)
        ctrl.sync_write_goal_position([MOTOR_TO_ID[n] for n in command.target_angles], list(command.target_angles.values()))

        quat = [float(v) for v in ctrl.data.qpos[3:7]]
        min_up = min(min_up, quat_apply_inverse(quat, [0.0, 0.0, 1.0])[2])
        current.append(sum(abs(c) for c in ctrl.sync_read_present_current(list(MOTOR_TO_ID.values()))))
        if t >= SETTLE_S + 1.0:
            w, x, y, z = quat
            yaw = math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))
            wx, wy = ctrl.data.qvel[0:2]
            vel.append((wx * math.cos(yaw) + wy * math.sin(yaw), -wx * math.sin(yaw) + wy * math.cos(yaw), ctrl.data.qvel[5]))
        if renderer is not None and tick % 2 == 0:
            camera.lookat[:] = ctrl.data.xpos[trunk]
            camera.lookat[2] = 0.09
            renderer.update_scene(ctrl.data, camera)
            frames.append(renderer.render().copy())
        if min_up < 0.5:
            break
    mean = np.mean(vel, axis=0) if vel else np.zeros(3)
    return {"fell": min_up < 0.5, "tilt": math.degrees(math.acos(max(-1.0, min(1.0, min_up)))), "vel": mean,
            "amps_mean": float(np.mean(current)), "amps_max": float(np.max(current))}


def speed_ratio(cmd, vel) -> float | None:
    """Measured speed divided by commanded speed along the commanded axis (None when standing)."""
    ratios = [v / c for c, v in zip(cmd, vel) if c]
    return min(ratios) if ratios else None


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--seconds", type=float, default=10.0, help="Walking time per test")
    p.add_argument("--vin", type=float, default=BAM_VIN, help="Battery voltage in the motor model")
    p.add_argument("--push", type=float, default=0.0, help="Sideways push every 2 s, in m/s")
    p.add_argument("--video", help="Also save a forward walk as an animated GIF (needs Pillow)")
    args = p.parse_args()

    print(f"Motor supply {args.vin:.1f} V, push {args.push:.2f} m/s, {args.seconds:.0f} s per test")
    print(f"{'test':<11} {'command':>19} {'measured':>21} {'max tilt':>9} {'avg/max A':>11} {'speed':>6}  result")
    failed = 0
    for name, cmd in SCENARIOS.items():
        r = run(cmd, args.seconds, args.vin, args.push)
        ratio = speed_ratio(cmd, r["vel"])
        moved = abs(r["vel"][0]) < 0.05 and abs(r["vel"][1]) < 0.05 if ratio is None else ratio > 0.1
        ok = not r["fell"] and moved and r["amps_max"] < OVERCURRENT_CUTOFF_A
        failed += not ok
        c = " ".join(f"{v:+.2f}" for v in cmd)
        v = " ".join(f"{x:+.2f}" for x in r["vel"])
        print(f"{name:<11} {c:>19} {v:>21} {r['tilt']:>8.1f}° {r['amps_mean']:>5.1f}/{r['amps_max']:<5.1f} "
              f"{'-' if ratio is None else format(ratio, '.0%'):>6}  "
              f"{'PASS' if ok else 'FELL' if r['fell'] else 'FAIL'}")

    if args.video:
        from PIL import Image

        model = MuJoCoController(headless=True).model
        cam = mujoco.MjvCamera()
        cam.distance, cam.azimuth, cam.elevation = 0.55, 125, -12
        frames: list = []
        with mujoco.Renderer(model, 360, 480) as renderer:
            run((0.25, 0.0, 0.0), 6.0, args.vin, 0.0, frames, renderer, cam)
        images = [Image.fromarray(f).quantize(96) for f in frames[40:]]
        images[0].save(args.video, save_all=True, append_images=images[1:], duration=40, loop=0)
        print(f"Saved {args.video}")

    print("All walking tests passed." if not failed else f"{failed} walking test(s) failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
