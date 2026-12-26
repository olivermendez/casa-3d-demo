import * as THREE from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
import {Reflector} from 'three/addons/objects/Reflector.js'
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js'
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js'
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js'
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js'

// ---- Datos. Coordenadas del plano: x a la derecha, y hacia el fondo, z arriba (metros) ----
const V=(x,y,z)=>new THREE.Vector3(x,z,-y), F2=3.3, EYE=1.6
const COL=await (await fetch('col.json')).json()
// luz: escala con la que se codificó cada horneado; ex/in: exposición fuera y dentro
const SETS={day:{sc:2.2,ex:1.25,in:4.6,led:.12,bg:1,env:.9},dusk:{sc:2,ex:1.6,in:1.6,led:2.2,bg:.8,env:.6},night:{sc:2,ex:1.5,in:1.55,led:2.4,bg:.1,env:.12}}
const ZONES=[
 {id:'calle',n:'Calle',t:'Haz clic en una zona de la casa para entrar',orbit:[7,3,2.6],from:[1.5,-15.5,3.4]},
 {id:'sala',n:'Sala',t:'Ventanal de piso a techo hacia el jardín',node:'sala',look:[12.6,1.9,1.05]},
 {id:'cocina',n:'Cocina y comedor',t:'Isla de mármol, comedor para seis y salida a la piscina',node:'comedor',look:[12.2,8.2,1.1]},
 {id:'estudio',n:'Estudio',t:'Cuarto independiente para trabajar en casa',node:'estudio',look:[1.1,8.5,1.05]},
 {id:'piscina',n:'Piscina',t:'Deck de madera conectado con el comedor',node:'deck',look:[9.8,16.2,.1]},
 {id:'principal',n:'Dormitorio principal',t:'Balcón privado, clóset y baño en suite',node:'principal',look:[13,2.9,F2+.85]},
 {id:'bano',n:'Baño',t:'Tina exenta, doble lavamanos y ducha',node:'bano',look:[13.1,8,F2+.8]},
 {id:'dorm2',n:'Dormitorio 2',t:'Cama doble y escritorio, vista al jardín',node:'dorm2',look:[10,7.2,F2+.75]},
 {id:'terraza',n:'Terraza',t:'Sala exterior bajo pérgola',node:'terraza',look:[2.4,2.4,F2+.8]},
 {id:'n1',n:'Planta 1',t:'Toca un ambiente para entrar',plan:1},
 {id:'n2',n:'Planta 2',t:'Toca un ambiente para entrar',plan:2}]
// grafo de recorrido (pasa por puertas y escalera)
const N={acera:[6.5,-7,1.6],puerta:[6.5,-.8],entrada:[6.6,1.4],hall:[6.75,4.8],sala:[7.75,4.65],comedor:[6.25,9.1],pre:[5.1,8.67],est0:[3.8,8.67],estudio:[3.85,7.0],
 slider:[6.55,10],deck:[6.3,12.6],e0:[6.1,1.9],e1:[5.15,2.35],e2:[5.15,7.15,F2],h2:[6.35,7.65,F2],h1:[6.4,3.2,F2],h0:[5.7,1.3,F2],tp:[4.4,1.25,F2],terraza:[3.75,5.9,F2],tv:[3.85,3.2,F2],
 pd:[7.05,3.17,F2],principal:[7.75,2.75,F2],pm:[10.8,3.85,F2],pb:[12.2,4.4,F2],bano:[12.15,5.45,F2],dd:[7.05,7.67,F2],dorm2:[7.9,9.2,F2],d2:[7.6,7.8,F2]}
const E='acera-puerta puerta-entrada entrada-e0 entrada-hall hall-sala hall-comedor comedor-pre pre-est0 est0-estudio comedor-slider slider-deck e0-e1 e1-e2 e2-h2 h2-h1 h1-h0 h0-tp tp-tv tv-terraza h1-pd pd-principal principal-pm pm-pb pb-bano h2-dd dd-d2 d2-dorm2'.split(' ').map(e=>e.split('-'))
// cajas invisibles para señalar ambientes [zona,x0,y0,z0,x1,y1,z1]
const AREAS=[['sala',4.5,0,0,14,5,2.9],['cocina',4.5,5,0,14,10,2.9],['estudio',0,6,0,4.5,10,2.9],['principal',7,-1.7,F2,14,5,6.1],['bano',11,5,F2,14,10,6.1],['dorm2',7,5,F2,11,10,6.1],['terraza',0,0,F2,4.5,10,5.9],['piscina',5,10.1,-.3,14.1,17.8,.3]]
const zone=Object.fromEntries(ZONES.map(z=>[z.id,z]))

