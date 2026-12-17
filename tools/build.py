from pathlib import Path
import sys, re, json, html, hashlib
import fitz
from PIL import Image, ImageDraw
from content import SECTIONS
from media import MEDIA

ROOT=Path(__file__).resolve().parents[1]
PAPER=ROOT/'cadrille'
BASE='https://raw.githubusercontent.com/chengqian212/literature-reading/main/'
REPO='https://github.com/chengqian212/literature-reading'
doc=fitz.open(PAPER/'source/cadrille.pdf')
blocks=json.loads((PAPER/'source/blocks.json').read_text(encoding='utf-8'))
lookup={b['id']:b for r in blocks for b in r['blocks']}
def clean(t):
    t=re.sub(r'(?<=\w)-\n(?=\w)','',t)
    t=re.sub(r'\s+',' ',t).strip()
    return ''.join(c for c in t if ord(c)>=32)
def esc(t): return html.escape(str(t),quote=True)
def asset(path): return BASE+'cadrille/'+path
def img(path,alt):
    return f'<img src="{esc(asset(path))}" data-local="{esc(path)}" alt="{esc(alt)}" loading="lazy" decoding="async" onerror="if(!this.dataset.fallback){{this.dataset.fallback=1;this.src=this.dataset.local}}">'
def crop(page,rect,name,scale=3):
    target=PAPER/'assets'/name
    doc[page-1].get_pixmap(matrix=fitz.Matrix(scale,scale),clip=fitz.Rect(rect),alpha=False).save(target)
for item in MEDIA:
    if item['kind']=='table' and item['n']==5:
        # Table 5 caption hangs into the left column; remove only neighboring Table 4.
        item['rect']=[299,598,508,750]
        crop(item['page'],item['rect'],item['file'])
        target=PAPER/'assets'/item['file']
        im=Image.open(target).convert('RGB')
        ImageDraw.Draw(im).rectangle([0,0,(346-299)*3,(710-598)*3],fill='white')
        im.save(target)
    else:
        crop(item['page'],item['rect'],item['file'])
for n,p,r in [('equation-sft',4,[175,679,451,709]),('equation-dpo',6,[165,295,481,349]),('equation-ppo',6,[136,509,493,565])]:
    # Equations are transcribed below; original layout remains available in the PDF.
    pass
OVERRIDES={
 '4-24':'E_(q,τ)∼D [log πθ(τ | q)]',
 '5-16':'We formulate RL fine-tuning as follows. Given a dataset of inputs (either images or point clouds) D = {qᵢ}ᵢ₌₁ᴺ, and reward function R(τ), we learn LLM policy πθ(τ | q) that generates a Python code τ for an input q, s.t. it maximizes the expected reward E_[qᵢ∼D, τᵢ∼πθ(·|qᵢ)] [R(τᵢ)].',
 '6-5':'E_(q,τw,τl)∼D [ log σ(β log(πθt(τw | q) / πθr(τw | q)) − β log(πθt(τl | q) / πθr(τl | q))) ]',
 '6-16':'G sequences {τg}g=1…G are sampled from the current policy πθold(τ | q) for a given input q with temperature T = 1.0. For each output g, the advantage Ag is estimated as Ag = rg − mean({rᵢ}ᵢ₌₁ᴳ). N samples with the highest |Ag| are used to form a batch B and perform policy update by maximizing PPO Schulman et al. (2017) objective:',
 '6-19':'E_{τg}∼B [ min( (πθt(τg | q) / πθold(τg | q)) Ag, clip(πθt(τg | q) / πθold(τg | q), 1 − ε, 1 + ε) Ag ) ]',
}
def source(p):
    return OVERRIDES.get(p['ids'][0],clean('\n'.join(lookup[i]['text'] for i in p['ids'])))
def pair(en,zh,tag='',idx=''):
    return f'<div class="pair"{(" id="+chr(34)+idx+chr(34)) if idx else ""}><div class="original" lang="en">{("<span class=locator>"+tag+"</span>") if tag else ""}<p>{esc(en)}</p></div><div class="translation" lang="zh-CN"><p>{esc(zh)}</p></div></div>'

