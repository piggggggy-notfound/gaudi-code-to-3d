"""A study of the Sagrada Família nave. Y is vertical, Z the processional axis."""
from geom import *
from math import cos, sin, pi, sqrt


def nave():
    # Batch the individual pieces of stone, lead and glass by material.
    sheets = {}
    tau = 2 * pi
    ivory, sand, chalk, umber = 'e7d9c3', 'cdbba6', 'f6efdd', '887865'
    lead, brass, gold = '392f2c', '*b88849', '*f4ca72'
    bays = [-8.4, -4.2, 0., 4.2, 8.4]

    def face(c, *p):
        v, f = sheets.setdefault(c, ([], []))
        i = len(v)
        v.extend(p)
        for j in range(1, len(p) - 1):
            f.append((i, i + j, i + j + 1))

    def between(a, b, c):
        for i in range(len(a)):
            face(c, a[i-1], b[i-1], b[i], a[i])

    def loop(x, y, z, r, n=24, phase=0.):
        return [(x+r*cos(tau*i/n+phase), y, z+r*sin(tau*i/n+phase)) for i in range(n)]

    def lathe(x, z, profile, n=24, phase=0.):
        a = None
        for y, r, col in profile:
            b = loop(x, y, z, r, n, phase)
            if a:
                between(a, b, col)
            a = b

    # The perimeter of each cell ends on the same surface as its neighbours.
    # The bosses pinch through a narrow gold neck into a second, open lantern.
    def spring(x,central=None):
        if central is None: central=abs(x)<=2.10001
        return 10.79 if central else 7.59-.069*max(0.,abs(x)-2.1)

    def vault(x, z, hx, hz, rise, main):
        n, petals = (64, 8) if main else (24, 6)
        angles = [i*tau/n for i in range(n)]

        def section(r, h, star, flute, square, twist):
            pts = []
            for a in angles:
                u, v = cos(a+twist), sin(a+twist)
                s = .5 + .5*cos(a*petals)
                k = r * (1 + star*(s*s-.35)) * (1 - square + square/max(abs(u), abs(v)))
                X, Z = x+hx*k*u, z+hz*k*v
                Y = spring(X,main)+rise*(h+flute*(s-.5))
                pts.append((X, Y, Z))
            return pts

        # r, relative height, star radius, flute height, square blend, twist
        shape = [
            (1., .00, 0., 0., 1., 0.),
            (.985,.024,.00,.00,1.,0.),
            (.922,.100,.056,.064,.83,0.),
            (.735,.225,.275,.163,.49,.013),
            (.605,.355,.504,.206,.15,.036),
            (.516,.442,.690,.174,.00,.072),
            (.494,.468,.719,.174,.00,.072),
            (.437,.545,.610,.130,.00,.115),
            (.307,.619,.469,.138,.00,.146),
            (.230,.676,.280,.066,.00,.196),
            (.199,.754,.104,.019,.00,.213),
            (.180,.763,.068,.012,.00,.213),
            (.172,.827,.012,.00,.00,.213),
            (.195,.928,.000,.00,.00,.213),
            (.228,1.00,.000,.00,.00,.213)]
        rows = [section(*p) for p in shape]
        colors = [sand, ivory, 'e1d5c2', chalk, ivory, brass if main else sand,
                  'f1e5cc', ivory, 'f4dfb8', 'c99d67', gold, umber, 'eddebb', '+ffe7b2']
        for j, (a, b) in enumerate(zip(rows, rows[1:])):
            for i in range(n):
                k = i % (n//petals)
                c = colors[j]
                if 2 <= j <= 8 and k == 0:
                    c = 'ac9475' if j == 5 else 'cbbba7'
                elif 2 <= j <= 8 and k == 1:
                    c = gold if j == 5 and main else chalk
                if 6 <= j <= 8 and k in (n//petals//2, n//petals//2+1):
                    c = ['b4a28a','78664d','e2bc75'][j-6]
                face(c, a[i-1], a[i], b[i], b[i-1])
        # Sculpted star, suspended in the white throat of the skylight.
        center = (x, spring(x)+rise, z)
        for i in range(n):
            face('+fff9e2', rows[-1][i-1], rows[-1][i], center)
        if main:
            star = []
            for i in range(2*petals):
                a = tau*i/(2*petals)+.197
                radius = hx*(.165 if i%2 == 0 else .060)
                star.append((x+radius*cos(a), spring(x)+rise*.82, z+radius*sin(a)))
            for i in range(len(star)):
                face(gold if i%2 else brass, (x, spring(x)+rise*.72, z), star[i-1], star[i])
            for i in range(0, n, n//petals):
                path = [(a[i][0], a[i][1]-.012, a[i][2]) for a in rows[1:10]]
                tube(path, [.016,.022,.025,.021,.017,.014,.012,.010,.006], 'e0ceb1', n=5)

    for z in bays:
        vault(0., z, 2.1, 2.1, 1.81, True)
        for side in (-1, 1):
            for zz in (z-1.05, z+1.05):
                vault(3.1*side, zz, 1., 1.05, .81, False)
                vault(5.1*side, zz, 1., 1.05, .92, False)

    def seat(x,z):
        # Adjust each fork to meet the haunch of its own cell. A uniform
        # height would leave the branches below the deeper star recesses.
        if abs(x) < 2.1:
            cx, cz, w, d, rise = 0., round(z/4.2)*4.2, 2.1, 2.1, 1.81
        else:
            cx = (3.1 if abs(x) < 4.1 else 5.1)*(1 if x > 0 else -1)
            cz, w, d, rise = round((z-1.05)/2.1)*2.1+1.05, 1., 1.05, .81
        u,v = (x-cx)/w, (z-cz)/d
        r = sqrt(u*u+v*v)
        if .001 < r < .39:
            x,z = cx+.39*w*u/r, cz+.39*d*v/r
            r = .39
        return (x,spring(x)+rise*max(.11,1.085-.93*r),z)

    def column(x, z, main, index):
        # A polygonal stem with two interpenetrating rotations. The arrises
        # multiply as the star section turns into a round neck.
        w, h = (.212, 6.38) if main else (.147, 4.76)
        body = ['d4bda9','cab6a7','b8aea4','d8c9b9'][index%4] if main else 'd5c9b9'
        lathe(x, z, [(0.,w*1.54,body),(.085,w*1.54,umber),(.127,w*1.41,sand),
                     (.158,w*1.38,ivory),(.17,w*1.38,brass),(.205,w*1.29,ivory),
                     (.28,w*1.20,body),(.39,w*1.18,body),(.44,w*1.12,sand)], 16)
        n = 48 if main else 32
        previous = loop(x,.44,z,w*1.12,n)
        for j in range(29):
            f = j/28.
            a = []
            for i in range(n):
                theta = tau*i/n
                t = theta+.115*sin(pi*2*f)
                r = w*(1.09-.16*f+.034*cos(2*pi*f))
                r *= 1 + (.091-.044*f)*cos((n//4)*theta)*cos(2.2*pi*f) + .037*cos((n//2)*theta)
                a.append((x+r*cos(t),.449+(h-.84)*f,z+r*sin(t)))
            between(previous, a, 'a09180' if j==0 else body)
            previous = a
        # Hairline joints between the cut drums of the shafts.
        for j in range(1,11):
            f=j/11
            yy=.449+(h-.84)*f
            row=[]
            for i in range(n):
                th=i*tau/n; t=th+.115*sin(pi*2*f)
                r=w*(1.09-.16*f+.034*cos(2*pi*f))
                r*=1+(.091-.044*f)*cos((n//4)*th)*cos(2.2*pi*f)+.037*cos((n//2)*th)
                row.append((x+(r+.0008)*cos(t),yy,z+(r+.0008)*sin(t)))
            between(row,[(xx,y+.004,zz) for xx,y,zz in row],'9d907f')
        # Small gold seam, broad ovoid knot and coloured round escutcheon.
        lathe(x, z, [(h-.43,w*.88,body),(h-.38,w*1.13,ivory),(h-.35,w*1.20,gold),
                     (h-.31,w*1.20,ivory),(h-.23,w*1.38,body),(h-.07,w*1.56,ivory),
                     (h+.12,w*1.58,ivory),(h+.29,w*1.37,'d9ccba'),
                     (h+.35,w*1.25,ivory),(h+.38,w*1.23,sand),
                     (h+.41,w*1.28,ivory),(h+.59,w*1.07,sand)], 32, pi/32)
        sx = 1 if x>0 else -1
        if main:
            gem = ['+ca7436','+91abc2','+edb357','+85b39c'][index%4]
            for dx, dz in ((-sx,0),(0,1)):
                p = (x+dx*.315,h+.02,z+dz*.315)
                q = (p[0]+dx*.029,p[1],p[2]+dz*.029)
                tube([p,q],.154,brass,n=16)
                tube([q,(q[0]+dx*.008,q[1],q[2]+dz*.008)],.118,gem,n=16)
                a = (q[0]+dx*.010,q[1],q[2]+dz*.010)
                for j in range(8):
                    th = j*pi/4
                    b = (a[0]+dz*.106*cos(th),a[1]+.106*sin(th),a[2]+dx*.106*cos(th))
                    face(gold,a,b,(b[0]+.009*dz,b[1]+.012,b[2]+.009*dx))
        tube([(x,h+.31,z),(x,h+.72,z),(x,spring(x)-.33,z),(x,spring(x)+.08,z)],
             [w*1.24,w*.83,w*.59,w*1.08],ivory,n=10)
        # First forks carry the crossing and second forks spread into the
        # vault perimeter. Their ends pass the spring line, without gaps.
        for j in range(6):
            th = j*tau/6
            dx, dz = -sx*cos(th), sin(th)
            spread = (1.68 if j in (0,1,5) and main else 1.1)
            if not main and j==3:
                spread = 1.46
            dx *= spread
            dz *= 1.48
            X, Z = x+dx, z+dz
            height = spring(X)
            node = (x+.62*dx,h+.66*(height-h),z+.62*dz)
            mid = (x+.61*dx,node[1]-.086,z+.61*dz)
            path = [(x+.025*dx,h+.24,z+.025*dz),(x+.126*dx,h+.67,z+.126*dz),
                    mid,node,(x+.67*dx,node[1]+.122,z+.67*dz),
                    (x+.873*dx,height-.30,z+.873*dz),seat(X,Z)]
            tube(path,[w*.66,w*.57,w*.43,w*.54,w*.39,w*.31,w*.21],
                 'e2d7c6' if j%2 else 'efe7d9',n=8)
            if j%3 != 0 or main:
                ox, oz = -.41*sin(th), -.41*sx*cos(th)
                for sign in (-1,1):
                    xx, zz = X+ox*sign, Z+oz*sign
                    tube([node, (xx*.68+node[0]*.32, spring(xx)-.40, zz*.68+node[2]*.32),
                          seat(xx,zz)],
                         [w*.305,w*.254,w*.16],ivory,n=6)

    for side in (-1, 1):
        for i in range(6):
            z = 4.2*(i-2.5)
            column(side*2.1,z,True,i)
            column(side*4.1,z,False,i)
            box((6.07*side,3.62,z),(.30,7.24,.26),sand)
            for dx in (0.,.13):
                tube([((5.89+dx)*side,.0,z),((5.89+dx)*side,7.45,z)],.108,ivory,n=10)

    warm = ['+a92518','+df391d','+dc3523','+fb7525','+ff9f28','+f8b735','+ffce58','+ffef9a']
    cool = ['+202f78','+1448ac','+356fc3','+0f8dc5','+23bbbc','+4abc99','+96c854','+cce29b']
    amber = ['+b24128','+cd6743','+e49841','+edb85f','+ffdb86','+fff0b6','+ffdc76','+fff3c6']

    def rose(plane, u, v, r, palette, large=False):
        petals = 16 if large else 12
        n = petals*4

        def disk(t, a, d):
            return plane(u+r*t*cos(a),v+r*t*sin(a),r*d)

        def band(y, d, flutes):
            return [disk(y+flutes*cos(tau*i/4),i*tau/n,d) for i in range(n)]

        rows = [band(y,d,f) for y,d,f in [
            (1.035,.02,0.),(.999,.048,0.),(.925,.055,0.),(.904,.013,0.),
            (.86,.012,.006),(.788,.012,.035),(.717,.012,.087),(.675,.023,.09),
            (.639,.017,.085),(.51,.013,.041),(.397,.012,.016),(.308,.009,0.),
            (.274,.029,0.),(.257,.035,0.),(.210,.015,.012),(.123,.015,.027)]]
        fixed = {0:sand,1:ivory,2:umber,3:lead,6:sand,7:lead,11:brass,12:ivory,13:lead}
        for j,(a,b) in enumerate(zip(rows,rows[1:])):
            for i in range(n):
                idx = (i//4*7 + j + (i%4)*3 + int(3*sin(tau*i/n)))%8
                col = fixed.get(j,palette[idx])
                face(col,a[i-1],b[i-1],b[i],a[i])
        for i in range(n):
            face('+ffdf80',rows[-1][i-1],rows[-1][i],plane(u,v,.026*r))
        for i in range(petals):
            a = (i+.5)*tau/petals
            for ra,rb,w,col in ((.27,.88,.017,ivory),(.18,.26,.010,brass)):
                face(col,disk(ra,a-w/ra,.042),disk(rb,a-w/rb,.042),
                     disk(rb,a+w/rb,.042),disk(ra,a+w/ra,.042))
            # Delicate pointed tracery inside each blade of coloured glass.
            a = i*tau/petals
            for sign in (-1,1):
                def pt(t,b):
                    return disk(t,a+sign*b*tau/petals,.036)
                face(lead,pt(.26,.095),pt(.58,.35),pt(.58,.31),pt(.25,.04))
                face(lead,pt(.58,.35),pt(.78,.00),pt(.75,.00),pt(.58,.31))

    def lance(plane, u, y0, w, h, palette, seed):
        # Bent-lead joints follow an irregular field of coloured glass.
        steps = 13
        rows = []
        for j in range(steps+1):
            f = j/steps
            k = 1. - .94*max(0.,(f-.77)/.23)**1.45
            a = []
            for i in range(5):
                wobble = 0. if i in (0,4) else .077*sin(8*j+seed+7*i)
                off = 0. if i in (0,4) or j in (0,steps) else .36*sin(j*7+i*5+seed)/steps
                a.append((u+w*k*(i*.25-.5+wobble),y0+h*(f+off)))
            rows.append(a)
        for j,(a,b) in enumerate(zip(rows,rows[1:])):
            for i in range(4):
                idx = int(3.9+1.9*sin(seed+j*.53+i*.98)+1.4*cos(j*.27+seed+i*.41)+.7*sin(7*i+j*8))
                col = palette[max(0,min(7,idx))]
                cells = (a[i],b[i],b[i+1],a[i+1])
                mx = sum(t[0] for t in cells)/4
                my = sum(t[1] for t in cells)/4
                face(col,*(plane(.951*p+.049*mx,.967*q+.033*my,.004) for p,q in cells))
        for i in (0,4):
            pts = [plane(a[i][0],a[i][1],.046) for a in [rows[0],*rows[-4:]]]
            tube(pts, .037, ivory, n=5)
        face(lead, plane(u-w*.51,y0,0.), plane(u+w*.51,y0,0.),
             plane(u+w*.51,y0+h,0.), plane(u-w*.51,y0+h,0.))

    for side in (-1,1):
        colors = warm if side>0 else cool
        box((6.226*side,3.71,0.),(.25,7.42,21.14),sand)
        for j,z in enumerate(bays):
            def panel(u, v, d=0.):
                return ((6.075-d)*side,v,z+u)
            for k in range(6):
                lance(panel,(k-2.5)*.585,.56,.531,[3.3,3.55,3.79,3.79,3.55,3.3][k],
                      colors,5*j+k)
            for k in (-1,1):
                rose(panel,k*1.378,4.484,.386,colors)
                lance(panel,k*1.49,5.03,.466,1.22,colors,j+k)
            rose(panel,0.,5.593,1.244,colors)
            box((6.008*side,.45,z),(.218,.148,3.84),chalk)
            box((6.017*side,7.036,z),(.254,.166,4.18),sand)

    # The side ceilings are lower. Deep splayed reveals make a second tier
    # of upper windows inside the nave, one for every pair of lateral bays.
    clear=['+9faeba','+cdcbd0','+d6d6d2','+dcded9','+e1e1d8','+ebe7db','+ffefcb','+fff9ec']
    for side in (-1,1):
        box((side*2.235,9.19,0),(.155,3.223,21.07),ivory)
        for j,z in enumerate(bays):
            def high(u,v,d=0):
                return (side*(2.14-d),v,z+u)
            for y,w,th,c in ((7.60,.17,.13,sand),(7.75,.235,.091,chalk),(7.84,.183,.044,umber),(10.70,.225,.12,ivory)):
                box((side*2.093,y,z),(w,th,4.2),c)
            for i in range(-3,4):
                hh=1.01-.035*abs(i)
                u=i*.388
                lance(high,u,7.87,.345,hh,clear,10*j+i)
                for x in (-.17,.17):
                    tube([high(u+x,7.77,.07),high(u+x*.94,8.48,.15),high(u+x*.21,7.87+hh,.07)], [.046,.029,.018],chalk,7)
            for x,y,r in [(0,9.66,.752),(-1.103,9.21,.33),(1.103,9.21,.33),(-1.17,10.08,.395),(1.17,10.08,.395)]:
                rose(high,x,y,r,clear)
                a=None
                for w,d,c in ((.999,.047,ivory),(1.044,.083,sand),(1.11,.161,chalk),(1.153,.12,ivory),(1.193,-.012,'d1c5ae')):
                    b=[high(x+r*w*cos(i*tau/40),y+r*w*sin(i*tau/40),d) for i in range(40)]
                    if a:between(a,b,c)
                    a=b
            for k in (-1,1):
                for delta in (.0,.11):
                    tube([high(k*(2.-delta),7.65,.055),high(k*(1.67-delta),8.94,.12),high(k*(1.52-delta),9.85,.079),high(k*(1.18-delta),10.83,.21)], [.109,.105,.072,.119],chalk if delta else sand,10)
    box((0.,9.455,-10.655),(4.64,2.98,.27),ivory)
    for i in range(-3,4):
        lance(lambda u,v,d:(u,v,-10.495+d),i*.468,8.12,.404,2.56-abs(i)*.235,clear,33+i)
    # Apse glass is framed by a pair of raking alabaster ribs.
    def apse(u, v, d=0.):
        return (u,v,-10.48+d)

    box((0.,4.,-10.644),(12.46,8.22,.27),ivory)
    rose(apse,0.,6.25,1.71,amber,True)
    for i in range(7):
        lance(apse,.472*(i-3),.59,.433,3.84-.05*(i-3)**2,amber,i*.88)
    for k in (-1,1):
        palette = warm if k>0 else cool
        for x in (3.1,5.1):
            for j in range(3):
                lance(apse,k*x+(j-1)*.51,.51,.489,4.13+.4*(j%2),palette,j+x)
            rose(apse,k*x,5.81-.2*(x-3.1),.82,palette)
        tube([(1.842*k,.18,-10.27),(1.82*k,5.2,-10.27),(1.809*k,6.55,-10.27),
              (1.675*k,7.24,-10.27),(1.216*k,7.91,-10.27),(.79*k,8.21,-10.27)],
             [.138,.088,.123,.106,.11,.097],sand,n=8)

    # Light limestone floor with a restrained brass and basalt inlay.
    box((0.,-.102,0.),(12.39,.2,21.3),'bfb19b')
    for i in range(-7,8):
        box((i*.775,.0,0.),(.011,.003,21.13),'8f826d')
    for i in range(-10,11):
        box((0.,0.,i*1.05),(12.1,.003,.009),'887d6f')
    for sign in (-1,1):
        box((sign*1.4,.001,0.),(.096,.004,21.),'685c50')
        box((sign*1.4,.004,0.),(.028,.004,21.),brass)
        for i in range(-16,17):
            z = i*.66
            x = 1.4*sign
            face('*cfaa6b',(x-.09,.008,z),(x,.008,z+.16),(x+.09,.008,z),(x,.008,z-.16))
    for z in bays[1:]:
        for r, w, col in [(.757,.026,brass),(.823,.014,'695d51'),(.327,.020,sand)]:
            between(loop(0,.005,z,r,48),loop(0,.005,z,r-w,48),col)
        for i in range(16):
            a = i*tau/16.
            x, y = cos(a), sin(a)
            t = .709 if i%2==0 else .49
            face('776e5d' if i%2==0 else brass,(0,.006,z),
                 (.212*x-.036*y,.006,z+.212*y+.036*x),(t*x,.006,z+t*y),
                 (.212*x+.036*y,.006,z+.212*y-.036*x))

    # Narrow pews and the passage between them establish a human scale.
    for k in (-1,1):
        for i in range(25):
            z=-5.98+i*.54
            for j in range(2):
                x=k*(1.329+1.83*j)
                w=1.048+.05*j
                box((x,.129,z),(w,.024,.122),'^85624a')
                box((x,.212,z+.054),(w,.120,.018),'^846047')
                box((x,.277,z+.054),(w+.012,.016,.032),'^b48a5f')
                for q in (-1,1):
                    box((x+w*.44*q,.068,z),(.029,.136,.126),'^634330')
                    box((x+w*.44*q,.172,z+.058),(.026,.184,.034),'^785842')
                    box((x+w*.44*q,.178,z-.015),(.028,.024,.154),'^a37953')
    # A suspended, seven-sided baldachin. Small individual pendant lamps
    # establish the scale of the altar against the immensity of the vault.
    az = -8.15
    for j in range(4):
        box((0.,j*.072+.035,az),(3.48-.19*j,.074,2.81-.192*j),chalk)
    box((0.,.462,az),(1.23,.372,.536),sand)
    box((0.,.694,az),(1.68,.10,.688),ivory)
    box((0.,.644,az),(1.65,.025,.671),gold)
    top = (0.,4.20,az)
    for i in range(7):
        a = i*tau/7+pi/2
        b = a+tau/7
        def tip(t,r,y):
            return (r*cos(t),y,az+r*sin(t))
        p, q = tip(a,1.26,3.36),tip(b,1.26,3.36)
        face('*d4a044',top,p,q)
        face('+ffc15e',p,q,tip(b,1.26,3.224),tip(a,1.26,3.224))
        tube([p,top],.029,gold,n=6)
        tube([p,q],.022,gold,n=6)
        tube([p,tip(a,.78,11.78)],.006,brass,n=5)
        for j in range(7):
            f = (j+.5)/7
            x, z = (1-f)*p[0]+f*q[0],(1-f)*p[2]+f*q[2]
            y = 3.145-.12*sin(pi*f)
            tube([(x,3.26,z),(x,y,z)],.008,brass,n=4)
            ball((x,y,z),(.046,.068,.046),'+ffe09a',n=6)
    tube([(0.,4.206,az),(0.,2.61,az)],.013,gold,n=5)
    box((0.,2.17,az),(.065,1.23,.066),brass)
    box((0.,2.42,az),(.853,.067,.066),brass)
    # Clerestory fan: short secondary ribs lead sunlight away from the bosses.
    for z in bays:
        for k in range(8):
            theta=k*pi/4+pi/8
            cx,cz=1.50*cos(theta),z+1.50*sin(theta)
            first=None
            for r,y,col in [(.303,11.00,ivory),(.267,10.94,sand),(.221,10.936,chalk),(.20,10.956,umber),(.155,11.06,ivory),(.111,11.116,'+ffefc1')]:
                rr=[(cx+r*(1+.14*cos(6*t))*cos(t),y,cz+r*(1+.14*cos(6*t))*sin(t)) for t in [k*tau/24 for k in range(24)]]
                if first:between(first,rr,col)
                first=rr
            for i in range(24):
                face('+fff2cc',first[i-1],first[i],(cx,11.11,cz))
    for mat,(vertices,faces) in sheets.items():
        mesh(vertices,faces,mat,smooth=False)
