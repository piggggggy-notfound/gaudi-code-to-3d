"""Study after the Colònia Güell hanging model displayed at the Sagrada Família.

The 1983 reconstruction (Graefe/Otto/Tomlow/Walz and team) is a replica of
Gaudí's lost study. This is an interpretation of the branching supports,
loaded polygons and peripheral towers, not a measured model of the replica.
The exhibit alone is exported; the case, room and mirror belong to the film.
"""
from math import pi, cos, sin, dist
from random import Random
from collections import defaultdict
import numpy as np
import geom as g

BOARD = 4.10
MIRROR = (3.12, 2.15)     # half extents at y = 0, reflective plane in Metal
GILT = '*d7a75c'
BRASS = '*996a39'
LINE = '!594439'
LACE = '!97816a'
LOAD = '!4b3932'
LOW = np.array([0., -1., 0.])


def camera(u):
    # Track a single drop, retreat and rise. Keep the full exhibit on
    # screen for the last two seconds while the pendants enter the mirror.
    def step(x):
        t = min(1., max(0., x))
        return t*t*(3.-2.*t)
    travel = .84*step((u+.034)/.75)+.16*u
    lift = step((u-.10)/.90)
    x = -1.33 + 2.43*(.52*u+.48*step(u))
    eye = (x, 1.68+1.70*lift, 4.32+4.38*travel)
    aim = (-.02-.35*travel, 1.70+.30*travel-.07*lift, 0.)
    return eye, aim, .583+.097*travel, dist(eye,aim)-.45, .029-.015*travel


def sun(u):
    return (-.82+.29*u, .33+.08*u, .88)


def _spin(p, levels, radii, m, color, seed=None):
    """Draw many turned parts or gathered fabric sacks in a single batch.

    Profile is ordered downwards. Open pleats are deepest at the cut edge,
    softening as shot presses out against the bottom of the bag.
    """
    p = np.asarray(p, float)
    if not len(p):
        return
    n = len(p)
    h = np.broadcast_to(np.atleast_2d(levels), (n,len(levels[0])))
    a = np.broadcast_to(np.atleast_2d(radii), h.shape)
    phase = np.arange(m)[None,None,:]*(2*pi/m)
    y = np.broadcast_to(-h[:,:,None], (*h.shape,m))
    r = a[:,:,None]
    if seed is not None:
        v = (h/h[:, -1:])[:,:,None]
        phi = np.asarray(seed)[:,None,None]
        phase = phase + phi + .11*v
        wrinkle = (.066+.122*np.exp(-8*v))*np.sin(5*phase+phi+v)
        r = r*(1+wrinkle+.047*np.cos(3*phase+.62*phi+2*v))
        x = r*np.cos(phase)+.075*h[:,:,None]*np.cos(phi)
        z = .83*r*np.sin(phase)+.065*h[:,:,None]*np.sin(phi)
        y = y+.11*r*np.cos(3*phase+phi)*(1-v)
    else:
        x = r*np.cos(phase)
        z = r*np.sin(phase)
    v = np.stack([x,y,z], axis=-1) + p[:,None,None,:]
    dr = np.roll(v,-1,axis=2)-np.roll(v,1,axis=2)
    dh = np.gradient(v,axis=1)
    normals = g.unit(np.cross(dr,dh))
    faces = g.sides(h.shape[1],m)[None,:,:]+np.arange(n)[:,None,None]*(h.shape[1]*m)
    g.add(v.reshape(-1,3),faces.reshape(-1,3),normals.reshape(-1,3),g.material(color))


