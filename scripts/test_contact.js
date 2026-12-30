/* Local unit check for the shared script's navigation and enquiry behavior with a mocked fetch transport.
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
 reset(){this.resetCalled=true;}
 fire(k,event={}){return this.listeners[k](event);}
}
const byId={};
for(const [id,value,required] of [
 ["enquiry-form","",false],["send-enquiry","",false],["enquiry-availability","",false],["name","",true],["email","",true],["website-extra","",false],["consent","",false],["prepare-draft","",false],["copy-draft","",false],["draft-result","",false],["form-feedback","",false],["business","",true],["service","",true],["city","",false],["current-site","",false],["details","",false]
])byId[id]=new Element(id,value,required);
byId["draft-result"].hidden=true;byId["copy-draft"].hidden=true;
const menu=new Element("menu"),nav=new Element("nav");let copied="",networkCalls=0,postCalls=0,mode="ok";
const winListeners={};
const context={
 document:{querySelector:q=>q===".menu-toggle"?menu:q===".header-nav"?nav:null,getElementById:id=>byId[id]},
 window:{addEventListener:(k,f)=>winListeners[k]=f,matchMedia:()=>({addEventListener:()=>{}})},
 navigator:{clipboard:{writeText:async t=>{copied=t}}},
 fetch:async(url,options)=>{networkCalls++;assert.equal(url,"/contact/send.php");if(mode==="offline")throw Error("unavailable");if(options.method==="POST"){postCalls++;const d=JSON.parse(options.body);assert.equal(d.email,"test@example.com");assert.equal(d.token,"mock-token");assert.equal(d.consent,true);return {ok:mode==="ok",json:async()=>mode==="ok"?{ok:true,message:"Accepted, not delivered",reference:"TESTREF1"}:{ok:false,message:"Mail rejected"}}}return {ok:true,json:async()=>({ok:true,token:"mock-token"})}}
};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,"../public/assets/site.js"),"utf8"),context);
(async()=>{
await new Promise(r=>setImmediate(r));assert.equal(byId["send-enquiry"].disabled,false);assert.equal(networkCalls,1);
menu.fire("click");assert(nav.classList.contains("open"));assert.equal(menu.attrs["aria-expanded"],"true");
winListeners.keydown({key:"Escape"});assert(!nav.classList.contains("open"));
byId["prepare-draft"].fire("click");assert.equal(byId["draft-result"].hidden,true);
byId.business.value=" Test Salon ";byId.business.fire("input",{target:byId.business});
byId.service.value="Professional website";byId.city.value="Siliguri";byId.details.value="A clearer service menu";byId.name.value="Local test";byId.email.value="test@example.com";byId.consent.checked=true;
byId["prepare-draft"].fire("click");assert(byId["draft-result"].textContent.includes("Business: Test Salon"));assert(byId["draft-result"].textContent.includes("Reply email: test@example.com"));assert(byId["draft-result"].textContent.includes("Draft only"));assert.equal(postCalls,0);
await byId["copy-draft"].fire("click");assert(copied.includes("Hello Qovanta"));assert(!copied.includes("Draft only"));
let prevented=false;await byId["enquiry-form"].fire("submit",{preventDefault:()=>{prevented=true}});assert(prevented);assert.equal(postCalls,1);assert(byId["form-feedback"].textContent.includes("TESTREF1"));assert(byId["enquiry-form"].resetCalled);
mode="reject";await byId["enquiry-form"].fire("submit",{preventDefault:()=>{}});assert.equal(postCalls,2);assert.equal(byId["form-feedback"].textContent,"Mail rejected");
mode="offline";await byId["enquiry-form"].fire("submit",{preventDefault:()=>{}});assert(byId["send-enquiry"].disabled);assert(byId["enquiry-availability"].textContent.includes("unavailable"));assert(byId["form-feedback"].textContent.includes("could not confirm"));console.log("PASS: navigation, fallback draft, token handshake, accepted request, mail rejection, offline states and disabled submit.");
})().catch(e=>{console.error(e);process.exitCode=1;});
