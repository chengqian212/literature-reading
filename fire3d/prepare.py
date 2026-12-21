"""Fetch official v3 sources into the local-only ignored cache."""
from pathlib import Path
import json
import requests
from bs4 import BeautifulSoup

root=Path(__file__).resolve().parent
cache=root/'source';cache.mkdir(exist_ok=True)
for url,name in [('https://arxiv.org/html/2609.08848v3','arxiv-v3.html'),('https://arxiv.org/pdf/2609.08848v3','fire3d-v3.pdf')]:
    target=cache/name
    if target.exists(): continue
    response=requests.get(url,timeout=180);response.raise_for_status()
    target.write_bytes(response.content)
soup=BeautifulSoup((cache/'arxiv-v3.html').read_text(encoding='utf-8'),'html.parser')
paragraphs=[{'id':p.get('id')} for p in soup.select('article .ltx_para') if not p.find_parent(class_='ltx_bibliography')]
assert len(paragraphs)==82, 'Official HTML structure changed; review the paragraph mapping before building.'
(cache/'structure.json').write_text(json.dumps({'paragraphs':paragraphs},ensure_ascii=False,indent=2),encoding='utf-8')
print('Prepared official v3 PDF and paragraph mapping; original sources remain local-only.')
