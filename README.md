# BMS 参数配置 AI 助手

**基于原理图网表的保护阈值与均衡策略生成**

`#嘉立创EDA AI生态热身赛`

## 1. 场景与痛点

BMS（电池管理系统）开发中，参数配置高度依赖工程师经验。电芯数、过压 / 欠压 / 过流 / 过温阈值、均衡策略等参数需要根据电芯规格和采样电路手工推算，配置错误会导致保护失效或误动作。

本项目面向 BMS 固件工程师，提供一个参数配置助手：用户输入嘉立创 EDA 工程与电芯规格，助手输出一组可追溯到设计约束的参数配置。

## 2. 核心功能

- **网表解析**：通过嘉立创 EDA CLI 读取工程网表，识别采样电阻、基准电压、通信接口等与参数强相关的器件连接关系。
- **参数生成**：结合电芯规格生成保护阈值与均衡开启条件。
- **验证依据**：每项参数附带验证依据与校验结果，用户可以追问调整原因。

## 3. 模型接入

- 模型厂商：DeepSeek
- 接入方式：云端 API
- 运行记录：见 `tests/` 目录下各案例的模型名称、版本、测试样例、预期结果与运行命令

## 4. 预期交付与验证

- 助手源码
- 中文 README 与目标验收表
- 3 个可运行测试案例：三串、十三串、十六串 BMS 配置
- 项目演示视频（2 分 45 秒）：https://www.bilibili.com/video/BV1Cs2NzWEkA/
- 测试方法：`python -m unittest discover -s tests`，共 35 项
- 端到端验证：使用符合真实 BMS 拓扑的构造示例工程

## 5. 环境要求

- 嘉立创 EDA 专业版桌面客户端 v4.1.118 及以上（CLI 需 v4.1.70 以上）
- Python 3.10 及以上
- easyeda-cli Skill（可选，用于 CLI 驱动）

## 6. 安装步骤

```bash
git clone <repository-url>
cd bms-param-config-agent
pip install -r requirements.txt
```

## 7. 使用方法

三个可运行案例（NMC 13 串、LCO 3 串、LTO 16 串）全部使用公开文件即可复现，命令如下：

```bash
python -m bms_agent --cells 13
python -m bms_agent --cells 3 --chemistry LCO --threshold-table examples/public_sample_thresholds.json
python -m bms_agent --cells 16 --chemistry LTO --threshold-table examples/public_sample_thresholds.json
```

逐例预期结果（三条命令均输出 JSON，包含 9 项参数，每项带 `source` 字段说明数值来源）：

| 案例 | 阈值来源 | 运行后应看到的结果 |
|---|---|---|
| NMC 13 串 | 内置 `bms_agent/chemistry.py` | `"chemistry": "NMC"`、`"cells": 13`、`over_voltage` 4.25 V、`under_voltage` 3.0 V、`balance_start` 4.15 V |
| LCO 3 串 | `examples/public_sample_thresholds.json` | `"chemistry": "LCO"`、`"cells": 3`、`over_voltage` 4.3 V、`under_voltage` 2.75 V、`balance_start` 4.15 V |
| LTO 16 串 | `examples/public_sample_thresholds.json` | `"chemistry": "LTO"`、`"cells": 16`、`over_voltage` 2.8 V、`under_voltage` 1.6 V、`balance_start` 2.3 V |

其中 NMC 阈值内置于 `bms_agent/chemistry.py`，LCO 与 LTO 阈值来自仓库自带的公开示例表 `examples/public_sample_thresholds.json`。该表按公开电芯规格书的典型参数与常用保护设置整理，仅用于跑通流程，不是公司内部整定值，也不需要任何私有文件。

追加 `--explain` 可调用 DeepSeek 生成验证依据，需设置环境变量 `DEEPSEEK_API_KEY`：

```bash
python -m bms_agent --cells 13 --explain
```

若需接入自有阈值表，用 `--threshold-table` 指向自己的 JSON 文件，结构与 `examples/public_sample_thresholds.json` 中的 `models` 数组一致；文件不存在时命令直接报错并返回退出码 2，不使用猜测值替代。

单元测试与端到端验证：`python -m unittest discover -s tests`（共 35 项；公开仓库无私有表时，涉及私有表的 6 项测试自动跳过，其余 29 项全部通过）。各案例的具体运行命令、实测版本与预期结果见 `tests/README.md`。

## 8. 技术边界与数据说明

- 本项目开源的是 AI 助手工具本身，包括网表解析逻辑、模型调用逻辑与测试案例。
- 测试案例使用构造的示例工程，不包含任何客户真实项目或公司内部参数经验值。
- 公开示例阈值表 `examples/public_sample_thresholds.json` 替代私有数据供三个案例复现；公司内部完整多体系阈值表不随仓库分发，评委也无需私有文件即可核验全部案例。
- README 与验收表只描述验证方法，不公开参数推导过程。
- 参赛作品的知识产权归创作者所有；参赛者授权主办方免费使用作品图片、视频及资料用于赛事宣传与成果展示。

## 9. 统一参赛话题

`#嘉立创EDA AI生态热身赛`

## 许可证

Apache-2.0
