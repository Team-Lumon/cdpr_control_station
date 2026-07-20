from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QGridLayout, QGroupBox, QLabel, QLineEdit, QPushButton, QSpinBox,
)


def parse_endpoint(text: str, default_port: int) -> tuple[str, int]:
    """Accept either a plain IPv4/hostname or a convenient host:port value."""
    endpoint = text.strip()
    if not endpoint:
        raise ValueError("Enter an ESP32 IP address")
    host = endpoint
    port = int(default_port)
    if endpoint.count(":") == 1:
        possible_host, possible_port = endpoint.rsplit(":", 1)
        if possible_port.isdigit():
            host = possible_host.strip()
            port = int(possible_port)
    if not host:
        raise ValueError("Enter an ESP32 IP address")
    if not 1 <= port <= 65535:
        raise ValueError("UDP port must be between 1 and 65535")
    return host, port


class ConnectionPanel(QGroupBox):
    connect_requested = Signal(str, int)
    disconnect_requested = Signal()

    def __init__(self):
        super().__init__("ESP32 UDP Link")
        self.setMinimumHeight(112)
        self.host_input = QLineEdit("192.168.4.1")
        self.host_input.setPlaceholderText("127.0.0.1 or 127.0.0.1:4210")
        self.port_input = QSpinBox()
        self.port_input.setRange(1, 65535)
        self.port_input.setValue(4210)

        self.connect_btn = QPushButton("Connect")
        self.disconnect_btn = QPushButton("Disconnect")
        self.status_label = QLabel("Not connected")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setMinimumWidth(190)

        layout = QGridLayout(self)
        layout.setContentsMargins(16, 18, 16, 14)
        layout.setHorizontalSpacing(10)
        layout.setVerticalSpacing(10)
        layout.addWidget(QLabel("ESP32 IP"), 0, 0)
        layout.addWidget(self.host_input, 0, 1)
        layout.addWidget(QLabel("UDP Port"), 0, 2)
        layout.addWidget(self.port_input, 0, 3)
        layout.addWidget(self.status_label, 1, 0, 1, 2)
        layout.addWidget(self.connect_btn, 1, 2)
        layout.addWidget(self.disconnect_btn, 1, 3)
        layout.setColumnStretch(1, 2)

        self.connect_btn.clicked.connect(self._request_connect)
        self.disconnect_btn.clicked.connect(self.disconnect_requested.emit)
        self.set_connected(False)

    def _request_connect(self):
        try:
            host, port = parse_endpoint(self.host_input.text(), self.port_input.value())
        except ValueError as exc:
            self.set_status(str(exc), ready=False)
            return
        self.host_input.setText(host)
        self.port_input.setValue(port)
        self.connect_requested.emit(host, port)

    def set_connected(self, connected: bool):
        self.host_input.setEnabled(not connected)
        self.port_input.setEnabled(not connected)
        self.connect_btn.setEnabled(not connected)
        self.disconnect_btn.setEnabled(connected)
        self.set_status(
            "UDP ready — delivery unconfirmed" if connected else "Not connected",
            ready=connected,
        )

    def set_status(self, text: str, ready: bool):
        self.status_label.setText(text)
        self.status_label.setObjectName(
            "statusPillConnected" if ready else "statusPillDisconnected"
        )
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)
