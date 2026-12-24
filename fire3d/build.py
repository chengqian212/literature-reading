"""Build the version-pinned bilingual explanatory reader from authored content."""
from pathlib import Path
from html import escape as E
import json, hashlib, re, sys
import fitz
from bs4 import BeautifulSoup
from media import MEDIA

ROOT=Path(__file__).resolve().parent
BASE='https://raw.githubusercontent.com/chengqian212/literature-reading/main/fire3d/'
PAPER='https://arxiv.org/html/2609.08848v3'
PDF='https://arxiv.org/pdf/2609.08848v3'
assets=ROOT/'assets'; assets.mkdir(exist_ok=True)
doc=fitz.open(ROOT/'source/fire3d-v3.pdf')
source=json.loads((ROOT/'source/structure.json').read_text(encoding='utf-8'))
paras=source['paragraphs']
content={}
for line in (ROOT/'content.tsv').read_text(encoding='utf-8').splitlines():
    if not line or line.startswith('#'): continue
    idx,en,zh,note=line.split('|')
    content[int(idx)]=(en,zh,note)
assert set(content)==set(range(1,82))-{6}, 'Paragraph coverage mismatch'

groups=[
('intro','01 · Introduction','研究问题与贡献',[1,2,3,4,5,7,8,9],['F1','T1']),
('related','02 · Related work','相关工作与方法定位',[10,11],[]),
('overview','03 · Method overview','网络主线',[12,13],['F2']),
('latent','3.1 · Compact representation','256 KiB 的物体表示',[14,15,16],['F3']),
('perception','3.2 · Perception','三维实例感知',[17,18,19,20],[]),
('generation','3.3 · Reconstruction','级联生成与场景装配',[21,22,23],[]),
('training','3.4–3.5 · Training & inference','训练、筛选与批量导出',[24,25,26],[]),
('setup','4.1–4.2 · Experimental setup','数据、协议与基线',[27,28,29,30,31,32],[]),
('results','4.3 · Video results','视频感知与重建证据',[33,34],['T2','F4','T3','F5','F6','F8']),
('single','4.3 · Single-image results','单张图像的重建',[35],['T4','F7']),
('applications','4.4 · Applications','交互应用演示',[36,37,38],['F9']),
('limitations','05–06 · Scope & disclosure','结论、边界与披露',[39,40,41],[]),
('real','A · More real-world results','附录：真实场景与评估细则',[42,43,44,45,46],['TA1','FA1','FA2','TA2','FA3','FA4','FA5','FA6']),
('robustness','A · Sensitivity & robustness','附录：输入误差与漏检分析',[47,48,49],['TA3','TA4','TA5','TA6','FA7']),
('baselines','A · System comparisons','附录：优化、检索与组合基线',[50,51,52,53],['TA7','FA8','TA8','FA9','TA9','FA10','TA10','FA11']),
('agent','A · Agentic reconstruction','附录：代码智能体与混合重建',[54,55],['TA11','FA12']),
('compression','A · Compression evidence','附录：压缩代价与生成质量',[56,57,58,59],['TA12','TA13']),
('runtime','A · Runtime','附录：一分钟的完整计时',[60],['TA14']),
('detail','A · Fine detail & failure','附录：细节损失与失败模式',[61,62],['TA15','FA13']),
('data','B.1 · Data preparation','附录：数据准备与渲染',[63,64],[]),
('augmentation','B.2 · Augmentation','附录：几何和外观增强',[65,66,67,68],['FA14','FA15']),
('vae','B.3.1 · Hierarchical VAEs','附录：两级 VAE 架构',[69,70,71],['TA16','TA17']),
('batch','B.3.2 · Batched decoding','附录：批量解码的工程实现',[72,73,74,75],[]),
('architecture','B.4 · Architecture','附录：感知与流模型规格',[76,77,78,79],['TA18','TA19']),
('hyperparameters','B.5 · Training details','附录：训练与权重选择',[80,81],['TA20']),
]

