import pickle,json,re,statistics as S
P=pickle.load(open('est_prim.pkl','rb'));D=json.load(open('app/drw.json'))
fix=lambda s:s.encode('latin1','ignore').decode('utf8','ignore') if s else s
BOX={'Térreo':[-34500,-28000,600,5000],'Mezanino':[-28000,-21000,600,5000],'Estacionamento':[-21000,-14000,600,5000],'Tipo-1':[-14000,-7000,600,5000],'Tipo 1':[-7000,-500,600,5000],'9º Pavimento':[-500,5500,600,5000],'10º Pavimento':[5500,10500,600,5000],'Cobertura':[10500,17000,600,5000],'Casa de Máquina':[17000,24000,3700,6000],"Caixa d'Água":[17000,20950,600,3700],"Cobertura Caixa d'Água":[20950,24000,600,3700]}
T=[p for p in P if p[0]=='T']
out={}
for st,b in BOX.items():
  lv=D[st];idn={r['id']:r['ifc'] for r in lv['rooms']}
  F=[e for e in lv['dr']['drawForma']['e'] if e['t']=='t' and e['ly']=='TEXTO' and e['s'] in idn]
  est={}
  for t in T:
    if b[0]<t[3]<b[1] and b[2]<t[4]<b[3] and re.match(r'^(L\d{3,4}|R\d)$',t[9].strip()):est.setdefault(t[9].strip(),[]).append((t[3],t[4]))
  dx=[];dy=[];pairs=[]
  for e in F:
    nm=re.sub(r'[a-z]$','',idn[e['s']])
    if nm in est and len(est[nm])==1:
      ex,ey=est[nm][0];dx.append(ex-e['x']/10);dy.append(ey-e['y']/10);pairs.append(nm)
  if not dx:print(st,'SEM PARES');continue
  mx,my=S.median(dx),S.median(dy);good=sum(1 for a,c in zip(dx,dy) if abs(a-mx)<60 and abs(c-my)<60)
  out[st]=(mx,my);print(st,len(dx),'ok',good,round(mx,1),round(my,1),'spread',round(S.pstdev(dx)),round(S.pstdev(dy)))
json.dump(out,open('reg.json','w'))
