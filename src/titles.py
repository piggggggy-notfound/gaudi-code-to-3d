from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
import numpy as np
import math
catalog={
'lamp':('1879','皇家广场路灯','Fanals de la Plaça Reial','Barcelona'),
'wood':('1883','马塔罗漂白车间','Nau Gaudí','Mataró'),
'vicens':('1883–1885','维森斯之家','Casa Vicens','Barcelona'),
'capricho':('1883–1885','奇想屋','El Capricho','Comillas'),
'palau':('1886–1890','古埃尔宫','Palau Güell','Barcelona'),
'teresa':('1888–1890','圣特蕾莎学院','Col·legi de les Teresianes','Barcelona'),
'astorga':('1889–1893','阿斯托加主教宫','Palacio Episcopal','Astorga'),
'botines':('1891–1892','博蒂内斯之家','Casa Botines','León'),
'calvet':('1898–1900','卡尔维特之家','Casa Calvet','Barcelona'),
'chains':('1898','悬索模型','Model funicular','Santa Coloma de Cervelló'),
'crypt':('1898–1914','古埃尔工业村教堂','Cripta de la Colònia Güell','Colònia Güell'),
'bellesguard':('1900–1909','贝列斯瓜尔塔','Torre Bellesguard','Barcelona'),
'park':('1900–1914','古埃尔公园','Park Güell','Barcelona'),
'batllo':('1904–1906','巴特罗之家','Casa Batlló','Barcelona'),
'mila':('1906–1912','米拉之家','Casa Milà · La Pedrera','Barcelona'),
'schools':('1909','圣家堂学校','Escoles de la Sagrada Família','Barcelona'),
'temple':('1930','圣家堂 · 四塔落成','Façana del Naixement','Barcelona')}
import re,glob
from functools import lru_cache
# CSS and the offline title renderer share the same palette and optical sizes.
css=Path('gallery/tokens.css').read_text()
tokens=dict(re.findall(r'--([\w-]+)\s*:\s*([^;{}]+);',css))
def val(key):return tokens[key].strip()
def number(key):return float(re.match(r'[0-9.]+',val(key)).group(0))
def px(key):return int(number(key))
W,H=1920,960
S=px('film-grid');X=round(number('film-margin')*W/100/S)*S
ink=val('film-ink');quiet=val('film-dim');rust=val('cinnabar')
white=val('reverse-ink');silver=val('reverse-dim');peach=val('film-warm')
title=px('film-title');face=px('film-name');meta=px('film-caption');quote=px('film-quote')
def plate(layer):
 return Image.frombytes('RGBA',layer.size,layer.convert('RGBa').tobytes())
catalog.update(bench=('1900–1914','古埃尔公园 · 碎瓷长椅','Banc ondulant','Barcelona'),single=('1925','圣家堂 · 首座钟塔','Torre de Sant Bernabé','Barcelona'),nave=('2010','圣家堂中殿','La nau central','Barcelona'))
catalog['temple']=('1930','圣家堂 · 诞生立面','Façana del Naixement','Barcelona')
catalog['museum']=('1983','圣家堂博物馆 · 多索悬挂模型','Maqueta polifunicular','Barcelona')
labels={k:(a.split('–')[0],b) for k,(a,b,c,d) in catalog.items()}
labels.update(chains=('1898','古埃尔工业村 · 悬索模型'),crypt=('1898','古埃尔工业村教堂'))
# Dry ribbon on uncoated stock. Work at triple resolution to decouple
# the type slug, paper fibres and wear at its edge from output pixels.
import cv2,math,sys
cv2.setNumThreads(1)
ink=val('press-carbon');rust=val('press-red')
szdate=px('press-size')
def seed(body):return sum((i+11)*ord(t) for i,t in enumerate(body))%16777215
@lru_cache(None)
def font(kind,n):
 base='/System/Library/Fonts/'
 if kind=='mono':return ImageFont.truetype(base+'Courier.ttc',n,index=1)
 if kind=='latin':return ImageFont.truetype(base+'Supplemental/AmericanTypewriter.ttc',n,index=2)
 return ImageFont.truetype(base+'Supplemental/Songti.ttc',n,index=0 if kind=='title' else 1)
