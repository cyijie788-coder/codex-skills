# 斯巴鲁 BRZ 原生 4K60 制作流程、开场动画与转场规范

依据已完成并验收通过的「斯巴鲁 BRZ v2」原生 4K60 工程提炼，并整合「奔驰 AMG ONE v1」的无闪屏长镜头与外部 3D 成片接入变体，作为后续「按斯巴鲁流程做视频」及默认 4K60 新片的标准化制作与动效参考。具体文案、配色、车型版本、配乐和 3D/长镜头偏好仍以当次用户指令为准。

---

## 一、画布、安全区与纯净实拍基准

- **输出规格**：横屏原生 4K `3840 × 2160`（16:9）、恒定 `60 fps`（`r_frame_rate=60/1` / `avg_frame_rate=60/1`）。
- **逻辑坐标系**：所有 UI、角标、字幕与 3D SVG 标注在 `1920 × 1080` 逻辑容器内排版，外层统一按 `scaleFactor = D.width / 1920`（4K 时为 `2.0`）`transformOrigin: '0 0'` 缩放。
- **16:9 安全区**：`safe: { left: 192, top: 108, right: 192, bottom: 108 }`；主字幕宽度约束在 `left: 216, width: 1488` 内。
- **纯净实拍原则**：实拍画面**严禁叠加 2D 黑底 HUD 信息条、对比横条、悬浮卖点/短板卡片或标签胶囊**；实拍仅保留透明底字幕、低调暗角渐变、左上角角标与右上角章节进度。
- **弱品牌角标**：固定画布左上角 `left: 24, top: 24`，`fontSize: 30`，`color: 'rgba(248, 246, 240, 0.54)'`，文案必须为「`奕起聊车`」。
- **章节进度条（`ChapterProgressHud`）**：固定右上角 `right: 216, top: 38`；前 `20` 帧与末尾 `18` 帧淡出隐藏，显示 `22px` 章节标签 + `200 × 4px` 品牌渐变进度条（不透明底框）。

---

## 二、开场动画与字幕动效规范

### 1. 片头揭幕组合（0 – ~12.5s / Block 1）

1. **首镜揭幕转场（`iris-open`）**：前 `22` 帧从画面中心圆形展开 `circle(easeOut(t) * 85% at 50% 50%)`，配合镜头轻微回拉 `scale 1.14 → 1.0`、同心扩散光环（直径 `18% → 158%`、`6px` 描边淡出）与青蓝径向 `screen` 叠光（`sin(t * π) * 0.42`）。
2. **开场提示音**：在 `0.05s` 插入真实 Freesound CC0 清脆“叮”音效（`su7/fs_611113_bell-ding-1-wav.mp3`，`peak ≈ 0.16–0.17`）。
3. **节拍斜向光束（`sweepOp`）**：在开场第 `10` 帧及各章节切入帧（`at('2-0')`、3D 切入点、`at('6-0')`、`at('7-0')`）触发持续 `26` 帧的斜切光扫（`width: 22%`、`skewX(-18deg)`、`left: -25% → 115%`、`mixBlendMode: 'screen'`、`opacity = sin(p * π) * 0.40`）。
   - 若用户要求「**不要闪屏**」，关闭片头扩散光环/青蓝叠光与全片节拍扫光，首镜改用纯净 `iris-clean`（仅圆形展开 + `scale 1.06 → 1.0`）。

### 2. 开场大字动效字幕（`OpeningCaption`，Block 1，仅中文）

- **位置与字号**：位于画面中上部 `left: 216, top: 132, width: 1488, textAlign: 'center'`，使用 `SourceHanSansCN-Heavy`，描边 `WebkitTextStroke: '2.4px #070a10'` + `paintOrder: 'stroke fill'`。按字数自适应字号：`<=4 字 132px`、`<=8 字 102px`、`>8 字 86px`。
- **整句弹簧动力学**：`spring({ frame: a, fps: 60, config: { damping: 14, stiffness: 230, mass: 0.7 } })`，`translateY: 36 → 0px`、`scale: 0.88 → 1`；离场最后 `6` 帧上浮 `18px` 淡出。
- **逐字入场**：每个字按对齐帧 `g.at` 触发，`alpha = clamp((f - g.at + 4) / 6)`，`translateY: 14 → 0px`，重点词字 `scale(1.05)` + 对应语义色发光投影。
- **可选重音微故障（RGB Offset）**：标准动效版中，仅对 Block 1 重点反转/落点句（如第 `0 / 3 / 7` 句）前 `14` 帧加 `mixBlendMode: 'screen'` 品牌双色偏移残影（`dx = [22, -16, 14, -10, 7, -4, 2, 0]` 每 2 帧衰减归零）；无闪屏版本禁用该故障叠层。

### 3. 正文双语逐字字幕（`BodyCaption`，Blocks 2–7）

