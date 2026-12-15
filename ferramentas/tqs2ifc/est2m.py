"""Pranchas de forma (DWG plotado pelo TQS, REV.0009) -> modelo (pilares, vigas, lajes) por pavimento."""
import sys,json,math,re,collections
sys.path.insert(0,'/tmp/claude-0/arqpy');sys.path.insert(0,'/tmp/claude-0/tqs/py')
import estreg as ER, tqs2ifc as T, reg
T.MAXW=125
# nome, cota, regex das lajes, caixa da folha (xmin,xmax,ymin,ymax), arquivo TQS para registro (ou None)
PL=[
    ('Térreo',0.40,r'^L1\d\d$|^R1$',[-34500,-28000,600,5000],'Terreo'),
    ('Mezanino',3.28,r'^L2\d\d$',[-28000,-21000,600,5000],'Mezanino'),
    ('Estacionamento',6.16,r'^L3\d\d$|^Pat|^R\d',[-21000,-14000,600,5000],'Estacionamento'),
    ('Tipo-1',9.40,r'^L4\d\d$',[-14000,-7000,600,5000],'Tipo-1'),
    ('Tipo',12.64,r'^L5\d\d$',[-7000,-500,600,5000],'TIPO'),
    ('9º Pavimento',28.84,r'^L6\d\d$',[-500,5500,600,5000],'PAVTO_9'),
    ('10º Pavimento',32.08,r'^L7\d\d$',[5500,10500,600,5000],'PAVTO_10'),
    ('Cobertura',35.68,r'^L8\d\d$',[10500,17000,600,5000],None),
    ('Casa de Máquina',36.68,r'^L9\d\d$',[17000,24000,3700,6000],None),
    ('Caixa d\'Água',38.88,r'^L10\d\d$',[17000,20950,600,3700],None),
    ('Cobertura Caixa d\'Água',43.08,r'^L11\d\d$',[20950,24000,600,3700],None)]
SLAB=re.compile(r'^(L\d{3,4}|R\d+|Pat\S*)$')
def crop(sheet,rx):
    Tall=ER.texts(sheet)
    if rx:
        labs=[t for t in Tall if t['L']=='5' and re.match(rx,t['s'])]
        xs=[t['p'][0] for t in labs];ys=[t['p'][1] for t in labs]
        box=[max(sheet[0],min(xs)-800),min(sheet[1],max(xs)+800),max(sheet[2],min(ys)-800),min(sheet[3],max(ys)+800)]
    else:
        # baldrame: caixa das vigas (layer 19)
        S=ER.segs(sheet,{'19'});xs=[p[0] for s in S for p in s];ys=[p[1] for s in S for p in s]
        box=[min(xs)-60,max(xs)+60,min(ys)-60,max(ys)+60]
    return box
def toents(box,rx,top=False):
    E=[];x0,x1,y0,y1=box
    BL={'19','4'}|({'3'} if top else set())
    mp=lambda ln:1 if ln in BL else {'7':3,'2':138,'5':113}.get(ln,118)
    for e in ER.E:
        if e['own'] is not None:continue
        ln=ER.LN.get(str(e['L']))
        if e['t']=='LINE':
            if all(x0<=p[0]<=x1 and y0<=p[1]<=y1 for p in e['p']):
                E.append({'t':'LN','L':mp(ln),'pts':[tuple(p) for p in e['p']]})
        elif e['t']=='LWPOLYLINE':
            if e['p'] and all(x0<=p[0]<=x1 and y0<=p[1]<=y1 for p in e['p']):
                L=mp(ln)
                cl=bool(e.get('c')) or math.dist(e['p'][0],e['p'][-1])<.5
                E.append({'t':'PL','L':L,'pts':[tuple(p) for p in e['p']],'closed':cl and L==3})
                if L==3 and not cl:E[-1]['L']=1   # contorno aberto na layer 7: trata como face
                if top and ln=='19' and cl and len(e['p'])<=9:
                    xs=[p[0] for p in e['p']];ys=[p[1] for p in e['p']]
                    if 15<=min(max(xs)-min(xs),max(ys)-min(ys)) and max(max(xs)-min(xs),max(ys)-min(ys))<=230:
                        E[-1]['L']=3;E[-1]['closed']=True
        elif e['t'] in('ARC',):
            c=e['c']
            if x0<=c[0]<=x1 and y0<=c[1]<=y1:
                a0,a1=e['a'];a1=a1+2*math.pi if a1<a0 else a1;n=max(3,int((a1-a0)/0.12))
                P=[(c[0]+e['r']*math.cos(a0+(a1-a0)*k/n),c[1]+e['r']*math.sin(a0+(a1-a0)*k/n)) for k in range(n+1)]
                E.append({'t':'PL','L':1 if (ln in BL or ln=='7') else 118,'pts':P,'closed':False})
        elif e['t']=='CIRCLE':
            c=e['c']
            if x0<=c[0]<=x1 and y0<=c[1]<=y1:E.append({'t':'CI','L':3 if ln=='7' else 118,'c':tuple(c),'r':e['r']})
    for t in ER.texts(box):
        s=t['s'];d={'t':'TX','p':t['p'],'s':s,'h':t['ht'],'rot':t['rot']}
        if (t['L']=='7' or (top and t['L']=='5')) and re.match(r'^P\d+\w*$',s):E.append(dict(d,L=9))
        elif t['L']=='5' and SLAB.match(s):
            if not rx or re.match(rx,s):E.append(dict(d,L=10))
        elif t['L']=='5':E.append(dict(d,L=8))
        elif t['L']=='3' and s.startswith('h='):E.append(dict(d,L=13))
        elif t['L']=='3' and re.match(r'^\{?\d',s):E.append(dict(d,L=11));E.append(dict(d,L=12))
    return E
def build():
    out=[]
    for nm,z,rx,sheet,tq in PL:
        box=crop(sheet,rx);E=toents(box,rx,top=z>36)
        P=T.pillars(E);B=T.beams(E,P);L=T.slabs(E,P,B) if rx else []
        out.append({'name':nm,'z':z,'box':box,'tqs':tq,'E':E,'P':P,'B':B,'L':L})
        print(nm,z,'pilares',len(P),'vigas',len(B),'lajes',len([l for l in L if 'poly' in l]),'vazou',[l['name'] for l in L if 'poly' not in l],'P?',sum(q['name']=='P?' for q in P),'h?',sum(1 for b in B if b.get('hguess')))
    return out
if __name__=='__main__':
    M=build()
    import pickle;pickle.dump([{k:v for k,v in m.items()} for m in M],open('/tmp/claude-0/est/model.pkl','wb'))
