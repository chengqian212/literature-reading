# Literature Reading · 文献阅读

## FIRE3D

[在线双语解读](https://chengqian212.github.io/literature-reading/fire3d/) · [素材与构建说明](fire3d/README.md)

以 arXiv:2609.08848v3 为准：80 段英文释义及对应中文、逐段总结，24 幅图与 24 张表逐项解析。覆盖正文及附录，重点说明压缩表示、批处理、完整计时边界与代码智能体精修。释义版非全文逐字转载；所有嵌入图表采用本仓库 GitHub 原始文件链接，并保留本地副本。

## X-3DComposer

[在线双语解读](https://chengqian212.github.io/literature-reading/x-3dcomposer/) · [素材与构建说明](x-3dcomposer/README.md)

53 段独立英文解读及对应中文翻译，每段附总结；11 幅原图、9 张数值表逐项解析。当前为解读版，全文原文逐段翻译待用户提供 PDF 后补齐。所有嵌入图片采用本仓库 GitHub 原始文件链接。

Minimal, light-theme bilingual research paper readers. Original English on the left, Chinese translation on the right, with section summaries and detailed explanations of every figure and table.

## Cadrille

**cadrille: Multimodal CAD Reconstruction with Reinforcement Learning** — ICLR 2026, arXiv:2505.22914v3 (the 20-page PDF supplied by the user).

- [Read online](https://chengqian212.github.io/literature-reading/cadrille/)
- [Collection](https://chengqian212.github.io/literature-reading/)
- [Reader HTML](cadrille/index.html)
- [Original PDF](cadrille/source/cadrille.pdf)
- [Authors' code](https://github.com/col14m/cadrille)

Coverage: all main-text and appendix A–E prose, 11 figures, 14 tables, equations, complete Figure 6 prompts, and the original bibliography. Bibliographic entries retain their original language. Commentary is explicitly separated from translated paper text. Numerical results are as reported by the paper; experiments have not been reproduced.

All image and PDF URLs in the reader use this repository's `raw.githubusercontent.com` links. Images have same-repository relative fallbacks for local viewing. No external fonts, JavaScript libraries, analytics, or paid hosting are required. Search, jump navigation, larger text, hide/show commentary, image enlargement and printing are supported. Very narrow screens stack each paragraph's English above its Chinese translation.

## Files and reproducible build

```text
index.html                 Collection landing page
cadrille/index.html        Self-contained reader HTML (styles and scripts inline)
cadrille/assets/           High-resolution crops of all original figures and tables
cadrille/source/           Original PDF, extracted text, PDF block map and coverage manifest
tools/content.py           Human-authored Chinese translations and section explanations
tools/media.py             Crop coordinates and individual figure/table explanations
tools/build.py             Deterministic static-site generator
tools/style.css            Light-theme responsive and print styling
tools/reader.js             Reader interactions
```

To rebuild (Python 3.10+, PyMuPDF and Pillow):

```sh
python -m pip install pymupdf pillow
python tools/build.py
python -m http.server 8000
```

Open `http://localhost:8000/`. To publish on another account, replace the repository owner and URL constants in `tools/build.py` and rebuild. GitHub Pages can serve the `main` branch at `/ (root)`.

## Provenance and attribution

PDF title and source hash are recorded in `cadrille/source/manifest.json`. English is extracted from the supplied PDF; line-wrap hyphenation and cross-page paragraphs are normalized, and mathematical layouts are transcribed into readable text. Original figures and tables retain their captions and labels. Some original wording/notation inconsistencies are called out instead of silently corrected.

The original paper, figures, tables and bibliography belong to their respective authors and publishers. This repository is a reading aid and does not claim ownership of those materials or relicense them. Chinese translations and commentary should be checked against the original for formal scholarly use.

## Code Any Shape

[Read online](https://chengqian212.github.io/literature-reading/code-any-shape/) · [Reader and source assets](code-any-shape/README.md)

26-page user-supplied PDF, main text and appendices A–K. Includes 93 English/Chinese paragraph pairs with individual takeaways, 13 figures and 19 tables with detailed analysis, five numbered equations, and all 83 bibliography entries. GitHub-hosted assets with local fallbacks.
