import csv
import json
import os
import socket
import sys
import tempfile
import unittest
from pathlib import Path

from PySide6.QtWidgets import QApplication, QTabWidget

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.protocol import ProtocolBuilder, encode_packet, decode_line
from core.telemetry_logger import TelemetryLogger
from core.udp_worker import UdpCoordinateWorker, format_coordinate
from mock_esp32_receiver import parse_coordinate
from ui.connection_panel import parse_endpoint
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


class UdpCoordinateWorkerTests(unittest.TestCase):
    def test_coordinate_format_matches_esp32_receiver(self):
        self.assertEqual(
            format_coordinate({"x": 150.25, "y": 85.0, "z": 0.0}),
            "(150.25,85.0,0.0)",
        )

    def test_move_pose_sends_xyz_datagram(self):
        receiver = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        receiver.bind(("127.0.0.1", 0))
        receiver.settimeout(1.0)
        host, port = receiver.getsockname()
        worker = UdpCoordinateWorker()
        try:
            worker.connect_port(host, port)
            worker.send_command({
                "cmd": "MOVE_POSE",
                "coordinates": [
                    {"x": 1.25, "y": -2.0, "z": 0.3},
                    {"x": 1.5, "y": -2.5, "z": 0.35},
                ],
            })
            payload, _sender = receiver.recvfrom(255)
        finally:
            worker.disconnect_port()
            receiver.close()
        decoded = json.loads(payload.decode("utf-8"))
        self.assertEqual(decoded["cmd"], "MOVE_POSE")
        self.assertEqual(decoded["coordinates"][0], {"x": 1.25, "y": -2.0, "z": 0.3})
        self.assertEqual(len(decoded["coordinates"]), 2)

    def test_calibrate_sends_three_coordinate_datagram(self):
        receiver = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        receiver.bind(("127.0.0.1", 0))
        receiver.settimeout(1.0)
        host, port = receiver.getsockname()
        worker = UdpCoordinateWorker()
        try:
            worker.connect_port(host, port)
            worker.send_command({
                "cmd": "CALIBRATE",
                "coordinates": [
                    {"x": 0.0, "y": 0.0, "z": 0.0},
                    {"x": 0.1, "y": 0.2, "z": 0.3},
                    {"x": 0.4, "y": 0.5, "z": 0.6},
                    {"x": 0.7, "y": 0.8, "z": 0.9},
                ],
            })
            payload, _sender = receiver.recvfrom(255)
        finally:
            worker.disconnect_port()
            receiver.close()
        decoded = json.loads(payload.decode("utf-8"))
        self.assertEqual(decoded["cmd"], "CALIBRATE")
        self.assertEqual(len(decoded["coordinates"]), 4)

    def test_mock_receiver_accepts_and_validates_app_payload(self):
        self.assertEqual(parse_coordinate("(150.25,85.0,0.0)"), (150.25, 85.0, 0.0))
        with self.assertRaises(ValueError):
            parse_coordinate("150.25,85.0")

    def test_connection_accepts_host_with_port(self):
        self.assertEqual(parse_endpoint("127.0.0.1:4210", 9999), ("127.0.0.1", 4210))
        self.assertEqual(parse_endpoint("192.168.4.1", 4210), ("192.168.4.1", 4210))


class MinimalUdpWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls.app = QApplication.instance() or QApplication(sys.argv)

    def test_minimal_screen_sends_xyz_and_excludes_full_station_panels(self):
        receiver = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        receiver.bind(("127.0.0.1", 0))
        receiver.settimeout(1.0)
        host, port = receiver.getsockname()
        window = MainWindow()
        try:
            self.assertEqual(window.findChildren(QTabWidget), [])
            self.assertFalse(hasattr(window, "safety_panel"))
            self.assertFalse(hasattr(window, "telemetry_panel"))
            self.assertFalse(hasattr(window, "console_panel"))
            self.assertEqual(len(window.pose_panel.points), 1)
            self.assertTrue(hasattr(window.pose_panel, "calibrate_btn"))

            window.pose_panel.add_coordinate_row()
            window.pose_panel.add_coordinate_row()
            self.assertEqual(len(window.pose_panel.points), 3)

            window.connect_udp(host, port)
            self.assertTrue(window.connected)
            self.assertTrue(window.pose_panel.send_btn.isEnabled())
            window.pose_panel.points[0]["x"].setValue(2.5)
            window.pose_panel.points[0]["y"].setValue(-1.0)
            window.pose_panel.points[0]["z"].setValue(0.75)
            window.pose_panel.points[1]["x"].setValue(3.5)
            window.pose_panel.points[1]["y"].setValue(-2.0)
            window.pose_panel.points[1]["z"].setValue(1.75)
            window.pose_panel.points[2]["x"].setValue(4.5)
            window.pose_panel.points[2]["y"].setValue(-3.0)
            window.pose_panel.points[2]["z"].setValue(2.75)
            window.pose_panel.send_btn.click()
            payload, _sender = receiver.recvfrom(255)
        finally:
            window.disconnect_udp()
            receiver.close()
        decoded = json.loads(payload.decode("utf-8"))
        self.assertEqual(decoded["cmd"], "MOVE_POSE")
        self.assertEqual(len(decoded["coordinates"]), 3)
        self.assertEqual(window.last_payload_label.text(), payload.decode("utf-8").strip())
        self.assertFalse(window.connected)

    def test_window_can_send_more_than_three_coordinates(self):
        receiver = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        receiver.bind(("127.0.0.1", 0))
        receiver.settimeout(1.0)
        host, port = receiver.getsockname()
        window = MainWindow()
        try:
            for _ in range(4):
                if len(window.pose_panel.points) < 4:
                    window.pose_panel.add_coordinate_row()
            window.connect_udp(host, port)
            window.pose_panel.points[3]["x"].setValue(9.0)
            window.pose_panel.points[3]["y"].setValue(8.0)
            window.pose_panel.points[3]["z"].setValue(7.0)
            window.pose_panel.send_btn.click()
            payload, _sender = receiver.recvfrom(255)
        finally:
            window.disconnect_udp()
            receiver.close()
        decoded = json.loads(payload.decode("utf-8"))
        self.assertEqual(len(decoded["coordinates"]), 4)


if __name__ == "__main__":
    unittest.main()
