#include <metal_stdlib>
#include <metal_raytracing>
using namespace metal;
using namespace raytracing;
struct Vertex{packed_float3 p,n;packed_float4 attr;};
struct Frame{float4 eye,aim,aux,style,sun;int4 dims;};
constant float PI=3.14159265359;
constexpr sampler samp(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear);
float sq(float x){return x*x;}
float ga(float x){return exp(-x*x);}
float3 sq3(float3 x){return x*x;}
float rnd(uint i){i^=i>>16;i*=0x7feb352du;i^=i>>15;i*=0x846ca68bu;i^=i>>16;return i*(1./4294967296.);}
float hash(float3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float noise(float3 p){float3 i=floor(p),u=fract(p);u=u*u*(3.-2.*u);return mix(mix(mix(hash(i),hash(i+float3(1,0,0)),u.x),mix(hash(i+float3(0,1,0)),hash(i+float3(1,1,0)),u.x),u.y),mix(mix(hash(i+float3(0,0,1)),hash(i+float3(1,0,1)),u.x),mix(hash(i+float3(0,1,1)),hash(i+1),u.x),u.y),u.z);}
kernel void bake(constant Frame& f,device Vertex *v,device float *ao,primitive_acceleration_structure world,uint2 id[[thread_position_in_grid]]){
 uint i=id.x+256*id.y;if(i>=uint(f.dims.x))return;
 float3 p=v[i].p,n=normalize(float3(v[i].n));if(!isfinite(n.x)){ao[i]=1;return;}
 float3 a=normalize(cross(n,abs(n.x)<.9?float3(1,0,0):float3(0,1,0))),b=cross(n,a);
 intersector<triangle_data> test;test.assume_geometry_type(geometry_type::triangle);test.accept_any_intersection(true);
 float accum=0;float da=2*PI*rnd(i);
 for(int j=0;j<28;j++){
  float u=(j+.5)/28.,ang=j*2.399963+da;
  float3 d=a*cos(ang)+b*sin(ang);d=d*sqrt(u)+n*sqrt(1-u);
  auto h=test.intersect(ray(p+.0015*n,d,.0004,.32),world);accum+=h.type==intersection_type::none?1.:.08;
 }
 ao[i]=accum/28.;
}
float3 paper(float2 uv,float t){
 // A diffuse sheet. Keep the edge white point fixed when camera exposure changes.
 float2 q=uv-float2(-.23,.12);
 float falloff=1.-.128*dot(q,q);
 float tooth=noise(float3(uv*4.5,4.2))+.44*noise(float3(uv*19.1,21.7));
 return float3(1.934,1.585,1.156)*falloff*(.97+.04*tooth);
}
// Direct sunlight is filtered by the first optical surface met by a ray.
// Indirect colour on nearby stone is an approximation of the two window banks.
float3 solar(float t){
 float u=smoothstep(87.52,94.76,t);
 return normalize(float3(1.,.62-.42*u,-.695+1.39*u));
}
float3 filtered(float3 p,float3 dir,primitive_acceleration_structure world,device Vertex* vv,device uint* tri){
 intersector<triangle_data> look;look.assume_geometry_type(geometry_type::triangle);
 auto h=look.intersect(ray(p,dir,.003,24.),world);
 if(h.type==intersection_type::none)return 0.;
 float4 glass=float4(vv[tri[h.primitive_id*3]].attr);
 if(abs(glass.w-2.)>.05)return 0.;
 return pow(max(.001,glass.rgb),float3(1.92));
}
float3 gasPos(int i){
 float a=float(i)*PI/3.;
 return float3(.77*sin(a),3.02+((i%2==0)?.06:-.06),.77*cos(a));
}
float flame(int i,float t){
 float delay=i==0?0.:.115+.064*float(i);
 float elapsed=t-3.37-delay;
 float gas=smoothstep(.0,.285,elapsed);
 return gas*(.96+.048*sin(16.*t+3.*i)+.021*cos(35.*t-i*.4))+.26*ga((elapsed-.27)*9.);
}
kernel void trace(constant Frame& f,device Vertex* vv,device uint* tri,device float* occ,primitive_acceleration_structure world,texture2d<float> albedo,texture2d<float,access::write> raw,texture2d<float> normals,texture2d<float> orm,texture2d<float,access::write> drawing,uint2 id[[thread_position_in_grid]]){
 float2 wh=float2(f.dims.xy),uv=(float2(id)+.5-wh*.5)/wh.y;uv.y=-uv.y;
 int spp=f.dims.z,kind=int(f.aux.w);
 float t=f.aux.x,roll=f.aux.y,ap=f.aux.z,focus=f.aim.w,exposure=f.style.x;
 if(kind==8){exposure=.56;}
 float3 eye=f.eye.xyz,front=normalize(f.aim.xyz-eye),right=normalize(cross(front,float3(0,1,0))),up=cross(right,front);
 float3 U=cos(roll)*right+sin(roll)*up,W=-sin(roll)*right+cos(roll)*up;
 float3 light=normalize(f.sun.xyz);
 bool interior=(kind==2||kind==3||kind==5);
 float3 sheet=paper(uv,t);
 if(kind==8)sheet=float3(1.145,1.116,1.095)*(1.065-.44*dot(uv+float2(.075,0),uv+float2(.075,0)));
 float3 bg=interior?float3(.126,.112,.085):sheet/(exposure*(kind==1||kind==4?.67:1.));
 float reveal=kind==4?1.:0.;
 if(kind==4)bg=mix(bg,float3(.009,.007,.006),reveal);
 if(kind==1)bg=float3(.008,.018,.041)+float3(.017,.023,.037)*ga((uv.y+.25)*3.);
 if(kind>=9)bg=float3(.044,.031,.024);
 float4 etched=0.;
 uint seed=id.x+id.y*uint(f.dims.x);float shift=rnd(seed*3+7),phase=6.283*rnd(seed*5+11);
 intersector<triangle_data> query;query.assume_geometry_type(geometry_type::triangle);
 intersector<triangle_data> shade;shade.assume_geometry_type(geometry_type::triangle);shade.accept_any_intersection(true);
 float3 total=0;float dep=0;
 for(int j=0;j<spp;j++){
  float k=(float(j)+shift)/spp,an=j*2.399963+phase;
  float2 offset=(float2(k,fract(float(j)*.618034+rnd(seed+911)))-.5)/wh.y;
  float2 q=uv+offset;
  float3 lens=ap*sqrt(fract(k+.48))*(U*cos(an)+W*sin(an));
  float3 o=eye+lens,d=normalize(front+(q.x*U+q.y*W)*f.eye.w-lens/focus);
  auto hit=query.intersect(ray(o,d,.004,70.),world);
  // The polished horizontal glass returns a second view through the same cords.
  bool reflected=false;
  if(kind==12 && d.y<-.0001){
   float h=-o.y/d.y;
   float3 q=o+d*h;
   if(h>0. && abs(q.x)<3.12 && abs(q.z)<2.15 && (hit.type==intersection_type::none || h<hit.distance)){
    o.y=-o.y;d.y=-d.y;
    hit=query.intersect(ray(o,d,h+.001,70.),world);
    reflected=true;
   }
  }
  bool has=hit.type!=intersection_type::none;
  float dist=has?hit.distance:90.;
  float plane=kind==8&&d.y<-.0001?(-.009-o.y)/d.y:(kind==0||kind==1||kind==6||kind==7)&&d.y<-.0001&&o.y>-.17?(-.17-o.y)/d.y:100.;
  bool floorhit=plane<dist;if(floorhit)dist=plane;
  float3 col=bg;
  if(has||floorhit){
   float3 p=o+d*dist;float3 n=float3(0,1,0),base=float3(.023,.033,.032);float ao=1.,rough=.74,metal=0.;int m=0;float3 geometric=n;
   float z=length(p.xz);
   if(!floorhit){
    uint a=hit.primitive_id*3;uint i=tri[a],l=tri[a+1],h=tri[a+2];
    float2 bc=hit.triangle_barycentric_coord;float u=1-bc.x-bc.y;
    Vertex A=vv[i],B=vv[l],C=vv[h];
    n=normalize(float3(A.n)*u+float3(B.n)*bc.x+float3(C.n)*bc.y);
    if(!isfinite(n.x))n=float3(0,1,0);
    if(dot(n,d)>0)n=-n;
    float4 mat=float4(A.attr)*u+float4(B.attr)*bc.x+float4(C.attr)*bc.y;
    m=int(mat.w+.5);base=pow(max(mat.rgb,0.),float3(2.2));
    ao=clamp(occ[i]*u+occ[l]*bc.x+occ[h]*bc.y,.04,1.);
    geometric=n;
    if(m==3){
     float3 dp1=float3(B.p)-float3(A.p),dp2=float3(C.p)-float3(A.p);
     float2 duv1=float4(B.attr).xy-float4(A.attr).xy,duv2=float4(C.attr).xy-float4(A.attr).xy;
     float det=duv1.x*duv2.y-duv1.y*duv2.x;
     float factor=sqrt(abs(det)/max(1.e-11,length(cross(dp1,dp2))));
     float footprint=dist*f.eye.w*float(albedo.get_width())/wh.y;
     float lod=clamp(log2(max(.1,footprint*factor))-.77,0.,4.);
     float2 uv0=mat.xy;
     float3 alb=albedo.sample(samp,uv0,level(lod)).rgb;
     float3 detail=normals.sample(samp,uv0,level(lod)).rgb*2.-1.;
     float3 pack=orm.sample(samp,uv0,level(lod)).rgb;
     if(abs(det)>1.e-12){
      float3 tangent=(dp1*duv2.y-dp2*duv1.y)*sign(det);
      tangent=normalize(tangent-n*dot(n,tangent));
      float3 binormal=cross(n,tangent);
      binormal*=sign(dot(binormal,(dp2*duv1.x-dp1*duv2.x)*sign(det)));
      float3 bumped=normalize(n*max(detail.z,.47)+.89*(tangent*detail.x+binormal*detail.y));
      if(isfinite(bumped.x))n=bumped;
     }
     rough=clamp(pack.y,.36,.985);metal=clamp(pack.z,0.,.84);ao*=pack.x;
     base=pow(max(.001,alb),float3(.97));
     base=max(.001,mix(float3(dot(base,float3(.26,.61,.13))),base,1.12));
    }
    if(m==4&&kind==13){
      float chisel=noise(p*float3(41.,210.,28.)+.54*noise(p*70.));
      float calcite=hash(floor(p*431.));
      base*=.79+.115*chisel+.115*calcite+.072*noise(p*18.);
      n=normalize(n+.072*float3(calcite-.5,chisel-.5,noise(p*78.)-.5));
    }else if(m==4){
     float2 g=abs(fract(p.xz*1.8)-.5);
     base*=.93+.085*noise(p*9);
     base+=.09*float3(1,.8,.5)*step(min(g.x,g.y),.003);
    }
   }else{
    base*=.48+.45*noise(p*2.)+.16*noise(p*48.);
    base+=.035*float3(.8,.7,.4)*step(abs(fract(z*1.25)-.5),.0018);
    ao=smoothstep(-.05,.55,z-f.sun.w);
   }
   if(m==6){
     float fiber=p.x+.64*p.y+.021*sin(3.*p.z+2.*p.x);
     float grain=noise(float3(1.5*fiber,81.*(p.z+.013*sin(4.*fiber)),14.*(p.y-.82*p.x)));
     float rings=.5+.5*sin(235.*(p.z+.019*sin(fiber*6.)+.002*sin(31.*fiber))+grain*9.);
     base*=.65+.47*grain+.21*rings;rough=.61;
   }else if(!floorhit&&(m==0||m==4||m==5)){
     float coarse=noise(p*4.62); float fine=noise(p*74.8);
     base*=(.74+.27*coarse+.24*fine);
     n=normalize(n+.027*float3(fine-.5,coarse-.5,hash(floor(p*119.))-.5));
   }
   if(kind==10&&m==1){
    // Grazing file marks on the forged spanner. Ring grooves run around
    // the through bolt, independent of the movement of the camera.
    float h=length(p.xy-float2(0.,1.55));
    float speck=hash(floor(p*1147.))-.5;
    float pit=noise(p*121.);
    float lathe=noise(float3(h*611.,p.z*110.,h*158.))-.5;
    float patina=.71+.44*pit+.147*speck+lathe*.27;
    base*=patina;
    base=mix(base,base*float3(1.03,.74,.58),.6*smoothstep(.66,.88,pit));
    n=normalize(n+float3(.037*speck,.067*lathe,.046*(pit-.5)));
   }
   if(kind==10&&m==6){
    float grain=p.y-1.55-.30*p.x+.129*p.x*p.x;
    float knot=ga((p.x-.69)*6.)*ga((grain+.09)*26.);
    float fiber=grain+.008*sin(p.x*4.7+grain*8.)+.027*knot;
    float fine=noise(float3(p.x*15.,fiber*659.,p.z*288.));
    float late=noise(float3(p.x*5.,fiber*249.,p.z*123.));
    base*=.634+.37*fine+.33*late;
    n=normalize(n+float3(.007,.037,-.029)*(fine-.5));
   }
   if(kind==1&&z<1.55&&p.y>.25)etched+=float4(n,1.+.13*m);
   float3 r=reflect(d,n);float nd=saturate(dot(n,light));
   float sh=1.;
   float3 sunColor=float3(1.,.878,.739);
   float3 mainDir=light;
   float spread=floorhit?.205:(kind==8?.163:.098);
   if(kind==9||kind==10||kind==13)spread=.137;
   if(interior){
    if(kind==5){
     mainDir=solar(t);
     spread=.016;
    }else{
     mainDir=normalize(float3(-1.,kind==2?.49:.44,kind==2?.28+.08*(t-8.):-.48+.092*(t-25.)));
     spread=.020;
    }
    nd=saturate(dot(n,mainDir));
   }
   if(nd>.0001&&m!=2){
    float3 jl=normalize(mainDir+spread*sqrt(k)*float3(cos(an),sin(an),cos(an+1.95)));
    float3 org=p+geometric*.0027;
    if(!interior){
     auto block=shade.intersect(ray(org,jl,.0007,16.),world);
     sh=block.type==intersection_type::none?1.:0.;
    }else{
     auto aperture=query.intersect(ray(org,jl,.0009,26.),world);
     sh=aperture.type==intersection_type::none?.54:0.;
     if(aperture.type!=intersection_type::none){
      float4 filter=float4(vv[tri[aperture.primitive_id*3]].attr);
      if(abs(filter.w-2.)<.05){
       sh=1.;
       sunColor=pow(max(.001,filter.rgb),float3(1.88));
      }
     }
    }
   }
   float grain=hash(floor(p*492));float satin=.958+.084*grain;
   float fres=pow(1.-saturate(dot(-d,n)),4.);
   float3 ambient=mix(float3(.27,.238,.207),float3(.523,.662,.86),n.y*.5+.5);
   float3 sunlight=sunColor*(kind==8?1.52:2.02);
   float3 kicker=normalize(-.74*right-.84*front+float3(0,.45,0));
   float rim=pow(saturate(dot(n,kicker)),3.);
   float3 soft=float3(.88,.94,1.)*rim*.93+float3(.33,.35,.395)*saturate(dot(n,normalize(-front+right*.65)));
   if(kind==2||kind==3){
    float nearWindow=sq(max(0.,abs(p.x)/(kind==2?3.1:1.7)));
    float side=.33+.58*abs(n.x)+.37*nearWindow;
    ambient=mix(float3(.38,.241,.15),float3(.153,.203,.29),.5+.5*n.y);
    soft=side*float3(.39,.50,.64)*(.28+.72*abs(n.x))+.102;
    ambient+=kind==2?float3(.09,.08,.07):float3(.27,.24,.195);
    sunlight=5.95*sunColor;
   }
   if(kind==5){
    float morning=smoothstep(87.1,95.1,t);
    float upper=smoothstep(5.8,10.86,p.y);
    float split=smoothstep(-4.5,4.5,p.x+.72*sin(.86*p.z));
    float3 sky=float3(.77,.834,.91);
    float3 church=mix(float3(.32,.38,.435),float3(.966,.975,1.),upper);
    float3 lamp=mix(float3(.065,.43,1.),float3(1.,.291,.053),split);
    float vertical=.54+.38*sin(.74*p.z+.195*p.y+1.)+.08*sin(4.9*p.z);
    float3 window=mix(float3(.045,.324,.91),float3(.078,.67,.58),vertical)*max(0.,.24-.76*n.x)*(1.-split*.88);
    window+=mix(float3(1.,.49,.13),float3(1.,.118,.038),vertical)*max(0.,.22+.78*n.x)*(.19+.81*split);
    float back=pow(saturate(-n.z),2.)*smoothstep(2.,10.,-p.z);
    float cap=pow(saturate(n.y),2.)*.6;
    float windowLine=.38+.48*smoothstep(3.1,5.96,abs(p.x));
    ambient=church*(.255+.15*n.y)+float3(.078,.059,.042);
    soft=(window*windowLine*(1.35+.65*morning)+.065*lamp)*(1.-upper*.8)+sky*(.072+cap+.34*upper*abs(n.x))+.28*back*float3(1.,.76,.42);
    float skySpot=ga(length(float2(p.x,fract(p.z/4.2+.5)*4.2-2.1))/.98);
    soft+=float3(.8,.86,1.)*skySpot*(.10+.36*upper);
    float evening=smoothstep(88.,92.3,t);
    sunlight=(3.15+9.05*evening)*sunColor;
    if(m!=2){
     float3 east=normalize(float3(-1.,.305+.24*evening,.177-.49*morning));
     float3 key=filtered(p+geometric*.0027,east,world,vv,tri);
     soft+=(1.-evening)*key*(.08+4.5*saturate(dot(east,n)));
    }
    ambient+=upper*float3(.18,.19,.23)+float3(.035,.037,.036);
    soft+=pow(saturate(n.y*.55+.43),3.)*float3(.09,.15,.19);
    if(m!=2&&m!=1&&!floorhit){
     float stone=noise(p*float3(8.,24.,8.))+.54*noise(p*92.)+.28*noise(p*230.);
     base*=.764+.260*stone;
     base=mix(base,float3(dot(base,float3(.24,.69,.07))),.35);
    }
   }
   if(kind>=9){
    float3 wash=float3(.385,.495,.635)*(.6+.4*n.y);
    ambient=wash*.79+float3(.17,.116,.07)*saturate(-n.y);
    soft=float3(1.,.63,.31)*(.13+.19*rim);
    sunlight=float3(1.,.773,.524)*(kind==9?1.93:2.59);
    if(kind==9&&m==0){base*=.935+.13*hash(floor(p*690.));}
   }
   // Side light cut by the shop window. Project the opening on the set,
   // so the fingers, the drawing and the table respond in the same space.
   float shopPool=1.;
   if(kind==9 || kind==10 || kind==13){
    float3 contact=p-mainDir*(p.y/max(.21,mainDir.y));
    float slit=contact.x+.42*contact.z;
    float edge=0.;
    if(kind==9){
     float narrow=contact.z-.128*contact.x+1.47;
     shopPool=exp(-.20*sq(slit+.72)-1.17*sq(narrow));
     edge=.17*ga((narrow-.82)*5.);
    }else if(kind==10){
     float3 facePt=p-mainDir*(p.z/max(.35,mainDir.z));
     float edgeX=facePt.x+.57*(facePt.y-1.45)-.105;
     shopPool=ga(edgeX*2.71)*ga((facePt.y-1.42)*1.53)*ga((p.z-.065)*1.75);
     edge=.086*ga((edgeX+.485)*18.);
    }else{
     // Grazing light down the stone ribs and the right-hand springing.
     float cast=p.x+.49*p.z-.32*p.y;
     shopPool=ga((cast-.48)*.562)*ga((p.z+.31)*.526);
     edge=.145*ga((slit-2.19)*3.41)*ga(p.z*.72);
    }
    float pass=.047+.89*shopPool+edge;
    ambient=float3(.195,.223,.265)*(.12+.54*shopPool)*(.68+.32*n.y);
    soft=float3(.93,.619,.346)*(.029+.15*rim+.034*saturate(-n.y))*(.32+.68*shopPool);
    sunlight=float3(1.,.78,.525)*pass*(kind==9?1.45:kind==10?2.43:2.2);
    if(kind==13&&m==4){
     ambient+=float3(.125,.146,.17)*(.5+.5*n.y);
     soft+=float3(.216,.209,.188)*rim;
    }
    if(kind==13&&m==6&&p.y<.05)base*=.93+.15*noise(p*float3(3.,15.,138.));
   }
   if(kind==12){
    float spot=ga((p.z+.48)*.34)*ga((p.y-2.1)*.38);
    ambient=float3(.26,.245,.226)*(.5+.5*spot);
    sunlight=float3(2.23,1.76,1.18);
    soft=(float3(.98,.69,.41)*(.66+.34*rim)+float3(1.24,1.07,.84)*rim)*(.16+.84*spot);
    if(m==0&&p.y>0.&&p.y<4.09&&abs(p.x)<2.87&&abs(p.z)<1.91)base*=.73;
    if(m==5)soft+=float3(.32,.24,.13);
   }
   float3 lit=(ambient+soft)*(.045+.955*pow(ao,1.38))+sunlight*nd*sh*(.35+.65*ao);
   float3 spec=pow(saturate(dot(r,light)),m==1?70.:38.)*sunlight*sh;
   float3 strip=float3(.55,.86,1.2)*ga((r.x-.66)*9.)*smoothstep(-.2,.33,r.y)+float3(1,.63,.27)*ga((r.x+.42)*6.)*smoothstep(.01,.33,r.y);
   col=base*lit*satin+(.024+.14*fres)*(spec+strip)*ao;
   if(m==3){
    float3 H=normalize(mainDir-d);
    float ndh=saturate(dot(n,H)),ndv=max(.045,dot(n,-d)),vdh=saturate(dot(-d,H));
    float a2=sq(sq(rough));float normD=a2/(PI*sq(ndh*ndh*(a2-1.)+1.));
    float kin=sq(rough+1.)*.125;
    float vis=.25/((ndv*(1.-kin)+kin)*(nd*(1.-kin)+kin));
    float3 F=mix(float3(.035),base,metal); F+=(1.-F)*pow(1.-vdh,5.);
    col=base*lit*(1.-.7*metal)+F*(nd*sh*sunlight*min(8.,normD*vis)+(.12+.36*fres)*ao*strip*(1.-.84*rough));
   }
   if(m==1)col=base*(lit*.68+(strip*2.1+spec*1.65+fres*.55)*(.25+.75*ao));
   if(kind==10&&m==1){
    float shophigh=ga((r.x+.18+.23*r.y)*8.7)*.87+ga((r.x-.31)*15.)*1.29;
    float sheen=shophigh*(.31+.69*ao)*(.32+.68*sh);
    col=col*.82+base*(.11+float3(.91,.94,1.)*sheen);
   }
   if(kind==5&&p.y<.02){
    float3 reflectSun=filtered(p+n*.004,normalize(r+.049*float3(cos(an),sin(an),cos(an*2.))*sqrt(k)),world,vv,tri);
    col+=reflectSun*(.21+.64*fres);
   }
   if(m==1&&t>=75.&&t<78.375){
    float sky=smoothstep(-.57,.21,r.y+.12*sin(r.x*5.));
    float3 window=mix(float3(.029,.024,.018),float3(.286,.429,.57),sky);
    col+=window*(.09+.31*fres+.10*sky);
   }
   if(m==2){
    float gas=1.;
    col=base*(kind==5?3.45:3.75)*(.96+.04*grain)*gas+base*lit*.084;
   }
   if(m==5)col=base*(lit*.75+.15);
   if(kind==1){
    float3 tungsten=float3(1.,.426,.089);
    if(z<1.55&&p.y>.25){
     int index=0;
     float3 diff=p-gasPos(0);
     float dd=dot(diff,diff);
     float3 bounce=0.,shine=0.;
     for(int w=0;w<6;w++){
      float3 dx=gasPos(w)-p;float distSq=dot(dx,dx);
      if(distSq<dd){dd=distSq;diff=-dx;index=w;}
      float3 point=normalize(dx);
      float power=flame(w,t);
      bounce+=tungsten*(power*(.07+.93*saturate(dot(n,point)))*.201/(.066+distSq));
      shine+=tungsten*(power*pow(saturate(dot(r,point)),25.)*1.35/(.37+distSq));
     }
     float3 moon=float3(.287,.482,.788)*(.28+.72*saturate(dot(n,normalize(float3(-.72,.53,-.61)))));
     float3 band=float3(.24,.46,.69)*ga((r.x+.56)*8.7)*(.25+.75*saturate(r.y+.31));
     float3 edge=float3(1.,.63,.29)*ga((r.x-.41)*11.)*.43;
     float3 glint=(band+edge+shine)*(.14+.86*ao);
     col=base*(moon*1.17+bounce)*ao*satin+glint*(m==1?.49:.126)+fres*moon*.21;
     if(m==2){
      float g=flame(index,t);
      float radial=length(diff.xz);
      float horizon=diff.y/max(.02,radial);
      float3 beam=normalize(gasPos(index)-o);
      float2 offset=float2(dot(diff,U),dot(diff,W));
      float x=offset.x+.0025*sin(23.*t+float(index))+.0015*sin(12.*t+7.*diff.y);
      float y=offset.y+.003;
      float flare=exp(-sq(abs(x)*18.)-sq((y+.019)*10.5));
      float wick=exp(-sq(x*62.)-sq((y+.013)*24.));
      float feather=.16+.75*(.3+.7*abs(dot(n,-beam)));
      float edgev=.036+.14*pow(saturate(1.-abs(dot(n,d))),2.);
      float3 litGlass=(float3(1.,.321,.049)*feather*(.51+1.26*ga(y*9.5))+
          float3(1.,.53,.16)*(flare*6.8)+float3(1.,.856,.53)*14.2*wick);
      litGlass*=.901+.1*noise(float3(diff*131.))+.05*grain;
      col=(moon*.11+glint*.68+float3(.073,.102,.137)*edgev)+litGlass*g;
     }
    }else{
     float pools=.48+.52*sq(cos(2.903*p.x+.5));
     col=base*(float3(.099,.139,.215)*(.4+.6*saturate(n.y))+.077*pools*float3(1.,.526,.223)*exp(-.6*p.y))*ao;
     if(m==2)col=pow(base,float3(1.26))*float3(.58,.489,.314)*(.9+.18*grain)*(1.-.90*smoothstep(.486,.612,uv.x+.5)*smoothstep(4.04,5.24,t));
     if(p.y<.03){
      col=base*(.09+.13*noise(p*23.))+.018*float3(.74,.76,.94);
      for(int w=0;w<6;w++){
       float3 delta=gasPos(w)-p;
       col+=tungsten*flame(w,t)*.035*(.008+pow(saturate(dot(r,normalize(delta))),31.))/(.21+.09*length(delta));
      }
     }
    }
   }
   if(kind==9||kind==13){
    if(m==1||m==7||m==8||m==9){
     float3 window=float3(1.,.918,.79)*(.083+.391*smoothstep(-.15,.15,r.y)+.732*ga((r.x+.43)*7.)+.59*ga((r.x-.76)*14.)+1.391*ga((r.y-.57)*22.));
     window*=.13+.87*ao;
     if(m==1)col=base*(.26*lit+window*(.44+.56*sh)+2.4*spec+fres*.62);
     if(m==7)col=base*.92*lit+(.031+.26*fres)*window+.08*spec;
     if(m==8)col*=.911+.128*noise(p*66.)+.068*grain;
     if(m==9)col=base*lit*.88+window*(.063+.12*fres)+.077*spec;
    }
    if(m==10||m==11){
     float wax=(m==11?.68:.14);
     float3 scattered=float3(1.,.715,.54)*(.137+.58*pow(saturate((dot(n,mainDir)+.44)/1.44),1.85))*(.45+.55*sh);
     float eta=pow(ao,.65);
     float3 dermis=lit*float3(.588,.592,.656)+(.45*ambient+scattered+.05)*eta;
     float pores=hash(floor(p*211.));
     float variation=.936+.076*noise(p*36.)+.06*pores;
     float3 sheen=(.81*pow(saturate(dot(r,light)),16.)*sh*sunlight+.33*strip)*(.3+.7*eta);
     col=base*dermis*variation+sheen*(.27+pores*.16)*(wax+.31*fres)+float3(.104,.046,.029)*fres*ao;
    }
   }
   if(kind==13&&m==4){
    // Bounce from the pale drawing and a long camera-side window.
    float side=saturate(dot(n,normalize(float3(.39,.17,.91))));
    float top=saturate(n.y*.5+.5);
    float relief=.87+.13*noise(p*124.);
    col+=base*float3(.91,.925,.99)*(.098+.148*side+.106*top)*(.59+.41*ao)*relief;
   }
   if(kind==9||kind==10||kind==13){
    // Mask the far window, not the blacks. Preserve one glint on the tool
    // and the silhouette at the skin edge, losing the sleeve in the room.

    if(m==10||m==11)col=col*(.121+.106*shopPool)+float3(.124,.064,.032)*rim*ao;
    else if(kind==10 && m==3){
     // A narrow skylight moving over the flanks of the spanner. The
     // leather retains its warm albedo, with the cuff in penumbra.
     float glint=ga((r.x+.10)*6.)+.68*ga((r.x-.31)*12.);
     float steel=smoothstep(.06,.72,metal+.3*step(p.x,.71));
     float lightfall=ga((p.x-.03)*1.19);
     float edge=.056+.19*lightfall;
     float3 room=float3(.84,.82,.78)*(.09+.36*glint);
     col=col*(.37+.62*shopPool)+base*ao*(edge+steel*room*(.38+.65*lightfall))
          +room*ao*(.025+.081*steel)*(1.-rough*.52);
     float leather=smoothstep(.67,.88,p.x);
     col*=mix(float3(.61,.58,.55),float3(1.58,1.38,1.14),leather);
     col+=leather*ao*(.18*base*float3(1.,.81,.65)+.037*rim*float3(.92,.67,.41));
    }
    else if(m==1)col*=.13+.67*shopPool;
    else if(m==2)col*=.17;
    else if(kind==10)col*=.36+.63*shopPool;
    else if(kind==13&&m!=4)col*=.54+.45*shopPool;
    if(kind==9&&m==0)col*=.75+.25*shopPool;
   }
   if(kind==12 && p.z < -4.7){
    float fall=ga((p.x+.59)*.221)*ga((p.y-2.46)*.52);
    col=float3(.010,.008,.006)*(.45+fall*1.57);
   }
   if(kind==4){
    col*=float3(.90,1.06,1.24);
    if(m==5||m==0)col=mix(col,(m==0?.95:.38)*float3(1.65,1.27,.76)*(.5+.5*ao),reveal);
    if(m==6||m==4)col*=1.-reveal*.80;
    if(m==1)col+=base*float3(.94,.6,.31)*ga((p.x-2.7*sin(t*1.53)+p.z*.52)*3.8);
    if(m==0||m==5)col=col*.69+.08*base;
    if((m==4||m==6)&&p.y>4.15)col=col*float3(.92,.84,.72)+base*float3(.50,.415,.352)*(.31+.69*ao);
   }
   if(floorhit){
    float rimDist=max(0.,z-f.sun.w-.022);
    float shadeWeight=(1.-sh)*.32*exp(-.37*rimDist);
    float grounding=.62*exp(-rimDist*9.3)+.19*exp(-rimDist*1.86);
    col=bg*max(.055,1.-(grounding+shadeWeight)*float3(1.,.95,.86));
    if(kind==8){
     float3 bounce=normalize(float3(sqrt(k)*cos(an),sqrt(1.-k),sqrt(k)*sin(an)));
     auto detail=shade.intersect(ray(p,bounce,.001,.64),world);
     float nearObject=detail.type==intersection_type::none?0.:1.;
     col=bg*(1.-.39*(1.-sh)*exp(-.065*z*z))*(1.-.90*nearObject);
    }
   }
   float fog=kind==5?.015:(kind==2||kind==3?.018:.0);
   col=mix(col,bg,1.-exp(-fog*max(0.,dist-focus*.61)));
  }
  if(reflected)col=col*.62+float3(.012,.018,.021);
  total+=max(col,0.);dep+=min(30.,dist);
 }
 total/=spp;dep/=spp;
 float beam=noise(float3((uv.x+.38*uv.y)*19.,0,t*.021))+.22*noise(float3((uv.x+.38*uv.y)*57.,0,t*.037));
 float halo=exp(-2.7*sq(uv.x+.51-.18*sin(t*.32))-2.7*sq(uv.y-.54));
 if(kind==2||kind==3)total+=float3(1,.76,.44)*halo*(.008+.026*beam)*smoothstep(.1,6.,dep);
 if(kind==5){
  // Integrate the light reaching the camera through suspended particles.
  // The stone, window mullions, stained glass and columns all occlude the shaft.
  float3 dir=normalize(front+(uv.x*U+uv.y*W)*f.eye.w);
  float far=min(dep,18.);
  float3 fogColor=0.;
  for(int l=0;l<40;l++){
   float ri=(l+rnd(seed+82171*l))/40.;
   float3 pos=eye+dir*ri*far;
   float3 sunRay=solar(t);
   float3 e=filtered(pos,sunRay,world,vv,tri);
   float dusty=.72+.41*noise(pos*.33);
   fogColor+=e*dusty;
  }
  total+=fogColor*(far/40.)*.022;
  total+=float3(.023,.026,.03)*smoothstep(2.,17.,dep);
 }
 if(kind==1||kind==4)total*=.67;if(kind==5)total*=.54;
 if(kind==1)drawing.write(etched/float(spp),id);
 raw.write(float4(min(total*exposure,18.),dep),id);
}
kernel void glare(constant Frame& f,texture2d<float> raw,texture2d<float,access::write> glow,uint2 id[[thread_position_in_grid]]){
 float2 wh=float2(f.dims.xy),uv=(float2(id)*4+2)/wh;
 float3 sum=0;
 for(int j=0;j<36;j++){
  float a=j*2.399963,r=(j+.5)/36.;float2 offset=float2(cos(a),sin(a))*(.0016+.035*r*r)*wh.y/wh;
  float3 c=raw.sample(samp,uv+offset*(f.aux.w==1?2.23:1.),level(0)).xyz;
  sum+=max(c-(f.aux.w==1?.78:(f.aux.w==2||f.aux.w==3||f.aux.w==5?.7:2.25)),0.);
 }
 glow.write(float4(sum/36.,1),id);
}
float3 curve(float3 x){
 float3 v=max(x-.002,0.);
 return saturate(v*(2.51*v+.03)/(v*(2.43*v+.59)+.14));
}
float2 onPlate(constant Frame& f,float3 point);
float grid(float x,float spacing,float w){
 return 1.-smoothstep(w*.3,w+.36,abs(fract(x/spacing+.5)-.5)*spacing);
}
float3 printPlate(constant Frame& f,float2 pos,float t,float4 etch,float edge,float3 night){
 float2 q=pos*float2(1920.,960.);
 float2 hub=onPlate(f,float3(0.,3.02,0.));
 float2 unit=q-hub;float scale=distance(hub,onPlate(f,float3(0.,4.02,0.)));
 float r=length(unit);float angle=atan2(unit.y,unit.x);
 float rule=.065*max(grid(unit.x,36.,.52),grid(unit.y,36.,.52))+.113*max(grid(unit.x,180.,.62),grid(unit.y,180.,.62));
 float guides=.29*grid(unit.x,2400.,1.17)+.21*grid(unit.y,1200.,.85);
 // Concentric drafting arcs and the projection of each burner on the elevation.
 float arcs=.36*ga((r-scale*.853)*1.22)+.37*ga((r-scale*.872)*1.64)+.22*ga((r-scale*1.035)*1.63);
 arcs+=.39*ga((r-scale*.976)*1.3)*smoothstep(-.2,.15,cos(angle*110.));
 arcs+=.43*ga((r-scale*.862)*.146)*smoothstep(.93,.997,cos(144.*angle));
 for(int i=0;i<6;i++){
  float2 a=onPlate(f,gasPos(i));
  float2 off=q-a;
  float dist=length(off);
  guides+=.23*ga(off.x*1.35)*ga(off.y*.0029);
  guides+=.215*ga(off.y*1.27)*ga(off.x*.006);
  guides+=.49*ga((dist-.195*scale)*1.22)*smoothstep(.23,.4,cos(atan2(off.y,off.x)*37.));
  guides+=.76*ga((dist-4.)*1.7);
 }
 for(int sign=-1;sign<=1;sign+=2){
  float x=unit.x-sign*scale*1.17;
  float top=unit.y+scale*.985;
  float end=unit.y-scale*.65;
  guides+=.56*ga(x*1.33)*step(0.,top+22.)*step(end,22.);
  guides+=.37*(ga(top*1.44)+ga(end*1.44))*step(-.67*scale,x*sign)*step(x*sign,29.);
  guides+=.61*(ga((top+x)*.84)+ga((end+x)*.84))*step(abs(x),7.);
  guides+=.47*ga((x-sign*21.)*.112)*grid(unit.y,18.,.82)*step(0.,top)*step(end,0.);
 }
 float contact=hash(float3(floor(q),23.));
 float emulsion=noise(float3(q*.018,42.));
 float shade=.87+.129*emulsion-.17*length(pos-.5)+.062*contact;
 float3 cyanotype=mix(float3(.024,.153,.344),float3(.063,.363,.669),shade*ga(r*.00165));
 float hatch=grid(q.x+.676*q.y,8.,.64)*saturate(etch.w)*(.07+.16*saturate(-etch.y));
 float strokes=.11*saturate(etch.w)+hatch+edge;
 float reveal=smoothstep(-.021,.24,t*.67+.32-(.57*pos.x+.43*(1.-pos.y))+.02*emulsion);
 float guideReveal=smoothstep(-.56,.83,t);
 float ink=clamp((guides+rule+arcs)*guideReveal+reveal*strokes,0.,1.)*(.934+.051*contact);
 float3 proof=mix(cyanotype,float3(.919,.985,1.),ink)+.034*(contact-.5);
 float shift=smoothstep(2.12,3.19,t+.29*(.65-r/743.)+.065*emulsion);
 float lineRemnant=(1.-smoothstep(2.86,3.49,t+.16*pos.x))*.86*shift;
 return mix(proof,night,shift)+float3(.64,.82,1.)*edge*lineRemnant;
}
kernel void post(constant Frame& f,device uchar4* dst,texture2d<float> raw,texture2d<float> glow,texture2d<float> cap,texture2d<float> ink,texture2d<float> drawing,uint2 id[[thread_position_in_grid]]){
 float2 wh=float2(f.dims.xy),st=(float2(id)+.5)/wh,uv=(st-.5)*wh/wh.y;float t=f.aux.x;
 float4 center=raw.read(id);float3 c=center.rgb;
 if(f.aux.w==5){
  float w=1.;
  for(int k=-2;k<=2;k++)for(int j=-2;j<=2;j++){
   if(!k&&!j)continue;
   float4 q=raw.read(uint2(clamp(int2(id)+int2(k,j),int2(0),f.dims.xy-1)));
   float mask=ga(10.*(q.a-center.a)/max(1.,center.a))*exp(-.45*float(k*k+j*j));
   float range=dot(q.rgb-center.rgb,q.rgb-center.rgb);
   mask*=1./(1.+range*24.);
   c+=q.rgb*mask;w+=mask;
  }
  c/=w;
 }
// Defocus only the far wall and the workshop fanlight. Reject every
 // foreground tap to avoid flaring over the plaster and fingertips.
 if(f.aux.w==13 && center.a>f.aim.w+2.55){
  float3 blur=0.;float weight=0.;
  for(int j=0;j<96;j++){
   float a=j*2.399963;float q=(j+.5)/96.;
   float radius=.035*sqrt(-2.*log(1.-.995*q));
   float2 uv2=st+float2(cos(a),sin(a))*radius*wh.y/wh;
   float4 tap=raw.sample(samp,uv2,level(0));
   float w=smoothstep(f.aim.w+2.22,f.aim.w+2.68,tap.a);
   blur+=tap.rgb*w;weight+=w;
  }
  if(weight>0.)c=mix(c,blur/weight,smoothstep(f.aim.w+2.55,f.aim.w+2.95,center.a));
 }
 float3 g=glow.sample(samp,st,level(0)).rgb;
 c+=g*(f.aux.w==5?.14:(f.aux.w==1?.315:.19));
 if(f.aux.w==1){
  for(int m=0;m<6;m++){
   float2 d=onPlate(f,gasPos(m))/float2(1920.,960.)-st;
   d.x*=2.;
   c+=float3(1.,.42,.106)*flame(m,t)*(.043*ga(length(d)*5.53)+.098*ga(length(d)*9.)+.032*ga(d.y*143.)*ga(d.x*4.7));
  }
  c*=(1.-.67*smoothstep(.42,1.29,length(uv*float2(1.,1.46))))*(1.-.694*smoothstep(.476,.876,st.x)*smoothstep(4.53,5.9,t));
 }
 if(f.aux.w>=9)c*=1.-.49*smoothstep(.26,1.35,length(uv*float2(1.,1.6)));
 bool interior=f.aux.w==2||f.aux.w==3||f.aux.w==5;
 if(interior)for(int j=0;j<3;j++){
  float z=7.+j*6.;float2 v=(uv+.016*float2(t*cos(2.73*j),t*.5)+.015*sin(.61*t+float2(j*5,j)))*z;
  float2 cell=floor(v);float s=hash(float3(cell,j+6.7));
  float2 dp=fract(v)-.14-.72*float2(s,hash(float3(cell,j+1.15)));
  float x=length(dp)/z;
  float brightness=smoothstep(.51,.96,hash(float3(cell,j-7.)))*(.5+.5*sin(t*1.2+17*s));
  c+=float3(1,.77,.43)*brightness*ga(x/(.0035-.00115*j))*(.064+.061*j)*smoothstep(.5,3.,center.w);
 }
 if(interior)c*=1.-.27*smoothstep(.12,1.3,length(uv*float2(.82,1.32)));
 c=pow(curve(c),float3(.4545));
 c=mix(float3(.025,.024,.041),c,.988);
 if(!interior){
  float fiber=hash(float3(floor(st*float2(740.,1900.)),52.))*.64+hash(float3(floor(st*float2(2260.,950.)),73.))*.36;
  c+=.033*(fiber-.5)*smoothstep(.5,.9,c.g);
  c+=.008*(noise(float3(uv*142.,7.8))-.5);
 }
 float4 silk=ink.read(id);
 float depth=distance(f.eye.xyz,f.aim.xyz);
 float v=smoothstep(depth+.38,depth+1.4,center.a);
 if(f.style.w>9.5){c=float3(.96,.943,.902)+.035*(hash(float3(float2(id),1.))-.5);v=1.;}
 c=c*(1.-v*silk.a)+v*silk.rgb;
 if(f.aux.w==1&&t<3.5){
  float4 sketch=drawing.read(id);float power=0.;
  for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
   if(i==0&&j==0)continue;
   float4 q=drawing.read(uint2(clamp(int2(id)+int2(i,j),int2(0),f.dims.xy-1)));
   float4 delta=sketch-q;
   power=max(power,length(delta.xyz)*.94+abs(delta.w)*1.65);
  }
  c=printPlate(f,st,t,sketch,smoothstep(.048,.87,power),c);
 }
 // Stable rag paper, with correlated coloured fibres and a dry plate grain.
 if(f.aux.w==0||f.aux.w==6||f.aux.w==4){
  float2 l=floor(st*float2(1920.,960.));
  uint cell=uint(l.y)*1920u+uint(l.x);
  float3 fleck=float3(rnd(3u*cell+2u),rnd(3u*cell+3u),rnd(3u*cell+4u))-.5;
  float grit=rnd(cell+592u)+rnd(cell+138429u)-1.;
  float coat=smoothstep(.62,.95,c.g)*smoothstep(.56,.86,c.b);
  c+=coat*(.104*grit+.063*fleck+.045*(hash(float3(floor(l*.52),92.))-.5));
 }
 // Each language shares the same light transport, lens, film grain and clock.
 float a=f.style.y;
 float grain=(rnd(id.x+id.y*f.dims.x+uint(f.dims.w)*61271)-.5)*(interior?.019:.009);
 int passes=f.dims.z<0?2:1;
 for(int row=0;row<passes;row++){
  float3 pic=c;
  if(a>.001){
   float2 labelUV=float2(st.x,(st.y+float(row))/float(passes));
   float4 tit=cap.sample(samp,labelUV,level(max(0.,log2(1920./wh.x))));
   float coverage=tit.w;
   // Attenuate only a few pixels near light lettering, and only where
   // the image itself is too bright. Keep the full arch and floor visible.
   if((interior || f.aux.w==7) && (f.aux.w!=7 || st.y>.60)){
    float tone=dot(c,float3(.2126,.7152,.0722));
    float ink=min(tit.r,tit.w);
    float need=clamp(1.-.28/max(.28,tone),0.,.75);
    coverage=ink+(coverage-ink)*need;
   }else if(f.aux.w==12 || f.aux.w==4 || (f.aux.w==1 && st.y>.68)){
    coverage=min(tit.r,tit.w);
   }
   pic=pic*(1.-a*coverage)+a*tit.rgb;
  }
  pic=saturate(pic+grain)*f.style.z;
  dst[(id.y+uint(row)*f.dims.y)*f.dims.x+id.x]=uchar4(uchar3(pic*255.+.5),255);
 }
}

