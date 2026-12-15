"""Verify the registered panel or summarize a locally reproduced score table."""
import hashlib
import json
import re
import argparse
import csv
from collections import defaultdict
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parent
METHODS = ("VC3D", "R094", "R103")


def score_digest(row, fields):
    # Compare canonical scores at six decimals without distributing the measurements.
    text = ",".join(f"{float(row[key]):.6f}" for key in fields[2:])
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def manifest():
    data = json.loads((ROOT / "score-digests.json").read_text())
    panel = json.loads((ROOT / "starts.json").read_text())
    ids = {f"{region}_seed_{seed}" for region, entry in panel.items() for seed in entry["starts"]}
    if len(ids) != 28 or set(data["starts"]) != ids:
        raise ValueError("Incomplete panel")
    for key, rows in data["starts"].items():
        if set(rows) != set(METHODS) or any(not re.fullmatch("[a-f0-9]{64}", v) for v in rows.values()):
            raise ValueError(f"Invalid digest set for {key}")
    return data


def read_results(path):
    data = manifest()
    starts = defaultdict(dict)
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            key, method = row["fixed_start"], row["method"]
            if score_digest(row, data["fields"]) != data["starts"].get(key, {}).get(method):
                raise ValueError(f"Unregistered result for {key} {method}")
            if method in starts[key]:
                raise ValueError(f"Duplicate result for {key} and {method}")
            starts[key][method] = row
    if not starts:
        raise ValueError("No results")
    for key, rows in starts.items():
        if set(rows) != set(METHODS):
            raise ValueError(f"Incomplete scores for {key}")
    return starts


def make_figure(regions, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    green, rust, slate = "#197868", "#aa4a23", "#626e74"
    fig, ax = plt.subplots(figsize=(9.2, 5.6))
    fig.subplots_adjust(left=.24, right=.97, bottom=.20, top=.82)
    fig.text(.055, .947, "Change in target-sheet area", weight="bold", fontsize=19, color="#16313a")
    fig.text(.055, .893, "R103 compared with VC3D on 28 starts in seven regions of PHerc. Paris. 4",
             fontsize=10.5, color="#465761")
    ax.axvline(0, color="#4e626a", linewidth=1.2, zorder=2)
    for index, deltas in enumerate(regions.values()):
        if index % 2 == 0:
            ax.axhspan(index - .5, index + .5, color="#f2f5f5", zorder=0)
        for delta, displacement in zip(deltas, (-.27, -.09, .09, .27)):
            color = green if delta > 1e-6 else rust if delta < -1e-6 else slate
            ax.plot(delta, index + displacement, "o", color=color, markersize=6, zorder=3)
    ax.set_yticks(range(len(regions)), list(regions), fontfamily="monospace", fontsize=9.5)
    ax.set_ylim(len(regions) - .5, -.5)
    ax.set_xlim(-68, 337)
    ax.set_xticks([-50, 0, 50, 100, 150, 200, 250, 300])
    ax.set_xlabel("Paired difference in reference area (voxel²)", labelpad=9)
    ax.grid(axis="x", color="#d9e0e0", linewidth=.65)
    for edge in ax.spines.values():
        edge.set_visible(False)
    ax.tick_params(length=0, pad=6)
    keys = [Line2D([], [], linestyle="none", marker="o", markersize=6, color=c, label=s)
            for c, s in [(green, "R103 higher"), (rust, "VC3D higher"), (slate, "Tie")]]
    fig.legend(handles=keys, loc="lower center", bbox_to_anchor=(.53, .012),
               ncol=3, frameon=False, fontsize=9)
    fig.savefig(path, dpi=155, facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figure", action="store_true", help="Regenerate paired_changes.png using matplotlib")
    parser.add_argument("--scores", type=Path, help="Local verified_scores.csv from r103.panel")
    args = parser.parse_args()
    if args.scores is None:
        if args.figure:
            parser.error("--figure requires --scores")
        print(f'{len(manifest()["starts"])} registered starts with three score digests each.')
        with (ROOT.parent / "r094" / "paired-scores.csv").open(newline="") as src:
            rows = list(csv.DictReader(src))
        for method in METHODS:
            print(f"{method:5}  mean longest run on {len(rows)} fibre starts: "
                  f"{fmean(int(row[method]) for row in rows):.4f}")
        return
    starts = read_results(args.scores)
    if args.figure and len(starts) != 28:
        parser.error("The full 28-start panel is required for --figure.")
    print(f"{len(starts)} matched starts")
    for method in METHODS:
        rows = [arms[method] for arms in starts.values()]
        target = fmean(float(r["target_area_vox2"]) for r in rows)
        other = fmean(float(r["other_sheet_area_vox2"]) for r in rows)
        print(f"{method:5}  target {target:.4f}  other {other:.4f}")
    regions = defaultdict(list)
    for case, methods in sorted(starts.items()):
        delta = float(methods["R103"]["target_area_vox2"]) - float(methods["VC3D"]["target_area_vox2"])
        regions[case.rsplit("_seed_", 1)[0]].append(delta)
    deltas = [v for values in regions.values() for v in values]
    gains = sum(v > 1e-6 for v in deltas)
    losses = sum(v < -1e-6 for v in deltas)
    baseline = fmean(float(s["VC3D"]["target_area_vox2"]) for s in starts.values())
    print(f"Mean paired change: {fmean(deltas):+.4f} voxel² ({100 * fmean(deltas) / baseline:+.2f}%)")
    print(f"Higher: {gains}. Lower: {losses}. Tied: {len(deltas) - gains - losses}.")
    print("Mean paired change by region (voxel²)")
    for region, values in regions.items():
        print(f"  {region}  {fmean(values):+.4f}")
    if args.figure:
        make_figure(regions, args.scores.parent / "paired_changes.png")


if __name__ == "__main__":
    main()
