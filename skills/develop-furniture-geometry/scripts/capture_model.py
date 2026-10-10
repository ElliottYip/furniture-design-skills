"""Save/reopen a baked triangulated copy, then render its material and actual wire edges."""
import argparse,json,sys,hashlib
from pathlib import Path
import bpy,bmesh
from mathutils import Matrix

def info(p,role):return {'path':str(Path(p).resolve()),'sha256':hashlib.sha256(Path(p).read_bytes()).hexdigest(),'role':role}
def main():
 p=argparse.ArgumentParser();p.add_argument('--spec',required=True,type=Path);p.add_argument('--out-dir',required=True,type=Path);p.add_argument('--samples',type=int,default=24);p.add_argument('--size',type=int,default=1024)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=a.out_dir.resolve();root.mkdir(parents=True,exist_ok=True);source=Path(bpy.data.filepath).resolve();spec=json.loads(a.spec.read_text());inputs=[info(source,'model'),info(a.spec,'spec')]
 snapshot=root/'triangulated.blend'
 if snapshot.exists():raise ValueError('use a new review directory; existing snapshot is immutable')
 dg=bpy.context.evaluated_depsgraph_get();names=[];baked=[]
 # Freeze all evaluated world geometry before removing any parents or dependencies.
 for pid,part in spec['objects'].items():
  original=bpy.data.objects[part['object']];name=original.name;me=bpy.data.meshes.new_from_object(original.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);me.transform(original.matrix_world)
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  baked.append((original,name,me,list(original.users_collection)))
 for original,name,me,collections in baked:bpy.data.objects.remove(original,do_unlink=True)
 for original,name,me,collections in baked:
  ob=bpy.data.objects.new(name,me)
  for c in collections:c.objects.link(ob)
  names.append(name)
 if not bpy.context.scene.camera:raise ValueError('configure the intended review camera in the blend first')
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(snapshot));bpy.ops.wm.open_mainfile(filepath=str(snapshot))
 stats={name:{'vertices':len(bpy.data.objects[name].data.vertices),'triangles':len(bpy.data.objects[name].data.polygons)} for name in names}
 if any(len(p.vertices)!=3 for name in names for p in bpy.data.objects[name].data.polygons):raise ValueError('snapshot has non-triangular polygons')
 sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=a.samples;sc.cycles.use_denoising=True;sc.render.resolution_x=a.size;sc.render.resolution_y=a.size;sc.render.resolution_percentage=100;sc.render.filepath=str(root/'material.png');bpy.ops.render.render(write_still=True)
 mat=bpy.data.materials.new('ACTUAL_EDGE_OVERLAY');mat.diffuse_color=(.01,.02,.025,1)
 points=[v.co for name in names for v in bpy.data.objects[name].data.vertices];span=max(max(v[i] for v in points)-min(v[i] for v in points) for i in range(3))
 for name in names:
  ob=bpy.data.objects[name];wire=ob.copy();wire.data=ob.data.copy();bpy.context.collection.objects.link(wire);wire.data.materials.clear();wire.data.materials.append(mat);wire.name='WIRE_DISPLAY__'+name;mod=wire.modifiers.new('Actual triangle edges','WIREFRAME');mod.thickness=span*.0005;mod.offset=1;mod.use_replace=True
 wirefile=root/'wire-display.blend';bpy.ops.wm.save_as_mainfile(filepath=str(wirefile));bpy.ops.wm.open_mainfile(filepath=str(wirefile));bpy.context.scene.render.filepath=str(root/'triangles.png');bpy.ops.render.render(write_still=True)
 report={'schema':2,'status':'CAPTURED','inputs':inputs,'snapshot':info(snapshot,'triangulated_snapshot'),'wire_display':info(wirefile,'wire_display_snapshot'),'objects':stats,'total_triangles':sum(v['triangles'] for v in stats.values()),'images':[info(root/'material.png','material_render'),info(root/'triangles.png','wire_render')],'scope':'Counts include declared objects, exclude edge overlay, studio and non-declared objects. Evaluated render geometry baked; source remains editable.'}
 (root/'capture.json').write_text(json.dumps(report,indent=2));print(json.dumps({'total_triangles':report['total_triangles'],'snapshot':str(snapshot)}))
if __name__=='__main__':main()
