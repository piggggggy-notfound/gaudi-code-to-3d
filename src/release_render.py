"""Self-contained edits from the procedural shots of the original film.

Re-use the same source frame for both cameras. Run the two Metal passes
sequentially and keep at most one short batch of uncompressed plates.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess as sp
import os

from PIL import Image
import portrait_view as views
from portrait_type import card
from cut import frame
from titles import base, plate, clean
from press import guard

from score import FPS, TRACK, mux

RANGES = {("cast" if s == "workshop" else s): (a, b) for s, a, b in views.shots}


def camera(scene, i):
    if scene != "cast":
        result = frame(i)
    else:
        # Keep only the plaster cast. The production take also animates hands.
        result = [i, "cast", "empty", 1.98 - 1.6 * (i - 696) / 35, 3.17, 7.43,
                  .515, 0, 1.06, 0, 7.4, 51.25, 0, .019, 0, .78, 0, 1, 0, -.67, .75, .74, 0]
    return result


def draw(binary, script, output, width, height, spp):
    with output.open("wb") as raw:
        sp.run([binary, str(width), str(height), str(spp), str(script), "24"],
               stdout=raw, check=True)


def assemble(options, scene, numbers, folder, dst):
    width = options.width
    height = width // 2
    section = width * 2 // 3
    rows = [" ".join(map(str, camera(scene, i))) for i in numbers]
    sheet = folder / "camera.txt"
    sheet.write_text("\n".join(rows) + "\n")
    raw = folder / "film.rgba"
    draw("work/film", sheet, raw, width, height, options.samples)
    if options.layout == "wide":
        with raw.open("rb") as src:
            for _ in numbers:
                dst.write(src.read(width * height * 4))
        return
    views.write(numbers, sheet)
    detail = folder / "mesh.rgba"
    draw("work/portrait/render", sheet, detail, width, section, 4)
    prior = None
    with raw.open("rb") as film, detail.open("rb") as mesh:
        for i in numbers:
            layout = card(i, options.language == "en")
            if layout is not prior:
                strip = layout.resize((width, 660 * width // 1080), Image.Resampling.LANCZOS)
                strip = strip.convert("RGBA").tobytes()
                header, footer = strip[:width * width * 4 // 6], strip[width * width * 4 // 6:]
                prior = layout
            dst.write(header)
            dst.write(film.read(width * height * 4))
            dst.write(mesh.read(width * section * 4))
            dst.write(footer)


def render(options, counts):
    if not options.silent and not TRACK.is_file():
        raise FileNotFoundError("Missing audio/gaudi-score.mp3. Restore it or use --silent.")
    views.counts = counts
    clean(16, 16).save("work/empty.png")
    width = options.width
    height = width * 16 // 9 if options.layout == "portrait" else width // 2
    dest = Path("build", f"{options.scene}-{options.layout}-{options.language}.mp4")
    max_frames = sum(RANGES[key][1] - RANGES[key][0] for key in counts)
    length = min(max_frames, options.frames or max_frames)
    with TemporaryDirectory(dir="work") as tmp:
        scratch = Path(tmp)
        movie = scratch / "render.mp4"
        encoder = ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-filter_threads", "1",
                   "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{width}x{height}",
                   "-framerate", str(FPS), "-i", "-", "-vf",
                   "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
                   "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-crf", "15",
                   "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                   "-movflags", "+faststart", "-an", str(movie)]
        sent = 0
        with sp.Popen(encoder, stdin=sp.PIPE) as proc:
            try:
                for scene in counts:
                    if sent == length:
                        break
                    start, end = RANGES[scene]
                    if scene != "cast":
                        plate(base(scene, options.language)).save(f"work/{scene}.png")
                    frames = range(start, min(end, start + length - sent))
                    for j in range(0, len(frames), 48):
                        guard()
                        batch = frames[j:j + 48]
                        assemble(options, scene, batch, scratch, proc.stdin)
                        sent += len(batch)
                        print(f"{scene}  {sent}/{length}", flush=True)
            finally:
                proc.stdin.close()
            if proc.wait():
                raise RuntimeError("FFmpeg could not encode the shot")
        count = sp.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                 "-show_entries", "stream=nb_frames", "-of", "csv=p=0", movie])
        if int(count) != length:
            raise RuntimeError("Unexpected frame count")
        if not options.silent:
            scored = scratch / "with-music.mp4"
            mux(movie, scored, RANGES, options.scene, length)
            movie = scored
        os.replace(movie, dest)
    print(f"{dest}  {width} × {height}  {length / FPS:.2f} s")
