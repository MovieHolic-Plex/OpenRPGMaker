#!/usr/bin/env python3
"""G20 Gold-Standard Beodeul Low-Contrast Terrains for `occult-zombie` (ogv2-w12).

Generates ONLY the 6 toroidal-seamless 4x4 (64x64px, 100% opaque) ground terrains:
  1. oz-ter-alley-asphalt.png   (tarmac #3a3848..#615f6e, dL <= 15.0, adj <= 1.9)
  2. oz-ter-quarantine-pave.png (lane #6f6a7c..#a09ba1, 8px Korean pavers, dL <= 16.5, adj <= 2.4)
  3. oz-ter-shrine-earth.png    (earth #7e5c44..#a98866, shaman courtyard soil, dL <= 15.0, adj <= 2.0)
  4. oz-ter-ward-tile.png       (tile middle adjacent tones, 16x16 ward linoleum, dL <= 16.0, adj <= 2.2)
  5. oz-ter-shrine-wood.png     (darkwood+wood #462a28..#7e5536, 8px maru planks, dL <= 17.0, adj <= 2.5)
  6. oz-ter-stagnant-canal.png  (midori+teal dark-mid murky canal water, dL <= 16.0, adj <= 2.0)

Strictly locked to `harness/object-gen-v2/palettes/occult-zombie.json` (`pv=0, av=0, pure_black=0`).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import _rgb_to_oklab_l100, load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
DEFAULT_OUT_DIR = ROOT / "tiledata" / "occult-zombie" / "ogv2-w12" / "pieces"

TAU = 2.0 * math.pi
RGBA = tuple[int, int, int, int]


def _load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


RAMPS = _load_ramps(PALETTE_PATH)


def c(name: str, idx: int) -> RGBA:
    return RAMPS[name][idx]


def h32(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def mode64(x: int, y: int, kx: int, ky: int, phase: float) -> float:
    """Toroidally periodic 64px wave avoiding 16px sub-tile harmonics."""
    if (kx != 0 and kx % 4 == 0) or (ky != 0 and ky % 4 == 0):
        raise ValueError(f"Forbidden 16px harmonic ({kx}, {ky})")
    return math.sin(TAU * (kx * x + ky * y) / 64.0 + phase)


def smooth_torus_field(w: int, h: int, seed: int, rx: int = 3, ry: int = 1) -> list[list[float]]:
    """Toroidally periodic 3/4 foreshortened brush field normalized to [-1, 1]."""
    raw = [
        [((h32(x, y, seed) / 2147483647.5) - 1.0) for x in range(w)]
        for y in range(h)
    ]
    hz = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            acc = 0.0
            ws = 0.0
            for dx in range(-rx, rx + 1):
                wt = float(rx + 1 - abs(dx))
                acc += wt * raw[y][(x + dx) % w]
                ws += wt
            hz[y][x] = acc / ws
    out = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            acc = 0.0
            ws = 0.0
            for dy in range(-ry, ry + 1):
                wt = float(ry + 1 - abs(dy))
                acc += wt * hz[(y + dy) % h][x]
                ws += wt
            out[y][x] = acc / ws
    pk = max(abs(out[y][x]) for y in range(h) for x in range(w)) or 1.0
    return [[out[y][x] / pk for x in range(w)] for y in range(h)]


def clean_orphans(buf: list[list[RGBA]], passes: int = 1) -> list[list[RGBA]]:
    """Eliminate isolated 1px pepper noise on the 64x64 torus."""
    h, w = len(buf), len(buf[0])
    cur = [row[:] for row in buf]
    for _ in range(passes):
        nxt = [row[:] for row in cur]
        for y in range(h):
            for x in range(w):
                col = cur[y][x]
                n4 = (
                    cur[y][(x - 1) % w],
                    cur[y][(x + 1) % w],
                    cur[(y - 1) % h][x],
                    cur[(y + 1) % h][x],
                )
                if col not in n4:
                    nxt[y][x] = Counter(n4).most_common(1)[0][0]
        cur = nxt
    return cur


def buf_to_img(buf: list[list[RGBA]]) -> Image.Image:
    h, w = len(buf), len(buf[0])
    im = Image.new("RGBA", (w, h))
    im.putdata([px for row in buf for px in row])
    return im


def torus_seam_adj_dl(im: Image.Image) -> float:
    """Measure average Oklab dL across the x=63->0 and y=63->0 wrap boundaries."""
    w, h = im.size
    px = im.load()
    tot = 0.0
    cnt = 0
    for y in range(h):
        r0, g0, b0, _ = px[w - 1, y]
        r1, g1, b1, _ = px[0, y]
        tot += abs(_rgb_to_oklab_l100(r0, g0, b0) - _rgb_to_oklab_l100(r1, g1, b1))
        cnt += 1
    for x in range(w):
        r0, g0, b0, _ = px[x, h - 1]
        r1, g1, b1, _ = px[x, 0]
        tot += abs(_rgb_to_oklab_l100(r0, g0, b0) - _rgb_to_oklab_l100(r1, g1, b1))
        cnt += 1
    return tot / cnt


# ==============================================================================
# 1. oz-ter-alley-asphalt.png (64x64)
#    tarmac[1..5] #3a3848..#615f6e — damp Korean back-alley asphalt weave
#    with subtle rain-sheen micro-clusters (dL <= 15.0, adj <= 1.9)
# ==============================================================================

TARMAC_WEAVE_16: tuple[str, ...] = (
    "2221122223322222",
    "2221122223322222",
    "2222221122222322",
    "3322221122222222",
    "2222222222111222",
    "2211222332111222",
    "2211222332222222",
    "2222222222222112",
    "2223322211222112",
    "2223322211222222",
    "1122222222233222",
    "1122221122233222",
    "2222221122222222",
    "2233222222211222",
    "2233222222211222",
    "2222222222222222",
)


def make_alley_asphalt() -> Image.Image:
    t0 = c("tarmac", 1)  # #3a3848 L=34.93 (damp film core / hairline crack)
    t1 = c("tarmac", 2)  # #434151 L=38.36 (wet dark tarmac)
    t2 = c("tarmac", 3)  # #4c4a5a L=41.72 (asphalt base weave)
    t3 = c("tarmac", 4)  # #565464 L=45.37 (coarse aggregate cluster)
    t4 = c("tarmac", 5)  # #615f6e L=49.27 (subtle rain-sheen micro-glint)
    wmap = {"1": t1, "2": t2, "3": t3}

    f_macro = smooth_torus_field(64, 64, 2011, rx=4, ry=2)
    f_micro = smooth_torus_field(64, 64, 2027, rx=2, ry=1)

    buf: list[list[RGBA]] = [[t2] * 64 for _ in range(64)]
    for y in range(64):
        wrow = TARMAC_WEAVE_16[y % 16]
        for x in range(64):
            base = wmap[wrow[x % 16]]
            v = 0.62 * f_macro[y][x] + 0.38 * f_micro[y][x]
            if v < -0.44:
                buf[y][x] = t0
            elif v < -0.16:
                buf[y][x] = t1
            elif v > 0.42:
                buf[y][x] = t3
            else:
                buf[y][x] = base

    buf = clean_orphans(buf, passes=1)

    # Shallow 3/4 foreshortened damp rain-film pockets + buffered upper-rim sheen glints
    damp_patches = [
        (14, 10, 6.5, 2.6),
        (46, 19, 7.2, 2.8),
        (25, 38, 6.0, 2.5),
        (53, 51, 6.8, 2.7),
    ]
    for cx, cy, rx, ry in damp_patches:
        for dy in range(-5, 6):
            for dx in range(-9, 10):
                xx = (cx + dx) % 64
                yy = (cy + dy) % 64
                wob = 0.16 * f_micro[yy][xx]
                d = math.hypot(dx / rx, dy / ry) + wob
                if d < 0.58:
                    buf[yy][xx] = t0
                elif d < 0.96:
                    buf[yy][xx] = t1
                elif 0.96 <= d < 1.24 and dy <= -1 and -3 <= dx <= 3:
                    buf[yy][xx] = t2

    # Subtle 2-3px horizontal rain-sheen micro-clusters (buffered by t3 so t4 never touches t0/t1)
    sheen_clusters = [
        (12, 7, 3), (31, 9, 2), (44, 15, 3), (58, 13, 2),
        (7, 25, 3), (22, 29, 2), (38, 26, 3), (52, 31, 2),
        (16, 44, 2), (24, 34, 3), (42, 41, 2), (59, 45, 3),
        (9, 56, 2), (29, 54, 3), (49, 47, 3), (37, 60, 2),
    ]
    for sx, sy, slen in sheen_clusters:
        for dx in range(-1, slen + 1):
            for dy in (-1, 0, 1):
                xx = (sx + dx) % 64
                yy = (sy + dy) % 64
                if buf[yy][xx] in (t0, t1):
                    buf[yy][xx] = t2
        for i in range(slen):
            buf[sy % 64][(sx + i) % 64] = t4
            buf[(sy + 1) % 64][(sx + i) % 64] = t3
        buf[sy % 64][(sx - 1) % 64] = t3
        buf[sy % 64][(sx + slen) % 64] = t3

    # Short non-spanning hairline asphalt settling seam (broken 1px in t0 buffered by t1)
    seam_pts = [
        (19, 18), (20, 18), (21, 19), (22, 19), (24, 20), (25, 20), (26, 21),
        (41, 49), (42, 49), (43, 50), (45, 50), (46, 51),
    ]
    for qx, qy in seam_pts:
        for ny in (-1, 0, 1):
            for nx in (-1, 0, 1):
                xx, yy = (qx + nx) % 64, (qy + ny) % 64
                if buf[yy][xx] in (t3, t4):
                    buf[yy][xx] = t2
        buf[qy % 64][qx % 64] = t0
        buf[(qy + 1) % 64][qx % 64] = t1

    return buf_to_img(buf)


# ==============================================================================
# 2. oz-ter-quarantine-pave.png (64x64)
#    lane[0..5] #6f6a7c..#a09ba1 — Beodeul 8px interlocking Korean sidewalk
#    paver blocks (dL <= 16.5, adj <= 2.4)
# ==============================================================================


def make_quarantine_pave() -> Image.Image:
    p0 = c("lane", 0)  # #6f6a7c L=53.52 (1px paver mortar joint)
    p1 = c("lane", 1)  # #7c7786 L=57.88 (shaded joint bridge / worn block)
    p2 = c("lane", 2)  # #85808d L=60.85 (cool grey paver body A)
    p3 = c("lane", 3)  # #8d8894 L=63.50 (standard sidewalk paver body B)
    p4 = c("lane", 4)  # #969199 L=66.34 (light weathered paver body C / bevel)
    p5 = c("lane", 5)  # #a09ba1 L=69.56 (partial top-edge highlight ~6%)

    grain = smooth_torus_field(64, 64, 2203, rx=3, ry=1)
    buf: list[list[RGBA]] = [[p3] * 64 for _ in range(64)]

    # 8 courses of 8px height = 64px, shifted by y_off=3 (joints at y=2,10,18,26,34,42,50,58)
    # Staggered Korean interlocking sidewalk pavers (4 pavers per 64px row, all joints off 16px seams!)
    course_specs = [
        (5, [16, 16, 16, 16]),
        (13, [16, 16, 16, 16]),
        (6, [15, 17, 16, 16]),
        (14, [17, 15, 16, 16]),
        (5, [16, 16, 15, 17]),
        (13, [16, 16, 17, 15]),
        (6, [16, 15, 17, 16]),
        (14, [15, 17, 16, 16]),
    ]

    for y in range(64):
        ry = (y - 3) % 64
        ci = ry // 8
        sy = ry % 8
        x_off, widths = course_specs[ci]
        for x in range(64):
            rx = (x - x_off) % 64
            si = 0
            sx = rx
            for j, sw in enumerate(widths):
                if sx < sw:
                    si = j
                    break
                sx -= sw
            sw = widths[si]
            bseed = h32(ci, si, 71)
            tone_id = bseed % 4
            g = grain[y][x]

            # Korean interlocking sidewalk paver notch: subtle 1px interlock key near block midpoint
            mid_notch = (sx in (sw // 2 - 1, sw // 2)) and (ci + si) % 2 == 0

            if sy == 7:
                # Bottom mortar joint: broken soft mortar (p0/p1) so p0 doesn't form harsh grid
                if sx == 0 or ((x + ci * 3) % 4 != 0):
                    col = p0 if (sx < 2 or sx > sw - 3) else p1
                else:
                    col = p2
            elif sx == 0:
                # Vertical joint between pavers
                col = p0 if sy in (1, 2, 5, 6) else p1
            elif sy == 6 and mid_notch:
                # Subtle interlocking I-block key tooth shadow
                col = p1
            elif sy == 0 and 2 <= sx <= sw - 3:
                # Partial top-edge highlight (~6% of total pixels in p5, rest p4/p3)
                if bseed % 3 != 0 and 3 <= sx <= sw - 5:
                    col = p5
                else:
                    col = p4 if tone_id != 0 else p3
            elif sy == 6:
                col = p2 if tone_id in (0, 1) else p3
            else:
                # Calm concrete block interior with 2-3px aggregate texture
                if tone_id == 0:
                    # Slightly damp/aged quarantine paver
                    col = p2 if g < 0.22 else p3
                elif tone_id == 1:
                    col = p3 if g > -0.25 else p2
                elif tone_id == 2:
                    col = p3 if g < 0.22 else p4
                else:
                    col = p4 if g > -0.10 else p3
            buf[y][x] = col

    # Ensure p0 (#6f6a7c) never directly neighbors p5 (#a09ba1) across horizontal joint -> buffer via p1
    for y in range(64):
        for x in range(64):
            if buf[y][x] == p5 and buf[(y - 1) % 64][x] == p0:
                buf[(y - 1) % 64][x] = p1

    return buf_to_img(buf)


# ==============================================================================
# 3. oz-ter-shrine-earth.png (64x64)
#    earth[1..4] #7e5c44..#a98866 — packed mountain shaman courtyard soil weave
#    with subtle bamboo-broom sweep arcs & grit (dL <= 15.0, adj <= 2.0)
# ==============================================================================

SHRINE_SOIL_16: tuple[str, ...] = (
    "1111222111100111",
    "1111222111100111",
    "1100111122111111",
    "1100111122111122",
    "1111111111111122",
    "2221110001111111",
    "2211110011112211",
    "1111111111112211",
    "1112221110011111",
    "1112221110011111",
    "1111111111111222",
    "0011112211111221",
    "0011112211111111",
    "1111111111000111",
    "1122211111001111",
    "1122111111111111",
)


def make_shrine_earth() -> Image.Image:
    e0 = c("earth", 1)  # #7e5c44 L=50.41 (compacted damp groove / pebble shadow)
    e1 = c("earth", 2)  # #8d6b4f L=55.48 (packed ochre-clay courtyard base)
    e2 = c("earth", 3)  # #9c7a5a L=60.45 (swept dry yellow-ochre loam)
    e3 = c("earth", 4)  # #a98866 L=64.93 (sunlit grit & broom ridge crest)
    smap = {"0": e0, "1": e1, "2": e2}

    f_broad = smooth_torus_field(64, 64, 2309, rx=5, ry=2)
    f_fine = smooth_torus_field(64, 64, 2333, rx=3, ry=1)

    buf: list[list[RGBA]] = [[e1] * 64 for _ in range(64)]
    for y in range(64):
        srow = SHRINE_SOIL_16[y % 16]
        for x in range(64):
            base = smap[srow[x % 16]]
            v = 0.62 * f_broad[y][x] + 0.38 * f_fine[y][x]
            if v < -0.40:
                buf[y][x] = e0
            elif v > 0.30:
                buf[y][x] = e2
            else:
                buf[y][x] = base

    buf = clean_orphans(buf, passes=2)

    # Subtle continuous horizontal bamboo-broom sweep strokes (`비질 자국`, zero dotted teeth!)
    sweep_arcs = [
        (5, 7, 15, 0),
        (33, 12, 16, 1),
        (16, 23, 14, 0),
        (44, 29, 15, -1),
        (7, 39, 16, 1),
        (36, 45, 14, 0),
        (20, 55, 15, -1),
        (48, 60, 13, 0),
    ]
    for ax, ay, alen, bend in sweep_arcs:
        for i in range(alen):
            dy = bend if (4 <= i <= alen - 5) else 0
            xx = (ax + i) % 64
            yy = (ay + dy) % 64
            if buf[(yy - 1) % 64][xx] == e0:
                buf[(yy - 1) % 64][xx] = e1
            buf[yy][xx] = e3 if (3 <= i <= alen - 4) else e2
            buf[(yy + 1) % 64][xx] = e1
            if 4 <= i <= alen - 5:
                buf[(yy + 2) % 64][xx] = e0

    # Embedded small courtyard pebbles (2x2 buffered clusters, off 16px boundaries)
    pebbles = [
        (13, 15), (29, 5), (55, 17), (9, 31),
        (32, 34), (58, 37), (14, 49), (41, 52), (6, 61),
    ]
    for px0, py0 in pebbles:
        for dy in (-1, 0, 1, 2):
            for dx in (-1, 0, 1, 2):
                xx, yy = (px0 + dx) % 64, (py0 + dy) % 64
                if buf[yy][xx] == e0:
                    buf[yy][xx] = e1
        buf[py0 % 64][px0 % 64] = e3
        buf[py0 % 64][(px0 + 1) % 64] = e2
        buf[(py0 + 1) % 64][px0 % 64] = e1
        buf[(py0 + 1) % 64][(px0 + 1) % 64] = e0

    return buf_to_img(buf)


# ==============================================================================
# 4. oz-ter-ward-tile.png (64x64)
#    `tile` middle adjacent tones — institutional pale blue-grey hospital
#    linoleum 16x16 tiles with subtle scuff weave (dL <= 16.0, adj <= 2.2)
# ==============================================================================


def make_ward_tile() -> Image.Image:
    w0 = c("tile", 4)       # #7088a0 L=61.67 (linoleum seam & scuff shadow)
    w1 = c("coolwhite", 1)  # #8088a0 L=62.85 (dusty seam bridge)
    w2 = c("kawara", 5)     # #8a94a8 L=66.52 (aged blue-grey vinyl fleck / scuff trail)
    w3 = c("kuro", 6)       # #949aa2 L=68.39 (institutional pale slate-grey vinyl A)
    w4 = c("tile", 5)       # #92a8b8 L=72.00 (institutional pale blue-grey linoleum B)
    w5 = c("coolwhite", 2)  # #a4acbe L=74.39 (subtle top wax glint & vinyl fleck)

    grain = smooth_torus_field(64, 64, 2411, rx=2, ry=1)
    buf: list[list[RGBA]] = [[w4] * 64 for _ in range(64)]

    # 4x4 grid of 16x16 hospital PVC tiles shifted by (5, 5) so seams lie at 4,20,36,52 (off edges!)
    for y in range(64):
        cy = (y - 5) % 64
        ty = cy // 16
        sy = cy % 16
        for x in range(64):
            cx = (x - 5) % 64
            tx = cx // 16
            sx = cx % 16
            t_seed = h32(tx, ty, 97)
            alt_lot = (tx + ty) % 2 == 1
            g = grain[y][x]

            if sy == 15:
                # Horizontal 16x16 PVC seam: soft inlaid seam in w0/w1/w2
                if sx == 0 or (x + ty * 3) % 5 in (0, 1):
                    col = w0
                elif (x + ty) % 3 == 0:
                    col = w1
                else:
                    col = w2
            elif sx == 0:
                # Vertical 16x16 PVC seam
                if sy in (2, 3, 7, 8, 12, 13):
                    col = w0
                elif sy % 2 == 0:
                    col = w1
                else:
                    col = w2
            elif sy == 0 and 2 <= sx <= 12:
                # Subtle top wax bevel (buffered so w5 doesn't touch w0 directly)
                if not alt_lot and 3 <= sx <= 9 and buf[(y - 1) % 64][x] != w0:
                    col = w5
                else:
                    col = w4
            elif sy == 14 or sx == 15:
                col = w3 if not alt_lot else w2
            else:
                # Institutional PVC terrazzo micro-fleck weave (2-3px horizontal flecks)
                fleck_h = h32((cx // 2), cy, 131 + t_seed % 17) % 19
                if alt_lot:
                    if fleck_h == 0:
                        col = w2
                    elif fleck_h in (1, 2) or g > 0.28:
                        col = w4
                    else:
                        col = w3
                else:
                    if fleck_h == 0 and 2 <= sy <= 12 and 2 <= sx <= 13:
                        col = w5
                    elif fleck_h in (1, 2) or g < -0.24:
                        col = w3
                    elif g < -0.44:
                        col = w2
                    else:
                        col = w4
            buf[y][x] = col

    # Buffer any accidental w0-w5 vertical adjacency across the top seam
    for y in range(64):
        for x in range(64):
            if buf[y][x] == w5 and buf[(y - 1) % 64][x] in (w0, w1):
                buf[y][x] = w4

    # Subtle gurney wheel & shoe rubber scuff streaks across ward tiles (`들것 바퀴 흔적`)
    scuff_strokes = [
        # Twin parallel gurney wheel tracks drifting across two tiles
        [(11, 13), (12, 13), (13, 14), (14, 14), (15, 14), (16, 15), (17, 15)],
        [(11, 17), (12, 17), (13, 18), (14, 18), (15, 18), (16, 19), (17, 19)],
        # Secondary faint corridor scuff arc
        [(40, 29), (41, 29), (42, 28), (43, 28), (44, 28), (45, 27)],
        # Faint heel/stretcher turn scuff in lower-left quadrant
        [(25, 47), (26, 47), (27, 48), (28, 48), (29, 49)],
        [(52, 56), (53, 56), (54, 55), (55, 55)],
    ]
    for stroke in scuff_strokes:
        for i, (qx, qy) in enumerate(stroke):
            xx, yy = qx % 64, qy % 64
            for ny in (-1, 0, 1):
                for nx in (-1, 0, 1):
                    bx, by = (xx + nx) % 64, (yy + ny) % 64
                    if buf[by][bx] == w5:
                        buf[by][bx] = w4
            buf[yy][xx] = w1 if (1 <= i <= len(stroke) - 2 and i % 2 == 1) else w2
            if buf[(yy + 1) % 64][xx] == w4:
                buf[(yy + 1) % 64][xx] = w3

    return buf_to_img(buf)


# ==============================================================================
# 5. oz-ter-shrine-wood.png (64x64)
#    darkwood + wood adjacent cross tones #462a28..#7e5536 — aged Korean wooden
#    shrine maru planks in 8px courses (dL <= 17.0, adj <= 2.5)
# ==============================================================================


def make_shrine_wood() -> Image.Image:
    m0 = c("darkwood", 3)  # #462a28 L=31.94 (plank seam / butt joint)
    m1 = c("wood", 2)      # #4a2e2c L=33.47 (soot-aged bevel shadow / knot core)
    m2 = c("darkwood", 4)  # #5c3a30 L=38.58 (deep aged maru plank body A)
    m3 = c("wood", 3)      # #633f2e L=40.52 (warm aged maru plank body B)
    m4 = c("darkwood", 5)  # #744e3c L=46.12 (foot-polished grain streak)
    m5 = c("wood", 4)      # #7e5536 L=48.70 (partial top-edge highlight & grain crest)

    grain = smooth_torus_field(64, 64, 2503, rx=6, ry=1)
    soot = smooth_torus_field(64, 64, 2531, rx=4, ry=2)
    buf: list[list[RGBA]] = [[m3] * 64 for _ in range(64)]

    # 8 courses of 8px height = 64px, shifted by y_off=3 (joints at y=2,10,18,26,34,42,50,58)
    # Staggered Korean shrine maru boards (all vertical butt joints strictly off 0,16,32,48!)
    plank_rows = [
        (7, [34, 30]),
        (25, [30, 34]),
        (13, [28, 36]),
        (35, [34, 30]),
        (9, [36, 28]),
        (27, [30, 34]),
        (19, [34, 30]),
        (5, [28, 36]),
    ]

    for y in range(64):
        ry = (y - 3) % 64
        ci = ry // 8
        sy = ry % 8
        x_off, widths = plank_rows[ci]
        for x in range(64):
            rx = (x - x_off) % 64
            bi = 0 if rx < widths[0] else 1
            bx = rx if bi == 0 else rx - widths[0]
            bw = widths[bi]
            b_hash = h32(ci, bi, 211)
            warm_board = (b_hash % 3 != 0)
            g = grain[y][x]
            st = soot[y][x]

            if sy == 7:
                # Continuous crisp horizontal plank seam in m0/m1 (only 1.53 dL apart -> zero dashed look!)
                col = m0 if (bx <= 1 or (x + ci * 3) % 3 != 0) else m1
            elif bx == 0:
                # Staggered vertical plank butt-joint (우물마루/장마루 이음매)
                col = m0 if sy in (1, 2, 5, 6) else m1
            elif bx == 1:
                col = m2
            elif sy == 0 and 2 <= bx <= bw - 2:
                # Partial top-edge highlight in m4/m5 (~6% of total pixels in m5)
                if warm_board and 5 <= bx <= bw - 7 and g > 0.04:
                    col = m5
                else:
                    col = m4 if warm_board else m3
            elif sy == 1:
                col = m4 if (warm_board and g > 0.08) else m3
            elif sy == 6:
                col = m2 if st > -0.32 else m1
            else:
                # Calm elongated horizontal wood grain + subtle candle-soot patina
                streak = math.sin(TAU * (x + (b_hash % 19)) / 32.0 + ci * 1.1)
                v = 0.72 * g + 0.28 * streak
                if st < -0.56:
                    col = m1 if v < -0.22 else m2
                elif warm_board:
                    if v > 0.48 and sy == 2:
                        col = m5
                    elif v > 0.18:
                        col = m4
                    elif v < -0.26:
                        col = m2
                    else:
                        col = m3
                else:
                    if v > 0.30:
                        col = m4
                    elif v > -0.18:
                        col = m3
                    else:
                        col = m2
            buf[y][x] = col

    # 3 organic grain-wrapped wood knots (NOT repetitive mechanical dots!)
    knots = [(18, 14), (47, 30), (29, 54)]
    for kx, ky in knots:
        buf[ky % 64][kx % 64] = m0
        buf[ky % 64][(kx + 1) % 64] = m1
        for dx in (-2, -1, 2, 3):
            buf[ky % 64][(kx + dx) % 64] = m2
        for dx in (-1, 0, 1, 2):
            buf[(ky - 1) % 64][(kx + dx) % 64] = m3
            buf[(ky + 1) % 64][(kx + dx) % 64] = m2

    # Smooth out direct m0 <-> m5 vertical seam jumps via m1 (keeping seam continuous!)
    for y in range(64):
        for x in range(64):
            if buf[y][x] == m5 and buf[(y - 1) % 64][x] == m0:
                buf[(y - 1) % 64][x] = m1

    return buf_to_img(buf)


# ==============================================================================
# 6. oz-ter-stagnant-canal.png (64x64, blocked)
#    adjacent `midori` / `teal` dark-mid steps — murky dark-teal stagnant
#    drainage canal water (dL <= 16.0, adj <= 2.0)
# ==============================================================================


def make_stagnant_canal() -> Image.Image:
    c0 = c("midori", 0)  # #12222c L=24.27 (deep murky silt trough)
    c1 = c("teal", 0)    # #0c2a34 L=26.77 (dark stagnant blue-teal depth)
    c2 = c("midori", 1)  # #1c3638 L=31.30 (turbid dark-teal canal water base)
    c3 = c("teal", 1)    # #144a50 L=37.74 (stagnant dark-teal slow swell)
    c4 = c("midori", 2)  # #2a4e48 L=39.48 (murky olive-teal scum & horizontal ripple glint)

    f_flow = smooth_torus_field(64, 64, 2609, rx=6, ry=1)
    f_eddy = smooth_torus_field(64, 64, 2633, rx=4, ry=1)

    buf: list[list[RGBA]] = [[c2] * 64 for _ in range(64)]
    for y in range(64):
        for x in range(64):
            # Pure 3/4 horizontal slow stagnant water swells (gently sinuous in x, never diagonal stripes!)
            phase_x = 0.85 * math.sin(TAU * x / 64.0 + 0.5) + 0.40 * math.sin(TAU * 2.0 * x / 64.0 + 1.9)
            swell = (
                0.52 * math.sin(TAU * 3.0 * y / 64.0 + phase_x)
                + 0.24 * math.sin(TAU * 5.0 * y / 64.0 - 0.6 * phase_x + 1.3)
                + 0.42 * f_flow[y][x]
                + 0.22 * f_eddy[y][x]
            )
            if swell < -0.58:
                buf[y][x] = c0
            elif swell < -0.16:
                buf[y][x] = c1
            elif swell < 0.36:
                buf[y][x] = c2
            elif swell < 0.72:
                buf[y][x] = c3
            else:
                buf[y][x] = c4

    buf = clean_orphans(buf, passes=2)

    # Crisp Beodeul horizontal stagnant ripple glints & algae-film wisps (smooth 4-7px horizontal runs)
    ripples = [
        (7, 6, 6), (31, 9, 5), (50, 5, 5),
        (15, 18, 7), (40, 21, 5), (56, 19, 4),
        (5, 31, 6), (25, 34, 6), (47, 30, 6),
        (13, 44, 5), (35, 47, 7), (54, 43, 4),
        (9, 57, 6), (30, 59, 5), (49, 56, 5),
    ]
    for rx0, ry0, rlen in ripples:
        for dx in range(-1, rlen + 1):
            for dy in (-1, 0, 1):
                xx, yy = (rx0 + dx) % 64, (ry0 + dy) % 64
                if buf[yy][xx] in (c0, c1):
                    buf[yy][xx] = c2
        for i in range(rlen):
            xx = (rx0 + i) % 64
            buf[ry0 % 64][xx] = c4 if (1 <= i <= rlen - 2) else c3
            buf[(ry0 + 1) % 64][xx] = c3 if (1 <= i <= rlen - 2) else c2

    # Ensure c0 (#12222c) never directly touches c4 (#2a4e48) or c3 (#144a50)
    for y in range(64):
        for x in range(64):
            if buf[y][x] in (c3, c4):
                for nx, ny in (((x - 1) % 64, y), ((x + 1) % 64, y), (x, (y - 1) % 64), (x, (y + 1) % 64)):
                    if buf[ny][nx] == c0:
                        buf[ny][nx] = c1

    return buf_to_img(buf)


SPECS: list[tuple[str, object, float, float]] = [
    ("oz-ter-alley-asphalt.png", make_alley_asphalt, 15.0, 1.9),
    ("oz-ter-quarantine-pave.png", make_quarantine_pave, 16.5, 2.4),
    ("oz-ter-shrine-earth.png", make_shrine_earth, 15.0, 2.0),
    ("oz-ter-ward-tile.png", make_ward_tile, 16.0, 2.2),
    ("oz-ter-shrine-wood.png", make_shrine_wood, 17.0, 2.5),
    ("oz-ter-stagnant-canal.png", make_stagnant_canal, 16.0, 2.0),
]


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate G20 occult-zombie 64x64 Beodeul terrains.")
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    args = ap.parse_args()

    import shutil
    import tempfile

    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    with tempfile.TemporaryDirectory(prefix="stage_g20_") as tmp_s:
        stage_dir = Path(tmp_s)
        staged: list[tuple[Path, Path]] = []
        for fname, fn, cap_dl, cap_adj in SPECS:
            im = fn()
            stg_path = stage_dir / fname
            im.save(stg_path, format="PNG")
            rep = verify_sprite(
                stg_path,
                allowed,
                forbid_pure_black=True,
                max_oklab_dl=cap_dl,
                max_adj_dl=cap_adj,
            )
            seam_dl = torus_seam_adj_dl(im)
            status = "OK" if (rep.ok and rep.opaque_pixels == 4096 and seam_dl <= cap_adj * 1.35) else "FAIL"
            print(
                f"[{status}] {fname:28s} {rep.width}x{rep.height} "
                f"op={rep.opaque_pixels} col={rep.unique_colors} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} blk={rep.pure_black_pixels} "
                f"dL={rep.oklab_dl_span:.2f}/{cap_dl:.1f} adj={rep.adj_oklab_dl:.2f}/{cap_adj:.1f} "
                f"seam={seam_dl:.2f}"
            )
            if status != "OK":
                raise SystemExit(f"Verification failed for {fname}: {rep.errors}")
            staged.append((stg_path, out_dir / fname))

        for stg_path, dest_path in staged:
            shutil.copy2(stg_path, dest_path)


if __name__ == "__main__":
    main()
