"""大模型接入层（DeepSeek）。

设计约束：
- 密钥只从环境变量 DEEPSEEK_API_KEY 读取，不写入代码、不写入仓库；
- 使用 Python 标准库 urllib 完成 HTTP 调用，不依赖第三方 SDK；
- 客户端接口可注入，测试时用假客户端，不触发真实 API；
- 记录模型名称与版本，满足赛事对可复现运行记录的要求。
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any, Protocol
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

DEFAULT_ENDPOINT = "https://api.deepseek.com/chat/completions"
DEFAULT_MODEL = "deepseek-chat"
ENV_KEY = "DEEPSEEK_API_KEY"


class LLMClient(Protocol):
    """可注入的 LLM 客户端接口。"""

    def complete(self, system: str, user: str) -> tuple[str, str]:
        """返回 (回复文本, 模型版本标识)。"""
        ...


@dataclass(frozen=True)
class ModelRunRecord:
    """赛事要求的模型运行记录。"""

    vendor: str
    model: str
    version: str
    test_case: str
    expected: str
    command: str

    def to_dict(self) -> dict[str, str]:
        return {
            "vendor": self.vendor,
            "model": self.model,
            "version": self.version,
            "test_case": self.test_case,
            "expected": self.expected,
            "command": self.command,
        }


class DeepSeekClient:
    """基于标准库的 DeepSeek Chat Completions 客户端。"""

    def __init__(
        self,
        api_key: str | None = None,
        model: str = DEFAULT_MODEL,
        endpoint: str = DEFAULT_ENDPOINT,
    ) -> None:
        self._api_key = api_key
        self.model = model
        self.endpoint = endpoint

    @classmethod
    def from_env(cls, model: str = DEFAULT_MODEL) -> "DeepSeekClient":
        """从环境变量构造客户端；密钥缺失时不抛错，调用时再报。"""
        return cls(api_key=os.environ.get(ENV_KEY), model=model)

    def complete(self, system: str, user: str) -> tuple[str, str]:
        """调用 API，返回 (回复文本, 模型版本标识)。"""
        if not self._api_key:
            raise RuntimeError(f"缺少环境变量 {ENV_KEY}")

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "stream": False,
        }
        data = json.dumps(payload).encode("utf-8")
        request = Request(
            self.endpoint,
            data=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self._api_key}",
            },
            method="POST",
        )

        try:
            with urlopen(request, timeout=60) as response:
                body = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            raise RuntimeError(f"DeepSeek API HTTP 错误: {exc.code}") from exc
        except URLError as exc:
            raise RuntimeError(f"DeepSeek API 网络错误: {exc.reason}") from exc

        content = body.get("choices", [{}])[0].get("message", {}).get("content", "")
        version = str(body.get("model", self.model))
        return content, version


class FakeLLMClient:
    """测试用假客户端，返回可预期的固定回复。"""

    def __init__(self, reply: str = "验证依据：参数与 NMC 模型一致", version: str = "fake-v1") -> None:
        self.reply = reply
        self.version = version
        self.calls: list[tuple[str, str]] = []

    def complete(self, system: str, user: str) -> tuple[str, str]:
        self.calls.append((system, user))
        return self.reply, self.version
