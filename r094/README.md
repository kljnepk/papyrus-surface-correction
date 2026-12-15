# R094 · row-uniform CT-guided correction

R094 is the row-uniform candidate in the R103 entry submitted on 21 November 2026. This 26 November supplement documents the original projection-mode comparison, five rotatable examples and the first native replay. The 28 November update extends the same 48 starts to three more VC3D settings, with a separate replay of the final R103 correction. [Four-setting comparison](../native-comparison/README.md)

## Results

| Scroll | Starts / regions | VC3D | R094 | R103 | R094 vs VC3D |
|---|---:|---:|---:|---:|---:|
| PHerc. 172 | 24 / 8 | 14.42 | 20.25 | 20.67 | +40.5% |
| PHerc. 332 | 24 / 8 | 14.54 | 21.04 | 19.92 | +44.7% |
| Both panels (equal weights) | 48 / 16 | 14.48 | 20.65 | 20.29 | +42.6% |

The score is the longest uninterrupted run among 41 reference stations (+10 through +50 voxels along the held-back manual continuation) at Euclidean distance ≤2 voxels from a triangle of the extended strip. A station outside the crop breaks the sequence for all methods. Means give each region equal weight. Each region has three starts. The first eight voxels of manual trace supplied the direction of the common initial strip. No continuation or reference label is supplied to the correction at inference.

![Mean results and regional changes](r094-benchmark.png)

The R094 mean improves in 6/8 regions on PHerc. 172 and 8/8 on PHerc. 332. Across both panels R094 exceeds R103 at 19 starts, ties at 16 and loses at 13; the combined mean advantage is small (0.354 points, +1.7%). These paired comparisons do not establish statistically significant superiority.

[Original published fibre benchmark](../r103-external-fibres.md) · [All 48 paired scores](paired-scores.csv) · [Verification record](verification.json)

## Inspect the recreated outputs

