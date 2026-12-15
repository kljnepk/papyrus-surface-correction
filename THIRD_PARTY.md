# Software provenance

The [software license](LICENSE.txt) covers the author's original code. The six common modules in `r103/` are also used in [SURFACE-103094](https://github.com/kljnepk/surface-103094). They are `__init__.py`, `corrector.py`, `profiles.py`, `profile_path.py`, `sampling.py` and `uniform.py`. Each distribution retains its own terms. This project grants no additional patent permissions for shared code.

## External programs

[Volume Cartographer / VC3D](https://github.com/ScrollPrize/villa/tree/97fb9336c8898be27e78eff8cd23ce5e7185ec0a/volume-cartographer) is an independent program. The benchmark invokes `vc_extend_edge` as a separate process and exchanges files with it. An optional manual rendering step uses `vc_render_tifxyz`. Install these programs separately. Their sources, binaries and AppImages are absent from this distribution. Consult the [upstream notice](https://github.com/ScrollPrize/villa/blob/97fb9336c8898be27e78eff8cd23ce5e7185ec0a/volume-cartographer/NOTICE) for GPL v3 or later and component-specific terms. Review upstream obligations independently before bundling, modifying or distributing VC3D.

## Runtime dependencies

| Use | Separately installed software |
| --- | --- |
| Summaries and table verification | [Python](https://docs.python.org/3/license.html) standard library |
| Correction, local viewer generation and tests | [NumPy](https://numpy.org/doc/stable/license.html) |
| Optional TIFF readers and codecs | [Pillow](https://python-pillow.org/), [libtiff](https://libtiff.gitlab.io/libtiff/), [tifffile](https://pypi.org/project/tifffile/), [imagecodecs](https://pypi.org/project/imagecodecs/) |
| Additional array encodings | [Zarr](https://zarr.readthedocs.io/), [numcodecs](https://numcodecs.readthedocs.io/) |
| Optional charts and section plots | [Matplotlib](https://matplotlib.org/stable/users/project/license.html), [SciPy](https://scipy.org/), Pillow |

Each dependency is governed by its own terms. The local browser views use inline JavaScript. No Vesuvius Challenge software or data license is granted by installing this package. See [data terms and credits](DATA_LICENSES.md).
