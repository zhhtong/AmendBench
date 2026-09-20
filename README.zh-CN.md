# AmendBench

[English](README.md) | [简体中文](README.zh-CN.md)

**用于评估临床试验方案修订下游影响的可追溯、人工负责型工作流。**

[![CI](https://github.com/zhhtong/AmendBench/actions/workflows/ci.yml/badge.svg)](https://github.com/zhhtong/AmendBench/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Status](https://img.shields.io/badge/status-research%20prototype-orange)

> [!IMPORTANT]
> 本项目使用合成且与示例规则对齐的数据，仅用于研究与教育。它不是经过验证的临床、法律、法规或生产决策系统，也不能用于判断研究是否合规。

AmendBench 比较两个临床试验方案版本，把受控变更转化为可复核的影响工作包：受影响的文件和流程、责任角色、必要行动、方案与政策证据、风险原因，以及在上下文或规则不足时必须进入的人工升级路径。项目可以在本地运行，不要求大模型 API 或外部服务。

## 当前可以评估什么

- 确定性的方案版本差异和受控变更类别。
- 每项发现对应的方案原文片段和带版本的政策证据。
- 将变更路由到受影响文件、责任人和必要行动的 Impact Graph。
- 对缺失、冲突、过期或超出范围的规则采用 fail-closed 人工升级。
- 人工处置、哈希链审计记录、合成基准案例、HTTP API 和 Docker 演示。

## 30 秒启动

需要已安装 Docker Desktop：

```powershell
git clone https://github.com/zhhtong/AmendBench.git
cd AmendBench
docker compose up --build
```

打开 `http://127.0.0.1:8000`，选择 **Load oncology demo**，然后点击 **Run impact assessment**。

也可以直接使用 Python 3.11+：

```powershell
python -m pip install -e .
python -m app.main
```

## 为什么需要这种工作流

临床试验方案修订可能影响知情同意书、eCRF、中心培训、访视计划、统计分析和治理流程。受监管场景需要的不只是一个看似合理的答案，而是能够展示证据、解释路由逻辑并把高风险情况交给适当人员复核的过程。

AmendBench 的核心输出是**影响工作包**：

```text
方案变更 → 风险原因 → 受影响文件 → 责任角色 → 必要行动 → 规则证据 → 人工审核
```

当前实现是一个确定性、受控的治理基线。未来的模型或 RAG 组件可以提出候选变更，但只有受控政策层能够创建工作包或释放工作流行动；缺少上下文、规则冲突、规则过期或无匹配规则时，系统会创建人工升级任务，而不是静默输出“无影响”。

## 研究资产

- 六个完全合成、与示例规则对齐的种子基准案例，用于回归测试，不是独立测试集。
- 八个合成挑战案例，覆盖歧义、多变更输入、未配置管辖范围、证据缺口、矛盾条款和指令注入。
- 两层模拟审核者标注与裁决，明确标记为非真实专家证据。
- 独立专家、基线/消融和人因研究的评估方案。
- 模型卡、威胁模型、来源策略、审计链和受控出站工作流边界。

种子基准中的 `1.0` 结果只是规则对齐数据上的冒烟测试，不能解释为临床性能或真实世界有效性。详细说明见英文版的 [`data/benchmark/DATA_CARD.md`](data/benchmark/DATA_CARD.md) 和 [`docs/EVALUATION.md`](docs/EVALUATION.md)。

## 征集专业反馈

欢迎临床运营、法规事务、质量管理、生物统计和临床 AI 专业人士重点评审：

1. 当前遗漏了哪些下游文件、流程或责任角色？
2. 人工升级条件和风险原因是否符合实际工作？
3. 哪些合成方案修订案例能提高基准的价值？

开放性讨论请使用 [GitHub Discussions](https://github.com/zhhtong/AmendBench/discussions)，可复现问题或范围明确的建议请使用 [Issues](https://github.com/zhhtong/AmendBench/issues/new/choose)。不要提交保密方案、参与者或患者数据、专有 SOP、账号凭据或密钥。

**相关项目：** [GuidelineOps-CN](https://github.com/zhhtong/guidelineops-cn) 提供面向中国临床指南和相关规范性文献的来源可追溯元数据与知识治理工作流。两个项目方向互补，目前尚未集成。

## 安全与使用边界

- 演示只使用公开材料或合成数据。
- 不要把专有方案、参与者或患者资料上传到公开部署或 GitHub。
- 没有发现影响不等于获得合规许可。
- 所有审核和批准仍由具备相应职责的人员负责。
- 项目不是自主多智能体决策系统、法规申报系统或临床决策系统。

## 详细技术文档

完整架构、API、证据边界、MCP 契约、基准复现、论文材料和开发说明以 [English README](README.md) 为准。重点文档包括：

- [架构图与 Mermaid 源文件](docs/architecture.mmd)
- [模型卡](docs/MODEL_CARD.md)
- [威胁模型](docs/THREAT_MODEL.md)
- [评估说明](docs/EVALUATION.md)
- [受控 Agent 契约](docs/CONTROLLED_AGENT.md)
- [发布检查清单](docs/RELEASE_CHECKLIST.md)

代码以 [MIT License](LICENSE) 发布。贡献前请阅读 [`CONTRIBUTING.md`](CONTRIBUTING.md) 和数据处理规则。
