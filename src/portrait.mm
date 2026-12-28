// Use the same device, geometry records and ray pipeline as the feature.
#define main horizontal_film_main
#include "film.mm"
#undef main
int main(int argc,char**argv){@autoreleasepool{
 if(argc<6)return 1;
 const int w=atoi(argv[1]),h=atoi(argv[2]),spp=atoi(argv[3]),pace=atoi(argv[5]);
 auto input=fopen(argv[4],"r");if(!input)return 1;
 device=MTLCreateSystemDefaultDevice();if(!device||!device.supportsRaytracing)return 2;
 queue0=[device newCommandQueue];NSError*err=nil;
 NSString*src=[NSString stringWithContentsOfFile:@"src/light.metal" encoding:NSUTF8StringEncoding error:&err];
 NSString*extra=[NSString stringWithContentsOfFile:@"src/portrait.metal" encoding:NSUTF8StringEncoding error:&err];
 lib=[device newLibraryWithSource:[src stringByAppendingFormat:@"\n%@",extra] options:nil error:&err];
 if(!lib){NSLog(@"%@",err);return 3;}
 auto bake=pipeline(@"bake"),plate=pipeline(@"sectionPlate"),finishPrint=pipeline(@"finishPrint");
 Tex raw=tex(w,h,MTLPixelFormatRGBA16Float),img=nil;
 Buf out=buf(w*h*4),V=nil,I=nil,O=nil;AS world=nil;Params p;
 string scene="";int frame=0,n=0;char sn[88],mat[64];unsigned cnt;
 while(fscanf(input,"%d %87s %63s %u",&frame,sn,mat,&cnt)==4){@autoreleasepool{
  for(int j=0;j<20;j++)if(fscanf(input,"%f",((float*)&p)+j)!=1)return 5;
  if(scene!=sn){@autoreleasepool{
   world=nil;O=nil;V=nil;I=nil;img=nil;scene=sn;
   auto f=fopen(("work/"+scene+".geo").c_str(),"rb");if(!f){fprintf(stderr,"missing %s\n",sn);return 4;}
   unsigned nv,nt;fread(&nv,4,1,f);fread(&nt,4,1,f);if(cnt>0&&cnt<=nt)nt=cnt;
   V=buf(nv*40);I=buf(nt*12);O=buf(nv*4);
   if(fread(V.contents,40,nv,f)!=nv||fread(I.contents,12,nt,f)!=nt)return 5;fclose(f);
   img=load(@"work/empty.png",false);
   auto g=[MTLAccelerationStructureTriangleGeometryDescriptor descriptor];g.vertexBuffer=V;g.vertexStride=40;g.indexBuffer=I;g.indexType=MTLIndexTypeUInt32;g.triangleCount=nt;g.opaque=YES;
   auto d=[MTLPrimitiveAccelerationStructureDescriptor descriptor];d.geometryDescriptors=@[g];
   auto size=[device accelerationStructureSizesWithDescriptor:d];world=[device newAccelerationStructureWithSize:size.accelerationStructureSize];
   auto cb=[queue0 commandBuffer];auto e=[cb accelerationStructureCommandEncoder];
   [e buildAccelerationStructure:world descriptor:d scratchBuffer:[device newBufferWithLength:size.buildScratchBufferSize options:MTLResourceStorageModePrivate] scratchBufferOffset:0];[e endEncoding];
   p.dims=int4{int(nv),0,0,0};run(cb,bake,p,256,(nv+255)/256,@[V,O],@[],world);finish(cb);
  }}
  p.dims=int4{w,h,spp,frame};
  auto cb=[queue0 commandBuffer];run(cb,plate,p,w,h,@[V,I,O],@[img,raw],world);run(cb,finishPrint,p,w,h,@[out],@[raw]);finish(cb);
  if(fwrite(out.contents,4,w*h,stdout)!=w*h)return 7;
  if((n++)%48==0)fprintf(stderr,"frame %i  %s  %.0f MB\n",frame,sn,device.currentAllocatedSize/1e6);
  if(pace)usleep(1000*pace);
 }}
 fclose(input);return 0;
}}
