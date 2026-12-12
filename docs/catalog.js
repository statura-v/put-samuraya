"use strict";

const get = id => document.getElementById(id);
const small = matchMedia("(max-width:900px)");
const items = phases.flatMap(p=>p.steps).filter(s=>Object.hasOwn(labs,s.id));
const sections = [
  ["Zynq-7100 · лабораторные работы", items.filter(s=>/^L\d\d$/.test(s.id)).sort((a,b)=>a.id.localeCompare(b.id))],
  ["Zynq-7100 · подготовка", items.filter(s=>/^Z\d\d$/.test(s.id)).sort((a,b)=>a.id.localeCompare(b.id))],
  ["Задачи на C", ["c-bits","c-emmc","c-ring"].map(id=>items.find(s=>s.id===id))],
  ["Цифровая связь · Python", items.filter(s=>s.track==="dsp")],
  ["AXI4-Stream · SystemVerilog", items.filter(s=>s.id==="source"||s.id==="step")],
  ["RK-ZYNQ7100-F · примеры", items.filter(s=>/^B\d\d$/.test(s.id)).sort((a,b)=>a.id.localeCompare(b.id))],
  ["Rockchip RK3568", items.filter(s=>/^R\d\d$/.test(s.id))]
];
const progressKey = "rtl-bpsk.practice.progress.v1";
const git = "https://github.com/statura-v/put-samuraya/";
const article = document.querySelector("article");
let active;

function add(parent,tag,text="",className="") {
  const node=document.createElement(tag);
  node.textContent=text;
  node.className=className;
  parent.append(node);
  return node;
}

for(const [title,group] of sections) {
  const menu=add(get("list"),"section");
  add(menu,"h3",title);
  const section=add(get("catalog"),"section");
  add(section,"h2",title);
  const tiles=add(section,"div","","tiles");
  group.forEach((s,i)=>{
    const code = /^[LBZR]\d\d$/.test(s.id) ? s.id : String(i+1).padStart(2,"0");
    for (const parent of [menu,tiles]){
      const a=add(parent,"a");
      a.href="#"+s.id;
      add(a,"span",code,"code");
      const content=add(a,"span");
      if(parent===menu) content.textContent=s.name;
      else {
        add(content,"b",s.name);
        add(content,"small",s.goal);
      }
    }
  });
}

function done() {
  try {
    const saved=JSON.parse(localStorage.getItem(progressKey)||"[]");
    return new Set(Array.isArray(saved)?saved:[]);
  } catch { return new Set(); }
}

function refresh() {
  const marks=done();
  for(const a of document.querySelectorAll("#list a, .tiles a")){
    const id=a.hash.slice(1);
    a.toggleAttribute("data-done",marks.has(id));
    if(active?.id===id) a.setAttribute("aria-current","page");
    else a.removeAttribute("aria-current");
  }
  if(active) {
    get("complete").textContent=marks.has(active.id)?"✓ Выполнено · снять отметку":"Отметить работу выполненной";
    get("complete").setAttribute("aria-pressed",String(marks.has(active.id)));
  }
}

function nextLink(id,step,label) {
  const a=get(id);
  a.hidden=!step;
  if(step){a.href="#"+step.id; a.textContent=label+step.name;}
}

function render() {
  active=items.find(step=>step.id===location.hash.slice(1));
  get("find").value="";
  get("empty").hidden=true;
  get("start").hidden=false;
  document.querySelectorAll("#catalog section,#list section,#list a,.tiles a").forEach(n=>n.hidden=false);
  get("catalog").hidden=!!active;
  get("lesson").hidden=!active;
  get("contents").open=!small.matches;
  get("notice").textContent="";
  if(active){
    const [label,group]=sections.find(([,g])=>g.includes(active));
    const i=group.indexOf(active);
    get("eyebrow").textContent=label+" · "+(i+1)+" из "+group.length;
    get("heading").textContent=active.name;
    get("route").href="index.html#"+active.id;
    get("source").href=git+"blob/main/"+active.doc;
    article.innerHTML=labs[active.id];
    const book="https://statura-v.github.io/put-samuraya/book.html#";
    for (const a of article.querySelectorAll("a[href]")){
      if(a.href.startsWith(book)) a.href="book.html"+a.hash;
    }
    if(location.protocol==="file:"){
      for(const a of article.querySelectorAll("a[href]")){
        for(const kind of ["tree","blob"]){
          const base=git+kind+"/main/";
          if(a.href.startsWith(base)) a.href="../"+a.href.slice(base.length);
        }
      }
    }
    const nav=get("outline").querySelector("nav");
    nav.replaceChildren();
    for(const h of article.querySelectorAll("h2")){
      const link=add(nav,"button",h.textContent);
      link.onclick=()=>{get("outline").open=false;h.scrollIntoView({block:"start"});};
    }
    get("outline").open=false;
    get("outline").hidden=nav.childElementCount<3;
    nextLink("back",group[i-1],"← ");
    nextLink("forward",group[i+1],"Далее → ");
  } else {
    get("eyebrow").textContent=items.length+" заданий · "+sections.length+" разделов";
    get("heading").textContent="Практикумы";
  }
  document.title=get("heading").textContent+" · Книжка по практике";
  refresh();
  if(!small.matches) get("list").querySelector('[aria-current="page"]')?.scrollIntoView({block:"nearest"});
  window.scrollTo(0,0);
  get("heading").focus({preventScroll:true});
}

get("find").oninput=()=>{
  const text=get("find").value.toLowerCase().trim().replace(/е[мm]{2}[сц]/g,"emmc");
  get("start").hidden=!!text;
  if(text) get("contents").open=!!active||!small.matches;
  for(const section of document.querySelectorAll("#list section, #catalog section")){
    const title=section.querySelector("h2,h3").textContent;
    let count=0;
    for(const a of section.querySelectorAll("a")){
      const step=items.find(s=>"#"+s.id===a.hash);
      const haystack=[title,step.name,step.goal,step.id,step.doc].join(" ").toLowerCase();
      a.hidden=!haystack.includes(text);
      if(!a.hidden) count++;
    }
    section.hidden=!count;
  }
  get("empty").hidden=!!document.querySelector("#list a:not([hidden])");
};
get("complete").onclick=()=>{
  const marks=done();
  if (marks.has(active.id)) marks.delete(active.id);
  else marks.add(active.id);
  try{
    localStorage.setItem(progressKey,JSON.stringify([...marks]));
    get("notice").textContent="Отметка обновлена на карте.";
  }catch{get("notice").textContent="Браузер не разрешил сохранить отметку.";}
  refresh();
};
window.addEventListener("hashchange",render);
window.addEventListener("storage",refresh);
render();
