"""Depth and parallax for the gaslight shot. Distances are in lamp-study units."""
from geom import *
from random import Random

def plaza():
 rng=Random(1879)
 # Lamp geometry always comes first in this scene. The lighting pass uses the
 # distance to the shaft to separate the lamps from the surrounding arcades.
 bins={}
 def polygon(c,*v):
  a,b=bins.setdefault(c,([],[]));i=len(a)
  a.extend(v)
  for j in range(1,len(v)-1):b.append((i,i+j,i+j+1))
 def cube(x,y,z,a,b,c,col):
  p=[(x+i*a*.5,y+j*b*.5,z+k*c*.5) for k in [-1,1] for j in [-1,1] for i in [-1,1]]
  for q in ((0,2,3,1),(6,4,5,7),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)):
   polygon(col,*(p[i] for i in q))
 def arch(x,y,z,r,th,h,c):
  def pt(i,R):
   a=i*pi/28;return (x+cos(a)*R,y+sin(a)*R,z)
  for i in range(28):
   polygon(c,pt(i,r),pt(i+1,r),pt(i+1,r+th),pt(i,r+th))
   if h:
    polygon('9c805b',pt(i,r+th),pt(i+1,r+th),(pt(i+1,r+th)[0],h,z),(pt(i,r+th)[0],h,z))
 stone='ae9069';iron='*252727'
 for i in range(-10,9):
  x=i*2.16-.15
  z=-8.74
  cube(x,3.69,z-1.25,2.16,7.41,.33,'675443')
  cube(x,5.06,z-.24,2.16,4.75,.42,rng.choice(['b99b74','b18e69','b38d67']))
  arch(x,1.57,z,.905,.175,2.83,'d5bf91')
  arch(x,1.57,z+.034,.948,.042,0,'efcc92')
  for d in [-1,1]:
   cube(x+d*.992, .807,z-.22,.174,1.62,.54,stone)
   cube(x+d*.975,1.574,z,.211,.113,.68,'eac995')
  for y,w in [(2.82,.119),(2.97,.048),(5.06,.07),(7.19,.14),(7.43,.095)]:
   cube(x,y,z+.068,2.161,w,.31,'e4c793')
  for y in (3.947,6.02):
   cube(x,y,z+.03,1.088,1.67,.097,'423933')
   cube(x,y,z+.10,.978,1.54,.058,rng.choice(['+d08646','+592e19','24222b','32292b','242830','+91602d','292529']))
   for j in [-1,0,1]:cube(x+j*.487,y,z+.14,.036,1.58,.081,'372e27')
   for j in [0,1]:cube(x,y+.41*j,z+.139,1.02,.029,.07,'372e26')
   for j in [-1,1]:
    cube(x+j*.692,y,z+.12,.29,1.54,.072,'353730')
    for k in range(11):cube(x+j*.692,y-.695+k*.136,z+.173,.31,.022,.02,'574335')
   cube(x,y+.844,z+.132,1.23,.09,.224,'d6bd96')
   cube(x,y-.813,z+.165,1.53,.086,.579,'c9b192')
   for k in range(12):
    cube(x+(k-5.5)*.117,y-.517,z+.428,.018,.57,.021,iron)
   for dy in [-.291,-.335,-.65]:cube(x,y+dy,z+.43,1.437,.023,.029,iron)
  cube(x,.87,z-.96,1.41,1.61,.059,rng.choice(['+aa6131','24202b','+b86532','+603e27']))
  ball((x,2.,z-.782),.06,'+ffb04d',8)
  for j in [-1,0,1]:cube(x+.45*j,.85,z-.773,.045,1.65,.08,'342521')
 cube(0,-.042,0,50,.08,45,'493e35')
 # Feathered palm silhouettes, each leaf has its own midrib and paired leaflets.
 for x,z,h in [(-5.03,-4.9,5.18),(3.34,-6.87,6.05),(-10.,-6.14,6.91),(8.95,-7.15,5.91)]:
  tube([(x-.24,0,z),(x+.07,h*.59,z),(x,h,z)],[.19,.132,.149],'42342d',12)
  for k in range(21):
   a=k*2.4;e=rng.uniform(1.46,2.6)
   rise=rng.uniform(.26,1.49);drop=rng.uniform(.88,2.29)
   def leaf(u,v=0):
    return (x+e*u*cos(a)-v*sin(a),h+rise*u-drop*u*u-abs(v)*.47,z+e*u*sin(a)+v*cos(a))
   tube([leaf(j/9) for j in range(10)],np.linspace(.027,.003,10),'584934',4)
   for j in range(23):
    u=.115+.035*j
    w=.194*sqrt(sin(3.14*u))*rng.uniform(.93,1.3)
    for side in [-1,1]:
     polygon(rng.choice(['23352c','304132','445637']),leaf(u),leaf(u+.034),leaf(u+.117,w*side),leaf(u+.096,w*side))
 for c,(v,f) in bins.items():mesh(v,f,c)
