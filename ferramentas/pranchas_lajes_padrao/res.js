const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await (await b.newContext({viewport:{width:1600,height:1000}})).newPage();
for(const h of['**/fonts.googleapis.com/**','**/cdnjs.cloudflare.com/**','**/cdn.jsdelivr.net/**'])await p.route(h,r=>r.abort());
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file:///home/user/projeto-plataforma-engenhar/programas/Engenhar_Lajes_V93.html');await p.waitForTimeout(800);
await p.setInputFiles('#projFile',process.argv[2]);await p.waitForTimeout(25000);
const n=await p.evaluate(()=>document.getElementById('level').options.length);const OUT=[];
for(let i=0;i<n;i++){
 await p.evaluate(i=>{const s=document.getElementById('level');s.value=String(i);s.dispatchEvent(new Event('change'));},i);await p.waitForTimeout(2500);
 const r=await p.evaluate(()=>{calculateAll();const L=[];
  for(const r of rooms){const p=last&&last.P[r.id];const c=cfg[r.id]||{};
   if(!p){L.push({id:r.id,ifc:r.ifc,fora:true,type:c.type,skip:r.skip});continue;}
   L.push({id:r.id,ifc:r.ifc,type:c.type,h:p.h,g:c.g,q:c.q,lx:p.lx,ly:p.ly,bc:p.bc&&p.bc.join(''),anal:p.anal,Mx:p.Mx0,My:p.My0,neg:p.Mneg0,bx:p.L&&p.L.bx,by:p.L&&p.L.by,w:p.def&&p.def.winf*1000,wl:p.def&&(p.def.lim250||p.def.lim)*1000,err:p.err||p.balErr||'',warn:p.warn,areas:(p.areas||[]).map(a=>[+a.x,+a.y,+a.w,+a.h,+a.q]),B:p.B?{l:p.B.G.l,Md:p.B.Md,bar:p.B.res.bar,w:p.B.def.winf*1000,lim:p.B.def.lim250*1000,ok:p.B.ok}:null,keys:Object.keys(p).join(',')});}
  const J=(last&&last.joints||[]).map(j=>({a:j.a,b:j.b,M:j.Mc,bar:j.bar}));
  return {st:MODEL.storey,L,J,res:document.getElementById('results')?document.getElementById('results').innerText.slice(0,1500):''};});
 OUT.push(r);console.log(r.st,r.L.length);}
fs.writeFileSync(process.argv[3],JSON.stringify(OUT));console.log(errs.slice(0,3));await b.close();})();
