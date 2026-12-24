from pathlib import Path
import re, json, html, hashlib
from collections import OrderedDict
import fitz
from bs4 import BeautifulSoup
from content import T, HEADINGS
from media import MEDIA

ROOT=Path(__file__).resolve().parent
REPO='https://github.com/chengqian212/literature-reading'
BASE='https://raw.githubusercontent.com/chengqian212/literature-reading/main/code-any-shape/'
doc=fitz.open(ROOT/'source/paper.pdf')
data=json.loads((ROOT/'source/extracted.json').read_text(encoding='utf-8'))
src=BeautifulSoup((ROOT/'source/arxiv.html').read_text(encoding='utf-8'),'html.parser')
def esc(s): return html.escape(str(s),quote=True)
def norm(s): return re.sub(r'[^a-z0-9]','',s.lower())
page_text=[norm(p.get_text()) for p in doc]
def locate(text):
    words=re.findall(r'[A-Za-z0-9]+',text)
    for offset in [0,5,12,20]:
        key=''.join(words[offset:offset+12]).lower()
        if len(key)<25: continue
        for i,p in enumerate(page_text):
            if key in p: return i+1
    return None
valid=[p for p in data['paragraphs'] if p['en']]
assert set(int(p['id'][1:]) for p in valid)==set(T),'Every paragraph must have one translation and summary'
assert len(MEDIA)==32
source_media={(x['kind'],x['n']):x for x in data['media']}
links={p['source_id']:p['id'] for p in valid if p['source_id']}
for p in valid:
    temp=BeautifulSoup(p['html'],'html.parser').p
    if temp.get('id'): links[temp['id']]=p['id']
links.update({x['id']:f"{x['kind']}-{x['n']}" for x in data['media']})
for n in range(1,6): links[('S5.E' if n<5 else 'A5.E')+str(n)]='equation-'+str(n)
links.update({k:k for k in HEADINGS})

def clean_markup(markup):
    s=BeautifulSoup(markup,'html.parser')
    for tag in s.select('annotation,script,style'): tag.decompose()
    for tag in s.find_all(True):
        for attr in list(tag.attrs):
            if attr not in ['href','rowspan','colspan','display','xmlns','scope','stretchy','accent','linethickness']:
                del tag[attr]
        if tag.name=='a':
            href=tag.get('href','')
            if href.startswith('#'):
                target=href[1:]
                if target in links: tag['href']='#'+links[target]
                elif target.startswith('bib.'): tag['href']=href
                else: tag['href']='https://arxiv.org/html/2612.11712v1'+href
            elif href and not href.startswith(('https://','http://','mailto:')):
                tag['href']='https://arxiv.org/html/'+href
    return str(s)

def image_tag(path,alt):
    return f'<img src="{BASE+path}" data-local="{path}" alt="{esc(alt)}" loading="lazy" decoding="async" onerror="if(!this.dataset.fallback){{this.dataset.fallback=1;this.src=this.dataset.local}}">'

EQ={
1:('期望奖励目标','把图像与目标网格从数据集中采样，再对模型可能输出的程序取奖励期望。θ 是模型参数，πθ 是条件程序分布；训练时目标网格可用于计算奖励，推理时只输入图像。'),
2:('分层奖励','无效程序记 0；执行失败得 rₑ−ℓ；有网格时得 rɡ+(1−rɡ)g(d)−ℓ。rₑ＝0.06，rɡ＝0.1。它先区分能否执行，再用几何质量区分可执行程序。长度惩罚会影响总分，层级顺序并非对任意程序长度都严格保证。'),
3:('几何距离映射','u 把距离对数线性映射到 [0,1]，clip 将越界值截断。β＝0.1 为跨过 d＜0.02 的成功奖励；h 在缺失部件时把连续项减半。例如 d 已很小但存在遗漏部件，平均距离与尾部缺失检查会共同影响奖励。'),
4:('长度惩罚','|P|、|P⋆| 为生成与目标程序 token 数；ρ＝1.5，λ＝0.1。长度比不超过 1.5 时惩罚 0；超过后按 (|P|/|P⋆|−ρ)/ρ 线性增长，到 3 倍及以上封顶 0.1。没有目标程序时不启用该项。'),
5:('Chamfer 距离','一半权重计算预测查询点到目标稠密表面的平均距离，另一半反向计算。δ 是欧氏最近邻距离而非平方距离。Q、Q⋆ 各 8,192 点，T、T⋆ 各 262,144 点；双向平均有助于同时检查多余与缺失几何。')}
def equation(n):
    key=('S5.E' if n<5 else 'A5.E')+str(n)
    maths=src.find(id=key).find('math')
    title,note=EQ[n]
    return f'<aside class="equation" id="equation-{n}"><div class="eq-label">公式 {n} · {title}</div><div class="math-display">{clean_markup(str(maths))}</div><p class="analysis">{note}</p></aside>'

