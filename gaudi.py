#!/usr/bin/env python3
"""Build a GLB or render a procedural study from the Gaudí film."""
import argparse
import os
import sys
import json
import platform
import shutil
import struct
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
SCENES = {
    "lamp": "Plaça Reial street lamp",
    "wood": "Thirteen laminated arches of Mataró",
    "teresa": "Teresian College corridor",
    "museum": "Hanging model, museum study",
    "chains": "Catenary inversion study",
    "cast": "Plaster workshop model",
    "bench": "Park Güell mosaic bench",
    "schools": "Sagrada Família Schools",
    "nave": "Sagrada Família nave and vaults",
}


def validate_glb(path):
    """Check header, accessor counts and bin chunk before advertising a model."""
    with path.open("rb") as stream:
        mark, version, size, n, tag = struct.unpack("<4sIII4s", stream.read(20))
        if (mark, version, tag) != (b"glTF", 2, b"JSON") or size != path.stat().st_size:
            raise ValueError(f"Invalid glTF container: {path}")
        doc = json.loads(stream.read(n))
        length, tag = struct.unpack("<I4s", stream.read(8))
        if tag != b"BIN\0" or stream.tell() + length != size:
            raise ValueError(f"Invalid GLB payload: {path}")
    for view in doc["bufferViews"]:
        if view.get("byteOffset", 0) + view["byteLength"] > length:
            raise ValueError("Invalid buffer view")
    counts = [doc["accessors"][p["indices"]]["count"]
              for mesh in doc["meshes"] for p in mesh["primitives"]]
    if not counts or any(n <= 0 or n % 3 for n in counts):
        raise ValueError("Expected a triangle mesh")
    return sum(counts) // 3


def models(keys):
    """Keep the GLB separate from extra scenery used for the film."""
    from prepare import prep
    import geom
    for folder in ("models", "work", "work/portrait", "build"):
        Path(folder).mkdir(parents=True, exist_ok=True)
    counts = {}
    for key in keys:
        if key == "cast":
            import workshop
            geom.reset()
            workshop._study()
            geom.export(key)
        else:
            prep(key)
        geom.reset()
        path = Path("models", key + ".glb")
        counts[key] = validate_glb(path)
        print(f"{path}   {counts[key]:,} triangles", flush=True)
    return counts


def metal():
    if platform.system() != "Darwin":
        sys.exit("Metal rendering needs macOS. Try 'python3 tools/preview.py' instead.")
    for exe in ("clang++", "ffmpeg", "ffprobe"):
        if not shutil.which(exe):
            sys.exit(f"Missing {exe}. See the macOS setup in the README.")
    os.environ.pop("GAUDI_PAIR", None)
    os.environ.pop("BAKE_FOLIO", None)
    if shutil.disk_usage(ROOT).free < 2500 * 1024**2:
        sys.exit("Free at least 2.5 GiB for a render.")
    Path("work/portrait").mkdir(parents=True, exist_ok=True)
    subprocess.run(["bash", "src/build.sh"], check=True)


def main():
    os.chdir(ROOT)
    for var in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[var] = "1"
    parser = argparse.ArgumentParser(description=__doc__)
    verbs = parser.add_subparsers(dest="command", required=True)
    verbs.add_parser("list", help="print procedural scene names")
    model = verbs.add_parser("model", help="build models/NAME.glb")
    model.add_argument("scene", choices=[*SCENES, "all"])
    film = verbs.add_parser("render", help="render a movie on a Metal ray tracing Mac")
    film.add_argument("scene", choices=[*SCENES, "reel"])
    film.add_argument("--width", type=int, choices=(540, 1080), default=540)
    film.add_argument("--layout", choices=("portrait", "wide"), default="portrait")
    film.add_argument("--language", choices=("en", "zh"), default="en")
    film.add_argument("--samples", type=int, choices=range(1, 33), default=6, metavar="1..32")
    film.add_argument("--frames", type=int, help="limit the clip, useful for a smoke test")
    film.add_argument("--silent", action="store_true", help="omit the instrumental score")
    args = parser.parse_args()
    if args.command == "list":
        for name, label in SCENES.items():
            print(f"{name:8}  {label}")
    elif args.command == "model":
        models(SCENES if args.scene == "all" else [args.scene])
    else:
        if args.frames is not None and args.frames <= 0:
            parser.error("--frames must be positive")
        metal()
        keys = list(SCENES) if args.scene == "reel" else [args.scene]
        counts = models(keys)
        from release_render import render
        render(args, counts)


if __name__ == "__main__":
    main()
