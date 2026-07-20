# CDPR Minimal UDP Control Station

This branch provides a focused desktop screen for sending XYZ coordinates to the current ESP32 UDP receiver. It intentionally removes the full robot dashboard from the operator view while retaining the other transport and control modules in the repository for future development.

## Safety

This application is not a real-time controller or safety authority. The current UDP firmware provides no acknowledgement, robot-state feedback, STOP, or ESTOP command. A physical hardware emergency stop remains mandatory.

## Minimal screen

The visible operator interface contains only:

- ESP32 IP address
- UDP port
- Connect and Disconnect
- X, Y, and Z coordinate inputs
- Exact payload preview
- SEND XYZ
- Last transmitted payload and local timestamp
- UDP delivery limitation and physical E-stop warnings

The following full-station elements are not shown on this branch:

- manual HELLO and GET_STATUS
- ARM, DISARM, HOME, PRETENSION, CALIBRATE_ZERO, and HOLD
- software STOP, ESTOP, and CLEAR_FAULT
- jog and rotational controls
- speed input
- robot state, ACK, heartbeat, and packet-rate metrics
- telemetry tables, plots, and CSV controls
- raw JSON and serial console controls
- simulator and serial selectors

Those capabilities can return in transport-specific screens when their corresponding controller protocols support them.

## Setup

Python 3.11 or newer is required.

```bash
uv sync
```

## Run

```bash
uv run cdpr-control-station
```

or:

```bash
uv run python main.py
```

## Connect to the ESP32

1. Connect the computer to the `ESP32_Data_Hub` Wi-Fi network.
2. Start the control station.
3. Leave the default endpoint as `192.168.4.1:4210` unless the ESP32 firmware was changed.
4. Click `Connect`.
5. Enter X, Y, and Z.
6. Check the payload preview and click `SEND XYZ`.

The app transmits one UTF-8 UDP datagram in this exact format:

```text
(150.25,85.0,0.0)
```

`UDP ready` only means the local socket is available. UDP and the current ESP32 sketch do not confirm that a packet was received or acted upon.

## Test without an ESP32

Start the included mock receiver in a separate terminal:

```bash
uv run python mock_esp32_receiver.py
```

In the control station, change the ESP32 IP to `127.0.0.1`, keep port `4210`, and click `Connect`. You can also enter `127.0.0.1:4210` directly; the screen separates the host and port automatically. Every valid `SEND XYZ` datagram appears in the mock receiver terminal. It also validates the payload and filters consecutive duplicates like the current ESP32 sketch.

## Other communication methods

UDP is the current screen, not the only communication method the project can develop. The repository retains the serial JSON worker, protocol builder, simulator, robot-state logic, telemetry logger, and richer UI panels as building blocks. Future branches or screens can add USB serial, bidirectional UDP, TCP, WebSocket, CAN, ROS 2, or other transports without treating this minimal screen as the permanent system architecture.

## Tests

```bash
uv run python -m unittest discover -s tests
```

The tests validate coordinate formatting, real UDP loopback delivery, the minimal window wiring, the retained JSON protocol builder, and telemetry CSV flattening.