- **布局**：固定安全区底部 `left: 216, bottom: 112, width: 1488`，透明底（实拍镜头仅配柔和全屏底部暗角渐变保障可读性，绝不加黑底胶囊框）。
- **中文行**：`SourceHanSansCN-Heavy` `50px`、`lineHeight: 1.24`、`letterSpacing: 1.8`、`whiteSpace: 'nowrap'`、`WebkitTextStroke: '1.9px #070a10'`。逐字按 `g.at` 浮现（`rise: 10 → 0px` + `pop: 0.92 → 1.07 → 1.0`），重点字放大 `1.04×`。
- **英文行**：中文行出现后延迟 `2` 帧、用 `8` 帧淡入上浮（`6 → 0px`），`Helvetica Neue, Arial, sans-serif` `fontWeight: 600`、`25px`、`rgba(232, 240, 250, 0.92)`、`0.7px` 描边、单行精炼意译不换行。
- **语义分色词表**：每片按车型定制 3 组互斥主题词表（如主品牌/核心机械色、关键参数/金句金、对比/技术细节青或红），由 `getCharColor` 在字级匹配着色，保持视觉焦点与口播同步。

---

## 三、转场系统与镜头节奏（`ShotLayer`）

- **基础推镜与转场余量**：每段实拍默认从 `scale(1.0)` 缓推至 `1.045–1.06`；非尾镜末尾统一预留 `EXTRA = 16` 帧（`0.27s`）叠加余量，下一镜在前 `18` 帧（`iris-open` 为 `22` 帧）盖入，避免露出硬切或前一镜结尾跳帧。
- **片尾收尾**：最后一个镜头不设 `EXTRA`，全片最后 `28` 帧叠黑淡出，配合末尾 `~2s` 实车声浪/音乐余韵自然收束。

### 模式 A：标准斯巴鲁 BRZ 动感 8 转场体系

适用于需要强节奏感与机械冲击力的跑车/性能车成片（若用户未禁用闪屏）：

| 转场 ID | 时长 | 核心变换 / 遮罩 | 附加光效 | 适用位置 |
| --- | --- | --- | --- | --- |
| `iris-open` | 22f | `circle(easeOut(t)*85% at 50% 50%)` + `scale 1.14→1` | 青蓝径向叠光 + 扩散圆环 | 首镜片头揭幕 |
| `whip-3d` | 18f | `perspective(1400px) translateX(340→0px) rotateY(-14→0deg)` + `blur(12→0px)` | 无强闪 | 动态跟拍/驾驶舱切换 |
| `zoom-punch` | 18f | `scale(1.24→1)` + `blur(8→0px)` | 金白斜向高光 + 扩散圆环 | 重音落点（如「是机械」） |
| `blue-slash` | 18f | `polygon(0 0, p% 0, p-32% 100%, 0 100%)`（`p = easeOut(t)*140`）+ `scale 1.06→1` | `24px` 倾斜渐变光刃 | 街景/夜景动态斜切 |
| `prism-sweep` | 18f | `perspective(1400px) rotateX(8→0deg)` | 青蓝棱镜柔光 | 过渡段落 Hero 镜头 |
| `flash-gold` | 18f | `scale(1.07→1)` + `opacity` 淡入 | 金白斜扫高光（`0.65`） | 赛道出弯/高潮起势 |
| `diag-wipe` | 18f | `polygon(0 0, p% 0, p-24% 100%, 0 100%)`（`p = easeOut(t)*130`） | `14px` 倾斜光刃 | 侧面特写/客观段落切入 |
| `cross-glow` | 18f | `opacity = easeOut(t)` | 柔和中心径向微光（`0.35`） | 3D 暗幕背景、平滑衔接 |

### 模式 B：克制无闪屏长镜头变体（按指令触发）

当用户明确提出「**不要快切、单镜至少 3–5 秒、不要闪屏**」（如奔驰 AMG ONE 案例）时，强制降噪切换为此模式：
- 仅使用 4 种零闪屏转场：`iris-clean`（20f，纯圆展 + `1.06→1` 无光环/无闪白）、`smooth-fade`（18f 纯淡入）、`gentle-slide`（18f `90→0px` 轻平推）、`soft-wipe`（18f 无光刃斜擦）。
- 所有实拍单镜净时长 `>= 3.45s`（目标 `3.8–6.5s`），且开篇连续镜头使用 `scdet` 零内切校验与同车型干净行驶画面。

---

## 四、3D 工程演示与外部 3D 接入规范

1. **自制 Three.js 写实 3D（斯巴鲁 BRZ 标准）**：
   - 使用 `src/brz-3d-textures.ts` 管线：`studio_small_09_2k.hdr` + `ACESFilmicToneMapping` + `HalfFloatType` `EffectComposer` + `UnrealBloomPass(strength, 0.18, threshold: 1.52)` + 哑光深色摄影棚转台（高粗糙度、低 `envMapIntensity`）。
   - 必须包含 `flushStudioPipeline`（`composer.render()` + `renderer.getContext().finish()`）与 GLSL `dot`/`normalize`/`pow` 防 `NaN` 钳制。
   - 切入/切出前后以 `studioVeil` `14` 帧径向暗幕平滑衔接，3D 内部通过 `projectLocalToScreen` + `updateCalloutEdge` 投射安全区内引导线（`leftEdge: 216` / `1704 - badgeW`），并标注「`3D 原理示意 · 非实测`」。
