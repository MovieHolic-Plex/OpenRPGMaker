#!/usr/bin/env python3
"""Joseon/Baram OGv2 Village, Courtyard, Capital Paving & Farmland Grounds (6x 64x64).

Produces 6 toroidal-seamless 64x64 (`4x4` 16px-tile) opaque RGBA PNGs in
`tiledata/joseon-ogv2/terrains-village/pieces/`, strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, #000000=0`)
with strict Beodeul low-contrast terrain caps (`dL <= 20.0`, `adj <= 3.2`)
and zero 16px grid harmonics.
"""
from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"

sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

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


def h32(x: int, y: int, s: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + s * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def _mode64(x: int, y: int, kx: int, ky: int, phase: float) -> float:
    """Toroidal 64x64 wave strictly forbidding any 16px tile harmonic (k % 4 == 0)."""
    if (kx != 0 and kx % 4 == 0) or (ky != 0 and ky % 4 == 0):
        raise ValueError(f"Forbidden 16px harmonic ({kx}, {ky})")
    return math.sin(TAU * (kx * x + ky * y) / 64.0 + phase)


def _brush_grain(w: int, h: int, seed: int, rx: int = 3, ry: int = 1) -> list[list[float]]:
    """Toroidal separable triangle-kernel brushed grain producing calm 2-4px clusters."""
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


def make_dirt_road() -> Image.Image:
    """1. js-trn-dirt-road (64x64): 조선 다진 흙길 (dL <= 15, adj <= 2.2)."""
    e0 = c("earth", 1)  # #7e5c44 L=50.4 packed wheel/foot impression shade
    e1 = c("earth", 2)  # #8d6b4f L=55.4 worn moist roadbed
    e2 = c("cedar", 3)  # #9a7048 L=57.9 warm Korean yellow-brown loam
    e3 = c("earth", 3)  # #9c7a5a L=60.5 main tamped earth body
    e4 = c("earth", 4)  # #a98866 L=64.9 sunlit compacted crown

    # Multi-scale horizontal-brushed soil grain (2-5px clusters, zero giant sine/camo blobs!)
    g_med = _brush_grain(64, 64, seed=7103, rx=3, ry=1)
    g_fine = _brush_grain(64, 64, seed=7129, rx=2, ry=1)
    g_soft = _brush_grain(64, 64, seed=7151, rx=5, ry=2)
    im = Image.new("RGBA", (64, 64), e2)
    px = im.load()

    for y in range(64):
        for x in range(64):
            # Subtle horizontal foot/cart compaction without giant contour splotches
            drift = 0.12 * _mode64(x, y, 1, 3, 0.5) + 0.08 * _mode64(x, y, 2, -3, 1.9)
            v = 0.50 * g_med[y][x] + 0.32 * g_fine[y][x] + 0.24 * g_soft[y][x] + drift
            if v < -0.25:
                px[x, y] = e0
            elif v < -0.07:
                px[x, y] = e1
            elif v < 0.09:
                px[x, y] = e2
            elif v < 0.26:
                px[x, y] = e3
            else:
                px[x, y] = e4

    # Irregular non-grid tamped earth clods & shallow wheel-scuff streaks (3-4px wide, zero grid)
    scuffs = [
        (5, 4), (19, 8), (35, 5), (51, 9),
        (11, 17), (28, 21), (44, 16), (59, 22),
        (3, 31), (16, 35), (32, 30), (48, 36), (61, 33),
        (9, 46), (24, 50), (41, 45), (55, 51),
        (14, 59), (33, 61), (49, 58),
    ]
    for idx, (sx, sy) in enumerate(scuffs):
        if idx % 3 == 0:
            _stamp_wrap(px, 64, 64, sx, sy, [
                (0, 0, e4), (1, 0, e4), (2, 0, e3), (3, 0, e3),
                (0, 1, e1), (1, 1, e0), (2, 1, e1),
            ])
        elif idx % 3 == 1:
            _stamp_wrap(px, 64, 64, sx, sy, [
                (0, 0, e3), (1, 0, e4), (2, 0, e4),
                (1, 1, e1), (2, 1, e0), (3, 1, e1),
            ])
        else:
            _stamp_wrap(px, 64, 64, sx, sy, [
                (0, 0, e4), (1, 0, e3),
                (0, 1, e1), (1, 1, e1),
            ])
    return im


def make_courtyard() -> Image.Image:
    """2. js-trn-courtyard (64x64): 한옥 마당 고운 황토 (dL <= 14, adj <= 2.0)."""
    c0 = c("cedar", 4)  # #b88e5c L=66.7 soft broom-groove ochre shade
    c1 = c("earth", 5)  # #b89a78 L=69.8 compacted fine masato base
    c2 = c("cha", 6)    # #d0a068 L=72.8 warm golden hanok courtyard ochre
    c3 = c("cedar", 5)  # #d2ac78 L=75.5 sunlit swept yellow-ochre sand
    c4 = c("cream", 3)  # #cdbd92 L=78.5 pale sun-warmed quartz sand crest

    # Finely swept horizontal masato sand grain + subtle ssaribi broom comb lines
    g_sweep = _brush_grain(64, 64, seed=7207, rx=5, ry=1)
    g_fine = _brush_grain(64, 64, seed=7229, rx=2, ry=1)
    im = Image.new("RGBA", (64, 64), c2)
    px = im.load()

    for y in range(64):
        for x in range(64):
            # 11 delicate curved ssaribi broom strokes across 64px (~5.8px pitch, non-16px harmonic)
            arc = y + 1.4 * _mode64(x, 0, 1, 0, 0.4) + 0.7 * _mode64(x, 0, 2, 0, 1.8)
            comb = math.sin(TAU * (11.0 * arc) / 64.0 + 0.5)
            drift = 0.12 * _mode64(x, y, 1, 2, 1.1) + 0.08 * _mode64(x, y, -2, 3, 2.2)
            v = 0.48 * g_sweep[y][x] + 0.28 * g_fine[y][x] + 0.16 * comb + drift
            if v < -0.24:
                px[x, y] = c0
            elif v < -0.07:
                px[x, y] = c1
            elif v < 0.10:
                px[x, y] = c2
            elif v < 0.26:
                px[x, y] = c3
            else:
                px[x, y] = c4

    # Delicate swept quartz-sand glints (2-3px horizontal wisps, 1-step contrast)
    glints = [
        (8, 6), (27, 10), (49, 5), (60, 12),
        (15, 22), (36, 19), (54, 25),
        (5, 38), (23, 41), (43, 36), (58, 43),
        (13, 54), (32, 58), (50, 53),
    ]
    for gx, gy in glints:
        _stamp_wrap(px, 64, 64, gx, gy, [
            (0, 0, c4), (1, 0, c4), (2, 0, c3),
            (0, 1, c2), (1, 1, c1),
        ])
    return im


def make_stone_avenue() -> Image.Image:
    """3. js-trn-stone-avenue (64x64): 국내성 화강암 석판 길 (lane ramp, dL <= 17, adj <= 2.6)."""
    l0 = c("lane", 0)  # #6f6a7c L=53.5 deep T-joint pocket
    l1 = c("lane", 1)  # #7c7786 L=57.7 1px granite grout (1 step darker than l2)
    l2 = c("lane", 2)  # #85808d L=60.7 weathered granite lower mid
    l3 = c("lane", 3)  # #8d8894 L=63.3 main granite flagstone body
    l4 = c("lane", 4)  # #969199 L=66.2 sunlit granite grain & soft lip
    l5 = c("lane", 5)  # #a09ba1 L=69.6 partial top-lip sunlit highlight

    # 8 Beodeul 8px-high stone courses shifted by y_off=3 (joints at y=2,10,18,26,34,42,50,58;
    # non-16px-repeating staggered slab widths across all 8 courses)
    course_specs = [
        (5, [18, 15, 17, 14]),
        (14, [15, 18, 14, 17]),
        (2, [17, 14, 19, 14]),
        (11, [14, 17, 15, 18]),
        (21, [19, 14, 16, 15]),
        (8, [16, 17, 14, 17]),
        (26, [15, 19, 15, 15]),
        (17, [17, 15, 18, 14]),
    ]

    grain = _brush_grain(64, 64, seed=7309, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), l3)
    px = im.load()

    for y in range(64):
        ry = (y - 3) % 64
        ci = ry // 8
        sy = ry % 8
        x_off, ws = course_specs[ci]
        w_wave = 0.55 * _mode64(0, y, 0, 3, 0.9)

        for x in range(64):
            rx = (x - x_off) % 64
            si = 0
            sx = rx
            for j, sw in enumerate(ws):
                if sx < sw:
                    si = j
                    break
                sx -= sw
            sw = ws[si]
            s_hash = h32(ci, si, 731)
            g = grain[y][x] + 0.22 * _mode64(x, y, 2, 3, 1.4) + 0.14 * w_wave

            if sy == 7:
                # 1px horizontal mortar seam: 1 step darker (l1), tiny T-joint accent (l0),
                # occasional weathered bridge (l2)
                if sx == 0 and (s_hash & 1) == 0:
                    col = l0
                elif (sx + ci * 3) % 11 == 5:
                    col = l2
                else:
                    col = l1
            elif sx == 0:
                # 1px vertical staggered joint: 1 step darker (l1)
                col = l0 if (sy == 6 and (s_hash & 3) == 0) else (l2 if sy == 3 else l1)
            elif sy == 0 and 2 <= sx <= sw - 3:
                # Partial top-lip highlight (~6% of pixels, never a 4-sided box)
                span_hi = (s_hash % 5) + 2
                if 2 <= sx <= 2 + span_hi:
                    col = l5 if (s_hash % 3 != 0) else l4
                elif sx <= sw - 5 and g > -0.05:
                    col = l4
                else:
                    col = l3
            else:
                slab_bias = ((s_hash >> 3) % 3) - 1  # -1, 0, +1
                v = g + 0.16 * slab_bias
                if v < -0.22:
                    col = l2
                elif v < 0.24:
                    col = l3
                else:
                    col = l4
            px[x, y] = col

    return im


