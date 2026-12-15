import sys,math,re,json,collections
sys.path.insert(0,'/tmp/claude-0/tqs/py')
from ent import ents
import numpy as np
from scipy import ndimage
from shapely.geometry import Polygon,box,Point
from shapely.ops import unary_union

EXC={6,53,118,123,133,135,138,139,142,143,145,146}   # cargas, cotas, hachuras, X de vazio
def segs(E,layers,exc=False):
    S=[]
    for e in E:
        if ((e['L'] not in EXC) if exc else (e['L'] in layers)) and e['t'] in('PL','LN'):
            P=e['pts']+([e['pts'][0]] if e.get('closed') and e['pts'] else [])
            for a,b in zip(P,P[1:]):
                if math.dist(a,b)>0.5:S.append((a,b))
    return S

def secparse(s):
    m=re.match(r'\s*\{?\s*(\d+(?:\.\d+)?)\s*(?:/\s*(\d+(?:\.\d+)?))?',s or '')
    if not m:return None
    return (float(m.group(1)),float(m.group(2)) if m.group(2) else None,s.strip().startswith('{'))

def pillars(E):
    polys=[]
    for e in E:
        if e['t']=='PL' and e['L'] in(2,3,4) and len(e['pts'])>=3:
            P=[p for p in e['pts']]
            if math.dist(P[0],P[-1])<.5:P=P[:-1]
            if len(P)>=3:polys.append({'poly':P,'born':e['L']==2,'lay':e['L'],'circ':None})
        if e['t']=='CI' and e['L'] in(2,3,4):
            c,r=e['c'],e['r'];polys.append({'poly':[(c[0]+r*math.cos(k*math.pi/8),c[1]+r*math.sin(k*math.pi/8)) for k in range(16)],'born':e['L']==2,'lay':e['L'],'circ':(c,r)})
    # nome (cam. 9) + seção (cam. 12) logo abaixo
    N=[e for e in E if e['t']=='TX' and e['L']==9];S=[e for e in E if e['t']=='TX' and e['L']==12]
    labs=[]
    for n in N:
        best=min(S,key=lambda s:abs(s['p'][0]-n['p'][0])+abs(n['p'][1]-s['p'][1]-18)*1.0,default=None)
        sec=secparse(best['s']) if best and abs(best['p'][0]-n['p'][0])<5 and abs(n['p'][1]-best['p'][1])<40 else None
        labs.append((n['s'],n['p'],sec,best['s'] if best else ''))
    for q in polys:
        xs=[p[0] for p in q['poly']];ys=[p[1] for p in q['poly']]
        q['bx'],q['by']=max(xs)-min(xs),max(ys)-min(ys);q['sh']=Polygon(q['poly']).buffer(0)
    used=set();out=[]
    cand=[]
    for li,(nm,p,sec,st) in enumerate(labs):
        for qi,q in enumerate(polys):
            d=q['sh'].distance(Point(p))
            ok=1
            if sec:
                b,h,circ=sec
                if circ:ok=abs(q['bx']-b)<2
                elif h:ok=(abs(q['bx']-b)<2 and abs(q['by']-h)<2) or (abs(q['bx']-h)<2 and abs(q['by']-b)<2)
            cand.append((d+(0 if ok else 500),li,qi))
    cand.sort();ln=set()
    for d,li,qi in cand:
        if li in ln or qi in used or d>560:continue
        if d>=500 and d-500>60:continue
        ln.add(li);used.add(qi);q=polys[qi];q['name']=labs[li][0];q['sec']=labs[li][3]
    for qi,q in enumerate(polys):
        if 'name' not in q:q['name']='P?';q['sec']=''
        out.append(q)
    return out

