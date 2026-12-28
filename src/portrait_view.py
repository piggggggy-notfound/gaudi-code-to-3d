"""Cutaway camera and fabrication passes, one record per source frame."""
from cut import frame,ramp,shots
from portrait_lines import LINES
from pathlib import Path
from math import *
import struct,numpy as np
root=Path('work/portrait')
counts={}
assert [s for s,a,b in shots]==list(LINES)
def scene(i):
 for k,(s,a,b) in enumerate(shots):
  if a<=i<b:return k,s,(i-a)/(b-1-a)
 raise ValueError(f"Frame {i} is outside the procedural edit")
def filter_geo(s):
 # Keep the original triangle indices. Select materials of the ribs and
 # open the outer shell to show the structure along the whole building.
 p=Path('work/'+s+'.geo');out=root/(s+'.geo')
 if out.exists() and out.stat().st_mtime>=max(p.stat().st_mtime,Path(__file__).stat().st_mtime):return
 with p.open('rb') as f:v,t=struct.unpack('II',f.read(8))
 q=np.memmap(p,mode='r',dtype=np.float32,shape=(v,10),offset=8)
 tri=np.memmap(p,mode='r',dtype=np.uint32,shape=(t,3),offset=8+40*v)
 a=q[tri[:,0]]
 if s=='wood':
  clr=np.rint(a[:,6:9]*255).astype('i')@np.array([65536,256,1])
  keep=np.isin(clr,[int(c,16) for c in 'AE7348 A26940 986139 AE6C3D B2784F A56A44 C28A55 BA8251 A97C4D 74472E 825237 875334 403B32 8A7052'.split()])
  # Isolate the thirteen bolted laminated parabolas from the purlins.
  mid=(q[tri[:,0],:3]+q[tri[:,1],:3]+q[tri[:,2],:3])/3.
  x,y,z=mid.T
  keep&=(abs(x)<3.045)&(abs(z-1.5*np.round(z/1.5))<.205)
  keep&=(abs(y-4.06+4*(x/2.89)**2)<.198*np.hypot(1,8*x/(2.89**2)))|((y<.42)&(abs(x)>2.48))

 elif s=='bench':keep=(a[:,1]>=-.05)&(abs(a[:,0])<5.7)&(a[:,2]<2.2)
 else:raise ValueError(s)
 with out.open('wb') as f:
  f.write(struct.pack('II',v,int(keep.sum())));q.tofile(f);tri[keep].tofile(f)
def row(i):
 k,s,t=scene(i);u=.4*t+.6*ramp(t)
 model=s;tex=s;count=counts.get(s,0);kind=0;clip=0;roll=0;axis=0;floor=0
 pitch=14-6*u
 elev=dict(lamp=2.,single=1.74,bench=.65,schools=.8,museum=2.18,chains=2.45,workshop=1.03)
 x=0;y=elev.get(s,2.);z=0
 span={'lamp':5.02,'schools':4.69}.get(s,5.38)
 angle=90+(-1 if k%2 else 1)*(31-43*u)
 if s=='lamp':angle=11+47*u;pitch=6-5*u;y=2.02
 if s=='wood':
  model='portrait/wood';angle=30+30*u;pitch=24-12*u;span=15.57;z=-3.;y=2.05;axis=4
 elif s=='teresa':
  kind=2;angle=56+18*u;pitch=12-6*u;clip=.94-1.45*u
  z=-3.;span=13.95;axis=4
 elif s=='bench':model='portrait/bench';angle=31+21*u;pitch=32+15*u;span=7.82;axis=1
 elif s=='workshop':angle=25-50*u;model='cast';span=4.03;pitch=18.;axis=1
 elif s=='nave':
  kind=2;clip=4.62-4.8*ramp(t*1.65);angle=59+44*u;pitch=11-18*u;x=-1.6
  span=21.7-3.45*u;y=6.07+.73*u;axis=0;floor=-10
 elif s=='museum':angle=-22+38*u;pitch=-4-9*u;axis=2;span=5.96;floor=-10
 elif s=='chains':
  angle=11-20*u;pitch=5;axis=2;roll=frame(i)[12];floor=-10;span=5.83+3.34*abs(sin(roll))
 elif s=='schools':angle=-36+55*u;axis=1;pitch=21.-9*u
 angle=radians(angle);pitch=radians(pitch)
 R=np.array([cos(angle),0,-sin(angle)])
 W=np.array([-sin(angle)*sin(pitch),cos(pitch),-cos(angle)*sin(pitch)])
 A,B=R*cos(roll)+W*sin(roll),W*cos(roll)-R*sin(roll)
 edge=-.45+1.037*ramp(.055+1.035*t)
 finish=-.51+1.12*ramp(1.35*t-.29)
 if s in ['wood','teresa']:edge=-.52+1.09*ramp(.1+1.19*t);finish=-.58+1.11*ramp(1.33*t-.25)
 if s=='nave':edge=-.4+.96*ramp(t*1.77);finish=-.48+1.02*ramp((t-.26)*1.7)
 lightAng=angle-1.14+.4*u
 return [i,model,tex,count,*A,span,*B,t,x,y,z,floor,kind,edge,finish,clip,sin(lightAng),1.3,cos(lightAng),axis]
def write(indices,path):
 for s in {scene(i)[1] for i in indices} & {'wood','bench'}:filter_geo(s)
 path.write_text(''.join(' '.join(map(str,row(i)))+'\n' for i in indices))
