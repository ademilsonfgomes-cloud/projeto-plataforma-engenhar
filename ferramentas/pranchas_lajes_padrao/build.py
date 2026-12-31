import sys,math,re,json
sys.path.insert(0,'/tmp/claude-0/s/931191664923/scratchpad/sc')
import compose as C,views as V
KG={'5,0':0.154,'6,3':0.245,'8,0':0.395,'10,0':0.617,'12,5':0.963,'16,0':1.578}
def T(L,c,x,y,h,s,ha=0,va=0,rot=0):return ('T',L,c,x,y,h,rot,ha,va,s)
def Ln(L,c,x1,y1,x2,y2,lw=.13):return ('L',L,c,x1,y1,x2,y2,lw)
def rect(L,c,x0,y0,x1,y1,lw=.13):return [Ln(L,c,x0,y0,x1,y0,lw),Ln(L,c,x1,y0,x1,y1,lw),Ln(L,c,x1,y1,x0,y1,lw),Ln(L,c,x0,y1,x0,y0,lw)]
def table(x,ytop,title,rows,hdr,W,rh=24,h=10):
  out=[T('TABELA',6,x,ytop-30,15,title)];y=ytop-42;tw=sum(W)
  out+=[Ln('TABELA',5,x,y,x+tw,y),Ln('TABELA',5,x,y-rh,x+tw,y-rh)]
  cx=x
  for w,s in zip(W,hdr):out.append(T('TABELA',5,cx+w/2,y-rh+7,h,s,1));cx+=w
  y-=rh
  for r in rows:
    cx=x
    for k,(w,s) in enumerate(zip(W,r)):out.append(T('TABELA',7,cx+w/2,y-rh+7,h,str(s),1));cx+=w
    y-=rh;out.append(Ln('TABELA',9,x,y,x+tw,y))
  out.append(Ln('TABELA',5,x,y,x+tw,y))
  cx=x
  for w in [0]+W:cx+=w;out.append(Ln('TABELA',5,cx,ytop-42,cx,y))
  return out,ytop-y
def steel_rows(rows):
  R=[]
  for n,d,q,cu,ct in rows:R.append(['CA60' if d=='5,0' else 'CA50','N'+n,d,q,cu,ct])
  return R
def resumo(rows):
  tot={}
  for n,d,q,cu,ct in rows:tot[d]=tot.get(d,0)+float(ct)/100
  out=[];kg=0
  for d in sorted(tot,key=lambda s:float(s.replace(',','.'))):
    w=tot[d]*KG[d]*1.1;kg+=w;out.append(['CA60' if d=='5,0' else 'CA50',d,f"{tot[d]:.0f}".replace('.',','),f"{w:.1f}".replace('.',',')])
  return out,kg
