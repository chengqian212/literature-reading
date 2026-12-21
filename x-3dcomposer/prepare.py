from pathlib import Path
from urllib.parse import urljoin
import json, requests, re
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
URL = 'https://arxiv.org/html/2611.32491v1'
soup = BeautifulSoup((ROOT/'source/paper.html').read_text(encoding='utf-8'), 'html.parser')
(ROOT/'assets').mkdir(exist_ok=True)
media=[]
for fig in soup.select('figure'):
    ident=fig.get('id','')
    caption=fig.select_one('figcaption')
    imgs=[]
    for im in fig.select('img'):
        url=urljoin(URL,im['src'])
        name=url.rsplit('/',1)[-1]
        target=ROOT/'assets'/name
        if not target.exists():
            r=requests.get(url,timeout=90);r.raise_for_status();target.write_bytes(r.content)
        imgs.append(name)
    tab=fig.select_one('table')
    rows=[]
    if tab:
        for tr in tab.select('tr'):
            row=[]
            for cell in tr.find_all(['td','th'],recursive=False):
                for math in cell.select('math'):
                    math.replace_with(math.get('alttext',math.get_text(' ',strip=True)))
                row.append({'text':re.sub(r'\s+',' ',cell.get_text(' ',strip=True)), 'colspan':cell.get('colspan',1),'rowspan':cell.get('rowspan',1),'bold':bool(cell.select_one('b,.ltx_font_bold'))})
            if row: rows.append(row)
    media.append({'id':ident,'images':imgs,'rows':rows})
(ROOT/'source/media.json').write_text(json.dumps(media,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'figures':sum(bool(m['images']) for m in media),'images':sum(len(m['images']) for m in media),'tables':sum(bool(m['rows']) for m in media)},ensure_ascii=False))
