# How often does a CT correction keep an extension near a traced fibre?

The first fibre benchmark used one VC3D projection setting. This 28 November supplement tests whether the improvement persists with three alternative streamline settings of the same `vc_extend_edge` binary. It uses the same 48 previously studied starts on PHerc. 172 and 332. R094 moves each row together. The final R103 pipeline can select that candidate or a surface whose displacement varies across the strip. [Original fibre benchmark](../r103-external-fibres.md) · [Correction source](../r103/corrector.py)

## Four fixed settings

Each scroll contributed 24 starts in eight CT blocks. For each start, the first eight voxels of a human trace supplied direction. The withheld continuation was sampled at 41 stations, 10 to 50 voxels after the anchor. A station counts when it is inside the crop and within two voxels of a triangle of the extended strip. A score of 30 means that 30 consecutive stations met this rule. Every block has three starts, so the mean over starts and the equally weighted mean over blocks coincide.

| VC3D setting | Native mean | + R094 mean | + R094 and R103 mean | R103 change vs native | Starts longer / tied / shorter | Native / R094 / R103 reaching 30 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Projection | 14.48 | 20.65 | 20.29 | +40.1% | 34 / 6 / 8 | 5 / 10 / 11 |
| Streamline midpoint | 14.85 | 21.33 | 20.23 | +36.2% | 33 / 5 / 10 | 6 / 10 / 10 |
| Streamline Heun | 14.85 | 21.33 | 20.23 | +36.2% | 33 / 5 / 10 | 6 / 10 / 10 |
| Streamline RK4 | 14.77 | 20.92 | 20.23 | +37.0% | 33 / 6 / 9 | 6 / 10 / 10 |

The native means above use segmented extension, the matched parent for the corrected runs. Relative changes use unrounded means. R094 had the highest mean in each setting on this pooled panel. The projection row reproduces the published result. The three streamline rows test sensitivity to the choice of native setting on the existing data.

## Which starts crossed the threshold?

For each start, consider whether **any** of eight native outputs or **any** of the four final R103 outputs reached 30 stations. The native outputs are four settings run in two schedules. Each R103 output is generated from its matching segmented parent and R094 candidate. Each score belongs to a single surface.

| Criterion | R103 family only | Native family only | Both | Neither |
| --- | ---: | ---: | ---: | ---: |
| Longest run ≥30 anywhere in the 41 stations | 9 | 3 | 3 | 33 |
| First 30 stations all supported | 8 | 2 | 3 | 35 |

Of the nine R103-family-only starts in the first row, six also passed with at least one R094 output. At **three** starts only R103 passed among all 16 outputs. At **three other** starts only R094 passed. Choosing whichever setting scored best required the withheld trace and was done retrospectively. For a single predefined setting, projection, eight starts passed only after R103 and two passed only with native projection.

## Inspect a gain and a loss

Both examples use the segmented midpoint setting. The curves show the measured distance at every evaluation station. The two examples were chosen after evaluation to show opposite outcomes. [Score table for all 48 starts](scores.csv)

![Distances to each output mesh at all 41 reference stations for a gain on PHerc. 172 and a loss on PHerc. 332](example-runs.png)

| Scroll and start | Native | R094 | R103 |
| --- | ---: | ---: | ---: |
| PHerc. 172 · `s5_05497_02497_02497_256_t4_n105` | 8 | 12 | 41 |
| PHerc. 332 · `s3_04494_00994_01494_512_t14_n834` | 41 | 27 | 15 |

## Reproduce the results

Use the repository root as the working directory. Check the [data conditions](../DATA_LICENSES.md) before using any external data. To verify the numerical comparison, start with the standard library alone.

```sh
python3 native-comparison/verify.py
```

This checks the file digests, 768 score rows, 192 selection records, 709 distinct mesh identifiers and consistency with the original 144 projection scores. Actual mesh and seed coordinates are regenerated locally.

The recorded four-setting study used Python 3.12.14 and NumPy 2.3.5, with the native VC3D executable running on Linux x86-64. To reproduce that numerical environment, install NumPy 2.3.5 in a Python 3.12 environment. Add Pillow for the CT TIFFs. Add `--case s5_05497_02497_02497_256_t4_n105` to reproduce one start first. The [existing register](../r094/fibre-panel.json) lists byte counts, checksums and official source URLs. Downloading all original TIFF and NML inputs takes approximately 1.21 GiB.

### Reconstruct and verify geometry

Place authorized inputs in `fibre-data/imagesTr/` and `fibre-data/nml/`. The programs use local files by default. If you have permission to retrieve these sources from the original server, add `--download` to fetch missing inputs from the registered URLs. All input files are checked against byte counts and SHA-256 digests.

```sh
python3 native-comparison/replay.py native --data-dir fibre-data \
  --extender /absolute/path/to/vc_extend_edge
python3 native-comparison/replay.py correct --data-dir fibre-data
python3 native-comparison/replay.py rescore --data-dir fibre-data
```

1. **native** reconstructs the starting edge from local CT and a prefix of the NML trace. It checks the seed, invokes the pinned VC3D executable, checks each output and writes `.local/meshes.npz` only after successful verification. Choose an unused path.
2. **correct** checks the 192 fitted and selected outputs from the verified parents and local CT.
3. **rescore** recomputes 768 geometric scores using the local meshes and reference continuations. Holders of both original study archives can replace `--data-dir fibre-data` for this step with `--archives R115.zip R116.zip`. Those archives are separate from the software repository.

