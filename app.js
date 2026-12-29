const $=id=>document.getElementById(id), shirts={whitmore:"#3d4a63",pike:"#6b5a3a",shaw:"#2f2f35",clara:"#7a4540"};
let who="whitmore", data, busy=false, audio, observing=false, saved=[], boardRound=0;
const drawnSpots={head:[50,45],armpit:[37,66],hands:[50,79]};
const photoSpots={head:[52,27],armpit:[37,62],hands:[52,85]};
try{saved=JSON.parse(localStorage.getItem("saved"))||[]}catch{}
function store(){try{localStorage.setItem("saved",JSON.stringify(saved))}catch{}}
function button(parent,text,fn){const b=document.createElement("button");b.type="button";b.textContent=text;b.onclick=fn;(typeof parent==="string"?$(parent):parent).append(b);return b}
const checked=id=>[...document.querySelectorAll(`#${id} input:checked`)].map(i=>i.value);
function boxes(id,items,on){$(id).replaceChildren(...items.map(([v,n])=>{const l=document.createElement("label"),c=document.createElement("input");c.type="checkbox";c.value=v;c.checked=on.includes(v);c.style.width="auto";l.append(c,n);return l}))}
const hasPhoto=()=>!$("photo").hidden;
const drawn=()=>document.querySelector("#room > svg");
function showZoom(spot,[x,y]){
  const [seen,question]=data.look[who][spot], view=document.createElement("div"), text=document.createElement("p");
  view.className="view";text.textContent=`${seen} Click to ask: "${question}"`;
  if(hasPhoto()){
    view.style.backgroundImage=`url(${$("photo").src})`;view.style.backgroundSize="300%";
    view.style.backgroundPosition=`${(3*x-50)/2}% ${(3*y-50)/2}%`;
  }else{
    const svg=drawn().cloneNode(true);svg.removeAttribute("hidden");
    svg.setAttribute("viewBox",`${20+3*x} ${3*y-80} 60 60`);view.append(svg);
  }
  $("zoom").replaceChildren(view,text);$("zoom").hidden=false;
}
function drawSpots(){
  $("spots").replaceChildren();$("zoom").hidden=true;drawn().toggleAttribute("hidden",hasPhoto());
  if(!observing)return;
  for(const spot in data.look[who]){
    const at=(hasPhoto()?photoSpots:drawnSpots)[spot], b=button("spots","",()=>send({type:"observe",value:spot}));
    b.style.left=at[0]+"%";b.style.top=at[1]+"%";b.setAttribute("aria-label",data.look[who][spot][0]);
    b.onmouseenter=b.onfocus=()=>showZoom(spot,at);
    b.onmouseleave=b.onblur=()=>$("zoom").hidden=true;
  }
}
function loadPhoto(){
  const p=$("photo"), src=`/img/${who}`;
  if(p.getAttribute("src")===src)return drawSpots();
  p.hidden=true;
  p.onload=()=>{p.hidden=false;drawSpots()};
  p.onerror=drawSpots;
  p.src=src;drawSpots();
}
function pick(id){who=id;turn++;$("box").textContent="";render()}
function render(){
  if(!data.picked.includes(who))who=data.picked[0];
  $("people").replaceChildren();
  for(const id of data.picked)button("people",data.suspects[id],()=>!busy&&pick(id)).setAttribute("aria-pressed",id===who);
  $("tag").textContent=`Round ${data.title}: ${data.suspects[who]}`;
  $("todo").textContent=data.todo;
  $("shirt").setAttribute("fill",shirts[who]);
  loadPhoto();
  $("topics").replaceChildren();
  const label=document.createElement("div");label.textContent=`Ask ${data.suspects[who]}:`;$("topics").append(label);
  const labels={alibi:"Where were you on Friday?",saw:"What did you see?"};
  for(const k of data.topics)button("topics",labels[k]||"Ask about this round",()=>send({type:"topic",value:k}));
  button("topics",observing?"Stop observing":"Observe",()=>{observing=!observing;render()});
  if(!Object.keys(data.notes).length){saved=[];store()}
  boxes("notes",Object.entries(data.notes).filter(([id])=>saved.includes(id)),boardRound===data.round?checked("notes"):[]);
  boardRound=data.round;
  boxes("picks",Object.entries(data.suspects),$("picks").children.length?checked("picks"):data.picked);
  $("next").hidden=data.round===5||data.over;
  const ticked=checked("proof");
  $("case").replaceChildren();
  if(!data.over){
    const heading=t=>{const h=document.createElement("h4");h.textContent=t;$("case").append(h)};
    if(data.places.length)heading("Search the college");
    for(const x of data.places)button("case","Search "+x,()=>send({type:"search",value:x}));
    if(data.clues.length)heading(`Show evidence to ${data.suspects[who]}`);
    for(const c of data.clues)button("case","Show "+c,()=>send({type:"present",value:c}));
    if(data.round===5){
      const f=document.createElement("div");f.id="proof";$("case").append(f);boxes("proof",data.clues.map(c=>[c,c]),ticked);
      button("case","Accuse "+data.suspects[who],()=>send({type:"accuse",picks:checked("proof")}));
    }
  }
  button("case","Start over",()=>{$("picks").replaceChildren();$("notes").replaceChildren();send({type:"reset"})});
}
function blip(){const o=audio.createOscillator(),g=audio.createGain(),t=audio.currentTime;o.type="square";o.frequency.value={whitmore:230,pike:180,shaw:270,clara:420}[who];g.gain.setValueAtTime(.04,t);g.gain.exponentialRampToValueAtTime(.001,t+.06);o.connect(g).connect(audio.destination);o.start();o.stop(t+.07)}
let turn=0;
async function type(line){const mine=++turn;let i=0;$("box").textContent="";for(const ch of line){if(mine!==turn)return;$("box").textContent+=ch;if(audio&&i++%3===0&&/\w/.test(ch))blip();await new Promise(r=>setTimeout(r,35))}}
async function send(body){
  if(busy)return;busy=true;turn++;$("zoom").hidden=true;
  if(body.type!=="intro"){audio??=new AudioContext();audio.resume();}
  $("box").textContent="...";$("right").scrollTop=0;
  try{
    const r=await fetch("/act",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({suspect:who,...body})});
    const d=await r.json().catch(()=>({detail:`Server error ${r.status}. Check the terminal.`}));
    if(!r.ok)throw Error(typeof d.detail==="string"?d.detail:"The server rejected that request.");
    data=d;render();
    const id=`${who}.${body.value}`;
    if(body.type==="topic"&&data.notes[id]&&!saved.includes(id))button("topics","📌 Save this story",()=>{saved.push(id);store();render()});
    busy=false;
    await type(d.say);
  }catch(e){busy=false;$("box").textContent=e.message}
}
$("chat").onsubmit=e=>{e.preventDefault();const v=$("text").value.trim();if(v&&!busy){send({type:"chat",value:v});$("text").value=""}};
$("open").onclick=()=>$("board").hidden=!$("board").hidden;
$("save").onclick=()=>send({type:"pick",picks:checked("picks")});
$("next").onclick=()=>send({type:"next",value:checked("notes").join("|"),picks:checked("picks")});
fetch("/state").then(r=>{if(!r.ok)throw 0;return r.json()}).then(d=>{data=d;render();send({type:"intro"})}).catch(e=>{console.error(e);$("box").textContent="Page error: "+(e&&e.message||e)});