# 整合包说明：19 个 jar 的分工

- 平台：Minecraft **1.21.1** / **NeoForge** / **Java 21**
- 清单数据：`mods.json`（19 条，逐条带 modId、版本、作者、来源链接）
- 依赖状态：所有必需依赖均已在包内自满足，无需额外下载

## 分层

| 层 | 模组 | 说明 |
|---|---|---|
| 渲染 | Sodium、ImmediatelyFast、Dynamic FPS | 渲染管线重构、即时模式批处理、后台降帧 |
| 逻辑 | Lithium | 游戏逻辑、AI、物理的通用优化 |
| 内存 | FerriteCore | 方块状态/模型内存压缩 |
| 世界生成 | Tectonic、Lithostitched（内嵌 apollib） | 极端地形与生成配置库 |
| 科技 | AE2、Mekanism、MekanismGenerators、appmek、guideme | 仓储、能源、发电机与互通桥 |
| 战斗 | TaCZ、Sons of Sins | 枪械射击系统与七宗罪生物 |
| 陪伴 | Touhou Little Maid（车万女仆） | 女仆实体与基地生活 |
| 信息 | JEI、Jade、mezz_config | 配方查询、方块信息、JEI 配置库 |
| 交互 | Mouse Tweaks | 背包鼠标手势 |

## 版本核对（相对 1.21.1 NeoForge 最新线）

- 已在最新：Sodium 0.8.15、Lithium 0.15.4、FerriteCore 7.0.3、ImmediatelyFast 1.6.16、
  Dynamic FPS 3.11.4、Mekanism 10.7.20、AE2 19.2.20、TaCZ 1.2.0-hotfix2、
  Tectonic 3.0.28、Lithostitched 1.8.1、TLM 1.5.4、Sons of Sins 2.2.1d、JEI 19.76.1.484、guideme 21.1.22
- 可升级：Jade 15.10.6 → 15.11.0

## 已知注意点

1. **apollib 版本**：Lithostitched 内嵌 apollib 1.2.0，Tectonic 内嵌 apollib 1.1.6，同 modId 双版本，
   建议统一到 1.2.0（单独放一份 apollib 1.2.0，或替换 Tectonic 内嵌版本）。
2. **依赖链**：JEI 依赖 mezz_config；AE2 依赖 guideme；appmek 依赖 AE2 + Mekanism；
   MekanismGenerators 依赖 Mekanism。以上都已随包提供。
3. **性能优化补全**：清单在 `perf-mods.json`，28 条 = 22 个优化模组 + 6 个依赖库
   （Cloth Config、Resourceful Config、Kotlin for Forge、Fzzy Config、Configurable、Architectury API）。
   仓库不分发这些 jar，由 `scripts/fetch_perf_mods.py` 按 Modrinth 官方接口下载并校验
   sha1/sha512（CI 里跑）。有 6 个是纯客户端（EntityCulling、Sodium Extra、
   Reese's Sodium Options、More Culling、Particle Core、LightLoad），装在服务端会崩。
   `side=auto` 的条目由脚本读 jar 内 `neoforge.mods.toml` 的 side 声明自动判定。

## 发行版组成（editions.json）

| 档位 | 玩法 | 性能 | 体验优化 | ext（Music HUD + Modern UI + CSL） | mods-add | 材质包 | ultra 音效/视觉 | 项数 |
|---|---|---|---|---|---|---|---|---|
| base | 有 | 有 | 无 | 无 | 无 | 无 | 无 | 43 |
| default | 有 | 有 | 有 | 有 | 无 | 无 | 无 | 49（手机 47） |
| full | 有 | 有 | 有 | 有 | 有 | 有 | 无 | 66（手机 63） |
| ultra（仅 PC） | 有 | 有 | 有 | 有 | 有 | 有 | 有（10 项） | 77 |

- ext = `ext-mods.json`：Music HUD（网易云，扫码登录）+ Modern UI（前置）+ CustomSkinLoader（万用皮肤补丁）。均来自 Modrinth，仓库不再自带 jar。
- ultra 音效/视觉 = `ultra-mods.json`：Sound Physics Remastered、MAtmos 8.0 + tct-core、TaCZ Sound Overhaul、Iris、Distant Horizons、Continuity: NeoForged、ETF、EMF、3D Skin Layers。

- 文件命名：`AHCIDY-<档位>[-<平台>]-<获取>-<版本>.mrpack`（10 个包；base 不分平台，default/full 分 pc/mobile）。
- mobile 剔除 Spark、Observable；NeoCocoa 已全档位移除，MuoniumPlayer 已移除。
- 配置要求见 [REQUIREMENTS.md](REQUIREMENTS.md)。
- 手机变体（`*-mobile-*`）剔除 desktop-only 模组，见 [MOBILE.md](MOBILE.md)。
- 体验优化严格不进 base：`check_manifests.py` 与 release 工作流都会断言这一点。

## 依赖核对（已用脚本逐个 jar 跑过）

`neoforge.mods.toml` 里的 required 依赖 + 版本范围，对四套组合逐条比对，结果：

| 组合 | modId 数 | 必需依赖条数 | 缺失/不满足 |
|---|---|---|---|
| base（玩法 10 + 性能 5） | 21 | 42 | 0 |
| base + perf（28 个补全） | 71 | 134 | 0 |
| optional（base + qol 4 + mods-add 10 + perf 28） | 85 | 160 | 0 |

mods-add 的 4 个依赖库（Collective、Fusion、SuperMartijn642's Core Lib、Cloth Config）只属于扩展包，**不要放进 mods/**。
另外 Cloth Config 在 `perf-mods.json` 里也有一份，两套一起装时保留一份即可。

## 装机流程

1. 安装 Java 21。
2. 安装 NeoForge 1.21.1 客户端。
3. 把 `mods.7z` 解压出的 19 个 jar 放进 `mods/`。
4. 启动一次确认无依赖报错，再去处理 apollib 版本与性能补全。