FORMA_FL={'Térreo':'12','Mezanino':'13','Estacionamento':'14','Tipo-1':'15','Tipo 1':'16','9º Pavimento':'17','10º Pavimento':'18','Cobertura':'19','Casa de Máquina':'20',"Caixa d'Água":'20',"Cobertura Caixa d'Água":'20','Rampa':'14'}
def sheet(fmt,SX,SY,content,folha,total,views,notes_extra=(),title_main=''):
  W,H=(5505,2970) if fmt=='A1' else (5945,4205)
  pr=[];img=[]
  # frame + column
  dxr=(SX+W-50)-(-1155);dyr=(SY+50)-1877
  for p in C.TPL:
    x,y=C.ref(p);inner=(-6484<x<-1150 and 1878<y<4746) and p[1]!='P01'
    if not inner or (x>=-2030 and inner):
      if not inner and fmt=='A0':continue
      if not inner:q=C.mv(p,SX-(-6610),SY-1827)
      else:q=C.mv(p,dxr,dyr)
      if q[0]=='T':
        s=q[9]
        if s=='- FORMA DO TIPO':q=q[:9]+(content,)
        elif s=='16':q=q[:3]+(-1262+dxr,)+q[4:7]+(2,)+q[8:9]+(str(folha),)
        elif s=='/58':q=q[:9]+('/'+str(total),)
        elif s=='REV. 009':q=q[:9]+('REV. 00',)
        elif s=='15/09/2026':q=q[:9]+('31/12/2026',)
        elif s.startswith('- módulo secante'):q=q[:9]+('- módulo secante Ecs = 31,9 GPa (NBR 6118, C40 com granito).',)
      pr.append(q)
  if fmt=='A0':
    pr+=rect('MOLDURA',1,SX,SY,SX+W,SY+H,.5)+rect('MOLDURA',8,SX+125,SY+50,SX+W-50,SY+H-50,.35)
  # column vertical lines in removed zone + boxes
  cx0,cx1=-2019+dxr,-1155+dxr
  ytopc=SY+H-50
  pr+=[Ln('COLUNA',5,cx0,3806+dyr,cx0,ytopc),Ln('COLUNA',5,cx0,ytopc,cx1,ytopc)]
  # notes box
  NL=['1) MATERIAIS','- Concreto C40 (fck = 40 MPa). Aço CA-50; barras Ø5,0 em CA-60.','2) COBRIMENTO','- Lajes: 1,5 cm nas faces inferior e superior. Usar espaçadores e caranguejos.',
      '3) EXECUÇÃO','- Positiva (inferior) sobre espaçadores; negativa (superior) em caranguejos a cada 80 cm, no máximo.',
      '- "intercal.": barras alternadas, metade de cada comprimento indicado no desenho.','- Dobras dos negativos com o comprimento indicado na ponta da barra (cm).',
      '- Medidas em cm. Conferir as medidas no local antes da armação.','- Retirar o escoramento só com o concreto na resistência prevista. Cura úmida por 7 dias.',
      '4) CÁLCULO','- Engenhar Lajes V93: placas (plástico econômico; elástico onde há parede sobre a laje).','- Cargas conforme NBR 6120: ver memorial de cargas do projeto.']+list(notes_extra)
  y=ytopc-45;pr.append(T('NOTAS',6,cx0+28,y,20,'NOTAS - LAJES:'));y-=40
  for s in NL:
    hd=bool(re.match(r'^\d\)',s));pr.append(T('NOTAS',5 if hd else 10,cx0+28 if hd else cx0+30,y,12.5 if hd else 11,s));y-=28 if hd else 25
  # band
  pr+=rect('ESTUDO',1,cx0+60,2722+dyr,cx1-60,2770+dyr,.35);pr.append(T('ESTUDO',1,(cx0+cx1)/2,2746+dyr,24,'ESTUDO - NÃO EXECUTAR',1,2))
  # views
  allrows=[]
  for v in views:
    pr+=v['prims'];allrows+=v.get('rows',[])
  rs,kg=resumo(allrows)
  tb,_=table(cx0+20,2717+dyr,'RESUMO DO AÇO - LAJES (com 10% de perdas)',[[a,b,c,d] for a,b,c,d in rs]+[['TOTAL','','',f"{kg:.1f}".replace('.',',')]],['AÇO','Ø (mm)','COMPR. (m)','PESO (kg)'],[180,180,230,230],rh=24,h=10.5)
  pr+=tb
  img.append(('logo',-1460+dxr,2198+dyr,-1180+dxr,2292+dyr))
  return pr,img,(SX,SY,SX+W,SY+H)
