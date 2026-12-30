"""命令行入口回归测试。

确保 README 与运行记录中写的 python -m bms_agent 命令真实可用。
测试过程不向终端打印参数结果，避免阈值表随测试日志外泄。
三个公开可运行案例（NMC 13 串、LCO 3 串、LTO 16 串）都在这里覆盖。
"""

import contextlib
import io
import unittest
from pathlib import Path

from bms_agent.__main__ import main

SAMPLE_TABLE = Path(__file__).parent.parent / "examples" / "public_sample_thresholds.json"


def run_cli(argv: list[str]) -> int:
    """执行命令行入口并丢弃其标准输出，只返回退出码。"""
    with contextlib.redirect_stdout(io.StringIO()):
        return main(argv)


class CommandLineTest(unittest.TestCase):
    def test_public_examples(self) -> None:
        """三个公开案例都能在只有仓库的情况下跑通。"""
        self.assertEqual(run_cli(["--cells", "13"]), 0)
        for cells, chemistry in (("3", "LCO"), ("16", "LTO")):
            code = run_cli([
                "--cells", cells,
                "--chemistry", chemistry,
                "--threshold-table", str(SAMPLE_TABLE),
            ])
            self.assertEqual(code, 0)

    def test_table_resolution(self) -> None:
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            bad = main([
                "--cells", "16",
                "--chemistry", "LTO",
                "--threshold-table", "examples/not_exist.json",
            ])
        self.assertEqual(bad, 2)
        self.assertIn("阈值表不存在", err.getvalue())

        # 私有表存在时，继续验证扩展路径
        private = Path("private/chemistry_full.json")
        if not private.is_file():
            self.skipTest("本地私有表不在公开仓库中")
        code = run_cli([
            "--cells", "16",
            "--chemistry", "LTO",
            "--threshold-table", str(private),
        ])
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
