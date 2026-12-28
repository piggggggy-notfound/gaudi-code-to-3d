# Gaudí · Code to 3D

[中文说明](README.zh-CN.md) · [Scene index](#nine-studies) · [Credits and reuse](NOTICE.md)

Turn a hanging chain upside down and its curve becomes an arch. In this open edition of *Spain Needs Gaudí*, you can change the curve, inspect the mesh and follow it into a rendered shot.

![Three studies side by side. Timber arches, a turning catenary and a brick roof appear above their cutaway models and the code that builds them.](docs/process.gif)

**Nine Python models. A WebGL viewer. A 25-second film with an original score.** Each portrait shot pairs the finished view with a second 3D camera and three lines read from the source. The original one-minute film featured 16 works. This edition runs entirely from the included code, with no DCC application, API keys or paid generation.

[English film · MP4](https://github.com/piggggggy-notfound/gaudi-code-to-3d/releases/download/v1.1.0/reel-portrait-en.mp4) · [Chinese film · MP4](https://github.com/piggggggy-notfound/gaudi-code-to-3d/releases/download/v1.1.0/reel-portrait-zh.mp4) · [Full score · MP3](audio/gaudi-score.mp3) · [Lossless score · WAV](https://github.com/piggggggy-notfound/gaudi-code-to-3d/releases/download/v1.1.0/gaudi-score.wav)

## Music

The 96-second instrumental was generated with OpenAI Sound for *Spain Needs Gaudí*. The reel uses the final 25 seconds. Individual shots start at their corresponding place in the reel. The [audio pass](src/score.py) trims at 2,000 samples per frame, fades the edges and copies the video stream unchanged. Use `--silent` to export just the picture.

The viewer has a player for the full score. It starts paused and keeps playing across model changes once you press play. The GIF above is a silent preview.

## First render

Use Python 3.9 or newer. These commands work in a macOS or Linux shell. On Windows, activate the environment with `.venv\Scripts\Activate.ps1` in PowerShell and use `python` for `python3`.

```sh
git clone https://github.com/piggggggy-notfound/gaudi-code-to-3d.git
cd gaudi-code-to-3d
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 tools/preview.py --scene schools
```

Open `build/preview.png`. The left half reveals the triangles. The right half uses the material colours. The CPU preview supports [schools](docs/schools.png) and [chains](docs/chains.png).

![Generated mesh and shaded view of the undulating brick roof at the Sagrada Família Schools](docs/schools.png)

## Nine studies

```sh
python3 gaudi.py list
python3 gaudi.py model chains
python3 gaudi.py model all
```

Each command builds the requested GLBs in `models/` and the renderer’s geometry in `work/`. Both are local build directories. Keep personal files elsewhere.

| CLI name | Subject | Source |
| --- | --- | --- |
| lamp | Six lights on the Plaça Reial lamp | [early.py](src/early.py) |
| wood | Thirteen timber arches in Mataró | [early.py](src/early.py) |
| teresa | The Teresian College corridor | [early.py](src/early.py) |
| museum | Weighted cords in a mirrored room | [funicular.py](src/funicular.py) |
| chains | Turning a hanging chain into an arch | [studies.py](src/studies.py) |
| cast | A plaster study for Colònia Güell | [workshop.py](src/workshop.py) |
| bench | Park Güell’s winding mosaic bench | [studies.py](src/studies.py) |
| schools | A roof with opposing slopes | [school.py](src/school.py) |
| nave | Branching columns and star vaults | [nave.py](src/nave.py) |

## Inspect the models in a browser

Generate `chains` or `all` first. With Node.js 20+ and npm, run the following from the repository root.

```sh
npm ci
npm run build
python3 -m http.server --bind 127.0.0.1 8000
```

Open [the viewer](http://127.0.0.1:8000/) in a WebGL 2 browser. Drag to orbit, change the sun angle, switch on wireframe or download the selected GLB. Deep links use [a scene name](http://127.0.0.1:8000/?model=schools). To see edits, rebuild that model and reload the page.

## Render the film on macOS

The two ray-traced passes require a Mac with Metal ray tracing, Xcode Command Line Tools, FFmpeg with libx264, ffprobe and at least 2.5 GiB free. The captions use the system fonts Courier, Menlo and Songti. Run these commands in the same Python environment.

```sh
python3 -m pip install -r requirements-metal.txt
python3 gaudi.py render chains --frames 12 --samples 2
python3 gaudi.py render reel --width 540 --samples 4
python3 gaudi.py render schools --layout wide --language zh --width 1080
```

The reel is written to `build/reel-portrait-en.mp4` at 540 × 960, 24 fps, 600 frames. The wide example produces `build/schools-wide-zh.mp4` at 1080 × 540. Render commands regenerate their models. Increase `--samples` to reduce noise. The portrait layout adds the cutaway and code panel. Sound is enabled by default for both layouts and languages.

## Make a change

Start with the roof function in [school.py](src/school.py). Regenerate the CPU plate, then export the model and turn it in the viewer. [geom.py](src/geom.py) writes the geometry and [surfaces.py](src/surfaces.py) generates material textures. [light.metal](src/light.metal) renders the film. [portrait.metal](src/portrait.metal) reveals the construction beneath it.

If you move code, update the one-based excerpts in [portrait_lines.py](src/portrait_lines.py). Run `python3 -m unittest discover -s tests -v` from the project root. Camera tests run when OpenCV is installed.

[MIT](LICENSE) · Independent architectural interpretations. See [credits and licensing scope](NOTICE.md) before redistributing a build.
