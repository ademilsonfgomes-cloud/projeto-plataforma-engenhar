import sys,json,math,uuid,base64,datetime
sys.path.insert(0,'/tmp/claude-0/tqs/py')
from ent import ents
import tqs2ifc as T
import pickle
MOD=pickle.load(open('/tmp/claude-0/est/model.pkl','rb'));TR=pickle.load(open('/tmp/claude-0/est/T.pkl','rb'))
REN={'P19':'P18','P27':'P26','P21':'P20','P28':'P27'}   # numeração das pranchas da casa de máquinas/caixa d'água -> cobertura
def mv(m,t,top):
    tp=lambda p:(p[0]+t[0],p[1]+t[1])
    P=[dict(q,poly=[tp(p) for p in q['poly']],circ=((tp(q['circ'][0]),q['circ'][1]) if q.get('circ') else None),born=False,name=(REN.get(q['name'],q['name']) if top else q['name'])) for q in m['P']]
    B=[dict(b,p0=tp(b['p0']),p1=tp(b['p1'])) for b in m['B']]
    L=[dict(l,poly=[tp(p) for p in l['poly']]) if 'poly' in l else l for l in m['L']]
    return P,B,L
ST=[]
for i,m in enumerate(MOD):
    P,B,L=mv(m,TR[i],m['z']>36)
    rep=5 if m['name']=='Tipo' else 1
    for k in range(rep):ST.append({'name':m['name'] if rep==1 else f"{m['name']} {k+1}",'z':round(m['z']+3.24*k,2),'P':P,'B':B,'L':L})
ZB0=-3.38

def rectdec(P):
    """pilar ortogonal em L/T/U -> retângulos (cortes nas abscissas dos vértices)"""
    from shapely.geometry import Polygon as SPg,box
    g=SPg(P).buffer(0)
    if len(P)<=5 or abs(g.area-g.envelope.area)<1:return [P]
    xs=sorted({round(x,1) for x,y in g.exterior.coords});out=[]
    for a,b in zip(xs,xs[1:]):
        c=g.intersection(box(a,-1e9,b,1e9))
        for gg in getattr(c,'geoms',[c]):
            if gg.area<1:continue
            x0,y0,x1,y1=gg.bounds
            if out and abs(out[-1][1]-y0)<.5 and abs(out[-1][3]-y1)<.5 and abs(out[-1][2]-x0)<.5:out[-1][2]=x1
            else:out.append([x0,y0,x1,y1])
    return [[(x0,y0),(x1,y0),(x1,y1),(x0,y1)] for x0,y0,x1,y1 in out]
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
    out=[q for q in NP if q['name']!='P?']
    for q in NP:
        if q['name']!='P?':continue
        g=SP(q['poly']).buffer(0);near=[o for o in out if SP(o['poly']).buffer(0).distance(g)<10]
        if not near:out.append(q);continue
        o=near[0];u=SP(o['poly']).buffer(0).union(g).buffer(0.5,join_style=2).buffer(-0.5,join_style=2)
        if u.geom_type=='Polygon' and u.area<=SP(o['poly']).area+g.area+50:
            o.update(poly=[tuple(c) for c in u.simplify(0.5).exterior.coords[:-1]])
        elif not any(SP(x['poly']).buffer(0).contains(g.buffer(-1)) for x in out):
            out.append(dict(q,name=o['name']))
    s['P']=out
print('contorno completado:',sorted(set(fix)))
for s in ST:
    r=[q for q in s['P'] if q['name']=='P?' or not dimok(q)]
    if r:print(' conferir',s['name'],[(q['name'],q['sec'],round(q['bx']),round(q['by']),q['lay']) for q in r])
# origem: canto inferior esquerdo dos pilares do térreo
OX,OY=3000,1400   # mesma origem do IFC extraído do TQS
m=lambda p:((p[0]-OX)/100,(p[1]-OY)/100)
def gid():
    c='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$';n=uuid.uuid4().int;s=''
    for i in range(22):s=c[n%64]+s;n//=64
    return s
def esc(t):
    t=t.replace("'","''")
    return ''.join(ch if ord(ch)<128 else '\\X2\\%04X\\X0\\'%ord(ch) for ch in t)
