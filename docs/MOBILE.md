# 手机端（Android / ZalithLauncher 一类）兼容清单

依据：一次真实启动日志（HONOR NIC-AN00，arm64，ZalithLauncher 2.9.3，MobileGlues，Internal-21，NeoForge 21.1.269）
+ 对全部 jar 的静态扫描（是否含 JNA / LWJGL / AWT / 平台专用原生库调用）。

## 结论：必须剔除的只有 1 个

| 模组 | 位置 | 原因 | 证据 |
|---|---|---|---|
| **NeoCocoa**（输入法） | mods-add | 依赖 X11 / Cocoa 原生库 `x11cocoainput`，Android 上没有这个 .so | 日志：`UnsatisfiedLinkError: Unable to load library 'x11cocoainput'` → `Failed to wait for future Common setup, 1 errors found` → 模组加载失败 |

手机版（`*-mobile-*`）构建时会自动跳过它（`mods-add.json` 里 `"desktopOnly": true`）。

另外 `editions.json` 的 mobile 变体还会剔除 **Spark** 与 **Observable**（都是桌面 JVM 剖析工具，手机上意义不大），
所以 default-mobile / full-mobile 比 pc 版少这两个。

## 在 Android 上实测能正常加载的（来自同一份日志）

- 基础玩法与性能：ae2、appmek、mekanism、mekanismgenerators、guideme、lithostitched、tectonic、tacz、sons_of_sins、touhou_little_maid、sodium、lithium、ferritecore、immediatelyfast、dynamic_fps、jei、jade、mousetweaks、mezz_config
- 可选模组：journeymap（+ journeymap_api）、moremousetweaks、i18nupdatemod、connectedglass、doubledoors、collective、fusion、supermartijn642corelib、cloth-config

其中 Sodium 在 arm64 上会走它自带的兼容检查，MobileGlues 渲染器下正常；日志里它那次报错是 NeoCocoa 崩了之后 ModList 没建完导致的连带错误，不是 Sodium 本身。

## 能跑但手机端意义不大 / 有风险的

| 模组 | 说明 |
|---|---|
| More Mouse Tweaks | 装得上，但手机是触屏，滚轮手势用不上。手机版可以删，省一点内存。 |
| JourneyMap 的网页地图 | 走 AWT/桌面路径，手机上不要开网页地图，正常游戏不受影响。 |
| Spark | 内含 JNA + ByteBuddy attach 代码，加载没问题；但 `attach` 类分析在 Android 上通常不可用，手机上别指望用 spark 做 Java 采样。 |
| Observable | 同样是 JVM 剖析工具，Android 上不一定能跑全套功能；它只是诊断工具，不影响游戏。 |
| Krypton Reno | 网络优化，单人玩收益不大（手机单人为主），可以不下。 |

## 音乐播放器（MuoniumPlayer）在手机上的要求

手机版（default-mobile / full-mobile）**保留** MuoniumPlayer，但只在 **ZalithLauncher + MobileGlues 渲染器**下才能使用音乐播放器；
其他启动器 / 渲染器组合下播放器不起作用，甚至可能拖崩，不用就删掉那个 jar。

## 手机版还会叠加的内容

`mobile-mods.json`（目前还没建）：一旦维护，构建脚本会把其中的模组叠到四个 `*-mobile-*` 包里。
文件格式与 `mods-add.json` 相同（`{"mods": [{"name","slug","version","side","role"}]}`）。
