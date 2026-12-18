#!/usr/bin/env python3
"""OGv2 Gold Standard F180 — Worker F31: Snow-North Beodeul Ground Terrains (6 sprites).

Authors 6 full-bleed 64x64 (`4x4` tiles, 4096/4096 opaque, 100% toroidal-seamless mod 64)
Beodeul-calm ground terrains locked to `harness/object-gen-v2/palettes/snow-north.json`
(`pv=0`, `av=0`, `#000000=0`, `max_oklab_dl <= 18.0`, `max_adj_dl <= 2.8`, zero 16px grid lines,
crisp glacial snow white & frost blue, ZERO yellow cast):

  1. sn-f18-ter-powder-snowdrift.png    (passable) — Soft wind-rippled pure alpine snowfield (white/coolwhite)
  2. sn-f18-ter-nordic-frost-cobble.png (passable) — Cold fjord granite cobblestones dusted with snow in shifted crevices (stone/coolwhite)
  3. sn-f18-ter-glacial-ice-sheet.png   (passable) — Translucent pale-cyan frozen lake ice with soft subsurface fracture veins (glass/coolwhite)
  4. sn-f18-ter-spruce-lodge-plank.png  (passable) — Warm weathered Nordic spruce indoor longhouse plank floor (floorwood/wood)
  5. sn-f18-ter-fjord-sea-water.png     (blocked)  — Deep icy slate-indigo Arctic fjord water with subtle frost-foam ripples (navy/blue/tile/glass)
  6. sn-f18-ter-snow-hot-spring.png     (blocked)  — Steaming luminous celeste-cyan outdoor snow-onsen mineral water (teal/glass/coolwhite)
"""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
OUT_ROOT = ROOT / "tiledata" / "snow-north" / "ogv2-f180"
PIECES_DIR = OUT_ROOT / "pieces"
META_PATH = OUT_ROOT / "meta_f31.json"

TAU = 2.0 * math.pi
RGBA = tuple[int, int, int, int]


def _load_ramps(path: Path) -> dict[str, list[RGBA]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        ramps[name] = [
            (int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16), 255)
            for hx in hex_list
        ]
    return ramps


RAMPS = _load_ramps(PALETTE_PATH)


def col(ramp: str, idx: int) -> RGBA:
    return RAMPS[ramp][idx]


