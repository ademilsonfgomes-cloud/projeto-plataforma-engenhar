import json,sys,pickle,math
sys.path.insert(0,'/tmp/claude-0/arqpy')
import reg
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Polygon as MP
M=pickle.load(open('/tmp/claude-0/est/model.pkl','rb'));TR=pickle.load(open('/tmp/claude-0/est/T.pkl','rb'));W=json.load(open('/tmp/claude-0/est/walls.json'))
R=json.load(open('/tmp/claude-0/arq/reg.json'))
AN={'Térreo':'Térreo','Mezanino':'Mezaninos','Estacionamento':'Pilotis','Tipo-1':'3º pav','Tipo':'Tipo 4º-8º','9º Pavimento':'9º pav','10º Pavimento':'10º pav'}
nm=sys.argv[1];k=[i for i,m in enumerate(M) if m['name']==nm][0];m=M[k];T=TR[k]
f=lambda p:((p[0]+T[0]-3000)/100,(p[1]+T[1]-1400)/100)
fig,ax=plt.subplots(figsize=(16,16))
r=R[AN[nm]];A=[(((a[0]+r['dx']-3000)/100,(a[1]+r['dy']-1400)/100),((b[0]+r['dx']-3000)/100,(b[1]+r['dy']-1400)/100)) for a,b in reg.arch_segs(r['box'],{'06','02','03'})]
ax.add_collection(LineCollection(A,lw=.4,color='#bbb'))
for l in m['L']:
    if 'poly' in l:
        P=[f(p) for p in l['poly']];ax.add_patch(MP(P,closed=True,fc='#dbeafe',ec='#60a5fa',lw=.6,alpha=.6))
        cx=sum(p[0] for p in P)/len(P);cy=sum(p[1] for p in P)/len(P);ax.text(cx,cy,f"{l['name']} h{round(l['h'])}",fontsize=8,color='#1e3a8a',ha='center')
for b in m['B']:
    u=b['u'];n=(-u[1],u[0]);w=b['w']/2;p0,p1=b['p0'],b['p1']
    ax.add_patch(MP([f((p0[0]+n[0]*w,p0[1]+n[1]*w)),f((p1[0]+n[0]*w,p1[1]+n[1]*w)),f((p1[0]-n[0]*w,p1[1]-n[1]*w)),f((p0[0]-n[0]*w,p0[1]-n[1]*w))],fc='#9ca3af',ec='none',alpha=.8))
for q in m['P']:ax.add_patch(MP([f(p) for p in q['poly']],fc='#f59e0b',ec='k',lw=.3))
C={'DRYWALL':'#16a34a','TJVAZ15':'#dc2626','TJVAZ25':'#7c3aed'}
for w in W.get(nm,[]):
    ty=w['nome'].split()[0];ax.plot([w['X1'],w['X2']],[w['Y1'],w['Y2']],color=C[ty],lw=3,solid_capstyle='butt')
for ty,c in C.items():ax.plot([],[],color=c,lw=3,label=ty)
ax.legend(loc='upper right',fontsize=11);ax.autoscale();ax.set_aspect('equal');ax.set_title(f'{nm} — paredes do arquitetônico sobre lajes (vermelho alvenaria, verde drywall)',fontsize=13)
plt.savefig(sys.argv[2],dpi=70,bbox_inches='tight')
