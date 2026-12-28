"""At the workshop. A cutaway of Colònia Güell's porch.

The plaster is a study of the lean of the supports and the curved vaults.
The geometry, including the soffits and the thin cut edges, is solid.
"""
from math import sin, cos, pi
import numpy as np
import geom as g
CAST='~f5efe3'
CUT='~efe8da'
EDGE='~fffaf0'


def _loft(p,c,smooth=True,cap=True):
    k,n,_=p.shape
    g.mesh(p.reshape(-1,3),g.sides(k,n,cap),c,smooth)


def _outline(a,b,bevel):
    r=bevel
    return np.array([[a-r,b],[-a+r,b],[-a,b-r],[-a,-b+r],[-a+r,-b],
                     [a-r,-b],[a,-b+r],[a,b-r]])


def _plate(x,z,h,w,d,thick,c,r=.011):
    ring=_outline(w/2,d/2,r*1.2)
    p=np.zeros((4,8,3))
    p[:, :, 1]=np.array([0,r,thick-r,thick])[:,None]
    p[:,:,[0,2]]=ring[None,:,:]-np.array([r,0.,0.,r])[:,None,None]*np.sign(ring)
    _loft(p+[x,h,z],c,False)


def _column(a,b,scale,j):
    # Each inclined basalt pier is cut along slightly different planes.
    t=np.arange(12)*pi/6+.54*j
    h=np.array([0,.016,.049,.092,.135,.18,.41,.66,.78,.81,.835,.86,.92,.967,1.])
    w=np.array([.144,.155,.153,.121,.105,.097,.089,.083,.083,.091,.108,.112,.126,.161,.162])
    axis=a+(b-a)*h[:,None]
    theta=t[None,:]+.28*h[:,None]
    w=w[:,None]*scale*(1.+.068*np.sin(5*t+3*h[:,None]+j)+.032*np.cos(3*t+j))
    rings=axis[:,None,:]+np.stack([w*np.cos(theta),w*0,.918*w*np.sin(theta)],-1)
    _loft(rings,CAST,False)
    g.tube(np.vstack([rings[11],rings[11,0]]),.0052,EDGE,6)
    for i in (1,4,6):
        p=rings[4:8,i]+.0022*np.array([cos(t[i]),0,sin(t[i])])
        g.tube(p,[.001,.0028,.0027,.001],CUT,4)


def _band(path,width,rise,c,bevel=.004):
    # Closed arch rib with a narrow bevel on all four arrises.
    axis=g.unit(np.gradient(path,axis=0))
    side=g.unit(np.cross((path[-1]-path[0]),[0,1,0]))
    n=g.unit(np.cross(side,axis))
    profile=_outline(width,rise,bevel)
    _loft(path[:,None,:]+side*profile[None,:,0:1]+n[:,None,:]*profile[None,:,1:],c)


def _span(a,b,peak,n=29):
    # A pointed catenary with short curved haunches.
    t=(1.-np.cos(np.linspace(0.,pi,n)))*.5
    lift=(4.*t*(1.-t))**.68*(1.-.23*abs(2*t-1.))
    return a+(b-a)*t[:,None]+(peak-(a[1]+b[1])*.5)*lift[:,None]*[0,1,0]


def _vault(a,b,c,d,front,rear):
    near=_span(a,b,front)
    far=_span(c,d,rear)
    t=np.linspace(0.,1.,15)
    # The transverse arches peak between bays, not only at the facade.
    # The saddle surfaces reach the same high point along a shared edge.
    p=near[None,:,:]+(far-near)[None,:,:]*t[:,None,None]
    lift=(4*t*(1-t))**.72
    lateral=(np.cos(np.linspace(0,pi,len(near)))**2)
    p[:,:,1]+=lift[:,None]*(.177+.34*lateral[None,:])
    edge=np.vstack([p[0,:],p[1:,-1],p[-1,-2::-1],p[-2:0:-1,0]])
    _loft(np.stack([edge,edge+[0,.104,0]]),CUT,False,False)
    i=np.arange(len(t)*len(near)).reshape(len(t),-1)[:-1,:-1].ravel()
    n=len(near)
    f=np.vstack([np.c_[i,i+1,i+n],np.c_[i+1,i+n+1,i+n]])
    for lift,c in [(0,CUT),(.104,CAST)]:
        g.mesh(p.reshape(-1,3)+[0,lift,0],f,c,True)
    _band(near+[0,.036,0],.076,.115,CAST,.012)
    _band(near+[0,.127,.043],.046,.023,EDGE)
    _band(far,.071,.085,CUT)
    _band(p[:,0,:],.057,.072,CAST)
    _band(p[:,-1,:],.057,.072,CAST)
    for i in range(2,28,2):
        # Fine radial cut marks carried across the exposed roof thickness.
        a,b=near[i],near[i+1]-near[i-1]
        v=g.unit(np.cross([0,0,1],b))
        y=g.unit(np.cross(near[-1]-near[0],[0,1,0]))
        g.tube([a+.076*y+[0,.036,0]+h*v for h in (-.064,.054)],.002,'~cabead',4)
        g.tube(p[:,i,:]+[0,.1035,0],.0032,EDGE,4)
    for j in [4,10]:
        g.tube(p[j]+[0,.105,0],.0031,EDGE,5)


