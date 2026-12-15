# Data access, credits and publication

Reviewed on 15 December 2026. Consult the provider's [data and citation guide](https://scrollprize.org/data), the notice for each scan and the terms you accepted when obtaining the data. A source URL or hash records provenance, without conferring permission.

## What this version contains

This source tree includes original software, a mathematical phantom, study parameters, input and output hashes, numerical fibre comparisons and charts. It excludes scan voxels, CT screenshots, human trace files, label volumes, coordinates of the original starting strips and reconstructed mesh arrays. The Paris panel stores checksums for reproducing measurements locally.

The [software license](LICENSE.txt) does not apply to third-party data or grant rights to publish outputs derived from them. Use the phantom for unrestricted access to the demonstration inputs. For research with real data, follow the applicable provider conditions independently, including any you accepted through an access form or Discord.

| Input | Source and governing notices | Use in this project |
| --- | --- | --- |
| PHerc. Paris. 4, Scroll 1 | [Scan and publication notice](https://scrollprize.org/data_browser/PHercParis4) · [historical DLS data terms](https://dl.ash2txt.org/LICENSE.txt) · [harmonized instance labels](https://dl.ash2txt.org/full-scrolls/Scroll1/PHercParis4.volpkg/volumetric-instance-labels/instance-labels-harmonized/) | Local surface replay on seven blocks. We apply the EduceLab precautions to the older CT and retain the labels locally. |
| PHerc. 332, Scroll 3 | [Scan register](https://scrollprize.org/data_browser/PHerc0332) · [EduceLab terms](https://dl.ash2txt.org/LICENSE.txt) | The July 2025 fibre package predates the December 2025 ESRF scan. Treat its earlier DLS CT as EduceLab-Scrolls. |
| PHerc. 172, Scroll 5 | [Scan register](https://scrollprize.org/data_browser/PHerc0172) · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) | Local CT used for fibre evaluation. Preserve attribution, identify changes and observe the noncommercial condition when relying on this license. |
| July 2025 fibre skeletons | [Dataset catalogue](https://scrollprize.org/data_datasets#fiber-skeletons-2025-07) · [Dataset004_sk-fibers-binary-20250728](https://dl.ash2txt.org/datasets/fiber-skeletons/Dataset004_sk-fibers-binary-20250728/) · [file registry](r094/fibre-panel.json) | Vesuvius Challenge TIFFs and WEBKNOSSOS NML annotations. A scan's terms alone do not establish the permissions for every annotation in the collection. |

## Publication precautions

- Under the [Vesuvius Challenge data server terms](https://dl.ash2txt.org/LICENSE.txt), obtain written approval before redistributing covered data. Those terms also reserve use of submissions and results to the Challenge and address sharing on Discord. They include separate restrictions on disclosing hidden text or related code. This project evaluates surface geometry and makes no textual reading.
- The [Paris. 4 notice](https://scrollprize.org/data_browser/PHercParis4) reserves scholarly publication through 25 June 2027 and refers to publication by the designated teams before unrestricted scholarly use. The precise application to the older harmonized blocks and a technical benchmark is uncertain. Check the current conditions or obtain permission before public analysis. Do not rely on the date alone.
- Keep generated crops, trace coordinates, meshes, rendered views and screenshots local unless their specific terms and any required permissions allow sharing. This is a conservative distribution choice. It does not assert identical legal status for all outputs.
- The benchmark uses fixed historical inputs. Do not substitute current re-scans or revised annotations for a pinned source. A failed hash is a reason to check provenance.
- Omit restricted data from issue reports, Git history, CI artifacts and releases. Use the synthetic test case when reporting problems. An agreement for commercial use of the software does not clear a source dataset for that use.

## Acknowledgments and citations

**EduceLab-Scrolls** © EduceLab / The University of Kentucky. The historical CT inputs for PHerc. Paris. 4 and PHerc. 332 were obtained from the EduceLab-Scrolls dataset through the Vesuvius Challenge. Credit EduceLab-Scrolls in abstracts, identify it in the methods and cite the following work in manuscripts using those data.

S. Parsons, C. S. Parker, C. Chapman, M. Hayashida and W. B. Seales (2023). *EduceLab-Scrolls: Verifiable Recovery of Text from Herculaneum Papyri using X-ray CT*. [doi:10.48550/arXiv.2304.02084](https://doi.org/10.48550/arXiv.2304.02084).

**Vesuvius Challenge** supplied the fibre and sheet annotations and the newer scan materials. For applicable scans, follow the [provider's citation instructions](https://scrollprize.org/data#how-to-cite).

G. Angelotti, S. Parsons, S. Johnson, E. R. Dal Prà, J. Rudolph, P. Tafforeau, A. Mirone, P. Henderson, H. Schilling, F. McDonald, D. Josey, Y. Nader, C. S. Parker and W. B. Seales. *Vesuvius Challenge – CT Scans of Herculaneum Papyri*. Vesuvius Challenge.

The measurements reported here are the author's comparisons of local surface predictions to annotations. The input volumes were cropped and normalized, trace points were interpolated and scored, and distances were summarized. No endorsement by the data providers is implied.
