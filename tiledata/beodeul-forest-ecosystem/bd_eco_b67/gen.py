#!/usr/bin/env python3
"""beodeul_city Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b67 (4 sprites).

Craft mode: OPRN v5 + Derek Yu v3.1 (jagged stepped 2-5px leaf-tuft clusters,
true 3/4 top planes 30-45%, Y-depth staggering, 45-deg top-left cylindrical &
faceted lighting, material-tinted sel-out with open sunlit crowns, zero smooth
radial blob() domes, zero 1px noise, zero #000000).
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/"
    "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
)
OUT_DIR = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/"
    "tiledata/beodeul-forest-ecosystem/bd_eco_b67/pieces"
)


def paint_spans(c: MaterialCanvas, y0: int, rows: list[tuple[int, int, str, int]]) -> None:
    """Paint contiguous horizontal scanline spans starting at y0."""
    for dy, (x0, x1, mat, tone) in enumerate(rows):
        if x1 >= x0:
            c.HL(x0, y0 + dy, x1 - x0 + 1, mat, tone)


def paint_jagged_tuft(
    c: MaterialCanvas,
    x0: int,
    y0: int,
    spans: list[tuple[int, int]],
    mat: str = "lush_green",
    *,
    shadow_mat: str = "oak_foliage",
    hi: int = 6,
    mid: int = 4,
    lo: int = 2,
    seed: int = 7,
) -> None:
    """Sculpt a jagged stepped 2-5px leaf/moss tuft shelf with open sunlit top-left crown."""
    h = len(spans)
    for dy, (lx, rx) in enumerate(spans):
        py, w = y0 + dy, max(1, rx - lx + 1)
        for dx_i, lx_pos in enumerate(range(lx, rx + 1)):
            px = x0 + lx_pos
            fx, fy = dx_i / max(1.0, float(w - 1)), dy / max(1.0, float(h - 1))
            _, ct = tex_cluster(px, py, mat, mid, s=seed, scale=2, amt=0.32)
            if dy == 0 and fx < 0.72:
                c.P(px, py, mat, hi)
            elif (dy <= 1 and fx < 0.48) or (dx_i == 0 and fy < 0.65):
                c.P(px, py, mat, hi if fx < 0.30 else max(mid, hi - 1))
            elif dy == h - 1 and fx > 0.25:
                c.P(px, py, shadow_mat, 1 if fx > 0.60 else 2)
            elif fx > 0.78 and fy > 0.40:
                c.P(px, py, shadow_mat, 2)
            else:
                c.P(px, py, mat, max(lo, min(hi - 1, ct + (1 if (fx + fy) < 0.75 else 0))))


def sculpt_boulder_34(
    c: MaterialCanvas,
    x0: int,
    y0: int,
    top_spans: list[tuple[int, int]],
    wall_spans: list[tuple[int, int]],
    *,
    mat: str = "slate_stone",
    seed: int = 13,
    crevice_side: str | None = None,
) -> None:
    """Sculpt a faceted 3/4 boulder with broad sunlit top plane, front bevel & shaded cliff wall."""
    th, wh = len(top_spans), len(wall_spans)
    for dy, (lx, rx) in enumerate(top_spans):
        py, span_w = y0 + dy, max(1, rx - lx)
        for lx_p in range(lx, rx + 1):
            px, fx, fy = x0 + lx_p, (lx_p - lx) / float(span_w), dy / max(1.0, float(th - 1))
            _, ct = tex_cluster(px, py, mat, 4, s=seed, scale=3, amt=0.30)
            t = 5 if (fx < 0.45 and fy < 0.60) else (3 if (fx > 0.78 and fy > 0.35) else max(3, min(5, ct)))
            if dy == th - 1 and fx < 0.74:
                t = 5 if fx < 0.48 else 4
            if crevice_side == "right" and lx_p >= rx - 1:
                t = 2
            elif crevice_side == "left" and lx_p <= lx + 1 and dy >= 2:
                t = 3
            c.P(px, py, mat, t)

    for dy, (lx, rx) in enumerate(wall_spans):
        py, span_w = y0 + th + dy, max(1, rx - lx)
        for lx_p in range(lx, rx + 1):
            px, fx = x0 + lx_p, (lx_p - lx) / float(span_w)
            _, ct = tex_cluster(px, py, mat, 2, s=seed + 19, scale=3, amt=0.32)
            if dy == 0 and fx < 0.70:
                t = 2 if fx < 0.35 else 1
            elif fx < 0.28 and dy < wh - 1:
                t = 3 if dy <= 2 else 2
            elif fx < 0.68:
                t = max(1, min(3, ct))
            else:
                t = 1 if dy < wh // 2 else 0
            if dy == wh - 1:
                t = min(t, 1 if fx < 0.4 else 0)
            if (crevice_side == "right" and lx_p >= rx - 1) or (crevice_side == "left" and lx_p <= lx + 1):
                t = 0 if dy >= 1 else 1
            c.P(px, py, mat, t)


def draw_fern_plume(c: MaterialCanvas, rows: list[tuple[int, int, int]], *, side: int, hi: int = 6) -> None:
    """Paint a connected arching serrated ostrich-fern frond (zero disconnected pixels)."""
    for idx, (x0, x1, y) in enumerate(rows):
        for x in range(x0, x1 + 1):
            is_outer = (x <= x0 + 1) if side < 0 else (x >= x1 - 1)
            t = hi if (idx <= 2 or (side < 0 and is_outer)) else (hi - 1 if is_outer else hi - 2)
            c.P(x, y, "lush_green", max(3, t))
        # Serrated 2px pinna tooth & deep underside leaf shadow
        if idx % 2 == 0:
            tx = x0 if side < 0 else max(x0, x1 - 1)
            c.HL(tx, y - 1, min(2, x1 - x0 + 1), "lush_green", hi)
        c.HL(x0 + (1 if side < 0 and x1 - x0 >= 2 else 0), y + 1, max(1, x1 - x0), "oak_foliage", 2 if side < 0 else 1)


def draw_lilypad_34(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    notch_dir: tuple[float, float],
    seed: int,
) -> None:
    """Sculpt a flat 2:1 foreshortened V-notched lilypad + 1px front rim & water glint."""
    nx_d, ny_d = notch_dir
    pad_pts: set[tuple[int, int]] = set()
    for y in range(cy - ry, cy + ry + 1):
        dy = (y - cy) / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - dy * dy * 0.92))))
        if span < 2:
            continue
        for x in range(cx - span, cx + span + 1):
            dx = (x - cx) / max(1.0, float(rx))
            along = dx * nx_d + dy * ny_d
            perp = abs(dx * (-ny_d) + dy * nx_d)
            if along > 0.14 and perp < (along - 0.06) * 0.65:
                continue
            plane_lit = -dx * 0.50 - dy * 0.75
            _, cl_t = tex_cluster(x, y, "lush_green", 4, s=seed, scale=3, amt=0.30)
            t = (6 if (x + y) % 5 != 0 else 5) if plane_lit > 0.28 else (max(4, min(5, cl_t)) if plane_lit > -0.22 else 3)
            if (y == cy - ry and dx <= 0.35) or (x == cx - span and dy <= 0.25):
                t = 6 if dx < 0.0 else 5
            elif y == cy + ry or (x == cx + span and dy >= 0.0):
                t = 2
            c.P(x, y, "lush_green", t)
            pad_pts.add((x, y))

    c.HL(cx - 1, cy, 2, "oak_foliage", 3)
    if rx >= 7:
        c.HL(cx - 4, cy - 1, 2, "lush_green", 6)
    for x, y in sorted(pad_pts):
        if y >= cy and (x, y + 1) not in pad_pts:
            c.P(x, y, "oak_foliage", 1 if x > cx else 2)
            if cx - rx + 2 <= x <= cx + rx - 2:
                c.P(x, y + 1, "spring_water", 5 if x <= cx + 1 else 4)


def build_water_fern_seep(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-fern-seep (32x32, formClass=B, decal=False)."""
    c = MaterialCanvas(32, 32, ramps)
    c.R(12, 7, 8, 15, "slate_stone", 0)
    c.R(13, 6, 6, 3, "slate_stone", 1)

    # Back-left main damp 3/4 boulder + staggered right 3/4 boulder (+2px lower Y)
    sculpt_boulder_34(
        c, 3, 3,
        [(3, 10), (1, 11), (0, 12), (0, 12), (0, 11), (1, 11), (2, 10)],
        [(1, 11), (0, 11), (0, 11), (0, 11), (0, 10), (1, 10), (1, 10), (2, 9), (3, 9)],
        seed=17, crevice_side="right",
    )
    paint_jagged_tuft(c, 4, 2, [(2, 7), (0, 9), (0, 8), (1, 6)], "moss_olive", hi=5, mid=3, lo=2, seed=21)
    paint_jagged_tuft(c, 3, 5, [(1, 5), (0, 6), (1, 5)], "lush_green", hi=5, mid=4, lo=2, seed=29)

    sculpt_boulder_34(
        c, 17, 5,
        [(2, 9), (1, 10), (0, 11), (0, 11), (0, 11), (1, 10), (2, 9)],
        [(1, 11), (1, 11), (1, 11), (1, 11), (2, 10), (2, 10), (2, 9), (3, 8)],
        seed=33, crevice_side="left",
    )
    paint_jagged_tuft(c, 19, 4, [(2, 7), (0, 8), (1, 7), (2, 5)], "moss_olive", hi=5, mid=3, lo=1, seed=41)

    # Foreshortened 2:1 shallow spring seep basin & grounded cobble lip
    paint_spans(c, 20, [
        (7, 24, "spring_water", 1), (5, 26, "spring_water", 2), (4, 27, "spring_water", 3),
        (4, 27, "spring_water", 4), (5, 26, "spring_water", 3), (6, 25, "spring_water", 4),
        (7, 24, "spring_water", 2), (9, 22, "slate_stone", 2), (10, 21, "slate_stone", 1),
    ])
    for x, y, w, t in [(6, 26, 4, 4), (6, 27, 5, 2), (21, 26, 4, 3), (20, 27, 5, 1), (11, 27, 9, 3), (10, 28, 11, 1)]:
        c.HL(x, y, w, "slate_stone", t)

    # Seeping clear blue spring ribbon cascading down the mossy crevice
    for y in range(8, 22):
        wx, ww = (14, 3) if y < 14 else (13, 4)
        c.HL(wx, y, ww, "spring_water", 4 if y % 3 else 5)
        c.P(wx, y, "spring_water", 5 if y > 9 else 4)
        c.P(wx + ww - 1, y, "spring_water", 2)
    for x, y, w, t in [(14, 9, 2, 6), (13, 14, 3, 6), (13, 15, 4, 5), (12, 20, 4, 6), (11, 21, 6, 5), (8, 23, 4, 6), (17, 24, 5, 5)]:
        c.HL(x, y, w, "spring_water", t)

    # Connected arching serrated ostrich fern plumes framing left & right banks
    draw_fern_plume(c, [(1, 3, 11), (2, 5, 12), (4, 7, 13), (5, 8, 15), (6, 9, 17), (7, 10, 19)], side=-1, hi=6)
    draw_fern_plume(c, [(1, 4, 16), (3, 6, 17), (4, 7, 18), (6, 9, 20), (7, 10, 21)], side=-1, hi=5)
    draw_fern_plume(c, [(2, 5, 22), (4, 7, 21), (6, 9, 22), (7, 10, 23)], side=-1, hi=5)

    draw_fern_plume(c, [(27, 29, 13), (25, 28, 14), (24, 27, 15), (22, 25, 17), (21, 24, 19)], side=1, hi=6)
    draw_fern_plume(c, [(27, 30, 18), (25, 28, 19), (23, 26, 20), (21, 24, 21)], side=1, hi=5)
    draw_fern_plume(c, [(26, 29, 23), (24, 27, 22), (22, 25, 23)], side=1, hi=4)

    c.foot_shadow(5, 28, 21, h=2, mat="oak_foliage", t=0)
    return c


