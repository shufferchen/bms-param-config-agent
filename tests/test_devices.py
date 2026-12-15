"""器件识别模块单元测试。"""

from __future__ import annotations

import unittest
from pathlib import Path

from bms_agent.devices import DeviceCategory, identify_devices
from bms_agent.netlist import Netlist

FIXTURE = Path(__file__).parent / "fixtures" / "sample_netlist.json"


class IdentifyDevicesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.netlist = Netlist.from_json(FIXTURE)
        self.matches = identify_devices(self.netlist)

    def test_match_count(self) -> None:
        self.assertEqual(len(self.matches), 3)

    def test_categories(self) -> None:
        by_designator = {m.designator: m.category for m in self.matches}
        self.assertEqual(by_designator["R1"], DeviceCategory.SENSE_RESISTOR)
        self.assertEqual(by_designator["U1"], DeviceCategory.ANALOG_FRONT_END)
        self.assertEqual(by_designator["U2"], DeviceCategory.MICROCONTROLLER)

    def test_evidence_non_empty(self) -> None:
        for match in self.matches:
            self.assertTrue(match.evidence)

    def test_to_dict(self) -> None:
        first = self.matches[0].to_dict()
        self.assertIn("designator", first)
        self.assertIn("category", first)
        self.assertIn("evidence", first)


if __name__ == "__main__":
    unittest.main()
