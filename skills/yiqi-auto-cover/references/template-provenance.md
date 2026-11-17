# 模板与案例记录

用户于 2026-11-17 要求沿用此前保时捷 911、宝马 M4、日产 GT-R 封面的系列版式，并明确“以后做封面就这样做”。本包的两张图片是该风格下的粉色阿波罗 IE 示例，供后续生成时作为布局和风格输入。

| 文件 | 实际像素 | 比例 | 上文案 | 下文案 |
| --- | --- | --- | --- | --- |
| `assets/apollo-pink-4x3.png` | 1448 × 1086 | 4:3 | 太阳之神 | 阿波罗IE |
| `assets/apollo-pink-3x4.png` | 1086 × 1448 | 3:4 | 太阳之神 | 阿波罗IE |

生成方式：内置 image_gen，根据此前系列封面与用户指定粉色 Apollo IE 视频帧编辑生成。实际像素如表，未放大、未标为原生 4K；不是车辆实拍照片。完整生成请求记录在制作工程，技能内保留可复用变量化提示词。

车辆源于本项目 Apollo IE CGI 素材。模型来源：Blend models (Thismeandrew)，[Apollo IE](https://sketchfab.com/3d-models/apollo-ie-f90f8d6140f547ddb252cde3af20c5ec)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。原项目对材质、灯光和合成进行了修改；本封面又经生成式重构、更换背景和字体排版。这是当前模板的来源记录，不把粉色渲染、背景或“太阳之神”文案规定成其他车型的默认内容。

车辆参考帧中的森林道路来自 Sergej Majboroda / Poly Haven 的 [Autumn Road](https://polyhaven.com/a/autumn_road)，CC0；最终封面已换成系列混凝土室内背景。

最终模板 SHA-256：

- 4:3：`71316f08b17fe3c40a00ab94d90a70811cdaafe77a285a9dbb403a3b190b65fc`
- 3:4：`7bd997865154151a9cf155eeda4fd706dd8cedebf9a07128695b8b4f0a7ab927`
