"""验证依据生成模块。

把 NMC 化学模型的保护阈值交给大模型，生成面向 BMS 工程师的验证依据说明。
模型输出仅作解释文本；数值本身来自可追溯的参数表，不由模型编造。
"""

from __future__ import annotations

from .llm import LLMClient, ModelRunRecord
from .params import ProtectionValue, compute_chemistry_protection

SYSTEM_PROMPT = (
    "你是 BMS 参数配置助手。用户会给出一组来自化学体系阈值模型的保护参数。"
    "请只依据给定数值说明每项参数的用途与验证方法，不要编造未给出的数值，"
    "不要输出公司内部推导过程。"
)


def build_user_prompt(
    values: list[ProtectionValue],
    cells: int,
    model: "ChemistryThresholds | None" = None,
) -> str:
    """构造模型输入，只包含参数值与来源，不含私有推导逻辑。"""
    from .chemistry import ChemistryThresholds, NMC_THRESHOLDS

    active = model or NMC_THRESHOLDS
    lines = [f"电池包为 {cells} 串{active.name}（{active.code}）。保护参数如下："]
    for item in values:
        lines.append(f"- {item.name}: {item.value} {item.unit}（来源：{item.source}）")
    lines.append("请逐项说明验证方法，并指出哪些参数需要结合采样链路实测复核。")
    return "\n".join(lines)


def generate_explanation(
    client: LLMClient,
    cells: int,
    code: str = "NMC",
    model: "ChemistryThresholds | None" = None,
) -> tuple[str, str, list[ProtectionValue]]:
    """生成验证依据说明。

    返回 (模型文本, 模型版本, 参数列表)。参数由本地模型计算，模型只做解释。
    model 允许传入从私有表加载的阈值，用于非内置化学体系。
    """
    from .chemistry import ChemistryThresholds

    values = compute_chemistry_protection(code, model=model)
    prompt = build_user_prompt(values, cells, model=model)
    reply, version = client.complete(SYSTEM_PROMPT, prompt)
    return reply, version, values


def make_run_record(
    model: str,
    version: str,
    cells: int,
) -> ModelRunRecord:
    """生成赛事要求的模型运行记录。"""
    return ModelRunRecord(
        vendor="DeepSeek",
        model=model,
        version=version,
        test_case=f"{cells}串 NMC 保护参数验证依据生成",
        expected="输出包含每项参数的验证方法，且不编造未给出的数值",
        command="python -m bms_agent --cells <串数> --explain",
    )
