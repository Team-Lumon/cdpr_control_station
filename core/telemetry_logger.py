import csv
from datetime import datetime
from pathlib import Path

POSE_KEYS = ("x", "y", "z", "roll", "pitch", "yaw")


class TelemetryLogger:
    def __init__(self, logs_dir: str | Path):
        self.logs_dir = Path(logs_dir)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self._file = None
        self._writer = None
        self.path = None

    @property
    def active(self) -> bool:
        return self._file is not None

    def start(self) -> Path:
        if self.active:
            return self.path
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.path = self.logs_dir / f"cdpr_telemetry_{ts}.csv"
        self._file = self.path.open("w", newline="", encoding="utf-8")
        fieldnames = ["timestamp", "state", "armed"]
        fieldnames += [f"pose_{k}" for k in POSE_KEYS]
        fieldnames += [f"target_{k}" for k in POSE_KEYS]
        fieldnames += [f"tension_{i}" for i in range(1, 7)]
        fieldnames += [f"encoder_{i}" for i in range(1, 7)]
        fieldnames += [f"length_{i}" for i in range(1, 7)]
        fieldnames += [f"current_{i}" for i in range(1, 7)]
        fieldnames += ["fault"]
        self._writer = csv.DictWriter(self._file, fieldnames=fieldnames)
        self._writer.writeheader()
        self._file.flush()
        return self.path

    def stop(self):
        if self._file:
            self._file.flush()
            self._file.close()
        self._file = None
        self._writer = None

    def log(self, packet: dict):
        if not self.active or packet.get("type") != "STATUS":
            return
        pose = packet.get("pose") or {}
        target = packet.get("target_pose") or {}
        row = {
            "timestamp": datetime.now().isoformat(timespec="milliseconds"),
            "state": packet.get("state", ""),
            "armed": packet.get("armed", ""),
            "fault": packet.get("fault") or "",
        }
        for k in POSE_KEYS:
            row[f"pose_{k}"] = pose.get(k, "")
            row[f"target_{k}"] = target.get(k, "")
        for prefix in ("tension", "encoder", "length", "current"):
            values = packet.get(prefix) or []
            for i in range(6):
                row[f"{prefix}_{i+1}"] = values[i] if i < len(values) else ""
        self._writer.writerow(row)
        self._file.flush()
