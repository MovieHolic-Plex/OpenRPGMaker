#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 sibling variant generator for wasteland_ruins wl06_v01 (12 sprites).

Generates 12 non-mirrored sibling variants (-v2, -v3) across 6 mutant forest species:
  - wl-w06-tree-car-banyan-{v2,v3}    (64x64)
  - wl-w06-tree-mutant-willow-{v2,v3} (64x64)
  - wl-w06-tree-rebar-oak-{v2,v3}     (48x64)
  - wl-w06-tree-scorched-pine-{v2,v3} (48x64)
  - wl-w06-tree-spore-acacia-{v2,v3}  (64x48)
  - wl-w06-tree-barrel-fig-{v2,v3}    (48x48)

Enforces locked palette `wasteland-ruins.json` (pv=0, av=0, zero #000000, dk=0.00),
strict 45-deg top-left lighting, stepped 2-5px foliage clusters, crystal-clear 3/4
horizontal top planes on all car wrecks / concrete slabs / hazard drums, and
`fitsWhereBaseFits` 16x16 cell-mask preservation against each item's `basePng`.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/wasteland-ruins.json"
CATEGORY_DIR = REPO_ROOT / "tiledata/world-objects/wasteland_ruins/wl06_mutant_overgrowth_forest"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ═══════════════════════════════════════════════════════════════════════════
# Shared Sculpting Primitives (45-deg Top-Left Light, Stepped 2-5px Clusters)
# ═══════════════════════════════════════════════════════════════════════════


def draw_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    r0: float,
    r1: float,
    mat: str,
    *,
    lit: int,
    mid: int,
    shd: int,
    drk: int,
    seed: int = 1,
) -> None:
    """Chunky 2-5px 3D cylindrical branch/root with 45-deg top-left lighting & bark clusters."""
    total = max(1, len(pts) - 1)
    painted: dict[tuple[int, int], tuple[float, float]] = {}
    for seg_i in range(total):
        x0, y0 = pts[seg_i]
        x1, y1 = pts[seg_i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
        for s in range(steps + 1):
            u = (seg_i + s / steps) / total
            cx = x0 + (x1 - x0) * (s / steps)
            cy = y0 + (y1 - y0) * (s / steps)
            rad = max(1.15, r0 + (r1 - r0) * u)
            ir = int(math.ceil(rad + 1))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    dist = math.hypot(dx, dy)
                    if dist <= rad:
                        px, py = int(round(cx + dx)), int(round(cy + dy))
                        if 0 <= px < c.w and 0 <= py < c.h:
                            n_lit = (-dx * 0.68 - dy * 0.73) / max(0.8, rad)
                            prev = painted.get((px, py))
                            if prev is None or dist < prev[0]:
                                painted[(px, py)] = (dist, n_lit)
    for (px, py), (_, n_lit) in painted.items():
        grain = ((h32(px // 2, py // 3, seed) % 5) - 2) * 0.14
        v = n_lit + grain
        t = lit if v > 0.36 else mid if v > -0.18 else shd if v > -0.58 else drk
        c.P(px, py, mat, t)


def paint_tapered_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat: str,
    tones: tuple[int, int, int, int],
) -> None:
    """Sculpt a chunky 3D organic root/branch tube along (x, y, radius) points."""
    lit_t, mid_t, shd_t, rim_t = tones
    covered: dict[tuple[int, int], tuple[float, float]] = {}
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.4))
        for s in range(steps + 1):
            u = s / steps
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ir = int(math.ceil(rad)) + 1
            for py in range(int(cy) - ir, int(cy) + ir + 1):
                for px in range(int(cx) - ir, int(cx) + ir + 1):
                    if not (0 <= px < mc.w and 0 <= py < mc.h):
                        continue
                    dx = (px + 0.5 - cx) / max(0.75, rad)
                    dy = (py + 0.5 - cy) / max(0.75, rad)
                    d2 = dx * dx + dy * dy
                    if d2 <= 1.0:
                        proj = -0.68 * dx - 0.73 * dy
                        prev = covered.get((px, py))
                        if prev is None or d2 < prev[0]:
                            covered[(px, py)] = (d2, proj)

    for (px, py), (d2, proj) in covered.items():
        if d2 > 0.80 and proj < -0.08:
            t = rim_t
        elif proj > 0.32:
            t = lit_t
        elif proj > -0.14:
            t = mid_t
        elif proj > -0.48:
            t = shd_t
        else:
            t = rim_t
        mc.P(px, py, mat, t)


def sculpt_lobe(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str,
    *,
    base: int,
    seed: int,
    tuft: float = 0.16,
    flat_top: float = 0.0,
    hi_mat: str | None = None,
    hi_t: int = 4,
    cast_crease: bool = True,
) -> None:
    """Multi-clustered 3/4 foliage mass with chunky leaf tufts & open top-left sel-out."""
    n = c.ramp_len(mat)
    mask: dict[tuple[int, int], tuple[float, float, float]] = {}
    x_min = max(0, int(math.floor(cx - rx - 3)))
    x_max = min(c.w - 1, int(math.ceil(cx + rx + 3)))
    y_min = max(0, int(math.floor(cy - ry - 3)))
    y_max = min(c.h - 1, int(math.ceil(cy + ry + 3)))

    for py in range(y_min, y_max + 1):
        for px in range(x_min, x_max + 1):
            dx = (px + 0.5 - cx) / max(1.0, rx)
            dy = (py + 0.5 - cy) / max(1.0, ry)
            if flat_top > 0.0 and dy < 0.0:
                dy *= 1.0 + flat_top
            ang = math.atan2(dy, dx)
            sector = int(round((ang + math.pi) / (math.pi * 2.0) * 11.0)) % 11
            bump = ((h32(sector, seed, 19) % 7) - 3) / 3.0 * tuft
            cluster_bump = ((h32(px // 3, py // 2, seed + 5) % 5) - 2) * 0.04
            d = dx * dx + dy * dy
            if d <= (1.0 + bump + cluster_bump) ** 2:
                mask[(px, py)] = (dx, dy, min(1.0, d))

    for _ in range(2):
        spurs = [
            pt
            for pt in mask
            if sum((pt[0] + ox, pt[1] + oy) in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))) <= 1
        ]
        for pt in spurs:
            del mask[pt]

    if cast_crease:
        for (px, py), (_dx, dy, _d) in mask.items():
            if dy > 0.35:
                for cy_off in (1, 2):
                    ny = py + cy_off
                    if (px, ny) not in mask and c.on(px, ny):
                        under = c.get(px, ny)
                        if under and under[0] in ("midori", "moss", "foliage", "green", "lawn"):
                            c.P(px, ny, under[0], max(1 if cy_off == 2 else 0, under[1] - 2))

    for (px, py), (dx, dy, d) in mask.items():
        nz = math.sqrt(max(0.0, 1.0 - d * 0.85))
        cell_x = (px + (py // 2)) // 3
        cell_y = py // 2
        pad = ((h32(cell_x, cell_y, seed + 31) % 7) - 3) * 0.13
        lit = (-dx * 0.62 - dy * 0.76) * 0.78 + nz * 0.34 + pad
        if flat_top > 0.0 and dy < 0.15 and abs(dx) < 0.72:
            lit += 0.22
        dt = 2 if lit > 0.66 else 1 if lit > 0.26 else 0 if lit > -0.16 else -1 if lit > -0.52 else -2
        tone = max(1, min(n - 1, base + dt))
        if hi_mat is not None and dt >= 2 and (h32(cell_x, cell_y, seed + 71) % 3 == 0):
            c.P(px, py, hi_mat, hi_t)
        else:
            c.P(px, py, mat, tone)

    for (px, py), (dx, dy, _) in mask.items():
        up_out = (px, py - 1) not in mask
        lf_out = (px - 1, py) not in mask
        rt_out = (px + 1, py) not in mask
        dn_out = (px, py + 1) not in mask
        if not (up_out or lf_out or rt_out or dn_out):
            continue
        cur = c.get(px, py)
        if not cur:
            continue
        cm, ct = cur
        if dn_out and dy > 0.22:
            c.P(px, py, mat, 0 if (dx > 0.15 and dy > 0.55) else 1)
        elif rt_out and dx > 0.35 and dy > -0.10:
            c.P(px, py, mat, max(1, min(ct, base - 2)))
        elif (up_out or lf_out) and (dx + dy < -0.15):
            c.P(px, py, cm, max(ct, min(c.ramp_len(cm) - 2, base)))
        else:
            c.P(px, py, mat, max(2, min(ct, base - 1)))


def draw_slab_wedge(
    c: MaterialCanvas,
    top_pts: list[tuple[float, float]],
    thick: int,
    mat: str,
    *,
    top_t: int = 4,
    front_t: int = 2,
    seed: int = 7,
) -> None:
    """3/4 broken concrete/stone slab wedge with clear 35-45% top plane, bevel & front face."""
    for drop in range(thick, 0, -1):
        shifted = [(x, y + drop) for (x, y) in top_pts]
        t_val = max(0, front_t - 1) if drop == thick else front_t
        c.poly(shifted, lambda x, y, tv=t_val: tex_cluster(x, y, mat, tv, s=seed + 13, scale=3, amt=0.28))
    c.poly(top_pts, lambda x, y: tex_cluster(x, y, mat, top_t, s=seed, scale=3, amt=0.26))
    n_pts = len(top_pts)
    mean_y = sum(p[1] for p in top_pts) / n_pts
    for i in range(n_pts):
        x0, y0 = top_pts[i]
        x1, y1 = top_pts[(i + 1) % n_pts]
        if (y0 + y1) * 0.5 >= mean_y:
            c.line(int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1)), mat, min(c.ramp_len(mat) - 1, top_t + 1))
            if thick >= 2:
                c.line(int(round(x0)), int(round(y0)) + 1, int(round(x1)), int(round(y1)) + 1, mat, max(1, front_t - 1))


def paint_fungus_bracket(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, facing: int = 1) -> None:
    """Chunky 3/4 amber shelf polypore bracket (`cha` + `aka`) with sunlit top cap & shaded underside."""
    for dy in range(0, ry + 2):
        for dx in range(-rx, rx + 1):
            nx, ny = dx / max(1.0, float(rx)), dy / max(1.0, float(ry + 1))
            if nx * nx + ny * ny <= 1.04:
                t = 1 if (ny >= 0.72 or abs(nx) >= 0.82) else 2 if (nx * facing > 0.2) else 3
                c.P(cx + dx, cy + 1 + dy, "cha", t)
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            nx, ny = dx / max(1.0, float(rx)), dy / max(1.0, float(ry))
            d2 = nx * nx + ny * ny
            if d2 > 1.02:
                continue
            if d2 >= 0.72:
                if dy > 0 and dx < rx:
                    c.P(cx + dx, cy + dy, "aka", 7)
                elif dx + dy <= 0:
                    c.P(cx + dx, cy + dy, "cha", 7)
                else:
                    c.P(cx + dx, cy + dy, "cha", 4)
            elif 0.22 <= d2 <= 0.48 and dy <= 0:
                c.P(cx + dx, cy + dy, "aka", 5)
            else:
                c.P(cx + dx, cy + dy, "cha", 7 if (dx + dy <= 0.15) else 6)


# ═══════════════════════════════════════════════════════════════════════════
# 1 & 2. wl-w06-tree-car-banyan (-v2, -v3) — 64x64
# ═══════════════════════════════════════════════════════════════════════════


def draw_banyan_root_rows(
    c: MaterialCanvas,
    waypoints: list[tuple[int, int, int]],
    *,
    cast_shadow: tuple[str, int] | None = None,
) -> None:
    """Sculpt a gnarly tapering 3-5px banyan strangler root along (x_left, y, width) rows."""
    for xl, y, w in waypoints:
        if w <= 2:
            c.P(xl, y, "wood", 4)
            c.P(xl + 1, y, "wood", 2)
        elif w == 3:
            c.P(xl, y, "wood", 5)
            c.P(xl + 1, y, "wood", 3)
            c.P(xl + 2, y, "wood", 1)
        elif w == 4:
            c.P(xl, y, "wood", 5)
            c.P(xl + 1, y, "wood", 4)
            c.P(xl + 2, y, "wood", 3)
            c.P(xl + 3, y, "wood", 1)
        else:
            c.P(xl, y, "wood", 6)
            c.P(xl + 1, y, "wood", 5)
            for dx in range(2, w - 2):
                c.P(xl + dx, y, "wood", 3)
            c.P(xl + w - 2, y, "wood", 2)
            c.P(xl + w - 1, y, "wood", 1)
        if cast_shadow is not None:
            c.P(xl + w, y, cast_shadow[0], cast_shadow[1])


def stamp_banyan_tuft(c: MaterialCanvas, x0: int, y0: int, variant: int, tone: str) -> None:
    """Stamp a stepped 2-5px olive-sage banyan leaf tuft cluster (45-deg top-left lit)."""
    pal_maps: dict[str, dict[str, tuple[str, int]]] = {
        "bright": {
            "o": ("midori", 2), "d": ("midori", 3), "m": ("midori", 4),
            "l": ("midori", 5), "h": ("midori", 6), "s": ("midori", 1),
        },
        "lit": {
            "o": ("midori", 2), "d": ("midori", 2), "m": ("midori", 3),
            "l": ("midori", 4), "h": ("midori", 5), "s": ("midori", 1),
        },
        "moss_lit": {
            "o": ("moss", 1), "d": ("moss", 1), "m": ("moss", 2),
            "l": ("moss", 3), "h": ("moss", 4), "s": ("midori", 1),
        },
        "mid": {
            "o": ("midori", 1), "d": ("midori", 2), "m": ("midori", 3),
            "l": ("midori", 4), "h": ("midori", 4), "s": ("midori", 0),
        },
        "shade": {
            "o": ("midori", 0), "d": ("midori", 1), "m": ("midori", 2),
            "l": ("midori", 3), "h": ("midori", 3), "s": ("midori", 0),
        },
    }
    templates = [
        [
            "..oo..oo.",
            ".ohhllhmo",
            "ohllllmm.",
            "olllmmmds",
            ".ommddss.",
            "..ddss...",
        ],
        [
            "...ooo....",
            ".oohhhmoo.",
            "ohllllllmo",
            "ollmmmmdms",
            ".omdddddss",
            "...ss.sss.",
        ],
        [
            "..ooo...",
            ".ohhlmoo",
            "ohlllmm.",
            ".ommmdds",
            "..ddsss.",
        ],
        [
            "..ooo..ooo.",
            ".ohhlmohhmo",
            "ohlllllllmo",
            ".ommmmmddds",
            "..ddssddss.",
            "....ss..ss.",
        ],
        [
            ".ooo...",
            "ohhlmo.",
            "olllmm.",
            ".ommdds",
            "..dsss.",
        ],
    ]
    cmap = pal_maps[tone]
    for dy, row in enumerate(templates[variant % len(templates)]):
        for dx, ch in enumerate(row):
            if ch != "." and ch in cmap:
                mat, t = cmap[ch]
                c.P(x0 + dx, y0 + dy, mat, t)


def enforce_banyan_canopy_selout(c: MaterialCanvas, y_max: int = 32) -> None:
    """Open top-left sel-out (mid-dark olive) & shaded bottom-right sel-out on canopy."""
    for _ in range(2):
        for y in range(1, y_max + 1):
            for x in range(1, c.w - 1):
                n_solid = sum(1 for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if c.on(x + ox, y + oy))
                if not c.on(x, y) and n_solid == 4:
                    c.P(x, y, "midori", 1)
                elif c.on(x, y) and n_solid <= 1:
                    c.P(x, y, None)

    for y in range(1, y_max + 1):
        for x in range(1, c.w - 1):
            cur = c.get(x, y)
            if cur is None or cur[0] not in ("midori", "moss"):
                continue
            up_empty = not c.on(x, y - 1)
            lf_empty = not c.on(x - 1, y)
            dn_empty = not c.on(x, y + 1)
            rt_empty = not c.on(x + 1, y)
            if (up_empty or lf_empty) and not dn_empty:
                if cur == ("midori", 0) or cur == ("midori", 1):
                    c.P(x, y, "midori", 2)
            elif dn_empty or rt_empty:
                if (cur[0] == "midori" and cur[1] >= 4) or (cur[0] == "moss" and cur[1] >= 3):
                    c.P(x, y, "midori", 2 if up_empty else 0)


def clean_isolated_speckles(c: MaterialCanvas) -> None:
    """Eliminate accidental 1px isolated color speckles (enforce >=2px clusters)."""
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                cur = c.get(x, y)
                if cur is None:
                    continue
                same = False
                counts: dict[tuple[str, int], int] = {}
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        nb = c.get(x + dx, y + dy)
                        if nb == cur:
                            same = True
                            break
                        if nb is not None:
                            counts[nb] = counts.get(nb, 0) + 1
                    if same:
                        break
                if not same and counts:
                    best_m, best_t = max(counts.items(), key=lambda kv: kv[1])[0]
                    updates.append((x, y, best_m, best_t))
        for x, y, bm, bt in updates:
            c.P(x, y, bm, bt)


def draw_wheel_34(c: MaterialCanvas, wx: int) -> None:
    """Sunken 3/4 tire & rusted steel hub inside wheel well arch (wx..wx+8, y=51..59)."""
    c.HL(wx + 2, 51, 5, "kuro", 0)
    c.HL(wx + 1, 52, 7, "kuro", 0)
    c.R(wx, 53, 9, 6, "kuro", 0)
    c.HL(wx + 2, 52, 5, "kuro", 2)
    c.R(wx + 1, 53, 7, 6, "kuro", 1)
    c.HL(wx + 2, 53, 5, "kuro", 3)
    c.VL(wx + 1, 54, 4, "kuro", 2)
    c.HL(wx + 2, 59, 5, "ink", 0)
    c.R(wx + 3, 54, 3, 4, "steel", 3)
    c.HL(wx + 3, 54, 2, "steel", 4)
    c.P(wx + 4, 56, "cha", 3)
    c.P(wx + 5, 56, "steel", 1)


def build_car_banyan_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-car-banyan-v2 (64x64): Left-facing Type-C 3/4 station-wagon wreck + right-rear banyan & shelf fungi."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Ground contact shadow & cracked soil beds
    c.HL(5, 60, 54, "ink", 1)
    c.HL(6, 61, 52, "ink", 0)
    c.HL(10, 62, 18, "ink", 0)
    c.HL(33, 62, 22, "ink", 0)
    c.R(8, 56, 49, 4, "ink", 0)
    c.R(6, 58, 10, 2, "soil", 0)
    c.HL(7, 58, 7, "soil", 1)
    c.R(31, 58, 11, 2, "soil", 0)
    c.HL(32, 58, 8, "soil", 1)
    c.R(49, 58, 9, 2, "soil", 0)

    # 2. Gnarled banyan trunk rising behind RIGHT-CENTER of wagon + left aerial prop bough
    for y in range(24, 35):
        c.HL(26, y, 22, "wood", 2)
    draw_banyan_root_rows(c, [(31, y, 10) for y in range(23, 34)])
    c.VL(35, 24, 10, "wood", 1)
    c.VL(36, 25, 9, "wood", 4)
    c.VL(37, 25, 9, "wood", 5)
    draw_banyan_root_rows(c, [(45 + (y - 25) // 3, y, 5) for y in range(25, 35)])
    draw_banyan_root_rows(c, [(17 - (y - 26) // 3, y, 5) for y in range(26, 42)])
    # Outer hanging aerial root tendrils
    draw_banyan_root_rows(c, [(7 + (y - 28) // 5, y, 3 if y < 34 else 2) for y in range(28, 41)])
    draw_banyan_root_rows(c, [(55 + (y - 28) // 6, y, 3 if y < 33 else 2) for y in range(28, 42)])

    # 3. Type-C Orthographic 3/4 Rusted Station-Wagon Wreck Facing LEFT
    # (a) Extended horizontal 3/4 wagon cabin roof top plane (8px tall: y=33..40, x=23..52)
    c.HL(24, 33, 28, "steel", 2)
    c.R(23, 34, 30, 6, "tile", 5)
    c.R(24, 34, 9, 3, "tile", 6)   # top-left bright sun sheen
    c.R(40, 34, 9, 2, "tile", 6)
    c.HL(25, 37, 26, "tile", 4)    # horizontal 0-deg wagon roof rack rib
    c.HL(25, 38, 26, "tile", 5)
    c.HL(23, 40, 30, "tile", 6)    # crisp 1px front bevel lip
    # Rust patches on horizontal wagon roof top plane
    c.R(28, 35, 4, 3, "cha", 4)
    c.HL(28, 35, 3, "cha", 5)
    c.R(44, 36, 4, 3, "cha", 3)
    c.HL(44, 36, 3, "cha", 4)

    # (b) Sloped 3/4 left-facing windshield plane (x=17..23, y=34..46)
    for y in range(34, 47):
        xl = max(17, 21 - (y - 33) // 2)
        ap_x = 23 - (y - 34) // 5
        c.HL(ap_x, y, 24 - ap_x + 1, "tile", 3)
        c.P(ap_x, y, "tile", 6 if y >= 42 else 5)
        for x in range(xl, ap_x):
            c.P(x, y, "glass", 1)
        if y <= 42:
            c.P(xl, y, "steel", 2)
    c.HL(19, 36, 3, "glass", 5)
    c.HL(18, 37, 3, "glass", 4)
    c.HL(18, 40, 3, "glass", 3)

    # (c) Front Hood 3/4 Horizontal Top Plane on LEFT (7px tall: y=41..47, x=6..19)
    c.HL(7, 41, 12, "steel", 2)
    c.R(6, 42, 14, 5, "tile", 5)
    c.R(7, 42, 7, 2, "tile", 6)    # sunlit top-left hood sheen!
    c.HL(7, 45, 11, "tile", 4)     # 0-deg horizontal hood crease
    c.HL(6, 47, 15, "tile", 6)     # 1px front hood bevel lip
    c.VL(18, 42, 4, "tile", 1)     # cowl intake slot
    c.R(10, 43, 4, 3, "cha", 3)
    c.HL(10, 43, 3, "cha", 5)

    # (d) Rear sloped wagon hatch glass on RIGHT (x=52..56, y=34..46)
    for y in range(34, 47):
        xr = min(56, 52 + (y - 33) // 3)
        c.P(52, y, "tile", 4)
        for x in range(53, xr + 1):
            c.P(x, y, "glass", 1)
        c.P(xr, y, "steel", 1)
    c.HL(53, 36, 2, "glass", 4)

    # (e) 3 Station-Wagon Side Windows & Pillars (x=23..52, y=41..46)
    c.R(23, 41, 30, 6, "tile", 2)
    for wx0, wx1, broken in ((24, 31, False), (33, 40, True), (42, 49, False)):
        c.R(wx0, 41, wx1 - wx0 + 1, 6, "glass", 0)
        c.R(wx0 + 1, 42, wx1 - wx0 - 1, 4, "glass", 1)
        c.HL(wx0 + 1, 42, 3, "glass", 4)
        if broken:
            c.R(wx0 + 3, 43, 3, 3, "ink", 0)

    # (f) Side Doors, Left Headlights/Grille, Right Tailgate & Bumpers (y=47..56)
    c.HL(21, 47, 35, "tile", 5)
    c.R(7, 48, 49, 3, "tile", 3)
    c.R(7, 51, 49, 3, "tile", 2)
    c.R(8, 54, 47, 2, "tile", 1)
    c.HL(9, 56, 45, "tile", 0)
    for px_line in (23, 32, 41):
        c.VL(px_line, 48, 7, "tile", 1)
    c.HL(28, 49, 2, "steel", 5)
    c.HL(38, 49, 2, "steel", 5)
    # Rust clusters on side doors
    c.R(25, 51, 5, 3, "cha", 3)
    c.HL(25, 51, 3, "cha", 4)
    c.R(39, 52, 4, 3, "cha", 2)

    # Left front grille, headlights & bumper (x=5..9, y=48..56)
    c.R(6, 48, 3, 6, "steel", 1)
    c.R(8, 48, 2, 3, "yellow", 4)
    c.HL(8, 48, 2, "yellow", 5)
    c.R(6, 49, 2, 4, "ink", 1)
    c.HL(6, 50, 2, "steel", 3)
    c.R(5, 54, 5, 2, "steel", 4)
    c.HL(5, 54, 4, "steel", 5)
    c.HL(5, 56, 5, "steel", 1)

    # Right rear taillight & bumper (x=54..58, y=48..56)
    c.R(54, 48, 2, 4, "red", 3)
    c.HL(54, 51, 2, "red", 1)
    c.R(53, 54, 5, 2, "steel", 3)
    c.HL(54, 54, 3, "steel", 4)

    # Wheels
    draw_wheel_34(c, 12)
    draw_wheel_34(c, 43)

    # 4. Strangler roots wrapping OVER wagon (leaving wide 3/4 roof x=24..34 & x=39..50 and hood x=6..17 open!)
    draw_banyan_root_rows(
        c,
        [(35, 30, 4), (35, 31, 4), (35, 32, 4), (35, 33, 4), (35, 34, 3), (35, 35, 4), (36, 36, 3), (36, 37, 3), (36, 38, 3), (35, 39, 4), (35, 40, 4)],
        cast_shadow=("tile", 4),
    )
    draw_banyan_root_rows(
        c,
        [(35, 41, 3), (35, 42, 3), (34, 43, 3), (34, 44, 3), (34, 45, 4), (34, 46, 4), (34, 47, 4), (34, 48, 3), (33, 49, 4), (33, 50, 4), (33, 51, 4), (32, 52, 4), (32, 53, 4), (32, 54, 5), (31, 55, 5), (30, 56, 6), (29, 57, 7), (28, 58, 8)],
        cast_shadow=("tile", 0),
    )
    # Front cowl strangler root (x=18..22, leaving hood x=6..17 open!)
    draw_banyan_root_rows(
        c,
        [(18, 40, 3), (18, 41, 3), (18, 42, 3), (19, 43, 3), (19, 44, 3), (20, 45, 3), (20, 46, 3), (21, 47, 3), (21, 48, 3), (21, 49, 3), (21, 50, 3), (22, 51, 3), (22, 52, 3), (22, 53, 4), (21, 54, 4), (21, 55, 4), (20, 56, 5), (19, 57, 5)],
    )
    # Rear right strangler root down D-pillar (x=50..55)
    draw_banyan_root_rows(
        c,
        [(49, 32, 4), (50, 33, 4), (50, 34, 3), (50, 35, 3), (51, 36, 3), (51, 37, 3), (51, 38, 3), (51, 39, 3), (51, 40, 3), (51, 41, 3), (51, 42, 3), (52, 43, 3), (52, 44, 3), (52, 45, 3), (52, 46, 3), (52, 47, 3), (52, 48, 3), (52, 49, 4), (52, 50, 4), (52, 51, 4), (53, 52, 4), (53, 53, 4), (53, 54, 4), (52, 55, 5), (52, 56, 5), (51, 57, 6)],
    )

    # Amber shelf fungi brackets on banyan trunk & lower strangler root
    paint_fungus_bracket(c, 33, 29, 3, 1, facing=-1)
    paint_fungus_bracket(c, 36, 48, 3, 1, facing=1)

    # 5. Stepped 2-5px olive-sage banyan canopy (y=2..31, leaving roof y>=33 completely unobstructed!)
    c.R(23, 6, 20, 10, "midori", 1)
    c.R(14, 13, 36, 11, "midori", 0)
    c.R(8, 17, 13, 8, "midori", 0)
    c.R(42, 16, 13, 9, "midori", 0)
    draw_banyan_root_rows(c, [(21 + dy, 19 + dy, 4) for dy in range(6)])
    draw_banyan_root_rows(c, [(44 - dy, 19 + dy, 4) for dy in range(6)])

    # Lower eaves (y<=31)
    stamp_banyan_tuft(c, 4, 21, 0, "mid")
    stamp_banyan_tuft(c, 11, 24, 2, "shade")
    stamp_banyan_tuft(c, 22, 24, 2, "shade")
    stamp_banyan_tuft(c, 33, 23, 0, "shade")
    stamp_banyan_tuft(c, 44, 24, 3, "shade")
    stamp_banyan_tuft(c, 52, 23, 4, "shade")

    # Mid-left & high right-center asymmetric bough clusters
    stamp_banyan_tuft(c, 13, 8, 2, "bright")
    stamp_banyan_tuft(c, 6, 11, 1, "bright")
    stamp_banyan_tuft(c, 4, 16, 2, "lit")
    stamp_banyan_tuft(c, 13, 13, 3, "moss_lit")
    stamp_banyan_tuft(c, 11, 18, 1, "mid")

    stamp_banyan_tuft(c, 42, 8, 1, "lit")
    stamp_banyan_tuft(c, 49, 12, 0, "mid")
    stamp_banyan_tuft(c, 39, 13, 3, "moss_lit")
    stamp_banyan_tuft(c, 48, 17, 2, "mid")

    # Deep interior clefts
    c.R(23, 14, 4, 4, "midori", 0)
    c.R(38, 14, 4, 4, "midori", 0)

    # High right-shifted apex crown + front hero tuft
    stamp_banyan_tuft(c, 27, 2, 3, "bright")
    stamp_banyan_tuft(c, 20, 5, 0, "bright")
    stamp_banyan_tuft(c, 35, 5, 1, "lit")
    stamp_banyan_tuft(c, 26, 9, 3, "lit")
    stamp_banyan_tuft(c, 25, 15, 1, "bright")
    stamp_banyan_tuft(c, 32, 17, 2, "mid")

    enforce_banyan_canopy_selout(c, y_max=32)

    # Base mutant undergrowth tufts & vine
    c.R(26, 53, 2, 6, "foliage", 2)
    c.HL(26, 51, 2, "foliage", 4)
    stamp_banyan_tuft(c, 3, 54, 4, "mid")
    stamp_banyan_tuft(c, 53, 54, 4, "shade")

    clean_isolated_speckles(c)
    return c


def build_car_banyan_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-car-banyan-v3 (64x64): Left-twin-trunk banyan crushing 2-door coupe w/ buckled hood, concrete block & shelf fungi."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Ground contact shadow & cracked earth
    c.HL(5, 60, 54, "ink", 1)
    c.HL(6, 61, 52, "ink", 0)
    c.HL(8, 62, 22, "ink", 0)
    c.HL(34, 62, 20, "ink", 0)
    c.R(9, 56, 47, 4, "ink", 0)
    c.R(6, 58, 14, 2, "soil", 0)
    c.HL(7, 58, 11, "soil", 1)
    c.R(25, 58, 10, 2, "soil", 0)

    # 2. Twin braided banyan trunks rising behind LEFT-CENTER (x=13..29) + right arching bough
    for y in range(24, 36):
        c.HL(14, y, 20, "wood", 2)
    draw_banyan_root_rows(c, [(14, y, 7) for y in range(23, 35)])
    draw_banyan_root_rows(c, [(22, y, 8) for y in range(24, 34)])
    c.VL(21, 25, 9, "wood", 1)
    c.VL(22, 25, 9, "wood", 5)
    draw_banyan_root_rows(c, [(37 + (y - 25) // 2, y, 5 if y < 32 else 4) for y in range(25, 41)])
    draw_banyan_root_rows(c, [(6, y, 3 if y < 34 else 2) for y in range(27, 42)])

    # 3. Type-C Orthographic 3/4 Rusted 2-Door Coupe Wreck Facing RIGHT (weathered steel + slate)
    # (a) Coupe Cabin Roof 3/4 Horizontal Top Plane (8px tall: y=33..40, x=18..37)
    c.HL(19, 33, 18, "steel", 2)
    c.R(18, 34, 20, 6, "steel", 5)
    c.R(19, 34, 8, 3, "steel", 6)
    c.HL(20, 37, 16, "steel", 4)
    c.HL(18, 40, 20, "steel", 6)    # crisp 1px front bevel lip
    c.R(31, 35, 5, 3, "cha", 3)
    c.HL(31, 35, 4, "cha", 5)

    # (b) Sloped 3/4 windshield (x=37..44, y=34..46)
    for y in range(34, 47):
        ap_x = 37 + (y - 34) // 4
        xr = min(44, 40 + (y - 33) // 2)
        c.HL(36, y, ap_x - 36 + 1, "steel", 3)
        c.P(ap_x, y, "steel", 6 if y >= 43 else 5)
        for x in range(ap_x + 1, xr + 1):
            c.P(x, y, "glass", 1)
        if y <= 42:
            c.P(xr, y, "steel", 1)
    c.HL(39, 36, 3, "glass", 5)
    c.HL(40, 38, 3, "glass", 4)

    # (c) Rear window & 3/4 Horizontal Trunk Deck (x=8..18, y=41..46)
    for y in range(34, 42):
        xl = max(14, 17 - (y - 34) // 2)
        for x in range(xl, 18):
            c.P(x, y, "glass", 1)
        c.P(18, y, "steel", 4)
    c.HL(9, 41, 9, "steel", 2)
    c.R(8, 42, 10, 4, "steel", 5)
    c.R(9, 42, 5, 2, "steel", 6)
    c.HL(8, 46, 10, "steel", 6)
    c.R(11, 43, 4, 3, "cha", 3)

    # (d) Buckled/Propped Front Hood 3/4 Horizontal Top Plane (7px tall: y=40..46, x=43..56) + 1px dark engine gap at y=47!
    c.HL(44, 40, 12, "steel", 2)
    c.R(43, 41, 14, 5, "steel", 5)
    c.R(47, 41, 7, 2, "steel", 6)   # bright sunlit horizontal hood plane
    c.HL(45, 44, 11, "steel", 4)
    c.HL(43, 46, 14, "steel", 6)    # 1px front bevel of popped hood
    c.HL(44, 47, 13, "ink", 0)      # dark popped-hood engine bay gap!
    c.R(50, 42, 4, 3, "cha", 4)
    c.HL(50, 42, 3, "cha", 5)

    # (e) Wide 2-door Coupe Side Window & Quarter Window (x=18..38, y=41..46)
    c.R(18, 41, 21, 6, "steel", 3)
    c.R(20, 41, 6, 6, "glass", 0)
    c.R(21, 42, 4, 4, "glass", 1)
    c.HL(21, 42, 2, "glass", 4)
    c.R(28, 41, 9, 6, "glass", 0)
    c.R(29, 42, 7, 4, "glass", 1)
    c.HL(30, 42, 3, "glass", 5)
    c.R(33, 43, 3, 3, "ink", 0)

    # (f) Lower Body, Rust, Crushed Rear Concrete Block & Front Wheel (y=47..58)
    c.HL(8, 47, 35, "steel", 5)
    c.R(8, 48, 49, 3, "tile", 3)
    c.R(8, 51, 49, 3, "tile", 2)
    c.R(9, 54, 47, 2, "tile", 1)
    c.VL(26, 48, 7, "tile", 1)
    c.VL(38, 48, 7, "tile", 1)
    c.HL(29, 49, 2, "steel", 5)
    c.R(31, 51, 6, 3, "cha", 3)
    c.HL(32, 51, 4, "cha", 5)

    # Taillight & rear bumper
    c.R(8, 48, 2, 4, "red", 3)
    c.R(6, 54, 5, 2, "steel", 4)
    # Front headlights, grille & bumper (x=53..58)
    c.R(54, 48, 4, 6, "steel", 1)
    c.R(53, 48, 2, 3, "yellow", 4)
    c.R(55, 49, 2, 4, "ink", 1)
    c.HL(55, 50, 2, "steel", 3)
    c.R(53, 54, 6, 2, "steel", 4)
    c.HL(54, 54, 4, "steel", 5)

    # Cracked 3/4 concrete block wedged under missing rear wheel arch + front sunken wheel
    c.R(12, 52, 9, 6, "kuro", 0)
    c.R(12, 54, 8, 2, "concrete", 4)   # clear 3/4 horizontal concrete block top plane
    c.HL(12, 55, 8, "concrete", 5)
    c.R(12, 56, 8, 3, "concrete", 2)
    draw_wheel_34(c, 42)

    # 4. Strangler roots wrapping OVER coupe (keeping roof x=19..25 & x=30..37 and hood x=46..56 open!)
    draw_banyan_root_rows(
        c,
        [(14, 31, 4), (14, 32, 4), (15, 33, 4), (15, 34, 4), (15, 35, 3), (15, 36, 3), (14, 37, 3), (14, 38, 3), (13, 39, 4), (13, 40, 4), (13, 41, 3), (12, 42, 3), (12, 43, 3), (11, 44, 3), (11, 45, 3), (10, 46, 3), (10, 47, 4), (9, 48, 4), (9, 49, 4), (9, 50, 4), (8, 51, 4), (8, 52, 4), (8, 53, 5), (7, 54, 5), (7, 55, 5), (7, 56, 6), (6, 57, 7)],
    )
    draw_banyan_root_rows(
        c,
        [(25, 30, 4), (25, 31, 4), (26, 32, 4), (26, 33, 4), (26, 34, 3), (26, 35, 4), (27, 36, 3), (27, 37, 3), (27, 38, 3), (27, 39, 4), (27, 40, 4)],
        cast_shadow=("steel", 4),
    )
    draw_banyan_root_rows(
        c,
        [(27, 41, 3), (26, 42, 3), (26, 43, 3), (26, 44, 3), (26, 45, 4), (26, 46, 4), (26, 47, 4), (26, 48, 4), (26, 49, 3), (25, 50, 4), (25, 51, 4), (25, 52, 4), (24, 53, 4), (24, 54, 5), (23, 55, 5), (23, 56, 6), (22, 57, 7), (21, 58, 8)],
    )
    draw_banyan_root_rows(
        c,
        [(43, 39, 3), (43, 40, 3), (43, 41, 3), (42, 42, 3), (42, 43, 3), (41, 44, 3), (41, 45, 3), (40, 46, 3), (40, 47, 3), (39, 48, 3), (39, 49, 3), (39, 50, 3), (38, 51, 3), (38, 52, 4), (38, 53, 4), (37, 54, 4), (37, 55, 4), (36, 56, 5), (36, 57, 5)],
    )

    # 3 chunky 3/4 amber shelf fungi brackets on thick left trunk & mid root
    paint_fungus_bracket(c, 16, 29, 3, 2, facing=-1)
    paint_fungus_bracket(c, 11, 50, 3, 1, facing=-1)
    paint_fungus_bracket(c, 28, 51, 3, 1, facing=1)

    # 5. Towering left-crowned stepped 2-5px olive-sage banyan canopy (y=2..31)
    c.R(14, 6, 17, 10, "midori", 1)
    c.R(11, 13, 38, 11, "midori", 0)
    c.R(7, 17, 13, 9, "midori", 0)
    c.R(40, 17, 14, 8, "midori", 0)
    draw_banyan_root_rows(c, [(35 + dy, 19 + dy, 4) for dy in range(6)])

    stamp_banyan_tuft(c, 3, 21, 0, "mid")
    stamp_banyan_tuft(c, 11, 24, 2, "shade")
    stamp_banyan_tuft(c, 21, 24, 0, "shade")
    stamp_banyan_tuft(c, 33, 23, 2, "shade")
    stamp_banyan_tuft(c, 43, 24, 3, "shade")
    stamp_banyan_tuft(c, 51, 23, 4, "shade")

    # Left soaring crown + lower stepped right terrace
    stamp_banyan_tuft(c, 14, 2, 3, "bright")
    stamp_banyan_tuft(c, 8, 6, 1, "bright")
    stamp_banyan_tuft(c, 23, 5, 0, "bright")
    stamp_banyan_tuft(c, 28, 7, 2, "lit")
    stamp_banyan_tuft(c, 5, 12, 0, "bright")
    stamp_banyan_tuft(c, 14, 10, 3, "moss_lit")
    stamp_banyan_tuft(c, 9, 17, 1, "lit")

    stamp_banyan_tuft(c, 34, 9, 1, "lit")
    stamp_banyan_tuft(c, 43, 11, 1, "mid")
    stamp_banyan_tuft(c, 36, 14, 3, "moss_lit")
    stamp_banyan_tuft(c, 48, 16, 2, "mid")
    stamp_banyan_tuft(c, 51, 19, 4, "shade")

    c.R(27, 13, 4, 4, "midori", 0)
    stamp_banyan_tuft(c, 20, 15, 1, "bright")
    stamp_banyan_tuft(c, 28, 17, 2, "lit")

    enforce_banyan_canopy_selout(c, y_max=32)

    # Base vines & shrub tufts
    c.R(38, 52, 2, 6, "foliage", 2)
    c.HL(38, 50, 2, "foliage", 4)
    stamp_banyan_tuft(c, 29, 55, 4, "mid")
    stamp_banyan_tuft(c, 51, 55, 4, "shade")

    clean_isolated_speckles(c)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 3 & 4. wl-w06-tree-mutant-willow (-v2, -v3) — 64x64
# ═══════════════════════════════════════════════════════════════════════════


def paint_willow_lobe(
    mc: MaterialCanvas,
    disks: list[tuple[float, float, float, float]],
    *,
    mat_main: str = "midori",
    mat_shd: str = "teal",
    tones: tuple[int, int, int, int, int] = (1, 2, 3, 5, 6),
    open_sunlit_rim: bool = True,
    cast_crease: bool = True,
    seed: int = 11,
) -> None:
    """Scalloped 3/4 clay willow foliage lobe with curved underside occlusion."""
    pts: dict[tuple[int, int], tuple[float, float, float]] = {}
    for cx, cy, rx, ry in disks:
        for py in range(int(cy - ry - 1), int(cy + ry + 2)):
            for px in range(int(cx - rx - 1), int(cx + rx + 2)):
                if not (0 <= px < mc.w and 0 <= py < mc.h):
                    continue
                dx = (px + 0.5 - cx) / max(1.0, rx)
                dy = (py + 0.5 - cy) / max(1.0, ry)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    prev = pts.get((px, py))
                    if prev is None or d2 < prev[2]:
                        pts[(px, py)] = (dx, dy, d2)

    mask = set(pts.keys())
    if cast_crease:
        for px, py in mask:
            if (px, py + 1) not in mask:
                g = mc.get(px, py + 1)
                if g is not None and g[0] in ("midori", "moss", "teal", "foliage"):
                    mc.P(px, py + 1, "midori", 2 if px < 32 else 1)

    t_deep, t_shd, t_mid, t_lit, t_hi = tones
    for (px, py), (dx, dy, d2) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d2))
        sun = (-0.60 * dx - 0.80 * dy) * 0.80 + nz * 0.38
        _, ct = tex_cluster(px, py, mat_main, 3, s=seed, scale=3, amt=0.36)
        v = sun + (ct - 3) * 0.17
        if v > 0.64:
            mc.P(px, py, mat_main, t_hi)
        elif v > 0.28:
            mc.P(px, py, mat_main, t_lit)
        elif v > -0.08:
            mc.P(px, py, mat_main, t_mid)
        elif v > -0.42:
            mc.P(px, py, mat_shd, min(mc.ramp_len(mat_shd) - 2, max(1, t_shd)))
        else:
            mc.P(px, py, mat_main, t_deep)

    for (px, py), (dx, dy, _) in pts.items():
        dn_out = (px, py + 1) not in mask
        rt_out = (px + 1, py) not in mask
        lf_out = (px - 1, py) not in mask
        up_out = (px, py - 1) not in mask
        if dn_out:
            mc.P(px, py, "foliage", 1 if dx > -0.25 else 2)
        elif rt_out and dy > -0.10:
            mc.P(px, py, mat_main, t_deep if dy > 0.20 else t_shd)
        elif not open_sunlit_rim and (lf_out or up_out):
            mc.P(px, py, mat_main, t_shd)


def paint_drooping_tress(
    mc: MaterialCanvas,
    x_top: float,
    y_top: int,
    y_bot: int,
    base_w: int,
    curve_x: float,
    *,
    mat: str = "midori",
    tones: tuple[int, int, int, int] = (5, 4, 2, 1),
    sunlit_left: bool = True,
    phase: int = 0,
) -> None:
    """Organic scalloped 3-5px drooping willow leaf-curtain tress."""
    lit_t, mid_t, shd_t, deep_t = tones
    h = max(4, y_bot - y_top)
    for dy in range(h + 1):
        u = dy / h
        py = y_top + dy
        cx = x_top + curve_x * (u ** 1.45) + 0.45 * math.sin((dy + phase) * 0.45)
        swell = 1 if ((dy + phase) % 7 in (2, 3, 4) and dy < h - 3) else 0
        taper = max(0, dy - (h - 3))
        cur_w = max(2, base_w + swell - taper)
        x0 = int(round(cx - cur_w * 0.5))
        leaf_step = ((dy + phase) // 4) % 2
        for k in range(cur_w):
            px = x0 + k
            if not (0 <= px < mc.w and 0 <= py < mc.h):
                continue
            if dy >= h - 1:
                t = deep_t
            elif k == 0:
                t = (lit_t if (leaf_step == 0 and u < 0.78) else mid_t) if sunlit_left else mid_t
            elif k == cur_w - 1:
                t = deep_t
            elif k == 1 and cur_w >= 4 and sunlit_left and u < 0.65:
                t = lit_t if leaf_step == 0 else mid_t
            else:
                t = mid_t if (u < 0.62 and leaf_step == 0) else shd_t
            mc.P(px, py, mat, max(0, min(mc.ramp_len(mat) - 1, t)))


def paint_spore_pod(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, *, stalk: bool = True) -> None:
    """Crisp 3D glowing yellow-green ovoid spore pod + 2px leaf catchlight."""
    if stalk:
        mc.R(cx - 1, cy - h // 2 - 2, 2, 2, "lawn", 2)
        mc.P(cx, cy - h // 2 - 2, "foliage", 2)
    rx, ry = w * 0.5, h * 0.5
    for py in range(int(cy - ry - 1), int(cy + ry + 2)):
        for px in range(int(cx - rx - 1), int(cx + rx + 2)):
            if not (0 <= px < mc.w and 0 <= py < mc.h):
                continue
            dx = (px + 0.5 - cx) / max(1.0, rx)
            dy = (py + 0.5 - cy) / max(1.0, ry)
            d2 = dx * dx + dy * dy
            if d2 > 1.0:
                continue
            if dy < -0.62:
                mc.P(px, py, "lawn", 2 if dx <= 0 else 1)
            elif dx < 0.05 and dy < 0.18 and d2 < 0.36:
                mc.P(px, py, "yellow", 5)
            elif dx < 0.35 and dy < 0.38 and d2 < 0.68:
                mc.P(px, py, "green", 5)
            elif dy > 0.56 or dx > 0.52:
                mc.P(px, py, "lawn", 2)
            else:
                mc.P(px, py, "lawn", 5 if dx < 0.1 else 4)
    for bx, by in ((cx - int(rx) - 1, cy), (cx - int(rx) - 1, cy + 1)):
        g = mc.get(bx, by)
        if g is not None and g[0] in ("foliage", "midori", "teal") and g[1] <= 2:
            mc.P(bx, by, "lawn", 3)


def build_mutant_willow_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-mutant-willow-v2 (64x64): Wind-swept trunk leaning right + high left crown & low right cascade."""
    mc = MaterialCanvas(64, 64, ramps)

    paint_willow_lobe(
        mc,
        [(19, 23, 11, 9), (33, 22, 14, 10), (46, 25, 11, 9)],
        mat_main="foliage", mat_shd="teal", tones=(0, 1, 2, 2, 3),
        open_sunlit_rim=False, cast_crease=False, seed=19,
    )
    for lx, y0, y1, lw, cv, ph in (
        (8.0, 24, 49, 4, -2.0, 2),
        (14.0, 25, 45, 4, -1.2, 0),
        (46.0, 26, 51, 4, 1.4, 3),
        (52.0, 25, 54, 4, 2.2, 1),
    ):
        paint_drooping_tress(mc, lx, y0, y1, lw, cv, mat="foliage", tones=(3, 2, 1, 0), sunlit_left=False, phase=ph)

    # Wind-leaning swollen trunk (base left-center x=28 -> upper right-center x=35)
    paint_tapered_limb(mc, [(31, 34, 3.8), (20, 26, 3.0), (13, 22, 2.4)], "wood", (5, 3, 2, 1))
    paint_tapered_limb(mc, [(36, 34, 3.9), (45, 27, 3.1), (52, 24, 2.4)], "wood", (4, 2, 1, 0))
    paint_tapered_limb(mc, [(25, 45, 3.6), (17, 50, 3.1), (10, 55, 2.5), (8, 58, 1.9)], "wood", (5, 4, 2, 1))
    paint_tapered_limb(mc, [(35, 45, 3.5), (43, 50, 3.0), (50, 55, 2.4)], "wood", (4, 3, 1, 0))
    paint_tapered_limb(mc, [(34.5, 30, 5.8), (33.0, 38, 6.5), (30.0, 46, 7.3), (29.0, 52, 6.7)], "wood", (5, 4, 2, 1))
    paint_tapered_limb(mc, [(26, 46, 3.7), (21, 52, 3.2), (16, 57, 2.5), (14, 59, 2.0)], "cedar", (5, 4, 2, 1))
    paint_tapered_limb(mc, [(30, 47, 3.6), (29, 54, 3.2), (28, 59, 2.4)], "wood", (5, 4, 2, 1))
    paint_tapered_limb(mc, [(34, 46, 3.6), (39, 52, 3.2), (43, 57, 2.5), (45, 59, 2.0)], "wood", (4, 3, 1, 0))

    for sx in range(24, 43):
        arch_y = int(round(36.0 + 2.0 * math.sin((sx - 24) * 0.35)))
        for sy in range(28, arch_y):
            g = mc.get(sx, sy)
            if g is not None and g[0] in ("wood", "cedar"):
                mc.P(sx, sy, "darkwood", 1 if sy < arch_y - 2 else 2)
    mc.R(23, 53, 3, 5, "darkwood", 0)
    mc.R(33, 53, 3, 5, "darkwood", 0)
    for mx, my, mw, mh, mt in ((19, 48, 4, 2, 3), (15, 53, 3, 2, 4), (28, 49, 3, 2, 3)):
        mc.R(mx, my, mw, mh, "moss", mt)

    # Asymmetric 8-lobe canopy (high sunlit left-center dome + low right cascade)
    paint_willow_lobe(mc, [(51, 24, 8, 7), (55, 28, 6, 6)], mat_main="midori", mat_shd="teal", tones=(1, 2, 3, 4, 5), open_sunlit_rim=False, seed=31)
    paint_willow_lobe(mc, [(12, 19, 8, 7), (8, 23, 6, 6)], mat_main="midori", mat_shd="moss", tones=(1, 2, 4, 5, 6), open_sunlit_rim=True, seed=37)
    paint_willow_lobe(mc, [(45, 17, 9, 7), (50, 20, 7, 6)], mat_main="midori", mat_shd="teal", tones=(1, 2, 3, 5, 5), open_sunlit_rim=True, seed=41)
    paint_willow_lobe(mc, [(17, 12, 9, 7), (12, 15, 7, 6)], mat_main="midori", mat_shd="moss", tones=(2, 3, 4, 6, 7), open_sunlit_rim=True, seed=47)
    paint_willow_lobe(mc, [(40, 22, 8, 6), (45, 24, 6, 5)], mat_main="midori", mat_shd="teal", tones=(1, 2, 3, 5, 5), open_sunlit_rim=True, seed=53)
    paint_willow_lobe(mc, [(23, 19, 8, 6), (18, 21, 6, 5)], mat_main="midori", mat_shd="moss", tones=(1, 3, 4, 5, 6), open_sunlit_rim=True, seed=59)
    paint_willow_lobe(mc, [(33, 15, 9, 6), (38, 16, 6, 5)], mat_main="midori", mat_shd="teal", tones=(1, 2, 4, 5, 6), open_sunlit_rim=True, seed=67)
    paint_willow_lobe(mc, [(24, 7, 9, 6), (19, 9, 7, 5), (30, 9, 7, 5)], mat_main="midori", mat_shd="moss", tones=(2, 3, 5, 6, 7), open_sunlit_rim=True, seed=73)

    for lx, y0, y1, lw, cv, sl, lmat, ltones, ph in (
        (6.0, 22, 45, 3, -1.7, True, "midori", (6, 4, 3, 1), 1),
        (10.5, 22, 50, 4, -1.4, True, "midori", (6, 4, 2, 1), 3),
        (16.0, 22, 43, 4, -0.9, True, "midori", (5, 4, 2, 1), 0),
        (22.0, 22, 35, 3, -0.5, True, "midori", (6, 4, 3, 1), 2),
        (35.0, 20, 33, 3, 0.4, False, "midori", (5, 3, 2, 1), 1),
        (41.0, 23, 42, 4, 1.0, False, "teal", (4, 3, 2, 1), 4),
        (47.0, 25, 51, 4, 1.5, False, "midori", (4, 3, 2, 1), 2),
        (52.5, 26, 54, 4, 1.9, False, "teal", (3, 2, 1, 0), 0),
        (57.0, 26, 48, 3, 2.1, False, "midori", (4, 2, 1, 0), 3),
    ):
        paint_drooping_tress(mc, lx, y0, y1, lw, cv, mat=lmat, tones=ltones, sunlit_left=sl, phase=ph)

    for px, py, pw, ph_sz, st in (
        (10, 39, 4, 5, True),
        (17, 32, 4, 5, True),
        (24, 29, 4, 4, True),
        (36, 29, 4, 4, True),
        (43, 37, 4, 5, True),
        (50, 42, 4, 5, True),
        (18, 53, 4, 4, False),
        (39, 54, 4, 4, False),
    ):
        paint_spore_pod(mc, px, py, pw, ph_sz, stalk=st)

    mc.foot_shadow(7, 58, 12, h=2, mat="ink", t=1)
    mc.foot_shadow(13, 59, 36, h=2, mat="ink", t=0)
    mc.foot_shadow(20, 60, 24, h=2, mat="ink", t=0)
    return mc


def build_mutant_willow_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-mutant-willow-v3 (64x64): Twin-forked double-arch mutant willow + cleft spore cluster."""
    mc = MaterialCanvas(64, 64, ramps)

    paint_willow_lobe(
        mc,
        [(18, 24, 11, 9), (32, 23, 12, 9), (46, 24, 11, 9)],
        mat_main="foliage", mat_shd="teal", tones=(0, 1, 2, 2, 3),
        open_sunlit_rim=False, cast_crease=False, seed=83,
    )
    for lx, y0, y1, lw, cv, ph in (
        (8.5, 25, 50, 4, -2.1, 0),
        (31.5, 24, 42, 4, 0.2, 2),
        (54.5, 25, 51, 4, 2.1, 4),
    ):
        paint_drooping_tress(mc, lx, y0, y1, lw, cv, mat="foliage", tones=(3, 2, 1, 0), sunlit_left=False, phase=ph)

    # Wide swollen base forking low (y=39) into twin diverging willow trunks
    paint_tapered_limb(mc, [(26, 46, 3.6), (18, 51, 3.1), (12, 56, 2.5), (9, 58, 1.9)], "wood", (5, 4, 2, 1))
    paint_tapered_limb(mc, [(37, 46, 3.6), (45, 51, 3.1), (51, 56, 2.5), (54, 58, 1.9)], "wood", (4, 3, 1, 0))
    paint_tapered_limb(mc, [(31.5, 41, 7.0), (31.5, 48, 7.6), (31.5, 53, 6.8)], "wood", (5, 4, 2, 1))
    # Twin diverging upper trunks
    paint_tapered_limb(mc, [(28, 41, 4.6), (22, 33, 4.0), (17, 25, 3.3)], "wood", (5, 4, 2, 1))
    paint_tapered_limb(mc, [(35, 41, 4.6), (41, 33, 4.0), (46, 25, 3.3)], "wood", (4, 3, 1, 0))
    # Foreground root buttresses
    paint_tapered_limb(mc, [(28, 47, 3.7), (23, 53, 3.2), (19, 59, 2.2)], "cedar", (5, 4, 2, 1))
    paint_tapered_limb(mc, [(32, 48, 3.5), (32, 55, 3.0), (31.5, 59, 2.3)], "wood", (5, 4, 2, 1))
    paint_tapered_limb(mc, [(35, 47, 3.6), (40, 53, 3.2), (44, 59, 2.2)], "wood", (4, 3, 1, 0))

    # Organic V-tapered bark hollow in twin-stem crotch + tapered root-arch hollows
    for dy, (wx, ww) in enumerate(((30, 3), (30, 3), (31, 2), (31, 2), (31, 1))):
        mc.R(wx, 39 + dy, ww, 1, "darkwood", 0 if dy < 3 else 1)
    for dy in range(5):
        w_arch = 1 if dy < 2 else (2 if dy < 4 else 3)
        mc.R(26 - dy // 3, 53 + dy, w_arch, 1, "darkwood", 0 if dy >= 2 else 1)
        mc.R(35 + dy // 3, 53 + dy, max(1, w_arch - 1), 1, "darkwood", 0 if dy >= 2 else 1)
    for mx, my, mw, mh, mt in ((21, 49, 4, 2, 4), (13, 54, 3, 2, 3), (38, 50, 3, 2, 3)):
        mc.R(mx, my, mw, mh, "moss", mt)

    # Twin-dome willow canopy with central notched bridge
    paint_willow_lobe(mc, [(51, 21, 8, 7), (55, 25, 6, 6)], mat_main="midori", mat_shd="teal", tones=(1, 2, 3, 4, 5), open_sunlit_rim=False, seed=89)
    paint_willow_lobe(mc, [(12, 21, 8, 7), (8, 25, 6, 6)], mat_main="midori", mat_shd="moss", tones=(1, 2, 4, 5, 6), open_sunlit_rim=True, seed=97)
    paint_willow_lobe(mc, [(31, 18, 8, 6), (27, 20, 6, 5), (35, 20, 6, 5)], mat_main="midori", mat_shd="teal", tones=(1, 2, 4, 5, 6), open_sunlit_rim=True, seed=101)
    paint_willow_lobe(mc, [(44, 11, 9, 7), (49, 14, 7, 6), (39, 14, 7, 6)], mat_main="midori", mat_shd="teal", tones=(1, 2, 4, 5, 6), open_sunlit_rim=True, seed=107)
    paint_willow_lobe(mc, [(19, 9, 9, 7), (14, 12, 7, 6), (24, 12, 7, 6)], mat_main="midori", mat_shd="moss", tones=(2, 3, 5, 6, 7), open_sunlit_rim=True, seed=113)

    for lx, y0, y1, lw, cv, sl, lmat, ltones, ph in (
        (6.5, 24, 48, 3, -1.8, True, "midori", (6, 4, 3, 1), 0),
        (11.0, 23, 52, 4, -1.4, True, "midori", (6, 4, 2, 1), 2),
        (16.0, 22, 45, 4, -0.9, True, "midori", (5, 4, 2, 1), 4),
        (22.0, 21, 34, 3, -0.3, True, "midori", (6, 4, 3, 1), 1),
        (31.5, 22, 38, 4, 0.1, True, "midori", (5, 3, 2, 1), 3),
        (41.0, 21, 35, 3, 0.5, False, "midori", (4, 3, 2, 1), 0),
        (46.5, 22, 46, 4, 1.1, False, "teal", (4, 3, 2, 1), 2),
        (52.0, 23, 52, 4, 1.6, False, "teal", (3, 2, 1, 0), 4),
        (56.5, 24, 47, 3, 2.0, False, "midori", (4, 2, 1, 0), 1),
    ):
        paint_drooping_tress(mc, lx, y0, y1, lw, cv, mat=lmat, tones=ltones, sunlit_left=sl, phase=ph)

    for px, py, pw, ph_sz, st in (
        (12, 42, 4, 5, True),
        (19, 34, 4, 5, True),
        (31, 36, 4, 5, True),
        (43, 34, 4, 5, True),
        (50, 41, 4, 5, True),
        (24, 54, 4, 4, False),
        (39, 54, 4, 4, False),
    ):
        paint_spore_pod(mc, px, py, pw, ph_sz, stalk=st)

    mc.foot_shadow(8, 58, 12, h=2, mat="ink", t=1)
    mc.foot_shadow(44, 58, 12, h=2, mat="ink", t=0)
    mc.foot_shadow(16, 59, 32, h=2, mat="ink", t=0)
    mc.foot_shadow(21, 60, 22, h=2, mat="ink", t=0)
    return mc


# ═══════════════════════════════════════════════════════════════════════════
# 5 & 6. wl-w06-tree-rebar-oak (-v2, -v3) — 48x64
# ═══════════════════════════════════════════════════════════════════════════


def gen_rebar_oak_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-rebar-oak-v2 (48x64): Left-leaning V-forked oak heaving wide right concrete slab + hooked rebar."""
    c = MaterialCanvas(48, 64, ramps)

    # Broken 3/4 concrete road slabs (wide tilted right slab + smaller shattered left block)
    draw_slab_wedge(c, [(13, 45), (34, 45), (36, 49), (11, 49)], 2, "pavement", top_t=3, front_t=1, seed=111)
    draw_slab_wedge(c, [(4, 51), (16, 48), (18, 55), (6, 58)], 4, "concrete", top_t=4, front_t=2, seed=121)
    draw_slab_wedge(c, [(23, 47), (43, 50), (41, 58), (22, 56)], 4, "concrete", top_t=4, front_t=2, seed=131)
    c.poly([(16, 48), (25, 48), (24, 59), (17, 59)], lambda x, y: ("soil", 1 if (x + y) % 3 else 2))

    # Hooked rusted rebar rods jutting prominently from heaved slabs
    draw_limb(c, [(37, 50), (43, 44), (41, 39)], 1.35, 1.15, "aka", lit=6, mid=4, shd=2, drk=1, seed=103)
    draw_limb(c, [(31, 55), (36, 59)], 1.25, 1.15, "cha", lit=6, mid=4, shd=2, drk=1, seed=105)
    draw_limb(c, [(8, 51), (4, 46), (6, 42)], 1.3, 1.15, "cha", lit=6, mid=4, shd=2, drk=1, seed=109)

    # Muscular roots & left-leaning trunk splitting into wide V-fork
    draw_limb(c, [(19, 47), (13, 54), (9, 59)], 2.5, 1.6, "wood", lit=5, mid=4, shd=2, drk=1, seed=114)
    draw_limb(c, [(23, 47), (29, 54), (34, 59)], 2.5, 1.5, "wood", lit=4, mid=3, shd=1, drk=0, seed=115)
    draw_limb(c, [(21, 54), (20, 59)], 2.3, 1.7, "wood", lit=4, mid=3, shd=2, drk=1, seed=116)

    draw_limb(c, [(21, 51), (19, 41), (20, 31)], 4.8, 3.7, "wood", lit=5, mid=3, shd=2, drk=1, seed=122)
    draw_limb(c, [(19, 32), (12, 25), (9, 20)], 3.0, 2.0, "wood", lit=5, mid=3, shd=2, drk=1, seed=123)
    draw_limb(c, [(22, 31), (31, 24), (37, 19)], 3.0, 1.9, "wood", lit=4, mid=3, shd=1, drk=0, seed=124)
    c.VL(20, 36, 9, "darkwood", 1)
    c.VL(21, 39, 8, "darkwood", 2)

    # 8-lobe oak canopy crowned high on right-center + broad sunlit left wing
    sculpt_lobe(c, 24, 16, 12, 8, "midori", base=3, seed=501, tuft=0.17, cast_crease=False)
    sculpt_lobe(c, 36, 23, 10, 7, "midori", base=3, seed=502, tuft=0.18)
    sculpt_lobe(c, 11, 25, 9.5, 6.8, "midori", base=4, seed=503, tuft=0.18)
    sculpt_lobe(c, 23, 26, 9.5, 6, "midori", base=3, seed=504, tuft=0.16)
    draw_limb(c, [(20, 28), (17, 23)], 1.9, 1.4, "darkwood", lit=4, mid=3, shd=1, drk=0, seed=129)
    draw_limb(c, [(23, 28), (27, 23)], 1.8, 1.4, "darkwood", lit=3, mid=2, shd=1, drk=0, seed=130)
    sculpt_lobe(c, 13, 16, 10, 7, "midori", base=5, seed=506, tuft=0.18, hi_mat="moss", hi_t=5)
    sculpt_lobe(c, 33, 15, 10, 7, "midori", base=4, seed=505, tuft=0.18)
    sculpt_lobe(c, 22, 19, 9, 6, "midori", base=4, seed=507, tuft=0.16)
    sculpt_lobe(c, 26, 9, 9.5, 6, "midori", base=5, seed=508, tuft=0.19, hi_mat="midori", hi_t=6)

    c.foot_shadow(5, 59, 37, h=2, mat="ink", t=0)
    return c


def gen_rebar_oak_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-rebar-oak-v3 (48x64): Low twin-stem oak prying apart stacked concrete slabs + crossed rebar."""
    c = MaterialCanvas(48, 64, ramps)

    # Heavy front-left concrete slab + double-stacked right concrete/pavement slabs
    draw_slab_wedge(c, [(26, 45), (42, 47), (40, 52), (25, 50)], 3, "pavement", top_t=3, front_t=1, seed=141)
    draw_slab_wedge(c, [(28, 50), (43, 52), (41, 58), (26, 57)], 4, "concrete", top_t=3, front_t=1, seed=151)
    draw_slab_wedge(c, [(4, 49), (21, 47), (22, 55), (6, 58)], 4, "concrete", top_t=4, front_t=2, seed=161)
    c.poly([(19, 48), (29, 48), (28, 59), (20, 59)], lambda x, y: ("soil", 1 if (x + y) % 3 else 2))

    # Crossed rusted rebar rods on both sides
    draw_limb(c, [(10, 49), (5, 43), (8, 39)], 1.35, 1.15, "aka", lit=6, mid=4, shd=2, drk=1, seed=163)
    draw_limb(c, [(13, 50), (9, 44)], 1.25, 1.15, "cha", lit=5, mid=3, shd=2, drk=1, seed=165)
    draw_limb(c, [(38, 49), (44, 44)], 1.3, 1.15, "aka", lit=6, mid=4, shd=2, drk=1, seed=167)

    # Twin muscular oak stems splitting low at y=39
    draw_limb(c, [(21, 48), (15, 54), (10, 59)], 2.5, 1.6, "wood", lit=5, mid=4, shd=2, drk=1, seed=171)
    draw_limb(c, [(26, 48), (32, 54), (37, 59)], 2.5, 1.5, "wood", lit=4, mid=3, shd=1, drk=0, seed=172)
    draw_limb(c, [(24, 52), (24, 40)], 5.0, 4.4, "wood", lit=5, mid=3, shd=2, drk=1, seed=173)
    draw_limb(c, [(22, 41), (17, 32), (13, 22)], 3.4, 2.2, "wood", lit=5, mid=3, shd=2, drk=1, seed=174)
    draw_limb(c, [(26, 41), (31, 32), (35, 23)], 3.3, 2.1, "wood", lit=4, mid=3, shd=1, drk=0, seed=175)
    c.R(23, 41, 2, 7, "darkwood", 0)

    # Broad twin-crowned 9-lobe oak canopy (soaring left-center apex + stepped right terrace)
    sculpt_lobe(c, 24, 16, 12.5, 8, "midori", base=3, seed=601, tuft=0.17, cast_crease=False)
    sculpt_lobe(c, 36, 25, 9.5, 6.5, "midori", base=3, seed=602, tuft=0.18)
    sculpt_lobe(c, 11, 23, 9.5, 6.8, "midori", base=4, seed=603, tuft=0.18)
    sculpt_lobe(c, 24, 26, 9, 5.8, "midori", base=3, seed=604, tuft=0.16)
    sculpt_lobe(c, 34, 17, 10, 6.8, "midori", base=4, seed=605, tuft=0.18)
    sculpt_lobe(c, 13, 14, 10, 7, "midori", base=5, seed=606, tuft=0.18, hi_mat="moss", hi_t=5)
    sculpt_lobe(c, 26, 13, 9, 6.2, "midori", base=4, seed=607, tuft=0.17)
    sculpt_lobe(c, 19, 8, 9.5, 6, "midori", base=5, seed=608, tuft=0.19, hi_mat="midori", hi_t=6)

    c.foot_shadow(5, 59, 38, h=2, mat="ink", t=0)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 7 & 8. wl-w06-tree-scorched-pine (-v2, -v3) — 48x64
# ═══════════════════════════════════════════════════════════════════════════


def gen_scorched_pine_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-scorched-pine-v2 (48x64): Deep S-bent blast pine + left rock slab & low-right survivor pad."""
    c = MaterialCanvas(48, 64, ramps)

    draw_slab_wedge(c, [(9, 52), (24, 50), (26, 55), (11, 56)], 4, "stone", top_t=4, front_t=2, seed=241)
    draw_slab_wedge(c, [(24, 53), (36, 54), (34, 58), (23, 57)], 3, "asphalt", top_t=3, front_t=1, seed=242)

    draw_limb(c, [(22, 52), (15, 57), (10, 59)], 2.4, 1.5, "wood", lit=4, mid=3, shd=2, drk=1, seed=243)
    draw_limb(c, [(25, 52), (32, 57), (38, 59)], 2.3, 1.4, "darkwood", lit=3, mid=2, shd=1, drk=0, seed=244)

    # Deep S-curved trunk (bows right to x=30, then sweeps back left to x=18 apex)
    trunk_pts = [(23, 53), (29, 43), (28, 31), (22, 19), (18, 9)]
    draw_limb(c, trunk_pts, 4.1, 1.8, "darkwood", lit=4, mid=2, shd=1, drk=0, seed=245)
    sheltered = [(21, 52), (27, 43), (26, 31), (20, 19)]
    draw_limb(c, sheltered, 1.8, 1.2, "wood", lit=5, mid=4, shd=2, drk=1, seed=246)

    # Charred skeletal blast ribs clawing upper-right & mid-right
    draw_limb(c, [(29, 39), (37, 35), (43, 31)], 2.0, 1.15, "darkwood", lit=4, mid=2, shd=1, drk=0, seed=247)
    draw_limb(c, [(28, 28), (36, 23), (42, 19)], 2.0, 1.15, "darkwood", lit=4, mid=2, shd=1, drk=0, seed=249)
    draw_limb(c, [(36, 23), (40, 26)], 1.35, 1.15, "darkwood", lit=3, mid=2, shd=1, drk=0, seed=250)
    draw_limb(c, [(23, 18), (31, 13), (36, 9)], 1.8, 1.15, "darkwood", lit=4, mid=2, shd=1, drk=0, seed=251)
    draw_limb(c, [(18, 10), (22, 5)], 1.6, 1.15, "darkwood", lit=5, mid=3, shd=1, drk=0, seed=252)
    for ax, ay in ((39, 33), (40, 21), (34, 11), (21, 6)):
        c.P(ax, ay, "stone", 4)
        c.P(ax, ay + 1, "cha", 3)

    # Surviving left boughs + small low-right resilient sprout pad
    draw_limb(c, [(28, 41), (17, 40), (9, 41)], 2.3, 1.4, "wood", lit=4, mid=3, shd=2, drk=1, seed=253)
    draw_limb(c, [(27, 29), (15, 28), (8, 29)], 2.2, 1.4, "wood", lit=5, mid=3, shd=2, drk=1, seed=254)

    sculpt_lobe(c, 34, 43, 6.8, 3.6, "midori", base=3, seed=701, tuft=0.14, flat_top=0.35, cast_crease=False)
    sculpt_lobe(c, 14, 41, 10.5, 4.6, "midori", base=3, seed=702, tuft=0.15, flat_top=0.35, cast_crease=False)
    sculpt_lobe(c, 13, 30, 11.2, 5.0, "moss", base=3, seed=703, tuft=0.16, flat_top=0.35, hi_mat="moss", hi_t=4)
    sculpt_lobe(c, 22, 26, 8.5, 4.4, "midori", base=4, seed=704, tuft=0.15, flat_top=0.30)
    sculpt_lobe(c, 13, 19, 10.2, 4.8, "moss", base=4, seed=705, tuft=0.16, flat_top=0.35, hi_mat="moss", hi_t=5)
    sculpt_lobe(c, 16, 10, 8.8, 4.5, "moss", base=4, seed=706, tuft=0.17, flat_top=0.35, hi_mat="midori", hi_t=6)

    c.foot_shadow(9, 59, 30, h=2, mat="ink", t=0)
    return c


def gen_scorched_pine_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-scorched-pine-v3 (48x64): Forked lightning-split pine (charred right spire + living left crown)."""
    c = MaterialCanvas(48, 64, ramps)

    draw_slab_wedge(c, [(17, 52), (37, 51), (39, 56), (19, 57)], 4, "asphalt", top_t=4, front_t=2, seed=261)
    draw_slab_wedge(c, [(9, 54), (19, 54), (18, 58), (8, 58)], 3, "stone", top_t=3, front_t=1, seed=262)

    draw_limb(c, [(23, 52), (16, 57), (11, 59)], 2.4, 1.5, "wood", lit=4, mid=3, shd=2, drk=1, seed=263)
    draw_limb(c, [(27, 52), (34, 57), (40, 59)], 2.3, 1.4, "darkwood", lit=3, mid=2, shd=1, drk=0, seed=264)

    # Sturdy base splitting at y=36 into charred right deadwood spire & living left pine trunk
    draw_limb(c, [(25, 53), (25, 36)], 4.2, 3.4, "darkwood", lit=4, mid=2, shd=1, drk=0, seed=265)
    draw_limb(c, [(23, 52), (23, 36)], 1.9, 1.5, "wood", lit=5, mid=4, shd=2, drk=1, seed=266)

    # Right charred deadwood spire + 3 skeletal cross-ribs
    draw_limb(c, [(26, 37), (32, 26), (36, 15), (39, 7)], 2.6, 1.2, "darkwood", lit=4, mid=2, shd=1, drk=0, seed=267)
    draw_limb(c, [(31, 28), (40, 26), (43, 24)], 1.7, 1.15, "darkwood", lit=3, mid=2, shd=1, drk=0, seed=268)
    draw_limb(c, [(35, 18), (42, 16)], 1.5, 1.15, "darkwood", lit=4, mid=2, shd=1, drk=0, seed=269)
    draw_limb(c, [(33, 22), (29, 16)], 1.4, 1.15, "darkwood", lit=3, mid=2, shd=1, drk=0, seed=270)
    for ax, ay in ((38, 9), (40, 16), (41, 25), (33, 25)):
        c.P(ax, ay, "stone", 4)
        c.P(ax, ay + 1, "cha", 3)

    # Left living trunk & 5 terraced dusty-sage needle pads
    draw_limb(c, [(24, 37), (19, 27), (17, 14)], 2.8, 1.6, "wood", lit=5, mid=3, shd=2, drk=1, seed=271)
    draw_limb(c, [(22, 36), (12, 36)], 2.1, 1.3, "wood", lit=4, mid=3, shd=2, drk=1, seed=272)

    sculpt_lobe(c, 14, 37, 10.5, 4.6, "midori", base=3, seed=751, tuft=0.15, flat_top=0.35, cast_crease=False)
    sculpt_lobe(c, 22, 32, 7.8, 4.0, "moss", base=2, seed=752, tuft=0.14, flat_top=0.30)
    sculpt_lobe(c, 12, 26, 10.2, 4.8, "moss", base=3, seed=753, tuft=0.16, flat_top=0.35, hi_mat="moss", hi_t=4)
    sculpt_lobe(c, 20, 21, 8.5, 4.4, "midori", base=4, seed=754, tuft=0.15, flat_top=0.30)
    sculpt_lobe(c, 16, 13, 9.8, 4.8, "moss", base=4, seed=755, tuft=0.17, flat_top=0.35, hi_mat="midori", hi_t=6)

    c.foot_shadow(10, 59, 31, h=2, mat="ink", t=0)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 9 & 10. wl-w06-tree-spore-acacia (-v2, -v3) — 64x48
# ═══════════════════════════════════════════════════════════════════════════


def gen_spore_acacia_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-spore-acacia-v2 (64x48): Off-center left trunk throwing sweeping long right savanna shelf."""
    c = MaterialCanvas(64, 48, ramps)

    draw_slab_wedge(c, [(14, 39), (36, 38), (39, 42), (12, 42)], 3, "soil", top_t=4, front_t=2, seed=361)
    draw_slab_wedge(c, [(11, 40), (21, 41), (19, 44), (10, 43)], 2, "stone", top_t=4, front_t=2, seed=362)

    draw_limb(c, [(24, 39), (17, 42), (11, 44)], 2.3, 1.4, "cedar", lit=5, mid=3, shd=2, drk=1, seed=363)
    draw_limb(c, [(28, 39), (37, 42), (46, 44)], 2.3, 1.4, "cedar", lit=4, mid=3, shd=1, drk=0, seed=364)
    for sx, sy in ((18, 40), (33, 40), (40, 42)):
        c.R(sx, sy, 3, 2, "yellow", 4)
        c.P(sx + 2, sy + 1, "orange", 2)

    # Off-center left trunk (x=25) + long sweeping right umbrella bough
    draw_limb(c, [(26, 40), (24, 32), (25, 25)], 4.2, 3.2, "cedar", lit=5, mid=3, shd=2, drk=1, seed=365)
    draw_limb(c, [(24, 28), (15, 22), (9, 17)], 2.7, 1.6, "cedar", lit=5, mid=3, shd=2, drk=1, seed=366)
    draw_limb(c, [(25, 26), (20, 18), (16, 13)], 2.4, 1.6, "cedar", lit=5, mid=3, shd=2, drk=1, seed=367)
    draw_limb(c, [(27, 29), (40, 24), (54, 20)], 2.9, 1.7, "cedar", lit=4, mid=3, shd=1, drk=0, seed=368)
    draw_limb(c, [(27, 26), (36, 19), (44, 15)], 2.4, 1.5, "cedar", lit=4, mid=2, shd=1, drk=0, seed=369)

    for tx, ty, dx in ((14, 22, -1), (21, 31, -1), (34, 25, 1), (46, 22, 1), (39, 18, -1)):
        c.P(tx, ty, "yellow", 5)
        c.P(tx + dx, ty, "yellow", 4)
        c.P(tx, ty + 1, "cedar", 2)

    # Two-level terraced flat-crowned 3/4 canopy (high left-center crown + wide lower-right shelf)
    sculpt_lobe(c, 32, 15, 15, 5.0, "midori", base=3, seed=801, tuft=0.13, flat_top=0.55, cast_crease=False)
    sculpt_lobe(c, 50, 19, 11.5, 4.6, "midori", base=3, seed=802, tuft=0.14, flat_top=0.55)
    sculpt_lobe(c, 40, 17, 12.5, 4.6, "midori", base=4, seed=803, tuft=0.13, flat_top=0.55)
    sculpt_lobe(c, 12, 16, 10.5, 4.5, "midori", base=4, seed=804, tuft=0.14, flat_top=0.55, hi_mat="moss", hi_t=4)
    sculpt_lobe(c, 26, 14, 12.0, 4.6, "moss", base=3, seed=805, tuft=0.14, flat_top=0.55, hi_mat="midori", hi_t=5)
    sculpt_lobe(c, 43, 12, 11.0, 4.2, "midori", base=4, seed=806, tuft=0.13, flat_top=0.60, hi_mat="midori", hi_t=6)
    sculpt_lobe(c, 21, 8, 13.5, 4.6, "midori", base=5, seed=807, tuft=0.14, flat_top=0.60, hi_mat="yellow", hi_t=4)

    c.foot_shadow(11, 44, 37, h=2, mat="ink", t=0)
    return c


def gen_spore_acacia_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-spore-acacia-v3 (64x48): Twin diverging thorny trunks + high right-center tabletop crown."""
    c = MaterialCanvas(64, 48, ramps)

    draw_slab_wedge(c, [(19, 39), (45, 38), (48, 42), (17, 42)], 3, "soil", top_t=4, front_t=2, seed=381)
    draw_slab_wedge(c, [(29, 40), (41, 41), (39, 44), (28, 43)], 2, "stone", top_t=4, front_t=2, seed=382)

    draw_limb(c, [(27, 39), (19, 42), (13, 44)], 2.3, 1.4, "cedar", lit=5, mid=3, shd=2, drk=1, seed=383)
    draw_limb(c, [(37, 39), (45, 42), (51, 44)], 2.2, 1.4, "cedar", lit=4, mid=3, shd=1, drk=0, seed=384)
    for sx, sy in ((21, 40), (43, 40)):
        c.R(sx, sy, 3, 2, "yellow", 4)
        c.P(sx + 2, sy + 1, "orange", 2)

    # Twin diverging thorny trunks from shared mound
    draw_limb(c, [(28, 40), (24, 31), (18, 23), (11, 18)], 3.5, 1.7, "cedar", lit=5, mid=3, shd=2, drk=1, seed=385)
    draw_limb(c, [(35, 40), (39, 31), (45, 22), (53, 18)], 3.5, 1.7, "cedar", lit=4, mid=3, shd=1, drk=0, seed=386)
    draw_limb(c, [(24, 30), (29, 21), (26, 15)], 2.4, 1.5, "cedar", lit=5, mid=3, shd=2, drk=1, seed=387)
    draw_limb(c, [(39, 29), (35, 20), (38, 13)], 2.4, 1.5, "cedar", lit=4, mid=2, shd=1, drk=0, seed=388)

    for tx, ty, dx in ((16, 23, -1), (22, 33, -1), (28, 25, 1), (41, 32, 1), (47, 22, 1)):
        c.P(tx, ty, "yellow", 5)
        c.P(tx + dx, ty, "yellow", 4)
        c.P(tx, ty + 1, "cedar", 2)

    # Split twin-tabletop 3/4 canopy plates (high right-center tabletop + sunlit left wing)
    sculpt_lobe(c, 32, 16, 14, 4.8, "midori", base=3, seed=851, tuft=0.13, flat_top=0.55, cast_crease=False)
    sculpt_lobe(c, 13, 18, 11.0, 4.6, "midori", base=4, seed=852, tuft=0.14, flat_top=0.55, hi_mat="moss", hi_t=4)
    sculpt_lobe(c, 51, 18, 11.0, 4.6, "midori", base=3, seed=853, tuft=0.14, flat_top=0.55)
    sculpt_lobe(c, 25, 17, 11.0, 4.5, "moss", base=3, seed=854, tuft=0.14, flat_top=0.55)
    sculpt_lobe(c, 42, 14, 12.0, 4.6, "midori", base=4, seed=855, tuft=0.13, flat_top=0.55)
    sculpt_lobe(c, 19, 11, 12.0, 4.5, "midori", base=5, seed=856, tuft=0.14, flat_top=0.60, hi_mat="yellow", hi_t=4)
    sculpt_lobe(c, 38, 8, 13.5, 4.6, "midori", base=5, seed=857, tuft=0.14, flat_top=0.60, hi_mat="midori", hi_t=6)

    c.foot_shadow(13, 44, 38, h=2, mat="ink", t=0)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 11 & 12. wl-w06-tree-barrel-fig (-v2, -v3) — 48x48
# ═══════════════════════════════════════════════════════════════════════════


def draw_left_hazard_drum(c: MaterialCanvas) -> None:
    """3/4 rusted hazard drum on LEFT-CENTER (cx=20, cy=28) with clear elliptical top plane & yellow band."""
    cx, cy, rx, ry, bh = 20, 28, 8, 3, 13
    for dy in range(bh + ry + 1):
        py = cy + dy
        for dx in range(-rx, rx + 1):
            px = cx + dx - (dy // 6)  # subtle 3/4 leftward lean
            nx = dx / float(rx)
            bot_y = cy + bh + int(round(ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if py > bot_y:
                continue
            in_band = 5 <= dy <= 8
            is_rib = dy in (4, 9)
            mat = "yellow" if in_band else "steel" if is_rib else "cha"
            base = 3 if in_band else 3 if is_rib else 4
            if abs(dx) == rx or py == bot_y:
                c.P(px, py, mat, 1)
            else:
                sh = 1 if nx < -0.30 else 0 if nx < 0.28 else -1
                if h32(px // 3, py // 2, 91) % 4 == 0 and not is_rib:
                    mat, base = "aka", 3
                c.P(px, py, mat, max(1, base + sh))

    # Clear 35% 3/4 elliptical top plane of drum
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d = (dx / float(rx)) ** 2 + (dy / float(ry)) ** 2
            if d <= 1.08:
                px, py = cx + dx, cy + dy
                if d >= 0.74:
                    c.P(px, py, "steel", 5 if dy > 0 and dx < rx - 1 else 2)
                else:
                    is_rust = h32(px // 2, py // 2, 97) % 3 == 0
                    c.P(px, py, "cha" if is_rust else "steel", 5 if (dx < 1 and dy <= 0) else 4)
    c.R(16, 27, 3, 2, "ink", 1)
    c.R(14, 35, 3, 2, "ink", 0)


def gen_barrel_fig_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-barrel-fig-v2 (48x48): Left-placed 3/4 hazard drum leaking left + right-rising strangler fig."""
    c = MaterialCanvas(48, 48, ramps)

    draw_slab_wedge(c, [(11, 40), (40, 39), (42, 43), (9, 43)], 2, "soil", top_t=3, front_t=1, seed=471)
    # Glowing pale-green sludge puddle on FRONT-LEFT
    c.poly(
        [(5, 40), (22, 39), (23, 44), (9, 45), (4, 43)],
        lambda x, y: ("green", 5 if (x - 13) ** 2 + (y - 42) ** 2 < 12 else 4 if y < 44 else 2),
    )
    c.R(11, 41, 4, 2, "foliage", 6)

    draw_left_hazard_drum(c)
    c.poly([(13, 36), (17, 36), (16, 42), (11, 42)], lambda x, y: ("green", 5 if x <= 14 else 4))
    c.VL(14, 37, 5, "foliage", 6)

    # Strangler fig trunk rising on RIGHT (x=30) & wrapping roots across drum side (keeping 3/4 drum top clear!)
    draw_limb(c, [(31, 23), (34, 30), (37, 37), (40, 43)], 2.8, 1.6, "cedar", lit=5, mid=4, shd=2, drk=1, seed=482)
    draw_limb(c, [(29, 24), (27, 31), (23, 36), (25, 43)], 2.4, 1.5, "cedar", lit=5, mid=3, shd=2, drk=1, seed=483)
    draw_limb(c, [(28, 25), (24, 27)], 2.0, 1.4, "wood", lit=5, mid=3, shd=2, drk=1, seed=484)
    draw_limb(c, [(12, 30), (9, 36), (8, 41)], 2.0, 1.4, "wood", lit=4, mid=3, shd=1, drk=0, seed=488)
    draw_limb(c, [(30, 25), (31, 18), (27, 13)], 3.6, 2.7, "cedar", lit=5, mid=3, shd=2, drk=1, seed=485)
    draw_limb(c, [(30, 18), (37, 14)], 2.2, 1.5, "wood", lit=4, mid=3, shd=1, drk=0, seed=486)
    draw_limb(c, [(27, 16), (17, 13)], 2.3, 1.5, "cedar", lit=5, mid=3, shd=2, drk=1, seed=487)

    # 6 bulbous mutant fig canopy lobes
    sculpt_lobe(c, 24, 11, 11, 6.5, "midori", base=3, seed=901, tuft=0.17, cast_crease=False)
    sculpt_lobe(c, 36, 15, 9.2, 6.0, "midori", base=3, seed=902, tuft=0.18)
    sculpt_lobe(c, 12, 15, 9.0, 5.8, "midori", base=4, seed=903, tuft=0.18, hi_mat="green", hi_t=4)
    sculpt_lobe(c, 25, 17, 8.5, 5.2, "midori", base=4, seed=904, tuft=0.16)
    sculpt_lobe(c, 31, 9, 8.8, 5.5, "midori", base=4, seed=905, tuft=0.17, hi_mat="green", hi_t=4)
    sculpt_lobe(c, 19, 8, 9.5, 5.8, "midori", base=5, seed=906, tuft=0.18, hi_mat="green", hi_t=5)

    c.foot_shadow(7, 44, 34, h=2, mat="ink", t=0)
    return c


def draw_horizontal_hazard_drum_34(c: MaterialCanvas) -> None:
    """Horizontal-lying 3/4 rusted hazard drum (x=15..35, y=30..42) with clear 5px sunlit top deck & end ellipse."""
    # Lying cylinder body (x=17..35, y=30..41): top horizontal lit plane y=30..34, front curved belly y=35..41
    for x in range(17, 36):
        in_band = 24 <= x <= 28
        is_rib = x in (23, 29)
        for y in range(30, 42):
            mat = "yellow" if in_band else "steel" if is_rib else "cha"
            if y == 30 or y == 41 or x == 35:
                c.P(x, y, mat, 1)
            elif y <= 34:
                # Crystal-clear 3/4 horizontal top plane of lying cylinder!
                t = 5 if y in (31, 32) else 4
                if not in_band and not is_rib and h32(x // 2, y // 2, 113) % 3 == 0:
                    mat = "steel"
                c.P(x, y, mat, min(c.ramp_len(mat) - 1, t))
            elif y == 35:
                c.P(x, y, mat, min(c.ramp_len(mat) - 1, 5 if in_band else 4))
            else:
                c.P(x, y, mat, 2 if y <= 38 else 1)

    # 3/4 elliptical left end-cap of lying drum (cx=17, cy=35, rx=3, ry=5)
    for dy in range(-5, 6):
        for dx in range(-3, 4):
            d = (dx / 3.0) ** 2 + (dy / 5.2) ** 2
            if d <= 1.05:
                px, py = 17 + dx, 35 + dy
                if d >= 0.72:
                    c.P(px, py, "steel", 4 if dx < 0 else 2)
                else:
                    c.P(px, py, "steel" if (dx + dy) < 1 else "cha", 4 if dy < 0 else 3)
    # Breached rust hole on front-right belly leaking green sludge
    c.R(29, 36, 4, 3, "ink", 0)


def gen_barrel_fig_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-barrel-fig-v3 (48x48): Straddle-root mutant fig crushing horizontal-lying 3/4 hazard drum."""
    c = MaterialCanvas(48, 48, ramps)

    draw_slab_wedge(c, [(8, 40), (37, 39), (40, 43), (7, 43)], 2, "soil", top_t=3, front_t=1, seed=511)
    # Wide front-right radioactive green sludge puddle
    c.poly(
        [(25, 40), (43, 39), (44, 43), (39, 45), (24, 44)],
        lambda x, y: ("green", 5 if (x - 33) ** 2 + (y - 42) ** 2 < 13 else 4 if y < 44 else 2),
    )
    c.R(31, 41, 5, 2, "foliage", 6)

    draw_horizontal_hazard_drum_34(c)
    c.poly([(29, 38), (33, 38), (35, 42), (29, 42)], lambda x, y: ("green", 5 if x <= 31 else 4))
    c.VL(30, 38, 4, "foliage", 6)

    # Straddle-trunk fig rising behind left-center of lying drum & clamping claws over left/right ends
    # (leaves horizontal 3/4 top deck x=20..33 & yellow hazard stripe completely visible!)
    draw_limb(c, [(20, 24), (14, 31), (10, 38), (9, 43)], 2.8, 1.6, "cedar", lit=5, mid=4, shd=2, drk=1, seed=521)
    draw_limb(c, [(21, 25), (19, 31), (18, 38), (17, 43)], 2.3, 1.5, "cedar", lit=5, mid=3, shd=2, drk=1, seed=522)
    draw_limb(c, [(25, 25), (34, 29), (37, 36), (38, 41)], 2.2, 1.4, "wood", lit=4, mid=3, shd=1, drk=0, seed=523)
    draw_limb(c, [(22, 26), (23, 19), (24, 13)], 3.8, 2.8, "cedar", lit=5, mid=3, shd=2, drk=1, seed=524)
    draw_limb(c, [(22, 18), (13, 14)], 2.3, 1.5, "cedar", lit=5, mid=3, shd=2, drk=1, seed=525)
    draw_limb(c, [(25, 18), (34, 14)], 2.3, 1.5, "wood", lit=4, mid=3, shd=1, drk=0, seed=526)

    # Lush 6-lobe mutant fig crown
    sculpt_lobe(c, 24, 11, 11.5, 6.5, "midori", base=3, seed=951, tuft=0.17, cast_crease=False)
    sculpt_lobe(c, 11, 16, 8.8, 5.8, "midori", base=4, seed=952, tuft=0.18, hi_mat="green", hi_t=4)
    sculpt_lobe(c, 36, 16, 9.0, 5.8, "midori", base=3, seed=953, tuft=0.18)
    sculpt_lobe(c, 24, 17, 8.8, 5.2, "midori", base=4, seed=954, tuft=0.16)
    sculpt_lobe(c, 31, 9, 8.8, 5.5, "midori", base=4, seed=955, tuft=0.17, hi_mat="green", hi_t=4)
    sculpt_lobe(c, 17, 8, 9.5, 5.8, "midori", base=5, seed=956, tuft=0.18, hi_mat="green", hi_t=5)

    c.foot_shadow(8, 44, 33, h=2, mat="ink", t=0)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# Registry & Mandatory `fitsWhereBaseFits` Cell-Mask Enforcement
# ═══════════════════════════════════════════════════════════════════════════


BUILDERS = {
    "wl-w06-tree-car-banyan-v2": build_car_banyan_v2,
    "wl-w06-tree-car-banyan-v3": build_car_banyan_v3,
    "wl-w06-tree-mutant-willow-v2": build_mutant_willow_v2,
    "wl-w06-tree-mutant-willow-v3": build_mutant_willow_v3,
    "wl-w06-tree-rebar-oak-v2": gen_rebar_oak_v2,
    "wl-w06-tree-rebar-oak-v3": gen_rebar_oak_v3,
    "wl-w06-tree-scorched-pine-v2": gen_scorched_pine_v2,
    "wl-w06-tree-scorched-pine-v3": gen_scorched_pine_v3,
    "wl-w06-tree-spore-acacia-v2": gen_spore_acacia_v2,
    "wl-w06-tree-spore-acacia-v3": gen_spore_acacia_v3,
    "wl-w06-tree-barrel-fig-v2": gen_barrel_fig_v2,
    "wl-w06-tree-barrel-fig-v3": gen_barrel_fig_v3,
}


def apply_base_cell_mask_and_save(
    canvas: MaterialCanvas,
    base_png: Path,
    out_png: Path,
    prev_sibling: np.ndarray | None,
) -> np.ndarray:
    """Clear any 16x16 cell where basePng has alpha.max() == 0, save, and assert distinctness."""
    base_arr = np.array(Image.open(base_png).convert("RGBA"))
    bh, bw, _ = base_arr.shape
    assert (bw, bh) == (canvas.w, canvas.h), f"Size mismatch: {(canvas.w, canvas.h)} vs {(bw, bh)}"

    for ry in range(bh // 16):
        for rx in range(bw // 16):
            cell_alpha = base_arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, 3]
            if int(cell_alpha.max()) == 0:
                for py in range(ry * 16, (ry + 1) * 16):
                    for px in range(rx * 16, (rx + 1) * 16):
                        canvas.P(px, py, None)

    canvas.save(out_png)
    var_arr = np.array(Image.open(out_png).convert("RGBA"))

    for ry in range(bh // 16):
        for rx in range(bw // 16):
            if int(base_arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, 3].max()) == 0:
                assert int(var_arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, 3].max()) == 0
    assert not np.array_equal(var_arr, base_arr), f"{out_png.name} equals basePng!"
    assert not np.array_equal(var_arr, base_arr[:, ::-1, :]), f"{out_png.name} is mirrored basePng!"
    if prev_sibling is not None:
        assert not np.array_equal(var_arr, prev_sibling), f"{out_png.name} equals sibling v2!"
        assert not np.array_equal(var_arr, prev_sibling[:, ::-1, :]), f"{out_png.name} is mirrored v2!"
    return var_arr


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    catalog = json.loads((CATEGORY_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = catalog["batches"]["wl06_v01"]["items"]

    by_base: dict[str, np.ndarray] = {}
    for item in items:
        sid = item["id"]
        base_rel = item["basePng"]
        base_png = CATEGORY_DIR / base_rel
        out_png = OUT_DIR / f"{sid}.png"
        canvas = BUILDERS[sid](ramps)
        var_arr = apply_base_cell_mask_and_save(canvas, base_png, out_png, by_base.get(base_rel))
        by_base[base_rel] = var_arr
        print(f"Wrote {out_png} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
