import json
import queue
import time

from PySide6.QtCore import QObject, Signal, Slot
import serial

from .protocol import encode_packet


class SerialWorker(QObject):
    connected = Signal()
    disconnected = Signal()
    message_received = Signal(dict)
    raw_received = Signal(str)
    raw_sent = Signal(str)
    error = Signal(str)

    def __init__(self):
        super().__init__()
        self._serial = None
        self._running = False
        self._tx_queue = queue.Queue()

    @Slot(str, int)
    def connect_port(self, port_name: str, baudrate: int):
        if self._running:
            self.disconnect_port()
        try:
            self._serial = serial.Serial(
                port=port_name, baudrate=int(baudrate), bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE, stopbits=serial.STOPBITS_ONE, timeout=0.05,
                write_timeout=0.2, xonxoff=False, rtscts=False, dsrdtr=False,
            )
            self._running = True
            self.connected.emit()
            self._read_loop()
        except Exception as exc:
            self._running = False
            self.error.emit(f"Serial connection failed: {exc}")
            self.disconnected.emit()

    @Slot()
    def disconnect_port(self):
        self._running = False
        try:
            if self._serial and self._serial.is_open:
                self._serial.close()
        except Exception as exc:
            self.error.emit(f"Serial disconnect error: {exc}")
        finally:
            self._serial = None
            self.disconnected.emit()

    @Slot(dict)
    def send_command(self, command: dict):
        self._tx_queue.put(command)

    def _read_loop(self):
        buffer = b""
        while self._running:
            try:
                while not self._tx_queue.empty():
                    packet = self._tx_queue.get_nowait()
                    raw = encode_packet(packet)
                    self._serial.write(raw)
                    self._serial.flush()
                    self.raw_sent.emit(raw.decode("utf-8", errors="replace").rstrip("\n"))

                chunk = self._serial.read(256)
                if chunk:
                    buffer += chunk
                    while b"\n" in buffer:
                        line, buffer = buffer.split(b"\n", 1)
                        text = line.decode("utf-8", errors="replace").strip()
                        if not text:
                            continue
                        self.raw_received.emit(text)
                        try:
                            msg = json.loads(text)
                            if isinstance(msg, dict):
                                self.message_received.emit(msg)
                            else:
                                self.error.emit(f"Ignoring non-object JSON packet: {text}")
                        except json.JSONDecodeError as exc:
                            self.error.emit(f"Invalid JSON packet: {exc}: {text}")
                else:
                    time.sleep(0.005)
            except Exception as exc:
                self.error.emit(f"Serial I/O error: {exc}")
                break
        self._running = False
        try:
            if self._serial and self._serial.is_open:
                self._serial.close()
        except Exception:
            pass
        self._serial = None
        self.disconnected.emit()
