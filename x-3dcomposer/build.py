from pathlib import Path
import html, json, re, hashlib
from content import SECTIONS, MEDIA, TABLE_NOTES

ROOT=Path(__file__).resolve().parent
REPO='https://github.com/chengqian212/literature-reading'
BASE='https://raw.githubusercontent.com/chengqian212/literature-reading/main/x-3dcomposer/'
SOURCE='https://arxiv.org/html/2611.32491v1'
items=json.loads((ROOT/'source/media.json').read_text(encoding='utf-8'))
lookup={x['id']:x for x in items}
esc=lambda t:html.escape(str(t),quote=True)
def src_link(fragment):
    return SOURCE+('#'+fragment if fragment else '')

def media(ident):
    item=lookup[ident]
    if item['images']:
        title,_,notes=MEDIA[ident]
        imgs=''
        for n,name in enumerate(item['images']):
            image_url=BASE+'assets/'+name
            imgs+=f'<div class="figure-title"><span>{esc(title)}{(" · 面板 "+str(n+1)) if len(item["images"])>1 else ""}</span><button class="zoom" data-src="{image_url}" data-alt="{esc(title)}">放大原图 ↗</button></div><button class="image-button" data-image="{image_url}" data-alt="{esc(title)}" aria-label="放大{esc(title)}"><img src="{image_url}" alt="{esc(title)}" loading="lazy" decoding="async"></button>'
        return f'<figure id="{ident}">{imgs}<figcaption>原图：Qiu &amp; Wu, X-3DComposer · <a href="{src_link(ident)}" target="_blank" rel="noreferrer">查看论文定位 ↗</a></figcaption><div class="figure-notes analysis">'+''.join(f'<p><b>{esc(k)}</b>{esc(v)}</p>' for k,v in notes)+'</div></figure>'
    title,note=TABLE_NOTES[ident]
    rows=''
    for i,row in enumerate(item['rows']):
        cells=''
        for c in row:
            text=c['text'].replace('\\downarrow','↓').replace('\\uparrow','↑').replace('\\dagger','†')
            text=re.sub(r'\\(?:\{|\})','',text)
            tag='th' if i<2 else 'td'
            cells+=f'<{tag} colspan="{int(c["colspan"])}" rowspan="{int(c["rowspan"])}">'+(f'<b>{esc(text)}</b>' if c['bold'] else esc(text))+f'</{tag}>'
        rows+='<tr>'+cells+'</tr>'
    return f'<figure id="{ident}" class="table-figure"><div class="figure-title">{esc(title)}</div><div class="data-table" tabindex="0" role="region" aria-label="{esc(title)}，可横向滚动"><table><caption class="sr-only">{esc(title)}</caption><tbody>{rows}</tbody></table></div><div class="figure-notes analysis"><p><b>读表重点</b>{esc(note)}</p></div><figcaption>数值与行列据论文整理；CD × 10³，F-score 为 %。<a href="{src_link(ident)}" target="_blank" rel="noreferrer">核对原表 ↗</a></figcaption></figure>'

sections=[]
for ident,title,loc,paras,figs in SECTIONS:
    body=''
    for i,(en,zh,summary) in enumerate(paras,1):
        body+=f'<article class="paragraph" id="{ident}-p{i}"><div class="pair"><div class="original" lang="en"><span class="locator">{esc(loc)} · 解读 {i:02d}</span><p>{esc(en)}</p></div><div class="translation" lang="zh-CN"><p>{esc(zh)}</p></div></div><aside class="paragraph-summary analysis"><b>本段总结</b><p>{esc(summary)}</p></aside></article>'
    body+=''.join(media(f) for f in figs)
    sections.append(f'<section class="paper-section" id="{ident}"><header class="section-heading"><div><p>{esc(loc)}</p><h2>{esc(title)}</h2></div><a href="#{ident}" aria-label="本节链接">#</a></header><div class="column-labels"><span>ENGLISH EXPLANATION</span><span>中文翻译</span></div>{body}</section>')

