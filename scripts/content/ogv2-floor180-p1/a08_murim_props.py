#!/usr/bin/env python3
"""Floor 180 Phase 1 Worker A08 — Murim-Wuxia Outdoor Martial Arts, Market & Nature Props (22 pieces).

Authors 22 authentic 16px-grid 3/4 top-down Wuxia outdoor props, stalls, vehicles,
structures, and nature pieces strictly locked to `fable-city.json`
(0 palette violations, binary alpha, 0 #000000).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import TRANSPARENT, Canvas, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Shared Pixel-Art Helpers
# ---------------------------------------------------------------------------

def draw_line(cv: Canvas, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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


def ellipse_outline(
    cv: Canvas, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]
) -> None:
    for y in range(max(0, int(cy - ry - 1)), min(cv.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(cv.w, int(cx + rx + 2))):
            d = ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2
            if 0.72 <= d <= 1.18:
                cv.px(x, y, col)


def ground_shadow_ellipse(cv: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Grounded contact shadow using asphalt[0] only on transparent pixels."""
    sc = c("asphalt", 0)
    for y in range(max(0, int(cy - ry - 1)), min(cv.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(cv.w, int(cx + rx + 2))):
            if ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1.0:
                if cv.get(x, y)[3] == 0:
                    cv.px(x, y, sc)


def draw_lantern(cv: Canvas, cx: int, top_y: int, small: bool = False) -> None:
    """3/4 red-and-gold Wuxia silk lantern with tassel."""
    cv.px(cx, top_y, c("yellow", 3))
    if small:
        cv.hline(cx - 1, cx + 2, top_y + 1, c("yellow", 4))
        cv.rect(cx - 2, top_y + 2, cx + 3, top_y + 6, c("red", 3))
        cv.vline(cx - 2, top_y + 2, top_y + 6, c("red", 1))
        cv.vline(cx + 2, top_y + 2, top_y + 6, c("red", 1))
        cv.rect(cx - 1, top_y + 3, cx + 1, top_y + 5, c("orange", 4))
        cv.px(cx, top_y + 3, c("yellow", 5))
        cv.hline(cx - 1, cx + 2, top_y + 6, c("yellow", 3))
        cv.px(cx, top_y + 7, c("red", 4))
        cv.px(cx, top_y + 8, c("yellow", 4))
    else:
        cv.hline(cx - 2, cx + 3, top_y + 1, c("yellow", 4))
        cv.ellipse_fill(cx, top_y + 5, 4.2, 3.6, c("red", 2))
        cv.ellipse_fill(cx - 0.5, top_y + 4.8, 3.0, 2.8, c("red", 4))
        cv.rect(cx - 1, top_y + 4, cx + 1, top_y + 6, c("orange", 5))
        cv.px(cx - 1, top_y + 4, c("yellow", 5))
        # Vertical silk ribs
        cv.vline(cx - 3, top_y + 3, top_y + 8, c("red", 1))
        cv.vline(cx + 3, top_y + 3, top_y + 8, c("red", 0))
        cv.hline(cx - 2, cx + 3, top_y + 8, c("yellow", 4))
        cv.px(cx, top_y + 9, c("yellow", 3))
        cv.px(cx, top_y + 10, c("red", 4))
        cv.px(cx - 1, top_y + 11, c("red", 3))
        cv.px(cx + 1, top_y + 11, c("red", 2))


def draw_wheel_34(cv: Canvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Iron-rimmed spoked timber wheel in 3/4 view."""
    cv.ellipse_fill(cx, cy, rx + 1, ry + 1, c("ink", 0))
    cv.ellipse_fill(cx, cy, rx, ry, c("steel", 4))
    cv.ellipse_fill(cx, cy, rx - 1, ry - 1, c("wood", 4))
    cv.ellipse_fill(cx, cy, rx - 2, max(2, ry - 2), c("ink", 0))
    # Spokes
    for dx, dy in [(-rx + 2, 0), (rx - 2, 0), (0, -ry + 2), (0, ry - 2), (-rx + 3, -ry + 3), (rx - 3, ry - 3), (-rx + 3, ry - 3), (rx - 3, -ry + 3)]:
        draw_line(cv, cx, cy, cx + dx, cy + dy, c("cedar", 4))
    # Hub
    cv.rect(cx - 1, cy - 1, cx + 2, cy + 2, c("steel", 5))
    cv.px(cx - 1, cy - 1, c("yellow", 4))


# ---------------------------------------------------------------------------
# 1. mu-f18-prop-giant-sword-stele (3x5 = 48x80)
# ---------------------------------------------------------------------------

def build_giant_sword_stele() -> Canvas:
    cv = Canvas(3, 5)
    cx = 24

    # Ground shadow beneath stepped granite pedestal
    ground_shadow_ellipse(cv, cx + 2, 73, 19, 5)

    # Bottom stepped octagonal granite plinth (y=62..75)
    cv.outline_box(6, 68, 42, 75, c("stone", 3), c("ink", 0), hi=c("stone", 5), sh=c("kawara", 1))
    # 3/4 top bevel of lower step (y=63..68)
    for y in range(63, 69):
        ins = 68 - y
        cv.hline(6 + ins, 42 - ins, y, c("stone", 5 if y < 66 else 4))
        cv.px(6 + ins, y, c("ink", 0))
        cv.px(41 - ins, y, c("ink", 0))
    cv.hline(11, 37, 63, c("ink", 0))
    # Step vertical joints
    for jx in (14, 24, 34):
        cv.vline(jx, 69, 74, c("stone", 1))
        cv.vline(jx + 1, 69, 74, c("stone", 4))

    # Carved lotus granite pedestal body (y=48..65)
    cv.ellipse_fill(cx, 62, 14, 4, c("ink", 0))
    cv.ellipse_fill(cx, 61, 13, 3.5, c("stone", 2))
    # Waist band with carved relief (y=56..61)
    cv.outline_box(12, 55, 36, 62, c("stone", 3), c("ink", 0), hi=c("stone", 5), sh=c("stone", 1))
    for lx in range(14, 35, 4):
        cv.rect(lx, 57, lx + 2, 60, c("kawara", 2))
        cv.px(lx, 57, c("stone", 5))

    # Carved lotus petals ring + 3/4 top basin (y=45..56)
    cv.ellipse_fill(cx, 52, 15, 5.5, c("ink", 0))
    cv.ellipse_fill(cx, 52, 14, 4.6, c("stone", 4))
    # Individual lotus petals around front rim
    for px0 in range(11, 36, 4):
        cv.rect(px0, 52, px0 + 3, 56, c("stone", 5 if px0 < 24 else 3))
        cv.px(px0 + 1, 51, c("stone", 6 if px0 < 24 else 4))
        cv.px(px0 + 3, 53, c("stone", 1))
    # 3/4 top flat granite socket platform
    cv.ellipse_fill(cx, 49, 12, 3.8, c("stone", 5))
    cv.ellipse_fill(cx - 1, 48.5, 9, 2.5, c("stone", 6))
    ellipse_outline(cv, cx, 49, 12.2, 4.0, c("stone", 2))

    # Impact fissure cracks & shattered stone chips around blade entry
    cv.hline(16, 32, 49, c("ink", 0))
    draw_line(cv, 17, 49, 13, 52, c("ink", 0))
    draw_line(cv, 31, 49, 35, 51, c("ink", 0))
    draw_line(cv, 21, 50, 19, 55, c("stone", 1))
    # Moss tufts on weathered plinth
    cv.rect(8, 67, 12, 70, c("moss", 3))
    cv.px(9, 67, c("moss", 5))
    cv.rect(35, 71, 39, 74, c("moss", 2))
    cv.px(36, 71, c("moss", 4))

    # Colossal Broadsword Blade (plunged into socket y=22..49)
    # Slight majestic width: 12px wide heavy fuller + twin bevels
    for y in range(21, 50):
        # Blade narrows slightly near socket due to plunge depth
        hw = 6 if y < 44 else (5 if y < 48 else 4)
        cv.px(cx - hw - 1, y, c("ink", 0))
        cv.px(cx + hw, y, c("ink", 0))
        for x in range(cx - hw, cx + hw):
            dx = x - cx
            if dx < -2:
                # Sunlit left steel bevel
                col = c("steel", 6 if (dx == -hw or (x + y) % 11 == 0) else 5)
            elif -2 <= dx <= 1:
                # Central engraved bronze-inlaid blood groove / fuller
                if dx == -2:
                    col = c("steel", 2)
                elif dx == 1:
                    col = c("steel", 4)
                else:
                    # Ancient gold runes/seal marks along fuller
                    col = c("yellow", 4) if (y % 5 in (1, 2) and 25 <= y <= 43) else c("kuro", 2)
            else:
                # Shaded right steel bevel
                col = c("steel", 3 if dx < hw - 1 else 4)
            cv.px(x, y, col)

    # Diagonal metallic gleam bands across broadsword face
    for gy in (27, 36):
        draw_line(cv, cx - 5, gy, cx + 4, gy + 4, c("white", 6))
        draw_line(cv, cx - 5, gy + 1, cx + 4, gy + 5, c("steel", 5))

    # Massive Bronze/Gold Dragon-Wing Crossguard (코등이, y=15..22)
    cv.outline_box(11, 17, 37, 22, c("yellow", 3), c("ink", 0), hi=c("yellow", 5), sh=c("yellow", 1))
    # Upturned dragon-horn tips on crossguard
    for sx, sgn in ((10, -1), (37, 1)):
        cv.rect(sx - 2, 14, sx + 2, 19, c("ink", 0))
        cv.rect(sx - 1, 15, sx + 1, 18, c("yellow", 4 if sgn < 0 else 3))
        cv.px(sx + sgn, 13, c("yellow", 5))
        cv.px(sx, 14, c("yellow", 5))
    # Central jade/crimson boss on guard
    cv.rect(cx - 3, 16, cx + 3, 22, c("yellow", 4))
    cv.rect(cx - 2, 17, cx + 2, 21, c("red", 3))
    cv.px(cx - 1, 17, c("red", 5))

    # Two-handed Wrapped Hilt + Colossal Ring/Lotus Pommel (y=2..16)
    for y in range(7, 17):
        cv.px(cx - 3, y, c("ink", 0))
        cv.px(cx + 2, y, c("ink", 0))
        # Diamond cord wrap
        wrap = (y % 2 == 0)
        cv.px(cx - 2, y, c("red", 4 if wrap else 2))
        cv.px(cx - 1, y, c("yellow", 4) if not wrap else c("red", 3))
        cv.px(cx, y, c("red", 3 if wrap else 1))
        cv.px(cx + 1, y, c("red", 1))

    # Heavy bronze ring pommel at top (y=2..8)
    cv.ellipse_fill(cx - 0.5, 5, 5, 3.5, c("ink", 0))
    cv.ellipse_fill(cx - 0.5, 5, 4, 2.6, c("yellow", 4))
    cv.px(cx - 2, 3, c("yellow", 5))
    cv.px(cx - 1, 3, c("yellow", 5))
    cv.rect(cx - 1, 4, cx + 1, 6, TRANSPARENT)
    cv.px(cx - 2, 5, c("ink", 0))
    cv.px(cx + 1, 5, c("ink", 0))

    # Fluttering crimson silk sword tassel hanging from pommel (right side)
    draw_line(cv, cx + 4, 5, cx + 9, 10, c("red", 3))
    draw_line(cv, cx + 9, 10, cx + 11, 18, c("red", 4))
    draw_line(cv, cx + 8, 11, cx + 9, 19, c("red", 2))
    cv.px(cx + 9, 10, c("yellow", 4))
    cv.rect(cx + 9, 18, cx + 12, 22, c("red", 3))
    cv.px(cx + 10, 18, c("red", 5))

    return cv


# ---------------------------------------------------------------------------
# 2. mu-f18-prop-meihua-poles (4x3 = 64x48)
# ---------------------------------------------------------------------------

def build_meihua_poles() -> Canvas:
    cv = Canvas(4, 3)

    # 9 staggered-height stepping poles (3 rows back-to-front in 3/4 view)
    # Each tuple: (cx, base_y, height_px, radius_x)
    poles = [
        # Back row (tallest/medium staggered)
        (14, 23, 15, 5),
        (32, 22, 18, 5),
        (50, 24, 14, 5),
        # Middle row (staggered heights, center pole highest king-pole)
        (10, 34, 13, 5),
        (28, 33, 20, 6),
        (46, 35, 16, 5),
        # Front row (low-to-mid entry poles)
        (17, 44, 11, 5),
        (35, 45, 14, 5),
        (53, 43, 10, 5),
    ]

    # Subtle packed training ground shadow network first
    for cx, by, h, rx in poles:
        ground_shadow_ellipse(cv, cx + 3, by + 1, rx + 3, 3.0)

    # Sort by base_y ascending so front poles cleanly overlap rear bases
    for idx, (cx, by, h, rx) in enumerate(sorted(poles, key=lambda t: t[1])):
        ty = by - h
        # Stone collar socket embedded in earth at pole foot
        cv.ellipse_fill(cx, by, rx + 2, 2.8, c("ink", 0))
        cv.ellipse_fill(cx, by - 0.5, rx + 1, 2.0, c("stone", 3))
        cv.hline(cx - rx, cx - 1, by - 1, c("stone", 5))

        # Cylindrical timber post body
        for y in range(ty + 2, by):
            cv.px(cx - rx, y, c("ink", 0))
            cv.px(cx + rx, y, c("ink", 0))
            iron_hoop = (y == ty + 5 or y == by - 3)
            for x in range(cx - rx + 1, cx + rx):
                dx = x - cx
                if iron_hoop:
                    col = c("steel", 5 if dx < 0 else (3 if dx < 2 else 1))
                else:
                    # Bark/grain shading left-lit
                    grain = ((x * 3 + y + idx) % 7 == 0)
                    if dx <= -rx + 2:
                        col = c("cedar", 4 if not grain else 3)
                    elif dx <= 0:
                        col = c("wood", 5 if not grain else 4)
                    elif dx <= 2:
                        col = c("wood", 3)
                    else:
                        col = c("wood", 1 if not grain else 2)
                cv.px(x, y, col)
        # Bottom rounded edge of pole in stone socket
        cv.hline(cx - rx + 1, cx + rx, by, c("ink", 0))

        # Crisp 3/4 Top Stepping Face (essential 3/4 read!)
        cv.ellipse_fill(cx, ty + 2, rx, 3.0, c("ink", 0))
        cv.ellipse_fill(cx, ty + 1.8, rx - 0.8, 2.2, c("cedar", 5))
        cv.ellipse_fill(cx - 0.5, ty + 1.6, rx - 2.2, 1.3, c("cedar", 6))
        # Concentric wood ring & martial shoe scuff mark in center
        cv.px(cx, ty + 2, c("cedar", 3))
        cv.px(cx + 1, ty + 2, c("cedar", 4))

    return cv


# ---------------------------------------------------------------------------
# 3. mu-f18-prop-iron-palm-wok (2x2 = 32x32)
# ---------------------------------------------------------------------------

def build_iron_palm_wok() -> Canvas:
    cv = Canvas(2, 2)
    cx = 16

    ground_shadow_ellipse(cv, cx + 1, 28, 12, 3.5)

    # Round/octagonal brick furnace brazier (y=16..29)
    cv.outline_box(5, 17, 27, 28, c("brick", 3), c("ink", 0), hi=c("brick", 5), sh=c("brick", 1))
    cv.brick_course(6, 18, 26, 27, ramp="brick", base_i=3, mortar_i=1, hi_i=5, row_h=3, brick_w=6)
    # curved bottom corners
    cv.px(5, 27, TRANSPARENT)
    cv.px(26, 27, TRANSPARENT)
    cv.hline(6, 26, 28, c("ink", 0))
    # Left sunlit brick highlight & right shadow
    cv.vline(6, 18, 27, c("brick", 5))
    cv.vline(25, 18, 27, c("brick", 1))

    # Arched front stoke-hole blazing with hot orange/yellow charcoal embers
    cv.rect(11, 21, 21, 28, c("ink", 0))
    cv.rect(12, 22, 20, 27, c("red", 2))
    cv.rect(13, 23, 19, 27, c("orange", 3))
    cv.rect(14, 24, 18, 27, c("orange", 5))
    cv.hline(15, 17, 25, c("yellow", 5))
    # Brick arch lintel over firebox
    cv.hline(11, 21, 21, c("brick", 4))
    cv.px(11, 22, c("brick", 2))
    cv.px(20, 22, c("brick", 1))

    # Wide heavy cast-iron Wok resting on top (y=6..19)
    # Twin side loop iron handles
    cv.outline_box(2, 10, 6, 15, c("kuro", 3), c("ink", 0))
    cv.px(3, 12, TRANSPARENT)
    cv.outline_box(26, 10, 30, 15, c("kuro", 2), c("ink", 0))
    cv.px(28, 12, TRANSPARENT)

    # Outer wok belly & 3/4 wide circular rim
    cv.ellipse_fill(cx, 14, 12.5, 6.2, c("ink", 0))
    cv.ellipse_fill(cx, 13.8, 11.5, 5.2, c("kuro", 2))
    # Sunlit metallic lip of iron wok
    cv.ellipse_fill(cx, 12.2, 11.5, 4.8, c("steel", 4))
    cv.ellipse_fill(cx + 0.5, 12.5, 10.2, 4.0, c("kuro", 1))

    # Mounded heated Black Iron Sand (철사) inside the wok (3/4 top surface)
    cv.ellipse_fill(cx, 12.5, 9.5, 3.6, c("kuro", 1))
    cv.ellipse_fill(cx - 1, 12.0, 7.5, 2.8, c("kuro", 2))
    cv.ellipse_fill(cx - 1.5, 11.5, 5.0, 1.9, c("kuro", 3))
    # Granular iron sand sparkle + buried glowing red-orange heat flecks + twin palm strike craters!
    for sx, sy, col in [
        (10, 12, c("kuro", 4)), (13, 10, c("kuro", 4)), (18, 11, c("kuro", 3)),
        (21, 13, c("kuro", 2)), (12, 13, c("orange", 4)), (17, 13, c("orange", 3)),
        (15, 11, c("red", 3)), (19, 12, c("orange", 4)),
    ]:
        cv.px(sx, sy, col)
    # Palm depression dark pocket
    cv.rect(13, 12, 15, 13, c("kuro", 0))
    cv.rect(17, 11, 19, 12, c("kuro", 0))

    # Faint rising heat/smoke wisps above hot iron sand
    for wx, wy in [(13, 6), (12, 4), (13, 3), (19, 7), (20, 5), (19, 3)]:
        cv.px(wx, wy, c("coolwhite", 3 if wy > 4 else 4))

    # Small cloth-wrapped iron-palm conditioning sandbag leaning by base left
    cv.outline_box(3, 23, 8, 28, c("cream", 3), c("ink", 0), hi=c("cream", 5))
    cv.px(5, 25, c("red", 3))

    return cv


# ---------------------------------------------------------------------------
# 4. mu-f18-prop-archery-straw-targets (4x2 = 64x32)
# ---------------------------------------------------------------------------

def _draw_single_straw_target(cv: Canvas, cx: int, cy: int, arrows: list[tuple[int, int]]) -> None:
    ground_shadow_ellipse(cv, cx + 1, 28, 12, 3.0)

    # Rear support leg of wooden tripod (3/4 depth behind target)
    draw_line(cv, cx + 2, cy - 8, cx + 9, 27, c("ink", 0))
    draw_line(cv, cx + 1, cy - 8, cx + 8, 27, c("wood", 2))

    # Front left & right wooden tripod legs extending above and below target
    # Top crossed apex above target
    draw_line(cv, cx - 3, 2, cx + 2, 7, c("wood", 4))
    draw_line(cv, cx + 3, 2, cx - 2, 7, c("wood", 5))
    cv.rect(cx - 2, 4, cx + 3, 6, c("straw", 4))  # Hemp rope lashing at apex
    cv.px(cx - 3, 2, c("ink", 0))
    cv.px(cx + 3, 2, c("ink", 0))

    # Lower legs + horizontal cross-brace
    for sgn in (-1, 1):
        draw_line(cv, cx + sgn * 4, cy + 5, cx + sgn * 9, 29, c("ink", 0))
        draw_line(cv, cx + sgn * 3, cy + 5, cx + sgn * 8, 29, c("cedar", 4 if sgn < 0 else 2))
        draw_line(cv, cx + sgn * 3 + 1, cy + 5, cx + sgn * 8 + 1, 29, c("wood", 2))
    cv.hline(cx - 7, cx + 8, 25, c("wood", 4))
    cv.hline(cx - 7, cx + 8, 26, c("ink", 0))

    # Thick 3/4 coiled straw target cylinder (back/top straw rim shifted up-right by 2px for thickness)
    cv.ellipse_fill(cx + 2, cy - 1, 9.5, 9.5, c("ink", 0))
    cv.ellipse_fill(cx + 1.5, cy - 1, 8.5, 8.5, c("straw", 3))
    # Sunlit top-left straw coil rim
    cv.ellipse_fill(cx - 0.5, cy - 1.5, 8.5, 8.5, c("straw", 5))

    # Front target face (concentric straw -> white -> blue -> red -> yellow bullseye)
    cv.ellipse_fill(cx, cy, 8.8, 8.8, c("ink", 0))
    cv.ellipse_fill(cx, cy, 7.8, 7.8, c("straw", 4))
    # Braided straw texture ticks around outer border
    for ang in range(0, 360, 30):
        rad = math.radians(ang)
        tx = int(round(cx + 7.0 * math.cos(rad)))
        ty = int(round(cy + 7.0 * math.sin(rad)))
        cv.px(tx, ty, c("straw", 2))

    cv.ellipse_fill(cx, cy, 6.2, 6.2, c("white", 5))
    cv.ellipse_fill(cx, cy, 4.6, 4.6, c("navy", 3))
    cv.ellipse_fill(cx, cy, 3.1, 3.1, c("red", 3))
    cv.ellipse_fill(cx, cy, 1.5, 1.5, c("yellow", 4))
    cv.px(cx, cy, c("red", 2))

    # Stuck feathered arrows jutting forward-left in 3/4 perspective
    for ax, ay in arrows:
        # Impact shadow point
        cv.px(ax + 1, ay + 1, c("ink", 0))
        # Wooden shaft angling out toward viewer/top-left
        draw_line(cv, ax, ay, ax - 6, ay - 3, c("cedar", 5))
        draw_line(cv, ax, ay + 1, ax - 5, ay - 2, c("ink", 0))
        # Crisp white/crimson feather fletching at tail
        cv.rect(ax - 8, ay - 5, ax - 5, ay - 2, c("white", 6))
        cv.px(ax - 8, ay - 5, c("red", 4))
        cv.px(ax - 7, ay - 2, c("red", 3))


def build_archery_straw_targets() -> Canvas:
    cv = Canvas(4, 2)
    _draw_single_straw_target(cv, 16, 15, [(16, 15), (19, 12)])
    _draw_single_straw_target(cv, 47, 15, [(47, 15), (44, 17), (49, 14)])

    # Small quiver of spare arrows between the two targets (x=30..35, y=18..29)
    ground_shadow_ellipse(cv, 32, 28, 4, 2)
    cv.outline_box(30, 19, 35, 29, c("wood", 3), c("ink", 0), hi=c("cedar", 4))
    cv.hline(30, 35, 23, c("yellow", 3))
    for qx in (31, 32, 33):
        cv.vline(qx, 15, 19, c("cedar", 5))
        cv.px(qx, 14, c("white", 6) if qx != 32 else c("red", 4))
    return cv


# ---------------------------------------------------------------------------
# 5. mu-f18-veh-biaoju-escort-wagon (5x3 = 80x48)
# ---------------------------------------------------------------------------

def build_biaoju_escort_wagon() -> Canvas:
    cv = Canvas(5, 3)

    # Ground shadow under heavy wagon & front shafts
    ground_shadow_ellipse(cv, 40, 41, 28, 5)
    ground_shadow_ellipse(cv, 12, 38, 10, 2.5)

    # Far-side wheels peeking above/behind bed in 3/4 top-down perspective
    draw_wheel_34(cv, 26, 20, 6, 4)
    draw_wheel_34(cv, 57, 20, 6, 4)

    # Twin heavy front horse-draft shafts extending left (x=3..20, y=26..35)
    draw_line(cv, 4, 25, 20, 23, c("wood", 4))
    draw_line(cv, 4, 26, 20, 24, c("ink", 0))
    draw_line(cv, 3, 32, 20, 30, c("cedar", 5))
    draw_line(cv, 3, 33, 20, 31, c("wood", 2))
    draw_line(cv, 3, 34, 20, 32, c("ink", 0))
    # Crossbar yoke on shafts
    draw_line(cv, 7, 25, 6, 33, c("steel", 4))
    cv.px(3, 32, c("steel", 5))
    cv.px(4, 25, c("steel", 5))

    # Wagon 3/4 Bed Platform (top deck y=18..31, armored side skirt y=31..38)
    cv.outline_box(16, 18, 69, 32, c("cedar", 3), c("ink", 0), hi=c("cedar", 5))
    # Planked deck lines on visible 3/4 bed floor
    for py in range(20, 31, 3):
        cv.hline(17, 68, py, c("wood", 2))
    # Back rail fence along top edge (y=14..19)
    cv.outline_box(17, 14, 68, 19, c("wood", 4), c("ink", 0), hi=c("cedar", 5))
    for rx in range(21, 66, 6):
        cv.rect(rx, 15, rx + 4, 18, c("wood", 2))

    # Loaded Cargo: 3 Sealed Ironbound Biaoju Treasure Chests on 3/4 wagon bed!
    chests = [
        (20, 15, 34, 27),  # Left chest
        (35, 14, 50, 27),  # Center big chest
        (51, 16, 65, 28),  # Right chest
    ]
    for x0, y0, x1, y1 in chests:
        # 3/4 lid top plane (4px deep)
        cv.outline_box(x0, y0, x1, y0 + 5, c("wood", 5), c("ink", 0), hi=c("cedar", 5))
        # Front face of chest
        cv.outline_box(x0, y0 + 4, x1, y1, c("darkwood", 4), c("ink", 0), sh=c("darkwood", 1))
        # Heavy steel strapping bands
        for bx in (x0 + 2, x1 - 3):
            cv.vline(bx, y0 + 1, y1 - 1, c("steel", 4))
            cv.px(bx, y0 + 1, c("steel", 6))
        # Brass lockplate + red paper Biaoju seal strip (봉인 부적)
        mx = (x0 + x1) // 2
        cv.rect(mx - 1, y0 + 5, mx + 2, y0 + 8, c("yellow", 4))
        cv.px(mx, y0 + 6, c("yellow", 5))
        # Diagonal crossed red/white paper seal
        draw_line(cv, mx - 3, y0 + 2, mx + 2, y0 + 9, c("white", 5))
        cv.px(mx - 2, y0 + 3, c("red", 4))
        cv.px(mx + 1, y0 + 8, c("red", 3))

    # Coiled escort rope & oilcloth tarp bundle at rear right
    cv.ellipse_fill(64, 26, 3.5, 2.5, c("straw", 4))
    cv.px(63, 25, c("straw", 5))

    # Front/Side Armored Timber Wagon Skirt + Iron Studs (y=29..38)
    cv.outline_box(16, 29, 69, 38, c("wood", 3), c("ink", 0), hi=c("cedar", 5), sh=c("darkwood", 2))
    # Iron corner plates & vertical braces
    for sx in (17, 32, 46, 66):
        cv.rect(sx, 30, sx + 2, 37, c("steel", 3))
        cv.px(sx, 30, c("steel", 5))
        cv.px(sx, 35, c("steel", 5))
    # Escort spear strapped horizontally along side of wagon!
    cv.hline(22, 62, 33, c("cedar", 5))
    cv.hline(22, 62, 34, c("ink", 0))
    cv.rect(19, 32, 23, 35, c("red", 4))  # Red horsehair spear tassel
    cv.hline(15, 20, 33, c("steel", 6))    # Spearhead tip

    # Near-side heavy iron-rimmed spoked wheels (front & rear, y=31..43)
    draw_wheel_34(cv, 27, 37, 7, 6)
    draw_wheel_34(cv, 56, 37, 7, 6)

    # Tall Escort Pennant Pole + Fluttering Crimson & Gold Dragon Flag (표기, x=56..77, y=1..24)
    cv.vline(58, 2, 26, c("ink", 0))
    cv.vline(57, 2, 26, c("cedar", 5))
    # Spear-finial & red tassel at pole peak
    cv.px(57, 1, c("yellow", 5))
    cv.rect(56, 2, 59, 4, c("yellow", 4))
    # Serrated fluttering pennant streaming right (x=59..77, y=3..15)
    for x in range(59, 77):
        wave = int(round(math.sin((x - 59) * 0.45) * 1.2))
        y_top = 3 + wave
        # Swallowtail / flame notch on right edge
        y_bot = 13 + wave
        if x >= 72 and ((x + wave) % 3 == 0):
            continue
        for y in range(y_top, y_bot + 1):
            if y in (y_top, y_bot) or x == 59 or (x >= 73 and (y - y_top) % 2 == 0):
                col = c("yellow", 4 if y == y_top else 3)
            else:
                col = c("red", 4 if x < 67 else 3)
            cv.px(x, y, col)
    # Golden coiled dragon/emblem motif in center of crimson flag
    for dx, dy in [(62, 6), (63, 5), (64, 5), (65, 6), (66, 7), (65, 8), (63, 8), (62, 9), (64, 10), (67, 9), (68, 7), (69, 6)]:
        cv.px(dx, dy, c("yellow", 5))
    cv.px(63, 6, c("orange", 4))

    return cv


# ---------------------------------------------------------------------------
# 6. mu-f18-veh-jiangnan-sampan (5x2 = 80x32)
# ---------------------------------------------------------------------------

def build_jiangnan_sampan() -> Canvas:
    cv = Canvas(5, 2)

    # Gentle water/ground contact shadow under curved hull
    ground_shadow_ellipse(cv, 41, 26, 34, 4)

    # Curved Wooden Sampan Hull in 3/4 Top-Down View (x=4..76, y=10..27)
    # Upturned bow (left) and stern (right), wide beam in middle showing interior planks!
    for x in range(4, 76):
        u = (x - 39.5) / 36.0  # -1.0 .. +1.0
        # Sheer curve lifts up at bow & stern
        sheer_lift = int(round((u * u) * 5.5))
        half_beam = max(1.2, (1.0 - u ** 2) * 7.2)
        cy = 18.5 - sheer_lift * 0.55
        y_far = int(round(cy - half_beam * 0.55))
        y_deck_bot = int(round(cy + half_beam * 0.48))
        y_hull_bot = y_deck_bot + max(2, int(round(4.5 * (1.0 - 0.45 * u * u))))

        # Far gunwale rail
        cv.px(x, y_far - 1, c("ink", 0))
        cv.px(x, y_far, c("cedar", 5))

        # Interior 3/4 wooden deck planks + cross ribs
        for y in range(y_far + 1, y_deck_bot):
            if x % 9 == 0:
                col = c("wood", 2)  # Boat rib frame
            elif (y % 2 == 0):
                col = c("floorwood", 4 if u < 0.2 else 3)
            else:
                col = c("cedar", 3)
            cv.px(x, y, col)

        # Near gunwale rail (bright top lip)
        cv.px(x, y_deck_bot, c("cedar", 6 if abs(u) < 0.6 else 5))
        cv.px(x, y_deck_bot + 1, c("wood", 4))

        # Curved outer timber hull side planks
        for y in range(y_deck_bot + 2, y_hull_bot):
            col = c("wood", 3 if y == y_deck_bot + 2 else (2 if y < y_hull_bot - 1 else 1))
            cv.px(x, y, col)
        cv.px(x, y_hull_bot, c("ink", 0))

    # Upturned carved prow & stern end caps
    cv.rect(3, 12, 6, 16, c("wood", 4))
    cv.px(3, 12, c("cedar", 5))
    cv.rect(74, 11, 77, 16, c("wood", 3))
    cv.px(75, 11, c("cedar", 5))

    # Fore & aft wooden thwart benches inside open deck
    for bx in (16, 63):
        cv.rect(bx - 1, 14, bx + 2, 20, c("cedar", 5))
        cv.vline(bx + 2, 14, 20, c("wood", 1))

    # Central Arched Woven Bamboo Canopy (오봉선 乌篷, x=25..56, y=5..21)
    for x in range(25, 57):
        # Arched barrel-vault roof profile
        for y in range(6, 20):
            # Canopy curves from far side (y=6) over peak (y=5..8) down to near gunwale (y=19)
            if y == 6 or y == 19:
                col = c("ink", 0)
            elif x in (25, 56, 40, 41):
                # Arched split-bamboo structural ribs
                col = c("wood", 4 if y < 12 else 2)
            else:
                # Woven straw/bamboo mat diamond texture, sunlit on upper half
                weave = ((x + y) % 3 == 0)
                if y < 9:
                    col = c("straw", 5 if not weave else 4)
                elif y < 14:
                    col = c("straw", 4 if not weave else 3)
                else:
                    col = c("straw", 3 if not weave else 1)
            cv.px(x, y, col)
    # Dark arched cabin entrance visible on left (bow-facing) end of canopy!
    for y in range(9, 19):
        w_in = 3 if 11 <= y <= 17 else 2
        for dx in range(w_in):
            cv.px(26 + dx, y, c("darkwood", 0 if dx > 0 else 2))
    # Trim arch border on left opening
    cv.vline(25, 7, 19, c("straw", 5))

    # Long bamboo punting pole (삿대) resting diagonally along near gunwale
    draw_line(cv, 12, 21, 71, 19, c("straw", 5))
    draw_line(cv, 12, 22, 71, 20, c("moss", 2))
    for nx in range(16, 70, 7):
        cv.px(nx, 21 if nx < 42 else 20, c("wood", 3))

    # Curved bow lantern post + Glowing Red River Lantern at prow (x=7..13, y=3..14)
    draw_line(cv, 12, 14, 9, 4, c("wood", 4))
    draw_line(cv, 9, 4, 6, 5, c("wood", 5))
    draw_lantern(cv, 6, 5, small=True)

    # Woven wine jug / conical bamboo hat sitting on stern bench
    cv.ellipse_fill(67, 16, 3, 2, c("straw", 4))
    cv.px(67, 15, c("straw", 5))

    return cv


# ---------------------------------------------------------------------------
# 7. mu-f18-prop-steamed-bun-stall (4x3 = 64x48)
# ---------------------------------------------------------------------------

def build_steamed_bun_stall() -> Canvas:
    cv = Canvas(4, 3)

    ground_shadow_ellipse(cv, 33, 43, 27, 4)

    # Rear bamboo canopy poles (behind counter)
    for px in (9, 54):
        cv.vline(px, 12, 42, c("wood", 2))
        cv.vline(px + 1, 12, 42, c("ink", 0))

    # Lower Wooden Street Kitchen Counter + Brick Stove Left (y=24..43)
    # Left brick steamer stove (x=8..28, y=25..43)
    cv.outline_box(8, 25, 29, 43, c("brick", 3), c("ink", 0), hi=c("brick", 5), sh=c("brick", 1))
    cv.brick_course(9, 27, 28, 42, ramp="brick", base_i=3, mortar_i=1, hi_i=4, row_h=3, brick_w=5)
    # Glowing stove firebox at bottom-left
    cv.rect(14, 36, 23, 42, c("ink", 0))
    cv.rect(15, 37, 22, 42, c("orange", 4))
    cv.hline(16, 21, 39, c("yellow", 5))

    # Right wooden prep counter + shelf (x=28..56, y=25..43)
    cv.outline_box(28, 25, 56, 31, c("cedar", 4), c("ink", 0), hi=c("cedar", 6))
    # Counter front apron & legs
    cv.outline_box(29, 30, 55, 36, c("wood", 3), c("ink", 0), sh=c("wood", 1))
    cv.outline_box(30, 36, 54, 41, c("darkwood", 2), c("ink", 0))
    # Flour sack & soy jar stored on lower shelf
    cv.ellipse_fill(36, 39, 4, 2.5, c("cream", 5))
    cv.px(36, 38, c("red", 3))
    cv.ellipse_fill(46, 39, 3, 2.5, c("cha", 4))
    cv.vline(29, 30, 43, c("wood", 4))
    cv.vline(54, 30, 43, c("wood", 3))

    # 3/4 Countertop surface (y=21..26)
    cv.outline_box(8, 21, 56, 26, c("cedar", 5), c("ink", 0), hi=c("cedar", 6))
    # Iron cauldron rim set into left stove top
    cv.ellipse_fill(18, 23, 8, 2.5, c("kuro", 2))

    # Two Stacks of Round Bamboo Steamers (찜통, x=10..27)
    # Tall left stack (3 tiers, closed woven dome lid)
    for tier, ty in enumerate((20, 16, 12)):
        cv.outline_box(10, ty, 20, ty + 5, c("straw", 3), c("ink", 0), hi=c("straw", 5))
        cv.hline(11, 19, ty + 2, c("cedar", 3))
    cv.ellipse_fill(15, 12, 5, 2.0, c("straw", 5))
    cv.px(15, 11, c("wood", 4))  # Woven lid handle

    # Front-right steamer stack (2 tiers, OPEN top showing plump white steamed baozi!)
    for ty in (21, 17):
        cv.outline_box(19, ty, 29, ty + 5, c("straw", 4), c("ink", 0), hi=c("straw", 5))
        cv.hline(20, 28, ty + 2, c("cedar", 3))
    cv.ellipse_fill(24, 17, 5, 2.2, c("wood", 2))
    # 4 plump white baozi buns inside open steamer!
    for bx, by in [(22, 16), (26, 16), (21, 17), (25, 17)]:
        cv.rect(bx - 1, by - 1, bx + 2, by + 1, c("white", 6))
        cv.px(bx + 1, by, c("cream", 4))

    # Prep counter items: wooden dough board, rolling pin, fresh buns & condiment jars
    cv.rect(32, 22, 44, 25, c("floorwood", 5))
    cv.hline(34, 41, 21, c("cedar", 6))  # Rolling pin
    cv.px(36, 23, c("white", 6))
    cv.px(39, 23, c("white", 6))
    # Vinegar & chili oil jars
    cv.rect(47, 20, 50, 24, c("teal", 4))
    cv.px(48, 19, c("red", 4))
    cv.rect(51, 21, 54, 24, c("white", 5))
    cv.px(52, 21, c("blue", 3))

    # Sloped 3/4 Cloth Stall Awning Canopy (y=2..14) + front corner poles
    for px in (7, 56):
        cv.vline(px, 10, 44, c("cedar", 4))
        cv.vline(px + 1, 10, 44, c("ink", 0))

    # Sloped cloth canopy top (cream/kinari striped cloth with red scalloped valance)
    for y in range(3, 12):
        ins = (11 - y) // 2
        lx, rx = 5 + ins, 59 - ins
        for x in range(lx, rx):
            if x in (lx, rx - 1) or y == 3:
                col = c("ink", 0)
            else:
                stripe = ((x // 5) % 2 == 0)
                if stripe:
                    col = c("cream", 6 if y < 7 else 5)
                else:
                    col = c("kinari", 4 if y < 7 else 3)
            cv.px(x, y, col)
    # Red scalloped cloth valance along front eave (y=11..14)
    for x in range(5, 59):
        dip = 1 if ((x // 4) % 2 == 0) else 0
        cv.px(x, 11, c("red", 4))
        cv.px(x, 12, c("red", 3))
        if dip:
            cv.px(x, 13, c("yellow", 4))
            cv.px(x, 14, c("ink", 0))
        else:
            cv.px(x, 13, c("ink", 0))

    # Hanging wooden menu sign plaque on right pole (만두 패)
    cv.outline_box(50, 14, 55, 22, c("cedar", 5), c("ink", 0))
    cv.vline(52, 16, 20, c("ink", 0))

    # Billowing white steam curls rising above steamers (drawn over awning front edge!)
    for sx, sy, r in [(15, 9, 2), (17, 6, 2), (14, 4, 1), (24, 14, 2), (25, 11, 2), (23, 8, 1)]:
        cv.ellipse_fill(sx, sy, r, max(1, r - 0.5), c("white", 6))
        cv.px(sx + 1, sy + 1, c("coolwhite", 4))

    return cv


# ---------------------------------------------------------------------------
# 8. mu-f18-prop-noodle-soup-stall (4x3 = 64x48)
# ---------------------------------------------------------------------------

def build_noodle_soup_stall() -> Canvas:
    cv = Canvas(4, 3)

    # Ground shadows under left cooking cart & right low wooden bench (평상)
    ground_shadow_ellipse(cv, 19, 42, 15, 4)
    ground_shadow_ellipse(cv, 47, 42, 14, 4)

    # --- LEFT: Noodle Soup Cooking Counter & Hanging Noodle Rack (x=4..33) ---
    # Overhead wooden frame for hanging fresh hand-pulled noodle strands
    for px in (6, 30):
        cv.vline(px, 4, 26, c("wood", 4))
        cv.vline(px + 1, 4, 26, c("ink", 0))
    cv.outline_box(5, 3, 32, 6, c("cedar", 5), c("ink", 0))

    # Hanging pale cream/straw noodle curtains on two rods (x=19..29, y=6..18)
    cv.hline(18, 30, 7, c("straw", 4))
    for nx in range(19, 29):
        bot = 17 if (nx % 3 != 0) else 16
        for ny in range(8, bot):
            cv.px(nx, ny, c("cream", 6 if nx % 2 == 0 else 4))
        cv.px(nx, bot, c("straw", 3))

    # Red cloth shop pennant on left post
    cv.outline_box(8, 6, 15, 15, c("red", 3), c("ink", 0), hi=c("red", 4))
    cv.vline(11, 8, 13, c("yellow", 5))

    # Stove & Counter Body (x=5..33, y=22..42)
    cv.outline_box(5, 22, 33, 27, c("cedar", 5), c("ink", 0), hi=c("cedar", 6))
    cv.outline_box(5, 27, 20, 42, c("brick", 3), c("ink", 0), sh=c("brick", 1))
    cv.brick_course(6, 28, 19, 41, ramp="brick", base_i=3, mortar_i=1, hi_i=4, row_h=3, brick_w=5)
    # Glowing stove mouth
    cv.rect(9, 36, 16, 41, c("ink", 0))
    cv.rect(10, 37, 15, 41, c("orange", 4))
    cv.hline(11, 14, 39, c("yellow", 5))

    # Wooden cabinet right side of stall
    cv.outline_box(20, 27, 33, 42, c("wood", 3), c("ink", 0), hi=c("wood", 4), sh=c("wood", 1))
    cv.vline(26, 28, 41, c("ink", 0))

    # Wide Boiling Broth Cauldron on left stove (cx=13, cy=22)
    cv.ellipse_fill(13, 22, 7.5, 3.8, c("ink", 0))
    cv.ellipse_fill(13, 22, 6.5, 3.0, c("kuro", 3))
    # Rich golden simmering bone/beef broth inside cauldron!
    cv.ellipse_fill(13, 22, 5.2, 2.2, c("yellow", 4))
    cv.ellipse_fill(12, 21.8, 3.5, 1.4, c("cream", 6))
    cv.px(15, 22, c("foliage", 5))  # Scallion greens
    cv.px(11, 22, c("white", 6))    # Broth bubble
    # Wooden ladle handle sticking out
    draw_line(cv, 15, 21, 19, 16, c("cedar", 5))
    # Steam wisps over broth
    for sx, sy in [(11, 17), (12, 14), (11, 11), (15, 16), (16, 13)]:
        cv.px(sx, sy, c("white", 6))

    # Stacked Blue-and-White Porcelain Bowls + Chopstick Holder on counter (x=22..31)
    for by in (23, 21, 19):
        cv.outline_box(22, by, 27, by + 3, c("white", 5), c("blue", 2))
        cv.hline(23, 26, by, c("white", 6))
    # Bamboo chopstick cylinder
    cv.outline_box(28, 20, 32, 25, c("straw", 3), c("ink", 0))
    cv.vline(29, 17, 20, c("cedar", 5))
    cv.vline(30, 17, 20, c("wood", 4))

    # --- RIGHT: Low Wooden Dining Platform / Bench (평상, x=35..61, y=26..42) ---
    # 4 sturdy corner legs
    for lx in (36, 58):
        cv.rect(lx, 35, lx + 3, 42, c("ink", 0))
        cv.rect(lx + 1, 35, lx + 2, 41, c("wood", 3))
    for lx in (39, 55):
        cv.rect(lx, 33, lx + 2, 38, c("wood", 1))

    # Wide 3/4 slatted wooden bench platform top (y=26..36)
    cv.outline_box(35, 26, 61, 36, c("floorwood", 4), c("ink", 0), hi=c("cedar", 6), sh=c("wood", 2))
    # Slatted plank lines across 평상 top
    for sx in range(39, 59, 4):
        cv.vline(sx, 27, 34, c("wood", 2))
        cv.vline(sx + 1, 27, 34, c("cedar", 5))
    # Front rail thickness
    cv.hline(36, 60, 34, c("wood", 3))
    cv.hline(36, 60, 35, c("ink", 0))

    # Two hot bowls of noodles + chopsticks + teapot served on the 평상!
    for bx, by in [(41, 28), (51, 30)]:
        cv.ellipse_fill(bx, by + 1, 3.2, 2.0, c("ink", 0))
        cv.ellipse_fill(bx, by + 0.5, 2.4, 1.5, c("white", 6))
        cv.px(bx, by, c("orange", 4))     # Chili/broth
        cv.px(bx - 1, by, c("cream", 5))  # Noodles
        cv.px(bx + 1, by, c("foliage", 5))
        cv.px(bx, by - 3, c("white", 5))  # Tiny steam puff
    # Small clay wine/tea pot
    cv.ellipse_fill(47, 28, 2.0, 1.6, c("cha", 4))
    cv.px(47, 27, c("cha", 6))

    return cv


# ---------------------------------------------------------------------------
# 9. mu-f18-prop-scroll-painting-stall (3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_scroll_painting_stall() -> Canvas:
    cv = Canvas(3, 3)

    ground_shadow_ellipse(cv, 24, 42, 20, 4)

    # Rear Tall A-Frame Bamboo Display Rack (x=5..43, y=3..35)
    # Rear angled legs peeking behind
    draw_line(cv, 8, 4, 12, 34, c("moss", 2))
    draw_line(cv, 39, 4, 35, 34, c("moss", 2))
    # Main bamboo uprights & top horizontal rail
    for px in (6, 41):
        cv.vline(px, 3, 38, c("moss", 4))
        cv.vline(px + 1, 3, 38, c("ink", 0))
        for ny in range(7, 36, 6):
            cv.hline(px - 1, px + 2, ny, c("straw", 5))
    cv.outline_box(4, 3, 44, 6, c("straw", 4), c("ink", 0), hi=c("straw", 5))

    # 4 Hanging Scrolls (산수화·경맥도 족자) suspended from top bamboo bar (y=6..26)
    scroll_specs = [
        (9, 16, "navy", "mountain"),
        (17, 24, "rooftile", "acupoint"),
        (25, 32, "teal", "bamboo"),
        (33, 40, "red", "sword"),
    ]
    for x0, x1, silk_ramp, motif in scroll_specs:
        # Hanging string
        mx = (x0 + x1) // 2
        cv.px(mx, 5, c("straw", 5))
        # Silk mounting border
        cv.outline_box(x0, 6, x1, 25, c(silk_ramp, 3), c("ink", 0), hi=c(silk_ramp, 4))
        # Inner rice-paper painting panel
        cv.rect(x0 + 1, 8, x1 - 1, 23, c("cream", 6))
        if motif == "mountain":
            draw_line(cv, x0 + 1, 20, mx, 13, c("kawara", 2))
            draw_line(cv, mx, 13, x1 - 2, 19, c("kawara", 3))
            cv.rect(x0 + 2, 19, x1 - 2, 22, c("kawara", 4))
            cv.px(x1 - 3, 10, c("red", 3))  # Red artist seal
        elif motif == "acupoint":
            # Martial meridian figure silhouette + red dantian acupoints
            cv.vline(mx, 10, 20, c("ink", 1))
            cv.hline(mx - 1, mx + 2, 13, c("ink", 1))
            cv.px(mx, 12, c("red", 4))
            cv.px(mx, 15, c("red", 4))
            cv.px(mx, 18, c("blue", 3))
        elif motif == "bamboo":
            cv.vline(x0 + 2, 10, 22, c("foliage", 3))
            cv.px(x0 + 3, 12, c("foliage", 4))
            cv.px(x0 + 3, 16, c("foliage", 2))
            cv.px(x1 - 3, 20, c("red", 3))
        else:
            draw_line(cv, x0 + 2, 20, x1 - 3, 11, c("steel", 3))
            cv.px(x0 + 2, 21, c("yellow", 4))
            cv.px(x1 - 3, 19, c("red", 3))
        # Bottom wooden scroll roller rod with knob ends
        cv.hline(x0 - 1, x1 + 1, 25, c("wood", 4))
        cv.px(x0 - 1, 25, c("yellow", 4))
        cv.px(x1, 25, c("yellow", 4))

    # Front Low Display Table / Woven Mat Counter with Stitched Secret Manuals (비급 좌판, y=27..43)
    cv.outline_box(5, 27, 43, 37, c("straw", 4), c("ink", 0), hi=c("straw", 5))
    cv.outline_box(5, 36, 43, 42, c("wood", 3), c("ink", 0), sh=c("darkwood", 1))
    # Table legs
    cv.rect(7, 41, 10, 44, c("darkwood", 2))
    cv.rect(38, 41, 41, 44, c("darkwood", 2))

    # Bound Blue-Thread Martial Manuals (선장본 비급, navy covers + white thread spine + white title strip!)
    books = [
        (8, 28, 15, 35, "navy"),
        (16, 29, 23, 36, "navy"),
        (24, 28, 31, 35, "blue"),
    ]
    for bx0, by0, bx1, by1, bramp in books:
        # Stacked thickness edge
        cv.hline(bx0, bx1, by1, c("white", 5))
        cv.outline_box(bx0, by0, bx1, by1, c(bramp, 2), c("ink", 0), hi=c(bramp, 4))
        # White stitched binding along right/left spine + vertical white title slip
        for sy in range(by0 + 1, by1 - 1, 2):
            cv.px(bx0 + 1, sy, c("white", 6))
        cv.vline(bx1 - 3, by0 + 2, by1 - 2, c("white", 6))

    # Rolled scroll bundle + celadon brush pot & inkstone on right end of table
    cv.outline_box(33, 25, 38, 32, c("teal", 3), c("ink", 0), hi=c("teal", 5))
    cv.vline(34, 21, 25, c("cedar", 5))
    cv.px(34, 20, c("ink", 0))  # Calligraphy brush tip
    cv.vline(36, 22, 25, c("straw", 5))
    # Rolled paper scrolls sticking out
    cv.hline(32, 41, 33, c("cream", 6))
    cv.hline(32, 41, 34, c("red", 3))

    return cv


# ---------------------------------------------------------------------------
# 10. mu-f18-prop-jade-curio-stall (3x2 = 48x32)
# ---------------------------------------------------------------------------

def build_jade_curio_stall() -> Canvas:
    cv = Canvas(3, 2)

    ground_shadow_ellipse(cv, 24, 27, 20, 4)

    # Wooden stall legs peeking beneath crimson table skirt
    for lx in (7, 38):
        cv.rect(lx, 23, lx + 3, 28, c("darkwood", 2))
        cv.vline(lx, 23, 28, c("ink", 0))

    # Crimson Brocade Tablecloth Top Plane (y=10..20) + Pleated Overhanging Skirt (y=19..26)
    cv.outline_box(5, 10, 43, 20, c("red", 3), c("ink", 0), hi=c("red", 4))
    # Gold brocade border along 3/4 tabletop
    cv.outline_box(7, 11, 41, 19, c("red", 2), c("yellow", 3))

    # Front pleated red cloth skirt with golden trim tassel hem
    cv.outline_box(5, 19, 43, 26, c("red", 2), c("ink", 0), sh=c("red", 0))
    cv.hline(6, 42, 24, c("yellow", 4))
    for px in range(8, 41, 5):
        cv.vline(px, 20, 24, c("red", 1))
        cv.vline(px + 1, 20, 24, c("red", 4))
        cv.px(px, 25, c("yellow", 3))

    # Curio 1 (Left): Carved Emerald/Jade Bi Disc (옥벽) upright on darkwood stand (x=9..17, y=4..16)
    cv.rect(10, 14, 16, 17, c("darkwood", 3))
    cv.hline(9, 17, 16, c("ink", 0))
    cv.ellipse_fill(13, 10, 4.2, 4.2, c("ink", 0))
    cv.ellipse_fill(13, 10, 3.4, 3.4, c("teal", 4))
    cv.ellipse_fill(12.3, 9.3, 2.2, 2.2, c("teal", 5))
    cv.px(11, 8, c("green", 5))
    # Central perforation hole of Jade Bi disc!
    cv.rect(12, 9, 14, 11, c("red", 2))
    cv.px(13, 10, c("ink", 0))

    # Smaller flat jade ring lying on cloth
    cv.ellipse_fill(18, 16, 2.4, 1.5, c("green", 4))
    cv.px(18, 16, c("red", 2))

    # Curio 2 (Center): Tall Long-Necked Celadon Vase (청자 화병, x=21..28, y=2..16)
    cv.ellipse_fill(24, 12, 3.8, 4.2, c("ink", 0))
    cv.ellipse_fill(24, 12, 3.0, 3.4, c("teal", 3))
    cv.ellipse_fill(23.2, 11.2, 1.8, 2.2, c("teal", 5))
    # Slender neck & flared mouth
    cv.rect(23, 5, 26, 9, c("teal", 4))
    cv.vline(23, 5, 9, c("teal", 5))
    cv.vline(26, 5, 10, c("ink", 0))
    cv.vline(22, 5, 9, c("ink", 0))
    cv.hline(22, 27, 4, c("teal", 5))
    cv.hline(22, 27, 3, c("ink", 0))
    cv.px(23, 10, c("white", 6))  # Porcelain specular glint

    # Second squat celadon incense jar
    cv.ellipse_fill(29, 15, 2.5, 2.0, c("midori", 5))
    cv.px(28, 14, c("teal", 5))

    # Curio 3 (Right): Polished Golden-Bronze Mirror (동경) on easel + small antique box (x=32..41)
    cv.rect(33, 14, 39, 17, c("darkwood", 2))
    cv.ellipse_fill(36, 10, 4.0, 4.0, c("ink", 0))
    cv.ellipse_fill(36, 10, 3.2, 3.2, c("yellow", 3))
    cv.ellipse_fill(35.5, 9.5, 2.2, 2.2, c("yellow", 5))
    cv.px(34, 8, c("white", 6))    # Mirror shine
    cv.px(36, 10, c("orange", 4))  # Central boss knob

    return cv


# ---------------------------------------------------------------------------
# 11. mu-f18-prop-herb-sun-rack (3x3 = 48x48)
# ---------------------------------------------------------------------------

def _draw_herb_tray(cv: Canvas, cx: int, cy: int, rx: int, ry: int, kind: str) -> None:
    """Tilted woven bamboo sun-drying tray filled with medicinal herbs."""
    cv.ellipse_fill(cx, cy + 1, rx + 1, ry + 1, c("ink", 0))
    # Bamboo rim & crosshatch woven interior
    cv.ellipse_fill(cx, cy, rx, ry, c("straw", 5))
    cv.ellipse_fill(cx, cy + 0.5, rx - 1.5, ry - 1.2, c("straw", 3))
    for y in range(cy - ry + 2, cy + ry - 1):
        for x in range(cx - rx + 2, cx + rx - 1):
            if ((x - cx) / max(1, rx - 1.5)) ** 2 + ((y - cy) / max(1, ry - 1.2)) ** 2 <= 1.0:
                if (x + y) % 2 == 0:
                    cv.px(x, y, c("straw", 4))

    if kind == "ginseng":
        # Forked red/golden ginseng roots (홍삼/산삼)
        for gx, gy in [(cx - 4, cy - 1), (cx, cy - 2), (cx + 3, cy - 1)]:
            draw_line(cv, gx, gy - 1, gx + 1, gy + 3, c("orange", 4))
            cv.px(gx, gy - 2, c("red", 4))
            cv.px(gx - 1, gy + 2, c("cream", 5))
            cv.px(gx + 2, gy + 3, c("cream", 4))
    elif kind == "lingzhi":
        # Glossy crimson-gold Lingzhi mushrooms (영지버섯)
        for lx, ly in [(cx - 3, cy - 1), (cx + 3, cy - 1), (cx, cy + 2)]:
            cv.ellipse_fill(lx, ly, 2.5, 1.8, c("maple", 3))
            cv.ellipse_fill(lx - 0.4, ly - 0.3, 1.6, 1.1, c("red", 4))
            cv.px(lx - 1, ly - 1, c("yellow", 5))
    elif kind == "green_herbs":
        # Fresh emerald medicinal leaves & flower buds
        for hx, hy, ci in [
            (cx - 4, cy, 4), (cx - 1, cy - 2, 5), (cx + 3, cy - 1, 4),
            (cx - 2, cy + 2, 3), (cx + 2, cy + 2, 5), (cx, cy, 2),
        ]:
            cv.rect(hx - 1, hy - 1, hx + 2, hy + 1, c("foliage", ci))
        cv.px(cx - 2, cy - 1, c("yellow", 5))
        cv.px(cx + 2, cy + 1, c("red", 4))
    else:
        # Sliced astragalus / dried roots & green-moss mugwort
        for hx, hy in [(cx - 4, cy - 1), (cx + 2, cy - 2), (cx - 2, cy + 2)]:
            cv.rect(hx - 1, hy - 1, hx + 2, hy + 1, c("moss", 4))
        for rx0, ry0 in [(cx, cy - 1), (cx + 3, cy + 1), (cx - 1, cy + 1)]:
            cv.rect(rx0, ry0, rx0 + 2, ry0 + 2, c("cream", 5))
            cv.px(rx0, ry0, c("yellow", 4))


def build_herb_sun_rack() -> Canvas:
    cv = Canvas(3, 3)

    ground_shadow_ellipse(cv, 24, 42, 19, 4)

    # A-Frame Wooden & Bamboo Tiered Drying Rack Frame (x=5..43, y=5..43)
    # Rear legs
    draw_line(cv, 10, 6, 6, 39, c("wood", 2))
    draw_line(cv, 37, 6, 41, 39, c("wood", 2))
    # Front sloped side rails
    for lx0, ly0, lx1, ly1 in [(9, 6, 5, 42), (38, 6, 42, 42)]:
        draw_line(cv, lx0, ly0, lx1, ly1, c("cedar", 4))
        draw_line(cv, lx0 + 1, ly0, lx1 + 1, ly1, c("ink", 0))
    # Horizontal bamboo crossbars for upper & lower tiers
    for by, x0, x1 in [(13, 8, 40), (28, 6, 42), (38, 6, 42)]:
        cv.hline(x0, x1, by, c("straw", 4))
        cv.hline(x0, x1, by + 1, c("ink", 0))

    # Woven herb gathering basket + bundled dried herbs under the rack (y=34..42)
    cv.ellipse_fill(24, 39, 6, 3.5, c("ink", 0))
    cv.ellipse_fill(24, 38.5, 5, 2.8, c("straw", 3))
    cv.ellipse_fill(24, 37.5, 4, 1.8, c("foliage", 4))
    cv.px(23, 37, c("red", 4))

    # 4 Tilted Woven Bamboo Trays on 2 Tiers:
    # Upper tier: Ginseng (left) + Lingzhi (right)
    _draw_herb_tray(cv, 16, 12, 9, 5, "ginseng")
    _draw_herb_tray(cv, 32, 12, 9, 5, "lingzhi")
    # Lower tier (slightly forward & wider): Green medicinal herbs (left) + Sliced roots/mugwort (right)
    _draw_herb_tray(cv, 15, 26, 9, 6, "green_herbs")
    _draw_herb_tray(cv, 33, 26, 9, 6, "roots_moss")

    return cv


# ---------------------------------------------------------------------------
# 12. mu-f18-nat-weeping-willow (4x5 = 64x80)
# ---------------------------------------------------------------------------

def build_weeping_willow() -> Canvas:
    cv = Canvas(4, 5)

    # Ground shadow & mossy riverside root mound (y=66..76)
    ground_shadow_ellipse(cv, 33, 73, 21, 5)

    # Flared gnarled willow roots & trunk leaning slightly gracefully (y=34..74)
    for y in range(36, 73):
        prog = (y - 36) / 36.0
        lean = int(round(math.sin(prog * 2.2) * 3.0))
        cx = 31 + lean
        hw = int(round(3.5 + prog * 3.5 + (3.0 if prog > 0.82 else 0.0)))
        cv.px(cx - hw - 1, y, c("ink", 0))
        cv.px(cx + hw, y, c("ink", 0))
        for x in range(cx - hw, cx + hw):
            dx = x - cx
            fissure = ((x * 3 + y) % 7 == 0)
            if dx < -hw // 2:
                col = c("wood", 5 if not fissure else 3)
            elif dx <= 1:
                col = c("wood", 4 if not fissure else 2)
            else:
                col = c("darkwood", 3 if not fissure else 1)
            cv.px(x, y, col)
    # Root toes & moss patches
    for rx, ry in [(23, 72), (28, 74), (35, 74), (40, 72)]:
        cv.ellipse_fill(rx, ry, 3.2, 1.8, c("wood", 3 if rx < 32 else 2))
        cv.hline(rx - 2, rx + 3, ry + 1, c("ink", 0))
    cv.rect(25, 70, 29, 73, c("moss", 4))
    cv.px(26, 70, c("moss", 5))

    # Main spreading upper limbs (visible through gaps in hanging curtains)
    for bx1, by1 in [(16, 22), (25, 16), (39, 17), (48, 23)]:
        draw_line(cv, 31, 38, bx1, by1, c("darkwood", 3))
        draw_line(cv, 32, 38, bx1 + 1, by1, c("ink", 0))

    # Back-layer dark willow canopy dome + deep curtain backdrop
    cv.ellipse_fill(32, 22, 25, 15, c("foliage", 1))
    for sx in range(8, 56, 3):
        dist = abs(sx - 32) / 25.0
        top_y = int(14 + dist * 10)
        bot_y = int(56 - dist * 8 + ((sx * 7) % 7))
        for y in range(top_y, bot_y):
            if (y + sx) % 5 != 0:
                cv.px(sx, y, c("midori", 2 if sx > 32 else 3))

    # 3/4 Upper Domed Crown Leaf Masses (top-left lit emerald clusters)
    crown_pods = [
        (22, 16, 11, 7, "foliage", 5),
        (34, 13, 12, 7, "foliage", 4),
        (44, 19, 10, 7, "midori", 4),
        (15, 23, 9, 6, "foliage", 4),
        (28, 20, 11, 6, "lawn", 4),
        (39, 23, 10, 6, "foliage", 3),
    ]
    for cx0, cy0, rx, ry, rmp, ci in crown_pods:
        cv.ellipse_fill(cx0, cy0 + 1, rx + 0.8, ry + 0.8, c("foliage", 1))
        cv.ellipse_fill(cx0, cy0, rx, ry, c(rmp, ci))
        cv.ellipse_fill(cx0 - 2, cy0 - 1.5, rx * 0.55, ry * 0.55, c("foliage", min(6, ci + 1)))

    # Signature Cascading Curtains of Emerald Willow Fronds (수양버들 늘어진 가지, y=14..63)
    # 19 distinct swaying vertical frond strands with clustered 2px leaf beads!
    for i, base_x in enumerate(range(7, 58, 3)):
        dist = abs(base_x - 31.5) / 26.0
        y_start = int(round(13 + (dist ** 1.5) * 12 + (i % 2) * 2))
        # Outer curtains cascade very low (y~62), center opens slightly (y~50..56) so trunk reads!
        trunk_gap = 9 if 26 <= base_x <= 36 else 0
        y_end = int(round(62 - dist * 7 - trunk_gap + ((i * 5) % 6)))
        sunlit = base_x < 35
        for y in range(y_start, y_end):
            sway = int(round(math.sin((y + i * 3) * 0.22) * 1.1))
            xx = base_x + sway
            t = (y - y_start) / max(1, y_end - y_start)
            if t < 0.28:
                col = c("foliage", 6 if sunlit else 5)
            elif t < 0.62:
                col = c("foliage", 5 if sunlit else 4) if (i % 2 == 0) else c("midori", 5 if sunlit else 4)
            elif t < 0.88:
                col = c("lawn", 3 if sunlit else 2)
            else:
                col = c("midori", 6 if sunlit else 4)  # Tender pale-jade frond tips
            cv.px(xx, y, col)
            # Paired leaf-bead cluster every 3px along strand
            if (y + i) % 3 == 0 and y < y_end - 2:
                cv.px(xx + (1 if sunlit else -1), y, c("foliage", 2 if not sunlit else 4))

    # Crisp dark outline crispness on upper crown silhouette
    for x in range(8, 56):
        for y in range(5, 28):
            if cv.get(x, y)[3] == 255 and cv.get(x, y - 1)[3] == 0 and cv.get(x - 1, y)[3] == 0:
                cv.px(x, y - 1, c("foliage", 0))

    return cv


# ---------------------------------------------------------------------------
# 13. mu-f18-nat-ancient-cliff-pine (4x4 = 64x64)
# ---------------------------------------------------------------------------

def _draw_pine_cloud_pad(cv: Canvas, cx: int, cy: int, rx: int, ry: int, bright: bool = True) -> None:
    """Flat-topped layered cloud-like Wuxia pine needle pad (구름 소나무 잎단)."""
    lobes = [
        (-int(rx * 0.52), 1, max(3, int(rx * 0.50)), max(2, int(ry * 0.72))),
        (0, -1, max(4, int(rx * 0.62)), max(3, int(ry * 0.85))),
        (int(rx * 0.52), 1, max(3, int(rx * 0.48)), max(2, int(ry * 0.70))),
        (-int(rx * 0.25), -2, max(3, int(rx * 0.45)), max(2, int(ry * 0.65))),
        (int(rx * 0.25), -1, max(3, int(rx * 0.45)), max(2, int(ry * 0.65))),
    ]
    # Deep dark needle shadow shelf underneath scalloped lobes
    for dx, dy, lrx, lry in lobes:
        cv.ellipse_fill(cx + dx, cy + dy + 2, lrx + 0.8, lry + 0.5, c("ink", 0))
    for dx, dy, lrx, lry in lobes:
        cv.ellipse_fill(cx + dx, cy + dy + 1, lrx, lry, c("foliage", 1))
    for dx, dy, lrx, lry in lobes:
        cv.ellipse_fill(cx + dx, cy + dy, lrx - 0.5, max(1.5, lry - 0.5), c("foliage", 3))
    # Sunlit flat-clustered upper needle tufts
    hi_i = 5 if bright else 4
    top_i = 6 if bright else 5
    for dx, dy, crx, cry in [
        (-rx * 0.48, -ry * 0.22, rx * 0.38, ry * 0.44),
        (-rx * 0.12, -ry * 0.42, rx * 0.42, ry * 0.46),
        (rx * 0.34, -ry * 0.20, rx * 0.35, ry * 0.40),
    ]:
        cv.ellipse_fill(cx + dx, cy + dy, max(2.0, crx), max(1.5, cry), c("foliage", hi_i))
    # Radiating pine-needle cluster highlights & dark crevices
    for nx in range(cx - rx + 3, cx + rx - 3, 4):
        cv.rect(nx, cy - ry + 1, nx + 2, cy - ry + 3, c("foliage", top_i))
        cv.px(nx - 1, cy - ry + 2, c("foliage", hi_i))
        cv.px(nx + 2, cy + 1, c("foliage", 0))


def build_ancient_cliff_pine() -> Canvas:
    cv = Canvas(4, 4)

    # Ground shadow & craggy cliff-edge stone boulder gripped by pine roots (x=10..42, y=45..60)
    ground_shadow_ellipse(cv, 28, 58, 19, 4)
    cv.ellipse_fill(24, 53, 13, 6, c("ink", 0))
    cv.ellipse_fill(24, 52.5, 12, 5, c("stone", 3))
    cv.ellipse_fill(21, 50.5, 8, 3.2, c("stone", 5))
    cv.rect(26, 53, 34, 57, c("kawara", 2))
    cv.rect(15, 49, 20, 52, c("moss", 4))

    # Dramatically Twisted S-Curve Darkwood Pine Trunk & Sweeping Cliff Branch!
    # Path points (x, y, radius) winding left -> sweeping dramatically right like Mount Hua welcoming pine
    spine = [
        (22, 51, 4), (19, 46, 4), (16, 41, 4), (17, 36, 4),
        (22, 32, 3), (28, 29, 3), (34, 27, 3), (39, 23, 2), (35, 17, 2),
    ]
    for i in range(len(spine) - 1):
        x0, y0, r0 = spine[i]
        x1, y1, r1 = spine[i + 1]
        for s in range(12):
            t = s / 11.0
            px = int(round(x0 * (1 - t) + x1 * t))
            py = int(round(y0 * (1 - t) + y1 * t))
            rr = max(2, int(round(r0 * (1 - t) + r1 * t)))
            cv.ellipse_fill(px, py, rr + 1, rr + 0.5, c("ink", 0))
            cv.ellipse_fill(px, py, rr, max(1.5, rr - 0.3), c("darkwood", 3))
            cv.ellipse_fill(px - 0.8, py - 0.6, max(1.0, rr - 1.0), max(1.0, rr - 1.0), c("darkwood", 5))
            if (px + py) % 3 == 0:
                cv.px(px + 1, py + 1, c("darkwood", 1))

    # Long sweeping welcoming lower-right branch (영객송 팔가지, x=28..55, y=31..38)
    for s in range(18):
        t = s / 17.0
        bx = int(round(27 + t * 25))
        by = int(round(31 + math.sin(t * 3.0) * 3.5 + t * 2))
        cv.rect(bx - 1, by - 1, bx + 2, by + 2, c("ink", 0))
        cv.rect(bx, by - 1, bx + 1, by + 1, c("darkwood", 4 if t < 0.6 else 3))

    # Left counter-balance branch
    draw_line(cv, 17, 37, 9, 29, c("ink", 0))
    draw_line(cv, 17, 36, 9, 28, c("darkwood", 4))
    # Exposed deadwood jin snag
    draw_line(cv, 22, 31, 20, 26, c("stone", 5))

    # 5 Layered Flat Cloud-Like Pine Needle Pads (from back/lower to top crown)
    _draw_pine_cloud_pad(cv, 12, 26, 10, 5, bright=True)    # Left mid pad
    _draw_pine_cloud_pad(cv, 50, 34, 11, 5, bright=False)   # Far-right sweeping cliff pad
    _draw_pine_cloud_pad(cv, 44, 22, 12, 5, bright=True)    # Upper-right pad
    _draw_pine_cloud_pad(cv, 23, 17, 12, 5, bright=True)    # Upper-left crown pad
    _draw_pine_cloud_pad(cv, 34, 10, 14, 6, bright=True)    # Highest apex cloud pad

    return cv


# ---------------------------------------------------------------------------
# 14. mu-f18-nat-emerald-bamboo-grove (3x4 = 48x64)
# ---------------------------------------------------------------------------

def _draw_bamboo_leaf_spray(cv: Canvas, cx: int, cy: int, ramp: str, bright_i: int) -> None:
    """Cluster of sharp lance-shaped Wuxia bamboo leaves."""
    blades = [
        (-6, -2, -1, 0),
        (6, -2, 1, 0),
        (-5, 3, -1, 0),
        (5, 3, 1, 0),
        (0, 5, 0, 1),
        (-3, -4, 0, -1),
        (3, -4, 0, -1),
    ]
    for dx, dy, ox, oy in blades:
        draw_line(cv, cx, cy, cx + dx, cy + dy, c(ramp, bright_i))
        draw_line(cv, cx + ox, cy + oy, cx + dx // 2, cy + dy // 2, c("foliage", 1))
    cv.rect(cx - 2, cy - 1, cx + 2, cy + 2, c(ramp, bright_i))


def build_emerald_bamboo_grove() -> Canvas:
    cv = Canvas(3, 4)

    ground_shadow_ellipse(cv, 24, 59, 17, 4)

    # Mossy forest floor rock & young bamboo shoots (죽순) at base (y=52..60)
    cv.ellipse_fill(24, 57, 15, 3.8, c("ink", 0))
    cv.ellipse_fill(24, 56.5, 14, 3.0, c("moss", 2))
    cv.ellipse_fill(16, 56, 5, 2.5, c("stone", 3))
    cv.px(15, 55, c("stone", 5))
    # Two conical bamboo shoots
    for sx, sy in [(11, 54), (35, 55)]:
        cv.vline(sx, sy - 3, sy + 2, c("straw", 4))
        cv.vline(sx + 1, sy - 2, sy + 2, c("cha", 3))
        cv.px(sx, sy - 4, c("foliage", 5))

    # 7 Segmented Green Bamboo Stalks (취죽, varied widths 2..3px & slight organic lean)
    stalks = [
        (11, 56, 17, 2, "lawn", 2),
        (15, 57, 12, 3, "foliage", 4),
        (19, 58, 10, 3, "foliage", 5),
        (24, 58,  8, 3, "foliage", 5),
        (28, 57, 13, 2, "lawn", 3),
        (32, 58, 11, 3, "foliage", 4),
        (37, 56, 16, 2, "lawn", 3),
    ]
    for idx, (bx, y_bot, y_top, w, rmp, hi) in enumerate(stalks):
        lean_dir = -1 if idx < 3 else (1 if idx > 3 else 0)
        for y in range(y_top, y_bot + 1):
            t = (y_bot - y) / max(1, y_bot - y_top)
            xx = bx + int(round(lean_dir * (t ** 1.6) * 2.2))
            is_node = ((y + idx * 2) % 7 == 0)
            if is_node:
                # Crisp pale bamboo culm node ring!
                cv.hline(xx - 1, xx + w + 1, y, c("straw", 5))
                cv.hline(xx, xx + w, y + 1, c("foliage", 1))
            else:
                cv.px(xx - 1, y, c("foliage", 0))
                cv.px(xx, y, c(rmp, hi))
                if w >= 2:
                    cv.px(xx + 1, y, c(rmp, max(1, hi - 1)))
                if w >= 3:
                    cv.px(xx + 2, y, c("foliage", 2))
                cv.px(xx + w, y, c("foliage", 0))

    # Mid-height side leaf sprigs shooting from stalk nodes
    _draw_bamboo_leaf_spray(cv, 9, 36, "foliage", 5)
    _draw_bamboo_leaf_spray(cv, 39, 39, "lawn", 4)
    _draw_bamboo_leaf_spray(cv, 15, 29, "foliage", 5)
    _draw_bamboo_leaf_spray(cv, 34, 30, "foliage", 4)

    # Lush Clustered Bamboo Leafy Crown (3/4 layered canopy y=3..26)
    cv.ellipse_fill(24, 15, 19, 10, c("foliage", 1))
    crown_sprays = [
        (13, 18, "foliage", 4),
        (35, 19, "lawn", 3),
        (24, 20, "foliage", 4),
        (16, 12, "foliage", 5),
        (31, 12, "lawn", 4),
        (23, 8,  "foliage", 6),
        (10, 14, "foliage", 5),
        (38, 14, "foliage", 4),
        (26, 14, "lawn", 5),
    ]
    for cx0, cy0, rmp, bi in crown_sprays:
        cv.ellipse_fill(cx0, cy0, 5.5, 3.2, c("foliage", 2))
        _draw_bamboo_leaf_spray(cv, cx0, cy0, rmp, bi)
        # Bright sunlit top-left lance highlight
        cv.rect(cx0 - 2, cy0 - 2, cx0, cy0, c("foliage", 6 if cx0 < 28 else 5))

    return cv


# ---------------------------------------------------------------------------
# 15. mu-f18-nat-plum-blossom-tree (4x4 = 64x64)
# ---------------------------------------------------------------------------

def _draw_plum_blossom_cloud(cv: Canvas, cx: int, cy: int, rx: int, ry: int, sunlit: bool = True) -> None:
    """Rich 3/4 crimson-pink plum blossom cluster with scalloped lobes & 5-petal pops."""
    puffs = [
        (-int(rx * 0.48), 1, max(3, int(rx * 0.48)), max(2, int(ry * 0.68))),
        (0, -2, max(4, int(rx * 0.56)), max(3, int(ry * 0.78))),
        (int(rx * 0.48), 1, max(3, int(rx * 0.46)), max(2, int(ry * 0.68))),
        (-int(rx * 0.20), 2, max(3, int(rx * 0.48)), max(2, int(ry * 0.62))),
        (int(rx * 0.22), -1, max(3, int(rx * 0.44)), max(2, int(ry * 0.65))),
    ]
    for dx, dy, prx, pry in puffs:
        cv.ellipse_fill(cx + dx, cy + dy + 1, prx + 0.8, pry + 0.6, c("red", 0))
    for dx, dy, prx, pry in puffs:
        cv.ellipse_fill(cx + dx, cy + dy, prx, pry, c("red", 2 if not sunlit else 3))
    for dx, dy, prx, pry in puffs[:3]:
        cv.ellipse_fill(cx + dx - 1, cy + dy - 1, prx * 0.72, pry * 0.72, c("pink", 4 if sunlit else 3))

    # Crisp individual 5-petal plum flower rosettes across the cluster
    offsets = [(-rx + 3, 0), (-3, -ry + 1), (2, -2), (rx - 4, 1), (-1, ry - 2), (-5, 1), (4, -1)]
    for idx, (ox, oy) in enumerate(offsets):
        fx, fy = int(cx + ox), int(cy + oy)
        hi = c("pink", 5) if (sunlit or idx < 3) else c("pink", 4)
        cv.px(fx - 1, fy, hi)
        cv.px(fx + 1, fy, hi)
        cv.px(fx, fy - 1, hi)
        cv.px(fx, fy + 1, c("red", 4 if sunlit else 3))
        cv.px(fx, fy, c("white", 6) if idx % 2 == 0 else c("yellow", 5))


def build_plum_blossom_tree() -> Canvas:
    cv = Canvas(4, 4)

    ground_shadow_ellipse(cv, 32, 58, 18, 4)

    # Scattered fallen pink & white plum petals on ground around roots!
    for px, py, col in [
        (17, 57, c("pink", 4)), (21, 59, c("pink", 5)), (26, 60, c("white", 6)),
        (38, 59, c("pink", 4)), (42, 57, c("red", 4)), (45, 58, c("pink", 5)),
    ]:
        cv.rect(px, py, px + 2, py + 1, col)

    # Gnarled Crooked Darkwood Trunk & Angular Zigzagging Branches (매화 철간 고목)
    # Trunk base -> sharp calligraphic bends
    trunk_segs = [
        (30, 57, 27, 47, 4),
        (27, 47, 33, 38, 3),
        (33, 38, 29, 29, 3),
        # Left angular bough
        (28, 43, 17, 35, 2),
        (17, 35, 12, 24, 2),
        # Upper crown boughs
        (29, 29, 21, 18, 2),
        (29, 29, 40, 21, 2),
        # Right crooked lower bough
        (33, 38, 46, 33, 2),
        (46, 33, 52, 25, 1),
    ]
    for x0, y0, x1, y1, r in trunk_segs:
        for s in range(14):
            t = s / 13.0
            px = int(round(x0 * (1 - t) + x1 * t))
            py = int(round(y0 * (1 - t) + y1 * t))
            cv.ellipse_fill(px, py, r + 0.8, r + 0.6, c("ink", 0))
            cv.ellipse_fill(px, py, r, max(1.0, r - 0.2), c("darkwood", 2))
            cv.px(px - max(0, r - 1), py, c("darkwood", 4))
    # Flared roots
    for rx, ry in [(25, 57), (31, 58), (36, 57)]:
        cv.ellipse_fill(rx, ry, 3.0, 1.6, c("darkwood", 3))
        cv.hline(rx - 2, rx + 3, ry + 1, c("ink", 0))

    # Blossom Clouds (arranged so dark crooked branches stay visible in gaps!)
    _draw_plum_blossom_cloud(cv, 13, 25, 10, 6, sunlit=True)
    _draw_plum_blossom_cloud(cv, 49, 29, 10, 6, sunlit=False)
    _draw_plum_blossom_cloud(cv, 42, 18, 11, 7, sunlit=True)
    _draw_plum_blossom_cloud(cv, 21, 15, 12, 7, sunlit=True)
    _draw_plum_blossom_cloud(cv, 33, 10, 12, 6, sunlit=True)
    _draw_plum_blossom_cloud(cv, 27, 24, 8, 5, sunlit=False)

    # Re-expose crisp dark twig tips poking artistically out of blossom clouds
    draw_line(cv, 29, 32, 33, 27, c("darkwood", 1))
    draw_line(cv, 17, 35, 22, 31, c("darkwood", 2))
    draw_line(cv, 8, 22, 5, 19, c("darkwood", 2))
    cv.px(5, 18, c("pink", 5))
    draw_line(cv, 54, 26, 58, 23, c("darkwood", 1))
    cv.px(58, 22, c("red", 4))

    return cv


# ---------------------------------------------------------------------------
# 16. mu-f18-nat-scholar-crag-tall (3x4 = 48x64)
# ---------------------------------------------------------------------------

def build_scholar_crag_tall() -> Canvas:
    cv = Canvas(3, 4)

    ground_shadow_ellipse(cv, 25, 58, 17, 4)

    # Pedestal boulder base (y=48..59)
    cv.ellipse_fill(24, 55, 15, 4.5, c("ink", 0))
    cv.ellipse_fill(24, 54, 14, 3.8, c("stone", 3))
    cv.ellipse_fill(20, 53, 9, 2.5, c("stone", 5))

    # Taihu Perforated Limestone Scholar Rock Silhouette (기암괴석: narrow waist, overhanging upper crag!)
    row_spans: list[tuple[int, int]] = []
    for y in range(4, 55):
        if y < 10:
            x0, x1 = 20 - (y - 4), 26 + (y - 4) // 2
        elif y < 22:
            # Wide overhanging upper crag head (운두)
            x0 = 9 + int(round(math.sin(y * 0.4) * 1.5))
            x1 = 40 - int(round(math.cos(y * 0.35) * 1.5))
        elif y < 36:
            # Narrower sculpted waist (수·주름)
            x0 = 13 + int(round(math.sin(y * 0.5) * 2.0))
            x1 = 37 + int(round(math.cos(y * 0.4) * 1.5))
        else:
            # Flaring lower crag pillars into base
            x0 = 11 + int(round(math.sin(y * 0.4) * 1.5))
            x1 = 38 - int(round(math.sin(y * 0.3) * 1.5))
        row_spans.append((x0, x1))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 4:
                col = c("ink", 0)
            else:
                # Faceted limestone lighting: crisp sunlit left-top planes, cool kawara shadow right
                rel = (x - x0) / max(1, x1 - x0)
                facet = ((x // 4 + y // 5) % 3)
                if rel < 0.28:
                    col = c("stone", 6 if (y < 24 and facet == 0) else 5)
                elif rel < 0.58:
                    col = c("stone", 4 if facet != 2 else 3)
                elif rel < 0.82:
                    col = c("kawara", 3 if facet == 0 else 2)
                else:
                    col = c("kawara", 1)
            cv.px(x, y, col)

    # 3 Signature Eroded Angular Taihu Hollow Windows / Apertures (투공 — irregular limestone arches!)
    holes = [
        [(19, 14, 23, 19), (21, 13, 24, 17)],          # Upper irregular sky window
        [(24, 26, 29, 34), (22, 28, 27, 32)],          # Central jagged cavern arch
        [(17, 39, 21, 45), (19, 41, 22, 44)],          # Lower eroded arch hole
    ]
    for rects in holes:
        for rx0, ry0, rx1, ry1 in rects:
            cv.outline_box(rx0 - 2, ry0 - 1, rx1 + 2, ry1 + 2, c("kawara", 1), c("ink", 0))
        for rx0, ry0, rx1, ry1 in rects:
            cv.rect(rx0 - 1, ry0, rx1 + 1, ry1 + 1, c("ink", 0))
        for rx0, ry0, rx1, ry1 in rects:
            cv.rect(rx0, ry0, rx1, ry1, TRANSPARENT)
        bx0, by0, bx1, by1 = rects[0]
        cv.hline(bx0, bx1, by1, c("stone", 5))

    # Sharp vertical crag ridges & crevices
    draw_line(cv, 16, 9, 15, 24, c("white", 5))
    draw_line(cv, 32, 12, 33, 25, c("ink", 0))
    draw_line(cv, 23, 35, 25, 50, c("kawara", 1))

    # Lush Moss Tufts & Tiny Cliff Pine/Fern perched on rock ledges!
    moss_ledges = [(13, 12, 5), (32, 14, 4), (14, 33, 4), (31, 44, 5), (15, 52, 5)]
    for mx, my, mw in moss_ledges:
        cv.rect(mx, my, mx + mw, my + 2, c("moss", 3))
        cv.hline(mx, mx + mw - 1, my, c("moss", 5))
        cv.px(mx + 1, my - 1, c("foliage", 4))

    return cv


# ---------------------------------------------------------------------------
# 17. mu-f18-prop-lotus-water-vat (2x2 = 32x32)
# ---------------------------------------------------------------------------

def build_lotus_water_vat() -> Canvas:
    cv = Canvas(2, 2)
    cx = 16

    ground_shadow_ellipse(cv, cx + 1, 28, 12, 3.5)

    # Carved darkwood / stone ring stand under porcelain vat
    cv.ellipse_fill(cx, 27, 9, 2.5, c("ink", 0))
    cv.ellipse_fill(cx, 26.5, 8, 1.8, c("darkwood", 3))

    # Wide-Bellied Blue-and-White Porcelain Vat Body (청화백자 수조, y=9..27)
    for y in range(11, 27):
        t = (y - 11) / 15.0
        # Bulging belly widest around y=17, tapering to base
        rx = 11.5 * math.sin(0.32 + t * 2.15)
        rx = max(7.5, rx)
        x0, x1 = int(round(cx - rx)), int(round(cx + rx))
        cv.px(x0 - 1, y, c("ink", 0))
        cv.px(x1, y, c("ink", 0))
        for x in range(x0, x1):
            rel = (x - x0) / max(1, x1 - 1 - x0)
            # Glazed white porcelain base shading
            if rel < 0.22:
                base = c("white", 6)
            elif rel < 0.62:
                base = c("white", 5)
            elif rel < 0.85:
                base = c("coolwhite", 3)
            else:
                base = c("coolwhite", 1)

            # Cobalt blue underglaze motifs: upper ruyi border, central wave/cloud scroll, lower lotus-petal band!
            is_blue = False
            if y == 14 and (x % 3 != 0):
                is_blue = True
            elif 17 <= y <= 21:
                wave = int(round(math.sin((x - 5) * 0.65) * 1.6))
                if abs((y - 19) - wave) <= 0 or ((x + y) % 7 == 0 and y in (18, 20)):
                    is_blue = True
            elif y >= 24 and ((x - x0) % 3 == 0):
                is_blue = True

            if is_blue:
                col = c("blue", 4 if rel < 0.35 else (3 if rel < 0.75 else 2))
            else:
                col = base
            cv.px(x, y, col)
    cv.hline(9, 23, 27, c("ink", 0))
    # Specular white glaze highlight on upper-left belly
    cv.vline(8, 15, 20, c("white", 6))

    # Thick Rolled 3/4 Porcelain Rim + Deep Water Surface (y=6..14)
    cv.ellipse_fill(cx, 10, 12.2, 5.0, c("ink", 0))
    cv.ellipse_fill(cx, 10, 11.2, 4.2, c("white", 6))
    cv.ellipse_fill(cx + 0.4, 10.2, 10.4, 3.6, c("blue", 3))  # Blue inner rim stripe
    # Dark cool courtyard water inside vat
    cv.ellipse_fill(cx, 10.4, 9.5, 3.1, c("teal", 1))
    cv.ellipse_fill(cx - 1, 10.2, 7.2, 2.2, c("teal", 2))
    cv.hline(9, 13, 9, c("glass", 5))  # Water ripple reflection

    # Floating Green Lotus Pads (연잎) + Blooming Pink Lotus & Upright Bud!
    cv.ellipse_fill(11, 11, 3.5, 1.8, c("foliage", 4))
    cv.px(10, 10, c("foliage", 6))
    cv.ellipse_fill(20, 11, 3.8, 1.9, c("foliage", 3))
    cv.px(19, 10, c("green", 4))
    cv.ellipse_fill(15, 12, 2.8, 1.3, c("foliage", 5))

    # Blooming pink lotus flower in center-left
    cv.ellipse_fill(15, 9, 2.5, 1.8, c("pink", 4))
    cv.px(14, 8, c("pink", 5))
    cv.px(16, 8, c("white", 6))
    cv.px(15, 9, c("yellow", 5))  # Golden lotus stamen center

    # Upright pink lotus bud rising on slender green stem at right
    cv.vline(19, 5, 10, c("foliage", 3))
    cv.rect(18, 3, 21, 6, c("pink", 4))
    cv.px(19, 2, c("pink", 5))
    cv.px(18, 4, c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 18. mu-f18-prop-sect-war-drum (3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_sect_war_drum() -> Canvas:
    cv = Canvas(3, 3)

    ground_shadow_ellipse(cv, 24, 42, 19, 4.5)

    # Heavy Carved Lacquered Stand Base & Clawed Feet (y=32..43)
    # Crossed base runners
    cv.outline_box(7, 38, 16, 43, c("darkwood", 3), c("ink", 0), hi=c("red", 3))
    cv.outline_box(32, 38, 41, 43, c("darkwood", 3), c("ink", 0), hi=c("red", 3))
    # Bronze lion/dragon claw caps on stand feet
    cv.rect(7, 40, 10, 43, c("yellow", 4))
    cv.rect(38, 40, 41, 43, c("yellow", 3))
    # Horizontal ornate crossbeam connecting uprights
    cv.outline_box(10, 35, 38, 39, c("red", 2), c("ink", 0), hi=c("yellow", 3))

    # Twin Upright Dragon-Carved Frame Posts (x=9..14 and x=34..39, y=8..40)
    for px, sgn in ((10, -1), (34, 1)):
        cv.outline_box(px, 11, px + 4, 39, c("red", 2), c("ink", 0), hi=c("red", 4))
        # Golden coiled dragon scales wrapping post
        for gy in range(14, 34, 4):
            cv.hline(px + 1, px + 3, gy, c("yellow", 4))
        # Sculpted Golden Dragon Head Crest atop each post!
        hx = px + (0 if sgn < 0 else 2)
        cv.rect(hx - 2, 6, hx + 4, 12, c("ink", 0))
        cv.rect(hx - 1, 7, hx + 3, 11, c("yellow", 4))
        cv.px(hx + sgn * 2, 6, c("yellow", 5))   # Snout/horn
        cv.px(hx - sgn * 2, 5, c("yellow", 5))   # Horn tip
        cv.px(hx, 8, c("red", 4))                 # Fierce eye
        # Hanging crimson silk tassel from dragon jaw
        cv.vline(hx + sgn * 2, 11, 17, c("red", 4))
        cv.px(hx + sgn * 2, 17, c("yellow", 4))

    # Massive Crimson & Gold War Drum Barrel in 3/4 View!
    # Rear/top curved crimson barrel body shifted up-right (cx=26, cy=20) so 3/4 barrel arc reads!
    for s in range(7, -1, -1):
        bx = 22 + int(round(s * 0.85))
        by = 23 - int(round(s * 0.65))
        cv.ellipse_fill(bx, by, 12.2, 12.2, c("ink", 0) if s in (0, 7) else c("red", 3 if s > 3 else 2))

    # Sunlit top arc of lacquered crimson barrel + twin rows of golden brass rivets!
    for ang in range(-140, 35, 10):
        rad = math.radians(ang)
        for s in range(1, 7):
            bx = int(round(22 + s * 0.85 + 11.2 * math.cos(rad)))
            by = int(round(23 - s * 0.65 + 11.2 * math.sin(rad)))
            shade = 4 if ang < -45 else (3 if ang < 0 else 1)
            cv.px(bx, by, c("red", shade))
        # Brass rivets near front & rear rims
        for rs in (2, 6):
            rx0 = int(round(22 + rs * 0.85 + 11.2 * math.cos(rad)))
            ry0 = int(round(23 - rs * 0.65 + 11.2 * math.sin(rad)))
            if ang % 20 == 0:
                cv.px(rx0, ry0, c("yellow", 5 if ang < -30 else 3))
    # Top golden carrying ring on barrel crest
    cv.rect(24, 8, 28, 11, c("yellow", 5))

    # Taut Cream Cowhide Front Drumhead (cx=22, cy=23, rx=11, ry=11.5)
    cv.ellipse_fill(22, 23, 11.5, 11.8, c("ink", 0))
    cv.ellipse_fill(22, 23, 10.5, 10.8, c("red", 3))
    # Ring of golden rivets around drumhead perimeter
    for ang in range(0, 360, 24):
        rad = math.radians(ang)
        cv.px(int(round(22 + 9.8 * math.cos(rad))), int(round(23 + 10.0 * math.sin(rad))), c("yellow", 5))
    cv.ellipse_fill(22, 23, 8.8, 9.2, c("cream", 5))
    cv.ellipse_fill(21.2, 22.2, 6.8, 7.2, c("cream", 6))

    # Painted Crimson & Gold Swirling Martial Taiji / Dragon-Flame Medallion in center of drumhead!
    cv.ellipse_fill(22, 23, 4.8, 5.0, c("yellow", 4))
    cv.ellipse_fill(22, 23, 3.8, 4.0, c("red", 3))
    # Yin-yang / twin swirling dragon curve
    for dx, dy in [(-2, -2), (-1, -3), (0, -2), (0, -1), (0, 0), (1, 1), (1, 2), (0, 3)]:
        cv.px(22 + dx, 23 + dy, c("cream", 6))
    cv.px(20, 23, c("yellow", 5))
    cv.px(24, 22, c("red", 5))

    # Pair of heavy padded drumsticks resting on right post holder
    draw_line(cv, 33, 28, 42, 22, c("cedar", 5))
    cv.ellipse_fill(42, 22, 1.8, 1.8, c("white", 6))
    draw_line(cv, 33, 31, 43, 26, c("wood", 4))
    cv.ellipse_fill(43, 26, 1.8, 1.8, c("red", 4))

    return cv


# ---------------------------------------------------------------------------
# 19. mu-f18-prop-tripod-bronze-ding (3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_tripod_bronze_ding() -> Canvas:
    cv = Canvas(3, 3)
    cx = 24

    ground_shadow_ellipse(cv, cx + 1, 43, 18, 4)

    # Low circular carved stone plinth under the tripod feet (y=37..44)
    cv.ellipse_fill(cx, 41, 16, 3.8, c("ink", 0))
    cv.ellipse_fill(cx, 40.3, 15, 3.0, c("stone", 3))
    cv.ellipse_fill(cx - 2, 39.8, 11, 2.0, c("stone", 5))

    # Three Cabriole Bronze Beast Legs (삼족정: front-left, front-right, and rear-center leg in 3/4!)
    # Rear center leg (darker, behind belly)
    cv.outline_box(22, 31, 26, 39, c("midori", 2), c("ink", 0))
    # Front-left & front-right cabriole legs with golden beast-mask knees
    for lx, sgn in ((13, -1), (32, 1)):
        for ly in range(29, 41):
            curve = int(round(math.sin((ly - 29) * 0.3) * sgn * 1.4))
            xx = lx + curve
            cv.rect(xx - 1, ly, xx + 3, ly + 1, c("ink", 0))
            cv.px(xx, ly, c("teal", 4 if sgn < 0 else 3))
            cv.px(xx + 1, ly, c("midori", 3 if sgn < 0 else 2))
        # Bronze lion-mask knee boss & paw foot
        cv.rect(lx, 30, lx + 2, 33, c("yellow", 4 if sgn < 0 else 3))
        cv.rect(lx - 1, 39, lx + 3, 41, c("yellow", 3))

    # Two Upright Loop Handles / Ears (양쪽 입이 立耳, y=10..19)
    for hx in (9, 35):
        cv.outline_box(hx, 10, hx + 5, 19, c("teal", 4 if hx < 24 else 3), c("ink", 0), hi=c("yellow", 4))
        cv.rect(hx + 1, 12, hx + 3, 17, TRANSPARENT)
        cv.vline(hx + 1, 12, 17, c("ink", 0))

    # Deep Rounded Patinated Bronze Cauldron Belly (청동 녹청 + 황금 도철문, y=15..33)
    cv.ellipse_fill(cx, 24, 14.5, 9.5, c("ink", 0))
    cv.ellipse_fill(cx, 24, 13.5, 8.5, c("midori", 3))
    cv.ellipse_fill(cx - 2, 23, 10.5, 6.8, c("teal", 4))
    cv.ellipse_fill(cx - 4, 21.5, 6.5, 4.2, c("teal", 5))
    # Shaded lower-right bronze patina
    for y in range(24, 32):
        for x in range(26, 37):
            if cv.get(x, y)[3] == 255 and cv.get(x, y) != c("ink", 0):
                cv.px(x, y, c("midori", 1 if x > 32 else 2))

    # Raised Antique Bronze / Gold Taotie Relief Band (도철문 허리띠, y=21..27)
    for x in range(12, 36):
        cv.px(x, 21, c("yellow", 4 if x < 25 else 2))
        cv.px(x, 26, c("cha", 4 if x < 25 else 2))
        if (x - 12) % 4 in (0, 1):
            cv.px(x, 23, c("yellow", 4 if x < 26 else 3))
            cv.px(x, 24, c("cha", 5 if x < 24 else 3))
    # Central raised bronze flange + twin taotie eyes
    cv.vline(cx, 19, 30, c("yellow", 5))
    cv.px(cx - 4, 23, c("yellow", 5))
    cv.px(cx + 4, 23, c("yellow", 4))

    # 3/4 Open Top Cauldron Rim + Glowing Incense Ash Bed & Burning Joss Sticks (y=13..20)
    cv.ellipse_fill(cx, 16.5, 13.8, 4.6, c("ink", 0))
    cv.ellipse_fill(cx, 16.5, 12.8, 3.8, c("yellow", 4))
    cv.ellipse_fill(cx, 16.5, 11.6, 3.0, c("teal", 4))
    # Warm compressed incense ash inside bowl
    cv.ellipse_fill(cx, 16.8, 10.2, 2.3, c("straw", 4))
    cv.ellipse_fill(cx - 1, 16.8, 7.5, 1.5, c("straw", 5))

    # 3 Crimson Joss Incense Sticks planted in center with glowing orange-yellow ember tips!
    for jx, jy_top in [(22, 10), (24, 9), (26, 10)]:
        cv.vline(jx, jy_top + 1, 17, c("red", 3))
        cv.px(jx, jy_top, c("orange", 5))
        cv.px(jx, jy_top - 1, c("yellow", 5))

    # Graceful Curling Incense Smoke Ribbon rising from sticks (y=1..9)
    smoke_pts = [
        (24, 7, 1), (23, 6, 2), (22, 5, 2), (23, 4, 2),
        (25, 3, 2), (26, 2, 1), (24, 1, 1),
    ]
    for sx, sy, w in smoke_pts:
        cv.hline(sx, sx + w, sy, c("white", 6 if sy < 5 else 5))
        cv.px(sx + w, sy, c("coolwhite", 3))

    return cv


# ---------------------------------------------------------------------------
# 20. mu-f18-prop-martial-stele-tablet (2x4 = 32x64)
# ---------------------------------------------------------------------------

def build_martial_stele_tablet() -> Canvas:
    cv = Canvas(2, 4)
    cx = 16

    ground_shadow_ellipse(cv, cx + 1, 59, 13, 3.5)

    # Bottom rectangular granite foundation slab (y=52..60)
    cv.outline_box(3, 53, 29, 60, c("stone", 3), c("ink", 0), hi=c("stone", 5), sh=c("kawara", 1))
    cv.hline(4, 28, 52, c("stone", 5))
    cv.hline(4, 28, 51, c("ink", 0))

    # Sculpted Stone Tortoise-Dragon Base (`Bixi` 귀부, y=40..54)
    # Clawed stone turtle feet on front-left & front-right
    cv.outline_box(5, 49, 10, 54, c("stone", 4), c("ink", 0), hi=c("stone", 5))
    cv.outline_box(22, 49, 27, 54, c("kawara", 3), c("ink", 0))

    # Domed hexagonal carapace shell (거북 등딱지) in 3/4 view
    cv.ellipse_fill(cx + 1, 47, 10.5, 6.0, c("ink", 0))
    cv.ellipse_fill(cx + 1, 46.5, 9.5, 5.0, c("stone", 4))
    cv.ellipse_fill(cx - 1, 45.2, 6.5, 3.5, c("stone", 5))
    # Carapace hexagonal scute lines
    for hx in (12, 16, 20):
        cv.vline(hx, 43, 50, c("stone", 2))
    cv.hline(10, 24, 46, c("stone", 2))
    cv.hline(10, 24, 49, c("kawara", 2))

    # Outstretched fierce Dragon-Tortoise Head jutting forward-left (x=2..10, y=43..51)!
    cv.outline_box(2, 43, 10, 50, c("stone", 4), c("ink", 0), hi=c("stone", 6))
    cv.px(3, 42, c("stone", 5))  # Short horn/ear
    cv.px(6, 42, c("stone", 5))
    cv.px(4, 45, c("red", 3))    # Glowing ancient eye dot
    cv.hline(3, 8, 48, c("ink", 0))  # Open jaw line
    cv.px(4, 47, c("white", 6))  # Fang

    # Lotus saddle socket supporting stele tablet (y=38..43)
    cv.outline_box(8, 38, 24, 43, c("stone", 4), c("ink", 0), hi=c("stone", 6))
    for px in range(10, 23, 3):
        cv.px(px, 40, c("stone", 2))

    # Tall Upright Engraved Martial Covenant Tablet (비신, x=9..23, y=14..39)
    cv.outline_box(9, 14, 23, 39, c("kawara", 2), c("ink", 0))
    # Sunlit left granite bevel & shaded right edge
    cv.vline(10, 15, 38, c("stone", 5))
    cv.vline(11, 15, 38, c("kawara", 3))
    cv.vline(21, 15, 38, c("kawara", 1))
    # 3 Crisp vertical engraved covenant columns (무림 맹약 각자 홈)
    for gx, skips in [(13, {19, 25, 32}), (16, {18, 23, 29, 34}), (19, {21, 27, 33})]:
        for gy in range(17, 36):
            if gy not in skips:
                cv.px(gx, gy, c("ink", 0))
                cv.px(gx + 1, gy, c("kawara", 5 if gy < 26 else 4))
    # Diagonal sword-scar mark + Crimson Martial Alliance Seal Stamp!
    draw_line(cv, 11, 26, 17, 29, c("stone", 5))
    cv.rect(12, 33, 15, 36, c("red", 3))
    cv.px(12, 33, c("red", 4))

    # Intertwined Twin-Dragon Crown Cap (`이수` 螭首, x=7..25, y=4..15)
    cv.ellipse_fill(cx, 10, 9.2, 5.8, c("ink", 0))
    cv.ellipse_fill(cx, 10, 8.2, 4.8, c("stone", 4))
    cv.outline_box(8, 9, 24, 15, c("stone", 4), c("ink", 0), hi=c("stone", 5))
    # Coiled left & right dragons arching over sacred pearl boss
    draw_line(cv, 9, 13, 11, 6, c("stone", 6))
    draw_line(cv, 11, 6, 14, 5, c("white", 5))
    draw_line(cv, 22, 13, 20, 6, c("kawara", 4))
    draw_line(cv, 20, 6, 17, 5, c("stone", 5))
    # Central forehead plaque & sacred pearl
    cv.outline_box(13, 7, 19, 13, c("kawara", 2), c("ink", 0), hi=c("stone", 6))
    cv.rect(15, 9, 17, 11, c("yellow", 4))
    # Moss touch on crown & base
    cv.rect(9, 7, 12, 9, c("moss", 4))
    cv.rect(23, 55, 27, 58, c("moss", 3))

    return cv


# ---------------------------------------------------------------------------
# 21. mu-f18-str-rope-gorge-bridge-h (6x3 = 96x48)
# ---------------------------------------------------------------------------

def _bridge_sag(x: int) -> int:
    """Gentle 3px catenary sag across x=14..81."""
    u = (x - 47.5) / 34.0
    u = max(-1.0, min(1.0, u))
    return int(round((1.0 - u * u) * 3.5))


def build_rope_gorge_bridge_h() -> Canvas:
    cv = Canvas(6, 3)

    # Left & Right Stone Cliff-Head Abutments (교대, x=0..16 and x=80..96, y=14..43)
    for x0, x1, is_left in [(1, 16, True), (80, 95, False)]:
        ground_shadow_ellipse(cv, (x0 + x1) / 2, 41, 8, 3.5)
        cv.outline_box(x0, 16, x1, 42, c("stone", 3), c("ink", 0), hi=c("stone", 5), sh=c("kawara", 1))
        # Stepped approach flagstone surface on top
        cv.outline_box(x0 + 1, 18, x1 - 1, 34, c("stone", 4), c("stone", 2), hi=c("stone", 6))
        # Masonry stone joints & cliff moss
        cv.hline(x0 + 1, x1 - 1, 37, c("stone", 1))
        cv.vline((x0 + x1) // 2, 34, 41, c("stone", 1))
        mx = x0 + 2 if is_left else x1 - 6
        cv.rect(mx, 17, mx + 4, 20, c("moss", 4))

    # Rear Pair of Heavy Timber Anchor Posts (back handrail posts, y=5..22)
    for px in (9, 83):
        cv.outline_box(px, 5, px + 5, 23, c("wood", 3), c("ink", 0), hi=c("cedar", 5))
        cv.rect(px, 8, px + 5, 12, c("straw", 4))   # Coiled hemp rope binding
        cv.hline(px, px + 5, 6, c("steel", 4))      # Iron cap band

    # Rear Catenary Hemp Handrail Rope + Vertical Dropper Ropes (behind deck!)
    for x in range(13, 84):
        sag = _bridge_sag(x)
        ry = 9 + sag
        cv.px(x, ry - 1, c("ink", 0))
        cv.px(x, ry, c("straw", 5 if x % 2 == 0 else 4))
        cv.px(x, ry + 1, c("straw", 2))
        if (x - 14) % 8 == 0:
            # Vertical hemp dropper line down to rear deck cable
            cv.vline(x, ry + 2, 18 + sag, c("straw", 3))

    # Twin Main Under-Deck Thick Hemp Suspension Cables (spanning x=13..83)
    for x in range(12, 84):
        sag = _bridge_sag(x)
        # Rear main cable
        cv.px(x, 18 + sag, c("straw", 4))
        cv.px(x, 19 + sag, c("ink", 0))
        # Front main cable
        cv.px(x, 31 + sag, c("straw", 4))
        cv.px(x, 32 + sag, c("ink", 0))

    # 13 Distinct Weathered Wooden Deck Slats bound on thick hemp ropes (x=15..81)!
    # Leaving 1px dark/transparent gaps between slats so it unmistakably reads as a gorge rope bridge!
    for i, sx in enumerate(range(15, 80, 5)):
        sag = _bridge_sag(sx + 2)
        y0 = 17 + sag
        y1 = 33 + sag
        plank_w = 4
        weathered = (i % 4 == 2)
        # Plank outline & 3/4 top wood surface
        cv.outline_box(
            sx,
            y0,
            sx + plank_w,
            y1 + 2,
            c("cedar", 4 if not weathered else 3),
            c("ink", 0),
            hi=c("cedar", 6 if not weathered else 5),
            sh=c("wood", 2),
        )
        # Front thickness edge of wooden slat (2px deep at bottom)
        cv.hline(sx + 1, sx + plank_w - 1, y1, c("wood", 2))
        # Hemp rope lashing knots binding top & bottom of every slat!
        cv.rect(sx + 1, y0 + 1, sx + 3, y0 + 3, c("straw", 5))
        cv.rect(sx + 1, y1 - 3, sx + 3, y1 - 1, c("straw", 4))

    # Front Pair of Heavy Timber Anchor Posts (in front of deck ends, y=18..43)
    for px in (8, 84):
        cv.outline_box(px, 18, px + 5, 42, c("wood", 4), c("ink", 0), hi=c("cedar", 5), sh=c("darkwood", 2))
        # Thick hemp rope coils & iron anchor ring
        for ry in (22, 24, 33, 35):
            cv.hline(px, px + 5, ry, c("straw", 5 if ry < 30 else 4))
            cv.hline(px, px + 5, ry + 1, c("straw", 2))
        cv.hline(px, px + 5, 19, c("steel", 5))

    # Front Catenary Hemp Handrail Rope + Front Vertical Dropper Ropes (in front of deck!)
    for x in range(13, 84):
        sag = _bridge_sag(x)
        ry = 22 + sag
        if (x - 16) % 8 == 0:
            cv.vline(x, ry + 2, 31 + sag, c("straw", 4))
            cv.vline(x + 1, ry + 2, 31 + sag, c("ink", 0))
        cv.px(x, ry - 1, c("ink", 0))
        cv.px(x, ry, c("straw", 5 if (x % 3 != 0) else 4))
        cv.px(x, ry + 1, c("straw", 3))
        cv.px(x, ry + 2, c("ink", 0))

    return cv


# ---------------------------------------------------------------------------
# 22. mu-f18-prop-crimson-silk-arch (5x4 = 80x64)
# ---------------------------------------------------------------------------

def _draw_silk_rosette(cv: Canvas, cx: int, cy: int, r: int = 5) -> None:
    """Festive pleated crimson-and-gold silk ball rosette (수구화) with hanging ribbons."""
    cv.ellipse_fill(cx, cy, r + 1, r + 1, c("ink", 0))
    cv.ellipse_fill(cx, cy, r, r, c("red", 3))
    # Pleated silk petals
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        px = int(round(cx + (r - 1.5) * math.cos(rad)))
        py = int(round(cy + (r - 1.5) * math.sin(rad)))
        cv.px(px, py, c("red", 5 if ang < 180 else 1))
    # Golden center knot
    cv.rect(cx - 1, cy - 1, cx + 2, cy + 2, c("yellow", 5))
    cv.px(cx, cy, c("orange", 4))


def build_crimson_silk_arch() -> Canvas:
    cv = Canvas(5, 4)

    # Ground shadows under left & right pillar bases
    ground_shadow_ellipse(cv, 15, 59, 10, 3.5)
    ground_shadow_ellipse(cv, 65, 59, 10, 3.5)

    # Twin Carved Drum-Stone Pillar Bases + Side Timber Brace Struts (협주석, y=47..60)
    for px in (13, 63):
        # Side wooden A-brace struts
        cv.outline_box(px - 6, 51, px, 59, c("darkwood", 3), c("ink", 0), hi=c("red", 3))
        cv.outline_box(px + 5, 51, px + 11, 59, c("darkwood", 2), c("ink", 0), hi=c("red", 2))
        draw_line(cv, px - 5, 51, px, 42, c("red", 3))
        draw_line(cv, px + 9, 51, px + 4, 42, c("red", 2))
        # Carved granite drum base
        cv.outline_box(px - 2, 50, px + 7, 60, c("stone", 4), c("ink", 0), hi=c("stone", 6), sh=c("kawara", 2))
        cv.rect(px, 53, px + 5, 57, c("stone", 3))
        cv.px(px + 2, 54, c("yellow", 4))

    # Twin Tall Vermilion Lacquered Pillars (x=13..18 and x=63..68, y=7..51)
    for px in (13, 63):
        cv.outline_box(px, 7, px + 5, 51, c("red", 3), c("ink", 0))
        cv.vline(px + 1, 8, 50, c("red", 5))
        cv.vline(px + 3, 8, 50, c("red", 2))
        # Golden dragon-cloud collar rings
        for ry in (10, 22, 38):
            cv.hline(px + 1, px + 4, ry, c("yellow", 4))
        # Pillar top golden lotus finial cap
        cv.outline_box(px - 1, 3, px + 6, 8, c("yellow", 4), c("ink", 0), hi=c("yellow", 5))
        cv.px(px + 2, 2, c("yellow", 5))

    # Ornate Upper & Lower Arch Crossbeams + Small Tiled Crest Roof over Center!
    # Lower lintel beam (y=17..22)
    cv.outline_box(7, 17, 73, 22, c("darkwood", 3), c("ink", 0), hi=c("red", 4))
    for bx in range(10, 71, 6):
        cv.rect(bx, 18, bx + 3, 21, c("yellow", 4))
    # Upper main beam with flying tip brackets (y=8..14)
    cv.outline_box(5, 9, 75, 14, c("red", 3), c("ink", 0), hi=c("yellow", 4))
    # Upturned beam cloud-scroll tips at outer ends
    for sx, sgn in ((4, -1), (75, 1)):
        cv.rect(sx - 1, 7, sx + 2, 12, c("yellow", 4))
        cv.px(sx + sgn, 6, c("yellow", 5))

    # Central Golden-Framed Martial Tournament Plaque (무림맹 비무 현판, x=29..51, y=7..18)
    # Mini dark tiled crest cap above plaque (y=3..8)
    for y in range(4, 8):
        ins = 7 - y
        cv.hline(27 + ins, 53 - ins, y, c("kawara", 5 if y == 4 else (3 if y < 7 else 1)))
        cv.px(27 + ins, y, c("ink", 0))
        cv.px(52 - ins, y, c("ink", 0))
    cv.hline(30, 50, 3, c("yellow", 4))
    # Plaque board
    cv.outline_box(29, 8, 51, 18, c("darkwood", 1), c("yellow", 4), hi=c("yellow", 5))
    cv.outline_box(31, 10, 49, 16, c("red", 2), c("yellow", 3))
    # Bold golden calligraphic strokes (3 emblem blocks, non-text clean pixel strokes)
    for gx in (34, 39, 44):
        cv.rect(gx, 11, gx + 3, 15, c("yellow", 5))
        cv.px(gx + 1, 13, c("red", 2))

    # Lush Draped Crimson & Gold Silk Swags across the Archway (홍비단 현수막, y=18..31)
    swags = [
        (16, 40, 20, 6),   # Left-to-center crimson swag
        (40, 64, 20, 6),   # Center-to-right crimson swag
    ]
    for x0, x1, y_anchor, drop in swags:
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            sag = int(round(math.sin(u * math.pi) * drop))
            yt = y_anchor + sag // 2
            yb = y_anchor + 4 + sag
            # Golden upper silk cord
            cv.px(x, yt - 1, c("yellow", 4))
            for y in range(yt, yb + 1):
                if y == yb:
                    col = c("ink", 0)
                elif y == yb - 1:
                    col = c("yellow", 4)  # Gold silk fringe trim
                elif (y - yt) % 2 == 0:
                    col = c("red", 4 if u < 0.6 else 3)
                else:
                    col = c("red", 2)
                cv.px(x, y, col)

    # Outer fluttering silk streamers draping down outside both pillars (y=19..45)
    for sx, sgn in ((10, -1), (69, 1)):
        for dy in range(25):
            wave = int(round(math.sin(dy * 0.35) * 1.4)) * sgn
            xx = sx + wave
            cv.px(xx - 1, 20 + dy, c("ink", 0))
            cv.px(xx, 20 + dy, c("red", 4 if dy < 16 else 3))
            cv.px(xx + 1, 20 + dy, c("yellow", 4) if dy % 4 == 0 else c("red", 2))
            cv.px(xx + 2, 20 + dy, c("ink", 0))

    # Two Glowing Palace Silk Lanterns hanging inside left & right bays of the arch!
    draw_lantern(cv, 24, 23, small=False)
    draw_lantern(cv, 55, 23, small=False)

    # 3 Big Pleated Crimson-and-Gold Silk Rosettes (left pillar, center under plaque, right pillar)!
    _draw_silk_rosette(cv, 15, 20, r=4)
    _draw_silk_rosette(cv, 40, 21, r=5)
    _draw_silk_rosette(cv, 65, 20, r=4)
    # Center rosette golden hanging ribbons
    draw_line(cv, 39, 26, 37, 32, c("yellow", 4))
    draw_line(cv, 41, 26, 43, 32, c("red", 4))

    return cv


# ---------------------------------------------------------------------------
# Manifest & Entry Point
# ---------------------------------------------------------------------------

def build_all() -> list[dict]:
    return [
        {
            "id": "mu-f18-prop-giant-sword-stele",
            "name": "천하제일 대검 석비",
            "type": "prop",
            "w": 3,
            "h": 5,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "sword", "stele", "monument", "prop"],
            "description": "조각된 화강암 연화 좌대에 거대한 청동·강철 대검이 꽂힌 천하제일 석비",
            "canvas": build_giant_sword_stele(),
        },
        {
            "id": "mu-f18-prop-meihua-poles",
            "name": "매화장 경공 수련 말뚝진",
            "type": "prop",
            "w": 4,
            "h": 3,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "meihua", "poles", "qinggong", "training", "prop"],
            "description": "높낮이가 엇갈리게 배치된 9본 매화장 경공 수련 나무 말뚝진",
            "canvas": build_meihua_poles(),
        },
        {
            "id": "mu-f18-prop-iron-palm-wok",
            "name": "철사장 달군 철사 무쇠솥",
            "type": "prop",
            "w": 2,
            "h": 2,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "iron-palm", "wok", "brazier", "training", "prop"],
            "description": "붉은 숯불 벽돌 화덕 위에 달군 검은 철사를 가득 담은 철사장 수련 무쇠솥",
            "canvas": build_iron_palm_wok(),
        },
        {
            "id": "mu-f18-prop-archery-straw-targets",
            "name": "연무장 궁술 과녁대",
            "type": "prop",
            "w": 4,
            "h": 2,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "archery", "target", "straw", "training", "prop"],
            "description": "화살이 꽂힌 짚단 원형 홍심 과녁 한 쌍과 나무 삼각 거치대",
            "canvas": build_archery_straw_targets(),
        },
        {
            "id": "mu-f18-veh-biaoju-escort-wagon",
            "name": "표국 무장 호송 마차",
            "type": "vehicle",
            "w": 5,
            "h": 3,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "biaoju", "escort", "wagon", "vehicle"],
            "description": "봉인된 철테 보물상자와 용문 표기를 휘날리는 표국 무장 호송 마차",
            "canvas": build_biaoju_escort_wagon(),
        },
        {
            "id": "mu-f18-veh-jiangnan-sampan",
            "name": "강남 삿대 나룻배 오봉선",
            "type": "vehicle",
            "w": 5,
            "h": 2,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "jiangnan", "sampan", "boat", "vehicle"],
            "description": "둥근 대자리 지붕과 붉은 뱃머리 등롱·대나무 삿대를 갖춘 강남 오봉선 나룻배",
            "canvas": build_jiangnan_sampan(),
        },
        {
            "id": "mu-f18-prop-steamed-bun-stall",
            "name": "객잔 거리 만두 찜통 가판",
            "type": "prop",
            "w": 4,
            "h": 3,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "stall", "bun", "steamer", "market", "prop"],
            "description": "하얀 김이 피어오르는 대나무 만두 찜통과 천 차양을 갖춘 객잔 거리 만두 가판",
            "canvas": build_steamed_bun_stall(),
        },
        {
            "id": "mu-f18-prop-noodle-soup-stall",
            "name": "강호 국수 노점과 평상",
            "type": "prop",
            "w": 4,
            "h": 3,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "stall", "noodle", "bench", "market", "prop"],
            "description": "끓는 육수 가마솥·건조 면발 걸이 조리대와 손님용 나무 평상이 놓인 강호 국수 노점",
            "canvas": build_noodle_soup_stall(),
        },
        {
            "id": "mu-f18-prop-scroll-painting-stall",
            "name": "서화·비급 좌판",
            "type": "prop",
            "w": 3,
            "h": 3,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "stall", "scroll", "manual", "market", "prop"],
            "description": "대나무 걸이에 산수화·경맥도 족자와 남색 선장본 무공 비급을 진열한 좌판",
            "canvas": build_scroll_painting_stall(),
        },
        {
            "id": "mu-f18-prop-jade-curio-stall",
            "name": "옥기·고물 노점",
            "type": "prop",
            "w": 3,
            "h": 2,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "stall", "jade", "curio", "market", "prop"],
            "description": "붉은 비단보를 깐 좌판 위에 옥벽·청자 화병·청동 거울을 진열한 고물 노점",
            "canvas": build_jade_curio_stall(),
        },
        {
            "id": "mu-f18-prop-herb-sun-rack",
            "name": "약초 건조 대나무 채반대",
            "type": "prop",
            "w": 3,
            "h": 3,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "herb", "ginseng", "lingzhi", "rack", "prop"],
            "description": "홍삼·영지버섯·약초를 담아 햇볕에 말리는 2단 경사 대나무 채반 건조대",
            "canvas": build_herb_sun_rack(),
        },
        {
            "id": "mu-f18-nat-weeping-willow",
            "name": "강변 수양버들 대목",
            "type": "organic",
            "w": 4,
            "h": 5,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "willow", "tree", "riverside", "organic"],
            "description": "뒤틀린 고목 줄기 위로 비취빛 버들가지가 장막처럼 늘어진 강변 수양버들 대목",
            "canvas": build_weeping_willow(),
        },
        {
            "id": "mu-f18-nat-ancient-cliff-pine",
            "name": "기암 절벽 영송 소나무",
            "type": "organic",
            "w": 4,
            "h": 4,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "pine", "cliff", "tree", "organic"],
            "description": "기암 뿌리에서 굽이쳐 뻗은 흑갈색 줄기와 구름층 솔잎 수관을 지닌 절벽 영송",
            "canvas": build_ancient_cliff_pine(),
        },
        {
            "id": "mu-f18-nat-emerald-bamboo-grove",
            "name": "취죽 대나무 군락",
            "type": "organic",
            "w": 3,
            "h": 4,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "bamboo", "grove", "nature", "organic"],
            "description": "선명한 마디의 7줄기 푸른 취죽과 촘촘한 댓잎 수관이 어우러진 대나무 군락",
            "canvas": build_emerald_bamboo_grove(),
        },
        {
            "id": "mu-f18-nat-plum-blossom-tree",
            "name": "홍매화 고목",
            "type": "organic",
            "w": 4,
            "h": 4,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "plum-blossom", "meihua", "tree", "organic"],
            "description": "검게 꺾인 철간 고목 가지마다 연홍·진홍 매화 꽃구름이 만개한 홍매화 고목",
            "canvas": build_plum_blossom_tree(),
        },
        {
            "id": "mu-f18-nat-scholar-crag-tall",
            "name": "기암괴석 봉우리 바위",
            "type": "prop",
            "w": 3,
            "h": 4,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "scholar-rock", "taihu", "crag", "prop"],
            "description": "투공 구멍이 뚫린 태호석 계열 석회암 봉우리와 이끼가 내려앉은 기암괴석",
            "canvas": build_scholar_crag_tall(),
        },
        {
            "id": "mu-f18-prop-lotus-water-vat",
            "name": "청화백자 연꽃 수조",
            "type": "prop",
            "w": 2,
            "h": 2,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "porcelain", "lotus", "vat", "courtyard", "prop"],
            "description": "청화 구름·물결 문양 백자 수조 안에 연잎과 분홍 연꽃 봉오리가 떠 있는 수조",
            "canvas": build_lotus_water_vat(),
        },
        {
            "id": "mu-f18-prop-sect-war-drum",
            "name": "비무대회 청동 용북",
            "type": "prop",
            "w": 3,
            "h": 3,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "drum", "tournament", "dragon", "sect", "prop"],
            "description": "황금 용두 조각 거치대 위에 붉은 옻칠과 금징으로 장식된 비무대회 대형 용북",
            "canvas": build_sect_war_drum(),
        },
        {
            "id": "mu-f18-prop-tripod-bronze-ding",
            "name": "문파 청동 삼족정 향로",
            "type": "prop",
            "w": 3,
            "h": 3,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "ding", "censer", "bronze", "sect", "prop"],
            "description": "청록 고동 녹청과 도철문이 새겨진 양귀 삼족정 청동 대형 향로와 피어오르는 향연",
            "canvas": build_tripod_bronze_ding(),
        },
        {
            "id": "mu-f18-prop-martial-stele-tablet",
            "name": "귀부 무림 맹약 석비",
            "type": "prop",
            "w": 2,
            "h": 4,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "stele", "bixi", "tortoise", "tablet", "prop"],
            "description": "돌거북 귀부 좌대 위에 쌍룡 이수 머릿돌과 맹약 각자가 새겨진 무림 석비",
            "canvas": build_martial_stele_tablet(),
        },
        {
            "id": "mu-f18-str-rope-gorge-bridge-h",
            "name": "절벽 출렁 밧줄다리 가로",
            "type": "structure",
            "w": 6,
            "h": 3,
            "tags": ["murim", "wuxia", "bridge", "rope-bridge", "gorge", "structure"],
            "description": "양쪽 석조 교대와 나무 기둥 사이 굵은 삼밧줄에 널빤지를 엮어 맨 절벽 가로 출렁다리",
            "canvas": build_rope_gorge_bridge_h(),
        },
        {
            "id": "mu-f18-prop-crimson-silk-arch",
            "name": "무림맹 비무 경축 비단문",
            "type": "structure",
            "w": 5,
            "h": 4,
            "tags": ["murim", "wuxia", "arch", "silk", "tournament", "festival", "structure"],
            "description": "주홍 기둥에 홍금 비단 현수막·수구화·궁등롱을 화려하게 드리운 무림맹 비무 경축 비단문",
            "canvas": build_crimson_silk_arch(),
        },
    ]


def render_contact_sheet(items: list[dict], out_path: Path, scale: int = 3) -> None:
    """Render a 3x nearest-neighbor contact sheet on subtle checkerboard for QA."""
    from PIL import Image, ImageDraw

    pad = 14
    cols = 4
    cell_w = max(it["w"] * 16 * scale for it in items) + pad * 2
    rows_h = []
    for r in range(0, len(items), cols):
        row_items = items[r : r + cols]
        rows_h.append(max(it["h"] * 16 * scale for it in row_items) + 28)

    sheet = Image.new("RGBA", (cols * cell_w + pad, sum(rows_h) + pad), (32, 30, 44, 255))
    draw = ImageDraw.Draw(sheet)

    y_cur = pad // 2
    for r in range(0, len(items), cols):
        rh = rows_h[r // cols]
        for ci, it in enumerate(items[r : r + cols]):
            im = it["canvas"].im
            sw, sh = im.width * scale, im.height * scale
            scaled = im.resize((sw, sh), Image.Resampling.NEAREST)
            x0 = pad // 2 + ci * cell_w + (cell_w - sw) // 2
            y0 = y_cur + (rh - 18 - sh) // 2
            for cy in range(0, sh, 8):
                for cx in range(0, sw, 8):
                    chk = (48, 46, 62, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (40, 38, 52, 255)
                    draw.rectangle([x0 + cx, y0 + cy, x0 + min(sw, cx + 8) - 1, y0 + min(sh, cy + 8) - 1], fill=chk)
            sheet.alpha_composite(scaled, (x0, y0))
            label = f"{it['id'].replace('mu-f18-', '')} ({it['w']}x{it['h']})"
            draw.text((pad // 2 + ci * cell_w + 6, y_cur + rh - 16), label, fill=(230, 226, 210, 255))
        y_cur += rh

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")


if __name__ == "__main__":
    built = build_all()
    verify_and_publish("a08", "murim-wuxia", built)
    if "--preview" in sys.argv:
        render_contact_sheet(built, Path("/tmp/preview_a08.png"), scale=3)
