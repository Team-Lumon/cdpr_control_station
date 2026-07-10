# CDPR Control Station

Professional Python desktop operator interface for a 6-axis Cable-Driven Parallel Robot / Cable-Driven Parallel Manipulator.

The station communicates with the robot controller over USB CDC serial using newline-delimited JSON packets. It sends high-level robot commands only: `HELLO`, `GET_STATUS`, `ARM`, `DISARM`, `HOME`, `PRETENSION`, `CALIBRATE_ZERO`, `JOG`, `JOG_STOP`, `MOVE_POSE`, `HOLD`, `STOP`, `ESTOP`, `CLEAR_FAULT`, and `HEARTBEAT`.

Safety rule: this GUI is not the real-time controller and is not the safety authority. The MCU firmware must enforce inverse kinematics, motor PID, cable length calculation, workspace limits, cable tension limits, slack detection, over-tension handling, homing, pretensioning, fault handling, state-machine enforcement, heartbeat timeout, and emergency stop behavior. A physical hardware E-stop remains mandatory.

## Tech stack

- Python 3.11+
- PySide6
- pyserial
- pyqtgraph
- numpy

## Setup with uv

```bash
uv sync
```

This creates the virtual environment, resolves the dependencies from `pyproject.toml`, and installs the project locally.

If you need to update the environment later, run the same command again:

```bash
uv sync
```

## Run

Run the app through the project entrypoint:

```bash
uv run cdpr-control-station
```

You can also run the script directly through uv:

```bash
uv run python main.py
```

## Run tests

The test suite uses the standard library `unittest` module, so no extra test dependency is required.

```bash
uv run python -m unittest discover -s tests
```

## Simulator mode

The app includes a simulator for development without robot hardware.

1. Launch the app.
2. Tick `Use Simulator Mode` in the Connection panel.
3. Click `Connect`.
4. Try `HELLO`, `HOME`, `PRETENSION`, jog, and `MOVE_POSE`.

The simulator emits fake 20 Hz telemetry and moves the pose slowly toward the target pose.

## USB CDC serial settings

Default baudrate: `115200`

Serial configuration:

- 8 data bits
- no parity
- 1 stop bit
- no flow control
- short timeout, approximately 0.05 s

Serial I/O runs outside the GUI thread using a `SerialWorker` moved to a `QThread`. The GUI does not perform blocking serial reads.

## Protocol version 1: newline-delimited JSON

Every command is one JSON object followed by newline.

Example:

```json
{"seq":1,"cmd":"HELLO"}
```

Actual serial line:

```text
{"seq":1,"cmd":"HELLO"}\n
```

## Command examples

HELLO:

```json
{"seq":1,"cmd":"HELLO"}
```

PRETENSION:

```json
{"seq":6,"cmd":"PRETENSION","target":12.0}
```

JOG:

```json
{"seq":8,"cmd":"JOG","axis":"x","value":0.02}
```

MOVE_POSE:

```json
{
  "seq":10,
  "cmd":"MOVE_POSE",
  "pose":{"x":0.0,"y":0.0,"z":0.3,"roll":0.0,"pitch":0.0,"yaw":0.0},
  "speed":0.05
}
```

STOP:

```json
{"seq":12,"cmd":"STOP"}
```

ESTOP:

```json
{"seq":13,"cmd":"ESTOP"}
```

## MCU response examples

ACK:

```json
{"seq":10,"ok":true,"state":"RUNNING"}
```

Reject:

```json
{"seq":10,"ok":false,"error":"Target pose outside workspace","state":"READY"}
```

Telemetry:

```json
{
  "type":"STATUS",
  "state":"RUNNING",
  "armed":true,
  "pose":{"x":0.0,"y":0.0,"z":0.34,"roll":0.0,"pitch":0.01,"yaw":0.0},
  "target_pose":{"x":0.0,"y":0.0,"z":0.35,"roll":0.0,"pitch":0.0,"yaw":0.0},
  "tension":[12.1,12.4,11.8,13.0,12.7,12.2],
  "length":[420.1,421.5,419.8,422.0,420.9,421.2],
  "current":[0.4,0.5,0.4,0.6,0.5,0.4],
  "fault":null
}
```

Fault:

```json
{"type":"FAULT","state":"FAULT","fault":"CABLE_3_SLACK"}
```

## GUI features

- COM port list and refresh
- baudrate selection
- simulator mode
- connection status
- color-coded robot state
- state-aware button enabling/disabling
- large red software ESTOP button
- controlled STOP button
- HOME / PRETENSION / CALIBRATE_ZERO / ARM / DISARM / HOLD
- press-and-hold jog buttons with release-to-stop behavior
- 6-axis pose command input
- telemetry display for current pose, target pose, tension, cable length, and current
- tension warning highlighting with default thresholds: Tmin = 3 N, Tmax = 40 N
- real-time tension plot using pyqtgraph
- raw TX/RX serial console
- raw JSON command input
- CSV telemetry logging into `logs/`

## Telemetry logging

Click `Start CSV Logging` after connecting. CSV files are created under:

```text
logs/cdpr_telemetry_YYYYMMDD_HHMMSS.csv
```

Columns include:

- timestamp
- state
- armed
- pose_x ... pose_yaw
- target_x ... target_yaw
- tension_1 ... tension_6
- length_1 ... length_6
- current_1 ... current_6
- fault

## Robot state behavior

The GUI enables controls according to the reported MCU state. This is for operator UX only. The MCU must still reject unsafe commands.

Important states include:

- DISCONNECTED
- BOOT
- SELF_CHECK
- IDLE
- HOMING
- HOMED
- PRETENSIONING
- READY
- MANUAL_JOG
- RUNNING
- HOLDING
- PAUSED
- FAULT
- ESTOP
- SHUTDOWN
- UNKNOWN

## Future improvements

- binary packet protocol with CRC16
- COBS framing
- PyOpenGL or Qt3D 3D robot visualization
- trajectory upload from CSV
- workspace visualization
- tension limit configuration UI
- robot geometry configuration file
- calibration wizard
- firmware flashing integration
- ROS 2 bridge
- persistent app settings
- protocol version negotiation
- CAN bus diagnostic panel