L=[];k=[0]
def add(s):
    k[0]+=1;L.append(f'#{k[0]}= {s};');return f'#{k[0]}'
def f(v):return ('%.6f'%v).rstrip('0').rstrip('.')+('' if '.' in ('%.6f'%v).rstrip('0') else '.') if False else repr(float(round(v,6)))
def pt(*v):return add('IFCCARTESIANPOINT(('+','.join(f(x) for x in v)+'))')
def dr(*v):return add('IFCDIRECTION(('+','.join(f(x) for x in v)+'))')
org=pt(0,0,0);Z=dr(0,0,1);X=dr(1,0,0);ax0=add(f'IFCAXIS2PLACEMENT3D({org},{Z},{X})')
own_p=add("IFCPERSON($,'','',$,$,$,$,$)");own_o=add("IFCORGANIZATION($,'Engenhar',$,$,$)");po=add(f'IFCPERSONANDORGANIZATION({own_p},{own_o},$)')
app=add(f"IFCAPPLICATION({own_o},'1.0','Pranchas de forma para IFC (Engenhar)','TQS2IFC')");oh=add(f'IFCOWNERHISTORY({po},{app},$,.NOTDEFINED.,$,$,$,0)')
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
    zb=ST[i-1]['z'] if i>0 else ZB0;za=ST[i+1]['z'] if i+1<len(ST) else s['z']+3
    for q in s['P']:
        if q['born']:continue   # nasce aqui: o lance entra no pavimento de cima
        z0,h=(zb-s['z'],s['z']-zb)
        if q.get('circ'):
            c,r=q['circ'];cc=m(c);prof=add(f"IFCCIRCLEPROFILEDEF(.AREA.,$,{add(f'IFCAXIS2PLACEMENT2D({pt(*cc)},$)')},{f(r/100)})")
            sec=f"Ø{round(2*r)}"
        else:
            sec=q['sec'] or f"{round(q['bx'])}x{round(q['by'])}"
            rects=rectdec(q['poly'])
            if len(rects)>1:
                for ri,R in enumerate(rects):
                    prof=polyprof([m(p) for p in R])
                    sol=add(f'IFCEXTRUDEDAREASOLID({prof},{add(f"IFCAXIS2PLACEMENT3D({pt(0,0,z0)},{Z},{X})")},{Z},{f(h)})')
                    lp=add(f'IFCLOCALPLACEMENT({lps},{ax0})')
                    items.append(add(f"IFCCOLUMN('{gid()}',{oh},'{esc(q['name'])}{'abc'[ri]} (pilar-parede)','Pilar. Concreto armado',$,{lp},{shape(sol)},$)"));cnt['P']+=1
                continue
            prof=polyprof([m(p) for p in q['poly']])
        sol=add(f'IFCEXTRUDEDAREASOLID({prof},{add(f"IFCAXIS2PLACEMENT3D({pt(0,0,z0)},{Z},{X})")},{Z},{f(h)})')
        lp=add(f'IFCLOCALPLACEMENT({lps},{ax0})')
        items.append(add(f"IFCCOLUMN('{gid()}',{oh},'{esc(q['name'])} ({esc(sec.replace('/','x'))})','{'Pilar que morre' if q['lay']==4 else 'Pilar'}. Concreto armado',$,{lp},{shape(sol)},$)"));cnt['P']+=1
    BB=list(s['B'])
    for q in s['P']:
        if q.get('circ'):continue
        for R in rectdec(q['poly']):
            xs=[p[0] for p in R];ys=[p[1] for p in R];dx_,dy_=max(xs)-min(xs),max(ys)-min(ys)
            lo,sh=max(dx_,dy_),min(dx_,dy_)
            if lo>=100 and lo>=4*sh:   # pilar-parede: apoio linear para as lajes
                cx,cy=(max(xs)+min(xs))/2,(max(ys)+min(ys))/2
                p0_,p1_=((min(xs),cy),(max(xs),cy)) if dx_>dy_ else ((cx,min(ys)),(cx,max(ys)))
                BB.append({'p0':p0_,'p1':p1_,'w':round(sh,1),'h':100.0,'name':q['name']+' pilar-parede'})
    for b in BB:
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
