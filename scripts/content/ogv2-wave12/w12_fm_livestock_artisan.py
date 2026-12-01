#!/usr/bin/env python3
"""Wave 1+2 Worker W12 — Farm Valley (`farm-valley`) Livestock Yard, Tractor & Artisan Goods.

Authors 12 16px-grid 3/4 top-down RPG objects locked strictly to `fable-city.json`:
  1. fm-veh-farm-tractor        (vehicle, 4x2, urbanClass="car-side")
  2. fm-veh-harvest-pickup      (vehicle, 5x2, urbanClass="truck-side")
  3. fm-prop-hay-bale-stack     (prop, 3x2)
  4. fm-prop-stone-roof-well    (structure, 3x3)
  5. fm-prop-water-windmill-trough (structure, 3x4)
  6. fm-prop-produce-stand      (prop, 4x3)
  7. fm-prop-firewood-shed      (structure, 3x2)
  8. fm-prop-milk-churn-cart    (prop, 3x2)
  9. fm-prop-sheep-wool-loom    (low_furniture, 3x2)
 10. fm-prop-preserve-jars-rack (tall_furniture, 3x3)
 11. fm-prop-doghouse-bowl      (prop, 2x2)
 12. fm-fence-wood-v            (structure, 1x4)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import Canvas, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Shared micro-helpers
# ---------------------------------------------------------------------------

def draw_wheel_tire(
    cv: Canvas,
    cx: int,
    cy: int,
    r: int,
    hub_ramp: str = "red",
    lugged: bool = False,
) -> None:
    """Draw a chunky 3/4 side wheel with rubber tread, hubcap, and axle bolt."""
    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            if d <= r + 0.35:
                ang = math.atan2(dy, dx)
                if d >= r - 1.3:
                    # Outer rubber tire + optional tractor lugs
                    lug = int((ang + math.pi) / (math.pi / 6)) % 2 == 0
                    if lugged and d >= r - 0.5 and not lug:
                        continue
                    shade = 0 if dy > 1 else (2 if (dy < -1 and dx < 1) else 1)
                    if lugged and lug and d >= r - 0.9:
                        shade = min(3, shade + 1)
                    cv.px(x, y, c("kuro", shade))
                elif d >= r * 0.56:
                    cv.px(x, y, c("kuro", 2 if dy < 0 else 0))
                elif d >= r * 0.24:
                    hi = 4 if (dx <= 0 and dy <= 0) else (2 if dy > 1 else 3)
                    cv.px(x, y, c(hub_ramp, hi))
                else:
                    cv.px(x, y, c("steel", 5 if dx <= 0 else 2))


def draw_pumpkin(cv: Canvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Draw a plump ribbed harvest pumpkin with green stem."""
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            nx = (x - cx) / max(1.0, rx)
            ny = (y - cy) / max(1.0, ry)
            if nx * nx + ny * ny <= 1.05:
                rib = abs(x - cx) % 2 == 0
                if ny < -0.45:
                    idx = 4 if rib else 3
                elif ny > 0.55 or nx > 0.75:
                    idx = 1
                else:
                    idx = 3 if rib else 2
                if nx < -0.25 and ny < -0.2:
                    idx = min(5, idx + 1)
                cv.px(x, y, c("orange", idx))
    # Stem
    cv.px(cx, cy - ry, c("foliage", 2))
    cv.px(cx, cy - ry - 1, c("foliage", 4))
    cv.px(cx + 1, cy - ry - 1, c("foliage", 2))


def draw_apple_cluster(cv: Canvas, x0: int, y0: int, w: int, h: int) -> None:
    """Fill a crate top with small 3x3 glossy red & green apples."""
    spots = [
        (x0 + 2, y0 + 2, "red"),
        (x0 + 5, y0 + 1, "red"),
        (x0 + 8, y0 + 2, "foliage"),
        (x0 + 3, y0 + 4, "red"),
        (x0 + 6, y0 + 4, "red"),
        (x0 + 9, y0 + 4, "red"),
    ]
    for ax, ay, rp in spots:
        if ax + 2 <= x0 + w and ay + 2 <= y0 + h + 2:
            cv.rect(ax, ay, ax + 3, ay + 3, c(rp, 3))
            cv.px(ax, ay, c(rp, 5))
            cv.px(ax + 2, ay + 2, c(rp, 1))
            cv.px(ax + 1, ay - 1, c("foliage", 4))


# ---------------------------------------------------------------------------
# 1. fm-veh-farm-tractor (4x2 = 64x32, urbanClass="car-side")
# ---------------------------------------------------------------------------

def make_farm_tractor() -> Canvas:
    cv = Canvas(4, 2)  # 64x32

    # Solid 3/4 ground contact shadow
    cv.ellipse_fill(32, 28, 27, 3.2, c("asphalt", 0))
    cv.rect(8, 27, 57, 30, c("asphalt", 0))

    # Far-side wheels peeking slightly behind axle (3/4 depth cue)
    cv.ellipse_fill(20, 19, 6, 6, c("kuro", 0))
    cv.ellipse_fill(50, 22, 4.5, 4.5, c("kuro", 0))

    # Rear hitch & heavy cast-iron chassis / engine block (x=14..55, y=17..24)
    cv.rect(4, 20, 9, 23, c("steel", 2))  # rear 3-point tow hitch
    cv.px(5, 19, c("steel", 4))
    cv.px(4, 21, c("steel", 0))
    cv.rect(24, 17, 54, 24, c("steel", 1))
    cv.rect(27, 18, 46, 23, c("steel", 2))
    # Engine cylinder ribs & oil pan
    for gx in range(29, 44, 3):
        cv.vline(gx, 18, 22, c("steel", 3))
        cv.vline(gx + 1, 18, 22, c("kuro", 1))
    # Step ladder below cab
    cv.rect(26, 22, 32, 26, c("steel", 1))
    cv.hline(27, 31, 23, c("steel", 4))
    cv.hline(27, 31, 25, c("steel", 3))

    # Open Cab / ROPS canopy frame (x=7..28, y=2..18)
    # Rear & front cab steel pillars
    cv.vline(9, 5, 16, c("kuro", 1))
    cv.vline(10, 5, 16, c("steel", 3))
    cv.vline(25, 5, 14, c("kuro", 1))
    cv.vline(26, 5, 14, c("glass", 4))  # front windshield frame/glint
    # Glass windshield pane with crisp sky reflection
    for y in range(6, 13):
        cv.px(25, y, c("glass", 3))
        cv.px(26, y, c("glass", 5 if y < 9 else 2))
    # Driver cushioned seat (red/brown leather) & steering wheel
    cv.rect(12, 10, 17, 16, c("red", 2))
    cv.hline(12, 16, 10, c("red", 4))
    cv.rect(13, 14, 19, 16, c("red", 3))
    # Steering column + angled wheel
    cv.px(22, 13, c("kuro", 1))
    cv.px(21, 12, c("kuro", 1))
    cv.hline(19, 23, 11, c("kuro", 2))
    cv.px(20, 10, c("kuro", 3))

    # Canopy roof in 3/4 top-down view (y=2..6, x=7..28)
    cv.rect(8, 2, 27, 5, c("green", 4))       # sunlit 3/4 roof top plane
    cv.hline(9, 26, 2, c("green", 5))         # top-left bright crown
    cv.hline(10, 25, 3, c("foliage", 5))      # warm sunlit rib
    cv.hline(7, 28, 5, c("green", 2))         # front roof fascia
    cv.hline(7, 28, 6, c("green", 0))         # roof shadow lip
    cv.vline(7, 3, 6, c("green", 1))
    cv.vline(27, 3, 6, c("green", 1))
    # Amber beacon lamp on cab roof
    cv.rect(16, 1, 19, 3, c("orange", 4))
    cv.px(17, 1, c("yellow", 5))

    # Long 3/4 Green Tractor Hood (x=26..56, y=9..19)
    # Top plane of hood (y=9..13) — unmistakable 3/4 top surface!
    cv.rect(26, 9, 54, 13, c("green", 4))
    cv.hline(27, 53, 9, c("green", 0))        # far back hood contour
    cv.hline(27, 53, 10, c("green", 5))       # sunlit hood crown
    cv.hline(27, 54, 11, c("foliage", 5))
    # Front-rounded nose top
    cv.rect(53, 10, 56, 13, c("green", 3))
    cv.px(55, 10, c("green", 0))
    # Hood side body (y=13..19) with classic yellow/red farm-tractor stripe
    cv.rect(26, 13, 56, 19, c("green", 3))
    cv.hline(26, 55, 14, c("yellow", 4))      # signature yellow tractor trim stripe
    cv.hline(26, 55, 15, c("red", 3))         # thin red accent stripe
    # Side engine louver vents
    for vx in range(30, 47, 3):
        cv.vline(vx, 16, 18, c("green", 1))
        cv.px(vx + 1, 16, c("green", 4))
    cv.hline(26, 56, 18, c("green", 1))

    # Front Radiator Grille & Twin Headlights (x=54..59, y=11..20)
    cv.rect(54, 12, 58, 19, c("steel", 1))
    for gy in range(13, 19, 2):
        cv.hline(55, 58, gy, c("steel", 4))
    cv.px(56, 12, c("red", 4))                # red tractor nose badge
    # Protruding twin round headlights
    cv.rect(57, 12, 60, 15, c("yellow", 5))
    cv.px(59, 13, c("white", 6))
    cv.px(57, 12, c("steel", 2))
    # Front heavy counterweight bumper
    cv.rect(55, 19, 60, 23, c("steel", 2))
    cv.hline(55, 60, 19, c("steel", 4))
    cv.hline(55, 60, 22, c("steel", 0))

    # Tall Vertical Exhaust Chimney Stack (x=37..41, y=1..13)
    cv.rect(38, 3, 40, 12, c("kuro", 1))
    cv.vline(38, 3, 12, c("steel", 4))        # metallic gleam on left edge
    cv.rect(37, 6, 41, 11, c("kuro", 2))      # perforated muffler heat-shield
    cv.vline(37, 6, 11, c("steel", 3))
    cv.px(39, 7, c("kuro", 0))
    cv.px(39, 9, c("kuro", 0))
    # Curved rain-cap / exhaust tip at top + tiny puff hint
    cv.hline(38, 42, 2, c("steel", 3))
    cv.hline(39, 42, 1, c("steel", 5))

    # Wide arched Rear Mudguard Fender over giant rear wheel (x=6..26, y=11..19)
    for x in range(6, 26):
        arch_y = int(12 + ((x - 16) ** 2) * 0.06)
        cv.rect(x, arch_y, x + 1, arch_y + 3, c("green", 3))
        cv.px(x, arch_y, c("green", 5 if x < 19 else 4))
        cv.px(x, arch_y - 1, c("green", 0))
    # Rear red taillight on fender
    cv.rect(6, 15, 8, 18, c("red", 4))
    cv.px(6, 15, c("orange", 4))

    # Giant Lugged Rear Wheel (cx=16, cy=21, r=8) + Chunky Front Wheel (cx=49, cy=23, r=6)
    draw_wheel_tire(cv, 16, 21, 8, hub_ramp="red", lugged=True)
    draw_wheel_tire(cv, 49, 23, 6, hub_ramp="red", lugged=True)

    return cv