# Source HTML occasionally labels table references as sections. Correct these
# against the user-supplied PDF and record the corrections in the manifest.
CORRECTIONS={35:[('S5','Tab. 2','table-2')],36:[('S5','Tab. 2','table-2')],
             68:[('S5','2','table-2'),('S3','3','table-3')]}
def original(p):
    soup=BeautifulSoup(p['html'],'html.parser')
    for target,text,href in CORRECTIONS.get(int(p['id'][1:]),[]):
        for anchor in soup.find_all('a',href='#'+target):
            anchor.clear(); anchor.append(text); anchor['href']='#'+href
    if int(p['id'][1:])==68:
        for textnode in list(soup.find_all(string=True)):
            if 'Secs.' in textnode: textnode.replace_with(str(textnode).replace('Secs.','Tabs.'))
    return clean_markup(str(soup))

TABLE_WORDS={
'Method':'方法','Input':'输入','Exec':'执行率','Succ.':'成功率','Overall':'总体','Success by domain':'各领域成功率',
'Dataset':'数据集','Language':'语言','Source':'来源','Programs':'程序数','Categories':'类别数','All':'全部',
'Family':'家族','Words':'词汇','Objects':'对象数','Operations':'操作数','Tokens':'token 数',
'Source format':'源格式','Domains':'领域','Test':'测试池','Training':'训练阶段','Training data':'训练数据',
'No CAD':'无 CAD 数据','Mixed':'混合数据','Items':'样本','Model':'模型','Data':'数据比例','Gray renders':'灰图','Color images':'彩色图',
'Best of k samples (%)':'k 次最优 (%)','Items solved by':'采样成功情况','all':'全部成功','some':'部分成功','none':'全部失败',
'2-D profiles':'二维轮廓','3-D paths':'三维路径','Profile to solid':'轮廓到实体','Primitives':'基本体','Combine, repeat':'组合与重复',
'Edges, shells':'边与壳','Modifiers':'修改器','Mesh edits':'网格编辑','Queries':'查询','Fields, noise':'场与噪声',
'Low-level access':'低层访问','Selectors (':'选择器 (','Stateless':'无状态','Organic':'有机建模','Datasets':'数据集',
'As predicted':'原始预测','Turned':'旋转改变比例','Best of 24 rotations':'24 旋转最优','Without overlap':'移除重叠',
'IoU by family':'各家族 IoU','Per object':'每个对象','Cost':'成本','Time':'耗时','Tiers':'层级','Length':'长度',
'Structure seen in training':'训练见过结构','Structure not in training':'训练未见结构','Program structure':'程序结构',
'Length of the ground-truth program':'目标程序长度','Population':'来源群体','Official test item of its source':'来源官方测试项','Sampled':'抽样项',
'Public data translation: CAD histories and scripts':'公开数据翻译：CAD 历史与脚本',
'Public data translation: object programs and assets':'公开数据翻译：物体程序与资产','Agentic data synthesis (ours)':'智能体合成（本文）',
'Text to program':'文本到程序','Text to generator':'文本到生成器','Image to program':'图像到程序',
'Reference mesh as prediction':'参考网格作为预测','Seen categories (205)':'已见类别 (205)','Unseen categories (7)':'未见类别 (7)'}
def table_translation(raw):
    ss=BeautifulSoup(raw,'html.parser')
    for node in list(ss.find_all(string=True)):
        key=node.strip()
        if key in TABLE_WORDS: node.replace_with(str(node).replace(key,key+' / '+TABLE_WORDS[key]))
    return clean_markup(str(ss))