class Loads:
    """Each occupied knot is a node common to two or more taut segments."""
    def __init__(self):
        self.rng = Random(1983)
        self.segments = defaultdict(list)
        self.loads = []
        self.anchors = []
        self.joints = []

    def tie(self, a, b, r=.0042, shade=LINE):
        self.segments[shade].append((*a,*b,r))

    def peg(self, x, z):
        p = np.array([x,BOARD-.036,z])
        self.anchors.append(p)
        return p

    def bag(self,p,size=1.,tail=.090):
        # At a concentrated load the direction changes abruptly. The
        # extension below the knot is plumb, independently of cable slope.
        self.loads.append((p, size*self.rng.uniform(.089,.127),
                           tail*self.rng.uniform(.67,1.46)))

    def span(self, a, b, sag, count=3, size=1., r=.0041, shade=LINE):
        # Equal horizontal loads give an exactly quadratic funicular polygon
        # for point weights. Taut straight links run between the loaded knots.
        prev = a
        pts = []
        for i in range(1,count+1):
            t = i/(count+1)
            p = (1-t)*a + t*b + LOW*(4*sag*t*(1.-t))
            self.tie(prev,p,r,shade)
            self.bag(p,size,.072+.038*self.rng.random())
            prev = p
            pts.append(p)
        self.tie(prev,b,r,shade)
        return pts[count//2]

    def emit(self):
        # Give each sack its own bit of air. Alter the length of the dropper
        # before shortening a load in tight groups around the crown.
        loc = defaultdict(list)
        cloth = defaultdict(list)
        throats = []
        palette = ('bf8757','dbab77','edc492','dba86a','c79869','ecb978','cb905a')
        for p,h,d in sorted(self.loads, key=lambda el:el[0][1]):
            x,y,z = p
            i,j = int(x//.155),int(z//.155)
            close = [q for a in range(i-1,i+2) for b in range(j-1,j+2)
                     for q in loc.get((a,b),())]
            for scale in (1., .85, .69):
                length = h*scale
                for offset in (0.,-.026,.040,.088,.128,.177):
                    seat = y-d-offset-.55*length
                    if seat-.47*length<.076:
                        continue
                    if all(abs(seat-q[1])>.52*(length+q[3]) or
                           (x-q[0])**2+(z-q[2])**2>(.321*(length+q[3]))**2
                           for q in close):
                        break
                else:
                    continue
                break
            else:
                continue
            loc[i,j].append((x,seat,z,length))
            origin=p+LOW*(d+offset)
            throat=origin+LOW*(.141*length)
            self.tie(p,throat,.00235 if length<.13 else .0032,LACE)
            self.joints.append(p)
            throats.append([*throat,length])
            cloth[self.rng.choice(palette)].append([*origin,length,self.rng.random()*2*pi])

        for shade,parts in cloth.items():
            v=np.asarray(parts)
            size=v[:,3:4]
            _spin(v[:,:3],size*[0,.082,.141,.207,.48,.78,.90,.982,1.],
                  size*[.187,.158,.088,.128,.243,.298,.259,.154,.039],9,shade,v[:,4])
        t=np.asarray(throats)
        s=t[:,3:4]
        _spin(t[:,:3],s*[-.029,-.016,.011,.026],s*[.115,.137,.137,.115],7,'9d4726')
        k=np.asarray(self.joints)
        _spin(k,[[-.009,-.005,.007,.009]],[[.004,.010,.010,.005]],6,BRASS)
        k=np.asarray(self.anchors)
        _spin(k,[[-.037,-.026,-.021,-.017,0]],[[.049,.048,.034,.013,.012]],10,BRASS)
        _spin(k,[[-.023,-.020,-.017]],[[.045,.047,.043]],10,GILT)
        # Indexable, smooth cylinders. Caps overlap metal knots.
        for shade,items in self.segments.items():
            v=np.asarray(items)
            a,b = v[:,:3], v[:,3:6]
            axis = g.unit(b-a)
            e = np.eye(3)[np.abs(axis).argmin(axis=1)]
            n = g.unit(np.cross(e,axis))
            t = np.cross(axis,n)
            m=5 if shade==LACE else 6
            phi=np.arange(m)*2*pi/m
            radial=n[:,None,:]*np.cos(phi)[None,:,None]+t[:,None,:]*np.sin(phi)[None,:,None]
            points=np.stack([a,b],axis=1)[:,:,None,:]+v[:,6,None,None,None]*radial[:,None]
            faces=g.sides(2,m,False)[None,:,:]+np.arange(len(v))[:,None,None]*(2*m)
            norm=np.repeat(radial[:,None],2,axis=1)
            g.add(points.reshape(-1,3),faces.reshape(-1,3),
                  norm.reshape(-1,3),g.material(shade))
        return len(throats)


def _walk(net, row, sag, count=3, size=1., r=.0041, shade=LINE):
    return [net.span(row[i],row[(i+1)%len(row)],sag,count,size,r,shade)
            for i in range(len(row))]


def _canopy(net):
    # A mostly oval church, tapering towards the sanctuary on the east.
    # The offset porch is a separately founded fan at the opposite end.
    n=20
    def footprint(k,scale=1.):
        a=k*2*pi/n
        scallop=1+.042*cos(6*a)+.031*sin(3*a)
        x=.11+2.09*scale*cos(a)*scallop
        z=1.44*scale*sin(a)*scallop*(1.-.18*cos(a))
        return np.array([x,0.,z])

    edge=[]; crypt=[]; spring=[]; upper=[]
    for i in range(n):
        a=i*2*pi/n
        foot=footprint(i)
        anchor=net.peg(foot[0],foot[2])
        p=footprint(i,.965)+[0.,3.73+.044*cos(3*a+.4),0.]
        q=footprint(i,.912)+[0.,3.24+.117*cos(4*a+.86)-.081*cos(3*a),0.]
        v=footprint(i,.79)+[0.,2.49+.14*cos(4*a-.3)+.06*cos(7*a),0.]
        net.tie(anchor,p,.0093,LOAD)
        net.tie(p,q,.0078,LOAD)
        net.tie(q,v,.0067,LOAD)
        net.bag(q,1.25,.131)
        net.bag(v,1.23,.12)
        edge.append(anchor)
        crypt.append(p)
        spring.append(q)
        upper.append(v)
    # Polygonal vaults of the crypt, gallery and clerestory.
    _walk(net,crypt,.185,3,.88)
    arches=_walk(net,spring,.385,5,.95,.0053)
    heads=_walk(net,upper,.178,3,.85,.0043)
    for i in range(n):
        j=(i+1)%n
        net.tie(arches[i],upper[i],.0038)
        net.tie(arches[i],upper[j],.0038)
        net.tie(spring[i],upper[j],.0027,LACE)
        if i%2==0:
            net.tie(spring[j],upper[i],.0027,LACE)
        # Inward flying ribs under each bay.
        x=footprint(i+.37,.605)
        p=net.peg(x[0],x[2])
        seat=footprint(i+.38,.623)+[0.,3.34+.067*sin(2*i),0.]
        net.tie(p,seat,.0069,LOAD)
        net.span(spring[i],seat,.23,3,.94)
        net.span(seat,upper[i],.22,3,.94)
        net.tie(seat,arches[i],.0039)

    # Four principal columns fork above the lower church. Two cords from
    # every branch support the eight corners of the central lantern.
    primary=[]; lantern=[]
    for i in range(4):
        a=(i+.5)*pi/2
        x=.19+.83*cos(a)
        z=.67*sin(a)
        foot=net.peg(x,z)
        p=np.array([x-.067*cos(a),3.53,z-.049*sin(a)])
        q=p+LOW*.789
        net.tie(foot,p,.0142,LOAD)
        net.tie(p,q,.0116,LOAD)
        net.bag(q,1.38,.15)
        primary.append(q)
        for d in (-1,1):
            yaw=a+d*pi/8
            m=np.array([.187+.62*cos(yaw),2.18+.068*cos(yaw*2),.553*sin(yaw)])
            lantern.append(m)
            net.tie(q,m,.0088,LOAD)
            net.bag(m,1.29,.126)
            k=round(yaw*n/(2*pi))
            net.span(q,upper[k],.365,5,1.06,.0053)
            net.span(m,upper[k],.32,5,.96,.0043)
            net.tie(m,heads[(k-1)%n],.0036)
            net.tie(m,heads[k],.0036)
    _walk(net,primary,.43,5,1.03,.0057)

    def taper(row,end,lengths,scales,main):
        # Each level is carried by the preceding radial web. Horizontal
        # wall ties and short point-loaded arches between contiguous ribs.
        old=row
        m=len(row)
        for l,(t,w) in enumerate(zip(lengths,scales)):
            nxt=[]
            for i,a in enumerate(row):
                v=end+(a-end)*w
                v[1]=(1.-t)*a[1]+t*end[1]
                nxt.append(v)
                net.tie(old[i],v,.0064 if main else .0048,LOAD)
                net.tie(old[(i+1)%m],v,.0031,LACE)
                if main and l<3:
                    net.tie(old[(i-1)%m],v,.0031,LINE)
                net.bag(v, (1.16 if main else 1.)*(1.-.27*t), .089)
            if l<len(lengths)-1:
                _walk(net,nxt,.089*w+.041,3 if main and l==0 else 1,.79,.0035)
            else:
                for i in range(m):
                    net.tie(nxt[i],nxt[(i+1)%m],.0036)
            old=nxt
        for v in old:
            net.tie(v,end,.0049,LINE)
        net.bag(end,1.80 if main else 1.37,.155 if main else .106)

    _walk(net,lantern,.23,3,.94)
    taper(lantern,np.array([.21,.476,.023]),
          (.214,.433,.619,.795,.915),(.974,.857,.693,.474,.271),True)
    # Distinct peripheral belfries. The church is asymmetric along its
    # long axis, with its raised choir and offset portico at the west end.
    turrets=[]
    for i,alt in [(0,1.34),(3,1.12),(7,1.29),(10,1.76),(13,1.45),(17,1.06)]:
        root=footprint(i,.768)
        end=root+[0.,alt,0.]
        ring=[]
        for k in range(6):
            a=k*pi/3+i*2*pi/n
            direction=np.array([cos(a),0.,sin(a)])
            p=root+(.278+.014*sin(i))*direction+[0.,2.26+.075*cos(2*a)+.067*sin(i),0.]
            ring.append(p)
            adj=(i+(1 if k in (1,2) else -1 if k in (4,5) else 0))%n
            net.tie(upper[adj],p,.0052,LOAD)
            net.tie(spring[adj],p,.0043,LINE)
            net.bag(p,.96,.14)
        _walk(net,ring,.091,1,.76,.0037)
        taper(ring,end,(.303,.616,.846),(.928,.702,.391),False)
        turrets.append(ring)
    for i,row in enumerate(turrets):
        q=turrets[(i+1)%len(turrets)]
        net.span(row[1],q[5],.228,5,.96)
        net.span(row[2],q[4],.304,5,.83,.0038,LACE)

    # Corner porch approaches the viewer diagonally, independent of the
    # main oval's bays. The final light arch returns into the first nave.
    previous=None
    for k,(x,z) in enumerate([(-1.03,1.69),(-1.51,1.68),(-1.99,1.55),
                              (-2.36,1.29),(-2.56,.894),(-2.617,.452),
                              (-2.568,.021),(-2.448,-.363),(-2.226,-.685)]):
        top=net.peg(x,z)
        q=np.array([x+.072,3.63+.067*cos(k*.593),z-.035])
        net.tie(top,q,.0065,LOAD)
        net.span(q,crypt[7+(k+1)//2],.265+.028*sin(k),3,.934)
        if previous is not None:
            mid=net.span(previous,q,.332,5,.874,.0046)
            net.tie(mid,spring[7+k//2],.0042)
        previous=q

    # The original board carries the plan. Scribe the linework at the
    # anchor locations, so the inverted architectural diagram is visible.
    for path in (edge, [footprint(k,.605) for k in range(n)], primary):
        points=[np.array([p[0],BOARD-.0029,p[2]]) for p in path]
        for k,p in enumerate(points):
            net.tie(points[k-1],p,.0034,LINE)
    for k in range(n):
        a=footprint(k,.42)
        b=footprint(k,1.064)
        a[1]=b[1]=BOARD-.0029
        net.tie(a,b,.0027,LACE)


def model():
    g.box((0,BOARD+.043,0),(5.73,.086,3.798),'^bc8d5c')
    g.box((0,BOARD+.089,0),(5.762,.014,3.825),BRASS)
    g.box((0,BOARD+.107,0),(5.767,.026,3.834),'^5a3926')
    for sign in (-1,1):
        g.box((0,BOARD+.005,1.884*sign),(5.73,.019,.032),GILT)
        g.box((2.838*sign,BOARD+.005,0),(.036,.019,3.74),GILT)
        for k in range(13):
            g.ball(((k-6)*.433,BOARD+.046,1.904*sign),(.016,.016,.008),GILT,8)
    net=Loads()
    _canopy(net)
    return net.emit()


def room():
    """An isolated case against a seamless light-absorbing wall."""
    iron='*46372d'
    wood='^533624'
    for sign in (-1,1):
        g.box((0,-.071,sign*2.21),(6.52,.144,.12),wood)
        g.box((sign*3.19,-.071,0),(.14,.144,4.3),wood)
        g.box((0,.001,sign*2.158),(6.26,.011,.016),GILT)
        g.box((sign*3.129,.001,0),(.018,.011,4.308),GILT)
        g.box((0,4.424,sign*2.229),(6.50,.154,.155),iron)
        g.box((sign*3.172,4.424,0),(.166,.154,4.32),iron)
        for end in (-1,1):
            x,z=sign*3.177,end*2.217
            g.box((x,2.18,z),(.072,4.38,.074),iron)
            g.box((x+.021,2.18,z+.039),(.012,4.38,.009),BRASS)
            for y in (.056,4.295):
                g.box((x,y,z),(.112,.112,.108),BRASS)
                g.ball((x,y,z+.058),(.022,.022,.008),GILT,10)
            g.tube([(sign*2.73,4.206,end*1.81),(x,4.43,z)],.024,BRASS,8)
    g.box((0,-.37,0),(6.5,.45,4.49),wood)
    g.box((0,-.144,0),(6.544,.027,4.552),BRASS)
    # A dark, uninterrupted cyclorama. The reflected camera sees the same
    # room as the direct camera. No doors or arch profiles in either ray.
    g.box((0,-.784,0),(34.,.32,26.),'251f1b')
    g.box((0,2.67,-5.62),(40.,16.,.28),'211e1c')
