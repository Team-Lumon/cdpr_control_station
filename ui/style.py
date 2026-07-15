APP_STYLESHEET = """
QMainWindow, QWidget {
    background: #0f141b;
    color: #e8edf2;
    font-family: Arial, sans-serif;
    font-size: 12px;
}
QGroupBox {
    background: #151b23;
    border: 1px solid #2b3644;
    border-radius: 8px;
    margin-top: 14px;
    padding: 10px;
    font-weight: 600;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 6px;
    color: #9fd0ff;
}
QLabel {
    color: #e8edf2;
}
QPushButton {
    background: #202936;
    border: 1px solid #344154;
    border-radius: 6px;
    padding: 7px 10px;
    color: #e8edf2;
    min-height: 22px;
}
QPushButton:hover:enabled {
    background: #2b3950;
    border-color: #4c6f9f;
}
QPushButton:pressed:enabled {
    background: #1b6fb8;
}
QPushButton:disabled {
    background: #171d25;
    color: #697484;
    border-color: #242c36;
}
QComboBox, QLineEdit, QDoubleSpinBox {
    background: #0f141b;
    color: #f3f6fa;
    border: 1px solid #344154;
    border-radius: 6px;
    padding: 5px 8px;
    min-height: 24px;
}
QComboBox:disabled, QLineEdit:disabled, QDoubleSpinBox:disabled {
    color: #697484;
    background: #171d25;
}
QCheckBox {
    spacing: 7px;
}
QTableWidget {
    background: #10161d;
    alternate-background-color: #151d26;
    gridline-color: #263241;
    border: 1px solid #263241;
    border-radius: 6px;
    selection-background-color: #214b73;
}
QHeaderView::section {
    background: #202936;
    color: #dce8f6;
    border: 0px;
    border-right: 1px solid #303b4c;
    border-bottom: 1px solid #303b4c;
    padding: 6px;
    font-weight: 600;
}
QTextEdit {
    background: #0b1118;
    border: 1px solid #263241;
    border-radius: 6px;
    color: #dce8f6;
    font-family: Consolas, Cascadia Mono, monospace;
    font-size: 11px;
}
QScrollArea {
    border: 0px;
}
QSplitter::handle {
    background: #263241;
}
QSplitter::handle:hover {
    background: #3d5d84;
}
QStatusBar {
    background: #0b1118;
    color: #93a4b8;
}
QLabel#statusPillConnected {
    background: #173f2a;
    color: #b9ffd6;
    border: 1px solid #2b8a57;
    border-radius: 12px;
    padding: 5px 10px;
    font-weight: 700;
}
QLabel#statusPillDisconnected {
    background: #262d37;
    color: #aab4c0;
    border: 1px solid #3a4655;
    border-radius: 12px;
    padding: 5px 10px;
    font-weight: 700;
}
QLabel#metricLabel {
    color: #93a4b8;
    font-size: 11px;
}
QLabel#metricValue {
    color: #f3f6fa;
    font-weight: 700;
}
QLabel#screenTitle {
    color: #d7e8ff;
    font-size: 24px;
    font-weight: 700;
    padding: 4px;
}
QLabel#screenSubtitle {
    color: #93a4b8;
    font-size: 11px;
}
QLabel#payloadPreview {
    background: #0b1118;
    color: #9fd0ff;
    border: 1px solid #263241;
    border-radius: 6px;
    padding: 9px;
    font-family: Consolas, Cascadia Mono, monospace;
}
QLabel#lastPayload {
    color: #b9ffd6;
    font-size: 22px;
    font-weight: 700;
    font-family: Consolas, Cascadia Mono, monospace;
    padding: 6px;
}
QLabel#udpWarning {
    background: #6b1d1d;
    color: #ffffff;
    border: 2px solid #ff6b6b;
    border-radius: 7px;
    padding: 12px;
    font-size: 13px;
    font-weight: 800;
}
"""
