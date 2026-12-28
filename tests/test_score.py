"""Exercise the exact frame-to-sample mapping without Metal or the original film."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from score import cue, mux, RATE, TRACK

SHOTS = {"one": (10, 70), "two": (500, 1040)}


class Score(unittest.TestCase):
    def test_frame_windows(self):
        start, size = cue(SHOTS, "reel", 600)
        self.assertEqual((start, size), (71 * RATE, 25 * RATE))
        self.assertEqual(cue(SHOTS, "one", 12), (start, RATE // 2))
        self.assertEqual(cue(SHOTS, "two", 540), (start + 120000, size - 120000))
        for length in (0, 61):
            with self.assertRaises(ValueError):
                cue(SHOTS, "one", length)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
    def test_bundled_track_and_mux(self):
        info = json.loads(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "stream=duration,sample_rate,channels",
            "-of", "json", TRACK]))["streams"][0]
        self.assertEqual((int(info["sample_rate"]), info["channels"]), (RATE, 2))
        self.assertAlmostEqual(float(info["duration"]), 96, delta=.05)
        with TemporaryDirectory() as tmp:
            raw = Path(tmp, "video.mp4")
            out = Path(tmp, "film.mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            "color=black:s=32x32:r=24:d=1", "-c:v", "mpeg4",
                            "-threads", "1", raw], check=True)
            mux(raw, out, SHOTS, "reel", 24)
            pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i", out,
                                           "-map", "0:a", "-f", "s16le", "-"])
            self.assertGreater(len(pcm), RATE * 3)
            self.assertTrue(any(pcm))


if __name__ == "__main__":
    unittest.main()
