"""Local stand-in for the current ESP32 UDP coordinate receiver."""

import argparse
import json
import math
import socket


def parse_coordinate(payload: str) -> tuple[float, float, float]:
    text = payload.strip()
    if not (text.startswith("(") and text.endswith(")")):
        raise ValueError("expected surrounding parentheses")
    parts = [part.strip() for part in text[1:-1].split(",")]
    if len(parts) != 3 or not all(parts):
        raise ValueError("expected exactly three comma-separated values")
    values = tuple(float(part) for part in parts)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("coordinates must be finite")
    return values


def serve(host: str, port: int, once: bool = False):
    receiver = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    receiver.bind((host, port))
    last_payload = None
    print("==================================================", flush=True)
    print("       Mock ESP32 UDP Receiver Active", flush=True)
    print("==================================================", flush=True)
    print(f"Listening on {host}:{port}", flush=True)
    print("Set the control-station ESP32 IP to 127.0.0.1", flush=True)
    print("Press Ctrl+C to stop.\n", flush=True)
    try:
        while True:
            data, sender = receiver.recvfrom(255)
            payload = data.decode("utf-8", errors="replace").strip()
            parsed = _parse_payload(payload)
            if parsed is None:
                print(
                    f"[INVALID] {sender[0]}:{sender[1]} -> {payload!r} (unsupported payload)",
                    flush=True,
                )
                continue
            kind, value = parsed
            if payload == last_payload:
                print(f"[FILTERED] Duplicate packet: {payload}", flush=True)
                continue
            last_payload = payload
            if kind == "single":
                x, y, z = value
                print(
                    f"[RECEIVED NEW COORD] X={x:g}, Y={y:g}, Z={z:g} | raw={payload}",
                    flush=True,
                )
            else:
                command, coordinates = value
                formatted = ", ".join(
                    f"{{{x:g},{y:g},{z:g}}}" for x, y, z in coordinates
                )
                print(
                    f"[RECEIVED {command}] coordinates=[{formatted}] | raw={payload}",
                    flush=True,
                )
            if once:
                break
    except KeyboardInterrupt:
        print("\nMock receiver stopped.", flush=True)
    finally:
        receiver.close()


def _parse_payload(payload: str):
    if payload in {"r", "c"}:
        return "command", payload
    try:
        return "single", parse_coordinate(payload)
    except ValueError:
        parsed = _parse_coordinate_list(payload)
        if parsed is None:
            return None
        return "array", parsed


def _parse_coordinate_list(payload: str):
    text = payload.strip()
    if not (text.startswith("[") and text.endswith("]")):
        return None
    inner = text[1:-1].strip()
    if not inner:
        return None
    parts = []
    current = []
    depth = 0
    for char in inner:
        if char == "{":
            depth += 1
        if char == "}":
            depth -= 1
        if char == "," and depth == 0:
            part = "".join(current).strip()
            if part:
                parts.append(part)
            current = []
            continue
        current.append(char)
    final_part = "".join(current).strip()
    if final_part:
        parts.append(final_part)
    parsed_coordinates = []
    for part in parts:
        entry = part.strip()
        if not (entry.startswith("{") and entry.endswith("}")):
            return None
        values = [value.strip() for value in entry[1:-1].split(",")]
        if len(values) != 3:
            return None
        try:
            parsed_coordinates.append(tuple(float(value) for value in values))
        except ValueError:
            return None
    return parsed_coordinates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=4210)
    parser.add_argument("--once", action="store_true", help="Exit after one valid packet")
    args = parser.parse_args()
    serve(args.host, args.port, once=args.once)


if __name__ == "__main__":
    main()
