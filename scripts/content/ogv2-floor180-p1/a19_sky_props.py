#!/usr/bin/env python3
"""Worker A19 — Sky-Island Airships, Levitating Flora & Sky-Plaza Props (29 pieces).

Pure 1-pass Carbon Medium 3/4 top-down pixel art locked to `fable-city.json`.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import TRANSPARENT, Canvas, c, verify_and_publish

RGBA = tuple[int, int, int, int]


# ---------------------------------------------------------------------------
# Crisp 1x pixel-art geometry & material helpers
# ---------------------------------------------------------------------------
def line(cv: Canvas, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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


def poly_fill(cv: Canvas, pts: list[tuple[float, float]], col: RGBA) -> None:
    if len(pts) < 3:
        return
    ys = [p[1] for p in pts]
    y_min = max(0, int(math.floor(min(ys))))
    y_max = min(cv.h - 1, int(math.ceil(max(ys))))
    n = len(pts)
    for y in range(y_min, y_max + 1):
        yc = y + 0.5
        xs: list[float] = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= yc < y2) or (y2 <= yc < y1):
                xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            xa = max(0, int(math.ceil(xs[k] - 0.5)))
            xb = min(cv.w - 1, int(math.floor(xs[k + 1] + 0.5)))
            for x in range(xa, xb + 1):
                cv.px(x, y, col)


def poly_outline(cv: Canvas, pts: list[tuple[int, int]], col: RGBA) -> None:
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        line(cv, x1, y1, x2, y2, col)


def ellipse_ring(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    col: RGBA,
    thick: float = 1.2,
    y_min: int | None = None,
    y_max: int | None = None,
) -> None:
    steps = max(48, int((rx + ry) * 6))
    for s in range(steps):
        ang = 2.0 * math.pi * s / steps
        px_x = cx + rx * math.cos(ang)
        px_y = cy + ry * math.sin(ang)
        iy = int(round(px_y))
        if y_min is not None and iy < y_min:
            continue
        if y_max is not None and iy > y_max:
            continue
        ix = int(round(px_x))
        cv.px(ix, iy, col)
        if thick > 1.3:
            cv.px(ix, iy + 1, col)


def shadow_oval(cv: Canvas, cx: float, cy: float, rx: float, ry: float, col: RGBA | None = None) -> None:
    sc = col or c("asphalt", 0)
    for y in range(max(0, int(cy - ry - 1)), min(cv.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(cv.w, int(cx + rx + 2))):
            if ((x - cx) / max(1.0, rx)) ** 2 + ((y - cy) / max(1.0, ry)) ** 2 <= 1.0:
                if cv.get(x, y)[3] == 0:
                    cv.px(x, y, sc)


def marble_plinth_34(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    top_h: int = 5,
    gold_trim: bool = True,
) -> None:
    """3/4 beveled white marble pedestal block with sunlit top slab and fluted front."""
    bdr = c("coolwhite", 0)
    # Shadow underneath
    cv.drop_shadow(x0 + 2, y1 - 1, x1 + 2, y1 + 2, c("asphalt", 0))
    # Top horizontal 3/4 slab
    cv.rect(x0 + 1, y0, x1 - 1, y0 + top_h, c("white", 5))
    cv.hline(x0 + 1, x1 - 1, y0, bdr)
    cv.hline(x0 + 2, x1 - 2, y0 + 1, c("white", 6))
    cv.vline(x0, y0 + 1, y1 - 1, bdr)
    cv.vline(x1 - 1, y0 + 1, y1 - 1, bdr)
    cv.hline(x0 + 1, x1 - 1, y0 + top_h, c("coolwhite", 2))
    # Front vertical face
    fy0 = y0 + top_h + 1
    cv.rect(x0 + 1, fy0, x1 - 1, y1 - 1, c("white", 3))
    if y1 - fy0 >= 4:
        cv.hline(x0 + 1, x1 - 1, fy0, c("white", 4))
        for fx in range(x0 + 3, x1 - 3, 4):
            cv.vline(fx, fy0 + 1, y1 - 2, c("coolwhite", 2))
            cv.vline(fx + 1, fy0 + 1, y1 - 2, c("white", 4))
    if gold_trim and y1 - fy0 >= 3:
        cv.hline(x0 + 2, x1 - 2, y0 + top_h, c("yellow", 3))
        cv.px(x0 + 2, y0 + top_h, c("yellow", 5))
    cv.hline(x0 + 1, x1 - 1, y1 - 2, c("coolwhite", 1))
    cv.hline(x0 + 1, x1 - 1, y1 - 1, bdr)


def brass_column(cv: Canvas, x: int, y0: int, y1: int, w: int = 4) -> None:
    """Cylindrical vertical brass rod/pipe with crisp left highlight & dark edge."""
    for y in range(y0, y1):
        if w <= 2:
            cv.px(x, y, c("yellow", 4))
            cv.px(x + 1, y, c("yellow", 1))
        elif w == 3:
            cv.px(x, y, c("yellow", 1))
            cv.px(x + 1, y, c("yellow", 5 if (y % 7 == 1) else 4))
            cv.px(x + 2, y, c("orange", 1))
        else:
            cv.px(x, y, c("yellow", 0))
            cv.px(x + 1, y, c("yellow", 5))
            for k in range(2, w - 1):
                cv.px(x + k, y, c("yellow", 3 if k == 2 else 2))
            cv.px(x + w - 1, y, c("orange", 1))


# ---------------------------------------------------------------------------
# 1. Royal Sky Galleon (8x4 = 128x64)
# ---------------------------------------------------------------------------
def build_royal_sky_galleon() -> Canvas:
    cv = Canvas(8, 4)  # 128 x 64
    # Hover ground shadow on dock below
    shadow_oval(cv, 63, 59, 44, 3.8, c("asphalt", 0))
    shadow_oval(cv, 63, 59, 28, 2.2, c("kuro", 0))

    # --- Far/Upper lateral white wing-fin (behind upper mid-hull) ---
    far_wing = [(44, 17), (36, 4), (58, 3), (75, 9), (79, 17)]
    poly_fill(cv, far_wing, c("coolwhite", 4))
    poly_fill(cv, [(40, 6), (57, 4), (72, 10), (50, 11)], c("white", 6))
    for fx in range(44, 74, 6):
        line(cv, fx, 16, fx - 5, 5, c("coolwhite", 2))
    poly_outline(cv, far_wing, c("coolwhite", 0))
    line(cv, 37, 4, 58, 3, c("yellow", 4))
    line(cv, 58, 3, 74, 9, c("yellow", 3))

    # --- Glowing Cyan Levitation Crystal Keel (along belly y=43..51) ---
    keel_pts = [(28, 43), (96, 43), (90, 50), (62, 52), (34, 49)]
    poly_fill(cv, keel_pts, c("teal", 3))
    poly_fill(cv, [(34, 44), (90, 44), (84, 48), (40, 47)], c("teal", 5))
    cv.hline(44, 80, 45, c("white", 6))
    cv.hline(38, 86, 49, c("glass", 3))
    poly_outline(cv, keel_pts, c("teal", 0))
    # Golden keel ribs clasping the crystal
    for kx in (38, 50, 62, 74, 86):
        cv.vline(kx, 42, 50, c("yellow", 3))
        cv.px(kx, 44, c("yellow", 5))

    # --- Stern brass rudder & twin thrust propellers (left x=4..15) ---
    poly_fill(cv, [(5, 25), (14, 23), (14, 40), (6, 37)], c("yellow", 2))
    poly_outline(cv, [(5, 25), (14, 23), (14, 40), (6, 37)], c("yellow", 0))
    cv.hline(6, 13, 27, c("yellow", 4))
    cv.hline(7, 13, 32, c("orange", 3))
    cv.vline(4, 22, 31, c("yellow", 5))
    cv.vline(4, 33, 41, c("yellow", 4))
    cv.px(4, 26, c("white", 6))

    # --- Main Mahogany Hull Side (3/4 tumblehome galleon body) ---
    hull_pts = [
        (11, 14),
        (41, 14),
        (45, 19),
        (96, 19),
        (116, 15),
        (110, 29),
        (100, 41),
        (88, 44),
        (26, 44),
        (14, 39),
    ]
    poly_fill(cv, hull_pts, c("floorwood", 2))
    # Sunlit upper hull plank strakes & shadowed lower belly
    for y in range(16, 44):
        for x in range(11, 117):
            if cv.get(x, y)[3] == 0:
                continue
            if y < 25:
                col = c("floorwood", 4 if (y % 3 == 0) else 3)
            elif y < 35:
                col = c("floorwood", 3 if (y % 4 == 0) else 2)
            elif y < 40:
                col = c("floorwood", 1)
            else:
                col = c("floorwood", 0)
            # Subtle plank joint lines
            if y % 4 == 3 and y < 41:
                col = c("floorwood", 1 if y < 34 else 0)
            cv.px(x, y, col)

    # --- 3/4 Top Planked Decks (visible horizontal top surfaces!) ---
    # 1) Raised Aft Quarterdeck (x=12..43, y=10..22)
    qdeck = [(14, 10), (41, 10), (44, 21), (12, 21)]
    poly_fill(cv, qdeck, c("cedar", 5))
    for dy in (13, 16, 19):
        cv.hline(14, 42, dy, c("cedar", 3))
    poly_outline(cv, qdeck, c("wood", 1))
    # Royal skylight cabin on quarterdeck
    cv.outline_box(17, 12, 29, 19, c("blue", 4), c("blue", 1), hi=c("white", 6), sh=c("blue", 2))
    cv.vline(23, 12, 19, c("yellow", 4))
    # Ship's Helm Wheel on quarterdeck (x=33..38, y=11..19)
    cv.vline(35, 13, 20, c("wood", 2))
    ellipse_ring(cv, 36, 14, 3, 3, c("yellow", 4))
    cv.px(36, 14, c("yellow", 5))
    cv.px(36, 10, c("yellow", 5))
    cv.px(39, 14, c("yellow", 4))
    # Quarterdeck golden balustrade railing
    cv.hline(13, 42, 9, c("yellow", 5))
    for rx in range(14, 42, 3):
        cv.vline(rx, 9, 12, c("yellow", 3))
    cv.hline(12, 44, 21, c("yellow", 4))

    # 2) Broad Waist Main Deck (x=44..97, y=16..27)
    mdeck = [(44, 16), (96, 16), (98, 26), (43, 26)]
    poly_fill(cv, mdeck, c("cedar", 4))
    for dy in (18, 21, 24):
        cv.hline(45, 96, dy, c("cedar", 2))
    cv.hline(45, 95, 17, c("cedar", 5))
    # Central brass-trimmed cargo grate & capstan on deck
    cv.outline_box(58, 18, 76, 24, c("wood", 2), c("yellow", 3))
    for gx in range(60, 75, 3):
        cv.vline(gx, 19, 23, c("cedar", 4))
    cv.rect(83, 19, 87, 23, c("yellow", 4))
    cv.px(84, 19, c("white", 6))
    # Top rail far edge
    cv.hline(44, 96, 15, c("yellow", 4))

    # 3) Raised Foredeck & Golden Figurehead Bowsprit (x=95..125, y=11..25)
    fdeck = [(95, 16), (114, 13), (116, 22), (96, 25)]
    poly_fill(cv, fdeck, c("cedar", 5))
    line(cv, 96, 19, 114, 17, c("cedar", 3))
    poly_outline(cv, fdeck, c("wood", 1))
    # Bowsprit spar & golden eagle/angel figurehead
    line(cv, 112, 16, 125, 11, c("wood", 1))
    line(cv, 112, 15, 125, 10, c("yellow", 4))
    cv.px(125, 10, c("white", 6))
    poly_fill(cv, [(112, 17), (120, 15), (117, 22), (111, 23)], c("yellow", 4))
    cv.px(118, 16, c("yellow", 5))
    cv.px(115, 20, c("orange", 3))

    # --- Royal Azure & Gold Hull Trim, Stern Gallery & Portholes ---
    # Royal blue sheer strake with golden moldings
    line(cv, 12, 22, 44, 22, c("yellow", 5))
    line(cv, 44, 26, 97, 26, c("yellow", 5))
    line(cv, 97, 25, 115, 21, c("yellow", 5))
    cv.rect(44, 27, 97, 30, c("blue", 3))
    cv.hline(44, 97, 27, c("blue", 4))
    cv.hline(44, 97, 30, c("yellow", 3))

    # Aft stern gallery glowing windows (x=15..38, y=24..31)
    for wx in (16, 23, 30):
        cv.outline_box(wx, 24, wx + 5, 31, c("glass", 5), c("yellow", 3))
        cv.px(wx + 1, 25, c("white", 6))
        cv.px(wx + 2, 28, c("teal", 5))

    # Round brass portholes along mid-hull
    for px_x in (48, 59, 70, 81, 92, 102):
        py_y = 33 if px_x < 98 else 30
        cv.rect(px_x - 1, py_y - 1, px_x + 3, py_y + 3, c("yellow", 3))
        cv.px(px_x, py_y, c("white", 6))
        cv.px(px_x + 1, py_y, c("teal", 5))
        cv.px(px_x, py_y + 1, c("glass", 4))
        cv.px(px_x + 1, py_y + 1, c("glass", 3))

    # Hull dark wood outline
    poly_outline(cv, hull_pts, c("wood", 0))

    # --- Near/Foreground Lateral White Wing-Fin (sweeping 3/4 out & down) ---
    near_wing = [(52, 33), (82, 33), (74, 49), (44, 54), (39, 46)]
    poly_fill(cv, near_wing, c("white", 5))
    poly_fill(cv, [(53, 34), (79, 34), (72, 41), (48, 42)], c("white", 6))
    poly_fill(cv, [(43, 47), (72, 45), (73, 49), (45, 53)], c("coolwhite", 3))
    # Feather slots & golden leading wing-spar
    for wx in range(48, 76, 6):
        line(cv, wx + 4, 35, wx - 4, 50, c("coolwhite", 2))
    poly_outline(cv, near_wing, c("coolwhite", 0))
    cv.hline(51, 82, 33, c("yellow", 4))
    cv.hline(52, 80, 34, c("yellow", 5))
    # Golden wing-mount emblem
    cv.outline_box(62, 32, 69, 37, c("yellow", 4), c("orange", 1), hi=c("white", 6))
    cv.px(65, 34, c("teal", 5))

    # Tiny royal pennant on stern flagpole
    cv.vline(13, 3, 11, c("yellow", 4))
    poly_fill(cv, [(5, 4), (13, 3), (13, 7), (7, 8)], c("blue", 4))
    cv.hline(6, 13, 4, c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 2. Cloud-Cutter Skiff (5x3 = 80x48)
# ---------------------------------------------------------------------------
def build_cloud_cutter_skiff() -> Canvas:
    cv = Canvas(5, 3)  # 80 x 48
    shadow_oval(cv, 42, 43, 27, 2.8, c("asphalt", 0))

    # Far upper stabilizer fin (behind upper fuselage)
    far_fin = [(24, 15), (18, 5), (34, 5), (44, 14)]
    poly_fill(cv, far_fin, c("coolwhite", 4))
    cv.hline(19, 33, 6, c("white", 6))
    line(cv, 20, 7, 36, 9, c("blue", 4))
    poly_outline(cv, far_fin, c("navy", 1))

    # Brass rear propeller & engine nacelle (left x=4..15, y=14..33)
    cv.outline_box(7, 18, 16, 29, c("yellow", 3), c("yellow", 0), hi=c("yellow", 5), sh=c("orange", 2))
    # Spinning twin brass propeller blades
    poly_fill(cv, [(4, 11), (7, 11), (7, 22), (5, 22)], c("yellow", 4))
    poly_fill(cv, [(4, 24), (7, 24), (7, 35), (5, 35)], c("yellow", 3))
    cv.vline(5, 12, 21, c("white", 6))
    cv.vline(6, 25, 34, c("orange", 3))
    cv.outline_box(4, 21, 8, 26, c("orange", 3), c("yellow", 0), hi=c("yellow", 5))

    # Glowing cyan under-keel levitation rail
    cv.rect(24, 32, 61, 35, c("teal", 4))
    cv.hline(26, 59, 33, c("teal", 5))
    cv.hline(30, 52, 33, c("white", 6))
    cv.hline(24, 61, 35, c("teal", 1))

    # Sleek 3/4 Azure-and-White Skiff Hull (x=13..76, y=13..33)
    hull = [(14, 16), (52, 13), (75, 21), (66, 30), (56, 33), (18, 32), (13, 27)]
    poly_fill(cv, hull, c("blue", 3))
    # Crisp white upper cowling / 3/4 top deck surface
    top_deck = [(15, 16), (52, 13), (74, 21), (56, 23), (15, 22)]
    poly_fill(cv, top_deck, c("white", 5))
    line(cv, 17, 16, 52, 14, c("white", 6))
    line(cv, 52, 14, 72, 20, c("white", 6))
    # Azure racing chevron on nose cone
    poly_fill(cv, [(54, 16), (72, 21), (57, 22)], c("blue", 4))
    line(cv, 15, 23, 68, 24, c("white", 6))
    # Deep azure lower chine
    poly_fill(cv, [(15, 28), (65, 28), (56, 32), (18, 32)], c("blue", 2))
    line(cv, 18, 31, 57, 31, c("blue", 1))

    # Open 3/4 Scout Cockpit & Slanted Windscreen (x=27..51, y=13..22)
    poly_fill(cv, [(28, 16), (45, 16), (47, 21), (27, 21)], c("kuro", 1))
    # Tan leather pilot seat & golden control stick
    cv.rect(29, 15, 34, 21, c("cha", 4))
    cv.vline(30, 15, 20, c("cha", 6))
    cv.px(40, 18, c("teal", 5))
    cv.px(41, 19, c("yellow", 5))
    # Swept cyan windscreen canopy
    windscreen = [(42, 12), (48, 12), (54, 19), (45, 21)]
    poly_fill(cv, windscreen, c("glass", 5))
    line(cv, 44, 13, 50, 19, c("white", 6))
    line(cv, 42, 12, 48, 12, c("yellow", 4))
    line(cv, 45, 21, 54, 19, c("yellow", 3))

    poly_outline(cv, hull, c("navy", 0))
    # Golden nose pitot spear
    cv.hline(73, 78, 21, c("yellow", 4))
    cv.px(77, 21, c("white", 6))

    # Near foreground swept wing stabilizer (x=25..50, y=26..39)
    near_fin = [(28, 26), (48, 26), (41, 38), (22, 39)]
    poly_fill(cv, near_fin, c("white", 5))
    cv.hline(29, 47, 27, c("white", 6))
    poly_fill(cv, [(24, 35), (42, 34), (41, 38), (23, 39)], c("blue", 4))
    poly_outline(cv, near_fin, c("navy", 1))
    cv.hline(28, 48, 26, c("yellow", 4))
    return cv


# ---------------------------------------------------------------------------
# 3. Balloon Cargo Barge (6x4 = 96x64)
# ---------------------------------------------------------------------------
def build_balloon_cargo_barge() -> Canvas:
    cv = Canvas(6, 4)  # 96 x 64
    shadow_oval(cv, 49, 60, 27, 2.8, c("asphalt", 0))

    # Tail rudder fins on left end of gasbag (x=5..18, y=7..27)
    poly_fill(cv, [(6, 7), (16, 11), (16, 24), (6, 27), (9, 17)], c("red", 3))
    line(cv, 7, 8, 15, 11, c("red", 5))
    poly_outline(cv, [(6, 7), (16, 11), (16, 24), (6, 27), (9, 17)], c("red", 0))

    # Striped Cream-and-Gold Dirigible Gasbag Envelope (cx=49, cy=17, rx=38, ry=14)
    cx, cy, rx, ry = 49.0, 17.0, 38.0, 14.0
    for y in range(2, 33):
        for x in range(10, 89):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                continue
            if r2 > 0.89:
                cv.px(x, y, c("wood", 1))
                continue
            # Curved meridian gore index for 3D balloon segments
            gore = int((nx * 5.2 + 6.0)) % 2
            # Lightness from top-left (-0.35, -0.45)
            lit = -nx * 0.25 - ny * 0.78
            # Crimson waist band with golden rivets around equator (ny in -0.14..0.16)
            if -0.14 <= ny <= 0.16:
                ri = 4 if lit > 0.15 else (3 if lit > -0.2 else 2)
                col = c("red", ri)
                if abs(ny) < 0.04 and (x % 6 == 0):
                    col = c("yellow", 5)
            elif gore == 0:
                ci = 6 if lit > 0.38 else (5 if lit > 0.05 else (4 if lit > -0.3 else 2))
                col = c("cream", ci)
            else:
                yi = 5 if lit > 0.40 else (4 if lit > 0.05 else (3 if lit > -0.3 else 1))
                col = c("yellow", yi)
            cv.px(x, y, col)

    # Nose cone cap on gasbag right tip
    cv.rect(85, 15, 89, 20, c("yellow", 4))
    cv.px(88, 16, c("white", 6))

    # Suspension rigging ropes connecting envelope down to gondola
    for gx, bx in ((24, 22), (35, 34), (48, 48), (61, 62), (72, 74)):
        line(cv, gx, 30, bx, 40, c("straw", 2))
        cv.px(gx, 30, c("yellow", 4))

    # Rear brass ducted propeller behind gondola (x=11..20, y=42..53)
    cv.outline_box(13, 44, 20, 51, c("yellow", 3), c("yellow", 0), hi=c("yellow", 5))
    cv.vline(11, 41, 54, c("yellow", 4))
    cv.vline(12, 42, 53, c("orange", 3))
    cv.px(11, 43, c("white", 6))

    # 3/4 Open Crate-Laden Wooden Gondola (x=19..79, y=38..56)
    # Back rail & open interior floor
    cv.rect(21, 38, 76, 46, c("wood", 2))
    cv.hline(21, 76, 38, c("wood", 4))

    # Visible 3/4 cargo crates, canvas sack & glowing barrel inside gondola!
    # Crate 1 (left, cedar)
    cv.outline_box(24, 34, 36, 45, c("cedar", 4), c("wood", 1), hi=c("cedar", 6))
    line(cv, 25, 35, 34, 43, c("wood", 2))
    # Crate 2 (tall middle-left)
    cv.outline_box(36, 32, 49, 45, c("cedar", 5), c("wood", 1), hi=c("cream", 6))
    cv.hline(37, 48, 36, c("cedar", 3))
    cv.rect(40, 38, 45, 42, c("white", 5))
    # Glowing aether cask (middle-right)
    cv.outline_box(50, 35, 60, 45, c("wood", 3), c("wood", 0), hi=c("cedar", 5))
    cv.rect(52, 38, 58, 41, c("teal", 4))
    cv.px(54, 38, c("white", 6))
    # Crate 3 (right, straw/cedar)
    cv.outline_box(60, 34, 72, 45, c("straw", 4), c("wood", 1), hi=c("straw", 5))
    cv.vline(65, 35, 44, c("red", 3))

    # Foreground wooden barge hull side (y=44..56)
    barge = [(19, 44), (78, 44), (73, 55), (24, 55)]
    poly_fill(cv, barge, c("wood", 4))
    cv.hline(20, 77, 45, c("cedar", 5))
    cv.hline(21, 76, 48, c("wood", 2))
    cv.hline(22, 75, 51, c("wood", 3))
    cv.hline(23, 74, 53, c("wood", 1))
    poly_outline(cv, barge, c("wood", 0))

    # Ballast sandbags hanging along front gunwale
    for sx in (29, 46, 63):
        cv.outline_box(sx, 45, sx + 5, 51, c("straw", 4), c("wood", 1), hi=c("straw", 5))
        cv.px(sx + 2, 44, c("yellow", 4))
    return cv


# ---------------------------------------------------------------------------
# 4. Pirate Sky Raider (6x3 = 96x48)
# ---------------------------------------------------------------------------
def build_pirate_sky_raider() -> Canvas:
    cv = Canvas(6, 3)  # 96 x 48
    shadow_oval(cv, 48, 44, 33, 2.6, c("asphalt", 0))

    # Raked dark iron mast & tattered black pirate pennant (x=7..31, y=2..18)
    line(cv, 30, 17, 26, 2, c("steel", 2))
    line(cv, 31, 17, 27, 2, c("steel", 4))
    # Tattered black swallowtail pennant
    pennant = [(7, 4), (26, 3), (27, 11), (11, 12), (15, 8), (6, 7)]
    poly_fill(cv, pennant, c("kuro", 1))
    poly_outline(cv, pennant, c("kuro", 0))
    # Crisp pixel skull/cross emblem on pennant
    cv.rect(19, 5, 22, 8, c("white", 5))
    cv.px(19, 6, c("kuro", 0))
    cv.px(21, 6, c("kuro", 0))
    cv.px(17, 9, c("white", 4))
    cv.px(23, 9, c("white", 4))

    # Far jagged bat-wing stabilizer (x=38..58, y=6..16)
    far_wing = [(38, 16), (34, 7), (46, 10), (50, 6), (58, 16)]
    poly_fill(cv, far_wing, c("red", 2))
    line(cv, 34, 7, 46, 10, c("steel", 4))
    line(cv, 50, 6, 58, 16, c("steel", 4))
    poly_outline(cv, far_wing, c("kuro", 0))

    # Twin rear furnace thrusters with fiery exhaust (x=3..15, y=19..33)
    cv.outline_box(7, 19, 15, 25, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    cv.outline_box(7, 26, 15, 33, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    # Exhaust flame cones
    for fy in (21, 28):
        cv.rect(4, fy, 8, fy + 3, c("orange", 4))
        cv.rect(5, fy + 1, 8, fy + 2, c("yellow", 5))
        cv.px(3, fy + 1, c("red", 3))

    # 3/4 Dark Iron-and-Crimson Assault Hull (x=13..84, y=15..35)
    hull = [(14, 16), (76, 15), (86, 22), (79, 32), (66, 35), (17, 34), (13, 27)]
    poly_fill(cv, hull, c("kuro", 2))

    # 3/4 Top Combat Deck (darkwood planks visible on top!)
    deck = [(16, 16), (74, 16), (82, 22), (15, 23)]
    poly_fill(cv, deck, c("darkwood", 4))
    cv.hline(17, 76, 18, c("darkwood", 2))
    cv.hline(17, 79, 21, c("darkwood", 3))
    cv.hline(16, 74, 15, c("steel", 4))
    # Armored bridge shield & wheel
    cv.outline_box(20, 13, 30, 20, c("kuro", 3), c("kuro", 0), hi=c("steel", 5))
    cv.px(25, 16, c("red", 4))

    # Crimson warpaint stripe & riveted steel armor plates along hull flank
    poly_fill(cv, [(15, 24), (83, 23), (80, 28), (16, 28)], c("red", 2))
    cv.hline(16, 82, 24, c("red", 4))
    # Jagged shark-teeth warpaint at bow (x=66..81, y=25..30)
    for tx in range(67, 80, 4):
        cv.px(tx, 27, c("white", 5))
        cv.px(tx + 1, 27, c("white", 5))
        cv.px(tx, 28, c("white", 4))
    # Riveted steel plate seams
    for rx in range(24, 72, 12):
        cv.vline(rx, 24, 34, c("kuro", 0))
        cv.px(rx + 2, 30, c("steel", 5))
        cv.px(rx + 9, 30, c("steel", 4))
    poly_outline(cv, hull, c("kuro", 0))

    # --- Twin Harpoon Bow Launchers (far-upper & near-lower harpoons jutting to x=94) ---
    # Far harpoon (y=15..18)
    cv.rect(74, 14, 83, 18, c("steel", 3))
    cv.hline(82, 92, 15, c("steel", 5))
    cv.px(93, 15, c("white", 6))
    cv.px(91, 14, c("steel", 4))
    cv.px(90, 16, c("steel", 3))
    # Near harpoon cannon (y=21..26) with coiled rope
    cv.outline_box(73, 20, 84, 25, c("steel", 3), c("kuro", 0), hi=c("steel", 5))
    cv.rect(70, 21, 74, 24, c("straw", 4))  # rope drum
    cv.hline(84, 94, 22, c("steel", 6))
    cv.hline(84, 93, 23, c("steel", 3))
    cv.px(94, 22, c("white", 6))
    cv.px(92, 20, c("steel", 5))
    cv.px(91, 21, c("steel", 5))
    cv.px(91, 24, c("steel", 4))

    # Near foreground spiked crimson-and-iron blade wing (x=36..62, y=28..40)
    near_wing = [(38, 28), (60, 28), (54, 39), (46, 36), (35, 40)]
    poly_fill(cv, near_wing, c("kuro", 3))
    poly_fill(cv, [(40, 29), (58, 29), (53, 36), (39, 35)], c("red", 3))
    cv.hline(38, 60, 28, c("steel", 5))
    poly_outline(cv, near_wing, c("kuro", 0))
    return cv


# ---------------------------------------------------------------------------
# 5. Brass Mooring Bollard (2x2 = 32x32)
# ---------------------------------------------------------------------------
def build_brass_mooring_bollard() -> Canvas:
    cv = Canvas(2, 2)  # 32 x 32
    marble_plinth_34(cv, 3, 15, 28, 29, top_h=6, gold_trim=True)
    # Corner anchor bolts on marble top
    cv.px(6, 17, c("steel", 3))
    cv.px(24, 17, c("steel", 3))

    # Brass base flange on plinth top
    cv.outline_box(9, 14, 21, 19, c("yellow", 3), c("yellow", 0), hi=c("yellow", 5))

    # Heavy brass twin-horn bollard column & T-horns (x=5..25, y=4..16)
    cv.outline_box(11, 8, 19, 16, c("yellow", 3), c("yellow", 0))
    cv.vline(13, 8, 15, c("yellow", 5))
    cv.vline(17, 8, 15, c("orange", 2))

    # Twin flared cleat horns
    horns = [(5, 6), (11, 5), (19, 5), (25, 6), (25, 10), (19, 9), (11, 9), (5, 10)]
    poly_fill(cv, horns, c("yellow", 4))
    cv.hline(7, 23, 6, c("yellow", 5))
    cv.px(7, 6, c("white", 6))
    cv.px(14, 5, c("white", 6))
    cv.hline(6, 24, 9, c("orange", 2))
    poly_outline(cv, horns, c("yellow", 0))
    # Domed brass cap in center
    cv.rect(13, 3, 17, 6, c("yellow", 4))
    cv.hline(13, 16, 4, c("white", 6))
    cv.hline(13, 17, 3, c("yellow", 0))

    # Thick coiled hawser rope wrapped around post & coiled on plinth right
    for ry in (10, 12, 14):
        cv.hline(10, 20, ry, c("straw", 4 if ry != 12 else 5))
        cv.px(10, ry, c("straw", 2))
        cv.px(19, ry, c("straw", 2))
    # Neat 3/4 rope coil resting on marble top & draping front
    cv.ellipse_fill(22, 19, 4.5, 2.8, c("straw", 2))
    cv.ellipse_fill(22, 18, 3.8, 2.2, c("straw", 4))
    ellipse_ring(cv, 22, 18, 2.4, 1.3, c("straw", 5))
    cv.px(22, 18, c("straw", 1))
    line(cv, 18, 14, 21, 17, c("straw", 4))
    return cv


# ---------------------------------------------------------------------------
# 6. Windsock Mast (2x4 = 32x64)
# ---------------------------------------------------------------------------
def build_windsock_mast() -> Canvas:
    cv = Canvas(2, 4)  # 32 x 64
    marble_plinth_34(cv, 4, 49, 20, 61, top_h=4, gold_trim=True)
    # Steel collar flange
    cv.outline_box(9, 46, 15, 51, c("steel", 4), c("steel", 1), hi=c("steel", 6))

    # Tall polished brass mast (x=10..13, y=6..47)
    brass_column(cv, 10, 6, 47, w=4)
    for ry in (18, 30, 40):
        cv.hline(9, 15, ry, c("yellow", 4))
        cv.px(10, ry, c("white", 6))

    # Top spinning 3-cup anemometer (x=3..20, y=2..9)
    cv.hline(4, 19, 6, c("steel", 4))
    cv.vline(11, 2, 7, c("yellow", 5))
    cv.px(11, 2, c("white", 6))
    # Left cup, center-front cup, right cup
    cv.outline_box(3, 4, 7, 8, c("yellow", 4), c("yellow", 0), hi=c("white", 6))
    cv.px(5, 6, c("kuro", 1))
    cv.outline_box(17, 4, 21, 8, c("yellow", 4), c("yellow", 0), hi=c("yellow", 5))
    cv.px(18, 6, c("kuro", 1))
    cv.rect(10, 4, 14, 7, c("white", 5))

    # Striped Red-and-White Windsock billowing right (x=15..30, y=12..25)
    line(cv, 13, 14, 16, 13, c("steel", 4))
    line(cv, 13, 18, 16, 20, c("steel", 3))
    # Brass mouth hoop
    cv.vline(16, 13, 21, c("yellow", 4))
    cv.px(16, 13, c("white", 6))
    # Tapering 5-band rippling cloth cone
    for x in range(17, 31):
        t = (x - 17) / 13.0
        wave = int(round(math.sin(t * 3.8) * 1.1 + t * 2.2))
        half_h = max(1.5, 4.0 * (1.0 - 0.58 * t))
        yc = 16.8 + wave
        y_top = int(round(yc - half_h))
        y_bot = int(round(yc + half_h))
        band = ((x - 17) // 3) % 2
        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot:
                col = c("red", 0) if band == 0 else c("coolwhite", 1)
            elif y == y_top + 1:
                col = c("red", 5) if band == 0 else c("white", 6)
            elif y >= y_bot - 1:
                col = c("red", 2) if band == 0 else c("coolwhite", 3)
            else:
                col = c("red", 3) if band == 0 else c("white", 5)
            cv.px(x, y, col)
    return cv


# ---------------------------------------------------------------------------
# 7. Levitation Core Monolith (3x4 = 48x64)
# ---------------------------------------------------------------------------
def build_levitation_core_monolith() -> Canvas:
    cv = Canvas(3, 4)  # 48 x 64
    # Stepped carved rune base at bottom
    marble_plinth_34(cv, 5, 51, 43, 61, top_h=4, gold_trim=True)
    marble_plinth_34(cv, 9, 44, 39, 53, top_h=5, gold_trim=False)
    # Glowing cyan runes on top platform & front runes
    for rx in (13, 18, 29, 34):
        cv.px(rx, 46, c("teal", 5))
        cv.px(rx, 47, c("teal", 3))
    for rx in (14, 24, 33):
        cv.vline(rx, 55, 59, c("teal", 4))
        cv.px(rx, 55, c("white", 6))
    # Hover shadow of floating crystal on pedestal top
    cv.rect(19, 46, 29, 48, c("coolwhite", 1))

    # --- Back halves of twin golden gyro rings (behind crystal) ---
    for s in range(60):
        ang = math.pi * (1.0 + s / 60.0)  # upper/back half
        # Ring 1: tilted +25 deg
        dx1 = 18.0 * math.cos(ang)
        dy1 = 6.5 * math.sin(ang)
        x1 = int(round(24 + dx1 * 0.90 - dy1 * 0.42))
        y1 = int(round(24 + dx1 * 0.42 + dy1 * 0.90))
        cv.px(x1, y1, c("yellow", 2))
        cv.px(x1, y1 + 1, c("yellow", 0))
        # Ring 2: tilted -25 deg
        x2 = int(round(24 + dx1 * 0.90 + dy1 * 0.42))
        y2 = int(round(24 - dx1 * 0.42 + dy1 * 0.90))
        cv.px(x2, y2, c("orange", 2))

    # --- Levitating Faceted Cyan Crystal Monolith (x=15..33, y=5..40) ---
    # 4 crisp geometric facets meeting at ridge (x=23, y=5..40) & waist (y=22)
    top_pt = (24, 5)
    bot_pt = (24, 40)
    mid_pt = (23, 22)
    l_up = (16, 15)
    l_lo = (16, 30)
    r_up = (32, 15)
    r_lo = (32, 30)

    # Upper-left sunlit facet
    poly_fill(cv, [top_pt, mid_pt, l_up], c("teal", 5))
    # Upper-right sky facet
    poly_fill(cv, [top_pt, r_up, mid_pt], c("teal", 4))
    # Mid-left bright facet
    poly_fill(cv, [l_up, mid_pt, l_lo], c("glass", 6))
    # Mid-right deep cyan facet
    poly_fill(cv, [mid_pt, r_up, r_lo], c("teal", 3))
    # Lower-left taper
    poly_fill(cv, [l_lo, mid_pt, bot_pt], c("teal", 4))
    # Lower-right shadow taper
    poly_fill(cv, [mid_pt, r_lo, bot_pt], c("glass", 3))

    # Razor-sharp internal facet ridge highlights & dark crystal outline
    line(cv, 24, 5, 16, 15, c("teal", 0))
    line(cv, 24, 5, 32, 15, c("teal", 0))
    line(cv, 16, 15, 16, 30, c("teal", 1))
    line(cv, 32, 15, 32, 30, c("glass", 1))
    line(cv, 16, 30, 24, 40, c("teal", 1))
    line(cv, 32, 30, 24, 40, c("glass", 1))
    # Specular white ridge gleams
    line(cv, 24, 6, 23, 22, c("white", 6))
    line(cv, 17, 15, 23, 22, c("white", 6))
    cv.px(20, 12, c("white", 6))
    cv.px(21, 13, c("white", 6))

    # --- Front halves of twin golden gyro rings (in front of crystal!) ---
    for s in range(61):
        ang = math.pi * (s / 60.0)  # lower/front half
        dx1 = 18.0 * math.cos(ang)
        dy1 = 6.5 * math.sin(ang)
        # Ring 1 front
        x1 = int(round(24 + dx1 * 0.90 - dy1 * 0.42))
        y1 = int(round(24 + dx1 * 0.42 + dy1 * 0.90))
        cv.px(x1, y1 - 1, c("yellow", 0))
        cv.px(x1, y1, c("yellow", 5 if x1 < 25 else 4))
        cv.px(x1, y1 + 1, c("orange", 2))
        # Ring 2 front
        x2 = int(round(24 + dx1 * 0.90 + dy1 * 0.42))
        y2 = int(round(24 - dx1 * 0.42 + dy1 * 0.90))
        cv.px(x2, y2, c("yellow", 4 if x2 < 26 else 3))
        cv.px(x2, y2 + 1, c("yellow", 0))

    # Cardinal gyro gem rivets & floating spark motes
    for gx, gy in ((7, 17), (41, 31), (9, 31), (39, 17)):
        cv.rect(gx - 1, gy - 1, gx + 2, gy + 2, c("yellow", 5))
        cv.px(gx, gy, c("teal", 5))
    for mx, my in ((11, 10), (37, 9), (10, 38), (38, 37), (24, 2)):
        cv.px(mx, my, c("teal", 5))
        cv.px(mx, my - 1, c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 8. Golden Suntree (4x5 = 64x80)
# ---------------------------------------------------------------------------
def _draw_leaf_cluster(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    cols: list[RGBA],
    seed: int,
) -> None:
    """Organic multi-pocket leaf dome (0=outline, 1=deep, 2=mid-dark, 3=mid, 4=bright, 5=spec)."""
    # Jagged scalloped silhouette instead of smooth geometric ellipse
    for y in range(cy - ry - 2, cy + ry + 3):
        for x in range(cx - rx - 2, cx + rx + 3):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            ang_wobble = 0.11 * math.sin((x * 0.7 + seed) * 1.3) + 0.09 * math.cos((y * 0.8 - seed) * 1.5)
            r2 = dx * dx + dy * dy + ang_wobble
            if r2 > 1.02:
                continue
            if r2 > 0.82:
                cv.px(x, y, cols[0] if dy > 0.15 else cols[1])
                continue
            lit = -dx * 0.42 - dy * 0.68
            # 2-3px clustered leaf pockets
            pocket = ((x // 2) * 5 + (y // 2) * 7 + seed) % 5
            if lit > 0.35:
                ci = 5 if pocket in (0, 1) else 4
            elif lit > 0.02:
                ci = 4 if pocket in (0, 2) else 3
            elif lit > -0.32:
                ci = 3 if pocket in (1, 3) else 2
            else:
                ci = 2 if pocket == 0 else 1
            cv.px(x, y, cols[ci])


def build_golden_suntree() -> Canvas:
    cv = Canvas(4, 5)  # 64 x 80
    # Jagged 2-tone ground shadow modeled on mc-c-city-tree-keyaki
    shadow_oval(cv, 33, 73, 21, 4.5, c("asphalt", 0))
    shadow_oval(cv, 33, 73, 14, 2.8, c("kuro", 0))

    # Pale Silver-White Trunk & Flaring Roots (x=22..41, y=42..75)
    trunk = [(28, 42), (36, 42), (37, 64), (42, 73), (36, 74), (32, 72), (27, 74), (22, 73), (27, 64)]
    poly_fill(cv, trunk, c("cream", 5))
    # Bark shading (left sunlit cream[6], mid cream[4], right stone[3..2])
    for y in range(42, 75):
        for x in range(21, 43):
            if cv.get(x, y)[3] == 0 or cv.get(x, y) in (c("asphalt", 0), c("kuro", 0)):
                continue
            if x <= 28:
                cv.px(x, y, c("cream", 6 if x == 28 else 5))
            elif x <= 32:
                cv.px(x, y, c("cream", 4 if (y % 5 != 0) else 3))
            elif x <= 35:
                cv.px(x, y, c("stone", 4))
            else:
                cv.px(x, y, c("stone", 2))
    # Bark knot & root outlines
    cv.rect(31, 56, 33, 59, c("stone", 2))
    poly_outline(cv, trunk, c("stone", 0))
    # Upper limbs spreading into canopy
    line(cv, 29, 44, 18, 33, c("cream", 5))
    line(cv, 30, 44, 19, 33, c("stone", 2))
    line(cv, 35, 44, 46, 34, c("stone", 3))

    # Golden-Amber Canopy Palette (deep orange/brown crevices -> glowing sunlit yellow/cream)
    sun_cols = [
        c("orange", 0),  # 0 crisp dark amber outline
        c("orange", 2),  # 1 deep bough shadow
        c("orange", 3),  # 2 rich amber mid-shadow
        c("yellow", 3),  # 3 warm gold midtone
        c("yellow", 4),  # 4 bright sun gold
        c("yellow", 5),  # 5 sunlit crown highlight
    ]
    # Back/lower shadow boughs first, then mid & sunlit upper-left crowns
    boughs = [
        (20, 38, 13, 9, 11),
        (44, 39, 13, 9, 23),
        (32, 41, 12, 8, 31),
        (14, 26, 12, 10, 47),
        (48, 25, 13, 10, 59),
        (32, 12, 13, 9, 71),
        (21, 18, 13, 10, 83),
        (41, 19, 12, 9, 97),
        (31, 26, 14, 10, 109),
    ]
    for bx, by, brx, bry, bseed in boughs:
        _draw_leaf_cluster(cv, bx, by, brx, bry, sun_cols, bseed)

    # Extra crisp 2x2 sun-kissed leaf tufts on upper-left crown & deep bough tucks
    for hx, hy in ((26, 6), (29, 7), (15, 13), (18, 15), (10, 22), (24, 21), (37, 13)):
        cv.rect(hx, hy, hx + 2, hy + 2, c("cream", 6))
    for sx, sy in ((26, 36), (37, 35), (46, 34), (19, 33)):
        cv.rect(sx, sy, sx + 3, sy + 2, c("orange", 1))

    # Fallen golden leaves around roots
    for lx, ly, lc in ((15, 73, c("yellow", 4)), (18, 75, c("orange", 4)), (45, 74, c("yellow", 5)), (49, 72, c("straw", 4))):
        cv.px(lx, ly, lc)
        cv.px(lx + 1, ly, c("yellow", 3))
    return cv


# ---------------------------------------------------------------------------
# 9. Azure Cloud Willow (4x4 = 64x64)
# ---------------------------------------------------------------------------
def build_azure_cloud_willow() -> Canvas:
    cv = Canvas(4, 4)  # 64 x 64
    shadow_oval(cv, 32, 58, 20, 3.8, c("asphalt", 0))

    # Graceful White Bark Trunk & Sweeping Limbs (x=23..41, y=31..59)
    trunk = [(29, 32), (35, 32), (36, 51), (41, 58), (35, 59), (32, 57), (28, 59), (23, 58), (28, 50)]
    poly_fill(cv, trunk, c("white", 5))
    for y in range(32, 59):
        for x in range(23, 42):
            if cv.get(x, y)[3] == 0 or cv.get(x, y) == c("asphalt", 0):
                continue
            if x <= 29:
                cv.px(x, y, c("white", 6))
            elif x <= 33:
                cv.px(x, y, c("coolwhite", 4))
            else:
                cv.px(x, y, c("coolwhite", 2))
    poly_outline(cv, trunk, c("navy", 0))
    # Spreading white boughs visible inside willow curtain
    line(cv, 30, 35, 16, 24, c("white", 5))
    line(cv, 34, 35, 47, 25, c("coolwhite", 3))

    # Dreamy Teal-and-Sky-Blue Cloud Leaf Clusters
    willow_cols = [
        c("navy", 0),       # 0 outline
        c("blue", 2),       # 1 deep indigo-blue shadow
        c("teal", 2),       # 2 deep sea-teal
        c("blue", 4),       # 3 sky-blue midtone
        c("teal", 4),       # 4 luminous cyan-teal
        c("coolwhite", 5),  # 5 dreamy cloud-white highlight
    ]
    domes = [
        (15, 22, 11, 8, 13),
        (48, 23, 11, 8, 29),
        (32, 11, 13, 8, 43),
        (21, 16, 12, 8, 61),
        (42, 16, 12, 8, 79),
        (32, 20, 13, 8, 97),
    ]
    for dx, dy, drx, dry, dseed in domes:
        _draw_leaf_cluster(cv, dx, dy, drx, dry, willow_cols, dseed)

    # Cascading weeping willow frond curtains hanging down (y=22..47) with airy gaps!
    fronds = [
        (7, 24, 42, 4), (10, 25, 45, 3), (14, 24, 40, 5), (18, 25, 46, 4),
        (22, 26, 39, 3), (26, 27, 43, 4), (37, 27, 44, 3), (41, 26, 41, 4),
        (45, 25, 47, 3), (49, 25, 43, 4), (53, 24, 45, 2), (56, 25, 40, 3),
    ]
    for fx, fy0, fy1, fhi in fronds:
        for fy in range(fy0, fy1):
            t = (fy - fy0) / max(1, fy1 - fy0)
            col = c("teal", 5 if t < 0.25 else (4 if t < 0.65 else 3)) if fhi >= 4 else c("blue", 4 if t < 0.5 else 3)
            if fy == fy1 - 1:
                col = c("coolwhite", 5) if fhi >= 4 else c("teal", 4)
            cv.px(fx, fy, col)
            if (fy + fx) % 3 != 0:
                cv.px(fx + 1, fy, c("blue", 2 if t > 0.5 else 3))

    # Fallen cyan blossoms at base
    cv.px(16, 58, c("teal", 5))
    cv.px(46, 57, c("coolwhite", 5))
    return cv


# ---------------------------------------------------------------------------
# 10. Starflower Planter (3x2 = 48x32)
# ---------------------------------------------------------------------------
def build_starflower_planter() -> Canvas:
    cv = Canvas(3, 2)  # 48 x 32
    cv.drop_shadow(5, 27, 45, 30, c("asphalt", 0))

    # Curbed 3/4 White Marble Planter Box (x=3..44, y=9..28)
    bdr = c("coolwhite", 0)
    # Outer top marble curb wall (y=9..20)
    cv.outline_box(3, 9, 45, 21, c("white", 5), bdr, hi=c("white", 6))
    # Rich dark soil & lush leaf bed inside curb (x=6..42, y=11..19)
    cv.rect(6, 11, 42, 19, c("soil", 1))
    # Clustered foliage leaves mounding slightly over top curb
    for lx in range(6, 41, 4):
        cv.ellipse_fill(lx + 2, 14, 3.2, 2.8, c("foliage", 2))
        cv.ellipse_fill(lx + 1, 13, 2.5, 2.2, c("foliage", 4 if (lx % 8 == 6) else 3))
        cv.px(lx + 1, 12, c("foliage", 5))

    # Glowing 5-point yellow & pink star blossoms!
    blossoms = [
        (10, 12, "yellow"), (16, 16, "pink"), (22, 11, "yellow"),
        (27, 15, "pink"), (33, 12, "yellow"), (38, 15, "pink"),
        (13, 15, "yellow"), (24, 16, "yellow"), (35, 16, "yellow"),
    ]
    for bx, by, bramp in blossoms:
        pcol = c(bramp, 4)
        hcol = c(bramp, 5)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.px(bx + dx, by + dy, hcol if (dx <= 0 and dy <= 0) else pcol)
        cv.px(bx, by, c("white", 6) if bramp == "yellow" else c("yellow", 5))

    # Front marble curb wall (y=20..28) with carved relief panels & gold accents
    cv.rect(4, 20, 44, 27, c("white", 4))
    cv.hline(4, 44, 20, c("white", 6))
    cv.hline(4, 44, 21, c("coolwhite", 2))
    for px0 in (7, 19, 31):
        cv.outline_box(px0, 22, px0 + 10, 26, c("white", 3), c("coolwhite", 2))
        cv.px(px0 + 4, 23, c("yellow", 4))
        cv.px(px0 + 5, 23, c("yellow", 5))
    cv.hline(3, 45, 27, bdr)
    cv.vline(3, 10, 28, bdr)
    cv.vline(44, 10, 28, bdr)
    return cv


# ---------------------------------------------------------------------------
# 11. Floating Cairn Rocks (3x3 = 48x48)
# ---------------------------------------------------------------------------
def _draw_hover_stone(cv: Canvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Single hovering mossy boulder with flat 3/4 moss cap and glowing teal crystal underside."""
    # Glowing cyan crystal spikes jutting from underside first
    cryst = [(cx - rx // 2, cy + ry - 2), (cx + rx // 2, cy + ry - 2), (cx + 1, cy + ry + 6), (cx - 2, cy + ry + 4)]
    poly_fill(cv, cryst, c("teal", 4))
    line(cv, cx - 1, cy + ry - 1, cx, cy + ry + 5, c("white", 6))
    poly_outline(cv, cryst, c("teal", 0))

    # Faceted stone body
    rock = [
        (cx - rx, cy),
        (cx - rx + 2, cy - ry + 2),
        (cx + rx - 2, cy - ry + 2),
        (cx + rx, cy),
        (cx + rx - 3, cy + ry - 1),
        (cx - rx + 3, cy + ry - 1),
    ]
    poly_fill(cv, rock, c("stone", 3))
    # Left sunlit crag facet vs right shadow facet
    poly_fill(cv, [(cx - rx + 1, cy), (cx, cy - 1), (cx - 1, cy + ry - 2), (cx - rx + 3, cy + ry - 2)], c("stone", 5))
    poly_fill(cv, [(cx, cy), (cx + rx - 1, cy), (cx + rx - 3, cy + ry - 2), (cx, cy + ry - 2)], c("stone", 2))
    poly_outline(cv, rock, c("stone", 0))

    # Lush 3/4 mossy cap on top surface
    cv.ellipse_fill(cx, cy - ry + 3, rx - 1.5, max(2.2, ry * 0.48), c("moss", 2))
    cv.ellipse_fill(cx - 1, cy - ry + 2, rx - 2.5, max(1.8, ry * 0.38), c("moss", 4))
    cv.hline(cx - rx // 2, cx + 1, cy - ry + 2, c("moss", 5))


def build_floating_cairn_rocks() -> Canvas:
    cv = Canvas(3, 3)  # 48 x 48
    # 3 distinct ground hover shadows below floating stones!
    shadow_oval(cv, 24, 43, 10, 2.5, c("asphalt", 0))
    cv.hline(21, 27, 43, c("teal", 1))
    shadow_oval(cv, 9, 41, 5, 1.8, c("asphalt", 0))
    shadow_oval(cv, 39, 42, 5.5, 1.8, c("asphalt", 0))

    # Left smaller hovering stone
    _draw_hover_stone(cv, 9, 24, 6, 6)
    # Right mid-height hovering stone
    _draw_hover_stone(cv, 39, 20, 6, 6)
    # Central hero floating cairn boulder (stacked cairn top pebble + tiny flower!)
    _draw_hover_stone(cv, 24, 16, 10, 9)
    # Small balanced cairn stone on top of central boulder
    cv.outline_box(21, 4, 27, 8, c("stone", 5), c("stone", 1), hi=c("white", 6))
    cv.px(28, 8, c("yellow", 5))
    # Floating crystal motes
    cv.px(16, 33, c("teal", 5))
    cv.px(32, 31, c("teal", 5))
    return cv


# ---------------------------------------------------------------------------
# 12. Winged Fountain (4x4 = 64x64)
# ---------------------------------------------------------------------------
def build_winged_fountain() -> Canvas:
    cv = Canvas(4, 4)  # 64 x 64
    shadow_oval(cv, 33, 57, 27, 5.5, c("asphalt", 0))

    # --- Circular 3/4 White Marble Outer Basin (cx=32, cy=44, rx=26, ry=11) ---
    # Vertical cylindrical fluted marble rim (y=44..56)
    for y in range(44, 57):
        dy = (y - 44) / 12.0
        half_w = int(round(26.0 * math.sqrt(max(0.0, 1.0 - (dy * 0.45) ** 2))))
        for x in range(32 - half_w, 32 + half_w + 1):
            if x in (32 - half_w, 32 + half_w) or y == 56:
                cv.px(x, y, c("coolwhite", 0))
            elif y == 55:
                cv.px(x, y, c("coolwhite", 1))
            elif y == 49:
                cv.px(x, y, c("yellow", 4 if x < 34 else 3))
            else:
                flute = ((x - 32) % 4 == 0)
                base_i = 5 if x < 24 else (4 if x < 38 else 2)
                cv.px(x, y, c("coolwhite", 2) if flute else c("white", base_i))

    # Wide 3/4 elliptical marble basin coping & sparkling cyan water!
    cv.ellipse_fill(32, 43, 26, 10.5, c("coolwhite", 0))
    cv.ellipse_fill(32, 43, 25, 9.5, c("white", 5))
    cv.ellipse_fill(31, 42, 23.5, 8.5, c("white", 6))
    # Sparkling teal/glass water pool inside rim
    cv.ellipse_fill(32, 43, 21.5, 7.5, c("teal", 3))
    cv.ellipse_fill(31, 43, 18.0, 6.0, c("teal", 4))
    ellipse_ring(cv, 32, 43, 14.5, 4.8, c("teal", 5))
    ellipse_ring(cv, 32, 43, 9.5, 3.2, c("white", 6))

    # --- Central Pedestal & Upper Spill-Bowl (y=26..44) ---
    cv.outline_box(28, 30, 36, 44, c("white", 4), c("coolwhite", 0))
    cv.vline(30, 31, 43, c("white", 6))
    # Scalloped upper bowl
    cv.ellipse_fill(32, 28, 11, 4.2, c("coolwhite", 0))
    cv.ellipse_fill(32, 28, 10, 3.3, c("white", 5))
    cv.ellipse_fill(32, 27, 8, 2.2, c("teal", 5))
    # Cascading glowing waterfalls from upper bowl into main pool!
    for wx in (24, 28, 35, 39):
        for wy in range(29, 43):
            cv.px(wx, wy, c("white", 6) if (wy + wx) % 3 == 0 else c("teal", 5))
            cv.px(wx + 1, wy, c("glass", 5))
        cv.rect(wx - 1, 42, wx + 3, 44, c("white", 6))

    # --- Winged Valkyrie/Angel Statue on Top (x=15..49, y=3..27) ---
    # Left & Right spread feathered marble-and-gold wings
    l_wing = [(29, 17), (24, 8), (15, 5), (17, 13), (21, 18), (27, 20)]
    r_wing = [(35, 17), (40, 8), (49, 5), (47, 13), (43, 18), (37, 20)]
    poly_fill(cv, l_wing, c("white", 6))
    poly_fill(cv, r_wing, c("white", 4))
    line(cv, 16, 6, 24, 9, c("yellow", 5))
    line(cv, 48, 6, 40, 9, c("yellow", 4))
    poly_outline(cv, l_wing, c("coolwhite", 1))
    poly_outline(cv, r_wing, c("coolwhite", 0))

    # Central statue body, golden halo & pouring amphora urn
    cv.outline_box(29, 11, 35, 26, c("white", 5), c("coolwhite", 0), hi=c("white", 6))
    cv.rect(30, 6, 34, 11, c("white", 6))
    cv.hline(29, 35, 4, c("yellow", 5))  # golden halo
    # Golden amphora held forward pouring glowing cyan stream
    cv.rect(31, 16, 35, 20, c("yellow", 4))
    cv.px(32, 16, c("white", 6))
    cv.vline(32, 20, 28, c("white", 6))
    cv.vline(33, 20, 28, c("teal", 5))
    return cv


# ---------------------------------------------------------------------------
# 13. Celestial Sundial (3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_celestial_sundial() -> Canvas:
    cv = Canvas(3, 3)  # 48 x 48
    shadow_oval(cv, 25, 42, 19, 3.8, c("asphalt", 0))

    # Stepped octagonal white marble base (y=28..43)
    marble_plinth_34(cv, 6, 34, 42, 43, top_h=3, gold_trim=True)
    marble_plinth_34(cv, 9, 26, 39, 36, top_h=3, gold_trim=False)

    # Circular/Octagonal 3/4 Mosaic Dial Table (cx=24, cy=23, rx=17, ry=8.5)
    cv.ellipse_fill(24, 24, 17.5, 8.8, c("coolwhite", 0))
    cv.ellipse_fill(24, 23, 16.5, 8.0, c("white", 5))
    # Azure & white celestial star mosaic inside dial
    cv.ellipse_fill(24, 23, 13.5, 6.4, c("blue", 3))
    cv.ellipse_fill(24, 23, 9.5, 4.5, c("blue", 4))
    # 8-point white star rays on mosaic
    cv.hline(12, 36, 23, c("white", 5))
    cv.vline(24, 17, 29, c("white", 5))
    line(cv, 15, 19, 33, 27, c("coolwhite", 4))
    line(cv, 15, 27, 33, 19, c("coolwhite", 4))
    # 12 golden hour ticks around outer ring
    for s in range(12):
        ang = 2.0 * math.pi * s / 12.0
        tx = int(round(24 + 14.8 * math.cos(ang)))
        ty = int(round(23 + 6.9 * math.sin(ang)))
        cv.px(tx, ty, c("yellow", 5 if ty < 23 else 4))

    # Crisp dark cast shadow of gnomon across dial plate!
    line(cv, 24, 23, 35, 20, c("blue", 0))
    line(cv, 24, 22, 34, 19, c("blue", 1))

    # Angled Golden Gnomon Fin rising toward upper-right (x=18..33, y=4..24)
    gnomon = [(19, 24), (27, 24), (33, 5), (30, 5)]
    poly_fill(cv, gnomon, c("yellow", 4))
    line(cv, 19, 23, 30, 5, c("yellow", 5))
    line(cv, 20, 23, 31, 6, c("white", 6))
    line(cv, 27, 24, 33, 5, c("orange", 2))
    poly_outline(cv, gnomon, c("yellow", 0))
    # Pierced sun-ring aperture near gnomon apex
    cv.rect(26, 12, 29, 15, c("blue", 4))
    ellipse_ring(cv, 27.5, 13.5, 2.2, 2.2, c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 14. Plaza Sky Telescope (2x2 = 32x32)
# ---------------------------------------------------------------------------
def build_plaza_sky_telescope() -> Canvas:
    cv = Canvas(2, 2)  # 32 x 32
    marble_plinth_34(cv, 7, 22, 25, 29, top_h=3, gold_trim=True)
    # Fluted marble pedestal & brass coin box (x=12..20, y=13..23)
    cv.outline_box(12, 13, 20, 23, c("white", 4), c("coolwhite", 0))
    cv.vline(14, 14, 22, c("white", 6))
    cv.outline_box(14, 16, 19, 21, c("yellow", 3), c("yellow", 0), hi=c("yellow", 5))
    cv.px(16, 18, c("kuro", 0))  # coin slot

    # Brass U-yoke swivel mount
    cv.vline(15, 10, 14, c("yellow", 4))
    cv.vline(16, 10, 14, c("orange", 2))
    cv.hline(13, 19, 11, c("yellow", 4))

    # Angled Twin Brass Binocular Telescope Tubes facing upper-right horizon!
    # Far/upper barrel
    far_tube = [(7, 9), (24, 3), (26, 7), (8, 12)]
    poly_fill(cv, far_tube, c("yellow", 3))
    line(cv, 8, 9, 24, 4, c("yellow", 5))
    poly_outline(cv, far_tube, c("yellow", 0))
    # Near/lower main barrel
    near_tube = [(6, 12), (26, 5), (28, 10), (8, 16)]
    poly_fill(cv, near_tube, c("yellow", 4))
    line(cv, 7, 12, 26, 6, c("yellow", 5))
    line(cv, 10, 12, 22, 8, c("white", 6))
    line(cv, 8, 15, 27, 9, c("orange", 2))
    poly_outline(cv, near_tube, c("yellow", 0))

    # Gleaming cyan glass objective lenses at right end (x=25..28, y=4..10)
    cv.rect(25, 6, 28, 10, c("glass", 5))
    cv.px(26, 6, c("white", 6))
    cv.px(26, 7, c("teal", 5))
    cv.px(24, 4, c("glass", 6))

    # Twin black eyepiece cups & focus knob at left end
    cv.rect(4, 10, 7, 15, c("kuro", 2))
    cv.px(5, 10, c("steel", 5))
    cv.px(5, 13, c("steel", 5))
    cv.rect(15, 11, 18, 13, c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 15. Aether Streetlamp (1x3 = 16x48)
# ---------------------------------------------------------------------------
def build_aether_streetlamp() -> Canvas:
    cv = Canvas(1, 3)  # 16 x 48
    marble_plinth_34(cv, 3, 38, 13, 46, top_h=3, gold_trim=True)

    # Slender white-and-brass fluted post (x=6..9, y=14..39)
    for y in range(14, 39):
        if y in (15, 24, 33, 37):
            cv.hline(5, 11, y, c("yellow", 4))
            cv.px(6, y, c("yellow", 5))
            cv.px(10, y, c("yellow", 1))
        else:
            cv.px(6, y, c("coolwhite", 1))
            cv.px(7, y, c("white", 6))
            cv.px(8, y, c("white", 4))
            cv.px(9, y, c("coolwhite", 2))

    # Golden winged cradle & top spire around glowing cyan orb (y=2..15)
    cv.hline(4, 12, 13, c("yellow", 4))
    cv.vline(3, 8, 13, c("yellow", 4))
    cv.vline(12, 8, 13, c("yellow", 3))
    cv.px(2, 9, c("yellow", 5))
    cv.px(13, 9, c("yellow", 4))

    # Glowing Cyan Aether Orb (cx=7.5, cy=8.5, r=4)
    cv.ellipse_fill(7.5, 8.5, 4.2, 4.2, c("teal", 2))
    cv.ellipse_fill(7.5, 8.5, 3.4, 3.4, c("teal", 4))
    cv.ellipse_fill(7.0, 8.0, 2.3, 2.3, c("teal", 5))
    cv.rect(6, 6, 8, 8, c("white", 6))

    # Brass crown cap & finial spire
    cv.hline(5, 11, 4, c("yellow", 4))
    cv.hline(6, 10, 3, c("yellow", 5))
    cv.px(7, 2, c("white", 6))
    cv.px(8, 2, c("yellow", 4))
    return cv


# ---------------------------------------------------------------------------
# 16. Cloudwool Cart (3x2 = 48x32)
# ---------------------------------------------------------------------------
def build_cloudwool_cart() -> Canvas:
    cv = Canvas(3, 2)  # 48 x 32
    shadow_oval(cv, 26, 28, 19, 2.5, c("asphalt", 0))

    # Far wheel peeking behind cart bed
    cv.ellipse_fill(22, 22, 4, 4, c("wood", 1))

    # Piled Fluffy White Cloud-Cotton Bales (4 puffy cloud bundles bound with twine!)
    bales = [
        (18, 12, 8, 5),
        (33, 12, 8, 5),
        (25, 7, 9, 5),
        (26, 13, 8, 5),
    ]
    for bx, by, brx, bry in bales:
        # Puffy multi-lobe cloud silhouette
        cv.ellipse_fill(bx, by + 1, brx, bry, c("coolwhite", 1))
        cv.ellipse_fill(bx - 3, by, brx * 0.65, bry * 0.85, c("white", 5))
        cv.ellipse_fill(bx + 3, by, brx * 0.65, bry * 0.85, c("coolwhite", 4))
        cv.ellipse_fill(bx, by - 1, brx * 0.75, bry * 0.85, c("white", 6))
        # Straw twine cord cinching each bale
        cv.vline(bx, by - bry + 1, by + bry, c("straw", 3))
        cv.px(bx, by - bry + 2, c("yellow", 4))

    # Wooden Handcart handles & front rest leg (left x=2..12, y=16..28)
    line(cv, 2, 16, 12, 18, c("cedar", 5))
    line(cv, 2, 17, 12, 19, c("wood", 2))
    cv.vline(10, 20, 28, c("wood", 3))
    cv.vline(11, 20, 28, c("wood", 1))

    # 3/4 Slatted Cedar Handcart Bed (x=9..44, y=15..23)
    cv.outline_box(9, 15, 44, 23, c("cedar", 4), c("wood", 0), hi=c("cedar", 6), sh=c("wood", 2))
    cv.hline(10, 43, 18, c("wood", 2))
    for sx in range(14, 42, 6):
        cv.vline(sx, 16, 22, c("wood", 2))
        cv.px(sx, 16, c("yellow", 4))

    # Foreground spoked wooden wheel with iron rim (cx=28, cy=24, r=5)
    cv.ellipse_fill(28, 24, 5.3, 5.3, c("steel", 1))
    cv.ellipse_fill(28, 24, 4.3, 4.3, c("cedar", 4))
    cv.ellipse_fill(28, 24, 2.8, 2.8, c("wood", 1))
    cv.hline(24, 33, 24, c("cedar", 5))
    cv.vline(28, 20, 29, c("cedar", 5))
    cv.rect(27, 23, 30, 26, c("yellow", 4))
    cv.px(28, 24, c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 17. Skyfruit Stall (4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_skyfruit_stall() -> Canvas:
    cv = Canvas(4, 3)  # 64 x 48
    cv.drop_shadow(5, 42, 60, 46, c("asphalt", 0))

    # Wooden back & front corner posts (y=16..42)
    for px0 in (6, 55):
        cv.rect(px0, 16, px0 + 3, 42, c("cedar", 3))
        cv.vline(px0, 16, 42, c("wood", 1))
        cv.vline(px0 + 1, 16, 42, c("cedar", 5))

    # --- 3/4 Sloped Striped Blue-and-White Awning (x=3..61, y=3..20) ---
    for y in range(4, 16):
        t = (y - 4) / 11.0
        x_left = int(round(6 - t * 3))
        x_right = int(round(58 + t * 3))
        for x in range(x_left, x_right):
            stripe = ((x - x_left) // 6) % 2
            if y == 4:
                col = c("yellow", 4)
            elif stripe == 0:
                col = c("blue", 5 if t < 0.3 else (4 if t < 0.75 else 3))
            else:
                col = c("white", 6 if t < 0.35 else (5 if t < 0.8 else 4))
            cv.px(x, y, col)
        cv.px(x_left, y, c("navy", 0))
        cv.px(x_right - 1, y, c("navy", 0))

    # Scalloped awning front valance (y=16..20)
    for x in range(3, 61):
        stripe = ((x - 3) // 6) % 2
        in_tab = ((x - 3) % 6) in (1, 2, 3, 4)
        max_y = 19 if in_tab else 18
        for y in range(16, max_y + 1):
            if y == max_y:
                cv.px(x, y, c("navy", 1))
            else:
                cv.px(x, y, c("blue", 3) if stripe == 0 else c("white", 5))
    # Golden roof finials
    cv.rect(5, 2, 8, 5, c("yellow", 5))
    cv.rect(56, 2, 59, 5, c("yellow", 4))

    # --- 3/4 Market Counter & Skyfruit Baskets (x=5..59, y=22..43) ---
    # Angled 3/4 table top surface (y=22..31)
    cv.outline_box(5, 22, 59, 32, c("cedar", 5), c("wood", 1), hi=c("cedar", 6))

    # 3 Woven Straw Baskets brimming with colorful skyfruits!
    baskets = [
        (8, 22, "yellow", "orange"),   # Golden star-apples
        (24, 22, "teal", "blue"),      # Azure sky-berries
        (40, 22, "pink", "yellow"),    # Blush cloud-peaches & starfruit
    ]
    for bx, by, r_main, r_sec in baskets:
        cv.outline_box(bx, by + 2, bx + 13, by + 9, c("straw", 3), c("wood", 1), hi=c("straw", 5))
        # Heaped fruit clusters mounding out of basket
        for fx in range(bx + 1, bx + 11, 3):
            for fy in (by, by + 2, by + 4):
                cv.rect(fx, fy, fx + 3, fy + 3, c(r_main, 4 if (fx + fy) % 2 == 0 else 3))
                cv.px(fx, fy, c(r_main, 5))
        cv.px(bx + 5, by + 1, c("white", 6))
        cv.px(bx + 8, by + 3, c(r_sec, 4))

    # Small brass balance scale on right counter corner (x=54..58, y=19..28)
    cv.vline(56, 20, 28, c("yellow", 4))
    cv.hline(54, 59, 21, c("yellow", 5))
    cv.px(54, 23, c("orange", 3))
    cv.px(58, 23, c("orange", 3))

    # Front paneled cedar counter apron (y=31..43) with azure cloth sign
    cv.outline_box(5, 31, 59, 43, c("cedar", 3), c("wood", 0), hi=c("cedar", 5), sh=c("wood", 1))
    for px0 in (8, 43):
        cv.outline_box(px0, 33, px0 + 12, 41, c("cedar", 2), c("wood", 1))
    # Decorative blue-and-gold market banner in center front
    cv.outline_box(22, 32, 41, 41, c("blue", 3), c("yellow", 3), hi=c("blue", 4))
    cv.rect(29, 34, 34, 39, c("yellow", 5))
    cv.px(31, 36, c("teal", 5))
    return cv


# ---------------------------------------------------------------------------
# 18. Windchime Arch (3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_windchime_arch() -> Canvas:
    cv = Canvas(3, 3)  # 48 x 48
    # Twin marble pillar bases
    marble_plinth_34(cv, 3, 35, 13, 45, top_h=3, gold_trim=True)
    marble_plinth_34(cv, 35, 35, 45, 45, top_h=3, gold_trim=True)

    # Twin fluted brass columns (y=13..36)
    brass_column(cv, 6, 13, 36, w=4)
    brass_column(cv, 38, 13, 36, w=4)

    # Curved 3/4 Brass Arch spanning x=6..42, y=4..16
    for s in range(80):
        ang = math.pi * (s / 79.0)
        ax = int(round(24 - 17.0 * math.cos(ang)))
        ay = int(round(15 - 10.0 * math.sin(ang)))
        cv.px(ax, ay - 2, c("yellow", 0))
        cv.px(ax, ay - 1, c("yellow", 5))
        cv.px(ax, ay, c("yellow", 4))
        cv.px(ax, ay + 1, c("orange", 2))
        cv.px(ax, ay + 2, c("yellow", 0))

    # Winged golden crest at arch apex (x=19..29, y=1..6)
    poly_fill(cv, [(18, 4), (24, 1), (30, 4), (24, 6)], c("yellow", 5))
    cv.px(24, 2, c("white", 6))
    cv.px(24, 4, c("teal", 5))

    # 7 Hanging Crystal Chimes at musical V-wave staggered heights!
    chimes = [
        (12, 11, 24, "glass"),
        (16, 8, 28, "teal"),
        (20, 7, 32, "pink"),
        (24, 6, 35, "teal"),
        (28, 7, 32, "pink"),
        (32, 8, 28, "teal"),
        (36, 11, 24, "glass"),
    ]
    for cx, y_attach, y_end, cramp in chimes:
        # Fine golden suspension thread
        cv.vline(cx, y_attach, y_attach + 5, c("yellow", 3))
        # Faceted crystal chime tube
        t0 = y_attach + 5
        t1 = y_end - 4
        for y in range(t0, t1):
            cv.px(cx - 1, y, c(cramp, 5 if y < t0 + 4 else 4))
            cv.px(cx, y, c("white", 6) if y == t0 + 1 else c(cramp, 3))
        cv.px(cx - 1, t0, c("yellow", 4))
        cv.px(cx, t0, c("yellow", 4))
        # Dangling diamond prism wind-catcher at bottom
        cv.vline(cx, t1, t1 + 2, c("yellow", 3))
        cv.px(cx, t1 + 2, c("white", 6))
        cv.hline(cx - 1, cx + 2, t1 + 3, c(cramp, 5))
        cv.px(cx, t1 + 4, c(cramp, 3))
    return cv


# ---------------------------------------------------------------------------
# 19. Griffin Perch Stand (2x3 = 32x48)
# ---------------------------------------------------------------------------
def build_griffin_perch_stand() -> Canvas:
    cv = Canvas(2, 3)  # 32 x 48
    shadow_oval(cv, 16, 43, 13, 3.0, c("asphalt", 0))

    # Heavy stone & oak cross-base (x=4..22, y=36..44)
    marble_plinth_34(cv, 4, 37, 22, 44, top_h=3, gold_trim=False)
    cv.outline_box(9, 34, 17, 39, c("wood", 3), c("wood", 0), hi=c("cedar", 5))

    # Sturdy vertical timber post (x=11..15, y=11..35)
    for y in range(11, 35):
        cv.px(11, y, c("wood", 0))
        cv.px(12, y, c("cedar", 5))
        cv.px(13, y, c("wood", 4))
        cv.px(14, y, c("wood", 2))
        cv.px(15, y, c("wood", 0))
    # Diagonal wooden knee braces under perch
    line(cv, 7, 12, 11, 17, c("wood", 3))
    line(cv, 19, 12, 15, 17, c("wood", 2))

    # T-Shaped Leather-Wrapped Perch Beam (x=2..28, y=5..12)
    cv.outline_box(4, 6, 26, 12, c("cha", 4), c("cha", 0))
    for x in range(5, 25):
        # Cross-stitched leather wrap texture
        cv.px(x, 7, c("cha", 6 if (x % 3 != 0) else 5))
        cv.px(x, 8, c("cha", 5 if (x % 2 == 0) else 3))
        cv.px(x, 9, c("cha", 3 if (x % 3 != 1) else 5))
        cv.px(x, 10, c("cha", 2))
    # Gilded brass end-caps on perch
    cv.outline_box(2, 5, 5, 13, c("yellow", 4), c("yellow", 0), hi=c("white", 6))
    cv.outline_box(25, 5, 28, 13, c("yellow", 4), c("yellow", 0), hi=c("yellow", 5))
    # Hanging brass tether ring
    ellipse_ring(cv, 8, 14, 2, 2, c("yellow", 4))

    # Wooden & iron water bucket at right base (x=18..29, y=31..43)
    cv.outline_box(19, 33, 29, 43, c("cedar", 3), c("wood", 0))
    cv.vline(21, 34, 42, c("cedar", 5))
    cv.hline(19, 29, 36, c("steel", 4))
    cv.hline(19, 29, 40, c("steel", 3))
    # Shimmering 3/4 water surface inside bucket top
    cv.ellipse_fill(24, 33, 4.5, 1.8, c("steel", 4))
    cv.ellipse_fill(24, 33, 3.5, 1.2, c("teal", 4))
    cv.px(23, 33, c("white", 6))

    # 3 shed white-and-gold griffin feathers on left ground!
    line(cv, 3, 41, 7, 43, c("white", 6))
    cv.px(3, 41, c("yellow", 4))
    line(cv, 6, 44, 10, 45, c("white", 5))
    cv.px(10, 45, c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 20. Rune Teleport Pad (3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_rune_teleport_pad() -> Canvas:
    cv = Canvas(3, 3)  # 48 x 48
    shadow_oval(cv, 25, 27, 21, 15.5, c("asphalt", 0))

    # Raised 3/4 Circular White Marble Disc Dais (cx=24, cy=23, rx=20, ry=14.5)
    # Front stone step thickness (y=24..41)
    for dy in range(5, 0, -1):
        col = c("coolwhite", 0) if dy == 5 else (c("coolwhite", 2) if dy >= 3 else c("white", 3))
        cv.ellipse_fill(24, 22 + dy, 20.5, 14.2, col)
    # Glowing cyan stone slots along front rim
    for rx in (11, 18, 24, 30, 37):
        ry = int(round(25 + 13.5 * math.sqrt(max(0.0, 1.0 - ((rx - 24) / 20.0) ** 2))))
        cv.rect(rx - 1, ry - 2, rx + 1, ry, c("teal", 5))

    # Flat 3/4 Marble Top Disc Surface
    cv.ellipse_fill(24, 22, 20.5, 14.2, c("coolwhite", 0))
    cv.ellipse_fill(24, 22, 19.5, 13.2, c("white", 5))
    cv.ellipse_fill(23, 21, 17.5, 11.8, c("white", 6))

    # Inlaid Glowing Cyan & Azure Arcane Star-Circle!
    ellipse_ring(cv, 24, 22, 15.5, 10.5, c("blue", 3), thick=1.5)
    ellipse_ring(cv, 24, 22, 14.2, 9.5, c("teal", 5))
    ellipse_ring(cv, 24, 22, 9.0, 6.0, c("blue", 4))

    # 8-point geometric arcane star projected onto 3/4 ellipse
    pts_a = []
    pts_b = []
    for k in range(4):
        a1 = 2.0 * math.pi * k / 4.0
        a2 = a1 + math.pi / 4.0
        pts_a.append((int(round(24 + 14.0 * math.cos(a1))), int(round(22 + 9.4 * math.sin(a1)))))
        pts_b.append((int(round(24 + 14.0 * math.cos(a2))), int(round(22 + 9.4 * math.sin(a2)))))
    poly_outline(cv, pts_a, c("teal", 4))
    poly_outline(cv, pts_b, c("teal", 5))

    # Cardinal golden rune nodes on outer circle
    for nx, ny in pts_a:
        cv.rect(nx - 1, ny - 1, nx + 2, ny + 2, c("yellow", 4))
        cv.px(nx, ny, c("yellow", 5))

    # Luminous central warp core + rising motes
    cv.ellipse_fill(24, 22, 5.2, 3.6, c("teal", 4))
    cv.ellipse_fill(24, 22, 3.2, 2.2, c("teal", 5))
    cv.rect(23, 21, 26, 23, c("white", 6))
    for mx, my in ((15, 12), (33, 11), (19, 7), (29, 9)):
        cv.px(mx, my, c("teal", 5))
        cv.px(mx, my - 1, c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 21. Wind-Organ Pipes (3x4 = 48x64)
# ---------------------------------------------------------------------------
def build_wind_organ_pipes() -> Canvas:
    cv = Canvas(3, 4)  # 48 x 64
    # Carved 3/4 White Marble Wind-Chest Base (x=4..44, y=41..60)
    marble_plinth_34(cv, 4, 52, 44, 61, top_h=3, gold_trim=True)
    marble_plinth_34(cv, 6, 41, 42, 54, top_h=5, gold_trim=True)
    # Azure & brass acoustic wind louvers on front soundbox
    for lx in (10, 21, 32):
        cv.outline_box(lx, 47, lx + 7, 52, c("blue", 3), c("yellow", 3))
        cv.hline(lx + 1, lx + 6, 49, c("teal", 5))

    # 7 Graduated Golden Brass Aeolian Organ Pipes catching sky breeze!
    pipes = [
        (8, 20),
        (13, 14),
        (18, 8),
        (23, 3),
        (28, 8),
        (33, 14),
        (38, 20),
    ]
    for px0, y_top in pipes:
        # Conical pipe foot resting in marble rack
        cv.rect(px0 + 1, 41, px0 + 3, 44, c("orange", 2))
        # Cylindrical golden pipe body
        brass_column(cv, px0, y_top + 2, 42, w=4)
        # Flared wind-scoop crown at top of each pipe
        cv.hline(px0 - 1, px0 + 5, y_top + 1, c("yellow", 5))
        cv.hline(px0, px0 + 4, y_top, c("white", 6))
        cv.px(px0 + 4, y_top + 1, c("orange", 2))
        # Dark rectangular labium whistle mouth near base (y=35..38)
        cv.rect(px0 + 1, 35, px0 + 3, 38, c("kuro", 1))
        cv.hline(px0 + 1, px0 + 3, 38, c("yellow", 5))

    # Twin horizontal ornate brass cross-braces binding the pipe rank
    for by in (25, 32):
        cv.hline(7, 43, by, c("yellow", 4))
        cv.hline(7, 43, by + 1, c("orange", 2))
        cv.px(24, by, c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 22. Sky-Anchor Monument (3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_sky_anchor_monument() -> Canvas:
    cv = Canvas(3, 3)  # 48 x 48
    # Stepped rugged stone & marble plinth (x=5..43, y=30..45)
    marble_plinth_34(cv, 5, 31, 43, 45, top_h=5, gold_trim=False)
    # Brass commemorative plaque on front face
    cv.outline_box(18, 38, 30, 43, c("yellow", 4), c("yellow", 0), hi=c("yellow", 5))
    cv.hline(20, 28, 40, c("orange", 2))

    # Massive Steel-and-Brass Skyship Anchor (x=8..40, y=3..35)
    # Top golden shackle ring
    ellipse_ring(cv, 24, 5, 3.2, 2.8, c("yellow", 4), thick=1.5)
    cv.px(23, 3, c("white", 6))

    # Brass horizontal anchor stock crossbar (x=12..36, y=9..13)
    cv.outline_box(12, 9, 36, 13, c("yellow", 4), c("yellow", 0), hi=c("yellow", 5), sh=c("orange", 2))
    cv.rect(10, 8, 13, 14, c("yellow", 5))
    cv.rect(35, 8, 38, 14, c("yellow", 3))

    # Heavy forged steel central shank (x=21..27, y=7..33)
    cv.outline_box(21, 7, 27, 34, c("steel", 4), c("kuro", 0))
    cv.vline(22, 8, 33, c("steel", 6))
    cv.vline(25, 8, 33, c("steel", 2))

    # Sweeping crescent steel anchor arms & brass-tipped flukes (x=7..41, y=18..34)
    fluke_arch = [
        (8, 19), (13, 21), (16, 27), (21, 30), (27, 30),
        (32, 27), (35, 21), (40, 19), (38, 28), (31, 34), (17, 34), (10, 28),
    ]
    poly_fill(cv, fluke_arch, c("steel", 4))
    line(cv, 10, 21, 18, 31, c("steel", 6))
    line(cv, 38, 21, 30, 31, c("steel", 5))
    poly_outline(cv, fluke_arch, c("kuro", 0))
    # Gilded brass fluke tips & central crown medallion
    poly_fill(cv, [(7, 17), (14, 20), (10, 24)], c("yellow", 5))
    poly_fill(cv, [(41, 17), (34, 20), (38, 24)], c("yellow", 4))
    cv.outline_box(21, 29, 27, 35, c("yellow", 4), c("yellow", 0), hi=c("white", 6))

    # Heavy iron chain links draped from top ring down across right side of plinth!
    chain_pts = [(26, 7), (29, 12), (31, 18), (33, 24), (35, 31), (37, 37), (39, 42)]
    for cx, cy in chain_pts:
        cv.outline_box(cx - 1, cy - 1, cx + 3, cy + 3, c("steel", 5), c("kuro", 0))
        cv.px(cx, cy, c("steel", 2))
    return cv


# ---------------------------------------------------------------------------
# 23. Barometer Obelisk (2x4 = 32x64)
# ---------------------------------------------------------------------------
def build_barometer_obelisk() -> Canvas:
    cv = Canvas(2, 4)  # 32 x 64
    marble_plinth_34(cv, 4, 49, 28, 60, top_h=4, gold_trim=True)

    # Lightning finial rod at top (y=1..8)
    cv.vline(15, 2, 9, c("yellow", 5))
    cv.vline(16, 3, 9, c("orange", 2))
    cv.px(15, 1, c("white", 6))
    cv.px(14, 3, c("teal", 5))
    cv.px(17, 3, c("teal", 5))

    # Golden pyramidion cap (y=8..15)
    cap = [(15, 8), (16, 8), (23, 15), (9, 15)]
    poly_fill(cv, cap, c("yellow", 4))
    poly_fill(cv, [(15, 8), (16, 15), (9, 15)], c("yellow", 5))
    poly_outline(cv, cap, c("yellow", 0))

    # Tapered 3/4 White Marble Obelisk Shaft (x=7..25, y=15..51)
    shaft = [(9, 15), (23, 15), (25, 50), (7, 50)]
    poly_fill(cv, shaft, c("white", 5))
    # Right shaded 3/4 side bevel (x=20..25)
    poly_fill(cv, [(20, 15), (23, 15), (25, 50), (21, 50)], c("coolwhite", 2))
    line(cv, 10, 16, 8, 49, c("white", 6))
    poly_outline(cv, shaft, c("coolwhite", 0))

    # Recessed Glass Aether/Mercury Pressure Column (x=13..18, y=17..35)
    cv.outline_box(13, 17, 19, 35, c("glass", 2), c("yellow", 2))
    # Upper vacuum glass & lower glowing cyan column
    cv.rect(14, 18, 18, 22, c("glass", 5))
    cv.rect(14, 22, 18, 34, c("teal", 4))
    cv.vline(15, 22, 34, c("teal", 5))
    cv.hline(14, 18, 22, c("white", 6))  # bright meniscus
    # Brass tick marks flanking column
    for ty in range(19, 34, 3):
        cv.px(11, ty, c("yellow", 3))
        cv.px(19, ty, c("yellow", 3))

    # Circular Brass Storm-Forecast Dial Gauge (cx=15.5, cy=41.5, r=5)
    cv.ellipse_fill(15.5, 41.5, 5.5, 5.5, c("yellow", 0))
    cv.ellipse_fill(15.5, 41.5, 4.5, 4.5, c("yellow", 4))
    cv.ellipse_fill(15.5, 41.5, 3.2, 3.2, c("white", 6))
    # Storm red & clear blue dial zones + dark needle
    cv.px(13, 40, c("blue", 4))
    cv.px(18, 40, c("red", 4))
    line(cv, 15, 42, 17, 39, c("kuro", 0))
    return cv


# ---------------------------------------------------------------------------
# 24. Feather Banner Pole (2x4 = 32x64)
# ---------------------------------------------------------------------------
def build_feather_banner_pole() -> Canvas:
    cv = Canvas(2, 4)  # 32 x 64
    marble_plinth_34(cv, 3, 51, 17, 61, top_h=3, gold_trim=True)

    # Golden Spear Pole (x=9..11, y=3..52)
    brass_column(cv, 9, 7, 52, w=3)
    # Winged golden spearhead finial at apex (x=5..15, y=1..9)
    poly_fill(cv, [(10, 1), (13, 6), (10, 8), (7, 6)], c("yellow", 5))
    cv.px(10, 2, c("white", 6))
    line(cv, 5, 6, 9, 8, c("yellow", 4))
    line(cv, 15, 6, 11, 8, c("yellow", 4))

    # Horizontal golden feather crossbar (x=8..30, y=10..12)
    cv.hline(8, 30, 10, c("yellow", 5))
    cv.hline(8, 30, 11, c("orange", 2))
    cv.px(30, 10, c("white", 6))

    # Split Swallowtail Azure-and-White Royal Banner (x=12..29, y=12..50)
    for y in range(12, 50):
        wave = int(round(math.sin((y - 12) * 0.24) * 1.0))
        xl = 13 + wave
        xr = 28 + wave
        for x in range(xl, xr + 1):
            # Swallowtail V-notch cutout at bottom (y >= 41)
            if y >= 41:
                notch_w = (y - 40)
                mid_x = (xl + xr) // 2
                if abs(x - mid_x) < notch_w:
                    continue
            # White outer border & split right half vs rich azure left/field
            if x in (xl, xr):
                col = c("navy", 1)
            elif x <= xl + 2 or x >= xr - 2:
                col = c("white", 6 if wave <= 0 else 5)
            elif x < (xl + xr) // 2 + 1:
                col = c("blue", 4 if wave <= 0 else 3)
            else:
                col = c("blue", 3 if wave <= 0 else 2)
            cv.px(x, y, col)

    # Golden Winged Star Emblem emblazoned on banner chest (y=19..29)
    cv.vline(21, 19, 29, c("yellow", 5))
    cv.hline(17, 26, 24, c("yellow", 5))
    poly_fill(cv, [(16, 21), (21, 24), (17, 26)], c("yellow", 4))
    poly_fill(cv, [(26, 21), (21, 24), (25, 26)], c("yellow", 4))
    cv.px(21, 24, c("white", 6))
    # Golden tassels on swallowtail tips
    cv.rect(14, 49, 16, 52, c("yellow", 4))
    cv.rect(26, 49, 28, 52, c("yellow", 4))
    return cv


# ---------------------------------------------------------------------------
# 25. Cloud-Well Winch (3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_cloud_well_winch() -> Canvas:
    cv = Canvas(3, 3)  # 48 x 48
    shadow_oval(cv, 25, 41, 18, 4.5, c("asphalt", 0))

    # Circular 3/4 Carved Marble Well Curb (cx=24, cy=32, rx=16, ry=7.5)
    for y in range(32, 43):
        dy = (y - 32) / 11.0
        hw = int(round(16.0 * math.sqrt(max(0.0, 1.0 - (dy * 0.35) ** 2))))
        for x in range(24 - hw, 24 + hw + 1):
            if x in (24 - hw, 24 + hw) or y == 42:
                cv.px(x, y, c("coolwhite", 0))
            elif y in (36, 41):
                cv.px(x, y, c("coolwhite", 2))
            else:
                joint = ((x + (y // 4) * 3) % 6 == 0)
                bi = 5 if x < 20 else (4 if x < 29 else 2)
                cv.px(x, y, c("coolwhite", 2) if joint else c("white", bi))

    # Wide 3/4 Marble Rim over Glowing Cyan Cloud-Dew Mist!
    cv.ellipse_fill(24, 31, 16.5, 7.2, c("coolwhite", 0))
    cv.ellipse_fill(24, 31, 15.5, 6.3, c("white", 5))
    cv.ellipse_fill(23, 30, 14.0, 5.5, c("white", 6))
    # Swirling glowing cyan mist inside well
    cv.ellipse_fill(24, 31, 12.2, 4.5, c("teal", 3))
    cv.ellipse_fill(24, 31, 9.5, 3.3, c("teal", 5))
    cv.ellipse_fill(23, 31, 5.5, 1.9, c("white", 6))

    # Twin Brass A-Frame Uprights & Azure Hood Roof (x=7..41, y=3..31)
    brass_column(cv, 10, 10, 31, w=3)
    brass_column(cv, 35, 10, 31, w=3)
    # Pitched 3/4 azure-and-brass canopy hood
    hood = [(24, 3), (41, 10), (38, 12), (10, 12), (7, 10)]
    poly_fill(cv, hood, c("blue", 4))
    poly_fill(cv, [(24, 3), (24, 11), (10, 11), (8, 10)], c("blue", 5))
    poly_outline(cv, hood, c("navy", 0))
    cv.hline(8, 40, 11, c("yellow", 4))
    cv.px(24, 2, c("yellow", 5))

    # Brass Winch Drum, Coiled Rope & Hand Crank (y=14..18)
    cv.hline(12, 36, 15, c("yellow", 4))
    cv.rect(19, 14, 29, 18, c("straw", 4))
    for rx in range(20, 29, 2):
        cv.vline(rx, 14, 18, c("straw", 2))
    # Hand crank on right post
    cv.vline(39, 15, 20, c("yellow", 4))
    cv.hline(39, 43, 19, c("wood", 4))

    # Suspended Faceted Crystal Dew-Bucket (x=20..28, y=20..29)
    cv.vline(24, 18, 22, c("straw", 3))
    cv.outline_box(20, 22, 28, 29, c("glass", 5), c("teal", 1), hi=c("white", 6))
    cv.rect(21, 24, 27, 28, c("teal", 5))
    cv.hline(20, 28, 22, c("yellow", 4))
    return cv


# ---------------------------------------------------------------------------
# 26. Floating Lanterns (2x3 = 32x48)
# ---------------------------------------------------------------------------
def _draw_sky_lantern(cv: Canvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Warm glowing golden-amber ribbed paper lantern with brass caps & crimson tassel."""
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            nx = (x - cx) / max(1.0, rx)
            ny = (y - cy) / max(1.0, ry)
            r2 = nx * nx + ny * ny
            if r2 > 1.05:
                continue
            if r2 > 0.82:
                cv.px(x, y, c("orange", 1))
            elif r2 < 0.22:
                cv.px(x, y, c("cream", 6))
            elif r2 < 0.48:
                cv.px(x, y, c("yellow", 5))
            elif (y - cy) % 3 == 0:
                cv.px(x, y, c("orange", 3))
            else:
                cv.px(x, y, c("yellow", 4) if r2 < 0.68 else c("orange", 4))
    # Brass top & bottom collars
    cv.hline(cx - rx // 2 - 1, cx + rx // 2 + 2, cy - ry, c("yellow", 3))
    cv.px(cx, cy - ry - 1, c("yellow", 5))
    cv.hline(cx - rx // 2 - 1, cx + rx // 2 + 2, cy + ry, c("yellow", 2))
    # Crimson silk tassel hanging below
    cv.px(cx, cy + ry + 1, c("yellow", 4))
    cv.vline(cx, cy + ry + 2, cy + ry + 5, c("red", 4))
    cv.px(cx - 1, cy + ry + 4, c("red", 3))


def build_floating_lanterns() -> Canvas:
    cv = Canvas(2, 3)  # 32 x 48
    shadow_oval(cv, 16, 44, 9, 2.2, c("asphalt", 0))
    # Carved marble tether block on ground
    marble_plinth_34(cv, 10, 39, 22, 45, top_h=2, gold_trim=True)
    cv.px(16, 38, c("yellow", 5))

    # Silk tether cords curving up to 3 staggered floating lanterns
    line(cv, 15, 38, 9, 25, c("red", 2))
    line(cv, 16, 38, 17, 14, c("straw", 3))
    line(cv, 17, 38, 23, 29, c("red", 2))

    # 3 Warm Golden Paper Lanterns at staggered heights!
    _draw_sky_lantern(cv, 17, 9, 5, 6)    # High center-top hero lantern
    _draw_sky_lantern(cv, 8, 20, 4, 5)    # Mid-left lantern
    _draw_sky_lantern(cv, 23, 25, 4, 5)   # Lower-right lantern
    return cv


# ---------------------------------------------------------------------------
# 27. Marble Wing Bench (3x2 = 48x32)
# ---------------------------------------------------------------------------
def build_marble_wing_bench() -> Canvas:
    cv = Canvas(3, 2)  # 48 x 32
    cv.drop_shadow(5, 27, 44, 30, c("asphalt", 0))

    bdr = c("coolwhite", 0)
    # Sculpted White Marble Backrest (x=8..40, y=5..16)
    back = [(9, 7), (16, 5), (32, 5), (39, 7), (39, 16), (9, 16)]
    poly_fill(cv, back, c("white", 5))
    cv.hline(16, 32, 6, c("white", 6))
    # Recessed back panels & central azure/gold sky crest
    cv.outline_box(12, 8, 20, 14, c("white", 4), c("coolwhite", 2))
    cv.outline_box(28, 8, 36, 14, c("white", 4), c("coolwhite", 2))
    cv.outline_box(21, 7, 27, 14, c("blue", 4), c("yellow", 4), hi=c("yellow", 5))
    cv.px(24, 10, c("white", 6))
    poly_outline(cv, back, bdr)

    # Wide 3/4 Horizontal Marble Seat Slab (x=7..41, y=15..22)
    cv.outline_box(7, 15, 41, 22, c("white", 6), bdr)
    cv.rect(8, 16, 40, 19, c("white", 5))
    cv.hline(8, 40, 16, c("white", 6))
    cv.hline(8, 40, 20, c("coolwhite", 2))

    # Carved Marble Leg Supports (open underneath showing ground shadow!)
    for lx in (8, 34):
        cv.outline_box(lx, 21, lx + 6, 28, c("white", 4), bdr, hi=c("white", 5))
        cv.vline(lx + 2, 22, 27, c("coolwhite", 2))
    cv.hline(14, 34, 22, c("coolwhite", 1))

    # Sweeping Gilded Angel-Wing Armrests on Left & Right (y=9..22)!
    l_arm = [(3, 10), (9, 12), (10, 21), (5, 21), (3, 15)]
    r_arm = [(44, 10), (38, 12), (37, 21), (42, 21), (44, 15)]
    poly_fill(cv, l_arm, c("yellow", 4))
    poly_fill(cv, r_arm, c("yellow", 4))
    line(cv, 4, 11, 8, 13, c("yellow", 5))
    line(cv, 43, 11, 39, 13, c("yellow", 5))
    cv.px(4, 11, c("white", 6))
    cv.px(4, 15, c("orange", 3))
    cv.px(43, 15, c("orange", 3))
    poly_outline(cv, l_arm, c("yellow", 0))
    poly_outline(cv, r_arm, c("yellow", 0))
    return cv


# ---------------------------------------------------------------------------
# 28. Carrier-Bird Coop (2x3 = 32x48)
# ---------------------------------------------------------------------------
def build_carrier_bird_coop() -> Canvas:
    cv = Canvas(2, 3)  # 32 x 48
    marble_plinth_34(cv, 8, 38, 24, 45, top_h=3, gold_trim=False)

    # Cedar & white post (x=13..18, y=24..39)
    cv.outline_box(13, 24, 19, 39, c("cedar", 4), c("wood", 0))
    cv.vline(14, 25, 38, c("cedar", 6))

    # Scroll-Tube Mail Rack mounted at waist height (x=6..26, y=28..35)
    cv.outline_box(6, 28, 26, 35, c("cha", 4), c("wood", 0), hi=c("yellow", 4))
    # Rolled parchment scroll tubes poking out with red seals!
    for sx in (8, 13, 18, 22):
        cv.rect(sx, 29, sx + 3, 33, c("cream", 6))
        cv.px(sx + 1, 31, c("red", 4))

    # White Dovecote House Body (x=5..27, y=13..25)
    cv.outline_box(6, 13, 26, 24, c("white", 5), c("coolwhite", 0), hi=c("white", 6))
    cv.rect(21, 14, 25, 23, c("coolwhite", 3))  # 3/4 right wall shade
    # Cedar landing sill & perches
    cv.outline_box(4, 23, 28, 26, c("cedar", 5), c("wood", 1), hi=c("cedar", 6))
    # Twin arched pigeon holes
    cv.rect(9, 16, 13, 22, c("darkwood", 1))
    cv.hline(10, 12, 15, c("darkwood", 1))
    cv.rect(16, 16, 20, 22, c("darkwood", 1))
    cv.hline(17, 19, 15, c("darkwood", 1))

    # Tiny white carrier pigeon perched at right entry!
    cv.rect(20, 19, 24, 22, c("white", 6))
    cv.px(23, 18, c("white", 6))
    cv.px(24, 18, c("yellow", 4))  # beak
    cv.px(21, 21, c("coolwhite", 3))  # folded wing

    # Pitched 3/4 Azure-Blue Shingled Roof (x=3..29, y=4..15)
    roof = [(16, 4), (29, 13), (27, 15), (5, 15), (3, 13)]
    poly_fill(cv, roof, c("blue", 4))
    # Sunlit left slope vs shaded right slope + shingle rows
    poly_fill(cv, [(16, 4), (16, 14), (5, 14), (3, 13)], c("blue", 5))
    for ry in (8, 11):
        cv.hline(16 - (ry - 4) * 1, 16 + (ry - 4) * 1, ry, c("blue", 2))
    poly_outline(cv, roof, c("navy", 0))
    # Golden weathervane finial on peak
    cv.vline(16, 1, 5, c("yellow", 5))
    cv.hline(14, 19, 2, c("yellow", 4))
    return cv


# ---------------------------------------------------------------------------
# 29. Skymap Board (3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_skymap_board() -> Canvas:
    cv = Canvas(3, 3)  # 48 x 48
    # Twin marble & brass post bases
    marble_plinth_34(cv, 4, 37, 12, 45, top_h=3, gold_trim=True)
    marble_plinth_34(cv, 36, 37, 44, 45, top_h=3, gold_trim=True)
    brass_column(cv, 6, 14, 38, w=4)
    brass_column(cv, 38, 14, 38, w=4)

    # Sloped 3/4 Overhanging Golden-Brass Roof Canopy (x=3..45, y=4..15)
    for y in range(4, 14):
        t = (y - 4) / 9.0
        xl = int(round(6 - t * 3))
        xr = int(round(42 + t * 3))
        for x in range(xl, xr):
            seam = ((x - xl) % 5 == 0)
            if y == 4:
                col = c("white", 6) if x < 28 else c("yellow", 5)
            elif seam:
                col = c("orange", 2)
            else:
                col = c("yellow", 5 if t < 0.35 else (4 if t < 0.75 else 3))
            cv.px(x, y, col)
        cv.px(xl, y, c("yellow", 0))
        cv.px(xr - 1, y, c("yellow", 0))
    cv.hline(3, 45, 14, c("yellow", 0))
    # Golden compass rose crest on roof ridge
    cv.outline_box(21, 2, 27, 6, c("yellow", 5), c("yellow", 0), hi=c("white", 6))
    cv.px(24, 4, c("teal", 5))

    # Carved White Marble Noticeboard Frame (x=8..40, y=14..35)
    cv.outline_box(8, 14, 40, 35, c("white", 5), c("coolwhite", 0), hi=c("white", 6), sh=c("coolwhite", 2))

    # Left 2/3: Azure Sky-Island Navigation Chart (x=10..28, y=16..33)
    cv.outline_box(10, 16, 29, 33, c("blue", 2), c("navy", 0))
    # Wind current swirls & dotted golden airship route lines
    line(cv, 12, 29, 26, 19, c("blue", 3))
    for rx, ry in ((14, 28), (17, 26), (20, 24), (23, 21)):
        cv.px(rx, ry, c("yellow", 5))
    # 3 tiny floating sky-island icons on map!
    for ix, iy in ((12, 20), (19, 25), (23, 18)):
        cv.hline(ix, ix + 4, iy, c("foliage", 5))
        cv.hline(ix + 1, ix + 3, iy + 1, c("cream", 5))
        cv.px(ix + 2, iy + 2, c("teal", 5))
    # Compass star in map corner
    cv.px(13, 30, c("red", 4))
    cv.px(13, 31, c("white", 6))

    # Right 1/3: Pinned Parchment Timetable Notices (x=29..38, y=16..33)
    cv.rect(29, 16, 38, 33, c("wood", 3))
    # Upper notice sheet
    cv.rect(30, 17, 37, 24, c("cream", 6))
    cv.px(33, 17, c("red", 4))  # red pin
    cv.hline(31, 36, 19, c("blue", 2))
    cv.hline(31, 35, 21, c("blue", 2))
    # Lower timetable sheet
    cv.rect(30, 25, 37, 32, c("white", 5))
    cv.px(33, 25, c("yellow", 4))  # brass pin
    cv.hline(31, 36, 27, c("kuro", 2))
    cv.hline(31, 36, 29, c("teal", 3))
    return cv


# ---------------------------------------------------------------------------
# Manifest & Batch Publisher (29 Sky-Island pieces)
# ---------------------------------------------------------------------------
def main() -> None:
    items = [
        {
            "id": "si-f18-veh-royal-sky-galleon",
            "name": "왕립 기함 비공정 갈레온",
            "type": "vehicle",
            "w": 8,
            "h": 4,
            "tags": ["sky-island", "vehicle", "airship", "galleon", "royal", "crystal"],
            "description": "Polished mahogany and gold royal skyship galleon with lateral white wing-fins, glowing cyan levitation crystal keel, and aft quarterdeck helm.",
            "canvas": build_royal_sky_galleon(),
        },
        {
            "id": "si-f18-veh-cloud-cutter-skiff",
            "name": "고속 정찰 비공정 쾌속선",
            "type": "vehicle",
            "w": 5,
            "h": 3,
            "tags": ["sky-island", "vehicle", "airship", "skiff", "scout"],
            "description": "Sleek azure-and-white scout sky-skiff with open cockpit, swept wing stabilizers, and spinning brass rear propeller.",
            "canvas": build_cloud_cutter_skiff(),
        },
        {
            "id": "si-f18-veh-balloon-cargo-barge",
            "name": "열기구 화물 운반선",
            "type": "vehicle",
            "w": 6,
            "h": 4,
            "tags": ["sky-island", "vehicle", "airship", "balloon", "cargo", "barge"],
            "description": "Striped cream-and-gold dirigible gasbag envelope with crimson band suspending a crate-laden wooden cargo gondola.",
            "canvas": build_balloon_cargo_barge(),
        },
        {
            "id": "si-f18-veh-pirate-sky-raider",
            "name": "하늘해적 돌격 비공정",
            "type": "vehicle",
            "w": 6,
            "h": 3,
            "tags": ["sky-island", "vehicle", "airship", "pirate", "raider"],
            "description": "Dark iron-and-crimson pirate assault airship armed with twin bow harpoons, spiked stabilizers, and tattered black pennant.",
            "canvas": build_pirate_sky_raider(),
        },
        {
            "id": "si-f18-prop-brass-mooring-bollard",
            "name": "비공정 계류 황동 볼라드",
            "type": "prop",
            "w": 2,
            "h": 2,
            "tags": ["sky-island", "prop", "harbor", "bollard", "brass", "rope"],
            "description": "Heavy twin-horn brass mooring cleat mounted on a carved marble dock block with coiled hawser rope.",
            "canvas": build_brass_mooring_bollard(),
        },
        {
            "id": "si-f18-prop-windsock-mast",
            "name": "항구 풍향계 깃대",
            "type": "prop",
            "w": 2,
            "h": 4,
            "tags": ["sky-island", "prop", "harbor", "windsock", "weather", "mast"],
            "description": "Polished brass skyport mast flying a striped red-and-white windsock topped with spinning anemometer cups.",
            "canvas": build_windsock_mast(),
        },
        {
            "id": "si-f18-prop-levitation-core-monolith",
            "name": "대형 부유 마력석 결정",
            "type": "prop",
            "w": 3,
            "h": 4,
            "tags": ["sky-island", "prop", "crystal", "aether", "monolith", "magic"],
            "description": "Levitating faceted cyan aether crystal bound inside intersecting golden gyro rings above a carved rune pedestal.",
            "canvas": build_levitation_core_monolith(),
        },
        {
            "id": "si-f18-nat-golden-suntree",
            "name": "천공 황금 잎 태양수",
            "type": "organic",
            "w": 4,
            "h": 5,
            "tags": ["sky-island", "organic", "tree", "golden", "flora"],
            "description": "Pale silver-white bark sky-tree crowned with lush multi-clustered golden-amber foliage.",
            "canvas": build_golden_suntree(),
        },
        {
            "id": "si-f18-nat-azure-cloud-willow",
            "name": "하늘빛 구름버들 나무",
            "type": "organic",
            "w": 4,
            "h": 4,
            "tags": ["sky-island", "organic", "tree", "willow", "azure", "flora"],
            "description": "White-barked cloud willow with dreamy teal-and-sky-blue clustered boughs and cascading frond curtains.",
            "canvas": build_azure_cloud_willow(),
        },
        {
            "id": "si-f18-nat-starflower-planter",
            "name": "별꽃 백옥 화단",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": ["sky-island", "prop", "planter", "flower", "marble", "plaza"],
            "description": "Curbed white marble planter bed blooming with glowing yellow and pink star-shaped blossoms.",
            "canvas": build_starflower_planter(),
        },
        {
            "id": "si-f18-nat-floating-cairn-rocks",
            "name": "공중 부유 바위 군락",
            "type": "prop",
            "w": 3,
            "h": 3,
            "tags": ["sky-island", "prop", "rock", "floating", "crystal", "nature"],
            "description": "Three staggered mossy sky-stones with glowing cyan crystal undersides hovering above ground shadows.",
            "canvas": build_floating_cairn_rocks(),
        },
        {
            "id": "si-f18-prop-winged-fountain",
            "name": "천사 날개 에테르 분수대",
            "type": "prop",
            "w": 4,
            "h": 4,
            "tags": ["sky-island", "prop", "fountain", "plaza", "marble", "statue"],
            "description": "Circular white marble plaza fountain filled with sparkling cyan aether water around a winged statue pouring a glowing stream.",
            "canvas": build_winged_fountain(),
        },
        {
            "id": "si-f18-prop-celestial-sundial",
            "name": "광장 황금 해시계 기념물",
            "type": "prop",
            "w": 3,
            "h": 3,
            "tags": ["sky-island", "prop", "sundial", "monument", "plaza", "gold"],
            "description": "Stepped octagonal white-and-azure mosaic sundial plinth topped with an angled golden gnomon fin.",
            "canvas": build_celestial_sundial(),
        },
        {
            "id": "si-f18-prop-plaza-sky-telescope",
            "name": "전망대 동전식 황동 망원경",
            "type": "prop",
            "w": 2,
            "h": 2,
            "tags": ["sky-island", "prop", "telescope", "observatory", "brass", "plaza"],
            "description": "Twin-barrel brass coin-operated observation telescope mounted on a fluted white marble pedestal.",
            "canvas": build_plaza_sky_telescope(),
        },
        {
            "id": "si-f18-prop-aether-streetlamp",
            "name": "천공 수정 가로등",
            "type": "prop",
            "w": 1,
            "h": 3,
            "tags": ["sky-island", "prop", "streetlamp", "light", "aether", "plaza"],
            "description": "Slender white marble and brass streetlamp cradling a glowing cyan aether crystal orb.",
            "canvas": build_aether_streetlamp(),
        },
        {
            "id": "si-f18-prop-cloudwool-cart",
            "name": "구름양모 보따리 수레",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": ["sky-island", "prop", "cart", "market", "cloudwool"],
            "description": "Wooden spoked handcart piled high with twine-bound fluffy white cloud-cotton bales.",
            "canvas": build_cloudwool_cart(),
        },
        {
            "id": "si-f18-prop-skyfruit-stall",
            "name": "하늘과일 시장 가판대",
            "type": "prop",
            "w": 4,
            "h": 3,
            "tags": ["sky-island", "prop", "stall", "market", "fruit", "awning"],
            "description": "Blue-and-white striped awning market stall displaying woven baskets of golden star-apples, azure berries, and cloud-peaches.",
            "canvas": build_skyfruit_stall(),
        },
        {
            "id": "si-f18-prop-windchime-arch",
            "name": "수정 풍경 소리 아치",
            "type": "prop",
            "w": 3,
            "h": 3,
            "tags": ["sky-island", "prop", "arch", "windchime", "crystal", "plaza"],
            "description": "Ornate golden-brass arch on marble bases suspending seven staggered crystal windchimes.",
            "canvas": build_windchime_arch(),
        },
        {
            "id": "si-f18-prop-griffin-perch-stand",
            "name": "그리폰 휴식 횃대",
            "type": "prop",
            "w": 2,
            "h": 3,
            "tags": ["sky-island", "prop", "griffin", "perch", "mount"],
            "description": "T-shaped leather-wrapped timber griffin perch with brass finials, water bucket, and shed feathers.",
            "canvas": build_griffin_perch_stand(),
        },
        {
            "id": "si-f18-prop-rune-teleport-pad",
            "name": "부유섬 이동 워프 마법진",
            "type": "prop",
            "w": 3,
            "h": 3,
            "tags": ["sky-island", "prop", "teleport", "rune", "magic", "plaza"],
            "description": "Circular white marble dais inlaid with a glowing cyan eight-point arcane warp circle.",
            "canvas": build_rune_teleport_pad(),
        },
        {
            "id": "si-f18-prop-wind-organ-pipes",
            "name": "바람 공명 파이프 오르간 조형물",
            "type": "prop",
            "w": 3,
            "h": 4,
            "tags": ["sky-island", "prop", "organ", "music", "brass", "monument"],
            "description": "Graduated golden brass aeolian organ pipes catching the sky breeze atop a carved marble wind-chest.",
            "canvas": build_wind_organ_pipes(),
        },
        {
            "id": "si-f18-prop-sky-anchor-monument",
            "name": "고대 비공정 대닻 기념비",
            "type": "prop",
            "w": 3,
            "h": 3,
            "tags": ["sky-island", "prop", "anchor", "monument", "harbor"],
            "description": "Massive steel-and-brass ancient skyship anchor chained proudly atop a stepped stone monument plinth.",
            "canvas": build_sky_anchor_monument(),
        },
        {
            "id": "si-f18-prop-barometer-obelisk",
            "name": "기압·폭풍 예측 수은탑",
            "type": "prop",
            "w": 2,
            "h": 4,
            "tags": ["sky-island", "prop", "barometer", "obelisk", "weather", "marble"],
            "description": "Tapered white marble weather obelisk housing a glowing cyan pressure column and circular brass storm dial.",
            "canvas": build_barometer_obelisk(),
        },
        {
            "id": "si-f18-prop-feather-banner-pole",
            "name": "천공 왕국 날개 깃대",
            "type": "prop",
            "w": 2,
            "h": 4,
            "tags": ["sky-island", "prop", "banner", "flag", "royal", "plaza"],
            "description": "Golden winged spear flagpole flying a split swallowtail azure-and-white royal sky-kingdom banner.",
            "canvas": build_feather_banner_pole(),
        },
        {
            "id": "si-f18-prop-cloud-well-winch",
            "name": "구름이슬 채집 도르래 우물",
            "type": "prop",
            "w": 3,
            "h": 3,
            "tags": ["sky-island", "prop", "well", "winch", "cloud", "aether"],
            "description": "Circular white marble well curb over glowing cyan cloud-dew mist with brass winch hood and crystal bucket.",
            "canvas": build_cloud_well_winch(),
        },
        {
            "id": "si-f18-prop-floating-lanterns",
            "name": "소원 부유 등불 묶음",
            "type": "prop",
            "w": 2,
            "h": 3,
            "tags": ["sky-island", "prop", "lantern", "floating", "light", "plaza"],
            "description": "Three warm glowing golden paper wish-lanterns tethered at staggered heights on silk cords.",
            "canvas": build_floating_lanterns(),
        },
        {
            "id": "si-f18-prop-marble-wing-bench",
            "name": "백옥 날개 공원 벤치",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": ["sky-island", "low_furniture", "bench", "marble", "plaza", "park"],
            "description": "Carved white marble plaza park bench framed with sweeping gilded angel-wing armrests.",
            "canvas": build_marble_wing_bench(),
        },
        {
            "id": "si-f18-prop-carrier-bird-coop",
            "name": "전서조 비둘기 우편함 탑",
            "type": "prop",
            "w": 2,
            "h": 3,
            "tags": ["sky-island", "prop", "coop", "post", "dovecote", "mail"],
            "description": "Azure-roofed white carrier-bird dovecote on a timber post fitted with a scroll-tube mail rack.",
            "canvas": build_carrier_bird_coop(),
        },
        {
            "id": "si-f18-prop-skymap-board",
            "name": "비공정 항로 시간표 게시판",
            "type": "prop",
            "w": 3,
            "h": 3,
            "tags": ["sky-island", "prop", "noticeboard", "map", "harbor", "timetable"],
            "description": "Brass-roofed marble skyport noticeboard displaying an azure sky-island route chart and pinned timetables.",
            "canvas": build_skymap_board(),
        },
    ]

    verify_and_publish("a19", "sky-island", items)


if __name__ == "__main__":
    main()
