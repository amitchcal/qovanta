/* Local unit check for the shared script's navigation and non-transmitting enquiry behavior.
   This is a lightweight DOM mock, not a full browser-layout test. */
const assert = require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const vm=require("node:vm");
class Element {
 constructor(id, value="",required=false){this.id=id;this.value=value;this.required=required;this.hidden=false;this.textContent="";this.attrs={};this.listeners={};this.error="";this.classes=new Set();this.classList={toggle:(k,on)=>{if(on===undefined)on=!this.classes.has(k);if(on)this.classes.add(k);else this.classes.delete(k)},contains:k=>this.classes.has(k)};}
 addEventListener(k,fn){this.listeners[k]=fn;}
 setAttribute(k,v){this.attrs[k]=v;}
 setCustomValidity(s){this.error=s;}
 reportValidity(){return !this.error&&(!this.required||!!this.value.trim());}
 focus(){this.focused=true;}
 fire(k,event={}){return this.listeners[k](event);}
}
const byId={};
for(const [id,value,required] of [
 ["enquiry-form","",false],["prepare-draft","",false],["copy-draft","",false],["draft-result","",false],["form-feedback","",false],["business","",true],["service","",true],["city","",false],["current-site","",false],["details","",false]
])byId[id]=new Element(id,value,required);
byId["draft-result"].hidden=true;byId["copy-draft"].hidden=true;
const menu=new Element("menu"),nav=new Element("nav");let copied="",networkCalls=0;
const winListeners={};
const context={
 document:{querySelector:q=>q===".menu-toggle"?menu:q===".header-nav"?nav:null,getElementById:id=>byId[id]},
 window:{addEventListener:(k,f)=>winListeners[k]=f,matchMedia:()=>({addEventListener:()=>{}})},
 navigator:{clipboard:{writeText:async t=>{copied=t}}},
 fetch:()=>{networkCalls++;throw new Error("Network not expected")}
};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,"../public/assets/site.js"),"utf8"),context);
menu.fire("click");assert(nav.classList.contains("open"));assert.equal(menu.attrs["aria-expanded"],"true");
winListeners.keydown({key:"Escape"});assert(!nav.classList.contains("open"));assert.equal(menu.attrs["aria-expanded"],"false");
menu.fire("click");nav.fire("click",{target:{closest:()=>true}});assert(!nav.classList.contains("open"));
byId["prepare-draft"].fire("click");assert.equal(byId["draft-result"].hidden,true);
byId.business.value=" Test Salon ";byId.business.fire("input",{target:byId.business});
byId.service.value="Professional website";byId.city.value="Siliguri";byId.details.value="A clearer service menu";
byId["prepare-draft"].fire("click");
assert.equal(byId["draft-result"].hidden,false);assert(byId["draft-result"].textContent.includes("Business: Test Salon"));assert(byId["draft-result"].textContent.includes("City / region: Siliguri"));assert(byId["draft-result"].textContent.includes("Draft only"));
assert.equal(networkCalls,0);
let prevented=false;byId["enquiry-form"].fire("submit",{preventDefault:()=>{prevented=true}});assert(prevented);
(async()=>{await byId["copy-draft"].fire("click");assert(copied.includes("Hello Qovanta"));assert(!copied.includes("Draft only"));assert.equal(networkCalls,0);console.log("PASS: menu open/close/Escape, required-business guard, draft fields, copy, submit prevention, and no network calls (mock DOM).");})().catch(e=>{console.error(e);process.exitCode=1;});
