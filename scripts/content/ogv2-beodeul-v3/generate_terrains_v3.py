#!/usr/bin/env python3
"""OGv2 Beodeul City v3 — 8-Frame Natural Waters (4x8f), Grasses (7), & Fantasy/Natural Grounds (10).

Generates 49 full-bleed toroidal-seamless 64x64 (`4x4` 16-cell) PNG pieces in
`tiledata/beodeul-ogv2-v3/pieces/`, strictly locked to `harness/object-gen-v2/palettes/fable-city.json`
(`pv=0, av=0, #000000=0`) with calm OKLab lightness spans and zero 16px grid harmonics.
Includes elven_journey (`푸른 달맞이꽃 꽃밭`, `하얀 꽃밭`, `엘프 백대리석`, `북부 만년설`, `마족 독기땅`)
and monster_hunter (`불탄 전장땅`, `늪지 물`, `마른 풀밭`, `진흙 땅`) core biome terrains.
"""
from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "beodeul-ogv2-v3" / "pieces"

TAU = 2.0 * math.pi
RGB = tuple[int, int, int]
RGBA = tuple[int, int, int, int]
WATER_FRAMES = 8


def _load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


RAMPS = _load_ramps(PALETTE_PATH)


def c(name: str, idx: int) -> RGBA:
    return RAMPS[name][idx]


def srgb_to_oklab_l(rgb: RGB) -> float:
    def lin(ch: int) -> float:
        v = ch / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    lr, lg, lb = lin(rgb[0]), lin(rgb[1]), lin(rgb[2])
    l_ = math.cbrt(0.4122214708 * lr + 0.5363325363 * lg + 0.0514459929 * lb)
    m_ = math.cbrt(0.2119034982 * lr + 0.6806995451 * lg + 0.1073969566 * lb)
    s_ = math.cbrt(0.0883024619 * lr + 0.2817188376 * lg + 0.6299787005 * lb)
    return 100.0 * (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_)


