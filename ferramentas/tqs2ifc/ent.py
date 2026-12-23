import sys;sys.path.insert(0,'/tmp/claude-0/tqs/py');from lj import load
def ents(f):
    o=load(f)['OBJECTS'];out=[];cur=None
    for x in o:
        t=x.get('entity')
        if not t: continue
        L=x['layer'][1] if isinstance(x.get('layer'),list) else None
        if t=='POLYLINE_2D': cur={'t':'PL','L':L,'pts':[],'closed':(x.get('flag',0)&1)};out.append(cur)
        elif t=='VERTEX_2D' and cur is not None: cur['pts'].append(tuple(x['point'][:2]))
        elif t=='SEQEND': cur=None
        elif t=='LINE': out.append({'t':'LN','L':L,'pts':[tuple(x['start'][:2]),tuple(x['end'][:2])]})
        elif t=='CIRCLE': out.append({'t':'CI','L':L,'c':tuple(x['center'][:2]),'r':x['radius']})
        elif t=='TEXT': out.append({'t':'TX','L':L,'p':tuple(x['ins_pt'][:2]),'s':x.get('text_value'),'h':x.get('height'),'rot':x.get('rotation',0)})
        elif t=='INSERT': out.append({'t':'IN','L':L,'p':tuple(x['ins_pt'][:2]),'x':x})
    return out