def h32(x: int, y: int, seed: int = 0) -> int:
    n = ((x & 0xFFFF) * 374761393 + (y & 0xFFFF) * 668265263 + seed * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def _toroidal_grain(w: int, h: int, seed: int, rx: int = 2, ry: int = 1) -> list[list[float]]:
    """Toroidally wrapped separable triangle-filtered grain (mod w, mod h)."""
    raw = [[(h32(x % w, y % h, seed) / 2147483647.5) - 1.0 for x in range(w)] for y in range(h)]
    horiz = [[0.0] * w for _ in range(h)]
    for y in range(h):
        row = raw[y]
        for x in range(w):
            acc = 0.0
            wsum = 0.0
            for dx in range(-rx, rx + 1):
                wt = float(rx + 1 - abs(dx))
                acc += wt * row[(x + dx) % w]
                wsum += wt
            horiz[y][x] = acc / wsum
    if ry <= 0:
        return horiz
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


def _stamp_mod64(px, cx: int, cy: int, pts: list[tuple[int, int, RGBA]]) -> None:
    for dx, dy, c_rgba in pts:
        px[(cx + dx) % 64, (cy + dy) % 64] = c_rgba


def _despeckle_mod64(im: Image.Image, passes: int = 3) -> None:
    """Eliminate isolated 1px salt-pepper pixels whose 4-neighbors all differ (mod 64)."""
    px = im.load()
    for _ in range(passes):
        changes: list[tuple[int, int, RGBA]] = []
        for y in range(64):
            for x in range(64):
                cur = px[x, y]
                nbs = [
                    px[(x - 1) % 64, y],
                    px[(x + 1) % 64, y],
                    px[x, (y - 1) % 64],
                    px[x, (y + 1) % 64],
                ]
                if cur not in nbs:
                    rep = nbs[0] if nbs[0] == nbs[1] else max(set(nbs), key=nbs.count)
                    changes.append((x, y, rep))
        if not changes:
            break
        for x, y, rep in changes:
            px[x, y] = rep


def _cushion_ordered_mod64(im: Image.Image, ordered: list[RGBA], max_step: int = 2) -> None:
    """Ensure adjacent toroidal 4-neighbors never jump across too many lightness ranks."""
    idx_map = {c_val: i for i, c_val in enumerate(ordered)}
    px = im.load()
    for _ in range(5):
        updates: list[tuple[int, int, RGBA]] = []
        for y in range(64):
            for x in range(64):
                ci = idx_map[px[x, y]]
                target = ci
                for nx, ny in (((x + 1) % 64, y), ((x - 1) % 64, y), (x, (y + 1) % 64), (x, (y - 1) % 64)):
                    ni = idx_map[px[nx, ny]]
                    if ni - target > max_step:
                        target = ni - max_step
                if target != ci:
                    updates.append((x, y, ordered[target]))
        if not updates:
            break
        for x, y, c_new in updates:
            px[x, y] = c_new


def _torus_delta(a: int, b: int) -> int:
    """Signed shortest offset a - b on mod 64 in [-32, 31]."""
    return ((a - b + 32) % 64) - 32


def _seg_dist_torus(px_x: int, px_y: int, x1: float, y1: float, x2: float, y2: float) -> float:
    """Shortest Euclidean distance on 64x64 torus from pixel (px_x, px_y) to segment (x1,y1)->(x2,y2)."""
    best = 1e9
    vx = x2 - x1
    vy = y2 - y1
    vlen2 = vx * vx + vy * vy
    for ox in (-64.0, 0.0, 64.0):
        for oy in (-64.0, 0.0, 64.0):
            wx = (px_x + ox) - x1
            wy = (px_y + oy) - y1
            t = 0.0 if vlen2 <= 1e-6 else max(0.0, min(1.0, (wx * vx + wy * vy) / vlen2))
            dx = wx - t * vx
            dy = wy - t * vy
            d = math.hypot(dx, dy)
            if d < best:
                best = d
    return best


# ==============================================================================
# 1. sn-f18-ter-powder-snowdrift.png (passable)
# ==============================================================================

def make_powder_snowdrift() -> Image.Image:
    """64x64 soft wind-rippled pure alpine snowfield (white/coolwhite, ZERO yellow cast).

    Palette span: coolwhite[3] #bcccdd (L=83.84) .. white[6] #f7fbff (L=98.62) => dL = 14.78 <= 18.0.
    Features sweeping wind-sculpted alpine sastrugi ridges of varied natural lengths (8..22px),
    sunlit diamond-dust powder crests, and delicate frost-blue leeward shadow tucks.
    """
    s_tuck = col("coolwhite", 3)   # #bcccdd (L=83.84) frost-blue wind-leeward trough tuck
    s_shade = col("white", 3)      # #c4cfde (L=85.07) cool alpine drift shadow cushion
    s_frost = col("coolwhite", 4)  # #d5e3f3 (L=91.01) crisp glacial frost-blue powder slope
    s_body = col("white", 4)       # #d8e3f0 (L=91.14) pure alpine powder snowfield body
    s_swell = col("white", 5)      # #e6f0fc (L=95.12) sunlit wind-swept snowdrift swell
    s_crest = col("coolwhite", 5)  # #e7f3ff (L=95.87) crisp frost-blue wind-carved ridge
    s_spark = col("white", 6)      # #f7fbff (L=98.62) fresh diamond-dust powder crest sparkle

    grain_long = _toroidal_grain(64, 64, seed=3101, rx=7, ry=1)
    grain_fine = _toroidal_grain(64, 64, seed=3117, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), s_body)
    px = im.load()

    # Layer A: Broad wind-skimmed powder undulations (horizontal-biased, calm snow weave)
    for y in range(64):
        for x in range(64):
            g = 0.70 * grain_long[y][x] + 0.30 * grain_fine[y][x]
            if g > 0.16:
                px[x, y] = s_swell
            elif g < -0.10:
                px[x, y] = s_frost
            else:
                px[x, y] = s_body

    # Layer B: Varied sweeping wind-carved sastrugi drift ridges (lengths 9..22px, gently stepped, off 16px seams)
    # Tuple: (x0, y0, length, curve_dir, prominence)
    ridges = [
        (3,  5,  21,  1, 2), (35, 4,  15, -1, 1),
        (17, 11, 18,  1, 1), (48, 12, 20, -1, 2),
        (5,  20, 14, -1, 1), (27, 21, 22,  1, 2),
        (12, 29, 19,  1, 2), (43, 28, 14, -1, 1),
        (2,  37, 20, -1, 1), (31, 38, 17,  1, 2),
        (15, 45, 22,  1, 2), (47, 46, 13, -1, 1),
        (6,  54, 16, -1, 2), (34, 53, 21,  1, 1),
        (21, 61, 18,  1, 2), (53, 60, 15, -1, 1),
    ]

    for rx0, ry0, rlen, cdir, prom in ridges:
        pts: list[tuple[int, int, RGBA]] = []
        peak_a = rlen // 4
        peak_b = (rlen * 2) // 3
        for i in range(rlen):
            # Subtle 1px wind-swept diagonal step across the ridge so it flows naturally instead of pill-caps
            if i < rlen // 3:
                dy = 0
            elif i < (rlen * 3) // 4:
                dy = -1 if cdir > 0 else 0
            else:
                dy = -1 if cdir > 0 else 1

            # Soft windward north apron
            if 1 <= i <= rlen - 2:
                pts.append((i, dy - 1, s_swell if (3 <= i <= rlen - 4) else s_body))
            # Crisp sunlit wind-crest
            if prom == 2 and peak_a <= i <= peak_b:
                pts.append((i, dy, s_spark if (i - peak_a) % 4 != 3 else s_crest))
            elif 2 <= i <= rlen - 3:
                pts.append((i, dy, s_crest))
            else:
                pts.append((i, dy, s_swell))

            # Mid transition under crest
            pts.append((i, dy + 1, s_swell if i < peak_b else s_frost))
            # Delicate frost-blue leeward shadow tucked along the sheltered underside
            if 3 <= i <= rlen - 3:
                pts.append((i, dy + 2, s_frost))
                if prom == 2 and (peak_a + 1) <= i <= (peak_b + 1):
                    pts.append((i, dy + 2, s_shade))
                    if (peak_a + 3) <= i <= (peak_b - 1):
                        pts.append((i, dy + 3, s_tuck))
                        pts.append((i, dy + 4, s_shade))
                    else:
                        pts.append((i, dy + 3, s_frost))
        _stamp_mod64(px, rx0, ry0, pts)

    # Layer C: 10 delicate 3px diamond-dust wind-skimmed powder glints in open snow intervals
    sparkles = [
        (28, 7), (58, 6), (8, 14), (41, 19), (57, 25),
        (24, 34), (54, 37), (6, 44), (41, 49), (14, 58),
    ]
    for sx, sy in sparkles:
        _stamp_mod64(px, sx, sy, [
            (0, 0, s_crest), (1, 0, s_spark), (2, 0, s_crest),
            (1, 1, s_swell), (2, 1, s_frost),
        ])

    ordered = [s_tuck, s_shade, s_frost, s_body, s_swell, s_crest, s_spark]
    _cushion_ordered_mod64(im, ordered, max_step=2)
    _despeckle_mod64(im, passes=2)
    return im


# ==============================================================================
# 2. sn-f18-ter-nordic-frost-cobble.png (passable)
# ==============================================================================