def build_water_hollow_basin(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-hollow-basin (32x32, formClass=B, decal=False)."""
    c = MaterialCanvas(32, 32, ramps)

    # 1) Broad 3/4 natural bowl-shaped granite boulder top plane (y=4..17, ~48% top height)
    top_spans = [
        (9, 22), (6, 25), (5, 26), (4, 27), (3, 28), (3, 28), (3, 28),
        (3, 28), (3, 28), (3, 28), (3, 27), (4, 27), (4, 26), (5, 25),
    ]
    for dy, (lx, rx) in enumerate(top_spans):
        y = 4 + dy
        for x in range(lx, rx + 1):
            fx, fy = (x - lx) / max(1.0, float(rx - lx)), dy / 13.0
            _, ct = tex_cluster(x, y, "slate_stone", 4, s=53, scale=3, amt=0.30)
            if fx < 0.44 and fy < 0.48:
                c.P(x, y, "roman_marble" if (fx < 0.25 and dy <= 3) else "slate_stone", 5)
            elif fx > 0.80 and fy > 0.40:
                c.P(x, y, "slate_stone", 3)
            else:
                c.P(x, y, "slate_stone", max(3, min(5, ct)))
            if dy >= 12 and 0.14 <= fx <= 0.78:
                c.P(x, y, "slate_stone", 5 if fx < 0.52 else 4)

    # 2) Faceted 3/4 granite boulder front & right vertical wall (y=17..27)
    wall_spans = [(4, 27), (3, 28), (3, 28), (3, 28), (3, 28), (4, 28), (4, 27), (4, 27), (5, 26), (6, 25), (8, 23)]
    for dy, (lx, rx) in enumerate(wall_spans):
        y = 17 + dy
        for x in range(lx, rx + 1):
            if y == 17 and 7 <= x <= 24:
                continue
            fx = (x - lx) / max(1.0, float(rx - lx))
            _, ct = tex_cluster(x, y, "slate_stone", 2, s=71, scale=3, amt=0.34)
            t = (3 if dy <= 3 else 2) if (fx < 0.26 and dy < 8) else (max(1, min(3, ct)) if fx < 0.65 else (1 if dy < 5 else 0))
            if (y == 18 and 8 <= x <= 23) or (x - dy == 13 and 2 <= dy <= 7):
                t = max(0, t - 1)
            if dy >= 9:
                t = min(t, 1 if fx < 0.45 else 0)
            c.P(x, y, "slate_stone", t)

    sculpt_boulder_34(c, 2, 21, [(2, 7), (1, 8), (0, 8)], [(0, 8), (0, 8), (1, 7), (2, 6)], seed=88)

    # 3) Recessed 3/4 rainwater hollow carved into top plane + inner back stone wall
    hollow_spans = [(10, 21), (8, 23), (7, 24), (7, 24), (7, 24), (8, 23), (9, 22), (11, 20)]
    for dy, (lx, rx) in enumerate(hollow_spans):
        y = 7 + dy
        for x in range(lx, rx + 1):
            if dy == 0 or (dy == 1 and (x <= lx + 1 or x >= rx - 1)):
                c.P(x, y, "slate_stone", 1 if x < 16 else 2)
            elif dy == 1:
                c.P(x, y, "spring_water", 1 if x < 16 else 2)
            else:
                fx = (x - lx) / max(1.0, float(rx - lx))
                wt = 3 if (dy <= 3 and fx < 0.45) else (4 if dy <= 5 else 5)
                c.P(x, y, "spring_water", 2 if x in (lx, rx) else wt)

    for x, y, w, t in [(9, 10, 5, 6), (10, 11, 4, 5), (11, 14, 7, 5), (12, 14, 3, 6)]:
        c.HL(x, y, w, "spring_water", t)

    # 4) Floating golden-crimson autumn leaf + 1px dark water meniscus
    c.HL(16, 10, 3, "autumn_amber", 5)
    c.HL(15, 11, 5, "autumn_amber", 4)
    c.HL(17, 11, 3, "maple_crimson", 5)
    c.HL(16, 12, 4, "maple_crimson", 3)
    c.HL(16, 13, 4, "spring_water", 1)

    paint_jagged_tuft(c, 4, 6, [(2, 5), (0, 5), (0, 4), (1, 3)], "moss_olive", hi=5, mid=4, lo=2, seed=61)
    paint_jagged_tuft(c, 21, 22, [(2, 6), (0, 6), (1, 5)], "moss_olive", hi=4, mid=3, lo=1, seed=67)
    c.foot_shadow(4, 28, 21, h=2, mat="oak_foliage", t=0)
    return c


def build_water_frog_lily_nook(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-frog-lily-nook (32x32, formClass=B, decal=False)."""
    c = MaterialCanvas(32, 32, ramps)

    # 1) Scalloped shallow pond-nook water plane
    paint_spans(c, 14, [
        (5, 25, "spring_water", 1), (3, 28, "spring_water", 2), (2, 29, "spring_water", 2),
        (2, 30, "spring_water", 3), (2, 30, "spring_water", 3), (2, 30, "spring_water", 2),
        (2, 30, "spring_water", 3), (3, 29, "spring_water", 2), (3, 29, "spring_water", 3),
        (3, 28, "spring_water", 2), (4, 28, "spring_water", 3), (4, 27, "spring_water", 2),
        (5, 26, "spring_water", 3), (5, 25, "spring_water", 2), (6, 23, "spring_water", 3),
        (7, 20, "spring_water", 2),
    ])
    for x, y, w, t in [(23, 15, 5, 4), (25, 15, 2, 5), (3, 19, 5, 4), (4, 19, 2, 5), (18, 27, 7, 4), (20, 27, 3, 5)]:
        c.HL(x, y, w, "spring_water", t)

    # 2) Half-submerged 3/4 mossy waterside boulder + overlapping shoulder cobble
    sculpt_boulder_34(
        c, 2, 4,
        [(4, 12), (2, 14), (1, 15), (0, 16), (0, 16), (1, 15), (2, 14)],
        [(1, 15), (0, 16), (0, 16), (1, 15), (1, 14), (2, 13)],
        seed=97,
    )
    sculpt_boulder_34(c, 15, 7, [(2, 6), (1, 7), (0, 7)], [(0, 7), (0, 7), (1, 6)], seed=109)
    paint_jagged_tuft(c, 5, 3, [(2, 8), (0, 10), (0, 11), (1, 9), (3, 7)], "moss_olive", hi=5, mid=4, lo=2, seed=113)
    paint_jagged_tuft(c, 3, 6, [(1, 6), (0, 7), (1, 6), (2, 4)], "lush_green", hi=6, mid=4, lo=2, seed=127)
    paint_jagged_tuft(c, 16, 6, [(1, 5), (0, 5), (1, 4)], "moss_olive", hi=5, mid=3, lo=2, seed=131)

    # Dark damp stone shadow pocket behind the lotus bud + waterline glint
    c.R(17, 11, 5, 4, "slate_stone", 0)
    c.HL(4, 17, 12, "spring_water", 0)
    c.HL(5, 18, 5, "spring_water", 5)
    c.HL(6, 18, 2, "spring_water", 6)

    # 3) Two cleanly separated flat 2:1 foreshortened V-notched lilypads
    draw_lilypad_34(c, 22, 20, 7, 4, notch_dir=(0.82, 0.48), seed=43)
    draw_lilypad_34(c, 9, 25, 6, 3, notch_dir=(-0.88, -0.35), seed=59)

    # 4) Sculptural 3D budding cream lotus seated on upper pocket of hero pad
    c.HL(19, 19, 6, "oak_foliage", 1)
    c.HL(18, 18, 8, "lush_green", 3)
    c.HL(18, 17, 3, "lush_green", 5)
    c.HL(24, 17, 2, "oak_foliage", 2)
    c.R(20, 12, 3, 2, "birch_cream", 6)
    c.HL(21, 11, 2, "cherry_pink", 5)
    c.R(19, 13, 4, 3, "birch_cream", 6)
    c.R(18, 14, 2, 3, "birch_cream", 5)
    c.R(21, 14, 2, 3, "fungi_berry", 5)
    c.R(22, 15, 2, 2, "fungi_berry", 4)
    c.R(23, 13, 2, 3, "birch_cream", 4)
    c.R(24, 14, 2, 3, "roman_marble", 3)
    c.HL(20, 17, 4, "birch_cream", 4)
    return c


def draw_fluted_column_34(
    c: MaterialCanvas,
    cx: int,
    top_y: int,
    base_y: int,
    *,
    rx: int = 6,
    break_profile: list[int],
    seam_ys: tuple[int, ...] = (),
) -> None:
    """Sculpt a broken 3/4 fluted Roman marble column with Attic base & 35%+ elliptical fracture top."""
    for ring_dy, ring_rx, tones in [
        (2, rx + 2, (4, 6, 5, 4, 3, 2, 1)),
        (1, rx + 1, (2, 3, 2, 2, 1, 1, 0)),
        (0, rx + 1, (4, 6, 5, 4, 3, 2, 1)),
    ]:
        cy_ring = base_y + ring_dy
        for dx in range(-ring_rx, ring_rx + 1):
            nx = dx / float(max(1, ring_rx))
            drop = int(round(2 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            ti = min(6, max(0, int((nx + 1.0) * 3.2)))
            for fill_y in range(cy_ring, cy_ring + drop + 1):
                c.P(cx + dx, fill_y, "roman_marble", tones[ti])

    flute_tones = {-6: 4, -5: 6, -4: 6, -3: 3, -2: 6, -1: 5, 0: 3, 1: 4, 2: 4, 3: 2, 4: 2, 5: 1, 6: 0}
    for dx in range(-rx, rx + 1):
        px, nx = cx + dx, dx / float(rx)
        y_start = top_y + break_profile[dx + rx]
        y_end = base_y + int(round(1.5 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        base_t = flute_tones.get(dx, 3)
        for py in range(y_start, y_end + 1):
            t = max(0, base_t - 1) if (py >= y_end - 1 and dx > -3) else base_t
            for sy in seam_ys:
                if py == sy + (1 if abs(dx) <= 3 else 0):
                    t = max(1, t - 2)
            c.P(px, py, "roman_marble", t)

    # 3/4 elliptical broken marble top plane + warm marble back rim & center Roman dowel mortise
    ry_top = 3
    for dx in range(-rx, rx + 1):
        px, cy_col = cx + dx, top_y + break_profile[dx + rx]
        span_y = int(round(ry_top * math.sqrt(max(0.0, 1.0 - (dx / float(rx + 0.4)) ** 2))))
        for dy in range(-span_y, span_y + 1):
            py = cy_col + dy
            if dy == -span_y:
                t = 4 if dx <= 0 else 3  # soft warm-marble back rim (open sel-out, no dark ring)
            elif dy == span_y:
                t = 6 if dx <= 2 else 5  # bright front fracture bevel lip
            elif dx <= 0 and dy <= 0:
                t = 6
            elif (dx + dy) % 3 == 0 and abs(dx) <= 3:
                t = 4
            else:
                t = 5
            c.P(px, py, "roman_marble", t)
        c.P(px, cy_col + span_y + 1, "roman_marble", 3 if dx < 0 else (2 if dx < 3 else 1))
    # 2x2 carved Roman column drum dowel socket on the 3/4 top cross-section
    my = top_y + break_profile[rx]
    c.HL(cx - 1, my - 1, 2, "roman_marble", 2)
    c.HL(cx - 1, my, 2, "roman_marble", 3)


def draw_vine_stem(c: MaterialCanvas, pts: list[tuple[int, int]]) -> None:
    """Paint a continuous 2px 3D woody climbing vine stem (zero disconnected gaps)."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        c.line(x0, y0, x1, y1, "oak_bark", 3)
        c.line(x0 + 1, y0, x1 + 1, y1, "oak_bark", 1)


def build_ruin_roman_column_pair(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-ruin-roman-column-pair (48x48, formClass=A, decal=False)."""
    c = MaterialCanvas(48, 48, ramps)

    # 1) Staggered 3/4 Cracked Marble Plinths (back-left y=30..39, foreground-right y=34..43)
    c.box3(4, 30, 22, 5, 4, "roman_marble", tt=5, ft=3, back=False, seed=17)
    c.HL(5, 30, 16, "roman_marble", 6)
    c.VL(4, 30, 4, "roman_marble", 5)

    c.box3(20, 34, 24, 5, 4, "roman_marble", tt=5, ft=3, back=False, seed=31)
    c.HL(21, 34, 18, "roman_marble", 6)
    c.R(42, 34, 2, 2, None)
    for x, y, w, t in [(36, 35, 2, 2), (37, 36, 3, 1), (38, 37, 2, 2), (13, 33, 2, 2), (14, 34, 2, 1)]:
        c.HL(x, y, w, "roman_marble", t)
    c.VL(38, 39, 4, "roman_marble", 1)
    c.VL(14, 35, 4, "roman_marble", 1)

    sculpt_boulder_34(c, 6, 38, [(2, 8), (0, 9), (0, 9)], [(0, 9), (1, 8), (2, 7)], mat="roman_marble", seed=47)
    c.HL(8, 38, 5, "roman_marble", 6)

    # 2) Staggered Broken Fluted Roman Columns (back-left taller cx=14, front-right shorter cx=32)
    draw_fluted_column_34(c, 14, 7, 29, rx=6, break_profile=[0, 0, -1, -1, 0, 0, 1, 1, 2, 2, 2, 3, 3], seam_ys=(16, 23))
    c.R(20, 34, 4, 2, "roman_marble", 3)
    draw_fluted_column_34(c, 32, 16, 33, rx=6, break_profile=[2, 2, 2, 1, 1, 1, 0, 0, 0, -1, -1, 0, 1], seam_ys=(25,))

    # 3) Connected 3D woody climbing vine stems + jagged stepped 2-5px ivy & moss clusters
    draw_vine_stem(c, [(9, 31), (10, 27), (13, 22), (17, 17), (18, 12)])
    draw_vine_stem(c, [(26, 35), (28, 30), (31, 26), (33, 23)])

    paint_jagged_tuft(c, 14, 8, [(2, 6), (0, 7), (1, 7), (2, 6), (3, 5)], "lush_green", hi=6, mid=4, lo=2, seed=71)
    paint_jagged_tuft(c, 7, 16, [(1, 5), (0, 6), (0, 7), (2, 6)], "lush_green", hi=6, mid=4, lo=2, seed=79)
    paint_jagged_tuft(c, 12, 20, [(1, 6), (0, 7), (1, 6), (2, 5)], "lush_green", hi=5, mid=4, lo=2, seed=83)
    paint_jagged_tuft(c, 6, 26, [(1, 5), (0, 6), (1, 5)], "moss_olive", hi=5, mid=3, lo=2, seed=89)

    paint_jagged_tuft(c, 24, 17, [(2, 6), (0, 7), (0, 6), (1, 5)], "lush_green", hi=6, mid=4, lo=2, seed=97)
    paint_jagged_tuft(c, 27, 24, [(2, 7), (0, 9), (1, 8), (3, 7)], "lush_green", hi=6, mid=4, lo=2, seed=101)
    paint_jagged_tuft(c, 17, 31, [(2, 7), (0, 8), (1, 7), (2, 6)], "moss_olive", hi=5, mid=4, lo=2, seed=107)
    paint_jagged_tuft(c, 35, 37, [(2, 7), (0, 8), (1, 7)], "moss_olive", hi=5, mid=3, lo=1, seed=113)
    paint_jagged_tuft(c, 3, 35, [(1, 5), (0, 6), (1, 5)], "lush_green", hi=5, mid=3, lo=2, seed=127)

    c.foot_shadow(5, 39, 15, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(7, 44, 9, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(21, 43, 22, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-water-fern-seep.png": build_water_fern_seep,
        "bd-eco-water-hollow-basin.png": build_water_hollow_basin,
        "bd-eco-water-frog-lily-nook.png": build_water_frog_lily_nook,
        "bd-eco-ruin-roman-column-pair.png": build_ruin_roman_column_pair,
    }
    for filename, builder in targets.items():
        canvas = builder(ramps)
        out_path = canvas.save(OUT_DIR / filename)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
