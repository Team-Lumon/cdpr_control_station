import json
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QGroupBox, QHBoxLayout, QLineEdit, QPushButton, QTextEdit, QVBoxLayout


class ConsolePanel(QGroupBox):
    raw_command_requested = Signal(dict)

    def __init__(self):
        super().__init__("Serial Console")
        self.text = QTextEdit(); self.text.setReadOnly(True); self.text.setMaximumHeight(170)
        self.input = QLineEdit(); self.input.setPlaceholderText('{"cmd":"GET_STATUS"}')
        self.send_btn = QPushButton("Send Raw JSON")
        self.clear_btn = QPushButton("Clear")
        row = QHBoxLayout(); row.addWidget(self.input, 1); row.addWidget(self.send_btn); row.addWidget(self.clear_btn)
        layout = QVBoxLayout(self); layout.addWidget(self.text); layout.addLayout(row)
        self.clear_btn.clicked.connect(self.text.clear)
        self.send_btn.clicked.connect(self._send)

    def append(self, text, kind="INFO"):
        self.text.append(f"[{kind}] {text}")

    def _send(self):
        raw = self.input.text().strip()
        if not raw:
            return
        try:
            pkt = json.loads(raw)
            if not isinstance(pkt, dict):
                raise ValueError("JSON must be an object")
            self.raw_command_requested.emit(pkt)
            self.input.clear()
        except Exception as exc:
            self.append(f"Raw JSON error: {exc}", "ERROR")