def make_nordic_frost_cobble() -> Image.Image:
    """64x64 cold fjord granite cobblestones dusted with snow in shifted crevices (stone/coolwhite).

    Palette span: stone[4] #949fad (L=69.83) .. stone[6] #ccd6e3 (L=87.24) => dL = 17.41 <= 18.0.
    Crisp Beodeul 8px-course rounded fjord granite cobbles (broad flat grey-blue granite stone faces,
    1px recessed cold granite seam bevel, and crisp snow pockets dusted in shifted crevices & T-junctions).
    """
    g_deep = col("stone", 4)       # #949fad (L=69.83) recessed granite shadow edge & dark stone face
    g_body = col("coolwhite", 2)   # #9daec1 (L=74.38) cold blue-grey fjord granite cobble body
    g_crown = col("stone", 5)      # #b1bbc9 (L=78.86) pale granite stone bevel & frost transition
    s_joint = col("coolwhite", 3)  # #bcccdd (L=83.84) frost-blue snow packed in cobble crevices
    s_drift = col("stone", 6)      # #ccd6e3 (L=87.24) crisp white-blue powder snow in T-junction pockets

    grain = _toroidal_grain(64, 64, seed=3102, rx=2, ry=1)
    im = Image.new("RGBA", (64, 64), g_body)
    px = im.load()

    # 8 courses x 8px tall; y shifted by -5 => horizontal crevices at y = 4,12,20,28,36,44,52,60 (none % 16 in {0,15}).
    # Every course's vertical joints strictly avoid {0, 15, 16, 31, 32, 47, 48, 63}:
    courses: list[tuple[int, list[int]]] = [
        (3,  [14, 11, 13, 13, 13]),  # joints: 3, 17, 28, 41, 54
        (9,  [13, 12, 12, 14, 13]),  # joints: 9, 22, 34, 46, 60
        (5,  [13, 12, 14, 12, 13]),  # joints: 5, 18, 30, 44, 56
        (11, [12, 13, 13, 13, 13]),  # joints: 11, 23, 36, 49, 62
        (2,  [12, 14, 13, 12, 13]),  # joints: 2, 14, 28, 41, 53
        (8,  [13, 13, 12, 13, 13]),  # joints: 8, 21, 34, 46, 59
        (4,  [14, 11, 14, 12, 13]),  # joints: 4, 18, 29, 43, 55
        (10, [12, 13, 11, 14, 14]),  # joints: 10, 22, 35, 46, 60
    ]

    forbidden_seams = {0, 15, 16, 31, 32, 47, 48, 63}
    for ci_chk, (x0_chk, ws_chk) in enumerate(courses):
        assert sum(ws_chk) == 64
        pos = x0_chk % 64
        for w_chk in ws_chk:
            assert pos not in forbidden_seams, f"course {ci_chk} joint {pos} hits 16px seam"
            pos = (pos + w_chk) % 64

    for y in range(64):
        ry = (y - 5) % 64
        ci = ry // 8
        sy = ry % 8
        x_off, widths = courses[ci]

        for x in range(64):
            rx = (x - x_off) % 64
            si = 0
            sx = rx
            for idx_w, sw in enumerate(widths):
                if sx < sw:
                    si = idx_w
                    break
                sx -= sw
            sw = widths[si]
            sh = h32(ci, si, 3129)
            stone_var = sh % 3          # 0 = dark slate-granite, 1 = mid fjord granite, 2 = pale frosted granite
            snow_pocket = ((sh >> 3) % 4 != 0)
            g = grain[y][x]

            is_h_crev = (sy == 7)
            is_v_crev = (sx == 0)
            is_top_corner = (sy == 0 and sx in (1, sw - 1))
            is_bot_corner = (sy == 6 and sx in (1, sw - 1))

            if is_h_crev and is_v_crev:
                # 3-way cobble interstice filled with crisp blown powder snow
                c_out = s_drift
            elif is_h_crev:
                # Horizontal shifted crevice: crisp snow drift near 3-way corners & sheltered runs,
                # alternating naturally with cold frosted mortar so stones read crisply
                if sx in (1, 2, sw - 1):
                    c_out = s_drift if (sx == 1 and snow_pocket) else s_joint
                elif snow_pocket and sx <= (sw * 2) // 3:
                    c_out = s_drift if (sx <= 4 and g > 0.0) else s_joint
                else:
                    c_out = g_crown if ((x + ci * 3) % 3 != 0) else s_joint
            elif is_v_crev:
                # Vertical shifted crevice: snow tucked at top/bottom T-junctions, cold granite joint mid-height
                if sy in (0, 6):
                    c_out = s_joint
                elif sy == 1 and snow_pocket:
                    c_out = s_joint
                else:
                    c_out = g_crown if snow_pocket else g_deep
            elif is_top_corner:
                # Rounded upper stone corner holds a tiny 1px frost-snow cushion
                c_out = s_joint if (sx == 1 and snow_pocket) else g_crown
            elif is_bot_corner:
                # Rounded lower stone corner shaded in cold granite
                c_out = g_crown if snow_pocket else g_deep
            elif sy == 0 and 2 <= sx <= sw - 2:
                # Crisp sunlit top bevel of granite cobblestone
                c_out = g_crown if sx <= sw - 3 else g_body
            elif sy == 6 and 2 <= sx <= sw - 2:
                # Crisp cold granite lower edge shadow right above horizontal crevice (sharp stone definition!)
                c_out = g_deep if (stone_var != 2 and 3 <= sx <= sw - 3) else g_body
            elif sx == sw - 1 and 1 <= sy <= 5:
                # Right stone edge bevel
                c_out = g_deep if (sy >= 3 and stone_var == 0) else g_body
            else:
                # Broad, clean flat fjord granite cobblestone face (sy in 1..5, sx in 1..sw-2)
                if stone_var == 0:
                    c_out = g_deep if (sy >= 3 or g < 0.08) else g_body
                elif stone_var == 1:
                    c_out = g_crown if (sy == 1 and 2 <= sx <= 5 and g > 0.15) else (g_deep if g < -0.22 else g_body)
                else:
                    c_out = g_crown if (sy <= 2 and sx <= sw - 4 and g > -0.05) else g_body

            px[x, y] = c_out

    # Gentle max_step=2 allows g_body(1)->s_joint(3) crisp 1px snow-in-crevice edges while blocking g_deep(0)->s_drift(4)
    ordered = [g_deep, g_body, g_crown, s_joint, s_drift]
    _cushion_ordered_mod64(im, ordered, max_step=2)
    return im