def make_palace_court() -> Image.Image:
    """4. js-trn-palace-court (64x64): 궁궐 박석 마당 (broad bakseok slabs, dL <= 16, adj <= 2.4)."""
    p0 = c("concrete", 3)   # #908a94 L=63.3 calm recessed bakseok seam
    p1 = c("pavement", 4)   # #948e98 L=64.7 soft secondary joint / edge shade
    p2 = c("flagstone", 4)  # #9c9a82 L=68.1 weathered warm granite grain
    p3 = c("stone", 4)      # #aa9a94 L=69.8 main warm palace granite body
    p4 = c("concrete", 4)   # #b0aaa6 L=73.6 sunlit pale granite slab
    p5 = c("flagstone", 5)  # #bab8a0 L=77.3 subtle chiseled top-lip highlight

    # 5 broad courses summing to 64px (zero 16px vertical harmonic!), shifted by y_off=5
    heights = [13, 13, 12, 13, 13]
    row_specs = [
        (6, [22, 20, 22]),
        (17, [21, 23, 20]),
        (3, [23, 20, 21]),
        (14, [20, 22, 22]),
        (25, [22, 21, 21]),
    ]

    grain = _brush_grain(64, 64, seed=7411, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), p3)
    px = im.load()

    for y in range(64):
        ry = (y - 5) % 64
        ci = 0
        rem = ry
        for i, ch in enumerate(heights):
            if rem < ch:
                ci = i
                break
            rem -= ch
        sy = rem
        ch = heights[ci]
        x_off, ws = row_specs[ci]

        for x in range(64):
            rx = (x - x_off) % 64
            si = 0
            sx = rx
            for j, sw in enumerate(ws):
                if sx < sw:
                    si = j
                    break
                sx -= sw
            sw = ws[si]
            s_hash = h32(ci, si, 887)

            # Subtle hand-hewn chisel texture inside each broad bakseok slab
            chisel = 0.18 * _mode64(x, y, 3, -2, 0.8) + 0.22 * _mode64(x, y, 1, 3, 2.0)
            g = 0.62 * grain[y][x] + chisel

            if sy == ch - 1:
                if sx == 0:
                    col = p0
                elif (sx + ci * 5) % 9 in (3, 4):
                    col = p1
                else:
                    col = p0 if (sx % 4 != 2) else p1
            elif sx == 0:
                col = p0 if sy in (0, ch - 2) else (p2 if sy == ch // 2 else p1)
            elif sy == 0 and 2 <= sx <= sw - 3:
                if 3 <= sx <= 8 and (s_hash % 3 != 0):
                    col = p5
                elif sx <= sw - 6:
                    col = p4
                else:
                    col = p3
            elif sy == ch - 2 and 1 <= sx <= sw - 2:
                col = p2 if g < 0.08 else p3
            else:
                warm = (s_hash & 1) == 0
                if g < -0.22:
                    col = p2
                elif g < 0.16:
                    col = p3 if warm else p2
                elif g < 0.36:
                    col = p4 if not warm else p3
                else:
                    col = p4
            px[x, y] = col

    return im


def make_rice_paddy() -> Image.Image:
    """5. js-trn-rice-paddy (64x64): 조선 모 논 (shallow paddy water + seedling rows, dL <= 19, adj <= 3.0)."""
    w0 = c("midori", 3)  # #3d6a5a L=48.0 calm submerged paddy root reflection
    w1 = c("tile", 3)    # #546a88 L=50.8 shallow sky-reflecting paddy water base
    w2 = c("kawara", 4)  # #6a7592 L=54.5 soft slate-sky water mid
    w3 = c("tile", 4)    # #7088a0 L=60.8 tranquil horizontal water ripple glint

    g0 = c("lawn", 2)    # #3d7b39 L=52.5 submerged rice seedling stem
    g1 = c("lawn", 3)    # #4b8c3c L=57.8 young green rice leaf
    g2 = c("midori", 4)  # #588868 L=58.3 celadon-green outer blade
    g3 = c("lawn", 4)    # #5c9c3d L=62.8 sunlit rice shoot tip

    # Calm horizontal mirror-water brush grain (eliminates diagonal camo patches!)
    g_horiz = _brush_grain(64, 64, seed=7517, rx=6, ry=1)
    g_rip = _brush_grain(64, 64, seed=7541, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), w1)
    px = im.load()

    for y in range(64):
        for x in range(64):
            rip = 0.14 * _mode64(x, y, 1, 3, 0.6) + 0.10 * _mode64(x, y, 2, -3, 1.9)
            v = 0.56 * g_horiz[y][x] + 0.30 * g_rip[y][x] + rip
            if v < -0.24:
                px[x, y] = w0
            elif v < 0.06:
                px[x, y] = w1
            elif v < 0.27:
                px[x, y] = w2
            else:
                px[x, y] = w3

    # Subtle horizontal sky-reflection streaks across calm flooded paddy channels
    water_glints = [
        (7, 11, 5), (34, 10, 4), (52, 11, 5),
        (16, 21, 5), (44, 21, 4),
        (4, 32, 5), (29, 31, 4), (54, 32, 4),
        (12, 43, 5), (39, 42, 5),
        (22, 53, 4), (49, 53, 5),
        (9, 62, 4), (36, 63, 5),
    ]
    for wx, wy, wlen in water_glints:
        for i in range(wlen):
            px[(wx + i) % 64, wy % 64] = w3 if (1 <= i <= wlen - 2) else w2

    # 6 neat horizontal rice seedling rows across 64px (spacings 11,10,11,11,10,11 = 64 -> non-16px!)
    row_ys = [5, 16, 26, 37, 48, 58]
    col_xs = [4, 13, 22, 31, 40, 49, 58]  # 7 tufts per row (~9.1px pitch, non-16px!)

    for r_idx, ry in enumerate(row_ys):
        row_shift = (r_idx * 2) % 6
        for c_idx, base_x in enumerate(col_xs):
            jitter_x = (h32(c_idx, r_idx, 7523) % 2)
            cx = (base_x + row_shift + jitter_x) % 64
            cy = ry
            tall = ((c_idx + r_idx) % 2 == 0)
            pts = [
                # Calm submerged reflection + water meniscus ring around shoot
                (0, 1, w0), (1, 1, w0), (-1, 1, w1), (2, 1, w2),
                (-2, 0, w2), (2, 0, w3),
                # Submerged stem + splayed tender green rice blades
                (0, 0, g0), (1, 0, g0),
                (-1, 0, g2),
                (-1, -1, g1), (0, -1, g3), (1, -1, g1), (2, -1, g2),
            ]
            if tall:
                pts.extend([(0, -2, g3), (1, -2, g1)])
            else:
                pts.extend([(-1, -2, g2), (0, -2, g1)])
            _stamp_wrap(px, 64, 64, cx, cy, pts)

    return im


