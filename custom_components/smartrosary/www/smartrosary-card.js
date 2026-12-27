const texts = {
 de:['Rosenkränze','Gesätze','Perlen','Einträge','Letzter Abruf','Warte auf den Rosary','Kopplung prüfen','Gerät','Name','Lese Daten …','Erneuter Versuch','Nicht unterstützt'],
 en:['Rosaries','Decades','Beads','Entries','Last sync','Waiting for the rosary','Check pairing','Device','Name','Reading …','Retrying','Unsupported'],
 pl:['Różańce','Dziesiątki','Paciorki','Wpisy','Ostatni odczyt','Czekam na różaniec','Sprawdź parowanie','Urządzenie','Nazwa','Odczyt …','Ponawianie','Brak obsługi'],
 fr:['Chapelets','Dizaines','Grains','Prières','Dernier relevé','En attente du chapelet','Vérifier le jumelage','Appareil','Nom','Lecture …','Nouvel essai','Non pris en charge'],
 es:['Rosarios','Decenas','Cuentas','Registros','Última lectura','Esperando al rosario','Revisar enlace','Dispositivo','Nombre','Leyendo …','Reintentando','No compatible'],
 pt:['Terços','Dezenas','Contas','Registos','Última leitura','À espera do terço','Verificar ligação','Dispositivo','Nome','A ler …','Nova tentativa','Não suportado']
};
const labels = hass => texts[hass?.language?.split('-')[0]] || texts.en;
const progress = {
  "de": {
    "matched": "Heute ein passendes Gesätz gebetet",
    "unconfirmed": "Heute noch kein passendes Gesätz erfasst",
    "ambiguous": "Anliegen nicht eindeutig zuordenbar",
    "inactive": "Kein aktives Anliegen",
    "unavailable_data": "Gebetsverlauf nicht verfügbar",
    "stale": "Heute noch kein Abruf"
  },
  "en": {
    "matched": "A matching decade was prayed today",
    "unconfirmed": "No matching decade recorded today",
    "ambiguous": "Intention could not be identified",
    "inactive": "No active intention",
    "unavailable_data": "Prayer history unavailable",
    "stale": "No sync yet today"
  },
  "es": {
    "matched": "Hoy se rezó una decena coincidente",
    "unconfirmed": "Hoy aún no consta una decena coincidente",
    "ambiguous": "No se puede identificar la intención",
    "inactive": "Sin intención activa",
    "unavailable_data": "Historial de oración no disponible",
    "stale": "Sin lectura de hoy"
  },
  "fr": {
    "matched": "Une dizaine correspondante a été priée aujourd’hui",
    "unconfirmed": "Aucune dizaine correspondante aujourd’hui",
    "ambiguous": "Intention non identifiée",
    "inactive": "Aucune intention active",
    "unavailable_data": "Historique de prière indisponible",
    "stale": "Pas de relevé aujourd’hui"
  },
  "pl": {
    "matched": "Dziś odmówiono pasującą dziesiątkę",
    "unconfirmed": "Brak pasującej dziesiątki z dzisiaj",
    "ambiguous": "Nie można ustalić intencji",
    "inactive": "Brak aktywnej intencji",
    "unavailable_data": "Historia modlitwy niedostępna",
    "stale": "Brak odczytu z dzisiaj"
  },
  "pt": {
    "matched": "Hoje foi rezada uma dezena correspondente",
    "unconfirmed": "Hoje ainda não há dezena correspondente",
    "ambiguous": "Não foi possível identificar a intenção",
    "inactive": "Sem intenção ativa",
    "unavailable_data": "Histórico indisponível",
    "stale": "Sem leitura de hoje"
  }
};
const views=['overview','week','intentions','compact'];
const viewLabels={
 de:['Ansicht','Übersicht','Wochenverlauf','Anliegen','Kompakt'],
 en:['View','Overview','Weekly history','Intentions','Compact'],
 fr:['Vue','Aperçu','Semaine','Intentions','Compacte'],
 es:['Vista','Resumen','Semana','Intenciones','Compacta'],
 pt:['Vista','Resumo','Semana','Intenções','Compacta'],
 pl:['Widok','Przegląd','Tydzień','Intencje','Kompaktowy']
};
const prayerLabels={
  de:['Aktuell','Zuletzt mit Anliegen gebetet','Laut Zeitplan','Anliegen nicht eindeutig zuordenbar'],
  en:['Current','Last prayed with an intention','From schedule','Intention could not be identified'],
  pl:['Teraz','Ostatnia modlitwa w intencji','Według planu','Nie można ustalić intencji'],
  fr:['En cours','Dernière prière avec intention','Selon le calendrier','Intention non identifiable'],
  es:['Actual','Última oración con intención','Según el calendario','No se puede identificar la intención'],
  pt:['Atual','Última oração com intenção','Segundo o calendário','Não foi possível identificar a intenção']
};
function title(hass,state){
  const device=hass.devices?.[hass.entities?.[state?.entity_id]?.device_id];
  return device?.name_by_user || device?.name || state?.attributes.friendly_name || state?.entity_id || 'Smart Rosary';
}
const devices = hass => Object.values(hass.states).filter(s=>s.attributes?.smartrosary);
class SmartRosaryCard extends HTMLElement {
  static getStubConfig(hass) {return {entity:devices(hass)[0]?.entity_id||''};}
  static getConfigElement() {return document.createElement('smartrosary-editor');}
  getCardSize() {return ({week:4,intentions:3,compact:2})[this.config?.view]||7;}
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
      .intention{font-weight:600;color:var(--primary-text-color);white-space:normal;overflow-wrap:anywhere}
      .prayed{border-top:1px solid var(--divider-color,#8883);padding:9px 0}.prayed span{display:block;color:var(--primary-text-color);font-size:14px;font-weight:600}.prayed,.status{white-space:normal;overflow-wrap:anywhere}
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
      ha-card:not([data-view="overview"]) .totals,
      [data-view="week"] :is(.prayed,.intention,.status),
      [data-view="intentions"] :is(.meta,.week),
      [data-view="compact"] :is(.meta,.week,.prayed,.intention,.status){display:none}
      ha-card:not([data-view="overview"]) header{margin-bottom:12px}
      [data-view="week"] .column{min-height:84px}
      [hidden]{display:none}
      @container(max-width:305px){.totals div{padding:9px 5px}.totals{gap:4px}small{font-size:11px}strong{font-size:17px}}
      </style>
      <ha-card><header><img src="/smartrosary/rosary.svg" alt="" width="44" height="44">
      <div class="name"><strong></strong><small class="intention" hidden></small><small class="status">Smart Rosary</small></div>
      <div class="battery"><span class="cell"><i></i></span><span></span></div></header>
      <div class="totals"><div><b></b><small></small></div><div><b></b><small></small></div><div><b></b><small></small></div></div>
      <div class="meta"><small></small><small></small></div><div class="week"></div>
      <small class="prayed" hidden><time></time><span></span></small>
      <footer><span></span><span></span></footer></ha-card>`;
  }
  set hass(hass){
    this.home=hass;
    const state=hass.states[this.config?.entity];
    const deviceName=title(hass,state);
    const day=new Intl.DateTimeFormat('sv-SE',{timeZone:hass.config?.time_zone});
    const today=day.format(new Date());
    if(this.previous===state && this.language===hass.language && this.deviceName===deviceName && this.today===today)return;
    this.today=today;
    this.deviceName=deviceName;
    this.previous=state;this.language=hass.language;
    const d=state?.attributes.smartrosary||{}, t=labels(hass);
    const q=s=>this.shadowRoot.querySelector(s);
    const view=views.includes(this.config?.view)?this.config.view:'overview';
    q('ha-card').dataset.view=view;
    const num=v=>v==null?'–':v.toLocaleString(hass.language);
    q('strong').textContent=this.config?.name||deviceName;
    const last=d.last_sync && new Date(d.last_sync);
    const fresh=last && day.format(last)===today;
    const words=progress[hass.language?.split('-')[0]]||progress.en;
    const note=fresh ? words[d.intention_status] : words.stale;
    const details=view==='overview'||view==='intentions';
    const intention=details && fresh && d.active_slot ? state?.attributes.intention_title : null;
    q('.intention').hidden=!intention;
    const labelsForPrayer=prayerLabels[hass.language?.split('-')[0]]||prayerLabels.en;
    q('.intention').textContent=intention ? labelsForPrayer[0]+' · '+intention : '';
    const formatPrayer=new Intl.DateTimeFormat(hass.language,{
      timeZone:hass.config?.time_zone,dateStyle:'medium',timeStyle:'short'
    });
    const matched=d.matched_at && new Date(d.matched_at*1000);
    const showMatch=details && fresh && d.intention_status==='matched' && matched &&
      Number.isFinite(matched.getTime()) && matched<=last && day.format(matched)===today;
    const prayed=d.prayed_at && new Date(d.prayed_at*1000);
    const valid=details && prayed && Number.isFinite(prayed.getTime()) && prayed<=last;
    const historical=state?.attributes.prayed_title;
    const duplicate=showMatch && d.prayed_at===d.matched_at && historical && historical===intention;
    const time=q('.prayed time');
    q('.prayed').hidden=!valid || !!duplicate;
    time.dateTime=valid?prayed.toISOString():'';
    time.textContent=valid ? labelsForPrayer[1]+' · '+formatPrayer.format(prayed) : '';
    q('.prayed span').textContent=valid ? (historical ? labelsForPrayer[2]+' · '+historical : labelsForPrayer[3]) : '';
    q('.status').textContent=note && (!fresh || d.intention_status!=='inactive') ? note+(showMatch?' · '+formatPrayer.format(matched):'') : 'Smart Rosary'+(d.fwVersion?' · '+d.fwVersion:'');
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
        item.firstChild.style.height=Math.max(2,value/max*(view==='week'?66:42))+'px';
        item.lastChild.textContent=format(date,{weekday:'short'});
        q('.week').append(item);
      }
    }
    const status={revoked:t[6],reading:t[9],retry:t[10],unsupported:t[11]};
    q('footer span').textContent=status[d.sync]||(last?t[4]:t[5]);
    q('footer span:last-child').textContent=last?last.toLocaleString(hass.language,{timeZone:hass.config?.time_zone,dateStyle:'short',timeStyle:'short'}):'';
  }
}
class SmartRosaryEditor extends HTMLElement {
  setConfig(config){this.config=config;this.render();}
  set hass(hass){this.home=hass;this.render();}
  render(){
    if(!this.home||!this.config)return;
    const t=labels(this.home);
    if(!this.select){
      this.innerHTML='<style>smartrosary-editor label{display:grid;gap:6px}smartrosary-editor :is(select,input){font:inherit;background:var(--card-background-color);color:inherit;border:1px solid var(--divider-color,#9998);padding:12px;border-radius:10px;width:100%;box-sizing:border-box}</style><label><span></span> <select required></select></label><p><label><span></span> <input></label></p><label><span class="view-label"></span><select class="view"></select></label>';
      this.select=this.querySelector('select');
      const name=this.querySelector('input');
      this.view=this.querySelector('.view');
      this.select.onchange=name.onchange=this.view.onchange=()=>{
        this.config={...this.config,view:this.view.value};
        this.config={...this.config,entity:this.select.value};
        if(name.value.trim())this.config.name=name.value.trim();else delete this.config.name;
        this.dispatchEvent(new CustomEvent('config-changed',{detail:{config:this.config},bubbles:true,composed:true}));
      };
    }
    const names=viewLabels[this.home.language?.split('-')[0]]||viewLabels.en;
    if(names!==this.names){
      this.names=names;
      this.querySelector('.view-label').textContent=names[0];
      this.view.replaceChildren(...views.map((v,i)=>new Option(names[i+1],v)));
    }
    this.view.value=views.includes(this.config.view)?this.config.view:'overview';
    this.querySelector('span').textContent=t[7];
    this.querySelector('p span').textContent=t[8];
    const list=devices(this.home);
    const key=list.map(s=>s.entity_id+title(this.home,s)).join();
    if(key!==this.key){
      this.key=key;
      this.select.replaceChildren(...list.map(s=>new Option(title(this.home,s),s.entity_id)));
    }
    this.select.value=this.config.entity;
    const input=this.querySelector('input');
    if(!input.matches(':focus'))input.value=this.config.name||'';
  }
}
if(!customElements.get('smartrosary-card')){
  customElements.define('smartrosary-editor',SmartRosaryEditor);
  customElements.define('smartrosary-card',SmartRosaryCard);
  (window.customCards??=[]).push({type:'smartrosary-card',name:'Smart Rosary',preview:true,description:'SmartRosary · Bluetooth', icon:'mdi:cross'});
}
