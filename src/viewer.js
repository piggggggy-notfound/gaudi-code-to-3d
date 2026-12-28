import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js'

// Only the selected local GLB is requested. Keep names and paths independent of film assets.
const studies = [
  ['lamp','Plaça Reial lamps','1879','Six lanterns turn around an iron column. Orbit around the crown to see the two snakes winding up the shaft.',26],
  ['wood','Mataró workshop','1883','The workshop has thirteen timber arches. Look along the central aisle to see how each rib spans the entire room.',0],
  ['teresa','Teresian College','1888–1890','Move the sun across the gallery. The deep plaster arches break the sunlight into a pattern on the tiled floor.',0],
  ['museum','Hanging model study','1983','Inspect the weighted cords from below. The denser bundles describe the church towers of the Colònia Güell study.',10],
  ['chains','Hanging model','1898','A string settles into a curve under its own weight. Turn the shape upside down and the same curve describes an arch.',9],
  ['cast','Porch study','Colònia Güell','Three vaulted bays meet above leaning supports. Follow a column down to its foot on the model board.',19],
  ['bench','Mosaic bench','Park Güell','Look closely at the individual pieces of tile as they follow the bends of the seat and backrest.',23],
  ['schools','Sagrada Família Schools','1909','The roof curves in opposite directions on either side of the ridge. Turn the model to trace its edge.',-23],
  ['nave','Central nave','Sagrada Família','The columns split into branches below the vaults. Adjust the light to follow the stained glass across the stone.',0]
].map(([id,title,date,note,angle])=>({id,title,date,note,angle}))

const $=selector=>document.querySelector(selector)
const stage=$('#stage'), select=$('#study')
const hanging=new Set(['museum','chains'])
const lightTime={value:.46}
let activeModel, request, renderer, camera, scene, controls, group, shade
let key, edge, sky, foot, sceneScale=1, sunFrame=0

function paint(){ if(group) renderer.render(scene,camera) }
function project(){
 camera.aspect=stage.clientWidth/stage.clientHeight
 const inside=['wood','teresa','nave'].includes(activeModel.id)
 camera.zoom=inside ? 1 : Math.min(1,camera.aspect/1.12)
 camera.updateProjectionMatrix()
}
function resize(){
 if(!stage.clientHeight||!renderer)return
 renderer.setSize(stage.clientWidth,stage.clientHeight)
 project()
 paint()
}

function setup(){
 renderer=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'low-power'})
 renderer.domElement.setAttribute('role','img')
 renderer.setPixelRatio(Math.min(1.7,devicePixelRatio));stage.appendChild(renderer.domElement)
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.96
 renderer.shadowMap.enabled=true
 renderer.shadowMap.type=T.PCFSoftShadowMap
 renderer.shadowMap.autoUpdate=false
 scene=new T.Scene()
 // Anchor the soft grounding to the bottom of the model when orbiting or zooming.
 const pad=document.createElement('canvas');pad.width=pad.height=192
 const ctx=pad.getContext('2d'),wash=ctx.createRadialGradient(96,96,0,96,96,96)
 for(const [radius,a] of [[0,.47],[.44,.33],[.64,.16],[.84,.04],[1,0]])wash.addColorStop(radius,'rgba(255,255,255,'+a+')')
 ctx.fillStyle=wash;ctx.fillRect(0,0,192,192)
 shade=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:new T.CanvasTexture(pad),color:0x775633,transparent:true,depthWrite:false,toneMapped:false}))
 shade.rotation.x=-Math.PI/2;shade.visible=false;scene.add(shade)
 camera=new T.PerspectiveCamera(34,1,.005,200)
 const pm=new T.PMREMGenerator(renderer),room=new RoomEnvironment()
 scene.environment=pm.fromScene(room,.04).texture;scene.environmentIntensity=.48;room.dispose();pm.dispose()
 key=new T.DirectionalLight(0xffecd4,2.6)
 key.castShadow=true;key.shadow.mapSize.set(1536,1536);key.shadow.bias=-.00015
 key.shadow.radius=2
 edge=new T.DirectionalLight(0xcfe5ff,1.03)
 sky=new T.HemisphereLight(0xe2efff,0xc8a489,1.03)
 scene.add(key,key.target,edge,edge.target,sky)
 foot=new T.Mesh(new T.PlaneGeometry(1,1),new T.ShadowMaterial({color:0x624932,opacity:.17,depthWrite:false}))
 foot.material.onBeforeCompile=shader=>{
  shader.vertexShader='varying vec2 footprint;\n'+shader.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
    footprint=position.xy;`)
  shader.fragmentShader='varying vec2 footprint;\n'+shader.fragmentShader.replace('#include <tonemapping_fragment>',`gl_FragColor.a*=1.-smoothstep(.04,.145,length(footprint));
    #include <tonemapping_fragment>`)
 }
 foot.rotation.x=-Math.PI/2;foot.receiveShadow=true;foot.visible=false;scene.add(foot)

 controls=new OrbitControls(camera,renderer.domElement)
 controls.addEventListener('change',paint)
 controls.zoomToCursor=true
 controls.minDistance=.065
 controls.maxDistance=100
 new ResizeObserver(resize).observe(stage)
 resize()
}

