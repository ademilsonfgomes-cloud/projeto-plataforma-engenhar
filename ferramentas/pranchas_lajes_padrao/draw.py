# render primitive list to PDF/PNG. prims in drawing units (cm at 1:50 -> paper mm = units/5)
import math,numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection,PolyCollection
from matplotlib.backends.backend_pdf import PdfPages
COL={1:(.85,0,0),2:(.75,.6,0),3:(0,.55,0),4:(0,.55,.6),5:(0,0,.85),6:(.7,0,.7),7:(0,0,0),8:(.55,.55,.55),9:(.7,.7,.7),10:(.85,0,0),11:(.9,.4,.4),30:(.9,.45,0),250:(.2,.2,.2),251:(.35,.35,.35),252:(.5,.5,.5),253:(.62,.62,.62),254:(.75,.75,.75)}
LW={'default':.13}
def col(c):return COL.get(c,(0,0,0))
def fig_for(x0,y0,x1,y1,scale=50):
  W=(x1-x0)*10/scale/25.4;H=(y1-y0)*10/scale/25.4  # units cm -> mm paper
  f=plt.figure(figsize=(W,H));ax=f.add_axes([0,0,1,1]);ax.set_xlim(x0,x1);ax.set_ylim(y0,y1);ax.axis('off');return f,ax
def render(ax,prims,scale=50,lwmap=None):
  k=10/scale  # unit -> paper mm
  pt_per_unit=k/25.4*72
  segs={};polys=[];pc=[]
  for p in prims:
    t=p[0]
    if t=='L':
      lw=p[7] if len(p)>7 else .13
      segs.setdefault((p[2],lw),[]).append([(p[3],p[4]),(p[5],p[6])])
    elif t in('S','H'):polys.append(p[3]);pc.append(col(p[2]))
    elif t=='C':ax.add_patch(plt.Circle((p[3],p[4]),p[5],fill=False,lw=.13*72/25.4,color=col(p[2])))
    elif t=='A':
      a0,a1=math.radians(p[6]),math.radians(p[7])
      if a1<a0:a1+=2*math.pi
      n=max(6,int((a1-a0)*12));th=np.linspace(a0,a1,n);xy=np.c_[p[3]+p[5]*np.cos(th),p[4]+p[5]*np.sin(th)]
      segs.setdefault((p[2],.13),[]).extend([[tuple(xy[i]),tuple(xy[i+1])] for i in range(n-1)])
    elif t=='T':
      _,L,c,x,y,h,rot,ha,va,s=p[:10];wf=p[10] if len(p)>10 else 1
      if not s.strip():continue
      fs=h*pt_per_unit*1.38  # cap height -> font size
      HA={0:'left',1:'center',2:'right',3:'left',4:'center',5:'left'}.get(ha,'left');VA={0:'baseline',1:'bottom',2:'center',3:'top'}.get(va,'baseline')
      ax.text(x,y,s,fontsize=fs,color=col(c),rotation=rot,ha=HA,va=VA,rotation_mode='anchor',family='DejaVu Sans',fontstretch='condensed')
  for (c,lw),S in segs.items():ax.add_collection(LineCollection(S,lw=lw*72/25.4,colors=[col(c)],capstyle='round'))
  if polys:ax.add_collection(PolyCollection(polys,facecolors=pc,edgecolors='none'))
