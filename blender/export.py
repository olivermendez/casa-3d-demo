import bpy,os,json,numpy as np
SC={'day':2.2,'dusk':2.0,'night':2.0}
bpy.ops.wm.open_mainfile(filepath='blender/casa.blend')
for k in('P1','P2','PS'):
    me=bpy.data.objects[k].data
    for c in list(me.color_attributes): me.color_attributes.remove(c)
    for s,sc in SC.items():
        a=np.load(f'bake/{s}_{k}.npy').astype(np.float32).copy(); a[:,:3]=np.cbrt(np.clip(np.nan_to_num(a[:,:3])/sc,0,1)); 
        t=me.attributes.new('_'+s.upper(),'FLOAT_VECTOR','POINT'); t.data.foreach_set('vector',a[:,:3].ravel())
os.makedirs('build',exist_ok=True)
bpy.ops.export_scene.gltf(filepath=os.path.abspath('build/casa_raw.glb'),export_format='GLB',export_attributes=True,export_image_format='JPEG',export_jpeg_quality=82,export_yup=True,export_apply=False,export_tangents=False,export_animations=False,export_vertex_color='NONE')
print('EXPORT',os.path.getsize('build/casa_raw.glb')/1e6)
