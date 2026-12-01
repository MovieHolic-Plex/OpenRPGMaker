#!/usr/bin/env python3
"""Worker W06 — Gothic Manor Detective Mystery & Horror Interiors (12 pieces).

Theme: `gothic-manor`, Worker: `w06`
Strict 3/4 top-down RPG perspective, clear top planes, material-colored contours,
zero pure black (`#000000`), locked to `fable-city.json`.
"""
from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import Canvas, TRANSPARENT, c, verify_and_publish  # noqa: E402


def draw_line(cv: Canvas, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    """Crisp Bresenham integer pixel line."""
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        cv.px(x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def draw_candle(cv: Canvas, x: int, y_base: int, h: int = 5, lit: bool = True) -> None:
    """Tiny crisp wax taper with golden flame tip."""
    for dy in range(h):
        yy = y_base - dy
        shade = 6 if dy == h - 1 else (5 if dy > 1 else 4)
        cv.px(x, yy, c("cream", shade))
    if lit:
        fy = y_base - h
        cv.px(x, fy, c("yellow", 5))
        cv.px(x, fy - 1, c("orange", 4))


# ---------------------------------------------------------------------------
# 1. gm-w12-in-wall-wainscot (structure, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_wall_wainscot() -> Canvas:
    cv = Canvas(4, 3)  # 64x48 — horizontally seamless when tiled!

    # 1) 3/4 Cut-away Wall Top Plane (y=0..10) — establishes clear 3D wall thickness
    cv.rect(0, 0, 64, 11, c("darkwood", 1))
    cv.hline(0, 64, 0, c("darkwood", 0))
    # Cut stone/plaster masonry core inside the wall top slab (y=2..7)
    cv.rect(0, 2, 64, 7, c("stone", 3))
    for x in range(0, 64):
        if x % 16 == 8:
            cv.vline(x, 2, 7, c("stone", 1))
        elif x % 8 == 0:
            cv.vline(x, 2, 5, c("stone", 2))
        if (x * 5) % 7 == 0:
            cv.px(x, 3, c("stone", 4))
            cv.px((x + 3) % 64, 5, c("stone", 2))
    cv.hline(0, 64, 1, c("wood", 3))
    # Front oak cornice lip (y=7..11)
    cv.hline(0, 64, 7, c("wood", 5))
    cv.hline(0, 64, 8, c("wood", 4))
    cv.hline(0, 64, 9, c("darkwood", 3))
    cv.hline(0, 64, 10, c("darkwood", 0))

    # 2) Crimson Damask Wallpaper Zone (y=11..29)
    cv.rect(0, 11, 64, 29, c("maple", 2))
    cv.hline(0, 64, 11, c("maple", 0))
    cv.hline(0, 64, 28, c("maple", 1))

    # Repeating Gothic damask diamond & fleur-de-lis motif
    for y in range(12, 28):
        for x in range(0, 64):
            mx = x % 8
            my = (y - 12) % 8
            dist = abs(mx - 4) + abs(my - 4)
            if dist == 4:
                cv.px(x, y, c("maple", 1))
            elif dist == 2:
                cv.px(x, y, c("maple", 3))
            elif dist == 1:
                cv.px(x, y, c("aka", 3))
            elif dist == 0:
                cv.px(x, y, c("yellow", 2) if ((x // 8 + (y - 12) // 8) % 2 == 0) else c("maple", 4))

    # Seamless Oak Vertical Pilasters: center [30..34] = [dw0, w3, dw2, dw0], edges [62,63,0,1] match!
    cv.vline(30, 11, 29, c("darkwood", 0))
    cv.vline(31, 11, 29, c("wood", 3))
    cv.vline(32, 11, 29, c("darkwood", 2))
    cv.vline(33, 11, 29, c("darkwood", 0))

    cv.vline(62, 11, 29, c("darkwood", 0))
    cv.vline(63, 11, 29, c("wood", 3))
    cv.vline(0, 11, 29, c("darkwood", 2))
    cv.vline(1, 11, 29, c("darkwood", 0))

    # Warm candlelight aura on wallpaper behind the two sconces (cx=16, cx=48)
    for scx in (16, 48):
        for dy in range(-5, 5):
            for dx in range(-6, 7):
                d2 = dx * dx + dy * dy
                wx, wy = scx + dx, 17 + dy
                if 12 <= wy <= 26 and not (30 <= wx < 34) and 2 <= wx < 62:
                    if d2 <= 10:
                        cv.px(wx, wy, c("red", 3))
                    elif d2 <= 22 and (wx + wy) % 2 == 0:
                        cv.px(wx, wy, c("maple", 3))

        # Brass wall sconce backplate & twin arms
        cv.rect(scx - 1, 18, scx + 2, 25, c("yellow", 2))
        cv.px(scx, 19, c("yellow", 4))
        cv.px(scx, 24, c("yellow", 1))
        cv.hline(scx - 4, scx + 5, 21, c("yellow", 3))
        cv.px(scx - 4, 20, c("yellow", 4))
        cv.px(scx + 4, 20, c("yellow", 4))
        cv.px(scx - 3, 22, c("yellow", 1))
        cv.px(scx + 3, 22, c("yellow", 1))
        draw_candle(cv, scx - 4, 19, h=4, lit=True)
        draw_candle(cv, scx + 4, 19, h=4, lit=True)

    # 3) Dado / Chair Rail Molding (y=29..32)
    cv.hline(0, 64, 29, c("wood", 5))
    cv.hline(0, 64, 30, c("wood", 3))
    cv.hline(0, 64, 31, c("darkwood", 0))

    # 4) Dark Oak Wainscoting Panels (y=32..44)
    cv.rect(0, 32, 64, 45, c("darkwood", 2))
    for bx0, bx1 in [(2, 15), (17, 30), (34, 47), (49, 62)]:
        cv.outline_box(bx0, 33, bx1, 43, fill=c("darkwood", 3), border=c("darkwood", 0))
        cv.rect(bx0 + 2, 35, bx1 - 2, 41, c("wood", 2))
        cv.hline(bx0 + 2, bx1 - 2, 35, c("wood", 4))
        cv.vline(bx0 + 2, 35, 41, c("wood", 3))
        cv.hline(bx0 + 2, bx1 - 2, 40, c("darkwood", 1))
        for gx in range(bx0 + 4, bx1 - 3, 3):
            cv.vline(gx, 36, 40, c("darkwood", 3))

    # 5) Heavy Baseboard Plinth & Floor Shadow (y=44..48)
    cv.hline(0, 64, 44, c("wood", 3))
    cv.rect(0, 45, 64, 47, c("darkwood", 1))
    cv.hline(0, 64, 47, c("ink", 0))
    return cv


# ---------------------------------------------------------------------------
# 2. gm-w12-in-crime-scene-rug (low_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_crime_scene_rug() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    cv.drop_shadow(4, 44, 62, 46, c("asphalt", 0))

    # Side golden/cream knotted fringes (left & right)
    for y in range(5, 43):
        if y % 2 == 0:
            cv.hline(1, 4, y, c("cream", 4))
            cv.px(1, y, c("yellow", 3))
            cv.hline(60, 63, y, c("cream", 3))
            cv.px(62, y, c("straw", 2))
        else:
            cv.px(3, y, c("straw", 1))
            cv.px(60, y, c("straw", 1))

    # Outer rug weave border & 3/4 bottom pile thickness
    cv.outline_box(4, 4, 60, 43, fill=c("maple", 2), border=c("maple", 0))
    cv.hline(4, 60, 43, c("maple", 1))
    cv.hline(5, 60, 44, c("maple", 0))

    # Navy & gold Persian guard border (x=6..58, y=6..41)
    cv.outline_box(6, 6, 58, 41, fill=c("navy", 1), border=c("yellow", 2))
    cv.outline_box(9, 9, 55, 38, fill=c("maple", 2), border=c("yellow", 3))
    for x in range(7, 57, 3):
        cv.px(x, 7, c("yellow", 4))
        cv.px(x + 1, 8, c("red", 3))
        cv.px(x, 39, c("yellow", 4))
        cv.px(x + 1, 38, c("red", 3))
    for y in range(8, 39, 3):
        cv.px(7, y, c("yellow", 4))
        cv.px(56, y, c("yellow", 4))

    # Corner spandrels in crimson field
    for cx0, cy0, sx, sy in [(10, 10, 1, 1), (53, 10, -1, 1), (10, 36, 1, -1), (53, 36, -1, -1)]:
        for dy in range(5):
            for dx in range(6 - dy):
                col = c("navy", 2) if (dx + dy) % 2 == 0 else c("yellow", 2)
                cv.px(cx0 + dx * sx, cy0 + dy * sy, col)

    # Central Persian octagonal medallion (cx=30, cy=22)
    for y in range(14, 31):
        for x in range(20, 41):
            dx = abs(x - 30)
            dy = abs(y - 22)
            m = dx + int(dy * 1.35)
            if m <= 4:
                cv.px(x, y, c("yellow", 4) if (dx + dy) % 2 == 0 else c("maple", 3))
            elif m <= 6:
                cv.px(x, y, c("navy", 2))
            elif m == 7:
                cv.px(x, y, c("cream", 4))

    # --- CRIME SCENE CLUES ON TOP ---
    # 1) Organic Dark-Crimson Bloodstain Pool & Splatter Trail (x=29..45, y=22..34)
    cv.ellipse_fill(36, 27, 6.8, 4.2, c("darkwood", 0))
    cv.ellipse_fill(36, 27, 5.8, 3.4, c("maple", 0))
    cv.ellipse_fill(35, 26.5, 4.2, 2.3, c("red", 1))
    cv.ellipse_fill(40, 29.5, 3.2, 2.0, c("maple", 0))
    cv.px(34, 25, c("red", 3))  # fresh wet specular glint
    cv.px(35, 25, c("red", 4))
    # Blood droplets leading southeast
    cv.rect(43, 31, 45, 33, c("maple", 0))
    cv.px(46, 34, c("maple", 0))
    cv.px(29, 30, c("maple", 0))

    # 2) Toppled 3-arm brass candelabrum + spilled candles & scorch mark (x=11..26, y=11..21)
    cv.drop_shadow(11, 18, 25, 21, c("maple", 0))
    cv.ellipse_fill(13, 17, 2.2, 3.2, c("yellow", 1))
    cv.ellipse_fill(13, 16, 1.5, 2.4, c("yellow", 4))
    draw_line(cv, 14, 17, 21, 16, c("yellow", 3))
    draw_line(cv, 14, 18, 21, 17, c("yellow", 1))
    draw_line(cv, 19, 16, 22, 13, c("yellow", 4))
    draw_line(cv, 20, 17, 23, 19, c("yellow", 3))
    draw_line(cv, 22, 12, 26, 11, c("cream", 6))
    draw_line(cv, 22, 16, 26, 16, c("cream", 5))
    draw_line(cv, 23, 19, 26, 21, c("cream", 4))
    cv.px(27, 11, c("ink", 0))
    cv.px(27, 16, c("ink", 0))
    cv.rect(24, 13, 27, 15, c("cream", 4))

    # 3) Torn clue letter & wax-sealed envelope (x=41..52, y=11..19)
    cv.rect(42, 12, 52, 19, c("maple", 0))
    cv.rect(41, 11, 51, 18, c("cream", 5))
    cv.hline(41, 51, 11, c("white", 6))
    cv.hline(43, 49, 13, c("ink", 1))
    cv.hline(43, 48, 15, c("ink", 1))
    cv.rect(47, 15, 49, 17, c("red", 3))
    cv.px(47, 15, c("red", 4))

    # 4) Ornate brass skeleton key (x=14..25, y=30..35)
    cv.hline(15, 25, 33, c("maple", 0))
    cv.outline_box(14, 30, 18, 34, fill=c("maple", 1), border=c("yellow", 4))
    cv.px(14, 30, c("yellow", 5))
    cv.hline(18, 25, 31, c("yellow", 4))
    cv.hline(18, 25, 32, c("yellow", 2))
    cv.vline(22, 32, 35, c("yellow", 4))
    cv.vline(24, 32, 35, c("yellow", 3))

    # 5) Brass/yellow crime-scene tent marker card "#1" (x=46..52, y=29..35)
    cv.rect(47, 33, 53, 35, c("maple", 0))
    cv.rect(46, 29, 51, 34, c("yellow", 4))
    cv.hline(46, 51, 29, c("yellow", 5))
    cv.vline(51, 30, 34, c("yellow", 2))
    cv.vline(48, 30, 33, c("ink", 0))
    return cv


# ---------------------------------------------------------------------------
# 3. gm-w12-in-detective-clue-board (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_detective_clue_board() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    cv.drop_shadow(3, 45, 62, 47, c("asphalt", 0))

    # --- A) Upper Framed Cork Investigation Board (x=5..59, y=1..25) ---
    cv.rect(5, 1, 59, 4, c("wood", 4))
    cv.hline(5, 59, 1, c("darkwood", 0))
    cv.hline(6, 58, 2, c("wood", 5))
    cv.outline_box(5, 4, 59, 25, fill=c("soil", 2), border=c("darkwood", 0))
    cv.outline_box(6, 5, 58, 24, fill=c("soil", 2), border=c("wood", 3))
    for y in range(6, 23):
        for x in range(7, 57):
            if (x * 7 + y * 13) % 11 == 0:
                cv.px(x, y, c("soil", 1))
            elif (x * 5 + y * 3) % 17 == 0:
                cv.px(x, y, c("cedar", 3))

    # 1. Center Newspaper Headline Clipping (x=24..39, y=6..14)
    cv.rect(24, 6, 39, 14, c("cream", 5))
    cv.hline(25, 38, 7, c("ink", 0))
    cv.hline(25, 31, 9, c("ink", 2))
    cv.hline(33, 38, 9, c("ink", 2))
    cv.rect(25, 10, 30, 13, c("stone", 2))
    cv.hline(32, 38, 11, c("ink", 2))
    cv.hline(32, 37, 12, c("ink", 2))

    # 2. Left Suspect Polaroid Portrait (x=9..18, y=7..16)
    cv.rect(9, 7, 18, 16, c("white", 5))
    cv.rect(10, 8, 17, 14, c("stone", 1))
    cv.rect(12, 9, 15, 11, c("cream", 3))
    cv.rect(11, 11, 16, 14, c("ink", 0))

    # 3. Right Suspect Portrait (x=45..54, y=7..16)
    cv.rect(45, 7, 54, 16, c("white", 5))
    cv.rect(46, 8, 53, 14, c("pavement", 1))
    cv.rect(48, 9, 51, 11, c("kinari", 3))
    cv.rect(47, 11, 52, 14, c("maple", 1))

    # 4. Manor Floorplan Map Scrap (x=12..22, y=17..23)
    cv.rect(12, 17, 22, 23, c("cream", 4))
    cv.outline_box(13, 18, 21, 22, fill=c("cream", 5), border=c("blue", 2))
    cv.vline(17, 18, 22, c("blue", 2))

    # 5. Yellow Evidence Note & Clippings (x=28..35, y=16..22 & x=41..51, y=17..23)
    cv.rect(28, 16, 35, 22, c("yellow", 4))
    cv.hline(29, 34, 18, c("ink", 1))
    cv.hline(29, 33, 20, c("ink", 1))
    cv.rect(41, 17, 51, 23, c("cream", 5))
    cv.hline(42, 50, 19, c("ink", 1))
    cv.hline(42, 48, 21, c("red", 2))

    # Taut Crimson Detective Strings connecting pushpins!
    pins = [(13, 7), (31, 6), (49, 7), (17, 17), (31, 16), (46, 17)]
    links = [(0, 1), (1, 2), (0, 3), (1, 4), (4, 2), (3, 4), (4, 5)]
    for a, b in links:
        draw_line(cv, pins[a][0], pins[a][1], pins[b][0], pins[b][1], c("red", 3))
    for px_x, px_y in pins:
        cv.px(px_x, px_y + 1, c("maple", 0))
        cv.px(px_x, px_y, c("red", 4))
        cv.px(px_x, px_y - 1, c("yellow", 5))

    # --- B) Lower 3/4 Mahogany Detective Desk (x=2..62, y=25..46) ---
    cv.outline_box(2, 25, 62, 35, fill=c("wood", 3), border=c("darkwood", 0))
    cv.hline(3, 61, 26, c("wood", 5))
    cv.hline(3, 61, 27, c("wood", 4))
    cv.hline(3, 61, 33, c("darkwood", 2))

    # Dark leather desk blotter pad in center (x=18..43, y=27..33)
    cv.outline_box(18, 27, 43, 33, fill=c("darkwood", 1), border=c("yellow", 2))
    cv.rect(20, 28, 27, 32, c("cream", 5))
    cv.rect(27, 28, 34, 32, c("white", 6))
    cv.vline(27, 28, 32, c("stone", 2))
    cv.hline(21, 26, 29, c("ink", 1))
    cv.hline(28, 33, 30, c("red", 3))
    # Magnifying glass (x=36..41, y=28..32)
    cv.outline_box(36, 28, 40, 31, fill=c("glass", 5), border=c("yellow", 3))
    cv.px(37, 29, c("white", 6))
    draw_line(cv, 39, 31, 41, 32, c("darkwood", 0))

    # Green Banker's Lamp on left of desk (x=6..15, y=20..32)
    cv.rect(8, 30, 13, 32, c("yellow", 3))
    cv.vline(10, 24, 30, c("yellow", 4))
    cv.rect(7, 28, 16, 30, c("wood", 5))
    cv.rect(7, 21, 14, 22, c("green", 4))
    cv.rect(6, 22, 15, 25, c("green", 3))
    cv.hline(7, 13, 22, c("green", 5))
    cv.hline(6, 15, 25, c("yellow", 5))

    # Case File Stack & Red Stamp on right of desk (x=46..58, y=26..33)
    cv.rect(47, 28, 57, 32, c("maple", 2))
    cv.rect(46, 26, 56, 30, c("cedar", 4))
    cv.hline(47, 55, 27, c("cream", 5))
    cv.rect(50, 27, 53, 28, c("red", 3))

    # Desk Front Pedestals & Kneehole + Tufted Leather Chair Back (y=35..46)
    cv.rect(3, 35, 61, 46, c("darkwood", 1))
    cv.rect(21, 35, 43, 46, c("ink", 0))
    cv.hline(21, 43, 35, c("darkwood", 0))
    # Tufted crimson leather swivel chair tucked in front/kneehole
    cv.outline_box(24, 34, 40, 44, fill=c("maple", 2), border=c("darkwood", 0))
    cv.hline(25, 39, 35, c("wood", 4))  # 3/4 chair crest rail
    cv.hline(25, 39, 36, c("red", 3))
    cv.px(28, 39, c("yellow", 3))  # brass upholstery studs
    cv.px(35, 39, c("yellow", 3))
    cv.vline(31, 43, 46, c("darkwood", 2))
    cv.hline(27, 37, 45, c("darkwood", 2))

    # Left & Right Drawer Pedestals
    for dx0, dx1 in [(3, 21), (43, 61)]:
        cv.outline_box(dx0, 35, dx1, 46, fill=c("darkwood", 2), border=c("darkwood", 0))
        for dy0 in (36, 41):
            cv.outline_box(dx0 + 2, dy0, dx1 - 2, dy0 + 4, fill=c("wood", 2), border=c("darkwood", 0))
            cv.hline(dx0 + 3, dx1 - 3, dy0 + 1, c("wood", 3))
            mid = (dx0 + dx1) // 2
            cv.hline(mid - 2, mid + 2, dy0 + 2, c("yellow", 4))
    return cv


# ---------------------------------------------------------------------------
# 4. gm-w12-in-secret-bookcase (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_secret_bookcase() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    cv.drop_shadow(3, 45, 27, 47, c("asphalt", 0))

    # Curved brass/dust floor scrape tracks showing rotation arc (x=27..46, y=43..47)
    cv.rect(26, 43, 45, 46, c("pavement", 1))
    for x in range(28, 44):
        ay = 44 + ((x - 28) // 5)
        cv.px(x, min(46, ay), c("stone", 4))

    # --- A) Revealed Secret Stone Passage & Descending Stairs (x=25..46, y=2..44) ---
    cv.outline_box(25, 2, 47, 10, fill=c("stone", 2), border=c("stone", 0))
    cv.hline(26, 46, 3, c("stone", 4))
    cv.rect(26, 10, 45, 44, c("ink", 0))
    for y in range(10, 43):
        cv.px(26, y, c("stone", 1))
        cv.px(27, y, c("stone", 2) if (y // 4) % 2 == 0 else c("stone", 1))
        cv.px(43, y, c("stone", 1))
    cv.hline(27, 44, 10, c("stone", 2))
    cv.hline(28, 43, 11, c("stone", 1))

    # Flickering Iron Wall Torch inside the secret passage (x=29..32, y=15..22)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 9:
                tx, ty = 31 + dx, 17 + dy
                if 28 <= tx <= 42 and 12 <= ty <= 26:
                    cv.px(tx, ty, c("ink", 2))
    cv.vline(30, 18, 22, c("kuro", 2))
    cv.px(31, 17, c("orange", 4))
    cv.px(31, 16, c("yellow", 5))
    cv.px(30, 16, c("orange", 3))

    # 4 Descending Stone Steps leading down into the abyss (y=27..43)
    steps = [
        (28, 43, 39, 43, 4, 2),
        (28, 42, 35, 39, 3, 1),
        (29, 41, 31, 35, 2, 0),
        (30, 40, 27, 31, 1, 0),
    ]
    for sx0, sx1, sy0, sy1, tread_i, riser_i in steps:
        cv.rect(sx0, sy0, sx1, sy0 + 2, c("pavement", tread_i))
        cv.hline(sx0, sx1, sy0, c("pavement", min(6, tread_i + 1)))
        cv.rect(sx0, sy0 + 2, sx1, sy1, c("pavement", riser_i))

    # --- B) Left Stationary Mahogany Bookcase Section (x=2..26, y=1..45) ---
    cv.outline_box(2, 1, 27, 9, fill=c("wood", 4), border=c("darkwood", 0))
    cv.hline(3, 26, 2, c("wood", 5))
    cv.hline(3, 26, 7, c("darkwood", 2))
    cv.outline_box(2, 9, 26, 45, fill=c("darkwood", 1), border=c("darkwood", 0))
    cv.vline(3, 10, 44, c("wood", 3))
    cv.vline(24, 10, 44, c("wood", 2))

    book_ramps = ["maple", "navy", "green", "cha", "aka", "tile", "brick"]
    for s_idx, sy in enumerate([11, 20, 29]):
        cv.rect(4, sy, 24, sy + 7, c("ink", 0))
        cv.hline(3, 25, sy + 7, c("wood", 4))
        cv.hline(3, 25, sy + 8, c("darkwood", 2))
        bx = 4
        b_num = 0
        while bx < 23:
            bw = 2 if (b_num + s_idx) % 3 != 0 else 3
            if bx + bw > 24:
                bw = 24 - bx
            bh = 6 if (b_num + s_idx) % 2 == 0 else 5
            rmp = book_ramps[(b_num * 3 + s_idx * 2) % len(book_ramps)]
            top_y = sy + (7 - bh)
            if s_idx == 1 and bx >= 20:
                draw_line(cv, bx + 1, sy + 1, bx, sy + 6, c("red", 3))
                draw_line(cv, bx + 2, sy + 1, bx + 1, sy + 6, c("red", 4))
                cv.px(bx + 1, sy + 3, c("yellow", 4))
                break
            cv.rect(bx, top_y, bx + bw, sy + 7, c(rmp, 3))
            cv.vline(bx, top_y, sy + 7, c(rmp, 4))
            if bw >= 2:
                cv.vline(bx + bw - 1, top_y, sy + 7, c(rmp, 1))
            cv.hline(bx, bx + bw, top_y + 1, c("yellow", 3))
            bx += bw
            b_num += 1

    cv.outline_box(4, 38, 24, 44, fill=c("darkwood", 2), border=c("darkwood", 0))
    cv.hline(5, 23, 39, c("wood", 3))

    # --- C) Right Diagonally Pivoted / Swung-Out Bookcase Wing (x=41..62) ---
    # Each column steps downward (+1px per 4px from x=41 to x=61) so the door visibly angles forward!
    def y_shift(x: int) -> int:
        return max(0, (x - 41) // 5)

    # Exposed Left Side Thickness Cheek of rotated bookcase (x=41..46)
    for x in range(41, 46):
        ys = y_shift(x)
        col = c("darkwood", 0) if x in (41, 45) else (c("wood", 5) if x == 42 else c("wood", 4))
        cv.vline(x, 3 + ys, 43 + ys, col)
    # Iron pivot hinges on cheek
    for hy in (15, 36):
        cv.rect(41, hy, 45, hy + 2, c("kuro", 2))
        cv.px(42, hy, c("steel", 5))

    # Angled Top Plane & Front Shelving Face (x=45..62)
    for x in range(45, 62):
        ys = y_shift(x)
        # Angled 3/4 top slab (height 7px)
        cv.vline(x, 3 + ys, 10 + ys, c("wood", 4))
        cv.px(x, 3 + ys, c("darkwood", 0))
        cv.px(x, 4 + ys, c("wood", 5))
        cv.px(x, 9 + ys, c("darkwood", 0))
        # Front bookcase body column
        cv.vline(x, 10 + ys, 44 + ys, c("darkwood", 1))
        cv.px(x, 43 + ys, c("darkwood", 0))
        cv.px(x, 44 + ys, c("asphalt", 0))  # angled drop shadow!

    # Frame stiles on x=45 and x=61
    for x in (45, 61):
        ys = y_shift(x)
        cv.vline(x, 3 + ys, 44 + ys, c("darkwood", 0))
    cv.vline(60, 10 + y_shift(60), 43 + y_shift(60), c("wood", 3))

    # Angled Shelves & Books on the swung wing (x=46..60)
    for s_idx, base_sy in enumerate([11, 20, 29]):
        for x in range(46, 60):
            ys = y_shift(x)
            sy = base_sy + ys
            cv.vline(x, sy, sy + 7, c("ink", 0))
            cv.px(x, sy + 7, c("wood", 4))
            cv.px(x, sy + 8, c("darkwood", 2))
            b_num = (x - 46) // 2
            rmp = book_ramps[(b_num * 3 + s_idx + 2) % len(book_ramps)]
            bh = 6 if (b_num + s_idx) % 2 == 0 else 5
            top_y = sy + (7 - bh)
            shade = 4 if (x - 46) % 2 == 0 else 2
            cv.vline(x, top_y, sy + 7, c(rmp, shade))
            cv.px(x, top_y + 1, c("yellow", 3))

    # Angled lower plinth panel (x=46..60)
    for x in range(46, 60):
        ys = y_shift(x)
        cv.vline(x, 38 + ys, 43 + ys, c("darkwood", 2))
        cv.px(x, 38 + ys, c("wood", 3))
    return cv


# ---------------------------------------------------------------------------
# 5. gm-w12-in-gothic-fireplace (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_gothic_fireplace() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    cv.drop_shadow(3, 46, 62, 48, c("asphalt", 0))

    # 1) Chimney Breast Overmantel + Stepped Stone Corbels (x=11..53, y=0..21)
    cv.outline_box(11, 10, 53, 21, fill=c("stone", 2), border=c("stone", 0))
    cv.outline_box(13, 0, 51, 5, fill=c("wood", 4), border=c("darkwood", 0))
    cv.hline(14, 50, 1, c("wood", 5))
    cv.outline_box(13, 4, 51, 21, fill=c("darkwood", 2), border=c("darkwood", 0))
    cv.outline_box(16, 6, 48, 20, fill=c("maple", 1), border=c("wood", 3))

    # 2) Stag Taxidermy Trophy Head & Spreading Antlers (cx=32, y=3..19)
    cv.ellipse_fill(32, 14, 5.5, 5.0, c("darkwood", 0))
    cv.ellipse_fill(32, 14, 4.5, 4.0, c("wood", 4))
    cv.ellipse_fill(32, 14, 3.5, 3.0, c("maple", 2))
    antler_segs = [
        (29, 11, 23, 8), (23, 8, 18, 5), (25, 9, 25, 5), (21, 7, 21, 4), (23, 8, 19, 9),
        (35, 11, 41, 8), (41, 8, 46, 5), (39, 9, 39, 5), (43, 7, 43, 4), (41, 8, 45, 9),
    ]
    for x0, y0, x1, y1 in antler_segs:
        draw_line(cv, x0, y0 + 1, x1, y1 + 1, c("darkwood", 0))
        draw_line(cv, x0, y0, x1, y1, c("cream", 5))
    cv.px(18, 5, c("white", 6))
    cv.px(46, 5, c("white", 6))

    cv.ellipse_fill(32, 14, 3.0, 3.4, c("cha", 4))
    cv.rect(27, 11, 30, 13, c("cha", 3))
    cv.rect(34, 11, 37, 13, c("cha", 3))
    cv.rect(30, 15, 34, 18, c("cha", 5))
    cv.rect(31, 17, 33, 19, c("darkwood", 0))
    cv.px(30, 14, c("yellow", 4))
    cv.px(34, 14, c("yellow", 4))

    # 3) Broad 3/4 Carved Pale Marble Mantel Shelf (x=5..59, y=20..26)
    cv.outline_box(5, 20, 59, 26, fill=c("stone", 5), border=c("stone", 0))
    cv.hline(6, 58, 21, c("white", 5))
    cv.hline(6, 58, 24, c("stone", 4))
    cv.hline(6, 58, 25, c("stone", 2))
    for vx in (13, 27, 44):
        draw_line(cv, vx, 21, vx + 3, 23, c("stone", 3))
    for cx_c in (9, 54):
        cv.rect(cx_c - 1, 21, cx_c + 2, 23, c("yellow", 3))
        draw_candle(cv, cx_c, 20, h=4, lit=True)

    # 4) Fluted Marble Jamb Columns & Sooty Firebox (x=7..57, y=26..42)
    cv.outline_box(7, 26, 57, 42, fill=c("stone", 4), border=c("stone", 0))
    for px0, px1 in [(8, 18), (46, 56)]:
        cv.outline_box(px0, 27, px1, 42, fill=c("stone", 4), border=c("stone", 1))
        cv.hline(px0 + 1, px1 - 1, 27, c("white", 5))
        for fx in range(px0 + 2, px1 - 2, 2):
            cv.vline(fx, 29, 41, c("stone", 2))
            cv.vline(fx + 1, 29, 41, c("stone", 5))

    cv.rect(18, 29, 46, 42, c("ink", 0))
    cv.rect(20, 28, 44, 30, c("ink", 0))
    cv.hline(20, 44, 27, c("stone", 2))
    for fy in range(30, 39, 2):
        for fx in range(20, 44, 4):
            cv.hline(fx, fx + 3, fy, c("brick", 0))

    # Split Oak Logs, Glowing Embers & Roaring Flames
    cv.rect(22, 38, 42, 41, c("darkwood", 1))
    draw_line(cv, 23, 38, 35, 40, c("wood", 2))
    draw_line(cv, 41, 38, 29, 40, c("darkwood", 2))
    cv.rect(25, 39, 39, 41, c("red", 2))
    for ex in (27, 31, 34, 37):
        cv.px(ex, 40, c("orange", 4))
    cv.ellipse_fill(32, 36, 7.5, 4.0, c("red", 3))
    cv.ellipse_fill(32, 36, 5.5, 3.2, c("orange", 3))
    cv.ellipse_fill(32, 37, 3.8, 2.4, c("yellow", 4))
    cv.rect(31, 36, 34, 39, c("yellow", 5))
    for fx, ftop in [(26, 33), (29, 31), (32, 30), (35, 31), (38, 34)]:
        cv.vline(fx, ftop, 37, c("orange", 4))
        cv.vline(fx, ftop + 2, 38, c("yellow", 5))
        cv.px(fx, ftop, c("red", 3))
    cv.vline(21, 36, 42, c("kuro", 2))
    cv.px(21, 36, c("yellow", 3))
    cv.vline(42, 36, 42, c("kuro", 2))
    cv.px(42, 36, c("yellow", 3))

    # 5) Raised 3/4 Hearth Apron Slab + Wrought-Iron Poker Stand (x=3..61, y=41..47)
    cv.outline_box(3, 41, 61, 47, fill=c("stone", 4), border=c("stone", 0))
    cv.hline(4, 60, 42, c("stone", 5))
    cv.hline(4, 60, 45, c("stone", 2))
    cv.rect(22, 42, 42, 44, c("cream", 4))
    cv.rect(27, 42, 37, 43, c("yellow", 4))
    for hx in range(11, 56, 8):
        cv.vline(hx, 42, 45, c("stone", 2))

    cv.rect(55, 42, 60, 44, c("kuro", 1))
    cv.vline(57, 32, 43, c("kuro", 2))
    cv.vline(56, 34, 42, c("steel", 3))
    cv.hline(55, 59, 33, c("yellow", 3))
    return cv


# ---------------------------------------------------------------------------
# 6. gm-w12-in-vampire-sarcophagus (low_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_vampire_sarcophagus() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    cv.drop_shadow(3, 44, 62, 47, c("asphalt", 0))

    # 1) Stepped Crimson Velvet & Dark Stone Dais (x=3..61, y=13..45)
    cv.outline_box(3, 13, 61, 45, fill=c("stone", 2), border=c("stone", 0))
    cv.hline(4, 60, 14, c("stone", 4))
    cv.outline_box(5, 14, 59, 42, fill=c("maple", 2), border=c("yellow", 2))
    cv.rect(6, 15, 58, 40, c("maple", 3))
    cv.rect(5, 42, 59, 44, c("maple", 1))
    cv.hline(5, 59, 41, c("yellow", 3))

    # 2) Back Pair of Standing Brass Candelabra (x=8, x=55, y=4..22)
    for cx_b in (8, 55):
        cv.rect(cx_b - 2, 20, cx_b + 3, 22, c("yellow", 2))
        cv.vline(cx_b, 9, 21, c("yellow", 3))
        cv.hline(cx_b - 2, cx_b + 3, 10, c("yellow", 4))
        draw_candle(cv, cx_b - 2, 9, h=4, lit=True)
        draw_candle(cv, cx_b, 8, h=4, lit=True)
        draw_candle(cv, cx_b + 2, 9, h=4, lit=True)

    # 3) Sculpted Pale Marble Sarcophagus with Slid-Ajar Lid! (x=13..52, y=8..39)
    cv.drop_shadow(13, 38, 53, 40, c("maple", 0))
    # Sarcophagus Base Plinth (x=13..50, y=35..39)
    cv.outline_box(13, 35, 50, 39, fill=c("stone", 3), border=c("stone", 0))
    cv.hline(14, 49, 36, c("stone", 5))

    # Sarcophagus Front Carved Coffer Chest (x=14..49, y=23..36)
    cv.outline_box(14, 23, 49, 36, fill=c("stone", 3), border=c("stone", 0))
    for px0 in (16, 24, 32, 40):
        cv.outline_box(px0, 25, px0 + 7, 34, fill=c("stone", 2), border=c("stone", 1))
        cv.hline(px0 + 1, px0 + 6, 26, c("stone", 4))
        cv.rect(px0 + 2, 28, px0 + 5, 31, c("stone", 5))
        cv.px(px0 + 3, 30, c("stone", 1))

    # Exposed Dark Crimson-Lined Interior Cavity at Left where Heavy Lid is Slid Ajar! (x=14..19, y=9..24)
    cv.outline_box(14, 9, 21, 24, fill=c("ink", 0), border=c("stone", 0))
    cv.vline(15, 10, 23, c("stone", 4))  # thick marble chest rim
    cv.rect(16, 11, 19, 22, c("maple", 0))  # deep crimson velvet coffin lining
    cv.px(17, 15, c("white", 5))  # pale vampire claw/fingers gripping the rim!
    cv.px(17, 17, c("white", 5))
    cv.rect(14, 22, 50, 24, c("ink", 0))

    # Heavy Marble Sarcophagus Lid Slid 3px Right (x=18..52, y=8..23) with Chamfered Gothic Corners
    cv.outline_box(18, 8, 52, 23, fill=c("stone", 5), border=c("stone", 0))
    # Chamfered corners on lid for octagonal Gothic silhouette
    for cx_k, cy_k in [(18, 8), (51, 8), (18, 22), (51, 22)]:
        cv.px(cx_k, cy_k, c("maple", 2) if cy_k > 14 else c("stone", 2))
    cv.hline(19, 51, 9, c("white", 6))
    cv.vline(19, 9, 22, c("white", 5))
    cv.hline(19, 51, 21, c("stone", 3))
    cv.outline_box(21, 10, 49, 20, fill=c("stone", 4), border=c("stone", 2))

    # Bas-relief sculpted vampire effigy + longsword & bat-wing crest on lid top
    cv.rect(23, 13, 27, 17, c("white", 5))
    cv.px(25, 14, c("white", 6))
    cv.rect(27, 12, 36, 18, c("stone", 5))
    cv.hline(28, 46, 14, c("white", 6))
    cv.hline(28, 46, 15, c("stone", 2))
    cv.vline(31, 11, 19, c("white", 6))  # crossguard
    cv.px(40, 12, c("stone", 6))
    cv.px(42, 17, c("stone", 6))

    # 4) Front Pair of Standing Brass Candelabra (x=7, x=56, y=22..43)
    for cx_f in (7, 56):
        cv.rect(cx_f - 2, 41, cx_f + 3, 43, c("yellow", 1))
        cv.hline(cx_f - 1, cx_f + 2, 40, c("yellow", 3))
        cv.vline(cx_f, 28, 41, c("yellow", 3))
        cv.hline(cx_f - 2, cx_f + 3, 29, c("yellow", 4))
        draw_candle(cv, cx_b if False else cx_f - 2, 28, h=4, lit=True)
        draw_candle(cv, cx_f, 27, h=4, lit=True)
        draw_candle(cv, cx_f + 2, 28, h=4, lit=True)
    return cv


# ---------------------------------------------------------------------------
# 7. gm-w12-in-alchemy-autopsy-table (low_furniture, 4x2 = 64x32)
# ---------------------------------------------------------------------------
def build_alchemy_autopsy_table() -> Canvas:
    cv = Canvas(4, 2)  # 64x32
    cv.drop_shadow(3, 29, 62, 31, c("asphalt", 0))

    # 1) Broad 3/4 Workbench Top Plane (x=2..62, y=6..18)
    cv.outline_box(2, 6, 62, 18, fill=c("wood", 3), border=c("darkwood", 0))
    cv.hline(3, 61, 7, c("wood", 5))

    # Left half: Recessed Zinc / Steel Autopsy Drainage Slab (x=4..35, y=8..16)
    cv.outline_box(4, 8, 35, 16, fill=c("steel", 4), border=c("steel", 1))
    cv.hline(5, 34, 9, c("steel", 5))
    cv.hline(7, 32, 12, c("steel", 2))
    cv.vline(11, 10, 15, c("steel", 2))
    cv.ellipse_fill(15, 12, 3.2, 1.9, c("maple", 1))
    cv.px(15, 12, c("red", 2))
    # Surgical scalpel & forceps tray at left (x=5..11, y=10..15)
    cv.outline_box(5, 10, 11, 15, fill=c("steel", 5), border=c("steel", 2))
    cv.hline(6, 10, 12, c("white", 6))
    cv.px(9, 13, c("red", 3))

    # Right half: Dark Oak Alchemy Surface (x=35..60, y=8..16)
    cv.rect(35, 8, 60, 16, c("darkwood", 3))
    cv.hline(35, 60, 8, c("wood", 4))

    # 2) Props Rising from Tabletop:
    # A) Glass Alembic / Retort Distillation Rig (x=18..33, y=1..14)
    cv.vline(19, 9, 14, c("yellow", 2))
    cv.vline(24, 9, 14, c("yellow", 2))
    cv.hline(19, 25, 9, c("yellow", 4))
    cv.rect(21, 12, 23, 14, c("yellow", 3))
    cv.px(21, 11, c("orange", 4))
    cv.px(22, 10, c("yellow", 5))
    # Boiling glass bulb flask with glowing emerald reagent
    cv.ellipse_fill(21.5, 5.8, 3.5, 3.4, c("glass", 2))
    cv.ellipse_fill(21.5, 7.0, 2.8, 2.0, c("green", 4))
    cv.px(21, 7, c("green", 5))
    cv.px(20, 4, c("white", 6))
    cv.rect(21, 2, 23, 4, c("glass", 5))
    draw_line(cv, 22, 2, 27, 2, c("glass", 6))
    draw_line(cv, 27, 2, 30, 8, c("glass", 5))
    cv.outline_box(28, 9, 33, 14, fill=c("green", 3), border=c("glass", 3))
    cv.hline(29, 32, 10, c("glass", 5))
    cv.hline(29, 32, 12, c("green", 5))

    # B) Rack of Glowing Green & Amber Reagent Vials (x=35..46, y=3..12)
    cv.rect(35, 9, 46, 12, c("wood", 2))
    cv.hline(35, 46, 7, c("wood", 4))
    vials = [(36, "green", 4), (39, "teal", 4), (42, "orange", 4), (44, "green", 5)]
    for vx, vrmp, vi in vials:
        cv.vline(vx, 5, 11, c(vrmp, vi))
        cv.px(vx, 4, c("glass", 6))
        cv.px(vx, 3, c("cedar", 4))

    # C) Open Occult / Anatomy Grimoire + Bleached Skull Study on right (x=47..60, y=6..15)
    cv.outline_box(47, 8, 59, 15, fill=c("maple", 1), border=c("darkwood", 0))
    cv.rect(48, 9, 53, 14, c("cream", 5))
    cv.rect(53, 9, 58, 14, c("cream", 6))
    cv.vline(53, 9, 14, c("stone", 2))
    cv.outline_box(49, 10, 52, 13, fill=c("cream", 5), border=c("red", 3))
    cv.hline(54, 57, 10, c("ink", 1))
    cv.hline(54, 57, 12, c("ink", 1))

    # 3) Front Riveted Apron, Heavy Legs & Lower Specimen Shelf (y=18..30)
    cv.outline_box(3, 18, 61, 23, fill=c("darkwood", 2), border=c("darkwood", 0))
    for dx0, dx1 in [(5, 20), (22, 41), (43, 59)]:
        cv.outline_box(dx0, 19, dx1, 22, fill=c("wood", 2), border=c("darkwood", 0))
        mid = (dx0 + dx1) // 2
        cv.hline(mid - 1, mid + 2, 20, c("yellow", 3))

    cv.rect(4, 23, 60, 29, c("ink", 0))
    cv.rect(6, 26, 58, 28, c("darkwood", 2))
    cv.hline(6, 58, 26, c("wood", 3))
    for lx in (3, 30, 58):
        cv.outline_box(lx, 22, lx + 3, 30, fill=c("darkwood", 3), border=c("darkwood", 0))
    cv.outline_box(11, 23, 17, 28, fill=c("steel", 3), border=c("steel", 1))
    cv.hline(12, 16, 24, c("steel", 5))
    for jx, jcol in [(37, "green"), (43, "orange"), (49, "teal")]:
        cv.outline_box(jx, 23, jx + 4, 27, fill=c(jcol, 3), border=c("glass", 2))
        cv.px(jx + 1, 24, c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 8. gm-w12-in-cursed-mirror-vanity (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_cursed_mirror_vanity() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    cv.drop_shadow(4, 44, 45, 47, c("asphalt", 0))

    # 1) Ornate Baroque Gilded Mirror Frame (x=10..38, y=1..26)
    cv.ellipse_fill(24.5, 13.5, 12.5, 11.5, c("darkwood", 0))
    cv.rect(20, 2, 28, 5, c("yellow", 3))
    cv.rect(22, 1, 26, 4, c("yellow", 4))
    cv.px(24, 1, c("yellow", 5))
    cv.px(19, 3, c("yellow", 4))
    cv.px(28, 3, c("yellow", 4))
    cv.px(24, 3, c("red", 3))  # crimson cabochon gem in crown

    cv.ellipse_fill(24, 14, 12.0, 11.0, c("yellow", 2))
    cv.ellipse_fill(23.5, 13.8, 11.2, 10.2, c("yellow", 4))
    cv.rect(11, 18, 14, 26, c("wood", 3))
    cv.vline(11, 18, 26, c("darkwood", 0))
    cv.rect(34, 18, 37, 26, c("wood", 2))
    cv.vline(36, 18, 26, c("darkwood", 0))

    # Haunted Dark Glass Interior + Eerie Pale Apparition Face behind Cracks!
    cv.ellipse_fill(24, 14, 9.2, 8.5, c("glass", 0))
    cv.ellipse_fill(23, 14, 7.5, 7.0, c("glass", 1))
    # Pale ghostly visage in left-center of glass
    cv.ellipse_fill(21, 13.5, 2.8, 3.2, c("coolwhite", 2))
    cv.px(20, 13, c("ink", 0))  # hollow dark spectral eyes
    cv.px(22, 13, c("ink", 0))
    cv.ellipse_fill(21, 19, 4.2, 2.8, c("glass", 2))

    # Jagged Cracks Radiating from Impact Point (27, 12)
    impact = (27, 12)
    cracks = [(17, 8), (23, 6), (31, 8), (32, 15), (28, 21), (20, 20), (16, 15)]
    for tx, ty in cracks:
        draw_line(cv, impact[0], impact[1] + 1, tx, ty + 1, c("ink", 0))
        draw_line(cv, impact[0], impact[1], tx, ty, c("glass", 6))
    cv.px(27, 12, c("white", 6))
    cv.px(26, 11, c("white", 6))

    # 2) 3/4 Carved Mahogany Vanity Table (x=3..45, y=25..45)
    cv.outline_box(3, 25, 45, 34, fill=c("wood", 3), border=c("darkwood", 0))
    cv.hline(4, 44, 26, c("wood", 5))
    cv.hline(4, 44, 32, c("darkwood", 2))
    cv.rect(16, 26, 32, 33, c("cream", 5))
    cv.hline(16, 32, 32, c("cream", 3))

    # Open Jewelry Box on left (x=5..14, y=23..32)
    cv.outline_box(5, 23, 14, 27, fill=c("wood", 4), border=c("darkwood", 0))
    cv.rect(6, 24, 13, 26, c("red", 2))
    cv.outline_box(5, 27, 14, 32, fill=c("wood", 3), border=c("darkwood", 0))
    cv.rect(6, 27, 13, 29, c("red", 3))
    cv.px(8, 28, c("yellow", 5))
    cv.px(9, 29, c("yellow", 5))
    cv.px(10, 30, c("white", 6))
    cv.px(11, 28, c("yellow", 4))

    # Perfume Bottle & Lit Taper on right (x=34..43, y=22..32)
    cv.outline_box(34, 27, 38, 32, fill=c("pink", 3), border=c("pink", 0))
    cv.px(35, 28, c("white", 6))
    cv.px(36, 26, c("yellow", 4))
    cv.rect(40, 29, 43, 31, c("yellow", 3))
    draw_candle(cv, 41, 28, h=4, lit=True)

    # 3) Vanity Drawer Apron, Cabriole Legs & Tucked Velvet Stool (y=34..46)
    for dx0, dx1 in [(4, 16), (32, 44)]:
        cv.outline_box(dx0, 34, dx1, 39, fill=c("darkwood", 2), border=c("darkwood", 0))
        cv.hline(dx0 + 2, dx1 - 2, 35, c("wood", 3))
        cv.hline((dx0 + dx1) // 2 - 1, (dx0 + dx1) // 2 + 2, 36, c("yellow", 4))
    cv.rect(16, 34, 32, 36, c("darkwood", 1))
    for lx in (4, 13, 33, 41):
        cv.outline_box(lx, 38, lx + 3, 45, fill=c("wood", 3), border=c("darkwood", 0))

    cv.outline_box(17, 35, 31, 41, fill=c("maple", 3), border=c("maple", 0))
    cv.hline(18, 30, 36, c("red", 3))
    cv.px(21, 38, c("maple", 1))
    cv.px(26, 38, c("maple", 1))
    cv.hline(18, 30, 40, c("yellow", 3))
    cv.outline_box(18, 41, 21, 46, fill=c("wood", 3), border=c("darkwood", 0))
    cv.outline_box(27, 41, 30, 46, fill=c("wood", 3), border=c("darkwood", 0))
    return cv


# ---------------------------------------------------------------------------
# 9. gm-w12-in-long-banquet-table (low_furniture, 6x3 = 96x48)
# ---------------------------------------------------------------------------
def build_long_banquet_table() -> Canvas:
    cv = Canvas(6, 3)  # 96x48
    cv.drop_shadow(4, 43, 93, 46, c("asphalt", 0))

    chair_xs = [17, 34, 52, 69]

    # 1) Back Row of 4 Crimson Velvet High-Back Chairs peeking above table (y=3..15)
    for cx0 in chair_xs:
        cv.outline_box(cx0, 3, cx0 + 10, 15, fill=c("darkwood", 2), border=c("darkwood", 0))
        cv.px(cx0 + 1, 2, c("wood", 4))
        cv.px(cx0 + 8, 2, c("wood", 4))
        cv.hline(cx0 + 1, cx0 + 9, 4, c("wood", 4))
        cv.rect(cx0 + 2, 5, cx0 + 8, 14, c("maple", 3))
        cv.hline(cx0 + 2, cx0 + 8, 5, c("red", 3))
        cv.px(cx0 + 4, 8, c("maple", 1))
        cv.px(cx0 + 5, 11, c("maple", 1))

    # 2) Left & Right Head-of-Table Lord/Lady Armchairs (x=2..11 & x=85..94)
    cv.outline_box(2, 11, 7, 34, fill=c("darkwood", 2), border=c("darkwood", 0))
    cv.vline(3, 12, 33, c("wood", 4))
    cv.rect(4, 14, 7, 27, c("maple", 3))
    cv.outline_box(5, 25, 12, 31, fill=c("maple", 2), border=c("darkwood", 0))
    cv.rect(3, 31, 6, 38, c("darkwood", 1))
    cv.rect(8, 31, 11, 38, c("darkwood", 2))

    cv.outline_box(89, 11, 94, 34, fill=c("darkwood", 2), border=c("darkwood", 0))
    cv.vline(92, 12, 33, c("wood", 4))
    cv.rect(89, 14, 92, 27, c("maple", 3))
    cv.outline_box(84, 25, 91, 31, fill=c("maple", 2), border=c("darkwood", 0))
    cv.rect(85, 31, 88, 38, c("darkwood", 2))
    cv.rect(90, 31, 93, 38, c("darkwood", 1))

    # 3) Grand 3/4 Mahogany Banquet Table (x=10..86, y=13..41)
    cv.outline_box(10, 13, 86, 31, fill=c("wood", 3), border=c("darkwood", 0))
    cv.hline(11, 85, 14, c("wood", 5))
    cv.hline(11, 85, 15, c("wood", 4))
    cv.hline(11, 85, 29, c("darkwood", 2))

    # Crisp Ivory/White Damask Center Table Runner + Crimson Trim (x=11..85, y=19..25)
    cv.rect(11, 19, 85, 25, c("cream", 5))
    cv.hline(11, 85, 19, c("white", 6))
    cv.hline(11, 85, 24, c("cream", 3))
    cv.hline(12, 84, 21, c("maple", 3))
    cv.hline(12, 84, 22, c("yellow", 3))
    cv.rect(10, 20, 12, 34, c("cream", 4))
    cv.rect(84, 20, 86, 34, c("cream", 4))

    # 8 Porcelain Place Settings & Ruby Wine Goblets + Head Place Settings
    for cx0 in chair_xs:
        pcx = cx0 + 4
        cv.ellipse_fill(pcx, 16.5, 2.6, 1.5, c("steel", 3))
        cv.ellipse_fill(pcx, 16.5, 1.8, 1.0, c("white", 6))
        cv.px(pcx + 4, 15, c("red", 3))
        cv.px(pcx + 4, 16, c("red", 1))
        cv.px(pcx + 4, 17, c("glass", 5))

        cv.ellipse_fill(pcx, 27.2, 2.6, 1.5, c("steel", 3))
        cv.ellipse_fill(pcx, 27.2, 1.8, 1.0, c("white", 6))
        cv.px(pcx - 4, 25, c("red", 3))
        cv.px(pcx - 4, 26, c("red", 1))
        cv.px(pcx - 4, 27, c("glass", 5))

    # Head-of-table golden chalices & plates (x=14, x=81)
    for hpx in (15, 80):
        cv.ellipse_fill(hpx, 22, 2.0, 1.4, c("white", 6))
        cv.px(hpx, 19, c("yellow", 4))

    # Central Domed Silver Cloche Roast Platter (x=42..54, y=18..25)
    cv.ellipse_fill(48, 23, 6.0, 2.2, c("steel", 2))
    cv.ellipse_fill(48, 22.5, 5.2, 1.7, c("steel", 5))
    cv.ellipse_fill(48, 21, 4.5, 3.0, c("steel", 4))
    cv.ellipse_fill(47, 20.5, 2.8, 2.0, c("steel", 6))
    cv.px(46, 19, c("white", 6))
    cv.rect(47, 17, 49, 18, c("yellow", 4))

    # Ruby Wine Decanter & Silver Covered Dish flanking center
    cv.ellipse_fill(38, 21.5, 1.8, 2.2, c("red", 2))
    cv.px(38, 19, c("glass", 6))
    cv.ellipse_fill(58, 22, 3.0, 1.8, c("steel", 5))
    cv.px(58, 21, c("white", 6))

    # Two Tall 3-Branch Silver Candelabra on Table (cx=30 & cx=66, y=6..21)
    for scx in (30, 66):
        cv.rect(scx - 2, 20, scx + 3, 22, c("steel", 3))
        cv.px(scx, 20, c("white", 6))
        cv.vline(scx, 12, 20, c("steel", 5))
        cv.hline(scx - 3, scx + 4, 13, c("steel", 5))
        cv.px(scx - 3, 12, c("steel", 6))
        cv.px(scx + 3, 12, c("steel", 6))
        draw_candle(cv, scx - 3, 11, h=4, lit=True)
        draw_candle(cv, scx, 10, h=4, lit=True)
        draw_candle(cv, scx + 3, 11, h=4, lit=True)

    # 4) Table Front Carved Apron & Heavy Legs (y=31..42)
    cv.outline_box(11, 31, 85, 36, fill=c("darkwood", 2), border=c("darkwood", 0))
    cv.hline(12, 84, 32, c("wood", 3))
    cv.hline(12, 84, 34, c("yellow", 2))
    cv.rect(13, 36, 83, 42, c("ink", 0))
    for lx in (12, 46, 81):
        cv.outline_box(lx, 35, lx + 4, 43, fill=c("darkwood", 2), border=c("darkwood", 0))
        cv.vline(lx + 1, 36, 42, c("wood", 3))

    # 5) Front Row of 4 Tucked High-Back Velvet Chairs (3/4 Rear View, y=29..45)
    for cx0 in chair_xs:
        cv.outline_box(cx0, 29, cx0 + 10, 42, fill=c("darkwood", 2), border=c("darkwood", 0))
        cv.px(cx0 + 1, 28, c("wood", 4))
        cv.px(cx0 + 8, 28, c("wood", 4))
        cv.hline(cx0 + 1, cx0 + 9, 30, c("wood", 5))
        cv.rect(cx0 + 2, 32, cx0 + 8, 40, c("maple", 2))
        cv.hline(cx0 + 2, cx0 + 8, 32, c("maple", 3))
        cv.outline_box(cx0 + 1, 41, cx0 + 4, 45, fill=c("wood", 2), border=c("darkwood", 0))
        cv.outline_box(cx0 + 6, 41, cx0 + 9, 45, fill=c("wood", 2), border=c("darkwood", 0))
    return cv


# ---------------------------------------------------------------------------
# 10. gm-w12-in-grandfather-clock (tall_furniture, 2x3 = 32x48)
# ---------------------------------------------------------------------------
def build_grandfather_clock() -> Canvas:
    cv = Canvas(2, 3)  # 32x48
    cv.drop_shadow(6, 45, 28, 47, c("asphalt", 0))

    # 1) 3/4 Swan-Neck Arched Hood Top Plane & Brass Spire Finials (x=6..26, y=1..9)
    cv.outline_box(6, 3, 26, 9, fill=c("wood", 4), border=c("darkwood", 0))
    cv.hline(7, 25, 4, c("wood", 5))
    cv.outline_box(10, 1, 22, 5, fill=c("wood", 4), border=c("darkwood", 0))
    cv.hline(11, 21, 2, c("wood", 5))
    for fx, fy in [(7, 1), (16, 0), (24, 1)]:
        cv.px(fx, fy, c("yellow", 5))
        cv.px(fx, fy + 1, c("yellow", 3))

    # 2) Clock Dial Hood Section + Moon-Phase Lunette (x=6..26, y=8..22)
    cv.outline_box(6, 8, 26, 22, fill=c("darkwood", 2), border=c("darkwood", 0))
    for cx_p in (7, 24):
        cv.vline(cx_p, 9, 21, c("wood", 4))
        cv.px(cx_p, 9, c("yellow", 4))
        cv.px(cx_p, 20, c("yellow", 3))
    cv.outline_box(9, 9, 23, 21, fill=c("yellow", 2), border=c("darkwood", 0))
    # Tiny midnight-blue moon-phase arch at top of dial (x=13..19, y=9..11)
    cv.rect(13, 9, 19, 11, c("navy", 2))
    cv.px(16, 10, c("yellow", 5))
    # Cream circular clock face (cx=16, cy=15.5, r=4.6)
    cv.ellipse_fill(16, 15.5, 4.8, 4.6, c("cream", 5))
    cv.ellipse_fill(16, 15.5, 3.8, 3.8, c("cream", 6))
    for hx, hy in [(16, 12), (20, 16), (16, 19), (12, 16)]:
        cv.px(hx, hy, c("ink", 0))
    draw_line(cv, 16, 16, 16, 12, c("ink", 0))
    draw_line(cv, 16, 16, 14, 14, c("ink", 0))
    cv.px(16, 16, c("red", 3))

    # 3) Waist Case & Glass Pendulum Window (x=8..24, y=22..38)
    cv.outline_box(8, 22, 24, 38, fill=c("darkwood", 2), border=c("darkwood", 0))
    cv.vline(9, 23, 37, c("wood", 4))
    cv.vline(22, 23, 37, c("wood", 3))
    cv.outline_box(11, 24, 21, 37, fill=c("ink", 0), border=c("darkwood", 0))
    cv.rect(12, 25, 20, 36, c("glass", 0))
    cv.rect(13, 25, 15, 30, c("yellow", 2))
    cv.px(13, 26, c("yellow", 4))
    cv.rect(18, 26, 20, 31, c("yellow", 2))
    cv.px(18, 27, c("yellow", 4))
    cv.vline(16, 25, 32, c("yellow", 4))
    cv.ellipse_fill(16, 33, 2.4, 2.4, c("yellow", 3))
    cv.ellipse_fill(15.6, 32.6, 1.5, 1.5, c("yellow", 5))
    cv.px(15, 32, c("white", 6))
    draw_line(cv, 12, 28, 14, 26, c("glass", 4))

    # 4) Stepped 3/4 Plinth Base & Bracket Feet (x=6..26, y=38..46)
    cv.outline_box(6, 38, 26, 45, fill=c("darkwood", 2), border=c("darkwood", 0))
    cv.hline(7, 25, 39, c("wood", 5))
    cv.outline_box(9, 40, 23, 44, fill=c("wood", 2), border=c("darkwood", 0))
    cv.hline(10, 22, 41, c("wood", 3))
    cv.rect(6, 45, 10, 46, c("darkwood", 0))
    cv.rect(22, 45, 26, 46, c("darkwood", 0))
    return cv


# ---------------------------------------------------------------------------
# 11. gm-w12-in-canopy-fourposter (tall_furniture, 4x4 = 64x64)
# ---------------------------------------------------------------------------
def build_canopy_fourposter() -> Canvas:
    cv = Canvas(4, 4)  # 64x64
    cv.drop_shadow(6, 60, 60, 63, c("asphalt", 0))

    # 1) Grand 3/4 Tester Canopy Top Roof Plane (x=6..58, y=3..20)
    cv.outline_box(6, 3, 58, 20, fill=c("wood", 3), border=c("darkwood", 0))
    cv.hline(7, 57, 4, c("wood", 5))
    cv.vline(7, 4, 19, c("wood", 4))
    cv.outline_box(9, 5, 55, 18, fill=c("maple", 2), border=c("yellow", 2))
    for y in range(6, 17):
        for x in range(10, 54):
            dx = (x - 10) % 8
            dy = (y - 6) % 6
            if dx + dy == 5 or abs(dx - dy) == 3:
                cv.px(x, y, c("maple", 3))
            elif dx == 4 and dy == 3:
                cv.px(x, y, c("yellow", 3))

    # Scalloped Crimson Velvet Front Valance Pelmet & Gold Fringe (y=19..24)
    cv.rect(8, 19, 56, 23, c("maple", 2))
    cv.hline(8, 56, 19, c("red", 3))
    for x in range(8, 56):
        scallop = 23 if ((x // 4) % 2 == 0) else 22
        cv.px(x, scallop, c("yellow", 3))
        if x % 4 == 1:
            cv.px(x, scallop + 1, c("yellow", 4))

    # 2) Back Curtains, Carved Headboard & Plush Silk Pillows (y=22..36)
    cv.rect(9, 22, 55, 36, c("darkwood", 1))
    cv.outline_box(15, 23, 49, 33, fill=c("darkwood", 2), border=c("darkwood", 0))
    for hx0 in (17, 28, 39):
        cv.outline_box(hx0, 24, hx0 + 8, 31, fill=c("wood", 3), border=c("darkwood", 0))
        cv.hline(hx0 + 1, hx0 + 7, 25, c("wood", 4))

    for cx0, cx1 in [(9, 16), (48, 55)]:
        cv.rect(cx0, 23, cx1, 37, c("maple", 1))
        for fx in range(cx0 + 1, cx1 - 1, 2):
            cv.vline(fx, 24, 36, c("maple", 3))
        cv.hline(cx0 + 1, cx1 - 1, 31, c("yellow", 4))

    for px0, px1 in [(16, 30), (34, 48)]:
        cv.outline_box(px0, 28, px1, 35, fill=c("cream", 5), border=c("stone", 2))
        cv.rect(px0 + 2, 29, px1 - 2, 33, c("white", 6))
        cv.hline(px0 + 3, px1 - 3, 31, c("maple", 3))

    # 3) Expansive 3/4 Mattress, Folded Sheet & Quilted Crimson Bedspread (x=10..54, y=34..52)
    cv.outline_box(10, 34, 54, 39, fill=c("cream", 5), border=c("stone", 2))
    cv.hline(11, 53, 35, c("white", 6))
    cv.hline(11, 53, 37, c("yellow", 3))

    cv.outline_box(10, 38, 54, 52, fill=c("maple", 2), border=c("maple", 0))
    cv.hline(11, 53, 39, c("red", 3))
    for y in range(40, 51):
        for x in range(12, 52):
            qx = (x - 12) % 8
            qy = (y - 40) % 6
            if qx + qy == 5 or abs(qx - qy) == 3:
                cv.px(x, y, c("maple", 3))
            elif qx == 4 and qy == 3:
                cv.px(x, y, c("red", 3))
            elif qx == 0 and qy == 0:
                cv.px(x, y, c("maple", 1))
    cv.outline_box(13, 47, 51, 50, fill=c("maple", 3), border=c("yellow", 3))

    # 4) Carved Footboard, Continuous Corner Mahogany Posts & Tied-Back Velvet Front Drapes
    cv.outline_box(9, 50, 55, 59, fill=c("darkwood", 2), border=c("darkwood", 0))
    cv.hline(10, 54, 51, c("wood", 5))
    for fx0 in (12, 26, 40):
        cv.outline_box(fx0, 52, fx0 + 12, 57, fill=c("wood", 2), border=c("darkwood", 0))
        cv.hline(fx0 + 1, fx0 + 11, 53, c("wood", 4))
    cv.rect(10, 59, 54, 61, c("ink", 0))

    # Continuous solid mahogany corner posts + inner tied-back velvet drapes so frame reads rock-solid!
    for px0, drape_dir in [(6, 1), (55, -1)]:
        # Back post finial
        cv.outline_box(px0, 1, px0 + 3, 5, fill=c("wood", 4), border=c("darkwood", 0))
        cv.px(px0 + 1, 1, c("yellow", 4))
        # Front post finial + continuous turned post shaft (y=17..61)
        cv.outline_box(px0, 17, px0 + 3, 61, fill=c("wood", 3), border=c("darkwood", 0))
        cv.vline(px0 + 1, 18, 60, c("wood", 5))
        cv.px(px0 + 1, 17, c("yellow", 4))
        # Tied-back velvet curtain hanging just inside/overlapping post (y=23..52)
        dx0 = px0 + 2 if drape_dir == 1 else px0 - 4
        dx1 = px0 + 7 if drape_dir == 1 else px0 + 1
        cv.outline_box(dx0, 23, dx1, 43, fill=c("maple", 2), border=c("maple", 0))
        cv.vline(dx0 + 1, 24, 42, c("red", 3))
        cv.vline(dx0 + 3, 24, 42, c("maple", 3))
        tx0 = px0 + 1 if drape_dir == 1 else px0 - 2
        tx1 = px0 + 5 if drape_dir == 1 else px0 + 2
        cv.outline_box(tx0, 42, tx1, 52, fill=c("maple", 2), border=c("maple", 0))
        cv.hline(tx0, tx1, 42, c("yellow", 4))
        cv.vline(tx0 + 2, 43, 46, c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 12. gm-w12-in-suit-of-armor-pair (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def _draw_knight(cv: Canvas, cx: int, side: int) -> None:
    """Sculpt one 3/4 plate-steel knight centered at `cx` (`side`: -1 left, +1 right)."""
    px0, px1 = cx - 9, cx + 10
    cv.drop_shadow(px0 + 1, 45, px1 + 1, 47, c("asphalt", 0))
    # 3/4 Top Plane of Pedestal (y=36..41)
    cv.outline_box(px0, 36, px1, 41, fill=c("wood", 4), border=c("darkwood", 0))
    cv.rect(px0 + 2, 37, px1 - 2, 40, c("maple", 2))
    cv.hline(px0 + 2, px1 - 2, 37, c("red", 3))
    # Front Plinth Face + Brass Plaque (y=41..46)
    cv.outline_box(px0, 41, px1, 46, fill=c("darkwood", 2), border=c("darkwood", 0))
    cv.hline(px0 + 1, px1 - 1, 41, c("wood", 3))
    cv.rect(cx - 3, 42, cx + 4, 44, c("yellow", 3))
    cv.px(cx - 2, 42, c("yellow", 5))

    # Sabatons & Shin Greaves (y=28..39)
    for lx in (cx - 4, cx + 2):
        cv.outline_box(lx, 28, lx + 3, 38, fill=c("steel", 3), border=c("steel", 0))
        cv.vline(lx + 1, 29, 37, c("steel", 5))
        cv.px(lx + 1, 29, c("white", 6))
        cv.outline_box(lx - 1, 37, lx + 3, 40, fill=c("steel", 4), border=c("steel", 0))
        cv.px(lx, 38, c("steel", 6))

    # Crimson Velvet Tabard Skirt & Flared Steel Tassets (y=23..29)
    cv.rect(cx - 4, 24, cx + 5, 30, c("maple", 2))
    cv.vline(cx, 24, 30, c("yellow", 3))
    cv.outline_box(cx - 5, 23, cx + 6, 27, fill=c("steel", 3), border=c("steel", 0))
    cv.hline(cx - 4, cx + 5, 24, c("steel", 5))

    # Tapered Gothic Ridged Breastplate & Layered Pauldrons (y=15..24)
    cv.outline_box(cx - 5, 15, cx + 6, 21, fill=c("steel", 4), border=c("steel", 0))
    cv.outline_box(cx - 4, 20, cx + 5, 24, fill=c("steel", 4), border=c("steel", 0))
    cv.vline(cx - 1, 16, 23, c("steel", 6))
    cv.vline(cx, 16, 23, c("white", 6))
    cv.vline(cx + 2, 16, 23, c("steel", 2))
    cv.hline(cx - 3, cx + 4, 22, c("yellow", 3))

    cv.outline_box(cx - 7, 15, cx - 3, 21, fill=c("steel", 5), border=c("steel", 0))
    cv.px(cx - 5, 16, c("white", 6))
    cv.outline_box(cx + 4, 15, cx + 8, 21, fill=c("steel", 3), border=c("steel", 0))
    cv.px(cx + 5, 16, c("steel", 5))

    # Heraldic Heater Shield with Gold Cross on Inner Arm!
    sx0 = cx + 3 if side == -1 else cx - 7
    cv.outline_box(sx0, 18, sx0 + 5, 25, fill=c("maple", 2), border=c("steel", 0))
    cv.vline(sx0 + 2, 19, 24, c("yellow", 4))
    cv.hline(sx0 + 1, sx0 + 4, 20, c("yellow", 4))
    cv.px(sx0 + 2, 25, c("steel", 0))  # pointed shield tip

    # Outer Gauntlet gripping the Halberd Shaft
    hx = cx - 8 if side == -1 else cx + 8
    cv.rect(hx - 1, 19, hx + 2, 22, c("steel", 5))

    # Visored Gothic Helmet & Crimson Plume (y=4..15)
    cv.rect(cx - 1, 4, cx + 3, 7, c("red", 3))
    cv.px(cx, 4, c("red", 4))
    cv.px(cx + 2, 6, c("maple", 2))
    cv.outline_box(cx - 4, 7, cx + 5, 15, fill=c("steel", 4), border=c("steel", 0))
    cv.hline(cx - 3, cx + 4, 6, c("steel", 0))
    cv.rect(cx - 3, 7, cx + 2, 10, c("steel", 6))
    cv.px(cx - 2, 7, c("white", 6))
    cv.hline(cx - 3, cx + 4, 11, c("ink", 0))
    cv.hline(cx - 2, cx + 3, 13, c("steel", 2))
    cv.px(cx, 12, c("white", 6))

    # Tall Steel Halberd on Outer Side (y=1..39)
    cv.vline(hx, 6, 39, c("wood", 3))
    cv.vline(hx + (1 if side == -1 else -1), 14, 39, c("darkwood", 0))
    cv.vline(hx, 1, 7, c("steel", 6))
    cv.px(hx, 1, c("white", 6))
    cv.rect(hx - 1, 5, hx + 2, 7, c("yellow", 3))
    if side == -1:
        cv.rect(hx - 3, 7, hx, 14, c("steel", 5))
        cv.vline(hx - 3, 6, 15, c("white", 6))
        cv.vline(hx - 1, 8, 13, c("steel", 3))
        cv.hline(hx + 1, hx + 3, 9, c("steel", 4))
    else:
        cv.rect(hx + 1, 7, hx + 4, 14, c("steel", 4))
        cv.vline(hx + 3, 6, 15, c("white", 6))
        cv.vline(hx + 1, 8, 13, c("steel", 2))
        cv.hline(hx - 2, hx, 9, c("steel", 5))


def build_suit_of_armor_pair() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    _draw_knight(cv, cx=13, side=-1)
    _draw_knight(cv, cx=34, side=1)
    return cv


# ---------------------------------------------------------------------------
# Preview Contact Sheet (3x NEAREST -> /tmp/preview_w06.png)
# ---------------------------------------------------------------------------
def save_preview_3x(items: list[dict], out_path: Path) -> None:
    scale = 3
    cols = 4
    rows = (len(items) + cols - 1) // cols
    cell_w, cell_h = 310, 232
    pad = 16
    sheet = Image.new("RGBA", (pad * 2 + cols * cell_w, pad * 2 + rows * cell_h), (28, 26, 40, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, it in enumerate(items):
        r, col_i = divmod(idx, cols)
        ox = pad + col_i * cell_w
        oy = pad + r * cell_h
        draw.rectangle([ox + 4, oy + 4, ox + cell_w - 5, oy + cell_h - 5], fill=(42, 40, 56, 255), outline=(84, 76, 104, 255))

        im: Image.Image = it["canvas"].im
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)

        bx = ox + (cell_w - up.width) // 2
        by = oy + 14 + (cell_h - 46 - up.height) // 2
        step = 6
        for cy in range(0, up.height, step):
            for cx in range(0, up.width, step):
                chk = (58, 56, 74, 255) if ((cx // step + cy // step) % 2 == 0) else (48, 46, 62, 255)
                draw.rectangle([bx + cx, by + cy, min(bx + up.width - 1, bx + cx + step - 1), min(by + up.height - 1, by + cy + step - 1)], fill=chk)

        sheet.alpha_composite(up, (bx, by))
        label = f"{it['id'].replace('gm-w12-in-', '')} ({it['w']}x{it['h']})"
        draw.text((ox + 12, oy + cell_h - 24), label, fill=(236, 214, 198, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"[w06] Saved 3x preview sheet -> {out_path} ({sheet.width}x{sheet.height})")


def main() -> None:
    items = [
        {
            "id": "gm-w12-in-wall-wainscot",
            "name": "고딕 다마스크 벽지·웨인스코팅 벽체",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["gothic-manor", "interior", "wall", "wainscot", "damask", "sconce"],
            "description": "촛대 벽등과 진홍 다마스크 벽지·어두운 참나무 웨인스코팅 실내 벽체",
            "canvas": build_wall_wainscot(),
        },
        {
            "id": "gm-w12-in-crime-scene-rug",
            "name": "페르시아 융단 사건 현장",
            "type": "low_furniture",
            "w": 4,
            "h": 3,
            "tags": ["gothic-manor", "detective", "crime-scene", "rug", "clue", "mystery"],
            "description": "진홍 페르시아 융단 위 사건 현장(쓰러진 촛대·열쇠·단서 편지·검붉은 얼룩)",
            "canvas": build_crime_scene_rug(),
        },
        {
            "id": "gm-w12-in-detective-clue-board",
            "name": "추리 사건 칠판과 책상",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["gothic-manor", "detective", "clue-board", "desk", "mystery", "investigation"],
            "description": "붉은 실로 용의자 사진과 신문 스크랩을 연결한 추리 사건 칠판 & 책상",
            "canvas": build_detective_clue_board(),
        },
        {
            "id": "gm-w12-in-secret-bookcase",
            "name": "회전 비밀 통로 고서적 책장",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["gothic-manor", "detective", "secret-passage", "bookcase", "stairs", "library"],
            "description": "반쯤 회전해 어두운 비밀 통로 계단이 드러난 고서적 책장",
            "canvas": build_secret_bookcase(),
        },
        {
            "id": "gm-w12-in-gothic-fireplace",
            "name": "사슴 박제 고딕 대리석 벽난로",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["gothic-manor", "interior", "fireplace", "stag", "marble", "hearth"],
            "description": "사슴 박제 머리와 타오르는 장작불이 있는 대리석 벽난로",
            "canvas": build_gothic_fireplace(),
        },
        {
            "id": "gm-w12-in-vampire-sarcophagus",
            "name": "벨벳 단상 뱀파이어 대리석 석관",
            "type": "low_furniture",
            "w": 4,
            "h": 3,
            "tags": ["gothic-manor", "horror", "vampire", "sarcophagus", "crypt", "candelabra"],
            "description": "붉은 벨벳 단상 위 부조가 새겨진 대리석 석관과 촛대 4기",
            "canvas": build_vampire_sarcophagus(),
        },
        {
            "id": "gm-w12-in-alchemy-autopsy-table",
            "name": "연금술·해부 지하 실험 작업대",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": ["gothic-manor", "horror", "alchemy", "autopsy", "laboratory", "workbench"],
            "description": "지하 실험실 해부·연금술 작업대(유리 증류기·녹색 시약병·고서)",
            "canvas": build_alchemy_autopsy_table(),
        },
        {
            "id": "gm-w12-in-cursed-mirror-vanity",
            "name": "금 간 금장 거울 저주받은 화장대",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["gothic-manor", "horror", "mirror", "vanity", "cursed", "bedroom"],
            "description": "금이 간 금장 거울 화장대와 보석함",
            "canvas": build_cursed_mirror_vanity(),
        },
        {
            "id": "gm-w12-in-long-banquet-table",
            "name": "대식당 만찬 긴 식탁",
            "type": "low_furniture",
            "w": 6,
            "h": 3,
            "tags": ["gothic-manor", "interior", "banquet", "dining-table", "candelabra", "feast"],
            "description": "대식당 만찬 긴 식탁(은촛대·와인잔·덮개 접시·벨벳 하이백 의자)",
            "canvas": build_long_banquet_table(),
        },
        {
            "id": "gm-w12-in-grandfather-clock",
            "name": "마호가니 대형 황동 괘종시계",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": ["gothic-manor", "interior", "clock", "grandfather-clock", "mahogany", "pendulum"],
            "description": "황동 진자가 보이는 마호가니 대형 괘종시계",
            "canvas": build_grandfather_clock(),
        },
        {
            "id": "gm-w12-in-canopy-fourposter",
            "name": "진홍 벨벳 천개 4주 침대",
            "type": "tall_furniture",
            "w": 4,
            "h": 4,
            "tags": ["gothic-manor", "interior", "bed", "four-poster", "canopy", "velvet"],
            "description": "검붉은 벨벳 천개 커튼이 드리운 귀족 침실 4주 침대",
            "canvas": build_canopy_fourposter(),
        },
        {
            "id": "gm-w12-in-suit-of-armor-pair",
            "name": "중세 판금 갑옷 전시대 한 쌍",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["gothic-manor", "interior", "armor", "halberd", "knight", "hallway"],
            "description": "도끼창을 든 중세 판금 갑옷 전시대 한 쌍",
            "canvas": build_suit_of_armor_pair(),
        },
    ]

    verify_and_publish("w06", "gothic-manor", items)
    save_preview_3x(items, Path("/tmp/preview_w06.png"))


if __name__ == "__main__":
    main()