function dispose(g){
 const seen=new Set()
 g.traverse(o=>{if(!o.isMesh)return
  for(let obj of [o.geometry,o.material,o.material.map,o.material.roughnessMap,o.material.normalMap,o.material.metalnessMap]){
   if(!obj||seen.has(obj))continue
   obj.dispose();seen.add(obj);if(obj.isTexture)obj.source.data?.close?.()
  }
 })
}
function clear(){if(group){scene.remove(group);dispose(group);group=null;shade.visible=false;foot.visible=false;renderer.clear()}}
function illuminate(item){
 const indoor=['wood','teresa','nave'].includes(item.id),church=item.id==='nave'
 const u=Number($('#sun').value)/100
 lightTime.value=u
 const a=T.MathUtils.degToRad(item.angle)
 const phi=a+T.MathUtils.lerp(-1.77,1.75,u)
 const elevation=.27+.85*Math.sin(u*Math.PI)
 const center=key.target.position
 key.position.set(Math.sin(phi),elevation,Math.cos(phi)).multiplyScalar(sceneScale*2.43).add(center)
 edge.position.set(Math.sin(a+2.37),.82,Math.cos(a+2.37)).multiplyScalar(sceneScale*2.2).add(center)
 key.color.set(0xffdeba).lerp(new T.Color(0xfff5e8),.9*Math.sin(Math.PI*u))
 key.intensity=indoor?.44:2.56
 sky.intensity=indoor?.87:1.14
 scene.environmentIntensity=indoor?.27:.36
 edge.intensity=church?.39:indoor?.41:.96
 renderer.toneMappingExposure=church?.94:indoor?1.03:1.05
 key.castShadow=!indoor
 renderer.shadowMap.needsUpdate=true
}
function materials(root,id){
 const indoor=['nave','wood','teresa'].includes(id)
 const seen=new Set()
 root.traverse(o=>{
  if(!o.isMesh)return
  o.castShadow=!indoor;o.receiveShadow=!indoor
  const m=o.material
  if(seen.has(m))return
  seen.add(m)
  for(const map of new Set([m.normalMap,m.map,m.roughnessMap,m.metalnessMap]))if(map)map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy())
  if(m.normalMap)m.normalScale.setScalar(.94)
  if(m.metalnessMap)m.metalness=.78
  if(m.emissive.getHex()!==0){m.emissiveIntensity=id==='nave'?2.52:2.1;return}
  if(!indoor)return
  m.customProgramCacheKey=()=>id+'-daylight'
  m.onBeforeCompile=shader=>{
   shader.uniforms.solarTime=lightTime
   shader.vertexShader='varying vec3 worldP; varying vec3 worldN;\n'+shader.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   worldP=(modelMatrix*vec4(position,1.)).xyz; worldN=normalize(mat3(modelMatrix)*normal);`)
   shader.fragmentShader='uniform float solarTime;varying vec3 worldP; varying vec3 worldN;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
    vec3 pt=worldP, norm=normalize(worldN); if(!gl_FrontFacing)norm=-norm;
    float tim=solarTime;
    ${id==='nave'?`
     vec3 rayToSun=vec3(1.,.635-.4*tim,-.68+1.32*tim);
     vec3 glassPt=pt+rayToSun*(6.072-pt.x);
     float jz=mod(glassPt.z+2.1,4.2)-2.1;
     float jj=mod(jz,.585)-.2925;
     float bend=smoothstep(.205,.252,abs(jj));
     float height=4.44-.15*abs(jz)-.35*bend;
     float pane=(1.-bend)*smoothstep(.52,.6,glassPt.y)*(1.-smoothstep(height-.34,height,glassPt.y))*(1.-smoothstep(1.68,1.78,abs(jz)));
     float tone=sin(floor(jz*4.)*1.51+floor(glassPt.y*4.2)*.66);
     vec2 wheel=vec2(jz,glassPt.y-5.59);
     float spokes=smoothstep(.05,.26,abs(sin(atan(wheel.y,wheel.x)*6.)));
     float roundel=(1.-smoothstep(1.09,1.16,length(wheel)))*spokes;
     vec3 gcol=mix(vec3(.98,.052,.012),vec3(1.,.73,.13),.5+tone*.5);
     float orient=max(0.,dot(norm,normalize(rayToSun)));
     float pass=(pane+roundel)*(1.-smoothstep(10.39,10.5,abs(glassPt.z)));
     vec3 bounce=mix(vec3(.03,.285,.87),vec3(1.,.188,.03),smoothstep(-3.,3.,pt.x));
     outgoingLight=outgoingLight*.82+diffuseColor.rgb*(gcol*pass*(.12+3.6*orient)+bounce*(.19+.27*abs(norm.x))*(1.-smoothstep(6.3,9.,pt.y))+.38*smoothstep(7.,11.,pt.y));
    `:`
     vec3 rayToSun=vec3(-1.,.19+tim*.63,-.67+tim*1.33);
     vec3 wnd=pt+rayToSun*(pt.x+${id==='wood'?'3.1':'1.62'});
     float stripe=abs(fract(wnd.z/${id==='wood'?'1.5':'1.'})-.5);
     float pane=(1.-smoothstep(.30,.38,stripe))*smoothstep(.68,.85,wnd.y)*(1.-smoothstep(2.5,3.18,wnd.y));
     outgoingLight=outgoingLight*.87+diffuseColor.rgb*vec3(1.,.69,.35)*pane*(.056+3.6*max(0.,dot(norm,normalize(rayToSun))));
    `}
    #include <opaque_fragment>`)
  }
 })
}
function frame(item){
 const b=new T.Box3().setFromObject(group),v=b.getCenter(new T.Vector3()),l=b.getSize(new T.Vector3())
 shade.visible=!['wood','teresa','nave','chains','museum'].includes(item.id)
 shade.position.set(v.x,b.min.y-.004,v.z)
 shade.scale.set(1.63*l.x,1.68*l.z,1.)
 sceneScale=Math.max(l.x,l.y,l.z)
 foot.position.set(v.x,b.min.y-.006*sceneScale,v.z)
 foot.scale.setScalar(sceneScale*6.5);foot.visible=shade.visible
 key.target.position.copy(v);edge.target.position.copy(v)
 const sc=key.shadow.camera,ext=sceneScale*.91
 Object.assign(sc,{left:-ext,right:ext,top:ext,bottom:-ext,near:sceneScale*.13,far:sceneScale*6.6})
 sc.updateProjectionMatrix();key.shadow.normalBias=.0025*sceneScale
 $('#sun').value=item.id==='nave'?56:['wood','teresa'].includes(item.id)?47:24
 illuminate(item)
 camera.fov=34;let a=item.angle*Math.PI/180
 const r=Math.max(l.y*2.18,Math.max(l.x,l.z)*2.16,l.z*1.64)
 camera.position.set(v.x+r*Math.sin(a),v.y+r*.21,v.z+r*Math.cos(a))
 if(['wood','teresa','nave'].includes(item.id)){
  let church=item.id==='nave';camera.position.set(0,church?.49:1.09,church?6.37:4.24)
  v.set(0,church?4.24:2,-5);camera.fov=church?69:65
 }
 if(hanging.has(item.id)){camera.position.set(.19*r,v.y-.38,.98*r);camera.fov=35}
 if(item.id==='cast'){
  const radius=sceneScale*1.54
  v.y-=.14;camera.position.set(.334*radius,v.y+.415*radius,.99*radius)
  camera.fov=38
 }
 if(item.id==='bench'){v.set(0,.72,0);camera.position.set(3.,2.72,8.22);camera.fov=48}

 project()
 controls.target.copy(v)
 controls.update()
 paint()
}

