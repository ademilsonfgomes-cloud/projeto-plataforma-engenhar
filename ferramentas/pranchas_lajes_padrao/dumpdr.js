const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await (await b.newContext({viewport:{width:1600,height:1000}})).newPage();
for(const h of['**/fonts.googleapis.com/**','**/cdnjs.cloudflare.com/**','**/cdn.jsdelivr.net/**'])await p.route(h,r=>r.abort());
await p.goto('file:///tmp/claude-0/s/931191664923/scratchpad/app/V93h.html');await p.waitForTimeout(800);
await p.setInputFiles('#projFile',process.argv[2]);await p.waitForTimeout(25000);
const n=await p.evaluate(()=>document.getElementById('level').options.length);const OUT={};
for(let i=0;i<n;i++){
 await p.evaluate(i=>{const s=document.getElementById('level');s.value=String(i);s.dispatchEvent(new Event('change'));},i);await p.waitForTimeout(2500);
 const r=await p.evaluate(()=>{calculateAll();const E=window.__ENG;const st=MODEL.storey;if(/^Tipo [2-5]$/.test(st))return null;
  const dr={};for(const k of['drawForma','drawPositiva','drawNegativa']){const d=E[k]();dr[k]={esc:d.esc,z:d.z,e:d.e};}
  const D=last.D;const dk=D?Object.keys(D):[];let pos=null;
  try{pos={keys:dk,sample:JSON.stringify(D,(k,v)=>k==='ref'||k==='altOf'||k==='joint'?undefined:v).slice(0,2500)};}catch(e){pos=String(e);}
  return {st,T0:MODEL.T0,rooms:rooms.map(r=>({id:r.id,ifc:r.ifc,poly:r.poly})),dr,D:pos};});
 if(r){OUT[r.st]=r;console.log(r.st,r.dr.drawPositiva.e.length,r.dr.drawNegativa.e.length);}}
fs.writeFileSync(process.argv[3],JSON.stringify(OUT));await b.close();})();
