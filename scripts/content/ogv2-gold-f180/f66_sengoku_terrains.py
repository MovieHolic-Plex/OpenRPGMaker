#!/usr/bin/env python3
"""OGv2 Gold Standard F180 — Worker F66: Sengoku-Edo Beodeul Ground Terrains (4 sprites).

Authors 4 full-bleed 64x64 (`4x4` tiles, 4096/4096 opaque, 100% toroidal-seamless mod 64)
Beodeul-calm ground terrains locked 100% to `harness/object-gen-v2/palettes/sengoku-edo.json`
(`pv=0`, `av=0`, `#000000=0`, `max_oklab_dl <= 18.0`, `max_adj_dl <= 2.8`, zero 16px grid lines,
crisp cool Mikage-ishi granite, cool grey-taupe kaido gravel, pale-green igusa tatami, and deep
indigo-emerald castle moat water — ZERO yellow cast):

  1. se-f18-ter-ishigaki-courtyard-pave.png (passable) — Castle courtyard polygonal dressed granite flagstones (flagstone/stone)
  2. se-f18-ter-kaido-packed-gravel.png     (passable) — Edo highway compacted cool grey-taupe gravel and earth road (lane/pavement)
  3. se-f18-ter-igusa-tatami-mat.png        (passable) — Traditional woven pale-green igusa rush zashiki floor pattern (straw/moss)
  4. se-f18-ter-castle-moat-water.png       (blocked)  — Deep serene indigo-emerald castle moat water (water/teal)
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
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "sengoku-edo.json"
OUT_ROOT = ROOT / "tiledata" / "sengoku-edo" / "ogv2-f180"
PIECES_DIR = OUT_ROOT / "pieces"
META_PATH = OUT_ROOT / "meta_f66.json"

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


def _cushion_ordered_mod64(im: Image.Image, ordered: list[RGBA], max_step: int = 3) -> None:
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


def _torus_delta(a: float, b: float, period: float = 64.0) -> float:
    d = (a - b) % period
    return d - period if d >= 0.5 * period else d


# ==============================================================================
# 1. se-f18-ter-ishigaki-courtyard-pave.png (passable)
# ==============================================================================

def make_ishigaki_courtyard_pave() -> Image.Image:
    """64x64 castle courtyard polygonal dressed granite flagstones (kirikomi-hagi Mikage-ishi).

    Uses a toroidal Laguerre/Power Diagram (`dx^2 + dy^2 - w_i`) over 25 jittered centroids so
    every stone boundary is a mathematically straight chiseled polygon edge (5- and 6-sided
    dressed flagstones, zero curved blobs, zero 16px grid lines).
    Palette span: concrete[2] #666f7b (L=53.83) .. stone[4] #969fa9 (L=69.85) => dL = 16.02 <= 18.0.
    Every color is crisp cool blue-silver granite (B > G > R, zero yellow cast).
    """
    g_jnt0 = col("concrete", 2)   # #666f7b (L=53.83) 3-way polygonal vertex mortar pocket
    g_jnt1 = col("pavement", 3)   # #6c7580 (L=55.86) crisp 1px chiseled polygon seam
    g_jnt2 = col("kawara", 4)     # #6b7786 (L=56.46) cool blue-slate mortar joint
    g_bev0 = col("flagstone", 3)  # #747c84 (L=58.23) shaded south/east dressed stone bevel
    g_shd  = col("ibushi", 4)     # #757f8c (L=59.26) cool granite shadow & chisel furrow
    g_mid0 = col("stone", 3)      # #808994 (L=62.63) primary Mikage-ishi granite body A
    g_blue = col("coolwhite", 1)  # #7d8a99 (L=62.80) cool blue-silver biotite granite body
    g_mid1 = col("rooftile", 4)   # #848f9c (L=64.54) dressed silver-grey granite body B
    g_lite = col("pavement", 4)   # #89929d (L=65.62) sunlit granite slab face C
    g_cush = col("kawara", 5)     # #8a95a3 (L=66.56) upper-left bevel shoulder
    g_hi0  = col("flagstone", 4)  # #9299a1 (L=67.98) crisp chiseled north-west bevel
    g_hi1  = col("stone", 4)      # #969fa9 (L=69.85) sunlit quartz-feldspar crest highlight

    # 30 well-spaced polygonal flagstone sites on a 6-row x 5-col staggered torus
    # (6 is even so (gy % 2) alternates cleanly across gy=5 -> gy=0; midpoints avoid {15,31,47,63}!)
    sites: list[tuple[float, float, float, int]] = []
    for gy in range(6):
        for gx in range(5):
            hs = h32(gx, gy, 6601)
            jx = (((hs & 0xFF) / 255.0) - 0.5) * 4.4
            jy = ((((hs >> 8) & 0xFF) / 255.0) - 0.5) * 3.2
            cx = (4.2 + gx * 12.8 + (gy % 2) * 6.4 + jx) % 64.0
            cy = (2.4 + gy * (64.0 / 6.0) + jy) % 64.0
            wt = (((hs >> 16) & 0xFF) / 255.0 - 0.5) * 11.0
            tone = (gx * 2 + gy + ((hs >> 24) & 1)) % 3
            sites.append((cx, cy, wt, tone))

    cell_id = [[0] * 64 for _ in range(64)]
    cell_tone = [[0] * 64 for _ in range(64)]
    for y in range(64):
        fy = y + 0.5
        for x in range(64):
            fx = x + 0.5
            best_d = 1e9
            best_i = 0
            best_t = 0
            for i, (sx, sy, wt, tone) in enumerate(sites):
                dx = _torus_delta(fx, sx, 64.0)
                # Slight 3/4 foreshortening via isotropic power diagram on y-scaled coordinates
                # keeps every polygon edge 100% straight!
                dy = _torus_delta(fy, sy, 64.0) * 1.14
                pwr = dx * dx + dy * dy - wt
                if pwr < best_d:
                    best_d = pwr
                    best_i = i
                    best_t = tone
            cell_id[y][x] = best_i
            cell_tone[y][x] = best_t

    # Discrete 1px chiseled polygon joint mask + 3-way vertex detection (mod 64)
    is_joint = [[False] * 64 for _ in range(64)]
    is_vertex = [[False] * 64 for _ in range(64)]
    for y in range(64):
        yn = (y + 1) % 64
        for x in range(64):
            xn = (x + 1) % 64
            c00 = cell_id[y][x]
            c10 = cell_id[y][xn]
            c01 = cell_id[yn][x]
            c11 = cell_id[yn][xn]
            if c00 != c10 or c00 != c01:
                is_joint[y][x] = True
            distinct = len({c00, c10, c01, c11})
            if distinct >= 3:
                is_vertex[y][x] = True

    grain = _toroidal_grain(64, 64, seed=6607, rx=2, ry=1)
    speck = _toroidal_grain(64, 64, seed=6613, rx=1, ry=0)
    im = Image.new("RGBA", (64, 64), g_mid0)
    px = im.load()

    for y in range(64):
        ym = (y - 1) % 64
        yp = (y + 1) % 64
        for x in range(64):
            xm = (x - 1) % 64
            xp = (x + 1) % 64
            cid = cell_id[y][x]
            tone = cell_tone[y][x]
            g = grain[y][x]
            sp = speck[y][x]

            if is_vertex[y][x]:
                c_out = g_jnt0
            elif is_joint[y][x]:
                c_out = g_jnt2 if ((x + y + cid) % 3 == 0) else g_jnt1
            else:
                n_top = is_joint[ym][x]
                n_left = is_joint[y][xm]
                n_bot = is_joint[yp][x]
                n_right = is_joint[y][xp]

                if n_top and n_left:
                    c_out = g_hi1 if tone == 2 else g_hi0
                elif n_top:
                    if tone == 2 and g > -0.10:
                        c_out = g_hi1
                    elif tone == 1 or g > 0.05:
                        c_out = g_hi0
                    else:
                        c_out = g_cush
                elif n_left:
                    c_out = g_hi0 if (tone >= 1 and g > 0.0) else g_cush
                elif n_bot or n_right:
                    c_out = g_bev0 if (n_bot and (n_right or g < 0.08)) else g_shd
                else:
                    # Dressed Mikage-ishi interior: subtle horizontal nomi-kiri chisel dress + biotite fleck
                    chisel_row = ((y + cid * 3) % 4 == 0) and (-0.28 < sp < -0.08)
                    if chisel_row:
                        c_out = g_shd if tone == 0 else g_blue
                    elif tone == 0:
                        if g > 0.22:
                            c_out = g_mid1
                        elif g < -0.20:
                            c_out = g_shd
                        else:
                            c_out = g_blue if sp < -0.12 else g_mid0
                    elif tone == 1:
                        if g > 0.20:
                            c_out = g_lite
                        elif g < -0.22:
                            c_out = g_mid0
                        else:
                            c_out = g_mid1
                    else:
                        if g > 0.24:
                            c_out = g_cush
                        elif g > -0.06:
                            c_out = g_lite
                        else:
                            c_out = g_mid1

            px[x, y] = c_out

    ordered = [
        g_jnt0, g_jnt1, g_jnt2, g_bev0, g_shd,
        g_mid0, g_blue, g_mid1, g_lite, g_cush, g_hi0, g_hi1,
    ]
    _cushion_ordered_mod64(im, ordered, max_step=4)
    return im


# ==============================================================================
# 2. se-f18-ter-kaido-packed-gravel.png (passable)
# ==============================================================================

def make_kaido_packed_gravel() -> Image.Image:
    """64x64 Edo highway (Kaido) compacted cool grey-taupe gravel & tamped earth road.

    Palette span: lane[0] #6f6a7c (L=53.52) .. lane[5] #a09ba1 (L=69.56) => dL = 16.04 <= 18.0.
    Blends cool crushed river-slate gravel (`lane`/`pavement`/`stone`/`cream`) with dry tamped
    cool-taupe clay binder (`cedar[3..4]`), subtle Tokaido cart tracks off 16px seams, and crisp
    2-3px river-pebble clusters — zero yellow cast, zero amoeba splotches.
    """
    k_shd0 = col("lane", 0)      # #6f6a7c (L=53.52) deep pebble/rut shadow
    k_slat = col("pavement", 3)  # #6c7580 (L=55.86) cool slate-gravel pocket
    k_gry0 = col("cream", 1)     # #717880 (L=56.95) damp crushed grey stone
    k_taup = col("cedar", 3)     # #89746f (L=57.72) compacted cool-taupe clay earth
    k_shd1 = col("lane", 1)      # #7c7786 (L=57.88) compacted wheel-track gravel shade
    k_mid0 = col("lane", 2)      # #85808d (L=60.85) cool grey-taupe gravel lower mid
    k_kin  = col("kinari", 1)    # #82878d (L=62.12) neutral river-gravel mid
    k_stn  = col("stone", 3)     # #808994 (L=62.63) cool blue-grey crushed river stone
    k_base = col("lane", 3)      # #8d8894 (L=63.50) primary compacted kaido gravel-taupe body
    k_pav  = col("pavement", 4)  # #89929d (L=65.62) sunlit cool river gravel
    k_lite = col("lane", 4)      # #969199 (L=66.34) sunlit tamped grey-taupe road crown
    k_tp_l = col("cedar", 4)     # #a6928a (L=67.54) sunlit dry taupe tamped earth shoulder
    k_peb  = col("cream", 2)     # #969da4 (L=69.25) crisp pale grey river pebble top
    k_hi   = col("lane", 5)      # #a09ba1 (L=69.56) pale crushed quartz-gravel glint

    road_grain = _toroidal_grain(64, 64, seed=6623, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), k_base)
    px = im.load()

    # Layer A: Calm compacted roadbed base drift (cool grey-taupe + river-stone weave)
    for y in range(64):
        for x in range(64):
            g = road_grain[y][x]
            if g < -0.24:
                px[x, y] = k_mid0
            elif g < -0.08:
                px[x, y] = k_kin
            elif g > 0.24:
                px[x, y] = k_lite
            elif g > 0.10:
                px[x, y] = k_pav
            else:
                px[x, y] = k_base

    # Layer B: Crisp 2-4px horizontal tamped gravel & cool-taupe earth clusters on jittered lattice
    for gy in range(32):
        for gx in range(16):
            hs = h32(gx, gy, 6629)
            cx = (gx * 4 + (gy % 2) * 2 + (hs & 1)) % 64
            cy = (gy * 2 + ((hs >> 2) & 1)) % 64
            ln = 2 + ((hs >> 4) % 3)  # 2..4px horizontal cluster
            sel = (hs >> 7) % 12
            if sel in (0, 1):
                _stamp_mod64(px, cx, cy, [(i, 0, k_taup if i == 0 else k_mid0) for i in range(ln)])
            elif sel in (2, 3):
                _stamp_mod64(px, cx, cy, [(i, 0, k_stn) for i in range(ln)] + [(1, 1, k_kin)])
            elif sel == 4:
                _stamp_mod64(px, cx, cy, [(i, 0, k_tp_l if i < ln - 1 else k_lite) for i in range(ln)])
            elif sel == 5:
                _stamp_mod64(px, cx, cy, [(0, 0, k_shd1), (1, 0, k_shd1), (2, 0, k_mid0)])
            elif sel == 6:
                _stamp_mod64(px, cx, cy, [(0, 0, k_peb), (1, 0, k_lite), (1, 1, k_kin)])

    # Layer C: Two subtle horizontal Kaido dray-cart / traveler tracks at y~19 and y~44 (off 16px seams)
    rut_grain = _toroidal_grain(64, 64, seed=6637, rx=2, ry=0)
    for x in range(64):
        wob_a = round(0.85 * math.sin(TAU * x / 64.0 + 0.7))
        wob_b = round(0.85 * math.sin(TAU * x / 64.0 + 1.2))
        for ry_c in ((19 + wob_a) % 64, (44 + wob_b) % 64):
            g = rut_grain[ry_c][x]
            # Upper pushed gravel lip catching top-left sun
            if g > -0.15:
                px[x, (ry_c - 2) % 64] = k_tp_l if g > 0.16 else k_lite
            px[x, (ry_c - 1) % 64] = k_hi if g > 0.26 else (k_lite if g > -0.08 else k_base)
            # Compacted shallow track bed (2px tall)
            px[x, ry_c] = k_slat if g < -0.16 else (k_shd1 if g < 0.18 else k_taup)
            px[x, (ry_c + 1) % 64] = k_shd1 if g < -0.05 else (k_mid0 if g < 0.22 else k_kin)
            # Lower shoulder
            if g > 0.06:
                px[x, (ry_c + 2) % 64] = k_pav if g > 0.24 else k_base

    # Layer D: Crisp 2x2 / 3x2 crushed river-stone pebbles along road shoulders & center crown
    pebbles = [
        (5, 6), (18, 8), (35, 5), (51, 9),
        (10, 13), (28, 12), (45, 11), (60, 13),
        (7, 27), (23, 30), (39, 26), (56, 29),
        (13, 35), (30, 37), (49, 34), (62, 36),
        (6, 52), (21, 55), (38, 51), (54, 54),
        (14, 60), (33, 59), (46, 61),
    ]
    for idx, (px0, py0) in enumerate(pebbles):
        if idx % 3 == 0:
            _stamp_mod64(px, px0, py0, [
                (0, 0, k_hi), (1, 0, k_peb), (2, 0, k_pav),
                (0, 1, k_kin), (1, 1, k_shd0), (2, 1, k_slat),
            ])
        elif idx % 3 == 1:
            _stamp_mod64(px, px0, py0, [
                (0, 0, k_peb), (1, 0, k_stn),
                (0, 1, k_gry0), (1, 1, k_shd1),
            ])
        else:
            _stamp_mod64(px, px0, py0, [
                (0, 0, k_tp_l), (1, 0, k_lite),
                (0, 1, k_taup), (1, 1, k_shd1),
            ])

    _despeckle_mod64(im, passes=2)
    ordered = [
        k_shd0, k_slat, k_gry0, k_taup, k_shd1, k_mid0, k_kin,
        k_stn, k_base, k_pav, k_lite, k_tp_l, k_peb, k_hi,
    ]
    _cushion_ordered_mod64(im, ordered, max_step=4)
    return im


# ==============================================================================
# 3. se-f18-ter-igusa-tatami-mat.png (passable)
# ==============================================================================

def make_igusa_tatami_mat() -> Image.Image:
    """64x64 traditional woven pale-green igusa rush zashiki tatami floor (Shugi-jiki 8-mat spiral).

    Tiles the 64x64 torus with an authentic 8-mat auspicious samurai zashiki pinwheel (4 horizontal
    32x16 mats + 4 vertical 16x32 mats, 100% T-junctions, ZERO 4-corner '+' junctions), shifted by
    (x_off=6, y_off=5) so NO mat edge or beri border touches any 16px tile boundary.
    Woven brocade tatami-beri borders appear ONLY on the two LONG edges of each 2:1 mat, while short
    ends meet in a crisp 1px rush butt-seam and perpendicular mats display orthogonal igusa weave!

    Palette span: teal[3] #3c9888 (L=62.02) .. straw[4] #b8beb9 (L=79.53) => dL = 17.51 <= 18.0.
    Crisp pale-green ao-tatami igusa + cool silver-sage straw + celadon brocade beri (zero yellow cast).
    """
    t_beri0 = col("teal", 3)     # #3c9888 (L=62.02) deep jade-celadon tatami-beri cloth border
    t_beri1 = col("glass", 4)    # #5490a8 (L=62.19) indigo-celadon samurai kourai-beri weave
    t_igu0  = col("midori", 5)   # #7ea67e (L=68.48) shaded woven igusa rush & butt-seam
    t_str0  = col("straw", 3)    # #979d99 (L=68.99) cool silver-sage rush weft fiber
    t_igu1  = col("moss", 4)     # #85a990 (L=70.09) calm pale-jade igusa rush mid-tone
    t_beri2 = col("teal", 4)     # #6cbca0 (L=73.58) luminous celadon hishi brocade stitch
    t_igu2  = col("midori", 6)   # #a8c49a (L=78.82) fresh pale-green sunlit ao-tatami rush
    t_str1  = col("straw", 4)    # #b8beb9 (L=79.53) sunlit silver-green rush highlight

    # Exact 8-domino Shugi-jiki pinwheel over 4x4 blocks (bx, by in 0..3):
    #   H0: (0,0)-(1,0),  V1: (2,0)-(2,1),  H2: (3,1)-(0,1),  V3: (1,1)-(1,2)
    #   H4: (2,2)-(3,2),  V5: (0,2)-(0,3),  H6: (1,3)-(2,3),  V7: (3,3)-(3,0)
    # Maps (bx, by) -> (mat_id, is_horiz, u_along_32, v_across_16)
    domino_lookup: dict[tuple[int, int], tuple[int, bool, int]] = {
        (0, 0): (0, True,  0), (1, 0): (0, True,  1),
        (2, 0): (1, False, 0), (2, 1): (1, False, 1),
        (3, 1): (2, True,  0), (0, 1): (2, True,  1),
        (1, 1): (3, False, 0), (1, 2): (3, False, 1),
        (2, 2): (4, True,  0), (3, 2): (4, True,  1),
        (0, 2): (5, False, 0), (0, 3): (5, False, 1),
        (1, 3): (6, True,  0), (2, 3): (6, True,  1),
        (3, 3): (7, False, 0), (3, 0): (7, False, 1),
    }

    grain_h = _toroidal_grain(64, 64, seed=6641, rx=4, ry=0)
    grain_v = _toroidal_grain(64, 64, seed=6643, rx=0, ry=4)
    im = Image.new("RGBA", (64, 64), t_igu1)
    px = im.load()

    x_off = 6
    y_off = 5

    for y in range(64):
        ry = (y - y_off) % 64
        by, sy = divmod(ry, 16)
        for x in range(64):
            rx = (x - x_off) % 64
            bx, sx = divmod(rx, 16)
            mat_id, is_horiz, half_idx = domino_lookup[(bx, by)]

            if is_horiz:
                # 32px wide (u in 0..31) x 16px tall (v in 0..15).
                # Long edges are top (v in {0,1}) & bottom (v in {14,15}) -> woven tatami-beri!
                # Short ends are u == 0 (sunlit butt edge) & u == 31 (1px rush butt-seam).
                u = half_idx * 16 + sx
                v = sy
                g = grain_h[y][x]

                if v in (0, 15):
                    # Outer edge of long-side tatami-beri border
                    c_out = t_beri0 if ((u + mat_id) % 2 == 0) else t_beri1
                elif v in (1, 14):
                    # Inner brocade row of tatami-beri with subtle hishi diamond stitch
                    c_out = t_beri2 if ((u + (0 if v == 1 else 2)) % 4 == 0) else t_beri0
                elif u == 31:
                    # Crisp 1px short-end rush butt-seam
                    c_out = t_igu0 if (v % 2 == 0) else t_str0
                elif u == 0:
                    # Sunlit left butt-shoulder of horizontal mat (clean rush butt, no beri on short end!)
                    c_out = t_str1 if (2 <= v <= 13 and v % 2 == 0 and g > -0.10) else t_igu2
                elif v in (2, 13):
                    # Crisp transition directly from 2px long-side beri into pale-green igusa rush
                    c_out = t_igu1 if (u % 3 == 0) else t_igu2
                else:
                    # Sunlit horizontal mat body: calm pale-green ao-tatami igusa with staggered
                    # horizontal rush weave runs (zero 1px scanline moire!)
                    rib_run = ((v % 2 == 0) and ((u + v * 3 + mat_id) % 5 == 0))
                    if rib_run:
                        c_out = t_igu1 if g < -0.05 else t_beri2
                    elif g > 0.14 or ((u + v) % 4 == 0 and g > -0.10):
                        c_out = t_str1
                    elif g < -0.28:
                        c_out = t_igu1
                    else:
                        c_out = t_igu2
            else:
                # 16px wide (v in 0..15) x 32px tall (u in 0..31).
                # Long edges are left (v in {0,1}) & right (v in {14,15}) -> woven tatami-beri!
                # Short ends are u == 0 (sunlit top butt edge) & u == 31 (1px rush butt-seam).
                u = half_idx * 16 + sy
                v = sx
                g = grain_v[y][x]

                if v in (0, 15):
                    c_out = t_beri1 if ((u + mat_id) % 2 == 0) else t_beri0
                elif v in (1, 14):
                    c_out = t_beri2 if ((u + (1 if v == 1 else 3)) % 4 == 0) else t_beri0
                elif u == 31:
                    c_out = t_igu0 if (v % 2 == 0) else t_str0
                elif u == 0:
                    c_out = t_beri2 if (3 <= v <= 12 and g > -0.15) else t_igu1
                elif v in (2, 13):
                    c_out = t_igu0 if (u % 3 == 0) else t_igu1
                else:
                    # Perpendicular vertical mat body: calm sage-igusa rush weave (orthogonal light
                    # orientation creates authentic zashiki checkerboard sheen without harsh contrast)
                    rib_run = ((v % 2 == 0) and ((u + v * 2 + mat_id) % 4 in (0, 1)))
                    if rib_run:
                        c_out = t_beri2 if g > 0.08 else t_igu1
                    elif g > 0.24:
                        c_out = t_beri2
                    elif g < -0.18:
                        c_out = t_igu0
                    else:
                        c_out = t_str0 if ((u + v * 3) % 5 == 0) else t_igu1

            px[x, y] = c_out

    ordered = [
        t_beri0, t_beri1, t_igu0, t_str0, t_igu1, t_beri2, t_igu2, t_str1,
    ]
    _cushion_ordered_mod64(im, ordered, max_step=3)
    return im


# ==============================================================================
# 4. se-f18-ter-castle-moat-water.png (blocked)
# ==============================================================================

def make_castle_moat_water() -> Image.Image:
    """64x64 deep serene indigo-emerald castle moat water (uchibori/sotobori, passage=blocked).

    Palette span: teal[1] #144a50 (L=37.74) .. blue[3] #4470b0 (L=54.36) => dL = 16.62 <= 18.0.
    Evenly distributed deep Prussian-indigo & peacock-emerald moat currents (`teal[1..2]`,
    `glass[2..3]`, `tile[2..3]`, `midori[2..3]`) with crisp staggered 1-2px horizontal Beodeul
    water glints (`glass[3]`, `tile[3]`, `blue[3]`) — zero macro stripes, zero oval halo blobs.
    """
    w_deep0 = col("teal", 1)     # #144a50 (L=37.74) deep castle-moat peacock-teal depth
    w_deep1 = col("glass", 2)    # #224868 (L=38.95) deep Prussian-indigo moat water body
    w_pine0 = col("midori", 2)   # #2a4e48 (L=39.48) shaded pine-bough emerald reflection
    w_slat  = col("tile", 2)     # #3e5070 (L=43.03) serene slate-indigo moat mid-tone
    w_jade  = col("midori", 3)   # #3d6a5a (L=48.67) calm jade-emerald moat reflection
    w_teal  = col("teal", 2)     # #20706c (L=49.72) rich castle-moat emerald-teal current
    w_ceru  = col("glass", 3)    # #346a86 (L=49.96) cool cerulean-indigo ripple shoulder
    w_shim0 = col("tile", 3)     # #546a88 (L=51.86) soft sky-indigo water glint
    w_shim1 = col("blue", 3)     # #4470b0 (L=54.36) crisp specular sky-indigo glint

    drift = _toroidal_grain(64, 64, seed=6653, rx=8, ry=1)
    fine = _toroidal_grain(64, 64, seed=6659, rx=4, ry=1)
    im = Image.new("RGBA", (64, 64), w_deep1)
    px = im.load()

    # Layer A: Evenly balanced indigo <-> emerald moat currents across all 64 rows
    # (uses harmonics 4 & 8 so gcd(4,8)=4 -> zero 64px beat stripe on 2x2 tiling, while non-periodic
    # toroidal drift keeps every 16x16 quadrant organically distinct!)
    for y in range(64):
        wave = (
            0.30 * math.sin(TAU * (3 * y) / 64.0 + 1.55)
            + 0.20 * math.sin(TAU * (5 * y) / 64.0 + 1.10)
        )
        for x in range(64):
            sway = 0.16 * math.sin(TAU * (2 * x) / 64.0 + TAU * (3 * y) / 64.0 + 0.8)
            v = wave + 0.62 * drift[y][x] + 0.24 * fine[y][x] + sway
            if v < -0.26:
                c_out = w_deep0 if fine[y][x] < 0.0 else w_pine0
            elif v < -0.05:
                c_out = w_deep1
            elif v < 0.12:
                c_out = w_slat
            elif v < 0.27:
                c_out = w_jade if drift[y][x] < 0.08 else w_teal
            else:
                c_out = w_teal if fine[y][x] < 0.10 else w_ceru
            px[x, y] = c_out

    # Layer B: Sleek 1px horizontal tapered Beodeul water-glint ripples (off 16px seams, zero boxy pads)
    ripples: list[tuple[int, int, int, int]] = [
        (4,  3,  8, 1), (26, 4,  9, 0), (48, 5,  7, 1),
        (13, 10, 7, 0), (35, 11, 8, 1), (55, 12, 7, 0),
        (3,  19, 9, 1), (24, 18, 7, 0), (46, 20, 8, 1),
        (11, 26, 8, 0), (33, 27, 9, 1), (53, 28, 7, 0),
        (5,  35, 8, 1), (27, 36, 8, 0), (49, 34, 7, 1),
        (13, 43, 9, 0), (36, 44, 7, 1), (55, 42, 8, 0),
        (3,  51, 8, 1), (24, 52, 8, 0), (44, 53, 7, 1),
        (14, 59, 8, 0), (37, 60, 9, 1),
    ]
    for rx0, ry0, rlen, rkind in ripples:
        pts: list[tuple[int, int, RGBA]] = [(-1, 0, w_slat), (rlen, 0, w_slat)]
        for i in range(rlen):
            if i in (0, rlen - 1):
                pts.append((i, 0, w_teal if rkind == 0 else w_ceru))
            elif i in (1, rlen - 2):
                pts.append((i, 0, w_ceru if rkind == 0 else w_shim0))
            elif rkind == 1 and i in (rlen // 2, rlen // 2 - 1):
                pts.append((i, 0, w_shim1))
            else:
                pts.append((i, 0, w_shim0 if rkind == 1 else w_ceru))
        if rkind == 0 and rlen >= 8:
            # Stepped offset 2nd-row emerald-cerulean shimmer line
            for i in range(3, rlen - 1):
                pts.append((i, 1, w_teal if i in (3, rlen - 2) else w_ceru))
        _stamp_mod64(px, rx0, ry0, pts)

    _despeckle_mod64(im, passes=2)
    ordered = [
        w_deep0, w_deep1, w_pine0, w_slat,
        w_jade, w_teal, w_ceru, w_shim0, w_shim1,
    ]
    _cushion_ordered_mod64(im, ordered, max_step=5)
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


META_F66: list[dict[str, object]] = [
    {
        "id": "se-f18-ter-ishigaki-courtyard-pave",
        "name": "성곽 혼마루 어영석 다각 판석 마당",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["sengoku-edo", "terrain", "ishigaki", "granite", "flagstone", "courtyard", "castle"],
        "description": "차가운 청은빛 어영석(御影石)을 오각·육각 다각형으로 정교하게 맞물려 깎아 깔고 정 끌자국을 살린 성곽 안마당 포석 지형 (64x64 심리스)",
    },
    {
        "id": "se-f18-ter-kaido-packed-gravel",
        "name": "에도 가도 다진 회갈색 자갈·마사토 길",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["sengoku-edo", "terrain", "kaido", "gravel", "road", "highway", "lane"],
        "description": "차분한 회갈색 다짐흙과 부순 강자갈을 단단히 다지고 은은한 수레바퀴 자국을 낸 에도 가도(街道) 행길 바닥 (64x64 심리스)",
    },
    {
        "id": "se-f18-ter-igusa-tatami-mat",
        "name": "서원조 좌식 푸른 골풀 청다다미 바닥",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["sengoku-edo", "terrain", "indoor", "tatami", "igusa", "zashiki", "shoin"],
        "description": "상서로운 축의식(祝儀敷き) 8첩 정자 배치로 엇갈려 깔고 긴 변에만 청비취 비단 다다미베리(畳縁)를 두른 서원조 청다다미 실내 바닥 (64x64 심리스)",
    },
    {
        "id": "se-f18-ter-castle-moat-water",
        "name": "성곽 해자 남록빛 깊은 수면",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "passage": "blocked",
        "tags": ["sengoku-edo", "terrain", "water", "moat", "castle", "indigo", "teal", "blocked"],
        "description": "석축과 노송 그림자가 깊이 어른거리는 고요한 쪽빛·비취록 성곽 해자(内堀) 물결의 통행 불가 수면 지형 (64x64 심리스)",
    },
]


def main() -> int:
    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
    from objectgen_v2.palette import _rgb_to_oklab_l100, load_palette, verify_sprite

    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    builders: list[tuple[str, Callable[[], Image.Image]]] = [
        ("se-f18-ter-ishigaki-courtyard-pave.png", make_ishigaki_courtyard_pave),
        ("se-f18-ter-kaido-packed-gravel.png", make_kaido_packed_gravel),
        ("se-f18-ter-igusa-tatami-mat.png", make_igusa_tatami_mat),
        ("se-f18-ter-castle-moat-water.png", make_castle_moat_water),
    ]

    allowed = load_palette(PALETTE_PATH)
    with tempfile.TemporaryDirectory(prefix="stage_f66_sengoku_ter_") as tmp_s:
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
                f"  [STAGE OK] {fname:40s} colors={rep.unique_colors:2d} "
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
            if res.returncode != 0 or "Summary: 4/4 PASS" not in res.stdout:
                raise RuntimeError(f"CLI verify did not pass 4/4 (rc={res.returncode}): {res.stdout}")

        for src in staged_paths:
            shutil.copy2(src, PIECES_DIR / src.name)

    META_PATH.write_text(json.dumps(META_F66, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Published 4/4 verified sengoku-edo terrains -> {PIECES_DIR}")
    print(f"Wrote metadata -> {META_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