def make_crop_field() -> Image.Image:
    """6. js-trn-crop-field (64x64): 조선 밭이랑 (plowed earth furrows + tender sprouts, dL <= 17, adj <= 2.6)."""
    d0 = c("earth", 1)  # #7e5c44 L=50.4 damp plowed furrow trough (고랑)
    d1 = c("earth", 2)  # #8d6b4f L=55.4 shaded furrow slope
    d2 = c("cedar", 3)  # #9a7048 L=57.9 warm tilled Korean soil flank
    d3 = c("earth", 3)  # #9c7a5a L=60.5 sunlit ridge shoulder (이랑)
    d4 = c("earth", 4)  # #a98866 L=64.9 dry sunlit ridge crest

    s0 = c("lawn", 2)   # #3d7b39 L=52.5 sprout stem shadow
    s1 = c("lawn", 3)   # #4b8c3c L=57.8 tender green cotyledon leaf
    s2 = c("moss", 3)   # #768644 L=58.5 warm olive sprout leaf
    s3 = c("lawn", 4)   # #5c9c3d L=62.8 sunlit sprout tip

    # 6 horizontal plowed ridges across 64px (heights 11,10,11,11,10,11 = 64 -> zero 16px harmonic!)
    heights = [11, 10, 11, 11, 10, 11]
    starts = [4]
    for h in heights[:-1]:
        starts.append((starts[-1] + h) % 64)

    grain = _brush_grain(64, 64, seed=7607, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), d2)
    px = im.load()

    for y in range(64):
        for x in range(64):
            # Subtle hand-hoed organic ridge undulation (kx=1,2 -> zero 16px harmonic)
            wob = round(0.65 * _mode64(x, 0, 1, 0, 0.7) + 0.35 * _mode64(x, 0, 2, 0, 2.1))
            ry = (y - 4 + wob) % 64
            ci = 0
            rem = ry
            for i, ch in enumerate(heights):
                if rem < ch:
                    ci = i
                    break
                rem -= ch
            sy = rem
            ch = heights[ci]
            g = grain[y][x] + 0.20 * _mode64(x, y, 3, 1, 1.3)

            if sy >= ch - 2:
                # Furrow trough (고랑)
                col = d0 if (sy == ch - 1 and g < 0.18) else d1
            elif sy in (0, ch - 3):
                # Lower slopes into furrow
                col = d1 if g < -0.05 else d2
            elif sy in (2, 3):
                # Sunlit plowed ridge crown (이랑 마루)
                col = d4 if g > -0.08 else d3
            elif sy in (1, 4):
                # Warm tilled upper ridge shoulders
                col = d3 if g > -0.10 else d2
            else:
                col = d2 if g > -0.22 else d1
            px[x, y] = col

    # Subtle tender 2-leaf sprouts planted along the 6 sunlit ridge crowns
    sprout_xs = [5, 14, 23, 32, 41, 50, 59]
    for r_idx, r_start in enumerate(starts):
        crown_y = (r_start + 2) % 64
        x_shift = (r_idx * 3) % 7
        for s_idx, bx in enumerate(sprout_xs):
            sx = (bx + x_shift) % 64
            wob = round(0.65 * _mode64(sx, 0, 1, 0, 0.7) + 0.35 * _mode64(sx, 0, 2, 0, 2.1))
            sy = (crown_y - wob) % 64
            if (s_idx + r_idx) % 2 == 0:
                _stamp_wrap(px, 64, 64, sx, sy, [
                    (-1, 0, s1), (0, 0, s3), (1, 0, s2),
                    (0, 1, s0), (1, 1, d1),
                ])
            else:
                _stamp_wrap(px, 64, 64, sx, sy, [
                    (-1, 0, s2), (0, 0, s1), (1, 0, s3),
                    (0, 1, s0),
                ])

    return im


