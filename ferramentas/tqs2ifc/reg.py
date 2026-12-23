import json,sys,math
sys.path.insert(0,'/tmp/claude-0/tqs/py')
import numpy as np
from scipy.signal import fftconvolve
from scipy import ndimage
from ent import ents
D=json.load(open('/tmp/claude-0/arq/arq_c.json'));E=D['E'];LN=D['L']
RES=5.0
def arch_segs(box,layers):
    x0,x1,y0,y1=box;S=[]
    for e in E:
        if e['own'] not in (None,18446744073709542859):continue
        if LN.get(str(e['L'])) not in layers:continue
        if e['t']=='LINE':P=e['p']
        elif e['t']=='LWPOLYLINE':P=e['p']+([e['p'][0]] if e.get('c') else [])
        else:continue
        for a,b in zip(P,P[1:]):
            if x0<=a[0]<=x1 and y0<=a[1]<=y1 and x0<=b[0]<=x1 and y0<=b[1]<=y1:S.append((tuple(a),tuple(b)))
    return S
def tqs_segs(f,layers):
    S=[]
    for e in ents(f):
        if e['L'] in layers and e['t'] in('PL','LN'):
            P=e['pts']+([e['pts'][0]] if e.get('closed') and e['pts'] else [])
            S+=list(zip(P,P[1:]))
    return S
def rast(S,ox,oy,W,H):
    M=np.zeros((H,W),np.float32)
    for a,b in S:
        n=int(math.dist(a,b)/RES)+2
        for k in range(n+1):
            x=a[0]+(b[0]-a[0])*k/n;y=a[1]+(b[1]-a[1])*k/n;i=int((y-oy)/RES);j=int((x-ox)/RES)
            if 0<=i<H and 0<=j<W:M[i,j]=1
    return ndimage.binary_dilation(M,iterations=2).astype(np.float32)
def tf(p,k,mir):
    x,y=p
    if mir:x=-x
    for _ in range(k):x,y=-y,x
    return (x,y)
def register(A,T):
    best=None
    Tx=[p[0] for s in T for p in s];Ty=[p[1] for s in T for p in s]
    tox,toy=min(Tx)-200,min(Ty)-200;TW,TH=int((max(Tx)-tox+200)/RES),int((max(Ty)-toy+200)/RES)
    MT=rast(T,tox,toy,TW,TH)
    for mir in (0,1):
        for k in range(4):
            A2=[(tf(a,k,mir),tf(b,k,mir)) for a,b in A]
            Ax=[p[0] for s in A2 for p in s];Ay=[p[1] for s in A2 for p in s];aox,aoy=min(Ax),min(Ay)
            AW,AH=int((max(Ax)-aox)/RES)+1,int((max(Ay)-aoy)/RES)+1
            MA=rast(A2,aox,aoy,AW,AH)
            C=fftconvolve(MT,MA[::-1,::-1],mode='full')
            i,j=np.unravel_index(np.argmax(C),C.shape);sc=C[i,j]/MA.sum()
            # deslocamento: célula (0,0) de MA cai em (i-AH+1, j-AW+1) de MT
            dy=(i-AH+1)*RES+toy-aoy;dx=(j-AW+1)*RES+tox-aox
            if best is None or sc>best[0]:best=(sc,k,mir,dx,dy)
    return best
if __name__=='__main__':
    box=list(map(float,sys.argv[1:5]));f=sys.argv[5]
    A=arch_segs(box,{'06','03'});T=tqs_segs(f,{1,2,3,4})
    print(len(A),len(T),register(A,T))
