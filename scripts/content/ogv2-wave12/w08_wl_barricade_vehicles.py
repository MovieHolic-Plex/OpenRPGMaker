#!/usr/bin/env python3
"""Worker W08 — wasteland-ruins Vehicles, Watchtowers & Hazards (12 pieces).

Strict 3/4 top-down perspective (30-35% roof/hood top plane on vehicles),
locked to `fable-city.json` (zero #000000, binary alpha), verified via `_pal.py`.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import Canvas, TRANSPARENT, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Reusable Pixel-Art Micro-Helpers
# ---------------------------------------------------------------------------

def line(cv: Canvas, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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


def wheel_34(cv: Canvas, cx: int, cy: int, r: int = 5, heavy: bool = True) -> None:
    """3/4 off-road or vehicle tire with wheel-arch shadow, tread notches, and steel hub."""
    # Arch cavity above tire
    cv.ellipse_fill(cx, cy - 1, r + 1.5, r + 1.2, c("kuro", 0))
    # Tire rubber body
    cv.ellipse_fill(cx, cy, r + 0.4, r + 0.2, c("kuro", 1))
    cv.ellipse_fill(cx, cy, r - 0.8, r - 0.8, c("kuro", 2))
    # Tread lug highlights along upper-left tire shoulder
    if heavy:
        for dx in range(-r + 1, r, 2):
            ty = cy - int(math.sqrt(max(0, r * r - dx * dx)))
            cv.px(cx + dx, ty, c("kuro", 3))
    # Inner steel rim
    hr = max(2, r - 2)
    cv.ellipse_fill(cx, cy, hr, hr, c("steel", 2))
    cv.ellipse_fill(cx - 0.4, cy - 0.4, max(1.2, hr - 1), max(1.2, hr - 1), c("steel", 4))
    cv.px(cx - 1, cy - 1, c("steel", 5))
    cv.px(cx, cy, c("kuro", 1))


def sandbag(cv: Canvas, x: int, y: int, w: int = 9, h: int = 5, tone: int = 0) -> None:
    """Plump 3/4 burlap sandbag with sunlit top plane and tied seam."""
    ramp = "straw" if tone % 2 == 0 else "cream"
    b_outline = c("soil", 1)
    top_hi = c(ramp, 4)
    mid = c(ramp, 3)
    low = c("earth", 2 if tone % 2 == 0 else 1)
    cv.rect(x + 1, y, x + w - 1, y + h, mid)
    cv.rect(x, y + 1, x + w, y + h - 1, mid)
    # Top 3/4 sunlit plane (upper 2px)
    cv.hline(x + 1, x + w - 1, y + 1, top_hi)
    # Bottom belly shadow + outline
    cv.hline(x + 1, x + w - 1, y + h - 1, b_outline)
    cv.hline(x + 1, x + w - 2, y + h - 2, low)
    cv.hline(x + 1, x + w - 1, y, c("straw", 1))
    cv.px(x, y + 1, c("straw", 1))
    cv.px(x, y + h - 2, b_outline)
    cv.px(x + w - 1, y + 1, c("straw", 2))
    cv.px(x + w - 1, y + h - 2, b_outline)
    # Tied cinch ear on one end
    cv.px(x + w - 2, y + 2, c("soil", 2))


def rust_speckle(cv: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int = 3, density: int = 7) -> None:
    """Deterministic oxidized rust & grime clusters (2-3px blotches, never noisy 1px pepper)."""
    for y in range(y0, y1 - 1, 2):
        for x in range(x0, x1 - 1, 3):
            h = ((x * 17 + y * 31 + seed * 13) ^ (x * 7)) & 0xFF
            if h % density == 0:
                col = c("rooftile", 2 + (h % 2)) if (h & 8) else c("cha", 2 + (h % 2))
                if cv.get(x, y)[3] == 255:
                    cv.px(x, y, col)
                if cv.get(x + 1, y)[3] == 255 and (h & 4):
                    cv.px(x + 1, y, col)
                if cv.get(x, y + 1)[3] == 255 and (h & 16):
                    cv.px(x, y + 1, c("cha", 2))


def ground_shadow_band(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """2-step soft-contoured opaque contact shadow band."""
    cv.ellipse_fill((x0 + x1) / 2.0, (y0 + y1) / 2.0, (x1 - x0) / 2.0, (y1 - y0) / 2.0, c("asphalt", 0))
    cv.rect(x0 + 2, y0, x1 - 2, y1, c("asphalt", 0))
    cv.rect(x0 + 4, y0 + 1, x1 - 4, max(y0 + 2, y1 - 1), c("kuro", 0))


# ---------------------------------------------------------------------------
# 1. wl-w12-armored-rig-truck (5x2 = 80x32, vehicle, urbanClass="truck-side")
# ---------------------------------------------------------------------------

def make_armored_rig_truck() -> Canvas:
    cv = Canvas(5, 2)  # 80x32
    # Ground contact shadow
    ground_shadow_band(cv, 4, 26, 78, 31)

    # --- Rear Armored Cargo Box & Tarp Bed (x=5..46) ---
    # 3/4 Top Roof Plane: y=3..11 (9px tall = 34% of body height y=3..29!)
    cv.rect(6, 3, 46, 12, c("moss", 3))
    cv.hline(7, 45, 3, c("moss", 1))
    cv.hline(7, 45, 4, c("moss", 4))
    cv.hline(6, 46, 5, c("moss", 4))
    cv.px(5, 4, c("moss", 1))
    cv.px(46, 4, c("moss", 1))
    # Welded steel roof armor plates + rivets on cargo top
    for rx in (13, 25, 37):
        cv.vline(rx, 4, 11, c("moss", 2))
        cv.vline(rx + 1, 4, 11, c("moss", 4))
    # Roof hatch (x=9..17, y=5..9) & Spare tire strapped on top (x=28..38, y=4..10)
    cv.outline_box(8, 5, 17, 10, c("steel", 3), c("steel", 1), hi=c("steel", 5))
    cv.ellipse_fill(33, 7, 4.5, 2.8, c("kuro", 1))
    cv.ellipse_fill(33, 7, 2.2, 1.3, c("steel", 3))
    # Orange ratchet tie-down straps across top & down side
    for sx in (20, 33, 41):
        cv.vline(sx, 4, 12, c("orange", 4))

    # Cargo Front/Side Vertical Armored Wall (y=11..24)
    cv.hline(5, 47, 11, c("steel", 5))  # bright bevel lip between roof and side wall
    cv.rect(5, 12, 47, 25, c("steel", 2))
    cv.hline(5, 47, 24, c("kuro", 0))
    cv.vline(5, 5, 25, c("kuro", 0))
    cv.vline(46, 4, 25, c("kuro", 0))
    # Bolted olive & rust scrap armor panels on cargo side
    for px0, px1, pcol in ((7, 18, "moss"), (19, 32, "steel"), (33, 45, "cha")):
        cv.rect(px0, 13, px1, 21, c(pcol, 2))
        cv.hline(px0, px1, 13, c(pcol, 4))
        cv.hline(px0, px1, 20, c(pcol, 1))
        # Gun-port firing slit in middle panel
        mx = (px0 + px1) // 2
        cv.rect(mx - 2, 15, mx + 2, 17, c("kuro", 0))
        cv.hline(mx - 2, mx + 2, 17, c("steel", 4))
    # Lower truck bed skirt with ribs (y=21..24)
    cv.rect(6, 21, 46, 24, c("ibushi", 2))
    cv.hline(6, 46, 21, c("ibushi", 4))
    for bx in range(10, 46, 6):
        cv.vline(bx, 21, 24, c("kuro", 1))
    rust_speckle(cv, 7, 6, 45, 23, seed=11, density=5)

    # Rear red jerrycan & taillight on back end (x=2..5)
    cv.outline_box(2, 14, 6, 22, c("red", 2), c("red", 0), hi=c("red", 4))
    cv.px(3, 17, c("red", 4))
    cv.rect(3, 22, 5, 25, c("orange", 4))

    # Vertical exhaust stack pipe between bed and cab (x=47..49)
    cv.rect(47, 2, 49, 24, c("steel", 2))
    cv.vline(47, 2, 23, c("steel", 4))
    cv.rect(46, 2, 49, 4, c("kuro", 1))  # soot tip
    cv.rect(47, 10, 49, 17, c("cha", 3))  # perforated heat shield

    # --- Armored Cab (x=49..69) ---
    # 3/4 Cab Roof Plane (y=4..11 = 8px tall!)
    cv.rect(50, 4, 64, 12, c("steel", 3))
    cv.hline(50, 63, 4, c("kuro", 1))
    cv.hline(50, 64, 5, c("steel", 5))
    cv.rect(52, 6, 62, 10, c("moss", 3))
    cv.hline(52, 62, 6, c("moss", 4))
    # Roof spotlight bar on cab front edge
    cv.rect(60, 3, 64, 6, c("kuro", 1))
    cv.px(63, 4, c("yellow", 5))
    cv.px(63, 5, c("orange", 4))

    # Sloped 3/4 Windshield (x=63..70, y=6..15) with armored slats
    for i in range(8):
        wy = 6 + i
        wx0 = 63 + (i // 2)
        wx1 = 66 + (i * 5) // 7
        cv.hline(wx0, wx1 + 1, wy, c("glass", 2 if i % 2 else 4))
        cv.px(wx1, wy, c("kuro", 1))
    # Hood nose top bevel (x=66..71, y=14..17)
    cv.rect(65, 14, 71, 17, c("steel", 4))
    cv.hline(66, 71, 14, c("steel", 5))

    # Cab Side Body (x=49..70, y=11..25)
    cv.hline(49, 65, 11, c("steel", 5))
    cv.rect(49, 12, 70, 25, c("steel", 2))
    cv.rect(50, 18, 69, 24, c("cha", 3))  # welded rust-brown door armor plate
    cv.hline(50, 69, 18, c("cha", 5))
    cv.hline(49, 70, 24, c("kuro", 0))

    # Wire-Mesh Armored Side Window (x=52..62, y=12..17)
    cv.outline_box(51, 12, 63, 18, c("glass", 1), c("kuro", 0))
    # Diagonal glass reflection + steel wire mesh grid
    line(cv, 53, 16, 56, 13, c("glass", 4))
    line(cv, 57, 16, 60, 13, c("glass", 3))
    for mx in range(53, 62, 2):
        cv.vline(mx, 13, 17, c("steel", 4))
    cv.hline(52, 62, 15, c("steel", 3))
    # Side mirror + door handle + hazard stripe
    cv.rect(62, 13, 64, 17, c("kuro", 1))
    cv.rect(52, 19, 55, 20, c("kuro", 1))
    for hx in range(64, 70):
        cv.px(hx, 20, c("yellow", 4) if hx % 2 == 0 else c("kuro", 1))
        cv.px(hx, 21, c("yellow", 3) if (hx + 1) % 2 == 0 else c("kuro", 1))

    # --- Front Heavy V-Plow / Dozer Blade (전방 배토판, x=69..78, y=12..28) ---
    # Welded steel gusset plate & hydraulic rams connecting cab to plow
    cv.rect(69, 16, 73, 25, c("kuro", 1))
    cv.hline(68, 72, 17, c("steel", 4))
    cv.hline(68, 73, 22, c("steel", 3))
    # Curved/angled steel V-plow scoop with visible 3/4 top bevel & forward-jutting chin
    for py in range(12, 28):
        dy = py - 12
        bx0 = 71 + (dy // 4)
        bx1 = 74 + (dy // 3)
        cv.hline(bx0, bx1, py, c("steel", 3 if dy < 9 else 2))
        cv.px(bx0, py, c("kuro", 0))
        cv.px(bx1, py, c("steel", 5 if dy < 11 else 6))  # sharp bright scraping edge
    # Top 3/4 bevel lip of plow
    cv.rect(70, 12, 75, 15, c("steel", 5))
    cv.hline(70, 75, 12, c("kuro", 1))
    # Diagonal yellow/dark hazard chevrons across plow blade + rusted bottom teeth
    for py in range(15, 22):
        for hx in range(72, 76):
            if cv.get(hx, py)[3] == 255:
                stripe = ((hx + py) % 3 == 0)
                cv.px(hx, py, c("yellow", 4) if stripe else c("kuro", 1))
    for tx in (74, 76, 78):
        cv.px(tx, 27, c("steel", 6))
        cv.px(tx - 1, 26, c("cha", 3))

    # Undercarriage fuel tank & chassis between wheels
    cv.rect(28, 24, 42, 27, c("kuro", 2))
    cv.hline(29, 41, 25, c("steel", 3))

    # Heavy off-road tires (rear cx=19, front cx=58)
    wheel_34(cv, 19, 25, r=5, heavy=True)
    wheel_34(cv, 58, 25, r=5, heavy=True)
    return cv


# ---------------------------------------------------------------------------
# 2. wl-w12-rusted-bus-shelter (6x2 = 96x32, vehicle, urbanClass="bus-side")
# ---------------------------------------------------------------------------

def make_rusted_bus_shelter() -> Canvas:
    cv = Canvas(6, 2)  # 96x32
    ground_shadow_band(cv, 3, 27, 93, 31)

    # --- Main School-Bus Body (x=5..81) + Dog-Nose Hood (x=81..92) ---
    # 3/4 Roof Top Plane: y=3..11 (9px tall = 35% of bus body height!)
    cv.rect(7, 3, 80, 12, c("yellow", 3))
    cv.hline(8, 79, 3, c("yellow", 0))
    cv.hline(7, 80, 4, c("yellow", 5))
    cv.hline(6, 80, 5, c("yellow", 4))
    cv.rect(6, 9, 80, 12, c("orange", 3))
    # Longitudinal roof ribs
    cv.hline(8, 78, 7, c("yellow", 4))
    # Heavy oxidized rust patches across bus roof
    cv.ellipse_fill(18, 7, 7, 2.5, c("rooftile", 3))
    cv.ellipse_fill(19, 7, 4, 1.5, c("cha", 2))
    cv.ellipse_fill(52, 8, 8, 2.5, c("rooftile", 2))
    cv.ellipse_fill(71, 6, 5, 2.0, c("brick", 3))
    # Two propped roof escape hatches / lookout ports
    for hx in (26, 58):
        cv.outline_box(hx, 5, hx + 9, 10, c("kuro", 0), c("yellow", 1))
        cv.rect(hx + 1, 4, hx + 8, 6, c("white", 4))  # propped hatch lid
        cv.hline(hx + 1, hx + 8, 4, c("white", 6))
    # Makeshift corrugated scrap-metal sniper shield on roof front
    cv.rect(68, 2, 77, 6, c("steel", 3))
    cv.hline(68, 77, 2, c("steel", 5))
    cv.vline(71, 2, 6, c("steel", 1))
    cv.vline(74, 2, 6, c("steel", 1))

    # Bus Side Wall (x=5..81, y=11..25)
    cv.hline(5, 80, 11, c("yellow", 5))  # 3/4 roof-to-wall bevel highlight
    cv.rect(5, 12, 81, 25, c("yellow", 3))
    cv.rect(5, 19, 81, 25, c("orange", 3))
    cv.vline(5, 5, 25, c("yellow", 0))
    cv.hline(5, 81, 24, c("kuro", 0))
    # Classic black school-bus rub rails
    cv.hline(6, 80, 18, c("kuro", 1))
    cv.hline(6, 80, 21, c("kuro", 1))

    # 6 Fortified Bus Windows along y=12..18 (boarded wood, bolted steel slits, broken glass)
    win_specs = [
        (8, 17, "wood"),     # wooden planks
        (19, 28, "steel"),   # steel armor plate + slit
        (30, 39, "glass"),   # cracked broken glass
        (41, 50, "steel"),   # steel gun-port
        (52, 61, "wood"),    # X-boarded planks
        (63, 70, "glass"),   # broken glass
    ]
    for wx0, wx1, kind in win_specs:
        cv.outline_box(wx0, 12, wx1, 18, c("kuro", 0), c("kuro", 1))
        if kind == "wood":
            cv.rect(wx0 + 1, 13, wx1 - 1, 15, c("cedar", 4))
            cv.rect(wx0 + 1, 15, wx1 - 1, 17, c("wood", 4))
            cv.px(wx0 + 1, 14, c("kuro", 1))
            cv.px(wx1 - 2, 16, c("kuro", 1))
        elif kind == "steel":
            cv.rect(wx0 + 1, 12, wx1 - 1, 18, c("steel", 3))
            cv.hline(wx0 + 1, wx1 - 1, 12, c("steel", 5))
            cv.rect(wx0 + 2, 14, wx1 - 2, 16, c("kuro", 0))  # firing slit
        else:
            cv.rect(wx0 + 1, 13, wx0 + 4, 17, c("glass", 2))
            line(cv, wx0 + 1, 16, wx0 + 4, 13, c("glass", 5))
            cv.px(wx1 - 2, 16, c("glass", 4))

    # Welded Barricade Entry Door (x=72..78, y=12..24)
    cv.outline_box(72, 12, 79, 24, c("steel", 2), c("kuro", 1), hi=c("steel", 4))
    cv.rect(74, 14, 77, 18, c("red", 3))  # warning Keep-Out sign on door
    cv.hline(74, 77, 15, c("white", 5))

    # Sloped Windshield + Dog-Nose School Bus Engine Hood (x=79..92)
    for i in range(8):
        wy = 6 + i
        cv.hline(79 + i // 3, 82 + (i * 4) // 7, wy, c("glass", 2 if i % 2 else 4))
    # 3/4 Engine Hood Top Plane (x=81..91, y=13..18)
    cv.rect(81, 13, 91, 18, c("yellow", 4))
    cv.hline(81, 90, 13, c("yellow", 5))
    cv.rect(84, 14, 89, 17, c("rooftile", 3))  # rusted hood patch
    # Hood Side & Front Radiator Grille (x=81..92, y=18..25)
    cv.rect(81, 18, 92, 25, c("orange", 3))
    cv.rect(89, 17, 92, 24, c("kuro", 1))  # front grille
    for gy in (18, 20, 22):
        cv.px(90, gy, c("steel", 4))
    cv.px(89, 18, c("glass", 5))  # busted headlight
    cv.rect(89, 23, 93, 26, c("steel", 2))  # front bumper

    # Rear emergency door edge + ladder rungs on left (x=3..6)
    cv.rect(4, 13, 6, 24, c("rooftile", 3))
    cv.px(4, 21, c("red", 3))

    # Rust streaks down yellow bus body
    rust_speckle(cv, 6, 12, 88, 24, seed=29, density=4)

    # --- Wheel-less Cinderblock Supports & Sandbag Barricade Skirt ---
    # Empty dark wheel arches with rusted brake hub resting on 2-tier masonry cinderblocks!
    for wcx in (21, 71):
        cv.ellipse_fill(wcx, 24, 6.2, 5.2, c("kuro", 0))
        cv.ellipse_fill(wcx, 22, 2.2, 2.0, c("cha", 3))  # bare rusted wheel hub
        cv.px(wcx, 22, c("steel", 4))
        # Stacked concrete cinderblocks + wood shim under axle
        cv.outline_box(wcx - 5, 25, wcx + 5, 30, c("concrete", 2), c("concrete", 0), hi=c("concrete", 4))
        cv.vline(wcx, 25, 30, c("concrete", 0))  # 2-block seam
        cv.hline(wcx - 4, wcx + 4, 24, c("wood", 4))  # timber cribbing shim
        cv.px(wcx - 3, 27, c("kuro", 0))
        cv.px(wcx + 2, 27, c("kuro", 0))
    # Sandbag wall piled along center lower skirt (x=31..62, y=22..29)
    for sx in range(31, 58, 8):
        sandbag(cv, sx, 24, 9, 5, tone=sx)
    for sx in range(35, 55, 8):
        sandbag(cv, sx, 21, 9, 5, tone=sx + 1)

    return cv


# ---------------------------------------------------------------------------
# 3. wl-w12-wrecked-sedan (4x2 = 64x32, vehicle, urbanClass="car-side")
# ---------------------------------------------------------------------------

def make_wrecked_sedan() -> Canvas:
    cv = Canvas(4, 2)  # 64x32, body x=4..60 (56px length, strictly < 5x2 truck!)
    ground_shadow_band(cv, 4, 25, 60, 30)

    # Facing LEFT so open popped hood on left (x=5..22) reveals 3/4 engine bay clearly!
    # --- Open Engine Bay (x=6..22, y=13..24) ---
    cv.rect(6, 14, 23, 25, c("tile", 2))  # front fender lower panel
    cv.hline(6, 23, 24, c("kuro", 0))
    # 3/4 Dark Engine Compartment Cavity (x=7..22, y=12..18)
    cv.rect(7, 12, 22, 18, c("kuro", 0))
    cv.hline(7, 22, 12, c("steel", 2))
    # Rusted V6 engine block, air filter, battery & radiator inside bay
    cv.rect(12, 13, 18, 17, c("cha", 3))      # rusted engine block
    cv.hline(12, 18, 13, c("steel", 4))       # valve cover
    cv.ellipse_fill(15, 14, 2.0, 1.3, c("kuro", 2))  # round air cleaner
    cv.rect(8, 13, 10, 17, c("steel", 3))     # front radiator core
    cv.rect(18, 14, 21, 16, c("blue", 3))     # old battery
    cv.px(11, 15, c("orange", 3))             # tangled hose

    # --- Popped-Open Raised Hood Lid (보닛 열림, x=8..23, y=3..12) ---
    for i in range(13):
        hx = 9 + i
        hy0 = 3 + (i * 6) // 12
        hy1 = hy0 + 4
        cv.vline(hx, hy0, hy1, c("tile", 4 if i < 7 else 3))
        cv.px(hx, hy0, c("tile", 1))
        cv.px(hx, hy1 - 1, c("rooftile", 2 if i % 3 == 0 else 3))
    # Prop rod holding hood open
    line(cv, 11, 6, 11, 14, c("steel", 5))

    # --- Cabin Roof 3/4 Top Plane (x=25..44, y=6..13 = 7px tall) & Trunk Top (x=46..58, y=12..17) ---
    cv.rect(26, 6, 44, 13, c("tile", 4))
    cv.hline(27, 43, 6, c("tile", 1))
    cv.hline(26, 44, 7, c("tile", 5))
    # Oxidized sunburn/rust patch on roof
    cv.ellipse_fill(35, 9, 5, 2.2, c("rooftile", 3))
    cv.ellipse_fill(36, 9, 2.5, 1.2, c("cha", 2))

    # Sloped shattered windshield (x=21..27, y=7..15) & rear window (x=43..48, y=8..15)
    for i in range(8):
        wy = 7 + i
        cv.hline(25 - i // 2, 27 - i // 3, wy, c("kuro", 0))
        if i in (1, 2, 6):
            cv.px(25 - i // 2, wy, c("glass", 5))  # jagged glass shard
    for i in range(7):
        wy = 8 + i
        cv.hline(43 + i // 2, 46 + i // 2, wy, c("kuro", 1))
        if i in (1, 5):
            cv.px(45 + i // 2, wy, c("glass", 4))

    # 3/4 Trunk Lid Top Plane (x=47..58, y=12..17)
    cv.rect(47, 12, 58, 17, c("tile", 3))
    cv.hline(47, 57, 12, c("tile", 5))
    cv.rect(51, 13, 56, 16, c("cha", 3))  # rusted trunk patch

    # Gutted Side Windows (x=26..44, y=12..17)
    cv.outline_box(25, 12, 45, 18, c("kuro", 0), c("tile", 1))
    cv.vline(35, 12, 18, c("tile", 2))  # B-pillar
    cv.rect(30, 14, 34, 17, c("wood", 3))  # torn brown seat inside
    cv.px(27, 13, c("glass", 5))
    cv.px(28, 13, c("glass", 4))
    cv.px(42, 16, c("glass", 4))

    # Side Doors & Rear Quarter Panel (x=22..59, y=17..25)
    cv.hline(22, 58, 17, c("tile", 5))
    cv.rect(22, 18, 59, 25, c("tile", 2))
    cv.vline(35, 18, 24, c("tile", 0))  # door seam
    cv.vline(24, 18, 24, c("tile", 0))
    cv.hline(5, 59, 24, c("kuro", 0))
    # Dented rusted door & rear taillight + bumper
    cv.rect(26, 19, 34, 23, c("rooftile", 2))
    cv.rect(37, 20, 43, 24, c("cha", 2))
    cv.rect(57, 17, 59, 21, c("red", 3))
    cv.rect(57, 22, 60, 25, c("steel", 2))
    cv.rect(4, 21, 8, 25, c("steel", 2))  # sagging front bumper
    rust_speckle(cv, 8, 15, 57, 24, seed=7, density=4)

    # Missing front wheel -> rusted brake rotor resting on concrete bricks (cx=15, cy=25)
    cv.ellipse_fill(15, 24, 5.0, 4.5, c("kuro", 0))
    cv.outline_box(11, 25, 19, 29, c("concrete", 2), c("concrete", 0), hi=c("concrete", 4))
    cv.vline(15, 25, 29, c("concrete", 0))
    cv.ellipse_fill(15, 22.5, 2.6, 2.5, c("cha", 3))  # rusted brake disc
    cv.px(15, 22, c("steel", 4))

    # Flat/deflated rear tire (cx=47, cy=25)
    cv.ellipse_fill(47, 24, 5.5, 4.8, c("kuro", 0))
    cv.ellipse_fill(47, 25, 4.8, 3.6, c("kuro", 1))
    cv.rect(42, 26, 52, 29, c("kuro", 1))  # flat bottom bulge
    cv.ellipse_fill(47, 25, 2.4, 2.0, c("steel", 3))
    return cv


# ---------------------------------------------------------------------------
# 4. wl-w12-sniper-watchtower (3x5 = 48x80, structure)
# ---------------------------------------------------------------------------

def make_sniper_watchtower() -> Canvas:
    cv = Canvas(3, 5)  # 48x80
    ground_shadow_band(cv, 5, 72, 44, 79)

    # --- Rear Steel Scaffolding Posts & Cross-Braces (drawn first for true 3D depth) ---
    for rx in (13, 33):
        cv.rect(rx, 28, rx + 2, 73, c("steel", 1))
        cv.vline(rx, 28, 73, c("kuro", 1))
    # Rear X-braces
    line(cv, 14, 34, 33, 49, c("kuro", 2))
    line(cv, 33, 34, 14, 49, c("kuro", 2))
    line(cv, 14, 51, 33, 66, c("kuro", 2))
    line(cv, 33, 51, 14, 66, c("kuro", 2))

    # --- Wooden Access Ladder (x=20..27, y=34..75) ---
    cv.rect(20, 34, 22, 75, c("wood", 2))
    cv.vline(20, 34, 75, c("cedar", 4))
    cv.rect(26, 34, 28, 75, c("wood", 2))
    cv.vline(26, 34, 75, c("cedar", 4))
    for ry in range(38, 74, 5):
        cv.hline(21, 27, ry, c("cedar", 5))
        cv.hline(21, 27, ry + 1, c("wood", 1))

    # --- Front Steel Angle-Iron Scaffolding Legs & X-Bracing (x=8..40, y=33..76) ---
    for fx in (8, 37):
        cv.rect(fx, 16, fx + 3, 76, c("steel", 2))
        cv.vline(fx, 16, 76, c("kuro", 0))
        cv.vline(fx + 1, 16, 76, c("steel", 4))
        rust_speckle(cv, fx, 30, fx + 3, 74, seed=fx, density=3)
    # Horizontal girders at y=34, y=50, y=64
    for gy in (34, 50, 64):
        cv.rect(8, gy, 40, gy + 3, c("steel", 2))
        cv.hline(8, 40, gy, c("steel", 4))
        cv.hline(8, 40, gy + 2, c("kuro", 0))
    # Front steel X-braces
    line(cv, 10, 36, 37, 50, c("steel", 3))
    line(cv, 10, 37, 37, 51, c("kuro", 1))
    line(cv, 37, 36, 10, 50, c("steel", 3))
    line(cv, 10, 52, 37, 64, c("steel", 3))
    line(cv, 37, 52, 10, 64, c("steel", 3))

    # Concrete Footing Pads + Ballast Sandbags at Base
    cv.outline_box(5, 72, 14, 78, c("concrete", 3), c("concrete", 0), hi=c("concrete", 5))
    cv.outline_box(34, 72, 43, 78, c("concrete", 3), c("concrete", 0), hi=c("concrete", 5))
    sandbag(cv, 12, 72, 9, 5, tone=0)
    sandbag(cv, 28, 72, 9, 5, tone=1)

    # --- Elevated Sniper Nest Deck & Sandbag Parapet (y=19..35) ---
    # 3/4 Interior Wooden Deck Floor (visible behind front sandbags: y=19..26)
    cv.rect(9, 19, 39, 27, c("wood", 3))
    for py in (20, 23, 25):
        cv.hline(9, 39, py, c("wood", 2))
    # Olive ammo crate inside platform + sniper rifle barrel resting over front sandbags
    cv.outline_box(12, 20, 19, 25, c("moss", 2), c("moss", 0), hi=c("moss", 4))
    # Side sandbags (left & right walls in 3/4)
    sandbag(cv, 6, 20, 7, 5, tone=1)
    sandbag(cv, 35, 20, 7, 5, tone=0)
    # 2 staggered courses of front sandbag parapet (y=24..33)
    for sx in (6, 15, 24, 33):
        sandbag(cv, sx, 28, 9, 5, tone=sx)
    for sx in (8, 17, 26, 33):
        sandbag(cv, sx, 24, 9, 5, tone=sx + 1)
    # Sniper rifle barrel + scope jutting over center sandbag!
    line(cv, 22, 23, 29, 29, c("kuro", 0))
    line(cv, 22, 22, 29, 28, c("steel", 4))
    cv.rect(21, 21, 25, 23, c("steel", 2))  # scope

    # Heavy timber deck rim below sandbags (y=32..35)
    cv.outline_box(6, 32, 42, 36, c("wood", 3), c("wood", 0), hi=c("cedar", 4))

    # --- 3/4 Sloped Corrugated Tin Canopy Roof (x=4..44, y=3..17) ---
    for y in range(4, 16):
        spread = (y - 4) // 4  # slight 3/4 trapezoid perspective flare toward front!
        rx0, rx1 = 7 - spread, 41 + spread
        for x in range(rx0, rx1):
            rib = (x - 5) % 3
            in_rust = (14 <= x < 25 and 6 <= y < 14)
            if y == 4 or x == rx0 or x == rx1 - 1:
                col = c("kuro", 1)
            elif y == 5:
                col = c("steel", 5) if not in_rust else c("rooftile", 4)
            elif in_rust:
                col = c("rooftile", 3) if rib == 0 else c("cha", 2)
            else:
                col = c("steel", 4 if rib == 0 else (3 if rib == 1 else 2))
            cv.px(x, y, col)
    cv.hline(4, 44, 15, c("steel", 5))  # front drip lip
    cv.hline(4, 44, 16, c("kuro", 0))

    # Tattered red wind-flag & short antenna on top-left corner
    cv.vline(8, 1, 6, c("steel", 4))
    cv.rect(9, 1, 15, 4, c("red", 3))
    cv.hline(9, 14, 1, c("red", 4))
    cv.px(15, 2, c("red", 2))

    # --- Mounted Swivel Searchlight (서치라이트) on Front-Right Corner (x=34..45, y=13..22) ---
    cv.rect(35, 14, 43, 21, c("steel", 2))
    cv.outline_box(35, 14, 43, 21, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    # Bright 3/4 glowing yellow-white searchlight lens facing front-right!
    cv.ellipse_fill(41, 17.5, 2.5, 3.0, c("yellow", 4))
    cv.ellipse_fill(41, 17.5, 1.5, 2.0, c("yellow", 5))
    cv.px(41, 17, c("white", 6))
    # Power cord looping down leg
    line(cv, 38, 21, 39, 31, c("kuro", 1))
    return cv


# ---------------------------------------------------------------------------
# 5. wl-w12-rad-hazard-drums (3x2 = 48x32, prop)
# ---------------------------------------------------------------------------

def _upright_rad_drum(cv: Canvas, x: int, y: int, leaking: bool = False) -> None:
    """14x20 3/4 upright 55-gallon yellow radiation drum (7px 3/4 top ellipse = 35%!)."""
    # Body cylinder (x..x+14, y+3..y+19)
    cv.rect(x + 1, y + 3, x + 13, y + 19, c("yellow", 3))
    cv.vline(x, y + 4, y + 18, c("yellow", 0))
    cv.vline(x + 13, y + 4, y + 18, c("yellow", 0))
    # Cylindrical left highlight & right shadow
    cv.rect(x + 2, y + 4, x + 5, y + 18, c("yellow", 4))
    cv.rect(x + 10, y + 4, x + 13, y + 18, c("orange", 2))
    cv.hline(x + 2, x + 12, y + 19, c("yellow", 0))
    # Rolling hoops
    for hy in (y + 9, y + 14):
        cv.hline(x + 1, x + 13, hy, c("yellow", 5))
        cv.hline(x + 1, x + 13, hy + 1, c("yellow", 1))
    # 3/4 Elliptical Top Rim & Lid (y..y+6)
    cv.ellipse_fill(x + 6.5, y + 3.2, 6.5, 3.2, c("yellow", 0))
    cv.ellipse_fill(x + 6.5, y + 3.2, 5.5, 2.3, c("yellow", 4))
    cv.ellipse_fill(x + 6.0, y + 3.0, 4.2, 1.5, c("yellow", 5))
    # Bung plugs on lid
    cv.rect(x + 4, y + 2, x + 6, y + 4, c("kuro", 1))
    cv.px(x + 9, y + 3, c("steel", 3))
    # Rust spots
    cv.rect(x + 2, y + 15, x + 5, y + 18, c("rooftile", 2))
    # Crisp Black Radiation Trefoil Emblem (삼엽 표식) on bright yellow placard (y+10..y+14)
    cx, cy = x + 6, y + 12
    cv.rect(cx - 2, cy - 2, cx + 3, cy + 2, c("yellow", 5))
    cv.px(cx - 2, cy - 1, c("kuro", 0))
    cv.px(cx - 1, cy - 1, c("kuro", 0))
    cv.px(cx + 1, cy - 1, c("kuro", 0))
    cv.px(cx + 2, cy - 1, c("kuro", 0))
    cv.px(cx, cy + 1, c("kuro", 0))
    cv.px(cx, cy, c("orange", 4))
    # Optional green toxic ooze streak
    if leaking:
        cv.vline(x + 8, y + 5, y + 17, c("foliage", 5))
        cv.vline(x + 9, y + 8, y + 18, c("green", 5))
        cv.px(x + 8, y + 4, c("yellow", 5))


def make_rad_hazard_drums() -> Canvas:
    cv = Canvas(3, 2)  # 48x32
    ground_shadow_band(cv, 3, 23, 44, 30)

    # Glowing Radioactive Green Sludge Puddle (x=14..46, y=20..30)
    cv.ellipse_fill(30, 25.5, 15.5, 4.5, c("foliage", 1))
    cv.ellipse_fill(30, 25.5, 14.0, 3.6, c("foliage", 3))
    cv.ellipse_fill(31, 25.2, 11.0, 2.7, c("foliage", 5))
    cv.ellipse_fill(32, 25.0, 7.5, 1.8, c("green", 5))
    # Bright glowing bubbles in puddle
    for bx, by in ((24, 25), (30, 24), (36, 26), (40, 25)):
        cv.px(bx, by, c("yellow", 5))
        cv.px(bx + 1, by, c("green", 5))

    # Back-center upright drum (x=15..29, y=2..22)
    _upright_rad_drum(cv, 15, 2, leaking=False)
    # Back-left upright drum (x=3..17, y=5..25)
    _upright_rad_drum(cv, 3, 5, leaking=False)
    # Front-left cracked leaking upright drum (x=9..23, y=9..29)
    _upright_rad_drum(cv, 9, 9, leaking=True)

    # Tipped Horizontal Leaking Drum on Right (x=24..43, y=13..25)
    cv.rect(25, 14, 41, 24, c("yellow", 3))
    cv.hline(25, 41, 14, c("yellow", 0))
    cv.hline(25, 41, 15, c("yellow", 5))
    cv.hline(25, 41, 16, c("yellow", 4))
    cv.hline(25, 41, 21, c("orange", 2))
    cv.hline(25, 41, 23, c("yellow", 0))
    # Hoops & rust on tipped drum
    cv.vline(30, 15, 23, c("yellow", 5))
    cv.vline(35, 15, 23, c("yellow", 1))
    cv.rect(26, 18, 30, 22, c("rooftile", 3))
    # Open 3/4 mouth on right end (cx=41, cy=19) gushing toxic green slime!
    cv.ellipse_fill(41, 19, 2.8, 4.8, c("yellow", 0))
    cv.ellipse_fill(41, 19, 1.8, 3.8, c("kuro", 0))
    cv.rect(39, 19, 43, 25, c("foliage", 5))
    cv.vline(41, 20, 26, c("green", 5))
    cv.px(41, 21, c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 6. wl-w12-burn-barrel-camp (3x2 = 48x32, prop)
# ---------------------------------------------------------------------------

def make_burn_barrel_camp() -> Canvas:
    cv = Canvas(3, 2)  # 48x32
    # Warm soot & contact shadow across camp footprint
    ground_shadow_band(cv, 2, 23, 46, 30)
    cv.ellipse_fill(22, 27, 9, 2.5, c("soil", 1))

    # --- Left: Stacked Scrap Tires (폐타이어, x=2..15, y=15..28) ---
    # Bottom tire
    cv.ellipse_fill(8.5, 24.5, 6.2, 3.5, c("kuro", 0))
    cv.ellipse_fill(8.5, 23.5, 6.0, 3.2, c("kuro", 2))
    cv.ellipse_fill(8.5, 23.0, 5.2, 2.4, c("kuro", 3))
    cv.ellipse_fill(8.5, 23.0, 2.6, 1.2, c("kuro", 0))
    # Top slightly offset tire
    cv.ellipse_fill(9.5, 20.0, 5.8, 3.2, c("kuro", 0))
    cv.ellipse_fill(9.5, 19.0, 5.6, 3.0, c("kuro", 2))
    cv.ellipse_fill(9.5, 18.5, 4.8, 2.2, c("asphalt", 3))
    cv.ellipse_fill(9.5, 18.5, 2.4, 1.1, c("kuro", 0))
    for tx in (5, 8, 11, 13):
        cv.px(tx, 21, c("kuro", 1))

    # --- Center: Blazing Rusted Burn Barrel (드럼통 화로, x=15..29, y=9..28) ---
    cv.rect(16, 11, 28, 27, c("cha", 2))
    cv.vline(15, 12, 26, c("cha", 0))
    cv.vline(28, 12, 26, c("cha", 0))
    cv.rect(17, 12, 20, 26, c("rooftile", 3))
    cv.rect(25, 12, 28, 26, c("kuro", 1))
    cv.hline(16, 28, 27, c("kuro", 0))
    # Barrel hoops
    for hy in (16, 22):
        cv.hline(16, 28, hy, c("cha", 4))
        cv.hline(16, 28, hy + 1, c("kuro", 1))
    # Glowing air-vent holes punched into drum sides!
    for vx, vy in ((18, 14), (22, 15), (25, 14), (17, 19), (21, 19), (24, 20), (19, 24), (23, 24)):
        cv.px(vx, vy, c("yellow", 5) if (vx + vy) % 2 == 0 else c("orange", 4))
        cv.px(vx + 1, vy, c("red", 3))

    # 3/4 Open Top Rim of Burn Barrel (cx=22, cy=11) glowing hot inside
    cv.ellipse_fill(22, 11.2, 6.5, 2.8, c("kuro", 1))
    cv.ellipse_fill(22, 11.2, 5.2, 2.0, c("red", 3))
    cv.ellipse_fill(22, 11.2, 4.0, 1.4, c("orange", 5))

    # Roaring Asymmetric Multi-Tongued Pixel Fire & Sparks rising above barrel (y=1..12)
    flame_cols = [
        (17, 8, 11, "red", 3), (18, 5, 11, "red", 4), (19, 3, 12, "orange", 4),
        (20, 4, 12, "orange", 5), (21, 1, 12, "yellow", 4), (22, 2, 12, "yellow", 5),
        (23, 5, 12, "orange", 5), (24, 3, 12, "yellow", 4), (25, 4, 11, "orange", 4),
        (26, 7, 11, "red", 3),
    ]
    for fx, fy0, fy1, rmp, idx in flame_cols:
        cv.vline(fx, fy0, fy1, c(rmp, idx))
    # White-hot core & dancing flame tips + sparks
    cv.rect(20, 8, 24, 11, c("cream", 6))
    cv.px(21, 6, c("yellow", 5))
    cv.px(24, 2, c("red", 4))
    cv.px(18, 2, c("orange", 5))  # floating spark
    cv.px(26, 1, c("yellow", 5))  # floating spark

    # --- Right: Cinderblock & Wooden Plank Bench (나무 판자 걸상, x=29..46, y=17..28) ---
    # Two concrete cinderblock legs
    cv.outline_box(30, 21, 35, 28, c("concrete", 3), c("concrete", 0), hi=c("concrete", 4))
    cv.outline_box(40, 22, 45, 29, c("concrete", 2), c("concrete", 0), hi=c("concrete", 4))
    cv.px(32, 25, c("kuro", 1))
    cv.px(42, 26, c("kuro", 1))
    # Slanted/3/4 weathered plank top (x=29..46, y=18..23)
    cv.rect(29, 18, 46, 22, c("cedar", 4))
    cv.hline(29, 46, 18, c("wood", 1))
    cv.hline(30, 45, 19, c("cedar", 5))  # warm firelit left/top edge!
    cv.hline(29, 46, 21, c("wood", 3))
    cv.hline(29, 46, 22, c("wood", 0))
    # Tin ration mug sitting on the plank
    cv.outline_box(39, 15, 43, 19, c("steel", 4), c("kuro", 1), hi=c("steel", 6))
    return cv


# ---------------------------------------------------------------------------
# 7. wl-w12-sandbag-mg-nest (4x2 = 64x32, structure)
# ---------------------------------------------------------------------------

def make_sandbag_mg_nest() -> Canvas:
    cv = Canvas(4, 2)  # 64x32
    ground_shadow_band(cv, 3, 22, 61, 30)

    # --- Recessed Dirt Pit & Rear Sandbag Wings (y=6..20) ---
    cv.ellipse_fill(32, 14, 21, 7, c("soil", 1))
    cv.ellipse_fill(32, 13, 18, 5, c("earth", 1))
    # Olive ammo boxes stacked inside pit on left
    cv.outline_box(16, 9, 24, 15, c("moss", 2), c("moss", 0), hi=c("moss", 4))
    cv.hline(17, 23, 11, c("yellow", 3))

    # Left & Right curved wing sandbags (3/4 semicircle)
    for wy in (7, 10, 13):
        sandbag(cv, 7 + (13 - wy) // 2, wy, 9, 5, tone=wy)
        sandbag(cv, 47 - (13 - wy) // 2, wy, 9, 5, tone=wy + 1)

    # --- Front Curved 3-Course Sandbag Wall (x=10..54, y=12..24) ---
    # Bottom course
    for sx in range(10, 50, 8):
        sandbag(cv, sx, 19, 9, 5, tone=sx)
    # Middle course
    for sx in range(12, 48, 8):
        sandbag(cv, sx, 16, 9, 5, tone=sx + 1)
    # Top parapet course (leaving a shallow MG firing embrasure at x=28..36)
    for sx in (11, 19, 36, 44):
        sandbag(cv, sx, 13, 9, 5, tone=sx)

    # --- Heavy Tripod Machine Gun Mounted at Center Embrasure (x=25..40, y=3..20) ---
    # Rear tripod legs + spade grips inside pit
    line(cv, 29, 8, 25, 12, c("kuro", 1))
    line(cv, 33, 8, 37, 12, c("kuro", 1))
    cv.rect(28, 5, 34, 7, c("wood", 2))  # spade handles
    # Heavy receiver box (x=28..34, y=7..14)
    cv.outline_box(28, 7, 35, 14, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    # Brass ammunition belt feeding from left ammo can!
    for bx in range(23, 29):
        cv.px(bx, 10 + (bx % 2), c("yellow", 4))
        cv.px(bx, 11 + (bx % 2), c("orange", 3))
    # Perforated cooling jacket & long heavy barrel pointing forward-down/right
    cv.rect(30, 13, 34, 19, c("kuro", 1))
    cv.vline(31, 13, 19, c("steel", 4))
    cv.px(32, 15, c("kuro", 0))
    cv.px(32, 17, c("kuro", 0))
    cv.rect(31, 19, 33, 23, c("steel", 3))
    cv.px(31, 22, c("steel", 5))  # muzzle flash-hider

    # --- Front Barbed-Wire / Concertina Razor-Wire Barricade (x=3..61, y=21..30) ---
    # Wooden X-stakes anchoring the wire coils
    for wx in (6, 24, 40, 56):
        line(cv, wx - 2, 22, wx + 2, 29, c("wood", 3))
        line(cv, wx + 2, 22, wx - 2, 29, c("cedar", 4))
    # Overlapping elliptical concertina wire loops across the front
    for cx in range(8, 58, 5):
        for a in range(0, 360, 35):
            rad = math.radians(a)
            px = int(round(cx + 3.2 * math.cos(rad)))
            py = int(round(26 + 3.0 * math.sin(rad)))
            col = c("steel", 5) if math.sin(rad) < 0 else c("kuro", 2)
            cv.px(px, py, col)
        # Sharp glinting razor barbs
        cv.px(cx - 1, 23, c("white", 5))
        cv.px(cx + 2, 25, c("steel", 6))
    return cv


# ---------------------------------------------------------------------------
# 8. wl-w12-salvage-market-stall (4x3 = 64x48, prop)
# ---------------------------------------------------------------------------

def make_salvage_market_stall() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    ground_shadow_band(cv, 3, 41, 61, 47)

    # Rear support poles & hanging backdrop clutter (drawn behind counter & awning)
    for rx in (10, 52):
        cv.rect(rx, 14, rx + 2, 34, c("wood", 1))
    # Dark shaded stall interior
    cv.rect(9, 17, 54, 28, c("kuro", 1))
    # Hanging hoses, saw blade & glowing yellow lantern under awning
    cv.ellipse_fill(19, 21, 2.5, 2.5, c("steel", 3))
    cv.px(19, 21, c("kuro", 0))
    cv.outline_box(30, 18, 34, 23, c("yellow", 4), c("orange", 2), hi=c("yellow", 5))
    cv.px(32, 20, c("white", 6))
    line(cv, 43, 18, 45, 24, c("cha", 3))

    # --- 3/4 Counter Table & Corrugated Front Skirt (x=7..56, y=25..44) ---
    # Broad 3/4 Countertop Surface (y=25..33, 8px deep!)
    cv.rect(7, 25, 56, 33, c("cedar", 3))
    cv.hline(7, 56, 25, c("wood", 1))
    cv.hline(8, 55, 26, c("cedar", 4))
    cv.hline(8, 55, 29, c("wood", 3))
    cv.hline(7, 56, 32, c("cedar", 5))  # bright front table lip

    # Front Corrugated Scrap-Metal Skirt (y=33..44)
    cv.outline_box(7, 33, 56, 44, c("steel", 2), c("kuro", 0))
    for sx in range(9, 54, 3):
        cv.vline(sx, 34, 43, c("steel", 4 if (sx // 3) % 2 == 0 else 1))
    # Rusted patch + painted wooden barter sign ("TRADE" motif) on front skirt
    cv.rect(10, 35, 19, 42, c("rooftile", 2))
    cv.outline_box(23, 35, 41, 42, c("wood", 4), c("wood", 1), hi=c("cedar", 5))
    for gx in (26, 29, 32, 35, 38):
        cv.vline(gx, 37, 40, c("cream", 5))
    cv.hline(25, 39, 37, c("orange", 4))

    # --- Wares Displayed on the 3/4 Countertop ---
    # 1) Left: Two Surplus Gas Masks (방독면, x=10..22, y=23..31)
    for gx in (10, 16):
        cv.ellipse_fill(gx + 2.5, 26.5, 2.8, 3.0, c("moss", 2))
        cv.px(gx + 1, 26, c("glass", 5))  # left goggle lens
        cv.px(gx + 4, 26, c("glass", 4))  # right goggle lens
        cv.rect(gx + 2, 28, gx + 4, 31, c("steel", 3))  # snout filter canister
        cv.px(gx + 2, 30, c("kuro", 1))
    # 2) Center: Scrap Gears, Pipe Wrench & Car Battery (고철 부품, x=23..39, y=24..31)
    cv.outline_box(24, 25, 31, 30, c("kuro", 2), c("kuro", 0), hi=c("blue", 4))
    cv.px(25, 25, c("red", 4))   # + terminal
    cv.px(29, 25, c("steel", 5)) # - terminal
    cv.ellipse_fill(35, 28, 3.0, 2.2, c("steel", 4))  # steel cogwheel
    cv.px(35, 28, c("kuro", 1))
    line(cv, 32, 30, 38, 25, c("rooftile", 4))  # red pipe wrench
    # 3) Right: Stacked Tin Ration Cans (통조림, x=41..54, y=22..31)
    cans = [(41, 26, "red"), (45, 26, "yellow"), (49, 26, "teal"), (43, 22, "orange"), (47, 22, "blue")]
    for cx, cy, lbl in cans:
        cv.rect(cx, cy, cx + 4, cy + 5, c(lbl, 3))
        cv.hline(cx, cx + 4, cy, c("steel", 5))      # shiny tin lid
        cv.hline(cx, cx + 4, cy + 4, c("kuro", 1))
        cv.px(cx + 1, cy + 2, c("white", 5))

    # Front Support Poles (drawn in front of counter corners)
    for fx in (6, 55):
        cv.rect(fx, 15, fx + 2, 45, c("wood", 3))
        cv.vline(fx, 15, 45, c("cedar", 4))

    # Side Clutter: Red Jerrycan on left (x=2..6, y=35..44) & Spare Tire on right (x=57..62, y=34..44)
    cv.outline_box(2, 35, 7, 44, c("red", 2), c("red", 0), hi=c("red", 4))
    cv.px(4, 38, c("orange", 4))
    cv.ellipse_fill(59, 39, 2.8, 4.8, c("kuro", 1))
    cv.ellipse_fill(59, 39, 1.4, 2.5, c("steel", 3))

    # --- 3/4 Patchwork Sloped Tarp Awning (천막, x=4..60, y=2..20) ---
    for y in range(3, 17):
        t = (y - 3) / 13.0
        x0 = int(round(8 - 4 * t))
        x1 = int(round(56 + 4 * t))
        for x in range(x0, x1):
            # 3 stitched tarp patches: khaki canvas, faded blue tarp, rust-red patch
            if x < 24:
                rmp, idx = "straw", 4 if y < 9 else 3
            elif x < 42:
                rmp, idx = "tile", 4 if y < 10 else 3
            else:
                rmp, idx = "brick", 4 if y < 9 else 3
            if x in (24, 42) or y == 10:
                col = c("wood", 2)  # stitched seam
            elif x == x0 or x == x1 - 1 or y == 3:
                col = c(rmp, 1)
            else:
                col = c(rmp, idx)
            cv.px(x, y, col)
    # Sunlit upper-left highlights + ragged scalloped valance along y=17..20
    cv.hline(9, 23, 4, c("straw", 5))
    cv.hline(25, 41, 4, c("tile", 5))
    for x in range(4, 60):
        drop = 2 + ((x * 5) % 3)
        rmp = "straw" if x < 24 else ("tile" if x < 42 else "brick")
        cv.vline(x, 17, 17 + drop, c(rmp, 2))
        cv.px(x, 17 + drop, c("kuro", 0))
    return cv


# ---------------------------------------------------------------------------
# 9. wl-w12-mutant-egg-cluster (3x3 = 48x48, organic)
# ---------------------------------------------------------------------------

def _mutant_egg(cv: Canvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """3/4 ovoid bioluminescent mutant egg: bruised purple calyx + glowing cyan-teal crown."""
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / max(1.0, float(rx))
            # Slightly tapered top ovoid
            taper = 0.82 if y < cy else 1.08
            dn = (nx / taper) ** 2 + ((y - cy) / max(1.0, float(ry))) ** 2
            if dn <= 1.0:
                v = (y - (cy - ry)) / max(1.0, float(2 * ry))  # 0=top, 1=bottom
                light = -0.35 * nx - 0.55 * ((y - cy) / max(1.0, float(ry)))
                if dn > 0.82:
                    col = c("ink", 0) if v > 0.5 else c("teal", 1)
                elif v < 0.58:
                    # Translucent bioluminescent cyan-teal upper sac
                    if dn < 0.22 and v > 0.22:
                        col = c("yellow", 5) if light > 0 else c("green", 5)  # glowing inner embryo!
                    elif light > 0.22:
                        col = c("teal", 5)
                    elif light > -0.05:
                        col = c("teal", 4)
                    else:
                        col = c("teal", 2)
                else:
                    # Fleshy purple-crimson lower calyx gripping the nest
                    if light > 0.05:
                        col = c("pink", 3)
                    elif light > -0.2:
                        col = c("pink", 2)
                    else:
                        col = c("ink", 1)
                cv.px(x, y, col)
    # Specular wet slime glint on upper-left
    cv.px(cx - max(1, rx // 3), cy - max(1, ry // 2), c("white", 6))


def make_mutant_egg_cluster() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # --- Creeping Purple Biomass & Mucus Tendrils (multi-lobed, never a smooth circle!) ---
    lobes = [
        (24, 30, 17, 11), (13, 33, 9, 6), (36, 32, 9, 6),
        (16, 23, 10, 7), (33, 24, 10, 7), (24, 39, 11, 5),
    ]
    for lx, ly, lrx, lry in lobes:
        cv.ellipse_fill(lx, ly + 1, lrx + 1, lry + 1, c("ink", 0))
        cv.ellipse_fill(lx, ly, lrx, lry, c("ink", 1))
        cv.ellipse_fill(lx - 1, ly - 1, lrx - 2, lry - 2, c("pink", 1))
    # Creeping organic tendrils reaching outward
    tendrils = [
        (10, 35, 3, 39), (14, 38, 9, 45), (25, 41, 23, 46),
        (35, 37, 43, 42), (39, 29, 45, 27), (9, 26, 3, 24),
    ]
    for x0, y0, x1, y1 in tendrils:
        line(cv, x0, y0, x1, y1, c("ink", 1))
        line(cv, x0, y0 - 1, (x0 + x1) // 2, (y0 + y1) // 2 - 1, c("pink", 2))

    # Slick bioluminescent teal mucus pools between eggs
    cv.ellipse_fill(24, 33, 11, 5, c("teal", 1))
    cv.ellipse_fill(25, 34, 8, 3.5, c("teal", 3))
    cv.ellipse_fill(28, 37, 5, 2.2, c("teal", 4))

    # --- Cluster of 5 Intact Glowing Eggs (back-to-front painter's order) ---
    _mutant_egg(cv, 16, 17, 5, 7)
    _mutant_egg(cv, 33, 18, 5, 7)
    _mutant_egg(cv, 24, 21, 7, 10)   # Large central queen egg
    _mutant_egg(cv, 12, 28, 5, 7)
    _mutant_egg(cv, 36, 27, 5, 7)

    # --- Front-Center Ruptured / Hatched Egg Oozing Bright Slime (cx=25, cy=35) ---
    cv.ellipse_fill(25, 36, 6.5, 4.5, c("ink", 0))
    cv.ellipse_fill(25, 35, 5.5, 3.8, c("pink", 2))
    cv.ellipse_fill(25, 34, 3.8, 2.4, c("ink", 0))  # dark open interior
    # Curled fleshy petals around ruptured rim
    for px, py in ((20, 33), (22, 31), (28, 31), (30, 33), (21, 36), (29, 36)):
        cv.rect(px, py, px + 2, py + 2, c("pink", 3))
    # Glowing cyan-green slime spilling forward from ruptured egg
    cv.ellipse_fill(25, 35, 2.5, 1.5, c("teal", 5))
    cv.rect(24, 36, 27, 42, c("teal", 4))
    cv.vline(25, 35, 41, c("green", 5))
    cv.px(25, 35, c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 10. wl-w12-siren-radio-mast (2x5 = 32x80, prop)
# ---------------------------------------------------------------------------

def make_siren_radio_mast() -> Canvas:
    cv = Canvas(2, 5)  # 32x80
    ground_shadow_band(cv, 3, 73, 29, 79)

    # --- Base Concrete Plinth & Weatherproof Shortwave Radio Box (y=60..76) ---
    # Concrete footing pad with 3/4 top plane
    cv.outline_box(4, 68, 28, 76, c("concrete", 3), c("concrete", 0), hi=c("concrete", 5))
    cv.rect(5, 68, 27, 71, c("concrete", 4))
    # Olive-drab & steel shortwave transmitter cabinet (x=6..21, y=58..69)
    cv.outline_box(6, 58, 21, 69, c("moss", 2), c("kuro", 0))
    cv.rect(7, 58, 20, 62, c("moss", 4))  # 3/4 cabinet top lid
    cv.outline_box(8, 63, 14, 67, c("cream", 5), c("kuro", 1))  # analog meter dial
    cv.px(11, 65, c("red", 3))
    cv.px(16, 64, c("green", 5))  # active power LED
    cv.px(18, 64, c("orange", 4))

    # --- Tapered 3D Steel Lattice Mast (y=13..68) ---
    for y in range(13, 68):
        t = (y - 13) / 55.0  # 0=top, 1=bottom
        xl = int(round(13 - 4 * t))
        xr = int(round(18 + 5 * t))
        # Rear darker chord in center-right for 3/4 depth
        xm = (xl + xr) // 2 + 1
        cv.px(xm, y, c("steel", 1))
        # Diagonal lattice Z-bracing
        phase = (y - 13) % 8
        bx = int(round(xl + (xr - xl) * (phase / 7.0 if ((y - 13) // 8) % 2 == 0 else (1.0 - phase / 7.0))))
        cv.px(bx, y, c("steel", 3))
        if phase == 0:
            cv.hline(xl, xr + 1, y, c("steel", 3))
        # Main left (sunlit) & right (rusted/shaded) steel chords
        cv.px(xl, y, c("kuro", 0))
        cv.px(xl + 1, y, c("steel", 4 if y % 7 != 0 else 2))
        cv.px(xr, y, c("cha", 3) if (y // 5) % 3 == 0 else c("steel", 2))
        cv.px(xr + 1, y, c("kuro", 0))
    # Coax cable with yellow ties running down mast into radio cabinet
    for y in range(25, 59):
        cv.px(15, y, c("yellow", 4) if y % 6 == 0 else c("kuro", 1))

    # --- Dual Civil-Defense Megaphone Sirens (확성기 사이렌, y=16..28) ---
    # Left-facing flared conical horn (x=2..14, y=17..27)
    for dx in range(11):
        hx = 3 + dx
        hr = max(1, int(round(4.5 - dx * 0.32)))
        cv.vline(hx, 22 - hr, 22 + hr + 1, c("yellow", 4 if dx < 5 else 3))
        cv.px(hx, 22 - hr, c("yellow", 1))
        cv.px(hx, 22 + hr, c("rooftile", 2))
    # 3/4 Elliptical open horn mouth on left
    cv.ellipse_fill(3.5, 22, 2.0, 4.5, c("kuro", 0))
    cv.px(4, 22, c("steel", 4))  # acoustic cone

    # Right-facing flared conical horn (x=18..30, y=15..25)
    for dx in range(11):
        hx = 28 - dx
        hr = max(1, int(round(4.5 - dx * 0.32)))
        cv.vline(hx, 20 - hr, 20 + hr + 1, c("steel", 4 if dx < 5 else 3))
        cv.px(hx, 20 - hr, c("kuro", 1))
        cv.px(hx, 20 + hr, c("cha", 2))
    cv.ellipse_fill(28.5, 20, 2.0, 4.5, c("kuro", 0))
    cv.px(28, 20, c("yellow", 4))

    # --- Upper Shortwave Dipole Cross-Arms & Whip Antenna + Red Beacon (y=1..15) ---
    # Horizontal dipole spreader bar at y=12
    cv.hline(4, 28, 12, c("steel", 4))
    cv.hline(4, 28, 13, c("kuro", 1))
    for ix in (5, 9, 22, 26):
        cv.rect(ix, 11, ix + 2, 14, c("teal", 4))  # ceramic insulators
    # Whip aerial + glowing red emergency beacon at tip
    cv.vline(15, 3, 14, c("steel", 5))
    cv.vline(16, 4, 14, c("kuro", 1))
    cv.ellipse_fill(15.5, 3.0, 2.2, 2.2, c("red", 3))
    cv.px(15, 2, c("red", 5))
    cv.px(15, 3, c("orange", 5))
    return cv


# ---------------------------------------------------------------------------
# 11. wl-w12-fuel-tank-skid (4x3 = 64x48, structure)
# ---------------------------------------------------------------------------

def make_fuel_tank_skid() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    ground_shadow_band(cv, 3, 39, 61, 47)

    # --- Heavy Steel I-Beam Skid Base & Drip Deck (x=4..60, y=32..44) ---
    # 3/4 Dark oil-stained skid deck floor (y=32..39)
    cv.rect(5, 32, 59, 40, c("tarmac", 1))
    cv.hline(5, 59, 32, c("steel", 3))
    # Front heavy rusted steel skid rail (y=39..44)
    cv.outline_box(4, 39, 60, 44, c("cha", 2), c("kuro", 0), hi=c("steel", 4))
    for bx in range(8, 58, 8):
        cv.rect(bx, 40, bx + 2, 43, c("kuro", 1))
    # Two steel cradle saddles holding cylinder
    for sx in (13, 34):
        cv.rect(sx, 29, sx + 5, 40, c("steel", 1))
        cv.vline(sx + 1, 30, 39, c("steel", 3))

    # --- Horizontal Cylindrical Diesel Tank (x=5..47, y=7..33) ---
    # Cylindrical shading from sunlit upper-left crown (y=7..16) to shaded rust belly (y=24..33)
    for y in range(7, 33):
        u = (y - 20.0) / 13.0  # -1 at top, +1 at bottom
        # Rounded ends taper slightly at very top/bottom
        pad = int(round(2.5 * (u * u)))
        x0 = 6 + pad
        x1 = 45 - pad // 2
        if y == 7 or y == 32:
            col = c("kuro", 0)
        elif u < -0.55:
            col = c("coolwhite", 4)
        elif u < -0.20:
            col = c("coolwhite", 5)  # bright 3/4 top-plane highlight!
        elif u < 0.15:
            col = c("steel", 4)
        elif u < 0.50:
            col = c("steel", 3)
        elif u < 0.78:
            col = c("steel", 2)
        else:
            col = c("kuro", 1)
        cv.hline(x0, x1, y, col)
        cv.px(x0 - 1, y, c("kuro", 0))

    # 3/4 Curved Right End-Cap Dome (cx=44, cy=20, rx=4.5, ry=12.5)
    for y in range(8, 33):
        dy = (y - 20.0) / 12.5
        rx = int(round(4.5 * math.sqrt(max(0.0, 1.0 - dy * dy))))
        for dx in range(0, rx + 1):
            col = c("kuro", 0) if dx == rx else (c("steel", 4) if dy < -0.2 else (c("steel", 3) if dy < 0.3 else c("cha", 2)))
            cv.px(44 + dx, y, col)
        cv.px(43, y, c("steel", 2))  # subtle end-cap weld rib

    # Welded circumferential seam ribs + vertical weathered rust drips (zero bullseye circles!)
    for wx in (17, 32):
        cv.vline(wx, 8, 32, c("steel", 2))
        cv.vline(wx + 1, 9, 31, c("coolwhite", 4))
    for rx, ry0, ry1 in ((11, 18, 28), (12, 16, 30), (13, 19, 27), (17, 20, 31), (35, 13, 23), (36, 12, 26), (37, 15, 22)):
        cv.vline(rx, ry0, ry1, c("rooftile", 3 if rx % 2 == 0 else 2))
        cv.px(rx, ry1 - 1, c("cha", 2))

    # Top Manhole Hatch, Vent Pipe & Pressure Gauge (clearly sits on 3/4 top crown y=3..12!)
    cv.ellipse_fill(25, 9, 4.5, 2.2, c("kuro", 1))
    cv.ellipse_fill(25, 8.5, 3.5, 1.6, c("steel", 4))
    cv.vline(25, 3, 8, c("steel", 3))      # vent pipe
    cv.hline(24, 27, 3, c("steel", 5))     # T-vent cap
    cv.ellipse_fill(20, 6, 1.8, 1.8, c("white", 5))  # pressure gauge
    cv.px(20, 6, c("red", 3))
    # Oil drip stain from manhole
    cv.vline(26, 11, 27, c("kuro", 1))

    # Hazard "FLAMMABLE" Red/Yellow Diamond + Stripe on Tank Belly (x=21..29, y=18..26)
    for dy in range(-3, 4):
        w = 3 - abs(dy)
        cv.hline(25 - w, 25 + w + 1, 22 + dy, c("red", 3 if dy <= 0 else 2))
    cv.rect(24, 21, 26, 23, c("yellow", 4))

    # --- Manual Hand-Crank Fuel Pump on Right End of Skid (x=49..58, y=11..40) ---
    # Pipe connecting tank bottom to pump
    cv.hline(45, 51, 29, c("steel", 2))
    cv.hline(45, 51, 30, c("kuro", 0))
    # Vintage red pump pedestal (x=50..56, y=20..39)
    cv.outline_box(50, 20, 57, 39, c("red", 2), c("red", 0), hi=c("red", 4))
    cv.rect(51, 23, 56, 27, c("cream", 5))  # meter plate
    cv.hline(52, 55, 25, c("kuro", 1))
    # Top glass sight-cylinder filled with amber diesel! (x=51..56, y=12..20)
    cv.outline_box(51, 12, 56, 20, c("glass", 4), c("steel", 1))
    cv.rect(52, 16, 55, 19, c("orange", 4))  # amber diesel level
    cv.px(52, 14, c("white", 6))             # glass reflection
    cv.hline(50, 57, 11, c("red", 3))        # domed pump cap
    # Rotary hand crank on left side of pump + looping black rubber fuel hose on right
    cv.hline(48, 51, 25, c("steel", 5))
    cv.vline(48, 22, 26, c("wood", 4))
    line(cv, 56, 24, 60, 32, c("kuro", 0))
    line(cv, 60, 32, 57, 37, c("kuro", 1))
    cv.rect(57, 22, 59, 25, c("yellow", 4))  # brass nozzle holstered
    return cv


# ---------------------------------------------------------------------------
# 12. wl-w12-dead-joshua-cactus (3x3 = 48x48, organic)
# ---------------------------------------------------------------------------

def _spiky_dead_tuft(cv: Canvas, cx: int, cy: int, r: int = 4) -> None:
    """Bristling dead Joshua-tree dagger-leaf rosette (organic rays, zero round lollipop!)."""
    rays = [
        (-r, -2), (-r + 1, -r), (0, -r - 1), (r - 1, -r), (r, -2),
        (-r - 1, 1), (r + 1, 1), (-r + 1, r - 1), (0, r), (r - 1, r - 1),
    ]
    for dx, dy in rays:
        col = c("straw", 4) if dy < 0 else c("wood", 3)
        line(cv, cx, cy, cx + dx, cy + dy, col)
    cv.ellipse_fill(cx, cy, 2.2, 2.0, c("soil", 2))
    cv.px(cx - 1, cy - 1, c("straw", 5))


def _boulder_34(cv: Canvas, cx: int, cy: int, rx: int, ry: int, seed: int = 0) -> None:
    """3/4 faceted desert sandstone boulder with sunlit top plane."""
    cv.ellipse_fill(cx, cy + 1, rx + 0.6, ry + 0.6, c("soil", 0))
    cv.ellipse_fill(cx, cy, rx, ry, c("earth", 2 + (seed % 2)))
    cv.ellipse_fill(cx - 0.8, cy - 0.8, max(1.5, rx - 1.2), max(1.2, ry - 1.2), c("earth", 4))
    cv.px(int(cx - rx * 0.3), int(cy - ry * 0.4), c("stone", 5))


def make_dead_joshua_cactus() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    ground_shadow_band(cv, 6, 39, 44, 46)

    # --- Gnarled Sun-Bleached Dead Joshua Tree (x=5..34, y=3..42) ---
    # Trunk & sprawling roots (x=15..24, y=18..42)
    for y in range(18, 41):
        sway = int(round(math.sin(y * 0.25) * 1.3))
        tx0 = 17 + sway - (y - 18) // 10
        tx1 = 22 + sway + (y - 18) // 9
        cv.hline(tx0, tx1, y, c("soil", 3))
        cv.px(tx0, y, c("darkwood", 1))
        cv.px(tx0 + 1, y, c("stone", 4 if y % 3 else 5))  # sun-bleached bark ridge!
        cv.px(tx1 - 1, y, c("wood", 2))
        cv.px(tx1, y, c("darkwood", 0))
    # Root flare gripping ground
    line(cv, 16, 38, 10, 42, c("wood", 3))
    line(cv, 22, 39, 27, 42, c("soil", 2))

    # Twisted contorted branches (left fork, upper crown fork, right broken limb)
    branches = [
        [(18, 24), (13, 21), (9, 16), (9, 11)],
        [(19, 19), (16, 13), (15, 7)],
        [(20, 20), (25, 15), (29, 10), (30, 7)],
        [(26, 15), (32, 16)],
    ]
    for segs in branches:
        for (x0, y0), (x1, y1) in zip(segs, segs[1:]):
            line(cv, x0, y0 + 1, x1, y1 + 1, c("darkwood", 1))
            line(cv, x0, y0, x1, y1, c("soil", 4))
            line(cv, x0 - 1, y0, x1 - 1, y1, c("stone", 4))

    # Bristling desiccated Joshua-tree dagger-leaf tufts at branch tips
    _spiky_dead_tuft(cv, 9, 10, r=4)
    _spiky_dead_tuft(cv, 15, 6, r=4)
    _spiky_dead_tuft(cv, 30, 6, r=4)
    _spiky_dead_tuft(cv, 33, 16, r=3)

    # --- Stacked Desert Rock Cairn (돌무더기, x=11..43, y=31..45) ---
    cairn = [
        (24, 39, 6, 4, 0), (33, 40, 7, 4, 1), (16, 41, 5, 3, 2),
        (28, 36, 5, 3, 1), (37, 37, 5, 3, 0), (32, 33, 4, 3, 2),
        (22, 42, 4, 2, 1), (39, 42, 4, 2, 0),
    ]
    for bx, by, brx, bry, s in cairn:
        _boulder_34(cv, bx, by, brx, bry, seed=s)

    # --- Crooked Wooden Warning Signpost + Bleached Skull (해골 표지판, x=28..45, y=15..38) ---
    # Wooden stake rising out of the rock cairn
    cv.rect(34, 17, 36, 36, c("wood", 2))
    cv.vline(34, 17, 36, c("cedar", 4))
    # Nailed crooked wooden warning board (x=28..44, y=23..30)
    cv.outline_box(28, 23, 44, 30, c("cedar", 4), c("wood", 0), hi=c("cedar", 5))
    cv.hline(29, 43, 26, c("wood", 3))
    # Painted red hazard X + exclamation marks on sign
    line(cv, 31, 24, 35, 28, c("red", 3))
    line(cv, 35, 24, 31, 28, c("red", 3))
    cv.vline(39, 24, 27, c("red", 3))
    cv.px(39, 28, c("red", 3))
    cv.vline(41, 24, 27, c("red", 3))
    cv.px(41, 28, c("red", 3))

    # Sun-bleached horned skull mounted atop stake (cx=35, cy=17)
    # Curved horns left & right
    line(cv, 32, 16, 28, 13, c("cream", 4))
    cv.px(28, 12, c("cream", 6))
    line(cv, 38, 16, 42, 13, c("cream", 4))
    cv.px(42, 12, c("cream", 6))
    # Cranium + snout + teeth
    cv.ellipse_fill(35, 16.5, 3.8, 3.0, c("stone", 1))
    cv.ellipse_fill(35, 16.2, 3.0, 2.3, c("cream", 5))
    cv.hline(34, 37, 14, c("white", 6))
    cv.rect(33, 18, 38, 21, c("cream", 4))
    cv.px(34, 21, c("cream", 6))  # teeth
    cv.px(36, 21, c("cream", 6))
    # Dark eye sockets & nasal cavity
    cv.rect(33, 16, 35, 18, c("ink", 0))
    cv.rect(36, 16, 38, 18, c("ink", 0))
    cv.px(35, 19, c("ink", 0))
    return cv


# ---------------------------------------------------------------------------
# Preview Sheet Builder (3x NEAREST -> /tmp/preview_w08.png)
# ---------------------------------------------------------------------------

def render_preview_3x(items: list[dict], out_path: Path) -> None:
    scale = 3
    cols = 3
    rows = (len(items) + cols - 1) // cols
    cell_w, cell_h = 310, 270
    pad = 16
    im = Image.new("RGBA", (cols * cell_w + pad * 2, rows * cell_h + pad * 2), (34, 32, 44, 255))
    draw = ImageDraw.Draw(im)

    for idx, it in enumerate(items):
        r, col_i = divmod(idx, cols)
        ox = pad + col_i * cell_w
        oy = pad + r * cell_h
        draw.rectangle([ox + 4, oy + 4, ox + cell_w - 4, oy + cell_h - 4], fill=(48, 45, 60, 255), outline=(84, 80, 102, 255))

        cv: Canvas = it["canvas"]
        up = cv.im.resize((cv.w * scale, cv.h * scale), Image.Resampling.NEAREST)
        # Checkerboard behind sprite to show crisp binary alpha
        bx = ox + (cell_w - up.width) // 2
        by = oy + 32 + (cell_h - 44 - up.height) // 2
        for cy in range(0, up.height, 12):
            for cx in range(0, up.width, 12):
                cc = (64, 62, 78, 255) if ((cx // 12 + cy // 12) % 2 == 0) else (56, 54, 68, 255)
                draw.rectangle([bx + cx, by + cy, min(bx + up.width, bx + cx + 12) - 1, min(by + up.height, by + cy + 12) - 1], fill=cc)
        im.alpha_composite(up, (bx, by))
        uc = f" [{it['urbanClass']}]" if it.get("urbanClass") else ""
        label = f"{it['id']} ({it['w']}x{it['h']}){uc}"
        draw.text((ox + 10, oy + 10), label, fill=(238, 234, 224, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, format="PNG")
    print(f"[w08] Saved 3x preview -> {out_path} ({im.width}x{im.height})")


def main() -> None:
    items = [
        {
            "id": "wl-w12-armored-rig-truck",
            "name": "황무지 개조 장갑 화물트럭",
            "type": "vehicle",
            "w": 5,
            "h": 2,
            "urbanClass": "truck-side",
            "tags": ["wasteland", "vehicle", "truck", "armored", "plow", "barricade"],
            "description": "철망 창문과 전방 배토판·장갑판을 용접한 3/4 황무지 개조 화물트럭",
            "canvas": make_armored_rig_truck(),
        },
        {
            "id": "wl-w12-rusted-bus-shelter",
            "name": "녹슨 스쿨버스 바리케이드 거점",
            "type": "vehicle",
            "w": 6,
            "h": 2,
            "urbanClass": "bus-side",
            "tags": ["wasteland", "vehicle", "bus", "barricade", "shelter", "rusted"],
            "description": "바퀴가 빠진 채 벽돌과 모래주머니로 보강된 녹슨 스쿨버스 바리케이드 거점",
            "canvas": make_rusted_bus_shelter(),
        },
        {
            "id": "wl-w12-wrecked-sedan",
            "name": "보닛 열린 폐승용차 잔해",
            "type": "vehicle",
            "w": 4,
            "h": 2,
            "urbanClass": "car-side",
            "tags": ["wasteland", "vehicle", "wreck", "sedan", "salvage"],
            "description": "녹슨 엔진룸 보닛이 열리고 유리가 깨진 황무지 폐승용차 잔해",
            "canvas": make_wrecked_sedan(),
        },
        {
            "id": "wl-w12-sniper-watchtower",
            "name": "철골 모래주머니 감시 망루",
            "type": "structure",
            "w": 3,
            "h": 5,
            "tags": ["wasteland", "watchtower", "sniper", "sandbag", "searchlight", "defense"],
            "description": "철골 비계 위 함석 지붕과 모래주머니 엄폐호·서치라이트가 달린 감시 망루",
            "canvas": make_sniper_watchtower(),
        },
        {
            "id": "wl-w12-rad-hazard-drums",
            "name": "방사능 폐기물 드럼통 더미",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": ["wasteland", "hazard", "radiation", "drum", "toxic"],
            "description": "노란 삼엽 방사능 표식 드럼통 더미와 바닥으로 번진 녹색 발광 누출액",
            "canvas": make_rad_hazard_drums(),
        },
        {
            "id": "wl-w12-burn-barrel-camp",
            "name": "드럼통 화로 야영지",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": ["wasteland", "camp", "fire", "barrel", "bench", "tire"],
            "description": "불타오르는 녹슨 드럼통 화로와 폐타이어·벽돌 나무 판자 걸상 야영지",
            "canvas": make_burn_barrel_camp(),
        },
        {
            "id": "wl-w12-sandbag-mg-nest",
            "name": "모래주머니 기관총 진지",
            "type": "structure",
            "w": 4,
            "h": 2,
            "tags": ["wasteland", "barricade", "sandbag", "turret", "barbed-wire", "defense"],
            "description": "삼각대 중기관총이 거치된 반원형 모래주머니 진지와 전방 가시철망 바리케이드",
            "canvas": make_sandbag_mg_nest(),
        },
        {
            "id": "wl-w12-salvage-market-stall",
            "name": "고철 물물교환 노점",
            "type": "prop",
            "w": 4,
            "h": 3,
            "tags": ["wasteland", "market", "stall", "salvage", "barter", "shop"],
            "description": "기워 만든 천막 아래 고철 부품·방독면·통조림을 진열한 황무지 물물교환 노점",
            "canvas": make_salvage_market_stall(),
        },
        {
            "id": "wl-w12-mutant-egg-cluster",
            "name": "발광 변이체 알 둥지",
            "type": "organic",
            "w": 3,
            "h": 3,
            "tags": ["wasteland", "mutant", "organic", "egg", "biohazard", "glow"],
            "description": "보라색 생체 점액질 덩굴 위에 자라난 청록색 발광 변이체 알 군락",
            "canvas": make_mutant_egg_cluster(),
        },
        {
            "id": "wl-w12-siren-radio-mast",
            "name": "확성기 비상 무전 철탑",
            "type": "prop",
            "w": 2,
            "h": 5,
            "tags": ["wasteland", "radio", "siren", "antenna", "tower", "signal"],
            "description": "쌍방향 확성기 사이렌과 적색 경광등이 달린 비상 단파 무전 안테나 철탑",
            "canvas": make_siren_radio_mast(),
        },
        {
            "id": "wl-w12-fuel-tank-skid",
            "name": "녹슨 경유 저장 탱크와 수동 펌프",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["wasteland", "fuel", "tank", "diesel", "pump", "industrial"],
            "description": "철제 스키드 위 녹슨 원통형 경유 저장 탱크와 유리 계량식 수동 주유 펌프",
            "canvas": make_fuel_tank_skid(),
        },
        {
            "id": "wl-w12-dead-joshua-cactus",
            "name": "황무지 고목과 해골 표지판",
            "type": "organic",
            "w": 3,
            "h": 3,
            "tags": ["wasteland", "tree", "desert", "cairn", "skull", "signpost"],
            "description": "백골화된 황무지 고목 조슈아트리와 사암 돌무더기·해골 경고 표지판",
            "canvas": make_dead_joshua_cactus(),
        },
    ]

    verify_and_publish("w08", "wasteland-ruins", items)
    render_preview_3x(items, Path("/tmp/preview_w08.png"))


if __name__ == "__main__":
    main()
