#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 — Worker V18: Hunter-Gate Beodeul Ground Terrains (4 sprites).

Authors 4 full-bleed 64x64 (`4x4` tiles, 4096/4096 opaque, 100% toroidal-seamless mod 64)
Beodeul-calm ground & indoor floor terrains strictly locked to
`harness/object-gen-v2/palettes/hunter-gate.json`
(`pv=0`, `av=0`, `pure_black=0`, `oklab_dl_span <= 17.5`, `adj_oklab_dl <= 3.0`, zero 16px grid lines):

  1. hg-f18-ter-containment-tarmac.png   — 통제구역 전술 아스팔트 바닥 (tarmac[1..5] + subtle aggregate & expansion joints)
  2. hg-f18-ter-crystal-cavern-floor.png — 마정석 광산 점판암 바닥 (polygonal blue-grey cavern slate + cool-blue mineral flecks)
  3. hg-f18-ter-guild-parquet-floor.png  — 길드 본부 흑단 우드 마루 (sleek executive dark wood/slate plank flooring)
  4. hg-f18-ter-sterile-lab-floor.png    — 각성·치료센터 멸균 폴리머 바닥 (clean light cool-grey ESD polymer grid floor)
"""
from __future__ import annotations

import inspect
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
OUT_ROOT = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180"
PIECES_DIR = OUT_ROOT / "pieces"
META_PATH = OUT_ROOT / "meta_v18.json"

MAX_OKLAB_DL = 17.5
MAX_ADJ_DL = 3.0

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


def _despeckle_mod64(im: Image.Image, passes: int = 2) -> None:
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


# ==============================================================================
# 1. hg-f18-ter-containment-tarmac.png — 통제구역 전술 아스팔트 바닥
# ==============================================================================

def make_containment_tarmac() -> Image.Image:
    """64x64 dark urban tactical containment tarmac with expansion joints & subtle aggregate.

    Palette span: tarmac[1] #333b46 (L=34.94) .. tarmac[5] #5a626c (L=49.30)
    => oklab_dl_span = 14.36 <= 17.5, seamless mod 64, zero 16px grid lines.
    """
    t_joint = col("tarmac", 1)   # #333b46 (L=34.94) elastomeric expansion joint groove
    t_deep = col("tarmac", 2)    # #3c444f (L=38.37) dark rolled asphalt binder & joint chamfer
    t_slate = col("ibushi", 2)   # #404853 (L=39.92) compacted dark slate-asphalt pocket
    t_steel = col("steel", 2)    # #424c58 (L=41.22) cool blue-steel tactical sealer sheen
    t_base = col("tarmac", 3)    # #454d57 (L=41.68) primary heavy-duty tactical tarmac coat
    t_agg = col("tarmac", 4)     # #4f5761 (L=45.34) sunlit joint lip & crushed basalt aggregate
    t_pave = col("pavement", 2)  # #505965 (L=46.12) cool mineral aggregate cluster
    t_glint = col("tarmac", 5)   # #5a626c (L=49.30) sparing quartz-granite micro-aggregate fleck

    grain = _toroidal_grain(64, 64, seed=1801, rx=4, ry=1)
    im = Image.new("RGBA", (64, 64), t_base)
    px = im.load()

    # 3 heavy-duty apron courses (heights 21, 21, 22 -> horizontal expansion joints at y = 9, 30, 51)
    # Staggered vertical expansion joints strictly avoid {0, 15, 16, 31, 32, 47, 48, 63}.
    courses: list[tuple[int, int, tuple[int, int]]] = [
        (10, 21, (11, 43)),  # y in 10..30 (joint at y=30); v-joints at x=11, 43
        (31, 21, (27, 58)),  # y in 31..51 (joint at y=51); v-joints at x=27, 58
        (52, 22, (5, 37)),   # y in 52..9  (joint at y=9);  v-joints at x=5, 37
    ]

    # Map each y to (course_idx, local_sy, course_h, v_joints)
    y_info: list[tuple[int, int, int, tuple[int, int]]] = [None] * 64  # type: ignore[list-item]
    for ci, (y0, ch, vjs) in enumerate(courses):
        for sy in range(ch):
            y_info[(y0 + sy) % 64] = (ci, sy, ch, vjs)

    for y in range(64):
        ci, sy, ch, (vj0, vj1) = y_info[y]
        for x in range(64):
            # Distance to nearest vertical joint in this course
            rx = (x - vj0) % 64
            span0 = (vj1 - vj0) % 64
            if rx < span0:
                pi = 0
                sx = rx
                pw = span0
            else:
                pi = 1
                sx = rx - span0
                pw = 64 - span0

            pad_h = h32(ci, pi, 1811)
            g = grain[y][x]

            is_h_joint = (sy == ch - 1)
            is_v_joint = (sx == 0)

            if is_h_joint and is_v_joint:
                c_out = t_joint
            elif is_h_joint:
                # Elastomeric joint sealant line with subtle tie-bar anchor pockets
                c_out = t_joint if ((x + ci * 5) % 9 != 0) else t_deep
            elif is_v_joint:
                c_out = t_joint if (2 <= sy <= ch - 3) else t_deep
            elif sy == 0:
                # Crisp sunlit top lip below horizontal expansion joint
                if sx in (1, pw - 1):
                    c_out = t_slate
                elif 3 <= sx <= pw - 4 and ((x + ci * 7) % 11 != 0):
                    c_out = t_agg if g > -0.18 else t_base
                else:
                    c_out = t_base
            elif sy == ch - 2:
                # Subtle north-side chamfer before expansion joint
                c_out = t_deep if (g < 0.08 or sx in (1, pw - 1)) else t_slate
            elif sx == 1:
                c_out = t_agg if (3 <= sy <= ch - 5 and g > 0.02) else t_base
            elif sx == pw - 1:
                c_out = t_deep if g < 0.05 else t_slate
            else:
                # Calm roller-compacted tactical asphalt body
                if g < -0.20:
                    c_out = t_deep
                elif g < -0.06:
                    c_out = t_slate
                elif g > 0.21:
                    c_out = t_agg
                elif g > 0.08:
                    c_out = t_steel if ((pad_h + y) & 1) == 0 else t_base
                else:
                    c_out = t_base

            px[x, y] = c_out

    _despeckle_mod64(im, passes=2)

    # Layer B: Recessed steel dowel-tie cap pockets flanking expansion joints + subtle crushed basalt aggregate
    for ci, (y0, ch, vjs) in enumerate(courses):
        jy = (y0 + ch - 1) % 64
        for vx in vjs:
            # Corner corner-sealant reinforcements (2px calm bevels)
            _stamp_mod64(px, vx + 2, (y0 + 1) % 64, [(0, 0, t_pave), (1, 0, t_agg)])
        # Expansion-joint load-transfer dowel markers away from 16px boundaries
        dowel_xs = [(vjs[0] + 9) % 64, (vjs[0] + 21) % 64, (vjs[1] + 10) % 64, (vjs[1] + 22) % 64]
        for dx_pos in dowel_xs:
            if dx_pos % 16 in (0, 15):
                dx_pos = (dx_pos + 3) % 64
            _stamp_mod64(
                px,
                dx_pos,
                jy,
                [
                    (0, -1, t_deep), (1, -1, t_deep),
                    (0, 0, t_joint), (1, 0, t_joint),
                    (0, 1, t_pave), (1, 1, t_agg),
                ],
            )

    # Curated 2-3px Beodeul crushed granite-basalt aggregate clusters in pad interiors
    agg_clusters = [
        (4, 15, 0),  (19, 17, 1), (34, 14, 2), (51, 19, 0), (60, 24, 1),
        (8, 37, 1),  (18, 43, 0), (35, 38, 2), (46, 44, 1), (62, 36, 0),
        (13, 57, 2), (24, 61, 0), (44, 58, 1), (55, 4, 2),  (29, 4, 1),
    ]
    agg_shapes: list[list[tuple[int, int, RGBA]]] = [
        [(0, 0, t_glint), (1, 0, t_pave), (0, 1, t_slate), (1, 1, t_deep)],
        [(0, 0, t_pave), (1, 0, t_agg), (2, 0, t_steel), (1, 1, t_deep)],
        [(0, 0, t_agg), (1, 0, t_glint), (0, 1, t_deep), (1, 1, t_slate)],
    ]
    for ax, ay, ak in agg_clusters:
        _stamp_mod64(px, ax, ay, agg_shapes[ak])

    return im


# ==============================================================================
# 2. hg-f18-ter-crystal-cavern-floor.png — 마정석 광산 점판암 바닥
# ==============================================================================

def make_crystal_cavern_floor() -> Image.Image:
    """64x64 polygonal blue-grey cavern slate floor with faint cool-blue mana mineral flecks.

    Uses true toroidal Voronoi rock plates with coherent per-slab slate hues
    (zero noisy internal blotches, zero rectangular brick rows, zero 16px seams):
    pavement[1] #37404c (L=36.84) / steel[2] #424c58 (L=41.22) .. pavement[3] #6c7580 (L=55.92)
    => oklab_dl_span = 14.70 <= 17.5.
    """
    c_fissure = col("steel", 2)     # #424c58 (L=41.22) deep polygonal rock fissure junction
    c_seam = col("concrete", 1)     # #49525e (L=43.52) cavern rock crevice seam
    c_seam_b = col("tile", 2)       # #3e5070 (L=43.02) cool blue-slate fissure seam
    c_pave2 = col("pavement", 2)    # #505965 (L=46.12) dark cool cavern slate body & lower chamfer
    c_flag2 = col("flagstone", 2)   # #585f69 (L=48.31) neutral cavern slate slab face
    c_mana0 = col("glass", 3)       # #346a86 (L=50.00) deep cyan-sapphire mineral pocket
    c_stone2 = col("stone", 2)      # #5e6672 (L=50.84) dressed cavern rock slab face
    c_tile3 = col("tile", 3)        # #546a88 (L=51.91) cool blue-grey slate slab face & mineral rim
    c_mana1 = col("blue", 3)        # #4470b0 (L=54.36) faint luminous cool-blue mana crystal fleck
    c_pave3 = col("pavement", 3)    # #6c7580 (L=55.92) sunlit polygonal top rock bevel

    grain = _toroidal_grain(64, 64, seed=1823, rx=3, ry=2)
    warp_x = _toroidal_grain(64, 64, seed=1831, rx=4, ry=3)
    warp_y = _toroidal_grain(64, 64, seed=1847, rx=3, ry=4)

    # 18 irregular Voronoi polygonal cavern slab seeds placed so midpoints avoid {15, 31, 47, 63}
    row_ys = [2.5, 20.5, 37.5, 51.5]  # midpoints ~ 11.5, 29.0, 44.5, 58.0
    row_counts = [5, 4, 5, 4]
    seeds: list[tuple[float, float, int]] = []
    idx_s = 0
    for gy, base_y in enumerate(row_ys):
        cnt = row_counts[gy]
        step_x = 64.0 / cnt
        x_shift = 3.3 if (gy % 2 == 0) else 9.7
        for gx in range(cnt):
            hs = h32(gx, gy, 1867)
            sx = (gx * step_x + x_shift + ((hs & 0xFF) / 255.0 - 0.5) * 3.4) % 64.0
            sy = (base_y + (((hs >> 8) & 0xFF) / 255.0 - 0.5) * 2.8) % 64.0
            seeds.append((sx, sy, idx_s))
            idx_s += 1

    def _cell_at(x: int, y: int) -> tuple[int, float, float]:
        wx = (x + warp_x[y][x] * 1.9) % 64.0
        wy = (y + warp_y[y][x] * 1.5) % 64.0
        best_id = 0
        d1 = 1e9
        d2 = 1e9
        for sx, sy, sid in seeds:
            dx = abs(wx - sx)
            if dx > 32.0:
                dx = 64.0 - dx
            dy = abs(wy - sy)
            if dy > 32.0:
                dy = 64.0 - dy
            dist2 = (dx * 0.86) ** 2 + (dy * 1.14) ** 2
            if dist2 < d1:
                d2 = d1
                d1 = dist2
                best_id = sid
            elif dist2 < d2:
                d2 = dist2
        return best_id, d1 ** 0.5, d2 ** 0.5

    cell_id = [[0] * 64 for _ in range(64)]
    edge_gap = [[0.0] * 64 for _ in range(64)]
    for y in range(64):
        for x in range(64):
            cid, dist1, dist2 = _cell_at(x, y)
            cell_id[y][x] = cid
            edge_gap[y][x] = dist2 - dist1

    im = Image.new("RGBA", (64, 64), c_flag2)
    px = im.load()

    for y in range(64):
        for x in range(64):
            cid = cell_id[y][x]
            n_up = cell_id[(y - 1) % 64][x]
            n_dn = cell_id[(y + 1) % 64][x]
            n_lt = cell_id[y][(x - 1) % 64]
            n_rt = cell_id[y][(x + 1) % 64]

            is_seam = (
                (n_dn != cid and cid < n_dn)
                or (n_up != cid and cid < n_up)
                or (n_rt != cid and cid < n_rt)
                or (n_lt != cid and cid < n_lt)
            )
            distinct_nbs = len({cid, n_up, n_dn, n_lt, n_rt})

            sh = h32(cid, 11, 1879)
            slab_kind = sh % 4  # 0: deep slate, 1: cool blue-slate, 2: pale stone-slate, 3: mid flagstone
            g = grain[y][x]

            if is_seam:
                if distinct_nbs >= 3:
                    c_out = c_fissure
                else:
                    c_out = c_seam_b if slab_kind == 1 else c_seam
            else:
                top_bevel = (n_up != cid)
                bot_chamfer = (n_dn != cid)
                left_bevel = (n_lt != cid)
                right_chamfer = (n_rt != cid)

                if top_bevel and not bot_chamfer:
                    if slab_kind == 2 and edge_gap[y][x] > 1.0:
                        c_out = c_pave3
                    elif slab_kind == 1:
                        c_out = c_pave3 if g > 0.08 else c_tile3
                    else:
                        c_out = c_stone2
                elif bot_chamfer or right_chamfer:
                    c_out = c_pave2 if slab_kind != 0 else c_seam
                elif left_bevel:
                    c_out = c_tile3 if slab_kind == 1 else c_stone2
                else:
                    # Calm, coherent per-slab rock face (no blotchy hue jumps inside one stone)
                    if slab_kind == 0:
                        c_out = c_pave2 if g < 0.16 else c_flag2
                    elif slab_kind == 1:
                        c_out = c_tile3 if g > -0.18 else c_pave2
                    elif slab_kind == 2:
                        c_out = c_stone2 if g > -0.16 else c_flag2
                    else:
                        c_out = c_flag2 if g < 0.15 else c_stone2

            px[x, y] = c_out

    _despeckle_mod64(im, passes=2)

    # Layer B: Faint cool-blue mana crystal flecks nestled cleanly at slab veins
    mineral_flecks: list[tuple[int, int, int]] = [
        (8, 10, 0),  (25, 8, 1),  (44, 12, 2), (57, 9, 0),
        (15, 25, 2), (34, 23, 0), (50, 27, 1),
        (7, 41, 1),  (23, 39, 0), (41, 43, 2), (56, 42, 0),
        (14, 56, 0), (31, 58, 1), (48, 55, 2),
    ]
    mineral_shapes: list[list[tuple[int, int, RGBA]]] = [
        [
            (0, 0, c_tile3), (1, 0, c_mana1), (2, 0, c_tile3),
            (0, 1, c_pave2), (1, 1, c_mana0),
        ],
        [
            (0, 0, c_mana1), (1, 0, c_tile3),
            (0, 1, c_mana0), (1, 1, c_pave2),
        ],
        [
            (0, 0, c_tile3), (1, 0, c_mana1),
            (0, 1, c_mana0), (1, 1, c_tile3),
        ],
    ]
    for mx, my, mk in mineral_flecks:
        _stamp_mod64(px, mx, my, mineral_shapes[mk])

    return im


# ==============================================================================
# 3. hg-f18-ter-guild-parquet-floor.png — 길드 본부 흑단 우드 마루
# ==============================================================================

def make_guild_parquet_floor() -> Image.Image:
    """64x64 sleek modern executive dark ebony & smoked-slate plank flooring.

    Palette span: floorwood[1] #4d373a (L=36.32) .. wood[4] #6e5a58 (L=48.72)
    Uses floorwood[1..2], cedar[1..2], wood[3..4], darkwood[5], plus subtle
    ibushi[2]/pavement[2] smoked-slate accent strips => oklab_dl_span = 12.40 <= 17.5.
    """
    w_seam = col("floorwood", 1)   # #4d373a (L=36.32) tight micro-bevel plank seam
    w_sh = col("cedar", 1)         # #4f3f46 (L=38.70) smoked ebony shadow & butt chamfer
    w_slate_d = col("ibushi", 2)   # #404853 (L=39.92) dark charcoal-slate divider fillet
    w_grain = col("wood", 3)       # #564346 (L=40.42) dark walnut-ebony heartwood streak
    w_ebony = col("darkwood", 5)   # #675254 (L=46.06) sleek executive ebony plank body A
    w_slate_m = col("pavement", 2) # #505965 (L=46.12) subtle smoked-slate end pin highlight
    w_walnut = col("floorwood", 2) # #6b514d (L=46.14) warm executive walnut plank body B
    w_cedar = col("cedar", 2)      # #6b595a (L=48.21) smoked ash-ebony plank body C
    w_bevel = col("wood", 4)       # #6e5a58 (L=48.72) satin lacquered top-edge bevel

    grain = _toroidal_grain(64, 64, seed=1889, rx=7, ry=0)
    im = Image.new("RGBA", (64, 64), w_ebony)
    px = im.load()

    # 8 sleek architectural plank courses x 8px high; y shifted by +3 =>
    # horizontal seams at y = 2, 10, 18, 26, 34, 42, 50, 58 (zero 16px grid lines!).
    # Butt joints strictly avoid {0, 15, 16, 31, 32, 47, 48, 63}.
    row_specs: list[tuple[int, int, int]] = [
        (6,  34, 30),  # butt joints at 6, 40
        (25, 30, 34),  # butt joints at 25, 55
        (12, 34, 30),  # butt joints at 12, 46
        (43, 30, 34),  # butt joints at 43, 9
        (20, 34, 30),  # butt joints at 20, 54
        (37, 30, 34),  # butt joints at 37, 3
        (8,  34, 30),  # butt joints at 8, 42
        (53, 30, 34),  # butt joints at 53, 19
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
            bh = h32(row, bi, 1901)
            board_tone = bh % 4  # 0: ebony, 1: walnut, 2: smoked cedar, 3: dark ash-ebony
            g = grain[y][x]

            hi_s = 4 + (bh % 5)
            hi_e = min(blen - 4, hi_s + 16 + ((bh >> 3) % 6))

            if sy == 7:
                # Tight modern V-groove horizontal plank seam
                c_out = w_seam if ((x + row * 3) % 6 != 0) else w_sh
            elif bx == 0:
                c_out = w_seam if (1 <= sy <= 5) else w_sh
            elif bx == 1:
                # Cushioned end bevel + discreet 2px smoked-slate micro-pin on sy in (2, 4)
                if sy in (2, 4):
                    c_out = w_slate_d if sy == 4 else w_slate_m
                else:
                    c_out = w_grain if (1 <= sy <= 5) else w_sh
            elif bx == blen - 1:
                c_out = w_sh if sy in (0, 5, 6) else w_grain
            elif sy == 0:
                # Satin lacquered top edge bevel
                if hi_s <= bx <= hi_e:
                    c_out = w_bevel
                else:
                    c_out = w_cedar if board_tone in (2, 3) else w_ebony
            elif sy == 6:
                # Calm lower edge cushion before seam
                c_out = w_grain if g > -0.18 else w_sh
            else:
                # Cohesive long quarter-sawn dark executive wood grain (no stray hue streaks)
                if sy == 3 and (row % 2 == 1) and 4 <= bx <= blen - 4 and g < -0.04:
                    c_out = w_grain
                elif board_tone == 0:
                    if g < -0.17:
                        c_out = w_grain
                    elif g > 0.15:
                        c_out = w_cedar
                    else:
                        c_out = w_ebony
                elif board_tone == 1:
                    if g < -0.17:
                        c_out = w_grain
                    elif g > 0.14:
                        c_out = w_bevel if sy in (1, 2) else w_cedar
                    else:
                        c_out = w_walnut
                elif board_tone == 2:
                    if g < -0.15:
                        c_out = w_ebony
                    elif g > 0.16:
                        c_out = w_bevel
                    else:
                        c_out = w_cedar
                else:
                    if g < -0.15:
                        c_out = w_grain
                    elif g > 0.13:
                        c_out = w_cedar
                    else:
                        c_out = w_ebony if ((y + bi) & 1) == 0 else w_walnut

            px[x, y] = c_out

    return im


# ==============================================================================
# 4. hg-f18-ter-sterile-lab-floor.png — 각성·치료센터 멸균 폴리머 바닥
# ==============================================================================

def make_sterile_lab_floor() -> Image.Image:
    """64x64 clean light cool-grey ESD sterile polymer grid floor for labs & wards.

    Precision 16x16 welded cleanroom polymer tiles shifted by (+6, +6) so welded seams
    sit at x, y in {6, 22, 38, 54} — minimum 5px clear of all 16px tile edges!
    Palette span: concrete[4] #a3acb8 (L=74.12) .. coolwhite[4] #d9e3ed (L=91.08)
    => oklab_dl_span = 16.96 <= 17.5.
    """
    p_node = col("concrete", 4)    # #a3acb8 (L=74.12) precision corner ESD grounding micro-dot
    p_seam = col("white", 2)       # #aab3bf (L=76.33) heat-welded sterile polymer seam
    p_chamfer = col("cream", 3)    # #b6bfca (L=80.12) soft weld-seam cushion & lower bevel
    p_conc = col("concrete", 5)    # #c0c9d4 (L=83.24) cool-grey sterile polymer tile body A
    p_base = col("coolwhite", 3)   # #c1cbd7 (L=83.77) medical cool-white polymer tile body B
    p_satin = col("white", 3)      # #c7cfda (L=85.20) anti-static satin polymer plane C
    p_cyan = col("steel", 6)       # #c7d2dd (L=85.94) subtle sterile cool-blue sheen
    p_glow = col("cream", 4)       # #cfd7e1 (L=87.64) upper cleanroom light reflection
    p_spec = col("coolwhite", 4)   # #d9e3ed (L=91.08) crisp top-edge specular cleanroom lip

    grain = _toroidal_grain(64, 64, seed=1933, rx=3, ry=2)
    im = Image.new("RGBA", (64, 64), p_base)
    px = im.load()

    # Offset by +7 so seams at (ry == 15) fall on x, y = 6, 22, 38, 54 (never near 0,15,16,31,32,47,48,63)
    for y in range(64):
        ry = (y - 7) % 64
        ty = ry // 16
        ly = ry % 16

        for x in range(64):
            rx = (x - 7) % 64
            tx = rx // 16
            lx = rx % 16

            th = h32(tx, ty, 1949)
            # Subtle quarter-turn cleanroom PVC lay pattern (alternating cool-grey & cool-white matte)
            checker = (tx + ty) & 1
            g = grain[y][x]

            is_h_seam = (ly == 15)
            is_v_seam = (lx == 15)

            if is_h_seam and is_v_seam:
                # 4-way welded intersection ESD grounding pin
                c_out = p_node
            elif is_h_seam:
                c_out = p_chamfer if lx in (0, 14) else p_seam
            elif is_v_seam:
                c_out = p_chamfer if ly in (0, 14) else p_seam
            elif (ly in (0, 14) and lx in (0, 14)):
                # Corner cushion around ESD grounding pin
                c_out = p_chamfer
            elif ly == 0:
                # Cleanroom overhead LED top-edge reflection along polymer tile upper rim
                if 3 <= lx <= 11:
                    c_out = p_spec if checker == 0 else p_glow
                else:
                    c_out = p_glow if checker == 0 else p_satin
            elif ly == 14:
                # Soft recessed lower edge cushion
                c_out = p_chamfer if (lx >= 11 or g < -0.05) else p_conc
            elif lx == 0:
                c_out = p_glow if (2 <= ly <= 9 and checker == 0) else p_satin
            elif lx == 14:
                c_out = p_chamfer if ly >= 11 else p_conc
            else:
                # Ultra-clean seamless epoxy-polymer tile interior with delicate anti-static fleck
                fleck_x = 4 + (th % 6)
                fleck_y = 5 + ((th >> 4) % 5)
                if lx in (fleck_x, fleck_x + 1) and ly == fleck_y:
                    c_out = p_cyan if lx == fleck_x else p_glow
                elif checker == 0:
                    if ly == 1 and 4 <= lx <= 10 and g > -0.05:
                        c_out = p_glow
                    elif g < -0.16:
                        c_out = p_conc
                    elif g > 0.16:
                        c_out = p_satin
                    else:
                        c_out = p_base
                else:
                    if ly == 1 and 4 <= lx <= 10 and g > 0.0:
                        c_out = p_satin
                    elif g < -0.15:
                        c_out = p_conc
                    elif g > 0.14:
                        c_out = p_cyan
                    else:
                        c_out = p_conc if g < 0.02 else p_base

            px[x, y] = c_out

    return im


# ==============================================================================
# Toroidal Seamless & Non-16px-Grid Verification + CLI Staging Gate
# ==============================================================================

def _verify_toroidal_and_nongrid(
    im: Image.Image,
    fname: str,
    l_fn: Callable[[int, int, int], float],
) -> tuple[float, float]:
    """Verify toroidal wrap continuity (63->0) and absence of 16px subtile grid lines."""
    px = im.load()
    l_grid = [[l_fn(*px[x, y][:3]) for x in range(64)] for y in range(64)]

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


META_V18: list[dict[str, object]] = [
    {
        "id": "hg-f18-ter-containment-tarmac",
        "name": "통제구역 전술 아스팔트 바닥",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["hunter-gate", "terrain", "tarmac", "asphalt", "containment", "tactical"],
        "description": "신축 줄눈과 미세 현무암·석영 골재 결을 살린 저대비 통제구역 중장비 전술 아스팔트 바닥 (64x64 심리스)",
    },
    {
        "id": "hg-f18-ter-crystal-cavern-floor",
        "name": "마정석 광산 점판암 바닥",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["hunter-gate", "terrain", "cavern", "slate", "mana-crystal", "dungeon"],
        "description": "비정형 다각형 청회색 동굴 점판암 암반 위로 은은한 쿨블루 마정석 광맥 입자가 박힌 광산 바닥 (64x64 심리스)",
    },
    {
        "id": "hg-f18-ter-guild-parquet-floor",
        "name": "길드 본부 흑단 우드 마루",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["hunter-gate", "terrain", "indoor", "parquet", "ebony", "wood-floor", "guild"],
        "description": "차분한 흑단·호두나무 광폭 마루와 슬레이트 인레이 이음매가 맞물린 길드 본부 집무실 바닥 (64x64 심리스)",
    },
    {
        "id": "hg-f18-ter-sterile-lab-floor",
        "name": "각성·치료센터 멸균 폴리머 바닥",
        "type": "terrain",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": ["hunter-gate", "terrain", "indoor", "lab", "medical", "sterile", "polymer"],
        "description": "정전기 방지(ESD) 코너 접지점과 열융착 줄눈을 갖춘 밝은 쿨그레이 각성·치료센터 멸균 폴리머 바닥 (64x64 심리스)",
    },
]


def main() -> int:
    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
    from objectgen_v2.palette import _rgb_to_oklab_l100, load_palette, verify_sprite

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    builders: list[tuple[str, Callable[[], Image.Image]]] = [
        ("hg-f18-ter-containment-tarmac.png", make_containment_tarmac),
        ("hg-f18-ter-crystal-cavern-floor.png", make_crystal_cavern_floor),
        ("hg-f18-ter-guild-parquet-floor.png", make_guild_parquet_floor),
        ("hg-f18-ter-sterile-lab-floor.png", make_sterile_lab_floor),
    ]

    allowed = load_palette(PALETTE_PATH)
    sig_params = inspect.signature(verify_sprite).parameters

    with tempfile.TemporaryDirectory(prefix="stage_v18_hunter_ter_") as tmp_s:
        stage_dir = Path(tmp_s)
        staged_paths: list[Path] = []

        for fname, fn in builders:
            im = fn()
            assert im.size == (64, 64), f"{fname}: expected (64, 64), got {im.size}"
            out_p = stage_dir / fname
            im.save(out_p, format="PNG")

            v_kwargs: dict[str, object] = {
                "forbid_pure_black": True,
                "max_oklab_dl": MAX_OKLAB_DL,
                "max_adj_dl": MAX_ADJ_DL,
            }
            if "terrain" in sig_params:
                v_kwargs["terrain"] = True

            rep = verify_sprite(out_p, allowed, **v_kwargs)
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
        cmd = [
            sys.executable,
            "-m",
            "objectgen_v2.cli",
            "verify",
            "--terrain",
            "--palette",
            str(PALETTE_PATH),
            "--no-pure-black",
            "--max-oklab-dl",
            str(MAX_OKLAB_DL),
            "--max-adj-dl",
            str(MAX_ADJ_DL),
            str(stage_dir),
        ]
        res = subprocess.run(cmd, cwd=str(ROOT), env=env, text=True, capture_output=True)
        sys.stdout.write(res.stdout)
        if res.stderr:
            sys.stderr.write(res.stderr)
        if res.returncode != 0 or "Summary: 4/4 PASS" not in res.stdout:
            raise RuntimeError(f"CLI verify did not pass 4/4 (rc={res.returncode})")

        # Atomic copy into PIECES_DIR (same-filesystem temp file + os.replace)
        for src in staged_paths:
            dst = PIECES_DIR / src.name
            tmp_dst = PIECES_DIR / f".tmp.{os.getpid()}.{src.name}"
            tmp_dst.write_bytes(src.read_bytes())
            os.replace(tmp_dst, dst)

        tmp_meta = OUT_ROOT / f".tmp.{os.getpid()}.meta_v18.json"
        tmp_meta.write_text(json.dumps(META_V18, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp_meta, META_PATH)

    print(f"Published 4/4 verified hunter-gate terrains -> {PIECES_DIR}")
    print(f"Wrote metadata -> {META_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
