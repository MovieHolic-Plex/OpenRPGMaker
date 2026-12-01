#!/usr/bin/env python3
"""Carbon Medium object-gen-v2 Worker A09 — murim-wuxia Sect, Palace & Inn Interiors (22 pieces).

Authors 22 authentic 16px-grid 3/4 top-down Wuxia indoor structures, furniture,
containers, and wall-mounted props strictly locked to `fable-city.json`
(zero pure black, binary alpha, generous 3/4 top planes, material-colored contours,
and crisp opaque contact shadows), then verifies & publishes via `_pal.verify_and_publish`.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import Canvas, TRANSPARENT, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Shared Pixel-Sculpting Primitives
# ---------------------------------------------------------------------------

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


def cast_oval_shadow(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    col: tuple[int, int, int, int] | None = None,
) -> None:
    """Opaque bottom-right elliptical contact shadow on transparent pixels only."""
    sc = col or c("asphalt", 0)
    for y in range(max(0, int(cy - ry - 1)), min(cv.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(cv.w, int(cx + rx + 2))):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                if cv.get(x, y)[3] == 0:
                    cv.px(x, y, sc)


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
    """3/4 shaded elliptical rim (top-left lit, bottom-right shaded)."""
    if rx <= 0 or ry <= 0:
        return
    irx = max(0.5, rx - thickness)
    iry = max(0.5, ry - thickness)
    for y in range(max(0, int(cy - ry - 2)), min(cv.h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(cv.w, int(cx + rx + 3))):
            d_out = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            d_in = ((x - cx) / irx) ** 2 + ((y - cy) / iry) ** 2
            if d_out <= 1.0 and d_in >= 1.0:
                cv.px(x, y, col_tl if (x - cx) + (y - cy) * 1.35 < 0 else col_br)


def wood_grain(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "darkwood",
    base: int = 3,
    vertical: bool = False,
) -> None:
    """Subtle woven wood-grain fill within a single ramp."""
    for y in range(y0, y1):
        for x in range(x0, x1):
            k = (y * 5 + x * 13) % 13 if vertical else (x * 5 + y * 13) % 13
            if k == 0:
                idx = max(0, base - 1)
            elif k == 4:
                idx = base + 1
            else:
                idx = base
            cv.px(x, y, c(ramp, idx))


def draw_bitmap(
    cv: Canvas,
    x0: int,
    y0: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
) -> None:
    for dy, r in enumerate(rows):
        for dx, ch in enumerate(r):
            if ch in cmap:
                cv.px(x0 + dx, y0 + dy, cmap[ch])


# ---------------------------------------------------------------------------
# 1. mu-f18-in-lattice-hall-wall (structure, 4x3 = 64x48)
# ---------------------------------------------------------------------------

def build_lattice_hall_wall() -> dict:
    cv = Canvas(4, 3)  # 64x48

    # 1. 3/4 Top Architectural Cut-Plane of Nanmu Hall Wall (y=0..10)
    cv.hline(0, 64, 0, c("darkwood", 0))
    cv.hline(0, 64, 1, c("floorwood", 4))
    wood_grain(cv, 0, 2, 64, 9, "floorwood", 2)
    # Recessed lime-core strip inside wall thickness + mortise tenons over pillars
    for y in range(3, 7):
        for x in range(0, 64):
            cv.px(x, y, c("cream", 3 if (x + y) % 5 else 2))
    for px0 in (0, 30, 60):
        cv.outline_box(px0, 1, px0 + 4, 9, c("red", 2), c("darkwood", 0), hi=c("red", 4))
        cv.rect(px0 + 1, 4, px0 + 3, 6, c("yellow", 3))
    # Front lintel cornice beam overhang (y=9..12)
    cv.hline(0, 64, 9, c("red", 4))
    cv.hline(0, 64, 10, c("red", 2))
    cv.hline(0, 64, 11, c("darkwood", 0))

    # 2. Two Symmetrical Plaster & Lattice Window Bays (x=4..30 and x=34..60)
    for bx0, bx1 in ((4, 30), (34, 60)):
        # Upper cream lime-plaster frieze (y=12..17)
        for y in range(12, 18):
            for x in range(bx0, bx1):
                tone = 4 if y == 12 else (6 if (x + y * 3) % 7 != 0 else 5)
                cv.px(x, y, c("cream", tone))
        # Subtle painted red-and-gold decorative bracket scroll under beam
        cv.hline(bx0, bx1, 12, c("floorwood", 1))
        for sx in (bx0 + 2, bx1 - 5):
            cv.rect(sx, 13, sx + 3, 15, c("red", 3))
            cv.px(sx + 1, 13, c("yellow", 4))
        cv.hline(bx0 + 5, bx1 - 5, 15, c("cream", 4))

        # Geometric Wuxia Lattice Window (y=18..34)
        cv.outline_box(bx0 + 1, 18, bx1 - 1, 35, c("cream", 5), c("darkwood", 1))
        cv.outline_box(bx0 + 2, 19, bx1 - 2, 34, c("cream", 6), c("red", 2))
        # Warm golden lantern-lit rice paper glow inside lattice
        for y in range(20, 33):
            for x in range(bx0 + 3, bx1 - 3):
                d = abs(x - (bx0 + bx1) // 2) + abs(y - 26)
                col = c("yellow", 5) if d < 5 else (c("cream", 6) if d < 10 else c("cream", 5))
                cv.px(x, y, col)
        # Crisp Chinese Wanzi / octagon lattice muntins in floorwood & crimson
        mid_x = (bx0 + bx1) // 2
        mid_y = 26
        # Vertical & horizontal main lattice bars
        for lx in (bx0 + 6, mid_x, bx1 - 7):
            cv.vline(lx, 20, 33, c("floorwood", 2))
        for ly in (22, mid_y, 30):
            cv.hline(bx0 + 3, bx1 - 3, ly, c("floorwood", 2))
        # Central auspicious diamond/medallion knot
        cv.outline_box(mid_x - 3, mid_y - 3, mid_x + 4, mid_y + 4, c("yellow", 5), c("red", 2))
        cv.rect(mid_x - 1, mid_y - 1, mid_x + 2, mid_y + 2, c("red", 3))
        cv.px(mid_x, mid_y, c("yellow", 4))
        # Corner swastika/fret hooks
        for cx_k in (bx0 + 4, bx1 - 6):
            for cy_k in (20, 31):
                cv.rect(cx_k, cy_k, cx_k + 2, cy_k + 2, c("red", 2))
        # Projecting wooden window sill (y=35..36)
        cv.hline(bx0, bx1, 35, c("floorwood", 4))
        cv.hline(bx0, bx1, 36, c("darkwood", 1))

        # Lower Carved Nanmu Wainscot Dado Panels (y=37..45)
        wood_grain(cv, bx0, 37, bx1, 45, "floorwood", 2)
        for px_a, px_b in ((bx0 + 1, mid_x - 1), (mid_x + 1, bx1 - 1)):
            cv.outline_box(px_a, 38, px_b, 44, c("floorwood", 3), c("darkwood", 1), hi=c("floorwood", 4))
            pmx = (px_a + px_b) // 2
            cv.hline(pmx - 2, pmx + 2, 40, c("red", 2))
            cv.hline(pmx - 2, pmx + 2, 41, c("floorwood", 5))

    # 3. Three Crimson-Brown Nanmu Pillars (x=0..4, 30..34, 60..64) + Stone Drum Bases
    for px0 in (0, 30, 60):
        for y in range(11, 44):
            cv.px(px0, y, c("darkwood", 1))
            cv.px(px0 + 1, y, c("red", 3 if y % 7 != 0 else 4))
            cv.px(px0 + 2, y, c("red", 2))
            cv.px(px0 + 3, y, c("red", 0))
        # Gold-trimmed dougong collar at top of pillar
        cv.rect(px0, 12, px0 + 4, 15, c("red", 1))
        cv.hline(px0 + 1, px0 + 3, 13, c("yellow", 4))
        # Carved grey-stone pillar drum base (주초석, y=43..47)
        cv.rect(px0, 43, px0 + 4, 47, c("stone", 3))
        cv.hline(px0, px0 + 4, 43, c("stone", 5))
        cv.hline(px0, px0 + 4, 46, c("stone", 1))

    # 4. Continuous Stone Skirting Plinth (y=45..48)
    for x in range(0, 64):
        if x not in (0, 1, 2, 3, 30, 31, 32, 33, 60, 61, 62, 63):
            cv.px(x, 45, c("stone", 4))
            cv.px(x, 46, c("stone", 2))
        cv.px(x, 47, c("stone", 0))

    return {
        "id": "mu-f18-in-lattice-hall-wall",
        "name": "중원 격자창 남목 내벽",
        "type": "structure",
        "w": 4,
        "h": 3,
        "tags": ["murim-wuxia", "indoor", "wall", "lattice", "hall", "nanmu"],
        "description": "붉은 남목 기둥과 완자문 격자창, 회벽과 허리널이 조화된 중원 대전 내벽",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 2. mu-f18-in-stone-chamber-wall (structure, 4x3 = 64x48)
# ---------------------------------------------------------------------------

def build_stone_chamber_wall() -> dict:
    cv = Canvas(4, 3)  # 64x48

    # 1. 3/4 Top Cut-Plane of Thick Mountain Stone Chamber Wall (y=0..10)
    cv.hline(0, 64, 0, c("kawara", 0))
    cv.hline(0, 64, 1, c("kawara", 5))
    for y in range(2, 9):
        for x in range(0, 64):
            bx = (x + (4 if (y // 4) % 2 else 0)) % 12
            if y == 5 or bx == 0:
                col = c("kawara", 1)
            else:
                col = c("kawara", 3 if (x * 3 + y) % 5 else 4)
            cv.px(x, y, col)
    cv.hline(0, 64, 9, c("stone", 5))
    cv.hline(0, 64, 10, c("kawara", 1))

    # 2. Main Dressed Ashlar Stone Wall Courses (y=11..44)
    cv.brick_course(0, 11, 64, 44, ramp="stone", base_i=3, mortar_i=1, hi_i=4, row_h=6, brick_w=12)
    # Blend kawara slate variation blocks & damp meditation-cave crevices
    for y in range(11, 44):
        ry = (y - 11) % 6
        r_idx = (y - 11) // 6
        off = 6 if r_idx % 2 else 0
        for x in range(0, 64):
            rx = (x + off) % 12
            blk = ((x + off) // 12 + r_idx * 3) % 5
            if ry != 5 and rx != 0 and blk in (1, 3):
                cv.px(x, y, c("kawara", 4 if ry == 0 else (2 if blk == 1 else 3)))
    # Subtle moss/qi condensation at lower mortar joints
    for mx, my in ((7, 40), (8, 40), (21, 41), (22, 41), (39, 40), (40, 40), (57, 41)):
        cv.px(mx, my, c("midori", 2))

    # 3. Recessed Carved Martial Qi / Cloud-Scroll Relief Frieze Band (y=13..21)
    cv.hline(0, 64, 13, c("kawara", 0))
    cv.rect(0, 14, 64, 20, c("kawara", 1))
    cv.hline(0, 64, 20, c("stone", 5))
    # Repeating carved stone key-fret / cloud scroll motif across frieze
    motif = [
        "11111..11111",
        "1...1..1...1",
        "1.111..111.1",
        "1.1......1.1",
        "111111111111",
    ]
    for gx in range(2, 62, 14):
        draw_bitmap(cv, gx, 15, motif, {"1": c("stone", 4)})
        cv.px(gx + 5, 16, c("teal", 3))  # subtle carved jade-qi inlay dot

    # 4. Central Recessed Stone Martial Meditation Stele Niche (x=18..36, y=23..43)
    cv.outline_box(18, 23, 36, 43, c("kawara", 0), c("stone", 0))
    cv.outline_box(19, 24, 35, 42, c("kawara", 2), c("kawara", 1), hi=c("kawara", 4))
    # Engraved golden/jade Dantian meridian & Taiji emblem on stone stele
    cv.ellipse_fill(26.5, 31.5, 4.2, 4.2, c("kawara", 1))
    ellipse_ring(cv, 26.5, 31.5, 4.2, 4.2, c("stone", 5), c("kawara", 3), 1.1)
    cv.px(26, 30, c("teal", 4))
    cv.px(27, 33, c("stone", 6))
    for sy in (37, 39):
        cv.hline(22, 32, sy, c("stone", 4))

    # 5. Iron & Bronze Wall Sconce Torch on Right Bay (x=46..54, y=22..36) with Warm Glow
    # Warm torchlight wash on surrounding stone bricks
    for y in range(20, 33):
        for x in range(43, 58):
            dist = math.hypot(x - 50.0, y - 25.5)
            if dist <= 6.8 and cv.get(x, y) not in (c("kawara", 0), c("stone", 0)):
                if dist < 3.5:
                    cv.px(x, y, c("cream", 4))
                elif dist < 5.2:
                    cv.px(x, y, c("stone", 5))
    # Iron wall backplate & bracket arm
    cv.outline_box(48, 28, 53, 35, c("kuro", 2), c("kuro", 0))
    cv.px(50, 29, c("steel", 4))
    cv.rect(49, 31, 52, 33, c("kuro", 1))
    # Flared bronze oil cup (y=26..29) + blazing flame (y=21..26)
    cv.hline(47, 54, 27, c("cha", 5))
    cv.hline(48, 53, 28, c("cha", 3))
    cv.rect(49, 24, 52, 27, c("orange", 4))
    cv.rect(49, 23, 51, 26, c("yellow", 5))
    cv.px(50, 21, c("orange", 5))
    cv.px(50, 22, c("white", 6))
    cv.px(51, 24, c("red", 4))

    # 6. Heavy Stepped Bedrock Plinth Base (y=44..48)
    cv.hline(0, 64, 44, c("stone", 5))
    for x in range(0, 64):
        sep = (x % 16 == 0)
        cv.px(x, 45, c("kawara", 1 if sep else 3))
        cv.px(x, 46, c("kawara", 1 if sep else 2))
        cv.px(x, 47, c("kawara", 0))

    return {
        "id": "mu-f18-in-stone-chamber-wall",
        "name": "폐관수련 석실 암벽",
        "type": "structure",
        "w": 4,
        "h": 3,
        "tags": ["murim-wuxia", "indoor", "wall", "stone", "meditation", "dungeon"],
        "description": "양각 운문 프리즈와 수련 비석 감실, 횃불 벽등이 설치된 폐관수련 석실 암벽",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 3. mu-f18-in-sect-master-throne (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_sect_master_throne() -> dict:
    cv = Canvas(3, 3)  # 48x48

    # Opaque ground contact shadow
    cv.drop_shadow(4, 37, 47, 47)

    # 1. Stepped Stone & Crimson Carpet Dais (x=2..45, y=31..46)
    # 3/4 Top surface of dais platform (y=31..39)
    cv.outline_box(2, 31, 45, 40, c("stone", 4), c("stone", 1), hi=c("stone", 6))
    for x in range(4, 43):
        if x % 9 == 0:
            cv.vline(x, 32, 39, c("stone", 2))
    # Crimson & gold brocade carpet runner down center of dais + front steps
    cv.rect(13, 31, 34, 46, c("red", 2))
    cv.vline(13, 31, 46, c("yellow", 3))
    cv.vline(33, 31, 46, c("yellow", 3))
    cv.hline(14, 33, 32, c("red", 3))
    # Dais vertical stone front riser (y=40..45) + stepped center stair
    for x in range(2, 45):
        if not (13 <= x < 34):
            cv.px(x, 40, c("stone", 5))
            cv.px(x, 41, c("stone", 3))
            cv.px(x, 42, c("stone", 2))
            cv.px(x, 43, c("stone", 1))
            cv.px(x, 44, c("stone", 0))
    # Two-stepped crimson-carpeted front stair (x=11..36, y=40..46)
    for sy0, sh in ((40, 3), (43, 3)):
        cv.hline(11, 36, sy0, c("stone", 5))
        cv.rect(11, sy0 + 1, 13, sy0 + sh, c("stone", 2))
        cv.rect(34, sy0 + 1, 36, sy0 + sh, c("stone", 1))
        cv.hline(14, 33, sy0, c("red", 4))
        cv.hline(14, 33, sy0 + 1, c("red", 2))
        cv.hline(14, 33, sy0 + 2, c("red", 0))
    cv.hline(11, 36, 46, c("stone", 0))

    # 2. Wide Rosewood Taishi Master Throne (x=7..40, y=5..37)
    # Winged dragon-scroll top rail (x=6..41, y=5..10)
    cv.rect(8, 6, 39, 10, c("darkwood", 2))
    cv.hline(7, 40, 5, c("darkwood", 0))
    cv.hline(8, 39, 6, c("wood", 5))
    # Upturned scroll horn tips on left & right of top rail
    for sx, sdir in ((5, -1), (40, 1)):
        cv.rect(sx, 4, sx + 3, 8, c("darkwood", 1))
        cv.px(sx + (0 if sdir < 0 else 2), 4, c("wood", 5))
        cv.px(sx + 1, 5, c("red", 3))
    # Gold sect medallion at crown center
    cv.outline_box(21, 4, 26, 9, c("yellow", 4), c("darkwood", 0))
    cv.px(23, 6, c("yellow", 5))

    # Backrest rosewood frame & crimson lacquer side panels (x=9..38, y=10..23)
    cv.outline_box(9, 10, 38, 24, c("red", 1), c("darkwood", 0))
    cv.rect(10, 10, 13, 23, c("red", 2))
    cv.rect(34, 10, 37, 23, c("red", 1))
    cv.vline(10, 10, 23, c("wood", 4))
    cv.vline(37, 10, 23, c("darkwood", 1))

    # 3/4 Seat Deck (x=9..38, y=22..30)
    wood_grain(cv, 9, 22, 38, 30, "darkwood", 3)
    cv.hline(9, 38, 22, c("wood", 4))
    cv.hline(9, 38, 29, c("darkwood", 1))

    # Sweeping Carved Rosewood Armrests (left x=7..12, right x=35..40, y=17..30)
    for ax0 in (7, 35):
        # 3/4 top surface of wide armrest
        cv.outline_box(ax0, 17, ax0 + 5, 27, c("red", 2), c("darkwood", 0), hi=c("wood", 5))
        cv.vline(ax0 + 1, 18, 26, c("wood", 4))
        cv.px(ax0 + 2, 26, c("yellow", 4))  # brass scroll boss
        # Vertical armrest posts & throne legs down to dais (y=27..37)
        cv.rect(ax0 + 1, 27, ax0 + 4, 37, c("darkwood", 2))
        cv.vline(ax0 + 1, 27, 37, c("wood", 4))
        cv.vline(ax0 + 4, 27, 37, c("darkwood", 0))
    # Carved crimson-and-gold front apron & footrest stretcher (x=11..36, y=30..36)
    cv.outline_box(11, 30, 36, 34, c("red", 2), c("darkwood", 0))
    cv.hline(14, 33, 31, c("yellow", 4))
    cv.hline(11, 36, 35, c("wood", 4))
    cv.hline(11, 36, 36, c("darkwood", 0))

    # 3. Majestic White Tiger Pelt (백호피) Draped Over Backrest, Seat & Apron!
    # Backrest pelt body (x=13..34, y=9..23) + seat drape (x=13..34, y=23..30)
    for y in range(9, 31):
        half_w = 10 if y < 22 else 11
        for x in range(24 - half_w, 24 + half_w):
            # Scalloped fur silhouette on edges
            if x in (24 - half_w, 24 + half_w - 1) and (y % 3 == 0):
                continue
            if x <= 16 or y <= 11:
                col = c("white", 6)
            elif x >= 30:
                col = c("coolwhite", 3)
            else:
                col = c("white", 5 if (x + y) % 4 else 4)
            cv.px(x, y, col)
    # Bold black-slate White Tiger stripes (`kuro[0..2]`) radiating from spine
    stripes = [
        (16, 12, 20, 13), (27, 12, 31, 13),
        (15, 15, 21, 16), (26, 15, 32, 16),
        (16, 19, 20, 20), (27, 19, 31, 20),
        (14, 24, 19, 25), (28, 24, 33, 25),
        (15, 27, 20, 28), (27, 27, 32, 28),
    ]
    for sx0, sy0, sx1, sy1 in stripes:
        line_px(cv, sx0, sy0, sx1, sy1, c("kuro", 1))
    cv.vline(23, 11, 26, c("kuro", 2))  # subtle dorsal stripe

    # Draped White Tiger Head resting over front edge of seat (cx=23.5, y=27..35) + Paws
    for px_paw in (14, 31):
        cv.rect(px_paw, 29, px_paw + 3, 33, c("white", 5))
        cv.hline(px_paw, px_paw + 3, 32, c("kuro", 1))
    # Tiger head & ears
    cv.rect(19, 27, 21, 29, c("kuro", 1))
    cv.px(20, 28, c("white", 6))
    cv.rect(26, 27, 28, 29, c("kuro", 1))
    cv.px(26, 28, c("white", 5))
    cv.ellipse_fill(23.5, 31.0, 4.2, 3.3, c("kuro", 1))
    cv.ellipse_fill(23.5, 30.8, 3.4, 2.6, c("white", 6))
    # Forehead '王' tiger stripe + fierce amber eyes + pink nose
    cv.hline(22, 26, 29, c("kuro", 0))
    cv.px(23, 30, c("kuro", 0))
    cv.px(21, 31, c("yellow", 5))
    cv.px(25, 31, c("yellow", 5))
    cv.rect(23, 32, 25, 33, c("pink", 3))

    return {
        "id": "mu-f18-in-sect-master-throne",
        "name": "장문인 백호피 태사의자",
        "type": "tall_furniture",
        "w": 3,
        "h": 3,
        "tags": ["murim-wuxia", "indoor", "throne", "tiger-pelt", "sect-master", "chair"],
        "description": "석조 단상과 주홍 융단 위 백호 가죽을 걸친 자단목 장문인 태사의자",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 4. mu-f18-in-ancestral-spirit-altar (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------

def build_ancestral_spirit_altar() -> dict:
    cv = Canvas(4, 3)  # 64x48

    cv.drop_shadow(5, 39, 62, 46)

    # 1. Upper Stepped Spirit-Tablet Riser Shelf (x=7..57, y=14..23)
    cv.outline_box(7, 14, 57, 21, c("red", 3), c("darkwood", 0), hi=c("red", 4))
    cv.hline(8, 56, 15, c("yellow", 4))  # gold trim along back riser
    cv.outline_box(7, 20, 57, 24, c("red", 1), c("darkwood", 0))
    cv.hline(9, 55, 21, c("yellow", 3))

    # 2. Five Golden-Inscribed Ancestral Spirit Tablets (조사 위패, y=3..19)
    tablet_specs = [
        (12, 7, 6, 11),
        (20, 6, 6, 12),
        (29, 3, 7, 15),  # Tallest central Founding Patriarch tablet!
        (39, 6, 6, 12),
        (47, 7, 6, 11),
    ]
    for tx, ty, tw, th in tablet_specs:
        # Carved red/gold lotus pedestal base on upper tier
        cv.rect(tx - 1, ty + th - 2, tx + tw + 1, ty + th + 1, c("red", 2))
        cv.hline(tx - 1, tx + tw + 1, ty + th - 2, c("yellow", 4))
        # Rounded/stepped tablet crown + matte kuro body + gold border & vertical inscription
        cv.hline(tx + 1, tx + tw - 1, ty, c("yellow", 4))
        cv.outline_box(tx, ty + 1, tx + tw, ty + th - 2, c("kuro", 0), c("yellow", 3))
        mid_t = tx + tw // 2
        for gy in range(ty + 3, ty + th - 3, 2):
            cv.px(mid_t, gy, c("yellow", 5))
            if tw >= 7 and gy == ty + 5:
                cv.px(mid_t - 1, gy, c("yellow", 4))

    # 3. Main Wide 3/4 Red-Lacquer Offering Table (x=3..61, y=22..45)
    # 3/4 Tabletop plane (y=22..32)
    cv.outline_box(3, 22, 61, 32, c("red", 2), c("darkwood", 0), hi=c("red", 4))
    cv.outline_box(5, 24, 59, 30, c("red", 3), c("yellow", 3))

    # Carved front apron & sturdy lacquer legs (y=32..45)
    cv.outline_box(4, 32, 60, 38, c("red", 1), c("darkwood", 0))
    for kx in range(8, 56, 8):
        cv.rect(kx, 34, kx + 4, 36, c("yellow", 3))
    # Four sturdy red-lacquer legs with brass foot ferrules
    for lx in (5, 16, 45, 56):
        cv.rect(lx, 37, lx + 3, 45, c("red", 2))
        cv.vline(lx, 37, 45, c("red", 3))
        cv.vline(lx + 3, 37, 45, c("darkwood", 0))
        cv.rect(lx, 43, lx + 3, 45, c("yellow", 3))
    # Central embroidered gold & crimson altar frontal cloth (전안보, x=22..42, y=31..44)
    cv.outline_box(22, 31, 42, 44, c("red", 2), c("yellow", 3))
    cv.outline_box(24, 33, 40, 42, c("yellow", 4), c("red", 1))
    # Embroidered auspicious cloud/dragon medallion on cloth
    cv.ellipse_fill(31.5, 37.5, 4.0, 2.6, c("red", 3))
    cv.ellipse_fill(31.5, 37.5, 2.2, 1.4, c("yellow", 5))
    for fx in range(23, 41, 2):
        cv.px(fx, 44, c("yellow", 4))

    # 4. Ritual Offerings on 3/4 Tabletop: Brass Censer, Fruit Plates & Candlesticks
    # Twin tall brass candlesticks at outer corners (x=9, x=54)
    for cx_c in (9, 54):
        cv.rect(cx_c - 1, 26, cx_c + 2, 29, c("yellow", 3))
        cv.vline(cx_c, 22, 26, c("yellow", 4))
        cv.vline(cx_c, 19, 22, c("red", 4))  # red ritual candle
        cv.px(cx_c, 17, c("yellow", 5))
        cv.px(cx_c, 18, c("orange", 4))

    # Left porcelain fruit plate: golden pears / citrus pyramid (cx=19, cy=27)
    cv.ellipse_fill(19.0, 27.5, 4.8, 2.4, c("coolwhite", 2))
    cv.ellipse_fill(19.0, 27.0, 4.2, 1.9, c("white", 6))
    for fx, fy, fc in ((17, 26, 4), (20, 26, 5), (18, 25, 4), (19, 24, 5)):
        cv.rect(fx, fy, fx + 2, fy + 2, c("orange", fc))
    cv.px(19, 23, c("foliage", 4))

    # Right porcelain fruit plate: longevity peaches & apples (cx=45, cy=27)
    cv.ellipse_fill(45.0, 27.5, 4.8, 2.4, c("coolwhite", 2))
    cv.ellipse_fill(45.0, 27.0, 4.2, 1.9, c("white", 6))
    for fx, fy, rmp, ci in ((43, 26, "pink", 4), (46, 26, "red", 4), (44, 24, "pink", 5)):
        cv.rect(fx, fy, fx + 2, fy + 2, c(rmp, ci))
    cv.px(45, 23, c("foliage", 5))

    # Center Tripod Brass Censer (향로, cx=32, cy=26) + Three Glowing Incense Sticks + Smoke
    cv.px(29, 29, c("yellow", 2))
    cv.px(32, 30, c("yellow", 2))
    cv.px(35, 29, c("yellow", 2))
    cv.ellipse_fill(32.0, 26.8, 4.2, 2.6, c("yellow", 2))
    cv.ellipse_fill(31.8, 26.3, 3.5, 2.1, c("yellow", 4))
    cv.px(27, 25, c("yellow", 5))  # left ear handle
    cv.px(37, 25, c("yellow", 4))  # right ear handle
    cv.ellipse_fill(32.0, 25.2, 2.6, 1.1, c("straw", 3))  # incense ash bed
    for ix in (31, 32, 33):
        cv.vline(ix, 22, 25, c("red", 3))
        cv.px(ix, 21, c("orange", 5))
    # Delicate rising incense smoke wisps
    for sx, sy, wi in ((32, 20, 5), (31, 19, 6), (32, 18, 4), (33, 17, 6)):
        cv.px(sx, sy, c("white" if wi == 6 else "coolwhite", wi if wi < 6 else 6))

    return {
        "id": "mu-f18-in-ancestral-spirit-altar",
        "name": "조사 위패 제단과 향로",
        "type": "tall_furniture",
        "w": 4,
        "h": 3,
        "tags": ["murim-wuxia", "indoor", "altar", "spirit-tablet", "censer", "sect"],
        "description": "황금 조사 위패 5기와 과일 공양 접시, 삼족 황동 향로가 놓인 주칠 제단",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 5. mu-f18-in-cold-jade-bed (low_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------

def build_cold_jade_bed() -> dict:
    cv = Canvas(4, 3)  # 64x48

    # Ground contact shadow + outer frost-mist floor condensation
    cv.drop_shadow(6, 36, 61, 44)
    frost_clusters = [
        (3, 38, 3, 2), (7, 42, 4, 2), (16, 43, 5, 2), (29, 43, 6, 2),
        (44, 43, 5, 2), (56, 41, 4, 2), (59, 36, 3, 2), (4, 33, 3, 2),
    ]
    for fx, fy, fw, fh in frost_clusters:
        cv.rect(fx, fy, fx + fw, fy + fh, c("glass", 5))
        cv.px(fx + 1, fy, c("coolwhite", 5))
        cv.px(fx + fw // 2, fy, c("white", 6))

    # 1. Stepped Dark Slate Frost-Rimed Plinth (x=4..60, y=31..42)
    cv.outline_box(4, 31, 60, 42, c("kawara", 2), c("kawara", 0), hi=c("glass", 5))
    for x in range(5, 59):
        sep = (x % 14 == 0)
        cv.px(x, 38, c("kawara", 1 if sep else 3))
        cv.px(x, 39, c("glass", 2 if sep else 3))
        cv.px(x, 40, c("kawara", 1))
    # Frost icicle rime creeping onto plinth corners
    for rx in (5, 6, 18, 19, 38, 39, 56, 57):
        cv.px(rx, 38, c("coolwhite", 5))
        cv.px(rx, 39, c("glass", 5))

    # 2. Monolithic Translucent Pale-Jade Bed Block (한옥상, x=6..58, y=11..38)
    # 3/4 Top Sleeping Jade Slab (x=6..58, y=11..29 — 18px generous 3/4 plane!)
    for y in range(11, 29):
        for x in range(6, 58):
            # Subtle crystalline diagonal jade veining + top-left specular gleam
            diag = (x + y * 2)
            if x == 6 or y == 11:
                col = c("teal", 1)
            elif x == 57 or y == 28:
                col = c("teal", 2)
            elif x == 7 or y == 12:
                col = c("white", 6)
            elif diag % 17 in (0, 1):
                col = c("white", 6) if x < 34 else c("coolwhite", 5)
            elif diag % 11 == 3:
                col = c("glass", 6)
            elif (x - y * 2) % 13 == 0:
                col = c("teal", 4)
            else:
                col = c("teal", 5) if (x + y) % 3 != 0 else c("glass", 5)
            cv.px(x, y, col)

    # Carved Recessed Lotus-Qi Circulation Array in Center of Jade Slab (cx=35, cy=20)
    ellipse_ring(cv, 35.0, 20.0, 9.5, 5.2, c("teal", 3), c("white", 6), 1.2)
    ellipse_ring(cv, 35.0, 20.0, 5.2, 2.8, c("glass", 4), c("coolwhite", 5), 1.1)
    cv.rect(34, 19, 37, 21, c("white", 6))
    cv.px(35, 20, c("teal", 3))

    # Sculpted Cold-Jade Bolster Pillow on Left Head of Slab (옥침, x=9..17, y=13..26)
    cv.outline_box(9, 13, 17, 26, c("glass", 6), c("teal", 2))
    cv.rect(10, 14, 15, 25, c("coolwhite", 5))
    cv.vline(10, 14, 25, c("white", 6))
    cv.vline(15, 14, 25, c("teal", 4))
    # Concave neck rest in middle of jade pillow
    cv.rect(11, 17, 15, 22, c("teal", 5))
    cv.vline(12, 18, 21, c("glass", 5))

    # 3. Vertical Faceted Jade Front Face (x=6..58, y=29..38)
    cv.hline(6, 58, 29, c("white", 6))  # crisp sunlit front bevel!
    for y in range(30, 38):
        for x in range(6, 58):
            if x in (6, 57) or y == 37:
                col = c("teal", 0)
            elif y == 30:
                col = c("teal", 4) if x < 40 else c("glass", 4)
            elif 32 <= y <= 35 and (11 <= x <= 28 or 35 <= x <= 52):
                # Recessed archaic frost-scrolljade panels
                if y == 32 or x in (11, 35):
                    col = c("teal", 1)
                elif y == 35 or x in (28, 52):
                    col = c("glass", 5)
                else:
                    col = c("teal", 2) if (x + y) % 4 else c("glass", 3)
            else:
                col = c("teal", 3) if x < 32 else c("glass", 3)
            cv.px(x, y, col)

    # 4. Delicate Rising Chilled Qi Mist Wisps Above Bed Corners
    mist_pts = [
        (11, 9, 6), (12, 8, 5), (11, 7, 4),
        (28, 9, 5), (29, 8, 6), (29, 6, 4),
        (48, 9, 6), (49, 8, 5), (48, 7, 4),
        (54, 25, 6), (55, 24, 5),
    ]
    for mx, my, lv in mist_pts:
        cv.px(mx, my, c("white", 6) if lv == 6 else c("coolwhite", lv))

    return {
        "id": "mu-f18-in-cold-jade-bed",
        "name": "절세내공 한옥상 비취 침상",
        "type": "low_furniture",
        "w": 4,
        "h": 3,
        "tags": ["murim-wuxia", "indoor", "bed", "cold-jade", "cultivation", "qi"],
        "description": "냉기 서리가 감도는 반투명 담청옥 일체형 수련 침상과 옥침",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 6. mu-f18-in-alchemy-pill-furnace (tall_furniture, 3x4 = 48x64)
# ---------------------------------------------------------------------------

def build_alchemy_pill_furnace() -> dict:
    cv = Canvas(3, 4)  # 48x64

    cast_oval_shadow(cv, 25.0, 56.0, 19.5, 6.2)

    # 1. Octagonal Bagua Trigram Fire Plinth (cx=24, y=46..61)
    # 3/4 Octagonal top deck (y=46..56) + vertical stone skirt (y=56..61)
    cv.ellipse_fill(24.0, 53.5, 19.0, 6.5, c("stone", 0))
    cv.ellipse_fill(24.0, 52.0, 18.2, 6.0, c("stone", 2))
    cv.ellipse_fill(24.0, 50.8, 17.5, 5.6, c("stone", 4))
    ellipse_ring(cv, 24.0, 50.8, 16.5, 5.1, c("yellow", 4), c("orange", 3), 1.2)
    # Glowing Eight Trigrams (팔괘) runes around base rim
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg)
        tx = int(round(24.0 + math.cos(rad) * 13.5))
        ty = int(round(50.8 + math.sin(rad) * 4.1))
        cv.rect(tx - 1, ty, tx + 1, ty + 1, c("yellow", 5))
    # Blazing trigram fire pit at center beneath tripod cauldron (cx=24, cy=50.5)
    cv.ellipse_fill(24.0, 50.8, 8.5, 3.0, c("red", 2))
    cv.ellipse_fill(24.0, 50.5, 6.5, 2.2, c("orange", 4))
    cv.ellipse_fill(24.0, 50.3, 4.0, 1.4, c("yellow", 5))
    for fx, fy in ((20, 48), (23, 47), (26, 48), (28, 49)):
        cv.px(fx, fy, c("orange", 5))
        cv.px(fx, fy - 1, c("red", 4))

    # 2. Three Heavy Bronze Lion-Paw Tripod Legs (x=11, 23, 35)
    for lx, ly_end in ((11, 52), (23, 55), (35, 52)):
        for dy in range(41, ly_end):
            cv.px(lx - 1, dy, c("yellow", 4))
            cv.px(lx, dy, c("orange", 3))
            cv.px(lx + 1, dy, c("cha", 2))
            cv.px(lx + 2, dy, c("cha", 0))
        cv.rect(lx - 2, ly_end - 1, lx + 3, ly_end + 1, c("yellow", 3))

    # 3. Gourd-Shaped Bronze & Gold Bagua Pill Furnace Body (연단로, cx=24, y=9..45)
    # Curved bronze dragon-ear handles flanking lower belly (y=28..39)
    for side in (-1, 1):
        hx = 24 + side * 16
        for dy in range(28, 39):
            curve = int(round(math.sin((dy - 28) / 10.0 * math.pi) * 3.0)) * side
            cv.px(hx + curve, dy, c("yellow", 5 if side < 0 else 3))
            cv.px(hx + curve - side, dy, c("orange", 3))
            cv.px(hx + curve + side, dy, c("cha", 0))
        # Hanging jade/teal talisman ring on handle
        cv.rect(hx + side * 2 - 1, 39, hx + side * 2 + 1, 42, c("teal", 4))

    # Sculpt double-bulb gourd profile row by row (y=11..45)
    for y in range(11, 46):
        if y < 22:
            # Upper elixir chamber bulb (center y=16.5, rx=10.5)
            t = (y - 16.5) / 6.2
            rx = 10.8 * math.sqrt(max(0.15, 1.0 - t * t * 0.68))
        elif y <= 26:
            # Narrowed Bagua waist (y=22..26, rx ~ 7.5..8.5)
            rx = 7.6 + abs(y - 24.0) * 0.65
        else:
            # Broad lower alchemy belly (center y=35.5, rx=14.8)
            t = (y - 35.5) / 10.5
            rx = 14.8 * math.sqrt(max(0.12, 1.0 - t * t * 0.78))

        x0, x1 = int(round(24.0 - rx)), int(round(24.0 + rx))
        for x in range(x0, x1 + 1):
            nx = (x - 24.0) / max(1.0, rx)
            if x == x0 or x == x1 or y == 45:
                col = c("cha", 0)
            elif 22 <= y <= 25:
                # Patinated jade-verdigris & gold waist sash!
                if y in (22, 25):
                    col = c("yellow", 5 if nx < 0 else 3)
                else:
                    col = c("teal", 4 if (x % 3 == 0) else (3 if nx < 0.2 else 2))
            else:
                # Warm gilded bronze 3D cylinder shading (top-left lit) + verdigris accents
                if nx < -0.58:
                    col = c("orange", 3)
                elif nx < -0.20:
                    col = c("yellow", 5 if y in (13, 14, 29, 30, 31) else 4)
                elif nx < 0.22:
                    col = c("orange", 4 if y < 22 else 3)
                elif nx < 0.62:
                    col = c("teal", 2) if (x + y) % 9 == 0 else c("orange", 2)
                else:
                    col = c("orange", 0)
            cv.px(x, y, col)

    # Engraved Bagua Octagon Medallion on Upper Bulb (cx=24, cy=16)
    cv.outline_box(20, 14, 28, 20, c("teal", 2), c("yellow", 4))
    cv.rect(23, 16, 25, 18, c("teal", 5))  # glowing cyan elixir core window!

    # Arched Glowing Furnace Fire Vent on Front Belly (x=19..29, y=33..41)
    cv.outline_box(19, 33, 29, 41, c("orange", 4), c("cha", 0))
    cv.rect(20, 34, 28, 40, c("orange", 5))
    cv.rect(21, 35, 27, 39, c("yellow", 5))
    cv.px(23, 37, c("white", 6))
    # Iron grate bars across vent
    for gx in (22, 25):
        cv.vline(gx, 34, 40, c("cha", 1))

    # 4. 3/4 Top Lid Rim, Lotus Finial Crown & Swirling Immortal Pill Qi Vapor (y=1..12)
    cv.ellipse_fill(24.0, 11.2, 8.8, 3.2, c("cha", 0))
    cv.ellipse_fill(24.0, 10.8, 7.8, 2.6, c("yellow", 4))
    cv.ellipse_fill(24.0, 10.4, 5.6, 1.8, c("teal", 3))
    # Tiered golden lotus finial knob (y=5..10)
    cv.rect(22, 7, 26, 10, c("yellow", 4))
    cv.hline(21, 27, 8, c("orange", 4))
    cv.rect(23, 5, 25, 7, c("yellow", 5))
    cv.px(24, 4, c("teal", 5))
    # Swirling cyan-jade & gold medicinal qi wisps rising from furnace vents
    vapor = [
        (17, 8, "teal", 4), (16, 6, "teal", 5), (17, 4, "white", 6), (19, 2, "teal", 5),
        (31, 8, "teal", 4), (32, 6, "yellow", 5), (31, 4, "teal", 5), (29, 2, "white", 6),
        (24, 2, "yellow", 5), (25, 1, "teal", 5),
    ]
    for vx, vy, vr, vi in vapor:
        cv.px(vx, vy, c(vr, vi))

    return {
        "id": "mu-f18-in-alchemy-pill-furnace",
        "name": "단약 연단로 팔괘 화로",
        "type": "tall_furniture",
        "w": 3,
        "h": 4,
        "tags": ["murim-wuxia", "indoor", "alchemy", "furnace", "bagua", "pill"],
        "description": "팔괘 화염 석좌 위 청록 영기가 피어오르는 표주박형 황동·황금 연단로",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 7. mu-f18-in-acupoint-bronze-man (tall_furniture, 2x3 = 32x48)
# ---------------------------------------------------------------------------

def build_acupoint_bronze_man() -> dict:
    cv = Canvas(2, 3)  # 32x48

    cast_oval_shadow(cv, 17.5, 42.5, 11.5, 4.0)

    # 1. Stepped Carved Stone Pedestal (x=5..27, y=35..45)
    # 3/4 Top octagonal/rectangular stone surface (y=35..40)
    cv.outline_box(5, 35, 27, 41, c("stone", 4), c("stone", 0), hi=c("stone", 6))
    cv.ellipse_fill(16.0, 37.8, 7.5, 2.2, c("kawara", 2))
    # Front stone riser & engraved brass meridian plaque (y=40..45)
    cv.outline_box(4, 40, 28, 45, c("stone", 2), c("stone", 0), hi=c("stone", 4))
    cv.rect(12, 41, 20, 43, c("yellow", 4))
    cv.px(13, 41, c("yellow", 5))

    # 2. Life-Size Cast Bronze Meridian Statue (동인상, cx=16, y=3..38)
    def bronze_span(y: int, x0: int, x1: int) -> None:
        w = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                col = c("cha", 1)
            else:
                rel = (x - x0) / w
                if rel < 0.35:
                    col = c("yellow", 5) if y % 4 == 0 else c("yellow", 4)
                elif rel < 0.68:
                    col = c("yellow", 3) if y < 22 else c("cha", 5)
                else:
                    col = c("cha", 3)
            cv.px(x, y, col)

    # Topknot & Cranium (y=3..11)
    cv.rect(15, 3, 18, 5, c("yellow", 4))
    cv.px(15, 3, c("teal", 5))  # Baihui (백회혈) crown acupoint!
    for dy, hw in enumerate((2, 3, 3, 3, 3, 2)):
        bronze_span(5 + dy, 16 - hw, 16 + hw)
    # Subtle sculpted brow & eyes
    cv.px(14, 7, c("cha", 2))
    cv.px(18, 7, c("cha", 2))
    # Neck (y=11..12)
    bronze_span(11, 14, 18)
    bronze_span(12, 14, 18)

    # Broad Martial Shoulders, Torso & Pelvis (y=13..25)
    torso_widths = [6, 6, 5, 5, 5, 4, 4, 4, 4, 5, 5, 4]
    for dy, hw in enumerate(torso_widths):
        bronze_span(13 + dy, 16 - hw, 16 + hw)

    # Poised Outstretched Arms (palms open forward showing arm meridians, y=14..25)
    for dy in range(0, 11):
        # Left arm (viewer left, sunlit)
        lx = 9 - (dy // 3)
        bronze_span(14 + dy, lx, lx + 2)
        # Right arm (viewer right, shaded bronze)
        rx = 21 + (dy // 3)
        bronze_span(14 + dy, rx - 1, rx + 1)
    # Bronze hands at y=25..26
    cv.rect(6, 25, 8, 27, c("yellow", 4))
    cv.rect(24, 25, 26, 27, c("cha", 4))

    # Two Muscular Bronze Legs & Feet Planted on Stone Plinth (y=25..38)
    for y in range(25, 38):
        bronze_span(y, 11, 15)
        bronze_span(y, 17, 21)
    cv.rect(10, 37, 15, 39, c("yellow", 3))
    cv.rect(17, 37, 22, 39, c("cha", 3))

    # 3. Etched Meridian Channels (경맥) & Glowing Cyan Acupoint Nodes (혈도, teal/glass)
    # Central Ren-Mai conception vessel line down torso + arm/leg channels
    cv.vline(16, 12, 24, c("teal", 3))
    line_px(cv, 12, 14, 7, 24, c("teal", 3))
    line_px(cv, 20, 14, 24, 24, c("teal", 2))
    cv.vline(13, 26, 36, c("teal", 3))
    cv.vline(19, 26, 36, c("teal", 2))

    # Luminous pinpoint cyan acupoint dots!
    acupoints = [
        (16, 6, True),   # Yintang (인당)
        (16, 12, False), # Tiantu (천돌)
        (12, 14, True),  # Jianjing L (견정)
        (20, 14, False), # Jianjing R
        (16, 16, True),  # Tanzhong (단중혈)
        (14, 18, False),
        (18, 18, False),
        (16, 21, True),  # Qihai / Lower Dantian (기해·단전혈)
        (8, 19, True),   # Quchi L (곡지)
        (23, 19, False), # Quchi R
        (7, 25, True),   # Laogong L (노궁)
        (25, 25, False),
        (13, 29, True),  # Zusanli L (족삼리)
        (19, 29, False),
        (13, 34, True),  # Sanyinjiao L
        (19, 34, False),
    ]
    for ax, ay, bright in acupoints:
        cv.px(ax, ay, c("glass", 6) if bright else c("teal", 5))

    return {
        "id": "mu-f18-in-acupoint-bronze-man",
        "name": "경혈 수련 동인상",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": ["murim-wuxia", "indoor", "statue", "acupoint", "meridian", "bronze"],
        "description": "석조 좌대 위 청록색 경혈과 경맥이 빛나는 실물 크기 청동 경혈 동인상",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 8. mu-f18-in-guqin-zither-table (low_furniture, 4x2 = 64x32)
# ---------------------------------------------------------------------------

def build_guqin_zither_table() -> dict:
    cv = Canvas(4, 2)  # 64x32

    # Floor silk meditation cushion peeking behind/under table + table drop shadow
    cast_oval_shadow(cv, 31.0, 7.0, 8.0, 2.8)
    cv.ellipse_fill(30.0, 6.2, 7.2, 2.6, c("darkwood", 1))
    cv.ellipse_fill(30.0, 5.8, 6.4, 2.1, c("teal", 2))
    cv.ellipse_fill(29.5, 5.5, 4.8, 1.5, c("teal", 4))

    cv.drop_shadow(5, 22, 61, 29)

    # 1. Carved Low Rosewood Qin Table (고금상, x=4..60, y=8..28)
    # Generous 3/4 Polished Rosewood Tabletop (x=4..60, y=8..19)
    cv.outline_box(4, 8, 60, 19, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 5))
    wood_grain(cv, 6, 10, 58, 17, "darkwood", 3)
    cv.outline_box(6, 9, 58, 18, c("darkwood", 3), c("wood", 4))
    wood_grain(cv, 7, 10, 57, 17, "darkwood", 4)

    # Pierced Cloud-Scroll Apron & Scroll-Foot Rosewood Legs (y=19..28)
    cv.outline_box(5, 19, 59, 22, c("darkwood", 2), c("darkwood", 0))
    for kx in range(11, 53, 8):
        cv.rect(kx, 20, kx + 4, 21, c("wood", 4))
    # Left & right double scroll feet with acoustic lower stretcher
    for lx in (6, 54):
        cv.rect(lx, 21, lx + 4, 28, c("darkwood", 2))
        cv.vline(lx, 21, 28, c("wood", 4))
        cv.vline(lx + 3, 21, 28, c("darkwood", 0))
        # Inward scroll toe
        toe_x = lx + 4 if lx < 30 else lx - 2
        cv.rect(toe_x, 26, toe_x + 2, 28, c("wood", 3))
    cv.hline(10, 54, 24, c("darkwood", 2))
    cv.hline(10, 54, 25, c("darkwood", 0))

    # 2. Classic Black-Lacquered 7-String Guqin Zither on Tabletop (x=9..45, y=10..17)
    # Classic narrowed waist / flared head silhouette of Guqin
    for x in range(9, 46):
        # Classic Xiang / Yao waist narrows subtly around x=18 and x=34
        top_y = 11 if (16 <= x <= 20 or x <= 11) else 10
        bot_y = 15 if (16 <= x <= 20 or x <= 12) else 16
        for y in range(top_y, bot_y + 1):
            if y == bot_y or x in (9, 45):
                col = c("kuro", 0)
            elif y == top_y:
                col = c("kuro", 3)  # glossy black lacquer bevel
            else:
                col = c("kuro", 1)
            cv.px(x, y, col)
    # Rosewood bridge (악산, Yue-Shan) on right end (x=42..44) + tuning pegs
    cv.vline(43, 10, 16, c("wood", 5))
    cv.vline(11, 11, 15, c("wood", 4))
    # 13 tiny mother-of-pearl Hui (휘) harmonic studs gleaming along upper edge
    for hx in range(14, 41, 3):
        cv.px(hx, 11, c("white", 6))
    # Taut silk strings across black lacquer soundboard (represented cleanly at 1x)
    for sy_s, scol in ((12, c("straw", 4)), (13, c("coolwhite", 4)), (14, c("straw", 5))):
        for sx_s in range(12, 43):
            if (sx_s + sy_s) % 4 != 0:
                cv.px(sx_s, sy_s, scol)
    # Crimson silk tassels hanging off the left tail over table edge!
    cv.vline(9, 15, 23, c("red", 3))
    cv.vline(10, 16, 22, c("red", 4))
    cv.px(9, 23, c("red", 5))

    # 3. Miniature Celadon & Brass Incense Burner on Right End of Table (x=49..55, y=9..15)
    cv.ellipse_fill(52.0, 14.2, 2.8, 1.5, c("darkwood", 0))
    cv.ellipse_fill(52.0, 13.5, 2.6, 1.6, c("teal", 3))
    cv.ellipse_fill(51.8, 12.8, 2.0, 1.1, c("teal", 5))
    cv.rect(51, 11, 53, 12, c("yellow", 4))  # pierced brass lid
    # Delicate curling smoke above qin table
    for sx, sy, wi in ((52, 9, 5), (53, 7, 6), (52, 5, 4), (51, 3, 6), (52, 2, 3)):
        cv.px(sx, sy, c("white", 6) if wi == 6 else c("coolwhite", wi))

    return {
        "id": "mu-f18-in-guqin-zither-table",
        "name": "칠현금 고금 연주상",
        "type": "low_furniture",
        "w": 4,
        "h": 2,
        "tags": ["murim-wuxia", "indoor", "guqin", "zither", "table", "music"],
        "description": "흑칠 칠현금과 청자 소형 향로가 놓인 조각 자단목 고금 연주상",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 9. mu-f18-in-weiqi-stone-table (low_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_weiqi_stone_table() -> dict:
    cv = Canvas(3, 3)  # 48x48

    # Helper for carved stone drum stool (석고돈)
    def stone_stool(cx: int, ty: int) -> None:
        cast_oval_shadow(cv, cx + 1.2, ty + 10.5, 5.2, 2.4)
        for dy in range(2, 11):
            bulge = 4.6 if 4 <= dy <= 8 else 3.9
            for dx in range(-5, 6):
                if abs(dx) <= bulge:
                    if abs(dx) >= bulge - 0.8 or dy == 10:
                        col = c("stone", 0)
                    elif dy in (4, 8):
                        col = c("stone", 4 if dx < 1 else 2)  # drum stud ring
                    elif dx <= -2:
                        col = c("stone", 5)
                    elif dx <= 1:
                        col = c("stone", 3)
                    else:
                        col = c("stone", 1)
                    cv.px(cx + dx, ty + dy, col)
        cv.ellipse_fill(cx, ty + 2.2, 4.5, 2.2, c("stone", 1))
        cv.ellipse_fill(cx, ty + 1.8, 3.8, 1.8, c("stone", 5))
        cv.ellipse_fill(cx - 0.5, ty + 1.6, 2.3, 1.0, c("stone", 6))

    # Left & Right Player Stone Drum Stools
    stone_stool(7, 25)
    stone_stool(40, 25)

    # Central Round Stone Table Shadow + Pedestal Column (cx=24, y=27..43)
    cast_oval_shadow(cv, 25.5, 40.5, 10.5, 4.2)
    cv.ellipse_fill(24.0, 40.2, 8.8, 3.3, c("stone", 0))
    cv.ellipse_fill(24.0, 39.4, 8.0, 2.8, c("stone", 3))
    for y in range(27, 40):
        hw = 5 if y < 37 else 6
        for x in range(24 - hw, 24 + hw + 1):
            if x in (24 - hw, 24 + hw):
                col = c("stone", 0)
            elif x < 23:
                col = c("stone", 5)
            elif x < 26:
                col = c("stone", 3)
            else:
                col = c("stone", 1)
            cv.px(x, y, col)

    # Wide 3/4 Round Carved Granite Tabletop (cx=24.0, cy=20.0, rx=13.8, ry=8.8)
    # 3px vertical stone slab edge (cy=22.5) + flat top (cy=19.8)
    for dy_e in (2.8, 1.8, 0.9):
        cv.ellipse_fill(24.0, 19.8 + dy_e, 13.8, 8.6, c("stone", 0 if dy_e > 2.2 else 2))
    cv.ellipse_fill(24.0, 19.8, 13.6, 8.4, c("stone", 5))
    ellipse_ring(cv, 24.0, 19.8, 13.6, 8.4, c("stone", 6), c("stone", 2), 1.3)

    # Engraved 19x19-style Weiqi / Baduk Board Inlay (x=16..32, y=14..25)
    cv.outline_box(16, 14, 32, 25, c("cream", 4), c("stone", 1))
    for y in range(15, 24):
        for x in range(17, 31):
            # Subtle engraved grid weave
            is_line = (x % 2 == 1) or (y % 2 == 1)
            cv.px(x, y, c("cream", 3 if is_line else 5))

    # Active Mid-Game Wuxia Joseki Constellation (kuro black stones & white shell stones!)
    black_stones = [
        (19, 16), (20, 17), (18, 18), (21, 18), (25, 16),
        (26, 17), (24, 19), (22, 21), (27, 21), (20, 22), (25, 22),
    ]
    white_stones = [
        (21, 16), (22, 17), (19, 19), (23, 18), (27, 16),
        (25, 18), (23, 20), (26, 20), (19, 21), (24, 22), (28, 22),
    ]
    for bx, by in black_stones:
        cv.px(bx, by, c("kuro", 0))
    for wx, wy in white_stones:
        cv.px(wx, wy, c("white", 6))

    # Two Round Stone/Wood Bowls (바둑통) Holding Black & White Stones on Table Rim
    # Upper-left bowl (white stones)
    cv.ellipse_fill(13.8, 17.8, 2.4, 1.7, c("darkwood", 1))
    cv.ellipse_fill(13.8, 17.3, 1.9, 1.2, c("wood", 4))
    cv.px(13, 17, c("white", 6))
    cv.px(14, 17, c("coolwhite", 5))
    # Lower-right bowl (black stones)
    cv.ellipse_fill(34.2, 21.8, 2.4, 1.7, c("darkwood", 0))
    cv.ellipse_fill(34.2, 21.3, 1.9, 1.2, c("cedar", 4))
    cv.px(34, 21, c("kuro", 0))
    cv.px(35, 21, c("kuro", 2))

    return {
        "id": "mu-f18-in-weiqi-stone-table",
        "name": "대국 바둑판 원형 석상",
        "type": "low_furniture",
        "w": 3,
        "h": 3,
        "tags": ["murim-wuxia", "indoor", "weiqi", "baduk", "stone-table", "stool"],
        "description": "흑백 바둑돌 대국이 한창인 양각 바둑판 원형 화강석 탁자와 석고돈 2좌",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 10. mu-f18-in-secret-manual-shelf (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------

def build_secret_manual_shelf() -> dict:
    cv = Canvas(4, 3)  # 64x48

    cv.drop_shadow(5, 40, 62, 47)

    # 1. 3/4 Top Rosewood Cornice Deck (x=3..61, y=4..11)
    cv.outline_box(3, 4, 61, 11, c("darkwood", 4), c("darkwood", 0), hi=c("wood", 5))
    wood_grain(cv, 5, 5, 59, 10, "darkwood", 4)
    # Top-shelf artifacts: rolled bamboo scroll bundle (left) & jade seal manual box (right)
    cv.outline_box(10, 2, 21, 7, c("straw", 4), c("wood", 1), hi=c("straw", 5))
    cv.vline(15, 2, 7, c("red", 3))
    cv.outline_box(42, 2, 52, 7, c("teal", 3), c("teal", 0), hi=c("teal", 5))
    cv.rect(46, 4, 48, 6, c("yellow", 4))

    # 2. Tall Rosewood Bookcase Frame (x=3..61, y=11..45)
    cv.outline_box(3, 11, 61, 44, c("darkwood", 1), c("darkwood", 0))
    # Outer vertical stiles & two inner bay dividers -> 3 bays: (6..22), (24..40), (42..58)
    for vx in (3, 22, 40, 59):
        cv.rect(vx, 11, vx + 2, 44, c("darkwood", 3))
        cv.vline(vx, 11, 44, c("wood", 4))
    # Shelf horizontal planks at y=21, 31, 41
    for sy in (21, 31, 41):
        cv.hline(5, 59, sy, c("wood", 4))
        cv.hline(5, 59, sy + 1, c("darkwood", 2))

    # Helper: upright indigo thread-bound secret manuals (선장본 비급)
    def draw_manuals(x0: int, y_bot: int, widths: list[tuple[int, int]]) -> None:
        cx = x0
        for bw, bh in widths:
            y0 = y_bot - bh
            cv.outline_box(cx, y0, cx + bw, y_bot, c("navy", 3), c("navy", 0), hi=c("navy", 5))
            # White thread-stitch spine & vertical title tag
            cv.vline(cx + 1, y0 + 2, y_bot - 1, c("white", 6) if bw >= 4 else c("navy", 5))
            if bw >= 4:
                cv.px(cx + 2, y0 + 3, c("cream", 5))
            cx += bw

    # Helper: stacked flat indigo manuals with white pages showing on front edge
    def draw_flat_stack(x0: int, y_bot: int, w: int, count: int) -> None:
        for i in range(count):
            yb = y_bot - i * 3
            cv.hline(x0, x0 + w, yb - 3, c("navy", 4 if i == count - 1 else 2))
            cv.hline(x0 + 1, x0 + w - 1, yb - 2, c("cream", 5))
            cv.hline(x0, x0 + w, yb - 1, c("navy", 1))
            cv.px(x0 + w // 2, yb - 3, c("white", 6))

    # --- Tier 1 (y=12..21) ---
    # Bay 1: upright navy secret manuals
    draw_manuals(6, 21, [(4, 8), (3, 9), (4, 8), (4, 7)])
    # Bay 2: rolled bamboo slip bundles (죽간) tied with crimson cord
    for bx, by in ((25, 17), (31, 17), (28, 13)):
        cv.outline_box(bx, by, bx + 6, by + 4, c("straw", 4), c("wood", 1), hi=c("straw", 5))
        cv.vline(bx + 3, by, by + 4, c("red", 3))
    # Bay 3: upright celadon/wood scroll tubes (두루마리 통) holding rolled scrolls
    cv.outline_box(43, 14, 49, 21, c("teal", 2), c("teal", 0), hi=c("teal", 4))
    for sx, sh in ((44, 3), (46, 4), (47, 2)):
        cv.vline(sx, 14 - sh, 15, c("cream", 6))
        cv.px(sx, 14 - sh, c("red", 4))
    draw_manuals(50, 21, [(4, 8), (4, 9)])

    # --- Tier 2 (y=23..31) ---
    # Bay 1: padlocked jade secret manual casket + flat stack
    cv.outline_box(6, 25, 14, 31, c("teal", 3), c("teal", 0), hi=c("teal", 5))
    cv.rect(9, 27, 11, 29, c("yellow", 5))
    draw_flat_stack(15, 31, 6, 2)
    # Bay 2: dense upright secret manuals + tilted volume
    draw_manuals(25, 31, [(4, 8), (3, 8), (4, 7)])
    line_px(cv, 36, 30, 39, 24, c("navy", 4))
    line_px(cv, 37, 30, 39, 25, c("white", 5))
    # Bay 3: flat stacks + crimson masterwork manual box
    draw_flat_stack(43, 31, 7, 2)
    cv.outline_box(51, 25, 58, 31, c("red", 2), c("darkwood", 0), hi=c("red", 4))
    cv.px(54, 28, c("yellow", 5))

    # --- Tier 3 (y=33..41) ---
    # Bay 1: horizontal rolled scrolls cubby (4 scroll end-caps peeking out!)
    for sy_c in (35, 38):
        for sx_c in (7, 12, 17):
            cv.outline_box(sx_c, sy_c, sx_c + 4, sy_c + 3, c("cream", 5), c("wood", 1))
            cv.px(sx_c + 1, sy_c + 1, c("red", 3))
    # Bay 2: two carved jade & darkwood locked archive drawers
    cv.outline_box(25, 33, 39, 37, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 4))
    cv.outline_box(25, 37, 39, 41, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 4))
    cv.px(32, 35, c("yellow", 4))
    cv.px(32, 39, c("yellow", 4))
    # Bay 3: upright manuals + jade box
    draw_manuals(43, 41, [(4, 8), (4, 8)])
    cv.outline_box(52, 36, 58, 41, c("teal", 3), c("teal", 0), hi=c("teal", 5))
    cv.px(55, 38, c("yellow", 4))

    # 3. Carved Bracket Feet & Apron (y=43..47)
    for fx in (4, 21, 40, 56):
        cv.rect(fx, 43, fx + 4, 46, c("darkwood", 2))
        cv.px(fx + 1, 44, c("wood", 4))

    return {
        "id": "mu-f18-in-secret-manual-shelf",
        "name": "무공 비급 죽간 서가",
        "type": "tall_furniture",
        "w": 4,
        "h": 3,
        "tags": ["murim-wuxia", "indoor", "bookshelf", "secret-manual", "bamboo-slip", "jade-box"],
        "description": "청색 선장본 무공 비급과 죽간 두루마리, 비취 비급함이 가득 찬 자단목 서가",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 11. mu-f18-in-sword-display-cabinet (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_sword_display_cabinet() -> dict:
    cv = Canvas(3, 3)  # 48x48

    cv.drop_shadow(5, 40, 46, 47)

    # 1. 3/4 Top Rosewood Cornice Roof (x=3..45, y=3..10)
    cv.outline_box(3, 3, 45, 10, c("darkwood", 4), c("darkwood", 0), hi=c("wood", 5))
    wood_grain(cv, 5, 4, 43, 9, "darkwood", 4)
    # Brass corner brackets on cornice
    for bx in (4, 42):
        cv.rect(bx, 4, bx + 2, 6, c("yellow", 4))
        cv.rect(bx, 8, bx + 2, 10, c("yellow", 3))

    # 2. Open Lattice-Framed Display Showcase (x=4..44, y=10..34)
    cv.outline_box(4, 10, 44, 35, c("kuro", 0), c("darkwood", 0))
    # Deep crimson-plum silk backboard behind treasured swords
    for y in range(11, 34):
        for x in range(8, 40):
            cv.px(x, y, c("maple", 0 if (x + y) % 5 == 0 else 1))
    # Left & Right Geometric Rosewood Lattice Side Frames (x=5..8 and x=40..43)
    for lx in (5, 40):
        cv.rect(lx, 11, lx + 3, 34, c("darkwood", 3))
        for ly in range(13, 33, 4):
            cv.hline(lx, lx + 3, ly, c("wood", 4))
            cv.px(lx + 1, ly + 2, c("kuro", 0))

    # Notched Wooden Sword Rest Bars (upper at y=15, lower cradle at y=31)
    cv.hline(8, 40, 15, c("wood", 3))
    cv.hline(8, 40, 31, c("wood", 4))
    cv.hline(8, 40, 32, c("darkwood", 2))

    # 3. Four Upright Jeweled Masterwork Jian Swords & Tassel Scabbards!
    # Sword 1 (x=12): Bare Frost-Jade Treasured Jian
    cv.vline(12, 11, 13, c("yellow", 5))       # pommel
    cv.vline(12, 13, 16, c("darkwood", 4))     # cord grip
    cv.hline(10, 15, 16, c("yellow", 4))       # winged brass guard
    cv.px(12, 16, c("teal", 5))                # jade jewel in guard
    cv.vline(12, 17, 31, c("teal", 5))         # glowing jade-steel blade
    cv.vline(13, 17, 30, c("white", 6))
    cv.vline(10, 15, 22, c("red", 4))          # flowing crimson sword tassel

    # Sword 2 (x=20): Polished Mirror-Steel Grand Jian
    cv.vline(20, 11, 13, c("yellow", 5))
    cv.vline(20, 13, 16, c("red", 3))
    cv.hline(18, 23, 16, c("yellow", 5))
    cv.vline(20, 17, 31, c("white", 6))
    cv.vline(21, 17, 31, c("steel", 4))
    cv.vline(18, 15, 23, c("red", 3))
    cv.px(18, 23, c("red", 4))

    # Sword 3 (x=28): Sheathed Celadon-Jade & Gold Scabbard Jian
    cv.vline(28, 11, 13, c("yellow", 4))
    cv.vline(28, 13, 16, c("teal", 4))
    cv.hline(26, 31, 16, c("yellow", 4))
    cv.rect(27, 17, 30, 31, c("teal", 3))
    cv.vline(27, 17, 31, c("teal", 5))
    for gy in (19, 24, 29):
        cv.hline(27, 30, gy, c("yellow", 4))   # gold scabbard bands
    cv.vline(30, 16, 24, c("red", 4))

    # Sword 4 (x=36): Crimson-Lacquer & Steel Royal Jian
    cv.vline(36, 11, 13, c("yellow", 5))
    cv.vline(36, 13, 16, c("kuro", 2))
    cv.hline(34, 39, 16, c("steel", 5))
    cv.px(36, 16, c("red", 4))
    cv.rect(35, 17, 38, 31, c("red", 2))
    cv.vline(35, 17, 31, c("red", 4))
    for gy in (20, 26, 30):
        cv.hline(35, 38, gy, c("steel", 5))
    cv.vline(38, 16, 23, c("teal", 4))         # jade tassel cord

    # 4. Lower Double-Door Storage Cabinet Base (x=4..44, y=34..45)
    cv.outline_box(4, 34, 44, 45, c("darkwood", 2), c("darkwood", 0), hi=c("wood", 4))
    cv.outline_box(6, 36, 23, 43, c("darkwood", 3), c("darkwood", 1))
    cv.outline_box(25, 36, 42, 43, c("darkwood", 3), c("darkwood", 1))
    # Central round brass moon-lock plate
    cv.ellipse_fill(24.0, 39.5, 2.6, 2.6, c("yellow", 4))
    cv.px(23, 39, c("yellow", 5))
    cv.px(24, 40, c("darkwood", 0))
    # Sturdy corner bracket feet
    cv.rect(4, 44, 9, 46, c("darkwood", 1))
    cv.rect(39, 44, 44, 46, c("darkwood", 1))

    return {
        "id": "mu-f18-in-sword-display-cabinet",
        "name": "명검 보검 진열 각장",
        "type": "tall_furniture",
        "w": 3,
        "h": 3,
        "tags": ["murim-wuxia", "indoor", "sword", "cabinet", "jian", "weapon-rack"],
        "description": "보검과 비취·주칠 검집, 붉은 검수가 세워 진열된 격자 자단목 각장",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 12. mu-f18-in-wine-cellar-rack (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------

def build_wine_cellar_rack() -> dict:
    cv = Canvas(4, 3)  # 64x48

    cv.drop_shadow(5, 40, 62, 47)

    # Helper to sculpt one plump clay Shaoxing wine jar with pleated red cloth seal & '酒' paper diamond
    def draw_wine_jar(cx: int, cy_belly: int) -> None:
        # Glazed terracotta ovoid jar body (rx=7.2, ry=6.8)
        for dy in range(-6, 7):
            t = dy / 6.8
            rx = 7.2 * math.sqrt(max(0.15, 1.0 - t * t * 0.65))
            if dy < -4:
                rx = 4.6
            x0, x1 = int(round(cx - rx)), int(round(cx + rx))
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(1.0, rx)
                if x in (x0, x1) or dy == 6:
                    col = c("brick", 0)
                elif nx < -0.35 and dy < 2:
                    col = c("brick", 5) if (dx_gl := (x - cx)) == -3 and dy in (-3, -2) else c("brick", 4)
                elif nx < 0.25:
                    col = c("brick", 3) if dy < 2 else c("earth", 1)
                else:
                    col = c("brick", 2 if dy < 1 else 1)
                cv.px(x, cy_belly + dy, col)
        # Ceramic specular highlight dot on upper-left shoulder
        cv.rect(cx - 4, cy_belly - 3, cx - 2, cy_belly - 1, c("brick", 6))

        # Tilted diamond red/cream paper '酒' wine label on front belly!
        for dy_l in range(-2, 3):
            hw = 2 - abs(dy_l)
            for dx_l in range(-hw, hw + 1):
                cv.px(cx + dx_l, cy_belly + 1 + dy_l, c("red", 3))
        cv.px(cx, cy_belly + 1, c("cream", 6))
        cv.px(cx - 1, cy_belly + 1, c("yellow", 5))

        # Pleated Crimson Cloth Seal (홍포 봉인) draped over neck & mouth + straw rope tie!
        # Frilled red cloth skirt hanging over upper shoulder
        for dx_s in range(-5, 6):
            drop = 1 if dx_s % 2 == 0 else 0
            cv.px(cx + dx_s, cy_belly - 5 + drop, c("red", 2 if dx_s > 1 else 4))
        # Braided straw rope tie around neck (y = cy_belly - 6)
        cv.hline(cx - 4, cx + 5, cy_belly - 6, c("straw", 4))
        cv.px(cx - 2, cy_belly - 6, c("straw", 5))
        # 3/4 Rounded crimson cloth cap on top (y = cy_belly - 9 .. -7)
        cv.ellipse_fill(cx, cy_belly - 7.5, 4.8, 2.2, c("red", 1))
        cv.ellipse_fill(cx - 0.4, cy_belly - 8.0, 4.0, 1.8, c("red", 3))
        cv.ellipse_fill(cx - 1.0, cy_belly - 8.3, 2.2, 1.0, c("red", 5))

    # 1. Back Heavy Timber Uprights (x=4..7, 29..32, 56..59)
    for px0 in (4, 30, 56):
        cv.outline_box(px0, 8, px0 + 4, 46, c("wood", 2), c("darkwood", 0), hi=c("wood", 4))

    # 2. Lower Tier Timber Cradle & 3 Clay Wine Jars (cy_belly = 35)
    cv.outline_box(3, 40, 61, 44, c("wood", 3), c("darkwood", 0), hi=c("wood", 5))
    for jx in (13, 32, 50):
        draw_wine_jar(jx, 35)
    # Front timber retaining rail across lower jars (y=39..42)
    cv.outline_box(3, 40, 61, 43, c("wood", 3), c("darkwood", 0), hi=c("wood", 5))
    for px0 in (4, 30, 56):
        cv.rect(px0 + 1, 40, px0 + 3, 45, c("wood", 4))
        cv.px(px0 + 1, 41, c("yellow", 3))  # iron/brass bolt stud

    # 3. Upper Tier 3/4 Timber Shelf & 3 Clay Wine Jars (cy_belly = 16)
    # Visible 3/4 shelf deck (y=21..26)
    cv.outline_box(3, 21, 61, 26, c("wood", 4), c("darkwood", 0), hi=c("wood", 6))
    for jx in (13, 32, 50):
        draw_wine_jar(jx, 16)
    # Front notched cradle rail across upper jars (y=21..24)
    cv.outline_box(3, 22, 61, 25, c("wood", 3), c("darkwood", 0), hi=c("wood", 5))
    for px0 in (4, 30, 56):
        cv.px(px0 + 1, 23, c("yellow", 3))

    return {
        "id": "mu-f18-in-wine-cellar-rack",
        "name": "소흥주 봉인 술독 선반",
        "type": "tall_furniture",
        "w": 4,
        "h": 3,
        "tags": ["murim-wuxia", "indoor", "wine", "jar", "rack", "inn", "cellar"],
        "description": "붉은 천으로 봉인한 소흥주 도기 술독 6개가 2단으로 놓인 육중한 목재 선반",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 13. mu-f18-in-baxian-banquet-table (low_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_baxian_banquet_table() -> dict:
    cv = Canvas(3, 3)  # 48x48

    # 1. Back Bench (x=14..34, y=3..9)
    cv.drop_shadow(15, 7, 35, 10)
    cv.outline_box(14, 3, 34, 8, c("floorwood", 3), c("darkwood", 0), hi=c("floorwood", 5))
    cv.rect(15, 7, 17, 10, c("darkwood", 2))
    cv.rect(31, 7, 33, 10, c("darkwood", 2))

    # 2. Left & Right Side Benches (x=2..9 and x=39..46, y=15..33)
    for bx0 in (2, 39):
        cv.drop_shadow(bx0 + 1, 29, bx0 + 8, 35)
        cv.outline_box(bx0, 15, bx0 + 7, 29, c("floorwood", 3), c("darkwood", 0), hi=c("floorwood", 5))
        wood_grain(cv, bx0 + 1, 16, bx0 + 6, 28, "floorwood", 3, vertical=True)
        cv.rect(bx0 + 1, 29, bx0 + 3, 34, c("darkwood", 2))
        cv.rect(bx0 + 4, 29, bx0 + 6, 34, c("darkwood", 1))

    # 3. Square Rosewood Baxian Table (팔선탁, x=10..38, y=9..37)
    cv.drop_shadow(12, 33, 39, 39)
    # Generous 3/4 Square Tabletop (x=10..38, y=9..28)
    cv.outline_box(10, 9, 38, 28, c("darkwood", 3), c("darkwood", 0), hi=c("floorwood", 5))
    cv.outline_box(12, 11, 36, 26, c("floorwood", 3), c("darkwood", 2))
    wood_grain(cv, 13, 12, 35, 25, "floorwood", 3)

    # Carved Apron & Corner Rosewood Legs (y=28..37)
    cv.outline_box(11, 28, 37, 31, c("darkwood", 2), c("darkwood", 0))
    cv.hline(14, 34, 29, c("floorwood", 4))
    for lx in (11, 34):
        cv.rect(lx, 30, lx + 3, 37, c("darkwood", 2))
        cv.vline(lx, 30, 37, c("floorwood", 4))
        cv.vline(lx + 2, 30, 37, c("darkwood", 0))

    # 4. Wuxia Inn Banquet Spread on Tabletop!
    # Centerpiece: Glazed Roast Duck (오리구이) on oval white porcelain platter (cx=23, cy=18)
    cv.ellipse_fill(23.0, 18.8, 6.2, 3.6, c("coolwhite", 2))
    cv.ellipse_fill(23.0, 18.2, 5.5, 3.0, c("white", 6))
    # Garnish greens under roast duck
    cv.ellipse_fill(23.0, 18.4, 4.2, 2.0, c("foliage", 4))
    # Crispy amber-glazed roast duck body + drumstick
    cv.ellipse_fill(22.8, 17.6, 3.6, 2.0, c("orange", 3))
    cv.ellipse_fill(22.4, 17.2, 2.5, 1.3, c("orange", 4))
    cv.px(22, 17, c("yellow", 5))
    cv.rect(25, 16, 27, 18, c("orange", 4))  # drumstick

    # Upper-right: Blue-and-white porcelain wine pot (청화백자 주전자, x=29..34, y=11..17)
    cv.ellipse_fill(31.5, 15.0, 2.4, 2.0, c("blue", 3))
    cv.ellipse_fill(31.5, 14.6, 1.9, 1.5, c("white", 6))
    cv.px(31, 15, c("blue", 4))
    cv.px(31, 12, c("blue", 3))   # lid knob
    cv.px(29, 14, c("white", 6))  # spout
    cv.px(34, 14, c("blue", 2))   # handle

    # Upper-left: Bamboo steamer basket with 3 white mantou buns (x=13..19, y=12..17)
    cv.ellipse_fill(16.0, 15.0, 3.0, 2.0, c("straw", 2))
    cv.ellipse_fill(16.0, 14.3, 2.6, 1.6, c("straw", 4))
    for mx, my in ((15, 14), (17, 14), (16, 13)):
        cv.px(mx, my, c("white", 6))

    # Four tiny porcelain wine cups + ivory chopsticks at all 4 seats!
    for cx_cup, cy_cup in ((23, 12), (23, 23), (14, 19), (32, 20)):
        cv.rect(cx_cup, cy_cup, cx_cup + 2, cy_cup + 2, c("white", 6))
        cv.px(cx_cup, cy_cup, c("teal", 4))
    cv.hline(20, 26, 24, c("cream", 6))  # front chopsticks

    # 5. Front Bench Overlapping Lower Table Apron (x=14..34, y=36..45)
    cv.drop_shadow(15, 42, 36, 46)
    cv.outline_box(14, 36, 34, 41, c("floorwood", 4), c("darkwood", 0), hi=c("floorwood", 5))
    cv.rect(15, 41, 18, 45, c("darkwood", 2))
    cv.vline(15, 41, 45, c("floorwood", 4))
    cv.rect(30, 41, 33, 45, c("darkwood", 2))
    cv.vline(30, 41, 45, c("floorwood", 4))
    cv.hline(17, 31, 43, c("darkwood", 1))

    return {
        "id": "mu-f18-in-baxian-banquet-table",
        "name": "객잔 팔선탁 연회상",
        "type": "low_furniture",
        "w": 3,
        "h": 3,
        "tags": ["murim-wuxia", "indoor", "inn", "banquet", "table", "baxian", "food"],
        "description": "오리구이와 청화백자 주전자, 찐빵 찜기가 차려진 정사각 팔선탁과 4면 장의자",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 14. mu-f18-in-landscape-screen (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------

def build_landscape_screen() -> dict:
    cv = Canvas(4, 3)  # 64x48

    # 4 hinged panels with alternating zig-zag depth (y_top = 4->7, 7->4, 4->7, 7->4)
    panels = [
        (3, 17, 4, 7),
        (17, 32, 7, 4),
        (32, 47, 4, 7),
        (47, 61, 7, 4),
    ]
    panel_h = 35

    # Opaque zig-zag ground contact shadow + stabilizer wooden shoe feet
    for x0, x1, yt0, yt1 in panels:
        ym = (yt0 + yt1) // 2 + panel_h
        cv.drop_shadow(x0 + 2, ym, x1 + 3, ym + 5)

    for p_idx, (x0, x1, yt0, yt1) in enumerate(panels):
        pw = max(1, x1 - x0 - 1)
        for x in range(x0, x1):
            t = (x - x0) / pw
            yt = int(round(yt0 + (yt1 - yt0) * t))
            yb = yt + panel_h

            # 2px 3/4 top beveled rosewood edge of folding screen!
            cv.px(x, yt - 2, c("darkwood", 0))
            cv.px(x, yt - 1, c("wood", 5 if p_idx % 2 == 1 else 4))

            for y in range(yt, yb):
                dy = y - yt
                # Outer rosewood frame & lower carved wood dado (dy >= 28)
                if x == x0 or x == x1 - 1 or dy == 0 or dy == panel_h - 1 or dy == 28:
                    col = c("darkwood", 0 if (x == x1 - 1 or dy == panel_h - 1) else 2)
                elif x in (x0 + 1, x1 - 2) or dy in (1, 27):
                    col = c("wood", 4 if p_idx % 2 == 1 else 3)
                elif dy > 28:
                    # Carved rosewood fret panel at bottom of screen
                    col = c("darkwood", 3 if (x + dy) % 4 else 4)
                else:
                    # Continuous Panoramic Ink-and-Jade Shan-Shui Landscape Painting (dy = 2..26)!
                    gx = x  # global x across all 4 panels (3..60)
                    # Distant misty mountain ridge
                    far_y = int(round(9.5 - 3.5 * math.sin((gx - 6) * 0.13) - 2.0 * math.cos(gx * 0.27)))
                    # Foreground dramatic jade-cliff peak (tall peak around gx=22 and gx=48)
                    near_y = int(round(16.0 - 6.5 * math.exp(-((gx - 21) / 7.5) ** 2) - 5.5 * math.exp(-((gx - 49) / 7.0) ** 2)))

                    if dy < far_y:
                        col = c("cream", 6 if p_idx % 2 == 1 else 5)
                    elif dy <= far_y + 3:
                        col = c("kawara", 4 if dy == far_y else 5)
                    elif dy < near_y:
                        # Floating valley mist band!
                        col = c("cream", 6) if (gx + dy) % 5 != 0 else c("coolwhite", 5)
                    elif 21 <= gx <= 23 and near_y + 2 <= dy <= 24:
                        # Cascading white waterfall down cliff!
                        col = c("white", 6) if gx == 22 else c("glass", 5)
                    elif dy >= 23:
                        # Misty jade river & ink shoals at bottom of painting
                        col = c("cream", 5) if (dy == 24 and gx % 3 != 0) else c("teal", 4)
                    else:
                        # Blue-green mineral jade & ink cliff crags (청록산수)
                        if dy == near_y:
                            col = c("ink", 1)
                        elif (gx + dy) % 3 == 0:
                            col = c("teal", 3 if p_idx % 2 == 0 else 4)
                        else:
                            col = c("midori", 3 if dy > near_y + 4 else 4)
                cv.px(x, y, col)

        # Brass hinge plates between panels
        if p_idx > 0:
            hy_top = yt0 + 5
            hy_bot = yt0 + 23
            cv.rect(x0 - 1, hy_top, x0 + 1, hy_top + 2, c("yellow", 4))
            cv.rect(x0 - 1, hy_bot, x0 + 1, hy_bot + 2, c("yellow", 4))

    # Gnarled sumi-ink pine tree silhouette on Panel 1 cliff + tiny red artist seal on Panel 4
    for px_p, py_p in ((9, 18), (9, 17), (10, 16), (8, 16), (11, 16), (9, 15), (7, 15), (10, 15)):
        cv.px(px_p, py_p, c("ink", 0))
    cv.rect(55, 10, 57, 13, c("red", 3))  # vermilion seal stamp (낙관)

    # Stabilizer rosewood shoe feet at panel hinges (x=3, 17, 32, 47, 59)
    for fx, fy in ((3, 39), (16, 42), (31, 39), (46, 42), (58, 39)):
        cv.outline_box(fx, fy, fx + 3, fy + 5, c("darkwood", 2), c("darkwood", 0), hi=c("wood", 4))

    return {
        "id": "mu-f18-in-landscape-screen",
        "name": "산수화 자단목 병풍",
        "type": "tall_furniture",
        "w": 4,
        "h": 3,
        "tags": ["murim-wuxia", "indoor", "screen", "folding-screen", "landscape", "painting"],
        "description": "운무 낀 청록 산수화와 폭포, 소나무가 그려진 4폭 접이식 자단목 병풍",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 15. mu-f18-in-canopy-silk-bed (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------

def build_canopy_silk_bed() -> dict:
    cv = Canvas(4, 3)  # 64x48

    cv.drop_shadow(5, 39, 62, 47)

    # 1. 3/4 Top Carved Rosewood Canopy Roof & Crimson Silk Skylight (x=4..60, y=2..11)
    cv.outline_box(4, 2, 60, 11, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 5))
    cv.outline_box(7, 4, 57, 9, c("red", 2), c("yellow", 3))
    for x in range(8, 56, 6):
        cv.vline(x, 4, 9, c("red", 3))
    # Scalloped crimson & pink embroidered silk valance hanging from canopy (y=11..15)
    for x in range(6, 58):
        scallop = 15 if ((x - 6) // 4) % 2 == 0 else 14
        for y in range(11, scallop):
            cv.px(x, y, c("red", 3 if y < 13 else 2))
        cv.px(x, scallop, c("yellow", 4))

    # 2. Recessed Back Lattice Screen & Soft Blush Silk Backdrop (x=7..57, y=14..24)
    cv.rect(7, 14, 57, 24, c("pink", 1))
    for x in range(14, 50):
        cv.px(x, 16, c("pink", 2))
        if x % 5 == 0:
            cv.vline(x, 15, 23, c("darkwood", 2))
    # Painted peony roundel on back headboard
    cv.ellipse_fill(32.0, 18.5, 4.5, 2.8, c("cream", 5))
    cv.ellipse_fill(32.0, 18.5, 2.2, 1.5, c("pink", 4))
    cv.px(32, 18, c("yellow", 5))

    # 3. Generous 3/4 Bed Mattress, Silk Sheet, Pillows & Embroidered Quilt (x=6..58, y=22..37)
    # Cream silk bottom sheet on left head & upper strip
    cv.outline_box(6, 22, 58, 37, c("cream", 5), c("darkwood", 1), hi=c("cream", 6))
    # Two plump embroidered silk bolster pillows on left head (x=9..18, y=23..35)
    for py0 in (23, 29):
        cv.outline_box(9, py0, 18, py0 + 6, c("pink", 4), c("red", 2), hi=c("pink", 5))
        cv.rect(12, py0 + 2, 15, py0 + 4, c("yellow", 4))
    # Lush Crimson & Blush-Pink Peony Embroidered Quilt (x=20..57, y=23..36)
    for y in range(23, 36):
        for x in range(20, 57):
            if x < 23:
                # Folded-back pale pink silk collar of quilt!
                col = c("pink", 5 if y < 30 else 4)
            elif (x + y) % 9 == 0:
                col = c("red", 2)
            else:
                col = c("red", 3 if y < 31 else 2)
            cv.px(x, y, col)
    # Embroidered peony blossoms & jade leaves on quilt top plane
    for px_f, py_f in ((30, 27), (41, 29), (49, 26), (35, 32)):
        cv.rect(px_f - 1, py_f - 1, px_f + 2, py_f + 2, c("pink", 4))
        cv.px(px_f, py_f, c("yellow", 5))
        cv.px(px_f - 2, py_f, c("teal", 4))
        cv.px(px_f + 2, py_f + 1, c("pink", 5))

    # 4. Four Carved Rosewood Canopy Posts & Gathered Silk Curtains (비단 휘장)
    # Back corner posts peeking inside
    cv.vline(8, 14, 23, c("darkwood", 2))
    cv.vline(55, 14, 23, c("darkwood", 2))
    # Gathered crimson & pink silk curtains draped down left (x=7..16) and right (x=48..57), tied at y=25!
    for side in (-1, 1):
        cx_post = 6 if side < 0 else 57
        for y in range(14, 38):
            # Curtain narrows to golden tie-back knot at y=25, then flares softly
            w_curt = int(round(3.2 + abs(y - 25) * 0.42))
            for dx in range(w_curt):
                px_x = cx_post + (dx if side < 0 else -dx)
                fold = dx % 3
                if fold == 0:
                    col = c("pink", 4 if side < 0 else 3)
                elif fold == 1:
                    col = c("red", 4 if y < 25 else 3)
                else:
                    col = c("red", 2)
                cv.px(px_x, y, col)
        # Golden silk tie-back cord & tassel at waist (y=25..29)
        tx = cx_post + (2 if side < 0 else -3)
        cv.rect(tx, 25, tx + 3, 27, c("yellow", 5))
        cv.vline(tx + 1, 27, 31, c("yellow", 4))

    # Front Left & Right Carved Rosewood Corner Posts (x=4..7 and x=57..60, y=10..45)
    for px0 in (4, 57):
        cv.outline_box(px0, 10, px0 + 3, 45, c("darkwood", 3), c("darkwood", 0))
        cv.vline(px0 + 1, 11, 44, c("wood", 4))

    # 5. Carved Rosewood Bedstead Apron & Front Footstool Step (답상, y=37..46)
    cv.outline_box(6, 37, 58, 42, c("darkwood", 2), c("darkwood", 0), hi=c("wood", 4))
    for kx in range(11, 53, 9):
        cv.rect(kx, 39, kx + 4, 41, c("red", 2))
    # Low wooden step-bench in front center (x=19..45, y=41..46)
    cv.outline_box(19, 41, 45, 45, c("wood", 4), c("darkwood", 0), hi=c("wood", 5))
    cv.rect(20, 44, 23, 46, c("darkwood", 1))
    cv.rect(41, 44, 44, 46, c("darkwood", 1))

    return {
        "id": "mu-f18-in-canopy-silk-bed",
        "name": "규방 비단 휘장 침대",
        "type": "tall_furniture",
        "w": 4,
        "h": 3,
        "tags": ["murim-wuxia", "indoor", "bed", "canopy", "silk", "boudoir"],
        "description": "주홍·연분홍 비단 휘장과 모란 자수 금수 이불이 깔린 자단목 4기둥 규방 침대",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 16. mu-f18-in-crane-incense-stand (tall_furniture, 1x3 = 16x48)
# ---------------------------------------------------------------------------

def build_crane_incense_stand() -> dict:
    cv = Canvas(1, 3)  # 16x48

    cast_oval_shadow(cv, 8.8, 44.2, 6.2, 2.5)

    # 1. Round Bronze Plinth & Sacred Longevity Turtle Base (귀좌, cx=8, y=34..45)
    cv.ellipse_fill(8.0, 43.2, 5.8, 2.3, c("cha", 0))
    cv.ellipse_fill(8.0, 42.4, 5.2, 2.0, c("yellow", 3))
    cv.ellipse_fill(7.8, 41.9, 4.4, 1.5, c("yellow", 4))
    # Bronze turtle standing on plinth (patinated teal shell + golden bronze head & flippers)
    cv.rect(3, 39, 5, 41, c("yellow", 3))   # front-left flipper
    cv.rect(11, 39, 13, 41, c("cha", 3))    # front-right flipper
    cv.ellipse_fill(8.0, 38.2, 4.4, 2.8, c("teal", 1))
    cv.ellipse_fill(7.8, 37.8, 3.6, 2.2, c("teal", 3))
    cv.px(7, 37, c("teal", 5))              # hexagonal shell highlight
    cv.px(9, 38, c("yellow", 4))
    # Upturned turtle head on left-front (x=3..5, y=35..38)
    cv.rect(3, 36, 5, 38, c("yellow", 4))
    cv.px(3, 36, c("yellow", 5))

    # 2. Slender Bronze & Patinated White-Jade Crane Standing on Turtle (y=12..36)
    # Slender bronze crane legs (one straight, one bent knee)
    cv.vline(8, 27, 37, c("yellow", 4))
    cv.vline(9, 27, 37, c("cha", 2))
    line_px(cv, 7, 28, 6, 32, c("yellow", 3))
    line_px(cv, 6, 32, 8, 34, c("yellow", 3))

    # Sculpted Crane Body & Folded Plumes (cx=8, y=20..28)
    cv.ellipse_fill(8.2, 24.2, 3.8, 4.2, c("teal", 1))
    cv.ellipse_fill(7.8, 23.8, 3.1, 3.5, c("teal", 5))
    cv.ellipse_fill(7.2, 23.0, 2.0, 2.4, c("white", 6))  # luminous white crane breast!
    # Gilded bronze wing-tip & dark tail feathers sloping down-right
    line_px(cv, 9, 23, 12, 28, c("yellow", 4))
    line_px(cv, 10, 25, 13, 29, c("teal", 2))

    # Graceful S-Curved Crane Neck & Cinnabar-Crowned Head (y=12..21)
    neck_pts = [(6, 20), (5, 19), (5, 18), (5, 17), (6, 16), (7, 15), (7, 14)]
    for nx, ny in neck_pts:
        cv.px(nx, ny, c("white", 6))
        cv.px(nx + 1, ny, c("teal", 4))
    # Crane head (x=6..9, y=12..14) + red crown + golden beak curving up to hold lotus censer!
    cv.rect(6, 12, 9, 14, c("white", 6))
    cv.px(7, 11, c("red", 4))               # Danjeonghak red crown!
    cv.px(8, 13, c("kuro", 0))              # eye
    line_px(cv, 9, 12, 11, 10, c("yellow", 5))

    # 3. Golden Lotus Censer Held Aloft (연화 향로, cx=9, y=6..11) + Rising Smoke (y=1..5)
    cv.ellipse_fill(9.0, 9.2, 3.4, 1.9, c("cha", 2))
    # Golden lotus petals
    for px_l in (6, 8, 10, 12):
        cv.px(px_l, 8, c("yellow", 5 if px_l < 10 else 4))
        cv.px(px_l, 9, c("orange", 4))
    cv.rect(8, 6, 11, 8, c("yellow", 5))    # pierced golden censer dome
    cv.px(9, 5, c("orange", 5))             # glowing ember tip
    # Curling silver-white smoke wisps at top of 1x3 tile
    for sx, sy, wi in ((9, 4, 5), (10, 3, 6), (9, 2, 4), (8, 1, 6)):
        cv.px(sx, sy, c("white", 6) if wi == 6 else c("coolwhite", wi))

    return {
        "id": "mu-f18-in-crane-incense-stand",
        "name": "백학 청동 입식 향로",
        "type": "tall_furniture",
        "w": 1,
        "h": 3,
        "tags": ["murim-wuxia", "indoor", "incense", "crane", "turtle", "bronze", "stand"],
        "description": "청동 거북 좌대 위에 서서 황금 연화 향로를 받쳐 든 백학 입식 향로",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 17. mu-f18-in-poison-centipede-vat (container, 2x2 = 32x32)
# ---------------------------------------------------------------------------

def build_poison_centipede_vat() -> dict:
    cv = Canvas(2, 2)  # 32x32

    cast_oval_shadow(cv, 17.2, 26.8, 11.2, 4.0)

    # 1. Dark Obsidian-Plum Glazed Gu-Poison Clay Vat (cx=16, y=8..28)
    for y in range(10, 29):
        t = (y - 19.0) / 9.5
        rx = 11.2 * math.sqrt(max(0.18, 1.0 - t * t * 0.72))
        x0, x1 = int(round(16.0 - rx)), int(round(16.0 + rx))
        for x in range(x0, x1 + 1):
            nx = (x - 16.0) / max(1.0, rx)
            if x in (x0, x1) or y == 28:
                col = c("kuro", 0)
            elif nx < -0.52:
                col = c("pink", 1)
            elif nx < -0.15:
                col = c("kuro", 3) if y < 19 else c("kuro", 2)
            elif nx < 0.35:
                col = c("kuro", 1) if (x + y) % 5 else c("pink", 0)
            else:
                col = c("ink", 0)
            cv.px(x, y, col)

    # Glossy ceramic glaze specular arc on upper-left shoulder
    for gx, gy in ((9, 14), (10, 13), (10, 14), (9, 15)):
        cv.px(gx, gy, c("kuro", 5))
    cv.px(10, 13, c("pink", 4))

    # Painted Venomous Crimson-Magenta Centipede Motif Coiling Around Vat Belly!
    centipede_spine = [(8, 20), (9, 21), (11, 22), (13, 22), (15, 21), (21, 21), (23, 20), (24, 18)]
    for cx_s, cy_s in centipede_spine:
        cv.px(cx_s, cy_s, c("pink", 3))
        cv.px(cx_s, cy_s - 1, c("pink", 1))
        cv.px(cx_s, cy_s + 1, c("red", 3))

    # 2. 3/4 Vat Mouth Rim Brimming with Eerie Bubbling Green-Pink Gu Miasma (cx=16, cy=9)
    cv.ellipse_fill(16.0, 9.5, 9.2, 3.8, c("kuro", 0))
    cv.ellipse_fill(16.0, 9.2, 8.2, 3.2, c("kuro", 3))
    # Bubbling toxic green & magenta brew inside mouth!
    cv.ellipse_fill(16.0, 9.3, 6.8, 2.4, c("foliage", 3))
    cv.ellipse_fill(15.5, 9.2, 4.8, 1.6, c("foliage", 5))
    for bx, by, br, bi in ((13, 9, "foliage", 6), (17, 8, "pink", 4), (19, 9, "foliage", 6), (15, 10, "pink", 3)):
        cv.px(bx, by, c(br, bi))

    # Slightly Ajar Dark Ceramic Lid Resting on Right Rim (cx=19.5, cy=7.5)
    cv.ellipse_fill(19.8, 7.6, 5.4, 2.3, c("kuro", 0))
    cv.ellipse_fill(19.6, 7.2, 4.6, 1.8, c("kuro", 2))
    cv.rect(19, 5, 21, 7, c("pink", 2))
    # Braided crimson sealing rope around neck (y=11..12)
    for x in range(8, 25):
        ry_rope = 11 + (1 if 11 <= x <= 21 else 0)
        cv.px(x, ry_rope, c("red", 3 if x % 2 == 0 else 1))

    # 3. Yellow Paper Sealing Talisman (부적) Pasted Over Front Mouth & Belly (x=14..19, y=10..21)
    for dy in range(11):
        for dx in range(5):
            tx, ty = 14 + dx, 10 + dy
            if dx in (0, 4) or dy in (0, 10):
                col = c("yellow", 3 if dx == 4 or dy == 10 else 5)
            else:
                col = c("yellow", 4)
            cv.px(tx, ty, col)
        if 1 <= dy <= 9 and dy % 2 == 1:
            cv.px(16, 10 + dy, c("red", 3))
            if dy in (3, 7):
                cv.px(15, 10 + dy, c("red", 2))
                cv.px(17, 10 + dy, c("red", 2))

    # 4. Eerie Floating Poison Miasma Sparks Above Mouth (y=2..7)
    sparks = [
        (11, 6, "foliage", 5), (10, 4, "pink", 4), (12, 3, "foliage", 6),
        (15, 5, "pink", 4), (14, 2, "foliage", 5), (23, 4, "foliage", 5),
    ]
    for sx, sy, sr, si in sparks:
        cv.px(sx, sy, c(sr, si))

    return {
        "id": "mu-f18-in-poison-centipede-vat",
        "name": "오독교 독충 연성 항아리",
        "type": "container",
        "w": 2,
        "h": 2,
        "tags": ["murim-wuxia", "indoor", "poison", "vat", "jar", "five-venom", "talisman"],
        "description": "형광 녹색·자홍색 독기가 끓어오르고 황색 부적으로 봉인된 오독교 흑유 독충 항아리",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 18. mu-f18-in-celadon-vase-stand (tall_furniture, 2x3 = 32x48)
# ---------------------------------------------------------------------------

def build_celadon_vase_stand() -> dict:
    cv = Canvas(2, 3)  # 32x48

    cast_oval_shadow(cv, 17.2, 43.8, 9.5, 3.2)

    # 1. Tall Slender Rosewood Stand (자단목 고족 화대, x=8..24, y=24..45)
    # Back legs first (x=10, x=21)
    cv.vline(10, 29, 43, c("darkwood", 1))
    cv.vline(21, 29, 43, c("darkwood", 1))
    # Lower stretcher shelf at y=38..40
    cv.outline_box(9, 38, 23, 40, c("darkwood", 3), c("darkwood", 0))
    # 3/4 Square Rosewood Stand Top (x=7..25, y=24..29) + Carved Apron (y=29..32)
    cv.outline_box(7, 24, 25, 29, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 5))
    cv.outline_box(8, 29, 24, 32, c("darkwood", 2), c("darkwood", 0))
    cv.hline(11, 21, 30, c("wood", 4))
    # Front slender rosewood legs (x=8..10 and x=22..24, y=29..45)
    for lx in (8, 22):
        cv.vline(lx, 29, 45, c("wood", 4))
        cv.vline(lx + 1, 29, 45, c("darkwood", 2))
        cv.px(lx, 44, c("wood", 5))

    # 2. Jade-Green Celadon Maebyeong Vase (청자 매병, cx=16, y=10..26)
    # Classic Maebyeong profile: narrow base -> narrow waist -> broad high shoulder (y=13..16) -> short small lip (y=10..11)
    vase_radii = [
        (10, 2.2), (11, 1.8), (12, 4.2), (13, 5.6), (14, 6.2), (15, 6.2),
        (16, 5.8), (17, 5.3), (18, 4.8), (19, 4.3), (20, 3.9), (21, 3.6),
        (22, 3.4), (23, 3.3), (24, 3.3), (25, 3.5), (26, 3.2),
    ]
    for y, rx in vase_radii:
        x0, x1 = int(round(16.0 - rx)), int(round(16.0 + rx))
        for x in range(x0, x1 + 1):
            nx = (x - 16.0) / max(1.0, rx)
            if x in (x0, x1) or y == 26:
                col = c("teal", 1)
            elif y == 10:
                col = c("teal", 5 if nx < 0.2 else 3)
            elif nx < -0.35:
                col = c("teal", 5) if y < 18 else c("teal", 4)
            elif nx < 0.25:
                col = c("teal", 4) if y < 17 else c("teal", 3)
            else:
                col = c("teal", 2)
            cv.px(x, y, col)
    # Luminous celadon glaze highlight + inlaid white Sanggam crane/cloud fleck!
    cv.rect(12, 13, 14, 16, c("white", 6))
    cv.px(16, 16, c("white", 6))
    cv.px(17, 17, c("teal", 5))
    cv.px(15, 19, c("teal", 5))

    # 3. Blossoming Winter Red-Plum Branch (홍매화 가지, y=2..12)
    line_px(cv, 16, 10, 13, 5, c("darkwood", 1))
    line_px(cv, 14, 7, 9, 4, c("darkwood", 1))
    line_px(cv, 16, 10, 21, 3, c("darkwood", 1))
    line_px(cv, 19, 6, 24, 6, c("darkwood", 1))
    # 5-pixel plum blossoms + buds
    blossoms = [(9, 4), (13, 4), (18, 4), (21, 2), (24, 6), (11, 7)]
    for bx, by in blossoms:
        cv.px(bx - 1, by, c("pink", 4))
        cv.px(bx + 1, by, c("pink", 4))
        cv.px(bx, by - 1, c("pink", 5))
        cv.px(bx, by + 1, c("red", 4))
        cv.px(bx, by, c("white", 6))

    return {
        "id": "mu-f18-in-celadon-vase-stand",
        "name": "청자 매병 화대",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": ["murim-wuxia", "indoor", "vase", "celadon", "plum-blossom", "stand"],
        "description": "자단목 고족 화대 위에 놓인 비취빛 청자 매병과 홍매화 가지",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 19. mu-f18-in-lacquer-treasure-chest (container, 2x2 = 32x32)
# ---------------------------------------------------------------------------

def build_lacquer_treasure_chest() -> dict:
    cv = Canvas(2, 2)  # 32x32

    cv.drop_shadow(5, 24, 30, 30)

    # 1. 3/4 Beveled Lid of Red-and-Black Mother-of-Pearl Lacquer Chest (x=3..29, y=6..16)
    cv.outline_box(3, 6, 29, 16, c("red", 3), c("kuro", 0), hi=c("red", 4))
    # Inner black-lacquer lid panel inlaid with shimmering mother-of-pearl (자개)!
    cv.outline_box(5, 8, 27, 14, c("kuro", 1), c("red", 2))
    cv.rect(6, 9, 26, 13, c("kuro", 0))
    # Iridescent mother-of-pearl crane & peony inlay pixels (`teal[5]`, `pink[5]`, `white[6]`)
    inlay_pts = [
        (8, 10, "teal", 5), (9, 10, "white", 6), (10, 11, "pink", 5),
        (14, 9, "white", 6), (15, 10, "teal", 5), (16, 10, "white", 6), (17, 11, "pink", 5), (15, 11, "coolwhite", 5),
        (21, 10, "pink", 5), (22, 10, "white", 6), (23, 11, "teal", 5),
    ]
    for ix, iy, ir, ii in inlay_pts:
        cv.px(ix, iy, c(ir, ii))
    # Brass corner clasps on lid
    for cx_b in (4, 26):
        cv.rect(cx_b, 7, cx_b + 2, 9, c("yellow", 4))
        cv.rect(cx_b, 13, cx_b + 2, 15, c("yellow", 4))

    # 2. Front Vertical Lacquer Chest Body (x=3..29, y=16..27)
    cv.hline(3, 29, 16, c("yellow", 3))  # brass lid seam lip
    cv.outline_box(3, 17, 29, 27, c("red", 2), c("kuro", 0))
    # Twin recessed jet-black lacquer front panels with mother-of-pearl flecks
    for px0, px1 in ((5, 14), (18, 27)):
        cv.outline_box(px0, 18, px1, 25, c("kuro", 0), c("red", 3))
        mx = (px0 + px1) // 2
        cv.px(mx - 1, 21, c("teal", 5))
        cv.px(mx, 20, c("white", 6))
        cv.px(mx + 1, 22, c("pink", 4))

    # 3. Central Cloud-Shaped Brass Lock Plate & Padlock (x=13..19, y=15..22)
    cv.rect(13, 16, 19, 20, c("yellow", 4))
    cv.hline(14, 18, 15, c("yellow", 5))
    cv.hline(14, 18, 20, c("yellow", 3))
    # Hanging brass padlock bar
    cv.rect(15, 19, 17, 23, c("yellow", 5))
    cv.px(16, 21, c("kuro", 0))

    # Brass corner shoes & bracket feet (y=26..29)
    for fx in (3, 25):
        cv.rect(fx, 26, fx + 4, 29, c("kuro", 1))
        cv.rect(fx + 1, 26, fx + 3, 28, c("yellow", 3))

    return {
        "id": "mu-f18-in-lacquer-treasure-chest",
        "name": "자개 칠기 보물함",
        "type": "container",
        "w": 2,
        "h": 2,
        "tags": ["murim-wuxia", "indoor", "chest", "lacquer", "treasure", "mother-of-pearl"],
        "description": "영롱한 자개 문양과 구름 황동 자물쇠로 장식한 주칠·흑칠 보물함",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 20. mu-f18-in-wall-plaque-zhengqi (wall_mounted, 3x1 = 48x16, hang=True)
# ---------------------------------------------------------------------------

def build_wall_plaque_zhengqi() -> dict:
    cv = Canvas(3, 1)  # 48x16

    # Red silk hanging cords at top + subtle 1px wall shadow at right/bottom
    line_px(cv, 11, 2, 15, 0, c("red", 3))
    line_px(cv, 36, 2, 32, 0, c("red", 3))
    cv.hline(4, 46, 14, c("asphalt", 1))
    cv.vline(45, 3, 15, c("asphalt", 1))

    # 3/4 Top Ledge of Forward-Tilted Grand Hall Plaque (x=2..45, y=1..3)
    cv.rect(2, 1, 45, 3, c("yellow", 3))
    cv.hline(3, 44, 1, c("yellow", 5))

    # Gilded Dragon/Fretwork Frame + Matte Jet-Black Lacquer Inner Field (x=2..45, y=3..14)
    cv.outline_box(2, 3, 45, 14, c("kuro", 1), c("kuro", 0))
    cv.outline_box(3, 4, 44, 13, c("kuro", 0), c("yellow", 4))
    # Bright gold corner clasps
    for cx_c in (3, 42):
        cv.rect(cx_c, 4, cx_c + 2, 6, c("yellow", 5))
        cv.rect(cx_c, 11, cx_c + 2, 13, c("yellow", 3))

    # Tiny vermilion Imperial/Sect seal stamp on left (x=6..8, y=7..10)
    cv.rect(6, 7, 8, 10, c("red", 3))
    cv.px(6, 7, c("red", 4))

    # 4 Bold Gold-Leaf Seal/Calligraphy Glyphs ('浩 · 然 · 之 · 氣' — 호연지기, 6x6 each)
    glyphs = [
        # 浩 (Vast)
        ["1.1111", "1..1..", ".11111", "1..1.1", "1.1111", "1..1.1"],
        # 然 (Righteous/Nature)
        [".11.1.", "1.1111", "111.1.", ".1..11", "......", "1.1.11"],
        # 之 (Of)
        ["..1...", "....1.", ".1111.", "...1..", "..1...", "111111"],
        # 氣 (Qi/Spirit)
        [".11111", "1.111.", "..1111", ".11.11", "1.11.1", "..1..1"],
    ]
    for gx, rows in zip((10, 18, 26, 34), glyphs):
        for ry, row in enumerate(rows):
            for rx, ch in enumerate(row):
                if ch == "1":
                    # 1px warm bronze bevel shadow + bright gold-leaf stroke
                    if cv.get(gx + rx + 1, 6 + ry) == c("kuro", 0):
                        cv.px(gx + rx + 1, 6 + ry, c("yellow", 1))
                    cv.px(gx + rx, 5 + ry, c("yellow", 5 if ry < 3 else 4))

    return {
        "id": "mu-f18-in-wall-plaque-zhengqi",
        "name": "대전 현판 호연지기 액자",
        "type": "wall_mounted",
        "w": 3,
        "h": 1,
        "hang": True,
        "tags": ["murim-wuxia", "indoor", "wall", "plaque", "calligraphy", "zhengqi"],
        "description": "흑칠 바탕에 황금 호연지기(浩然之氣) 4글자와 주홍 낙관이 새겨진 대전 현판",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 21. mu-f18-in-wall-crossed-halberds (wall_mounted, 2x2 = 32x32, hang=True)
# ---------------------------------------------------------------------------

def build_wall_crossed_halberds() -> dict:
    cv = Canvas(2, 2)  # 32x32

    # 1. Crossed Crimson-Lacquer Halberd Shafts (X-diagonal from y=3..29)
    # Shaft A: top-left (4,4) -> bottom-right (27,27)
    line_px(cv, 5, 5, 28, 28, c("asphalt", 1))
    line_px(cv, 4, 4, 27, 27, c("red", 3))
    line_px(cv, 4, 5, 26, 27, c("darkwood", 1))
    cv.rect(27, 27, 29, 29, c("yellow", 4))  # brass butt ferrule

    # Shaft B: top-right (27,4) -> bottom-left (4,27)
    line_px(cv, 28, 5, 5, 28, c("asphalt", 1))
    line_px(cv, 27, 4, 4, 27, c("red", 3))
    line_px(cv, 27, 5, 5, 27, c("darkwood", 1))
    cv.rect(3, 27, 5, 29, c("yellow", 4))    # brass butt ferrule

    # 2. Twin Fangtian Huaji Crescent Halberd Heads + Flowing Crimson Tassels!
    # --- Top-Left Halberd Head (pointing up-left toward (2,2)) ---
    line_px(cv, 7, 7, 2, 2, c("white", 6))
    line_px(cv, 7, 8, 2, 3, c("steel", 4))
    cv.rect(6, 6, 8, 8, c("yellow", 5))      # dragon collar
    # Outer crescent moon blade (월아) arcing on upper-right of shaft (x=7..12, y=2..7)
    for px_m, py_m in ((8, 2), (9, 2), (10, 3), (11, 4), (11, 5), (9, 5), (8, 6)):
        cv.px(px_m, py_m, c("white", 6) if py_m <= 3 else c("steel", 5))
    # Flowing red horsehair tassel hanging down from collar (x=5..7, y=8..15)
    cv.vline(6, 8, 15, c("red", 4))
    cv.vline(5, 9, 14, c("red", 3))
    cv.px(6, 15, c("red", 5))

    # --- Top-Right Halberd Head (pointing up-right toward (29,2)) ---
    line_px(cv, 24, 7, 29, 2, c("white", 6))
    line_px(cv, 24, 8, 29, 3, c("steel", 4))
    cv.rect(23, 6, 25, 8, c("yellow", 5))
    # Outer crescent moon blade arcing on upper-left of shaft (x=20..24, y=2..7)
    for px_m, py_m in ((23, 2), (22, 2), (21, 3), (20, 4), (20, 5), (22, 5), (23, 6)):
        cv.px(px_m, py_m, c("white", 6) if py_m <= 3 else c("steel", 5))
    # Flowing red horsehair tassel hanging down (x=25..27, y=8..15)
    cv.vline(25, 8, 15, c("red", 4))
    cv.vline(26, 9, 14, c("red", 2))
    cv.px(25, 15, c("red", 5))

    # 3. Central Round Burnished-Bronze Mirror Shield (청동 호심경 방패, cx=15.5, cy=16.5, r=6.8)
    cast_oval_shadow(cv, 16.5, 17.8, 7.0, 7.0, col=c("asphalt", 1))
    cv.ellipse_fill(15.5, 16.5, 6.8, 6.8, c("cha", 0))
    cv.ellipse_fill(15.5, 16.2, 6.0, 6.0, c("yellow", 3))
    ellipse_ring(cv, 15.5, 16.2, 6.0, 6.0, c("yellow", 5), c("cha", 3), 1.3)
    # Patinated bronze inner ring + 8 brass studs + bright central mirror boss
    cv.ellipse_fill(15.5, 16.2, 4.2, 4.2, c("teal", 2))
    for sx, sy in ((15, 12), (16, 20), (11, 16), (20, 16)):
        cv.px(sx, sy, c("yellow", 5))
    cv.ellipse_fill(15.5, 16.2, 2.2, 2.2, c("yellow", 5))
    cv.px(15, 15, c("white", 6))

    return {
        "id": "mu-f18-in-wall-crossed-halberds",
        "name": "벽걸이 교차 방천화극",
        "type": "wall_mounted",
        "w": 2,
        "h": 2,
        "hang": True,
        "tags": ["murim-wuxia", "indoor", "wall", "halberd", "shield", "weapon"],
        "description": "청동 호심경 원형 방패 뒤로 붉은 영락이 달린 한 쌍의 방천화극이 교차한 벽걸이",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 22. mu-f18-in-wall-tassel-lantern (wall_mounted, 1x2 = 16x32, hang=True)
# ---------------------------------------------------------------------------

def build_wall_tassel_lantern() -> dict:
    cv = Canvas(1, 2)  # 16x32

    # 1. Carved Rosewood Wall Bracket Arm at Top (x=3..13, y=1..7)
    # Back wall escutcheon plate (x=6..10, y=1..6) + forward-projecting scroll arm
    cv.outline_box(6, 1, 11, 6, c("darkwood", 2), c("darkwood", 0), hi=c("wood", 4))
    cv.hline(4, 12, 2, c("wood", 5))
    cv.hline(4, 12, 3, c("darkwood", 3))
    # Scroll brace & brass hanging ring + red cord (x=8, y=4..7)
    cv.px(5, 4, c("wood", 4))
    cv.px(8, 5, c("yellow", 5))
    cv.vline(8, 6, 8, c("red", 3))

    # 2. Hexagonal Palace Silk Lantern (궁중 육각 비단 등롱, x=2..14, y=7..23)
    # 3/4 Hexagonal upturned eaves roof (y=7..11)
    cv.hline(6, 11, 7, c("yellow", 4))
    cv.hline(4, 13, 8, c("darkwood", 3))
    cv.hline(2, 15, 9, c("red", 3))
    cv.hline(2, 15, 10, c("darkwood", 1))
    # Tiny golden corner bells under eaves tips!
    cv.px(2, 11, c("yellow", 5))
    cv.px(14, 11, c("yellow", 4))

    # Three Visible Hexagonal Silk Panes: Left (x=3..5), Center (x=6..10), Right (x=11..13), y=11..20
    for y in range(11, 20):
        # Rosewood vertical hex mullions at x=3, 6, 10, 13
        for mx in (3, 6, 10, 13):
            cv.px(mx, y, c("darkwood", 1 if mx >= 10 else 2))
        # Left angled silk pane (warm orange-amber)
        for lx in (4, 5):
            cv.px(lx, y, c("orange", 4 if y in (14, 15, 16) else 3))
        # Center broad front silk pane (radiant candlelit yellow-white core!)
        for cx_p in (7, 8, 9):
            dist = abs(cx_p - 8) + abs(y - 15)
            if dist <= 1:
                col = c("white", 6)
            elif dist <= 3:
                col = c("yellow", 5)
            else:
                col = c("yellow", 4)
            cv.px(cx_p, y, col)
        # Right angled silk pane (deeper warm amber)
        for rx in (11, 12):
            cv.px(rx, y, c("orange", 3 if y in (14, 15) else 2))

    # Delicate crimson plum-blossom dot painted on front silk pane
    cv.px(7, 13, c("red", 4))
    cv.px(9, 17, c("red", 3))

    # Carved Hexagonal Lower Base Frame (y=20..23)
    cv.hline(3, 14, 20, c("darkwood", 2))
    cv.hline(4, 13, 21, c("red", 2))
    cv.hline(6, 11, 22, c("yellow", 4))

    # 3. Jade Bead & Lush Swaying Crimson Silk Tassel (y=23..30)
    cv.rect(7, 23, 10, 25, c("teal", 4))     # jade ornament bead
    cv.px(8, 23, c("teal", 5))
    cv.hline(7, 10, 25, c("yellow", 5))      # gold tassel cap
    for y in range(26, 30):
        cv.px(7, y, c("red", 4))
        cv.px(8, y, c("red", 3))
        cv.px(9, y, c("red", 2))
    cv.px(7, 30, c("red", 4))
    cv.px(9, 30, c("red", 3))

    return {
        "id": "mu-f18-in-wall-tassel-lantern",
        "name": "궁중 육각 비단 등롱",
        "type": "wall_mounted",
        "w": 1,
        "h": 2,
        "hang": True,
        "tags": ["murim-wuxia", "indoor", "wall", "lantern", "silk", "palace"],
        "description": "자단목 걸이대에 매달려 호박빛 등불을 밝히는 주홍 술 장식 궁중 육각 비단 등롱",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 3x Contact Sheet Preview (for quick QA check) & Main Entrypoint
# ---------------------------------------------------------------------------

def render_preview_3x(items: list[dict], out_path: Path) -> None:
    scale = 3
    cols = 5
    rows = (len(items) + cols - 1) // cols
    cell_w = 220
    cell_h = 230
    pad = 16
    sheet_w = cols * cell_w + pad * 2
    sheet_h = rows * cell_h + pad * 2

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 26, 40, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, it in enumerate(items):
        r = idx // cols
        col = idx % cols
        x0 = pad + col * cell_w
        y0 = pad + r * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(44, 42, 58, 255), outline=(84, 80, 106, 255))

        cv: Canvas = it["canvas"]
        sw, sh = cv.w * scale, cv.h * scale
        sx = x0 + (cell_w - sw) // 2
        sy = y0 + 10 + (192 - sh) // 2
        for cy in range(sy, sy + sh, 6):
            for cx in range(sx, sx + sw, 6):
                chk = ((cx - sx) // 6 + (cy - sy) // 6) % 2
                bg = (68, 66, 86, 255) if chk == 0 else (56, 54, 72, 255)
                draw.rectangle([cx, cy, min(sx + sw - 1, cx + 5), min(sy + sh - 1, cy + 5)], fill=bg)
        up = cv.im.resize((sw, sh), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (sx, sy))
        short_id = it["id"].replace("mu-f18-in-", "")
        draw.text((x0 + 10, y0 + cell_h - 22), f"{short_id} ({it['w']}x{it['h']})", fill=(236, 232, 220, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")


def main() -> None:
    items = [
        build_lattice_hall_wall(),
        build_stone_chamber_wall(),
        build_sect_master_throne(),
        build_ancestral_spirit_altar(),
        build_cold_jade_bed(),
        build_alchemy_pill_furnace(),
        build_acupoint_bronze_man(),
        build_guqin_zither_table(),
        build_weiqi_stone_table(),
        build_secret_manual_shelf(),
        build_sword_display_cabinet(),
        build_wine_cellar_rack(),
        build_baxian_banquet_table(),
        build_landscape_screen(),
        build_canopy_silk_bed(),
        build_crane_incense_stand(),
        build_poison_centipede_vat(),
        build_celadon_vase_stand(),
        build_lacquer_treasure_chest(),
        build_wall_plaque_zhengqi(),
        build_wall_crossed_halberds(),
        build_wall_tassel_lantern(),
    ]
    verify_and_publish("a09", "murim-wuxia", items)


if __name__ == "__main__":
    main()
