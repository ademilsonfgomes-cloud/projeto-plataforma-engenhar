import sys,json,math,re,collections
sys.path.insert(0,'/tmp/claude-0/arqpy');sys.path.insert(0,'/tmp/claude-0/tqs/py')
import reg,tqs2ifc as T
from ent import ents
import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import LineString,Polygon,Point,box as sbox
from shapely.ops import unary_union
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
R=json.load(open('/tmp/claude-0/arq/reg.json'))
D=reg.D;E=reg.E;LN=reg.LN
WT={'TJVAZ15':.18,'TJVAZ25':.30,'BLOCO14':.26,'BLOCO19':.32,'DryWall':.05,'PARAPEIT':.15}
def sample(S,step=4):
    P=[]
    for a,b in S:
        n=max(1,int(math.dist(a,b)/step))
        for k in range(n+1):P.append((a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n))
    return np.array(P)
def refine(A,Tsegs,dx,dy):
    kt=cKDTree(sample(Tsegs,2));pa=sample(A,6);best=None
    for ex in range(-12,13):
        for ey in range(-12,13):
            d,_=kt.query(pa+[dx+ex,dy+ey],distance_upper_bound=2.5);s=np.isfinite(d).sum()
            if best is None or s>best[0]:best=(s,dx+ex,dy+ey)
    return best[1],best[2]
def walls(S):
    """faixas de parede: pares de linhas paralelas a 7..32 cm com sobreposição"""
    V=[]
    for a,b in S:
        L=math.dist(a,b)
        if L<15:continue
        u=((b[0]-a[0])/L,(b[1]-a[1])/L)
        if u[0]<-1e-9 or (abs(u[0])<1e-9 and u[1]<0):a,b=b,a;u=(-u[0],-u[1])
        V.append((a,b,u,L))
    out=[]
    for i,(a,b,u,L) in enumerate(V):
        n=(-u[1],u[0]);best=None
        for j,(c,d,v,M) in enumerate(V):
            if j==i or abs(u[0]*v[1]-u[1]*v[0])>0.02:continue
            off=(c[0]-a[0])*n[0]+(c[1]-a[1])*n[1]
            if not(7<=off<=32):continue
            s0=(c[0]-a[0])*u[0]+(c[1]-a[1])*u[1];s1=(d[0]-a[0])*u[0]+(d[1]-a[1])*u[1]
            lo,hi=max(0,min(s0,s1)),min(L,max(s0,s1))
            if hi-lo<15:continue
            if best is None or off<best[0]:best=(off,lo,hi)
        if best:
            off,lo,hi=best
            p0=(a[0]+u[0]*lo,a[1]+u[1]*lo);p1=(a[0]+u[0]*hi,a[1]+u[1]*hi)
            q0=(p0[0]+n[0]*off,p0[1]+n[1]*off);q1=(p1[0]+n[0]*off,p1[1]+n[1]*off)
            out.append({'poly':Polygon([p0,p1,q1,q0]),'t':off,'ax':LineString([((p0[0]+q0[0])/2,(p0[1]+q0[1])/2),((p1[0]+q1[0])/2,(p1[1]+q1[1])/2)])})
    return out
def loads(Et):
    Ls=[e for e in Et if e['L']==139 and e['t']=='LN'];Tx=[e for e in Et if e['t']=='TX' and e['L']==146]
    out=[]
    for l in Ls:
        a,b=l['pts'][0],l['pts'][1];L=math.dist(a,b)
        if L<1:continue
        u=((b[0]-a[0])/L,(b[1]-a[1])/L);n=(-u[1],u[0]);best=None
        for t in Tx:
            r=t.get('rot') or 0;d=(math.cos(r),math.sin(r))
            if abs(d[0]*u[1]-d[1]*u[0])>0.05:continue
            dx,dy=t['p'][0]-a[0],t['p'][1]-a[1];perp=abs(dx*n[0]+dy*n[1]);al=dx*u[0]+dy*u[1]
            if perp>25 or al<-30 or al>L+30:continue
            if best is None or perp<best[0]:best=(perp,t['s'])
        out.append({'a':a,'b':b,'L':L,'s':best[1] if best else None})
    # trechos sem texto herdam do vizinho colinear encostado
    for it in range(4):
        for o in out:
            if o['s']:continue
            for q in out:
                if q is o or not q['s']:continue
                if min(math.dist(p,r) for p in (o['a'],o['b']) for r in (q['a'],q['b']))<2:
                    u=(o['b'][0]-o['a'][0],o['b'][1]-o['a'][1]);v=(q['b'][0]-q['a'][0],q['b'][1]-q['a'][1])
                    if abs(u[0]*v[1]-u[1]*v[0])<1e-3*math.hypot(*u)*math.hypot(*v):o['s']=q['s'];break
    for o in out:
        s=o['s'] or '';o['ls']=LineString([o['a'],o['b']])
        m=re.match(r'CL\s+(\S+)\s+H\s*([\d.]+)',s);m2=re.match(r'CL\s+([\d.]+)\s*tf/m',s)
        if m and m.group(1) in WT:o['tipo']=m.group(1);o['H']=float(m.group(2));o['tfm']=WT[m.group(1)]*float(m.group(2))
        elif m2:o['tipo']='CARGA';o['H']=None;o['tfm']=float(m2.group(1))
        else:o['tipo']='?';o['H']=None;o['tfm']=None
    return out
