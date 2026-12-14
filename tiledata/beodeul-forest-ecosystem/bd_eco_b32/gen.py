#!/usr/bin/env python3
"""beodeul_city forest ecosystem micro-batch bd_eco_b32 (4 waterside sprites).

Craft mode: OPRN v5 + Derek Yu v3.1 (stepped 2-5px clusters, 45-deg top-left
lighting, true 3/4 top planes, material-tinted sel-out with open sunlit crowns,
zero smooth radial blob() rings, zero 1px confetti, zero #000000).
"""
from __future__ import annotations

from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b32/pieces"


def paint_rows(c: MaterialCanvas, y0: int, rows: list[tuple[int, int, str, int]]) -> None:
    """Paint contiguous horizontal scanline spans (y = y0 + idx)."""
    for dy, (x0, x1, mat, tone) in enumerate(rows):
        if x1 >= x0:
            c.HL(x0, y0 + dy, x1 - x0 + 1, mat, tone)


def paint_moss_tuft(c: MaterialCanvas, x0: int, y0: int, w: int, h: int) -> None:
    """Paint an organic corner-nipped 3D moss cushion onto existing stone pixels."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dx in (0, w - 1) and dy in (0, h - 1):
                continue
            px, py = x0 + dx, y0 + dy
            if not c.on(px, py):
                continue
            if (dy == 0 and dx < w - 1) or (dx == 0 and dy < h - 1):
                mt = 5
            elif dy == h - 1:
                mt = 2 if dx >= w // 2 else 3
            elif dx == w - 1:
                mt = 3
            else:
                mt = 4
            c.P(px, py, "moss", mt)


def draw_lilypad(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    notch_dir: tuple[float, float],
    seed: int,
) -> None:
    """Sculpt a flat foreshortened 3/4 lilypad with V-notch and thin 1px lower-right rim."""
    nx_d, ny_d = notch_dir
    pad_pts: set[tuple[int, int]] = set()
    for y in range(cy - ry, cy + ry + 1):
        dy = (y - cy) / max(1.0, float(ry))
        span = int(round(rx * max(0.0, 1.0 - dy * dy * 0.92) ** 0.5))
        if span < 2:
            continue
        for x in range(cx - span, cx + span + 1):
            dx = (x - cx) / max(1.0, float(rx))
            along = dx * nx_d + dy * ny_d
            perp = abs(dx * (-ny_d) + dy * nx_d)
            if along > 0.16 and perp < (along - 0.10) * 0.60:
                continue
            plane_lit = -dx * 0.55 - dy * 0.75
            _, cl_t = tex_cluster(x, y, "foliage", 3, s=seed, scale=3, amt=0.34)
            if plane_lit > 0.32:
                t = 5 if (x + y // 2) % 4 != 0 else 4
            elif plane_lit > -0.14:
                t = max(3, min(4, cl_t + 1))
            elif plane_lit > -0.54:
                t = max(2, min(3, cl_t))
            else:
                t = 2
            if (y == cy - ry and dx <= 0.25) or (x == cx - span and dy <= 0.25):
                t = 5 if dx < -0.05 else 4
            elif (y == cy + ry and dx >= -0.3) or (x == cx + span and dy >= -0.1):
                t = 1
            c.P(x, y, "foliage", t)
            pad_pts.add((x, y))

    c.HL(cx - 1, cy, 2, "foliage", 2)
    if rx >= 6:
        c.HL(cx - 3, cy - 1, 2, "foliage", 4)
        c.HL(cx + 2, cy + 1, 2, "foliage", 2)
    # Strict 1px lower-right contact shadow immediately below pad's bottom edge
    for (x, y) in sorted(pad_pts):
        if x >= cx - rx // 3 and y >= cy and (x, y + 1) not in pad_pts:
            c.P(x, y + 1, "foliage", 0 if x > cx else 1)


def build_lilypads(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-lilypads (32x32, 2x2, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 32, ramps)

    # Organic broken pond-ripple arcs around pads (walkable decal -> no box shadow)
    for x, y, w, t in [
        (4, 11, 5, 1), (5, 12, 4, 2), (19, 14, 7, 1), (21, 15, 5, 2),
        (6, 25, 8, 1), (8, 26, 6, 2), (9, 26, 2, 3),
        (18, 28, 8, 1), (20, 29, 5, 2), (23, 28, 2, 3),
    ]:
        c.HL(x, y, w, "water", t)

    # Staggered Y-depth 3/4 lilypads (back -> mid -> foreground hero -> front-right)
    draw_lilypad(c, 10, 8, 6, 3, notch_dir=(-0.85, -0.45), seed=11)
    draw_lilypad(c, 23, 10, 5, 3, notch_dir=(0.92, -0.20), seed=23)
    draw_lilypad(c, 13, 19, 8, 5, notch_dir=(0.75, 0.55), seed=37)
    draw_lilypad(c, 24, 24, 5, 3, notch_dir=(-0.85, 0.35), seed=51)

    c.HL(3, 8, 2, "water", 2)
    c.HL(4, 7, 2, "water", 3)
    c.HL(26, 22, 3, "water", 2)

    # 3D Multi-petaled Cream Lotus Bud seated on upper-right pocket of hero pad (x=14..20, y=11..18)
    c.HL(15, 18, 5, "foliage", 1)
    c.HL(14, 17, 7, "foliage", 2)
    c.HL(14, 16, 3, "foliage", 4)
    c.HL(18, 16, 2, "foliage", 3)
    c.R(16, 11, 3, 2, "fungi", 3)   # sunlit cream crown (#fff0c0)
    c.R(15, 12, 4, 3, "fungi", 3)   # sunlit main left-center petal
    c.R(14, 13, 2, 3, "fungi", 3)   # outer left sunlit petal
    c.R(18, 12, 2, 3, "fungi", 2)   # warm amber right petal (#dc9f5c)
    c.R(16, 15, 3, 2, "fungi", 2)   # warm amber petal cup
    c.R(19, 14, 2, 2, "bloom", 2)   # cool slate-blue shaded petal (#7a92c0)
    c.HL(15, 15, 2, "fungi", 3)
    return c


def draw_step_stone(
    c: MaterialCanvas,
    x0: int,
    y0: int,
    top_spans: list[tuple[int, int]],
    wall_h: int,
    moss_spots: list[tuple[int, int, int, int]],
    seed: int,
) -> None:
    """Sculpt a walkable 3/4 stepping stone + organic broken water-glint collar."""
    top_h = len(top_spans)
    bot_lx, bot_rx = top_spans[-1]
    # Tight 1-2px curved water collar hugging submerged stone base
    for wy in range(-1, wall_h + 2):
        y = y0 + top_h + wy
        pad = 2 if 0 <= wy <= wall_h else 0
        inset = 2 if wy == wall_h + 1 else 0
        lx = x0 + bot_lx - pad + inset
        rx = x0 + bot_rx + pad - inset
        for x in range(lx, rx + 1):
            t = 2 if (wy == wall_h + 1 or x <= lx + 1 or x >= rx - 1) else 1
            c.P(x, y, "water", t)
    c.HL(x0 + bot_lx - 2, y0 + top_h, 2, "water", 3)  # upstream sun glint

    # Broad walkable 3/4 flat top slab
    for dy, (lx, rx) in enumerate(top_spans):
        y = y0 + dy
        for x in range(x0 + lx, x0 + rx + 1):
            rx_f = (x - (x0 + lx)) / max(1.0, float(rx - lx))
            ry_f = dy / max(1.0, float(top_h - 1))
            _, ct = tex_cluster(x, y, "stone", 3, s=seed, scale=3, amt=0.35)
            t = 4 if (rx_f < 0.42 and ry_f < 0.55) else (2 if (rx_f > 0.76 and ry_f > 0.45) else max(2, min(4, ct)))
            if dy == top_h - 1 and rx_f < 0.68:
                t = 4 if rx_f < 0.40 else 3
            c.P(x, y, "stone", t)

    # Chunky 2-3px front vertical rock thickness wall + dark waterline crease
    for wy in range(wall_h):
        y = y0 + top_h + wy
        inset = 1 if (wy == wall_h - 1 and (bot_rx - bot_lx) >= 6) else 0
        for x in range(x0 + bot_lx + inset, x0 + bot_rx + 1 - inset):
            rx_f = (x - (x0 + bot_lx)) / max(1.0, float(bot_rx - bot_lx))
            t = 2 if (rx_f < 0.25 and wy < wall_h - 1) else (1 if rx_f < 0.68 else 0)
            if wy == wall_h - 1 and rx_f >= 0.45:
                t = 0
            c.P(x, y, "stone", t)
    c.HL(x0 + bot_lx + 2, y0 + top_h + wall_h, max(2, (bot_rx - bot_lx) - 3), "water", 0)

    for mx, my, mw, mh in moss_spots:
        paint_moss_tuft(c, x0 + mx, y0 + my, mw, mh)


def build_step_stones(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-step-stones (32x32, 2x2, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 32, ramps)
    draw_step_stone(
        c, 3, 3,
        [(2, 8), (1, 9), (0, 10), (0, 10), (1, 10), (2, 9)],
        2, [(1, 1, 5, 3), (2, 3, 3, 2)], 14,
    )
    draw_step_stone(
        c, 17, 7,
        [(2, 9), (1, 10), (0, 11), (0, 11), (0, 11), (1, 10), (2, 9)],
        2, [(5, 1, 5, 3), (5, 3, 3, 2)], 29,
    )
    draw_step_stone(
        c, 3, 15,
        [(3, 11), (1, 13), (0, 14), (0, 14), (0, 14), (0, 13), (1, 12), (3, 11)],
        3, [(1, 2, 5, 3), (2, 4, 3, 2), (9, 1, 4, 3)], 43,
    )
    c.HL(9, 19, 3, "stone", 2)
    c.HL(10, 20, 3, "stone", 1)
    c.HL(8, 27, 3, "water", 3)
    draw_step_stone(
        c, 20, 20,
        [(2, 7), (1, 8), (0, 9), (0, 9), (1, 9), (2, 8)],
        2, [(1, 1, 4, 3), (5, 3, 3, 2)], 61,
    )
    return c


def paint_blade(c: MaterialCanvas, rows: list[tuple[int, int, int]], lit_y: int) -> None:
    """Paint a chunky 2-3px wide sedge blade (lit top-left edge, shaded bottom-right edge)."""
    for x0, x1, y in rows:
        c.P(x0, y, "foliage", 5 if y <= lit_y else 4)
        for xm in range(x0 + 1, x1):
            c.P(xm, y, "foliage", 4 if y <= lit_y + 2 else 3)
        c.P(x1, y, "foliage", 2 if y <= lit_y + 4 else 1)


def build_reed_tuft(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-reed-tuft (16x32, 1x2, formClass=A, decal=False)."""
    c = MaterialCanvas(16, 32, ramps)

    # 1) Grounded 3/4 shallow waterside ripple collar (y=27..30)
    paint_rows(c, 27, [
        (3, 12, "water", 1),
        (1, 14, "water", 2),
        (2, 13, "water", 1),
        (4, 11, "water", 2),
    ])
    c.HL(2, 27, 2, "water", 3)
    c.HL(5, 29, 6, "water", 0)

    # 2) 3/4 mossy root tussock mound (y=24..28)
    paint_rows(c, 24, [
        (5, 10, "moss", 4),
        (4, 11, "moss", 3),
        (3, 12, "moss", 2),
        (4, 11, "bark", 1),
        (5, 10, "bark", 0),
    ])
    c.R(4, 24, 3, 2, "moss", 5)
    c.R(6, 26, 3, 2, "bark", 2)

    # 3) Back-center tall culm + 3x6 cattail seed spike (x=6..8, y=3..24)
    for y in range(10, 25):
        c.P(7, y, "foliage", 4)
        c.P(8, y, "foliage", 2)
    c.R(7, 3, 2, 2, "foliage", 5)
    for y in range(5, 11):
        c.P(6, y, "fungi", 3 if y <= 6 else 2)
        c.P(7, y, "bark", 3 if y <= 7 else 2)
        c.P(8, y, "bark", 1 if y < 9 else 0)

    # 4) Back-right secondary culm + staggered smaller seed spike (x=10..11, y=9..24)
    for y in range(13, 25):
        c.P(10, y, "foliage", 3)
        c.P(11, y, "foliage", 1)
    for y in range(9, 13):
        c.P(10, y, "fungi", 3 if y == 9 else 2)
        c.P(11, y, "bark", 2 if y <= 10 else 1)

    # 5) Layered chunky 2-3px sedge blades (clean V-separation at tips, zero holes)
    paint_blade(c, [
        (3, 4, 8), (3, 5, 9), (4, 6, 10), (4, 6, 11), (4, 6, 12),
        (5, 7, 13), (5, 7, 14), (5, 7, 15), (5, 7, 16),
        (6, 8, 17), (6, 8, 18), (6, 8, 19), (6, 8, 20),
    ], lit_y=13)
    paint_blade(c, [
        (1, 2, 15), (1, 3, 16), (2, 4, 17), (3, 5, 18),
        (3, 6, 19), (4, 6, 20), (4, 7, 21), (5, 7, 22), (5, 7, 23), (5, 7, 24),
    ], lit_y=17)
    paint_blade(c, [
        (13, 14, 15), (12, 14, 16), (11, 13, 17), (11, 13, 18),
        (10, 12, 19), (10, 12, 20), (9, 11, 21), (9, 11, 22), (9, 11, 23), (9, 11, 24),
    ], lit_y=16)

    # 6) Foreground shorter overlapping center shoot
    c.P(6, 17, "foliage", 1)
    paint_blade(c, [
        (7, 9, 17), (7, 9, 18), (6, 9, 19), (6, 9, 20),
        (6, 9, 21), (6, 9, 22), (6, 9, 23), (6, 9, 24), (6, 9, 25),
    ], lit_y=20)
    return c


