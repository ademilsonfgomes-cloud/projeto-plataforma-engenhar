import json,sys,math,re
sys.path.insert(0,'/tmp/claude-0/arqpy');sys.path.insert(0,'/tmp/claude-0/tqs/py')
import numpy as np
D=json.load(open('/tmp/claude-0/est/est_c.json'));E=D['E'];LN=D['L']
import reg
def segs(box,layers):
    x0,x1,y0,y1=box;S=[]
    for e in E:
        if e['own'] is not None or LN.get(str(e['L'])) not in layers:continue
        if e['t']=='LINE':P=e['p']
        elif e['t']=='LWPOLYLINE':P=e['p']+([e['p'][0]] if e.get('c') else [])
        else:continue
        for a,b in zip(P,P[1:]):
            if x0<=a[0]<=x1 and y0<=a[1]<=y1 and x0<=b[0]<=x1 and y0<=b[1]<=y1:S.append((tuple(a),tuple(b)))
    return S
def texts(box):
    x0,x1,y0,y1=box;out=[]
    for e in E:
        if e['own'] is None and e['t'] in('TEXT','MTEXT') and e['s'] and x0<=e['p'][0]<=x1 and y0<=e['p'][1]<=y1:
            out.append({'s':re.sub(r'\\[A-Za-z][^;]*;|[{}]','',e['s']).strip(),'p':tuple(e['p']),'L':LN.get(str(e['L'])),'rot':e.get('rot') or 0,'ht':e.get('ht')})
    return out
if __name__=='__main__':
    box=list(map(float,sys.argv[1:5]));f=sys.argv[5]
    A=segs(box,{'19','7'});T=reg.tqs_segs('/tmp/claude-0/tqs/dxf/'+f+'.json',{1,2,3,4})
    print(len(A),len(T),[round(float(v),2) for v in reg.register(A,T)])