function wireframe(){
 if(!group) return
 const enabled=$('#wire').getAttribute('aria-pressed')==='true'
 group.traverse(node=>{
  if(node.isMesh)node.material.wireframe=enabled
 })
 renderer.shadowMap.needsUpdate=true
 paint()
}

function status(message, retry=false, command=''){
 $('#loading').hidden=!message
 $('#message').textContent=message
 $('#command').hidden=!command
 $('#command').textContent=command
 $('#retry').hidden=!retry
}

async function show(index){
 request?.abort()
 request=new AbortController()
 const {signal}=request
 const item=studies[index]
 activeModel=item
 select.selectedIndex=index
 clear()
 $('#save').hidden=true
 $('fieldset').disabled=true
 $('#title').textContent=item.title
 $('#when').textContent=item.date
 $('#note').textContent=item.note
 $('#mesh-info').textContent=''
 const url='models/'+item.id+'.glb'
 status('Loading '+item.title+'…')
 if(location.protocol==='file:'){
  status('From the project root, run this command and open http://127.0.0.1:8000/',false,'python3 -m http.server --bind 127.0.0.1 8000')
  return
 }
 try{
  const response=await fetch(url,{signal,cache:'no-cache'})
  if(signal.aborted)return
  if(response.status===404){
   status('Generate this study in the project root, then try again.',true,'python3 gaudi.py model '+item.id)
   return
  }
  if(!response.ok)throw new Error('HTTP '+response.status)
  const bytes=await response.arrayBuffer()
  if(signal.aborted)return
  $('#save').href=url
  $('#save').hidden=false
  if(!renderer){
   try{ setup() }
   catch(error){
    status('The viewer requires WebGL 2. You can still download this model.')
    console.warn(error)
    return
   }
  }
  const model=(await new GLTFLoader().parseAsync(bytes,'')).scene
  if(signal.aborted){dispose(model);return}
  materials(model,item.id)
  group=model
  scene.add(group)
  let triangles=0
  group.traverse(node=>{
   if(node.isMesh)triangles+=(node.geometry.index??node.geometry.attributes.position).count/3
  })
  renderer.domElement.setAttribute('aria-label',item.title+' in 3D')
  frame(item)
  wireframe()
  $('#mesh-info').textContent=triangles.toLocaleString('en-US')+' triangles'
  $('fieldset').disabled=false
  status('')
 }catch(error){
  if(signal.aborted)return
  clear()
  status('Could not load '+url+'. Check the local file and try again.',true)
  console.warn(error)
 }
}

