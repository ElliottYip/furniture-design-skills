"""Compile explicit orthographic drawing coordinates BEFORE Blender construction.
No photo inference, automatic tracing, or implicit spline fitting is performed.
"""
import argparse
import hashlib
import html
import json
import math
from pathlib import Path

AXES = {'front': (0, 2), 'side': (1, 2), 'top': (0, 1)}

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def binding(path, role):
    p = Path(path).resolve()
    return {'path': str(p), 'sha256': sha(p), 'role': role}

def finite(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)

def compile_views(data, base):
    if data.get('schema') != 'furniture-input-views-1' or data.get('units') != 'mm':
        raise ValueError('Expected furniture-input-views-1, millimetres')
    tol = data.get('coordinate_tolerance_mm')
    if not finite(tol) or not 0 <= tol <= 5:
        raise ValueError('Declare drawing coordinate tolerance within 0..5 mm')
    sources = {}
    for source in data['sources']:
        sid = source['id']
        if sid in sources or source['kind'] not in ('observed', 'generated', 'design_assumed'):
            raise ValueError('Duplicate source or invalid source kind')
        p = (base / source['path']).resolve()
        if sha(p) != source['sha256']:
            raise ValueError('Source hash mismatch: ' + sid)
        sources[sid] = binding(p, 'reference')
    if not sources:
        raise ValueError('A traceable reference or design brief is required')
    points = {}
    for pid, point in data['points'].items():
        if point.get('basis') not in ('measured', 'user_target', 'design_assumed'):
            raise ValueError('Point basis missing: ' + pid)
        if not point.get('source_ids') or any(s not in sources for s in point['source_ids']):
            raise ValueError('Point source missing: ' + pid)
        coords = point['views']
        if set(coords) != set(AXES):
            raise ValueError('All three input views required for ' + pid)
        resolved = [None] * 3
        for view, axes in AXES.items():
            pair = coords[view]
            if len(pair) != 2 or not all(finite(v) for v in pair):
                raise ValueError('Invalid coordinates: ' + pid)
            for axis, value in zip(axes, pair):
                if resolved[axis] is not None and abs(resolved[axis] - value) > tol:
                    raise ValueError('View conflict: ' + pid + ' axis ' + 'XYZ'[axis])
                # Deterministic master: front supplies X,Z; side supplies Y.
                if resolved[axis] is None:
                    resolved[axis] = value
        points[pid] = resolved
    parts = data['parts']
    if not points or not parts or len({p['id'] for p in parts}) != len(parts):
        raise ValueError('Nonempty points and unique parts required')
    used = set()
    for part in parts:
        typ = part['type']
        if typ == 'straight_rod':
            ids = part['endpoints']
            if len(ids) != 2 or ids[0] == ids[1]:
                raise ValueError('Straight rod requires two different endpoints')
            if not finite(part['radius_mm']) or part['radius_mm'] <= 0:
                raise ValueError('Positive radius required')
        elif typ == 'section_grid':
            rows = part['rows']
            if len(rows) < 2 or len(rows[0]) < 2 or any(len(r) != len(rows[0]) for r in rows):
                raise ValueError('Section grid requires matching ordered rows')
            ids = [p for row in rows for p in row]
            if len(set(ids)) != len(ids):
                raise ValueError('Duplicate grid point IDs')
            if not finite(part.get('thickness_mm', 0)) or part.get('thickness_mm', 0) < 0:
                raise ValueError('Invalid surface thickness')
        else:
            raise ValueError('Unsupported construction: ' + typ)
        if any(p not in points for p in ids):
            raise ValueError('Part references unknown point')
        if typ == 'straight_rod' and math.dist(points[ids[0]], points[ids[1]]) <= 1e-6:
            raise ValueError('Zero length rod')
        used.update(ids)
    if set(points) != used:
        raise ValueError('Unused drawing points: ' + ', '.join(sorted(set(points) - used)))
    relations = data.get('relations', [])
    for relation in relations:
        # Signed height difference captures, for example, armrest above seat.
        if relation['type'] != 'height_delta':
            raise ValueError('Unsupported relation')
        a, b = relation['points']
        actual = points[a][2] - points[b][2]
        low, high = relation['range_mm']
        if not all(finite(v) for v in (low, high)) or low > high or not low <= actual <= high:
            raise ValueError('Drawing relation failed: ' + relation['id'])
    return {'schema': 'furniture-construction-1', 'units': 'mm',
            'points': points, 'parts': parts, 'relations': relations,
            'point_basis': {p: {'basis': d['basis'], 'source_ids': d['source_ids']}
                            for p, d in data['points'].items()},
            'reference_inputs': list(sources.values())}

def drawing_svg(data):
    """Display INPUT coordinates, never projections of an existing model."""
    body = ['<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="650" viewBox="0 0 1500 650">',
            '<rect width="1500" height="650" fill="white"/>',
            '<text x="20" y="30" font-size="18">INPUT DRAWINGS / mm / inferred coordinates remain design assumptions</text>']
    all_values = [v for p in data['points'].values() for xy in p['views'].values() for v in xy]
    span = max(all_values) - min(all_values) or 1
    scale = min(410 / span, 0.8)
    for index, view in enumerate(AXES):
        pairs = {pid: p['views'][view] for pid, p in data['points'].items()}
        xmin = min(p[0] for p in pairs.values()); ymin = min(p[1] for p in pairs.values())
        def xy(pid):
            x, y = pairs[pid]
            return (index * 500 + 40 + (x-xmin)*scale, 550 - (y-ymin)*scale)
        body.append(f'<text x="{index*500+30}" y="70" font-size="22">{view.upper()}</text>')
        for part in data['parts']:
            if part['type'] == 'straight_rod':
                lines = [part['endpoints']]
            else:
                rows = part['rows']; lines = rows + [list(col) for col in zip(*rows)]
            for line in lines:
                text = ' '.join(f'{x:.2f},{y:.2f}' for x,y in map(xy,line))
                body.append(f'<polyline points="{text}" fill="none" stroke="#245b78" stroke-width="2"/>')
        for pid in pairs:
            x,y = xy(pid)
            body.append(f'<circle cx="{x}" cy="{y}" r="3" fill="#c35b33"/><text x="{x+4}" y="{y-4}" font-size="10">{html.escape(pid)}</text>')
    body.append('</svg>')
    return '\n'.join(body)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', required=True)
    ap.add_argument('--out-dir', required=True)
    args = ap.parse_args()
    source = Path(args.input).resolve()
    data = json.loads(source.read_text())
    compiled = compile_views(data, source.parent)
    out = Path(args.out_dir).resolve()
    out.mkdir(parents=True, exist_ok=False)
    svg = out / 'input-views.svg'; svg.write_text(drawing_svg(data))
    compiled['inputs'] = [binding(source, 'input_views'), binding(svg, 'input_drawing')] + compiled.pop('reference_inputs')
    (out / 'construction.json').write_text(json.dumps(compiled, indent=2, ensure_ascii=False))
    print(json.dumps({'status': 'COMPILED_NOT_VISUALLY_REVIEWED', 'construction': str(out/'construction.json'), 'drawing': str(svg)}))

if __name__ == '__main__':
    main()
