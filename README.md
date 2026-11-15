# Codex Skills 备份

根据老麦不废话的[视频《5个神级Skill，装完Codex直接开挂！》](https://www.douyin.com/video/7700489887354555658)核对并安装，记录日期：2026-11-15。

5 个项目共 14 个技能模块，原始技能文件保存在 `skills/`，固定的上游提交记录在 `sources.json`，文件 SHA-256 记录在 `checksums.json`。

| 项目 | 已安装模块 | 使用示例 |
| --- | --- | --- |
| [Caveman](https://github.com/JuliusBrussee/caveman) | `caveman`、`ultracave`、`megacave` | `$caveman 请简洁回答，保留关键细节` |
| [Taste Skill](https://github.com/Leonxlnx/taste-skill) | `design-taste-frontend` | `$design-taste-frontend 帮我优化汽车网站的视觉设计` |
| [Playwright](https://github.com/openai/skills/tree/main/skills/.curated/playwright) | `playwright` | `$playwright 检查网站的交互流程` |
| [GSAP Skills](https://github.com/greensock/gsap-skills) | `gsap-core`、`gsap-timeline`、`gsap-scrolltrigger`、`gsap-plugins`、`gsap-utils`、`gsap-react`、`gsap-performance`、`gsap-frameworks` | `$gsap-scrolltrigger 给网页加滚动动画` |
| [Hypit](https://github.com/hypit-ai/hypit) | `hypit` | `$hypit 分析这个参考视频的镜头、字幕和节奏` |

Caveman 的压缩模式现已拆为三个配套技能；GSAP 官方包包含八个专项技能。Taste 安装的是上游当前版本，和视频录制时的版本可能有差异。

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

验收范围：14 个技能入口与目录名一致，附带核心脚本语法检查通过，1725 个文件的本机安装副本与备份校验和一致。没有运行网站自动化或生成视频来测试业务效果。
