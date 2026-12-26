# uso: -- <set> <res> <muestras>  ->  EXR por atlas + npy por vértice
import bpy,sys,os,time; sys.path.insert(0,'blender'); import light, numpy as np
st,res,sp=(sys.argv[sys.argv.index('--')+1:]+['']*3)[:3]; res=int(res); sp=int(sp)
bpy.ops.wm.open_mainfile(filepath='blender/casa.blend'); light.setup(st); light.cycles(sp); S=bpy.context.scene; os.makedirs('bake',exist_ok=True)
for m in bpy.data.materials:
    if not m.use_nodes:continue
    b=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
    if not b:continue
    for k in('Metallic','Normal'):
        for l in list(b.inputs[k].links): m.node_tree.links.remove(l)
    b.inputs['Metallic'].default_value=0; b.inputs['Emission Strength'].default_value=0
def sel(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
B=S.render.bake; B.use_pass_color=False; B.use_pass_direct=True; B.use_pass_indirect=True; B.margin=6; B.margin_type='EXTEND'
for k in('L1','L2','ROOF','SITE'):
    t=time.time(); r=res if k!='ROOF' else res//2; o=bpy.data.objects[k]; sel(o); o.data.uv_layers.active=o.data.uv_layers['LM']
    im=bpy.data.images.new('bk_'+k,r,r,float_buffer=True,alpha=True)
    for m in o.data.materials:
        n=m.node_tree.nodes; x=n.new('ShaderNodeTexImage'); x.image=im
        for q in n:q.select=False
        x.select=True; n.active=x
    bpy.ops.object.bake(type='DIFFUSE',target='IMAGE_TEXTURES')
    a=np.empty(r*r*4,np.float32); im.pixels.foreach_get(a); np.save(f'bake/{st}_{k}.npy',a.reshape(r,r,4).astype(np.float16)); print('BAKED',st,k,round(time.time()-t,1),flush=True)
S.cycles.samples=max(32,sp//2)
for k in('P1','P2','PS'):
    t=time.time(); o=bpy.data.objects[k]; sel(o); c=o.data.color_attributes.new('bk','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=c
    bpy.ops.object.bake(type='DIFFUSE',target='VERTEX_COLORS')
    c=o.data.color_attributes['bk']; a=np.empty(len(c.data)*4,np.float32); c.data.foreach_get('color',a); np.save(f'bake/{st}_{k}.npy',a.reshape(-1,4)); print('BAKED',st,k,round(time.time()-t,1),flush=True)
