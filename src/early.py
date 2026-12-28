"""Three studies of the early work, with the camera facing down -Z.

The geometries are scale studies, not surveys. Material keys are shared with geom.
"""
from geom import *
import random as _random


def _strip(a, b, lo, hi, c, side=False):
    """Solid bounded by two non-intersecting polylines. Useful for arch reveals."""
    p, f = [], []
    for (x,y),(u,v) in zip(a,b):
        p += [(x,y,lo),(u,v,lo),(u,v,hi),(x,y,hi)]
    for j in range(0,len(p)-4,4):
        for i in range(4):
            h, k = j+i, j+(i+1)%4
            f += [(h,k,k+4),(h,k+4,h+4)]
    j = len(p)-4
    f += [(0,2,1),(0,3,2),(j,j+1,j+2),(j,j+2,j+3)]
    if side:
        p = [(z,y,-x) for x,y,z in p]
    mesh(p,f,c)


def _turn(x,z,profile,c,n=32,angle=0):
    """Turn a stepped metal profile, including top and bottom."""
    p, f = [], []
    for y,r in profile:
        for j in range(n):
            a = angle+2*pi*j/n
            p.append((x+r*cos(a),y,z+r*sin(a)))
    k = len(p)-n
    for j in range(0,k,n):
        for i in range(n):
            h, u = j+i, j+(i+1)%n
            f += [(h,h+n,u+n),(h,u+n,u)]
    for i in range(1,n-1):
        f += [(0,i,i+1),(k,k+i+1,k+i)]
    mesh(p,f,c)


