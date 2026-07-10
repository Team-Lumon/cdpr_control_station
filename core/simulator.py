import json
import random

from PySide6.QtCore import QObject, Signal, Slot, QTimer

POSE_KEYS = ("x", "y", "z", "roll", "pitch", "yaw")


class Simulator(QObject):
    connected = Signal()
    disconnected = Signal()
    message_received = Signal(dict)
    raw_received = Signal(str)
    raw_sent = Signal(str)
    error = Signal(str)

    def __init__(self):
        super().__init__()
        self._connected = False
        self.state = "IDLE"
        self.armed = False
        self.fault = None
        self.pose = {k: 0.0 for k in POSE_KEYS}
        self.pose["z"] = 0.25
        self.target_pose = dict(self.pose)
        self._timer = QTimer(self)
        self._timer.setInterval(50)
        self._timer.timeout.connect(self._tick)

    @Slot(str, int)
    def connect_port(self, port_name="SIMULATOR", baudrate=115200):
        self._connected = True
        self.state = "IDLE"
        self.connected.emit()
        self._timer.start()

    @Slot()
    def disconnect_port(self):
        self._timer.stop()
        self._connected = False
        self.disconnected.emit()

    @Slot(dict)
    def send_command(self, command: dict):
        if not self._connected:
            self.error.emit("Simulator is not connected")
            return
        self.raw_sent.emit(json.dumps(command, separators=(",", ":")))
        seq = command.get("seq")
        cmd = command.get("cmd", "")
        ok, err = True, None
        if cmd == "HELLO":
            pass
        elif cmd == "GET_STATUS":
            self._emit_status()
        elif cmd == "ARM":
            self.armed = True
        elif cmd == "DISARM":
            self.armed = False
        elif cmd == "HOME":
            self.state = "HOMING"
            QTimer.singleShot(900, self._finish_home)
        elif cmd == "CALIBRATE_ZERO":
            self.pose = {k: 0.0 for k in POSE_KEYS}
            self.target_pose = dict(self.pose)
            self.state = "READY"
        elif cmd == "JOG":
            self.state = "MANUAL_JOG"
            axis = command.get("axis")
            value = float(command.get("value", 0.0))
            if axis in self.pose:
                self.target_pose[axis] = self.pose[axis] + value * 0.35
            else:
                ok, err = False, "Invalid axis"
        elif cmd == "JOG_STOP":
            self.target_pose = dict(self.pose)
            self.state = "READY"
        elif cmd == "MOVE_POSE":
            self.target_pose.update(command.get("pose", {}))
            self.state = "RUNNING"
        elif cmd == "HOLD":
            self.target_pose = dict(self.pose)
            self.state = "HOLDING"
        elif cmd == "STOP":
            self.target_pose = dict(self.pose)
            self.state = "READY" if self.fault is None else "FAULT"
        elif cmd == "ESTOP":
            self.state = "ESTOP"
            self.fault = "SOFTWARE_ESTOP"
        elif cmd == "CLEAR_FAULT":
            self.fault = None
            self.state = "IDLE"
        elif cmd == "HEARTBEAT":
            return
        else:
            ok, err = False, f"Unknown command {cmd}"
        ack = {"seq": seq, "ok": ok, "state": self.state}
        if err:
            ack["error"] = err
        self.raw_received.emit(json.dumps(ack, separators=(",", ":")))
        self.message_received.emit(ack)

    def _finish_home(self):
        if self._connected and self.state == "HOMING":
            self.state = "READY"

    def _tick(self):
        for k in POSE_KEYS:
            diff = float(self.target_pose.get(k, 0.0)) - self.pose[k]
            self.pose[k] += diff * 0.08
        if self.state == "RUNNING" and max(abs(self.target_pose[k] - self.pose[k]) for k in POSE_KEYS) < 0.002:
            self.state = "READY"
        self._emit_status()

    def _emit_status(self):
        if not self._connected:
            return
        # Simulated closed-loop stepper feedback: AS5600 motor encoder angle,
        # estimated cable length, and TMC driver current. There is no tension sensor.
        encoder = [round((self.pose["z"] * 12.0 + i * 0.35 + random.uniform(-0.01, 0.01)) % 6.2832, 4) for i in range(6)]
        length = [round(420 + i * 0.7 + self.pose["z"] * 40 + random.uniform(-2, 2), 2) for i in range(6)]
        current = [round(0.45 + random.uniform(-0.08, 0.08), 3) for _ in range(6)]
        pkt = {
            "type": "STATUS", "state": self.state, "armed": self.armed,
            "pose": {k: round(v, 4) for k, v in self.pose.items()},
            "target_pose": {k: round(float(self.target_pose[k]), 4) for k in POSE_KEYS},
            "encoder": encoder, "length": length, "current": current, "fault": self.fault,
        }
        raw = json.dumps(pkt, separators=(",", ":"))
        self.raw_received.emit(raw)
        self.message_received.emit(pkt)
