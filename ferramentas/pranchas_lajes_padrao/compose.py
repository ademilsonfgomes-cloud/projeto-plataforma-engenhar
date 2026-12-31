import sys,math,re,json,pickle
sys.path.insert(0,'/tmp/claude-0/s/931191664923/scratchpad/sc')
import views as V
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
FP=FontProperties(family='DejaVu Sans')
PTU=(10/50)/25.4*72  # points per drawing unit (cm @1:50)
P=V.P
def cv(s):return s.replace('%%c','Ø').replace('%%C','Ø').replace('%%d','°').replace('%%%','%')
# ---------- template (A1 tipo sheet) ----------
TX0,TY0=-6610,1827
def ref(p):return p[3][0] if p[0] in 'SH' else (p[3],p[4])
def tmpl():
  out=[]
  for p in P:
    x,y=ref(p)
    if not(-6615<x<-1100 and 1822<y<4802):continue
    inner=(-6484<x<-1150 and 1878<y<4746) and p[1]!='P01'
    if inner and x<-2030:continue          # plan area of forma
    if inner and y>3805:continue           # pillar convention / details
    if inner and 2393<y<2736:continue      # concrete summary
    if p[0]=='L' and inner:
      if max(p[4],p[6])>3807 and min(p[4],p[6])<3805:  # column line crossing into removed zone: clip
        p=p[:4]+(min(p[4],3806),)+p[5:6]+(min(p[6],3806),)+p[7:]
    if p[0]=='M':
      ap=p[7];ha={1:0,2:1,3:2,4:0,5:1,6:2,7:0,8:1,9:2}.get(ap,0);va={1:3,2:3,3:3,4:2,5:2,6:2,7:1,8:1,9:1}.get(ap,3)
      p=('T',p[1],p[2],p[3],p[4],p[5],p[6],ha,va,cv(p[8]))
    elif p[0]=='T':p=p[:9]+(cv(p[9]),)+p[10:]
    out.append(p)
  return out
TPL=tmpl()
def mv(p,dx,dy):
  t=p[0]
  if t=='L':return p[:3]+(p[3]+dx,p[4]+dy,p[5]+dx,p[6]+dy)+p[7:]
  if t in 'SH':return p[:3]+([(a+dx,b+dy) for a,b in p[3]],)+p[4:]
  return p[:3]+(p[3]+dx,p[4]+dy)+p[5:]
# ---------- text geometry ----------
_W={}
def twidth(s,h):
  k=s
  if k not in _W:
    try:
      tp=TextPath((0,0),s.replace('$','S'),size=10,prop=FP);e=tp.get_extents();_W[k]=(e.x1)/10
    except Exception:_W[k]=0.6*len(s)
  fs=h*1.38*PTU
  return _W[k]*fs/PTU
def tbox(p,pad=1.5):
  _,L,c,x,y,h,rot,ha,va,s=p[:10]
  w=twidth(s,h);H=h*1.38
  x0={0:0,1:-w/2,2:-w}.get(ha,0);y0={0:-0.25*H,1:-0.25*H,2:-0.5*H*0.95,3:-H}.get(va,-0.25*H)
  pts=[(x0-pad,y0-pad),(x0+w+pad,y0-pad),(x0+w+pad,y0+H+pad),(x0-pad,y0+H+pad)]
  a=math.radians(rot);ca,sa=math.cos(a),math.sin(a)
  q=[(x+u*ca-v*sa,y+u*sa+v*ca) for u,v in pts]
  xs=[a for a,b in q];ys=[b for a,b in q]
  return (min(xs),min(ys),max(xs),max(ys))
def ov(a,b):return max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
# ---------- overlap resolution ----------
def resolve(prims,fixed_extra=(),bound=None,log=None):
  """prims: list; texts tagged by layer. movable: bar labels (TEXTO/ANOT/COTA from app), pillar names. fixed: others"""
  T=[i for i,p in enumerate(prims) if p[0]=='T']
  mov=lambda p:p[1] in('TEXTO','COTA','ANOT','PILAR_NOME')
  semi=lambda p:p[1]=='LAJE_NOME'
  boxes={}
  fixed=[tbox(prims[i]) for i in T if not mov(prims[i]) and not semi(prims[i])]+list(fixed_extra)
  # pillar solids as obstacles
  for p in prims:
    if p[0]=='S' and p[1]=='PILAR':
      xs=[a for a,b in p[3]];ys=[b for a,b in p[3]];fixed.append((min(xs),min(ys),max(xs),max(ys)))
  placed=list(fixed)
  order=[i for i in T if semi(prims[i])]+sorted([i for i in T if mov(prims[i])],key=lambda i:-len(prims[i][9])*prims[i][5])
  moved=0;bad=[]
  for i in order:
    p=prims[i];b=tbox(p)
    if not any(ov(b,q)>0 for q in placed):placed.append(b);continue
    rot=math.radians(p[6]);ux,uy=math.cos(rot),math.sin(rot);nx,ny=-uy,ux;h=p[5]
    cands=[]
    if semi(p):
      for r in (20,40,60,90,120,160):
        for a in range(0,360,30):cands.append((r*math.cos(math.radians(a)),r*math.sin(math.radians(a))))
    else:
      perp=[0,-(h*1.38+4),(h*1.38+4)*0.6,-(h*1.38+4)*2]
      for s in [0,30,-30,60,-60,90,-90,130,-130,180,-180,240,-240,300,-300,380,-380]:
        for d in perp:cands.append((s*ux+d*nx,s*uy+d*ny))
      cands.sort(key=lambda c:math.hypot(*c))
    best=None
    for dx,dy in cands:
      q=mv(p,dx,dy);bq=tbox(q)
      if bound and not(bound[0]<bq[0] and bq[2]<bound[2] and bound[1]<bq[1] and bq[3]<bound[3]):continue
      o=sum(ov(bq,z) for z in placed)
      if o==0:best=(0,q,bq);break
      if best is None or o<best[0]:best=(o,q,bq)
    if best is None:placed.append(b);bad.append(p[9]);continue
    prims[i]=best[1];placed.append(best[2]);moved+=1
    if best[0]>0:bad.append(p[9])
    # move companion h= with slab name
    if semi(p) and not p[9].startswith('h='):
      dx,dy=best[1][3]-p[3],best[1][4]-p[4]
      for j in T:
        r=prims[j]
        if r[1]=='LAJE_NOME' and r[9].startswith('h=') and abs(r[3]-p[3])<60 and 0<p[4]-r[4]<60:prims[j]=mv(r,dx,dy)
  return moved,bad
def check(prims):
  T=[p for p in prims if p[0]=='T' and p[9].strip()];B=[tbox(p,pad=0) for p in T];n=[]
  for i in range(len(T)):
    for j in range(i+1,len(T)):
      if ov(B[i],B[j])>0.5:n.append((T[i][9],T[j][9]))
  return n
