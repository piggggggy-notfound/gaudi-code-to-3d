"""1909 Escoles provisionals, a study in thin brick construction.

The opposed conoids, straight ridge and broad faces of the vertical bricks
follow Adell & García Santos, Informes de la Construcción 56(496), 31–45.
The dimensions here are for the collection's miniature, not survey data.
"""
from geom import *
from random import Random


def schools():
    rng = Random(1909)
    clay = ('b76740','b9744e','b26849','be7953','b57050','c68157',
            'b06945','b17053','c27a53','ab6644','b87048','be7250')
    tiles = ('b96845','b96c49','c27652','bb6945','b66140','c57753',
             'b56447','c77550','ba6b48','b76946')
    edge = ('995335','a55635','b5623f','b26540','a85c3e')
    rock = ('968370','ae967f','a99783','998473','9d896f','a6937d',
            'b9a185','887b70','b59b82','a98b73')
    timber = ('72462f','77462c','7d4e31','895536','7e4c30')
    lightwood, oak, mahogany = 'a76c43','804928','4a2b1c'
    wrought, bronze = '*3e4139','*b58848'
    glass = ('*43585a','*465d62','*384d53','*3a5159','*455858')
    mortar, grout, joint = 'bf9c80','895234','7f6d5b'
    choose = rng.choice
    X, Z, R = 2.457, 1., .206
    W, D = 2.811, 1.397
    base, sill = .183, .291
    turn = pi/2

    # Flat faces are batched by finish. Keep each working set small enough
    # that the same model can be exported on a machine under memory pressure.
    batches = {}
    def polygon(c, points):
        v, f = batches.setdefault(c, ([], []))
        i = len(v)
        v.extend(points)
        for k in range(1,len(points)-1):
            f.append((i,i+k,i+k+1))
        if len(f)>3800:
            mesh(v,f,c)
            v.clear()
            f.clear()

    def link(c, a, b):
        for j in range(len(a)):
            polygon(c, (a[j-1], a[j], b[j], b[j-1]))

    def skin(c, a, b):
        # a is the hidden footprint on mortar, b the weathered outer face.
        polygon(c,b)
        link(c,a,b)

    def relief(P, a,b,c,d, lo, hi, color, bevel=.001):
        r = min((b-a)*.19,(d-c)*.19,bevel)
        def panel(i,dep):
            return (P(a+i,c+i,dep),P(b-i,c+i,dep),P(b-i,d-i,dep),P(a+i,d-i,dep))
        skin(color,panel(0,lo),panel(r,hi))

    def member(P, x,y,z,w,h,d,c):
        # Local frames preserve winding on all four elevations.
        x0,x1 = x-w*.5, x+w*.5
        y0,y1 = y-h*.5, y+h*.5
        def profile(t):
            return [P(x0,y0,t), P(x1,y0,t), P(x1,y1,t), P(x0,y1,t)]
        a,b = profile(z-d*.5),profile(z+d*.5)
        polygon(c,a[::-1])
        skin(c,a,b)

    def roof(x,z):
        # Two ruled half roofs ride a common, perfectly straight beam.
        # Water is shed independently on either side of the spine.
        return 1.438 - .109*abs(z)/D + .224*cos(3*pi*x/X*.9)*z/D

    def courses(a,b,step,phase=0.):
        p = a
        x = a + step*(1.-phase)
        while x<b-.22*step:
            yield p,x
            p = x
            x += step
        if b>p+.00001:
            yield p,b

    def brickwork(P,length,openings,rounding=False):
        # An opening interrupts the substrate as well as the brick skin.
        # Each jamb subsequently runs from the true wall to its set-back sash.
        def top(t):
            x,_,z=P(t,1.12,0)
            return roof(x,z)-.027
        def spans(y):
            s=-length
            for u,w,b,h in openings:
                if b<y<h:
                    if u-w>s:
                        yield s,u-w
                    s=u+w
            if s<length:
                yield s,length

        # Broken local stone plinth with recessed, irregular bed joints.
        for row in range(4):
            y0=base*row/4
            y1=base*(row+1)/4
            for start,end in spans((y0+y1)/2):
                step=.048 if rounding else .084
                for i,(a,b) in enumerate(courses(start,end,step,.47*(row%2))):
                    polygon(joint,(P(a,y0,.002),P(b,y0,.002),P(b,y1,.002),P(a,y1,.002)))
                    inset = .0019
                    r = rng.uniform(.003,.010)
                    lo,hi = y0+inset,y1-inset
                    L,H=a+inset,b-inset
                    k=min((H-L)*.19,r)
                    pts=[(L+k,lo),(H-k,lo),(H,lo+k),(H,hi-.61*k),
                         (H-k,hi),(L+k,hi),(L,hi-k),(L,lo+k)]
                    z = rng.uniform(.013,.022)
                    contour=[P(x,y,.001) for x,y in pts]
                    surface=[P(x*.94+.03*(L+H),y*.92+.04*(lo+hi),
                               z+rng.uniform(-.0024,.0024)) for x,y in pts]
                    skin(choose(rock),contour,surface)
        for a,b in spans(base-.001):
            for l,r in courses(a,b,.057 if rounding else .106):
                relief(P,l,r,base-.014,base+.008,.001,.028,choose(rock))

        # Stretcher faces stand on end. As the wall rises the plan wave
        # attenuates, and the tops of the piers form a straight directrix.
        ybreaks = [base, sill]
        ybreaks.extend(o[3] for o in openings)
        ybreaks = sorted(set(ybreaks+[1.587]))
        nrow = 0
        for lower,upper in zip(ybreaks,ybreaks[1:]):
            m=max(1,round((upper-lower)/.076))
            for j in range(m):
                y0 = lower+(upper-lower)*j/m
                y1 = lower+(upper-lower)*(j+1)/m
                nrow+=1
                for s,e in spans((y0+y1)/2):
                    for a,b in courses(s,e,.0376 if not rounding else .0308,.5*(nrow%2)):
                        ta,tb=top(a),top(b)
                        if max(ta,tb)<y0: continue
                        # Clip the cut course to the moving soffit.
                        h,k=min(y1,ta),min(y1,tb)
                        if h<=y0:
                            a+=(b-a)*(y0-h)/max(.000001,k-h)
                            h=y0+.00018
                        if k<=y0:
                            b-=(b-a)*(y0-k)/max(.000001,h-k)
                            k=y0+.00018
                        if b-a<.0005:continue
                        polygon(mortar,(P(a,y0,0),P(b,y0,0),P(b,k,0),P(a,h,0)))
                        if b-a<.004 or min(h,k)-y0<.004:continue
                        gap=.00116
                        inset=.00089
                        z=rng.uniform(.0036,.0059)
                        def block(o,d):
                            l,r=a+o,b-o
                            return [P(l,y0+o,d),P(r,y0+o,d),P(r,k-o,d),P(l,h-o,d)]
                        skin(choose(clay),block(gap,-.0009),block(gap+inset,z))

    # The ground plan undulates all the way around the corners. At the
    # cornice, these ruled surfaces meet the straight edges of the roof.
    def facade(n):
        long = n%2==0
        nx,nz=((0,1),(1,0),(0,-1),(-1,0))[n]
        half=X if long else Z
        depth=Z+R if long else X+R
        pitch=2*half/(9 if long else 4)
        def P(u,y,d):
            t=(u+half)/pitch
            hollow=(.112 if long else .088)*(.5-.5*cos(2*pi*t))
            v=depth+d-hollow*max(0,1-y/1.01)
            return nx*v+nz*u,y,nz*v-nx*u
        def flat(u,y,d):
            return nx*(depth+d)+nz*u,y,nz*(depth+d)-nx*u
        return P,flat,pitch,half

    for sx in (-1,1):
        for sz in (-1,1):
            # The tangent joins the walls exactly. u measures arc length.
            L=R*pi/4
            def corner(u,y,d):
                a=pi/4+sx*sz*u/R
                return (sx*(X+(R+d)*sin(a)),y,sz*(Z+(R+d)*cos(a)))
            brickwork(corner,L,[],True)

    def reveals(P,F,x,w,y0,y1,depth):
        # Splayed returns keep the window and the varying wall surface joined.
        for k in (-1,1):
            t=x+w*k
            s=t-k*.012
            for a,b in courses(y0,y1,.041):
                q=[P(t,a,.004),F(s,a,depth),F(s,b,depth),P(t,b,.004)]
                polygon(choose(edge),q if k>0 else q[::-1])
                q=[P(t,b-.002,.004),F(s,b-.002,depth),F(s,b,depth),P(t,b,.004)]
                polygon(mortar,q if k>0 else q[::-1])
        for y in (y0,y1):
            for i in range(10):
                a,b=-1+i*.2,-1+(i+1)*.2
                q=[P(x+w*a,y,.004),P(x+w*b,y,.004),F(x+(w-.012)*b,y,depth),F(x+(w-.012)*a,y,depth)]
                polygon(mahogany,q if y==y0 else q[::-1])

    def glass_panel(F,x,y,w,h,d,row):
        # Subtle sky / ground split in each pane. Individual stops cast
        # their own shadows; the lower row is darker than its transom.
        a,b=x-w*.5,x+w*.5
        lo,hi=y-h*.5,y+h*.5
        q=y+h*rng.uniform(-.18,.20)
        polygon(choose(glass) if row else '*354241',
                (F(a,lo,d),F(b,lo,d),F(b,q,d),F(a,q-.008,d)))
        polygon(choose(('*52676c','*5c737b','*617981')) if row>1 else choose(glass),
                (F(a,q-.008,d),F(b,q,d),F(b,hi,d),F(a,hi,d)))
        for k in (-1,1):
            member(F,x+k*(w*.5-.002),y,d+.003,.004,h,.006,lightwood)
            member(F,x,y+k*(h*.5-.002),d+.003,w,.004,.006,lightwood)

    def hood(F,x,w,h):
        # A projecting, folded brick visor. The upper arris and front edge
        # change slope independently, leaving a shadow over the transom.
        radius=w+.051
        def H(u,v,d):
            high=.087*(1-abs(u)/radius)
            return F(x+u,h+.032+high*(1.-v*.46)-.038*v+d,-.029+.169*v)
        for s in (-1,1):
            for row in range(3):
                a,b=row/3.,(row+1)/3.
                for p,q in courses(0.,radius,.060,.5*(row%2)):
                    l,r=sorted((p*s,q*s))
                    def layer(l,r,a,b,y):
                        return (H(l,a,y),H(l,b,y),H(r,b,y),H(r,a,y))
                    lower=layer(l,r,a,b,-.017)
                    polygon(choose(edge),lower[::-1])
                    skin(choose(tiles),lower,layer(l+.001,r-.001,a+.005,b-.005,.007))
            # A narrow diagonal strut on each cheek.
            u=x+s*(w+.02)
            tube([F(u,h-.116,-.021),F(u,h-.012,.109)],.009,wrought,n=6)
            member(F,u,h-.084,.005,.021,.088,.029,mahogany)
        tube([H(0,0,.007),H(0,1,.007)],.011,'aa5a36',n=8)

    def window(P,F,x,w,b,h,i):
        d=-.108
        reveals(P,F,x,w,b,h,d)
        center=(b+h)/2
        ht=h-b
        member(F,x,center,d-.008,2*w-.014,ht,.018,mahogany)
        for side in (-1,1):
            member(F,x+side*(w-.020),center,d+.010,.021,ht,.035,choose(timber))
            member(F,x+side*(w-.024),center,d+.028,.006,ht,.006,lightwood)
            member(F,x,center+side*(ht*.5-.012),d+.012,w*2-.022,.023,.037,oak)
        inner=w-.030
        slots=[b+.021,b+.021+(ht-.042)*.266,b+.021+(ht-.042)*.527,h-.168,h-.021]
        for k in range(4):
            y=(slots[k]+slots[k+1])*.5
            hh=slots[k+1]-slots[k]
            for side in (-1,1):
                glass_panel(F,x+side*(inner*.5+.004),y,inner-.008,hh-.009,d+.009,k)
        for k,y in enumerate(slots[1:-1]):
            member(F,x,y,d+.019,inner*2,.019 if k==2 else .009,.024,oak)
        member(F,x,center,d+.020,.017,ht-.024,.031,oak)
        member(F,x,center,d+.037,.006,ht-.029,.006,lightwood)
        for y in [b+.097,h-.212]:
            for k in (-1,1):
                member(F,x+k*(w-.031),y,d+.035,.006,.034,.009,wrought)
        member(F,x+.009,center,d+.044,.019,.035,.007,bronze)
        tube([F(x+.009,center,d+.044),F(x+.009,center,d+.057),
              F(x-.014,center-.004,d+.057)],.004,bronze,n=6)
        # Sloped and tiled water table with a separate drip course.
        member(F,x,b-.021,-.016,w*2+.061,.026,.182,choose(edge))
        for l,r in courses(-w-.041,w+.041,.038):
            def ledge(t,v,z):
                return F(x+t,b-.012*v+z,-.13+.226*v)
            a=[ledge(l,0,-.011),ledge(l,1,-.011),ledge(r,1,-.011),ledge(r,0,-.011)]
            p,q=l+.001,r-.001
            skin(choose(tiles),a,[ledge(p,0,.005),ledge(p,1,.005),ledge(q,1,.005),ledge(q,0,.005)])
        # Header units run across rather than along the wall.
        for a,z in courses(-w-.021,w+.021,.026):
            relief(P,x+a,x+z,h-.002,h+.043,.002,.018,choose(clay))
        if i%4!=1:
            hood(F,x,w,h)
        else:
            member(F,x,h+.038,-.004,2*w+.081,.020,.106,'b86c45')

    def portal(P,F,x,w,b,h):
        depth=-.125
        reveals(P,F,x,w,b,h,depth)
        spring=h-w
        # The fanlight and arch use the same centre as the radial brick cuts.
        def arch(t,r,d):
            return F(x+r*cos(t),spring+r*sin(t),d)
        for j in range(36):
            t,u=j*pi/36,(j+1)*pi/36
            a,c=arch(t,w,.001),arch(u,w,.001)
            polygon(choose(clay),[a,c,F(x+w*cos(u),h,.001),
                                   F(x+w*cos(t),h,.001)])
            polygon('7a4131',[a,c,arch(u,w-.014,depth),arch(t,w-.014,depth)])
            polygon(choose(glass),[F(x,spring,depth),arch(t,w-.014,depth),arch(u,w-.014,depth)])
            if j%3==0:
                tube([arch(t,.040,depth+.012),arch(t,w-.017,depth+.012)],.0045,oak,n=5)
        for radius,thickness,mat in [(w-.014,.014,oak),(.041,.008,bronze)]:
            tube([arch(i*pi/36,radius,depth+.012) for i in range(37)],thickness,mat,n=7)
        for j in range(27):
            t,u=j*pi/27,(j+1)*pi/27
            def course(dt,d):
                return [arch(t+dt,w-.003,d),arch(t+dt,w+.063,d),
                        arch(u-dt,w+.063,d),arch(u-dt,w-.003,d)]
            skin(choose(tiles),course(0,-.023),course(.004,.034))
        for k in (-1,1):
            for a,z in courses(b,spring,.034):
                relief(F,x+w*k-.031+.03*k,x+w*k+.031+.03*k,a,z,-.067,.034,choose(edge))
            center=x+k*(w-.017)*.5
            height=spring-b
            member(F,center,(b+spring)/2,depth,w-.012,height,.028,mahogany)
            for l,r in courses(center-(w-.016)*.5,center+(w-.016)*.5,.029):
                relief(F,l,r,b,spring,depth+.014,depth+.019,choose(timber))
            for t in (-1,1):
                member(F,center+t*(w-.042)/2,(b+spring)/2,depth+.028,.026,height,.024,oak)
            for y in (b+.027,b+.245,spring-.019):
                member(F,center,y,depth+.028,w-.02,.036,.026,choose(timber))
            for y,H in [(b+.137,.159),((b+.245+spring)/2,height-.30)]:
                relief(F,center-w*.5+.039,center+w*.5-.039,y-H*.5,y+H*.5,
                       depth+.020,depth+.031,lightwood,.007)
                relief(F,center-w*.5+.047,center+w*.5-.047,y-H*.5+.010,y+H*.5-.010,
                       depth+.031,depth+.033,choose(timber))
            for y in (b+.096,spring-.094):
                member(F,center+k*.049,y,depth+.044,.094,.013,.006,wrought)
            m=x+k*.029
            member(F,m,.355,depth+.049,.017,.062,.008,bronze)
            ball(F(m,.369,depth+.066),.012,bronze,n=8)
        member(F,x,spring,depth+.018,w*2-.009,.036,.043,oak)
        # Two dressed thresholds, with a line of smaller clay edge tiles.
        member(F,x,.022,.041,w*2+.228,.044,.398,'ae9580')
        member(F,x,.061,-.014,w*2+.105,.036,.288,'c5aa8c')
        for l,r in courses(x-w-.067,x+w+.067,.059):
            member(F,(l+r)/2,.083,-.006,r-l-.001,.010,.279,choose(tiles))

    for n in range(4):
        P,F,pitch,half=facade(n)
        count=9 if n%2==0 else 4
        openings=[]
        for j in range(count):
            x=(j-(count-1)/2)*pitch
            if count==9 and j==4:
                openings.append((x,.214,.082,.934))
            else:
                w = [.137,.151,.149,.129][j%4] if count==9 else .134
                h = [.865,.928,.880,.849,.872,.849,.880,.928,.865][j] if count==9 else [.848,.899,.899,.848][j]
                openings.append((x,w,sill,h))
        brickwork(P,half,openings)
        for i,(x,w,b,h) in enumerate(openings):
            if b<sill:
                portal(P,F,x,w,b,h)
            else:
                window(P,F,x,w,b,h,i)

    # A thin section of the roof is visible from below. Paired ruled strips
    # carry the timber soffit, mortar bed, and the staggered top tile layer.
    for side in (-1,1):
        def panel(x,v,d):
            z=-v*side
            return (x*side,roof(x*side,z)+d,z)
        for i in range(138):
            x=-W+2*W*i/138
            X1=x+2*W/138
            for j in range(7):
                a,b=D*j/7,D*(j+1)/7
                def sheet(d):
                    return [panel(x,a,d),panel(X1,a,d),panel(X1,b,d),panel(x,b,d)]
                polygon(grout,sheet(0.))
                polygon(choose(('9d6447','a46c4c','a06748')),sheet(-.039)[::-1])
            # The alternating depths of the timber ends read below the lip.
            if i%3==0:
                strip=[panel(x,D-.29,-.036),panel(x,D-.016,-.036),
                       panel(x+.032,D-.016,-.036),panel(x+.032,D-.29,-.036)]
                skin(choose(timber),strip,[(u,y-.019,z) for u,y,z in strip])
        for j in range(19):
            a,b=j*D/19,(j+1)*D/19
            for l,r in courses(-W,W,.038, .5*(j%2)):
                relief(panel,l+.00074,r-.00074,a+.00070,b-.00070,
                       -.0013,rng.uniform(.0041,.0063),choose(tiles),.00087)

    # Three separate exposed courses and a stepped drip edge turn all four
    # sides. Their end tiles meet the half-round caps of the centre seam.
    for side in (-1,1):
        for along in (True,False):
            length=W if along else D
            def edgepoint(u,y,d):
                x,z=(u*side,(D+d)*side) if along else ((W+d)*side,-u*side)
                return (x,roof(x,z)+y,z)
            for j,(lo,hi,depth) in enumerate([(-.055,-.034,.009),(-.035,-.018,.018),
                                               (-.019,-.003,.013),(-.004,.014,.027)]):
                for l,r in courses(-length,length,.054 if j%2 else .041,.5*(j%2)):
                    def course(a,b,h,k,d):
                        return [edgepoint(a,h,d),edgepoint(b,h,d),edgepoint(b,k,d),edgepoint(a,k,d)]
                    l1,r1=l+.00092,r-.00092
                    bottom=course(l,r,lo,hi,-.037)
                    polygon(grout,bottom[::-1])
                    skin(choose(edge if j<3 else tiles),bottom,course(l1,r1,lo+.00081,hi-.00081,depth))
                if j in (0,3):
                    pts=[edgepoint(length*(i/90-1),hi-.002,depth+.001) for i in range(181)]
                    tube(pts,.0032,'aa5c3a',n=6)
    for a,b in courses(-W-.026,W+.026,.077):
        def half_round(x,r):
            return [(x,1.432+r*sin(t*pi/10),r*cos(t*pi/10)) for t in range(11)]
        lo,hi=half_round(a,.036),half_round(b+.002,.032)
        c=choose(tiles)
        for j in range(10):
            polygon(c,(lo[j],lo[j+1],hi[j+1],hi[j]))
        polygon(choose(edge),lo)
        polygon(choose(edge),hi[::-1])
    box((0.,.019,0.),(X*2,.032,Z*2),'8e7461')
    for c,(v,f) in batches.items():
        if f:
            mesh(v,f,c)
