from PySide6.QtCore import Qt
from PySide6.QtWidgets import QGridLayout, QGroupBox, QLabel, QVBoxLayout, QWidget
from core.robot_state import RobotState, normalize_state, state_style


def _metric(label: str):
    box = QWidget()
    layout = QVBoxLayout(box)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(1)
    l = QLabel(label)
    l.setObjectName("metricLabel")
    v = QLabel("-")
    v.setObjectName("metricValue")
    v.setTextInteractionFlags(Qt.TextSelectableByMouse)
    layout.addWidget(l)
    layout.addWidget(v)
    return box, v


class StatePanel(QGroupBox):
    def __init__(self):
        super().__init__("Robot State")
        self.setMaximumHeight(132)
        self.state_label = QLabel("DISCONNECTED")
        self.state_label.setAlignment(Qt.AlignCenter)
        self.state_label.setMinimumHeight(36)
        self.armed_box, self.armed_label = _metric("ARMED")
        self.fault_box, self.fault_label = _metric("FAULT")
        self.ack_box, self.ack_label = _metric("LAST ACK")
        self.heartbeat_box, self.heartbeat_label = _metric("HEARTBEAT")
        self.packet_box, self.packet_rate_label = _metric("PACKET RATE")

        layout = QGridLayout(self)
        layout.setContentsMargins(10, 14, 10, 8)
        layout.setHorizontalSpacing(14)
        layout.setVerticalSpacing(8)
        layout.addWidget(QLabel("State"), 0, 0)
        layout.addWidget(self.state_label, 0, 1, 1, 5)
        layout.addWidget(self.armed_box, 1, 0)
        layout.addWidget(self.fault_box, 1, 1)
        layout.addWidget(self.ack_box, 1, 2)
        layout.addWidget(self.heartbeat_box, 1, 3)
        layout.addWidget(self.packet_box, 1, 4)
        layout.setColumnStretch(2, 2)
        self.set_state(RobotState.DISCONNECTED)
        self.set_status(False, None)
        self.set_ack("No commands")
        self.set_heartbeat(False)
        self.set_packet_rate(0.0)

    def set_state(self, state):
        state = normalize_state(state)
        self.state_label.setText(state.value)
        self.state_label.setStyleSheet(state_style(state))

    def set_status(self, armed=None, fault=None):
        if armed is not None:
            self.armed_label.setText("ARMED" if armed else "DISARMED")
        self.fault_label.setText(str(fault) if fault else "None")

    def set_ack(self, text):
        self.ack_label.setText(text)

    def set_heartbeat(self, active: bool):
        self.heartbeat_label.setText("Active" if active else "Stopped")

    def set_packet_rate(self, hz: float):
        self.packet_rate_label.setText(f"{hz:.1f} Hz")
