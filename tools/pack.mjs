import {NodeIO} from '@gltf-transform/core'; import {ALL_EXTENSIONS} from '@gltf-transform/extensions'
import {dedup,prune,weld,textureCompress,meshopt} from '@gltf-transform/functions'; import {MeshoptEncoder,MeshoptDecoder} from 'meshoptimizer'; import sharp from 'sharp'
await MeshoptEncoder.ready; const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder})
const w0=console.warn;console.warn=()=>{};
const d=await io.read('../build/casa_raw.glb')
// irradiancia por vértice -> 8 bits
for(const m of d.getRoot().listMeshes())for(const p of m.listPrimitives())for(const s of p.listSemantics())if(/^_(DAY|DUSK|NIGHT)$/.test(s)){
  const a=p.getAttribute(s),n=a.getCount(),o=new Uint8Array(n*4),v=[];for(let i=0;i<n;i++){a.getElement(i,v);for(let j=0;j<3;j++)o[i*4+j]=Math.round(Math.min(1,Math.max(0,v[j]))*255);o[i*4+3]=255}
  if(!p.getMaterial()?.getBaseColorTexture()&&!p.getMaterial()?.getNormalTexture())p.setAttribute('TEXCOORD_0',null)
  p.setAttribute(s,d.createAccessor().setType('VEC4').setArray(o).setNormalized(true).setBuffer(d.getRoot().listBuffers()[0]))}
await d.transform(dedup(),weld(),prune({keepAttributes:true}),textureCompress({encoder:sharp,targetFormat:'webp',slots:/^baseColor/,resize:[1024,1024],quality:78}),textureCompress({encoder:sharp,targetFormat:'webp',slots:/^(normal|metallic|occlusion)/,resize:[512,512],quality:80}),meshopt({encoder:MeshoptEncoder,level:'medium',quantizeTexcoord:14,quantizePosition:15}))
await io.write('../web/casa.glb',d); console.log((await import('fs')).statSync('../web/casa.glb').size/1e6,'MB')
