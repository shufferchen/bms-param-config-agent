#!/usr/bin/env bash
# 录制彩排脚本：按顺序打印脚本中的命令，供逐条核对。
# 用法：bash tools/rehearsal.sh
# 本脚本只打印命令，不执行、不联网、不触碰密钥。

set -u

echo "镜头一"
echo "python -m bms_agent --cells 13"
echo
echo "镜头二（真实调用 DeepSeek，需 DEEPSEEK_API_KEY）"
echo 'python -m bms_agent --cells 13 --explain'
echo
echo "镜头三（私有表不展示内容）"
echo "python -m bms_agent --cells 16 --chemistry LTO --private-table private/chemistry_full.json"
echo
echo "镜头四"
echo "python -m unittest discover -s tests"
echo
echo "镜头五 第一段"
echo "python -m bms_agent --cells 16 --chemistry LTO --private-table private/not_exist.json"
echo
echo "镜头五 第二段（在已清空密钥的新终端执行）"
echo 'python -m bms_agent --cells 13 --explain'
echo
echo "清空密钥命令"
echo "PowerShell: \$env:DEEPSEEK_API_KEY = \$null"
echo "Git Bash:   unset DEEPSEEK_API_KEY"
