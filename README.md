# Codex Skills 备份

根据老麦不废话的[视频《5个神级Skill，装完Codex直接开挂！》](https://www.douyin.com/video/7700489887354555658)核对并安装，记录日期：2026-11-15。

原有 5 个项目共 14 个技能模块；2026-11-17 新增自用封面技能 `yiqi-auto-cover`，2026-11-26 新增汽车口播视频技能 `yiqi-auto-video`，2026-12-11 新增「视频提示词撰写」，共 17 个模块。技能文件保存在 `skills/`，来源记录在 `sources.json`，文件 SHA-256 记录在 `checksums.json`。

| 项目 | 已安装模块 | 使用示例 |
| --- | --- | --- |
| [Caveman](https://github.com/JuliusBrussee/caveman) | `caveman`、`ultracave`、`megacave` | `$caveman 请简洁回答，保留关键细节` |
| [Taste Skill](https://github.com/Leonxlnx/taste-skill) | `design-taste-frontend` | `$design-taste-frontend 帮我优化汽车网站的视觉设计` |
| [Playwright](https://github.com/openai/skills/tree/main/skills/.curated/playwright) | `playwright` | `$playwright 检查网站的交互流程` |
| [GSAP Skills](https://github.com/greensock/gsap-skills) | `gsap-core`、`gsap-timeline`、`gsap-scrolltrigger`、`gsap-plugins`、`gsap-utils`、`gsap-react`、`gsap-performance`、`gsap-frameworks` | `$gsap-scrolltrigger 给网页加滚动动画` |
| [Hypit](https://github.com/hypit-ai/hypit) | `hypit` | `$hypit 分析这个参考视频的镜头、字幕和节奏` |

Caveman 的压缩模式现已拆为三个配套技能；GSAP 官方包包含八个专项技能。Taste 安装的是上游当前版本，和视频录制时的版本可能有差异。

## 奕起聊车封面（2026-11-17 新增）

[yiqi-auto-cover](skills/yiqi-auto-cover/SKILL.md) 保存用户确定的封面样式：上方白色标题、下方红色粗斜体车型名、完整汽车居中、车头默认朝右、混凝土室内与斜射暖光。附 4:3 和 3:4 粉色阿波罗参考模板，后续替换车型与文案时沿用版式。

使用示例：`$yiqi-auto-cover 用这台车做 4:3 和 3:4 封面，上面写“太阳之神”，下面写“阿波罗IE”。`

此技能已安装到本机 `~/.codex/skills/yiqi-auto-cover/`，也可随下方恢复脚本安装。模板实际尺寸是 1448×1086 和 1086×1448，未标为原生 4K；来源说明随技能保存。新技能的结构验证、模板比例与副本哈希已检查，未把生成过程的检查等同于用户审美验收。

## 奕起聊车视频制作（2026-11-26 新增）

[yiqi-auto-video](skills/yiqi-auto-video/SKILL.md) 保存「奕起聊车」汽车口播视频全流程规范、返修方法、`audit_short_shots.py` 短镜头审计脚本及长期偏好：

- 原生 4K（3840 × 2160）60 fps 横屏制作与导出，优先启动 Remotion Studio 实时预览。
- 全程使用真实动态视频素材（含前 10 秒开场），不用静态照片拼接替代视频。
- 开场使用动效大字幕，正文普通字幕默认中英双语并输出中英双语 `.srt`。
- 严禁使用合成器生成音效或 BGM；片头起始默认加入 Freesound CC0 清脆“叮”真实音效。
- 成品交付至桌面 `奕起聊车作品/` 对应目录，更新同车型新版并核验后可清理该车型旧版，只保留最新版。

## 视频提示词撰写（2026-12-11 新增）

[视频提示词撰写](skills/视频提示词撰写/SKILL.md) 将剧本或分镜写成连续的视频提示词，并为每段列出所需素材。

调用示例：`$视频提示词撰写 把这份分镜写成视频提示词，并列出每段需要的素材。`

## 本机使用

本次已安装到 `~/.codex/skills/`。在下一轮对话中可以调用这些技能。

安装技能文件不等于已经配置全部执行环境：

- Taste：本机已检查到 Node.js 24 和 Google Chrome。其浏览器脚本的实际执行仍以当前 Codex 可用工具与规则为准。
- Playwright：附带官方命令包装脚本，依赖 Node/npm/npx；需要时会获取 Playwright CLI。当前 Codex 的浏览器操作优先使用可用的浏览器工具。
- Hypit：技能与参考文档已安装。真正生成或渲染视频时，再按任务准备 `@hypit/hypit`、媒体工具及所选模型服务；本次未连接模型账户或购买额度。
- GSAP：技能提供开发指导；实际网页项目需要时在该项目内安装 `gsap` 依赖。

## 换电脑恢复

克隆此私有仓库，然后在仓库目录运行：

```bash
python3 scripts/install.py --dry-run
python3 scripts/install.py
```

默认安装到 `~/.codex/skills/`，或环境变量 `CODEX_HOME` 下的 `skills/`。脚本先核对完整校验和；相同版本跳过；不同版本默认拒绝覆盖。需要替换时用 `--replace`，原目录会备份到同级目录之外的 `skill-backups/`。

```bash
python3 scripts/install.py --replace
```

## 来源与维护

`sources.json` 保存精确上游提交。更新时先核对上游变更，再更新对应技能、来源提交和校验和。这里保存的是可恢复快照，没有设置定时自动更新。

第三方技能及资源保留各自许可。项目级许可证保存在 `licenses/`，Playwright 的许可证位于 `skills/playwright/LICENSE.txt`；素材的来源与许可标注也保留在原始资源目录中。本仓库不重新授权这些第三方内容。

初始快照验收（2026-11-15）：14 个技能入口与目录名一致，附带核心脚本语法检查通过，1725 个文件的本机安装副本与备份校验和一致。没有运行网站自动化或生成视频来测试业务效果。
