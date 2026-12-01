#!/usr/bin/env python3
"""Carbon Medium 1-Pass worker A05: wasteland-ruins Vehicles & Salvage Props (19 pieces).

All 19 sprites strictly obey `fable-city.json`, binary alpha (0/255), zero `#000000`,
material-native dark outlines, and 3/4 top-down geometry (25-40% visible top plane +
detailed front/side elevation + opaque ground contact shadow).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import TRANSPARENT, Canvas, c, verify_and_publish


# ---------------------------------------------------------------------------
# Shared micro-geometry helpers
# ---------------------------------------------------------------------------

def draw_line(cv: Canvas, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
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


def draw_wheel(cv: Canvas, cx: int, cy: int, r: int = 5, hub_ramp: str = "steel") -> None:
    """3/4 side wheel with arched dark well, rubber tire tread, and steel hubcap."""
    cv.ellipse_fill(cx, cy, r + 1, r + 1, c("kuro", 0))
    cv.ellipse_fill(cx, cy, r, r, c("kuro", 1))
    # Tire top-left rubber highlight
    for dx in range(-r + 1, r):
        for dy in range(-r + 1, r):
            d2 = dx * dx + dy * dy
            if (r - 2) ** 2 <= d2 <= r * r and dx + dy < 0:
                cv.px(cx + dx, cy + dy, c("kuro", 3))
    # Inner steel rim
    ir = max(2, r - 2)
    cv.ellipse_fill(cx, cy, ir, ir, c(hub_ramp, 2))
    cv.ellipse_fill(cx - 1, cy - 1, max(1, ir - 1), max(1, ir - 1), c(hub_ramp, 4))
    cv.px(cx, cy, c("kuro", 0))
    if r >= 5:
        cv.px(cx - 1, cy - 1, c(hub_ramp, 6))


def rust_speckle(cv: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int = 11, density: int = 7) -> None:
    """Deterministic clustered rust weathering on existing opaque pixels."""
    for y in range(y0, y1):
        for x in range(x0, x1):
            if cv.get(x, y)[3] == 0:
                continue
            h = (x * 17 + y * 31 + seed * 13) % 29
            if h == 0:
                cv.px(x, y, c("brick", 3))
                if cv.get(x + 1, y)[3] == 255:
                    cv.px(x + 1, y, c("brick", 2))
            elif h == 1 and density >= 6:
                cv.px(x, y, c("brick", 4))
            elif h == 2 and density >= 8:
                cv.px(x, y, c("orange", 2))


def ground_shadow_ellipse(cv: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Opaque ground contact shadow placed only on transparent pixels."""
    for y in range(max(0, int(cy - ry - 1)), min(cv.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(cv.w, int(cx + rx + 2))):
            if cv.get(x, y)[3] == 0:
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 0.72:
                    cv.px(x, y, c("kuro", 0))
                elif d <= 1.0:
                    cv.px(x, y, c("asphalt", 0))


# ---------------------------------------------------------------------------
# 1. wl-f18-veh-war-rig-tractor (6x3 -> 96x48)
# ---------------------------------------------------------------------------

def make_war_rig_tractor() -> Canvas:
    cv = Canvas(6, 3)  # 96x48
    # Ground contact shadow
    cv.drop_shadow(6, 40, 92, 46, c("asphalt", 0))
    cv.drop_shadow(10, 41, 89, 45, c("kuro", 0))

    # Rear fifth-wheel chassis bed (x=5..40, y=23..37)
    cv.outline_box(5, 23, 41, 30, c("tarmac", 3), c("kuro", 0), hi=c("steel", 4), sh=c("tarmac", 1))
    # Diamond plate texture + fifth-wheel hitch plate on rear deck top plane
    for x in range(7, 38, 3):
        cv.px(x, 25, c("steel", 5))
        cv.px(x + 1, 27, c("steel", 2))
    cv.ellipse_fill(19, 26, 6, 2, c("steel", 2))
    cv.ellipse_fill(19, 26, 4, 1, c("kuro", 1))
    # Chassis side frame beam
    cv.outline_box(4, 30, 42, 37, c("tarmac", 1), c("kuro", 0), hi=c("steel", 3))
    cv.rect(4, 32, 7, 35, c("red", 3))  # Taillight

    # Sleeper & Armored Cab (x=39..66)
    # 3/4 Roof top plane (y=8..17)
    cv.outline_box(40, 8, 64, 17, c("tarmac", 4), c("kuro", 0), hi=c("steel", 5), sh=c("tarmac", 2))
    # Roof turret hatch & bolted armor plates
    cv.outline_box(45, 10, 54, 15, c("steel", 3), c("steel", 0), hi=c("steel", 5))
    cv.rect(56, 10, 61, 14, c("brick", 3))
    # Horn trumpets on roof
    cv.hline(58, 65, 7, c("steel", 5))
    cv.px(65, 6, c("yellow", 4))
    cv.px(65, 7, c("yellow", 3))

    # Cab side elevation (y=17..37)
    cv.outline_box(40, 17, 66, 37, c("tarmac", 2), c("kuro", 0), hi=c("tarmac", 4), sh=c("tarmac", 0))
    # Slanted windshield front pillar (x=63..69, y=10..22)
    for i in range(9):
        cv.hline(63, 65 + i // 2, 9 + i, c("steel", 3))
        cv.px(65 + i // 2, 9 + i, c("kuro", 0))
    # Welded armored window grille (x=52..64, y=18..26)
    cv.outline_box(52, 18, 64, 26, c("kuro", 1), c("kuro", 0))
    for gx in range(54, 63, 2):
        cv.vline(gx, 19, 25, c("steel", 4))
    cv.hline(53, 63, 22, c("brick", 4))  # Rusted cross-bar
    # Sleeper armor panel + skull/hazard emblem (x=42..50, y=19..30)
    cv.outline_box(42, 19, 50, 31, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    cv.rect(45, 22, 48, 25, c("cream", 5))
    cv.px(45, 23, c("kuro", 0))
    cv.px(47, 23, c("kuro", 0))
    cv.hline(45, 48, 26, c("cream", 3))
    # Cylindrical fuel tank under cab (x=43..59, y=32..39)
    cv.outline_box(43, 32, 59, 39, c("steel", 3), c("kuro", 0), hi=c("steel", 5), sh=c("steel", 1))
    cv.vline(47, 32, 39, c("kuro", 1))
    cv.vline(54, 32, 39, c("kuro", 1))

    # Dual vertical exhaust stacks behind cab (x=36..41, y=2..33)
    for sx in (36, 39):
        cv.vline(sx, 3, 33, c("kuro", 1))
        cv.vline(sx + 1, 3, 33, c("steel", 5))
        cv.vline(sx + 2, 4, 33, c("steel", 2))
        # Perforated heat shield mid-section
        for py in range(12, 26, 2):
            cv.px(sx + 1, py, c("kuro", 1))
        # Flared soot tip
        cv.hline(sx - 1, sx + 2, 2, c("kuro", 2))
        cv.px(sx, 1, c("asphalt", 2))

    # Long Armored Nose Hood (x=66..84)
    # 3/4 Hood top plane (y=15..23)
    cv.outline_box(65, 15, 84, 23, c("tarmac", 4), c("kuro", 0), hi=c("steel", 5), sh=c("brick", 3))
    # Supercharger blower intake protruding through hood!
    cv.outline_box(70, 11, 78, 17, c("steel", 4), c("kuro", 0), hi=c("steel", 6))
    cv.rect(76, 12, 78, 16, c("red", 3))  # Red intake butterflies
    # Hood side armor + louvers (y=23..37)
    cv.outline_box(65, 23, 84, 37, c("tarmac", 2), c("kuro", 0), hi=c("steel", 3), sh=c("tarmac", 0))
    for lx in range(68, 80, 3):
        cv.vline(lx, 25, 30, c("kuro", 0))
        cv.vline(lx + 1, 25, 30, c("brick", 3))
    cv.px(82, 27, c("yellow", 5))  # Caged headlamp

    # Rust patches across cab and hood
    rust_speckle(cv, 41, 10, 83, 35, seed=5, density=8)

    # Heavy Spiked Ramming Cowcatcher Plow (x=82..95, y=18..42)
    for row, y in enumerate(range(18, 42)):
        x_end = 85 + (row * 8) // 24
        cv.hline(82, x_end, y, c("steel", 2 if row > 12 else 4))
        cv.px(82, y, c("kuro", 0))
        cv.px(x_end, y, c("kuro", 0))
        if row % 4 == 0:
            cv.hline(83, x_end, y, c("brick", 3))
    # Gleaming steel spikes jutting right
    for sy, slen in ((20, 4), (25, 5), (30, 6), (35, 6), (39, 5)):
        base_x = 85 + ((sy - 18) * 8) // 24
        cv.hline(base_x, min(95, base_x + slen), sy, c("steel", 6))
        cv.hline(base_x, min(95, base_x + slen - 1), sy + 1, c("brick", 2))
        cv.px(min(95, base_x + slen), sy, c("steel", 4))

    # Heavy Wheels: tandem rear + armored front
    draw_wheel(cv, 14, 37, r=6, hub_ramp="steel")
    draw_wheel(cv, 29, 37, r=6, hub_ramp="steel")
    draw_wheel(cv, 74, 37, r=6, hub_ramp="steel")
    # Spiked hubcap nuts
    for wx in (14, 29, 74):
        cv.px(wx, 37, c("red", 4))
    return cv


# ---------------------------------------------------------------------------
# 2. wl-f18-veh-schoolbus-shelter (6x3 -> 96x48)
# ---------------------------------------------------------------------------

def make_schoolbus_shelter() -> Canvas:
    cv = Canvas(6, 3)  # 96x48
    cv.drop_shadow(5, 40, 92, 46, c("asphalt", 0))
    cv.drop_shadow(9, 41, 89, 45, c("kuro", 0))

    # Main bus body: 3/4 rounded roof top plane (x=5..76, y=8..19)
    cv.outline_box(5, 9, 76, 19, c("yellow", 4), c("yellow", 0), hi=c("yellow", 5), sh=c("orange", 3))
    cv.hline(7, 74, 8, c("yellow", 1))
    cv.hline(8, 73, 9, c("yellow", 5))
    # Roof seams & rust streaks
    for rx in range(14, 72, 10):
        cv.vline(rx, 9, 18, c("orange", 2))
    rust_speckle(cv, 6, 10, 75, 18, seed=19, density=7)

    # Rooftop wooden lookout catwalk planks & sandbag parapet (x=18..64, y=4..14)
    cv.outline_box(18, 6, 62, 13, c("wood", 4), c("wood", 0), hi=c("cedar", 5), sh=c("wood", 2))
    for px in range(22, 60, 6):
        cv.vline(px, 7, 12, c("wood", 2))
    # Sandbags stacked at front-right of roof lookout
    for bx, by in ((52, 4), (58, 5), (55, 7)):
        cv.outline_box(bx, by, bx + 7, by + 4, c("straw", 3), c("straw", 0), hi=c("straw", 5))

    # Bus side body (x=5..76, y=19..39)
    cv.outline_box(5, 19, 76, 39, c("yellow", 3), c("kuro", 0), hi=c("yellow", 4), sh=c("orange", 1))
    # Classic black school-bus rub rails
    cv.hline(6, 75, 29, c("kuro", 1))
    cv.hline(6, 75, 33, c("kuro", 1))

    # 6 side windows patched with corrugated steel, rusted iron, and firing slits
    patches = [
        (8, "steel", 3, True),
        (18, "brick", 3, False),
        (28, "steel", 4, True),
        (38, "wood", 4, False),
        (48, "steel", 2, True),
        (58, "brick", 4, True),
    ]
    for wx, ramp, idx, slit in patches:
        cv.outline_box(wx, 20, wx + 8, 28, c(ramp, idx), c("kuro", 0), hi=c(ramp, min(5, idx + 1)))
        if slit:
            cv.hline(wx + 2, wx + 6, 23, c("kuro", 0))
        # Weld rivets at corners
        cv.px(wx + 1, 21, c("steel", 6))
        cv.px(wx + 6, 26, c("steel", 6))

    # Boarded folding entry door (x=67..74, y=20..38) + slanted windshield
    cv.outline_box(67, 20, 74, 38, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    cv.vline(70, 21, 37, c("kuro", 0))
    # Slanted armored windshield (x=74..79, y=12..24)
    for i in range(11):
        cv.hline(74, 76 + i // 3, 12 + i, c("glass", 2))
        cv.px(75, 13 + i, c("steel", 4))
        cv.px(76 + i // 3, 12 + i, c("kuro", 0))

    # Long yellow/rusted engine nose hood (x=76..91, y=21..39)
    cv.outline_box(76, 21, 90, 27, c("orange", 4), c("kuro", 0), hi=c("yellow", 5))
    cv.outline_box(76, 27, 91, 39, c("yellow", 2), c("kuro", 0), sh=c("brick", 2))
    # Welded rebar grille guard on nose
    cv.outline_box(88, 24, 93, 39, c("steel", 3), c("kuro", 0), hi=c("steel", 5))
    cv.px(89, 28, c("yellow", 5))

    # Rear access ladder on left (x=3..7, y=11..37)
    cv.vline(4, 11, 37, c("steel", 3))
    for ly in range(13, 36, 4):
        cv.hline(4, 7, ly, c("steel", 5))

    rust_speckle(cv, 7, 28, 88, 38, seed=31, density=8)

    # Wheels + scrap tire/sandbag Skirt braces
    draw_wheel(cv, 22, 38, r=6, hub_ramp="steel")
    draw_wheel(cv, 79, 38, r=6, hub_ramp="steel")
    # Stacked sandbag barricade along middle undercarriage
    for sx in (34, 43, 52, 60):
        cv.outline_box(sx, 36, sx + 9, 41, c("straw", 2), c("straw", 0), hi=c("straw", 4))
    return cv


# ---------------------------------------------------------------------------
# 3. wl-f18-veh-scrap-chopper (3x2 -> 48x32)
# ---------------------------------------------------------------------------

def make_scrap_chopper() -> Canvas:
    cv = Canvas(3, 2)  # 48x32
    ground_shadow_ellipse(cv, 24, 27, 19, 3.2)

    # Rear fat tire & front chopper wheel
    draw_wheel(cv, 11, 21, r=6, hub_ramp="steel")
    draw_wheel(cv, 37, 21, r=6, hub_ramp="steel")

    # Rear fender (spiked/rusted) over rear tire
    for dx in range(-6, 4):
        fy = 14 + abs(dx) // 2
        cv.px(11 + dx, fy, c("brick", 3))
        cv.px(11 + dx, fy - 1, c("kuro", 0))

    # Steel tubular frame & exposed V-twin engine block (x=16..29, y=14..24)
    cv.outline_box(18, 15, 28, 24, c("steel", 2), c("kuro", 0), hi=c("steel", 5))
    # V-twin cooling fins
    for fy in (17, 19, 21):
        cv.hline(19, 27, fy, c("steel", 5))
        cv.hline(19, 27, fy + 1, c("kuro", 1))
    # Twin long rusted exhaust pipes sweeping back (x=4..24, y=22..25)
    cv.hline(5, 24, 22, c("steel", 5))
    cv.hline(4, 24, 23, c("brick", 3))
    cv.hline(5, 23, 24, c("kuro", 0))

    # Stepped leather seat + canvas/leather saddlebag (x=9..20, y=11..20)
    cv.outline_box(15, 12, 22, 16, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 4))
    # Sissy-bar backrest on left
    cv.vline(10, 6, 15, c("steel", 4))
    cv.vline(11, 6, 15, c("kuro", 0))
    # Saddlebag with brass buckle (3/4 top flap + front pouch)
    cv.outline_box(9, 14, 17, 21, c("wood", 3), c("wood", 0), hi=c("cedar", 4), sh=c("wood", 1))
    cv.px(13, 17, c("yellow", 4))

    # Chipped Red Teardrop Fuel Tank (x=21..30, y=9..15): 3/4 top gloss + side
    cv.outline_box(21, 9, 30, 15, c("red", 3), c("red", 0), hi=c("red", 5), sh=c("red", 1))
    cv.hline(23, 28, 10, c("ee9a6a" if False else "red", 5))
    cv.px(25, 9, c("steel", 5))  # Gas cap

    # Long raked front forks (from steering neck (28,8) down to axle (37,21))
    draw_line(cv, 28, 8, 37, 21, c("kuro", 0))
    draw_line(cv, 29, 8, 38, 21, c("steel", 6))
    draw_line(cv, 30, 9, 38, 20, c("steel", 3))
    # High ape-hanger handlebars & round headlamp
    cv.vline(27, 4, 9, c("steel", 4))
    cv.hline(24, 28, 4, c("kuro", 1))
    cv.outline_box(30, 9, 34, 13, c("steel", 3), c("kuro", 0))
    cv.rect(32, 10, 34, 12, c("yellow", 5))
    # Kickstand
    draw_line(cv, 21, 23, 19, 27, c("steel", 2))
    return cv


# ---------------------------------------------------------------------------
# 4. wl-f18-veh-water-tanker-trailer (5x3 -> 80x48)
# ---------------------------------------------------------------------------

def make_water_tanker_trailer() -> Canvas:
    cv = Canvas(5, 3)  # 80x48
    cv.drop_shadow(6, 40, 75, 45, c("asphalt", 0))
    cv.drop_shadow(10, 41, 68, 44, c("kuro", 0))

    # Cylindrical steel tank body (x=7..67, y=8..33)
    # Rounded end caps + 3/4 cylindrical shading bands
    band_colors = [
        (8, 10, c("steel", 1)),    # Top outline
        (10, 13, c("steel", 5)),   # 3/4 Top crown highlight
        (13, 17, c("steel", 6)),   # Specular upper top plane
        (17, 19, c("steel", 4)),   # Upper shoulder
        (19, 24, c("blue", 3)),    # Weathered BLUE potable-water stripe!
        (24, 26, c("blue", 2)),    # Lower stripe shade
        (26, 30, c("steel", 2)),   # Shaded belly
        (30, 32, c("steel", 1)),   # Underbelly
        (32, 33, c("kuro", 0)),    # Bottom edge
    ]
    for y0, y1, col in band_colors:
        for y in range(y0, y1):
            # Rounded elliptical caps on left (x=7..12) and right (x=62..67)
            dy = abs(y - 20.5) / 12.5
            inset = int(dy * dy * 4.5)
            cv.hline(7 + inset, 67 - inset, y, col)
            cv.px(7 + inset, y, c("steel", 0))
            cv.px(66 - inset, y, c("steel", 0))

    # Right elliptical end-cap face visible in 3/4 perspective (x=60..67, y=9..32)
    cv.ellipse_fill(63, 20, 4, 11, c("steel", 0))
    cv.ellipse_fill(63, 20, 3, 10, c("steel", 3))
    cv.ellipse_fill(62, 18, 2, 6, c("steel", 4))

    # 4 structural circumferential steel rib hoops
    for hx in (18, 31, 44, 56):
        cv.vline(hx, 9, 32, c("steel", 1))
        cv.vline(hx + 1, 10, 31, c("steel", 5))

    # Welded patch plates & rust streaks over tank & blue stripe
    cv.outline_box(22, 15, 30, 23, c("brick", 3), c("brick", 0), hi=c("brick", 5))
    cv.outline_box(46, 20, 54, 28, c("steel", 3), c("kuro", 0), hi=c("steel", 5))
    rust_speckle(cv, 10, 11, 61, 31, seed=43, density=8)

    # Top catwalk plank & 2 circular fill hatches (y=5..11)
    cv.hline(16, 58, 7, c("wood", 4))
    cv.hline(16, 58, 8, c("wood", 2))
    for mx in (26, 48):
        cv.outline_box(mx, 5, mx + 7, 10, c("steel", 4), c("kuro", 0), hi=c("steel", 6))

    # Red valve handwheel & coiled black/teal water hose on side (x=34..43, y=21..35)
    cv.ellipse_fill(37, 25, 3, 3, c("red", 1))
    cv.ellipse_fill(37, 25, 2, 2, c("red", 4))
    cv.px(37, 25, c("steel", 6))
    # Coiled hose hanging on bracket
    cv.ellipse_fill(50, 29, 4, 4, c("kuro", 1))
    cv.ellipse_fill(50, 29, 3, 3, c("teal", 2))
    cv.ellipse_fill(50, 29, 1, 1, c("steel", 2))

    # Trailer steel undercarriage & A-frame hitch + jack stand on right (x=64..77)
    cv.outline_box(6, 32, 66, 37, c("tarmac", 2), c("kuro", 0), hi=c("steel", 3))
    cv.hline(65, 76, 34, c("steel", 4))
    cv.hline(65, 77, 35, c("kuro", 0))
    cv.px(76, 33, c("steel", 5))  # Hitch coupler
    # Screw jack leg supporting tongue
    cv.vline(69, 35, 42, c("steel", 3))
    cv.vline(70, 35, 42, c("kuro", 0))
    cv.hline(67, 73, 42, c("steel", 2))

    # Dual rear tandem wheels
    draw_wheel(cv, 17, 38, r=6, hub_ramp="steel")
    draw_wheel(cv, 31, 38, r=6, hub_ramp="steel")
    return cv


# ---------------------------------------------------------------------------
# 5. wl-f18-veh-burned-sedan-hulk (4x2 -> 64x32)
# ---------------------------------------------------------------------------

def make_burned_sedan_hulk() -> Canvas:
    cv = Canvas(4, 2)  # 64x32
    cv.drop_shadow(4, 25, 60, 30, c("asphalt", 0))
    cv.drop_shadow(8, 26, 56, 29, c("kuro", 0))

    # Crumpled scorched trunk & lower sedan hull (x=4..58, y=14..24)
    cv.outline_box(4, 14, 44, 24, c("brick", 2), c("kuro", 0), hi=c("brick", 4), sh=c("tarmac", 0))
    cv.outline_box(4, 13, 17, 17, c("tarmac", 3), c("kuro", 0), hi=c("brick", 4))  # Trunk lid top

    # Dented 3/4 roof top plane (x=17..41, y=7..13) + burnt-out cabin pillars
    cv.outline_box(17, 7, 41, 13, c("brick", 3), c("kuro", 0), hi=c("brick", 5), sh=c("tarmac", 2))
    # Scorched soot patch in middle of roof
    cv.ellipse_fill(28, 10, 6, 2, c("tarmac", 1))
    # Empty window cavities showing charred interior & B-pillar
    cv.rect(18, 12, 41, 17, c("kuro", 0))
    cv.rect(20, 13, 28, 17, c("asphalt", 1))
    cv.rect(31, 13, 39, 17, c("asphalt", 1))
    cv.vline(29, 11, 23, c("brick", 2))  # Door pillar
    # Burnt seat frame visible inside
    cv.rect(23, 14, 26, 17, c("steel", 2))

    # Open front engine bay (x=42..58, y=14..23) + Propped-open rusted hood!
    cv.outline_box(42, 14, 58, 23, c("asphalt", 0), c("kuro", 0))
    # Rusted engine block + air filter inside bay
    cv.outline_box(45, 14, 53, 20, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    cv.ellipse_fill(49, 15, 3, 1, c("brick", 4))
    # Tilted open hood rising up-left from front hinge (x=44..58, y=4..14)
    for i in range(11):
        hx0 = 44 + i
        cv.hline(hx0, min(59, hx0 + 5), 4 + i, c("brick", 4 if i < 5 else 2))
        cv.px(hx0 - 1, 4 + i, c("kuro", 0))
        cv.px(min(59, hx0 + 5), 4 + i, c("kuro", 0))
    # Prop rod holding hood open
    draw_line(cv, 47, 7, 46, 15, c("steel", 4))

    # Empty dark wheel arches + Stacked concrete cinderblocks!
    for wx in (15, 47):
        cv.ellipse_fill(wx, 22, 5, 4, c("kuro", 0))
        # Two stacked cinderblocks with dark core holes
        cv.outline_box(wx - 4, 21, wx + 5, 28, c("concrete", 3), c("concrete", 0), hi=c("concrete", 5))
        cv.hline(wx - 3, wx + 4, 24, c("concrete", 1))
        cv.px(wx - 2, 22, c("kuro", 0))
        cv.px(wx + 2, 22, c("kuro", 0))
        cv.px(wx - 2, 26, c("kuro", 0))
        cv.px(wx + 2, 26, c("kuro", 0))

    rust_speckle(cv, 5, 8, 56, 23, seed=7, density=9)
    return cv


# ---------------------------------------------------------------------------
# 6. wl-f18-str-wind-turbine-scrap (3x5 -> 48x80)
# ---------------------------------------------------------------------------

def make_wind_turbine_scrap() -> Canvas:
    cv = Canvas(3, 5)  # 48x80
    cv.drop_shadow(8, 71, 43, 77, c("asphalt", 0))
    cv.drop_shadow(11, 72, 40, 76, c("kuro", 0))

    # Cracked concrete foundation pad (x=7..39, y=63..74): 3/4 top + front
    cv.outline_box(7, 63, 39, 69, c("concrete", 4), c("concrete", 0), hi=c("concrete", 5))
    cv.outline_box(7, 69, 39, 74, c("concrete", 2), c("concrete", 0), sh=c("concrete", 1))
    draw_line(cv, 14, 65, 19, 68, c("concrete", 1))  # Crack

    # Tapered steel lattice pylon (y=22..67, x narrowing from 12..28 to 17..23)
    for y in range(22, 67):
        t = (y - 22) / 45.0
        lx = int(17 - 5 * t)
        rx = int(23 + 5 * t)
        cv.px(lx, y, c("kuro", 0))
        cv.px(lx + 1, y, c("steel", 4))
        cv.px(rx - 1, y, c("steel", 2))
        cv.px(rx, y, c("kuro", 0))
    # X-bracing & horizontal struts up lattice
    levels = [24, 32, 40, 48, 56, 65]
    for i in range(len(levels) - 1):
        ya, yb = levels[i], levels[i + 1]
        la = int(17 - 5 * (ya - 22) / 45.0) + 1
        ra = int(23 + 5 * (ya - 22) / 45.0) - 1
        lb = int(17 - 5 * (yb - 22) / 45.0) + 1
        rb = int(23 + 5 * (yb - 22) / 45.0) - 1
        cv.hline(la, ra + 1, ya, c("steel", 3))
        draw_line(cv, la, ya, rb, yb, c("steel", 3))
        draw_line(cv, ra, ya, lb, yb, c("brick", 3 if i % 2 else 2))

    # Heavy salvaged battery box & charge controller at base-right (x=25..42, y=56..72)
    cv.outline_box(25, 56, 42, 62, c("steel", 4), c("kuro", 0), hi=c("steel", 6))  # 3/4 Top lid
    cv.outline_box(25, 62, 42, 72, c("blue", 2), c("kuro", 0), hi=c("blue", 4), sh=c("blue", 0))
    # Positive/negative terminals + red/yellow power cables climbing tower
    cv.rect(28, 58, 30, 60, c("red", 4))
    cv.rect(37, 58, 39, 60, c("teal", 4))
    cv.rect(28, 64, 34, 68, c("yellow", 4))  # Hazard sticker
    draw_line(cv, 28, 58, 22, 48, c("red", 3))
    draw_line(cv, 22, 48, 21, 25, c("red", 3))

    # Generator nacelle barrel at top (x=15..29, y=16..24) + tail vane on left
    draw_line(cv, 6, 17, 15, 20, c("kuro", 0))
    cv.outline_box(5, 14, 12, 20, c("brick", 3), c("kuro", 0), hi=c("orange", 4))  # Scrap tail vane
    cv.outline_box(15, 16, 29, 24, c("steel", 3), c("kuro", 0), hi=c("steel", 5), sh=c("steel", 1))

    # 3 Patched Sheet-Metal Rotor Blades radiating from hub (23, 20)
    blades = [
        # (tip_x, tip_y, perp_dx, perp_dy, patch_ramp)
        (7, 3, 2, -2, "yellow"),
        (43, 8, 1, 3, "brick"),
        (34, 41, -3, 1, "steel"),
    ]
    for tx, ty, pdx, pdy, pramp in blades:
        steps = 22
        for s in range(3, steps + 1):
            u = s / steps
            bx = int(23 + (tx - 23) * u)
            by = int(20 + (ty - 20) * u)
            # Blade chord width
            for w in range(4):
                px = bx + (pdx * w) // 3
                py = by + (pdy * w) // 3
                if w in (0, 3):
                    col = c("kuro", 0)
                elif 0.42 < u < 0.75:
                    col = c(pramp, 4 if w == 1 else 3)
                else:
                    col = c("steel", 5 if w == 1 else 3)
                cv.px(px, py, col)
        draw_line(cv, 23, 20, tx, ty, c("steel", 1))

    # Rotor nose cone hub
    cv.ellipse_fill(23, 20, 3, 3, c("kuro", 0))
    cv.ellipse_fill(23, 20, 2, 2, c("brick", 4))
    cv.px(22, 19, c("steel", 6))
    return cv


# ---------------------------------------------------------------------------
# 7. wl-f18-prop-radstag-spit-fire (3x2 -> 48x32)
# ---------------------------------------------------------------------------

def make_radstag_spit_fire() -> Canvas:
    cv = Canvas(3, 2)  # 48x32
    ground_shadow_ellipse(cv, 24, 27, 19, 3.5)

    # Ring of desert stones beneath firepit
    for sx in (11, 16, 22, 28, 34):
        cv.outline_box(sx, 24, sx + 5, 28, c("stone", 3), c("stone", 0), hi=c("stone", 5))

    # Rusted half-barrel firepit (x=10..38, y=15..26)
    # Rounded belly + steel legs
    cv.vline(13, 23, 28, c("kuro", 1))
    cv.vline(34, 23, 28, c("kuro", 1))
    cv.outline_box(10, 16, 38, 25, c("brick", 2), c("kuro", 0), hi=c("brick", 4), sh=c("steel", 1))
    cv.vline(19, 17, 24, c("kuro", 1))
    cv.vline(28, 17, 24, c("kuro", 1))

    # 3/4 Open trough interior packed with glowing orange/yellow coals & charred wood
    cv.outline_box(11, 14, 37, 20, c("darkwood", 1), c("kuro", 0))
    cv.ellipse_fill(24, 17, 11, 2, c("red", 3))
    cv.ellipse_fill(24, 17, 8, 2, c("orange", 4))
    for cx, cy, col in (
        (17, 17, c("yellow", 5)),
        (21, 16, c("yellow", 4)),
        (24, 17, c("yellow", 5)),
        (27, 16, c("orange", 5)),
        (30, 17, c("yellow", 4)),
        (19, 15, c("orange", 5)),
        (25, 14, c("yellow", 5)),
    ):
        cv.px(cx, cy, col)

    # Left & right Y-forked iron rebar uprights + hand-crank spit rod
    for ux in (7, 40):
        cv.vline(ux, 7, 28, c("kuro", 0))
        cv.vline(ux + 1, 7, 28, c("steel", 3))
        cv.px(ux - 1, 6, c("steel", 4))
        cv.px(ux + 2, 6, c("steel", 2))
    # Crank handle on left
    cv.hline(3, 7, 8, c("steel", 4))
    cv.vline(3, 8, 12, c("wood", 4))
    # Iron spit rod across (y=8)
    cv.hline(7, 42, 8, c("steel", 5))
    cv.hline(7, 42, 9, c("kuro", 1))

    # Spit-roasted radstag haunch / rib roast (x=14..28, y=5..13)
    cv.ellipse_fill(21, 9, 7, 4, c("brick", 0))
    cv.ellipse_fill(21, 9, 6, 3, c("cha", 4))
    cv.ellipse_fill(20, 8, 4, 2, c("cha", 6))
    # Exposed bleached rib bones
    for rx in (18, 21, 24):
        cv.vline(rx, 6, 11, c("cream", 5))
    cv.hline(13, 16, 8, c("cream", 6))  # Shank bone

    # Hanging blackened tin cookpot on right of spit (x=30..36, y=8..15)
    cv.px(33, 7, c("steel", 4))
    cv.outline_box(30, 9, 36, 15, c("steel", 2), c("kuro", 0), hi=c("steel", 5), sh=c("kuro", 1))
    cv.hline(31, 35, 10, c("orange", 4))  # Hot stew inside rim
    return cv


# ---------------------------------------------------------------------------
# 8. wl-f18-prop-salvage-gantry-crane (4x4 -> 64x64)
# ---------------------------------------------------------------------------

def make_salvage_gantry_crane() -> Canvas:
    cv = Canvas(4, 4)  # 64x64
    # Shadows under wheeled skids & central drip pan
    cv.drop_shadow(3, 56, 21, 61, c("kuro", 0))
    cv.drop_shadow(43, 56, 61, 61, c("kuro", 0))
    cv.drop_shadow(22, 54, 42, 59, c("asphalt", 0))

    # Oil drip pan on ground beneath suspended engine (x=23..41, y=50..57)
    cv.outline_box(23, 50, 41, 57, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    cv.rect(25, 52, 39, 55, c("kuro", 0))
    cv.ellipse_fill(32, 53, 5, 1, c("tarmac", 1))

    # Left & Right A-frame splayed legs + heavy wheeled base skids
    for side_x, center_x in ((5, 11), (45, 53)):
        # 3/4 Wheeled base skid beam
        cv.outline_box(side_x - 2, 52, side_x + 14, 57, c("yellow", 3), c("kuro", 0), hi=c("yellow", 5), sh=c("brick", 2))
        # Caster wheels at front & rear of skid
        cv.rect(side_x - 1, 57, side_x + 3, 60, c("kuro", 1))
        cv.rect(side_x + 9, 57, side_x + 13, 60, c("kuro", 1))
        # Two A-frame steel struts converging to top beam at y=14
        draw_line(cv, side_x, 52, center_x - 2, 14, c("kuro", 0))
        draw_line(cv, side_x + 1, 52, center_x - 1, 14, c("yellow", 4))
        draw_line(cv, side_x + 2, 52, center_x, 14, c("orange", 2))

        draw_line(cv, side_x + 11, 52, center_x + 2, 14, c("kuro", 0))
        draw_line(cv, side_x + 10, 52, center_x + 1, 14, c("yellow", 3))
        draw_line(cv, side_x + 9, 52, center_x, 14, c("brick", 3))
        # Horizontal gusset plate mid-leg
        cv.hline(side_x + 2, side_x + 9, 34, c("steel", 3))
        cv.hline(side_x + 2, side_x + 9, 35, c("kuro", 0))

    # Heavy Overhead I-Beam Girder (x=4..60, y=5..15)
    # 3/4 Top flange plane (y=5..10)
    cv.outline_box(4, 5, 60, 10, c("yellow", 4), c("kuro", 0), hi=c("yellow", 5))
    # Front I-beam web (y=10..15) with hazard stripes at ends
    cv.outline_box(4, 10, 60, 15, c("orange", 3), c("kuro", 0), sh=c("brick", 2))
    for hx in (6, 8, 10, 52, 54, 56):
        cv.vline(hx, 11, 14, c("kuro", 1))
    rust_speckle(cv, 6, 6, 58, 14, seed=23, density=8)

    # Chain hoist trolley on beam (x=27..37, y=9..18)
    cv.outline_box(27, 9, 37, 18, c("steel", 3), c("kuro", 0), hi=c("steel", 5))
    # Hanging chain links (y=18..28)
    for cy in range(18, 29):
        col = c("steel", 5 if cy % 2 == 0 else 2)
        cv.px(30, cy, col)
        cv.px(33, cy, col)
        if cy > 22:
            # Hand-pull loop chain hanging down right
            cv.px(37, cy, c("steel", 3 if cy % 2 else 1))
    for cy in range(29, 44):
        cv.px(38, cy, c("steel", 3 if cy % 2 else 1))

    # Suspended V8 Engine Block (x=22..42, y=27..45)
    # V-angled left & right cylinder valve covers (3/4 top planes)
    cv.outline_box(22, 28, 32, 36, c("red", 3), c("kuro", 0), hi=c("red", 5))
    cv.outline_box(32, 28, 42, 36, c("red", 2), c("kuro", 0), hi=c("red", 4))
    # Central carburetor / air-cleaner dome on top
    cv.ellipse_fill(32, 28, 4, 2, c("steel", 5))
    cv.px(32, 27, c("kuro", 0))
    # Cast-iron block, pulleys & belt on front face (y=35..45)
    cv.outline_box(24, 35, 40, 44, c("steel", 2), c("kuro", 0), hi=c("steel", 4), sh=c("tarmac", 0))
    cv.ellipse_fill(32, 41, 3, 3, c("kuro", 1))
    cv.px(32, 41, c("steel", 5))  # Crankshaft pulley
    cv.ellipse_fill(29, 37, 2, 2, c("steel", 4))
    cv.ellipse_fill(35, 37, 2, 2, c("steel", 4))
    return cv


# ---------------------------------------------------------------------------
# 9. wl-f18-prop-emp-coil-pylon (2x4 -> 32x64)
# ---------------------------------------------------------------------------

def make_emp_coil_pylon() -> Canvas:
    cv = Canvas(2, 4)  # 32x64
    cv.drop_shadow(4, 56, 29, 61, c("asphalt", 0))
    cv.drop_shadow(6, 57, 27, 60, c("kuro", 0))

    # Heavy transformer base cabinet (x=4..28, y=42..58)
    # 3/4 Top armored deck (y=42..48)
    cv.outline_box(4, 42, 28, 48, c("steel", 4), c("kuro", 0), hi=c("steel", 5))
    # Front cabinet elevation (y=48..58)
    cv.outline_box(4, 48, 28, 58, c("tarmac", 2), c("kuro", 0), hi=c("steel", 3), sh=c("tarmac", 0))
    # Yellow high-voltage diamond plaque + vents
    cv.rect(7, 50, 12, 55, c("yellow", 4))
    cv.px(9, 51, c("kuro", 0))
    cv.px(8, 52, c("kuro", 0))
    cv.px(9, 53, c("kuro", 0))
    for vy in (50, 52, 54):
        cv.hline(15, 25, vy, c("kuro", 0))
        cv.hline(15, 25, vy + 1, c("orange", 3))
    rust_speckle(cv, 5, 43, 27, 57, seed=17, density=6)

    # Central Copper-Wound Capacitor Column (x=11..21, y=13..45)
    cv.outline_box(11, 13, 21, 45, c("orange", 3), c("kuro", 0))
    for cy in range(14, 44):
        if cy % 2 == 0:
            cv.hline(12, 16, cy, c("orange", 5))
            cv.hline(16, 20, cy, c("orange", 3))
        else:
            cv.hline(12, 20, cy, c("orange", 1))

    # 3 Energized Steel + Teal Spark Toroid Rings along column
    for ry in (20, 28, 36):
        cv.outline_box(8, ry - 2, 24, ry + 2, c("steel", 3), c("kuro", 0), hi=c("teal", 5))
        cv.hline(9, 23, ry, c("teal", 4))

    # Large 3/4 Crown Toroid Emitter Ring at top (x=5..27, y=5..15)
    cv.ellipse_fill(16, 10, 11, 5, c("kuro", 0))
    cv.ellipse_fill(16, 10, 10, 4, c("steel", 3))
    cv.ellipse_fill(15, 9, 8, 3, c("steel", 5))
    cv.ellipse_fill(16, 10, 5, 2, c("kuro", 1))
    cv.px(16, 9, c("orange", 5))  # Central cathode spike
    cv.px(16, 7, c("coolwhite", 5))

    # Crackling bright teal electric arcs around crown & rings!
    arcs = [
        (4, 9), (3, 10), (5, 12),
        (27, 8), (28, 9), (26, 11),
        (7, 25), (6, 26), (25, 33), (26, 34),
        (11, 4), (12, 3), (20, 4),
    ]
    for ax, ay in arcs:
        cv.px(ax, ay, c("teal", 5))
    cv.px(4, 10, c("coolwhite", 5))
    cv.px(27, 9, c("coolwhite", 5))
    return cv


# ---------------------------------------------------------------------------
# 10. wl-f18-prop-scrap-baler-press (3x3 -> 48x48)
# ---------------------------------------------------------------------------

def make_scrap_baler_press() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    cv.drop_shadow(5, 40, 45, 45, c("asphalt", 0))
    cv.drop_shadow(7, 41, 43, 44, c("kuro", 0))

    # Upper Hydraulic Ram Crown Bridge (x=6..36, y=5..15)
    cv.outline_box(6, 5, 36, 10, c("midori", 4), c("midori", 0), hi=c("midori", 6))
    cv.outline_box(6, 10, 36, 15, c("midori", 2), c("midori", 0))
    # Central vertical hydraulic cylinder & polished chrome piston (x=17..25, y=2..22)
    cv.outline_box(17, 2, 25, 11, c("steel", 3), c("kuro", 0), hi=c("steel", 5))
    cv.outline_box(19, 11, 23, 21, c("steel", 5), c("kuro", 0), hi=c("steel", 6))
    # Heavy press platen plate inside chamber (x=12..30, y=20..24)
    cv.outline_box(12, 20, 30, 24, c("steel", 3), c("kuro", 0), hi=c("steel", 5))

    # Main Heavy Midori Press Frame Body (x=5..37, y=15..42)
    # Left & right thick vertical columns + lower base sill
    cv.outline_box(5, 15, 12, 42, c("midori", 3), c("midori", 0), hi=c("midori", 5), sh=c("midori", 1))
    cv.outline_box(30, 15, 37, 42, c("midori", 2), c("midori", 0), hi=c("midori", 4), sh=c("midori", 1))
    cv.outline_box(5, 36, 37, 42, c("midori", 2), c("midori", 0), hi=c("steel", 4))
    # Dark interior compression chamber (x=12..30, y=15..36)
    cv.rect(12, 15, 30, 20, c("kuro", 0))
    cv.rect(12, 24, 30, 36, c("kuro", 1))

    # Compacted 3/4 Crushed Scrap-Metal Cube sitting in chamber (x=14..28, y=25..36)!
    # Top plane of cube (y=25..29) + front compressed car-door colors (y=29..36)
    cv.outline_box(14, 25, 28, 29, c("steel", 4), c("kuro", 0), hi=c("yellow", 4))
    cv.outline_box(14, 29, 28, 36, c("steel", 3), c("kuro", 0))
    for py in range(30, 35):
        for px in range(15, 27):
            col = [c("red", 3), c("steel", 4), c("yellow", 3), c("blue", 3), c("brick", 3)][(px * 3 + py * 5) % 5]
            cv.px(px, py, col)

    # Side Hydraulic Control Box & Pressure Gauge (x=36..44, y=18..36)
    cv.outline_box(36, 18, 44, 23, c("steel", 4), c("kuro", 0), hi=c("steel", 5))  # Top plane
    cv.outline_box(36, 23, 44, 36, c("steel", 2), c("kuro", 0))
    # White pressure dial + red/green pushbuttons + pull lever
    cv.rect(38, 25, 42, 29, c("cream", 5))
    cv.px(40, 26, c("red", 4))
    cv.px(38, 31, c("red", 4))
    cv.px(41, 31, c("foliage", 5))
    draw_line(cv, 37, 16, 42, 13, c("red", 4))  # Hydraulic hose

    rust_speckle(cv, 6, 16, 36, 41, seed=29, density=7)
    return cv


# ---------------------------------------------------------------------------
# 11. wl-f18-prop-toxic-drum-spill (3x2 -> 48x32)
# ---------------------------------------------------------------------------

def draw_upright_hazard_drum(cv: Canvas, x0: int, y0: int) -> None:
    """12x20 upright 3/4 yellow radioactive barrel."""
    # Cylindrical body (x0..x0+12, y0+3..y0+20)
    for y in range(y0 + 3, y0 + 20):
        for dx in range(12):
            if dx in (0, 11) or y == y0 + 19:
                col = c("kuro", 0)
            elif y in (y0 + 8, y0 + 14):
                col = c("kuro", 1)  # Black rolling hoops
            elif dx in (1, 2):
                col = c("yellow", 4)
            elif dx in (3, 4, 5):
                col = c("yellow", 5 if y < y0 + 8 else 4)
            elif dx in (6, 7, 8):
                col = c("yellow", 3)
            else:
                col = c("orange", 2)
            cv.px(x0 + dx, y, col)
    # 3/4 Elliptical top lid (y0..y0+5)
    cv.ellipse_fill(x0 + 5.5, y0 + 2.5, 5.5, 2.6, c("kuro", 0))
    cv.ellipse_fill(x0 + 5.5, y0 + 2.5, 4.5, 1.8, c("yellow", 5))
    cv.px(x0 + 4, y0 + 2, c("kuro", 1))  # Bung cap
    cv.px(x0 + 8, y0 + 3, c("steel", 4))
    # Black trefoil hazard diamond on front mid-band
    cv.rect(x0 + 4, y0 + 10, x0 + 8, y0 + 13, c("yellow", 5))
    cv.px(x0 + 5, y0 + 10, c("kuro", 0))
    cv.px(x0 + 7, y0 + 10, c("kuro", 0))
    cv.px(x0 + 6, y0 + 12, c("kuro", 0))


def make_toxic_drum_spill() -> Canvas:
    cv = Canvas(3, 2)  # 48x32
    ground_shadow_ellipse(cv, 17, 24, 14, 4)

    # Rear-right & front-left upright trefoil barrels
    draw_upright_hazard_drum(cv, 14, 2)
    draw_upright_hazard_drum(cv, 4, 5)
    rust_speckle(cv, 5, 8, 25, 23, seed=13, density=6)

    # Spreading puddle of glowing green radioactive goo (x=19..46, y=20..30)
    cv.ellipse_fill(33, 25, 12, 4.2, c("foliage", 1))
    cv.ellipse_fill(33, 25, 11, 3.4, c("foliage", 3))
    cv.ellipse_fill(34, 25, 8.5, 2.5, c("lawn", 4))
    cv.ellipse_fill(25, 26, 5, 2.0, c("foliage", 4))
    cv.ellipse_fill(36, 25, 5, 1.6, c("foliage", 5))
    # Bright glowing bubbles in slime
    for bx, by in ((26, 25), (32, 24), (36, 25), (40, 26), (34, 26)):
        cv.px(bx, by, c("foliage", 6))
    cv.px(35, 24, c("yellow", 5))

    # Tipped-over barrel on right (x=23..40, y=12..23) pouring green goo out right!
    cv.outline_box(23, 12, 39, 22, c("yellow", 3), c("kuro", 0), hi=c("yellow", 5), sh=c("orange", 2))
    cv.vline(28, 13, 21, c("kuro", 1))
    cv.vline(33, 13, 21, c("kuro", 1))
    # Dark open barrel mouth on right (x=37..41, y=13..22)
    cv.ellipse_fill(39, 17, 2.5, 4.5, c("kuro", 0))
    cv.ellipse_fill(39, 17, 1.5, 3.5, c("kuro", 1))
    # Stream of green goo pouring out of open mouth into puddle
    cv.rect(38, 18, 41, 24, c("foliage", 5))
    cv.vline(39, 19, 25, c("foliage", 6))
    return cv


# ---------------------------------------------------------------------------
# 12. wl-f18-prop-cart-barricade (3x2 -> 48x32)
# ---------------------------------------------------------------------------

def draw_shopping_cart(cv: Canvas, x0: int, y0: int, flip: bool = False) -> None:
    """16x18 wire-mesh shopping cart."""
    # Basket top rim + lattice sides
    bx0, bx1 = (x0 + 3, x0 + 15) if not flip else (x0 + 1, x0 + 13)
    cv.outline_box(bx0, y0 + 2, bx1, y0 + 6, c("steel", 4), c("steel", 0), hi=c("steel", 6))
    # Wire basket lattice body (y0+6..y0+13)
    for y in range(y0 + 6, y0 + 13):
        for x in range(bx0 + 1, bx1 - 1):
            if (x + y) % 2 == 0:
                cv.px(x, y, c("steel", 5 if y < y0 + 9 else 3))
            else:
                cv.px(x, y, c("tarmac", 1))
        cv.px(bx0, y, c("steel", 1))
        cv.px(bx1 - 1, y, c("steel", 1))
    # Red push handle
    hx = bx0 - 2 if not flip else bx1
    cv.rect(hx, y0 + 1, hx + 2, y0 + 4, c("red", 4))
    cv.vline(hx + 1, y0 + 4, y0 + 15, c("steel", 3))
    # Lower tubular base + small caster wheels
    cv.hline(bx0, bx1, y0 + 15, c("steel", 3))
    for wx in (bx0 + 1, bx1 - 3):
        cv.rect(wx, y0 + 16, wx + 2, y0 + 18, c("kuro", 1))


def make_cart_barricade() -> Canvas:
    cv = Canvas(3, 2)  # 48x32
    cv.drop_shadow(4, 25, 45, 30, c("asphalt", 0))
    cv.drop_shadow(7, 26, 42, 29, c("kuro", 0))

    # Left & Right jammed wire shopping carts
    draw_shopping_cart(cv, 3, 9, flip=False)
    draw_shopping_cart(cv, 29, 8, flip=True)

    # Central tilted wooden shipping pallet wedged upright (x=16..32, y=6..27)
    cv.outline_box(16, 6, 32, 27, c("wood", 2), c("wood", 0))
    # Vertical stringers + horizontal wooden slats with grain & nail heads
    for sx in (17, 23, 29):
        cv.rect(sx, 7, sx + 2, 26, c("wood", 3))
    for sy in (7, 11, 15, 19, 23):
        cv.outline_box(16, sy, 32, sy + 3, c("cedar", 4), c("wood", 0), hi=c("cedar", 5))
        cv.px(18, sy + 1, c("kuro", 1))
        cv.px(30, sy + 1, c("kuro", 1))

    # Sandbags bracing bottom front
    for bx in (11, 22):
        cv.outline_box(bx, 23, bx + 9, 28, c("straw", 3), c("straw", 0), hi=c("straw", 5))

    # Coils of concertina razor/barbed wire across top & front!
    for cx in range(6, 41, 5):
        cy = 7 if 15 <= cx <= 31 else 10
        for a in range(0, 360, 45):
            rad = math.radians(a)
            px = int(round(cx + 3 * math.cos(rad)))
            py = int(round(cy + 3 * math.sin(rad)))
            cv.px(px, py, c("steel", 5 if a < 180 else 2))
        cv.px(cx, cy - 3, c("steel", 6))  # Razor barb glint
    return cv


# ---------------------------------------------------------------------------
# 13. wl-f18-prop-hydro-planter-trough (3x2 -> 48x32)
# ---------------------------------------------------------------------------

def make_hydro_planter_trough() -> Canvas:
    cv = Canvas(3, 2)  # 48x32
    cv.drop_shadow(5, 25, 44, 30, c("asphalt", 0))
    cv.drop_shadow(8, 26, 41, 29, c("kuro", 0))

    # Wooden sawhorse stand legs under troughs (x=7..41, y=20..28)
    for lx in (8, 23, 38):
        cv.rect(lx, 20, lx + 3, 28, c("wood", 3))
        cv.vline(lx, 20, 28, c("wood", 0))
        cv.vline(lx + 2, 20, 28, c("cedar", 4))
    cv.hline(8, 41, 24, c("wood", 2))

    # Small tin nutrient bucket under frame
    cv.outline_box(15, 22, 21, 28, c("steel", 3), c("kuro", 0), hi=c("teal", 4))

    # Two lengthwise-halved BLUE plastic drum troughs side-by-side (x=5..24, x=24..43)
    for tx0 in (5, 24):
        tx1 = tx0 + 19
        # Rounded blue plastic belly (y=16..24)
        cv.outline_box(tx0, 16, tx1, 23, c("blue", 3), c("blue", 0), hi=c("blue", 4), sh=c("blue", 1))
        cv.hline(tx0 + 2, tx1 - 2, 23, c("blue", 0))
        # Moulded plastic barrel ribs
        cv.vline(tx0 + 6, 16, 23, c("blue", 2))
        cv.vline(tx0 + 12, 16, 23, c("blue", 2))
        # 3/4 Open trough rim filled with dark irrigated soil (y=11..17)
        cv.outline_box(tx0, 11, tx1, 17, c("soil", 2), c("blue", 0), hi=c("blue", 5))
        for sy in range(12, 16):
            for sx in range(tx0 + 2, tx1 - 2):
                cv.px(sx, sy, c("soil", 3 if (sx + sy) % 3 == 0 else 1))

    # Copper/orange drip-irrigation pipe spanning across soil beds
    cv.hline(6, 42, 13, c("orange", 4))
    for dx in range(9, 41, 6):
        cv.px(dx, 14, c("glass", 5))  # Water drop

    # Lush hardy mutated greens sprouting in clustered leaf pockets (y=4..15)
    tufts = [9, 15, 20, 28, 34, 39]
    for idx, cx in enumerate(tufts):
        cv.foliage_mound(cx, 10 - (idx % 2), 4, 4, ramp="foliage", seed=idx * 5 + 3)
        # Mutant glowing teal/amber seed pods on crowns
        cv.px(cx - 1, 7 - (idx % 2), c("teal" if idx % 2 == 0 else "yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 14. wl-f18-prop-solar-water-still (2x2 -> 32x32)
# ---------------------------------------------------------------------------

def make_solar_water_still() -> Canvas:
    cv = Canvas(2, 2)  # 32x32
    cv.drop_shadow(4, 25, 30, 30, c("asphalt", 0))
    cv.drop_shadow(6, 26, 28, 29, c("kuro", 0))

    # Wooden solar still basin box (x=3..22, y=7..27)
    # Front wooden elevation (y=17..27)
    cv.outline_box(3, 17, 22, 27, c("wood", 3), c("wood", 0), hi=c("cedar", 4), sh=c("wood", 1))
    cv.hline(4, 21, 21, c("wood", 1))  # Plank seam

    # Tilted 3/4 Glass / Clear Tarp Condenser Frame on top (x=3..22, y=6..18)
    # Back lip higher (y=6), front lip lower (y=17) for solar angle!
    cv.outline_box(3, 6, 22, 18, c("wood", 4), c("wood", 0), hi=c("cedar", 5))
    # Condenser glass/plastic pane interior (x=5..20, y=8..16)
    for y in range(8, 16):
        for x in range(5, 20):
            d = x + y
            if d in (16, 17, 23):
                col = c("glass", 6)  # Diagonal solar reflection streak
            elif (x * 5 + y * 3) % 7 == 0:
                col = c("coolwhite", 5)  # Condensed water droplets under tarp!
            elif y < 12:
                col = c("glass", 4)
            else:
                col = c("glass", 2)
            cv.px(x, y, col)
    # Small smooth stone weight in middle of tarp funneling condensate
    cv.outline_box(11, 11, 15, 14, c("stone", 4), c("stone", 1), hi=c("stone", 6))

    # Copper/rubber tube exiting right side into jerrycan (x=21..26, y=18..22)
    cv.hline(21, 26, 18, c("orange", 4))
    cv.vline(25, 18, 21, c("orange", 3))
    cv.px(25, 20, c("glass", 6))  # Dripping pure water drop!

    # Blue water collection jerrycan on right (x=22..29, y=19..28)
    cv.outline_box(22, 19, 29, 22, c("blue", 4), c("blue", 0), hi=c("blue", 5))
    cv.outline_box(22, 22, 29, 28, c("blue", 3), c("blue", 0), sh=c("blue", 1))
    cv.px(25, 24, c("blue", 5))
    return cv


# ---------------------------------------------------------------------------
# 15. wl-f18-prop-crow-nest-lookout (3x5 -> 48x80)
# ---------------------------------------------------------------------------

def make_crow_nest_lookout() -> Canvas:
    cv = Canvas(3, 5)  # 48x80
    cv.drop_shadow(11, 71, 39, 77, c("asphalt", 0))
    cv.drop_shadow(15, 72, 35, 76, c("kuro", 0))

    # Base rubble, sandbags & steel anchor collar (x=12..36, y=66..75)
    cv.outline_box(13, 68, 35, 75, c("stone", 3), c("stone", 0), hi=c("stone", 5))
    cv.outline_box(16, 65, 31, 70, c("straw", 3), c("straw", 0), hi=c("straw", 5))

    # Thick weathered wooden utility pole (x=20..27, y=18..73)
    for y in range(18, 73):
        cv.px(20, y, c("darkwood", 0))
        cv.px(21, y, c("wood", 4 if y % 5 != 0 else 3))
        cv.px(22, y, c("wood", 3))
        cv.px(23, y, c("darkwood", 4))
        cv.px(24, y, c("darkwood", 3))
        cv.px(25, y, c("darkwood", 2))
        cv.px(26, y, c("darkwood", 0))

    # Guy wires anchoring pole to base
    draw_line(cv, 20, 36, 12, 72, c("steel", 2))
    draw_line(cv, 27, 36, 36, 72, c("steel", 2))

    # Wooden climbing ladder up front-right of pole (x=26..31, y=31..73)
    cv.vline(26, 31, 73, c("cedar", 3))
    cv.vline(30, 31, 73, c("cedar", 4))
    cv.vline(31, 31, 73, c("wood", 0))
    for ry in range(34, 72, 5):
        cv.hline(26, 31, ry, c("cedar", 5))
        cv.hline(26, 31, ry + 1, c("wood", 1))

    # Diagonal timber knee-braces supporting platform (y=31..43)
    draw_line(cv, 20, 42, 10, 31, c("wood", 3))
    draw_line(cv, 20, 43, 11, 31, c("darkwood", 1))
    draw_line(cv, 26, 42, 37, 31, c("wood", 3))
    draw_line(cv, 26, 43, 36, 31, c("darkwood", 1))

    # Elevated Crow's-Nest Plank Platform (x=7..41, y=20..33)
    # 3/4 Wooden deck top plane (y=20..28)
    cv.outline_box(7, 20, 41, 28, c("wood", 4), c("wood", 0), hi=c("cedar", 5))
    for px in range(11, 39, 5):
        cv.vline(px, 21, 27, c("wood", 2))
    # Front parapet wall: stacked old rubber tires + rusted corrugated iron (y=25..33)
    cv.outline_box(7, 26, 25, 33, c("brick", 3), c("kuro", 0), hi=c("brick", 5), sh=c("steel", 1))
    for cx in range(9, 24, 3):
        cv.vline(cx, 27, 32, c("steel", 3))
    # Stacked rubber tires on right side of parapet (x=25..41, y=24..33)
    for ty in (24, 28):
        cv.outline_box(25, ty, 33, ty + 4, c("kuro", 2), c("kuro", 0), hi=c("kuro", 4))
        cv.outline_box(33, ty + 1, 41, ty + 5, c("kuro", 2), c("kuro", 0), hi=c("kuro", 4))

    # Sniper rifle barrel / spyglass resting on parapet right!
    cv.hline(36, 45, 22, c("steel", 5))
    cv.hline(36, 45, 23, c("kuro", 0))
    cv.rect(38, 20, 41, 22, c("glass", 5))  # Scope lens

    # Corner canopy poles + Patched Canvas Sun-Shade Roof at top (x=6..42, y=4..16)
    for cx in (9, 38):
        cv.vline(cx, 12, 26, c("wood", 3))
        cv.vline(cx + 1, 12, 26, c("wood", 0))
    # 3/4 Slanted canvas tarp canopy (top plane y=4..13 + tattered valance y=13..16)
    cv.outline_box(6, 4, 42, 14, c("straw", 4), c("straw", 0), hi=c("straw", 5), sh=c("straw", 2))
    # Sewn orange/rust patch on tarp
    cv.outline_box(24, 6, 35, 11, c("orange", 3), c("brick", 1), hi=c("orange", 4))
    # Tattered front fringe
    for fx in range(7, 41, 2):
        cv.px(fx, 14, c("straw", 2))
        if fx % 4 == 1:
            cv.px(fx, 15, c("straw", 0))
    return cv


# ---------------------------------------------------------------------------
# 16. wl-f18-prop-raider-skull-totem (2x3 -> 32x48)
# ---------------------------------------------------------------------------

def make_raider_skull_totem() -> Canvas:
    cv = Canvas(2, 3)  # 32x48
    ground_shadow_ellipse(cv, 16, 43, 11, 3.0)

    # Base cairn of rubble stones & old tire (x=6..26, y=35..44)
    cv.outline_box(7, 38, 25, 44, c("kuro", 2), c("kuro", 0), hi=c("kuro", 4))  # Half-buried tire
    for sx, sy in ((9, 36), (16, 35), (19, 37)):
        cv.outline_box(sx, sy, sx + 6, sy + 4, c("stone", 4), c("stone", 0), hi=c("stone", 5))

    # Central rusted rebar post & diagonal spikes (x=14..18, y=8..40)
    cv.vline(15, 8, 40, c("brick", 4))
    cv.vline(16, 8, 40, c("brick", 2))
    cv.vline(17, 8, 40, c("kuro", 0))
    draw_line(cv, 6, 19, 25, 15, c("brick", 3))
    draw_line(cv, 7, 15, 24, 20, c("steel", 3))

    # Hanging steel chains on left & right (y=19..35)
    for cx in (7, 24):
        for cy in range(19, 34):
            cv.px(cx + (cy % 2), cy, c("steel", 5 if cy % 2 == 0 else 2))

    # Octagonal Rusted Red STOP-Sign Shield bolted mid-pole (x=9..23, y=20..33)
    for y in range(20, 33):
        cut = max(0, 3 - min(y - 20, 32 - y))
        x0, x1 = 9 + cut, 23 - cut
        for x in range(x0, x1):
            if x in (x0, x1 - 1) or y in (20, 32):
                col = c("red", 0)
            elif x in (x0 + 1, x1 - 2) or y in (21, 31):
                col = c("white", 5)  # White border trim
            else:
                col = c("red", 3 if x + y < 46 else 2)
            cv.px(x, y, col)
    # Faded white 'STOP' pixel strokes + rust blotch
    for lx in (12, 15, 17, 19):
        cv.vline(lx, 25, 28, c("white", 5))
    rust_speckle(cv, 10, 21, 22, 32, seed=41, density=8)

    # Large Bleached Horned Beast Skull at top (x=4..28, y=3..19)
    # Sweeping curved horns left & right
    for dx in range(1, 9):
        hy = 10 - (dx * dx) // 10
        # Left horn
        cv.px(11 - dx, hy, c("cream", 5))
        cv.px(11 - dx, hy + 1, c("cream", 2))
        cv.px(11 - dx, hy - 1, c("cream", 0))
        # Right horn
        cv.px(20 + dx, hy, c("cream", 4))
        cv.px(20 + dx, hy + 1, c("cream", 1))
        cv.px(20 + dx, hy - 1, c("cream", 0))

    # Cranium & elongated snout (x=11..21, y=6..19)
    cv.outline_box(11, 6, 21, 14, c("cream", 5), c("cream", 0), hi=c("cream", 6))
    cv.outline_box(13, 13, 19, 19, c("cream", 4), c("cream", 0), sh=c("cream", 2))
    # Dark eye sockets & nasal cavity
    cv.rect(12, 10, 14, 12, c("ink", 0))
    cv.rect(18, 10, 20, 12, c("ink", 0))
    cv.vline(15, 15, 18, c("ink", 0))
    cv.vline(16, 15, 18, c("ink", 0))
    return cv


# ---------------------------------------------------------------------------
# 17. wl-f18-prop-geiger-siren-post (1x3 -> 16x48)
# ---------------------------------------------------------------------------

def make_geiger_siren_post() -> Canvas:
    cv = Canvas(1, 3)  # 16x48
    cv.drop_shadow(3, 42, 15, 46, c("kuro", 0))

    # Bolted 3/4 concrete & steel base plinth (x=3..13, y=38..45)
    cv.outline_box(3, 38, 13, 41, c("concrete", 4), c("concrete", 0), hi=c("concrete", 5))
    cv.outline_box(3, 41, 13, 45, c("concrete", 2), c("concrete", 0))

    # Yellow & dark-steel hazard-striped post (x=6..10, y=10..39)
    for y in range(10, 39):
        stripe_yellow = (y // 3) % 2 == 0
        cv.px(6, y, c("kuro", 0))
        cv.px(7, y, c("yellow", 5) if stripe_yellow else c("kuro", 2))
        cv.px(8, y, c("yellow", 3) if stripe_yellow else c("kuro", 1))
        cv.px(9, y, c("kuro", 0))

    # Geiger Counter Dial & Control Box mid-post (x=2..14, y=21..33)
    # 3/4 Top hood of meter box (y=21..24) + front face (y=24..33)
    cv.outline_box(2, 21, 14, 24, c("steel", 4), c("kuro", 0), hi=c("steel", 6))
    cv.outline_box(2, 24, 14, 33, c("steel", 2), c("kuro", 0))
    # Bright circular Geiger meter face + red needle
    cv.rect(4, 25, 12, 30, c("cream", 6))
    cv.px(8, 28, c("kuro", 0))
    cv.px(9, 27, c("red", 4))
    cv.px(10, 26, c("red", 3))
    # Status LEDs below dial
    cv.px(5, 31, c("foliage", 5))
    cv.px(10, 31, c("red", 5))

    # Dual Red Horn Sirens at top (left horn x=1..7, right horn x=9..15, y=5..13)
    # Left horn flaring left
    for dx in range(6):
        spread = 1 + dx // 2
        x = 6 - dx
        for y in range(9 - spread, 10 + spread):
            col = c("red", 5 if y == 9 - spread else (2 if y == 9 + spread else 3))
            cv.px(x, y, col)
    cv.vline(1, 7, 12, c("red", 0))
    cv.vline(2, 8, 11, c("kuro", 0))  # Acoustic mouth

    # Right horn flaring right
    for dx in range(6):
        spread = 1 + dx // 2
        x = 9 + dx
        for y in range(9 - spread, 10 + spread):
            col = c("red", 4 if y == 9 - spread else (1 if y == 9 + spread else 3))
            cv.px(x, y, col)
    cv.vline(14, 7, 12, c("red", 0))
    cv.vline(13, 8, 11, c("kuro", 0))

    # Top flashing orange beacon dome (x=6..10, y=2..6)
    cv.outline_box(6, 2, 10, 6, c("orange", 4), c("orange", 0), hi=c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 18. wl-f18-prop-jerrycan-fuel-pallet (2x2 -> 32x32)
# ---------------------------------------------------------------------------

def draw_jerrycan(cv: Canvas, x0: int, y0: int, ramp: str = "red") -> None:
    """8x13 stamped steel jerrycan with 3/4 top carry handle, spout, and X-rib side."""
    # 3/4 Top shoulder & triple-bar carry handle (y0..y0+4)
    cv.outline_box(x0, y0 + 1, x0 + 8, y0 + 5, c(ramp, 4), c(ramp, 0), hi=c(ramp, 5))
    cv.hline(x0 + 2, x0 + 6, y0, c(ramp, 3))
    cv.px(x0 + 1, y0 + 2, c("yellow", 4))  # Brass screw spout cap
    # Vertical body with stamped X-embossed side panel (y0+5..y0+13)
    cv.outline_box(x0, y0 + 5, x0 + 8, y0 + 13, c(ramp, 3), c(ramp, 0), sh=c(ramp, 1))
    draw_line(cv, x0 + 2, y0 + 6, x0 + 5, y0 + 11, c(ramp, 4))
    draw_line(cv, x0 + 5, y0 + 6, x0 + 2, y0 + 11, c(ramp, 2))


def make_jerrycan_fuel_pallet() -> Canvas:
    cv = Canvas(2, 2)  # 32x32
    cv.drop_shadow(3, 25, 30, 30, c("asphalt", 0))
    cv.drop_shadow(5, 26, 28, 29, c("kuro", 0))

    # Slatted 3/4 wooden shipping pallet (x=2..30, y=18..28)
    cv.outline_box(2, 18, 30, 24, c("cedar", 4), c("wood", 0), hi=c("cedar", 5))
    for sy in (20, 22):
        cv.hline(3, 29, sy, c("wood", 2))
    # Front pallet fork-pocket stringer blocks (y=24..28)
    cv.outline_box(2, 24, 30, 28, c("wood", 2), c("wood", 0))
    cv.rect(6, 25, 13, 27, c("kuro", 0))
    cv.rect(19, 25, 26, 27, c("kuro", 0))

    # Back row of 3 jerrycans (y=4..17)
    draw_jerrycan(cv, 4, 4, ramp="moss")
    draw_jerrycan(cv, 12, 3, ramp="red")
    draw_jerrycan(cv, 20, 4, ramp="moss")

    # Front row of 3 jerrycans (y=9..22)
    draw_jerrycan(cv, 3, 9, ramp="red")
    draw_jerrycan(cv, 11, 9, ramp="moss")
    draw_jerrycan(cv, 19, 9, ramp="red")

    # Orange cargo ratchet strap cinching the whole bundle + steel buckle
    cv.hline(3, 27, 15, c("orange", 4))
    cv.hline(3, 27, 16, c("orange", 2))
    cv.rect(14, 14, 17, 17, c("steel", 5))
    return cv


# ---------------------------------------------------------------------------
# 19. wl-f18-prop-dead-joshua-tree (3x3 -> 48x48)
# ---------------------------------------------------------------------------

def draw_thick_branch(cv: Canvas, pts: list[tuple[int, int]], w: int) -> None:
    """Gnarled sun-bleached desert wood limb with fibrous bark & top-left highlight."""
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            cx = int(round(x0 + (x1 - x0) * s / steps))
            cy = int(round(y0 + (y1 - y0) * s / steps))
            r = max(1, w // 2)
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if dx * dx + dy * dy > r * r + 1:
                        continue
                    px, py = cx + dx, cy + dy
                    if dx == -r or dy == -r and dx <= 0:
                        col = c("darkwood", 0)
                    elif dx == r or dy == r:
                        col = c("darkwood", 0)
                    elif dx + dy < 0:
                        col = c("cream", 3) if (px + py) % 3 == 0 else c("wood", 5)
                    elif (px + py * 2) % 4 == 0:
                        col = c("darkwood", 3)
                    else:
                        col = c("wood", 3)
                    cv.px(px, py, col)


def draw_spiky_yucca_tuft(cv: Canvas, cx: int, cy: int) -> None:
    """Bristling dead desert Joshua/yucca needle rosette (no smooth balls!)."""
    rays = [
        (-5, -2), (-4, -4), (-2, -5), (0, -6), (2, -5), (4, -4), (5, -2),
        (-5, 0), (5, 0), (-4, 2), (-2, 3), (0, 3), (2, 3), (4, 2),
    ]
    for idx, (rx, ry) in enumerate(rays):
        col = c("straw", 4 if ry < 0 else 2) if idx % 2 == 0 else c("moss", 2 if ry < 0 else 1)
        draw_line(cv, cx, cy, cx + rx, cy + ry, col)
        cv.px(cx + rx, cy + ry, c("straw", 0 if ry > 0 else 5))
    cv.ellipse_fill(cx, cy, 2, 2, c("wood", 2))
    cv.px(cx - 1, cy - 1, c("straw", 4))


def make_dead_joshua_tree() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    ground_shadow_ellipse(cv, 25, 42, 16, 3.5)

    # Desert boulders & bleached roots at base (x=10..38, y=35..44)
    cv.outline_box(11, 37, 21, 43, c("stone", 3), c("stone", 0), hi=c("stone", 5))
    cv.outline_box(27, 38, 37, 44, c("earth", 2), c("soil", 0), hi=c("earth", 4))
    # Bleached root claws gripping ground
    draw_thick_branch(cv, [(23, 36), (17, 41), (13, 42)], 3)
    draw_thick_branch(cv, [(25, 36), (31, 41), (35, 42)], 3)
    draw_thick_branch(cv, [(24, 37), (24, 43)], 3)

    # Crooked main trunk + 4 twisted limbs
    draw_thick_branch(cv, [(24, 38), (23, 30), (25, 22)], 6)
    # Left lower crooked arm
    draw_thick_branch(cv, [(23, 29), (15, 26), (10, 20), (9, 14)], 4)
    # Upper-left fork
    draw_thick_branch(cv, [(24, 23), (19, 16), (17, 9)], 4)
    # Upper-right tall fork
    draw_thick_branch(cv, [(25, 22), (30, 15), (29, 8)], 4)
    # Far-right crooked elbow branch
    draw_thick_branch(cv, [(28, 18), (36, 19), (39, 13)], 3)

    # Spiky dried yucca rosettes at limb tips + hanging dead shag skirt
    for tx, ty in ((9, 13), (17, 8), (29, 7), (39, 12)):
        draw_spiky_yucca_tuft(cv, tx, ty)
    return cv


# ---------------------------------------------------------------------------
# Manifest & Publish
# ---------------------------------------------------------------------------

def build_all() -> list[dict]:
    return [
        {
            "id": "wl-f18-veh-war-rig-tractor",
            "name": "가시철판 전투 트랙터 트럭",
            "type": "vehicle",
            "w": 6,
            "h": 3,
            "tags": ["wasteland", "vehicle", "truck", "armored", "raider"],
            "description": "가시 배토판과 용접 창살·이중 배기통을 장착한 황무지 전투 세미 트랙터 트럭.",
            "canvas": make_war_rig_tractor(),
        },
        {
            "id": "wl-f18-veh-schoolbus-shelter",
            "name": "방벽 개조 폐스쿨버스",
            "type": "vehicle",
            "w": 6,
            "h": 3,
            "tags": ["wasteland", "vehicle", "bus", "barricade", "shelter"],
            "description": "창문을 철판으로 덧대고 지붕에 나무 망루 판자를 얹은 녹슨 노란 스쿨버스.",
            "canvas": make_schoolbus_shelter(),
        },
        {
            "id": "wl-f18-veh-scrap-chopper",
            "name": "황무지 개조 오토바이",
            "type": "vehicle",
            "w": 3,
            "h": 2,
            "tags": ["wasteland", "vehicle", "bike", "chopper", "salvage"],
            "description": "붉은 연료탱크와 가죽 안장가방을 단 거친 사막 개조 초퍼 오토바이.",
            "canvas": make_scrap_chopper(),
        },
        {
            "id": "wl-f18-veh-water-tanker-trailer",
            "name": "식수 수송 녹슨 탱크로리",
            "type": "vehicle",
            "w": 5,
            "h": 3,
            "tags": ["wasteland", "vehicle", "trailer", "water", "tanker"],
            "description": "푸른 식수 띠와 보수 철판, 밸브 휠과 호스가 달린 원통형 식수 탱크 트레일러.",
            "canvas": make_water_tanker_trailer(),
        },
        {
            "id": "wl-f18-veh-burned-sedan-hulk",
            "name": "불탄 폐승용차 잔해",
            "type": "prop",
            "w": 4,
            "h": 2,
            "tags": ["wasteland", "wreck", "car", "ruins", "salvage"],
            "description": "보닛이 열린 채 시멘트 블록 위에 얹힌 그을리고 녹슨 폐승용차 차체.",
            "canvas": make_burned_sedan_hulk(),
        },
        {
            "id": "wl-f18-str-wind-turbine-scrap",
            "name": "고철 풍력 발전기 타워",
            "type": "structure",
            "w": 3,
            "h": 5,
            "tags": ["wasteland", "structure", "power", "turbine", "scrap"],
            "description": "기운 함석 날개 로터와 하단 배터리함을 갖춘 격자 철골 풍력 발전 타워.",
            "canvas": make_wind_turbine_scrap(),
        },
        {
            "id": "wl-f18-prop-radstag-spit-fire",
            "name": "모닥불 바비큐 회전 구이대",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": ["wasteland", "camp", "firepit", "cooking", "prop"],
            "description": "이글거리는 반절 드럼통 화덕 위에 설치된 고기 회전 꼬치와 양철 냄비.",
            "canvas": make_radstag_spit_fire(),
        },
        {
            "id": "wl-f18-prop-salvage-gantry-crane",
            "name": "엔진 인양 고철 갠트리 크레인",
            "type": "structure",
            "w": 4,
            "h": 4,
            "tags": ["wasteland", "structure", "crane", "workshop", "engine"],
            "description": "쇠사슬로 V8 엔진 블록을 매단 노란 녹슨 A프레임 강철 호이스트 크레인.",
            "canvas": make_salvage_gantry_crane(),
        },
        {
            "id": "wl-f18-prop-emp-coil-pylon",
            "name": "방어용 아크 방전 코일탑",
            "type": "prop",
            "w": 2,
            "h": 4,
            "tags": ["wasteland", "defense", "coil", "electric", "pylon"],
            "description": "구리 권선과 청록색 스파크 링이 번쩍이는 방어용 고전압 아크 코일 타워.",
            "canvas": make_emp_coil_pylon(),
        },
        {
            "id": "wl-f18-prop-scrap-baler-press",
            "name": "고철 압축 프레스기",
            "type": "prop",
            "w": 3,
            "h": 3,
            "tags": ["wasteland", "industrial", "press", "salvage", "machinery"],
            "description": "압축된 고철 큐브가 물려 있는 묵직한 녹색 유압 고철 압축 프레스기.",
            "canvas": make_scrap_baler_press(),
        },
        {
            "id": "wl-f18-prop-toxic-drum-spill",
            "name": "방사능 드럼통 유출 지점",
            "type": "container",
            "w": 3,
            "h": 2,
            "tags": ["wasteland", "hazard", "toxic", "barrel", "radiation"],
            "description": "쓰러진 노란 방사능 표지 드럼통에서 형광 녹색 폐액이 흘러나온 지점.",
            "canvas": make_toxic_drum_spill(),
        },
        {
            "id": "wl-f18-prop-cart-barricade",
            "name": "쇼핑카트·철조망 바리케이드",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": ["wasteland", "barricade", "defense", "scrap", "wire"],
            "description": "쇼핑카트와 목재 팔레트를 맞물리고 가시철조망을 감은 임시 방벽.",
            "canvas": make_cart_barricade(),
        },
        {
            "id": "wl-f18-prop-hydro-planter-trough",
            "name": "드럼통 반절 작물 재배통",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": ["wasteland", "farming", "planter", "crops", "settlement"],
            "description": "반으로 자른 파란 플라스틱 드럼통 흙받침에서 억센 변이 채소가 자라는 재배통.",
            "canvas": make_hydro_planter_trough(),
        },
        {
            "id": "wl-f18-prop-solar-water-still",
            "name": "비닐 증류 식수 채집기",
            "type": "prop",
            "w": 2,
            "h": 2,
            "tags": ["wasteland", "survival", "water", "solar", "settlement"],
            "description": "기울어진 응결 유리·비닐 프레임에서 제리캔으로 증류수를 모으는 채집기.",
            "canvas": make_solar_water_still(),
        },
        {
            "id": "wl-f18-prop-crow-nest-lookout",
            "name": "전봇대 저격 초소 플랫폼",
            "type": "structure",
            "w": 3,
            "h": 5,
            "tags": ["wasteland", "lookout", "sniper", "tower", "defense"],
            "description": "목재 전봇대 상단에 타이어 방벽과 천막 그늘을 얹은 저격 감시 초소.",
            "canvas": make_crow_nest_lookout(),
        },
        {
            "id": "wl-f18-prop-raider-skull-totem",
            "name": "약탈자 해골 경고 말뚝",
            "type": "prop",
            "w": 2,
            "h": 3,
            "tags": ["wasteland", "raider", "totem", "skull", "warning"],
            "description": "뿔 달린 짐승 해골과 정지 표지판 방패, 쇠사슬을 매단 녹슨 철근 경고 말뚝.",
            "canvas": make_raider_skull_totem(),
        },
        {
            "id": "wl-f18-prop-geiger-siren-post",
            "name": "방사능 경보 사이렌 기둥",
            "type": "prop",
            "w": 1,
            "h": 3,
            "tags": ["wasteland", "siren", "radiation", "alarm", "post"],
            "description": "줄무늬 기둥에 계측기 함과 양방향 적색 나팔 사이렌이 달린 방사능 경보주.",
            "canvas": make_geiger_siren_post(),
        },
        {
            "id": "wl-f18-prop-jerrycan-fuel-pallet",
            "name": "연료 제리캔 팔레트 더미",
            "type": "container",
            "w": 2,
            "h": 2,
            "tags": ["wasteland", "fuel", "jerrycan", "container", "supply"],
            "description": "목재 팔레트 위에 적색·국방색 강철 연료 제리캔을 끈으로 묶어 쌓은 더미.",
            "canvas": make_jerrycan_fuel_pallet(),
        },
        {
            "id": "wl-f18-prop-dead-joshua-tree",
            "name": "말라비틀어진 사막 고목",
            "type": "organic",
            "w": 3,
            "h": 3,
            "tags": ["wasteland", "desert", "tree", "deadwood", "organic"],
            "description": "바위 뿌리 위로 하얗게 바랜 줄기와 가시 잎뭉치가 뒤틀린 사막 조슈아 고목.",
            "canvas": make_dead_joshua_tree(),
        },
    ]


if __name__ == "__main__":
    verify_and_publish("a05", "wasteland-ruins", build_all())
