"""Draw an orthographic plate directly from a procedural Gaudi model.

Run with Python 3.9+, NumPy and Pillow. The left half shows mesh topology,
the right half shows the baked-in material colours under a directional light.
No Metal device, local fonts, pre-generated models or network calls are needed.
"""

import argparse
import math
import os
import sys
from pathlib import Path

for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(key, "1")

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import geom
from school import schools
from studies import chains


# Each entry gives the builder, the caption and the camera angles in degrees.
SCENES = {
    "chains": (chains, "Catenary model", 18, -13),
    "schools": (schools, "Sagrada Família Schools", -26, 17),
}
WIDTH, HEIGHT = 1440, 960
INK = (29, 59, 74)
RED = (164, 55, 33)


def project(vertices, yaw, pitch):
    """Project into a right-handed camera frame, with screen Y pointing down."""
    yaw, pitch = math.radians(yaw), math.radians(pitch)
    c, s = math.cos(yaw), math.sin(yaw)
    up, side = math.sin(pitch), math.cos(pitch)
    axes = np.array([(c, 0, -s), (up*s, -side, up*c), (s*side, up, c*side)], 'f')
    points = np.einsum("ij,kj->ik", vertices[:, :3], axes)
    low, high = points.min(axis=0), points.max(axis=0)
    points -= (high + low) / 2
    scale = min((WIDTH - 200) / (high[0] - low[0]),
                (HEIGHT - 204) / (high[1] - low[1]))
    points *= scale
    points[:, :2] += (WIDTH / 2, HEIGHT / 2)
    return points


def batches(points, faces):
    """Stream triangle bounding boxes in bounded batches, even for huge faces."""
    a, b, c = (points[faces[:, i], :2] for i in range(3))
    low = np.ceil(np.minimum(np.minimum(a, b), c)).astype(np.int32)
    high = np.floor(np.maximum(np.maximum(a, b), c)).astype(np.int32)
    span = high - low + 1
    ends = np.cumsum(span[:, 0] * span[:, 1], dtype=np.int64)
    for start in range(0, int(ends[-1]), 96_000):
        index = np.arange(start, min(start + 96_000, int(ends[-1])))
        face = np.searchsorted(ends, index, side="right")
        # Count down to avoid indexing the previous end for face zero.
        y, x = np.divmod((ends[face] - index - 1).astype(np.int32), span[face, 0])
        yield face, low[face, 0] + x, low[face, 1] + y


def rasterize(points, faces, colours, paper):
    """Resolve visibility by depth and shade the closest triangle at each pixel."""
    a, b, c = (points[faces[:, i]] for i in range(3))
    b -= a
    c -= a
    normal = np.cross(b, c)
    det = normal[:, 2]
    valid = abs(det) > 1e-6
    inverse = np.divide(1., det, where=valid, out=np.zeros_like(det))
    light = geom.unit(np.array([-0.63, -0.82, 0.64], 'f'))
    diffuse = np.maximum(0., np.einsum("ij,j->i", geom.unit(normal), light) * np.sign(det))
    shade = 0.56 + 0.65 * diffuse
    # Barycentric coordinates times the three altitudes give the distance
    # to each edge in pixels, independent of the shape of the triangle.
    altitudes = [abs(det) / np.maximum(1e-6, np.hypot(e[:, 0], e[:, 1]))
                 for e in (b, c, c - b)]
    depth = np.full(HEIGHT * WIDTH, -np.inf, 'f')
    pixels = paper.reshape(-1, 3)
    split = WIDTH // 2
    for f, x, y in batches(points, faces):
        dx = x.astype('f') - a[f, 0]
        dy = y.astype('f') - a[f, 1]
        u = (dx*c[f, 1] - dy*c[f, 0]) * inverse[f]
        v = (dy*b[f, 0] - dx*b[f, 1]) * inverse[f]
        inside = valid[f] & (u >= 0.) & (v >= 0.) & (u + v <= 1.)
        f, x, y, u, v = (arr[inside] for arr in (f, x, y, u, v))
        z = a[f, 2] + u*b[f, 2] + v*c[f, 2]
        slot = y * WIDTH + x
        np.maximum.at(depth, slot, z)
        front = depth[slot] == z
        f, x, slot, u, v = (arr[front] for arr in (f, x, slot, u, v))
        edge = np.minimum(np.minimum(altitudes[0][f]*v, altitudes[1][f]*u),
                          altitudes[2][f]*(1-u-v))
        weight = np.clip(1.05 - edge, 0, 0.72)[:, None]
        clay = 255 * colours[f] * shade[f, None] + 7
        blueprint = (176 + 53 * shade[f, None]) * (1-weight) + weight*np.array(INK)
        rgb = np.where((x < split)[:, None], blueprint, clay)
        rgb[x == split] = RED
        pixels[slot] = np.clip(rgb, 0, 255)
    # Reinforce only depth discontinuities, not the seams between coplanar faces.
    depth = depth.reshape(HEIGHT, WIDTH)
    depth[~np.isfinite(depth)] = -1e5
    outline = (depth - np.roll(depth, 1, axis=1) > 14) | (depth - np.roll(depth, -1, axis=0) > 14)
    paper[outline] = paper[outline] * .52 + np.array(INK) * .48


