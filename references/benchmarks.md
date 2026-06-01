# 基准测试深度参考

## SPEC CPU2017

**网站**: https://www.spec.org/cpu2017/
**规模**: 47 个基准（10 整型 + 13 浮点用于 rate；10 整型 + 14 浮点用于 speed）

### 推荐子集（用于快速评估）
| 基准 | 套件 | 类型 | 选择原因 |
|------|------|------|---------|
| 600.perlbench_s | SPECint | 整型 | 分支密集 |
| 602.gcc_s | SPECint | 整型 | 复杂控制流 |
| 605.mcf_s | SPECint | 整型 | 内存密集 |
| 620.omnetpp_s | SPECint | 整型 | 缓存敏感 |
| 625.x264_s | SPECint | 整型 | 计算密集 |
| 631.deepsjeng_s | SPECint | 整型 | AI/搜索 |
| 641.leela_s | SPECint | 整型 | MCTS |
| 648.exchange2_s | SPECint | 整型 | 递归 |
| 657.xz_s | SPECint | 整型 | 压缩 |
| 607.cactuBSSN_s | SPECfp | 浮点 | 物理仿真 |
| 619.lbm_s | SPECfp | 浮点 | 格子玻尔兹曼 |
| 621.wrf_s | SPECfp | 浮点 | 天气仿真 |
| 627.cam4_s | SPECfp | 浮点 | 气候建模 |
| 628.pop2_s | SPECfp | 浮点 | 海洋仿真 |
| 638.imagick_s | SPECfp | 浮点 | 图像处理 |
| 644.nab_s | SPECfp | 浮点 | 分子动力学 |
| 649.fotonik3d_s | SPECfp | 浮点 | 光子学 |
| 654.roms_s | SPECfp | 浮点 | 海洋建模 |

### SimPoint
- 使用 SimPoint 获取代表性仿真区域
- 典型：预热后 100M-1B 条指令
- 参考：Sherwood 等人的 "SimPoint"

## PARSEC

**网站**: https://parsec.cs.princeton.edu/
**规模**: 13 个基准

### 推荐子集
| 基准 | 类型 | 特征 |
|------|------|------|
| blackscholes | 金融 | 数据并行，规则 |
| bodytrack | 计算机视觉 | 流水线并行 |
| canneal | 优化 | 不规则，随机访问 |
| dedup | 压缩 | 流水线并行 |
| facesim | 物理 | 不规则 |
| ferret | 相似性搜索 | 流水线并行 |
| fluidanimate | 物理 | 数据并行 |
| freqmine | 数据挖掘 | 不规则 |
| raytrace | 渲染 | 不规则 |
| streamcluster | 聚类 | 数据并行 |
| swaptions | 金融 | 数据并行 |
| vips | 图像处理 | 流水线并行 |
| x264 | 视频编码 | 流水线并行 |

## GAP Benchmark Suite (GAPBS)

**仓库**: https://github.com/sbeamer/gapbs
**规模**: 8 个图算法

| 基准 | 算法 | 特征 |
|------|------|------|
| bfs | 广度优先搜索 | 不规则，指针追踪 |
| pr | PageRank | 迭代，规则 |
| cc | 连通分量 | 不规则 |
| bc | 介数中心性 | 不规则，计算密集 |
| sssp | 单源最短路径 | 不规则 |
| tc | 三角形计数 | 计算密集 |
