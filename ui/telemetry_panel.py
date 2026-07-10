from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QGroupBox, QLabel, QTableWidget, QTableWidgetItem, QVBoxLayout,
    QHeaderView
)

POSE_KEYS = ("x", "y", "z", "roll", "pitch", "yaw")


class TelemetryPanel(QGroupBox):
    def __init__(self):
        super().__init__("Telemetry")
        self.tmin = 3.0
        self.tmax = 40.0

        self.pose_table = QTableWidget(6, 3)
        self.pose_table.setHorizontalHeaderLabels(["Axis", "Current", "Target"])
        self.pose_table.verticalHeader().setVisible(False)
        self.pose_table.setAlternatingRowColors(True)
        self.pose_table.setMaximumWidth(430)
        self.pose_table.setMinimumWidth(340)
        self.pose_table.setMinimumHeight(230)
        self.pose_table.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.pose_table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.pose_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.pose_table.setMaximumWidth(480)
        for i, axis in enumerate(POSE_KEYS):
            self.pose_table.setItem(i, 0, QTableWidgetItem(axis))
            self.pose_table.setItem(i, 1, QTableWidgetItem("-"))
            self.pose_table.setItem(i, 2, QTableWidgetItem("-"))

        self.table = QTableWidget(6, 4)
        self.table.setHorizontalHeaderLabels(["Cable", "Tension N", "Length mm", "Current A"])
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.setMinimumHeight(230)
        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setMaximumWidth(480)
        for i in range(6):
            self.table.setItem(i, 0, QTableWidgetItem(f"Cable {i+1}"))

        legend = QLabel("Tension warning thresholds: slack < 3 N, high > 40 N")
        legend.setStyleSheet("color:#93a4b8; font-size:11px;")

        layout = QVBoxLayout(self)
        layout.setSpacing(6)
        layout.addWidget(self.pose_table)
        layout.addWidget(self.table)
        layout.addWidget(legend)

    def update_status(self, pkt: dict):
        pose = pkt.get("pose") or {}
        target = pkt.get("target_pose") or {}
        for i, k in enumerate(POSE_KEYS):
            self._set_item(self.pose_table, i, 1, self._fmt(pose.get(k)))
            self._set_item(self.pose_table, i, 2, self._fmt(target.get(k)))

        tension = pkt.get("tension") or []
        length = pkt.get("length") or []
        current = pkt.get("current") or []
        for i in range(6):
            vals = [
                tension[i] if i < len(tension) else None,
                length[i] if i < len(length) else None,
                current[i] if i < len(current) else None,
            ]
            for col, val in enumerate(vals, start=1):
                item = self._set_item(self.table, i, col, self._fmt(val))
                if col == 1:
                    if val is None:
                        item.setBackground(QColor("#5a2424"))
                    elif val < self.tmin:
                        item.setBackground(QColor("#6b5800"))
                        item.setForeground(QColor("#fff3a0"))
                    elif val > self.tmax:
                        item.setBackground(QColor("#6b1d1d"))
                        item.setForeground(QColor("#ffd5d5"))

    def _set_item(self, table, row, col, text):
        item = table.item(row, col)
        if item is None:
            item = QTableWidgetItem(text)
            table.setItem(row, col, item)
        else:
            item.setText(text)
            item.setBackground(QColor("transparent"))
            item.setForeground(QColor("#e8edf2"))
        item.setTextAlignment(Qt.AlignCenter)
        return item

    def _fmt(self, v):
        if v is None:
            return "MISSING"
        try:
            return f"{float(v):.4g}"
        except Exception:
            return str(v)
