"""Generate a self-contained surface viewer from a verified local mesh archive."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def xyz(grid):
    return {k: grid[..., i].tolist() for i, k in enumerate("zyx")}


def traces(bundle, entry):
    faces = []
    for row in range(30):
        for col in range(8):
            a = 9*row + col
            faces.extend([(a, a+9, a+1), (a+1, a+9, a+10)])
    topology = dict(zip("ijk", zip(*faces)))
    records, start = [], None
    for name, color in zip(("VC3D", "R094", "R103"), ("#8ea6ba", "#37b28a", "#f0ac51")):
        key = entry["mesh_sha256"][name]
        grid = bundle[key]
        if (grid.shape != (33, 9, 3) or grid.dtype != np.dtype("<f4")
                or not np.isfinite(grid).all() or sha256(grid.tobytes()).hexdigest() != key):
            raise ValueError(f"Geometry mismatch for {entry['case']} {name}")
        if start is None:
            start = grid[:3]
        elif not np.array_equal(start, grid[:3]):
            raise ValueError("Inconsistent starting strip")
        records.append(dict(name=name, color=color, **xyz(grid[2:].reshape(-1, 3)), **topology))
    return dict(traces=[*records, xyz(start)])


def build(mesh_path, dest):
    entries = json.loads((HERE / "examples.json").read_text())["cases"]
    with np.load(mesh_path, allow_pickle=False) as bundle:
        data = [traces(bundle, e) for e in entries]
    template = (HERE / "viewer.html.in").read_text(encoding="utf-8")
    page = template.replace("R094_LOCAL_GEOMETRY", json.dumps(data, allow_nan=False, separators=(",", ":")))
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("x", encoding="utf-8") as stream:
        stream.write(page)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--meshes", type=Path, default=HERE.parent / ".local/meshes.npz")
    parser.add_argument("--out", type=Path, default=HERE.parent / ".local/viewer.html")
    args = parser.parse_args()
    build(args.meshes, args.out)
    print(args.out)
