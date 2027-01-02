# resources-add（可选材质包）

**可选目录。** 这里放 3 个 32x 材质包和 2 个红石材质包，不影响整合包本体，想换画风或者看得更清楚的时候再装。

数据在 [resources-add.json](resources-add.json)，哈希在 [SHA256SUMS](SHA256SUMS)，许可与归属见 [../NOTICE.md](../NOTICE.md)。

## 有什么

### 32x 材质包

| 文件 | 名称 | 特点 |
|---|---|---|
| `Faithful 32x - 1.21.1.zip` | Faithful 32x | 原版画风的两倍分辨率，最稳的一档。喜欢原版但嫌糊，就用它。 |
| `Prime's HD Textures (32x).zip` | Prime's HD Textures | 重绘更细的原版纹理，带 PBR 贴图，不开光影也能用。 |
| `Dramatic Skys Demo 1.5.3.36.6.zip` | Dramatic Skys | 天空与云层的高清版，黄昏氛围靠它。可以和上面两个叠加。 |

### 红石材质包

| 文件 | 名称 | 特点 |
|---|---|---|
| `Redstone Tweaks 2.4.5.zip` | Redstone Tweaks | 红石粉、中继器、比较器、活塞的朝向与强弱一眼能看清，红石党入门必备。 |
| `红石必备材质!原版风格!1.21.5.zip` | 红石辅助 RedstoneAuxiliary | 不改原版画风，只在元件上补方向/状态提示。跟 Redstone Tweaks 二选一就行。 |

## 怎么装

1. 把这几个 zip 丢进 `.minecraft/resourcepacks/`（也就是游戏选项里的「资源包」文件夹）。
2. 进游戏 → 选项 → 资源包，把想要的拖到右边启用。
3. 顺序有讲究：`Dramatic Skys` 放在 32x 包**下面**（它只管天空，不冲突）；红石包放最上面，优先级最高。

需要的显存比 16x 高一些，都启用后掉帧明显的话，先撤掉 Prime's HD Textures。

核对文件完整性：

```bash
cd mods-add/resources-add && sha256sum -c SHA256SUMS
```

## 许可提醒

这几个包里有些标的是 All Rights Reserved 或 CC-BY-NC-SA（详见 [../NOTICE.md](../NOTICE.md)）。
这里只做原样收录和非商业分发，作者要求即删；拿不准就删掉本地的，按 json 里的链接去 Modrinth 下原版。