def _belfry():
    # Three through-openings in a little stepped bell wall. Cut through
    # to the light, with turned bells modelled in white like the casting.
    # Deep bearing ribs follow the plaster vault, down to real springing points.
    for j in (-1,1):
        g.tube([(j*.512,1.11,-.790),(j*.50,1.465,-.812),(j*.497,1.777,-.82)],[.092,.074,.056],CAST,10)
        _plate(j*.409,-.82,1.628,.273,.146,.116,CAST)
    _plate(0.,-.82,1.68,1.092,.155,.095,CAST)
    _plate(0.,-.82,1.755,1.162,.179,.034,EDGE)
    for i,(x,w,h) in enumerate([(-.374,.268,2.087),(0.,.342,2.29),(.374,.268,2.087)]):
        z=-.82
        for side in (-1,1):
            _plate(x+side*w*.50,z,1.71,.069,.112,h-1.79,CAST,.007)
        a=np.array([x-w*.5,h-.12,z])
        b=np.array([x+w*.5,h-.12,z])
        p=_span(a,b,h,15)
        _band(p,.061,.034,CAST)
        _band(p+[0,.039,0],.071,.012,EDGE)
        k=1.3 if i==1 else .96
        lim=h-.038
        g.tube([[x,lim,z],[x,lim-.064*k,z]],.011,CUT,6)
        y=np.array([0,.014,.032,.08,.096,.101,.112])*k
        r=np.array([.022,.038,.041,.047,.057,.064,.063])*k
        t=np.arange(14)*pi/7
        _loft(np.stack([x+r[:,None]*np.cos(t),lim-.053*k-y[:,None]+t*0,
                        z+r[:,None]*np.sin(t)],-1),CUT)
        g.ball([x,lim-.173*k,z],.015*k,CAST,8)
    for s in (-1,1):
        g.tube([[s*.201,2.21,-.82],[s*.226,2.144,-.82],[s*.295,2.085,-.82]],
               [.036,.034,.028],CAST,7)


def _study():
    # Ebonised pearwood base with polished chamfers. Leave enough exposed
    # dark wood around the cast to see the fingers pick up its edge.
    _plate(0,0,.003,4.8,2.65,.117,'^2e2c28',.018)
    _plate(0,0,.014,4.807,2.655,.015,'^443a2e',.004)
    _plate(0,0,.105,4.802,2.65,.009,'^3d3930',.0028)
    # Two stepped, curved cuts in the gypsum ground.
    boundary=np.array([[-2.13,-.65],[-1.61,-1.12],[-.92,-1.16],[.8,-1.16],
                       [1.67,-1.1],[2.115,-.56],[2.115,.57],[1.41,.94],
                       [.96,1.103],[.69,1.142],[-.6,1.142],[-1.34,.99],
                       [-1.92,.73],[-2.13,.53]])
    for y,k,h in [(.12,1.,.035),(.155,.99,.048)]:
        p=np.empty((4,len(boundary),3))
        p[:,:,[0,2]]=boundary[None,:,:]*np.array([k-.003,k,k,k-.003])[:,None,None]
        p[:,:,1]=np.array([y,y+.005,y+h-.005,y+h])[:,None]
        _loft(p,CUT if y<.15 else CAST,False)
    # Open stair curving across the entrance to the lower church.
    for j in range(7):
        a=np.linspace(-.92,.38,15)
        r=1.184-.064*j
        p=np.stack([.05+r*np.sin(a),a*0+.158+.027*j,.04+r*np.cos(a)],-1)
        q=p.copy()
        q[:,[0,2]]-=.091*np.c_[np.sin(a),np.cos(a)]
        _loft(np.stack([p-[0,.047,0],p,q,q-[0,.047,0]],axis=1),EDGE,False)
    _plate(.0,-.21,.202,1.09,1.735,.116,CUT,.021)
    front=np.array([[-1.882,.203,.412],[-.71,.203,.964],[.765,.203,.988],[1.903,.203,.408]])
    back=np.array([[-1.65,.203,-.81],[-.628,.202,-.778],[.595,.202,-.799],[1.688,.203,-.78]])
    first=np.array([[-1.568,.807,.26],[-.534,1.038,.72],[.532,1.094,.721],[1.57,.842,.276]])
    last=np.array([[-1.42,1.043,-.69],[-.51,1.134,-.73],[.47,1.137,-.72],[1.43,.97,-.663]])
    for j,(foot,head) in enumerate(zip(np.vstack((front,back)),np.vstack((first,last)))):
        _column(foot,head,1. if j<4 else 1.12,j)
    for i in range(3):
        _vault(first[i],first[i+1],last[i],last[i+1],
               [1.40,1.596,1.41][i],[1.526,1.779,1.474][i])
    _belfry()
