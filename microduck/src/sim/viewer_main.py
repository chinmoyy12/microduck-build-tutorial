# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright 2026 Marc Duclusaud

"""Kinematic viewer entry point — never deployed to the robot.

Usage:
    uv run --group sim src/sim/viewer_main.py --hz 25
    make viewer
"""

import argparse
from pathlib import Path

from input.keyboard_input import KeyboardInputSource
from moves.rotate_head import RotateHeadMove
from scheduler import Scheduler
from sim.kinematic_controller import KinematicViewerController

STOP_FLAG = Path("/tmp/microduck_scheduler.stop")


def main() -> None:
    parser = argparse.ArgumentParser(description="Show the duck model without physics. Press h to turn the head.")
    parser.add_argument("--hz", type=float, default=50.0, metavar="FREQ", help="Scheduler frequency in Hz (default: 50)")
    args = parser.parse_args()

    scheduler = Scheduler(
        frequency_hz=args.hz,
        controller=KinematicViewerController(lambda: STOP_FLAG.write_text("stop\n", encoding="ascii")),
        input_source=KeyboardInputSource(move_keys={"h": "head"}),
        moves={"head": RotateHeadMove()},
    )
    scheduler.run()


if __name__ == "__main__":
    main()
