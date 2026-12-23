# Microduck Build Tutorial (English Edition)

Build a small 3D-printed duck robot that walks using a reinforcement learning policy, running on a Raspberry Pi Zero 2 W.

> **Origin:** this is an English edition of [AI-FanGe/Microduck-build-tutorial](https://github.com/AI-FanGe/Microduck-build-tutorial). The robot setup, code and media are the work of the original authors; see [Credits](#credits) and [What changed in this edition](#what-changed-in-this-edition).


<p align="center">
  <img src="docs/assets/cad-exploded.gif" alt="Microduck exploded view" width="560">
</p>
<p align="center">
  <img src="docs/assets/real-robot.gif" alt="Microduck human-robot interaction" width="560">
</p>
<p align="center">
  <img src="docs/assets/real-walk.gif" alt="Microduck walking" width="560">
</p>

**Contents:** [Parts](#bom) · [3D printing](#3d-printing) · [Cost](#cost-and-where-to-buy) · [**Assembly guide**](docs/ASSEMBLY.md) · [Servo IDs](#servo-ids) · [Wiring](#wiring) · [Flash the image](#using-microduckimgxz) · [First run](#first-run) · [Gamepad](#gamepad-mode) · [Simulation](#simulation) · [Training](#training) · [Troubleshooting](#troubleshooting) · [Questions](#common-questions) · [Safety](#safety-notes) · [License](#license)

Video tutorial (by the original author): https://www.youtube.com/watch?v=Vep8AjoCnEM

Microduck is a compact biped robot project. This repository presents one practical hardware and software setup for running an ONNX reinforcement learning walking policy on real Dynamixel XL330 servos.

The project contains two main parts:

- `microduck/`: deployment code for the Raspberry Pi Zero 2 W. It reads the IMU, reads keyboard or gamepad commands, drives Dynamixel servos, and loads the ONNX walking policy.
- `mjlab_microduck/`: reinforcement learning training environment based on MuJoCo/MjLab. It is used to train and export `walk.onnx`.

This README covers the full first-time workflow: hardware, wiring, flashing `microduck.img.xz`, Wi-Fi setup, first SSH login, first run, day-to-day usage, and rebuilding a release image.

## Credits

- [AI-FanGe](https://github.com/AI-FanGe/Microduck-build-tutorial): original author of this build tutorial, prebuilt image, print file and media.
- [Microban](https://github.com/Rhoban/microban) by Marc Duclusaud (Rhoban team): the deployment and training code here derives from it. Some files and `microduck/CITATION.cff` call it "Microduck" because the tutorial author renamed it.
- [Microduck](https://github.com/pollen-robotics/microduck) by Pollen Robotics: the duck robot this build is based on.

## Project Status

The current release image includes:

- Raspberry Pi OS Lite 64-bit.
- Hostname `microduck`.
- Default user `user`.
- Deployment directory `~/microduck`.
- Python virtual environment `~/microduck/.venv`.
- Walking model `~/microduck/src/agents/walk.onnx`.
- Headless gamepad service `microduck-gamepad.service`, so the walking controller can be started from a gamepad after boot.

Current prebuilt image (733 MB, hosted on the original project's release page):

- [microduck.img.xz](https://github.com/AI-FanGe/Microduck-build-tutorial/releases/download/image.v1/microduck.img.xz)

SHA256:

```text
096885dc32fb5b1db2ad69ba6bea868d8ab988f2b47c0d884eb63ba0dfdcb5c4
```

The image contains an older copy of the code. After the first boot, run `make sync` from `microduck/` to update it.

## BOM

The following is the main bill of materials for building one Microduck. Prices vary by region, supplier, and quantity, so treat them as estimates.

| Category | Part | Qty | Notes |
| :--- | :--- | :---: | :--- |
| Main controller | Raspberry Pi Zero 2 W | 1 | Runs the control program, Bluetooth gamepad, Wi-Fi, and SSH. |
| Servo controller | ROBOTIS OpenRB-150 | 1 | Connected to the Raspberry Pi over USB. It communicates with the XL330 servo bus. The code first looks for `/dev/serial/by-id/usb-ROBOTIS_OpenRB-150_*`. |
| Servos | Dynamixel XL330-M288-T | 14 | The current walking code uses 14 servos: 10 for the legs and 4 for the head/neck. An optional mouth servo can use ID 15, but the walking policy does not depend on it. |
| Battery | Ready-made 6V rechargeable battery | 1 | This hardware setup uses a ready-made 6V battery pack, not a custom two-cell pack. Motors draw about 2 to 3 A while walking with peaks near 5 A in simulation. Measure the pack fully charged: the XL330 is rated for 6.0V at most. |
| Switch | Power switch | 1 | Main power switch for the robot. |
| Storage | 16GB or larger microSD card | 1 | Use a reliable new card. The image expands the filesystem on first boot. |
| IMU | BNO080/BNO085/BNO086 module | 1 | Read over I2C. The code auto-detects common BNO08x addresses. |
| Mechanical parts | 3D-printed parts | 65 | Print from `microduck-3d-print.3mf`. See [3D Printing](#3d-printing). PLA is recommended. |
| Screws | M2 self-tapping screws | 0 | Included with the servos: 84 M2x6 and 140 M2x8 for 128 screw holes. |
| Screws | M2.5 screws | 4 | Raspberry Pi mounting. |
| Bearings | 22 x 16 x 4 mm | 11 | Printable: the print file includes 18. |
| Bearings | 15 x 10 x 3 mm | 3 | Printable: the print file includes 2, so print one more. |
| Cables | Dynamixel 3-pin cables | 2 spares | The 14 you need (5 per leg, 4 for the neck and head) come with the servos. |
| Cables | USB cable, power wire, power connectors | 1 set | Raspberry Pi to OpenRB-150, battery, switch and 5V regulator. |
| Setup tools (optional) | Dynamixel U2D2 + U2D2 Power Hub | 1 set | Used to configure servo IDs, baud rate, and parameters. One set can be shared across multiple robots. |

Recommended extras:

- Spare XL330 servos, spare 6V battery, power wires, and Dynamixel cables.
- JST-EH terminals, crimping tool, heat-shrink tubing, and hot glue.
- A multimeter for checking polarity and battery voltage.

## Cost and Where to Buy

The servos are most of the cost. The original author estimated about 5,000 RMB for a complete robot. These are example prices in India, checked on 23 December 2026. Prices and stock change, so check before ordering.

| Part | Qty | Price each | Total | Example shop |
| :--- | :---: | ---: | ---: | :--- |
| XL330-M288-T servo | 14 | ₹3,659 | ₹51,226 | [MG Super Labs](https://mgsl.in/products/dynamixel-xl330-m288-t) (out of stock when checked) |
| OpenRB-150 | 1 | ₹3,809 | ₹3,809 | [MG Super Labs](https://mgsl.in/products/robt9020183000) |
| BNO085 module | 1 | ₹2,039 | ₹2,039 | [Robocraze](https://robocraze.com/products/bno085-9-dof-orientation-imu-sensor-fusion-nano-breakout-board), or [Robu](https://robu.in/product/bno085-sensor-module/) at ₹2,329 |
| Raspberry Pi Zero 2 W | 1 | ₹2,210 | ₹2,210 | [Partsly](https://partsly.in/product/rc-3538-raspberry-pi-zero-2-w) (restock or inquiry when checked) |
| **Main parts** | | | **₹59,284** | |

The total leaves out the battery, 5V regulator, microSD card, switch, wiring, filament and shipping. A U2D2 is optional: the OpenRB-150 can connect the servos to Dynamixel Wizard over USB.

Ways to spend less or risk less:

- Run the [simulation](#simulation) first. It is free.
- Compare the price at [robotis.us](https://robotis.us), where the same servo has been listed at $27.49, and add shipping and import duty.
- Buy one servo and print one leg first, to check that the parts fit before ordering the rest.

## 3D Printing

All printable parts are in [`microduck-3d-print.3mf`](microduck-3d-print.3mf), already laid out on five plates. Open it in Bambu Studio, or in another slicer that reads 3MF project files.

| Plate | Contents | Objects | Preview |
| :---: | :--- | :---: | :---: |
| 1 | Yellow duck bill and foot parts | 4 | <img src="docs/assets/print-plates/plate_1.png" alt="Print plate 1: Yellow duck bill and foot parts" width="180"> |
| 2 | White outer shells | 5 | <img src="docs/assets/print-plates/plate_2.png" alt="Print plate 2: White outer shells" width="180"> |
| 3 | Grey structural parts | 19 | <img src="docs/assets/print-plates/plate_3.png" alt="Print plate 3: Grey structural parts" width="180"> |
| 4 | Structural parts, servo horns, bearings | 34 | <img src="docs/assets/print-plates/plate_4.png" alt="Print plate 4: Structural parts, servo horns, bearings" width="180"> |
| 5 | Pale yellow eyepiece and foot soles | 3 | <img src="docs/assets/print-plates/plate_5.png" alt="Print plate 5: Pale yellow eyepiece and foot soles" width="180"> |

Most parts have meaningless names in the file. The [assembly guide](docs/ASSEMBLY.md#printed-parts) lists what each one is.

Settings saved in the file: Bambu Lab P1S, 0.4 mm nozzle, PLA, 0.2 mm layers, 15% infill, supports enabled, textured PEI plate. If you use another printer, select it in your slicer and check the layout and supports before printing.

## Servo IDs

The deployment code expects the following ID mapping. Configure every servo with Dynamixel Wizard before the first run.

| ID | Name | Position |
| :---: | :--- | :--- |
| 1 | `right_ankle` | Right ankle |
| 2 | `right_knee` | Right knee |
| 3 | `right_hip_pitch` | Right hip pitch |
| 4 | `right_hip_roll` | Right hip roll |
| 5 | `right_hip_yaw` | Right hip yaw |
| 6 | `left_ankle` | Left ankle |
| 7 | `left_knee` | Left knee |
| 8 | `left_hip_pitch` | Left hip pitch |
| 9 | `left_hip_roll` | Left hip roll |
| 10 | `left_hip_yaw` | Left hip yaw |
| 11 | `head_pitch` | Head pitch |
| 12 | `neck_pitch` | Neck pitch |
| 13 | `head_yaw` | Head yaw |
| 14 | `head_roll` | Head roll |
| 15 | `mouth` | Optional mouth servo, not used by the current walking policy |

Recommended Dynamixel Wizard settings:

- Protocol: `2.0`
- Baud Rate: `1Mbps`
- Return Delay Time: `0`
- PWM Slope: `255`
- Shutdown: remove the input-voltage-error trigger to avoid unwanted shutdowns during battery voltage dips

## Wiring

### Power Wiring

The power path is:

```mermaid
flowchart LR
    BAT[Ready-made 6V rechargeable battery] --> SW[Power switch]
    SW --> OPENRB[OpenRB-150 power input]
    OPENRB --> BUS[XL330 servo bus]
    PI[Raspberry Pi Zero 2 W] -->|USB data cable| OPENRB
    BAT --> REG[5V regulator / USB power]
    REG --> PI
```

Checklist:

- Check polarity with a multimeter before powering on.
- This setup uses a ready-made 6V rechargeable battery. It does not require a custom two-cell battery pack, BMS, or 2S charger board.
- OpenRB-150 handles XL330 servo communication. The Raspberry Pi connects to it over USB.
- The Raspberry Pi needs stable 5V power. The servos/OpenRB-150 are powered from the 6V battery side. Grounds must be common. Follow your actual regulator and OpenRB-150 wiring.
- Insulate solder joints with heat-shrink tubing or hot glue to prevent shorts.

### Servo Bus

XL330 servos use a 3-pin daisy-chain bus. The OpenRB-150 output can be split into the right leg, left leg, and head/neck chains.

```mermaid
flowchart TD
    OPENRB[OpenRB-150 Dynamixel Port]
    OPENRB --> SPLIT[Splitter]
    SPLIT --> R5[Right leg chain: ID 5 -> 4 -> 3 -> 2 -> 1]
    SPLIT --> L10[Left leg chain: ID 10 -> 9 -> 8 -> 7 -> 6]
    SPLIT --> H12[Head/neck chain: ID 12 -> 11 -> 13 -> 14]
```

Notes:

- The OpenRB-150 has four servo ports, so you can plug each chain into its own port instead of using a splitter.
- The physical cable order can follow the mechanical layout, but the servo IDs must match the table above.
- If the bus has communication errors, first check that the OpenRB-150 enumerates correctly, then check battery voltage, ground, cable order, and servo IDs.
- Normally the code automatically selects the OpenRB-150 USB serial port. If not found, it falls back to `/dev/ttyACM0`, `/dev/serial0`, `/dev/ttyAMA0`, or `/dev/ttyS0`.

### IMU Wiring

The BNO08x module uses I2C:

| IMU Pin | Raspberry Pi / Hat |
| :--- | :--- |
| `VIN` / `3V3` | 3.3V, depending on the module label |
| `GND` | GND |
| `SDA` | GPIO2 / I2C SDA |
| `SCL` | GPIO3 / I2C SCL |

The software uses I2C bus `1` by default and auto-detects common BNO08x addresses. The mounting orientation is configured by `IMU_MOUNT_QUAT`, which is already matched to the current walking model.

## Using `microduck.img.xz`

### 1. Verify the Image

After downloading or copying the image, verify it:

```bash
sha256sum microduck.img.xz
```

The result should match the SHA256 listed under [Project Status](#project-status).

### 2. Flash the SD Card

Raspberry Pi Imager is recommended:

1. Insert the microSD card.
2. Open Raspberry Pi Imager.
3. Select `Choose Device` -> `Raspberry Pi Zero 2 W`.
4. Select `Choose OS` -> `Use custom`, then choose `microduck.img.xz`.
5. Select `Choose Storage`, then choose the target microSD card.
6. If asked whether to apply OS customization settings, choose `No`.
7. Click `Write` and wait for writing and verification to complete.

You can also flash from the Linux command line. Be very careful with the device name:

```bash
lsblk
xzcat microduck.img.xz | sudo dd of=/dev/sdX bs=4M status=progress conv=fsync
```

Replace `/dev/sdX` with your SD card device. Do not write to your computer's internal disk.

### 3. Initialize Wi-Fi

Use either method. The Raspberry Pi Zero 2 W only supports 2.4GHz Wi-Fi. Do not use a 5GHz-only network.

#### Method 1: Edit the SD card on a computer

After flashing, unplug and reinsert the SD card. Ubuntu usually mounts two partitions:

- `bootfs`: boot partition, where Wi-Fi can be configured.
- `rootfs`: root filesystem, usually no manual edits are needed.

Edit:

```bash
sudo nano /media/$USER/bootfs/network-config
```

The file looks like this:

```yaml
network:
  version: 2
  ethernets:
    eth0:
      dhcp4: true
      dhcp6: true
      optional: true
  wifis:
    wlan0:
      dhcp4: true
      regulatory-domain: "<YOUR_COUNTRY_CODE>"
      access-points:
        "<YOUR_WIFI_NAME>":
          password: "<YOUR_WIFI_PASSWORD>"
      optional: true
```

Replace:

- `<YOUR_COUNTRY_CODE>`: two-letter country code, such as `CN`, `US`, `GB`, or `FR`.
- `<YOUR_WIFI_NAME>`: Wi-Fi name.
- `<YOUR_WIFI_PASSWORD>`: Wi-Fi password.

Multiple Wi-Fi networks can be configured:

```yaml
      access-points:
        "HomeWifi":
          password: "home-password"
        "PhoneHotspot":
          password: "hotspot-password"
```

Save the file, safely eject the SD card, insert it into the robot, and power on.

#### Method 2: HDMI and keyboard, then nmcli on the Pi

After flashing, insert the SD card into the Pi and connect a mini HDMI display plus a USB keyboard (the Zero needs a USB OTG adapter). The image is Raspberry Pi OS Lite, so there is no desktop — only a terminal login.

The first boot expands the partition. Wait 1 to 3 minutes and do not power off. When the login prompt appears:

```text
username: user
password: password
```

The password is not echoed. Then scan, connect, and enable autoconnect:

```bash
nmcli device wifi list
sudo nmcli device wifi connect "YOUR_WIFI_NAME" password "YOUR_WIFI_PASSWORD"
sudo nmcli con mod "YOUR_WIFI_NAME" wifi.powersave disable
sudo nmcli con mod "YOUR_WIFI_NAME" connection.autoconnect yes
```

Check that it is connected and set to autoconnect:

```bash
nmcli -t -f NAME,TYPE,AUTOCONNECT,DEVICE connection show
hostname -I
```

`AUTOCONNECT` should be `yes`, and the Pi should have an IP address. After that, this Wi-Fi will connect automatically on every boot.

## First Boot

On first boot, the image will:

- Expand the filesystem to the full SD card.
- Regenerate SSH host keys.
- Read `network-config` and join Wi-Fi (method 1). If you use method 2, configure Wi-Fi with `nmcli` after the first boot.
- Start the background gamepad service.

Wait 1 to 3 minutes, then test from your computer:

```bash
ping microduck.local
```

If `.local` does not resolve, check your router's DHCP client list and use the Pi's IP address.

Default login:

```bash
ssh user@microduck.local
```

Default password:

```text
password
```

Change the password after the first login:

```bash
passwd
```

## First Run

### SSH Mode

Log in to the Pi from a computer. Use PowerShell on Windows, or a terminal on Linux / macOS:

```bash
ssh user@microduck.local
```

The default password is `password`. If SSH says `REMOTE HOST IDENTIFICATION HAS CHANGED`, clear the old host key and try again:

```bash
ssh-keygen -R microduck.local
```

After login, place the robot on a stable surface or hold it, then start the control program:

```bash
cd ~/microduck
PYTHONPATH=src .venv/bin/python src/main.py
```

On startup, the program will:

1. Enable servo torque.
2. Smoothly move to the neutral pose.
3. Read keyboard or gamepad input.
4. Load `src/agents/walk.onnx`.

Keyboard controls:

| Key | Action |
| :--- | :--- |
| `v` | Toggle walking |
| Up/down arrows | Forward/backward |
| Left/right arrows | Turn left/right |
| `x` | Zero velocity |
| `i` | Show/hide IMU status |
| `q` | Stop the control loop |

### Remote SSH

After the computer and the robot are on the same 2.4GHz Wi-Fi, run this in Windows PowerShell or a Linux / macOS terminal:

```bash
ssh user@microduck.local
```

Then:

```bash
cd ~/microduck
PYTHONPATH=src .venv/bin/python src/main.py
```

Stop with `q`. If the program is still running, open another SSH session:

```bash
ssh user@microduck.local
cd ~/microduck
PYTHONPATH=src .venv/bin/python src/stop.py
```

Safe shutdown:

```bash
ssh user@microduck.local
sudo shutdown -h now
```

Do not cut power directly. Shut the Pi down first, wait 10 to 15 seconds, then turn off the power switch.

## Gamepad Mode

### Pair a Bluetooth Gamepad

SSH into the Pi, then run:

```bash
bluetoothctl
```

Inside `bluetoothctl`:

```text
power on
agent on
scan on
pair XX:XX:XX:XX:XX:XX
trust XX:XX:XX:XX:XX:XX
connect XX:XX:XX:XX:XX:XX
scan off
quit
```

Replace `XX:XX:XX:XX:XX:XX` with the detected controller MAC address.

### Headless Operation

The image already enables the headless gamepad service. After boot:

| Action | Function |
| :--- | :--- |
| Hold `START` for 2 seconds | Start the control loop |
| `A` | Toggle walking |
| Left stick | Forward/backward and lateral velocity |
| Right stick left/right | Turning |
| `B` | Stop the control loop |
| Hold both triggers for 2 seconds | Safe shutdown |

When the gamepad is connected, the service disables Wi-Fi to improve 2.4GHz Bluetooth stability. Turn off the controller when you need SSH; Wi-Fi will be restored automatically.

## Common Commands

Run these from the `microduck/` directory on your development computer:

| Command | Description |
| :--- | :--- |
| `make sync` | Sync local deployment code to `~/microduck` on the Pi. |
| `make setup` | Sync code and run `uv sync --frozen` on the Pi. Use after dependency changes. |
| `make run` | Sync and start the control loop. |
| `make stop` | Stop the control loop. |
| `make shutdown` | Safely shut down the Pi. |
| `make imu` | Print IMU/gyro data. |
| `make sim-test` | Test the walking model in simulation. No robot needed. |
| `make sim` | Drive the simulated duck with the keyboard. |
| `make viewer` | Show the duck model without physics. |
| `make direction-check` | Compare each real joint with the model using sliders. |
| `make voltage` | Read servo voltage. |
| `make voltage ID=2` | Read voltage from a specific servo. |
| `make gamepad-headless-enable` | Install and enable the headless gamepad service. |
| `make gamepad-headless-disable` | Disable the headless gamepad service. |

## Updating the Model

The ONNX model exported from `mjlab_microduck/` should be placed at:

```bash
microduck/src/agents/walk.onnx
```

Then sync:

```bash
cd microduck
make sync
```

The next run will load the new `walk.onnx`.

## Simulation

You can test the walking model on your computer before buying anything. Install [uv](https://docs.astral.sh/uv/), then:

```bash
cd microduck
make sim-test    # automatic test, no window or graphics card needed
make sim         # interactive: press v to walk, arrow keys to steer
```

<p align="center">
  <img src="docs/assets/simulated-walk.gif" alt="Simulated Microduck walking forward" width="400">
</p>

The test runs the robot's own walking code on the duck model. In all 28 runs (seven movements in each of four conditions) the duck stayed upright and moved the right way:

| Condition | Forward | Backward | Sideways | Turning | Largest tilt |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 7.5 V | 83% | 70% | 18 to 27% | 50 to 54% | 6° |
| 6.0 V | 70% | 53% | 13 to 23% | 37 to 45% | 7° |
| 5.0 V | 74% | 40% | 12 to 15% | 29 to 42% | 8° |
| 7.5 V with sideways pushes | 84% | 69% | 17 to 28% | 55 to 57% | 15° |

The percentages show how much of the requested speed it reached. The included walking model is good at going forward, weak at stepping sideways, and curves slightly to the left. It cannot balance during the start-up pose, so hold the robot until walking is switched on. A simulation cannot catch assembly mistakes, loose screws or weak batteries.

## Training

The training environment is in [`mjlab_microduck/`](mjlab_microduck/README.md). It covers setup, training your own policy and exporting it to ONNX. Training needs an NVIDIA GPU; building and running the robot does not.

## Rebuilding a Release Image

After the Pi system, dependencies, services, and model have been tested, the SD card can be turned into a new `microduck.img.xz`.

Recommended workflow:

1. Test `make run` or headless gamepad mode on the real robot.
2. Shut down the Pi and insert the SD card into your computer.
3. Clone the full card to a local `.img` file.
4. Clean sensitive information only inside the cloned image:
   - Wi-Fi credentials.
   - SSH host keys.
   - User SSH keys.
   - `/etc/machine-id`.
   - cloud-init state.
   - shell history, logs, and apt cache.
5. Reset `bootfs/network-config` to placeholder values.
6. Verify that `~/microduck/src/agents/walk.onnx`, `.venv`, and `microduck-gamepad.service` exist.
7. Use PiShrink to create `microduck.img.xz`.
8. Compute SHA256 and record the checksum in the README or Release notes.

For the exact clean-up commands, see the Microban project's [SD card cloning guide](https://github.com/Rhoban/microban/blob/main/docs/dev/clone_sd.md). It was written for Microban, so adjust the names and paths.

## Directory Layout

```text
.
├── README.md
├── microduck-3d-print.3mf        # all printable parts, five plates
├── bno08x_calibrate_ui.py        # IMU check tool, runs on your computer
├── docs/ASSEMBLY.md              # step-by-step assembly guide
├── docs/assets/                  # images
├── scripts/                      # live IMU orientation viewer
├── microduck/                    # code that runs on the robot
│   ├── Makefile
│   ├── src/
│   │   ├── main.py
│   │   ├── agents/walk.onnx      # trained walking policy
│   │   ├── moves/walk.py
│   │   ├── sim/                  # simulator and walking test
│   │   └── model/                # Microban humanoid model, not the duck
│   └── systemd/                  # headless gamepad service
└── mjlab_microduck/              # reinforcement learning training
    └── src/mjlab_microduck/
        ├── agents/velocity.pt    # Microban humanoid checkpoint, not the duck
        ├── robot/                # duck simulation model and meshes
        └── tasks/
```

## Troubleshooting

### `microduck.local` Cannot Be Found

Wait 1 to 3 minutes first. If it still cannot be found:

- Make sure the Wi-Fi is 2.4GHz.
- Make sure the YAML indentation in `network-config` is unchanged (method 1).
- If you used method 2, run `nmcli device wifi list` and `hostname -I` on the Pi to confirm it joined 2.4GHz Wi-Fi and has an IP.
- Check the Pi's IP address in your router.
- Login with `ssh user@<IP>`.

### SSH Says Host Key Changed

The release image regenerates SSH host keys on first boot. If your computer previously connected to another card, clear the local entry:

```bash
ssh-keygen -R microduck.local
ssh-keygen -R <IP>
```

### Servos Do Not Move or Communication Fails

Check:

- Battery voltage.
- OpenRB-150, servo bus, Raspberry Pi power, and common ground.
- Servo IDs match the table above.
- Dynamixel baud rate is 1Mbps.
- OpenRB-150 USB serial port is detected.
- Cable order, splitters, and connector direction.

### SSH Disconnects When the Gamepad Connects

This is expected in headless mode. The service disables Wi-Fi when the gamepad is connected to improve Bluetooth stability. Turn off the controller and Wi-Fi will be restored.

### The Robot Falls Immediately

Hold the robot first, then check:

- Left/right leg servo IDs are not swapped.
- Knee offsets match the physical assembly.
- IMU mounting orientation is correct.
- `walk.onnx` matches the current hardware.

## Common Questions

**Can I use cheaper servos, such as Feetech or hobby servos?** Not without redoing the project. The code speaks the Dynamixel protocol, the printed parts fit the XL330, and the walking model was trained on how the XL330 behaves.

**Does it have a camera or vision?** No. The 3D model shows a camera behind the eyepiece, but there is no camera code here.

**Are editable CAD files available?** Not for the duck. This repository has STL meshes in `mjlab_microduck/src/mjlab_microduck/robot/microduck/assets/` and the 3MF print file. The `microduck.step` file in the old history is a different robot.

**What is the default login?** User `user`, password `password`. Change it after the first login with `passwd`.

**Why does it turn slowly?** A bug in the original training code skipped turning on the spot, so the included walking model never practised it. The training code here is fixed, but the included model is still the original one. Train a new one to get the benefit.

## Safety Notes

- Hold the robot during the first run.
- Do not test near the edge of a table.
- Do not run for a long time on low battery.
- Do not cut power directly. Use `make shutdown` or the gamepad shutdown gesture first.
- Before charging or powering on, check for shorts, polarity, and insulation.

## What changed in this edition

- The README is English only, and the calibration tool's interface is translated.
- The 3D print file is renamed to `microduck-3d-print.3mf`, and its plate names are translated. The part geometry is unchanged.
- The duck simulation model (`mjlab_microduck/src/mjlab_microduck/robot/`) is restored from the original project's git history, because the training code cannot load without it.
- The `microduck/cad/` and `microduck/docs/` folders that the original author deleted are not restored. They describe the Microban humanoid, whose parts and servo IDs do not match this duck.
- Added the [assembly guide](docs/ASSEMBLY.md), exact part counts, a print plate guide, sub-project READMEs, a table of contents and a license overview.

Fixes to the code:

- `make sim` and `make viewer` crashed because they loaded the humanoid model. They now use the duck, with the motor and sensor setup used in training.
- Added `make sim-test`, an automatic walking test.
- The training environment could not be installed or started: one dependency pointed to a deleted branch and newer releases of others were incompatible. Versions are now pinned and locked.
- Restored the missing `uv.lock` that `make setup` needs.
- The calibration tool used an outdated sensor orientation, so a correctly mounted sensor looked wrong.
- The head movement used a joint the duck does not have.
- Turning on the spot was never practised in training. The fix is by [guhyun9454](https://github.com/AI-FanGe/Microduck-build-tutorial/pull/20).

## License

This repository combines work under several licenses. Keep the license files if you share or modify it.

| Part | License |
| :--- | :--- |
| Tutorial and top-level files | [MIT](LICENSE), Copyright (c) 2026 AI-FanGe |
| `microduck/` | [GPL-3.0](microduck/LICENSE), Copyright (c) 2026 Marc Duclusaud |
| `mjlab_microduck/` | [Apache-2.0](mjlab_microduck/LICENSE), Copyright (c) 2026 Marc Duclusaud |
| Microban hardware files, in the git history only | CC BY-NC-SA 4.0 (non-commercial), Marc Duclusaud |

The duck's mechanical design comes from Pollen Robotics. Check with the original authors before selling robots, kits or printed parts.
