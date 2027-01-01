"""Each floor's nav volumes, for data/game/nav_bands.tsv (map, level, area, x/y/z min and max).

The game tells stacked floors apart by CPP_Map_NavMeshBoundsVolume actors in the levels' NAV
sublevels (a few sit in _PL levels): each has an m_AreaId (left out of the dump when 0) and a box
brush. The tracker picks a map's area by the volume that holds the point (2027-01-01).

The box: the brush Model's 8 Points, scaled by the BrushComponent's RelativeScale3D, turned by its
RelativeRotation, moved to its RelativeLocation, then the min and max of the corners. Six volumes
are turned 45 degrees; for them the row is the axis-aligned box round the turned one. A level's
map comes from maps.tsv's key, matched to the level's folder without case (Gogmagog's is 06ZoL_49).

The `maps` dump keeps only the actor, not its box, so dump the levels in full. Find them with
`maps --classes NavMeshBoundsVolume` (158 levels; the world map's have only the engine's plain
volumes, with no area), then dump each one into its own folder, so this walk reads nothing else:

    dotnet run --project tools/dump_game -- --out dump_nav maps --classes NavMeshBoundsVolume
    (for each path in dump_nav/maps/index.json, with .json made .umap:)
    dotnet run --project tools/dump_game -- --out dump_nav assets <path>
    python tools/nav_bands.py dump_nav/assets data/game/maps.tsv data/game/nav_bands.tsv

It prints the row count and notes (turned volumes, a volume with no brush model).
"""
import csv, json, math, os, sys

root, maps_tsv, out = sys.argv[1:4]
key_to_map = {}
for r in csv.DictReader(open(maps_tsv, encoding='utf-8'), delimiter='\t'):
    key_to_map.setdefault(r['key'].lower(), []).append(r['id'])

def rot(p, r):
    # UE FRotator to matrix (same as FRotationMatrix): yaw about Z, pitch about Y, roll about X
    P, Y, R = (math.radians(r.get(k, 0.0)) for k in ('Pitch', 'Yaw', 'Roll'))
    sp, cp, sy, cy, sr, cr = math.sin(P), math.cos(P), math.sin(Y), math.cos(Y), math.sin(R), math.cos(R)
    x, y, z = p
    ax = (cp * cy, cp * sy, sp)
    ay = (sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp)
    az = (-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp)
    return tuple(x * ax[i] + y * ay[i] + z * az[i] for i in range(3))

rows, notes = [], []
for dp, _, fs in os.walk(root):
    for f in fs:
        if not f.endswith('.json'):
            continue
        path = os.path.join(dp, f)
        rel = os.path.relpath(path, root).replace('\\', '/')
        ex = json.load(open(path, encoding='utf-8'))
        by_outer = {}
        for e in ex:
            o = e.get('Outer')
            on = o.get('ObjectName', '').rstrip("'") if isinstance(o, dict) else ''
            by_outer.setdefault(on.split('.')[-1] if '.' in on else on, []).append(e)
        parts = rel.split('/')
        mids = next((key_to_map[k] for k in [p.lower() for p in parts[3:6]] if k in key_to_map), ['?'])
        level = os.path.splitext(f)[0]
        for e in ex:
            if e.get('Type') != 'CPP_Map_NavMeshBoundsVolume':
                continue
            own = by_outer.get(e['Name'], [])
            brush = next((c for c in own if c.get('Type') == 'BrushComponent'), None)
            model = next((c for c in own if c.get('Type') == 'Model' and c.get('Points')), None)
            box = next((c for c in own if c.get('Type') == 'BoxComponent'), None)
            bp = (brush or {}).get('Properties', {})
            loc = bp.get('RelativeLocation', {})
            sc = bp.get('RelativeScale3D', {'X': 1, 'Y': 1, 'Z': 1})
            rr = bp.get('RelativeRotation', {})
            if bp.get('AttachParent'):
                notes.append(f'{rel} {e["Name"]}: brush attached to {bp["AttachParent"]}')
            if model:
                pts = [(p['X'], p['Y'], p['Z']) for p in model['Points']]
            else:
                bx = (box or {}).get('Properties', {}).get('BoxExtent', {'X': 0, 'Y': 0, 'Z': 0})
                pts = [(sx * bx['X'], sy * bx['Y'], sz * bx['Z']) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
                notes.append(f'{rel} {e["Name"]}: no brush model, used BoxExtent')
            w = []
            for p in pts:
                q = (p[0] * sc.get('X', 1), p[1] * sc.get('Y', 1), p[2] * sc.get('Z', 1))
                q = rot(q, rr)
                w.append((q[0] + loc.get('X', 0), q[1] + loc.get('Y', 0), q[2] + loc.get('Z', 0)))
            lo = [min(c[i] for c in w) for i in range(3)]
            hi = [max(c[i] for c in w) for i in range(3)]
            if rr and any(abs(rr.get(k, 0)) > 0.01 for k in ('Pitch', 'Yaw', 'Roll')):
                notes.append(f'{rel} {e["Name"]}: rotated {rr}')
            if box:
                bx = box.get('Properties', {}).get('BoxExtent')
                if bx and model and abs(bx['Z'] * sc.get('Z', 1) - (hi[2] - lo[2]) / 2) > 1 and not rr:
                    notes.append(f'{rel} {e["Name"]}: BoxExtent {bx} differs from brush')
            for mid in mids:
                rows.append([mid, level, e.get('Properties', {}).get('m_AreaId', 0),
                             *(round(v, 1) for v in (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])), e['Name']])
rows.sort(key=lambda r: (str(r[0]), r[1], r[8]))
with open(out, 'w', encoding='utf-8', newline='') as fo:
    wr = csv.writer(fo, delimiter='\t', lineterminator='\n')
    wr.writerow(['map', 'level', 'area', 'x_min', 'x_max', 'y_min', 'y_max', 'z_min', 'z_max'])
    for r in rows:
        wr.writerow([('' if v is None else (int(v) if isinstance(v, float) and v == int(v) else v)) for v in r[:9]])
print('rows', len(rows), 'maps', len({r[0] for r in rows}), 'levels', len({r[1] for r in rows}))
for n in notes[:40]:
    print('note:', n)
print('notes', len(notes))

