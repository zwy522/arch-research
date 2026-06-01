# 体系结构模拟器深度参考

## gem5

**网站**: https://www.gem5.org/
**仓库**: https://github.com/gem5/gem5
**版本**: v23.0.0.0（最新稳定版）

### 使用场景
- 全系统仿真
- 周期精确 CPU 建模（O3 模型）
- 自定义微体系结构探索
- ISA 级研究（x86、ARM、RISC-V）

### 关键配置
```python
# 示例：2 级缓存的 O3 CPU
cpu = DerivO3CPU()
cpu.fetchWidth = 8
cpu.decodeWidth = 6
cpu.issueWidth = 6
cpu.commitWidth = 6

# 缓存层次
cache_hierarchy = TwoCache(
    l1i=Cache(size="32kB", assoc=8),
    l1d=Cache(size="32kB", assoc=8),
    l2=Cache(size="2MB", assoc=16),
)
```

### 常见陷阱
- 预热期：使用 `--warmup-insts` 进行缓存预热
- SimPoint：使用代表性仿真点，不是完整基准测试
- KVM 模式：用于快速功能仿真，非周期精确

## Sniper

**网站**: https://snipersim.org/
**仓库**: https://github.com/snipersim/snipersim

### 使用场景
- 多核扩展研究
- 大规模并行工作负载
- 比 gem5 更快的多核实验

### 关键特性
- 图解析模型 + 详细仿真
- 支持共享内存并行应用
- 功耗建模集成

## ChampSim

**网站**: https://github.com/ChampSim/ChampSim

### 使用场景
- 缓存层次研究
- 预取器评估
- 替换策略比较
- 快速 trace 驱动仿真

### 工作流程
```bash
# 1. 下载 trace
# 2. 配置 ChampSim
./champsim_trace_run.py --warmup 1000000 --simulation 10000000
```

## Ramulator

**仓库**: https://github.com/CMU-SAFARI/ramulator

### 使用场景
- DRAM 时序研究
- 内存调度算法
- HBM/LPDDR 分析

## McPAT + CACTI

### 使用场景
- 功耗估算
- 面积估算
- SRAM/DRAM 建模

### 工作流程
1. 先运行体系结构仿真
2. 提取统计信息（IPC、缓存访问等）
3. 输入 McPAT 进行功耗/面积估算

## GPGPU-Sim

**网站**: http://www.gpgpu-sim.org/

### 使用场景
- GPU 微体系结构研究
- Warp 调度研究
- GPU 内存系统研究
