# Quantitative Financial Markets, Pricing & Microstructure Lab

**《量化金融市场、资产定价与微观结构 20 讲》** 是面向买方量化研究员和 Quant AI Agent 工程师的中文实战教材。从无套利与收益率曲线出发，贯穿衍生品、风险管理、市场微观结构、执行交易和投研工具工程。核心金融与工程术语保留英文，便于与论文、系统接口和面试语言对应。

每章按照六段组织：买方场景、主控公式与符号、手算例子、完整 Python 代码、三个工程边界和三组面试问答。示例使用内置或模拟数据，不需要付费行情或交易账户。

**[阅读完整教材](book.md) · [按章节阅读](chapters/) · [运行示例](examples/) · [MIT 许可证](LICENSE)**

## 内容目录

### 第一篇：金融市场基础与资产定价

| 章节 | 主题 |
| --- | --- |
| [01](chapters/chapter_01.md) | 金融市场全景、买方生态与无套利定价 |
| [02](chapters/chapter_02.md) | 货币时间价值与收益率曲线 Bootstrapping |
| [03](chapters/chapter_03.md) | 股票估值、因子模型与横截面 Alpha |
| [04](chapters/chapter_04.md) | 固定收益定价、久期、凸性与对冲 |

### 第二篇：衍生品定价与动态对冲

| 章节 | 主题 |
| --- | --- |
| [05](chapters/chapter_05.md) | 远期、期货、基差与展期 |
| [06](chapters/chapter_06.md) | 互换的现金流与估值 |
| [07](chapters/chapter_07.md) | 期权收益、平价与二叉树 |
| [08](chapters/chapter_08.md) | Black–Scholes–Merton 与 Monte Carlo |
| [09](chapters/chapter_09.md) | 五大 Greeks 与 Delta-Gamma 动态对冲 |
| [10](chapters/chapter_10.md) | 隐含波动率微笑、曲面与随机波动 |

### 第三篇：另类投资、信用风险与跨资产配置

| 章节 | 主题 |
| --- | --- |
| [11](chapters/chapter_11.md) | 信用衍生品与违约风险建模 |
| [12](chapters/chapter_12.md) | 大宗商品与外汇市场定价 |
| [13](chapters/chapter_13.md) | 另类投资与对冲基金核心策略 |
| [14](chapters/chapter_14.md) | 现代组合优化与风险管理 |

### 第四篇：市场微观结构、执行交易与买方工程

| 章节 | 主题 |
| --- | --- |
| [15](chapters/chapter_15.md) | 限价订单簿与做市商 |
| [16](chapters/chapter_16.md) | 市场冲击、滑点与最优执行 |
| [17](chapters/chapter_17.md) | 回测陷阱与 Point-in-Time |
| [18](chapters/chapter_18.md) | 事件冲击、波动率与流动性突变 |
| [19](chapters/chapter_19.md) | 买方数据工程：SQL、接口与 MCP 封装 |
| [20](chapters/chapter_20.md) | 端到端工具箱：定价、对冲与执行 |

## 快速开始

需要 **Python 3.9 或更新版本**。克隆仓库后，在仓库根目录创建虚拟环境并安装科学计算依赖：

```bash
git clone https://github.com/Tsien4763/empirical_fin.git
cd empirical_fin
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows 可将激活命令改为 `.venv\Scripts\activate`。然后运行任意章节脚本，例如 Delta-Gamma 对冲：

```bash
python examples/chapter_09.py
```

每个 `examples/chapter_NN.py` 对应章节中的完整代码块，可单独运行。模拟结果会随依赖版本和浮点实现出现细微差异。运行全部示例及 MCP 冒烟测试：

```bash
python scripts/verify_examples.py
python scripts/verify_mcp.py
```

`verify_examples.py` 在临时目录逐个执行 20 个脚本并检查退出码；它不能替代对金融模型、统计假设和真实市场数据的独立验证。

## 项目结构

```text
book.md                 全书合订本
chapters/               分章 Markdown
examples/               与各章代码块对应的独立 Python 脚本
quant_mcp_server.py     本地 MCP stdio 教学服务
scripts/                示例与 MCP 冒烟测试
requirements.txt        Python 依赖
LICENSE                 MIT 许可证
```

## MCP 教学服务

运行 `python quant_mcp_server.py` 可启动本地标准输入/输出服务。它暴露 `price_hedge_cost` 工具：输入欧式看涨期权参数、带符号持仓与成本参数，输出 BSM 理论价格、股票 Delta 对冲量和估算执行成本；可通过 `tools/list` 获取参数 schema。运行 `python scripts/verify_mcp.py` 可检查初始化、工具发现、定价调用及无效输入处理。

该服务是 **MCP 2025-06-18 的有限教学子集**，覆盖初始化、`notifications/initialized`、`ping`、工具发现和调用。它通过本地 JSON-RPC 冒烟测试，尚未完成完整协议一致性或第三方客户端互操作认证，也未实现 HTTP 传输、认证、限流和生产监控。服务只做模拟计算，**不会连接券商或下单**。协议细节可参考官方[生命周期](https://modelcontextprotocol.io/specification/2025-06-18/basic/lifecycle)、[工具](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)和 [stdio 传输](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports)规范。

## 使用边界

教材的价格、收益、流动性和风险数据均为教学示例；模型依赖文中列出的假设，代码不构成投资建议或可直接用于实盘的交易系统。实际研究与部署应独立核对数据时间、合约规则、成本、模型参数和风险控制。

## 许可证

本仓库以 [MIT License](LICENSE) 发布。Copyright © 2026 Tsien4763。
