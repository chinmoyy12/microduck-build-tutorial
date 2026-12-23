# SPDX-License-Identifier: GPL-3.0-or-later

"""Physics-free viewer controller: joints go exactly where they are commanded."""

import time

import mujoco
import mujoco.viewer

from constants import ID_TO_MOTOR, KP_DEFAULT, NEUTRAL_POSE
from sim.mujoco_controller import DUCK_MJCF_PATH, START_HEIGHT_M, body_quat_to_imu


class KinematicViewerController:
    """Shows the duck model in a MuJoCo window without simulating forces."""

    def __init__(self, stop_requested, headless: bool = False) -> None:
        self._model = mujoco.MjModel.from_xml_path(str(DUCK_MJCF_PATH))
        self._data = mujoco.MjData(self._model)
        self._stop_requested = stop_requested
        self._angles = dict(NEUTRAL_POSE)
        self._viewer = None if headless else mujoco.viewer.launch_passive(self._model, self._data)
        self._show()

    def _show(self) -> None:
        self._data.qpos[2] = START_HEIGHT_M
        for name, angle in self._angles.items():
            self._data.joint(name).qpos[0] = angle
        mujoco.mj_forward(self._model, self._data)
        if self._viewer is not None:
            if not self._viewer.is_running():
                self._stop_requested()
                return
            self._viewer.sync()

    def shutdown(self) -> None:
        if self._viewer is not None:
            self._viewer.close()
            time.sleep(0.5)  # let the viewer thread finish, or Python can crash on exit
            self._viewer = None

    def sync_write_goal_position(self, ids: list[int], positions: list[float]) -> None:
        for motor_id, pos in zip(ids, positions):
            self._angles[ID_TO_MOTOR[motor_id]] = pos
        self._show()

    def sync_read_present_position(self, ids: list[int]) -> list[float]:
        return [self._angles[ID_TO_MOTOR[i]] for i in ids]

    def sync_read_present_velocity(self, ids: list[int]) -> list[float]:
        return [0.0] * len(ids)

    def sync_read_present_current(self, ids: list[int]) -> list[float]:
        return [0.0] * len(ids)

    def sync_read_present_input_voltage(self, ids: list[int]) -> list[float]:
        return [60.0] * len(ids)

    def sync_read_kp(self, ids: list[int]) -> list[int]:
        return [KP_DEFAULT] * len(ids)

    def sync_write_kp(self, ids: list[int], gains: list[int]) -> None:
        pass

    def sync_write_torque_enable(self, ids: list[int], values: list[bool]) -> None:
        pass

    def sync_write_status_return_level(self, ids: list[int], levels: list[int]) -> None:
        pass

    def read_acc(self) -> tuple[float, float, float]:
        return 0.0, 0.0, 1.0

    def read_gyro(self) -> tuple[float, float, float]:
        return 0.0, 0.0, 0.0

    def read_quat(self, dt: float) -> tuple[float, float, float, float]:
        return body_quat_to_imu((1.0, 0.0, 0.0, 0.0))
