import sys,math,json,pickle
sys.path.insert(0,'/tmp/claude-0/s/931191664923/scratchpad/sc')
import build as B,compose as C,views as V,draw as Dr
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from PIL import Image
LOGO=Image.open('/tmp/claude-0/s/931191664923/scratchpad/pl/logo.png')
NAMES={'Térreo':'TÉRREO','Mezanino':'MEZANINO','Rampa':'RAMPA','Estacionamento':'ESTACIONAMENTO','Tipo-1':'TIPO-1 (3º PAVTO)','Tipo 1':'PAVTO TIPO (x5) - 4º AO 8º','9º Pavimento':'9º PAVTO','10º Pavimento':'10º PAVTO','Cobertura':'COBERTURA','Casa de Máquina':'CASA DE MÁQUINAS',"Caixa d'Água":"CAIXA D'ÁGUA","Cobertura Caixa d'Água":"COBERTURA DA CAIXA D'ÁGUA"}
NIV={'Térreo':'0,40','Mezanino':'3,28','Rampa':'4,70 (média)','Estacionamento':'6,16','Tipo-1':'9,40','Tipo 1':'12,64 a 25,60','9º Pavimento':'28,84','10º Pavimento':'32,08','Cobertura':'35,68','Casa de Máquina':'36,68',"Caixa d'Água":'38,88',"Cobertura Caixa d'Água":'43,08'}
KT={'pos':'ARMAÇÃO POSITIVA','neg':'ARMAÇÃO NEGATIVA'}
SHEETS=[]
EXTRA={'Tipo 1':['5) L516 E L517 (faixas de 44 cm, fora do cálculo de placa)','- Armadura construtiva: Ø6,3 c/17 transversal + Ø5,0 c/20 longitudinal, inferior.'],
 '9º Pavimento':['5) L616 E L617 (faixas de 44 cm, fora do cálculo de placa)','- Armadura construtiva: Ø6,3 c/17 transversal + Ø5,0 c/20 longitudinal, inferior.'],
 '10º Pavimento':['5) L717 E L718 (faixas de 34 cm, fora do cálculo de placa)','- Armadura construtiva: Ø6,3 c/17 transversal + Ø5,0 c/20 longitudinal, inferior.'],
 'Térreo':['5) L120c E L122c (faixas de 22 a 24 cm entre vigas, fora do cálculo de placa)','- Concretar junto com as vigas. Armadura construtiva: Ø6,3 c/14 transversal + Ø5,0 c/20.','- L119 e L124 são trechos da rampa (inclinadas): comprimentos em projeção, acrescentar 4%.'],
 'Mezanino':['5) RAMPA R1: laje inclinada (cerca de 16°). Barras positivas acompanham a inclinação;','- comprimentos medidos em projeção, acrescentar 4% no corte.']}
def mk(fmt,items,content,extra_levels):
  return dict(fmt=fmt,items=items,content=content,extra=extra_levels)
# sheet list: items = [(st,kind)]
SPEC=[mk('A0',[('Térreo','pos')],'- ARMAÇÃO POSITIVA DAS LAJES DO TÉRREO',['Térreo']),
      mk('A0',[('Térreo','neg')],'- ARMAÇÃO NEGATIVA DAS LAJES DO TÉRREO',['Térreo']),
      mk('A1',[('Mezanino','pos'),('Rampa','pos')],'- ARMAÇÃO POSITIVA DAS LAJES DO MEZANINO E RAMPA',['Mezanino']),
      mk('A1',[('Mezanino','neg')],'- ARMAÇÃO NEGATIVA DAS LAJES DO MEZANINO',[]),
      mk('A1',[('Estacionamento','pos')],'- ARMAÇÃO POSITIVA DAS LAJES DO ESTACIONAMENTO',[]),
      mk('A1',[('Estacionamento','neg')],'- ARMAÇÃO NEGATIVA DAS LAJES DO ESTACIONAMENTO',[]),
      mk('A1',[('Tipo-1','pos')],'- ARMAÇÃO POSITIVA DAS LAJES DO TIPO-1',[]),
      mk('A1',[('Tipo-1','neg')],'- ARMAÇÃO NEGATIVA DAS LAJES DO TIPO-1',[]),
      mk('A1',[('Tipo 1','pos'),('Tipo 1','neg')],'- ARMAÇÃO DAS LAJES DO PAVTO TIPO (x5)',['Tipo 1']),
      mk('A1',[('9º Pavimento','pos'),('9º Pavimento','neg')],'- ARMAÇÃO DAS LAJES DO 9º PAVTO',['9º Pavimento']),
      mk('A1',[('10º Pavimento','pos'),('10º Pavimento','neg')],'- ARMAÇÃO DAS LAJES DO 10º PAVTO',['10º Pavimento']),
      mk('A1',[('Cobertura','pos'),('Cobertura','neg')],'- ARMAÇÃO DAS LAJES DA COBERTURA',[]),
      mk('A1',[("Caixa d'Água",'pos'),("Caixa d'Água",'neg'),("Cobertura Caixa d'Água",'pos'),("Cobertura Caixa d'Água",'neg'),('Casa de Máquina','pos')],"- ARMAÇÃO DAS LAJES DA CASA DE MÁQ. E CAIXA D'ÁGUA",[])]
