import re,sys,json,uuid,base64
def gid():
  c='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$';n=uuid.uuid4().int;s=''
  for i in range(22):s=c[n%64]+s;n//=64
  return s
def patch(t):
  if "'Rampa'" in t:return t
  mx=max(int(m) for m in re.findall(r'^#(\d+)=',t,re.M));n=[mx]
  L=[]
  def E(s):n[0]+=1;L.append('#%d= %s;'%(n[0],s));return n[0]
  z=4.70
  p=E('IFCCARTESIANPOINT((0.0,0.0,%.2f))'%z);a=E('IFCAXIS2PLACEMENT3D(#%d,#2,#3)'%p);pl=E('IFCLOCALPLACEMENT(#19,#%d)'%a)
  st=E("IFCBUILDINGSTOREY('%s',#9,'Rampa',$,$,#%d,$,$,.ELEMENT.,%.2f)"%(gid(),pl,z))
  els=[]
  # slab R1
  P=[(20.43012,14.58161),(20.43012,21.08161),(24.48012,21.08161),(24.48012,14.58161)]
  ps=[E('IFCCARTESIANPOINT((%.5f,%.5f))'%q) for q in P]
  poly=E('IFCPOLYLINE((%s))'%','.join('#%d'%i for i in ps+[ps[0]]));prof=E('IFCARBITRARYCLOSEDPROFILEDEF(.AREA.,$,#%d)'%poly)
  q=E('IFCCARTESIANPOINT((0.0,0.0,-0.12))');ax=E('IFCAXIS2PLACEMENT3D(#%d,#2,#3)'%q);lp=E('IFCLOCALPLACEMENT(#%d,#%d)'%(pl,ax))
  so=E('IFCEXTRUDEDAREASOLID(#%d,#4,#2,0.12)'%prof);sr=E("IFCSHAPEREPRESENTATION(#11,'Body','SweptSolid',(#%d))"%so);pd=E('IFCPRODUCTDEFINITIONSHAPE($,$,(#%d))'%sr)
  els.append(E("IFCSLAB('%s',#9,'R1 (12 cm)','Lajes maci\\X2\\00E7\\X0\\as','Maci\\X2\\00E7\\X0\\a h=12',#%d,#%d,$,.FLOOR.)"%(gid(),lp,pd)))
  def beam(name,b,h,x0,y0,x1,y1):
    import math
    L_=math.hypot(x1-x0,y1-y0);ux,uy=(x1-x0)/L_,(y1-y0)/L_
    c=E('IFCCARTESIANPOINT((0.0,%.3f))'%(-h/2));d=E('IFCDIRECTION((1.0,0.0))');a2=E('IFCAXIS2PLACEMENT2D(#%d,#%d)'%(c,d))
    pr=E('IFCRECTANGLEPROFILEDEF(.AREA.,$,#%d,%.2f,%.2f)'%(a2,b,h))
    o=E('IFCCARTESIANPOINT((%.6f,%.6f,0.0))'%(x0,y0));dz=E('IFCDIRECTION((%.6f,%.6f,0.0))'%(ux,uy));dx=E('IFCDIRECTION((%.6f,%.6f,0.0))'%(-uy,ux))
    a3=E('IFCAXIS2PLACEMENT3D(#%d,#%d,#%d)'%(o,dz,dx));lp=E('IFCLOCALPLACEMENT(#%d,#%d)'%(pl,a3))
    so=E('IFCEXTRUDEDAREASOLID(#%d,#4,#2,%.6f)'%(pr,L_));sr=E("IFCSHAPEREPRESENTATION(#11,'Body','SweptSolid',(#%d))"%so);pd=E('IFCPRODUCTDEFINITIONSHAPE($,$,(#%d))'%sr)
    els.append(E("IFCBEAM('%s',#9,'%s (%dx%d)','Retangular. Concreto armado','%dx%d',#%d,#%d,$)"%(gid(),name,round(b*100),round(h*100),round(b*100),round(h*100),lp,pd)))
  beam('VR1',0.20,0.60,20.33012,14.43161,20.33012,21.48161)
  beam('VR2',0.20,0.60,24.58012,14.43161,24.58012,21.48161)
  beam('V324',0.40,0.50,20.23012,21.28161,24.68012,21.28161)
  beam('V127',0.15,0.50,20.23012,14.50661,24.68012,14.50661)
  E("IFCRELCONTAINEDINSPATIALSTRUCTURE('%s',#9,$,$,(%s),#%d)"%(gid(),','.join('#%d'%e for e in els),st))
  t=re.sub(r"(IFCRELAGGREGATES\('[^']*',#9,\$,\$,#20,\()([^)]*)\)",lambda m:m.group(1)+m.group(2)+',#%d)'%st,t)
  t=t.replace('ENDSEC;\nEND-ISO','\n'.join(L)+'\nENDSEC;\nEND-ISO',1) if 'ENDSEC;\nEND-ISO' in t else t
  return t
if __name__=='__main__':
  f=sys.argv[1];t=open(f,encoding='latin1').read();t2=patch(t)
  i=t2.rfind('ENDSEC;');print(t2.count("'Rampa'"),len(t2)-len(t))
  open(sys.argv[2],'w',encoding='latin1').write(t2)
