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
form.addEventListener("submit",event=>event.preventDefault());
prepare.addEventListener("click",()=>{
  const business=field("business"),service=field("service");
  business.setCustomValidity(value("business")?"":"Please enter your business name.");
  if(!business.reportValidity())return;
  if(!service.reportValidity())return;
  const lines=["Hello Qovanta,","","I would like to discuss a digital solution for my business.","Business: "+value("business"),"Service: "+value("service")];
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