MAXW=66
def beams(E,pil):
    S=[]
    for a,b in segs(E,{1}):
        L=math.dist(a,b);u=((b[0]-a[0])/L,(b[1]-a[1])/L)
        if u[0]<-1e-9 or (abs(u[0])<1e-9 and u[1]<0):a,b=b,a;u=(-u[0],-u[1])
        S.append((a,b,u,L))
    # índice simples
    res=[]
    for i,(a,b,u,L) in enumerate(S):
        n=(-u[1],u[0]);best={1:None,-1:None}
        for j,(c,d,v,M) in enumerate(S):
            if i==j or abs(u[0]*v[1]-u[1]*v[0])>0.01:continue
            off=(c[0]-a[0])*n[0]+(c[1]-a[1])*n[1]
            if not(9<=abs(off)<=MAXW):continue
            t0=0;t1=L;s0=(c[0]-a[0])*u[0]+(c[1]-a[1])*u[1];s1=(d[0]-a[0])*u[0]+(d[1]-a[1])*u[1]
            lo,hi=max(t0,min(s0,s1)),min(t1,max(s0,s1))
            if hi-lo<5:continue
            sg=1 if off>0 else -1
            if best[sg] is None or abs(off)<abs(best[sg][0]):best[sg]=(off,lo,hi,j)
        for sg,v in best.items():
            if v is None:continue
            off,lo,hi,j=v
            if j<i and S[j] is not None:  # evita duplicar o par (só i<j); confere se j também escolhe i
                pass
            res.append((i,j,off,lo,hi))
    # dedup: par (min,max)
    seen={};strips=[]
    for i,j,off,lo,hi in res:
        k=(min(i,j),max(i,j))
        if k in seen:continue
        seen[k]=1;a,b,u,L=S[i];n=(-u[1],u[0]);w=abs(off)
        p0=(a[0]+u[0]*lo+n[0]*off/2,a[1]+u[1]*lo+n[1]*off/2);p1=(a[0]+u[0]*hi+n[0]*off/2,a[1]+u[1]*hi+n[1]*off/2)
        strips.append({'p0':p0,'p1':p1,'u':u,'w':round(w,1)})
    # descarta faixas dentro de pilares
    P=unary_union([q['sh'] for q in pil]) if pil else None
    st2=[]
    for s in strips:
        ln=Polygon([(s['p0'][0]-s['u'][1]*s['w']/2,s['p0'][1]+s['u'][0]*s['w']/2),(s['p1'][0]-s['u'][1]*s['w']/2,s['p1'][1]+s['u'][0]*s['w']/2),(s['p1'][0]+s['u'][1]*s['w']/2,s['p1'][1]-s['u'][0]*s['w']/2),(s['p0'][0]+s['u'][1]*s['w']/2,s['p0'][1]-s['u'][0]*s['w']/2)])
        if P is not None and ln.area>0 and ln.intersection(P).area/ln.area>.5:continue
        s['sh']=ln;st2.append(s)
    # junta colineares de mesma largura que se tocam/sobrepõem (vãos interrompidos)
    st2.sort(key=lambda s:(round(math.atan2(s['u'][1],s['u'][0]),3),))
    merged=True
    while merged:
        merged=False
        for i in range(len(st2)):
            for j in range(i+1,len(st2)):
                A,B=st2[i],st2[j]
                if abs(A['w']-B['w'])>1 or abs(A['u'][0]*B['u'][1]-A['u'][1]*B['u'][0])>0.003:continue
                n=(-A['u'][1],A['u'][0])
                if abs((B['p0'][0]-A['p0'][0])*n[0]+(B['p0'][1]-A['p0'][1])*n[1])>1.5:continue
                pr=lambda p:(p[0]-A['p0'][0])*A['u'][0]+(p[1]-A['p0'][1])*A['u'][1]
                a0,a1=0,pr(A['p1']);b0,b1=sorted((pr(B['p0']),pr(B['p1'])))
                if b0>a1+1 or b1<a0-1:continue
                lo,hi=min(a0,b0),max(a1,b1)
                A['p0']=(A['p0'][0]+A['u'][0]*lo,A['p0'][1]+A['u'][1]*lo);A['p1']=(A['p0'][0]+A['u'][0]*(hi-lo),A['p0'][1]+A['u'][1]*(hi-lo))
                st2.pop(j);merged=True;break
            if merged:break
    # rótulos de vão (cam. 8) com sua seção (cam. 11, ao lado)
    from shapely.geometry import LineString
    N=[e for e in E if e['t']=='TX' and e['L']==8];SC=[e for e in E if e['t']=='TX' and e['L']==11];usedS=set()
    def lined(n,c):
        r=n.get('rot') or 0;d=(math.cos(r),math.sin(r));dx,dy=c['p'][0]-n['p'][0],c['p'][1]-n['p'][1]
        perp=abs(-dx*d[1]+dy*d[0]);al=abs(dx*d[0]+dy*d[1])
        if abs((c.get('rot') or 0)-r)<0.05 and perp<3 and al<260:return al
        return math.hypot(dx,dy)+300 if math.hypot(dx,dy)<80 else 1e9
    pairs=sorted(((lined(n,c),i,j) for i,n in enumerate(N) for j,c in enumerate(SC)),key=lambda x:x[0]);gotN=set()
    for d,i,j in pairs:
        if i in gotN or j in usedS or d>1e8:continue
        gotN.add(i);usedS.add(j);N[i]['sec']=secparse(SC[j]['s'])
    for t in N:
        r=t.get('rot') or 0;t['d']=(math.cos(r),math.sin(r))
    roots=[t for t in N if re.match(r'^[VB]\d+',t['s'])]
    for t in N:
        if t in roots:t['root']=re.sub(r'[a-z]$','',t['s']);continue
        best=None
        for r in roots:
            if abs(t['d'][0]*r['d'][1]-t['d'][1]*r['d'][0])>0.05:continue
            perp=abs((t['p'][0]-r['p'][0])*-t['d'][1]+(t['p'][1]-r['p'][1])*t['d'][0])
            along=(t['p'][0]-r['p'][0])*t['d'][0]+(t['p'][1]-r['p'][1])*t['d'][1]
            if perp>80 or along<0:continue
            sc=along+(0 if perp<3 else 5000+perp)
            if best is None or sc<best[0]:best=(sc,r)
        t['root']=re.sub(r'[a-z]$','',best[1]['s']) if best else '?'
    for s in st2:
        L=math.dist(s['p0'],s['p1']);u=s['u'];n=(-u[1],u[0]);best=None
        for t in N:
            if abs(t['d'][0]*u[1]-t['d'][1]*u[0])>0.1 and L>60:continue
            dx,dy=t['p'][0]-s['p0'][0],t['p'][1]-s['p0'][1];perp=abs(dx*n[0]+dy*n[1]);al=dx*u[0]+dy*u[1]
            out=max(0,-al,al-L)
            if perp>max(40,s['w']/2+30) or out>150:continue
            sc=perp+out*0.5+(0 if (t.get('sec') and abs(t['sec'][0]-s['w'])<1.5) else 60)
            if best is None or sc<best[0]:best=(sc,t)
        if best:
            t=best[1];s['name']=t['root'];s['h']=t['sec'][1] if t.get('sec') and t['sec'][1] and abs(t['sec'][0]-s['w'])<1.5 and (t['sec'][1]>12 or t['root'].startswith('B')) else None
        else:s['name']='V?';s['h']=None
    # sem rótulo próprio: herda de trecho colinear/encostado com mesmo b
    for it in range(3):
        for s in st2:
            if s['h'] and s['name']!='V?':continue
            for o in st2:
                if o is s or not o['h'] or abs(o['w']-s['w'])>1:continue
                if min(math.dist(p,q) for p in (s['p0'],s['p1']) for q in (o['p0'],o['p1']))<60 and abs(s['u'][0]*o['u'][1]-s['u'][1]*o['u'][0])<0.4:
                    if s['name']=='V?':s['name']=o['name']
                    if not s['h']:s['h']=o['h']
                    break
    for s in st2:
        if not s['h']:s['h']=50.0;s['hguess']=1
    # descarta 'vigas' falsas: vão entre duas vigas paralelas (faces de vigas vizinhas) e retalhos curtos
    def spurious(s):
        L=math.dist(s['p0'],s['p1'])
        if L<30:return True
        u=s['u'];n=(-u[1],u[0]);cov=0
        for o in st2:
            if o is s or o.get('hguess') or abs(u[0]*o['u'][1]-u[1]*o['u'][0])>0.01:continue
            off=abs((o['p0'][0]-s['p0'][0])*n[0]+(o['p0'][1]-s['p0'][1])*n[1])
            if abs(off-(s['w']+o['w'])/2)>1.5:continue
            pr=lambda p:(p[0]-s['p0'][0])*u[0]+(p[1]-s['p0'][1])*u[1]
            a,b=sorted((pr(o['p0']),pr(o['p1'])));cov+=max(0,min(b,L)-max(a,0))
        return cov>0.5*L
    global LAST;LAST=st2
    return [s for s in st2 if not (s.get('hguess') and (s['w']>66 or spurious(s)))]