media_render={}; media_manifest=[]
for m in MEDIA:
    source=source_media[(m['kind'],m['n'])]
    page=source['page']; rect=m['rect']
    target=ROOT/'assets'/m['file']
    doc[page-1].get_pixmap(matrix=fitz.Matrix(3,3),clip=fitz.Rect(rect),alpha=False).save(target)
    ident=f"{m['kind']}-{m['n']}"; label=('图' if m['kind']=='figure' else '表')+str(m['n'])
    original_caption=clean_markup(source['caption_html'])
    # Normalize invalid figcaption wrappers when putting captions in a grid.
    original_caption=original_caption.replace('<figcaption>','<div>').replace('</figcaption>','</div>')
    # Restore table references mislabelled by the arXiv HTML renderer.
    if m['kind']=='figure' and m['n']==7:
        original_caption=original_caption.replace('href="#S5"','href="#table-2"').replace('Sec.</span>','Tab.</span>')
        cs=BeautifulSoup(original_caption,'html.parser')
        for aa in cs.find_all('a',href='#table-2'): aa.string='Tab. 2'
        original_caption=str(cs)
    table=''
    if m['kind']=='table':
        assert source['table_html']
        table=f'<details class="native-table"><summary>展开可检索表格 · 中英表头 / 原始数值</summary><p class="table-key">方法、数据集与 API 名保留英文；指标方向：↑ 越高越好，↓ 越低越好。表头及常用行名提供中文，完整实验含义见下方解析。</p><div class="table-scroll">{table_translation(source["table_html"])}</div></details>'
    figure=f'''<figure id="{ident}"><div class="figure-title"><span>{label}<small>PDF p.{page} · 高清原图</small></span><button class="zoom" data-src="{BASE}assets/{m['file']}" data-local="assets/{m['file']}" data-alt="{esc(label+' · '+m['zh'])}">放大原图 ↗</button></div><button class="image-button" data-zoom="{ident}" aria-label="放大{label}">{image_tag('assets/'+m['file'],label+'：'+m['zh'])}</button><figcaption><div class="caption-grid"><div lang="en"><span class="caption-label">ORIGINAL CAPTION</span>{original_caption}</div><div lang="zh-CN"><span class="caption-label">图注 / 表注翻译</span><p>{esc(m['zh'])}</p></div></div></figcaption>{table}<div class="figure-notes analysis"><p><b>怎么看 · 图例、坐标、符号</b>{esc(m['read'])}</p><p><b>重点解析 · 数据与机制</b>{esc(m['meaning'])}</p><p><b>结论边界</b>{esc(m['limit'])}</p></div></figure>'''
    media_render[ident]=figure
    media_manifest.append({**m,'page':page,'github_url':BASE+'assets/'+m['file'],'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})

# Put visual evidence next to the paragraph that first develops its point.
AFTER={1:['figure-1'],17:['figure-2'],22:['figure-3'],24:['table-1'],25:['figure-4','eq1'],
28:['eq2'],29:['eq3'],30:['eq4'],36:['table-2'],39:['figure-7'],40:['figure-5'],41:['figure-6'],
43:['table-3'],46:['figure-8'],51:['table-4'],54:['table-5'],55:['table-6'],67:['figure-9'],
70:['eq5'],72:['table-7'],73:['table-8'],74:['table-9'],75:['table-10'],76:['table-11'],77:['table-12'],
78:['figure-10'],80:['table-13'],81:['table-14'],82:['table-15'],84:['table-16'],85:['table-17'],86:['table-18'],
88:['figure-11'],89:['table-19'],92:['figure-12','figure-13']}
assert {item for items in AFTER.values() for item in items if not item.startswith('eq')}==set(media_render)

sections=OrderedDict((k,[]) for k in ['abstract']+[x['id'] for x in data['headings']])
coverage=[]
for p in valid:
    num=int(p['id'][1:]); zh,summary=T[num]; page=locate(p['en'])
    # Page continuation fragments need the preceding paragraph for location.
    if not page and num in [26,29,30,31,71]:
        page={26:5,29:5,30:5,31:6,71:19}[num]
    locator=f"{p['id']} · "+(f'PDF p.{page}' if page else '同版 arXiv 段落定位')
    original_html=original(p)
    sub=f'<span class="subheading">{esc(p["heading"])}</span>' if p['heading'] and p['heading']!='Abstract' else ''
    row=f'''<article class="paragraph-block" id="{p['id']}"><div class="pair"><div class="original" lang="en"><span class="locator"><a href="#{p['id']}">{locator}</a></span>{sub}{original_html}</div><div class="translation" lang="zh-CN"><span class="locator">对应译文 · {p['id']}</span><p>{esc(zh)}</p></div></div><aside class="paragraph-summary analysis"><b>本段总结</b><p>{esc(summary)}</p></aside></article>'''
    for item in AFTER.get(num,[]): row+=equation(int(item[2:])) if item.startswith('eq') else media_render[item]
    sections[p['section']].append(row)
    coverage.append({'id':p['id'],'source_id':p['source_id'],'section':p['section'],'pdf_page':page,'english':p['en'],'chinese':zh,'summary':summary})

refs=[]
for ref in src.select('.ltx_bibitem'):
    ident=ref.get('id'); markup=clean_markup(str(ref)).replace('<li>','<div>').replace('</li>','</div>')
    refs.append(f'<div class="reference-entry" id="{esc(ident)}">{markup}</div>')
bibliography='<details class="bibliography" open><summary>完整参考文献 · 83 条 · 保留原始书目语言</summary><p class="table-key">文献编号与可点击引用沿用同版 arXiv HTML；PDF 的少数书目编号顺序可能不同。作者、题名、期刊与链接保留原语种，便于检索。</p>'+''.join(refs)+'</details>'
sections['bib'].insert(0,bibliography)
en_head={'abstract':'Abstract',**{x['id']:x['en'] for x in data['headings']}}
bodies=[]
for sid,rows in sections.items():
    if not rows: continue
    bodies.append(f'<section id="{sid}" class="paper-section"><header class="section-heading"><div><p>{esc(en_head[sid])}</p><h2>{esc(HEADINGS[sid])}</h2></div><a href="#{sid}" aria-label="本节链接">#</a></header><div class="column-labels"><span>ENGLISH ORIGINAL</span><span>中文逐段翻译</span></div>'+''.join(rows)+'</section>')
nav=''.join(f'<a href="#{sid}">{esc(HEADINGS[sid])}</a>' for sid,rows in sections.items() if rows)
nav+='<a href="#visual-index">图表索引 · 13 图 / 19 表</a>'
visual_index='<section id="visual-index" class="paper-section"><header class="section-heading"><div><p>Visual index</p><h2>全部图表索引</h2></div></header><div class="visual-links">'+''.join(f'<a href="#{m["kind"]}-{m["n"]}">{"图" if m["kind"]=="figure" else "表"} {m["n"]} <small>PDF p.{source_media[(m["kind"],m["n"])]["page"]}</small></a>' for m in MEDIA)+'</div></section>'
css=(ROOT.parent/'tools/style.css').read_text(encoding='utf-8')+(ROOT/'reader-extra.css').read_text(encoding='utf-8')
css+=(ROOT/'reader-tools.css').read_text(encoding='utf-8')
math_css=(ROOT/'assets/math/katex.min.css').read_text(encoding='utf-8')
math_css=re.sub(r'url\(fonts/([^)]+)\) format\("woff2"\)',lambda m:'url("'+BASE+'assets/math/fonts/'+m[1]+'") format("woff2"),url("assets/math/fonts/'+m[1]+'") format("woff2")',math_css)
css+=math_css+(ROOT/'chat-format.css').read_text(encoding='utf-8')
js=(ROOT.parent/'tools/reader.js').read_text(encoding='utf-8')
js=js.replace("document.querySelector(a.getAttribute('href')).hidden", "document.getElementById(a.hash.slice(1)).hidden")
js+='''
document.querySelectorAll('a[href^="#"]').forEach(a=>a.addEventListener('click',()=>{const el=document.getElementById(decodeURIComponent(a.hash.slice(1)));if(!el)return;const section=el.closest('.paper-section');if(section&&section.hidden){search.value='';search.dispatchEvent(new Event('input'));}for(let parent=el.parentElement;parent;parent=parent.parentElement){if(parent.tagName==='DETAILS')parent.open=true;}}));
'''
page=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><meta name="description" content="Code Any Shape 26 页双语精读：英文原文、逐段中文翻译与总结、13 图 19 表详解、正文及附录 A–K。"><title>Code Any Shape · Literature Reading</title><style>{css}</style></head><body><div class="progress" aria-hidden="true"><i id="progress"></i></div><aside class="sidebar"><a class="brand" href="../index.html">LITERATURE<br><strong>READING <span>/ CAS</span></strong></a><p class="sidebar-note">Code Any Shape · 双语精读</p><label class="search-label" for="search">搜索原文、译文、总结与图表</label><input id="search" type="search" placeholder="例如：reward、泛化、Chamfer"><p id="search-status" aria-live="polite"></p><nav aria-label="论文目录">{nav}</nav><div class="side-links"><a href="{REPO}/tree/main/code-any-shape">GitHub ↗</a><a href="{BASE}source/paper.pdf">论文 PDF ↗</a><a href="#top">顶部 ↑</a></div></aside><main id="top"><header class="hero"><div class="eyebrow">PAPER READER <span>arXiv:2612.11712v1 · 2026-12-07</span></div><h1>Code Any Shape<span>Feedforward 3D Program Generation<br>from a Single Image</span></h1><p class="subtitle">从单张图像前馈生成三维程序</p><p class="authors">Zehan Zheng · Wei Cao · Chenlong Wang · Xingrui Wang · Esther Xu Fei · Jianwen Xie · Yaoyao Liu · Jieneng Chen · Alan Yuille<br>Johns Hopkins University · University of Illinois Urbana-Champaign · Lambda · Stanford University</p><div class="hero-meta"><span>26 页用户提供的 PDF</span><span>正文与附录 A–K</span><span>93 段对照与独立总结</span><span>13 幅图 · 19 张表 · 5 个编号公式</span></div><div class="intro-note"><b>阅读说明</b><p>左栏英文，右栏中文；每段下方的绿色总结和图表后的蓝绿色解析是补充分析，不属于论文原文。英文按同版 arXiv HTML 整理以保留数学排版，图表由你提供的 PDF 高清裁剪。移除页眉页脚、合并断行，保留参考文献与完整图注；英文书目编号沿用 HTML，少数编号与 PDF 的排列有别。已依据 PDF 修复几处 HTML 将表引用误写为章节的情况。</p><p>图片、PDF 均以本仓库 GitHub Raw 为首选地址，本地保存同份素材供网络不可用时回退。样式、交互内嵌，公式用原生 MathML，无外部字体、统计或脚本依赖。</p></div><div class="toolbar"><button id="notes-toggle" aria-pressed="true">隐藏解读</button><button id="font-toggle" aria-pressed="false">大字号</button><button id="print">打印 / 存为 PDF</button><a href="https://dyfcalid.github.io/code-any-shape/">官方项目 ↗</a><a href="https://github.com/dyfcalid/code-any-shape">作者代码 ↗</a><span id="reading-position" aria-live="polite"></span></div><div class="overview analysis"><span>先抓住主线</span><p>单图 <em>→</em> 4B 视觉语言模型 <em>→</em> GeoFunc 程序 <em>→</em> Blender 三维几何<br>统一语言与大规模数据 <em>＋</em> SFT <em>＋</em> 执行与几何奖励 RL</p><small>主结果：80.7% 几何成功率。成本对比是另一个 20 项实验；方向校正会大幅缩小与网格生成器的差距。输入主要是固定视角的单物体灰度渲染，尚不等同于任意真实照片重建。</small></div></header>{''.join(bodies)}{visual_index}<footer><p>根据用户提供的 26 页 PDF 与同版 arXiv HTML 制作。原文、图表版权归原作者；译文与总结仅辅助阅读。数字均为论文报告，未重训或复现实验。</p><a href="{REPO}/tree/main/code-any-shape">源文件、素材与覆盖记录 · GitHub ↗</a></footer></main><dialog id="lightbox" aria-label="图表放大"><div class="lightbox-header"><p id="lightbox-title"></p><button id="close-lightbox" autofocus>关闭 ×</button></div><div class="lightbox-content"><img id="lightbox-image" alt=""></div></dialog><script>{js}</script></body></html>'''
tools_markup=(ROOT/'reader-tools.html').read_text(encoding='utf-8')
tools_js=(ROOT/'assets/math/katex.min.js').read_text(encoding='utf-8')+'\n'+(ROOT/'chat-format.js').read_text(encoding='utf-8')+'\n'+(ROOT/'reader-tools.js').read_text(encoding='utf-8')
page=page.replace('<button id="print">','<button id="marks-open" type="button">黄色标记 (0)</button><button id="ai-open" type="button">AI 问答</button><button id="print">',1)
page=page.replace('</body>',tools_markup+'<script>'+tools_js+'</script></body>',1)
(ROOT/'index.html').write_text(page,encoding='utf-8')
(ROOT/'source/coverage.json').write_text(json.dumps(coverage,ensure_ascii=False,indent=2),encoding='utf-8')
manifest=json.loads((ROOT/'source/manifest.json').read_text(encoding='utf-8'))
manifest.update(status='complete',paragraph_count=len(valid),translated_paragraph_count=len(coverage),sections=len(bodies),figures=13,tables=19,equations=5,references=len(refs),media=media_manifest,source_html_url='https://arxiv.org/html/2612.11712v1',source_html_corrections=CORRECTIONS)
(ROOT/'source/manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in manifest.items() if k not in ['media','requirements']},ensure_ascii=False,indent=2))

# COLLECTION_READER_HOOK: keep the shared assistant on every rebuild.
import runpy as _reader_runpy
_reader_runpy.run_path(str(Path(__file__).resolve().parents[1]/'tools/reader_enhancements.py'))['apply_reader'](Path(__file__).resolve().parent)
