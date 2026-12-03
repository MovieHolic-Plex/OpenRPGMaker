#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 12 — Worker G01: Farm-Valley Beodeul Ground Terrains (6 sprites).

Authors 6 full-bleed 64x64 (`4x4` tiles, 100% opaque, toroidal seamless mod 64)
Beodeul-grammar calm ground terrains directly from `harness/object-gen-v2/palettes/farm-valley.json`:
  1. fm-ter-meadow-grass.png  (lawn[2..4] + moss[3], 2-4px Beodeul blade clusters, adj_dl ~ 1.4)
  2. fm-ter-dirt-lane.png     (earth[1..4] calm packed country soil with wheel-rut & pebble weave)
  3. fm-ter-tilled-soil.png   (8px-period moist plowed soil ridges, soil/earth steps, dL <= 18, adj <= 2.8)
  4. fm-ter-cobble-yard.png   (8px-course rounded irregular cobbles, lane[0..5], 1-step mortar & top glint)
  5. fm-ter-stream-water.png  (calm country creek water, adjacent teal/blue mid-tones, dL <= 17, adj <= 2.2)
  6. fm-ter-pine-floor.png    (8px-high staggered warm pine planks, cedar/floorwood, dL <= 18, adj <= 2.6)
"""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
STAGE_DIR = ROOT / "tiledata" / "farm-valley" / "ogv2-w12" / "_stage_g01"
PIECES_DIR = ROOT / "tiledata" / "farm-valley" / "ogv2-w12" / "pieces"

TAU = 2.0 * math.pi
RGBA = tuple[int, int, int, int]


def _load_fable_ramps(path: Path) -> dict[str, list[RGBA]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        ramps[name] = [
            (int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16), 255)
            for hx in hex_list
        ]
    return ramps


RAMPS = _load_fable_ramps(PALETTE_PATH)


def col(ramp: str, idx: int) -> RGBA:
    return RAMPS[ramp][idx]


def h32(x: int, y: int, seed: int = 0) -> int:
    n = ((x & 0xFFFF) * 374761393 + (y & 0xFFFF) * 668265263 + seed * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def _toroidal_grain(w: int, h: int, seed: int, rx: int = 2, ry: int = 1) -> list[list[float]]:
    """Toroidally wrapped triangle-filtered grain (mod w, mod h) with compact support."""
    raw = [[(h32(x, y, seed) / 2147483647.5) - 1.0 for x in range(w)] for y in range(h)]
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
    """Eliminate any isolated 1px salt-pepper pixel whose 4-neighbors all differ (mod 64)."""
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
                    if nbs[0] == nbs[1]:
                        rep = nbs[0]
                    else:
                        rep = max(set(nbs), key=nbs.count)
                    changes.append((x, y, rep))
        if not changes:
            break
        for x, y, rep in changes:
            px[x, y] = rep


# ==============================================================================
# 1. fm-ter-meadow-grass.png
# ==============================================================================

def make_meadow_grass() -> Image.Image:
    """64x64 Beodeul meadow grass: lawn[2..4] + moss[3], lush 2-4px blade clusters, adj_dl ~ 1.4."""
    g_dark = col("lawn", 2)   # #3d7b39 (L=52.50) cool blade root shade
    g_base = col("lawn", 3)   # #4b8c3c (L=57.79) lush meadow turf mid
    g_moss = col("moss", 3)   # #768644 (L=59.16) warm clover/olive blade cluster
    g_lite = col("lawn", 4)   # #5c9c3d (L=62.85) sunlit grass blade tip

    im = Image.new("RGBA", (64, 64), g_base)
    px = im.load()

    # Layer A: Dense interwoven 2-4px Beodeul 737-style turf blade runs across a 16x16 jittered
    # lattice over 64x64 (4x4px average spacing, wrapping mod 64, zero 16px tile seams, zero giant blobs).
    blade_motifs: list[list[tuple[int, int, RGBA]]] = [
        # 0: 3px cool root run + 2px warm moss blade above
        [(0, 0, g_dark), (1, 0, g_dark), (2, 0, g_dark), (0, -1, g_moss), (1, -1, g_moss)],
        # 1: Classic Beodeul V-tuft (2px dark root, left/right sunlit tips, moss center)
        [(0, 0, g_dark), (1, 0, g_dark), (-1, -1, g_lite), (0, -1, g_moss), (1, -1, g_lite), (2, -1, g_lite)],
        # 2: 3px sunlit blade arch + 2px base root shadow
        [(0, -1, g_lite), (1, -1, g_lite), (2, -1, g_moss), (1, 0, g_dark), (2, 0, g_dark)],
        # 3: Compact 2x2 cool grass pocket + 2px moss edge
        [(0, 0, g_dark), (1, 0, g_dark), (0, 1, g_dark), (1, -1, g_moss), (2, -1, g_moss)],
        # 4: 4px gentle meadow blade sweep
        [(0, 0, g_moss), (1, 0, g_moss), (2, 0, g_lite), (3, 0, g_lite), (2, 1, g_dark), (3, 1, g_dark)],
        # 5: 3px dark root pocket under 2px sunlit sprout
        [(0, 1, g_dark), (1, 1, g_dark), (2, 1, g_dark), (0, 0, g_lite), (1, 0, g_lite)],
        # 6: Calm 3px olive-clover cluster
        [(0, 0, g_moss), (1, 0, g_moss), (2, 0, g_moss), (1, 1, g_moss)],
        # 7: Rest cell (keeps ~46% calm lawn[3] breathing room between blade clusters)
        [],
        # 8: Rest cell
        [],
    ]

    for gy in range(16):
        for gx in range(16):
            hs = h32(gx, gy, 137)
            cx = (gx * 4 + (gy % 2) * 2 + (hs & 1)) % 64
            cy = (gy * 4 + ((hs >> 2) & 1)) % 64
            motif = blade_motifs[(hs >> 4) % len(blade_motifs)]
            if motif:
                _stamp_mod64(px, cx, cy, motif)

    # Layer B: 20 hero Beodeul 3-blade grass tufts placed off 16px seams for crisp focal rhythm
    hero_tufts = [
        (5, 6), (21, 5), (38, 7), (54, 4),
        (13, 14), (29, 13), (45, 15), (61, 12),
        (7, 23), (24, 26), (41, 22), (57, 25),
        (11, 37), (27, 35), (44, 38), (59, 36),
        (4, 51), (19, 54), (35, 50), (51, 53),
    ]
    for idx, (tx, ty) in enumerate(hero_tufts):
        if idx % 2 == 0:
            _stamp_mod64(px, tx, ty, [
                (-1, -1, g_lite), (0, -1, g_lite), (1, -1, g_moss), (2, -1, g_lite),
                (0, 0, g_dark), (1, 0, g_dark), (2, 0, g_base),
            ])
        else:
            _stamp_mod64(px, tx, ty, [
                (0, -1, g_moss), (1, -1, g_lite), (2, -1, g_lite),
                (-1, 0, g_dark), (0, 0, g_dark), (1, 0, g_dark),
            ])

    _despeckle_mod64(im, passes=4)
    return im


# ==============================================================================
# 2. fm-ter-dirt-lane.png
# ==============================================================================

def make_dirt_lane() -> Image.Image:
    """64x64 packed country soil (earth[1..4]) with subtle wheel-rut tracks & pebble weave."""
    e0 = col("earth", 1)  # #7e5c44 (L=50.41) compacted rut/pebble shadow
    e1 = col("earth", 2)  # #8d6b4f (L=55.48) damp tamped earth
    e2 = col("earth", 3)  # #9c7a5a (L=60.45) warm country lane body
    e3 = col("earth", 4)  # #a98866 (L=64.93) sunlit packed crest & pebble crown

    im = Image.new("RGBA", (64, 64), e2)
    px = im.load()

    # Layer A: Crisp 2-4px horizontal tamped-soil cluster weave (zero big cloudy camo patches)
    for gy in range(32):
        for gx in range(16):
            hs = h32(gx, gy, 211)
            cx = (gx * 4 + (gy % 2) * 2 + (hs & 1)) % 64
            cy = (gy * 2 + ((hs >> 2) & 1)) % 64
            ln = 2 + ((hs >> 4) & 1)  # 2-3px horizontal run
            sel = (hs >> 6) % 10
            if sel in (0, 1, 2):
                _stamp_mod64(px, cx, cy, [(i, 0, e1) for i in range(ln)] + [(0, 1, e1)])
            elif sel == 3:
                _stamp_mod64(px, cx, cy, [(0, 0, e0), (1, 0, e0), (2, 0, e1)])
            elif sel in (4, 5):
                _stamp_mod64(px, cx, cy, [(i, 0, e3) for i in range(ln)] + [(1, 1, e2)])

    # Layer B: Two subtle parallel horizontal cart wheel-ruts (centered around y=19 and y=43, off 16px seams)
    grain_x = _toroidal_grain(64, 64, seed=223, rx=2, ry=0)
    for x in range(64):
        wob_a = round(0.9 * math.sin(TAU * x / 64.0 + 0.5))
        wob_b = round(0.9 * math.sin(TAU * x / 64.0 + 0.5 + 0.4))
        for ry_c in ((19 + wob_a) % 64, (43 + wob_b) % 64):
            g = grain_x[ry_c][x]
            # Upper sunlit lip pushed aside by cart wheel
            if g > -0.18:
                px[x, (ry_c - 2) % 64] = e3 if g > 0.08 else e2
            px[x, (ry_c - 1) % 64] = e3 if g > -0.05 else e2
            # Compacted shallow rut track (2px tall)
            px[x, ry_c] = e0 if g < 0.14 else e1
            px[x, (ry_c + 1) % 64] = e1 if g < 0.22 else e2
            # Soft lower shoulder
            if g > 0.05:
                px[x, (ry_c + 2) % 64] = e3 if g > 0.28 else e2

    # Layer C: Crisp small country pebbles (2x2 / 3x2 clusters) along shoulders & median
    pebbles = [
        (6, 7), (23, 11), (41, 6), (57, 10),
        (13, 26), (34, 29), (51, 25),
        (8, 34), (27, 36), (46, 32), (60, 35),
        (17, 50), (37, 54), (54, 51), (4, 58), (29, 60),
    ]
    for idx, (px0, py0) in enumerate(pebbles):
        if idx % 3 == 0:
            _stamp_mod64(px, px0, py0, [
                (0, 0, e3), (1, 0, e3), (2, 0, e2),
                (0, 1, e1), (1, 1, e0), (2, 1, e0),
            ])
        else:
            _stamp_mod64(px, px0, py0, [
                (0, 0, e3), (1, 0, e2),
                (0, 1, e0), (1, 1, e0),
            ])

    _despeckle_mod64(im, passes=3)
    return im


# ==============================================================================
# 3. fm-ter-tilled-soil.png
# ==============================================================================

def make_tilled_soil() -> Image.Image:
    """64x64 horizontal 8px-period moist plowed soil ridges (soil/earth steps, dL <= 18, adj <= 2.8)."""
    s_trough = col("soil", 2)   # #604034 (L=40.47) deep moist furrow trough
    s_moist = col("soil", 3)    # #7e5c44 (L=50.41) rich damp plowed slope
    s_crest = col("earth", 2)   # #8d6b4f (L=55.48) moist crumbled ridge crest

    grain = _toroidal_grain(64, 64, seed=303, rx=3, ry=0)
    clod_grain = _toroidal_grain(64, 64, seed=309, rx=2, ry=1)
    im = Image.new("RGBA", (64, 64), s_moist)
    px = im.load()

    # 8 horizontal plowed ridges across 64px (period = 8px, shifted by +3 so troughs sit off y=0/16 seams)
    for y in range(64):
        row_idx = ((y + 3) % 64) // 8
        for x in range(64):
            wob = 1 if math.sin(TAU * (3 * x) / 64.0 + row_idx * 1.7) > 0.58 else 0
            ry = (y + 3 + wob) % 8
            g = 0.65 * grain[y][x] + 0.35 * clod_grain[y][x]

            if ry == 6:
                c_out = s_trough if g < 0.22 else s_moist
            elif ry == 5:
                c_out = s_trough if g < -0.14 else s_moist
            elif ry == 7:
                c_out = s_trough if g < -0.26 else s_moist
            elif ry in (1, 2):
                c_out = s_crest if g > -0.16 else s_moist
            elif ry == 3:
                c_out = s_crest if g > 0.12 else s_moist
            else:
                c_out = s_crest if (ry == 0 and g > 0.26) else s_moist
            px[x, y] = c_out

    _despeckle_mod64(im, passes=2)
    return im


# ==============================================================================
# 4. fm-ter-cobble-yard.png
# ==============================================================================

def make_cobble_yard() -> Image.Image:
    """64x64 Beodeul 8px-course rounded irregular farmyard cobbles using lane[0..5]."""
    l0 = col("lane", 0)  # #6f6a7c (L=53.52) 3-way corner mortar interstice
    l1 = col("lane", 1)  # #7c7786 (L=57.88) 1-step mortar joint
    l2 = col("lane", 2)  # #85808d (L=60.85) shaded cobble body / lower bevel
    l3 = col("lane", 3)  # #8d8894 (L=63.50) mid cobble body
    l4 = col("lane", 4)  # #969199 (L=66.34) warm-light cobble body
    l5 = col("lane", 5)  # #a09ba1 (L=69.56) subtle top-edge highlight

    grain = _toroidal_grain(64, 64, seed=404, rx=2, ry=1)
    im = Image.new("RGBA", (64, 64), l3)
    px = im.load()

    courses: list[tuple[int, list[int]]] = [
        (5,  [13, 11, 15, 12, 13]),
        (12, [12, 14, 11, 15, 12]),
        (3,  [15, 12, 13, 11, 13]),
        (10, [11, 15, 12, 14, 12]),
        (6,  [14, 11, 14, 13, 12]),
        (14, [12, 13, 15, 11, 13]),
        (2,  [13, 15, 11, 13, 12]),
        (9,  [14, 12, 13, 14, 11]),
    ]

    for y in range(64):
        ry_base = (y - 3) % 64
        ci = ry_base // 8
        sy = ry_base % 8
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
            stone_h = h32(ci, si, 419)
            stone_tone = stone_h % 3
            g = grain[y][x]

            is_h_mortar = (sy == 7)
            is_v_mortar = (sx == 0)
            is_top_corner = (sy == 0 and sx in (1, sw - 1))
            is_bot_corner = (sy == 6 and sx in (1, sw - 1))
            is_wide_shoulder = (sw >= 14 and sy == 0 and sx == sw - 2 and (stone_h & 4) != 0)

            if is_h_mortar and is_v_mortar:
                c_out = l0
            elif is_h_mortar:
                if sx in (1, sw - 1):
                    c_out = l0 if ((ci + si) % 2 == 0) else l1
                else:
                    c_out = l1 if ((x + ci * 3) % 7 != 0) else l2
            elif is_v_mortar:
                c_out = l0 if sy in (0, 6) else l1
            elif is_top_corner or is_bot_corner or is_wide_shoulder:
                c_out = l1 if is_bot_corner else l2
            elif sy == 0 and 2 <= sx <= sw - 3:
                if stone_tone == 2 and sx <= sw - 4:
                    c_out = l5
                elif stone_tone == 1 and 3 <= sx <= sw - 4:
                    c_out = l5 if g > -0.15 else l4
                else:
                    c_out = l4
            elif sy == 6:
                c_out = l2 if stone_tone != 2 else (l2 if g < 0.0 else l3)
            else:
                if stone_tone == 0:
                    c_out = l3 if g > 0.08 else l2
                elif stone_tone == 1:
                    c_out = l4 if g > 0.28 else (l2 if g < -0.26 else l3)
                else:
                    c_out = l4 if g > -0.05 else l3

            px[x, y] = c_out

    return im


# ==============================================================================
# 5. fm-ter-stream-water.png
# ==============================================================================

def make_stream_water() -> Image.Image:
    """64x64 calm country creek water: adjacent teal/blue mid-tones, horizontal shimmer, dL <= 17, adj <= 2.2."""
    # Clear blue country creek with gentle horizontal sky-blue shimmer clusters & subtle aqua refraction:
    #   blue[3] #4470b0 (L=54.36) — calm clear country creek blue body (~62%)
    #   blue[4] #6c98cc (L=66.87) — gentle horizontal sky-shimmer clusters & ripple lines (~26%)
    #   teal[3] #3c9888 (L=62.02) — subtle shallow turquoise refraction pockets (~12%)
    # Span dL = 12.51 (<= 17.0).
    w_base = col("blue", 3)   # #4470b0 (L=54.36)
    w_aqua = col("teal", 3)   # #3c9888 (L=62.02)
    w_shim = col("blue", 4)   # #6c98cc (L=66.87)

    im = Image.new("RGBA", (64, 64), w_base)
    px = im.load()

    # Layer A: Gentle horizontal sky-blue shimmer clusters & stepped 2-row creek ripples across 16 rows
    x_shifts = [4, 29, 15, 47, 8, 37, 21, 54, 12, 43, 25, 58, 6, 33, 18, 50]
    for r_idx, x_off in enumerate(x_shifts):
        y0 = (r_idx * 4 + 1) % 64
        for k in range(3):
            hs = h32(r_idx, k, 653)
            cx = (x_off + k * 21 + (hs % 5)) % 64
            cy = (y0 + ((hs >> 3) & 1)) % 64
            ln = 4 + ((hs >> 5) % 5)  # 4..8px horizontal ripple
            kind = (hs >> 8) % 4
            pts: list[tuple[int, int, RGBA]] = []
            if kind in (0, 1):
                # Classic stepped 2-row sky-blue shimmer cluster
                for i in range(ln):
                    pts.append((i, 0, w_shim))
                sub = max(3, ln - 2)
                for i in range(2, 2 + sub):
                    pts.append((i, 1, w_shim))
            elif kind == 2:
                # Shimmer crest with soft 1px-tall shallow aqua refraction line right below
                for i in range(ln):
                    pts.append((i, 0, w_shim))
                aq_ln = max(2, ln - 2)
                for i in range(1, 1 + aq_ln):
                    pts.append((i, 1, w_aqua))
            else:
                # Single gentle horizontal sky-blue ripple line
                r_ln = max(3, ln - 1)
                for i in range(r_ln):
                    pts.append((i, 0, w_shim))
            _stamp_mod64(px, cx, cy, pts)

    _despeckle_mod64(im, passes=3)
    return im


# ==============================================================================
# 6. fm-ter-pine-floor.png
# ==============================================================================

def make_pine_floor() -> Image.Image:
    """64x64 Beodeul 8px-high staggered warm pine planks: cedar/floorwood tones, dL <= 18, adj <= 2.6."""
    p_joint = col("cedar", 4)       # #b88e5c (L=67.53) 1-step plank joint & butt seam
    p_grain = col("floorwood", 4)   # #c48a48 (L=67.79) warm golden heartwood grain streak
    p_body_a = col("cedar", 5)      # #d2ac78 (L=76.65) warm pale pine plank body A
    p_body_b = col("floorwood", 5)  # #dcb070 (L=78.29) warm honey-pine plank body B
    p_hi = col("cedar", 6)          # #e6c898 (L=84.68) subtle sunlit top-edge bevel highlight

    grain = _toroidal_grain(64, 64, seed=606, rx=6, ry=0)
    im = Image.new("RGBA", (64, 64), p_body_a)
    px = im.load()

    row_specs: list[tuple[int, int, int]] = [
        (7, 34, 30),
        (26, 30, 34),
        (13, 34, 30),
        (45, 30, 34),
        (21, 34, 30),
        (3, 30, 34),
        (37, 34, 30),
        (55, 30, 34),
    ]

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
            b_hash = h32(row, bi, 613)
            honey = (b_hash % 2 == 0)
            g = grain[y][x]

            # Continuous natural sunlit bevel window on upper plank edge (~50% of plank length)
            hi_start = 3 + (b_hash % 5)
            hi_end = hi_start + 12 + ((b_hash >> 3) % 6)

            if sy == 7:
                c_out = p_joint if ((x + row * 5) % 7 != 0) else p_grain
            elif bx == 0:
                c_out = p_joint if sy in (0, 6) else p_grain
            elif sy == 0 and 2 <= bx <= blen - 3:
                if hi_start <= bx <= min(blen - 3, hi_end):
                    c_out = p_hi
                else:
                    c_out = p_body_b if honey else p_body_a
            else:
                if sy in (3, 4) and g < -0.32 and 4 <= bx <= blen - 5:
                    c_out = p_grain
                elif g > 0.18:
                    c_out = p_body_b
                elif g < -0.14:
                    c_out = p_body_a
                else:
                    c_out = p_body_b if honey else p_body_a

            px[x, y] = c_out

    return im


def main() -> int:
    import tempfile
    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
    from objectgen_v2.palette import load_palette, verify_sprite

    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    builders = [
        ("fm-ter-meadow-grass.png", make_meadow_grass, 18.0, 2.0),
        ("fm-ter-dirt-lane.png", make_dirt_lane, 18.0, 2.6),
        ("fm-ter-tilled-soil.png", make_tilled_soil, 18.0, 2.8),
        ("fm-ter-cobble-yard.png", make_cobble_yard, 20.0, 3.2),
        ("fm-ter-stream-water.png", make_stream_water, 17.0, 2.2),
        ("fm-ter-pine-floor.png", make_pine_floor, 18.0, 2.6),
    ]

    allowed = load_palette(PALETTE_PATH)
    with tempfile.TemporaryDirectory(prefix="stage_g01_") as tmp_s:
        stage_dir = Path(tmp_s)
        staged_paths: list[Path] = []
        for fname, fn, cap_dl, cap_adj in builders:
            im = fn()
            assert im.size == (64, 64), f"{fname}: expected 64x64, got {im.size}"
            out_p = stage_dir / fname
            im.save(out_p, format="PNG")
            rep = verify_sprite(
                out_p,
                allowed,
                forbid_pure_black=True,
                max_oklab_dl=cap_dl,
                max_adj_dl=cap_adj,
            )
            assert rep.opaque_pixels == 4096, f"{fname}: expected 4096 opaque px, got {rep.opaque_pixels}"
            if not rep.ok:
                raise RuntimeError(f"{fname} failed per-sprite cap: {rep.errors}")
            staged_paths.append(out_p)

        env = dict(os.environ)
        env["PYTHONPATH"] = str(ROOT / "harness" / "object-gen-v2")
        cmd = [
            sys.executable,
            "-m",
            "objectgen_v2.cli",
            "verify",
            "--palette",
            str(PALETTE_PATH),
            "--no-pure-black",
            "--max-oklab-dl",
            "20.0",
            "--max-adj-dl",
            "3.2",
            str(stage_dir),
        ]
        res = subprocess.run(cmd, cwd=str(ROOT), env=env, text=True, capture_output=True)
        sys.stdout.write(res.stdout)
        if res.stderr:
            sys.stderr.write(res.stderr)
        if res.returncode != 0 or "Summary: 6/6 PASS" not in res.stdout:
            raise RuntimeError(f"CLI verify did not pass 6/6 (rc={res.returncode})")

        for src in staged_paths:
            shutil.copy2(src, PIECES_DIR / src.name)
    print(f"Published 6/6 verified terrains -> {PIECES_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