2. **接入用户提供的预渲染 4K60 3D 成片（如 AMG ONE 案例）**：
   - 按台词节点精确分段重定时裁切，标记 `kind: '3d'`、`zoom: 1.0`、`grade: 'raw'`、`transition: 'smooth-fade'`（不做二次缩放和 CSS 滤镜以保留原片锐度）。
   - 若 3D 成片已烘焙左上角「`奕起聊车`」水印，主合成层计算 `active3dRatio` 并令 `watermarkOpacity = 0.52 * (1 - active3dRatio)`，实现单层水印无缝交接、零重影。

---

## 五、端到端八步自动化脚本流水线

以斯巴鲁 BRZ 工程（`/Users/mima1234/Desktop/视频制作/` 中 `brz-*` 与 AMG ONE 中 `amg-one-*` 脚本集群）为工程骨架：

1. **`*-asr.py`**：读取 48 kHz 无损配音 WAV，用本地 `asr-turbo` 跑 `word_timestamps=True`（前补 `leading_pad=0.1`），保存词级时间戳 `qa/asr.json`。
2. **`*-captions.py`**：以**实际核定配音文本**组织 7 个语义段落（Block 1 为 ≤12 字/句的开场钩子，Blocks 2–7 配 `EN_MAP` 单行英文）；先 `assert expected_raw == locked_raw`，再用 `difflib.SequenceMatcher` 映射每个字的时间 `at`，生成 `captions.json` 与双语 `.srt`。
3. **`*-fetch-4k60.py`**：批量拉取候选 4K60 实拍，用 `ffprobe` 强制校验 `width == 3840 && height == 2160 && avg_fps >= 58.0`；不合格即删。
4. **`*-scan-4k60.py`**：对本地 4K60 源运行 `scdet=t=10.5` 自动划出镜头区间（首尾各内缩 `0.28s` 避开转场渐隐/切点残留），输出 4 列带编号与时长标注的 `sheets-4k60/*-sheet.jpg` 供人工视觉选镜。
5. **`*-shots.py`**：按选镜清单并行裁切（`crf=15`、`pix_fmt=yuv420p`、`fps=60`、`EXTRA=16`），少量角落频道标配精确 4K `delogo`；裁完逐条跑 `ffprobe` 与 `scdet=t=8.5` 验证 **零内部跳切**，并拼接全片起点/中点/终点 `clips-audit-grid.jpg` 目检。
6. **`*-audio.py`**：三轨零合成器混音——保留原配音音色与节奏（仅 `highpass=f=70`）+ 热门纯音乐做人声频段避让（如 `1.8–2.2 kHz -2.5~3.0 dB`）与平滑语音包络闪避（`maximum_filter1d` + `uniform_filter1d`，典型语音段低于人声 `8.8–12.0 dB`）+ `0.05s` 清脆叮音效与真实对应车型引擎/驾驶声浪，最后两遍 `loudnorm=I=-16:TP=-1.8:LRA=9:linear=true` 输出 48 kHz 24-bit WAV（试听改版时更换 `master-v2.wav` 等文件名防 Studio 缓存）。
7. **`render-*-v1.cjs` 与 Remotion Studio 预览**：先输出常规关键帧与 `--safezone` 安全区核查网格图目检，再启动 `remotion studio --port=... --no-open` 让用户实时试看与微调；用户确认后使用系统 Chrome + `gl: 'angle'`、`crf=17`、`aac 320k`、`concurrency=2` 全速渲染原生 4K60 成片。
8. **全片验收、单帧 4K 回补与交付**：参见 [qa-and-repairs.md](qa-and-repairs.md) 执行全解码、内嵌 AAC 响度、`audit_short_shots.py`、全片逐帧 `signalstats` 亮度连续性扫描（检出孤立单帧异常即用 `patch-*-frames.cjs` 渲染 4K PNG + FFmpeg `overlay=enable='eq(n,F)'` `-c:a copy` 精准回补并复扫至 `0` 异常），最后直接从终版 MP4 抽 9 格抽检并校验 SHA-256 交付至 `/Users/mima1234/Desktop/奕起聊车作品/视频/`（视频 + 双语 `.srt` + `.txt` 来源说明）。

---

## 六、本地参考实现线索（新项目按需适配）

- 合成与 UI：`src/brz-v1.tsx`（斯巴鲁 8 转场标准版）、`src/amg-one-v1.tsx`（无闪屏与外部 3D 衔接版）
- WebGL 3D 管线：`src/brz-3d-textures.ts`、`src/brz-3d-fa24.tsx`、`src/brz-3d-torsen.tsx`、`src/brz-3d-chassis.tsx`
- Python/Node 工程脚本：`scripts/brz-{asr,captions,fetch-4k60,scan-4k60,shots,audio}.py`、`scripts/render-brz-v1.cjs`、`scripts/patch-brz-frames.cjs`
