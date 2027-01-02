# 变更日志

本项目遵循「按阶段记大事」的写法，不追求语义化版本号的仪式感。

## [Unreleased]

### 新增

- `perf-mods.json`：28 条性能优化补全清单（下载与校验交给 CI）
- `scripts/fetch_perf_mods.py`：按清单从 Modrinth 下载并校验 sha1/sha512
- `scripts/server_test.py`：起服 + MSPT 采样 + 状态查询延迟 + 离线登录探测 + 闲置计数
- `scripts/mc_probe.py`：按 Minecraft 协议做状态查询与离线登录
- CI：`perf-manifest` 与 `server-smoke`（base / perf 双变体）任务
- `assets/`：自绘横幅与各模组官方图标（见 `assets/icons/NOTICE.md`）
- `docs/BENCH.md`：基准测试方法、快照与解读
- 基准脚本加负载阶段：289 区块 forceload + 300 只牛

### 后续

- 删除 NeoCocoa（X11/Android 原生库崩溃）与 MuoniumPlayer（Skija 首启模态挡菜单）
- ext 组改为 Music HUD（网易云，扫码/短信登录账号、歌词、HUD 与 GUI）+ Modern UI（前置）+ CustomSkinLoader
- release 工作流：四档 client 门禁（到主菜单）不通过不许发版；新 release 不允许覆盖已存在 tag
- 选择页新增「比上一档新增了哪些模组/资源包」对比区

- 新增 `page` 分支与 `scripts/build_page.py`：极简 Claude 风下载选择页（直连 / ghproxy 线路1 / 线路2），已开 GitHub Pages
- 新增 `.github/workflows/page.yml`：发版后自动重生成 page 分支

- 全档位内置 Battle Music 1.2.3 + 自定义曲 Wind Rider（mp3→ogg，resourcepack + battlemusic-client.toml 预设七宗罪 Boss 与 default_song）
- base 内置 Patrix 32x；default 资源包 4 个；full/ultra 8 个
- 新增 editions/<档位>[/<平台>]/index.json（main 只放清单）与 packages.yml（CI 物化 packages 并推 packages 分支）
- README 完整重写

- default 档内置 3 个资源包（Faithful 32x、Prime's HD Textures、Redstone Tweaks），full/ultra 仍为全部 8 个
- MuoniumPlayer 手机版保留，文档写明需 ZalithLauncher + MobileGlues 渲染器
- 移除 client-smoke CI 任务（按要求不再做客户端冒烟）
- README 完整重写：列出 12 个包与各组完整模组清单

- 新增 client-smoke CI 任务：真装真跑客户端（Xvfb + llvmpipe），到主菜单后截图存 artifact，抓加载期错误
- base-extras.json：全档位加入 Touhou Little Maid: Spell（车万女仆魔法书）

- 新增 ultra 档（仅 PC）：full + 音效/视觉 10 项（Sound Physics、MAtmos+tct-core、TaCZ 音效重制、Iris、Distant Horizons、Continuity、ETF、EMF、3D Skin Layers）
- default 及以上新增 ext 两个：MuoniumPlayer（本地 jar，desktopOnly）+ CustomSkinLoader 万用皮肤补丁
- 发行包 10 → 12 个；base 不分平台、ultra 仅 pc

- base 只含玩法 + 全部性能优化，零体验优化，且不分平台（只出 online/offline）
- default / full 分 pc / mobile；mobile 剔除 NeoCocoa、Spark、Observable
- 命名统一 `AHCIDY-<档位>[-<平台>]-<获取>-<版本>.mrpack`，共 10 个包
- docs/REQUIREMENTS.md 按实测（天玑 7025 + 8GB 跑 full 44 FPS）重写估算

- 发行档位改为三档 base / default / full，命名统一为 `AHCIDY-<档位>-<平台>-<获取>-<版本>.mrpack`（3×2×2=12 包）
- 新增 docs/REQUIREMENTS.md：按实测（天玑 7025 + 8GB 跑完整档 44 FPS）换算出 PC 与安卓各档配置

- 发行版重组：base = 玩法 + 性能（性能至上，无体验优化）；optional = base + 体验优化 + mods-add + 材质包
- 新增 `editions.json` 定义组成；`build_release.py` 输出 8 个 mrpack（base/optional × 标准/手机 × 在线/离线）
- 新增 `docs/MOBILE.md`：Android 兼容清单（NeoCocoa 为 desktop-only，实测崩溃）

- 记录 Android 崩溃：NeoCocoa 需要 X11/Cocoa 原生库，手机上 UnsatisfiedLinkError → 已在 mods-add.json 标 desktopOnly
- CI 修正：addons 变体也要拉 mods-add/*.jar 的 LFS 实体（之前没拉，服务端读到指针文件解压失败）

- 修复 mods-add 缺依赖：补 Collective（Double Doors 需要）、Fusion 与 SuperMartijn642's Core Lib（Connected Glass 需要）、Cloth Config（More Mouse Tweaks 需要）
- CI 新增 server-smoke 的 addons 变体：把 mods-add 里服务端可用的模组装上一起启服，缺前置就会红

- 发行包改用 Modrinth 格式（.mrpack）四个版本：基础/可选 × 在线获取/离线包（离线版把文件放进 overrides，files 为空）
- 计划：另四个手机优化版（在现有基础上加移动端专用模组）

- 新增 `.github/workflows/release.yml`：打 tag 自动构建四个发行包并发布到 Release
- 新增 `scripts/build_release.py`（打包 基础/可选 × 在线/离线）与 `scripts/fetch_bundle.py`（在线版安装器）

- README 改写为猫娘口吻（内容、数据、链接不变，仍然无 emoji）

- 新增可选目录 `mods-add/`：6 个可选模组（NeoCocoa、I18nUpdateMod、JourneyMap、More Mouse Tweaks、Double Doors、Connected Glass）
- 新增 `mods-add/resources-add/`：6 个 32x 方向材质包 + 2 个红石材质包（补上 Alacrity、Patrix 32x、Marlowww+）
- 两个目录各自带 README、清单 JSON、SHA256SUMS 与 NOTICE

## [0.1.0] - 2027-01-01

### 新增

- 建立仓库与文档骨架：README、CONTRIBUTING、docs 三件套（WORLD / MODPACK / ROADMAP）
- 落库整合包清单 `mods.json`（19 条，Minecraft 1.21.1 / NeoForge / Java 21，含各 mod 的许可字段）
- 19 个 mod jar 入库 `mods/`，附 `SHA256SUMS` 与 `NOTICE.md`（许可与归属逐条列出）
- 许可改为两部分：mod 著作权归原作者，本仓库自撰文档与脚本 CC0 1.0
- CI：`docs-ci` 工作流，校验文档结构与清单结构（verify + markdown-lint）

### 已知事项

- Lithostitched 内嵌 apollib 1.2.0 与 Tectonic 内嵌 apollib 1.1.6 需要统一
- 性能优化模组待补全（ModernFix / EntityCulling / BadOptimizations 等）
- Jade 可升级到 15.11.0
