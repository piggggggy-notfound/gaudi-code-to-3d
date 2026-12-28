#import <Metal/Metal.h>
#import <MetalKit/MetalKit.h>
#include <simd/simd.h>
#include <cstdio>
#include <string>
#include <chrono>
#include <unistd.h>
using namespace simd;
using namespace std;
using AS=id<MTLAccelerationStructure>;
using Tex=id<MTLTexture>;
using Buf=id<MTLBuffer>;
using K=id<MTLComputePipelineState>;
id<MTLDevice> device;
id<MTLCommandQueue> queue0;
id<MTLLibrary> lib;
struct Params{float4 eye,aim,aux,style,sun;int4 dims;};
Buf buf(size_t n){return [device newBufferWithLength:n options:MTLResourceStorageModeShared];}
Tex tex(int w,int h,MTLPixelFormat fmt){
 auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:w height:h mipmapped:NO];
 d.usage=MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite; d.storageMode=MTLStorageModePrivate;
 return [device newTextureWithDescriptor:d];
}
Tex load(NSString*file, bool srgb){
 NSError* err=nil;
 Tex t=[[[MTKTextureLoader alloc]initWithDevice:device] newTextureWithContentsOfURL:[NSURL fileURLWithPath:file] options:@{MTKTextureLoaderOptionSRGB:@(srgb),MTKTextureLoaderOptionGenerateMipmaps:@(YES)} error:&err];
 if(!t){NSLog(@"%@ %@",file,err);exit(1);}return t;
}
void finish(id<MTLCommandBuffer> cb){
 [cb commit];[cb waitUntilCompleted];if(cb.error){NSLog(@"%@",cb.error);exit(1);}
}
K pipeline(NSString*name){
 NSError*err=nil;auto k=[device newComputePipelineStateWithFunction:[lib newFunctionWithName:name] error:&err];
 if(!k){NSLog(@"%@",err);exit(1);}return k;
}
void run(id<MTLCommandBuffer> cb,K k,Params &p,int w,int h,NSArray*bs,NSArray*ts,AS world=nil){
 auto e=[cb computeCommandEncoder];[e setComputePipelineState:k];
 [e setBytes:&p length:sizeof(p) atIndex:0];int i=1;for(Buf b in bs)[e setBuffer:b offset:0 atIndex:i++];
 if(world)[e setAccelerationStructure:world atBufferIndex:i];
 i=0;for(Tex t in ts)[e setTexture:t atIndex:i++];
 [e dispatchThreads:MTLSizeMake(w,h,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];[e endEncoding];
}
int main(int argc,char**argv){@autoreleasepool{
 if(argc<5)return 1;
 int w=atoi(argv[1]),h=atoi(argv[2]),spp=atoi(argv[3]),pace=argc>5?atoi(argv[5]):0;
 auto input=fopen(argv[4],"r");if(!input)return 1;
 device=MTLCreateSystemDefaultDevice();if(!device||!device.supportsRaytracing){fprintf(stderr,"No Metal RT\n");return 2;}
 queue0=[device newCommandQueue];NSError*err=nil;
 NSString*src=[NSString stringWithContentsOfFile:@"src/light.metal" encoding:NSUTF8StringEncoding error:&err];
 lib=[device newLibraryWithSource:src options:nil error:&err];if(!lib){NSLog(@"%@",err);return 3;}
 auto bake=pipeline(@"bake"),trace=pipeline(@"trace"),glare=pipeline(@"glare"),post=pipeline(@"post");
 Tex raw=tex(w,h,MTLPixelFormatRGBA16Float),glow=tex((w+3)/4,(h+3)/4,MTLPixelFormatRGBA16Float),img=nil,cap=nil,normalMap=nil,orm=nil;
 Tex drawing=tex(w,h,MTLPixelFormatRGBA16Float);
 Tex silk=tex(w,h,MTLPixelFormatRGBA8Unorm);
 auto pd=[MTLRenderPipelineDescriptor new];
 pd.vertexFunction=[lib newFunctionWithName:@"silkV"];
 pd.fragmentFunction=[lib newFunctionWithName:@"silkF"];
 auto fmt=pd.colorAttachments[0];
 fmt.pixelFormat=MTLPixelFormatRGBA8Unorm;
 fmt.blendingEnabled=YES;
 fmt.sourceRGBBlendFactor=MTLBlendFactorSourceAlpha;
 fmt.destinationRGBBlendFactor=MTLBlendFactorOneMinusSourceAlpha;
 fmt.sourceAlphaBlendFactor=MTLBlendFactorOne;
 fmt.destinationAlphaBlendFactor=MTLBlendFactorOneMinusSourceAlpha;
 auto ink=[device newRenderPipelineStateWithDescriptor:pd error:&err];
 if(!ink){NSLog(@"%@",err);return 3;}
 const size_t passes=getenv("GAUDI_PAIR")?2:1;
 Buf out=buf(w*h*4*passes),V=nil,I=nil,O=nil;AS world=nil;
 string scene="",lastcap="";char sn[80],cn[80];Params p;int frame=0;
 auto start=chrono::steady_clock::now();int n=0;
 while(fscanf(input,"%d %79s %79s",&frame,sn,cn)==3){@autoreleasepool{
  float*dat=(float*)&p;for(int i=0;i<20;i++)if(fscanf(input,"%f",dat+i)!=1)return 6;
  if(scene!=sn){@autoreleasepool{
   scene=sn;V=nil;I=nil;O=nil;world=nil;img=nil;normalMap=nil;orm=nil;
   auto f=fopen(("work/"+scene+".geo").c_str(),"rb");if(!f){fprintf(stderr,"missing %s\n",sn);return 4;}
   unsigned nv,nt;fread(&nv,4,1,f);fread(&nt,4,1,f);V=buf(nv*40);I=buf(nt*12);O=buf(nv*4);
   if(fread(V.contents,40,nv,f)!=nv||fread(I.contents,12,nt,f)!=nt)return 5;fclose(f);
   // All nine studies carry their own colours and material tags in the mesh.
   normalMap=load(@"work/empty.png",false);
   orm=normalMap;
   img=load(@"work/empty.png",true);
   auto g=[MTLAccelerationStructureTriangleGeometryDescriptor descriptor];g.vertexBuffer=V;g.vertexStride=40;g.indexBuffer=I;g.indexType=MTLIndexTypeUInt32;g.triangleCount=nt;g.opaque=YES;
   auto d=[MTLPrimitiveAccelerationStructureDescriptor descriptor];d.geometryDescriptors=@[g];
   auto size=[device accelerationStructureSizesWithDescriptor:d];world=[device newAccelerationStructureWithSize:size.accelerationStructureSize];
   auto cb=[queue0 commandBuffer];auto e=[cb accelerationStructureCommandEncoder];
   [e buildAccelerationStructure:world descriptor:d scratchBuffer:[device newBufferWithLength:size.buildScratchBufferSize options:MTLResourceStorageModePrivate] scratchBufferOffset:0];[e endEncoding];
   p.dims=int4{int(nv),0,0,0};run(cb,bake,p,256,(nv+255)/256,@[V,O],@[],world);finish(cb);
   if(getenv("BAKE_FOLIO")){
    auto file=fopen(("work/"+scene+".ao").c_str(),"wb");
    if(!file)return 10;
    fwrite(O.contents,4,nv,file);fclose(file);
   }
   fprintf(stderr,"scene %s %u tri\n",sn,nt);
  }}
  if(lastcap!=cn){lastcap=cn;cap=load([NSString stringWithFormat:@"work/%s.png",cn],false);}
  p.dims=int4{w,h,spp,frame};auto cb=[queue0 commandBuffer];
  run(cb,trace,p,w,h,@[V,I,O],@[img,raw,normalMap,orm,drawing],world);
  run(cb,glare,p,(w+3)/4,(h+3)/4,@[],@[raw,glow]);
  auto rp=[MTLRenderPassDescriptor renderPassDescriptor];
  auto a=rp.colorAttachments[0];a.texture=silk;a.loadAction=MTLLoadActionClear;
  a.clearColor=MTLClearColorMake(0,0,0,0);a.storeAction=MTLStoreActionStore;
  auto enc=[cb renderCommandEncoderWithDescriptor:rp];[enc setRenderPipelineState:ink];
  [enc setVertexBytes:&p length:sizeof(p) atIndex:0];
  [enc drawPrimitives:MTLPrimitiveTypeTriangleStrip vertexStart:0 vertexCount:2*129 instanceCount:3*192];
  [enc endEncoding];
  if(passes==2)p.dims.z=-spp;
  run(cb,post,p,w,h,@[out],@[raw,glow,cap,silk,drawing]);finish(cb);
  if(fwrite(out.contents,4,w*h*passes,stdout)!=w*h*passes)return 7;
  if((n++)%48==0){fprintf(stderr,"%i %.2fs %.0f MB\n",frame,chrono::duration<double>(chrono::steady_clock::now()-start).count(),device.currentAllocatedSize/1e6);}
  if(pace)usleep(1000*pace);
 }}
 fclose(input);return 0;
}}
