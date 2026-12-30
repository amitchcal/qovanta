(() => {
  'use strict';
  const manifest=window.QOVANTA_SOFTWARE_MEDIA||{};
  const player=document.getElementById('software-player');
  const video=player?.querySelector('video');
  const caption=player?.querySelector('[data-player-title]');
  const playerNote=player?.querySelector('[data-player-note]');
  if(!player||!video||!caption||!playerNote)return;
  let opener=null;
  function mediaUrl(value){
    if(typeof value!=='string'||!value)return null;
    try{
      const url=new URL(value,location.origin);
      if(url.origin===location.origin||url.protocol==='https:')return url.href;
    }catch{}
    return null;
  }
  document.querySelectorAll('[data-software-card]').forEach(card=>{
    const key=card.dataset.softwareCard;
    const item=manifest[key];
    const status=card.querySelector('[data-media-status]');
    const note=card.querySelector('[data-media-note]');
    if(!item){return;}
    let ready=0;
    card.querySelectorAll('[data-media-kind]').forEach(button=>{
      const kind=button.dataset.mediaKind;
      const source=item[kind],url=mediaUrl(source?.url);
      if(!source?.approved||!url)return;
      ready++;
      button.disabled=false;
      button.querySelector('[data-media-action]').textContent=kind==='owner'?'Watch owner overview':'Watch detailed walkthrough';
      button.addEventListener('click',()=>{
        opener=button;
        caption.textContent=card.querySelector('h3').textContent+' · '+(kind==='owner'?'Owner overview':'Detailed walkthrough');
        playerNote.textContent=item.reviewOnly?'Private review of an original AccelSMB from Vividha Enterprise UI concept recording. Screens and visible data are synthetic; this is not a functioning product. Not for public release.':'AccelSMB from Vividha Enterprise recorded UI concept using synthetic data. This is not functioning software. Actual features require scoped implementation.';
        video.src=url;
        const poster=mediaUrl(source.poster);if(poster)video.poster=poster;else video.removeAttribute('poster');
        player.showModal();
      });
    });
    if(ready===2){
      status.textContent=item.reviewOnly?'Two private review recordings':'Two recordings available';status.dataset.state='ready';
      note.textContent=item.reviewOnly?'Synthetic-data UI concept recordings available to the site owner for private review only.':'Choose the owner overview or a detailed walkthrough of the recorded UI concept.';
    }else if(ready===1){
      status.textContent='One recording available';status.dataset.state='ready';
      note.textContent='The second recording is not yet available in this preview.';
    }
  });
  player.querySelector('[data-player-close]').addEventListener('click',()=>player.close());
  player.addEventListener('close',()=>{
    video.pause();video.removeAttribute('src');video.removeAttribute('poster');video.load();opener?.focus({preventScroll:true});
  });
  video.addEventListener('error',()=>{
    playerNote.textContent='The recording could not be loaded from its approved media host. Please try again later.';
  });
})();
