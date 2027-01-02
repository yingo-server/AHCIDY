# resources-add（可选材质包）

**可选目录。** 这里放了 6 个 32x 方向的材质包和 2 个红石材质包，不影响整合包本体，想换画风或者想让红石看得更清楚的时候再装。

数据在 [resources-add.json](resources-add.json)，哈希在 [SHA256SUMS](SHA256SUMS)，许可与归属见 [../NOTICE.md](../NOTICE.md)。

## 32x 材质包

| 文件 | 名称 | 体积 | 特点 |
|---|---|---|---|
| `Faithful 32x - 1.21.1.zip` | Faithful 32x | 10.5 MB | 原版画风的两倍分辨率，最稳的一档。喜欢原版但嫌糊，选它。 |
| `Alacrity.zip` | Alacrity | 52.1 MB | 32x 精细重绘，纹理密度高，偏写实。放大看建筑和地形很舒服。 |
| `Prime's HD Textures (32x).zip` | Prime's HD Textures | 20.2 MB | 更细的原版重绘，带 PBR 贴图，不开光影也能用。 |
| `Patrix_1.21_32x_basic.zip` | Patrix 32x (basic) | 60.4 MB | 写实向，石头、泥土、木头的质感变化最大。basic 版不吃光影。 |
| `Vanilla+ 1.21.11.zip` | Marlowww+ | 1.8 MB | 清爽高对比的 32x，方块边缘和物品轮廓更醒目，PvP 向。 |
| `Dramatic Skys Demo 1.5.3.36.6.zip` | Dramatic Skys (Demo) | 13.3 MB | 只改天空与云层，黄昏氛围靠它，可以和上面任意一个叠加。 |

## 红石材质包

| 文件 | 名称 | 体积 | 特点 |
|---|---|---|---|
| `Redstone Tweaks 2.4.5.zip` | Redstone Tweaks | 0.9 MB | 红石粉、中继器、比较器、活塞的朝向与强弱一眼看清，红石党入门必备。 |
| `红石必备材质!原版风格!1.21.5.zip` | 红石辅助 RedstoneAuxiliary | 0.1 MB | 不改原版画风，只在元件上补方向/状态提示。跟上面那个二选一就行。 |

## 怎么装

1. 把想要的 zip 丢进 `.minecraft/resourcepacks/`（游戏里「选项 → 资源包」那个文件夹）。
2. 进游戏 → 选项 → 资源包，把想要的拖到右边启用。
3. 顺序：**红石包放最上面**（优先级最高）；`Dramatic Skys` 放在 32x 包**下面**，它只管天空，不冲突；32x 包之间互斥，一次只启用一个。

## 挑哪一套

- 想少掉帧、又比原版清楚：`Faithful 32x`。
- 想要氛围：`Dramatic Skys` + `Faithful 32x`。
- 想要质感、机器还行：`Alacrity` 或 `Prime's HD Textures`。
- 玩红石/生电：`Redstone Tweaks`。
- 显卡吃紧就别开 Patrix 和 Alacrity，这两个最重。

## 核对与许可

```bash
cd mods-add/resources-add && sha256sum -c SHA256SUMS
```

这几个包里有的标 All Rights Reserved，有的是 CC-BY-NC-SA / GPL-3.0 / LGPL-3.0 / Faithful License（逐条见 [../NOTICE.md](../NOTICE.md)）。这里只做原样收录和非商业分发，作者要求即删；拿不准就删掉本地的，按 json 里的链接去 Modrinth 下原版。
