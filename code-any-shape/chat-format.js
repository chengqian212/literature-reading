/* Safe DOM-based Markdown and KaTeX formatting. Raw model HTML is never executed. */
window.renderPaperChat = (() => {
  const node=(tag,text)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;return e;};
  function math(source,display){
    const e=node(display?'div':'span');e.className=display?'chat-math-display':'chat-math-inline';
    source=source.replace(/\\_(?=\{)/g,'_');
    if(window.katex)try{katex.render(source,e,{displayMode:display,throwOnError:false,trust:false,strict:'ignore',output:'htmlAndMathml'});return e;}catch(_){}
    e.textContent=source;return e;
  }
  function link(label,href){
    const a=node('a');let url;
    try{url=new URL(href,location.href);}catch(_){return node('span',label);}
    if(!['http:','https:','file:'].includes(url.protocol))return node('span',label);
    const id=decodeURIComponent(url.hash.slice(1)),target=document.getElementById(id);
    if(target&&/^(P\d+|figure-\d+|table-\d+)$/.test(id)){
      a.href='#'+id;a.textContent=id.startsWith('table-')?'表 '+id.slice(6):id.startsWith('figure-')?'图 '+id.slice(7):'['+id+']';
      a.addEventListener('click',event=>{event.preventDefault();const search=document.getElementById('search');if(search?.value){search.value='';search.dispatchEvent(new Event('input'));}for(let p=target;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;target.closest('.paper-section')?.removeAttribute('hidden');target.scrollIntoView({behavior:'smooth',block:'center'});if(innerWidth<1650)document.getElementById('reader-panel-close')?.click();});
    }else{if(url.protocol==='file:')return node('span',label);a.href=url.href;a.textContent=label;a.target='_blank';a.rel='noopener noreferrer';}
    return a;
  }
  function inline(parent,text,depth=0){
    if(depth>8){parent.append(document.createTextNode(text));return;}
    let i=0,plain='';const flush=()=>{if(plain){parent.append(document.createTextNode(plain));plain='';}};
    while(i<text.length){
      const tail=text.slice(i);let m,el,used=0;
      if((m=/^`([^`\n]+)`/.exec(tail))){el=node('code',m[1]);used=m[0].length;}
      else if((m=/^\\\[([\s\S]*?)\\\]/.exec(tail))){el=math(m[1],true);used=m[0].length;}
      else if((m=/^\\\(([\s\S]*?)\\\)/.exec(tail))){el=math(m[1],false);used=m[0].length;}
      else if((m=/^\$\$([\s\S]*?)\$\$/.exec(tail))){el=math(m[1],true);used=m[0].length;}
      else if((m=/^\$([^$\n]+)\$/.exec(tail))){el=math(m[1],false);used=m[0].length;}
      else if((m=/^\*\*([\s\S]+?)\*\*/.exec(tail))||(m=/^\\\*\\\*([\s\S]+?)\\\*\\\*/.exec(tail))||(m=/^__([^\n]+?)__/.exec(tail))){el=node('strong');inline(el,m[1],depth+1);used=m[0].length;}
      else if((m=/^\*((?!\s)[^*\n]+?)\*/.exec(tail))){el=node('em');inline(el,m[1],depth+1);used=m[0].length;}
      else if((m=/^\[((?:\[[^\]]+\]|[^\]])+)\]\(([^\s)]+)\)/.exec(tail))){el=link(m[1],m[2]);used=m[0].length;}
      else if((m=/^\[(P\d{3,5}|figure-\d{1,4}|table-\d{1,4})\]/.exec(tail))){el=link(m[0],'#'+m[1]);used=m[0].length;}
      if(el){flush();parent.append(el);i+=used;}else{plain+=text[i++];}
    }
    flush();
  }
  const bullet=line=>/^\s*(?:[-*+]\s+|\d+[.)]\s+)/.test(line);
  const special=line=>/^\s*(?:```|#{1,6}\s|>|\\\[|\$\$)/.test(line)||bullet(line);
  return (target,value)=>{
    target.replaceChildren();target.classList.add('formatted-chat');
    const lines=String(value).replace(/\r\n?/g,'\n').split('\n');let i=0;
    while(i<lines.length){
      if(!lines[i].trim()){i++;continue;}
      let m;
      if(/^\s*```/.test(lines[i])){i++;const text=[];while(i<lines.length&&!/^\s*```/.test(lines[i]))text.push(lines[i++]);if(i<lines.length)i++;const pre=node('pre');pre.append(node('code',text.join('\n')));target.append(pre);continue;}
      if((m=/^\s*(#{1,6})\s+(.+)$/.exec(lines[i]))){const h=node('h'+Math.min(6,m[1].length+2));inline(h,m[2]);target.append(h);i++;continue;}
      if(/^\s*(---+|\*\*\*+)\s*$/.test(lines[i])){target.append(node('hr'));i++;continue;}
      if(bullet(lines[i])){const ordered=/^\s*\d+[.)]/.test(lines[i]),list=node(ordered?'ol':'ul');while(i<lines.length&&bullet(lines[i])&&/^\s*\d+[.)]/.test(lines[i])===ordered){const li=node('li');inline(li,lines[i++].replace(/^\s*(?:[-*+]\s+|\d+[.)]\s+)/,''));list.append(li);}target.append(list);continue;}
      if(/^\s*>/.test(lines[i])){const q=node('blockquote'),text=[];while(i<lines.length&&/^\s*>/.test(lines[i]))text.push(lines[i++].replace(/^\s*>\s?/,''));inline(q,text.join('\n'));target.append(q);continue;}
      if(i+1<lines.length&&lines[i].includes('|')&&/^\s*\|?\s*:?-{3,}/.test(lines[i+1])){
        const wrap=node('div');wrap.className='chat-table-scroll';const table=node('table');
        const cells=line=>line.trim().replace(/^\||\|$/g,'').split('|').map(s=>s.trim());const tr=node('tr');for(const text of cells(lines[i])){const th=node('th');inline(th,text);tr.append(th);}table.append(tr);i+=2;
        while(i<lines.length&&lines[i].includes('|')&&lines[i].trim()){const row=node('tr');for(const text of cells(lines[i++])){const td=node('td');inline(td,text);row.append(td);}table.append(row);}wrap.append(table);target.append(wrap);continue;
      }
      const text=[lines[i++]];
      if(/^\s*(\\\[|\$\$)/.test(text[0])){const end=text[0].trim().startsWith('\\[')?'\\]':'$$';while(i<lines.length&&!text.join('\n').trim().slice(2).includes(end))text.push(lines[i++]);}
      else while(i<lines.length&&lines[i].trim()&&!special(lines[i]))text.push(lines[i++]);
      const p=node('p');inline(p,text.join('\n'));target.append(p);
    }
  };
})();
