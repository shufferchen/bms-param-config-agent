"""化学体系保护阈值模型。

公开范围仅包含赛事使用的 NMC（三元锂）一行。完整多体系表属于私有资产，
不随本仓库公开。阈值单位：电压 mV，温度摄氏度。

字段含义：
- ov / ov_release：过充保护点 / 过充解除点
- uv / uv_release：过放保护点 / 过放解除点
- otc / otd：充电过温 / 放电过温
- utc / utd：充电低温 / 放电低温
- balance_start：均衡启动电压；0 表示不启用均衡
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class ChemistryThresholds:
    """单一化学体系的保护阈值。"""

    code: str
    name: str
    nominal_mv: int
    full_mv: int
    discharge_end_mv: int
    ov: int
    ov_release: int
    uv: int
    uv_release: int
    otc: int
    otd: int
    utc: int
    utd: int
    balance_start: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# NMC（三元锂 NMC/NCA）模型，赛事样例使用。
# 数据来源：用户提供的化学体系阈值表第 2 行。
NMC_THRESHOLDS = ChemistryThresholds(
    code="NMC",
    name="三元锂",
    nominal_mv=3600,
    full_mv=4200,
    discharge_end_mv=3000,
    ov=4250,
    ov_release=4100,
    uv=3000,
    uv_release=3200,
    otc=50,
    otd=60,
    utc=0,
    utd=-20,
    balance_start=4150,
)


# 别名映射：用户确认"B-3.7V 三元锂"即 NMC。
# 标称电压 3600mV 属 NMC；表中 3700mV 对应 LCO（钴酸锂），不是本赛事所用体系。
ALIASES = {
    "B-3.7V": "NMC",
    "B37": "NMC",
}


def get_thresholds(code: str = "NMC") -> ChemistryThresholds:
    """按代码名返回阈值；公开模块目前仅提供 NMC。

    支持别名 B-3.7V，由用户确认指向 NMC（三元锂）。
    """
    normalized = code.upper().replace(" ", "")
    normalized = ALIASES.get(normalized, normalized)
    if normalized == "NMC":
        return NMC_THRESHOLDS
    raise ValueError(f"公开模块不支持的化学体系: {code}")