// ---- Escena ----
const $=s=>document.querySelector(s), cv=$('#c'), touch=matchMedia('(pointer:coarse)').matches, calm=matchMedia('(prefers-reduced-motion:reduce)').matches
if(touch)document.body.classList.add('touch')
const R=new THREE.WebGLRenderer({canvas:cv,antialias:false,powerPreference:'high-performance'})
R.toneMapping=THREE.AgXToneMapping; const scene=new THREE.Scene(), cam=new THREE.PerspectiveCamera(50,1,.05,400)
const rt=new THREE.WebGLRenderTarget(1,1,{type:THREE.HalfFloatType,samples:4}), comp=new EffectComposer(R,rt), bloom=new UnrealBloomPass(new THREE.Vector2(1,1),.25,.5,1.2)
comp.addPass(new RenderPass(scene,cam)); comp.addPass(bloom); comp.addPass(new OutputPass())
const pm=new THREE.PMREMGenerator(R), G={}, LM={}, SKY={}, ENV={}, mats=[], leds=[], U={mixv:{value:0},scA:{value:1},scB:{value:1}}
let set='day', prev='day', roomEnv=null, mirror
const bar=$('#bar i'), sizes={}; let done=0
const TOTAL=1+3*5; const tick=()=>{done++;prog(0)}; const prog=f=>bar.style.width=Math.min(100,(done+f*4)/(TOTAL+4)*100)+'%'
const tl=new THREE.TextureLoader(), tex=u=>tl.loadAsync(u)

// Sustituye la luz difusa por la horneada; el entorno solo aporta reflejos
function patch(m,vert){
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,U,m.userData.u)
    if(vert){s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 _day,_dusk,_night;uniform vec3 wA,wB;varying vec3 vA,vB;').replace('#include <begin_vertex>','#include <begin_vertex>\nvA=_day.rgb*wA.x+_dusk.rgb*wA.y+_night.rgb*wA.z;vB=_day.rgb*wB.x+_dusk.rgb*wB.y+_night.rgb*wB.z;')}
    else s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec2 uv1;varying vec2 vL;').replace('#include <begin_vertex>','#include <begin_vertex>\nvL=uv1;')
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float mixv,scA,scB;'+(vert?'varying vec3 vA,vB;':'uniform sampler2D lA,lB;varying vec2 vL;'))
     .replace('#include <lights_fragment_maps>',(vert?'vec3 bA=vA*vA*vA*scA,bB=vB*vB*vB*scB;':'vec3 bA=pow(texture2D(lA,vL).rgb,vec3(3.))*scA,bB=pow(texture2D(lB,vL).rgb,vec3(3.))*scB;')+
     `vec3 bk=mix(bB,bA,mixv);irradiance=bk*PI;iblIrradiance=vec3(0.);
      float occ=max(clamp(dot(bk,vec3(.33))*2.5,.12,1.),metalness*.8);radiance+=min(getIBLRadiance(geometryViewDir,geometryNormal,material.roughness),vec3(4.))*occ;`)}
  m.customProgramCacheKey=()=>vert?'v':'l'
}
const wv=s=>new THREE.Vector3(+(s==='day'),+(s==='dusk'),+(s==='night')); U.wA={value:wv('day')}; U.wB={value:wv('day')}

