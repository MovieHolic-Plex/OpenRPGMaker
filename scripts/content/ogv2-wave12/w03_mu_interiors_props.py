#!/usr/bin/env python3
"""Wave 12 Worker W03 — murim-wuxia Interiors & Guild Props (12 pieces).

Authors 12 authentic 3/4 top-down Wuxia indoor furniture & props strictly locked
to `fable-city.json` (zero pure black, binary alpha, crisp 30-40% 3/4 top planes,
material-colored contours, opaque bottom-right drop shadows), verifies via
`_pal.verify_and_publish`, and renders `/tmp/preview_w03.png` at 3x scale.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import Canvas, TRANSPARENT, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Shared Pixel-Art Sculpting Helpers
# ---------------------------------------------------------------------------

def ellipse_ring(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    col_tl: tuple[int, int, int, int],
    col_br: tuple[int, int, int, int],
    thickness: float = 1.25,
) -> None:
    """Draw a 3/4 shaded elliptical rim (top-left lit, bottom-right shaded)."""
    if rx <= 0 or ry <= 0:
        return
    inner_rx = max(0.5, rx - thickness)
    inner_ry = max(0.5, ry - thickness)
    for y in range(max(0, int(cy - ry - 2)), min(cv.h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(cv.w, int(cx + rx + 3))):
            d_out = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            d_in = ((x - cx) / inner_rx) ** 2 + ((y - cy) / inner_ry) ** 2
            if d_out <= 1.0 and d_in >= 1.0:
                cv.px(x, y, col_tl if (x - cx) + (y - cy) * 1.4 < 0 else col_br)


def line_px(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    col: tuple[int, int, int, int],
) -> None:
    """Integer Bresenham line."""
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


def cast_oval_shadow(cv: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Opaque bottom-right elliptical contact shadow on transparent pixels only."""
    sc = c("asphalt", 0)
    for y in range(max(0, int(cy - ry - 1)), min(cv.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(cv.w, int(cx + rx + 2))):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                if cv.get(x, y)[3] == 0:
                    cv.px(x, y, sc)


def draw_drum_stool(cv: Canvas, cx: int, ty: int, back_only: bool = False) -> None:
    """Sculpt a 3/4 carved rosewood drum stool (원돈) with crimson silk cushion."""
    if not back_only:
        cast_oval_shadow(cv, cx + 1.0, ty + 10.5, 5.2, 2.3)
    # Barrel body (y = ty+2 .. ty+10)
    h_body = 6 if back_only else 9
    for dy in range(2, 2 + h_body):
        y = ty + dy
        bulge = 4.6 if 4 <= dy <= 7 else 4.0
        for dx in range(-5, 6):
            if abs(dx) <= bulge:
                # Drum lattice cutout window on front stools
                if not back_only and 5 <= dy <= 7 and abs(dx) in (0, 1):
                    cv.px(cx + dx, y, c("darkwood", 0))
                    continue
                if abs(dx) >= bulge - 0.8:
                    col = c("darkwood", 1)
                elif dx <= -2:
                    col = c("wood", 4)
                elif dx <= 1:
                    col = c("wood", 3)
                else:
                    col = c("darkwood", 2)
                cv.px(cx + dx, y, col)
    if not back_only:
        # Gold nail-head studs below rim
        for dx in (-3, 0, 3):
            cv.px(cx + dx, ty + 4, c("yellow", 3))
        # Bottom ring foot
        cv.hline(cx - 3, cx + 4, ty + 10, c("darkwood", 1))
    # 3/4 Top wood rim + Crimson brocade pad
    cv.ellipse_fill(cx, ty + 2, 4.6, 2.4, c("darkwood", 1))
    cv.ellipse_fill(cx, ty + 1.8, 3.8, 1.9, c("wood", 5))
    cv.ellipse_fill(cx, ty + 1.5, 3.1, 1.4, c("red", 2))
    cv.ellipse_fill(cx - 0.6, ty + 1.2, 2.0, 0.9, c("red", 4))
    cv.px(cx, ty + 1, c("yellow", 4))


# ---------------------------------------------------------------------------
# 1. mu-w12-in-banquet-roundtable (low_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------

def build_banquet_roundtable() -> dict:
    cv = Canvas(4, 3)  # 64x48

    # 2 Back stools tucked partially behind table
    draw_drum_stool(cv, 19, 2, back_only=True)
    draw_drum_stool(cv, 45, 2, back_only=True)

    # 2 Side stools (left & right)
    draw_drum_stool(cv, 6, 17, back_only=False)
    draw_drum_stool(cv, 57, 17, back_only=False)

    # Table central pedestal shadow & carved rosewood pedestal legs
    cast_oval_shadow(cv, 33.0, 36.5, 19.5, 7.0)
    # Carved pedestal column + 4 lion-paw struts under table
    cv.rect(26, 31, 38, 39, c("darkwood", 2))
    cv.vline(26, 31, 39, c("darkwood", 0))
    cv.vline(37, 31, 39, c("darkwood", 0))
    cv.vline(28, 32, 38, c("wood", 4))
    # Lion-paw splayed feet
    for fx, dir_x in ((21, -1), (42, 1)):
        cv.rect(fx - 2, 36, fx + 3, 40, c("darkwood", 2))
        cv.hline(fx - 2, fx + 3, 36, c("wood", 4))
        cv.hline(fx - 3, fx + 4, 39, c("darkwood", 0))
        cv.px(fx + dir_x, 38, c("yellow", 3))

    # Grand 3/4 Round Table Apron (front skirt thickness y=20..34)
    tcx, tcy, trx, try_ = 32.0, 19.5, 22.5, 11.8
    for d_apron in range(5, 0, -1):
        for y in range(int(tcy), int(tcy + try_ + d_apron + 2)):
            for x in range(int(tcx - trx - 1), int(tcx + trx + 2)):
                v = ((x - tcx) / trx) ** 2 + ((y - (tcy + d_apron)) / try_) ** 2
                if v <= 1.0:
                    if d_apron == 5 or abs(x - tcx) > trx - 1.2:
                        col = c("darkwood", 0)
                    elif d_apron == 3 and (x + y) % 5 == 0:
                        col = c("yellow", 3)  # brass fretwork studs along apron
                    elif x < tcx - 5:
                        col = c("darkwood", 3)
                    else:
                        col = c("darkwood", 2)
                    cv.px(x, y, col)

    # Crisp 3/4 Top Plane of Rosewood Banquet Table (24px tall ellipse!)
    cv.ellipse_fill(tcx, tcy, trx, try_, c("darkwood", 1))
    cv.ellipse_fill(tcx, tcy, trx - 1.1, try_ - 0.9, c("wood", 4))
    ellipse_ring(cv, tcx, tcy, trx - 1.1, try_ - 0.9, c("wood", 6), c("wood", 3), 1.3)
    # Warm lacquered inner tabletop field with subtle concentric wood grain
    cv.ellipse_fill(tcx, tcy + 0.2, trx - 2.6, try_ - 1.8, c("cha", 4))
    cv.ellipse_fill(tcx - 2.0, tcy - 0.8, trx - 6.0, try_ - 3.6, c("cha", 5))
    ellipse_ring(cv, tcx, tcy + 0.2, trx - 3.2, try_ - 2.2, c("aka", 3), c("darkwood", 3), 1.0)

    # 6 Individual Place Settings (porcelain bowls + chopsticks) around outer ring
    settings = [
        (21, 10), (42, 10),   # back 2
        (13, 19), (50, 19),   # side 2
        (22, 28), (41, 28),   # front 2
    ]
    for sx, sy in settings:
        cv.rect(sx - 1, sy, sx + 2, sy + 2, c("coolwhite", 2))
        cv.rect(sx - 1, sy - 1, sx + 2, sy + 1, c("white", 6))
        cv.px(sx, sy, c("blue", 3))
        # Pair of ivory chopsticks beside bowl
        cv.vline(sx + 3, sy - 1, sy + 2, c("cream", 5))

    # Central Raised Lazy-Susan Turntable (회전 원판, rx=13.5, ry=6.8)
    lcx, lcy, lrx, lry = 32.0, 18.5, 13.5, 6.8
    cv.ellipse_fill(lcx + 0.5, lcy + 1.5, lrx, lry, c("darkwood", 1))  # turntable drop rim
    cv.ellipse_fill(lcx, lcy, lrx, lry, c("aka", 2))
    cv.ellipse_fill(lcx, lcy, lrx - 1.0, lry - 0.8, c("aka", 4))
    ellipse_ring(cv, lcx, lcy, lrx - 0.8, lry - 0.6, c("yellow", 4), c("straw", 2), 1.1)

    # --- Dish 1 (Center-Front): Glazed Roast Peking Duck (북경오리) ---
    dcx, dcy = 32, 20
    cv.ellipse_fill(dcx, dcy + 0.8, 5.2, 2.8, c("darkwood", 1))
    cv.ellipse_fill(dcx, dcy, 5.0, 2.6, c("white", 5))
    ellipse_ring(cv, dcx, dcy, 5.0, 2.6, c("white", 6), c("blue", 3), 1.0)
    # Garnish cucumber greens
    for gx, gy in ((dcx - 3, dcy + 1), (dcx + 3, dcy + 1), (dcx - 2, dcy - 1)):
        cv.px(gx, gy, c("green", 3))
    # Plump golden-amber roast duck body + drumstick + glazed highlight
    cv.ellipse_fill(dcx, dcy - 0.5, 3.4, 1.9, c("red", 2))
    cv.ellipse_fill(dcx - 0.3, dcy - 0.8, 2.8, 1.5, c("orange", 3))
    cv.rect(dcx - 2, dcy - 2, dcx + 1, dcy, c("orange", 4))
    cv.px(dcx - 1, dcy - 2, c("yellow", 5))  # crispy skin specular gleam
    cv.rect(dcx + 2, dcy - 2, dcx + 4, dcy, c("orange", 3))  # neck/drumstick curve

    # --- Dish 2 (Left): Bamboo Steamer of Pleated Dumplings (만두 찜기) ---
    mcx, mcy = 23, 16
    cv.ellipse_fill(mcx, mcy + 1.2, 4.0, 2.3, c("wood", 2))
    cv.ellipse_fill(mcx, mcy, 3.8, 2.2, c("cedar", 4))
    ellipse_ring(cv, mcx, mcy, 3.8, 2.2, c("cedar", 6), c("cedar", 2), 1.1)
    cv.ellipse_fill(mcx, mcy, 2.7, 1.4, c("straw", 2))
    # 4 plump white xiaolongbao buns
    for bx, by in ((mcx - 1, mcy - 1), (mcx + 1, mcy - 1), (mcx - 2, mcy), (mcx + 1, mcy)):
        cv.rect(bx, by, bx + 2, by + 2, c("white", 6))
        cv.px(bx + 1, by + 1, c("cream", 4))

    # --- Dish 3 (Right-Back): Jingdezhen Blue-and-White Wine Flagon (청화백자 술병) ---
    wx, wy = 39, 15
    # Bulbous shadow
    cv.rect(wx - 1, wy + 1, wx + 4, wy + 3, c("aka", 1))
    # Vase belly
    cv.ellipse_fill(wx + 1.0, wy, 2.6, 2.2, c("coolwhite", 3))
    cv.ellipse_fill(wx + 0.6, wy - 0.3, 2.0, 1.8, c("white", 6))
    # Cobalt-blue floral belly band
    cv.hline(wx - 1, wx + 3, wy, c("blue", 3))
    cv.px(wx, wy + 1, c("blue", 4))
    cv.px(wx + 2, wy - 1, c("blue", 2))
    # Slender neck + flared lip + crimson silk stopper
    cv.rect(wx, wy - 4, wx + 2, wy - 1, c("white", 5))
    cv.px(wx + 1, wy - 3, c("blue", 3))
    cv.hline(wx, wx + 2, wy - 5, c("red", 3))
    # Two small blue-and-white wine cups beside flagon
    for cx_cup, cy_cup in ((wx + 4, wy + 1), (wx - 3, wy - 1)):
        cv.rect(cx_cup, cy_cup, cx_cup + 2, cy_cup + 2, c("white", 6))
        cv.px(cx_cup + 1, cy_cup + 1, c("blue", 3))

    # --- Dish 4 (Back-Center): Jade Plate of Braised Delicacies & Greens ---
    jcx, jcy = 31, 14
    cv.ellipse_fill(jcx, jcy, 3.5, 1.9, c("teal", 4))
    cv.ellipse_fill(jcx, jcy, 2.3, 1.2, c("foliage", 4))
    cv.px(jcx - 1, jcy, c("red", 3))
    cv.px(jcx + 1, jcy, c("orange", 4))

    # 2 Foreground Stools overlapping front table edge in 3/4 depth!
    draw_drum_stool(cv, 19, 34, back_only=False)
    draw_drum_stool(cv, 45, 34, back_only=False)

    return {
        "id": "mu-w12-in-banquet-roundtable",
        "name": "무림맹 연회 회전 대원탁",
        "type": "low_furniture",
        "w": 4,
        "h": 3,
        "tags": ["murim", "indoor", "banquet", "table", "food", "feast"],
        "description": "무림맹 연회 회전 대원탁(북경오리·만두·청화백자 술병·둥근 걸상 6개)",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 2. mu-w12-in-pill-alchemy-stove (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_pill_alchemy_stove() -> dict:
    cv = Canvas(3, 3)  # 48x48

    # 1. Octagonal Stone Bagua Dais (팔괘 석단, x=4..41, y=31..45)
    # Contact shadow for dais & fan
    cv.drop_shadow(7, 43, 45, 47)
    cv.drop_shadow(41, 37, 46, 45)

    # Octagonal stone hearth polygon
    for y in range(31, 45):
        if y < 35:
            inset = 35 - y + 3
        elif y > 39:
            inset = max(3, y - 39 + 2)
        else:
            inset = 3
        x0, x1 = 3 + inset, 42 - inset
        for x in range(x0, x1):
            if y >= 40:
                # Stepped front stone vertical face
                if y == 44 or x == x0 or x == x1 - 1:
                    col = c("ibushi", 0)
                elif y == 40:
                    col = c("ibushi", 5)
                elif (x - x0) % 7 == 0:
                    col = c("ibushi", 1)
                else:
                    col = c("ibushi", 3 if x < 23 else 2)
            else:
                # 3/4 Top plane of Bagua hearth
                if y == 31 or x == x0 or x == x1 - 1:
                    col = c("ibushi", 1)
                elif y == 32:
                    col = c("ibushi", 5)
                else:
                    col = c("ibushi", 4 if (x + y) % 9 != 0 else 3)
            cv.px(x, y, col)

    # Engraved golden-bronze Bagua trigram bars & inner ring on stone dais top
    ellipse_ring(cv, 22.0, 35.5, 13.5, 3.6, c("straw", 3), c("straw", 1), 1.0)
    for bx in (9, 13, 30, 34):
        cv.hline(bx, bx + 3, 35, c("straw", 3))
        cv.hline(bx, bx + 3, 37, c("straw", 2))

    # Warm orange-red firelight spill onto stone hearth in front of firebox
    cv.ellipse_fill(22.0, 36.5, 5.5, 2.0, c("orange", 2))
    cv.ellipse_fill(22.0, 36.2, 3.5, 1.3, c("orange", 4))
    # Bronze ash pan with glowing red elixir coals under belly
    cv.ellipse_fill(22.0, 35.5, 4.2, 1.6, c("soil", 1))
    cv.px(21, 35, c("red", 4))
    cv.px(23, 35, c("yellow", 4))
    cv.px(22, 36, c("orange", 4))

    # 2. Three Heavy Beast-Claw Tripod Legs (삼족)
    # Rear center leg
    cv.rect(20, 30, 24, 35, c("soil", 1))
    # Front-left & front-right curved bronze legs
    for lx, side in ((11, -1), (30, 1)):
        for dy in range(9):
            sx = lx + (side if dy > 5 else 0)
            cv.rect(sx, 29 + dy, sx + 4, 30 + dy, c("soil", 1))
            cv.px(sx + (1 if side < 0 else 2), 29 + dy, c("straw", 3))
            cv.px(sx + (0 if side < 0 else 3), 29 + dy, c("midori", 1))
        # Claw foot pad
        cv.rect(lx + side - 1, 37, lx + side + 4, 39, c("straw", 2))
        cv.px(lx + side, 37, c("yellow", 4))

    # 3. Two Curved Bronze Ear Handles (쌍이 손잡이)
    for hx0, hx1, side in ((6, 11, -1), (33, 38, 1)):
        cv.outline_box(hx0, 13, hx1, 23, c("straw", 3), c("midori", 0))
        cv.rect(hx0 + 2 if side < 0 else hx0 + 1, 15, hx1 - 1 if side < 0 else hx1 - 2, 21, TRANSPARENT)
        cv.vline(hx0 + 1 if side < 0 else hx1 - 2, 14, 22, c("yellow", 4) if side < 0 else c("straw", 2))

    # 4. Bulbous Bronze Pill Cauldron Belly (구름 문양 청동로, cx=22, y=13..32)
    for y in range(13, 33):
        t = (y - 13) / 19.0
        rx = 10.5 + math.sin(t * math.pi) * 3.2
        x0, x1 = int(round(22.0 - rx)), int(round(22.0 + rx))
        for x in range(x0, x1 + 1):
            nx = (x - 22.0) / max(1.0, rx)
            if x == x0 or x == x1 or y == 32:
                col = c("midori", 0)
            elif nx < -0.55:
                col = c("midori", 3)
            elif nx < -0.15:
                col = c("straw", 4) if y < 23 else c("midori", 4)
            elif nx < 0.35:
                col = c("straw", 3) if (x + y) % 5 != 0 else c("midori", 3)
            elif nx < 0.72:
                col = c("soil", 2)
            else:
                col = c("midori", 1)
            cv.px(x, y, col)

    # Embossed Bronze Cloud Scrolls (구름 문양) + 3/4 Curved Waist Band!
    for x in range(10, 35):
        nx = (x - 22.0) / 12.5
        cy_band = 18 + int(round(math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx))) * 2.2))
        cv.px(x, cy_band, c("soil", 1))
        cv.px(x, cy_band + 1, c("straw", 4) if nx < 0.35 else c("straw", 2))
    # Swirling auspicious cloud motifs
    cloud_pts = [
        (12, 16), (13, 15), (14, 15), (15, 16), (14, 17),
        (29, 16), (30, 15), (31, 15), (32, 16), (30, 17),
        (12, 23), (13, 22), (14, 23), (13, 24),
        (30, 23), (31, 22), (32, 23), (31, 24),
    ]
    for cxp, cyp in cloud_pts:
        cv.px(cxp, cyp, c("yellow", 4) if cxp < 24 else c("straw", 4))

    # Bagua bronze medallion above firebox
    cv.rect(20, 16, 25, 19, c("yellow", 3))
    cv.px(22, 17, c("red", 3))

    # 5. Open Furnace Mouth with Blazing Crimson Elixir Flames (붉은 영약 화염, x=17..27, y=22..30)
    cv.ellipse_fill(22.0, 26.5, 5.5, 4.2, c("kuro", 0))
    ellipse_ring(cv, 22.0, 26.5, 5.5, 4.2, c("straw", 3), c("soil", 1), 1.1)
    # Intense layered crimson -> vermilion -> gold -> white-hot elixir core
    cv.ellipse_fill(22.0, 27.0, 4.2, 3.0, c("red", 2))
    cv.ellipse_fill(22.0, 27.2, 3.4, 2.4, c("red", 4))
    # Flame tongues licking upward inside & slightly out of mouth
    flame_tongues = [
        (20, 24, "red", 4), (22, 23, "orange", 4), (24, 24, "red", 4),
        (21, 25, "orange", 5), (22, 25, "yellow", 5), (23, 25, "orange", 4),
        (20, 26, "orange", 4), (21, 27, "yellow", 5), (22, 27, "white", 6),
        (23, 27, "yellow", 4), (24, 26, "orange", 3),
        (19, 28, "red", 3), (21, 28, "orange", 5), (22, 28, "yellow", 5), (24, 28, "red", 4),
    ]
    for fx, fy, fr, fi in flame_tongues:
        cv.px(fx, fy, c(fr, fi))

    # 6. Crisp 3/4 Octagonal Lid & Top Plane (y=6..15)
    # Wide bronze collar rim
    cv.ellipse_fill(22.0, 13.0, 11.2, 3.8, c("midori", 0))
    cv.ellipse_fill(22.0, 12.6, 10.2, 3.2, c("straw", 3))
    ellipse_ring(cv, 22.0, 12.6, 10.2, 3.2, c("yellow", 4), c("soil", 2), 1.2)
    # Stepped octagonal bronze dome lid top plane
    cv.ellipse_fill(22.0, 10.8, 7.6, 2.8, c("midori", 2))
    cv.ellipse_fill(21.5, 10.4, 6.4, 2.2, c("midori", 4))
    ellipse_ring(cv, 22.0, 10.8, 7.6, 2.8, c("straw", 4), c("midori", 1), 1.0)
    # Crowned Lotus Censer Finial (y=5..9) + mystical crimson-gold elixir vapor wisps
    cv.rect(20, 7, 25, 10, c("straw", 3))
    cv.hline(19, 26, 7, c("yellow", 4))
    cv.rect(21, 5, 24, 7, c("yellow", 5))
    cv.px(22, 4, c("red", 4))
    # Elixir vapor wisps above finial
    for vx, vy, vr, vi in ((20, 3, "pink", 4), (24, 2, "orange", 4), (22, 1, "pink", 5), (25, 1, "cream", 5)):
        cv.px(vx, vy, c(vr, vi))

    # 7. Jade Elixir Gourd on Left of Dais (x=5..10, y=32..39)
    cv.ellipse_fill(7.5, 36.5, 2.4, 2.2, c("teal", 1))
    cv.ellipse_fill(7.2, 36.2, 1.8, 1.7, c("teal", 4))
    cv.rect(7, 33, 9, 35, c("teal", 3))
    cv.px(7, 36, c("teal", 5))
    cv.hline(6, 9, 35, c("red", 3))  # waist red cord
    cv.px(7, 32, c("red", 4))        # stopper

    # 8. Woven Palm/Bamboo Alchemy Fan (부채, x=34..44, y=33..43) leaning on right
    cv.ellipse_fill(39.0, 37.5, 4.6, 3.6, c("wood", 1))
    cv.ellipse_fill(39.0, 37.3, 3.8, 2.9, c("straw", 4))
    cv.ellipse_fill(38.5, 36.8, 2.8, 2.0, c("straw", 5))
    # Woven ribs on fan leaf
    line_px(cv, 36, 39, 41, 35, c("cedar", 3))
    line_px(cv, 37, 40, 42, 36, c("cedar", 3))
    # Bamboo handle + red tassel
    line_px(cv, 35, 40, 33, 43, c("cedar", 4))
    cv.px(33, 44, c("red", 4))

    return {
        "id": "mu-w12-in-pill-alchemy-stove",
        "name": "실내 팔괘 청동 연단로",
        "type": "tall_furniture",
        "w": 3,
        "h": 3,
        "tags": ["murim", "indoor", "alchemy", "cauldron", "pill", "bronze"],
        "description": "실내 팔괘 청동 연단로(구름 문양 삼족 청동로·붉은 영약 화염·부채)",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 3. mu-w12-in-escort-strongbox (low_furniture, 3x2 = 48x32)
# ---------------------------------------------------------------------------

def build_escort_strongbox() -> dict:
    cv = Canvas(3, 2)  # 48x32

    # Opaque ground contact shadows for strongbox & silver crate
    cv.drop_shadow(4, 25, 33, 29)
    cv.drop_shadow(29, 26, 47, 30)

    # --- A. Longmen Escort Bureau Iron-Armored Strongbox (x=2..31, y=4..27) ---
    # 1. Outer iron-bound frame
    cv.outline_box(2, 4, 31, 27, c("darkwood", 2), c("kuro", 0))

    # 2. Crisp 3/4 Top Lid Plane (x=3..30, y=5..14 — 9px visible top = 39% height!)
    cv.rect(3, 5, 30, 14, c("wood", 4))
    cv.hline(3, 30, 5, c("wood", 6))   # bright sunlit top-left wood bevel
    cv.hline(3, 30, 6, c("wood", 5))
    cv.hline(3, 30, 13, c("wood", 5))  # sunlit front lid edge
    # Heavy front lid lip & overhang shadow (y=14..16)
    cv.hline(2, 31, 14, c("kuro", 4))
    cv.hline(2, 31, 15, c("kuro", 0))

    # 3. Front Vertical Face (x=3..30, y=16..26 — darker than top lid for instant 3/4 read!)
    cv.rect(3, 16, 30, 26, c("darkwood", 2))
    # Recessed rosewood front panels
    cv.outline_box(5, 17, 13, 24, c("darkwood", 3), c("darkwood", 0))
    cv.outline_box(20, 17, 28, 24, c("darkwood", 3), c("darkwood", 0))

    # 4. Iron Armor Bands & Corner Brackets (kuro/steel + brass rivets)
    cv.vline(3, 5, 14, c("kuro", 4))
    cv.vline(29, 5, 14, c("kuro", 3))
    cv.vline(3, 16, 26, c("kuro", 3))
    cv.vline(29, 16, 26, c("kuro", 2))
    cv.hline(3, 30, 25, c("kuro", 2))
    # 3 Heavy front-to-back iron reinforcement straps (brighter on top plane, shaded on front face)
    for sx in (6, 15, 24):
        # Top lid strap
        cv.rect(sx, 4, sx + 3, 15, c("kuro", 4))
        cv.vline(sx, 5, 14, c("steel", 5))
        # Front vertical strap
        cv.rect(sx, 16, sx + 3, 27, c("kuro", 2))
        cv.vline(sx, 16, 26, c("kuro", 3))
        for ry in (6, 11, 18, 23):
            cv.px(sx + 1, ry, c("yellow", 4))

    # Iron carrying ring on left cheek
    cv.rect(1, 16, 3, 21, c("steel", 3))
    cv.px(1, 17, c("steel", 5))

    # Sturdy iron feet
    cv.rect(3, 26, 8, 28, c("kuro", 1))
    cv.rect(25, 26, 30, 28, c("kuro", 1))
    cv.hline(4, 7, 26, c("kuro", 3))
    cv.hline(26, 29, 26, c("kuro", 3))

    # 5. Twin Crossed Red Official Escort Paper Seals (주사 봉인 부적) across lid seam & clasp!
    line_px(cv, 10, 7, 15, 14, c("cream", 6))
    line_px(cv, 10, 8, 15, 15, c("red", 4))
    line_px(cv, 22, 7, 17, 14, c("cream", 6))
    line_px(cv, 22, 8, 17, 15, c("red", 4))
    # Seal tails draping below lid seam flanking padlock
    cv.vline(11, 14, 19, c("red", 3))
    cv.px(11, 16, c("cream", 5))
    cv.vline(21, 14, 19, c("red", 3))
    cv.px(21, 16, c("cream", 5))

    # 6. Heavy Brass Escort Padlock (황동 자물쇠) at center clasp (x=13..20, y=15..23)
    cv.outline_box(13, 15, 20, 20, c("straw", 3), c("darkwood", 0))
    cv.rect(14, 18, 19, 23, c("yellow", 4))
    cv.hline(14, 19, 18, c("yellow", 5))
    cv.hline(14, 19, 22, c("yellow", 2))
    cv.px(16, 20, c("darkwood", 0))

    # --- B. Open Wooden Bullion Box Overflowing with Silver Sycee (마제은 상자, x=27..46, y=11..29) ---
    # Slightly overlapping right side of strongbox in foreground 3/4 view
    cv.outline_box(27, 12, 46, 29, c("cedar", 3), c("wood", 1))
    # 3/4 Open Box Top Rim & Red-Silk Lined Interior (y=12..21)
    cv.rect(28, 13, 45, 21, c("red", 1))
    cv.rect(29, 14, 44, 20, c("red", 2))
    # Cedar top rim thickness
    cv.hline(27, 46, 12, c("cedar", 5))
    cv.hline(27, 46, 21, c("cedar", 5))
    cv.vline(27, 12, 22, c("cedar", 5))
    cv.vline(45, 12, 22, c("cedar", 3))
    # Front plank face of crate (y=22..28) with iron corner straps
    cv.rect(28, 22, 45, 28, c("cedar", 3))
    cv.hline(28, 45, 25, c("wood", 2))  # plank seam
    cv.rect(27, 21, 30, 29, c("kuro", 2))
    cv.rect(43, 21, 46, 29, c("kuro", 2))
    cv.px(28, 23, c("yellow", 4))
    cv.px(44, 23, c("yellow", 4))

    # Sculpted Boat-Shaped Silver Sycee Ingots (마제은 / 은원보) piled inside!
    def draw_sycee(sx: int, sy: int, gold: bool = False) -> None:
        """Draw a 5x3 boat-shaped sycee ingot with upturned wings & center boss."""
        if gold:
            c_sh, c_mid, c_hi = c("yellow", 2), c("yellow", 4), c("yellow", 5)
        else:
            c_sh, c_mid, c_hi = c("coolwhite", 1), c("coolwhite", 4), c("white", 6)
        # Boat base
        cv.rect(sx + 1, sy + 1, sx + 4, sy + 3, c_sh)
        cv.hline(sx + 1, sx + 4, sy + 1, c_mid)
        # Upturned boat wings left & right + gleaming center bead
        cv.px(sx, sy, c_hi)
        cv.px(sx, sy + 1, c_mid)
        cv.px(sx + 4, sy, c_mid)
        cv.px(sx + 4, sy + 1, c_sh)
        cv.px(sx + 2, sy, c_hi)

    # Back row of silver sycees
    draw_sycee(29, 13, gold=False)
    draw_sycee(35, 13, gold=False)
    draw_sycee(40, 14, gold=False)
    # Front/top row of silver + 1 imperial gold sycee
    draw_sycee(31, 17, gold=False)
    draw_sycee(38, 17, gold=False)
    draw_sycee(34, 15, gold=True)

    # Escort wooden tally tag hanging off front rim of crate
    cv.vline(36, 21, 24, c("red", 3))
    cv.rect(35, 24, 38, 28, c("cedar", 5))
    cv.px(36, 25, c("red", 2))
    cv.px(36, 26, c("ink", 0))

    return {
        "id": "mu-w12-in-escort-strongbox",
        "name": "용문표국 철갑 봉인 금고궤",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": ["murim", "indoor", "escort", "strongbox", "chest", "silver"],
        "description": "용문표국 철갑 봉인 금고궤와 은자 마蹄銀 상자",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 4. mu-w12-in-hidden-weapon-cabinet (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_hidden_weapon_cabinet() -> dict:
    cv = Canvas(3, 3)  # 48x48

    # Opaque bottom-right shadow
    cv.drop_shadow(7, 43, 46, 47)
    cv.drop_shadow(43, 12, 46, 45)

    # 1. Main Ebony / Dark Rosewood Cabinet Body (x=4..44, y=4..45)
    cv.outline_box(4, 5, 44, 44, c("darkwood", 2), c("darkwood", 0))

    # 2. Crisp 3/4 Top Plane (x=3..45, y=4..12 — sunlit wood[4..5] top vs dark cornice fascia!)
    cv.outline_box(3, 4, 45, 13, c("wood", 4), c("darkwood", 0))
    cv.hline(4, 44, 5, c("wood", 5))   # sunlit back-top edge
    cv.rect(5, 6, 43, 10, c("wood", 3))
    cv.hline(4, 44, 10, c("wood", 5))  # crisp front top edge highlight
    cv.rect(4, 11, 44, 13, c("darkwood", 1))  # shaded cornice front fascia
    # Brass cornice corner clasps
    for cx0 in (4, 41):
        cv.rect(cx0, 5, cx0 + 3, 7, c("yellow", 3))
        cv.rect(cx0, 10, cx0 + 3, 12, c("yellow", 4))

    # Props resting on 3/4 Top Plane with contact shadows (y=2..10):
    cv.rect(9, 8, 20, 10, c("darkwood", 2))
    cv.rect(28, 8, 40, 10, c("darkwood", 2))
    # Left top prop: Tang Sect Brass-Inlaid Mechanism Puzzle Box (기관 상자, x=8..19, y=2..9)
    cv.outline_box(8, 2, 19, 9, c("wood", 3), c("darkwood", 0))
    cv.rect(9, 3, 18, 6, c("wood", 5))
    # Interlocking golden nine-palace mechanism grid on box top & front
    for gx in (11, 14, 16):
        cv.vline(gx, 3, 8, c("yellow", 4))
    cv.hline(9, 18, 4, c("yellow", 4))
    cv.px(13, 6, c("teal", 4))  # jade trigger button
    # Right top props: 2 Sealed Violet & Jade Poison Jars (독단, x=28..39, y=2..9)
    for jx, jramp in ((28, "pink"), (34, "teal")):
        cv.rect(jx, 4, jx + 5, 9, c(jramp, 1))
        cv.rect(jx + 1, 4, jx + 4, 8, c(jramp, 3))
        cv.px(jx + 1, 5, c(jramp, 5))
        cv.hline(jx + 1, jx + 4, 2, c("red", 3))  # red cloth poison stopper
        cv.hline(jx, jx + 5, 3, c("straw", 4))

    # 3. Upper Asymmetric Display Compartments (y=13..32)
    # Outer vertical ebony stiles & center divider
    cv.rect(5, 13, 7, 43, c("darkwood", 2))
    cv.vline(5, 13, 43, c("wood", 3))
    cv.rect(41, 13, 43, 43, c("darkwood", 1))
    cv.rect(23, 13, 25, 32, c("darkwood", 2))
    cv.vline(23, 13, 32, c("wood", 3))

    # --- Left Display Bay (x=7..23, y=13..31): Hidden Blades & Darts (표창·비도) ---
    # Deep crimson-lacquer velvet backing board
    cv.rect(7, 13, 23, 31, c("maple", 1))
    cv.rect(8, 14, 22, 30, c("maple", 2))
    cv.hline(7, 23, 13, c("darkwood", 0))  # upper overhang shadow

    # Two gleaming steel Shuriken / Throwing Stars (표창) at (11, 18) & (18, 17)
    for sx, sy in ((11, 18), (18, 17)):
        cv.px(sx, sy, c("darkwood", 0))      # center hole
        cv.px(sx - 1, sy, c("steel", 5))
        cv.px(sx + 1, sy, c("steel", 4))
        cv.px(sx, sy - 1, c("white", 6))
        cv.px(sx, sy + 1, c("steel", 3))
        cv.px(sx - 2, sy - 1, c("steel", 5))
        cv.px(sx + 2, sy + 1, c("steel", 3))
        cv.px(sx + 1, sy - 2, c("coolwhite", 5))
        cv.px(sx - 1, sy + 2, c("steel", 4))

    # Wooden knife rack at bottom of left bay holding 3 Leaf Throwing Daggers (비도) + Brass Sleeve-Dart Tube
    cv.hline(8, 22, 26, c("wood", 3))
    for dx in (9, 13, 17):
        # Vertical/angled gleaming steel throwing knife blade + red silk cord wrap
        cv.vline(dx, 22, 26, c("white", 6))
        cv.vline(dx + 1, 23, 26, c("steel", 4))
        cv.vline(dx, 26, 29, c("red", 3))
        cv.px(dx, 29, c("yellow", 4))
    # Brass spring-loaded sleeve-arrow cylinder (수전통) on right of bay
    cv.rect(20, 22, 22, 29, c("yellow", 3))
    cv.vline(20, 22, 29, c("yellow", 5))
    cv.px(20, 25, c("kuro", 1))

    # --- Right Display Bay (x=25..41, y=13..31): Two Shelves of Jade Poison Phials & Mechanism Box ---
    cv.rect(25, 13, 41, 31, c("ink", 1))
    # Mid shelf divider at y=22
    cv.hline(25, 41, 22, c("wood", 4))
    cv.hline(25, 41, 23, c("darkwood", 1))

    # Top right shelf (y=14..22): 4 Glowing Jade, Emerald, Cobalt & Crimson Poison Bottles (비취 독병)
    bottles = [
        (26, "teal", 5, "red"),
        (30, "green", 6, "yellow"),
        (34, "blue", 5, "cream"),
        (38, "teal", 6, "red"),
    ]
    for bx, bramp, bh, stopper_r in bottles:
        top_y = 22 - bh
        cv.rect(bx, top_y + 2, bx + 3, 22, c(bramp, 2))
        cv.vline(bx, top_y + 2, 22, c(bramp, 4))
        cv.px(bx + 1, top_y + 3, c(bramp, 5))
        cv.px(bx + 1, top_y + 1, c(bramp, 3))    # narrow bottle neck
        cv.px(bx + 1, top_y, c(stopper_r, 4))     # wax/cork poison stopper

    # Lower right shelf (y=24..31): Centipede/Venom Specimen Jar + Dark Brass Mechanism Box (기관합)
    # Venom specimen glass jar (x=26..31, y=24..31)
    cv.outline_box(26, 25, 31, 31, c("teal", 2), c("teal", 0))
    cv.vline(27, 26, 30, c("green", 4))
    cv.px(28, 27, c("red", 3))   # coiled red-headed centipede/venom core
    cv.px(29, 28, c("red", 2))
    cv.hline(27, 30, 24, c("straw", 4))
    # Brass & Iron Tang Mechanism Box (기관 상자, x=32..40, y=25..31)
    cv.outline_box(32, 25, 40, 31, c("kuro", 2), c("kuro", 0))
    cv.hline(33, 39, 26, c("yellow", 4))
    cv.rect(34, 27, 38, 30, c("straw", 3))
    cv.px(36, 28, c("red", 4))   # ruby spring release stud

    # 4. Lower Poison-Powder Apothecary Drawers (2 rows x 3 cols, y=32..42)
    cv.hline(5, 43, 31, c("wood", 4))
    cv.hline(5, 43, 32, c("darkwood", 0))
    for row_i, dy0 in enumerate((33, 38)):
        for col_i, dx0 in enumerate((7, 19, 31)):
            cv.outline_box(dx0, dy0, dx0 + 10, dy0 + 4, c("wood", 2), c("darkwood", 0))
            cv.hline(dx0 + 1, dx0 + 9, dy0 + 1, c("wood", 3))
            # White bone poison-name tag + tiny brass ring pull
            cv.rect(dx0 + 2, dy0 + 1, dx0 + 4, dy0 + 3, c("cream", 5))
            cv.px(dx0 + 6, dy0 + 2, c("yellow", 4))

    # 5. Carved Bracket Feet & Apron Cutout (y=43..46)
    cv.hline(4, 44, 43, c("darkwood", 1))
    cv.rect(5, 44, 11, 46, c("darkwood", 1))
    cv.rect(37, 44, 43, 46, c("darkwood", 1))
    cv.px(6, 44, c("yellow", 3))
    cv.px(41, 44, c("yellow", 3))

    return {
        "id": "mu-w12-in-hidden-weapon-cabinet",
        "name": "당문 암기·독약 진열 벽장",
        "type": "tall_furniture",
        "w": 3,
        "h": 3,
        "tags": ["murim", "indoor", "tang", "weapon", "poison", "cabinet"],
        "description": "당문 암기·독약 진열 벽장(표창·비도·비취 독병·기관 상자)",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 5. mu-w12-in-calligraphy-wall (wall_mounted, 4x2 = 64x32, hang=True)
# ---------------------------------------------------------------------------

WU_GLYPH = [
    "....1..1..1..",
    "..1111.1..11.",
    ".......1.....",
    ".11111111111.",
    "....1..1.....",
    "..1.11.1.....",
    "..1.1...1....",
    "..1.1...1..1.",
    ".111111..1.1.",
    ".1......11.1.",
    ".........111.",
    "...........1.",
]


def build_calligraphy_wall() -> dict:
    cv = Canvas(4, 2)  # 64x32

    # --- 1. Upper Grand Martial Hall Horizontal Plaque (현판, x=8..56, y=1..10) ---
    # Subtle 1px wall-cast shadow along right & bottom of plaque
    cv.hline(9, 57, 10, c("asphalt", 1))
    cv.vline(56, 2, 11, c("asphalt", 1))

    # 3/4 Top Ledge of angled plaque (2px visible upper thickness)
    cv.rect(8, 1, 56, 3, c("wood", 4))
    cv.hline(8, 56, 1, c("wood", 5))
    # Heavy black-lacquered rosewood signboard with gold corner brackets
    cv.outline_box(8, 3, 56, 10, c("kuro", 1), c("darkwood", 0))
    cv.outline_box(9, 4, 55, 9, c("kuro", 0), c("straw", 3))
    for px0 in (9, 53):
        cv.px(px0, 4, c("yellow", 5))
        cv.px(px0, 8, c("yellow", 4))

    # 4 Distinct Gold-Leaf Plaque Characters ('天 · 下 · 武 · 宗') + vermilion seal
    plaque_glyphs = [
        # 天 (Heaven) at x=16
        ["11111", "..1..", ".111.", "..1..", ".1.1."],
        # 下 (Under) at x=25
        ["11111", "..1..", "..11.", "..1..", "..1.."],
        # 正 (Righteous) at x=34
        ["11111", "..1..", ".1111", ".1.1.", "11111"],
        # 宗 (Sect/Grandmaster) at x=43
        ["..1..", "11111", ".111.", "..1..", ".1.1."],
    ]
    for gi, (gx, p_rows) in enumerate(zip((16, 25, 34, 43), plaque_glyphs)):
        for py_i, prow in enumerate(p_rows):
            for px_i, pch in enumerate(prow):
                if pch == "1":
                    cv.px(gx + px_i, 4 + py_i, c("yellow", 5 if py_i < 2 else 4))
    # Tiny vermilion Imperial/Alliance seal on left of plaque
    cv.rect(11, 5, 13, 8, c("red", 3))

    # --- 2. Centerpiece Hanging Scroll with Bold '무(武)' Calligraphy (x=20..44, y=10..31) ---
    # Hanging silk cord from behind plaque
    line_px(cv, 27, 10, 31, 9, c("red", 3))
    line_px(cv, 36, 10, 32, 9, c("red", 3))

    # Wall shadow right/bottom of scroll
    cv.vline(43, 12, 29, c("asphalt", 1))
    cv.hline(20, 46, 30, c("asphalt", 1))

    # Upper wooden scroll bar
    cv.rect(20, 10, 44, 12, c("darkwood", 2))
    cv.hline(21, 43, 10, c("wood", 4))
    cv.px(19, 10, c("yellow", 4))
    cv.px(44, 10, c("yellow", 4))

    # Crimson & Gold Silk Brocade Mounting Frame (x=21..43, y=12..28)
    cv.outline_box(21, 12, 43, 28, c("red", 2), c("darkwood", 1))
    cv.rect(22, 12, 42, 13, c("aka", 4))
    cv.vline(22, 12, 28, c("red", 3))
    cv.vline(41, 12, 28, c("maple", 2))

    # Warm Aged Xuan Paper Field (화선지, x=23..41, y=13..27)
    cv.rect(23, 13, 41, 27, c("cream", 5))
    cv.hline(23, 41, 13, c("cream", 6))
    cv.vline(23, 13, 27, c("cream", 6))
    cv.vline(40, 13, 27, c("cream", 4))
    cv.hline(23, 41, 26, c("cream", 4))

    # Crisp Bold '武' (Martial) Sumi-Ink Calligraphy (13x12 at x=26..38, y=14..25)
    for ry, row in enumerate(WU_GLYPH):
        for rx, ch in enumerate(row):
            if ch == "1":
                cv.px(26 + rx, 14 + ry, c("ink", 0))
                # Subtle brush weight thickenings on main strokes
                if ry == 3 and 2 <= rx <= 9:
                    cv.px(26 + rx, 15 + ry, c("ink", 1))

    # Vermilion Cinnabar Seal Stamp (낙관) at lower-left of paper
    cv.rect(24, 23, 26, 26, c("red", 3))
    cv.px(24, 24, c("cream", 5))

    # Heavy Ebony Bottom Scroll Roller Rod + Gold Knobs + Twin Crimson Tassels (y=28..31)
    cv.rect(19, 28, 45, 30, c("darkwood", 1))
    cv.hline(20, 44, 28, c("wood", 4))
    cv.rect(17, 28, 19, 30, c("yellow", 4))
    cv.rect(45, 28, 47, 30, c("yellow", 4))
    cv.vline(26, 30, 32, c("red", 4))
    cv.vline(37, 30, 32, c("red", 4))

    # --- 3. Flanking Symmetrical Crossed Twin-Sword Wall Plaques (쌍검 벽걸이, Left & Right) ---
    def draw_crossed_swords_rack(cx: int, cy: int) -> None:
        # Shield-shaped carved darkwood wall plaque (13x15)
        for dy in range(-6, 8):
            half_w = 5 if dy < 3 else max(2, 7 - (dy - 1))
            for dx in range(-half_w, half_w + 1):
                if abs(dx) == half_w or dy == -6 or dy == 7:
                    col = c("darkwood", 0)
                elif dy == -5:
                    col = c("wood", 5)  # 3/4 top edge of wall plaque
                elif abs(dx) == half_w - 1:
                    col = c("wood", 4) if dx < 0 else c("darkwood", 2)
                else:
                    col = c("darkwood", 3) if (dx + dy) % 4 != 0 else c("wood", 2)
                cv.px(cx + dx, cy + dy, col)
        # Brass yin-yang / boss medallion in center of wooden shield
        cv.rect(cx - 1, cy - 1, cx + 2, cy + 2, c("yellow", 4))

        # Sword 1: Top-Left Hilt -> Bottom-Right Blade Tip
        line_px(cv, cx - 3, cy - 3, cx + 6, cy + 6, c("steel", 4))
        line_px(cv, cx - 2, cy - 3, cx + 6, cy + 5, c("white", 6))
        # Sword 2: Top-Right Hilt -> Bottom-Left Blade Tip (crossing over!)
        line_px(cv, cx + 3, cy - 3, cx - 6, cy + 6, c("steel", 4))
        line_px(cv, cx + 2, cy - 3, cx - 6, cy + 5, c("coolwhite", 5))

        # Twin Jian Brass Crossguards + Cord-Wrapped Grips + Pommels + Flowing Red Tassels!
        for side in (-1, 1):
            hx, hy = cx + side * 4, cy - 4
            # Grip & brass pommel
            line_px(cv, hx, hy, hx + side * 2, hy - 2, c("wood", 4))
            cv.px(hx + side * 2, hy - 2, c("yellow", 5))
            # Brass winged jian guard
            cv.px(cx + side * 3, cy - 2, c("yellow", 4))
            cv.px(cx + side * 2, cy - 3, c("yellow", 5))
            # Flowing crimson sword tassel hanging down from pommel!
            tx = hx + side * 2
            cv.vline(tx, hy - 1, hy + 5, c("red", 3))
            cv.px(tx, hy + 5, c("red", 4))
            cv.px(tx + (1 if side < 0 else -1), hy + 4, c("red", 2))

    draw_crossed_swords_rack(10, 20)
    draw_crossed_swords_rack(53, 20)

    return {
        "id": "mu-w12-in-calligraphy-wall",
        "name": "무관 '무(武)' 대자 족자와 쌍검 현판",
        "type": "wall_mounted",
        "w": 4,
        "h": 2,
        "hang": True,
        "tags": ["murim", "indoor", "wall", "calligraphy", "sword", "dojo"],
        "description": "무관 정면 '무(武)' 대자 족자와 쌍검 벽걸이 현판",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 6. mu-w12-in-bamboo-bath-tub (low_furniture, 3x2 = 48x32)
# ---------------------------------------------------------------------------

def build_bamboo_bath_tub() -> dict:
    cv = Canvas(3, 2)  # 48x32

    # Ground contact shadow for oval cedar tub + bamboo towel stand
    cast_oval_shadow(cv, 19.5, 25.0, 15.5, 5.5)
    cv.drop_shadow(35, 26, 47, 30)

    # --- A. Oval Aromatic Cedar Medicinal Bath Tub (cx=18.5, y=6..29) ---
    tcx, tcy, trx, try_ = 18.5, 13.0, 15.2, 6.2
    tub_drop = 12  # vertical stave wall depth y = 13 .. 25+6

    # 1. Vertical Cedar Stave Barrel Body (y=13..29)
    for y in range(int(tcy), 30):
        # Slight inward taper toward base
        dy_from_top = max(0.0, y - tcy)
        taper = min(1.5, dy_from_top * 0.09)
        cur_rx = trx - taper
        # Check bottom ellipse boundary at y_bot_center = tcy + tub_drop
        y_bot_c = tcy + tub_drop
        if y > y_bot_c:
            rem = 1.0 - ((y - y_bot_c) / (try_ - 0.6)) ** 2
            if rem <= 0:
                continue
            half_x = cur_rx * math.sqrt(rem)
        else:
            half_x = cur_rx

        x0, x1 = int(round(tcx - half_x)), int(round(tcx + half_x))
        for x in range(x0, x1 + 1):
            nx = (x - tcx) / max(1.0, cur_rx)
            # Curve of hoops following 3/4 ellipse!
            hoop_curve = int(round(math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx))) * 3.2))
            is_hoop1 = y in (16 + hoop_curve, 17 + hoop_curve)
            is_hoop2 = y in (22 + hoop_curve, 23 + hoop_curve)

            if x == x0 or x == x1 or y == int(round(y_bot_c + (try_ - 0.6) * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx))))):
                col = c("wood", 1)
            elif is_hoop1 or is_hoop2:
                # Braided dark-iron / seasoned bamboo barrel hoops
                if nx < -0.35:
                    col = c("straw", 4) if y % 2 == 0 else c("kuro", 4)
                elif nx < 0.35:
                    col = c("kuro", 3) if is_hoop1 else c("straw", 3)
                else:
                    col = c("kuro", 1)
            else:
                # Warm cedar vertical staves with stave seams every 4px
                if (x - 4) % 4 == 0:
                    col = c("wood", 2) if nx < 0.3 else c("wood", 1)
                elif nx < -0.5:
                    col = c("cedar", 5)
                elif nx < 0.05:
                    col = c("cedar", 4)
                elif nx < 0.55:
                    col = c("cedar", 3)
                else:
                    col = c("cedar", 2)
            cv.px(x, y, col)

    # 2. Crisp 3/4 Oval Cedar Rim & Steaming Herbal Medicinal Bathwater (y=6..19)
    cv.ellipse_fill(tcx, tcy, trx, try_, c("wood", 1))
    cv.ellipse_fill(tcx, tcy, trx - 0.9, try_ - 0.7, c("cedar", 5))
    ellipse_ring(cv, tcx, tcy, trx - 0.9, try_ - 0.7, c("cedar", 6), c("cedar", 3), 1.5)
    # Inner wet cedar tub wall visible at back-top (1-2px)
    cv.ellipse_fill(tcx, tcy + 0.4, trx - 2.5, try_ - 1.5, c("wood", 2))
    # Rich dark jade-amber herbal infusion water (약초탕)
    cv.ellipse_fill(tcx, tcy + 0.9, trx - 2.7, try_ - 1.8, c("midori", 2))
    cv.ellipse_fill(tcx - 1.0, tcy + 0.8, trx - 4.5, try_ - 2.5, c("teal", 2))
    cv.ellipse_fill(tcx - 2.0, tcy + 0.5, 6.5, 2.2, c("midori", 3))
    # Subtle warm water ripple ring
    ellipse_ring(cv, tcx - 1.0, tcy + 0.9, 8.5, 2.8, c("midori", 4), c("midori", 2), 0.9)

    # Floating Medicinal Herbs: red jujubes/goji, mugwort leaves, sliced ginseng
    herbs = [
        (11, 12, "foliage", 4), (12, 12, "foliage", 5),
        (15, 15, "red", 4),     (16, 15, "red", 3),       # red jujube
        (21, 11, "cream", 5),   (22, 11, "cream", 4),     # ginseng slice
        (13, 14, "foliage", 3), (19, 15, "red", 4),
        (23, 13, "foliage", 4), (17, 12, "moss", 4),
    ]
    for hx, hy, hr, hi in herbs:
        cv.px(hx, hy, c(hr, hi))

    # 3. Cedar Wooden Water Ladle / Scoop (나무 바가지) resting on front-right rim (x=24..32, y=13..18)
    cv.ellipse_fill(27.0, 15.0, 3.0, 2.0, c("wood", 1))
    cv.ellipse_fill(27.0, 14.8, 2.3, 1.5, c("cedar", 5))
    cv.ellipse_fill(27.0, 14.8, 1.4, 0.9, c("midori", 3))  # scoop filled with herbal water
    line_px(cv, 29, 15, 33, 17, c("cedar", 5))
    line_px(cv, 29, 16, 33, 18, c("wood", 2))

    # 4. Delicate Curling White Steam Wisps Rising from Herbal Bath (김이 오르는 약초탕, y=1..11)
    steam_wisps = [
        [(13, 10), (12, 9), (12, 8), (13, 7), (14, 6), (13, 5), (12, 4)],
        [(19, 11), (18, 10), (18, 9), (19, 8), (20, 7), (20, 6), (19, 5), (18, 4), (19, 3)],
        [(25, 10), (26, 9), (26, 8), (25, 7), (24, 6), (25, 5)],
    ]
    for wisp in steam_wisps:
        for i, (sx, sy) in enumerate(wisp):
            cv.px(sx, sy, c("white", 6) if i % 2 == 0 else c("coolwhite", 4))

    # --- B. Freestanding Bamboo Towel Rack & Herbal Soap Basket on Right (x=35..46, y=4..29) ---
    # Back & front bamboo posts in 3/4 offset
    for bx, y_top, y_bot in ((36, 5, 27), (44, 6, 28)):
        cv.vline(bx, y_top, y_bot, c("straw", 4))
        cv.vline(bx + 1, y_top, y_bot, c("moss", 2))
        for ny in range(y_top + 4, y_bot, 5):
            cv.hline(bx, bx + 2, ny, c("wood", 2))  # bamboo nodes
    # Splayed wooden feet at bottom of rack
    cv.rect(34, 26, 39, 28, c("wood", 3))
    cv.rect(42, 27, 47, 29, c("wood", 2))
    # Top bamboo crossbar + lower shelf bar
    line_px(cv, 35, 6, 45, 7, c("straw", 5))
    line_px(cv, 35, 7, 45, 8, c("moss", 2))
    line_px(cv, 36, 23, 44, 24, c("straw", 3))

    # Clean Folded Cotton Bath Towel Draped Over Top Bamboo Bar (x=37..43, y=6..19)
    cv.outline_box(37, 6, 43, 19, c("white", 5), c("coolwhite", 1))
    cv.vline(38, 7, 18, c("white", 6))
    cv.vline(41, 7, 18, c("coolwhite", 3))
    # Classic indigo-blue Wuxia bathhouse stripe near bottom hem
    cv.hline(38, 42, 16, c("blue", 3))
    cv.hline(38, 42, 17, c("white", 6))
    # Small herbal pouch / loofah sponge on lower rack bar
    cv.rect(38, 20, 42, 24, c("straw", 4))
    cv.px(39, 21, c("straw", 5))
    cv.px(40, 20, c("red", 3))

    return {
        "id": "mu-w12-in-bamboo-bath-tub",
        "name": "약탕 목욕 삼나무 통",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": ["murim", "indoor", "bath", "tub", "herbal", "cedar"],
        "description": "약탕 목욕 삼나무 통(김이 오르는 약초탕·수건 걸이·나무 바가지)",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 7. mu-w12-in-wine-cellar-rack (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------

def draw_sealed_wine_jar(cv: Canvas, cx: int, cy: int, scale: float = 1.0) -> None:
    """Sculpt a bulbous glazed terracotta wine jar (백년가주 술독) with pleated red silk seal & diamond '酒' talisman."""
    rx = int(round(6.2 * scale))
    ry_body = int(round(7.5 * scale))
    # 1. Bulbous glazed stoneware belly
    for dy in range(-ry_body + 2, ry_body + 1):
        t = (dy + ry_body - 2) / max(1.0, (2 * ry_body - 2))
        # Wide shoulder, tapering down to flat foot
        profile = math.sin(min(1.0, max(0.05, t * 0.92 + 0.08)) * math.pi)
        w_cur = max(2.5, rx * (0.55 + 0.48 * profile))
        x0, x1 = int(round(cx - w_cur)), int(round(cx + w_cur))
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(1.0, w_cur)
            if x == x0 or x == x1 or dy == ry_body:
                col = c("cha", 0)
            elif nx < -0.45 and dy < 0:
                col = c("cha", 6)  # glossy ceramic glaze highlight
            elif nx < -0.15:
                col = c("cha", 4)
            elif nx < 0.35:
                col = c("cha", 3)
            elif nx < 0.72:
                col = c("cha", 2)
            else:
                col = c("cha", 1)
            cv.px(x, cy + dy, col)
    # Crisp ceramic specular dot on upper-left shoulder
    cv.rect(cx - rx + 2, cy - ry_body + 4, cx - rx + 4, cy - ry_body + 6, c("cream", 5))

    # 2. Pleated Crimson Cloth Mud-Seal Cover (붉은 봉인보) + Hemp Rope Tie + 3/4 Red Top!
    seal_y = cy - ry_body + 1
    seal_rx = max(3.5, rx * 0.72)
    # Ruffled red skirt draping over jar neck
    for dx in range(-int(seal_rx) - 1, int(seal_rx) + 2):
        pleat_drop = 3 if dx % 2 == 0 else 2
        for sy in range(seal_y, seal_y + pleat_drop + 1):
            col = c("red", 1) if abs(dx) >= seal_rx else (c("red", 4) if dx < 0 else c("red", 2))
            cv.px(cx + dx, sy, col)
    # Braided golden hemp rope tied around neck
    cv.hline(cx - int(seal_rx), cx + int(seal_rx) + 1, seal_y + 1, c("straw", 4))
    cv.px(cx - int(seal_rx) + 1, seal_y + 1, c("yellow", 5))
    # Crisp 3/4 circular red cloth top cap
    cv.ellipse_fill(cx, seal_y - 0.5, seal_rx, 2.0, c("maple", 1))
    cv.ellipse_fill(cx - 0.3, seal_y - 0.7, seal_rx - 0.8, 1.4, c("red", 4))
    cv.px(cx - 1, int(seal_y - 1), c("red", 5))

    # 3. Rotated Red/Paper Diamond Label ('酒' / '百年') on front belly!
    ly = cy + 1
    for dy in range(-3, 4):
        span = 3 - abs(dy)
        for dx in range(-span, span + 1):
            if abs(dx) + abs(dy) == 3:
                cv.px(cx + dx, ly + dy, c("red", 3))
            else:
                cv.px(cx + dx, ly + dy, c("cream", 5))
    # Tiny dark ink '酒' brush mark in center of diamond
    cv.vline(cx, ly - 1, ly + 2, c("ink", 0))
    cv.px(cx - 1, ly, c("red", 2))
    cv.px(cx + 1, ly, c("ink", 1))


def build_wine_cellar_rack() -> dict:
    cv = Canvas(4, 3)  # 64x48

    # Ground contact shadows for heavy timber rack + foreground wine jar/bowl set
    cv.drop_shadow(6, 42, 53, 46)
    cv.drop_shadow(47, 43, 62, 47)

    # --- 1. Heavy 3/4 Timber Wine Cellar Rack Structure (x=3..52, y=3..45) ---
    # Back vertical posts (x=7, x=27, x=45) + back horizontal top tie-beam
    cv.outline_box(6, 3, 49, 7, c("darkwood", 2), c("darkwood", 0))
    cv.hline(7, 48, 4, c("wood", 4))
    for px0 in (7, 26, 45):
        cv.rect(px0, 4, px0 + 3, 42, c("darkwood", 1))
        cv.vline(px0, 4, 42, c("darkwood", 2))
    # 3/4 Side Depth Cross-Braces connecting back posts (x=7/47) to front posts (x=4/49)
    line_px(cv, 7, 4, 4, 8, c("wood", 5))
    line_px(cv, 8, 5, 5, 9, c("darkwood", 2))
    line_px(cv, 47, 4, 50, 8, c("wood", 4))
    line_px(cv, 46, 5, 49, 9, c("darkwood", 2))

    # Lower 3/4 Wooden Shelf Deck (y=33..43 — clear 8px 3/4 wooden top deck!)
    cv.outline_box(4, 33, 51, 43, c("wood", 4), c("darkwood", 0))
    cv.hline(5, 50, 34, c("wood", 5))
    cv.rect(5, 35, 50, 40, c("wood", 3))  # 3/4 visible lower shelf planks
    cv.hline(5, 50, 40, c("wood", 5))     # front lip highlight
    cv.rect(5, 41, 50, 43, c("darkwood", 2))  # front beam vertical thickness
    # Lower row of 3 Aged 100-Year Wine Jars sitting squarely ON lower shelf deck!
    for jx in (14, 27, 40):
        cv.ellipse_fill(jx, 39.0, 6.2, 2.0, c("darkwood", 1))  # jar shadow on shelf
        draw_sealed_wine_jar(cv, jx, 31, scale=0.92)

    # Upper 3/4 Wooden Shelf Deck (y=15..24 — clear 7px 3/4 wooden top deck!)
    cv.outline_box(4, 15, 51, 24, c("wood", 4), c("darkwood", 0))
    cv.hline(5, 50, 16, c("wood", 5))
    cv.rect(5, 17, 50, 21, c("wood", 4))  # visible sunlit 3/4 upper shelf planks
    cv.hline(5, 50, 21, c("wood", 5))     # front lip highlight
    cv.rect(5, 22, 50, 24, c("darkwood", 2))  # front beam vertical face
    # Iron brackets on shelf front beam
    for bx in (5, 26, 47):
        cv.rect(bx, 21, bx + 3, 24, c("kuro", 2))
        cv.px(bx + 1, 22, c("yellow", 4))

    # Upper row of 3 Aged 100-Year Wine Jars sitting squarely ON upper shelf deck!
    for jx in (14, 27, 40):
        cv.ellipse_fill(jx, 20.0, 6.2, 1.8, c("darkwood", 2))  # jar shadow on upper shelf
        draw_sealed_wine_jar(cv, jx, 12, scale=0.92)

    # Front corner heavy timber posts (x=4..7 and x=48..51) framing rack in 3/4
    for fx in (4, 48):
        cv.outline_box(fx, 8, fx + 3, 45, c("darkwood", 3), c("darkwood", 0))
        cv.vline(fx + 1, 9, 44, c("wood", 4))
        cv.hline(fx, fx + 3, 8, c("wood", 5))  # 3/4 post cap
        cv.rect(fx, 42, fx + 3, 45, c("kuro", 1))

    # --- 2. Foreground Tapped Wine Jar, Bamboo Dipper & Porcelain Wine Bowls (x=47..62, y=27..46) ---
    draw_sealed_wine_jar(cv, 54, 37, scale=0.92)
    # Long-handled bamboo wine ladle leaning against foreground jar
    line_px(cv, 49, 24, 59, 43, c("straw", 4))
    line_px(cv, 50, 24, 60, 43, c("wood", 2))
    cv.rect(58, 42, 61, 45, c("cedar", 4))  # bamboo cup end
    # Stack of two wide porcelain tavern wine bowls at front-left of foreground jar
    cv.ellipse_fill(48.0, 43.5, 3.2, 1.8, c("coolwhite", 2))
    cv.ellipse_fill(48.0, 42.5, 3.2, 1.6, c("white", 6))
    ellipse_ring(cv, 48.0, 42.5, 3.2, 1.6, c("white", 6), c("blue", 3), 0.9)
    cv.ellipse_fill(48.0, 42.5, 1.8, 0.8, c("amber" if "amber" in () else "orange", 3))  # golden amber wine inside bowl!

    return {
        "id": "mu-w12-in-wine-cellar-rack",
        "name": "주루 백년가주 대형 술독 선반",
        "type": "tall_furniture",
        "w": 4,
        "h": 3,
        "tags": ["murim", "indoor", "tavern", "wine", "cellar", "jar", "rack"],
        "description": "주루 지하 붉은 봉인 백년가주 대형 술독 선반",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 8. mu-w12-in-demon-throne (tall_furniture, 4x4 = 64x64)
# ---------------------------------------------------------------------------

def draw_bronze_skull(cv: Canvas, cx: int, cy: int, bronze: bool = True) -> None:
    """Sculpt a 7x7 skull (pale bone for crest, tarnished bronze for armrests)."""
    if bronze:
        c_out, c_sh, c_mid, c_hi = c("soil", 0), c("soil", 2), c("straw", 3), c("yellow", 4)
    else:
        c_out, c_sh, c_mid, c_hi = c("ink", 0), c("stone", 3), c("cream", 5), c("cream", 6)
    # Cranium dome
    cv.ellipse_fill(cx, cy - 1, 3.3, 2.8, c_out)
    cv.ellipse_fill(cx, cy - 1, 2.5, 2.1, c_mid)
    cv.rect(cx - 2, cy - 2, cx, cy - 1, c_hi)
    # Cheekbones & jaw teeth
    cv.rect(cx - 2, cy + 1, cx + 3, cy + 4, c_out)
    cv.rect(cx - 1, cy + 1, cx + 2, cy + 3, c_sh)
    cv.px(cx - 1, cy + 2, c_hi)
    cv.px(cx + 1, cy + 2, c_hi)
    # Hollow eye sockets (glowing red on crest!)
    eye_col = c("red", 4) if not bronze else c("kuro", 0)
    cv.px(cx - 1, cy - 1, eye_col)
    cv.px(cx + 1, cy - 1, eye_col)
    cv.px(cx, cy + 1, c("kuro", 0))  # nasal cavity


def build_demon_throne() -> dict:
    cv = Canvas(4, 4)  # 64x64

    # Ground contact shadow around wide stepped obsidian dais
    cv.drop_shadow(6, 59, 61, 63)
    cv.drop_shadow(58, 49, 62, 61)

    # --- 1. Stepped Black-Violet Obsidian Dais with 3/4 Tapered Rim & Crimson Silk Carpet (y=39..61) ---
    # Upper dais 3/4 trapezoidal top platform (tapered back corners so 3/4 perspective pops!)
    for y in range(39, 50):
        taper = max(0, (44 - y))
        x0, x1 = 5 + taper, 59 - taper
        for x in range(x0, x1):
            if y == 39 or x == x0 or x == x1 - 1:
                col = c("kuro", 0)
            elif y == 40 or x == x0 + 1:
                col = c("kuro", 5)  # crisp sunlit 3/4 obsidian bevel
            elif y == 49:
                col = c("kuro", 4)  # front top lip highlight
            elif (x - 7) % 10 == 0 or y == 45:
                col = c("kuro", 2)
            else:
                col = c("kuro", 4) if x < 32 else c("kuro", 3)
            cv.px(x, y, col)
    # Upper step dark vertical riser (y=50..54 — strong contrast against bright top plane!)
    cv.outline_box(5, 50, 59, 54, c("kuro", 1), c("kuro", 0))

    # Lower front projecting step (x=14..50, y=53..61 — stepped architectural stair!)
    cv.outline_box(13, 53, 51, 61, c("kuro", 1), c("kuro", 0))
    cv.rect(14, 54, 50, 57, c("kuro", 4))  # sunlit 3/4 step tread
    cv.hline(14, 50, 54, c("kuro", 5))
    cv.rect(14, 57, 50, 60, c("kuro", 1))  # dark front step riser

    # Jagged obsidian corner obelisks on dais corners
    for sx in (6, 56):
        cv.vline(sx, 36, 42, c("kuro", 0))
        cv.vline(sx + 1, 37, 42, c("tile", 3))

    # Blood-Crimson & Gold-Trimmed Silk Dais Runner (검붉은 비단, brighter on treads, darker on risers!)
    for y in range(40, 61):
        is_riser = y in (50, 51, 52, 53, 57, 58, 59, 60)
        half_w = 10 if y < 50 else 11
        cx0, cx1 = 32 - half_w, 32 + half_w
        cv.hline(cx0, cx1, y, c("maple", 1 if is_riser else 3))
        cv.hline(cx0 + 2, cx1 - 2, y, c("maple", 2 if is_riser else 4))
        if y in (49, 56):
            cv.hline(cx0 + 2, cx1 - 2, y, c("red", 4))  # sunlit step-edge highlight on silk!
        cv.px(cx0, y, c("maple", 0))
        cv.px(cx1 - 1, y, c("maple", 0))
        cv.px(cx0 + 1, y, c("yellow", 3 if is_riser else 5))
        cv.px(cx1 - 2, y, c("yellow", 2 if is_riser else 4))
    # Demonic gold flame emblem woven on front carpet tread
    cv.rect(30, 54, 34, 56, c("yellow", 5))
    cv.px(32, 55, c("red", 4))

    # --- 2. Flanking Twin Demon-Flame Braziers / Standing Lamps (화염 등대, Left x=9, Right x=54) ---
    for lx in (10, 53):
        # Cast shadow on dais top
        cv.rect(lx - 2, 46, lx + 5, 48, c("kuro", 0))
        # Obsidian & wrought-iron clawed tripod base (y=41..47)
        cv.rect(lx - 3, 44, lx + 4, 47, c("kuro", 1))
        cv.hline(lx - 3, lx + 4, 44, c("straw", 3))
        # Tall ribbed iron-bronze lamp shaft (y=28..44) with bone ring collar
        cv.rect(lx - 1, 28, lx + 2, 44, c("kuro", 2))
        cv.vline(lx - 1, 28, 44, c("kuro", 4))
        cv.hline(lx - 2, lx + 3, 35, c("cream", 4))  # bone ring node
        # Horned bronze brazier bowl (y=23..29)
        cv.ellipse_fill(lx + 0.3, 25.5, 4.5, 2.5, c("soil", 0))
        cv.ellipse_fill(lx + 0.3, 25.0, 3.8, 2.0, c("straw", 3))
        # Curved iron spikes/horns on bowl sides
        cv.px(lx - 4, 23, c("cream", 5))
        cv.px(lx - 4, 24, c("straw", 3))
        cv.px(lx + 4, 23, c("cream", 4))
        cv.px(lx + 4, 24, c("straw", 2))
        # Fierce Blazing Crimson-Gold Cult Flames (y=13..25)
        cv.ellipse_fill(lx + 0.3, 22.0, 3.2, 3.5, c("red", 3))
        cv.ellipse_fill(lx + 0.3, 21.5, 2.2, 2.8, c("orange", 4))
        flame_pts = [
            (lx, 14, "red", 4), (lx - 1, 16, "red", 4), (lx + 1, 15, "orange", 4),
            (lx - 2, 18, "red", 3), (lx, 17, "orange", 5), (lx + 2, 18, "red", 4),
            (lx - 1, 20, "yellow", 5), (lx, 19, "yellow", 5), (lx + 1, 20, "orange", 5),
            (lx, 22, "white", 6), (lx - 3, 20, "pink", 3),
        ]
        for fx, fy, fr, fi in flame_pts:
            cv.px(fx, fy, c(fr, fi))

    # --- 3. Central Obsidian & White-Bone Demon Sovereign Throne (흑요 백골 보좌, x=17..47, y=2..48) ---
    # Soaring Jagged Obsidian Monolith Backrest Blades (y=3..35)
    spikes = [
        (20, 12, 24), (24, 7, 28), (32, 2, 32), (40, 7, 28), (44, 12, 24),
    ]
    for scx, sy_tip, sy_base in spikes:
        for y in range(sy_tip, sy_base):
            hw = max(1, int((y - sy_tip) * 0.36) + 1)
            for x in range(scx - hw, scx + hw + 1):
                if x == scx - hw or x == scx + hw or y == sy_tip:
                    col = c("kuro", 0)
                elif x < scx:
                    col = c("tile", 2) if (x + y) % 5 == 0 else c("kuro", 4)
                else:
                    col = c("kuro", 2) if x == scx else c("kuro", 1)
                cv.px(x, y, col)

    # Solid obsidian throne back body (x=20..44, y=13..36)
    for y in range(13, 36):
        for x in range(20, 44):
            if x in (20, 43):
                cv.px(x, y, c("kuro", 0))
            elif x in (21, 22):
                cv.px(x, y, c("kuro", 4))
            elif x in (41, 42):
                cv.px(x, y, c("kuro", 1))
            else:
                cv.px(x, y, c("kuro", 2))

    # Fanning White-Bone Ribs & Spine Frame around Blood-Silk Backrest!
    for by in range(15, 31, 3):
        # Pale bone rib pairs curving out from backrest
        line_px(cv, 22, by, 17, by - 2, c("cream", 5))
        line_px(cv, 22, by + 1, 18, by - 1, c("stone", 3))
        line_px(cv, 41, by, 46, by - 2, c("cream", 4))
        line_px(cv, 41, by + 1, 45, by - 1, c("stone", 2))

    # Deep Blood-Crimson Tufted Silk Backrest Cushion (x=24..40, y=15..32)
    cv.outline_box(24, 15, 40, 32, c("maple", 2), c("cream", 4))  # bone-trimmed cushion frame!
    cv.rect(25, 16, 39, 31, c("maple", 3))
    for ty in (19, 24, 28):
        for tx in (28, 32, 36):
            cv.px(tx, ty, c("maple", 1))
            cv.px(tx - 1, ty - 1, c("red", 4))

    # Horned White-Bone Demon Skull Crest at Crown of Backrest (cx=32, cy=11)
    # Sweeping curved pale bone horns!
    line_px(cv, 28, 10, 22, 5, c("cream", 5))
    line_px(cv, 28, 11, 23, 6, c("stone", 4))
    line_px(cv, 36, 10, 42, 5, c("cream", 5))
    line_px(cv, 36, 11, 41, 6, c("stone", 3))
    draw_bronze_skull(cv, 32, 11, bronze=False)

    # Crisp 3/4 Throne Seat Plane (x=21..43, y=31..40 — 9px deep visible 3/4 seat!)
    cv.outline_box(21, 31, 43, 41, c("maple", 3), c("kuro", 0))
    cv.rect(22, 32, 42, 38, c("red", 2))
    cv.rect(23, 32, 40, 36, c("red", 3))
    cv.hline(22, 42, 38, c("yellow", 4))  # gold seat front piping
    # Throne front base apron between armrests (y=39..47)
    cv.outline_box(22, 39, 42, 47, c("kuro", 1), c("kuro", 0))
    # Pale bone teeth trim under seat apron
    for bx in range(24, 41, 3):
        cv.vline(bx, 40, 43, c("cream", 5))
        cv.px(bx + 1, 40, c("stone", 3))

    # Twin Sculpted 3/4 Obsidian Armrests Terminating in Oversized Bronze Skulls (청동 해골 팔걸이)
    for ax0, ax1, sk_cx in ((17, 23, 20), (41, 47, 44)):
        # 3/4 Armrest top bar receding backward (y=28..35)
        cv.outline_box(ax0, 28, ax1, 36, c("kuro", 3), c("kuro", 0))
        cv.rect(ax0 + 1, 29, ax1 - 1, 33, c("kuro", 4))
        cv.hline(ax0 + 1, ax1 - 1, 29, c("cream", 4))  # inlaid bone strip along armrest top
        # Vertical obsidian support pillar (y=36..48)
        cv.outline_box(ax0, 36, ax1, 48, c("kuro", 2), c("kuro", 0))
        # Oversized Tarnished Bronze Skull Knuckle at Front of Armrest (cy=35)!
        draw_bronze_skull(cv, sk_cx, 35, bronze=True)
        # Iron ring clenched below bronze skull jaw
        cv.hline(sk_cx - 1, sk_cx + 2, 40, c("yellow", 3))

    return {
        "id": "mu-w12-in-demon-throne",
        "name": "마교 교주 흑요 백골 보좌",
        "type": "tall_furniture",
        "w": 4,
        "h": 4,
        "tags": ["murim", "indoor", "demon", "throne", "obsidian", "skull", "brazier"],
        "description": "마교 교주 흑요 백골 보좌(검붉은 비단 단상·청동 해골 팔걸이·화염 등대)",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 9. mu-w12-in-tea-ceremony-mat (low_furniture, 3x2 = 48x32)
# ---------------------------------------------------------------------------

def build_tea_ceremony_mat() -> dict:
    cv = Canvas(3, 2)  # 48x32

    # Opaque ground contact shadow under low tea dais
    cv.drop_shadow(5, 26, 46, 30)
    cv.drop_shadow(44, 8, 47, 28)

    # 1. Low Raised Walnut/Rosewood Tea Platform (다도 평상, x=3..45, y=4..28)
    # Large 3/4 Top Plane (x=3..45, y=4..23 — 19px visible top!)
    cv.outline_box(3, 4, 45, 24, c("wood", 3), c("darkwood", 0))
    # Mitered hardwood border frame (2px wide around perimeter)
    cv.hline(4, 44, 5, c("wood", 5))
    cv.vline(4, 5, 23, c("wood", 5))
    cv.hline(4, 44, 22, c("wood", 4))
    cv.vline(43, 5, 23, c("wood", 2))
    # Brass corner inlay accents
    for cx0, cy0 in ((4, 5), (42, 5), (4, 21), (42, 21)):
        cv.rect(cx0, cy0, cx0 + 2, cy0 + 2, c("yellow", 3))

    # 2. Finely Woven Bamboo Mat Inset (대나무 돗자리, x=6..42, y=6..22)
    for y in range(6, 22):
        for x in range(6, 42):
            if y == 6 or x == 6:
                col = c("straw", 2)  # recessed 1px frame lip shadow
            elif x in (14, 24, 34):
                # Woven dark-hemp binding warp threads
                col = c("wood", 2) if y % 2 == 0 else c("moss", 3)
            else:
                # Smooth 2px horizontal bamboo slats
                slat = (y - 6) // 2
                col = c("straw", 4) if (slat + (x // 10)) % 2 == 0 else c("straw", 5)
            cv.px(x, y, col)

    # 3. Carved Front Apron & 4 Short Sturdy Legs (y=24..28)
    cv.rect(3, 24, 45, 26, c("darkwood", 2))
    cv.hline(4, 44, 24, c("darkwood", 3))
    # Short corner + center-arch carved legs
    for lx0, lx1 in ((4, 9), (39, 44)):
        cv.outline_box(lx0, 24, lx1, 28, c("darkwood", 2), c("darkwood", 0))
        cv.hline(lx0 + 1, lx1 - 1, 25, c("wood", 3))
    # Cloud-arch apron trim in middle
    cv.hline(9, 17, 26, c("darkwood", 1))
    cv.hline(31, 39, 26, c("darkwood", 1))
    cv.px(24, 25, c("yellow", 3))

    # 4. Two Plump Silk Sitting Cushions (방석 2개: Left Indigo & Right Jade-Brocade)
    def draw_silk_cushion(x0: int, y0: int, ramp: str) -> None:
        # Contact shadow on bamboo mat
        cv.rect(x0 + 1, y0 + 2, x0 + 9, y0 + 9, c("straw", 2))
        # Plump 8x7 3/4 square silk cushion
        cv.outline_box(x0, y0, x0 + 8, y0 + 7, c(ramp, 3), c(ramp, 0))
        cv.rect(x0 + 1, y0 + 1, x0 + 7, y0 + 5, c(ramp, 4))
        cv.hline(x0 + 2, x0 + 6, y0 + 1, c(ramp, 5))
        # Corner tassels & central gold silk button tuft
        cv.px(x0 + 3, y0 + 3, c("yellow", 4))
        cv.px(x0 + 4, y0 + 3, c(ramp, 2))
        cv.px(x0, y0 + 6, c("red", 3))
        cv.px(x0 + 7, y0 + 6, c("red", 3))

    draw_silk_cushion(7, 11, "navy")
    draw_silk_cushion(33, 11, "midori")

    # 5. Central Slotted Rosewood Tea Tray (차판, x=16..32, y=8..20)
    cv.rect(17, 9, 33, 21, c("straw", 2))  # tray shadow on mat
    cv.outline_box(16, 8, 32, 20, c("darkwood", 2), c("darkwood", 0))
    cv.hline(17, 31, 9, c("wood", 4))
    # Slotted drainage grooves inside tea boat
    for sy in (11, 13, 15, 17):
        cv.hline(18, 30, sy, c("darkwood", 1))

    # --- Authentic Yixing Zisha Purple-Clay Teapot (자사호, x=18..24, y=9..15) ---
    cv.ellipse_fill(21.0, 12.2, 2.8, 2.2, c("aka", 1))
    cv.ellipse_fill(20.8, 11.8, 2.2, 1.8, c("aka", 4))
    cv.px(20, 11, c("aka", 5))      # warm clay sheen
    cv.px(21, 9, c("yellow", 4))    # tiny gold/clay lid finial knob
    cv.px(24, 11, c("aka", 3))      # short spout pointing right
    cv.px(18, 11, c("aka", 3))      # ear handle on left
    cv.px(18, 12, c("aka", 2))

    # --- 3 Tiny White Porcelain Teacups Filled with Jade-Green Tea ---
    for cx_cup, cy_cup in ((26, 10), (29, 11), (20, 16)):
        cv.rect(cx_cup, cy_cup, cx_cup + 2, cy_cup + 2, c("white", 6))
        cv.px(cx_cup + 1, cy_cup, c("lawn", 3))  # green tea inside
        cv.px(cx_cup + 1, cy_cup + 1, c("coolwhite", 3))

    # --- Small Lacquer Dish of Blossom Confectionery (화과자, x=24..31, y=14..19) ---
    cv.ellipse_fill(27.5, 16.8, 3.2, 1.9, c("kuro", 1))
    cv.ellipse_fill(27.5, 16.5, 2.5, 1.4, c("kuro", 2))
    # Pink peach-blossom sweet + pale matcha sweet!
    cv.rect(25, 15, 27, 17, c("pink", 4))
    cv.px(26, 15, c("pink", 5))
    cv.rect(28, 16, 30, 18, c("green", 4))
    cv.px(28, 16, c("cream", 6))

    return {
        "id": "mu-w12-in-tea-ceremony-mat",
        "name": "다관 좌식 다도 평상",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": ["murim", "indoor", "tea", "mat", "platform", "cushion"],
        "description": "다관 좌식 다도 평상(대나무 돗자리·자사호 다기·화과자·방석 2개)",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 10. mu-w12-in-prison-bamboo-cage (structure, 3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_prison_bamboo_cage() -> dict:
    cv = Canvas(3, 3)  # 48x48

    # Opaque ground contact shadow
    cv.drop_shadow(7, 43, 45, 47)
    cv.drop_shadow(42, 14, 46, 45)

    # 1. Raised Damp Stone & Heavy Timber Cage Base (3/4 floor inside cage: x=6..42, y=31..45)
    cv.outline_box(6, 31, 42, 45, c("stone", 2), c("kuro", 0))
    # Visible 3/4 interior dungeon cage floor (y=32..40)
    for y in range(32, 41):
        for x in range(7, 41):
            if (x - 7) % 6 == 0:
                col = c("darkwood", 1)
            else:
                col = c("darkwood", 2) if (x + y) % 5 == 0 else c("stone", 2)
            cv.px(x, y, col)
    # Heavy iron-bound timber base beam at front (y=40..45)
    cv.outline_box(5, 40, 43, 45, c("darkwood", 2), c("kuro", 0))
    cv.hline(6, 42, 41, c("wood", 3))
    for rx in (7, 16, 24, 32, 40):
        cv.rect(rx, 41, rx + 2, 44, c("kuro", 3))
        cv.px(rx, 42, c("steel", 4))

    # 2. Rear Wall Bars & Side Depth Bars (darker tones for unmistakable 3D cage depth!)
    # Rear top horizontal beam at y=5..7
    cv.rect(8, 5, 40, 8, c("darkwood", 1))
    # Rear vertical bamboo/iron bars (y=7..33)
    for bx in range(11, 39, 4):
        is_iron = (bx // 4) % 2 == 0
        for y in range(8, 33):
            cv.px(bx, y, c("kuro", 1) if is_iron else c("straw", 1))
            cv.px(bx + 1, y, c("kuro", 0) if is_iron else c("darkwood", 1))

    # 3. Interior Prison Props on Floor (visible between foreground bars!):
    # Dirty prison straw pile on left floor (x=9..21, y=34..40)
    straw_blobs = [
        (10, 36, 5, 2, 2), (14, 37, 6, 2, 3), (12, 35, 4, 2, 4), (17, 38, 4, 1, 2),
    ]
    for sx, sy, sw, sh, si in straw_blobs:
        cv.rect(sx, sy, sx + sw, sy + sh, c("straw", si))
    line_px(cv, 10, 38, 19, 36, c("straw", 4))
    # Cracked clay water bowl on right-center floor (x=27..32, y=36..39)
    cv.ellipse_fill(29.5, 37.5, 2.5, 1.5, c("soil", 1))
    cv.ellipse_fill(29.5, 37.2, 1.8, 1.0, c("stone", 4))
    cv.px(29, 37, c("glass", 3))

    # Hanging Heavy Iron Chains & Manacles (쇠사슬과 족쇄) inside right post & coiled on floor!
    for cy_link in range(16, 35, 2):
        lx = 34 + (cy_link % 4 == 0)
        cv.px(lx, cy_link, c("steel", 5))
        cv.px(lx + 1, cy_link, c("kuro", 2))
        cv.px(lx, cy_link + 1, c("steel", 3))
    # Iron wrist/ankle shackle cuffs
    cv.outline_box(33, 27, 37, 30, c("kuro", 0), c("steel", 4))
    cv.outline_box(31, 36, 36, 39, c("stone", 2), c("steel", 4))
    line_px(cv, 34, 34, 32, 37, c("steel", 4))

    # 4. Crisp 3/4 Top Roof Lattice Grid Plane (x=5..43, y=4..15 — sunlit wood[4..5] top frame!)
    # Outer heavy timber & iron 3/4 top frame with bright top bevel & dark front lintel
    cv.outline_box(5, 4, 43, 15, c("wood", 4), c("kuro", 0))
    cv.hline(6, 42, 5, c("wood", 5))
    cv.hline(6, 42, 12, c("wood", 5))        # crisp front edge of 3/4 roof plane
    cv.rect(6, 13, 42, 15, c("darkwood", 1)) # shaded front lintel fascia separating roof from front bars!
    # Interior 3/4 roof lattice windows showing dark interior depth + crossbars
    cv.rect(8, 6, 40, 12, c("kuro", 0))
    # Horizontal front-to-back cross-tie on roof grid (y=8..9)
    cv.hline(8, 40, 9, c("steel", 3))
    for rx_bar in (12, 17, 22, 26, 31, 36):
        is_b = rx_bar in (12, 22, 36)
        cv.vline(rx_bar, 6, 12, c("straw", 5) if is_b else c("steel", 5))
        cv.vline(rx_bar + 1, 6, 12, c("moss", 3) if is_b else c("kuro", 3))

    # Iron corner plates on 3/4 top frame + central iron suspension ring/chain at top (y=0..9)
    for cx0, cy0 in ((5, 4), (39, 4), (5, 11), (39, 11)):
        cv.rect(cx0, cy0, cx0 + 4, cy0 + 3, c("kuro", 3))
        cv.px(cx0 + 1, cy0 + 1, c("steel", 5))
    # Heavy central roof iron suspension mount & chain links at y=0..9
    cv.outline_box(21, 6, 27, 10, c("kuro", 3), c("kuro", 0))
    cv.outline_box(22, 2, 26, 7, TRANSPARENT, c("steel", 4))
    cv.vline(23, 0, 3, c("steel", 5))
    cv.vline(24, 0, 3, c("kuro", 2))

    # 5. Foreground Vertical Iron-Wood Corner Posts, Mixed Bamboo/Iron Bars & Locked Door (y=14..41)
    # Left & Right heavy corner posts
    for px0 in (5, 40):
        cv.outline_box(px0, 14, px0 + 3, 42, c("darkwood", 3), c("kuro", 0))
        cv.vline(px0 + 1, 15, 41, c("wood", 4))
        for iy in (15, 27, 39):
            cv.rect(px0, iy, px0 + 3, iy + 2, c("kuro", 3))
            cv.px(px0 + 1, iy, c("steel", 5))

    # Foreground Alternating Thick Bamboo Poles & Wrought-Iron Bars!
    front_bars = [
        (10, "bamboo"), (14, "iron"), (18, "door_post"),
        (22, "bamboo"), (25, "iron"), (29, "door_post"),
        (33, "iron"),   (37, "bamboo"),
    ]
    for bx, kind in front_bars:
        if kind == "bamboo":
            cv.vline(bx, 15, 40, c("straw", 4))
            cv.vline(bx + 1, 15, 40, c("moss", 2))
            for ny in (19, 25, 31, 37):
                cv.hline(bx, bx + 2, ny, c("wood", 2))  # bamboo ring nodes
        elif kind == "iron":
            cv.vline(bx, 15, 40, c("steel", 4))
            cv.vline(bx + 1, 15, 40, c("kuro", 1))
        else:
            # Heavy iron-clad cage door frame stiles
            cv.vline(bx, 15, 41, c("kuro", 3))
            cv.vline(bx + 1, 15, 41, c("kuro", 0))

    # Horizontal iron cross-strap, heavy chain wrap, padlock & red suppression seal on Cage Door!
    cv.rect(18, 25, 31, 28, c("kuro", 2))
    cv.hline(18, 31, 25, c("steel", 4))
    # Heavy padlock at door latch (x=27..32, y=26..32)
    cv.outline_box(27, 27, 32, 32, c("steel", 4), c("kuro", 0))
    cv.px(28, 28, c("white", 6))
    cv.px(29, 29, c("kuro", 0))
    # Yellow/red sect suppression paper seal on door frame
    cv.vline(19, 18, 24, c("red", 3))
    cv.px(19, 20, c("yellow", 4))
    cv.px(19, 22, c("cream", 5))

    return {
        "id": "mu-w12-in-prison-bamboo-cage",
        "name": "사파 지하감옥 철목 수감 우리",
        "type": "structure",
        "w": 3,
        "h": 3,
        "tags": ["murim", "indoor", "prison", "cage", "dungeon", "chains"],
        "description": "사파 지하감옥 철목 혼합 수감 우리와 쇠사슬",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 11. mu-w12-in-map-strategy-table (low_furniture, 4x2 = 64x32)
# ---------------------------------------------------------------------------

def build_map_strategy_table() -> dict:
    cv = Canvas(4, 2)  # 64x32

    # Opaque ground contact shadow
    cv.drop_shadow(5, 27, 62, 31)
    cv.drop_shadow(60, 8, 63, 29)

    # 1. Sturdy Carved Hardwood Legs, Stretcher & Front Apron (y=20..29)
    # Rear legs peeking slightly behind stretcher
    cv.rect(9, 23, 12, 26, c("darkwood", 1))
    cv.rect(52, 23, 55, 26, c("darkwood", 1))
    # Horizontal lower stretcher rail
    cv.outline_box(6, 25, 58, 27, c("darkwood", 2), c("darkwood", 0))
    # Front Apron (x=4..60, y=20..25) with carved fretwork & golden Alliance Medallion
    cv.outline_box(4, 20, 60, 25, c("darkwood", 2), c("darkwood", 0))
    cv.hline(5, 59, 21, c("wood", 3))
    for fx in range(10, 54, 6):
        cv.rect(fx, 22, fx + 3, 24, c("wood", 3))
    # Central Brass Martial Alliance Medallion on front apron
    cv.rect(30, 21, 34, 24, c("yellow", 4))
    cv.px(31, 22, c("yellow", 5))
    # 4 Front/Corner Thick Square Hardwood Legs (y=20..29)
    for lx in (4, 56):
        cv.outline_box(lx, 20, lx + 4, 29, c("darkwood", 3), c("darkwood", 0))
        cv.vline(lx + 1, 21, 28, c("wood", 4))
        cv.hline(lx, lx + 4, 27, c("yellow", 3))  # brass foot ferrule

    # 2. Expansive Recessed 3/4 Top Sand-Basin Plane (x=3..61, y=4..21 — 17px visible top!)
    cv.outline_box(3, 4, 61, 21, c("wood", 4), c("darkwood", 0))
    # Sunlit 3/4 raised sandbox border frame (3px wide)
    cv.hline(4, 60, 5, c("wood", 6))
    cv.vline(4, 5, 20, c("wood", 5))
    cv.hline(4, 60, 19, c("wood", 5))
    cv.hline(4, 60, 20, c("wood", 3))
    # Brass dragon-corner brackets on all 4 sandbox corners
    for bx, by in ((3, 4), (58, 4), (3, 18), (58, 18)):
        cv.rect(bx, by, bx + 3, by + 3, c("yellow", 4))
        cv.px(bx + 1, by + 1, c("yellow", 5))

    # 3. Miniature Central Plains (중원) Topographic Sand Basin (x=6..49, y=6..19)
    for y in range(6, 19):
        for x in range(6, 49):
            if y == 6 or x == 6:
                col = c("earth", 0)  # recessed inner rim shadow
            else:
                # Smooth natural contour bands of fine golden-ochre sand
                band = ((x // 5) + (y // 3)) % 3
                col = c("earth", 3 + band) if band < 2 else c("straw", 4)
            cv.px(x, y, col)
    # Green forested valley patches
    cv.ellipse_fill(25.0, 15.0, 4.0, 1.8, c("moss", 3))
    cv.ellipse_fill(16.0, 15.5, 3.2, 1.4, c("lawn", 2))
    cv.ellipse_fill(38.0, 15.5, 3.5, 1.5, c("moss", 3))

    # Winding Yangtze/Yellow River Channel (황하/장강) inlaid across sand basin!
    river_pts = [
        (8, 16), (10, 16), (12, 15), (14, 14), (17, 13), (20, 13),
        (23, 12), (26, 12), (29, 13), (32, 13), (35, 12), (38, 11),
        (41, 11), (44, 10), (47, 10),
    ]
    for i in range(len(river_pts) - 1):
        x0, y0 = river_pts[i]
        x1, y1 = river_pts[i + 1]
        line_px(cv, x0, y0, x1, y1, c("teal", 3))
        line_px(cv, x0, y0 + 1, x1, y1 + 1, c("glass", 5))
    # Tiny arched wooden river bridge at x=29..31, y=12..14
    cv.rect(29, 12, 32, 15, c("cedar", 5))
    cv.hline(29, 32, 12, c("wood", 2))

    # 3D Miniature Sculpted Mountain Ranges (산악 모형 jutting slightly above rim at y=2..12!)
    # Left range: Mount Hua / Kunlun crags (x=10..22, y=2..12)
    peaks = [
        (14, 2, 11, 5),
        (19, 4, 12, 4),
        (40, 3, 11, 5),
    ]
    for pcx, py_top, py_bot, max_hw in peaks:
        for y in range(py_top, py_bot):
            hw = max(1, int((y - py_top + 1) * max_hw / max(1, py_bot - py_top)))
            for x in range(pcx - hw, pcx + hw + 1):
                if x == pcx - hw or x == pcx + hw:
                    col = c("stone", 1)
                elif y <= py_top + 1:
                    col = c("white", 6) if x <= pcx else c("coolwhite", 3)  # snow-dusted peak!
                elif x < pcx:
                    col = c("stone", 5) if y < py_top + 4 else c("moss", 3)
                else:
                    col = c("stone", 3) if x == pcx else c("stone", 2)
                cv.px(x, y, col)

    # Miniature Walled Fortress Pass (산채/관문 모형, x=43..48, y=7..12)
    cv.outline_box(43, 8, 48, 12, c("stone", 4), c("stone", 1))
    cv.hline(43, 48, 7, c("rooftile", 3))
    cv.px(45, 10, c("darkwood", 0))  # miniature gate arch

    # 4 Tactical Faction Flag Pieces (깃발 말: Blue/Gold Orthodox vs Crimson Rival)
    flags = [
        (25, 11, "blue"),
        (33, 15, "blue"),
        (21, 15, "red"),
        (36, 10, "red"),
    ]
    for fx, fy, framp in flags:
        cv.rect(fx - 1, fy, fx + 2, fy + 1, c("yellow", 3))  # brass piece base
        cv.vline(fx, fy - 4, fy, c("cream", 5))               # pin mast
        # Crisp 3x2 fluttering triangular pennant
        cv.rect(fx + 1, fy - 4, fx + 4, fy - 2, c(framp, 4))
        cv.px(fx + 3, fy - 4, c(framp, 2))
        cv.px(fx + 1, fy - 4, c("yellow", 5) if framp == "blue" else c("orange", 4))

    # 4. Command Deck Side Ledge on Right (x=49..59, y=6..19): Golden Command Token (영패) & Map Scroll!
    cv.vline(49, 6, 19, c("darkwood", 1))
    cv.vline(50, 6, 19, c("wood", 5))
    cv.rect(51, 6, 59, 19, c("wood", 3))
    # Rolled Parchment Map Scroll at back-right (x=52..58, y=7..10)
    cv.rect(52, 7, 58, 10, c("cream", 5))
    cv.hline(52, 58, 7, c("cream", 6))
    cv.vline(55, 7, 10, c("red", 3))  # red ribbon tie
    # Golden Martial Alliance Command Token (무림맹주 금패/영패, x=52..57, y=12..18)
    cv.outline_box(52, 12, 57, 17, c("yellow", 4), c("yellow", 1))
    cv.px(53, 13, c("yellow", 5))
    cv.px(54, 14, c("red", 3))        # engraved red seal character
    cv.hline(54, 58, 17, c("red", 4)) # crimson silk tassel

    return {
        "id": "mu-w12-in-map-strategy-table",
        "name": "무림맹 중원 지형 사판 작전탁",
        "type": "low_furniture",
        "w": 4,
        "h": 2,
        "tags": ["murim", "indoor", "strategy", "map", "table", "sandtable"],
        "description": "정파 무림맹 중원 지형 사판 작전탁(산악 모형·깃발 말·영패)",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 12. mu-w12-in-incense-brazier-tall (tall_furniture, 2x3 = 32x48)
# ---------------------------------------------------------------------------

def build_incense_brazier_tall() -> dict:
    cv = Canvas(2, 3)  # 32x48

    # Opaque ground contact shadow
    cast_oval_shadow(cv, 17.0, 43.0, 10.5, 3.5)

    # 1. 3/4 Bronze Lotus & Sacred Tortoise Pedestal Base (x=5..26, y=34..45)
    # Lower octagonal bronze plinth ring
    cv.ellipse_fill(15.5, 41.5, 10.2, 3.4, c("midori", 0))
    cv.ellipse_fill(15.5, 40.8, 9.4, 2.9, c("soil", 2))
    # 3/4 visible top disk of bronze lotus base (y=36..41)
    cv.ellipse_fill(15.5, 39.2, 8.8, 2.8, c("midori", 2))
    cv.ellipse_fill(15.2, 38.8, 7.6, 2.2, c("straw", 3))
    ellipse_ring(cv, 15.5, 39.2, 8.8, 2.8, c("yellow", 4), c("soil", 1), 1.1)
    # Carved gilt lotus petals around pedestal
    for lx in (9, 12, 15, 18, 21):
        cv.px(lx, 41, c("yellow", 4))
        cv.px(lx, 42, c("straw", 3))

    # Bronze Sacred Tortoise (귀부) standing on the lotus disk supporting the crane!
    cv.ellipse_fill(15.5, 36.8, 5.2, 2.4, c("midori", 1))
    cv.ellipse_fill(15.2, 36.3, 4.2, 1.8, c("midori", 3))
    cv.px(14, 35, c("straw", 4))
    cv.px(16, 36, c("yellow", 4))
    # Tortoise head peeking forward-left
    cv.rect(9, 36, 12, 38, c("straw", 3))
    cv.px(9, 36, c("yellow", 4))

    # 2. Slender Tall Bronze Crane Legs (학 다리, y=26..36)
    cv.vline(14, 26, 36, c("straw", 4))
    cv.vline(15, 26, 36, c("soil", 1))
    cv.vline(17, 27, 36, c("straw", 3))
    cv.vline(18, 27, 36, c("midori", 1))
    # Knee joints
    cv.px(14, 31, c("yellow", 4))
    cv.px(17, 31, c("yellow", 3))

    # 3. Sculpted Bronze Crane Body Carrying Hollowed Lotus Censer Bowl on Back (y=17..28)
    # Plump feathered bronze crane torso (cx=16, cy=24)
    cv.ellipse_fill(16.0, 24.0, 7.2, 3.8, c("midori", 0))
    cv.ellipse_fill(15.8, 23.6, 6.2, 3.1, c("midori", 3))
    cv.ellipse_fill(14.8, 23.2, 4.5, 2.2, c("straw", 4))

    # Upturned Sculpted Bronze Tail Plumes on Right (x=21..27, y=17..25)
    for dy, tx in enumerate((22, 24, 25, 26)):
        line_px(cv, 20, 24 - dy, tx, 20 - dy, c("straw", 3 if dy % 2 == 0 else 4))
        cv.px(tx, 20 - dy, c("yellow", 4))
        cv.px(tx, 21 - dy, c("midori", 1))

    # Layered Spread Bronze Wing Feathers + Perforated Lotus Censer Lid on Back (x=10..22, y=18..24)
    cv.ellipse_fill(16.2, 20.5, 5.2, 2.5, c("soil", 1))
    cv.ellipse_fill(16.2, 20.0, 4.4, 2.0, c("straw", 4))
    ellipse_ring(cv, 16.2, 20.2, 4.6, 2.1, c("yellow", 5), c("midori", 2), 1.0)
    # Glowing red-amber incense embers peeking through censer vents!
    cv.px(15, 20, c("red", 4))
    cv.px(17, 20, c("orange", 4))
    cv.px(16, 19, c("yellow", 5))
    # Wing feather scallops along side
    for wx in (12, 14, 16, 18, 20):
        cv.px(wx, 23, c("yellow", 4))
        cv.px(wx, 24, c("midori", 1))

    # 4. Graceful S-Curved Crane Neck, Red-Crowned Head & Pointed Golden Beak (y=5..22)
    neck_pts = [
        (12, 22), (11, 20), (10, 18), (10, 16), (10, 14), (11, 12), (12, 10), (13, 8),
    ]
    for i in range(len(neck_pts) - 1):
        x0, y0 = neck_pts[i]
        x1, y1 = neck_pts[i + 1]
        line_px(cv, x0, y0, x1, y1, c("straw", 4))
        line_px(cv, x0 + 1, y0, x1 + 1, y1, c("midori", 3))
        line_px(cv, x0 + 2, y0, x1 + 2, y1, c("midori", 0))
    # Sleek Sculpted Crane Head (x=12..17, y=6..9) + Cinnabar Red Crown (단정학)!
    cv.ellipse_fill(14.8, 7.2, 2.8, 1.8, c("midori", 0))
    cv.ellipse_fill(14.6, 7.0, 2.2, 1.3, c("straw", 4))
    cv.hline(13, 16, 5, c("red", 4))   # iconic red crane crown!
    cv.px(14, 6, c("red", 3))
    cv.px(15, 7, c("ink", 0))          # crisp crane eye
    # Long pointed golden beak pointing right (x=17..22, y=7) holding suspended mini pearl-censer!
    line_px(cv, 17, 7, 22, 7, c("yellow", 5))
    line_px(cv, 17, 8, 20, 8, c("straw", 2))
    # Tiny golden incense ball hanging from beak tip (x=21..24, y=10..13)
    cv.vline(22, 8, 10, c("yellow", 3))
    cv.ellipse_fill(22.0, 11.2, 1.8, 1.6, c("soil", 1))
    cv.rect(21, 10, 23, 12, c("yellow", 4))
    cv.px(22, 11, c("red", 4))

    # 5. Delicate Curling Silver-White Incense Smoke Rising from Censer & Beak Pearl (y=1..18)
    smoke_pts = [
        (17, 17, "coolwhite", 4), (18, 16, "white", 6), (19, 15, "coolwhite", 4),
        (19, 14, "white", 5),     (18, 13, "coolwhite", 3),
        (24, 9, "coolwhite", 4),  (25, 8, "white", 6),  (25, 7, "coolwhite", 4),
        (24, 6, "white", 6),      (23, 5, "coolwhite", 4), (23, 4, "white", 5),
        (24, 3, "coolwhite", 3),  (25, 2, "white", 6),  (24, 1, "coolwhite", 4),
    ]
    for sx, sy, sr, si in smoke_pts:
        cv.px(sx, sy, c(sr, si))

    return {
        "id": "mu-w12-in-incense-brazier-tall",
        "name": "대전 학 모양 청동 장신 향로",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": ["murim", "indoor", "incense", "brazier", "crane", "bronze", "hall"],
        "description": "대전 실내 학 모양 청동 장신 향로",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# Preview Contact Sheet Renderer (3x Nearest-Neighbor -> /tmp/preview_w03.png)
# ---------------------------------------------------------------------------

def render_preview_3x(items: list[dict], out_path: Path) -> None:
    scale = 3
    cols = 4
    rows = (len(items) + cols - 1) // cols
    cell_w = 220
    cell_h = 230
    pad = 16
    sheet_w = cols * cell_w + pad * 2
    sheet_h = rows * cell_h + pad * 2

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 28, 42, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, it in enumerate(items):
        r = idx // cols
        col = idx % cols
        x0 = pad + col * cell_w
        y0 = pad + r * cell_h

        # Subtle warm slate card with checkerboard preview stage so both light & dark pixels pop
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(46, 44, 62, 255), outline=(88, 84, 110, 255))

        cv: Canvas = it["canvas"]
        sw, sh = cv.w * scale, cv.h * scale
        stage_x = x0 + (cell_w - sw) // 2
        stage_y = y0 + 14 + (180 - sh) // 2

        # 8px checkerboard behind sprite stage
        for cy in range(stage_y, stage_y + sh, 8):
            for cx in range(stage_x, stage_x + sw, 8):
                chk = ((cx - stage_x) // 8 + (cy - stage_y) // 8) % 2
                bg_c = (74, 72, 92, 255) if chk == 0 else (62, 60, 78, 255)
                draw.rectangle([cx, cy, min(stage_x + sw - 1, cx + 7), min(stage_y + sh - 1, cy + 7)], fill=bg_c)

        up = cv.im.resize((sw, sh), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (stage_x, stage_y))

        short_id = it["id"].replace("mu-w12-in-", "")
        label = f"{short_id} ({it['w']}x{it['h']})"
        draw.text((x0 + 10, y0 + cell_h - 24), label, fill=(236, 232, 220, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"[w03] Saved 3x preview -> {out_path} ({sheet_w}x{sheet_h})")


def main() -> None:
    items = [
        build_banquet_roundtable(),
        build_pill_alchemy_stove(),
        build_escort_strongbox(),
        build_hidden_weapon_cabinet(),
        build_calligraphy_wall(),
        build_bamboo_bath_tub(),
        build_wine_cellar_rack(),
        build_demon_throne(),
        build_tea_ceremony_mat(),
        build_prison_bamboo_cage(),
        build_map_strategy_table(),
        build_incense_brazier_tall(),
    ]
    verify_and_publish("w03", "murim-wuxia", items)
    render_preview_3x(items, Path("/tmp/preview_w03.png"))


if __name__ == "__main__":
    main()
