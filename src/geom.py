from math import *
import numpy as np
from pathlib import Path
import json,struct
V=[];F=[];total=0
def reset():
 global total
 V.clear();F.clear();total=0
def material(c):
 return [int(c[-6:][i:i+2],16)/255 for i in (0,2,4)]+[{'+':2,'*':1,'~':4,'!':5,'^':6}.get(c[0],0)]
def add(p,t,n,c):
 global total
 v=np.empty((len(p),10),'f');v[:,:3]=p;v[:,3:6]=n;v[:,6:]=c
 V.append(v);F.append(np.array(t,'I')+total);total+=len(v)
def mesh(verts,faces,c,smooth=False):
 v=np.asarray(verts,'f');t=np.asarray(faces,'i').reshape(-1,3)
 a,b,d=v[t[:,0]],v[t[:,1]],v[t[:,2]]
 n=np.cross(b-a,d-a)
 if smooth:
  q=np.zeros_like(v)
  for k in range(3):np.add.at(q,t[:,k],n)
  n=q
 else:
  v=v[t.ravel()];t=np.arange(len(v)).reshape(-1,3);n=np.repeat(n,3,axis=0)
 n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1.e-12)
 add(v,t,n,material(c))
_cube=np.array([[x,y,z] for y in [-.5,.5] for z in [-.5,.5] for x in [-.5,.5]],'f')
_fc=[[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]
def box(center,size,c):mesh(_cube*size+center,_fc,c)
def sides(k,n,cap=True):
 a=np.arange(n*(k-1));b=(a+1)%n+a//n*n
 f=np.concatenate([np.array([a,b,a+n]).T,np.array([b,b+n,a+n]).T])
 if cap:
  i=np.arange(1,n-1);h=np.array([i*0,i+1,i]).T
  f=np.concatenate([f,h,h[:,::-1]+n*(k-1)])
 return f
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def tube(points,r,c,n=8):
 p=np.array(points,float);d=unit(np.diff(p,axis=0));d=unit(np.vstack((d[0],d[:-1]+d[1:],d[-1])))
 a=np.empty_like(p);a[0]=unit(np.cross(np.eye(3)[abs(d[0]).argmin()],d[0]))
 for i in range(1,len(p)):
  x=a[i-1]-d[i]*np.dot(a[i-1],d[i]);a[i]=x/max(sqrt(np.dot(x,x)),1e-10)
 b=np.cross(d,a);phi=np.arange(n)*2*pi/n
 g=a[:,None,:]*np.cos(phi)[None,:,None]+b[:,None,:]*np.sin(phi)[None,:,None]
 v=p[:,None,:]+np.asarray(r).reshape(-1,1,1)*g
 mesh(v.reshape(-1,3),sides(len(p),n),c,n>5)
def ring(center,r,thickness,c,axis='y',n=48):
 t=np.linspace(0,2*pi,n+1);x=r*np.cos(t);y=r*np.sin(t);z=x*0
 tube(np.array(dict(x=[z,x,y],y=[x,z,y],z=[x,y,z])[axis]).T+center,thickness,c,7)
def ball(center,r,c,n=12):
 t=np.linspace(.0001,pi-.0001,n//2+1);a=np.arange(n)*2*pi/n
 v=np.stack([np.outer(np.sin(t),np.cos(a)),np.outer(np.cos(t),np.ones(n)),np.outer(np.sin(t),np.sin(a))],-1).reshape(-1,3)
 add(v*r+center,sides(len(t),n,False),unit(v/np.maximum(np.asarray(r),.00001)),material(c))
def cylinder(y,r,h,c,x=0,z=0,n=128):
 t=np.arange(n)*2*pi/n;v=np.stack([r*np.cos(t),t*0,r*np.sin(t)],-1)
 a=v+[x,y-h/2,z];b=v+[x,y+h/2,z]
 mesh(np.vstack([a,b]),sides(2,n),c)
def stage(r):
 metal='*b88752';brim='*e2b56d'
 cylinder(-.068,r,.129,'^dfc496')
 cylinder(-.017,r+.013,.022,metal)
 cylinder(-.125,r+.012,.013,metal)
 cylinder(-.148,r+.035,.036,'cfa97a')
 cylinder(-.005,r-.018,.014,'~f4e3bf')
 ring((0,-.009,0),r+.006,.011,brim,n=176)
 for inset,c in [(.055,'*c89b62'),(.086,'445e78'),(.207,'a09b88')]:
  ring((0,.003,0),r-inset,.0042,c,n=176)
 for i in range(144):
  a=pi*i/72;u=np.array([cos(a),0,sin(a)])
  long=i%12==0
  height=.193 if long else .152 if i%3==0 else .121
  tube([u*(r-.091)+[0,.003,0],u*(r-height)+[0,.003,0]],.0068 if long else .0038,'a43721' if i%36==0 else '445e78',5)
  if long:
   v=u*(r+.006)-[0,.071,0]
   ball(v,(.025,.025,.025),brim,10)
   if i%36==0:ball(v+.023*u,.014,'a43721',10)
def export(name,save=True):
 v=np.concatenate(V);t=np.concatenate(F)
 assert np.isfinite(v).all() and t.max()<len(v)
 with open('work/'+name+'.geo','wb') as f:
  f.write(struct.pack('<II',len(v),len(t)));v.tofile(f);t.tofile(f)
 if not save:return
 print(name,len(t),'tri')
 g=dict(asset=dict(version='2.0',generator='Fil · Gaudí'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name=name,mesh=0)],meshes=[dict(primitives=[])],materials=[],accessors=[],bufferViews=[],buffers=[])
 data=bytearray()
 def acc(b,kind):
  b=np.ascontiguousarray(b);d=dict(bufferView=len(g['bufferViews']),componentType=5125 if kind=='SCALAR' else 5126,count=len(b),type=kind)
  if kind=='VEC3':d.update(min=b.min(0).tolist(),max=b.max(0).tolist())
  g['accessors'].append(d);g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=b.nbytes));data.extend(b.tobytes());return len(g['accessors'])-1
 pos=acc(v[:,:3],'VEC3');norm=acc(v[:,3:6],'VEC3')
 groups={}
 for i,a in enumerate(v[t[:,0],6:].tolist()):groups.setdefault(tuple(a),[]).append(i)
 for j,(c,ids) in enumerate(groups.items()):
  rgb=np.array(c[:3])**2.2
  g['materials'].append(dict(pbrMetallicRoughness=dict(baseColorFactor=rgb.tolist()+[1],roughnessFactor=.32 if c[3]==1 else .64,metallicFactor=.84 if c[3]==1 else 0.),emissiveFactor=rgb.tolist() if c[3]==2 else [0,0,0],doubleSided=True))
  g['meshes'][0]['primitives'].append(dict(attributes=dict(POSITION=pos,NORMAL=norm),material=j,indices=acc(t[ids].ravel(),'SCALAR')))
 from surfaces import attach
 attach(g,data,v,groups,acc)
 g['buffers']=[dict(byteLength=len(data))];j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
 with open('models/'+name+'.glb','wb') as f:
  f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(data),len(j),b'JSON'));f.write(j);f.write(struct.pack('<I4s',len(data),b'BIN\0'));f.write(data)
