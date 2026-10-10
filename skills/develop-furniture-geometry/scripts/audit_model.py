"""Read-only audit of evaluated Blender geometry and declared reference constraints."""
import argparse,json,sys,math,hashlib
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shape_core import section_width,raster,compare_masks,relation_result

def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def bound(p,role):return {'path':str(Path(p).resolve()),'sha256':digest(p),'role':role}
def args():
 p=argparse.ArgumentParser();p.add_argument('--spec',required=True,type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--mask-size',type=int,default=192)
 return p.parse_args(sys.argv[sys.argv.index('--')+1:])
def geometry(name):
 ob=bpy.data.objects.get(name)
 if ob is None or ob.type not in {'MESH','CURVE','SURFACE','FONT'}:raise ValueError('missing geometry object: '+name)
 ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();me.calc_loop_triangles()
 verts=[tuple(ob.matrix_world@v.co) for v in me.vertices];tris=[tuple(t.vertices) for t in me.loop_triangles]
 if not verts or not tris:raise ValueError('empty geometry: '+name)
 bm=bmesh.new();bm.from_mesh(me)
 stats={'evaluated_vertices':len(verts),'evaluated_polygons':len(me.polygons),'evaluated_triangles':len(tris),'boundary_edges':sum(e.is_boundary for e in bm.edges),'nonmanifold_including_boundary':sum(not e.is_manifold for e in bm.edges),'nonmanifold_interior_edges':sum(not e.is_manifold and not e.is_boundary for e in bm.edges),'degenerate_triangles':sum((Vector(verts[t[1]])-Vector(verts[t[0]])).cross(Vector(verts[t[2]])-Vector(verts[t[0]])).length<1e-12 for t in tris)}
 if ob.type=='MESH':stats.update(source_vertices=len(ob.data.vertices),source_polygons=len(ob.data.polygons),source_quads=sum(len(p.vertices)==4 for p in ob.data.polygons))
 bm.free();ev.to_mesh_clear();return verts,tris,stats

def overlay(path,reference,ref,pred,w,h):
 # Diagnostic image produced from the actual reference and projected mask, not a generated render.
 image=bpy.data.images.load(str(reference),check_existing=False);iw,ih=image.size;pix=list(image.pixels);out=[]
 for yy in range(h-1,-1,-1):
  for xx in range(w):
   i=yy*w+xx;source=((ih-1-min(ih-1,int(yy*ih/h)))*iw+min(iw-1,int(xx*iw/w)))*4
   c=pix[source:source+3];color=(.1,.7,.3) if pred[i] and ref[i] else ((.1,.65,1) if pred[i] else ((1,.15,.2) if ref[i] else None))
   out.extend([(.4*c[k]+.6*color[k]) if color else c[k] for k in range(3)]+[1])
 im=bpy.data.images.new(path.stem,width=w,height=h);im.pixels=out;im.filepath_raw=str(path);im.file_format='PNG';im.save();bpy.data.images.remove(im);bpy.data.images.remove(image)

def main():
 a=args();a.spec=a.spec.resolve();a.out=a.out.resolve();a.out.parent.mkdir(parents=True,exist_ok=True)
 if a.out.exists():raise ValueError('use a new report path; old evidence is immutable')
 if not bpy.data.filepath:raise ValueError('save the source blend before auditing')
 if bpy.data.is_dirty:raise ValueError('unsaved scene changes; save and reopen before auditing')
 spec=json.loads(a.spec.read_text());checks=[];inputs=[bound(bpy.data.filepath,'model'),bound(a.spec,'spec')]
 def add(cat,id,ok,**data):checks.append({'category':cat,'id':id,'status':'PASS' if ok else 'FAIL',**data})
 if spec.get('schema')!=2:raise ValueError('spec schema must be 2')
 if not 32<=a.mask_size<=2048:raise ValueError('mask-size must be between 32 and 2048')
 required=spec.get('required_checks')
 allowed={'dimensions','relations','contacts','views','topology','references'}
 if not isinstance(required,list) or not required or set(required)-allowed:raise ValueError('declare non-empty required_checks using known categories')
 if spec.get('purpose')=='reference_reconstruction':
  required=sorted(set(required)|{'references','dimensions','relations','views','topology'})
 refs={}
 for r in spec.get('references',[]):
  if r['id'] in refs:raise ValueError('duplicate reference ID')
  p=(a.spec.parent/r['path']).resolve()
  if not p.is_file() or digest(p)!=r['sha256']:raise ValueError('reference hash drift: '+r['id'])
  if r.get('source_kind') not in {'observed','generated','self_render'}:raise ValueError('declare reference source_kind')
  refs[r['id']]={**r,'resolved':p};inputs.append(bound(p,'reference'))
  add('references',r['id'],r.get('consistency')=='accepted',source_kind=r['source_kind'],reason=r.get('consistency','NOT_CHECKED'))
 objects=spec.get('objects',{})
 if len({v['object'] for v in objects.values()})!=len(objects):raise ValueError('each part must name a distinct Blender object')
 if not objects:raise ValueError('declare objects')
 geo={pid:geometry(d['object']) for pid,d in objects.items()}
 scale=bpy.context.scene.unit_settings.scale_length
 if not math.isfinite(scale) or scale<=0:raise ValueError('invalid unit scale')
 for pid,(vv,tt,st) in geo.items():
  solid=objects[pid].get('solid')
  if not isinstance(solid,bool):raise ValueError('declare solid boolean per part')
  ok=st['nonmanifold_interior_edges']==0 and st['degenerate_triangles']==0 and (not solid or st['boundary_edges']==0)
  add('topology',pid,ok,solid=solid,**st)
 for c in spec.get('dimensions',[]):
  vv=[v for pid in c['parts'] for v in geo[pid][0]];axis='xyz'.index(c['axis']);mm=(max(v[axis] for v in vv)-min(v[axis] for v in vv))*scale*1000
  target=float(c['target_mm']);tol=float(c['tolerance_mm'])
  if target<=0 or tol<0 or c.get('basis') not in {'measured','user_target','design_assumed'}:raise ValueError('invalid dimension target/tolerance/basis')
  add('dimensions',c['id'],abs(mm-target)<=tol,measured_mm=mm,target_mm=target,tolerance_mm=tol,basis=c['basis'])
 for c in spec.get('relations',[]):
  vv,tt,_=geo[c['part']]
  if c.get('frame'):
   fr=bpy.data.objects[c['frame']]
   if any(abs(s-1)>1e-6 for s in fr.matrix_world.to_scale()):raise ValueError('section frame must have unit scale')
   inv=fr.matrix_world.inverted();vv=[tuple(inv@Vector(v)) for v in vv]
  if c.get('frame') is None and c.get('frame_basis')!='world_declared':raise ValueError('declare section frame or world_declared basis')
  axis='xyz'.index(c.get('height_axis','z'));wax='xyz'.index(c.get('width_axis','x'))
  if axis==wax:raise ValueError('height and width axes must differ')
  wa=section_width(vv,tt,c['numerator_fraction'],axis,wax);wb=section_width(vv,tt,c['denominator_fraction'],axis,wax)
  if wb<=1e-12:raise ValueError('zero denominator section')
  ratio=wa/wb;add('relations',c['id'],relation_result(ratio,c),ratio=ratio,numerator_width_mm=wa*scale*1000,denominator_width_mm=wb*scale*1000,operator=c['operator'])
 for c in spec.get('contacts',[]):
  av,at,_=geo[c['a']];bv,bt,_=geo[c['b']];ta=BVHTree.FromPolygons(av,at,all_triangles=True);tb=BVHTree.FromPolygons(bv,bt,all_triangles=True)
  distances=[]
  for vertices,tree in [(av,tb),(bv,ta)]:
   for v in vertices[::max(1,len(vertices)//2000)]:
    hit=tree.find_nearest(Vector(v))
    if hit[0] is not None:distances.append(hit[3])
  if not distances:raise ValueError('no contact samples')
  gap=min(distances)*scale*1000
  if c['max_gap_mm']<0:raise ValueError('negative contact tolerance')
  add('contacts',c['id'],gap<=c['max_gap_mm'],sampled_min_gap_mm=gap,max_gap_mm=c['max_gap_mm'],method='bidirectional sampled vertex-to-surface; not intersection or load verification')
 scene=bpy.context.scene;old=(scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage)
 try:
  for view in spec.get('views',[]):
   ref=refs[view['reference']]
   if ref['source_kind']=='self_render':add('views',view['id'],False,reason='self-render cannot validate reconstruction');continue
   cam=bpy.data.objects.get(view['camera'])
   if not cam or cam.type!='CAMERA':raise ValueError('missing camera')
   width,height=view['image_size'];scene.render.resolution_x=width;scene.render.resolution_y=height;scene.render.resolution_percentage=100
   image=bpy.data.images.load(str(ref['resolved']),check_existing=False)
   if tuple(image.size)!=(width,height):raise ValueError('reference size does not match annotation dimensions')
   bpy.data.images.remove(image)
   if scene.render.pixel_aspect_x!=scene.render.pixel_aspect_y:raise ValueError('non-square pixels unsupported')
   local=[]
   if not view.get('silhouettes') and not view.get('landmarks'):raise ValueError('view has no actual comparison annotations')
   camera_ok=view.get('camera_review')=='accepted';add('views',view['id']+':camera',camera_ok,reason=view.get('camera_review','NOT_CHECKED'))
   for annotation in view.get('silhouettes',[]):
    w=a.mask_size;h=max(1,round(w*height/width));sx=w/width;sy=h/height
    polygons=[[tuple((p[0]*sx,p[1]*sy)) for p in poly] for poly in annotation['polygons']]
    rm=raster(polygons,w,h)
    if annotation.get('holes'):
     holes=raster([[(x*sx,y*sy) for x,y in poly] for poly in annotation['holes']],w,h);rm=bytearray(a and not b for a,b in zip(rm,holes))
    vv,tt,_=geo[annotation['part']];projected=[world_to_camera_view(scene,cam,Vector(v)) for v in vv]
    if any(v.z<=0 for v in projected):raise ValueError('geometry crosses camera near plane; fit camera first')
    pm=raster([[(projected[i].x*w,(1-projected[i].y)*h) for i in t] for t in tt],w,h)
    # Only compare explicitly annotated valid pixels; do not invent hidden boundaries.
    if annotation.get('visible_region'):
     valid=raster([[(x*sx,y*sy) for x,y in poly] for poly in annotation['visible_region']],w,h)
     rm=bytearray(a and b for a,b in zip(rm,valid));pm=bytearray(a and b for a,b in zip(pm,valid))
    metrics=compare_masks(pm,rm,w,h);threshold=annotation['thresholds']
    if not 0<=threshold.get('min_iou',0)<=1 or threshold.get('max_boundary_p95_norm',0)<0:raise ValueError('invalid silhouette threshold range')
    if not threshold or set(threshold)-{'min_iou','max_boundary_p95_norm'}:raise ValueError('explicit silhouette thresholds required')
    ok=(metrics['iou']>=threshold.get('min_iou',0) and metrics['boundary_p95_norm']<=threshold.get('max_boundary_p95_norm',1))
    overlaydir=a.out.parent/(a.out.stem+'-overlays');overlaydir.mkdir(parents=True,exist_ok=True)
    out=overlaydir/(view['id']+'-'+annotation['part']+'-overlay.png');overlay(out,ref['resolved'],rm,pm,w,h)
    add('views',view['id']+':'+annotation['part'],ok,**metrics,thresholds=threshold,overlay=bound(out,'comparison_overlay'),source_kind=ref['source_kind'])
   lm=[]
   for mark in view.get('landmarks',[]):
    ob=bpy.data.objects[objects[mark['part']]['object']];point=ob.matrix_world@Vector(mark['local_point']);q=world_to_camera_view(scene,cam,point)
    if q.z<=0:raise ValueError('landmark behind camera')
    if mark['max_error_norm']<0:raise ValueError('negative landmark tolerance')
    delta=math.hypot(q.x*width-mark['pixel'][0],(1-q.y)*height-mark['pixel'][1])/math.hypot(width,height);lm.append(delta)
    add('views',view['id']+':'+mark['id'],delta<=mark['max_error_norm'],error_norm=delta,max_error_norm=mark['max_error_norm'])
 finally:scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage=old
 missing=sorted(set(required)-{c['category'] for c in checks})
 failed=[c['id'] for c in checks if c['status']=='FAIL']
 status='FAIL' if failed else ('INCOMPLETE' if missing else 'PASS')
 report={'schema':2,'status':status,'inputs':inputs,'checks':checks,'missing_required_categories':missing,'failed':failed,'limitations':['Only declared constraints checked','Generated reference views remain design assumptions','Self-intersection, load capacity and production tolerances NOT_CHECKED','Contact metric is sampled, not proof of exact assembly contact'],'blender_version':bpy.app.version_string}
 a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':status,'failed':failed,'missing':missing,'report':str(a.out)}))
 if status!='PASS':raise SystemExit(2)
if __name__=='__main__':main()
