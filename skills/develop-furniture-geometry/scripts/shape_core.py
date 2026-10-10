"""Deterministic geometry/outline metrics. No model calls or image synthesis."""
import math
from collections import deque

def section_width(vertices,triangles,height_fraction,axis=2,width_axis=0):
 if not 0<height_fraction<1:raise ValueError('section fraction must lie strictly inside (0,1)')
 vals=[v[axis] for v in vertices];level=min(vals)+(max(vals)-min(vals))*height_fraction;xs=[]
 for tri in triangles:
  for i in range(3):
   a,b=vertices[tri[i]],vertices[tri[(i+1)%3]];da,db=a[axis]-level,b[axis]-level
   if abs(da)<1e-10:xs.append(a[width_axis])
   if da*db<0:
    t=da/(da-db);xs.append(a[width_axis]+t*(b[width_axis]-a[width_axis]))
 if not xs:raise ValueError('section does not intersect geometry')
 return max(xs)-min(xs)

def raster(polygons,width,height):
 """Scanline union of polygon interiors, clipped to image."""
 mask=bytearray(width*height)
 for poly in polygons:
  if len(poly)<3:continue
  y0=max(0,math.floor(min(p[1] for p in poly)));y1=min(height-1,math.ceil(max(p[1] for p in poly)))
  for y in range(y0,y1+1):
   scan=y+.5;cross=[]
   for a,b in zip(poly,poly[1:]+poly[:1]):
    if (a[1]<=scan<b[1]) or (b[1]<=scan<a[1]):cross.append(a[0]+(scan-a[1])*(b[0]-a[0])/(b[1]-a[1]))
   cross.sort()
   for j in range(0,len(cross)-1,2):
    left=max(0,math.ceil(cross[j]-.5));right=min(width-1,math.floor(cross[j+1]-.5))
    if right>=left:mask[y*width+left:y*width+right+1]=b'\1'*(right-left+1)
 return mask

def boundary(mask,w,h):
 return [i for i,v in enumerate(mask) if v and (i%w==0 or i%w==w-1 or i<w or i>=w*(h-1) or not(mask[i-1] and mask[i+1] and mask[i-w] and mask[i+w]))]
def compare_masks(pred,ref,w,h):
 union=sum(bool(a or b) for a,b in zip(pred,ref));intersection=sum(bool(a and b) for a,b in zip(pred,ref))
 if not union or not any(ref) or not any(pred):raise ValueError('empty reference or projected mask')
 a=boundary(pred,w,h);b=boundary(ref,w,h)
 # Exact Euclidean nearest distances between boundary pixel centres; bounded review resolution.
 def distances(src,dst):
  pts=[(i%w,i//w) for i in dst]
  return [math.sqrt(min((i%w-x)**2+(i//w-y)**2 for x,y in pts)) for i in src]
 ds=sorted(distances(a,b)+distances(b,a));diag=math.hypot(w,h)
 return {'iou':intersection/union,'boundary_mean_norm':sum(ds)/len(ds)/diag,'boundary_p95_norm':ds[min(len(ds)-1,int(.95*len(ds)))]/diag}

def relation_result(ratio,c):
 if not math.isfinite(ratio):return False
 op=c['operator']
 if op=='lt':ok=ratio<1
 elif op=='gt':ok=ratio>1
 elif op=='range':ok=True
 else:raise ValueError('unknown relation operator')
 if 'min_ratio' in c:ok=ok and ratio>=c['min_ratio']
 if 'max_ratio' in c:ok=ok and ratio<=c['max_ratio']
 if op=='range' and not any(k in c for k in ['min_ratio','max_ratio']):raise ValueError('range requires bounds')
 return ok
