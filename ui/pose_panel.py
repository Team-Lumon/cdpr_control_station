from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


AXIS_LIMITS = {
    "x": (-1.0, 1.0),
    "y": (-1.0, 1.0),
    "z": (-1.0, 1.0),
}

HOME_COORDINATE = [-1.0, -1.0, -1.0]


class PosePanel(QGroupBox):
    command_requested = Signal(dict)

    def __init__(self):
        super().__init__("COORDINATE COMMAND")
        self.setObjectName("coordinatePanel")

        self.points: list[dict[str, QDoubleSpinBox]] = []

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 22, 16, 16)
        root.setSpacing(12)

        top_row = QHBoxLayout()

        points_title = QLabel("POINTS")
        points_title.setObjectName("sectionCaption")

        top_row.addWidget(points_title)
        top_row.addStretch(1)

        self.add_point_btn = QPushButton("＋ ADD POINT")
        self.add_point_btn.setObjectName("addPointButton")
        self.add_point_btn.clicked.connect(self.add_coordinate_row)

        top_row.addWidget(self.add_point_btn)
        root.addLayout(top_row)

        columns = QGridLayout()
        columns.setHorizontalSpacing(12)

        columns.addWidget(QLabel(""), 0, 0)

        for column, text in enumerate(("X", "Y", "Z"), start=1):
            label = QLabel(text)
            label.setObjectName("axisHeader")
            label.setAlignment(Qt.AlignCenter)
            columns.addWidget(label, 0, column)

        columns.addWidget(QLabel(""), 0, 4)

        columns.setColumnStretch(1, 1)
        columns.setColumnStretch(2, 1)
        columns.setColumnStretch(3, 1)

        root.addLayout(columns)

        self.rows_container = QWidget()
        self.rows_container.setObjectName("transparentWidget")

        self.rows_layout = QVBoxLayout(self.rows_container)
        self.rows_layout.setContentsMargins(0, 0, 0, 0)
        self.rows_layout.setSpacing(8)

        rows_scroll = QScrollArea()
        rows_scroll.setObjectName("coordinateScroll")
        rows_scroll.setWidgetResizable(True)
        rows_scroll.setFrameShape(QFrame.NoFrame)
        rows_scroll.setMinimumHeight(105)
        rows_scroll.setMaximumHeight(230)
        rows_scroll.setWidget(self.rows_container)

        root.addWidget(rows_scroll)

        limits_row = QHBoxLayout()

        x_min, x_max = AXIS_LIMITS["x"]
        y_min, y_max = AXIS_LIMITS["y"]
        z_min, z_max = AXIS_LIMITS["z"]

        limits = QLabel(
            f"Soft limits: "
            f"X {x_min:g} to {x_max:g}   |   "
            f"Y {y_min:g} to {y_max:g}   |   "
            f"Z {z_min:g} to {z_max:g}"
        )
        limits.setObjectName("limitHint")
        limits.setWordWrap(True)

        limits_row.addWidget(limits)
        limits_row.addStretch(1)

        root.addLayout(limits_row)

        preview_box = QFrame()
        preview_box.setObjectName("previewCard")

        preview_layout = QVBoxLayout(preview_box)
        preview_layout.setContentsMargins(12, 10, 12, 10)
        preview_layout.setSpacing(6)

        preview_title = QLabel("PAYLOAD PREVIEW")
        preview_title.setObjectName("sectionCaption")

        self.preview_label = QLabel()
        self.preview_label.setObjectName("payloadPreview")
        self.preview_label.setWordWrap(True)

        preview_layout.addWidget(preview_title)
        preview_layout.addWidget(self.preview_label)

        root.addWidget(preview_box)

        self.send_btn = QPushButton("➤  SEND COORDINATES")
        self.send_btn.setObjectName("sendButton")
        self.send_btn.setMinimumHeight(54)
        self.send_btn.clicked.connect(self._emit_coordinates)

        root.addWidget(self.send_btn)

        self.add_coordinate_row()
        self.set_send_enabled(False)

    def add_coordinate_row(self, values: dict | None = None):
        row_widget = QFrame()
        row_widget.setObjectName("coordinateRow")

        row_layout = QGridLayout(row_widget)
        row_layout.setContentsMargins(8, 7, 8, 7)
        row_layout.setHorizontalSpacing(12)

        label = QLabel()
        label.setObjectName("pointBadge")
        label.setAlignment(Qt.AlignCenter)
        label.setFixedWidth(48)

        row_layout.addWidget(label, 0, 0)

        point_fields: dict[str, QDoubleSpinBox] = {}

        for column, axis in enumerate(("x", "y", "z"), start=1):
            spin = QDoubleSpinBox()
            spin.setObjectName("coordinateInput")

            minimum, maximum = AXIS_LIMITS[axis]
            spin.setRange(minimum, maximum)

            spin.setDecimals(3)
            spin.setSingleStep(0.1)
            spin.setKeyboardTracking(False)
            spin.setAlignment(Qt.AlignCenter)

            spin.valueChanged.connect(self._update_preview)

            if values and axis in values:
                value = float(values[axis])

                if value < minimum:
                    value = minimum
                elif value > maximum:
                    value = maximum

                spin.setValue(value)

            point_fields[axis] = spin
            row_layout.addWidget(spin, 0, column)
            row_layout.setColumnStretch(column, 1)

        remove_btn = QPushButton("✕")
        remove_btn.setObjectName("removePointButton")
        remove_btn.setToolTip("Remove this coordinate")
        remove_btn.setFixedSize(38, 38)
        remove_btn.clicked.connect(
            lambda: self.remove_coordinate_row(row_widget)
        )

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

        item = self.rows_layout.takeAt(row_index)
        widget = item.widget() if item is not None else None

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

            label = widget.findChild(QLabel, "pointBadge")

            if label is not None:
                label.setText(f"{index + 1:02d}")

    def coordinates(self) -> list[list[float]]:
        return [
            [
                point["x"].value(),
                point["y"].value(),
                point["z"].value(),
            ]
            for point in self.points
        ]

    @staticmethod
    def _plain_number(value: float) -> str:
        return str(float(value))

    def _payload_preview(self) -> str:
        points = []

        for x, y, z in self.coordinates():
            formatted_point = ",".join(
                self._plain_number(value)
                for value in (x, y, z)
            )

            points.append(f"{{{formatted_point}}}")

        return f"[{','.join(points)}]"

    def _update_preview(self, _value=None):
        self.preview_label.setText(self._payload_preview())

    def _emit_coordinates(self):
        self.command_requested.emit(
            {
                "cmd": "coords",
                "coordinates": self.coordinates(),
            }
        )

    def set_send_enabled(self, enabled: bool):
        self.send_btn.setEnabled(enabled)
        self.add_point_btn.setEnabled(enabled)