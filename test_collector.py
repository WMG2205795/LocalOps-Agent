import unittest
from unittest.mock import patch
from collector import gpu_snapshot


class GPUChecks(unittest.TestCase):
    @patch("collector.subprocess.check_output", return_value="GPU, 8188, 320, 4\n")
    def test_units(self, _):
        self.assertEqual(gpu_snapshot()[0]["used_mib"], 320)

    @patch("collector.subprocess.check_output", side_effect=FileNotFoundError)
    def test_missing_driver(self, _):
        self.assertEqual(gpu_snapshot(), {"error": "FileNotFoundError"})
