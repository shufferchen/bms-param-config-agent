"""化学体系保护阈值模型。

公开仓库内置 NMC（三元锂）一行阈值；LCO、LTO 两个案例所用的示例阈值放在
examples/public_sample_thresholds.json，可随仓库分发，仅用于跑通流程。
公司内部的完整多体系表属于私有资产，不随本仓库公开，需要时通过运行时读取
本地 JSON 加载（--threshold-table），数值不写入公开代码。
阈值单位：电压 mV，温度摄氏度。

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


# 公开的化学体系中文名映射（仅名称，不含阈值数值）
_DISPLAY_NAMES = {
    "LCO": "钴酸锂",
    "NMC": "三元锂",
    "LFP": "磷酸铁锂",
    "HVLi": "高压锂",
    "LTO": "钛酸锂",
    "SuperCap": "超级电容",
    "LiSOCl2": "锂亚硫酰氯",
    "NaIon": "钠离子",
    "PbA": "铅酸",
    "NiMH": "镍氢",
}


def get_thresholds(code: str = "NMC") -> ChemistryThresholds:
    """按代码名返回阈值；公开模块内置 NMC。

    支持别名 B-3.7V，由用户确认指向 NMC（三元锂）。
    其它体系请用 load_thresholds_from_table 指定阈值表路径。
    """
    normalized = code.upper().replace(" ", "")
    normalized = ALIASES.get(normalized, normalized)
    if normalized == "NMC":
        return NMC_THRESHOLDS
    raise ValueError(f"公开模块未内置该体系，请使用 --threshold-table 指定阈值表: {code}")


def load_thresholds_from_table(
    code: str,
    path: str,
) -> ChemistryThresholds:
    """从 JSON 阈值表加载指定体系。

    path 既可指向公开示例表 examples/public_sample_thresholds.json，
    也可指向本地私有表；数值不写入公开代码。
    表不存在时抛出 FileNotFoundError，调用方应明确报错，不得用猜测值替代。
    """
    import json
    from pathlib import Path

    table_path = Path(path)
    if not table_path.is_file():
        raise FileNotFoundError(f"阈值表不存在: {table_path}")

    with table_path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    normalized = code.upper().replace(" ", "")
    normalized = ALIASES.get(normalized, normalized)
    for row in data.get("models", []):
        if str(row.get("code", "")).upper() == normalized:
            return ChemistryThresholds(
                code=str(row["code"]),
                name=_DISPLAY_NAMES.get(row["code"], str(row["code"])),
                nominal_mv=int(row["nominal_mv"]),
                full_mv=int(row["full_mv"]),
                discharge_end_mv=int(row["discharge_end_mv"]),
                ov=int(row["ov"]),
                ov_release=int(row["ov_release"]),
                uv=int(row["uv"]),
                uv_release=int(row["uv_release"]),
                otc=int(row["otc"]),
                otd=int(row["otd"]),
                utc=int(row["utc"]),
                utd=int(row["utd"]),
                balance_start=int(row["balance_start"]),
            )
    raise ValueError(f"阈值表中未找到该体系: {code}")


def load_private_thresholds(
    code: str,
    path: str = "private/chemistry_full.json",
) -> ChemistryThresholds:
    """兼容旧调用：从本地私有表加载阈值，内部等价于 load_thresholds_from_table。"""
    return load_thresholds_from_table(code, path)
