#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b88 (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b88/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px stepped pixel tuft/shelf (no smooth circles, no 1px speckles)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            elif w >= 4 and h == 2 and ((dy == 0 and dx == w - 1 and shape % 2 == 0) or (dy == 1 and dx == 0 and shape % 2 == 1)):
                continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def draw_cyl_stem(mc: MaterialCanvas, pts: list[tuple[float, float]], width: int, mat: str, t_lit: int, t_mid: int, t_shd: int) -> None:
    """Sculpt a curved 3D 45-deg top-left lit cylindrical stalk or root."""
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
        for s in range(steps + 1):
            u = s / steps
            cx = int(round(x0 + (x1 - x0) * u))
            cy = int(round(y0 + (y1 - y0) * u))
            xl = cx - width // 2
            for dx in range(width):
                tone = t_lit if dx == 0 else (t_shd if dx == width - 1 else t_mid)
                mc.P(xl + dx, cy, mat, tone)


def clean_isolated_speckles(mc: MaterialCanvas, protect_mats: tuple[str, ...] = ()) -> None:
    """Merge accidental isolated 1px single-tone confetti while keeping >=2px clusters sharp."""
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None or cur[0] in protect_mats:
                    continue
                nbs = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [g for g in nbs if g is not None]
                if valid.count(cur) == 0 and len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def paint_inkcap_bell(mc: MaterialCanvas, cx: int, y_top: int, widths: list[int], *, cool: bool = False, drips: tuple[int, ...] = (-2, 2)) -> None:
    """Sculpt a stepped 3/4 fluted pale cream-grey bell inkcap with dark dripping rim."""
    h = len(widths)
    for dy, rw in enumerate(widths):
        py, xl = y_top + dy, cx - rw // 2
        v = dy / max(1, h - 1)
        for dx in range(rw):
            px, rel = xl + dx, dx / max(1, rw - 1)
            if dy == h - 1:
                mc.P(px, py, "red_cedar" if rel > 0.3 else "roman_marble", 0)
            elif dy == h - 2:
                if rel < 0.28:
                    mc.P(px, py, "roman_marble", 2)
                elif rel < 0.68:
                    mc.P(px, py, "roman_marble", 1)
                else:
                    mc.P(px, py, "red_cedar", 0)
            else:
                flute = ((dx // 2) % 2 == 0) and (0.22 <= v <= 0.72)
                if cool:
                    tone = 5 if (v < 0.34 and rel < 0.52) else (4 if (rel < 0.45 or flute) else (3 if rel < 0.78 else 2))
                    mc.P(px, py, "slate_stone" if tone <= 4 else "roman_marble", tone)
                else:
                    if v < 0.32:
                        tone = 5 if rel < 0.56 else (4 if rel < 0.84 else 3)
                    else:
                        tone = 5 if (rel < 0.28 and flute) else (4 if rel < 0.58 else (3 if rel < 0.84 else 2))
                    mc.P(px, py, "roman_marble", tone)
    if h >= 6:
        mc.R(cx - 2, y_top + 1, 2, 1, "roman_marble", 6)
        mc.R(cx - 2, y_top + 3, 2, 1, "birch_cream", 5)
    for off in drips:
        mc.P(cx + off, y_top + h, "red_cedar", 0)


def build_fungi_inkcap_pale(ramps: PaletteRamps) -> MaterialCanvas:
    """32x16 staggered 3/4 cluster of bell-shaped pale cream-grey inkcap mushrooms with dark dripping rims."""
    mc = MaterialCanvas(32, 16, ramps)
    for cx, cy, w, h, m, t, sh in (
        (8, 12, 8, 3, "moss_olive", 2, 0),
        (16, 12, 10, 3, "oak_foliage", 2, 1),
        (24, 12, 8, 3, "moss_olive", 1, 2),
        (5, 13, 6, 2, "moss_olive", 3, 1),
        (27, 13, 6, 2, "oak_foliage", 1, 0),
    ):
        paint_tuft(mc, cx, cy, w, h, m, t, shape=sh)

    # Back-right tall silvery-grey bell (cx=21, y=1..12)
    draw_cyl_stem(mc, [(21, 7), (21, 12)], 3, "birch_cream", 5, 3, 1)
    paint_inkcap_bell(mc, 21, 1, [3, 5, 7, 7, 9, 9], cool=True, drips=(-3, 2))

    # Back-left mid-tall cream-grey bell (cx=10, y=1..12)
    draw_cyl_stem(mc, [(10, 7), (10, 12)], 3, "birch_cream", 5, 4, 1)
    paint_inkcap_bell(mc, 10, 1, [3, 5, 7, 7, 9, 9], cool=False, drips=(-3, 1))

    # Mid-right flaring mature inkcap with upturned deliquescing rim (cx=26, y=6..13)
    draw_cyl_stem(mc, [(26, 10), (26, 13)], 2, "birch_cream", 5, 3, 1)
    mc.HL(24, 6, 4, "roman_marble", 5)
    mc.HL(23, 7, 6, "roman_marble", 4)
    mc.HL(22, 8, 8, "slate_stone", 3)
    mc.HL(22, 9, 8, "red_cedar", 0)
    mc.P(21, 8, "roman_marble", 0)
    mc.P(30, 8, "red_cedar", 0)
    mc.P(28, 10, "red_cedar", 0)

    # Center-foreground hero bell overlapping both back stalks (cx=15, y=3..14)
    draw_cyl_stem(mc, [(15, 9), (15, 14)], 3, "birch_cream", 6, 4, 1)
    paint_inkcap_bell(mc, 15, 3, [3, 5, 7, 9, 9, 11], cool=False, drips=(-4, 0, 4))
    mc.P(11, 10, "red_cedar", 0)

    # Front-left young unopened egg-bell (cx=5, y=7..14)
    draw_cyl_stem(mc, [(5, 11), (5, 14)], 2, "birch_cream", 5, 4, 1)
    paint_inkcap_bell(mc, 5, 7, [3, 5, 5, 7], cool=False, drips=(-2, 2))

    paint_tuft(mc, 12, 13, 4, 2, "moss_olive", 4, shape=1)
    paint_tuft(mc, 19, 13, 4, 2, "moss_olive", 3, shape=2)
    clean_isolated_speckles(mc, protect_mats=("red_cedar",))
    mc.foot_shadow(3, 14, 26, h=2, mat="oak_foliage", t=0)
    return mc


def paint_sulfur_fan(mc: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, lobes: tuple[tuple[int, int, int, int], ...], bias: int = 0) -> None:
    """Sculpt a 3/4 wavy chicken-of-the-woods fan shelf (zonate orange core -> sulfur-yellow ruffled lip)."""
    pts: set[tuple[int, int]] = set()
    for ox, oy, lw, lh in lobes:
        bx, by = cx + ox - lw // 2, cy + oy - lh // 2
        for dy in range(lh):
            for dx in range(lw):
                if lw >= 5 and lh >= 3 and dy in (0, lh - 1) and dx in (0, lw - 1):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 2:
                    pts.add((px, py))
    for px, py in pts:
        if (px, py + 1) not in pts and mc.on(px, py + 1):
            mc.P(px, py + 1, "autumn_amber", 0)
        if (px, py - 1) not in pts and mc.on(px, py - 1):
            g = mc.get(px, py - 1)
            if g and g[0] in ("autumn_amber", "ginkgo_gold"):
                mc.P(px, py - 1, "autumn_amber", 1)
    for px, py in pts:
        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts
        nx = (px - cx) / max(1.0, float(rx))
        ny = (py - (cy - ry * 0.35)) / max(1.0, float(ry))
        rad = math.hypot(nx * 0.85, max(0.0, ny) * 1.15)
        if is_bot and ny > 0.25:
            mc.P(px, py, "autumn_amber" if nx > 0.32 else "ginkgo_gold", 1 if nx > 0.32 else max(1, 2 + bias))
        elif (is_bot or is_lf or is_rt or rad > 0.76) and ny >= -0.15:
            mc.P(px, py, "ginkgo_gold", min(5, max(3, (5 if (nx < 0.28 and not is_rt) else 4) + bias)))
        elif rad > 0.45:
            mc.P(px, py, "autumn_amber", min(5, max(2, (5 if (nx < -0.15 and is_top) else (4 if nx < 0.35 else 3)) + bias)))
        else:
            mc.P(px, py, "autumn_amber", max(1, (3 if nx < 0.15 else 2) + bias))


def build_fungi_sulfur_shelf(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 3/4 old dark stump draped in bright golden-orange ruffled chicken-of-the-woods shelf fungi."""
    mc = MaterialCanvas(32, 32, ramps)
    for py in range(7, 27):
        spread = max(0, (py - 18) // 2)
        xl, xr = 7 - spread, 24 + spread
        for px in range(xl, xr + 1):
            rel = (px - xl) / max(1, xr - xl)
            fur = ((px // 2) + (py // 5)) % 3
            if rel < 0.22:
                mc.P(px, py, "oak_bark", 3 if fur != 2 else 2)
            elif rel < 0.48:
                mc.P(px, py, "oak_bark", 2 if fur == 0 else 1)
            elif rel < 0.74:
                mc.P(px, py, "red_cedar", 2 if fur == 1 else 1)
            else:
                mc.P(px, py, "red_cedar", 0)

    draw_cyl_stem(mc, [(8, 22), (5, 25), (3, 28)], 4, "oak_bark", 3, 2, 0)
    draw_cyl_stem(mc, [(14, 23), (13, 26), (12, 29)], 4, "oak_bark", 2, 1, 0)
    draw_cyl_stem(mc, [(19, 23), (20, 26), (21, 29)], 4, "oak_bark", 2, 1, 0)
    draw_cyl_stem(mc, [(23, 22), (26, 25), (28, 28)], 4, "red_cedar", 2, 1, 0)

    # Jagged broken back-left bark snag + 35% 3/4 foreshortened cut heartwood top plane (y=4..11)
    mc.R(8, 3, 4, 4, "oak_bark", 2)
    mc.R(9, 2, 2, 2, "oak_bark", 3)
    mc.R(12, 3, 3, 3, "oak_bark", 1)
    for py in range(4, 12):
        dy = (py - 7.5) / 3.8
        hw = int(round(8.5 * math.sqrt(max(0.0, 1.0 - dy * dy))))
        for px in range(15 - hw, 15 + hw + 1):
            dx = (px - 15) / 8.5
            r = math.hypot(dx, dy)
            if r > 0.84:
                mc.P(px, py, "oak_bark", 4 if (py >= 9 and dx < 0.55) else (1 if dx < 0 else 0))
            elif r < 0.28:
                mc.P(px, py, "red_cedar", 0 if dx >= 0 else 1)
            elif 0.50 <= r <= 0.64:
                mc.P(px, py, "oak_bark", 2 if dx < 0.3 else 1)
            else:
                mc.P(px, py, "birch_cream" if (dx < 0.15 and py <= 8) else "oak_bark", 3 if dx < 0.25 else 2)
    mc.line(15, 7, 20, 9, "red_cedar", 0)

    for cx, cy, w, h, m, t, sh in ((21, 6, 5, 3, "moss_olive", 3, 0), (20, 5, 4, 2, "moss_olive", 4, 1), (7, 27, 5, 3, "moss_olive", 3, 2), (6, 26, 4, 2, "moss_olive", 4, 1), (25, 27, 5, 2, "oak_foliage", 2, 0)):
        paint_tuft(mc, cx, cy, w, h, m, t, shape=sh)

    # 5 overlapping scalloped 3/4 bracket tiers with crisp inter-shelf shadow separation
    paint_sulfur_fan(mc, 10, 11, 7, 4, ((-3, 0, 6, 4), (1, 0, 7, 4), (-1, 1, 8, 3)), bias=0)
    paint_sulfur_fan(mc, 22, 16, 7, 4, ((-2, 0, 7, 4), (2, 1, 7, 4), (0, 2, 6, 3)), bias=-1)
    paint_sulfur_fan(mc, 15, 15, 8, 5, ((-4, 0, 6, 4), (1, 0, 8, 4), (4, 1, 6, 3), (-1, 2, 8, 3)), bias=0)
    paint_sulfur_fan(mc, 10, 21, 7, 4, ((-3, 0, 6, 4), (2, 0, 7, 4), (0, 1, 8, 3)), bias=0)
    paint_sulfur_fan(mc, 18, 23, 4, 3, ((0, 0, 6, 3), (-1, 1, 5, 3)), bias=0)

    clean_isolated_speckles(mc, protect_mats=("autumn_amber",))
    mc.foot_shadow(3, 28, 26, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(11, 29, 12, h=2, mat="oak_foliage", t=0)
    return mc


def paint_caesar_cap(mc: MaterialCanvas, cx: int, y_top: int, widths: list[int], *, vivid: bool = True) -> None:
    """Sculpt a stepped 3/4 vibrant orange-red Caesar cap with golden gill/striated margin."""
    h = len(widths)
    for dy, rw in enumerate(widths):
        py, xl = y_top + dy, cx - rw // 2
        v = dy / max(1, h - 1)
        for dx in range(rw):
            px, rel = xl + dx, dx / max(1, rw - 1)
            if dy == h - 1:
                mc.P(px, py, "ginkgo_gold" if 0.22 <= rel <= 0.72 else ("autumn_amber" if rel < 0.22 else "maple_crimson"), 4 if rel < 0.5 else (3 if rel <= 0.72 else 2))
            elif v < 0.36:
                mc.P(px, py, "maple_crimson", (6 if vivid else 5) if rel < 0.48 else (5 if rel < 0.8 else 4))
            else:
                striate = (dx % 2 == 0) and (dy == h - 2)
                if rel < 0.30:
                    mc.P(px, py, "autumn_amber" if striate else "maple_crimson", 4 if striate else 5)
                elif rel < 0.68:
                    mc.P(px, py, "autumn_amber" if striate else "maple_crimson", 3 if striate else 4)
                elif rel < 0.86:
                    mc.P(px, py, "maple_crimson", 3)
                else:
                    mc.P(px, py, "maple_crimson", 2)


def paint_volva_cup(mc: MaterialCanvas, cx: int, y_base: int, w: int, h: int) -> None:
    """Sculpt a torn white egg-like volva cup with crisp warm-ivory 3/4 shading."""
    xl = cx - w // 2
    for dy in range(h):
        py = y_base - h + 1 + dy
        for dx in range(w):
            if dy == 0 and dx in (1, w - 2) and w >= 5:
                continue
            if dy == h - 1 and dx in (0, w - 1) and w >= 5:
                continue
            rel = dx / max(1, w - 1)
            if dx == 0 and dy > 0:
                mc.P(xl + dx, py, "roman_marble", 4)
            elif rel < 0.45:
                mc.P(xl + dx, py, "roman_marble", 6 if dy < h - 1 else 5)
            elif rel < 0.76:
                mc.P(xl + dx, py, "roman_marble", 5 if dy < h - 1 else 4)
            else:
                mc.P(xl + dx, py, "roman_marble", 3 if dy < h - 1 else 2)


def build_fungi_caesar_orange(ramps: PaletteRamps) -> MaterialCanvas:
    """32x16 3/4 vibrant orange-red Caesar mushrooms emerging from white egg-like volva cups on moss."""
    mc = MaterialCanvas(32, 16, ramps)
    for cx, cy, w, h, m, t, sh in (
        (6, 12, 9, 3, "moss_olive", 3, 1),
        (15, 12, 10, 3, "oak_foliage", 2, 0),
        (23, 12, 9, 3, "moss_olive", 2, 2),
        (4, 13, 6, 2, "oak_foliage", 3, 0),
        (27, 13, 6, 2, "lush_green", 3, 1),
        (26, 12, 4, 2, "moss_olive", 4, 2),
    ):
        paint_tuft(mc, cx, cy, w, h, m, t, shape=sh)

    # Back-right mature Caesar mushroom (cx=22, y=2..12)
    draw_cyl_stem(mc, [(22, 6), (22, 10)], 3, "ginkgo_gold", 5, 4, 2)
    paint_volva_cup(mc, 22, 12, 5, 3)
    paint_caesar_cap(mc, 22, 2, [5, 7, 9, 9, 7], vivid=False)

    # Back-left hero broad Caesar mushroom (cx=11, y=1..12)
    draw_cyl_stem(mc, [(11, 6), (11, 10)], 3, "ginkgo_gold", 5, 4, 2)
    paint_volva_cup(mc, 11, 12, 5, 3)
    paint_caesar_cap(mc, 11, 1, [5, 9, 11, 11, 9], vivid=True)

    # Center-foreground opening Caesar mushroom in plump white egg volva (cx=16, y=5..14)
    draw_cyl_stem(mc, [(16, 9), (16, 12)], 3, "ginkgo_gold", 5, 4, 2)
    paint_caesar_cap(mc, 16, 5, [4, 6, 8, 8, 6], vivid=True)
    paint_volva_cup(mc, 16, 14, 7, 4)

    # Front-left splitting white egg volva button revealing emerging scarlet crown (cx=5, y=8..13)
    paint_volva_cup(mc, 5, 13, 5, 4)
    mc.R(4, 8, 3, 2, "maple_crimson", 5)
    mc.P(4, 8, "maple_crimson", 6)
    mc.P(3, 9, "roman_marble", 5)
    mc.P(7, 9, "roman_marble", 3)

    paint_tuft(mc, 3, 13, 3, 2, "moss_olive", 4, shape=1)
    paint_tuft(mc, 11, 13, 4, 2, "moss_olive", 4, shape=0)
    paint_tuft(mc, 22, 13, 5, 2, "lush_green", 4, shape=1)
    clean_isolated_speckles(mc, protect_mats=("autumn_amber", "maple_crimson"))
    mc.foot_shadow(2, 14, 27, h=2, mat="oak_foliage", t=0)
    return mc


def paint_glow_cap(mc: MaterialCanvas, cx: int, y_top: int, widths: list[int], mat: str, gleam_mat: str, gleam_t: int) -> None:
    """Sculpt a stepped angular-bell bioluminescent mushroom cap (zero dark top outline)."""
    n, h = mc.ramp_len(mat), len(widths)
    for dy, rw in enumerate(widths):
        py, xl = y_top + dy, cx - rw // 2
        v = dy / max(1, h - 1)
        for dx in range(rw):
            px, rel = xl + dx, dx / max(1, rw - 1)
            if dy == h - 1:
                tone = n - 2 if 0.2 <= rel <= 0.75 else max(2, n - 4)
            elif v < 0.38:
                tone = n - 1 if rel < 0.62 else n - 2
            else:
                tone = n - 1 if rel < 0.28 else (n - 2 if rel < 0.68 else max(2, n - 3))
            mc.P(px, py, mat, tone)
    mc.R(cx - 1, y_top, 2, 1, gleam_mat, gleam_t)


def build_fungi_moss_boulder_caps(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 3/4 dark faceted forest boulder sprouting glowing cyan and violet mushrooms from a damp cleft."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Craggy 3/4 dark faceted forest boulder (38% top plateau + angular left/right cliff planes)
    mc.poly(
        [(7, 4), (20, 4), (26, 7), (27, 12), (18, 14), (5, 12), (4, 8)],
        lambda x, y: tex_cluster(x, y, "slate_stone", 3 if (x + y < 24) else 2, s=19, scale=3, amt=0.28),
    )
    mc.poly(
        [(4, 8), (5, 12), (15, 14), (16, 28), (6, 27), (2, 22), (3, 14)],
        lambda x, y: tex_cluster(x, y, "slate_stone", 2 if x < 9 else 1, s=31, scale=3, amt=0.26),
    )
    mc.poly(
        [(15, 14), (27, 12), (29, 19), (27, 27), (15, 28)],
        lambda x, y: ("slate_stone", 1) if (x < 24 and y < 21) else ("slate_stone", 0),
    )
    mc.line(5, 12, 12, 13, "slate_stone", 4)
    mc.line(19, 13, 26, 12, "slate_stone", 2)
    mc.poly([(25, 13), (29, 19), (27, 27), (23, 27)], lambda x, y: ("pine_teal", 0 if x > 26 else 1))

    # 2. Deep damp diagonal cleft splitting the boulder + wet rock cyan/violet bounce-light ledges
    mc.poly(
        [(13, 10), (19, 10), (23, 16), (22, 25), (15, 26), (10, 20), (11, 13)],
        lambda x, y: ("spring_water", 0) if (13 <= x <= 19 and 12 <= y <= 23) else ("pine_teal", 0),
    )
    mc.R(9, 18, 4, 3, "glow_cyan", 1)
    mc.R(11, 23, 5, 3, "glow_cyan", 1)
    mc.R(12, 24, 3, 2, "glow_cyan", 2)
    mc.R(20, 16, 4, 3, "wisteria_violet", 1)
    mc.R(21, 23, 5, 3, "wisteria_violet", 1)

    # 3. Stepped 2-5px forest moss shelves draping upper-left boulder shoulder & damp base
    for cx, cy, w, h, m, t, sh in (
        (10, 5, 7, 3, "oak_foliage", 3, 0),
        (15, 5, 6, 3, "moss_olive", 3, 1),
        (8, 7, 7, 3, "moss_olive", 4, 2),
        (11, 6, 5, 2, "moss_olive", 5, 0),
        (6, 9, 5, 3, "oak_foliage", 4, 1),
        (13, 9, 5, 2, "oak_foliage", 2, 2),
        (6, 26, 8, 3, "moss_olive", 2, 1),
        (5, 25, 5, 2, "moss_olive", 4, 0),
        (16, 27, 9, 2, "oak_foliage", 2, 2),
        (25, 26, 6, 3, "oak_foliage", 1, 0),
    ):
        paint_tuft(mc, cx, cy, w, h, m, t, shape=sh)

    # 4. Staggered 3/4 glowing cyan & violet mushrooms sprouting from the damp cleft
    draw_cyl_stem(mc, [(21, 15), (20, 18), (19, 20)], 2, "wisteria_violet", 6, 4, 2)
    paint_glow_cap(mc, 21, 12, [3, 5, 7, 7], "wisteria_violet", "roman_marble", 6)

    draw_cyl_stem(mc, [(15, 14), (15, 17), (16, 20)], 2, "glow_cyan", 5, 4, 2)
    paint_glow_cap(mc, 15, 10, [4, 6, 8, 8], "glow_cyan", "spring_water", 6)

    draw_cyl_stem(mc, [(10, 18), (12, 20), (13, 22)], 2, "glow_cyan", 5, 3, 2)
    paint_glow_cap(mc, 10, 15, [3, 5, 6, 6], "glow_cyan", "spring_water", 6)

    draw_cyl_stem(mc, [(23, 21), (22, 23), (20, 25)], 2, "wisteria_violet", 6, 4, 2)
    paint_glow_cap(mc, 23, 18, [3, 5, 6, 6], "wisteria_violet", "roman_marble", 6)

    draw_cyl_stem(mc, [(15, 22), (15, 26)], 2, "glow_cyan", 5, 3, 2)
    paint_glow_cap(mc, 15, 20, [3, 5, 5], "glow_cyan", "spring_water", 6)

    clean_isolated_speckles(mc, protect_mats=("spring_water", "roman_marble"))
    mc.foot_shadow(3, 27, 25, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(12, 28, 13, h=2, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-fungi-inkcap-pale": build_fungi_inkcap_pale,
        "bd-eco-fungi-sulfur-shelf": build_fungi_sulfur_shelf,
        "bd-eco-fungi-caesar-orange": build_fungi_caesar_orange,
        "bd-eco-fungi-moss-boulder-caps": build_fungi_moss_boulder_caps,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        builder(ramps).save(out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
