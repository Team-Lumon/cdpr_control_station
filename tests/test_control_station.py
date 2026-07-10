import csv
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.protocol import ProtocolBuilder, encode_packet, decode_line
from core.telemetry_logger import TelemetryLogger
from ui.main_window import MainWindow


class ProtocolBuilderTests(unittest.TestCase):
    def test_move_pose_packet_is_compact_json_line(self):
        builder = ProtocolBuilder(start_seq=7)
        packet = builder.move_pose(
            {"x": 0, "y": 0.1, "z": 0.25, "roll": 0, "pitch": 0, "yaw": 0},
            speed=0.05,
        )

        encoded = encode_packet(packet)
        self.assertTrue(encoded.endswith(b"\n"))
        self.assertEqual(decode_line(encoded.decode("utf-8")), packet)
        self.assertEqual(packet["seq"], 7)
        self.assertEqual(packet["cmd"], "MOVE_POSE")
        self.assertEqual(packet["pose"]["z"], 0.25)
        self.assertEqual(packet["speed"], 0.05)

    def test_invalid_jog_axis_is_rejected_before_serial(self):
        builder = ProtocolBuilder()
        with self.assertRaises(ValueError):
            builder.jog("bad_axis", 0.1)


class TelemetryLoggerTests(unittest.TestCase):
    def test_logger_writes_flattened_csv_rows(self):
        packet = {
            "type": "STATUS",
            "state": "READY",
            "armed": True,
            "pose": {"x": 0, "y": 0, "z": 0.3, "roll": 0, "pitch": 0, "yaw": 0},
            "target_pose": {"x": 0.1, "y": 0, "z": 0.35, "roll": 0, "pitch": 0, "yaw": 0},
            "tension": [12, 13, 14, 15, 16, 17],
            "length": [420, 421, 422, 423, 424, 425],
            "current": [0.4, 0.41, 0.42, 0.43, 0.44, 0.45],
            "fault": None,
        }
        with tempfile.TemporaryDirectory() as tmp:
            logger = TelemetryLogger(tmp)
            path = logger.start()
            logger.log(packet)
            logger.stop()

            with path.open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["state"], "READY")
        self.assertEqual(rows[0]["pose_z"], "0.3")
        self.assertEqual(rows[0]["tension_6"], "17")


class MainWindowSimulatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls.app = QApplication.instance() or QApplication(sys.argv)

    def test_simulator_connect_move_and_disconnect_stop_logging(self):
        with tempfile.TemporaryDirectory() as tmp:
            window = MainWindow()
            window.logger = TelemetryLogger(tmp)
            window.connect_backend("SIMULATOR", 115200, True)

            def start_sequence():
                window.start_logging()
                window.send_command(
                    window.protocol.move_pose(
                        {"x": 0.02, "y": -0.01, "z": 0.32, "roll": 0.01, "pitch": 0, "yaw": 0.02},
                        0.05,
                    )
                )

            def finish():
                window.disconnect_backend()
                self.app.quit()

            QTimer.singleShot(100, start_sequence)
            QTimer.singleShot(900, finish)
            self.app.exec()

            self.assertFalse(window.connected)
            self.assertFalse(window.logger.active)
            csv_files = list(Path(tmp).glob("cdpr_telemetry_*.csv"))
            self.assertEqual(len(csv_files), 1)
            self.assertGreater(len(csv_files[0].read_text(encoding="utf-8").splitlines()), 2)


if __name__ == "__main__":
    unittest.main()
