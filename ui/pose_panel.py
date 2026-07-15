from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QDoubleSpinBox, QGridLayout, QGroupBox, QLabel, QPushButton,
)


class PosePanel(QGroupBox):
    coordinate_requested = Signal(dict)

    def __init__(self):
        super().__init__("Coordinate Command")
        self.setMinimumHeight(190)
        self.fields = {}
        layout = QGridLayout(self)
        layout.setContentsMargins(16, 18, 16, 14)
        layout.setHorizontalSpacing(12)
        layout.setVerticalSpacing(10)

        for column, axis in enumerate(("x", "y", "z")):
            label = QLabel(axis.upper())
            spin = QDoubleSpinBox()
            spin.setRange(-1_000_000.0, 1_000_000.0)
            spin.setDecimals(4)
            spin.setSingleStep(1.0)
            spin.setKeyboardTracking(False)
            spin.valueChanged.connect(self._update_preview)
            self.fields[axis] = spin
            layout.addWidget(label, 0, column)
            layout.addWidget(spin, 1, column)

        self.preview_label = QLabel()
        self.preview_label.setObjectName("payloadPreview")
        self.send_btn = QPushButton("SEND XYZ")
        self.send_btn.setMinimumHeight(48)
        self.send_btn.clicked.connect(self._emit_coordinates)
        layout.addWidget(self.preview_label, 2, 0, 1, 3)
        layout.addWidget(self.send_btn, 3, 0, 1, 3)
        self._update_preview()
        self.set_send_enabled(False)

    def coordinates(self) -> dict:
        return {axis: field.value() for axis, field in self.fields.items()}

    def _payload_preview(self) -> str:
        values = self.coordinates()
        return f"({values['x']},{values['y']},{values['z']})"

    def _update_preview(self, _value=None):
        self.preview_label.setText(f"Payload preview: {self._payload_preview()}")

    def _emit_coordinates(self):
        self.coordinate_requested.emit(self.coordinates())

    def set_send_enabled(self, enabled: bool):
        self.send_btn.setEnabled(enabled)
