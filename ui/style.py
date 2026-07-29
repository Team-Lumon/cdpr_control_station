APP_STYLESHEET = """
QMainWindow, QWidget#appBackground {
    background: #0a1119;
    color: #ecf2f9;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
}
QWidget#transparentWidget, QWidget#rows_container {
    background: transparent;
}
QFrame#headerPanel, QFrame#footerPanel, QFrame#quickActionsPanel,
QFrame#consolePanel, QGroupBox#connectionPanel, QGroupBox#coordinatePanel {
    background: #111a24;
    border: 1px solid #2a3949;
    border-radius: 9px;
}
QGroupBox {
    margin-top: 13px;
    padding-top: 8px;
    color: #6fa8ff;
    font-size: 15px;
    font-weight: 700;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 6px;
}
QLabel { color: #ecf2f9; background: transparent; }
QLabel#screenTitle { font-size: 27px; font-weight: 800; color: #f3f6fa; }
QLabel#screenSubtitle { color: #9eacbd; font-size: 12px; }
QLabel#panelTitle { color: #6fa8ff; font-size: 16px; font-weight: 800; }
QLabel#sectionCaption, QLabel#axisHeader {
    color: #b5c2d1; font-size: 12px; font-weight: 700;
}
QLabel#limitHint { color: #8e9daf; font-size: 11px; }
QLabel#pointBadge {
    background: #17335a; color: #71aaff; border: 1px solid #285da0;
    border-radius: 6px; padding: 9px; font-size: 15px; font-weight: 800;
}
QLabel#headerConnected { color: #42da87; font-size: 14px; font-weight: 800; }
QLabel#headerDisconnected { color: #f07178; font-size: 14px; font-weight: 800; }
QLabel#footerWarning { color: #ffc83d; font-weight: 700; }
QLabel#statusPillConnected {
    background: #153b2a; color: #58e596; border: 1px solid #277f53;
    border-radius: 11px; padding: 5px 9px; font-weight: 700;
}
QLabel#statusPillDisconnected {
    background: #202a35; color: #9eacbd; border: 1px solid #344454;
    border-radius: 11px; padding: 5px 9px; font-weight: 700;
}
QLineEdit, QSpinBox, QDoubleSpinBox {
    background: #0b131d; color: #f4f7fb; border: 1px solid #34485d;
    border-radius: 6px; padding: 7px 9px; min-height: 27px;
    selection-background-color: #245ba8;
}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus { border: 1px solid #4c8fe8; }
QLineEdit:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled {
    background: #111820; color: #647284; border-color: #263341;
}
QPushButton {
    background: #202d3b; color: #eef4fb; border: 1px solid #3b4f64;
    border-radius: 6px; padding: 8px 12px; font-weight: 700;
}
QPushButton:hover:enabled { background: #293c50; border-color: #5b83ad; }
QPushButton:pressed:enabled { background: #17283b; }
QPushButton:disabled { background: #151c24; color: #5f6d7b; border-color: #242f3a; }
QPushButton#connectButton, QPushButton#sendButton {
    background: #245eb5; border-color: #3f82e6; color: white;
}
QPushButton#connectButton:hover:enabled, QPushButton#sendButton:hover:enabled { background: #2d70d2; }
QPushButton#disconnectButton {
    background: transparent; color: #ff6b72; border-color: #cf424a;
}
QPushButton#homeButton {
    background: #b86509; color: #fff7e7; border-color: #ed941e;
    text-align: left; padding-left: 18px; font-size: 14px;
}
QPushButton#homeButton:hover:enabled { background: #cf760b; }
QPushButton#calibrateButton {
    background: #26384b; color: #eef4fb; border-color: #4c6177;
    text-align: left; padding-left: 18px; font-size: 14px;
}
QPushButton#runButton {
    background: #14703b; color: #eafff2; border-color: #2db768;
    text-align: left; padding-left: 18px; font-size: 14px;
}
QPushButton#runButton:hover:enabled { background: #198849; }
QPushButton#addPointButton { background: #123528; color: #4fe091; border-color: #24764e; }
QPushButton#removePointButton { background: transparent; color: #ff666e; border-color: #a9363d; font-size: 15px; }
QPushButton#clearLogButton { background: transparent; color: #c6d0dc; }
QFrame#coordinateRow { background: #101923; border: 1px solid #253545; border-radius: 7px; }
QFrame#previewCard { background: #0d151f; border: 1px solid #263849; border-radius: 7px; }
QLabel#payloadPreview {
    color: #62e394; font-family: Consolas, "Cascadia Mono", monospace;
    font-size: 13px; padding: 4px;
}
QTextEdit#transmissionLog {
    background: #0a1119; color: #e8eef5; border: 1px solid #263849;
    border-radius: 6px; padding: 8px; font-family: Consolas, "Cascadia Mono", monospace;
    font-size: 12px;
}
QScrollArea { background: transparent; border: none; }
QScrollBar:vertical { background: #101923; width: 11px; margin: 0; }
QScrollBar::handle:vertical { background: #35495e; min-height: 28px; border-radius: 5px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
"""
