import runpy
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

macload = SimpleNamespace(**runpy.run_path(str(Path(__file__).resolve().parents[1] / "macload")))


class MetricsTests(unittest.TestCase):
    def test_vm_counters_use_reported_page_size(self):
        output = """Mach Virtual Memory Statistics: (page size of 16384 bytes)
Anonymous pages: 100.
Pages purgeable: 5.
Pages wired down: 20.
Pages occupied by compressor: 10.
Swapins: 2.
Swapouts: 3.
"""
        with patch("subprocess.check_output", return_value=output):
            stats = macload.vm_stats()
        self.assertEqual(stats["Anonymous pages"], 100 * 16384)
        self.assertEqual(stats["Swapouts"], 3 * 16384)

    def test_missing_page_size(self):
        with patch("subprocess.check_output", return_value=""):
            with self.assertRaisesRegex(OSError, "page size"):
                macload.vm_stats()


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.host = SimpleNamespace(chip="Test", cores=8, capacity=16 * macload.GIB)
        self.sample = macload.Sample(
            clock="12:00:00", user=20, system=5, gpu={}, pressure="normal",
            ram=8 * macload.GIB, swap=None, swap_in=macload.MIB, swap_out=0,
            disk_free=100_000_000_000, disk_size=500_000_000_000,
            processes=[
                macload.Process(15, "editor", 0.5, 2 * macload.GIB, True),
                macload.Process(42, "compiler", 180.5, 128 * macload.MIB, False),
            ],
        )

    def test_metrics_and_missing_counters(self):
        lines = macload.metrics(self.sample, self.host.capacity, 80, live=False)
        metrics = {line.split()[0]: line.split()[1] for line in lines}
        self.assertEqual(metrics, {
            "CPU": "25.0%", "GPU": "n/a", "RAM": "50.0%", "Disk": "80.0%", "Swap": "n/a",
        })

    def test_sort_before_limiting(self):
        for order, expected in (("cpu", "compiler"), ("mem", "editor")):
            with self.subTest(order=order):
                lines = macload.dashboard(self.host, self.sample, order, 1, 80)
                rows = [line.split() for line in lines if line.lstrip()[:1].isdigit()]
                self.assertEqual([row[-1] for row in rows], [expected])

    def test_paused_layout_fits_narrow_windows(self):
        for width in (38, 39, 45, 63, 64, 80):
            with self.subTest(width=width):
                lines = list(macload.dashboard(self.host, self.sample, "mem", 2, width,
                                               live=True, paused=True))
                self.assertLessEqual(max(map(len, lines)), width)
                self.assertIn("resume", lines[-1])
                self.assertIn("q quit", lines[-1])

    def test_clip_wide_names_and_strip_terminal_controls(self):
        self.assertEqual(macload.fit("A界BC", 4), "A界…")
        self.assertEqual(macload.fit("app\x1b\nname", 10), "appname")


if __name__ == "__main__":
    unittest.main()
