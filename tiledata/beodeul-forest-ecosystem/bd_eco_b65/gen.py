#!/usr/bin/env python3
"""beodeul_city Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b65 (4 sprites).

Craft mode: 1-shot OPRN v5 + Derek Yu v3.1 (jagged stepped 2-5px tuft clusters,
true 30-45% 3/4 top planes, flat 2:1 foreshortened lilypads/duckweed, cylindrical
45-deg top-left lit bark, open sunlit crowns/petals, zero radial blob() domes,
zero 1px salt-and-pepper noise, zero #000000).
"""
from __future__ import annotations

from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b65/pieces"


def paint_spans(c: MaterialCanvas, x0: int, y0: int, spans: list[tuple[int, int]], mat: str, tone: int) -> None:
    for dy, (lx, rx) in enumerate(spans):
        if rx >= lx:
            c.HL(x0 + lx, y0 + dy, rx - lx + 1, mat, tone)


def draw_water_basin(c: MaterialCanvas, y0: int, spans: list[tuple[int, int]], *, seed: int, deep_rows: int = 5) -> None:
    """Paint an organic 3/4 forest pond/marsh water plane (deep teal back -> clear blue front)."""
    n_rows = len(spans)
    for dy, (lx, rx) in enumerate(spans):
        y = y0 + dy
        ry_f = dy / max(1.0, float(n_rows - 1))
        for x in range(lx, rx + 1):
            edge_d = min(x - lx, rx - x)
            if dy == 0 or (dy == 1 and edge_d <= 1):
                base = 0 if x > (lx + rx) // 2 else 1
            elif dy < deep_rows:
                base = 1 if ry_f < 0.18 else 2
            elif ry_f < 0.62:
                base = 3
            else:
                base = 4 if edge_d >= 3 else 3
            _, ct = tex_cluster(x, y, "spring_water", base, s=seed, scale=4, amt=0.30)
            t = max(1 if dy > 0 else 0, min(4, ct))
            if dy == n_rows - 1:
                t = 2 if x > (lx + rx) // 2 else 3
            elif edge_d == 0:
                t = 1 if dy < n_rows // 2 else 2
            c.P(x, y, "spring_water", t)


def draw_ripples(c: MaterialCanvas, arcs: list[tuple[int, int, int, int]]) -> None:
    for x, y, w, t in arcs:
        c.HL(x, y, max(2, w), "spring_water", t)


def draw_boulder_34(c: MaterialCanvas, x0: int, y0: int, top_spans: list[tuple[int, int]], wall_h: int, *, mat: str = "slate_stone", seed: int = 19, water_collar: bool = True) -> None:
    """Sculpt a faceted 3/4 boulder with 40%+ visible top plane, shaded front wall & waterline."""
    top_h = len(top_spans)
    bot_lx, bot_rx = top_spans[-1]
    for dy, (lx, rx) in enumerate(top_spans):
        y, w = y0 + dy, max(1, rx - lx)
        for x in range(x0 + lx, x0 + rx + 1):
            rx_f = (x - (x0 + lx)) / float(w)
            ry_f = dy / max(1.0, float(top_h - 1))
            _, ct = tex_cluster(x, y, mat, 3, s=seed, scale=3, amt=0.34)
            if rx_f < 0.42 and ry_f < 0.52:
                t = 5 if (rx_f < 0.25 and dy <= 1) else 4
            elif rx_f > 0.78:
                t = 2
            else:
                t = max(3, min(4, ct + 1))
            if dy == top_h - 1 and rx_f < 0.72:
                t = 5 if rx_f < 0.36 else 4
            c.P(x, y, mat, t)

    for wy in range(wall_h):
        y = y0 + top_h + wy
        inset = 1 if (wy == wall_h - 1 and (bot_rx - bot_lx) >= 6) else 0
        lx, rx = x0 + bot_lx + inset, x0 + bot_rx - inset
        w = max(1, rx - lx)
        for x in range(lx, rx + 1):
            rx_f = (x - lx) / float(w)
            t = 2 if (rx_f < 0.24 and wy < wall_h - 1) else (1 if (rx_f < 0.68 and wy < wall_h - 1) else 0)
            if (x - wy) % 7 == 0 and 0.25 < rx_f < 0.75:
                t = 0
            c.P(x, y, mat, t)

    if water_collar:
        wy, span = y0 + top_h + wall_h, max(2, (bot_rx - bot_lx) - 1)
        c.HL(x0 + bot_lx + 1, wy, span, "spring_water", 0)
        if span >= 5:
            c.HL(x0 + bot_lx + 1, wy + 1, 3, "spring_water", 5)