async function boot(){
  const L=new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder)
  const jobs=[]
  for(const s in SETS){ SKY[s]=tex(`sky/${s}.webp`).then(t=>{t.mapping=THREE.EquirectangularReflectionMapping;t.colorSpace=THREE.SRGBColorSpace;ENV[s]=pm.fromEquirectangular(t).texture;SKY[s]=t;tick()}); jobs.push(SKY[s])
    for(const k of['L1','L2','ROOF','SITE']) jobs.push(tex(`lm/${s}_${k}.webp`).then(t=>{t.flipY=false;t.colorSpace=THREE.NoColorSpace;t.anisotropy=4;t.generateMipmaps=false;t.minFilter=THREE.LinearFilter;LM[s+k]=t;tick()})) }
  const g=await new Promise((ok,no)=>L.load('casa.glb',ok,e=>prog(e.loaded/(e.total||2.2e7)),no)); tick(); await Promise.all(jobs)
  const aniso=R.capabilities.getMaxAnisotropy()
  g.scene.traverse(o=>{ let p=o,k; while(p&&!k){k=/^(L1|L2|ROOF|SITE|P1|P2|PS|GLASS1|GLASS2|GLASSS)/.exec(p.name)?.[0];p=p.parent}
    if(!o.isMesh||!k)return; o.updateMatrixWorld(true); o.userData.g=k; const n=o.material.name.replace(/\.\d+$/,'')
    if(k.startsWith('GLASS')){ o.material=n==='water'?new THREE.MeshStandardMaterial({color:0x0b5a66,transparent:true,opacity:.38,roughness:.04,envMapIntensity:1.4,normalMap:ripple(),normalScale:new THREE.Vector2(.12,.12)}):new THREE.MeshStandardMaterial({color:n==='dark'?0x080909:0x9fb4b4,transparent:n!=='dark',opacity:n==='dark'?1:.1,roughness:n==='dark'?.5:.03,depthWrite:n==='dark'}); if(n==='water')water=o.material; o.renderOrder=2; return }
    const m=o.material=o.material.clone(), vert=k[0]==='P'; m.emissiveIntensity=0; if(m.map)m.map.anisotropy=aniso
    if(vert&&(m.transparent||m.alphaTest||/leaves|botany|calathea|fern/.test(n))){m.transparent=false;m.alphaTest=.45;m.side=THREE.DoubleSide} if(/^leaf/.test(n))m.side=THREE.DoubleSide
    if(n.startsWith('emit'))leds.push([m,n]); if(/globe|glass/.test(n)){m.transparent=false;m.opacity=1;m.emissive.setRGB(1,.86,.68);m.emissiveMap=null;leds.push([m,'globe'])}
    m.userData.u=vert?{}:{lA:{value:LM['day'+k]},lB:{value:LM['day'+k]}}; m.userData.k=k; patch(m,vert); mats.push(m)
  })
  scene.add(g.scene); g.scene.traverse(o=>{if(o.isMesh)(G[o.userData.g]??=[]).push(o)})
  mirror=new Reflector(new THREE.PlaneGeometry(1.7,1),{textureWidth:touch?512:1024,textureHeight:touch?300:600,clipBias:.003}); mirror.position.copy(V(11.083,7.05,F2+1.65)); mirror.rotation.y=Math.PI/2; mirror.visible=false; scene.add(mirror)
  setTime('day',true); resize(); go('calle',true); R.compile(scene,cam); addEventListener('resize',resize); requestAnimationFrame(loop)
  $('#load').style.opacity=0; setTimeout(()=>$('#load').remove(),900); window.__ready=true
}
let water
function ripple(){const n=128,d=new Uint8Array(n*n*4),h=(x,y)=>{let s=0;for(const[a,b,p]of[[2,1,0],[-1,3,2],[3,-2,4],[4,5,1]])s+=Math.sin((a*x+b*y)/n*6.2832+p);return s}
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){const i=(y*n+x)*4;d[i]=128+(h(x+1,y)-h(x-1,y))*110;d[i+1]=128+(h(x,y+1)-h(x,y-1))*110;d[i+2]=255;d[i+3]=255}
  const t=new THREE.DataTexture(d,n,n);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(.9,.9);t.magFilter=t.minFilter=THREE.LinearFilter;t.needsUpdate=true;return t}

// ---- Hora del día ----
let mixT=1
function setTime(s,now){ prev=set; set=s; for(const m of mats)if(m.userData.u.lA){m.userData.u.lB.value=LM[prev+m.userData.k];m.userData.u.lA.value=LM[s+m.userData.k]}
  U.wA.value.copy(wv(s)); U.wB.value.copy(wv(prev)); U.scA.value=SETS[s].sc; U.scB.value=SETS[prev].sc; mixT=now||calm?1:0; U.mixv.value=mixT
  scene.background=SKY[s]; scene.backgroundRotation.y=scene.environmentRotation.y=s==='dusk'?2.2:.6; scene.fog=new THREE.Fog({day:0xb9c6cf,dusk:0x6b5a58,night:0x0c1118}[s],60,140)
  for(const b of document.querySelectorAll('#sets button'))b.setAttribute('aria-pressed',b.dataset.s===s); envs() }
