const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict');
const js=fs.readFileSync('public/assets/software-portfolio.js','utf8');
const publicConfig=fs.readFileSync('public/assets/software-media.js','utf8');
const configContext={window:{}};vm.runInNewContext(publicConfig,configContext);
const noMedia=configContext.window.QOVANTA_SOFTWARE_MEDIA;
assert.equal(Object.keys(noMedia).length,10);
assert.equal(Object.values(noMedia).flatMap(x=>[x.owner,x.detailed]).length,20);
for(const pair of Object.values(noMedia))for(const item of [pair.owner,pair.detailed])assert.equal(item.approved,false),assert.equal(item.url,null);
function simulate(manifest){
 const button=kind=>({disabled:true,dataset:{mediaKind:kind},event:{},action:{textContent:'Initial'},querySelector(){return this.action},addEventListener(t,f){this.event[t]=f},click(){this.event.click?.()},focus(){this.focused=true}});
 const owner=button('owner'),detail=button('detailed'),status={dataset:{}},note={},heading={textContent:'Salon'};
 const card={dataset:{softwareCard:'salon'},querySelector(s){return s==='h3'?heading:s==='[data-media-status]'?status:note},querySelectorAll(){return [owner,detail]}};
 const pending={dataset:{softwareCard:'missing-test-sector'},querySelector(){return {dataset:{}}}};
 const title={},playerNote={},control=button('close');
 const video={events:{},addEventListener(k,f){this.events[k]=f},removeAttribute(k){delete this[k]},pause(){this.paused=true},load(){this.loaded=true}};
 const dialog={events:{},querySelector(s){if(s==='video')return video;if(s==='[data-player-title]')return title;if(s==='[data-player-note]')return playerNote;return control},addEventListener(t,f){this.events[t]=f},showModal(){this.open=true},close(){this.open=false;this.events.close()}};
 const document={getElementById(){return dialog},querySelectorAll(){return [card,pending]}};
 vm.runInNewContext(js,{window:{QOVANTA_SOFTWARE_MEDIA:manifest},document,URL,location:{origin:'https://example.com'}});
 return {owner,detail,status,note,title,playerNote,video,dialog,control};
}
let s=simulate(noMedia);assert(s.owner.disabled);assert(s.detail.disabled);assert(!s.dialog.open);
s=simulate({salon:{reviewOnly:true,owner:{approved:true,url:'/media/salon-owner.mp4'},detailed:{approved:true,url:'https://media.example/salon-detailed.mp4'}}});
assert(!s.owner.disabled);assert(!s.detail.disabled);assert.equal(s.status.textContent,'Two private review recordings');
s.owner.click();assert(s.dialog.open);assert.equal(s.video.src,'https://example.com/media/salon-owner.mp4');assert.match(s.playerNote.textContent,/Private review/);s.control.click();assert(!s.dialog.open);assert(s.video.paused);assert(s.video.loaded);assert(s.owner.focused);assert.equal(s.video.src,undefined);
s.detail.click();assert.equal(s.video.src,'https://media.example/salon-detailed.mp4');s.video.events.error();assert.match(s.playerNote.textContent,/could not be loaded/);
s=simulate({salon:{owner:{approved:false,url:'https://example.com/a.mp4'},detailed:{approved:true,url:'javascript:alert(1)'}}});assert(s.owner.disabled);assert(s.detail.disabled);
console.log('PASS: 10 pairs / 20 recordings release gating, private vs public labeling, same-origin/HTTPS video source, open/close/cleanup, error handling, keyboard focus, and unavailable recordings.');
