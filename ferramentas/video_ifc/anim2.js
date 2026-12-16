// injetado na página do Engenhar Lajes depois de carregar o IFC: monta a cena do prédio a partir de IFCM.floors
window.VID=(function(){
const W=1080,H=1920,DIR=window.__VDIR;
const NL=window.__NL,NSLAB=NL.reduce((a,b)=>a+b,0);
const NAMES=['Térreo','Mezanino','Estacionamento','3º Pavimento','4º Pavimento','5º Pavimento','6º Pavimento','7º Pavimento','8º Pavimento','9º Pavimento','10º Pavimento','Cobertura','Casa de Máquinas','Caixa d\'Água','Cobertura da Caixa d\'Água'];
const T_B=2.6,DT=0.42,DROP=0.42,N=IFCM.floors.length,T_E=T_B+N*DT,T_APP=T_E+2.2,SC=window.__SC,SD=3.3,T_END=T_APP+SC.length*SD,T_TOT=T_END+5.0;
const f2=v=>v.toFixed(2).replace('.',',');
document.body.innerHTML='';document.body.style.cssText='margin:0;width:1080px;height:1920px;overflow:hidden;background:#0b1b2e';
const css=document.createElement('style');css.textContent=`
@font-face{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-Regular.otf)}
@font-face{font-family:I;font-weight:500;src:url(file:///usr/share/fonts/opentype/inter/Inter-Medium.otf)}
@font-face{font-family:I;font-weight:600;src:url(file:///usr/share/fonts/opentype/inter/Inter-SemiBold.otf)}
@font-face{font-family:I;font-weight:700;src:url(file:///usr/share/fonts/opentype/inter/Inter-Bold.otf)}
@font-face{font-family:I;font-weight:800;src:url(file:///usr/share/fonts/opentype/inter/Inter-ExtraBold.otf)}
*{box-sizing:border-box;margin:0}#V{position:absolute;inset:0;font-family:I,sans-serif;color:#fff;overflow:hidden;
background:radial-gradient(900px 1100px at 50% 55%,#13304f 0%,#0b1b2e 70%)}
#V .grid{position:absolute;inset:0;opacity:.10;background:repeating-linear-gradient(0deg,#7fb2ff 0 1px,transparent 1px 54px),repeating-linear-gradient(90deg,#7fb2ff 0 1px,transparent 1px 54px)}
#V canvas{position:absolute;left:0;top:0}
.L{position:absolute;left:0;right:0}
.hdr{top:70px;left:60px;right:60px;height:92px;border-radius:14px;background:rgba(32,63,104,.88);display:flex;align-items:center;padding:0 34px;gap:22px;font-size:30px;letter-spacing:1px;color:#dbe7f5;font-weight:500}
.hdr b{color:#f4c542;font-weight:800;font-size:40px;letter-spacing:1.5px}.hdr i{font-style:normal;color:#7f9bbd}
.lvl{top:205px;left:70px;display:flex;gap:26px;align-items:flex-start}
.lvl .n{font-size:150px;font-weight:800;color:#f4c542;line-height:.9;letter-spacing:-3px;min-width:200px}
.lvl .t{padding-top:14px}.lvl .t b{display:block;font-size:56px;font-weight:800;letter-spacing:.5px;text-transform:uppercase;line-height:1.05}
.lvl .t span{display:block;margin-top:14px;font-size:34px;color:#8ec5ff;font-weight:500;max-width:740px;line-height:1.3}
.prog{bottom:150px;left:70px;right:70px;display:flex;gap:8px}.prog div{flex:1;height:12px;border-radius:6px;background:#2a4566}.prog div.on{background:#f4c542}
.foot{bottom:78px;text-align:center;font-size:32px;color:#cfdcea;font-weight:500;letter-spacing:1px}.foot b{color:#f4c542}
.card{background:#fff;border-radius:28px;padding:34px 46px;box-shadow:0 20px 60px rgba(0,0,0,.45);display:inline-block}
.card img{width:430px;display:block}
.intro{top:0;bottom:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.intro .k{margin-top:90px;font-size:38px;letter-spacing:10px;color:#9fc3ea;font-weight:600}
.intro .nm{margin-top:10px;font-size:112px;font-weight:800;color:#f4c542;line-height:1.02;letter-spacing:-1px}
.intro .city{margin-top:34px;font-size:48px;font-weight:700;color:#fff;letter-spacing:2px}
.intro .city:before,.intro .city:after{content:'';display:inline-block;width:80px;height:3px;background:#f4c542;vertical-align:middle;margin:0 26px}
.intro .s{margin-top:44px;font-size:38px;color:#cfdcea;line-height:1.45}
.big{top:205px;text-align:center}.big b{display:block;font-size:110px;font-weight:800;color:#f4c542;letter-spacing:-1px}.big span{display:block;font-size:44px;font-weight:700;margin-top:6px}.big i{display:block;font-style:normal;font-size:34px;color:#8ec5ff;margin-top:18px;font-weight:500}
.app{top:410px;left:60px;right:60px;height:1270px;border-radius:22px;overflow:hidden;box-shadow:0 24px 70px rgba(0,0,0,.6);border:3px solid #2c5a8c;background:#0e2032}
.app img{position:absolute;max-width:none}
.apt{top:205px;left:70px;right:70px}.apt b{font-size:64px;font-weight:800;color:#f4c542;display:block}.apt span{font-size:34px;color:#8ec5ff;font-weight:500}
.cap{top:1500px;left:70px;right:70px;text-align:center;font-size:38px;font-weight:600;line-height:1.4}
.end{top:0;bottom:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.end .p{margin-top:70px;font-size:40px;letter-spacing:8px;color:#9fc3ea;font-weight:600}
.end .sw{font-size:104px;font-weight:800;color:#f4c542;line-height:1.05;letter-spacing:-1px}
.end .sl{margin-top:18px;font-size:40px;color:#fff;font-weight:600}
.end ul{list-style:none;padding:0;margin-top:56px;text-align:left;font-size:40px;line-height:1.75;color:#e5eef8}
.end li:before{content:'✓';color:#f4c542;font-weight:800;margin-right:22px}
.end .cta{margin-top:70px;background:#f4c542;color:#0b1b2e;font-weight:800;font-size:48px;padding:28px 70px;border-radius:60px}
.end .eng{margin-top:46px;font-size:34px;font-weight:700}.end .eng span{display:block;font-size:30px;color:#8ec5ff;font-weight:500;margin-top:8px}
`;document.head.appendChild(css);
const V=document.createElement('div');V.id='V';V.innerHTML=`<div class="grid"></div>`;document.body.appendChild(V);
const ren=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});ren.setPixelRatio(1);ren.setSize(W,H);ren.setClearColor(0x000000,0);V.appendChild(ren.domElement);
const el=(cls,html)=>{const d=document.createElement('div');d.className='L '+cls;d.innerHTML=html;V.appendChild(d);return d;};
// ---- textos
const lg=`file://${DIR}/logo.png`;
const intro=el('intro',`<div class="card"><img src="${lg}"></div><div class="k">EDIFÍCIO</div><div class="nm">SAINT<br>ETIENNE</div><div class="city">BETIM · MG</div><div class="s">Cálculo e detalhamento executivo<br>de todas as lajes</div>`);
const hdr=el('hdr',`<b>ENGENHAR</b><i>|</i>EDIFÍCIO SAINT ETIENNE`);
const lvl=el('lvl',`<div class="n">01</div><div class="t"><b></b><span></span></div>`);
const prog=el('prog',Array.from({length:N},()=>'<div></div>').join(''));
const foot=el('foot',`Betim · MG &nbsp;·&nbsp; <b>lajes maciças</b> · modelo IFC`);
const tot=IFCM.floors.reduce((s,F)=>s+(F.rooms||[]).length,0);
const big=el('big',`<b>${N} NÍVEIS</b><span>${NSLAB} lajes no modelo IFC</span><i>da fundação à caixa d'água · +${f2(IFCM.storeys[N-1].elev)} m</i>`);
const sh=el('lvl sh',`<div class="n">01</div><div class="t"><b></b><span></span></div>`);
const app=el('app','');const IM=SC.map(c=>{const i=document.createElement('img');i.src=`file://${DIR}/${c.img}`;i.style.cssText='position:absolute;left:0;top:0;transform-origin:0 0;opacity:0';app.appendChild(i);return i;});
const sprog=el('prog sp',[1,2,3,4,5].map(()=>'<div></div>').join(''));
const sfoot=el('foot',`Cálculo &nbsp;·&nbsp; Detalhamento &nbsp;·&nbsp; Pranchas &nbsp;·&nbsp; Memorial`);
const end=el('end',`<div class="card"><img src="${lg}"></div><div class="p">SOFTWARE</div><div class="sw">ENGENHAR<br>LAJES</div><div class="sl">do IFC à armação das lajes</div>
<ul><li>Importa o IFC do projeto</li><li>Cargas de uso e de paredes</li><li>Cálculo e flechas (NBR 6118)</li><li>Armaduras e pranchas PDF / DXF</li></ul><div class="cta">Fale com a Engenhar</div>`);
// ---- cena 3D a partir do IFC
const sc=new THREE.Scene();sc.add(new THREE.AmbientLight(0xffffff,0.58));const dl=new THREE.DirectionalLight(0xffffff,0.8);dl.position.set(40,90,55);sc.add(dl);const d2=new THREE.DirectionalLight(0xbfd8ff,0.3);d2.position.set(-50,30,-40);sc.add(d2);
const GR=[],box=new THREE.Box3();const GOLD=new THREE.Color(0xf4c542),CS=new THREE.Color(0xcfd8e2),CB=new THREE.Color(0x8fa1b3),CC=new THREE.Color(0x7b8c9d);
IFCM.floors.forEach((F,i)=>{const y=IFCM.storeys[i].elev,g=new THREE.Group();
 const ms=new THREE.MeshLambertMaterial({color:CS.clone(),transparent:true,opacity:1,side:THREE.DoubleSide}),mb=new THREE.MeshLambertMaterial({color:CB.clone(),transparent:true}),mc=new THREE.MeshLambertMaterial({color:CC.clone(),transparent:true}),me=new THREE.LineBasicMaterial({color:0x0b1622,transparent:true,opacity:.5});
 const prism=(poly,top,depth,m,ed)=>{if(!poly||poly.length<3||!(depth>0))return;const sh=new THREE.Shape(poly.map(p=>new THREE.Vector2(p[0],p[1])));const geo=new THREE.ExtrudeGeometry(sh,{depth,bevelEnabled:false});
  const o=new THREE.Mesh(geo,m);o.rotation.x=Math.PI/2;o.position.y=top;g.add(o);if(ed){const e=new THREE.LineSegments(new THREE.EdgesGeometry(geo,30),me);e.rotation.x=Math.PI/2;e.position.y=top;g.add(e);}};
 for(const r of (F.rooms||[]))prism(r.poly,y,(r.hcm||10)/100,ms,true);
 for(const s of (F.skipped||[]))if(s&&s.poly)prism(s.poly,y,0.1,ms,true);
 for(const b of (F.beams||[])){const dx=b.x2-b.x1,dz=b.y2-b.y1,L=Math.hypot(dx,dz);if(L<1e-3)continue;const o=new THREE.Mesh(new THREE.BoxGeometry(L+b.b,b.h,b.b),mb);o.position.set((b.x1+b.x2)/2,y-b.h/2,(b.y1+b.y2)/2);o.rotation.y=-Math.atan2(dz,dx);g.add(o);}
 for(const c of (F.cols||[]))prism(c.poly,y,Math.max(0.3,+c.below||3),mc,false);
 sc.add(g);g.updateMatrixWorld(true);box.expandByObject(g);GR.push({g,ms,mb,mc,me});});
