# Renders a saved .blend from another camera: camera.py FILE.blend OUT.png W H SAMPLES cut|no x,y,z,targetx,targety,targetz,lens
import bpy,sys,mathutils
bl,out,W,H,S,tr,cam=sys.argv[1:8]
bpy.ops.wm.open_mainfile(filepath=bl);sc=bpy.context.scene
x,y,z,tx,ty,tz,L=map(float,cam.split(','));co=sc.camera;co.location=(x,y,z);co.data.lens=L
co.rotation_euler=(mathutils.Vector((tx,ty,tz))-co.location).to_track_quat('-Z','Y').to_euler()
r=sc.render;r.resolution_x=int(W);r.resolution_y=int(H);sc.cycles.samples=int(S);r.threads_mode='AUTO'
if tr=='cut':
    r.film_transparent=True;r.image_settings.color_mode='RGBA'
    for o in sc.objects:
        if o.name.startswith(('Plane','cyc')):o.hide_render=False;o.is_holdout=False;o.visible_camera=False
r.filepath=out;bpy.ops.render.render(write_still=True)
