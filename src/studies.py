from geom import *
import random
def chains():
 brass='*bd7834';cord='!18325a'
 edge='*cb9655';gold='*e2b56d';paper='~f4e3bf';maple='^dfc496'
 indigo='445e78';guide='a09b88';red='e64a26'
 anchors=(-2.87,-1.50,1.50,2.87)
 stations=(-1.44,-.96,-.48,0,.48,.96,1.44)
 # The camera rolls through 180 degrees. The working face always looks down.
 face=4.175
 def outline(inset,y):
  v=[]
  for k,(x,z) in enumerate([(3.01,1.61),(-3.01,1.61),(-3.01,-1.61),(3.01,-1.61)]):
   for a in np.linspace(k*pi/2,(k+1)*pi/2,9):
    v.append((x+(.19-inset)*cos(a),y,z+(.19-inset)*sin(a)))
  return np.array(v)
 # A stepped maple moulding with two slender brass bindings. Connect adjacent
 # contours directly so there are no overlapping faces in the exported GLB.
 front=outline(.064,face)
 n=len(front);i=np.arange(n)
 fan=np.stack([i*0+n,i,(i+1)%n],axis=1)
 mesh(np.vstack([front,[0,face,0]]),fan,paper)
 last=front
 for inset,h,finish in [(.047,.014,paper),(.023,.014,gold),(.017,.020,gold),
                         (.017,.034,edge),(.033,.042,edge),(.033,.120,maple),
                         (.020,.127,edge),(.020,.137,gold),(.012,.137,maple),
                         (0,.149,maple),(0,.166,maple),(.016,.181,maple)]:
  rim=outline(inset,face+h)
  mesh(np.vstack([rim,last]),sides(2,n,False),finish)
  last=rim
 mesh(np.vstack([last,[0,face+.181,0]]),fan[:,::-1],maple)
 # Inlaid scales follow the rolled edge. The short divisions land exactly
 # on the seven transverse cord stations, six subdivisions per bay.
 for inset,width,c in [(.100,.009,indigo),(.123,.006,guide)]:
  a=outline(inset-width/2,face-.001)
  b=outline(inset+width/2,face-.001)
  mesh(np.vstack([a,b]),sides(2,n,False),c)
 def rule(x,z,w,d,c=guide,level=.0013):
  v=np.array([[-1,0,-1],[1,0,-1],[1,0,1],[-1,0,1]])*(w/2,0,d/2)+(x,face-level,z)
  add(v,[(0,1,2),(2,3,0)],(0,-1,0),material(c))
 for sign in (-1,1):
  for j in range(-24,25):
   length=.086 if j%4==0 else .046 if j%2==0 else .027
   rule(j*.125,sign*(1.665-length/2),.010,length,red if j==0 else indigo)
  for j in range(-18,19):
   length=.087 if j%6==0 else .048 if j%3==0 else .027
   rule(sign*(3.065-length/2),j*.08,length,.010,red if j==0 else indigo)
  # In elevation the indexing pins echo the four anchor axes.
  for x in anchors:
   ball((x,face+.081,sign*1.767),(.033,.033,.009),edge,14)
   ball((x,face+.081,sign*1.775),(.015,.015,.006),gold,10)
  for x in (-.45,.45):
   box((x,face+.081,sign*1.767),(.72,.008,.003),indigo)
  ball((0,face+.081,sign*1.767),(.036,.036,.009),edge,16)
  ball((0,face+.081,sign*1.774),(.024,.024,.008),red,12)
  for z in stations:
   rule(sign*2.185,z,1.37,.007)
   rule(sign*1.348,z,.136,.009,indigo)
  for x in (1.50,2.87):
   rule(sign*x,0,.008,2.96,indigo,.0016)
 # Two open compass sweeps are struck from the central datum with the
 # half-span of the main chain. Leave the nave between them unruled.
 angles=np.linspace(.105,pi-.105,81)
 for sign in (-1,1):
  for radius,width,c in [(1.50,.009,indigo),(1.46,.006,guide)]:
   arc=np.array([[(r*cos(a),face-.002,sign*r*sin(a)) for r in
                  (radius-width/2,radius+width/2)] for a in angles])
   faces=[(i,i+1,i+2,i+3) for i in range(0,2*(len(angles)-1),2)]
   tri=np.array(faces)[:,[(0,1,2),(2,1,3)]].reshape(-1,3)
   add(arc.reshape(-1,3),tri if sign>0 else tri[:,::-1],(0,-1,0),material(c))
  for j in range(2,35):
   a=pi*j/36
   length=.074 if j%6==0 else .037
   tube([(r*cos(a),face-.002,sign*r*sin(a)) for r in (1.505,1.505+length)],
        .0048,red if j==18 else indigo,4)
 rule(0,0,.31,.008,indigo)
 rule(0,0,.008,.31,indigo,.0016)
 ring((0,face-.002,0),.072,.006,edge,'y',32)
 ball((0,face-.004,0),(.028,.008,.028),red,14)
 # Turned compression washers, recessed bores and eye pins. One fitting per
 # shared anchor, including the two places where adjacent spans meet.
 for x in anchors:
  for z in stations:
   ring((x,face-.002,z),.119,.0048,indigo,'y',24)
   tube([(x,face+h,z) for h in (.001,-.010,-.017,-.020)],
        [.098,.098,.083,.057],edge,20)
   ring((x,face-.016,z),.078,.008,gold,'y',20)
   tube([(x,face-.019,z),(x,face-.022,z)],.055,'514632',18)
   tube([(x,face-.021,z),(x,face-.035,z),(x,face-.046,z)],
        [.033,.031,.022],gold,12)
   if z==0:
    ball((x,face-.047,z),(.023,.012,.023),red,10)
   if z in (-1.44,0,1.44):
    ring((x,4.11,z),.064,.011,edge,'z',20)
 def bag(p,s):
  x,y,z=p
  tube([p,(x,y-s*.83,z)],.005,'243857',6)
  h=y-s*.84
  tube([(x,h+d*s,z) for d in [.04,0,-.22,-.37,-.65,-.72]],[s*i for i in [.19,.095,.22,.32,.32,.16]],'ad6b41',11)
  ring((x,h-.01*s,z),s*.124,s*.035,brass,'y',10)
  ball(p,.022,'cb411e',9)
 def sag(a,b,h,points,weight,r):
  a=np.array(a);b=np.array(b)
  def pt(u):
   return a*(1-u)+b*u-[0,h*(cosh(1.55)-cosh(3.1*(u-.5)))/(cosh(1.55)-1),0]
  path=[pt(i/points) for i in range(points+1)]
  tube(path,r,cord if r>.007 else '265473',7)
  if weight:
   # Companion threads diverge around each force line, meeting again at each anchor.
   ts=np.linspace(0,1,42 if points>10 else 27);center=np.array([pt(k) for k in ts]);pin=np.sin(ts*pi)
   side=.78 if points>10 else .52
   for side_id,(color,delta) in enumerate([('293465',-1.),('057a93',.74),('259b9d',1.),('375891',-.56)]):
    d=delta*side
    wave=np.sin(ts*pi*3.+a[2]*2.3)
    tail=center.copy()
    tail[:,1]+=d*pin*(.126+.033*wave)
    tail[:,2]+=d*pin*(.145+.07*np.cos(ts*2*pi))
    tube(tail,r*(.35 if side_id<2 else .216),color,5)
    if side_id<2:
     for u in range(2,len(ts)-2,3):
      a1=tail[u];b1=center[u+2];mid=(a1+b1)*.5+np.array([.007,.014*pin[u],.014*d*pin[u]])
      tube([a1,mid,b1],[.0016,.0026,.0013],color,4)
   if points>10:
    tube(center+[0,.004,-.014],.0028,brass,5)
  if weight:
   for p in path[1:-1]:bag(p,weight)
  return path
 rows=[]
 for j,z in enumerate(stations):
  row=[]
  low=3.27-.32*abs(j-3)
  for x,h,w in [(-2.87,1.26,1.37),(-1.50,low,3.),(1.50,1.26,1.37)]:
   a=(x,4.17,z);b=(x+w,4.17,z)
   q=sag(a,b,h,14 if w==3 else 8,.157 if w==3 else .095,.011)
   row+=q[:-1]
  row.append(q[-1]);rows.append(row)
 for j in range(6):
  for i in range(1,30):
   if i==8 or i==22:continue
   a=rows[j][i];b=rows[j+1][i]
   sag(a,b,.108,5,0,.0042)
   if i%4==1:
    tip=rows[j+1][i+1]
    for d in range(4):
     path=[(1-t)*a+tip*t-[0,(.025+d*.033)*sin(pi*t),.042*sin(t*2*pi)] for t in np.linspace(0,1,7)]
     tube(path,.0036 if d==0 else .0021,brass if not d else '296882',4)
