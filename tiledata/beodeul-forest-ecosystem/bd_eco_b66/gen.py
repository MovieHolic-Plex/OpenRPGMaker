#!/usr/bin/env python3
"""beodeul_city Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b66 (4 sprites).

Craft mode: OPRN v5 + Derek Yu v3.1 (jagged stepped 2-5px tuft clusters, 45-deg
top-left lighting, true 30-45% 3/4 top planes, Y-depth staggering, flat 2:1
foreshortened water planes/decals, material-tinted sel-out with open sunlit
crowns, zero smooth radial blob() rings, zero 1px noise, zero #000000).
"""
from __future__ import annotations

from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b66/pieces"


def paint_spans(c: MaterialCanvas, y0: int, rows: list[tuple[int, int, str, int]]) -> None:
    for dy, (x0, x1, mat, tone) in enumerate(rows):
        if x1 >= x0:
            c.HL(x0, y0 + dy, x1 - x0 + 1, mat, tone)


def paint_hl_list(c: MaterialCanvas, bars: list[tuple[int, int, int, str, int]]) -> None:
    for x, y, w, mat, t in bars:
        c.HL(x, y, w, mat, t)


def paint_faceted_rock(
    c: MaterialCanvas,
    x0: int,
    y0: int,
    top_spans: list[tuple[int, int]],
    wall_h: int,
    *,
    seed: int = 11,
    mat: str = "slate_stone",
    bright_top: bool = True,
) -> None:
    """Sculpt a 3/4 angular faceted stone block (30-45% flat top slab + shaded front wall)."""
    top_h = len(top_spans)
    for dy, (lx, rx) in enumerate(top_spans):
        y = y0 + dy
        w = max(1, rx - lx)
        for x in range(x0 + lx, x0 + rx + 1):
            fx = (x - (x0 + lx)) / float(w)
            fy = dy / float(max(1, top_h - 1))
            _, ct = tex_cluster(x, y, mat, 3, s=seed, scale=3, amt=0.32)
            if fx < 0.36 and fy < 0.62:
                t = 4 if bright_top else 3
            elif fx > 0.74:
                t = 2
            else:
                t = max(2, min(4, ct))
            if dy == top_h - 1 and fx < 0.66:
                t = (5 if fx < 0.34 else 4) if bright_top else (4 if fx < 0.38 else 3)
            elif dy == 0 and fx > 0.55:
                t = max(2, t - 1)
            c.P(x, y, mat, t)

    bot_lx, bot_rx = top_spans[-1]
    bw = max(1, bot_rx - bot_lx)
    for wy in range(wall_h):
        y = y0 + top_h + wy
        inset_l = 1 if (wy == wall_h - 1 and bw >= 7) else 0
        inset_r = 1 if (wy >= wall_h - 1 and bw >= 5) else 0
        for x in range(x0 + bot_lx + inset_l, x0 + bot_rx + 1 - inset_r):
            fx = (x - (x0 + bot_lx)) / float(bw)
            if wy == 0 and fx >= 0.22:
                t = 1 if fx < 0.68 else 0
            elif fx < 0.24 and wy < wall_h - 1:
                t = 2
            elif fx < 0.66 and wy < wall_h - 1:
                t = 1
            else:
                t = 0
            if abs((x - (x0 + bot_lx)) - (bw // 2 + wy)) == 0 and wy >= 1:
                t = max(0, t - 1)
            c.P(x, y, mat, t)


def paint_moss_shelf(
    c: MaterialCanvas,
    x0: int,
    y0: int,
    spans: list[tuple[int, int]],
    *,
    mat: str = "moss_olive",
    accent_mat: str = "oak_foliage",
    drape: bool = False,
) -> None:
    """Paint a jagged stepped 2-5px moss/foliage tuft shelf (open sunlit top-left)."""
    h = len(spans)
    for dy, (lx, rx) in enumerate(spans):
        y = y0 + dy
        w = max(1, rx - lx)
        for x in range(x0 + lx, x0 + rx + 1):
            fx = (x - (x0 + lx)) / float(w)
            if (dy == 0 and fx < 0.72) or (fx < 0.30 and dy < h - 1):
                c.P(x, y, mat, 5)
            elif dy == h - 1:
                c.P(x, y, mat, 2 if fx > 0.50 else 3)
            elif fx > 0.78:
                c.P(x, y, accent_mat, 3)
            elif dy <= h // 2 and fx < 0.68:
                c.P(x, y, mat, 4)
            else:
                c.P(x, y, accent_mat if (x + dy) % 3 == 0 else mat, 3)
    if drape and h >= 3:
        blx, brx = spans[-1]
        for x in range(x0 + blx + 1, x0 + brx):
            if c.on(x, y0 + h) and (x - x0) % 3 != 0:
                c.P(x, y0 + h, accent_mat, 1 if x > x0 + (blx + brx) // 2 else 2)


def build_emerald_grotto(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-emerald-grotto (48x48, 3x3, formClass=A, decal=False)."""
    c = MaterialCanvas(48, 48, ramps)

    # 1) Recessed dark vaulted cave interior + inner stalactite wall ribs
    for y in range(11, 28):
        for x in range(12, 36):
            c.P(x, y, "oak_foliage" if y <= 19 else "glow_cyan", 0 if y <= 22 else 1)
    for rx, ry, rw, rh, rt in [(15, 13, 2, 6, 0), (17, 13, 2, 4, 1), (30, 14, 2, 5, 0), (28, 13, 2, 3, 1)]:
        c.R(rx, ry, rw, rh, "slate_stone", rt)

    # 2) Upper overhanging grotto arch hood & soffit shoulders
    paint_faceted_rock(c, 11, 4, [(5, 20), (3, 22), (1, 24), (0, 25), (0, 25), (1, 24), (2, 23)], 3, seed=17)
    paint_spans(c, 13, [(12, 18, "slate_stone", 1), (12, 16, "slate_stone", 0), (12, 15, "slate_stone", 0)])
    paint_spans(c, 13, [(29, 35, "slate_stone", 1), (31, 35, "slate_stone", 0), (32, 35, "slate_stone", 0)])
    c.HL(18, 13, 11, "slate_stone", 0)

    # 3) Left & right Y-staggered grotto cliff buttresses
    paint_faceted_rock(c, 4, 9, [(3, 9), (2, 10), (1, 11), (0, 11), (0, 11), (1, 10), (2, 9)], 5, seed=23)
    c.R(13, 15, 2, 8, "slate_stone", 0)
    paint_faceted_rock(c, 32, 10, [(2, 8), (1, 10), (0, 11), (0, 11), (0, 11), (1, 10), (2, 9)], 5, seed=31, bright_top=False)
    c.R(32, 16, 2, 8, "slate_stone", 0)
    paint_faceted_rock(c, 2, 20, [(3, 10), (1, 11), (0, 11), (0, 11), (1, 10), (2, 9)], 5, seed=41)
    paint_faceted_rock(c, 34, 21, [(2, 9), (1, 10), (0, 11), (0, 11), (1, 10), (2, 9)], 5, seed=47, bright_top=False)

    # 4) Sacred emerald spring cascade pouring from dark cave fissure
    c.R(21, 15, 5, 2, "glow_cyan", 1)
    for y in range(16, 26):
        c.P(22, y, "spring_water" if y % 3 == 0 else "glow_cyan", 6 if y % 3 == 0 else 5)
        c.P(23, y, "glow_cyan", 5 if y <= 20 else 4)
        c.P(24, y, "glow_cyan", 3)
        if y >= 19:
            c.P(21, y, "glow_cyan", 3)

    # 5) Luminous 2:1 foreshortened teal-emerald sacred pool (x=10..37, y=24..39)
    pool_rows = [
        (15, 32), (13, 34), (12, 35), (11, 36), (10, 37), (10, 37), (10, 37), (10, 37),
        (10, 37), (11, 36), (11, 36), (12, 35), (13, 34), (15, 32), (17, 30), (19, 28),
    ]
    for dy, (lx, rx) in enumerate(pool_rows):
        y = 24 + dy
        for x in range(lx, rx + 1):
            dist = ((x - 23.5) / 13.5) ** 2 + ((y - 31.0) / 7.5) ** 2
            if dy <= 1 or x <= lx + 1 or x >= rx - 1:
                c.P(x, y, "glow_cyan", 0 if dy <= 1 else 1)
            elif dist < 0.18:
                c.P(x, y, "glow_cyan", 4)
            elif dist < 0.46:
                c.P(x, y, "glow_cyan", 3)
            elif dist < 0.78:
                c.P(x, y, "glow_cyan", 2)
            else:
                c.P(x, y, "spring_water", 1 if dy < 6 else 3)

    paint_hl_list(c, [
        (20, 25, 7, "glow_cyan", 5), (21, 25, 4, "spring_water", 6),
        (19, 26, 9, "glow_cyan", 4), (21, 26, 5, "spring_water", 6),
        (17, 28, 4, "glow_cyan", 5), (25, 28, 4, "glow_cyan", 5),
        (15, 30, 5, "glow_cyan", 4), (22, 30, 4, "spring_water", 6), (28, 30, 4, "glow_cyan", 4),
        (18, 33, 6, "glow_cyan", 5), (26, 32, 4, "glow_cyan", 4),
        (16, 35, 5, "glow_cyan", 3), (23, 35, 6, "glow_cyan", 4),
    ])

    # 6) Foreground 3/4 curved stone basin curb, corner rocks & overflow rill
    paint_faceted_rock(c, 5, 32, [(2, 8), (1, 9), (0, 10), (0, 10), (1, 9)], 4, seed=53)
    paint_faceted_rock(c, 33, 33, [(2, 8), (1, 9), (0, 9), (0, 9), (1, 8)], 4, seed=59, bright_top=False)
    paint_faceted_rock(c, 13, 38, [(1, 20), (0, 21), (0, 21)], 3, seed=67)
    paint_hl_list(c, [(22, 38, 4, "glow_cyan", 4), (22, 39, 4, "glow_cyan", 5), (23, 39, 2, "spring_water", 6)])
    for y in range(40, 44):
        c.HL(22, y, 3, "glow_cyan", 4 if y == 40 else 3)
        c.P(25, y, "spring_water", 2)

    # 7) Stepped 2-5px jagged moss tuft shelves, side fern fronds & 2px grounded foot_shadow
    paint_moss_shelf(c, 13, 2, [(3, 10), (1, 13), (0, 14), (2, 12)], drape=True)
    paint_moss_shelf(c, 24, 3, [(2, 8), (0, 10), (0, 11), (2, 9)], drape=True)
    for mx, my, msp in [
        (5, 8, [(2, 7), (0, 8), (1, 7)]), (34, 9, [(2, 6), (0, 8), (1, 7)]),
        (3, 19, [(2, 7), (0, 8), (1, 6)]), (6, 31, [(1, 6), (0, 7), (1, 5)]),
        (35, 32, [(1, 5), (0, 6), (2, 5)]),
    ]:
        paint_moss_shelf(c, mx, my, msp)
    paint_hl_list(c, [
        (1, 16, 3, "lush_green", 6), (2, 17, 4, "lush_green", 5), (4, 18, 3, "oak_foliage", 4),
        (1, 19, 4, "lush_green", 5), (3, 20, 4, "oak_foliage", 4),
        (41, 18, 4, "lush_green", 5), (43, 19, 4, "lush_green", 4), (40, 19, 3, "oak_foliage", 3),
        (42, 21, 4, "oak_foliage", 4), (44, 22, 3, "oak_foliage", 2),
    ])
    c.foot_shadow(6, 42, 36, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(12, 44, 24, h=2, mat="oak_foliage", t=0)
    return c


def paint_puddle_base(c: MaterialCanvas, y0: int, spans: list[tuple[int, int]], *, seed: int) -> None:
    """Sculpt a flat 2:1 foreshortened shallow woodland rain puddle (walkable decal)."""
    pts = {(x, y0 + dy) for dy, (lx, rx) in enumerate(spans) for x in range(lx, rx + 1)}
    h = len(spans)
    for (x, y) in sorted(pts):
        up_out, dn_out = (x, y - 1) not in pts, (x, y + 1) not in pts
        lf_out, rt_out = (x - 1, y) not in pts, (x + 1, y) not in pts
        fy = (y - y0) / float(max(1, h - 1))
        _, ct = tex_cluster(x, y, "spring_water", 4, s=seed, scale=4, amt=0.36)
        if up_out and fy < 0.55:
            c.P(x, y, "spring_water", 1 if x < 18 else 2)
        elif dn_out or rt_out:
            c.P(x, y, "spring_water", 3)
        elif lf_out:
            c.P(x, y, "spring_water", 2 if fy < 0.42 else 3)
        else:
            diag = x * 0.45 + y * 0.85
            t = 3 if (fy < 0.24 and x < 17) else (5 if (17.5 <= diag <= 23.0 or 26.5 <= diag <= 29.5) else max(3, min(5, ct)))
            c.P(x, y, "spring_water", t)


def build_petal_puddle(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-petal-puddle (32x32, 2x2, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 32, ramps)
    paint_puddle_base(c, 6, [
        (8, 17), (6, 20), (5, 22), (4, 25), (3, 27), (3, 28), (3, 29), (4, 29), (4, 29), (5, 28),
        (6, 28), (5, 29), (4, 29), (4, 28), (5, 27), (7, 26), (9, 25), (13, 23), (16, 21),
    ], seed=19)
    for x, y, w, t in [
        (8, 10, 6, 5), (10, 10, 3, 6), (16, 12, 8, 5), (19, 12, 4, 6),
        (6, 16, 7, 5), (18, 18, 8, 5), (21, 18, 3, 6), (11, 22, 7, 5), (13, 22, 3, 6),
    ]:
        c.HL(x, y, w, "spring_water", t)
    paint_spans(c, 7, [(21, 23, "slate_stone", 4), (20, 24, "slate_stone", 3), (21, 23, "slate_stone", 1)])
    paint_spans(c, 20, [(6, 8, "slate_stone", 4), (5, 9, "slate_stone", 2)])

    # Hero 3/4 5-petal floating sakura flower + staggered drifting 3x2 / 4x2 cleft petals
    paint_hl_list(c, [
        (11, 13, 2, "cherry_pink", 5), (14, 13, 2, "cherry_pink", 5), (10, 14, 6, "cherry_pink", 5),
        (12, 14, 2, "ginkgo_gold", 4), (10, 15, 3, "cherry_pink", 4), (13, 15, 3, "cherry_pink", 3),
        (11, 16, 2, "cherry_pink", 3), (14, 16, 2, "cherry_pink", 2), (9, 16, 2, "spring_water", 6),
        (6, 9, 3, "cherry_pink", 5), (7, 10, 3, "cherry_pink", 4), (6, 10, 1, "cherry_pink", 3),
        (16, 9, 3, "cherry_pink", 5), (15, 10, 3, "cherry_pink", 3),
        (22, 14, 3, "cherry_pink", 5), (23, 15, 3, "cherry_pink", 4), (21, 15, 2, "spring_water", 6),
        (14, 19, 4, "cherry_pink", 5), (15, 20, 3, "cherry_pink", 3),
        (21, 20, 3, "cherry_pink", 5), (20, 21, 3, "cherry_pink", 4),
    ])
    return c


def build_autumn_puddle(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-autumn-puddle (32x32, 2x2, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 32, ramps)
    paint_puddle_base(c, 5, [
        (13, 21), (10, 24), (7, 26), (5, 27), (4, 27), (3, 26), (3, 25), (4, 24), (5, 25), (6, 27),
        (6, 28), (5, 29), (4, 29), (4, 29), (4, 28), (5, 28), (6, 27), (8, 26), (10, 24), (12, 22), (14, 19),
    ], seed=37)
    for x, y, w, t in [
        (12, 8, 7, 5), (14, 8, 3, 6), (6, 12, 8, 5), (8, 12, 3, 6),
        (18, 14, 7, 5), (10, 18, 6, 5), (11, 18, 3, 6), (15, 22, 8, 5), (18, 22, 3, 6),
    ]:
        c.HL(x, y, w, "spring_water", t)
    paint_spans(c, 11, [(26, 28, "moss_olive", 5), (25, 28, "moss_olive", 3), (25, 28, "slate_stone", 2)])

    # Floating crimson palmate maple leaves, notched golden ginkgo fan & warm amber leaves
    paint_hl_list(c, [
        (15, 15, 2, "maple_crimson", 6), (18, 15, 2, "maple_crimson", 5), (14, 16, 6, "maple_crimson", 5),
        (17, 16, 1, "maple_crimson", 4), (14, 17, 5, "maple_crimson", 4), (18, 17, 1, "maple_crimson", 3),
        (15, 18, 4, "maple_crimson", 2), (13, 18, 2, "spring_water", 6),
        (7, 9, 2, "ginkgo_gold", 5), (10, 9, 2, "ginkgo_gold", 5), (7, 10, 5, "ginkgo_gold", 4),
        (8, 10, 1, "ginkgo_gold", 5), (8, 11, 3, "ginkgo_gold", 2), (11, 11, 2, "spring_water", 6),
        (19, 9, 3, "autumn_amber", 5), (19, 10, 4, "autumn_amber", 4), (20, 11, 3, "autumn_amber", 2),
        (6, 18, 3, "maple_crimson", 5), (6, 19, 4, "maple_crimson", 4), (7, 20, 3, "maple_crimson", 2),
        (10, 20, 2, "spring_water", 6),
        (20, 21, 4, "ginkgo_gold", 5), (20, 22, 5, "ginkgo_gold", 4), (22, 22, 3, "autumn_amber", 3),
        (21, 23, 3, "autumn_amber", 2),
    ])
    return c


def draw_ford_stone(
    c: MaterialCanvas,
    x0: int,
    y0: int,
    top_spans: list[tuple[int, int]],
    wall_h: int,
    moss_shelves: list[tuple[int, int, list[tuple[int, int]]]],
    seed: int,
) -> None:
    """Sculpt a broad low-profile faceted 3/4 river stepping stone + flat horizontal stream wake."""
    top_h = len(top_spans)
    bot_lx, bot_rx = top_spans[-1]
    for wy in range(0, wall_h + 2):
        y = y0 + top_h + wy
        pad_l = 3 if wy <= wall_h - 1 else 1
        pad_r = 2 if wy <= wall_h - 1 else 1
        inset = 2 if wy == wall_h + 1 else 0
        lx = x0 + bot_lx - pad_l + inset
        rx = x0 + bot_rx + pad_r - inset
        for x in range(lx, rx + 1):
            t = (4 if x < x0 + (bot_lx + bot_rx) // 2 else 3) if wy == wall_h + 1 else (5 if x <= lx + 1 else 3)
            c.P(x, y, "spring_water", t)
    c.HL(x0 + bot_lx - 3, y0 + top_h, 3, "spring_water", 6)
    c.HL(x0 + bot_lx - 2, y0 + top_h + 1, 2, "spring_water", 5)
    paint_faceted_rock(c, x0, y0, top_spans, wall_h, seed=seed, bright_top=True)
    c.HL(x0 + bot_lx + 1, y0 + top_h + wall_h, max(2, (bot_rx - bot_lx) - 2), "spring_water", 2)
    for mx, my, m_spans in moss_shelves:
        paint_moss_shelf(c, x0 + mx, y0 + my, m_spans, drape=False)


def build_mossy_ford(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-mossy-ford (48x32, 3x2, formClass=C, decal=True)."""
    c = MaterialCanvas(48, 32, ramps)
    for x, y, w, t in [
        (10, 10, 9, 3), (12, 10, 5, 4), (25, 10, 11, 3), (27, 10, 6, 4), (29, 10, 3, 5),
        (7, 14, 10, 3), (9, 14, 6, 4), (20, 15, 13, 3), (22, 15, 8, 4), (24, 15, 3, 5),
        (34, 15, 10, 3), (36, 15, 5, 4), (3, 20, 13, 3), (5, 21, 9, 4), (7, 21, 4, 5),
        (15, 21, 11, 3), (17, 22, 7, 4), (19, 22, 3, 6), (33, 19, 11, 3), (35, 20, 7, 4),
        (37, 20, 3, 5), (22, 24, 14, 3), (25, 25, 9, 4), (27, 25, 3, 5),
    ]:
        c.HL(x, y, w, "spring_water", t)

    # Four Y-depth staggered broad faceted mossy stepping stones (back-to-front draw order)
    draw_ford_stone(
        c, 14, 6, [(3, 9), (1, 10), (0, 11), (0, 11), (1, 10), (2, 9)], 2,
        [(1, 0, [(1, 5), (0, 5)]), (7, 1, [(0, 3), (1, 3)])], seed=21,
    )
    draw_ford_stone(
        c, 36, 9, [(2, 8), (1, 9), (0, 10), (0, 10), (1, 9), (2, 8)], 2,
        [(4, 0, [(1, 5), (0, 5)])], seed=35,
    )
    draw_ford_stone(
        c, 2, 12, [(3, 9), (1, 10), (0, 11), (0, 11), (1, 10), (2, 9)], 2,
        [(1, 1, [(1, 4), (0, 5)])], seed=49,
    )
    draw_ford_stone(
        c, 23, 15, [(3, 10), (1, 11), (0, 12), (0, 12), (1, 11), (2, 10)], 2,
        [(1, 1, [(1, 4), (0, 5)]), (8, 0, [(0, 3), (1, 3)])], seed=63,
    )
    paint_hl_list(c, [
        (13, 15, 4, "spring_water", 5), (14, 15, 2, "spring_water", 6),
        (35, 18, 4, "spring_water", 5), (36, 18, 2, "spring_water", 6),
    ])
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-water-emerald-grotto.png": build_emerald_grotto,
        "bd-eco-water-petal-puddle.png": build_petal_puddle,
        "bd-eco-water-autumn-puddle.png": build_autumn_puddle,
        "bd-eco-water-mossy-ford.png": build_mossy_ford,
    }
    for filename, builder in targets.items():
        canvas = builder(ramps)
        out_path = canvas.save(OUT_DIR / filename)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
