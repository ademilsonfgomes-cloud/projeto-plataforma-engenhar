import json,sys
sys.path.insert(0,'/root/.claude/plugins/synced/0a24132f-05d5-441a-a8d9-a70a7cc94e8f_bee9cd49-67f0-4fe9-810d-192a04230896/agente-fazer-projeto-estrutural/skills/agente-fazer-projeto-estrutural/scripts')
from calc_laje import laje
D=json.load(open(sys.argv[1]));fck=40;cob=1.5
bad=[];n=0;over=[]
for lv in D:
  if lv['st'] in('Tipo 2','Tipo 3','Tipo 4','Tipo 5'):continue
  for r in lv['L']:
    if r.get('fora') or not r.get('lx') or r['type']!='Maciça' or r['B']:continue
    try:c=laje(r['lx'],r['ly'],r['h'],r['bc'],float(r['g']),float(r['q']),fck,cob,areas=r['areas'],modo='elastico' if r['anal'].startswith('el') else 'auto')
    except Exception as e:print('ERR',lv['st'],r['id'],e);continue
    n+=1;ref=c['elastico'] if (r['areas'] or r['anal'].startswith('el')) else c['momentos']
    P=[]
    for nm,a,b in(('Mx',r['Mx'],ref['Mx']),('My',r['My'],ref['My']),('neg',max(r['neg']),max(ref['neg']))):
      mm=max(ref['Mx'],ref['My'])
      if b and b>=.5*mm and (a-b)/b<-.05:P.append(f'{nm} {a:.2f}<{b:.2f}')
    for k,bar,nec in(('x',r['bx'],c['As_x']),('y',r['by'],c['As_y'])):
      if bar and nec and bar['as']<nec*.995:P.append(f"As{k} {bar['as']:.2f}<{nec:.2f}")
      if bar and nec and bar['as']>nec*1.25:over.append((lv['st'],r['id'],r['ifc'],k,round(bar['as'],2),nec,f"Ø{bar['d']} c/{bar['s']}"))
    if c['avisos']:P+=c['avisos']
    if r['w'] and r['wl'] and r['w']>r['wl']:P.append('flecha programa')
    if P:bad.append((lv['st'],r['id'],r['ifc'],r['anal'][:5],len(r['areas']),P))
print('lajes conferidas',n)
for b in bad:print(b)
print('--- ferro >25% acima do necessario (conta de fora):',len(over))
for o in over[:40]:print(o)
