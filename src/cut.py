"""Original source clock and camera curves for the procedural edit."""
from math import *
from functools import lru_cache
def ramp(x):
 x=min(max(x,0.),1.)
 return x*x*(3-2*x)
def blend(a,b,u):return a+(b-a)*u
def move(a,b,u):return tuple(blend(x,y,u) for x,y in zip(a,b))
@lru_cache(None)
def size(s):
 return dict(single=1.52,schools=3.38,lamp=1.13).get(s,2.)
# time, geometry, lettering
basecuts=[
(0,'lamp','light'),(3.75,'lamp','title'),(8.0833,'wood','wood'),
(12.5,'vicens','vicens'),(16.54,'capricho','capricho'),(20.71,'palau','palau'),
(24.88,'teresa','teresa'),(29.125,'astorga','astorga'),(33.25,'botines','botines'),(37.25,'calvet','calvet'),
(41.5,'chains','sag'),(45.5,'chains','invert'),(47.625,'chains','rise'),
(50.708,'crypt','crypt'),(55.25,'bellesguard','bellesguard'),
(58.92,'park','park'),(62.54,'bench','empty'),(65.75,'batllo','batllo'),(70.625,'mila','mila'),(75.,'schools','schools'),
(78.375,'single','tower'),(83.125,'single','death'),(85.25,'temple','temple'),(87.67,'nave','later'),(91.875,'nave','empty'),(96,'','')]
def expflash(t):return exp(-((t-46.02)/.103)**2)
def original(i):
 t=i/24;idx=max(j for j,(a,b,c) in enumerate(basecuts) if t>=a)
 a,s,cap=basecuts[idx];b=basecuts[idx+1][0];u=(t-a)/(b-a);e=.52*u+.48*ramp(u);elapsed=t-a
 alpha=ramp((elapsed-.08)/.46)*ramp((b-t-.04)/.37)
 fade=ramp((t+.03)/.55)*ramp((96.-t)/1.4)
 typ=0;roll=0;exp=.76;ap=.027;warm=.44;sun=(-.66,.76,.61);foc=None
 def orbit(ang,d,y,q,w,x,aimY,bias=1.,lat=0):
  nonlocal eye,aim,lens,sun,foc
  a=radians(ang);sn=sin(a);cs=cos(a)
  eye=(d*sn+x*cs+lat*sn,y,d*cs-x*sn+lat*cs);aim=(x*cs+lat*sn,aimY,-x*sn+lat*cs)
  lens=w;sun=(sin(a-q),.72,cos(a-q));foc=dist(eye,aim)-bias
 if s=='lamp':
  typ=1
  # The blueprint and the night exposure come from the same ray and the
  # same lens. Leave space for the title only after the flame has caught.
  dolly=ramp(t/3.56)
  crane=ramp((t-3.47)/4.6)
  k=ramp((t-3.51)/2.53)
  angle=11.3+3.75*dolly+9.*crane
  orbit(angle,5.55-.87*dolly+1.62*crane,3.23-.52*dolly-1.74*crane,.9,.49,1.065-.079*dolly+.071*k+.134*crane,2.978+.053*dolly-.41*crane,.49)
  ap=.0004+.051*ramp((t-2.3)/.93)+.026*crane
  exp=.94
  fade=.91+.09*ramp(t/.29)
  alpha=ramp((t-4.91)/1.05)*ramp((8.08-t)/.59)
  cap='title' if alpha else 'empty'
 elif s=='wood':
  typ=2;eye=(.16*cos(e*pi),.92+.27*e,5.49-6.4*e);aim=(0,1.97+.47*e,-7-e*3);lens=1.136;exp=.72;ap=.012;foc=5
 elif s=='teresa':
  typ=3;eye=(.63*(1-e),1.36-.19*e,4.56-5.67*e);aim=(0,1.94+.31*e,-5.-e*2.);lens=1.12;exp=.58;foc=4;ap=.014
 elif s=='chains':
  typ=4;exp=.7;warm=.1
  if t<45.5:
   eye=move((1.32,.43,2.23),(.29,1.79,5.95),e);aim=move((0,.86,1.28),(0,2.24,0),e);lens=.78;ap=.017+.027*e;foc=dist(eye,aim)-.025-e*.88
  else:
   k=(t-45.5)/5.208
   eye=move((.29,1.79,5.95),(-.47,2.06,6.09),k);aim=(0,2.24+.245*ramp((k-.51)/.34),0);lens=.78+.44*sin(pi*ramp(k*1.57))+.166*ramp((k-.43)/.37);roll=pi*ramp((k-.088)/.542)
   ap=.044-.022*k;foc=dist(eye,aim)-.89;exp=.7+.29*ramp(k)
 elif s=='bench':
  typ=7;eye=move((3.22,1.37,2.48),(.42,1.85,3.06),e);aim=move((1.21,.91,.57),(-.47,.95,-1.04),e);lens=.51;ap=.014;exp=.46;foc=dist(eye,aim)-.49;warm=1.15
 elif s=='schools':
  orbit(-36+47*e,8.92-.14*e,3.84-2.59*e,1.03,.547,-1.02,.88,1.23);exp=.66;warm=.25
 elif s=='nave':
  typ=5;exp=1.08;warm=.17
  k=(t-87.67)/8.33
  if idx==23:
   eye=(.18*(1-e),.438+.128*e,7.12-e*5.15);aim=(0,3.07+e*2.24,-5.47);lens=1.31;ap=.007;foc=7.4
  else:
   eye=(0,.566+1.77*e,1.97-1.94*e)
   angle=blend(atan2(5.31-.566,7.44),1.567,.27*e+.73*ramp(e))
   aim=(0,eye[1]+9.*sin(angle),eye[2]-9.*cos(angle));lens=1.31-.065*e;roll=-.202*ramp(e);ap=.009;foc=9;exp=1.08-.03*e
 else:raise ValueError(s)
 if s=='chains' and t>45.5:
  exp*=1.+.35*expflash(t)
 if foc is None:foc=dist(eye,aim)
 return [i,s,cap,*eye,lens,*aim,foc,t,roll,ap,typ,exp,alpha,fade,warm,*sun,size(s)]

