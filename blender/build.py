# Construye la casa completa. Unidades: metros, Z arriba, fachada mirando a -Y.
import bpy, bmesh, math, random, os, json
from mathutils import Vector, Matrix
R=os.path.abspath('.'); random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
G={k:[] for k in('L1','L2','ROOF','SITE','P1','P2','PS','GLASS1','GLASS2','GLASSS')}
COL=[]   # colisiones: nivel,x0,y0,x1,y1
F2=3.3; UVB=[]
# ---------- materiales ----------
M={}
def img(p,nc=False):
    i=bpy.data.images.load(p,check_existing=True)
    if nc:i.colorspace_settings.name='Non-Color'
    return i
def mat(name,col=(1,1,1),rough=.6,metal=0,diff=None,nor=None,rgh=None,scale=1,ns=1,emit=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links
    b=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    def T(p,nc):
        t=n.new('ShaderNodeTexImage'); t.image=img(p,nc); return t
    if diff: l.new(T(diff,0).outputs[0],b.inputs['Base Color'])
    if nor:
        k=n.new('ShaderNodeNormalMap'); k.inputs[0].default_value=ns; l.new(T(nor,1).outputs[0],k.inputs[1]); l.new(k.outputs[0],b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=1
    m['s']=scale; M[name]=m; return m
t=lambda n,k:f'{R}/assets/t/{n}_{k}.jpg'
def ph(name,n,scale,rough=.6,ns=1): mat(name,rough=rough,diff=t(n,'diff'),nor=t(n,'nor'),scale=scale,ns=ns)
mat('wall',(.80,.785,.755),.9); mat('stucco',(.80,.785,.755),.9,nor=t('white_stucco','nor'),scale=2.5,ns=.5)
mat('ceil',(.86,.855,.84),.95); mat('dark',(.03,.032,.035),.45,.6); mat('black',(.012,.012,.014),.2)
mat('steel',(.55,.55,.55),.28,1); mat('gold',(.55,.38,.18),.3,1); mat('white',(.82,.82,.80),.35); mat('ceramic',(.88,.88,.87),.12)
mat('tile',rough=.32,diff=f'{R}/assets/x/tile.jpg',scale=2.4)
ph('oakfloor','laminate_floor_02',2.4,.5,.6); ph('oak','white_oak_veneer',1.6,.55); ph('teak','teak_veneer',1.6,.6); ph('walnut','walnut_veneer',1.6,.5)
ph('wtile','long_white_tiles',1.8,.25); ph('asphalt','clean_asphalt',4,.9); mat('deck',rough=.7,diff=f'{R}/assets/x/deck.jpg',nor=t('wood_floor_deck','nor'),scale=2.2)
mat('grass',rough=1,diff=f'{R}/assets/x/grass.jpg',scale=3.2); mat('marble',rough=.16,diff=f'{R}/assets/x/marble.jpg',scale=2.6)
mat('concrete',(.52,.51,.49),.85,nor=t('white_stucco','nor'),scale=3,ns=.4); mat('curb',(.62,.61,.59),.9)
for k in('beige','grey','green','white','terra'): mat('fab_'+k,rough=.95,diff=f'{R}/assets/x/fab_{k}.jpg',nor=t('rough_linen','nor'),scale=.6,ns=.7)
mat('art1',rough=.8,diff=f'{R}/assets/x/art1.jpg',scale=0); mat('art2',rough=.8,diff=f'{R}/assets/x/art2.jpg',scale=0)
mat('pooltile',(.16,.47,.52),.3); mat('soil',(.07,.045,.03),1); mat('trunk',(.23,.17,.12),.95)
mat('leaf',(.055,.13,.03),.6); mat('leaf2',(.085,.17,.04),.6); mat('screen',(.01,.012,.016),.12)
mat('emit_led',(1,.8,.55),.5,emit=(1,.72,.42)); mat('emit_lamp',(1,.93,.85),.5,emit=(1,.78,.52))
mat('glass',(.75,.85,.85),.03); mat('water',(.05,.35,.4),.03); mat('mirror',(.9,.9,.9),.02,1)
# ---------- primitivas ----------
def reg(g,o,m):
    o.data.materials.clear(); o.data.materials.append(M[m]); G[g].append(o); return o
def box(g,m,x0,y0,z0,x1,y1,z1,bev=0,seg=2,col=None,puff=0):
    me=bpy.data.meshes.new('b'); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    s=(x1-x0,y1-y0,z1-z0)
    for v in bm.verts: v.co=Vector(((v.co.x+.5)*s[0]+x0,(v.co.y+.5)*s[1]+y0,(v.co.z+.5)*s[2]+z0))
    if puff:
        bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=5,use_grid_fill=True); c=Vector(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
        ax=s.index(min(s))
        for v in bm.verts:
            u=[(v.co[i]-c[i])/(s[i]/2) for i in range(3)]; k=1
            for i in range(3):
                if i!=ax:k*=(1-abs(u[i])**3)
            v.co[ax]+=(1 if u[ax]>0 else -1)*puff*k-(u[ax]*s[ax]/2*.45*(1-min(1,k*3)))
        bmesh.ops.smooth_vert(bm,verts=bm.verts[:],factor=.5,use_axis_x=1,use_axis_y=1,use_axis_z=1)
    elif bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,min(s)*.49),segments=seg,profile=.5,affect='EDGES')
    bm.normal_update(); bm.to_mesh(me); bm.free()
    if bev or puff:
        for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new('b',me); bpy.context.scene.collection.objects.link(o)
    if puff: g={'L1':'P1','L2':'P2'}[g]; UVB.append(o)
    reg(g,o,m)
    if col is not None: COL.append([col,x0,y0,x1,y1])
    return o
def cyl(g,m,x,y,z0,z1,r,r2=None,n=24,axis='z'):
    me=bpy.data.meshes.new('c'); bm=bmesh.new(); h=z1-z0
    bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h)
    if axis=='x': bmesh.ops.rotate(bm,verts=bm.verts[:],matrix=Matrix.Rotation(math.pi/2,3,'Y'))
    if axis=='y': bmesh.ops.rotate(bm,verts=bm.verts[:],matrix=Matrix.Rotation(math.pi/2,3,'X'))
    c={'z':(x,y,z0+h/2),'x':(z0+h/2,x,y),'y':(x,z0+h/2,y)}[axis]
    bmesh.ops.translate(bm,verts=bm.verts[:],vec=c); bm.to_mesh(me); bm.free()
    for p in me.polygons:p.use_smooth=len(p.vertices)==4
    o=bpy.data.objects.new('c',me); bpy.context.scene.collection.objects.link(o); return reg(g,o,m)
def rot(objs,deg,c):
    m=Matrix.Translation((*c,0))@Matrix.Rotation(math.radians(deg),4,'Z')@Matrix.Translation((-c[0],-c[1],0))
    for o in objs:o.data.transform(m)