def draw_moss_shelf(c: MaterialCanvas, x0: int, y0: int, spans: list[tuple[int, int]], *, mat: str = "moss_olive") -> None:
    """Paint a jagged stepped 2-5px tuft-shelf moss cushion with 45-deg top-left lighting."""
    h = len(spans)
    for dy, (lx, rx) in enumerate(spans):
        y = y0 + dy
        for x in range(x0 + lx, x0 + rx + 1):
            if dy == 0 and x <= x0 + (lx + rx) // 2 + 1:
                t = 5
            elif dy < h - 1 and x <= x0 + lx + 1:
                t = 5 if dy == 1 else 4
            elif dy == h - 1:
                t = 1 if x > x0 + (lx + rx) // 2 else 2
            elif x >= x0 + rx - 1:
                t = 2
            else:
                t = 4 if dy <= h // 2 else 3
            c.P(x, y, mat, t)


def draw_fern_tuft(c: MaterialCanvas, cx: int, cy: int, *, flip: bool = False) -> None:
    """Sculpt connected stepped 2-4px serrated 3/4 fern fronds (zero floating detached pixels)."""
    rows = [
        [(-3, -1, 6), (1, 2, 4)],
        [(-5, -2, 6), (-1, 3, 5)],
        [(-6, -3, 5), (-2, 4, 4)],
        [(-4, 0, 5), (1, 5, 3)],
        [(-5, -1, 4), (0, 3, 3), (4, 6, 2)],
        [(-3, 0, 3), (1, 4, 2)],
        [(-1, 2, 1)],
    ]
    for dy, segs in enumerate(rows, start=-4):
        for lx, rx, tone in segs:
            a, b = (-rx, -lx) if flip else (lx, rx)
            mat = "lush_green" if tone >= 3 else "oak_foliage"
            c.HL(cx + a, cy + dy, b - a + 1, mat, tone)


def draw_blade(c: MaterialCanvas, rows: list[tuple[int, int, int]], *, mat: str = "lush_green", lit_y: int = 12) -> None:
    """Paint a chunky 2-3px wide reed/sedge blade (sunlit left ridge, shaded right edge)."""
    hi = c.ramp_len(mat) - 1
    for x0, x1, y in rows:
        c.P(x0, y, mat, hi if y <= lit_y else hi - 1)
        for xm in range(x0 + 1, x1):
            c.P(xm, y, mat, hi - 1 if y <= lit_y + 3 else hi - 2)
        if x1 > x0:
            c.P(x1, y, mat, max(1, hi - 3) if y <= lit_y + 4 else 1)


def draw_cattail_spike(c: MaterialCanvas, x: int, y0: int, h: int, culm_y1: int) -> None:
    """Paint a 3D cylindrical 3px-wide brown velvet cattail spike + 2px green culm."""
    for y in range(y0 + h, culm_y1 + 1):
        c.P(x + 1, y, "oak_foliage", 4)
        c.P(x + 2, y, "oak_foliage", 2)
    c.HL(x + 1, y0 - 2, 2, "birch_cream", 4)
    c.P(x + 1, y0 - 1, "birch_cream", 3)
    c.P(x + 2, y0 - 1, "oak_bark", 3)
    for dy in range(h):
        y = y0 + dy
        if dy in (0, h - 1):
            c.P(x + 1, y, "red_cedar", 4 if dy == 0 else 2)
            c.P(x + 2, y, "red_cedar", 2 if dy == 0 else 0)
        else:
            c.P(x, y, "red_cedar", 5 if dy <= 2 else 4)
            c.P(x + 1, y, "oak_bark", 2 if dy < h - 2 else 1)
            c.P(x + 2, y, "red_cedar", 1 if dy < h - 2 else 0)


