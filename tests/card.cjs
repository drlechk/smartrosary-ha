const assert = require('node:assert/strict');
const path = require('node:path');
const {chromium} = require('playwright');
const source = path.resolve(__dirname,'../custom_components/smartrosary/www');
const out = process.argv[2];
const words = {
  de:['Zuhause','Familie','Wohnzimmer','Beleuchtung','Heizung','Außen','Abendlicht','Eingang','Geschlossen'],
  en:['Home','Family','Living room','Lights','Heating','Outside','Evening','Entrance','Closed'],
  pl:['Dom','Rodzina','Salon','Oświetlenie','Ogrzewanie','Na zewnątrz','Wieczór','Wejście','Zamknięte'],
  es:['Casa','Familia','Salón','Luces','Calefacción','Exterior','Noche','Entrada','Cerrada'],
  fr:['Maison','Famille','Salon','Éclairage','Chauffage','Extérieur','Soirée','Entrée','Fermée'],
  pt:['Casa','Família','Sala','Luzes','Aquecimento','Exterior','Noite','Entrada','Fechada']
};
(async()=>{
 const browser=await chromium.launch();
 try {
  const page=await browser.newPage({viewport:{width:1258,height:700},deviceScaleFactor:1.5,timezoneId:'Europe/Berlin'});
  await page.clock.setFixedTime(new Date('2026-12-27T18:42:00Z'));
  const errors=[];
  page.on('pageerror',err=>errors.push(err.message));
  await page.route('**/*',route=>{
    const file=path.basename(new URL(route.request().url()).pathname);
    if(file==='logo.svg' && process.env.HA_LOGO)return route.fulfill({path:process.env.HA_LOGO});
    if(file==='rosary.svg')return route.fulfill({path:path.join(source,file)});
    return route.fulfill({contentType:'text/html',body:'<!doctype html><meta charset="utf-8"><body></body>'});
  });
  await page.goto('https://home.invalid/');
  await page.addScriptTag({path:path.join(source,'smartrosary-card.js')});
  await page.addStyleTag({content:[
   '*{box-sizing:border-box} body{margin:0;font:17px Arial,sans-serif;background:var(--back);color:var(--primary-text-color);--primary-color:#31b6ef}',
   '.dark{--ha-card-background:var(--card);--ha-card-border-color:var(--line);--back:#101720;--card:#202b37;--primary-text-color:#f6fafc;--secondary-text-color:#b3c5d5;--line:#354351}',
   '.light{--ha-card-background:var(--card);--ha-card-border-color:var(--line);--back:#eef3f6;--card:white;--primary-text-color:#142333;--secondary-text-color:#526172;--line:#cbd9e2;--primary-color:#008dcc}',
   'nav,main,aside,section{display:flex;align-items:center;gap:14px}nav{background:var(--card);height:64px;border-bottom:1px solid var(--line);padding:0 24px;font-size:21px;font-weight:600}',
   'nav span{margin-left:auto;font-size:18px}nav b{border-bottom:4px solid var(--primary-color);font-size:17px;color:var(--primary-color);padding:21px 14px 17px;margin-left:20px}',
   'main{padding:16px;align-items:stretch}article{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;flex:1;min-width:0}',
   'aside{flex-direction:column;align-items:stretch;width:253px}section{padding:14px 14px;flex:1}ha-card,section{background:var(--card);border-radius:18px;border:1px solid var(--line);height:auto}',
   'section small{display:block;color:var(--secondary-text-color);margin-top:5px}section i{background:#318bd825;color:#60c8fa;display:grid;place-items:center;width:44px;height:44px;border-radius:50%}section:nth-child(2n) i{background:#fbbf2430;color:#ffbf46}section svg{width:26px;fill:currentColor}smartrosary-card{min-width:0}'
  ].join('')});
  for (const [lang,copy] of Object.entries(words)) for(const theme of ['dark','light']){
    await page.mouse.move(0,0);
    await page.evaluate(({lang,copy,theme,logo})=>{
      const body=document.body;
      body.className=theme;
      body.innerHTML='<nav>☰ '+(logo?'<img src="/logo.svg" width="36" alt="">':'')+copy[0]+' <b>'+copy[1]+'</b><span>19:42　 ⋮</span></nav><main><article></article><aside></aside></main>';
      const states={};
      const hass={states,language:lang,devices:{},entities:{}};
      const Card=customElements.get('smartrosary-card');
      const weeks=[[4,7,3,6,8,2,5],[2,4,6,3,4,7,8],[6,2,4,0,1,3,5],[2,6,5,4,6,2,4]];
      for (const [i,name] of ['Maria','Thomas','Anna','Luca'].entries()){
        const entity='sensor.demo_'+i;
        const week=Object.fromEntries(weeks[i].map((n,j)=>['2026-12-'+(21+j),n]));
        const week_segments=Object.fromEntries(Object.entries(week).map(([date,n],day)=>{
          const kind=1+(day+i)%4;
          const rows=Array.from({length:n},(_,k)=>[k<5?kind:kind%4+1,1+k%5,day===2&&k===1,1]);
          return [date,rows.sort(([a,b,c],[d,e,f])=>c-f||d-a||e-b)];
        }));
        const rosaries=[126,94,58,37][i],decades=5*rosaries+i;
        hass.entities[entity]={device_id:name};
        hass.devices[name]={name:'Smart Rosary',name_by_user:name};
        const smartrosary={active_slot:i+1,intention_status:i===1?'unconfirmed':'matched',rosaries,decades,beads:decades*10+rosaries*3,fwVersion:'2.20',week,soc:[86,72,93,64][i],sync:'saved',last_sync:'2026-12-27T18:2'+i+':00Z'};
        states[entity]={entity_id:entity,attributes:{friendly_name:name,smartrosary,week_segments}};
        const card=new Card();
        card.setConfig({entity});
        document.querySelector('article').append(card);
        card.hass=hass;
      }
      window.demo=hass;
      const paths=['M10 14.5V5a2 2 0 0 1 4 0v9.5a4 4 0 1 1-4 0M11 5v10a3 3 0 1 0 2 0V5z','M9 21h6v-2H9zm0-4h6v-2a7 7 0 1 0-6 0z','M12 2C11 9 2 11 6 19c4 6 15 3 13-6l-3-5-1 4z','M6 20a5 5 0 0 1-1-10 7 7 0 0 1 14 2 4 4 0 0 1 0 8z','M21 15A10 10 0 0 1 9 3a10 10 0 1 0 12 12','M6 9h12v12H6zM8 9V6a4 4 0 1 1 8 0v3h-2V6a2 2 0 1 0-4 0v3'];
      const values=['21.5 °C','65 %','21 °C','6 °C','80 %',copy[8]];
      paths.forEach((d,i)=>{
        const section=document.createElement('section');
        section.innerHTML='<i><svg viewBox="0 0 24 24"><path d="'+d+'"/></svg></i><div>'+copy[i+2]+'<small>'+values[i]+'</small></div>';
        document.querySelector('aside').append(section);
      });
    },{lang,copy,theme,logo:!!process.env.HA_LOGO});
    await page.evaluate(()=>Promise.all(Array.from(document.querySelectorAll('smartrosary-card'),c=>c.shadowRoot.querySelector('img').decode())));
    assert.deepEqual(await page.locator('smartrosary-card strong').allTextContents(),['Maria','Thomas','Anna','Luca']);
    assert.equal(await page.locator('smartrosary-card .column').count(),28);
    assert.ok(await page.evaluate(()=>document.body.scrollHeight<=700 && document.body.scrollWidth<=1258));
    if(out)await page.screenshot({path:path.join(out,lang+'-'+theme+'.png')});
    const first=page.locator('smartrosary-card').first();
    assert.equal(await first.locator('.stack i').count(),35);
    assert.equal(await first.locator('.stack i.marked').count(),1);
    await first.locator('.column').nth(2).click();
    assert.equal(await first.locator('.day-detail span').count(),3);
    await first.locator('.column').nth(2).press('Enter');
    assert.ok(await first.locator('.day-detail').isHidden());
    if(out){
      await page.mouse.move(0,0);
      const solo=first;
      await solo.evaluate(card=>{
        document.body.replaceChildren(card);
        document.body.style.background='transparent';
        card.style.width='520px';
        card.style.zoom=4/3;
        card.setConfig({entity:'sensor.demo_0',name:'Smart Rosary'});
      });
      await solo.screenshot({path:path.join(out,'card-'+lang+'-'+theme+'.png'),omitBackground:true});
    }
  }
  await page.setViewportSize({width:320,height:540});
  const result=await page.evaluate(()=>{
    const C=customElements.get('smartrosary-card');
    const card=new C();
    document.body.replaceChildren(card);
    card.setConfig({entity:'sensor.demo_0',name:'<img onerror=alert()>'});
    card.hass=demo;
    const title='<img src=x> · Sample';
    const original=demo.states['sensor.demo_0'];
    const setState=(last_sync)=>{card.hass={...demo,states:{...demo.states,'sensor.demo_0':{...original,attributes:{intention_title:title,smartrosary:{...original.attributes.smartrosary,last_sync}}}}}};
    setState('2026-12-27T18:25:00Z');
    if(card.shadowRoot.querySelector('.intention').textContent.endsWith(title)===false||card.shadowRoot.querySelector('.status').textContent.includes('#'))throw Error('Missing local title');
    setState('2026-12-26T18:25:00Z');
    if(!card.shadowRoot.querySelector('.intention').hidden||card.shadowRoot.querySelector('.intention').textContent)throw Error('Stale title');
    const history={...original.attributes.smartrosary,prayed_at:Date.parse('2026-12-26T23:15:00Z')/1000};
    const show=prayed_title=>card.hass={...demo,language:'de',config:{time_zone:'Europe/Berlin'},states:{'sensor.demo_0':{...original,attributes:{intention_title:title,prayed_title,smartrosary:history}}}};
    show('Test <img>');
    const row=card.shadowRoot.querySelector('.prayed');
    if(row.hidden||!row.textContent.includes('00:15')||!row.textContent.includes('27.12.2026')||!row.textContent.includes('Test <img>')||row.textContent.includes(title))throw Error('Prayer date, time or title');
    show(null);
    if(!row.textContent.includes('nicht eindeutig')||row.textContent.includes('Test'))throw Error('Incorrect prayer attribution');
    card.hass=demo;
    if(!row.hidden||row.textContent)throw Error('Stale history');
    history.matched_at=Date.parse('2026-12-26T23:05:00Z')/1000;
    show(null);
    const status=card.shadowRoot.querySelector('.status');
    if(!status.textContent.includes('00:05')||!row.textContent.includes('00:15')||row.hidden)throw Error('Earlier schedule match lost');
    history.matched_at=history.prayed_at;
    show(title);
    if(!row.hidden||!status.textContent.includes('00:15'))throw Error('Duplicate');
    delete history.matched_at;
    for(const view of ['overview','week','intentions','compact']){
      card.setConfig({entity:'sensor.demo_0',view});
      show('Local');
      const visible=s=>card.shadowRoot.querySelector(s).getBoundingClientRect().height>0;
      if(visible('.week')!==['overview','week'].includes(view)||visible('.prayed')!==['overview','intentions'].includes(view)||visible('.totals')!==(view==='overview'))throw Error(view);
      if(!visible('.prayed')&&card.shadowRoot.querySelector('.prayed').textContent)throw Error('Hidden title in DOM');
    }
    const editor=C.getConfigElement();
    editor.hass=demo;
    editor.setConfig(C.getStubConfig(demo));
    let choice;
    editor.addEventListener('config-changed',e=>choice=e.detail.config.entity);
    editor.view.value='week';
    editor.view.dispatchEvent(new Event('change'));
    if(editor.config.view!=='week')throw Error('View');
    editor.select.selectedIndex=2;
    editor.select.dispatchEvent(new Event('change'));
    return [card.shadowRoot.querySelectorAll('img').length,choice,document.body.scrollWidth,editor.select.options[2].text,window.customCards[0].type];
  });
  assert.deepEqual(result,[1,'sensor.demo_2',320,'Anna','smartrosary-card']);
  await page.evaluate(()=>{
    const card=document.querySelector('smartrosary-card');
    const entity='sensor.demo_0';
    card.setConfig({entity,view:'week'});
    const update=(week_segments,week={'2026-12-21':5,'2026-12-22':1,'2026-12-23':0})=>{
      card.hass={...demo,language:'de',states:{[entity]:{entity_id:entity,attributes:{smartrosary:{week},week_segments}}}};
    };
    const q=selector=>card.shadowRoot.querySelector(selector);
    update({'2026-12-21':[[1,5,false,1],[1,4,false,1],[1,3,false,1],[1,2,false,1],[1,1,true,1]],'2026-12-22':[[6,0,false,1]]});
    if(q('.stack').offsetHeight!==q('.stack .peace').offsetHeight)throw Error('Whole prayer weight');
    if(q('.stack i').style.backgroundColor!=='rgb(48, 95, 150)'||!q('.legend').textContent.includes('Freudenreiche'))throw Error('Dashboard palette');
    q('.column').click();
    if(!q('.day-detail').textContent.includes('Verkündigung · Mit Anliegen'))throw Error('Missing mystery');
    if(document.body.scrollWidth>320)throw Error('Narrow card');
    update({'2026-12-21':[[1,2,true,5]]});
    if(!q('.day-detail').textContent.includes('Heimsuchung · Mit Anliegen × 5'))throw Error('Duplicate count');
    update({'2026-12-21':[[4,1,true,2]]});
    if(q('.stack i')||!q('.legend').hidden)throw Error('Mismatched snapshot');
    update();
    if(q('.stack i')||q('.week').hidden)throw Error('Old snapshot');
    update(null,{});
    if(!q('.week').hidden||!q('.day-detail').hidden)throw Error('History unavailable');
    for(const soc of [100,undefined,0,17]){
      card.hass={...demo,language:'de',states:{[entity]:{entity_id:entity,attributes:{smartrosary:{soc}}}}};
      const hidden=!q('.battery').getBoundingClientRect().width;
      if(hidden!==(soc==null))throw Error('Unknown battery must stay hidden');
      if(!hidden && q('.battery span:last-child').textContent!==soc+' %')throw Error('Confirmed battery value');
    }
  });
  assert.deepEqual(errors,[]);
  console.log('Six locales, two themes, four cards and device selection passed.');
 } finally {await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
