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
