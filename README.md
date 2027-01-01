# AHCIDY

**A Human Civilization in Its Declining Years**，中文名**阿西代计划**。

一个 Minecraft 1.21.1 / NeoForge 整合包，也是一个公开写着的世界观项目。想法很简单：文明不是被一场灾难抹掉的，它是自己慢慢老掉的——城市还在，机器还转，只是没人再动工修一座新的。我们在这样的世界里开局，然后把它住成值得纪念的样子。

![Minecraft 1.21.1](https://img.shields.io/badge/Minecraft-1.21.1-62B47A?style=flat-square)
![NeoForge](https://img.shields.io/badge/NeoForge-21.1-F16436?style=flat-square)
![Java 21](https://img.shields.io/badge/Java-21-007396?style=flat-square)
![Mods](https://img.shields.io/badge/Mods-19-4B8BBE?style=flat-square)

## 目录

- [这是什么](#这是什么)
- [世界观](#世界观)
- [整合包里有什么](#整合包里有什么)
- [怎么装](#怎么装)
- [性能](#性能)
- [路线图](#路线图)
- [参与进来](#参与进来)
- [致谢](#致谢)
- [许可与归属](#许可与归属)

## 这是什么

三件事，随便你冲着哪件来。

整合包。19 个模组，Minecraft 1.21.1，NeoForge，Java 21。依赖都在包里装齐了，解压到 `mods/` 就能开一局，不用先去别处找八个前置。

世界观。题材是文明的暮年，不是末日。没有陨石，没有丧尸围城，只有一代人慢慢意识到自己成了最后一代，而这一代还在拧螺丝、修反应堆、给女仆上发条。地形是上一纪的遗产，枪是上一代军械库留下的东西，七宗罪是废墟里没散干净的执念。

一个谁都能加一脚的仓库。写一段地名、截一张地形图、报一个崩溃、改一行文档，都算。现在项目还很早期，整合包刚成形，地图没定稿，世界观文档还在长，这时候提的东西基本都能落进主干。

## 世界观

完整设定在 [docs/WORLD.md](docs/WORLD.md)，这里只讲它怎么落到玩法上。

- **地形**：Tectonic 抬出来的高脊、断崖、内海，被解释成上一纪反复改造大陆的痕迹。山是年轮，峡谷是伤痕。
- **威胁**：Sons of Sins 的七只罪兽。它们不是外来的入侵者，是没散掉的东西。
- **武力**：TaCZ 的枪。文明晚期没什么新发明，能用的都是库存和仿制品。
- **陪伴**：车万女仆。她们比人类更记得文明原来的样子。
- **记忆**：AE2 的 ME 网络，一直记着谁搬走了什么、还剩多少、还能撑多久。
- **再生产**：Mekanism 与它的发电机，用旧矿脉、旧管线、旧反应堆勉强维持。

这套对应关系不是硬凑的说明书，写作时可以改。想加一条新的，开 issue 或者直接改 [docs/WORLD.md](docs/WORLD.md)。

## 整合包里有什么

19 个 jar，逐条数据（作者、大小、来源链接、许可）在 [mods.json](mods.json) 与 [mods/NOTICE.md](mods/NOTICE.md) 里。

| 模组 | modId | 版本 | 在包里做什么 |
|---|---|---|---|
| Sodium | `sodium` | 0.8.15+mc1.21.1 | 重写渲染管线，帧数大头 |
| Lithium | `lithium` | 0.15.4+mc1.21.1 | 游戏逻辑、AI、物理的通用优化 |
| FerriteCore | `ferritecore` | 7.0.3 | 压内存，方块状态与模型 |
| ImmediatelyFast | `immediatelyfast` | 1.6.16+1.21.1 | 即时模式渲染批处理 |
| Dynamic FPS | `dynamic_fps` | 3.11.4 | 挂到后台就降帧省电 |
| Jade | `jade` | 15.10.6 | 看向方块显示信息 |
| Mouse Tweaks | `mousetweaks` | 2.26.1 | 背包鼠标手势 |
| Just Enough Items | `jei` | 19.76.1.484 | 配方查询 |
| MezzConfig | `mezz_config` | 0.7.6 | JEI 的配置库，属于前置 |
| Applied Energistics 2 | `ae2` | 19.2.20 | 数字仓储与自动化 |
| Applied Mekanistics | `appmek` | 1.6.3 | AE2 与 Mekanism 之间的桥 |
| GuideME | `guideme` | 21.1.22 | AE2 的游戏内向导书 |
| Mekanism | `mekanism` | 10.7.20 | 机械、化工、能源 |
| Mekanism: Generators | `mekanismgenerators` | 10.7.20 | 发电模块 |
| Tectonic | `tectonic` | 3.0.28 | 地形塑造，山脉与裂谷 |
| Lithostitched | `lithostitched` | 1.8.1 | 世界生成配置库 |
| Touhou Little Maid | `touhou_little_maid` | 1.5.4-neoforge+mc1.21.1 | 女仆与基地生活 |
| Timeless & Classics Guns: Zero | `tacz` | 1.2.0-hotfix2 | 枪械与射击系统 |
| Sons of Sins | `sons_of_sins` | 2.2.1. | 七宗罪生物，废土里的七只罪兽 |

两点要提前知道。第一，`lithostitched` 内嵌 apollib 1.2.0，`tectonic` 内嵌 apollib 1.1.6，同 modId 两个版本，冲突时统一到 1.2.0。第二，`jei` 依赖 `mezz_config`，`ae2` 依赖 `guideme`，`appmek` 依赖 `ae2` 和 `mekanism`，这些都已经在包里。详细的层次划分在 [docs/MODPACK.md](docs/MODPACK.md)。

## 怎么装

1. 装 Java 21。
2. 装 NeoForge 1.21.1（21.1.x）客户端。
3. 把这个仓库 `mods/` 里的 19 个 jar 放进你的 `.minecraft/mods/`。别用 `mods.7z` 里的旧版本，仓库这份是最新的。
4. 启动。看到主菜单就说明依赖没问题，有崩溃把 `logs/latest.log` 贴到 issue。

`mods/SHA256SUMS` 存着每个 jar 的哈希，想确认文件完整可以跑一遍：

```bash
cd mods && sha256sum -c SHA256SUMS
```

## 性能

现在包里的优化只做了四件：Sodium 管渲染，Lithium 管逻辑，FerriteCore 管内存，ImmediatelyFast 管即时渲染，再加 Dynamic FPS 管后台。还有不少能做的，规划是这些（全部确认有 1.21.1 + NeoForge 版本）：ModernFix、EntityCulling、BadOptimizations、Sodium Extra、Reese's Sodium Options、More Culling、Noisiumed、C2ME (NeoForge)、Structure Layout Optimizer、Particle Core、Chunky、Spark、Neruina。

这 13 个的版本清单在 [perf-mods.json](perf-mods.json)，仓库不带这些 jar，CI 会用 `scripts/fetch_perf_mods.py` 去 Modrinth 官方接口下载并校验哈希，然后起一台装好的服务端跑一遍（见下面 CI 那段）。具体怎么调，看 [docs/MODPACK.md](docs/MODPACK.md) 里那份分层说明；实测数据欢迎直接往 issue 里贴，帧数和 TPS 各是多少、开没开光影、显卡型号，写这些就够用。哪一条在你机器上是负优化，也是有效结论，我们会记进去。

## 路线图

分三个阶段，取名余温、残响、长夜，细项在 [docs/ROADMAP.md](docs/ROADMAP.md)。现在是余温阶段：整合包基线有了，清单落库了，文档和 CI 搭好了；还差 apollib 版本统一、性能补全、第一个可玩的存档。

第二阶段要把科技线做成有主线的任务书，让 AE2 的仓储、Mekanism 的能源接得起来；第三阶段才谈多人服、性能压测留档和正式发布。想跳过阶段直接做后面的事也没关系，只是别指望我们帮你想清楚。

## 参与进来

仓库从头到尾都是开着的。没有内部名单，也不需要先证明自己够格。不会写 Java 也能干活。

现在能做的活儿，挑一件就行：

- 测模组。装上跑两个小时，把崩溃、卡顿、贴图错位报上来。有用的报告就三样：`logs/latest.log`、`crash-reports/` 里对应的文件、当时你在干什么。
- 调性能。照上面那份清单一条一条装、一条一条测，告诉我们变化。
- 写世界观。往 [docs/WORLD.md](docs/WORLD.md) 里加地名、势力、历法、七宗罪的来历，两三百字，说清它在世界里的位置就行。
- 做汉化。任务文本、向导书、界面词汇，专有名词统一，拿不准的先开 issue 商量。
- 截图。Tectonic 的种子千奇百怪，挑出好看的山脊、断崖、内海，附种子和坐标。
- 写脚本。`scripts/` 现在只有 `verify.py`，还能加种子巡检、清单比对、更新日志生成。
- 修文档。错字、过时版本号、失效链接，直接改。

提交方式、分支命名、PR 里要写什么，都在 [CONTRIBUTING.md](CONTRIBUTING.md)。改完文档跑一下 `python3 scripts/verify.py`，CI 检查的也是这一条，本地过了基本就过了。

CI 跑这些事：文档校验、Markdown 排版（不许 Tab、不许行尾空格、代码块要配对、不许 emoji）、`mods/` 里 19 个 jar 的哈希核对、`perf-mods.json` 的下载与哈希校验（13 个优化模组，从 Modrinth 官方接口取），以及**两轮真实服务端冒烟测试**：

- `base`：GitHub Actions 起一台 NeoForge 1.21.1 服务器，装上 14 个服务端可用的模组（Sodium、ImmediatelyFast、Dynamic FPS、Mouse Tweaks 是纯客户端，装服务端会在 prelaunch 崩）。
- `perf`：同一台服务器，再叠上 8 个服务端可用的优化模组（ModernFix、BadOptimizations、Noisiumed、C2ME、Structure Layout Optimizer、Chunky、Spark、Neruina）。

两轮都是加载完成后，用 `scripts/mc_probe.py` 按 Minecraft 协议发一次状态查询和一次离线登录，确认服务器真的肯把连接放进来。日志和崩溃报告作为 artifact 保留 14 天。

规矩只有几条：模组版本以 [mods.json](mods.json) 为准，升级版本单独开 PR；不加第二个通用优化模组（OptiFine 那类）；不提交存档、日志和密钥。

## 致谢

这套包里的每一行代码都不是我们写的，是下面这些人很多年的成果。请把 star 和下载量给原作者，我们只是把他们摆在了一起。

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
- Serene Wave Studio / Timeless Squad：TaCZ
- Ivan Molodetskikh：Mouse Tweaks
- 以及 NeoForge 团队、Minecraft 模组工具链的作者、MC 百科的编辑们

如果你玩下来觉得某个模组特别好，别只告诉我们：去给它的作者留一句话，或者替他修一个 issue。这个圈子一直靠这个运转。

## 许可与归属

分两部分，[LICENSE](LICENSE) 里写清楚了。

`mods/` 里的 19 个 jar 是第三方作品，著作权与许可完全归各自的作者和团队所有。本仓库不主张其中任何权利，也不对其再许可。仓库只是把这些文件原样放在一起，方便安装和备份：没有修改，没有重新编译，没有去掉任何版权声明，哈希记在 `mods/SHA256SUMS`，每个模组的许可逐条列在 [mods/NOTICE.md](mods/NOTICE.md)。其中 Jade 是 CC-BY-NC-SA 4.0，TaCZ 是 GPL3 与 CC BY-NC-ND 4.0 混合，Sodium 是 Polyform Shield 1.0.0，这几条对再分发和修改都有额外限制，要用请照原条款。哪位作者不希望自己的模组出现在这里，说一声，我们立刻删掉。

本仓库自己写的部分——README、docs/、CONTRIBUTING.md、CHANGELOG.md、scripts/——以 CC0 1.0 发布，随便用、随便改、随便商用，不用署名，也不用问。世界观文本更欢迎拿去续写、做成地图或者写成故事。

本仓库与 Mojang、Microsoft、NeoForge 以及各模组作者都没有从属关系。

---

想看看这个世界黄昏的样子，就把那 19 个 jar 装进去开一局。觉得哪里不对，回来改。
