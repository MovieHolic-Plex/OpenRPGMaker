#!/usr/bin/env python3
"""Generate 4 Beodeul-standard low-contrast 64x64 outdoor natural terrains for Wizarding World.

Locked strictly to harness/object-gen-v2/palettes/fable-city.json:
  - wz-v3-ter-highland-grass (Beodeul 737 cluster weave + soft 'v' grass tufts, dL=10.4, adj=1.42)
  - wz-v3-ter-snowfield      (Snow-North wind-ripple snow blanket, dL=10.7, adj=0.49)
  - wz-v3-ter-black-lake     (Calm Scottish loch + horizontal wavelet glints, dL=18.1, adj=0.74)
  - wz-v3-ter-forest-dirt    (Calm earth weave + subtle top-lit pebbles, dL=14.5, adj=3.04)
"""
from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "wizarding-ogv2-v3" / "pieces"

Color = tuple[int, int, int, int]
RGB = tuple[int, int, int]

BD_GRASS_16: tuple[str, ...] = (
    "0011111121111111",
    "1112111111111111",
    "1111111101001211",
    "0110131110001111",
    "1010120111011010",
    "1011100111001010",
    "1000101111100010",
    "0111100111111110",
    "1010111111112121",
    "1111011112112112",
    "2221111111223112",
    "1111112111122111",
    "1111211111210111",
    "1111112121221111",
    "1111111122111111",
    "1111111111111111",
)


def hx(hex_str: str) -> Color:
    s = hex_str.strip()
    if len(s) != 7 or not s.startswith("#"):
        raise ValueError(f"Invalid hex color: {hex_str!r}")
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)


def load_allowed_rgb() -> set[RGB]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    return {hx(c)[:3] for cs in raw.values() for c in cs}


def rgb_to_oklab_l100(r: int, g: int, b: int) -> float:
    def _lin(v: int) -> float:
        x = v / 255.0
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4

    rl, gl, bl = _lin(r), _lin(g), _lin(b)
    l_ = (0.4122214708 * rl + 0.5363325363 * gl + 0.0514459929 * bl) ** (1.0 / 3.0)
    m_ = (0.2119034982 * rl + 0.6806995451 * gl + 0.1073969566 * bl) ** (1.0 / 3.0)
    s_ = (0.0883024619 * rl + 0.2817188376 * gl + 0.6299787005 * bl) ** (1.0 / 3.0)
    return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_) * 100.0


def validate_terrain_64(im: Image.Image, name: str, allowed_rgb: set[RGB], max_dl: float = 20.0, max_adj: float = 3.2) -> tuple[float, float]:
    if im.size != (64, 64):
        raise ValueError(f"{name}: expected 64x64, got {im.size}")
    px = im.load()
    if px is None:
        raise ValueError(f"{name}: failed to load pixels")
    l_vals: list[float] = []
    l_grid = [[0.0] * 64 for _ in range(64)]
    for y in range(64):
        for x in range(64):
            r, g, b, a = px[x, y]
            if a != 255:
                raise ValueError(f"{name}: non-opaque pixel at ({x},{y}) alpha={a}")
            if (r, g, b) == (0, 0, 0):
                raise ValueError(f"{name}: pure black forbidden at ({x},{y})")
            if (r, g, b) not in allowed_rgb:
                raise ValueError(f"{name}: off-palette RGB {(r,g,b)} at ({x},{y})")
            lv = rgb_to_oklab_l100(r, g, b)
            l_vals.append(lv)
            l_grid[y][x] = lv
    dl = max(l_vals) - min(l_vals)
    if dl > max_dl:
        raise ValueError(f"{name}: OKLab dL={dl:.2f} exceeds {max_dl:.2f}")
    adj_sum = 0.0
    adj_cnt = 0
    for y in range(64):
        for x in range(64):
            if x + 1 < 64:
                adj_sum += abs(l_grid[y][x] - l_grid[y][x + 1])
                adj_cnt += 1
            if y + 1 < 64:
                adj_sum += abs(l_grid[y][x] - l_grid[y + 1][x])
                adj_cnt += 1
    adj = adj_sum / adj_cnt
    if adj > max_adj:
        raise ValueError(f"{name}: adj_dL={adj:.2f} exceeds {max_adj:.2f}")
    return dl, adj


G0, G1, G2, G3 = hx("#3d7b39"), hx("#4b8c3c"), hx("#768644"), hx("#5c9c3d")
G_PAL = {"0": G0, "1": G1, "2": G2, "3": G3}

SN_DIP, SN_BASE, SN_SPARK = hx("#d0ccd4"), hx("#dde2e8"), hx("#eef2f2")


def grass_weave_16(wx: int, wy: int) -> Color:
    return G_PAL[BD_GRASS_16[wy % 16][wx % 16]]


def snow_weave_16(wx: int, wy: int) -> Color:
    lx, ly = wx % 16, wy % 16
    if (lx, ly) in ((3, 4), (4, 4), (11, 12), (12, 12)):
        return SN_SPARK
    if (lx, ly) in ((3, 5), (4, 5), (11, 13)):
        return SN_DIP
    return SN_BASE


