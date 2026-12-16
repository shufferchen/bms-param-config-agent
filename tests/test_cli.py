"""命令行入口回归测试。

确保 README 与运行记录中写的 python -m bms_agent 命令真实可用。
"""

import unittest

from bms_agent.__main__ import main


class CommandLineTest(unittest.TestCase):
    def test_nmc_parameters(self) -> None:
        code = main(["--cells", "13"])
        self.assertEqual(code, 0)

    def test_private_table_resolution(self) -> None:
        from pathlib import Path

        path = Path("private/chemistry_full.json")
        if not path.is_file():
            self.skipTest("私有阈值表不在公开仓库中")

        code = main([
            "--cells", "16",
            "--chemistry", "LTO",
            "--private-table", str(path),
        ])
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