DIL=1
def slabs(E,pil,bms,res=2.5):
    S=segs(E,None,True)
    xs=[p[0] for s in S for p in s];ys=[p[1] for s in S for p in s]
    x0,y0=min(xs)-50,min(ys)-50;W=int((max(xs)+50-x0)/res)+1;H=int((max(ys)+50-y0)/res)+1
    M=np.zeros((H,W),bool)
    def line(a,b):
        n=int(math.dist(a,b)/(res*.5))+2
        for k in range(n+1):
            t=k/n;x=a[0]+(b[0]-a[0])*t;y=a[1]+(b[1]-a[1])*t
            M[int((y-y0)/res),int((x-x0)/res)]=True
    for a,b in S:line(a,b)
    for q in pil:
        P=q['poly'];[line(P[i],P[(i+1)%len(P)]) for i in range(len(P))]
    for b in (bms or []):
        u=b['u'];n=(-u[1],u[0]);w=b['w']/2
        A=[(b['p0'][0]+n[0]*w,b['p0'][1]+n[1]*w),(b['p1'][0]+n[0]*w,b['p1'][1]+n[1]*w),(b['p1'][0]-n[0]*w,b['p1'][1]-n[1]*w),(b['p0'][0]-n[0]*w,b['p0'][1]-n[1]*w)]
        for i in range(4):line(A[i],A[(i+1)%4])
    M=ndimage.binary_dilation(M,iterations=DIL)
    VX=sorted({round(a[0],1) for a,b in S if abs(a[0]-b[0])<0.5 and abs(a[1]-b[1])>20});VY=sorted({round(a[1],1) for a,b in S if abs(a[1]-b[1])<0.5 and abs(a[0]-b[0])>20})
    lab,nl=ndimage.label(~M)
    out=[];T={e['s']:e for e in E if e['t']=='TX' and e['L']==10}
    HT=[e for e in E if e['t']=='TX' and e['L']==13]
    for nm,t in T.items():
        i,j=int((t['p'][1]-y0)/res),int((t['p'][0]-x0)/res)
        k=lab[i,j]
        if k==0:
            # rótulo sobre linha: procura vizinho livre
            for di in range(-4,5):
                for dj in range(-4,5):
                    if lab[i+di,j+dj]:k=lab[i+di,j+dj];break
                if k:break
        R=(lab==k)
        if R[0,:].any() or R[-1,:].any() or R[:,0].any() or R[:,-1].any():
            if DIL<7:
                global_D=DIL
                globals()['DIL']=DIL+3
                try:
                    r2=slabs([e for e in E if not(e['t']=='TX' and e['L']==10 and e['s']!=nm)],pil,bms,res)
                finally:globals()['DIL']=global_D
                if r2 and 'poly' in r2[0]:r2[0]['wide']=True;out.append(r2[0]);continue
            out.append({'name':nm,'leak':True,'p':t['p']});continue
        R=ndimage.binary_dilation(R,iterations=DIL)
        rows=[]
        for r in np.where(R.any(1))[0]:
            row=R[r];d=np.diff(np.concatenate([[0],row.astype(int),[0]]));st=np.where(d==1)[0];en=np.where(d==-1)[0]
            for a,b in zip(st,en):rows.append(box(x0+a*res,y0+r*res,x0+b*res,y0+(r+1)*res))
        G=unary_union(rows)
        if G.geom_type!='Polygon':G=max(G.geoms,key=lambda g:g.area)
        G=Polygon(G.exterior)
        # encosta cada vértice na face de viga/borda mais próxima (linhas ortogonais do desenho)
        C=list(G.exterior.coords)[:-1];Q=[]
        for x,y in C:
            bx=min(VX,key=lambda v:abs(v-x),default=x);by=min(VY,key=lambda v:abs(v-y),default=y)
            Q.append((bx if abs(bx-x)<=res*2.2 else x,by if abs(by-y)<=res*2.2 else y))
        G=Polygon(Q).buffer(0)
        if G.geom_type!='Polygon':G=max(G.geoms,key=lambda g:g.area)
        G=Polygon(G.exterior).simplify(0.3)
        # degraus de escada (bordas curvas/inclinadas) viram retas
        if len(G.exterior.coords)>14:G=G.simplify(res*1.5)
        h=min(HT,key=lambda e:math.dist(e['p'],t['p']),default=None)
        hv=float(re.sub(r'[^\d.]','',h['s'])) if h and math.dist(h['p'],t['p'])<120 else 10.0
        out.append({'name':nm,'poly':list(G.exterior.coords)[:-1],'h':hv,'area':G.area/1e4,'p':t['p']})
    return out

if __name__=='__main__':
    f=sys.argv[1];E=ents(f)
    P=pillars(E);B=beams(E,P);L=slabs(E,P,B)
    print('pilares',len(P),[ (q['name'],q['sec'],round(q['bx']),round(q['by']),q['born']) for q in P])
    print('vigas',len(B));[print(' ',s['name'],s['w'],s['h'],round(math.dist(s['p0'],s['p1'])),s.get('hguess','')) for s in B]
    print('lajes',[(s['name'],s.get('h'),round(s.get('area',0),2),s.get('leak','')) for s in L])
    json.dump({'P':[{k:v for k,v in q.items() if k!='sh'} for q in P],'B':[{k:v for k,v in s.items() if k!='sh'} for s in B],'L':L},open(sys.argv[2],'w'))
