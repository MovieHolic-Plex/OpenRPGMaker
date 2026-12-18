#!/usr/bin/env python3
"""OGv2 Gold Wave 1+2 — Worker G11: hunter-gate Beodeul-Standard Ground Terrains (ONLY 6 sprites).

Produces 6 full-bleed toroidal-seamless (`mod 64`) 64x64 (`4x4`, 100% opaque) ground
terrain PNGs strictly locked to `harness/object-gen-v2/palettes/hunter-gate.json`
(`pv=0`, `av=0`, `pure_black=0`, `oklab_dl_span <= 20.0`, `adj_oklab_dl <= 3.2`):

  1. hg-ter-plaza-granite.png  (64x64) — `lane` ramp (#6f6a7c..#a09ba1), 8px-course large granite slabs
  2. hg-ter-city-asphalt.png   (64x64) — `tarmac` ramp (#3a3848..#615f6e), calm urban asphalt weave (adj <= 1.8)
  3. hg-ter-abyss-slate.png    (64x64) — `asphalt`/`tarmac` calm dark basalt dungeon flagstones, 8px courses
  4. hg-ter-mana-cavern.png    (64x64) — `kawara`/`tile` adjacent low-contrast blue-slate cavern floor (dL <= 17, adj <= 2.4)
  5. hg-ter-void-fissure.png   (64x64) — deep abyssal mana-void liquid in adjacent `navy` steps (dL <= 18, adj <= 2.2)
  6. hg-ter-guild-marble.png   (64x64) — `coolwhite`/`white` upper adjacent tones (#c4cad6..#eef2f2, dL <= 12.0), 16x16 bevel marble
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import _rgb_to_oklab_l100, load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
DEFAULT_STAGE_DIR = ROOT / "tiledata" / "hunter-gate" / "ogv2-w12" / "_stage_g11"

TAU = 2.0 * math.pi
RGBA = tuple[int, int, int, int]


def _load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


RAMPS = _load_ramps(PALETTE_PATH)


def c(ramp: str, idx: int) -> RGBA:
    return RAMPS[ramp][idx]


def h32(x: int, y: int, seed: int = 0) -> int:
    """Deterministic hash (caller supplies mod-wrapped coordinates for toroidal continuity)."""
    n = (x * 374761393 + y * 668265263 + seed * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def _brush_grain(w: int, h: int, seed: int, rx: int = 3, ry: int = 1) -> list[list[float]]:
    """Toroidal-seamless separable triangular kernel grain (clustered 2~4px runs, zero 1px pepper)."""
    raw = [[(h32(x % w, y % h, seed) / 2147483647.5) - 1.0 for x in range(w)] for y in range(h)]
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


def _stamp_wrap(px, cx: int, cy: int, pts: list[tuple[int, int, RGBA]]) -> None:
    for dx, dy, col in pts:
        px[(cx + dx) % 64, (cy + dy) % 64] = col


def _cushion_ramp_jumps(im: Image.Image, ordered_ramp: list[RGBA], max_step: int = 1) -> None:
    """Toroidally soften abrupt >max_step adjacent color jumps using intermediate ramp steps."""
    idx_map = {col: i for i, col in enumerate(ordered_ramp)}
    px = im.load()
    for _ in range(3):
        updates: list[tuple[int, int, int]] = []
        for y in range(64):
            for x in range(64):
                ci = idx_map[px[x, y]]
                for nx, ny in (((x + 1) % 64, y), ((x - 1) % 64, y), (x, (y + 1) % 64), (x, (y - 1) % 64)):
                    ni = idx_map[px[nx, ny]]
                    if ni - ci > max_step:
                        ci = max(ci, ni - max_step)
                if ci != idx_map[px[x, y]]:
                    updates.append((x, y, ci))
        if not updates:
            break
        for x, y, ci in updates:
            px[x, y] = ordered_ramp[ci]


# ==============================================================================
# 1. hg-ter-plaza-granite.png — `lane` ramp (#6f6a7c..#a09ba1), 8px courses
# ==============================================================================

def make_plaza_granite() -> Image.Image:
    """Beodeul 8px-course large architectural granite plaza slabs with subtle top-lip highlight & 1-step joint."""
    l0 = c("lane", 0)  # #6f6a7c L=53.5 (T-intersection accent)
    l1 = c("lane", 1)  # #7c7786 L=57.9 (1-step recessed mortar joint & lower edge shade)
    l2 = c("lane", 2)  # #85808d L=60.9 (dressed granite lower-mid body)
    l3 = c("lane", 3)  # #8d8894 L=63.5 (dressed granite main slab body)
    l4 = c("lane", 4)  # #969199 L=66.3 (upper granite mineral cluster / soft lip shoulder)
    l5 = c("lane", 5)  # #a09ba1 L=69.6 (partial top-lip bevel highlight, ~6% of pixels)

    courses: list[tuple[int, list[int]]] = [
        (5, [22, 20, 22]),
        (17, [20, 24, 20]),
        (28, [24, 18, 22]),
        (9, [19, 23, 22]),
        (21, [22, 22, 20]),
        (3, [21, 20, 23]),
        (14, [23, 21, 20]),
        (25, [20, 22, 22]),
    ]
    grain = _brush_grain(64, 64, seed=7101, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), l3)
    px = im.load()

    for y in range(64):
        ry = (y - 3) % 64
        ci = ry // 8
        sy = ry % 8
        x_off, widths = courses[ci]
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
            slab_h = h32(ci, si, 101)
            slab_bias = (slab_h % 3) - 1
            gv = grain[y][x]

            if sy == 7:
                if sx in (0, sw - 1):
                    col = l0
                else:
                    col = l1 if (x + ci * 5) % 11 != 0 else l2
            elif sx == 0:
                col = l0 if sy in (0, 6) else l1
            elif sy == 0 and 2 <= sx <= sw - 3:
                lip_end = sw - 4 - (slab_h % 4)
                if 2 <= sx <= lip_end and (slab_bias >= 0 or sx <= sw // 2 + 2):
                    col = l5 if (3 <= sx <= lip_end - 1) else l4
                else:
                    col = l4 if gv > -0.15 else l3
            elif sy == 6 and 1 <= sx <= sw - 1:
                col = l2 if gv < 0.18 else l3
            else:
                v = gv + 0.12 * slab_bias
                if v > 0.23:
                    col = l4
                elif v < -0.22:
                    col = l2
                else:
                    col = l3 if (slab_bias >= 0 or v > -0.04) else l2
            px[x, y] = col

    for ci, (x_off, widths) in enumerate(courses):
        acc_x = x_off
        for si, sw in enumerate(widths):
            fh = h32(ci, si, 307)
            fx = (acc_x + 5 + (fh % max(1, sw - 10))) % 64
            fy = (3 + ci * 8 + 3 + ((fh >> 4) % 2)) % 64
            if (ci + si) % 2 == 0:
                _stamp_wrap(px, fx, fy, [(0, 0, l4), (1, 0, l4), (2, 0, l3)])
            else:
                _stamp_wrap(px, fx, fy, [(0, 0, l2), (1, 0, l2), (2, 0, l3)])
            acc_x += sw
    return im


# ==============================================================================
# 2. hg-ter-city-asphalt.png — `tarmac` ramp (#3a3848..#615f6e), adj <= 1.8
# ==============================================================================

def make_city_asphalt() -> Image.Image:
    """Calm Beodeul 2~4px horizontal aggregate urban asphalt weave (zero camo blobs, adj <= 1.8)."""
    a0 = c("tarmac", 1)  # #3a3848 L=34.9 (compacted dark bitumen binder)
    a1 = c("tarmac", 2)  # #434151 L=38.4 (rolled dark tarmac body)
    a2 = c("tarmac", 3)  # #4c4a5a L=41.7 (main urban asphalt mid-tone)
    a3 = c("tarmac", 4)  # #565464 L=45.4 (crushed basalt aggregate run)
    a4 = c("tarmac", 5)  # #615f6e L=49.3 (fine sunlit quartz aggregate glint)
    ramp = [a0, a1, a2, a3, a4]

    # Tight horizontal roller aggregate grain (rx=2, ry=0 + rx=2, ry=1): crisp 2~4px asphalt stone runs, zero big splotches!
    agg_runs = _brush_grain(64, 64, seed=7207, rx=2, ry=0)
    binder = _brush_grain(64, 64, seed=7223, rx=2, ry=1)
    im = Image.new("RGBA", (64, 64), a2)
    px = im.load()

    for y in range(64):
        for x in range(64):
            v = 0.62 * agg_runs[y][x] + 0.38 * binder[y][x]
            if v < -0.34:
                col = a0
            elif v < -0.11:
                col = a1
            elif v < 0.16:
                col = a2
            elif v < 0.38:
                col = a3
            else:
                col = a4
            px[x, y] = col

    # Subtle 2px horizontal mineral flecks (flat horizontal pairs, never glowing star-crosses!)
    flecks = [
        (7, 5), (25, 9), (46, 6), (58, 14),
        (14, 21), (35, 25), (52, 22), (5, 33),
        (21, 39), (41, 36), (57, 44), (11, 52),
        (30, 56), (49, 59),
    ]
    for fx, fy in flecks:
        _stamp_wrap(px, fx, fy, [(-1, 0, a3), (0, 0, a4), (1, 0, a4), (2, 0, a3)])

    # Ultra-subtle compacted roller binder streaks (3~4px horizontal runs)
    dark_runs = [(18, 13), (44, 29), (9, 46), (37, 61)]
    for dx0, dy0 in dark_runs:
        _stamp_wrap(px, dx0, dy0, [(-1, 0, a1), (0, 0, a0), (1, 0, a0), (2, 0, a0), (3, 0, a1)])

    _cushion_ramp_jumps(im, ramp, max_step=1)
    return im


# ==============================================================================
# 3. hg-ter-abyss-slate.png — `asphalt`/`tarmac` dark basalt dungeon flagstones
# ==============================================================================

def make_abyss_slate() -> Image.Image:
    """Calm dark basalt dungeon flagstones (asphalt/tarmac), 8px courses, subtle chisel clusters."""
    s0 = c("asphalt", 1)  # #2a2838 (= tarmac[0], L=28.6) deep dungeon joint pocket
    s1 = c("tarmac", 1)   # #3a3848 (= asphalt[2], L=34.9) 1px flagstone mortar & lower edge
    s2 = c("tarmac", 2)   # #434151 (L=38.4) dark dressed basalt lower-mid facet
    s3 = c("tarmac", 3)   # #4c4a5a (= asphalt[3], L=41.7) main basalt flagstone body
    s4 = c("tarmac", 4)   # #565464 (L=45.4) chiseled top lip & dressed stone facet

    courses: list[tuple[int, list[int]]] = [
        (4, [17, 15, 18, 14]),
        (13, [14, 18, 15, 17]),
        (23, [16, 14, 19, 15]),
        (7, [18, 16, 14, 16]),
        (19, [15, 17, 16, 16]),
        (2, [17, 14, 18, 15]),
        (11, [15, 18, 14, 17]),
        (26, [16, 15, 17, 16]),
    ]
    grain = _brush_grain(64, 64, seed=7303, rx=2, ry=1)
    im = Image.new("RGBA", (64, 64), s2)
    px = im.load()

    for y in range(64):
        ry = (y - 5) % 64
        ci = ry // 8
        sy = ry % 8
        x_off, widths = courses[ci]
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
            sh = h32(ci, si, 211)
            tone = sh % 3
            gv = grain[y][x]

            if sy == 7:
                if sx == 0 or (sx == sw - 1 and sh % 2 == 0):
                    col = s0
                else:
                    col = s1 if (x + ci * 3) % 9 != 0 else s2
            elif sx == 0:
                col = s0 if sy in (0, 6) else s1
            elif sy == 0 and 1 <= sx <= sw - 2:
                lip_span = sw - 3 - (sh % 3)
                if 2 <= sx <= lip_span and tone > 0:
                    col = s4 if (sx + ci) % 5 != 0 else s3
                else:
                    col = s3 if gv > -0.20 else s2
            elif sy == 6:
                col = s1 if (sx in (1, sw - 1) and tone == 0) else s2
            else:
                if tone == 2:
                    col = s4 if gv > 0.30 else (s3 if gv > -0.18 else s2)
                elif tone == 1:
                    col = s3 if gv > -0.05 else s2
                else:
                    col = s2 if gv > -0.32 else s1
            px[x, y] = col

    for ci, (x_off, widths) in enumerate(courses):
        acc_x = x_off
        for si, sw in enumerate(widths):
            ch = h32(ci, si, 509)
            if ch % 3 != 0 and sw >= 14:
                cx = (acc_x + 4 + (ch % (sw - 9))) % 64
                cy = (5 + ci * 8 + 2 + ((ch >> 3) % 3)) % 64
                _stamp_wrap(px, cx, cy, [
                    (0, 0, s4), (1, 0, s4), (2, 0, s3),
                    (0, 1, s2), (1, 1, s1), (2, 1, s2),
                ])
            acc_x += sw
    return im


# ==============================================================================
# 4. hg-ter-mana-cavern.png — `kawara`/`tile` blue-slate cavern floor (dL <= 17, adj <= 2.4)
# ==============================================================================

def make_mana_cavern() -> Image.Image:
    """Natural tabular blue-slate cavern bedrock plates using 5 interleaved kawara/tile steps."""
    m0 = c("kawara", 1)  # #2a2c4a L=30.62 (cleavage triple-junction pocket)
    m1 = c("tile", 1)    # #2c3858 L=34.56 (natural slate fissure & step recess)
    m2 = c("kawara", 2)  # #3b4263 L=38.78 (shaded blue-slate cavern body)
    m3 = c("tile", 2)    # #3e5070 L=43.03 (main blue-slate bedrock shelf)
    m4 = c("kawara", 3)  # #51597c L=47.16 (stepped slate top-ledge glint) — span = 16.54 <= 17.0
    ramp = [m0, m1, m2, m3, m4]

    plates: list[tuple[float, float, float, float, int]] = []
    nx_cells, ny_cells = 5, 6
    for gy in range(ny_cells):
        for gx in range(nx_cells):
            hs = h32(gx, gy, 7404)
            cx = (gx * (64.0 / nx_cells) + (gy % 2) * 6.2 + ((hs & 0xFF) / 255.0 - 0.5) * 3.4) % 64.0
            cy = (gy * (64.0 / ny_cells) + (((hs >> 8) & 0xFF) / 255.0 - 0.5) * 2.2) % 64.0
            rx = 7.4 + ((hs >> 16) & 0x3) * 0.45
            ry = 5.4 + ((hs >> 18) & 0x3) * 0.30
            tone = (hs >> 20) % 3
            plates.append((cx, cy, rx, ry, tone))

    grain = _brush_grain(64, 64, seed=7417, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), m2)
    px = im.load()

    plate_owner = [[0] * 64 for _ in range(64)]
    plate_gap = [[0.0] * 64 for _ in range(64)]

    for y in range(64):
        for x in range(64):
            best_d = 999.0
            second_d = 999.0
            best_idx = 0
            for idx, (cx, cy, rx, ry, _tone) in enumerate(plates):
                dx = (x - cx + 32.0) % 64.0 - 32.0
                dy = (y - cy + 32.0) % 64.0 - 32.0
                ax, ay = abs(dx) / rx, abs(dy) / ry
                d = 0.72 * max(ax, ay) + 0.36 * (ax + ay)
                if d < best_d:
                    second_d = best_d
                    best_d = d
                    best_idx = idx
                elif d < second_d:
                    second_d = d
            plate_owner[y][x] = best_idx
            plate_gap[y][x] = second_d - best_d

    for y in range(64):
        ym1 = (y - 1) % 64
        yp1 = (y + 1) % 64
        for x in range(64):
            xm1 = (x - 1) % 64
            owner = plate_owner[y][x]
            gap = plate_gap[y][x]
            tone = plates[owner][4]
            gv = grain[y][x]

            top_seam = plate_owner[ym1][x] != owner
            left_seam = plate_owner[y][xm1] != owner
            bot_seam = plate_owner[yp1][x] != owner

            if gap < 0.068:
                col = m1
            elif top_seam and not bot_seam:
                col = m4 if (tone >= 1 and gv > -0.18) else m3
            elif bot_seam:
                col = m1 if gv < -0.10 else m2
            else:
                v = gv + (0.14 if tone == 2 else (-0.12 if tone == 0 else 0.02))
                if v > 0.28:
                    col = m4
                elif v > -0.02:
                    col = m3
                elif v > -0.34:
                    col = m2
                else:
                    col = m1
            px[x, y] = col

    _cushion_ramp_jumps(im, ramp, max_step=1)

    # Stamp cushioned 1~2px deep slate fissure pockets (m0 surrounded by m1) at select bedrock vertices
    fissure_pits = [(12, 9), (38, 19), (21, 35), (53, 44), (9, 55), (43, 60)]
    for fx, fy in fissure_pits:
        _stamp_wrap(px, fx, fy, [
            (-1, 0, m1), (0, 0, m0), (1, 0, m0), (2, 0, m1),
            (0, -1, m1), (1, -1, m1), (0, 1, m1), (1, 1, m1),
        ])
    _cushion_ramp_jumps(im, ramp, max_step=1)
    return im


# ==============================================================================
# 5. hg-ter-void-fissure.png — adjacent `navy` steps, mystic ripple weave (dL <= 18, adj <= 2.2)
# ==============================================================================

def make_void_fissure() -> Image.Image:
    """Deep abyssal mana-void liquid using adjacent navy[1..3] steps with slender 3/4 ripple weave."""
    v0 = c("navy", 1)  # #181c4c L=25.53 (deep abyssal void trough)
    v1 = c("navy", 2)  # #262e6c L=33.24 (calm mystic void liquid body)
    v2 = c("navy", 3)  # #3a468c L=42.20 (slender luminous mana ripple crest) — span = 16.67 <= 18.0
    ramp = [v0, v1, v2]

    # Fine horizontal water-surface brush + 2D non-16px-harmonic wave interference (zero full-width stripes, zero fat blobs!)
    swell = _brush_grain(64, 64, seed=7511, rx=4, ry=1)
    ripple = _brush_grain(64, 64, seed=7529, rx=3, ry=0)
    im = Image.new("RGBA", (64, 64), v1)
    px = im.load()

    for y in range(64):
        for x in range(64):
            w1 = math.sin(TAU * (1.0 * x + 5.0 * y) / 64.0 + 0.4)
            w2 = math.sin(TAU * (-2.0 * x + 3.0 * y) / 64.0 + 1.9)
            w3 = math.sin(TAU * (3.0 * x + 5.0 * y) / 64.0 + 2.7)
            v = 0.34 * w1 + 0.26 * w2 + 0.18 * w3 + 0.32 * swell[y][x] + 0.20 * ripple[y][x]
            if v < -0.22:
                px[x, y] = v0
            elif v > 0.38:
                px[x, y] = v2
            else:
                px[x, y] = v1

    # Crisp 3/4 Beodeul horizontal mana-ripple crests (1px luminous crest + 1px v1 cushion + 1px v0 trough below)
    crests = [
        (5, 6, 5), (27, 8, 4), (47, 5, 5),
        (14, 16, 5), (38, 18, 4), (56, 15, 4),
        (7, 26, 4), (29, 28, 5), (50, 25, 4),
        (17, 36, 5), (41, 38, 4), (60, 35, 4),
        (9, 47, 5), (32, 49, 4), (52, 46, 5),
        (20, 57, 4), (43, 59, 5),
    ]
    for cx0, cy0, ln in crests:
        for dx in range(-1, ln + 1):
            col_top = v2 if 0 <= dx < ln else v1
            _stamp_wrap(px, cx0 + dx, cy0, [
                (0, -1, v1),
                (0, 0, col_top),
                (0, 1, v1),
                (0, 2, v0 if 1 <= dx < ln - 1 else v1),
            ])

    # 3 serene concentric elliptical mystic mana rings
    for rcx, rcy in ((18, 22), (48, 41), (31, 12)):
        _stamp_wrap(px, rcx, rcy, [
            (-3, 0, v1), (-2, 0, v2), (-1, 0, v1), (0, 0, v0), (1, 0, v1), (2, 0, v2), (3, 0, v1),
            (-2, -1, v1), (-1, -1, v2), (0, -1, v2), (1, -1, v2), (2, -1, v1),
            (-2, 1, v1), (-1, 1, v2), (0, 1, v2), (1, 1, v2), (2, 1, v1),
            (-1, -2, v1), (0, -2, v1), (1, -2, v1),
            (-1, 2, v1), (0, 2, v1), (1, 2, v1),
        ])

    # Strictly enforce <= 1 navy step between all 4-connected neighbors (including mod-64 wrap)
    _cushion_ramp_jumps(im, ramp, max_step=1)
    return im


# ==============================================================================
# 6. hg-ter-guild-marble.png — `coolwhite`/`white` upper tones, dL <= 12.0, 16x16 bevel marble
# ==============================================================================

def make_guild_marble() -> Image.Image:
    """Polished 16x16 bevel marble lobby tiles in upper coolwhite/white tones (dL <= 12.0)."""
    m0 = c("white", 3)      # #d0ccd4 L=85.08 (crisp 1px silver-pearl marble grout & fine vein core)
    m1 = c("white", 4)      # #e4e0e2 L=91.04 (pearl-ivory Carrara body & soft mineral vein)
    m2 = c("coolwhite", 4)  # #dde2e8 L=91.07 (cool ice-white Carrara marble tile body)
    m3 = c("white", 5)      # #f2eeea L=95.11 (warm specular sheen & bevel shoulder)
    m4 = c("coolwhite", 5)  # #eef2f2 L=95.81 (crisp top-left polished bevel) — span = 10.74 <= 12.00

    grain = _brush_grain(64, 64, seed=7606, rx=3, ry=2)
    im = Image.new("RGBA", (64, 64), m2)
    px = im.load()

    # 4x4 grid of 16x16 polished marble lobby slabs shifted by (+4, +4) off 16px clip seams
    for y in range(64):
        u_y = (y + 4) % 64
        ty, sy = u_y // 16, u_y % 16
        for x in range(64):
            u_x = (x + 4) % 64
            tx, sx = u_x // 16, u_x % 16
            th = h32(tx, ty, 601)
            cool_tile = (tx + ty) % 2 == 0
            base_body = m2 if cool_tile else m1
            alt_body = m1 if cool_tile else m2

            if sx == 15 or sy == 15:
                # Continuous crisp 1px hairline marble grout seam
                col = m0
            elif sy == 0 and 1 <= sx <= 13:
                # Top polished bevel lip (m4 along sunlit left-mid run, tapering into m3)
                col = m4 if (1 <= sx <= 10 and cool_tile) or (1 <= sx <= 8) else m3
            elif sx == 0 and 1 <= sy <= 12:
                # Left polished bevel lip
                col = m4 if sy <= 4 and cool_tile else m3
            else:
                # Per-tile organic diagonal Carrara marble veining (varied slope, offset, and curvature)
                phase = (th & 0xFF) / 255.0 * TAU
                slope_x = 0.78 + ((th >> 5) & 0x3) * 0.12
                slope_y = 1.12 - ((th >> 7) & 0x3) * 0.08
                diag_vein = (sx * slope_x + sy * slope_y) + 1.9 * math.sin(TAU * (sx - sy) / 22.0 + phase)
                vein_center = 9.0 + ((th >> 10) % 6) * 1.35
                dist_v = abs(diag_vein - vein_center)

                # Subtle secondary wispy branch vein on selected tiles
                branch_d = abs((sx * 1.05 - sy * 0.65) - (3.5 + ((th >> 14) % 5)))
                gv = grain[y][x]

                if dist_v < 0.52 and 2 <= sx <= 13 and 2 <= sy <= 13:
                    col = m0 if (dist_v < 0.24 and (sx + sy + tx) % 2 == 0) else alt_body
                elif branch_d < 0.36 and (th % 3 == 0) and 3 <= sx <= 12 and 3 <= sy <= 12:
                    col = m0 if (sx + ty) % 3 == 0 else alt_body
                elif gv > 0.22:
                    col = m4 if (gv > 0.42 and cool_tile) else m3
                elif gv < -0.24:
                    col = alt_body
                else:
                    col = base_body
            px[x, y] = col
    return im


# ==============================================================================
# Verification & Stage Output
# ==============================================================================

TerrainSpec = tuple[str, Callable[[], Image.Image], float, float]

SPECS: list[TerrainSpec] = [
    ("hg-ter-plaza-granite.png", make_plaza_granite, 20.0, 3.2),
    ("hg-ter-city-asphalt.png", make_city_asphalt, 20.0, 1.8),
    ("hg-ter-abyss-slate.png", make_abyss_slate, 20.0, 3.2),
    ("hg-ter-mana-cavern.png", make_mana_cavern, 17.0, 2.4),
    ("hg-ter-void-fissure.png", make_void_fissure, 18.0, 2.2),
    ("hg-ter-guild-marble.png", make_guild_marble, 12.0, 3.2),
]


def _toroidal_wrap_adj_dl(im: Image.Image) -> float:
    """Measure OKLab |dL| specifically across the mod-64 outer wrap seam (x=63->0, y=63->0)."""
    px = im.load()
    l_cache: dict[tuple[int, int, int], float] = {}

    def lv(x: int, y: int) -> float:
        r, g, b, _ = px[x, y]
        key = (r, g, b)
        val = l_cache.get(key)
        if val is None:
            val = _rgb_to_oklab_l100(r, g, b)
            l_cache[key] = val
        return val

    acc = 0.0
    for i in range(64):
        acc += abs(lv(63, i) - lv(0, i))
        acc += abs(lv(i, 63) - lv(i, 0))
    return acc / 128.0


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate G11 hunter-gate Beodeul-standard terrains.")
    parser.add_argument("--out", type=Path, default=DEFAULT_STAGE_DIR, help="Output directory")
    args = parser.parse_args()

    out_dir: Path = args.out
    out_dir.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    for filename, builder, cap_dl, cap_adj in SPECS:
        im = builder()
        if im.size != (64, 64):
            raise RuntimeError(f"{filename}: expected 64x64, got {im.size}")
        out_path = out_dir / filename
        im.save(out_path, format="PNG", optimize=True)

        rep = verify_sprite(
            out_path,
            allowed_rgb,
            forbid_pure_black=True,
            max_oklab_dl=cap_dl,
            max_adj_dl=cap_adj,
        )
        if not rep.ok or rep.opaque_pixels != 4096:
            raise RuntimeError(f"{filename} failed strict verification: {rep}")

        wrap_adj = _toroidal_wrap_adj_dl(im)
        if wrap_adj > cap_adj:
            raise RuntimeError(f"{filename} wrap seam adj_dl={wrap_adj:.2f} exceeds {cap_adj:.2f}")

        print(
            f"[PASS] {filename:28s} {rep.width}x{rep.height} opaque={rep.opaque_pixels} "
            f"colors={rep.unique_colors} pv={rep.palette_violations} av={rep.alpha_violations} "
            f"dL={rep.oklab_dl_span:5.2f}/{cap_dl:<4.1f} adj={rep.adj_oklab_dl:4.2f}/{cap_adj:<3.1f} "
            f"wrap_adj={wrap_adj:4.2f}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
