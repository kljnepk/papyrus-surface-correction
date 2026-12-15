"""Check the scan-free public package and exercise both real correction functions."""
import csv
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from r103.synthetic import evaluate, run
from results.summarize import manifest, read_results, score_digest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "r094"))
from seed import registered_seed, seed_from_prefix
from fibre_score import reference_points


class DistributionTests(unittest.TestCase):
    def test_public_file_types_and_embedded_payloads(self):
        if (ROOT / ".git").exists():
            files = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
            files = [Path(name) for name in files if name]
        else:
            files = [p.relative_to(ROOT) for p in ROOT.rglob("*")
                     if p.is_file() and not any(part in {".local", ".venv", "__pycache__"}
                                                for part in p.relative_to(ROOT).parts)]
        images = {"docs/synthetic.png", "native-comparison/example-runs.png", "r094/r094-benchmark.png"}
        self.assertEqual({str(p) for p in files if p.suffix == ".png"}, images)
        for path in files:
            if str(path) in images or str(path) in {".gitignore", "NOTICE"}:
                continue
            with self.subTest(path=path):
                self.assertIn(path.suffix, {".py", ".md", ".yml", ".cff", ".json", ".txt", ".csv", ".in"})
                text = (ROOT / path).read_text(encoding="utf-8")
                self.assertNotRegex(text, r"[a-zA-Z0-9+/]{1024,}")
                self.assertNotRegex(text, r"""["'](?:meshes_zyx|seed_zyx)["']\s*:""")
                if path.suffix == ".in":
                    self.assertEqual(text.count("R094_LOCAL_GEOMETRY"), 1)
                    self.assertNotIn("data:image", text)

    def test_synthetic_error_and_anchor_preservation(self):
        _, grids, metrics = evaluate()
        for grid in grids.values():
            np.testing.assert_array_equal(grid[:3], grids["Input"][:3])
        self.assertEqual(metrics["selected"], "smoothed")
        np.testing.assert_allclose(list(metrics["mean_absolute_z_error_voxels"].values()),
                                   [.81888889, .57911111, .19688889], atol=1e-6)

    def test_offline_demo_has_unambiguous_labels_and_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work) / "demo"
            run(folder)
            for name in ["VIEW.html", "MESH_3D.html"]:
                text = (folder / name).read_text(encoding="utf-8")
                self.assertIn("Synthetic phantom", text)
                self.assertNotRegex(text, "PHerc|VC3D")
            with self.assertRaises(FileExistsError):
                run(folder)

    def test_synthetic_prefix_and_held_out_trace(self):
        ct = np.zeros((128, 128, 128), dtype=np.uint8)
        ct[63:66] = 192
        prefix = np.column_stack((np.full(9, 64), np.arange(48, 57), np.full(9, 64)))
        expected = seed_from_prefix(ct, prefix)
        start = dict(id="synthetic_t1_n1", anchor_station=8, crop_origin_zyx=[0, 0, 0],
                     seed_sha256=hashlib.sha256(expected.tobytes()).hexdigest())
        block = dict(core_shift=0, nml_offset_after_core_shift_zyx=[0, 0, 0])
        with tempfile.TemporaryDirectory() as work:
            nml = Path(work) / "example.nml"
            for end in (64, 77):
                nml.write_text(f'<things><thing id="1"><nodes><node id="1" z="64" y="48" x="64"/>'
                               f'<node id="2" z="64" y="56" x="64"/><node id="3" z="64" y="115" x="{end}"/>'
                               '</nodes><edges><edge source="1" target="2"/><edge source="2" target="3"/>'
                               '</edges></thing></things>')
                np.testing.assert_array_equal(registered_seed(ct, nml, block, start), expected)
                points = reference_points(nml, block, start)
                self.assertEqual(points.shape, (41, 3))
                self.assertEqual(bool(points[-1, 2] > 64), end == 77)
            with self.assertRaisesRegex(ValueError, "seed differs"):
                registered_seed(ct, nml, block, dict(start, seed_sha256="0"*64))
        with self.assertRaisesRegex(ValueError, "stable CT normal"):
            seed_from_prefix(np.zeros_like(ct), prefix)

    def test_canonical_scores_detect_changes(self):
        fields = manifest()["fields"]
        self.assertEqual(len(fields), 12)
        row = dict.fromkeys(fields, "0")
        original = score_digest(row, fields)
        row["target_area_vox2"] = "0.001"
        self.assertNotEqual(score_digest(row, fields), original)
        with tempfile.TemporaryDirectory() as work:
            dest = Path(work) / "fake.csv"
            with dest.open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields)
                writer.writeheader()
                writer.writerow(row)
            with self.assertRaisesRegex(ValueError, "Unregistered result"):
                read_results(dest)


if __name__ == "__main__":
    unittest.main()