// A rib, translucent capillaries, cross veins and a few stitch points.
// Curves are measured in 1920 x 960 plate coordinates. The model masks the ink.
struct Arc{float2 a,b,c,d;float spread,strength,draw;};
float2 onPlate(constant Frame& f,float3 point){
 float3 aim=normalize(f.aim.xyz-f.eye.xyz);
 float3 across=normalize(cross(aim,float3(0,1,0))),up=cross(across,aim);
 float3 d=point-f.eye.xyz;
 return float2(960.,480.)+960.*float2(dot(d,across),-dot(d,up))/(f.eye.w*dot(d,aim));
}
Arc fan(int k,float t,float flag,constant Frame& f){
 Arc none={0,0,0,0,0,0,0};
 float a=0,l=1;
 if(flag>9.5){
  if(k==0)return {{1100,479},{546,594},{391,-214},{-98,217},-132,.76,1};
  if(k==1)return {{658,486},{1323,337},{1485,1050},{2011,639},-142,.71,1};
 }else if(flag>8.5){
  if(k==0)return {{1336,449},{879,505},{1076,-24},{694,-50},-146,.97,1};
  if(k==1)return {{1390,443},{1723,473},{1607,-35},{1945,76},137,.95,1};
  if(k==2)return {{1440,508},{1653,258},{1799,832},{2031,575},-80,.66,1};
 }else if(f.aux.w==1||f.aux.w>=9){
  return none;
 }else if(t>=15.10&&t<20.71){
  a=smoothstep(15.13,16.29,t)*(1.-smoothstep(19.,20.68,t));
  l=smoothstep(15.11,17.37,t);
  if(k==0)return {{1080,324},{655,700},{491,-109},{-90,236},-129,a,l};
  if(k==1)return {{1080,324},{588,696},{500,-103},{-30,401},37,a*.61,l};
 }else if(t>=38.1&&t<41.5){
  a=smoothstep(38.1,39.5,t);
  l=smoothstep(38.11,40.69,t);
  float2 roof=onPlate(f,float3(0,3.38,0));
  if(k==0)return {roof,{744,271},{423,1130},{-109,-142},-44,a,l};
  if(k==1)return {roof,{1466,404},{1740,670},{1997,-128},32,a*.88,l};
 }else if(t>=59.1&&t<62.54){
  a=smoothstep(59.1,59.8,t)*(1.-smoothstep(62.04,62.54,t));
  l=smoothstep(59.28,61.25,t);
  if(k==0)return {{1001,475},{742,548},{456,-15},{-137,487},-160,a,l};
  if(k==1)return {{1229,504},{1523,704},{1732,458},{2003,534},87,a*.85,l};
 }else if(t>=65.75&&t<68.48){
  a=(1.-smoothstep(67.79,68.47,t));l=.94+.06*smoothstep(65.75,67.89,t);
  if(k==0)return {{1139,410},{703,523},{578,-90},{-93,202},-167,.95*a,l};
  if(k==1)return {{1157,408},{1479,460},{1659,-46},{2000,65},124,.93*a,l};
  if(k==2)return {{1157,440},{1629,256},{1675,834},{2016,618},-95,.74*a,l};
 }else if(t>=80.18&&t<83.125){
  a=smoothstep(80.18,81.14,t)*(1.-smoothstep(82.62,83.11,t));l=smoothstep(80.23,82.43,t);
  if(k==0)return {onPlate(f,float3(-.62,3.38,0)),{1512,386},{1802,635},{1990,-57},43,.82*a,l};
 }else if(t>=85.25&&t<87.67){
  a=1.-smoothstep(86.54,87.66,t);l=.96;
  if(k==0)return {{1040,487},{763,721},{515,191},{-62,-33},-69,.92*a,l};
  if(k==1)return {{1243,491},{1494,670},{1633,183},{1998,44},76,.91*a,l};
 }
 return none;
}
float2 vein(Arc g,float s,float u,float t){
 float h=1.-s;
 float2 p=h*h*h*g.a+3.*h*h*s*g.b+3.*s*s*h*g.c+s*s*s*g.d;
 float2 dp=normalize(h*h*(g.b-g.a)+2.*h*s*(g.c-g.b)+s*s*(g.d-g.c));
 float2 n=float2(-dp.y,dp.x);
 float taper=pow(max(0.,sin(PI*s)),.89);
 float ruffle=1.+.046*sin(41.*s+u*1.5)*sq(u)+.032*sin(12.*s+u);
 float w=g.spread*taper*mix(.055,1.,smoothstep(-.035,.17,g.draw-s))*(.56+.66*s+.17*sin(9.*s+t*.37))*ruffle;
 float flutter=(13.+6.*u)*sin(8.*s-t*1.5+u*.47)+3.*sin(17.*s+u+t*.96);
 return p+n*(w*(u-.38)+taper*flutter);
}
struct InkVertex{float4 pos[[position]];float2 feather;float4 color;};
vertex InkVertex silkV(constant Frame&f[[buffer(0)]],uint vid[[vertex_id]],uint idx[[instance_id]]){
 float t=f.aux.x;
 int k=idx/192,n=idx%192;
 Arc g=fan(k,t,f.style.w,f);
 InkVertex v;
 v.pos=float4(3.,3.,0,1);v.feather=0;v.color=0;
 if(g.strength<.001)return v;
 float s=float(vid/2)/128.,side=(vid%2?1.:-1.),z=rnd(idx+1728);
 float u=0.,alpha=1.,width=1.,at=s;
 float3 indigo=float3(.048,.143,.326),blue=float3(.002,.54,.66),red=float3(.87,.178,.065);
 float3 col=indigo;
 float2 p,dir;
 if(n<86){
  if(n<14){
   u=float(n)/13.;
   alpha=.80; width=n==0||n==13?3.2:((n%4==0)?2.1:1.32);
   col=mix(indigo,blue,z*.40);
  }else if(n<26){
   u=(n%2?1.:0.)+(z-.5)*.11;
   alpha=.56;width=1.+.8*z;col=n==18||n==23?blue:indigo;
  }else if(n<29){
   u=n==26?.16:n==27?.82:-.115;
   alpha=.86;width=n==28?1.22:1.64;col=n==28?blue:red;
   s=s*.54+.065+z*.18;
  }else{
   u=rnd(idx+722);
   alpha=.115+.18*z;width=.62+z*1.34;col=mix(indigo,blue,.62+z*.33);
  }
  if(n>=29&&n<34){
   u=(n%2?1.:0.)+(n%2?1.:-1.)*sin(s*PI)*(.08+.21*z+.18*sin(s*9.+z*23.+t*.5));
   alpha=.64;width=.87+z*.56;col=n==31?blue:indigo;
  }
  u+=sin(s*9.+z*30.+t*.68)*(n<14?.007:n<26?.041:.029);
  if(n==26||n==27)u+=.053*sin(s*32.);
  at=s;
  p=vein(g,s,u,t);dir=vein(g,min(1.,s+.0008),u,t)-vein(g,max(0.,s-.0008),u,t);
  width*=.23+.93*pow(sin(at*PI)+.001,.55);
 }else if(n<113){
  float base=.041+float(n-86)/29.+.014*z;
  float skew=.043+.031*z;
  at=base+skew*(s-.39)+.010*sin(PI*s);
  p=vein(g,at,s,t);
  dir=vein(g,at+.001*(skew+.0314*cos(PI*s)),s+.001,t)-p;
  width=.83+z*.58;alpha=.40+.24*z;col=z<.27?blue:indigo;
 }else if(n<184){
  float base=.054+float(n-113)/77.+z*.009;
  bool upper=n%5==0;
  float root=upper?0.:1.;
  float2 o=vein(g,base,root,t);
  float2 tangent=normalize(vein(g,base+.001,root,t)-o);
  float2 norm=float2(-tangent.y,tangent.x)*sign(g.spread)*(upper?-1.:1.);
  float len=sin(PI*base)*(.5+.74*z);
  float2 d1=(tangent*(22.+z*28.)+norm*37.)*len;
  float2 d2=(tangent*(69.+z*17.)+norm*(27.+14.*sin(17.*z+t)))*len;
  p=o+2.*s*(1.-s)*d1+s*s*d2;dir=(1.-2.*s)*d1+s*d2;
  width=(1.5+1.3*z)*(1.-s)+.07;
  alpha=.50+.31*z;col=n%4==0?blue:indigo;at=base+s*.068;
 }else{
  at=.135+float(n-184)*.099;
  u=float((n*5)%14)/13.;
  float radius=n==184?5.1:2.5+1.4*z;
  p=vein(g,at,u,t)+float2((s*2.-1.)*radius,0.);
  dir=float2(1.,0);
  width=2.*radius*sqrt(max(0.,1.-sq(s*2.-1.)));
  col=red;
 }
 float scale=float(f.dims.y)/960.;
 float2 normal=float2(-dir.y,dir.x)/max(.0001,length(dir));
 float hw=width*.5*scale;
 p+=normal*side*(hw+.76)/scale;
 v.pos=float4(p.x/960.-1.,1.-p.y/480.,0,1);
 v.feather=float2(side*(hw+.76),hw);
 v.color=float4(col,g.strength*alpha*(1.-smoothstep(g.draw-.03,g.draw+.012+.054*z,at)));
 return v;
}
fragment float4 silkF(InkVertex v[[stage_in]]){
 float x=abs(v.feather.x),r=v.feather.y;
 float cov=clamp(r+.5-x,0.,min(2.*r,1.));
 return float4(v.color.rgb,v.color.a*cov);
}
