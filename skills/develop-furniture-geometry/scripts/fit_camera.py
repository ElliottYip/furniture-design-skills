"""Fit a camera candidate to declared 3D/2D landmarks; never move geometry."""
import argparse,json,sys,math,hashlib
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def fileinfo(p,role):return {'path':str(Path(p).resolve()),'sha256':hashlib.sha256(Path(p).read_bytes()).hexdigest(),'role':role}
def main():
 p=argparse.ArgumentParser();p.add_argument('--spec',type=Path,required=True);p.add_argument('--view',required=True);p.add_argument('--out-blend',type=Path,required=True);p.add_argument('--out-report',type=Path,required=True);p.add_argument('--iterations',type=int,default=60)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);source=Path(bpy.data.filepath).resolve();spec=json.loads(a.spec.read_text());view=next(v for v in spec['views'] if v['id']==a.view)
 if a.out_blend.resolve()==source or a.out_blend.exists():raise ValueError('write a new camera candidate path')
 cam=bpy.data.objects[view['camera']]
 if cam.parent:raise ValueError('camera fitting requires an unparented camera; prepare an independent candidate')
 points=[];target=[]
 for mark in view.get('landmarks',[]):
  ob=bpy.data.objects[spec['objects'][mark['part']]['object']];points.append(ob.matrix_world@Vector(mark['local_point']));target.extend(mark['pixel'])
 if len(points)<6:raise ValueError('at least 6 distributed correspondences required; use manual camera estimation otherwise')
 sc=bpy.context.scene;width,height=view['image_size'];sc.render.resolution_x=width;sc.render.resolution_y=height;sc.render.resolution_percentage=100
 if sc.render.pixel_aspect_x!=sc.render.pixel_aspect_y:raise ValueError('square pixels required')
 cam.rotation_mode='XYZ'
 zoom=cam.data.lens if cam.data.type=='PERSP' else cam.data.ortho_scale
 x=np.array([*cam.location,*cam.rotation_euler,math.log(zoom)],dtype=float);target=np.array(target)/math.hypot(width,height)
 bounds=view.get('fit_zoom_range',[10,180] if cam.data.type=='PERSP' else [.1,100]);lo,hi=map(math.log,bounds)
 def setstate(x):
  cam.location=x[:3];cam.rotation_euler=x[3:6]
  if cam.data.type=='PERSP':cam.data.lens=math.exp(float(x[6]))
  else:cam.data.ortho_scale=math.exp(float(x[6]))
  bpy.context.view_layer.update()
 def residual(x):
  setstate(x);out=[]
  for point in points:
   q=world_to_camera_view(sc,cam,point)
   if q.z<=0:return np.full(len(target),1e3)
   out.extend([q.x*width,(1-q.y)*height])
  return np.array(out)/math.hypot(width,height)-target
 initial=residual(x);best=float(initial@initial);damping=1e-3;iterations=0
 for iteration in range(a.iterations):
  iterations=iteration+1;r=residual(x);j=np.empty((len(r),7));eps=1e-4
  for col in range(7):
   xx=x.copy();xx[col]+=eps;j[:,col]=(residual(xx)-r)/eps
  step=np.linalg.solve(j.T@j+damping*np.eye(7),-j.T@r);trial=x+step;trial[6]=np.clip(trial[6],lo,hi);rr=residual(trial);cost=float(rr@rr)
  if cost<best:
   x=trial;best=cost;damping=max(1e-8,damping*.4)
   if np.linalg.norm(step)<1e-6:break
  else:damping=min(1e8,damping*5)
 final=residual(x);rank=int(np.linalg.matrix_rank(np.array([list(p) for p in points])-np.mean(np.array([list(p) for p in points]),axis=0),tol=1e-5))
 inputs=[fileinfo(source,'model'),fileinfo(a.spec,'spec')]
 bpy.context.preferences.filepaths.save_version=0;a.out_blend.parent.mkdir(parents=True,exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=str(a.out_blend.resolve()))
 report={'schema':2,'status':'CANDIDATE_AMBIGUOUS' if rank<3 else 'CANDIDATE_REQUIRES_VISUAL_REVIEW','inputs':inputs,'output':fileinfo(a.out_blend,'camera_candidate'),'view':a.view,'initial_rms_norm':float(np.sqrt(np.mean(initial**2))),'final_rms_norm':float(np.sqrt(np.mean(final**2))),'landmark_spatial_rank':rank,'iterations':iterations,'camera':{'location':list(cam.location),'rotation_euler':list(cam.rotation_euler),'type':cam.data.type,'zoom':math.exp(float(x[6]))},'limitations':['Fitting correspondences does not establish true camera calibration or true geometry','Planar or symmetric points can be ambiguous','Do not change geometry to compensate for a camera error; inspect overlay before accepting']}
 a.out_report.parent.mkdir(parents=True,exist_ok=True);a.out_report.write_text(json.dumps(report,indent=2));print(json.dumps({'status':report['status'],'initial':report['initial_rms_norm'],'final':report['final_rms_norm']}))
if __name__=='__main__':main()