@lru_cache(220)
def slug(c,n,kind,key,col):
 rng=np.random.default_rng(key)
 def normal():return rng.standard_normal()
 A=3;B=int(n*1.83);d=B*A;f=font(kind,n*A)
 stamp=Image.new('L',(d,d))
 ImageDraw.Draw(stamp).text((d/2,d/2),c,fill=255,font=f,anchor='mm',stroke_width=1 if n<56 else 0)
 k=np.array(stamp).astype('f')/255
 angle=rng.uniform(-3.15,3.15)
 trans=cv2.getRotationMatrix2D((d*.5,d*.5),angle,rng.uniform(.977,1.028))
 trans[0,1]+=.014*normal()
 k=cv2.warpAffine(k,trans,(d,d))
 def noise(res):
  return cv2.resize(rng.normal(size=(res,res)).astype('f'),(d,d),interpolation=cv2.INTER_CUBIC)
 y,x=np.mgrid[:d,:d].astype('f')
 h=n*.034
 def fuzz():return A*(.24*noise(B//2)+.24*noise(B)+.13*noise(B//5))
 k=cv2.remap(k,x+fuzz(),y+fuzz(),cv2.INTER_LINEAR)
 pressure=rng.uniform(.84,1.15)
 bleed=cv2.GaussianBlur(cv2.dilate(k,np.ones((4,4),'B')),(0,0),1.7)
 ghost=np.roll(k,(-2,3),(0,1))
 fine=noise(B*2);cloth=noise(B//3)
 k=(k*.99+.32*bleed+.18*ghost)*(1.+.17*cloth+.22*fine+.16*noise(B))*pressure
 k=np.where(fine+.65*cloth<-2.,k*.17,k)
 dot=cv2.GaussianBlur(k,(0,0),4.)*(noise(B)>.98)
 k=cv2.resize(np.clip(k+.38*dot,0.,1.),(B,B),interpolation=cv2.INTER_AREA)
 k=np.clip(k**.90,0,1)
 rgb=np.array(list(bytes.fromhex(col[1:])),dtype='f')
 a=np.zeros((B,B,4),'B');a[:,:,:3]=(rgb+np.maximum(0,rng.normal(0,8,(B,B,1)))).clip(0,255)
 a[:,:,3]=np.rint(255*k)
 return Image.fromarray(a)
def strike(im,x,y,s,size,col,kind='cn',track=.012,drift=0.,tilt=0.):
 rng=np.random.default_rng(seed(s))
 for i,c in enumerate(s):
  adv=size*(.608 if kind=='mono' else .62 if kind=='latin' else .54 if c in ' ·' else .966)
  if c!=' ':
   z=slug(c,size,kind,seed(s)+i,col)
   dx=size*.014*rng.normal();dy=size*.029*rng.normal()+drift*i
   a=math.radians(tilt)
   cx=x+adv*.5*math.cos(a);cy=y+adv*.5*math.sin(a)
   if tilt:z=z.rotate(-tilt,resample=Image.Resampling.BICUBIC)
   im.alpha_composite(z,(round(cx-z.width*.5+dx),round(cy-z.height*.5+dy)))
  x+=(adv+size*track)*math.cos(math.radians(tilt));y+=(adv+size*track)*math.sin(math.radians(tilt))
 return x
# Short Spanish captions. Proper names retain their local spelling.
castellano={
 'lamp':'Plaza Real', 'wood':'Nave de Mataró','vicens':'Casa Vicens','capricho':'Comillas',
 'palau':'Palacio Güell','teresa':'Teresianas','astorga':'Astorga','botines':'Casa Botines',
 'calvet':'Casa Calvet','chains':'Catenarias','museum':'Museo','crypt':'Cripta Güell',
 'bellesguard':'Bellesguard','park':'Parque Güell','bench':'Banco de mosaico','batllo':'Casa Batlló',
 'mila':'Casa Milà','schools':'Escuelas','single':'Primera torre','temple':'Nacimiento','nave':'Nave central'}
assert castellano.keys()==labels.keys()
def clean(w=W,h=H):return Image.new('RGBA',(w,h))
rev={'lamp','wood','teresa','chains','bench','nave' ,'museum'}
# These are catalogue titles, not subtitles. Keep the Spanish notes on
# their own moving rule, away from the historic date in the left margin.
english={
 'lamp':['Royal Square Lamps'],'wood':['Mataró','Bleaching Shed'],
 'vicens':['Vicens House'],'capricho':['El Capricho'],
 'palau':['Güell Palace'],'teresa':['Teresian College'],
 'astorga':['Episcopal Palace','of Astorga'],'botines':['Botines House'],
 'calvet':['Calvet House'],'chains':['Colònia Güell','Catenary Model'],
 'museum':['Sagrada Família Museum','Hanging Model Study'],
 'crypt':['Colònia Güell Church'],'bellesguard':['Bellesguard Tower'],
 'park':['Park Güell'],'bench':['Park Güell','Mosaic Bench'],
 'batllo':['Batlló House'],'mila':['Milà House'],
 'schools':['Sagrada Família','Schools'],'single':['Sagrada Família','First Bell Tower'],
 'temple':['Sagrada Família','Nativity Façade'],'nave':['Sagrada Família','Central Nave']}
assert english.keys()==labels.keys()
def caption_text(key,lang):
 if lang=='en':return english[key]
 lines={'museum':['圣家堂博物馆','多索模型研究'],'chains':['古埃尔工业村','悬索模型'],'bench':['古埃尔公园','碎瓷长椅'],'temple':['圣家堂','诞生立面'],'single':['圣家堂','首座钟塔'],'wood':['马塔罗','漂白车间']}
 return lines.get(key,[labels[key][1]])
@lru_cache(14)
def lettering(key,lang):
 # Retain the dry type impression across every frame. Only its position changes.
 layers=[]
 def save(im,delay):
  box=im.getbbox()
  layers.append((im.crop(box),box[0],box[1],delay))
 neg=key in rev; c=white if neg else ink
 date=catalog[key][0]
 baseline=px('press-period-y')
 im=clean()
 right=strike(im,X,baseline,date,px('press-period'),white if neg else rust,'mono',.024,tilt=-.86)
 save(im,-1)
 for k,line in enumerate(caption_text(key,lang)):
  im=clean();xx=X+(43 if k else 0);yy=px("press-label-y")+61*k
  if lang=='zh':strike(im,xx,yy,line,face,c,'title',.045,tilt=1.2 if k else -1.19)
  else:strike(im,xx,yy,line,px('press-english'),c,'mono',-.012,tilt=1.2 if k else -1.19)
  save(im,2*k)
 return layers
def contact(layer):
 # The alpha left after subtracting the white ink is a small contact
 # shadow. The Metal pass limits it to bright parts of the background.
 alpha=np.asarray(layer.getchannel(3))
 bleed=cv2.dilate(alpha,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
 shadow=cv2.GaussianBlur(bleed,(13,13),1.65)
 edge=Image.new('RGBA',layer.size,(0,0,0,0))
 edge.putalpha(Image.fromarray(shadow))
 edge.alpha_composite(layer)
 return edge
def base(key,lang='zh',elapsed=None,backing=True):
 im=clean()
 for layer,x,y,delay in lettering(key,lang):
  if elapsed is not None:
   # The date is a fixed register. Slide the printed words in by a fraction
   # of one glyph. Start the second line two frames after the first.
   dur=number('press-settle')*.024
   ease=max(0.,1.-max(0.,elapsed-delay)/dur)**3 if delay>=0 else 0.
   if ease>.001:
    shift=number('press-line-shift')*ease
    mat=np.array([[1,0,12-shift],[0,1,4+shift*.34]],np.float32)
    raw=cv2.warpAffine(np.asarray(layer.convert('RGBa')),mat,(layer.width+24,layer.height+10))
    layer=Image.frombytes('RGBa',(raw.shape[1],raw.shape[0]),raw.tobytes()).convert('RGBA')
    x-=12;y-=4
  im.alpha_composite(layer,(x,y))
 if key in rev and backing:
  l,t,r,b=im.getbbox()
  box=(l-12,t-12,r+12,b+12)
  im.paste(contact(im.crop(box)),box)
 return im