css=(ROOT.parent/'tools/style.css').read_text(encoding='utf-8')
css+='''
.paragraph-summary{background:#eff5f0;border-left:3px solid #4c866b;padding:12px 18px;margin:0 0 25px;display:flex;gap:18px;font-size:17px;line-height:1.8}.paragraph-summary b{white-space:nowrap;color:#175c42;font-size:14px;padding-top:3px}.paragraph-summary p{margin:0}.paragraph .pair{border-bottom:0;margin-bottom:0}.source-notice{background:#fff9eb;border:1px solid #e9d4a3;border-radius:8px;padding:18px 22px;color:#634e28;margin:26px 0;font-size:17px;line-height:1.9}.source-notice p{margin:5px 0}.data-table{overflow-x:auto;padding:10px 15px}table{border-collapse:collapse;min-width:760px;width:100%;font-size:15px;font-variant-numeric:tabular-nums}th,td{padding:9px 11px;text-align:right;border-bottom:1px solid #dde5df;white-space:nowrap}th{background:#eff5f0}td:first-child{text-align:left}tr:hover{background:#f5f8f4}.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0)}.lightbox-content img{max-width:100%;height:auto}.lightbox-content.zoom-native img{max-width:none}.lightbox-header{gap:8px;flex-wrap:wrap}.lightbox-header p{flex:1}.source-links{display:flex;flex-wrap:wrap;gap:12px;font-size:16px}.reading-note{font-size:16px;line-height:1.9;color:#48594e}.image-button img{min-height:40px}.load-warning{padding:20px;color:#714a18;background:#fff7e5}.table-figure{break-inside:auto}@media(max-width:760px){.paragraph-summary{font-size:16px;display:block}.paragraph-summary b{display:block}.source-notice{font-size:16px}.original,.translation{overflow-wrap:anywhere}.paper-section{overflow:hidden}}@media print{.paragraph-summary{background:#f5f5f5;break-inside:avoid}.source-notice{display:block}table{font-size:8px;min-width:0}td,th{padding:3px;white-space:normal}.data-table{overflow:visible}.table-figure{break-inside:auto}}
'''
nav=''.join(f'<a href="#{i}">{esc(t)}</a>' for i,t,*_ in SECTIONS)
js=(ROOT.parent/'tools/reader.js').read_text(encoding='utf-8')
js=js.replace("zoomImage.onerror=()=>{zoomImage.onerror=null;zoomImage.src=button.dataset.local;};", "zoomImage.onerror=()=>{document.querySelector('#lightbox-title').textContent='图片暂未加载，请检查网络后重试';};")
js+='''
document.querySelectorAll('[data-image]').forEach(b=>b.addEventListener('click',()=>{document.querySelector('#lightbox-title').textContent=b.dataset.alt;zoomImage.src=b.dataset.image;zoomImage.alt=b.dataset.alt;dialog.showModal();}));
document.querySelector('#native-size').addEventListener('click',e=>{const n=document.querySelector('.lightbox-content').classList.toggle('zoom-native');e.currentTarget.textContent=n?'适应窗口':'原始尺寸';});
document.querySelectorAll('.image-button img').forEach(im=>im.addEventListener('error',()=>{if(!im.nextElementSibling){const p=document.createElement('p');p.className='load-warning';p.textContent='GitHub 原图暂未加载。请检查网络，或点击放大重试。';im.after(p);}}));
'''
count=sum(len(s[3]) for s in SECTIONS)
page=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><meta name="description" content="X-3DComposer 双语解读：英文解读与中文翻译逐段对照、每段总结、11 幅原图和 9 张数值表解析。"><title>X-3DComposer · 双语图解阅读</title><style>{css}</style></head><body><div class="progress" aria-hidden="true"><i id="progress"></i></div><aside class="sidebar"><a class="brand" href="../index.html">LITERATURE<br><strong>READING<span> / X-3D</span></strong></a><p class="sidebar-note">X-3DComposer · 双语图解</p><label class="search-label" for="search">搜索章节、英文或中文</label><input id="search" type="search" placeholder="例如：identity、尺度、失败"><p id="search-status" aria-live="polite"></p><nav aria-label="阅读目录">{nav}</nav><div class="side-links"><a href="{REPO}/tree/main/x-3dcomposer">GitHub 素材 ↗</a><a href="#top">回到顶部 ↑</a></div></aside><main id="top"><header class="hero"><div class="eyebrow">3D SCENE COMPOSITION <span>arXiv:2611.32491v1 · 2026-11-24</span></div><h1>X-3DComposer<span>Feed-Forward 3D Scene Composition<br>with Any Assets from Any Views</span></h1><p class="subtitle">从任意视角、使用任意来源资产的前馈式三维场景组合</p><p class="authors">Zidian Qiu · Ancong Wu / Sun Yat-sen University</p><div class="hero-meta"><span>{count} 段双语解读 · 每段总结</span><span>11 幅原图 · 9 张数值表</span><span>正文 + 附录 A–F 主题覆盖</span></div><div class="source-notice"><b>版本说明：双语解读版</b><p>左栏为独立撰写的英文解读，右栏为对应中文翻译；不是论文英文原文逐段重印。解读按论文主题重新组织，每段均附总结。图表保留原编号；文字注释为阅读者分析，所有实验数字来自论文，未实际复现。</p><p>论文公开版采用 arXiv 非独占分发许可。本页不镜像全文或 PDF。全文原文与逐段翻译版需用户在对话中提供 PDF 后补齐。</p></div><div class="source-links"><a href="https://arxiv.org/abs/2611.32491">论文信息 ↗</a><a href="{SOURCE}">英文全文 ↗</a><a href="https://arxiv.org/pdf/2611.32491">官方 PDF ↗</a><a href="{REPO}/tree/main/x-3dcomposer">素材与构建文件 ↗</a></div><div class="toolbar"><button id="notes-toggle" aria-pressed="true">隐藏解读</button><button id="font-toggle" aria-pressed="false">大字号</button><button id="print">打印 / 存为 PDF</button><span id="reading-position" aria-live="polite"></span></div><div class="overview analysis"><span>先抓住这条主线</span><p>场景图 + 实例掩码 + 资产渲染 <em>→</em> 多视图相机预测 <em>→</em> 闭式位姿读取 <em>→</em> 联合 9 自由度布局</p><small>固定资产几何，只预测如何摆放；掩码与资产需要输入，可选相机条件的质量会影响结果。</small></div></header>{''.join(sections)}<footer><p>原始论文与图表：Zidian Qiu、Ancong Wu, X-3DComposer, arXiv:2611.32491v1。图表仅用于逐项学术讲解，权利归原作者；此仓库不对其重新授权。</p><p>解读版制作日期：2026-12-21。英文与中文解释为独立编写；全量逐段原文对照尚未制作。所有嵌入图片使用本仓库 GitHub 原始文件链接，CSS 与脚本内嵌，无外部字体或脚本依赖。</p><a href="{SOURCE}">核对原论文 ↗</a></footer></main><dialog id="lightbox" aria-label="论文图片放大"><div class="lightbox-header"><p id="lightbox-title"></p><button id="native-size">原始尺寸</button><button id="close-lightbox" autofocus>关闭 ×</button></div><div class="lightbox-content"><img id="lightbox-image" alt=""></div></dialog><script>{js}</script></body></html>'''
(ROOT/'index.html').write_text(page,encoding='utf-8')
manifest={'title':'X-3DComposer: Feed-Forward 3D Scene Composition with Any Assets from Any Views','arxiv':'2611.32491v1','source':SOURCE,'reader_type':'independently authored English explanation with Chinese translation; not full paper translation','full_translation_pending':'User-provided PDF required','sections':len(SECTIONS),'bilingual_paragraphs':count,'paragraph_summaries':count,'figures':11,'images':12,'tables':9,'asset_base':BASE,'assets':[{'file':'assets/'+p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in sorted((ROOT/'assets').glob('*.png'))]}
(ROOT/'source/manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
home_path=ROOT.parent/'index.html'
home=home_path.read_text(encoding='utf-8')
if 'href="x-3dcomposer/index.html"' not in home:
    card='''<a class="paper-card" href="x-3dcomposer/index.html"><span class="eyebrow">02 / 3D SCENE COMPOSITION / arXiv:2611.32491</span><h2>X-3DComposer <span>↗</span></h2><p>Feed-Forward 3D Scene Composition with Any Assets from Any Views</p><p class="subtitle">从任意视角、使用任意来源资产的前馈式三维场景组合</p><div class="hero-meta"><span>53 段英文解读 / 中文翻译</span><span>11 幅原图 · 9 张数值表</span><span>每段总结 · 图表重点解析</span></div><p class="reading-note">当前为独立撰写的双语解读版；全文原文逐段对照待提供 PDF 后补齐。</p><strong>进入阅读 →</strong></a>'''
    home_path.write_text(home.replace('<footer>',card+'<footer>',1),encoding='utf-8')
print(json.dumps({k:v for k,v in manifest.items() if k!='assets'},ensure_ascii=False,indent=2))

# COLLECTION_READER_HOOK: keep the shared assistant on every rebuild.
import runpy as _reader_runpy
_reader_runpy.run_path(str(Path(__file__).resolve().parents[1]/'tools/reader_enhancements.py'))['apply_reader'](Path(__file__).resolve().parent)
