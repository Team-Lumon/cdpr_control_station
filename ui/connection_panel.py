from PySide6.QtCore import Signal
from PySide6.QtWidgets import QCheckBox, QComboBox, QGroupBox, QHBoxLayout, QLabel, QPushButton
try:
    from serial.tools import list_ports
except Exception:
    list_ports = None


class ConnectionPanel(QGroupBox):
    connect_requested = Signal(str, int, bool)
    disconnect_requested = Signal()

    def __init__(self):
        super().__init__("Connection")
        self.setMaximumHeight(92)
        self.port_combo = QComboBox()
        self.port_combo.setMinimumWidth(220)
        self.baud_combo = QComboBox()
        self.baud_combo.setEditable(True)
        self.baud_combo.addItems(["115200", "230400", "460800", "921600"])
        self.refresh_btn = QPushButton("Refresh")
        self.connect_btn = QPushButton("Connect")
        self.disconnect_btn = QPushButton("Disconnect")
        self.sim_check = QCheckBox("Simulator")
        self.status_label = QLabel("Disconnected")
        self.status_label.setObjectName("statusPillDisconnected")
        self.status_label.setMinimumWidth(120)
        self.status_label.setAlignment(QtAlignCenter())

        row = QHBoxLayout(self)
        row.setContentsMargins(10, 12, 10, 8)
        row.setSpacing(8)
        row.addWidget(QLabel("Port")); row.addWidget(self.port_combo, 2); row.addWidget(self.refresh_btn)
        row.addSpacing(8); row.addWidget(QLabel("Baud")); row.addWidget(self.baud_combo)
        row.addWidget(self.sim_check); row.addStretch(1)
        row.addWidget(self.status_label); row.addWidget(self.connect_btn); row.addWidget(self.disconnect_btn)

        self.refresh_btn.clicked.connect(self.refresh_ports)
        self.connect_btn.clicked.connect(self._connect)
        self.disconnect_btn.clicked.connect(self.disconnect_requested.emit)
        self.sim_check.toggled.connect(self._sim_toggled)
        self.refresh_ports()
        self.set_connected(False)

    def refresh_ports(self):
        current = self.port_combo.currentText()
        self.port_combo.clear()
        ports = [p.device for p in list_ports.comports()] if list_ports else []
        self.port_combo.addItems(ports or ["No ports found"])
        if current:
            idx = self.port_combo.findText(current)
            if idx >= 0:
                self.port_combo.setCurrentIndex(idx)

    def _sim_toggled(self, checked):
        self.port_combo.setEnabled(not checked)
        self.refresh_btn.setEnabled(not checked)

    def _connect(self):
        try:
            baud = int(self.baud_combo.currentText())
        except ValueError:
            self.set_connected(False, "Bad baud")
            return
        port = "SIMULATOR" if self.sim_check.isChecked() else self.port_combo.currentText()
        if port == "No ports found" and not self.sim_check.isChecked():
            self.set_connected(False, "No ports")
            return
        self.connect_requested.emit(port, baud, self.sim_check.isChecked())

    def set_connected(self, connected: bool, text: str | None = None):
        self.connect_btn.setEnabled(not connected)
        self.disconnect_btn.setEnabled(connected)
        self.sim_check.setEnabled(not connected)
        self.status_label.setText(text or ("Connected" if connected else "Disconnected"))
        self.status_label.setObjectName("statusPillConnected" if connected else "statusPillDisconnected")
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)


def QtAlignCenter():
    from PySide6.QtCore import Qt
    return Qt.AlignCenter
