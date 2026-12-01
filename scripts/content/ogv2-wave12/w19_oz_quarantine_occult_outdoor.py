#!/usr/bin/env python3
"""Worker W19: K-Occult Ritual Props & Urban Quarantine Vehicles/Barricades (12 pieces).

Theme: `occult-zombie` (`tiledata/occult-zombie/ogv2-w12/`)
Anchors:
  - `mc-prop-kr-porter-blue-r.png` (5x2 truck-side 3/4 standard)
  - `mc-c-city-tree-keyaki.png` (3x4 boulevard multi-lobed clustered foliage standard)
"""
from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import Canvas, TRANSPARENT, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Shared pixel-art helpers
# ---------------------------------------------------------------------------

def draw_wheel(cv: Canvas, cx: int, cy: int, r: int = 5, hub_ramp: str = "steel") -> None:
    """Crisp 3/4 tire + wheel arch recess + metallic hubcap."""
    # Arch recess above tire
    cv.ellipse_fill(cx, cy - 1, r + 1.4, r + 1.2, c("kuro", 0))
    # Tire rubber
    cv.ellipse_fill(cx, cy, r + 0.3, r + 0.3, c("kuro", 1))
    cv.ellipse_fill(cx, cy, r - 0.8, r - 0.8, c("kuro", 2))
    # Top-left tire sheen
    cv.px(cx - r + 2, cy - r + 2, c("kuro", 3))
    cv.px(cx - r + 1, cy - r + 3, c("kuro", 3))
    # Alloy / steel rim
    rim_r = max(2, r - 2)
    cv.ellipse_fill(cx, cy, rim_r + 0.2, rim_r + 0.2, c(hub_ramp, 4))
    cv.px(cx - 1, cy - 1, c(hub_ramp, 6))
    cv.px(cx + 1, cy + 1, c(hub_ramp, 2))
    cv.px(cx, cy, c("kuro", 1))


