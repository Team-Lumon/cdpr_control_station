import math
import socket

from PySide6.QtCore import QObject, Signal, Slot

def format_coordinate(pose: dict) -> str:
    """Format an XYZ pose for the current ESP32 UDP receiver."""
    values = []
    for axis in ("x", "y", "z"):
        if axis not in pose:
            raise ValueError(f"Missing coordinate: {axis}")
        value = float(pose[axis])
        if not math.isfinite(value):
            raise ValueError(f"Coordinate {axis} must be finite")
        values.append(str(value))
    return f"({','.join(values)})"


def _validated_coordinate_triplet(pose, index: int) -> list[float]:
    if not isinstance(pose, (list, tuple)) or len(pose) != 3:
        raise ValueError(f"Coordinate {index} must be an array of three values")
    values = []
    for axis_index, value in enumerate(pose, start=1):
        numeric_value = float(value)
        if not math.isfinite(numeric_value):
            raise ValueError(f"Coordinate {axis_index} in point {index} must be finite")
        values.append(numeric_value)
    return values


def _format_coordinate_triplet(pose, index: int) -> str:
    values = _validated_coordinate_triplet(pose, index)
    return f"{{{values[0]},{values[1]},{values[2]}}}"


def format_coordinate_list(coordinates) -> str:
    parts = []
    for index, pose in enumerate(coordinates, start=1):
        parts.append(_format_coordinate_triplet(pose, index))
    return f"[{','.join(parts)}]"


class UdpCoordinateWorker(QObject):
    """One-way UDP transport for the ESP32 `(x,y,z)` receiver sketch."""

    connected = Signal()
    disconnected = Signal()
    message_received = Signal(dict)
    raw_received = Signal(str)
    raw_sent = Signal(str)
    error = Signal(str)

    def __init__(self):
        super().__init__()
        self._socket = None
        self._target = None

    @Slot(str, int)
    def connect_port(self, host: str, port: int):
        self._close_socket()
        host = host.strip()
        port = int(port)
        if not host:
            self.error.emit("UDP host cannot be empty")
            self.disconnected.emit()
            return
        if not 1 <= port <= 65535:
            self.error.emit("UDP port must be between 1 and 65535")
            self.disconnected.emit()
            return
        try:
            self._socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self._target = (host, port)
            self.connected.emit()
        except OSError as exc:
            self._close_socket()
            self.error.emit(f"UDP socket setup failed: {exc}")
            self.disconnected.emit()

    @Slot()
    def disconnect_port(self):
        was_connected = self._socket is not None
        self._close_socket()
        if was_connected:
            self.disconnected.emit()

    @Slot(dict)
    def send_command(self, command: dict):
        if self._socket is None or self._target is None:
            self.error.emit("UDP coordinate link is not ready")
            return
        try:
            payload = self._format_payload(command)
            self._socket.sendto(payload.encode("utf-8"), self._target)
            self.raw_sent.emit(payload)
        except (OSError, TypeError, ValueError) as exc:
            self.error.emit(f"UDP send failed: {exc}")

    def _format_payload(self, command: dict) -> str:
        cmd = command.get("cmd")
        if cmd == "r":
            return "r"
        if cmd == "c":
            return "c"
        if cmd == "coords":
            coordinates = command.get("coordinates")
            if not isinstance(coordinates, list) or not coordinates:
                raise ValueError("Expected one or more coordinates")
            return format_coordinate_list(coordinates)
        raise ValueError(f"Unsupported command: {cmd}")

    def _close_socket(self):
        if self._socket is not None:
            try:
                self._socket.close()
            except OSError:
                pass
        self._socket = None
        self._target = None
