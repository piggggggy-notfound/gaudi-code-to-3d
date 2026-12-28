"""Checks for the portable part of the project. No network or GPU needed."""
import importlib.util
import json
import os
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import gaudi
from portrait_lines import LINES


class Studies(unittest.TestCase):
    def test_scene_index_and_source_excerpts(self):
        keys = ["cast" if cue == "workshop" else cue for cue in LINES]
        self.assertEqual(list(gaudi.SCENES), keys)
        viewer = (ROOT / "src/viewer.js").read_text()
        for key, (_, _, filename, numbers) in zip(keys, LINES.values()):
            self.assertIn("['" + key + "',", viewer)
            code = (ROOT / "src" / filename).read_text().splitlines()
            self.assertEqual(len(numbers), 3)
            for number in numbers:
                self.assertTrue(code[number - 1].strip(), (filename, number))

    def test_generate_cast(self):
        cwd = Path.cwd()
        with TemporaryDirectory() as tmp:
            try:
                os.chdir(tmp)
                count = gaudi.models(["cast"])["cast"]
                self.assertGreater(count, 1000)
                glb = Path("models/cast.glb")
                with glb.open("rb") as f:
                    header = f.read(20)
                    doc = json.loads(f.read(struct.unpack_from("<I", header, 12)[0]))
                    f.read(8)
                    data = f.read()
                self.assertFalse(any("uri" in item for item in doc.get("images", [])))
                for prim in doc["meshes"][0]["primitives"]:
                    coords = doc["accessors"][prim["attributes"]["POSITION"]]
                    idx = doc["accessors"][prim["indices"]]
                    at = doc["bufferViews"][idx["bufferView"]]["byteOffset"]
                    indices = np.frombuffer(data, "<u4", idx["count"], at)
                    self.assertLess(int(indices.max()), coords["count"])
                with Path("work/cast.geo").open("rb") as f:
                    n, faces = struct.unpack("<II", f.read(8))
                    self.assertEqual(faces, count)
                    self.assertTrue(np.isfinite(np.fromfile(f, "<f4", n*10)).all())
                    self.assertEqual(len(f.read()), faces*12)
                glb.write_bytes(header)
                with self.assertRaises(ValueError):
                    gaudi.validate_glb(glb)
            finally:
                os.chdir(cwd)

    @unittest.skipUnless(importlib.util.find_spec("cv2"), "requires requirements-metal.txt")
    def test_every_camera_frame(self):
        from release_render import RANGES, camera
        from portrait_view import row
        total = 0
        for scene, (start, stop) in RANGES.items():
            for i in range(start, stop):
                shot = camera(scene, i)
                self.assertEqual(shot[1], scene)
                self.assertIn(shot[2], [scene, "empty"])
                self.assertTrue(np.isfinite(shot[3:]).all())
                self.assertTrue(np.isfinite(row(i)[3:]).all())
                total += 1
        self.assertEqual(total, 600)


if __name__ == "__main__":
    unittest.main()