def lamp():
    """Plaça Reial, Barcelona. A six-arm gas standard on a limestone foot.

    The three pairs of arms meet the shaft at alternating heights. The light
    positions are shared with the night shader. The axis of the shield is +Z.
    """
    black, gun, silver = '*27282A','*444448','*817B70'
    gilt, bronze, pale = '*CF9952','*87593D','*AE8660'
    red, scarlet, shade = '922F28','AB3B31','67241F'
    indigo, blue = '*2D4359','*425670'
    def radial(a,r,y,x=0):
        return (sin(a)*r+cos(a)*x,y,cos(a)*r-sin(a)*x)
    def loft(sections,c,soft=False,caps=True):
        n=len(sections[0])
        mesh([p for row in sections for p in row],sides(len(sections),n,caps),c,soft)
    def plate(mapper,contour,top,bottom,c):
        loft([[mapper(x,y,d) for x,y in contour] for d in (bottom,top)],c)
    def disk(mapper,x,y,r,d,t,c,n=28):
        plate(mapper,[(x+r*cos(2*pi*j/n),y+r*sin(2*pi*j/n)) for j in range(n)],d+t,d,c)
    def blade(at,start,end,w,bulge,c,n=8,lean=0):
        # Ridged cast leaf. The stem and the tip taper to a small rolled edge.
        x,y,d=start
        dx,dy,dz=(end[0]-x,end[1]-y,end[2]-d)
        k=max(.0001,hypot(dx,dy))
        rows=[]
        for j in range(n+1):
            t=j/n
            s=sin(pi*t)
            h=w*(.038+.962*s**.80)
            rows.append([at(x+dx*t-dy/k*(off*h+s*lean),
                            y+dy*t+dx/k*(off*h+s*lean),
                            d+dz*t+relief*bulge*(.025+.975*s)) for off,relief in
                         [(-1,0),(0,-.29),(1,0),(.71,.45),(0,1),(-.71,.45)]])
        loft(rows,c)
    def roundel(a,y,r,offset,c):
        def loc(x,h,d): return radial(a,d+offset,y+h,x)
        disk(loc,0,0,r,-.014,.016,shade)
        tube([loc(r*cos(pi*i/16),r*sin(pi*i/16),.003) for i in range(33)],r*.079,c,7)
        for k in range(6):
            t=pi*k/3+.52
            blade(loc,(0,0,.006),(.88*r*cos(t),.88*r*sin(t),.006),.163*r,.154*r,c,5)
        disk(loc,0,0,r*.166,.005,r*.175,gilt,8)

    # Tapered triangular limestone base. Small flats are left on its three
    # corners, rather than running the stone out to fragile knife edges.
    def course(y,r):
        return [radial(j*2*pi/3+t,r,y) for j in range(3) for t in (-.714,.714)]
    def footing(levels,c):
        loft([course(y,r) for y,r in levels],c)
    footing([(0,.363),(.017,.374),(.059,.374),(.067,.365)],'918270')
    footing([(.066,.365),(.77,.273),(.902,.258),(.935,.247)],'B6A997')
    footing([(.934,.247),(.948,.249),(.961,.235)],'9D8D77')
    # Three cast anchoring plaques, each with a V brace and a pressed rosette.
    _turn(0,0,[(.899,.177),(.932,.216),(.967,.216),(.984,.20),
               (1.005,.162),(1.038,.155)],shade,48)
    for j in range(3):
        a=j*2*pi/3
        def front(x,y,d): return radial(a,.205-(y-.79)*.097+d,y,x)
        disk(front,0,.787,.160,-.009,.023,red,40)
        disk(front,0,.787,.14,.012,.008,bronze,36)
        tube([front(.149*cos(i*pi/24),.787+.149*sin(i*pi/24),.02) for i in range(49)],
             .011,scarlet,8)
        for i in range(10):
            t=i*pi/5
            blade(front,(.018*cos(t),.787+.018*sin(t),.021),
                  (.131*cos(t),.787+.131*sin(t),.021),.02,.011,pale,7,.006)
        disk(front,0,.787,.032,.022,.022,gilt,10)
        for s in (-1,1):
            tube([front(s*x,y,d) for x,y,d in [(.007,.614,.034),(.113,.877,.034),
                  (.132,.902,.042),(.164,.919,.049),(.185,.901,.051),(.182,.879,.044),
                  (.161,.869,.039)]],[.024,.021,.027,.023,.017,.014,.011],scarlet,10)
            tube([front(.014*s,.649,.056),front(.112*s,.875,.056)],.0042,gilt,7)
            tube([front(s*.111,.873,.023),front(s*.118,.928,.008),front(s*.103,.972,-.033)],
                 [.024,.035,.042],red,10)
            disk(front,s*.115,.874,.023,.046,.014,bronze,10)
        ball(front(0,.611,.034),(.042,.033,.031),red,14)
        disk(front,0,.611,.017,.057,.014,gilt,8)
    # The city plaque and the tall ebonised shaft.
    box((0,.398,.251),(.17,.206,.014),bronze)
    box((0,.398,.259),(.152,.188,.008),gun)
    _turn(0,0,[(1.004,.154),(1.024,.172),(1.036,.215),(1.048,.215),
               (1.06,.193),(1.088,.144),(1.112,.092),(1.122,.10),(1.14,.097),
               (1.154,.085),(2.27,.066),(2.352,.067),(2.378,.082),(2.405,.113),
               (2.418,.135),(2.432,.132),(2.66,.116),(2.683,.121),(2.701,.112),
               (2.717,.074),(2.776,.068),(2.796,.055),(3.13,.046),(3.186,.041),
               (3.569,.039),(3.604,.074),(3.629,.079),(3.676,.066)],gun,64)
    for y,r,k,c in [(1.051,.206,.004,black),(1.129,.099,.004,silver),(1.161,.085,.002,gilt),
                    (2.384,.094,.004,gilt),(2.669,.12,.006,black),(2.702,.113,.006,silver),
                    (2.777,.066,.004,black),(2.906,.053,.0025,pale),(3.047,.05,.003,gilt),
                    (3.062,.049,.0025,silver),(3.196,.043,.003,gilt)]:
        ring((0,y,0),r,k,c,n=48)
    for i in range(6):
        a=i*pi/3
        def vine(x,y,d): return radial(a+x/.084,d,y)
        tube([vine(.044*cos(t*pi/12),1.201+.016*sin(pi*t/12),.0845) for t in range(13)],
             .0018,pale,5)
        for s in [-1,1]:
            blade(vine,(.011*s,1.215,.084),(.042*s,1.244,.084),.006,.002,gilt,5)
            blade(vine,(.036*s,2.197,.067),(.012*s,2.285,.067),.01,.003,pale,6)
        roundel(a,2.749,.053,.084,red)
        if not i%2:
            roundel(a,2.212,.07,.078,red)
    # Curved lozenge of Barcelona. The red stripes and crosses are clipped to
    # the four quadrants, painted onto a cylindrical enamel plate.
    def enamel(x0,x1,y0,y1,r,c):
        def pt(x,y): return radial(x/.079,r,y+1.654)
        slices=[x0+(x1-x0)*k/24 for k in range(25)]
        for a,b in zip(slices,slices[1:]):
            h0,h1=.119-abs(a)*1.19,.119-abs(b)*1.19
            if min(h0,h1)<max(y0,-y1): continue
            mesh([pt(a,max(-h0,y0)),pt(b,max(-h1,y0)),pt(b,min(h1,y1)),pt(a,min(h0,y1))],
                 [(0,1,2),(2,3,0)],c)
    enamel(-.1,.1,-.119,.119,.0799,'E5CA8B')
    for s in (-1,1):
        def field(a,b,u,v):
            enamel(*sorted((s*a,s*b)),*sorted((s*u,s*v)),.0814,'B1392F')
        field(0,.10,-.042,-.026)
        field(.022,.037,-.117,0)
        for j in range(4):
            field(.004+.021*j,.015+.021*j,.0,.119)
    for i in range(4):
        x,y=[(0,.119),(.1,0),(0,-.119),(-.1,0),(0,.119)][i:i+2]
        tube([radial((x[0]*(1-t)+y[0]*t)/.079,.082,1.654+x[1]*(1-t)+y[1]*t)
              for t in np.linspace(0,1,15)],.0025,gilt,6)

    for j in range(6):
        a = pi*j/3
        cy = 3.02+(.06 if j%2==0 else -.06)
        def P(d,u,t=0): return radial(a,d,cy+u,t)
        lx,_,lz=P(.77,0)
        # Each branch is a split straight casting. An axial slot and a
        # central web are visible from the side, right through the metal.
        def collar(x,y,d): return P(d,y,x)
        disk(collar,0,-.476,.082,.094,.042,red,26)
        disk(collar,0,-.476,.066,.135,.009,scarlet,24)
        for k in range(4):
            w=pi*.25+pi*.5*k
            disk(collar,.054*cos(w),-.476+.054*sin(w),.009,.14,.01,gilt,8)
        def rail(u,t,lo,hi):
            return P(u,-.476+.155*(u-.14)+lo,t+hi)
        # Cast sections flare at the boss and have a narrow chamfer at each edge.
        for side in (-1,1):
            sections=[]
            for d,w,h in [(.12,.036,.023),(.186,.029,.018),(.245,.024,.013),
                          (.416,.022,.012),(.65,.019,.012),(.738,.025,.017),(.77,.029,.024)]:
                k=.004
                sections.append([rail(d,0,side*.025+dy,dx) for dx,dy in
                  [(-w+k,-h),(w-k,-h),(w,-h+k),(w,h-k),(w-k,h),(-w+k,h),(-w,h-k),(-w,-h+k)]])
            loft(sections,red)
            for t in (-1,1):
                tube([rail(d,t*w,side*.032,0) for d,w in
                      [(.14,.034),(.186,.028),(.245,.024),(.416,.022),(.65,.019),(.735,.025)]],
                     .0027,scarlet,6)
        for t in (-1,1):
            def web(d,u,depth): return rail(d,depth*t,u,0)
            plate(web,[(.129,-.043),(.185,-.04),(.229,0),(.185,.039),(.129,.045)],
                  .031,.0,red)
            plate(web,[(.389,0),(.426,-.045),(.472,-.045),(.502,0),(.472,.046),(.426,.046)],
                  .026,.0,scarlet)
            plate(web,[(.69,0),(.734,-.041),(.77,-.04),(.77,.04),(.734,.04)],.028,.0,red)
            for sign in (-1,1):
                tube([web(.414,.035*sign,.028),web(.452,0,.028),web(.48,.035*sign,.028)],
                     [.006,.009,.006],shade,6)
            ball(web(.451,0,.029),.008,gilt,8)
        # Shell-shaped iron heel with a graduated fan of gilded ridges.
        def elbow(x,u,d):return P(.77+x,u,d)
        plate(elbow,[(-.079,-.328),(-.041,-.395),(.012,-.407),(.064,-.38),
                     (.102,-.302),(.105,-.274),(.074,-.25),(-.052,-.255)],.032,-.032,red)
        for side in (-1,1):
            def shell(x,h,d):return elbow(x,h,side*d)
            for k in range(5):
                w=-1.02+.283*k
                x,y=.111*cos(w)-.015,.111*sin(w)-.292
                tube([shell(-.023,-.316,.034),shell(.30*x-.015,.3*y-.212,.044),
                      shell(x,y,.037)],[.014,.016,.008],scarlet,8)
                tube([shell(-.012,-.311,.048),shell(.30*x-.015,.3*y-.212,.058),
                      shell(x,y,.045)],.0025,gilt,6)
            disk(shell,-.025,-.32,.035,.023,.035,red,18)
            disk(shell,-.025,-.32,.015,.058,.004,black,12)
        def lat(prof,c,n=40):
            _turn(lx,lz,[(cy+h,r) for h,r in prof],c,n,a)
        lat([(-.276,.046),(-.261,.073),(-.248,.076),(-.237,.062),(-.225,.045),
             (-.188,.04),(-.18,.064),(-.171,.101),(-.16,.104)],black)
        lat([(-.171,.104),(-.165,.108),(-.16,.103)],gun)
        # The gas chimney is inside the unbroken tapered outer glass.
        lat([(-.18,.03),(-.131,.025),(-.127,.034),(-.112,.021)],bronze,20)
        lat([(-.113,.018),(-.051,.021),(.015,.012)],'F2D6A8',20)
        lat([(-.163,.093),(.163,.143)],'+FFE5B4',64)
        # Blue vitreous band, cast rain lip and shallow grey metal dome.
        lat([(.158,.142),(.161,.151),(.17,.153),(.177,.149),(.215,.149),(.222,.154),
             (.231,.155),(.236,.145)],black,48)
        lat([(.174,.151),(.218,.151)],blue,48)
        lat([(.235+.094*sin(i*pi/20),.145*cos(i*pi/20)) for i in range(10)],silver,48)
        lat([(.308,.066),(.326,.073),(.333,.074),(.340,.065)],gun,32)
        # The toothed flue crown and three small iron finials on each lamp.
        for k in range(16):
            w=k*pi/8
            def fin(t,y,r):return (lx+cos(w)*r-sin(w)*t,cy+y,lz+sin(w)*r+cos(w)*t)
            plate(fin,[(-.013,.331),(.013,.331),(.001,.363)],.074,.066,black)
        for k in range(3):
            w=a+pi/3+k*2*pi/3
            def cage(x,h,d):
                return (lx+d*sin(w)+x*cos(w),cy+h,lz+d*cos(w)-x*sin(w))
            tube([cage(0,h,d) for h,d in [(-.222,.042),(-.217,.076),(-.198,.099),
                  (-.162,.103),(.147,.151),(.231,.164),(.301,.17)]],
                 [.009,.009,.009,.007,.0055,.007,.006],black,9)
            for h,d in [(-.158,.106),(-.129,.109),(.147,.151),(.184,.158),(.227,.164),(.262,.167)]:
                tube([cage(0,h-.005,d),cage(0,h+.005,d+.001)],.011,gun,8)
            for s in (-1,1):
                blade(cage,(0,-.178,.107),(.032*s,-.148,.101),.009,.004,gun,5)
                blade(cage,(0,.267,.167),(.044*s,.321,.174),.017,.006,gun,6,-s*.009)
            blade(cage,(0,.259,.168),(0,.35,.195),.014,.007,black,7)
            blade(cage,(0,.27,.14),(0,.314,.08),.024,.012,gun,6)
            tube([cage(0,.293,.164),cage(0,.30,.126),cage(0,.315,.078)],.009,gun,7)

    # Blue-black serpents, with hammered scales and a raised line along the back.
    for j in range(10):
        a=j*pi/5
        tube([radial(a,.045,3.175),radial(a,.045,3.242),radial(a,.039,3.322)],
             [.003,.009,.002],pale,7)
    for s in (-1,1):
        path,radii,crest=[],[],[]
        for i in range(111):
            t=i/110
            w=2.48*pi*(t-1)
            r=.051+.021*t+.037*t**6
            h=3.22+.335*t
            d=.003+.019*sin(t*pi*.76)**.62
            path.append((s*r*cos(w),h,s*r*sin(w)))
            crest.append((s*(r+d)*cos(w),h,s*(r+d)*sin(w)))
            radii.append(d)
        path.extend([(s*.108,3.573,s*.025),(s*.093,3.587,s*.051),(s*.08,3.579,s*.069)])
        tube(path,radii+[.022,.022,.022],indigo,14)
        tube(crest,.0024,blue,6)
        for i in range(10,109,4):
            w=2.48*pi*(i/110-1)
            x,y,z=crest[i]
            tube([(x-.009*sin(w),y-.007,z+.009*cos(w)),(x,y+.004,z),
                  (x+.009*sin(w),y-.007,z-.009*cos(w))],.0018,blue,5)
        def head(u,h,d):return (s*u,h,s*d)
        ball(head(.081,3.58,.069),(.047,.031,.036),indigo,16)
        blade(head,(.073,3.563,.06),(.161,3.639,.06),.023,.019,blue,9,.01)
        blade(head,(.079,3.573,.08),(.117,3.524,.075),.017,.012,indigo,7)
        ball(head(.07,3.59,.099),.008,gilt,10)
        ball(head(.07,3.59,.105),.004,black,8)
        tube([head(.077,3.566,.101),head(.051,3.57,.095),head(.037,3.576,.084)],.002,black,6)

    # Mercury's crested helmet, pressed rim, central raised comb, swept wings.
    _turn(0,0,[(3.649,.086),(3.661,.128),(3.674,.133),(3.693,.116),(3.705,.122),
               (3.724,.131),(3.762,.131),(3.797,.121),(3.83,.098),
               (3.851,.071),(3.86,.041),(3.865,.009)],silver,48)
    for y,r in [(3.667,.135),(3.697,.12),(3.715,.128)]:
        ring((0,y,0),r,.0055,bronze,n=48)
    rows=[]
    for j in range(33):
        a=j*pi/32
        rows.append([(x,3.715+(.15+r)*sin(a),(.13+r)*cos(a)) for x,r in
                     ((-.018,-.018),(.018,-.018),(.018,.055),(.012,.061),(-.012,.061),(-.018,.055))])
    loft(rows,bronze)
    def wing(u,h,d): return u,h,d
    for s in (-1,1):
        tube([(s*.017,3.726,.135),(s*.069,3.759,.112),(s*.112,3.796,.054)],
             [.005,.006,.003],pale,7)
        for k in range(4):
            u=s*(.034+k*.017)
            blade(wing,(u,3.752+k*.012,.131-k*.011),
                  (s*.038,3.816+k*.008,.101-k*.009),.008,.004,bronze,6)
        ball((s*.112,3.795,0),(.034,.044,.044),gun,12)
        for i in range(8):
            h=3.829-.009*i
            end=(s*(.26-.014*i),4-.025*i,-.056-.004*i)
            blade(wing,(s*.109,h,-.013),end,.014,.011,gun if i%2 else black,10,s*.011)
        tube([(s*.104,3.798,.025),(s*.125,3.851,.015),(s*.264,3.998,-.055)],
             [.014,.01,.002],bronze,8)


