#!/usr/bin/env python3
"""Worker A12 — snow-north Mead Hall & Alpine Tavern Interiors (18 pieces).

Authentic 16px-grid 3/4 top-down Nordic Mead Hall & Snow-Keep Tavern interior sprites
strictly locked to `fable-city.json` (palette_violations=0, alpha_violations=0, pure_black=0).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import TRANSPARENT, Canvas, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Shared micro-helpers for crisp 3/4 wood grain, fur tufts, flames & stonework
# ---------------------------------------------------------------------------

def draw_wood_plank_h(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "wood",
    hi_i: int = 5,
    mid_i: int = 4,
    sh_i: int = 2,
    seam_i: int = 1,
    seed: int = 3,
) -> None:
    """Horizontal wood plank with top-left bevel, subtle grain streaks & bottom seam."""
    h = y1 - y0
    if h <= 0 or x1 <= x0:
        return
    for y in range(y0, y1):
        ry = y - y0
        for x in range(x0, x1):
            if ry == 0:
                col = c(ramp, hi_i if ((x + seed) % 7 != 0) else mid_i)
            elif ry == h - 1:
                col = c(ramp, seam_i)
            elif ry == h - 2 and h >= 4:
                col = c(ramp, sh_i)
            else:
                v = mid_i
                if ((x * 3 + ry * 11 + seed) % 13) == 0:
                    v = max(seam_i, mid_i - 1)
                elif ((x * 5 + ry * 7 + seed) % 17) == 0:
                    v = hi_i
                col = c(ramp, v)
            cv.px(x, y, col)


def draw_flame(cv: Canvas, cx: int, base_y: int, height: int = 6, width: int = 3) -> None:
    """Crisp pixel-art candle/torch/hearth flame tongue (top-down warm core)."""
    for dy in range(height):
        y = base_y - dy
        t = dy / max(1, height - 1)
        hw = max(0, int(round((width * 0.5) * (1.0 - t * 0.72))))
        for dx in range(-hw, hw + 1):
            dist = abs(dx)
            if dy == 0 and dist == 0:
                col = c("cream", 6)
            elif t < 0.35 and dist == 0:
                col = c("yellow", 5)
            elif t < 0.65 and dist <= max(0, hw - 1):
                col = c("yellow", 4)
            elif t < 0.80:
                col = c("orange", 4 if dist == 0 else 3)
            else:
                col = c("red", 3)
            cv.px(cx + dx, y, col)


def draw_fur_patch(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    ramp: str = "pavement",
    base_i: int = 3,
    hi_i: int = 6,
    sh_i: int = 1,
    seed: int = 5,
) -> None:
    """Shaggy layered fur pelt with directional ragged fringe tufts (no smooth ellipse)."""
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / max(1.0, float(rx))
            ny = (y - cy) / max(1.0, float(ry))
            jag = (((x * 7 + y * 13 + seed) % 5) - 2) * 0.08
            d2 = nx * nx + ny * ny + jag
            if d2 <= 1.02:
                if d2 > 0.78:
                    col = c(ramp, sh_i if ny > 0.15 else base_i - 1)
                elif nx + ny < -0.35:
                    col = c(ramp, hi_i if ((x + y + seed) % 3 != 0) else hi_i - 1)
                elif nx + ny < 0.25:
                    col = c(ramp, base_i + 1 if ((x * 3 + y) % 4 != 0) else base_i)
                else:
                    col = c(ramp, base_i if ((x + y * 2) % 3 != 0) else max(0, base_i - 1))
                cv.px(x, y, col)


def line_px(cv: Canvas, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    """Bresenham integer pixel line."""
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        cv.px(x, y, col)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


# ---------------------------------------------------------------------------
# 1. sn-f18-in-carved-log-wall (4x3 = 64x48, structure)
# ---------------------------------------------------------------------------

def build_carved_log_wall() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    # Top wall thickness cap (3/4 top-down cut view of heavy log wall: y=0..10)
    cv.rect(0, 0, 64, 11, c("darkwood", 3))
    cv.hline(0, 64, 0, c("darkwood", 0))
    cv.hline(0, 64, 1, c("wood", 5))
    cv.hline(0, 64, 2, c("wood", 4))
    for y in range(3, 9):
        for x in range(64):
            v = 3 if ((x * 5 + y * 3) % 7 != 0) else 4
            cv.px(x, y, c("darkwood", v))
    cv.hline(0, 64, 9, c("cedar", 4))
    cv.hline(0, 64, 10, c("darkwood", 1))

    # Carved Nordic knotwork frieze band (y=11..17)
    cv.rect(0, 11, 64, 18, c("darkwood", 2))
    cv.hline(0, 64, 11, c("cedar", 5))
    cv.hline(0, 64, 17, c("darkwood", 0))
    # Repeating 8px figure-8 Viking knotwork weave across frieze
    for x in range(0, 64, 8):
        # Upper & lower wave strands in warm cedar + brass highlight
        cv.px(x + 1, 12, c("cedar", 5))
        cv.px(x + 2, 12, c("yellow", 3))
        cv.px(x + 3, 13, c("cedar", 4))
        cv.px(x + 4, 14, c("cedar", 5))
        cv.px(x + 5, 15, c("yellow", 3))
        cv.px(x + 6, 15, c("cedar", 4))
        # Crossing counter-strand
        cv.px(x + 1, 15, c("cedar", 3))
        cv.px(x + 2, 15, c("cedar", 4))
        cv.px(x + 3, 14, c("yellow", 4))
        cv.px(x + 4, 13, c("cedar", 3))
        cv.px(x + 5, 12, c("cedar", 5))
        cv.px(x + 6, 12, c("cedar", 4))
        # Deep carved pockets
        cv.px(x + 0, 13, c("darkwood", 0))
        cv.px(x + 7, 14, c("darkwood", 0))

    # 4 stacked cylindrical pine logs (y=18..41, each 6px tall)
    for idx in range(4):
        ly = 18 + idx * 6
        for x in range(64):
            grain = (x * 3 + idx * 11) % 19
            cv.px(x, ly + 0, c("cedar", 4 if grain != 0 else 5))
            cv.px(x, ly + 1, c("wood", 5 if grain % 5 != 0 else 6))
            cv.px(x, ly + 2, c("wood", 4 if grain != 3 else 3))
            cv.px(x, ly + 3, c("wood", 3 if grain != 7 else 4))
            cv.px(x, ly + 4, c("wood", 2))
            cv.px(x, ly + 5, c("darkwood", 1))
        # Wood knots on alternating logs
        kx = 19 + (idx * 17) % 28
        cv.px(kx, ly + 2, c("darkwood", 2))
        cv.px(kx + 1, ly + 2, c("cedar", 3))
        cv.px(kx, ly + 3, c("darkwood", 1))

    # Interlocking saddle-notched cross-log ends (lafteverk) near left & right pilasters
    for px0 in (2, 56):
        # Top cap projection of vertical stave/notch column
        cv.rect(px0, 0, px0 + 6, 11, c("wood", 4))
        cv.hline(px0, px0 + 6, 0, c("darkwood", 0))
        cv.hline(px0 + 1, px0 + 5, 1, c("cedar", 5))
        cv.vline(px0, 1, 45, c("darkwood", 1))
        cv.vline(px0 + 5, 1, 45, c("darkwood", 0))
        # Round notched cross-log end-grain medallions for each log course
        for idx in range(4):
            ly = 18 + idx * 6
            cv.rect(px0 + 1, ly, px0 + 5, ly + 5, c("cedar", 4))
            cv.px(px0 + 1, ly, c("wood", 2))
            cv.px(px0 + 4, ly, c("wood", 2))
            cv.px(px0 + 1, ly + 4, c("darkwood", 1))
            cv.px(px0 + 4, ly + 4, c("darkwood", 1))
            # Growth ring heartwood
            cv.rect(px0 + 2, ly + 1, px0 + 4, ly + 4, c("cedar", 5))
            cv.px(px0 + 2, ly + 2, c("wood", 3))
            cv.hline(px0, px0 + 6, ly + 5, c("darkwood", 0))

    # Stone & heavy oak sill dado at wall foot (y=42..46) + contact shadow (y=47)
    cv.hline(0, 64, 42, c("darkwood", 4))
    for x in range(64):
        mortar = (x % 16) == 0
        cv.px(x, 43, c("stone", 1 if mortar else 4))
        cv.px(x, 44, c("stone", 1 if mortar else 3))
        cv.px(x, 45, c("stone", 1 if mortar else 2))
        cv.px(x, 46, c("stone", 0))
    cv.hline(0, 64, 47, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 2. sn-f18-in-frost-stone-wall (4x3 = 64x48, structure)
# ---------------------------------------------------------------------------

def build_frost_stone_wall() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    # Top granite wall thickness slab (3/4 top-down: y=0..10)
    cv.rect(0, 0, 64, 11, c("kawara", 3))
    cv.hline(0, 64, 0, c("kawara", 0))
    cv.hline(0, 64, 1, c("kawara", 6))
    for y in range(2, 9):
        for x in range(64):
            joint = ((x + (y // 4) * 8) % 16) == 0
            if joint:
                cv.px(x, y, c("kawara", 2))
            else:
                v = 4 if ((x + y) % 5 != 0) else 5
                cv.px(x, y, c("kawara", v))
    cv.hline(0, 64, 9, c("stone", 5))
    cv.hline(0, 64, 10, c("kawara", 1))

    # Moulded stone cornice with Nordic chevron dentils (y=11..14)
    cv.hline(0, 64, 11, c("coolwhite", 3))
    for x in range(64):
        dent = (x % 4) < 2
        cv.px(x, 12, c("kawara", 5 if dent else 2))
        cv.px(x, 13, c("kawara", 3 if dent else 1))
    cv.hline(0, 64, 14, c("kawara", 0))

    # Dressed frost-granite block courses (y=15..42)
    row_h = 7
    bw = 16
    for y in range(15, 43):
        ry = (y - 15) % row_h
        r_idx = (y - 15) // row_h
        off = (bw // 2) if (r_idx % 2 == 1) else 0
        for x in range(64):
            bx = (x + off) % bw
            b_idx = (x + off) // bw
            use_stone = ((b_idx + r_idx) % 3 == 0)
            ramp = "stone" if use_stone else "kawara"
            if ry == row_h - 1 or bx == 0:
                cv.px(x, y, c("kawara", 1))
            elif ry == 0:
                # Subtle frost edge highlight on upper blocks
                if r_idx == 0 and bx in (2, 3, 4):
                    cv.px(x, y, c("coolwhite", 4))
                else:
                    cv.px(x, y, c(ramp, 5))
            elif bx == 1:
                cv.px(x, y, c(ramp, 5 if ry < 4 else 4))
            elif ry == row_h - 2 or bx == bw - 1:
                cv.px(x, y, c(ramp, 2))
            else:
                tex = ((x * 7 + y * 5) % 11)
                v = 4 if tex in (0, 3) else (2 if tex == 9 else 3)
                cv.px(x, y, c(ramp, v))

    # Warm torchlight glow halo on center granite blocks around x=32, y=22
    for y in range(15, 36):
        for x in range(21, 43):
            d = math.hypot(x - 32, y - 21)
            if d < 9.5 and cv.get(x, y) != c("kawara", 1):
                if d < 5.5:
                    cv.px(x, y, c("cream", 3 if d > 3.5 else 4))
                else:
                    cv.px(x, y, c("stone", 4))

    # Two heavy dark-oak timber pilasters with iron bands (x=5..11 and x=52..58)
    for px0 in (5, 52):
        # Top cap projecting forward slightly
        cv.rect(px0, 0, px0 + 7, 11, c("darkwood", 4))
        cv.hline(px0, px0 + 7, 0, c("darkwood", 0))
        cv.hline(px0 + 1, px0 + 6, 1, c("wood", 5))
        cv.vline(px0, 1, 45, c("darkwood", 0))
        cv.vline(px0 + 6, 1, 45, c("darkwood", 0))
        for y in range(11, 45):
            cv.px(px0 + 1, y, c("wood", 4))
            cv.px(px0 + 2, y, c("wood", 3))
            cv.px(px0 + 3, y, c("darkwood", 3))
            cv.px(px0 + 4, y, c("darkwood", 2))
            cv.px(px0 + 5, y, c("darkwood", 1))
        # Wrought-iron clamping bands + steel rivets
        for by in (15, 28, 40):
            cv.rect(px0, by, px0 + 7, by + 2, c("kuro", 2))
            cv.hline(px0 + 1, px0 + 6, by, c("steel", 4))
            cv.px(px0 + 2, by, c("steel", 6))
            cv.px(px0 + 4, by, c("steel", 5))

    # Center wrought-iron torch ring & wall sconce (x=28..36, y=16..35)
    # Iron backplate
    cv.rect(30, 22, 35, 33, c("kuro", 1))
    cv.vline(31, 23, 32, c("kuro", 4))
    cv.px(32, 23, c("steel", 5))
    cv.px(32, 31, c("steel", 4))
    # Hanging circular iron ring (r=4 around 32, 31)
    ring_pts = [
        (30, 29), (34, 29),
        (29, 30), (35, 30),
        (29, 31), (35, 31),
        (29, 32), (35, 32),
        (30, 33), (34, 33),
        (31, 34), (32, 34), (33, 34),
    ]
    for rx, ry in ring_pts:
        cv.px(rx, ry, c("steel", 4 if rx <= 32 and ry <= 31 else 2))
    # Resinous pine torch + blazing flame
    cv.rect(31, 21, 34, 29, c("wood", 3))
    cv.vline(31, 21, 28, c("cedar", 4))
    cv.rect(30, 20, 35, 22, c("kuro", 3))
    draw_flame(cv, 32, 19, height=6, width=5)

    # Frosted granite plinth base (y=43..46) + contact shadow (y=47)
    cv.hline(0, 64, 43, c("kawara", 5))
    cv.rect(0, 44, 64, 46, c("kawara", 3))
    cv.hline(0, 64, 46, c("kawara", 1))
    cv.hline(0, 64, 47, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 3. sn-f18-in-jarl-wolf-throne (3x3 = 48x48, tall_furniture)
# ---------------------------------------------------------------------------

def build_jarl_wolf_throne() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Stepped oak dais platform at bottom (x=4..44, y=37..45)
    cv.outline_box(4, 38, 44, 45, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 4), sh=c("darkwood", 1))
    # Brass corner bosses on dais
    for bx in (6, 40):
        cv.rect(bx, 40, bx + 2, 42, c("yellow", 4))
        cv.px(bx, 40, c("yellow", 5))

    # Recessed high-seat backrest between high pillars (x=13..35, y=6..26)
    cv.outline_box(13, 7, 35, 26, c("darkwood", 2), c("darkwood", 0), hi=c("wood", 4))
    # Gabled crest top (y=4..7)
    cv.rect(16, 5, 32, 8, c("darkwood", 3))
    cv.hline(16, 32, 4, c("darkwood", 0))
    cv.hline(17, 31, 5, c("wood", 5))
    cv.rect(20, 3, 28, 5, c("wood", 4))
    cv.hline(20, 28, 2, c("darkwood", 0))
    # Brass sun-wheel medallion at top crest
    cv.rect(22, 5, 26, 9, c("yellow", 3))
    cv.px(23, 6, c("yellow", 5))
    cv.px(24, 6, c("yellow", 4))
    cv.px(23, 7, c("yellow", 4))

    # Twin tall Ondvegi high-seat pillars (x=8..13 and x=35..40, y=3..41)
    for px0, side in ((8, -1), (35, 1)):
        cv.outline_box(px0, 9, px0 + 5, 41, c("darkwood", 3), c("darkwood", 0))
        cv.vline(px0 + 1, 10, 40, c("wood", 4))
        cv.vline(px0 + 2, 10, 40, c("wood", 3))
        # Brass rings along pillar
        for ry in (13, 21, 34):
            cv.hline(px0, px0 + 5, ry, c("yellow", 4))
            cv.hline(px0, px0 + 5, ry + 1, c("yellow", 2))
        # Carved outward-facing Dragon/Fenrir head finial at top (y=2..9)
        hx = px0 - 2 if side < 0 else px0 + 1
        cv.rect(hx, 3, hx + 6, 9, c("wood", 4))
        cv.hline(hx, hx + 6, 2, c("darkwood", 0))
        cv.hline(hx + 1, hx + 5, 3, c("cedar", 5))
        # Snout & jaw jutting outward
        sx = hx - 2 if side < 0 else hx + 5
        cv.rect(sx, 5, sx + 3, 8, c("wood", 3))
        cv.px(sx + (1 if side < 0 else 1), 5, c("cedar", 5))
        cv.px(sx + (0 if side < 0 else 2), 8, c("darkwood", 0))
        # Gleaming brass dragon eye & ear horn
        ey_x = hx + (2 if side < 0 else 3)
        cv.px(ey_x, 5, c("yellow", 5))
        er_x = hx + (4 if side < 0 else 1)
        cv.px(er_x, 1, c("cedar", 4))
        cv.px(er_x, 2, c("wood", 5))

    # 3/4 Top-down throne seat plane (x=12..36, y=24..34 — deep visible seat!)
    cv.outline_box(12, 24, 36, 35, c("wood", 3), c("darkwood", 0), hi=c("wood", 5))
    # Throne front apron under seat (x=13..35, y=34..41)
    cv.outline_box(13, 34, 35, 41, c("darkwood", 2), c("darkwood", 0))
    for rx in range(16, 33, 4):
        cv.rect(rx, 36, rx + 2, 39, c("yellow", 3))
        cv.px(rx, 36, c("yellow", 5))

    # Shaggy Grey-and-White Winter Wolf Pelt draped from backrest across seat!
    # Wolf head cresting backrest (x=20..28, y=9..16)
    draw_fur_patch(cv, 24, 18, 8, 8, ramp="pavement", base_i=3, hi_i=6, sh_i=1, seed=11)
    draw_fur_patch(cv, 24, 28, 9, 5, ramp="pavement", base_i=4, hi_i=6, sh_i=1, seed=19)
    # White arctic underfur & chest ruff highlights
    draw_fur_patch(cv, 24, 20, 5, 5, ramp="white", base_i=4, hi_i=6, sh_i=2, seed=7)
    draw_fur_patch(cv, 24, 28, 6, 3, ramp="white", base_i=4, hi_i=6, sh_i=2, seed=23)
    # Wolf head details at top of pelt (ears, brow, snout, closed eyes)
    cv.rect(21, 9, 27, 14, c("pavement", 4))
    cv.px(20, 8, c("pavement", 2))
    cv.px(21, 8, c("white", 5))
    cv.px(27, 8, c("pavement", 2))
    cv.px(26, 8, c("white", 5))
    cv.px(22, 11, c("kuro", 0))
    cv.px(25, 11, c("kuro", 0))
    cv.rect(23, 12, 25, 15, c("white", 5))
    cv.px(23, 14, c("kuro", 1))
    cv.px(24, 14, c("kuro", 0))
    # Cascading wolf paws & bushy tail hanging over front edge of seat (y=32..38)
    cv.rect(16, 32, 19, 37, c("pavement", 3))
    cv.px(17, 33, c("white", 5))
    cv.rect(29, 32, 32, 37, c("pavement", 3))
    cv.px(30, 33, c("white", 4))
    cv.rect(22, 33, 26, 39, c("pavement", 4))
    cv.rect(23, 35, 25, 39, c("white", 6))

    # Projecting carved dragon-armrests (3/4 top flat plane + carved front snout)
    for ax0 in (6, 36):
        # Top flat armrest surface (y=22..29)
        cv.outline_box(ax0, 22, ax0 + 6, 30, c("wood", 4), c("darkwood", 0), hi=c("cedar", 5))
        cv.rect(ax0 + 2, 24, ax0 + 4, 28, c("yellow", 3))
        # Front vertical support + brass dragon-snout terminal (y=29..39)
        cv.outline_box(ax0, 29, ax0 + 6, 39, c("darkwood", 3), c("darkwood", 0))
        cv.rect(ax0 + 1, 29, ax0 + 5, 33, c("wood", 4))
        cv.px(ax0 + 2, 30, c("yellow", 5))
        cv.px(ax0 + 3, 30, c("yellow", 4))

    # Ground contact shadow
    cv.drop_shadow(5, 45, 45, 47, c("asphalt", 0))
    cv.drop_shadow(44, 40, 46, 46, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 4. sn-f18-in-longhouse-firepit (4x3 = 64x48, low_furniture)
# ---------------------------------------------------------------------------

def build_longhouse_firepit() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # Outer rectangular curbed stone hearth (x=4..60, y=12..44)
    # Fill sunken ash pit first
    cv.rect(9, 16, 55, 37, c("pavement", 1))

    # Back stone curb (3/4 top face: x=4..60, y=11..17)
    for x in range(4, 60):
        joint = (x % 9) == 0
        for y in range(11, 17):
            if y == 11 or x in (4, 59):
                cv.px(x, y, c("stone", 0))
            elif joint:
                cv.px(x, y, c("stone", 1))
            elif y == 12:
                cv.px(x, y, c("stone", 6 if (x % 5 != 0) else 5))
            elif y == 16:
                # Warm fire-lit inner curb edge
                cv.px(x, y, c("orange", 2) if 14 <= x <= 49 else c("stone", 2))
            else:
                cv.px(x, y, c("stone", 4 if ((x + y) % 4 != 0) else 3))

    # Left & right stone curbs (x=4..10 and x=54..60, y=16..39)
    for sx0 in (4, 54):
        for y in range(16, 39):
            joint = (y % 7) == 0
            for x in range(sx0, sx0 + 6):
                if x in (4, 59):
                    cv.px(x, y, c("stone", 0))
                elif joint:
                    cv.px(x, y, c("stone", 1))
                elif x == sx0 + 1:
                    cv.px(x, y, c("stone", 5))
                elif (sx0 == 4 and x == 9) or (sx0 == 54 and x == 54):
                    cv.px(x, y, c("stone", 2))
                else:
                    cv.px(x, y, c("stone", 4 if (y % 3 != 0) else 3))

    # Glowing ember bed & ash inside hearth (x=10..54, y=17..35)
    for y in range(17, 35):
        for x in range(10, 54):
            d = math.hypot((x - 32) * 0.65, (y - 26) * 1.1)
            n = (x * 7 + y * 13) % 7
            if d < 7.0:
                col = c("yellow", 4) if n == 0 else c("orange", 4 if n < 4 else 3)
            elif d < 11.5:
                col = c("red", 3 if n < 4 else 2)
            elif d < 15.0:
                col = c("red", 1 if n < 3 else 0)
            else:
                col = c("pavement", 2 if n == 0 else 1)
            cv.px(x, y, col)

    # Split seasoned logs arranged crisscross over glowing coals
    logs = [
        (14, 29, 28, 22),
        (22, 31, 39, 21),
        (34, 30, 49, 23),
        (17, 22, 33, 30),
        (31, 21, 46, 31),
    ]
    for lx0, ly0, lx1, ly1 in logs:
        line_px(cv, lx0, ly0, lx1, ly1, c("darkwood", 1))
        line_px(cv, lx0, ly0 - 1, lx1, ly1 - 1, c("wood", 3))
        line_px(cv, lx0, ly0 + 1, lx1, ly1 + 1, c("red", 2))
        # Split cedar end-grain
        cv.rect(lx0 - 1, ly0 - 1, lx0 + 1, ly0 + 1, c("cedar", 4))

    # Blazing flames dancing across the split logs
    flame_specs = [
        (19, 25, 8, 5),
        (25, 26, 11, 7),
        (32, 27, 14, 9),
        (38, 26, 11, 7),
        (44, 25, 8, 5),
        (29, 29, 7, 5),
        (36, 29, 7, 5),
    ]
    for fx, fy, fh, fw in flame_specs:
        draw_flame(cv, fx, fy, height=fh, width=fw)

    # Front stone curb: 3/4 top surface (y=34..38) + vertical front face (y=39..44)
    for x in range(4, 60):
        joint = ((x + 4) % 10) == 0
        # Top face of front curb
        for y in range(34, 39):
            if x in (4, 59):
                cv.px(x, y, c("stone", 0))
            elif y == 34:
                cv.px(x, y, c("orange", 3) if (18 <= x <= 45 and not joint) else c("stone", 5))
            elif joint:
                cv.px(x, y, c("stone", 1))
            elif y == 35:
                cv.px(x, y, c("stone", 6 if (x % 4 != 0) else 5))
            else:
                cv.px(x, y, c("stone", 4))
        # Vertical stone front face (y=39..44)
        for y in range(39, 45):
            if y == 44 or x in (4, 59):
                cv.px(x, y, c("stone", 0))
            elif joint:
                cv.px(x, y, c("stone", 1))
            elif y == 39:
                cv.px(x, y, c("stone", 3))
            else:
                cv.px(x, y, c("stone", 2 if y < 42 else 1))

    # Wrought-iron Y-forked spit frame posts (left x=10, right x=53) + horizontal iron spit bar
    for px in (10, 53):
        cv.vline(px, 8, 36, c("kuro", 0))
        cv.vline(px + 1, 8, 36, c("steel", 4))
        # Y-fork cradle at top (y=5..9)
        cv.px(px - 1, 6, c("kuro", 1))
        cv.px(px - 1, 7, c("steel", 4))
        cv.px(px + 2, 6, c("kuro", 1))
        cv.px(px + 2, 7, c("steel", 3))
        # Iron collar at base on stone curb
        cv.rect(px - 1, 35, px + 3, 37, c("kuro", 2))
    # Horizontal wrought-iron spit bar across firepit (y=7..8) + hand-crank on right
    cv.hline(9, 58, 7, c("steel", 5))
    cv.hline(9, 58, 8, c("kuro", 1))
    cv.vline(58, 7, 12, c("kuro", 1))
    cv.rect(58, 11, 61, 13, c("wood", 4))
    # Sizzling glazed roast venison haunch skewered on center of spit (x=27..37, y=5..11)
    cv.ellipse_fill(32, 8, 5, 3, c("cha", 3))
    cv.ellipse_fill(31, 7, 4, 2, c("orange", 3))
    cv.rect(29, 6, 33, 8, c("orange", 4))
    cv.px(30, 6, c("yellow", 4))

    # Ground contact shadow
    cv.drop_shadow(5, 45, 61, 47, c("asphalt", 0))
    cv.drop_shadow(60, 14, 62, 46, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 5. sn-f18-in-viking-feast-table (5x3 = 80x48, low_furniture)
# ---------------------------------------------------------------------------

def build_viking_feast_table() -> Canvas:
    cv = Canvas(5, 3)  # 80x48

    # Back bench visible behind tabletop (x=8..72, y=4..11)
    cv.outline_box(8, 4, 72, 11, c("wood", 4), c("darkwood", 0), hi=c("cedar", 5))
    # Two fur seat pelts on back bench
    draw_fur_patch(cv, 22, 7, 6, 2, ramp="pavement", base_i=4, hi_i=6, sh_i=2, seed=3)
    draw_fur_patch(cv, 56, 7, 6, 2, ramp="cha", base_i=4, hi_i=6, sh_i=2, seed=9)

    # Heavy oak trestle tabletop (3/4 top face: x=3..77, y=10..29 — 19px deep!)
    cv.outline_box(3, 10, 77, 29, c("floorwood", 3), c("darkwood", 0))
    # 4 thick oak planks with grain
    for p_idx in range(4):
        py = 11 + p_idx * 4
        ph = 4 if p_idx < 3 else 5
        draw_wood_plank_h(
            cv, 4, py, 76, py + ph,
            ramp="floorwood", hi_i=5 if p_idx == 0 else 4, mid_i=3, sh_i=2, seam_i=1, seed=p_idx * 7 + 2
        )
    # Iron corner brackets + brass studs on tabletop
    for cx0 in (4, 72):
        for cy0 in (11, 25):
            cv.rect(cx0, cy0, cx0 + 4, cy0 + 3, c("kuro", 2))
            cv.px(cx0 + 1, cy0 + 1, c("yellow", 4))

    # Table front thickness edge & apron (x=3..77, y=29..34) + heavy trestle legs
    cv.outline_box(3, 29, 77, 33, c("wood", 2), c("darkwood", 0), hi=c("wood", 4))
    for lx in (9, 38, 67):
        cv.outline_box(lx, 32, lx + 5, 41, c("darkwood", 2), c("darkwood", 0))
        cv.vline(lx + 1, 33, 40, c("wood", 3))

    # Woven crimson & gold runner cloth down center of feast table (x=14..66, y=16..23)
    cv.rect(14, 16, 66, 23, c("red", 2))
    cv.hline(14, 66, 16, c("yellow", 4))
    cv.hline(14, 66, 22, c("yellow", 3))
    for rx in range(16, 64, 6):
        cv.px(rx, 19, c("cream", 5))
        cv.px(rx + 1, 18, c("yellow", 4))
        cv.px(rx + 1, 20, c("yellow", 4))
        cv.px(rx + 2, 19, c("cream", 5))

    # --- LAVISH FEAST ITEMS ON TABLETOP ---
    # 1) Center silver platter with glazed roast boar & herb garnish (x=31..49, y=12..25)
    cv.ellipse_fill(40, 19, 9, 5, c("steel", 2))
    cv.ellipse_fill(40, 18, 8, 4, c("steel", 5))
    # Herb garnish ring
    for gx, gy in ((33, 18), (34, 20), (46, 18), (45, 20), (37, 21), (43, 21)):
        cv.px(gx, gy, c("foliage", 4))
    # Glazed roast boar haunch/body
    cv.ellipse_fill(40, 17, 6, 4, c("cha", 3))
    cv.ellipse_fill(39, 16, 5, 3, c("orange", 3))
    cv.rect(37, 15, 42, 17, c("orange", 4))
    cv.px(38, 15, c("yellow", 5))
    # White ivory boar tusks & red apple in mouth on left side of platter
    cv.px(34, 17, c("cream", 6))
    cv.px(34, 19, c("cream", 6))
    cv.px(35, 18, c("red", 4))

    # 2) Left wooden trencher with braided golden bread loaves & butter (x=15..26, y=13..21)
    cv.ellipse_fill(20, 17, 5, 3, c("darkwood", 2))
    cv.ellipse_fill(19, 16, 3, 2, c("orange", 4))
    cv.px(18, 15, c("yellow", 5))
    cv.px(20, 16, c("cream", 5))
    cv.ellipse_fill(22, 18, 2, 2, c("orange", 3))
    cv.px(22, 17, c("yellow", 4))

    # 3) Right wooden board with golden cheese wheel & smoked sausage/red apples (x=53..65, y=13..22)
    cv.ellipse_fill(59, 18, 5, 3, c("wood", 2))
    # Cheese wheel wedge
    cv.rect(55, 15, 60, 19, c("yellow", 4))
    cv.hline(55, 60, 15, c("yellow", 5))
    cv.hline(55, 60, 18, c("orange", 3))
    # Red apples / berries
    cv.rect(61, 16, 63, 18, c("red", 4))
    cv.px(61, 16, c("red", 5))
    cv.rect(60, 19, 62, 21, c("red", 3))

    # 4) Foamy oak mead tankards & curved drinking horns around table
    for tx, ty in ((9, 13), (26, 21), (50, 21), (68, 14)):
        cv.rect(tx, ty + 1, tx + 4, ty + 6, c("darkwood", 1))
        cv.rect(tx + 1, ty + 2, tx + 3, ty + 5, c("wood", 4))
        cv.hline(tx, tx + 4, ty + 3, c("kuro", 3))
        # Frothy white mead head
        cv.rect(tx, ty, tx + 4, ty + 2, c("white", 6))
        cv.px(tx + 3, ty + 2, c("white", 5))
        # Handle
        cv.px(tx + 4, ty + 2, c("wood", 3))
        cv.px(tx + 4, ty + 3, c("wood", 2))
    # Curved Viking drinking horn on left (x=10..15, y=22..26)
    line_px(cv, 10, 23, 14, 25, c("cream", 5))
    line_px(cv, 10, 24, 13, 26, c("cream", 3))
    cv.px(10, 23, c("yellow", 4))

    # 5) Small brass table candle stand (x=28..30, y=11..16)
    cv.vline(29, 12, 16, c("cream", 5))
    cv.rect(28, 15, 31, 17, c("yellow", 3))
    draw_flame(cv, 29, 11, height=3, width=2)

    # Front long timber bench (3/4 top plank y=34..39, legs y=39..45)
    cv.outline_box(7, 34, 73, 40, c("cedar", 4), c("darkwood", 0), hi=c("cedar", 5), sh=c("wood", 3))
    # Plank center seam
    cv.hline(8, 72, 37, c("wood", 2))
    # Draped pelts on front bench (grey wolf on left, warm brown bear on right)
    draw_fur_patch(cv, 21, 37, 6, 3, ramp="pavement", base_i=4, hi_i=6, sh_i=1, seed=14)
    draw_fur_patch(cv, 57, 37, 6, 3, ramp="cha", base_i=4, hi_i=6, sh_i=1, seed=21)
    # Bench trestle legs
    for blx in (11, 39, 66):
        cv.outline_box(blx, 39, blx + 4, 45, c("darkwood", 2), c("darkwood", 0))
        cv.vline(blx + 1, 40, 44, c("wood", 3))

    # Ground contact shadow
    cv.drop_shadow(5, 44, 76, 47, c("asphalt", 0))
    cv.drop_shadow(4, 39, 78, 42, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 6. sn-f18-in-mead-cask-rack (4x3 = 64x48, tall_furniture)
# ---------------------------------------------------------------------------

def _draw_mead_cask(cv: Canvas, x0: int, y0: int, w: int, h: int) -> None:
    """3/4 horizontal oak mead barrel showing curved top staves + circular front head + brass tap."""
    # Barrel body (top curved staves y0..y0+h-1)
    cx = x0 + w // 2
    head_cy = y0 + int(h * 0.60)
    head_rx = max(5, int(w * 0.40))
    head_ry = max(4, int(h * 0.36))

    # Draw upper 3/4 cylindrical barrel stave crown behind/above front head
    for y in range(y0, head_cy + 2):
        ry_t = (y - y0) / max(1, head_cy - y0)
        span = int(round(head_rx * (0.86 + 0.14 * math.sin(ry_t * math.pi * 0.7))))
        for x in range(cx - span, cx + span + 1):
            if x in (cx - span, cx + span) or y == y0:
                cv.px(x, y, c("darkwood", 0))
            else:
                # Iron hoops near front & rear of top barrel staves
                if y in (y0 + 2, head_cy - 3):
                    cv.px(x, y, c("steel", 4 if x < cx else 2))
                elif (x - x0) % 4 == 0:
                    cv.px(x, y, c("wood", 2))
                elif y <= y0 + 4:
                    cv.px(x, y, c("cedar", 5 if x < cx + 2 else 4))
                else:
                    cv.px(x, y, c("wood", 4 if x < cx + 3 else 3))

    # Front circular/elliptical chime rim (iron hoop + oak rim) & recessed flat head
    for y in range(head_cy - head_ry - 1, head_cy + head_ry + 2):
        for x in range(cx - head_rx - 1, cx + head_rx + 2):
            d = math.hypot((x - cx) / head_rx, (y - head_cy) / head_ry)
            if d <= 1.08:
                if d > 0.92:
                    cv.px(x, y, c("darkwood", 0))
                elif d > 0.78:
                    # Outer iron chime hoop & oak bevel
                    cv.px(x, y, c("steel", 4 if (x + y < cx + head_cy) else 2))
                elif d > 0.66:
                    cv.px(x, y, c("wood", 5 if y < head_cy else 2))
                else:
                    # Recessed oak barrel head planks
                    plank_seam = ((y - head_cy) % 3 == 0)
                    cv.px(x, y, c("darkwood", 2) if plank_seam else c("floorwood", 3 if x < cx + 2 else 2))

    # Burned Nordic rune mark on upper barrel head
    cv.vline(cx, head_cy - 3, head_cy, c("darkwood", 1))
    cv.px(cx - 1, head_cy - 2, c("darkwood", 1))
    cv.px(cx + 1, head_cy - 2, c("darkwood", 1))

    # Gleaming brass tap spigot protruding from lower center of barrel head
    sp_y = head_cy + 1
    cv.rect(cx - 1, sp_y, cx + 2, sp_y + 3, c("yellow", 3))
    cv.px(cx, sp_y - 1, c("yellow", 5))
    cv.px(cx, sp_y, c("yellow", 5))
    cv.px(cx, sp_y + 3, c("yellow", 2))


def build_mead_cask_rack() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # Back rack crossbeams
    cv.outline_box(4, 14, 60, 18, c("darkwood", 2), c("darkwood", 0))
    cv.outline_box(4, 34, 60, 38, c("darkwood", 2), c("darkwood", 0))

    # Heavy vertical timber rack posts (left x=4..8, center x=30..34, right x=56..60)
    for px0 in (4, 30, 56):
        cv.outline_box(px0, 6, px0 + 4, 45, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 5))
        cv.vline(px0 + 1, 7, 44, c("wood", 4))
        # Iron reinforcement brackets
        for ry in (21, 40):
            cv.rect(px0, ry, px0 + 4, ry + 2, c("kuro", 2))
            cv.px(px0 + 1, ry, c("steel", 5))

    # Lower horizontal cradle rails (y=39..43)
    cv.outline_box(4, 39, 60, 43, c("wood", 3), c("darkwood", 0), hi=c("wood", 5))
    # Lower tier: 2 hefty oak mead casks (y=22..41)
    _draw_mead_cask(cv, 8, 22, 22, 19)
    _draw_mead_cask(cv, 34, 22, 22, 19)

    # Upper horizontal cradle rails (y=19..23)
    cv.outline_box(4, 19, 60, 23, c("wood", 4), c("darkwood", 0), hi=c("cedar", 5))
    # Upper tier: 2 oak mead casks (y=2..21)
    _draw_mead_cask(cv, 8, 2, 22, 18)
    _draw_mead_cask(cv, 34, 2, 22, 18)

    # Wooden drip bucket with golden honey-mead under right cask's spigot (x=42..50, y=39..46)
    cv.outline_box(42, 40, 50, 46, c("cedar", 3), c("darkwood", 0))
    cv.hline(42, 50, 42, c("kuro", 2))
    cv.ellipse_fill(46, 40, 3, 1, c("yellow", 4))
    cv.px(45, 40, c("yellow", 5))

    # Ground contact shadow
    cv.drop_shadow(5, 44, 62, 47, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 7. sn-f18-in-antler-brazier-stand (2x3 = 32x48, tall_furniture)
# ---------------------------------------------------------------------------

def build_antler_brazier_stand() -> Canvas:
    cv = Canvas(2, 3)  # 32x48

    # Splayed 3-legged scrolled wrought-iron base (y=37..45)
    line_px(cv, 15, 37, 6, 44, c("kuro", 0))
    line_px(cv, 15, 38, 7, 44, c("steel", 4))
    line_px(cv, 16, 37, 25, 44, c("kuro", 0))
    line_px(cv, 16, 38, 24, 44, c("kuro", 3))
    # Scrolled foot curls
    cv.rect(5, 43, 8, 45, c("kuro", 1))
    cv.px(6, 43, c("steel", 4))
    cv.rect(24, 43, 27, 45, c("kuro", 1))
    cv.px(25, 43, c("kuro", 3))
    # Center front leg
    cv.rect(14, 38, 18, 46, c("kuro", 0))
    cv.vline(15, 39, 45, c("steel", 4))

    # Tall twisted wrought-iron central shaft (x=14..17, y=19..39)
    cv.rect(14, 19, 18, 39, c("kuro", 1))
    for y in range(19, 39):
        twist = (y // 2) % 2
        cv.px(14, y, c("kuro", 0))
        cv.px(15, y, c("steel", 4 if twist == 0 else 2))
        cv.px(16, y, c("kuro", 3 if twist == 1 else 1))
        cv.px(17, y, c("kuro", 0))
    # Decorative forged brass & steel collars
    for cy in (22, 29, 36):
        cv.rect(13, cy, 19, cy + 2, c("yellow", 3))
        cv.px(14, cy, c("yellow", 5))
        cv.px(18, cy + 1, c("yellow", 1))

    # Curved iron support struts under brazier bowl (y=16..22)
    line_px(cv, 8, 16, 14, 22, c("kuro", 1))
    line_px(cv, 9, 16, 14, 21, c("steel", 3))
    line_px(cv, 23, 16, 17, 22, c("kuro", 1))

    # Wrought-iron brazier bowl with glowing coals (x=6..26, y=12..19)
    cv.ellipse_fill(16, 15, 9, 4, c("kuro", 0))
    cv.ellipse_fill(16, 15, 8, 3, c("kuro", 2))
    cv.hline(9, 23, 16, c("steel", 4))
    # Glowing red-orange embers inside bowl top
    cv.ellipse_fill(16, 13, 7, 2, c("red", 3))
    cv.ellipse_fill(16, 13, 5, 1, c("orange", 4))
    cv.px(15, 13, c("yellow", 5))
    cv.px(18, 13, c("yellow", 4))

    # Sweeping elk antler crown encircling the iron ring (x=2..29, y=6..17)
    antler_branches = [
        # Left sweeping main beam & tines
        ((9, 15), (4, 12)),
        ((4, 12), (2, 8)),
        ((6, 13), (5, 8)),
        ((8, 14), (9, 9)),
        # Right sweeping main beam & tines
        ((22, 15), (27, 12)),
        ((27, 12), (29, 8)),
        ((25, 13), (26, 8)),
        ((23, 14), (22, 9)),
    ]
    for (ax0, ay0), (ax1, ay1) in antler_branches:
        line_px(cv, ax0, ay0 + 1, ax1, ay1 + 1, c("cream", 1))
        line_px(cv, ax0, ay0, ax1, ay1, c("cream", 5))
        cv.px(ax1, ay1, c("white", 6))

    # 5 glowing tallow candles mounted around the antler crown
    candle_pos = [(4, 7), (10, 6), (16, 5), (21, 6), (27, 7)]
    for cx, cy in candle_pos:
        # Iron candle cup
        cv.rect(cx - 1, cy + 4, cx + 2, cy + 5, c("kuro", 2))
        # Cream tallow wax column
        cv.rect(cx, cy + 1, cx + 2, cy + 4, c("cream", 5))
        cv.px(cx + 1, cy + 2, c("cream", 3))
        # Bright golden flame
        draw_flame(cv, cx, cy, height=4, width=3)

    # Ground contact shadow
    cv.drop_shadow(6, 45, 28, 47, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 8. sn-f18-in-fur-draped-bunk (3x3 = 48x48, low_furniture)
# ---------------------------------------------------------------------------

def build_fur_draped_bunk() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Carved pine headboard at top (x=5..43, y=4..16)
    cv.outline_box(6, 6, 42, 16, c("wood", 4), c("darkwood", 0), hi=c("cedar", 5))
    # Carved geometric diamonds on headboard
    for hx in range(11, 38, 7):
        cv.rect(hx, 9, hx + 4, 12, c("darkwood", 2))
        cv.px(hx + 1, 10, c("cedar", 5))
        cv.px(hx + 2, 10, c("yellow", 3))
    # Corner headboard posts with pinecone finials (x=4..8 and x=40..44)
    for px0 in (4, 40):
        cv.outline_box(px0, 4, px0 + 4, 18, c("wood", 4), c("darkwood", 0), hi=c("cedar", 6))
        cv.rect(px0 + 1, 2, px0 + 3, 4, c("cedar", 4))
        cv.px(px0 + 1, 2, c("cedar", 6))

    # Pine side bed rails (3/4 top visible edges x=5..43, y=14..38)
    cv.outline_box(5, 14, 43, 38, c("wood", 3), c("darkwood", 0))

    # Plump wool/linen pillows against headboard (y=13..20)
    for px0 in (9, 25):
        cv.outline_box(px0, 13, px0 + 14, 20, c("cream", 5), c("cream", 1), hi=c("white", 6), sh=c("cream", 3))
        cv.hline(px0 + 2, px0 + 12, 15, c("white", 6))

    # Red-and-charcoal Nordic tartan wool blanket across upper mattress (x=7..41, y=19..28)
    for y in range(19, 28):
        for x in range(7, 41):
            sx = (x % 6 == 0)
            sy = (y % 4 == 0)
            if sx and sy:
                col = c("cream", 5)
            elif sx or sy:
                col = c("kuro", 2)
            else:
                col = c("red", 4 if x < 26 and y < 24 else 3)
            cv.px(x, y, col)
    cv.hline(7, 41, 19, c("cream", 5))

    # Thick shaggy brown bear pelt generously draped across lower bed & overhanging side!
    draw_fur_patch(cv, 24, 30, 16, 7, ramp="cha", base_i=3, hi_i=6, sh_i=0, seed=9)
    draw_fur_patch(cv, 21, 29, 11, 5, ramp="cha", base_i=4, hi_i=7, sh_i=1, seed=17)
    # Overhanging bear paw & shaggy hem over front-left rail (y=34..42)
    cv.rect(11, 35, 35, 40, c("cha", 3))
    for fx in range(11, 35, 3):
        cv.px(fx, 35, c("cha", 5))
        cv.px(fx + 1, 39, c("cha", 1))
        cv.px(fx, 40, c("cha", 0))

    # Sturdy pine footboard & front corner bedposts (y=35..45)
    # Partially visible footboard with bear pelt draped over center!
    cv.outline_box(6, 36, 42, 43, c("wood", 3), c("darkwood", 0), hi=c("wood", 5))
    # Re-drape center bear pelt overhang on top of footboard rail so it hangs naturally!
    for y in range(34, 41):
        for x in range(14, 33):
            jag = (x * 5 + y * 3) % 4
            if y < 39 or jag < 2:
                cv.px(x, y, c("cha", 4 if (x + y) % 3 == 0 else (2 if y >= 38 else 3)))
                if y == 40:
                    cv.px(x, y, c("cha", 0))

    # Front bedposts (x=4..8 and x=40..44, y=33..45) with iron straps
    for px0 in (4, 40):
        cv.outline_box(px0, 33, px0 + 4, 45, c("wood", 4), c("darkwood", 0), hi=c("cedar", 5))
        cv.rect(px0, 38, px0 + 4, 40, c("kuro", 2))
        cv.px(px0 + 1, 38, c("steel", 4))

    # Ground contact shadow
    cv.drop_shadow(5, 44, 45, 47, c("asphalt", 0))
    cv.drop_shadow(43, 36, 45, 45, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 9. sn-f18-in-nordic-warp-loom (3x3 = 48x48, tall_furniture)
# ---------------------------------------------------------------------------

def build_nordic_warp_loom() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Rear diagonal leaning struts (3/4 depth of upright loom: x=4..8 and x=39..43)
    line_px(cv, 8, 7, 4, 42, c("darkwood", 1))
    line_px(cv, 9, 7, 5, 42, c("wood", 3))
    line_px(cv, 38, 7, 42, 42, c("darkwood", 0))
    line_px(cv, 37, 7, 41, 42, c("wood", 2))
    # Base floor runners (3/4 feet: y=41..45)
    cv.outline_box(3, 41, 12, 45, c("wood", 3), c("darkwood", 0), hi=c("wood", 5))
    cv.outline_box(35, 41, 44, 45, c("wood", 3), c("darkwood", 0), hi=c("wood", 5))
    cv.outline_box(9, 41, 38, 44, c("darkwood", 2), c("darkwood", 0))

    # Main upright pine frame posts (x=7..11 and x=36..40, y=4..44)
    for px0 in (7, 36):
        cv.outline_box(px0, 4, px0 + 4, 44, c("wood", 4), c("darkwood", 0), hi=c("cedar", 5))
        cv.vline(px0 + 1, 5, 43, c("cedar", 4))

    # Top notched cloth-beam & rolled crimson wool bolt (x=5..42, y=4..10)
    cv.outline_box(5, 5, 42, 9, c("cedar", 4), c("darkwood", 0), hi=c("cedar", 6))
    # Rolled crimson/white tapestry bolt around top beam (x=11..36, y=4..10)
    cv.outline_box(11, 4, 36, 10, c("red", 3), c("red", 0), hi=c("red", 5))
    for rx in range(13, 35, 4):
        cv.vline(rx, 5, 9, c("cream", 5))

    # Hanging woven Nordic wool tapestry (x=12..35, y=10..29)
    for y in range(10, 29):
        for x in range(12, 35):
            if x in (12, 34):
                col = c("cream", 5)
            elif y in (10, 11, 27, 28):
                col = c("navy", 2 if (x + y) % 2 == 0 else 3)
            elif y in (12, 26):
                col = c("white", 6 if x % 2 == 0 else 4)
            elif 16 <= y <= 22:
                # Bold diamond & star band in white/navy on crimson
                dx = abs(((x - 13) % 8) - 3.5)
                dy = abs(y - 19)
                if dx + dy < 2.2:
                    col = c("white", 6)
                elif dx + dy < 3.6:
                    col = c("navy", 2)
                else:
                    col = c("red", 3 if (x + y) % 2 == 0 else 4)
            else:
                col = c("red", 4 if (x < 24 and (x + y) % 3 != 0) else 3)
            cv.px(x, y, col)

    # Projecting heddle-rod brackets & horizontal wooden heddle/shed rods
    cv.hline(6, 41, 21, c("cedar", 5))
    cv.hline(6, 41, 22, c("darkwood", 1))
    cv.hline(6, 41, 30, c("cedar", 4))
    # Wooden weaving sword/shuttle resting across warp (x=15..32, y=25..27)
    cv.rect(15, 25, 32, 27, c("floorwood", 4))
    cv.hline(15, 32, 25, c("cedar", 6))
    cv.rect(20, 25, 26, 27, c("red", 4))

    # Taut vertical cream warp threads (y=29..39) + row of 6 pierced stone loom-weights (y=36..41)
    for wx in range(13, 35, 2):
        for wy in range(29, 38):
            if wy != 30:
                cv.px(wx, wy, c("cream", 5 if wx % 4 == 1 else 3))
    # Pierced grey river-stone warp weights hanging neatly at bottom!
    for sx in range(13, 35, 4):
        cv.rect(sx, 36, sx + 3, 41, c("stone", 3))
        cv.px(sx, 36, c("stone", 5))
        cv.px(sx + 1, 37, c("stone", 0))  # pierced hole for warp cord
        cv.px(sx + 2, 40, c("stone", 1))

    # Small wicker yarn basket with dyed red & navy wool balls at right foot (x=38..46, y=36..45)
    cv.outline_box(38, 38, 46, 45, c("straw", 3), c("wood", 0), hi=c("straw", 5))
    cv.ellipse_fill(40, 37, 2, 2, c("red", 4))
    cv.px(40, 36, c("red", 5))
    cv.ellipse_fill(43, 37, 2, 2, c("navy", 3))
    cv.px(43, 36, c("navy", 5))

    # Ground contact shadow
    cv.drop_shadow(4, 44, 47, 47, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 10. sn-f18-in-cauldron-cooking-hearth (4x3 = 64x48, tall_furniture)
# ---------------------------------------------------------------------------

def build_cauldron_cooking_hearth() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # Top 3/4 stone chimney breast slab (x=5..59, y=2..11)
    cv.outline_box(5, 2, 59, 11, c("stone", 4), c("stone", 0), hi=c("stone", 6))
    for x in range(6, 58):
        if x % 12 == 0:
            cv.vline(x, 3, 10, c("stone", 2))
    # Chimney flue opening hint on top center
    cv.outline_box(22, 3, 42, 8, c("kuro", 1), c("stone", 1))

    # Thick dark-oak mantel beam projecting forward (x=3..61, y=10..16)
    cv.outline_box(3, 10, 61, 16, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 5))
    cv.hline(4, 60, 12, c("wood", 4))
    # Mantel shelf kitchenware: copper kettle on left, herb jars & pewter mug on right
    cv.rect(8, 6, 13, 11, c("orange", 3))
    cv.px(9, 7, c("yellow", 5))
    cv.px(10, 5, c("kuro", 2))
    cv.rect(47, 7, 50, 11, c("cream", 4))
    cv.hline(47, 50, 7, c("red", 3))
    cv.rect(52, 6, 56, 11, c("steel", 4))
    cv.px(53, 7, c("steel", 6))

    # Broad dressed-granite fireplace surround (x=5..59, y=16..41)
    for y in range(16, 41):
        ry = (y - 16) % 6
        r_idx = (y - 16) // 6
        off = 6 if (r_idx % 2 == 1) else 0
        for x in range(5, 59):
            bx = (x + off) % 12
            if x in (5, 58):
                cv.px(x, y, c("stone", 0))
            elif ry == 5 or bx == 0:
                cv.px(x, y, c("stone", 1))
            elif ry == 0:
                cv.px(x, y, c("stone", 5))
            else:
                cv.px(x, y, c("stone", 3 if (bx + r_idx) % 4 == 0 else 4))

    # Arched soot-darkened firebox opening (center cx=32, arch top y=18, bottom y=40, x=16..48)
    for y in range(18, 41):
        for x in range(15, 49):
            in_arch = False
            if y >= 25:
                in_arch = (16 <= x <= 47)
            else:
                d = math.hypot((x - 31.5) / 16.0, (y - 25.0) / 7.5)
                in_arch = (d <= 1.0)
            if in_arch:
                cv.px(x, y, c("kuro", 0 if y < 32 else 1))
            else:
                # Stone arch voussoir ring border around opening
                d_ring = math.hypot((x - 31.5) / 18.5, (y - 25.0) / 9.5) if y < 25 else (
                    0.95 if (14 <= x <= 15 or 48 <= x <= 49) else 2.0
                )
                if d_ring <= 1.05:
                    cv.px(x, y, c("stone", 5 if x < 32 else 2))

    # Raised granite hearth apron slab at bottom (3/4 top y=39..43, front edge y=43..46)
    cv.outline_box(3, 39, 61, 46, c("stone", 4), c("stone", 0), hi=c("stone", 5))
    cv.hline(4, 60, 43, c("stone", 2))
    cv.hline(4, 60, 44, c("stone", 1))
    for x in range(12, 56, 11):
        cv.vline(x, 40, 45, c("stone", 1))

    # Roaring cooking fire & split logs under the cauldron (x=20..44, y=33..40)
    cv.rect(21, 37, 43, 40, c("darkwood", 1))
    cv.rect(23, 36, 41, 39, c("red", 3))
    for fx, fh in ((23, 6), (27, 8), (32, 7), (37, 8), (41, 6)):
        draw_flame(cv, fx, 38, height=fh, width=5)

    # Wrought-iron crane & chain hanging from inner arch (x=31..33, y=18..25)
    cv.vline(32, 18, 25, c("steel", 4))
    cv.vline(31, 19, 24, c("kuro", 2))
    # Iron bail handle arcing above cauldron rim
    for hx in range(23, 41):
        hy = 23 if (26 <= hx <= 37) else 24
        if hx in (23, 40):
            cv.vline(hx, 24, 28, c("steel", 3))
        else:
            cv.px(hx, hy, c("kuro", 3))

    # Plump cast-iron stew cauldron (cx=31.5, cy=31, rx=9.5, ry=6.5)
    for y in range(25, 38):
        for x in range(21, 43):
            d = math.hypot((x - 31.5) / 9.5, (y - 31.5) / 6.2)
            if d <= 1.0:
                if d > 0.86:
                    cv.px(x, y, c("kuro", 0))
                elif x < 29 and y < 33:
                    cv.px(x, y, c("kuro", 4 if d < 0.55 else 3))
                elif y >= 35:
                    # Warm orange firelight bounce on cauldron belly!
                    cv.px(x, y, c("orange", 2 if y == 35 else 3))
                else:
                    cv.px(x, y, c("kuro", 2 if x < 35 else 1))
    # Cauldron flared rim + bubbling golden-amber venison stew (3/4 top opening y=25..29)
    cv.ellipse_fill(31.5, 27.0, 8.5, 2.8, c("steel", 3))
    cv.ellipse_fill(31.5, 27.0, 7.2, 2.0, c("orange", 3))
    cv.ellipse_fill(31.0, 26.8, 5.5, 1.4, c("orange", 4))
    # Savory stew bubbles & rising wisps of steam
    for bx, by in ((28, 27), (31, 26), (34, 27), (32, 27)):
        cv.px(bx, by, c("yellow", 5))
    cv.px(29, 22, c("cream", 5))
    cv.px(30, 20, c("white", 5))
    cv.px(34, 21, c("cream", 4))
    # Wooden stirring ladle resting in cauldron
    line_px(cv, 34, 26, 39, 21, c("cedar", 5))

    # Stacked split firewood beside right jamb (x=49..59, y=32..42)
    for ly in (39, 36, 33):
        lx_start = 49 if ly > 33 else 51
        for lx in range(lx_start, 58, 3):
            cv.rect(lx, ly, lx + 3, ly + 3, c("wood", 3))
            cv.rect(lx, ly + 1, lx + 2, ly + 3, c("cedar", 5))
            cv.px(lx + 2, ly + 2, c("darkwood", 1))

    # Iron fire-poker & shovel leaning on left jamb (x=8..13, y=25..42)
    line_px(cv, 9, 25, 8, 41, c("kuro", 1))
    cv.px(9, 25, c("yellow", 4))
    line_px(cv, 12, 26, 11, 41, c("steel", 3))
    cv.rect(10, 40, 13, 42, c("kuro", 2))

    # Ground contact shadow
    cv.drop_shadow(4, 45, 62, 47, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 11. sn-f18-in-skald-harp-seat (2x2 = 32x32, low_furniture)
# ---------------------------------------------------------------------------

def build_skald_harp_seat() -> Canvas:
    cv = Canvas(2, 2)  # 32x32

    # --- Right side: Fur-topped oak skald stool (x=15..29, y=12..29) ---
    # 4 sturdy turned wooden legs
    for lx, ly in ((16, 19), (26, 19), (18, 21), (24, 21)):
        cv.rect(lx, ly, lx + 2, 29, c("darkwood", 1))
        cv.vline(lx, ly, 28, c("wood", 4))
    # Cross stretcher bar
    cv.hline(16, 28, 24, c("wood", 3))
    cv.hline(16, 28, 25, c("darkwood", 1))
    # Oak seat rim under fur
    cv.ellipse_fill(22, 18, 7, 3, c("wood", 3))
    # Plush 3/4 sheep/wolf fur seat cushion on top (x=15..29, y=12..19)
    draw_fur_patch(cv, 22, 15, 6, 3, ramp="cream", base_i=4, hi_i=6, sh_i=2, seed=5)
    cv.px(20, 14, c("white", 6))
    cv.px(23, 14, c("white", 6))
    # Rolled crimson wool skald sash / songbook resting on corner of stool
    cv.rect(24, 15, 28, 19, c("red", 3))
    cv.px(25, 15, c("yellow", 4))

    # --- Left/Front: Carved Nordic Skaldic Harp / Standing Lyre (x=3..17, y=3..29) ---
    # Soundbox resonant base (3/4 angled cedar box: x=4..15, y=21..29)
    cv.outline_box(4, 21, 15, 29, c("cedar", 4), c("darkwood", 0), hi=c("cedar", 6))
    cv.rect(5, 23, 14, 28, c("wood", 4))
    # Brass soundbox rosette hole
    cv.rect(8, 24, 11, 27, c("darkwood", 0))
    cv.px(8, 24, c("yellow", 4))
    cv.px(10, 24, c("yellow", 4))

    # Left vertical pillar with carved swan/dragon scroll crest (x=3..6, y=4..22)
    cv.rect(4, 5, 6, 22, c("cedar", 5))
    cv.vline(3, 6, 22, c("darkwood", 0))
    cv.vline(6, 6, 21, c("wood", 3))
    # Curved golden/cedar harmonic neck across top (x=4..16, y=3..9)
    line_px(cv, 4, 5, 11, 4, c("cedar", 6))
    line_px(cv, 4, 6, 15, 8, c("cedar", 4))
    line_px(cv, 5, 7, 15, 9, c("wood", 3))
    # Carved dragon/swan scroll finial at top-left peak (x=3..7, y=2..5)
    cv.rect(3, 3, 7, 5, c("yellow", 4))
    cv.px(4, 2, c("yellow", 5))
    cv.px(5, 3, c("darkwood", 0))
    # Slanted soundboard arm on right of harp (from (15,8) down to (13,21))
    line_px(cv, 15, 8, 13, 21, c("cedar", 5))
    line_px(cv, 16, 8, 14, 21, c("darkwood", 1))
    # Brass tuning pegs along top neck
    for px, py in ((7, 4), (9, 5), (11, 5), (13, 6)):
        cv.px(px, py, c("yellow", 5))

    # Taut vertical golden & silver harp strings inside open frame!
    for sx, top_y in ((7, 7), (9, 7), (11, 8), (12, 9)):
        col = c("yellow", 5) if sx % 2 == 1 else c("cream", 6)
        cv.vline(sx, top_y, 21, col)

    # Ground contact shadow
    cv.drop_shadow(4, 28, 30, 31, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 12. sn-f18-in-tavern-stein-bar (4x2 = 64x32, low_furniture)
# ---------------------------------------------------------------------------

def build_tavern_stein_bar() -> Canvas:
    cv = Canvas(4, 2)  # 64x32

    # Back bottle riser rail along rear edge (x=4..60, y=3..9)
    cv.outline_box(4, 4, 60, 9, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 5))

    # Thick planed oak bar counter top (3/4 top face: x=2..62, y=7..17 — 10px deep!)
    cv.outline_box(2, 7, 62, 17, c("wood", 4), c("darkwood", 0))
    draw_wood_plank_h(cv, 3, 8, 61, 12, ramp="cedar", hi_i=5, mid_i=4, sh_i=3, seam_i=2, seed=4)
    draw_wood_plank_h(cv, 3, 12, 61, 16, ramp="wood", hi_i=5, mid_i=4, sh_i=3, seam_i=1, seed=11)
    # Brass bar-top front molding lip
    cv.hline(3, 61, 16, c("yellow", 3))

    # Front half-log & stave paneled bar front (x=3..61, y=17..29)
    cv.outline_box(3, 17, 61, 29, c("darkwood", 2), c("darkwood", 0))
    # 3 recessed carved stave panels separated by heavy iron-studded posts
    for px0 in (3, 21, 40, 58):
        cv.rect(px0, 17, px0 + 3, 29, c("darkwood", 3))
        cv.vline(px0 + 1, 18, 28, c("wood", 4))
        cv.px(px0 + 1, 19, c("yellow", 4))
        cv.px(px0 + 1, 26, c("yellow", 3))
    for pan_x0, pan_x1 in ((6, 21), (24, 40), (43, 58)):
        for x in range(pan_x0, pan_x1):
            stave = (x - pan_x0) % 3
            for y in range(18, 27):
                if y == 18:
                    cv.px(x, y, c("darkwood", 1))
                elif stave == 0:
                    cv.px(x, y, c("darkwood", 1))
                elif stave == 1:
                    cv.px(x, y, c("wood", 4 if y < 23 else 3))
                else:
                    cv.px(x, y, c("wood", 2))
    # Wrought-iron footrail along bottom front (y=26..28)
    cv.hline(5, 59, 26, c("steel", 4))
    cv.hline(5, 59, 27, c("kuro", 1))

    # --- Props on rear bottle shelf & front counter slab ---
    # 1) Small counter-top oak mead keg on left (x=6..16, y=2..11)
    cv.outline_box(6, 3, 16, 11, c("wood", 4), c("darkwood", 0), hi=c("cedar", 5))
    cv.vline(8, 3, 11, c("kuro", 2))
    cv.vline(13, 3, 11, c("kuro", 2))
    cv.rect(10, 9, 12, 12, c("yellow", 4))

    # 2) Berry-wine, herbal spirit & amber mead bottles on rear shelf (x=42..58, y=1..9)
    bottles = [
        (43, "foliage", 3, 5),
        (47, "orange", 3, 5),
        (51, "glass", 3, 5),
        (55, "red", 2, 4),
    ]
    for bx, bramp, bdark, bhi in bottles:
        cv.rect(bx, 3, bx + 3, 9, c(bramp, bdark))
        cv.vline(bx, 4, 8, c(bramp, bhi))
        cv.px(bx + 1, 1, c("cream", 5))  # cork
        cv.px(bx + 1, 2, c(bramp, bhi))
        cv.rect(bx, 5, bx + 2, 7, c("cream", 5))  # parchment label

    # 3) Three foamy iron-hooped wooden steins on counter surface!
    for sx, sy in ((22, 8), (29, 9), (36, 7)):
        cv.rect(sx, sy + 2, sx + 5, sy + 7, c("darkwood", 0))
        cv.rect(sx + 1, sy + 2, sx + 4, sy + 6, c("wood", 4))
        cv.hline(sx + 1, sy + 4, sx + 4, c("steel", 4))
        # Handle
        cv.px(sx + 5, sy + 3, c("wood", 3))
        cv.px(sx + 5, sy + 4, c("darkwood", 1))
        # Overflowing white froth head
        cv.rect(sx, sy, sx + 5, sy + 2, c("white", 6))
        cv.px(sx + 1, sy + 2, c("white", 6))
        cv.px(sx + 3, sy, c("cream", 5))

    # Folded linen bar towel on right counter (x=50..57, y=11..15)
    cv.rect(50, 11, 57, 15, c("cream", 5))
    cv.hline(50, 57, 12, c("red", 3))
    cv.hline(50, 57, 14, c("cream", 3))

    # Ground contact shadow
    cv.drop_shadow(4, 29, 63, 31, c("asphalt", 0))
    cv.drop_shadow(61, 10, 63, 30, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 13. sn-f18-in-pelt-iron-chest (2x2 = 32x32, container)
# ---------------------------------------------------------------------------

def build_pelt_iron_chest() -> Canvas:
    cv = Canvas(2, 2)  # 32x32

    # 3/4 Top pine chest lid (x=3..29, y=5..15 — 10px deep!)
    cv.outline_box(3, 5, 29, 16, c("wood", 4), c("darkwood", 0), hi=c("cedar", 5))
    draw_wood_plank_h(cv, 4, 6, 28, 10, ramp="cedar", hi_i=5, mid_i=4, sh_i=3, seam_i=2, seed=2)
    draw_wood_plank_h(cv, 4, 10, 28, 15, ramp="wood", hi_i=5, mid_i=4, sh_i=3, seam_i=1, seed=8)

    # Front chest body (x=3..29, y=15..28)
    cv.outline_box(3, 15, 29, 28, c("wood", 3), c("darkwood", 0))
    draw_wood_plank_h(cv, 4, 16, 28, 21, ramp="wood", hi_i=4, mid_i=3, sh_i=2, seam_i=1, seed=5)
    draw_wood_plank_h(cv, 4, 21, 28, 27, ramp="wood", hi_i=3, mid_i=2, sh_i=1, seam_i=0, seed=13)

    # Heavy riveted wrought-iron straps (corners + left/right bands)
    for ix in (5, 24):
        # Across top lid & down front face
        cv.rect(ix, 5, ix + 3, 28, c("steel", 2))
        cv.vline(ix + 1, 6, 15, c("steel", 5))
        cv.vline(ix + 1, 16, 27, c("steel", 4))
        for ry in (7, 13, 18, 25):
            cv.px(ix + 1, ry, c("steel", 6))
    # Iron corner reinforcements & side carrying handles
    cv.rect(2, 18, 4, 22, c("kuro", 2))
    cv.px(2, 19, c("steel", 4))
    cv.rect(28, 18, 30, 22, c("kuro", 1))
    cv.px(29, 19, c("steel", 3))

    # Folded thick white winter wolf/arctic fur blanket draped over right half of lid!
    # Overhangs front edge slightly (x=12..25, y=4..19)
    # Underneath crimson wool blanket edge peeking out
    cv.rect(11, 5, 24, 17, c("red", 3))
    cv.hline(11, 24, 5, c("red", 5))
    draw_fur_patch(cv, 18, 10, 6, 5, ramp="white", base_i=4, hi_i=6, sh_i=1, seed=12)
    # Overhanging fluffy white fur fold on front lip (x=15..24, y=14..20)
    for y in range(14, 20):
        for x in range(15, 24):
            if y < 18 or (x + y) % 2 == 0:
                cv.px(x, y, c("white", 6 if (x < 20 and y < 17) else (4 if y < 18 else 2)))

    # Prominent center wrought-iron hasp & brass lock escutcheon (x=12..17, y=14..22)
    cv.rect(12, 15, 17, 22, c("steel", 2))
    cv.rect(13, 16, 16, 21, c("yellow", 3))
    cv.px(13, 16, c("yellow", 5))
    cv.px(14, 18, c("darkwood", 0))  # keyhole
    cv.px(14, 19, c("darkwood", 0))

    # Ground contact shadow
    cv.drop_shadow(4, 28, 31, 30, c("asphalt", 0))
    cv.drop_shadow(29, 9, 31, 29, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 14. sn-f18-in-tallow-candelabra (1x3 = 16x48, tall_furniture)
# ---------------------------------------------------------------------------

def build_tallow_candelabra() -> Canvas:
    cv = Canvas(1, 3)  # 16x48

    # Tripod scrolled wrought-iron feet (x=2..14, y=39..45)
    line_px(cv, 7, 39, 3, 44, c("kuro", 0))
    line_px(cv, 7, 40, 4, 44, c("steel", 4))
    line_px(cv, 8, 39, 12, 44, c("kuro", 0))
    line_px(cv, 8, 40, 11, 44, c("kuro", 3))
    cv.rect(2, 43, 5, 45, c("kuro", 1))
    cv.px(3, 43, c("steel", 4))
    cv.rect(11, 43, 14, 45, c("kuro", 1))
    cv.rect(7, 39, 9, 46, c("kuro", 0))
    cv.px(7, 41, c("steel", 4))

    # Slender vertical wrought-iron shaft (x=7..9, y=16..40)
    cv.vline(7, 16, 40, c("steel", 4))
    cv.vline(8, 16, 40, c("kuro", 1))
    # Brass & forged iron decorative rings
    for ry in (21, 29, 36):
        cv.rect(6, ry, 10, ry + 2, c("yellow", 3))
        cv.px(6, ry, c("yellow", 5))
        cv.px(9, ry + 1, c("yellow", 1))

    # Scrolled 3-branch wrought-iron arms (x=2..14, y=12..19)
    line_px(cv, 7, 18, 3, 14, c("kuro", 0))
    line_px(cv, 7, 17, 3, 13, c("steel", 4))
    line_px(cv, 8, 18, 12, 14, c("kuro", 0))
    line_px(cv, 8, 17, 12, 13, c("kuro", 3))
    # Decorative S-scrolls under arms
    cv.px(5, 18, c("kuro", 2))
    cv.px(10, 18, c("kuro", 2))

    # Iron drip pans + 3 cream tallow candles + golden-orange flames!
    branches = [
        (3, 8, 13),   # left candle (x, top_wax_y, pan_y)
        (8, 6, 11),   # center taller candle
        (12, 8, 13),  # right candle
    ]
    for cx, wy0, py in branches:
        # Wide iron drip saucer
        cv.rect(cx - 2, py, cx + 2, py + 2, c("kuro", 1))
        cv.hline(cx - 2, cx + 1, py, c("steel", 4))
        # Tallow candle with melted wax drip
        cv.rect(cx - 1, wy0, cx + 1, py, c("cream", 5))
        cv.vline(cx - 1, wy0, py, c("cream", 6))
        cv.px(cx - 1, py, c("cream", 5))  # wax drip over pan
        # Bright teardrop flame
        draw_flame(cv, cx - 1 if cx == 12 else cx, wy0 - 1, height=4, width=3)

    # Ground contact shadow
    cv.drop_shadow(3, 45, 15, 47, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 15. sn-f18-in-woven-nordic-rug (3x2 = 48x32, low_furniture, NO place="ground")
# ---------------------------------------------------------------------------

def build_woven_nordic_rug() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Crisp knotted cream wool fringe tassels on left (x=1..3) and right (x=44..46)
    for fy in range(4, 28, 2):
        # Left tassel
        cv.px(1, fy, c("cream", 5 if fy % 4 == 0 else 4))
        cv.px(2, fy, c("white", 6 if fy % 4 == 0 else 5))
        cv.px(3, fy, c("cream", 4))
        # Right tassel
        cv.px(44, fy, c("cream", 4))
        cv.px(45, fy, c("cream", 5 if fy % 4 == 0 else 3))
        cv.px(46, fy, c("cream", 3))

    # Main woven wool carpet body (x=4..44, y=3..28)
    # Outer dark crimson & indigo woven selvedge border
    cv.outline_box(4, 3, 44, 28, c("red", 3), c("navy", 0))
    cv.outline_box(5, 4, 43, 27, c("red", 3), c("cream", 5))

    # Stepped indigo & cream border band (x=6..42, y=5..26)
    cv.rect(6, 5, 42, 26, c("navy", 1))
    for x in range(6, 42):
        if x % 3 == 0:
            cv.px(x, 6, c("cream", 5))
            cv.px(x, 24, c("cream", 4))
    for y in range(6, 25):
        if y % 3 == 0:
            cv.px(7, y, c("cream", 5))
            cv.px(40, y, c("cream", 4))

    # Rich crimson inner woven field (x=9..39, y=8..23) with subtle wool weave texture
    for y in range(8, 23):
        for x in range(9, 39):
            weave = (x + y) % 2
            if x in (9, 38) or y in (8, 22):
                col = c("yellow", 4 if weave == 0 else 3)
            else:
                col = c("red", 3 if weave == 0 else 2)
            cv.px(x, y, col)

    # Twin bold Nordic 8-point geometric diamond medallions at cx=17 and cx=30, cy=15!
    for mcx in (17, 30):
        mcy = 15
        for dy in range(-5, 6):
            for dx in range(-6, 7):
                md = abs(dx) + abs(dy)
                x, y = mcx + dx, mcy + dy
                if md == 0:
                    cv.px(x, y, c("yellow", 5))
                elif md == 1:
                    cv.px(x, y, c("navy", 2))
                elif md in (2, 3):
                    cv.px(x, y, c("cream", 6 if (dx + dy) <= 0 else 5))
                elif md == 4:
                    cv.px(x, y, c("navy", 1))
                elif md == 5 and (abs(dx) in (0, 5) or abs(dy) in (0, 5)):
                    cv.px(x, y, c("cream", 5))
    # Center divider cross motif at x=23..24, y=11..19
    for dy in range(-3, 4):
        cv.px(23, 15 + dy, c("cream", 5 if dy % 2 == 0 else 3))
        cv.px(24, 15 + dy, c("cream", 4 if dy % 2 == 0 else 5))

    # Subtle 1px wool rug thickness & floor contact line along bottom edge
    cv.hline(4, 44, 28, c("red", 0))
    cv.drop_shadow(5, 29, 45, 30, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 16. sn-f18-in-wall-roundshield-axes (2x2 = 32x32, wall_mounted, hang=True)
# ---------------------------------------------------------------------------

def build_wall_roundshield_axes() -> Canvas:
    cv = Canvas(2, 2)  # 32x32

    # --- Crossed long-hafted bearded battle-axes (skeggox) behind shield ---
    # Diagonal ash-wood hafts: (4,4)->(28,28) and (27,4)->(3,28)
    for i in range(25):
        # Left-top to bottom-right haft
        x1, y1 = 4 + i, 4 + i
        cv.px(x1, y1, c("cedar", 5))
        cv.px(x1 + 1, y1, c("wood", 3))
        cv.px(x1, y1 + 1, c("darkwood", 0))
        # Right-top to bottom-left haft
        x2, y2 = 27 - i, 4 + i
        cv.px(x2, y2, c("cedar", 4))
        cv.px(x2 - 1, y2, c("wood", 3))
        cv.px(x2, y2 + 1, c("darkwood", 0))

    # Leather grip wraps near bottom haft ends
    for g in (21, 23):
        cv.px(4 + g, 4 + g, c("darkwood", 2))
        cv.px(27 - g, 4 + g, c("darkwood", 2))

    # Left bearded steel axe blade (top-left x=1..10, y=2..12)
    left_blade = [
        (3, 2, 7), (2, 3, 8), (1, 4, 8), (1, 5, 7),
        (1, 6, 6), (2, 7, 6), (2, 8, 5), (3, 9, 5), (3, 10, 5),
    ]
    for bx0, by, bx1 in left_blade:
        for bx in range(bx0, bx1):
            if bx == bx0:
                col = c("coolwhite", 5)  # razor cutting edge glint!
            elif bx == bx0 + 1:
                col = c("steel", 6)
            elif bx == bx1 - 1:
                col = c("kuro", 1)
            else:
                col = c("steel", 4 if by < 7 else 3)
            cv.px(bx, by, col)

    # Right bearded steel axe blade (top-right x=22..30, y=2..12)
    for bx0, by, bx1 in left_blade:
        rx0 = 31 - bx1 + 1
        rx1 = 31 - bx0 + 1
        for rx in range(rx0, rx1):
            if rx == rx1 - 1:
                col = c("coolwhite", 4)
            elif rx == rx1 - 2:
                col = c("steel", 5)
            elif rx == rx0:
                col = c("kuro", 1)
            else:
                col = c("steel", 3 if by < 7 else 2)
            cv.px(rx, by, col)

    # --- Painted Round Viking Shield in front (cx=15.5, cy=16.5, r=10.5) ---
    cx, cy, rad = 15.5, 16.5, 10.5
    # Subtle 1px wall shadow behind shield lower-right
    for y in range(6, 29):
        for x in range(5, 28):
            if math.hypot(x - (cx + 1.0), y - (cy + 1.2)) <= rad and cv.get(x, y) == TRANSPARENT:
                cv.px(x, y, c("ink", 0))

    for y in range(5, 28):
        for x in range(4, 28):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            if d <= rad:
                if d > rad - 1.1:
                    cv.px(x, y, c("kuro", 0))
                elif d > rad - 2.3:
                    # Riveted iron shield rim
                    cv.px(x, y, c("steel", 5 if (dx + dy < 0) else 2))
                elif d <= 3.6:
                    # Central hammered steel shield boss (umbe)
                    if d > 2.8:
                        cv.px(x, y, c("kuro", 1))
                    elif dx < -0.3 and dy < -0.3:
                        cv.px(x, y, c("white", 6) if d < 1.8 else c("steel", 6))
                    elif dx + dy < 1.2:
                        cv.px(x, y, c("steel", 4))
                    else:
                        cv.px(x, y, c("steel", 2))
                else:
                    # Quartered / pinwheel crimson & ivory painted wooden planks!
                    quad = ((dx >= 0) ^ (dy >= 0))
                    plank_seam = (int(abs(x)) % 4 == 0)
                    lit = (dx + dy < 0)
                    if quad:
                        col = c("red", 1) if plank_seam else c("red", 4 if lit else 3)
                    else:
                        col = c("cream", 2) if plank_seam else c("cream", 6 if lit else 4)
                    cv.px(x, y, col)

    # 4 brass mounting rivets around shield boss + 8 steel rim rivets
    for rx, ry in ((12, 16), (19, 16), (15, 13), (16, 20)):
        cv.px(rx, ry, c("yellow", 4))
    for ang in range(0, 360, 45):
        rad_a = math.radians(ang)
        rx = int(round(cx + (rad - 1.6) * math.cos(rad_a)))
        ry = int(round(cy + (rad - 1.6) * math.sin(rad_a)))
        cv.px(rx, ry, c("steel", 6 if ang in (135, 180, 225, 270) else 4))

    return cv


# ---------------------------------------------------------------------------
# 17. sn-f18-in-wall-stag-trophy (2x2 = 32x32, wall_mounted, hang=True)
# ---------------------------------------------------------------------------

def build_wall_stag_trophy() -> Canvas:
    cv = Canvas(2, 2)  # 32x32

    # Subtle 1px wall shadow offset below plaque
    for y in range(11, 30):
        for x in range(10, 23):
            dx = abs(x - 16)
            max_w = 6 if y < 22 else max(0, 6 - (y - 21))
            if dx <= max_w:
                cv.px(x, y, c("ink", 0))

    # Carved heraldic oak wall plaque (x=9..22, y=10..28)
    for y in range(10, 29):
        max_w = 6 if y < 21 else max(0, 6 - (y - 20))
        for x in range(15 - max_w, 16 + max_w + 1):
            edge = (x in (15 - max_w, 16 + max_w)) or y == 10 or (y >= 21 and x in (15 - max_w + 1, 16 + max_w - 1) and max_w == 0)
            if edge or y == 28:
                cv.px(x, y, c("darkwood", 0))
            elif x == 15 - max_w + 1 or y == 11:
                cv.px(x, y, c("cedar", 5))
            elif x == 16 + max_w - 1:
                cv.px(x, y, c("darkwood", 2))
            else:
                cv.px(x, y, c("wood", 3 if x < 16 else 2))
    # Brass studs on plaque corners
    cv.px(11, 12, c("yellow", 5))
    cv.px(20, 12, c("yellow", 4))
    cv.px(15, 26, c("yellow", 4))

    # Sweeping, multi-tined Great Stag Antlers arcing wide & high (x=1..30, y=2..17)
    tines_left = [
        ((13, 13), (8, 12)),
        ((8, 12), (4, 9)),
        ((4, 9), (2, 4)),
        ((2, 4), (3, 2)),
        # Brow, bez, trez & royal tines!
        ((10, 12), (9, 8)),
        ((7, 11), (6, 6)),
        ((5, 9), (5, 4)),
        ((3, 6), (1, 6)),
    ]
    for (x0, y0), (x1, y1) in tines_left:
        # Left antler + mirrored right antler
        line_px(cv, x0, y0 + 1, x1, y1 + 1, c("cream", 1))
        line_px(cv, x0, y0, x1, y1, c("cream", 5))
        cv.px(x1, y1, c("white", 6))

        rx0, rx1 = 31 - x0, 31 - x1
        line_px(cv, rx0, y0 + 1, rx1, y1 + 1, c("cream", 1))
        line_px(cv, rx0, y0, rx1, y1, c("cream", 4))
        cv.px(rx1, y1, c("white", 6))

    # Antler pedicle burrs on forehead
    cv.rect(12, 12, 14, 14, c("cedar", 5))
    cv.rect(17, 12, 19, 14, c("cedar", 4))

    # Pricked stag ears (left x=8..12, right x=19..23, y=13..16)
    cv.rect(8, 13, 12, 15, c("cha", 4))
    cv.px(9, 14, c("cream", 5))
    cv.rect(19, 13, 23, 15, c("cha", 3))
    cv.px(21, 14, c("cream", 4))

    # Sculpted 3/4 noble stag neck & head projecting forward (x=11..20, y=13..25)
    # Thick winter neck ruff (y=19..25)
    draw_fur_patch(cv, 15, 22, 4, 3, ramp="cream", base_i=4, hi_i=6, sh_i=1, seed=4)
    # Stag skull, brow & tapered muzzle (y=13..22)
    cv.rect(12, 13, 19, 19, c("cha", 4))
    cv.vline(12, 14, 19, c("cha", 6))
    cv.vline(18, 14, 19, c("cha", 2))
    # Tapered snout projecting forward (x=13..18, y=18..23)
    cv.rect(13, 18, 18, 22, c("cha", 5))
    cv.vline(15, 15, 21, c("cha", 6))  # sunlit nasal bridge
    cv.rect(14, 21, 17, 23, c("cream", 5))
    # Dark expressive eyes & glossy black nose
    cv.px(12, 16, c("kuro", 0))
    cv.px(18, 16, c("kuro", 0))
    cv.rect(14, 21, 17, 22, c("kuro", 0))
    cv.px(14, 21, c("steel", 5))

    return cv


# ---------------------------------------------------------------------------
# 18. sn-f18-in-wall-raven-banner (2x3 = 32x48, wall_mounted, hang=True)
# ---------------------------------------------------------------------------

def build_wall_raven_banner() -> Canvas:
    cv = Canvas(2, 3)  # 32x48

    # Top wrought-iron spear-tipped hanging rod & wall brackets (x=2..30, y=3..6)
    cv.hline(3, 29, 4, c("steel", 5))
    cv.hline(3, 29, 5, c("kuro", 1))
    # Spear-point iron finials & brass rings at ends
    cv.rect(1, 3, 4, 6, c("steel", 4))
    cv.px(0, 4, c("steel", 6))
    cv.px(4, 4, c("yellow", 5))
    cv.rect(28, 3, 31, 6, c("steel", 3))
    cv.px(31, 4, c("steel", 5))
    cv.px(27, 4, c("yellow", 4))
    # 4 crimson hanging loops over iron rod
    for lx in (7, 12, 18, 23):
        cv.rect(lx, 3, lx + 2, 7, c("red", 4))
        cv.px(lx, 3, c("yellow", 4))

    # Main crimson-and-cream wool banner cloth with swallowtail V-point hem (x=6..26, y=6..42)
    for y in range(6, 43):
        # Taper to V-point below y=33
        indent = 0 if y <= 33 else (y - 33)
        x0 = 6 + indent
        x1 = 26 - indent
        if x0 >= x1:
            continue
        # Wall drop shadow 1px to right
        cv.px(x1, y + 1, c("ink", 0))
        for x in range(x0, x1):
            # Cloth fold shading
            fold = -1 if x in (11, 20) else (1 if x in (9, 16) else 0)
            if x in (x0, x1 - 1):
                col = c("red", 0)
            elif x in (x0 + 1, x1 - 2) or (y > 33 and x in (x0 + 2, x1 - 3)):
                # Cream-and-gold Nordic border trim!
                col = c("yellow", 4) if (x + y) % 3 == 0 else c("cream", 5)
            elif y in (6, 7):
                col = c("red", 2)
            elif y == 8:
                col = c("yellow", 4 if x % 2 == 0 else 2)
            else:
                v = max(1, min(5, 3 + fold))
                col = c("red", v)
            cv.px(x, y, col)

    # Cream woven shield/medallion field in banner center (cx=15.5, cy=20.5, rx=5.8, ry=8.5)
    for y in range(12, 30):
        for x in range(10, 22):
            d = math.hypot((x - 15.5) / 5.8, (y - 20.5) / 8.5)
            if d <= 1.0:
                if d > 0.84:
                    cv.px(x, y, c("yellow", 3))
                else:
                    cv.px(x, y, c("cream", 6 if (x + y) < 35 else 4))

    # Iconic spread-winged Odin's Raven emblem (`Hrafnsmerki`) in kuro[0..4]!
    raven_rows = [
        (14, [(14, 16)]),                                      # head & hooked beak left
        (15, [(13, 17)]),                                      # beak + crown
        (16, [(15, 17)]),                                      # neck
        (17, [(11, 13), (14, 18), (19, 21)]),                  # arched wing shoulders
        (18, [(10, 22)]),                                      # full spread wingspan
        (19, [(10, 13), (14, 18), (19, 22)]),                  # primary feathers
        (20, [(11, 13), (14, 18), (19, 21)]),                  # secondary feathers + body
        (21, [(12, 13), (14, 18), (19, 20)]),                  # wingtips + body
        (22, [(14, 18)]),                                      # lower body
        (23, [(13, 15), (17, 19)]),                            # talons
        (24, [(15, 17)]),                                      # tail base
        (25, [(14, 18)]),                                      # fanned tail feathers
        (26, [(14, 15), (16, 17), (17, 18)]),                  # forked tail tips
    ]
    for ry, spans in raven_rows:
        for sx0, sx1 in spans:
            for rx in range(sx0, sx1):
                # Subtle slate-blue feather sheen on upper-left wing & head
                sheen = (ry in (14, 18) and rx in (11, 12, 15))
                cv.px(rx, ry, c("kuro", 3 if sheen else 0))
    # Fierce golden raven eye!
    cv.px(15, 15, c("yellow", 5))

    # Knotted gold & cream wool fringe tassels hanging along the V-hem (y=35..46)
    for dx in range(-8, 9, 3):
        tx = 16 + dx
        hem_y = 42 - abs(dx)
        cv.px(tx, hem_y, c("yellow", 4))
        cv.px(tx, hem_y + 1, c("cream", 6))
        cv.px(tx, hem_y + 2, c("cream", 4))
        if dx == 0:
            # Extra central braided gold tassel at bottom tip (y=42..46)
            cv.rect(15, 42, 17, 46, c("yellow", 4))
            cv.px(15, 43, c("yellow", 5))
            cv.px(16, 45, c("cream", 5))

    return cv


# ---------------------------------------------------------------------------
# Assemble all 18 pieces & publish
# ---------------------------------------------------------------------------

def main() -> None:
    items = [
        {
            "id": "sn-f18-in-carved-log-wall",
            "name": "북방 통나무 조각 내벽",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["snow-north", "indoor", "wall", "log", "nordic", "mead-hall"],
            "description": "북방 노르드 매듭문양 프리즈와 맞물림 통나무 모서리가 조각된 4x3 소나무 통나무 내벽.",
            "canvas": build_carved_log_wall(),
        },
        {
            "id": "sn-f18-in-frost-stone-wall",
            "name": "설원 성채 화강암 내벽",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["snow-north", "indoor", "wall", "stone", "granite", "torch"],
            "description": "참나무 기둥과 횃불 쇠고리 촛대가 달린 4x3 설원 성채 화강암 블록 내벽.",
            "canvas": build_frost_stone_wall(),
        },
        {
            "id": "sn-f18-in-jarl-wolf-throne",
            "name": "족장 늑대모피 참나무 왕좌",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["snow-north", "indoor", "throne", "jarl", "wolf-pelt", "mead-hall"],
            "description": "용머리 조각 기둥과 황동 장식 위에 겨울 회색·흰 늑대 모피를 걸친 3x3 북방 족장 참나무 왕좌.",
            "canvas": build_jarl_wolf_throne(),
        },
        {
            "id": "sn-f18-in-longhouse-firepit",
            "name": "미드홀 중앙 석조 장작 화로",
            "type": "low_furniture",
            "w": 4,
            "h": 3,
            "tags": ["snow-north", "indoor", "firepit", "hearth", "mead-hall", "light"],
            "description": "직사각형 화강암 연석 안에 타오르는 장작불과 무쇠 꼬치구이 틀이 놓인 4x3 미드홀 중앙 화로.",
            "canvas": build_longhouse_firepit(),
        },
        {
            "id": "sn-f18-in-viking-feast-table",
            "name": "연회장 통나무 만찬 식탁",
            "type": "low_furniture",
            "w": 5,
            "h": 3,
            "tags": ["snow-north", "indoor", "table", "feast", "mead-hall", "tavern"],
            "description": "통멧돼지 구이 은쟁반, 빵, 치즈, 거품 넘치는 벌꿀주 잔과 모피 벤치가 함께 놓인 5x3 연회장 만찬 식탁.",
            "canvas": build_viking_feast_table(),
        },
        {
            "id": "sn-f18-in-mead-cask-rack",
            "name": "벌꿀주 미드 대형 오크통 선반",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["snow-north", "indoor", "barrel", "mead", "rack", "tavern"],
            "description": "황동 꼭지가 박힌 대형 참나무 벌꿀주(미드) 오크통 4개를 2단으로 거치한 4x3 목조 선반.",
            "canvas": build_mead_cask_rack(),
        },
        {
            "id": "sn-f18-in-antler-brazier-stand",
            "name": "사슴뿔 철제 촛대 화로",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": ["snow-north", "indoor", "brazier", "antler", "candle", "light"],
            "description": "무쇠 삼각 기둥 위에 엘크 사슴뿔 왕관과 수지 양초·숯불 화반을 얹은 2x3 조명 화로.",
            "canvas": build_antler_brazier_stand(),
        },
        {
            "id": "sn-f18-in-fur-draped-bunk",
            "name": "곰가죽 침낭 목조 침대",
            "type": "low_furniture",
            "w": 3,
            "h": 3,
            "tags": ["snow-north", "indoor", "bed", "fur", "bunk", "inn"],
            "description": "붉은 격자 양모 담요와 두툼한 갈색 곰가죽 모피를 덮은 3x3 북방 소나무 침대.",
            "canvas": build_fur_draped_bunk(),
        },
        {
            "id": "sn-f18-in-nordic-warp-loom",
            "name": "북방 수직 양모 베틀",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["snow-north", "indoor", "loom", "wool", "craft", "tapestry"],
            "description": "돌 추(워프 웨이트)가 매달린 날실 위에 적·백·남색 기하학 양모 태피스트리를 짜는 3x3 북방 수직 베틀.",
            "canvas": build_nordic_warp_loom(),
        },
        {
            "id": "sn-f18-in-cauldron-cooking-hearth",
            "name": "여관 벽난로와 스튜 무쇠솥",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["snow-north", "indoor", "fireplace", "hearth", "cauldron", "tavern"],
            "description": "아치형 화강암 벽난로 속 장작불 위에 보글보글 끓는 사슴고기 스튜 무쇠솥이 걸린 4x3 여관 조리 화덕.",
            "canvas": build_cauldron_cooking_hearth(),
        },
        {
            "id": "sn-f18-in-skald-harp-seat",
            "name": "음유시인 스칼드 하프와 의자",
            "type": "low_furniture",
            "w": 2,
            "h": 2,
            "tags": ["snow-north", "indoor", "harp", "lyre", "stool", "mead-hall"],
            "description": "황동 장식 삼각 목조 하프(리라)와 양털 방석 의자가 나란히 놓인 2x2 음유시인 스칼드 석.",
            "canvas": build_skald_harp_seat(),
        },
        {
            "id": "sn-f18-in-tavern-stein-bar",
            "name": "설원 주점 통나무 카운터",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": ["snow-north", "indoor", "counter", "bar", "tavern", "mead"],
            "description": "거품 가득한 나무 맥주잔(스타인), 오크 소형 술통, 과실주 병 선반이 갖춰진 4x2 설원 주점 통나무 카운터.",
            "canvas": build_tavern_stein_bar(),
        },
        {
            "id": "sn-f18-in-pelt-iron-chest",
            "name": "모피 담요 철장식 궤짝",
            "type": "container",
            "w": 2,
            "h": 2,
            "tags": ["snow-north", "indoor", "chest", "container", "fur", "storage"],
            "description": "무쇠 띠와 황동 자물쇠로 보강한 소나무 궤짝 뚜껑 위에 흰 겨울 모피 담요를 접어 올린 2x2 보관함.",
            "canvas": build_pelt_iron_chest(),
        },
        {
            "id": "sn-f18-in-tallow-candelabra",
            "name": "주철 세갈래 촛대",
            "type": "tall_furniture",
            "w": 1,
            "h": 3,
            "tags": ["snow-north", "indoor", "candelabra", "candle", "iron", "light"],
            "description": "세 갈래 단조 철제 팔 위에 수지 양초 세 자루가 타오르는 1x3 바닥형 주철 촛대.",
            "canvas": build_tallow_candelabra(),
        },
        {
            "id": "sn-f18-in-woven-nordic-rug",
            "name": "북방 기하학 양모 카펫",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": ["snow-north", "indoor", "rug", "carpet", "wool", "nordic"],
            "description": "양끝에 크림색 양모 술(프린지)이 달리고 적·남·백색 북방 기하학 다이아몬드 문양을 직조한 3x2 실내 양모 카펫.",
            "canvas": build_woven_nordic_rug(),
        },
        {
            "id": "sn-f18-in-wall-roundshield-axes",
            "name": "벽걸이 원형방패와 쌍도끼",
            "type": "wall_mounted",
            "w": 2,
            "h": 2,
            "hang": True,
            "tags": ["snow-north", "indoor", "wall-mounted", "shield", "axes", "viking"],
            "description": "적·백 4분할 원형 방패와 강철 보스 뒤로 수염날 쌍도끼 두 자루를 교차해 건 2x2 벽장식.",
            "canvas": build_wall_roundshield_axes(),
        },
        {
            "id": "sn-f18-in-wall-stag-trophy",
            "name": "벽걸이 대왕사슴 뿔 헌팅트로피",
            "type": "wall_mounted",
            "w": 2,
            "h": 2,
            "hang": True,
            "tags": ["snow-north", "indoor", "wall-mounted", "trophy", "stag", "antler"],
            "description": "참나무 문장 방패판 위에 웅장하게 뻗은 대왕사슴 뿔과 두상을 올린 2x2 벽걸이 헌팅 트로피.",
            "canvas": build_wall_stag_trophy(),
        },
        {
            "id": "sn-f18-in-wall-raven-banner",
            "name": "북방 까마귀 문장 벽 깃발",
            "type": "wall_mounted",
            "w": 2,
            "h": 3,
            "hang": True,
            "tags": ["snow-north", "indoor", "wall-mounted", "banner", "raven", "clan"],
            "description": "창촉 무쇠 걸이봉 아래 진홍·크림색 제비꼬리 양모 자락에 날개 편 검은 까마귀 문장을 새긴 2x3 벽 깃발.",
            "canvas": build_wall_raven_banner(),
        },
    ]

    verify_and_publish(worker_id="a12", theme_slug="snow-north", built_items=items)


if __name__ == "__main__":
    main()
