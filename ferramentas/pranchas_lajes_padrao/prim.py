# extract simple primitives from a DXF modelspace (expands INSERT/DIMENSION). out pickle list of dicts
import ezdxf,sys,pickle,math
from ezdxf.colors import aci2rgb
d=ezdxf.readfile(sys.argv[1]);m=d.modelspace();LC={l.dxf.name:l.dxf.color for l in d.layers}
P=[]
def col(e,par=None):
  c=e.dxf.get('color',256)
  if c==0 and par is not None:return par
  if c in(256,0):c=abs(LC.get(e.dxf.layer,7))
  return c
def do(e,par=None,lay=None):
  t=e.dxftype();L=lay if (lay and e.dxf.get('layer','0')=='0') else e.dxf.get('layer','0');c=col(e,par)
  try:
    if t=='LINE':a,b=e.dxf.start,e.dxf.end;P.append(('L',L,c,a.x,a.y,b.x,b.y))
    elif t=='LWPOLYLINE':
      p=[(q[0],q[1]) for q in e.get_points()]
      if e.closed:p.append(p[0])
      for i in range(len(p)-1):P.append(('L',L,c,p[i][0],p[i][1],p[i+1][0],p[i+1][1]))
    elif t=='POLYLINE':
      p=[(v.dxf.location.x,v.dxf.location.y) for v in e.vertices]
      if e.is_closed:p.append(p[0])
      for i in range(len(p)-1):P.append(('L',L,c,p[i][0],p[i][1],p[i+1][0],p[i+1][1]))
    elif t in('SOLID','TRACE'):
      v=[e.dxf.vtx0,e.dxf.vtx1,e.dxf.vtx3,e.dxf.vtx2];P.append(('S',L,c,[(q.x,q.y) for q in v]))
    elif t=='CIRCLE':q=e.dxf.center;P.append(('C',L,c,q.x,q.y,e.dxf.radius))
    elif t=='ARC':q=e.dxf.center;P.append(('A',L,c,q.x,q.y,e.dxf.radius,e.dxf.start_angle,e.dxf.end_angle))
    elif t=='TEXT' or t=='ATTRIB':
      p=e.dxf.insert;ha=e.dxf.get('halign',0);va=e.dxf.get('valign',0)
      if ha or va:p=e.dxf.get('align_point',p)
      st=e.dxf.get('style','Standard');wf=e.dxf.get('width',1)
      P.append(('T',L,c,p.x,p.y,e.dxf.height,e.dxf.get('rotation',0),ha,va,e.dxf.text,wf,st))
    elif t=='MTEXT':
      p=e.dxf.insert;ap=e.dxf.get('attachment_point',1)
      P.append(('M',L,c,p.x,p.y,e.dxf.char_height,e.dxf.get('rotation',0),ap,e.plain_text(),e.dxf.get('width',0)))
    elif t=='HATCH':
      for path in e.paths:
        try:
          vs=[(v[0],v[1]) for v in path.vertices]
          if len(vs)>=3:P.append(('H',L,c,vs))
        except Exception:pass
    elif t in('INSERT','DIMENSION'):
      for v in e.virtual_entities():do(v,c,L)
  except Exception as ex:pass
for e in m:do(e)
pickle.dump(P,open(sys.argv[2],'wb'));
from collections import Counter;print(len(P),Counter(p[0] for p in P))
