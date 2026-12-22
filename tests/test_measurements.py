"""Synthetic calculator tests; these numbers are not project measurements."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from summarize_results import summarize_latency, summarize_touch


class MeasurementTests(unittest.TestCase):
    def test_latency_averages_and_comparison(self):
        rows = [{"position": position, "latency_ms": value, "result": "ok"}
                for position, value in [("near", "10"), ("far", "15")]
                for _ in range(10)]
        rows.append({"position": "far", "latency_ms": "", "result": "timeout"})
        result = summarize_latency(rows)
        self.assertEqual(result["far_minus_near_percent"], 50)
        self.assertEqual(result["failed_attempts"], 1)

    def test_refuses_incomplete_or_invalid_latency(self):
        for rows in [[], [{"position": "near", "result": "ok", "latency_ms": "nan"}]]:
            with self.assertRaises(ValueError):
                summarize_latency(rows)

    def test_touch_frames_and_duplicate_rejection(self):
        rows = [{"trial": str(i + 1), "fps": "60", "touch_frame": "10",
                 "display_frame": "40", "video_reference": "synthetic-only"} for i in range(10)]
        result = summarize_touch(rows)
        self.assertEqual(result["mean_ms"], 500)
        self.assertEqual(result["mean_minus_polling_interval_ms"], 0)
        with self.assertRaises(ValueError):
            summarize_touch(rows + [rows[0]])
        with self.assertRaises(ValueError):
            summarize_touch(rows[:9])

    def test_variable_frame_rate_uses_timestamps(self):
        rows = [{"trial": str(i + 1), "fps": "", "touch_frame": "10",
                 "display_frame": "20", "touch_time_s": "1.000",
                 "display_time_s": "1.650", "video_reference": "synthetic-only"}
                for i in range(10)]
        result = summarize_touch(rows)
        self.assertAlmostEqual(result["mean_ms"], 650)
        self.assertEqual(result["time_bases"], ["video presentation timestamps"])
        rows[0]["display_time_s"] = "0.5"
        with self.assertRaises(ValueError):
            summarize_touch(rows)
        rows[0]["display_time_s"] = ""
        with self.assertRaises(ValueError):
            summarize_touch(rows)
