"""Paredes do arquitetônico FINAL -> cargas lineares sobre as lajes do modelo REV.0009 (coordenadas do IFC, m)."""
import json,sys,math,pickle,collections
sys.path.insert(0,'/tmp/claude-0/arqpy');sys.path.insert(0,'/tmp/claude-0/tqs/py')
import reg,cmp
from shapely.geometry import Polygon,LineString,MultiLineString
from shapely.ops import unary_union
R=json.load(open('/tmp/claude-0/arq/reg.json'))
M=pickle.load(open('/tmp/claude-0/est/model.pkl','rb'));TR=pickle.load(open('/tmp/claude-0/est/T.pkl','rb'))
OX,OY=3000,1400
# planta arq -> (índice do nível no modelo, pé-direito até o nível de cima)
MAP={'Térreo':(0,2.88),'Mezaninos':(1,2.88),'Pilotis':(2,3.24),'3º pav':(3,3.24),'Tipo 4º-8º':(4,3.24),'9º pav':(5,3.24),'10º pav':(6,3.60)}
WT={'DRYWALL':0.05,'TJVAZ15':0.18,'TJVAZ25':0.30}
def tipo(t):
    if t<=12:return 'DRYWALL'
    if t<=22:return 'TJVAZ15'
    return 'TJVAZ25'
OUT={};REP={}
for an,(k,dz) in MAP.items():
    r=R[an];m=M[k];T=TR[k]
    S=[((a[0]+r['dx'],a[1]+r['dy']),(b[0]+r['dx'],b[1]+r['dy'])) for a,b in reg.arch_segs(r['box'],{'06'})]
    W=cmp.walls(S)
    # agrupa por eixo (ortogonal) e espessura, une intervalos
    G=collections.defaultdict(list)
    for w in W:
        (x0,y0),(x1,y1)=w['ax'].coords
        if abs(x1-x0)<1:G[('V',round((x0+x1)/2),round(w['t']))].append(sorted((y0,y1)))
        elif abs(y1-y0)<1:G[('H',round((y0+y1)/2),round(w['t']))].append(sorted((x0,x1)))
    # lajes e vigas no referencial TQS (cm)
    tp=lambda p:(p[0]+T[0],p[1]+T[1])
    SL=unary_union([Polygon([tp(p) for p in l['poly']]).buffer(0) for l in m['L'] if 'poly' in l])
    BX=[]
    for b in m['B']:
        u=b['u'];n=(-u[1],u[0]);hw=b['w']/2+3;p0=tp(b['p0']);p1=tp(b['p1'])
        BX.append(Polygon([(p0[0]+n[0]*hw-u[0]*3,p0[1]+n[1]*hw-u[1]*3),(p1[0]+n[0]*hw+u[0]*3,p1[1]+n[1]*hw+u[1]*3),(p1[0]-n[0]*hw+u[0]*3,p1[1]-n[1]*hw+u[1]*3),(p0[0]-n[0]*hw-u[0]*3,p0[1]-n[1]*hw-u[1]*3)]))
    for q in m['P']:BX.append(Polygon([tp(p) for p in q['poly']]).buffer(3))
    BU=unary_union(BX);ok=SL.difference(BU)
    L=[];tot=collections.Counter()
    for (o,c,t),iv in G.items():
        iv.sort();mg=[]
        for a,b in iv:
            if mg and a<=mg[-1][1]+2:mg[-1][1]=max(mg[-1][1],b)
            else:mg.append([a,b])
        for a,b in mg:
            ln=LineString([(c,a),(c,b)]) if o=='V' else LineString([(a,c),(b,c)])
            g=ln.intersection(ok)
            for s in getattr(g,'geoms',[g]):
                if s.is_empty or s.geom_type!='LineString' or s.length<30:continue
                ty=tipo(t);H=round(dz-0.07,2) if ty=='DRYWALL' else round(dz-0.32,2)
                p=round(WT[ty]*H*10,2)   # kN/m
                (xa,ya),(xb,yb)=s.coords[0],s.coords[-1]
                L.append({'X1':(xa-OX)/100,'Y1':(ya-OY)/100,'X2':(xb-OX)/100,'Y2':(yb-OY)/100,'t':round(t/100,2),'p':p,'nome':f'{ty} H{H:.2f}'.replace('.',',')})
                tot[ty]+=s.length/100
    OUT[m['name']]=L;REP[m['name']]={k2:round(v,1) for k2,v in tot.items()}
    print(m['name'],an,len(L),'paredes',REP[m['name']])
json.dump(OUT,open('/tmp/claude-0/est/walls.json','w'),ensure_ascii=False)