// Reflejos interiores: captura del cuarto donde está el visitante
function envs(){ const S=SETS[set]; scene.environment=ENV[set]; scene.environmentIntensity=S.env
  const inside=mode==='walk'&&indoor(cam.position)
  if(inside){ const old=roomEnv, bg=mirror.visible; mirror.visible=false; const e=R.toneMapping; R.toneMapping=THREE.NoToneMapping; for(const m of mats)m.envMap=null; roomEnv=pm.fromScene(scene,.01,.1,200,{size:128,position:cam.position}); R.toneMapping=e; mirror.visible=bg; old?.dispose() }
  for(const m of mats){ const k=m.userData.k, on=inside&&k!=='SITE'&&k!=='PS'&&k!=='ROOF'; const e=on?roomEnv.texture:null; if(m.envMap!==e){m.envMap=e;m.needsUpdate=true} m.envMapIntensity=on?1:S.env } }

// ---- Cámara: órbita, vuelo, caminar ----
let mode='orbit', cur=null, yaw=0, pitch=0, orb={t:V(7,3,2.6),r:18,a:0,p:.15}, fly=null, lvl=0, exp=1, node=null, plan=0
const vel=new THREE.Vector2(), keys={}, pad=new THREE.Vector2(); let walkTo=null
const indoor=p=>{const x=p.x,y=-p.z,z=p.y;return z>0&&((x>4.4&&x<14.1&&y>0&&y<10&&z<6.1)||(x>0&&x<4.5&&y>6&&y<10&&z<2.9))}
const npos=k=>{const n=N[k];return V(n[0],n[1],(n[2]||0)+(k==='acera'?0:EYE))}
function path(a,b){const q=[[a]],s=new Set([a]);while(q.length){const p=q.shift(),l=p.at(-1);if(l===b)return p;for(const[e,f]of E){const n=e===l?f:f===l?e:null;if(n&&!s.has(n)){s.add(n);q.push([...p,n])}}}return[a,b]}
function nearest(p){let b,d=1e9;for(const k in N){const q=npos(k),e=q.distanceTo(p)+Math.abs(q.y-p.y)*4;if(e<d&&!blocked(p,q)){d=e;b=k}}return b||Object.keys(N).reduce((a,k)=>npos(k).distanceTo(p)+Math.abs(npos(k).y-p.y)*4<npos(a).distanceTo(p)+Math.abs(npos(a).y-p.y)*4?k:a)}
function blocked(a,b){const l=a.y>F2?1:0;for(let i=1;i<20;i++)if(hit(a.x+(b.x-a.x)*i/20,-(a.z+(b.z-a.z)*i/20),l,.05))return true;return false}
function yp(from,to){const d=to.clone().sub(from);return[Math.atan2(-d.x,-d.z),Math.atan2(d.y,Math.hypot(d.x,d.z))]}
function aim(){cam.rotation.set(pitch,yaw,0,'YXZ')}
function orbPos(){const c=Math.cos(orb.p);return new THREE.Vector3(orb.t.x+Math.sin(orb.a)*c*orb.r,orb.t.y+Math.sin(orb.p)*orb.r,orb.t.z+Math.cos(orb.a)*c*orb.r)}
function show(p){plan=p;for(const k of['ROOF'])G[k].forEach(o=>o.visible=!p);for(const k of['L2','P2','GLASS2'])G[k].forEach(o=>o.visible=p!==1);$('#labels').hidden=!p;labels()}
function go(id,now){ const z=zone[id]; if(!z||fly&&fly.id===id)return; cur=id; walkTo=null
  for(const b of document.querySelectorAll('#zones button')){const on=b.dataset.z===id;b.setAttribute('aria-pressed',on);if(on)b.scrollIntoView({behavior:now?'auto':'smooth',inline:'center',block:'nearest'})}
  $('#info b').textContent=z.n; $('#info span').textContent=z.t; $('#info').style.opacity=1; $('#tip').style.opacity=0
  if(z.node&&(mode==='walk')){ const ks=path(nearest(cam.position),z.node), pts=[cam.position.clone(),...ks.map(npos)]; if(pts.length>2&&pts[1].distanceTo(pts[0])<.4)pts.splice(1,1); start(id,pts,z,now); return }
  if(z.node){ show(0) // desde fuera: vuela a la puerta o entra con fundido si la ruta es larga
    const outside=mode==='orbit'&&!wasPlan; if(outside&&['sala','cocina','estudio'].includes(id)){start(id,[cam.position.clone(),V(6.5,-5.5,1.9),...path('puerta',z.node).map(npos)],z,now)} else jump(()=>{mode='walk';place(z)}); wasPlan=false; return }
  const set2=()=>{ mode='orbit'; if(z.plan){show(z.plan);wasPlan=true;const nar=innerWidth/innerHeight<.9;orb={t:V(7,5,z.plan===2?F2:0),r:nar?43:19,a:0,p:1.12}}else{show(0);wasPlan=false;const f=V(...z.from),t=V(...z.orbit),d=f.sub(t);orb={t,r:d.length()*(innerWidth<innerHeight?1.75:1),a:Math.atan2(d.x,d.z),p:Math.asin(d.y/d.length())}} document.body.classList.remove('in'); mirror.visible=false; fov(z.plan?42:50); cam.position.copy(orbPos()); cam.lookAt(orb.t); envs() }
  now?set2():jump(set2) }
