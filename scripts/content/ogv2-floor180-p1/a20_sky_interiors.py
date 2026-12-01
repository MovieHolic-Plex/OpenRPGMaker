#!/usr/bin/env python3
"""Worker A20 — Sky-Island Sanctum, Skyship Cabin & Cloud Inn Interiors (29 pieces).

Theme: `sky-island`, Worker: `a20`
Strict 3/4 top-down RPG perspective, clear top planes (25-45% depth),
material-colored contours, zero pure black (`#000000`), binary alpha,
100% locked to `fable-city.json`.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import Canvas, TRANSPARENT, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Crisp Pixel Geometry Helpers
# ---------------------------------------------------------------------------
def draw_line(cv: Canvas, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    """Bresenham integer pixel line."""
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


def ellipse_ring(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    col_hi: tuple[int, int, int, int],
    col_mid: tuple[int, int, int, int],
    col_sh: tuple[int, int, int, int],
    thickness: float = 1.35,
) -> None:
    """Lit 3D elliptical ring (bright upper-left, mid body, shaded lower-right)."""
    if rx <= 0 or ry <= 0:
        return
    rxi = max(0.5, rx - thickness)
    ryi = max(0.5, ry - thickness)
    for y in range(max(0, int(cy - ry - 2)), min(cv.h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(cv.w, int(cx + rx + 3))):
            d_out = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            d_in = ((x - cx) / rxi) ** 2 + ((y - cy) / ryi) ** 2
            if d_out <= 1.0 and d_in >= 1.0:
                score = (x - cx) / max(1.0, rx) + (y - cy) / max(1.0, ry)
                if score < -0.35:
                    cv.px(x, y, col_hi)
                elif score > 0.45:
                    cv.px(x, y, col_sh)
                else:
                    cv.px(x, y, col_mid)


def draw_wing_pair(
    cv: Canvas,
    cx: int,
    cy: int,
    span: int,
    height: int,
    ramp: str = "yellow",
) -> None:
    """Symmetrical sculpted feather wings flaring left & right from cx."""
    for side in (-1, 1):
        for dy in range(height):
            row_reach = max(2, int(span * (1.0 - (dy / max(1, height)) ** 1.25)))
            y_off = cy + dy - (row_reach // 4)
            for dx in range(2, row_reach + 1):
                wx = cx + side * dx
                wy = y_off + (dx // 3 if dy > height // 2 else -(dx // 4))
                if dx == row_reach or dy == height - 1:
                    col = c(ramp, 1)
                elif dy == 0 or (dx % 3 == 0 and dy < height // 2):
                    col = c(ramp, 5 if side == -1 else 4)
                elif dy < height // 2:
                    col = c(ramp, 4 if side == -1 else 3)
                else:
                    col = c(ramp, 3 if dx % 2 == 0 else 2)
                cv.px(wx, wy, col)


def draw_aether_gem(cv: Canvas, cx: int, cy: int, r: int = 2, ramp: str = "teal") -> None:
    """Faceted glowing sky-crystal gem."""
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            dist = abs(dx) + abs(dy)
            if dist <= r + (1 if r >= 3 else 0):
                if dist >= r + (1 if r >= 3 else 0):
                    col = c(ramp, 1)
                elif dx <= 0 and dy <= 0 and dist <= 1:
                    col = c("white", 6) if (dx == 0 and dy == -1 or dx == -1 and dy == 0) else c(ramp, 5)
                elif dx + dy < 0:
                    col = c(ramp, 4)
                elif dx + dy == 0:
                    col = c(ramp, 3)
                else:
                    col = c(ramp, 2)
                cv.px(cx + dx, cy + dy, col)


def ground_shadow_ellipse(cv: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Opaque ground contact shadow under furniture (never overwrites drawn pixels)."""
    sc = c("asphalt", 0)
    for y in range(max(0, int(cy - ry - 1)), min(cv.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(cv.w, int(cx + rx + 2))):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                if cv.get(x, y)[3] == 0:
                    cv.px(x, y, sc)


# ---------------------------------------------------------------------------
# 1. si-f18-in-marble-gold-wall (structure, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_marble_gold_wall() -> Canvas:
    cv = Canvas(4, 3)  # Horizontally seamless 64x48 sanctum wall

    # 1) 3/4 Cut-away White Marble Wall Top Plane (y=0..10)
    cv.rect(0, 0, 64, 11, c("white", 4))
    cv.hline(0, 64, 0, c("white", 1))
    cv.hline(0, 64, 1, c("white", 6))
    # Marble ashlar block joints & subtle veining on top slab (y=2..7)
    for y in range(2, 7):
        for x in range(64):
            if x % 16 == (8 if y >= 4 else 0) or y == 4:
                cv.px(x, y, c("white", 2))
            elif (x * 3 + y * 5) % 13 == 0:
                cv.px(x, y, c("cream", 4))
            elif y == 2:
                cv.px(x, y, c("white", 6))
            else:
                cv.px(x, y, c("white", 5))

    # Golden stepped cornice & dentil molding along front lip (y=7..11)
    cv.hline(0, 64, 7, c("yellow", 5))
    cv.hline(0, 64, 8, c("yellow", 4))
    for x in range(64):
        cv.px(x, 9, c("yellow", 2) if x % 4 < 2 else c("yellow", 5))
    cv.hline(0, 64, 10, c("yellow", 1))

    # 2) Main Marble Wall Body (y=11..39) — two 32px bays
    cv.rect(0, 11, 64, 39, c("white", 5))
    # Subtle ashlar courses in marble spandrels
    for y in (16, 22, 28, 34):
        cv.hline(0, 64, y, c("white", 3))
        cv.hline(0, 64, y + 1, c("white", 6))

    # Two Azure Arched Panels centered at bx=16 and bx=48
    for bx in (16, 48):
        # Outer golden arch frame + inner royal azure recessed niche
        for y in range(13, 38):
            for x in range(bx - 10, bx + 11):
                if y < 22:
                    dist = math.hypot(x - bx, (y - 22) * 1.05)
                    in_frame = dist <= 10.2
                    in_panel = dist <= 8.4
                else:
                    dx = abs(x - bx)
                    in_frame = dx <= 10
                    in_panel = dx <= 8
                if in_panel:
                    # Azure sky mosaic gradient + starry flecks
                    if y < 19:
                        shade = 2
                    elif y < 28:
                        shade = 3
                    else:
                        shade = 4
                    col = c("blue", shade)
                    if (x + y) % 9 == 0 and abs(x - bx) <= 6 and y > 23:
                        col = c("blue", shade + 1)
                    if x == bx - 8 or y == 14:
                        col = c("navy", 1)
                    cv.px(x, y, col)
                elif in_frame:
                    # Lit golden arch molding
                    is_tl = (x - bx) + (y - 25) < 0
                    cv.px(x, y, c("yellow", 5 if is_tl else 2))
        cv.hline(bx - 10, bx + 11, 37, c("yellow", 4))
        cv.hline(bx - 10, bx + 11, 38, c("yellow", 1))

        # Golden Sun-Wing Emblem inside each azure arch (cy=22)
        draw_wing_pair(cv, bx, 21, span=6, height=5, ramp="yellow")
        cv.ellipse_fill(bx, 22, 2.3, 2.3, c("yellow", 4))
        cv.px(bx, 20, c("yellow", 5))
        cv.px(bx, 25, c("yellow", 4))
        draw_aether_gem(cv, bx, 22, r=1, ramp="teal")
        # Vertical golden lance-filigree below emblem
        cv.vline(bx, 26, 35, c("yellow", 3))
        cv.px(bx - 2, 30, c("yellow", 4))
        cv.px(bx + 2, 30, c("yellow", 4))

    # Fluted White Marble Corinthian Pilasters (seamless at x=0/63 and center x=32)
    pilaster_cols = [
        (-3, c("white", 2)),
        (-2, c("white", 6)),
        (-1, c("cream", 4)),
        (0, c("white", 5)),
        (1, c("cream", 3)),
        (2, c("white", 3)),
    ]
    for pcx in (0, 32, 64):
        for dx, col in pilaster_cols:
            px = pcx + dx
            if 0 <= px < 64:
                cv.vline(px, 14, 37, col)
        # Golden Corinthian capital (y=11..14) & plinth base (y=36..39)
        for dx in range(-4, 4):
            px = pcx + dx
            if 0 <= px < 64:
                cap_col = c("yellow", 5 if dx < 0 else (4 if dx < 2 else 2))
                cv.px(px, 11, c("yellow", 2))
                cv.px(px, 12, cap_col)
                cv.px(px, 13, c("yellow", 3 if abs(dx) % 2 == 0 else 5))
                cv.px(px, 37, c("yellow", 4 if dx <= 0 else 2))
                cv.px(px, 38, c("cream", 3))

    # 3) Stepped White & Gold Dado Baseboard (y=39..48)
    cv.hline(0, 64, 39, c("yellow", 5))
    cv.hline(0, 64, 40, c("yellow", 3))
    cv.rect(0, 41, 64, 46, c("cream", 5))
    for bx in (16, 48):
        cv.outline_box(bx - 11, 42, bx + 12, 46, c("white", 5), c("cream", 2), hi=c("white", 6))
    cv.hline(0, 64, 46, c("white", 1))
    cv.hline(0, 64, 47, c("ink", 0))
    return cv


# ---------------------------------------------------------------------------
# 2. si-f18-in-skyship-bulkhead-wall (structure, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_skyship_bulkhead_wall() -> Canvas:
    cv = Canvas(4, 3)  # Horizontally seamless 64x48 airship mahogany cabin wall

    # 1) 3/4 Cut-away Hull Deckhead Beam & Brass Cornice (y=0..10)
    cv.rect(0, 0, 64, 11, c("darkwood", 2))
    cv.hline(0, 64, 0, c("darkwood", 0))
    cv.hline(0, 64, 1, c("floorwood", 4))
    # Teak deck-beam planking in top plane (y=2..7)
    for y in range(2, 7):
        for x in range(64):
            if y == 4 or x % 16 == (8 if y > 4 else 0):
                cv.px(x, y, c("darkwood", 1))
            else:
                cv.px(x, y, c("floorwood", 3 if (x // 16 + y) % 2 == 0 else 2))
    # Riveted brass cornice strip (y=7..10)
    cv.hline(0, 64, 7, c("yellow", 5))
    cv.hline(0, 64, 8, c("yellow", 3))
    for x in range(2, 64, 6):
        cv.px(x, 8, c("yellow", 5))
        cv.px(x + 1, 8, c("orange", 2))
    cv.hline(0, 64, 9, c("orange", 1))
    cv.hline(0, 64, 10, c("darkwood", 0))

    # 2) Rich Mahogany Paneling Body (y=11..40)
    cv.rect(0, 11, 64, 40, c("floorwood", 2))
    # Vertical tongue-and-groove mahogany grain
    for y in range(11, 40):
        for x in range(64):
            if x % 4 == 0:
                cv.px(x, y, c("darkwood", 2))
            elif x % 4 == 1:
                cv.px(x, y, c("floorwood", 3 if (x + y) % 7 != 0 else 4))
            elif (x * 5 + y) % 11 == 0:
                cv.px(x, y, c("floorwood", 1))

    # Recessed upper & lower mahogany wainscot frames in each 32px bay
    for bx in (16, 48):
        cv.outline_box(bx - 12, 13, bx + 12, 31, c("floorwood", 2), c("darkwood", 1), hi=c("floorwood", 4), sh=c("darkwood", 3))
        cv.outline_box(bx - 12, 32, bx + 12, 39, c("darkwood", 3), c("darkwood", 0), hi=c("floorwood", 3))
        # Brass corner gussets inside lower wainscot
        cv.px(bx - 10, 34, c("yellow", 4))
        cv.px(bx + 9, 34, c("yellow", 4))

    # Left Bay (cx=16, cy=22): Large Riveted Brass Airship Porthole with Cloud View
    pcx, pcy = 16, 22
    for y in range(pcy - 8, pcy + 9):
        for x in range(pcx - 8, pcx + 9):
            d = math.hypot(x - pcx, y - pcy)
            if d <= 5.6:
                # Sky & sunlit cloud bank outside the airship
                if y >= pcy + 1 or (y == pcy and abs(x - pcx) <= 3) or (x - pcx >= 1 and y == pcy - 1):
                    col = c("white", 6 if y <= pcy + 1 else 5)
                    if y >= pcy + 3:
                        col = c("coolwhite", 3)
                else:
                    col = c("blue", 4 if y < pcy - 2 else 5)
                # Diagonal glass reflection
                if x + y == pcx + pcy - 3 or x + y == pcx + pcy - 2:
                    col = c("glass", 6)
                cv.px(x, y, col)
            elif d <= 8.0:
                is_tl = (x - pcx) + (y - pcy) < 0
                cv.px(x, y, c("yellow", 5 if is_tl and d < 7.2 else (3 if is_tl else 2)))
            elif d <= 8.9:
                cv.px(x, y, c("darkwood", 0))
    # Porthole brass rivets
    for rx_off, ry_off in ((0, -7), (5, -5), (7, 0), (5, 5), (0, 7), (-5, 5), (-7, 0), (-5, -5)):
        cv.px(pcx + rx_off, pcy + ry_off, c("yellow", 5))

    # Right Bay (cx=48): Brass Altitude Barometer + Aether Cabin Sconce + Copper Conduit
    cv.vline(40, 11, 40, c("orange", 3))
    cv.vline(41, 11, 40, c("orange", 4))
    cv.hline(39, 43, 18, c("yellow", 4))
    cv.hline(39, 43, 30, c("yellow", 4))
    # Barometer dial at (47, 21)
    cv.ellipse_fill(47, 21, 4.5, 4.5, c("yellow", 2))
    cv.ellipse_fill(47, 21, 3.2, 3.2, c("cream", 6))
    cv.px(47, 21, c("red", 3))
    cv.px(48, 20, c("red", 3))
    cv.px(46, 19, c("navy", 2))
    # Glowing cyan cabin lamp at (55, 21)
    cv.rect(54, 17, 57, 26, c("yellow", 3))
    cv.rect(54, 19, 57, 24, c("teal", 4))
    cv.px(55, 20, c("white", 6))
    cv.px(55, 21, c("teal", 5))

    # Curved Riveted Brass Structural Bulkhead Ribs (seamless at x=0/63 & center x=32)
    rib_cols = [
        (-2, c("darkwood", 0)),
        (-1, c("yellow", 4)),
        (0, c("yellow", 3)),
        (1, c("orange", 2)),
        (2, c("darkwood", 0)),
    ]
    for rcx in (0, 32, 64):
        for dx, col in rib_cols:
            px = rcx + dx
            if 0 <= px < 64:
                cv.vline(px, 11, 45, col)
        for ry in range(14, 44, 6):
            if 0 <= rcx < 64:
                cv.px(rcx, ry, c("yellow", 5))

    # 3) Heavy Darkwood & Brass Deck Kick-Rail (y=40..48)
    cv.hline(0, 64, 40, c("yellow", 4))
    cv.hline(0, 64, 41, c("orange", 2))
    cv.rect(0, 42, 64, 47, c("darkwood", 1))
    cv.hline(0, 64, 43, c("floorwood", 2))
    cv.hline(0, 64, 47, c("darkwood", 0))
    return cv


# ---------------------------------------------------------------------------
# 3. si-f18-in-skyship-helm-wheel (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_skyship_helm_wheel() -> Canvas:
    cv = Canvas(4, 3)
    ground_shadow_ellipse(cv, 33, 43, 28, 4.5)

    # 1) Raised 3/4 Mahogany & Brass Helm Platform (x=5..59, y=30..45)
    # Top planked deck plane (y=30..39)
    for y in range(30, 40):
        inset = max(0, (34 - y) * 2) if y < 34 else 0
        x0, x1 = 6 + inset, 58 - inset
        cv.hline(x0, x1, y, c("floorwood", 3 if y % 3 != 0 else 2))
        if y == 30:
            cv.hline(x0, x1, y, c("yellow", 4))
        elif y == 31:
            cv.hline(x0, x1, y, c("floorwood", 4))
        for gx in range(14, 54, 8):
            if x0 < gx < x1:
                cv.px(gx, y, c("darkwood", 2))
    # Brass rim & front vertical riser (y=39..45)
    cv.hline(6, 58, 39, c("yellow", 5))
    cv.hline(6, 58, 40, c("yellow", 2))
    cv.rect(6, 41, 58, 45, c("darkwood", 2))
    cv.hline(6, 58, 41, c("floorwood", 2))
    cv.hline(5, 59, 45, c("darkwood", 0))
    cv.vline(5, 34, 45, c("darkwood", 0))
    cv.vline(58, 34, 45, c("darkwood", 0))
    for rx in range(10, 56, 9):
        cv.px(rx, 43, c("yellow", 4))

    # 2) Heavy Turned Helm Pedestal & Large Spoked Ship Wheel (cx=24, cy=19)
    # Rear brass/mahogany gearbox column
    cv.outline_box(20, 20, 29, 38, c("darkwood", 3), c("darkwood", 0), hi=c("floorwood", 4))
    cv.rect(21, 23, 28, 26, c("yellow", 3))
    cv.hline(19, 30, 36, c("yellow", 4))
    cv.hline(18, 31, 37, c("yellow", 2))

    wcx, wcy = 24, 18
    # 8 Spoked brass handles radiating outward
    angles = [k * math.pi / 4.0 for k in range(8)]
    for ang in angles:
        sx = int(round(wcx + math.cos(ang) * 14.5))
        sy = int(round(wcy + math.sin(ang) * 13.5))
        draw_line(cv, wcx, wcy, sx, sy, c("yellow", 3 if math.sin(ang) > 0 else 4))
        # Turned handle tip outside rim
        hx = int(round(wcx + math.cos(ang) * 15.2))
        hy = int(round(wcy + math.sin(ang) * 14.2))
        cv.rect(hx - 1, hy - 1, hx + 2, hy + 2, c("darkwood", 1))
        cv.px(hx, hy, c("yellow", 5 if hy <= wcy else 3))

    # Outer mahogany wheel rim (rx=11.5, ry=10.8) & inner brass ring (rx=6.5, ry=6.0)
    ellipse_ring(cv, wcx, wcy, 12.2, 11.4, c("darkwood", 0), c("darkwood", 0), c("darkwood", 0), thickness=1.2)
    ellipse_ring(cv, wcx, wcy, 11.2, 10.4, c("floorwood", 5), c("floorwood", 3), c("darkwood", 2), thickness=2.3)
    ellipse_ring(cv, wcx, wcy, 6.2, 5.8, c("yellow", 5), c("yellow", 3), c("orange", 2), thickness=1.4)
    # Central brass capstan hub
    cv.ellipse_fill(wcx, wcy, 3.0, 3.0, c("yellow", 2))
    cv.ellipse_fill(wcx, wcy, 2.0, 2.0, c("yellow", 5))
    cv.px(wcx - 1, wcy - 1, c("white", 6))

    # 3) Brass Binnacle Compass & Altitude Instrument Console (x=40..55, y=13..38)
    # Fluted brass pedestal
    cv.outline_box(43, 24, 52, 38, c("yellow", 3), c("yellow", 0), hi=c("yellow", 4))
    cv.vline(45, 25, 37, c("yellow", 5))
    cv.vline(49, 25, 37, c("orange", 2))
    cv.hline(41, 54, 37, c("yellow", 4))
    cv.hline(41, 54, 38, c("yellow", 1))

    # Domed brass binnacle hood + glowing cyan aether compass (cx=47, cy=18)
    cv.ellipse_fill(47, 18, 6.2, 5.8, c("yellow", 1))
    cv.ellipse_fill(47, 18, 5.2, 4.8, c("yellow", 4))
    cv.ellipse_fill(47, 19, 3.8, 3.2, c("glass", 2))
    cv.ellipse_fill(47, 19, 2.8, 2.2, c("teal", 4))
    cv.px(46, 18, c("white", 6))
    cv.px(47, 19, c("yellow", 5))
    # Twin iron quadrantal compensating spheres on left/right of binnacle
    cv.ellipse_fill(40, 19, 2.0, 2.0, c("red", 3))
    cv.px(39, 18, c("red", 5))
    cv.ellipse_fill(54, 19, 2.0, 2.0, c("teal", 3))
    cv.px(53, 18, c("teal", 5))

    # Dual Engine Telegraph / Altitude Throttle Levers (x=34..41, y=22..37)
    cv.outline_box(34, 28, 41, 38, c("steel", 2), c("steel", 0), hi=c("steel", 5))
    cv.rect(35, 26, 40, 29, c("yellow", 4))
    # Left lever (forward-up, red grip) & right lever (angled, cyan grip)
    draw_line(cv, 36, 27, 34, 19, c("steel", 5))
    cv.rect(33, 17, 36, 20, c("red", 4))
    cv.px(33, 17, c("red", 5))
    draw_line(cv, 39, 27, 41, 20, c("steel", 5))
    cv.rect(40, 18, 43, 21, c("teal", 4))
    cv.px(40, 18, c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 4. si-f18-in-aether-engine-core (tall_furniture, 4x4 = 64x64)
# ---------------------------------------------------------------------------
def build_aether_engine_core() -> Canvas:
    cv = Canvas(4, 4)
    ground_shadow_ellipse(cv, 33, 58, 27, 4.5)

    # 1) Heavy Octagonal Steel & Brass Engine Base (x=7..57, y=44..60)
    for y in range(44, 53):
        inset = max(0, (48 - y) * 2) if y < 48 else 0
        cv.hline(8 + inset, 56 - inset, y, c("steel", 4 if y < 48 else 3))
        if y == 44:
            cv.hline(8 + inset, 56 - inset, y, c("steel", 1))
        elif y == 45:
            cv.hline(9 + inset, 55 - inset, y, c("steel", 5))
    # Glowing cyan floor intake ring on top of base
    ellipse_ring(cv, 32, 48, 17, 4.2, c("yellow", 5), c("yellow", 3), c("orange", 2), thickness=1.5)
    # Front heavy steel skirt with brass vents (y=52..60)
    cv.outline_box(8, 52, 56, 60, c("steel", 2), c("steel", 0), hi=c("yellow", 4))
    for vx in (13, 24, 37, 48):
        cv.rect(vx, 54, vx + 5, 58, c("teal", 2))
        cv.hline(vx, vx + 5, 55, c("teal", 4))
        cv.px(vx - 2, 55, c("yellow", 4))

    # 2) Left & Right Curved Copper Manifold Pipes (x=9..21 and x=43..55, y=13..50)
    for side, px0 in ((-1, 12), (1, 51)):
        # Vertical copper column
        x_l = px0 - 2
        cv.rect(x_l, 15, x_l + 5, 49, c("orange", 3))
        cv.vline(x_l, 15, 49, c("orange", 1))
        cv.vline(x_l + 1, 15, 49, c("orange", 5 if side == -1 else 4))
        cv.vline(x_l + 4, 15, 49, c("orange", 1))
        # Top & bottom elbow bends into core
        if side == -1:
            cv.rect(x_l + 2, 13, 23, 18, c("orange", 3))
            cv.hline(x_l + 2, 23, 13, c("orange", 1))
            cv.hline(x_l + 2, 23, 14, c("orange", 5))
            cv.rect(x_l + 2, 42, 23, 46, c("orange", 3))
        else:
            cv.rect(41, 13, x_l + 3, 18, c("orange", 3))
            cv.hline(41, x_l + 3, 13, c("orange", 1))
            cv.hline(41, x_l + 3, 14, c("orange", 4))
            cv.rect(41, 42, x_l + 3, 46, c("orange", 3))
        # Brass pipe flange collars
        for fy in (21, 31, 40):
            cv.rect(x_l - 1, fy, x_l + 6, fy + 2, c("yellow", 4))
            cv.hline(x_l - 1, x_l + 6, fy + 2, c("yellow", 1))
        # Round pressure gauge mounted on pipe (y=26)
        gx = x_l - 2 if side == -1 else x_l + 6
        cv.ellipse_fill(gx, 27, 3.2, 3.2, c("yellow", 2))
        cv.ellipse_fill(gx, 27, 2.2, 2.2, c("white", 6))
        cv.px(gx, 27, c("red", 4))
        cv.px(gx + side, 26, c("red", 3))

    # 3) Central Glass Containment Cylinder (x=21..43, y=10..48)
    cv.outline_box(21, 11, 43, 48, c("glass", 2), c("glass", 0))
    cv.rect(23, 12, 41, 47, c("teal", 1))
    cv.rect(25, 12, 39, 47, c("teal", 2))

    # Hovering Faceted Cyan Levitation Crystal Spire inside cylinder (cx=32, y=16..42)
    for y in range(16, 43):
        if y < 23:
            hw = int((y - 15) * 1.1)
        elif y > 35:
            hw = int((43 - y) * 1.1)
        else:
            hw = 8
        for dx in range(-hw, hw + 1):
            x = 32 + dx
            if abs(dx) == hw:
                col = c("teal", 3)
            elif dx < -2:
                col = c("teal", 5)
            elif dx <= 1:
                col = c("white", 6) if (abs(dx) <= 1 and 22 <= y <= 34) else c("teal", 5)
            elif dx <= 4:
                col = c("teal", 4)
            else:
                col = c("teal", 3)
            cv.px(x, y, col)
    # Floating energy motes & glass specular highlight streaks
    for mx, my in ((25, 19), (38, 22), (24, 34), (39, 37), (27, 43), (36, 15)):
        cv.px(mx, my, c("white", 6))
    cv.vline(23, 14, 44, c("glass", 6))
    cv.vline(24, 16, 32, c("glass", 5))
    cv.vline(40, 15, 44, c("glass", 4))

    # 4) Brass Gyroscopic Containment Rings & Crown Dome
    for ry_c in (23, 35):
        # Front half of brass containment ring wrapping cylinder
        for x in range(17, 47):
            dy = int(round(math.sqrt(max(0.0, 1.0 - ((x - 32) / 15.0) ** 2)) * 3.2))
            yy = ry_c + dy
            cv.px(x, yy - 1, c("yellow", 5 if x < 34 else 4))
            cv.px(x, yy, c("yellow", 3 if x < 34 else 2))
            cv.px(x, yy + 1, c("yellow", 1))
        cv.rect(16, ry_c - 1, 19, ry_c + 2, c("yellow", 4))
        cv.rect(45, ry_c - 1, 48, ry_c + 2, c("yellow", 2))

    # Top Brass Dome Cap & Finial (x=19..45, y=3..13)
    cv.ellipse_fill(32, 10, 13.0, 5.0, c("yellow", 1))
    cv.ellipse_fill(32, 10, 12.0, 4.0, c("yellow", 4))
    cv.ellipse_fill(30, 9, 7.0, 2.2, c("yellow", 5))
    cv.hline(19, 45, 11, c("yellow", 5))
    cv.hline(19, 45, 12, c("orange", 2))
    # Top lightning/aether spire finial
    cv.rect(30, 3, 34, 7, c("yellow", 4))
    draw_aether_gem(cv, 32, 4, r=2, ramp="teal")
    return cv


# ---------------------------------------------------------------------------
# 5. si-f18-in-starchart-holo-table (low_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_starchart_holo_table() -> Canvas:
    cv = Canvas(4, 3)
    ground_shadow_ellipse(cv, 33, 42, 26, 4.5)

    # 1) Fluted White Marble & Gold Pedestal Base (x=14..50, y=31..44)
    cv.ellipse_fill(32, 41, 18.0, 3.8, c("white", 1))
    cv.ellipse_fill(32, 40, 17.0, 3.2, c("white", 4))
    cv.ellipse_fill(32, 39, 15.0, 2.4, c("yellow", 4))
    cv.rect(18, 31, 46, 40, c("white", 3))
    for px in range(20, 45, 4):
        cv.vline(px, 32, 39, c("white", 5 if px < 34 else 4))
        cv.vline(px + 1, 32, 39, c("white", 2))
    cv.hline(17, 47, 32, c("yellow", 3))
    cv.hline(17, 47, 39, c("yellow", 2))

    # 2) Wide 3/4 Octagonal/Elliptical White Marble & Brass Astrolabe Tabletop (y=13..33)
    # Front brass skirt thickness
    cv.ellipse_fill(32, 25, 27.5, 9.5, c("white", 0))
    cv.ellipse_fill(32, 24, 27.0, 9.0, c("white", 3))
    # Upper lit white marble rim
    cv.ellipse_fill(32, 22, 27.0, 8.8, c("white", 5))
    cv.ellipse_fill(30, 21, 23.0, 7.2, c("white", 6))
    # Gilded astrolabe degree bezel
    ellipse_ring(cv, 32, 22, 24.0, 7.6, c("yellow", 5), c("yellow", 4), c("yellow", 2), thickness=1.6)
    # Cardinal brass compass lugs on rim
    for lx, ly in ((32, 14), (32, 30), (7, 22), (57, 22)):
        cv.rect(lx - 1, ly - 1, lx + 2, ly + 2, c("yellow", 5))

    # 3) Recessed Dark Celestial Projector Basin (cx=32, cy=22, rx=21, ry=6.2)
    cv.ellipse_fill(32, 22, 21.5, 6.2, c("navy", 0))
    cv.ellipse_fill(32, 22, 20.2, 5.5, c("navy", 1))
    ellipse_ring(cv, 32, 22, 15.0, 4.0, c("blue", 3), c("blue", 2), c("navy", 2), thickness=1.0)
    ellipse_ring(cv, 32, 22, 9.0, 2.5, c("teal", 3), c("blue", 3), c("blue", 2), thickness=1.0)

    # 4) Luminous Holographic Sky-Island Archipelago & Constellation Map (rising to y=5..24)
    # Subtle vertical cyan projection rays rising from basin
    for rx in (19, 25, 31, 33, 39, 45):
        for ry in range(11, 23, 2):
            cv.px(rx, ry, c("blue", 4 if ry > 16 else 3))

    # Central Grand Floating Sanctum Island hologram (cx=32, cy=13)
    cv.ellipse_fill(32, 14, 6.5, 2.2, c("teal", 4))
    cv.ellipse_fill(32, 13, 5.2, 1.8, c("teal", 5))
    # Inverted floating rock spire underneath island
    for dy in range(1, 6):
        hw = max(0, 5 - dy)
        cv.hline(32 - hw, 32 + hw + 1, 14 + dy, c("blue", 4 if dy < 3 else 3))
    # Tiny glowing white/cyan sanctum spire atop central island
    cv.vline(32, 7, 13, c("white", 6))
    cv.vline(31, 9, 13, c("teal", 5))
    cv.vline(33, 10, 13, c("blue", 5))
    cv.px(32, 6, c("yellow", 5))

    # Left & Right Smaller Floating Sky-Islets
    for icx, icy, irx in ((18, 17, 3.8), (45, 15, 4.2), (24, 21, 2.8), (40, 22, 2.8)):
        cv.ellipse_fill(icx, icy, irx, 1.4, c("teal", 5))
        cv.hline(int(icx - irx + 1), int(icx + irx), icy + 1, c("blue", 4))
        cv.px(icx, icy + 2, c("blue", 3))
        cv.px(icx, icy - 1, c("white", 6))

    # Golden Constellation Nodes & Dotted Airship Route Vectors
    stars = [(14, 11), (22, 8), (32, 6), (42, 9), (50, 12), (18, 17), (45, 15)]
    draw_line(cv, 18, 16, 31, 12, c("yellow", 4))
    draw_line(cv, 33, 12, 45, 14, c("yellow", 4))
    for sx, sy in stars:
        cv.px(sx, sy, c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 6. si-f18-in-levitating-candelabra (tall_furniture, 2x3 = 32x48)
# ---------------------------------------------------------------------------
def build_levitating_candelabra() -> Canvas:
    cv = Canvas(2, 3)
    ground_shadow_ellipse(cv, 17, 44, 10, 2.8)

    # 1) Stepped White Marble & Gold Base (x=7..25, y=38..45)
    cv.outline_box(7, 42, 25, 45, c("white", 4), c("white", 0), hi=c("white", 6))
    cv.outline_box(9, 39, 23, 43, c("yellow", 3), c("yellow", 0), hi=c("yellow", 5))
    cv.rect(12, 36, 20, 40, c("white", 5))
    cv.hline(12, 20, 36, c("yellow", 4))

    # 2) Slender Fluted Golden Stand & Ornate Ring Cradle (y=16..37)
    cv.vline(14, 24, 37, c("yellow", 1))
    cv.vline(15, 24, 37, c("yellow", 5))
    cv.vline(16, 24, 37, c("yellow", 3))
    cv.vline(17, 24, 37, c("orange", 2))
    # Central golden torus ring + upturned crescent arms
    ellipse_ring(cv, 16, 22, 6.2, 5.5, c("yellow", 5), c("yellow", 4), c("orange", 2), thickness=1.5)
    draw_aether_gem(cv, 16, 22, r=1, ramp="teal")
    # Sweeping left & right golden arms (x=4..28, y=17..23)
    for side in (-1, 1):
        for dx in range(5, 12):
            ax = 16 + side * dx
            ay = 23 - ((dx - 5) ** 2) // 7
            cv.px(ax, ay, c("yellow", 5 if side == -1 or dx > 9 else 3))
            cv.px(ax, ay + 1, c("orange", 2))
        # Small golden magnetic dish under outer hovering flames (no physical contact!)
        cx_arm = 16 + side * 10
        cv.hline(cx_arm - 2, cx_arm + 3, 18, c("yellow", 5))
        cv.hline(cx_arm - 1, cx_arm + 2, 19, c("yellow", 2))
    # Center top dish at y=15
    cv.hline(13, 19, 15, c("yellow", 5))
    cv.hline(14, 18, 16, c("yellow", 2))

    # 3) Three Hovering Crystal Prisms & Cyan/Amber Flames (clear air gap!)
    # Positions: left (6, 12), center-high (16, 8), right (26, 12)
    for fx, fy in ((6, 12), (16, 8), (26, 12)):
        # Floating cyan crystal prism base
        cv.px(fx, fy + 2, c("teal", 2))
        cv.hline(fx - 1, fx + 2, fy + 1, c("teal", 4))
        cv.hline(fx - 2, fx + 3, fy, c("teal", 5))
        cv.px(fx - 2, fy, c("teal", 3))
        cv.px(fx + 2, fy, c("teal", 2))
        cv.px(fx, fy, c("white", 6))
        # Amber-gold & cyan magical flame rising above crystal
        cv.hline(fx - 1, fx + 2, fy - 1, c("yellow", 5))
        cv.hline(fx - 1, fx + 2, fy - 2, c("yellow", 4))
        cv.px(fx, fy - 2, c("white", 6))
        cv.px(fx, fy - 3, c("orange", 4))
        cv.px(fx, fy - 4, c("yellow", 5))
        # Tiny levitation spark motes in air gap
        cv.px(fx - 2, fy + 3, c("teal", 5))
        cv.px(fx + 2, fy - 3, c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 7. si-f18-in-sun-hierophant-throne (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_sun_hierophant_throne() -> Canvas:
    cv = Canvas(3, 3)
    ground_shadow_ellipse(cv, 25, 44, 20, 3.5)

    # 1) Two-Step White Marble & Gold Sanctuary Dais + Azure Runner (x=4..44, y=35..45)
    cv.outline_box(4, 40, 44, 45, c("white", 4), c("white", 0), hi=c("white", 6))
    cv.outline_box(7, 35, 41, 41, c("white", 5), c("white", 1), hi=c("white", 6))
    cv.hline(5, 43, 40, c("yellow", 4))
    cv.hline(8, 40, 35, c("yellow", 4))
    # Royal azure carpet runner cascading down center steps
    cv.rect(17, 35, 31, 45, c("blue", 3))
    cv.vline(17, 35, 45, c("yellow", 4))
    cv.vline(30, 35, 45, c("yellow", 3))
    cv.hline(18, 30, 39, c("blue", 4))
    cv.hline(18, 30, 44, c("yellow", 4))

    # 2) Grand Golden Angel/Eagle Wings Flanking Backrest (y=8..29)
    draw_wing_pair(cv, 24, 10, span=19, height=16, ramp="yellow")

    # 3) High Sculpted White Marble & Gold Throne Backrest + Sun Halo (x=13..35, y=4..35)
    # Radiant golden sun-disc halo behind crown
    cv.ellipse_fill(24, 9, 7.2, 6.5, c("yellow", 2))
    cv.ellipse_fill(24, 9, 5.8, 5.2, c("yellow", 5))
    for sx, sy in ((24, 1), (17, 4), (31, 4), (15, 9), (33, 9)):
        cv.px(sx, sy, c("yellow", 5))
        cv.px(sx, sy + 1, c("orange", 4))

    # White marble throne frame
    cv.outline_box(13, 8, 35, 35, c("white", 5), c("white", 0), hi=c("white", 6))
    cv.vline(14, 9, 34, c("yellow", 4))
    cv.vline(33, 9, 34, c("yellow", 3))
    # Tufted azure velvet backrest interior
    cv.outline_box(16, 11, 32, 27, c("blue", 3), c("navy", 1), hi=c("blue", 5))
    for ty in (15, 20):
        for tx in (20, 24, 28):
            cv.px(tx, ty, c("navy", 1))
            cv.px(tx, ty - 1, c("yellow", 4))
    # Cyan sun-gem on crest
    draw_aether_gem(cv, 24, 8, r=2, ramp="teal")

    # 4) 3/4 Plush Azure Velvet Seat & Sculpted Marble-Gold Armrests (y=24..37)
    # Seat cushion top plane (y=26..32) + front apron (y=32..36)
    cv.rect(15, 26, 33, 32, c("blue", 4))
    cv.hline(15, 33, 26, c("blue", 5))
    cv.rect(15, 32, 33, 36, c("blue", 2))
    cv.hline(15, 33, 32, c("yellow", 4))
    cv.hline(15, 33, 35, c("navy", 0))

    # Left & right sculpted armrests with golden lion/eagle finials
    for ax0 in (11, 32):
        cv.outline_box(ax0, 23, ax0 + 5, 37, c("white", 5), c("white", 0), hi=c("white", 6))
        cv.rect(ax0, 23, ax0 + 5, 26, c("yellow", 4))
        cv.px(ax0 + 1, 23, c("yellow", 5))
        cv.rect(ax0 + 1, 35, ax0 + 4, 37, c("yellow", 3))
    return cv


# ---------------------------------------------------------------------------
# 8. si-f18-in-winged-lectern-altar (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_winged_lectern_altar() -> Canvas:
    cv = Canvas(3, 3)
    ground_shadow_ellipse(cv, 25, 43, 17, 3.2)

    # 1) Stepped White Marble & Gold Sanctuary Plinth (x=9..39, y=33..44)
    cv.outline_box(9, 40, 39, 44, c("white", 4), c("white", 0), hi=c("white", 6))
    cv.outline_box(12, 35, 36, 41, c("white", 5), c("white", 1), hi=c("white", 6))
    cv.hline(10, 38, 40, c("yellow", 4))
    cv.hline(13, 35, 35, c("yellow", 4))

    # Fluted marble pillar with azure front inlay (x=16..32, y=22..36)
    cv.outline_box(16, 22, 32, 36, c("white", 4), c("white", 0), hi=c("white", 6))
    cv.outline_box(20, 24, 28, 34, c("blue", 3), c("yellow", 2), hi=c("blue", 4))
    cv.vline(24, 25, 33, c("yellow", 4))

    # 2) Sculpted Golden Eagle / Outspread Wings Lectern Support (y=14..26)
    draw_wing_pair(cv, 24, 15, span=17, height=10, ramp="yellow")
    # Golden eagle breast & head peeking under desk lip
    cv.ellipse_fill(24, 21, 4.2, 3.5, c("yellow", 4))
    cv.px(23, 19, c("yellow", 5))
    cv.px(24, 20, c("orange", 4))

    # 3) Slanted 3/4 Gilded Marble Reading Desk & Illuminated Sky-Codex (x=9..39, y=7..20)
    # Slanted desk board
    for y in range(7, 20):
        x0 = 11 - (y - 7) // 5
        x1 = 37 + (y - 7) // 5
        cv.hline(x0, x1, y, c("yellow", 4 if y < 12 else 3))
        cv.px(x0, y, c("yellow", 1))
        cv.px(x1 - 1, y, c("yellow", 1))
    cv.hline(9, 39, 18, c("yellow", 5))
    cv.hline(9, 39, 19, c("orange", 1))

    # Open Royal-Blue & Parchment Sky-Codex (x=12..36, y=8..18)
    cv.outline_box(12, 8, 36, 18, c("cream", 6), c("blue", 1))
    # Left page (x=13..24) & Right page (x=24..35) with center spine crease
    cv.rect(13, 9, 24, 17, c("white", 6))
    cv.rect(25, 9, 35, 17, c("cream", 5))
    cv.vline(24, 8, 18, c("cream", 2))
    cv.hline(13, 24, 16, c("cream", 4))
    cv.hline(25, 35, 16, c("cream", 3))
    # Left page: azure & gold illuminated sun-mandala
    cv.rect(16, 11, 21, 15, c("blue", 4))
    cv.px(18, 12, c("yellow", 5))
    cv.px(18, 13, c("teal", 5))
    cv.hline(15, 22, 10, c("yellow", 4))
    # Right page: neat ink scripture rows
    for ly in (10, 12, 14):
        cv.hline(26, 33, ly, c("navy", 2))
    cv.px(26, 10, c("red", 4))

    # Trailing cyan & gold bookmark ribbon hanging over front ledge (x=23..26, y=18..27)
    cv.rect(23, 18, 26, 26, c("teal", 4))
    cv.vline(23, 18, 26, c("yellow", 4))
    cv.px(23, 26, c("yellow", 5))
    cv.px(25, 26, c("teal", 5))
    return cv


# ---------------------------------------------------------------------------
# 9. si-f18-in-clouddown-canopy-bed (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_clouddown_canopy_bed() -> Canvas:
    cv = Canvas(4, 3)
    ground_shadow_ellipse(cv, 33, 44, 28, 3.8)

    # 1) Rear Posts & Winged White-Gold Headboard (x=8..56, y=10..25)
    cv.outline_box(10, 12, 54, 24, c("white", 5), c("white", 0), hi=c("white", 6))
    cv.outline_box(14, 14, 50, 22, c("blue", 3), c("yellow", 3), hi=c("blue", 4))
    draw_wing_pair(cv, 32, 14, span=10, height=6, ramp="yellow")
    draw_aether_gem(cv, 32, 16, r=1, ramp="teal")

    # 2) Plump Fluffy Cloud-Down Mattress, Pillows & Sky-Blue Throw (x=8..56, y=20..44)
    # White & gold bedstead frame + feet (y=38..45)
    cv.outline_box(7, 38, 57, 43, c("white", 4), c("white", 0), hi=c("yellow", 4))
    for fx in (7, 54):
        cv.rect(fx, 42, fx + 3, 45, c("yellow", 3))
        cv.px(fx, 44, c("yellow", 1))

    # Fluffy cloud-quilt top surface (y=21..39)
    cv.outline_box(8, 21, 56, 39, c("white", 6), c("coolwhite", 1))
    # Twin cloud-soft pillows near headboard (y=20..25)
    for px0 in (13, 35):
        cv.ellipse_fill(px0 + 8, 22, 8.2, 2.8, c("coolwhite", 2))
        cv.ellipse_fill(px0 + 8, 21, 7.5, 2.3, c("white", 6))
        cv.hline(px0 + 3, px0 + 13, 23, c("yellow", 4))

    # Cloud-puff quilted tuft dimples across white comforter (y=25..32)
    for qy in (26, 30):
        for qx in range(15, 52, 8):
            cv.px(qx, qy, c("coolwhite", 3))
            cv.px(qx + 1, qy, c("coolwhite", 4))
            cv.px(qx, qy - 1, c("white", 6))

    # Sky-blue silk foot runner blanket with golden star trim (y=32..39)
    cv.rect(9, 32, 55, 38, c("blue", 4))
    cv.hline(9, 55, 32, c("yellow", 4))
    cv.hline(9, 55, 33, c("blue", 5))
    cv.hline(9, 55, 37, c("blue", 2))
    for sx in range(14, 52, 9):
        cv.px(sx, 35, c("yellow", 5))

    # 3) Four Tall White-and-Gold Canopy Posts & Sheer Sky-Blue Silk Drapes
    for px0 in (6, 55):
        cv.rect(px0, 4, px0 + 3, 45, c("white", 5))
        cv.vline(px0, 4, 45, c("white", 1))
        cv.vline(px0 + 2, 4, 45, c("white", 3))
        # Golden post rings & top finial
        for ry in (15, 28, 39):
            cv.hline(px0, px0 + 3, ry, c("yellow", 4))
        cv.rect(px0, 2, px0 + 3, 5, c("yellow", 5))
        cv.px(px0 + 1, 1, c("yellow", 4))

    # Sheer sky-blue silk curtains gathered at left & right posts (y=11..38)
    for side, cx0 in ((-1, 9), (1, 51)):
        for dy in range(26):
            w = 5 if dy < 10 else (3 if dy < 16 else 4)
            xx = cx0 if side == -1 else (55 - w)
            for dx in range(w):
                col = c("glass", 6) if dx % 2 == 0 else c("blue", 4 if dy < 18 else 3)
                cv.px(xx + dx, 12 + dy, col)
        # Golden tie-back sash at y=25
        tx = 8 if side == -1 else 52
        cv.rect(tx, 25, tx + 4, 27, c("yellow", 4))

    # 4) 3/4 Upper Canopy Frame & Scalloped Sky-Silk Valance (x=6..58, y=3..14)
    # Airy sky-blue canopy roof top plane (y=4..10)
    cv.outline_box(8, 4, 56, 10, c("glass", 5), c("yellow", 2), hi=c("glass", 6))
    for cx_rib in (20, 32, 44):
        cv.vline(cx_rib, 5, 9, c("white", 6))
    # Gilded front canopy cornice + scalloped sky-blue valance (y=9..14)
    cv.hline(6, 58, 9, c("yellow", 5))
    cv.hline(6, 58, 10, c("yellow", 3))
    for x in range(8, 56):
        drop = 2 + int(abs(((x - 8) % 8) - 4) < 2)
        for vy in range(11, 11 + drop):
            cv.px(x, vy, c("blue", 4 if vy == 11 else 5))
        cv.px(x, 11 + drop, c("yellow", 4))
    return cv


# ---------------------------------------------------------------------------
# 10. si-f18-in-crew-hammock-bunk (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_crew_hammock_bunk() -> Canvas:
    cv = Canvas(3, 3)
    ground_shadow_ellipse(cv, 25, 44, 21, 3.2)

    # 1) Rear Mahogany Posts & Crossbeams (x=6..42, y=5..42)
    for rx0 in (8, 37):
        cv.outline_box(rx0, 5, rx0 + 3, 41, c("darkwood", 3), c("darkwood", 0), hi=c("floorwood", 2))
    cv.outline_box(8, 6, 40, 9, c("darkwood", 3), c("darkwood", 0), hi=c("floorwood", 3))
    cv.outline_box(8, 37, 40, 40, c("darkwood", 2), c("darkwood", 0))

    # 2) Sea Chest & Coiled Rope Beneath Lower Bunk (x=14..35, y=33..44)
    cv.outline_box(15, 34, 32, 44, c("cedar", 3), c("darkwood", 0), hi=c("cedar", 5))
    cv.hline(15, 32, 38, c("darkwood", 1))
    for bx in (16, 30):
        cv.vline(bx, 34, 44, c("yellow", 3))
    cv.rect(22, 37, 25, 40, c("yellow", 4))
    # Coiled deck rope beside chest (x=34..40, y=39..44)
    cv.ellipse_fill(36, 42, 3.2, 1.8, c("straw", 2))
    cv.ellipse_fill(36, 41, 2.4, 1.2, c("straw", 4))

    # 3) Two Slung Canvas Hammocks (Upper y=9..21, Lower y=22..34)
    for hy_top in (10, 23):
        # Rope clews radiating from brass post rings at (7, hy_top+1) and (40, hy_top+1)
        draw_line(cv, 7, hy_top + 1, 13, hy_top + 3, c("straw", 4))
        draw_line(cv, 7, hy_top + 2, 13, hy_top + 6, c("straw", 3))
        draw_line(cv, 40, hy_top + 1, 34, hy_top + 3, c("straw", 4))
        draw_line(cv, 40, hy_top + 2, 34, hy_top + 6, c("straw", 3))

        # Catenary slung cream canvas hammock body (x=12..36)
        for x in range(12, 36):
            t = (x - 23.5) / 12.0
            sag = int(round((1.0 - t * t) * 3.6))
            y_rim = hy_top + 2 + sag // 2
            y_bot = hy_top + 6 + sag
            for y in range(y_rim, y_bot + 1):
                if y == y_bot:
                    col = c("cream", 2)
                elif y == y_rim:
                    col = c("cream", 6)
                elif 18 <= x <= 31 and y <= y_rim + 3:
                    # Sky-blue & navy striped crew blanket inside hammock
                    col = c("blue", 4 if (x // 3) % 2 == 0 else 2)
                    if y == y_rim + 1:
                        col = c("blue", 5)
                else:
                    col = c("cream", 4 if y < y_bot - 1 else 3)
                cv.px(x, y, col)
        # Plump white pillow at left head of hammock (x=13..18)
        cv.ellipse_fill(16, hy_top + 3, 2.8, 1.8, c("white", 6))
        cv.hline(14, 18, hy_top + 4, c("coolwhite", 3))

    # 4) Front Mahogany Timber Posts & Brass Brackets (x=4..7 and x=41..44, y=7..45)
    for fx0 in (4, 41):
        cv.outline_box(fx0, 7, fx0 + 4, 45, c("floorwood", 2), c("darkwood", 0), hi=c("floorwood", 4))
        cv.vline(fx0 + 1, 8, 44, c("floorwood", 3))
        # Brass post cap + hammock hook rings + corner brackets
        cv.rect(fx0, 7, fx0 + 4, 9, c("yellow", 4))
        cv.px(fx0 + 1, 7, c("yellow", 5))
        for ry in (11, 24, 43):
            cv.rect(fx0, ry, fx0 + 4, ry + 2, c("yellow", 3))
            cv.px(fx0 + (3 if fx0 == 4 else 0), ry, c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 11. si-f18-in-skytavern-brass-bar (low_furniture, 4x2 = 64x32)
# ---------------------------------------------------------------------------
def build_skytavern_brass_bar() -> Canvas:
    cv = Canvas(4, 2)
    ground_shadow_ellipse(cv, 33, 28, 29, 3.0)

    # 1) Chamfered 3/4 Mahogany Bar Body (x=4..60, y=7..28)
    # Top polished mahogany counter surface (y=7..16) with chamfered front corners
    for y in range(7, 17):
        chamfer = max(0, y - 13) * 2
        x0, x1 = 4 + chamfer, 60 - chamfer
        cv.hline(x0, x1, y, c("floorwood", 4 if y < 12 else 3))
        if y == 7:
            cv.hline(x0, x1, y, c("yellow", 4))
        elif y == 8:
            cv.hline(x0 + 1, x1 - 1, y, c("floorwood", 5))
        elif y == 15:
            cv.hline(x0, x1, y, c("yellow", 5))
        elif y == 16:
            cv.hline(x0, x1, y, c("yellow", 2))
    # Recessed inner bar work-trough strip
    cv.hline(8, 56, 9, c("darkwood", 2))

    # 2) Front Paneled Mahogany Facade + Brass Porthole Medallions (y=17..27)
    cv.outline_box(8, 17, 56, 27, c("darkwood", 2), c("darkwood", 0))
    # Angled side wings (x=4..8 and x=56..60)
    cv.outline_box(4, 14, 9, 26, c("floorwood", 2), c("darkwood", 0), hi=c("floorwood", 3))
    cv.outline_box(55, 14, 60, 26, c("darkwood", 2), c("darkwood", 0), hi=c("floorwood", 2))

    for bx in (16, 32, 48):
        cv.outline_box(bx - 6, 18, bx + 6, 25, c("floorwood", 2), c("darkwood", 1), hi=c("floorwood", 3))
        # Brass porthole emblem inside each panel
        cv.ellipse_fill(bx, 21, 2.2, 2.2, c("yellow", 3))
        cv.px(bx, 21, c("teal", 4))
        cv.px(bx - 1, 20, c("yellow", 5))

    # Gleaming Brass Foot-Rail along bottom front (y=26..28)
    cv.hline(6, 58, 26, c("yellow", 5))
    cv.hline(6, 58, 27, c("orange", 2))
    for sx in (10, 24, 40, 54):
        cv.vline(sx, 25, 29, c("yellow", 3))

    # 3) Azure Sky-Liqueur Bottles, Brass Draft Tap & Frosted Mugs on Bar Top
    # Brass twin draft tap tower at center (x=29..35, y=2..12)
    cv.outline_box(30, 5, 34, 13, c("yellow", 4), c("yellow", 1), hi=c("yellow", 5))
    cv.hline(28, 36, 5, c("yellow", 5))
    cv.vline(29, 3, 6, c("teal", 4))
    cv.vline(34, 3, 6, c("blue", 4))
    cv.px(29, 2, c("white", 6))
    cv.px(34, 2, c("white", 6))

    # Glowing azure & cyan liqueur bottles on left (x=11..23)
    bottles = [
        (12, "blue", 6),
        (16, "teal", 7),
        (20, "blue", 5),
    ]
    for bx, bramp, bh in bottles:
        cv.rect(bx, 13 - bh, bx + 3, 13, c(bramp, 4))
        cv.vline(bx, 13 - bh, 13, c(bramp, 5))
        cv.vline(bx + 2, 13 - bh, 13, c(bramp, 2))
        cv.px(bx + 1, 12 - bh, c("glass", 6))
        cv.px(bx + 1, 11 - bh, c("yellow", 4))

    # Frosted glass mugs with golden cloud-ale foam on right (x=41..52)
    for mx in (42, 48):
        cv.outline_box(mx, 8, mx + 4, 14, c("yellow", 4), c("glass", 2))
        cv.hline(mx, mx + 4, 8, c("white", 6))
        cv.hline(mx, mx + 4, 9, c("cream", 6))
        cv.px(mx + 4, 10, c("glass", 5))
        cv.px(mx + 4, 11, c("glass", 5))
    return cv


# ---------------------------------------------------------------------------
# 12. si-f18-in-aether-vial-cabinet (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_aether_vial_cabinet() -> Canvas:
    cv = Canvas(3, 3)
    ground_shadow_ellipse(cv, 25, 44, 19, 3.2)

    # 1) 3/4 White Marble-Lacquer & Gold Cabinet Body + Arched Crown (x=6..42, y=3..45)
    # Sculpted golden winged pediment crown (y=2..8)
    draw_wing_pair(cv, 24, 4, span=11, height=5, ramp="yellow")
    draw_aether_gem(cv, 24, 5, r=2, ramp="teal")

    # 3/4 Top slab (y=7..13)
    for y in range(7, 13):
        inset = max(0, 10 - y)
        cv.hline(6 + inset, 42 - inset, y, c("white", 6 if y < 10 else 5))
    cv.hline(9, 39, 7, c("white", 1))
    cv.hline(6, 42, 11, c("yellow", 5))
    cv.hline(6, 42, 12, c("yellow", 2))

    # Main upper display frame (x=7..41, y=13..35)
    cv.outline_box(7, 13, 41, 35, c("white", 5), c("white", 0), hi=c("white", 6))
    cv.vline(8, 13, 35, c("yellow", 4))
    cv.vline(39, 13, 35, c("yellow", 3))

    # Twin dark glass display bays (left x=10..23, right x=25..38)
    for gx0, gx1 in ((10, 23), (25, 38)):
        cv.outline_box(gx0, 14, gx1, 34, c("glass", 1), c("yellow", 2))
        # Shelves at y=20 and y=27
        cv.hline(gx0 + 1, gx1 - 1, 20, c("yellow", 3))
        cv.hline(gx0 + 1, gx1 - 1, 27, c("yellow", 3))

        # Glowing crystal potion flasks on all 3 shelves!
        shelf_specs = [
            (19, [("teal", 4), ("pink", 4), ("yellow", 4)]),
            (26, [("pink", 5), ("teal", 5), ("blue", 4)]),
            (33, [("yellow", 5), ("teal", 4), ("pink", 4)]),
        ]
        for sy_base, flasks in shelf_specs:
            for idx, (framp, fh) in enumerate(flasks):
                fx = gx0 + 2 + idx * 4
                # Bulbous glowing potion body
                cv.rect(fx, sy_base - fh + 1, fx + 3, sy_base, c(framp, 4))
                cv.px(fx, sy_base - fh + 2, c(framp, 5))
                cv.px(fx + 1, sy_base - fh + 2, c("white", 6))
                cv.px(fx + 2, sy_base - 1, c(framp, 2))
                # Cork/gold neck
                cv.px(fx + 1, sy_base - fh, c("yellow", 5))

        # Crisp diagonal glass reflection streak across cabinet door
        draw_line(cv, gx0 + 2, 16, gx0 + 5, 19, c("glass", 6))
        draw_line(cv, gx0 + 6, 22, gx0 + 9, 25, c("glass", 5))

    # Center golden mullion + brass door handles
    cv.vline(23, 14, 34, c("white", 5))
    cv.vline(24, 14, 34, c("yellow", 4))
    cv.px(22, 24, c("yellow", 5))
    cv.px(25, 24, c("yellow", 5))

    # 2) Lower White & Gold Apothecary Drawer Base + Cabriole Feet (x=6..42, y=35..45)
    cv.outline_box(6, 35, 42, 43, c("white", 4), c("white", 0), hi=c("yellow", 4))
    for dx0 in (9, 25):
        cv.outline_box(dx0, 37, dx0 + 14, 41, c("white", 5), c("white", 2), hi=c("white", 6))
        cv.hline(dx0 + 5, dx0 + 9, 39, c("yellow", 4))
    for fx in (7, 38):
        cv.rect(fx, 43, fx + 3, 45, c("yellow", 3))
        cv.px(fx, 44, c("yellow", 1))
    return cv


# ---------------------------------------------------------------------------
# 13. si-f18-in-golden-wind-harp (tall_furniture, 2x3 = 32x48)
# ---------------------------------------------------------------------------
def build_golden_wind_harp() -> Canvas:
    cv = Canvas(2, 3)
    ground_shadow_ellipse(cv, 17, 44, 12, 2.8)

    # 1) Stepped White Marble & Gold Concert Pedestal Base (x=5..27, y=38..45)
    cv.outline_box(5, 41, 27, 45, c("white", 4), c("white", 0), hi=c("white", 6))
    cv.outline_box(7, 38, 25, 42, c("yellow", 3), c("yellow", 0), hi=c("yellow", 5))
    # Brass concert harp pedals along front base
    for px in (11, 14, 18, 21):
        cv.px(px, 43, c("yellow", 5))
        cv.px(px, 44, c("orange", 2))

    # 2) Luminous Concert Strings (drawn before frame edges so frame cleanly caps them)
    for idx, sx in enumerate(range(11, 23)):
        # Top y follows S-curve of harmonic neck; bottom y follows diagonal soundboard
        t = (sx - 11) / 11.0
        y_top = int(round(8 + math.sin(t * math.pi) * 3.5 + t * 3.0))
        y_bot = int(round(37 - t * 17.0))
        if y_bot > y_top + 1:
            if idx % 5 == 1:
                scol = c("red", 4)     # C-string
            elif idx % 5 == 3:
                scol = c("teal", 4)    # F-string
            else:
                scol = c("white", 6 if idx % 2 == 0 else 5)
            cv.vline(sx, y_top, y_bot, scol)

    # 3) Angled Diagonal Soundboard & Resonator Box on Right (x=12..26, y=15..39)
    for t_step in range(24):
        sy = 38 - t_step
        sx = 12 + (t_step * 12) // 23
        cv.rect(sx, sy, sx + 4, sy + 2, c("orange", 3))
        cv.px(sx, sy, c("yellow", 5))
        cv.px(sx + 1, sy, c("yellow", 4))
        cv.px(sx + 3, sy, c("orange", 1))

    # 4) Tall Fluted Golden Forepillar on Left + Angel-Wing Crown (x=6..12, y=4..39)
    cv.vline(7, 7, 39, c("yellow", 1))
    cv.vline(8, 7, 39, c("yellow", 5))
    cv.vline(9, 7, 39, c("yellow", 4))
    cv.vline(10, 7, 39, c("orange", 2))
    for ry in (14, 24, 34):
        cv.hline(7, 11, ry, c("yellow", 5))

    # S-Curved Harmonic Neck across top (x=9..26, y=6..16)
    for sx in range(9, 26):
        t = (sx - 9) / 16.0
        ny = int(round(7 + math.sin(t * math.pi) * 3.2 + t * 4.5))
        cv.px(sx, ny - 1, c("yellow", 1))
        cv.px(sx, ny, c("yellow", 5))
        cv.px(sx, ny + 1, c("yellow", 3))
        cv.px(sx, ny + 2, c("orange", 2))

    # Sculpted Golden Wing Finial & Sky-Gem at Pillar Crown (x=4..14, y=3..11)
    for dy in range(7):
        w = max(2, 7 - dy)
        cv.hline(9 - w, 10, 3 + dy, c("yellow", 5 if dy < 3 else 4))
        cv.px(9 - w, 3 + dy, c("orange", 2))
    draw_aether_gem(cv, 9, 7, r=1, ramp="teal")
    return cv


# ---------------------------------------------------------------------------
# 14. si-f18-in-observatory-window-scope (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_observatory_window_scope() -> Canvas:
    cv = Canvas(3, 3)
    ground_shadow_ellipse(cv, 21, 44, 15, 3.0)
    ground_shadow_ellipse(cv, 38, 43, 7, 2.2)

    # 1) Mahogany & Brass Tripod Stand (cx=21, y=23..45)
    # Three splayed mahogany legs with brass spike feet
    legs = [(21, 24, 9, 44), (21, 24, 21, 45), (21, 24, 32, 43)]
    for x0, y0, x1, y1 in legs:
        draw_line(cv, x0 - 1, y0, x1 - 1, y1, c("darkwood", 0))
        draw_line(cv, x0, y0, x1, y1, c("floorwood", 3))
        draw_line(cv, x0 + 1, y0, x1 + 1, y1, c("darkwood", 2))
        cv.rect(x1 - 1, y1 - 1, x1 + 2, y1 + 1, c("yellow", 4))
    # Horizontal brass accessory spreader tray at y=35
    cv.hline(14, 28, 35, c("yellow", 4))
    cv.hline(15, 27, 36, c("yellow", 2))

    # Equatorial Brass Gear Mount & Counterweight Rod (x=16..27, y=17..26)
    cv.outline_box(18, 19, 25, 26, c("steel", 3), c("steel", 0), hi=c("yellow", 4))
    cv.ellipse_fill(21, 21, 3.2, 3.2, c("yellow", 3))
    cv.px(20, 20, c("yellow", 5))
    # Counterweight shaft pointing down-right
    draw_line(cv, 22, 22, 28, 29, c("steel", 4))
    cv.outline_box(25, 26, 30, 30, c("yellow", 3), c("yellow", 0), hi=c("yellow", 5))

    # 2) Polished Brass & Copper Refractor Telescope Tube Aimed Up-Right (x=7..39, y=4..25)
    # Tube axis from eyepiece (9, 23) -> objective dew-shield (36, 7)
    for step in range(36):
        t = step / 35.0
        cx = 9.0 + t * 27.0
        cy = 23.0 - t * 16.0
        # Stepped radius: narrow eyepiece -> main brass barrel -> wide copper/brass dew shield
        if t < 0.14:
            rad = 1.6
            ramp_n = "steel" if t < 0.06 else "yellow"
        elif t > 0.78:
            rad = 4.2
            ramp_n = "yellow"
        else:
            rad = 3.1
            ramp_n = "orange" if 0.44 < t < 0.54 else "yellow"
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                # Perpendicular distance across tube
                perp = (-dx * 16.0 - dy * 27.0) / 31.38
                along = (dx * 27.0 - dy * 16.0) / 31.38
                if abs(along) <= 1.2 and abs(perp) <= rad:
                    px, py = int(round(cx + dx)), int(round(cy + dy))
                    if abs(perp) >= rad - 0.85:
                        col = c(ramp_n, 1)
                    elif perp > 0.6:
                        col = c(ramp_n, 5)
                    elif perp > -0.8:
                        col = c(ramp_n, 4)
                    else:
                        col = c(ramp_n, 2)
                    cv.px(px, py, col)

    # Glowing Glass Objective Lens at upper-right mouth (cx=36, cy=7)
    cv.ellipse_fill(36, 7, 2.4, 3.6, c("glass", 3))
    cv.ellipse_fill(36, 7, 1.6, 2.6, c("teal", 4))
    cv.px(35, 6, c("white", 6))
    cv.px(36, 6, c("glass", 6))

    # Small parallel Brass Finder Scope mounted above main barrel
    draw_line(cv, 15, 15, 26, 8, c("yellow", 5))
    draw_line(cv, 15, 16, 26, 9, c("orange", 2))
    cv.px(19, 14, c("yellow", 3))
    cv.px(24, 11, c("yellow", 3))

    # 3) Astronomer's Royal-Blue Velvet Star Stool (x=32..44, y=32..44)
    # Brass legs
    for sx in (34, 38, 42):
        cv.vline(sx, 36, 44, c("yellow", 3 if sx < 40 else 2))
        cv.px(sx, 43, c("yellow", 1))
    cv.hline(34, 43, 40, c("yellow", 3))
    # Round tufted azure cushion with gold star
    cv.ellipse_fill(38, 35, 5.5, 2.8, c("navy", 1))
    cv.ellipse_fill(38, 34, 5.2, 2.4, c("blue", 4))
    cv.ellipse_fill(37, 33, 3.5, 1.4, c("blue", 5))
    cv.px(38, 34, c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 15. si-f18-in-navigator-sextant-desk (low_furniture, 3x2 = 48x32)
# ---------------------------------------------------------------------------
def build_navigator_sextant_desk() -> Canvas:
    cv = Canvas(3, 2)
    ground_shadow_ellipse(cv, 25, 28, 22, 2.8)

    # 1) Polished Mahogany Navigator's Desk Body (x=3..45, y=6..28)
    # 3/4 Desktop surface (y=7..18)
    for y in range(7, 18):
        inset = max(0, (10 - y))
        cv.hline(4 + inset, 44 - inset, y, c("floorwood", 4 if y < 12 else 3))
    cv.hline(6, 42, 7, c("darkwood", 0))
    cv.hline(5, 43, 8, c("floorwood", 5))
    cv.hline(4, 44, 17, c("yellow", 4))
    cv.hline(4, 44, 18, c("darkwood", 0))
    # Brass corner brackets on desktop
    for cx_b in (4, 42):
        cv.rect(cx_b, 15, cx_b + 2, 17, c("yellow", 5))

    # Left & right drawer pedestals + center kneehole shadow (y=19..28)
    cv.rect(16, 19, 32, 25, c("darkwood", 0))
    cv.outline_box(17, 19, 31, 22, c("darkwood", 2), c("darkwood", 0))
    cv.hline(22, 26, 20, c("yellow", 4))
    for px0 in (4, 32):
        cv.outline_box(px0, 18, px0 + 12, 28, c("floorwood", 2), c("darkwood", 0), hi=c("floorwood", 3))
        cv.outline_box(px0 + 2, 20, px0 + 10, 23, c("darkwood", 3), c("darkwood", 1))
        cv.outline_box(px0 + 2, 24, px0 + 10, 27, c("darkwood", 3), c("darkwood", 1))
        cv.hline(px0 + 5, px0 + 7, 21, c("yellow", 4))
        cv.hline(px0 + 5, px0 + 7, 25, c("yellow", 4))

    # 2) Tabletop Props: Sky-Globe, Unfolded Star Chart + Brass Sextant, Scroll Tubes & Quill Lamp
    # Left (x=6..12, y=4..14): Miniature Azure Sky-Globe in Brass Meridian Ring
    cv.hline(7, 12, 13, c("yellow", 3))
    cv.vline(9, 11, 14, c("yellow", 4))
    cv.ellipse_fill(9, 8, 3.2, 3.2, c("blue", 4))
    cv.px(8, 7, c("teal", 5))
    cv.px(10, 8, c("teal", 4))
    cv.px(8, 6, c("white", 6))
    ellipse_ring(cv, 9, 8, 3.8, 3.6, c("yellow", 5), c("yellow", 3), c("orange", 2), thickness=1.0)

    # Center (x=14..31, y=9..16): Unfolded Parchment Sky-Chart + Gleaming Brass Sextant
    cv.outline_box(14, 9, 31, 16, c("cream", 6), c("cream", 2))
    cv.px(17, 11, c("blue", 4))
    cv.px(18, 11, c("teal", 4))
    cv.hline(19, 25, 13, c("blue", 3))
    # Brass triangular sextant resting on chart (x=22..28, y=10..15)
    draw_line(cv, 25, 10, 22, 14, c("yellow", 5))
    draw_line(cv, 25, 10, 28, 14, c("yellow", 4))
    cv.hline(22, 29, 14, c("yellow", 5))
    cv.px(25, 10, c("orange", 4))

    # Right-back (x=31..37, y=8..14): Rolled Sky-Charts tied with red ribbon
    cv.rect(32, 9, 37, 11, c("cream", 5))
    cv.rect(32, 12, 37, 14, c("cream", 4))
    cv.px(34, 9, c("red", 4))
    cv.px(34, 12, c("blue", 4))

    # Far-right (x=37..43, y=3..15): Brass Aether Lamp + White Feather Quill
    cv.rect(39, 11, 42, 15, c("yellow", 3))
    cv.ellipse_fill(40, 8, 2.4, 2.4, c("teal", 4))
    cv.px(40, 7, c("white", 6))
    cv.hline(38, 43, 6, c("yellow", 5))
    # White feather quill in inkpot at (36, 14)
    cv.rect(35, 13, 37, 16, c("navy", 1))
    draw_line(cv, 36, 13, 39, 5, c("white", 6))
    cv.px(38, 6, c("coolwhite", 4))
    return cv


# ---------------------------------------------------------------------------
# 16. si-f18-in-skyscroll-bookcase (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_skyscroll_bookcase() -> Canvas:
    cv = Canvas(4, 3)
    ground_shadow_ellipse(cv, 33, 44, 28, 3.2)

    # 1) 3/4 Top Cornice Slab & Winged Golden Pediment (x=4..60, y=2..12)
    for y in range(5, 11):
        inset = max(0, 8 - y)
        cv.hline(4 + inset, 60 - inset, y, c("white", 6 if y < 8 else 5))
    cv.hline(7, 57, 5, c("white", 1))
    cv.hline(4, 60, 10, c("yellow", 5))
    cv.hline(4, 60, 11, c("cedar", 2))
    # Center golden winged-sun pediment medallion (cx=32, y=2..9)
    draw_wing_pair(cv, 32, 3, span=8, height=5, ramp="yellow")
    draw_aether_gem(cv, 32, 5, r=2, ramp="teal")

    # 2) Tall White Marble-Lacquer Outer Frame & Cedar Interior (x=5..59, y=11..45)
    cv.outline_box(5, 11, 59, 45, c("white", 5), c("white", 0), hi=c("white", 6))
    # Three vertical cedar bays: Left (8..22), Center Scroll Cubbies (25..39), Right (42..56)
    for bx0, bx1 in ((8, 22), (25, 39), (42, 56)):
        cv.rect(bx0, 12, bx1, 41, c("cedar", 1))
        # Horizontal cedar shelves at y=21, 31, 41
        for sy in (21, 31, 41):
            cv.hline(bx0, bx1, sy, c("cedar", 5))
            cv.hline(bx0, bx1, sy + 1, c("cedar", 2))

    # Left & Right Bays: Packed Azure, Navy, Teal & Gilded Sky-Tomes
    book_palette = [
        ("blue", 4), ("navy", 3), ("teal", 4), ("cream", 5),
        ("blue", 3), ("yellow", 4), ("navy", 2), ("blue", 5),
    ]
    for bay_idx, bx0 in enumerate((9, 43)):
        for s_idx, sy_bot in enumerate((21, 31, 41)):
            x_cur = bx0
            b_k = bay_idx * 3 + s_idx
            while x_cur < bx0 + 12:
                bramp, bshade = book_palette[b_k % len(book_palette)]
                bw = 2 if b_k % 3 != 0 else 3
                bh = 7 + (b_k % 3)
                if x_cur + bw > bx0 + 12:
                    bw = bx0 + 12 - x_cur
                cv.rect(x_cur, sy_bot - bh, x_cur + bw, sy_bot, c(bramp, bshade))
                cv.vline(x_cur, sy_bot - bh, sy_bot, c(bramp, min(5, bshade + 1)))
                if bw >= 2:
                    cv.vline(x_cur + bw - 1, sy_bot - bh, sy_bot, c(bramp, max(1, bshade - 2)))
                # Gold spine band
                cv.hline(x_cur, x_cur + bw, sy_bot - bh + 2, c("yellow", 4))
                x_cur += bw
                b_k += 1

    # Center Bay (x=25..39): Pigeonhole Lattice Packed with Rolled Parchment Scrolls & Gilded Tubes!
    for vx in (29, 34):
        cv.vline(vx, 12, 41, c("cedar", 4))
    for sy_top in (13, 23, 33):
        for sx_cell in (26, 30, 35):
            # Two stacked scroll ends per cubbyhole
            for dy_off in (1, 5):
                is_gold_tube = (sx_cell + sy_top + dy_off) % 3 == 0
                sramp = "yellow" if is_gold_tube else "cream"
                cv.rect(sx_cell, sy_top + dy_off, sx_cell + 3, sy_top + dy_off + 3, c(sramp, 5))
                cv.px(sx_cell + 1, sy_top + dy_off + 1, c("blue" if is_gold_tube else "cedar", 3))

    # Fluted White Pilasters with Gold Capitals (x=5..8, 22..25, 39..42, 56..59)
    for px0 in (5, 22, 39, 56):
        cv.vline(px0 + 1, 12, 42, c("white", 6))
        cv.vline(px0 + 2, 12, 42, c("white", 4))
        cv.hline(px0, px0 + 3, 12, c("yellow", 4))
        cv.hline(px0, px0 + 3, 42, c("yellow", 3))
    # Stepped plinth base (y=42..45)
    cv.hline(5, 59, 43, c("white", 4))
    cv.hline(4, 60, 44, c("white", 2))
    cv.hline(4, 60, 45, c("white", 0))
    return cv


# ---------------------------------------------------------------------------
# 17. si-f18-in-winged-sky-chest (container, 2x2 = 32x32)
# ---------------------------------------------------------------------------
def build_winged_sky_chest() -> Canvas:
    cv = Canvas(2, 2)
    ground_shadow_ellipse(cv, 17, 28, 13, 2.8)

    # 1) Sculpted Golden Side Wings Flaring from Chest Shoulders (x=1..31, y=8..19)
    draw_wing_pair(cv, 16, 9, span=14, height=9, ramp="yellow")

    # 2) Vaulted 3/4 Royal-Azure & Gold Lid (x=5..27, y=6..17)
    for y in range(6, 17):
        inset = 2 if y == 6 else (1 if y in (7, 8) else 0)
        x0, x1 = 5 + inset, 27 - inset
        shade = 5 if y in (8, 9) else (4 if y < 13 else 3)
        cv.hline(x0, x1, y, c("blue", shade))
        cv.px(x0, y, c("navy", 0))
        cv.px(x1 - 1, y, c("navy", 0))
    cv.hline(7, 25, 6, c("yellow", 2))
    cv.hline(6, 26, 7, c("yellow", 5))
    # Golden arch straps across vaulted lid
    for sx in (6, 11, 20, 25):
        cv.vline(sx, 7, 17, c("yellow", 4 if sx < 18 else 3))

    # 3) Front Chest Body, Golden Rim & Winged Cyan-Gem Lock (x=5..27, y=16..28)
    cv.outline_box(5, 16, 27, 27, c("blue", 2), c("navy", 0), hi=c("yellow", 5))
    cv.rect(7, 18, 25, 25, c("blue", 3))
    # Reinforced golden corner posts & lion-paw feet
    for sx in (5, 25):
        cv.rect(sx, 16, sx + 2, 28, c("yellow", 4 if sx == 5 else 3))
        cv.px(sx, 27, c("yellow", 1))
    for sx in (11, 20):
        cv.vline(sx, 17, 26, c("yellow", 3))
    cv.hline(5, 27, 25, c("yellow", 4))
    cv.hline(5, 27, 26, c("yellow", 1))

    # Central Winged Golden Clasp + Glowing Cyan Gem (cx=16, cy=18)
    cv.outline_box(13, 15, 19, 22, c("yellow", 4), c("yellow", 1), hi=c("yellow", 5))
    draw_aether_gem(cv, 16, 18, r=2, ramp="teal")
    return cv


# ---------------------------------------------------------------------------
# 18. si-f18-in-skysilk-woven-rug (low_furniture, 3x2 = 48x32)
# ---------------------------------------------------------------------------
def build_skysilk_woven_rug() -> Canvas:
    cv = Canvas(3, 2)

    # 1) White Silk Tassels / Fringe on Left & Right Ends (x=2..5 and x=43..46, y=4..28)
    for y in range(4, 28):
        if y % 2 == 0:
            cv.hline(2, 5, y, c("white", 6))
            cv.hline(43, 46, y, c("white", 5))
        else:
            cv.hline(3, 5, y, c("cream", 4))
            cv.hline(43, 45, y, c("coolwhite", 3))

    # 2) Royal-Navy & Azure Woven Carpet Body (x=5..43, y=3..29)
    cv.outline_box(5, 3, 43, 29, c("navy", 2), c("navy", 0))
    # Subtle 1px woven pile thickness along bottom edge
    cv.hline(5, 43, 28, c("navy", 0))
    cv.hline(6, 42, 27, c("yellow", 2))

    # Outer Golden Cloud-Scroll Border (x=6..42, y=4..27)
    cv.outline_box(6, 4, 42, 27, c("blue", 2), c("yellow", 4))
    cv.outline_box(8, 6, 40, 25, c("navy", 2), c("yellow", 3))
    for x in range(7, 41, 2):
        cv.px(x, 5, c("yellow", 5 if (x // 2) % 2 == 0 else 2))
        cv.px(x, 26, c("yellow", 4 if (x // 2) % 2 == 0 else 2))
    for y in range(6, 26, 2):
        cv.px(7, y, c("yellow", 5 if (y // 2) % 2 == 0 else 2))
        cv.px(40, y, c("yellow", 4 if (y // 2) % 2 == 0 else 2))

    # Deep starry royal-blue inner field (x=9..39, y=7..24)
    cv.rect(9, 7, 39, 24, c("navy", 2))
    for y in range(8, 23):
        for x in range(10, 38):
            if (x + y) % 2 == 0 and abs(x - 24) < 12 and abs(y - 15) < 6:
                cv.px(x, y, c("blue", 2))

    # Corner Silver-White Constellation Stars & Celestial Arcs
    for cx_s, cy_s in ((12, 9), (35, 9), (12, 21), (35, 21)):
        cv.px(cx_s, cy_s, c("white", 6))
        cv.px(cx_s + 1, cy_s, c("blue", 5))
        cv.px(cx_s, cy_s + 1, c("blue", 5))
    ellipse_ring(cv, 24, 15.5, 11.5, 6.2, c("blue", 4), c("blue", 3), c("blue", 3), thickness=1.0)

    # 3) Central Golden 8-Point Sun / Compass Medallion (cx=24, cy=15)
    mcx, mcy = 24, 15
    cv.ellipse_fill(mcx, mcy, 6.5, 4.5, c("blue", 3))
    # Cardinal & diagonal compass rays
    cv.hline(mcx - 8, mcx + 9, mcy, c("yellow", 5))
    cv.vline(mcx, mcy - 6, mcy + 7, c("yellow", 5))
    for d in range(1, 5):
        cv.px(mcx - d, mcy - (d * 3) // 4, c("yellow", 4))
        cv.px(mcx + d, mcy - (d * 3) // 4, c("yellow", 4))
        cv.px(mcx - d, mcy + (d * 3) // 4, c("yellow", 4))
        cv.px(mcx + d, mcy + (d * 3) // 4, c("yellow", 4))
    cv.ellipse_fill(mcx, mcy, 3.2, 2.4, c("yellow", 4))
    cv.ellipse_fill(mcx, mcy, 1.8, 1.4, c("teal", 4))
    cv.px(mcx, mcy, c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 19. si-f18-in-armillary-orrery (tall_furniture, 2x3 = 32x48)
# ---------------------------------------------------------------------------
def build_armillary_orrery() -> Canvas:
    cv = Canvas(2, 3)
    ground_shadow_ellipse(cv, 17, 44, 10, 2.8)

    # 1) Fluted White Marble & Gold Column Pedestal (x=8..24, y=28..45)
    cv.outline_box(7, 41, 25, 45, c("white", 4), c("white", 0), hi=c("white", 6))
    cv.hline(8, 24, 41, c("yellow", 4))
    cv.outline_box(10, 30, 22, 42, c("white", 4), c("white", 1), hi=c("white", 6))
    for fx in (12, 15, 18):
        cv.vline(fx, 31, 41, c("white", 6 if fx < 16 else 5))
        cv.vline(fx + 1, 31, 41, c("white", 2))
    # Golden Corinthian capital cradling the armillary sphere (y=27..31)
    cv.outline_box(9, 28, 23, 31, c("yellow", 4), c("yellow", 1), hi=c("yellow", 5))
    # Semicircular brass cradle yoke (y=21..28)
    for x in range(6, 27):
        dy = int(round(math.sqrt(max(0.0, 1.0 - ((x - 16) / 10.5) ** 2)) * 6.0))
        cv.px(x, 22 + dy, c("yellow", 4 if x < 17 else 3))
        cv.px(x, 23 + dy, c("yellow", 1))

    # 2) Interlocking Spinning Brass Armillary Rings (cx=16, cy=15)
    ocx, ocy = 16, 15
    # Outer brass meridian ring
    ellipse_ring(cv, ocx, ocy, 11.2, 11.2, c("yellow", 5), c("yellow", 3), c("orange", 2), thickness=1.4)
    # Tilted horizontal ecliptic ring
    ellipse_ring(cv, ocx, ocy, 10.5, 4.2, c("yellow", 5), c("yellow", 4), c("orange", 3), thickness=1.3)
    # Inner vertical colure ring
    ellipse_ring(cv, ocx, ocy, 4.5, 9.8, c("yellow", 4), c("orange", 3), c("yellow", 2), thickness=1.2)
    # Diagonal polar axis rod + top finial
    draw_line(cv, 9, 23, 23, 6, c("yellow", 4))
    cv.rect(15, 2, 17, 5, c("yellow", 5))

    # 3) Radiant Golden Sun Core + Orbiting Gem Planets
    # Central Sun
    cv.ellipse_fill(ocx, ocy, 3.0, 3.0, c("orange", 4))
    cv.ellipse_fill(ocx, ocy, 2.2, 2.2, c("yellow", 5))
    cv.px(ocx - 1, ocy - 1, c("white", 6))

    # Cyan Aether-Earth at (9, 14) with tiny pearl moon
    cv.ellipse_fill(9, 14, 1.8, 1.8, c("teal", 4))
    cv.px(8, 13, c("teal", 5))
    cv.px(11, 12, c("white", 6))

    # Ruby Mars at (22, 17)
    cv.ellipse_fill(22, 17, 1.8, 1.8, c("red", 3))
    cv.px(21, 16, c("red", 5))

    # Sapphire ringed planet at (18, 9)
    cv.ellipse_fill(18, 9, 1.6, 1.6, c("blue", 4))
    cv.hline(16, 21, 9, c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 20. si-f18-in-floating-orb-lamp (tall_furniture, 1x3 = 16x48)
# ---------------------------------------------------------------------------
def build_floating_orb_lamp() -> Canvas:
    cv = Canvas(1, 3)
    ground_shadow_ellipse(cv, 8.5, 44, 5.5, 2.2)

    # 1) Weighted Brass & White Marble Base (x=3..13, y=38..45)
    cv.outline_box(3, 42, 13, 45, c("white", 4), c("white", 0), hi=c("white", 6))
    cv.outline_box(4, 39, 12, 43, c("yellow", 3), c("yellow", 0), hi=c("yellow", 5))
    cv.rect(6, 36, 10, 40, c("white", 5))

    # 2) Slender Fluted Brass Shaft & Open Lotus Claw Cradle (y=17..37)
    cv.vline(6, 23, 37, c("yellow", 1))
    cv.vline(7, 23, 37, c("yellow", 5))
    cv.vline(8, 23, 37, c("yellow", 3))
    cv.vline(9, 23, 37, c("orange", 2))
    for ry in (27, 32):
        cv.hline(6, 10, ry, c("yellow", 5))

    # Upward-cupped 3-prong golden cradle (x=3..13, y=17..23)
    cv.hline(5, 11, 22, c("yellow", 4))
    cv.hline(6, 10, 23, c("orange", 2))
    for side, px_tip in ((-1, 3), (1, 12)):
        draw_line(cv, 8, 22, px_tip, 17, c("yellow", 5 if side == -1 else 3))
        cv.px(px_tip, 16, c("yellow", 5))
        cv.px(px_tip, 18, c("orange", 2))
    cv.vline(8, 19, 22, c("yellow", 5))

    # 3) Hovering Glowing Cyan Aether Sphere in Mid-Air (cx=8, cy=10, r=4.6)
    # Note: clear transparent gap at y=15..16 so levitation reads unmistakably!
    ocx, ocy = 8, 9
    for y in range(ocy - 5, ocy + 6):
        for x in range(ocx - 5, ocx + 6):
            d = math.hypot(x - ocx, y - ocy)
            if d <= 4.7:
                if d >= 3.8:
                    col = c("teal", 2 if x + y > ocx + ocy else 3)
                elif d >= 2.5:
                    col = c("teal", 4)
                elif d >= 1.3:
                    col = c("teal", 5)
                else:
                    col = c("white", 6)
                cv.px(x, y, col)
    cv.px(ocx - 2, ocy - 2, c("white", 6))
    cv.px(ocx - 1, ocy - 2, c("glass", 6))
    # Floating golden & cyan spark motes around orb
    for sx, sy, sramp in ((2, 7, "yellow"), (13, 6, "teal"), (4, 15, "teal"), (11, 14, "yellow"), (8, 2, "white")):
        cv.px(sx, sy, c(sramp, 5 if sramp != "white" else 6))
    return cv


# ---------------------------------------------------------------------------
# 21. si-f18-in-cloud-porcelain-teaset (low_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_cloud_porcelain_teaset() -> Canvas:
    cv = Canvas(3, 3)
    ground_shadow_ellipse(cv, 8, 39, 6, 2.2)
    ground_shadow_ellipse(cv, 40, 39, 6, 2.2)
    ground_shadow_ellipse(cv, 24, 43, 12, 3.0)

    # 1) Left & Right White-and-Gold Salon Chairs with Sky-Blue Cushions
    for side, cx0 in ((-1, 2), (1, 35)):
        back_x = cx0 if side == -1 else cx0 + 8
        # Curved white & gold chair back (y=14..30)
        cv.outline_box(back_x, 14, back_x + 3, 39, c("white", 5), c("white", 0), hi=c("white", 6))
        cv.rect(back_x, 13, back_x + 3, 15, c("yellow", 5))
        # Plush sky-blue velvet seat (y=26..31)
        seat_x0 = cx0 + 2 if side == -1 else cx0
        cv.outline_box(seat_x0, 26, seat_x0 + 9, 31, c("blue", 4), c("navy", 1), hi=c("blue", 5))
        # White & gold front leg + stretcher
        front_leg_x = cx0 + 9 if side == -1 else cx0 + 1
        cv.vline(front_leg_x, 30, 39, c("white", 5))
        cv.vline(front_leg_x + 1, 30, 39, c("white", 1))
        cv.px(front_leg_x, 38, c("yellow", 4))
        cv.hline(min(back_x, front_leg_x), max(back_x, front_leg_x) + 2, 34, c("yellow", 3))

    # 2) Round 3/4 White Marble & Gold Pedestal Table (cx=24, y=15..43)
    # Scalloped marble & gold base + turned central column (y=29..43)
    cv.ellipse_fill(24, 41, 10.0, 2.8, c("white", 0))
    cv.ellipse_fill(24, 40, 9.2, 2.3, c("white", 5))
    cv.ellipse_fill(24, 39, 7.5, 1.8, c("yellow", 4))
    cv.outline_box(21, 29, 27, 40, c("white", 4), c("white", 1), hi=c("white", 6))
    cv.hline(21, 27, 34, c("yellow", 4))

    # Round marble tabletop (cx=24, cy=23, rx=13.5, ry=7.2) with golden rim
    cv.ellipse_fill(24, 25, 13.8, 7.2, c("yellow", 1))
    cv.ellipse_fill(24, 24, 13.5, 7.0, c("yellow", 4))
    cv.ellipse_fill(24, 23, 12.6, 6.2, c("white", 5))
    cv.ellipse_fill(22, 22, 9.5, 4.5, c("white", 6))
    # Delicate sky-blue lace table doily at center
    ellipse_ring(cv, 24, 23, 7.5, 3.5, c("blue", 5), c("coolwhite", 4), c("coolwhite", 3), thickness=1.1)

    # 3) Blue-and-White Cloud Porcelain Teapot, Teacups & Berry Tart
    # Cloud Porcelain Teapot (x=16..23, y=15..23)
    cv.ellipse_fill(19, 19, 3.4, 2.8, c("white", 6))
    cv.hline(17, 22, 20, c("blue", 4))
    cv.px(18, 19, c("blue", 5))
    cv.px(20, 19, c("blue", 4))
    # Lid knob, left handle & right spout
    cv.hline(18, 21, 16, c("blue", 4))
    cv.px(19, 15, c("yellow", 5))
    cv.px(15, 18, c("white", 5))
    cv.px(15, 19, c("blue", 3))
    cv.px(23, 18, c("white", 6))
    cv.px(24, 17, c("blue", 4))

    # Two Porcelain Teacups on Saucers at (17, 25) and (28, 25)
    for tcx, tcy in ((17, 25), (28, 25)):
        cv.hline(tcx - 2, tcx + 3, tcy + 1, c("blue", 3))
        cv.rect(tcx - 1, tcy - 1, tcx + 2, tcy + 1, c("white", 6))
        cv.px(tcx, tcy, c("blue", 4))

    # Golden Pastry Plate with Crimson-Pink Sky-Berry Tart (x=26..33, y=17..22)
    cv.ellipse_fill(29, 20, 3.6, 1.8, c("yellow", 4))
    cv.ellipse_fill(29, 19, 2.8, 1.5, c("cream", 4))
    cv.px(28, 18, c("red", 4))
    cv.px(30, 18, c("pink", 4))
    cv.px(29, 19, c("red", 3))
    cv.px(29, 17, c("white", 6))  # Whipped cloud-cream dollop!
    return cv


# ---------------------------------------------------------------------------
# 22. si-f18-in-aether-condenser-rig (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_aether_condenser_rig() -> Canvas:
    cv = Canvas(3, 3)
    ground_shadow_ellipse(cv, 25, 44, 20, 3.2)

    # 1) 3/4 Mahogany & Brass Alchemical Bench Frame (x=5..43, y=29..45)
    for y in range(29, 36):
        inset = max(0, 32 - y)
        cv.hline(5 + inset, 43 - inset, y, c("floorwood", 3 if y > 31 else 4))
    cv.hline(7, 41, 29, c("darkwood", 0))
    cv.hline(5, 43, 35, c("yellow", 4))
    cv.hline(5, 43, 36, c("darkwood", 0))
    # Table legs & lower brass reagent shelf (y=36..45)
    for lx in (6, 40):
        cv.rect(lx, 36, lx + 2, 45, c("darkwood", 2))
        cv.px(lx, 44, c("yellow", 3))
    cv.hline(7, 41, 41, c("floorwood", 2))
    cv.hline(7, 41, 42, c("darkwood", 0))
    # Small spare glass bottles on lower shelf
    for bx, bramp in ((13, "teal"), (18, "blue"), (31, "yellow")):
        cv.rect(bx, 38, bx + 3, 41, c(bramp, 4))
        cv.px(bx + 1, 37, c("white", 6))

    # Tall Brass Apparatus Support Frame Posts & Crossbar (y=6..32)
    for rx in (22, 32):
        cv.vline(rx, 7, 32, c("yellow", 4))
        cv.vline(rx + 1, 7, 32, c("orange", 2))
    cv.hline(13, 38, 8, c("yellow", 4))

    # 2) Left: Copper Aether-Burner + Boiling Cloud-Dew Alembic Retort (x=8..20, y=13..33)
    # Brass burner stand & cyan flame
    cv.outline_box(10, 29, 18, 33, c("orange", 3), c("orange", 0), hi=c("yellow", 4))
    cv.hline(12, 16, 28, c("teal", 5))
    cv.px(13, 27, c("white", 6))
    cv.px(14, 27, c("yellow", 5))
    # Bulbous glass boiling flask half-filled with bubbling cyan cloud-dew
    cv.ellipse_fill(14, 22, 5.2, 5.0, c("glass", 1))
    cv.ellipse_fill(14, 22, 4.2, 4.0, c("glass", 3))
    for y in range(22, 26):
        for x in range(11, 18):
            if math.hypot(x - 14, y - 22) <= 3.8:
                cv.px(x, y, c("teal", 4 if y > 22 else 5))
    cv.px(12, 20, c("glass", 6))
    cv.px(14, 23, c("white", 6))
    # Copper alembic Swan-Neck Dome arching up to condenser (x=12..25, y=9..18)
    cv.ellipse_fill(14, 16, 3.2, 2.5, c("orange", 4))
    cv.px(13, 15, c("orange", 5))
    draw_line(cv, 14, 14, 18, 9, c("orange", 5))
    draw_line(cv, 15, 14, 19, 10, c("orange", 3))
    cv.hline(18, 26, 9, c("orange", 5))
    cv.hline(18, 26, 10, c("orange", 3))

    # 3) Center: Glass Condenser Jacket with Helical Coiled Copper Spiral (x=24..31, y=9..29)
    cv.outline_box(24, 10, 31, 28, c("glass", 2), c("glass", 0))
    for cy_coil in range(12, 27, 3):
        draw_line(cv, 25, cy_coil, 29, cy_coil + 1, c("orange", 5))
        draw_line(cv, 25, cy_coil + 1, 29, cy_coil + 2, c("orange", 3))
    cv.vline(25, 11, 27, c("glass", 6))
    # Outlet copper drip tube into right receiving flask
    draw_line(cv, 28, 28, 36, 22, c("orange", 4))

    # 4) Right: Spherical Glass Receiving Flask Glowing with Pure Cyan Dew (x=33..42, y=18..33)
    cv.rect(35, 31, 40, 33, c("yellow", 3))
    cv.rect(36, 18, 39, 23, c("glass", 4))
    cv.hline(35, 40, 18, c("yellow", 4))
    cv.ellipse_fill(37, 27, 4.6, 4.4, c("glass", 1))
    cv.ellipse_fill(37, 27, 3.6, 3.4, c("teal", 4))
    cv.ellipse_fill(37, 26, 2.2, 2.0, c("teal", 5))
    cv.px(36, 25, c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 23. si-f18-in-skyknight-armor-stand (tall_furniture, 2x3 = 32x48)
# ---------------------------------------------------------------------------
def build_skyknight_armor_stand() -> Canvas:
    cv = Canvas(2, 3)
    ground_shadow_ellipse(cv, 17, 44, 11, 2.8)

    # 1) White Marble & Gold Plinth + Stand Post (x=5..27, y=39..45)
    cv.outline_box(5, 41, 27, 45, c("white", 4), c("white", 0), hi=c("white", 6))
    cv.outline_box(8, 39, 24, 42, c("yellow", 3), c("yellow", 0), hi=c("yellow", 5))
    cv.rect(15, 34, 17, 40, c("darkwood", 2))

    # 2) Royal-Azure Heraldic Cape Draping Behind Armor (x=6..26, y=15..38)
    for y in range(15, 39):
        spread = (y - 15) // 5
        x0, x1 = max(5, 8 - spread), min(27, 24 + spread)
        cv.hline(x0, x1, y, c("blue", 2 if y > 30 else 3))
        cv.px(x0, y, c("navy", 0))
        cv.px(x1 - 1, y, c("navy", 0))
        if y == 38:
            cv.hline(x0 + 1, x1 - 1, y, c("yellow", 4))

    # 3) Gleaming Silver-Steel Plate Armor + Golden Winged Helm
    # Greaves & Sabatons (x=10..22, y=29..40)
    for gx in (11, 18):
        cv.outline_box(gx, 29, gx + 4, 40, c("coolwhite", 3), c("steel", 0), hi=c("white", 6))
        cv.vline(gx + 1, 30, 39, c("coolwhite", 5))
        cv.hline(gx, gx + 4, 34, c("yellow", 4))

    # Cuirass Breastplate, Layered Pauldrons & Tassets (x=7..25, y=15..30)
    cv.outline_box(10, 15, 22, 27, c("coolwhite", 4), c("steel", 0), hi=c("white", 6))
    cv.vline(12, 16, 25, c("white", 6))
    cv.vline(20, 16, 25, c("steel", 3))
    # Golden sun-cross & cyan sky-gem on chest
    cv.vline(16, 16, 25, c("yellow", 4))
    cv.hline(13, 20, 19, c("yellow", 4))
    draw_aether_gem(cv, 16, 19, r=1, ramp="teal")
    # Fauld & tassets (y=26..30)
    cv.outline_box(10, 26, 22, 30, c("coolwhite", 3), c("steel", 1), hi=c("yellow", 4))
    # Layered winged pauldrons on shoulders (x=6..11 and x=21..26, y=14..22)
    for sx0, is_l in ((6, True), (21, False)):
        cv.outline_box(sx0, 14, sx0 + 5, 22, c("coolwhite", 5 if is_l else 3), c("steel", 0), hi=c("white", 6))
        cv.hline(sx0 + 1, sx0 + 4, 17, c("yellow", 4))
        cv.rect(sx0 + (1 if is_l else 1), 22, sx0 + 4, 26, c("steel", 4))

    # Vertical Silver Broadsword + Resting Gauntlets at Center (x=13..19, y=23..39)
    cv.hline(12, 21, 25, c("yellow", 5))
    cv.rect(14, 23, 18, 26, c("coolwhite", 4))  # Clasped gauntlets on pommel
    cv.vline(15, 26, 39, c("white", 6))
    cv.vline(16, 26, 39, c("coolwhite", 4))
    cv.vline(17, 26, 38, c("steel", 2))

    # Visored Silver Helm + Flaring Golden Valkyrie Wings (y=4..15)
    draw_wing_pair(cv, 16, 5, span=11, height=8, ramp="yellow")
    cv.outline_box(12, 6, 20, 15, c("coolwhite", 4), c("steel", 0), hi=c("white", 6))
    cv.vline(16, 6, 14, c("yellow", 4))
    cv.hline(13, 19, 10, c("navy", 0))  # T-visor slit
    cv.vline(16, 10, 14, c("navy", 0))
    return cv


# ---------------------------------------------------------------------------
# 24. si-f18-in-cargo-hold-net-crates (container, 3x2 = 48x32)
# ---------------------------------------------------------------------------
def build_cargo_hold_net_crates() -> Canvas:
    cv = Canvas(3, 2)
    ground_shadow_ellipse(cv, 25, 28, 21, 3.0)

    # 1) Back-Left Large Cedar Airship Shipping Crate (x=4..27, y=5..26)
    # 3/4 Top lid plane (y=5..12)
    for y in range(5, 12):
        inset = max(0, 8 - y)
        cv.hline(4 + inset, 27 - inset, y, c("cedar", 5 if y < 9 else 4))
    cv.hline(7, 24, 5, c("cedar", 1))
    cv.hline(4, 27, 8, c("cedar", 3))
    # Front face (y=12..26) with diagonal bracing & blue sky-fleet stencil
    cv.outline_box(4, 12, 27, 26, c("cedar", 3), c("wood", 0), hi=c("cedar", 5))
    cv.outline_box(6, 14, 25, 24, c("cedar", 2), c("cedar", 1))
    draw_line(cv, 7, 14, 24, 23, c("cedar", 4))
    # Blue winged emblem stenciled on crate
    cv.hline(11, 19, 18, c("blue", 3))
    cv.hline(13, 17, 19, c("blue", 4))
    cv.px(15, 17, c("blue", 3))

    # 2) Top-Right Twin Pressurized Brass Aether Cylinders (x=27..42, y=4..17)
    for cx0 in (28, 35):
        cv.ellipse_fill(cx0 + 3, 6, 3.0, 2.0, c("yellow", 4))
        cv.px(cx0 + 3, 4, c("orange", 3))
        cv.outline_box(cx0, 6, cx0 + 6, 17, c("yellow", 3), c("yellow", 0), hi=c("yellow", 5))
        cv.vline(cx0 + 1, 7, 16, c("yellow", 5))
        # Glowing cyan aether sight-glass window
        cv.vline(cx0 + 3, 9, 14, c("teal", 4))
        cv.px(cx0 + 3, 10, c("white", 6))

    # 3) Front-Right Smaller Hardwood Munitions/Provision Crate (x=22..43, y=13..28)
    for y in range(13, 18):
        inset = max(0, 15 - y)
        cv.hline(22 + inset, 43 - inset, y, c("floorwood", 4 if y < 16 else 3))
    cv.hline(24, 41, 13, c("darkwood", 0))
    cv.outline_box(22, 18, 43, 28, c("floorwood", 2), c("darkwood", 0), hi=c("floorwood", 4))
    for bx in (23, 40):
        cv.vline(bx, 18, 27, c("yellow", 3))
    cv.hline(29, 36, 22, c("blue", 3))

    # 4) Crisscrossing Hemp Cargo Net & Brass Deck Tie-Down Rings
    net_lines = [
        (3, 14, 20, 5),
        (6, 26, 28, 6),
        (16, 27, 39, 8),
        (28, 28, 44, 15),
        (8, 6, 31, 27),
        (19, 5, 43, 25),
        (4, 16, 18, 27),
    ]
    for x0, y0, x1, y1 in net_lines:
        draw_line(cv, x0, y0, x1, y1, c("straw", 4))
    # Brass deck tie-down anchor rings at bottom corners
    for rx, ry in ((3, 26), (20, 27), (43, 27)):
        cv.rect(rx, ry, rx + 2, ry + 2, c("yellow", 4))
        cv.px(rx, ry, c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 25. si-f18-in-reception-quill-counter (low_furniture, 4x2 = 64x32)
# ---------------------------------------------------------------------------
def build_reception_quill_counter() -> Canvas:
    cv = Canvas(4, 2)
    ground_shadow_ellipse(cv, 33, 28, 29, 3.0)

    # 1) 3/4 White Marble & Gilded Brass Reception Counter (x=4..60, y=7..28)
    # Polished white marble countertop (y=7..16)
    for y in range(7, 16):
        inset = max(0, 10 - y)
        cv.hline(4 + inset, 60 - inset, y, c("white", 6 if y < 12 else 5))
        for vx in (15, 34, 49):
            if 5 + inset < vx < 59 - inset and (vx + y) % 3 == 0:
                cv.px(vx + (y % 2), y, c("coolwhite", 3))
    cv.hline(7, 57, 7, c("white", 1))
    cv.hline(4, 60, 15, c("yellow", 5))
    cv.hline(4, 60, 16, c("yellow", 2))

    # Fluted White Marble Front Facade + Brass Pilasters + Winged-Anchor Crest (y=17..28)
    cv.outline_box(5, 17, 59, 28, c("white", 4), c("white", 0))
    cv.hline(5, 59, 26, c("yellow", 3))
    for px in (5, 20, 43, 57):
        cv.rect(px, 17, px + 2, 27, c("yellow", 4 if px < 40 else 3))
    # Side recessed marble panels
    cv.outline_box(8, 18, 19, 25, c("white", 5), c("white", 2), hi=c("white", 6))
    cv.outline_box(45, 18, 56, 25, c("white", 5), c("white", 2), hi=c("white", 6))
    # Center royal-azure & gold winged skyship crest panel (x=23..41, y=18..25)
    cv.outline_box(23, 18, 41, 25, c("blue", 3), c("yellow", 3), hi=c("blue", 4))
    draw_wing_pair(cv, 32, 20, span=6, height=4, ramp="yellow")
    draw_aether_gem(cv, 32, 21, r=1, ramp="teal")

    # 2) Countertop Props: Brass Service Bell, Open Passenger Ledger + Feather Quill, Ticket Rack
    # Left (x=11..17, y=9..14): Domed Brass Call Bell
    cv.hline(11, 17, 13, c("darkwood", 1))
    cv.ellipse_fill(14, 11, 2.5, 2.0, c("yellow", 4))
    cv.px(13, 10, c("yellow", 5))
    cv.px(14, 9, c("white", 6))

    # Center (x=22..37, y=8..14): Open Royal-Blue Ledger + Tall White Feather Quill
    cv.outline_box(22, 8, 36, 14, c("cream", 6), c("blue", 2))
    cv.vline(29, 8, 14, c("cream", 3))
    cv.hline(24, 28, 10, c("navy", 2))
    cv.hline(24, 28, 12, c("navy", 2))
    cv.hline(31, 34, 10, c("navy", 2))
    # Inkpot & arched white plume quill (x=37..42, y=2..13)
    cv.rect(37, 11, 39, 14, c("yellow", 3))
    draw_line(cv, 38, 11, 41, 3, c("white", 6))
    draw_line(cv, 39, 9, 42, 4, c("coolwhite", 4))
    cv.px(41, 2, c("white", 6))

    # Right (x=46..56, y=5..14): Tiered Brass Boarding-Pass & Room-Key Rack
    cv.outline_box(46, 6, 56, 14, c("yellow", 3), c("yellow", 0), hi=c("yellow", 5))
    for tx, tramp in ((48, "blue"), (51, "cream"), (53, "teal")):
        cv.rect(tx, 5, tx + 2, 11, c(tramp, 5 if tramp == "cream" else 4))
    return cv


# ---------------------------------------------------------------------------
# 26. si-f18-in-wall-winged-crest (wall_mounted, 2x2 = 32x32, hang=True)
# ---------------------------------------------------------------------------
def build_wall_winged_crest() -> Canvas:
    cv = Canvas(2, 2)

    # 1) Outspread Golden Eagle Wings (x=2..30, y=6..21)
    draw_wing_pair(cv, 16, 7, span=13, height=12, ramp="yellow")

    # 2) Vertical Silver Broadsword Hilt Above & Tip Below Shield (x=13..19, y=2..30)
    cv.rect(15, 2, 17, 4, c("yellow", 5))
    cv.vline(16, 4, 7, c("darkwood", 2))
    cv.hline(12, 20, 6, c("yellow", 5))
    cv.hline(13, 19, 7, c("yellow", 3))
    cv.vline(15, 25, 29, c("white", 6))
    cv.vline(16, 25, 30, c("steel", 4))
    cv.px(16, 30, c("steel", 1))

    # 3) Royal-Azure Heater Shield with Gilded Rim & Sun-Gem Charge (x=9..23, y=8..26)
    for y in range(8, 27):
        if y < 17:
            hw = 7
        else:
            hw = max(0, int(round(7.0 * (1.0 - ((y - 16) / 10.5) ** 1.15))))
        for dx in range(-hw, hw + 1):
            x = 16 + dx
            if abs(dx) == hw or y == 8 or (hw <= 1 and y >= 25):
                col = c("yellow", 1 if dx > 2 or y > 22 else 4)
            elif abs(dx) == hw - 1 or y == 9:
                col = c("yellow", 5 if dx <= 0 else 3)
            else:
                col = c("blue", 4 if dx < 0 and y < 18 else (3 if dx <= 2 else 2))
            cv.px(x, y, col)
        # Subtle 1px wall shadow on right of shield
        if hw > 0 and 16 + hw + 1 < 32:
            if cv.get(16 + hw + 1, y + 1)[3] == 0:
                cv.px(16 + hw + 1, y + 1, c("ink", 0))

    # Vertical silver blade & golden sun cross over shield face
    cv.vline(16, 10, 24, c("coolwhite", 5))
    cv.hline(12, 21, 15, c("yellow", 5))
    draw_aether_gem(cv, 16, 15, r=2, ramp="teal")
    return cv


# ---------------------------------------------------------------------------
# 27. si-f18-in-wall-brass-propeller (wall_mounted, 3x1 = 48x16, hang=True)
# ---------------------------------------------------------------------------
def build_wall_brass_propeller() -> Canvas:
    cv = Canvas(3, 1)

    # 1) Oval Mahogany Wall Mounting Plaque at Center (cx=24, cy=8)
    cv.ellipse_fill(24, 9, 8.5, 5.2, c("ink", 0))
    cv.ellipse_fill(24, 8, 8.2, 5.0, c("darkwood", 1))
    cv.ellipse_fill(24, 8, 7.0, 4.0, c("floorwood", 3))
    ellipse_ring(cv, 24, 8, 7.2, 4.2, c("yellow", 4), c("yellow", 3), c("yellow", 1), thickness=1.0)

    # 2) Two Sleek Polished Cedar-Mahogany Airship Blades + Brass Tip Sheaths (x=2..46)
    for x in range(2, 46):
        dist = abs(x - 24)
        if dist < 3:
            continue
        # Aerodynamic paddle taper: narrow neck near hub, widest around dist=13, rounded tip at dist=21
        t = (dist - 3) / 18.0
        half_h = 1.4 + math.sin(min(1.0, t) * math.pi * 0.88) * 2.8
        y0 = int(round(8.0 - half_h))
        y1 = int(round(8.0 + half_h))
        is_brass_tip = dist >= 16
        for y in range(y0, y1 + 1):
            if y == y0 or y == y1 or dist == 21:
                col = c("darkwood", 0) if not is_brass_tip else c("yellow", 1)
            elif is_brass_tip:
                col = c("yellow", 5 if y <= 7 else (4 if y == 8 else 3))
            else:
                # Laminated cedar + mahogany stripes
                if y == y0 + 1:
                    col = c("cedar", 6)
                elif y <= 8:
                    col = c("cedar", 4 if y % 2 == 0 else 5)
                else:
                    col = c("floorwood", 2 if y == y1 - 1 else 3)
            cv.px(x, y, col)
        # 1px wall drop-shadow below blade
        if y1 + 1 < 16 and cv.get(x, y1 + 1)[3] == 0:
            cv.px(x, y1 + 1, c("ink", 0))

    # 3) Central Riveted Brass Propeller Spinner Hub (cx=24, cy=8)
    cv.ellipse_fill(24, 8, 4.2, 4.2, c("yellow", 1))
    cv.ellipse_fill(24, 8, 3.3, 3.3, c("yellow", 4))
    cv.ellipse_fill(23, 7, 1.6, 1.6, c("yellow", 5))
    cv.px(23, 7, c("white", 6))
    for rx, ry in ((24, 5), (27, 8), (24, 11), (21, 8)):
        cv.px(rx, ry, c("orange", 2))
    return cv


# ---------------------------------------------------------------------------
# 28. si-f18-in-wall-cloud-porthole (wall_mounted, 2x2 = 32x32, hang=True)
# ---------------------------------------------------------------------------
def build_wall_cloud_porthole() -> Canvas:
    cv = Canvas(2, 2)
    pcx, pcy = 15.5, 15.5

    # Wall drop shadow behind circular frame
    cv.ellipse_fill(16.5, 17.0, 12.6, 12.6, c("ink", 0))

    # Left brass hinge & right dog-latch clamp ears
    cv.outline_box(1, 13, 5, 19, c("yellow", 3), c("yellow", 0), hi=c("yellow", 5))
    cv.outline_box(27, 14, 31, 18, c("yellow", 3), c("yellow", 0), hi=c("yellow", 5))
    cv.vline(29, 17, 21, c("yellow", 4))

    for y in range(2, 30):
        for x in range(2, 30):
            d = math.hypot(x - pcx, y - pcy)
            if d <= 8.8:
                # Bright Azure Sky + Billowing Sea of White Clouds
                cloud_h = 16.5 - (
                    2.6 if abs(x - 12) <= 3 else (1.8 if abs(x - 20) <= 3 else 0.0)
                )
                if y >= cloud_h:
                    if y < cloud_h + 2.2:
                        col = c("white", 6)
                    elif y < cloud_h + 4.5:
                        col = c("white", 5)
                    else:
                        col = c("coolwhite", 3 if (x + y) % 2 == 0 else 4)
                else:
                    col = c("blue", 3 if y < 10 else (4 if y < 13 else 5))
                    # Tiny golden sun/distant spire speck
                    if x == 19 and y == 10:
                        col = c("yellow", 5)

                # Inner shadow under upper-left brass bezel + diagonal glass highlight
                if d >= 7.8 and (x - pcx) + (y - pcy) < 0:
                    col = c("blue", 2)
                elif x + y in (26, 27) and y < 18:
                    col = c("glass", 6)
                cv.px(x, y, col)
            elif d <= 12.2:
                is_tl = (x - pcx) + (y - pcy) < 0
                if d >= 11.3 or d <= 9.5:
                    col = c("yellow", 1 if not is_tl else 2)
                elif is_tl:
                    col = c("yellow", 5 if d < 10.6 else 4)
                else:
                    col = c("yellow", 3 if d < 10.6 else 2)
                cv.px(x, y, col)

    # 8 Distinct Brass Rivets around Bezel
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg)
        rx = int(round(pcx + math.cos(rad) * 10.4))
        ry = int(round(pcy + math.sin(rad) * 10.4))
        cv.px(rx, ry, c("yellow", 5))
        cv.px(rx + 1, ry + 1, c("orange", 2))
    return cv


# ---------------------------------------------------------------------------
# 29. si-f18-in-wall-wind-compass (wall_mounted, 2x2 = 32x32, hang=True)
# ---------------------------------------------------------------------------
def build_wall_wind_compass() -> Canvas:
    cv = Canvas(2, 2)
    dcx, dcy = 15.5, 17.0

    # Top Brass Suspension Ring (x=13..19, y=1..6)
    ellipse_ring(cv, 15.5, 3.5, 3.0, 2.5, c("yellow", 5), c("yellow", 4), c("yellow", 1), thickness=1.2)
    cv.rect(14, 5, 18, 7, c("yellow", 3))

    # Wall drop shadow
    cv.ellipse_fill(16.5, 18.2, 11.8, 11.8, c("ink", 0))

    # Circular Brass Bezel & Crisp White Dial Face
    for y in range(5, 30):
        for x in range(3, 29):
            d = math.hypot(x - dcx, y - dcy)
            if d <= 9.0:
                if d >= 8.0 and (x - dcx) + (y - dcy) < 0:
                    col = c("coolwhite", 3)
                else:
                    col = c("white", 6 if (x - dcx) + (y - dcy) < 2 else 5)
                cv.px(x, y, col)
            elif d <= 11.6:
                is_tl = (x - dcx) + (y - dcy) < 0
                if d >= 10.8 or d <= 9.6:
                    col = c("yellow", 1 if not is_tl else 2)
                else:
                    col = c("yellow", 5 if is_tl else 3)
                cv.px(x, y, col)

    # Cardinal & Intercardinal Degree Ticks on Ivory Dial
    cx_i, cy_i = 16, 17
    for tx, ty in ((16, 9), (16, 25), (8, 17), (24, 17)):
        cv.px(tx, ty, c("navy", 1))

    # Sharp 8-Point Royal Navy & Azure Compass Rose
    # Diagonal minor points
    for sx in (-1, 1):
        for sy in (-1, 1):
            for step in range(1, 5):
                cv.px(cx_i + sx * step, cy_i + sy * step, c("blue", 4 if step < 3 else 3))
    # Cardinal major points (half-shaded navy/blue for classic nautical 3D facet!)
    for step in range(1, 7):
        # North & South
        cv.px(cx_i, cy_i - step, c("navy", 1))
        cv.px(cx_i - 1 if step < 4 else cx_i, cy_i - step, c("blue", 4) if step < 4 else c("navy", 1))
        cv.px(cx_i, cy_i + step, c("navy", 2))
        if step < 4:
            cv.px(cx_i + 1, cy_i + step, c("blue", 3))
        # West & East
        cv.px(cx_i - step, cy_i, c("navy", 2))
        if step < 4:
            cv.px(cx_i - step, cy_i - 1, c("blue", 4))
        cv.px(cx_i + step, cy_i, c("navy", 1))
        if step < 4:
            cv.px(cx_i + step, cy_i + 1, c("blue", 3))

    # Golden Wind-Vane Pointer Needle (angled NE-SW) + Crimson North Tip + Cyan Pivot Gem
    draw_line(cv, cx_i - 4, cy_i + 3, cx_i + 5, cy_i - 4, c("yellow", 4))
    cv.px(cx_i + 4, cy_i - 3, c("red", 4))
    cv.px(cx_i + 5, cy_i - 4, c("red", 3))
    cv.px(cx_i, cy_i, c("teal", 5))
    return cv


# ---------------------------------------------------------------------------
# Entrypoint — Build, Verify & Publish All 29 Sky-Island Interior Pieces
# ---------------------------------------------------------------------------
def main() -> None:
    items = [
        {
            "id": "si-f18-in-marble-gold-wall",
            "name": "천공 성전 백옥·금장 내벽",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["sky-island", "indoor", "wall", "sanctum", "marble", "gold"],
            "description": "백옥 코린트 벽기둥과 창공빛 아치 패널, 황금 코니스로 마감한 천공 성전 내벽",
            "canvas": build_marble_gold_wall(),
        },
        {
            "id": "si-f18-in-skyship-bulkhead-wall",
            "name": "비공정 선실 마호가니 격벽",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["sky-island", "indoor", "wall", "airship", "mahogany", "porthole"],
            "description": "황동 리벳 늑골과 원형 구름 선창, 기압계가 달린 비공정 선실 마호가니 격벽",
            "canvas": build_skyship_bulkhead_wall(),
        },
        {
            "id": "si-f18-in-skyship-helm-wheel",
            "name": "비공정 조타륜과 고도 계기판",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["sky-island", "indoor", "airship", "helm", "wheel", "compass"],
            "description": "황동 나침반 비너클과 고도 스로틀 레버 뒤에 설치된 마호가니·황동 비공정 조타륜",
            "canvas": build_skyship_helm_wheel(),
        },
        {
            "id": "si-f18-in-aether-engine-core",
            "name": "비공정 에테르 부유 기관 코어",
            "type": "tall_furniture",
            "w": 4,
            "h": 4,
            "tags": ["sky-island", "indoor", "airship", "engine", "aether", "crystal"],
            "description": "황동 자이로 링과 구리 배관 속 청록색 부유 수정이 빛나는 비공정 에테르 기관 코어",
            "canvas": build_aether_engine_core(),
        },
        {
            "id": "si-f18-in-starchart-holo-table",
            "name": "천공 항로 성좌 작전탁",
            "type": "low_furniture",
            "w": 4,
            "h": 3,
            "tags": ["sky-island", "indoor", "table", "starchart", "hologram", "navigation"],
            "description": "공중 군도와 별자리 항로를 푸른 홀로그램으로 투영하는 백옥·황동 성좌 작전탁",
            "canvas": build_starchart_holo_table(),
        },
        {
            "id": "si-f18-in-levitating-candelabra",
            "name": "부유 수정 촛대 조명대",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": ["sky-island", "indoor", "lamp", "candelabra", "crystal", "levitating"],
            "description": "황금 링 받침대 허공에 3개의 청록·호박빛 수정 불꽃이 떠 있는 부유 촛대",
            "canvas": build_levitating_candelabra(),
        },
        {
            "id": "si-f18-in-sun-hierophant-throne",
            "name": "대신관 황금 날개 보좌",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["sky-island", "indoor", "throne", "sanctum", "wings", "gold"],
            "description": "백옥 계단 위 황금 날개와 창공색 벨벳 방석이 놓인 대신관 보좌",
            "canvas": build_sun_hierophant_throne(),
        },
        {
            "id": "si-f18-in-winged-lectern-altar",
            "name": "바람의 성전 독서 제단",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["sky-island", "indoor", "altar", "lectern", "codex", "sanctum"],
            "description": "펼쳐진 천공 채식 필사본을 받치고 있는 황금 독수리 날개 조각 독서 제단",
            "canvas": build_winged_lectern_altar(),
        },
        {
            "id": "si-f18-in-clouddown-canopy-bed",
            "name": "구름솜 하늘빛 캐노피 침대",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["sky-island", "indoor", "bed", "canopy", "inn", "cloud"],
            "description": "반투명 하늘빛 비단 커튼과 폭신한 구름솜 이불이 깔린 백옥·금장 4주 캐노피 침대",
            "canvas": build_clouddown_canopy_bed(),
        },
        {
            "id": "si-f18-in-crew-hammock-bunk",
            "name": "비공정 선원 2단 해먹 침상",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["sky-island", "indoor", "airship", "hammock", "bunk", "crew"],
            "description": "마호가니 목재 프레임에 2단 캔버스 해먹과 선원 궤짝이 배치된 선원 침상",
            "canvas": build_crew_hammock_bunk(),
        },
        {
            "id": "si-f18-in-skytavern-brass-bar",
            "name": "비공정 선원 주점 황동 바 카운터",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": ["sky-island", "indoor", "tavern", "bar", "counter", "brass"],
            "description": "푸른 천공 리큐어 병과 생맥주 탭, 황동 발걸이가 달린 선원 주점 마호가니 바 카운터",
            "canvas": build_skytavern_brass_bar(),
        },
        {
            "id": "si-f18-in-aether-vial-cabinet",
            "name": "에테르 비약 유리 진열장",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["sky-island", "indoor", "cabinet", "potion", "aether", "vials"],
            "description": "청록·분홍·황금빛 결정 비약 플라스크가 가득 진열된 백옥·금장 유리 진열장",
            "canvas": build_aether_vial_cabinet(),
        },
        {
            "id": "si-f18-in-golden-wind-harp",
            "name": "천공 황금 하프 악기",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": ["sky-island", "indoor", "harp", "instrument", "music", "gold"],
            "description": "백옥 받침대 위 천사 날개 장식과 은빛 현이 빛나는 천공 황금 콘서트 하프",
            "canvas": build_golden_wind_harp(),
        },
        {
            "id": "si-f18-in-observatory-window-scope",
            "name": "실내 천체 관측 황동 망원경",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["sky-island", "indoor", "telescope", "observatory", "brass", "astronomy"],
            "description": "별무늬 스툴과 함께 하늘을 향해 거치된 적도의식 삼각대 황동 굴절 망원경",
            "canvas": build_observatory_window_scope(),
        },
        {
            "id": "si-f18-in-navigator-sextant-desk",
            "name": "항해사 육분의 집무 책상",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": ["sky-island", "indoor", "desk", "navigator", "sextant", "charts"],
            "description": "황동 육분의와 펼쳐진 천공 해도, 천구의, 깃펜 램프가 놓인 항해사 집무 책상",
            "canvas": build_navigator_sextant_desk(),
        },
        {
            "id": "si-f18-in-skyscroll-bookcase",
            "name": "천공 고문서 두루마리 서가",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["sky-island", "indoor", "bookcase", "scrolls", "library", "sanctum"],
            "description": "창공빛 장정 고서와 금장 두루마리 통이 빼곡히 꽂힌 백옥·삼나무 대형 서가",
            "canvas": build_skyscroll_bookcase(),
        },
        {
            "id": "si-f18-in-winged-sky-chest",
            "name": "천공 황금 날개 보물상자",
            "type": "container",
            "w": 2,
            "h": 2,
            "tags": ["sky-island", "indoor", "chest", "treasure", "wings", "container"],
            "description": "황금 날개 장식과 청록 에테르 보석 자물쇠가 빛나는 창공빛 보물상자",
            "canvas": build_winged_sky_chest(),
        },
        {
            "id": "si-f18-in-skysilk-woven-rug",
            "name": "천공 별자리 비단 카펫",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": ["sky-island", "indoor", "rug", "carpet", "constellation", "silk"],
            "description": "황금 태양 나침반 문양과 하얀 술 장식이 수놓인 로열블루 천공 비단 카펫",
            "canvas": build_skysilk_woven_rug(),
        },
        {
            "id": "si-f18-in-armillary-orrery",
            "name": "태양계 황동 행성본",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": ["sky-island", "indoor", "orrery", "armillary", "astronomy", "brass"],
            "description": "백옥 기둥 위 회전하는 황동 고리와 보석 행성들이 궤도를 그리는 천체 행성본",
            "canvas": build_armillary_orrery(),
        },
        {
            "id": "si-f18-in-floating-orb-lamp",
            "name": "공중 부유 에테르 구슬 스탠드",
            "type": "tall_furniture",
            "w": 1,
            "h": 3,
            "tags": ["sky-island", "indoor", "lamp", "orb", "aether", "floating"],
            "description": "가느다란 황금 연꽃 받침대 위에 청록빛 에테르 구체가 공중 부유하는 조명 스탠드",
            "canvas": build_floating_orb_lamp(),
        },
        {
            "id": "si-f18-in-cloud-porcelain-teaset",
            "name": "구름 자기 다과 원탁",
            "type": "low_furniture",
            "w": 3,
            "h": 3,
            "tags": ["sky-island", "indoor", "table", "teaset", "porcelain", "inn"],
            "description": "청화 구름 자기 주전자와 베리 타르트가 차려진 백옥 대리석 다과 원탁과 의자 세트",
            "canvas": build_cloud_porcelain_teaset(),
        },
        {
            "id": "si-f18-in-aether-condenser-rig",
            "name": "구름이슬 연금 증류기",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["sky-island", "indoor", "alchemy", "condenser", "copper", "aether"],
            "description": "나선형 구리 냉각관과 유리 플라스크로 청록 구름이슬을 정제하는 연금 증류기",
            "canvas": build_aether_condenser_rig(),
        },
        {
            "id": "si-f18-in-skyknight-armor-stand",
            "name": "천공 기사 은빛 날개 갑주대",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": ["sky-island", "indoor", "armor", "knight", "wings", "sanctum"],
            "description": "황금 날개 투구와 푸른 망토, 은빛 판금 갑옷과 대검을 거치한 천공 기사 갑주대",
            "canvas": build_skyknight_armor_stand(),
        },
        {
            "id": "si-f18-in-cargo-hold-net-crates",
            "name": "선창 그물 고정 화물 상자",
            "type": "container",
            "w": 3,
            "h": 2,
            "tags": ["sky-island", "indoor", "cargo", "crates", "airship", "container"],
            "description": "삼베 그물로 단단히 결박된 낙인 목재 화물 상자와 황동 에테르 봄베 묶음",
            "canvas": build_cargo_hold_net_crates(),
        },
        {
            "id": "si-f18-in-reception-quill-counter",
            "name": "비공정 탑승 수속 카운터",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": ["sky-island", "indoor", "counter", "reception", "inn", "airship"],
            "description": "숙박·탑승 명부와 깃펜, 황동 호출 종, 탑승권 꽂이가 놓인 백옥·금장 수속 카운터",
            "canvas": build_reception_quill_counter(),
        },
        {
            "id": "si-f18-in-wall-winged-crest",
            "name": "벽걸이 천공 왕국 날개 문장",
            "type": "wall_mounted",
            "w": 2,
            "h": 2,
            "hang": True,
            "tags": ["sky-island", "indoor", "wall-mounted", "crest", "shield", "wings"],
            "description": "황금 날개와 은빛 검이 교차된 창공빛 천공 왕국 벽걸이 방패 문장",
            "canvas": build_wall_winged_crest(),
        },
        {
            "id": "si-f18-in-wall-brass-propeller",
            "name": "벽걸이 기념 황동 프로펠러",
            "type": "wall_mounted",
            "w": 3,
            "h": 1,
            "hang": True,
            "tags": ["sky-island", "indoor", "wall-mounted", "propeller", "airship", "brass"],
            "description": "광택 나는 삼나무 날개 끝에 황동 보호대를 씌운 2엽 비공정 기념 벽걸이 프로펠러",
            "canvas": build_wall_brass_propeller(),
        },
        {
            "id": "si-f18-in-wall-cloud-porthole",
            "name": "구름바다 보이는 원형 선창",
            "type": "wall_mounted",
            "w": 2,
            "h": 2,
            "hang": True,
            "tags": ["sky-island", "indoor", "wall-mounted", "porthole", "window", "clouds"],
            "description": "리벳 박힌 황동 테두리 너머 푸른 하늘과 흰 구름바다가 펼쳐진 원형 벽걸이 선창",
            "canvas": build_wall_cloud_porthole(),
        },
        {
            "id": "si-f18-in-wall-wind-compass",
            "name": "벽걸이 황동 풍향 나침반 시계",
            "type": "wall_mounted",
            "w": 2,
            "h": 2,
            "hang": True,
            "tags": ["sky-island", "indoor", "wall-mounted", "compass", "dial", "brass"],
            "description": "8방위 푸른 나침반 장미와 황금 풍향 바늘이 새겨진 원형 벽걸이 풍향 나침반 시계",
            "canvas": build_wall_wind_compass(),
        },
    ]

    verify_and_publish("a20", "sky-island", items)


if __name__ == "__main__":
    main()
