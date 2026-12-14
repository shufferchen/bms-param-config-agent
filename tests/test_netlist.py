"""网表解析模块单元测试。"""

from __future__ import annotations

import unittest
from pathlib import Path

from bms_agent.netlist import Netlist

FIXTURE = Path(__file__).parent / "fixtures" / "sample_netlist.json"


class NetlistTest(unittest.TestCase):
    def setUp(self) -> None:
        self.netlist = Netlist.from_json(FIXTURE)

    def test_version(self) -> None:
        self.assertEqual(self.netlist.version, "2.0.0")

    def test_component_count(self) -> None:
        self.assertEqual(len(self.netlist.components), 3)

    def test_designators(self) -> None:
        self.assertEqual(self.netlist.designators, ["R1", "U1", "U2"])

    def test_pin_parsing(self) -> None:
        u1 = self.netlist.find_by_designator("U1")
        self.assertIsNotNone(u1)
        self.assertEqual(u1.pins["1"].name, "VC0")
        self.assertEqual(u1.pins["1"].net, "CELL0")

    def test_net_to_pins(self) -> None:
        mapping = self.netlist.net_to_pins()
        self.assertIn("GND", mapping)
        gnd_refs = [designator for designator, _ in mapping["GND"]]
        self.assertEqual(sorted(gnd_refs), ["R1", "U1"])

    def test_summary(self) -> None:
        summary = self.netlist.summary()
        self.assertEqual(summary["components"], 3)
        self.assertEqual(summary["pins"], 7)
        self.assertEqual(summary["nets"], 5)


if __name__ == "__main__":
    unittest.main()
