# 配置要求与档位对照

口径说明：**只有一条实测数据**——荣耀 NIC-AN00（MediaTek MT6835 / 天玑 7025，8 GB RAM，Android 15，
ZalithLauncher 2.9.3 + MobileGlues，Java 21）跑「旧全可选包」（= 现在的 **full** 档，含 JourneyMap 小地图）
得到 **44 FPS**（内存 6798 MB / 7666 MB）。其余档位是**按这条数据推算**，不是测出来的，写在这里供参考。

## 实测基线

| 项 | 值 |
|---|---|
| 设备 | HONOR NIC-AN00，天玑 7025（2×A78 2.5GHz + 6×A55，6nm，IMG BXM-8-256），8 GB RAM |
| 游戏 | 1.21.1 / NeoForge 21.1.269 / Java 21，Zalith + MobileGlues（GLES 转发） |
| 包 | 旧「全可选」= 现在的 full（含 mods-add 的 JourneyMap 小地图、TaCZ 枪模、材质包） |
| 结果 | **44 FPS**，heap 6798 / 7666 MB |

现场最大的单点开销是 JourneyMap 的小地图（每帧重绘）——换成不带地图的 base / default 档，掉帧主因就没了，
**预计能摸到 55–60 FPS（估算，可能被 60 帧上限或省电限帧卡住）**。

## 三档组成（与 editions.json 一致）

| 档位 | 组成 | 项数 | 平台 |
|---|---|---|---|
| base | 玩法 10 + 基础性能 5 + 性能补全 28 | 43 | 不分平台 |
| default | base + 体验优化 4 + ext 2（MuoniumPlayer、万用皮肤补丁）+ 3 个材质包（2 个 32x + 1 个红石） | 53（手机 51） | pc / mobile |
| full | default + mods-add 10 + 其余 5 个材质包（共 8） | 67（手机 64） | pc / mobile |
| ultra | full + 音效/视觉 10 | 77 | 仅 pc |

mobile 变体统一剔除：NeoCocoa（`desktopOnly`）、Spark、Observable（桌面剖析）。MuoniumPlayer 手机版保留，但音乐播放器需要 ZalithLauncher + MobileGlues 渲染器。

**ultra 档要求更高**：Iris 光影 + Distant Horizons 远景 + 32x 材质包叠加，建议 PC 用 i5-13600K / R7 7800X3D + RTX 4060 Ti / RX 7700 XT + 32 GB 内存（分配 10 GB）；
只开光影不开 DH 时 i5-13400F + RTX 3060 / RX 6650 XT 也能玩。

## Android（ZalithLauncher / Pojav 一类）

| 档位 | 骁龙（高通） | 天玑（联发科） | 内存 | 分配 heap | 预期 FPS |
|---|---|---|---|---|---|
| base | 骁龙 695 / 6 Gen 1 及以上 | 天玑 7025 / 7050 及以上 | 8 GB（6 GB 勉强） | 5–6 GB | **估 55–60**（无小地图） |
| default | 骁龙 695 / 7+ Gen 2 | 天玑 7025 / 8200 | 8 GB（建议 12 GB） | 6 GB | **估 50–55** |
| default（稳 60） | 骁龙 7+ Gen 2 / 870 | 天玑 8200 / 8300 | 12 GB | 6–8 GB | 估 60 |
| full | 骁龙 7+ Gen 2 / 8+ Gen 1 | 天玑 8200 / 9000 | 12 GB | 8 GB | 估 45–60 |
| full（实测参照） | — | 天玑 7025 | 8 GB | 7.6 GB | **实测 44** |
| full + 32x 材质包 | 骁龙 8 Gen 2 / 8 Gen 3 | 天玑 9200 / 9300 | 16 GB | 10 GB | 估 50+ |

- 天玑 7025 ≈ 骁龙 695 / 6s Gen 1 这一档。
- 手机端建议区块 6–8、Sodium Fast 画质、云与雾关闭。
- 8 GB 机器上给到 7.6 GB heap 已经顶到边（实测 6798/7666 MB），后台要清干净，否则会被系统杀进程。

## Windows（PC 端）

CPU 给 Intel / AMD 两家对应，显卡给 NVIDIA / AMD 对应；括号里是再低一档也能跑的情况。

| 档位 | CPU | 显卡 | 内存 | 分配 heap | 预期 |
|---|---|---|---|---|---|
| base | Intel i3-12100F / AMD R5 5500（i5-9400F / R5 3600） | NVIDIA GTX 1650 / AMD RX 6400（GTX 1050 Ti / RX 570） | 8 GB | 4–5 GB | 1080p 60+ |
| default | Intel i5-12400F / AMD R5 5600 | GTX 1660 Super / RX 6600 | 16 GB | 6–8 GB | 1080p 100+ |
| full | Intel i5-13400F / AMD R7 5700X | RTX 3060 12G / RX 6650 XT | 16 GB（材质包多开 32 GB） | 8–10 GB | 1080p 120+ |
| full + 32x 材质包 | Intel i5-13600K / AMD R7 7800X3D | RTX 4060 Ti / RX 7700 XT | 32 GB | 10 GB | 2K 100+ |

## 低于建议线时

- Android：骁龙 665 / 天玑 800 以下、4 GB 内存 → 只能 base，区块 4–6；
- PC：4 代 i5 / FX / GTX 750 Ti → 只能 base，8 GB，区块 6–8；
- 任何平台：不要把 heap 设到物理内存 60% 以上，GC 会反过来拖帧。

## 文件命名

```
AHCIDY-<档位>[-<平台>]-<获取>-<版本>.mrpack
档位: base | default | full
平台: 仅 default / full 有，取 pc 或 mobile；base 不分平台
获取: online | offline
```

共 10 个包：`AHCIDY-base-online-0.1.0.mrpack`、`AHCIDY-base-offline-0.1.0.mrpack`、
以及 `default` / `full` × `pc` / `mobile` × `online` / `offline` 各 4 个。
