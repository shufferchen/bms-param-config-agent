"""大模型接入与验证依据模块单元测试（离线，不触发真实 API）。"""

from __future__ import annotations

import unittest

from bms_agent.explain import (
    SYSTEM_PROMPT,
    build_user_prompt,
    generate_explanation,
    make_run_record,
)
from bms_agent.llm import DeepSeekClient, FakeLLMClient
from bms_agent.params import compute_chemistry_protection


class LLMTest(unittest.TestCase):
    def test_fake_client_records_calls(self) -> None:
        client = FakeLLMClient()
        reply, version = client.complete("sys", "usr")
        self.assertEqual(reply, "验证依据：参数与 NMC 模型一致")
        self.assertEqual(version, "fake-v1")
        self.assertEqual(client.calls, [("sys", "usr")])

    def test_no_key_raises_at_call_time(self) -> None:
        client = DeepSeekClient(api_key=None)
        with self.assertRaises(RuntimeError):
            client.complete("sys", "usr")

    def test_prompt_contains_values_not_private_data(self) -> None:
        values = compute_chemistry_protection("NMC")
        prompt = build_user_prompt(values, 13)
        self.assertIn("13 串", prompt)
        self.assertIn("4.25 V", prompt)
        self.assertIn("3.0 V", prompt)
        self.assertNotIn("chemistry_full", prompt)

    def test_generate_uses_local_values(self) -> None:
        client = FakeLLMClient()
        reply, version, values = generate_explanation(client, 3)
        self.assertEqual(reply, "验证依据：参数与 NMC 模型一致")
        self.assertEqual(version, "fake-v1")
        self.assertEqual(len(values), 9)
        self.assertEqual(client.calls[0][0], SYSTEM_PROMPT)

    def test_run_record_fields(self) -> None:
        record = make_run_record("deepseek-chat", "fake-v1", 13)
        self.assertEqual(record.vendor, "DeepSeek")
        self.assertEqual(record.model, "deepseek-chat")
        self.assertEqual(record.version, "fake-v1")
        self.assertEqual(record.to_dict()["test_case"], "13串 NMC 保护参数验证依据生成")


if __name__ == "__main__":
    unittest.main()
