# Builds and simulates one draped subject, saves OUT.blend and renders OUT.png. Needs: pip install bpy (Blender 5.3)
import bpy,sys,math,mathutils
from math import radians as R
# usage: scene.py subject out w h samples color(plum|blush|ruby|bone) transparent camera
sub,out,W,H,S,col,tr,cam=sys.argv[1:9]
W,H,S=int(W),int(H),int(S)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def act(): return bpy.context.object
def ell(loc,s,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,location=loc,rotation=rot);o=act();o.scale=s;return o
def cyl(loc,r,d,rot=(0,0,0),v=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d,location=loc,rotation=rot);return act()
def cube(loc,s):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=act();o.scale=s;return o
def join(objs,vox,smooth=0):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    bpy.ops.object.join();o=act()
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=vox
    if smooth:
        m=o.modifiers.new('s','SMOOTH');m.factor=.5;m.iterations=smooth
    bpy.context.view_layer.objects.active=o
    for m in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.ops.object.shade_smooth()
    return o
top=3.2;size=4.6
if sub=='figure':
    b=join([ell((0,0,2.12),(.43,.52,.6)),ell((0,-.14,1.86),(.31,.38,.38)),cyl((0,.1,1.4),.17,1),
            ell((0,.1,.86),(.98,.4,.36)),ell((.92,.1,.78),(.3,.31,.33)),ell((-.92,.1,.78),(.3,.31,.33)),ell((0,.05,.2),(.95,.45,.95))],.035,8)
    top=2.82;size=5.6
elif sub=='house':
    v=[(-.8,-.6,0),(.8,-.6,0),(.8,.6,0),(-.8,.6,0),(-.8,-.6,1),(.8,-.6,1),(.8,.6,1),(-.8,.6,1),(-.8,0,1.65),(.8,0,1.65)]
    f=[(0,3,2,1),(0,1,5,4),(2,3,7,6),(0,4,8,7,3),(1,2,6,9,5),(4,5,9,8),(6,7,8,9)]
    me=bpy.data.meshes.new('h');me.from_pydata(v,[],f);o=bpy.data.objects.new('h',me);sc.collection.objects.link(o)
    b=join([o,cube((.45,.3,1.5),(.24,.24,.8))],.03,1);b.rotation_euler=(0,0,R(32));top=2.1;size=4.2
elif sub=='mic':
    b=join([ell((0,0,2.5),(.36,.36,.42)),cyl((0,0,2.2),.36,.6),ell((0,0,1.92),(.34,.34,.2)),cyl((0,0,1),.05,2),cyl((0,0,.05),.55,.1)],.022,3);top=3.0;size=2.7
elif sub=='bottle':
    b=join([cube((0,0,.65),(1.0,.55,1.3)),cyl((0,0,1.42),.17,.3),cube((0,0,1.72),(.42,.42,.42))],.025,3);b.rotation_euler=(0,0,R(-28));top=2.1;size=4.0
elif sub=='ring': b=None
if b:
    c=b.modifiers.new('c','COLLISION');b.collision.thickness_outer=.03;b.collision.cloth_friction=6;b.hide_render=(sub!='mic')
# floor
zf=-.9 if sub=='figure' else 0
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,zf));fl=act()
cols={'plum':(.115,.008,.055),'blush':(.80,.33,.36),'ruby':(.30,.004,.022),'bone':(.8,.62,.6)}
def mat(n,c,r=.36,sheen=.6,met=0,**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=met
    p.inputs['Sheen Weight'].default_value=sheen;p.inputs['Sheen Roughness'].default_value=.35
    p.inputs['Sheen Tint'].default_value=(1,.75,.75,1)
    for a,v in k.items():p.inputs[a.replace('_',' ')].default_value=v
    return m
silk=mat('silk',cols[col],.34,.5,.25,Anisotropic=.5)
back=mat('back',(.80,.40,.43) if tr!='dark' else (.05,.006,.026),.8,0)
fl.data.materials.append(back)
if tr!='cut':
    pr=[(4.5,0)]+[(4.5+4*math.sin(a*math.pi/40),4-4*math.cos(a*math.pi/40)) for a in range(1,21)]+[(8.5,30)]
    vv=[];ff=[]
    for i,(y,z) in enumerate(pr):
        vv+=[(-30,y,z+.003+zf),(30,y,z+.003+zf)]
        if i:ff.append((2*i-2,2*i-1,2*i+1,2*i))
    me=bpy.data.meshes.new('cyc');me.from_pydata(vv,[],ff);o=bpy.data.objects.new('cyc',me);sc.collection.objects.link(o);me.materials.append(back)
    for p in me.polygons:p.use_smooth=True

if b:
    if sub=='mic':b.data.materials.append(mat('brass',(1,.62,.28),.2,0,1))
    if sub!='figure':fl.modifiers.new('c','COLLISION');fl.collision.cloth_friction=10;fl.collision.thickness_outer=.02
    N={'mic':90,'figure':125}.get(sub,95)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=N,y_subdivisions=N,size=size,location=(0,0,top),rotation=(0,0,R(17)));cl=act()
    m=cl.modifiers.new('cl','CLOTH');s=m.settings
    s.quality=5;s.mass=.22;s.tension_stiffness=22;s.compression_stiffness=22;s.shear_stiffness=8;s.bending_stiffness=.03;s.air_damping=.8
    m.collision_settings.collision_quality=2;m.collision_settings.distance_min=.02;m.collision_settings.use_self_collision=True;m.collision_settings.self_distance_min=.018
    F=95 if sub=='figure' else 60;m.point_cache.frame_end=F
    if sub=='mic':m.collision_settings.use_self_collision=False
    if sub=='figure':
        m.collision_settings.use_self_collision=False;s.mass=.3
        bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.05,major_segments=96,minor_segments=16,location=(0,.06,1.5),rotation=(R(11),0,0));nk=act()
        nk.modifiers.new('c','COLLISION');nk.collision.thickness_outer=.02;nk.collision.cloth_friction=0;nk.hide_render=True
        for fr,rad in((1,3.4),(28,2.6),(76,.46)):
            nk.scale=(rad,rad*1.08,1);nk.keyframe_insert('scale',frame=fr)
    for f in range(1,F+1):sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(cl.evaluated_get(dg))
    d=bpy.data.objects.new('drape',me);sc.collection.objects.link(d);d.matrix_world=cl.matrix_world.copy();bpy.data.objects.remove(cl)
    me.materials.append(silk)
    for p in me.polygons:p.use_smooth=True
    x=d.modifiers.new('sm','SMOOTH');x.iterations=2
    x=d.modifiers.new('ss','SUBSURF');x.levels=x.render_levels=2
    x=d.modifiers.new('so','SOLIDIFY');x.thickness=.008
    if sub=='figure':
        bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.03,major_segments=128,minor_segments=24,location=(0,.06,1.5),rotation=(R(11),0,0));k=act();k.scale=(.48,.525,1);k.location.z=1.465
        k.data.materials.append(mat('gold',(1,.62,.28),.14,0,1));bpy.ops.object.shade_smooth()