# ==============================================================================
# 3. sn-f18-ter-glacial-ice-sheet.png (passable)
# ==============================================================================

def make_glacial_ice_sheet() -> Image.Image:
    """64x64 translucent pale-cyan frozen lake ice with soft subsurface fracture veins (glass/coolwhite).

    Palette span: coolwhite[2] #9daec1 (L=74.38) .. coolwhite[4] #d5e3f3 (L=91.01) => dL = 16.63 <= 18.0.
    Broad glassy pale-cyan frozen lake surface with diagonal specular ice sheen, crisp hairline
    angular fracture veins (1px cracks, NOT thick scale borders), and faint deeper subsurface veins.
    """
    i_sub = col("coolwhite", 2)    # #9daec1 (L=74.38) deep subsurface frost-slate shadow vein
    i_cyan = col("glass", 5)       # #86b8c8 (L=75.29) rich translucent cyan frozen lake depth
    i_frost = col("coolwhite", 3)  # #bcccdd (L=83.84) frosted ice sheen & subsurface fracture glow
    i_pale = col("glass", 6)       # #c4e0e4 (L=88.74) luminous pale-cyan specular ice band
    i_glint = col("coolwhite", 4)  # #d5e3f3 (L=91.01) crisp hairline surface fracture glint

    grain = _toroidal_grain(64, 64, seed=3103, rx=4, ry=2)
    im = Image.new("RGBA", (64, 64), i_cyan)
    px = im.load()

    # Layer A: Broad glassy diagonal frozen-lake sheen bands (period 32 along x + y -> 100% seamless mod 64,
    # zero 16px grid lines, lush translucent cyan + luminous pale-cyan ice mirror planes)
    for y in range(64):
        for x in range(64):
            g = grain[y][x]
            diag = (x + y + round(2.2 * g)) % 32
            if 5 <= diag <= 10:
                px[x, y] = i_pale if (7 <= diag <= 8 and g > -0.15) else i_frost
            elif 4 == diag or 11 == diag:
                px[x, y] = i_frost
            elif 21 <= diag <= 23 and g > 0.05:
                px[x, y] = i_frost
            elif g < -0.26:
                px[x, y] = i_sub
            else:
                px[x, y] = i_cyan

    # Layer B: Soft deeper subsurface fracture veins (muted i_frost / i_sub visible beneath the ice)
    # Straight crystalline line segments defined in continuous 64x64 torus coordinates (crossing seams cleanly)
    subsurface_veins: list[tuple[float, float, float, float]] = [
        (4.0,  11.0, 29.0, 23.0),
        (29.0, 23.0, 51.0, 14.0),
        (29.0, 23.0, 35.0, 44.0),
        (51.0, 14.0, 71.0, 27.0),   # wraps across x=64 smoothly to (7, 27)
        (13.0, 49.0, 35.0, 44.0),
        (35.0, 44.0, 58.0, 56.0),
        (58.0, 56.0, 77.0, 75.0),   # wraps across (64, 64) smoothly to (13, 11)
        (19.0, -6.0, 13.0, 19.0),   # wraps across y=0 smoothly from (19, 58)
    ]

    # Layer C: Crisp 1px hairline primary glacial fracture network (5 large broad ice plates, thin sharp veins!)
    primary_veins: list[tuple[float, float, float, float]] = [
        (-6.0, 22.0, 19.0, 13.0),   # wraps across x=0 from (58, 22)
        (19.0, 13.0, 41.0, 26.0),
        (19.0, 13.0, 23.0, -7.0),   # wraps across y=0 to (23, 57)
        (41.0, 26.0, 58.0, 22.0),
        (41.0, 26.0, 37.0, 50.0),
        (11.0, 38.0, 37.0, 50.0),
        (11.0, 38.0, -6.0, 22.0),   # closes western plate cleanly across x=0
        (37.0, 50.0, 23.0, 57.0),
        (37.0, 50.0, 61.0, 45.0),
        # Delicate short branching hairline side-spurs off main fracture joints
        (19.0, 13.0, 9.0,  6.0),
        (41.0, 26.0, 49.0, 35.0),
        (11.0, 38.0, 4.0,  49.0),
    ]

    for y in range(64):
        for x in range(64):
            d_pri = min(_seg_dist_torus(x, y, x1, y1, x2, y2) for x1, y1, x2, y2 in primary_veins)
            d_sub = min(_seg_dist_torus(x, y, x1, y1, x2, y2) for x1, y1, x2, y2 in subsurface_veins)

            if d_pri <= 0.56:
                # Razor-crisp 1px hairline fracture crack with gleaming pale-cyan / frost-white refraction
                px[x, y] = i_glint if ((x + y) % 3 != 0) else i_pale
            elif d_pri <= 1.28:
                # Delicate 1px frost-rime shoulder cushioning the hairline crack into cyan lake ice
                if px[x, y] in (i_cyan, i_sub):
                    px[x, y] = i_frost
                else:
                    px[x, y] = i_pale
            elif d_sub <= 0.62:
                # Soft muted subsurface fracture vein glowing faintly beneath translucent ice
                px[x, y] = i_frost if px[x, y] in (i_cyan, i_sub) else i_pale

    # Layer D: 8 tiny trapped subsurface frozen gas bubbles (2x1 crisp glints beneath the ice)
    bubbles = [
        (7, 17), (31, 9), (53, 6),
        (27, 33), (52, 31),
        (18, 49), (46, 56), (60, 12),
    ]
    for bx, by in bubbles:
        _stamp_mod64(px, bx, by, [
            (-1, 0, i_frost), (0, -1, i_frost), (1, -1, i_frost),
            (0, 0, i_glint), (1, 0, i_pale), (2, 0, i_frost),
            (0, 1, i_frost), (1, 1, i_frost),
        ])

    ordered = [i_sub, i_cyan, i_frost, i_pale, i_glint]
    _cushion_ordered_mod64(im, ordered, max_step=1)
    return im


