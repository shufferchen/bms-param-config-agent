"""命令行入口：让 README 与运行记录中的命令可被评委直接复现。

支持两种模式：
1. 仅输出参数：python -m bms_agent --cells 13
2. 生成解释：python -m bms_agent --cells 13 --explain
3. 非内置体系：用 --threshold-table 指向阈值表，例如公开示例表
   examples/public_sample_thresholds.json（LCO、LTO 两例），
   或自己的本地私有表。公开仓库可零私有文件跑通三个案例。
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .chemistry import get_thresholds, load_thresholds_from_table
from .explain import generate_explanation
from .llm import DeepSeekClient
from .params import compute_chemistry_protection


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m bms_agent",
        description="BMS 参数配置 AI 助手：输出保护参数，并可调用 DeepSeek 生成验证依据",
    )
    parser.add_argument("--cells", type=int, required=True, help="电池串数")
    parser.add_argument("--chemistry", default="NMC", help="化学体系代码，默认 NMC")
    parser.add_argument(
        "--threshold-table",
        "--private-table",
        dest="threshold_table",
        default=None,
        help="阈值表 JSON 路径，仅非内置体系需要；可用 examples/public_sample_thresholds.json 或本地私有表",
    )
    parser.add_argument("--explain", action="store_true", help="调用 DeepSeek 生成验证依据")
    parser.add_argument("--output", default=None, help="结果 JSON 输出路径")
    return parser


def resolve_model(args: argparse.Namespace):
    """按参数选择内置阈值或外部阈值表（公开示例表 / 本地私有表）。"""
    if args.threshold_table:
        return load_thresholds_from_table(args.chemistry, str(args.threshold_table))
    return get_thresholds(args.chemistry)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return run(args)
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        # 报错只给原因，不输出调用栈；宁可停下，也不返回一个错误的结果。
        print(f"错误: {exc}", file=sys.stderr)
        return 2


def run(args: argparse.Namespace) -> int:
    model = resolve_model(args)
    values = compute_chemistry_protection(args.chemistry, model=model)

    result: dict[str, object] = {
        "chemistry": model.code,
        "chemistry_name": model.name,
        "cells": args.cells,
        "parameters": [item.to_dict() for item in values],
    }

    if args.explain:
        reply, version, _ = generate_explanation(
            DeepSeekClient.from_env(), args.cells, args.chemistry, model=model
        )
        result["model_vendor"] = "DeepSeek"
        result["model_version"] = version
        result["explanation"] = reply

    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(text + "\n", encoding="utf-8")
        print(f"结果已写入 {args.output}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
