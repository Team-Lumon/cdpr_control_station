from PySide6.QtCore import Signal
from PySide6.QtWidgets import QGroupBox, QHBoxLayout, QPushButton


class SafetyPanel(QGroupBox):
    stop_requested = Signal()
    estop_requested = Signal()
    clear_fault_requested = Signal()

    def __init__(self):
        super().__init__("Safety")
        self.stop_btn = QPushButton("STOP")
        self.estop_btn = QPushButton("EMERGENCY STOP")
        self.clear_fault_btn = QPushButton("CLEAR FAULT")
        self.estop_btn.setMinimumHeight(58)
        self.estop_btn.setStyleSheet("QPushButton { background:#b00020; color:white; font-size:20px; font-weight:bold; border-radius:6px; padding:8px; }")
        layout = QHBoxLayout(self)
        layout.addWidget(self.stop_btn); layout.addWidget(self.estop_btn, 2); layout.addWidget(self.clear_fault_btn)
        self.stop_btn.clicked.connect(self.stop_requested.emit)
        self.estop_btn.clicked.connect(self.estop_requested.emit)
        self.clear_fault_btn.clicked.connect(self.clear_fault_requested.emit)

    def apply_capabilities(self, caps):
        self.stop_btn.setEnabled(caps.get("stop", False))
        self.estop_btn.setEnabled(caps.get("estop", False))
        self.clear_fault_btn.setEnabled(caps.get("clear_fault", False))
