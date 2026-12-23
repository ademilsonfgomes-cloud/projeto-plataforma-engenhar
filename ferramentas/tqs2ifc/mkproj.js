const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await (await b.newContext({viewport:{width:1600,height:1000},acceptDownloads:true})).newPage();await p.route('**/fonts.googleapis.com/**',r=>r.abort());
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file:///home/user/projeto-plataforma-engenhar/lajes/Engenhar_Lajes_V93.html');await p.waitForTimeout(600);
await p.setInputFiles('#ifcFile',process.argv[2]);await p.waitForTimeout(20000);
const LD=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));
await p.evaluate(()=>{const s=(id,v)=>{const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('change'));};s('fck','40');s('c','1.5');s('cn','1.5');});
const n=await p.evaluate(()=>document.getElementById('level').options.length);const rep=[];
for(let i=0;i<n;i++){
 await p.evaluate(i=>{const s=document.getElementById('level');s.value=String(i);s.dispatchEvent(new Event('change'));},i);await p.waitForTimeout(2500);
 const r=await p.evaluate(LD=>{const st=MODEL.storey,base=/^Tipo \d$/.test(st)?'Tipo':st,L=LD[base];if(!L)return {st,skip:1};
  const out=[];for(const r of rooms){const c=cfg[r.id];if(!c)continue;const k=L.rules[r.ifc]||L.rules['*'];c.uso=k[0];c.q=String(k[1]);c.g=String(k[2]);out.push(r.ifc+':'+k[3].split(' ')[0]);}
  const S=SCALE,o=40/S,T=MODEL.T0;WALLS[ovrKey()]=L.walls.map((w,j)=>({id:'A'+j,x1:+(w.X1-T.x0+o).toFixed(4),y1:+(-w.Y1-T.y0+o).toFixed(4),x2:+(w.X2-T.x0+o).toFixed(4),y2:+(-w.Y2-T.y0+o).toFixed(4),p:w.p,t:w.t,nome:w.nome}));
  calculateAll();saveCfg();
  const lin=rooms.reduce((s,r)=>s+((cfg[r.id].areas||[]).filter(a=>a.lin).length),0);
  return {st,rooms:rooms.length,walls:L.walls.length,faixas:lin,warn:(window.wallWarn?wallWarn():[]).join(',')};},LD);
 rep.push(r);console.log(JSON.stringify(r));
 if(process.env.SHOT)await p.screenshot({path:'/tmp/claude-0/est/proj_'+i+'.png'});}
const J=await p.evaluate(()=>{document.getElementById('level').value='0';return JSON.stringify(projJSON());});
fs.writeFileSync(process.argv[4],J);console.log('json',(J.length/1048576).toFixed(2),'MB');
console.log(errs.length?errs.slice(0,5):'sem erros');await b.close();})();
