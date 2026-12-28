const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await (await b.newContext({viewport:{width:1600,height:1000}})).newPage();
for(const h of['**/fonts.googleapis.com/**','**/cdnjs.cloudflare.com/**','**/cdn.jsdelivr.net/**'])await p.route(h,r=>r.abort());
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file:///home/user/projeto-plataforma-engenhar/programas/Engenhar_Lajes_V93.html');await p.waitForTimeout(800);
await p.setInputFiles('#projFile',process.argv[2]);await p.waitForTimeout(25000);
const GC=(id,x1,y1,x2,y2)=>({id,x1,y1,x2,y2,p:2.0,t:0.10,nome:'GUARDA-CORPO H1,30'});
const PLAN={
 'Térreo':{cfg:{L119:{g:'1.15'},L124:{g:'1.15'}}},
 'Rampa':{cfg:{R1:{type:'Maciça',h:'12',g:'1.15',q:'3',uso:'gar'}}},
 'Mezanino':{cfg:{L201:{uso:'loj',q:'4'},L202:{uso:'loj',q:'4'},L203:{uso:'loj',q:'4'},L204a:{uso:'loj',q:'4'},L205:{uso:'loj',q:'4'},L206a:{uso:'loj',q:'4'},L206b:{uso:'loj',q:'4'}},
   walls:[GC('GC1',0.77,14.47,11.77,14.47)]},
 'Tipo-1':{walls:[GC('GC1',4.49,0.82,23.99,0.82),GC('GC2',4.54,0.77,4.54,5.77),GC('GC3',23.94,0.77,23.94,13.97),GC('GC4',4.49,25.45,19.59,25.45),GC('GC5',4.54,23.22,4.54,25.50),GC('GC6',19.54,23.22,19.54,25.50)]},
 'Cobertura':{all:{g:'2',q:'1',uso:'cob'}},
 "Caixa d'Água":{all:{g:'13.5',q:'1.5',uso:'out'}},
};
if(process.argv[4])await p.evaluate(c=>{for(const id of['c','cn']){const e=document.getElementById(id);e.value=c;e.dispatchEvent(new Event('change'));}},process.argv[4]);
const n=await p.evaluate(()=>document.getElementById('level').options.length);const rep=[];
for(let i=0;i<n;i++){
 await p.evaluate(i=>{const s=document.getElementById('level');s.value=String(i);s.dispatchEvent(new Event('change'));},i);await p.waitForTimeout(2500);
 const r=await p.evaluate(PLAN=>{const st=MODEL.storey,P=PLAN[st];const ch=[];
  if(P){for(const r of rooms){const c=cfg[r.id];if(!c)continue;const u=(P.cfg&&P.cfg[r.ifc])||P.all;if(u){Object.assign(c,u);ch.push(r.ifc);}}
   if(P.walls){const k=ovrKey();WALLS[k]=(WALLS[k]||[]).filter(w=>!String(w.nome).startsWith('GUARDA')).concat(P.walls);}
   calculateAll();saveCfg();}
  return {st,ch:ch.join(','),walls:(WALLS[ovrKey()]||[]).length,warn:(window.wallWarn?wallWarn():[]).join(',')};},PLAN);
 rep.push(r);console.log(JSON.stringify(r));}
const J=await p.evaluate(()=>{document.getElementById('level').value='0';return JSON.stringify(projJSON());});
fs.writeFileSync(process.argv[3],J);console.log('json',(J.length/1048576).toFixed(2),'MB');console.log(errs.length?errs.slice(0,5):'sem erros');await b.close();})();
