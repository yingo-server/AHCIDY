# mods-add（可选）

**这个目录是可选的。** 里面的模组不进整合包本体，不装也能正常开局；想要更顺手的输入法、地图、造景细节，再挑着装。

里面一共 10 个 jar：6 个可选模组 + 4 个它们必需的依赖库。数据在 [mods-add.json](mods-add.json)，哈希在 [SHA256SUMS](SHA256SUMS)。

## 可选模组（6 个）

| 模组 | 装哪边 | 做什么 |
|---|---|---|
| **NeoCocoa** | 客户端 | 输入法支持。游戏里的聊天框、搜索框可以直接用系统输入法打中文/日文/韩文，不用切出去打字再粘回来。 |
| **I18nUpdateMod** | 客户端 | 自动下载并加载 CFPA 的简体中文语言包，模组界面里那些硬邦邦的英文跟着变中文。 |
| **JourneyMap** | 客户端 | 旅行地图。走过的地方自动画出来，带路径点、死亡点、高程，还能开浏览器看网页地图。 |
| **More Mouse Tweaks** | 客户端 | 鼠标手势强化。补上 MouseTweaks（本体里已有）没做的几项：滚轮整组搬运、Shift 拖拽等，功能来自 MouseWheelie。 |
| **Double Doors** | 双端 | 双开门。同款的两扇门、活板门、栅栏门一次全开全关，省得来回点两下。 |
| **Connected Glass** | 双端 | 连纹玻璃。新增一批会互相拼缝的玻璃方块，摆成一面墙的时候纹路是连着的。 |

## 手机端注意（ZalithLauncher / Pojav 一类）

**NeoCocoa 在 Android 上会崩，别装。** 它要加载原生库 `x11cocoainput`，Android 没有这个库，加载时
`UnsatisfiedLinkError: Unable to load library 'x11cocoainput'`，然后 NeoForge 直接判成
「Failed to wait for future Common setup, 1 errors found」整局进不去。手机上输入法交给启动器的虚拟键盘就行，
这一项留到电脑版再用。

其余几个（I18nUpdateMod、JourneyMap、More Mouse Tweaks、Double Doors、Connected Glass 与四个依赖库）
在 Android 上没见到相关报错；JourneyMap 只是走网上地图接口，离线下不依赖它。

## 依赖库（4 个，必需）

| 库 | 谁需要 |
|---|---|
| **Collective** | Double Doors 需要（要求 9.9 以上，这里带 1.21.1-9.13） |
| **Fusion (Connected Textures)** | Connected Glass 需要（要求 1.2.9 以上，这里带 1.3.20） |
| **SuperMartijn642's Core Lib** | Connected Glass 需要（要求 1.1.17 以上、1.2.0 以下，这里带 1.1.30） |
| **Cloth Config API** | More Mouse Tweaks 需要（这里带 15.0.166+neoforge） |

上一版漏了这几个，进游戏会红字报错：`connectedglass requires fusion`、`connectedglass requires supermartijn642corelib`、`doubledoors requires collective`。现在补齐了喵。

> 小提醒：`perf-mods.json` 里也带了一个 Cloth Config（More Culling 要用）。同时装性能补全和这里的 Cloth Config，会变成两个同 modId 的 jar，删掉一份就行。

## 怎么装

```bash
# 单机：把 jar 全部丢进客户端的 mods/
cp mods-add/*.jar <你的整合包>/mods/

# 开服：Double Doors、Connected Glass 和它们的依赖库服务端也要放
cp mods-add/doubledoors-*.jar mods-add/connectedglass-*.jar mods-add/collective-*.jar \
   mods-add/fusion-*.jar mods-add/supermartijn642corelib-*.jar <服务器>/mods/
```

四个客户端模组（NeoCocoa、I18nUpdateMod、JourneyMap、More Mouse Tweaks）在专用服务端上不需要，也不建议放。

校验一下文件没坏：

```bash
cd mods-add && sha256sum -c SHA256SUMS
```

## 许可与归属

这里的 jar 都是第三方作品，原样收录、未作修改，著作权归各自作者所有，本仓库不主张权利，详细许可见 [NOTICE.md](NOTICE.md)。其中 JourneyMap、Double Doors、Connected Glass、Collective、Fusion、SuperMartijn642's Core Lib 在 Modrinth 上标的是 All Rights Reserved；NeoCocoa 是 MMPL-1.0.1，I18nUpdateMod 是 AGPL-3.0，More Mouse Tweaks 是 Apache-2.0，Cloth Config 是 LGPL-3.0。哪位作者不希望自己的作品出现在这里，说一声就删。

## 同目录下的材质包

[resources-add/](resources-add/README.md) 里放了 6 个 32x 方向材质包和 2 个红石材质包，同样可选。