let wasPlan=false
function place(z){cam.position.copy(npos(z.node));[yaw,pitch]=yp(cam.position,V(...z.look));aim();arrive()}
function arrive(){mode='walk';fly=null;lvl=cam.position.y>F2?1:0;document.body.classList.add('in');fov(innerWidth<innerHeight?78:64);mirror.visible=lvl===1;exp=-1;envs()}
function jump(f){fly={id:cur,wait:1};const el=$('#fade');el.style.transition='opacity .35s';el.style.opacity=1;setTimeout(()=>{fly=null;f();exp=-1;requestAnimationFrame(()=>el.style.opacity=0)},calm?0:370)}
function start(id,pts,z,now){ if(now||calm){jump(()=>place(z));return}
  const c=new THREE.CatmullRomCurve3(pts,false,'centripetal'), L=c.getLength(); fly={id,c,L,t:0,d:Math.min(6.5,Math.max(1.4,L/5.2)),z,q0:cam.quaternion.clone(),end:yp(npos(z.node),V(...z.look))}; document.body.classList.add('in'); mirror.visible=true; fov(innerWidth<innerHeight?78:64) }
let fovT=50; const fov=v=>{fovT=v}
const qa=new THREE.Quaternion(), qb=new THREE.Quaternion(), eu=new THREE.Euler(0,0,0,'YXZ')
function step(dt,time){
  if(fly&&fly.c){ fly.t=Math.min(1,fly.t+dt/fly.d); const u=fly.t, e=u*u*(3-2*u); cam.position.copy(fly.c.getPointAt(e)); const ah=fly.c.getPointAt(Math.min(1,e+1.8/fly.L)), [y,p]=yp(cam.position,ah)
    eu.set(p*.5,y,0); if(ah.distanceTo(cam.position)>.05)qa.setFromEuler(eu),fly.q=qa.clone(); eu.set(fly.end[1],fly.end[0],0); qb.setFromEuler(eu); const w=THREE.MathUtils.smoothstep(e,.62,1), q=(fly.q||qa).clone().slerp(qb,w)
    cam.quaternion.slerp(q,1-Math.exp(-dt*(4+w*10))); if(fly.t>=1){cam.quaternion.copy(qb);[pitch,yaw]=[fly.end[1],fly.end[0]];aim();arrive()} }
  else if(mode==='orbit'){ if(!drag&&!plan&&!calm&&time-lastTouch>4)orb.a+=dt*.025; cam.position.lerp(orbPos(),1-Math.exp(-dt*9)); cam.lookAt(orb.t) }
  else if(!fly){ let f=(keys.KeyW||keys.ArrowUp?1:0)-(keys.KeyS||keys.ArrowDown?1:0)-pad.y, s=(keys.KeyD?1:0)-(keys.KeyA?1:0)+pad.x; if(keys.ArrowLeft)yaw+=dt*1.6; if(keys.ArrowRight)yaw-=dt*1.6
    if(f||s)walkTo=null; let dx=-Math.sin(yaw)*f+Math.cos(yaw)*s, dy=Math.cos(yaw)*f+Math.sin(yaw)*s
    if(walkTo){dx=walkTo.x-cam.position.x;dy=-(walkTo.z-cam.position.z);const l=Math.hypot(dx,dy);if(l<.12)walkTo=null;const k=Math.min(1,l*1.6)/(l||1);dx*=k;dy*=k}
    vel.lerp(new THREE.Vector2(dx,dy).clampLength(0,1),1-Math.exp(-dt*9)); const v=2.3*dt, x=cam.position.x, y=-cam.position.z; let nx=x+vel.x*v, ny=y+vel.y*v
    if(hit(nx,y,lvl,.2))nx=x; if(hit(nx,ny,lvl,.2))ny=y; if(walkTo&&nx===x&&ny===y)walkTo=null
    const g=ground(nx,ny); if(g===null){nx=x;ny=y}else cam.position.y+=(g+EYE-cam.position.y)*(1-Math.exp(-dt*12)); cam.position.x=nx; cam.position.z=-ny; aim()
    if(vel.length()>.2)$('#info').style.opacity=0 }
  if(Math.abs(cam.fov-fovT)>.05){cam.fov+=(fovT-cam.fov)*(1-Math.exp(-dt*3));cam.updateProjectionMatrix()}
  if(mixT<1){mixT=Math.min(1,mixT+dt/1.1);U.mixv.value=mixT*mixT*(3-2*mixT)}
  const S=SETS[set], inn=indoor(cam.position)||plan, T=inn?S.in*(plan?.8:1):S.ex; exp=exp<0?T:exp+(T-exp)*(1-Math.exp(-dt*2.2)); R.toneMappingExposure=exp; scene.backgroundIntensity=S.bg*S.ex/exp*(inn&&set==='day'?1.5:1)
  for(const[m,n]of leds){m.emissiveIntensity+=((n==='emit_led'?S.led*1.3:n==='globe'?.05+S.led*.1:S.led)-m.emissiveIntensity)*(1-Math.exp(-dt*3))}
  if(water&&!calm)water.normalMap.offset.set(time*.012,time*.009)
}
function hit(x,y,l,r){ if(onStair(x,y))return x<4.6+r||x>5.68-r*.4&&y>2.8; for(const c of COL)if(c[0]===l&&x>c[1]-r&&x<c[3]+r&&y>c[2]-r&&y<c[4]+r)return true; return false }
const onStair=(x,y)=>x>4.6&&x<5.72&&y>2.5&&y<7.1&&(lvl===1||y<4.4||cam.position.y>EYE+.6)
function ground(x,y){ if(onStair(x,y)){const g=(y-2.5)/4.6*F2;lvl=g>F2*.55?1:0;return g} if(lvl){return x>-.1&&x<14.1&&y>-1.7&&y<10?F2:null} return x>-3&&x<17&&y>-6&&y<19?(y<0||y>13.7?-.05:0):null }