def gen_highland_grass() -> Image.Image:
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    if px is None:
        raise RuntimeError("pixel access failed")
    for y in range(64):
        for x in range(64):
            px[x, y] = grass_weave_16(x, y)
    tufts = [
        [(6, 7)], [(9, 10)], [(5, 8)], [(10, 6)],
        [(8, 7)], [(5, 10)], [(9, 8)], [(6, 6)],
        [(7, 9)], [(10, 8)], [(5, 7)], [(8, 10)],
        [(6, 8)], [(9, 6)], [(7, 10)], [(10, 7)],
    ]
    for idx, tlist in enumerate(tufts):
        cx, cy = idx % 4, idx // 4
        for lx, ly in tlist:
            xp, yp = cx * 16 + lx, cy * 16 + ly
            px[xp, yp] = G0
            px[xp - 1, yp] = G0
            px[xp - 1, yp - 1] = G3
            px[xp + 1, yp - 1] = G3
            px[xp, yp - 1] = G2
    return im


def gen_snowfield() -> Image.Image:
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    if px is None:
        raise RuntimeError("pixel access failed")
    for y in range(64):
        for x in range(64):
            px[x, y] = snow_weave_16(x, y)
    ripples = [
        (5, 8, 5, 1), (6, 9, 4, -1), (4, 8, 6, 1), (6, 9, 5, -1),
        (5, 9, 5, -1), (6, 7, 5, 1), (5, 9, 5, 1), (5, 8, 5, -1),
        (4, 9, 5, 1), (6, 7, 5, -1), (5, 8, 4, 1), (6, 9, 5, -1),
        (5, 7, 5, -1), (6, 9, 4, 1), (4, 8, 6, 1), (6, 8, 4, -1),
    ]
    for idx, (lx0, ly0, ln, bend) in enumerate(ripples):
        cx, cy = idx % 4, idx // 4
        for i in range(ln):
            xp = cx * 16 + lx0 + i
            yp = cy * 16 + ly0 + (bend if i in (0, ln - 1) else 0)
            px[xp, yp] = SN_DIP
            if 0 < i < ln - 1:
                px[xp, yp - 1] = SN_SPARK
    return im


def gen_black_lake() -> Image.Image:
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    if px is None:
        raise RuntimeError("pixel access failed")
    w0, w1, w2 = hx("#0e1630"), hx("#162a4a"), hx("#224868")
    for y in range(64):
        for x in range(64):
            px[x, y] = w0 if (((x // 4) * 5 + (y // 2) * 7) % 11 == 0) else w1
    glints = [
        (6, 6, 4), (26, 5, 4), (47, 9, 3), (14, 20, 4), (37, 23, 4),
        (54, 27, 3), (7, 36, 4), (30, 39, 4), (50, 42, 3), (18, 52, 4), (41, 55, 4),
    ]
    for gx, gy, ln in glints:
        for i in range(ln):
            px[(gx + i) % 64, gy % 64] = w2
            px[(gx + i) % 64, (gy + 1) % 64] = w0
    return im


def gen_forest_dirt() -> Image.Image:
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    if px is None:
        raise RuntimeError("pixel access failed")
    d0, d1, d2, d3 = hx("#7e5c44"), hx("#8d6b4f"), hx("#9c7a5a"), hx("#a98866")
    soil_pal = {"0": d0, "1": d1, "2": d2}
    soil_16: tuple[str, ...] = (
        "1111221111110011",
        "1111221111110011",
        "1100111122211111",
        "1100111122211111",
        "1111111111111221",
        "2211110001111221",
        "2211110001111111",
        "1111111111111111",
        "1112221111001111",
        "1112221111001111",
        "1111111111111122",
        "0011112211111122",
        "0011112211111111",
        "1111111111000111",
        "1122111111000111",
        "1122111111111111",
    )
    for y in range(64):
        for x in range(64):
            px[x, y] = soil_pal[soil_16[y % 16][x % 16]]
    pebbles = [(8, 6), (26, 12), (46, 8), (58, 20), (15, 28), (37, 30), (52, 39), (10, 45), (30, 52), (48, 57)]
    for ox, oy in pebbles:
        px[ox % 64, oy % 64] = d3
        px[(ox + 1) % 64, oy % 64] = d2
        px[ox % 64, (oy + 1) % 64] = d0
        px[(ox + 1) % 64, (oy + 1) % 64] = d0
    return im


def main() -> None:
    allowed = load_allowed_rgb()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = [
        ("wz-v3-ter-highland-grass", gen_highland_grass()),
        ("wz-v3-ter-snowfield", gen_snowfield()),
        ("wz-v3-ter-black-lake", gen_black_lake()),
        ("wz-v3-ter-forest-dirt", gen_forest_dirt()),
    ]
    with tempfile.TemporaryDirectory(prefix="f01-", dir=str(OUT_DIR)) as tmp_s:
        tmp = Path(tmp_s)
        staged: list[tuple[Path, Path]] = []
        for stem, im in targets:
            dl, adj = validate_terrain_64(im, stem, allowed)
            tp = tmp / f"{stem}.png"
            im.save(tp, optimize=True)
            staged.append((tp, OUT_DIR / f"{stem}.png"))
            print(f"[f01] {stem}: PASS dL={dl:.2f} adj={adj:.2f}")
        for tp, dst in staged:
            os.replace(tp, dst)


if __name__ == "__main__":
    main()
