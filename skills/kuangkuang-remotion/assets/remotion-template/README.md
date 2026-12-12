# 升学剪辑样式样板

Remotion 独立工程。成片 17.1 秒，1080×1920，30 fps。

样式来自用户指定参考片。人物与声音使用「大北优学-董老师聊就业」的另一条公开口播。框框看升学只用于分析，不在任何渲染输入中。出处和用途见 `asset-manifest.json`。

```sh
npm install
npm run studio
npm run check
node scripts/render.mjs --stills
npm run render
```

`src/content.ts` 修改字幕、素材、名字与时长；`src/Replica.tsx` 修改卡片、分镜和动画。可用素材在 `public/`，分析参考在 `reference/`，结果在 `out/`。

背景、标签、字幕、卡片、人物窗和章节条已重做。背景、图标与字体是替代版本，不能称为逐像素一致。演示原声里的就业观点保留说话人表达，未核验为当前招聘信息。

字体为开源 DouyinSans（SIL OFL 1.1）与本机 PingFang SC。跨平台重渲染时重新检查字体布局。源素材为 720×1280；人物裁切为 530×530，显示在 424×424 窗口。

此模板不包含 `node_modules` 或其他项目的符号链接。运行 `npm install` 在新工程内安装依赖，所有渲染素材均包含在本工程的 `public/` 中。
