#!/usr/bin/env python3
"""Worker W09 — wasteland-ruins Vault & Bunker Interiors (12 pieces).

Authors 12 crisp 3/4 top-down indoor bunker/shanty walls, survival workstations,
hydroponics, decontamination shower, bunks, rations, filtration, medbay, and overseer desk
strictly locked to `fable-city.json` (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import Canvas, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Small pixel-sculpting helpers
# ---------------------------------------------------------------------------

def draw_rivets(cv: Canvas, xs: list[int], ys: list[int], hi_col, sh_col) -> None:
    for y in ys:
        for x in xs:
            cv.px(x, y, hi_col)
            cv.px(x, y + 1, sh_col)


def draw_hazard_stripes(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    period: int = 6,
    yel_i: int = 4,
    dark_ramp: str = "kuro",
    dark_i: int = 1,
) -> None:
    for y in range(y0, y1):
        for x in range(x0, x1):
            phase = (x + y) % period
            if phase < period // 2:
                col = c("yellow", yel_i if y == y0 else yel_i - 1)
            else:
                col = c(dark_ramp, dark_i)
            cv.px(x, y, col)


def draw_beveled_panel(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str,
    base_i: int,
    hi_i: int,
    sh_i: int,
    border_i: int,
) -> None:
    cv.rect(x0, y0, x1, y1, c(ramp, base_i))
    cv.hline(x0, x1, y0, c(ramp, border_i))
    cv.hline(x0, x1, y1 - 1, c(ramp, border_i))
    cv.vline(x0, y0, y1, c(ramp, border_i))
    cv.vline(x1 - 1, y0, y1, c(ramp, border_i))
    if x1 - x0 > 3 and y1 - y0 > 3:
        cv.hline(x0 + 1, x1 - 1, y0 + 1, c(ramp, hi_i))
        cv.vline(x0 + 1, y0 + 1, y1 - 1, c(ramp, hi_i))
        cv.hline(x0 + 1, x1 - 1, y1 - 2, c(ramp, sh_i))
        cv.vline(x1 - 2, y0 + 1, y1 - 1, c(ramp, sh_i))


def draw_gauge(cv: Canvas, cx: int, cy: int, r: int = 3, needle_dir: tuple[int, int] = (1, -1)) -> None:
    cv.ellipse_fill(cx, cy, r + 0.4, r + 0.4, c("kuro", 1))
    cv.ellipse_fill(cx, cy, r - 0.6, r - 0.6, c("white", 5))
    cv.px(cx - 1, cy - 1, c("white", 6))
    cv.px(cx, cy, c("red", 3))
    cv.px(cx + needle_dir[0], cy + needle_dir[1], c("red", 4))


# ---------------------------------------------------------------------------
# 1. wl-w12-in-bunker-wall (structure, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_bunker_wall() -> Canvas:
    cv = Canvas(4, 3)

    # Ground contact shadow (y=46..48)
    cv.rect(0, 46, 64, 48, c("asphalt", 0))
    cv.hline(0, 64, 45, c("kuro", 0))

    # --- 3/4 Top Bulkhead Crown Plane (y=1..12) ---
    cv.rect(0, 1, 64, 12, c("steel", 3))
    cv.hline(0, 64, 1, c("kuro", 1))          # rear outer contour
    cv.hline(0, 64, 2, c("steel", 5))         # rear flange highlight
    # Recessed cable-tray channel along top plane (y=4..8)
    cv.rect(0, 4, 64, 8, c("kuro", 2))
    cv.hline(0, 64, 4, c("kuro", 1))
    # Colored armored conduits lying inside top cable trough
    cv.hline(0, 64, 5, c("red", 3))
    cv.hline(0, 64, 6, c("blue", 4))
    cv.hline(0, 64, 7, c("yellow", 3))
    # Heavy cross-ribs bridging the top crown every 16px (tileable!)
    for rx in (0, 15, 31, 47, 62):
        w = 2 if rx in (0, 62) else 3
        cv.rect(rx, 2, min(64, rx + w), 12, c("steel", 4))
        cv.vline(rx, 2, 12, c("steel", 5))
        if rx + w - 1 < 64:
            cv.vline(rx + w - 1, 2, 12, c("steel", 2))
    # Sunlit front bevel lip of top plane (y=10..12)
    cv.hline(0, 64, 9, c("steel", 5))
    cv.hline(0, 64, 10, c("steel", 6))
    cv.hline(0, 64, 11, c("kuro", 1))

    # --- Main Armored Blast-Steel Front Face (y=12..45) ---
    cv.rect(0, 12, 64, 45, c("steel", 2))

    # Vertical I-beam pilasters at x=0..2, 30..34, 62..64 (seamless side-by-side tiling)
    for px0, px1 in ((0, 3), (30, 34), (61, 64)):
        cv.rect(px0, 12, px1, 45, c("kuro", 3))
        cv.vline(px0, 12, 45, c("steel", 4))
        cv.vline(px1 - 1, 12, 45, c("kuro", 1))
        for ry in (15, 23, 31, 39):
            cv.px(px0 + 1, ry, c("steel", 5))
            cv.px(px0 + 1, ry + 1, c("kuro", 1))

    # Upper & middle recessed riveted bulkhead plates in Left Bay (4..29) and Right Bay (35..60)
    for bx0, bx1 in ((4, 29), (35, 60)):
        # Upper utility bay behind pipe
        draw_beveled_panel(cv, bx0, 13, bx1, 22, "tile", 2, 4, 1, 0)
        # Main lower armored plate with corner gussets
        draw_beveled_panel(cv, bx0, 23, bx1, 36, "steel", 3, 5, 1, 0)
        # Inner octagonal stamped recess
        cv.rect(bx0 + 4, 26, bx1 - 4, 33, c("steel", 2))
        cv.hline(bx0 + 4, bx1 - 4, 26, c("steel", 1))
        cv.hline(bx0 + 4, bx1 - 4, 32, c("steel", 4))
        draw_rivets(cv, [bx0 + 2, bx1 - 3], [24, 33], c("steel", 6), c("steel", 1))

    # Subtle weathered oil/rust streaks under rivets & seams
    for sx, sy in ((8, 34), (25, 22), (39, 34), (55, 22)):
        cv.vline(sx, sy, sy + 3, c("cha", 2))
        cv.px(sx, sy + 3, c("cha", 3))

    # --- High-Pressure Yellow Bunker Pipeline (y=17..21) ---
    cv.hline(0, 64, 17, c("yellow", 5))
    cv.hline(0, 64, 18, c("yellow", 4))
    cv.hline(0, 64, 19, c("yellow", 2))
    cv.hline(0, 64, 20, c("yellow", 1))
    cv.hline(0, 64, 21, c("kuro", 1))  # cast shadow under pipe
    # Pipe clamp collars & flanges
    for fx in (10, 24, 41, 55):
        cv.rect(fx, 16, fx + 3, 21, c("steel", 4))
        cv.vline(fx, 16, 21, c("steel", 6))
        cv.vline(fx + 2, 16, 21, c("kuro", 1))

    # Red shutoff valve wheel on Left Bay pipe (x=15..21, y=15..22)
    cv.ellipse_fill(18, 18, 3.2, 3.2, c("red", 2))
    cv.ellipse_fill(18, 18, 2.2, 2.2, c("red", 4))
    cv.px(18, 18, c("steel", 5))
    cv.px(17, 16, c("red", 5))

    # Analog pressure gauge branching above Right Bay pipe (x=46..52, y=12..18)
    cv.vline(49, 15, 18, c("yellow", 3))
    draw_gauge(cv, 49, 13, r=3, needle_dir=(1, -1))

    # --- Caged Red/Amber Bunker Warning Beacon on Central Pilaster (x=29..35, y=12..18) ---
    # Warm glow cast on surrounding bulkhead
    for gx, gy in ((28, 14), (35, 14), (28, 15), (35, 15)):
        cv.px(gx, gy, c("rooftile", 3))
    cv.rect(30, 12, 34, 17, c("red", 3))
    cv.rect(31, 13, 33, 16, c("orange", 5))
    cv.px(31, 13, c("yellow", 5))
    cv.hline(29, 35, 12, c("kuro", 1))  # protective cage bar
    cv.hline(29, 35, 16, c("kuro", 2))

    # Secondary small green/amber status box on Right Bay (x=37..42, y=26..32)
    cv.outline_box(37, 26, 43, 33, c("kuro", 2), c("kuro", 0))
    cv.px(39, 28, c("green", 4))
    cv.px(41, 28, c("orange", 4))
    cv.hline(38, 42, 30, c("steel", 4))

    # Stenciled sector number "09" / Vault stripe on Left Bay (x=12..21, y=27..32)
    cv.rect(11, 27, 22, 32, c("yellow", 3))
    cv.rect(12, 28, 15, 31, c("kuro", 1))
    cv.px(13, 29, c("yellow", 3))
    cv.rect(17, 28, 20, 31, c("kuro", 1))
    cv.px(18, 29, c("yellow", 3))

    # --- Lower Hazard Chevron Dado & Kickplate Louvers (y=37..45) ---
    draw_hazard_stripes(cv, 3, 37, 30, 40, period=6, yel_i=4)
    draw_hazard_stripes(cv, 34, 37, 61, 40, period=6, yel_i=4)
    cv.hline(0, 64, 40, c("kuro", 1))
    # Heavy steel kickplate + air intake vents (y=41..45)
    cv.rect(3, 41, 30, 45, c("kuro", 2))
    cv.rect(34, 41, 61, 45, c("kuro", 2))
    for vx in (7, 19, 38, 50):
        cv.rect(vx, 42, vx + 7, 44, c("kuro", 0))
        cv.hline(vx, vx + 7, 41, c("steel", 3))

    return cv


# ---------------------------------------------------------------------------
# 2. wl-w12-in-shanty-wall (structure, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_shanty_wall() -> Canvas:
    cv = Canvas(4, 3)

    # Contact shadow
    cv.rect(0, 46, 64, 48, c("asphalt", 0))

    # --- 3/4 Top Improvised Timber + Corrugated Tin Header (y=2..12) ---
    # Heavy salvaged wood top beam visible from above
    cv.rect(0, 3, 64, 12, c("wood", 4))
    cv.hline(0, 64, 2, c("wood", 1))
    cv.hline(0, 64, 3, c("cedar", 5))
    # Woodgrain streaks on top beam
    for gx in range(2, 62, 7):
        cv.hline(gx, min(63, gx + 4), 5 + (gx % 3), c("wood", 3))
        cv.hline(gx + 1, min(63, gx + 5), 8, c("cedar", 4))
    # Wavy corrugated tin top lip overhang along y=9..12
    for x in range(64):
        wave = 0 if (x % 4) < 2 else 1
        cv.px(x, 9 + wave, c("ibushi", 6 if (x % 4 == 0) else 5))
        cv.px(x, 10 + wave, c("ibushi", 3))
        cv.px(x, 11 + wave, c("kuro", 1))
    # Rust spots & steel strap ties on top header
    for sx in (12, 31, 50):
        cv.rect(sx, 3, sx + 4, 11, c("steel", 4))
        cv.vline(sx, 3, 11, c("steel", 5))
        cv.px(sx + 1, 5, c("kuro", 1))
        cv.px(sx + 1, 8, c("kuro", 1))

    # --- Corrugated Galvanized Iron Front Wall (y=12..44) ---
    for y in range(12, 44):
        for x in range(64):
            phase = x % 4
            if phase == 0:
                col = c("ibushi", 5 if y < 26 else 4)
            elif phase == 1:
                col = c("steel", 4 if y < 30 else 3)
            elif phase == 2:
                col = c("ibushi", 2)
            else:
                col = c("kuro", 2)
            # Horizontal sheet overlap seam around y=27
            if y == 27:
                col = c("kuro", 1)
            elif y == 28 and phase in (0, 1):
                col = c("steel", 5)
            cv.px(x, y, col)

    # Organic rust & oxidation patches across the corrugated sheets
    rust_zones = [
        (4, 13, 11, 20),
        (22, 28, 30, 39),
        (48, 13, 58, 22),
        (5, 36, 15, 43),
    ]
    for rx0, ry0, rx1, ry1 in rust_zones:
        for y in range(ry0, ry1):
            for x in range(rx0, rx1):
                if ((x * 3 + y * 5) % 7) < 4:
                    ri = 4 if (x % 4 == 0) else (3 if (x % 4 == 1) else 2)
                    cv.px(x, y, c("cha", ri))
                elif ((x + y) % 5) == 0:
                    cv.px(x, y, c("rooftile", 3))

    # Exposed vertical timber studs (left, center, right) for structural framing
    for sx0, sx1 in ((0, 3), (30, 33), (61, 64)):
        cv.rect(sx0, 11, sx1, 45, c("wood", 3))
        cv.vline(sx0, 11, 45, c("wood", 5))
        cv.vline(sx1 - 1, 11, 45, c("wood", 1))

    # Blue salvage tarp / painted scrap tin patch at upper right (x=46..60, y=14..24)
    cv.outline_box(46, 14, 60, 24, c("tile", 3), c("tile", 0), hi=c("tile", 5), sh=c("tile", 1))
    for tx in range(48, 59, 3):
        cv.vline(tx, 15, 23, c("tile", 4))
    draw_rivets(cv, [47, 58], [15, 21], c("steel", 6), c("kuro", 1))

    # --- Nailed Plywood Patch #1 (Left-Center: x=6..26, y=19..35) ---
    cv.drop_shadow(7, 20, 27, 36, c("kuro", 1))
    cv.outline_box(6, 19, 26, 35, c("cedar", 4), c("wood", 1), hi=c("cedar", 6), sh=c("cedar", 2))
    # Plywood grain & knot
    for py in (22, 26, 30, 32):
        cv.hline(8, 24, py, c("cedar", 3))
    cv.hline(10, 20, 24, c("cedar", 5))
    cv.rect(18, 27, 21, 29, c("wood", 2))  # wood knot
    # Corner nails + diagonal duct-tape strip
    for nx, ny in ((8, 21), (23, 21), (8, 32), (23, 32)):
        cv.px(nx, ny, c("kuro", 1))
        cv.px(nx, ny - 1, c("steel", 5))

    # --- Nailed Plywood Patch #2 (Lower-Right: x=36..57, y=26..41) ---
    cv.drop_shadow(37, 27, 58, 42, c("kuro", 1))
    cv.outline_box(36, 26, 57, 41, c("straw", 3), c("wood", 1), hi=c("straw", 5), sh=c("straw", 1))
    for py in (29, 33, 37):
        cv.hline(38, 55, py, c("straw", 2))
    cv.hline(40, 52, 31, c("straw", 4))
    # Diagonal wood slat nailed over patch #2
    for i in range(12):
        cv.rect(39 + i, 28 + (i * 2) // 3, 42 + i, 30 + (i * 2) // 3, c("wood", 4))
        cv.px(39 + i, 28 + (i * 2) // 3, c("cedar", 5))
    for nx, ny in ((38, 28), (54, 28), (38, 38), (54, 38)):
        cv.px(nx, ny, c("kuro", 1))

    # --- Exposed Electrical Conduit Pipe & Breaker Box ---
    # Horizontal galvanized conduit at y=15..16
    cv.hline(0, 48, 15, c("steel", 6))
    cv.hline(0, 48, 16, c("steel", 2))
    # Vertical conduit drop at x=34..35 down to breaker box
    cv.vline(34, 15, 25, c("steel", 6))
    cv.vline(35, 15, 25, c("steel", 2))
    # Metal fuse/breaker box (x=31..40, y=17..26)
    cv.outline_box(31, 17, 40, 26, c("steel", 3), c("kuro", 0), hi=c("steel", 5), sh=c("steel", 1))
    cv.px(33, 19, c("red", 4))     # live indicator LED
    cv.px(35, 19, c("green", 4))
    cv.rect(33, 21, 38, 24, c("kuro", 1))
    cv.px(34, 22, c("orange", 4))  # main breaker lever
    # Slack black insulated wire looping from box to right conduit
    for wx, wy in ((40, 23), (41, 24), (42, 25), (43, 25), (44, 24), (45, 22), (46, 20)):
        cv.px(wx, wy, c("kuro", 0))

    # --- Bottom Timber Sill Plate & Floor Wedges (y=42..46) ---
    cv.rect(0, 42, 64, 46, c("darkwood", 3))
    cv.hline(0, 64, 42, c("wood", 5))
    cv.hline(0, 64, 45, c("darkwood", 1))
    for bx in (9, 24, 42, 56):
        cv.rect(bx, 43, bx + 3, 45, c("steel", 3))

    return cv


# ---------------------------------------------------------------------------
# 3. wl-w12-in-hydroponics-rack (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_hydroponics_rack() -> Canvas:
    cv = Canvas(4, 3)

    # Ground contact shadow
    cv.rect(4, 45, 61, 48, c("asphalt", 0))
    cv.rect(2, 46, 5, 48, c("asphalt", 0))

    # Back uprights (x=6..8, x=54..56) showing 3/4 depth behind front posts
    cv.rect(6, 2, 8, 42, c("steel", 2))
    cv.rect(53, 2, 55, 42, c("steel", 2))

    # --- 3/4 Top Reflector Hood & Ballast Canopy (x=3..58, y=1..10) ---
    cv.outline_box(4, 1, 57, 9, c("steel", 4), c("kuro", 1), hi=c("steel", 6), sh=c("steel", 2))
    # Ribbed aluminum heat-sink fins across the 3/4 top hood
    for hx in range(8, 44, 4):
        cv.vline(hx, 2, 7, c("steel", 5))
        cv.vline(hx + 1, 2, 7, c("steel", 2))
    # Electronic grow-timer & ballast box on top-right of canopy
    cv.outline_box(45, 2, 55, 8, c("tile", 3), c("kuro", 1), hi=c("tile", 5))
    cv.rect(47, 4, 51, 6, c("green", 4))
    cv.px(53, 4, c("pink", 4))

    # --- Three Hydroponic Tiers (y_top = 10, 21, 32) ---
    tiers = [
        (10, "cabbage"),
        (21, "tomato_greens"),
        (32, "herbs"),
    ]
    for idx, (ty, crop_kind) in enumerate(tiers):
        # Back-wall dark shadow inside tier
        cv.rect(5, ty, 55, ty + 10, c("navy", 0))

        # Glowing UV / Violet-Magenta LED Grow Tube under upper shelf (ty..ty+2)
        cv.hline(6, 54, ty, c("pink", 3))
        cv.hline(7, 53, ty + 1, c("pink", 5))
        for gx in range(10, 52, 6):
            cv.hline(gx, gx + 3, ty + 1, c("white", 6))  # bright UV diode core
        # Soft violet ambient glow below tube
        cv.hline(6, 54, ty + 2, c("navy", 3))

        # Lush clustered crops growing out of nutrient water (ty+2..ty+7)
        if crop_kind == "cabbage":
            for cx in (11, 20, 29, 38, 47):
                cv.ellipse_fill(cx, ty + 5, 4.2, 2.8, c("foliage", 2))
                cv.ellipse_fill(cx - 0.5, ty + 4.5, 3.2, 2.2, c("foliage", 4))
                cv.ellipse_fill(cx - 1.0, ty + 4.0, 2.0, 1.5, c("foliage", 5))
                cv.px(cx - 1, ty + 3, c("foliage", 6))
                cv.px(cx + 2, ty + 3, c("pink", 4))  # subtle UV rim glint
        elif crop_kind == "tomato_greens":
            for cx in (10, 18, 26, 34, 42, 49):
                cv.ellipse_fill(cx, ty + 5, 3.6, 2.8, c("green", 2))
                cv.ellipse_fill(cx - 0.5, ty + 4.2, 2.6, 2.0, c("green", 4))
                cv.px(cx - 1, ty + 3, c("green", 5))
                # Tiny ripe cherry tomatoes tucked in leaves
                if cx in (18, 34, 49):
                    cv.px(cx + 1, ty + 5, c("red", 4))
                    cv.px(cx - 2, ty + 6, c("red", 3))
        else:
            for cx in range(9, 52, 5):
                cv.rect(cx - 1, ty + 4, cx + 3, ty + 8, c("lawn", 2))
                cv.rect(cx - 1, ty + 3, cx + 2, ty + 6, c("lawn", 4))
                cv.px(cx, ty + 3, c("foliage", 6))

        # 3/4 Nutrient Water Trough (front rim + water glint) at ty+6..ty+10
        cv.hline(5, 55, ty + 6, c("glass", 5))  # nutrient water surface shimmer
        cv.outline_box(4, ty + 7, 56, ty + 11, c("tile", 3), c("kuro", 1), hi=c("tile", 5), sh=c("tile", 1))
        # Water level sight-window on trough front
        cv.rect(24, ty + 8, 36, ty + 10, c("teal", 3))
        cv.hline(25, 33, ty + 8, c("glass", 6))

    # --- Right-Side PVC Nutrient Manifold Pipes & Bottom Pump Tank (x=55..61) ---
    # Vertical white/blue PVC feed & drain pipes connecting all 3 troughs
    cv.vline(57, 8, 43, c("coolwhite", 4))
    cv.vline(58, 8, 43, c("coolwhite", 2))
    cv.vline(59, 11, 43, c("blue", 4))
    for ty in (18, 29, 40):
        cv.hline(55, 60, ty, c("blue", 3))
        cv.px(57, ty, c("red", 4))  # mini ball-valve knob

    # Bottom nutrient reservoir carboy tucked at right base (x=47..56, y=42..46)
    cv.outline_box(46, 41, 55, 46, c("blue", 3), c("navy", 1), hi=c("glass", 5))

    # --- Front Structural Slotted Angle-Iron Uprights (x=3..6, x=54..57) ---
    for ux in (3, 54):
        cv.rect(ux, 6, ux + 3, 46, c("steel", 4))
        cv.vline(ux, 6, 46, c("steel", 6))
        cv.vline(ux + 2, 6, 46, c("kuro", 1))
        for sy in range(9, 45, 4):
            cv.px(ux + 1, sy, c("kuro", 2))  # slotted rack holes
        # Rubber leveling foot
        cv.rect(ux - 1, 45, ux + 4, 47, c("kuro", 1))

    return cv


# ---------------------------------------------------------------------------
# 4. wl-w12-in-weapon-mod-bench (low_furniture, 4x2 = 64x32)
# ---------------------------------------------------------------------------
def build_weapon_mod_bench() -> Canvas:
    cv = Canvas(4, 2)

    # Contact shadow
    cv.rect(3, 29, 62, 32, c("asphalt", 0))

    # --- Steel Tool Pegboard Backboard (x=5..58, y=1..12) ---
    # 3/4 narrow top cap rail on pegboard
    cv.rect(5, 1, 58, 3, c("steel", 5))
    cv.hline(5, 58, 0, c("kuro", 1))
    cv.outline_box(5, 2, 58, 12, c("tile", 1), c("kuro", 1), sh=c("kuro", 2))
    # Perforated pegboard holes
    for py in range(4, 11, 2):
        for px in range(8, 56, 3):
            cv.px(px, py, c("kuro", 0))

    # Tools hanging on pegboard:
    # 1) Combination wrench (x=10..12, y=3..10)
    cv.vline(11, 4, 10, c("steel", 5))
    cv.px(10, 4, c("steel", 6))
    cv.px(12, 4, c("steel", 6))
    # 2) Hacksaw (x=16..25, y=4..9)
    cv.hline(16, 24, 4, c("steel", 4))
    cv.hline(16, 24, 7, c("steel", 6))
    cv.rect(23, 4, 26, 8, c("orange", 4))
    # 3) Screwdrivers (x=29, 32)
    cv.vline(29, 4, 7, c("red", 4))
    cv.vline(29, 7, 10, c("steel", 5))
    cv.vline(32, 4, 7, c("yellow", 4))
    cv.vline(32, 7, 10, c("steel", 5))
    # 4) Articulated goose-neck work lamp at right pegboard (x=42..50, y=0..7)
    cv.vline(48, 1, 6, c("steel", 4))
    cv.hline(43, 48, 1, c("steel", 5))
    cv.rect(41, 2, 45, 4, c("yellow", 3))
    cv.hline(41, 45, 4, c("yellow", 5))  # warm bulb underside

    # --- 3/4 Heavy Butcher-Block & Steel-Trimmed Tabletop (x=2..61, y=11..21) ---
    cv.outline_box(2, 11, 61, 21, c("wood", 5), c("wood", 1), hi=c("cedar", 6), sh=c("wood", 3))
    # Plank seams & oil stain on tabletop
    cv.hline(4, 59, 14, c("wood", 4))
    cv.hline(4, 59, 17, c("wood", 4))
    cv.rect(39, 15, 44, 18, c("wood", 3))  # gun-oil dark smudge
    # Heavy steel front edge bumper (y=19..21)
    cv.rect(2, 19, 61, 21, c("steel", 4))
    cv.hline(2, 61, 19, c("steel", 6))
    cv.hline(2, 61, 21, c("kuro", 1))
    draw_rivets(cv, [5, 20, 42, 57], [20], c("steel", 6), c("kuro", 1))

    # --- Props on the 3/4 Tabletop ---
    # A) Heavy Cast-Iron Bench Vise clamping a rifle receiver (x=5..17, y=9..21)
    cv.outline_box(6, 10, 14, 17, c("navy", 3), c("navy", 0), hi=c("navy", 5))
    cv.rect(7, 11, 13, 13, c("steel", 6))  # hardened steel vise jaws
    # Clamped gun barrel & receiver extending right
    cv.hline(4, 21, 12, c("kuro", 3))
    cv.hline(5, 20, 11, c("steel", 5))
    cv.rect(14, 12, 18, 15, c("kuro", 2))
    # Vise front lead-screw & T-handle sticking out past front edge
    cv.rect(9, 17, 11, 22, c("steel", 4))
    cv.hline(7, 13, 21, c("steel", 6))

    # B) Unrolled Blue Weapon Blueprint Schematic (x=21..42, y=12..19)
    cv.rect(21, 12, 42, 19, c("blue", 3))
    cv.hline(21, 42, 12, c("coolwhite", 4))
    cv.vline(21, 12, 19, c("coolwhite", 4))
    # Curled scroll edge on right
    cv.vline(41, 12, 19, c("blue", 5))
    cv.vline(42, 12, 19, c("blue", 2))
    # Crisp white schematic silhouette of a modded rifle on blueprint
    cv.hline(24, 38, 15, c("coolwhite", 5))
    cv.rect(25, 16, 29, 18, c("coolwhite", 4))  # stock/grip diagram
    cv.px(32, 16, c("coolwhite", 5))            # mag diagram
    cv.hline(27, 34, 14, c("coolwhite", 4))     # scope line
    # Brass cartridges resting near blueprint
    cv.px(19, 17, c("yellow", 5))
    cv.px(20, 17, c("yellow", 4))
    cv.px(38, 18, c("yellow", 5))

    # C) Welding Blowtorch Cylinder & Red Mechanic Toolbox (x=45..59, y=8..19)
    # Red small mechanic parts box at back-right
    cv.outline_box(50, 10, 59, 17, c("red", 3), c("red", 0), hi=c("red", 5), sh=c("red", 1))
    cv.hline(52, 57, 13, c("steel", 5))
    # Upright orange/brass welding gas cylinder & torch nozzle (x=45..50, y=8..19)
    cv.outline_box(45, 11, 50, 19, c("orange", 4), c("orange", 1), hi=c("orange", 5))
    cv.rect(46, 9, 49, 11, c("yellow", 4))     # brass valve neck
    cv.hline(43, 47, 9, c("steel", 5))         # angled torch nozzle
    cv.px(42, 9, c("glass", 6))                # tiny blue pilot spark!
    cv.px(41, 9, c("white", 6))

    # --- Under-Bench Red Tool Drawers (Left) & Scrap Shelf (Right) (y=22..30) ---
    # Steel legs
    for lx in (3, 28, 57):
        cv.rect(lx, 21, lx + 3, 30, c("kuro", 2))
        cv.vline(lx, 21, 30, c("steel", 3))
    # Left 2-drawer red mechanic cabinet (x=6..28, y=22..29)
    cv.outline_box(6, 22, 28, 29, c("red", 2), c("kuro", 0))
    cv.hline(7, 27, 25, c("kuro", 1))
    cv.hline(13, 21, 23, c("steel", 5))  # top drawer pull
    cv.hline(13, 21, 27, c("steel", 5))  # bottom drawer pull
    # Right lower steel cross-shelf with metal stock & green ammo box (x=31..57, y=25..28)
    cv.rect(31, 22, 57, 28, c("kuro", 1))
    cv.hline(31, 57, 27, c("steel", 4))
    cv.outline_box(34, 23, 44, 27, c("moss", 3), c("moss", 0), hi=c("moss", 4))
    cv.rect(47, 24, 54, 27, c("steel", 4))

    return cv


# ---------------------------------------------------------------------------
# 5. wl-w12-in-decon-shower (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_decon_shower() -> Canvas:
    cv = Canvas(3, 3)

    # Contact shadow
    cv.rect(5, 45, 45, 48, c("asphalt", 0))

    # --- 3/4 Raised Containment Drain Pan Base (x=5..43, y=36..46) ---
    cv.outline_box(5, 36, 43, 46, c("steel", 3), c("kuro", 1), hi=c("steel", 5), sh=c("steel", 1))
    # Recessed dark wet floor grating seen in 3/4 perspective (x=8..40, y=37..42)
    cv.rect(8, 37, 40, 42, c("kuro", 1))
    for gx in range(10, 39, 3):
        cv.vline(gx, 38, 42, c("steel", 3))
    # Subtle cyan/teal water puddle sheen in grate
    cv.hline(18, 29, 39, c("teal", 3))
    cv.px(22, 39, c("glass", 5))
    # Front hazard curb stripe along containment basin (y=42..45)
    draw_hazard_stripes(cv, 6, 42, 42, 45, period=6, yel_i=4)

    # --- Interior Chamber Back Wall & Frosted Safety Curtains (x=8..40, y=10..37) ---
    cv.rect(8, 10, 40, 37, c("tile", 1))
    # Translucent teal/glass PVC strip curtains & side panels
    for sx in range(9, 39, 5):
        cv.rect(sx, 11, sx + 4, 36, c("glass", 2 if (sx // 5) % 2 == 0 else 3))
        cv.vline(sx, 11, 36, c("glass", 4))
    # Diagonal specular frost reflections on transparent booth panels
    for i in range(8):
        cv.px(11 + i, 15 + i, c("glass", 5))
        cv.px(12 + i, 15 + i, c("glass", 6))
        cv.px(29 + i, 18 + i, c("glass", 5))

    # --- Overhead & Side Multi-Nozzle Spray Plumbing ---
    # Overhead deluge shower head hanging in center (x=21..27, y=11..15)
    cv.vline(24, 10, 13, c("steel", 5))
    cv.rect(21, 13, 28, 15, c("steel", 5))
    cv.hline(21, 28, 15, c("yellow", 4))
    # Left & right vertical stainless spray manifolds (x=10..12, x=36..38)
    for px, dir_x in ((10, 1), (36, -1)):
        cv.vline(px, 11, 37, c("steel", 5))
        cv.vline(px + 1, 11, 37, c("steel", 3))
        # 3 Brass misting nozzles + tiny cyan mist droplets spraying inward
        for ny in (16, 23, 30):
            nx = px + (2 if dir_x > 0 else -1)
            cv.rect(min(px, nx), ny, max(px, nx) + 2, ny + 2, c("yellow", 4))
            cv.px(nx + dir_x * 2, ny, c("glass", 6))
            cv.px(nx + dir_x * 4, ny + 1, c("glass", 5))

    # Exterior right-side vertical supply pipe + red pressure valve (x=42..45, y=12..42)
    cv.vline(43, 11, 42, c("steel", 5))
    cv.vline(44, 11, 42, c("steel", 2))
    cv.hline(40, 44, 13, c("steel", 4))
    cv.hline(40, 44, 39, c("steel", 4))
    cv.ellipse_fill(43, 25, 2.3, 2.3, c("red", 3))
    cv.px(43, 25, c("yellow", 4))

    # Emergency pull-chain & triangle handle on right inner post (x=33..36, y=12..22)
    cv.vline(34, 11, 19, c("steel", 5))
    cv.hline(33, 36, 20, c("orange", 4))
    cv.px(34, 19, c("orange", 5))

    # --- Safety-Yellow 3/4 Portal Frame & Top Header (x=5..42, y=3..38) ---
    # Rear portal arch visible in 3/4 top plane (y=3..9)
    cv.outline_box(6, 3, 42, 11, c("yellow", 3), c("yellow", 0), hi=c("yellow", 5), sh=c("yellow", 2))
    # Recessed top roof grate / manifold piping inside yellow roof frame
    cv.rect(9, 5, 39, 8, c("steel", 2))
    cv.hline(10, 38, 6, c("steel", 5))  # top water header pipe

    # Front safety-yellow vertical tubular posts (x=5..8, x=39..42)
    for fx in (5, 39):
        cv.rect(fx, 8, fx + 3, 38, c("yellow", 4))
        cv.vline(fx, 8, 38, c("yellow", 5))
        cv.vline(fx + 2, 8, 38, c("yellow", 1))
        for by in (14, 24, 34):
            cv.hline(fx, fx + 3, by, c("kuro", 1))  # black safety bands

    # Front fascia header sign with Radiation Trefoil Warning Plaque (x=17..31, y=7..13)
    cv.outline_box(16, 7, 32, 13, c("yellow", 4), c("kuro", 1))
    # Crisp 3-blade radiation trefoil in center (x=24, y=10)
    cv.px(24, 10, c("kuro", 1))
    cv.px(22, 9, c("kuro", 1))
    cv.px(26, 9, c("kuro", 1))
    cv.px(24, 11, c("kuro", 1))

    # Top Rotating Red/Amber Strobe Warning Beacon (x=21..27, y=0..5)
    cv.rect(21, 4, 27, 6, c("kuro", 2))
    cv.rect(22, 1, 26, 4, c("red", 4))
    cv.rect(23, 1, 25, 3, c("orange", 5))
    cv.px(23, 1, c("yellow", 5))
    cv.hline(22, 26, 0, c("red", 2))

    return cv


# ---------------------------------------------------------------------------
# 6. wl-w12-in-ham-radio-desk (low_furniture, 4x2 = 64x32)
# ---------------------------------------------------------------------------
def build_ham_radio_desk() -> Canvas:
    cv = Canvas(4, 2)

    # Contact shadow
    cv.rect(3, 29, 62, 32, c("asphalt", 0))

    # --- 3/4 Military Communications Desk Surface & Frame (x=2..61, y=12..30) ---
    # Tubular olive-steel legs
    for lx in (3, 24, 57):
        cv.rect(lx, 21, lx + 3, 30, c("kuro", 2))
        cv.vline(lx, 21, 30, c("steel", 4))

    # Under-desk backup lead-acid battery & cable bundle (left bay: x=7..21, y=22..29)
    cv.outline_box(7, 23, 20, 29, c("kuro", 2), c("kuro", 0), hi=c("steel", 3))
    cv.rect(9, 22, 11, 24, c("red", 4))   # + terminal
    cv.rect(16, 22, 18, 24, c("blue", 4)) # - terminal
    cv.hline(9, 18, 26, c("yellow", 4))   # battery caution label
    # Coiled black coax cables under right side
    for cx, cy in ((30, 23), (31, 25), (33, 26), (35, 25), (36, 23)):
        cv.px(cx, cy, c("kuro", 1))

    # 3/4 Desktop Plane (x=2..61, y=12..22)
    cv.outline_box(2, 12, 61, 22, c("moss", 2), c("moss", 0), hi=c("moss", 4), sh=c("moss", 1))
    # Dark rubberized operator mat in center
    cv.rect(6, 14, 37, 20, c("flagstone", 1))
    # Front steel desk apron (y=20..22)
    cv.rect(2, 20, 61, 22, c("steel", 3))
    cv.hline(2, 61, 20, c("steel", 5))
    cv.hline(2, 61, 22, c("kuro", 1))

    # --- Left Instrument: 3/4 CRT Oscilloscope Unit (x=5..22, y=2..16) ---
    # Whip antenna rising at back-left (x=6, y=0..5)
    cv.vline(6, 0, 5, c("steel", 5))
    cv.px(6, 0, c("orange", 5))
    # 3/4 Top metal housing of oscilloscope (y=2..6)
    cv.outline_box(5, 2, 22, 7, c("moss", 4), c("moss", 0), hi=c("moss", 5))
    for vx in range(8, 20, 3):
        cv.hline(vx, vx + 2, 4, c("moss", 1))  # top cooling louvers
    # Oscilloscope front panel (y=6..16)
    cv.outline_box(5, 6, 22, 16, c("steel", 3), c("kuro", 1), hi=c("steel", 5), sh=c("steel", 1))
    # Round/beveled dark green phosphor CRT screen (x=7..15, y=8..14)
    cv.rect(7, 8, 16, 14, c("green", 0))
    cv.hline(7, 16, 11, c("green", 2))  # grid axis
    # Bright green sine-wave trace!
    wave_pts = [(8, 11), (9, 9), (10, 9), (11, 11), (12, 13), (13, 11), (14, 9), (15, 11)]
    for wx, wy in wave_pts:
        cv.px(wx, wy, c("foliage", 6))
    # Rotary knobs & backlit meter on scope right
    cv.rect(17, 8, 20, 10, c("yellow", 4))
    cv.px(18, 11, c("kuro", 1))
    cv.px(20, 11, c("kuro", 1))
    cv.px(18, 13, c("red", 4))

    # --- Center Instrument: Multi-Band Ham Transceiver Stack (x=23..39, y=4..15) ---
    cv.outline_box(23, 4, 39, 8, c("kuro", 4), c("kuro", 1), hi=c("steel", 4))
    cv.outline_box(23, 7, 39, 15, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
    # Glowing amber digital/dial frequency band (x=25..34, y=9..11)
    cv.rect(25, 9, 34, 11, c("orange", 4))
    cv.hline(26, 32, 9, c("yellow", 5))
    cv.px(36, 9, c("red", 4))    # ON-AIR TX indicator
    cv.px(36, 11, c("green", 4)) # RX lock LED
    # Big main tuning VFO dial + toggle switches
    cv.ellipse_fill(28, 13, 1.6, 1.6, c("steel", 5))
    for tx in (32, 34, 36):
        cv.px(tx, 13, c("steel", 6))

    # --- Gooseneck Desk Microphone & Operator Headphones (x=25..36, y=13..20) ---
    # Microphone base & curved neck + chrome head
    cv.rect(31, 17, 35, 20, c("kuro", 1))
    cv.px(33, 16, c("steel", 4))
    cv.px(33, 15, c("steel", 5))
    cv.rect(32, 13, 35, 15, c("steel", 6))
    # Padded radio headphones resting on left mat (x=14..22, y=16..20)
    cv.hline(15, 21, 16, c("kuro", 1))
    cv.rect(14, 17, 17, 20, c("orange", 3))
    cv.rect(19, 17, 22, 20, c("orange", 3))

    # --- Right Desktop: Pinned Wasteland Sector Map & Tin Mug (x=40..59, y=12..20) ---
    cv.rect(40, 13, 56, 20, c("cream", 4))
    cv.hline(40, 56, 13, c("cream", 6))
    cv.hline(40, 56, 19, c("straw", 2))
    # River line + red fallout zone rings + pushpins on map
    for i in range(6):
        cv.px(42 + i * 2, 14 + (i % 3), c("blue", 3))
    cv.rect(46, 15, 50, 18, c("red", 3))
    cv.px(47, 16, c("cream", 4))
    cv.px(41, 14, c("red", 4))   # corner pin
    cv.px(54, 14, c("blue", 4))  # corner pin
    # Enamel coffee mug at far right (x=56..59, y=14..18)
    cv.outline_box(56, 14, 60, 19, c("white", 5), c("steel", 2))
    cv.px(57, 15, c("wood", 2))  # dark coffee inside

    return cv


# ---------------------------------------------------------------------------
# 7. wl-w12-in-bunk-bed-iron (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_bunk_bed_iron() -> Canvas:
    cv = Canvas(3, 3)

    # Contact shadow
    cv.rect(5, 45, 45, 48, c("asphalt", 0))

    # Back tubular iron posts (x=6..8, x=40..42)
    cv.rect(6, 1, 8, 43, c("kuro", 2))
    cv.vline(6, 1, 43, c("steel", 4))
    cv.rect(40, 1, 42, 43, c("kuro", 2))
    cv.vline(40, 1, 43, c("steel", 4))
    # Back headboard & footboard crossbars
    cv.hline(6, 42, 3, c("kuro", 3))
    cv.hline(6, 42, 23, c("kuro", 2))

    # --- Under-Bed Personal Tin Footlocker (x=10..24, y=38..45) ---
    cv.outline_box(10, 38, 24, 45, c("moss", 2), c("kuro", 0), hi=c("moss", 4), sh=c("moss", 1))
    cv.rect(16, 40, 18, 42, c("yellow", 4))  # brass padlock latch

    # --- LOWER BUNK (3/4 Mattress & Olive Blanket: x=5..42, y=25..38) ---
    # 3/4 Top plane of lower mattress (y=25..34)
    cv.outline_box(5, 25, 42, 35, c("moss", 2), c("moss", 0), hi=c("moss", 3), sh=c("moss", 1))
    # Cream canvas pillow on left head of lower bunk (x=7..14, y=26..32)
    cv.outline_box(7, 26, 15, 32, c("cream", 4), c("cream", 1), hi=c("cream", 5))
    # Folded white sheet turn-down strip (x=15..17)
    cv.rect(15, 26, 18, 34, c("coolwhite", 3))
    # Blanket crease lines
    cv.hline(20, 38, 29, c("moss", 1))
    cv.hline(22, 39, 31, c("moss", 3))
    # Iron bed-spring side rail along lower bunk front (y=35..38)
    cv.rect(4, 35, 43, 38, c("kuro", 3))
    cv.hline(4, 43, 35, c("steel", 4))
    cv.hline(4, 43, 37, c("kuro", 1))

    # --- UPPER BUNK (3/4 Sunlit Mattress & Olive Wool Blanket: x=5..42, y=5..19) ---
    # 3/4 Top plane of upper mattress (y=5..16) — clearly visible from above!
    cv.outline_box(5, 5, 42, 16, c("moss", 3), c("moss", 0), hi=c("moss", 5), sh=c("moss", 2))
    # Plump cream canvas pillow at left head (x=7..15, y=6..13)
    cv.outline_box(7, 6, 15, 13, c("cream", 5), c("cream", 1), hi=c("cream", 6), sh=c("cream", 3))
    cv.hline(9, 13, 9, c("cream", 4))
    # Crisp folded white sheet edge (x=15..18, y=6..15)
    cv.rect(15, 6, 18, 15, c("coolwhite", 4))
    cv.vline(15, 6, 15, c("white", 6))
    # Stenciled military blanket stripe near foot of upper bunk (x=35..38)
    cv.vline(36, 6, 15, c("moss", 1))
    cv.vline(37, 6, 15, c("straw", 3))
    # Upper safety guardrail (back & front-left)
    cv.hline(6, 27, 13, c("steel", 5))
    cv.hline(6, 27, 14, c("kuro", 2))
    for gx in (11, 17, 23):
        cv.vline(gx, 13, 17, c("steel", 4))

    # Iron spring side rail along upper bunk front (y=16..19)
    cv.rect(4, 16, 43, 19, c("kuro", 3))
    cv.hline(4, 43, 16, c("steel", 5))
    cv.hline(4, 43, 18, c("kuro", 1))
    # Subtle rust spots on iron rail
    cv.px(12, 17, c("cha", 3))
    cv.px(22, 36, c("cha", 3))

    # --- Front Tubular Iron Corner Posts (x=4..6, x=41..43) ---
    for px in (4, 41):
        cv.rect(px, 3, px + 3, 46, c("kuro", 3))
        cv.vline(px, 3, 46, c("steel", 5))
        cv.vline(px + 2, 3, 46, c("kuro", 0))
        cv.rect(px, 2, px + 3, 4, c("steel", 6))  # rounded post cap

    # --- Bolted Iron Access Ladder on Front-Right (x=28..36, y=12..46) ---
    # Cast shadow of ladder onto bunks
    cv.vline(36, 15, 44, c("kuro", 0))
    # Left & right ladder rails
    for rx in (28, 34):
        cv.vline(rx, 12, 46, c("steel", 5))
        cv.vline(rx + 1, 12, 46, c("kuro", 2))
    # Top hook brackets over upper rail
    cv.hline(28, 30, 12, c("steel", 6))
    cv.hline(34, 36, 12, c("steel", 6))
    # 5 crisp horizontal iron rungs
    for ry in (18, 24, 30, 36, 42):
        cv.hline(29, 35, ry, c("steel", 6))
        cv.hline(29, 35, ry + 1, c("kuro", 1))

    return cv


# ---------------------------------------------------------------------------
# 8. wl-w12-in-ration-shelf (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_ration_shelf() -> Canvas:
    cv = Canvas(3, 3)

    # Contact shadow
    cv.rect(5, 45, 45, 48, c("asphalt", 0))

    # Rear uprights & dark interior shadow backing so brightly colored supplies pop!
    cv.rect(6, 2, 42, 43, c("kuro", 1))
    cv.vline(6, 2, 43, c("steel", 3))
    cv.vline(41, 2, 43, c("steel", 3))

    # --- 4 Galvanized Steel Shelves (y = 11, 22, 33, 43) + Top Crown ---
    # Top Shelf Goods (y=2..11): MRE Cardboard Boxes + White/Red First-Aid Kit!
    # 1) MRE Carton stack (x=8..24, y=3..11)
    cv.outline_box(8, 3, 24, 11, c("cedar", 4), c("wood", 1), hi=c("cedar", 6), sh=c("cedar", 2))
    cv.hline(9, 23, 6, c("wood", 2))        # 3/4 carton lid seam
    cv.hline(10, 18, 8, c("kuro", 1))       # MRE stencil bar
    cv.vline(16, 3, 11, c("straw", 4))      # packing tape strip
    # 2) Crisp White & Red Cross First-Aid Kit (x=26..39, y=2..11)
    cv.outline_box(26, 3, 39, 11, c("white", 5), c("steel", 2), hi=c("white", 6), sh=c("coolwhite", 2))
    cv.rect(30, 1, 35, 3, c("steel", 3))    # top carry handle
    # Red medical cross on front face (center x=32, y=7)
    cv.hline(31, 34, 7, c("red", 3))
    cv.vline(32, 6, 9, c("red", 3))

    # Shelf 1 deck (y=11..13)
    cv.rect(5, 11, 43, 13, c("steel", 4))
    cv.hline(5, 43, 11, c("steel", 6))
    cv.hline(5, 43, 13, c("kuro", 1))

    # --- Shelf 2 Goods (y=14..22): Dense Rows of Tin Ration Cans ---
    cans = [
        (8, "red", 4),
        (13, "red", 3),
        (18, "blue", 4),
        (23, "blue", 3),
        (28, "yellow", 4),
        (33, "moss", 4),
        (37, "orange", 4),
    ]
    for cx, cramp, ci in cans:
        # Back row can top peeking behind
        cv.rect(cx, 14, cx + 4, 16, c("steel", 5))
        # Front can body + shiny 3/4 tin lid
        cv.rect(cx, 16, cx + 4, 22, c(cramp, ci))
        cv.vline(cx, 16, 22, c(cramp, min(5, ci + 1)))
        cv.vline(cx + 3, 16, 22, c(cramp, max(1, ci - 2)))
        cv.hline(cx, cx + 4, 15, c("steel", 6))  # silver tin rim
        cv.hline(cx + 1, cx + 3, 18, c("white", 5))  # paper label band

    # Shelf 2 deck (y=22..24)
    cv.rect(5, 22, 43, 24, c("steel", 4))
    cv.hline(5, 43, 22, c("steel", 6))
    cv.hline(5, 43, 24, c("kuro", 1))

    # --- Shelf 3 Goods (y=25..33): Translucent Blue Water Jugs + Biscuit Tin ---
    for jx in (8, 17, 26):
        # 5-gallon ribbed blue polycarbonate water jug
        cv.outline_box(jx, 26, jx + 8, 33, c("blue", 4), c("navy", 1), hi=c("glass", 5), sh=c("blue", 2))
        cv.hline(jx + 1, jx + 7, 29, c("blue", 2))   # molded rib
        cv.vline(jx + 2, 27, 32, c("glass", 6))      # specular water highlight
        cv.rect(jx + 2, 24, jx + 6, 26, c("white", 5))  # white cap neck
    # Olive military biscuit tin on right (x=35..41, y=26..33)
    cv.outline_box(35, 26, 41, 33, c("moss", 3), c("moss", 0), hi=c("moss", 5))
    cv.hline(36, 40, 29, c("yellow", 4))

    # Shelf 3 deck (y=33..35)
    cv.rect(5, 33, 43, 35, c("steel", 4))
    cv.hline(5, 43, 33, c("steel", 6))
    cv.hline(5, 43, 35, c("kuro", 1))

    # --- Shelf 4 / Bottom Goods (y=36..43): Grain Burlap Sack + Emergency Flare Case ---
    # Tied grain sack (x=8..23, y=36..43)
    cv.ellipse_fill(15.5, 40.0, 7.2, 3.5, c("straw", 3))
    cv.ellipse_fill(14.5, 39.2, 5.5, 2.5, c("cream", 4))
    cv.hline(12, 18, 38, c("cream", 5))
    cv.rect(14, 36, 17, 38, c("wood", 3))  # tied sack neck
    # Orange emergency kit / flare box (x=25..39, y=37..43)
    cv.outline_box(25, 37, 40, 43, c("orange", 4), c("orange", 1), hi=c("orange", 5), sh=c("orange", 2))
    cv.hline(28, 37, 40, c("yellow", 5))

    # Bottom Shelf 4 deck (y=43..45)
    cv.rect(5, 43, 43, 45, c("steel", 4))
    cv.hline(5, 43, 43, c("steel", 5))

    # --- Front Slotted Angle-Iron Uprights & Corner Gussets (x=4..7, x=41..44) ---
    for ux in (4, 41):
        cv.rect(ux, 3, ux + 3, 46, c("steel", 4))
        cv.vline(ux, 3, 46, c("steel", 6))
        cv.vline(ux + 2, 3, 46, c("kuro", 1))
        for sy in range(6, 45, 4):
            cv.px(ux + 1, sy, c("kuro", 2))

    return cv


# ---------------------------------------------------------------------------
# 9. wl-w12-in-water-filter-rig (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_water_filter_rig() -> Canvas:
    cv = Canvas(3, 3)

    # Contact shadow
    cv.rect(5, 45, 45, 48, c("asphalt", 0))

    # --- 3/4 Heavy Welded Steel Skid Platform Base (x=4..44, y=38..46) ---
    cv.outline_box(4, 38, 44, 46, c("steel", 3), c("kuro", 1), hi=c("steel", 5), sh=c("steel", 1))
    # Diamond-plate texture dots on 3/4 skid top (y=39..42)
    for dx in range(7, 41, 4):
        cv.px(dx, 40, c("steel", 5))
        cv.px(dx + 2, 41, c("steel", 2))
    # Hazard corner stripes on skid front face (y=43..45)
    draw_hazard_stripes(cv, 5, 43, 15, 45, period=4, yel_i=4)
    draw_hazard_stripes(cv, 33, 43, 43, 45, period=4, yel_i=4)

    # Rear steel support frame uprights
    cv.vline(8, 5, 39, c("kuro", 2))
    cv.vline(39, 5, 39, c("kuro", 2))
    cv.hline(8, 40, 18, c("steel", 2))
    cv.hline(8, 40, 30, c("steel", 2))

    # --- Top Overhead Copper/Steel Manifold Pipe (x=10..38, y=3..7) ---
    cv.hline(11, 37, 3, c("orange", 5))
    cv.hline(11, 37, 4, c("orange", 3))
    cv.hline(11, 37, 5, c("kuro", 1))
    # Vertical drop elbows into the 3 stages
    for ex in (11, 23, 35):
        cv.rect(ex, 4, ex + 3, 8, c("yellow", 4))
        cv.vline(ex, 4, 8, c("yellow", 5))

    # --- STAGE 1 (Left, x=6..17, y=8..40): Raw Sediment Pre-Filter Tank ---
    cv.outline_box(6, 8, 17, 40, c("tile", 3), c("kuro", 1), hi=c("tile", 5), sh=c("tile", 1))
    # 3/4 Domed bolted tank lid (y=7..11)
    cv.rect(7, 7, 16, 11, c("tile", 4))
    cv.hline(8, 15, 7, c("tile", 6))
    cv.vline(8, 9, 39, c("tile", 4))   # cylindrical left highlight
    cv.vline(15, 9, 39, c("tile", 1))  # cylindrical right shade
    # Murky raw-water sight strip (x=11..13, y=15..28)
    cv.rect(11, 15, 13, 28, c("straw", 3))
    cv.vline(11, 15, 22, c("straw", 4))
    # Red intake shutoff handwheel on front-left
    cv.ellipse_fill(11, 33, 2.5, 2.5, c("red", 3))
    cv.px(10, 32, c("red", 5))
    cv.px(11, 33, c("steel", 5))

    # --- STAGE 2 (Center, x=18..30, y=6..40): Clear Glass Filtration Cylinder ---
    # Brass bolted top & bottom end-caps (3/4 cylindrical caps!)
    cv.outline_box(18, 6, 30, 11, c("yellow", 4), c("yellow", 1), hi=c("yellow", 5))
    cv.outline_box(18, 35, 30, 40, c("yellow", 3), c("yellow", 1), hi=c("yellow", 4))
    # Glowing purified aqua/cyan glass water column (x=19..29, y=11..35)
    cv.rect(19, 11, 29, 35, c("glass", 3))
    cv.rect(20, 11, 26, 35, c("teal", 4))
    cv.vline(20, 11, 35, c("glass", 6))  # crisp specular glass highlight!
    cv.vline(21, 11, 35, c("glass", 5))
    cv.vline(28, 11, 35, c("glass", 1))  # dark glass refraction edge
    # Layered filter media bed at bottom of glass tube (charcoal + quartz sand, y=28..35)
    cv.rect(20, 28, 28, 31, c("cream", 4))   # fine silica sand layer
    cv.rect(20, 31, 28, 35, c("kuro", 2))    # activated carbon layer
    cv.vline(20, 28, 35, c("glass", 5))      # keep glass reflection over media!
    # Rising air bubbles in purified water
    for bx, by in ((23, 25), (25, 21), (23, 17), (26, 14)):
        cv.px(bx, by, c("white", 6))
    # External tie-rods flanking glass cylinder
    cv.vline(18, 10, 36, c("steel", 4))
    cv.vline(29, 10, 36, c("steel", 2))

    # --- STAGE 3 (Right, x=31..42, y=9..40): Stainless UV Polisher + Big Pressure Gauge ---
    cv.outline_box(31, 9, 41, 36, c("steel", 4), c("kuro", 1), hi=c("steel", 6), sh=c("steel", 2))
    cv.vline(33, 10, 35, c("steel", 6))
    cv.vline(39, 10, 35, c("steel", 2))
    # Large crisp Analog Pressure Gauge (cx=36, cy=15)
    draw_gauge(cv, 36, 15, r=4, needle_dir=(1, -2))
    # Brass clean-water spigot dispensing into a small blue jerrycan (x=34..43, y=28..41)
    cv.hline(36, 42, 27, c("yellow", 4))
    cv.vline(41, 27, 30, c("yellow", 5))
    cv.px(41, 31, c("glass", 6))  # clean water droplet!
    cv.outline_box(35, 32, 43, 41, c("blue", 4), c("navy", 1), hi=c("glass", 5))

    return cv


# ---------------------------------------------------------------------------
# 10. wl-w12-in-medbay-cot (low_furniture, 3x2 = 48x32)
# ---------------------------------------------------------------------------
def build_medbay_cot() -> Canvas:
    cv = Canvas(3, 2)

    # Contact shadows
    cv.rect(3, 25, 14, 27, c("asphalt", 0))
    cv.rect(8, 28, 46, 31, c("asphalt", 0))

    # --- Compact Rolling ECG / Vital-Signs Monitor at Head-Left (x=2..14, y=2..26) ---
    # Lower medical cart stand
    cv.outline_box(3, 14, 13, 25, c("coolwhite", 3), c("steel", 1), hi=c("coolwhite", 5))
    cv.hline(4, 12, 19, c("steel", 3))
    cv.px(4, 25, c("kuro", 1))
    cv.px(11, 25, c("kuro", 1))
    # 3/4 Boxy CRT ECG Monitor on top (x=2..14, y=2..14)
    cv.outline_box(2, 2, 14, 6, c("coolwhite", 5), c("steel", 2))   # 3/4 top plane
    cv.outline_box(2, 5, 14, 14, c("coolwhite", 4), c("steel", 1), sh=c("coolwhite", 2))
    # Dark phosphor screen with bright green QRS heartbeat spike!
    cv.rect(4, 7, 11, 12, c("green", 0))
    cv.px(4, 10, c("green", 4))
    cv.px(5, 10, c("green", 4))
    cv.px(6, 8, c("foliage", 6))   # R-wave peak!
    cv.px(7, 11, c("green", 4))
    cv.px(8, 9, c("foliage", 6))
    cv.px(9, 10, c("green", 4))
    cv.px(10, 10, c("green", 4))
    cv.px(12, 8, c("red", 4))      # pulse LED
    cv.px(12, 10, c("yellow", 4))

    # --- Tall Chrome IV Drip Stand at Back-Right (x=39..46, y=0..29) ---
    cv.vline(42, 1, 28, c("steel", 6))
    cv.vline(43, 1, 28, c("steel", 3))
    cv.hline(39, 46, 1, c("steel", 5))  # 2-hook IV crossbar
    # Wheeled star base at floor (y=27..29)
    cv.hline(39, 46, 28, c("steel", 4))
    cv.px(39, 29, c("kuro", 1))
    cv.px(45, 29, c("kuro", 1))
    # Translucent Saline IV Bag (left hook: x=38..41, y=2..8)
    cv.outline_box(38, 2, 42, 8, c("glass", 5), c("steel", 3), hi=c("white", 6))
    cv.hline(39, 41, 5, c("glass", 3))
    # Red Blood/Plasma Bag (right hook: x=44..47, y=2..8)
    cv.outline_box(44, 2, 47, 8, c("red", 3), c("red", 1), hi=c("red", 5))
    # Thin IV line looping down to cot
    for lx, ly in ((40, 8), (39, 10), (38, 12), (36, 14), (34, 15)):
        cv.px(lx, ly, c("glass", 5))

    # --- 3/4 Field Stretcher Cot (x=7..42, y=13..29) ---
    # Protruding wooden stretcher carry handles at left & right ends
    cv.rect(6, 16, 9, 18, c("wood", 4))
    cv.px(6, 16, c("cedar", 5))
    cv.rect(40, 16, 44, 18, c("wood", 4))
    cv.px(43, 16, c("cedar", 5))

    # Folding aluminum X-legs under cot (y=22..29)
    for base_x in (11, 23, 34):
        for i in range(6):
            cv.px(base_x + i, 23 + i, c("steel", 5))
            cv.px(base_x + 5 - i, 23 + i, c("steel", 3))
        cv.px(base_x + 2, 25, c("kuro", 1))  # pivot rivet

    # 3/4 Stretcher Canvas Deck & Medical Bedding (x=8..41, y=13..23)
    cv.outline_box(8, 13, 41, 23, c("moss", 3), c("moss", 0), hi=c("moss", 4), sh=c("moss", 1))
    # Clean white medical pillow at left head (x=10..17, y=14..20)
    cv.outline_box(10, 14, 18, 20, c("white", 5), c("coolwhite", 2), hi=c("white", 6))
    # Crisp folded grey-white hospital sheet/blanket covering right half (x=21..39, y=14..22)
    cv.outline_box(21, 14, 39, 22, c("coolwhite", 4), c("coolwhite", 1), hi=c("white", 6), sh=c("coolwhite", 2))
    # Red medical cross patch stitched on blanket!
    cv.hline(28, 31, 17, c("red", 3))
    cv.vline(29, 16, 19, c("red", 3))
    # Aluminum side-rail bar along front edge of stretcher (y=21..23)
    cv.hline(8, 41, 21, c("steel", 6))
    cv.hline(8, 41, 22, c("steel", 3))
    cv.hline(8, 41, 23, c("kuro", 1))

    return cv


# ---------------------------------------------------------------------------
# 11. wl-w12-in-ammo-crate-stack (container, 3x2 = 48x32)
# ---------------------------------------------------------------------------
def build_ammo_crate_stack() -> Canvas:
    cv = Canvas(3, 2)

    # Contact shadow
    cv.rect(3, 28, 46, 32, c("asphalt", 0))

    # --- Low Wooden Duckboard Storage Pallet (x=2..45, y=25..30) ---
    cv.outline_box(2, 25, 45, 30, c("wood", 4), c("wood", 1), hi=c("cedar", 5), sh=c("wood", 2))
    for px in range(8, 42, 7):
        cv.vline(px, 26, 29, c("wood", 2))  # pallet slat gaps
    for skx in (5, 22, 39):
        cv.rect(skx, 28, skx + 4, 30, c("darkwood", 2))  # pallet runner blocks

    # --- 1) Large Olive-Drab Munitions Crate (Back-Left: x=4..29, y=8..26) ---
    # 3/4 Planked Crate Lid (y=8..15)
    cv.outline_box(4, 8, 29, 16, c("moss", 4), c("moss", 0), hi=c("moss", 5))
    cv.hline(6, 27, 11, c("moss", 2))  # lid plank seam
    # Yellow ammo stencil markings on lid
    cv.hline(17, 25, 13, c("yellow", 4))
    cv.hline(19, 24, 10, c("yellow", 4))
    # Crate Front Face (y=15..26)
    cv.outline_box(4, 15, 29, 26, c("moss", 2), c("kuro", 0), hi=c("moss", 3), sh=c("moss", 1))
    cv.hline(6, 27, 20, c("moss", 1))
    # Reinforced black-iron corner brackets + silver toggle latches
    for bx in (4, 26):
        cv.rect(bx, 8, bx + 3, 11, c("kuro", 2))
        cv.rect(bx, 15, bx + 3, 18, c("kuro", 2))
        cv.rect(bx, 23, bx + 3, 26, c("kuro", 2))
    for lx in (10, 22):
        cv.rect(lx, 14, lx + 2, 18, c("steel", 5))
        cv.px(lx, 14, c("steel", 6))
    # Yellow ordnance diamond / stripe on front
    cv.rect(14, 18, 19, 22, c("yellow", 4))
    cv.rect(15, 19, 18, 21, c("kuro", 1))

    # --- 2) Top-Stacked Compact .50 Cal Steel Ammo Can (x=7..20, y=2..11) ---
    cv.drop_shadow(8, 10, 21, 12, c("moss", 1))
    cv.outline_box(7, 3, 20, 7, c("midori", 4), c("midori", 0), hi=c("midori", 5))
    cv.hline(11, 16, 2, c("steel", 5))  # top wire carry handle
    cv.outline_box(7, 6, 20, 11, c("midori", 2), c("kuro", 0), hi=c("midori", 3))
    cv.rect(8, 5, 10, 9, c("steel", 4))  # hinged end-latch
    cv.hline(12, 17, 8, c("yellow", 5))  # yellow caliber stencil

    # --- 3) Iconic Red Steel Fuel Jerrycan (Back-Right: x=30..43, y=9..27) ---
    # Triple-bar carry handle + angled brass screw spout at top (y=8..13)
    cv.outline_box(31, 9, 42, 13, c("red", 4), c("red", 0), hi=c("red", 5))
    cv.rect(34, 10, 40, 11, c("kuro", 1))  # handle cutout
    # Brass pouring spout at top-left of jerrycan
    cv.rect(31, 7, 34, 10, c("steel", 4))
    cv.rect(30, 6, 33, 8, c("yellow", 5))
    # Main Jerrycan Body (x=30..43, y=12..27) with embossed 'X' stiffening ribs!
    cv.outline_box(30, 12, 43, 27, c("red", 3), c("red", 0), hi=c("red", 4), sh=c("red", 1))
    cv.outline_box(32, 15, 41, 25, c("red", 2), c("red", 1))
    for i in range(6):
        cv.px(33 + i, 16 + i, c("red", 4))
        cv.px(39 - i, 16 + i, c("red", 4))
    cv.px(36, 19, c("red", 5))  # center embossed square glint

    # --- 4) Front-Center Ribbed Steel Gas-Mask Storage Canister & Case (x=19..33, y=15..28) ---
    cv.drop_shadow(20, 17, 34, 28, c("kuro", 0))
    # Cylindrical gunmetal gas-mask canister standing in front
    cv.outline_box(20, 17, 32, 28, c("steel", 3), c("kuro", 0), hi=c("steel", 5), sh=c("steel", 1))
    # Crisp dark-rimmed 3/4 lid on canister (y=15..19)
    cv.outline_box(20, 15, 32, 19, c("steel", 4), c("kuro", 0), hi=c("steel", 6))
    cv.hline(24, 28, 14, c("kuro", 1))  # canvas carry strap loop on lid
    cv.hline(24, 28, 15, c("moss", 3))
    # Horizontal corrugation ribs & yellow bio-mask stencil badge
    cv.hline(21, 31, 21, c("kuro", 2))
    cv.hline(21, 31, 25, c("kuro", 2))
    cv.rect(24, 21, 28, 25, c("yellow", 4))
    cv.px(25, 22, c("kuro", 1))  # tiny gas-mask goggle eyes icon!
    cv.px(27, 22, c("kuro", 1))
    cv.px(26, 24, c("kuro", 1))  # filter snout dot

    return cv


# ---------------------------------------------------------------------------
# 12. wl-w12-in-vault-overseer-desk (low_furniture, 4x2 = 64x32)
# ---------------------------------------------------------------------------
def build_vault_overseer_desk() -> Canvas:
    cv = Canvas(4, 2)

    # Curved contact shadow following rounded bullnose pedestal ends
    cv.ellipse_fill(12, 28, 9.5, 3.0, c("asphalt", 0))
    cv.ellipse_fill(51, 28, 9.5, 3.0, c("asphalt", 0))
    cv.rect(11, 27, 52, 31, c("asphalt", 0))

    # --- Curved Art-Deco Vault Steel Pedestal Base (x=4..59, y=18..29) ---
    for y in range(18, 29):
        # Taper/round outer x bounds near bottom
        inset = 2 if y >= 27 else (1 if y >= 25 else 0)
        x0, x1 = 4 + inset, 60 - inset
        for x in range(x0, x1):
            if x == x0 or x == x1 - 1 or y == 28:
                col = c("kuro", 0)
            elif x < x0 + 4 or (26 <= x <= 37):
                col = c("tile", 2)
            elif x < 14 or (38 <= x <= 46):
                col = c("tile", 4)  # curved specular sheen on twin rounded pedestals!
            elif x > x1 - 5:
                col = c("tile", 1)
            else:
                col = c("tile", 3)
            cv.px(x, y, col)

    # Streamlined Art-Deco horizontal chrome speed-ribs on left & right curved pedestals
    for ry in (22, 25):
        cv.hline(6, 21, ry, c("steel", 6))
        cv.hline(6, 21, ry + 1, c("kuro", 1))
        cv.hline(43, 58, ry, c("steel", 6))
        cv.hline(43, 58, ry + 1, c("kuro", 1))

    # Central Recessed Vault Gear / Overseer Emblem Panel (x=23..41, y=20..28)
    cv.outline_box(23, 20, 41, 28, c("navy", 1), c("kuro", 0))
    # Golden Vault Gear Cog Emblem in center (cx=32, cy=24)
    cv.hline(25, 39, 24, c("yellow", 4))  # Vault wings bar
    cv.ellipse_fill(32, 24, 3.2, 2.8, c("yellow", 4))
    cv.px(32, 20, c("yellow", 5))
    cv.px(32, 27, c("yellow", 3))
    cv.ellipse_fill(32, 24, 1.6, 1.6, c("navy", 1))
    cv.px(32, 24, c("yellow", 5))

    # --- Sweeping Rounded 3/4 Steel & Brass-Trimmed Desktop (x=3..60, y=9..20) ---
    for y in range(9, 20):
        # Elliptical rounded left & right bullnose ends
        dy = abs(y - 14.0)
        curve = int((dy * dy) // 5)
        x0, x1 = 3 + curve, 61 - curve
        for x in range(x0, x1):
            if y == 9 or x == x0 or x == x1 - 1:
                col = c("tile", 0)
            elif y == 19:
                col = c("kuro", 1)
            elif y == 18:
                # Polished Vault-Tec brass/gold wrap-around bullnose trim!
                col = c("yellow", 5 if x < 34 else 4)
            elif y == 10:
                col = c("steel", 6)
            else:
                col = c("tile", 4 if (x + y) % 11 != 0 else 5)
            cv.px(x, y, col)

    # Recessed dark-teal executive desk blotter pad in center (x=18..46, y=11..17)
    cv.outline_box(18, 11, 46, 17, c("teal", 1), c("kuro", 1), sh=c("teal", 2))

    # --- Centerpiece: Retro Dome-Topped CRT Overseer Terminal (x=24..40, y=1..16) ---
    # Sculpted 3/4 rounded steel terminal hood with crisp dark contour (y=1..6)
    cv.ellipse_fill(32, 4.5, 7.6, 3.6, c("kuro", 1))
    cv.ellipse_fill(32, 4.7, 6.6, 2.8, c("steel", 4))
    cv.ellipse_fill(31, 4.0, 4.6, 1.8, c("steel", 6))
    # Terminal front bezel & glowing green phosphor curved CRT (x=25..39, y=5..13)
    cv.outline_box(25, 5, 39, 13, c("steel", 3), c("kuro", 1), hi=c("steel", 5))
    cv.rect(27, 6, 37, 11, c("green", 1))
    # Crisp Overseer terminal data lines & cursor
    cv.hline(28, 35, 7, c("foliage", 6))
    cv.hline(28, 33, 9, c("green", 4))
    cv.px(35, 9, c("foliage", 6))  # blinking block cursor
    cv.px(37, 11, c("yellow", 4))  # power jewel
    # Angled mechanical terminal keyboard in front of monitor (x=26..38, y=13..17)
    cv.outline_box(26, 13, 38, 17, c("coolwhite", 3), c("kuro", 1), hi=c("coolwhite", 5))
    for kx in range(28, 37, 2):
        cv.px(kx, 14, c("kuro", 2))
        cv.px(kx, 15, c("steel", 4))

    # --- Left Desk Props: Emerald Banker's Lamp & Vault Intercom (x=8..18, y=7..16) ---
    # Brass base & emerald-green glass shade lamp (x=9..15, y=7..15)
    cv.rect(10, 13, 14, 15, c("yellow", 4))
    cv.vline(12, 10, 14, c("yellow", 5))
    cv.outline_box(8, 7, 16, 11, c("green", 3), c("green", 0), hi=c("green", 5))
    cv.hline(9, 15, 11, c("yellow", 5))  # warm lamp glow spill!
    # Intercom box (x=15..19, y=13..16)
    cv.outline_box(15, 13, 19, 17, c("steel", 4), c("kuro", 1))
    cv.px(16, 14, c("red", 4))  # talk button

    # --- Right Desk Props: Manila Overseer Dossiers, Keycard & Brass Nameplate ---
    # Stacked manila folders (x=46..55, y=11..16)
    cv.outline_box(46, 11, 55, 16, c("cream", 4), c("wood", 2), hi=c("cream", 6))
    cv.hline(48, 53, 13, c("red", 3))  # "CLASSIFIED" red stamp stripe
    # Blue/gold Vault Overseer keycard (x=42..45, y=14..16)
    cv.rect(42, 14, 45, 16, c("blue", 4))
    cv.px(43, 14, c("yellow", 5))
    # Brass Overseer Nameplate on right desk edge (x=43..52, y=17..20)
    cv.outline_box(43, 17, 52, 20, c("yellow", 4), c("yellow", 1), hi=c("yellow", 5))

    return cv


# ---------------------------------------------------------------------------
# Preview sheet helper (/tmp/preview_w09.png at 3x nearest-neighbor)
# ---------------------------------------------------------------------------
def save_preview_3x(items: list[dict], out_path: Path, scale: int = 3) -> None:
    cols = 4
    rows = (len(items) + cols - 1) // cols
    cell_w = 64 * scale + 24
    cell_h = 48 * scale + 30
    pad = 16
    sheet = Image.new("RGBA", (pad * 2 + cols * cell_w, pad * 2 + rows * cell_h), (28, 28, 38, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, it in enumerate(items):
        r, col_i = divmod(idx, cols)
        ox = pad + col_i * cell_w
        oy = pad + r * cell_h
        im: Image.Image = it["canvas"].im
        sw, sh = im.width * scale, im.height * scale
        bx = ox + (cell_w - sw) // 2
        by = oy + 6 + (48 * scale - sh) // 2

        # Subtle checkerboard behind sprite to verify binary alpha cleanly
        step = 8 * scale
        for cy in range(by, by + sh, step):
            for cx in range(bx, bx + sw, step):
                even = ((cx - bx) // step + (cy - by) // step) % 2 == 0
                c_bg = (46, 48, 62, 255) if even else (38, 40, 52, 255)
                draw.rectangle([cx, cy, min(bx + sw - 1, cx + step - 1), min(by + sh - 1, cy + step - 1)], fill=c_bg)

        up = im.resize((sw, sh), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (bx, by))
        label = it["id"].replace("wl-w12-in-", "") + f" ({it['w']}x{it['h']})"
        draw.text((ox + 6, oy + 48 * scale + 10), label, fill=(215, 220, 230, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"[w09] Wrote 3x preview -> {out_path} ({sheet.width}x{sheet.height})")


def main() -> None:
    items = [
        {
            "id": "wl-w12-in-bunker-wall",
            "name": "지하 벙커 격벽",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["wasteland", "bunker", "vault", "wall", "indoor", "steel"],
            "description": "리벳 강철 격벽과 황색 배관·경고등이 붙은 지하 벙커 실내 벽체",
            "canvas": build_bunker_wall(),
        },
        {
            "id": "wl-w12-in-shanty-wall",
            "name": "판잣집 실내 벽체",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["wasteland", "shanty", "scrap", "wall", "indoor", "corrugated"],
            "description": "골강판과 합판 패치·배선관이 드러난 지상 판잣집 실내 벽체",
            "canvas": build_shanty_wall(),
        },
        {
            "id": "wl-w12-in-hydroponics-rack",
            "name": "수경재배 3단 선반",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["wasteland", "bunker", "hydroponics", "plants", "indoor", "rack"],
            "description": "자외선 식물생장등 아래 푸른 채소가 자라는 3단 수경재배 선반",
            "canvas": build_hydroponics_rack(),
        },
        {
            "id": "wl-w12-in-weapon-mod-bench",
            "name": "무기 개조 작업대",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": ["wasteland", "bunker", "workbench", "weapon", "tools", "indoor"],
            "description": "바이스·용접 토치·총기 설계도·공구 타공판이 달린 무기 개조 작업대",
            "canvas": build_weapon_mod_bench(),
        },
        {
            "id": "wl-w12-in-decon-shower",
            "name": "방사능 제독 샤워부스",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["wasteland", "bunker", "decon", "radiation", "shower", "indoor"],
            "description": "황색 안전 프레임과 노즐 파이프·경고등이 달린 방사능 제독 샤워부스",
            "canvas": build_decon_shower(),
        },
        {
            "id": "wl-w12-in-ham-radio-desk",
            "name": "무전 통신 콘솔",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": ["wasteland", "bunker", "radio", "console", "crt", "indoor"],
            "description": "브라운관 오실로스코프·마이크·황무지 지도가 놓인 무전 통신 콘솔",
            "canvas": build_ham_radio_desk(),
        },
        {
            "id": "wl-w12-in-bunk-bed-iron",
            "name": "방공호 2층 철침대",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["wasteland", "bunker", "bed", "bunk", "military", "indoor"],
            "description": "군용 국방색 모포와 철제 사다리가 달린 방공호 2층 철침대",
            "canvas": build_bunk_bed_iron(),
        },
        {
            "id": "wl-w12-in-ration-shelf",
            "name": "비상식량 앵글 선반",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["wasteland", "bunker", "rations", "shelf", "supplies", "indoor"],
            "description": "통조림·생수통·구급상자가 빽빽한 비상식량 철제 앵글 선반",
            "canvas": build_ration_shelf(),
        },
        {
            "id": "wl-w12-in-water-filter-rig",
            "name": "실내 정수 설비",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["wasteland", "bunker", "water", "filter", "purifier", "indoor"],
            "description": "유리 여과 실린더와 압력 게이지가 연결된 실내 정수기",
            "canvas": build_water_filter_rig(),
        },
        {
            "id": "wl-w12-in-medbay-cot",
            "name": "의무실 야전 들것 침대",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": ["wasteland", "bunker", "medbay", "cot", "medical", "indoor"],
            "description": "야전 들것 침대와 수액 걸이·심전도 모니터",
            "canvas": build_medbay_cot(),
        },
        {
            "id": "wl-w12-in-ammo-crate-stack",
            "name": "탄약 상자·보급품 더미",
            "type": "container",
            "w": 3,
            "h": 2,
            "tags": ["wasteland", "bunker", "ammo", "crate", "jerrycan", "container"],
            "description": "국방색 탄약 상자·연료 제리캔·방독면 보관함 더미",
            "canvas": build_ammo_crate_stack(),
        },
        {
            "id": "wl-w12-in-vault-overseer-desk",
            "name": "볼트 관리자 데스크",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": ["wasteland", "vault", "overseer", "desk", "terminal", "indoor"],
            "description": "볼트 관리자용 둥근 강철 데스크와 브라운관 단말기",
            "canvas": build_vault_overseer_desk(),
        },
    ]

    verify_and_publish("w09", "wasteland-ruins", items)
    save_preview_3x(items, Path("/tmp/preview_w09.png"), scale=3)


if __name__ == "__main__":
    main()
