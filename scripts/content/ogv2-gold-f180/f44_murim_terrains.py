#!/usr/bin/env python3
"""OGv2 Gold Standard F180 — Worker F44: Murim-Wuxia Part 2 Beodeul Ground Terrains (5 sprites).

Authors 5 full-bleed 64x64 (`4x4` tiles, 4096/4096 opaque, 100% toroidal-seamless mod 64)
Beodeul-calm ground terrains locked 100% to `harness/object-gen-v2/palettes/murim-wuxia.json`
(`pv=0`, `av=0`, `#000000=0`, `max_oklab_dl <= 18.0`, `max_adj_dl <= 2.8`, zero 16px grid lines,
Jiangnan blue-granite, celadon jade-slate, crimson lacquer wood, ZERO yellow cast):

  1. mu-f18-ter-bluestone-arena-pave.png (passable) — Jianghu martial courtyard blue-slate flagstones (flagstone/stone)
  2. mu-f18-ter-bamboo-grove-loam.png    (passable) — Shaded emerald bamboo-forest moss & fallen bamboo-leaf earth (moss/foliage)
  3. mu-f18-ter-mountain-plank-trail.png (passable) — Cliffside weathered jujube/cedar mountain boardwalk planks (floorwood/wood)
  4. mu-f18-ter-sect-lacquer-parquet.png (passable) — Grand Sect Hall polished dark rosewood parquet indoor floor (darkwood/wood)
  5. mu-f18-ter-jade-lotus-pond.png      (blocked)  — Serene celadon-emerald Jiangnan lotus-pond water (teal/water)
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
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
OUT_ROOT = ROOT / "tiledata" / "murim-wuxia" / "ogv2-f180"
PIECES_DIR = OUT_ROOT / "pieces"
META_PATH = OUT_ROOT / "meta_f44.json"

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
    for _ in range(6):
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


# ==============================================================================
# 1. mu-f18-ter-bluestone-arena-pave.png (passable)
# ==============================================================================

def make_bluestone_arena_pave() -> Image.Image:
    """64x64 Jianghu martial courtyard blue-slate flagstones (flagstone/stone, shifted ashlar joints).

    Palette span: concrete[2] #676f7a (L=53.87) .. stone[4] #979fa8 (L=69.89) => dL = 16.02 <= 18.0.
    Every color is cool Jiangnan blue-granite (B > G > R, ZERO yellow cast).
    8 dressed ashlar courses of heights [8, 8, 9, 7, 8, 8, 9, 7] shifted by y_off=4 so horizontal
    seams fall at {3, 11, 19, 28, 35, 43, 51, 60} and vertical seams avoid every 16px boundary.
    """
    s_joint0 = col("concrete", 2)   # #676f7a (L=53.87) 3-way T-junction mortar pocket
    s_joint1 = col("pavement", 3)   # #6d747f (L=55.68) 1-step ashlar mortar joint
    s_blue_m = col("kawara", 4)     # #68778a (L=56.38) cool blue-slate damp joint & chisel furrow
    s_bevel  = col("flagstone", 3)  # #757c83 (L=58.27) shaded lower/right slab bevel
    s_dark   = col("ibushi", 4)     # #777f89 (L=59.32) cool slate slab shade
    s_vein   = col("tile", 4)       # #7088a0 (L=61.67) Jiangnan青石 blue-slate mineral vein
    s_mid    = col("stone", 3)      # #818993 (L=62.68) primary dressed bluestone slab body
    s_blue   = col("rooftile", 4)   # #828f9e (L=64.46) cool blue-granite slab body B
    s_lite   = col("pavement", 4)   # #8a919b (L=65.42) sunlit slab upper body
    s_glint  = col("kawara", 5)     # #8795a8 (L=66.51) cool blue-slate north bevel
    s_hi0    = col("flagstone", 4)  # #9399a0 (L=68.03) crisp chiseled top-left highlight
    s_hi1    = col("stone", 4)      # #979fa8 (L=69.89) sunlit chiseled crest highlight

    grain = _toroidal_grain(64, 64, seed=4401, rx=3, ry=1)
    chisel = _toroidal_grain(64, 64, seed=4402, rx=1, ry=1)
    im = Image.new("RGBA", (64, 64), s_mid)
    px = im.load()

    # Course specs: (height, x_off, slab_widths summing to 64).
    # Verified: all vertical seams (x_off + partial_sum) % 64 stay >=2px away from {0, 15, 16, 31, 32, 47, 48, 63}.
    course_specs: list[tuple[int, int, list[int]]] = [
        (8, 6,  [15, 17, 18, 14]),  # v-seams at x = 6, 21, 38, 56
        (8, 13, [14, 15, 16, 19]),  # v-seams at x = 13, 27, 42, 58
        (9, 4,  [16, 18, 17, 13]),  # v-seams at x = 4, 20, 38, 55
        (7, 11, [15, 17, 16, 16]),  # v-seams at x = 11, 26, 43, 59
        (8, 5,  [17, 15, 18, 14]),  # v-seams at x = 5, 22, 37, 55
        (8, 12, [14, 16, 15, 19]),  # v-seams at x = 12, 26, 42, 57
        (9, 3,  [18, 16, 17, 13]),  # v-seams at x = 3, 21, 37, 54
        (7, 10, [15, 18, 16, 15]),  # v-seams at x = 10, 25, 43, 59
    ]

    # Precompute course lookup for ry = (y - 4) % 64
    y_to_course: list[tuple[int, int, int]] = []
    for ci, (ch, _, _) in enumerate(course_specs):
        for sy in range(ch):
            y_to_course.append((ci, sy, ch))
    assert len(y_to_course) == 64

    for y in range(64):
        ry = (y - 4) % 64
        ci, sy, ch = y_to_course[ry]
        _, x_off, widths = course_specs[ci]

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

            sh = h32(ci, si, 4409)
            slab_family = sh % 4  # 0: cool blue-slate, 1: mid granite, 2: pale granite, 3: veined青石
            g = grain[y][x]
            ch_g = chisel[y][x]

            is_h_seam = (sy == ch - 1)
            is_v_seam = (sx == 0)
            is_tl_chamfer = (sy == 0 and sx == 1)
            is_tr_chamfer = (sy == 0 and sx == sw - 1)
            is_bl_chamfer = (sy == ch - 2 and sx == 1)
            is_br_chamfer = (sy == ch - 2 and sx == sw - 1)

            if is_h_seam and is_v_seam:
                c_out = s_joint0
            elif is_h_seam:
                if sx in (1, sw - 1):
                    c_out = s_joint0 if ((ci + si) % 2 == 0) else s_joint1
                else:
                    c_out = s_blue_m if ((x + ci * 5) % 6 == 0) else s_joint1
            elif is_v_seam:
                if sy in (0, ch - 2):
                    c_out = s_joint0 if ((ci + si) & 1) == 0 else s_joint1
                else:
                    c_out = s_blue_m if ((y + si * 3) % 5 == 0) else s_joint1
            elif is_br_chamfer or is_bl_chamfer:
                c_out = s_joint1 if is_br_chamfer else s_bevel
            elif is_tl_chamfer or is_tr_chamfer:
                c_out = s_mid if is_tl_chamfer else s_bevel
            elif sy == 0:
                # Crisp 3/4 north sunlit chiseled bevel along upper edge of bluestone slab
                hi_span_start = 2 + (sh % 3)
                hi_span_end = sw - 3 - ((sh >> 2) % 3)
                if hi_span_start <= sx <= hi_span_end:
                    if slab_family == 2 and g > -0.10:
                        c_out = s_hi1 if g > 0.16 else s_hi0
                    elif slab_family in (0, 3):
                        c_out = s_hi0 if g > 0.08 else s_glint
                    else:
                        c_out = s_hi0 if g > -0.05 else s_lite
                else:
                    c_out = s_glint if slab_family in (0, 3) else s_lite
            elif sy == ch - 2:
                # Subtle south lower bevel before horizontal mortar joint
                c_out = s_bevel if g < 0.08 else (s_dark if slab_family != 2 else s_mid)
            elif sx == sw - 1:
                # Subtle east right-hand bevel before next vertical mortar joint
                c_out = s_bevel if g < 0.12 else s_dark
            elif sx == 1:
                # Subtle west sunlit inner shoulder
                c_out = s_glint if slab_family in (0, 3) else s_lite
            else:
                # Interior dressed bluestone slab face with faint diagonal mason chisel tooling
                diag = ((sx + sy + (sh >> 4)) % 5 == 0) and (ch_g > 0.22)
                vein_hit = (slab_family == 3) and (((sx - sy * 2 + (sh & 7)) % 9) in (0, 1)) and (g < 0.12)
                if vein_hit:
                    c_out = s_vein if g > -0.22 else s_blue_m
                elif slab_family == 0:
                    if diag:
                        c_out = s_glint
                    elif g > 0.16:
                        c_out = s_blue
                    elif g < -0.20:
                        c_out = s_dark
                    else:
                        c_out = s_vein if g < -0.04 else s_mid
                elif slab_family == 1:
                    if diag:
                        c_out = s_lite
                    elif g > 0.20:
                        c_out = s_blue
                    elif g < -0.22:
                        c_out = s_dark
                    else:
                        c_out = s_mid
                elif slab_family == 2:
                    if diag:
                        c_out = s_hi0
                    elif g > 0.12:
                        c_out = s_lite
                    elif g < -0.20:
                        c_out = s_mid
                    else:
                        c_out = s_blue
                else:
                    c_out = s_blue if g > 0.06 else s_mid

            px[x, y] = c_out

    # Subtle martial-arena weathered corner spalls / spear-butt nicks (away from 16px seams)
    nicks = [(9, 10), (31 - 4, 18), (44, 27), (19, 42), (52, 50), (35, 59)]
    for nx0, ny0 in nicks:
        _stamp_mod64(px, nx0, ny0, [
            (0, 0, s_blue_m), (1, 0, s_bevel),
            (0, -1, s_dark),
        ])

    ordered = [
        s_joint0, s_joint1, s_blue_m, s_bevel, s_dark,
        s_vein, s_mid, s_blue, s_lite, s_glint, s_hi0, s_hi1,
    ]
    _cushion_ordered_mod64(im, ordered, max_step=4)
    return im


# ==============================================================================
# 2. mu-f18-ter-bamboo-grove-loam.png (passable)
# ==============================================================================

def make_bamboo_grove_loam() -> Image.Image:
    """64x64 shaded emerald bamboo-forest moss & fallen bamboo-leaf earth (moss/foliage).

    Palette span: foliage[3] #096b55 (L=47.13) .. green[3] #3c9858 (L=60.81) => dL = 13.68 <= 18.0.
    Velvety shaded emerald/celadon moss cushions, cool damp bamboo-forest humus pockets, and
    crisp slender lance-shaped fallen bamboo leaves (댓잎) in fresh emerald, sage-jade, and cool taupe.
    """
    b_deep   = col("foliage", 3)  # #096b55 (L=47.13) deep emerald bamboo-shade moss root
    b_moss0  = col("moss", 2)     # #496556 (L=47.98) shaded jade-moss carpet base
    b_loam0  = col("cedar", 2)    # #6d5859 (L=48.18) cool damp bamboo-grove loam soil
    b_mid0   = col("midori", 3)   # #3d6a5a (L=48.67) pine-emerald shaded moss
    b_grn0   = col("green", 2)    # #247048 (L=48.76) rich emerald moss tuft
    b_bridge = col("lawn", 2)     # #3d7b39 (L=52.50) mid forest-moss bridge tone
    b_sheath = col("straw", 2)    # #747873 (L=56.77) silver-sage dry fallen bamboo leaf
    b_loam1  = col("cedar", 3)    # #8a7470 (L=57.85) cool taupe dry bamboo culm leaf
    b_emr    = col("foliage", 4)  # #248e6a (L=57.86) vibrant emerald moss & fresh bamboo leaf
    b_mid1   = col("midori", 4)   # #588868 (L=58.30) celadon-emerald moss body
    b_moss1  = col("moss", 3)     # #668772 (L=59.20) sunlit sage-jade moss & bamboo leaf
    b_grn1   = col("green", 3)    # #3c9858 (L=60.81) dappled emerald canopy highlight

    soil_grain = _toroidal_grain(64, 64, seed=4411, rx=5, ry=3)
    moss_grain = _toroidal_grain(64, 64, seed=4412, rx=2, ry=1)
    im = Image.new("RGBA", (64, 64), b_mid0)
    px = im.load()

    # Layer A: Calm shaded emerald moss carpet & subtle cool damp forest loam pockets
    for y in range(64):
        for x in range(64):
            sg = soil_grain[y][x]
            mg = moss_grain[y][x]
            if sg < -0.20:
                # Cool damp bamboo-forest humus pocket between moss cushions
                if mg > 0.22:
                    px[x, y] = b_sheath
                elif mg > -0.10:
                    px[x, y] = b_loam0
                else:
                    px[x, y] = b_moss0
            elif sg > 0.16:
                # Dappled sunlit jade-emerald moss cushion
                if mg > 0.20:
                    px[x, y] = b_moss1
                elif mg > -0.02:
                    px[x, y] = b_mid1
                elif mg > -0.18:
                    px[x, y] = b_emr
                else:
                    px[x, y] = b_bridge
            else:
                # Mid-shaded velvety bamboo-forest moss weave
                if mg > 0.20:
                    px[x, y] = b_emr
                elif mg > 0.04:
                    px[x, y] = b_bridge
                elif mg < -0.24:
                    px[x, y] = b_deep
                elif mg < -0.08:
                    px[x, y] = b_moss0
                else:
                    px[x, y] = b_grn0 if ((x + y) & 2) == 0 else b_mid0

    # Layer B: Crisp 2-4px Beodeul 737-style velvety moss blade clusters on jittered 16x16 lattice
    moss_tufts: list[list[tuple[int, int, RGBA]]] = [
        [(0, 0, b_bridge), (1, 0, b_emr), (2, 0, b_emr), (1, -1, b_moss1), (0, 1, b_deep), (1, 1, b_grn0)],
        [(0, 0, b_grn0), (1, 0, b_bridge), (2, 0, b_mid1), (0, -1, b_emr), (1, -1, b_grn1)],
        [(0, 0, b_moss0), (1, 0, b_bridge), (1, -1, b_mid1), (2, -1, b_moss1)],
        [(0, 0, b_loam0), (1, 0, b_loam0), (2, 0, b_moss0)],
        [],
        [],
    ]
    for gy in range(16):
        for gx in range(16):
            hs = h32(gx, gy, 4417)
            cx = (gx * 4 + (gy % 2) * 2 + (hs & 1) + 1) % 64
            cy = (gy * 4 + ((hs >> 2) & 1) + 2) % 64
            motif = moss_tufts[(hs >> 4) % len(moss_tufts)]
            if motif:
                _stamp_mod64(px, cx, cy, motif)

    _despeckle_mod64(im, passes=2)

    # Layer C: 20 crisp slender lance-shaped fallen bamboo leaves (댓잎, 5-6px 1px-thin blades)
    # Stamped AFTER despeckle with soft moss/bridge cushions so every bamboo leaf reads sharply!
    bamboo_leaves: list[tuple[int, int, int, int]] = [
        (5,  5,  0, 0), (21, 7,  1, 2), (38, 4,  2, 1), (54, 8,  3, 0),
        (12, 14, 2, 1), (28, 13, 0, 2), (46, 17, 1, 0), (60, 20, 2, 2),
        (6,  25, 1, 1), (23, 24, 3, 0), (36, 27, 0, 2), (51, 26, 2, 1),
        (13, 35, 0, 2), (29, 37, 2, 0), (44, 34, 3, 1), (58, 38, 1, 2),
        (5,  46, 2, 0), (20, 50, 1, 2), (37, 48, 0, 1), (52, 55, 2, 0),
    ]
    leaf_palettes = [
        (b_loam1, b_sheath, b_moss0),   # 0: dry cool-taupe fallen bamboo leaf
        (b_moss1, b_sheath, b_bridge),  # 1: weathered silver-sage bamboo leaf
        (b_grn1,  b_emr,    b_bridge),  # 2: fresh fallen emerald bamboo leaf
    ]
    for lx, ly, ang, ckind in bamboo_leaves:
        c_tip, c_body, c_shad = leaf_palettes[ckind]
        if ang == 0:
            # Crisp 6px ENE slender bamboo blade + 1px underside shadow
            pts = [
                (-2, 1, c_body), (-1, 1, c_tip), (0, 1, c_shad), (1, 1, c_shad),
                (-1, 0, c_shad), (0, 0, c_tip), (1, 0, c_tip), (2, 0, c_body),
                (2, -1, c_body), (3, -1, c_tip),
            ]
        elif ang == 1:
            # Crisp 6px ESE slender bamboo blade
            pts = [
                (-2, -1, c_tip), (-1, -1, c_body),
                (-1, 0, c_shad), (0, 0, c_tip), (1, 0, c_tip), (2, 0, c_body),
                (1, 1, c_shad), (2, 1, c_body), (3, 1, c_tip),
            ]
        elif ang == 2:
            # Slender 5px horizontal bamboo blade
            pts = [
                (-2, 0, c_body), (-1, 0, c_tip), (0, 0, c_tip), (1, 0, c_tip), (2, 0, c_body),
                (-1, 1, c_shad), (0, 1, c_shad), (1, 1, c_shad),
            ]
        else:
            # Slender 5px NNE diagonal bamboo blade
            pts = [
                (-1, 2, c_body), (0, 2, c_shad),
                (0, 1, c_tip), (1, 1, c_shad),
                (0, 0, c_body), (1, 0, c_tip),
                (1, -1, c_body), (2, -1, c_tip),
            ]
        _stamp_mod64(px, lx, ly, pts)

    return im


# ==============================================================================
# 3. mu-f18-ter-mountain-plank-trail.png (passable)
# ==============================================================================

def make_mountain_plank_trail() -> Image.Image:
    """64x64 cliffside weathered jujube/cedar mountain boardwalk planks (floorwood/wood).

    Palette span: wood[3] #594244 (L=40.47) .. cedar[3] #8a7470 (L=57.85) => dL = 17.38 <= 18.0.
    Pure cohesive rose-jujube & weathered mountain-cedar ramps (`floorwood`/`wood`/`cedar`, ZERO
    orange/yellow blotches), 8 horizontal 8px planks shifted by y_off=4 (seams off 16px boundaries),
    staggered butt joints, longitudinal wood grain streaks, and wrought-iron cliff spikes (잔도 철못).
    """
    m_seam  = col("wood", 3)       # #594244 (L=40.47) 1px plank gap seam & peg recess
    m_fw0   = col("floorwood", 2)  # #6e4f4b (L=45.96) jujube-redwood lower bevel & heartwood streak
    m_dw    = col("darkwood", 5)   # #6a5153 (L=46.16) weathered cedar shadow grain & knot core
    m_ced0  = col("cedar", 2)      # #6d5859 (L=48.18) mist-weathered cliffside cedar body A
    m_wd0   = col("wood", 4)       # #715857 (L=48.56) seasoned mountain plank body B
    m_fw1   = col("floorwood", 3)  # #8f6d66 (L=56.66) sunlit jujube boardwalk plank face
    m_wd1   = col("wood", 5)       # #8c736d (L=57.76) sunlit weathered cedar plank face
    m_ced1  = col("cedar", 3)      # #8a7470 (L=57.85) mist-silvered cliff plank top bevel

    # Wrought-iron spike colors (stamped only on 2px peg heads so iron grey never bleeds into wood)
    m_iron0 = col("flagstone", 2)  # #585f67 (L=48.22) wrought-iron spike body
    m_iron1 = col("stone", 2)      # #5f6771 (L=51.04) wrought-iron spike highlight

    grain_long = _toroidal_grain(64, 64, seed=4421, rx=8, ry=0)
    grain_fine = _toroidal_grain(64, 64, seed=4422, rx=3, ry=0)
    im = Image.new("RGBA", (64, 64), m_wd0)
    px = im.load()

    # 8 rows of 8px-high mountain boardwalk planks; butt joints avoid {0, 15, 16, 31, 32, 47, 48, 63}.
    plank_rows: list[tuple[int, list[int]]] = [
        (6,  [31, 33]),      # butt joints at x = 6, 37
        (19, [20, 21, 23]),  # butt joints at x = 19, 39, 60
        (11, [33, 31]),      # butt joints at x = 11, 44
        (25, [19, 22, 23]),  # butt joints at x = 25, 44, 2
        (5,  [34, 30]),      # butt joints at x = 5, 39
        (18, [20, 21, 23]),  # butt joints at x = 18, 38, 59
        (9,  [30, 34]),      # butt joints at x = 9, 39
        (21, [19, 20, 25]),  # butt joints at x = 21, 40, 60
    ]

    peg_coords: list[tuple[int, int, RGBA]] = []

    for y in range(64):
        ry = (y - 4) % 64
        row = ry // 8
        sy = ry % 8
        x_off, widths = plank_rows[row]

        for x in range(64):
            rx = (x - x_off) % 64
            bi = 0
            bx = rx
            for idx_w, bw in enumerate(widths):
                if bx < bw:
                    bi = idx_w
                    break
                bx -= bw
            bw = widths[bi]

            bh = h32(row, bi, 4429)
            timber_kind = bh % 3  # 0: sunlit jujubeplank, 1: mist-weathered cedar, 2: shaded seasoned cedar
            gl = 0.72 * grain_long[y][x] + 0.28 * grain_fine[y][x]

            hi_start = 2 + (bh % 4)
            hi_end = bw - 3 - ((bh >> 3) % 4)

            if bx in (2, bw - 2) and sy in (2, 5):
                peg_coords.append((x, y, m_iron1 if sy == 2 else m_iron0))

            if sy == 7:
                # 1px horizontal boardwalk gap/seam between planks
                c_out = m_seam if ((x + row * 3) % 6 != 0) else m_fw0
            elif bx == 0:
                # 1px vertical butt joint between plank ends
                c_out = m_seam if sy in (0, 6) else m_dw
            elif sy == 0:
                # Crisp sunlit top bevel along upper plank edge
                if hi_start <= bx <= hi_end:
                    if timber_kind == 0:
                        c_out = m_fw1 if gl > -0.18 else m_wd1
                    elif timber_kind == 1:
                        c_out = m_ced1 if gl > -0.15 else m_wd1
                    else:
                        c_out = m_wd1 if gl > 0.02 else m_wd0
                else:
                    c_out = m_wd0 if timber_kind != 0 else m_fw1
            elif sy == 6:
                # Shaded lower plank bevel above seam
                c_out = m_fw0 if timber_kind == 0 else (m_dw if gl < -0.05 else m_ced0)
            else:
                # Calm longitudinal weathered mountain plank body (sy in 1..5)
                knot_x = 8 + ((bh >> 5) % max(4, bw - 16))
                is_knot = ((bh & 8) != 0) and (sy == 3) and (abs(bx - knot_x) <= 1)
                if is_knot:
                    c_out = m_dw if bx == knot_x else m_fw0
                elif timber_kind == 0:
                    # Warm rose-jujube plank (predominantly m_fw1/m_wd1 with single calm heartwood streak)
                    if sy == 3 and gl < -0.18:
                        c_out = m_wd0
                    elif gl > 0.14:
                        c_out = m_wd1
                    else:
                        c_out = m_fw1
                elif timber_kind == 1:
                    # Mist-weathered silver-cedar plank
                    if sy == 3 and gl < -0.18:
                        c_out = m_ced0
                    elif gl > 0.14:
                        c_out = m_ced1
                    else:
                        c_out = m_wd1
                else:
                    # Deeper seasoned mountain cedar plank for gentle board-to-board rhythm
                    if sy == 2 and gl > 0.24:
                        c_out = m_fw1
                    elif gl < -0.22:
                        c_out = m_fw0
                    else:
                        c_out = m_wd0 if gl > -0.04 else m_ced0

            px[x, y] = c_out

    for px_x, px_y, c_peg in peg_coords:
        px[px_x, px_y] = c_peg

    return im


# ==============================================================================
# 4. mu-f18-ter-sect-lacquer-parquet.png (passable)
# ==============================================================================

def make_sect_lacquer_parquet() -> Image.Image:
    """64x64 Grand Sect Hall polished dark rosewood parquet indoor floor (darkwood/wood).

    Palette span: brick[1] #4a2236 (L=31.47) .. wood[4] #715857 (L=48.56) => dL = 17.09 <= 18.0.
    Chinese Grand Hall 8x8 basketweave (정자문 井字紋) dark rosewood (자단목) parquet shifted by
    (x_off=2, y_off=2) so EVERY 4px lath joint misses {0, 15, 16, 31, 32, 47, 48, 63}, accented
    with refined crimson-lacquer (주칠) corner inlay pins and diagonal satin hall-lantern sheen.
    """
    p_lac0  = col("brick", 1)      # #4a2236 (L=31.47) deep crimson-lacquer bevel groove
    p_seam  = col("darkwood", 3)   # #402c32 (L=31.88) fine dark rosewood parquet joint
    p_wd0   = col("wood", 2)       # #443037 (L=33.48) shaded dark rosewood lath edge
    p_fw0   = col("floorwood", 1)  # #503539 (L=36.18) burgundy-rosewood lath body A
    p_crim0 = col("maple", 2)      # #71153d (L=36.96) deep crimson lacquer (주칠) corner inlay
    p_crim1 = col("brick", 2)      # #6b2c2b (L=38.17) warm vermilion-rosewood lacquer undertone
    p_dw1   = col("darkwood", 4)   # #543d41 (L=38.68) dark rosewood lath body B
    p_wd1   = col("wood", 3)       # #594244 (L=40.47) polished rosewood mid-tone
    p_crim2 = col("brick", 3)      # #893437 (L=44.59) glowing crimson-lacquer inlay glint
    p_fw1   = col("floorwood", 2)  # #6e4f4b (L=45.96) satin rosewood lacquer sheen
    p_dw2   = col("darkwood", 5)   # #6a5153 (L=46.16) polished rosewood upper bevel
    p_hi    = col("wood", 4)       # #715857 (L=48.56) soft specular hall-lantern bevel highlight

    grain_h = _toroidal_grain(64, 64, seed=4431, rx=4, ry=0)
    grain_v = _toroidal_grain(64, 64, seed=4432, rx=0, ry=4)
    im = Image.new("RGBA", (64, 64), p_dw1)
    px = im.load()

    for y in range(64):
        ry = (y - 2) % 64
        cy = ry // 8
        sy = ry % 8

        for x in range(64):
            rx = (x - 2) % 64
            cx = rx // 8
            sx = rx % 8

            # Gentle toroidal diagonal satin lacquer sheen across the Grand Hall floor
            sheen = 0.55 * math.sin(TAU * (x + y) / 64.0 + 0.6) + 0.45 * math.sin(TAU * (2 * x - y) / 64.0)
            horiz_block = ((cx + cy) % 2 == 0)

            # Check refined 2x2 crimson-lacquer (주칠) corner inlay pins at alternating 8x8 intersections
            # Intersections sit at sx in {7, 0}, sy in {7, 0} where corner_cx = (rx + 1) // 8 % 8, corner_cy = (ry + 1) // 8 % 8
            in_corner_x = sx in (7, 0)
            in_corner_y = sy in (7, 0)
            corner_ix = ((rx + 1) % 64) // 8
            corner_iy = ((ry + 1) % 64) // 8
            has_lacquer_pin = in_corner_x and in_corner_y and ((corner_ix + corner_iy) % 2 == 0)

            if has_lacquer_pin:
                if sx == 0 and sy == 0:
                    c_out = p_crim2 if sheen > -0.15 else p_crim1
                elif sx == 7 and sy == 7:
                    c_out = p_lac0
                else:
                    c_out = p_crim0 if sheen < 0.10 else p_crim1
            elif horiz_block:
                # Two horizontal 8x4 polished rosewood laths (lath 0: sy 0..3, lath 1: sy 4..7)
                li = sy // 4
                ly = sy % 4
                lh = h32(cx, cy * 2 + li, 4437)
                gh = grain_h[y][x] + 0.28 * sheen

                if sx == 7 or ly == 3:
                    # Fine parquet joint
                    if sx == 7 and ly == 3:
                        c_out = p_seam
                    elif ly == 3:
                        c_out = p_lac0 if ((lh & 3) == 0 and 2 <= sx <= 5) else p_seam
                    else:
                        c_out = p_seam if ly in (0, 2) else p_wd0
                elif sx == 0:
                    # Left sunlit butt bevel of horizontal lath
                    c_out = p_dw2 if (ly == 0 and gh > 0.05) else p_wd1
                elif ly == 0:
                    # Top sunlit bevel of horizontal rosewood lath
                    if 1 <= sx <= 5 and gh > 0.22:
                        c_out = p_hi if gh > 0.46 else p_dw2
                    elif gh > -0.08:
                        c_out = p_fw1 if (lh & 1) == 0 else p_wd1
                    else:
                        c_out = p_dw1
                elif ly == 2:
                    # Lower shaded bevel before horizontal joint
                    c_out = p_wd0 if gh < -0.12 else p_fw0
                else:
                    # Center grain of horizontal rosewood lath (ly == 1)
                    if gh > 0.26:
                        c_out = p_fw1
                    elif gh > 0.04:
                        c_out = p_wd1
                    elif gh < -0.22:
                        c_out = p_fw0
                    else:
                        c_out = p_crim1 if ((lh & 7) == 0 and 2 <= sx <= 4) else p_dw1
            else:
                # Two vertical 4x8 polished rosewood laths (lath 0: sx 0..3, lath 1: sx 4..7)
                li = sx // 4
                lx = sx % 4
                lh = h32(cx * 2 + li, cy, 4441)
                gv = grain_v[y][x] + 0.28 * sheen

                if sy == 7 or lx == 3:
                    # Fine parquet joint
                    if sy == 7 and lx == 3:
                        c_out = p_seam
                    elif lx == 3:
                        c_out = p_lac0 if ((lh & 3) == 0 and 2 <= sy <= 5) else p_seam
                    else:
                        c_out = p_seam if lx in (0, 2) else p_wd0
                elif sy == 0:
                    # Top sunlit butt bevel of vertical lath
                    c_out = p_dw2 if (lx == 0 and gv > 0.05) else p_wd1
                elif lx == 0:
                    # Left sunlit bevel of vertical rosewood lath
                    if 1 <= sy <= 5 and gv > 0.24:
                        c_out = p_hi if gv > 0.48 else p_dw2
                    elif gv > -0.08:
                        c_out = p_wd1 if (lh & 1) == 0 else p_fw1
                    else:
                        c_out = p_dw1
                elif lx == 2:
                    # Right shaded bevel before vertical joint
                    c_out = p_wd0 if gv < -0.10 else p_fw0
                else:
                    # Center grain of vertical rosewood lath (lx == 1)
                    if gv > 0.26:
                        c_out = p_fw1
                    elif gv > 0.04:
                        c_out = p_wd1
                    elif gv < -0.20:
                        c_out = p_fw0
                    else:
                        c_out = p_crim1 if ((lh & 7) == 0 and 2 <= sy <= 4) else p_dw1

            px[x, y] = c_out

    ordered = [
        p_lac0, p_seam, p_wd0, p_fw0, p_crim0, p_crim1,
        p_dw1, p_wd1, p_crim2, p_fw1, p_dw2, p_hi,
    ]
    _cushion_ordered_mod64(im, ordered, max_step=4)
    return im


# ==============================================================================
# 5. mu-f18-ter-jade-lotus-pond.png (blocked)
# ==============================================================================

def make_jade_lotus_pond() -> Image.Image:
    """64x64 serene celadon-emerald Jiangnan lotus-pond water (teal/water, blocked).

    Palette span: midori[4] #588868 (L=58.30) .. pink[4] #e09aa8 (L=75.84) => dL = 17.54 <= 18.0.
    Predominantly calm celadon-emerald pond water (`teal[3]` #3c9888 + `glass[4]` #5490a8 + `moss[3]`),
    crisp Beodeul horizontal 1-2px celadon water glints (`teal[4]` + `glass[5]`), 4 serene notched
    floating emerald lotus pads (연잎) off 16px seams, and 2 delicate pink lotus buds (연꽃 봉오리).
    """
    w_pad0  = col("midori", 4)   # #588868 (L=58.30) shaded emerald lotus-pad rim & pond depth
    w_moss0 = col("moss", 3)     # #668772 (L=59.20) celadon-sage deep water cushion
    w_pad1  = col("green", 3)    # #3c9858 (L=60.81) fresh emerald floating lotus pad body
    w_sky0  = col("tile", 4)     # #7088a0 (L=61.67) misty Jiangnan sky-slate reflection
    w_base  = col("teal", 3)     # #3c9888 (L=62.02) serene celadon-emerald pond water body
    w_cool  = col("glass", 4)    # #5490a8 (L=62.19) cool celadon-blue water reflection weave
    w_bud0  = col("pink", 3)     # #c47088 (L=64.49) crimson-rose lotus bud base
    w_pad2  = col("midori", 5)   # #7ea67e (L=68.48) sunlit lotus-pad vein & ripple cushion
    w_moss1 = col("moss", 4)     # #86a990 (L=70.16) soft celadon ripple shoulder
    w_pad3  = col("foliage", 5)  # #48bb86 (L=71.26) sunlit emerald lotus-pad highlight
    w_glint = col("teal", 4)     # #6cbca0 (L=73.58) luminous celadon-jade ripple glint
    w_shim  = col("glass", 5)    # #86b8c8 (L=75.29) crisp pale-celadon water specular shimmer
    w_bud1  = col("pink", 4)     # #e09aa8 (L=75.84) delicate pink lotus bud tip

    water_grain = _toroidal_grain(64, 64, seed=4451, rx=8, ry=1)
    im = Image.new("RGBA", (64, 64), w_base)
    px = im.load()

    # Layer A: Calm horizontal celadon-emerald water drift (pure teal/celadon, zero grey blobs)
    for y in range(64):
        for x in range(64):
            g = water_grain[y][x]
            if g < -0.22:
                px[x, y] = w_moss0
            elif g > 0.20:
                px[x, y] = w_cool
            else:
                px[x, y] = w_base

    # Layer B: Crisp Beodeul horizontal 1-2px tapered celadon water ripples (staggered off 16px seams)
    ripples: list[tuple[int, int, int, int]] = [
        (4,  3,  8, 0), (26, 4,  9, 1), (48, 5,  7, 0),
        (13, 11, 7, 1), (35, 10, 8, 0), (55, 12, 7, 1),
        (3,  19, 9, 1), (24, 18, 7, 0), (49, 20, 8, 1),
        (11, 27, 8, 0), (32, 28, 9, 1), (54, 26, 7, 0),
        (5,  35, 7, 1), (29, 36, 8, 0), (47, 34, 8, 1),
        (14, 44, 9, 0), (37, 43, 7, 1), (56, 45, 7, 0),
        (4,  52, 8, 1), (25, 53, 8, 0), (44, 51, 7, 1),
        (15, 60, 8, 0), (38, 59, 9, 1),
    ]
    for rx0, ry0, rlen, rkind in ripples:
        pts: list[tuple[int, int, RGBA]] = []
        for i in range(rlen):
            if i in (0, rlen - 1):
                pts.append((i, 0, w_moss1))
            elif i in (1, rlen - 2):
                pts.append((i, 0, w_glint))
            elif rkind == 1 and i == rlen // 2:
                pts.append((i, 0, w_shim))
            else:
                pts.append((i, 0, w_glint))
        if rkind == 0 and rlen >= 7:
            for i in range(2, rlen - 2):
                pts.append((i, 1, w_pad2 if i in (2, rlen - 3) else w_moss1))
        _stamp_mod64(px, rx0, ry0, pts)

    # Layer C: 4 serene notched floating emerald lotus pads (연잎, 6x5 / 5x4 px) placed off 16px seams
    # Pad centers chosen so pads do not cross 16px boundaries or crowd the pond:
    lotus_pads: list[tuple[int, int, int, bool]] = [
        (10, 9,  0, True),   # NW quadrant lotus pad + blooming pink lotus bud on right
        (42, 22, 1, False),  # NE-mid quadrant notched lotus pad
        (21, 39, 1, True),   # SW-mid quadrant lotus pad + pink lotus bud on left
        (53, 54, 0, False),  # SE quadrant notched lotus pad
    ]
    for cx, cy, notch_side, with_bud in lotus_pads:
        # Subtle 1px broken water-ring arc hugging the floating lotus pad
        ring_pts: list[tuple[int, int, RGBA]] = [
            (-4, 0, w_pad2), (-4, 1, w_moss1),
            (4, 0, w_pad2), (4, 1, w_moss1),
            (-2, 3, w_pad2), (-1, 3, w_moss1), (0, 3, w_moss1), (1, 3, w_pad2),
        ]
        # 6x5 notched round emerald lotus leaf (V-notch on east if notch_side==0 else west)
        pad_pts: list[tuple[int, int, RGBA]] = [
            # Row -2 (sunlit upper rim)
            (-1, -2, w_pad3), (0, -2, w_pad3), (1, -2, w_pad2),
            # Row -1
            (-2, -1, w_pad3), (-1, -1, w_pad3), (0, -1, w_pad1), (1, -1, w_pad1), (2, -1, w_pad2),
            # Row 0 (center navel vein + V-notch on one side)
            (-3, 0, w_pad1), (-2, 0, w_pad1), (-1, 0, w_pad2), (0, 0, w_moss1), (1, 0, w_pad1), (2, 0, w_pad1), (3, 0, w_pad0),
            # Row +1
            (-2, 1, w_pad0), (-1, 1, w_pad1), (0, 1, w_pad1), (1, 1, w_pad1), (2, 1, w_pad0),
            # Row +2 (shaded south water-contact rim)
            (-1, 2, w_pad0), (0, 2, w_pad0), (1, 2, w_pad0),
        ]
        if notch_side == 0:
            # Carve crisp east V-notch in the lotus leaf so it reads unmistakably as a lotus pad
            pad_pts = [p for p in pad_pts if not (p[0] >= 2 and p[1] == 0)]
            pad_pts.extend([(2, 0, w_base), (3, 0, w_base)])
        else:
            pad_pts = [p for p in pad_pts if not (p[0] <= -2 and p[1] == 0)]
            pad_pts.extend([(-2, 0, w_base), (-3, 0, w_base)])

        _stamp_mod64(px, cx, cy, ring_pts + pad_pts)

    # Cushion ONLY pure water + emerald lotus tones (ZERO pink inside water ripples!)
    ordered = [
        w_pad0, w_moss0, w_pad1, w_base, w_cool,
        w_pad2, w_moss1, w_pad3, w_glint, w_shim,
    ]
    _cushion_ordered_mod64(im, ordered, max_step=4)

    # Stamp the 2 delicate pink lotus buds cleanly beside their lotus pads AFTER water cushioning
    for cx, cy, notch_side, with_bud in lotus_pads:
        if with_bud:
            bx_off = 4 if notch_side == 0 else -4
            bud_pts: list[tuple[int, int, RGBA]] = [
                (bx_off, -2, w_bud1),
                (bx_off - 1, -1, w_bud0), (bx_off, -1, w_bud1), (bx_off + 1, -1, w_bud0),
                (bx_off - 1, 0, w_pad2), (bx_off, 0, w_bud0), (bx_off + 1, 0, w_pad2),
                (bx_off, 1, w_pad1),
            ]
            _stamp_mod64(px, cx, cy, bud_pts)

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


META_F44: list[dict[str, object]] = [
    {
        "id": "mu-f18-ter-bluestone-arena-pave",
        "name": "강호 연무장 강남 청석 판석 바닥",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["murim-wuxia", "terrain", "bluestone", "flagstone", "arena", "courtyard"],
        "description": "차분한 청회색 강남 청화강암 판석을 16px 격자에 걸리지 않게 엇갈려 깔고 정교한 끌자국을 살린 무림 연무장 포석 바닥 (64x64 심리스)",
    },
    {
        "id": "mu-f18-ter-bamboo-grove-loam",
        "name": "취죽림 비취 이끼·낙엽 흙바닥",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["murim-wuxia", "terrain", "bamboo", "moss", "loam", "forest"],
        "description": "깊은 대숲 그늘 아래 촉촉한 비취빛 이끼 융단과 가늘고 뾰족한 푸른·마른 댓잎이 내려앉은 죽림 오솔길 흙바닥 (64x64 심리스)",
    },
    {
        "id": "mu-f18-ter-mountain-plank-trail",
        "name": "절벽 잔도 대추·삼나무 널빤지 길",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["murim-wuxia", "terrain", "plank", "boardwalk", "mountain", "cliff", "wood"],
        "description": "운무 서린 산악 절벽을 따라 무쇠 잔도 못으로 단단히 고정한 풍화 대추나무·삼나무 널빤지 잔도 바닥 (64x64 심리스)",
    },
    {
        "id": "mu-f18-ter-sect-lacquer-parquet",
        "name": "명문 대청 자단 주칠 정자문 쪽마루",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["murim-wuxia", "terrain", "indoor", "parquet", "rosewood", "lacquer", "sect-hall"],
        "description": "은은한 비단결 광택이 흐르는 자단목 정자문(井字紋) 쪽마루 교차점마다 진홍 주칠 장식을 박아 넣은 문파 대청 실내 마루 바닥",
    },
    {
        "id": "mu-f18-ter-jade-lotus-pond",
        "name": "강남 비취 연못 연잎 수면",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "passage": "blocked",
        "tags": ["murim-wuxia", "terrain", "water", "pond", "lotus", "celadon", "blocked"],
        "description": "고요한 청자·비취빛 강남 연못 물결 위로 이슬 맺힌 푸른 연잎과 연분홍 연꽃 봉오리가 떠 있는 통행 불가 연못 수면",
    },
]


def main() -> int:
    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
    from objectgen_v2.palette import _rgb_to_oklab_l100, load_palette, verify_sprite

    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    builders: list[tuple[str, Callable[[], Image.Image]]] = [
        ("mu-f18-ter-bluestone-arena-pave.png", make_bluestone_arena_pave),
        ("mu-f18-ter-bamboo-grove-loam.png", make_bamboo_grove_loam),
        ("mu-f18-ter-mountain-plank-trail.png", make_mountain_plank_trail),
        ("mu-f18-ter-sect-lacquer-parquet.png", make_sect_lacquer_parquet),
        ("mu-f18-ter-jade-lotus-pond.png", make_jade_lotus_pond),
    ]

    allowed = load_palette(PALETTE_PATH)
    with tempfile.TemporaryDirectory(prefix="stage_f44_murim_ter_") as tmp_s:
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
            if res.returncode != 0 or "Summary: 5/5 PASS" not in res.stdout:
                raise RuntimeError(f"CLI verify did not pass 5/5 (rc={res.returncode}): {res.stdout}")

        for src in staged_paths:
            shutil.copy2(src, PIECES_DIR / src.name)

    META_PATH.write_text(json.dumps(META_F44, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Published 5/5 verified murim-wuxia terrains -> {PIECES_DIR}")
    print(f"Wrote metadata -> {META_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
