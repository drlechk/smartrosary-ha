const root=document.documentElement;
if(/\/(index\.html)?$/.test(location.pathname)){
 const lang=navigator.language.split('-')[0];
 if(['de','fr','pl','es','pt'].includes(lang))location.replace(lang+'.html'+location.hash);
}
document.querySelector('.sr-language').onchange=e=>location.assign(e.target.value+'.html'+location.hash);
const pref=matchMedia('(prefers-color-scheme: dark)');
let mode;
try{mode=localStorage.getItem('dashboard-theme')}catch{}
function apply(){
 const theme=['light','dark'].includes(mode)?mode:pref.matches?'dark':'light';
 root.dataset.srTheme=theme;
 root.dataset.theme=theme;
 document.querySelector('#sr-mode').textContent=theme==='dark'?'☀':'☾';
 for(const item of document.querySelectorAll('#preview,.example')){
   item.href=item.getAttribute('href').replace(/-(light|dark)(?=-|\.)/,'-'+theme);
   item.firstElementChild.src=item.href;
 }
}
document.querySelector('#sr-mode').onclick=()=>{
 mode=root.dataset.theme==='dark'?'light':'dark';
 try{localStorage.setItem('dashboard-theme',mode)}catch{}
 apply();
};
pref.addEventListener('change',apply);
apply();

// Render the same custom element with synthetic records only.
const lang=root.lang, picker=document.querySelector('#view');
const card=document.querySelector('smartrosary-card');
const names=viewLabels[lang]||viewLabels.en;
picker.setAttribute('aria-label',names[0]);
picker.replaceChildren(...views.map((view,i)=>new Option(names[i+1],view)));
const now=new Date(),date=new Intl.DateTimeFormat('sv-SE');
const week=Object.fromEntries([2,5,4,0,6,3,5].map((n,i)=>{
 const d=new Date(now);
 d.setDate(now.getDate()+i-6);
 return [date.format(d),n];
}));
const week_segments=Object.fromEntries(Object.entries(week).map(([date,n],i)=>{
 const kind=[1,3,4,0,2,1,4][i];
 const rows=Array.from({length:n},(_,j)=>[j<5?kind:1,j%5+1,i===4&&j===5,1]);
 return [date,rows.reverse().sort((a,b)=>a[2]-b[2])];
}));
const entity='sensor.demo';
const smartrosary={soc:79,week,beads:6678,decades:630,rosaries:126,sync:'saved',
 last_sync:now.toISOString(),intention_status:'matched',matched_at:Math.floor(+now/1000)};
picker.onchange=()=>card.setConfig({entity,name:'Smart Rosary · Demo',view:picker.value});
picker.onchange();
card.hass={language:lang,states:{[entity]:{entity_id:entity,attributes:{smartrosary,week_segments}}}};

// Keep the instructions still while the reader configures Home Assistant.
const examples=document.querySelector('#examples');
const slides=[...examples.querySelectorAll('.example')];
const instructions=[...examples.querySelectorAll('article')];
const gallery=examples.querySelector('.gallery');
const dialog=document.querySelector('dialog');
const zoom=dialog.querySelector('img');
let current=0;

function showExample(index){
 current=index;
 slides.forEach((slide,i)=>{
   const offset=(i-current+slides.length)%slides.length;
   slide.dataset.slot=['center','right','left'][offset];
   slide.tabIndex=offset===0?0:-1;
   instructions[i].hidden=i!==current;
 });
 examples.querySelector('output').textContent=(current+1)+' / '+slides.length;
}
function step(delta){
 showExample((current+delta+slides.length)%slides.length);
 history.replaceState(null,'','#'+instructions[current].id);
}
for(const link of [document.querySelector('#preview'),...slides]){
 link.onclick=e=>{
   if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
   e.preventDefault();
   const slot=link.dataset.slot;
   if(slot&&slot!=='center'){
     step(slot==='left'?-1:1);
     return;
   }
   zoom.src=link.href;
   zoom.alt=link.firstElementChild.alt;
   dialog.setAttribute('aria-label',zoom.alt);
   dialog.showModal();
 };
}
dialog.onclick=()=>dialog.close();
examples.querySelector('#prev').onclick=()=>step(-1);
examples.querySelector('#next').onclick=()=>step(1);
examples.onkeydown=e=>{
 if(!['ArrowLeft','ArrowRight'].includes(e.key))return;
 e.preventDefault();
 step(e.key==='ArrowLeft'?-1:1);
 if(gallery.contains(e.target))slides[current].focus({preventScroll:true});
};
let touch;
gallery.addEventListener('touchstart',e=>{
 touch=e.touches.length===1?e.touches[0]:null;
},{passive:true});
gallery.addEventListener('touchend',e=>{
 const end=e.changedTouches[0];
 if(!touch||!end)return;
 const dx=end.clientX-touch.clientX;
 if(Math.abs(dx)>45&&Math.abs(dx)>1.5*Math.abs(end.clientY-touch.clientY))step(dx<0?1:-1);
 touch=null;
},{passive:true});
gallery.classList.add('ready');
examples.querySelector('.controls').hidden=false;

const version=document.querySelector('#changelogVersion');
const notes=[...document.querySelectorAll('#history p')];
function showVersion(id){
 version.value=id;
 for(const note of notes)note.hidden=note.id!==id;
}
version.onchange=()=>{
 showVersion(version.value);
 history.replaceState(null,'','#'+version.value);
};
function openSection(){
 const id=location.hash.slice(1);
 const index=instructions.findIndex(item=>item.id===id);
 if(index>=0){
   showExample(index);
   examples.scrollIntoView();
 }else if(notes.some(note=>note.id===id)){
   showVersion(id);
   document.querySelector('#history').scrollIntoView();
 }
}
showExample(0);
window.addEventListener('hashchange',openSection);
// Native fragment navigation runs after deferred scripts. Frame the selected
// instructions together with their screenshot once layout has settled.
window.addEventListener('load',()=>requestAnimationFrame(openSection));
openSection();