# muro recto con vanos: ops=[(a,b,zb,zt,tipo)]  tipo: 'v' ventana, 'd' puerta abierta, 's' corrediza abierta
def wall(g,axis,c,a,b,z,h,th,ops=(),m='wall'):
    lv=0 if z<3 else 1; H=th/2
    def B(s0,s1,z0,z1,col):
        if s1-s0<.001 or z1-z0<.001:return
        q=(s0,c-H,s1,c+H) if axis=='x' else (c-H,s0,c+H,s1)
        box(g,m,q[0],q[1],z+z0,q[2],q[3],z+z1)
        if col:COL.append([lv,*q])
    p=a
    for s0,s1,zb,zt,k in sorted(ops):
        B(p,s0,0,h,1); B(s0,s1,0,zb,0); B(s0,s1,zt,h,0); p=s1; frame(g,axis,c,s0,s1,z+zb,z+zt,k,lv,th)
    B(p,b,0,h,1)
def P(axis,c0,c1,s0,s1): return (s0,c0,s1,c1) if axis=='x' else (c0,s0,c1,s1)
def frame(g,axis,c,s0,s1,z0,z1,k,lv,th):
    gl='GLASS1' if lv==0 else 'GLASS2'; w=.05; d=.05
    def b(m,a0,a1,q0,q1,off=0,dd=d,gg=g):
        q=P(axis,c+off-dd/2,c+off+dd/2,a0,a1); box(gg,m,q[0],q[1],q0,q[2],q[3],q1)
    if k=='d':   # marco de madera, paso libre
        for a0,a1 in((s0,s0+.04),(s1-.04,s1)): b('oak',a0,a1,z0,z1-.04,0,th+.03)
        b('oak',s0,s1,z1-.04,z1,0,th+.03); return
    b('dark',s0,s1,z0,z0+w*.6); b('dark',s0,s1,z1-w,z1); b('dark',s0,s0+w,z0+w*.6,z1-w); b('dark',s1-w,s1,z0+w*.6,z1-w)
    n=max(1,round((s1-s0)/1.35)); st=(s1-s0)/n
    op=None
    if k[0]=='s': op=int(k[1:]) if len(k)>1 else n-1
    for i in range(n):
        a0=s0+i*st;a1=a0+st
        if i: b('dark',a0-w/2,a0+w/2,z0+w*.6,z1-w)
        if i==op:continue
        b('glass',a0+.01,a1-.01,z0+.02,z1-.02,0,.012,gl)
        COL.append([lv,*P(axis,c-.06,c+.06,a0,a1)])
    if op is not None: # hoja corrida detrás de la vecina
        j=op-1 if op else 1; a0=s0+j*st+.06;a1=a0+st
        b('glass',a0,a1-.12,z0+.04,z1-.06,.07,.012,gl)
        for e in(a0,a1-.17): b('dark',e,e+w,z0+.03,z1-w,.07,.03)
def rail(axis,c,a,b,z,g='L2',lv=1,h=1.0):
    q=P(axis,c-.008,c+.008,a,b); box('GLASS2',"glass",q[0],q[1],z+.02,q[2],q[3],z+h)
    q=P(axis,c-.025,c+.025,a,b); box(g,'dark',q[0],q[1],z+h,q[2],q[3],z+h+.03); box(g,'dark',q[0],q[1],z,q[2],q[3],z+.05)
    COL.append([lv,*P(axis,c-.06,c+.06,a,b)])
# ---------- props importados ----------
def prop(g,name,x,y,z=0,r=0,s=1,only=None,dec=1,col=None,center=True):
    bpy.ops.object.select_all(action='DESELECT'); before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{R}/assets/m/{name}/{name}.gltf')
    new=[o for o in bpy.data.objects if o not in before]; keep=[]
    for o in new:
        if o.type!='MESH':continue
        if only and not any(o.name.split('.')[0].endswith(k) for k in only): continue
        if name.startswith('potted_plant') and any(k in o.name for k in('pebbles','_dirt','_stem')): ratio=.06 if 'stem' not in o.name else .3
        else: ratio=dec
        me=o.data; me.transform(o.matrix_world)
        if ratio<1 or o.modifiers:
            q=bpy.data.objects.new('q',me); bpy.context.scene.collection.objects.link(q); d=q.modifiers.new('d','DECIMATE'); d.ratio=ratio
            me=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q)
        keep.append(me)
    c=Vector((0,0,0))
    if only and center:
        vs=[v.co for m in keep for v in m.vertices]; c=Vector(((min(v.x for v in vs)+max(v.x for v in vs))/2,(min(v.y for v in vs)+max(v.y for v in vs))/2,0))
    T=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(r),4,'Z')@Matrix.Scale(s,4)@Matrix.Translation(-c); out=[]
    for me in keep:
        me.transform(T); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); G[g].append(o); out.append(o)
    for o in new: bpy.data.objects.remove(o,do_unlink=True)
    if col is not None:
        vs=[v.co for m in keep for v in m.vertices]; COL.append([col,min(v.x for v in vs),min(v.y for v in vs),max(v.x for v in vs),max(v.y for v in vs)])
    return out
# ================= NIVEL 1 =================
box('L1','tile',4.5,0,-.12,14,10,0); box('L1','oakfloor',0,6,-.12,4.5,10,0); box('L1','concrete',0,0,-.12,4.5,6,-.02)
wall('L1','x',0,4.4,14.1,0,2.9,.2,[(5.95,7.05,0,2.45,'d'),(8,13.4,0,2.6,'v')])
wall('L1','y',4.5,.1,9.9,0,2.9,.2,[(8.2,9.15,0,2.2,'d')])
wall('L1','y',14,.1,9.9,0,2.9,.2,[(6.6,8.6,1.15,2.3,'v')])
wall('L1','x',10,-.1,14.1,0,2.9,.2,[(.9,3.6,.5,2.4,'v'),(5.95,9.6,0,2.55,'s0')])
wall('L1','x',6,.1,4.4,0,2.9,.2); wall('L1','y',0,-.1,9.9,0,2.9,.2,[(6.9,9.1,.9,2.3,'v')])
# puerta principal pivotante abierta
o=[box('L1','teak',5.99,.02,.02,7.0,.07,2.4),box('L1','dark',6.9,-.04,.5,6.93,-.01,2.0)]; rot(o,82,(6.0,.05))
# revestimiento de madera de la entrada
box('L1','teak',4.41,-.14,0,5.9,-.1,2.9); 
for i in range(11): box('L1','dark',4.5+i*.135,-.143,0,4.506+i*.135,-.1405,2.9)
# escalera
N=17; rise=F2/N; run=4.6/N
for i in range(N-1):
    y=2.5+i*run; z=(i+1)*rise; box('L1','oak',4.62,y-.02,z-.06,5.7,y+run+.01,z,.008,1)
box('L1','wall',4.6,2.52,0,5.66,2.5+run,rise-.06)
for x in(5.60,):  # zanca metálica
    b=box('L1','dark',x,2.4,-.12,x+.05,2.4+math.hypot(4.6,F2),.06); b.data.transform(Matrix.Translation((0,2.45,.03))@Matrix.Rotation(math.atan2(F2,4.6),4,'X')@Matrix.Translation((0,-2.4,0)))
