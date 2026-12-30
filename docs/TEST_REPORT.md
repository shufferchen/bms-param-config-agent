# 测试运行报告

`#嘉立创EDA AI生态热身赛`

本报告汇总 BMS 参数配置 AI 助手的可运行测试案例与模型实测记录，供评审核验。

## 1. 项目信息

- 项目名称：BMS 参数配置 AI 助手——基于原理图网表的保护阈值与均衡策略生成
- 赛道：AI Agent 赛道
- 模型厂商：DeepSeek
- 仓库：https://github.com/shufferchen/bms-param-config-agent

## 2. 测试案例清单

| 案例 | 化学体系 | 串数 | 参数数量 | 结果 | 完整记录 |
|---|---|---|---|---|---|
| 1 | 三元锂 NMC | 13 | 9 | 通过 | `tests/runs/deepseek_nmc13.json` |
| 2 | 钴酸锂 LCO | 3 | 9 | 通过 | `tests/runs/deepseek_lco3.json` |
| 3 | 钛酸锂 LTO | 16 | 9 | 通过 | `tests/runs/deepseek_lto16.json` |

三个案例均完成真实 DeepSeek API 调用，模型返回版本标识 `deepseek-flash`。

## 3. 模型运行记录（赛事要求字段）

| 字段 | 内容 |
|---|---|
| 厂商 | DeepSeek |
| 模型 | deepseek-chat |
| 实测版本标识 | deepseek-flash |
| 测试样例 | 13 串 NMC、3 串 LCO、16 串 LTO 保护参数验证依据生成 |
| 预期结果 | 逐项说明参数验证方法，不编造未给出的数值 |
| 运行命令 | 见各案例 JSON 的 command 字段 |

## 4. 模块与测试覆盖

| 模块 | 职责 | 测试文件 |
|---|---|---|
| `bms_agent/netlist.py` | 网表解析、网络与引脚映射 | `tests/test_netlist.py` |
| `bms_agent/devices.py` | 采样电阻/AFE/MCU 识别 | `tests/test_devices.py` |
| `bms_agent/params.py` | 可追溯的保护参数计算 | `tests/test_params.py` |
| `bms_agent/chemistry.py` | 化学体系阈值模型加载 | `tests/test_chemistry.py`、`tests/test_private_table.py` |
| `bms_agent/llm.py` | DeepSeek 客户端 | `tests/test_llm.py` |
| `bms_agent/explain.py` | 验证依据生成 | `tests/test_llm.py` |
| `bms_agent/__main__.py` | 命令行入口 | `tests/test_cli.py` |

单元测试共 35 项，在本地全部通过；在没有私有表的公开仓库副本中运行同一命令，涉及私有表的 6 项自动跳过，其余 29 项全部通过。复现命令为 `python -m unittest discover -s tests`。

## 5. 数据边界说明

- 公开仓库内置 NMC（三元锂）一行阈值，并在 `examples/public_sample_thresholds.json` 提供 LCO、LTO 的公开示例阈值，用于赛事样例复现。
- 示例阈值按公开电芯规格典型值整理，与本地私有目录中的完整多体系表及模型完整输出不同，私有资产不随仓库公开。
- 公开运行记录只含元数据与结果摘要，不含具体阈值数值。

## 6. 复现说明

1. 安装依赖并克隆公开仓库。
2. 如需 `--explain`，设置环境变量 `DEEPSEEK_API_KEY`。
3. NMC 案例可直接运行；LCO/LTO 案例通过 `--threshold-table examples/public_sample_thresholds.json` 加载公开示例阈值。三个案例均无需私有文件即可跑通。
4. 各案例的模型输出均基于本地计算的阈值，模型只生成解释文本，不产生数值。
