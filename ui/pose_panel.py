from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QDoubleSpinBox, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QPushButton,
    QVBoxLayout, QWidget,
)


class PosePanel(QGroupBox):
    command_requested = Signal(dict)

    def __init__(self):
        super().__init__("Coordinate Command")
        self.setMinimumHeight(300)
        self.points = []
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 18, 16, 14)
        layout.setSpacing(10)

        header = QGridLayout()
        header.setHorizontalSpacing(12)
        header.setVerticalSpacing(6)
        header.addWidget(QLabel(""), 0, 0)
        for column, text in enumerate(("X", "Y", "Z"), start=1):
            label = QLabel(text)
            label.setObjectName("screenSubtitle")
            header.addWidget(label, 0, column)
        header.addWidget(QLabel(""), 0, 4)
        layout.addLayout(header)

        self.rows_layout = QVBoxLayout()
        self.rows_layout.setSpacing(8)
        layout.addLayout(self.rows_layout)

        self.add_point_btn = QPushButton("Add Coordinate")
        self.add_point_btn.setMinimumHeight(40)
        self.add_point_btn.clicked.connect(self.add_coordinate_row)
        layout.addWidget(self.add_point_btn)

        self.preview_label = QLabel()
        self.preview_label.setObjectName("payloadPreview")
        layout.addWidget(self.preview_label)

        buttons = QHBoxLayout()
        buttons.setSpacing(10)
        self.send_btn = QPushButton("SEND COORDS")
        self.run_btn = QPushButton("RUN")
        self.calibrate_btn = QPushButton("CALIBRATE")
        self.send_btn.setMinimumHeight(48)
        self.run_btn.setMinimumHeight(48)
        self.calibrate_btn.setMinimumHeight(48)
        self.send_btn.clicked.connect(self._emit_coordinates)
        self.run_btn.clicked.connect(self._emit_run)
        self.calibrate_btn.clicked.connect(self._emit_calibrate)
        buttons.addWidget(self.send_btn)
        buttons.addWidget(self.run_btn)
        buttons.addWidget(self.calibrate_btn)
        layout.addLayout(buttons)

        self.add_coordinate_row()
        self._update_preview()
        self.set_send_enabled(False)

    def add_coordinate_row(self, values: dict | None = None):
        point_index = len(self.points) + 1
        row_widget = QWidget()
        row_layout = QGridLayout(row_widget)
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setHorizontalSpacing(12)
        row_layout.setVerticalSpacing(0)

        label = QLabel(f"P{point_index}")
        label.setObjectName("screenSubtitle")
        row_layout.addWidget(label, 0, 0)

        point_fields = {}
        for column, axis in enumerate(("x", "y", "z"), start=1):
            spin = QDoubleSpinBox()
            spin.setRange(-1_000_000.0, 1_000_000.0)
            spin.setDecimals(4)
            spin.setSingleStep(1.0)
            spin.setKeyboardTracking(False)
            spin.valueChanged.connect(self._update_preview)
            if values and axis in values:
                spin.setValue(float(values[axis]))
            point_fields[axis] = spin
            row_layout.addWidget(spin, 0, column)

        remove_btn = QPushButton("Remove")
        remove_btn.setMinimumHeight(34)
        remove_btn.clicked.connect(lambda: self.remove_coordinate_row(row_widget))
        row_layout.addWidget(remove_btn, 0, 4)

        self.points.append(point_fields)
        self.rows_layout.addWidget(row_widget)
        self._update_row_labels()
        self._update_preview()

    def remove_coordinate_row(self, row_widget: QWidget):
        if len(self.points) <= 1:
            return
        row_index = self._row_widget_index(row_widget)
        if row_index is None:
            return
        self.points.pop(row_index)
        row = self.rows_layout.takeAt(row_index)
        widget = row.widget() if row is not None else None
        if widget is not None:
            widget.deleteLater()
        self._update_row_labels()
        self._update_preview()

    def _row_widget_index(self, row_widget: QWidget) -> int | None:
        for index in range(self.rows_layout.count()):
            item = self.rows_layout.itemAt(index)
            if item is not None and item.widget() is row_widget:
                return index
        return None

    def _update_row_labels(self):
        for index in range(self.rows_layout.count()):
            item = self.rows_layout.itemAt(index)
            widget = item.widget() if item is not None else None
            if widget is None:
                continue
            label = widget.findChild(QLabel)
            if label is not None:
                label.setText(f"P{index + 1}")

    def coordinates(self) -> list[list[float]]:
        return [
            [point["x"].value(), point["y"].value(), point["z"].value()]
            for point in self.points
        ]

    def _payload_preview(self) -> str:
        return f"{self.coordinates()}"

    def _update_preview(self, _value=None):
        self.preview_label.setText(f"Payload preview: {self._payload_preview()}")

    def _emit_coordinates(self):
        self.command_requested.emit({"cmd": "coords", "coordinates": self.coordinates()})

    def _emit_run(self):
        self.command_requested.emit({"cmd": "r"})

    def _emit_calibrate(self):
        self.command_requested.emit({"cmd": "c"})

    def set_send_enabled(self, enabled: bool):
        self.send_btn.setEnabled(enabled)
        self.calibrate_btn.setEnabled(enabled)