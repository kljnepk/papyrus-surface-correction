# R103 & R094 · CT-guided papyrus surface correction

When a mesh drifts between layers of a rolled papyrus, a later imaging step can sample the wrong sheet. These two algorithms use local intensity profiles to adjust an extended strip while keeping the starting edge fixed. Both run on a CPU without training. The corrected surface can be opened in Volume Cartographer (VC3D).

**[Run the synthetic example](#try-it-without-scan-data) · [Compare four settings](native-comparison/README.md) · [Use an existing strip](docs/REPRODUCE.md#apply-r103-to-an-existing-surface) · [Data conditions](DATA_LICENSES.md)**

![Synthetic three-layer example showing a flat input, a row-uniform displacement and the varying R103 correction. Mean absolute z errors are 0.819, 0.579 and 0.197 voxels.](docs/synthetic.png)

## Try it without scan data

From the repository root, use Python 3.10+ and NumPy. The demo generates three mathematical layers with a known centre surface. The two correction functions receive the synthetic intensities and the input strip. The known shape is used for evaluation.

```sh
python3 -m pip install numpy
python3 -B -m r103.synthetic --out .local/demo
```

Open `.local/demo/VIEW.html` to move through cross-sections or rotate the meshes. The [example](r103/synthetic.py) measures vertical error over 90 new vertices. Its flat input is an analytic grid. The historical papyrus benchmark below uses a VC3D baseline and a different metric.

## What changed on papyrus?

The comparison covers **48 starts in 16 regions** of PHerc. 172 and PHerc. 332. Each score is the longest consecutive run of a held-out fibre trace that stays within two voxels of an extended triangle, out of 41 stations. Higher is better. Each row uses a fixed extender setting.

| VC3D setting | Native | With R094 | With R103 selection | R103 vs native |
| --- | ---: | ---: | ---: | ---: |
| Projection | 14.48 | 20.65 | 20.29 | +40.1% |
| Midpoint | 14.85 | 21.33 | 20.23 | +36.2% |
| Heun | 14.85 | 21.33 | 20.23 | +36.2% |
| RK4 | 14.77 | 20.92 | 20.23 | +37.0% |

**R094 gave the highest pooled mean in every setting.** In projection it improved the mean by 42.6% over native VC3D. R103 improved on the same baseline at 34 starts, tied at six and lost at eight. Across all settings, three starts reached 30 stations only with R103 and three others only with R094. This last comparison uses hindsight. It cannot select the best output on an unseen strip.

These starts were previously studied. The experiment measures local fibre proximity. It leaves whole-sheet continuity, ink legibility and performance on unseen regions open. [All 768 scores](native-comparison/scores.csv) · [192 recorded selections](native-comparison/replays.csv) · [Paired cases by scroll](r103-external-fibres.md) · [Gain and loss](native-comparison/README.md#inspect-a-gain-and-a-loss)

## How the methods differ

- [R094](r094/README.md) estimates one displacement per row, applied along each vertex's local normal. It can be used independently.
- [R103](r103/corrector.py) smooths five longitudinal tracks across the strip and joins compatible halves. Four interleaved tracks compare the candidate's CT fit with R094. The selector can retain R094.
- Human annotations place the starts and supply the initial direction for the fibre panel. The held-out continuation is used for scoring. The correctors receive no sheet labels or continuation.

## Check the evidence

The first two commands use only the Python standard library. The tests also need NumPy. These commands do not download data.

```sh
python3 -B results/summarize.py
python3 -B native-comparison/verify.py
python3 -B -m unittest discover -s tests -v
```

The [fibre replay guide](native-comparison/README.md#reproduce-the-results) covers local regeneration of all 709 distinct surfaces, geometric rescoring and R103 replay. The [separate sheet-area protocol](docs/REPRODUCE.md) supports local checking of the 28 PHerc. Paris. 4 starts. For a single scan, follow the [NRRD example](docs/REPRODUCE.md#one-real-example). Obtain authorized inputs directly from their providers. No original CT, human trace files or reconstructed mesh arrays are shipped in this source tree.

## Authorship and terms

Piotr Wyszyński · [ORCID](https://orcid.org/0009-0002-5311-5488) · [Cite the software](CITATION.cff)

The project grew out of the November 2026 Vesuvius Challenge submission. It is an independent implementation. Historical CT inputs include **EduceLab-Scrolls**, EduceLab / The University of Kentucky. Vesuvius Challenge supplied the fibre and sheet annotations and the VC3D environment. See [data provenance and publication conditions](DATA_LICENSES.md) and [external software](THIRD_PARTY.md).

The author's original software is free for noncommercial use under the [Noncommercial Research Software License 1.2](LICENSE.txt). Commercial use requires a separate paid agreement negotiated and signed with Piotr Wyszyński in advance. The license grants no patent rights. Existing permissions are preserved. [Scope and exclusions](NOTICE)

For research or software licensing inquiries, email [kolejnaepoka@proton.me](mailto:kolejnaepoka@proton.me). The software agreement does not grant access to third-party scans. Please use the [synthetic example](#try-it-without-scan-data) for public problem reports.
