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

The current UI sends raw text commands and a plain coordinate list format.

### r

Used for sending one or more coordinate points.

```text
[{1.25,-2.0,0.3},{1.5,-2.5,0.35}]
```

Rules:

- the command is the raw character `r`
- values are transmitted as floating-point numbers inside curly-brace triplets
- the number of points is not fixed; you can add as many coordinate rows as needed in the UI

### c

Used to send the same coordinate-array shape with a calibrate command.

```text
c
```

This command does not carry coordinates. It is a raw text command.

## UI Data Entry Shape

The coordinate editor is row-based.

- Each row represents one point
- Each point has `x`, `y`, and `z` fields in the UI, but the payload serializes them as `{x,y,z}` inside a plain list string
- The UI includes an `Add Coordinate` button to append more rows
- Rows can be removed from the panel

When you press `SEND COORDS`, the UI serializes every visible coordinate row into a plain text list like `[{0.3,0.4,0.5},{0.7,0.8,0.9}]`.

When you press `RUN`, the UI sends the raw text command `r`.

When you press `CALIBRATE`, the UI sends the raw text command `c`.

## Example Datagrams

### Single point payload

```text
[{2.5,-1.0,0.75}]
```

### Multi-point payload

```text
[{2.5,-1.0,0.75},{3.5,-2.0,1.75},{4.5,-3.0,2.75}]
```

### Calibrate payload

```text
c
```

## Validation

The sender rejects invalid payloads before sending them over the socket.

- Host must not be empty
- Port must be between 1 and 65535
- `r` and `c` are raw one-character commands
- coordinate lists must be a non-empty array-like text payload
- each coordinate must contain exactly three finite numeric values

## Local Test Receiver

The included mock receiver accepts the same payload shape and prints received coordinate arrays to the console.

- File: [mock_esp32_receiver.py](mock_esp32_receiver.py)
- Default host: `127.0.0.1`
- Default port: `4210`

It still accepts the older plain `(x,y,z)` format as a fallback for compatibility.