const menuLabels = {
 lamp:'Street lamps', wood:'Mataró arches', teresa:'Teresian College',
 museum:'Museum study', chains:'Hanging model', cast:'Porch study',
 bench:'Mosaic bench', schools:'Schools', nave:'Central nave'
}
studies.forEach(({id},i)=>{
 const number=String(i+1).padStart(2,'0')
 select.add(new Option(number+' / '+menuLabels[id]))
})
select.onchange=()=>show(select.selectedIndex)
$('#prev').onclick=()=>show((select.selectedIndex+studies.length-1)%studies.length)
$('#next').onclick=()=>show((select.selectedIndex+1)%studies.length)
$('#retry').onclick=()=>show(select.selectedIndex)
$('#reset').onclick=()=>{if(group)frame(activeModel)}
$('#sun').oninput=()=>{
 if(!group||sunFrame)return
 sunFrame=requestAnimationFrame(()=>{
  sunFrame=0
  if(group){illuminate(activeModel);paint()}
 })
}
$('#wire').onclick=()=>{
 const button=$('#wire')
 button.setAttribute('aria-pressed',button.getAttribute('aria-pressed')!=='true')
 wireframe()
}
// Python's basic file server may return 200 for every Range request.
// Load this small local track once so the native player can seek anywhere.
async function prepareScore() {
 const player=$('.score audio')
 if(location.protocol==='file:')return
 try{
  const response=await fetch(player.src)
  if(!response.ok)return
  const track=await response.blob()
  if(!player.paused||player.currentTime!==0)return
  player.preload='metadata'
  player.src=URL.createObjectURL(track)
 }catch{
  // The original media URL and download link remain available.
 }
}
prepareScore()

const query=new URL(location.href).searchParams.get('model')
const initial=studies.findIndex(item=>item.id===query)
show(initial<0 ? studies.findIndex(item=>item.id==='chains') : initial)
