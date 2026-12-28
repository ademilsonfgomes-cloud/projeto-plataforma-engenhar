const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:1600,height:1000},acceptDownloads:true});const p=await ctx.newPage();
await p.route('**/jspdf*.js',r=>r.fulfill({path:'/tmp/claude-0/s/931191664923/scratchpad/app/package/dist/jspdf.umd.min.js',contentType:'application/javascript'}));
for(const h of['**/fonts.googleapis.com/**','**/cdn.jsdelivr.net/**','**/three*.js','**/OrbitControls*'])await p.route(h,r=>r.abort());
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file:///home/user/projeto-plataforma-engenhar/programas/Engenhar_Lajes_V93.html');await p.waitForTimeout(800);
await p.evaluate(()=>{const st={title:'EDIFÍCIO SAINT ETIENNE · LAJES',contractor:'SAINT ETIENNE SPE',address:'Rua Tapajós, 545',district:'Brasiléia',city:'Betim',state:'MG',revision:'00',units:'COTAS cm · NÍVEIS m'};
 for(const n of['Térreo','Mezanino','Rampa','Estacionamento','Tipo-1','Tipo 1','Tipo 2','Tipo 3','Tipo 4','Tipo 5','9º Pavimento','10º Pavimento','Cobertura','Casa de Máquina',"Caixa d'Água","Cobertura Caixa d'Água"])localStorage.setItem('eng-plot:lajes:SAINT_ETIENNE_REV0009.ifc|'+n,JSON.stringify({stamp:st}));});
await p.setInputFiles('#projFile',process.argv[2]);await p.waitForTimeout(25000);

const OUT=process.argv[3];fs.mkdirSync(OUT,{recursive:true});
const want=JSON.parse(process.argv[4]);// [[levelName,fileBase],...]
const n=await p.evaluate(()=>document.getElementById('level').options.length);
for(let i=0;i<n;i++){
 await p.evaluate(i=>{const s=document.getElementById('level');s.value=String(i);s.dispatchEvent(new Event('change'));},i);await p.waitForTimeout(2500);
 const st=await p.evaluate(()=>MODEL.storey);const w=want.find(x=>x[0]===st);if(!w)continue;
 await p.evaluate(()=>{calculateAll();ENG_LAJES_PLOT.open('pranchas');});await p.waitForTimeout(3000);
 const info=await p.evaluate(()=>{const P=ENG_LAJES_PLOT.buildPlot();Object.assign(ENG_LAJES_PLOT.PLOT.stamp,{title:'EDIFÍCIO SAINT ETIENNE · LAJES',contractor:'SAINT ETIENNE SPE',address:'Rua Tapajós, 545',district:'Brasiléia',city:'Betim',state:'MG',revision:'00'});return P?P.sheets.map(s=>[Math.round(s.w),Math.round(s.h)]):document.getElementById('dmsg').textContent;});
 for(const [fn,ext] of [['plotDXF','dxf'],['plotPDF','pdf']]){
  const dl=p.waitForEvent('download',{timeout:120000});await p.evaluate(id=>document.getElementById(id).click(),fn==='plotDXF'?'pl_dxf':'pl_pdf');
  const d=await dl;await d.saveAs(`${OUT}/${w[1]}.${ext}`);}
 await p.evaluate(()=>ENG_LAJES_PLOT.close());await p.waitForTimeout(500);
 console.log(st,'->',w[1],JSON.stringify(info));}
console.log(errs.length?errs.slice(0,5):'sem erros');await b.close();})();