def bench():
 rng=random.Random(871)
 colors=['fff1d1','d6cbb6','f6dfad','f6eee5','ece5d3','084b75','05708a','30968f','639e98','dfa141','e48525','ab4218','2c4276','092858']
 ids={k:([],[]) for k in colors}
 def tri(a,b,c,k):
  v,f=ids[k];p=(a+b+c)/3;j=len(v);v.extend([p+(x-p)*.935 for x in (a,b,c)]);f.append((j,j+1,j+2))
 def pos(x,y,z):
  a=1.08*sin(x*1.35);s=.79*cos(x*1.35)
  return np.array([x-z*s,y,a+z])
 shape=[(0,-.13),(.37,-.02),(.46,.09),(.53,.05),(.52,-.24),(.53,-.42),(.68,-.52),(.93,-.61),(1.21,-.68),(1.32,-.62),(1.36,-.54),(1.33,-.46),(1.19,-.44),(.95,-.32),(.80,-.23),(.75,-.05),(.67,.24),(.54,.31),(.37,.28),(0,.18)]
 for j,((y,z),(y2,z2)) in enumerate(zip(shape,shape[1:])):
  N=225;M=max(2,int(hypot(y-y2,z-z2)/.043))
  def row(i):
   x=10*(i/N-.5)
   q=[]
   for k in range(M+1):
    a=(k+rng.uniform(-.31,.31)*(0<k<M))/M
    p=pos(x+.024*rng.uniform(-.7,.7)*(0<k<M),y+a*(y2-y),z+a*(z2-z))
    q.append(p)
   return q
  l=row(0)
  for i in range(1,N+1):
   r=row(i)
   for k in range(M):
    a,b,c,d=l[k],r[k],r[k+1],l[k+1]
    t=(i/N-.5)*10
    if 8<=j<=11:pool=colors[:5]+colors[6:9]
    elif 12<=j<=16:
     pat=sin(5*t+8*a[1])+.73*cos(12*a[1]-t*3.1)
     pool=colors[:5] if pat>.40 else (colors[5:9]+colors[12:] if pat<-.31 else colors[9:12]+colors[:1])
    else:pool=colors[:5] if j in [0,1,2,3,4,5,6,17,18] else colors
    tri(a,b,d,rng.choice(pool));tri(d,b,c,rng.choice(pool))
   l=r
 for key,(v,f) in ids.items():
  if v:mesh(v,f,key)
 for y,z,c in [(.67,.246,'fcf1cb'),(1.19,-.432,'244e75'),(1.36,-.54,'fdf3dd'),(.38,.288,'fff6dd')]:
  tube([pos(x,y,z) for x in np.linspace(-5,5,240)],.021,c,9)
 box((0,-.08,0),(18,.14,7),'b4996d')
 for x in np.arange(-5,6,1.05):
  cylinder(-1.8,.28,3.4,'eee0c7',x,2.49,24)
  cylinder(-.24,.4,.19,'f9e7bd',x,2.49,24)
