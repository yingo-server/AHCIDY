# mods-ext（default 及以上统一叠加）

这一目录是给 **default / full / ultra** 三档共用的两个模组，base 档不含。

| 文件 / 模组 | 来源 | 许可 | 说明 |
|---|---|---|---|
| `MuoniumPlayer-1.21.1-neoforge-3.2.8.jar`（modId `muonium`） | 随仓库分发（不在 Modrinth），作者：云杉 等 | Apache-2.0 | 音乐播放器客户端：网易云 / QQ / 酷狗 / B 站 / 汽水 / YouTube Music / Spotify / GD 八个音源，逐字歌词、灵动岛、淡入淡出、一起听 |
| CustomSkinLoader `15.2-Universal` | Modrinth `customskinloader` | GPL-3.0-only | 万用皮肤补丁：离线 / 第三方账号也能加载并显示皮肤，支持多个皮肤站 |

- `MuoniumPlayer` 带 Windows 原生库（`muonium/native/windows-x86_64/MuoniumMedia.dll`、`muonium_d3d12.dll`、`win-x64.dll` 等）
  以及 AWT / Skija 界面，属于 **desktop-only**：`ext-mods.json` 里标了 `desktopOnly: true`，手机变体会自动剔除。
- `CustomSkinLoader` 是纯 Java，安卓也能用，手机版保留。

## 为什么不放 mods-add

mods-add 是「可选扩展」，用户自己挑；这两个是 **default 及以上默认带**的，所以单独放在 mods-ext，
由 `ext-mods.json` 维护，`scripts/build_release.py` 统一打进 mrpack。

## 校验

```bash
cd mods-ext && sha256sum -c SHA256SUMS
```