def place(st,kind,ox,oy_top,title,scale_note='ESCALA   1:50',bg_app=False):
  """returns view dict placed with top-left at (ox,oy_top) in sheet coords"""
  if V.REG.get(st):
    bg,bb=V.forma_bg(st)
  else:bg,bb=[],None
  br=V.app_view(st,kind)
  if not bb:
    xs=[p[3] for p in br if p[0]=='L']+[p[5] for p in br if p[0]=='L'];ys=[p[4] for p in br if p[0]=='L']+[p[6] for p in br if p[0]=='L']
    bb=(min(xs)-40,min(ys)-40,max(xs)+40,max(ys)+40)
    idn={r['id']:r['ifc'] for r in V.D[st]['rooms']}
    br=[p for p in br if not(p[0]=='T' and (p[9] in idn or p[9].startswith('h=')))]
    for e in V.D[st]['dr']['drawForma']['e']:
      if e['t']=='l' and e['ly'] in('FORMA','PILAR'):
        a=(e['x1']/10,e['y1']/10,e['x2']/10,e['y2']/10)
        if bb[0]-60<a[0]<bb[2]+60 and bb[1]-60<a[1]<bb[3]+60:bg.append(('L','FORMA',8 if e['ly']=='FORMA' else 1)+a+(.13,))
      elif e['t']=='t' and e['s'] in idn and bb[0]<e['x']/10<bb[2] and bb[1]<e['y']/10<bb[3]:
        bg.append(T('LAJE_NOME',5,e['x']/10,e['y']/10,18,idn[e['s']],1));bg.append(T('LAJE_NOME',3,e['x']/10,e['y']/10-25,11,'h=12',1))
  dx=ox-bb[0];dy=oy_top-bb[3]
  prims=[C.mv(p,dx,dy) for p in bg+br]
  w,h=bb[2]-bb[0],bb[3]-bb[1]
  ty=oy_top-h-70
  th=max(24,min(38,38*(w-40)/C.twidth(title,38)));tx=ox+min(120,max(10,(w-C.twidth(title,th))/2))
  prims.append(T('TITULO',1,tx,ty,th,title));prims.append(T('TITULO',8,tx+15,ty-th*1.4,min(18,th*0.5),scale_note))
  return {'prims':prims,'tx1':tx+C.twidth(title,th),'bbox':(ox,oy_top-h,ox+w,oy_top),'title_y':ty-75,'rows':V.tables(st,kind),'st':st,'kind':kind}
def rampa_bg(view):
  st=view['st'];x0,y0,x1,y1=None,None,None,None
  return []
def tables_in(view,rect_free,prefix):
  """place steel table of view in free rect (x0,y0,x1,y1) in columns; returns prims"""
  rows=steel_rows(view['rows'])
  if not rows:return [T('TABELA',8,rect_free[0]+10,rect_free[3]-40,12,prefix+': sem barras neste desenho')]
  W=[70,60,60,70,95,105];tw=sum(W);rh=24
  x0,y0,x1,y1=rect_free;avail=(y1-y0-60)//rh-1
  out=[];i=0;cx=x0;k=1
  nchunks=math.ceil(len(rows)/max(1,avail))
  while i<len(rows):
    ch=rows[i:i+int(avail)]
    tl=prefix+(f' ({k}/{nchunks})' if nchunks>1 else '')
    tb,_=table(cx,y1,tl,ch,['AÇO','N','Ø (mm)','QUANT','C.UNIT (cm)','C.TOTAL (cm)'],W,rh=rh,h=10.5)
    out+=tb;i+=int(avail);cx+=tw+40;k+=1
    if cx+tw>x1+1 and i<len(rows):out.append(T('TABELA',1,x0,y0+5,12,'TABELA NÃO COUBE: '+prefix));break
  return out

def tables_flow(items,region):
  x0,y0,x1,y1=region;W=[70,60,60,70,95,105];tw=sum(W);rh=24;out=[];cx=x0;cy=y1
  for title,rows in items:
    rows=steel_rows(rows)
    if not rows:
      out.append(T('TABELA',8,cx,cy-30,12,title+': sem barras'));cy-=60;continue
    i=0;k=0
    while i<len(rows):
      avail=int((cy-y0-60)//rh)-1
      if avail<4:cx+=tw+40;cy=y1;avail=int((cy-y0-60)//rh)-1
      if cx+tw>x1+5:out.append(T('TABELA',1,x0,y0+5,12,'TABELA NAO COUBE: '+title));return out
      ch=rows[i:i+avail];k+=1
      tb,hh=table(cx,cy,title+(' (cont.)' if k>1 else ''),ch,['AÇO','N','Ø (mm)','QUANT','C.UNIT (cm)','C.TOTAL (cm)'],W,rh=rh,h=10.5)
      out+=tb;i+=avail;cy-=hh+30
  return out
