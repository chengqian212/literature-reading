const search=document.querySelector('#search');
const sections=[...document.querySelectorAll('.paper-section')];
const navLinks=[...document.querySelectorAll('nav a')];
const status=document.querySelector('#search-status');
search.addEventListener('input',()=>{
  const q=search.value.trim().toLocaleLowerCase();let count=0;
  for(const section of sections){const show=!q||section.textContent.toLocaleLowerCase().includes(q);section.hidden=!show;if(show)count++;}
  for(const a of navLinks)a.hidden=document.querySelector(a.getAttribute('href')).hidden;
  status.textContent=q?`${count} / ${sections.length} 节匹配`:'';
});
document.querySelector('#notes-toggle').addEventListener('click',e=>{
  const hidden=document.body.classList.toggle('hide-notes');
  e.currentTarget.textContent=hidden?'显示解读':'隐藏解读';e.currentTarget.setAttribute('aria-pressed',String(!hidden));
});
document.querySelector('#font-toggle').addEventListener('click',e=>{
  const large=document.body.classList.toggle('large-font');e.currentTarget.textContent=large?'标准字号':'大字号';e.currentTarget.setAttribute('aria-pressed',String(large));
});
document.querySelector('#print').addEventListener('click',()=>window.print());
const dialog=document.querySelector('#lightbox');const zoomImage=document.querySelector('#lightbox-image');
document.querySelectorAll('.zoom').forEach(button=>button.addEventListener('click',()=>{
  document.querySelector('#lightbox-title').textContent=button.dataset.alt;zoomImage.alt=button.dataset.alt;
  zoomImage.onerror=()=>{zoomImage.onerror=null;zoomImage.src=button.dataset.local;};
  zoomImage.src=button.dataset.src;dialog.showModal();
}));
document.querySelectorAll('[data-zoom]').forEach(button=>button.addEventListener('click',()=>document.querySelector(`#${button.dataset.zoom} .zoom`).click()));
document.querySelector('#close-lightbox').addEventListener('click',()=>dialog.close());
dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close();});
let scheduled=false;
function updateProgress(){
  const full=document.documentElement.scrollHeight-innerHeight;
  document.querySelector('#progress').style.width=`${full>0?Math.min(100,scrollY/full*100):0}%`;
  let current;for(const section of sections){if(!section.hidden&&section.getBoundingClientRect().top<=150)current=section;}
  navLinks.forEach(a=>a.classList.toggle('active',Boolean(current&&a.hash===`#${current.id}`)));
  document.querySelector('#reading-position').textContent=current?current.querySelector('h2').textContent:'';
  scheduled=false;
}
addEventListener('scroll',()=>{if(!scheduled){scheduled=true;requestAnimationFrame(updateProgress);}},{passive:true});
addEventListener('resize',updateProgress);updateProgress();