b=box('GLASS1','glass',5.72,2.4,.12,5.732,2.4+math.hypot(4.6,F2),1.0); b.data.transform(Matrix.Translation((0,2.45,.12))@Matrix.Rotation(math.atan2(F2,4.6),4,'X')@Matrix.Translation((0,-2.4,0)))
b=box('L1','dark',5.705,2.4,1.0,5.745,2.4+math.hypot(4.6,F2),1.04); b.data.transform(Matrix.Translation((0,2.45,.12))@Matrix.Rotation(math.atan2(F2,4.6),4,'X')@Matrix.Translation((0,-2.4,0)))
COL.append([0,5.68,2.75,5.76,7.1]); COL.append([0,4.6,6.2,5.7,7.1])
# sala
box('L1','fab_beige',8.2,.75,.003,12.6,4.55,.018)
def sofa(g,x,y,z,L,fab,lv,rotd=0,pil='fab_terra'):
    D=.98; o=[]
    o+=[box(g,fab,x,y,z+.12,x+D,y+L,z+.30,.03,3),box(g,fab,x,y+.0,z+.28,x+.22,y+L,z+.74,.07,4)]
    o+=[box(g,fab,x,y,z+.28,x+D,y+.2,z+.58,.06,4),box(g,fab,x,y+L-.2,z+.28,x+D,y+L,z+.58,.06,4)]
    n=max(1,round((L-.4)/.85)); w=(L-.4)/n
    for i in range(n):
        o.append(box(g,fab,x+.2,y+.2+i*w+.005,z+.29,x+D+.02,y+.2+(i+1)*w-.005,z+.46,.05,4))
        b=box(g,fab,x+.2,y+.22+i*w,z+.45,x+.38,y+.18+(i+1)*w,z+.84,puff=.05); o.append(b)
    for q,m in((.28,pil),(L-.72,'fab_white')):
        b=box(g,m,x+.40,y+q,z+.46,x+.52,y+q+.44,z+.88,puff=.05); o.append(b)
    for a in(.08,D-.12):
        for q in(.08,L-.12): o.append(box(g,'dark',x+a,y+q,z,x+a+.04,y+q+.04,z+.12))
    if rotd: rot(o,rotd,(x+D/2,y+L/2))
    if lv is not None: 
        if rotd%180: COL.append([lv,x+D/2-L/2,y+L/2-D/2,x+D/2+L/2,y+L/2+D/2])
        else: COL.append([lv,x,y,x+D,y+L])
sofa('L1',8.35,1.2,.018,2.9,'fab_grey',0)
prop('P1','modern_coffee_table_01',10.35,2.65,.018,0,1.05,col=0); prop('P1','modern_wooden_cabinet',13.6,2.6,0,-90,1,col=0,dec=.5)
prop('P1','modern_arm_chair_01',10.1,4.2,.018,12,.88,col=0); prop('P1','modern_arm_chair_01',11.35,4.15,.018,-14,.88,col=0)
box('L1','screen',13.84,1.72,1.05,13.89,3.48,2.04,.008,1)
for i in range(38): box('L1','walnut',13.86,.35+i*.12,0,13.9,.42+i*.12,2.9) if not(1.6<.35+i*.12<3.55) else box('L1','walnut',13.875,.35+i*.12,0,13.9,.42+i*.12,2.9)
prop('P1','potted_plant_01',13.35,4.6,0,30,1.15,dec=.35,col=0); prop('P1','ceramic_vase_01',13.55,1.75,.68,0,.9); prop('P1','wooden_bowl_01',10.35,2.85,.43,20,1)
prop('P1','potted_plant_04',13.55,3.5,.68,0,1); prop('P1','side_table_01',8.75,4.42,.018,90,.8,col=0); prop('P1','potted_plant_04',8.75,4.42,.458,0,1.1)
prop('P1','pachira_aquatica_01',7.55,.55,.38,40,1.0,only=('bark_d','leaves_d'),dec=.8); cyl('L1','white',7.55,.55,0,.42,.17,.23); cyl('L1','soil',7.55,.55,.40,.425,.215)
# lámpara de pie
cyl('L1','dark',8.75,.7,0,.03,.15); cyl('L1','dark',8.75,.7,.03,1.5,.012,n=10); cyl('L1','emit_lamp',8.75,.7,1.42,1.74,.19,.15)
# consola + cuadro en recibidor
box('L1','oak',4.62,.6,.72,4.95,1.9,.77,.01); box('L1','dark',4.64,.65,0,4.93,.68,.72); box('L1','dark',4.64,1.82,0,4.93,1.85,.72)
def art(g,m,axis,c,a0,a1,z0,z1,face):
    q=P(axis,min(c,c+face*.03),max(c,c+face*.03),a0-.02,a1+.02); box(g,'dark',q[0],q[1],z0-.02,q[2],q[3],z1+.02)
    e=c+face*.033; me=bpy.data.meshes.new('a')
    pts=[(e,a0,z0),(e,a1,z0),(e,a1,z1),(e,a0,z1)] if axis=='y' else [(a0,e,z0),(a1,e,z0),(a1,e,z1),(a0,e,z1)]
    uv=[(0,0),(1,0),(1,1),(0,1)]
    if (axis=='y' and face<0) or (axis=='x' and face>0): pts=[pts[1],pts[0],pts[3],pts[2]]
    me.from_pydata(pts,[],[(0,1,2,3)]); u=me.uv_layers.new(name='UVMap')
    for i in range(4):u.data[i].uv=uv[i]
    o=bpy.data.objects.new('a',me); bpy.context.scene.collection.objects.link(o); reg(g,o,m)
art('L1','art1','y',4.6,.8,1.7,1.15,2.35,1)
prop('P1','ceramic_vase_01',4.78,.9,.77,0,.7)
# comedor
box('L1','fab_white',6.55,5.35,.003,9.25,8.55,.015)
box('L1','walnut',7.4,5.85,.71,8.4,8.05,.755,.012); 
for y in(6.25,7.65): box('L1','dark',7.62,y-.03,.015,8.18,y+.03,.05); box('L1','dark',7.86,y-.03,.05,7.94,y+.03,.71)
COL.append([0,7.35,5.8,8.45,8.1])
def chair(g,x,y,z,r,fab):
    o=[box(g,fab,x-.23,y-.23,z+.40,x+.23,y+.23,z+.49,.03,3),box(g,fab,x-.22,y+.17,z+.47,x+.22,y+.24,z+.84,.03,3)]
    for a in(-.19,.16):
        for b in(-.19,.17): o.append(box(g,'oak',x+a,y+b,z,x+a+.03,y+b+.03,z+.41))
    rot(o,r,(x,y))
