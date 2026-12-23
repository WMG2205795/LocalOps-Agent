import unittest
from datetime import datetime
from unittest.mock import patch
from . import tools


class Queries(unittest.TestCase):
    def test_scopes(self):
        with patch.object(tools, "_latest") as read:
            for name, fields in [("cpu", tools.CPU), ("memory", tools.RAM),
                                 ("gpu", tools.GPU), ("system", tools.CPU+tools.RAM+tools.GPU)]:
                tools.REGISTRY[f"get_{name}_status"][1]()
                read.assert_called_with(fields)

    def test_freshness(self):
        self.assertEqual(tools._normalize(None)["status"], "no_samples")
        for age in [-1, 0, 90, 91]:
            data = tools._normalize(dict(sampled_at=datetime.now(), age_s=age))
            self.assertEqual(data["status"] == "recent", 0 <= age <= 90)

    def test_units(self):
        row = dict(sampled_at=datetime.now(), age_s=1, ram_total_mib=100,
                   ram_available_mib=25, vram_total_mib=8000, vram_used_mib=500)
        self.assertEqual(tools._normalize(row)["ram_used_pct"], 75)
        self.assertEqual(tools._normalize(row)["vram_free_mib"], 7500)
        row["vram_used_mib"] = None
        self.assertIsNone(tools._normalize(row)["vram_free_mib"])
