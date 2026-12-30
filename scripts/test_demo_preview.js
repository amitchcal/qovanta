/* Mock the browser state to test the shared review controller; actual responsive
 * media-query rendering must be checked in a browser separately. */
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const js=fs.readFileSync('public/assets/demo-preview.js','utf8');
function button(dataset={}){
 const listeners={}, attrs={};return {dataset,attrs,addEventListener:(t,f)=>listeners[t]=f,setAttribute:(k,v)=>attrs[k]=v,click:()=>listeners.click?.(),focus(){this.focused=true;}};
}
function simulate(embedded=false,query=''){
 const root={dataset:{theme:'ivory'},classList:{add(x){this.added=x}}};
 const ivory=button({qvPaletteChoice:'ivory',briefMood:'Natural sand'}),rose=button({qvPaletteChoice:'rose',briefMood:'Terracotta warmth'}),mauve=button({qvPaletteChoice:'mauve',briefMood:'Muted sage'});
 const controls=[ivory,rose,mauve],phone=button(),desktop=button(),close=button(),mood={options:controls.map(b=>({value:b.dataset.briefMood}))},note={};
 const frame={src:'',contentDocument:{documentElement:{dataset:{qvPalette:'mauve'}}},removeAttribute(k){delete this[k]}};
 const listeners={},dialog={open:false,querySelector(s){return s==='iframe'?frame:close},addEventListener(t,f){listeners[t]=f},showModal(){this.open=true},close(){this.open=false;listeners.close()}};
 const toolbar={querySelectorAll(){return controls},querySelector(s){return s==='[data-qv-mobile]'?phone:desktop}};
 const outerLink={target:''},pdf={target:'_blank'},material=button({mood:'Terracotta warmth'});
 const doc={documentElement:root,getElementById(id){return id==='mood'?mood:note},querySelector(s){return s==='.qv-preview'?toolbar:dialog},querySelectorAll(s){return s==='[data-mood]'?[material]:[outerLink,pdf]}};
 const top={},win={self:embedded?{}:top,top};
 vm.runInNewContext(js,{document:doc,window:win,URL,URLSearchParams,location:{search:query,href:'https://demo.example/demos/salon/index.html'+query}});
 return {root,controls,phone,desktop,dialog,frame,mood,note,outerLink,pdf,material};
}
let s=simulate();
assert.equal(s.root.dataset.qvPalette,'ivory');
s.controls[1].click();assert.equal(s.root.dataset.qvPalette,'rose');assert.equal(s.root.dataset.theme,'rose');assert.equal(s.controls[1].attrs['aria-pressed'],'true');assert.equal(s.controls[0].attrs['aria-pressed'],'false');assert.equal(s.mood.value,'Terracotta warmth');
s.phone.click();assert.equal(s.dialog.open,true);assert.equal(s.phone.attrs['aria-pressed'],'true');assert.equal(s.desktop.attrs['aria-pressed'],'false');assert.equal(s.frame.src,'/demos/salon/index.html?qv-preview=mobile&palette=rose');
s.desktop.click();assert.equal(s.dialog.open,false);assert.equal(s.root.dataset.qvPalette,'mauve');assert.equal(s.desktop.attrs['aria-pressed'],'true');assert.equal(s.frame.src,undefined);assert.equal(s.phone.focused,true);
s.material.click();assert.equal(s.root.dataset.qvPalette,'rose');
s=simulate(true,'?qv-preview=mobile&palette=mauve');
assert.equal(s.root.classList.added,'qv-in-frame');assert.equal(s.root.dataset.qvPalette,'mauve');assert.equal(s.outerLink.target,'_top');assert.equal(s.pdf.target,'_blank');s.phone.click();assert.equal(s.dialog.open,false);
s=simulate(false,'?qv-preview=mobile&palette=bogus');assert.equal(s.root.classList.added,undefined);assert.equal(s.root.dataset.qvPalette,'ivory');s.phone.click();assert.equal(s.dialog.open,true);
console.log('PASS: palettes, aria selection, material brief sync, same-origin mobile URL, close/sync/focus, nested-preview prevention, top-level navigation and invalid palette fallback.');
