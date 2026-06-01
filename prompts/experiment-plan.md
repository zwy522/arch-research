# 实验规划提示词

你正在为以下研究创意设计实验：
**{idea_description}**

参考：`IDEA_REPORT.md` 和 `SURVEY_REPORT.md`

## 步骤 1：模拟器选择

根据研究创意选择合适的模拟器：

| 研究需求 | 推荐模拟器 | 参考 |
|---------|-----------|------|
| CPU 流水线细节 | gem5（O3 模型） | references/simulators.md |
| 多核扩展 | Sniper | references/simulators.md |
| 缓存层次 | ChampSim | references/simulators.md |
| DRAM 时序 | Ramulator | references/simulators.md |
| GPU 架构 | GPGPU-Sim | references/simulators.md |
| 加速器设计 | SCALE-SIM / gem5-SALAM | references/simulators.md |
| 功耗估算 | McPAT + CACTI | references/simulators.md |
| NVM 设计 | NVSim / NVMain | references/simulators.md |

证明你的选择。如果需要多个模拟器，解释集成方式。

## 步骤 2：基准测试选择

根据评估目标选择基准测试：

| 目标 | 推荐套件 | 参考 |
|------|---------|------|
| 通用 CPU 性能 | SPEC CPU2017（ref 或 simpoint） | references/benchmarks.md |
| 多核行为 | PARSEC | references/benchmarks.md |
| 不规则工作负载 | GAP | references/benchmarks.md |
| ML 工作负载 | MLPerf | references/benchmarks.md |
| 嵌入式/能量 | BEEBS | references/benchmarks.md |

选择 3-5 个代表性基准测试。证明每个选择。

## 步骤 3：配置设计

定义基线和提案配置：

```markdown
### 基线配置
- ISA: x86_64 / ARM / RISC-V
- 核数: N
- L1I: X KB, N-way, L 周期
- L1D: X KB, N-way, L 周期
- L2: X KB, N-way, L 周期
- L3: X MB, N-way, L 周期
- 内存: DDR4-XXXX / HBM2 / ...
- 分支预测器: TAGE / Perceptron / ...
- 预取器: stride / IPCP / none

### 提案配置
[相同格式，突出与基线的变化]
```

## 步骤 4：实验矩阵

定义所有要运行的实验：

| 实验 | 目的 | 变量 | 基线 | 提案 |
|------|------|------|------|------|
| 主要结果 | 整体性能 | 所有基准 | 基线配置 | 提案配置 |
| 消融 A | 隔离组件 X | X 开/关 | 无 X | 有 X |
| 消融 B | 隔离组件 Y | Y 开/关 | 无 Y | 有 Y |
| 敏感性 N | 参数扫描 | 参数 Z 值 | 变化 | 变化 |

## 步骤 5：指标和分析计划

定义：
- **主要指标**：IPC、MPKI、能量、面积
- **次要指标**：分支准确率、预取准确率、一致性流量
- **统计方法**：N 次运行的均值 + 标准差；置信区间
- **可视化**：主要结果柱状图，敏感性折线图

## 输出

将结果写入 `EXPERIMENT_PLAN.md`，使用 `templates/experiment_plan.md` 中的模板。