for y in(6.25,6.95,7.65): chair('L1',7.1,y,.015,90,'fab_green'); chair('L1',8.7,y,.015,-90,'fab_green')
COL.append([0,6.85,6.0,8.95,7.9])
prop('P1','wooden_bowl_01',7.9,6.9,.755,0,1.4)
for y in(6.35,7.55): prop('P1','modern_ceiling_lamp_01',7.9,y,1.73,0,1)
# cocina
box('L1','oak',10.1,9.25,.1,13.88,9.88,.88); box('L1','dark',10.1,9.3,0,13.88,9.88,.1); box('L1','oak',13.25,6.0,.1,13.88,9.25,.88); box('L1','dark',13.3,6.0,0,13.88,9.25,.1)
for x in(10.7,11.3,11.9,12.5,13.1): box('L1','dark',x-.003,9.246,.1,x+.003,9.25,.88)
for y in(6.65,7.3,7.95,8.6): box('L1','dark',13.246,y-.003,.1,13.25,y+.003,.88)
box('L1','dark',10.1,9.244,.84,13.25,9.25,.865); box('L1','dark',13.244,6.0,.84,13.25,9.25,.865)
box('L1','marble',11.0,9.22,.88,13.9,9.89,.915); box('L1','marble',13.22,5.98,.88,13.89,9.22,.915)
box('L1','marble',11.0,9.87,.915,13.88,9.9,1.55); 
box('L1','dark',10.1,9.2,0,11.0,9.88,2.35,.006,1); box('L1','steel',10.53,9.17,.9,10.545,9.2,1.8); box('L1','steel',10.565,9.17,.9,10.58,9.2,1.8); box('L1','black',10.548,9.198,.02,10.556,9.2,2.33)
box('L1','oak',11.0,9.52,1.55,13.88,9.9,2.35); box('L1','oak',10.1,9.3,2.36,11.0,9.88,2.9); box('L1','wall',11.0,9.56,2.35,13.88,9.9,2.9)
for x in(11.58,12.16,12.74,13.32): box('L1','dark',x-.003,9.517,1.55,x+.003,9.52,2.35)
box('L1','emit_led',11.05,9.6,1.54,13.85,9.63,1.55)
box('L1','black',11.65,9.33,.916,12.25,9.78,.922); box('L1','steel',13.36,7.2,.917,13.76,7.9,.92); cyl('L1','steel',13.8,7.55,.915,1.25,.014,n=12); box('L1','steel',13.6,7.538,1.235,13.81,7.562,1.255)
COL+= [[0,10.1,9.2,13.9,9.9],[0,13.2,5.98,13.9,9.9]]
box('L1','oak',10.65,7.25,0,12.35,7.95,.88); box('L1','marble',10.55,6.85,.88,12.45,8.0,.93); box('L1','marble',10.55,6.85,0,10.6,8.0,.88); box('L1','marble',12.4,6.85,0,12.45,8.0,.88)
COL.append([0,10.5,6.5,12.5,8.05])
for x in(10.95,11.5,12.05):
    box('L1','fab_beige',x-.19,6.42,.62,x+.19,6.8,.69,.03,3); box('L1','fab_beige',x-.18,6.40,.68,x+.18,6.45,.92,.02,3)
    for a in(-.16,.14):
        for b in(6.44,6.75): box('L1','dark',x+a,b,0,x+a+.02,b+.02,.62)
    box('L1','dark',x-.15,6.445,.22,x+.15,6.455,.235)
for x in(11.0,12.0): cyl('L1','dark',x,7.4,1.95,2.12,.13,.03); cyl('L1','emit_lamp',x,7.4,1.94,1.95,.115); cyl('L1','dark',x,7.4,2.12,2.9,.005,n=6)
prop('P1','potted_plant_04',12.8,9.7,.915,0,1); prop('P1','wooden_bowl_01',11.9,7.4,.93,0,1); prop('P1','potted_plant_02',9.85,9.55,0,60,1,dec=.8)
# estudio
box('L1','walnut',.6,7.0,.72,1.35,8.9,.76,.01); box('L1','dark',.65,7.05,0,1.3,7.08,.72); box('L1','dark',.65,8.82,0,1.3,8.85,.72); COL.append([0,.5,6.9,1.4,9])
prop('P1','mid_century_lounge_chair',1.95,7.95,0,90,.92,dec=.8,col=0)
box('L1','black',.72,7.55,1.0,.75,8.35,1.45,.006,1); box('L1','dark',.68,7.85,.76,.84,8.05,.77); box('L1','dark',.70,7.92,.77,.72,7.98,1.05); box('L1','white',.98,7.72,.76,1.1,8.14,.775)
for z in(.45,.9,1.35,1.8,2.25): box('L1','oak',1.4,6.1,z,4.0,6.4,z+.03)
for x in(1.4,2.68,3.97): box('L1','oak',x,6.1,.1,x+.03,6.4,2.28)
COL.append([0,1.4,6.1,4,6.42])
for z in(.48,.93,1.38,1.83):
    for x0,x1 in((1.46,2.6),(2.74,3.9)):
        x=x0+random.random()*.3
        while x<x1-random.random()*.5:
            w=.02+random.random()*.03;h=.2+random.random()*.12; box('L1',random.choice(['fab_white','fab_terra','fab_green','fab_grey','fab_beige','walnut']),x,6.14,z,x+w,6.14+.17+random.random()*.04,z+h); x+=w+.002
