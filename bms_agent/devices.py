"""器件识别模块。

从结构化网表里识别 BMS 相关器件：采样电阻、模拟前端（AFE）、主控 MCU。

识别依据全部来自网表已有字段（位号、Value、型号、Datasheet、引脚网络名），
不引入任何公司内部参数经验值。规则以关键词模式实现，便于评审复现。
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum

from .netlist import Component, Netlist


class DeviceCategory(str, Enum):
    """器件类别。"""

    SENSE_RESISTOR = "sense_resistor"
    ANALOG_FRONT_END = "analog_front_end"
    MICROCONTROLLER = "microcontroller"


@dataclass(frozen=True)
class DeviceMatch:
    """器件识别结果。"""

    designator: str
    category: DeviceCategory
    evidence: str

    def to_dict(self) -> dict[str, str]:
        return {
            "designator": self.designator,
            "category": self.category.value,
            "evidence": self.evidence,
        }


# 采样电阻的阻值模式：毫欧（如 1mR）或小数欧姆（如 0.001R、0.002 Ohm）
_SENSE_RESISTOR_PATTERN = re.compile(
    r"(?i)(^\s*\d+(?:\.\d+)?\s*m\s*ohm|^\s*\d+(?:\.\d+)?\s*m\s*r|^\s*0\.\d+\s*ohm|^\s*0\.\d+\s*r\b)"
)
# 模拟前端型号关键词
_AFE_KEYWORDS = ("bq769", "bq78", "ltc681", "ltc680", "isl942", "mc33771")
# 主控 MCU 型号关键词
_MCU_KEYWORDS = ("stm32", "gd32", "esp32", "atmel", "msp430", "nrf52", "ch32", "hc32")


def _is_sense_resistor(comp: Component) -> bool:
    """判断采样电阻：位号以 R 开头，且阻值为毫欧级。"""
    if not comp.designator.upper().startswith("R"):
        return False
    return bool(_SENSE_RESISTOR_PATTERN.search(comp.value))


def _is_afe(comp: Component) -> bool:
    """判断模拟前端：型号或数据手册含 AFE 芯片关键词。"""
    text = f"{comp.manufacturer_part} {comp.value} {comp.datasheet}".lower()
    return any(keyword in text for keyword in _AFE_KEYWORDS)


def _is_mcu(comp: Component) -> bool:
    """判断主控 MCU：型号或数据手册含 MCU 关键词。"""
    text = f"{comp.manufacturer_part} {comp.value} {comp.datasheet}".lower()
    return any(keyword in text for keyword in _MCU_KEYWORDS)


def identify_devices(netlist: Netlist) -> list[DeviceMatch]:
    """遍历网表并识别 BMS 相关器件。"""
    matches: list[DeviceMatch] = []
    for comp in netlist.components.values():
        if _is_sense_resistor(comp):
            matches.append(
                DeviceMatch(comp.designator, DeviceCategory.SENSE_RESISTOR, f"Value={comp.value}")
            )
        elif _is_afe(comp):
            matches.append(
                DeviceMatch(
                    comp.designator,
                    DeviceCategory.ANALOG_FRONT_END,
                    f"型号/手册={comp.manufacturer_part or comp.value}",
                )
            )
        elif _is_mcu(comp):
            matches.append(
                DeviceMatch(
                    comp.designator,
                    DeviceCategory.MICROCONTROLLER,
                    f"型号/手册={comp.manufacturer_part or comp.value}",
                )
            )
    return sorted(matches, key=lambda m: m.designator)
