"""Blender background only. Renders visible meshes from four angles without saving the scene."""
import bpy, sys, time, math, json
from pathlib import Path
from mathutils import Vector
if not bpy.app.background:
    raise RuntimeError("Gebruik Blender in achtergrondmodus.")
args = sys.argv[sys.argv.index("--")+1:]
out=Path(args[0])
if "--test" in args:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for pos,scale in [((0,0,1),(1.6,.6,.7)),((-1.4,0,1.3),(.55,.5,.5))]:
        bpy.ops.mesh.primitive_uv_sphere_add(location=pos)
        bpy.context.object.scale=scale
sc=bpy.context.scene
bpy.context.view_layer.update()
objects=[o for o in sc.objects if o.type=='MESH' and not o.hide_render and o.visible_get() and o.name!='GROUND']
if not objects: raise RuntimeError("Geen zichtbare meshes.")
points=[o.matrix_world @ Vector(v) for o in objects for v in o.bound_box]
lo=Vector(map(min,zip(*points)))
hi=Vector(map(max,zip(*points)))
center=(lo+hi)/2
if not (hi-lo).length > 1e-6: raise RuntimeError("Geen meetbaar volume.")
size=max((hi-lo).length,0.01)
for o in sc.objects:
    if o not in objects: o.hide_render=True
sc.render.engine='CYCLES'
sys.path.insert(0,str(Path(__file__).resolve().parent))
import apparaat
device=apparaat.kies(sc)
sc.cycles.samples=6
sc.cycles.use_denoising=False
sc.render.resolution_x=sc.render.resolution_y=480
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.film_transparent=False
sc.render.use_border=False
sc.render.use_compositing=False
sc.render.use_sequencer=False
sc.render.use_motion_blur=False
sc.world=bpy.data.worlds.new('Studio')
sc.world.color=(.22,.24,.28)
mat=bpy.data.materials.new('Clay')
mat.diffuse_color=(.63,.58,.49,1)
bpy.context.view_layer.material_override=mat
cam=bpy.data.objects.new('Review',bpy.data.cameras.new('Review'))
sc.collection.objects.link(cam)
sc.camera=cam
cam.data.type='ORTHO'
cam.data.ortho_scale=size*1.12
cam.data.clip_start=size*.001
cam.data.clip_end=size*12
out.mkdir(parents=True,exist_ok=False)
report=dict(version=bpy.app.version_string,device=device,meshes=len(objects),bbox=list(hi-lo),seconds={})
for key,vec in [('side',(0,-1,0)),('front',(-1,0,0)),('back',(1,0,0)),('threequarter',(-1,-1,.3))]:
    d=Vector(vec).normalized()
    cam.location=center+d*size*3
    cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.light_add(type='SUN')
    sun=bpy.context.object
    sun.data.energy=3
    sun.data.angle=.3
    sun.rotation_euler=(-(d+Vector((.4,-.4,1.1)))).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=str((out/(key+'.png')).resolve())
    t=time.monotonic()
    bpy.ops.render.render(write_still=True)
    report['seconds'][key]=round(time.monotonic()-t,2)
    bpy.data.objects.remove(sun,do_unlink=True)
(out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')

# Lees de echte uitvoer terug. Een vlak beeld kan wijzen op een camera- of scènefout.
import numpy as np
issues=[]
for key in report['seconds']:
    image=bpy.data.images.load(str((out/(key+'.png')).resolve()),check_existing=False)
    if tuple(image.size)!=(480,480):
        issues.append(key+' heeft verkeerde afmetingen')
    data=np.empty(len(image.pixels),np.float32)
    image.pixels.foreach_get(data)
    rgb=data.reshape(-1,4)[:,:3]
    if not np.isfinite(rgb).all() or rgb.std(axis=0).max()<0.001:
        issues.append(key+' is vlak of ongeldig')
    bpy.data.images.remove(image)
report['issues']=issues
(out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if issues:
    raise RuntimeError(str(issues))
