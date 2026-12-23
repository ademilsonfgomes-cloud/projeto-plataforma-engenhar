const {chromium}=require('playwright');const fs=require('fs');const S=process.argv[2],OUT=process.argv[3],ONLY=process.env.ONLY;
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--allow-file-access-from-files']});
const p=await (await b.newContext({viewport:{width:1080,height:1920}})).newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.route('**/fonts.googleapis.com/**',r=>r.abort());
await p.route('**/three.min.js',r=>r.fulfill({path:S+'/three/package/build/three.min.js',contentType:'text/javascript'}));
await p.route('**/OrbitControls.js',r=>r.fulfill({path:S+'/three/package/examples/js/controls/OrbitControls.js',contentType:'text/javascript'}));
await p.goto('file:///home/user/projeto-plataforma-engenhar/lajes/Engenhar_Lajes_V93.html');await p.waitForTimeout(500);
await p.setInputFiles('#ifcFile','/home/user/projeto-plataforma-engenhar/entregas/SAINT_ETIENNE/EDIFICIO_SAINT_ETIENNE_REV0009.ifc');await p.waitForTimeout(15000);
await p.evaluate(()=>new Promise(r=>load3d(r)));
await p.evaluate(([d,nl,sc])=>{window.__VDIR=d;window.__NL=nl;window.__SC=sc;},[S,[25,7,22,23,17,17,17,17,17,17,18,9,2,10,3],JSON.parse(fs.readFileSync(S+'/scenes.json','utf8'))]);
await p.addScriptTag({path:S+'/anim2.js'});await p.waitForTimeout(1500);
const T=await p.evaluate(()=>VID.T);console.log('duração',T.toFixed(1),'s');fs.mkdirSync(OUT,{recursive:true});
const ts=ONLY?ONLY.split(',').map(Number):Array.from({length:Math.round(T*30)},(_,i)=>i/30);
for(let i=0;i<ts.length;i++){await p.evaluate(t=>VID.frame(t),ts[i]);await p.screenshot({path:`${OUT}/f${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:92});if(i%60==0)console.log(i,'/',ts.length);}
console.log(errs.length?errs:'sem erros');await b.close();})();