First [regenerate the full local mesh archive](../native-comparison/README.md#reconstruct-and-verify-geometry). Run `python3 r094/viewer.py` from the repository root. Open `.local/viewer.html` locally. The self-contained page shows the original five projection cases after checking mesh digests.

| Case | Scroll | VC3D | R094 | R103 | Purpose |
|---|---|---:|---:|---:|---|
| 01 | 172 | 4 | 29 | 17 | R094 gain over both methods |
| 02 | 172 | 7 | 1 | 26 | R094 loss, R103 gain |
| 03 | 332 | 6 | 41 | 41 | large gain shared by R094 and R103 |
| 04 | 332 | 28 | 41 | 23 | R094 gain over both methods |
| 05 | 332 | 41 | 27 | 15 | both corrections lose to VC3D |

The five examples were selected after scoring to illustrate gains, losses and equal outputs. In Case 03 R094 and R103 have identical coordinates. In Case 05 the baseline is better than both corrections. The geometry viewer alone cannot establish fibre visibility, absence of sheet switches, or ink legibility.

## Method and independent use

The existing [uniform correction](../r103/uniform.py) estimates a scalar displacement per longitudinal row, shared across its width but applied along each vertex's local normal. CT profiles are sampled and normalized. The [dynamic programming](../r103/profile_path.py) proposes paths over discrete normal offsets (−3 to +3 voxels, step 0.5). The forward search uses the anchor profile, displacement and transition regularization. The reverse path proposes another candidate. Candidate evaluation also considers the unchanged strip and the earlier round-trip-checked profile path. The final candidate is chosen using CT-profile fit and displacement/regularity costs. Incomplete or unsuitable geometry is handled by the original code. Not every selected candidate is guaranteed to pass a round-trip check. No learned model is required.

The existing [parent-ribbon builder](../r103/parents.py) generates baseline and uniform-corrected branches. It runs at most three ten-row extensions with VC3D, preserving the last three rows as the next anchor. R094 does not need R103, but **still needs the VC3D extender**. Its output is standard `tifxyz`.

From the repository root, with an existing normalized 128³ uint8 Zarr crop in Z,Y,X order, a complete 3×9 `tifxyz` seed in the same coordinate frame, and the pinned VC3D binary:

```sh
python3 -m r103.parents --ct crop.zarr --seed seed.tifxyz \
  --out parents --extender /absolute/path/to/vc_extend_edge
```

Open `parents/R094.tifxyz` with the associated crop in VC3D, or use it in another compatible pipeline. This produces both VC3D and R094, without running `r103.correct`. See the original [reproduction instructions](../docs/REPRODUCE.md) for dependencies and binary SHA-256.

## Reproduce the 48 paired fibre scores

From the repository root, use Python 3.10, NumPy 1.26.4, Pillow for the source TIFFs, and the [benchmark VC3D executable or wrapper](../docs/REPRODUCE.md). To add the TIFF reader to the benchmark environment, run `python3 -m pip install Pillow==10.4.0`. Review the [data conditions](../DATA_LICENSES.md) first. Use locally obtained files by default.

```sh
python3 r094/replay-panel.py --data-dir fibre-data \
  --extender /absolute/path/to/vc_extend_edge --out .local/fibre-replay
```

Place the 16 TIFF volumes and 16 fibre annotations in `fibre-data/imagesTr/` and `fibre-data/nml/` (about 1.21 GiB in total). If permitted, add `--download` to fetch missing sources from the provider. The [input register](fibre-panel.json) lists URLs, SHA-256 digests, crop locations and seed hashes. The local reconstruction uses the last eight voxels of the prefix for direction and the local CT gradient for orientation. The three rows of nine starting vertices are checked against the original digest.

For each start, the script crops the CT, regenerates VC3D, R094 and R103, and checks their coordinates against the original digests. Once all 144 meshes pass, it reads the withheld continuation from the official fibre annotation and calculates the longest supported run. On success, the new output directory contains the 48 sets of regenerated meshes and `paired-scores.csv`. The script checks all 144 scores against the published table.

**Verification on 26 November.** We reran scoring for all 48 starts using the two original result archives. The resulting CSV matched the published table byte for byte across all 144 scores. The documented fresh native run from CT covers the five examples below. Researchers who already hold the original archives can repeat the scoring check without VC3D or downloads.

```sh
python3 r094/replay-panel.py --archives /path/to/R115-result.zip /path/to/R116-result.zip \
  --out .local/fibre-rescore
```

## Replay a real example locally

[examples.json](examples.json) records case IDs, official source URLs, size and digest information, crop origins, scores and mesh hashes. The first command requires the full local `.local/meshes.npz` described above. Supply the official source TIFF for case 04.

```sh
python3 r094/prepare-example.py --case 04 --volume /path/to/source.tif --out .local/example04
python3 -m r103.parents --ct .local/example04/ct.zarr --seed .local/example04/seed.tifxyz \
  --out .local/replay04 --extender /absolute/path/to/vc_extend_edge
python3 r094/prepare-example.py --case 04 --check-parents .local/replay04
```

The preparation script checks the source TIFF hash and normalized crop hash before writing the crop, shared seed and frozen outputs. The last command checks the generated baseline and R094 coordinate digests against the frozen meshes. An exact match depends on the original extender, platform and numerical environment. On 26 November 2026 the original preparation and parent-builder commands were rerun for all five cases from verified source TIFFs (four distinct files), with Python 3.10.11, NumPy 1.26.4 and the original Linux x86-64 VC3D executable in an offline local Docker environment. All ten newly generated VC3D and R094 meshes matched the archived coordinates byte for byte (25 native calls; no reuse of saved extensions between replays). R103 was not rerun. See [the replay record](replay-verification.json) for exact coordinate hashes and scope. For the separate scoring check covering all 48 starts, see the instructions above.

For local diagnostic images, install SciPy and Matplotlib in your own environment if needed, then run:

```sh
python3 r094/inspect-example.py --prepared .local/example04 --out .local/example04-ct.png
```

This produces three surface intensity maps and three shared CT sections at R094 rows 10, 20 and 30. Planes are defined by R094 geometry, not by the held-back fibre. Intersections use the frozen mesh triangles. Inspect the original data yourself. a diagnostic view is not a proof of complete sheet identity. The full scan and annotation data are not included. Do not redistribute locally generated CT images without checking the applicable terms.

## Data provenance and verification

- Inputs: Vesuvius Challenge, [fiber-skeletons (2025-07)](https://scrollprize.org/data_datasets#fiber-skeletons-2025-07), `Dataset004_sk-fibers-binary-20250728` (CT and WEBKNOSSOS fibre annotations); [dataset README](https://dl.ash2txt.org/datasets/fiber-skeletons/README.txt). For scan attribution see the Vesuvius Challenge CT Scans of Herculaneum Papyri citation guidance; exact acquisition versions of the fibre TIFFs are not specified in the saved input metadata. The original PHerc. Paris. 4 panel uses legacy EduceLab-Scrolls / EduceLab, University of Kentucky, [Parsons et al. (2023)](https://doi.org/10.48550/arXiv.2304.02084). Consult [official citation guidance](https://scrollprize.org/data) and the [source-server terms](https://dl.ash2txt.org/LICENSE.txt) before acquiring or redistributing data. This supplement contains generated mesh outputs (including the common starting strip) and aggregate/paired results, not source TIFFs, CT crops or original annotation traces. The data terms are separate from any software license.
- Exact source hashes and crop locations are in `examples.json`. The two original result archives have SHA-256 `4f3444256991c5e4dd82d44e8c3fe445279e29ce90114a11848af0a8b4c64848` (R115) and `bce5c5ceefd7eacc46d6f5ebbc53b4a9031a2d243861cb8d175a5f8a61460e98` (R116). Original algorithm and results are unchanged.
- Local numerical recheck: 84 manifest entries, 48 starts, 5,868 in-crop point-to-triangle distances for the three methods (36 out-of-crop entries), maximum difference 3.6e−15 voxels, all longest-run scores reproduced. Five normalized CT crops matched the original frozen SHA-256. This validates the saved computations, not the manual annotations themselves.
