# mods-ext（default 及以上统一叠加）

这一目录不再自带 jar（旧的 MuoniumPlayer 已移除：首启要装 Skija 原生库并弹「待重启」全屏模态，会挡住主菜单，
Linux 还报 Skija natives unavailable）。现在 ext 的三个模组都来自 Modrinth，由 `ext-mods.json` 描述、构建时按接口解析。

| 模组 | 版本 | 来源 | 许可 | 说明 |
|---|---|---|---|---|
| Music HUD | 1.4.0-beta-1-hotfix+1.21.1 | `music-hud` | AGPL-3.0-only | 网易云音乐播放器：**二维码 / 短信验证码登录账号**，读收藏歌单/专辑/歌手、同步播放记录、管理云盘；优雅 GUI + 可配置 HUD + 动态流体背景；苹果音乐风交错滚动逐字歌词；支持 Windows SMTC / Linux MPRIS / macOS NowPlaying；服务端不保留用户数据 |
| Modern UI | 3.13.0.1 | `modern-ui` | LGPL-3.0-or-later | Music HUD 的 UI 前置（Blaze3D/OpenGL 3.3+，无原生库；官方支持 Windows 8.1+ / Linux X11+Wayland / macOS，x64 与 arm64） |
| CustomSkinLoader | 15.2-Universal | `customskinloader` | GPL-3.0-only | 万用皮肤补丁：离线 / 第三方账号也能显示皮肤 |

- 三个都是 `client-only`，服务端不需要装。
- `Music HUD` 在 Modrinth 上标 modern-ui 为必需前置（toml 里写的是 optional，但官方页面按必需列出）。
- 手机版也带上这三个（按用户要求）；Modern UI 官方系统列表没有 Android，手机上若渲染异常，优先删 Modern UI + Music HUD。
- 旧的 `MuoniumPlayer-*.jar` 从仓库移除了，玩家迁移时把旧的 `mods/MuoniumPlayer-*.jar` 删掉即可，`.local/share/MuoniumPlayer`、`config/muonium*` 可清。