def build_moss_stone(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-moss-stone (32x16, 2x1, formClass=B, decal=False)."""
    c = MaterialCanvas(32, 16, ramps)

    # 1) Half-submerged 3/4 spring-water ripple apron (y=9..15, x=1..30)
    paint_rows(c, 9, [
        (3, 28, "water", 1), (2, 29, "water", 1), (1, 30, "water", 2),
        (1, 30, "water", 1), (2, 29, "water", 1), (3, 28, "water", 2), (5, 26, "water", 1),
    ])
    for x, y, w, t in [
        (2, 10, 4, 2), (3, 10, 2, 3), (26, 11, 4, 2),
        (5, 14, 6, 2), (7, 14, 3, 3), (17, 14, 9, 2), (20, 14, 2, 3),
    ]:
        c.HL(x, y, w, "water", t)

    # 2) Main left-center 3/4 boulder mass (top plane y=1..6, front/right wall y=7..12)
    for dy, (lx, rx) in enumerate([(8, 17), (6, 19), (5, 20), (4, 21), (4, 21), (5, 20)]):
        y = 1 + dy
        for x in range(lx, rx + 1):
            _, ct = tex_cluster(x, y, "stone", 3, s=19, scale=3, amt=0.30)
            t = 4 if (x <= 11 and dy <= 3) else (2 if x >= 18 else max(2, min(4, ct)))
            if dy == 5 and x <= 16:
                t = 4 if x <= 11 else 3
            c.P(x, y, "stone", t)

    for dy, (lx, rx) in enumerate([(4, 21), (4, 21), (4, 21), (5, 20), (5, 20), (6, 19)]):
        y = 7 + dy
        for x in range(lx, rx + 1):
            t = (3 if (x <= 6 and dy <= 1) else 2) if (x <= 8 and dy <= 3) else ((2 if dy <= 1 else 1) if x <= 15 else (1 if dy <= 1 else 0))
            if (x - dy == 12 and dy >= 1) or dy == 5:
                t = max(0, t - 1)
            c.P(x, y, "stone", t)

    # Organic corner-nipped 3D moss cushions crowning main boulder
    paint_moss_tuft(c, 6, 1, 6, 3)
    paint_moss_tuft(c, 10, 1, 7, 4)
    paint_moss_tuft(c, 5, 3, 7, 4)
    c.HL(6, 7, 5, "stone", 1)

    # 3) Secondary foreground-right overlapping wet boulder lobe (x=18..28, y=5..12)
    c.VL(18, 6, 6, "stone", 0)
    for dy, (lx, rx) in enumerate([(20, 26), (19, 27), (19, 28), (19, 28)]):
        y = 5 + dy
        for x in range(lx, rx + 1):
            t = 4 if (x <= 23 and dy <= 2) else (3 if x <= 26 else 2)
            if dy == 3 and x <= 25:
                t = 4 if x <= 22 else 3
            c.P(x, y, "stone", t)
    for dy, (lx, rx) in enumerate([(19, 28), (19, 28), (19, 28), (20, 27)]):
        y = 9 + dy
        for x in range(lx, rx + 1):
            c.P(x, y, "stone", 2 if (x <= 21 and dy <= 1) else (1 if x <= 25 and dy <= 2 else 0))
    paint_moss_tuft(c, 21, 5, 5, 3)

    # 4) Crisp dark-teal submerged waterline crease & lapping wave glint
    c.HL(6, 13, 13, "water", 0)
    c.HL(20, 13, 8, "water", 0)
    c.HL(11, 13, 4, "water", 2)
    c.HL(12, 13, 2, "water", 3)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-water-lilypads.png": build_lilypads,
        "bd-eco-water-step-stones.png": build_step_stones,
        "bd-eco-water-reed-tuft.png": build_reed_tuft,
        "bd-eco-water-moss-stone.png": build_moss_stone,
    }
    for filename, builder in targets.items():
        canvas = builder(ramps)
        out_path = canvas.save(OUT_DIR / filename)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
