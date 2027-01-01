# 基准测试记录

CI 每次跑 `server-smoke` 的两个变体：`base`（15 个服务端可用模组）与 `perf`
（同样的 15 个，再叠加 `perf-mods.json` 里服务端可用的 23 个）。两者都在
GitHub Actions 的 ubuntu-latest（4 vCPU）上跑，Java 21 Temurin，NeoForge 21.1.x，
`level-type=flat`，`view-distance=4`，`simulation-distance=4`，`online-mode=false`。

脚本：`scripts/server_test.py`。测量项：

1. 启动耗时：日志里的 `Done (x.xxxs)! For help`
2. 空载 MSPT：`/tick query` 取 3 次，取中位数
3. 状态查询延迟：20 次 Server List Ping 的往返时间，取中位数与最大值
4. 离线登录：`scripts/mc_probe.py` 走到 Login Success
5. 闲置 30 秒内 `Can't keep up` 的次数
6. 负载 MSPT：forceload 289 个区块 + 召唤 300 只牛，静置 15 秒后同样取 3 次中位数

## 2027-01-01 快照

commit `f35a62c`，NeoForge 21.1.269：

| 指标 | base（15 mods） | perf（38 mods） |
|---|---|---|
| 启动耗时 | 0.94 s | 2.81 s |
| 空载 MSPT 中位数 | 1.9 ms | 0.8 ms |
| 负载 MSPT 中位数 | 2.9 ms | 3.8 ms |
| 状态查询延迟中位数 | 0.67 ms | 1.17 ms |
| 离线登录 | 通过 | 通过 |
| Can't keep up（30 秒） | 0 | 0 |

## 怎么解读

这些数字只能说明**没有回归**，不能拿来给优化模组打分。

- 300 只牛 + 289 区块在 4 vCPU 的 runner 上根本压不满，两边 MSPT 都在 3–4 ms 量级，
  差值落在抖动区间里；perf 变体反而略高，是因为多装了 Spark、Observable、Neruina
  这类带监听器的模组，它们在低负载时也有固定开销。
- 启动耗时不可比：world 是新生成的小型超平坦世界，perf 变体多加载 23 个 jar，
  自然更慢；真实存档的启动时间由区块与存档大小决定。
- 这套 bench 的价值在于抓**硬故障**：模组冲突、缺前置、prelaunch 崩溃、
  启动超时、登录被拒、结构性的负载劣化。要比较优化效果，得在真实存档里
  用 Spark 采 5 分钟以上的 tick 数据。

## 本地复现

```bash
# 1) 装 NeoForge 服务端并配好 server.properties（见 .github/workflows/ci.yml）
python3 scripts/fetch_perf_mods.py --dest server/mods --server-only
python3 scripts/server_test.py --server-dir server --report server-report.json --idle 30 --load 300
```