const C=box.getCenter(new THREE.Vector3()),SZ=box.getSize(new THREE.Vector3());
const cam=new THREE.PerspectiveCamera(30,W/H,0.5,2000);
const ease=x=>1-Math.pow(1-Math.max(0,Math.min(1,x)),3),cl=x=>Math.max(0,Math.min(1,x)),fade=(t,a,b,d=.35)=>cl((t-a)/d)*cl((b-t)/d);
const sl=document.createElement('div');
function frame(t){
 // prédio
 const yTop=IFCM.storeys[N-1].elev;
 GR.forEach((G,i)=>{const t0=T_B+i*DT,k=(t-t0)/DROP,on=t>=t0;G.g.visible=on&&t<T_APP+0.6;
  G.g.position.y=on?14*(1-ease(k)):0;const a=cl(k*2.2);[G.ms,G.mb,G.mc].forEach(m=>m.opacity=a);G.me.opacity=.5*a;
  const gk=cl((t-t0-DROP)/0.6);G.ms.color.copy(GOLD).lerp(CS,gk);G.mb.color.copy(GOLD).lerp(CB,gk);});
 const cur=Math.max(0,Math.min(N-1,Math.floor((t-T_B)/DT)));
 const az=0.75+0.42*(t/T_APP)+(t>T_E?0.35*(t-T_E):0),fy=C.y,R=Math.max(SZ.y,SZ.x)*2.85;
 cam.position.set(C.x+R*Math.cos(az),fy+R*0.33,C.z+R*Math.sin(az));cam.lookAt(C.x,fy+SZ.y*0.10,C.z);cam.updateProjectionMatrix();
 const show3d=t>T_B-0.4&&t<T_APP+0.5;ren.domElement.style.opacity=t<T_APP?cl((t-T_B+0.4)/0.4):cl((T_APP+0.5-t)/0.5);
 if(show3d)ren.render(sc,cam);
 // textos
 intro.style.opacity=fade(t,-1,T_B-0.1,.45);intro.style.transform=`translateY(${(1-ease(t/0.8))*40}px)`;
 hdr.style.opacity=t<T_END?cl((t-T_B+0.3)/0.4):cl((T_END+0.3-t)/0.3);
 const lo=fade(t,T_B,T_E+0.5,.3);lvl.style.opacity=lo;
 if(t>=T_B){const i=cur,s=IFCM.storeys[i],nl=(IFCM.floors[i].rooms||[]).length+(IFCM.floors[i].skipped||[]).length;
  lvl.querySelector('.n').textContent=String(i+1).padStart(2,'0');lvl.querySelector('b').textContent=NAMES[i]||s.name;
  lvl.querySelector('span').textContent=`cota +${f2(s.elev)} m · ${NL[i]} laje${NL[i]>1?'s':''}`;
  const kk=cl((t-(T_B+i*DT))/0.25);lvl.style.transform=`translateX(${(1-ease(kk))*-30}px)`;}
 prog.style.opacity=fade(t,T_B,T_APP-0.2,.35);[...prog.children].forEach((d,i)=>d.className=t>=T_B+i*DT?'on':'');
 foot.style.opacity=fade(t,T_B,T_APP,.35);
 big.style.opacity=fade(t,T_E+0.5,T_APP-0.1,.4);
 const inS=t>=T_APP&&t<T_END+0.3;app.style.opacity=fade(t,T_APP,T_END,.4);sh.style.opacity=fade(t,T_APP,T_END,.35);sprog.style.opacity=sh.style.opacity;sfoot.style.opacity=sh.style.opacity;
 const k=Math.max(0,Math.min(SC.length-1,Math.floor((t-T_APP)/SD)));const CW=960,CH=1270;
 SC.forEach((c,i)=>{const im=IM[i],t0=T_APP+i*SD,u=cl((t-t0)/(SD+0.4));const op=i===k?cl((t-t0)/0.35):(i===k-1?cl((t0+SD+0.35-t)/0.35):0);im.style.opacity=op;if(!op||!im.naturalWidth)return;
  const e=x=>x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2,uu=e(u),z=c.z0+(c.z1-c.z0)*uu,fx=c.f0[0]+(c.f1[0]-c.f0[0])*uu,fy=c.f0[1]+(c.f1[1]-c.f0[1])*uu;
  const base=CW/im.naturalWidth,sc=base*z,w=im.naturalWidth*sc,h=im.naturalHeight*sc;let x=CW/2-fx*w,y=CH/2-fy*h;
  x=w<=CW?(CW-w)/2:Math.min(0,Math.max(CW-w,x));y=h<=CH?(CH-h)/2:Math.min(0,Math.max(CH-h,y));im.style.transform=`translate(${x}px,${y}px) scale(${sc})`;});
 const c=SC[k];sh.querySelector('.n').textContent=c.n;sh.querySelector('b').textContent=c.t;sh.querySelector('span').textContent=c.s;
 [...sprog.children].forEach((d,i)=>d.className=(t>=T_APP+SC.findIndex(q=>q.n===String(i+1).padStart(2,'0'))*SD)?'on':'');
 end.style.opacity=cl((t-T_END)/0.45);end.style.transform=`scale(${0.97+0.03*ease((t-T_END)/0.6)})`;
}
return {frame,T:T_TOT,fps:30};
})();
