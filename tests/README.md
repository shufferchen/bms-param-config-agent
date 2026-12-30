# 测试案例说明

本目录包含三个可运行测试案例，分别覆盖三串、十三串、十六串 BMS 配置。

## 统一话题

`#嘉立创EDA AI生态热身赛`

## 模型运行记录

三个案例已完成真实 API 调用，记录位于 `runs/` 目录：

- `runs/deepseek_nmc13.json`：13 串 NMC，实测版本 deepseek-flash，输出 3297 字符
- `runs/deepseek_lco3.json`：3 串 LCO，实测版本 deepseek-flash，输出 2748 字符
- `runs/deepseek_lto16.json`：16 串 LTO，实测版本 deepseek-flash，输出 3568 字符

每份记录包含厂商、模型名称、实测版本、测试样例、预期结果、运行命令与结果状态。LCO/LTO 的公开复现使用示例阈值表，数值取自公开电芯规格典型值，与私有运行记录中的整定值不同。

三个案例的公开复现命令：

```bash
python -m bms_agent --cells 13
python -m bms_agent --cells 3 --chemistry LCO --threshold-table examples/public_sample_thresholds.json
python -m bms_agent --cells 16 --chemistry LTO --threshold-table examples/public_sample_thresholds.json
```

追加 `--explain` 可调用 DeepSeek 生成验证依据，该参数需要环境变量 `DEEPSEEK_API_KEY`；未设置时仅能输出本地计算的参数，不会触发 API 调用。`--threshold-table` 也支持指向本地私有 JSON 表，表不存在时直接报错并返回退出码 2。

## 技术边界

测试工程使用构造的示例工程，不包含客户真实项目。参数值取自公开电芯规格范围，不涉及公司内部参数推导过程。