prop('P1','potted_plant_02',4.0,9.5,0,0,1.05,dec=.8); art('L1','art2','y',4.4,6.7,7.9,1.2,2.0,-1)
box('L1','fab_beige',1.5,6.9,.003,3.7,9.2,.015)
# ================= NIVEL 2 (incluye losa / cielo del nivel 1) =================
S0,S1=2.45,7.1
def slab(x0,y0,x1,y1,top,z1=3.3): box('L2','ceil',x0,y0,2.9,x1,y1,3.18); box('L2',top,x0,y0,3.18,x1,y1,z1)
slab(5.75,.1,13.9,9.9,'oakfloor'); slab(4.6,.1,5.75,S0,'oakfloor'); slab(4.6,S1,5.75,9.9,'oakfloor')
box('L2','ceil',.1,-.1,2.9,4.4,9.9,3.1); box('L2','concrete',.0,-.1,3.1,4.4,10.1,3.24); box('L2','deck',.12,.05,3.24,4.4,9.95,3.28)
# canto exterior de losa
box('L2','stucco',4.4,-.1,2.9,14.1,.1,3.3); box('L2','stucco',4.4,9.9,2.9,14.1,10.1,3.3); box('L2','stucco',13.9,.1,2.9,14.1,9.9,3.3); box('L2','stucco',4.4,.1,2.9,4.6,9.9,3.3)
box('L2','stucco',-.1,-.12,2.9,4.4,.02,3.45); box('L2','stucco',-.1,.02,2.9,.1,9.98,3.45); box('L2','stucco',-.1,9.98,2.9,4.4,10.12,3.45)
h2=2.8
wall('L2','x',0,4.4,14.1,F2,h2,.2,[(5,6.6,.3,2.4,'v'),(8.2,13.2,0,2.45,'s1')])
wall('L2','y',4.5,.1,9.9,F2,h2,.2,[(.7,1.8,0,2.3,'d'),(3.6,6.2,.95,2.3,'v')])
wall('L2','y',14,.1,9.9,F2,h2,.2,[(6.2,8.2,1.3,2.3,'v')])
wall('L2','x',10,4.4,14.1,F2,h2,.2,[(5,6.4,.3,2.4,'v'),(7.7,10.3,.8,2.4,'v')])
wall('L2','y',7,.1,9.9,F2,h2,.12,[(2.7,3.65,0,2.2,'d'),(7.2,8.15,0,2.2,'d')])
wall('L2','x',5,7.06,13.9,F2,h2,.12,[(11.75,12.7,0,2.2,'d')]); wall('L2','y',11,5.06,9.9,F2,h2,.12)
rail('y',5.78,S0,S1,F2); rail('x',S0,4.6,5.78,F2)
for i in range(16): box('L2','teak',4.5+i*.155,-.19,2.95,4.55+i*.155,-.11,6.4) if i<16 else 0
# balcón con marco
box('L2','stucco',6.95,-1.7,3.0,14.1,-.1,3.26); box('L2','deck',7.15,-1.68,3.26,13.92,-.1,3.29); box('L2','teak',7.0,-1.66,2.985,14.05,-.12,3.0)
box('L2','stucco',6.95,-1.7,3.26,7.15,-.1,6.1); box('L2','stucco',13.92,-1.7,3.26,14.1,-.1,6.1)
rail('x',-1.62,7.15,13.92,3.29); 
rail('x',.0,.0,4.4,3.4,h=.9); rail('y',.0,.0,10.0,3.4,h=.9); rail('x',10.02,.0,4.4,3.4,h=.9)
COL+=[[1,6.95,-1.7,7.15,-.1],[1,13.9,-1.7,14.1,-.1]]
# dormitorio principal
def bed(g,xh,yc,z,W,L,lv,d,thr):   # cabecera en xh, se extiende hacia d
    X=lambda a,b:(min(xh+d*a,xh+d*b),max(xh+d*a,xh+d*b))
    def B(m,a,b,y0,y1,z0,z1,**k): p=X(a,b); return box(g,m,p[0],yc+y0,z+z0,p[1],yc+y1,z+z1,**k)
    B('oak',.08,L+.06,-W/2-.05,W/2+.05,.08,.3,bev=.015); B('dark',.2,L-.1,-W/2+.1,W/2-.1,0,.08)
    n=5
    for i in range(n): B('fab_beige',0,.1,-W/2-.35+i*(W+.7)/n+.004,-W/2-.35+(i+1)*(W+.7)/n-.004,.1,1.25,bev=.035,seg=3)
    B('fab_white',.1,L,-W/2,W/2,.28,.52,bev=.07,seg=4); B('fab_white',.75,L+.04,-W/2-.05,W/2+.05,.36,.58,bev=.06,seg=4)
    B(thr,L*.62,L*.9,-W/2-.065,W/2+.065,.33,.595,bev=.05,seg=4)
    for s in(-1,1):
        c=s*W/4; B('fab_white',.14,.34,c-W*.21,c+W*.21,.52,.96,puff=.05); B(thr,.34,.48,c-W*.15,c+W*.15,.54,.88,puff=.05)
    p=X(0,L); COL.append([lv,p[0],yc-W/2-.05,p[1],yc+W/2+.05])
box('L2','fab_beige',10.6,.75,F2+.003,13.3,4.25,F2+.016)
bed('L2',13.88,2.5,F2,1.9,2.15,1,-1,'fab_green')
for y in(1.0,4.0):
    box('L2','walnut',13.42,y-.27,F2+.18,13.88,y+.27,F2+.5,.01); box('L2','dark',13.415,y-.26,F2+.335,13.42,y+.26,F2+.342)
    cyl('L2','gold',13.68,y,F2+.5,F2+.75,.02,n=12); cyl('L2','emit_lamp',13.68,y,F2+.72,F2+.94,.13,.09)
    COL.append([1,13.4,y-.3,13.9,y+.3])
box('L2','walnut',7.7,4.35,F2,11.3,4.92,F2+2.5)
for i in range(1,6): box('L2','dark',7.7+i*.6-.004,4.345,F2+.02,7.7+i*.6+.004,4.35,F2+2.48); box('L2','gold',7.7+i*.6-.04,4.33,F2+1.0,7.7+i*.6-.03,4.35,F2+1.3)
COL.append([1,7.7,4.3,11.3,4.95]); prop('P2','mid_century_lounge_chair',8.0,.85,F2,135,.92,dec=.6,col=1)
prop('P2','potted_plant_01',7.45,1.95,F2,0,1,dec=.3); prop('P2','ceiling_fan',10.6,2.5,F2+h2,0,1); art('L2','art2','y',7.06,.75,1.65,F2+1.2,F2+1.8,1)
prop('P2','outdoor_table_chair_set_01',12.9,-.95,3.29,90,.85,dec=.8)
# dormitorio 2
box('L2','fab_white',7.9,6.5,F2+.003,10.6,8.95,F2+.015); bed('L2',10.92,7.7,F2,1.4,2.0,1,-1,'fab_terra')
box('L2','oak',8.2,5.1,F2+.72,9.8,5.65,F2+.75,.008); box('L2','oak',8.2,5.1,F2,8.24,5.65,F2+.72); box('L2','oak',9.76,5.1,F2,9.8,5.65,F2+.72); COL.append([1,8.2,5.06,9.8,5.7])
chair('L2',9.0,5.85,F2,180,'fab_beige'); art('L2','art1','x',5.06,8.65,9.35,F2+1.15,F2+2.1,1)
box('L2','oak',7.1,9.0,F2,7.6,9.85,F2+2.2); prop('P2','side_table_01',10.6,6.45,F2,-90,.85); prop('P2','potted_plant_04',10.6,6.45,F2+.47,0,1); COL.append([1,7.06,9,7.6,9.9])
prop('P2','modern_ceiling_lamp_01',9.0,7.5,F2+1.63,0,1)
# baño
box('L2','marble',11.06,5.06,F2+.001,13.9,9.9,F2+.012); box('L2','marble',12.2,9.875,F2,13.9,9.9,F2+h2); box('L2','marble',13.875,5.06,F2,13.9,9.875,F2+1.3)
box('L2','walnut',11.07,6.1,F2+.42,11.6,8.0,F2+.8,.006,1); box('L2','marble',11.06,6.05,F2+.8,11.65,8.05,F2+.84); COL.append([1,11,6,11.7,8.1])
for y in(6.6,7.5): cyl('L2','ceramic',11.38,y,F2+.84,F2+.96,.15,.2); cyl('L2','gold',11.14,y,F2+.84,F2+1.14,.014,n=12); box('L2','gold',11.13,y-.012,F2+1.13,11.3,y+.012,F2+1.15)
box('L2','mirror',11.065,6.2,F2+1.15,11.08,7.9,F2+2.15); box('L2','emit_led',11.062,6.18,F2+1.13,11.066,7.92,F2+2.17)
def tub(x,y,z):
    me=bpy.data.meshes.new('t'); bm=bmesh.new(); rings=[(0,.0,.0),(0,.30,.68),(.25,.36,.76),(.56,.41,.84),(.58,.40,.83),(.56,.375,.80),(.25,.32,.70),(.16,.26,.6),(.16,0,0)]; rr=[]
    for h,a,b in rings:
        rr.append([bm.verts.new((x+a*math.cos(t*math.tau/40),y+b*math.sin(t*math.tau/40),z+h)) for t in range(40)] if a else [bm.verts.new((x,y,z+h))])
    for A,B in zip(rr,rr[1:]):
        for i in range(40):
            j=(i+1)%40
            if len(A)==1: bm.faces.new((A[0],B[j],B[i]))
            elif len(B)==1: bm.faces.new((A[i],A[j],B[0]))
            else: bm.faces.new((A[i],A[j],B[j],B[i]))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o); reg('P2',o,'ceramic'); UVB.append(o); COL.append([1,x-.42,y-.85,x+.42,y+.85])
