import json
from itertools import count

AXES = {"x", "y", "z", "roll", "pitch", "yaw"}
POSE_KEYS = ("x", "y", "z", "roll", "pitch", "yaw")


class ProtocolBuilder:
    """Build newline-delimited JSON commands for high-level CDPR control.

    Safety note: the GUI is only an operator interface. The MCU must validate every
    command, enforce the robot state machine, bounds, encoder/driver faults,
    heartbeat timeout, and emergency-stop behavior. Python never sends raw PWM,
    step pulses, or per-motor real-time control commands.
    """

    def __init__(self, start_seq: int = 1):
        self._seq = count(start_seq)

    def _base(self, cmd: str) -> dict:
        return {"seq": next(self._seq), "cmd": cmd}

    def hello(self): return self._base("HELLO")
    def get_status(self): return self._base("GET_STATUS")
    def arm(self): return self._base("ARM")
    def disarm(self): return self._base("DISARM")
    def home(self): return self._base("HOME")
    def calibrate_zero(self): return self._base("CALIBRATE_ZERO")
    def jog_stop(self): return self._base("JOG_STOP")
    def hold(self): return self._base("HOLD")
    def stop(self): return self._base("STOP")
    def estop(self): return self._base("ESTOP")
    def clear_fault(self): return self._base("CLEAR_FAULT")
    def heartbeat(self): return self._base("HEARTBEAT")

    def jog(self, axis: str, value: float) -> dict:
        axis = axis.lower()
        if axis not in AXES:
            raise ValueError(f"Invalid jog axis: {axis}")
        p = self._base("JOG")
        p.update(axis=axis, value=float(value))
        return p

    def move_pose(self, pose: dict, speed: float) -> dict:
        clean = {k: float(pose[k]) for k in POSE_KEYS}
        p = self._base("MOVE_POSE")
        p.update(pose=clean, speed=float(speed))
        return p


def encode_packet(packet: dict) -> bytes:
    return (json.dumps(packet, separators=(",", ":")) + "\n").encode("utf-8")


def decode_line(line: str) -> dict:
    return json.loads(line)
