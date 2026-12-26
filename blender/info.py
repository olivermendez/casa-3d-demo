import bpy,glob,os
from mathutils import Vector
for g in sorted(glob.glob('assets/m/*/*.gltf')):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(g))
    print('##',os.path.basename(g))
    for o in bpy.data.objects:
        if o.type=='MESH':
            b=[o.matrix_world@Vector(c) for c in o.bound_box]
            print('  ',o.name,len(o.data.polygons),[round(min(v[i] for v in b),2) for i in range(3)],[round(max(v[i] for v in b),2) for i in range(3)],[m.name for m in o.data.materials])
