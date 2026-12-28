"""命令行入口回归测试。

确保 README 与运行记录中写的 python -m bms_agent 命令真实可用。
测试过程不向终端打印参数结果，避免私有阈值表随测试日志外泄。
"""

import contextlib
import io
import unittest

from bms_agent.__main__ import main


def run_cli(argv: list[str]) -> int:
    """执行命令行入口并丢弃其标准输出，只返回退出码。"""
    with contextlib.redirect_stdout(io.StringIO()):
        return main(argv)


class CommandLineTest(unittest.TestCase):
    def test_nmc_parameters(self) -> None:
        code = run_cli(["--cells", "13"])
        self.assertEqual(code, 0)

    def test_private_table_resolution(self) -> None:
        from pathlib import Path

        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            bad = main([
                "--cells", "16",
                "--chemistry", "LTO",
                "--private-table", "private/not_exist.json",
            ])
        self.assertEqual(bad, 2)
        self.assertIn("私有阈值表不存在", err.getvalue())

        path = Path("private/chemistry_full.json")
        if not path.is_file():
            self.skipTest("私有阈值表不在公开仓库中")

        code = run_cli([
            "--cells", "16",
            "--chemistry", "LTO",
            "--private-table", str(path),
        ])
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
