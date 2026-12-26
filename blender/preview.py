import bpy,sys,os,math; sys.path.insert(0,'blender'); import light
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath='blender/casa.blend'); light.setup(a[0]); light.cycles(24); S=bpy.context.scene
S.cycles.use_denoising=True; S.render.resolution_x=640; S.render.resolution_y=400; S.view_settings.view_transform='AgX'
V={'calle':((3,-15,3),(8,2,3)),'sala':((7.9,4.6,1.6),(12.5,1.6,1.1)),'cocina':((6.2,9.3,1.6),(12,7,1)),'dorm':((7.5,.6,4.9),(13,3.5,4)),'dorm2':((7.9,9.3,4.9),(10.3,6.4,4.1)),'bano':((11.5,5.4,4.9),(13.2,8.8,4)),'terraza':((3.6,9.5,5),(1.6,2,4.1)),'atras':((3,21,5),(9,8,2.5)),'estudio':((4.1,9.6,1.6),(1.2,6.8,1)),'hall':((6.4,.5,4.9),(5.6,9,4.2))}
for k in a[1].split(','):
    p,t=V[k]; c=bpy.data.cameras.new('c'); c.lens=20; o=bpy.data.objects.new('c',c); S.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); S.camera=o
    S.view_settings.exposure=(1.6 if k not in('calle','atras','terraza') else 0) if a[0]=='day' else 1.2
    S.render.filepath=os.path.abspath(f'blender/prev/{a[0]}_{k}.png'); bpy.ops.render.render(write_still=True)
