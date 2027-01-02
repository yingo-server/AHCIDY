# AHCIDY

![AHCIDY](assets/banner.svg)

> 文明不是被一场灾难抹掉的喵。它是自己慢慢老掉的：城市还在，机器还转，就是没人再动工修一座新的。
> 人家打算在这样的世界里开局，然后把这黄昏住成值得记下来的样子，喵。

**AHCIDY** = **A Human Civilization in Its Declining Years**，中文名**阿西代计划**。一个 Minecraft **1.21.1 / NeoForge** 整合包，也是一个公开写着的世界观项目喵。

![Minecraft 1.21.1](https://img.shields.io/badge/Minecraft-1.21.1-62B47A?style=flat-square)
![NeoForge 21.1](https://img.shields.io/badge/NeoForge-21.1-F16436?style=flat-square)
![Java 21](https://img.shields.io/badge/Java-21-007396?style=flat-square)
![Editions](https://img.shields.io/badge/Editions-4%20tiers%20%C3%97%2012%20packs-4B8BBE?style=flat-square)

## 目录

- [这是什么喵](#这是什么喵)
- [世界观](#世界观)
- [12 个发行包](#12-个发行包)
- [全部模组清单](#全部模组清单)
  - [公共底座：base 档（44 项）](#公共底座base-档44-项)
  - [default 档追加](#default-档追加)
  - [full 档追加](#full-档追加)
  - [ultra 档追加（仅 PC）](#ultra-档追加仅-pc)
  - [手机版剔除项](#手机版剔除项)
- [配置要求](#配置要求)
- [怎么装喵](#怎么装喵)
- [CI 在测什么喵](#ci-在测什么喵)
- [参与进来喵](#参与进来喵)
- [致谢](#致谢)
- [许可与归属](#许可与归属)

## 这是什么喵

三件事，随便你冲着哪件来。

**玩法**：科技线 AE2 + Mekanism，地形线 Tectonic + Lithostitched，战斗线 TaCZ + Sons of Sins，再加一个车万女仆和她的魔法书。Minecraft 1.21.1、NeoForge、Java 21。

**性能**：三档全带 Sodium / Lithium / FerriteCore / ImmediatelyFast / Dynamic FPS，再叠 `perf-mods.json` 里 28 个性能补全（ModernFix、C2ME、Noisiumed、EntityCulling、Sodium Extra……）。base 档**不含任何体验优化**，就是纯性能 + 玩法喵。

**社区**：仓库从头到尾开着，写一段地名、截一张地形图、报一个崩溃、改一行文档都算数。现在项目还很早期，整合包刚成形，地图没定稿，世界观文档还在长。

## 世界观

完整设定在 [docs/WORLD.md](docs/WORLD.md)，这里只说落到玩法上的那部分喵。

- **地形**：Tectonic 抬出来的高脊、断崖、内海，是上一纪反复改造大陆的痕迹。山是年轮，峡谷是伤痕。
- **威胁**：Sons of Sins 的七只罪兽。不是外来的入侵者，是没散干净的东西。
- **武力**：TaCZ 的枪。文明晚期没什么新发明，用的都是库存和仿制品。
- **陪伴**：车万女仆。她们比人类更记得文明原来的样子；魔法书是她们还在施展的旧技艺。
- **记忆**：AE2 的 ME 网络，一直记着谁搬走了什么、还剩多少、还能撑多久。
- **再生产**：Mekanism 和它的发电机，用旧矿脉、旧管线、旧反应堆勉强维持。

## 12 个发行包

命名是一条平行后缀：

```
AHCIDY-<档位>[-<平台>]-<获取>-<版本>.mrpack
档位: base | default | full | ultra
平台: base 不分平台；default/full 有 pc 与 mobile；ultra 只有 pc
获取: online | offline
```

| 文件 | 组成 | 项数 | 体积 |
|---|---|---|---|
| `AHCIDY-base-online-0.1.0.mrpack` | base · 在线 | 44 | 极小 |
| `AHCIDY-base-offline-0.1.0.mrpack` | base · 离线 | 44 | 157 MB |
| `AHCIDY-default-pc-online-0.1.0.mrpack` | default · PC · 在线 | 53 | 0.4 MB |
| `AHCIDY-default-pc-offline-0.1.0.mrpack` | default · PC · 离线 | 53 | 165 MB |
| `AHCIDY-default-mobile-online-0.1.0.mrpack` | default · 手机 · 在线 | 51 | 0.4 MB |
| `AHCIDY-default-mobile-offline-0.1.0.mrpack` | default · 手机 · 离线 | 51 | 162 MB |
| `AHCIDY-full-pc-online-0.1.0.mrpack` | full · PC · 在线 | 67 | 0.4 MB |
| `AHCIDY-full-pc-offline-0.1.0.mrpack` | full · PC · 离线 | 67 | 333 MB |
| `AHCIDY-full-mobile-online-0.1.0.mrpack` | full · 手机 · 在线 | 64 | 0.4 MB |
| `AHCIDY-full-mobile-offline-0.1.0.mrpack` | full · 手机 · 离线 | 64 | 329 MB |
| `AHCIDY-ultra-pc-online-0.1.0.mrpack` | ultra · PC · 在线 | 77 | 0.4 MB |
| `AHCIDY-ultra-pc-offline-0.1.0.mrpack` | ultra · PC · 离线 | 77 | 498 MB |

- `online`：`modrinth.index.json` 里只写 Modrinth 直链与 sha1/sha512，装的时候启动器自己去下；MuoniumPlayer 没有 Modrinth 条目，随包放在 `overrides/`。
- `offline`：`files` 为空，全部 jar 与材质包在 `overrides/` 里，不联网也能装。
- **手机版（mobile）**：`default` / `full` 各有一份，剔除 NeoCocoa、Spark、Observable；其余与 PC 相同，材质包也照带。
- **手机版想用音乐播放器（MuoniumPlayer）**：必须用 **ZalithLauncher + MobileGlues 渲染器**，别的启动器/渲染器（如 Pojav 原生 GL、Zink）下播放器不起作用甚至可能拖崩；不打算用就删掉那个 jar 喵。
- `ultra` 只出 PC 两包（online / offline），因为音效与视觉增强在手机上没意义。

## 全部模组清单

按「公用底座 + 逐档追加」列。同一 modId 重复出现时（Cloth Config：perf 与 mods-add 都有一份）只算一份。

### 公共底座：base 档（44 项）

**玩法 10 个（服务端要求的）**

| 模组 | 版本 | 说明 |
|---|---|---|
| Applied Energistics 2 | 19.2.20 | 数字仓储与自动化 |
| Applied Mekanistics | 1.6.3 | AE2 与 Mekanism 的桥 |
| GuideME | 21.1.22 | AE2 的游戏内向导书（AE2 前置） |
| Mekanism | 10.7.20 | 机械、化工、能源 |
| Mekanism: Generators | 10.7.20 | 发电模块 |
| Tectonic | 3.0.28 | 地形塑造，山脉与裂谷 |
| Lithostitched | 1.8.1 | 世界生成配置库（内嵌 apollib 1.2.0） |
| Touhou Little Maid | 1.5.4-neoforge+mc1.21.1 | 车万女仆 |
| Timeless & Classics Guns: Zero | 1.2.0-hotfix2 | TaCZ 枪械与射击 |
| Sons of Sins | 2.2.1. | 七宗罪生物 |

**全档位附加玩法 1 个（base-extras.json）**

| 模组 | 版本 | 说明 |
|---|---|---|
| Touhou Little Maid: Spell | 1.9.4-neoforge | 车万女仆附属：女仆可以用魔法书施法 |

**基础性能 5 个**

| 模组 | 版本 | 说明 |
|---|---|---|
| Sodium | 0.8.15+mc1.21.1 | 渲染管线重写 |
| Lithium | 0.15.4+mc1.21.1 | 逻辑 / AI / 物理优化 |
| FerriteCore | 7.0.3 | 内存压缩 |
| ImmediatelyFast | 1.6.16+1.21.1 | 即时模式渲染批处理 |
| Dynamic FPS | 3.11.4 | 后台降帧省电 |

**性能补全 28 个（perf-mods.json）**

| 模组 | 版本 | 说明 |
|---|---|---|
| ModernFix | 5.29.2+mc1.21.1 | 动态资源加载、降内存、启动加速 |
| EntityCulling | 1.12.3 | 异步剔除不可见实体（纯客户端） |
| BadOptimizations | 3.0.3 | 非渲染向杂项优化 |
| Sodium Extra | mc1.21.1-0.9.7+neoforge | Sodium 细项开关（纯客户端） |
| Reese's Sodium Options | mc1.21.1-2.2.9+neoforge | Sodium 设置可搜索列表（纯客户端） |
| More Culling | 1.0.11 | 树叶 / 信标 / 告示牌等批量剔除（纯客户端） |
| Noisiumed | 3.0.7 | 噪声生成加速 |
| C2ME (NeoForge) | 0.4.0-alpha.0.124+1.21.1 | 区块生成 / IO 多线程 |
| Structure Layout Optimizer | 1.0.14+1.21.1-neoforge | 结构布局加速 |
| Particle Core | 0.3.3+1.21+neoforge | 粒子剔除与批处理（纯客户端） |
| Chunky | 1.4.23 | 离线预生成区块 |
| Spark | 1.10.124-neoforge | 性能剖析（手机版剔除） |
| Neruina | 3.3.6 | 卡死 ticking 实体剔除 |
| Clumps | 19.0.0.1 | 经验球合并 |
| Put A Plug In it! | neoforge-1.21.1-1.4.2 | 内存泄漏修补 |
| Observable | 5.4.4+neoforge | tick 级剖析（手机版剔除） |
| ServerCore | 1.5.19+1.21.1 | 服务端动态视距 / 区块节流 |
| Ksyxis | 1.4.6 | 启动时移除多余出生区块 |
| LightLoad | 1.0.1 | 客户端启动加速（纯客户端） |
| Better Block Entities | 1.3.5+mc1.21.1 | 方块实体渲染优化（纯客户端） |
| AI Improvements | 0.5.3 | 实体 AI / 寻路优化 |
| Krypton Reno | 0.2.28.1-1.21.1 | 网络栈优化（联机才有意义） |
| Cloth Config API | 15.0.166+neoforge | 前置库（More Culling 需要） |
| Resourceful Config | 3.0.11 | 前置库（Structure Layout Optimizer 需要） |
| Kotlin for Forge | 5.14.0 | 前置库（Particle Core、Observable 需要） |
| Fzzy Config | 0.7.7+fix1+1.21+neoforge | 前置库（Particle Core 需要） |
| Configurable | 3.5.4 | 前置库（Neruina 需要） |
| Architectury API | 13.0.12+neoforge | 前置库（Observable 需要） |

### default 档追加

在 base（44）上叠这些，共 53 项（手机 51）：

**体验优化 4 个**

| 模组 | 版本 | 说明 |
|---|---|---|
| Just Enough Items | 19.76.1.484 | 配方查询（JEI） |
| MezzConfig | 0.7.6 | JEI 的配置库 |
| Jade | 15.10.6 | 看向方块显示信息 |
| Mouse Tweaks | 2.26.1 | 背包鼠标手势 |

**ext 2 个（ext-mods.json）**

| 模组 | 版本 | 说明 |
|---|---|---|
| MuoniumPlayer | 3.2.8 | 音乐播放器客户端（8 个音源、逐字歌词、灵动岛）；本地 jar，手机端需要 ZalithLauncher + MobileGlues |
| CustomSkinLoader | 15.2-Universal | 万用皮肤补丁：离线 / 第三方账号也能显示皮肤 |

**材质包 3 个（2 个 32x + 1 个红石）**

| 材质包 | 版本 | 说明 |
|---|---|---|
| Faithful 32x | 1.21.1-june-2026 | 原版画风的两倍分辨率 |
| Prime's HD Textures | 37 | 32x 重绘，带 PBR 贴图 |
| Redstone Tweaks | 2.4.5 | 红石元件状态一目了然 |

### full 档追加

在 default 上再叠 mods-add 的 10 个（Cloth Config 与 base 里那份重复，去重后 +9）与另外 5 个材质包，共 67 项（手机 64）：

**mods-add 可选模组 + 依赖库 10 个**

| 模组 | 版本 | 说明 |
|---|---|---|
| JourneyMap | 1.21.1-6.0.12+neoforge | 旅行地图（小地图 / 路径点 / 网页地图） |
| Double Doors | 1.21.1-7.7 | 双开门 |
| Connected Glass | 1.1.15-neoforge-mc1.21 | 连纹玻璃 |
| More Mouse Tweaks | 1.1.1+1.21.1 | 鼠标手势强化 |
| I18nUpdateMod | 3.8.0+forge | 自动加载 CFPA 汉化资源包 |
| NeoCocoa | 1.0.1-1.21.1 | 输入法支持（纯 PC；手机版剔除） |
| Collective | 1.21.1-9.13 | 依赖库（Double Doors 需要） |
| Fusion (Connected Textures) | 1.3.20-neoforge-mc1.21.1 | 依赖库（Connected Glass 需要） |
| SuperMartijn642's Core Lib | 1.1.30-neoforge-mc1.21 | 依赖库（Connected Glass 需要） |
| Cloth Config API | 15.0.166+neoforge | 依赖库（More Mouse Tweaks 需要，与 base 那份额外一份，去重后只算一次） |

**材质包追加 5 个**

| 材质包 | 版本 | 说明 |
|---|---|---|
| Alacrity | 39 | 32x 精细重绘，偏写实 |
| Patrix 32x | 72 | 写实向 32x（basic 版） |
| Marlowww+ (Vanilla+) | 21.11 | 高对比 32x，PvP 向 |
| Dramatic Skys | 1.5.3.36.6 | 高清天空与云层 |
| 红石辅助 RedstoneAuxiliary | 1.21.5-2.0 | 原版风格的红石方向 / 状态提示 |

### ultra 档追加（仅 PC）

在 full 上再加 10 个音效与视觉增强，共 77 项：

| 模组 | 版本 | 类别 | 说明 |
|---|---|---|---|
| Sound Physics Remastered | neoforge-1.21.1-1.5.5 | 音效 | 声音物理化：回声、水下闷音、隔墙衰减 |
| MAtmos - Ambient sound | 8.0 | 音效 | 环境氛围音（风、鸟、水流、洞穴） |
| TCT Core | 2.2 | 依赖 | MAtmos 前置 |
| TaCZ SR | 0.1 | 音效 | TaCZ 枪械音效重制 |
| Iris Shaders | 1.8.14-beta.1+1.21.1-neoforge | 视觉 | 光影加载器（配 Sodium） |
| Distant Horizons | 3.5.0-1.21.1 | 视觉 | 远景 LOD |
| Continuity: NeoForged | 3.0.15+1.21.1 | 视觉 | 连接材质（CTM） |
| ETF (Entity Texture Features) | 7.2.11-neoforge-1.21 | 视觉 | 实体随机 / 眨眼 / 发光材质 |
| EMF (Entity Model Features) | 3.3.17-neoforge-1.21 | 视觉 | 实体自定义模型 |
| 3D Skin Layers | 1.12.0 | 视觉 | 皮肤层次立体化 |

### 手机版剔除项

`*-mobile-*` 从对应 PC 档里删掉这 3 个：

| 模组 | 原因 |
|---|---|
| NeoCocoa | 依赖 X11/Cocoa 原生库 `x11cocoainput`，Android 上 `UnsatisfiedLinkError` 直接崩（已实测） |
| Spark | 桌面 JVM 剖析工具（JNA / ByteBuddy attach） |
| Observable | 桌面 JVM 剖析工具 |

MuoniumPlayer 手机版保留，但**必须用 ZalithLauncher + MobileGlues 渲染器**才起作用喵。

## 配置要求

完整对照在 [docs/REQUIREMENTS.md](docs/REQUIREMENTS.md)。实测基线只有一条：**天玑 7025 + 8 GB** 跑旧全可选包（≈ 现 full 含 JourneyMap 小地图）是 **44 FPS**，小地图是最大头，去掉后 base / default 估算 50–60。

| 档位 | 安卓（骁龙 / 天玑） | Windows（Intel / AMD CPU · NVIDIA / AMD 显卡） |
|---|---|---|
| base | 骁龙 695 / 天玑 7025 起，8 GB | i3-12100F / R5 5500 · GTX 1650 / RX 6400，8 GB |
| default | 骁龙 695 / 天玑 7025 起（稳 60 上 7+ Gen 2 / 8200），8–12 GB | i5-12400F / R5 5600 · GTX 1660S / RX 6600，16 GB |
| full | 骁龙 7+ Gen 2 / 天玑 8200 起，12 GB | i5-13400F / R7 5700X · RTX 3060 12G / RX 6650 XT，16–32 GB |
| ultra | 仅 PC | i5-13600K / R7 7800X3D · RTX 4060 Ti / RX 7700 XT，32 GB |

## 怎么装喵

1. 装 Java 21。
2. 装 NeoForge 1.21.1（21.1.x）客户端，或者直接用启动器导入：ZalithLauncher、PojavLauncher 系列、Modrinth App、Prism / HMCL 都认 `.mrpack`。
3. 挑一个包：单机推荐 `default`（PC）或 `full`；要极限画质与音效挑 `ultra`（仅 PC）；只要性能与玩法挑 `base`。
4. 在启动器里「导入整合包」选中 `.mrpack`，等它下完依赖与模组。
5. 手机党要开音乐播放器，确认渲染器是 **MobileGlues**（ZalithLauncher 里选）。

校验文件完整性：

```bash
cd mods && sha256sum -c SHA256SUMS          # 基础 19 个 jar
cd mods-add && sha256sum -c SHA256SUMS      # 可选模组 10 个
cd mods-ext && sha256sum -c SHA256SUMS      # MuoniumPlayer
```

## CI 在测什么喵

每次 push / PR / 手动 workflow_dispatch：

- **verify**（Python 3.11 与 3.12 各一遍）：`scripts/verify.py` 查文档结构（唯一 H1、标题不重复、目录锚点、相对链接与图片路径），`lint_markdown.py` 查排版（不许 Tab / 行尾空格 / emoji、代码块配对），`check_manifests.py` 查七个清单与 `editions.json`，`sha256sum -c` 校验 `mods/` `mods-add/` `mods-ext/`。
- **perf-manifest**：把 `perf-mods.json` 的 28 个模组从 Modrinth 下载并逐个验 sha1/sha512。
- **server-smoke**（base / perf / addons 三变体）：真起一台 NeoForge 1.21.1 服务器，装上服务端可用的模组，`server_test.py` 走「等 Done → `/tick query` 采 MSPT → 20 次状态查询 → 离线登录 → 闲置 30 秒数 Can't keep up → 负载 289 区块 + 300 只牛 → `/stop`」。
- **release**（打 `v*` tag 时）：按 `editions.json` 构建 12 个 `.mrpack`，断言命名规则、档位组成（base 无体验优化、default 有 3 个材质包、full/ultra 有 8 个、mobile 不含 NeoCocoa/Spark/Observable），然后发到 Release。

## 参与进来喵

仓库从头到尾开着，没有内部名单，也不用先证明自己够格，不会写 Java 也能干活喵。

- 测模组：装上跑两小时，把崩溃、卡顿、贴图错位报上来（`logs/latest.log` + `crash-reports/` + 当时在干嘛）。
- 调性能：照清单一条一条装、一条一条测，告诉人家变化与机器配置。
- 改清单：`editions.json`、`perf-mods.json`、`mods-add/mods-add.json`、`base-extras.json`、`ext-mods.json`、`ultra-mods.json` 都是纯 JSON，提 PR 时 CI 会检查格式与依赖。
- 写世界观：往 [docs/WORLD.md](docs/WORLD.md) 加地名、势力、历法、七宗罪来历。
- 做汉化、截图、写脚本、修文档，都欢迎。

规矩几条：模组版本以清单文件为准，升级单独开 PR；base 档不加体验优化；不提交存档、日志和密钥。提交方式见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 致谢

这套包里的每一行代码都不是人家写的，是下面这些人很多年的成果喵。请把 star 和下载量给原作者。

- Team AppliedEnergistics：Applied Energistics 2、GuideME、Applied Mekanistics
- Aidancbrady、Thommy101、Thiakil、pupnewfster、dizzyd：Mekanism 与 Generators
- JellySquid (jellysquid3)、IMS212：Sodium；JellySquid、2No2Name：Lithium
- malte0811：FerriteCore；RK_01：ImmediatelyFast；juliand665、LostLuma：Dynamic FPS
- mezz：JEI、MezzConfig；Snownee：Jade、车万女仆；TartaricAcid 与车万女仆全体贡献者
- Apollo：Tectonic、Lithostitched、apollib；Furti_Two：Sons of Sins
- Serene Wave Studio / Timeless Squad：TaCZ；Ivan Molodetskikh：Mouse Tweaks
- perf-mods.json 里 28 个性能模组的作者们（ModernFix、C2ME、Noisiumed、Sodium Extra、EntityCulling、Spark、Neruina、Chunky、Clumps⋯）
- mods-add 的可选模组与依赖库作者：Serilum（Collective）、SuperMartijn642（Connected Glass / Fusion / CoreLib）、TartaricAcid（NeoCocoa 之外的 TLM 生态）、CFPA（I18nUpdateMod）、JourneyMap 团队
- ext：云杉、心事抱抱、N0ne、eyz2021、Chryui（MuoniumPlayer）；CustomSkinLoader 作者
- ultra：Sound Physics 团队、MAtmos、TaCZ SR、Iris、Distant Horizons、Continuity、ETF/EMF、3D Skin Layers 的作者
- 以及 NeoForge 团队、Minecraft 模组工具链的作者、MC 百科的编辑们喵

## 许可与归属

`mods/`（19 个 jar）、`mods-add/`（10 个 jar + 8 个材质包）、`mods-ext/`（MuoniumPlayer）、`mods-add/resources-add/` 以及 `perf-mods.json` / `ultra-mods.json` / `base-extras.json` / `ext-mods.json` 指向的文件，都是**第三方作品**，原样收录、未作修改，著作权与许可见 [LICENSE](LICENSE)、[mods/NOTICE.md](mods/NOTICE.md)、[mods-add/NOTICE.md](mods-add/NOTICE.md)、[mods-ext/README.md](mods-ext/README.md)。哪位作者不希望自己的作品出现在这里，说一声就删喵。

本仓库自己写的部分（README、docs/、CONTRIBUTING.md、CHANGELOG.md、scripts/、各 JSON 清单、`assets/banner.svg`）以 CC0 1.0 发布，随便用、随便改、随便商用，不用署名也不用问。

本仓库与 Mojang、Microsoft、NeoForge 以及各模组作者都没有从属关系。

---

想看看这个世界黄昏的样子，就把对应的 `.mrpack` 装进去开一局吧喵。觉得哪里不对，回来改就好。