TABLES={
 'rl-results':('主结果重排 · IoU / IR（%）', ['输入与方法','DeepCAD','Fusion360','CC3D'],[
 ['图像 · SFT','86.1 / 1.5','77.6 / 3.2','56.1 / 7.7'],
 ['图像 · 混合 SFT','85.6 / 0.6','75.2 / 2.6','53.1 / 6.0'],
 ['图像 · DPO','86.9 / 1.8','78.5 / 1.7','56.0 / 3.9'],
 ['图像 · Dr. CPPO','92.2 / 0.0','84.6 / 0.0','65.0 / 0.1'],
 ['点云 · SFT','87.1 / 2.1','79.8 / 2.8','61.8 / 5.9'],
 ['点云 · DPO','88.1 / 0.7','80.9 / 1.3','61.3 / 2.6'],
 ['点云 · Dr. CPPO','90.2 / 0.0','85.0 / 0.2','67.9 / 0.2']]),
 'appendix-d':('实现参数速查 · 据附录 D、表 13–14',['项目','SFT','DPO','Dr. CPPO'],[
 ['优化器','AdamW','Adam','Adam'],['学习率','2×10⁻⁴','1×10⁻⁵','3×10⁻⁵'],['训练长度','120k steps','20 epochs','20 epochs'],['batch','8 × 4 梯度累积','160','128'],['GPU','1 × H100','8 × H100','8 × H100'],['候选与更新','—','K=5；β=0.3','G=16；N=4；ε=0.1']]),
 'evaluation':('评价指标速查',['指标','含义','方向','阅读注意'],[
 ['CD','预测与目标表面的点集距离','↓ 越低越好','正文中位数；表 4/6 为均值；×10³'],['IoU','实体交集体积 / 并集体积','↑ 越高越好','表中为 %，奖励中为 0–1'],['IR','生成序列无法产生有效 CAD 的比例','↓ 越低越好','有效不等于几何正确；0.0 为报告精度']])
}
def data_table(t):
    caption,headers,rows=t
    return '<div class="data-table"><table><caption>'+esc(caption)+'</caption><thead><tr>'+''.join('<th scope="col">'+esc(h)+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<{"th scope=row" if j==0 else "td"}>{esc(c)}</{"th" if j==0 else "td"}>' for j,c in enumerate(row))+'</tr>' for row in rows)+'</tbody></table></div>'
def media(item):
    label=('图' if item['kind']=='figure' else '表')+str(item['n'])
    ident=item['kind']+'-'+str(item['n'])
    return f'''<figure id="{ident}"><div class="figure-title"><span>{label} <small>PDF p.{item['page']}</small></span><button class="zoom" data-src="{esc(asset('assets/'+item['file']))}" data-local="assets/{item['file']}" data-alt="{esc(label+' · '+item['caption'])}">放大原图 ↗</button></div><button class="image-button" data-zoom="{ident}" aria-label="放大{label}">{img('assets/'+item['file'],label+' · '+item['caption'])}</button><figcaption>{esc(item['caption'])}</figcaption><div class="figure-notes analysis"><p><b>怎么看</b>{esc(item['read'])}</p><p><b>重点解释</b>{esc(item['focus'])}</p><p><b>理解边界</b>{esc(item['limit'])}</p></div></figure>'''

sections=[]
for s in SECTIONS:
    rows=[]
    for i,para in enumerate(s['paragraphs']):
        pages=sorted({int(v.split('-')[0]) for v in para['ids']})
        page_label='PDF p.'+'–'.join(map(str,[pages[0],pages[-1]] if len(pages)>1 else pages))
        rows.append(pair(source(para),para['zh'],page_label,f"{s['id']}-p{i+1}"))
    media_items=[x for x in MEDIA if x['section']==s['id']]
    body=''.join(rows)
    if s['id'] in TABLES: body+=data_table(TABLES[s['id']])
    body+=''.join(media(x) for x in media_items)
    sections.append(f'''<section id="{s['id']}" class="paper-section"><header class="section-heading"><div><p>{esc(s['en_title'])}</p><h2>{esc(s['title'])}</h2></div><a href="#{s['id']}" aria-label="本节链接">#</a></header><div class="takeaway analysis"><span>内容提炼</span><p>{esc(s['takeaway'])}</p></div><div class="column-labels"><span>ENGLISH ORIGINAL</span><span>中文翻译</span></div>{body}<aside class="deep-note analysis"><h3>重点再解释</h3><p>{esc(s['explanation'])}</p></aside></section>''')

# Complete bibliography: retain conventional author/year/venue spelling.
refs=[]
for r in blocks:
    pg=r['page']
    if not 10<=pg<=14: continue
    selected=[b['text'] for b in r['blocks'] if b['id'] not in {f'{pg}-0'} and not re.fullmatch(r'\d+\s*',b['text']) and ((pg==10 and int(b['id'].split('-')[1])>=4) or (10<pg<14) or (pg==14 and int(b['id'].split('-')[1])<=6))]
    refs.append((pg,clean('\n'.join(selected))))
refbody=''.join(pair(t,'本页为参考文献原始条目。作者姓名、论文题名、会议或期刊名、年份、页码与 DOI 按学术书目惯例保留英文，以便检索与引用。中文阅读定位：CAD 表示与序列重建、视觉语言模型、偏好优化和强化学习等文献共同构成本文的方法背景。',f'PDF p.{pg}') for pg,t in refs)
sections.append('<section id="references" class="paper-section"><header class="section-heading"><div><p>References · Bibliographic record</p><h2>参考文献</h2></div></header><div class="takeaway analysis"><span>内容提炼</span><p>完整保留论文参考文献。书目条目保持原语种；正文、附录、图注与图 6 提示已提供中文翻译。</p></div><div class="column-labels"><span>ORIGINAL BIBLIOGRAPHY</span><span>书目说明</span></div>'+refbody+'<aside class="deep-note analysis"><h3>重点再解释</h3><p>优先沿 CAD-Recode→cadrille 理解代码表示与训练变化，再看 Text2CAD 的文本数据、DPO 的偏好目标、Dr. GRPO 与 CPPO 的在线训练机制。本页依据本地 PDF 制作，未对所有被引工作逐篇独立审查。</p></aside></section>')

nav=''.join(f'<a href="#{s["id"]}">{esc(s["title"])}</a>' for s in SECTIONS)+'<a href="#references">参考文献</a>'
css=(ROOT/'tools/style.css').read_text(encoding='utf-8')
js=(ROOT/'tools/reader.js').read_text(encoding='utf-8')
pdf_url=asset('source/cadrille.pdf')
page=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><meta name="description" content="Cadrille 论文双语精读：英文原文、中文翻译、11 幅图与 14 张表讲解、公式解析和分节提炼。"><title>Cadrille · Literature Reading</title><style>{css}</style></head><body><div class="progress" aria-hidden="true"><i id="progress"></i></div><aside class="sidebar"><a class="brand" href="../index.html">LITERATURE<br><strong>READING<span> / 01</span></strong></a><p class="sidebar-note">Cadrille · 双语精读</p><label class="search-label" for="search">搜索章节 / 原文 / 中文</label><input id="search" type="search" placeholder="例如：reward、点云…"><p id="search-status" aria-live="polite"></p><nav aria-label="论文目录">{nav}</nav><div class="side-links"><a href="{REPO}" target="_blank" rel="noreferrer">GitHub ↗</a><a href="{pdf_url}" target="_blank" rel="noreferrer">论文 PDF ↗</a><a href="#top">回到顶部 ↑</a></div></aside><main id="top"><header class="hero"><div class="eyebrow">PAPER 01 <span>ICLR 2026 · arXiv:2505.22914v3</span></div><h1>cadrille<span>Multimodal CAD Reconstruction<br>with Reinforcement Learning</span></h1><p class="subtitle">通过强化学习实现多模态 CAD 重建</p><p class="authors">Maksim Kolodiazhnyi, Denis Tarasov, Dmitrii Zhemchuzhnikov, Alexander Nikulin, Ilya Zisman, Anna Vorontsova, Anton Konushin, Vladislav Kurenkov, Danila Rukhovich</p><div class="hero-meta"><span>20 页完整论文</span><span>11 幅图 · 14 张表</span><span>逐段对照 · 分节提炼</span></div><div class="intro-note"><b>阅读说明</b><p>左栏为本地 PDF 提取的英文原文，右栏为对应中文翻译；浅色注释框为补充解读，不属于论文。覆盖正文、附录 A–E、全部图表与图 6 长提示；参考文献保留原始书目语言。为便于阅读，合并跨页断句、移除页眉页脚，并将公式排版转写为可读符号。原图原表保留编号，点击可放大；所有图片及 PDF 使用本仓库 GitHub 原始文件链接。</p></div><div class="toolbar"><button id="notes-toggle" aria-pressed="true">隐藏解读</button><button id="font-toggle" aria-pressed="false">大字号</button><button id="print">打印 / 存为 PDF</button><a href="https://github.com/col14m/cadrille" target="_blank" rel="noreferrer">作者代码 ↗</a><span id="reading-position" aria-live="polite"></span></div><div class="overview analysis"><span>先抓住主线</span><p>多模态输入 <em>→</em> 共享 VLM <em>→</em> CadQuery 程序 <em>→</em> 执行几何 <em>→</em> IoU / 有效性奖励 <em>→</em> 在线 RL</p><small>先学习如何写程序，再按程序执行结果学习。支持不同模态，并不等于本文已经验证同时融合全部模态。</small></div></header>{''.join(sections)}<footer><p>Literature Reading · 根据用户提供的 20 页 PDF 制作 · 2026-12-17</p><p>原文及图表版权归原作者；中文翻译与注释为辅助阅读材料。所有数值均为论文报告值，未重新训练或复现实验。</p><a href="{REPO}">源文件与素材 · GitHub ↗</a></footer></main><dialog id="lightbox" aria-label="原图放大"><div class="lightbox-header"><p id="lightbox-title"></p><button id="close-lightbox" autofocus>关闭 ×</button></div><div class="lightbox-content"><img id="lightbox-image" alt=""></div></dialog><script>{js}</script></body></html>'''
(PAPER/'index.html').write_text(page,encoding='utf-8')

home=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>Literature Reading · 文献阅读</title><style>{css}</style></head><body class="home"><main><p class="eyebrow">A RESEARCH READING COLLECTION</p><h1>Literature Reading<span>文献阅读</span></h1><p class="subtitle">原文、翻译与解释，在同一处阅读。</p><a class="paper-card" href="cadrille/index.html"><span class="eyebrow">01 / ICLR 2026 / MULTIMODAL CAD</span><h2>cadrille <span>↗</span></h2><p>Multimodal CAD Reconstruction with Reinforcement Learning</p><p class="subtitle">通过强化学习实现多模态 CAD 重建</p><div class="hero-meta"><span>英文 / 中文逐段对照</span><span>11 幅图 · 14 张表</span><span>分节提炼与重点解释</span></div><strong>进入阅读 →</strong></a><footer><a href="{REPO}">GitHub 源码 ↗</a><p>简洁、浅色、专注阅读。</p></footer></main></body></html>'''
(ROOT/'index.html').write_text(home,encoding='utf-8')
manifest=dict(title=doc.metadata['title'],arxiv='2505.22914v3',pages=len(doc),source_sha256=hashlib.sha256((PAPER/'source/cadrille.pdf').read_bytes()).hexdigest(),sections=len(SECTIONS)+1,translated_paragraphs=sum(len(s['paragraphs']) for s in SECTIONS),figures=11,tables=14,asset_base=BASE,coverage='All body and appendix prose; all captions and Figure 6 prompts. Bibliography preserved in its original language.',media=MEDIA)
(PAPER/'source/manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in manifest.items() if k!='media'},ensure_ascii=False,indent=2))
