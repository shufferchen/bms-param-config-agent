"""化学体系阈值模型单元测试。"""

from __future__ import annotations

import unittest

from bms_agent.chemistry import NMC_THRESHOLDS, get_thresholds
from bms_agent.params import compute_chemistry_protection


class ChemistryTest(unittest.TestCase):
    def test_nmc_values(self) -> None:
        model = NMC_THRESHOLDS
        self.assertEqual(model.ov, 4250)
        self.assertEqual(model.ov_release, 4100)
        self.assertEqual(model.uv, 3000)
        self.assertEqual(model.uv_release, 3200)
        self.assertEqual(model.otc, 50)
        self.assertEqual(model.otd, 60)
        self.assertEqual(model.utc, 0)
        self.assertEqual(model.utd, -20)
        self.assertEqual(model.balance_start, 4150)

    def test_get_thresholds_case_insensitive(self) -> None:
        self.assertEqual(get_thresholds("nmc"), NMC_THRESHOLDS)

    def test_b37_alias_maps_to_nmc(self) -> None:
        self.assertEqual(get_thresholds("B-3.7V"), NMC_THRESHOLDS)
        self.assertEqual(get_thresholds("B37"), NMC_THRESHOLDS)
        self.assertEqual(get_thresholds("b-3.7v"), NMC_THRESHOLDS)

    def test_unsupported_code_raises(self) -> None:
        with self.assertRaises(ValueError):
            get_thresholds("LFP")

    def test_compute_returns_nine_values(self) -> None:
        results = compute_chemistry_protection("NMC")
        self.assertEqual(len(results), 9)

    def test_compute_voltage_conversion(self) -> None:
        results = {r.name: r for r in compute_chemistry_protection("NMC")}
        self.assertEqual(results["over_voltage"].value, 4.25)
        self.assertEqual(results["under_voltage"].value, 3.0)
        self.assertEqual(results["balance_start"].value, 4.15)

    def test_every_value_has_source(self) -> None:
        for result in compute_chemistry_protection("NMC"):
            self.assertIn("NMC", result.source)


if __name__ == "__main__":
    unittest.main()
