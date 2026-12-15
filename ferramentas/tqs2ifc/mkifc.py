import sys,json,math,uuid,base64,datetime
sys.path.insert(0,'/tmp/claude-0/tqs/py')
from ent import ents
import tqs2ifc as T
D='/tmp/claude-0/tqs/dxf/'
# pavimento: (pasta DWG, nome, cota m, repetições, pé-direito)
PAV=[('Fundacao','Fundação',-3.38,1),('Terreo','Térreo',0.40,1),('Mezanino','Mezanino',3.28,1),('Estacionamento','Estacionamento',6.16,1),
     ('Tipo-1','Tipo-1',9.40,1),('TIPO','Tipo',12.64,5),('PAVTO_9','9º Pavimento',28.84,1),('PAVTO_10','Cobertura',32.16,1)]
ST=[]
for f,n,z,rep in PAV:
    E=ents(D+f+'.json');P=T.pillars(E);B=T.beams(E,P);L=T.slabs(E,P,B)
    for k in range(rep):ST.append({'name':n if rep==1 else f'{n} {k+1}','z':round(z+3.24*k,2),'P':P,'B':B,'L':L,'src':f})
# pilar desenhado em parte (encoberto por viga): usa o contorno completo do mesmo pilar em outro pavimento
from shapely.geometry import Polygon as SP
def dimok(q):
    sc=T.secparse(q.get('sec') or '')
    if not sc or not sc[1]:return bool(sc)
    b,h=sc[0],sc[1];return (abs(q['bx']-b)<2 and abs(q['by']-h)<2) or (abs(q['bx']-h)<2 and abs(q['by']-b)<2)
FULL={}
for s in ST:
    for q in s['P']:
        if q['name']!='P?' and dimok(q):FULL.setdefault((q['name'],q['sec']),q)
fix=[]
for s in ST:
    NP=[]
    for q in s['P']:
        if q['name']!='P?' and not dimok(q) and (q['name'],q['sec']) in FULL:
            o=FULL[(q['name'],q['sec'])]
            if SP(o['poly']).distance(SP(q['poly']))<5:
                q=dict(q,poly=o['poly'],bx=o['bx'],by=o['by'],circ=o.get('circ'));fix.append((s['name'],q['name']))
        NP.append(q)
    named=[SP(q['poly']).buffer(0) for q in NP if q['name']!='P?']
    s['P']=[q for q in NP if q['name']!='P?' or not any(g.distance(SP(q['poly']).buffer(0))<10 for g in named)]
print('contorno completado:',sorted(set(fix)))
for s in ST:
    r=[q for q in s['P'] if q['name']=='P?' or not dimok(q)]
    if r:print(' conferir',s['name'],[(q['name'],q['sec'],round(q['bx']),round(q['by']),q['lay']) for q in r])
# origem: canto inferior esquerdo dos pilares do térreo
xs=[p[0] for q in ST[1]['P'] for p in q['poly']];ys=[p[1] for q in ST[1]['P'] for p in q['poly']]
OX,OY=math.floor(min(xs)/100)*100,math.floor(min(ys)/100)*100
m=lambda p:((p[0]-OX)/100,(p[1]-OY)/100)
def gid():
    c='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$';n=uuid.uuid4().int;s=''
    for i in range(22):s=c[n%64]+s;n//=64
    return s
def esc(t):
    return ''.join(ch if ord(ch)<128 else '\\X2\\%04X\\X0\\'%ord(ch) for ch in t)
L=[];k=[0]
def add(s):
    k[0]+=1;L.append(f'#{k[0]}= {s};');return f'#{k[0]}'