def draw_lilypad_34(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, notch_dir: tuple[float, float], mat: str = "lush_green", seed: int = 11) -> None:
    """Sculpt a flat 2:1 foreshortened 3/4 horizontal lilypad disc + 1px dark front meniscus."""
    nx_d, ny_d = notch_dir
    hi = c.ramp_len(mat) - 1
    pad_pts: set[tuple[int, int]] = set()
    for y in range(cy - ry, cy + ry + 1):
        dy = (y - cy) / max(1.0, float(ry))
        span = int(round(rx * max(0.0, 1.0 - dy * dy * 0.90) ** 0.5))
        if span < 2:
            continue
        for x in range(cx - span, cx + span + 1):
            dx = (x - cx) / max(1.0, float(rx))
            along = dx * nx_d + dy * ny_d
            perp = abs(dx * (-ny_d) + dy * nx_d)
            if along > 0.14 and perp < (along - 0.08) * 0.62:
                continue
            lit = -dx * 0.50 - dy * 0.72
            _, ct = tex_cluster(x, y, mat, hi - 2, s=seed, scale=3, amt=0.30)
            t = (hi if (x + y) % 5 != 0 else hi - 1) if lit > 0.30 else (max(hi - 2, min(hi - 1, ct)) if lit > -0.20 else hi - 3)
            if (y == cy + ry and dx >= -0.25) or (x == cx + span and dy >= 0.0):
                t = 2
            c.P(x, y, mat, t)
            pad_pts.add((x, y))

    c.HL(cx - 1, cy, 2, mat, hi - 3)
    for x, y in sorted(pad_pts):
        if x >= cx - rx // 3 and y >= cy and (x, y + 1) not in pad_pts:
            c.P(x, y + 1, "oak_foliage", 0 if x > cx else 1)


def draw_pink_lotus(c: MaterialCanvas, cx: int, cy: int, *, bud: bool = False) -> None:
    """Sculpt an open 3/4 multi-petaled pink lotus bloom (notched petal tips + solid golden core)."""
    if bud:
        c.HL(cx - 1, cy + 2, 4, "oak_foliage", 1)
        c.HL(cx - 1, cy + 1, 3, "lush_green", 3)
        c.R(cx - 1, cy - 2, 2, 3, "cherry_pink", 5)
        c.HL(cx, cy - 3, 2, "cherry_pink", 5)
        c.R(cx + 1, cy - 2, 2, 3, "cherry_pink", 3)
        c.HL(cx, cy, 2, "cherry_pink", 2)
        return

    c.HL(cx - 3, cy + 3, 7, "oak_foliage", 1)
    c.HL(cx - 4, cy + 2, 9, "lush_green", 2)
    # Notched back & side petal crown (sunlit upper-left cherry_pink 5 -> shaded right 3)
    c.HL(cx - 3, cy - 3, 2, "cherry_pink", 5)
    c.HL(cx, cy - 3, 2, "cherry_pink", 5)
    c.HL(cx - 4, cy - 2, 6, "cherry_pink", 5)
    c.HL(cx + 2, cy - 2, 3, "cherry_pink", 4)
    c.R(cx - 5, cy - 1, 11, 2, "cherry_pink", 4)
    c.R(cx + 2, cy - 1, 4, 2, "cherry_pink", 3)
    c.HL(cx + 3, cy, 3, "cherry_pink", 2)
    # Solid golden stamen cup center (zero inner gaps)
    c.HL(cx - 2, cy - 1, 3, "ginkgo_gold", 5)
    c.HL(cx - 1, cy, 3, "ginkgo_gold", 3)
    # Overlapping foreground cup petals
    c.HL(cx - 4, cy + 1, 3, "cherry_pink", 4)
    c.HL(cx - 1, cy + 1, 3, "cherry_pink", 5)
    c.HL(cx + 2, cy + 1, 3, "cherry_pink", 2)
    c.HL(cx - 3, cy + 2, 4, "cherry_pink", 2)
    c.HL(cx + 1, cy + 2, 3, "cherry_pink", 1)


