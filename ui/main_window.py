from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QGroupBox, QLabel, QMainWindow, QVBoxLayout, QWidget,
)

from core.udp_worker import UdpCoordinateWorker
from ui.connection_panel import ConnectionPanel
from ui.pose_panel import PosePanel
from ui.style import APP_STYLESHEET


class MainWindow(QMainWindow):
    """Minimal one-way UDP coordinate screen for the current ESP32 firmware."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("CDPR UDP Coordinate Sender")
        self.resize(760, 700)
        self.setMinimumSize(620, 650)
        self.setStyleSheet(APP_STYLESHEET)

        self.worker = None
        self.connected = False

        title = QLabel("CDPR Coordinate Sender")
        title.setObjectName("screenTitle")
        title.setAlignment(Qt.AlignCenter)
        subtitle = QLabel(
            "One-way UDP control for the current ESP32 receiver at 192.168.4.1:4210"
        )
        subtitle.setObjectName("screenSubtitle")
        subtitle.setAlignment(Qt.AlignCenter)

        self.connection_panel = ConnectionPanel()
        self.pose_panel = PosePanel()

        activity_box = QGroupBox("Last Transmission")
        activity_box.setMinimumHeight(120)
        activity_layout = QVBoxLayout(activity_box)
        self.last_payload_label = QLabel("Nothing sent yet")
        self.last_payload_label.setObjectName("lastPayload")
        self.last_payload_label.setAlignment(Qt.AlignCenter)
        self.last_time_label = QLabel("—")
        self.last_time_label.setObjectName("screenSubtitle")
        self.last_time_label.setAlignment(Qt.AlignCenter)
        self.message_label = QLabel(
            "UDP provides no acknowledgement. A successful send does not confirm ESP32 reception."
        )
        self.message_label.setObjectName("screenSubtitle")
        self.message_label.setAlignment(Qt.AlignCenter)
        self.message_label.setWordWrap(True)
        activity_layout.addWidget(self.last_payload_label)
        activity_layout.addWidget(self.last_time_label)
        activity_layout.addWidget(self.message_label)

        warning = QLabel(
            "PHYSICAL HARDWARE E-STOP REQUIRED — THIS UDP SCREEN IS NOT A SAFETY AUTHORITY"
        )
        warning.setObjectName("udpWarning")
        warning.setMinimumHeight(58)
        warning.setAlignment(Qt.AlignCenter)
        warning.setWordWrap(True)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(self.connection_panel)
        layout.addWidget(self.pose_panel)
        layout.addWidget(activity_box)
        layout.addWidget(warning)
        layout.addStretch(1)
        self.setCentralWidget(central)
        self.statusBar().showMessage(
            "Current protocol: UTF-8 UDP datagram formatted as (x,y,z)"
        )

        self.connection_panel.connect_requested.connect(self.connect_udp)
        self.connection_panel.disconnect_requested.connect(self.disconnect_udp)
        self.pose_panel.coordinate_requested.connect(self.send_coordinates)

    def connect_udp(self, host: str, port: int):
        self.disconnect_udp()
        self.worker = UdpCoordinateWorker()
        self.worker.connected.connect(self.on_connected)
        self.worker.disconnected.connect(self.on_disconnected)
        self.worker.raw_sent.connect(self.on_sent)
        self.worker.error.connect(self.on_error)
        self.worker.connect_port(host, port)

    def disconnect_udp(self):
        worker = self.worker
        self.worker = None
        if worker is not None:
            worker.disconnect_port()
        self.on_disconnected()

    def on_connected(self):
        self.connected = True
        self.connection_panel.set_connected(True)
        self.pose_panel.set_send_enabled(True)
        self.message_label.setText(
            "Ready to send. UDP delivery and ESP32 state remain unconfirmed."
        )
        self.message_label.setStyleSheet("color:#93a4b8;")

    def on_disconnected(self):
        self.connected = False
        self.connection_panel.set_connected(False)
        self.pose_panel.set_send_enabled(False)

    def send_coordinates(self, coordinates: dict):
        if self.worker is None or not self.connected:
            self.on_error("Connect the UDP link before sending")
            return
        self.worker.send_command({"cmd": "MOVE_POSE", "pose": coordinates})

    def on_sent(self, payload: str):
        self.last_payload_label.setText(payload)
        self.last_time_label.setText(
            f"Sent locally at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )
        self.message_label.setText(
            "Datagram handed to the network stack; receiver acknowledgement is unavailable."
        )
        self.message_label.setStyleSheet("color:#b9ffd6;")

    def on_error(self, text: str):
        self.message_label.setText(text)
        self.message_label.setStyleSheet("color:#ff9b9b;")

    def closeEvent(self, event):
        self.disconnect_udp()
        super().closeEvent(event)
