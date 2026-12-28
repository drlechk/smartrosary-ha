const root=document.documentElement;
if(/\/(index\.html)?$/.test(location.pathname)){
 const lang=navigator.language.split('-')[0];
 if(['de','fr','pl','es','pt'].includes(lang))location.replace(lang+'.html'+location.hash);
}
document.querySelector('select').onchange=e=>location.assign(e.target.value+'.html'+location.hash);
const pref=matchMedia('(prefers-color-scheme: dark)');
let mode;
try{mode=localStorage.getItem('dashboard-theme')}catch{}
function apply(){
 const theme=['light','dark'].includes(mode)?mode:pref.matches?'dark':'light';
 root.dataset.srTheme=theme;
 root.dataset.theme=theme;
 document.querySelector('button').textContent=theme==='dark'?'☀':'☾';
 for(const item of document.querySelectorAll('#preview,.example')){
   item.href=item.href.replace(/-(light|dark)(?=-|\.)/,'-'+theme);
   item.firstElementChild.src=item.href;
 }
}
document.querySelector('button').onclick=()=>{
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
