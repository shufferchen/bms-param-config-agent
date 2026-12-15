"""参数计算模块单元测试。"""

from __future__ import annotations

import unittest

from bms_agent.params import (
    CellSpec,
    ProtectionRule,
    compute_protection,
)


class ComputeProtectionTest(unittest.TestCase):
    def setUp(self) -> None:
        self.spec = CellSpec.eve_inr21700_50e()

    def test_spec_values(self) -> None:
        self.assertEqual(self.spec.nominal_voltage, 3.65)
        self.assertEqual(self.spec.charge_cutoff_voltage, 4.20)
        self.assertEqual(self.spec.discharge_cutoff_voltage, 2.50)
        self.assertEqual(self.spec.max_discharge_current_a, 15.0)

    def test_default_rules_count(self) -> None:
        results = compute_protection(self.spec)
        self.assertEqual(len(results), 4)

    def test_default_values(self) -> None:
        results = {r.name: r for r in compute_protection(self.spec)}
        self.assertEqual(results["over_voltage"].value, 4.20)
        self.assertEqual(results["under_voltage"].value, 2.50)
        self.assertEqual(results["over_charge_current"].value, 10.0)
        self.assertEqual(results["over_discharge_current"].value, 15.0)

    def test_units(self) -> None:
        results = {r.name: r for r in compute_protection(self.spec)}
        self.assertEqual(results["over_voltage"].unit, "V")
        self.assertEqual(results["over_discharge_current"].unit, "A")

    def test_every_value_has_source(self) -> None:
        for result in compute_protection(self.spec):
            self.assertTrue(result.source)

    def test_offset_rule(self) -> None:
        rules = (
            ProtectionRule("over_voltage", "offset", offset=0.05, source="用户配置测试偏移"),
        )
        results = compute_protection(self.spec, rules)
        self.assertEqual(results[0].value, 4.25)
        self.assertIn("用户配置测试偏移", results[0].source)


if __name__ == "__main__":
    unittest.main()