# ---------------------------------------------------------------------------
# 2. fm-veh-harvest-pickup (5x2 = 80x32, urbanClass="truck-side")
#    Anchored to `mc-prop-kr-porter-blue-r.png` (80x32)
# ---------------------------------------------------------------------------

def make_harvest_pickup() -> Canvas:
    cv = Canvas(5, 2)  # 80x32

    # Ground contact shadow (x=5..77, y=27..31)
    cv.rect(6, 27, 77, 31, c("asphalt", 0))
    cv.hline(8, 76, 31, c("asphalt", 0))
    cv.px(5, 28, c("asphalt", 0))
    cv.px(77, 28, c("asphalt", 0))

    # Undercarriage chassis, differential, fuel tank & exhaust between wheels
    cv.rect(8, 22, 72, 26, c("kuro", 0))
    cv.rect(28, 23, 41, 26, c("steel", 2))
    cv.hline(29, 40, 23, c("steel", 4))
    cv.px(33, 25, c("kuro", 1))
    cv.rect(43, 23, 49, 26, c("kuro", 2))

    # --- Cargo Bed + Wooden Stake Rails + Harvest Crates (x=3..48) ---
    # Back-side wooden stake rail peeking in 3/4 depth (y=7..13)
    cv.hline(5, 47, 7, c("wood", 1))
    cv.hline(5, 47, 8, c("cedar", 3))

    # Crate 1 (left, x=6..18, y=7..16): slatted cedar crate overflowing with red apples
    cv.outline_box(6, 9, 18, 17, c("cedar", 3), c("wood", 1), hi=c("cedar", 5), sh=c("wood", 2))
    cv.hline(7, 17, 12, c("wood", 2))
    cv.hline(7, 17, 14, c("cedar", 4))
    draw_apple_cluster(cv, 6, 5, 12, 5)

    # Crate 2 (center, x=19..34, y=4..17): taller harvest crate piled with orange pumpkins
    cv.outline_box(19, 8, 34, 17, c("wood", 4), c("wood", 0), hi=c("cedar", 5), sh=c("wood", 2))
    cv.hline(20, 33, 11, c("wood", 2))
    cv.rect(24, 12, 29, 15, c("cream", 5))    # white farm shipping label
    cv.px(26, 13, c("orange", 3))
    draw_pumpkin(cv, 23, 6, 4, 3)
    draw_pumpkin(cv, 30, 6, 4, 3)
    draw_pumpkin(cv, 26, 4, 3, 2)

    # Crate 3 (right, x=34..47, y=5..17): burlap grain sack + green/gold squash crate + rope
    cv.outline_box(34, 8, 47, 17, c("cedar", 4), c("wood", 1), hi=c("cedar", 6), sh=c("wood", 2))
    # Plump golden grain sack + green watermelons/squash
    cv.ellipse_fill(38, 6, 4, 3.2, c("straw", 4))
    cv.ellipse_fill(37, 5, 2.5, 2, c("straw", 5))
    cv.hline(36, 41, 4, c("orange", 3))       # tied sack neck
    # Green striped squash / melon next to it
    cv.ellipse_fill(44, 7, 3, 2.5, c("foliage", 4))
    cv.px(43, 6, c("foliage", 6))
    cv.px(45, 7, c("foliage", 1))
    # Diagonal orange tie-down rope securing the crates
    for i in range(11):
        cv.px(16 + i, 16 - (i * 7) // 10, c("orange", 4))
        cv.px(27 + i, 9 + (i * 7) // 10, c("orange", 4))

    # Near-side wooden stake rails above pickup bed (y=12..16, x=4..47)
    cv.hline(4, 47, 13, c("cedar", 5))
    cv.hline(4, 47, 14, c("wood", 2))
    for sx in (5, 18, 33, 46):
        cv.vline(sx, 11, 17, c("wood", 1))
        cv.vline(sx + 1, 11, 17, c("cedar", 4))

    # Barn-Red Steel Pickup Bed Side Panel (x=3..48, y=16..24)
    cv.rect(3, 16, 48, 24, c("red", 3))
    cv.hline(3, 48, 16, c("cream", 5))        # crisp upper chrome/cream bed rail
    cv.hline(3, 48, 17, c("red", 4))
    cv.hline(4, 47, 19, c("red", 1))          # pressed horizontal bed rib
    cv.hline(4, 47, 20, c("red", 4))
    cv.hline(4, 47, 22, c("red", 1))
    cv.hline(3, 48, 23, c("red", 0))
    # Bed vertical latches
    for lx in (4, 18, 33, 46):
        cv.vline(lx, 17, 23, c("red", 1))
        cv.px(lx, 17, c("steel", 5))
    # Rear taillight & chrome rear bumper end (x=2..5)
    cv.rect(3, 20, 5, 24, c("orange", 4))
    cv.px(3, 22, c("red", 4))
    cv.rect(2, 23, 5, 25, c("steel", 4))

    # --- Ranch Pickup Cab & Rounded 3/4 Hood (x=48..77) ---
    # Cab roof 3/4 top plane (x=48..63, y=3..9)
    cv.hline(49, 62, 3, c("red", 0))
    cv.rect(48, 4, 63, 9, c("red", 4))
    cv.hline(49, 62, 4, c("red", 5))          # sunlit roof crown
    cv.hline(51, 60, 6, c("red", 3))          # pressed roof rib
    cv.hline(51, 60, 7, c("red", 5))
    cv.vline(48, 4, 24, c("red", 1))          # cab-to-bed seam

    # Sloped 3/4 Front Windshield (x=62..70, y=4..14)
    for dy in range(10):
        y = 4 + dy
        x_end = 63 + (dy * 7) // 9
        cv.hline(61, x_end, y, c("glass", 2))
        cv.px(x_end, y, c("kuro", 1))
        if 1 <= dy <= 7:
            cv.px(62 + dy // 2, y, c("glass", 5))
            cv.px(63 + dy // 2, y, c("glass", 6))

    # Side Door Window (x=50..61, y=9..16)
    cv.outline_box(50, 9, 61, 16, c("glass", 1), c("kuro", 1))
    # Crisp diagonal glass reflection matching porter gold standard
    for k in range(5):
        cv.px(52 + k, 14 - k, c("glass", 5))
        cv.px(53 + k, 14 - k, c("glass", 4))
        cv.px(56 + k // 2, 14 - k, c("glass", 3))
    # Side mirror
    cv.rect(60, 12, 63, 16, c("kuro", 1))
    cv.px(61, 13, c("steel", 4))

    # 3/4 Front Pickup Engine Hood + Fender Nose (x=63..76, y=13..24)
    # Sunlit hood top plane (y=13..16)
    cv.rect(63, 13, 75, 16, c("red", 4))
    cv.hline(64, 74, 13, c("red", 5))
    cv.px(75, 14, c("red", 3))
    cv.px(75, 13, c("red", 0))
    # Cab door & front fender lower body (x=48..76, y=16..25)
    cv.rect(48, 16, 76, 25, c("red", 3))
    cv.hline(49, 75, 16, c("cream", 5))       # classic two-tone cream beltline!
    cv.hline(49, 74, 17, c("red", 4))
    # Door seam & chrome door handle
    cv.vline(62, 16, 24, c("red", 1))
    cv.hline(51, 54, 18, c("kuro", 1))
    cv.px(52, 17, c("steel", 5))
    # Lower rocker shadow
    cv.hline(48, 76, 23, c("red", 1))
    cv.hline(48, 76, 24, c("red", 0))
    # Amber side indicator
    cv.hline(69, 72, 20, c("orange", 4))

    # Chrome Front Grille, Headlight & Bumper (x=73..78, y=15..25)
    cv.rect(74, 16, 77, 22, c("steel", 5))
    cv.px(75, 16, c("orange", 4))             # corner turn signal
    cv.rect(74, 17, 77, 21, c("white", 6))    # bright headlight lens
    cv.px(76, 19, c("glass", 5))
    cv.vline(77, 16, 24, c("kuro", 1))
    # Front chrome bumper
    cv.rect(73, 22, 78, 25, c("steel", 4))
    cv.hline(73, 78, 22, c("white", 6))
    cv.px(75, 23, c("yellow", 4))             # fog lamp

    # Wheel arches + Rear & Front Wheels (cx=19, cy=24 and cx=61, cy=24)
    cv.ellipse_fill(19, 24, 6.5, 6.5, c("kuro", 0))
    cv.ellipse_fill(61, 24, 6.5, 6.5, c("kuro", 0))
    draw_wheel_tire(cv, 19, 24, 5, hub_ramp="steel", lugged=False)
    draw_wheel_tire(cv, 61, 24, 5, hub_ramp="steel", lugged=False)

    return cv


# ---------------------------------------------------------------------------
# 3. fm-prop-hay-bale-stack (3x2 = 48x32)
# ---------------------------------------------------------------------------

def draw_hay_roll(cv: Canvas, cx: int, cy: int, length: int = 12, r: int = 7) -> None:
    """Draw a 3/4 cylindrical golden round hay bale: curved receding barrel + spiral front face."""
    # Receding barrel going up-left (-length in x, -3 in y for 3/4 top-down angle)
    for step in range(length, -1, -1):
        bx = cx - step
        by = cy - (step * 3) // max(1, length)
        is_twine = step in (3, length - 3)
        for dy in range(-r, r + 1):
            y = by + dy
            # Curve the left-most back cap elliptically so the cylinder end is smoothly rounded!
            cap_curve = int(round(math.sqrt(max(0.0, r * r - dy * dy)) * 0.45))
            x_left = bx - cap_curve if step == length else bx - 1
            for x in range(x_left, bx + 2):
                is_outline = (x == x_left and step == length) or abs(dy) == r
                if is_outline:
                    col = c("straw", 0 if dy >= 0 else 1)
                elif is_twine:
                    col = c("orange", 4 if dy < 0 else 2)
                else:
                    if dy < -r * 0.45:
                        col = c("straw", 5 if (x + dy) % 3 != 0 else 4)
                    elif dy < 0:
                        col = c("straw", 4 if (x * 3 + dy) % 4 != 0 else 3)
                    elif dy < r * 0.55:
                        col = c("straw", 3 if (x + dy) % 2 == 0 else 2)
                    else:
                        col = c("straw", 1)
                cv.px(x, y, col)

    # Circular spiral front face centered at (cx + 2, cy)
    fcx = cx + 2
    for dy in range(-r, r + 1):
        for dx in range(-r + 1, r):
            d = math.hypot(dx * 1.08, dy)
            if d <= r + 0.25:
                ang = math.atan2(dy, dx)
                if d >= r - 0.85:
                    col = c("straw", 0 if dy > 0 else 1)
                elif d < 1.5:
                    col = c("straw", 1)
                else:
                    # Spiral swirl pattern!
                    swirl = (d * 1.45 + (ang + math.pi) / (2 * math.pi) * 3.0) % 1.0
                    if swirl < 0.28:
                        col = c("straw", 2 if dy > 1 else 3)
                    elif dy < -2:
                        col = c("straw", 5)
                    elif dy < 2:
                        col = c("yellow", 4) if swirl > 0.72 else c("straw", 4)
                    else:
                        col = c("straw", 3)
                cv.px(fcx + dx, cy + dy, col)


def make_hay_bale_stack() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Ground contact shadow + scattered golden straw wisps
    cv.ellipse_fill(23, 27, 20, 4, c("asphalt", 0))
    for wx, wy in ((3, 27), (5, 29), (19, 30), (35, 29), (42, 28)):
        cv.hline(wx, wx + 3, wy, c("straw", 4))
        cv.px(wx + 1, wy - 1, c("straw", 2))

    # Bottom-left bale, bottom-right bale, and nestled top-center bale
    draw_hay_roll(cv, 15, 21, length=10, r=7)
    draw_hay_roll(cv, 32, 22, length=10, r=7)
    # Cast shadow of top bale onto lower bales
    cv.ellipse_fill(24, 17, 8, 2.5, c("straw", 1))
    draw_hay_roll(cv, 24, 11, length=10, r=7)

    # Leaning 4-tine Steel Pitchfork on the right (x=37..46, y=3..30)
    # Wooden shaft leaning from top-right (44, 4) down-left to fork collar (39, 20)
    for i in range(18):
        sx = 44 - (i * 5) // 17
        sy = 4 + i
        cv.px(sx, sy, c("cedar", 4))
        cv.px(sx + 1, sy, c("wood", 1))
    # Wooden D-grip handle at top (43..46, 2..5)
    cv.rect(43, 2, 47, 5, c("wood", 2))
    cv.px(44, 3, c("cedar", 5))
    cv.px(45, 3, c("cedar", 4))
    # Steel fork shoulder bar (x=36..43, y=20..22)
    cv.hline(36, 43, 20, c("steel", 5))
    cv.hline(36, 43, 21, c("steel", 1))
    # 4 gleaming curved steel tines going down into loose hay (y=21..29)
    for tx in (36, 38, 40, 42):
        for ty in range(21, 29):
            shift = -1 if ty >= 25 else 0
            cv.px(tx + shift, ty, c("steel", 5 if ty < 26 else 3))
            if ty == 28:
                cv.px(tx + shift, ty + 1, c("steel", 1))
    # Small loose hay tuft around pitchfork tines
    cv.ellipse_fill(39, 28, 4, 2, c("straw", 3))
    cv.hline(37, 42, 27, c("straw", 5))

    return cv


# ---------------------------------------------------------------------------
# 4. fm-prop-stone-roof-well (3x3 = 48x48)
# ---------------------------------------------------------------------------

def make_stone_roof_well() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Flagstone circular apron & ground shadow (y=36..46)
    cv.ellipse_fill(25, 41, 19, 5.5, c("asphalt", 0))
    cv.ellipse_fill(24, 40, 17, 5, c("flagstone", 2))
    cv.ellipse_fill(23, 39, 15, 4, c("flagstone", 3))

    # --- Cylindrical Fieldstone Well Curb (x=9..39, y=25..43) ---
    # Front stone cylinder body (y=29..42)
    for y in range(29, 43):
        half_w = 14 if y < 40 else (13 if y == 40 else 11)
        for x in range(24 - half_w, 24 + half_w):
            dx = x - 24
            if abs(dx) >= half_w - 1 or y == 42:
                cv.px(x, y, c("stone", 0))
                continue
            # Cobblestone masonry courses
            row = (y - 29) // 3
            off = 3 if row % 2 else 0
            mortar = ((y - 29) % 3 == 2) or ((x + off) % 6 == 0)
            if mortar:
                col = c("stone", 1) if y < 39 else c("moss", 2)
            else:
                light = 4 if dx < -3 else (3 if dx < 5 else 2)
                if (y - 29) % 3 == 0 and dx < 4:
                    light = min(5, light + 1)
                if y >= 39 and (x + y) % 5 == 0:
                    col = c("moss", 3)
                else:
                    col = c("stone", light)
            cv.px(x, y, col)

    # 3/4 Elliptical Stone Coping Rim + Deep Water Mouth (cx=24, cy=29, rx=14, ry=5)
    for y in range(24, 35):
        for x in range(9, 39):
            nx = (x - 24) / 14.5
            ny = (y - 29) / 5.2
            d2 = nx * nx + ny * ny
            if d2 <= 1.05:
                if d2 >= 0.82:
                    cv.px(x, y, c("stone", 0 if ny > 0.4 else 1))
                elif d2 >= 0.42:
                    # Wide sunlit stone rim top plane!
                    joint = int((math.atan2(ny, nx) + math.pi) * 5) % 2 == 0 and abs(d2 - 0.62) > 0.16
                    if joint:
                        cv.px(x, y, c("stone", 2))
                    else:
                        cv.px(x, y, c("stone", 6 if (ny < 0 and nx < 0.2) else (5 if ny < 0.3 else 4)))
                else:
                    # Deep cool well water with shimmering ripple
                    col = c("glass", 1 if ny < -0.1 else 2)
                    if (x in (20, 21, 26) and y == 29) or (x == 23 and y == 30):
                        col = c("glass", 5)
                    cv.px(x, y, col)

    # --- Timber Uprights, Windlass Roller, Rope, Crank & Wooden Bucket ---
    # Left & right sturdy timber posts (x=10..13 and x=35..38, y=13..30)
    for px0 in (10, 35):
        cv.rect(px0, 13, px0 + 3, 30, c("wood", 3))
        cv.vline(px0, 13, 30, c("wood", 0))
        cv.vline(px0 + 1, 13, 30, c("cedar", 4))
        cv.vline(px0 + 2, 13, 30, c("wood", 2))
    # Horizontal windlass axle + coiled sisal rope (y=20..23)
    cv.rect(13, 20, 35, 23, c("cedar", 3))
    cv.hline(13, 35, 20, c("cedar", 5))
    cv.hline(13, 35, 22, c("wood", 1))
    # Rope coil in middle (x=20..27, y=19..24)
    for rx in range(20, 27):
        cv.vline(rx, 19, 24, c("straw", 5 if rx % 2 == 0 else 3))
    # Iron hand crank on right side (x=38..42, y=20..26)
    cv.hline(38, 41, 21, c("steel", 4))
    cv.vline(40, 21, 26, c("steel", 3))
    cv.hline(40, 43, 25, c("wood", 4))

    # Hanging rope + oak bucket with iron hoops & water splash (x=21..27, y=23..31)
    cv.vline(23, 23, 26, c("straw", 4))
    cv.vline(24, 23, 26, c("straw", 2))
    cv.outline_box(21, 25, 27, 31, c("cedar", 4), c("wood", 0))
    cv.hline(22, 26, 26, c("glass", 5))       # fresh water brimming in bucket!
    cv.hline(21, 27, 27, c("steel", 3))       # upper iron hoop
    cv.hline(21, 27, 29, c("steel", 2))       # lower iron hoop

    # --- Rustic Wooden Shingle (너와) Pitched Roof in 3/4 View (x=4..44, y=2..17) ---
    # Dark under-eave shadow & gable truss
    cv.rect(7, 13, 41, 16, c("darkwood", 1))
    cv.hline(8, 40, 14, c("wood", 3))         # tie beam under roof
    # Sloped wooden slab roof (wider towards eaves y=3..15)
    for y in range(3, 15):
        spread = 14 + (y - 3) * 6 // 11       # 14 -> 20 half-width
        x0, x1 = 24 - spread, 24 + spread
        course = (y - 3) // 3
        off = 3 if course % 2 else 0
        for x in range(x0, x1):
            if x == x0 or x == x1 - 1 or y == 14:
                cv.px(x, y, c("wood", 0))
            elif (y - 3) % 3 == 2:
                # Overlapping rough-split wooden shingle shadow lip
                cv.px(x, y, c("wood", 1 if (x + off) % 5 != 0 else 2))
            elif (x + off) % 5 == 0:
                # Vertical gap between 너와 wooden bark slabs
                cv.px(x, y, c("wood", 2))
            else:
                slab_tone = 5 if y < 7 else (4 if y < 11 else 3)
                if (x // 5 + course) % 3 == 0:
                    cv.px(x, y, c("wood", max(2, slab_tone - 1)))
                else:
                    cv.px(x, y, c("cedar", slab_tone))

    # Heavy split-log ridge cap at very top (x=9..39, y=2..4)
    cv.hline(10, 38, 2, c("wood", 0))
    cv.hline(9, 39, 3, c("cedar", 6))
    cv.hline(9, 39, 4, c("cedar", 4))
    # Decorative ridge cross-pegs
    for kx in (12, 24, 35):
        cv.px(kx, 2, c("cedar", 5))
        cv.px(kx, 1, c("wood", 1))

    return cv


# ---------------------------------------------------------------------------
# 5. fm-prop-water-windmill-trough (3x4 = 48x64)
# ---------------------------------------------------------------------------

def make_water_windmill_trough() -> Canvas:
    cv = Canvas(3, 4)  # 48x64

    # Ground shadows under tower & long trough + wet stone splash pad
    cv.ellipse_fill(15, 56, 11, 3.5, c("asphalt", 0))
    cv.rect(15, 57, 46, 62, c("asphalt", 0))
    cv.ellipse_fill(26, 55, 8, 3, c("flagstone", 2))

    # --- Galvanized Steel A-Frame Lattice Tower (x=5..25, y=16..56) ---
    # Back-side lattice legs in darker steel for 3D depth
    for y in range(18, 54):
        t = (y - 18) / 36.0
        bx_l = int(13 - t * 5)
        bx_r = int(17 + t * 5)
        cv.px(bx_l, y, c("steel", 1))
        cv.px(bx_r, y, c("steel", 1))

    # Central vertical cast-iron standpipe (x=14..16, y=16..53)
    cv.vline(14, 16, 53, c("teal", 3))
    cv.vline(15, 16, 53, c("teal", 1))

    # Front 2 main tapered steel legs + horizontal & X-braces
    for y in range(16, 56):
        t = (y - 16) / 39.0
        lx = int(12 - t * 6.5)
        rx = int(18 + t * 6.5)
        # X-bracing every 10px tier
        tier_y = (y - 18) % 10
        span = max(1, rx - lx)
        x_diag1 = lx + (tier_y * span) // 10
        x_diag2 = rx - (tier_y * span) // 10
        if 20 <= y <= 50:
            cv.px(x_diag1, y, c("steel", 3))
            cv.px(x_diag2, y, c("steel", 2))
        if y in (26, 36, 46):
            cv.hline(lx, rx + 1, y, c("steel", 4))
            cv.hline(lx, rx + 1, y + 1, c("steel", 1))
        # Main angle-iron legs
        cv.px(lx, y, c("steel", 0))
        cv.px(lx + 1, y, c("steel", 5))
        cv.px(rx - 1, y, c("steel", 4))
        cv.px(rx, y, c("steel", 0))

    # Wooden maintenance platform midway up tower (x=8..23, y=34..37)
    cv.rect(8, 34, 23, 36, c("cedar", 4))
    cv.hline(8, 23, 34, c("cedar", 6))
    cv.hline(8, 23, 36, c("wood", 1))

    # Concrete corner footings
    cv.rect(4, 54, 8, 57, c("stone", 3))
    cv.hline(4, 8, 54, c("stone", 5))
    cv.rect(23, 54, 27, 57, c("stone", 3))

    # --- Tail Vane sticking right (x=23..37, y=9..15) ---
    cv.hline(23, 30, 11, c("steel", 4))
    cv.hline(23, 30, 12, c("steel", 1))
    cv.hline(25, 29, 13, c("steel", 2))
    cv.outline_box(29, 9, 38, 15, c("coolwhite", 4), c("steel", 1))
    # Classic red farm-windmill tail stripes!
    cv.vline(31, 10, 14, c("red", 4))
    cv.vline(32, 10, 14, c("red", 3))
    cv.vline(35, 10, 14, c("red", 4))

    # --- Multi-Blade Galvanized Rotor Wheel (cx=15, cy=13, r=11) ---
    rcx, rcy, rr = 15, 13, 11
    # Outer & inner circular collector rings
    for y in range(rcy - rr, rcy + rr + 1):
        for x in range(rcx - rr, rcx + rr + 1):
            dx, dy = x - rcx, y - rcy
            d = math.hypot(dx, dy)
            if rr - 1.2 <= d <= rr + 0.35:
                cv.px(x, y, c("steel", 1 if dy > 2 else 4))
            elif 4.3 <= d <= 5.2:
                cv.px(x, y, c("steel", 3))

    # 10 angled sheet-metal fan blades around the wheel
    for b in range(10):
        ang = b * (2 * math.pi / 10) + 0.22
        ca, sa = math.cos(ang), math.sin(ang)
        pa, qa = -sa, ca  # blade pitch width vector
        for r_step in range(3, 11):
            bx = rcx + ca * r_step
            by = rcy + sa * r_step
            cv.px(int(round(bx)), int(round(by)), c("coolwhite", 5 if by < rcy else 3))
            cv.px(int(round(bx + pa * 0.9)), int(round(by + qa * 0.9)), c("steel", 4 if by < rcy else 2))

    # Red nose cone hub
    cv.ellipse_fill(rcx, rcy, 2.5, 2.5, c("red", 3))
    cv.px(rcx - 1, rcy - 1, c("red", 5))
    cv.px(rcx, rcy, c("white", 5))

    # --- Long 3/4 Livestock Water Trough (x=15..45, y=45..60) ---
    # Heavy timber & galvanized iron rimmed trough
    # Outer frame
    cv.outline_box(15, 45, 45, 59, c("wood", 3), c("wood", 0))
    # 3/4 Top Rim + Shimmering Water Interior (y=45..53)
    cv.rect(16, 45, 44, 47, c("cedar", 5))    # sunlit back wood rim
    cv.rect(16, 52, 44, 54, c("cedar", 4))    # sunlit front wood lip!
    cv.vline(16, 45, 53, c("cedar", 4))
    cv.vline(43, 45, 53, c("cedar", 3))
    # Fresh blue water filling the 3/4 top basin (x=17..43, y=47..52)
    cv.rect(17, 47, 43, 52, c("glass", 3))
    cv.hline(17, 43, 47, c("glass", 2))       # inner rim shadow on water
    cv.hline(18, 42, 50, c("glass", 4))
    # Front vertical slatted wood & iron bands (y=54..58)
    cv.rect(16, 54, 44, 58, c("wood", 3))
    cv.hline(16, 44, 56, c("wood", 2))
    cv.hline(16, 44, 58, c("wood", 0))
    # Iron reinforcement straps + corner brackets + timber skids
    for ix in (16, 29, 43):
        cv.vline(ix, 45, 59, c("steel", 2))
        cv.px(ix, 46, c("steel", 5))
        cv.px(ix, 53, c("steel", 4))
    cv.rect(18, 59, 22, 61, c("darkwood", 2))
    cv.rect(38, 59, 42, 61, c("darkwood", 2))

    # --- Curved Pump Spout Pouring Sparkling Water into Trough! ---
    cv.hline(15, 24, 41, c("teal", 4))
    cv.hline(15, 24, 42, c("teal", 1))
    cv.rect(22, 41, 25, 44, c("steel", 4))
    # Falling water stream (x=23..24, y=44..50) + concentric splash ripples!
    cv.vline(23, 44, 50, c("glass", 6))
    cv.vline(24, 44, 50, c("white", 6))
    cv.hline(21, 27, 49, c("glass", 5))
    cv.hline(20, 28, 50, c("white", 6))
    cv.hline(22, 26, 51, c("glass", 5))
    cv.hline(32, 38, 49, c("glass", 5))       # secondary water shimmer

    return cv


# ---------------------------------------------------------------------------
# 6. fm-prop-produce-stand (4x3 = 64x48)
# ---------------------------------------------------------------------------

def make_produce_stand() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # Ground contact shadow
    cv.rect(6, 42, 60, 46, c("asphalt", 0))
    cv.ellipse_fill(57, 43, 5, 2.5, c("asphalt", 0))

    # --- Side Wooden Posts & Back Lattice (x=6..58, y=12..44) ---
    cv.rect(7, 15, 57, 34, c("darkwood", 1))  # recessed shaded interior
    for px0 in (6, 55):
        cv.rect(px0, 13, px0 + 3, 44, c("wood", 3))
        cv.vline(px0, 13, 44, c("wood", 0))
        cv.vline(px0 + 1, 13, 44, c("cedar", 4))

    # Hanging rustic wooden sign board under eaves (x=21..43, y=15..20)
    cv.outline_box(21, 15, 43, 20, c("wood", 2), c("wood", 0))
    # Crisp pixel-icon lettering / farm motif on sign ("FRESH" strokes)
    for sx in (24, 27, 30, 34, 37, 40):
        cv.hline(sx, sx + 2, 17, c("cream", 6))
        cv.px(sx, 18, c("cream", 4))
    cv.px(32, 17, c("red", 4))                # tiny apple emblem in center

    # --- Red & Cream Striped Sloped 3/4 Canvas Awning Roof (x=3..61, y=2..16) ---
    # Timber ridge beam at very top (y=2..4)
    cv.hline(5, 59, 2, c("wood", 0))
    cv.hline(5, 59, 3, c("cedar", 5))
    # Sloped striped awning top plane (y=4..13)
    for y in range(4, 13):
        spread = (y - 4) // 3                 # gently flares forward
        x0, x1 = 4 - spread // 2, 60 + spread // 2
        for x in range(x0, x1):
            if x == x0 or x == x1 - 1:
                cv.px(x, y, c("red", 0))
                continue
            stripe = ((x - 4) // 5) % 2
            if stripe == 0:
                col = c("red", 4 if y < 8 else (3 if y < 11 else 2))
                if y == 4:
                    col = c("red", 5)
            else:
                col = c("cream", 6 if y < 8 else (5 if y < 11 else 4))
            cv.px(x, y, col)

    # Scalloped front valance fringe (y=13..16)
    cv.hline(3, 61, 12, c("red", 1))
    for x in range(3, 61):
        stripe = ((x - 4) // 5) % 2
        in_Pos = (x - 4) % 5
        drop = 15 if in_Pos in (1, 2, 3) else 14
        for y in range(13, drop + 1):
            if y == drop:
                cv.px(x, y, c("red", 0) if stripe == 0 else c("cream", 2))
            else:
                cv.px(x, y, c("red", 3) if stripe == 0 else c("cream", 5))

    # --- Sloped 3/4 Produce Display Bins (x=6..58, y=20..34) ---
    cv.outline_box(6, 21, 58, 35, c("cedar", 3), c("wood", 0))
    # Compartment dividers
    for dx in (19, 32, 45):
        cv.vline(dx, 21, 34, c("wood", 1))
        cv.vline(dx + 1, 21, 34, c("cedar", 4))

    # Bin 1 (x=8..18, y=20..33): Striped Green Watermelons + Cut Red Half!
    for wx, wy in ((11, 24), (16, 25), (10, 29)):
        cv.ellipse_fill(wx, wy, 3.2, 2.8, c("foliage", 4))
        cv.px(wx - 1, wy - 1, c("foliage", 6))
        for sy in range(wy - 2, wy + 3):
            cv.px(wx, sy, c("foliage", 1))
            cv.px(wx + 2, sy, c("foliage", 1))
    # Cut ruby-red watermelon wedge at front-right of bin 1!
    cv.ellipse_fill(15, 30, 3.2, 2.5, c("foliage", 3))
    cv.ellipse_fill(15, 29, 2.6, 2.0, c("cream", 5))
    cv.ellipse_fill(15, 29, 2.0, 1.5, c("red", 4))
    cv.px(15, 29, c("kuro", 0))

    # Bin 2 (x=21..31, y=21..33): Bright Orange Harvest Pumpkins!
    draw_pumpkin(cv, 24, 25, 3, 2)
    draw_pumpkin(cv, 29, 25, 3, 2)
    draw_pumpkin(cv, 23, 30, 3, 2)
    draw_pumpkin(cv, 28, 30, 3, 2)

    # Bin 3 (x=34..44, y=21..33): Bundled Orange Carrots with Leafy Green Tops!
    cv.rect(34, 22, 44, 33, c("straw", 2))
    for cy_row in (24, 29):
        for cx_c in (35, 38, 41):
            # Feathery green carrot tops pointing up-left
            cv.rect(cx_c, cy_row - 2, cx_c + 2, cy_row, c("foliage", 4))
            cv.px(cx_c, cy_row - 2, c("foliage", 6))
            # Tapered bright orange carrot roots pointing down-right
            cv.vline(cx_c + 1, cy_row, cy_row + 4, c("orange", 4))
            cv.vline(cx_c + 2, cy_row + 1, cy_row + 4, c("orange", 3))
            cv.px(cx_c + 1, cy_row, c("orange", 5))

    # Bin 4 (x=47..56, y=20..33): Fresh Glass Milk Bottles + Wooden Honesty Cash Box!
    # 4 white glass milk bottles in back/left of bin 4
    for bx, by, cap in ((47, 21, "red"), (50, 21, "blue"), (53, 21, "red"), (48, 26, "blue")):
        cv.rect(bx, by + 2, bx + 3, by + 6, c("white", 6))
        cv.vline(bx + 2, by + 2, by + 6, c("coolwhite", 3))
        cv.px(bx + 1, by + 1, c("white", 5))
        cv.hline(bx, bx + 3, by, c(cap, 4))   # colored foil bottle cap!
    # Unmanned Honesty Cash Box ("무인 요금함") on right front counter (x=51..57, y=26..33)
    cv.outline_box(51, 26, 57, 33, c("wood", 3), c("wood", 0), hi=c("cedar", 5))
    cv.hline(53, 56, 27, c("kuro", 0))        # coin slot on top plane!
    cv.rect(53, 29, 55, 31, c("yellow", 4))   # brass padlock
    cv.px(54, 29, c("yellow", 5))

    # --- Front Counter Lip & Warm Cedar Plank Base Apron (x=6..58, y=33..44) ---
    cv.hline(6, 58, 33, c("cedar", 6))        # bright sunlit counter front rail
    cv.hline(6, 58, 34, c("wood", 1))
    for y in range(35, 44):
        for x in range(8, 56):
            if y == 43:
                cv.px(x, y, c("wood", 0))
            elif (y - 35) % 3 == 2:
                cv.px(x, y, c("wood", 2))
            else:
                cv.px(x, y, c("cedar", 4 if (x // 8 + y) % 3 != 0 else 3))

    # Extra pumpkin & woven basket sitting beside the right post for organic charm!
    draw_pumpkin(cv, 57, 41, 4, 3)
    cv.ellipse_fill(13, 42, 4, 2.5, c("straw", 3))
    cv.hline(10, 17, 40, c("straw", 5))

    return cv


# ---------------------------------------------------------------------------
# 7. fm-prop-firewood-shed (3x2 = 48x32)
# ---------------------------------------------------------------------------

def make_firewood_shed() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Ground contact shadow
    cv.rect(4, 27, 35, 30, c("asphalt", 0))
    cv.ellipse_fill(40, 28, 6.5, 2.8, c("asphalt", 0))

    # --- Lean-to Timber Shed Frame & Pallet Base (x=2..34, y=2..29) ---
    cv.rect(4, 10, 32, 27, c("darkwood", 0))  # deep shaded shed interior
    # Raised dry-wood timber skids at bottom (y=26..29)
    cv.rect(3, 26, 33, 29, c("wood", 2))
    cv.hline(4, 32, 26, c("cedar", 4))
    cv.hline(3, 33, 28, c("wood", 0))

    # Tightly stacked split & round firewood logs inside shed (x=5..31, y=10..26)
    # Fill background with warm dark bark crevices so logs pack organically without grid holes
    cv.rect(5, 11, 31, 26, c("wood", 1))
    for lx in range(5, 31, 3):
        cv.rect(lx, 9, lx + 3, 12, c("wood", 3))
        cv.px(lx + 1, 10, c("cedar", 4))

    # Densely packed staggered split heartwood log ends (3px wide, touching organically)
    row_ys = [12, 15, 18, 21, 24]
    for r_idx, cy_log in enumerate(row_ys):
        x_cur = 5 + (1 if r_idx % 2 else 0)
        k = 0
        while x_cur + 3 <= 31:
            w_log = 3 if (k + r_idx) % 4 != 0 else 4
            if x_cur + w_log > 31:
                w_log = 31 - x_cur
            tone = 5 if (k * 3 + r_idx) % 3 != 0 else 4
            ramp = "cream" if (k + r_idx) % 3 != 0 else "cedar"
            cv.rect(x_cur, cy_log - 1, x_cur + w_log - 1, cy_log + 1, c(ramp, tone))
            cv.px(x_cur, cy_log - 1, c("cream", 6) if ramp == "cream" else c("cedar", 6))
            cv.px(x_cur + (w_log - 1) // 2, cy_log, c("wood", 3))  # pith / split crack
            cv.vline(x_cur + w_log - 1, cy_log - 1, cy_log + 1, c("wood", 1))
            x_cur += w_log
            k += 1

    # Left & right sturdy front shed posts (x=3..5 and x=31..33, y=9..28)
    for px0 in (3, 31):
        cv.rect(px0, 9, px0 + 2, 28, c("wood", 3))
        cv.vline(px0, 9, 28, c("wood", 0))
        cv.vline(px0 + 1, 9, 28, c("cedar", 4))

    # Sloped 3/4 Lean-To Roof above shed (x=2..35, y=2..11)
    for y in range(2, 11):
        for x in range(2, 35):
            if x == 2 or x == 34 or y == 2 or y == 10:
                cv.px(x, y, c("rooftile", 0) if y == 10 else c("wood", 0))
            else:
                # Corrugated rust-red / warm shingle ribs running north-south
                rib = (x - 3) % 4
                if rib == 0:
                    col = c("rooftile", 2 if y > 6 else 3)
                elif rib == 1:
                    col = c("rooftile", 5 if y < 6 else 4)
                else:
                    col = c("rooftile", 4 if y < 6 else 3)
                cv.px(x, y, col)
    # Exposed timber rafter ends along front eaves (y=10..11)
    for rx in range(4, 34, 5):
        cv.rect(rx, 10, rx + 2, 12, c("cedar", 5))

    # --- Thick Oak Chopping Stump + Embedded Steel Axe on Right (x=35..46, y=8..29) ---
    # Furrowed bark cylinder + root flare (x=35..45, y=20..29)
    for y in range(20, 29):
        flare = 1 if y >= 26 else 0
        for x in range(35 - flare, 45 + flare):
            if x == 35 - flare or x == 44 + flare or y == 28:
                cv.px(x, y, c("wood", 0))
            else:
                groove = (x + (y // 4)) % 3 == 0
                cv.px(x, y, c("wood", 1 if groove else (3 if x < 40 else 2)))

    # Bright 3/4 cross-section wood top of stump (cx=40, cy=20, rx=5, ry=2.5)
    cv.ellipse_fill(40, 20, 5.0, 2.4, c("wood", 1))
    cv.ellipse_fill(40, 20, 4.2, 1.8, c("cream", 5))
    cv.hline(38, 42, 20, c("cedar", 4))       # concentric growth ring

    # Heavy steel axe blade wedged straight into the stump top + curved hickory handle!
    # Steel axe head (x=38..43, y=15..20)
    cv.rect(38, 16, 42, 20, c("steel", 4))
    cv.vline(38, 16, 20, c("white", 6))       # gleaming sharpened bevel
    cv.vline(41, 15, 19, c("steel", 1))
    cv.hline(38, 42, 15, c("steel", 5))
    # Curved wooden axe handle rising up-right from (40, 16) -> (46, 8)
    for i in range(9):
        hx = 40 + (i * 6) // 8
        hy = 16 - i
        cv.px(hx, hy, c("cedar", 5))
        cv.px(hx + 1, hy, c("wood", 2))
    # Freshly split firewood piece lying beside stump
    cv.rect(33, 27, 37, 29, c("cream", 5))
    cv.hline(33, 37, 28, c("wood", 2))

    return cv


# ---------------------------------------------------------------------------
# 8. fm-prop-milk-churn-cart (3x2 = 48x32)
# ---------------------------------------------------------------------------

def draw_milk_churn(cv: Canvas, x0: int, y0: int) -> None:
    """Draw a gleaming 7x12 3/4 silver aluminum dairy milk churn (원유 깡통)."""
    # Cylindrical lower can body (w=7, y=y0+4..y0+11)
    for y in range(y0 + 4, y0 + 12):
        for dx in range(7):
            x = x0 + dx
            if dx == 0 or dx == 6 or y == y0 + 11:
                col = c("steel", 1)
            elif y == y0 + 7:
                # Classic blue dairy farm stripe!
                col = c("blue", 5 if dx in (1, 2) else 3)
            elif dx == 1:
                col = c("coolwhite", 5)
            elif dx == 2:
                col = c("white", 6)           # crisp vertical aluminum specular
            elif dx in (3, 4):
                col = c("steel", 5 if dx == 3 else 4)
            else:
                col = c("steel", 2)
            cv.px(x, y, col)
    # Tapered neck shoulder (y=y0+2..y0+4)
    cv.hline(x0 + 1, x0 + 6, y0 + 3, c("steel", 5))
    cv.px(x0 + 2, y0 + 3, c("white", 6))
    cv.hline(x0 + 1, x0 + 6, y0 + 2, c("steel", 3))
    # Side carrying handles
    cv.px(x0, y0 + 4, c("steel", 4))
    cv.px(x0 + 6, y0 + 4, c("steel", 3))
    # Wide flat-top lid in 3/4 view (y=y0..y0+2)
    cv.hline(x0 + 1, x0 + 6, y0, c("steel", 1))
    cv.hline(x0 + 1, x0 + 6, y0 + 1, c("coolwhite", 5))
    cv.px(x0 + 3, y0, c("white", 6))


def make_milk_churn_cart() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Ground contact shadow
    cv.ellipse_fill(21, 28, 16, 3.2, c("asphalt", 0))
    cv.rect(36, 27, 43, 30, c("asphalt", 0))

    # Far-side wooden spoked wheel rim peeking behind cart (cx=18, cy=19)
    cv.ellipse_fill(18, 21, 5, 5, c("wood", 0))

    # Back wooden cart rail (x=4..35, y=9..13)
    cv.outline_box(4, 10, 35, 16, c("wood", 2), c("wood", 0))
    # Fluffy golden hay bedding cushioning the churns!
    cv.rect(5, 11, 34, 17, c("straw", 3))
    for hx in (5, 9, 15, 22, 28, 32):
        cv.hline(hx, hx + 3, 11, c("straw", 5))
        cv.px(hx, 10, c("straw", 4))

    # 4 Silver Aluminum Milk Churns in 2x2 staggered 3/4 layout!
    # Back row (2 churns)
    draw_milk_churn(cv, 9, 2)
    draw_milk_churn(cv, 21, 2)
    # Golden straw tufts nestled between front & back churns
    for sx in (6, 16, 17, 28, 30):
        cv.px(sx, 13, c("straw", 5))
        cv.px(sx + 1, 14, c("straw", 4))
    # Front row (2 churns, shifted slightly right/down for clear 3/4 overlap!)
    draw_milk_churn(cv, 13, 5)
    draw_milk_churn(cv, 25, 5)
    # Extra straw wisps draping over front/sides of cart
    for sx in (6, 11, 22, 32):
        cv.px(sx, 15, c("straw", 5))
        cv.px(sx + 1, 16, c("yellow", 4))

    # --- Sturdy Slatted Oak Handcart Bed (x=3..36, y=15..24) ---
    cv.outline_box(3, 15, 36, 24, c("cedar", 4), c("wood", 0), hi=c("cedar", 6), sh=c("wood", 2))
    cv.hline(4, 35, 18, c("wood", 2))         # horizontal plank seam
    cv.hline(4, 35, 21, c("wood", 1))
    # Iron corner straps & vertical stakes
    for ix in (4, 19, 34):
        cv.vline(ix, 15, 24, c("steel", 2))
        cv.px(ix, 16, c("steel", 5))

    # Twin wooden pull-handles + crossbar + prop leg on right (x=35..46, y=15..29)
    # Far handle (higher/darker for 3/4 perspective)
    cv.hline(35, 45, 15, c("wood", 2))
    cv.hline(35, 45, 16, c("cedar", 4))
    # Near handle (lower/brighter)
    cv.hline(35, 46, 19, c("cedar", 5))
    cv.hline(35, 46, 20, c("wood", 1))
    # Wooden crossbar grip connecting handles at x=44..46
    cv.vline(45, 15, 20, c("cedar", 5))
    cv.vline(46, 15, 20, c("wood", 0))
    # Wooden prop stand leg holding cart level (x=39..41, y=20..29)
    cv.vline(39, 20, 29, c("cedar", 4))
    cv.vline(40, 20, 29, c("wood", 1))
    cv.hline(38, 42, 28, c("steel", 2))

    # Large Spoked Wooden Wheel with Iron Rim in foreground (cx=20, cy=24, r=6)
    wcx, wcy, wr = 20, 24, 6
    for y in range(wcy - wr, wcy + wr + 1):
        for x in range(wcx - wr, wcx + wr + 1):
            dx, dy = x - wcx, y - wcy
            d = math.hypot(dx, dy)
            if wr - 1.1 <= d <= wr + 0.35:
                # Outer iron rim + dark wood felloe
                cv.px(x, y, c("steel", 1 if dy > 1 else 4))
            elif wr - 2.1 <= d < wr - 1.1:
                cv.px(x, y, c("cedar", 4 if dy < 0 else 2))
            elif d <= 1.6:
                cv.px(x, y, c("steel", 5 if dx <= 0 else 2))
            elif abs(dx) == 0 or abs(dy) == 0 or abs(abs(dx) - abs(dy)) <= 0:
                # 8 wooden spokes!
                cv.px(x, y, c("cedar", 5 if dy <= 0 else 3))

    return cv


# ---------------------------------------------------------------------------
# 9. fm-prop-sheep-wool-loom (3x2 = 48x32, low_furniture)
# ---------------------------------------------------------------------------

def make_sheep_wool_loom() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Ground contact shadows
    cv.ellipse_fill(9, 27, 8, 3, c("asphalt", 0))
    cv.rect(19, 26, 46, 30, c("asphalt", 0))

    # --- Left: Classic Wooden Spinning Wheel (물레) + Raw Sheep-Wool Basket (x=2..17) ---
    # Angled spinning-wheel bench table + 3 turned legs + foot treadle
    cv.hline(3, 16, 19, c("cedar", 5))
    cv.hline(3, 16, 20, c("wood", 1))
    cv.vline(5, 20, 27, c("wood", 2))
    cv.vline(14, 20, 28, c("cedar", 4))
    cv.vline(15, 20, 28, c("wood", 0))
    cv.hline(8, 15, 26, c("wood", 3))         # foot treadle

    # Spoked wooden flywheel (cx=9, cy=12, r=5)
    fcx, fcy, fr = 9, 12, 5
    for y in range(fcy - fr, fcy + fr + 1):
        for x in range(fcx - fr, fcx + fr + 1):
            dx, dy = x - fcx, y - fcy
            d = math.hypot(dx, dy)
            if fr - 1.0 <= d <= fr + 0.3:
                cv.px(x, y, c("wood", 1 if dy > 1 else 4))
            elif d <= 1.3:
                cv.px(x, y, c("cedar", 6))
            elif dx == 0 or dy == 0 or abs(dx) == abs(dy):
                cv.px(x, y, c("cedar", 4))
    # Upright axle posts + flyer/distaff with fluffy white roving
    cv.vline(9, 12, 19, c("wood", 2))
    cv.vline(15, 11, 19, c("cedar", 4))
    cv.ellipse_fill(15, 10, 2.2, 2.8, c("white", 6))
    cv.px(16, 11, c("white", 4))
    # Spun yarn thread stretching from wheel to flyer
    cv.hline(10, 15, 11, c("cream", 5))

    # Woven Wicker Basket at front-left brimming with fluffy white sheep wool! (x=2..11, y=20..29)
    cv.outline_box(2, 23, 11, 29, c("straw", 3), c("wood", 1), hi=c("straw", 5))
    for wx in range(3, 10, 2):
        cv.px(wx, 25, c("straw", 1))
        cv.px(wx + 1, 27, c("straw", 1))
    # Cloud-like white wool skeins piled on top
    cv.ellipse_fill(5, 22, 2.6, 2.2, c("white", 5))
    cv.ellipse_fill(8, 22, 2.6, 2.2, c("white", 6))
    cv.ellipse_fill(6, 20, 2.4, 1.8, c("white", 6))
    cv.px(4, 22, c("white", 3))
    cv.px(9, 23, c("cream", 5))

    # --- Center & Right: Handcrafted Oak Floor Loom + Rainbow Woven Textile (x=18..45, y=3..29) ---
    # Back warp beam & side frame rails in 3/4 view (x=19..44, y=9..28)
    cv.rect(20, 9, 43, 12, c("wood", 3))
    cv.hline(20, 43, 9, c("cedar", 5))
    # Taut vertical ivory warp threads on upper loom bed (x=22..41, y=10..15)
    for wx in range(22, 42):
        cv.vline(wx, 10, 16, c("cream", 6 if wx % 2 == 0 else 4))

    # Rainbow Handwoven Cloth across 3/4 horizontal loom bed (y=15..22) AND draping down front roller (y=22..28)!
    rainbow_ramps = ["red", "orange", "yellow", "green", "blue", "pink"]
    # 3/4 Top horizontal woven cloth plane (x=22..41, y=15..22)
    for idx, rp in enumerate(rainbow_ramps):
        ry = 15 + idx
        for x in range(22, 42):
            weft = 5 if (x + idx) % 2 == 0 else 4
            if x in (22, 41):
                weft = 3
            cv.px(x, ry, c(rp, weft))
    # Front cloth beam roller (y=21..23) + rainbow fabric banner draping vertically down (y=22..27)
    cv.hline(20, 43, 21, c("cedar", 5))
    for idx, rp in enumerate(rainbow_ramps):
        ry = 22 + idx
        if ry <= 26:
            for x in range(22, 42):
                shade = 3 if (x + idx) % 2 == 0 else 2
                cv.px(x, ry, c(rp, shade))
    # Ivory fringe tassels hanging at bottom of woven cloth (y=27..28)
    for fx in range(22, 42, 2):
        cv.px(fx, 27, c("cream", 6))
        cv.px(fx, 28, c("cream", 4))

    # Wooden boat shuttle resting on top of woven rainbow cloth (x=28..35, y=16..18)
    cv.hline(28, 35, 16, c("wood", 1))
    cv.hline(29, 34, 17, c("cedar", 5))
    cv.px(31, 16, c("red", 5))                # bobbin yarn inside shuttle!

    # Loom Side Beams & Tall Heddle Castle Frame (drawn over bed sides for crisp 3/4 structure)
    for lx in (19, 42):
        # 3/4 side horizontal beam + front & back legs
        cv.rect(lx, 9, lx + 2, 29, c("wood", 3))
        cv.vline(lx, 9, 29, c("wood", 0))
        cv.vline(lx + 1, 9, 24, c("cedar", 5))
    # Raised castle uprights + overhead heddle harness bar (x=20..43, y=3..14)
    for cx_p in (20, 41):
        cv.rect(cx_p, 3, cx_p + 2, 14, c("cedar", 4))
        cv.vline(cx_p, 3, 14, c("wood", 0))
    cv.hline(20, 43, 4, c("cedar", 6))        # top castle beam
    cv.hline(20, 43, 5, c("wood", 2))
    cv.hline(22, 41, 8, c("cedar", 4))        # heddle beater bar
    # Hanging colorful yarn skeins on right side peg of loom (x=44..46, y=8..16)
    cv.px(44, 8, c("wood", 2))
    cv.vline(44, 9, 15, c("red", 4))
    cv.vline(45, 9, 16, c("yellow", 4))
    cv.vline(46, 10, 15, c("blue", 4))

    return cv


# ---------------------------------------------------------------------------
# 10. fm-prop-preserve-jars-rack (3x3 = 48x48, tall_furniture)
# ---------------------------------------------------------------------------

def draw_preserve_jar(
    cv: Canvas,
    x0: int,
    y0: int,
    fill_ramp: str,
    lid_style: str = "cloth_red",
) -> None:
    """Draw a sparkling 5x8 glass Mason preserve jar with lid, paper label & specular glint."""
    # Glass jar body (w=5, y=y0+2..y0+8)
    for y in range(y0 + 2, y0 + 8):
        for dx in range(5):
            x = x0 + dx
            if dx == 0 or dx == 4 or y == y0 + 7:
                col = c(fill_ramp, 1)
            elif dx == 1 and y in (y0 + 3, y0 + 4):
                col = c("white", 6)           # crisp glass highlight!
            else:
                col = c(fill_ramp, 4 if dx <= 2 else 3)
            cv.px(x, y, col)
    # Tiny cream paper label on front center
    cv.rect(x0 + 1, y0 + 4, x0 + 4, y0 + 6, c("cream", 6))
    cv.px(x0 + 2, y0 + 5, c(fill_ramp, 3))
    # Lid / gingham cloth topper (y=y0..y0+2)
    if lid_style == "cloth_red":
        cv.hline(x0 + 1, x0 + 4, y0, c("red", 4))
        cv.px(x0 + 2, y0, c("white", 6))      # gingham check!
        cv.hline(x0, x0 + 5, y0 + 1, c("red", 3))
        cv.px(x0 + 1, y0 + 1, c("cream", 5))
        cv.px(x0 + 3, y0 + 1, c("cream", 5))
    elif lid_style == "gold":
        cv.hline(x0 + 1, x0 + 4, y0, c("yellow", 5))
        cv.hline(x0 + 1, x0 + 4, y0 + 1, c("orange", 3))
    else:
        cv.hline(x0 + 1, x0 + 4, y0, c("white", 6))
        cv.hline(x0 + 1, x0 + 4, y0 + 1, c("steel", 3))


def make_preserve_jars_rack() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Ground contact shadow
    cv.rect(6, 43, 44, 47, c("asphalt", 0))

    # --- Solid Oak Country Pantry Hutch Architecture (x=4..44, y=3..45) ---
    # 3/4 Top Crown Plane (y=4..9) — clear visible top depth!
    cv.outline_box(4, 4, 44, 9, c("cedar", 5), c("wood", 0), hi=c("cedar", 6))
    # Decorative top items: stoneware honey pot, braided garlic/basket & small jam jar on top!
    # Woven picnic/herb basket on top-left (x=8..17, y=1..7)
    cv.outline_box(8, 3, 17, 7, c("straw", 4), c("wood", 1), hi=c("straw", 5))
    cv.hline(10, 15, 1, c("wood", 2))         # basket handle
    cv.vline(10, 2, 4, c("wood", 2))
    cv.vline(14, 2, 4, c("wood", 2))
    # Glazed stoneware honey crock in center-right (x=27..33, y=1..7)
    cv.outline_box(27, 2, 33, 7, c("cream", 5), c("wood", 1))
    cv.hline(27, 33, 3, c("orange", 3))       # warm honey glaze band
    cv.hline(28, 32, 1, c("wood", 3))         # cork stopper
    # Small berry jar beside crock (x=35..39, y=2..7)
    cv.rect(35, 3, 39, 7, c("red", 4))
    cv.px(36, 4, c("white", 6))
    cv.hline(35, 39, 2, c("cream", 6))

    # Main vertical cabinet carcass & warm vertical tongue-and-groove plank backing (x=5..43, y=9..42)
    cv.outline_box(5, 8, 43, 43, c("darkwood", 3), c("wood", 0))
    for bx in range(8, 41):
        if bx % 4 == 0:
            cv.vline(bx, 9, 41, c("darkwood", 1))
        else:
            cv.vline(bx, 9, 41, c("darkwood", 2))

    # Thick side stiles (x=5..8 and x=40..43)
    for sx in (5, 40):
        cv.rect(sx, 8, sx + 3, 45, c("wood", 3))
        cv.vline(sx, 8, 45, c("wood", 0))
        cv.vline(sx + 1, 8, 45, c("cedar", 5))
    # Bracketed cabinet feet & scalloped bottom apron (y=41..45)
    cv.rect(7, 41, 41, 44, c("wood", 2))
    cv.hline(8, 40, 41, c("cedar", 4))
    cv.rect(11, 43, 37, 45, c("asphalt", 0))  # open archway under apron

    # 3 Sturdy Wooden Shelves with 3/4 shelf depth & front edge highlight!
    for sy in (18, 29, 40):
        cv.hline(8, 40, sy - 1, c("cedar", 4))  # shelf interior floor
        cv.hline(7, 41, sy, c("cedar", 6))      # sunlit front shelf edge
        cv.hline(7, 41, sy + 1, c("wood", 1))   # under-shelf shadow

    # --- Shelf 1 (y=10..18): Ruby Strawberry & Berry Jam Jars (딸기잼) ---
    jar_xs = [9, 15, 21, 27, 33]
    for i, jx in enumerate(jar_xs):
        rp = "red" if i % 2 == 0 else "pink"
        draw_preserve_jar(cv, jx, 10, rp, lid_style="cloth_red")

    # --- Shelf 2 (y=21..29): Golden Peach Compote & Honey Jars (복숭아청) ---
    for i, jx in enumerate(jar_xs):
        rp = "orange" if i % 2 == 0 else "yellow"
        draw_preserve_jar(cv, jx, 21, rp, lid_style="gold")

    # --- Shelf 3 (y=32..40): Crisp Emerald Pickles & Herb Relish Jars (피클) ---
    for i, jx in enumerate(jar_xs):
        rp = "foliage" if i % 2 == 0 else "green"
        draw_preserve_jar(cv, jx, 32, rp, lid_style="silver")

    return cv


# ---------------------------------------------------------------------------
# 11. fm-prop-doghouse-bowl (2x2 = 32x32)
# ---------------------------------------------------------------------------

def make_doghouse_bowl() -> Canvas:
    cv = Canvas(2, 2)  # 32x32

    # Ground contact shadow under doghouse & bowl
    cv.rect(4, 24, 24, 28, c("asphalt", 0))
    cv.ellipse_fill(25, 25, 5, 2.5, c("asphalt", 0))

    # --- Warm Cedar Doghouse Body in 3/4 View (x=4..22, y=10..26) ---
    # Left 3/4 side wall (x=4..8) + front gable wall (x=8..22)
    cv.rect(4, 11, 9, 25, c("wood", 3))
    cv.vline(4, 11, 25, c("wood", 0))
    for py in range(13, 25, 3):
        cv.hline(5, 9, py, c("wood", 1))
    # Front wall in warm sunlit cedar planks
    cv.outline_box(8, 10, 22, 26, c("cedar", 4), c("wood", 0), hi=c("cedar", 5))
    for py in range(13, 25, 3):
        cv.hline(9, 21, py, c("wood", 2))
    # Raised timber floor sill
    cv.hline(4, 22, 25, c("wood", 2))
    cv.hline(4, 22, 26, c("wood", 0))

    # Arched dark doorway (x=11..19, y=15..25) + cozy golden straw bedding inside!
    cv.rect(12, 15, 18, 25, c("darkwood", 0))
    cv.rect(11, 16, 19, 25, c("darkwood", 0))
    cv.hline(12, 18, 14, c("wood", 1))        # arched door lintel
    # Golden straw peeking out at threshold
    cv.hline(12, 18, 24, c("straw", 4))
    cv.px(13, 23, c("straw", 5))
    cv.px(16, 23, c("straw", 5))
    cv.px(19, 25, c("straw", 4))

    # Cute cream bone/name plaque above door (x=12..18, y=11..14)
    cv.rect(12, 11, 18, 13, c("cream", 6))
    cv.px(14, 12, c("wood", 2))
    cv.px(16, 12, c("wood", 2))

    # --- Barn-Red Pitched Shingle Roof in 3/4 View (x=2..24, y=2..14) ---
    # Left 3/4 roof slope (x=2..15, y=2..12) — prominent visible top plane!
    for y in range(2, 13):
        dy = y - 2
        lx0 = max(2, 6 - dy // 2)
        lx1 = 15 - dy // 2
        for x in range(lx0, lx1 + 1):
            if x == lx0 or y == 2:
                cv.px(x, y, c("red", 0))
            elif dy % 3 == 2:
                cv.px(x, y, c("red", 2))
            else:
                cv.px(x, y, c("red", 5 if dy < 5 else 4))
    # Right roof gable overhang & fascia framing front wall (y=2..13)
    for d in range(11):
        # Ridge peak at (15, 2) sloping left to (7, 11) and right to (23, 11)
        lx = 15 - (d * 8) // 10
        rx = 15 + (d * 8) // 10
        ry = 3 + d
        cv.hline(lx - 1, lx + 1, ry, c("red", 3))
        cv.px(lx - 1, ry + 1, c("red", 0))
        cv.hline(rx - 1, rx + 2, ry, c("red", 2))
        cv.px(rx + 1, ry, c("red", 0))
    # Bright ridge beam across top (x=6..16, y=2..4)
    cv.hline(6, 16, 2, c("red", 0))
    cv.hline(6, 16, 3, c("red", 5))

    # --- Blue Food Bowl Filled with Kibble + White Bone in Front! ---
    # Round dog bowl at (x=21..30, y=20..26)
    cv.ellipse_fill(25, 23, 4.2, 2.6, c("blue", 1))
    cv.ellipse_fill(25, 23, 3.5, 2.0, c("blue", 4))
    cv.ellipse_fill(25, 22, 2.6, 1.3, c("orange", 3))  # crunchy kibble mound!
    cv.px(24, 22, c("orange", 5))
    cv.px(26, 22, c("wood", 3))
    cv.hline(22, 29, 24, c("blue", 5))

    # Crisp white dog chew bone on ground in front (x=13..22, y=26..31)
    # Narrow central shaft (y=28..29) + distinct twin round knuckles at each end!
    cv.hline(15, 21, 28, c("white", 6))
    cv.hline(15, 21, 29, c("kinari", 3))
    for bx in (13, 20):
        cv.rect(bx, 26, bx + 2, 28, c("white", 6))  # upper knuckle lobe
        cv.rect(bx, 29, bx + 2, 31, c("white", 5))  # lower knuckle lobe
        cv.px(bx, 30, c("kinari", 2))
        cv.px(bx + 1, 30, c("kinari", 2))

    return cv


# ---------------------------------------------------------------------------
# 12. fm-fence-wood-v (1x4 = 16x64, structure)
# ---------------------------------------------------------------------------

def make_fence_wood_v() -> Canvas:
    cv = Canvas(1, 4)  # 16x64

    # Continuous right-side ground shadow along vertical fence line (x=10..13, y=0..64)
    cv.rect(10, 0, 13, 64, c("asphalt", 0))

    # Twin parallel vertical split-rail stringers running y=0..64 (x=5..11)
    # Two distinct 3/4 rails separated by a 1px open/shadow gap at x=8 so it reads unmistakably as a ranch fence!
    for y in range(64):
        # Left/upper rail (x=5..7)
        cv.px(5, y, c("wood", 0))
        cv.px(6, y, c("cedar", 5 if y % 6 != 0 else 4))
        cv.px(7, y, c("wood", 2))
        # Gap / mortise shadow between twin rails
        cv.px(8, y, c("asphalt", 0))
        # Right/lower rail (x=9..11)
        cv.px(9, y, c("cedar", 4 if y % 5 != 0 else 3))
        cv.px(10, y, c("wood", 2))
        cv.px(11, y, c("wood", 0))

    # 4 Sturdy Square-Hewn Oak Fence Posts spaced every 16px (one per tile!)
    for tile_i in range(4):
        py = tile_i * 16 + 3  # post spans py..py+11, leaving 6px of twin rails visible between posts!
        # Extra post foot shadow
        cv.rect(11, py + 7, 14, py + 11, c("asphalt", 0))
        # Post vertical body (x=4..12, y=py+3..py+11)
        cv.outline_box(4, py + 3, 12, py + 11, c("wood", 3), c("wood", 0))
        cv.vline(5, py + 4, py + 10, c("cedar", 4))
        cv.vline(6, py + 4, py + 10, c("cedar", 3))
        cv.vline(10, py + 4, py + 10, c("wood", 1))
        # Mossy/earthy base collar on bottom of post
        cv.hline(5, 11, py + 9, c("soil", 2))
        cv.px(5, py + 9, c("moss", 3))
        # Iron mortise bolt pin
        cv.px(8, py + 6, c("steel", 4))

        # Crisp 3/4 Square Beveled Post Top Cap (x=4..12, y=py..py+4)
        cv.outline_box(4, py, 12, py + 4, c("cedar", 5), c("wood", 0))
        cv.hline(5, 11, py + 1, c("cedar", 6))  # bright sunlit 3/4 top face!
        cv.px(7, py + 2, c("cedar", 4))         # heartwood grain dot

    return cv


# ---------------------------------------------------------------------------
# Preview sheet builder (/tmp/preview_w12.png at 3x NEAREST)
# ---------------------------------------------------------------------------

def render_preview_3x(items: list[dict], out_path: Path, scale: int = 3) -> None:
    cols = 4
    rows = (len(items) + cols - 1) // cols
    cell_w, cell_h = 264, 224
    pad = 12
    sheet = Image.new("RGBA", (cols * cell_w + pad * 2, rows * cell_h + pad * 2), (34, 36, 46, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, it in enumerate(items):
        col_i = idx % cols
        row_i = idx // cols
        cx0 = pad + col_i * cell_w
        cy0 = pad + row_i * cell_h
        draw.rectangle([cx0 + 4, cy0 + 4, cx0 + cell_w - 5, cy0 + cell_h - 5], fill=(54, 58, 72, 255), outline=(88, 94, 114, 255))

        im = it["canvas"].im
        sw, sh = im.width * scale, im.height * scale
        up = im.resize((sw, sh), Image.Resampling.NEAREST)

        # Subtle checkerboard behind sprite to verify binary alpha & silhouette
        bx = cx0 + (cell_w - sw) // 2
        by = cy0 + 26 + (cell_h - 42 - sh) // 2
        for ty in range(0, sh, 8):
            for tx in range(0, sw, 8):
                chk = (72, 78, 94, 255) if ((tx // 8 + ty // 8) % 2 == 0) else (62, 67, 82, 255)
                draw.rectangle([bx + tx, by + ty, min(bx + sw - 1, bx + tx + 7), min(by + sh - 1, by + ty + 7)], fill=chk)

        sheet.alpha_composite(up, (bx, by))
        label = f"{it['id']} ({it['w']}x{it['h']})"
        draw.text((cx0 + 10, cy0 + 8), label, fill=(235, 238, 245, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"[w12] Wrote 3x preview -> {out_path}")


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def build_all() -> list[dict]:
    return [
        {
            "id": "fm-veh-farm-tractor",
            "name": "농장 트랙터",
            "type": "vehicle",
            "w": 4,
            "h": 2,
            "urbanClass": "car-side",
            "tags": ["farm", "vehicle", "tractor", "machinery", "yard"],
            "description": "큰 뒷바퀴와 굴뚝 배기관을 갖춘 초록/빨강 농장 트랙터.",
            "canvas": make_farm_tractor(),
        },
        {
            "id": "fm-veh-harvest-pickup",
            "name": "수확물 픽업트럭",
            "type": "vehicle",
            "w": 5,
            "h": 2,
            "urbanClass": "truck-side",
            "tags": ["farm", "vehicle", "truck", "pickup", "harvest"],
            "description": "적재함에 사과·호박 나무상자를 가득 실은 목장 픽업트럭.",
            "canvas": make_harvest_pickup(),
        },
        {
            "id": "fm-prop-hay-bale-stack",
            "name": "황금 건초 롤 더미",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": ["farm", "livestock", "hay", "bale", "pitchfork"],
            "description": "둥글게 말아 묶은 황금 건초 롤 더미와 쇠스랑.",
            "canvas": make_hay_bale_stack(),
        },
        {
            "id": "fm-prop-stone-roof-well",
            "name": "너와 지붕 돌우물",
            "type": "structure",
            "w": 3,
            "h": 3,
            "tags": ["farm", "well", "water", "stone", "yard"],
            "description": "너와 지붕과 나무 두레박 물레가 달린 시골 돌우물.",
            "canvas": make_stone_roof_well(),
        },
        {
            "id": "fm-prop-water-windmill-trough",
            "name": "풍차 펌프와 가축 물구유",
            "type": "structure",
            "w": 3,
            "h": 4,
            "tags": ["farm", "livestock", "windmill", "trough", "water"],
            "description": "소형 철제 풍차 펌프와 가축용 긴 물구유.",
            "canvas": make_water_windmill_trough(),
        },
        {
            "id": "fm-prop-produce-stand",
            "name": "농산물 무인 직판대",
            "type": "prop",
            "w": 4,
            "h": 3,
            "tags": ["farm", "market", "stand", "produce", "artisan"],
            "description": "수박·호박·당근·우유병을 진열한 길가 무인 직판 가판대.",
            "canvas": make_produce_stand(),
        },
        {
            "id": "fm-prop-firewood-shed",
            "name": "장작 헛간과 도끼 그루터기",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": ["farm", "firewood", "shed", "axe", "yard"],
            "description": "지붕 아래 차곡차곡 쌓은 통나무 장작더미와 도끼 그루터기.",
            "canvas": make_firewood_shed(),
        },
        {
            "id": "fm-prop-milk-churn-cart",
            "name": "원유 깡통 손수레",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": ["farm", "dairy", "milk", "cart", "livestock"],
            "description": "은빛 알루미늄 원유 깡통 4개와 건초를 실은 나무 손수레.",
            "canvas": make_milk_churn_cart(),
        },
        {
            "id": "fm-prop-sheep-wool-loom",
            "name": "양털 물레와 원목 베틀",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": ["farm", "artisan", "wool", "loom", "textile"],
            "description": "양털 타래와 무지개 직물이 짜여 나오는 원목 베틀·물레.",
            "canvas": make_sheep_wool_loom(),
        },
        {
            "id": "fm-prop-preserve-jars-rack",
            "name": "수제 잼·피클 병 진열장",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["farm", "artisan", "preserves", "jam", "rack"],
            "description": "딸기잼·복숭아청·피클 유리병이 색색이 찬 목재 진열장.",
            "canvas": make_preserve_jars_rack(),
        },
        {
            "id": "fm-prop-doghouse-bowl",
            "name": "목장 개집과 사료 그릇",
            "type": "prop",
            "w": 2,
            "h": 2,
            "tags": ["farm", "doghouse", "pet", "shepherd", "yard"],
            "description": "빨간 지붕 목장 양치기 개집과 사료 그릇·뼈다귀.",
            "canvas": make_doghouse_bowl(),
        },
        {
            "id": "fm-fence-wood-v",
            "name": "원목 세로 목책 울타리",
            "type": "structure",
            "w": 1,
            "h": 4,
            "block": [[0, 0], [0, 1], [0, 2], [0, 3]],
            "tags": ["farm", "fence", "wood", "paddock", "vertical"],
            "description": "목장 원목 세로 목책 울타리.",
            "canvas": make_fence_wood_v(),
        },
    ]


if __name__ == "__main__":
    items = build_all()
    verify_and_publish("w12", "farm-valley", items)
    render_preview_3x(items, Path("/tmp/preview_w12.png"), scale=3)