manifest={'paper':{'title':'FIRE3D: Feed-forward Interactive 3D Scene Reconstruction Within A Minute','arxiv':'2609.08848v3','revised':'2026-11-20','authors':['Hongchi Xia','Tianhang Cheng','Wei-Chiu Ma','Shenlong Wang'],'url':PAPER,'pdf':PDF,'pdf_sha256':hashlib.sha256((ROOT/'source/fire3d-v3.pdf').read_bytes()).hexdigest(),'pages':len(doc),'license':'arXiv perpetual non-exclusive license; authors retain rights'},'reader':{'type':'authored English explanatory paraphrases with corresponding Chinese translations and editorial summaries; not a full-text reproduction or verbatim translation','source_paragraphs':len(content),'abstract_cards':1,'figures':24,'tables':24,'excluded_duplicate':'S1.p6 is a container repeating its three child contribution paragraphs; p1 is an empty layout paragraph','bibliography':'Linked to original, not translated as research prose','experiments_reproduced':False},'paragraphs':[],'media':[]}

def pair(i):
    en,zh,note=content[i]; pid=paras[i]['id']
    manifest['paragraphs'].append({'source_id':pid,'reader_id':f'p-{i}','section':next(g[0] for g in groups if i in g[3])})
    return f'''<article class="paragraph" id="p-{i}"><div class="pair"><div class="original" lang="en"><a class="locator" href="{PAPER}#{pid}" target="_blank" rel="noopener">{E(pid)} · English paraphrase ↗</a><p>{E(en)}</p></div><div class="translation" lang="zh-CN"><p>{E(zh)}</p></div></div><aside class="paragraph-summary analysis"><b>本段总结</b> {E(note)}</aside></article>'''

