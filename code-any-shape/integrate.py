from pathlib import Path
import json
root=Path(__file__).resolve().parent.parent
path=root/'index.html'
s=path.read_text(encoding='utf-8')
card='''<a class="paper-card" href="code-any-shape/index.html"><span class="eyebrow">CODE ANY SHAPE / arXiv:2612.11712v1 / IMAGE TO 3D PROGRAM</span><h2>Code Any Shape <span>↗</span></h2><p>Feedforward 3D Program Generation from a Single Image</p><p class="subtitle">从单张图像前馈生成三维程序</p><div class="hero-meta"><span>93 段英文原文 / 中文翻译 / 总结</span><span>13 幅图 · 19 张表 · 5 个公式</span><span>正文及附录 A–K · 图表重点解析</span></div><strong>进入阅读 →</strong></a>'''
assert '<footer>' in s
if 'href="code-any-shape/index.html"' not in s:
    path.write_text(s.replace('<footer>',card+'<footer>',1),encoding='utf-8')
path=root/'README.md'
s=path.read_text(encoding='utf-8')
addition='''
## Code Any Shape

[Read online](https://chengqian212.github.io/literature-reading/code-any-shape/) · [Reader and source assets](code-any-shape/README.md)

26-page user-supplied PDF, main text and appendices A–K. Includes 93 English/Chinese paragraph pairs with individual takeaways, 13 figures and 19 tables with detailed analysis, five numbered equations, and all 83 bibliography entries. GitHub-hosted assets with local fallbacks.
'''
if '## Code Any Shape' not in s: path.write_text(s+addition,encoding='utf-8')
path=root/'code-any-shape/source/manifest.json'
m=json.loads(path.read_text(encoding='utf-8')); m.pop('published',None)
path.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print('Added collection card and README entry; preserved existing readers.')
