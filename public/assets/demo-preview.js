(() => {
  'use strict';
  const root=document.documentElement;
  const toolbar=document.querySelector('.qv-preview');
  if(!toolbar) return;
  const controls=[...toolbar.querySelectorAll('[data-qv-palette-choice]')];
  const getChoice=id=>controls.find(b=>b.dataset.qvPaletteChoice===id);
  function choose(id){
    const selected=getChoice(id);
    if(!selected)return false;
    root.dataset.qvPalette=id;
    /* Existing salon configuration function still handles its CSS-variable theme. */
    if(root.dataset.theme!==undefined) root.dataset.theme=id;
    controls.forEach(b=>b.setAttribute('aria-pressed',String(b===selected)));
    const mood=document.getElementById('mood');
    if(mood && selected.dataset.briefMood && [...mood.options].some(o=>o.value===selected.dataset.briefMood)){
      mood.value=selected.dataset.briefMood;
      const note=document.getElementById('mood-note');
      if(note)note.textContent=selected.dataset.briefMood+' added to the design brief.';
    }
    return true;
  }
  controls.forEach(b=>b.addEventListener('click',()=>choose(b.dataset.qvPaletteChoice)));
  document.querySelectorAll('[data-mood]').forEach(b=>b.addEventListener('click',()=>{
    const c=controls.find(x=>x.dataset.briefMood===b.dataset.mood);
    if(c)choose(c.dataset.qvPaletteChoice);
  }));
  const query=new URLSearchParams(location.search);
  const phone=toolbar.querySelector('[data-qv-mobile]');
  const desktop=toolbar.querySelector('[data-qv-desktop]');
  const dialog=document.querySelector('.qv-phone-dialog');
  const frame=dialog?.querySelector('iframe');
  const embedded=query.get('qv-preview')==='mobile' && window.self!==window.top;
  if(embedded){
    root.classList.add('qv-in-frame');
    // Links outside this sample navigate the full tab, not an embedded site inside a phone.
    document.querySelectorAll('a[href^="/"]').forEach(a=>{if(a.target!=='_blank')a.target='_top'});
  }
  const fromQuery=query.get('palette');
  if(fromQuery && getChoice(fromQuery))choose(fromQuery);
  else if(controls.length)choose(controls[0].dataset.qvPaletteChoice);
  if(embedded||!dialog||!frame||!phone||!desktop)return;
  function close(){
    if(dialog.open)dialog.close();
  }
  phone.addEventListener('click',()=>{
    if(dialog.open)return;
    const url=new URL(location.href);
    url.hash='';
    url.searchParams.set('qv-preview','mobile');
    if(root.dataset.qvPalette)url.searchParams.set('palette',root.dataset.qvPalette);
    frame.src=url.pathname+url.search;
    phone.setAttribute('aria-pressed','true');desktop.setAttribute('aria-pressed','false');
    dialog.showModal();
  });
  desktop.addEventListener('click',close);
  dialog.querySelector('[data-qv-close]').addEventListener('click',close);
  dialog.addEventListener('close',()=>{
    try{ const selected=frame.contentDocument?.documentElement?.dataset.qvPalette;if(selected)choose(selected); }catch{}
    frame.removeAttribute('src');
    phone.setAttribute('aria-pressed','false');desktop.setAttribute('aria-pressed','true');
    phone.focus({preventScroll:true});
  });
})();
