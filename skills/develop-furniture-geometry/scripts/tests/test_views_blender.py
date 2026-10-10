"""Exercise actual saved Blender geometry, with changed input coordinates."""
import json
import sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from input_views import compile_views, drawing_svg, binding
from build_from_views import build
from test_input_views import fixture

out=Path(sys.argv[sys.argv.index('--')+1]).resolve();out.mkdir(parents=True,exist_ok=False)
data=fixture(out)
heights=[];cases=[]
for revision,delta in ((1,0),(2,50)):
    if delta:
        for k in ('a0','a1','a2','a3'):
            for v in ('front','side'):data['points'][k]['views'][v][1]+=delta
    source=out/f'input-r{revision}.json';source.write_text(json.dumps(data,indent=2))
    svg=out/f'input-r{revision}.svg';svg.write_text(drawing_svg(data))
    compiled=compile_views(data,out)
    compiled['inputs']=[binding(source,'input_views'),binding(svg,'input_drawing')]+compiled.pop('reference_inputs')
    construction=out/f'construction-r{revision}.json';construction.write_text(json.dumps(compiled,indent=2))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    report=build(construction)
    model=out/f'model-r{revision}.blend';bpy.ops.wm.save_as_mainfile(filepath=str(model))
    bpy.ops.wm.open_mainfile(filepath=str(model))
    leg=bpy.data.objects['TestLeg'];arm=bpy.data.objects['TestArm']
    a=Vector((.3,-.3,0));b=Vector((.25,-.23,.4));axis=(b-a).normalized()
    verts=[leg.matrix_world@v.co for v in leg.data.vertices]
    groups=[[p for p in verts if abs((p-end).dot(axis))<1e-5] for end in (a,b)]
    errors=[]
    for ring,end in zip(groups,(a,b)):
        assert len(ring)==24, len(ring)
        center=sum(ring,Vector())/len(ring);errors.append((center-end).length*1000)
    assert max(errors)<.001,errors
    zs=[(arm.matrix_world@v.co).z*1000 for v in arm.data.vertices]
    assert max(abs(z-(600+delta)) for z in zs)<.001,zs
    heights.append(sum(zs)/len(zs))
    assert json.loads(leg['input_point_ids'])==['leg0','leg1']
    report['outputs']=[binding(model,'model')]
    (out/f'build-r{revision}.json').write_text(json.dumps(report,indent=2))
    cases.append({'revision':revision,'arm_height_mm':heights[-1],'rod_endpoint_center_error_mm':max(errors),'source_mapping':True})
assert abs(heights[1]-heights[0]-50)<.001
# Stale drawings cannot be used silently.
svg.write_text(svg.read_text()+'\n<!-- changed -->')
bpy.ops.wm.read_factory_settings(use_empty=True)
try:build(construction)
except ValueError as e:assert 'Stale input' in str(e)
else:raise AssertionError('Changed drawing accepted')
# Restore exact valid bytes for saved evidence.
svg.write_text(drawing_svg(data))
result={'status':'PASS','scope':'Synthetic input-to-actual-Blender geometry linkage; not original chair reconstruction',
        'cases':cases,'changed_input_height_delta_mm':heights[1]-heights[0],'stale_input_rejected':True}
(out/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
