# Codex Skills 私有备份

[查看全部技能](CATALOG.md) · [在其他 GitHub 仓库中查找](OTHER-REPOS.md) · [查看来源与版本](sources.json)

2026-12-12 更新。这个仓库保存 **90 个不同名称的技能，共 98 份**。同名版本按来源分开。另有 5 个仓库已保存的 153 份入口文件，已按远端提交建立索引，不计入本仓库的数量。

**本仓库包含原声、克隆配音、开场视频和飞书工作链接，请保持私有。** 两组《奕起聊车》参考素材仅授权本次私有备份，原有的本地使用约定继续有效。

## 按用途查找

| 目录 | 份数 | 内容 |
| --- | ---: | --- |
| [个人 Codex 技能](skills/) | 28 | 本机个人目录的完整技能包，默认恢复这一组 |
| [创作与调研](collections/creative/) | 11 | 奕起聊车选题和文案、框框看升学选题和脚本、IP 商业调研、人群分析、编导简历、知识库及飞书同步 |
| [飞书](collections/feishu/skills/) | 28 | 云文档、多维表格、日历、会议、工作流等，附原始版本清单 |
| [喂鱼剪辑](collections/weiyu-vibevideo-skills/) | 5 | 直播切片、开头、口播精剪、人后大字、圆窗关系图，附上游脚本、模板和示例 |
| [InVideo](collections/invideo/skills/) | 11 | 本机 InVideo 插件中的视频技能 |
| [Antigravity](collections/antigravity/skills/) | 1 | 本地化项目的插件同步工具 |
| [Codex 开源工具](collections/codex-system/) | 4 | 附 Apache 2.0 许可的图片、文档、技能创建与安装工具 |
| [其他版本](variants/) | 10 | Gemini、视频制作项目、璐璐的家早期包和 pupu 应用内副本 |

个人目录从 17 个补到 28 个。新增初晓敏汽车编导、抖音开放平台、开口配音、框框看升学封面和视频、璐璐的家四项创作技能、喂鱼剪辑入口、人群分析。[奕起聊车封面](skills/yiqi-auto-cover/SKILL.md)和[视频制作](skills/yiqi-auto-video/SKILL.md)已同步本机版本。原来的 17 项及使用说明可在[上一次备份](https://github.com/cyijie788-coder/codex-skills/tree/3dc47dbfcc3f39721ad6d55becc4d5c9f67a3b21)查阅。

## 换电脑恢复

用有权限的 GitHub 账号克隆仓库，在仓库根目录运行以下命令。需要 Python 3.9 或更高版本。第一步核对完整备份，第二步预览安装，最后一步才写入个人目录。

```bash
python3 scripts/install.py --verify-only
python3 scripts/install.py --dry-run
python3 scripts/install.py
```

默认目标为 `~/.codex/skills/`。设置了 `CODEX_HOME` 时使用其下的 `skills/`。可用 `--dest` 指定其他目录。已有相同版本会跳过，遇到不同版本会在写入前停止。明确需要替换时可加 `--replace`，脚本会把原目录移到目标目录旁的 `skill-backups/`。

创作调研和飞书可按需单独恢复。其余工具包与不同版本保留各自的目录结构，默认不会安装到个人目录。

```bash
python3 scripts/install.py --group creative
python3 scripts/install.py --group feishu
```

- **喂鱼剪辑**的入口位于 [weiyu-vibevideo](skills/weiyu-vibevideo/SKILL.md)。换机时将配套目录 `collections/weiyu-vibevideo-skills/` 整体复制到 `~/.local/share/weiyu-vibevideo-skills/`，按其 [README](collections/weiyu-vibevideo-skills/README.md) 配置运行环境。
- **飞书、抖音及第三方服务**需要在新设备重新登录。工作链接沿用原账号权限。本次仅保存技能包，账号凭据、本地虚拟环境、模型、外部知识库内容和个人工程均不随包迁移。
- **软件自带功能**可按[名称与版本清单](managed-skills.json)从原应用恢复。应用托管组件、插件市场临时缓存和依赖包里的示例未作为个人技能安装。

## 校验与来源

[个人目录校验表](checksums.json)记录 1,875 个文件，[其他目录校验表](archive-checksums.json)记录 1,372 个文件，合计 3,247 个文件，采用 SHA-256。校验覆盖技能正文、配套脚本、模板和随包素材。文件一致性检查不代表每种服务均已登录或每个工作流均已运行。

第三方技能和素材沿用各自许可，详见 [licenses](licenses/)、各包内许可及[来源记录](sources.json)。喂鱼（sakuraoxo）· [weiyu-vibevideo-skills](https://github.com/sakuraoxo-clio/weiyu-vibevideo-skills) 采用 CC BY-NC-SA 4.0，字体、音效及案例另见 [NOTICE](collections/weiyu-vibevideo-skills/NOTICE.md)。
