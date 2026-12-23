# Microduck deployment code

Code that runs on the robot's Raspberry Pi Zero 2 W: it reads the IMU and the gamepad or keyboard, drives the 14 Dynamixel servos and runs the ONNX walking policy.

Start with the [main README](../README.md) for wiring, servo IDs, flashing and first run. Then, from this directory on your computer:

```bash
make sync    # copy the code to the Pi
make run     # copy the code and start the control loop
make stop    # stop the control loop
make sim-test  # test walking in simulation, no robot needed
```

The Makefile connects to the SSH host `microduck`. The prebuilt image uses the login `user`, so add this to `~/.ssh/config`:

```text
Host microduck
    HostName microduck.local
    User user
```

`src/model/` holds the model of the Microban humanoid that this code derives from, not the duck. The duck model is in [`../mjlab_microduck/src/mjlab_microduck/robot/`](../mjlab_microduck/src/mjlab_microduck/robot/).

## License

GPL-3.0, Copyright (c) 2026 Marc Duclusaud. Derived from [Microban](https://github.com/Rhoban/microban). See [LICENSE](LICENSE).
