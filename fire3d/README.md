# FIRE3D 双语精读

[在线阅读](https://chengqian212.github.io/literature-reading/fire3d/) · [论文 v3](https://arxiv.org/abs/2609.08848v3) · [作者项目页](https://xiahongchi.github.io/Fire3D/)

左侧为按论文段落组织的英文释义，右侧是对应中文；每段有单独总结。覆盖 80 个非重复正文及附录段落、独立摘要、24 幅图、24 张表，并深入解释图例、指标、比较条件和实验边界。这是释义与解读，不是全文转载或逐字翻译。

所有图表均裁切自 2026-11-20 的 31 页 arXiv:2609.08848v3 PDF。图表归原作者及相应权利人所有，使用目的为论文解析。来源版本、PDF SHA-256、裁切页码/坐标、段落定位和素材哈希见 `source/manifest.json`。模型实验未重跑。

HTML 的图表地址使用本仓库 `raw.githubusercontent.com` URL；网络失败自动读取本地 `assets/` 副本。样式和脚本内联，不依赖外部字体或 JS/CSS 库。支持搜索、大字号、隐藏解读、原图放大、打印与小屏逐段上下对照。无需服务器即可打开 `index.html`。

## 文件

- `index.html`：生成的完整阅读页。
- `content.tsv`：80 段英文释义、中文对应和总结。
- `media.py`：48 项图表的 PDF 裁切坐标及详细解读。
- `assets/`：48 张高清裁切 PNG。
- `source/manifest.json`：版本、覆盖与素材清单。
- `prepare.py`、`build.py`：来源准备与构建脚本，使用仓库现有 `tools/style.css`、`tools/reader.js`。
- `verify.cjs`、`source/qa.json`：浏览器检查脚本与本次通过的检查结果。

本地 `source/` 中的原 PDF、原 HTML、结构缓存和检查图不上传仓库。重新构建需 Python、requests、PyMuPDF、BeautifulSoup4。在仓库根目录运行：

```powershell
python fire3d/prepare.py
python fire3d/build.py
```

`structure.json` 的 `paragraphs` 字段是按文档顺序遍历 `article .ltx_para` 得到的列表，每项记录 `id`；原始索引 0 为空布局，6 是重复包含贡献列表的父容器，不另计。发布版仅需 `index.html` 和 `assets/`；本地和 GitHub 使用同一份内容。
