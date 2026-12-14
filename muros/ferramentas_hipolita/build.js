const fs=require('fs');
const base=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const X0=-1623.8,Y0=-339.5,P=(x,y)=>({x:+(x-X0).toFixed(1),y:+(-(y-Y0)).toFixed(1)});
const R={NE:P(-1623.8,-339.5),SE:P(-1623.8,-1194.9),SW:P(-2147.8,-1194.9),NW:P(-2147.8,-328.2)};
const E={NE:P(-1221.8,-1852.4),SE:P(-1221.8,-2229.4),SW:P(-1411.5,-2229.4),NW:P(-1411.5,-1852.4)};
const pts=[R.NW,R.NE,R.SE,R.SW,R.NW,E.NW,E.NE,E.SE,E.SW,E.NW];
const seg=(num,n,spans,h,cx,cy,skip)=>{const L=spans.reduce((a,b)=>a+b,0);const p={wallLength:(L/100).toFixed(3),wallPillars:String(n),wallBeamWidth:'20',wallBeamHeight:'40',wallColX:String(cx),wallColY:String(cy),wallHeight:String(h),wallSlope:'0',wallSoil:'right',wallSoilLevel:'',wallFrontLevel:'',wallNum:String(num),wallSoilMax:''};if(skip)p.wallSkip='1';
 return {parameters:p,profile:{top:Array(n).fill(h+40),base:Array(n-1).fill(0),pts:[],soil:Array(n-1).fill(h)},spans}};
const segs=[
 seg(5,3,[250.0,274.1],250,40,20),
 seg(6,4,[348.2,310.1,197.1],250,20,30),
 seg(7,3,[268.8,255.2],250,20,30),
 seg(8,4,[264.5,334.3,267.9],250,20,30),
 seg(13,2,[Math.hypot(E.NW.x-R.NW.x,E.NW.y-R.NW.y)],250,20,20,true),
 seg(9,2,[189.7],150,40,15),
 seg(10,3,[188.0,189.0],150,15,40),
 seg(11,2,[189.7],150,40,15),
 seg(12,3,[189.0,188.0],150,15,40),
];
// conferência: comprimento dos pontos x soma dos vãos
segs.forEach((s,i)=>{const a=pts[i],b=pts[i+1],L=Math.hypot(b.x-a.x,b.y-a.y),S=s.spans.reduce((p,q)=>p+q,0);if(Math.abs(L-S)>1)console.error('seg',i,'L',L.toFixed(1),'spans',S.toFixed(1))});
const names=['P1','P2','P3','P9','P13','V2/V15','P18','P15','P12','P8','P29','P28','P36','P40','P39','P35'];
const d=JSON.parse(JSON.stringify(base));
d.wall.points=pts;d.wall.segments=segs;d.wall.active=0;d.wall.finished=true;d.wall.parameters=segs[0].parameters;
d.elevationSettings.pillarNames=Object.fromEntries(names.map((n,i)=>[String(i+1),n]));
delete d.sheet;d.planRefs=[];d.foundationOverrides={};
d.stampData={...d.stampData,date:'14/12/2026',revision:'00'};
d.projectRevisions=[];d.elevationSettings.oneSheet=true;d.elevationSettings.bubbleOut=true;d.sheetNumbering={start:1,total:0};d.extraDetailOffsets={};d.detailScale={};d.detailSheetK={};
fs.writeFileSync(process.argv[3],JSON.stringify(d,null,1));
console.log('ok',pts.length,segs.length);
