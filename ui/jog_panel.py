from PySide6.QtCore import Signal
from PySide6.QtWidgets import QDoubleSpinBox, QGridLayout, QGroupBox, QLabel, QPushButton, QVBoxLayout


class JogPanel(QGroupBox):
    jog_started = Signal(str, float)
    jog_stopped = Signal()

    def __init__(self):
        super().__init__("Joystick Jog")
        self.linear_speed = QDoubleSpinBox()
        self.linear_speed.setRange(0.001, 1.0)
        self.linear_speed.setDecimals(3)
        self.linear_speed.setValue(0.02)
        self.linear_speed.setSuffix(" m/s")
        self.angular_speed = QDoubleSpinBox()
        self.angular_speed.setRange(0.001, 2.0)
        self.angular_speed.setDecimals(3)
        self.angular_speed.setValue(0.05)
        self.angular_speed.setSuffix(" rad/s")

        grid = QGridLayout()
        grid.setHorizontalSpacing(6)
        grid.setVerticalSpacing(5)
        grid.addWidget(QLabel("Linear"), 0, 0)
        grid.addWidget(self.linear_speed, 0, 1, 1, 3)
        grid.addWidget(QLabel("Angular"), 0, 4)
        grid.addWidget(self.angular_speed, 0, 5, 1, 3)

        self.buttons = []

        # Joystick-like translational controls: XY diamond plus Z up/down.
        xy = [
            ("Y+", "y", +1, 1, 1),
            ("X-", "x", -1, 2, 0),
            ("STOP", None, 0, 2, 1),
            ("X+", "x", +1, 2, 2),
            ("Y-", "y", -1, 3, 1),
            ("Z+", "z", +1, 1, 3),
            ("Z-", "z", -1, 3, 3),
        ]
        for label, axis, sign, row, col in xy:
            btn = QPushButton(label)
            btn.setMinimumHeight(30)
            grid.addWidget(btn, row, col)
            if axis is None:
                btn.clicked.connect(self.jog_stopped.emit)
            else:
                btn.pressed.connect(lambda a=axis, s=sign: self._start(a, s))
                btn.released.connect(self.jog_stopped.emit)
                self.buttons.append(btn)
            if label == "STOP":
                self.stop_buttons = [btn]

        # Rotational controls grouped as +/- pairs.
        rotations = [("Roll", "roll"), ("Pitch", "pitch"), ("Yaw", "yaw")]
        for idx, (label, axis) in enumerate(rotations):
            col = 5 + (idx % 3)
            grid.addWidget(QLabel(label), 1, col)
            minus = QPushButton("-")
            plus = QPushButton("+")
            minus.setMinimumHeight(30)
            plus.setMinimumHeight(30)
            grid.addWidget(plus, 2, col)
            grid.addWidget(minus, 3, col)
            plus.pressed.connect(lambda a=axis: self._start(a, +1))
            minus.pressed.connect(lambda a=axis: self._start(a, -1))
            plus.released.connect(self.jog_stopped.emit)
            minus.released.connect(self.jog_stopped.emit)
            self.buttons += [plus, minus]

        hint = QLabel("Press and hold a direction; release sends JOG_STOP. Firmware still enforces limits.")
        hint.setStyleSheet("color:#93a4b8; font-size:11px;")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 12, 8, 8)
        layout.setSpacing(4)
        layout.addLayout(grid)
        layout.addWidget(hint)

    def _start(self, axis, sign):
        speed = self.angular_speed.value() if axis in ("roll", "pitch", "yaw") else self.linear_speed.value()
        self.jog_started.emit(axis, sign * speed)

    def set_jog_enabled(self, enabled: bool, stop_enabled: bool = False):
        for b in self.buttons:
            b.setEnabled(enabled)
        for b in getattr(self, "stop_buttons", []):
            b.setEnabled(stop_enabled or enabled)
