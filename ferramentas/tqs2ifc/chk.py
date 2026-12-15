import sys,json,math;sys.path.insert(0,'/tmp/claude-0/tqs/py');from ent import ents
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
E=ents(sys.argv[1]);M=json.load(open(sys.argv[2]))
fig,ax=plt.subplots(figsize=(26,22))
for e in E:
  if e['L'] in(1,2,3,4,113) and e['t'] in('PL','LN') and e['pts']:
    xs=[p[0] for p in e['pts']];ys=[p[1] for p in e['pts']];ax.plot(xs,ys,color='#ccc',lw=.6)
for s in M['L']:
  if 'poly' in s:
    P=s['poly']+[s['poly'][0]];ax.fill([p[0] for p in P],[p[1] for p in P],color='#9cf',alpha=.5);ax.text(*s['p'],f"{s['name']} h{s['h']:.0f}",fontsize=8,color='b')
  else: ax.text(*s['p'],s['name']+' VAZOU',fontsize=9,color='r')
for b in M['B']:
  ax.plot([b['p0'][0],b['p1'][0]],[b['p0'][1],b['p1'][1]],color='r' if b.get('hguess') else 'g',lw=2)
  m=((b['p0'][0]+b['p1'][0])/2,(b['p0'][1]+b['p1'][1])/2);ax.text(*m,f"{b['name']} {b['w']:.0f}/{b['h']:.0f}",fontsize=6,color='darkgreen')
for q in M['P']:
  P=q['poly']+[q['poly'][0]];ax.fill([p[0] for p in P],[p[1] for p in P],color='orange' if not q['born'] else 'purple',alpha=.8)
  ax.text(q['poly'][0][0],q['poly'][0][1],q['name']+' '+q['sec'],fontsize=7,color='k')
ax.set_aspect('equal');plt.savefig(sys.argv[3],dpi=55,bbox_inches='tight')
