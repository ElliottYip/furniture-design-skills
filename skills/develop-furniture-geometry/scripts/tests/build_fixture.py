import bpy,json,hashlib,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import argparse,sys
ap=argparse.ArgumentParser();ap.add_argument('--out-dir',required=True,type=Path);D=ap.parse_args(sys.argv[sys.argv.index('--')+1:]).out_dir.resolve();D.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
# Closed tapered back shell with known upper/lower widths.
v=[(-.5,-.2,0),(.5,-.2,0),(.5,.2,0),(-.5,.2,0),(-.3,-.2,1),(.3,-.2,1),(.3,.2,1),(-.3,.2,1)]
f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
me=bpy.data.meshes.new('BackMesh');me.from_pydata(v,[],f);ob=bpy.data.objects.new('BackShell',me);sc.collection.objects.link(ob)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,-.1));leg=bpy.context.object;leg.name='Leg';leg.dimensions=(.2,.2,.2);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
# Open cover surface suitable for UV unwrapping, separate from topology solid rules.
me=bpy.data.meshes.new('CoverMesh');me.from_pydata([(-.3,-.22,.2),(.3,-.22,.2),(.25,-.24,.8),(-.25,-.24,.8)],[],[(0,1,2,3)]);cover=bpy.data.objects.new('Cover',me);sc.collection.objects.link(cover)
bpy.ops.object.select_all(action='DESELECT');cover.select_set(True);bpy.context.view_layer.objects.active=cover;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.unwrap(method='ANGLE_BASED');bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.camera_add(location=(0,-4,.5));cam=bpy.context.object;cam.name='FrontCamera';cam.rotation_euler=(Vector((0,0,.5))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=1.4;sc.camera=cam
sc.render.resolution_x=400;sc.render.resolution_y=400;sc.render.resolution_percentage=100
bpy.context.view_layer.update()
poly=[]
for point in [v[0],v[1],v[5],v[4]]:
 q=world_to_camera_view(sc,cam,Vector(point));poly.append([q.x*400,(1-q.y)*400])
# Synthetic independent source fixture: known design outline, not a production claim.
im=bpy.data.images.new('Reference',width=400,height=400);im.generated_color=(.9,.9,.9,1);im.filepath_raw=str(D/'reference.png');im.file_format='PNG';im.save()
sha=hashlib.sha256((D/'reference.png').read_bytes()).hexdigest()
spec={'schema':2,'purpose':'synthetic_regression_test','required_checks':['references','dimensions','relations','views','contacts','topology'],'references':[{'id':'ref','path':'reference.png','sha256':sha,'source_kind':'generated','consistency':'accepted'}],'objects':{'back':{'object':'BackShell','solid':True},'leg':{'object':'Leg','solid':True},'cover':{'object':'Cover','solid':False}},'dimensions':[{'id':'back-width','parts':['back'],'axis':'x','target_mm':1000,'tolerance_mm':.1,'basis':'design_assumed'}],'relations':[{'id':'upper-smaller','part':'back','frame_basis':'world_declared','height_axis':'z','width_axis':'x','numerator_fraction':.8,'denominator_fraction':.2,'operator':'lt','max_ratio':.85}],'contacts':[{'id':'leg-attaches','a':'leg','b':'back','max_gap_mm':.1}],'views':[{'id':'front','reference':'ref','camera':'FrontCamera','camera_review':'accepted','image_size':[400,400],'silhouettes':[{'part':'back','polygons':[poly],'thresholds':{'min_iou':.98,'max_boundary_p95_norm':.005}}],'landmarks':[]}]}
for i,point in enumerate(v):
 q=world_to_camera_view(sc,cam,Vector(point));spec['views'][0]['landmarks'].append({'id':'v'+str(i),'part':'back','local_point':point,'pixel':[q.x*400,(1-q.y)*400],'max_error_norm':.005})
(D/'spec.json').write_text(json.dumps(spec,indent=2));bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'good.blend'))
# Local shape wrong: top becomes wider than bottom while reference unchanged.
for vertex in ob.data.vertices:
 if vertex.co.z>.5:vertex.co.x*=2
bpy.ops.wm.save_as_mainfile(filepath=str(D/'wrong-taper.blend'))
for vertex in ob.data.vertices:
 if vertex.co.z>.5:vertex.co.x/=2
leg.location.z-=.08;bpy.ops.wm.save_as_mainfile(filepath=str(D/'floating-leg.blend'));leg.location.z+=.08
cam.location.x+=.15;cam.location.z+=.07;cam.data.ortho_scale=1.6;bpy.ops.wm.save_as_mainfile(filepath=str(D/'wrong-camera.blend'))
conflict=json.loads(json.dumps(spec));conflict['references'][0]['consistency']='conflicting';(D/'conflict-spec.json').write_text(json.dumps(conflict))
missing=json.loads(json.dumps(spec));missing['relations']=[];(D/'missing-spec.json').write_text(json.dumps(missing))
print('FIXTURES_READY')
