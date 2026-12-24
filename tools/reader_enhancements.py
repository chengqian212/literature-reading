"""Apply one shared, rebuild-safe reading assistant to every paper in this collection."""
from pathlib import Path
import hashlib,html,json,re
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parent.parent
UI=Path(__file__).resolve().parent/'reader-ui'
RAW='https://raw.githubusercontent.com/chengqian212/literature-reading/main/tools/reader-ui/'

def apply_reader(paper_dir):
    root=Path(paper_dir).resolve();path=root/'index.html'
    soup=BeautifulSoup(path.read_text(encoding='utf-8'),'html.parser')
    before=[e.get_text() for e in soup.select('main .original,main .translation')]
    config=json.loads((root/'reader.json').read_text(encoding='utf-8')) if (root/'reader.json').exists() else {}
    manifest=json.loads((root/'source/manifest.json').read_text(encoding='utf-8')) if (root/'source/manifest.json').exists() else {}
    paper=config.get('paper') or manifest.get('paper') or {}
    paper_id=paper.get('id') or paper.get('arxiv') or manifest.get('arxiv') or manifest.get('arxiv_id') or root.name
    if manifest.get('version') and not paper_id.endswith(manifest['version']):paper_id+=manifest['version']
    api={'provider':'Bohrium','base':'https://open.bohrium.com/openapi/model-gateway/v1','connection':'local','port':8765,**config.get('api',{})}
    runtime={'paperId':paper_id,'title':paper.get('title') or manifest.get('title') or soup.title.get_text(),'api':{k:api[k] for k in ['provider','base','connection','port']}}
    for ident in ['selection-tools','reader-panel','reader-toast','marks-open','ai-open','collection-reader-style','collection-reader-runtime']:
        element=soup.find(id=ident)
        if element:element.decompose()
    for script in list(soup.find_all('script')):
        text=script.string or script.get_text()
        if 'window.PAPER_READER_CONFIG=' in text or 'Local annotations and user-configured' in text:script.decompose()
    toolbar=soup.select_one('.toolbar')
    if toolbar:
        for ident,label in [('marks-open','黄色标记 (0)'),('ai-open','AI 问答')]:
            button=soup.new_tag('button',id=ident,type='button');button.string=label;toolbar.append(button)
    else:raise ValueError('Missing reader toolbar: '+str(root))
    css=(UI/'reader-tools.css').read_text(encoding='utf-8')+(UI/'chat-format.css').read_text(encoding='utf-8')
    math_css=(UI/'math/katex.min.css').read_text(encoding='utf-8')
    math_css=re.sub(r'url\(fonts/([^)]+)\) format\("woff2"\)',lambda m:'url("'+RAW+'math/fonts/'+m[1]+'") format("woff2"),url("../tools/reader-ui/math/fonts/'+m[1]+'") format("woff2")',math_css)
    style=soup.new_tag('style',id='collection-reader-style');style.string=css+math_css;soup.head.append(style)
    markup=(UI/'reader-tools.html').read_text(encoding='utf-8')
    for key,value in {'PROVIDER':api['provider'],'API_BASE':api['base'],'LOCAL_URL':f'http://127.0.0.1:{api["port"]}/{root.name}/'}.items():markup=markup.replace('{{'+key+'}}',html.escape(str(value),quote=True))
    fragment=BeautifulSoup(markup,'html.parser')
    for element in list(fragment.contents):soup.body.append(element)
    # Legacy readers retain their own anchors; add stable paragraph wrappers for selection and citations.
    adapt="""(()=>{if(!document.querySelector('main .paragraph-block')){let n=0;document.querySelectorAll('main .pair').forEach(pair=>{let id;do{id='P'+String(++n).padStart(3,'0');}while(document.getElementById(id));const wrapper=document.createElement('article');wrapper.className='paragraph-block';wrapper.id=id;pair.replaceWith(wrapper);wrapper.append(pair);});}})();"""
    script=soup.new_tag('script',id='collection-reader-runtime')
    script.string=(UI/'math/katex.min.js').read_text(encoding='utf-8')+'\n'+(UI/'chat-format.js').read_text(encoding='utf-8')+'\nwindow.PAPER_READER_CONFIG='+json.dumps(runtime,ensure_ascii=False).replace('<','\\u003c')+';\n'+adapt+'\n'+(UI/'reader-tools.js').read_text(encoding='utf-8')
    soup.body.append(script)
    assert before==[e.get_text() for e in soup.select('main .original,main .translation')],'Paper text changed'
    output=str(soup);path.write_text(output,encoding='utf-8')
    return {'paper':root.name,'paper_id':paper_id,'text_columns':len(before),'sha256':hashlib.sha256(output.encode()).hexdigest()}

def main():
    results=[apply_reader(folder) for folder in sorted(ROOT.iterdir()) if folder.is_dir() and not folder.name.startswith('.') and folder.name!='tools' and (folder/'index.html').is_file()]
    print(json.dumps(results,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
