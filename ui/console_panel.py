from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QTextEdit, QVBoxLayout,
)


class ConsolePanel(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("consolePanel")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(8)

        header = QHBoxLayout()
        title = QLabel("⌁  TRANSMISSION LOG")
        title.setObjectName("panelTitle")
        header.addWidget(title)
        header.addStretch(1)
        self.clear_btn = QPushButton("CLEAR LOG")
        self.clear_btn.setObjectName("clearLogButton")
        self.clear_btn.clicked.connect(self.clear)
        header.addWidget(self.clear_btn)
        layout.addLayout(header)

        self.text = QTextEdit()
        self.text.setObjectName("transmissionLog")
        self.text.setReadOnly(True)
        self.text.setMinimumHeight(170)
        layout.addWidget(self.text)

    def append(self, payload: str, label: str = "COORDINATES", kind: str = "TX"):
        stamp = datetime.now().strftime("%H:%M:%S")
        safe_payload = payload.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.text.append(
            f'<span style="color:#aab8ca">{stamp}</span>&nbsp;&nbsp;'
            f'<span style="color:#5aa0ff;font-weight:700">{kind}</span>&nbsp;&nbsp;'
            f'<span style="color:#ecf2f9;font-family:Consolas">{safe_payload}</span>&nbsp;&nbsp;'
            f'<span style="color:#53d98c;font-weight:700">{label}</span>'
        )
        scrollbar = self.text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def append_error(self, text: str):
        self.append(text, label="ERROR", kind="!")

    def clear(self):
        self.text.clear()