else:
    # ring resting in rippled silk
    N=300;bpy.ops.mesh.primitive_grid_add(x_subdivisions=N,y_subdivisions=N,size=9,location=(0,0,0));d=act()
    for v in d.data.vertices:
        x,y=v.co.x,v.co.y
        a=x*1.5+y*.8+.5*math.sin(y*1.3+.6)
        v.co.z=.26*math.sin(a*1.35)+.1*math.sin(a*2.9+math.sin(y*1.7)*1.3)+.035*math.sin(a*6+y*2)-.25*math.exp(-(x*x+y*y)*1.3)
    d.data.materials.append(silk);bpy.ops.object.shade_smooth()
    gold=mat('gold',(1,.62,.28),.13,0,1)
    gem=mat('gem',(.75,.005,.05),.0,0,0,Transmission_Weight=1.0,IOR=1.76)
    par=bpy.data.objects.new('e',None);sc.collection.objects.link(par)
    bpy.ops.mesh.primitive_torus_add(major_radius=.62,minor_radius=.055,major_segments=128,minor_segments=32,rotation=(R(90),0,0));t=act();bpy.ops.object.shade_smooth();t.data.materials.append(gold);t.parent=par
    vs=[];fs=[]
    def rg(r,z,n,o=0):
        i=len(vs);vs.extend([(r*math.cos((k+o)*2*math.pi/n)*1.0,r*1.15*math.sin((k+o)*2*math.pi/n),z) for k in range(n)]);return i
    n=16;a=rg(.17,.15,n);b1=rg(.29,.07,n,.5);c1=rg(.31,0,n);g2=rg(.19,-.13,n,.5);vs.append((0,0,-.25));ap=len(vs)-1
    fs.append(tuple(range(a,a+n)))
    for k in range(n):
        j=(k+1)%n
        fs+=[(a+k,b1+k,a+j),(b1+k,b1+j,a+j),(b1+k,c1+k,c1+j),(b1+k,c1+j,b1+j),(c1+k,g2+k,c1+j),(c1+j,g2+k,g2+j),(g2+k,ap,g2+j)]
    me=bpy.data.meshes.new('gem');me.from_pydata(vs,[],fs);me.update();
    import bmesh
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    g=bpy.data.objects.new('gem',me);sc.collection.objects.link(g);me.materials.append(gem);g.location=(0,0,.86);g.parent=par
    for k in range(4):
        an=R(45+90*k);bpy.ops.mesh.primitive_cone_add(radius1=.03,radius2=.03,depth=.3,vertices=20,location=(.27*math.cos(an),.31*math.sin(an),.82));p=act();p.data.materials.append(gold);p.parent=par;bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_torus_add(major_radius=.24,minor_radius=.025,location=(0,0,.72));p=act();p.data.materials.append(gold);p.parent=par;bpy.ops.object.shade_smooth()
    par.location=(0,0,.42);par.rotation_euler=(R(24),R(-14),R(28))
def area(loc,tgt,size,e,c=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=size;l.color=c
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('a',l);sc.collection.objects.link(o);o.location=loc
    o.rotation_euler=(mathutils.Vector(tgt)-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler()
T=(0,0,1.1) if b else (0,0,.4)
area((-4,-2.2,4.2),T,1.6,430,(1,.93,.9),3)
area((4.2,-.6,2.6),T,1,170,(1,.72,.76),3.5)
area((1.5,4,4.5),T,1.5,260,(1,.88,.88))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.95,.62,.66,1);w.node_tree.nodes['Background'].inputs[1].default_value=.28 if tr!='dark' else .08
C=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',C);sc.collection.objects.link(co);sc.camera=co
x,y,z,tx,ty,tz,L=map(float,cam.split(','))
co.location=(x,y,z);C.lens=L;co.rotation_euler=(mathutils.Vector((tx,ty,tz))-co.location).to_track_quat('-Z','Y').to_euler()
if tr=='cut':fl.hide_render=True;sc.render.film_transparent=True
r=sc.render;r.threads_mode='FIXED';r.threads=4;r.engine='CYCLES';sc.cycles.samples=S;sc.cycles.use_denoising=True;r.resolution_x=W;r.resolution_y=H;r.resolution_percentage=100
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA' if tr=='cut' else 'RGB'
bpy.ops.wm.save_as_mainfile(filepath=out+'.blend')
r.filepath=out+'.png';bpy.ops.render.render(write_still=True)
