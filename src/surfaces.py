"""Small repeating material samples, generated from periodic noise in object space."""
from functools import lru_cache
import numpy as np,struct,zlib
def png(a):
 def chunk(kind,data):
  return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data))
 h,w=a.shape
 scan=b''.join(b'\0'+row.tobytes() for row in a)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,0,0,0,0))+chunk(b'IDAT',zlib.compress(scan,5))+chunk(b'IEND',b'')
@lru_cache
def sample(pine=False):
 n=384
 rng=np.random.default_rng(2322+int(pine))
 y,x=np.mgrid[0:n,0:n]/n
 def octave(w,h):
  q=rng.normal(size=(h,w))
  u,v=x*w,y*h
  i,j=np.floor(u).astype(int),np.floor(v).astype(int)
  a,b=u-i,v-j
  a*=a*(3-2*a);b*=b*(3-2*b)
  return (1-b)*(q[j,i]*(1-a)+q[j,(i+1)%w]*a)+b*(q[(j+1)%h,i]*(1-a)+q[(j+1)%h,(i+1)%w]*a)
 if pine:
  flow=y*56+.54*octave(2,4)+.25*octave(4,6)
  result=216+8*octave(7,28)+12*np.sin(2*np.pi*flow)+10*octave(12,175)+3*octave(n,n)
 else:
  result=222+4*octave(6,6)+5*octave(28,28)+6*octave(126,126)+5*octave(n,n)
 return png(np.clip(result,140,255).astype('uint8'))
def attach(g,buf,verts,groups,access):
 def image(data,mime):
  images=g.setdefault('images',[]);textures=g.setdefault('textures',[])
  view=dict(buffer=0,byteOffset=len(buf),byteLength=len(data))
  g['bufferViews'].append(view);buf.extend(data);buf.extend(b'\0'*(-len(buf)%4))
  images.append(dict(bufferView=len(g['bufferViews'])-1,mimeType=mime))
  textures.append(dict(source=len(images)-1));return dict(index=len(textures)-1)
 key={}
 x,y,z=verts[:,:3].T
 normal=np.abs(verts[:,3:6]).argmax(1)
 uv=np.column_stack([np.where(normal==0,z,x),np.where(normal==1,z,y)])*.87
 wood=verts[:,9]==6
 uv[wood,0]=(x[wood]+.86*y[wood])*.74
 uv[wood,1]=(.33*y[wood]-.17*x[wood]+z[wood])*1.35
 uvindex=access(uv,'VEC2')
 for j,c in enumerate(groups):
  m=c[3]
  if m not in (0,4,5,6):continue
  material=g['materials'][j]['pbrMetallicRoughness']
  g['meshes'][0]['primitives'][j]['attributes']['TEXCOORD_0']=uvindex
  grain=m==6
  if grain not in key:key[grain]=image(sample(grain),'image/png')
  material['baseColorTexture']=key[grain]
  material['baseColorFactor']=[min(1.,k*(1.365 if grain else 1.27)) for k in material['baseColorFactor'][:3]]+[1.]
  material['roughnessFactor']=.63 if grain else .835
