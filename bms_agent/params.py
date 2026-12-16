"""BMS 保护参数计算模块。

所有输出参数都带来源字段（source），确保可追溯、可核验：
- 来自电芯规格书的字段直接引用规格值；
- 派生阈值由用户在规则表中显式配置偏移量，模块不内置未经公开验证的经验系数。

设计约束：网表本身不含电芯规格，因此电芯参数由调用方以 CellSpec 提供。
本模块不猜测"B-3.7V 三元锂化学模型"的具体系数；若用户提供该模型公式，
可替换 compute_protection() 中的规则表实现。
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class CellSpec:
    """电芯规格（来自公开规格书或用户提供数据）。"""

    model: str
    nominal_voltage: float
    capacity_ah: float
    charge_cutoff_voltage: float
    discharge_cutoff_voltage: float
    max_charge_current_a: float
    max_discharge_current_a: float

    @classmethod
    def eve_inr21700_50e(cls) -> "CellSpec":
        """EVE INR21700/50E 规格（公开规格书 V2.0 与用户图片一致）。"""
        return cls(
            model="INR21700/50E",
            nominal_voltage=3.65,
            capacity_ah=5.0,
            charge_cutoff_voltage=4.20,
            discharge_cutoff_voltage=2.50,
            max_charge_current_a=10.0,
            max_discharge_current_a=15.0,
        )


@dataclass(frozen=True)
class ProtectionRule:
    """单条保护阈值规则。"""

    name: str
    mode: str           # "cutoff" 直接取规格截止值；"offset" 按偏移量派生
    offset: float = 0.0  # offset 模式下的偏移，单位为电压 V 或电流 A
    source: str = ""     # 规则依据说明

    def apply(self, spec: CellSpec) -> tuple[float, str]:
        """按规则计算阈值，返回 (数值, 来源说明)。"""
        if self.mode == "cutoff":
            if self.name == "over_voltage":
                return spec.charge_cutoff_voltage, f"电芯规格书充电截止电压 {spec.charge_cutoff_voltage}V"
            if self.name == "under_voltage":
                return spec.discharge_cutoff_voltage, f"电芯规格书放电截止电压 {spec.discharge_cutoff_voltage}V"
            if self.name == "over_charge_current":
                return spec.max_charge_current_a, f"电芯规格书最大充电电流 {spec.max_charge_current_a}A"
            if self.name == "over_discharge_current":
                return spec.max_discharge_current_a, f"电芯规格书最大放电电流 {spec.max_discharge_current_a}A"
        if self.mode == "offset":
            base = _base_for(self.name, spec)
            return base + self.offset, f"{base} 加用户配置偏移 {self.offset:+}，规则依据：{self.source}"
        raise ValueError(f"不支持的规则组合: name={self.name}, mode={self.mode}")


def _base_for(name: str, spec: CellSpec) -> float:
    """为 offset 模式提供基准值。"""
    bases = {
        "over_voltage": spec.charge_cutoff_voltage,
        "under_voltage": spec.discharge_cutoff_voltage,
        "over_charge_current": spec.max_charge_current_a,
        "over_discharge_current": spec.max_discharge_current_a,
    }
    if name not in bases:
        raise ValueError(f"不支持的阈值名称: {name}")
    return bases[name]


# 默认规则表：每条规则的来源都是用户可核验的规格值，偏移留空（0）
# 用户未提供"B-3.7V 模型"公式前，不填入任何经验偏移。
DEFAULT_RULES: tuple[ProtectionRule, ...] = (
    ProtectionRule("over_voltage", "cutoff", source="默认取充电截止电压"),
    ProtectionRule("under_voltage", "cutoff", source="默认取放电截止电压"),
    ProtectionRule("over_charge_current", "cutoff", source="默认取最大充电电流"),
    ProtectionRule("over_discharge_current", "cutoff", source="默认取最大放电电流"),
)


@dataclass(frozen=True)
class ProtectionValue:
    """带来源的参数值。"""

    name: str
    value: float
    unit: str
    source: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _unit_for(name: str) -> str:
    return "V" if "voltage" in name else "A"


def compute_protection(
    spec: CellSpec,
    rules: tuple[ProtectionRule, ...] = DEFAULT_RULES,
) -> list[ProtectionValue]:
    """按规则表计算保护阈值。"""
    results: list[ProtectionValue] = []
    for rule in rules:
        value, source = rule.apply(spec)
        results.append(ProtectionValue(rule.name, value, _unit_for(rule.name), source))
    return results


def compute_chemistry_protection(
    code: str = "NMC",
    model: "ChemistryThresholds | None" = None,
) -> list[ProtectionValue]:
    """按化学体系阈值模型生成保护参数。

    与 compute_protection 的区别：本函数直接采用化学模型的阈值，
    包括过充/过放恢复点、温度保护与均衡启动点，来源可追溯到模型表。

    model 参数允许传入从私有表加载的阈值；为 None 时才使用内置 NMC。
    """
    from .chemistry import ChemistryThresholds, get_thresholds

    if model is None:
        model = get_thresholds(code)
    source = f"化学体系阈值模型 {model.code}（{model.name}）"
    return [
        ProtectionValue("over_voltage", model.ov / 1000, "V", f"{source}：OV {model.ov}mV"),
        ProtectionValue("over_voltage_release", model.ov_release / 1000, "V", f"{source}：OV恢复 {model.ov_release}mV"),
        ProtectionValue("under_voltage", model.uv / 1000, "V", f"{source}：UV {model.uv}mV"),
        ProtectionValue("under_voltage_release", model.uv_release / 1000, "V", f"{source}：UV恢复 {model.uv_release}mV"),
        ProtectionValue("charge_over_temp", float(model.otc), "°C", f"{source}：OTC {model.otc}°C"),
        ProtectionValue("discharge_over_temp", float(model.otd), "°C", f"{source}：OTD {model.otd}°C"),
        ProtectionValue("charge_under_temp", float(model.utc), "°C", f"{source}：UTC {model.utc}°C"),
        ProtectionValue("discharge_under_temp", float(model.utd), "°C", f"{source}：UTD {model.utd}°C"),
        ProtectionValue("balance_start", model.balance_start / 1000, "V", f"{source}：均衡启动 {model.balance_start}mV"),
    ]
