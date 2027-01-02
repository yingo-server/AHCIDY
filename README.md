# AHCIDY

![AHCIDY](assets/banner.svg)

> 文明不是被一场灾难抹掉的喵。它是自己慢慢老掉的：城市还在，机器还转，就是没人再动工修一座新的。
> 人家打算在这样的世界里开局，然后把这黄昏住成值得记下来的样子，喵。

**AHCIDY** 是 **A Human Civilization in Its Declining Years** 的缩写，中文名叫**阿西代计划**。这是一个 Minecraft **1.21.1 / NeoForge** 整合包，也是个谁都能来踩一脚的公开世界观项目喵。

![Minecraft 1.21.1](https://img.shields.io/badge/Minecraft-1.21.1-62B47A?style=flat-square)
![NeoForge](https://img.shields.io/badge/NeoForge-21.1-F16436?style=flat-square)
![Java 21](https://img.shields.io/badge/Java-21-007396?style=flat-square)
![Mods](https://img.shields.io/badge/Mods-19%2B22-4B8BBE?style=flat-square)
![CI](https://img.shields.io/badge/CI-server%20smoke-2e7d32?style=flat-square)

## 目录

- [这是什么喵](#这是什么喵)
- [世界观（暮年那套）](#世界观暮年那套)
- [整合包里有什么喵](#整合包里有什么喵)
- [性能优化补全喵](#性能优化补全喵)
- [可选扩展：mods-add](#可选扩展mods-add)
- [怎么装喵](#怎么装喵)
- [路线图](#路线图)
- [CI 在测什么喵](#ci-在测什么喵)
- [参与进来喵](#参与进来喵)
- [致谢](#致谢)
- [许可与归属](#许可与归属)

## 这是什么喵

三件事，冲着哪件来都行喵。

整合包。19 个模组打底，另外还有一份 22 个性能优化模组的补全清单。Minecraft 1.21.1，NeoForge，Java 21，依赖都在包里了，解压进 `mods/` 就能开一局喵，不用先去别处找八个前置（人家最烦那个了）。

世界观。题材是文明的暮年，不是末日哦。没有陨石，没有丧尸围城，只有一代人慢慢发现自己成了最后一代，而这一代人还在拧螺丝、修反应堆、给女仆上发条喵。地形是上一纪留下的，枪是上一代军械库里的，七宗罪是废墟里没散干净的东西。

一个谁都能加一脚的仓库。写一段地名、截一张地形图、报一个崩溃、改一行文档，都算喵。项目还很早期，整合包刚成形，地图没定稿，世界观文档也还在长，这时候提的东西基本都能落进主干哦。

## 世界观（暮年那套）

完整设定在 [docs/WORLD.md](docs/WORLD.md)，这里只说它怎么落到玩法上喵。

- **地形**：Tectonic 抬出来的高脊、断崖、内海，被解释成上一纪反复改造大陆的痕迹。山是年轮，峡谷是伤痕喵。
- **威胁**：Sons of Sins 的七只罪兽。不是外来的入侵者哦，是没散掉的东西。
- **武力**：TaCZ 的枪。文明晚期没啥新发明，能用的是库存和仿制品，喵。
- **陪伴**：车万女仆。她们比人类更记得文明原来的样子。
- **记忆**：AE2 的 ME 网络，一直记着谁搬走了什么、还剩多少、还能撑多久。
- **再生产**：Mekanism 和它的发电机，用旧矿脉、旧管线、旧反应堆勉强撑着。

这套对应关系不是硬凑的说明书啦，写东西的时候可以改。想加一条新的，开 issue 或者直接改 [docs/WORLD.md](docs/WORLD.md) 都行喵。

## 整合包里有什么喵

19 个 jar，逐条数据（作者、大小、来源链接、许可、是不是纯客户端）在 [mods.json](mods.json) 和 [mods/NOTICE.md](mods/NOTICE.md) 里喵。

|  |  |  |  |
| --- | --- | --- | --- |
| <img src="assets/icons/ae2.webp" width="64" alt="Applied Energistics 2"><br><sub>Applied Energistics 2</sub> | <img src="assets/icons/appmek.webp" width="64" alt="Applied Mekanistics"><br><sub>Applied Mekanistics</sub> | <img src="assets/icons/dynamic_fps.webp" width="64" alt="Dynamic FPS"><br><sub>Dynamic FPS</sub> | <img src="assets/icons/ferritecore.webp" width="64" alt="Ferrite Core"><br><sub>Ferrite Core</sub> |
| <img src="assets/icons/guideme.png" width="64" alt="GuideME"><br><sub>GuideME</sub> | <img src="assets/icons/immediatelyfast.webp" width="64" alt="ImmediatelyFast"><br><sub>ImmediatelyFast</sub> | <img src="assets/icons/jade.webp" width="64" alt="Jade"><br><sub>Jade</sub> | <img src="assets/icons/jei.webp" width="64" alt="Just Enough Items"><br><sub>Just Enough Items</sub> |
| <img src="assets/icons/lithium.webp" width="64" alt="Lithium"><br><sub>Lithium</sub> | <img src="assets/icons/lithostitched.png" width="64" alt="Lithostitched"><br><sub>Lithostitched</sub> | <img src="assets/icons/mekanism.webp" width="64" alt="Mekanism"><br><sub>Mekanism</sub> | <img src="assets/icons/mekanismgenerators.webp" width="64" alt="Mekanism: Generators"><br><sub>Mekanism: Generators</sub> |
| <sub>MezzConfig（库）</sub> | <img src="assets/icons/mousetweaks.webp" width="64" alt="Mouse Tweaks"><br><sub>Mouse Tweaks</sub> | <img src="assets/icons/sodium.webp" width="64" alt="Sodium"><br><sub>Sodium</sub> | <img src="assets/icons/sons_of_sins.webp" width="64" alt="Sons of Sins"><br><sub>Sons of Sins</sub> |
| <img src="assets/icons/tectonic.webp" width="64" alt="Tectonic"><br><sub>Tectonic</sub> | <img src="assets/icons/tacz.webp" width="64" alt="Timeless & Classics Guns: Zero"><br><sub>Timeless & Classics Guns: Zero</sub> | <img src="assets/icons/touhou_little_maid.webp" width="64" alt="Touhou Little Maid"><br><sub>Touhou Little Maid</sub> |  |

| 模组 | modId | 版本 | 在包里做什么 |
|---|---|---|---|
| Sodium | `sodium` | 0.8.15+mc1.21.1 | 重写渲染管线，帧数的大头喵 |
| Lithium | `lithium` | 0.15.4+mc1.21.1 | 游戏逻辑、AI、物理的通用优化 |
| FerriteCore | `ferritecore` | 7.0.3 | 压内存，方块状态和模型 |
| ImmediatelyFast | `immediatelyfast` | 1.6.16+1.21.1 | 即时模式渲染批处理 |
| Dynamic FPS | `dynamic_fps` | 3.11.4 | 挂到后台就降帧省电 |
| Jade | `jade` | 15.10.6 | 看向方块显示信息 |
| Mouse Tweaks | `mousetweaks` | 2.26.1 | 背包鼠标手势（滚轮整组搬东西那个） |
| Just Enough Items | `jei` | 19.76.1.484 | 配方查询 |
| MezzConfig | `mezz_config` | 0.7.6 | JEI 的配置库，属于前置喵 |
| Applied Energistics 2 | `ae2` | 19.2.20 | 数字仓储与自动化 |
| Applied Mekanistics | `appmek` | 1.6.3 | AE2 和 Mekanism 之间的桥 |
| GuideME | `guideme` | 21.1.22 | AE2 的游戏内向导书 |
| Mekanism | `mekanism` | 10.7.20 | 机械、化工、能源 |
| Mekanism: Generators | `mekanismgenerators` | 10.7.20 | 发电模块 |
| Tectonic | `tectonic` | 3.0.28 | 地形塑造，山脉与裂谷 |
| Lithostitched | `lithostitched` | 1.8.1 | 世界生成配置库 |
| Touhou Little Maid | `touhou_little_maid` | 1.5.4-neoforge+mc1.21.1 | 女仆与基地生活 |
| Timeless & Classics Guns: Zero | `tacz` | 1.2.0-hotfix2 | 枪械与射击系统 |
| Sons of Sins | `sons_of_sins` | 2.2.1. | 七宗罪生物，废土里那七只罪兽 |

有两点早点告诉人家喵。第一，`lithostitched` 内嵌 apollib 1.2.0，`tectonic` 内嵌 apollib 1.1.6，同一个 modId 两个版本，真冲起来就统一到 1.2.0。第二，`jei` 依赖 `mezz_config`，`ae2` 依赖 `guideme`，`appmek` 依赖 `ae2` 和 `mekanism`，这些包里都有啦。更细的分层在 [docs/MODPACK.md](docs/MODPACK.md)。

## 性能优化补全喵

现在的优化只做了四件：Sodium 管渲染，Lithium 管逻辑，FerriteCore 管内存，ImmediatelyFast 管即时渲染，再加 Dynamic FPS 管后台喵。剩下的缺口都在 [perf-mods.json](perf-mods.json) 里，一共 28 个（22 个优化 + 6 个依赖库），都确认过有 1.21.1 + NeoForge 版本哦：

|  |  |  |  |  |
| --- | --- | --- | --- | --- |
| <img src="assets/icons/modernfix.webp" width="64" alt="ModernFix"><br><sub>ModernFix</sub> | <img src="assets/icons/entityculling.webp" width="64" alt="EntityCulling"><br><sub>EntityCulling</sub> | <sub>BadOptimizations</sub> | <img src="assets/icons/sodium-extra.webp" width="64" alt="Sodium Extra"><br><sub>Sodium Extra</sub> | <img src="assets/icons/reeses-sodium-options.png" width="64" alt="Reese's Sodium Options"><br><sub>Reese's Sodium Options</sub> |
| <img src="assets/icons/moreculling.webp" width="64" alt="More Culling"><br><sub>More Culling</sub> | <img src="assets/icons/noisiumed.webp" width="64" alt="Noisiumed"><br><sub>Noisiumed</sub> | <img src="assets/icons/c2me-neoforge.webp" width="64" alt="C2ME (NeoForge)"><br><sub>C2ME (NeoForge)</sub> | <img src="assets/icons/structure-layout-optimizer.webp" width="64" alt="Structure Layout Optimizer"><br><sub>Structure Layout Optimizer</sub> | <img src="assets/icons/particle-core.webp" width="64" alt="Particle Core"><br><sub>Particle Core</sub> |
| <img src="assets/icons/chunky.webp" width="64" alt="Chunky"><br><sub>Chunky</sub> | <img src="assets/icons/spark.webp" width="64" alt="Spark"><br><sub>Spark</sub> | <sub>Neruina</sub> | <img src="assets/icons/clumps.webp" width="64" alt="Clumps"><br><sub>Clumps</sub> | <img src="assets/icons/put-a-plug-in-it.webp" width="64" alt="Put A Plug In it!"><br><sub>Put A Plug In it!</sub> |
| <img src="assets/icons/observable.png" width="64" alt="Observable"><br><sub>Observable</sub> | <img src="assets/icons/servercore.webp" width="64" alt="ServerCore"><br><sub>ServerCore</sub> | <img src="assets/icons/ksyxis.webp" width="64" alt="Ksyxis"><br><sub>Ksyxis</sub> | <img src="assets/icons/lightload.webp" width="64" alt="LightLoad"><br><sub>LightLoad</sub> | <img src="assets/icons/better-block-entities.png" width="64" alt="Better Block Entities"><br><sub>Better Block Entities</sub> |
| <img src="assets/icons/ai-improvements.png" width="64" alt="AI Improvements"><br><sub>AI Improvements</sub> | <img src="assets/icons/krypton-fnp.webp" width="64" alt="Krypton Reno"><br><sub>Krypton Reno</sub> | <img src="assets/icons/cloth-config.webp" width="64" alt="Cloth Config API"><br><sub>Cloth Config API</sub> | <img src="assets/icons/resourceful-config.webp" width="64" alt="Resourceful Config"><br><sub>Resourceful Config</sub> | <img src="assets/icons/kotlin-for-forge.webp" width="64" alt="Kotlin for Forge"><br><sub>Kotlin for Forge</sub> |
| <img src="assets/icons/fzzy-config.png" width="64" alt="Fzzy Config"><br><sub>Fzzy Config</sub> | <img src="assets/icons/configurable.png" width="64" alt="Configurable"><br><sub>Configurable</sub> | <img src="assets/icons/architectury-api.webp" width="64" alt="Architectury API"><br><sub>Architectury API</sub> |  |  |

仓库不分发这 28 个 jar，只放清单喵。要装就跑一条命令，脚本会从 Modrinth 官方接口取文件，顺手把 sha1/sha512 验掉：

```bash
python3 scripts/fetch_perf_mods.py --dest mods --server-only   # 只取服务端能用的
python3 scripts/fetch_perf_mods.py --dest mods                  # 全取（客户端也要装）
```

其中有 6 个是纯客户端的，装在专用服务端会在 prelaunch 就崩掉喵：EntityCulling、Sodium Extra、Reese's Sodium Options、More Culling、Particle Core、LightLoad。具体怎么调看 [docs/MODPACK.md](docs/MODPACK.md) 里那份分层说明；实测数据欢迎往 issue 里贴，帧数和 TPS 各是多少、开没开光影、显卡型号，有这些就够人家看了喵。哪一条在你机器上是负优化，那也是有效结论，人家会记进去的。

## 可选扩展：mods-add

整合包本体之外还有两个可选目录，默认不装也能开局喵：

- [mods-add/](mods-add/README.md)：6 个模组，NeoCocoa（输入法）、I18nUpdateMod（自动汉化）、JourneyMap（旅行地图）、More Mouse Tweaks（鼠标手势强化）、Double Doors（双开门）、Connected Glass（连纹玻璃），另有 4 个必需依赖库（Collective、Fusion、SuperMartijn642's Core Lib、Cloth Config）。
- [resources-add/](mods-add/resources-add/README.md)：6 个 32x 方向材质包（Faithful 32x、Alacrity、Prime's HD Textures、Patrix 32x、Marlowww+、Dramatic Skys）和 2 个红石材质包（Redstone Tweaks、红石辅助）。

每个模组干什么、装客户端还是双端、许可是怎么标的，都写在 `mods-add/README.md` 和 `mods-add/NOTICE.md` 里喵，人家这边就不重复啦。

## 发行包（Modrinth 格式，八个包）喵

每次打 tag，GitHub Actions 自动构建并挂到 Release 上。八个包全是 **Modrinth 格式（.mrpack）**，ZalithLauncher、PojavLauncher 系列、Modrinth App、Prism、HMCL 都认喵。

组成由 [editions.json](editions.json) 定死：

- **基础版（base）**：**性能至上**，不含任何体验优化。玩法模组（AE2、Applied Mekanistics、Mekanism 与 Generators、GuideME、Tectonic、Lithostitched、车万女仆、TaCZ、Sons of Sins）+ 基础性能（Sodium、Lithium、FerriteCore、ImmediatelyFast、Dynamic FPS）+ `perf-mods.json` 里 28 个性能补全 = **43 个 jar**。JEI / Jade / MouseTweaks 这些一个都不进。
- **可选版（optional）**：基础版 + 体验优化（JEI、Jade、MouseTweaks、MezzConfig）+ mods-add 的 6 个可选模组与 4 个依赖库 + 6 个 32x 方向材质包 + 2 个红石材质包 = 64 项。
- **标准 / 手机**：手机变体剔除 desktop-only 模组（现在是 NeoCocoa），其余交给 `mobile-mods.json` 后续叠加。
- **在线获取 / 离线包**：在线版 `modrinth.index.json` 只写 Modrinth 直链和哈希；离线版 `files` 为空，文件全塞 `overrides/`，不联网也能装。

| 包 | 说明 | 体积 |
|---|---|---|
| `AHCIDY-base-online-0.1.0.mrpack` | 基础版在线获取 | 极小 |
| `AHCIDY-base-offline-0.1.0.mrpack` | 基础版离线包，43 个 jar | 约 157 MB |
| `AHCIDY-base-mobile-online-0.1.0.mrpack` | 基础版·手机·在线 | 极小 |
| `AHCIDY-base-mobile-offline-0.1.0.mrpack` | 基础版·手机·离线 | 约 157 MB |
| `AHCIDY-optional-online-0.1.0.mrpack` | 可选版在线获取 | 约 0.4 MB |
| `AHCIDY-optional-offline-0.1.0.mrpack` | 可选版离线包 | 约 333 MB |
| `AHCIDY-optional-mobile-online-0.1.0.mrpack` | 可选版·手机·在线 | 约 0.4 MB |
| `AHCIDY-optional-mobile-offline-0.1.0.mrpack` | 可选版·手机·离线，已去掉 NeoCocoa | 约 333 MB |

手机端兼容清单在 [docs/MOBILE.md](docs/MOBILE.md)：实测会崩的只有 NeoCocoa 一个（X11/Cocoa 原生库），其余都能加载。

## 怎么装喵

1. 装 Java 21。
2. 装 NeoForge 1.21.1（21.1.x）客户端。
3. 把这个仓库 `mods/` 里的 19 个 jar 放进 `.minecraft/mods/` 喵。别用 `mods.7z` 里的旧版本，仓库这份最新的。想要输入法、地图、双开门那类顺手的，再从 [mods-add/](mods-add/README.md) 里挑几个加进去。
4. 想要性能补全，再跑一遍上面的 `fetch_perf_mods.py`。
5. 启动。看到主菜单就说明依赖没问题啦，崩了就把 `logs/latest.log` 贴到 issue。

`mods/SHA256SUMS` 存着每个 jar 的哈希，想确认文件没坏可以跑一遍喵：

```bash
cd mods && sha256sum -c SHA256SUMS
```

## 路线图

分三个阶段，取名余温、残响、长夜，细项在 [docs/ROADMAP.md](docs/ROADMAP.md) 喵。现在在余温阶段：整合包基线有了，清单落库了，文档和 CI 也搭好了；还差 apollib 版本统一、性能补全落地、第一个能玩的存档。

第二阶段要把科技线做成有主线的任务书，让 AE2 的仓储和 Mekanism 的能源能接起来；第三阶段才谈多人服、性能压测留档和正式发布。想跳过阶段直接做后面的事也没关系哦，只是别指望人家帮你想清楚啦。

## CI 在测什么喵

每次 push 和 PR，GitHub Actions 会跑这些：

- **verify**（Python 3.11 和 3.12 各跑一遍）：`scripts/verify.py` 查 README 只有一个 H1、标题不重复、目录锚点能跳、相对链接都指到真文件；`scripts/lint_markdown.py` 查排版（不许 Tab、不许行尾空格、代码块要配对、不许 emoji 喵）；`scripts/check_manifests.py` 查四个清单的结构；`sha256sum -c` 查 `mods/` 和 `mods-add/` 的 jar 哈希。
- **perf-manifest**：把 [perf-mods.json](perf-mods.json) 里 28 个模组全下载一遍，逐个验 sha1/sha512，把每个模组的 side 判定写进 job summary。
- **server-smoke**（两个变体）：真起一台 NeoForge 1.21.1 服务器。`base` 只装 15 个服务端可用的基础模组，`perf` 再叠上服务端能用的优化模组与依赖库。两个都跑 `scripts/server_test.py`：等 `Done (x.xxxs)! For help`，`/tick query` 采 MSPT，20 次状态查询测延迟，`scripts/mc_probe.py` 发一次离线登录（真按 Minecraft 协议来的，不是刷日志喵），静置 30 秒数 `Can't keep up`，最后 `/stop`。

每次的结果写成表格进 Actions 的 job summary，日志、崩溃报告和 `server-report.json` 作为 artifact 留 14 天喵。最近一次的数据和解读在 [docs/BENCH.md](docs/BENCH.md)，注意那组数字只能证明没回归，不能拿来给优化模组打分，300 只牛加 289 区块在 4 核 runner 上压不出区别的啦。

## 参与进来喵

仓库从头到尾都开着。没有内部名单，也不用先证明自己够格，不会写 Java 也能干活喵。

现在能做的活儿，挑一件就好：

- 测模组。装上跑两个小时，把崩溃、卡顿、贴图错位报上来。有用的报告就三样：`logs/latest.log`、`crash-reports/` 里对应的文件、当时你在干嘛。
- 调性能。照上面那份清单一条一条装、一条一条测，告诉人家变化，顺便写上机器配置喵。
- 加优化。发现清单里缺了好用的优化模组，改 [perf-mods.json](perf-mods.json) 提 PR，CI 会替你验能不能下载、能不能起服。
- 写世界观。往 [docs/WORLD.md](docs/WORLD.md) 里加地名、势力、历法、七宗罪的来历，两三百字，说清它在世界里的位置就行喵。
- 做汉化。任务文本、向导书、界面词汇，专有名词统一，拿不准的先开 issue 商量。
- 截图。Tectonic 的种子千奇百怪，挑出好看的山脊、断崖、内海，附种子和坐标喵。
- 写脚本。`scripts/` 现在有好几个了，还能加种子巡检、清单比对、更新日志生成。
- 修文档。错字、过时版本号、失效链接，直接改啦。

提交方式、分支命名、PR 里要写什么，都在 [CONTRIBUTING.md](CONTRIBUTING.md)。改完跑一下 `python3 scripts/verify.py` 和 `python3 scripts/lint_markdown.py`，CI 查的也是这两条，本地过了基本就过了喵。

规矩就几条：模组版本以 [mods.json](mods.json) 和 [perf-mods.json](perf-mods.json) 为准，升级版本单独开 PR；不加第二个通用优化模组（OptiFine 那类）；不提交存档、日志和密钥。

## 致谢

这套包里的每一行代码都不是人家写的，是下面这些人很多年的成果喵。请把 star 和下载量给原作者，人家只是把他们摆到了一起。

- Team AppliedEnergistics：Applied Energistics 2、GuideME、Applied Mekanistics
- Aidancbrady、Thommy101、Thiakil、pupnewfster、dizzyd：Mekanism 与 Generators
- JellySquid (jellysquid3)、IMS212：Sodium
- JellySquid、2No2Name：Lithium
- malte0811：FerriteCore
- RK_01：ImmediatelyFast
- juliand665、LostLuma：Dynamic FPS
- mezz：JEI、MezzConfig
- Snownee：Jade、车万女仆
- TartaricAcid 与车万女仆的全体贡献者
- Apollo：Tectonic、Lithostitched、apollib
- Furti_Two：Sons of Sins
- Serene Wave Studio 与 Timeless Squad：TaCZ
- Ivan Molodetskikh：Mouse Tweaks
- 以及 `perf-mods.json` 里那 22 个优化模组和 6 个依赖库的作者、`mods-add/` 里 6 个可选模组的作者、NeoForge 团队、Minecraft 模组工具链的作者和 MC 百科的编辑们喵

玩下来觉得哪个模组特别好，别只告诉人家喵：去给它的作者留句话，或者替他修一个 issue。这个圈子一直靠这个转的。

## 许可与归属

分两部分，[LICENSE](LICENSE) 里写着呢喵。

`mods/` 里的 19 个 jar 是第三方作品，著作权和许可完全归各自的作者和团队所有。本仓库不主张其中任何权利，也不对其再许可。仓库只是把这些文件原样放在一起，图个安装和备份方便：没改过，没重新编译，没去掉任何版权声明，哈希记在 `mods/SHA256SUMS`，每个模组的许可逐条列在 [mods/NOTICE.md](mods/NOTICE.md) 喵。其中 Jade 是 CC-BY-NC-SA 4.0，TaCZ 是 GPL3 和 CC BY-NC-ND 4.0 混着，Sodium 是 Polyform Shield 1.0.0，这几条对再分发和修改都有限制，要用就照原条款来。哪位作者不希望自己的模组出现在这里，说一声，人家立刻删掉喵。

`mods-add/` 里的 6 个可选模组、4 个依赖库与 8 个材质包同样是第三方作品，许可逐条在 [mods-add/NOTICE.md](mods-add/NOTICE.md)；`assets/icons/` 里的图标来自各模组在 Modrinth 的官方项目页，版权归作者，只用来做索引，说明在 [assets/icons/NOTICE.md](assets/icons/NOTICE.md)。

本仓库自己写的部分，也就是 README、docs/、CONTRIBUTING.md、CHANGELOG.md、scripts/、mods.json、perf-mods.json、`assets/banner.svg`，以 CC0 1.0 发布，随便用、随便改、随便商用，不用署名也不用问喵。

本仓库和 Mojang、Microsoft、NeoForge 以及各模组作者都没有从属关系。

---

想看看这个世界黄昏的样子，就把那 19 个 jar 装进去开一局吧喵。觉得哪里不对，回来改就好