tub(13.3,7.2,F2+.012); cyl('L2','gold',12.75,7.2,F2,F2+.95,.015,n=12); box('L2','gold',12.75,7.188,F2+.94,12.98,7.212,F2+.96)
box('GLASS2','glass',12.2,8.75,F2+.01,12.21,9.87,F2+2.1); box('GLASS2','glass',12.21,8.74,F2+.01,13.1,8.75,F2+2.1); COL+=[[1,12.15,8.7,12.25,9.9],[1,12.2,8.7,13.1,8.8]]
cyl('L2','gold',13.05,9.55,F2+2.18,F2+2.2,.14); box('L2','gold',13.04,9.55,F2+2.2,13.06,9.875,F2+2.215)
box('L2','ceramic',11.35,9.62,F2,11.78,9.88,F2+.82,.03,3); cyl('L2','ceramic',11.565,9.4,F2,F2+.4,.15,.2); cyl('L2','white',11.565,9.4,F2+.4,F2+.43,.205); COL.append([1,11.3,9.15,11.8,9.9])
prop('P2','potted_plant_02',13.5,5.55,F2,0,.9,dec=.7)
# hall
prop('P2','modern_arm_chair_01',5.4,8.9,F2,165,.85,col=1); prop('P2','potted_plant_02',4.95,.5,F2,90,1,dec=.8); art('L2','art1','y',6.94,5.3,6.2,F2+1.0,F2+2.2,-1)
# terraza
for x in(.35,4.1):
    for y in(1.2,5.2): box('L2','teak',x,y,3.28,x+.12,y+.12,5.75)
for x in(.35,4.1): box('L2','teak',x,.9,5.75,x+.12,5.62,5.93)
for i in range(16): box('L2','teak',.1,1.0+i*.29,5.93,4.4,1.05+i*.29,6.06)
sofa('L2',2.0,3.72,3.28,2.4,'fab_white',1,-90,'fab_green')
box('L2','concrete',1.85,2.2,3.28,3.1,2.95,3.6,.02); COL.append([1,1.8,2.15,3.15,3.0]); prop('P2','potted_plant_04',2.2,2.6,3.6,0,1.2)
prop('P2','outdoor_table_chair_set_01',2.2,7.8,3.28,20,1,dec=.8,col=1)
for x,y in((.45,6.3),(.45,9.4),(4.0,9.4)): box('L2','concrete',x-.25,y-.25,3.28,x+.25,y+.25,3.78,.02); box('L2','soil',x-.21,y-.21,3.75,x+.21,y+.21,3.785)
# ================= CUBIERTA =================
box('ROOF','ceil',4.6,.1,6.1,13.9,9.9,6.25); box('ROOF','stucco',4.3,-.25,6.1,14.15,.1,6.62); box('ROOF','stucco',4.3,9.9,6.1,14.15,10.2,6.62); box('ROOF','stucco',4.3,.1,6.1,4.6,9.9,6.62); box('ROOF','stucco',13.9,.1,6.1,14.15,9.9,6.62)
box('ROOF','concrete',4.6,.1,6.25,13.9,9.9,6.38); box('ROOF','stucco',6.95,-1.75,6.1,14.15,-.25,6.45); box('ROOF','teak',7.15,-1.7,6.085,13.92,-.1,6.1)
for y in(3,6): 
    for i in range(3): b=box('ROOF','black',6+i*1.75,y,6.6,7.65+i*1.75,y+1.7,6.64); b.data.transform(Matrix.Translation((0,y,6.55))@Matrix.Rotation(.2,4,'X')@Matrix.Translation((0,-y,-6.55)))
# ================= SITIO =================
g='SITE'
box(g,'grass',-3,-6,-.5,-.1,19,-.14); box(g,'grass',-.1,10.1,-.5,5,19,-.14); box(g,'grass',14.1,-6,-.5,17,19,-.14); box(g,'grass',4.6,-6,-.5,14.1,-.1,-.14)
box(g,'grass',5,17.8,-.5,14.1,19,-.14); box(g,'concrete',-.1,-6,-.3,4.6,-.0,-.115)
for i in range(5): box(g,'concrete',5.75,-5.8+i*1.12,-.2,7.25,-4.8+i*1.12,-.08,.01,1)
box(g,'curb',-60,-7.6,-.5,74,-6,-.12); box(g,'asphalt',-60,-14,-.5,74,-7.6,-.24); box(g,'curb',-60,-15.6,-.5,74,-14,-.12)
for i in range(33): box(g,'white',-59+i*4,-10.85,-.24,-57+i*4,-10.73,-.222)
box(g,'grass',-60,-70,-.6,74,-15.6,-.14); box(g,'grass',-60,19.2,-.6,74,80,-.14); box(g,'grass',-60,-6,-.6,-3.2,19.2,-.14); box(g,'grass',17.2,-6,-.6,74,19.2,-.14)
box(g,'stucco',-3.2,-6,-.2,-3,19.2,2.1); box(g,'stucco',17,-6,-.2,17.2,19.2,2.1); box(g,'stucco',-3,19,-.2,17,19.2,2.1)
box(g,'stucco',-3,-6,-.2,-.3,-5.8,1.1); box(g,'stucco',8.2,-6,-.2,17,-5.8,1.1); box(g,'teak',8.6,-6.03,.15,9.9,-6.0,.8)
box(g,'deck',5,10.1,-.3,14.1,13.6,-.02)
box(g,'concrete',5,13.6,-.3,14.1,14,-.02); box(g,'concrete',5,17.4,-.3,14.1,17.8,-.02); box(g,'concrete',5,14,-.3,6,17.4,-.02); box(g,'concrete',13,14,-.3,14.1,17.4,-.02)
box(g,'pooltile',6,14,-1.6,13,17.4,-1.5); box(g,'pooltile',5.9,14,-1.5,6,17.4,-.3); box(g,'pooltile',13,14,-1.5,13.1,17.4,-.3); box(g,'pooltile',6,13.9,-1.5,13,14,-.3); box(g,'pooltile',6,17.4,-1.5,13,17.5,-.3)
box('GLASSS','water',6,14,-.17,13,17.4,-.16); COL.append([0,5.9,13.9,13.1,17.5])
for x in(7.2,9.0):
    o=[box(g,'teak',x,11.1,.18,x+.7,13.1,.25,.01),box(g,'fab_white',x+.03,11.75,.25,x+.67,13.07,.33,.03,3)]
    b=box(g,'fab_white',x+.03,11.05,.25,x+.67,11.78,.33,.03,3); b.data.transform(Matrix.Translation((0,11.76,.27))@Matrix.Rotation(-.65,4,'X')@Matrix.Translation((0,-11.76,-.27)))
    for a in(.04,.6):
        for q in(11.2,12.9): box(g,'teak',x+a,q,-.02,x+a+.06,q+.06,.18)
    COL.append([0,x,11,x+.7,13.1])