def run(name):
    r=R[name];Et=ents('/tmp/claude-0/tqs/dxf/'+r['tqs']+'.json')
    A=reg.arch_segs(r['box'],{'06','03'})
    Tsg=reg.tqs_segs('/tmp/claude-0/tqs/dxf/'+r['tqs']+'.json',{1,2,3,4})
    dx,dy=refine(A,Tsg,r['dx'],r['dy']);r['dx'],r['dy']=dx,dy
    sh=lambda S:[((a[0]+dx,a[1]+dy),(b[0]+dx,b[1]+dy)) for a,b in S]
    A=sh(A);Aall=sh(reg.arch_segs(r['box'],{'02','005','01','04','5','10'}))
    # portas: arcos da camada 02 com raio de folha de porta
    doors=[]
    for e in E:
        if e['own'] in (None,18446744073709542859) and e['t']=='ARC' and LN.get(str(e['L'])) in ('02','06','03') and 55<=e['r']<=110:
            c=e['c']
            if r['box'][0]<=c[0]<=r['box'][1] and r['box'][2]<=c[1]<=r['box'][3]:
                cc=(c[0]+dx,c[1]+dy);a0,a1=e['a'];a1=a1+2*math.pi if a1<a0 else a1
                pts=[cc]+[(cc[0]+e['r']*math.cos(a0+(a1-a0)*k/8),cc[1]+e['r']*math.sin(a0+(a1-a0)*k/8)) for k in range(9)]
                doors.append(Polygon(pts).buffer(0))
    W=walls(A);WU=unary_union([w['poly'] for w in W]).buffer(2.5)
    P=T.pillars(Et);B=T.beams(Et,P);LD=loads(Et)
    BU=unary_union([s['sh'] for s in B]) if B else Polygon()
    res={'pilares':[],'carga_sem_parede':[],'parede_sem_carga_laje':[],'parede_sem_carga_viga':[],'espessura':[],'tqs_load_total_m':0,'arq_walls_m':0}
    # 1) pilares
    for q in P:
        pg=Polygon(q['poly']).buffer(0)
        if pg.area<1:continue
        out=pg.difference(WU);fr=out.area/pg.area
        hitd=any(pg.intersects(dp) for dp in doors)
        if (fr>0.2 and out.area>150) or hitd:
            c=pg.centroid;res['pilares'].append({'nome':q['name'],'sec':q['sec'],'fora_da_parede_%':round(fr*100),'porta':hitd,'xy':(round(c.x),round(c.y)),'lay':q['lay']})
    # 2) carga TQS sem parede no arquitetônico
    WA=[w for w in W]
    for o in LD:
        res['tqs_load_total_m']+=o['L']/100
        if o['L']<20:continue
        ls=o['ls'];cov=0
        near=[w for w in WA if w['ax'].distance(ls)<15]
        if near:
            U=unary_union([w['poly'].buffer(6) for w in near]);cov=ls.intersection(U).length/ls.length
        if cov<0.5:res['carga_sem_parede'].append({'texto':o['s'],'L_m':round(o['L']/100,2),'coberto_%':round(cov*100),'a':(round(o['a'][0]),round(o['a'][1])),'b':(round(o['b'][0]),round(o['b'][1]))})
    # 3) parede do arquitetônico sem carga no TQS
    LU=unary_union([o['ls'].buffer(14) for o in LD]) if LD else Polygon()
    for w in W:
        L=w['ax'].length;res['arq_walls_m']+=L/100
        if L<40:continue
        cov=w['ax'].intersection(LU).length/L
        if cov>0.5:
            # espessura compatível com o tipo lançado
            o=min(LD,key=lambda o:o['ls'].distance(w['ax']))
            if o['tipo'] in ('TJVAZ15','BLOCO14') and w['t']>22 or o['tipo'] in('TJVAZ25','BLOCO19') and w['t']<16:
                res['espessura'].append({'texto':o['s'],'t_arq_cm':round(w['t']),'L_m':round(L/100,2),'xy':(round(w['ax'].centroid.x),round(w['ax'].centroid.y))})
            continue
        onb=w['ax'].intersection(BU.buffer(5)).length/L if not BU.is_empty else 0
        it={'t_cm':round(w['t']),'L_m':round(L/100,2),'xy':(round(w['ax'].centroid.x),round(w['ax'].centroid.y)),'ax':list(w['ax'].coords)}
        (res['parede_sem_carga_viga'] if onb>0.6 else res['parede_sem_carga_laje']).append(it)
    # junta trechos repetidos (duas faces pareadas geram a mesma faixa)
    def dedup(L,key):
        out=[]
        for x in L:
            if not any(math.dist(x[key],y[key])<10 and abs(x['L_m']-y['L_m'])<0.1 for y in out):out.append(x)
        return out
    res['parede_sem_carga_laje']=dedup(res['parede_sem_carga_laje'],'xy');res['parede_sem_carga_viga']=dedup(res['parede_sem_carga_viga'],'xy')
    # figura
    fig,ax=plt.subplots(figsize=(26,26))
    ax.add_collection(LineCollection(Aall,lw=.25,color='#c8c8c8'));ax.add_collection(LineCollection(A,lw=.6,color='#444'))
    for e in Et:
        if e['t'] in('PL','LN') and e['L']==1:ax.plot([p[0] for p in e['pts']],[p[1] for p in e['pts']],color='#3b82f6',lw=.7)
    for q in P:
        pp=q['poly']+[q['poly'][0]];ax.fill([p[0] for p in pp],[p[1] for p in pp],color='#f59e0b',alpha=.9);ax.text(q['poly'][0][0]+3,q['poly'][0][1]-14,q['name'],fontsize=8,color='#92400e')
    for o in LD:ax.plot([o['a'][0],o['b'][0]],[o['a'][1],o['b'][1]],color='#16a34a',lw=2.2,alpha=.7)
    for x in res['carga_sem_parede']:ax.plot([x['a'][0],x['b'][0]],[x['a'][1],x['b'][1]],color='#dc2626',lw=5,alpha=.8)
    for x in res['parede_sem_carga_laje']:c=x['ax'];ax.plot([c[0][0],c[1][0]],[c[0][1],c[1][1]],color='#a21caf',lw=5,alpha=.8)
    for x in res['parede_sem_carga_viga']:c=x['ax'];ax.plot([c[0][0],c[1][0]],[c[0][1],c[1][1]],color='#0ea5e9',lw=4,alpha=.6)
    for i,x in enumerate(res['pilares']):ax.add_patch(plt.Circle(x['xy'],45,fill=False,color='r',lw=2.5));ax.text(x['xy'][0]+50,x['xy'][1]+40,f"{x['nome']}",color='r',fontsize=12,weight='bold')
    ax.autoscale();ax.set_aspect('equal');ax.set_title(f"{name} (arq.) x {r['tqs']} (TQS)  —  verde: carga de parede TQS · vermelho: carga TQS sem parede no arq. · roxo: parede do arq. sobre laje sem carga · azul-claro: parede sobre viga sem carga · círculo: pilar fora da parede/porta",fontsize=11)
    plt.savefig(f'/tmp/claude-0/arq/cmp_{r["tqs"]}.png',dpi=55,bbox_inches='tight');plt.close()
    for k in ('parede_sem_carga_laje','parede_sem_carga_viga'):
        for x in res[k]:x.pop('ax',None)
    return res
if __name__=='__main__':
    OUT={}
    for n in (sys.argv[1:] or R.keys()):
        res=run(n);OUT[n]=res
        print('##',n,R[n]['tqs'],'dx,dy',R[n]['dx'],R[n]['dy'],'| carga TQS %.0f m | paredes arq %.0f m'%(res['tqs_load_total_m'],res['arq_walls_m']))
        print('  pilares:',len(res['pilares']),res['pilares'][:12])
        print('  carga sem parede:',len(res['carga_sem_parede']),'(%.1f m)'%sum(x['L_m'] for x in res['carga_sem_parede']))
        print('  parede s/ carga sobre laje:',len(res['parede_sem_carga_laje']),'(%.1f m)'%sum(x['L_m'] for x in res['parede_sem_carga_laje']))
        print('  parede s/ carga sobre viga:',len(res['parede_sem_carga_viga']),'(%.1f m)'%sum(x['L_m'] for x in res['parede_sem_carga_viga']))
        print('  espessura:',res['espessura'][:5])
    json.dump(OUT,open('/tmp/claude-0/arq/cmp.json','w'),indent=1,default=str);json.dump(R,open('/tmp/claude-0/arq/reg.json','w'),indent=1)
