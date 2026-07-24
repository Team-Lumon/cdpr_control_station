import math
import socket

from PySide6.QtCore import QObject, Signal, Slot


AXIS_LIMITS = {
    "X": (0.2, 0.8),
    "Y": (0.2, 0.8),
    "Z": (0.0, 0.8),
}


def _format_number(value: float) -> str:
    """Use normal float formatting without forced trailing zeros."""
    return str(float(value))


def _validate_point(point, index: int) -> list[float]:
    if not isinstance(point, (list, tuple)) or len(point) != 3:
        raise ValueError(f"Point {index} must contain exactly X, Y and Z")

    validated = []

    for axis, value in zip(("X", "Y", "Z"), point):
        number = float(value)

        if not math.isfinite(number):
            raise ValueError(f"{axis} in point {index} must be finite")

        minimum, maximum = AXIS_LIMITS[axis]

        if not minimum <= number <= maximum:
            raise ValueError(
                f"{axis} in point {index} must be between "
                f"{minimum:g} and {maximum:g}"
            )

        validated.append(number)

    return validated


def format_coordinate_list(coordinates) -> str:
    """Validate and format coordinate points for the controller."""
    if not isinstance(coordinates, list) or not coordinates:
        raise ValueError("Enter at least one coordinate")

    packets = []

    for index, point in enumerate(coordinates, start=1):
        x, y, z = _validate_point(point, index)

        packets.append(
            "{" + ",".join(
                _format_number(value)
                for value in (x, y, z)
            ) + "}"
        )

    return "[" + ",".join(packets) + "]"


class UdpCoordinateWorker(QObject):
    """One-way UDP sender for raw commands and coordinate packets."""

    connected = Signal()
    disconnected = Signal()
    raw_sent = Signal(str)
    error = Signal(str)

    def __init__(self):
        super().__init__()
        self._socket: socket.socket | None = None
        self._target: tuple[str, int] | None = None

    @Slot(str, int)
    def connect_port(self, host: str, port: int):
        self.disconnect_port()
        host = host.strip()

        if not host:
            self.error.emit("IP address cannot be empty")
            return

        try:
            port = int(port)
        except (TypeError, ValueError):
            self.error.emit("UDP port must be a number")
            return

        if not 1 <= port <= 65535:
            self.error.emit("UDP port must be between 1 and 65535")
            return

        try:
            self._socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self._target = (host, port)
            self.connected.emit()

        except OSError as exc:
            self._close_socket()
            self.error.emit(f"UDP connection failed: {exc}")

    @Slot()
    def disconnect_port(self):
        was_connected = self._socket is not None
        self._close_socket()

        if was_connected:
            self.disconnected.emit()

    @Slot(str)
    def send_raw(self, payload: str):
        """
        Send the supplied text exactly as one UDP datagram.

        Examples:
            send_raw("r")
            send_raw("c")
            send_raw("[{-1.0,-1.0,-1.0}]")
        """
        if self._socket is None or self._target is None:
            self.error.emit("Connect UDP before sending")
            return

        if not isinstance(payload, str):
            self.error.emit("UDP payload must be text")
            return

        if payload == "":
            self.error.emit("UDP payload cannot be empty")
            return

        try:
            self._socket.sendto(payload.encode("utf-8"), self._target)
            self.raw_sent.emit(payload)

        except OSError as exc:
            self.error.emit(f"UDP send failed: {exc}")

    @Slot(dict)
    def send_command(self, command: dict):
        """Format only coordinate commands, then send the resulting packet."""
        try:
            if not isinstance(command, dict):
                raise TypeError("Command must be a dictionary")

            if command.get("cmd") != "coords":
                raise ValueError("Only coordinate commands use send_command()")

            payload = format_coordinate_list(
                command.get("coordinates")
            )

            self.send_raw(payload)

        except (TypeError, ValueError) as exc:
            self.error.emit(f"UDP send failed: {exc}")

    def _close_socket(self):
        if self._socket is not None:
            try:
                self._socket.close()
            except OSError:
                pass

        self._socket = None
        self._target = None