cyl(g,'dark',12.3,12,-.02,2.5,.03); cyl(g,'fab_beige',12.3,12,2.2,2.75,1.5,.03,8); COL.append([0,12.2,11.9,12.4,12.1])
for x0,y0,x1,y1 in((7.6,-1.0,13.8,-.35),(-2.95,-5,-2.3,18),(16.35,-5,16.95,18),(-2.3,18.3,16.3,18.95),(8.3,-5.75,16.3,-5.2)): box(g,'soil',x0,y0,-.2,x1,y1,-.1)
COL+=[[0,-3.2,-6,-2.3,19],[0,16.3,-6,17.2,19],[0,-3,18.2,17,19.2],[0,8.2,-6,17,-5.2],[0,-3,-6,-.3,-5.7],[0,7.6,-1,13.8,-.1]]
for x,w,h,m in((-22,11,6.2,'stucco'),(-4,12,3.4,'concrete'),(15,13,6.4,'stucco'),(34,11,3.6,'stucco')):
    box(g,m,x,-34,-.2,x+w,-24,h); box(g,'dark',x+1,-24,.3,x+w*.45,-23.95,2.6); box(g,'teak',x+w*.6,-24,-.1,x+w*.75,-23.94,2.4); box(g,'stucco',x-.3,-34.3,h,x+w+.3,-23.4,h+.35)
    if h>5: box(g,'dark',x+w*.4,-24,3.6,x+w-1,-23.95,5.4)
for x,w,h in((-22,13,3.5),(23,13,6.3)): box(g,'stucco',x,1,-.2,x+w,12,h); box(g,'concrete',x-.3,.4,h,x+w+.3,12.3,h+.3); box(g,'dark',x+1.5,.95,.4,x+w-5,1,2.7)
# ---- vegetación por código ----
def mesh(g,m,v,f,smooth=False):
    me=bpy.data.meshes.new('v'); me.from_pydata(v,[],f); me.update()
    for p in me.polygons:p.use_smooth=smooth
    o=bpy.data.objects.new('v',me); bpy.context.scene.collection.objects.link(o); reg(g,o,m)
def hedge(x0,y0,x1,y1,z0,z1,n,m='leaf',s=.09):
    v=[];f=[]
    for _ in range(n):
        p=[random.uniform(x0,x1),random.uniform(y0,y1),random.uniform(z0,z1)]
        k=random.random(); w=(y1-y0)*(z1-z0),(x1-x0)*(z1-z0),(x1-x0)*(y1-y0)
        r=random.random()*(w[0]+w[1]+w[2]); a=0 if r<w[0] else 1 if r<w[0]+w[1] else 2
        lo=(x0,y0,z0)[a];hi=(x1,y1,z1)[a]; side=1 if a==2 else random.choice((0,1)); p[a]=(hi if side else lo)+random.gauss(0,.03)
        nn=Vector((0,0,0)); nn[a]=1 if side else -1; nn+=Vector([random.gauss(0,.45) for _ in range(3)]); nn.normalize()
        t1=nn.orthogonal().normalized(); t1.rotate(Matrix.Rotation(random.random()*6.3,3,nn)); t2=nn.cross(t1); q=Vector(p); L=s*random.uniform(.7,1.4)
        b=len(v); v+=[q-t1*L,q+t2*L*.45,q+t1*L,q-t2*L*.45]; f.append((b,b+3,b+2,b+1) if (v[b+1]-v[b]).cross(v[b+2]-v[b]).dot(nn)<0 else (b,b+1,b+2,b+3))
    mesh('PS',m,v,f); i=.04; box('SITE','leaf',x0+i,y0+i,z0,x1-i,y1-i,z1-i)
hedge(-2.9,-5,-2.4,18,-.1,2.3,9000); hedge(16.4,-5,16.9,18,-.1,2.3,9000); hedge(-2.2,18.4,16.2,18.9,-.1,2.3,7000); hedge(8.3,-5.75,16.2,-5.3,-.1,.75,3000,'leaf2',.07)
def palm(x,y,h,sc=1,g='PS',lean=.6):
    a=random.random()*6.3; v=[];f=[];K=14
    for i in range(K+1):
        t=i/K; r=(.17-.07*t+(.09*(1-t)**8))*sc; c=(x+math.cos(a)*lean*t*t,y+math.sin(a)*lean*t*t,-.2+h*t)
        for j in range(10): v.append((c[0]+r*math.cos(j*.6283),c[1]+r*math.sin(j*.6283),c[2]))
    for i in range(K):
        for j in range(10): q=(j+1)%10; f.append((i*10+j,i*10+q,i*10+10+q,i*10+10+j))
    mesh(g,'trunk',v,f,True); top=Vector(c)
    for m,cnt,off in(('leaf',11,0),('leaf2',9,.3)):
        v=[];f=[]
        for k in range(cnt):
            an=k/cnt*6.283+off+random.gauss(0,.12); el=random.uniform(.15,1.15); L=random.uniform(2.1,2.8)*sc; d=Vector((math.cos(an),math.sin(an),0)); sd=Vector((-d.y,d.x,0)); p=top.copy(); S=26; pr=None
            for i in range(S+1):
                t=i/S; e=el-2.0*t*t; st=(d*math.cos(e)+Vector((0,0,math.sin(e))))*(L/S); up=st.cross(sd)*-1; up.normalize()
                if up.z<0:up=-up
                w=L*.27*math.sin(min(1,t*1.15+.12)*math.pi)**.6 if t<.98 else .05
                if i>2:
                    for s in(-1,1):
                        tip=p+sd*s*w*.85+st.normalized()*w*.55-up*w*.35; hw=st.normalized()*.028*sc; b=len(v)
                        v+=[p-hw,p+hw,tip]; f.append((b,b+1,b+2) if s<0 else (b+1,b,b+2))
                p=p+st
        for q in range(len(f)):
            A,B,C=(v[i] for i in f[q])
            if (B-A).cross(C-A).z<0:f[q]=f[q][::-1]
        mesh(g,m,v,f)
