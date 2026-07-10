from collections import deque
import time
from PySide6.QtWidgets import QComboBox, QGroupBox, QHBoxLayout, QLabel, QVBoxLayout
import pyqtgraph as pg


class PlotPanel(QGroupBox):
    def __init__(self, samples=500):
        super().__init__("Cable Tension Plot")
        self.samples = samples
        self.visible_mode = 0
        self.t = deque(maxlen=samples)
        self.tensions = [deque(maxlen=samples) for _ in range(6)]
        pg.setConfigOptions(antialias=True)
        self.plot = pg.PlotWidget()
        self.plot.setMinimumHeight(300)
        self.plot.setBackground("#0b1118")
        self.plot.showGrid(x=True, y=True, alpha=0.18)
        self.plot.setLabel("left", "Tension", units="N", color="#cbd6e2")
        self.plot.setLabel("bottom", "Time", units="s", color="#cbd6e2")
        self.plot.setYRange(0, 45)
        self.plot.setMouseEnabled(x=True, y=True)
        self.plot.setMenuEnabled(False)
        self.plot.showButtons()
        self.plot.setClipToView(True)
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Cable 1", "Cable 2", "Cable 3", "Cable 4", "Cable 5", "Cable 6", "All cables"])
        self.mode_combo.currentIndexChanged.connect(self._apply_visibility)
        colors = ["#ff6b6b", "#51cf66", "#4dabf7", "#22b8cf", "#cc5de8", "#ffd43b"]
        self.curves = [
            self.plot.plot([], [], pen=pg.mkPen(c, width=1.8), name=f"Cable {i+1}")
            for i, c in enumerate(colors)
        ]
        self._apply_visibility()

        control_row = QHBoxLayout()
        control_row.addWidget(QLabel("View:"))
        control_row.addWidget(self.mode_combo, 1)

        layout = QVBoxLayout(self)
        layout.addLayout(control_row)
        layout.addWidget(self.plot)

    def _apply_visibility(self):
        mode = self.mode_combo.currentIndex()
        self.visible_mode = mode
        show_all = mode == len(self.curves)
        for index, curve in enumerate(self.curves):
            is_visible = show_all or index == mode
            curve.setVisible(is_visible)
            if show_all:
                curve.setPen(pg.mkPen(curve.opts["pen"].color(), width=1.2))
            elif index == mode:
                curve.setPen(pg.mkPen(curve.opts["pen"].color(), width=2.2))

    def update_status(self, pkt: dict):
        tension = pkt.get("tension") or []
        if len(tension) < 6:
            return
        now = time.monotonic()
        if not self.t:
            self._t0 = now
        self.t.append(now - self._t0)
        for i in range(6):
            self.tensions[i].append(float(tension[i]))
        x = list(self.t)
        for i, curve in enumerate(self.curves):
            curve.setData(x, list(self.tensions[i]))
        if x:
            self.plot.setXRange(max(0.0, x[-1] - 30.0), x[-1], padding=0.02)