def h32(x: int, y: int, s: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + s * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def _mode64(x: int, y: int, kx: int, ky: int, phase: float) -> float:
    if (kx != 0 and kx % 4 == 0) or (ky != 0 and ky % 4 == 0):
        raise ValueError(f"Forbidden 16px harmonic ({kx}, {ky})")
    return math.sin(TAU * (kx * x + ky * y) / 64.0 + phase)


def _brush_grain(w: int, h: int, seed: int, rx: int = 2, ry: int = 1) -> list[list[float]]:
    raw = [[(h32(x, y, seed) / 2147483647.5) - 1.0 for x in range(w)] for y in range(h)]
    horiz = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            acc = 0.0
            wsum = 0.0
            for dx in range(-rx, rx + 1):
                wt = float(rx + 1 - abs(dx))
                acc += wt * raw[y][(x + dx) % w]
                wsum += wt
            horiz[y][x] = acc / wsum
    out = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            acc = 0.0
            wsum = 0.0
            for dy in range(-ry, ry + 1):
                wt = float(ry + 1 - abs(dy))
                acc += wt * horiz[(y + dy) % h][x]
                wsum += wt
            out[y][x] = acc / wsum
    return out


def _stamp_wrap(px, w: int, h: int, cx: int, cy: int, pts: list[tuple[int, int, RGBA]]) -> None:
    for dx, dy, col in pts:
        px[(cx + dx) % w, (cy + dy) % h] = col


def _stamp_ripple_ring(px, cx: int, cy: int, age: int, hi: RGBA, mid: RGBA) -> None:
    """8-frame expanding elliptical water ring (age 0..4 active, 5..7 calm)."""
    if age == 0:
        _stamp_wrap(px, 64, 64, cx, cy, [(0, 0, hi), (1, 0, mid)])
    elif age == 1:
        _stamp_wrap(px, 64, 64, cx, cy, [(-1, 0, hi), (1, 0, hi), (0, -1, mid), (0, 1, mid)])
    elif age == 2:
        _stamp_wrap(px, 64, 64, cx, cy, [
            (-2, 0, hi), (2, 0, hi), (-1, -1, mid), (0, -1, hi), (1, -1, mid),
            (-1, 1, mid), (0, 1, hi), (1, 1, mid),
        ])
    elif age == 3:
        _stamp_wrap(px, 64, 64, cx, cy, [
            (-3, 0, mid), (3, 0, mid), (-2, -1, mid), (2, -1, mid),
            (-1, -1, hi), (1, -1, hi), (-1, 1, hi), (1, 1, hi),
        ])
    elif age == 4:
        _stamp_wrap(px, 64, 64, cx, cy, [(-3, 0, mid), (3, 0, mid), (0, -2, mid), (0, 2, mid)])


# ==============================================================================
# GROUP 1 — 4 ANIMATED CORE WATER TERRAINS (8 frames x 64x64 each @ 8fps)
# ==============================================================================

def make_wat_clear_brook(frame: int) -> Image.Image:
    """1. bd-v3-wat-clear-brook: 8-frame shallow aqua brook with 1px smooth drift & expanding rings."""
    w0 = c("glass", 3)   # deep aqua trough
    w1 = c("blue", 3)    # cool stream body
    w2 = c("teal", 3)    # clear turquoise mid
    w3 = c("glass", 4)   # sky reflection
    w4 = c("blue", 4)    # sunlit ripple crest
    phi = TAU * (frame / 8.0)
    grain = _brush_grain(64, 64, 3101, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), w2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            sw1 = _mode64(x, y, 1, 2, 0.4 + phi)
            sw2 = _mode64(x, y, 2, -1, 1.7 - phi)
            sw3 = _mode64(x, y, 3, 2, 2.5 + phi)
            v = 0.44 * sw1 + 0.34 * sw2 + 0.22 * sw3 + 0.28 * grain[y][x]
            if v < -0.42:
                px[x, y] = w0
            elif v < -0.08:
                px[x, y] = w1
            elif v < 0.28:
                px[x, y] = w2
            elif v < 0.58:
                px[x, y] = w3
            else:
                px[x, y] = w4
    ribbons = [
        (5, 6), (23, 11), (41, 4), (56, 14),
        (12, 21), (31, 26), (49, 19), (3, 29),
        (18, 37), (37, 43), (53, 35), (8, 46),
        (26, 52), (45, 58), (60, 50), (14, 61),
    ]
    for idx, (rx, ry) in enumerate(ribbons):
        bob_y = 1 if ((frame + idx) % 8 in (3, 4)) else 0
        cx = (rx + frame) % 64  # smooth 1px/frame flow!
        cy = (ry + bob_y) % 64
        _stamp_wrap(px, 64, 64, cx, cy, [
            (0, 0, w4), (1, 0, w4), (2, 0, w3), (3, 0, w3),
            (1, 1, w0), (2, 1, w1),
        ])
    rings = [(16, 14, 0), (46, 30, 3), (28, 49, 5), (54, 10, 6)]
    for rcx, rcy, off in rings:
        _stamp_ripple_ring(px, rcx, rcy, (frame + off) % 8, w4, w3)
    return im


def make_wat_deep_sea(frame: int) -> Image.Image:
    """2. bd-v3-wat-deep-sea: 8-frame cobalt-sapphire sea with smooth rolling swells & whitecap glints."""
    s0 = c("blue", 1)
    s1 = c("navy", 2)
    s2 = c("navy", 3)
    s3 = c("blue", 2)
    s4 = c("glass", 3)
    s5 = c("blue", 3)
    phi = TAU * (frame / 8.0)
    grain = _brush_grain(64, 64, 3203, rx=4, ry=1)
    im = Image.new("RGBA", (64, 64), s2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            und = y + 2.2 * math.sin(TAU * x / 64.0 + 0.5) + 1.1 * math.sin(TAU * (2 * x) / 64.0 - 0.8)
            w1 = math.sin(TAU * (3.0 * und) / 64.0 + phi)
            w2 = math.sin(TAU * (5.0 * y + x) / 64.0 - phi + 1.4)
            v = 0.42 * w1 + 0.24 * w2 + 0.48 * grain[y][x]
            if v < -0.36:
                px[x, y] = s0
            elif v < -0.10:
                px[x, y] = s1
            elif v < 0.16:
                px[x, y] = s2
            elif v < 0.42:
                px[x, y] = s3
            elif v < 0.65:
                px[x, y] = s4
            else:
                px[x, y] = s5
    crests = [
        (6, 7), (29, 5), (48, 11), (15, 18),
        (37, 22), (55, 26), (8, 33), (28, 38),
        (49, 43), (18, 50), (39, 55), (58, 60),
    ]
    for idx, (rx0, ry0) in enumerate(crests):
        cx = (rx0 + frame) % 64
        cy = (ry0 + (1 if (frame + idx) % 8 in (2, 3, 4) else 0)) % 64
        glint = s5 if (frame + idx * 3) % 8 in (0, 1, 2) else s4
        _stamp_wrap(px, 64, 64, cx, cy, [
            (0, 0, s4), (1, 0, glint), (2, 0, glint), (3, 0, s4), (4, 0, s3),
            (1, 1, s0), (2, 1, s0), (3, 1, s1),
        ])
    return im


def make_wat_jade_pond(frame: int) -> Image.Image:
    """3. bd-v3-wat-jade-pond: 8-frame tranquil emerald-jade sanctuary pond with concentric water rings."""
    j0 = c("teal", 1)
    j1 = c("midori", 2)
    j2 = c("midori", 3)
    j3 = c("teal", 2)
    j4 = c("midori", 4)
    j5 = c("teal", 3)
    phi = TAU * (frame / 8.0)
    grain = _brush_grain(64, 64, 3307, rx=3, ry=2)
    im = Image.new("RGBA", (64, 64), j2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            w1 = _mode64(x, y, 1, 2, 1.1 + phi)
            w2 = _mode64(x, y, -2, 1, 2.4 - phi)
            w3 = _mode64(x, y, 2, 3, 0.5 + phi)
            v = 0.45 * w1 + 0.35 * w2 + 0.20 * w3 + 0.26 * grain[y][x]
            if v < -0.38:
                px[x, y] = j0
            elif v < -0.10:
                px[x, y] = j1
            elif v < 0.22:
                px[x, y] = j2
            elif v < 0.54:
                px[x, y] = j3
            else:
                px[x, y] = j4
    rings = [(12, 12, 0), (42, 18, 2), (24, 38, 4), (52, 48, 6), (14, 56, 5)]
    for rcx, rcy, off in rings:
        _stamp_ripple_ring(px, rcx, rcy, (frame + off) % 8, j5, j4)
    glints = [(26, 9), (56, 29), (8, 32), (36, 54)]
    for idx, (gx, gy) in enumerate(glints):
        ph = (frame + idx * 2) % 8
        dx = 1 if ph in (2, 3, 4, 5) else 0
        hi = j5 if ph in (1, 2) else j4
        _stamp_wrap(px, 64, 64, (gx + dx) % 64, gy, [(0, 0, hi), (1, 0, j4), (1, 1, j0)])
    return im


def make_wat_marsh_bog(frame: int) -> Image.Image:
    """4. bd-v3-wat-marsh-bog: 8-frame Crookback/wetland murky peat water with duckweed & slow swamp bubbles."""
    m0 = c("moss", 0)
    m1 = c("foliage", 1)
    m2 = c("midori", 1)
    m3 = c("moss", 1)
    m4 = c("midori", 2)
    m5 = c("moss", 2)
    m6 = c("midori", 3)
    phi = TAU * (frame / 8.0)
    grain = _brush_grain(64, 64, 3409, rx=2, ry=2)
    im = Image.new("RGBA", (64, 64), m2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            w1 = _mode64(x, y, 1, 1, 0.3 + phi)
            w2 = _mode64(x, y, 2, -3, 1.8 - phi)
            w3 = _mode64(x, y, -3, 1, 2.9 + phi)
            v = 0.46 * w1 + 0.34 * w2 + 0.20 * w3 + 0.32 * grain[y][x]
            if v < -0.40:
                px[x, y] = m0
            elif v < -0.14:
                px[x, y] = m1
            elif v < 0.16:
                px[x, y] = m2
            elif v < 0.46:
                px[x, y] = m3
            else:
                px[x, y] = m4
    duckweed = [
        (8, 9), (27, 6), (48, 14), (15, 23),
        (37, 21), (57, 28), (6, 39), (24, 42),
        (45, 38), (12, 53), (33, 57), (54, 52),
    ]
    for idx, (dx0, dy0) in enumerate(duckweed):
        shift = 1 if ((frame + idx) % 8 in (2, 3, 4, 5)) else 0
        cx = (dx0 + shift) % 64
        _stamp_wrap(px, 64, 64, cx, dy0, [
            (0, 0, m5), (1, 0, m5), (2, 0, m3),
            (1, 1, m5), (2, 1, m0),
        ])
    bubbles = [(19, 14, 0), (42, 31, 3), (28, 49, 5), (58, 17, 6)]
    for bx, by, boff in bubbles:
        age = (frame + boff) % 8
        if age == 1:
            _stamp_wrap(px, 64, 64, bx, by, [(0, 0, m5)])
        elif age == 2:
            _stamp_wrap(px, 64, 64, bx, by, [(0, 0, m6), (1, 0, m5), (0, 1, m0)])
        elif age == 3:
            _stamp_wrap(px, 64, 64, bx, by, [(-1, 0, m4), (1, 0, m4), (0, -1, m4), (0, 1, m4)])
    return im


# ==============================================================================
# GROUP 2 — 7 NATURAL & FANTASY GRASS TERRAINS (64x64 seamless)
# ==============================================================================

def make_grs_clover() -> Image.Image:
    """5. bd-v3-grs-clover: Warm olive-emerald clover carpet with cream/buttercup/pink blossoms."""
    g0 = c("lawn", 2)
    g1 = c("lawn", 3)
    g2 = c("moss", 3)
    g3 = c("lawn", 4)
    fl_w = c("cream", 3)
    fl_y = c("straw", 3)
    fl_p = c("pink", 3)
    grain = _brush_grain(64, 64, 4101, rx=2, ry=2)
    im = Image.new("RGBA", (64, 64), g1)
    px = im.load()
    for y in range(64):
        for x in range(64):
            sw = 0.50 * _mode64(x, y, 1, 2, 0.6) + 0.32 * _mode64(x, y, -2, 3, 1.9) + 0.18 * _mode64(x, y, 3, 1, 2.7)
            v = 0.55 * sw + 0.45 * grain[y][x]
            if v < -0.28:
                px[x, y] = g0
            elif v < 0.06:
                px[x, y] = g1
            elif v < 0.38:
                px[x, y] = g2
            else:
                px[x, y] = g3
    trefoils = [
        (4, 5), (13, 11), (22, 6), (30, 13), (39, 7), (49, 12), (58, 5),
        (7, 20), (18, 25), (27, 19), (36, 27), (45, 21), (55, 26), (62, 18),
        (5, 35), (15, 41), (24, 34), (33, 43), (43, 37), (52, 42), (60, 33),
        (9, 50), (19, 57), (29, 51), (38, 59), (47, 52), (56, 58), (2, 61),
    ]
    for tx, ty in trefoils:
        _stamp_wrap(px, 64, 64, tx, ty, [(0, -1, g3), (-1, 0, g2), (1, 0, g2), (0, 0, g0), (0, 1, g1)])
    blossoms = [
        (8, 7, fl_w), (19, 13, fl_y), (31, 6, fl_p), (44, 14, fl_w), (57, 9, fl_y),
        (6, 23, fl_p), (16, 29, fl_w), (28, 22, fl_y), (41, 28, fl_w), (53, 21, fl_p),
        (10, 39, fl_y), (22, 44, fl_w), (35, 37, fl_p), (48, 45, fl_w), (60, 39, fl_y),
        (7, 55, fl_w), (21, 59, fl_p), (34, 53, fl_w), (46, 60, fl_y), (58, 54, fl_w),
    ]
    for bx, by, fcol in blossoms:
        _stamp_wrap(px, 64, 64, bx, by, [(0, 0, fcol), (1, 0, fcol), (0, 1, g0), (1, 1, g2)])
    return im


def make_grs_tall() -> Image.Image:
    """6. bd-v3-grs-tall: Lush knee-high layered vertical grass blades."""
    t0 = c("lawn", 1)
    t1 = c("green", 2)
    t2 = c("lawn", 2)
    t3 = c("foliage", 4)
    t4 = c("lawn", 4)
    grain = _brush_grain(64, 64, 4203, rx=1, ry=2)
    im = Image.new("RGBA", (64, 64), t2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            sw = 0.48 * _mode64(x, y, 2, 1, 0.9) + 0.32 * _mode64(x, y, -1, 3, 2.1) + 0.20 * _mode64(x, y, 3, -2, 1.3)
            v = 0.52 * sw + 0.48 * grain[y][x]
            if v < -0.32:
                px[x, y] = t0
            elif v < -0.06:
                px[x, y] = t1
            elif v < 0.22:
                px[x, y] = t2
            elif v < 0.46:
                px[x, y] = t3
            else:
                px[x, y] = t4
    for row in range(16):
        by = row * 4 + 2
        ox = (row * 7 + 3) % 8
        for col in range(8):
            bx = (col * 8 + ox + (h32(col, row, 4211) % 3) - 1) % 64
            lean = 1 if (h32(col, row, 4219) & 1) else -1
            _stamp_wrap(px, 64, 64, bx, by, [
                (0, 1, t0), (1, 1, t0),
                (0, 0, t2), (1, 0, t3), (-1, 0, t1),
                (lean, -1, t4), (0, -1, t3),
                (lean, -2, t4),
            ])
    return im


def make_grs_moss() -> Image.Image:
    """7. bd-v3-grs-moss: Velvety shaded woodland emerald-moss cushions."""
    m0 = c("midori", 2)
    m1 = c("foliage", 3)
    m2 = c("midori", 3)
    m3 = c("green", 2)
    m4 = c("midori", 4)
    grain = _brush_grain(64, 64, 4307, rx=3, ry=2)
    im = Image.new("RGBA", (64, 64), m2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            c1 = _mode64(x, y, 2, 2, 0.5)
            c2 = _mode64(x, y, -3, 1, 1.8)
            c3 = _mode64(x, y, 1, -3, 2.6)
            v = 0.46 * c1 + 0.34 * c2 + 0.20 * c3 + 0.32 * grain[y][x]
            if v < -0.36:
                px[x, y] = m0
            elif v < -0.10:
                px[x, y] = m1
            elif v < 0.16:
                px[x, y] = m2
            elif v < 0.42:
                px[x, y] = m3
            else:
                px[x, y] = m4
    cushions = [
        (6, 6), (21, 9), (38, 5), (53, 11),
        (12, 21), (29, 24), (46, 19), (60, 26),
        (8, 38), (24, 35), (41, 41), (56, 37),
        (15, 53), (33, 56), (49, 51), (3, 59),
    ]
    for cx, cy in cushions:
        _stamp_wrap(px, 64, 64, cx, cy, [
            (0, -1, m4), (1, -1, m4),
            (-1, 0, m3), (0, 0, m4), (1, 0, m3), (2, 0, m2),
            (-1, 1, m0), (0, 1, m0), (1, 1, m1),
        ])
    return im


def make_grs_dry() -> Image.Image:
    """8. bd-v3-grs-dry: Autumn / monster_hunter mireland golden-olive dry steppe grass."""
    d0 = c("straw", 2)
    d1 = c("moss", 3)
    d2 = c("straw", 3)
    d3 = c("cream", 2)
    d4 = c("moss", 4)
    grain = _brush_grain(64, 64, 4409, rx=2, ry=1)
    im = Image.new("RGBA", (64, 64), d1)
    px = im.load()
    for y in range(64):
        for x in range(64):
            sw = 0.46 * _mode64(x, y, 1, 2, 1.2) + 0.34 * _mode64(x, y, 2, -1, 0.4) + 0.20 * _mode64(x, y, 3, 3, 2.2)
            v = 0.50 * sw + 0.50 * grain[y][x]
            if v < -0.26:
                px[x, y] = d0
            elif v < 0.08:
                px[x, y] = d1
            elif v < 0.34:
                px[x, y] = d2
            elif v < 0.54:
                px[x, y] = d3
            else:
                px[x, y] = d4
    for row in range(8):
        by = row * 8 + 4
        for col in range(8):
            bx = (col * 8 + (row * 3) % 8 + (h32(col, row, 4421) % 3)) % 64
            _stamp_wrap(px, 64, 64, bx, by, [
                (0, 1, d0), (1, 1, d0),
                (0, 0, d2), (1, 0, d4), (2, -1, d3),
            ])
    return im


def make_grs_heath() -> Image.Image:
    """9. bd-v3-grs-heath: Windswept highland/norse_isles heath with purple-pink heather tufts."""
    h0 = c("moss", 2)
    h1 = c("midori", 3)
    h2 = c("midori", 4)
    h3 = c("moss", 3)
    hp0 = c("pink", 2)
    hp1 = c("pink", 3)
    grain = _brush_grain(64, 64, 4507, rx=2, ry=2)
    im = Image.new("RGBA", (64, 64), h2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            sw = 0.48 * _mode64(x, y, 2, 1, 0.3) + 0.32 * _mode64(x, y, -1, 2, 1.7) + 0.20 * _mode64(x, y, 3, 2, 2.8)
            v = 0.54 * sw + 0.46 * grain[y][x]
            if v < -0.28:
                px[x, y] = h0
            elif v < 0.04:
                px[x, y] = h1
            elif v < 0.34:
                px[x, y] = h2
            else:
                px[x, y] = h3
    sprigs = [
        (6, 7), (19, 11), (31, 6), (44, 12), (57, 8),
        (11, 22), (25, 26), (38, 20), (51, 25),
        (7, 37), (21, 42), (34, 36), (47, 41), (59, 38),
        (13, 53), (27, 58), (41, 52), (54, 57),
    ]
    for sx, sy in sprigs:
        _stamp_wrap(px, 64, 64, sx, sy, [
            (0, 0, hp0), (1, 0, hp1), (2, 0, hp1),
            (-1, 1, h0), (0, 1, hp0), (1, 1, h0),
            (1, -1, hp1),
        ])
    return im


def make_grs_blue_moonflower() -> Image.Image:
    """10. bd-v3-grs-blue-moonflower: elven_journey's iconic Blue Moonweed (푸른 달맞이꽃) blooming meadow carpet."""
    g0 = c("lawn", 2)     # L=52.5 deep stem shade
    g1 = c("midori", 4)   # L=58.3 cool highland leaf
    g2 = c("lawn", 3)     # L=57.8 meadow green
    g3 = c("lawn", 4)     # L=62.8 sunlit blade
    b0 = c("blue", 3)     # L=54.4 deep cerulean petal
    b1 = c("blue", 4)     # L=66.9 luminous sky-blue moonflower petal
    b2 = c("glass", 5)    # L=74.8 pale ice-blue blossom tip
    grain = _brush_grain(64, 64, 4603, rx=2, ry=2)
    im = Image.new("RGBA", (64, 64), g2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            sw = 0.50 * _mode64(x, y, 1, 2, 0.9) + 0.30 * _mode64(x, y, -2, 1, 2.1) + 0.20 * _mode64(x, y, 3, 2, 0.4)
            v = 0.54 * sw + 0.46 * grain[y][x]
            if v < -0.30:
                px[x, y] = g0
            elif v < 0.05:
                px[x, y] = g1
            elif v < 0.38:
                px[x, y] = g2
            else:
                px[x, y] = g3
    # Dense clusters of 4-petal Blue Moonweed blossoms across the 64x64 meadow
    blooms = [
        (5, 6), (14, 9), (24, 5), (34, 11), (45, 7), (56, 12),
        (9, 19), (19, 23), (29, 18), (40, 24), (50, 20), (60, 25),
        (4, 33), (15, 38), (26, 34), (36, 40), (47, 35), (57, 41),
        (10, 49), (21, 54), (31, 48), (42, 56), (52, 51), (61, 58),
    ]
    for idx, (bx, by) in enumerate(blooms):
        tip = b2 if (idx % 2 == 0) else b1
        _stamp_wrap(px, 64, 64, bx, by, [
            (0, -1, tip), (-1, 0, b1), (1, 0, b1), (0, 0, b2),
            (0, 1, b0), (-1, 1, g0), (1, 1, g0), (0, 2, g1),
        ])
    return im


def make_grs_white_flower() -> Image.Image:
    """11. bd-v3-grs-white-flower: elven_journey's flower-field spell (하얀 꽃밭) & archmage sanctuary meadow."""
    g0 = c("lawn", 3)     # L=57.8 soft green stem
    g1 = c("lawn", 4)     # L=62.8 bright meadow
    g2 = c("moss", 4)     # L=70.2 sunlit spring grass
    w0 = c("coolwhite", 2)# L=73.5 petal shadow
    w1 = c("coolwhite", 3)# L=82.2 soft white blossom
    y0 = c("straw", 4)    # L=79.6 golden pollen center
    grain = _brush_grain(64, 64, 4709, rx=2, ry=2)
    im = Image.new("RGBA", (64, 64), g1)
    px = im.load()
    for y in range(64):
        for x in range(64):
            sw = 0.48 * _mode64(x, y, 2, 1, 0.7) + 0.32 * _mode64(x, y, -1, 3, 1.5) + 0.20 * _mode64(x, y, 3, -2, 2.6)
            v = 0.52 * sw + 0.48 * grain[y][x]
            if v < -0.22:
                px[x, y] = g0
            elif v < 0.28:
                px[x, y] = g1
            else:
                px[x, y] = g2
    blooms = [
        (4, 5), (12, 10), (21, 6), (30, 12), (39, 7), (48, 13), (57, 8),
        (8, 19), (17, 24), (26, 18), (35, 25), (44, 20), (53, 26), (61, 21),
        (5, 34), (14, 40), (23, 35), (32, 41), (41, 36), (50, 42), (59, 37),
        (9, 50), (18, 56), (27, 51), (37, 57), (46, 52), (55, 58), (2, 60),
    ]
    for bx, by in blooms:
        _stamp_wrap(px, 64, 64, bx, by, [
            (0, -1, w1), (-1, 0, w1), (1, 0, w0), (0, 0, y0),
            (0, 1, w0), (-1, 1, g0), (1, 1, g0),
        ])
    return im


# ==============================================================================
# GROUP 3 — 10 NATURAL & FANTASY GROUND TERRAINS (64x64 seamless)
# ==============================================================================

def make_gnd_red_ochre() -> Image.Image:
    """12. bd-v3-gnd-red-ochre: Warm Mediterranean terracotta / red-ochre earth."""
    r0 = c("aka", 3)
    r1 = c("cha", 4)
    r2 = c("brick", 4)
    r3 = c("aka", 4)
    r4 = c("cha", 5)
    grain = _brush_grain(64, 64, 5101, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), r2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            sw = 0.45 * _mode64(x, y, 1, 2, 0.7) + 0.35 * _mode64(x, y, -2, 1, 2.0) + 0.20 * _mode64(x, y, 3, 2, 1.1)
            v = 0.50 * sw + 0.50 * grain[y][x]
            if v < -0.34:
                px[x, y] = r0
            elif v < -0.06:
                px[x, y] = r1
            elif v < 0.22:
                px[x, y] = r2
            elif v < 0.46:
                px[x, y] = r3
            else:
                px[x, y] = r4
    clods = [
        (9, 7), (26, 12), (45, 8), (58, 15),
        (15, 24), (34, 28), (51, 22),
        (7, 40), (24, 44), (42, 39), (59, 46),
        (18, 56), (37, 60), (53, 54),
    ]
    for cx, cy in clods:
        _stamp_wrap(px, 64, 64, cx, cy, [(0, 0, r4), (1, 0, r4), (0, 1, r0), (1, 1, r0)])
    return im


def make_gnd_wet_mud() -> Image.Image:
    """13. bd-v3-gnd-wet-mud: Damp dark riverside/mireland brown mud & rain-soaked puddle glints."""
    m0 = c("soil", 1)
    m1 = c("darkwood", 4)
    m2 = c("soil", 2)
    m3 = c("darkwood", 5)
    puddle = c("tarmac", 2)
    grain = _brush_grain(64, 64, 5203, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), m2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            sw = 0.48 * _mode64(x, y, 1, 2, 1.5) + 0.32 * _mode64(x, y, 2, -3, 0.4) + 0.20 * _mode64(x, y, 3, 1, 2.3)
            v = 0.52 * sw + 0.48 * grain[y][x]
            if v < -0.32:
                px[x, y] = m0
            elif v < -0.02:
                px[x, y] = m1
            elif v < 0.32:
                px[x, y] = m2
            else:
                px[x, y] = m3
    puddles = [
        (11, 9), (33, 14), (54, 10),
        (19, 27), (43, 25), (8, 43),
        (30, 41), (51, 45), (22, 58), (46, 59),
    ]
    for px0, py0 in puddles:
        _stamp_wrap(px, 64, 64, px0, py0, [
            (0, 0, puddle), (1, 0, puddle), (2, 0, puddle), (3, 0, m0),
            (0, 1, m0), (1, 1, puddle), (2, 1, m0),
            (0, -1, m3), (1, -1, m3),
        ])
    return im


def make_gnd_beach_sand() -> Image.Image:
    """14. bd-v3-gnd-beach-sand: Sun-warmed pale coastal beach sand with wind ripples."""
    b0 = c("straw", 4)
    b1 = c("cream", 3)
    b2 = c("cream", 4)
    b3 = c("straw", 5)
    b4 = c("cream", 5)
    grain = _brush_grain(64, 64, 5309, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), b2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            rip = 0.52 * _mode64(x, y, 1, 3, 0.6) + 0.28 * _mode64(x, y, 2, 2, 1.9) + 0.20 * _mode64(x, y, -3, 1, 2.5)
            v = 0.56 * rip + 0.44 * grain[y][x]
            if v < -0.36:
                px[x, y] = b0
            elif v < -0.10:
                px[x, y] = b1
            elif v < 0.26:
                px[x, y] = b2
            elif v < 0.50:
                px[x, y] = b3
            else:
                px[x, y] = b4
    shells = [(12, 10), (37, 15), (55, 8), (21, 30), (48, 27), (9, 47), (33, 44), (58, 51), (24, 60)]
    for sx, sy in shells:
        _stamp_wrap(px, 64, 64, sx, sy, [(0, 0, b4), (1, 0, b4), (1, 1, b0)])
    return im


def make_gnd_river_gravel() -> Image.Image:
    """15. bd-v3-gnd-river-gravel: Natural rounded river shingle & stony scree."""
    g0 = c("flagstone", 2)
    g1 = c("ibushi", 3)
    g2 = c("stone", 2)
    g3 = c("flagstone", 3)
    g4 = c("ibushi", 4)
    g5 = c("stone", 3)
    grain = _brush_grain(64, 64, 5407, rx=2, ry=1)
    im = Image.new("RGBA", (64, 64), g2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            sw = 0.46 * _mode64(x, y, 2, 1, 0.8) + 0.34 * _mode64(x, y, -1, 3, 2.2) + 0.20 * _mode64(x, y, 3, -2, 1.4)
            v = 0.50 * sw + 0.50 * grain[y][x]
            if v < -0.32:
                px[x, y] = g0
            elif v < -0.08:
                px[x, y] = g1
            elif v < 0.16:
                px[x, y] = g2
            elif v < 0.38:
                px[x, y] = g3
            elif v < 0.56:
                px[x, y] = g4
            else:
                px[x, y] = g5
    for row in range(10):
        by = (row * 6 + 3) % 64
        for col in range(10):
            bx = (col * 6 + (row * 3) % 6 + (h32(col, row, 5419) % 3)) % 64
            top_c = g5 if (h32(col, row, 5423) & 1) else g4
            mid_c = g3 if (h32(col, row, 5431) & 1) else g2
            _stamp_wrap(px, 64, 64, bx, by, [
                (0, 0, top_c), (1, 0, top_c), (2, 0, mid_c),
                (0, 1, g0), (1, 1, g0), (2, 1, g1),
            ])
    return im


def make_gnd_forest_humus() -> Image.Image:
    """16. bd-v3-gnd-forest-humus: Rich woodland humus & fallen autumn leaf litter."""
    f0 = c("soil", 2)
    f1 = c("cedar", 2)
    f2 = c("soil", 3)
    lf_r = c("rooftile", 3)
    lf_g = c("moss", 2)
    lf_y = c("straw", 2)
    grain = _brush_grain(64, 64, 5501, rx=2, ry=2)
    im = Image.new("RGBA", (64, 64), f1)
    px = im.load()
    for y in range(64):
        for x in range(64):
            sw = 0.48 * _mode64(x, y, 1, 2, 1.0) + 0.32 * _mode64(x, y, -2, 3, 0.3) + 0.20 * _mode64(x, y, 3, 1, 2.4)
            v = 0.52 * sw + 0.48 * grain[y][x]
            if v < -0.22:
                px[x, y] = f0
            elif v < 0.22:
                px[x, y] = f1
            else:
                px[x, y] = f2
    leaves = [
        (6, 5, lf_r), (17, 10, lf_y), (29, 7, lf_g), (42, 12, lf_r), (55, 6, lf_y),
        (11, 21, lf_g), (24, 26, lf_r), (37, 20, lf_y), (49, 25, lf_r), (61, 22, lf_g),
        (8, 37, lf_y), (20, 42, lf_r), (33, 36, lf_g), (46, 41, lf_y), (58, 38, lf_r),
        (14, 53, lf_r), (27, 58, lf_y), (40, 52, lf_r), (52, 57, lf_g), (3, 60, lf_y),
    ]
    for lx, ly, lcol in leaves:
        _stamp_wrap(px, 64, 64, lx, ly, [(0, 0, lcol), (1, 0, lcol), (1, 1, f0)])
    return im


def make_gnd_limestone() -> Image.Image:
    """17. bd-v3-gnd-limestone: Pale weathered coastal limestone bedrock."""
    l0 = c("flagstone", 3)
    l1 = c("coolwhite", 1)
    l2 = c("concrete", 3)
    l3 = c("flagstone", 4)
    l4 = c("concrete", 4)
    grain = _brush_grain(64, 64, 5609, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), l2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            strata = 0.50 * _mode64(x, y, 1, 2, 0.5) + 0.30 * _mode64(x, y, 2, -1, 1.8) + 0.20 * _mode64(x, y, 3, 2, 2.7)
            v = 0.54 * strata + 0.46 * grain[y][x]
            if v < -0.34:
                px[x, y] = l0
            elif v < -0.08:
                px[x, y] = l1
            elif v < 0.24:
                px[x, y] = l2
            elif v < 0.48:
                px[x, y] = l3
            else:
                px[x, y] = l4
    fissures = [(7, 11, 6), (34, 14, 5), (18, 28, 7), (47, 31, 5), (9, 46, 6), (39, 49, 6), (23, 60, 5)]
    for fx, fy, flen in fissures:
        for i in range(flen):
            dy = 1 if i >= flen // 2 else 0
            px[(fx + i) % 64, (fy + dy) % 64] = l0
            px[(fx + i) % 64, (fy + dy + 1) % 64] = l4
    return im


def make_gnd_elven_marble() -> Image.Image:
    """18. bd-v3-gnd-elven-marble: elven_journey ancient elven sanctuary / soul_sanctuary white marble flagstones."""
    m0 = c("coolwhite", 2)  # L=73.5 joint shadow
    m1 = c("white", 3)      # L=83.8 pale marble body
    m2 = c("coolwhite", 4)  # L=90.3 cool alabaster slab
    m3 = c("white", 4)      # L=90.4 warm ivory marble
    gold = c("straw", 4)    # L=79.6 subtle gold-filigree inlay
    moss = c("moss", 4)     # L=70.2 delicate sanctuary moss tuft
    grain = _brush_grain(64, 64, 5711, rx=3, ry=2)
    im = Image.new("RGBA", (64, 64), m1)
    px = im.load()
    for y in range(64):
        for x in range(64):
            vein = 0.52 * _mode64(x, y, 1, 2, 0.8) + 0.30 * _mode64(x, y, -2, 3, 2.0) + 0.18 * _mode64(x, y, 3, 1, 1.3)
            v = 0.55 * vein + 0.45 * grain[y][x]
            if v < -0.32:
                px[x, y] = m0
            elif v < 0.12:
                px[x, y] = m1
            elif v < 0.42:
                px[x, y] = m2
            else:
                px[x, y] = m3
    # Non-16px staggered coursed marble slabs (rows of height 10, 11, 10, 11, 11, 11 = 64!)
    row_ys = [0, 10, 21, 31, 42, 53]
    for r_idx, ry in enumerate(row_ys):
        for x in range(64):
            if (x + r_idx * 5) % 9 != 0:
                px[x, ry] = m0
                px[x, (ry + 1) % 64] = m3
        next_y = row_ys[(r_idx + 1) % len(row_ys)]
        h_span = (next_y - ry) % 64
        for j in range(4):
            jx = (j * 16 + (r_idx * 7) + 5) % 64
            for dy in range(1, h_span):
                if dy != h_span // 2:
                    px[jx, (ry + dy) % 64] = m0
    # Subtle golden astral inlays & moss specks at weathered joints
    inlays = [(14, 10), (39, 21), (22, 31), (51, 42), (9, 53), (45, 53)]
    for ix, iy in inlays:
        _stamp_wrap(px, 64, 64, ix, iy, [(0, 0, gold), (1, 0, gold), (2, 0, m3)])
    moss_pts = [(28, 10), (7, 21), (56, 31), (19, 42), (34, 53)]
    for mx, my in moss_pts:
        _stamp_wrap(px, 64, 64, mx, my, [(0, 0, moss), (1, 0, moss), (0, 1, m0)])
    return im


def make_gnd_scorched_battle() -> Image.Image:
    """19. bd-v3-gnd-scorched-battle: monster_hunter mireland / arcane_volley scorched ash, soot & ember-charred earth."""
    s0 = c("asphalt", 1)   # L=23.2 charred soot pit
    s1 = c("tarmac", 1)    # L=30.4 scorched ash soil
    s2 = c("soil", 1)      # L=31.3 burnt mud
    s3 = c("tarmac", 3)    # L=38.4 grey wood-ash crust
    s4 = c("stone", 2)     # L=50.9 pale ash drift
    emb = c("brick", 3)    # L=38.8 smoldering red-ochre cinder
    grain = _brush_grain(64, 64, 5813, rx=2, ry=1)
    im = Image.new("RGBA", (64, 64), s1)
    px = im.load()
    for y in range(64):
        for x in range(64):
            sw = 0.48 * _mode64(x, y, 1, 2, 1.4) + 0.32 * _mode64(x, y, -3, 1, 0.6) + 0.20 * _mode64(x, y, 2, 3, 2.5)
            v = 0.52 * sw + 0.48 * grain[y][x]
            if v < -0.34:
                px[x, y] = s0
            elif v < -0.05:
                px[x, y] = s1
            elif v < 0.22:
                px[x, y] = s2
            elif v < 0.48:
                px[x, y] = s3
            else:
                px[x, y] = s4
    cinders = [
        (10, 8), (29, 14), (49, 9), (16, 25), (38, 29),
        (57, 23), (8, 42), (26, 46), (45, 40), (20, 58), (52, 56),
    ]
    for cx, cy in cinders:
        _stamp_wrap(px, 64, 64, cx, cy, [(0, 0, emb), (1, 0, s0), (-1, 0, s0), (0, 1, s3)])
    return im


def make_gnd_northern_snow() -> Image.Image:
    """20. bd-v3-gnd-northern-snow: elven_journey Northern Plateau / norse_isles soft wind-sculpted snowfield."""
    n0 = c("coolwhite", 2)  # L=73.5 blue-grey snow hollow shadow
    n1 = c("coolwhite", 3)  # L=82.2 cool snowdrift slope
    n2 = c("coolwhite", 4)  # L=90.3 crisp powder snow body
    n3 = c("white", 5)      # L=94.7 sunlit snow crest
    n4 = c("white", 6)      # L=98.3 sparkling frost highlight
    grain = _brush_grain(64, 64, 5903, rx=4, ry=1)
    im = Image.new("RGBA", (64, 64), n2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            drift = 0.52 * _mode64(x, y, 1, 2, 0.3) + 0.30 * _mode64(x, y, 2, -1, 1.7) + 0.18 * _mode64(x, y, 3, 1, 2.4)
            v = 0.58 * drift + 0.42 * grain[y][x]
            if v < -0.36:
                px[x, y] = n0
            elif v < -0.08:
                px[x, y] = n1
            elif v < 0.28:
                px[x, y] = n2
            elif v < 0.56:
                px[x, y] = n3
            else:
                px[x, y] = n4
    # Wind-carved sastrugi snow ridges
    ridges = [(8, 11), (35, 16), (19, 31), (48, 28), (11, 48), (41, 52), (26, 61)]
    for rx, ry in ridges:
        _stamp_wrap(px, 64, 64, rx, ry, [
            (0, 0, n4), (1, 0, n4), (2, 0, n3), (3, 0, n3),
            (1, 1, n0), (2, 1, n0), (3, 1, n1),
        ])
    return im


def make_gnd_corrupt_miasma() -> Image.Image:
    """21. bd-v3-gnd-corrupt-miasma: Demon King domain / Curse blighted obsidian-violet ground."""
    k0 = c("ink", 1)        # L=19.8 deep obsidian fissure
    k1 = c("pavement", 0)   # L=22.4 dark blighted slate
    k2 = c("stone", 0)      # L=20.0 dark plum-stone
    k3 = c("pavement", 1)   # L=31.0 cursed rock body
    k4 = c("concrete", 1)   # L=38.6 weathered violet-grey crust
    vein = c("pink", 1)     # L=36.9 subtle pulsing miasma vein
    grain = _brush_grain(64, 64, 5957, rx=2, ry=2)
    im = Image.new("RGBA", (64, 64), k3)
    px = im.load()
    for y in range(64):
        for x in range(64):
            sw = 0.48 * _mode64(x, y, 1, 2, 1.1) + 0.32 * _mode64(x, y, -2, 3, 2.3) + 0.20 * _mode64(x, y, 3, 1, 0.5)
            v = 0.52 * sw + 0.48 * grain[y][x]
            if v < -0.34:
                px[x, y] = k0
            elif v < -0.10:
                px[x, y] = k1
            elif v < 0.16:
                px[x, y] = k2
            elif v < 0.44:
                px[x, y] = k3
            else:
                px[x, y] = k4
    veins = [(9, 10), (31, 14), (52, 9), (18, 29), (43, 27), (11, 46), (36, 48), (56, 44), (24, 59)]
    for vx, vy in veins:
        _stamp_wrap(px, 64, 64, vx, vy, [
            (0, 0, vein), (1, 0, vein), (2, 1, vein),
            (0, 1, k0), (1, 1, k0),
        ])
    return im


def main() -> None:
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    water_makers = [
        ("bd-v3-wat-clear-brook", make_wat_clear_brook),
        ("bd-v3-wat-deep-sea", make_wat_deep_sea),
        ("bd-v3-wat-jade-pond", make_wat_jade_pond),
        ("bd-v3-wat-marsh-bog", make_wat_marsh_bog),
    ]
    static_makers = [
        ("bd-v3-grs-clover", make_grs_clover),
        ("bd-v3-grs-tall", make_grs_tall),
        ("bd-v3-grs-moss", make_grs_moss),
        ("bd-v3-grs-dry", make_grs_dry),
        ("bd-v3-grs-heath", make_grs_heath),
        ("bd-v3-grs-blue-moonflower", make_grs_blue_moonflower),
        ("bd-v3-grs-white-flower", make_grs_white_flower),
        ("bd-v3-gnd-red-ochre", make_gnd_red_ochre),
        ("bd-v3-gnd-wet-mud", make_gnd_wet_mud),
        ("bd-v3-gnd-beach-sand", make_gnd_beach_sand),
        ("bd-v3-gnd-river-gravel", make_gnd_river_gravel),
        ("bd-v3-gnd-forest-humus", make_gnd_forest_humus),
        ("bd-v3-gnd-limestone", make_gnd_limestone),
        ("bd-v3-gnd-elven-marble", make_gnd_elven_marble),
        ("bd-v3-gnd-scorched-battle", make_gnd_scorched_battle),
        ("bd-v3-gnd-northern-snow", make_gnd_northern_snow),
        ("bd-v3-gnd-corrupt-miasma", make_gnd_corrupt_miasma),
    ]

    all_saved: list[tuple[str, Path, Image.Image]] = []
    for stem, fn in water_makers:
        for f in range(WATER_FRAMES):
            im = fn(f)
            out_p = OUT_DIR / f"{stem}-f{f}.png"
            im.save(out_p, optimize=True)
            all_saved.append((f"{stem}-f{f}", out_p, im))

    for stem, fn in static_makers:
        im = fn()
        out_p = OUT_DIR / f"{stem}.png"
        im.save(out_p, optimize=True)
        all_saved.append((stem, out_p, im))

    print(f"Generated {len(all_saved)} pieces -> {OUT_DIR.relative_to(ROOT)}")
    for name, out_p, im in all_saved:
        res = verify_sprite(
            out_p,
            pal,
            forbid_pure_black=True,
            max_oklab_dl=28.5,
            max_adj_dl=4.8,
        )
        if not res.ok or res.opaque_pixels != im.width * im.height or (im.width, im.height) != (64, 64):
            raise RuntimeError(f"{name} failed verify_sprite: {res}")
        rgb_set = {(r, g, b) for r, g, b, _a in im.getdata()}
        ls = [srgb_to_oklab_l(rgb) for rgb in rgb_set]
        dl = max(ls) - min(ls)
        print(
            f"  PASS {name:30s} colors={len(rgb_set):2d} "
            f"L={min(ls):4.1f}..{max(ls):4.1f} dL={dl:5.2f} adj={res.adj_oklab_dl:4.2f}"
        )


if __name__ == "__main__":
    main()