# ==============================================================================
# 4. sn-f18-ter-spruce-lodge-plank.png (passable)
# ==============================================================================

def make_spruce_lodge_plank() -> Image.Image:
    """64x64 warm weathered Nordic spruce indoor longhouse plank floor (floorwood/wood).

    Palette span: wood[3] #554447 (L=40.55) .. wood[5] #887471 (L=57.68) => dL = 17.13 <= 18.0.
    8 staggered courses (8px board height, shifted off 16px seams) with staggered butt joints,
    wooden treenail dowel pegs, longitudinal heartwood grain, and soft top bevels.
    """
    w_joint = col("wood", 3)       # #554447 (L=40.55) recessed plank seam & butt-joint groove
    w_grain = col("floorwood", 2)  # #6a514f (L=46.04) warm heartwood grain streak, peg & seam bevel
    w_weath = col("wood", 4)       # #6d5a5a (L=48.64) weathered smoky Nordic spruce plank tone
    w_warm = col("floorwood", 3)   # #8b6f6a (L=56.74) warm hearth-lit spruce plank body
    w_crown = col("wood", 5)       # #887471 (L=57.68) weathered silvered-warm plank bevel highlight

    grain = _toroidal_grain(64, 64, seed=3104, rx=6, ry=0)
    fine_g = _toroidal_grain(64, 64, seed=3141, rx=2, ry=1)
    im = Image.new("RGBA", (64, 64), w_warm)
    px = im.load()

    # 8 plank rows x 8px tall; y shifted by -3 => horizontal seams at y = 2,10,18,26,34,42,50,58 (all off 16px grid).
    row_specs: list[tuple[int, int, int]] = [
        (5,  34, 30),  # joints at 5, 39
        (21, 30, 34),  # joints at 21, 51
        (9,  34, 30),  # joints at 9, 43
        (27, 30, 34),  # joints at 27, 57
        (3,  35, 29),  # joints at 3, 38
        (19, 27, 37),  # joints at 19, 46
        (11, 33, 31),  # joints at 11, 44
        (25, 29, 35),  # joints at 25, 54
    ]

    forbidden_seams = {0, 15, 16, 31, 32, 47, 48, 63}
    for r_i, (xo, wa, wb) in enumerate(row_specs):
        assert wa + wb == 64
        assert (xo % 64) not in forbidden_seams and ((xo + wa) % 64) not in forbidden_seams, f"row {r_i} seam hit"

    for y in range(64):
        ry = (y - 3) % 64
        row = ry // 8
        sy = ry % 8
        x_off, w_a, w_b = row_specs[row]

        for x in range(64):
            rx = (x - x_off) % 64
            bi = 0 if rx < w_a else 1
            bx = rx if bi == 0 else rx - w_a
            blen = w_a if bi == 0 else w_b
            b_hash = h32(row, bi, 3167)
            plank_warm = (b_hash % 3 != 0)
            g = grain[y][x]
            fg = fine_g[y][x]

            has_knot = ((b_hash >> 4) % 4 == 0)
            knot_x = 11 + ((b_hash >> 7) % max(4, blen - 20))
            hi_start = 3 + (b_hash % 5)
            hi_end = hi_start + 14 + ((b_hash >> 3) % 6)

            if sy == 7 and bx == 0:
                c_out = w_joint
            elif sy == 7:
                if bx in (1, blen - 1):
                    c_out = w_grain
                else:
                    c_out = w_grain if ((x + row * 5) % 4 == 0) else w_weath
            elif bx == 0:
                c_out = w_joint if sy in (0, 6) else w_grain
            elif bx in (2, blen - 3) and sy in (2, 5):
                c_out = w_weath if sy == 2 else w_grain
            elif sy == 0 and 2 <= bx <= blen - 3:
                c_out = w_crown if (hi_start <= bx <= min(blen - 3, hi_end)) else w_warm
            else:
                if has_knot and sy == 3 and knot_x <= bx <= knot_x + 1:
                    c_out = w_joint if bx == knot_x else w_grain
                elif has_knot and 2 <= sy <= 4 and knot_x - 1 <= bx <= knot_x + 2:
                    c_out = w_weath
                elif sy in (3, 4) and g < -0.26 and 5 <= bx <= blen - 6:
                    c_out = w_grain if (sy == 3 and g < -0.40) else w_weath
                elif g > 0.14:
                    c_out = w_crown
                elif g < -0.14:
                    c_out = w_warm
                else:
                    c_out = w_warm if plank_warm else (w_crown if fg > 0.0 else w_warm)

            px[x, y] = c_out

    return im


# ==============================================================================
# 5. sn-f18-ter-fjord-sea-water.png (blocked)
# ==============================================================================

