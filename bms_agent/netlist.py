"""网表解析模块。

解析嘉立创 EDA CLI 导出的 JLCEDA 格式网表 JSON，
把原始 components 对象转换为结构化数据，供器件识别与参数生成使用。

原始网表示例结构：
{
  "version": "2.0.0",
  "components": {
    "<uuid>": {
      "props": {"Designator": "U1", "Value": "...", "Datasheet": "...", ...},
      "pinInfoMap": {"1": {"name": "GND", "number": "1", "net": "GND"}, ...}
    }
  }
}
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class PinInfo:
    """引脚信息。"""

    number: str
    name: str
    net: str
    pin_class: str = ""

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "PinInfo":
        return cls(
            number=str(raw.get("number", "")),
            name=str(raw.get("name", "")),
            net=str(raw.get("net", "")),
            pin_class=str(raw.get("pinClass", "")),
        )


@dataclass
class Component:
    """器件信息。"""

    designator: str
    value: str
    manufacturer_part: str
    datasheet: str
    footprint: str
    pins: dict[str, PinInfo] = field(default_factory=dict)
    raw_props: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "Component":
        props = raw.get("props") or {}
        pins: dict[str, PinInfo] = {}
        for pin_key, pin_raw in (raw.get("pinInfoMap") or {}).items():
            pins[str(pin_key)] = PinInfo.from_dict(pin_raw or {})

        return cls(
            designator=str(props.get("Designator", "")),
            value=str(props.get("Value", "")),
            manufacturer_part=str(props.get("Manufacturer Part", "")),
            datasheet=str(props.get("Datasheet", "")),
            footprint=str(props.get("FootprintName", "")),
            pins=pins,
            raw_props=props,
        )

    @property
    def nets(self) -> set[str]:
        """返回该器件关联的所有非空网络名。"""
        return {pin.net for pin in self.pins.values() if pin.net}


@dataclass
class Netlist:
    """结构化网表。"""

    version: str
    components: dict[str, Component] = field(default_factory=dict)

    @classmethod
    def from_json(cls, path: str | Path) -> "Netlist":
        """从 JSON 文件加载网表。"""
        with Path(path).open("r", encoding="utf-8") as handle:
            return cls.from_dict(json.load(handle))

    @classmethod
    def from_json_string(cls, text: str) -> "Netlist":
        """从 JSON 字符串加载网表。"""
        return cls.from_dict(json.loads(text))

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "Netlist":
        """从字典加载网表。"""
        components: dict[str, Component] = {}
        for uuid, comp_raw in (raw.get("components") or {}).items():
            components[str(uuid)] = Component.from_dict(comp_raw or {})

        return cls(version=str(raw.get("version", "")), components=components)

    @property
    def designators(self) -> list[str]:
        """返回所有非空位号，按字母数字排序。"""
        return sorted(c.designator for c in self.components.values() if c.designator)

    def net_to_pins(self) -> dict[str, list[tuple[str, PinInfo]]]:
        """构建网络名到 (位号, 引脚) 列表的映射。"""
        result: dict[str, list[tuple[str, PinInfo]]] = {}
        for comp in self.components.values():
            for pin in comp.pins.values():
                if pin.net:
                    result.setdefault(pin.net, []).append((comp.designator, pin))
        return result

    def find_by_designator(self, designator: str) -> Component | None:
        """按位号查找器件。"""
        for comp in self.components.values():
            if comp.designator == designator:
                return comp
        return None

    def summary(self) -> dict[str, int]:
        """返回网表统计信息。"""
        pin_count = sum(len(c.pins) for c in self.components.values())
        return {
            "components": len(self.components),
            "pins": pin_count,
            "nets": len(self.net_to_pins()),
        }
