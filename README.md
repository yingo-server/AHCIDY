# AHCIDY

![AHCIDY](assets/banner.svg)

> 文明不是被一场灾难抹掉的喵。它是自己慢慢老掉的：城市还在，机器还转，就是没人再动工修一座新的。
> 人家打算在这样的世界里开局，然后把这黄昏住成值得记下来的样子，喵。

**AHCIDY** = **A Human Civilization in Its Declining Years**，中文名**阿西代计划**。Minecraft **1.21.1 / NeoForge 21.1.x / Java 21** 整合包，也是一个公开写着的世界观项目喵。

![Minecraft 1.21.1](https://img.shields.io/badge/Minecraft-1.21.1-62B47A?style=flat-square)
![NeoForge 21.1](https://img.shields.io/badge/NeoForge-21.1-F16436?style=flat-square)
![Java 21](https://img.shields.io/badge/Java-21-007396?style=flat-square)
![Packs](https://img.shields.io/badge/Editions-4%20tiers%20%C3%97%2012%20packs-4B8BBE?style=flat-square)

## 目录

- [这是什么喵](#这是什么喵)
- [仓库结构](#仓库结构)
- [12 个发行包](#12-个发行包)
- [全部模组清单](#全部模组清单)
  - [base 档（46 项）](#base-档46-项)
  - [default 档追加](#default-档追加)
  - [full 档追加](#full-档追加)
  - [ultra 档追加（仅 PC）](#ultra-档追加仅-pc)
  - [手机版剔除项](#手机版剔除项)
- [Battle Music 与自定义战斗曲](#battle-music-与自定义战斗曲)
- [配置要求](#配置要求)
- [怎么装喵](#怎么装喵)
- [CI 在测什么喵](#ci-在测什么喵)
- [参与进来喵](#参与进来喵)
- [致谢](#致谢)
- [许可与归属](#许可与归属)

## 这是什么喵

**玩法**：AE2 + Mekanism 科技线、Tectonic + Lithostitched 地形线、TaCZ + Sons of Sins 战斗线、车万女仆和她的魔法书。

**性能**：四档全带 Sodium / Lithium / FerriteCore / ImmediatelyFast / Dynamic FPS + `perf-mods.json` 的 28 个性能补全（ModernFix、C2ME、Noisiumed、EntityCulling……）。base 档没有体验优化，纯性能 + 玩法喵。

**战斗音乐**：四档全带 Battle Music 1.2.3，七宗罪全部敌人与默认战斗曲都绑到自定义曲目 *Wind Rider - Light Grasper*（mp3 已转成 ogg 塞进资源包与预设配置）。

**社区**：仓库从头到尾开着，改文档、报崩溃、写世界观、加清单都算数。

## 仓库结构

main 分支只放**清单与小文件**，大文件不进 main，省流量喵：

```
editions.json            四档组成定义（哪些组、哪些材质包、哪个平台）
mods/                    19 个基础 jar（LFS）
mods-add/                可选模组 10 个 + resources-add/ 8 个材质包（LFS）
mods-ext/                ext 组说明（Music HUD / Modern UI / CustomSkinLoader 均来自 Modrinth，无本地 jar）
overrides/               battlemusic-client.toml + AHCIDY-BattleMusic.zip（自定义曲目）
editions/
  base/index.json
  default/pc/index.json  default/mobile/index.json
  full/pc/index.json     full/mobile/index.json
  ultra/pc/index.json    每个版本一份清单：文件、sha512、下载地址、许可
scripts/                 校验、打包、物化脚本
```

`packages` 分支（由 `packages.yml` 在 CI 里生成并强推）才是**每版一个文件夹**的实物：

```
packages/base/{mods,resourcepacks,overrides,index.json}
packages/default/pc/{...}   packages/default/mobile/{...}
packages/full/pc/{...}      packages/full/mobile/{...}
packages/ultra/pc/{...}
```

哪怕多个版本里有同一个 jar 也各自存一份；`battlemusic` 108 MB 超过单文件上限，所以在 packages 分支用 LFS 存。

## 12 个发行包

在线选择页（按档位 × 平台 × 获取方式点选，带直连与两条 ghproxy 线路）：<https://yingo-server.github.io/AHCIDY/>（`page` 分支，`page.yml` 在发版后自动刷新）。

命名是平行后缀：`AHCIDY-<档位>[-<平台>]-<获取>-<版本>.mrpack`

| 文件 | 组成 | 项数 | 体积 |
|---|---|---|---|
| `AHCIDY-base-online-0.2.0.mrpack` | base · 不分平台 · 在线 | 46 | 极小 |
| `AHCIDY-base-offline-0.2.0.mrpack` | base · 不分平台 · 离线 | 46 | ~343 MB |
| `AHCIDY-default-pc-online-0.2.0.mrpack` | default · PC · 在线 | 56 | 极小 |
| `AHCIDY-default-pc-offline-0.2.0.mrpack` | default · PC · 离线 | 56 | ~382 MB |
| `AHCIDY-default-mobile-online-0.2.0.mrpack` | default · 手机 · 在线 | 54 | 极小 |
| `AHCIDY-default-mobile-offline-0.2.0.mrpack` | default · 手机 · 离线 | 54 | ~379 MB |
| `AHCIDY-full-pc-online-0.2.0.mrpack` | full · PC · 在线 | 68 | 极小 |
| `AHCIDY-full-pc-offline-0.2.0.mrpack` | full · PC · 离线 | 68 | ~458 MB |
| `AHCIDY-full-mobile-online-0.2.0.mrpack` | full · 手机 · 在线 | 66 | 极小 |
| `AHCIDY-full-mobile-offline-0.2.0.mrpack` | full · 手机 · 离线 | 66 | ~454 MB |
| `AHCIDY-ultra-pc-online-0.2.0.mrpack` | ultra · PC · 在线 | 78 | 极小 |
| `AHCIDY-ultra-pc-offline-0.2.0.mrpack` | ultra · PC · 离线 | 78 | ~623 MB |

- 发版门禁：`release.yml` 先跑 **client-gate**（base / default-pc / full-pc / ultra-pc 四路真客户端必须都到主菜单），任一失败则不发布；**已存在的 release 不允许覆盖**，改动要发新版本号（v0.2.0 起）。
- 选择页里每选一档都会显示「比上一档新增了哪些模组 / 资源包」（以及手机相对 PC 少什么）。
- `online`：`modrinth.index.json` 里只有 Modrinth 直链 + sha1/sha512；`offline` 的 `files` 为空、东西全在 `overrides/`。
- 所有包都自带 `overrides/config/battlemusic-client.toml` 与 `overrides/resourcepacks/AHCIDY-BattleMusic.zip`。
- **手机版**剔除 Spark、Observable；Music HUD + Modern UI 保留（Modern UI 官方系统列表没有 Android，渲染异常就先删这两个）。NeoCocoa 已从所有档位移除。
- `ultra` 只出 PC 两包。

## 全部模组清单

### base 档（46 项）

四档共有的底座 = 玩法 10 + 附魔书 1 + Battle Music 1 + 基础性能 5 + 性能补全 28 + 材质包 1。

**玩法 10**

| 模组 | 版本 | 说明 |
|---|---|---|
| Applied Energistics 2 | 19.2.20 | 数字仓储与自动化 |
| Applied Mekanistics | 1.6.3 | AE2 与 Mekanism 的桥 |
| GuideME | 21.1.22 | AE2 游戏内向导 |
| Mekanism | 10.7.20 | 机械 / 化工 / 能源 |
| Mekanism: Generators | 10.7.20 | 发电 |
| Tectonic | 3.0.28 | 地形塑造 |
| Lithostitched | 1.8.1 | 世界生成库（内嵌 apollib 1.2.0） |
| Touhou Little Maid | 1.5.4-neoforge+mc1.21.1 | 车万女仆 |
| Timeless & Classics Guns: Zero | 1.2.0-hotfix2 | TaCZ 枪械 |
| Sons of Sins | 2.2.1. | 七宗罪生物 |

**四档通用附加 2 个（base-extras.json）**

| 模组 | 版本 | 说明 |
|---|---|---|
| Touhou Little Maid: Spell | 1.9.4-neoforge | 车万女仆附属：魔法书施法 |
| Battle Music | 1.21.1-1.2.3 | 战斗音乐（自带 23 首曲，已预设七宗罪 Boss 与默认曲目） |

**基础性能 5**

| 模组 | 版本 | 说明 |
|---|---|---|
| Sodium | 0.8.15+mc1.21.1 | 渲染管线重写 |
| Lithium | 0.15.4+mc1.21.1 | 逻辑 / AI / 物理优化 |
| FerriteCore | 7.0.3 | 内存压缩 |
| ImmediatelyFast | 1.6.16+1.21.1 | 即时渲染批处理 |
| Dynamic FPS | 3.11.4 | 后台降帧省电 |

**性能补全 28（perf-mods.json）**

ModernFix 5.29.2+mc1.21.1、EntityCulling 1.12.3、BadOptimizations 3.0.3、Sodium Extra mc1.21.1-0.9.7+neoforge、Reese's Sodium Options mc1.21.1-2.2.9+neoforge、More Culling 1.0.11、Noisiumed 3.0.7、C2ME (NeoForge) 0.4.0-alpha.0.124+1.21.1、Structure Layout Optimizer 1.0.14+1.21.1-neoforge、Particle Core 0.3.3+1.21+neoforge、Chunky 1.4.23、Spark 1.10.124-neoforge（手机剔除）、Neruina 3.3.6、Clumps 19.0.0.1、Put A Plug In it! neoforge-1.21.1-1.4.2、Observable 5.4.4+neoforge（手机剔除）、ServerCore 1.5.19+1.21.1、Ksyxis 1.4.6、LightLoad 1.0.1、Better Block Entities 1.3.5+mc1.21.1、AI Improvements 0.5.3、Krypton Reno 0.2.28.1-1.21.1，以及 6 个依赖库：Cloth Config API 15.0.166+neoforge、Resourceful Config 3.0.11、Kotlin for Forge 5.14.0、Fzzy Config 0.7.7+fix1+1.21+neoforge、Configurable 3.5.4、Architectury API 13.0.12+neoforge。

**资源包 1（base 专属）**

| 材质包 | 版本 | 说明 |
|---|---|---|
| Patrix 32x | 72 | 写实向 32x（basic），石头 / 泥土 / 木头质感变化最大 |

### default 档追加

base（46）+ 体验优化 4 + ext 2 + 追加资源包 3 = 55（手机 53）：

| 模组 / 材质包 | 版本 | 说明 |
|---|---|---|
| Just Enough Items | 19.76.1.484 | JEI 配方查询 |
| MezzConfig | 0.7.6 | JEI 配置库 |
| Jade | 15.10.6 | 看向方块显示信息 |
| Mouse Tweaks | 2.26.1 | 背包鼠标手势 |
| Music HUD | 1.4.0-beta-1-hotfix+1.21.1 | 网易云音乐播放器：**扫码/短信登录账号**、收藏歌单、逐字歌词、HUD + 优雅 GUI、动态流体背景 |
| Modern UI | 3.13.0.1 | Music HUD 的前置 UI 框架（无原生库；官方支持 Windows 8.1+/Linux/macOS） |
| CustomSkinLoader | 15.2-Universal | 万用皮肤补丁 |
| Faithful 32x | 1.21.1-june-2026 | 原版画风 2 倍分辨率 |
| Prime's HD Textures | 37 | 32x 重绘，带 PBR |
| Redstone Tweaks | 2.4.5 | 红石状态高亮 |

（default 的资源包 = base 的 Patrix + 这 3 个 = 4 个）

### full 档追加

default（55）+ mods-add 10（Cloth Config 与底座重复去重后 +9）+ 余下 4 个资源包 = 68（手机 65）：

| 模组 / 材质包 | 版本 | 说明 |
|---|---|---|
| JourneyMap | 1.21.1-6.0.12+neoforge | 旅行地图 |
| Double Doors | 1.21.1-7.7 | 双开门 |
| Connected Glass | 1.1.15-neoforge-mc1.21 | 连纹玻璃 |
| More Mouse Tweaks | 1.1.1+1.21.1 | 鼠标手势强化 |
| I18nUpdateMod | 3.8.0+forge | 自动加载 CFPA 汉化包 |
| Collective | 1.21.1-9.13 | 依赖库（Double Doors） |
| Fusion (Connected Textures) | 1.3.20-neoforge-mc1.21.1 | 依赖库（Connected Glass） |
| SuperMartijn642's Core Lib | 1.1.30-neoforge-mc1.21 | 依赖库（Connected Glass） |
| Cloth Config API | 15.0.166+neoforge | 依赖库（More Mouse Tweaks；去重） |
| Alacrity | 39 | 32x 精细写实 |
| Marlowww+ (Vanilla+) | 21.11 | 高对比 32x（PvP） |
| Dramatic Skys | 1.5.3.36.6 | 高清天空与云层 |
| 红石辅助 RedstoneAuxiliary | 1.21.5-2.0 | 原版风格红石提示 |

### ultra 档追加（仅 PC）

full（68）+ 音效与视觉 10 = 78：

| 模组 | 版本 | 类别 |
|---|---|---|
| Sound Physics Remastered | neoforge-1.21.1-1.5.5 | 音效（声音物理化） |
| MAtmos - Ambient sound | 8.0 | 音效（环境氛围） |
| TCT Core | 2.2 | 前置于 MAtmos |
| TaCZ SR | 0.1 | 音效（TaCZ 枪声重制） |
| Iris Shaders | 1.8.14-beta.1+1.21.1-neoforge | 视觉（光影加载器） |
| Distant Horizons | 3.5.0-1.21.1 | 视觉（远景 LOD） |
| Continuity: NeoForged | 3.0.15+1.21.1 | 视觉（连接材质） |
| ETF (Entity Texture Features) | 7.2.11-neoforge-1.21 | 视觉（实体材质特性） |
| EMF (Entity Model Features) | 3.3.17-neoforge-1.21 | 视觉（实体模型特性） |
| 3D Skin Layers | 1.12.0 | 视觉（3D 皮肤层） |

### 手机版剔除项

| 模组 | 原因 |
|---|---|
| Spark | 桌面 JVM 剖析（JNA / ByteBuddy attach） |
| Observable | 桌面 JVM 剖析 |

NeoCocoa（输入法）与 MuoniumPlayer（旧音乐播放器）已彻底移除：前者 X11/Android 都崩原生库，后者首启弹 Skija「待重启」模态挡主菜单。

## Battle Music 与自定义战斗曲

四档都带 `battlemusic` 1.2.3，并附带一套预设：

- 曲目：*Wind Rider - Light Grasper*（原 mp3 已用 ffmpeg 转成 Ogg Vorbis，5.3 MB，4:11），注册为 `battlemusic:wind_rider`。
- 资源包：`overrides/resourcepacks/AHCIDY-BattleMusic.zip`（`pack.mcmeta` + `assets/battlemusic/sounds.json` 的 `wind_rider` 键 + ogg）。
- 配置：`overrides/config/battlemusic-client.toml`：

```toml
entities_songs = [
    "sons_of_sins:devourer;battlemusic:wind_rider;3",
    "sons_of_sins:gulber;battlemusic:wind_rider;3",
    "sons_of_sins:guzzler;battlemusic:wind_rider;3",
    "sons_of_sins:prowler;battlemusic:wind_rider;3",
    "sons_of_sins:butcher;battlemusic:wind_rider;3",
    "sons_of_sins:blud;battlemusic:wind_rider;3",
    "sons_of_sins:wistiver;battlemusic:wind_rider;3",
    "sons_of_sins:grub;battlemusic:wind_rider;3",
    "sons_of_sins:nibbler;battlemusic:wind_rider;3",
    "sons_of_sins:ether_ghost;battlemusic:wind_rider;3",
    "sons_of_sins:ditched;battlemusic:wind_rider;3",
    "sons_of_sins:kelvin;battlemusic:wind_rider;3",
    "sons_of_sins:walking_bed;battlemusic:wind_rider;3",
]
default_song = "battlemusic:wind_rider"
```

想换歌：把 `.ogg`（只支持 Ogg Vorbis）放进新的资源包并注册到 `assets/battlemusic/sounds.json`，再改上面的曲目 ID；
`entities_songs` 格式是 `实体ID;曲目ID;优先级`，优先级越大越能盖住低优先级的；`default_song` 留空即关闭默认战斗曲喵。

## 配置要求

详见 [docs/REQUIREMENTS.md](docs/REQUIREMENTS.md)。实测只有一条：**天玑 7025 + 8 GB** 跑旧 full（含小地图）是 **44 FPS**；把 JourneyMap 换成 base / default 后估算 50–60。

| 档位 | 安卓（骁龙 / 天玑） | Windows（Intel / AMD CPU · NVIDIA / AMD 显卡） |
|---|---|---|
| base | 骁龙 695 / 天玑 7025 起，8 GB | i3-12100F / R5 5500 · GTX 1650 / RX 6400，8 GB |
| default | 骁龙 695 / 天玑 7025 起（稳 60 上 7+ Gen 2 / 8200），8–12 GB | i5-12400F / R5 5600 · GTX 1660S / RX 6600，16 GB |
| full | 骁龙 7+ Gen 2 / 天玑 8200 起，12 GB | i5-13400F / R7 5700X · RTX 3060 12G / RX 6650 XT，16–32 GB |
| ultra | 仅 PC | i5-13600K / R7 7800X3D · RTX 4060 Ti / RX 7700 XT，32 GB |

## 怎么装喵

1. 装 Java 21 + NeoForge 1.21.1（21.1.x）。
2. 选一个包：只要性能 + 玩法选 `base`，单机推荐 `default`，要完整材料包选 `full`，极限音画选 `ultra`（仅 PC）。
3. 在启动器（ZalithLauncher / Pojav / Modrinth App / Prism / HMCL）里「导入整合包」选中 `.mrpack`。
4. 想直接拿文件而不是 mrpack 的话，看 `packages` 分支里每版一个的文件夹。
5. 手机上 Music HUD 若渲染异常，删掉 Modern UI + Music HUD 两个 jar 即可（Modern UI 官方系统列表不含 Android）。

## CI 在测什么喵

- **verify**（3.11 / 3.12）：文档结构 + 排版 lint + 六个清单与 `editions.json` 校验 + `mods/` `mods-add/` `mods-ext/` 的 `sha256sum -c`。
- **perf-manifest**：`perf-mods.json` 的 28 个按 Modrinth 下载验哈希。
- **server-smoke**（base / perf / addons 三变体）：真起 NeoForge 1.21.1 服务器，`/tick query`、状态查询、离线登录、负载 289 区块 + 300 只牛。
- **release**（`v*` tag）：构建 12 个 `.mrpack` 并断言命名、档位组成（base 1 个材质包无体验优化、default 4 个、full/ultra 8 个、mobile 不含 NeoCocoa/Spark/Observable、每个包都有 battlemusic 与 overrides 配置、手机版包含 MuoniumPlayer）。
- **packages**（push main / 手动）：CI 把每版文件物化到 `packages/` 并强推到 `packages` 分支（大文件走 LFS，省本地流量）。

## 参与进来喵

仓库全开着，不会写 Java 也能干活：

- 测模组 / 报崩溃：贴 `logs/latest.log` + `crash-reports/` + 当时在干嘛。
- 改清单：`editions.json`、`perf-mods.json`、`mods-add/mods-add.json`、`base-extras.json`、`ext-mods.json`、`ultra-mods.json` 都是纯 JSON。
- 改战斗音乐：换 `overrides/resourcepacks/AHCIDY-BattleMusic.zip` 里的 ogg + `overrides/config/battlemusic-client.toml` 的绑定。
- 写世界观（[docs/WORLD.md](docs/WORLD.md)）、汉化、截图、写脚本、修文档。

规矩：版本以清单为准；base 不加体验优化；不提交存档、日志、密钥。提交规范见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 致谢

- Team AppliedEnergistics（AE2 / GuideME / Applied Mekanistics）；Aidancbrady 等（Mekanism）
- JellySquid / IMS212（Sodium）、2No2Name（Lithium）、malte0811（FerriteCore）、RK_01（ImmediatelyFast）、juliand665 / LostLuma（Dynamic FPS）
- mezz（JEI / MezzConfig）、Snownee（Jade / 车万女仆）、TartaricAcid 与车万女仆贡献者、Apollo（Tectonic / Lithostitched / apollib）
- Furti_Two（Sons of Sins）、Serene Wave / Timeless Squad（TaCZ）、Ivan Molodetskikh（Mouse Tweaks）
- 28 个性能补全模组的作者（ModernFix、C2ME、Noisiumed、Sodium Extra、EntityCulling、Spark、Neruina、Chunky、Clumps……）
- Serilum（Collective）、SuperMartijn642（Connected Glass / Fusion / CoreLib）、CFPA（I18nUpdateMod）、JourneyMap 团队、nEkotune（Battle Music）
- Music HUD（Ephern）与 Modern UI（BloCyLimb）；CustomSkinLoader 作者
- ultra 的音效与视觉作者（Sound Physics、MAtmos、TaCZ SR、Iris、Distant Horizons、Continuity、ETF/EMF、3D Skin Layers）
- NeoForge 团队、Minecraft 模组工具链作者、MC 百科编辑们喵

## 许可与归属

`mods/`、`mods-add/`、`mods-add/resources-add/`、`mods-ext/` 以及各 JSON 清单指向的文件都是第三方作品，原样收录未改，著作权与许可见 [LICENSE](LICENSE)、[mods/NOTICE.md](mods/NOTICE.md)、[mods-add/NOTICE.md](mods-add/NOTICE.md)、[mods-ext/README.md](mods-ext/README.md)。Battle Music 是 CC-BY-4.0。哪位作者不希望自己的作品出现在这里，说一声就删喵。

本仓库自己写的部分（README、docs/、CONTRIBUTING.md、CHANGELOG.md、scripts/、各 JSON、`assets/banner.svg`、`overrides/` 里的配置与自制资源包）以 CC0 1.0 发布——但 `overrides/resourcepacks/AHCIDY-BattleMusic.zip` 里的曲子来自用户提供的 mp3，版权归原作者。

本仓库与 Mojang、Microsoft、NeoForge 以及各模组作者都没有从属关系。

---

想看看这个世界黄昏的样子，就挑一个 `.mrpack` 装进去开一局吧喵。觉得哪里不对，回来改就好。
