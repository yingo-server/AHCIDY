# jre/ — Windows 用的 Java 运行时安装包（Adoptium Temurin JRE，.msi）

由 `.github/workflows/jre.yml` 在 CI 里从 [Adoptium API](https://api.adoptium.net) 拉取，
覆盖 Java 8 / 17 / 21 / 25 在 Windows 上 Adoptium 提供的架构（x64 / x86 / arm64；25 只有 x64）。
Minecraft 1.21.1 需要 **Java 21**，所以一般装 `OpenJDK21U-jre_x64_windows_*.msi` 或 arm64 版。

## 文件

| 文件 | Java | 架构 | 大小 |
|---|---|---|---|
| `OpenJDK25U-jre_x64_windows_hotspot_25.0.5.1_2.msi` | 25 | x64 | 40.8 MB |
| `OpenJDK21U-jre_x64_windows_hotspot_21.0.13.1_2.msi` | 21 | x64 | 33.4 MB |
| `OpenJDK21U-jre_aarch64_windows_hotspot_21.0.12.1_1.msi` | 21 | aarch64 | 26.5 MB |
| `OpenJDK17U-jre_x64_windows_hotspot_17.0.21.1_2.msi` | 17 | x64 | 30.2 MB |
| `OpenJDK17U-jre_x86-32_windows_hotspot_17.0.17_10.msi` | 17 | x86 | 27.7 MB |
| `OpenJDK8U-jre_x64_windows_hotspot_8u514b01.msi` | 8 | x64 | 30.6 MB |
| `OpenJDK8U-jre_x86-32_windows_hotspot_8u472b08.msi` | 8 | x86 | 29.0 MB |

## 说明

- 这是 **JRE**（运行时）不是 JDK，够跑游戏与启动器。
- 双击 `.msi` 安装即可；安装后 `java -version` 确认。
- 许可：Adoptium Temurin 以 GPL-2.0 with Classpath Exception + OpenJDK 汇编豁免发布，
  详见 <https://adoptium.net/docs/faq/>；容器里的未修改二进制安装包仅作分发。
- 校验：`sha256sum -c SHA256SUMS`（Windows: `certutil -hashfile <file> SHA256`）。

## 更新

Actions → `jre` → Run workflow（或每月 1 号自动跑一次），脚本会重新拉 latest，变了才提交喵。
