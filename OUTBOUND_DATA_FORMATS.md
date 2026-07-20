# Outbound Data Formats

This document describes the data the control station sends outward over the network.

## Transport

The active screen uses UDP.

- Target: the ESP32 UDP receiver host and port selected in the UI
- Encoding: UTF-8
- Framing: one UDP datagram per command
- Reliability: best effort only, with no acknowledgement from the receiver

The app does not currently wait for an ACK or status reply before showing a send as successful.

## Command Payloads

The current UI sends JSON commands with a `cmd` field and a `coordinates` array.

### MOVE_POSE

Used for sending one or more coordinate points.

```json
{
  "cmd": "MOVE_POSE",
  "coordinates": [
    {"x": 1.25, "y": -2.0, "z": 0.3},
    {"x": 1.5, "y": -2.5, "z": 0.35}
  ]
}
```

Rules:

- `coordinates` must be a non-empty array
- each entry must be an object with numeric `x`, `y`, and `z` values
- values are transmitted as floating-point numbers
- the number of points is not fixed; you can add as many coordinate rows as needed in the UI

### CALIBRATE

Used to send the same coordinate-array shape with a calibrate command.

```json
{
  "cmd": "CALIBRATE",
  "coordinates": [
    {"x": 0.0, "y": 0.0, "z": 0.0},
    {"x": 0.1, "y": 0.2, "z": 0.3}
  ]
}
```

This uses the same validation rules as `MOVE_POSE`.

## UI Data Entry Shape

The coordinate editor is row-based.

- Each row represents one point
- Each point has `x`, `y`, and `z` fields
- The UI includes an `Add Coordinate` button to append more rows
- Rows can be removed from the panel

When you press `SEND COORDS`, the UI serializes every visible coordinate row into the outbound JSON payload.

When you press `CALIBRATE`, the UI sends the same coordinate list with `cmd` set to `CALIBRATE`.

## Example Datagrams

### Single point payload

```json
{"cmd":"MOVE_POSE","coordinates":[{"x":2.5,"y":-1.0,"z":0.75}]}
```

### Multi-point payload

```json
{"cmd":"MOVE_POSE","coordinates":[{"x":2.5,"y":-1.0,"z":0.75},{"x":3.5,"y":-2.0,"z":1.75},{"x":4.5,"y":-3.0,"z":2.75}]}
```

### Calibrate payload

```json
{"cmd":"CALIBRATE","coordinates":[{"x":0.0,"y":0.0,"z":0.0},{"x":0.1,"y":0.2,"z":0.3}]}
```

## Validation

The sender rejects invalid payloads before sending them over the socket.

- Host must not be empty
- Port must be between 1 and 65535
- `cmd` must be `MOVE_POSE` or `CALIBRATE`
- `coordinates` must be a non-empty array
- each coordinate must contain finite `x`, `y`, and `z` values

## Local Test Receiver

The included mock receiver accepts the same payload shape and prints received coordinate arrays to the console.

- File: [mock_esp32_receiver.py](mock_esp32_receiver.py)
- Default host: `127.0.0.1`
- Default port: `4210`

It still accepts the older plain `(x,y,z)` format as a fallback for compatibility.