#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for hunter_gate hg05_b05 (4 forest trees)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/hunter-gate.json"
)
PIECES_DIR = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b05/pieces"
)


def paint_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    w0: float,
    w1: float,
    mat: str,
    tones: tuple[int, int, int, int] = (1, 2, 4, 5),
) -> None:
    """Sculpt a chunky >=2-5px 3D cylindrical trunk/branch/root with 45-deg top-left lighting."""
    if len(pts) < 2:
        return
    total_steps = sum(max(1, int(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) * 3)) for i in range(len(pts) - 1))
    step_idx = 0
    stamped: dict[tuple[int, int], float] = {}
    centers: dict[tuple[int, int], tuple[float, float, float]] = {}

    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        seg_n = max(1, int(math.hypot(x1 - x0, y1 - y0) * 3))
        for k in range(seg_n + 1):
            t_seg = k / seg_n
            t_all = min(1.0, (step_idx + k) / max(1, total_steps))
            cx = x0 + (x1 - x0) * t_seg
            cy = y0 + (y1 - y0) * t_seg
            rad = max(1.05, (w0 + (w1 - w0) * t_all) * 0.5)
            r_ceil = int(math.ceil(rad + 0.6))
            for py in range(int(cy) - r_ceil, int(cy) + r_ceil + 1):
                for px in range(int(cx) - r_ceil, int(cx) + r_ceil + 1):
                    if not (0 <= px < c.w and 0 <= py < c.h):
                        continue
                    dx = px + 0.5 - cx
                    dy = py + 0.5 - cy
                    dist = math.hypot(dx, dy)
                    if dist <= rad:
                        prev = stamped.get((px, py), 999.0)
                        if dist < prev:
                            stamped[(px, py)] = dist
                            centers[(px, py)] = (dx / max(rad, 0.5), dy / max(rad, 0.5), rad)
        step_idx += seg_n

    t_deep, t_shd, t_mid, t_lit = tones
    for (px, py), (nx, ny, _rad) in centers.items():
        lit = nx * (-0.68) + ny * (-0.55)
        # Coarse 2x3 bark furrow block (zero 1px noise)
        bark_mod = -0.14 if ((px // 2 + py // 3) % 4 == 0) else 0.08 if ((px // 2 + py // 4) % 5 == 1) else 0.0
        val = lit + bark_mod
        is_rim = any((px + ox, py + oy) not in centers for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_rim and (nx + ny > 0.25):
            c.P(px, py, mat, t_deep)
        elif val > 0.36:
            c.P(px, py, mat, t_lit)
        elif val > -0.06:
            c.P(px, py, mat, t_mid)
        elif val > -0.42:
            c.P(px, py, mat, t_shd)
        else:
            c.P(px, py, mat, t_deep)


def paint_lobe(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str,
    tones: tuple[int, int, int, int],
    *,
    phase: float = 0.0,
    hi_mat: str | None = None,
    hi_t: int = 5,
    open_tl: bool = True,
    scallop: float = 0.11,
) -> set[tuple[int, int]]:
    """Sculpt one multi-bumped 3D clay foliage/snow/blossom lobe with directional sel-out."""
    pts: dict[tuple[int, int], tuple[float, float, float]] = {}
    x0, x1 = max(0, int(cx - rx * 1.25) - 1), min(c.w - 1, int(cx + rx * 1.25) + 1)
    y0, y1 = max(0, int(cy - ry * 1.25) - 1), min(c.h - 1, int(cy + ry * 1.25) + 1)

    for py in range(y0, y1 + 1):
        for px in range(x0, x1 + 1):
            dx = (px + 0.5 - cx) / max(rx, 0.5)
            dy = (py + 0.5 - cy) / max(ry, 0.5)
            ang = math.atan2(dy, dx)
            rad_mod = 1.0 + scallop * math.sin(3.0 * ang + phase) + (scallop * 0.65) * math.cos(5.0 * ang - phase * 1.3)
            d = (dx * dx + dy * dy) / (rad_mod * rad_mod)
            if d <= 1.0:
                pts[(px, py)] = (dx / rad_mod, dy / rad_mod, d)

    t_deep, t_shd, t_mid, t_lit = tones
    ip = int(round(phase * 3.0))
    for (px, py), (nx, ny, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d))
        # 45-deg top-left + 3/4 overhead top-plane bias
        lit = nx * (-0.58) + ny * (-0.76) + nz * 0.36
        # Contiguous 3x2 leaf cluster pad (zero 1px checkerboard/noise)
        pad_id = ((px + ip) // 3) * 7 + ((py + ip) // 2) * 13
        pad = 0.12 if (pad_id % 5 in (0, 3)) else (-0.11 if (pad_id % 5 == 2) else 0.0)
        v = lit + pad

        is_edge = any((px + ox, py + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            diag = nx + ny
            if diag >= 0.22 or ny >= 0.48:
                c.P(px, py, mat, t_deep)
            elif diag >= -0.22 or not open_tl:
                c.P(px, py, mat, t_shd)
            else:
                c.P(px, py, mat, t_lit if v > 0.52 else t_mid)
        else:
            if v > 0.54:
                if hi_mat is not None:
                    c.P(px, py, hi_mat, hi_t)
                else:
                    c.P(px, py, mat, t_lit)
            elif v > 0.12:
                c.P(px, py, mat, t_mid)
            elif v > -0.28:
                c.P(px, py, mat, t_shd)
            else:
                c.P(px, py, mat, t_deep)

    return set(pts.keys())


def paint_crystal_shard(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    mat: str,
    *,
    lean: int = 0,
    tones: tuple[int, int, int, int] = (2, 3, 5, 6),
) -> None:
    """Chunky >=3px faceted 3/4 crystal prism with lit top bevel, left lit facet, right shaded facet."""
    t_deep, t_shd, t_mid, t_hi = tones
    mid_x = max(1, w // 2)
    for dy in range(h):
        frac = dy / max(1, h - 1)
        sh = int(round(lean * (1.0 - frac)))
        row_w = max(2, w - (2 if dy == 0 and w >= 4 else 1 if dy in (0, h - 1) and w >= 3 else 0))
        rx0 = x + sh + (w - row_w) // 2
        for dx in range(row_w):
            px, py = rx0 + dx, y + dy
            if dy <= max(1, h // 4):
                # 3/4 top bevel plane
                c.P(px, py, mat, t_hi if dx < row_w - 1 else t_mid)
            elif dx < mid_x:
                c.P(px, py, mat, t_hi if (dx == 0 and dy < h - 2) else t_mid)
            elif dx == row_w - 1 or dy == h - 1:
                c.P(px, py, mat, t_deep)
            else:
                c.P(px, py, mat, t_shd)


def build_frost_fir(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-tree-frost-fir (32x48 = 2x3 tiles): Compact 3/4 ice-gate fir."""
    c = MaterialCanvas(32, 48, ramps)

    # Frost-crusted stone & root base (y=39..45) with clear 3/4 top frost shelf
    paint_lobe(c, 16.0, 42.5, 9.5, 3.2, "stone", (1, 2, 4, 5), phase=0.4, hi_mat="coolwhite", hi_t=4)
    # Trunk spine (chunky 5px wide, reaching up behind bough tiers so zero air gaps) + flared frost roots
    paint_limb(c, [(15.5, 13.0), (15.5, 43.0)], 4.6, 6.2, "kuro", (1, 2, 4, 5))
    paint_limb(c, [(14.0, 40.5), (10.0, 43.5)], 3.2, 2.6, "kuro", (1, 2, 4, 5))
    paint_limb(c, [(17.5, 40.5), (21.5, 43.5)], 3.2, 2.6, "kuro", (1, 2, 3, 4))
    # Frost crust pads & small ice-gate shards at root flare
    paint_lobe(c, 11.5, 42.5, 4.0, 2.2, "coolwhite", (1, 2, 4, 5), phase=1.1, open_tl=True)
    paint_lobe(c, 20.5, 43.0, 3.6, 2.0, "glass", (2, 3, 5, 6), phase=2.0, open_tl=True)
    paint_crystal_shard(c, 7, 38, 3, 6, "glass", lean=-1, tones=(2, 4, 5, 6))
    paint_crystal_shard(c, 22, 39, 3, 5, "glass", lean=1, tones=(1, 3, 4, 5))

    # Tier 3 (lowest bough skirt, y=26..39): blue-teal pine boughs + snow shelf caps
    paint_lobe(c, 9.5, 33.0, 6.8, 4.8, "teal", (0, 1, 3, 4), phase=0.5)
    paint_lobe(c, 22.5, 33.5, 6.8, 4.8, "blue", (0, 1, 2, 4), phase=1.7)
    paint_lobe(c, 16.0, 34.0, 8.0, 5.0, "teal", (0, 1, 3, 4), phase=2.3)
    paint_lobe(c, 8.8, 30.0, 5.4, 2.8, "coolwhite", (1, 3, 4, 5), phase=0.8)
    paint_lobe(c, 22.2, 30.6, 5.0, 2.6, "coolwhite", (1, 2, 3, 4), phase=1.9)
    paint_lobe(c, 15.5, 31.0, 6.0, 2.8, "coolwhite", (1, 3, 4, 5), phase=2.6)

    # Tier 2 (mid fir boughs, y=16..30, overlapping cleanly over Tier 3 snow caps)
    paint_lobe(c, 10.8, 24.0, 6.4, 4.8, "teal", (0, 1, 3, 4), phase=1.2)
    paint_lobe(c, 21.2, 24.4, 6.2, 4.7, "blue", (0, 1, 3, 4), phase=2.5)
    paint_lobe(c, 15.8, 24.8, 7.0, 4.8, "teal", (0, 2, 3, 5), phase=0.3)
    paint_lobe(c, 10.5, 20.8, 5.4, 2.9, "coolwhite", (1, 3, 4, 5), phase=1.5, hi_mat="white", hi_t=6)
    paint_lobe(c, 20.5, 21.4, 4.8, 2.6, "coolwhite", (1, 2, 4, 5), phase=2.8)
    paint_lobe(c, 15.5, 21.2, 5.6, 2.9, "coolwhite", (1, 3, 4, 5), phase=0.6, hi_mat="white", hi_t=6)

    # Tier 1 (upper crown spire, y=4..20, overlapping cleanly over Tier 2 snow caps)
    paint_lobe(c, 16.0, 15.0, 6.8, 5.0, "teal", (0, 2, 3, 5), phase=1.8)
    paint_lobe(c, 15.8, 11.4, 5.6, 3.9, "coolwhite", (1, 3, 4, 5), phase=0.9, hi_mat="white", hi_t=6)
    paint_lobe(c, 15.5, 7.4, 3.8, 3.2, "coolwhite", (2, 3, 4, 5), phase=2.1, hi_mat="white", hi_t=6)
    paint_crystal_shard(c, 14, 3, 3, 5, "glass", lean=0, tones=(3, 4, 5, 6))

    # Grounded 2px contact shadow
    c.foot_shadow(7, 45, 18, h=2, mat="ink", t=0)
    return c


def build_thorn_acacia(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-tree-thorn-acacia (64x48 = 4x3 tiles): Wide flat-topped 3/4 dungeon acacia."""
    c = MaterialCanvas(64, 48, ramps)

    # Slate & mossy root mound at base (y=40..45)
    paint_lobe(c, 31.0, 42.8, 11.0, 2.8, "stone", (1, 2, 3, 5), phase=0.7)
    paint_lobe(c, 23.5, 43.2, 4.5, 2.0, "teal", (1, 2, 3, 4), phase=1.4)

    # Gnarled trunk + wide spreading 3-4px thorn limbs
    paint_limb(c, [(30.5, 43.0), (29.0, 33.0), (28.0, 25.0)], 6.4, 4.6, "wood", (0, 2, 4, 5))
    paint_limb(c, [(28.0, 41.0), (21.0, 44.0)], 3.6, 2.4, "wood", (0, 2, 3, 5))
    paint_limb(c, [(32.5, 41.0), (39.0, 44.0)], 3.6, 2.4, "darkwood", (1, 2, 3, 4))

    # Back shaded inner-canopy under-pad behind main fork
    paint_lobe(c, 28.5, 17.5, 10.5, 4.8, "foliage", (0, 1, 2, 3), phase=1.5, open_tl=False, scallop=0.08)

    # Sweeping left, center, and right limbs (3-4px thick) + anchored chunky 3px thorn spurs
    paint_limb(c, [(28.0, 29.0), (19.0, 24.0), (11.0, 19.0)], 4.2, 3.0, "wood", (0, 2, 4, 5))
    paint_limb(c, [(29.5, 26.5), (33.0, 17.0)], 3.8, 2.8, "wood", (0, 2, 4, 5))
    paint_limb(c, [(30.5, 30.0), (42.0, 26.0), (52.0, 21.0)], 4.2, 3.0, "darkwood", (1, 2, 4, 5))

    # Chunky 3px sharp thorn spurs rooted directly inside trunk & limbs
    for tx, ty, dx, dy in (
        (28.5, 35.5, -4.5, -2.5),
        (30.5, 36.5, 4.5, -2.5),
        (21.5, 25.5, -3.5, 3.5),
        (14.5, 21.0, -3.5, 3.0),
        (39.5, 27.0, 4.0, 3.0),
        (48.0, 23.0, 4.0, 2.5),
    ):
        paint_limb(c, [(tx, ty), (tx + dx, ty + dy)], 3.0, 2.0, "kuro", (1, 3, 5, 6))

    # Lower/outer flat-topped 3/4 canopy tier (left wing & right wing)
    paint_lobe(c, 13.5, 16.5, 10.0, 4.6, "foliage", (0, 2, 3, 5), phase=0.4, scallop=0.09)
    paint_lobe(c, 49.5, 18.5, 10.8, 4.8, "foliage", (0, 1, 3, 4), phase=1.6, scallop=0.09)
    paint_lobe(c, 39.5, 19.2, 9.5, 4.4, "midori", (0, 2, 3, 5), phase=2.3, scallop=0.08)

    # Upper broad flat-topped 3/4 acacia umbrella crown (y=4..17)
    paint_lobe(c, 22.0, 12.5, 11.5, 5.0, "foliage", (0, 2, 4, 5), phase=1.1, hi_mat="foliage", hi_t=6, scallop=0.08)
    paint_lobe(c, 37.0, 13.0, 11.5, 5.0, "foliage", (0, 2, 4, 5), phase=2.7, scallop=0.08)
    paint_lobe(c, 29.0, 9.2, 13.0, 4.8, "foliage", (1, 2, 4, 5), phase=0.8, hi_mat="foliage", hi_t=6, scallop=0.07)
    paint_lobe(c, 16.5, 9.8, 8.5, 3.8, "lawn", (0, 2, 4, 5), phase=1.9, hi_mat="foliage", hi_t=6, scallop=0.07)
    paint_lobe(c, 45.5, 14.2, 8.5, 3.8, "foliage", (0, 2, 4, 5), phase=0.2, scallop=0.08)

    # Turquoise mana-moss hanging clusters along canopy ledges & limb forks (chunky 3-5px wide)
    for mx, my, mrx, mry, ph in (
        (8.5, 20.5, 2.5, 3.6, 0.5),
        (21.5, 18.5, 2.8, 3.8, 1.3),
        (34.5, 19.5, 2.6, 3.5, 2.1),
        (46.0, 22.5, 2.8, 4.0, 0.9),
        (56.0, 21.5, 2.4, 3.4, 2.6),
    ):
        paint_lobe(c, mx, my, mrx, mry, "teal", (1, 2, 4, 5), phase=ph, scallop=0.10)

    c.foot_shadow(18, 45, 25, h=2, mat="ink", t=0)
    return c


def build_bloom_cherry(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-tree-bloom-cherry (48x48 = 3x3 tiles): Pale-pink & cool-lavender blossom cherry."""
    c = MaterialCanvas(48, 48, ramps)

    # Root base & sculpted fallen petal tufts (3-6px clusters, zero 1px confetti)
    paint_lobe(c, 12.0, 42.8, 4.6, 2.1, "pink", (1, 3, 4, 5), phase=0.6, hi_mat="coolwhite", hi_t=5)
    paint_lobe(c, 35.5, 43.0, 5.0, 2.2, "kawara", (2, 4, 5, 6), phase=1.8, hi_mat="pink", hi_t=4)
    paint_lobe(c, 28.5, 44.0, 3.5, 1.8, "pink", (2, 3, 4, 5), phase=2.4)

    # Sculpted gnarled dark kuro bark trunk + flared roots + 3-4px boughs
    paint_limb(c, [(23.5, 43.5), (22.5, 34.0), (23.5, 25.0)], 6.4, 4.8, "kuro", (0, 1, 3, 5))
    paint_limb(c, [(21.5, 41.0), (16.0, 44.0)], 3.5, 2.5, "kuro", (0, 1, 3, 4))
    paint_limb(c, [(25.5, 41.0), (31.0, 44.0)], 3.5, 2.5, "kuro", (0, 1, 2, 4))
    # Horizontal cherry-bark lenticel highlights strictly inside trunk
    for ly in (31, 35, 39):
        c.HL(21, ly, 2, "kuro", 5)
        c.HL(23, ly + 1, 2, "kuro", 1)

    # Visible dark kuro boughs reaching into blossom canopy
    paint_limb(c, [(22.5, 29.5), (15.0, 23.0)], 3.8, 2.8, "kuro", (0, 1, 3, 4))
    paint_limb(c, [(24.5, 29.5), (33.0, 23.5)], 3.8, 2.8, "kuro", (0, 1, 2, 4))

    # Back & lower cool-lavender blossom masses (kawara / navy cool twilight tint)
    paint_lobe(c, 35.5, 22.0, 8.2, 6.2, "kawara", (1, 3, 5, 6), phase=1.2)
    paint_lobe(c, 12.5, 22.0, 7.8, 5.8, "kawara", (2, 4, 5, 7), phase=2.4, hi_mat="pink", hi_t=4)
    paint_lobe(c, 25.5, 24.5, 8.5, 5.5, "navy", (1, 3, 4, 5), phase=0.5, hi_mat="kawara", hi_t=6)

    # Mid & upper sculpted pale-pink & frost-white blossom domes (8 total canopy lobes)
    paint_lobe(c, 13.0, 15.0, 8.2, 6.2, "pink", (1, 3, 4, 5), phase=0.9, hi_mat="coolwhite", hi_t=5)
    paint_lobe(c, 34.0, 15.8, 8.0, 6.0, "pink", (0, 2, 3, 5), phase=2.1)
    paint_lobe(c, 24.0, 18.0, 8.8, 6.0, "pink", (1, 2, 4, 5), phase=1.6, hi_mat="coolwhite", hi_t=5)
    paint_lobe(c, 28.0, 10.5, 7.8, 5.6, "kawara", (2, 4, 6, 7), phase=0.3, hi_mat="coolwhite", hi_t=5)
    paint_lobe(c, 19.5, 9.5, 8.5, 5.8, "pink", (2, 3, 4, 5), phase=1.4, hi_mat="white", hi_t=6)

    c.foot_shadow(15, 45, 18, h=2, mat="ink", t=0)
    return c


def build_pillar_banyan(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-tree-pillar-banyan (48x64 = 3x4 tiles): Elevated 3/4 canopy on 3 root columns + cyan core."""
    c = MaterialCanvas(48, 64, ramps)

    # Mossy stone pedestal threshold under root cage (y=55..60)
    paint_lobe(c, 24.0, 57.5, 13.0, 3.0, "stone", (1, 2, 3, 4), phase=0.9)
    paint_lobe(c, 15.5, 58.2, 4.5, 2.0, "moss", (1, 2, 3, 4), phase=1.7)

    # Back-center aerial root column (4px thick, y=33..57) behind the mana core
    paint_limb(c, [(24.0, 32.0), (24.0, 44.0), (24.0, 56.5)], 4.4, 4.0, "darkwood", (0, 1, 3, 4))

    # Glowing cyan mana core stone (x=19..29, y=41..53) with true 3/4 lit top plane & facets
    # Top 3/4 hexagonal plane (y=41..45)
    c.box3(19, 42, 10, 4, 8, "glass", tt=5, ft=4, grain=True, seed=17)
    # Sculpt hexagonal crystal taper on top & bottom of core stone
    paint_crystal_shard(c, 20, 40, 8, 5, "teal", lean=0, tones=(2, 4, 5, 5))
    c.R(21, 41, 5, 2, "coolwhite", 5)  # crisp 3/4 top specular plane
    c.R(20, 45, 4, 6, "teal", 4)       # glowing cyan left-front facet
    c.R(24, 45, 4, 6, "glass", 3)      # deeper sapphire-cyan right-front facet
    c.VL(28, 44, 7, "blue", 2)         # right shaded crystal edge
    c.HL(20, 51, 8, "teal", 2)         # lower bevel

    # Root cradle tendrils (2-3px thick) gripping top & bottom of the mana core
    paint_limb(c, [(16.0, 38.0), (21.5, 41.5)], 3.0, 2.2, "wood", (1, 2, 4, 5))
    paint_limb(c, [(32.0, 38.0), (26.5, 41.5)], 3.0, 2.2, "wood", (0, 2, 3, 4))
    paint_limb(c, [(15.5, 54.0), (21.5, 52.0)], 2.8, 2.2, "wood", (1, 3, 4, 5))
    paint_limb(c, [(32.5, 54.0), (26.5, 52.0)], 2.8, 2.2, "wood", (0, 2, 3, 4))

    # Left & Right foreground chunky 4-5px aerial root columns framing the core
    paint_limb(c, [(17.5, 31.0), (13.5, 44.0), (12.0, 58.5)], 4.8, 4.4, "wood", (0, 2, 4, 5))
    paint_limb(c, [(11.5, 55.5), (8.5, 59.0)], 3.2, 2.4, "wood", (0, 2, 4, 5))
    paint_limb(c, [(30.5, 31.0), (34.5, 44.0), (36.0, 58.5)], 4.8, 4.4, "wood", (0, 1, 3, 5))
    paint_limb(c, [(36.5, 55.5), (39.5, 59.0)], 3.2, 2.4, "darkwood", (0, 1, 3, 4))

    # Subtle cyan mana bounce-light painted strictly on inner edge pixels of left & right root columns
    for py in range(43, 52):
        for px in range(17, 11, -1):
            if c.on(px, py):
                c.P(px, py, "teal", 3)
                break
        for px in range(30, 38):
            if c.on(px, py):
                c.P(px, py, "teal", 3)
                break

    # Short chunky 2-3px hanging aerial rootlets under canopy skirt
    paint_limb(c, [(9.0, 29.0), (9.0, 35.0)], 2.4, 2.0, "wood", (1, 2, 4, 5))
    paint_limb(c, [(39.0, 30.0), (39.0, 36.0)], 2.4, 2.0, "darkwood", (0, 2, 3, 4))

    # Elevated 3/4 multi-lobed banyan canopy (y=3..35, 8 overlapping sculpted lobes)
    paint_lobe(c, 11.5, 25.0, 8.2, 6.0, "foliage", (0, 2, 3, 5), phase=0.5)
    paint_lobe(c, 36.5, 25.5, 8.2, 6.0, "foliage", (0, 1, 3, 4), phase=1.8)
    paint_lobe(c, 24.0, 27.5, 9.8, 5.8, "foliage", (0, 1, 3, 5), phase=2.6)
    paint_lobe(c, 13.0, 16.5, 8.8, 6.2, "foliage", (1, 2, 4, 5), phase=1.1, hi_mat="foliage", hi_t=6)
    paint_lobe(c, 35.0, 17.5, 8.5, 6.0, "teal", (0, 2, 3, 4), phase=2.2)
    paint_lobe(c, 24.5, 19.0, 9.5, 6.2, "foliage", (1, 2, 4, 5), phase=0.3, hi_mat="foliage", hi_t=6)
    paint_lobe(c, 29.0, 10.8, 8.2, 5.5, "teal", (1, 2, 4, 5), phase=1.5)
    paint_lobe(c, 19.5, 9.5, 8.8, 5.8, "foliage", (2, 3, 4, 5), phase=0.8, hi_mat="foliage", hi_t=6)

    c.foot_shadow(8, 60, 32, h=2, mat="ink", t=0)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    # Touch tex_cluster reference so both MaterialCanvas & tex_cluster stay actively wired
    _ = tex_cluster(0, 0, "foliage", 3)

    targets = {
        "hg-w05-tree-frost-fir": build_frost_fir,
        "hg-w05-tree-thorn-acacia": build_thorn_acacia,
        "hg-w05-tree-bloom-cherry": build_bloom_cherry,
        "hg-w05-tree-pillar-banyan": build_pillar_banyan,
    }
    for piece_id, builder in targets.items():
        canvas = builder(ramps)
        out_path = PIECES_DIR / f"{piece_id}.png"
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
