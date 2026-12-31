import pickle,json,re,math
P=pickle.load(open('/tmp/claude-0/s/931191664923/scratchpad/est_prim.pkl','rb'))
D=json.load(open('/tmp/claude-0/s/931191664923/scratchpad/app/drw.json'))
REG=json.load(open('/tmp/claude-0/s/931191664923/scratchpad/reg2.json'))
REG['Rampa']=None
def px(p):
  t=p[0]
  if t in('S','H'):return p[3][0]
  return (p[3],p[4])
def app_plan_bbox(st):
  e=[x for x in D[st]['dr']['drawForma']['e'] if x['t']=='l' and x['ly'] in('FORMA','PILAR')]
  xs=[v/10 for x in e for v in(x['x1'],x['x2'])];ys=[v/10 for x in e for v in(x['y1'],x['y2'])]
  return min(xs),min(ys),max(xs),max(ys)
SLAB=re.compile(r'^(L\d{3,4}[a-z]?|R\d)$')
def forma_bg(st):
  """background forma from structural sheet, in est coords. returns prims, bbox(est)"""
  ox,oy=REG[st];x0,y0,x1,y1=app_plan_bbox(st);m=40
  X0,Y0,X1,Y1=x0+ox-m,y0+oy-m,x1+ox+m,y1+oy+m
  out=[]
  for p in P:
    x,y=px(p)
    if not(X0<x<X1 and Y0<y<Y1):continue
    t=p[0]
    if t=='L':
      if not(X0<p[5]<X1 and Y0<p[6]<Y1):continue
      out.append(('L','FORMA',8,p[3],p[4],p[5],p[6],.13))
    elif t in('S','H'):out.append((t,'PILAR',1,p[3]))
    elif t=='A':out.append(('A','FORMA',8)+tuple(p[3:8]))
    elif t=='C':out.append(('C','FORMA',8)+tuple(p[3:6]))
    elif t=='T':
      s=p[9].strip()
      if SLAB.match(s):out.append(('T','LAJE_NOME',5,p[3],p[4],max(p[5],18),p[6],p[7],p[8],s))
      elif s.startswith('h='):out.append(('T','LAJE_NOME',3,p[3],p[4],max(p[5],11),p[6],p[7],p[8],s))
      elif re.match(r'^P\d+[A-Za-z]?$',s):out.append(('T','PILAR_NOME',8,p[3],p[4],p[5],p[6],p[7],p[8],s))
  return out,(X0,Y0,X1,Y1)
def app_view(st,kind):
  """bars from Engenhar Lajes drawing in est coords (or app coords/10 if no REG)"""
  dr=D[st]['dr']['drawPositiva' if kind=='pos' else 'drawNegativa'];o=REG[st] or (0,0)
  z=[q for q in dr['z'] if q['name'].startswith('ARMAÇÃO')][0]
  fx0,fy0,fx1,fy1=app_plan_bbox(st)
  idn={r['id'] for r in D[st]['rooms']}
  out=[]
  for e in dr['e']:
    if e['ly'] in('FORMAFUNDO','CARIMBO'):continue
    if e['ly'] in('FORMA','PILAR') and REG[st]:continue
    if e['t']=='l':
      x1,y1,x2,y2=e['x1']/10,e['y1']/10,e['x2']/10,e['y2']/10
      if not(z['x0']/10-1<x1<z['x1']/10+1 and z['y0']/10-1<y1<z['y1']/10+1):continue
      if y1<fy0-25 and y2<fy0-25:continue
      L=e['ly'];c={'ARMADURA':3 if kind=='pos' else 3,'ARMNEG':6,'COTA':8,'ANOT':8,'FORMA':8,'PILAR':8,'TEXTO':7}.get(L,7)
      if kind=='pos' and L=='ARMADURA':c=5
      lw=.3 if L in('ARMADURA','ARMNEG') else .13
      out.append(('L',L,c,x1+o[0],y1+o[1],x2+o[0],y2+o[1],lw))
    elif e['t']=='t':
      x,y=e['x']/10,e['y']/10
      if not(z['x0']/10<x<z['x1']/10 and z['y0']/10<y<z['y1']/10):continue
      if y<fy0-25:continue
      s=e['s']
      if e['ly']=='COTA' and (s.startswith('h=') or s=='Fora do cálculo'):continue
      if e['ly']=='TEXTO' and (s in idn or s.startswith('h=')) :
        if REG[st]:continue
      ha={'start':0,'middle':1,'end':2}.get(e.get('an','start'),0)
      s=s.replace('ø','Ø')
      out.append(('T',e['ly'],7 if e['ly']=='TEXTO' else 8,x+o[0],y+o[1],e['h']/10*0.72,e.get('rot',0),ha,0,s))
    elif e['t']=='c':
      out.append(('C',e['ly'],8,e['x']/10+o[0],e['y']/10+o[1],e['r']/10))
  return out
def tables(st,kind):
  dr=D[st]['dr']['drawPositiva' if kind=='pos' else 'drawNegativa']
  zs=[q for q in dr['z'] if q['name'].startswith('RELAÇÃO')]
  rows=[]
  for z in zs:
    T=[e for e in dr['e'] if e['t']=='t' and z['x0']<=e['x']<=z['x1'] and z['y0']<=e['y']<=z['y1'] and e['ly']=='TEXTO']
    byy={}
    for e in T:byy.setdefault(round(e['y']),[]).append(e)
    for y in sorted(byy,reverse=True):
      r=[e['s'] for e in sorted(byy[y],key=lambda e:e['x'])]
      if len(r)>=6 and r[0].startswith('CA'):rows.append(r[1:6])
  return rows
