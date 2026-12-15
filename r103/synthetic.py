"""Run R094 and R103 on a deterministic three-layer mathematical phantom."""
import argparse
import json
from pathlib import Path

import numpy as np

from .corrector import correct
from .uniform import correct_uniform
from .view_mesh import write_view
from .views import page


def midplane(y, x):
    """The central sheet tilts progressively beyond the three fixed seed rows."""
    return 64 + np.clip((y - 50) / 20, 0., 1.) * (1.4 + .30 * np.clip(x - 64, -8., 8.))


def phantom():
    z, y, x = np.ogrid[:128, :128, :128]
    dz = z - midplane(y, x)
    signal = 17 + sum(a * np.exp(-.5 * ((dz - shift) / 1.1)**2)
                      for a, shift in [(95, -8), (194, 0), (125, 8)])
    base = np.empty((13, 9, 3), dtype="<f4")
    base[..., 0] = 64
    base[..., 1] = 46 + 2 * np.arange(13)[:, None]
    base[..., 2] = 64 + 1.5 * np.arange(-4, 5)
    return np.rint(signal).astype(np.uint8), base


def evaluate():
    ct, base = phantom()
    prior = correct_uniform(ct, base[:3], base, np.ones(base.shape[:2], dtype=bool))
    final, _, info = correct(ct, base, prior)
    grids = {"Input": base, "R094": prior, "R103": final}
    errors = {}
    for method, grid in grids.items():
        z, y, x = np.moveaxis(grid[3:].astype(float), 2, 0)
        errors[method] = float(np.mean(np.abs(z - midplane(y, x))))
    return ct, grids, {"mean_absolute_z_error_voxels": errors, "selected": info["selected"],
                       "source": "Analytic phantom", "evaluated_vertices": 90}


def figure(ct, grids, metrics, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, muted = "#123341", "#446170"
    colors = ["#667884", "#be551e", "#047765"]
    fig = plt.figure(figsize=(11.5, 4.65), facecolor="#f7f9f9")
    fig.text(.05, .90, "Following a sheet as it twists", color=ink, size=21, weight="bold")
    fig.text(.05, .827, "Synthetic demonstration    /    Three layers, one fixed starting strip, 90 evaluated vertices",
             color=muted, size=12)
    ax = fig.add_axes([.053, .16, .50, .55])
    ax.imshow(ct[53:78, 70, 55:74], extent=(-9.5, 9.5, 13.5, -11.5), cmap="gray",
              interpolation="bilinear", aspect="auto", vmin=0, vmax=255)
    for (name, grid), color, marker in zip(grids.items(), ["#91c3dc","#ff985c","#00efd0"], "osD"):
        ax.plot(grid[-1, :, 2]-64, grid[-1, :, 0]-64, lw=2, marker=marker, ms=4, color=color, label=name)
    ax.set(xticks=[], yticks=[])
    ax.set_title("Last row across the strip", loc="left", fontsize=12, weight="bold", color=ink, pad=9)
    ax.legend(loc="lower center", ncol=3, frameon=False, labelcolor="white", fontsize=10)
    ax.set_xlabel("Bright middle band  ·  true target layer", color=muted, labelpad=10)
    for edge in ax.spines.values():
        edge.set_visible(False)
    right = fig.add_axes([.615, .16, .34, .55])
    right.set_title("Mean absolute z error", loc="left", fontsize=12, weight="bold", color=ink, pad=9)
    right.set(xlim=(0, 1), ylim=(-.35, 2.61))
    for k, ((name, value), color) in enumerate(zip(metrics["mean_absolute_z_error_voxels"].items(), colors)):
        y = 2 - k
        right.barh(y, 1, height=.15, color="#e2e8eb")
        right.barh(y, value, height=.15, color=color)
        right.text(0, y + .20, name, size=12, color=ink, weight="bold")
        right.text(1, y + .20, f"{value:.3f}", size=12, color=color, weight="bold", ha="right")
    right.axis("off")
    fig.text(.785, .102, "Voxels  ·  lower is better", color=muted, size=10, ha="center")
    fig.savefig(out, dpi=160)
    plt.close(fig)


def run(out, draw=False):
    out.mkdir(parents=True, exist_ok=False)
    ct, grids, metrics = evaluate()
    before, after = grids["Input"], grids["R103"]
    label = "Synthetic phantom · analytic surfaces · no scan data"
    write_view(out / "MESH_3D.html", before, after, before[1, 4], label, synthetic=True)
    values = " · ".join(f"{key} {err:.3f}" for key, err in metrics["mean_absolute_z_error_voxels"].items())
    page(ct, before, after, out / "VIEW.html", "Three Gaussian layers bend beyond the fixed seed. "
         "Mean absolute z error in voxels over the 90 new vertices: " + values + ".",
         measurements='<p><a href="MESH_3D.html">Rotate the two meshes in 3D</a></p>',
         label=label, synthetic=True)
    if draw:
        figure(ct, grids, metrics, out / "synthetic.png")
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(".local/demo"), help="New output directory")
    parser.add_argument("--figure", action="store_true", help="Also generate the chart with matplotlib")
    args = parser.parse_args()
    print(json.dumps(run(args.out, args.figure), indent=2))
    print(args.out / "VIEW.html")