# All edit decisions are on exact 24 fps frames. The shot clocks stay local,
# keeping camera moves and illumination locked together across every cut.
starts=[0,29,60,80,96,156,216,264,312,372,420,468,516,540,624,696,732,792,840,900,936,1008,1080,1140,1206,1248,1308,1440]
names=['lamp','lamp','draft','joint','wood','vicens','capricho','palau','teresa','astorga','botines','calvet','rig','museum','chains','workshop','crypt','bellesguard','park','bench','batllo','mila','schools','single','single','temple','nave','']
from titles import number
enter=round(number('film-step')*.024)
# Frame numbers address the camera curves in the one-minute film.
# Only these intervals are sampled. Their concatenation lasts 600 frames.
shots=[('lamp',0,60),('wood',96,156),('teresa',312,372),
       ('museum',540,624),('chains',624,696),('workshop',696,732),
       ('bench',900,936),('schools',1080,1140),('nave',1308,1440)]
marks={j:names[j] for j in (0,4,8,13,14,19,22,26)}
spans={'wood':(.065,.75),'teresa':(.24,.84),'bench':(.30,.79),'schools':(.18,.83)}
def timing(i):
 k=max(j for j,a in enumerate(starts) if a<=i)
 return k,(i-starts[k])/(starts[k+1]-starts[k]-1)
def frame(i):
 k,u=timing(i)
 a=starts[k];b=starts[k+1];s=names[k]
 cap=marks.get(k,'empty')
 lead=16 if s=='museum' else 0 if s=='lamp' else 2
 duration={'nave':47,'museum':59,'lamp':28,'title':30,'chains':48}.get(cap,47)
 alpha=ramp((i-a-lead)/enter)*ramp((min(b-1,a+lead+duration)-i)/enter) if cap!='empty' else 0.
 if s=='lamp':
  # Move from the blueprint to the burning mantle on a continuous dolly.
  alpha=ramp((i+1)/4)*ramp((60-i)/5)
  v=original(24*(.67+3.18*i/20 if i<20 else 3.85+4.11*(i-20)/39))
 elif s=='museum':
  import funicular
  eye,aim,lens,foc,ap=funicular.camera(.19+.805*u)
  return [i,s,cap,*eye,lens,*aim,foc,38.2+5.1*u,0,ap,12,.78,alpha,1,0,*funicular.sun(u),0]
 elif s=='chains':
  v=original(24*blend(45.46,49.60,u))
  v[13]=.026
 elif s=='nave':
  v=original(24*blend(87.88,95.996,u))
  v[17]=1.-ramp((i-1415)/24)
 else:
  j=next(j for j,(_,b,_) in enumerate(basecuts) if b==s)
  lo,hi=spans[s]
  t=blend(basecuts[j][0],basecuts[j+1][0],blend(lo,hi,.78*u+.22*ramp(u)))
  v=original(24*t)
 assert v[1]==s,(i,v[1],s)
 v[0]=i;v[2]=cap;v[16]=alpha
 return v