for a in((-1.6,-3.6,5.2),(15.6,-3.4,6.2),(15.3,3.5,7),(3.2,15.8,5.6),(-1.7,12.5,6.4),(15.4,14.5,6.6),(1.8,17.3,4.6),(12.6,-3.6,3.4)): palm(*a)
for x in(-14,-7,22,30,38): palm(x,-16.8+random.random(),random.uniform(6,8),1.2)
for x,y in((-9,24),(3,26),(12,24),(24,25),(-9,-3),(21,-3),(33,18)): palm(x,y,random.uniform(7,10),1.35)
def tree(x,y,h,r,n):
    cyl('PS','trunk',x,y,-.2,h*.6,.2,.1,8)
    v=[];f=[]
    bl=[(Vector((x+random.gauss(0,r*.45),y+random.gauss(0,r*.45),h*.75+random.gauss(0,r*.28))),r*random.uniform(.45,.75)) for _ in range(9)]
    for _ in range(n):
        c,rr=random.choice(bl); nn=Vector([random.gauss(0,1) for _ in range(3)]).normalized(); nn.z=abs(nn.z)*.9+nn.z*.1; q=c+nn*rr*random.uniform(.8,1.05); L=random.uniform(.11,.2)*max(1,(r/2.7)**1.35)
        m2=(nn+Vector([random.gauss(0,.4) for _ in range(3)])).normalized(); t1=m2.orthogonal().normalized(); t1.rotate(Matrix.Rotation(random.random()*6.3,3,m2)); t2=m2.cross(t1); b=len(v); v+=[q-t1*L,q-t2*L*.5,q+t1*L,q+t2*L*.5]
        f.append((b,b+1,b+2,b+3))
        A,B,C=v[b],v[b+1],v[b+2]
        if (B-A).cross(C-A).dot(m2)<0:f[-1]=f[-1][::-1]
    mesh('PS',random.choice(['leaf','leaf2']),v,f)
for i in range(26):
    a=i/26*6.283; tree(7+math.cos(a)*random.uniform(36,46),4+math.sin(a)*random.uniform(36,46),random.uniform(8,12),random.uniform(4.5,6.5),1500)
for x,y in((-9,-18),(12,-18.5),(27,-19),(-8,14),(24,-1),(23,16),(8,25),(-4,27),(18,28)): tree(x,y,random.uniform(5,7.5),random.uniform(2.4,3.4),3400)
def scatter(names,rect,n,z,s=(0.8,1.3),g='PS'):
    for i in range(n): 
        nm,only=random.choice(names); prop(g,nm,random.uniform(rect[0],rect[2]),random.uniform(rect[1],rect[3]),z,random.random()*360,random.uniform(*s),only=only,dec=.55)
leafy=[('anthurium_botany_01',('_d',)),('anthurium_botany_01',('_e',)),('calathea_orbifolia_01',('_a',)),('fern_02',('_b',)),('fern_02',('_c',))]
scatter(leafy,(7.9,-.85,13.6,-.5),12,-.12,(1.1,1.7)); scatter(leafy,(8.5,-5.1,16,-4.9),7,-.14,(1,1.5)); scatter(leafy,(-2.2,-4.5,-1.9,9),9,-.14,(1.1,1.7)); scatter(leafy,(5.2,18,16,18.2),8,-.14,(1.1,1.8))
for x,y in((.45,6.3),(.45,9.4),(4.0,9.4)): prop('P2','fern_02',x,y,3.78,x*90,1.0,only=('_b',)); 
# plafones empotrados (geometría visible)
SP=[]
def spot(x,y,z,g): cyl(g,'emit_lamp',x,y,z-.004,z+.01,.045,n=16); SP.append((x,y,z))
for x,y in((6.5,1.2),(9,1.4),(9,3.8),(12.4,1.4),(12.4,3.8),(6.5,4),(6.5,8.9),(10.9,8.7),(12.6,8.7),(9.6,5.6),(12.4,5.8),(1.3,8),(3.2,8),(1.2,1.6),(3.2,1.6),(1.2,4.2),(3.2,4.2)): spot(x,y,2.9,'L2')
for x,y in((8.4,1.4),(8.4,3.6),(12.8,1.2),(12.8,3.8),(6.3,1.3),(6.4,4),(6.4,6.5),(5.6,8.8),(7.9,6.2),(7.9,8.8),(12.3,6),(12.3,8),(13,9.3)): spot(x,y,6.1,'ROOF')
for x in(8.2,10.5,12.8): spot(x,-.9,6.085,'ROOF'); spot(x,-.9,2.985,'L2')
box('ROOF','emit_led',7.2,-1.62,6.08,13.88,-1.59,6.085)
# ---------- unir, UVs ----------
def uvbox(o):
    me=o.data; u=me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); s=me.materials[0].get('s',1)
    if s==0:return
    ofs=(random.random()*3,random.random()*3) if me.materials[0].name in('oak','teak','walnut','marble') else (0,0)
    lx=max(v.co.x for v in me.vertices)-min(v.co.x for v in me.vertices); ly=max(v.co.y for v in me.vertices)-min(v.co.y for v in me.vertices); lz=max(v.co.z for v in me.vertices)-min(v.co.z for v in me.vertices)
    grain=me.materials[0].name in('oak','teak','walnut')
    for p in me.polygons:
        n=[abs(c) for c in p.normal]; a=n.index(max(n))
        for li in p.loop_indices:
            c=me.vertices[me.loops[li].vertex_index].co; q=(c.y,c.z) if a==0 else (c.x,c.z) if a==1 else (c.x,c.y); d=(ly,lz) if a==0 else (lx,lz) if a==1 else (lx,ly)
            if grain and d[1]<d[0]: q=(q[1],q[0])
            u.data[li].uv=(q[0]/s+ofs[0],q[1]/s+ofs[1])
for k in('L1','L2','ROOF','SITE','GLASS1','GLASS2','GLASSS'):
    for o in G[k]: uvbox(o)
for o in UVB: uvbox(o)
for o in G['PS']:
    if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
for k,os_ in G.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_:
        o.select_set(True)
        for u in o.data.uv_layers: u.name='UVMap'
    bpy.context.view_layer.objects.active=os_[0]; bpy.ops.object.join(); o=bpy.context.object; o.name=k; o.data.name=k
    if k in('L1','L2','ROOF','SITE'):
        lm=o.data.uv_layers.new(name='LM'); o.data.uv_layers.active=lm
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0012 if k!='ROOF' else .003,area_weight=0,correct_aspect=True,scale_to_bounds=False,margin_method='FRACTION')
        bpy.ops.object.mode_set(mode='OBJECT'); o.data.uv_layers['UVMap'].active_render=True
    print('GROUP',k,len(o.data.polygons),len(o.data.vertices))
json.dump({'col':[[round(v,3) for v in c] for c in COL],'spots':SP},open(f'{R}/blender/scene.json','w'))
bpy.ops.wm.save_as_mainfile(filepath=f'{R}/blender/casa.blend')
