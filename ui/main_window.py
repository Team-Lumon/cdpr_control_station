from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from core.udp_worker import UdpCoordinateWorker
from ui.connection_panel import ConnectionPanel
from ui.console_panel import ConsolePanel
from ui.pose_panel import PosePanel
from ui.style import APP_STYLESHEET


HOME_PAYLOAD = "[{-1.0,-1.0,-1.0}]"
RUN_PAYLOAD = "r"
CALIBRATE_PAYLOAD = "c"

CENTER_COORDINATE = [0.465, 0.445, 0.1]


class MainWindow(QMainWindow):
    """CDPR dashboard with raw commands and coordinate preset commands."""

    def __init__(self):
        super().__init__()

        self.setWindowTitle("CDPR Control Station")
        self.resize(1280, 820)
        self.setMinimumSize(980, 680)
        self.setStyleSheet(APP_STYLESHEET)

        self.worker: UdpCoordinateWorker | None = None
        self.connected = False

        central = QWidget()
        central.setObjectName("appBackground")

        root = QVBoxLayout(central)
        root.setContentsMargins(18, 16, 18, 16)
        root.setSpacing(14)
        root.addWidget(self._build_header())

        content = QHBoxLayout()
        content.setSpacing(14)

        left_column = QVBoxLayout()
        left_column.setSpacing(14)

        self.connection_panel = ConnectionPanel()

        left_column.addWidget(self.connection_panel)
        left_column.addWidget(self._build_quick_actions())
        left_column.addStretch(1)

        left_widget = QWidget()
        left_widget.setObjectName("transparentWidget")
        left_widget.setFixedWidth(310)
        left_widget.setLayout(left_column)

        content.addWidget(left_widget)

        right_column = QVBoxLayout()
        right_column.setSpacing(14)

        self.pose_panel = PosePanel()
        self.console_panel = ConsolePanel()

        right_column.addWidget(self.pose_panel, 3)
        right_column.addWidget(self.console_panel, 2)

        right_widget = QWidget()
        right_widget.setObjectName("transparentWidget")
        right_widget.setLayout(right_column)

        content.addWidget(right_widget, 1)

        root.addLayout(content, 1)
        root.addWidget(self._build_footer())

        self.setCentralWidget(central)

        self.connection_panel.connect_requested.connect(self.connect_udp)
        self.connection_panel.disconnect_requested.connect(self.disconnect_udp)

        self.pose_panel.command_requested.connect(
            self.send_coordinate_command
        )

        self.set_command_buttons_enabled(False)

    def _build_header(self) -> QFrame:
        header = QFrame()
        header.setObjectName("headerPanel")

        layout = QHBoxLayout(header)
        layout.setContentsMargins(18, 14, 18, 14)

        title_stack = QVBoxLayout()

        title = QLabel("CDPR CONTROL STATION")
        title.setObjectName("screenTitle")

        subtitle = QLabel("UDP Control Interface")
        subtitle.setObjectName("screenSubtitle")

        title_stack.addWidget(title)
        title_stack.addWidget(subtitle)

        layout.addLayout(title_stack)
        layout.addStretch(1)

        status_stack = QVBoxLayout()

        self.header_status = QLabel("●  UDP DISCONNECTED")
        self.header_status.setObjectName("headerDisconnected")

        self.header_note = QLabel("Connect to enable robot commands")
        self.header_note.setObjectName("screenSubtitle")

        status_stack.addWidget(self.header_status)
        status_stack.addWidget(self.header_note)

        layout.addLayout(status_stack)

        return header

    def _build_quick_actions(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("quickActionsPanel")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        title = QLabel("⚡  QUICK ACTIONS")
        title.setObjectName("panelTitle")

        layout.addWidget(title)

        self.home_btn = QPushButton(
            "⌂  HOME\nUpdate the home position"
        )
        self.home_btn.setObjectName("homeButton")
        self.home_btn.setMinimumHeight(72)
        self.home_btn.clicked.connect(self.send_home)

        self.center_btn = QPushButton(
            "◉  CENTER\nLoad center coordinates"
        )
        self.center_btn.setObjectName("centerButton")
        self.center_btn.setMinimumHeight(72)
        self.center_btn.clicked.connect(self.send_center)

        self.calibrate_btn = QPushButton(
            "◎  CALIBRATE\nSend calibration command"
        )
        self.calibrate_btn.setObjectName("calibrateButton")
        self.calibrate_btn.setMinimumHeight(72)
        self.calibrate_btn.clicked.connect(self.send_calibrate)

        self.run_btn = QPushButton(
            "▶  RUN\nRun controller sequence"
        )
        self.run_btn.setObjectName("runButton")
        self.run_btn.setMinimumHeight(72)
        self.run_btn.clicked.connect(self.send_run)

        layout.addWidget(self.home_btn)
        layout.addWidget(self.center_btn)
        layout.addWidget(self.calibrate_btn)
        layout.addWidget(self.run_btn)

        hint = QLabel(
            "CENTER loads the coordinate. Press RUN to execute it."
        )
        hint.setObjectName("limitHint")
        hint.setAlignment(Qt.AlignCenter)
        hint.setWordWrap(True)

        layout.addWidget(hint)

        return panel

    def _build_footer(self) -> QFrame:
        footer = QFrame()
        footer.setObjectName("footerPanel")

        layout = QHBoxLayout(footer)
        layout.setContentsMargins(14, 9, 14, 9)

        warning = QLabel(
            "⚠  All commands can be overridden by the E-Stop."
        )
        warning.setObjectName("footerWarning")

        note = QLabel("One-way UDP control")
        note.setObjectName("screenSubtitle")

        layout.addWidget(warning)
        layout.addStretch(1)
        layout.addWidget(note)

        return footer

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

    def _send_raw(self, payload: str):
        """Send a raw quick-action packet."""
        if self.worker is None or not self.connected:
            self.on_error("Connect the UDP link before sending")
            return

        self.worker.send_raw(payload)

    def send_run(self):
        self._send_raw(RUN_PAYLOAD)

    def send_calibrate(self):
        self._send_raw(CALIBRATE_PAYLOAD)

    def send_home(self):
        self._send_raw(HOME_PAYLOAD)

    def send_center(self):
        """
        Send the center coordinate using the normal coordinate-command path.

        The controller receives:
            [{0.465,0.445,0.1}]

        Pressing RUN afterwards sends:
            r
        """
        command = {
            "cmd": "coords",
            "coordinates": [
                CENTER_COORDINATE
            ],
        }

        self.send_coordinate_command(command)

    def send_coordinate_command(self, command: dict):
        """Validate, format and send a coordinate command."""
        if self.worker is None or not self.connected:
            self.on_error("Connect the UDP link before sending")
            return

        self.worker.send_command(command)

    def set_command_buttons_enabled(self, enabled: bool):
        self.pose_panel.set_send_enabled(enabled)

        self.home_btn.setEnabled(enabled)
        self.center_btn.setEnabled(enabled)
        self.calibrate_btn.setEnabled(enabled)
        self.run_btn.setEnabled(enabled)

    def on_connected(self):
        self.connected = True

        self.connection_panel.set_connected(True)
        self.set_command_buttons_enabled(True)

        self.header_status.setText("●  UDP CONNECTED")
        self.header_status.setObjectName("headerConnected")
        self.header_status.style().unpolish(self.header_status)
        self.header_status.style().polish(self.header_status)

        self.header_note.setText("Robot commands enabled")

    def on_disconnected(self):
        self.connected = False

        self.connection_panel.set_connected(False)
        self.set_command_buttons_enabled(False)

        self.header_status.setText("●  UDP DISCONNECTED")
        self.header_status.setObjectName("headerDisconnected")
        self.header_status.style().unpolish(self.header_status)
        self.header_status.style().polish(self.header_status)

        self.header_note.setText(
            "Connect to enable robot commands"
        )

    def on_sent(self, payload: str):
        if payload == RUN_PAYLOAD:
            label = "RUN COMMAND"

        elif payload == CALIBRATE_PAYLOAD:
            label = "CALIBRATION"

        elif payload == HOME_PAYLOAD:
            label = "HOME"

        elif payload == "[{0.465,0.445,0.1}]":
            label = "CENTER COORDINATE"

        else:
            label = "COORDINATES"

        self.console_panel.append(
            payload,
            label=label,
        )

    def on_error(self, text: str):
        self.console_panel.append_error(text)
        self.header_note.setText(text)

    def closeEvent(self, event):
        self.disconnect_udp()
        super().closeEvent(event)