// ---- Entrada ----
let drag=null, lastTouch=0, moved=0; const ptr=new Map(); let pinch=0; const ray=new THREE.Raycaster(), m2=new THREE.Vector2()
const boxes=AREAS.map(a=>({z:a[0],p:a[3]>=F2?2:1,b:new THREE.Box3().setFromPoints([V(a[1],a[2],a[3]),V(a[4],a[5],a[6])])}))
const pick=e=>{m2.set(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2);ray.setFromCamera(m2,cam);let b=null,d=1e9;const v=new THREE.Vector3();for(const x of boxes){if(plan&&(x.p!==plan||x.z==='piscina'))continue;if(ray.ray.intersectBox(x.b,v)){const l=v.distanceTo(cam.position);if(l<d){d=l;b=x.z}}}return b}
cv.addEventListener('pointerdown',e=>{cv.setPointerCapture(e.pointerId);ptr.set(e.pointerId,[e.clientX,e.clientY]);drag=1;moved=0;pinch=0;cv.classList.add('drag')})
cv.addEventListener('pointermove',e=>{ lastTouch=performance.now()/1000; const p=ptr.get(e.pointerId)
  if(!p){ if(mode==='orbit'&&!fly&&!touch){const z=pick(e),t=$('#tip');cv.classList.toggle('hit',!!z);t.style.opacity=z?1:0;if(z){t.textContent=zone[z].n;t.style.left=Math.max(90,Math.min(innerWidth-90,e.clientX))+'px';t.style.top=Math.max(70,e.clientY)+'px'}} return }
  const dx=e.clientX-p[0],dy=e.clientY-p[1]; p[0]=e.clientX;p[1]=e.clientY; moved+=Math.abs(dx)+Math.abs(dy)
  if(ptr.size===2){const[a,b]=[...ptr.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(pinch)zoom(pinch/d);pinch=d;return}
  if(moved<5||fly)return
  if(mode==='orbit'){orb.a-=dx*.005;orb.p=Math.max(.03,Math.min(1.5,orb.p+dy*.004))}else{const k=.0032*(touch?1.4:1);yaw+=dx*k;pitch=Math.max(-1.2,Math.min(1.2,pitch+dy*k))} })
const up=e=>{ if(!ptr.delete(e.pointerId))return; if(!ptr.size){drag=null;cv.classList.remove('drag')} if(e.type==='pointercancel'||moved>=6||fly)return
  if(mode==='orbit'){const z=pick(e);if(z)go(z)}else{ m2.set(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2);ray.setFromCamera(m2,cam);const d=ray.ray.direction;if(d.y<-.04){const h=cam.position.y-EYE,t=(h-cam.position.y)/d.y;if(t<9)walkTo=ray.ray.at(t,new THREE.Vector3())} } }
cv.addEventListener('pointerup',up); cv.addEventListener('pointercancel',up)
const zoom=k=>{if(mode==='orbit')orb.r=Math.max(plan?9:9,Math.min(48,orb.r*k))}
cv.addEventListener('wheel',e=>{e.preventDefault();if(mode==='orbit')zoom(Math.exp(e.deltaY*.001));else fov(Math.max(40,Math.min(80,fovT+e.deltaY*.03)))},{passive:false})
addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey)return;keys[e.code]=1;if(e.code==='Escape')go('calle');if(e.code.startsWith('Arrow')&&mode==='walk')e.preventDefault()}); addEventListener('keyup',e=>keys[e.code]=0); addEventListener('blur',()=>{for(const k in keys)keys[k]=0})
{const P=$('#pad'),i=P.firstElementChild,mv=e=>{const r=P.getBoundingClientRect();pad.set((e.clientX-r.left-52)/40,(e.clientY-r.top-52)/40).clampLength(0,1);i.style.transform=`translate(${pad.x*32}px,${pad.y*32}px)`};P.onpointerdown=e=>{P.setPointerCapture(e.pointerId);mv(e)};P.onpointermove=e=>{if(P.hasPointerCapture(e.pointerId))mv(e)};P.onpointerup=P.onpointercancel=()=>{pad.set(0,0);i.style.transform=''}}
$('#zones').innerHTML=ZONES.map(z=>`<button data-z="${z.id}">${z.n}</button>`).join(''); $('#zones').onclick=e=>{const b=e.target.closest('button');if(b)go(b.dataset.z)}
$('#sets').onclick=e=>{const b=e.target.closest('button');if(b&&b.dataset.s!==set)setTime(b.dataset.s)}
// etiquetas de la planta
const LB=AREAS.filter(a=>a[0]!=='piscina').map(a=>{const b=document.createElement('button');b.className='lbl';b.textContent=zone[a[0]].n;b.onclick=()=>go(a[0]);$('#labels').append(b);return{b,p:a[3]>=F2?2:1,v:V((a[1]+a[4])/2,(a[2]+a[5])/2,a[3]+1)}})
function labels(){for(const l of LB){l.b.hidden=l.p!==plan;l.b.style.display=l.p===plan?'':'none';if(l.p===plan){const v=l.v.clone().project(cam);l.b.style.transform=`translate(calc(${((v.x+1)/2*innerWidth).toFixed(1)}px - 50%),calc(${((1-v.y)/2*innerHeight).toFixed(1)}px - 50%))`}}}

let dpr=Math.min(devicePixelRatio,touch?1.5:2), slow=0
function resize(){R.setPixelRatio(dpr);R.setSize(innerWidth,innerHeight,false);comp.setPixelRatio(dpr);comp.setSize(innerWidth,innerHeight);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();if(mode==='walk')fov(innerWidth<innerHeight?78:64)}
const ck=new THREE.Clock(); function loop(){requestAnimationFrame(loop);const raw=ck.getDelta(),dt=Math.min(.05,raw);step(dt,performance.now()/1000);if(plan)labels();comp.render()
  if(raw<.5){slow=slow*.97+raw*.03;if(slow>.03&&dpr>1&&!window.__test){dpr=Math.max(1,dpr-.25);slow=0;resize()}}}
window.__casa={go,setTime,get s(){return{mode,cur,fly:!!fly,pos:cam.position.toArray(),lvl,info:R.info.render}},keys,cam,hit,blocked,N,path,npos}
boot().catch(e=>{console.error(e);$('#load p').textContent='No se pudo cargar la casa. Recarga la página.'})