def make_fjord_sea_water() -> Image.Image:
    """64x64 deep icy slate-indigo Arctic fjord water with subtle frost-foam ripples (navy/blue/tile/glass/ibushi).

    Palette span: navy[3] #3a468c (L=42.20) .. ibushi[4] #747f8d (L=59.22) => dL = 17.02 <= 18.0.
    Clean rhythmic Beodeul horizontal fjord swells & tapered silvery-slate frost-foam ripple crests.
    """
    f_indigo = col("navy", 3)    # #3a468c (L=42.20) deep icy Arctic indigo trough
    f_cobalt = col("blue", 2)    # #2c4c90 (L=42.98) cold cobalt fjord depth current
    f_slate0 = col("tile", 2)    # #3e5070 (L=43.03) deep slate-indigo Arctic fjord water body
    f_swell0 = col("glass", 3)   # #346a86 (L=49.96) cold glacial sub-surface swell
    f_swell1 = col("tile", 3)    # #546a88 (L=51.86) icy slate-blue fjord wave body
    f_crest0 = col("navy", 4)    # #5a68a8 (L=53.47) slate-periwinkle wave shoulder
    f_azure = col("blue", 3)     # #4470b0 (L=54.36) crisp Arctic sea-blue ripple
    f_foam0 = col("kawara", 4)   # #6a7592 (L=56.41) pale slate frost-foam cushion
    f_foam1 = col("ibushi", 4)   # #747f8d (L=59.22) crisp icy frost-foam ripple crest

    grain = _toroidal_grain(64, 64, seed=3105, rx=7, ry=1)
    im = Image.new("RGBA", (64, 64), f_slate0)
    px = im.load()

    # Layer A: Smooth horizontal slate-indigo & deep Arctic indigo ocean bands (wide rx=7 -> zero blocky blotches)
    for y in range(64):
        for x in range(64):
            g = grain[y][x]
            if g < -0.15:
                px[x, y] = f_indigo if g < -0.25 else f_cobalt
            elif g > 0.22:
                px[x, y] = f_swell0
            else:
                px[x, y] = f_slate0

    # Layer B: Crisp Beodeul tapered horizontal wave swells & frost-foam crests (off 16px grid, mod 64)
    # Tuple: (x0, y0, length, kind)
    waves = [
        (4,  3,  11, 0), (27, 4,   9, 1), (47, 2,  10, 2),
        (13, 9,  10, 1), (36, 10, 12, 0), (56, 8,   8, 2),
        (3,  14,  9, 2), (21, 13, 11, 0), (43, 14,  9, 1),
        (9,  20, 12, 0), (32, 19,  9, 2), (51, 21, 10, 1),
        (2,  26,  9, 1), (19, 27, 11, 0), (42, 25, 10, 2),
        (11, 34, 10, 2), (29, 35, 12, 0), (53, 34,  9, 1),
        (5,  41, 11, 0), (24, 40,  9, 1), (45, 42, 11, 0),
        (14, 46,  9, 2), (35, 45, 10, 1), (55, 46,  9, 2),
        (4,  52, 12, 0), (26, 53, 10, 2), (48, 51, 11, 0),
        (12, 59, 10, 1), (34, 58, 11, 0), (54, 60,  9, 1),
    ]

    for wx, wy, wlen, kind in waves:
        pts: list[tuple[int, int, RGBA]] = []
        if kind == 0:
            # Stepped 2-row Arctic fjord swell with crisp frost-foam crest & deep trough shadow below
            for i in range(wlen):
                if i in (0, wlen - 1):
                    pts.append((i, 0, f_swell0))
                elif i in (1, wlen - 2):
                    pts.append((i, 0, f_crest0))
                elif 3 <= i <= wlen - 4:
                    pts.append((i, 0, f_foam1))
                else:
                    pts.append((i, 0, f_foam0))
            sub = max(4, wlen - 3)
            for i in range(2, 2 + sub):
                pts.append((i, 1, f_azure if (3 <= i <= sub) else f_swell1))
            for i in range(2, wlen - 2):
                pts.append((i, 2, f_indigo))
        elif kind == 1:
            # Clean tapered slate-blue & periwinkle sea ripple
            for i in range(wlen):
                if i in (0, wlen - 1):
                    pts.append((i, 0, f_swell0))
                elif 2 <= i <= wlen - 3:
                    pts.append((i, 0, f_foam0 if i == wlen // 2 else f_azure))
                else:
                    pts.append((i, 0, f_swell1))
            for i in range(1, wlen - 1):
                pts.append((i, 1, f_cobalt))
        else:
            # Subtle cold glacial sub-ripple
            for i in range(wlen):
                pts.append((i, 0, f_crest0 if (2 <= i <= wlen - 3) else f_swell1))
            pts.append((0, 0, f_swell0))
            pts.append((wlen - 1, 0, f_swell0))
        _stamp_mod64(px, wx, wy, pts)

    ordered = [f_indigo, f_cobalt, f_slate0, f_swell0, f_swell1, f_crest0, f_azure, f_foam0, f_foam1]
    _cushion_ordered_mod64(im, ordered, max_step=3)
    _despeckle_mod64(im, passes=2)
    return im


# ==============================================================================
# 6. sn-f18-ter-snow-hot-spring.png (blocked)
# ==============================================================================

def make_snow_hot_spring() -> Image.Image:
    """64x64 steaming luminous celeste-cyan outdoor snow-onsen mineral water (teal/glass/coolwhite).

    Palette span: teal[4] #6cbca0 (L=73.58) .. coolwhite[4] #d5e3f3 (L=91.01) => dL = 17.43 <= 18.0.
    Predominantly luminous celeste-cyan & milky-turquoise mineral spring water (`glass[5]` + `teal[4..5]` + `glass[6]`),
    delicate open 1px concentric water ripple arcs, tiny rising bubbles, and soft rising celeste-white steam wisps.
    """
    h_teal = col("teal", 4)        # #6cbca0 (L=73.58) warm turquoise-mineral spring depth
    h_cyan = col("glass", 5)       # #86b8c8 (L=75.29) luminous celeste-cyan mineral water body
    h_aqua = col("moss", 5)        # #a7c9be (L=80.78) milky celeste-aqua mineral spring transition
    h_mist = col("coolwhite", 3)   # #bcccdd (L=83.84) soft drifting steam-veil shadow cushion
    h_mint = col("teal", 5)        # #a4dcc0 (L=84.81) glowing celeste-turquoise shallow shimmer
    h_glint = col("glass", 6)      # #c4e0e4 (L=88.74) luminous pale-celeste water ripple & steam wisp
    h_steam = col("coolwhite", 4)  # #d5e3f3 (L=91.01) crisp white-celeste rising steam plume & bubble glint

    grain = _toroidal_grain(64, 64, seed=3106, rx=6, ry=2)
    im = Image.new("RGBA", (64, 64), h_cyan)
    px = im.load()

    # Layer A: Calm luminous celeste-cyan & milky-turquoise mineral spring water weave
    for y in range(64):
        for x in range(64):
            g = grain[y][x]
            if g < -0.18:
                px[x, y] = h_teal
            elif g > 0.22:
                px[x, y] = h_mint
            elif g > 0.04:
                px[x, y] = h_aqua
            else:
                px[x, y] = h_cyan

    # Layer B: Crisp Beodeul horizontal mineral water shimmer ripples (tapered 1-2px celeste glints)
    ripples = [
        (4,  4,  9), (26, 5,  8), (46, 3, 10),
        (14, 11, 8), (37, 12, 9), (56, 10, 7),
        (3,  20, 10), (28, 19, 8), (49, 21, 9),
        (11, 28, 9), (35, 29, 10), (55, 27, 8),
        (5,  37, 8), (24, 36, 10), (45, 38, 9),
        (13, 45, 10), (38, 44, 8), (57, 46, 8),
        (4,  53, 9), (25, 54, 9), (47, 52, 10),
        (16, 60, 9), (41, 61, 8),
    ]
    for rx0, ry0, rlen in ripples:
        pts: list[tuple[int, int, RGBA]] = []
        for i in range(rlen):
            if i in (0, rlen - 1):
                pts.append((i, 0, h_aqua))
            elif i in (1, rlen - 2):
                pts.append((i, 0, h_mint))
            else:
                pts.append((i, 0, h_glint))
        # Subtle stepped secondary shimmer underneath
        for i in range(2, max(4, rlen - 2)):
            pts.append((i, 1, h_aqua if i in (2, rlen - 3) else h_mint))
        _stamp_mod64(px, rx0, ry0, pts)

    # Layer C: 5 delicate open-ring upwelling bubble ripples (1px broken horizontal arcs, NOT filled ovals!)
    rings = [
        (21, 13), (50, 14),
        (9,  34), (42, 33),
        (29, 49),
    ]
    for cx, cy in rings:
        ring_pts: list[tuple[int, int, RGBA]] = [
            # Left & right open celeste water-ring parentheses + tiny central mineral bubble pair
            (-4, 0, h_aqua), (-3, -1, h_glint), (-2, -1, h_mint),
            (2, -1, h_mint), (3, -1, h_glint), (4, 0, h_aqua),
            (-3, 1, h_mint), (-2, 1, h_glint), (2, 1, h_glint), (3, 1, h_mint),
            (0, 0, h_steam), (1, 0, h_glint), (-1, 0, h_aqua),
        ]
        _stamp_mod64(px, cx, cy, ring_pts)

    # Layer D: 7 graceful translucent S-curved rising snow-onsen steam wisps (cushioned into celeste water)
    steam_wisps = [
        (19, 9,  0), (49, 10, 1),
        (8,  29, 1), (40, 28, 0),
        (22, 41, 0), (52, 40, 1),
        (31, 56, 0),
    ]
    for wx, wy, flip in steam_wisps:
        sgn = -1 if flip else 1
        wisp_pts: list[tuple[int, int, RGBA]] = [
            (-1 * sgn, 3, h_aqua), (0, 3, h_mist), (1 * sgn, 3, h_aqua),
            (-1 * sgn, 2, h_mist), (0, 2, h_glint), (1 * sgn, 2, h_mist),
            (-1 * sgn, 1, h_glint), (0, 1, h_steam), (1 * sgn, 1, h_glint), (2 * sgn, 1, h_aqua),
            (-1 * sgn, 0, h_aqua), (0, 0, h_glint), (1 * sgn, 0, h_steam), (2 * sgn, 0, h_glint), (3 * sgn, 0, h_aqua),
            (0, -1, h_aqua), (1 * sgn, -1, h_glint), (2 * sgn, -1, h_steam), (3 * sgn, -1, h_mist),
            (1 * sgn, -2, h_mist), (2 * sgn, -2, h_glint), (3 * sgn, -2, h_aqua),
            (2 * sgn, -3, h_aqua),
        ]
        _stamp_mod64(px, wx, wy, wisp_pts)

    ordered = [h_teal, h_cyan, h_aqua, h_mist, h_mint, h_glint, h_steam]
    _cushion_ordered_mod64(im, ordered, max_step=2)
    return im


# ==============================================================================
# Toroidal Seamlessness & Anti-16px-Grid Verification
# ==============================================================================

def _verify_toroidal_and_nongrid(
    im: Image.Image,
    fname: str,
    rgb_to_l: Callable[[int, int, int], float],
) -> tuple[float, float]:
    """Assert 100% toroidal continuity across (63->0) and absence of 16px grid-line spikes."""
    px = im.load()
    l_grid = [[rgb_to_l(*px[x, y][:3]) for x in range(64)] for y in range(64)]

    all_sum = 0.0
    all_cnt = 0
    wrap_sum = 0.0
    wrap_cnt = 0
    grid16_sum = 0.0
    grid16_cnt = 0

    for y in range(64):
        for x in range(64):
            dx_l = abs(l_grid[y][x] - l_grid[y][(x + 1) % 64])
            dy_l = abs(l_grid[y][x] - l_grid[(y + 1) % 64][x])
            all_sum += dx_l + dy_l
            all_cnt += 2
            if x == 63:
                wrap_sum += dx_l
                wrap_cnt += 1
            if y == 63:
                wrap_sum += dy_l
                wrap_cnt += 1
            if x in (15, 31, 47, 63):
                grid16_sum += dx_l
                grid16_cnt += 1
            if y in (15, 31, 47, 63):
                grid16_sum += dy_l
                grid16_cnt += 1

    mean_all = all_sum / all_cnt
    mean_wrap = wrap_sum / wrap_cnt
    mean_grid16 = grid16_sum / grid16_cnt

    wrap_ratio = mean_wrap / max(0.35, mean_all)
    grid16_ratio = mean_grid16 / max(0.35, mean_all)
    if wrap_ratio > 1.35:
        raise RuntimeError(f"{fname}: toroidal wrap seam spike wrap_ratio={wrap_ratio:.2f} > 1.35")
    if grid16_ratio > 1.25:
        raise RuntimeError(f"{fname}: 16px grid seam spike grid16_ratio={grid16_ratio:.2f} > 1.25")
    return wrap_ratio, grid16_ratio


META_F31: list[dict[str, object]] = [
    {
        "id": "sn-f18-ter-powder-snowdrift",
        "name": "북방 고원 바람결 순백 설원 바닥",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["snow-north", "terrain", "snow", "powder", "snowdrift", "alpine"],
        "description": "차가운 북풍이 빚어낸 부드러운 바람결 능선과 은빛 눈꽃이 반짝이는 순백 설원 바닥 (64x64 심리스)",
    },
    {
        "id": "sn-f18-ter-nordic-frost-cobble",
        "name": "피오르 서리 화강암 눈쌓인 조약돌길",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["snow-north", "terrain", "cobble", "granite", "frost", "road"],
        "description": "차가운 청회색 피오르 화강암 박석 줄눈 틈새마다 하얀 가랑눈과 서리가 소복이 내려앉은 북방 돌길 (16px 경계 비정렬)",
    },
    {
        "id": "sn-f18-ter-glacial-ice-sheet",
        "name": "빙하 호수 반투명 청빙 빙판 바닥",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["snow-north", "terrain", "ice", "glacial", "frozen-lake", "cyan"],
        "description": "맑고 시린 페일 시안빛 얼음장 아래로 은은한 다각형 빙열 광맥과 얼어붙은 기포가 비치는 빙하 호수 빙판",
    },
    {
        "id": "sn-f18-ter-spruce-lodge-plank",
        "name": "노르드 롱하우스 가문비나무 판재 마루",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["snow-north", "terrain", "indoor", "wood", "spruce", "longhouse", "plank"],
        "description": "화덕 온기가 스민 풍화 노르드 가문비나무 널빤지와 나무 못 장부 이음이 맞물린 바이킹 롱하우스 실내 마루 바닥",
    },
    {
        "id": "sn-f18-ter-fjord-sea-water",
        "name": "북극 피오르 심해 남빛 빙해 수면",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "passage": "blocked",
        "tags": ["snow-north", "terrain", "water", "fjord", "sea", "arctic", "blocked"],
        "description": "깊고 시린 슬레이트 남빛 북극해 물결 위로 살얼음 서리 물거품 잔물결이 일렁이는 통행 불가 피오르 해수면",
    },
    {
        "id": "sn-f18-ter-snow-hot-spring",
        "name": "설원 노천 셀레스트 유황 온천수",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "passage": "blocked",
        "tags": ["snow-north", "terrain", "water", "hot-spring", "onsen", "celeste", "blocked"],
        "description": "눈 덮인 설원 한가운데 영롱한 셀레스트·옥빛 미네랄 용출수와 따스한 하얀 수증기 김이 피어오르는 통행 불가 노천 온천수",
    },
]


def main() -> int:
    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
    from objectgen_v2.palette import _rgb_to_oklab_l100, load_palette, verify_sprite

    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    builders: list[tuple[str, Callable[[], Image.Image]]] = [
        ("sn-f18-ter-powder-snowdrift.png", make_powder_snowdrift),
        ("sn-f18-ter-nordic-frost-cobble.png", make_nordic_frost_cobble),
        ("sn-f18-ter-glacial-ice-sheet.png", make_glacial_ice_sheet),
        ("sn-f18-ter-spruce-lodge-plank.png", make_spruce_lodge_plank),
        ("sn-f18-ter-fjord-sea-water.png", make_fjord_sea_water),
        ("sn-f18-ter-snow-hot-spring.png", make_snow_hot_spring),
    ]

    allowed = load_palette(PALETTE_PATH)
    with tempfile.TemporaryDirectory(prefix="stage_f31_snow_ter_") as tmp_s:
        stage_dir = Path(tmp_s)
        staged_paths: list[Path] = []

        for fname, fn in builders:
            im = fn()
            assert im.size == (64, 64), f"{fname}: expected (64, 64), got {im.size}"
            out_p = stage_dir / fname
            im.save(out_p, format="PNG")

            rep = verify_sprite(
                out_p,
                allowed,
                forbid_pure_black=True,
                max_oklab_dl=18.0,
                max_adj_dl=2.8,
            )
            assert rep.opaque_pixels == 4096, f"{fname}: expected 4096 opaque px, got {rep.opaque_pixels}"
            if not rep.ok:
                raise RuntimeError(f"{fname} failed verify_sprite: {rep.errors}")

            wrap_r, grid16_r = _verify_toroidal_and_nongrid(im, fname, _rgb_to_oklab_l100)
            print(
                f"  [STAGE OK] {fname:38s} colors={rep.unique_colors:2d} "
                f"dL={rep.oklab_dl_span:5.2f} adj_dL={rep.adj_oklab_dl:4.2f} "
                f"wrap_r={wrap_r:4.2f} grid16_r={grid16_r:4.2f}"
            )
            staged_paths.append(out_p)

        env = dict(os.environ)
        env["PYTHONPATH"] = str(ROOT / "harness" / "object-gen-v2")
        for extra_flags in ([], ["--max-oklab-dl", "18.0", "--max-adj-dl", "2.8"]):
            cmd = [
                sys.executable,
                "-m",
                "objectgen_v2.cli",
                "verify",
                "--palette",
                str(PALETTE_PATH),
                "--no-pure-black",
                *extra_flags,
                str(stage_dir),
            ]
            res = subprocess.run(cmd, cwd=str(ROOT), env=env, text=True, capture_output=True)
            if extra_flags:
                sys.stdout.write(res.stdout)
            if res.stderr:
                sys.stderr.write(res.stderr)
            if res.returncode != 0 or "Summary: 6/6 PASS" not in res.stdout:
                raise RuntimeError(f"CLI verify did not pass 6/6 (rc={res.returncode}): {res.stdout}")

        for src in staged_paths:
            shutil.copy2(src, PIECES_DIR / src.name)

    META_PATH.write_text(json.dumps(META_F31, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Published 6/6 verified snow-north terrains -> {PIECES_DIR}")
    print(f"Wrote metadata -> {META_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
