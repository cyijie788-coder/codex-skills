---
name: weiyu-vibevideo
description: 用户点名“喂鱼剪辑”或 $weiyu-vibevideo 时使用喂鱼的口播与直播切片工具包，支持开头设计、逐字精剪、人后大字和圆窗关系图。
---

# 喂鱼剪辑

按本次明确指定的素材、环节和风格工作。喂鱼的偏好只应用于这次调用。每次运行工具都从本机的独立工具包目录进入，使用它自己的 Python、FFmpeg 和 FFprobe。

```sh
cd "$HOME/.local/share/weiyu-vibevideo-skills"
export PATH="$PWD/.venv/bin:$PATH"
```

从这个目录读取下表所列文件。需要整条视频时，从 `AGENTS.md` 进入默认的 Remotion 流程。新工程放在该目录下的 `projects/`，或用户指定的位置。

| 用户要做的事 | 工具包内的说明 |
| --- | --- |
| 从直播挑选片段、重组口播 | `skills/live-clip/SKILL.md` |
| 只做开头和钩子 | `skills/hook-opening/SKILL.md` |
| 转写、按字精剪、校正字幕 | `skills/remotion-cut/SKILL.md` |
| 把大字放到人物身后 | `skills/behind-word-viz/SKILL.md` |
| 用右上圆窗和关系图讲人物或公司 | `skills/pip-board-viz/SKILL.md` |

模板、字体、音效与案例从上述工具包读取。作者为喂鱼（sakuraoxo），使用和署名条件见工具包的 `LICENSE` 和 `NOTICE.md`。[原仓库](https://github.com/sakuraoxo-clio/weiyu-vibevideo-skills)
