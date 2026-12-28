"""Lay the original instrumental cue under the open edit without re-encoding video."""
import json
from pathlib import Path
import subprocess as sp

TRACK = Path(__file__).resolve().parents[1] / "audio" / "gaudi-score.mp3"
FPS = 24
RATE = 48000
PER_FRAME = RATE // FPS
SOURCE_SAMPLES = 96 * RATE


def cue(ranges, scene, frames):
    """Use the final passage of the score, with the same timing for isolated shots."""
    lengths = {name: end - start for name, (start, end) in ranges.items()}
    total = sum(lengths.values())
    if not 0 < frames <= (total if scene == "reel" else lengths[scene]):
        raise ValueError("Invalid frame count for this edit")
    first = SOURCE_SAMPLES - total * PER_FRAME
    if first < 0:
        raise ValueError("The edit exceeds the available music")
    if scene != "reel":
        for name, length in lengths.items():
            if name == scene:
                break
            first += length * PER_FRAME
    return first, frames * PER_FRAME


def mux(video, output, ranges, scene, frames):
    """Trim decoded PCM on frame boundaries. Fade only the edges of the export."""
    first, size = cue(ranges, scene, frames)
    attack = min(round(.38 * RATE), size // 6)
    release = min(round(2.2 * RATE), size // 5)
    filters = (f"atrim=start_sample={first}:end_sample={first + size},"
               "asetpts=PTS-STARTPTS,volume=6.5dB,"
               f"afade=t=in:ss=0:ns={attack}:curve=qsin,"
               f"afade=t=out:ss={size - release}:ns={release}:curve=hsin")
    sp.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-filter_threads", "1",
            "-i", video, "-i", TRACK, "-map", "0:v:0", "-map", "1:a:0",
            "-map_metadata", "-1", "-c:v", "copy", "-af", filters,
            "-c:a", "aac", "-ar", str(RATE), "-ac", "2", "-b:a", "192k",
            "-threads:a", "1", "-movflags", "+faststart", output], check=True)
    info = json.loads(sp.check_output([
        "ffprobe", "-v", "error", "-show_entries",
        "stream=codec_type,nb_frames,channels,sample_rate,start_time,duration",
        "-of", "json", output]))
    picture, music = info["streams"]
    if (picture["codec_type"] != "video" or int(picture["nb_frames"]) != frames
            or music["codec_type"] != "audio" or music["channels"] != 2
            or int(music["sample_rate"]) != RATE
            or abs(float(music["start_time"]) - float(picture["start_time"])) > .001
            or abs(float(music["duration"]) - frames / FPS) > .001):
        raise RuntimeError("The encoded audio does not match the picture")