For a single start use the same `--case ID --meshes .local/one.npz` in all three commands. With `correct` or `native`, a matching normalized `--crop path/to/crop.npy` can replace `--data-dir` for one case. Native reconstruction also requires `--nml-dir fibre-data` in that mode. The full archive is required for all examples together.

### View the regenerated surfaces

After the full native replay, generate the paired rotation, cross-sections or VC3D package privately. The plotting commands use NumPy, Pillow and Matplotlib, with SciPy for sections. The two examples above use the midpoint setting.

```sh
python3 native-comparison/visuals.py --out .local/paired-cases.gif
python3 native-comparison/visuals.py --data-dir fibre-data --out .local/midpoint-ct.png
python3 native-comparison/open-example.py --case s5_05497_02497_02497_256_t4_n105 \
  --mode MIDPOINT --data-dir fibre-data --out .local/midpoint-gain.volpkg
```

To redraw only the distance chart, use `python3 native-comparison/visuals.py --distances --out curves.png`. This step requires no CT or mesh archive.

### Read the files

| File | Contents |
| --- | --- |
| [scores.csv](scores.csv) | One row per start and output. `E_…_DIRECT` and `E_…_SEGMENTED` are native VC3D schedules. `H_…_R094` and `H_…_R103` are the corrected outputs from the segmented schedule. R115 identifies PHerc. 172 and R116 identifies PHerc. 332. |
| `.local/meshes.npz` (created locally) | Generated surfaces indexed by the SHA-256 in each score row. Each NumPy array has mesh row, mesh column and local Z,Y,X coordinate axes in little-endian float32. Identical surfaces share one array. |
| [replays.csv](replays.csv) | One R103 call per start and setting. `base` is the native segmented surface, `prior` is the R094 candidate, `fit` is the best surface from the R103 search and `selected` is the output. The CT-fit costs are separate from the fibre-proximity scores. |
| [example-distances.csv](example-distances.csv) | Distances in voxels to the nearest extended triangle for the 41 stations in each of the two illustrated cases. |

**Native settings.** The pinned build is `97fb9336c8898be27e78eff8cd23ce5e7185ec0a`. The executable SHA-256 is `7449f2b1906a822074562e2ab3298534437e0dfbe826b28d38660c1199a29d37`. Each call uses the downward edge, ten cells and either three rounds in one invocation or three successive one-round invocations from the last three rows. A short extension ends the sequence. Only complete in-crop rows are scored. Direct projection uses one thread, projection, midpoint and normal step 0. Segmented projection uses the historical defaults. Streamline runs use one thread, the named integrator and normal step 2. The R094 branch applies uniform correction after each complete block. R103 takes the segmented native and R094 branches as inputs. [Official binary release](https://github.com/ScrollPrize/villa/releases/tag/vc3d-archive-latest-444656323) · [Pinned upstream CLI](https://github.com/ScrollPrize/villa/blob/97fb9336c8898be27e78eff8cd23ce5e7185ec0a/volume-cartographer/apps/VC3D/cli/vc_extend_edge.cpp)

## Scope of the checks

- **N018** ran the actual historical VC3D build. All eight native outputs per start were frozen before the eight augmented outputs were evaluated. The 144 projection meshes and their fibre scores agreed with the previously published results. The two schedules can have the same run length while producing different coordinates.
- **N019** ran R103 again with the frozen segmented and R094 parents on all 48 starts in all four settings. Selected and fitted mesh digests matched in 192/192 calls. Internal CT costs were checked to absolute tolerance 10⁻¹². The 768 N018 scores were recalculated. VC3D was invoked in N018. N019 reused those native results.
- **Original November release preparation** recomputed all 768 geometric scores from the saved surfaces and the registered human continuations. On five available CT crops, rerunning the public correction in all four settings matched all 20 selected and fitted outputs. The full fresh native benchmark is the archived N018 run.
- The 48 starts were previously used in development. The test compares configurations of one historical extender. Generalisation to a new region, performance against other unwrapping programs, whole-sheet identity, ink legibility and operator time remain open.

[SHA-256 checksums for the distributed evidence](checksums.json)

Original analysis archives can be identified by SHA-256. N018 is `3154869b6b5393bcfd4161bf1ddebab0266f411bf2585b1b238fe1a13ffefcfc`. The N019 run used here is `1ae904760bab5a8e2768c79b580e12251db5586ebb3561ebf0919c9d91e34d41`. Private run logs are not needed to run the checks above.

Input CT and fibre traces came from the Vesuvius Challenge July 2025 fibre-skeleton dataset. PHerc. 332 (Scroll 3) uses EduceLab-Scrolls, EduceLab / University of Kentucky. The local replay computes the common starting patch from the initial trace direction and CT. Obtain source images and original annotations from their official provider. [Dataset](https://dl.ash2txt.org/datasets/fiber-skeletons/Dataset004_sk-fibers-binary-20250728/) · [Vesuvius data and attribution](https://scrollprize.org/data) · [Parsons et al., EduceLab-Scrolls](https://doi.org/10.48550/arXiv.2304.02084) · [Data terms](https://dl.ash2txt.org/LICENSE.txt)