def f(v):return ('%.6f'%v).rstrip('0').rstrip('.')+('' if '.' in ('%.6f'%v).rstrip('0') else '.') if False else repr(float(round(v,6)))
def pt(*v):return add('IFCCARTESIANPOINT(('+','.join(f(x) for x in v)+'))')
def dr(*v):return add('IFCDIRECTION(('+','.join(f(x) for x in v)+'))')
org=pt(0,0,0);Z=dr(0,0,1);X=dr(1,0,0);ax0=add(f'IFCAXIS2PLACEMENT3D({org},{Z},{X})')
own_p=add("IFCPERSON($,'','',$,$,$,$,$)");own_o=add("IFCORGANIZATION($,'Engenhar',$,$,$)");po=add(f'IFCPERSONANDORGANIZATION({own_p},{own_o},$)')
app=add(f"IFCAPPLICATION({own_o},'1.0','TQS para IFC (Engenhar)','TQS2IFC')");oh=add(f'IFCOWNERHISTORY({po},{app},$,.NOTDEFINED.,$,$,$,0)')
ctx=add(f"IFCGEOMETRICREPRESENTATIONCONTEXT($,'Model',3,1.E-05,{ax0},$)");body=add(f"IFCGEOMETRICREPRESENTATIONSUBCONTEXT('Body','Model',*,*,*,*,{ctx},$,.MODEL_VIEW.,$)")
u1=add('IFCSIUNIT(*,.LENGTHUNIT.,$,.METRE.)');u2=add('IFCSIUNIT(*,.AREAUNIT.,$,.SQUARE_METRE.)');u3=add('IFCSIUNIT(*,.VOLUMEUNIT.,$,.CUBIC_METRE.)');ua=add(f'IFCUNITASSIGNMENT(({u1},{u2},{u3}))')
proj=add(f"IFCPROJECT('{gid()}',{oh},'EDIFICIO SAINT ETIENNE',$,$,$,$,({ctx}),{ua})")
lp0=add(f'IFCLOCALPLACEMENT($,{ax0})');site=add(f"IFCSITE('{gid()}',{oh},'Terreno',$,$,{lp0},$,$,.ELEMENT.,$,$,$,$,$)")
lpb=add(f'IFCLOCALPLACEMENT({lp0},{ax0})');bld=add(f"IFCBUILDING('{gid()}',{oh},'EDIFICIO SAINT ETIENNE',$,$,{lpb},$,$,.ELEMENT.,$,$,$)")
add(f"IFCRELAGGREGATES('{gid()}',{oh},$,$,{proj},({site}))");add(f"IFCRELAGGREGATES('{gid()}',{oh},$,$,{site},({bld}))")
def shape(solid):
    r=add(f"IFCSHAPEREPRESENTATION({body},'Body','SweptSolid',({solid}))");return add(f'IFCPRODUCTDEFINITIONSHAPE($,$,({r}))')
def polyprof(P):
    ids=[pt(*p) for p in P];ids.append(ids[0]);pl=add('IFCPOLYLINE(('+','.join(ids)+'))');return add(f'IFCARBITRARYCLOSEDPROFILEDEF(.AREA.,$,{pl})')