def _window(side,x,y,z,w,h,material,light,grids=3,rows=4):
    """Recessed side-light. The frame is proud of the glazing plane."""
    box((x+side*.075,y,z),(.02,h,w),light)
    for i in range(grids+1):
        thick = .039 if i in (0,grids) else .014
        box((x,y,z-w*.5+w*i/grids),(.074,h+.035,thick),material)
    for j in range(rows+1):
        thick = .039 if j in (0,rows) else .014
        box((x,y-h*.5+h*j/rows,z),(.072,thick,w),material)
    box((x-side*.036,y-h*.5-.036,z),(.222,.061,w+.083),'BB9F7A')


def _tiles(half,pitch,n,z0,z1,palette):
    rnd = _random.Random(1879)
    dz = (z1-z0)/n
    cols = round(half*2/pitch)
    dx = 2*half/cols
    box((0,-.038,(z0+z1)*.5),(half*2,.069,z1-z0),'584334')
    for i in range(cols):
        for j in range(n):
            box((-half+(i+.5)*dx,-.01,z0+dz*(j+.5)),(dx-.004,.02,dz-.004),rnd.choice(palette))


def wood():
    """Nau Gaudí, Mataró. Three staggered pine plies, thirteen frames.

    The steel bolts bind straight lengths of pine. Each frame describes a
    parabola in elevation, while the intrados reveals the staggered joints.
    The dimensions here are relative to the camera path.
    """
    rng = _random.Random(1883)
    pine = ['^AE7348','^A26940','^986139','^AE6C3D','^B2784F','^A56A44']
    pale = ['^C28A55','^BA8251','^B67E4B','^BD8654']
    dark = ['^74472E','^825237','^75462C','^875334']
    clay = ['A95B3D','B16C48','954C33','B7603E','A96347','A45638']
    tile = ['B78060','A66B4F','9F6249','AE7051','AA6B50']
    iron, steel = '*403B32','*8A7052'
    stone, lime, coal = 'B69B78','DDC9A8','47382D'
    # Gather the straight-sided components by material to keep geometry
    # creation cheap and the GLB draw count independent of the number of tiles.
    batches = {}
    def push(v,f,c):
        vs,fs = batches.setdefault(c,([],[]))
        first = len(vs)
        vs.extend(v)
        fs.extend((first+i,first+j,first+k) for i,j,k in f)
    def sweep(a,b,c,close=True):
        n = len(a)
        f=[]
        for i in range(n if close else n-1):
            j=(i+1)%n
            f.extend([(i,j,j+n),(i,j+n,i+n)])
        if close:
            for i in range(1,n-1):
                f.extend([(0,i+1,i),(n,n+i,n+i+1)])
        push(a+b,f,c)
    def cube(x,y,z,w,h,d,c):
        def plane(a):
            return [(x+u*w*.5,y+v*h*.5,a) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
        sweep(plane(z-.5*d),plane(z+.5*d),c)
    def member(a,b,z,w,d,c,bevel=.006):
        # Small eased arrises on the timbers carry a line of grazing light.
        x,y=a
        u,v=b
        length=hypot(u-x,v-y)
        if length<.00001: return
        nx,ny=(y-v)/length,(u-x)/length
        w,d=w*.5,d*.5
        k = min(bevel,w*.5,d*.5)
        profile=[(-w+k,-d),(w-k,-d),(w,-d+k),(w,d-k),
                 (w-k,d),(-w+k,d),(-w,d-k),(-w,-d+k)]
        def section(px,py):
            return [(px+r*nx,py+r*ny,z+q) for r,q in profile]
        sweep(section(x,y),section(u,v),c)
    def cap(x,y,z,side,r=.031):
        # Wide forged washer and a smaller six-sided head.
        for a,b,n,rr,c in [(-.003,.006,9,r,iron),(.005,.019,6,r*.60,steel)]:
            def profile(h):
                return [(x+rr*cos(2*pi*k/n+.28),y+rr*sin(2*pi*k/n+.28),z+side*h) for k in range(n)]
            sweep(profile(a),profile(b),c)
    def course(z0,z1,s,j,y,h,size,depth):
        u = z0
        while u<z1-.01:
            v = min(z1,u+size*(.5 if j%2 and u==z0 else 1))
            if v-u>.009:
                cube(s*3.105,y,(u+v)*.5,depth+rng.uniform(-.006,.006),h-.006,
                     v-u-.006,rng.choice(clay))
            u=v

    # Stoneware set in running bond with a darker course on the two sides.
    # The small recessed mortar joints and bevels give a continuous vanishing line.
    cube(0,-.054,-3,6.47,.092,18.54,'755B4B')
    paving=['B49170','B08B69','AC8868','AC896C','AE8B6B','B08D70']
    for j in range(18):
        x=(j-8.5)*.35
        z=-12.225
        while z<6.22:
            b=min(z+(.3075 if j%2 and z< -12.22 else .615),6.225)
            def paving_ring(y,gap):
                return [(x+i*(.175-gap),y,zz) for i,zz in
                        [(-1,z+gap),(-1,b-gap),(1,b-gap),(1,z+gap)]]
            a=paving_ring(-.011,.0015)
            high=paving_ring(0,.004)
            sweep(a,high,rng.choice(paving) if 0<j<17 else '8B684E')
            z=b
    for s in [-1,1]:
        cube(2.795*s,.0003,-3,.018,.001,18.45,'89694F')
    # Thirteen frames, built from three rows of straight sawn boards.
    # Equal distances measured along the curve keep the bolting pitch even.
    t = np.linspace(-1,1,401)
    stations = np.r_[0,np.cumsum(np.hypot(np.diff(t*2.89),np.diff(4*t*t)))]
    stations /= stations[-1]
    def arch(q,r=0):
        w = float(np.interp(q,stations,t))
        g = 8*w/2.89
        return 2.89*w+r*g/hypot(1,g),.06+4*(1-w*w)+r/hypot(1,g)
    def roof(x): return 4.68-.53*abs(x)
    def upper(x):
        # Vertical intersection with the extrados, including the cut mitres.
        return 4.06-4*(x/2.89)**2+.13*hypot(1,8*x/(2.89**2))
    for i in range(13):
        z = 6-1.5*i
        for layer in (-1,0,1):
            cuts = [0]+[(j+(.50 if not layer else 1))/18
                        for j in range(18 if not layer else 17)]+[1]
            for a,b in zip(cuts,cuts[1:]):
                # A mitred cross section follows the radius at the joint.
                # The three composite plies are offset along the building axis.
                w = .132 if not layer else .123
                d = .042 if not layer else .037
                elev = z+.0795*layer
                def cut(q):
                    outline = [(-w+.007,-d),(w-.007,-d),(w,-d+.006),(w,d-.006),
                               (w-.007,d),(-w+.007,d),(-w,d-.006),(-w,-d+.006)]
                    return [(*arch(q,r),elev+h) for r,h in outline]
                sweep(cut(a+.00018),cut(b-.00018),rng.choice(pine if layer else dark))
        for j in range(18):
            for h in (.225,.775):
                x,y=arch((j+h)/18,.018 if h<.5 else -.018)
                for side in (-1,1):
                    cap(x,y,z+side*.1165,side)
        # Two straps and a key at the crown. The joint is visible at eye level.
        for side in (-1,1):
            cube(0,4.05,z+side*.123,.344,.138,.014,iron)
            for x in (-.121,.121):
                cap(x,4.05,z+side*.130,side,.026)
        member((0,4.177),(0,4.526),z,.129,.133,rng.choice(pine))
        for s in (-1,1):
            # Socket shoes and a solid stone saddle carry the end thrust.
            cube(s*2.87,.048,z,.383,.096,.371,stone)
            cube(s*2.87,.111,z,.338,.035,.32,iron)
            member((s*2.86,.106),(s*2.774,.375),z,.255,.273,iron)
            for side in (-1,1):
                for xx,yy in [(2.844,.193),(2.805,.311)]:
                    cap(s*xx,yy,z+side*.137,side,.033)
            # Principal rafter and the triangular pockets over the haunches.
            member((0,roof(0)-.151),(s*3.205,roof(3.205)-.151),z,.134,.153,rng.choice(dark))
            for x in (.44,1.21,1.93,2.73):
                y=upper(x)
                v=roof(x)-.208
                if v-y>.035:
                    member((s*x,y-.042),(s*x,v+.019),z,.101,.123,rng.choice(pine))
            for x,u in ((1.92,2.68),(2.72,3.065)):
                member((s*x,upper(x)-.035),(s*u,roof(u)-.196),z,.09,.112,rng.choice(pine))
            member((s*2.35,1.603),(s*3.104,1.603),z,.089,.108,rng.choice(dark))
            for xx,yy in [(2.73,roof(2.73)-.237),(1.93,upper(1.93)+.025)]:
                cube(s*xx,yy,z+.075,.156,.156,.032,iron)
                cap(s*xx,yy,z+.091,1,.029)

    # Ceramic pan tiles visible from below. A shadow lip overlaps the next
    # course, above the battens and the larger longitudinal purlins.
    for s in (-1,1):
        for i in range(17):
            x=i*.192
            u=x+.197
            # Narrow battens cross the top of each principal rafter.
            cube(s*x,roof(x)-.043,-3,.043,.07,18.55,rng.choice(dark))
            for j in range(120):
                z=-12.24+j*.154
                def arc(a,deck):
                    return [(s*a,roof(a)+deck+.025*sin(k*pi*.25),z+k*.0385) for k in range(5)]
                near,far=arc(x,.014),arc(u,-.003)
                c=rng.choice(tile)
                sweep(near,far,c,False)
                sweep(far,arc(u,.011),c,False)
        for x in (.44,1.21,1.93,2.73,3.102):
            cube(s*x,roof(x)-.196,-3,.097,.135,18.46,rng.choice(dark))
        cube(s*3.106,2.841,-3,.202,.137,18.45,rng.choice(pine))
        # Brick dado and a thick wall with real recessed openings. The frame
        # sits between the wall faces, away from the path of the rib feet.
        cube(s*3.162,.356,-3,.172,.722,18.46,'C99C7A')
        for j in range(9):
            course(-12.227,6.227,s,j,(j+.5)*.078,.078,.196,.118)
        cube(s*3.11,.718,-3,.252,.046,18.46,stone)
        cube(s*3.118,2.574,-3,.228,.500,18.46,lime)
        cube(s*3.096,2.764,-3,.282,.065,18.44,'BE946B')
        for j in range(13):
            z=6-1.5*j
            cube(s*3.159,1.529,z,.202,1.633,.422,lime)
            for k in range(15):
                course(z-.208,z+.208,s,k,.74+(k+.5)*.106,.106,.208 if k%2 else .169,.13)
            cube(s*3.085,2.345,z,.235,.099,.492,stone)
            if j==12: continue
            z-=.75
            # Lower glazing is shaded, the clerestory catches the warm sky.
            panes = (['+B99063','+DAAA74','+ECC38A','+FFE4AF','+FFEBC6']
                     if s<0 else ['+716E5B','+828B80','+92A7A0','+ACC0BB','+C5D7D0'])
            for k in range(5):
                cube(3.171*s,.744+.316*(k+.5),z,.017,.317,1.088,panes[k])
            for k in range(6):
                y=.744+.316*k
                cube(s*3.13,y,z,.077,.044 if k in (0,3,5) else .017,1.10,iron)
            for k in range(5):
                cube(s*3.127,1.533,z-.538+.269*k,.08,1.586,.035 if k%2==0 else .017,iron)
            cube(s*3.038,.755,z,.267,.054,1.144,stone)
            cube(s*3.083,2.335,z,.171,.076,1.095,rng.choice(dark))
            # Soldier course above the lintel.
            for k in range(11):
                cube(3.007*s,2.438,z-.49+.098*k,.036,.130,.092,rng.choice(clay))
            if j%2==0:
                # Slender diagonal braces placed only in alternate outer bays.
                for i in (-1,1):
                    tube([(s*2.998,2.673,z+.70*i),(s*2.734,3.027,z-.70*i)],.009,iron,5)
    cube(0,4.48,-3,.147,.219,18.5,rng.choice(dark))

    # A clearly articulated glazed end wall, timber doors below a divided
    # fanlight. A recessed louvre at the ridge expresses the ventilated roof.
    for sign in (-1,1):
        z=-3+sign*9.205
        inside=z-sign*.083
        glass=['+A89575','+BBAC8A','+CEC194','+E1D4AC','+F3DEA8','+FFF1C7']
        for s in (-1,1):
            a,b=s*1.896,s*3.154
            _strip([(a,0),(b,0)],[(a,roof(a)),(b,roof(b))],z-.07,z+.07,lime)
            _strip([(0,2.937),(a,2.937)],[(0,roof(0)),(a,roof(a))],z-.07,z+.07,lime)
            for j in range(9):
                for k in range(5):
                    cube(s*(2.025+k*.252),.039+.078*j,inside,.245,.072,.04,rng.choice(clay))
            cube(s*1.914,1.486,inside,.129,2.972,.128,rng.choice(dark))
            member((0,4.497),(s*3.082,2.862),inside,.146,.152,rng.choice(pine))
            member((s*1.902,3.016),(s*.84,3.956),inside,.084,.115,rng.choice(pine))
        for j in range(9):
            cube(0,(j+.5)*.326,z,3.80,.329,.024,glass[min(5,j//2+1)])
        for i in range(13):
            cube((i-6)*.314,1.472,z-sign*.042,.058 if i%3==0 else .021,2.944,.07,iron)
        for j in range(10):
            cube(0,j*.326,z-sign*.042,3.80,.043 if j%3==0 else .019,.069,iron)
        cube(0,2.98,inside,3.909,.133,.131,rng.choice(dark))
        for s in (-1,1):
            for j in range(7):
                cube(s*(.066+j*.131),.419,inside,.129,.819,.075,rng.choice(pine))
            for y in (.071,.773,1.948):
                cube(s*.466,y,inside-sign*.038,.938,.088,.08,rng.choice(dark))
            for x in (.034,.91):
                cube(x*s,.994,inside-sign*.008,.058,1.988,.107,rng.choice(dark))
            member((s*.092,.115),(s*.858,.740),inside-sign*.062,.062,.034,rng.choice(dark))
            for y in (.169,.654):
                cube(s*.782,y,inside-sign*.087,.26,.063,.019,iron)
            cube(s*.089,.85,inside-sign*.084,.042,.165,.04,steel)
        # Circular exhaust grille and concentric terracotta surround.
        # Keep the top of the circular opening below the nearest arch.
        def disc(r,t,h):
            return (.73*r*cos(t),3.488+.73*r*sin(t),inside-sign*h)
        sweep([disc(.436,2*pi*k/40,.002) for k in range(40)],
              [disc(.436,2*pi*k/40,.018) for k in range(40)],coal)
        for k in range(28):
            a=2*pi*k/28+.005
            b=2*pi*(k+1)/28-.005
            def brickring(h):
                return [disc(.422,a,h),disc(.556,a,h),disc(.556,b,h),disc(.422,b,h)]
            sweep(brickring(0),brickring(.076),rng.choice(clay))
        for k in range(-5,6):
            y=.073*k
            cube(0,3.488+.73*y,inside-sign*.048,1.46*sqrt(.426**2-y*y),.026,.055,rng.choice(dark))
        cube(0,3.488,inside-sign*.082,.032,.635,.045,iron)
    for c,(v,f) in batches.items():
        mesh(v,f,c)


def teresa():
    """First-floor passage with white reveals and a terracotta pavement."""
    wall, jamb, warm = 'EFE7D6','67422F','9E704A'
    _tiles(1.6,.269,60,-11.15,5.22,['B86842','AC5D3B','B26242','B16846','A95B3A','B76543'])
    box((0,4.416,-3),(3.48,.126,16.48),wall)
    for s in [-1,1]:
        box((s*1.63,.455,-3),(.182,.92,16.48),wall)
        box((s*1.63,3.88,-3),(.182,1.085,16.48),wall)
        for y,w,h,c in [(.083,.113,.166,'934F34'),(.167,.126,.036,'6B4933')]:
            box((s*1.54,y,-3),(w,h,16.43),c)
        for j in range(17):
            z = 5-j
            box((s*1.623,2.135,z),(.18,2.48,.326),wall)
            if j==16: continue
            if s<0:
                _window(s,-1.596,2.129,z-.5,.689,2.445,warm,'+FFF0C8',2,4)
            elif j%4 in (1,2):
                box((1.612,2.144,z-.5),(.08,2.605,.696),wall)
            else:
                _window(s,1.608,2.129,z-.5,.689,2.445,jamb,'+BDD4CF',2,4)
    # Plaster arches have a deep intrados and a rounded leading edge. The thin
    # chamfer rings catch the changing side light along the entire passage.
    ts = [-1+j/36 for j in range(73)]
    def rib(t,r):
        y = 4.0*(1-(cosh(1.55*t)-1)/(cosh(1.55)-1))
        d = 4*1.55*sinh(1.55*t)/((cosh(1.55)-1)*1.35)
        return (1.35*t+r*d/hypot(1,d),y+r/hypot(1,d))
    inner = [rib(t,0) for t in ts]
    outer = [(1.559*t,4.367*(1-abs(t)**12)) for t in ts]
    # Continue the outer edge vertically into the ceiling.
    for j in range(17):
        z = 5-j
        _strip(inner,outer,z-.091,z+.091,wall)
        for s in [-1,1]:
            tube([(x,y,z+s*.09) for x,y in inner],.0095,wall,6)
        _strip(outer,[(x,4.375) for x,_ in outer],z-.091,z+.091,wall)
    # End portal, a painted reveal and a walnut door with lozenge glazing.
    box((0,2.2,-11.167),(3.45,4.4,.091),wall)
    box((0,1.27,-11.088),(1.657,2.54,.088),jamb)
    box((0,1.803,-11.026),(1.40,1.156,.039),'+FFDFA2')
    for s in [-1,1]:
        box((s*.76,1.24,-11.018),(.101,2.47,.088),warm)
        for y,h in [(.364,.47),(.936,.431)]:
            box((s*.37,y,-11.023),(.572,h,.067),warm)
            box((s*.37,y,-10.984),(.508,h-.07,.026),jamb)
        for k in range(-8,9):
            d=k*.238
            u,v=max(-.701,(-.578-d)/1.32),min(.701,(.578-d)/1.32)
            if v>u:
                tube([(s*u,1.803+1.32*u+d,-10.991),(s*v,1.803+1.32*v+d,-10.991)],
                     .008,'*423A29',6)
        ball((s*.073,1.074,-10.948),.031,'*CB9857')
    for y in [1.198,2.408,2.516]:
        box((0,y,-11.007),(1.634,.065,.082),warm)
    box((0,1.234,-10.999),(.053,2.458,.091),jamb)
