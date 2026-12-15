"""Rebuild two registered surface cross-sections from local NRRDs and r103.panel outputs."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from r103.formats import image8
from r103.image import png, points
from r103.panel import read_cube
from r103.sampling import sample_ct
from r103.scoring import classify, masks, score

CHECKS = {
    "01744_02512_04048_seed_0": {
        "renders": {
            "VC3D": "e8586d3d39a72ff9807f2502630fb1a209ae195c449c161c75aaaec293836afc",
            "R103": "656c490b85e811769913a5ac3f259e813a70c48f126ae48a834527f679223726"
        },
        "track": "aa68629969871a1e5d77e88b904d2163592e0dc5b71ba97f4920cfe4bc86b30c"
    },
    "10192_04048_03280_seed_1": {
        "renders": {
            "VC3D": "156ba8bb117592f3c4bbdb1142e57df4bc8e5c53b6771eb7c3f78da1f8638496",
            "R103": "4327bf4e25c55082ad84780a23a7b472ab1f65b11820c443012330b937d17206"
        },
        "track": "a5b295196dc016f194f524e1caf21af567d998ccd73c4c02fedfee50476a38b3"
    }
}
CLASS = ('Unmarked', 'Target only', 'Other only', 'Both')
PALETTE = {1: [67, 204, 204], 2: [249, 118, 163], 3: [225, 187, 64]}


def records():
    panel = json.loads((Path(__file__).parent / "results/starts.json").read_text())
    for key, checks in CHECKS.items():
        region, seed = key.rsplit("_seed_", 1)
        entry = panel[region]
        yield dict(id=key, volume_sha256=entry["volume_sha256"], mask_sha256=entry["mask_sha256"],
                   render_hash=checks["renders"], track=checks["track"], **entry["starts"][seed])


def digest(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def norm(a):
    n = np.linalg.norm(a)
    if n < 1e-8:
        raise ValueError('Degenerate mesh direction')
    return a / n


def clean_sample(ct, xyz):
    bounds = np.array(ct.shape) - 1
    valid = ((xyz >= 0) & (xyz <= bounds)).all(axis=-1)
    return np.where(valid, sample_ct(ct, np.clip(xyz, 0, bounds)), 0)


def arrays(record, panel_dir):
    with np.load(panel_dir / (record["id"] + ".npz"), allow_pickle=False) as meshes:
        grids = {key: meshes[key] for key in ('VC3D', 'R103')}
    for key, grid in grids.items():
        if digest(grid.astype('<f4')) != record['mesh_sha256'][key]:
            raise ValueError('Registered geometry changed: ' + key)
    return grids


def surface(ct, mesh):
    rows = np.linspace(2, len(mesh) - 1, 5 * (len(mesh) - 3) + 1)[None, :]
    columns = np.linspace(0, 8, 49)[:, None]
    return np.rint(clean_sample(ct, points(mesh, rows, columns))).astype('u1')


def nominated_features(gray):
    # Sample along a regular half-row lattice. Compare the centre against both
    # flanks ten render pixels away. Extend only uninterrupted runs of one sign.
    scales = np.linspace(0, gray.shape[1] - 1, 61)
    values = np.array([np.interp(scales, np.arange(gray.shape[1]), line) for line in gray]).T
    winner = None
    for polarity in (1, -1):
        center = values[:, 10:-10]
        contrast = np.minimum(polarity * (center - values[:, :-20]), polarity * (center - values[:, 20:]))
        history = []
        best = (0, 0.)
        end = None
        previous = {}
        for row, sample in enumerate(contrast):
            current = {}
            for c in np.flatnonzero(sample >= 10):
                options = [(n + 1, strength + float(sample[c]) - .75 * abs(c - last), last)
                           for last, (n, strength, _) in previous.items() if abs(c - last) <= 2]
                current[c] = max(options) if options else (1, float(sample[c]), None)
                if current[c][:2] > best:
                    best, end = current[c][:2], (row, c)
            history.append(current)
            previous = current
        if end is None:
            continue
        row, c = end
        chain = []
        while c is not None:
            chain.append((2 + row * .5, (c + 10) / 6, float(contrast[row, c])))
            c = history[row][c][2]
            row -= 1
        chain.reverse()
        rank = (len(chain), sum(v[2] for v in chain))
        if winner is None or rank > winner[0]:
            winner = (rank, polarity, chain)
    return winner


def slice_images(ct, grid, rows, cols, index, annotation):
    # Flat plane through the marked position, normal to the local trajectory
    # of the texture trace. All basis vectors and samples are in native voxels.
    xyz = points(grid, rows, cols)
    p = xyz[index]
    along = norm(xyz[min(index + 1, len(xyz)-1)] - xyz[max(0, index-1)])
    width = points(np.gradient(grid.astype(float), axis=1), rows[index], cols[index])
    width = norm(width - along * np.dot(along, width))
    up = norm(np.cross(along, width))
    g = np.linspace(-10, 10, 101)
    coordinates = p + g[None, :, None] * width - g[:, None, None] * up
    raw = clean_sample(ct, coordinates)
    plain = png(raw)
    layer = np.repeat(raw[:, :, None], 3, axis=2)
    if annotation is not None:
        zone = classify(coordinates, *annotation).reshape(raw.shape)
        for key, color in PALETTE.items():
            inside = zone == key
            border = np.zeros_like(inside)
            border[1:] |= inside[1:] != inside[:-1]
            border[:, 1:] |= inside[:, 1:] != inside[:, :-1]
            border[:-1] |= inside[:-1] != inside[1:]
            border[:, :-1] |= inside[:, :-1] != inside[:, 1:]
            layer[inside & border] = color
    return {'raw': plain, 'overlay': png(layer), 'point_zyx': p.tolist()}


def one_case(record, ct, labels, panel_dir):
    if digest(ct) != record['crop_sha256']:
        raise ValueError('CT crop differs from the registered input')
    grids = arrays(record, panel_dir)
    rendered = {k: surface(ct, v) for k, v in grids.items()}
    for k, gray in rendered.items():
        if digest(gray) != record['render_hash'][k]:
            raise ValueError('Surface pixels differ from archived CT for ' + k)
    mark = nominated_features(rendered['R103'])
    if mark is None:
        raise ValueError('Archived feature is missing')
    _, polarity, track = mark
    rows, cols, _ = np.asarray(track).T
    if digest(np.stack([rows, cols]).astype("<f8").round(8)) != record["track"]:
        raise ValueError('Recomputed track differs from the registered image selection')
    annotation = None
    if labels is not None:
        if int(labels[64,64,64]) != record['target_instance']:
            raise ValueError('Registered target instance differs')
        annotation = masks(labels)
    areas = []
    for mesh in grids.values():
        values = score(mesh, mesh[:3], *annotation)
        areas.append([values["goal"], values["other"]])
    grid = grids['R103']
    xyz = points(grid, rows, cols)
    n = len(track)
    indices = (0, (n-1)//2, n-1)
    classes = classify(xyz, *annotation) if annotation is not None else None
    return dict(id=record['id'], length=float(np.linalg.norm(np.diff(xyz, axis=0), axis=1).sum()),
                polarity=polarity, n=n, table=areas, target=record['target_instance'],
                texture={k: png(gray) for k,gray in rendered.items()},
                xy=[[float((r-2)/30), float(c/8)] for r,c in zip(rows,cols)],
                indices=indices, classes=None if classes is None else classes.tolist(),
                cuts=[slice_images(ct, grid, rows, cols, j, annotation) for j in indices])


CSS = '''*{box-sizing:border-box}body{margin:0;background:#f7f5ee;color:#192e33;font:17px/1.5 system-ui,sans-serif}main{max-width:970px;margin:auto;padding:32px 26px 64px}h1,h2{font-family:Georgia,serif;line-height:1.1}h1{font-size:clamp(32px,5vw,54px)}h2{font-size:28px}h3{margin:14px 0 5px;font-size:17px}p{max-width:77ch}section{border-top:1px solid #b5c0bd;margin:28px 0;padding:12px 0}.sheets,.cuts{display:grid;gap:12px}.sheets{grid-template-columns:1fr 1fr}.cuts{grid-template-columns:repeat(3,1fr);max-width:774px}figure{margin:0}figcaption{font-weight:600}img{display:block;width:100%}.map,.cut{position:relative}.map svg,.cut svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}.cut .marked{display:none}label{display:inline-block;margin:8px 0}input{accent-color:#126263}.overlay:checked~.cuts .plain{display:none}.overlay:checked~.cuts .marked{display:block}.note{color:#4b6264}a{color:#006969}code{overflow-wrap:anywhere}@media(max-width:620px){.sheets{grid-template-columns:1fr}.cuts{gap:5px}main{padding:12px}.cuts figcaption{font-size:14px}}'''


def card(case):
    pts = case['xy']
    inds = case['indices']
    marks = ''.join(f'<circle cx="{pts[j][0]*300:.2f}" cy="{pts[j][1]*96:.2f}" r="2.4" fill="#ffb849"/><text x="{pts[j][0]*300 + (3 if pts[j][0]<.93 else -11):.2f}" y="{max(12,pts[j][1]*96-4):.2f}" fill="white" stroke="#142327" stroke-width="2" paint-order="stroke" font-size="10">{letter}</text>' for j,letter in zip(inds,'ABC'))
    path = ' '.join(f'{x*300:.2f},{y*96:.2f}' for x,y in pts)
    drawing = f'<svg viewBox="0 0 300 96" preserveAspectRatio="none"><polyline points="{path}" fill="none" stroke="#ffb849" stroke-width="1" stroke-dasharray="1 3"/>{marks}</svg>'
    overlay_available = case['classes'] is not None
    blocks=[]
    for j,c in enumerate(case['cuts']):
        # Four small tick marks frame the point, leaving its intensity visible.
        ring='<svg viewBox="0 0 100 100"><path d="M50 42v4 M50 54v4 M42 50h4 M54 50h4" stroke="#ffbc4b" stroke-width="1.0"/></svg>'
        label = ' · ' + CLASS[case['classes'][inds[j]]] if overlay_available else ''
        blocks.append(f'<figure><figcaption>{"ABC"[j]}{label}</figcaption><div class="cut"><img class="plain" alt="CT cross-section, indicated point at centre" src="{c["raw"]}"><img class="marked" alt="Same CT with annotation bounds" src="{c["overlay"]}">{ring}</div></figure>')
    case_id=case['id']; field=case['table']; typ='dark' if case['polarity']==-1 else 'bright'
    result=f'<p>In the full strip, target area changed from {field[0][0]:.1f} to {field[1][0]:.1f} voxel². Other-sheet area changed from {field[0][1]:.1f} to {field[1][1]:.1f} voxel².</p>'
    controls=''; identity=''
    if overlay_available:
        counts=np.bincount(case['classes'], minlength=4)
        identity=f'<p>Of {case["n"]} sampled positions on the R103 trace, {counts[1]} fall near the target alone, {counts[2]} near another sheet alone, {counts[3]} near both and {counts[0]} near neither. Target instance {case["target"]}. The test uses the registered two-voxel annotation tolerance.</p>'
        controls=f'<input class="overlay" id="k{case_id}" type="checkbox"> <label for="k{case_id}">Show annotation boundaries · cyan target, pink other, gold overlap</label>'
    else:
        identity='<p class="note">The archive preview uses CT alone at these marked points. The whole-strip areas below come from the original sheet annotations.</p>'
    textures=case['texture']
    return f'''<section><h2>{case['length']:.1f} voxels along a {typ} trace</h2><p><code>{case_id}</code></p><div class="sheets"><figure><figcaption>VC3D surface</figcaption><img alt="Unmarked grayscale surface before correction" src="{textures['VC3D']}"></figure><figure><figcaption>R103 surface</figcaption><img alt="Unmarked grayscale surface after correction" src="{textures['R103']}"></figure></div><h3>A–C on the same R103 image</h3><div class="map" style="max-width:650px"><img alt="Position of the candidate texture line" src="{textures['R103']}">{drawing}</div><h3>Flat CT sections through the marked points</h3><p>Each panel is 20 × 20 voxels. The small crosshair surrounds the point on the mesh. The section is perpendicular to the local direction of the trace.</p>{controls}<div class="cuts">{''.join(blocks)}</div>{identity}{result}</section>'''


def document(cases, preview=False):
    intro=('One previously published example with its archived CT. The two longest candidates appear on the separate comparison figure.' if preview else 'These two traces ranked first by uninterrupted image contrast across 28 archived R103 surface renders. Selection preceded comparison of the sheet scores. Each surface is shown without annotations before the marked duplicate.')
    return '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>R103 · checking a texture trace</title><style>'+CSS+'</style><main><p>PHerc. Paris. 4 &nbsp; / &nbsp; R103 surface correction</p><h1>Follow the trace into the CT</h1><p>'+intro+' A bright or dark line is a candidate papyrus fiber. The reference marks individual sheets. Anatomical identification of a fiber requires independent tracing.</p>'+''.join(card(c) for c in cases)+'<p class="note">CT from EduceLab-Scrolls, EduceLab / University of Kentucky. Sheet-instance annotations and VC3D from the Vesuvius Challenge. Areas refer to the entire strip. Trace length is the 3D arc length in native voxels.</p></main></html>'


def reconstruct(data_dir, panel_dir):
    cases=[]
    for rec in records():
        region = rec['id'].split('_seed_')[0]
        crop = tuple(slice(v,v+128) for v in rec['origin_zyx'])
        raw = read_cube(data_dir, region, 'volume', rec['volume_sha256'])
        labels = read_cube(data_dir, region, 'mask', rec['mask_sha256'])
        cases.append(one_case(rec, image8(raw[crop]), labels[crop], panel_dir))
    return cases


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data-dir', type=Path, required=True)
    ap.add_argument("--panel-dir", type=Path, default=Path(".local/all_starts"))
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    payload = document(reconstruct(args.data_dir, args.panel_dir))
    with args.out.open('x', encoding='utf-8') as f:
        f.write(payload)
