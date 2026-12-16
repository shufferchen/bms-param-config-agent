"""私有阈值表加载测试。

注意：本测试依赖本地私有表 private/chemistry_full.json。
若私有表不存在（例如公开仓库的评委环境），测试跳过，
不因此暴露任何私有数值。
"""

from __future__ import annotations

import unittest
from pathlib import Path

from bms_agent.chemistry import load_private_thresholds
from bms_agent.explain import build_user_prompt, generate_explanation
from bms_agent.llm import FakeLLMClient
from bms_agent.params import compute_chemistry_protection

PRIVATE_TABLE = Path(__file__).parent.parent / "private" / "chemistry_full.json"


@unittest.skipUnless(PRIVATE_TABLE.is_file(), "本地私有表不存在，跳过")
class PrivateTableTest(unittest.TestCase):
    def test_load_lco(self) -> None:
        model = load_private_thresholds("LCO", str(PRIVATE_TABLE))
        self.assertEqual(model.code, "LCO")
        self.assertEqual(model.name, "钴酸锂")
        self.assertEqual(model.nominal_mv, 3700)

    def test_load_lto(self) -> None:
        model = load_private_thresholds("LTO", str(PRIVATE_TABLE))
        self.assertEqual(model.code, "LTO")
        self.assertEqual(model.name, "钛酸锂")

    def test_compute_uses_loaded_model(self) -> None:
        model = load_private_thresholds("LTO", str(PRIVATE_TABLE))
        values = compute_chemistry_protection("LTO", model=model)
        self.assertEqual(len(values), 9)
        self.assertIn("LTO", values[0].source)

    def test_prompt_uses_model_name(self) -> None:
        model = load_private_thresholds("LCO", str(PRIVATE_TABLE))
        values = compute_chemistry_protection("LCO", model=model)
        prompt = build_user_prompt(values, 3, model=model)
        self.assertIn("钴酸锂", prompt)
        self.assertIn("3 串", prompt)

    def test_generate_with_private_model(self) -> None:
        model = load_private_thresholds("LTO", str(PRIVATE_TABLE))
        reply, version, values = generate_explanation(FakeLLMClient(), 16, model=model)
        self.assertEqual(version, "fake-v1")
        self.assertEqual(len(values), 9)


if __name__ == "__main__":
    unittest.main()
