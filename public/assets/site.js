(()=>{"use strict";
const menu=document.querySelector(".menu-toggle"),nav=document.querySelector(".header-nav");
if(menu&&nav){
  const setOpen=open=>{nav.classList.toggle("open",open);menu.setAttribute("aria-expanded",String(open))};
  menu.addEventListener("click",()=>setOpen(!nav.classList.contains("open")));
  nav.addEventListener("click",e=>{if(e.target.closest("a"))setOpen(false)});
  window.addEventListener("keydown",e=>{if(e.key==="Escape"&&nav.classList.contains("open")){setOpen(false);menu.focus()}});
  const media=window.matchMedia("(min-width:721px)");media.addEventListener?.("change",e=>{if(e.matches)setOpen(false)});
}
const form=document.getElementById("enquiry-form");
if(!form)return;
const prepare=document.getElementById("prepare-draft"),copy=document.getElementById("copy-draft"),result=document.getElementById("draft-result"),feedback=document.getElementById("form-feedback");
const field=id=>document.getElementById(id),value=id=>field(id).value.trim();
let draft="";
const send=field("send-enquiry"),availability=field("enquiry-availability");
let token=null,busy=false;
async function getToken(){
  try{const r=await fetch("/contact/send.php",{cache:"no-store",credentials:"same-origin",headers:{"Accept":"application/json"}});
    if(!r.ok)throw Error();const j=await r.json();if(!j.ok||typeof j.token!=="string")throw Error();
    token=j.token;send.disabled=false;availability.textContent="Send your request directly to Amit, or prepare an email draft instead.";
  }catch(e){token=null;send.disabled=true;availability.textContent="The online mail service is unavailable. Please prepare an email draft, email or call directly.";}
}
form.addEventListener("submit",async event=>{
  event.preventDefault();if(busy||!token)return;if(!form.reportValidity())return;
  busy=true;send.disabled=true;feedback.textContent="Submitting your enquiry…";
  const payload=Object.fromEntries(["name","email","business","service","city","current-site","details"].map(id=>[id,value(id)]));
  payload.website_extra=value("website-extra");payload.token=token;payload.consent=field("consent").checked;
  try{
    const r=await fetch("/contact/send.php",{method:"POST",credentials:"same-origin",headers:{"Content-Type":"application/json","Accept":"application/json"},body:JSON.stringify(payload)});
    const j=await r.json();
    if(r.ok&&j.ok){feedback.textContent=j.message+" Reference: "+j.reference;form.reset();result.hidden=true;copy.hidden=true;draft="";}
    else feedback.textContent=j.message||"Could not submit. Please email or call directly.";
  }catch(e){feedback.textContent="We could not confirm submission. Please email or call directly; avoid repeated submissions.";}
  finally{busy=false;token=null;await getToken();}
});
getToken();
prepare.addEventListener("click",()=>{
  const business=field("business"),service=field("service");
  business.setCustomValidity(value("business")?"":"Please enter your business name.");
  if(!business.reportValidity())return;
  if(!service.reportValidity())return;
  const lines=["Hello Qovanta,","","I would like to discuss a digital solution for my business.","Business: "+value("business"),"Service: "+value("service")];
  if(field("name")&&value("name"))lines.push("Name: "+value("name"));
  if(field("email")&&value("email"))lines.push("Reply email: "+value("email"));
  if(value("city"))lines.push("City / region: "+value("city"));
  if(value("current-site"))lines.push("Existing website: "+value("current-site"));
  if(value("details"))lines.push("What I'd like to improve: "+value("details"));
  lines.push("","Please share an appropriate next step and indicative scope.");
  draft=lines.join("\n");result.textContent=draft+"\n\nDraft only — no message was sent.";result.hidden=false;copy.hidden=false;
  copy.textContent="Copy draft";feedback.textContent="Draft ready. Nothing has been sent.";
  result.focus({preventScroll:false});
});
field("business").addEventListener("input",e=>e.target.setCustomValidity(""));
copy.addEventListener("click",async()=>{
  if(!draft)return;
  try{await navigator.clipboard.writeText(draft);feedback.textContent="Draft copied.";copy.textContent="Copied"}
  catch(error){const range=document.createRange();range.selectNodeContents(result);const selection=window.getSelection();selection.removeAllRanges();selection.addRange(range);feedback.textContent="Select and copy the draft manually."}
});
})();
