from pathlib import Path
import re, json, shutil, hashlib
import fitz
from bs4 import BeautifulSoup
from PIL import Image, ImageOps, ImageDraw

ROOT=Path(__file__).resolve().parent
PDF=ROOT.parent.parent/'Code Any Shape.pdf'
shutil.copy2(PDF,ROOT/'source/paper.pdf')
doc=fitz.open(PDF)
s=BeautifulSoup((ROOT/'source/arxiv.html').read_text(encoding='utf-8'),'html.parser')
a=s.select_one('article')
for n in a.select('annotation,.ltx_toc'): n.decompose()
records=[]; headings=[]; current='abstract'; sub='Abstract'
for e in a.descendants:
    if not getattr(e,'name',None): continue
    if e.name in ['h2','h3']:
        label=e.get_text(' ',strip=True)
        current=e.parent.get('id') or re.sub(r'\W+','-',label)
        headings.append({'id':current,'en':label})
        sub=''
    elif e.name in ['h4','h5']:
        sub=e.get_text(' ',strip=True)
    elif e.name=='p' and 'ltx_p' in e.get('class',[]):
        idx=len(records)+1
        text=e.get_text(' ',strip=True)
        records.append({'id':f'P{idx:03}','section':current,'heading':sub,'en':text,'html':str(e),'source_id':e.parent.get('id')})
media=[]
for f in a.select('figure'):
    cap=f.find('figcaption',recursive=False)
    if not cap: continue
    text=cap.get_text(' ',strip=True)
    match=re.match(r'(Figure|Table)\s*(\d+)',text)
    if not match: continue
    kind=match[1].lower(); n=int(match[2]); page=None; rect=None
    for i,p in enumerate(doc):
        hits=p.search_for(f'{match[1]} {n}.') or p.search_for(f'{match[1]} {n}:')
        if hits: page=i+1; rect=list(hits[0]); break
    table=f.select_one('table.ltx_tabular') if kind=='table' else None
    media.append({'id':f.get('id'),'kind':kind,'n':n,'caption':text,'caption_html':str(cap),'page':page,'caption_rect':rect,'table_html':str(table) if table else None})
data={'paragraphs':records,'headings':headings,'media':media}
(ROOT/'source/extracted.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
manifest=json.loads((ROOT/'source/manifest.json').read_text(encoding='utf-8'))
manifest.update(status='translation_in_progress',source_pdf='source/paper.pdf',source_sha256=hashlib.sha256(PDF.read_bytes()).hexdigest(),pages=len(doc))
(ROOT/'source/manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
tmp=ROOT/'source/preview'; tmp.mkdir(exist_ok=True)
for start,end in [(0,8),(12,20),(20,26)]:
    thumbs=[]
    for i in range(start,end):
        pix=doc[i].get_pixmap(matrix=fitz.Matrix(.8,.8),alpha=False)
        im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
        im.thumbnail((425,590)); tile=Image.new('RGB',(445,625),'#ddd')
        tile.paste(im,((445-im.width)//2,25)); ImageDraw.Draw(tile).text((12,5),f'PAGE {i+1}',fill='black')
        thumbs.append(tile)
    sheet=Image.new('RGB',(445*4,625*((len(thumbs)+3)//4)),'white')
    for j,t in enumerate(thumbs): sheet.paste(t,((j%4)*445,(j//4)*625))
    sheet.save(tmp/f'contact-{start+1}-{end}.png')
print('Paragraph slots',len(records),'nonempty',sum(bool(x['en']) for x in records))
print('Media',[(x['kind'],x['n'],x['page'],x['caption_rect']) for x in media])
print('Sections',headings)
