#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem — micro-batch bd_eco_b77 (4 ranger/herbcraft sprites)."""
from __future__ import annotations

from pathlib import Path
import sys

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/tiledata/beodeul-forest-ecosystem")
PALETTE_PATH = ROOT / "palette_beodeul_ecosystem_v2.json"
OUT_DIR = ROOT / "bd_eco_b77/pieces"


def paint_moss_tuft(c: MaterialCanvas, ox: int, oy: int, rows: list[tuple[int, int, str, int]]) -> None:
    """Paint a stepped 2-5px jagged moss/leaf tuft shelf (dx, width, mat, tone) per row."""
    for dy, (dx, w, mat, tone) in enumerate(rows):
        c.HL(ox + dx, oy + dy, w, mat, tone)


def draw_timber_post_34(
    c: MaterialCanvas, x: int, y: int, w: int, top_h: int, body_h: int,
    *, bark_mat: str = "oak_bark", cap_mat: str = "birch_cream", seed: int = 1,
) -> None:
    """Sculpt a 3/4 vertical rough-hewn timber post with beveled heartwood top & 45-deg cylinder bark."""
    for dy in range(body_h):
        py = y + top_h + dy
        for dx in range(w):
            if dx == 0:
                t = 3 if dy < body_h - 2 else 2
            elif dx == 1:
                t = 4 if (dy // 3 + seed) % 2 == 0 else 3
            elif dx < w - 2:
                t = 2 if ((dx + dy // 3 + seed) % 3 != 0) else 3
            elif dx == w - 2:
                t = 1
            else:
                t = 0
            if dy == 0 and 0 < dx < w - 1:
                t = max(1, t - 1)
            if dy == body_h - 1:
                t = max(0, t - 1)
            c.P(x + dx, py, bark_mat, t)

    c.P(x - 1, y + top_h + body_h - 1, bark_mat, 2)
    c.P(x + w, y + top_h + body_h - 1, bark_mat, 0)

    for dy in range(top_h):
        py = y + dy
        inset = 1 if (dy == 0 or dy == top_h - 1) and w >= 6 else 0
        for dx in range(inset, w - inset):
            px = x + dx
            if dy == 0:
                c.P(px, py, bark_mat, 3 if dx <= w // 2 else 2)
            elif dx == inset:
                c.P(px, py, bark_mat, 3)
            elif dx == w - inset - 1:
                c.P(px, py, bark_mat, 1)
            elif dy == top_h - 1:
                c.P(px, py, cap_mat, 5 if dx <= w // 2 + 1 else 4)
            else:
                if abs(dx - w // 2) <= 1 and dy == top_h // 2:
                    c.P(px, py, "red_cedar", 3 if dx == w // 2 else 4)
                else:
                    c.P(px, py, cap_mat, 5 if dx <= w // 2 else 3)


def draw_braided_rope_span(c: MaterialCanvas, x0: int, x1: int, y_ends: int, sag: float) -> None:
    """3px-thick catenary braided hemp rope span with 2-3px chunky twist segments."""
    span = max(1, x1 - x0)
    for i, x in enumerate(range(x0, x1 + 1)):
        u = (i / span) * 2.0 - 1.0
        yc = int(round(y_ends + sag * (1.0 - u * u)))
        twist = (x // 2) % 3
        if twist == 0:
            c.P(x, yc, "birch_cream", 5)
            c.P(x, yc + 1, "ginkgo_gold", 3)
        elif twist == 1:
            c.P(x, yc, "birch_cream", 4)
            c.P(x, yc + 1, "birch_cream", 3)
        else:
            c.P(x, yc, "ginkgo_gold", 4)
            c.P(x, yc + 1, "ginkgo_gold", 2)
        c.P(x, yc + 2, "ginkgo_gold", 1 if twist != 2 else 0)


def gen_rope_fence_ew(ramps: PaletteRamps) -> None:
    """bd-eco-craft-rope-fence-ew (48x16): 3/4 rustic trail barrier of 3 mossy posts & sagging hemp rope."""
    c = MaterialCanvas(48, 16, ramps)
    posts = [(4, 2, 7, 4, 8, 1), (21, 1, 7, 4, 9, 2), (37, 2, 7, 4, 8, 3)]

    for px, py, pw, th, bh, _ in posts:
        c.foot_shadow(px - 1, py + th + bh, pw + 3, h=2, mat="oak_foliage", t=0)

    draw_braided_rope_span(c, 10, 21, y_ends=6, sag=3.2)
    draw_braided_rope_span(c, 27, 37, y_ends=6, sag=3.2)

    for px, py, pw, th, bh, sd in posts:
        draw_timber_post_34(c, px, py, pw, th, bh, bark_mat="oak_bark", cap_mat="birch_cream", seed=sd)

    for idx, (px, py, pw, _, _, _) in enumerate(posts):
        cy = py + 4
        c.HL(px - 1, cy, pw + 2, "birch_cream", 4)
        c.P(px - 1, cy, "birch_cream", 5)
        c.P(px + pw, cy, "ginkgo_gold", 1)
        c.HL(px - 1, cy + 1, pw + 2, "ginkgo_gold", 3)
        c.HL(px, cy + 2, pw, "ginkgo_gold", 1)
        c.P(px + 2, cy + 1, "birch_cream", 5)
        c.P(px + 3, cy + 1, "birch_cream", 4)
        if idx == 0:
            c.R(2, cy + 1, 2, 2, "birch_cream", 4)
            c.R(2, cy + 3, 2, 3, "ginkgo_gold", 2)
            c.P(3, cy + 5, "ginkgo_gold", 0)
        elif idx == 2:
            c.R(44, cy + 1, 2, 2, "ginkgo_gold", 3)
            c.R(44, cy + 3, 2, 3, "ginkgo_gold", 1)
            c.P(45, cy + 5, "oak_bark", 0)

    paint_moss_tuft(c, 4, 2, [(0, 3, "moss_olive", 5), (-1, 4, "oak_foliage", 5), (0, 3, "oak_foliage", 3)])
    paint_moss_tuft(c, 24, 3, [(1, 3, "oak_foliage", 5), (0, 4, "oak_foliage", 4), (1, 3, "oak_foliage", 2)])
    paint_moss_tuft(c, 37, 11, [(0, 3, "moss_olive", 4), (-1, 5, "oak_foliage", 3), (-1, 5, "oak_foliage", 1)])
    paint_moss_tuft(c, 8, 12, [(1, 2, "lush_green", 5), (0, 4, "oak_foliage", 3), (0, 4, "oak_foliage", 1)])
    paint_moss_tuft(c, 20, 12, [(0, 3, "moss_olive", 4), (-1, 4, "oak_foliage", 2)])
    c.save(OUT_DIR / "bd-eco-craft-rope-fence-ew.png")


def gen_herb_mortar_rock(ramps: PaletteRamps) -> None:
    """bd-eco-craft-herb-mortar-rock (32x32): 3/4 flat mossy boulder with carved mortar, pestle & herbs."""
    c = MaterialCanvas(32, 32, ramps)
    c.foot_shadow(4, 28, 24, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(6, 29, 20, h=1, mat="oak_foliage", t=0)

    front_pts = [(2, 14), (29, 14), (29, 23), (25, 27), (16, 28), (7, 27), (2, 23)]
    def shade_rock_front(x: int, y: int) -> tuple[str, int]:
        base = (3 if y < 22 else 2) if x < 10 else ((2 if y < 23 else 1) if x < 21 else (1 if y < 21 else 0))
        mat, t = tex_cluster(x, y, "slate_stone", base, s=17, scale=3, amt=0.32)
        if y >= 26 or x >= 28:
            t = min(t, 1 if x < 18 else 0)
        return (mat, max(0, min(5, t)))
    c.poly(front_pts, shade_rock_front)

    c.R(10, 19, 2, 6, "slate_stone", 1)
    c.R(12, 19, 3, 5, "slate_stone", 3)
    c.R(21, 18, 2, 8, "slate_stone", 0)
    c.R(19, 19, 2, 6, "slate_stone", 1)

    top_pts = [(7, 6), (22, 6), (28, 9), (29, 14), (25, 18), (8, 18), (3, 15), (3, 10)]
    def shade_rock_top(x: int, y: int) -> tuple[str, int]:
        base = 5 if (x + y < 24) else (4 if x < 24 else 3)
        mat, t = tex_cluster(x, y, "slate_stone", base, s=31, scale=3, amt=0.25)
        return (mat, max(3, min(5, t)))
    c.poly(top_pts, shade_rock_top)

    for x in range(4, 28):
        by = 17 if 8 <= x <= 24 else (16 if 5 <= x <= 26 else 15)
        c.P(x, by, "roman_marble", 5 if x < 22 else 4)
        c.P(x, by + 1, "slate_stone", 1 if x < 21 else 0)

    for dy in range(-4, 5):
        for dx in range(-6, 7):
            d = (dx / 5.6) ** 2 + (dy / 3.4) ** 2
            px, py = 12 + dx, 12 + dy
            if 0.68 < d <= 1.08:
                c.P(px, py, "roman_marble" if dx + dy < 0 else "slate_stone", 6 if dx + dy < 0 else 3)
            elif d <= 0.68:
                if dy <= -1 or (dx <= -2 and dy <= 1):
                    c.P(px, py, "slate_stone", 0 if dy <= -1 and dx <= 0 else 1)
                elif dy >= 1 and dx >= 0:
                    c.P(px, py, "slate_stone", 4)
                else:
                    c.P(px, py, "slate_stone", 2)

    c.HL(10, 12, 5, "lush_green", 3)
    c.HL(10, 13, 4, "lush_green", 4)
    c.HL(11, 12, 2, "lush_green", 5)

    pestle_rows = [
        (13, 11, 3, ("red_cedar", 2, 4, 1)), (14, 10, 3, ("red_cedar", 4, 5, 2)),
        (14, 9, 4, ("red_cedar", 5, 5, 3)),  (15, 8, 4, ("red_cedar", 5, 4, 2)),
        (16, 7, 4, ("red_cedar", 6, 5, 3)),  (16, 6, 5, ("birch_cream", 5, 4, 2)),
        (17, 5, 4, ("birch_cream", 6, 5, 3)), (18, 4, 3, ("birch_cream", 6, 5, 4)),
    ]
    for px, py, pw, (mat, t_lit, t_mid, t_shd) in pestle_rows:
        for i in range(pw):
            c.P(px + i, py, mat, t_lit if i == 0 else (t_mid if i < pw - 1 else t_shd))

    paint_moss_tuft(c, 19, 10, [
        (1, 3, "lush_green", 6), (0, 5, "lush_green", 5), (0, 4, "lush_green", 4), (2, 4, "lush_green", 3),
    ])
    paint_moss_tuft(c, 21, 13, [(1, 4, "lush_green", 6), (0, 5, "lush_green", 4), (1, 4, "oak_foliage", 2)])
    c.R(23, 10, 2, 2, "maple_crimson", 5)
    c.P(23, 10, "maple_crimson", 6)
    c.R(19, 14, 2, 2, "ginkgo_gold", 4)
    c.P(19, 14, "ginkgo_gold", 5)

    paint_moss_tuft(c, 4, 6, [
        (2, 4, "moss_olive", 5), (0, 6, "oak_foliage", 5), (-1, 6, "oak_foliage", 4),
        (0, 4, "oak_foliage", 3), (0, 3, "oak_foliage", 2),
    ])
    paint_moss_tuft(c, 3, 23, [
        (1, 4, "moss_olive", 4), (0, 6, "oak_foliage", 4), (0, 7, "oak_foliage", 3),
        (1, 7, "oak_foliage", 2), (2, 6, "oak_foliage", 1),
    ])
    paint_moss_tuft(c, 22, 24, [(2, 4, "oak_foliage", 4), (0, 6, "oak_foliage", 3), (0, 6, "oak_foliage", 1)])
    c.save(OUT_DIR / "bd-eco-craft-herb-mortar-rock.png")


def draw_birch_pole(
    c: MaterialCanvas, x0: float, y0: int, x1: float, y1: int,
    *, w: int = 3, shaded: bool = False, seed: int = 0,
) -> None:
    """3/4 cylindrical birch pole with crisp sunlit ridge, warm bark contour, and 2px lenticels."""
    steps = max(1, y1 - y0)
    for dy in range(steps + 1):
        py = y0 + dy
        px = int(round(x0 + (x1 - x0) * (dy / steps)))
        lenticel = ((dy + seed * 3) % 7) in (2, 3) and 2 < dy < steps - 2
        for dx in range(w):
            if shaded:
                t = 0 if (lenticel and dx >= 1) else (2 if dx == 0 else (1 if dx < w - 1 else 0))
            else:
                t = 0 if (lenticel and dx == 1) else (3 if dx == 0 else (6 if dx == 1 else 1))
            c.P(px + dx, py, "birch_cream", t)
    if not shaded:
        tx = int(round(x0))
        c.HL(tx, y0 - 1, w, "birch_cream", 3)
        c.P(tx + 1, y0 - 1, "birch_cream", 5)
        c.P(tx + 1, y0, "red_cedar", 4)


def gen_pelt_drying_frame(ramps: PaletteRamps) -> None:
    """bd-eco-craft-pelt-drying-frame (32x32): 3/4 lashed birch A-frame stretched with warm tan hide."""
    c = MaterialCanvas(32, 32, ramps)
    for sx, sy, sw in ((11, 24, 5), (26, 24, 5), (3, 28, 6), (21, 28, 7)):
        c.foot_shadow(sx, sy, sw, h=2, mat="oak_foliage", t=0)

    draw_birch_pole(c, 8.0, 6, 12.0, 24, w=3, shaded=True, seed=1)
    draw_birch_pole(c, 23.0, 7, 28.0, 24, w=3, shaded=True, seed=2)
    c.HL(11, 16, 16, "birch_cream", 2)
    c.HL(11, 17, 16, "birch_cream", 0)

    for x in range(3, 27):
        y_top, y_bot = (5 if x < 16 else 6), (22 if x < 16 else 23)
        c.P(x, y_top, "birch_cream", 3)
        c.P(x, y_top + 1, "birch_cream", 6 if (x // 3) % 3 != 0 else 1)
        c.P(x, y_top + 2, "birch_cream", 1)
        c.P(x, y_bot, "birch_cream", 4)
        c.P(x, y_bot + 1, "birch_cream", 5 if (x // 4) % 3 != 0 else 1)
        c.P(x, y_bot + 2, "birch_cream", 0)

    cords = [
        (7, 8, 9, 9), (7, 14, 10, 14), (6, 21, 9, 19), (22, 9, 20, 10), (22, 15, 19, 15),
        (22, 21, 20, 19), (12, 7, 12, 9), (17, 8, 17, 9), (11, 22, 12, 20), (18, 22, 17, 20),
    ]
    for x0, y0, x1, y1 in cords:
        c.line(x0, y0, x1, y1, "ginkgo_gold", 2)

    pelt_spans = [
        (8, 12, 17), (9, 9, 20), (10, 9, 20), (11, 10, 19), (12, 11, 18), (13, 11, 18), (14, 10, 19),
        (15, 10, 19), (16, 10, 19), (17, 9, 20), (18, 9, 20), (19, 10, 19), (20, 12, 17), (21, 14, 16),
    ]
    for py, x_l, x_r in pelt_spans:
        for px in range(x_l, x_r + 1):
            if px == x_l:
                c.P(px, py, "birch_cream", 5 if py < 17 else 4)
            elif px == x_r:
                c.P(px, py, "red_cedar", 2 if py < 16 else 1)
            elif py == 9:
                c.P(px, py, "autumn_amber", 5 if px < 15 else 4)
            elif py >= 20:
                c.P(px, py, "red_cedar", 2)
            elif 14 <= px <= 15 and 10 <= py <= 19:
                c.P(px, py, "red_cedar", 4 if px == 14 else 3)
            else:
                c.P(px, py, "autumn_amber", 5 if px + py < 24 else (4 if px < 15 else (3 if py < 17 else 2)))

    c.HL(10, 10, 3, "autumn_amber", 5)
    c.HL(11, 11, 2, "autumn_amber", 5)
    c.HL(10, 18, 2, "autumn_amber", 5)

    draw_birch_pole(c, 6.5, 4, 4.5, 28, w=3, shaded=False, seed=4)
    draw_birch_pole(c, 22.0, 5, 23.5, 28, w=3, shaded=False, seed=7)

    for lx, ly in ((5, 5), (21, 6), (4, 22), (22, 23)):
        c.R(lx, ly, 4, 3, "ginkgo_gold", 3)
        c.HL(lx, ly, 3, "birch_cream", 5)
        c.P(lx + 1, ly + 1, "birch_cream", 4)
        c.HL(lx + 1, ly + 2, 3, "ginkgo_gold", 1)

    c.R(7, 27, 3, 2, "slate_stone", 3)
    c.P(7, 27, "slate_stone", 4)
    paint_moss_tuft(c, 2, 26, [(1, 3, "lush_green", 5), (0, 4, "oak_foliage", 3), (0, 4, "oak_foliage", 1)])
    paint_moss_tuft(c, 25, 26, [(1, 3, "moss_olive", 4), (0, 4, "oak_foliage", 2)])
    c.save(OUT_DIR / "bd-eco-craft-pelt-drying-frame.png")


def gen_hunter_snare_log(ramps: PaletteRamps) -> None:
    """bd-eco-craft-hunter-snare-log (32x32): 3/4 notched marker stake, crimson ribbon & rope-coiled log."""
    c = MaterialCanvas(32, 32, ramps)
    c.foot_shadow(5, 25, 9, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(9, 27, 21, h=2, mat="oak_foliage", t=0)

    draw_timber_post_34(c, 6, 2, 7, 4, 19, bark_mat="oak_bark", cap_mat="birch_cream", seed=5)
    c.HL(6, 7, 3, "ginkgo_gold", 2)
    c.HL(7, 8, 3, "birch_cream", 5)
    c.HL(6, 9, 3, "birch_cream", 4)
    c.HL(7, 15, 2, "birch_cream", 5)
    c.HL(7, 16, 2, "ginkgo_gold", 3)

    c.R(5, 10, 9, 3, "maple_crimson", 4)
    c.HL(5, 10, 7, "maple_crimson", 5)
    c.HL(6, 12, 8, "maple_crimson", 2)
    c.R(5, 10, 2, 2, "maple_crimson", 6)
    paint_moss_tuft(c, 1, 11, [
        (2, 3, "maple_crimson", 6), (0, 5, "maple_crimson", 5), (0, 4, "maple_crimson", 4),
        (1, 4, "maple_crimson", 3), (2, 3, "maple_crimson", 5), (2, 2, "maple_crimson", 2),
    ])

    for x in range(9, 26):
        y_top = int(round(15 + ((x - 9) / 16.0) * 3.0))
        for dy in range(10):
            if x == 9 and dy in (0, 9):
                continue
            tone = (4 if (x // 3) % 3 != 0 else 3) if dy == 0 else (
                (4 if ((x + dy) // 3) % 2 == 0 else 3) if dy <= 2 else (
                    (2 if (x // 3 + dy) % 3 != 0 else 3) if dy <= 5 else (1 if dy <= 7 else 0)
                )
            )
            c.P(x, y_top + dy, "oak_bark", tone)

    for dy in range(-5, 6):
        for dx in range(-3, 4):
            d = (dx / 3.3) ** 2 + (dy / 4.9) ** 2
            if d <= 1.05:
                px, py = 26 + dx, 23 + dy
                if d > 0.76:
                    c.P(px, py, "oak_bark", 2 if dx + dy < 0 else 0)
                elif d < 0.16:
                    c.P(px, py, "red_cedar", 3)
                elif 0.34 < d < 0.52:
                    c.P(px, py, "red_cedar", 5 if dx <= 0 else 4)
                else:
                    c.P(px, py, "birch_cream", 5 if dx + dy <= 0 else 3)

    for rx in (15, 17, 19):
        y_t = int(round(15 + ((rx - 9) / 16.0) * 3.0)) - 1
        for dy in range(11):
            py, wx = y_t + dy, rx + (1 if 2 <= dy <= 8 else 0)
            if dy <= 2:
                c.P(wx, py, "birch_cream", 5)
                c.P(wx + 1, py, "ginkgo_gold", 4)
            elif dy <= 6:
                c.P(wx, py, "birch_cream", 4 if dy % 2 == 0 else 3)
                c.P(wx + 1, py, "ginkgo_gold", 3 if dy % 2 == 0 else 2)
            elif dy <= 8:
                c.P(wx, py, "ginkgo_gold", 2)
                c.P(wx + 1, py, "ginkgo_gold", 1)
            else:
                c.P(wx, py, "ginkgo_gold", 0)

    c.line(12, 17, 15, 18, "birch_cream", 5)
    c.line(12, 18, 15, 19, "ginkgo_gold", 2)

    for dy in range(-2, 3):
        for dx in range(-4, 5):
            d = (dx / 4.2) ** 2 + (dy / 2.2) ** 2
            if 0.42 <= d <= 1.08:
                c.P(8 + dx, 25 + dy, "birch_cream" if dy <= 0 else "ginkgo_gold",
                    (5 if dx <= 0 else 4) if dy <= 0 else (3 if dy == 1 else 1))

    paint_moss_tuft(c, 9, 14, [
        (1, 4, "moss_olive", 5), (0, 6, "oak_foliage", 5), (0, 5, "oak_foliage", 4),
        (1, 4, "oak_foliage", 3), (1, 3, "oak_foliage", 2),
    ])
    paint_moss_tuft(c, 11, 25, [
        (1, 4, "lush_green", 5), (0, 6, "oak_foliage", 4), (0, 7, "oak_foliage", 2), (1, 6, "oak_foliage", 1),
    ])
    paint_moss_tuft(c, 20, 26, [(1, 3, "moss_olive", 4), (0, 5, "oak_foliage", 3), (0, 5, "oak_foliage", 1)])
    c.save(OUT_DIR / "bd-eco-craft-hunter-snare-log.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    gen_rope_fence_ew(ramps)
    gen_herb_mortar_rock(ramps)
    gen_pelt_drying_frame(ramps)
    gen_hunter_snare_log(ramps)


if __name__ == "__main__":
    main()
