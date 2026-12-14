const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{
 const [html,json,outBase]=process.argv.slice(2);
 const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1800,height:1100}});
 pg.on('pageerror',e=>console.log('PAGEERR',e.message));pg.on('dialog',d=>{console.log('DIALOG',d.message().slice(0,300));d.accept()});
 await pg.goto('file://'+path.resolve(html));await pg.waitForTimeout(800);
 await pg.evaluate(()=>{const REP=[
 [/^NT PISO DO SUBSOLO \(LADO DA OBRA\).*$/,'±0,00 = FUNDO (TOPO DA VB) · TOPO DA VT = PISO DO SUBSOLO'],
 [/^PISO DO SUBSOLO ±0,00$/,'FUNDO ±0,00'],
 [/^ATERRO DO LADO DE FORA DA OBRA:.*$/,'H = ALTURA DO ATERRO EXTERNO (m, ACIMA DO TOPO DA VB)'],
 [/^– – –  DRENO NO TARDOZ \(LINHA OCULTA\).*$/,'– – –  DRENO NO TARDOZ — VER DETALHE NA FAIXA TÉCNICA'],
 [/^COMPRIMENTOS GEOMÉTRICOS PRELIMINARES — CONFERIR ANCORAGENS E EMENDAS$/,'COMPRIMENTOS PRELIMINARES — CONFERIR ANCORAGENS E EMENDAS'],
 [/^(ELEVAÇÃO DO ARRIMO ([5-8])) — VISTA PELA FACE DA OBRA \(LADO OPOSTO AO ATERRO\)$/,'$1 — RESERVATÓRIO INFERIOR — VISTA PELO LADO INTERNO'],
 [/^(ELEVAÇÃO DO ARRIMO (9|1[0-2])) — VISTA PELA FACE DA OBRA \(LADO OPOSTO AO ATERRO\)$/,'$1 — POÇO DOS ELEVADORES — VISTA PELO LADO INTERNO'],
 [/^– – –  BLOCO E ESTACA HÉLICE CONTÍNUA EM CADA PILAR \(APENAS CONTORNO\) — VER PROJETO DE FUNDAÇÃO$/,'– – –  FUNDAÇÃO DOS PILARES — VER PROJETO DE FUNDAÇÃO'],
 [/^(ARRIMO \d+ · VB\d+ 20×40) · PILARES .*$/,'$1'],
 [/^PILARES SOBRE BLOCO E ESTACA HÉLICE CONTÍNUA — VER PROJETO DE FUNDAÇÃO/,'PILARES, VIGAS E FUNDAÇÕES: VER PROJETOS PRÓPRIOS'],
];
const rep=v=>{if(typeof v!=='string')return v;for(const [re,to] of REP)v=v.replace(re,to);return v};
const ot=window.text;window.text=function(x,y,value,...r){return ot.call(this,x,y,rep(String(value)),...r)};
const fix=()=>{for(const t of document.querySelectorAll('svg text,svg tspan')){if(t.children.length)continue;const o=t.textContent,v=rep(o);if(v!==o)t.textContent=v}};
const od=window.draw;window.draw=function(){const r=od.apply(this,arguments);try{fix()}catch(e){}return r};window.__fix=fix});
 await pg.setInputFiles('#file',json);await pg.waitForTimeout(1500);
 const info=await pg.evaluate(()=>{organizeSheets(true);draw();__fix();return {sheets:sheets.map(s=>({id:s.id,format:s.format,title:s.title||''})),ids:pillarIds()}});
 console.log(JSON.stringify(info));
 // PDF
 const cap=await pg.evaluate(()=>new Promise(res=>{const o=window.open;window.open=()=>{let h='';return {document:{open(){},write(x){h+=x},close(){res(h)}},focus(){}}};managerPdf(sheets);window.open=o}));
 fs.writeFileSync(outBase+'_prev.html',cap);
 const p2=await b.newPage();await p2.setContent(cap,{waitUntil:'load'});await p2.emulateMedia({media:'print'});
 await p2.pdf({path:outBase+'.pdf',preferCSSPageSize:true,printBackground:true});
 // DXF
 const dxf=await pg.evaluate(async()=>{let bl=null;const o=URL.createObjectURL;URL.createObjectURL=b=>{bl=b;return 'blob:x'};HTMLAnchorElement.prototype.click=function(){};managerDxf(sheets);URL.createObjectURL=o;return bl?await bl.text():''});
 fs.writeFileSync(outBase+'.dxf',dxf);
 await pg.screenshot({path:outBase+'_screen.png'});
 await b.close();
})();