def media(k):
    page,x0,y0,x1,y1,title,guide,boundary=MEDIA[k]
    path=assets/(k+'.png')
    doc[page-1].get_pixmap(matrix=fitz.Matrix(4,4),clip=fitz.Rect(x0,y0,x1,y1)).save(path)
    url=BASE+'assets/'+k+'.png'; local='assets/'+k+'.png'
    label=('图 '+k[1:] if k.startswith('F') else '表 '+k[1:])
    manifest['media'].append({'id':k,'label':label,'page':page,'crop':[x0,y0,x1,y1],'file':local,'url':url,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    return f'''<figure id="{k}"><div class="figure-title"><span>{label} · {E(title)}</span><button class="zoom" data-src="{url}" data-local="{local}" data-alt="{label} · {E(title)}" type="button">放大查看</button></div><button class="image-button" data-zoom="{k}" aria-label="放大{label}" type="button"><img src="{url}" data-local="{local}" onerror="this.onerror=null;this.src=this.dataset.local" width="{round((x1-x0)*4)}" height="{round((y1-y0)*4)}" loading="lazy" alt="{label}：{E(title)}，论文第 {page} 页原始图表裁切"></button><figcaption>原始图表 · FIRE3D v3 · <a href="{PDF}#page={page}" target="_blank" rel="noopener">PDF 第 {page} 页 ↗</a> · <a href="https://github.com/chengqian212/literature-reading/blob/main/fire3d/{local}" target="_blank" rel="noopener">GitHub 素材 ↗</a></figcaption><div class="figure-notes analysis"><p><b>{'读图：方向、图例与对照' if k.startswith('F') else '读表：指标、条件与数值'}</b>{E(guide)}</p><p><b>它说明了什么，以及边界</b>{E(boundary)}</p></div></figure>'''

extras={
'latent':'''<div class="deep-note analysis"><h3>把 256 KiB 算清楚</h3><p class="equation">2 × 8³ × 64 × 4 bytes = 262,144 bytes = 256 KiB</p><p>两个分支分别是形状与材质，float32 每个标量四字节。单分支原始容量为 32³×32，新容量为 8³×64，所以比值为 32。这个估算不包含稀疏坐标、结构潜变量和最终网格纹理文件。</p></div>''',
'perception':'''<div class="deep-note analysis"><h3>公式 1：感知到底输出什么</h3><p class="equation">f<sub>percept</sub>(P) → {有效性 v̂ᵏ，实例变换 π̂ᵏ，点掩码 m̂ᵏ}，k = 1…384</p><p>P 是合并多视角的三维特征点云。v̂ 决定保留哪个候选，m̂ 划分物体点，π̂ 携带位置、旋转和尺度。位姿中的六自由度不包含尺度；完整装配仍需尺度或物体范围参数。</p></div>''',
'generation':'''<div class="deep-note analysis"><h3>公式 2：从局部观测到完整物体</h3><p class="equation">{规范化实例点云 P̂ᵏ} → f<sub>recon</sub> → {形状潜变量 yᵏ<sub>shape</sub>，材质潜变量 yᵏ<sub>mat</sub>}</p><p>附录进一步给出结构→形状→材质三个流模型。实例点云只是已看到的部分；看不到的背面由学习到的生成先验补全。最后按 π̂ 的逆向坐标关系将规范网格放回场景，因此错误实例、位姿或尺度都会传到输出。</p></div>''',
'agent':'''<div class="deep-note analysis"><h3>与你的毕设的连接 · 读者推断</h3><p>可以把前馈重建当作场景初稿：快速获得实例、布局和复杂有机网格，再由代码智能体用测量点云重建桌柜等规则物体。最小验证应固定输入、智能体工具与时间预算，同时报告覆盖率、匹配几何、代码可编辑性及总耗时，避免只精修少数物体导致几何分数看似更高。本阅读页未运行该实验。</p></div>''',
'runtime':'''<div class="deep-note analysis"><h3>按论文均值估算等待时间</h3><label for="instance-count">实例数（包含背景）：<strong id="instance-value">12</strong></label><input id="instance-count" type="range" min="1" max="32" value="12"><p id="time-result" role="status" aria-live="polite"></p><p>计算式：纹理 N×4.783+1.05 秒；纯几何 N×1.844+1.05 秒。滑块只是均值线性估算，跨批次、不同硬件和更大场景的真实时间会变化，不是新增实测结果。</p></div>''',
}

css=(ROOT.parent/'tools/style.css').read_text(encoding='utf-8')+'''
.paragraph-summary{font-size:17px;line-height:1.9;background:#f2f6ef;border-left:3px solid #9ab88d;padding:12px 17px;margin:0 0 20px;color:#334d35}.paragraph-summary b{color:#315d36;margin-right:10px}.translation{padding-top:29.5px}.equation{font-family:Georgia,serif;font-size:20px!important;overflow-wrap:anywhere;padding:12px;background:white;border-radius:4px}#instance-count{display:block;width:100%;margin:20px 0}.media-index{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0}.media-index a{background:#f0f5ef;padding:4px 10px;font-size:14px;border-radius:4px}.facts{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:28px 0}.facts div{border:1px solid var(--line);padding:18px;border-radius:7px}.facts strong{display:block;font-size:27px;color:var(--accent)}.facts small{font-size:14px}.claims{font-size:16px;line-height:1.85}.claims td{white-space:normal;min-width:160px;vertical-align:top}a.locator{display:block}.section-heading h2{font-size:27px}nav .small-link{font-size:13px}figure .image-button img{height:auto}.skip{position:absolute;left:-9999px}.skip:focus{position:fixed;left:20px;top:20px;background:white;padding:12px;z-index:99}.hero h1{font-size:64px}.original,.translation{text-wrap:pretty}.label-paraphrase{color:#7c5c26;background:#fbf5e9;padding:12px 16px;border-radius:5px;font-size:16px}.figure-notes p{font-size:18px}section{scroll-margin-top:20px} @media(max-width:760px){.facts{grid-template-columns:repeat(2,1fr)}.translation{padding-top:20px}.hero h1{font-size:47px}.paragraph-summary{font-size:16px}.column-labels:after{content:'每段先英文释义后中文'}.translation:before{content:'中文对应释义'}.figure-notes p{font-size:17px}}@media print{.paragraph-summary{font-size:11px}.facts{grid-template-columns:repeat(4,1fr)}.translation{padding-top:24px}.hero h1{font-size:36px}#instance-count{display:none}.figure-notes p{font-size:11px}}
'''
nav='<a href="#start">先读 · 三分钟看懂</a>'+''.join(f'<a href="#{g[0]}">{E(g[2])}</a>' for g in groups)+'<a href="#verdict">主张与证据</a><a href="#sources">来源与覆盖说明</a>'
abstract='FIRE3D reconstructs separate textured scene objects from an image or video. It estimates geometry, parses instances, and generates missing object surfaces in batches; the reported complete pipeline handles twelve textured instances in under a minute.'
abstract_zh='FIRE3D 从图像或视频中重建彼此独立的带纹理场景物体。它先估计几何，再解析实例，并批量生成物体的缺失表面；论文报告完整流程可在一分钟内处理 12 个带纹理实例。'
body=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><meta name="description" content="FIRE3D v3 双语精读：英文逐段释义、中文对应、80 段总结、24 幅图与 24 张表解析。"><title>FIRE3D · 双语论文精读</title><style>{css}</style></head><body><a class="skip" href="#start">跳到阅读正文</a><div class="progress"><i id="progress"></i></div><aside class="sidebar"><a class="brand" href="../index.html">LITERATURE READING<br><strong>FIRE3D <span>双语精读</span></strong></a><p class="sidebar-note">v3 · 2026-11-20<br>英文释义 / 中文对应 / 逐段总结</p><label class="search-label" for="search">搜索内容或图表编号</label><input id="search" type="search" placeholder="例如：Pi3X、智能体、256"><p id="search-status" role="status"></p><nav aria-label="阅读目录">{nav}</nav><div class="side-links"><a href="{PAPER}" target="_blank" rel="noopener">论文原文 ↗</a><a href="https://github.com/chengqian212/literature-reading/tree/main/fire3d" target="_blank" rel="noopener">GitHub ↗</a></div></aside><main><header class="hero"><p class="eyebrow">RECONSTRUCT · DECOMPOSE · INTERACT <span>ARXIV 2609.08848v3</span></p><h1>FIRE3D<span>Feed-forward Interactive 3D Scene Reconstruction Within A Minute</span></h1><p class="subtitle">一分钟内完成前馈交互式 3D 场景重建</p><p class="authors">Hongchi Xia · Tianhang Cheng · Wei-Chiu Ma · Shenlong Wang<br>University of Illinois Urbana-Champaign · Cornell University</p><div class="hero-meta"><span>80 个正文及附录段落</span><span>24 幅原始图 · 24 张原始表</span><span>逐段总结 · 图例与指标解析</span></div><div class="toolbar"><button id="font-toggle" aria-pressed="false">大字号</button><button id="notes-toggle" aria-pressed="true">隐藏解读</button><button id="print">打印 / 保存 PDF</button><span id="reading-position"></span></div><p class="label-paraphrase">阅读说明：左侧是按原文段落定位撰写的英文释义，右侧是该释义的中文对应；不是论文全文逐字转载或全文直译。绿色总结、公式讲解和图表解析为阅读辅助。原文逐段入口保留在英文栏上方。</p></header><section id="start" class="paper-section"><div class="section-heading"><div><p>START HERE</p><h2>三分钟建立心智模型</h2></div></div><div class="overview"><span>核心问题 → 方法 → 输出</span><p>拍一段房间视频，先估计深度和相机运动，再识别每个物体，把局部点云补成完整带纹理网格，最后按预测位姿装回房间。</p><small>例如：桌子、椅子和盆栽各是一个独立资产，墙地面等结构作为一个背景资产。你能单独移动椅子；其真实关节与物理参数并未因此自动得到保证。</small></div><div class="facts"><div><strong>58.4 s</strong><small>12 实例，含背景与预处理</small></div><div><strong>32×</strong><small>名义潜特征容量压缩</small></div><div><strong>16</strong><small>80 GB A100 推理并发上限</small></div><div><strong>256 KiB</strong><small>两份 float32 特征网格</small></div></div><div class="column-labels"><span>ENGLISH · EXPLANATORY PARAPHRASE</span><span>中文 · 对应翻译</span></div><article class="paragraph"><div class="pair"><div class="original" lang="en"><a class="locator" href="{PAPER}#abstract" target="_blank" rel="noopener">Abstract · English paraphrase ↗</a><p>{abstract}</p></div><div class="translation"><p>{abstract_zh}</p></div></div><aside class="paragraph-summary analysis"><b>摘要总结</b> 核心价值是将快速三维感知与物体完整生成打通；速度和质量必须连同输入条件、实例数量及导出阶段一起判断。</aside></article><div class="deep-note analysis"><h3>建议阅读路径</h3><p>先看图 2、图 3 和表 A14 理解方法与速度，再看表 2、表 3 判断质量，最后看图 A12 与表 A11 了解生成式重建如何与代码智能体协作。每个原文内容段落后都有单独总结；图表在对应主题旁展开。</p></div><div class="media-index">'''
for k in MEDIA:
    label=('图 '+k[1:] if k[0]=='F' else '表 '+k[1:])
    body+=f'<a href="#{k}">{label}</a>'
body+='</div></section>'
for sid,en,title,indices,keys in groups:
    body+=f'<section id="{sid}" class="paper-section"><div class="section-heading"><div><p>{E(en)}</p><h2>{E(title)}</h2></div><a href="#start" aria-label="返回导读">↑</a></div><div class="column-labels"><span>ENGLISH · PARAPHRASE</span><span>中文 · 对应翻译</span></div>'
    body+=''.join(pair(i) for i in indices)
    body+=extras.get(sid,'')
    body+=''.join(media(k) for k in keys)+'</section>'

claims=[
('自动解析并生成独立资产','§3；图 2、图 6；表 2、表 A10','实验支持该流程；性能依赖输入几何与实例恢复，仍会漏检小物体。'),
('12 个纹理实例可在一分钟内完成','§4.2；表 A14；附录 Runtime Analysis','特定 60 帧设置支持，包含背景、Pi3X、特征与导出；不是所有硬件或任意规模保证。'),
('压缩适合场景级并行生成','图 3；表 A12、A13、A15','自编码及等流训练预算支持；有毫米级细节损失，且总速度也依赖批处理与导出工程。'),
('检测与重建效果有竞争力','表 2、3、4；表 A1、A2、A7、A8','按数据集和指标成立；AEO mIoU、真实 ShapeR 几何、HoloScene 外观等存在反向结果。'),
('适用于游戏和机器人流程','图 9；§4.4；§5','有工作流兼容演示；物理稳定、可关节化、重打光和 sim-to-real 未获系统验证。'),
('可与程序化智能体互补','表 A11；图 A12','四场景支持更快获得较完整初稿与后续精修；匹配几何和覆盖率应联合报告。'),
]
body+='''<section id="verdict" class="paper-section"><div class="section-heading"><div><p>EVIDENCE & LIMITS</p><h2>主张、证据与判断</h2></div></div><div class="data-table"><table class="claims"><thead><tr><th>主张</th><th>原文证据</th><th>阅读判断</th></tr></thead><tbody>'''
body+=''.join('<tr>'+''.join('<td>'+E(x)+'</td>' for x in row)+'</tr>' for row in claims)
body+='''</tbody></table></div><div class="deep-note analysis"><h3>复现或后续验证的最小路径</h3><p>固定 v3、同一 60 帧输入、同一几何预处理与输出分辨率；分别记录感知、采样解码、网格处理、UV 和烘焙时间。先验证十二实例的完整导出，再用 GT/Infer 区分生成与感知误差。若研究代码精修，固定智能体预算，比较空场景初始化和 FIRE3D 初始化，并同时计入实例覆盖、匹配几何和总成本。此页面完成的是原文核对与阅读整理，没有重跑模型，也没有实测论文速度。</p></div></section>'''

body+=f'''<section id="sources" class="paper-section"><div class="section-heading"><div><p>SOURCES & COVERAGE</p><h2>来源、覆盖与素材归属</h2></div></div><p>采用 <a href="https://arxiv.org/abs/2609.08848v3">arXiv:2609.08848v3</a>（2026-11-20 修订，31 页），覆盖正文与附录 B.5 共 80 个非重复内容段落，并提供独立摘要释义。贡献列表的重复父容器不再另计；空布局段落不计。致谢和 AI 披露已覆盖。<a href="{PAPER}#bib">完整参考文献在原文阅读 ↗</a>，条目不作为研究内容段落翻译。</p><p>图 1–9、图 A1–A15、表 1–4、表 A1–A20 共 48 项，均从版本固定的 PDF 中按坐标裁切，以解析为目的保留原始标记；图表著作权属于论文作者及相应权利人。图表下载地址统一使用本 GitHub 仓库的 raw 链接；远程加载失败时，自动读取同文件夹本地副本。原始 PDF 和抓取缓存仅保留在本地，仓库发布分析、裁切素材及来源清单。</p><p>中文对应的是左栏英文释义，不能作为论文全文直译引用。正式引用、复现与数值核对请回到原文；辅助解读与推断已显式标识。</p><div class="media-index"><a href="https://xiahongchi.github.io/Fire3D/" target="_blank" rel="noopener">作者项目页 ↗</a><a href="{PDF}" target="_blank" rel="noopener">官方 PDF ↗</a><a href="https://github.com/chengqian212/literature-reading/tree/main/fire3d" target="_blank" rel="noopener">本阅读页素材与构建代码 ↗</a><a href="{BASE}source/manifest.json" target="_blank" rel="noopener">版本、段落与图表清单 ↗</a></div></section><footer><p>FIRE3D 双语阅读辅助 · 英文释义 / 中文对应 / 独立解读 · 原始图表归论文作者所有。</p><a href="../index.html">← 返回文献阅读合集</a></footer></main><dialog id="lightbox"><div class="lightbox-header"><p id="lightbox-title"></p><button id="close-lightbox">关闭（Esc）</button></div><div class="lightbox-content"><img id="lightbox-image" alt="" src="data:," /></div></dialog>'''
js=(ROOT.parent/'tools/reader.js').read_text(encoding='utf-8')
js+='''
const slider=document.querySelector('#instance-count');
function estimate(){const n=Number(slider.value);document.querySelector('#instance-value').textContent=n;const t=n*4.783+1.05,g=n*1.844+1.05;document.querySelector('#time-result').textContent=`纹理约 ${t.toFixed(2)} 秒 · 纯几何约 ${g.toFixed(2)} 秒。${n<=12?'位于论文带纹理一分钟的实例范围内。':'超出论文带纹理一分钟的实例范围；这是均值外推。'}`;}
slider.addEventListener('input',estimate);estimate();
document.querySelectorAll('.media-index a[href^="#"]').forEach(a=>a.addEventListener('click',()=>{if(search.value){search.value='';search.dispatchEvent(new Event('input'));}}));
'''
body+='<script>'+js+'</script></body></html>'
body=body.replace('alt="" src="data:,"','alt=""')
body=body.replace('#abstract"','#abstract1"')
(ROOT/'index.html').write_text(body,encoding='utf-8')
(ROOT/'source/manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
assert len(manifest['media'])==48
assert len(manifest['paragraphs'])==80
print(json.dumps({'paragraphs':len(content),'media':len(manifest['media']),'html_bytes':len(body.encode()),'output':str(ROOT/'index.html')},ensure_ascii=False))

# Add this reader without rewriting any other collection entries.
landing=ROOT.parent/'index.html'
home=landing.read_text(encoding='utf-8')
if 'href="fire3d/index.html"' not in home:
    card='''<a class="paper-card" href="fire3d/index.html"><span class="eyebrow">FIRE3D / ARXIV v3 / INTERACTIVE SCENE RECONSTRUCTION</span><h2>FIRE3D <span>↗</span></h2><p>Feed-forward Interactive 3D Scene Reconstruction Within A Minute</p><p class="subtitle">一分钟内完成前馈交互式 3D 场景重建</p><div class="hero-meta"><span>80 段英文释义 / 中文对应 / 总结</span><span>24 幅图 · 24 张表</span><span>压缩表示、批量生成与智能体精修解析</span></div><strong>进入阅读 →</strong></a>'''
    home=home.replace('<footer>',card+'<footer>',1)
    landing.write_text(home,encoding='utf-8')

# COLLECTION_READER_HOOK: keep the shared assistant on every rebuild.
import runpy as _reader_runpy
_reader_runpy.run_path(str(Path(__file__).resolve().parents[1]/'tools/reader_enhancements.py'))['apply_reader'](Path(__file__).resolve().parent)
