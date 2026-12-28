// Architectural plates. Intersect actual triangles in an orthographic view.
// Distances to edges are measured in the current projection, in print pixels.
float2 planar(float3 p,float3 U,float3 W){return float2(dot(p,U),dot(p,W));}
float gridLine(float x,float pitch,float size){
 return saturate(size+.5-abs(fract(x/pitch+.5)-.5)*pitch);
}
kernel void sectionPlate(constant Frame& f,device Vertex *vv,device uint *tri,device float *occ,primitive_acceleration_structure world,texture2d<float> paint,texture2d<float,access::write> raw,uint2 id[[thread_position_in_grid]]){
 float2 wh=float2(f.dims.xy),xy=(float2(id)+.5-wh*.5)*float2(1,-1);
 float3 U=f.eye.xyz,W=f.aim.xyz,D=normalize(cross(W,U)),ctr=f.aux.xyz;
 float px=f.eye.w/wh.y,t=f.aim.w,ground=f.aux.w;
 float3 L=normalize(f.sun.xyz);
 float kind=f.style.x,edge=f.style.y,finish=f.style.z,clipPlane=f.style.w;
 float2 pos=xy*(720./wh.y);
 float3 card=float3(.976,.963,.923);
 float3 ink=float3(.083,.162,.196),red=float3(.774,.186,.078);
 float g=gridLine(pos.x,36.,.51)+gridLine(pos.y,36.,.51);
 float major=gridLine(pos.x,180.,.67)+gridLine(pos.y,180.,.67);
 float3 page=card-float3(.063,.05,.03)*(g+.53*major);
 float radius=length(pos);
 float theta=atan2(pos.y,pos.x);
 float circle=(1.-smoothstep(.24,.97,abs(radius-284.)))+.56*(1.-smoothstep(.14,.84,abs(radius-295.)));
 float marks=(1.-smoothstep(.22,.98,abs(radius-290.)-4.))*gridLine(theta*290.,2.*PI*290./180.,.84);
 float dashed=(gridLine(pos.x,12.,6.)*(1.-smoothstep(.3,1.,abs(pos.y)))+gridLine(pos.y,12.,6.)*(1.-smoothstep(.3,1.,abs(pos.x))));
 float2 c=abs(pos)-float2(464.,294.);
 float crosses=max((1.-smoothstep(.45,1.5,abs(c.x)))*step(abs(c.y),11.),(1.-smoothstep(.45,1.5,abs(c.y)))*step(abs(c.x),11.));
 page=mix(page,ink,.22*circle+.2*marks+.27*dashed+.74*crosses);
 float3 rgb=0.;float z0=2.;uint seed=id.x+id.y*uint(wh.x);
 intersector<triangle_data> q;q.assume_geometry_type(geometry_type::triangle);
 intersector<triangle_data> shadow;shadow.assume_geometry_type(geometry_type::triangle);shadow.accept_any_intersection(true);
 int spp=f.dims.z;
 float span=f.eye.w;
 for(int k=0;k<spp;k++){
  float2 jitter=spp==1?float2(0.):float2(fract(.125+.25*k),fract(.375+.75*k))-.5;
  if(spp>4)jitter=float2(fract(.0625+.125*k),fract(.3125+.375*k))-.5;
  float2 screen=xy+jitter;
  float3 rayStart=ctr+(U*screen.x+W*screen.y)*px-D*span*2.7;
  // A longitudinal or transverse section through an interior.
  float nearClip=.001;
  if(kind==1.)nearClip=max(.001,(clipPlane-rayStart.z)/D.z);
  if(kind==2.)nearClip=max(.001,(clipPlane-rayStart.x)/D.x);
  auto hit=q.intersect(ray(rayStart,D,nearClip,span*6.),world);
  float3 col=page;
  if(hit.type==intersection_type::none){
   if(ground>-5. && D.y<-.05){
    float3 x=rayStart+D*((ground-rayStart.y)/D.y);
    float ang=2.4*k+6.28*rnd(seed);
    float3 dir=normalize(L+.095*sqrt((k+.5)/spp)*(cos(ang)*U+sin(ang)*W));
    auto h=shadow.intersect(ray(x,dir,.001,span*1.6),world);
    if(h.type!=intersection_type::none)col-=float3(.19,.172,.141)*exp(-3.8*h.distance/span);
   }
  }else{
   float3 P=rayStart+D*hit.distance;
   uint a=hit.primitive_id*3,i=tri[a],j=tri[a+1],l=tri[a+2];
   Vertex A=vv[i],B=vv[j],C=vv[l];
   float2 uv=hit.triangle_barycentric_coord;
   float u=1.-uv.x-uv.y;
   float3 N=normalize(float3(A.n)*u+float3(B.n)*uv.x+float3(C.n)*uv.y);
   if(!isfinite(N.x))N=float3(0,1,0);if(dot(N,D)>0)N=-N;
   float4 M=float4(A.attr)*u+float4(B.attr)*uv.x+float4(C.attr)*uv.y;
   float ao=clamp(occ[i]*u+occ[j]*uv.x+occ[l]*uv.y,.04,1.);
   float3 color=M.rgb;
   if(abs(M.w-3.)<.05)color=paint.sample(samp,M.xy,level(1.65)).rgb;
   float2 ab=planar(float3(B.p)-float3(A.p),U,W)/px,ac=planar(float3(C.p)-float3(A.p),U,W)/px;
   float area=abs(ab.x*ac.y-ab.y*ac.x);
   float3 heights=area/max(float3(.0001),float3(length(ab-ac),length(ac),length(ab)));
   float3 dist=heights*float3(u,uv.x,uv.y);
   float w=min(dist.x,min(dist.y,dist.z)),thin=min(heights.x,min(heights.y,heights.z));
   float lines=(1.-smoothstep(.06,.82,w))*(.19+.81*smoothstep(.23,3.5,thin));
   float3 org=P+N*max(.0006,px*.35);
   float lam=max(dot(N,L),0.);
   if(lam>.0 && shadow.intersect(ray(org,L,.001,span*2.),world).type!=intersection_type::none)lam*=.16;
   float shade=(.44+.49*lam+.08*N.y+.12*max(.0,-dot(N,D)))*(.40+.60*ao);
   float3 clay=float3(1.069,1.018,.91)*shade+float3(.011,.021,.043);
   float3 matte=mix(clay,clamp((color*.97+.06)*(.32+shade*.84),.025,1.),.94);
   float3 draft=mix(ink,card,.45+.50*shade);
   draft=mix(draft,ink,.90*lines+.07);
   float scan=(P.y-ctr.y)/span;
   if(f.sun.w==1.)scan=screen.x/wh.x;
   if(f.sun.w==2.)scan=(ctr.y-P.y)/span;
   if(f.sun.w==3.)scan=(P.z-ctr.z)/(span*1.6);
   if(f.sun.w==4.)scan=(ctr.z-P.z)/(span*1.6);
   col=mix(draft,clay,smoothstep(-.012,.012,edge-scan));
   col=mix(col,matte,smoothstep(-.022,.022,finish-scan));
   col=mix(col,red,.94*(1.-smoothstep(.001,.005,abs(edge-scan))));
   if(kind>0. && hit.distance-nearClip<px*2.1)col=red;
   z0=min(z0,hit.distance/span-2.7);
  }
  rgb+=col;
 }
 raw.write(float4(rgb/float(spp),z0),id);
}
kernel void finishPrint(constant Frame& f,device uchar4* out,texture2d<float,access::read> raw,uint2 id[[thread_position_in_grid]]){
 uint2 wh=uint2(f.dims.xy);uint i=id.x+wh.x*id.y;
 float4 v=raw.read(id);float3 col=v.rgb;float pen=0.;
 for(int j=0;j<4;j++){
  int2 off=j==0?int2(-1,0):j==1?int2(1,0):j==2?int2(0,-1):int2(0,1);
  float z=raw.read(uint2(clamp(int2(id)+off,int2(0),int2(wh)-1))).w;
  pen=max(pen,smoothstep(.008,.038,v.w-z));
 }
 col=mix(col,float3(.074,.126,.136),pen*(v.w>1.?.53:.42));
 float2 uv=(float2(id)+.5)/float2(wh)-.5;
 col=mix(col,float3(.976,.963,.923),smoothstep(.424,.503,abs(uv.y)));
 col+=.068*(rnd(i+390)-.5)+.027*(rnd(i+117)-.5);
 out[i]=uchar4(float4(saturate(col)*255.+.5,255.));
}