stps=[];cnt={'P':0,'B':0,'L':0}
for i,s in enumerate(ST):
    lps=add(f'IFCLOCALPLACEMENT({lpb},{add(f"IFCAXIS2PLACEMENT3D({pt(0,0,s["z"])},{Z},{X})")})')
    sid=add(f"IFCBUILDINGSTOREY('{gid()}',{oh},'{esc(s['name'])}',$,$,{lps},$,$,.ELEMENT.,{f(s['z'])})");stps.append(sid);items=[]
    zb=ST[i-1]['z'] if i>0 else s['z']-1.5;za=ST[i+1]['z'] if i+1<len(ST) else s['z']+3
    for q in s['P']:
        if q['born']:continue   # nasce aqui: o lance entra no pavimento de cima
        z0,h=(zb-s['z'],s['z']-zb)
        if q.get('circ'):
            c,r=q['circ'];cc=m(c);prof=add(f"IFCCIRCLEPROFILEDEF(.AREA.,$,{add(f'IFCAXIS2PLACEMENT2D({pt(*cc)},$)')},{f(r/100)})")
            sec=f"Ø{round(2*r)}"
        else:
            prof=polyprof([m(p) for p in q['poly']]);sec=q['sec'] or f"{round(q['bx'])}x{round(q['by'])}"
        sol=add(f'IFCEXTRUDEDAREASOLID({prof},{add(f"IFCAXIS2PLACEMENT3D({pt(0,0,z0)},{Z},{X})")},{Z},{f(h)})')
        lp=add(f'IFCLOCALPLACEMENT({lps},{ax0})')
        items.append(add(f"IFCCOLUMN('{gid()}',{oh},'{esc(q['name'])} ({esc(sec.replace('/','x'))})','{'Pilar que morre' if q['lay']==4 else 'Pilar'}. Concreto armado',$,{lp},{shape(sol)},$)"));cnt['P']+=1
    for b in s['B']:
        p0,p1=m(b['p0']),m(b['p1']);Lb=math.dist(p0,p1)
        if Lb<0.05:continue
        u=((p1[0]-p0[0])/Lb,(p1[1]-p0[1])/Lb);bw,bh=b['w']/100,b['h']/100
        prof=add(f"IFCRECTANGLEPROFILEDEF(.AREA.,$,{add(f'IFCAXIS2PLACEMENT2D({pt(0,-bh/2)},{dr(1,0)})')},{f(bw)},{f(bh)})")
        pl=add(f'IFCAXIS2PLACEMENT3D({pt(p0[0],p0[1],0)},{dr(u[0],u[1],0)},{dr(-u[1],u[0],0)})')
        lp=add(f'IFCLOCALPLACEMENT({lps},{pl})')
        sol=add(f'IFCEXTRUDEDAREASOLID({prof},{ax0},{Z},{f(Lb)})')
        items.append(add(f"IFCBEAM('{gid()}',{oh},'{esc(b['name'])} ({round(b['w'])}x{round(b['h'])})','Retangular. Concreto armado','{round(b['w'])}x{round(b['h'])}',{lp},{shape(sol)},$)"));cnt['B']+=1
    for l in s['L']:
        if 'poly' not in l:continue
        h=l['h']/100;prof=polyprof([m(p) for p in l['poly']])
        lp=add(f'IFCLOCALPLACEMENT({lps},{add(f"IFCAXIS2PLACEMENT3D({pt(0,0,-h)},{Z},{X})")})')
        sol=add(f'IFCEXTRUDEDAREASOLID({prof},{ax0},{Z},{f(h)})')
        items.append(add(f"IFCSLAB('{gid()}',{oh},'{esc(l['name'])} ({round(l['h'])} cm)','Lajes maci\\X2\\00E7\\X0\\as','Maci\\X2\\00E7\\X0\\a h={round(l['h'])}',{lp},{shape(sol)},$,.FLOOR.)"));cnt['L']+=1
    if items:add(f"IFCRELCONTAINEDINSPATIALSTRUCTURE('{gid()}',{oh},$,$,({','.join(items)}),{sid})")
add(f"IFCRELAGGREGATES('{gid()}',{oh},$,$,{bld},({','.join(stps)}))")
H=f"""ISO-10303-21;
HEADER;
FILE_DESCRIPTION(('ViewDefinition [CoordinationView]'),'2;1');
FILE_NAME('EDIFICIO SAINT ETIENNE','{datetime.datetime.now().isoformat(timespec='seconds')}',(''),(''),'TQS2IFC','','');
FILE_SCHEMA(('IFC2X3'));
ENDSEC;
DATA;
"""
open(sys.argv[1],'w').write(H+'\n'.join(L)+'\nENDSEC;\nEND-ISO-10303-21;\n')
print(cnt,'origem',OX,OY)
for s in ST:print(s['name'],s['z'],len(s['P']),len(s['B']),len([l for l in s['L'] if 'poly' in l]),[l['name'] for l in s['L'] if 'poly' not in l])