def sheet(caption, count):
    """Lay down the measuring grid and register marks using only Pillow."""
    w, h = WIDTH, HEIGHT
    image = Image.new("RGB", (w, h), "#faf8f0")
    d = ImageDraw.Draw(image)
    for x in range(0, w, 40):
        d.line((x, 0, x, h), "#e4e4d9" if x % 200 == 120 else "#f0eee5")
    for y in range(0, h, 40):
        d.line((0, y, w, y), "#e4e4d9" if y % 200 == 80 else "#f0eee5")
    for x in (60, w - 60):
        for y in (60, h - 60):
            d.line((x-13, y, x+13, y), INK, 2)
            d.line((x, y-13, x, y+13), INK, 2)
    for i in range(0, h, 13):
        d.line((w//2, i, w//2, i+6), RED)
    for x in range(0, 360, 2):
        d.arc((320, 80, 1120, 880), x, x+1, "#c4c6bc")
    try:
        font = ImageFont.load_default(size=23)
    except TypeError:  # Pillow < 10.1
        font = ImageFont.load_default()
    d.text((92, 46), caption, font=font, fill=RED)
    size_label = f"{count:,} triangles"
    d.text((w-92-d.textlength(size_label, font), 46), size_label, font=font, fill=INK)
    d.text((92, h-74), "Mesh", font=font, fill=INK)
    d.text((w-92-d.textlength("Material", font), h-74), "Material", font=font, fill=INK)
    return np.array(image)


def render(scene):
    """Build geometry in memory and return a PIL image without exporting GLB."""
    build, caption, yaw, pitch = SCENES[scene]
    geom.reset()
    try:
        build()
        vertices = np.concatenate(geom.V)
        faces = np.concatenate(geom.F)
    finally:
        geom.reset()
    points = project(vertices, yaw, pitch)
    colours = vertices[faces[:, 0], 6:9]
    del vertices
    paper = sheet(caption, len(faces))
    rasterize(points, faces, colours, paper)
    return Image.fromarray(paper)


def main():
    parser = argparse.ArgumentParser(description="Render a procedural Gaudi study on the CPU.")
    parser.add_argument("--scene", choices=SCENES, default="chains", help="Model to draw (default: chains)")
    parser.add_argument("--output", type=Path, default=Path("build/preview.png"), help="Output PNG file")
    args = parser.parse_args()
    image = render(args.scene)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    image.save(args.output, format="PNG")
    print(f"{args.scene} / {WIDTH} x {HEIGHT} / {args.output}")


if __name__ == "__main__":
    main()