FIRST=59;TOTAL=58+len(SPEC)
X0=-36000;Y0=-47000;GAP=400
def layout(sp,SX,SY):
  W,H=(5505,2970) if sp['fmt']=='A1' else (5945,4205)
  left=SX+125+30;right=SX+W-50-875-25;top=SY+H-50-60;bot=SY+50+40
  views=[];extra_prims=[]
  cur_x=left;rowtop=top;rowh=0
  for st,k in sp['items']:
    title=f"{KT[k]} - {NAMES[st]}"
    v=B.place(st,k,cur_x,rowtop,title,f'ESCALA   1:50          NÍVEL {NIV[st]}')
    bw=v['bbox'][2]-v['bbox'][0];bh=v['bbox'][3]-v['bbox'][1]
    if v['bbox'][2]>right and cur_x>left+1:   # new row
      cur_x=left;rowtop=rowtop-rowh-200;rowh=0
      v=B.place(st,k,cur_x,rowtop,title,f'ESCALA   1:50          NÍVEL {NIV[st]}')
    views.append(v);cur_x=max(v['bbox'][2],v['tx1'])+90;rowh=max(rowh,bh)
  tn=lambda v:'RELAÇÃO DO AÇO - '+('POSITIVA' if v['kind']=='pos' else 'NEGATIVA')+(' - '+NAMES[v['st']] if len(sp['items'])>2 else '')
  if len(views)==2 and abs(views[0]['bbox'][3]-views[1]['bbox'][3])<1:
    for v in views:
      x0,y0,x1,y1=v['bbox'];extra_prims+=B.tables_flow([(tn(v),v['rows'])],(x0,bot,x1,v['title_y']-20))
  elif len(views)==1:
    v=views[0];extra_prims+=B.tables_flow([(tn(v),v['rows'])],(max(v['bbox'][2],v['tx1'])+120,bot,right,top))
  else:
    lastrow=[v for v in views if abs(v['bbox'][3]-views[-1]['bbox'][3])<1]
    xs=max(max(v['bbox'][2],v['tx1']) for v in lastrow)+120
    toprow=views[-1]['bbox'][3]
    extra_prims+=B.tables_flow([(tn(v),v['rows']) for v in views],(xs,bot,right,toprow))
  return views,extra_prims
pages=[];allp=[]
for i,sp in enumerate(SPEC):
  W,H=(5505,2970) if sp['fmt']=='A1' else (5945,4205)
  SX=X0+i*(6000+GAP);SY=Y0
  views,ext=layout(sp,SX,SY)
  notes=[]
  for st in sp['extra']:notes+=EXTRA.get(st,[])
  sts=sorted(set(v['st'] for v in views),key=lambda s:list(NAMES).index(s))
  notes.append('5) FORMA: ver folha '+', '.join(sorted(set(B.FORMA_FL[s] for s in sts)))+'.' if not sp['extra'] else '6) FORMA: ver folha '+', '.join(sorted(set(B.FORMA_FL[s] for s in sts)))+'.')
  pr,img,bb=B.sheet(sp['fmt'],SX,SY,sp['content'],FIRST+i,TOTAL,views,notes)
  pr+=ext
  # resolve overlaps per view region
  for v in views:
    x0,y0,x1,y1=v['bbox']
    idx=[j for j,p in enumerate(pr) if p[0]=='T' and x0-50<p[3]<x1+50 and y0-50<p[4]<y1+50]
    sub=[pr[j] for j in idx]
    sub2=sub+[p for p in pr if p[0]=='S' and x0<p[3][0][0]<x1 and y0<p[3][0][1]<y1]
    m,bad=C.resolve(sub2,bound=(x0-60,y0-60,x1+60,y1+60))
    for j,p in zip(idx,sub2[:len(idx)]):pr[j]=p
  ov=C.check(pr)
  print(FIRST+i,sp['content'],'textos',sum(1 for p in pr if p[0]=='T'),'sobreposicoes',len(ov),ov[:6])
  pages.append((pr,img,bb,sp))
pickle.dump(pages,open('/tmp/claude-0/s/931191664923/scratchpad/pl/pages.pkl','wb'))
