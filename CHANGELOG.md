# 变更日志

本项目遵循「按阶段记大事」的写法，不追求语义化版本号的仪式感。

## [0.1.0] - 2027-01-01

### 新增

- 建立仓库与文档骨架：README、CONTRIBUTING、docs 三件套（WORLD / MODPACK / ROADMAP）
- 落库整合包清单 `mods.json`（19 条，Minecraft 1.21.1 / NeoForge / Java 21，含各 mod 的许可字段）
- 19 个 mod jar 入库 `mods/`，附 `SHA256SUMS` 与 `NOTICE.md`（许可与归属逐条列出）
- 许可改为两部分：mod 著作权归原作者，本仓库自撰文档与脚本 CC0 1.0
- CI：`docs-ci` 工作流，校验文档结构与清单结构（verify + markdown-lint）

### 已知事项

- Lithostitched 内嵌 apollib 1.2.0 与 Tectonic 内嵌 apollib 1.1.6 需要统一
- 性能优化模组待补全（ModernFix / EntityCulling / BadOptimizations 等）
- Jade 可升级到 15.11.0
