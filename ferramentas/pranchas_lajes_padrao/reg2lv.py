import pickle,json,numpy as np
from scipy.spatial import cKDTree
P=pickle.load(open('est_prim.pkl','rb'));D=json.load(open('app/drw.json'));R0=json.load(open('reg.json'))
exec(open('sc/reglv.py').read().split('T=[p')[0].split('fix=')[0]) if False else None
BOX={'Térreo':[-34500,-28000,600,5000],'Mezanino':[-28000,-21000,600,5000],'Estacionamento':[-21000,-14000,600,5000],'Tipo-1':[-14000,-7000,600,5000],'Tipo 1':[-7000,-500,600,5000],'9º Pavimento':[-500,5500,600,5000],'10º Pavimento':[5500,10500,600,5000],'Cobertura':[10500,17000,600,5000],'Casa de Máquina':[17000,24000,3700,6000],"Caixa d'Água":[17000,20950,600,3700],"Cobertura Caixa d'Água":[20950,24000,600,3700]}
out={}
for st,(mx,my) in R0.items():
  b=BOX[st];E=np.array([(p[3],p[4]) for p in P if p[0]=='L' and b[0]<p[3]<b[1] and b[2]<p[4]<b[3]]+[(p[5],p[6]) for p in P if p[0]=='L' and b[0]<p[5]<b[1] and b[2]<p[6]<b[3]])
  A=np.array([(e['x1']/10,e['y1']/10) for e in D[st]['dr']['drawForma']['e'] if e['t']=='l' and e['ly'] in('FORMA','PILAR')]+[(e['x2']/10,e['y2']/10) for e in D[st]['dr']['drawForma']['e'] if e['t']=='l' and e['ly'] in('FORMA','PILAR')])
  tr=cKDTree(E);best=None
  for step,rng,c in((2,160,(mx+45,my-10)),(0.25,3,None)):
    cx,cy=c if c else best[1:]
    for ddx in np.arange(-rng,rng+1e-9,step):
      for ddy in np.arange(-rng,rng+1e-9,step):
        d,_=tr.query(A+[cx+ddx,cy+ddy],distance_upper_bound=1.0);s=np.isfinite(d).sum()
        if best is None or s>best[0]:best=(s,cx+ddx,cy+ddy)
  out[st]=best[1:];print(st,len(A),'match',best[0],round(best[0]/len(A)*100),'%',[round(v,2) for v in best[1:]],'vs',round(mx),round(my))
json.dump(out,open('reg2.json','w'))
