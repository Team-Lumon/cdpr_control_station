from PySide6.QtCore import Signal
from PySide6.QtWidgets import QDoubleSpinBox, QFormLayout, QGroupBox, QPushButton


class PosePanel(QGroupBox):
    move_pose_requested = Signal(dict, float)

    def __init__(self):
        super().__init__("Pose Command")
        self.fields = {}
        layout = QFormLayout(self)
        for k in ("x", "y", "z", "roll", "pitch", "yaw"):
            spin = QDoubleSpinBox(); spin.setRange(-10.0, 10.0); spin.setDecimals(4); spin.setSingleStep(0.01)
            if k == "z": spin.setValue(0.30)
            spin.setSuffix(" m" if k in ("x", "y", "z") else " rad")
            self.fields[k] = spin
            layout.addRow(k, spin)
        self.speed = QDoubleSpinBox(); self.speed.setRange(0.001, 1.0); self.speed.setDecimals(3); self.speed.setValue(0.05); self.speed.setSuffix(" m/s")
        self.move_btn = QPushButton("MOVE_POSE")
        layout.addRow("speed", self.speed); layout.addRow(self.move_btn)
        self.move_btn.clicked.connect(self._emit)

    def _emit(self):
        self.move_pose_requested.emit({k: w.value() for k, w in self.fields.items()}, self.speed.value())

    def set_move_enabled(self, enabled):
        self.move_btn.setEnabled(enabled)
