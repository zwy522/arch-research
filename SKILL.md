---
name: arch-research
description: >-
  Autonomous computer architecture research workflow. Use when the user asks to
  discover research ideas, survey literature, plan experiments, draft papers, or
  conduct adversarial review in computer architecture (microarchitecture, memory
  systems, accelerators, interconnects, GPU architecture, processing-in-memory,
  RISC-V, etc.) targeting top venues (HPCA, ISCA, MICRO, ASPLOS, DAC). Supports
  the full lifecycle: idea discovery → experiment planning → simulation → paper
  writing → cross-model review → rebuttal. Not for ML/AI research (use ARIS) or
  software engineering tasks.
version: 1.0.0
author: Mrzhang
---

# arch-research — 计算机体系结构自动研究

本技能将 ARIS 方法论适配到计算机体系结构研究领域。采用静态/动态分层架构：

- **静态层**（`static/`）：版本化的核心内容（研究诚信契约、操作姿态、领域知识）和会议专属写作片段
- **动态层**（本文件 + `manifest.yaml`）：检测目标会议和研究阶段，仅加载当前任务所需的片段
- **参考文献**（`references/`）：按需加载的深度资料
- **工具**（`tools/`）：Python 辅助脚本，用于文献检索、知识管理和验证
- **模板**（`templates/`）：研究工件的 Markdown 模板

不要凭记忆应用研究逻辑。始终从磁盘加载片段。

## 路由协议

每次调用技能时遵循以下步骤。

### 1. 加载清单和核心层

读取 [manifest.yaml](manifest.yaml)。它声明了 `conference` 轴、允许的值以及每个值映射的文件路径。

同时读取 `always_load` 下列出的每个文件：
- `static/core/contract.md` — 研究诚信契约
- `static/core/stance.md` — 操作姿态
- `static/core/domain-knowledge.md` — 体系结构领域上下文

### 2. 确定研究阶段

识别用户所处的阶段。每个阶段对应一个工作流：

| 阶段 | 命令 | 描述 |
|------|------|------|
| **调研** | `/arch-research survey "主题"` | 系统性文献调研 |
| **创意** | `/arch-research ideate "方向"` | 发现研究空白，生成创意 |
| **规划** | `/arch-research plan "创意"` | 设计实验计划，选择模拟器和基准测试 |
| **执行** | `/arch-research execute "计划"` | 运行仿真，收集结果 |
| **撰写** | `/arch-research write "报告"` | 为目标会议撰写论文 |
| **审稿** | `/arch-research review "论文"` | 跨模型对抗性审稿 |
| **反驳** | `/arch-research rebuttal "审稿意见"` | 撰写审稿回复 |
| **知识库** | `/arch-research wiki "更新"` | 更新持久化研究知识库 |

如果用户未指定阶段，询问：**"哪个研究阶段？（survey/ideate/plan/execute/write/review/rebuttal/wiki）"**

### 3. 解析目标会议 — 阻塞门控（仅 write/review/rebuttal 阶段）

会议选择会阻塞论文撰写和审稿。从用户的明确选择或实验计划中确定 `conference` 值：

- `hpca` — IEEE 高性能计算机体系结构国际研讨会
- `isca` — ACM/IEEE 计算机体系结构国际研讨会
- `micro` — IEEE/ACM 微体系结构国际研讨会
- `asplos` — ACM 编程语言与操作系统体系结构支持国际会议
- `dac` — ACM/IEEE 设计自动化会议

如果用户**未**明确选择且阶段需要，询问：
**"目标会议？（HPCA/ISCA/MICRO/ASPLOS/DAC）"**

不要默认、猜测或在 write/review/rebuttal 阶段没有会议的情况下继续。

### 4. 加载匹配的会议片段

会议确定后，读取 `static/fragments/conferences/{conference}.md` 中映射的片段。它包含会议特定的写作指南、结构要求和审稿标准。**不要**加载其他会议的片段。

### 5. 执行阶段工作流

按以下顺序应用加载的材料：

1. 研究诚信契约（`core/contract.md`）— 不可协商的研究诚信规则
2. 操作姿态（`core/stance.md`）— 工件驱动工作流，对抗性审稿
3. 领域知识（`core/domain-knowledge.md`）— 模拟器、基准测试、性能指标
4. 会议片段 — 会议特定的写作和审稿标准
5. `prompts/` 中的阶段特定提示词 — 实际的工作流指令

### 6. 仅在需要时查阅参考

`references/` 下的文件是深度参考，不是默认值。按清单中的 `references.on_demand` 表按需打开。

### 7. 生成工件

每个阶段在项目目录中生成结构化的 Markdown 工件：
- 调研 → `SURVEY_REPORT.md`
- 创意 → `IDEA_REPORT.md`
- 规划 → `EXPERIMENT_PLAN.md`
- 执行 → `RESULTS_REPORT.md`
- 撰写 → `PAPER.md` + LaTeX 源文件
- 审稿 → `REVIEW_REPORT.md`
- 反驳 → `REBUTTAL.md`

所有工件遵循 `templates/` 中的模板。

## 跨模型对抗性审稿

遵循 ARIS 原则：
- **执行者**（当前 Claude Code 会话）编写代码、运行实验、撰写论文
- **审稿者**（不同模型，通过 MCP 或新线程调用）批评、评分并要求修改
- 同一模型家族的审稿是无效的 — 尽可能使用不同模型家族
- 每次审稿调用使用新线程，防止叙事分数膨胀
- 执行者不得评判自己的工作 — 审稿者直接审计

## 工作量和保证级别

两个控制轴：

**工作量**（控制深度和预算）：
- `lite` — 快速调研，最少实验
- `balanced` — 标准研究工作流
- `max` — 深入调查，广泛实验
- `beast` — 穷尽覆盖，所有实验

**保证**（控制审计严格度）：
- `draft` — 基本自检
- `polished` — 单次审稿
- `conference-ready` — 审稿 + 修改循环
- `submission` — 完整 5 层审计链（实验审计 → 结果到声明 → 论文声明审计 → 引用审计 → 杀手论证）。任何一层失败则拒绝定稿。
