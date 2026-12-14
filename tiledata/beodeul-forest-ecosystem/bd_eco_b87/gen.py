#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b87 (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b87/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px stepped pixel cluster (no 1px speckles, no smooth circles)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def draw_moss_bed(mc: MaterialCanvas, tufts: list[tuple[int, int, int, int, str, int]], shadow_y: int) -> None:
    """Build a jagged stepped 3/4 forest-floor moss & humus bed with 2px grounded contact shadow."""
    for idx, (cx, cy, w, h, mat, tone) in enumerate(tufts):
        paint_tuft(mc, cx, cy, w, h, mat, tone, shape=idx)
    xs = [x for x in range(mc.w) if any(mc.on(x, y) for y in range(max(0, shadow_y - 3), min(mc.h, shadow_y + 1)))]
    if xs:
        x0, x1 = min(xs), max(xs)
        for px in range(x0 + 1, x1):
            if not mc.on(px, shadow_y):
                mc.P(px, shadow_y, "oak_foliage", 0)
            elif shadow_y + 1 < mc.h and not mc.on(px, shadow_y + 1) and (px - x0) % 5 != 0:
                mc.P(px, shadow_y + 1, "oak_foliage", 0)


def draw_turkey_fan(mc: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, variant: int = 0) -> None:
    """Sculpt a horizontal 3/4 semicircular turkey-tail shelf with unbroken cream rim & concentric bands."""
    pts: set[tuple[int, int]] = set()
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            nx, ny = dx / max(1.0, float(rx)), dy / max(1.0, float(ry))
            scallop = 0.12 if ((dx + variant) // 2) % 2 == 0 and dy >= 0 else 0.0
            if nx * nx + ny * ny <= 1.06 + scallop and ny >= -0.65:
                pts.add((cx + dx, cy + dy))

    for (px, py) in pts:
        if (px, py + 1) not in pts and mc.on(px, py + 1):
            g = mc.get(px, py + 1)
            if g and g[0] in ("oak_bark", "red_cedar", "moss_olive"):
                mc.P(px, py + 1, "oak_bark", 0)

    hx, hy = cx - 0.6, cy - ry * 0.55
    for (px, py) in pts:
        dist = math.hypot((px - hx) / max(1.0, rx * 1.15), (py - hy) / max(1.0, ry * 1.55))
        is_front = (px, py + 1) not in pts and py >= cy
        if is_front or dist >= 0.78:
            mc.P(px, py, "birch_cream", 6 if px <= cx + 1 else 5)
        elif dist >= 0.54:
            mc.P(px, py, "autumn_amber" if variant % 2 == 0 else "fungi_berry", 4 if px <= cx else 3)
        elif dist >= 0.30:
            mc.P(px, py, "terracotta", 4 if px <= cx else 3)
        else:
            mc.P(px, py, "terracotta", 2 if px <= cx else 1)


def build_turkey_tail_log(ramps: PaletteRamps) -> MaterialCanvas:
    """48x32 3/4 fallen mossy oak trunk banded with concentric fan-shaped turkey-tail fungi."""
    mc = MaterialCanvas(48, 32, ramps)
    draw_moss_bed(
        mc,
        [
            (9, 22, 7, 4, "oak_foliage", 1), (16, 24, 9, 4, "oak_foliage", 1),
            (25, 25, 10, 4, "oak_foliage", 1), (34, 26, 9, 4, "oak_foliage", 0),
            (41, 25, 7, 3, "oak_foliage", 0), (6, 20, 6, 3, "moss_olive", 2),
            (13, 24, 6, 3, "moss_olive", 2), (29, 26, 7, 3, "moss_olive", 1),
        ],
        shadow_y=27,
    )

    for px in range(5, 42):
        u = (px - 5) / 36.0
        cy, rad = 13.0 + 5.8 * u + 0.5 * math.sin(u * 3.1), 5.6 + 0.5 * u
        y0 = int(round(cy - rad)) + ((8 - px) // 2 if px < 8 else 0)
        y1 = int(round(cy + rad)) - ((7 - px) // 2 if px < 8 else 0)
        span = max(1, y1 - y0)
        for py in range(y0, y1 + 1):
            rel = (py - y0) / float(span)
            furrow = ((px + py * 2) // 5 + py // 2) % 4
            if rel < 0.18:
                mc.P(px, py, "oak_bark", 4 if (furrow != 0 and px < 37) else 3)
            elif rel < 0.46:
                mc.P(px, py, "oak_bark", 4 if furrow == 1 else (3 if furrow != 3 else 2))
            elif rel < 0.74:
                mc.P(px, py, "oak_bark", 2 if furrow in (0, 1) else 1)
            else:
                mc.P(px, py, "oak_bark", 1 if (rel < 0.88 and furrow == 1) else 0)

    for dy in range(-2, 2):
        for dx in range(-2, 3):
            if dx * dx + dy * dy <= 5:
                mc.P(14 + dx, 8 + dy, "oak_bark", 3 if dx <= 0 else 1)
    for dx in range(-1, 2):
        mc.P(14 + dx, 6, "birch_cream", 5 if dx <= 0 else 4)
        mc.P(14 + dx, 7, "red_cedar", 3)

    for py in range(13, 26):
        for px in range(38, 45):
            nx, ny = (px - 41) / 3.4, (py - 19) / 5.6
            d = nx * nx + ny * ny
            if d <= 1.06:
                if d >= 0.76:
                    mc.P(px, py, "oak_bark", 2 if (ny < 0 and nx < 0) else (1 if ny < 0.3 else 0))
                elif d >= 0.44:
                    mc.P(px, py, "birch_cream", 5 if (nx + ny < 0) else 3)
                elif d >= 0.14:
                    mc.P(px, py, "red_cedar", 4 if nx <= 0 else 3)
                else:
                    mc.P(px, py, "oak_bark", 1)
    mc.P(41, 19, "oak_bark", 1)
    mc.P(42, 20, "oak_bark", 0)

    for idx, (mx, my, mw, mh, mmat, mt) in enumerate([
        (9, 10, 6, 3, "moss_olive", 4), (7, 11, 5, 3, "moss_olive", 5),
        (11, 12, 6, 3, "oak_foliage", 3), (6, 13, 4, 3, "oak_foliage", 4),
        (26, 13, 6, 3, "moss_olive", 4), (24, 12, 4, 2, "moss_olive", 5),
        (18, 24, 7, 3, "moss_olive", 3), (17, 23, 4, 2, "moss_olive", 4),
        (32, 25, 6, 3, "oak_foliage", 2),
    ]):
        paint_tuft(mc, mx, my, mw, mh, mmat, mt, shape=idx + 3)

    for bx, by, brx, bry, var in [
        (20, 11, 4, 2, 0), (32, 14, 4, 2, 1), (15, 15, 5, 3, 1),
        (24, 16, 5, 3, 0), (19, 20, 4, 2, 2), (30, 20, 5, 3, 0),
    ]:
        draw_turkey_fan(mc, bx, by, brx, bry, variant=var)
    return mc


def draw_morel(mc: MaterialCanvas, cx: int, base_y: int, cap_w: int, cap_h: int, stem_h: int, seed: int) -> None:
    """Sculpt one chunky 3/4 honeycomb-pitted warm-tan morel mushroom on a stout cream stem."""
    for dx in range(-cap_w // 2, cap_w // 2 + 1):
        if mc.on(cx + dx, base_y):
            mc.P(cx + dx, base_y, "oak_foliage", 0 if dx >= 0 else 1)

    stem_w = 3 if cap_w <= 6 else 4
    sx0, sy0 = cx - stem_w // 2, base_y - stem_h
    for dy in range(stem_h):
        for dx in range(stem_w):
            rel = dx / max(1.0, float(stem_w - 1))
            t = (3 if rel < 0.4 else 1) if dy == 0 else (6 if rel < 0.34 else (4 if rel < 0.72 else 2))
            mc.P(sx0 + dx, sy0 + dy, "birch_cream", t)

    cap_bot, cap_top = sy0, sy0 - cap_h + 1
    cap_pts: set[tuple[int, int]] = set()
    for py in range(cap_top, cap_bot + 1):
        v = (py - cap_top) / max(1.0, float(cap_h - 1))
        half_w = max(1.5, (cap_w * 0.53) * math.sin(min(1.0, v * 0.84 + 0.20) * math.pi * 0.78))
        rib = 0.42 if ((py + seed) // 2) % 2 == 1 and 0.18 < v < 0.90 else 0.0
        for px in range(int(math.ceil(cx - half_w - rib)), int(math.floor(cx + half_w + rib)) + 1):
            cap_pts.add((px, py))

    for (px, py) in cap_pts:
        nx = (px - cx) / max(1.0, cap_w * 0.5)
        ny = (py - (cap_top + cap_bot) * 0.5) / max(1.0, cap_h * 0.5)
        lit = -0.60 * nx - 0.55 * ny
        is_bot, is_rt = (px, py + 1) not in cap_pts, (px + 1, py) not in cap_pts
        if is_bot and nx > -0.25:
            mc.P(px, py, "oak_bark", 1 if nx < 0.3 else 0)
        elif is_rt and nx > 0.45 and ny > -0.25:
            mc.P(px, py, "red_cedar", 1)
        elif lit > 0.36:
            mc.P(px, py, "birch_cream", 4)
        else:
            mc.P(px, py, "red_cedar", 6 if lit > -0.02 else (5 if lit > -0.38 else 3))

    for r_idx, py in enumerate(range(cap_top + 1, cap_bot, 2)):
        offset = ((r_idx + seed) % 2) - (cap_w // 2) + 1
        for px in range(cx + offset, cx + cap_w // 2, 3):
            if (px + 1, py) in cap_pts and (px + 2, py) in cap_pts:
                cells = [(px, py), (px + 1, py)]
                if all(c in cap_pts and (c[0], c[1] - 1) in cap_pts and (c[0], c[1] + 1) in cap_pts for c in cells):
                    nx = (px - cx) / max(1.0, cap_w * 0.5)
                    mc.P(px, py, "oak_bark", 1 if nx < -0.1 else 0)
                    mc.P(px + 1, py, "red_cedar", 2 if nx < -0.1 else 1)


def build_morel_cluster(ramps: PaletteRamps) -> MaterialCanvas:
    """32x16 four chunky 3/4 Y-staggered honeycomb morel mushrooms on cream stems in mossy soil."""
    mc = MaterialCanvas(32, 16, ramps)
    draw_moss_bed(
        mc,
        [
            (12, 11, 8, 3, "moss_olive", 3), (21, 11, 8, 3, "moss_olive", 2),
            (6, 13, 7, 3, "moss_olive", 4), (15, 13, 10, 3, "oak_foliage", 3),
            (24, 13, 8, 3, "oak_foliage", 2), (9, 14, 8, 2, "oak_foliage", 2),
            (17, 14, 10, 2, "oak_foliage", 1), (25, 14, 6, 2, "oak_bark", 0),
        ],
        shadow_y=15,
    )
    draw_morel(mc, cx=12, base_y=12, cap_w=8, cap_h=8, stem_h=3, seed=1)
    draw_morel(mc, cx=22, base_y=12, cap_w=7, cap_h=7, stem_h=3, seed=2)
    draw_morel(mc, cx=6, base_y=14, cap_w=7, cap_h=7, stem_h=2, seed=0)
    draw_morel(mc, cx=17, base_y=14, cap_w=7, cap_h=6, stem_h=2, seed=3)
    paint_tuft(mc, 10, 14, 4, 2, "moss_olive", 4, shape=1)
    paint_tuft(mc, 21, 14, 4, 2, "moss_olive", 3, shape=2)
    paint_tuft(mc, 16, 15, 5, 1, "oak_foliage", 1, shape=0)
    return mc


def draw_parasol_mushroom(
    mc: MaterialCanvas, stem_x: int, base_y: int, cap_cx: int, cap_cy: int, rx: int, ry: int, ring_y: int, curve_dx: float
) -> None:
    """Sculpt a tall slender-stemmed 3/4 parasol mushroom with symmetrical double ring & scaly umbo cap."""
    top_y = cap_cy + 1
    span_y = max(1, base_y - top_y)
    shaft_w = 3 if rx >= 8 else 2
    ring_ix0 = stem_x - shaft_w // 2
    for py in range(top_y, base_y + 1):
        v = (py - top_y) / float(span_y)
        cx_s = stem_x + curve_dx * math.sin(v * math.pi)
        cur_w = shaft_w + (1 if v > 0.86 else 0)
        ix0 = int(round(cx_s - (cur_w - 1) * 0.5))
        if py == ring_y:
            ring_ix0 = ix0
        band = ((py // 2) % 3 == 1) and (0.40 < v < 0.85)
        for dx in range(cur_w):
            rel = dx / max(1.0, float(cur_w - 1))
            if py <= top_y + 2 or py == ring_y + 1:
                mc.P(ix0 + dx, py, "birch_cream", 1 if rel >= 0.45 else 2)
            elif band and rel >= 0.35:
                mc.P(ix0 + dx, py, "red_cedar", 5 if rel < 0.65 else 4)
            else:
                mc.P(ix0 + dx, py, "birch_cream", 5 if rel < 0.35 else (4 if rel < 0.75 else 2))

    ring_w = shaft_w + 2
    for dx in range(ring_w):
        rel = dx / max(1.0, float(ring_w - 1))
        mc.P(ring_ix0 - 1 + dx, ring_y - 1, "birch_cream", 6 if rel < 0.4 else (4 if rel < 0.78 else 2))
        mc.P(ring_ix0 - 1 + dx, ring_y, "birch_cream", 4 if rel < 0.4 else (3 if rel < 0.78 else 1))

    cap_pts: set[tuple[int, int]] = set()
    for dy in range(-ry - 1, ry + 2):
        for dx in range(-rx, rx + 1):
            nx, ny = dx / max(1.0, float(rx)), dy / max(1.0, ry * (1.05 if dy < 0 else 0.88))
            umbo = 0.22 if abs(dx) <= 2 and dy < 0 else 0.0
            scallop = 0.09 if ((dx + 9) // 3) % 2 == 0 and dy >= 0 else 0.0
            if nx * nx + ny * ny <= 1.02 + umbo + scallop:
                cap_pts.add((cap_cx + dx, cap_cy + dy))

    for (px, py) in cap_pts:
        dx, dy = px - cap_cx, py - cap_cy
        nx, ny = dx / max(1.0, float(rx)), dy / max(1.0, float(ry))
        is_bot, is_rt = (px, py + 1) not in cap_pts, (px + 1, py) not in cap_pts
        if is_bot and dy >= 1:
            mc.P(px, py, "birch_cream", 2 if (dx < 0 and px % 2 == 0) else 1)
        elif py == cap_cy + ry - 1 and abs(nx) < 0.72 and dy >= 2:
            mc.P(px, py, "birch_cream", 3 if dx < 0 else 2)
        else:
            lit = -0.55 * nx - 0.65 * ny
            t = 2 if (is_rt and nx > 0.55 and ny > -0.1) else (6 if lit > 0.35 else (5 if lit > -0.08 else (4 if lit > -0.45 else 3)))
            mc.P(px, py, "birch_cream", t)

    umbo_y = cap_cy - max(1, ry // 3)
    for dy in range(-2, 2):
        for dx in range(-3, 4):
            if (dx * dx) / 9.5 + (dy * dy) / 3.6 <= 1.0 and (cap_cx + dx, umbo_y + dy) in cap_pts:
                sun = dx <= -1 and dy <= 0
                mc.P(cap_cx + dx, umbo_y + dy, "red_cedar" if sun else "oak_bark", 4 if sun else (1 if (dx >= 2 or dy >= 1) else 2))

    for ox, oy, sw, sh, smat, st in [
        (-rx + 3, 0, 2, 2, "red_cedar", 4), (-rx // 2, -ry // 2 + 1, 2, 2, "red_cedar", 3),
        (rx // 2 - 1, -ry // 2 + 1, 2, 2, "oak_bark", 2), (-rx // 2 - 1, 2, 3, 2, "red_cedar", 3),
        (0, 2, 3, 2, "oak_bark", 2), (rx // 2, 1, 2, 2, "oak_bark", 1),
    ]:
        for sdy in range(sh):
            for sdx in range(sw):
                qx, qy = cap_cx + ox + sdx, cap_cy + oy + sdy
                if (qx, qy) in cap_pts and (qx, qy + 1) in cap_pts:
                    mc.P(qx, qy, smat, st)


def build_parasol_tall(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 two tall slender-stemmed 3/4 cream-and-brown parasol mushrooms casting shadows over moss."""
    mc = MaterialCanvas(32, 32, ramps)
    draw_moss_bed(
        mc,
        [
            (11, 24, 10, 4, "moss_olive", 3), (6, 25, 7, 4, "moss_olive", 4),
            (19, 25, 10, 4, "moss_olive", 2), (25, 26, 8, 4, "moss_olive", 3),
            (9, 27, 9, 4, "oak_foliage", 2), (16, 28, 11, 4, "oak_foliage", 1),
            (23, 28, 9, 4, "oak_foliage", 1), (5, 24, 5, 3, "moss_olive", 5),
            (12, 26, 8, 3, "oak_foliage", 0), (21, 28, 7, 3, "oak_foliage", 0),
        ],
        shadow_y=30,
    )
    draw_parasol_mushroom(mc, stem_x=12, base_y=26, cap_cx=12, cap_cy=7, rx=9, ry=4, ring_y=14, curve_dx=-0.7)
    draw_parasol_mushroom(mc, stem_x=21, base_y=28, cap_cx=21, cap_cy=15, rx=7, ry=3, ring_y=21, curve_dx=0.5)
    paint_tuft(mc, 9, 27, 4, 2, "moss_olive", 3, shape=1)
    paint_tuft(mc, 18, 29, 4, 2, "oak_foliage", 2, shape=2)
    paint_tuft(mc, 25, 28, 4, 2, "moss_olive", 3, shape=0)
    return mc


def draw_shiitake_cap(mc: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, stem_dx: int, crack_seed: int) -> None:
    """Sculpt a rich dark-roasted brown 3/4 cracked-cap shiitake with cream gill rim & connected fissure."""
    pts: set[tuple[int, int]] = set()
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            nx, ny = dx / max(1.0, float(rx)), dy / max(1.0, float(ry))
            step = 0.10 if ((dx + cy) // 2) % 2 == 0 else 0.0
            if nx * nx + ny * ny <= 1.05 + step:
                pts.add((cx + dx, cy + dy))

    for (px, py) in pts:
        for sdy in (1, 2):
            if (px, py + sdy) not in pts and mc.on(px, py + sdy):
                g = mc.get(px, py + sdy)
                if g and g[0] in ("oak_bark", "birch_cream"):
                    mc.P(px, py + sdy, "oak_bark", 0)

    if stem_dx != 0:
        sx = cx + stem_dx
        for dy in range(0, 3):
            for dx in range(-1, 1):
                mc.P(sx + dx, cy + ry + dy, "birch_cream", 5 if dx < 0 else 3)

    # Rich dark chocolate-umber shiitake cap (red_cedar 1..4 + oak_bark 0..2, zero orange!)
    for (px, py) in pts:
        dx, dy = px - cx, py - cy
        nx, ny = dx / max(1.0, float(rx)), dy / max(1.0, float(ry))
        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        if is_bot and dy >= 1 and abs(nx) < 0.78:
            mc.P(px, py, "birch_cream", 5 if dx <= 0 else 3)
            continue
        lit = -0.58 * nx - 0.62 * ny
        if (is_bot and dy >= 0) or (is_rt and nx > 0.45 and ny > -0.1):
            mc.P(px, py, "red_cedar", 0 if (nx > 0.45 and ny > 0.15) else 1)
        elif lit > 0.34:
            mc.P(px, py, "red_cedar", 4)
        elif lit > -0.05:
            mc.P(px, py, "red_cedar", 3)
        elif lit > -0.40:
            mc.P(px, py, "red_cedar", 2)
        else:
            mc.P(px, py, "oak_bark", 1)

    # Connected 3-4px diagonal/L-shaped cream 'hwagugo' star fissure across upper-left brown dome
    fissure = [(-2, -1), (-1, -1), (0, 0), (-1, 0)] if crack_seed % 2 == 0 else [(-1, -1), (0, -1), (0, 0), (1, 0)]
    for idx_f, (fdx, fdy) in enumerate(fissure):
        qx, qy = cx + fdx, cy + fdy
        if (qx, qy) in pts and (qx, qy + 1) in pts:
            mc.P(qx, qy, "birch_cream", 5 if idx_f < 2 else 4)


def build_shiitake_stump(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 3/4 leaning oak log billet sprouting rich brown cracked-cap shiitake mushrooms."""
    mc = MaterialCanvas(32, 32, ramps)
    draw_moss_bed(
        mc,
        [
            (10, 25, 7, 4, "moss_olive", 3), (17, 26, 11, 4, "oak_foliage", 2),
            (24, 26, 8, 4, "moss_olive", 2), (8, 27, 7, 3, "oak_foliage", 2),
            (15, 28, 10, 3, "oak_foliage", 1), (23, 28, 8, 3, "oak_foliage", 1),
        ],
        shadow_y=29,
    )

    paint_tuft(mc, 9, 22, 6, 3, "slate_stone", 4, shape=1)
    paint_tuft(mc, 9, 24, 6, 3, "slate_stone", 2, shape=2)
    mc.HL(7, 25, 4, "slate_stone", 0)

    # Leaning 3/4 cylindrical warm weathered oak billet (sunlit tan-brown left -> shaded right)
    for py in range(6, 28):
        v = (py - 6) / 21.0
        cx, rad = 13.0 + 5.8 * v, 5.5 + 0.4 * math.sin(v * math.pi)
        ix0, ix1 = int(round(cx - rad)), int(round(cx + rad))
        if py >= 26:
            ix0, ix1 = ix0 + 1, ix1 - 1
        span = max(1, ix1 - ix0)
        for px in range(ix0, ix1 + 1):
            rel = (px - ix0) / float(span)
            plate = ((py // 3) + (px // 2)) % 3
            if rel < 0.30:
                mc.P(px, py, "oak_bark", 4 if (v < 0.8 and plate != 2) else 3)
            elif rel < 0.62:
                mc.P(px, py, "oak_bark", 3 if plate == 0 else 2)
            else:
                mc.P(px, py, "oak_bark", 1 if rel < 0.85 else 0)

    for py in range(3, 10):
        for px in range(7, 20):
            nx, ny = (px - 13.0) / 5.8, (py - 6.4 - ((px - 13.0) / 5.8) * 0.25) / 3.3
            d = nx * nx + ny * ny
            if d <= 1.06:
                if d >= 0.76:
                    mc.P(px, py, "oak_bark", 3 if (ny > 0 and nx < 0.3) else (2 if nx < 0 else 1))
                elif d >= 0.40:
                    mc.P(px, py, "birch_cream", 5 if (nx + ny < 0.1) else 4)
                elif d >= 0.12:
                    mc.P(px, py, "red_cedar", 4 if nx <= 0 else 3)
                else:
                    mc.P(px, py, "oak_bark", 2)
    mc.P(13, 6, "oak_bark", 1)
    mc.P(14, 7, "oak_bark", 1)

    paint_tuft(mc, 14, 17, 4, 2, "moss_olive", 3, shape=1)
    paint_tuft(mc, 15, 26, 5, 3, "moss_olive", 4, shape=0)
    paint_tuft(mc, 22, 26, 5, 3, "moss_olive", 3, shape=2)

    draw_shiitake_cap(mc, cx=20, cy=10, rx=4, ry=2, stem_dx=-1, crack_seed=1)
    draw_shiitake_cap(mc, cx=8, cy=13, rx=4, ry=3, stem_dx=2, crack_seed=0)
    draw_shiitake_cap(mc, cx=16, cy=14, rx=4, ry=3, stem_dx=0, crack_seed=1)
    draw_shiitake_cap(mc, cx=23, cy=18, rx=4, ry=3, stem_dx=-2, crack_seed=0)
    draw_shiitake_cap(mc, cx=15, cy=21, rx=5, ry=3, stem_dx=0, crack_seed=0)
    return mc


def clean_single_pixel_noise(mc: MaterialCanvas) -> None:
    """Remove accidental 1px isolated speckles surrounded on all 4 sides by a single uniform neighbor."""
    updates: list[tuple[int, int, str, int]] = []
    for y in range(1, mc.h - 1):
        for x in range(1, mc.w - 1):
            cur = mc.get(x, y)
            if cur is None:
                continue
            nbs = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
            valid = [g for g in nbs if g is not None]
            if len(valid) == 4 and all(g != cur for g in valid):
                top_nb = max(set(valid), key=valid.count)
                if valid.count(top_nb) >= 3:
                    updates.append((x, y, top_nb[0], top_nb[1]))
    for x, y, mat, t in updates:
        mc.P(x, y, mat, t)


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "bd-eco-fungi-turkey-tail-log": build_turkey_tail_log,
        "bd-eco-fungi-morel-cluster": build_morel_cluster,
        "bd-eco-fungi-parasol-tall": build_parasol_tall,
        "bd-eco-fungi-shiitake-stump": build_shiitake_stump,
    }
    for item_id, fn in builders.items():
        mc = fn(ramps)
        clean_single_pixel_noise(mc)
        out_path = mc.save(OUT_DIR / f"{item_id}.png")
        print(f"Generated {out_path} ({mc.w}x{mc.h})")


if __name__ == "__main__":
    main()
