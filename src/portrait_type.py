"""Letterpress title, action and three short quotations of real source."""
from portrait_view import *
from titles import strike,clean,ink,rust,val,px,seed
from functools import lru_cache
from PIL import Image,ImageFont,ImageDraw
import re
PAPER='#f9f6eb'; GRAPHITE=val('film-dim'); INDIGO='#224e60'
@lru_cache(None)
def mono(n,bold=False):
 return ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',n,index=1 if bold else 0)
def paper(h):
 a=np.random.default_rng(h).normal(0,6.9,(h,1080,1))
 return Image.fromarray(np.clip([249,246,235]+a,0,255).astype('uint8')).convert('RGBA')
@lru_cache(1)
def head():
 im=paper(180)
 # A family of weighted catenaries on two pins.
 w=3;lay=clean(1080*w,180*w);d=ImageDraw.Draw(lay)
 for j in range(20):
  line=[];q=j/19
  for i in range(221):
   u=i/220
   x=517+u*496
   y=70+19*u+(56-101*q)*(1-(cosh(3.36*(u-.5))-1)/(cosh(1.68)-1))
   y+=sin(u*pi*2.)*(29+5*cos(pi*q))
   line.append((x*w,y*w))
  d.line(line,fill=rust if j==0 else INDIGO if j%3==0 else '#81949a',width=4 if j%3==0 else 2)
 for x,y in ((517,70),(1013,89)):
  d.ellipse(((x-6)*w,(y-6)*w,(x+6)*w,(y+6)*w),fill=rust)
 im.alpha_composite(lay.resize(im.size,Image.Resampling.LANCZOS))
 j=strike(im,64,99,'Code',76,ink,'mono',-.023,tilt=-2.1)
 strike(im,j+22,99,'to',53,ink,'mono',-.01,tilt=1.7)
 strike(im,355,94,'3D',87,rust,'mono',-.035,tilt=-4)
 return im.convert('RGB')
def source(s):
 _,_,file,nums=LINES[s]
 text=Path('src',file).read_text().splitlines()
 snippets=[text[n-1] for n in nums]
 ind=min(len(t)-len(t.lstrip()) for t in snippets)
 snippets=[' '*min(2,len(x[ind:])-len(x.lstrip()))+x.strip() for x in snippets]
 return file,nums,snippets
pattern=re.compile(r"""('[^']*'|"[^"]*"|(?:[0-9]*[.])?[0-9]+|[A-Za-z_]\w*|.)""")
def codecolor(c):
 if c in 'for in range if else def return nonlocal int float float2 float3 float4 bool False True'.split():return rust
 if c in 'cos sin tan pi sqrt cosh pow powr normalize add loadmodel tube dot exp np array linspace clamp saturate mix smoothstep'.split():return INDIGO
 if c.startswith(("'",'"')):return '#6d4921'
 if re.match(r'^[0-9.]',c):return '#7f3d20'
 return ink
@lru_cache(8)
def tail(k,en,active):
 s=shots[k][0];zh,eng,_,_=LINES[s]
 im=paper(480);d=ImageDraw.Draw(im)
 # The bottom of the sheet can disappear behind a social player's controls.
 # Keep the code and active line within the print area.
 file,nums,snippets=source(s)
 title=eng if en else zh
 j=strike(im,69,48,'%02d'%(k+1),45,rust,'mono',.012,tilt=-1.2)
 d.line((j+21,28,j+10,66),fill=rust,width=3)
 strike(im,j+42,49,title,43 if en else 47,ink,'mono' if en else 'title',.002,tilt=-.62)
 d.text((1006,46),file,font=mono(30),anchor='rm',fill=INDIGO)
 d.line((67,97,1011,97),fill='#5e5b51',width=2)
 size=min(38,int(855/(.61*max(map(len,snippets)))))
 for j,(row,txt) in enumerate(zip(nums,snippets)):
  y=144+j*60
  if j==active:
   d.polygon([(42,y-9),(54,y),(42,y+9)],fill=rust)
  d.text((126,y),str(row),fill=rust if active==j else GRAPHITE,font=mono(29,active==j),anchor='rm')
  x=161
  for token in pattern.findall(txt):
   d.text((x,y),token,fill=codecolor(token),font=mono(size,j==active),anchor='lm')
   x+=mono(size).getlength(token)
  assert x<1029,(x,txt)
  if j==active:d.rectangle((x+6,y-size*.43,x+12,y+size*.49),fill=rust)
 d.line((69,314,1010,314),fill='#aca795',width=1)
 workflow='Python  /  Metal'
 strike(im,68,365,workflow,30,GRAPHITE,'mono',.002,tilt=-.34)
 # Catalogue signature follows the original cover, in the chosen language.
 if en:strike(im,682,365,'Spain Needs Gaudí',31,ink,'mono',.008,tilt=-1)
 else:strike(im,760,365,'西班牙需要高迪',35,ink,'title',.039,tilt=-1)
 im=im.convert('RGB')
 strip=Image.new('RGB',(1080,660));strip.paste(head());strip.paste(im,(0,180))
 return strip
def card(i,en=False):
 k,s,t=scene(i)
 return tail(k,en,min(2,int(t*3)))
if __name__=='__main__':
 for k in range(len(shots)):
  for en in [False,True]:tail(k,en,1)
