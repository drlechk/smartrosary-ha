const texts = {
 de:['Rosenkränze','Gesätze','Perlen','Einträge','Letzter Abruf','Warte auf den Rosary','Kopplung prüfen','Gerät','Name','Lese Daten …','Erneuter Versuch','Nicht unterstützt'],
 en:['Rosaries','Decades','Beads','Entries','Last sync','Waiting for the rosary','Check pairing','Device','Name','Reading …','Retrying','Unsupported'],
 pl:['Różańce','Dziesiątki','Paciorki','Wpisy','Ostatni odczyt','Czekam na różaniec','Sprawdź parowanie','Urządzenie','Nazwa','Odczyt …','Ponawianie','Brak obsługi'],
 fr:['Chapelets','Dizaines','Grains','Prières','Dernier relevé','En attente du chapelet','Vérifier le jumelage','Appareil','Nom','Lecture …','Nouvel essai','Non pris en charge'],
 es:['Rosarios','Decenas','Cuentas','Registros','Última lectura','Esperando al rosario','Revisar enlace','Dispositivo','Nombre','Leyendo …','Reintentando','No compatible'],
 pt:['Terços','Dezenas','Contas','Registos','Última leitura','À espera do terço','Verificar ligação','Dispositivo','Nome','A ler …','Nova tentativa','Não suportado']
};
const labels = hass => texts[hass?.language?.split('-')[0]] || texts.en;
const devices = hass => Object.values(hass.states).filter(s=>s.attributes?.smartrosary);
class SmartRosaryCard extends HTMLElement {
  static getStubConfig(hass) {return {entity:devices(hass)[0]?.entity_id||''};}
  static getConfigElement() {return document.createElement('smartrosary-editor');}
  getCardSize() {return 6;}
  getGridOptions() {return {columns:12,rows:'auto',min_columns:6};}
  setConfig(config) {this.config=config;this.previous=null;if(this.home)this.hass=this.home;}
  constructor(){
    super();
    this.attachShadow({mode:'open'}).innerHTML=`
      <style>
      :host{display:block;color:var(--primary-text-color);font-family:var(--primary-font-family,system-ui)}
      ha-card{display:block;position:relative;overflow:hidden;background:var(--ha-card-background,var(--card-background-color));border:1px solid var(--ha-card-border-color,var(--divider-color,#8883));border-radius:var(--ha-card-border-radius,16px);padding:14px 18px;container-type:inline-size;box-sizing:border-box}
      header,footer,.row{display:flex;align-items:center;gap:12px}
      .name{flex:1;min-width:0}strong,small{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
      strong{font-size:20px;line-height:1.35}small,footer,.tick{font-size:12px;color:var(--secondary-text-color);line-height:1.45}
      .battery{display:flex;align-items:center;gap:6px;color:var(--primary-text-color);font-size:14px;font-weight:600}
      .cell{width:20px;height:10px;border:1.6px solid currentColor;border-radius:3px;padding:2px;box-sizing:content-box}
      .cell i{display:block;height:100%;background:#35b692;border-radius:1px}
      .totals{display:grid;grid-template-columns:repeat(3,1fr);margin:12px 0;gap:8px}
      .totals div{min-width:0;background:color-mix(in srgb,var(--primary-color,#03a9f4) 9%,transparent);border-radius:12px;padding:8px 12px}
      b{font-size:clamp(16px,6.7cqw,26px);font-variant-numeric:tabular-nums;line-height:1.26;display:block;overflow-wrap:anywhere}
      .week{display:grid;grid-template-columns:repeat(7,1fr);gap:9px;text-align:center;margin:4px 0 10px}
      .column{display:flex;flex-direction:column;justify-content:end;align-items:center;gap:4px;min-height:64px}
      .column i{width:78%;max-width:38px;border-radius:5px 5px 2px 2px;background:var(--primary-color,#03a9f4);opacity:.74}
      .column:last-child i{background:#e2af55;opacity:1}
      .column:last-child small{color:var(--primary-text-color);font-weight:bold}
      footer{justify-content:space-between;border-top:1px solid var(--divider-color,#8883);padding-top:10px;flex-wrap:wrap;gap:4px}
      .meta{display:flex;justify-content:space-between;align-items:center;gap:5px}
      [hidden]{display:none}
      @container(max-width:305px){.totals div{padding:9px 5px}.totals{gap:4px}small{font-size:11px}strong{font-size:17px}}
      </style>
      <ha-card><header><img src="/smartrosary/rosary.svg" alt="" width="44" height="44">
      <div class="name"><strong></strong><small>Smart Rosary</small></div>
      <div class="battery"><span class="cell"><i></i></span><span></span></div></header>
      <div class="totals"><div><b></b><small></small></div><div><b></b><small></small></div><div><b></b><small></small></div></div>
      <div class="meta"><small></small><small></small></div><div class="week"></div>
      <footer><span></span><span></span></footer></ha-card>`;
  }
  set hass(hass){
    this.home=hass;
    const state=hass.states[this.config?.entity];
    if(this.previous===state && this.language===hass.language)return;
    this.previous=state;this.language=hass.language;
    const d=state?.attributes.smartrosary||{}, t=labels(hass);
    const q=s=>this.shadowRoot.querySelector(s);
    const num=v=>v==null?'–':v.toLocaleString(hass.language);
    q('strong').textContent=this.config?.name||hass.devices?.[hass.entities?.[state?.entity_id]?.device_id]?.name||state?.attributes.friendly_name||'Smart Rosary';
    q('.name small').textContent='Smart Rosary'+(d.fwVersion?' · '+d.fwVersion:'');
    q('.battery').hidden=d.soc==null;
    q('.cell i').style.width=d.soc+'%';
    q('.battery span:last-child').textContent=(d.charging?'⚡ ':'')+num(d.soc)+' %';
    ['rosaries','decades','beads'].forEach((key,i)=>{
      const box=q('.totals').children[i];
      box.firstChild.textContent=num(d[key]);
      box.lastChild.textContent=t[i];
    });
    const dates=Object.entries(d.week||{}),max=Math.max(1,...Object.values(d.week||{}));
    const format=(date,opts)=>new Date(date).toLocaleDateString(hass.language,{timeZone:'UTC',...opts});
    q('.meta').hidden=q('.week').hidden=!dates.length;
    q('.week').replaceChildren();
    if(dates.length){
      const short={day:'numeric',month:'short'};
      q('.meta small').textContent=format(dates[0][0],short)+' – '+format(dates.at(-1)[0],short);
      q('.meta small:last-child').textContent=t[3]+' · '+num(dates.reduce((n,[,v])=>n+v,0));
      for(const [date,value] of dates){
        const item=document.createElement('div');
        item.className='column';
        item.title=format(date,short)+' · '+num(value);
        item.setAttribute('aria-label',item.title);
        item.innerHTML='<i></i><small></small>';
        item.firstChild.style.height=Math.max(2,value/max*42)+'px';
        item.lastChild.textContent=format(date,{weekday:'short'});
        q('.week').append(item);
      }
    }
    const last=d.last_sync && new Date(d.last_sync);
    const status={revoked:t[6],reading:t[9],retry:t[10],unsupported:t[11]};
    q('footer span').textContent=status[d.sync]||(last?t[4]:t[5]);
    q('footer span:last-child').textContent=last?last.toLocaleString(hass.language,{dateStyle:'short',timeStyle:'short'}):'';
  }
}
class SmartRosaryEditor extends HTMLElement {
  setConfig(config){this.config=config;this.render();}
  set hass(hass){this.home=hass;this.render();}
  render(){
    if(!this.home||!this.config)return;
    const t=labels(this.home);
    if(!this.select){
      this.innerHTML='<label><span></span> <select required></select></label><p><label><span></span> <input></label></p>';
      this.select=this.querySelector('select');
      const name=this.querySelector('input');
      this.select.onchange=name.onchange=()=>{
        this.config={...this.config,entity:this.select.value,name:name.value};
        this.dispatchEvent(new CustomEvent('config-changed',{detail:{config:this.config},bubbles:true,composed:true}));
      };
    }
    this.querySelector('span').textContent=t[7];
    this.querySelector('p span').textContent=t[8];
    const list=devices(this.home);
    const key=list.map(s=>s.entity_id).join();
    if(key!==this.key){
      this.key=key;
      this.select.replaceChildren(...list.map(s=>new Option(s.attributes.friendly_name||s.entity_id,s.entity_id)));
    }
    this.select.value=this.config.entity;
    const input=this.querySelector('input');
    if(!input.matches(':focus'))input.value=this.config.name||'';
  }
}
if(!customElements.get('smartrosary-card')){
  customElements.define('smartrosary-editor',SmartRosaryEditor);
  customElements.define('smartrosary-card',SmartRosaryCard);
  (window.customCards??=[]).push({type:'smartrosary-card',name:'Smart Rosary',preview:true,description:'Smart Rosary · Bluetooth'});
}
