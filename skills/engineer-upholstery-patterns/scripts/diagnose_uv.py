"""Measure actual per-loop UVs; optionally unwrap and render corresponding surfaces/islands."""
import argparse,json,sys,math,hashlib
from pathlib import Path
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def info(p,role):return {'path':str(Path(p).resolve()),'sha256':hashlib.sha256(Path(p).read_bytes()).hexdigest(),'role':role}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--objects',required=True,nargs='+');ap.add_argument('--out',required=True,type=Path);ap.add_argument('--spec',type=Path);ap.add_argument('--unwrap',action='store_true');ap.add_argument('--out-blend',type=Path);ap.add_argument('--preview',type=Path)
 a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);source=Path(bpy.data.filepath).resolve();inputs=[info(source,'model')]
 if a.out.exists() or (a.preview and a.preview.exists()):raise ValueError('use new output paths for UV evidence')
 if a.spec:inputs.append(info(a.spec,'spec'))
 if a.unwrap and (not a.out_blend or a.out_blend.exists() or a.out_blend.resolve()==source):raise ValueError('unwrap requires a new --out-blend path')
 records=[];draw=[];failed=[];scene=bpy.context.scene;camera=scene.camera
 for name in a.objects:
  ob=bpy.data.objects.get(name)
  if not ob or ob.type!='MESH':raise ValueError('missing mesh: '+name)
  if a.unwrap:
   bpy.ops.object.select_all(action='DESELECT');ob.hide_set(False);ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.02);bpy.ops.object.mode_set(mode='OBJECT')
  me=ob.data
  if not me.uv_layers.active:failed.append(name+':missing_uv');continue
  uv=me.uv_layers.active.data;me.calc_loop_triangles();edges=[];triangles=[];areas=[];zero=0;negative=0
  for tri in me.loop_triangles:
   xyz=[ob.matrix_world@me.vertices[i].co for i in tri.vertices];uu=[Vector(uv[li].uv) for li in tri.loops]
   a3=(xyz[1]-xyz[0]).cross(xyz[2]-xyz[0]).length/2;a2=((uu[1].x-uu[0].x)*(uu[2].y-uu[0].y)-(uu[1].y-uu[0].y)*(uu[2].x-uu[0].x))/2
   if a3<1e-12 or abs(a2)<1e-12:zero+=1
   if a2<0:negative+=1
   areas.append((abs(a2),a3))
   for i in range(3):
    l3=(xyz[i]-xyz[(i+1)%3]).length;lu=(uu[i]-uu[(i+1)%3]).length
    if l3>1e-12:edges.append((lu,l3))
   if camera:projected=[tuple(world_to_camera_view(scene,camera,v))[:2] for v in xyz]
   else:projected=[(v.x,v.z) for v in xyz]
   triangles.append({'uv':[list(v) for v in uu],'projected':projected})
  denom=sum(u*u for u,l in edges)
  if not edges or denom<=1e-12:failed.append(name+':degenerate_uv');continue
  s=sum(u*l for u,l in edges)/denom;dist=sorted(abs(u*s/l-1)*100 for u,l in edges);ad=sorted(abs(u*s*s/t-1)*100 for u,t in areas if t>1e-12)
  report={'object':name,'source_triangles':len(triangles),'mean_edge_distortion_percent':sum(dist)/len(dist),'p95_edge_distortion_percent':dist[min(len(dist)-1,int(.95*len(dist)))],'mean_area_distortion_percent':sum(ad)/len(ad) if ad else None,'zero_area_triangles':zero,'negative_signed_uv_triangles':negative,'modifiers_not_evaluated':[m.type for m in ob.modifiers],'scope':'actual control cover surface per-loop UVs; independently normalized per object'}
  if zero:failed.append(name+':zero_area')
  records.append(report);draw.append((name,triangles,report))
 output=None
 if a.unwrap:
  a.out_blend.parent.mkdir(parents=True,exist_ok=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(a.out_blend.resolve()));output=info(a.out_blend,'unwrapped_model')
 report={'schema':2,'status':'FAIL' if failed else 'DIAGNOSTIC_ONLY','inputs':inputs,'output':output,'objects':records,'failed':failed,'not_checked':['UV overlap','material strain and grain','seam matching and allowance','production cutting dimensions'],'purpose':'TEXTURE_UV_ONLY','method':'angle-based unwrap when requested; relative edge scale fitted per object for geometric distortion only'}
 a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(report,indent=2))
 if a.preview and draw:
  # New scene: actual projected 3D triangles and their actual UV triangle coordinates.
  preview=bpy.data.scenes.new('UV_DIAGNOSTIC');bpy.context.window.scene=preview
  def mat(n,c):
   m=bpy.data.materials.new(n);m.use_nodes=True;ns=m.node_tree.nodes;ns.clear();e=ns.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);o=ns.new('ShaderNodeOutputMaterial');m.node_tree.links.new(e.outputs[0],o.inputs[0]);return m
  ink=mat('UV ink',(.035,.055,.05));paper=mat('UV paper',(.93,.93,.90));colors=[mat('UV green',(.25,.6,.43)),mat('UV orange',(.85,.48,.22))]
  def mesh(n,v,f,m):
   me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);ob=bpy.data.objects.new(n,me);preview.collection.objects.link(ob);ob.data.materials.append(m);return ob
  def text(s,x,y,size=.04):
   cu=bpy.data.curves.new(s,'FONT');cu.body=s;cu.size=size;o=bpy.data.objects.new(s,cu);preview.collection.objects.link(o);o.location=(x,y,.1);o.data.materials.append(ink)
  n=len(draw);height=n*1.05+.6
  mesh('Paper',[(-.1,-.2,-.1),(3.1,-.2,-.1),(3.1,height+.2,-.1),(-.1,height+.2,-.1)],[(0,1,2,3)],paper)
  text('ACTUAL COVER SURFACES  /  UV ISLANDS',.08,height-.12,.065)
  text('TEXTURE UV ONLY - NO CUTTING DIMENSIONS',.08,.01,.045)
  for row,(name,tris,r) in enumerate(draw):
   cy=height-.76-row*1.05;text(name,.08,cy+.43,.04)
   for col,kind in enumerate(['projected','uv']):
    points=[p for t in tris for p in t[kind]];xmin=min(p[0] for p in points);xmax=max(p[0] for p in points);ymin=min(p[1] for p in points);ymax=max(p[1] for p in points);scale=.72/max(xmax-xmin,ymax-ymin);cx=.77+col*1.45
    v=[(cx+(p[0]-(xmin+xmax)/2)*scale,cy+(p[1]-(ymin+ymax)/2)*scale,0) for p in points];f=[(i,i+1,i+2) for i in range(0,len(v),3)];ob=mesh(name+' '+kind,v,f,colors[row%2]);wire=ob.copy();wire.data=ob.data.copy();preview.collection.objects.link(wire);wire.location.z=.003;wire.data.materials.clear();wire.data.materials.append(ink);m=wire.modifiers.new('UV triangle edges','WIREFRAME');m.thickness=.0008
   text('mean edge %.2f%%  |  P95 %.2f%%'%(r['mean_edge_distortion_percent'],r['p95_edge_distortion_percent']),1.56,cy-.45,.03)
  cd=bpy.data.cameras.new('UV camera');cam=bpy.data.objects.new('UV camera',cd);preview.collection.objects.link(cam);cam.location=(1.5,height/2,5);cd.type='ORTHO';cd.ortho_scale=3.2;preview.camera=cam;preview.render.engine='CYCLES';preview.cycles.samples=4;preview.render.resolution_x=1400;preview.render.resolution_y=round(1400*(height+.15)/3.2);preview.render.resolution_percentage=100;preview.view_settings.view_transform='Standard';a.preview.parent.mkdir(parents=True,exist_ok=True);preview.render.filepath=str(a.preview.resolve());bpy.ops.render.render(write_still=True)
 print(json.dumps({'status':report['status'],'objects':len(records),'failed':failed}))
 if failed:raise SystemExit(2)
if __name__=='__main__':main()