def draw_sunken_trunk(c: MaterialCanvas, segments: list[tuple[int, int, int]], *, hollow_xy: tuple[int, int] | None = None, seed: int = 31) -> None:
    """Sculpt a 3/4 cylindrical decaying trunk (45-deg lit upper ridge + weathered hollow end)."""
    for x, y_top, y_bot in segments:
        h = max(1, y_bot - y_top + 1)
        for dy in range(h):
            y, yf = y_top + dy, dy / max(1.0, float(h - 1))
            _, ct = tex_cluster(x, y, "oak_bark", 2, s=seed, scale=4, amt=0.36)
            if dy == 0:
                mat, t = "oak_bark", 4 if (x // 3) % 4 != 0 else 3
            elif yf < 0.36:
                mat, t = "oak_bark", 4 if ct >= 3 else 3
            elif yf < 0.68:
                mat, t = "oak_bark", max(1, min(3, ct))
            elif dy < h - 1:
                mat, t = "red_cedar", 2 if (x // 4) % 2 == 0 else 1
            else:
                mat, t = "oak_bark", 0
            if (dy in (3, 5)) and ((x + dy * 2) // 4) % 3 == 0 and dy < h - 1:
                mat, t = "oak_bark", max(0, t - 1)
            c.P(x, y, mat, t)
        c.P(x, y_bot + 1, "spring_water", 0)

    if hollow_xy is not None:
        hx, hy = hollow_xy
        paint_spans(c, hx, hy, [(1, 4), (0, 5), (0, 5), (0, 5), (0, 5), (1, 4)], "oak_bark", 3)
        paint_spans(c, hx, hy + 1, [(1, 3), (1, 4), (1, 4), (1, 3)], "birch_cream", 3)
        c.VL(hx, hy + 1, 3, "oak_bark", 4)
        c.R(hx + 2, hy + 2, 2, 3, "red_cedar", 0)
        c.P(hx + 1, hy + 2, "red_cedar", 1)


def build_marsh_lotus(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-marsh-lotus (64x48, 4x3, formClass=B, decal=False)."""
    c = MaterialCanvas(64, 48, ramps)
    basin_spans = [
        (16, 46), (12, 51), (9, 54), (7, 56), (6, 57), (5, 58), (5, 59), (4, 59),
        (4, 60), (4, 60), (4, 60), (4, 60), (4, 59), (4, 59), (4, 58), (4, 58),
        (5, 58), (5, 57), (5, 57), (6, 57), (6, 56), (7, 56), (7, 55), (8, 55),
        (9, 54), (10, 53), (11, 52), (13, 50), (15, 48), (18, 46), (21, 43), (24, 39),
    ]
    draw_water_basin(c, 11, basin_spans, seed=17, deep_rows=7)
    draw_ripples(c, [
        (14, 17, 6, 4), (31, 16, 7, 4), (33, 16, 3, 5), (46, 19, 6, 4),
        (9, 25, 6, 5), (11, 25, 3, 6), (31, 26, 7, 5), (49, 27, 5, 5),
        (12, 35, 7, 5), (14, 35, 3, 6), (36, 37, 8, 5), (38, 37, 4, 6), (24, 40, 6, 5),
    ])

    # Back & side staggered 3/4 mossy boulders + reed clusters
    draw_boulder_34(c, 5, 5, [(3, 12), (1, 14), (0, 15), (0, 16), (0, 16), (1, 15)], 4, seed=21)
    draw_moss_shelf(c, 6, 4, [(3, 10), (1, 12), (0, 13), (1, 11), (3, 8)])
    draw_boulder_34(c, 21, 4, [(2, 10), (1, 12), (0, 13), (0, 13), (1, 12)], 3, seed=33)
    draw_moss_shelf(c, 23, 4, [(2, 8), (0, 10), (1, 9)])
    draw_boulder_34(c, 35, 6, [(2, 10), (0, 12), (0, 13), (1, 12)], 3, seed=45)
    draw_moss_shelf(c, 37, 5, [(1, 7), (0, 9), (2, 8)])

    draw_moss_shelf(c, 48, 13, [(2, 9), (0, 11), (0, 12), (1, 10)])
    draw_blade(c, [(52, 53, y) for y in range(2, 8)] + [(51, 53, y) for y in range(8, 15)], lit_y=7)
    draw_blade(c, [(56, 57, y) for y in range(4, 9)] + [(54, 56, y) for y in range(9, 16)], mat="oak_foliage", lit_y=8)
    draw_blade(c, [(48, 49, 6), (48, 50, 7), (49, 51, 8), (49, 51, 9), (50, 52, 10), (50, 52, 11), (50, 52, 12), (50, 52, 13)], lit_y=9)
    draw_blade(c, [(59, 60, 8), (58, 60, 9), (57, 59, 10), (56, 58, 11), (55, 57, 12), (55, 57, 13), (54, 56, 14)], mat="pine_teal", lit_y=10)
    draw_boulder_34(c, 50, 12, [(2, 8), (0, 10), (0, 11), (1, 10)], 3, seed=57)
    draw_boulder_34(c, 53, 22, [(2, 7), (0, 8), (0, 8), (1, 7)], 3, seed=66)
    draw_moss_shelf(c, 54, 21, [(1, 5), (0, 6), (1, 5)])

    draw_boulder_34(c, 2, 13, [(2, 8), (0, 10), (0, 10), (1, 9)], 3, seed=62)
    draw_moss_shelf(c, 3, 12, [(1, 6), (0, 8), (1, 7)])
    draw_blade(c, [(2, 3, 18), (2, 4, 19), (3, 5, 20), (3, 5, 21), (4, 6, 22), (4, 6, 23), (5, 7, 24)], lit_y=20)
    draw_blade(c, [(7, 8, 16), (6, 8, 17), (6, 8, 18), (6, 8, 19), (6, 8, 20), (5, 7, 21), (5, 7, 22)], mat="oak_foliage", lit_y=18)

    # Staggered Y-depth flat 2:1 lilypads & blooming pink lotuses
    draw_lilypad_34(c, 22, 21, 7, 3, notch_dir=(-0.85, -0.45), seed=14)
    draw_pink_lotus(c, 23, 17)
    draw_lilypad_34(c, 42, 22, 7, 3, notch_dir=(0.88, -0.35), seed=27)
    draw_pink_lotus(c, 41, 19)
    draw_lilypad_34(c, 15, 30, 5, 2, notch_dir=(-0.90, 0.25), mat="oak_foliage", seed=39)
    draw_lilypad_34(c, 28, 32, 8, 4, notch_dir=(0.75, 0.55), seed=51)
    draw_pink_lotus(c, 28, 28)
    draw_lilypad_34(c, 46, 31, 6, 3, notch_dir=(0.85, 0.40), seed=63)
    draw_pink_lotus(c, 47, 28, bud=True)

    # Foreground low 3/4 mossy shoreline boulders
    draw_boulder_34(c, 6, 36, [(2, 10), (0, 12), (0, 13), (1, 12)], 3, seed=71, water_collar=False)
    draw_moss_shelf(c, 7, 36, [(1, 7), (0, 9), (2, 8)])
    draw_boulder_34(c, 44, 36, [(2, 11), (0, 13), (0, 13), (1, 12)], 3, seed=83, water_collar=False)
    draw_moss_shelf(c, 47, 36, [(2, 8), (0, 10), (1, 8)])
    draw_boulder_34(c, 21, 40, [(2, 9), (0, 11), (1, 10)], 2, seed=91, water_collar=False)
    draw_moss_shelf(c, 33, 41, [(1, 7), (0, 9), (1, 8), (2, 7)])
    c.foot_shadow(8, 43, 11, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(22, 45, 10, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(46, 43, 11, h=2, mat="oak_foliage", t=0)
    return c


def build_cattail_shoal(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-cattail-shoal (48x48, 3x3, formClass=B, decal=False)."""
    c = MaterialCanvas(48, 48, ramps)
    shoal_spans = [
        (11, 36), (8, 40), (6, 42), (5, 43), (4, 44), (4, 44), (3, 44), (3, 45),
        (3, 45), (3, 45), (3, 44), (3, 44), (4, 44), (4, 43), (4, 43), (4, 43),
        (5, 43), (5, 42), (5, 42), (6, 42), (6, 41), (7, 41), (8, 40), (9, 39),
        (10, 38), (12, 36), (14, 34), (17, 31), (20, 28),
    ]
    draw_water_basin(c, 15, shoal_spans, seed=29, deep_rows=6)
    draw_ripples(c, [
        (19, 19, 6, 4), (21, 19, 3, 5), (7, 26, 5, 5), (34, 29, 5, 5),
        (12, 39, 7, 5), (14, 39, 3, 6), (28, 40, 6, 5),
    ])

    # Floating flat 2:1 duckweed clusters (개구리밥 — chunky 2-5px flat mats)
    for dx, dy, spans in [
        (20, 20, [(2, 7), (0, 9), (1, 7)]),
        (28, 23, [(1, 5), (0, 6)]),
        (7, 34, [(2, 7), (0, 9), (1, 8)]),
        (24, 36, [(2, 8), (0, 10), (1, 9), (3, 7)]),
        (34, 33, [(1, 5), (0, 6)]),
    ]:
        for r_i, (lx, rx) in enumerate(spans):
            for x in range(dx + lx, dx + rx + 1):
                is_bot = r_i == len(spans) - 1
                mat = "lush_green" if (x + r_i) % 3 == 0 and not is_bot else "moss_olive"
                c.P(x, dy + r_i, mat, 2 if is_bot else (5 if x <= dx + (lx + rx) // 2 else 4))

    # Back-left hero tall cattail stand & right-mid staggered cattail cluster
    draw_moss_shelf(c, 5, 17, [(3, 12), (1, 14), (0, 15), (0, 15), (2, 13)])
    c.HL(7, 22, 11, "oak_bark", 1)
    c.HL(8, 23, 9, "spring_water", 0)
    draw_cattail_spike(c, 9, 4, 7, 19)
    draw_cattail_spike(c, 14, 7, 6, 19)
    draw_cattail_spike(c, 6, 9, 6, 20)
    draw_blade(c, [(3, 4, 10), (3, 5, 11), (4, 6, 12), (4, 6, 13), (5, 7, 14), (5, 7, 15), (6, 8, 16), (6, 8, 17), (7, 9, 18)], lit_y=13)
    draw_blade(c, [(19, 20, 9), (18, 20, 10), (17, 19, 11), (17, 19, 12), (16, 18, 13), (16, 18, 14), (15, 17, 15), (15, 17, 16), (14, 16, 17)], mat="oak_foliage", lit_y=12)
    draw_blade(c, [(11, 13, y) for y in range(12, 20)], lit_y=14)

    draw_boulder_34(c, 24, 11, [(2, 8), (0, 10), (0, 10), (1, 9)], 3, seed=41)
    draw_moss_shelf(c, 33, 19, [(2, 10), (0, 12), (0, 12), (1, 11)])
    c.HL(35, 23, 9, "spring_water", 0)
    draw_cattail_spike(c, 36, 7, 7, 21)
    draw_cattail_spike(c, 40, 11, 6, 21)
    draw_blade(c, [(33, 34, 11), (33, 35, 12), (34, 36, 13), (34, 36, 14), (35, 37, 15), (35, 37, 16), (35, 37, 17), (35, 37, 18), (35, 37, 19)], lit_y=14)
    draw_blade(c, [(44, 45, 13), (43, 45, 14), (42, 44, 15), (42, 44, 16), (41, 43, 17), (41, 43, 18), (40, 42, 19), (40, 42, 20)], mat="pine_teal", lit_y=15)
    draw_moss_shelf(c, 39, 26, [(2, 6), (0, 7), (1, 6)])

    # Half-sunken 3/4 mossy decaying log diagonally spanning shoal
    log_segs = [(x, 25 + ((x - 10) * 3) // 23, 25 + ((x - 10) * 3) // 23 + (6 if x < 25 else 5 if x < 30 else 3)) for x in range(10, 34)]
    draw_sunken_trunk(c, log_segs, hollow_xy=(9, 25), seed=53)
    draw_moss_shelf(c, 15, 24, [(1, 7), (0, 9), (0, 10), (2, 8)])
    draw_moss_shelf(c, 25, 26, [(1, 5), (0, 7), (1, 6)])
    c.HL(29, 32, 6, "spring_water", 5)
    c.HL(31, 32, 3, "spring_water", 6)

    # Foreground mossy bank tussock & stone anchor
    draw_boulder_34(c, 7, 39, [(2, 8), (0, 10), (1, 9)], 2, seed=67, water_collar=False)
    draw_moss_shelf(c, 8, 39, [(1, 6), (0, 8), (2, 7)])
    draw_moss_shelf(c, 29, 41, [(2, 10), (0, 12), (1, 11), (3, 9)])
    c.foot_shadow(8, 44, 9, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(31, 45, 10, h=2, mat="oak_foliage", t=0)
    return c


def build_sunken_log(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-sunken-log (48x32, 3x2, formClass=B, decal=False)."""
    c = MaterialCanvas(48, 32, ramps)
    apron_spans = [
        (10, 38), (6, 42), (4, 44), (3, 45), (2, 45), (2, 46), (2, 46), (2, 46),
        (2, 46), (3, 45), (3, 45), (4, 44), (5, 43), (6, 42), (8, 40), (10, 38),
        (13, 35), (17, 31), (21, 27),
    ]
    draw_water_basin(c, 11, apron_spans, seed=37, deep_rows=4)
    draw_ripples(c, [
        (4, 15, 5, 5), (37, 14, 6, 5), (39, 14, 3, 6),
        (5, 22, 6, 5), (7, 22, 3, 6), (24, 25, 8, 5), (26, 25, 4, 6),
        (15, 27, 6, 5), (33, 24, 6, 4),
    ])

    draw_blade(c, [(8, 9, y) for y in range(1, 7)] + [(8, 10, y) for y in range(7, 13)], lit_y=6)
    draw_blade(c, [(4, 5, 4), (4, 6, 5), (5, 7, 6), (5, 7, 7), (6, 8, 8), (6, 8, 9), (6, 8, 10), (7, 9, 11)], lit_y=7)
    draw_blade(c, [(13, 14, 3), (12, 14, 4), (12, 14, 5), (11, 13, 6), (11, 13, 7), (10, 12, 8), (10, 12, 9), (10, 12, 10)], mat="pine_teal", lit_y=6)

    trunk_segs = [
        (x, 9 + (max(0, x - 9) * 5) // 31, 9 + (max(0, x - 9) * 5) // 31 + (9 if x < 21 else 8 if x < 31 else 6 if x < 36 else 4))
        for x in range(8, 41)
    ]
    draw_sunken_trunk(c, trunk_segs, hollow_xy=(7, 10), seed=47)

    # Broken 3/4 vertical branch knot stub on upper trunk
    for y in range(6, 11):
        c.HL(22, y, 2, "oak_bark", 4)
        c.HL(24, y, 2, "oak_bark", 2)
        c.P(26, y, "oak_bark", 0)
    c.HL(22, 5, 4, "oak_bark", 4)
    c.HL(23, 6, 2, "red_cedar", 1)

    draw_moss_shelf(c, 12, 8, [(2, 8), (0, 10), (0, 10), (1, 9), (3, 7)])
    draw_moss_shelf(c, 26, 11, [(2, 7), (0, 9), (0, 9), (2, 7)])
    c.HL(9, 20, 12, "spring_water", 5)
    c.HL(12, 20, 4, "spring_water", 6)
    c.HL(33, 20, 9, "spring_water", 5)
    c.HL(35, 19, 5, "spring_water", 6)

    draw_lilypad_34(c, 16, 24, 5, 2, notch_dir=(-0.85, 0.40), seed=73)
    draw_blade(c, [(37, 38, 10), (37, 39, 11), (36, 38, 12), (36, 38, 13), (36, 38, 14), (36, 38, 15), (36, 38, 16), (36, 38, 17)], lit_y=13)
    draw_blade(c, [(42, 43, 12), (41, 43, 13), (40, 42, 14), (40, 42, 15), (39, 41, 16), (39, 41, 17), (38, 40, 18)], mat="pine_teal", lit_y=14)
    draw_moss_shelf(c, 35, 18, [(1, 6), (0, 8), (1, 7)], mat="lush_green")
    return c


def build_stone_slab_bridge(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-stone-slab-bridge (64x32, 4x2, formClass=B, decal=False)."""
    c = MaterialCanvas(64, 32, ramps)
    creek_spans = [
        (22, 41), (20, 43), (19, 44), (18, 45), (17, 46), (17, 46), (16, 47),
        (16, 47), (16, 47), (16, 47), (16, 47), (16, 47), (16, 47), (16, 47),
        (16, 47), (16, 47), (16, 47), (16, 47), (15, 48), (15, 48), (14, 49),
        (14, 49), (15, 48), (15, 48), (16, 47), (17, 46), (19, 44), (21, 42), (24, 39),
    ]
    draw_water_basin(c, 2, creek_spans, seed=59, deep_rows=4)
    for y in range(19, 23):
        c.HL(16, y, 32, "spring_water", 0 if y <= 20 else 1)
    draw_ripples(c, [
        (24, 4, 6, 5), (26, 4, 3, 6), (34, 6, 6, 5),
        (18, 24, 8, 5), (20, 24, 4, 6), (35, 25, 9, 5), (38, 25, 4, 6),
        (25, 28, 11, 5), (28, 28, 5, 6),
    ])

    # Left & right stacked 3/4 slate stone bridge abutments
    draw_boulder_34(c, 2, 13, [(2, 13), (0, 15), (0, 16), (0, 16), (1, 15)], 5, seed=13)
    draw_boulder_34(c, 45, 13, [(1, 15), (0, 16), (0, 16), (0, 15), (2, 13)], 5, seed=27)
    draw_boulder_34(c, 3, 6, [(2, 10), (0, 12), (0, 12), (1, 11)], 3, seed=31, water_collar=False)
    draw_boulder_34(c, 48, 6, [(1, 11), (0, 12), (0, 12), (2, 10)], 3, seed=43, water_collar=False)

    # Monolithic 3/4 mossy slate slab deck (x=9..54, 9px walkable top plane + 4px front lintel)
    for x in range(9, 55):
        arch = 0 if 17 <= x <= 46 else 1
        yt, yb_top = 7 + arch, 15 + arch
        for y in range(yt, yb_top + 1):
            dy = y - yt
            _, ct = tex_cluster(x, y, "slate_stone", 4, s=79, scale=4, amt=0.32)
            if dy == 0:
                t = 5 if x <= 38 else 4
            elif dy == yb_top - yt:
                t = 5 if x <= 42 else 4
            else:
                t = 5 if (x <= 22 and dy <= 3) else (3 if x >= 47 else max(3, min(5, ct)))
            if (x == 26 + dy // 3 and 2 <= dy <= 6) or (x == 40 - dy // 3 and 3 <= dy <= 7):
                t = 2
            c.P(x, y, "slate_stone", t)

        for wy in range(1, 5):
            y = yb_top + wy
            _, wt = tex_cluster(x, y, "slate_stone", 1, s=97, scale=3, amt=0.35)
            t = (2 if x <= 26 else 1) if wy == 1 else ((2 if (x <= 16 and wy == 2) else max(0, min(2, wt))) if wy < 4 else 0)
            if x in (27, 39) and wy <= 3:
                t = 0
            c.P(x, y, "slate_stone", t)

    draw_moss_shelf(c, 11, 7, [(2, 10), (0, 12), (0, 11), (2, 8)])
    draw_moss_shelf(c, 42, 12, [(2, 9), (0, 11), (0, 11), (2, 9)])
    draw_moss_shelf(c, 4, 18, [(1, 8), (0, 10), (1, 9)])
    draw_moss_shelf(c, 49, 18, [(1, 8), (0, 10), (2, 9)])
    draw_fern_tuft(c, 8, 9, flip=False)
    draw_fern_tuft(c, 55, 9, flip=True)
    draw_fern_tuft(c, 8, 22, flip=False)
    draw_fern_tuft(c, 55, 22, flip=True)

    c.HL(14, 23, 4, "spring_water", 5)
    c.HL(46, 23, 4, "spring_water", 5)
    c.foot_shadow(4, 24, 11, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(49, 24, 11, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-water-marsh-lotus.png": build_marsh_lotus,
        "bd-eco-water-cattail-shoal.png": build_cattail_shoal,
        "bd-eco-water-sunken-log.png": build_sunken_log,
        "bd-eco-water-stone-slab-bridge.png": build_stone_slab_bridge,
    }
    for filename, builder in targets.items():
        canvas = builder(ramps)
        out_path = canvas.save(OUT_DIR / filename)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
