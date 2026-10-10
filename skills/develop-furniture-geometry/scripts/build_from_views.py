"""Blender constructor for compiled input drawings; run in a separate background scene."""
import argparse
import json
import sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from input_views import sha, binding

def build(path):
    path = Path(path).resolve()
    data = json.loads(path.read_text())
    if data.get('schema') != 'furniture-construction-1' or data.get('units') != 'mm':
        raise ValueError('Invalid construction input')
    for item in data['inputs']:
        if sha(item['path']) != item['sha256']:
            raise ValueError('Stale input: ' + item['path'])
    # Do not clear or silently reuse geometry in a user's existing scene.
    if any(p['id'] in bpy.data.objects for p in data['parts']):
        raise ValueError('Object ID already exists; use an isolated scene or revision')
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 1
    points = {k: Vector(v)/1000 for k,v in data['points'].items()}
    collection = bpy.data.collections.new('InputViewGeometry')
    sc.collection.children.link(collection)
    records = []
    for part in data['parts']:
        ids = part.get('endpoints') or [i for row in part['rows'] for i in row]
        if part['type'] == 'straight_rod':
            a,b = [points[i] for i in ids]; direction = b-a
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=part['radius_mm']/1000,
                                               depth=direction.length, location=(a+b)/2)
            obj = bpy.context.object
            obj.rotation_mode = 'QUATERNION'
            obj.rotation_quaternion = direction.to_track_quat('Z','Y')
        else:
            rows = part['rows']; width = len(rows[0])
            faces = [(r*width+c, r*width+c+1, (r+1)*width+c+1, (r+1)*width+c)
                     for r in range(len(rows)-1) for c in range(width-1)]
            mesh = bpy.data.meshes.new(part['id'] + 'Mesh')
            mesh.from_pydata([points[i] for i in ids], [], faces); mesh.update()
            obj = bpy.data.objects.new(part['id'], mesh)
            collection.objects.link(obj)
            if part.get('thickness_mm',0):
                mod = obj.modifiers.new('ThicknessFromDrawing', 'SOLIDIFY')
                mod.thickness = part['thickness_mm']/1000; mod.offset = -1
            for polygon in mesh.polygons: polygon.use_smooth = True
        obj.name = part['id']
        if obj.name not in collection.objects:
            for old in list(obj.users_collection): old.objects.unlink(obj)
            collection.objects.link(obj)
        obj['construction_sha256'] = sha(path)
        obj['input_point_ids'] = json.dumps(ids)
        obj['construction_type'] = part['type']
        records.append({'object': obj.name, 'type': part['type'], 'input_point_ids': ids})
    bpy.context.view_layer.update()
    return {'status': 'CONSTRUCTED_NOT_REFERENCE_MATCHED',
            'inputs': [binding(path, 'construction')] + data['inputs'], 'objects': records,
            'limitations': ['No automatic image tracing', 'No independent image match certification',
                            'Grid is a control surface; smooth interpolation requires a separate explicit construction']}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--construction', required=True)
    ap.add_argument('--spec', help='Locked project spec, required when registering under an active spec'); ap.add_argument('--out-blend', required=True); ap.add_argument('--out-report', required=True)
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    out=Path(args.out_blend).resolve(); report=Path(args.out_report).resolve()
    if out.exists() or report.exists(): raise ValueError('Output already exists')
    if not bpy.data.filepath:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    result=build(args.construction)
    if args.spec: result['inputs'].append(binding(args.spec, 'spec'))
    out.parent.mkdir(parents=True,exist_ok=True);report.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    result['outputs']=[binding(out,'model')]
    report.write_text(json.dumps(result, indent=2))
if __name__=='__main__': main()
