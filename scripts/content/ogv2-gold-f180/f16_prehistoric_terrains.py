#!/usr/bin/env python3
"""OGv2 Gold Standard F180 — Worker F16: Prehistoric Beodeul Ground Terrains (6 sprites).

Authors 6 full-bleed 64x64 (`4x4` tiles, 4096/4096 opaque, 100% toroidal-seamless mod 64)
Beodeul-calm ground terrains locked to `harness/object-gen-v2/palettes/prehistoric.json`
(`pv=0`, `av=0`, `#000000=0`, `max_oklab_dl <= 18.5`, `max_adj_dl <= 2.9`, zero 16px grid lines):

  1. pr-f18-ter-fern-jungle-turf.png    (passable) — Lush primeval emerald fern-and-moss jungle floor (foliage/lawn)
  2. pr-f18-ter-volcanic-basalt-path.png(passable) — Dark hexagonal/worn volcanic basalt trail (asphalt/stone)
  3. pr-f18-ter-red-canyon-ochre.png    (passable) — Packed sun-baked red-ochre canyon earth with pebble flecks (earth/soil)
  4. pr-f18-ter-mammoth-hide-mat.png    (passable) — Indoor chieftain lodge stitched cured-pelt & woven reed floor (wood/straw)
  5. pr-f18-ter-boiling-tar-pit.png     (blocked)  — Dark bubbling asphalt-slate primeval tar pit ooze (kuro/asphalt)
  6. pr-f18-ter-geothermal-spring.png   (blocked)  — Steaming turquoise mineral hot-spring pool (teal/water)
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
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
OUT_ROOT = ROOT / "tiledata" / "prehistoric" / "ogv2-f180"
PIECES_DIR = OUT_ROOT / "pieces"
META_PATH = OUT_ROOT / "meta_f16.json"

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
    """Ensure adjacent toroidal neighbors do not jump across too many luminance steps."""
    idx_map = {c_val: i for i, c_val in enumerate(ordered)}
    px = im.load()
    for _ in range(3):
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
# 1. pr-f18-ter-fern-jungle-turf.png (passable)
# ==============================================================================

def make_fern_jungle_turf() -> Image.Image:
    """64x64 lush primeval emerald fern-and-moss jungle floor (foliage/lawn/moss).

    Palette span: foliage[3] #006b58 (L=47.11) .. lawn[4] #1da07a (L=62.97) => dL = 15.86 <= 18.5.
    Features Beodeul 2-4px moss/turf blade clusters + crisp primeval feathery fern rosettes & fiddleheads.
    """
    f_root = col("foliage", 3)  # #006b58 (L=47.11) primeval fern root shadow
    f_humus = col("moss", 2)    # #466558 (L=47.84) damp mossy jungle humus pocket
    f_base = col("lawn", 2)     # #007d64 (L=52.54) dense primeval emerald turf body
    f_mid = col("lawn", 3)      # #008f6f (L=57.81) lush fern frond mid-blade
    f_moss = col("moss", 3)     # #628874 (L=59.23) sage-olive primeval clubmoss cushion
    f_tip = col("lawn", 4)      # #1da07a (L=62.97) sunlit emerald fern pinnae & fiddlehead crown

    im = Image.new("RGBA", (64, 64), f_base)
    px = im.load()

    # Layer A: Interwoven 2-4px Beodeul mossy turf cushions on a staggered 16x16 jittered lattice
    turf_motifs: list[list[tuple[int, int, RGBA]]] = [
        [(0, 0, f_root), (1, 0, f_root), (2, 0, f_humus), (0, -1, f_mid), (1, -1, f_mid)],
        [(0, 0, f_humus), (1, 0, f_root), (0, -1, f_moss), (1, -1, f_moss), (2, -1, f_mid)],
        [(0, -1, f_mid), (1, -1, f_mid), (2, -1, f_moss), (1, 0, f_root), (2, 0, f_humus)],
        [(0, 0, f_moss), (1, 0, f_moss), (2, 0, f_moss), (0, 1, f_humus), (1, 1, f_humus)],
        [(0, 0, f_mid), (1, 0, f_mid), (1, 1, f_root), (2, 1, f_root)],
        [],
        [],
        [],
    ]
    for gy in range(16):
        for gx in range(16):
            hs = h32(gx, gy, 1601)
            cx = (gx * 4 + (gy % 2) * 2 + 1 + (hs & 1)) % 64
            cy = (gy * 4 + 1 + ((hs >> 2) & 1)) % 64
            motif = turf_motifs[(hs >> 4) % len(turf_motifs)]
            if motif:
                _stamp_mod64(px, cx, cy, motif)

    _despeckle_mod64(im, passes=2)

    # Layer B (stamped cleanly after base despeckle): Recognizable primeval splayed 4-frond fern rosettes
    # & feathery pinnate fern blades (connected 2px-supported clusters, off 16px grid lines)
    fern_rosettes = [
        (7, 7, 0), (24, 6, 1), (41, 9, 0), (57, 7, 2),
        (13, 22, 1), (29, 20, 2), (45, 23, 0), (60, 21, 1),
        (6, 38, 2), (22, 40, 0), (38, 37, 1), (54, 39, 0),
        (12, 54, 0), (27, 56, 1), (43, 53, 2), (58, 56, 1),
    ]
    rosette_shapes: list[list[tuple[int, int, RGBA]]] = [
        # 0: Splayed 4-frond primeval fern star rosette (NW, NE, SW, SE feathery fronds around dark center)
        [
            # Dark root hub
            (0, 0, f_root), (1, 0, f_root), (0, 1, f_root), (1, 1, f_humus),
            # Sunlit NW frond with serrated pinnae
            (-4, -3, f_tip), (-3, -3, f_tip), (-3, -2, f_tip), (-2, -2, f_mid), (-1, -2, f_tip),
            (-3, -1, f_mid), (-2, -1, f_tip), (-1, -1, f_mid),
            # NE frond
            (4, -3, f_tip), (3, -3, f_mid), (2, -2, f_tip), (3, -2, f_tip), (4, -2, f_mid),
            (1, -1, f_mid), (2, -1, f_mid), (3, -1, f_moss),
            # SW frond
            (-3, 2, f_moss), (-2, 2, f_mid), (-1, 1, f_mid), (-2, 1, f_mid),
            (-4, 3, f_mid), (-3, 3, f_root), (-2, 3, f_root),
            # SE frond
            (2, 1, f_mid), (3, 1, f_moss), (2, 2, f_mid), (3, 2, f_mid), (4, 2, f_moss),
            (3, 3, f_root), (4, 3, f_root),
        ],
        # 1: Arching pinnate primeval fern frond pair + curled fiddlehead
        [
            (-4, -1, f_tip), (-3, -1, f_tip), (-2, -2, f_tip), (-1, -2, f_tip), (0, -2, f_mid),
            (-3, 0, f_mid), (-2, -1, f_mid), (-1, -1, f_tip), (0, -1, f_mid), (1, -1, f_tip), (2, -1, f_tip),
            (-2, 0, f_root), (-1, 0, f_root), (0, 0, f_root), (1, 0, f_mid), (2, 0, f_mid), (3, 0, f_moss),
            (0, 1, f_humus), (1, 1, f_root), (2, 1, f_root), (3, 1, f_root),
        ],
        # 2: Lush clubmoss & emerald fern sprout cluster
        [
            (-1, -2, f_tip), (0, -2, f_tip), (1, -2, f_mid),
            (-2, -1, f_moss), (-1, -1, f_tip), (0, -1, f_mid), (1, -1, f_moss), (2, -1, f_moss),
            (-2, 0, f_moss), (-1, 0, f_mid), (0, 0, f_root), (1, 0, f_root), (2, 0, f_moss),
            (-1, 1, f_root), (0, 1, f_humus), (1, 1, f_humus),
        ],
    ]
    for fx, fy, fkind in fern_rosettes:
        _stamp_mod64(px, fx, fy, rosette_shapes[fkind])

    return im


# ==============================================================================
# 2. pr-f18-ter-volcanic-basalt-path.png (passable)
# ==============================================================================

def make_volcanic_basalt_path() -> Image.Image:
    """64x64 dark hexagonal/worn volcanic basalt trail (asphalt/stone/pavement).

    Palette span: asphalt[2] #333b46 (L=34.94) .. stone[2] #5f6770 (L=51.01) => dL = 16.07 <= 18.5.
    Uses a 5-col x 6-row staggered point-topped hexagonal basalt tessellation on the 64x64 torus
    (incommensurate with 16px => zero 16px grid artifacts, 100% seamless wrap).
    """
    b_jnt0 = col("asphalt", 2)   # #333b46 (L=34.94) 3-way hexagonal column pocket
    b_jnt1 = col("stone", 1)     # #3a424b (L=37.53) 1px basalt column joint seam
    b_dark = col("asphalt", 3)   # #454d58 (L=41.73) dark basalt face & SE bevel shade
    b_mid = col("pavement", 2)   # #525962 (L=46.11) weathered volcanic slate-basalt face
    b_lite = col("asphalt", 4)   # #5a626d (L=49.32) foot-worn trail basalt crown
    b_hi = col("stone", 2)       # #5f6770 (L=51.01) subtle sunlit NW column bevel

    grain = _toroidal_grain(64, 64, seed=1602, rx=2, ry=1)
    im = Image.new("RGBA", (64, 64), b_mid)
    px = im.load()

    # Build 30 staggered hexagonal basalt column centers (5 cols x 6 rows, shifted off 16px grid)
    centers: list[tuple[float, float, float, int]] = []
    ncols, nrows = 5, 6
    for r in range(nrows):
        for c in range(ncols):
            hs = h32(c, r, 1623)
            jx = (((hs & 0xFF) / 255.0) - 0.5) * 1.6
            jy = ((((hs >> 8) & 0xFF) / 255.0) - 0.5) * 1.3
            cx = (1.8 + (c + 0.5 * (r % 2)) * (64.0 / ncols) + jx) % 64.0
            cy = (1.9 + r * (64.0 / nrows) + jy) % 64.0
            scale = 0.96 + (((hs >> 16) & 0xF) / 15.0) * 0.08
            tone = (hs >> 20) % 4  # 0: dark basalt, 1..2: mid slate, 3: worn lighter basalt
            centers.append((cx, cy, scale, tone))

    # Assign each pixel on the 64x64 torus to its nearest point-topped hexagonal basalt column
    cell_id = [[0] * 64 for _ in range(64)]
    for y in range(64):
        for x in range(64):
            best_i = 0
            best_d = 1e9
            for idx, (cx, cy, sc, _tone) in enumerate(centers):
                dx = ((x - cx + 32.0) % 64.0) - 32.0
                dy = ((y - cy + 32.0) % 64.0) - 32.0
                adx = abs(dx)
                ady = abs(dy)
                hex_d = max(adx * 0.96, 0.50 * adx + 0.94 * ady) * sc
                if hex_d < best_d:
                    best_d = hex_d
                    best_i = idx
            cell_id[y][x] = best_i

    # Detect crisp 1px inter-column basalt joints (mod 64)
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
                if len({c00, c10, c01, c11}) >= 3:
                    is_vertex[y][x] = True

    for y in range(64):
        yp = (y - 1) % 64
        yn = (y + 1) % 64
        for x in range(64):
            xp = (x - 1) % 64
            xn = (x + 1) % 64
            cid = cell_id[y][x]
            cx, cy, _sc, tone = centers[cid]
            g = grain[y][x]

            if is_vertex[y][x]:
                px[x, y] = b_jnt0
            elif is_joint[y][x]:
                wear = h32(x, y, 1637) % 7
                if wear == 0:
                    px[x, y] = b_dark
                elif wear in (1, 2) and g < -0.18:
                    px[x, y] = b_jnt0
                else:
                    px[x, y] = b_jnt1
            else:
                up_j = is_joint[yp][x]
                left_j = is_joint[y][xp]
                down_j = is_joint[yn][x]
                right_j = is_joint[y][xn]

                if (up_j or left_j) and not (down_j or right_j):
                    if up_j and tone >= 2 and g > -0.15:
                        c_out = b_hi
                    elif up_j:
                        c_out = b_lite if tone >= 1 else b_mid
                    else:
                        c_out = b_lite if (tone >= 2 and g > 0.0) else b_mid
                elif down_j or right_j:
                    c_out = b_dark if (tone <= 2 or g < 0.10) else b_mid
                else:
                    dx_c = round(((x - cx + 32.0) % 64.0) - 32.0)
                    dy_c = round(((y - cy + 32.0) % 64.0) - 32.0)
                    if (cid % 4 == 0) and dx_c in (0, 1) and dy_c == 0:
                        c_out = b_dark
                    elif tone == 0:
                        c_out = b_mid if g > 0.12 else b_dark
                    elif tone in (1, 2):
                        c_out = b_lite if g > 0.24 else (b_dark if g < -0.24 else b_mid)
                    else:
                        c_out = b_lite if g > -0.06 else b_mid
                px[x, y] = c_out

    return im


# ==============================================================================
# 3. pr-f18-ter-red-canyon-ochre.png (passable)
# ==============================================================================

def make_red_canyon_ochre() -> Image.Image:
    """64x64 packed sun-baked red-ochre canyon earth with tiny embedded pebble flecks (earth/soil/aka/cha).

    Palette span: soil[3] #765e58 (L=50.41) .. aka[5] #c87850 (L=65.09) => dL = 14.68 <= 18.5.
    """
    c_shade = col("soil", 3)   # #765e58 (L=50.41) pebble tuck shadow & desiccation fissure
    c_deep = col("cha", 4)     # #95593f (L=52.62) baked ironstone red-ochre pocket
    c_ochre = col("aka", 4)    # #ac5640 (L=55.32) warm sun-baked red-ochre canyon body
    c_earth = col("earth", 2)  # #846d66 (L=55.48) compacted dusty canyon earth
    c_silt = col("earth", 3)   # #927c73 (L=60.42) dry canyon silt & pebble mid-tone
    c_warm = col("cha", 5)     # #b47a4c (L=62.93) sunlit terracotta-ochre hardpan crest
    c_peb = col("earth", 4)    # #9f8a80 (L=64.95) pale chert/quartz pebble fleck crown
    c_crest = col("aka", 5)    # #c87850 (L=65.09) sunlit red-ochre wind-scoured lip

    im = Image.new("RGBA", (64, 64), c_ochre)
    px = im.load()

    # Layer A: Compacted 2-4px horizontal Beodeul red-ochre & canyon-earth cluster weave (zero wavy camo)
    for gy in range(32):
        for gx in range(16):
            hs = h32(gx, gy, 1603)
            cx = (gx * 4 + (gy % 2) * 2 + 1 + (hs & 1)) % 64
            cy = (gy * 2 + 1 + ((hs >> 2) & 1)) % 64
            ln = 2 + ((hs >> 4) % 3)  # 2..4px horizontal packed run
            sel = (hs >> 6) % 12
            if sel in (0, 1, 2):
                _stamp_mod64(px, cx, cy, [(i, 0, c_deep) for i in range(ln)] + [(0, 1, c_earth), (1, 1, c_deep)])
            elif sel in (3, 4):
                _stamp_mod64(px, cx, cy, [(i, 0, c_earth) for i in range(ln)] + [(1, 1, c_earth)])
            elif sel in (5, 6, 7):
                _stamp_mod64(px, cx, cy, [(i, 0, c_warm) for i in range(ln)] + [(1, 1, c_ochre)])
            elif sel == 8:
                _stamp_mod64(px, cx, cy, [(0, 0, c_crest), (1, 0, c_warm), (2, 0, c_warm)])

    _despeckle_mod64(im, passes=2)

    # Layer B: Subtle sun-baked hardpan desiccation fissures with sunlit lower rim (off 16px seams)
    fissures = [
        (6, 9, 6), (34, 7, 5),
        (19, 21, 7), (49, 23, 6),
        (8, 37, 6), (39, 35, 7),
        (22, 53, 6), (53, 51, 5),
    ]
    for fx, fy, flen in fissures:
        pts: list[tuple[int, int, RGBA]] = []
        for i in range(flen):
            dy = 1 if i >= flen // 2 else 0
            pts.append((i, dy, c_shade if (1 <= i <= flen - 2) else c_deep))
            pts.append((i, dy + 1, c_warm if i < flen - 2 else c_crest))
        _stamp_mod64(px, fx, fy, pts)

    # Layer C (stamped cleanly after despeckle): Crisp embedded canyon pebble flecks (2x2 & 3x2)
    pebbles = [
        (4, 4), (14, 6), (26, 12), (44, 5), (58, 12),
        (9, 19), (31, 18), (41, 26), (56, 20),
        (5, 29), (19, 34), (30, 41), (46, 29), (60, 38),
        (11, 44), (25, 46), (37, 50), (51, 43),
        (7, 58), (18, 60), (35, 59), (45, 57), (59, 61),
    ]
    for idx, (px0, py0) in enumerate(pebbles):
        if idx % 3 == 0:
            _stamp_mod64(px, px0, py0, [
                (0, 0, c_peb), (1, 0, c_peb), (2, 0, c_silt),
                (0, 1, c_silt), (1, 1, c_shade), (2, 1, c_shade),
            ])
        elif idx % 3 == 1:
            _stamp_mod64(px, px0, py0, [
                (0, 0, c_peb), (1, 0, c_silt),
                (0, 1, c_earth), (1, 1, c_shade),
            ])
        else:
            _stamp_mod64(px, px0, py0, [
                (0, 0, c_crest), (1, 0, c_warm),
                (0, 1, c_deep), (1, 1, c_shade),
            ])

    return im


# ==============================================================================
# 4. pr-f18-ter-mammoth-hide-mat.png (passable)
# ==============================================================================

def make_mammoth_hide_mat() -> Image.Image:
    """64x64 indoor chieftain lodge stitched cured-pelt & woven reed floor (wood/straw/yellow/earth).

    Palette span: cha[4] #95593f (L=52.62) .. straw[3] #a09c83 (L=68.93) => dL = 16.31 <= 18.5.
    Features a calm 8x4 Beodeul woven reed lodge underlay with staggered cured mammoth-pelt hides
    pinned down by tanned rawhide borders and bone-sinew stitches (zero 16px seams, calm adj_dL).
    """
    m_seam = col("cha", 4)     # #95593f (L=52.62) tanned rawhide border seam
    m_reed0 = col("straw", 2)  # #7c7764 (L=56.82) woven reed under-cross groove
    m_pelt0 = col("wood", 5)   # #8d7367 (L=57.70) cured mammoth-pelt dark suede nap
    m_silt = col("earth", 3)   # #927c73 (L=60.42) cured mammoth-pelt warm mid-suede
    m_mid = col("yellow", 2)   # #9a8461 (L=62.47) golden woven reed & tanned hide body
    m_pelt2 = col("wood", 6)   # #a99081 (L=67.18) brushed pale mammoth-pelt nap highlight
    m_lite = col("straw", 3)   # #a09c83 (L=68.93) sunlit reed crest & bone-sinew stitch

    grain = _toroidal_grain(64, 64, seed=1604, rx=5, ry=2)
    im = Image.new("RGBA", (64, 64), m_mid)
    px = im.load()

    # Layer A: Calm Beodeul 8x4 plaited reed mat underlay (4px tall reed courses, 8px over/under plait)
    for y in range(64):
        ry = (y + 3) % 64
        course = ry // 4
        sy = ry % 4
        rx_shift = (course * 4 + 2) % 8
        for x in range(64):
            rx = (x + rx_shift) % 8
            if sy == 3:
                c_reed = m_reed0 if rx != 4 else m_mid
            elif rx == 0:
                c_reed = m_reed0
            elif sy == 0 and 2 <= rx <= 6:
                c_reed = m_lite
            else:
                c_reed = m_mid
            px[x, y] = c_reed

    # Layer B: Staggered cured mammoth-pelt patchwork hides stitched atop the woven reed floor.
    # All row/column edges avoid {0, 15, 16, 31, 32, 47, 48, 63}.
    pelt_panels = [
        (5,  6,  23, 16, 0),   # x=5..27,  y=6..21
        (34, 6,  24, 16, 1),   # x=34..57, y=6..21
        (19, 25, 24, 15, 1),   # x=19..42, y=25..39
        (49, 25, 24, 15, 0),   # x=49..8 (bridges x=63->0 inside hide), y=25..39
        (9,  43, 25, 16, 1),   # x=9..33,  y=43..58
        (39, 43, 21, 16, 0),   # x=39..59, y=43..58 (reed corridor y=59..5 bridges y=63->0)
    ]

    for idx_p, (x0, y0, pw, ph, htone) in enumerate(pelt_panels):
        for dy in range(ph):
            y = (y0 + dy) % 64
            for dx in range(pw):
                x = (x0 + dx) % 64
                in_corner_cut = (
                    (dx + dy <= 1)
                    or ((pw - 1 - dx) + dy <= 1)
                    or (dx + (ph - 1 - dy) <= 1)
                    or ((pw - 1 - dx) + (ph - 1 - dy) <= 1)
                )
                if in_corner_cut:
                    continue

                on_outer = (
                    dx == 0 or dx == pw - 1 or dy == 0 or dy == ph - 1
                    or (dx + dy == 2)
                    or ((pw - 1 - dx) + dy == 2)
                    or (dx + (ph - 1 - dy) == 2)
                    or ((pw - 1 - dx) + (ph - 1 - dy) == 2)
                )
                on_inner_trim = (dx in (1, pw - 2) or dy in (1, ph - 2))

                if on_outer:
                    # Tanned rawhide edge with bone-sinew stitch tabs every 5px
                    perim = (dx + dy + idx_p * 2) % 5
                    px[x, y] = m_mid if perim == 0 else (m_seam if (dx == pw - 1 or dy == ph - 1) else m_pelt0)
                elif on_inner_trim:
                    if (dy == 1 and 3 <= dx <= pw - 4 and dx % 5 == 2) or (dx == 1 and 3 <= dy <= ph - 4 and dy % 5 == 2):
                        px[x, y] = m_lite
                    elif dy == 1 or dx == 1:
                        px[x, y] = m_pelt2 if htone == 0 else m_mid
                    else:
                        px[x, y] = m_pelt0
                else:
                    # Smooth brushed cured mammoth-pelt suede nap (calm 4-6px horizontal grain)
                    g = grain[y][x]
                    if htone == 0:
                        if g > 0.12:
                            c_hide = m_pelt2
                        elif g < -0.16:
                            c_hide = m_pelt0
                        else:
                            c_hide = m_silt
                    else:
                        if g > 0.16:
                            c_hide = m_pelt2
                        elif g < -0.14:
                            c_hide = m_pelt0
                        else:
                            c_hide = m_mid if g > 0.0 else m_silt
                    px[x, y] = c_hide

    return im


# ==============================================================================
# 5. pr-f18-ter-boiling-tar-pit.png (blocked)
# ==============================================================================

def make_boiling_tar_pit() -> Image.Image:
    """64x64 dark bubbling asphalt-slate primeval tar pit ooze (kuro/asphalt, passage: blocked).

    Palette span: asphalt[0] #151d28 (L=22.83) .. kuro[3] #3d4551 (L=38.79) => dL = 15.96 <= 18.5.
    Features viscous heavy tar folds, swelling glossy tar domes with specular oil crescents,
    freshly popped tar craters, and small gas blisters (zero #000000, zero 16px seams).
    """
    t0 = col("asphalt", 0)  # #151d28 (L=22.83) abyssal pitch-tar pit core
    t1 = col("kuro", 1)     # #1a212c (L=24.60) heavy dark tar ooze body
    t2 = col("asphalt", 1)  # #232b36 (L=28.63) viscous tar eddy mid-dark
    t3 = col("kuro", 2)     # #29313d (L=31.08) glossy tar skin fold & ripple ring
    t4 = col("asphalt", 2)  # #333b46 (L=34.94) stretched tar bubble rim & crater lip
    t5 = col("kuro", 3)     # #3d4551 (L=38.79) specular oily slate glint on tar bubbles

    grain = _toroidal_grain(64, 64, seed=1605, rx=4, ry=1)
    im = Image.new("RGBA", (64, 64), t1)
    px = im.load()

    # Layer A: Sluggish viscous horizontal-oval tar folds (staggered flow bands, mod 64)
    flow_bands = [
        (5, 4, 18), (35, 6, 20),
        (18, 13, 22), (48, 12, 19),
        (7, 22, 20), (38, 21, 18),
        (21, 30, 21), (52, 29, 17),
        (4, 39, 19), (33, 38, 22),
        (17, 47, 20), (47, 46, 18),
        (9, 56, 21), (40, 55, 19),
    ]
    for y in range(64):
        for x in range(64):
            g = grain[y][x]
            if g < -0.18:
                px[x, y] = t0
            elif g > 0.20:
                px[x, y] = t2
            else:
                px[x, y] = t1

    for fx, fy, fw in flow_bands:
        pts: list[tuple[int, int, RGBA]] = []
        for i in range(fw):
            arc = 0 if (3 <= i <= fw - 4) else 1
            pts.append((i, arc, t2 if (2 <= i <= fw - 3) else t1))
            if 4 <= i <= fw - 5:
                pts.append((i, arc + 1, t3 if (6 <= i <= fw - 7) else t2))
            pts.append((i, arc + 2, t0 if (3 <= i <= fw - 4) else t1))
        _stamp_mod64(px, fx, fy, pts)

    # Layer B: Boiling tar bubbles (large glossy domes, popped ring craters, small gas blisters)
    large_bubble = [
        (-3, -3, t2), (-2, -3, t3), (-1, -3, t3), (0, -3, t3), (1, -3, t2),
        (-4, -2, t2), (2, -2, t2), (3, -2, t2),
        (-4, -1, t2), (3, -1, t2),
        (-4, 0, t2), (3, 0, t2),
        (-3, 1, t2), (2, 1, t2),
        (-2, 2, t2), (-1, 2, t3), (0, 2, t3), (1, 2, t2),
        (-2, -2, t4), (-1, -2, t4), (0, -2, t4), (1, -2, t3),
        (-3, -1, t3), (-2, -1, t5), (-1, -1, t5), (0, -1, t4), (1, -1, t3), (2, -1, t2),
        (-3, 0, t3), (-2, 0, t4), (-1, 0, t2), (0, 0, t1), (1, 0, t0), (2, 0, t1),
        (-2, 1, t2), (-1, 1, t0), (0, 1, t0), (1, 1, t0),
    ]
    popped_crater = [
        (-2, -2, t4), (-1, -2, t5), (0, -2, t4), (1, -2, t4), (2, -2, t3),
        (-3, -1, t4), (-2, -1, t2), (-1, -1, t0), (0, -1, t0), (1, -1, t0), (2, -1, t2), (3, -1, t3),
        (-3, 0, t3), (-2, 0, t0), (-1, 0, t0), (0, 0, t0), (1, 0, t0), (2, 0, t1), (3, 0, t3),
        (-2, 1, t3), (-1, 1, t3), (0, 1, t4), (1, 1, t4), (2, 1, t3),
    ]
    small_blister = [
        (-1, -1, t4), (0, -1, t4),
        (-1, 0, t5), (0, 0, t3), (1, 0, t2),
        (-1, 1, t2), (0, 1, t0), (1, 1, t1),
    ]

    for bx, by in ((11, 9), (42, 11), (26, 26), (56, 37), (14, 51)):
        _stamp_mod64(px, bx, by, large_bubble)
    for cx, cy in ((27, 7), (9, 25), (43, 42), (35, 57)):
        _stamp_mod64(px, cx, cy, popped_crater)
    for sx, sy in ((55, 6), (20, 19), (51, 22), (6, 38), (24, 41), (57, 53), (4, 60)):
        _stamp_mod64(px, sx, sy, small_blister)

    _cushion_ordered_mod64(im, [t0, t1, t2, t3, t4, t5], max_step=3)
    return im


# ==============================================================================
# 6. pr-f18-ter-geothermal-spring.png (blocked)
# ==============================================================================

def make_geothermal_spring() -> Image.Image:
    """64x64 steaming turquoise mineral hot-spring pool (teal/glass/blue/lawn, passage: blocked).

    Palette span: lawn[3] #008f6f (L=57.81) .. glass[5] #86b8c8 (L=75.29) => dL = 17.48 <= 18.5.
    Features glowing turquoise mineral water, deep emerald geothermal vents, concentric oval
    thermal upwelling rings, mineral bubbles, and delicate horizontal-swept steam curls.
    """
    g_deep = col("lawn", 3)   # #008f6f (L=57.81) deep emerald-turquoise geothermal vent
    g_teal = col("teal", 3)   # #3c9888 (L=62.02) rich turquoise mineral spring body
    g_aqua = col("glass", 4)  # #5490a8 (L=62.19) cerulean-aqua mineral refraction
    g_mid = col("blue", 4)    # #6c98cc (L=66.87) sky-reflected thermal wave step
    g_sage = col("moss", 4)   # #82aa93 (L=70.21) warm mineral-vapor mist cushion
    g_foam = col("teal", 4)   # #6cbca0 (L=73.58) bright seafoam-turquoise upwelling ripple
    g_steam = col("glass", 5) # #86b8c8 (L=75.29) pale steaming vapor wisp & bubble glint

    im = Image.new("RGBA", (64, 64), g_teal)
    px = im.load()

    # Layer A: Calm Beodeul horizontal mineral refraction bands (stepped 4-8px aqua & deep teal pockets)
    x_shifts = [5, 29, 14, 46, 9, 38, 22, 53, 12, 42, 26, 57, 6, 34, 19, 49]
    for r_idx, x_off in enumerate(x_shifts):
        y0 = (r_idx * 4 + 2) % 64
        for k in range(3):
            hs = h32(r_idx, k, 1606)
            cx = (x_off + k * 21 + (hs % 4)) % 64
            cy = (y0 + ((hs >> 2) & 1)) % 64
            ln = 4 + ((hs >> 4) % 5)  # 4..8px horizontal ripple
            kind = (hs >> 7) % 4
            if kind == 0:
                pts = [(i, 0, g_foam) for i in range(ln)] + [(i, 1, g_aqua) for i in range(1, ln - 1)]
            elif kind == 1:
                pts = [(i, 0, g_aqua) for i in range(ln)] + [(i, 1, g_deep) for i in range(1, max(3, ln - 1))]
            elif kind == 2:
                pts = [(i, 0, g_mid) for i in range(ln)] + [(i, 1, g_foam) for i in range(2, max(4, ln))]
            else:
                pts = [(i, 0, g_aqua) for i in range(ln)]
            _stamp_mod64(px, cx, cy, pts)

    # Layer B: 5 crisp oval geothermal upwelling vents (emerald depth + seafoam ring + mineral bubbles)
    upwelling = [
        # Oval seafoam-turquoise thermal ripple ring (10x5)
        (-2, -2, g_foam), (-1, -2, g_foam), (0, -2, g_steam), (1, -2, g_foam), (2, -2, g_mid),
        (-4, -1, g_mid), (-3, -1, g_foam), (-2, -1, g_teal), (-1, -1, g_deep), (0, -1, g_deep), (1, -1, g_deep), (2, -1, g_teal), (3, -1, g_foam), (4, -1, g_mid),
        (-4, 0, g_foam), (-3, 0, g_deep), (-2, 0, g_deep), (-1, 0, g_steam), (0, 0, g_foam), (1, 0, g_deep), (2, 0, g_deep), (3, 0, g_aqua), (4, 0, g_foam),
        (-3, 1, g_mid), (-2, 1, g_aqua), (-1, 1, g_deep), (0, 1, g_deep), (1, 1, g_aqua), (2, 1, g_foam), (3, 1, g_mid),
        (-1, 2, g_mid), (0, 2, g_foam), (1, 2, g_foam), (2, 2, g_mid),
    ]
    for vx, vy in ((11, 10), (43, 8), (26, 26), (55, 38), (18, 52)):
        _stamp_mod64(px, vx, vy, upwelling)

    # Layer C: Gentle wind-drifted geothermal steam wisps (graceful diagonal S-curls)
    steam_wisp = [
        (1, -3, g_sage), (2, -3, g_steam), (3, -3, g_sage),
        (0, -2, g_sage), (1, -2, g_steam), (2, -2, g_foam),
        (-1, -1, g_foam), (0, -1, g_steam), (1, -1, g_sage),
        (-2, 0, g_sage), (-1, 0, g_steam), (0, 0, g_foam),
    ]
    for wx, wy in ((25, 7), (57, 20), (8, 36), (39, 23), (36, 50), (51, 58)):
        _stamp_mod64(px, wx, wy, steam_wisp)

    return im


# ==============================================================================
# Toroidal Seamlessness & Anti-16px-Grid Verification
# ==============================================================================

def _verify_toroidal_and_nongrid(im: Image.Image, fname: str, rgb_to_l: Callable[[int, int, int], float]) -> tuple[float, float]:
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


META_F16: list[dict[str, object]] = [
    {
        "id": "pr-f18-ter-fern-jungle-turf",
        "name": "태고 양치·이끼 에메랄드 밀림 바닥",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["prehistoric", "terrain", "jungle", "fern", "moss", "turf"],
        "description": "에메랄드 양치식물 잎사귀와 원시 이끼가 촘촘히 뒤엉킨 태고 밀림 잔디 바닥 (64x64 심리스)",
    },
    {
        "id": "pr-f18-ter-volcanic-basalt-path",
        "name": "화산 주상절리 육각 현무암 옛길",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["prehistoric", "terrain", "volcanic", "basalt", "stone", "path"],
        "description": "발길에 닳은 어두운 육각 주상절리 화산 현무암 돌길이 자연스럽게 맞물린 원시 바닥 (16px 비정렬 줄눈)",
    },
    {
        "id": "pr-f18-ter-red-canyon-ochre",
        "name": "적토 협곡 다진 황토·자갈 땅",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["prehistoric", "terrain", "canyon", "ochre", "earth", "soil"],
        "description": "뜨거운 태양에 단단히 구워진 붉은 적토 협곡 황토바닥과 잔자갈 알갱이 결 (64x64 심리스)",
    },
    {
        "id": "pr-f18-ter-mammoth-hide-mat",
        "name": "족장 움집 매머드 무두가죽·갈대 자리 바닥",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["prehistoric", "terrain", "indoor", "hide", "pelt", "reed", "mat"],
        "description": "촘촘히 엮은 갈대 돗자리 위로 힘줄 바느질 마감한 매머드 무두가죽을 덧댄 원시 부족 움집 실내 바닥",
    },
    {
        "id": "pr-f18-ter-boiling-tar-pit",
        "name": "태고 끓어오르는 흑청 타르 늪",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "passage": "blocked",
        "tags": ["prehistoric", "terrain", "tar", "pit", "asphalt", "blocked"],
        "description": "검푸른 아스팔트 역청 기포가 묵직하게 부풀어 오르며 터지는 통행 불가 태고 타르 구덩이",
    },
    {
        "id": "pr-f18-ter-geothermal-spring",
        "name": "김 피어오르는 옥빛 지열 온천수",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "passage": "blocked",
        "tags": ["prehistoric", "terrain", "spring", "geothermal", "water", "teal", "blocked"],
        "description": "에메랄드·청록 미네랄 용출수와 하얀 수증기 김이 은은하게 피어오르는 통행 불가 원시 지열 온천 연못",
    },
]


def main() -> int:
    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
    from objectgen_v2.palette import _rgb_to_oklab_l100, load_palette, verify_sprite

    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    builders: list[tuple[str, Callable[[], Image.Image]]] = [
        ("pr-f18-ter-fern-jungle-turf.png", make_fern_jungle_turf),
        ("pr-f18-ter-volcanic-basalt-path.png", make_volcanic_basalt_path),
        ("pr-f18-ter-red-canyon-ochre.png", make_red_canyon_ochre),
        ("pr-f18-ter-mammoth-hide-mat.png", make_mammoth_hide_mat),
        ("pr-f18-ter-boiling-tar-pit.png", make_boiling_tar_pit),
        ("pr-f18-ter-geothermal-spring.png", make_geothermal_spring),
    ]

    allowed = load_palette(PALETTE_PATH)
    with tempfile.TemporaryDirectory(prefix="stage_f16_pre_ter_") as tmp_s:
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
                max_oklab_dl=18.5,
                max_adj_dl=2.9,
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
        for extra_flags in ([], ["--max-oklab-dl", "18.5", "--max-adj-dl", "2.9"]):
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

    META_PATH.write_text(json.dumps(META_F16, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Published 6/6 verified prehistoric terrains -> {PIECES_DIR}")
    print(f"Wrote metadata -> {META_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
