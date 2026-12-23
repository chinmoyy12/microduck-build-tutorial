# Assembly Guide

How to build the Microduck, step by step.

> **How this guide was made.** The original project has no written assembly guide. The part names, positions, servo locations and hole counts here were read from the duck's 3D model and the robot's code, not from building one by hand. The order of the steps and the screw lengths are suggestions. Dry-fit each step before tightening, and compare with the [author's video](https://www.youtube.com/watch?v=Vep8AjoCnEM).

**Steps:** [Prepare](#before-you-start) · [Set up servos](#1-set-up-the-servos) · [Feet](#2-feet) · [Lower legs](#3-lower-legs) · [Upper legs](#4-upper-legs) · [Hips](#5-hips) · [Trunk](#6-trunk) · [Neck](#7-neck) · [Head](#8-head) · [Join](#9-join-everything) · [Electronics](#10-electronics-and-sensor) · [Checks](#11-checks-before-the-first-walk)

## Before you start

### Printed parts

Your slicer shows the names used inside the print file, most of which mean nothing. This table translates them.

| Plate | Name in the print file | Part | Qty |
| :---: | :--- | :--- | :---: |
| 1 | `3.obj` | Head base | 1 |
| 1 | `4.obj` | Lower bill | 1 |
| 1 | `grbrgn.obj`, `thngthm.obj` | Ankle brackets, one left and one right | 2 |
| 2 | `5.obj` | Head shell | 1 |
| 2 | `7.obj` | Left body shell | 1 |
| 2 | `8.obj` | Right body shell | 1 |
| 2 | `fgb.obj`, `gbgb.obj` | Upper leg shells, one left and one right | 2 |
| 3 | `a.obj` | Rear support (battery and boards) | 1 |
| 3 | `b.obj` | Hip brackets | 2 |
| 3 | `d.obj`, `e.obj` | Neck bars | 2 |
| 3 | `f.obj`, `g.obj` | Upper leg stiffener plates (1 mm thick) | 2 |
| 3 | `h.obj` | Head servo mount | 1 |
| 3 | `i.obj` | Board clip | 1 |
| 3 | `j.obj` | Head pitch bracket | 1 |
| 3 | `k.obj`, `l.obj` | Lower legs | 2 |
| 3 | `m.obj` | Trunk plate | 1 |
| 3 | `n.obj`, `o.obj` | Yaw-to-roll brackets | 2 |
| 3 | `p.obj` | Upper bill insert | 1 |
| 3 | `q.obj` | Bill insert | 1 |
| 3 | `dfbdfbbbbb1.obj` | Yaw-roll bracket (head) | 1 |
| 3 | `ghmghmghmghm.obj` | Face plate | 1 |
| 4 | `dfvdfb.obj` | Roll bearing plates | 2 |
| 4 | `ersgtbgertgestrg.obj` | Large bearing rings, 22 x 16 x 4 mm | 18 (11 used, 7 spare) |
| 4 | `rgbn.obj` | Small bearing rings, 15 x 10 x 3 mm | 2 (**3 needed, print one more**) |
| 4 | `idle_horn.stl`, `idle_cap.stl` | Idler horns and caps for the back of a servo | 6 + 6 |
| 5 | `111.obj`, `222.obj` | Feet with soles, one left and one right | 2 |
| 5 | `333.obj` | Eyepiece | 1 |

Left and right versions are mirror images. Hold each one next to the pictures before screwing it down.

### Small parts

| Part | Exact count from the 3D model | Suggested to have |
| :--- | :--- | :--- |
| Large bearing, 22 mm outside, 16 mm inside, 4 mm wide | 11: 4 per leg, 1 on the neck, 2 in the head | 11, printed or bought |
| Small bearing, 15 mm outside, 10 mm inside, 3 mm wide | 3: 1 per ankle, 1 in the head | 3, printed or bought |
| Clearance holes for M2 screws (2.1 to 2.4 mm) | 128 across all printed parts | Already in the servo boxes: 14 servos bring 84 M2x6 and 140 M2x8 self-tapping screws |
| Pilot holes that M2 screws cut into (1.5 to 1.6 mm) | 33 | Included above |
| Raspberry Pi mounting holes (2.7 mm) | 4 | 4 M2.5 screws |
| Servo cables, 3-pin | 14: 5 per leg, 4 for the neck and head | Already in the servo boxes: one 180 mm cable per servo. Buy 2 spares |

The hole counts are measured. The number of screws you need is lower than 128, because some screws pass through two parts. Each XL330 box contains six M2x6 screws for the horn and ten M2x8 screws for the body. The model does not say where another length is needed, so measure the depth of a hole before choosing a screw, because a screw that is too long can damage a servo.

### Tools

Small Phillips screwdriver, multimeter, tweezers, deburring knife, soldering iron and heat-shrink tubing for the power wiring, and a marker to number the servos.

## 1. Set up the servos

Do this before any servo goes into the robot. Afterwards you cannot tell them apart, and a wrongly centred horn means taking the leg apart again.

1. Connect **one servo at a time** to Dynamixel Wizard.
2. Set its ID from the [servo table](../README.md#servo-ids), then baud rate 1 Mbps and the other recommended settings.
3. Write the ID on the servo.
4. Turn torque on, move the servo to its assembly position from the table below, and leave it there.

| Servo | Assembly position (raw value) | Angle from centre |
| :--- | :---: | :---: |
| **ID 2, right knee** | **2560** | **+45°** |
| **ID 7, left knee** | **1536** | **-45°** |
| All other servos | 2048 | 0° |

The two knees are different on purpose: `MOTOR_OFFSET` in `microduck/src/constants.py` expects this 45° shift. If you skip it, the robot falls as soon as it starts.

With every servo at its assembly position, the finished joints must match the **zero pose** below. That is the pose to build in. The standing pose on the right is what the robot moves to when it starts.

![Zero pose from the front and side, and standing pose](assets/assembly/00-poses.png)

Attach each horn so that its part lines up with the zero pose. The horn only fits in steps, so choose the closest one.

## 2. Feet

Build two, one left and one right.

![Exploded foot](assets/assembly/01-foot.png)

1. Press the small bearing into the ring on the ankle bracket.
2. Place the ankle bracket on the foot and screw it down. In the print file the foot and sole are a single piece.

## 3. Lower legs

![Exploded lower leg](assets/assembly/02-lower-leg.png)

1. Screw the ankle servo to the lower leg: **ID 6 left, ID 1 right**.
2. Plug the servo cable in now, while you can reach the socket.
3. Lower the servo between the two sides of the ankle bracket. The lower leg's round boss sits in the small bearing, and the servo horn faces the other side.
4. Check the zero pose, then screw the horn to the ankle bracket.

## 4. Upper legs

![Exploded upper leg](assets/assembly/03-upper-leg.png)

1. Screw both servos into the upper leg shell: hip pitch (**ID 8 left, ID 3 right**) and knee (**ID 7 left, ID 2 right**).
2. Link them with a servo cable.
3. Fit the stiffener plate over the servo horns and screw it on.
4. Put a large bearing around the knee horn.
5. Attach the lower leg to the knee horn. Check again that the knee servo is at 2560 (right) or 1536 (left), and that the leg matches the zero pose.

## 5. Hips

![Exploded hip](assets/assembly/04-hip.png)

1. Screw the hip roll servo (**ID 9 left, ID 4 right**) and the roll bearing plate to the yaw-to-roll bracket.
2. Put a large bearing into the roll bearing plate.
3. Pass the hip bracket through that bearing and screw it to the hip roll horn.
4. Put another large bearing on the other end of the hip bracket, and attach the upper leg's hip pitch horn there.
5. Move every joint gently by hand with the power off. It should turn freely without pinching a cable.

## 6. Trunk

![Exploded trunk](assets/assembly/05-trunk.png)

1. Press two large bearings into the trunk plate.
2. Mount both hip yaw servos on the plate with their horns through the bearings: **ID 10 left, ID 5 right**.
3. Screw the rear support to the back of the trunk plate.
4. Leave the battery and the board clip until step 10.

The 3D model shows a camera-style NP-F970 battery in the rear support. This tutorial uses a 6 V pack instead, so check that yours fits and fix it firmly.

## 7. Neck

![Exploded neck](assets/assembly/06-neck.png)

1. Join the neck pitch servo (**ID 12, below**) and the head pitch servo (**ID 11, above**) with the two neck bars, one on each side.
2. Fit an idler horn and cap to the back of both servos, because each one is held from both sides.
3. Screw the head pitch bracket to both sides of servo 11.
4. Put a large bearing on top of the bracket.

The print file has six idler sets. The model shows a clear use for two of them, here in the neck. Use the others where a bracket reaches the back of a servo, or keep them as spares.

## 8. Head

![Exploded head frame](assets/assembly/07-head-frame.png)

1. Screw the head yaw servo (**ID 13**) to the yaw-roll bracket, with a large bearing around its horn.
2. Put the second large bearing on the front of the bracket, where the head roll joint turns.
3. Screw the head roll servo (**ID 14**) into the head servo mount. Servo **ID 15** moves the bill and is optional.
4. Join the mount and the bracket at the head roll horn, with the small bearing at the other end.

![Exploded head](assets/assembly/08-head.png)

5. Screw the head servo mount to the head base.
6. Fit the bill insert and the upper bill insert to the lower bill, then attach the bill to the sides of the head.
7. Press the eyepiece into the face plate and slide the face plate into place.
8. Leave the head shell off until the wiring is tested.

## 9. Join everything

![The main assemblies](assets/assembly/09-final.png)

1. Screw each leg's yaw-to-roll bracket to its hip yaw horn under the trunk. Check left and right.
2. Hold the neck between the two body shells: the front arms of the shells grip neck pitch servo 12 from both sides.
3. Screw the head to the head pitch bracket through head yaw servo 13.
4. Connect the servo cables in three chains:

| Chain | Order |
| :--- | :--- |
| Right leg | Board, 5, 4, 3, 2, 1 |
| Left leg | Board, 10, 9, 8, 7, 6 |
| Neck and head | Board, 12, 11, 13, 14 |

The OpenRB-150 has four servo ports, so each chain can have its own port and you do not need a splitter.

## 10. Electronics and sensor

1. Mount the Raspberry Pi and the OpenRB-150 on the rear support and hold them with the board clip.
2. Mount the BNO08x sensor rigidly on the trunk, inside the body shells and behind the hip yaw servos. A sensor on soft tape gives bad readings.
3. Point the sensor the right way. When the robot stands upright:

| Arrow printed on the sensor | Must point |
| :---: | :--- |
| X | Up |
| Y | To the robot's left |
| Z (out of the chip's top face) | Backwards |

4. Wire the sensor and the power as shown in the [wiring section](../README.md#wiring).
5. Set the OpenRB-150 power jumper for the terminal block, not USB.

**Battery voltage.** ROBOTIS rates the XL330 for 3.7 to 6.0 V. Measure your pack fully charged: some "6 V" rechargeable packs read about 7 V when fresh, which is too high for the servos. Use a regulator if yours does.

**Current.** In simulation, the 14 motors draw about 2 to 3 A together while walking, with short peaks near 5 A. Choose a battery, switch and wires that can handle this. The OpenRB-150's servo ports are rated for 3 A.

## 11. Checks before the first walk

Keep the robot on a stand with its feet in the air for the first four checks.

1. **Shorts.** With the battery disconnected, check that power and ground are not connected.
2. **Voltage.** Run `make voltage` in `microduck/`. All 14 servos should answer with a similar value.
3. **Directions.** Run `make direction-check`. Move one slider at a time and check that the real joint follows the model.
4. **Sensor.** Run `python3 bno08x_calibrate_ui.py --host microduck.local --user user` from the main folder. Upright, `projected_gravity` should be close to `[0, 0, -1]`.
5. **First walk.** Put the robot on the floor and **hold it upright** while it starts. The start pose cannot balance by itself: in simulation it tips over in under half a second. Press `v` to turn walking on, wait until it balances, and only then let go slowly.
6. If everything works, fit the head shell.

If something is wrong, see [Troubleshooting](../README.md#troubleshooting).
