# X-3DComposer · 双语图解阅读

[在线阅读](https://chengqian212.github.io/literature-reading/x-3dcomposer/) · [论文](https://arxiv.org/abs/2611.32491) · [英文原文](https://arxiv.org/html/2611.32491v1)

独立撰写的英文解读在左，对应中文翻译在右，每段附总结。覆盖正文与附录 A–F 的主要机制、结果、协议和失败边界，包含全部 11 幅图（12 张图片）和 9 张数值表，逐图解释面板、颜色、符号与证据边界。

**当前是双语解读版，不是全文英文原文逐段翻译版。** 公开论文采用 arXiv 非独占分发许可，仓库不镜像其全文 HTML 或 PDF。用户在对话中提供 PDF 后可另行补齐原文对照。未复现实验，数值均为作者报告。

## 目录

- `index.html`：HTML 阅读页；样式与脚本内嵌，图片均使用本仓库 GitHub raw 链接。
- `assets/`：11 幅图的 12 张原始图像，图 9 分两个面板。
- `source/media.json`：原表数值及合并单元格信息，原图文件索引。
- `source/manifest.json`：来源、覆盖范围、素材校验信息。
- `content.py`：英文解读、对应中文翻译、每段总结及逐图解析。
- `prepare.py`、`build.py`：素材准备和静态构建脚本。

## 重建

需要 Python 3.10+、BeautifulSoup4、requests。`build.py` 本身仅使用标准库和同目录内容文件。

```powershell
python x-3dcomposer/build.py
```

首次重新获取素材时，将官方 HTML 保存为 `source/paper.html`（被 Git 忽略），然后执行 `prepare.py`。共享样式和交互取自仓库 `tools/`，不需要外部 CDN。

原始图表归论文作者所有，仅在相邻的学术分析中使用；本仓库不重新许可原始图表。建议与官方原文核对后用于正式学术引用。
