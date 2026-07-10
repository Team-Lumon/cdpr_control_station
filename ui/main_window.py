from pathlib import Path
import time

from PySide6.QtCore import Qt, QThread, QTimer, Signal
from PySide6.QtWidgets import (
    QDoubleSpinBox, QGroupBox, QHBoxLayout, QLabel, QMainWindow,
    QPushButton, QSplitter, QTabWidget, QVBoxLayout, QWidget
)

from core.protocol import ProtocolBuilder
from core.robot_state import RobotState, capabilities, normalize_state
from core.serial_worker import SerialWorker
from core.simulator import Simulator
from core.telemetry_logger import TelemetryLogger
from ui.connection_panel import ConnectionPanel
from ui.console_panel import ConsolePanel
from ui.jog_panel import JogPanel
from ui.pose_panel import PosePanel
from ui.safety_panel import SafetyPanel
from ui.state_panel import StatePanel
from ui.telemetry_panel import TelemetryPanel
from ui.style import APP_STYLESHEET


class MainWindow(QMainWindow):
    # Signals provide queued cross-thread calls into SerialWorker.
    serial_connect_requested = Signal(str, int)
    serial_disconnect_requested = Signal()
    serial_send_requested = Signal(dict)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("CDPR Control Station")
        self.resize(1366, 820)
        self.setMinimumSize(1100, 700)
        self.setStyleSheet(APP_STYLESHEET)
        self.statusBar().showMessage("GUI is operator interface only — MCU and hardware E-stop remain safety authority")
        self.protocol = ProtocolBuilder()
        self.worker = None
        self.serial_thread = None
        self.connected = False
        self.current_state = RobotState.DISCONNECTED
        self.packet_count = 0
        self.packet_rate_window_start = time.monotonic()
        self.logger = TelemetryLogger(Path(__file__).resolve().parents[1] / "logs")

        self.connection_panel = ConnectionPanel()
        self.state_panel = StatePanel()
        self.safety_panel = SafetyPanel()
        self.setup_panel = self._build_setup_panel()
        self.jog_panel = JogPanel()
        self.pose_panel = PosePanel()
        self.telemetry_panel = TelemetryPanel()
        self.console_panel = ConsolePanel()

        self.heartbeat_timer = QTimer(self)
        self.heartbeat_timer.setInterval(200)
        self.heartbeat_timer.timeout.connect(lambda: self.send_command(self.protocol.heartbeat(), quiet=True))
        self.rate_timer = QTimer(self)
        self.rate_timer.setInterval(1000)
        self.rate_timer.timeout.connect(self._update_packet_rate)
        self.rate_timer.start()

        self._wire_ui()
        self._build_layout()
        self.apply_state(RobotState.DISCONNECTED)

    def _build_setup_panel(self):
        box = QGroupBox("Homing / Setup")
        self.hello_btn = QPushButton("HELLO")
        self.status_btn = QPushButton("GET_STATUS")
        self.arm_btn = QPushButton("ARM")
        self.disarm_btn = QPushButton("DISARM")
        self.home_btn = QPushButton("HOME")
        self.pretension_btn = QPushButton("PRETENSION")
        self.calibrate_btn = QPushButton("CALIBRATE_ZERO")
        self.hold_btn = QPushButton("HOLD")
        self.log_start_btn = QPushButton("Start CSV Logging")
        self.log_stop_btn = QPushButton("Stop CSV Logging")
        self.tension_spin = QDoubleSpinBox()
        self.tension_spin.setRange(0.1, 200.0)
        self.tension_spin.setDecimals(2)
        self.tension_spin.setValue(12.0)
        self.tension_spin.setSuffix(" N")

        layout = QVBoxLayout(box)
        row1 = QHBoxLayout(); row1.addWidget(self.hello_btn); row1.addWidget(self.status_btn)
        row2 = QHBoxLayout(); row2.addWidget(self.arm_btn); row2.addWidget(self.disarm_btn)
        row3 = QHBoxLayout(); row3.addWidget(self.home_btn); row3.addWidget(QLabel("Pretension:")); row3.addWidget(self.tension_spin); row3.addWidget(self.pretension_btn)
        row4 = QHBoxLayout(); row4.addWidget(self.calibrate_btn); row4.addWidget(self.hold_btn)
        row5 = QHBoxLayout(); row5.addWidget(self.log_start_btn); row5.addWidget(self.log_stop_btn)
        for row in (row1, row2, row3, row4, row5):
            layout.addLayout(row)
        return box

    def _wire_ui(self):
        self.connection_panel.connect_requested.connect(self.connect_backend)
        self.connection_panel.disconnect_requested.connect(self.disconnect_backend)
        self.hello_btn.clicked.connect(lambda: self.send_command(self.protocol.hello()))
        self.status_btn.clicked.connect(lambda: self.send_command(self.protocol.get_status()))
        self.arm_btn.clicked.connect(lambda: self.send_command(self.protocol.arm()))
        self.disarm_btn.clicked.connect(lambda: self.send_command(self.protocol.disarm()))
        self.home_btn.clicked.connect(lambda: self.send_command(self.protocol.home()))
        self.pretension_btn.clicked.connect(lambda: self.send_command(self.protocol.pretension(self.tension_spin.value())))
        self.calibrate_btn.clicked.connect(lambda: self.send_command(self.protocol.calibrate_zero()))
        self.hold_btn.clicked.connect(lambda: self.send_command(self.protocol.hold()))
        self.safety_panel.stop_requested.connect(lambda: self.send_command(self.protocol.stop()))
        self.safety_panel.estop_requested.connect(lambda: self.send_command(self.protocol.estop()))
        self.safety_panel.clear_fault_requested.connect(lambda: self.send_command(self.protocol.clear_fault()))
        self.jog_panel.jog_started.connect(lambda axis, value: self.send_command(self.protocol.jog(axis, value)))
        self.jog_panel.jog_stopped.connect(lambda: self.send_command(self.protocol.jog_stop()))
        self.pose_panel.move_pose_requested.connect(lambda pose, speed: self.send_command(self.protocol.move_pose(pose, speed)))
        self.console_panel.raw_command_requested.connect(self.send_command)
        self.log_start_btn.clicked.connect(self.start_logging)
        self.log_stop_btn.clicked.connect(self.stop_logging)

    def _build_layout(self):
        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(10, 8, 10, 6)
        root.setSpacing(8)
        top = QHBoxLayout()
        top.setSpacing(10)
        top.addWidget(self.connection_panel, 3)
        top.addWidget(self.state_panel, 2)
        root.addLayout(top)

        control_host = QWidget()
        control_host.setMinimumWidth(620)
        control_tabs = QTabWidget(control_host)
        control_tabs.addTab(self.setup_panel, "Setup")
        control_tabs.addTab(self.safety_panel, "Safety")
        control_tabs.addTab(self.jog_panel, "Jog")
        control_tabs.addTab(self.pose_panel, "Pose")
        control_tabs.setDocumentMode(True)
        control_tabs.setUsesScrollButtons(False)
        control_tabs.setElideMode(Qt.ElideNone)

        control_layout = QVBoxLayout(control_host)
        control_layout.setContentsMargins(0, 0, 0, 0)
        control_layout.setSpacing(0)
        control_layout.addWidget(control_tabs)

        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(8)
        self.telemetry_panel.setMaximumWidth(420)
        self.telemetry_panel.setMinimumWidth(360)
        self.telemetry_panel.setMaximumHeight(520)
        right_layout.addWidget(self.telemetry_panel, 0)
        right_layout.addStretch(1)

        main_splitter = QSplitter(Qt.Horizontal)
        main_splitter.addWidget(control_host)
        main_splitter.addWidget(right)
        main_splitter.setSizes([980, 320])
        main_splitter.setChildrenCollapsible(False)

        vertical_splitter = QSplitter(Qt.Vertical)
        vertical_splitter.addWidget(main_splitter)
        vertical_splitter.addWidget(self.console_panel)
        vertical_splitter.setSizes([650, 150])
        vertical_splitter.setChildrenCollapsible(False)

        root.addWidget(vertical_splitter, 1)
        self.setCentralWidget(central)

    def connect_backend(self, port: str, baud: int, simulator: bool):
        self.disconnect_backend()
        if simulator:
            self.worker = Simulator()
            self._connect_worker_signals(self.worker)
            self.worker.connect_port(port, baud)
        else:
            self.serial_thread = QThread(self)
            self.worker = SerialWorker()
            self.worker.moveToThread(self.serial_thread)
            self._connect_worker_signals(self.worker)
            self.serial_connect_requested.connect(self.worker.connect_port)
            self.serial_disconnect_requested.connect(self.worker.disconnect_port)
            self.serial_send_requested.connect(self.worker.send_command)
            self.serial_thread.start()
            self.serial_connect_requested.emit(port, baud)
        self.console_panel.append(f"Connecting to {port} @ {baud} {'(simulator)' if simulator else ''}")

    def _connect_worker_signals(self, worker):
        worker.connected.connect(self.on_connected)
        worker.disconnected.connect(self.on_disconnected)
        worker.message_received.connect(self.on_message)
        worker.raw_received.connect(lambda s: self.console_panel.append(s, "RX"))
        worker.raw_sent.connect(lambda s: self.console_panel.append(s, "TX"))
        worker.error.connect(self.on_error)

    def disconnect_backend(self):
        self.heartbeat_timer.stop()
        if self.logger.active:
            self.logger.stop()
            self.console_panel.append("Telemetry logging stopped because backend disconnected", "LOG")
        if self.worker:
            try:
                if self.serial_thread:
                    self.serial_disconnect_requested.emit()
                else:
                    self.worker.disconnect_port()
            except Exception:
                pass
        if self.serial_thread:
            self.serial_thread.quit()
            self.serial_thread.wait(1000)
            self.serial_thread = None
        self.worker = None
        self.connected = False
        self.connection_panel.set_connected(False)
        self.apply_state(RobotState.DISCONNECTED)

    def on_connected(self):
        self.connected = True
        self.connection_panel.set_connected(True)
        self.apply_state(RobotState.BOOT)
        self.heartbeat_timer.start()
        self.state_panel.set_heartbeat(True)
        self.send_command(self.protocol.hello())
        self.send_command(self.protocol.get_status())

    def on_disconnected(self):
        self.connected = False
        self.heartbeat_timer.stop()
        self.state_panel.set_heartbeat(False)
        self.connection_panel.set_connected(False)
        self.apply_state(RobotState.DISCONNECTED)

    def send_command(self, cmd: dict, quiet: bool = False):
        if not self.worker or not self.connected:
            if not quiet:
                self.console_panel.append("Cannot send: not connected", "ERROR")
            return
        try:
            if self.serial_thread:
                self.serial_send_requested.emit(cmd)
            else:
                self.worker.send_command(cmd)
        except Exception as exc:
            self.on_error(f"Send failed: {exc}")

    def on_message(self, msg: dict):
        self.packet_count += 1
        if "ok" in msg:
            if msg.get("ok"):
                self.state_panel.set_ack(f"seq {msg.get('seq')} OK")
            else:
                err = msg.get("error", "Rejected")
                self.state_panel.set_ack(f"seq {msg.get('seq')} REJECT: {err}")
                self.console_panel.append(err, "REJECT")
            if "state" in msg:
                self.apply_state(msg.get("state"))
            return

        typ = msg.get("type")
        if typ == "STATUS":
            self.apply_state(msg.get("state"))
            self.state_panel.set_status(msg.get("armed"), msg.get("fault"))
            self.telemetry_panel.update_status(msg)
            self.logger.log(msg)
        elif typ == "FAULT":
            self.apply_state(RobotState.FAULT)
            self.state_panel.set_status(fault=msg.get("fault"))
            self.console_panel.append(str(msg.get("fault")), "FAULT")
        else:
            self.console_panel.append(f"Unknown packet type: {msg}", "WARN")

    def apply_state(self, state):
        self.current_state = normalize_state(state)
        self.state_panel.set_state(self.current_state)
        caps = capabilities(self.current_state, self.connected)
        self.status_btn.setEnabled(caps["get_status"])
        self.hello_btn.setEnabled(self.connected)
        self.arm_btn.setEnabled(caps["arm"])
        self.disarm_btn.setEnabled(caps["disarm"])
        self.home_btn.setEnabled(caps["home"])
        self.pretension_btn.setEnabled(caps["pretension"])
        self.calibrate_btn.setEnabled(caps["calibrate"])
        self.hold_btn.setEnabled(caps["hold"])
        self.safety_panel.apply_capabilities(caps)
        self.jog_panel.set_jog_enabled(caps["jog"], caps["jog_stop"])
        self.pose_panel.set_move_enabled(caps["move_pose"])
        self.log_start_btn.setEnabled(self.connected and not self.logger.active)
        self.log_stop_btn.setEnabled(self.logger.active)

    def start_logging(self):
        path = self.logger.start()
        self.console_panel.append(f"Telemetry logging started: {path}", "LOG")
        self.apply_state(self.current_state)

    def stop_logging(self):
        path = self.logger.path
        self.logger.stop()
        self.console_panel.append(f"Telemetry logging stopped: {path}", "LOG")
        self.apply_state(self.current_state)

    def on_error(self, text: str):
        self.console_panel.append(text, "ERROR")
        self.connection_panel.status_label.setText(text)

    def _update_packet_rate(self):
        now = time.monotonic()
        dt = max(0.001, now - self.packet_rate_window_start)
        self.state_panel.set_packet_rate(self.packet_count / dt)
        self.packet_count = 0
        self.packet_rate_window_start = now

    def closeEvent(self, event):
        # GUI state gating is UX only. Real safety must remain in MCU firmware and hardware E-stop.
        if self.logger.active:
            self.logger.stop()
        self.disconnect_backend()
        super().closeEvent(event)