def draw_leaf_tuft(cv: Canvas, cx: int, cy: int, rx: int, ry: int, tone: int, ramp: str = "foliage", seed: int = 3) -> None:
    """Irregular scalloped pixel leaf cluster (never smooth lollipop oval)."""
    for dy in range(-ry - 1, ry + 2):
        for dx in range(-rx - 1, rx + 2):
            # Scalloped lobe perturbation so edges have organic 2-3px leaf teeth
            ang_hash = ((dx * 7 + dy * 13 + seed * 5) & 7) - 3
            dist = (dx / max(1.5, rx)) ** 2 + (dy / max(1.5, ry)) ** 2 + ang_hash * 0.045
            if dist <= 1.0:
                # Internal leaf pocket shading: top-left brighter, bottom-right recessed
                local = tone
                if dx + dy < -(rx + ry) // 3:
                    local = min(6, tone + 1)
                elif dx + dy > (rx + ry) // 3:
                    local = max(0, tone - 1)
                # 2px clustered texture micro-pockets
                if ((dx // 2 + dy // 2 + seed) % 5 == 0) and dy < 0:
                    local = min(6, local + 1)
                elif ((dx // 2 - dy // 2 + seed) % 6 == 0) and dy > 0:
                    local = max(0, local - 1)
                cv.px(cx + dx, cy + dy, c(ramp, local))


def draw_talisman(cv: Canvas, x: int, y: int, w: int = 3, h: int = 5, angle_dx: int = 0) -> None:
    """Yellow Korean paper talisman (`부적`) with cinnabar red runes."""
    for row in range(h):
        ox = x + (angle_dx if row >= h // 2 else 0)
        for col_i in range(w):
            is_rune = (col_i == w // 2 and row % 2 == 1) or (w >= 3 and row == 1 and col_i != 1)
            if is_rune:
                cv.px(ox + col_i, y + row, c("red", 2 if row % 3 == 0 else 3))
            else:
                cv.px(ox + col_i, y + row, c("yellow", 5 if row == 0 else 4))


# ---------------------------------------------------------------------------
# 1. oz-tree-sacred-dangsan (organic, 3x4 = 48x64, urbanClass="tree-boulevard")
# ---------------------------------------------------------------------------

def make_sacred_dangsan() -> Canvas:
    cv = Canvas(3, 4)  # 48x64

    # Ground contact shadow (stepped pixel footprint under roots + stone cairn)
    cv.ellipse_fill(25, 58, 17, 4.2, c("asphalt", 0))
    cv.ellipse_fill(35, 59, 9, 3.2, c("asphalt", 0))

    # --- Ancient gnarled Dangsan trunk & root flares ---
    # Back roots
    cv.rect(13, 55, 31, 59, c("wood", 1))
    # Main trunk body (x=16..28, y=35..58)
    for y in range(34, 59):
        spread = max(0, (y - 49) // 2)
        lx = 16 - spread
        rx = 28 + spread
        for x in range(lx, rx):
            rel = x - lx
            span = max(1, rx - lx)
            if x == lx or x == rx - 1:
                col = c("wood", 0)
            elif rel < span * 0.30:
                col = c("wood", 4 if (y + x) % 4 != 0 else 3)
            elif rel < span * 0.62:
                col = c("wood", 3 if (y % 5 != 0) else 2)
            else:
                col = c("wood", 1 if (y + x) % 3 == 0 else 2)
            # Vertical bark furrows & gnarl knots
            if x in (20, 24) and 38 <= y <= 55 and y % 4 != 0:
                col = c("wood", 1)
            cv.px(x, y, col)
    # Root toes splaying on ground
    for rx0, ry0, rw, tone in [(11, 57, 4, 3), (15, 58, 4, 4), (21, 58, 4, 3), (26, 57, 4, 2)]:
        cv.rect(rx0, ry0, rx0 + rw, ry0 + 2, c("wood", tone))
        cv.hline(rx0, rx0 + rw, ry0 + 2, c("wood", 0))
    # Dark tree hollow knot
    cv.rect(21, 41, 24, 44, c("wood", 0))
    cv.px(20, 41, c("wood", 4))

    # Upper spreading boughs peeking beneath leaf canopy
    for bx in range(10, 19):
        by = 34 + (bx - 10) // 2
        cv.rect(bx, by, bx + 3, by + 3, c("wood", 2 if bx < 14 else 3))
        cv.px(bx, by + 3, c("wood", 0))
    for bx in range(26, 37):
        by = 38 - (bx - 26) // 2
        cv.rect(bx, by, bx + 3, by + 3, c("wood", 1 if bx > 31 else 2))

    # --- Multi-layered clustered foliage canopy (Keyaki standard, 9 distinct lobes) ---
    # Deep back-shadow under-crown (leaving scalloped valleys at top-left & top-right!)
    draw_leaf_tuft(cv, 24, 25, 18, 12, 1, "foliage", seed=1)
    draw_leaf_tuft(cv, 12, 29, 9, 7, 1, "foliage", seed=2)
    draw_leaf_tuft(cv, 36, 29, 9, 7, 0, "foliage", seed=3)

    # Lower shaded leaf lobes
    draw_leaf_tuft(cv, 37, 27, 8, 7, 2, "foliage", seed=4)
    draw_leaf_tuft(cv, 24, 31, 9, 6, 2, "foliage", seed=5)
    draw_leaf_tuft(cv, 10, 26, 8, 7, 3, "foliage", seed=6)

    # Mid-crown left & right distinct shoulder boughs
    draw_leaf_tuft(cv, 35, 17, 9, 7, 3, "foliage", seed=7)
    draw_leaf_tuft(cv, 12, 16, 9, 7, 4, "foliage", seed=8)
    draw_leaf_tuft(cv, 26, 21, 9, 7, 3, "foliage", seed=9)

    # Proud central top crown lobe (Keyaki silhouette peak at x=17..30, y=2..14)
    draw_leaf_tuft(cv, 23, 8, 7, 6, 4, "foliage", seed=11)
    draw_leaf_tuft(cv, 21, 6, 5, 4, 5, "foliage", seed=13)
    draw_leaf_tuft(cv, 11, 14, 6, 5, 5, "foliage", seed=12)
    draw_leaf_tuft(cv, 22, 18, 7, 5, 4, "foliage", seed=14)

    # Carve deep inter-lobe shadow crevices so layered boughs pop in 3D!
    for cx, cy, cw, ch in [
        (16, 11, 5, 3), (28, 11, 4, 3),
        (17, 22, 5, 3), (29, 23, 5, 3),
        (13, 23, 4, 2), (23, 26, 5, 2),
    ]:
        cv.rect(cx, cy, cx + cw, cy + ch, c("foliage", 1))
        cv.px(cx + 1, cy + 1, c("foliage", 0))
        cv.px(cx + cw - 2, cy + ch - 1, c("foliage", 0))

    # Crisp 2x2 leaf highlight tufts on sunlit top-left crests of each lobe
    for hx, hy in [
        (19, 3), (22, 3), (18, 6),
        (8, 11), (11, 11), (6, 21), (9, 22),
        (31, 12), (34, 13), (20, 15), (23, 16), (34, 23),
    ]:
        cv.rect(hx, hy, hx + 2, hy + 2, c("foliage", 6))
        cv.px(hx + 2, hy + 1, c("foliage", 5))

    # Soft dark foliage contour along outer silhouette (foliage[0], zero #000000)
    for y in range(1, 40):
        for x in range(1, 47):
            if cv.get(x, y)[3] == 255 and y < 37:
                # Check if outer bottom/right boundary pixel of foliage
                if cv.get(x + 1, y)[3] == 0 or cv.get(x, y + 1)[3] == 0:
                    cur = cv.get(x, y)
                    if cur in (c("foliage", 1), c("foliage", 2), c("foliage", 3)):
                        cv.px(x, y, c("foliage", 0))

    # --- Hanging Five-Color Silk Ribbons (오색 비단 천) from boughs ---
    ribbons = [
        (9, 32, 9, "red"),
        (13, 34, 8, "yellow"),
        (16, 36, 6, "blue"),
        (31, 35, 8, "white"),
        (35, 34, 9, "pink"),
        (39, 33, 7, "teal"),
    ]
    for rx, ry, rh, rramp in ribbons:
        for dy in range(rh):
            sway = 1 if dy >= rh - 3 else 0
            hi = 5 if dy < 3 else (4 if dy < rh - 2 else 3)
            cv.px(rx + sway, ry + dy, c(rramp, hi))
            cv.px(rx + sway + 1, ry + dy, c(rramp, max(1, hi - 2)))

    # --- Sacred Geumjul (금줄) twisted straw rope + Hanji strips around trunk ---
    for x in range(15, 29):
        rope_y = 46 + ((x - 15) % 2)
        cv.px(x, rope_y, c("straw", 5 if x % 2 == 0 else 3))
        cv.px(x, rope_y + 1, c("straw", 2))
        cv.px(x, rope_y + 2, c("wood", 0))
    # Tucked white Hanji paper strips & red chili peppers on Geumjul
    for hx in (17, 21, 25):
        cv.rect(hx, 48, hx + 2, 52, c("white", 5))
        cv.px(hx + 1, 51, c("white", 3))
    cv.vline(19, 48, 51, c("red", 3))
    cv.vline(23, 48, 51, c("kuro", 1))
    # Wrapped five-color cloth sash above Geumjul
    cv.hline(16, 28, 44, c("red", 4))
    cv.hline(16, 28, 45, c("yellow", 4))
    cv.hline(18, 26, 43, c("blue", 4))

    # --- Stacked Stone Cairn Altar (돌탑 제단) at front-right (x=29..44, y=43..60) ---
    cairn_stones = [
        # (cx, cy, rx, ry, tone) bottom to top
        (33, 57, 4, 2, 2), (38, 57, 4, 2, 3), (42, 57, 3, 2, 1),
        (31, 55, 3, 2, 4), (36, 55, 4, 2, 3), (40, 55, 3, 2, 2),
        (33, 52, 3, 2, 4), (37, 52, 3, 2, 3), (40, 53, 2, 2, 2),
        (34, 49, 3, 2, 5), (38, 50, 3, 2, 3),
        (36, 47, 3, 2, 4),
        (36, 44, 2, 2, 5),
    ]
    cv.ellipse_fill(36, 53, 7.5, 6.8, c("stone", 0))
    for scx, scy, srx, sry, st in cairn_stones:
        cv.ellipse_fill(scx, scy + 1, srx, sry, c("stone", 0))
        cv.ellipse_fill(scx, scy, srx - 0.3, sry - 0.3, c("stone", st))
        cv.px(scx - 1, scy - 1, c("stone", min(6, st + 1)))
    # Top finial pebble + red talisman tucked under stone
    cv.rect(35, 42, 37, 44, c("stone", 5))
    cv.px(35, 42, c("stone", 6))
    draw_talisman(cv, 34, 50, 2, 4)
    # Brass offering bowl + burning incense in front of cairn
    cv.rect(28, 57, 33, 60, c("stone", 1))
    cv.rect(29, 55, 32, 58, c("yellow", 3))
    cv.hline(29, 32, 55, c("yellow", 5))
    cv.px(30, 53, c("red", 4))
    cv.px(30, 51, c("coolwhite", 4))
    return cv


# ---------------------------------------------------------------------------
# 2. oz-veh-quarantine-ambulance (vehicle, 5x2 = 80x32, urbanClass="truck-side")
# ---------------------------------------------------------------------------

def make_quarantine_ambulance() -> Canvas:
    cv = Canvas(5, 2)  # 80x32 — anchored to `mc-prop-kr-porter-blue-r.png`

    # Solid stepped contact shadow underneath chassis
    cv.rect(6, 27, 77, 30, c("asphalt", 0))
    cv.rect(8, 30, 75, 31, c("asphalt", 0))
    cv.rect(4, 25, 8, 28, c("asphalt", 0))

    # --- Ambulance Box Module (x=4..52, y=4..25) ---
    # Outer dark contour (coolwhite[0] / navy[0])
    cv.outline_box(4, 4, 52, 25, c("white", 5), c("coolwhite", 0))

    # 3/4 Top Roof Plane of Ambulance Box (y=5..12 — ~33% visible top!)
    cv.rect(5, 5, 51, 12, c("coolwhite", 5))
    cv.hline(5, 51, 5, c("white", 6))
    cv.hline(5, 51, 11, c("white", 6))  # bright roof edge crease
    cv.hline(5, 51, 12, c("coolwhite", 2))
    # Recessed roof ventilator hatch + Red Cross roof aerial marker
    cv.outline_box(13, 6, 23, 10, c("coolwhite", 3), c("coolwhite", 1))
    cv.hline(14, 22, 7, c("white", 6))
    # Crisp Red Cross on roof
    cv.rect(31, 6, 35, 10, c("red", 3))
    cv.rect(29, 7, 37, 9, c("red", 3))
    cv.px(32, 7, c("red", 4))

    # Front & Rear Emergency Roof Lightbars (Red / White / Blue strobes)
    # Front box lightbar (x=45..52, y=2..5)
    cv.outline_box(45, 2, 52, 5, c("red", 3), c("red", 0))
    cv.rect(46, 3, 48, 4, c("red", 5))
    cv.px(48, 3, c("white", 6))
    cv.rect(49, 3, 51, 4, c("blue", 4))
    # Rear corner beacon (x=5..10, y=2..5)
    cv.outline_box(5, 2, 10, 5, c("red", 3), c("red", 0))
    cv.px(6, 3, c("red", 5))
    cv.px(8, 3, c("blue", 4))

    # Box Front-Side Vertical Face (y=13..24)
    cv.rect(5, 13, 51, 24, c("white", 5))
    cv.hline(5, 51, 13, c("white", 6))
    cv.hline(5, 51, 23, c("coolwhite", 2))

    # Dark-tinted Quarantine Medical Window (x=22..37, y=13..18)
    cv.outline_box(22, 13, 38, 18, c("glass", 1), c("kuro", 1))
    cv.rect(23, 14, 37, 17, c("glass", 2))
    # Diagonal specular glass reflections + frosted lower cross band
    for d in range(3):
        cv.px(25 + d, 16 - d, c("glass", 5))
        cv.px(26 + d, 16 - d, c("glass", 6))
        cv.px(31 + d, 16 - d, c("glass", 4))
    cv.hline(23, 37, 17, c("coolwhite", 4))

    # Bold Red & Orange 119 Reflective Stripe + ECG Pulse (y=19..21)
    cv.rect(5, 19, 51, 21, c("red", 3))
    cv.hline(5, 51, 19, c("red", 4))
    cv.hline(5, 51, 21, c("orange", 4))
    # ECG heartbeat spike in white/yellow at x=13..18
    cv.px(14, 19, c("white", 6))
    cv.px(15, 18, c("white", 6))
    cv.px(16, 17, c("yellow", 5))
    cv.px(17, 20, c("white", 6))

    # Yellow/Black Quarantine Biohazard Diamond Badge (x=41..48, y=13..19)
    cv.outline_box(41, 13, 48, 19, c("yellow", 4), c("kuro", 1))
    cv.px(44, 14, c("kuro", 0))
    cv.px(43, 16, c("kuro", 0))
    cv.px(45, 16, c("kuro", 0))
    cv.px(44, 15, c("red", 3))
    cv.hline(42, 47, 17, c("yellow", 5))

    # Rear ambulance cross emblem (x=9..15, y=13..18) + oxygen locker seam
    cv.rect(11, 13, 13, 18, c("red", 3))
    cv.rect(9, 15, 15, 17, c("red", 3))
    cv.vline(19, 13, 24, c("coolwhite", 1))
    cv.vline(39, 13, 24, c("coolwhite", 1))
    cv.px(20, 22, c("steel", 3))
    # Rear brake & amber hazard lamps on left edge
    cv.rect(4, 15, 6, 18, c("red", 4))
    cv.rect(4, 21, 6, 23, c("orange", 4))

    # --- Cab Section (x=52..76, y=5..25 — Porter/Bongo ambulance cab + aero fairing) ---
    # Cab roof + sloped front aerodynamic fairing (3/4 top plane y=5..11)
    cv.rect(52, 5, 63, 12, c("coolwhite", 4))
    cv.rect(63, 6, 66, 12, c("coolwhite", 4))
    cv.hline(52, 63, 5, c("navy", 1))
    cv.hline(63, 66, 6, c("navy", 1))
    cv.hline(53, 64, 6, c("white", 6))
    cv.rect(53, 7, 64, 11, c("coolwhite", 5))
    # Cab roof siren mini-bar
    cv.outline_box(56, 3, 63, 6, c("red", 3), c("red", 0))
    cv.px(57, 4, c("red", 5))
    cv.px(59, 4, c("white", 6))
    cv.px(61, 4, c("blue", 4))

    # Sloped 3/4 Windshield (x=65..73, y=7..16)
    for wy in range(7, 16):
        wx0 = 64 + (wy - 7) // 2
        wx1 = 67 + (wy - 6) * 3 // 4
        cv.hline(wx0, wx1, wy, c("glass", 2))
        cv.px(wx1, wy, c("navy", 0))
        if 8 <= wy <= 13:
            cv.px(wx0 + 1, wy, c("glass", 5))
            cv.px(wx0 + 2, wy, c("glass", 4))

    # Cab Side Door + Window + Nose Hood (x=52..76, y=12..25)
    cv.rect(52, 12, 74, 25, c("white", 5))
    cv.rect(69, 15, 76, 25, c("white", 4))
    cv.vline(52, 6, 25, c("coolwhite", 1))  # seam between box and cab
    cv.vline(76, 17, 25, c("navy", 0))
    # Side cab window
    cv.outline_box(55, 11, 66, 17, c("glass", 1), c("kuro", 1))
    for d in range(4):
        cv.px(57 + d, 15 - d, c("glass", 5))
        cv.px(60 + d, 15 - d, c("glass", 3))
    # Black side mirror
    cv.rect(66, 13, 69, 17, c("kuro", 1))
    cv.px(67, 14, c("kuro", 3))
    # Red stripe continuing across cab door + door handle
    cv.rect(53, 19, 73, 21, c("red", 3))
    cv.hline(53, 72, 19, c("red", 4))
    cv.rect(55, 18, 58, 19, c("kuro", 1))
    # Quarantine yellow hazard tape stripe on lower skirt
    for tx in range(30, 50, 4):
        cv.rect(tx, 23, tx + 2, 25, c("yellow", 4))
        cv.rect(tx + 2, 23, tx + 4, 25, c("kuro", 1))
    # Front headlamp, amber blinker, dark bumper
    cv.rect(73, 17, 76, 21, c("white", 6))
    cv.px(73, 17, c("glass", 5))
    cv.rect(73, 21, 76, 22, c("orange", 4))
    cv.rect(71, 22, 77, 26, c("kuro", 1))
    cv.px(74, 24, c("yellow", 4))  # fog lamp

    # Undercarriage equipment + step + Rear & Front Wheels
    cv.rect(28, 25, 48, 27, c("steel", 2))
    cv.hline(30, 46, 25, c("steel", 4))
    draw_wheel(cv, 18, 25, r=5, hub_ramp="steel")
    draw_wheel(cv, 62, 25, r=5, hub_ramp="steel")
    return cv


# ---------------------------------------------------------------------------
# 3. oz-veh-police-barricade-car (vehicle, 4x2 = 64x32, urbanClass="car-side")
# ---------------------------------------------------------------------------

def make_police_barricade_car() -> Canvas:
    cv = Canvas(4, 2)  # 64x32 — car-side (body length 58px, 1 step smaller than 5x2 truck!)

    # Contact shadow underneath cruiser + open door + cone
    cv.rect(5, 26, 60, 30, c("asphalt", 0))
    cv.rect(31, 28, 45, 31, c("asphalt", 0))

    # --- Sedan 3/4 Upper Cabin & Roof (x=12..46, y=6..15) ---
    # Roof top plane (y=6..11)
    cv.rect(19, 6, 38, 11, c("white", 5))
    cv.hline(19, 38, 6, c("navy", 1))
    cv.hline(20, 37, 7, c("white", 6))
    cv.hline(19, 38, 10, c("coolwhite", 4))

    # Iconic Korean Police V-Lightbar on roof (Red left / Speaker center / Blue right)
    cv.outline_box(23, 3, 35, 6, c("steel", 4), c("navy", 0))
    cv.rect(24, 4, 28, 5, c("red", 4))
    cv.px(25, 4, c("red", 5))
    cv.rect(28, 4, 30, 5, c("white", 6))
    cv.rect(30, 4, 34, 5, c("blue", 4))
    cv.px(32, 4, c("blue", 5))

    # Sloped Rear Window (x=12..19, y=7..14)
    for wy in range(7, 14):
        lx = 18 - (wy - 7)
        cv.hline(lx, 20, wy, c("glass", 2))
        cv.px(lx, wy, c("navy", 0))
        if wy in (9, 10):
            cv.px(lx + 2, wy, c("glass", 5))

    # Sloped Front Windshield (x=38..47, y=7..15)
    for wy in range(7, 15):
        rx = 39 + (wy - 7)
        cv.hline(37, rx + 1, wy, c("glass", 2))
        cv.px(rx + 1, wy, c("navy", 0))
        if 8 <= wy <= 12:
            cv.px(39 + (wy - 8) // 2, wy, c("glass", 6))
            cv.px(40 + (wy - 8) // 2, wy, c("glass", 4))

    # --- Sedan Lower Body: Trunk + Side + Hood (x=4..60, y=13..25) ---
    # 3/4 Trunk top deck (x=5..13, y=13..16)
    cv.rect(5, 13, 14, 16, c("coolwhite", 4))
    cv.hline(5, 13, 13, c("navy", 1))
    cv.hline(6, 13, 14, c("white", 6))
    # 3/4 Sleek Sloped Front Hood top plane (x=45..59, y=13..16)
    cv.rect(45, 13, 57, 16, c("coolwhite", 5))
    cv.rect(57, 14, 59, 16, c("coolwhite", 4))
    cv.hline(46, 56, 13, c("navy", 1))
    cv.hline(56, 59, 14, c("navy", 1))
    cv.hline(46, 56, 14, c("white", 6))
    # Blue/Yellow police hood crest on 3/4 hood plane
    cv.rect(49, 14, 54, 16, c("blue", 3))
    cv.px(51, 14, c("yellow", 4))

    # Main Side Body Face (x=4..60, y=15..25)
    cv.outline_box(4, 15, 60, 25, c("white", 5), c("navy", 0))
    cv.hline(5, 59, 16, c("white", 6))

    # Rear passenger side window (closed, tinted)
    cv.outline_box(19, 9, 28, 15, c("glass", 1), c("kuro", 1))
    cv.px(21, 12, c("glass", 5))
    cv.px(22, 11, c("glass", 5))

    # OPEN Front Passenger Door Cavity (x=28..38, y=9..23 — dark cabin interior!)
    cv.rect(28, 9, 38, 23, c("kuro", 0))
    cv.rect(29, 11, 33, 21, c("navy", 1))   # police seat backrest & cushion
    cv.rect(35, 13, 38, 18, c("kuro", 2))   # dashboard / steering column
    cv.px(36, 14, c("teal", 4))             # glowing police MDT screen inside!
    cv.hline(28, 38, 22, c("steel", 2))     # door sill plate

    # Korean National Police Blue & Yellow Side Livery Stripe (on rear quarter + front fender)
    cv.rect(5, 18, 28, 21, c("blue", 3))
    cv.hline(5, 28, 18, c("yellow", 4))
    cv.hline(5, 28, 21, c("blue", 2))
    cv.rect(44, 18, 58, 21, c("blue", 3))
    cv.hline(44, 58, 18, c("yellow", 4))

    # Rear taillight & Front headlight + grille/bumper
    cv.rect(4, 16, 7, 19, c("red", 4))
    cv.px(5, 17, c("orange", 4))
    cv.rect(56, 17, 60, 20, c("white", 6))
    cv.px(57, 17, c("glass", 5))
    cv.rect(58, 20, 61, 24, c("kuro", 1))
    cv.rect(4, 22, 8, 25, c("kuro", 1))

    # Rear & Front Cruiser Wheels (r=4 so car-side sits sleeker than 5x2 truck)
    draw_wheel(cv, 15, 24, r=4, hub_ramp="steel")
    draw_wheel(cv, 50, 24, r=4, hub_ramp="steel")

    # SWUNG-OPEN Front Door (angled outward toward viewer at x=33..45, y=10..28!)
    # Window frame of open door
    cv.outline_box(34, 10, 44, 16, c("glass", 2), c("navy", 0))
    cv.px(36, 13, c("glass", 5))
    cv.px(37, 12, c("glass", 6))
    # Outer white/blue/yellow door skin angled slightly down-right
    cv.outline_box(33, 16, 45, 27, c("white", 5), c("navy", 0))
    cv.hline(34, 44, 17, c("white", 6))
    cv.hline(34, 44, 19, c("yellow", 4))
    cv.rect(34, 20, 44, 23, c("blue", 3))
    cv.hline(34, 44, 23, c("blue", 2))
    # Side mirror & door handle on open door
    cv.rect(43, 14, 46, 17, c("white", 4))
    cv.px(45, 15, c("kuro", 1))
    cv.rect(35, 18, 38, 19, c("steel", 2))

    # Small orange/white barricade traffic cone behind trunk (x=1..6, y=22..29)
    cv.rect(1, 28, 6, 30, c("orange", 2))
    cv.rect(2, 25, 5, 28, c("orange", 4))
    cv.hline(2, 5, 26, c("white", 6))
    cv.rect(3, 22, 4, 25, c("orange", 5))
    return cv


# ---------------------------------------------------------------------------
# 4. oz-prop-jangseung-totem-pair (prop, 3x3 = 48x48)
# ---------------------------------------------------------------------------

def make_jangseung_totem_pair() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Ground shadow under stone cairn + twin totems
    cv.ellipse_fill(24, 43, 20, 3.8, c("asphalt", 0))

    # --- Back layer of Seonangdang stone mound (x=5..43, y=32..43) ---
    cv.ellipse_fill(24, 38, 18, 5.5, c("stone", 0))
    for scx, scy, srx, sry, st in [
        (10, 36, 3, 2, 3), (18, 35, 3, 2, 4), (24, 34, 4, 2, 3),
        (30, 35, 3, 2, 4), (38, 36, 3, 2, 2), (24, 37, 4, 2, 4),
    ]:
        cv.ellipse_fill(scx, scy, srx, sry, c("stone", st))
        cv.px(scx - 1, scy - 1, c("stone", min(6, st + 1)))

    # --- Left Totem: 천하대장군 (Male General, taller x=7..19, y=3..41) ---
    # Traditional black Samo / Gat-style official cap (3/4 top crown visible!)
    cv.outline_box(6, 6, 20, 10, c("kuro", 2), c("kuro", 0))
    cv.hline(7, 19, 7, c("kuro", 4))  # 3/4 cap brim top highlight
    cv.outline_box(9, 2, 17, 7, c("kuro", 2), c("kuro", 0))
    cv.rect(10, 3, 16, 5, c("kuro", 3))  # 3/4 top of crown
    cv.px(11, 3, c("kuro", 5))

    # Carved weathered cedar log body (x=8..18, y=10..41)
    for y in range(10, 41):
        for x in range(8, 18):
            if x in (8, 17):
                col = c("wood", 0)
            elif x <= 10:
                col = c("cedar", 4 if y % 4 != 0 else 3)
            elif x <= 14:
                col = c("cedar", 3 if (x + y) % 5 != 0 else 2)
            else:
                col = c("wood", 2 if y % 3 != 0 else 1)
            cv.px(x, y, col)

    # Fierce carved face (y=10..22): bulging white/gold eyes, flared nose, fanged grin
    # Brow ridge
    cv.hline(9, 17, 11, c("wood", 1))
    cv.px(10, 10, c("cedar", 5))
    cv.px(15, 10, c("cedar", 4))
    # Bulging eyes
    cv.rect(9, 12, 12, 15, c("white", 5))
    cv.rect(14, 12, 17, 15, c("white", 5))
    cv.px(10, 13, c("kuro", 0))
    cv.px(15, 13, c("kuro", 0))
    cv.px(9, 12, c("yellow", 4))
    cv.px(14, 12, c("yellow", 4))
    # Triangular bulbous nose
    cv.rect(12, 14, 14, 17, c("cedar", 5))
    cv.rect(11, 16, 15, 18, c("cedar", 4))
    cv.px(11, 17, c("wood", 0))
    cv.px(14, 17, c("wood", 0))
    # Bared fanged grimace + jagged wooden beard notches
    cv.rect(9, 18, 17, 21, c("red", 1))
    for fx in (10, 12, 14, 16):
        cv.px(fx, 18, c("white", 6))
        cv.px(fx, 20, c("white", 5))
    cv.hline(9, 17, 22, c("wood", 1))
    cv.px(11, 23, c("wood", 1))
    cv.px(13, 23, c("wood", 1))
    cv.px(15, 23, c("wood", 1))

    # Planed lighter belly plaque + vertical calligraphy strokes (`天下大將軍`)
    cv.rect(10, 25, 16, 38, c("cedar", 5))
    cv.vline(10, 25, 38, c("cedar", 6))
    for cy_mark in (26, 28, 30, 32, 34, 36):
        cv.hline(12, 15, cy_mark, c("kuro", 0))
        if cy_mark in (28, 32, 36):
            cv.px(13, cy_mark + 1, c("kuro", 1))

    # --- Right Totem: 지하여장군 (Female General, x=29..40, y=7..41) ---
    # Carved topknot crown + crimson shaman headband (3/4 top visible)
    cv.outline_box(31, 5, 38, 9, c("wood", 2), c("wood", 0))
    cv.hline(32, 37, 6, c("cedar", 4))
    cv.rect(29, 9, 40, 12, c("red", 3))
    cv.hline(29, 40, 9, c("red", 4))
    cv.hline(29, 40, 11, c("red", 1))

    # Carved trunk body (x=30..39, y=12..41)
    for y in range(12, 41):
        for x in range(30, 40):
            if x in (30, 39):
                col = c("wood", 0)
            elif x <= 32:
                col = c("cha", 5 if y % 4 != 0 else 4)
            elif x <= 36:
                col = c("cha", 4 if (x + y) % 5 != 0 else 3)
            else:
                col = c("cha", 2 if y % 3 != 0 else 1)
            cv.px(x, y, col)

    # Eerie female Jangseung face: slanted eyes, vermilion rouge spots (`연지곤지`), grin
    cv.rect(31, 14, 34, 16, c("white", 5))
    cv.rect(36, 14, 39, 16, c("white", 5))
    cv.px(32, 15, c("kuro", 0))
    cv.px(37, 15, c("kuro", 0))
    # Forehead + cheek vermilion dots (`곤지·연지`)
    cv.px(34, 12, c("red", 4))
    cv.rect(31, 17, 33, 19, c("red", 4))
    cv.rect(37, 17, 39, 19, c("red", 3))
    # Nose & eerie grin
    cv.rect(34, 16, 36, 19, c("cha", 6))
    cv.rect(32, 20, 38, 22, c("red", 2))
    cv.px(33, 20, c("white", 5))
    cv.px(35, 20, c("white", 5))
    cv.px(37, 20, c("white", 5))

    # Belly calligraphy plaque (`地下女將軍`)
    cv.rect(32, 25, 37, 38, c("cha", 6))
    for cy_mark in (26, 28, 31, 33, 35):
        cv.hline(33, 36, cy_mark, c("kuro", 0))
        if cy_mark in (28, 33):
            cv.px(34, cy_mark + 1, c("kuro", 1))

    # --- Sacred Geumjul Rope strung between the two totems (x=17..31, y=23..28) ---
    for x in range(17, 31):
        sag = 2 if 21 <= x <= 26 else (1 if 19 <= x <= 28 else 0)
        ry = 23 + sag
        cv.px(x, ry, c("straw", 5 if x % 2 == 0 else 3))
        cv.px(x, ry + 1, c("straw", 2))
    # Hanging Hanji paper talismans & yellow talisman on Geumjul
    for hx, hy in [(19, 25), (26, 25)]:
        cv.rect(hx, hy, hx + 2, hy + 4, c("white", 6))
        cv.px(hx + 1, hy + 3, c("coolwhite", 3))
    draw_talisman(cv, 22, 25, 3, 5)

    # --- Front Seonangdang cobbles, moss tufts & burning ritual candle ---
    for scx, scy, srx, sry, st in [
        (7, 40, 3, 2, 3), (13, 41, 4, 2, 4), (20, 40, 4, 2, 5),
        (27, 41, 4, 2, 3), (34, 41, 4, 2, 4), (40, 40, 3, 2, 2),
    ]:
        cv.ellipse_fill(scx, scy + 1, srx, sry, c("stone", 0))
        cv.ellipse_fill(scx, scy, srx - 0.2, sry - 0.2, c("stone", st))
        cv.px(scx - 1, scy - 1, c("stone", min(6, st + 1)))
    # Moss patches on stones
    cv.rect(15, 39, 17, 41, c("moss", 3))
    cv.rect(30, 39, 32, 41, c("moss", 2))
    # Lit white ritual candle on central flat offering stone
    cv.rect(23, 36, 25, 40, c("white", 6))
    cv.px(24, 39, c("coolwhite", 3))
    cv.px(23, 34, c("yellow", 5))
    cv.px(23, 35, c("orange", 4))
    return cv


# ---------------------------------------------------------------------------
# 5. oz-prop-exorcism-ritual-table (low_furniture, 4x2 = 64x32)
# ---------------------------------------------------------------------------

def make_exorcism_ritual_table() -> Canvas:
    cv = Canvas(4, 2)  # 64x32

    # Ground shadow under table legs & fallen talismans
    cv.rect(5, 27, 60, 30, c("asphalt", 0))
    cv.rect(8, 30, 57, 31, c("asphalt", 0))

    # --- Traditional Red-Brown Lacquered Wood Ritual Table (`교자상`) ---
    # Back table legs
    cv.rect(9, 22, 12, 27, c("darkwood", 1))
    cv.rect(52, 22, 55, 27, c("darkwood", 1))
    # Front cabriole table legs
    for lx in (6, 23, 39, 55):
        cv.rect(lx, 21, lx + 3, 29, c("darkwood", 2))
        cv.vline(lx, 21, 28, c("wood", 4))
        cv.vline(lx + 2, 21, 29, c("darkwood", 0))
        cv.hline(lx, lx + 3, 28, c("darkwood", 0))

    # Carved front apron + crimson shaman cloth runner (`홍포` + yellow talismans)
    cv.outline_box(5, 18, 59, 23, c("darkwood", 3), c("darkwood", 0))
    cv.hline(6, 58, 19, c("wood", 4))
    # Red ritual altar valance in center (`x=19..45, y=19..25`)
    cv.outline_box(19, 19, 45, 25, c("red", 2), c("red", 0))
    cv.hline(20, 44, 20, c("red", 4))
    cv.hline(20, 44, 23, c("yellow", 4))  # gold trim border
    draw_talisman(cv, 22, 20, 2, 4)
    draw_talisman(cv, 40, 20, 2, 4)

    # 3/4 Visible Tabletop Plane (`x=4..60, y=8..19` — generous 38% top plane!)
    cv.outline_box(4, 8, 60, 19, c("wood", 3), c("darkwood", 0))
    cv.hline(5, 59, 9, c("wood", 5))
    cv.vline(5, 9, 18, c("wood", 4))
    cv.hline(5, 59, 17, c("darkwood", 2))
    # White Hanji ritual paper mat spread across tabletop
    cv.rect(9, 10, 55, 17, c("white", 5))
    cv.hline(9, 55, 10, c("white", 6))
    cv.hline(9, 55, 16, c("coolwhite", 3))

    # --- Ritual Offerings on Tabletop ---
    # 1. Left & Right Tall Brass Candlesticks (`촛대`, x=7..10 & x=54..57)
    for cx in (8, 55):
        cv.rect(cx - 1, 13, cx + 2, 16, c("yellow", 3))
        cv.hline(cx - 1, cx + 2, 13, c("yellow", 5))
        cv.vline(cx, 9, 13, c("yellow", 4))
        cv.rect(cx, 5, cx + 2, 9, c("white", 6))
        cv.px(cx, 2, c("yellow", 5))
        cv.px(cx, 3, c("orange", 5))
        cv.px(cx + 1, 3, c("orange", 4))
        cv.px(cx, 4, c("red", 4))

    # 2. Three-Color Fruit Pyramids (`삼색 과일`: red apples, yellow pears, jujubes)
    # Red apples (`홍동` on right-mid x=39..45, y=7..14)
    cv.ellipse_fill(42, 13, 3.8, 1.8, c("yellow", 3))  # brass dish
    for ax, ay in [(40, 11), (42, 11), (44, 11), (41, 9), (43, 9), (42, 7)]:
        cv.rect(ax, ay, ax + 2, ay + 2, c("red", 3))
        cv.px(ax, ay, c("red", 5))
    # Yellow pears (`백서` on left-mid x=13..19, y=7..14)
    cv.ellipse_fill(16, 13, 3.8, 1.8, c("yellow", 3))
    for px0, py0 in [(14, 11), (16, 11), (18, 11), (15, 9), (17, 9), (16, 7)]:
        cv.rect(px0, py0, px0 + 2, py0 + 2, c("yellow", 4))
        cv.px(px0, py0, c("yellow", 5))
    # Stacked Sirutteok rice cake (`시루떡`, x=20..25, y=8..14)
    cv.outline_box(20, 9, 25, 14, c("brick", 2), c("wood", 0))
    cv.hline(21, 24, 10, c("white", 5))
    cv.hline(21, 24, 12, c("white", 5))

    # 3. Centerpiece: Steamed Pig's Head (`돼지머리`, x=27..37, y=4..15) on brass platter!
    cv.ellipse_fill(32, 14, 5.5, 2.2, c("yellow", 3))
    cv.ellipse_fill(32, 13, 4.5, 1.6, c("yellow", 5))
    # Ears
    cv.rect(27, 5, 30, 8, c("pink", 3))
    cv.px(28, 6, c("pink", 2))
    cv.rect(34, 5, 37, 8, c("pink", 3))
    cv.px(35, 6, c("pink", 2))
    # Plump head dome + snout
    cv.ellipse_fill(32, 9, 4.5, 4.0, c("kinari", 4))
    cv.ellipse_fill(31, 8, 3.2, 2.8, c("kinari", 5))
    # Closed smiling eyes
    cv.hline(29, 31, 8, c("wood", 1))
    cv.hline(33, 35, 8, c("wood", 1))
    # Pink snout with two nostrils
    cv.outline_box(30, 9, 34, 12, c("pink", 4), c("pink", 2))
    cv.px(31, 10, c("red", 1))
    cv.px(32, 10, c("red", 1))
    # Folded white envelope / bill tucked into smiling mouth!
    cv.rect(30, 12, 34, 14, c("white", 6))
    cv.px(31, 13, c("teal", 4))

    # 4. Shaman Brass Bell Cluster (`무구 칠성방울`) & Five-Color Fan (`부채`, x=46..53, y=9..16)
    # Brass bells + red/blue handle ribbon
    cv.rect(47, 10, 50, 13, c("yellow", 4))
    cv.px(47, 10, c("yellow", 5))
    cv.px(49, 11, c("yellow", 2))
    cv.hline(49, 53, 13, c("red", 4))
    cv.hline(49, 53, 14, c("blue", 4))
    cv.hline(50, 53, 15, c("green", 4))

    # 5. Front-Center Bronze Incense Burner (`향로`) + Liquor Cups (`술잔`)
    cv.outline_box(30, 14, 34, 18, c("steel", 3), c("steel", 0))
    cv.hline(31, 33, 14, c("straw", 4))
    cv.px(31, 13, c("red", 4))
    cv.px(32, 11, c("coolwhite", 4))
    cv.px(31, 10, c("coolwhite", 5))
    # Twin brass cups flanking censer
    cv.rect(26, 14, 28, 16, c("yellow", 4))
    cv.rect(36, 14, 38, 16, c("yellow", 4))
    return cv


# ---------------------------------------------------------------------------
# 6. oz-prop-talisman-sealed-well (structure, 3x3 = 48x48)
# ---------------------------------------------------------------------------

def make_talisman_sealed_well() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Ground shadow + damp moss creep around well base
    cv.ellipse_fill(25, 39, 19, 6.2, c("asphalt", 0))

    # --- Weathered Timber Winch Frame Posts (back/side frame x=7..40, y=3..28) ---
    # Crossbeam overhead (`y=4..8`) with snapped rope + Geumjul
    cv.outline_box(6, 4, 42, 8, c("darkwood", 3), c("darkwood", 0))
    cv.hline(7, 41, 5, c("wood", 4))
    # Left & right upright posts (`x=8..11` and `x=37..40`)
    for px0 in (8, 37):
        cv.outline_box(px0, 4, px0 + 4, 26, c("darkwood", 2), c("darkwood", 0))
        cv.vline(px0 + 1, 5, 25, c("wood", 3))
    # Wooden winch roller + tangled rope + Geumjul straw cord across beam
    cv.rect(18, 7, 30, 10, c("wood", 2))
    cv.hline(18, 30, 7, c("straw", 4))
    cv.vline(23, 9, 15, c("straw", 3))
    draw_talisman(cv, 13, 7, 2, 4)
    draw_talisman(cv, 32, 7, 2, 4)

    # --- 3/4 Cylindrical Stone Well Wall (x=7..41, y=16..42) ---
    # Lower front wall cylinder
    for y in range(22, 42):
        curve = 0
        if y >= 39:
            curve = (y - 38) * 2
        lx, rx = 7 + curve, 41 - curve
        row_idx = (y - 22) // 4
        off = 3 if row_idx % 2 else 0
        for x in range(lx, rx):
            if x in (lx, rx - 1) or y == 41:
                col = c("stone", 0)
            elif (y - 22) % 4 == 3 or (x + off) % 7 == 0:
                col = c("stone", 1)  # mortar joint
            else:
                rel = (x - lx) / max(1, rx - lx)
                tone = 4 if rel < 0.32 else (3 if rel < 0.68 else 2)
                if (x // 7 + row_idx) % 3 == 0:
                    tone = max(1, tone - 1)
                col = c("stone", tone)
            cv.px(x, y, col)

    # Damp moss & dark cursed seepage stains on front stones
    for mx, my, mw in [(10, 37, 5), (16, 39, 6), (31, 38, 6), (25, 40, 5)]:
        cv.rect(mx, my, mx + mw, my + 2, c("moss", 2))
        cv.px(mx + 1, my, c("moss", 3))
    cv.vline(19, 28, 35, c("maple", 1))
    cv.vline(20, 28, 33, c("maple", 2))

    # --- 3/4 Top Rim + Heavy Nailed Wooden Sealing Lid (`나무 뚜껑`, y=14..28) ---
    # Outer granite well rim (top plane ellipse)
    cv.ellipse_fill(24, 22, 17.5, 7.2, c("stone", 0))
    cv.ellipse_fill(24, 21, 16.5, 6.4, c("stone", 4))
    cv.ellipse_fill(23, 20, 14.5, 5.2, c("stone", 5))
    # Dark abyss gap under lid
    cv.ellipse_fill(24, 21, 13.5, 4.8, c("ink", 0))

    # Rounded/Octagonal thick wooden plank lid fitted tightly over the stone mouth!
    for py in range(15, 26):
        dy = abs(py - 20.0)
        trim = int(dy * 1.1)
        lx, rx = 10 + trim, 38 - trim
        plank_row = (py - 15) % 3
        for px0 in range(lx, rx):
            if px0 in (lx, rx - 1) or py in (15, 25):
                col = c("darkwood", 0)
            elif plank_row == 2:
                col = c("darkwood", 1)
            elif plank_row == 0:
                col = c("wood", 4 if px0 < 26 else 3)
            else:
                col = c("wood", 3 if px0 < 28 else 2)
            cv.px(px0, py, col)
    # Eerie dark gaps peeking between planks + iron nail heads
    cv.hline(17, 22, 18, c("ink", 0))
    cv.hline(26, 31, 21, c("ink", 0))
    for nx, ny in [(13, 18), (34, 18), (12, 21), (35, 21), (15, 23), (32, 23)]:
        cv.px(nx, ny, c("steel", 5))

    # --- Crisscrossing Heavy Iron Chains (`쇠사슬`) + Padlock ---
    # Diagonal X chains across the wooden lid
    for step in range(24):
        cx1 = 12 + step
        cy1 = 16 + (step * 9) // 24
        cx2 = 35 - step
        cy2 = 16 + (step * 9) // 24
        col_hi = c("steel", 5 if step % 2 == 0 else 2)
        col_sh = c("steel", 0)
        cv.px(cx1, cy1, col_hi)
        cv.px(cx1, cy1 + 1, col_sh)
        cv.px(cx2, cy2, col_hi)
        cv.px(cx2, cy2 + 1, col_sh)
    # Vertical chains hanging down front stone wall (`x=16, 24, 31`)
    for chx in (15, 24, 32):
        for chy in range(25, 36):
            cv.px(chx, chy, c("steel", 4 if chy % 2 == 0 else 1))
            cv.px(chx + 1, chy, c("steel", 0))
    # Horizontal binding chain around waist of well (`y=30..32`)
    for chx in range(8, 40):
        cv.px(chx, 30, c("steel", 4 if chx % 2 == 0 else 1))
        cv.px(chx, 31, c("steel", 0))
    # Heavy rusted iron padlock at front center (`x=22..27, y=28..34`)
    cv.outline_box(22, 29, 27, 34, c("cha", 4), c("kuro", 0))
    cv.px(23, 30, c("yellow", 4))
    cv.px(24, 31, c("kuro", 0))  # keyhole

    # --- Crimson Cinnabar Yellow Talismans (`주사 부적`) Sealing Lid & Wall ---
    draw_talisman(cv, 22, 18, 4, 5)           # big center lid seal
    draw_talisman(cv, 14, 20, 3, 5, angle_dx=1)
    draw_talisman(cv, 30, 19, 3, 5, angle_dx=-1)
    draw_talisman(cv, 18, 29, 3, 6)           # front stone wall talismans
    draw_talisman(cv, 28, 29, 3, 6)
    draw_talisman(cv, 11, 26, 3, 5)
    return cv


# ---------------------------------------------------------------------------
# 7. oz-str-jersey-wire-wall-h (structure, 4x2 = 64x32)
# ---------------------------------------------------------------------------

def make_jersey_wire_wall_h() -> Canvas:
    cv = Canvas(4, 2)  # 64x32

    # Ground contact shadow
    cv.rect(1, 28, 63, 31, c("asphalt", 0))

    # --- Twin Interlocked Concrete Jersey Barriers (`x=1..32` and `x=32..63`) ---
    for seg_x0, seg_x1 in [(1, 32), (32, 63)]:
        # Unified sculpted Jersey barrier silhouette (narrow top crest -> sloped face -> wide foot)
        # 1. Narrow 3/4 Top Crest Plane (`y=12..15`)
        cv.outline_box(seg_x0 + 1, 12, seg_x1 - 1, 16, c("concrete", 5), c("concrete", 0))
        cv.hline(seg_x0 + 2, seg_x1 - 2, 13, c("concrete", 6))

        # 2. Sloped Upper Concrete Face (`y=15..24`) seamlessly fused with top crest
        cv.outline_box(seg_x0, 15, seg_x1, 24, c("concrete", 3), c("concrete", 0))
        cv.hline(seg_x0 + 2, seg_x1 - 2, 15, c("concrete", 5))  # bright bevel crease, no dark box split!
        cv.hline(seg_x0 + 1, seg_x1 - 1, 16, c("concrete", 4))
        # Lifting crane holes near top
        cv.rect(seg_x0 + 7, 16, seg_x0 + 10, 18, c("concrete", 0))
        cv.rect(seg_x1 - 10, 16, seg_x1 - 7, 18, c("concrete", 0))

        # Yellow & Black Diagonal Hazard Chevron Band (`y=19..22`)
        for x in range(seg_x0 + 2, seg_x1 - 2):
            for y in range(19, 22):
                stripe = ((x + y) // 3) % 2 == 0
                cv.px(x, y, c("yellow", 4 if y == 19 else 3) if stripe else c("kuro", 1))

        # 3. Flared Wide Bottom Foot (`y=23..29`) with chamfer highlight & forklift drainage slots
        cv.outline_box(seg_x0, 23, seg_x1, 29, c("concrete", 2), c("concrete", 0))
        cv.hline(seg_x0 + 1, seg_x1 - 1, 23, c("concrete", 4))
        cv.hline(seg_x0 + 1, seg_x1 - 1, 27, c("concrete", 1))
        # Drainage slots at bottom
        cv.rect(seg_x0 + 6, 27, seg_x0 + 11, 29, c("asphalt", 0))
        cv.rect(seg_x1 - 11, 27, seg_x1 - 6, 29, c("asphalt", 0))

    # Weathering cracks, chipped concrete & dried blood stain on right barrier
    cv.vline(19, 16, 19, c("concrete", 1))
    cv.px(20, 18, c("concrete", 1))
    cv.rect(45, 16, 49, 19, c("maple", 2))
    cv.px(47, 19, c("maple", 1))
    # Yellow talisman slapped onto barrier joint!
    draw_talisman(cv, 30, 16, 3, 5)

    # --- Angled Steel V-Brackets + True Open-Loop Helical Concertina Razor Wire (`y=2..12`) ---
    for post_x in (8, 24, 39, 55):
        cv.vline(post_x, 6, 13, c("steel", 2))
        cv.px(post_x - 1, 5, c("steel", 3))
        cv.px(post_x + 1, 5, c("steel", 4))

    # First pass: back dark helical arcs (open transparent centers!)
    for loop_cx in range(6, 60, 7):
        for deg_x in range(-4, 5):
            for deg_y in range(-5, 6):
                d = (deg_x / 4.2) ** 2 + (deg_y / 4.8) ** 2
                if 0.68 <= d <= 1.05 and deg_x >= 0:
                    cv.px(loop_cx + deg_x, 7 + deg_y, c("steel", 1))
    # Second pass: front bright helical arcs curving forward + razor barb glints
    for loop_cx in range(6, 60, 7):
        for deg_x in range(-4, 5):
            for deg_y in range(-5, 6):
                d = (deg_x / 4.2) ** 2 + (deg_y / 4.8) ** 2
                if 0.68 <= d <= 1.05 and deg_x <= 1:
                    tone = 5 if deg_y < 0 else (4 if deg_y < 3 else 2)
                    cv.px(loop_cx + deg_x, 7 + deg_y, c("steel", tone))
        # Crisp razor barb glints on outer circumference
        cv.px(loop_cx - 1, 2, c("white", 6))
        cv.px(loop_cx - 4, 6, c("steel", 6))
        cv.px(loop_cx + 2, 3, c("steel", 5))
        cv.px(loop_cx, 11, c("steel", 3))
    # Snagged red warning cloth scrap fluttering on razor barb
    cv.rect(25, 6, 27, 10, c("red", 3))
    cv.px(25, 6, c("red", 4))
    return cv


# ---------------------------------------------------------------------------
# 8. oz-str-chainlink-fence-h (structure, 4x2 = 64x32)
# ---------------------------------------------------------------------------

def make_chainlink_fence_h() -> Canvas:
    cv = Canvas(4, 2)  # 64x32

    # Ground shadow strip under bottom rail & post anchors
    cv.rect(0, 28, 64, 30, c("asphalt", 0))
    for px0 in (0, 30, 59):
        cv.rect(px0, 28, px0 + 5, 31, c("asphalt", 0))

    # --- See-through Diamond Chainlink Wire Lattice (`y=7..25`) ---
    for y in range(7, 25):
        for x in range(1, 63):
            # Clean diagonal diamond mesh leaving ~65% transparent holes!
            d1 = (x + y) % 4 == 0
            d2 = (x - y) % 4 == 0
            if d1 and d2:
                cv.px(x, y, c("steel", 5))  # bright wire knot intersection
            elif d1:
                cv.px(x, y, c("steel", 3))
            elif d2 and (x + y) % 2 == 0:
                cv.px(x, y, c("steel", 2))

    # Top & Bottom Galvanized Horizontal Rails
    cv.hline(0, 64, 6, c("steel", 5))
    cv.hline(0, 64, 7, c("steel", 1))
    cv.hline(0, 64, 24, c("steel", 4))
    cv.hline(0, 64, 25, c("steel", 1))

    # Barbed security top strands (`y=2..5`)
    for sy in (2, 4):
        for x in range(0, 64):
            if x % 2 == 0:
                cv.px(x, sy, c("steel", 3))
            if x % 7 == 3:
                cv.px(x, sy - 1, c("steel", 5))
                cv.px(x + 1, sy + 1, c("steel", 1))

    # Three Sturdy Vertical Steel Posts + Concrete Footing Collars (`x=1..4`, `31..34`, `60..63`)
    for px0 in (1, 31, 60):
        # Concrete anchor collar at base (3/4 top visible)
        cv.outline_box(px0 - 1, 25, px0 + 4, 29, c("concrete", 3), c("concrete", 0))
        cv.hline(px0, px0 + 3, 26, c("concrete", 5))
        # Vertical round galvanized pipe
        cv.vline(px0, 4, 26, c("steel", 5))
        cv.vline(px0 + 1, 4, 26, c("steel", 3))
        cv.vline(px0 + 2, 4, 26, c("steel", 1))
        # Angled barbed-wire top arm + cap
        cv.px(px0, 2, c("steel", 5))
        cv.px(px0 + 1, 3, c("steel", 4))
        cv.px(px0 + 1, 1, c("steel", 6))

    # --- Enlarged Bright Yellow `'감염위험'` Warning Sign (`39x14px`, x=4..43, y=8..22) ---
    cv.outline_box(4, 8, 43, 22, c("yellow", 4), c("ink", 0))
    cv.hline(5, 42, 9, c("yellow", 5))
    cv.hline(5, 42, 20, c("yellow", 3))
    # Corner mounting rivets / wire ties onto chainlink mesh
    for rx, ry in [(4, 10), (4, 19), (42, 10), (42, 19)]:
        cv.px(rx, ry, c("steel", 5))

    # Crisp 8x10 Hangul pixel glyphs: `감` `염` `위` `험` (8px wide each + 1px gap = 35px at x=6..41, y=10..20)
    glyphs_gam_yeom_wi_heom = [
        # 감 (x=6..14)
        [
            "####.#..",
            "...#.#..",
            "...#.###",
            "...#.#..",
            "...#.#..",
            "........",
            ".######.",
            ".#....#.",
            ".#....#.",
            ".######.",
        ],
        # 염 (x=15..23)
        [
            ".##....#",
            "#..#.###",
            "#..#...#",
            "#..#.###",
            ".##....#",
            "........",
            ".######.",
            ".#....#.",
            ".#....#.",
            ".######.",
        ],
        # 위 (x=24..32)
        [
            ".###...#",
            "#...#..#",
            "#...#..#",
            ".###...#",
            ".......#",
            "######.#",
            "..#....#",
            "..#....#",
            "..#....#",
            "..#....#",
        ],
        # 험 (x=33..41)
        [
            ".##....#",
            "####...#",
            ".......#",
            ".##..###",
            "#..#...#",
            ".##....#",
            "........",
            ".######.",
            ".#....#.",
            ".######.",
        ],
    ]
    for g_idx, rows in enumerate(glyphs_gam_yeom_wi_heom):
        gx0 = 6 + g_idx * 9
        for ry, row_str in enumerate(rows):
            for rx, ch in enumerate(row_str):
                if ch == "#":
                    cv.px(gx0 + rx, 10 + ry, c("ink", 0))

    # Fluttering Yellow/Black Quarantine Police Tape across right bay (`x=43..60, y=13..18`)
    for x in range(43, 60):
        sag = 2 if 49 <= x <= 54 else (1 if 46 <= x <= 57 else 0)
        ty = 13 + sag
        is_yel = (x // 2) % 2 == 0
        cv.px(x, ty, c("yellow", 5) if is_yel else c("kuro", 1))
        cv.px(x, ty + 1, c("yellow", 3) if is_yel else c("kuro", 0))
    # Torn dangling tape tail
    cv.vline(51, 16, 20, c("yellow", 4))
    cv.px(51, 18, c("kuro", 1))
    return cv


# ---------------------------------------------------------------------------
# 9. oz-str-chainlink-fence-v (structure, 1x4 = 16x64)
# ---------------------------------------------------------------------------

def make_chainlink_fence_v() -> Canvas:
    cv = Canvas(1, 4)  # 16x64

    # Ground contact shadow to the right of fence line
    cv.rect(9, 2, 13, 63, c("asphalt", 0))

    # Continuous foreshortened diamond wire mesh plane (`x=6..9, y=1..61`)
    for y in range(1, 61):
        for x in range(6, 10):
            if (x + y) % 3 == 0:
                cv.px(x, y, c("steel", 4 if x == 6 else 2))
            elif (y - x) % 4 == 0:
                cv.px(x, y, c("steel", 3))
    # Continuous top/bottom rails viewed in 3/4 vertical perspective
    cv.vline(6, 0, 61, c("steel", 5))
    cv.vline(9, 0, 61, c("steel", 1))
    # Barbed wire outrigger strand on right-top (`x=10`)
    for y in range(1, 60, 2):
        cv.px(10, y, c("steel", 3))
        if y % 8 == 1:
            cv.px(11, y, c("steel", 5))

    # Three 3/4 Galvanized Posts + Concrete Footing Collars (`y_base = 15, 38, 61`)
    for y_base in (16, 39, 62):
        y_top = max(0, y_base - 15)
        # Concrete floor collar
        cv.outline_box(4, y_base - 3, 11, y_base + 1, c("concrete", 3), c("concrete", 0))
        cv.hline(5, 10, y_base - 2, c("concrete", 5))
        # Steel post shaft
        cv.vline(6, y_top, y_base - 2, c("steel", 5))
        cv.vline(7, y_top, y_base - 2, c("steel", 3))
        cv.vline(8, y_top, y_base - 2, c("steel", 1))
        # Bright 3/4 post cap + barbed wire arm
        cv.rect(6, y_top, 9, y_top + 2, c("steel", 6))
        cv.px(9, y_top + 1, c("steel", 4))
        cv.px(10, y_top, c("steel", 5))

    # Small yellow/red quarantine warning tag wired mid-span (`y=24..31`)
    cv.outline_box(5, 24, 10, 31, c("yellow", 4), c("kuro", 0))
    cv.hline(6, 9, 25, c("red", 3))
    cv.px(7, 27, c("kuro", 0))
    cv.px(7, 29, c("kuro", 1))
    return cv


# ---------------------------------------------------------------------------
# 10. oz-prop-shaman-bamboo-flags (prop, 2x4 = 32x64)
# ---------------------------------------------------------------------------

def make_shaman_bamboo_flags() -> Canvas:
    cv = Canvas(2, 4)  # 32x64

    # Ground shadow
    cv.ellipse_fill(17, 59, 12, 3.2, c("asphalt", 0))

    # --- Carved Granite Mortar Base & Stabilizing Stones (`x=6..26, y=49..61`) ---
    cv.ellipse_fill(16, 56, 9.5, 4.5, c("stone", 0))
    # Main cylindrical carved stone flag stand (`기대돌`)
    cv.outline_box(9, 49, 23, 59, c("stone", 3), c("stone", 0))
    cv.hline(10, 22, 50, c("stone", 5))  # 3/4 top rim
    cv.hline(10, 22, 51, c("stone", 4))
    # Geumjul straw rope + talisman tied around stone holder
    cv.hline(9, 23, 54, c("straw", 4))
    cv.hline(9, 23, 55, c("straw", 2))
    draw_talisman(cv, 15, 54, 2, 4)
    # Flanking river cobbles
    for scx, scy, st in [(8, 58, 3), (23, 58, 2), (12, 59, 4), (19, 59, 3)]:
        cv.ellipse_fill(scx, scy, 2.8, 1.8, c("stone", st))
        cv.px(scx - 1, scy - 1, c("stone", min(6, st + 1)))

    # --- Two Tall Segmented Bamboo Poles (`신장대`) ---
    # Left taller pole (`x=12..14, y=4..51`)
    for y in range(4, 51):
        if y % 7 == 0:
            cv.px(12, y, c("wood", 2))
            cv.px(13, y, c("wood", 0))
        else:
            cv.px(12, y, c("straw", 5))
            cv.px(13, y, c("moss", 3))
    # Right slightly angled/shorter pole (`x=19..21, y=8..51`)
    for y in range(8, 51):
        if y % 7 == 3:
            cv.px(19, y, c("wood", 2))
            cv.px(20, y, c("wood", 0))
        else:
            cv.px(19, y, c("straw", 4))
            cv.px(20, y, c("moss", 2))

    # Leafy bamboo crown twigs at top of poles (`y=1..10`)
    for lx, ly, lw, tone in [
        (9, 2, 4, 5), (13, 1, 4, 6), (8, 5, 4, 4), (14, 4, 4, 4),
        (17, 6, 4, 5), (21, 5, 4, 5), (22, 8, 4, 3),
    ]:
        cv.hline(lx, lx + lw, ly, c("foliage", tone))
        cv.hline(lx + 1, lx + lw, ly + 1, c("foliage", max(1, tone - 2)))

    # --- Upper-Left White Shaman Flag (`백기`, x=2..12, y=8..26) ---
    for y in range(8, 26):
        wave = 1 if 13 <= y <= 19 else 0
        lx = 2 + wave
        for x in range(lx, 12):
            if x == lx or y in (8, 25):
                col = c("red", 3)  # red flame/serrated border trim!
            elif x == lx + 1:
                col = c("white", 6)
            elif (x + y) % 5 == 0:
                col = c("coolwhite", 3)  # cloth fold shadow
            else:
                col = c("white", 5)
            cv.px(x, y, col)
    # Red shaman seal / `卍` character in center of white flag
    cv.rect(6, 14, 9, 19, c("red", 3))
    cv.px(7, 15, c("white", 5))
    cv.px(7, 17, c("white", 5))
    # Serrated red pennant streamers on left edge
    for sy in (9, 13, 17, 21, 24):
        cv.px(1, sy, c("red", 4))

    # --- Mid-Right Crimson Shaman Flag (`홍기`, x=21..30, y=13..32) ---
    for y in range(13, 32):
        wave = 1 if 18 <= y <= 25 else 0
        rx = 30 - wave
        for x in range(21, rx):
            if x == rx - 1 or y in (13, 31):
                col = c("red", 1)
            elif y == 14 or x == 21:
                col = c("red", 4)
            elif (x - y) % 5 == 0:
                col = c("red", 2)
            else:
                col = c("red", 3)
            cv.px(x, y, col)
    # White sacred emblem (`신장기` star/trigram) on crimson flag
    cv.rect(24, 19, 27, 25, c("white", 6))
    cv.px(25, 21, c("red", 3))
    cv.px(25, 23, c("red", 3))

    # --- Hanging Red-and-Blue Silk Lantern (`청사초롱`, x=3..11, y=30..45) ---
    # Wooden cross-arm jutting from left bamboo pole (`x=6..12, y=29..31`)
    cv.hline(6, 13, 29, c("wood", 4))
    cv.hline(6, 13, 30, c("darkwood", 1))
    cv.vline(7, 30, 32, c("straw", 4))
    # Lantern top wooden rim (3/4 cap)
    cv.outline_box(4, 32, 11, 35, c("darkwood", 2), c("darkwood", 0))
    cv.hline(5, 10, 32, c("wood", 4))
    # Upper Crimson Silk Half (`홍사`, y=35..39) with warm candle glow center
    cv.outline_box(3, 35, 12, 39, c("red", 3), c("red", 0))
    cv.rect(5, 36, 9, 38, c("red", 5))
    cv.px(7, 37, c("orange", 5))
    cv.px(7, 38, c("yellow", 5))
    # Lower Deep-Blue Silk Half (`청사`, y=39..43)
    cv.outline_box(3, 39, 12, 43, c("blue", 3), c("navy", 0))
    cv.rect(5, 39, 9, 41, c("blue", 4))
    cv.px(7, 39, c("teal", 4))
    # Bottom wooden rim + crimson silk tassel (`y=43..47`)
    cv.hline(4, 11, 43, c("darkwood", 1))
    cv.vline(7, 44, 48, c("red", 4))
    cv.px(8, 46, c("red", 2))
    return cv


# ---------------------------------------------------------------------------
# 11. oz-prop-looted-carts-trash (prop, 3x2 = 48x32)
# ---------------------------------------------------------------------------

def make_looted_carts_trash() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Ground contact shadow
    cv.ellipse_fill(24, 27, 21, 3.8, c("asphalt", 0))

    # --- Stacked / Crushed Cardboard Ration Boxes (back-center x=18..34, y=4..19) ---
    cv.outline_box(19, 5, 33, 18, c("cedar", 3), c("wood", 0))
    # 3/4 open cardboard box top plane (`y=5..10`)
    cv.rect(20, 6, 32, 10, c("cedar", 5))
    cv.hline(20, 32, 6, c("cedar", 6))
    cv.rect(22, 7, 30, 9, c("wood", 1))     # dark open interior of looted box
    cv.hline(17, 21, 6, c("cedar", 4))      # bent open left flap
    cv.hline(31, 35, 7, c("cedar", 4))      # bent open right flap
    # Red Korean ramen/mart label stripe on front of box
    cv.rect(21, 12, 31, 15, c("red", 3))
    cv.hline(22, 28, 13, c("white", 6))

    # --- Toppled Supermarket Shopping Cart (`쓰러진 마트 쇼핑카트`, x=2..25, y=9..28) ---
    # Lying on its side with tapered 3D wire basket + bright red Korean mart handle!
    cv.outline_box(2, 12, 5, 22, c("red", 4), c("red", 0))
    cv.vline(3, 13, 21, c("red", 5))
    # Red plastic child-seat flap inside rear of basket
    cv.rect(6, 13, 9, 20, c("red", 3))

    # Tapered 3/4 Toppled Wire Basket Cage (`x=5..23, y=9..24`: wider at open front mouth x=22)
    # Dark interior shadow of open basket mouth (`x=19..23, y=10..23`)
    cv.outline_box(19, 10, 24, 23, c("kuro", 1), c("steel", 5))
    # Spilled groceries inside basket & tumbling out of open mouth
    cv.rect(11, 16, 15, 20, c("blue", 4))    # canned tuna/drink inside basket
    cv.rect(16, 17, 21, 21, c("orange", 4))  # ramen multi-pack spilling out!
    # Tapered top & bottom chrome frame rails
    for wx in range(5, 23):
        top_y = 11 - (wx - 5) // 9
        bot_y = 22 + (wx - 5) // 9
        mid_y = top_y + 4
        cv.px(wx, top_y, c("steel", 6))
        cv.px(wx, mid_y, c("steel", 5))
        cv.px(wx, bot_y, c("steel", 2))
        if wx % 3 == 1:
            cv.vline(wx, top_y + 1, bot_y, c("steel", 4 if wx < 15 else 3))
        elif wx % 2 == 0:
            cv.px(wx, mid_y + 3, c("steel", 3))
    cv.vline(5, 11, 23, c("steel", 5))

    # Side-sticking tubular base frame + 4 small caster wheels (`y=23..28`)
    cv.hline(5, 21, 25, c("steel", 3))
    for wcx, wcy in [(6, 24), (8, 27), (18, 24), (20, 27)]:
        cv.rect(wcx - 1, wcy - 1, wcx + 2, wcy + 2, c("kuro", 1))
        cv.px(wcx, wcy, c("steel", 5))
    # Spilled tin cans rolling on asphalt in front (`x=12..16, y=26..29`)
    cv.rect(12, 26, 15, 29, c("red", 4))
    cv.px(13, 26, c("steel", 5))

    # --- Korean Municipal Trash Bags (`종량제 쓰레기봉투`, x=26..45, y=10..29) ---
    # 1. Tall Teal/Green 50L Municipal Bag (`x=27..38, y=11..27`)
    cv.ellipse_fill(32, 21, 5.5, 6.2, c("teal", 0))
    cv.ellipse_fill(32, 20, 4.8, 5.4, c("teal", 3))
    cv.ellipse_fill(31, 18, 3.2, 3.6, c("teal", 4))
    cv.px(30, 17, c("teal", 5))  # plastic specular highlight
    # Tied bunny-ear knot at top (`y=9..14`)
    cv.rect(30, 10, 32, 13, c("teal", 4))
    cv.rect(33, 11, 35, 14, c("teal", 3))
    cv.hline(30, 35, 13, c("teal", 1))
    # Official municipal white/blue print band across belly
    cv.hline(29, 36, 20, c("white", 5))
    cv.hline(30, 35, 21, c("blue", 3))

    # 2. Plump White/Cream 20L Trash Bag (`x=36..46, y=15..28`) + torn spilled corner
    cv.ellipse_fill(41, 23, 4.8, 5.0, c("coolwhite", 0))
    cv.ellipse_fill(41, 22, 4.0, 4.2, c("coolwhite", 4))
    cv.ellipse_fill(40, 21, 2.5, 2.6, c("white", 6))
    # Bunny-ear knot + red district print
    cv.px(40, 16, c("white", 6))
    cv.px(42, 16, c("coolwhite", 4))
    cv.hline(40, 43, 17, c("coolwhite", 2))
    cv.hline(39, 44, 23, c("red", 3))
    # Crushed smaller cardboard box in front-center (`x=22..30, y=21..28`)
    cv.outline_box(22, 21, 30, 28, c("cedar", 4), c("wood", 1))
    cv.hline(23, 29, 22, c("cedar", 6))
    cv.hline(24, 28, 24, c("straw", 5))  # packing tape
    return cv


# ---------------------------------------------------------------------------
# 12. oz-prop-emergency-water-station (prop, 3x2 = 48x32)
# ---------------------------------------------------------------------------

def make_emergency_water_station() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Ground contact shadow under pallet + folding table
    cv.rect(2, 27, 46, 30, c("asphalt", 0))
    cv.rect(5, 30, 44, 31, c("asphalt", 0))

    # --- Left: Large Blue HDPE Emergency Water Tank (`대형 파란 급수통`, x=2..20, y=3..28) ---
    # Wooden pallet / crate stand (`x=2..20, y=22..28`) raising the spigot!
    cv.outline_box(2, 22, 20, 28, c("cedar", 3), c("wood", 0))
    cv.hline(3, 19, 23, c("cedar", 5))
    for sx in (5, 10, 15):
        cv.rect(sx, 25, sx + 3, 28, c("asphalt", 0))  # pallet fork slots

    # Cylindrical Blue Plastic Tank (`x=3..19, y=4..23`)
    for y in range(6, 23):
        is_rib = y in (10, 15, 19)
        for x in range(3, 19):
            if x in (3, 18) or y == 22:
                col = c("blue", 0)
            else:
                rel = (x - 3) / 15.0
                base_t = 4 if rel < 0.28 else (3 if rel < 0.65 else 2)
                if rel < 0.18 and not is_rib:
                    base_t = 5  # left vertical plastic sheen
                if is_rib:
                    base_t = max(1, base_t - 1)
                col = c("blue", base_t)
            cv.px(x, y, col)

    # 3/4 Elliptical Top Dome + Black Screw Manhole Lid (`y=3..8`)
    cv.ellipse_fill(11, 6, 8.0, 2.8, c("blue", 0))
    cv.ellipse_fill(11, 6, 7.0, 2.1, c("blue", 4))
    cv.ellipse_fill(10, 5, 5.2, 1.4, c("blue", 5))
    # Black circular screw cap at center of top plane
    cv.outline_box(9, 3, 14, 6, c("kuro", 2), c("kuro", 0))
    cv.hline(10, 13, 4, c("kuro", 4))

    # Crisp White `'급수'` Water-Drop Label (`x=7..15, y=11..16`)
    cv.outline_box(7, 11, 15, 16, c("white", 6), c("blue", 1))
    cv.rect(10, 12, 12, 15, c("blue", 4))
    cv.px(11, 13, c("glass", 6))

    # Red/Brass Dispense Spigot Valve at bottom-front + blue bucket underneath
    cv.rect(10, 19, 13, 22, c("steel", 4))
    cv.hline(9, 13, 19, c("red", 4))  # red valve lever
    cv.px(11, 22, c("glass", 5))       # water droplet!

    # --- Right: Relief Ration Distribution Table (`구호식량 배급대`, x=21..46, y=7..29) ---
    # Steel folding legs (`x=22..24` and `x=43..45`)
    cv.vline(22, 20, 29, c("steel", 4))
    cv.vline(23, 20, 29, c("steel", 1))
    cv.vline(43, 20, 29, c("steel", 4))
    cv.vline(44, 20, 29, c("steel", 1))
    # Extra water jug under table (`x=27..33, y=21..28`)
    cv.outline_box(27, 22, 33, 28, c("teal", 4), c("teal", 0))
    cv.px(28, 23, c("teal", 5))
    cv.rect(29, 21, 31, 22, c("blue", 4))

    # Civil-defense Blue & Yellow Banner Cloth hanging down front (`x=21..46, y=16..22`)
    cv.outline_box(21, 16, 46, 22, c("blue", 3), c("navy", 0))
    cv.hline(22, 45, 17, c("blue", 4))
    # Yellow civil-defense / relief band + crisp pixel text strokes (`구호`)
    cv.rect(24, 18, 43, 21, c("yellow", 4))
    cv.hline(26, 29, 19, c("kuro", 0))
    cv.hline(31, 35, 19, c("red", 3))   # red relief cross
    cv.vline(33, 18, 21, c("red", 3))
    cv.hline(37, 41, 19, c("kuro", 0))

    # 3/4 Tabletop Plane (`x=21..46, y=10..17`) covered with crisp white sheet
    cv.outline_box(21, 10, 46, 17, c("coolwhite", 4), c("coolwhite", 0))
    cv.rect(22, 11, 45, 16, c("white", 5))
    cv.hline(22, 45, 11, c("white", 6))

    # Stacked Emergency Ration Boxes + Bottled Water 6-Pack + First-Aid Kit on tabletop
    # Brown MRE / Ramen carton (`x=23..32, y=6..14`)
    cv.outline_box(23, 6, 32, 14, c("cedar", 4), c("wood", 0))
    cv.rect(24, 7, 31, 9, c("cedar", 5))   # 3/4 box top
    cv.hline(24, 31, 7, c("straw", 5))     # tape strip
    cv.rect(24, 10, 31, 12, c("red", 3))   # red emergency food label
    # Bottled water 6-pack (`x=33..39, y=7..14`)
    for bx in (33, 35, 37):
        cv.rect(bx, 8, bx + 2, 14, c("glass", 4))
        cv.px(bx, 9, c("glass", 6))
        cv.px(bx, 7, c("blue", 4))  # bottle caps!
    cv.hline(33, 39, 11, c("white", 6))  # shrink-wrap band
    # White & Red Medical / Sanitizer Box (`x=40..45, y=8..15`)
    cv.outline_box(40, 9, 45, 15, c("white", 6), c("coolwhite", 1))
    cv.hline(41, 44, 8, c("steel", 3))  # handle
    cv.px(42, 11, c("red", 3))
    cv.hline(41, 44, 12, c("red", 3))
    cv.px(42, 13, c("red", 3))
    return cv


# ---------------------------------------------------------------------------
# Build batch, verify/publish, and render 3x preview sheet to /tmp/preview_w19.png
# ---------------------------------------------------------------------------

def build_all() -> list[dict]:
    return [
        {
            "id": "oz-tree-sacred-dangsan",
            "name": "당산나무와 돌탑 제단",
            "type": "organic",
            "w": 3,
            "h": 4,
            "urbanClass": "tree-boulevard",
            "tags": ["occult", "korean", "tree", "dangsan", "shaman", "altar", "outdoor"],
            "description": "줄기에 금줄과 오색 비단 천이 묶인 거대 당산나무와 돌탑 제단",
            "canvas": make_sacred_dangsan(),
        },
        {
            "id": "oz-veh-quarantine-ambulance",
            "name": "방역 격리 구급차",
            "type": "vehicle",
            "w": 5,
            "h": 2,
            "urbanClass": "truck-side",
            "tags": ["quarantine", "vehicle", "ambulance", "119", "emergency", "outdoor"],
            "description": "경광등과 방역 마크가 붙은 119 격리 구급차",
            "canvas": make_quarantine_ambulance(),
        },
        {
            "id": "oz-veh-police-barricade-car",
            "name": "경찰 순찰차 바리케이드",
            "type": "vehicle",
            "w": 4,
            "h": 2,
            "urbanClass": "car-side",
            "tags": ["quarantine", "vehicle", "police", "barricade", "korean", "outdoor"],
            "description": "문이 열린 채 정차된 한국 백색/청색 경찰 순찰차 바리케이드",
            "canvas": make_police_barricade_car(),
        },
        {
            "id": "oz-prop-jangseung-totem-pair",
            "name": "천하대장군·지하여장군 목장승 쌍",
            "type": "prop",
            "w": 3,
            "h": 3,
            "tags": ["occult", "korean", "jangseung", "totem", "shaman", "outdoor"],
            "description": "천하대장군·지하여장군 목장승 한 쌍과 성황당 돌무더기",
            "canvas": make_jangseung_totem_pair(),
        },
        {
            "id": "oz-prop-exorcism-ritual-table",
            "name": "야외 굿판 제사상",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": ["occult", "korean", "ritual", "shaman", "table", "exorcism", "outdoor"],
            "description": "돼지머리·삼색 과일·촛대·향로·무구 방울이 차려진 야외 굿판 제사상",
            "canvas": make_exorcism_ritual_table(),
        },
        {
            "id": "oz-prop-talisman-sealed-well",
            "name": "부적 봉인 흉가 우물",
            "type": "structure",
            "w": 3,
            "h": 3,
            "tags": ["occult", "korean", "well", "talisman", "cursed", "sealed", "outdoor"],
            "description": "붉은 주사 부적과 쇠사슬 나무 뚜껑으로 봉인된 흉가 우물",
            "canvas": make_talisman_sealed_well(),
        },
        {
            "id": "oz-str-jersey-wire-wall-h",
            "name": "콘크리트 철조망 가로 방호벽",
            "type": "structure",
            "w": 4,
            "h": 2,
            "tags": ["quarantine", "barricade", "concrete", "razor-wire", "wall", "outdoor"],
            "description": "콘크리트 저지 방호벽 위 원형 면도날 철조망 가로 바리케이드",
            "canvas": make_jersey_wire_wall_h(),
        },
        {
            "id": "oz-str-chainlink-fence-h",
            "name": "감염위험 철망 가로 펜스",
            "type": "structure",
            "w": 4,
            "h": 2,
            "tags": ["quarantine", "fence", "chainlink", "warning", "barricade", "outdoor"],
            "description": "노란 감염위험 경고판과 통제선이 걸린 철망 가로 펜스",
            "canvas": make_chainlink_fence_h(),
        },
        {
            "id": "oz-str-chainlink-fence-v",
            "name": "철망 세로 펜스",
            "type": "structure",
            "w": 1,
            "h": 4,
            "tags": ["quarantine", "fence", "chainlink", "vertical", "barricade", "outdoor"],
            "description": "경고 표찰이 달린 철망 세로 펜스",
            "canvas": make_chainlink_fence_v(),
        },
        {
            "id": "oz-prop-shaman-bamboo-flags",
            "name": "점집 신장대 깃발과 청사초롱",
            "type": "prop",
            "w": 2,
            "h": 4,
            "tags": ["occult", "korean", "shaman", "bamboo", "flag", "lantern", "outdoor"],
            "description": "대나무 장대에 매단 붉고 흰 점집 신장대 깃발과 청사초롱",
            "canvas": make_shaman_bamboo_flags(),
        },
        {
            "id": "oz-prop-looted-carts-trash",
            "name": "쓰러진 마트 카트와 쓰레기 더미",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": ["quarantine", "zombie", "urban", "cart", "trash", "looted", "outdoor"],
            "description": "쓰러진 마트 쇼핑카트·종량제 쓰레기봉투·상자 더미",
            "canvas": make_looted_carts_trash(),
        },
        {
            "id": "oz-prop-emergency-water-station",
            "name": "비상 급수통과 구호식량 배급대",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": ["quarantine", "relief", "water", "ration", "emergency", "outdoor"],
            "description": "파란 플라스틱 대형 급수통과 비상식량 배급 테이블",
            "canvas": make_emergency_water_station(),
        },
    ]


def write_3x_preview(items: list[dict], out_path: Path = Path("/tmp/preview_w19.png")) -> None:
    """Compose a clean 3x nearest-neighbor visual QA sheet on mid-grey checkerboard."""
    scale = 3
    cols = 4
    cell_w = 88 * scale
    cell_h = 74 * scale
    pad = 8 * scale
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + pad * 2, rows * cell_h + pad * 2), (46, 44, 56, 255))

    for idx, it in enumerate(items):
        r_i, c_i = divmod(idx, cols)
        ox = pad + c_i * cell_w
        oy = pad + r_i * cell_h
        im1x = it["canvas"].im
        im3x = im1x.resize((im1x.width * scale, im1x.height * scale), Image.Resampling.NEAREST)
        # Subtle tile-grid backing box for footprint check
        bg = Image.new("RGBA", im3x.size, (68, 66, 82, 255))
        px_b = bg.load()
        for gy in range(im3x.height):
            for gx in range(im3x.width):
                if ((gx // (16 * scale)) + (gy // (16 * scale))) % 2 == 1:
                    px_b[gx, gy] = (60, 58, 74, 255)
        bx = ox + (cell_w - im3x.width) // 2
        by = oy + (cell_h - im3x.height) // 2
        sheet.paste(bg, (bx, by))
        sheet.alpha_composite(im3x, (bx, by))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"[w19] Wrote 3x preview -> {out_path} ({sheet.width}x{sheet.height})")


def main() -> None:
    items = build_all()
    verify_and_publish("w19", "occult-zombie", items)
    write_3x_preview(items)


if __name__ == "__main__":
    main()