def _wrap_seam_adj_dl(im: Image.Image) -> float:
    """Verify toroidal boundary (x=63<->0, y=63<->0) mean OKLab |dL|."""
    from objectgen_v2.palette import _rgb_to_oklab_l100

    px = im.load()
    w, h = im.size
    acc = 0.0
    cnt = 0
    for y in range(h):
        r0, g0, b0, _ = px[0, y]
        r1, g1, b1, _ = px[w - 1, y]
        acc += abs(_rgb_to_oklab_l100(r0, g0, b0) - _rgb_to_oklab_l100(r1, g1, b1))
        cnt += 1
    for x in range(w):
        r0, g0, b0, _ = px[x, 0]
        r1, g1, b1, _ = px[x, h - 1]
        acc += abs(_rgb_to_oklab_l100(r0, g0, b0) - _rgb_to_oklab_l100(r1, g1, b1))
        cnt += 1
    return acc / cnt


def main() -> None:
    if PIECES_DIR.exists():
        shutil.rmtree(PIECES_DIR)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    targets = [
        ("js-trn-dirt-road", make_dirt_road, 15.0, 2.2),
        ("js-trn-courtyard", make_courtyard, 14.0, 2.0),
        ("js-trn-stone-avenue", make_stone_avenue, 17.0, 2.6),
        ("js-trn-palace-court", make_palace_court, 16.0, 2.4),
        ("js-trn-rice-paddy", make_rice_paddy, 19.0, 3.0),
        ("js-trn-crop-field", make_crop_field, 17.0, 2.6),
    ]

    for stem, fn, cap_dl, cap_adj in targets:
        im = fn()
        out_png = PIECES_DIR / f"{stem}.png"
        im.save(out_png, optimize=True)
        rep = verify_sprite(
            out_png,
            pal,
            forbid_pure_black=True,
            max_oklab_dl=cap_dl,
            max_adj_dl=cap_adj,
        )
        seam_adj = _wrap_seam_adj_dl(im)
        if not rep.ok or rep.opaque_pixels != 64 * 64 or (im.width, im.height) != (64, 64):
            raise RuntimeError(f"{stem} failed per-item strict verify: {rep.errors}")
        if seam_adj > cap_adj:
            raise RuntimeError(f"{stem} toroidal wrap seam adj {seam_adj:.2f} > {cap_adj:.2f}")
        print(
            f"[PASS] {out_png.name:28s} 64x64 colors={rep.unique_colors:2d} "
            f"dL={rep.oklab_dl_span:4.1f}/{cap_dl:4.1f} "
            f"adj={rep.adj_oklab_dl:4.2f}/{cap_adj:4.2f} "
            f"seam_adj={seam_adj:4.2f} pv={rep.palette_violations} av={rep.alpha_violations}"
        )


if __name__ == "__main__":
    main()
