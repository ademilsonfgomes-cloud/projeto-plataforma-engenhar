const {chromium}=require('playwright');const fs=require('fs');const S=process.argv[2],O=S+'/cap';
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const ctx=await b.newContext({viewport:{width:1150,height:1500},deviceScaleFactor:2});const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.route('**/fonts.googleapis.com/**',r=>r.abort());
await p.route('**/three.min.js',r=>r.fulfill({path:S+'/three/package/build/three.min.js',contentType:'text/javascript'}));
await p.route('**/OrbitControls.js',r=>r.fulfill({path:S+'/three/package/examples/js/controls/OrbitControls.js',contentType:'text/javascript'}));
await p.goto('file:///home/user/projeto-plataforma-engenhar/lajes/Engenhar_Lajes_V93.html');await p.waitForTimeout(600);
await p.setInputFiles('#projFile','/home/user/projeto-plataforma-engenhar/entregas/SAINT_ETIENNE/SAINT_ETIENNE_REV0009_lajes.json');await p.waitForTimeout(30000);
await p.evaluate(()=>{const s=document.getElementById('level');s.value='4';s.dispatchEvent(new Event('change'));});await p.waitForTimeout(3000);
await p.evaluate(()=>calculateAll());await p.waitForTimeout(3000);
// memorial
const html=await p.evaluate(()=>memorialHtml());fs.writeFileSync(O+'/memorial.html',html);
const m=await ctx.newPage();await m.setViewportSize({width:900,height:1500});await m.setContent(html);await m.waitForTimeout(1500);await m.screenshot({path:O+'/e_memorial.png'});await m.screenshot({path:O+'/e_memorial_full.png',fullPage:true});
// laje selecionada (propriedades/resultados)
await p.evaluate(()=>{const r=rooms.find(r=>r.ifc==='L504')||rooms[4];selected=r.id;props();draw();});await p.waitForTimeout(800);
await p.click('#tbProps').catch(e=>console.log('props',e.message));await p.waitForTimeout(1500);await p.screenshot({path:O+'/f_props.png'});
await p.click('#tbProps').catch(()=>{});
// pranchas
await p.click('#plotagem');await p.waitForTimeout(8000);
const tabs=await p.$$('#dtabs [role=tab], #dtabs button');
for(let i=0;i<tabs.length;i++){const t=(await tabs[i].textContent()).trim();await tabs[i].click();await p.waitForTimeout(3500);await p.click('#dFit').catch(()=>{});await p.waitForTimeout(800);
 const st=await p.$('#dstage');await (st||p).screenshot({path:O+`/g_${i}.png`});console.log(i,t);}
console.log(errs.slice(0,5));await b.close();})();
