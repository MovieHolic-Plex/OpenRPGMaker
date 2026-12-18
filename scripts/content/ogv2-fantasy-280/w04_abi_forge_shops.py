#!/usr/bin/env python3
"""Worker W04 — Track 1 (`atlas_biome_interior`): Blacksmith Forge, Armory, Tailor, Bakery & General Shop (18 sprites).

Outputs:
  - `tiledata/fantasy-ogv2-280/track1-interior/pieces/abi-ogv2-*.png` (18 files)
  - `tiledata/fantasy-ogv2-280/track1-interior/meta_w04.json`
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from fantasy_craft import (  # noqa: E402
    ASCII_WORD_RE,
    ROOT,
    Canvas,
    h2d,
    load_ramps,
    save_and_verify,
    validate_worker_meta,
)

OUT_ROOT = ROOT / "tiledata" / "fantasy-ogv2-280" / "track1-interior"
PIECES_DIR = OUT_ROOT / "pieces"
META_PATH = OUT_ROOT / "meta_w04.json"


# ---------------------------------------------------------------------------
# Reusable fine-detail helpers
# ---------------------------------------------------------------------------

def draw_framed_box(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    ramp: str,
    *,
    grain: str = "wood",
    seed: int = 11,
) -> None:
    cv.box34(x0, y0, w, top_h, front_h, ramp, seed=seed, grain=grain, bevel=True)


def draw_bolt_horiz(
    cv: Canvas,
    x0: int,
    y0: int,
    length: int,
    thick: int,
    cloth_ramp: str,
    *,
    ribbon: bool = False,
) -> None:
    """Horizontal rolled bolt of cloth with visible circular spiral end on left."""
    for dy in range(thick):
        if dy == 0:
            idx = 5
        elif dy < thick - 1:
            idx = 4 if dy == 1 else 3
        else:
            idx = 1
        cv.hline(x0 + 2, x0 + length - 1, y0 + dy, cv.c(cloth_ramp, idx))
    # Dark end contours
    cv.vline(x0 + length - 1, y0, y0 + thick - 1, cv.c(cloth_ramp, 0))
    # Left spiral end (cream core + dark cloth ring)
    cv.vline(x0, y0, y0 + thick - 1, cv.c(cloth_ramp, 0))
    if thick >= 3:
        cv.vline(x0 + 1, y0, y0 + thick - 1, cv.c(cloth_ramp, 2))
        cv.set_px(x0 + 1, y0 + thick // 2, cv.c("cream", 5))
    if ribbon and length >= 6:
        rx = x0 + length // 2
        cv.vline(rx, y0, y0 + thick - 1, cv.c("yellow", 4))
        cv.set_px(rx, y0, cv.c("yellow", 5))


# ---------------------------------------------------------------------------
# 1. abi-ogv2-smith-brick-forge-hood (48x48, 3x3)
# ---------------------------------------------------------------------------

def draw_smith_brick_forge_hood(ramps: dict) -> Canvas:
    cv = Canvas(3, 3, ramps)
    # Grounded contact shadow
    cv.rect_shadow(4, 41, 40, 6)

    # Upper chimney flue (x=15..32, y=1..10) with visible 3/4 cap rim
    cv.box34(15, 1, 18, 4, 6, "ibushi", seed=5, grain="metal")
    cv.fill_rect(17, 2, 14, 2, cv.c("kuro", 1))  # dark flue opening top
    cv.hline(14, 33, 9, cv.c("steel", 1))
    cv.hline(14, 33, 10, cv.c("steel", 4))
    for rx in (16, 20, 24, 28, 31):
        cv.set_px(rx, 10, cv.c("yellow", 4))

    # Trapezoidal riveted iron hood (y=11..23, widening from x=13..34 to x=5..42)
    for y in range(11, 22):
        t = (y - 11) / 10.0
        xl = int(round(13 - t * 7))
        xr = int(round(34 + t * 7))
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                cv.set_px(x, y, cv.c("steel", 0))
            else:
                u = (x - xl) / max(1.0, float(xr - xl))
                if u < 0.25:
                    idx = 4
                elif u < 0.55:
                    idx = 5 if (x + y) % 7 != 0 else 6
                elif u < 0.8:
                    idx = 3
                else:
                    idx = 2
                # Vertical iron panel seams
                if x in (18, 29):
                    idx = 1
                cv.set_px(x, y, cv.c("steel", idx))
        # Rivets beside panel seams
        if y % 3 == 0:
            cv.set_px(17, y, cv.c("steel", 6))
            cv.set_px(28, y, cv.c("steel", 5))

    # Heavy riveted lower hood band (x=5..42, y=21..23) with warm fire underglow
    cv.fill_rect(5, 21, 38, 3, cv.c("steel", 1))
    cv.hline(6, 41, 21, cv.c("steel", 4))
    cv.hline(5, 42, 23, cv.c("kuro", 0))
    for rx in range(7, 41, 4):
        cv.set_px(rx, 22, cv.c("yellow", 4))
    # Warm glow reflected on hood bottom edge
    cv.hline(12, 35, 23, cv.c("orange", 2))

    # Side iron support brackets connecting hood to hearth
    for bx in (7, 40):
        cv.vline(bx, 24, 27, cv.c("steel", 0))
        cv.vline(bx + (1 if bx < 24 else -1), 24, 27, cv.c("steel", 3))

    # Heavy red-brick hearth base (x=4..43, top y=24..33, front y=34..45)
    cv.box34(4, 24, 40, 10, 12, "brick", seed=19, grain="stone")

    # Stone corner quoins on front face & top corners
    for qy in (35, 39, 43):
        cv.fill_rect(5, qy, 4, 2, cv.c("stone", 4))
        cv.fill_rect(39, qy, 4, 2, cv.c("stone", 2))
    cv.hline(5, 42, 33, cv.c("brick", 6))  # bright front brick lip

    # Recessed fire pit on 3/4 top hearth deck (x=10..37, y=25..32)
    cv.fill_rect(9, 25, 30, 8, cv.c("stone", 1))
    cv.hline(9, 38, 25, cv.c("stone", 0))
    cv.fill_rect(10, 26, 28, 6, cv.c("kuro", 1))

    # Dark coal lumps around rim + blazing charcoal core
    for y in range(26, 32):
        for x in range(10, 38):
            dist = ((x - 23.5) / 12.5) ** 2 + ((y - 29.0) / 3.2) ** 2
            n = h2d(x, y, 41) % 7
            if dist > 0.92:
                cv.set_px(x, y, cv.c("kuro", 1 if n < 4 else 2))
            elif dist > 0.62:
                cv.set_px(x, y, cv.c("red", 3 if n < 4 else 4))
            elif dist > 0.34:
                cv.set_px(x, y, cv.c("orange", 4 if n < 4 else 5))
            elif dist > 0.14:
                cv.set_px(x, y, cv.c("yellow", 4 if n < 3 else 5))
            else:
                cv.set_px(x, y, cv.c("white", 6))

    # Flickering forge flames rising toward hood
    cv.flame(19, 28, 5, "orange", "yellow")
    cv.flame(24, 28, 6, "red", "yellow")
    cv.flame(29, 28, 4, "orange", "yellow")

    # Heated sword blade half-buried in coals (hilt sticking out left)
    cv.line(7, 29, 12, 29, cv.c("wood", 2))
    cv.vline(12, 27, 31, cv.c("steel", 4))  # crossguard
    cv.line(13, 29, 18, 29, cv.c("steel", 5))
    cv.line(18, 29, 24, 28, cv.c("orange", 5))
    cv.line(24, 28, 31, 28, cv.c("yellow", 5))
    cv.set_px(29, 28, cv.c("white", 6))

    # Arched ash-pit alcove at front center (x=18..29, y=36..44)
    cv.fill_rect(18, 37, 12, 8, cv.c("kuro", 0))
    cv.hline(19, 28, 36, cv.c("kuro", 0))
    # Stone arch stones around alcove
    cv.hline(18, 29, 35, cv.c("stone", 4))
    cv.vline(17, 36, 44, cv.c("stone", 3))
    cv.vline(30, 36, 44, cv.c("stone", 2))
    # Glowing fallen embers in ash pit
    cv.hline(20, 27, 43, cv.c("red", 3))
    cv.hline(22, 25, 42, cv.c("orange", 4))
    cv.set_px(23, 42, cv.c("yellow", 5))

    # Iron poker leaning on right front corner
    cv.line(41, 26, 44, 44, cv.c("steel", 0))
    cv.line(40, 26, 43, 44, cv.c("steel", 4))
    cv.set_px(40, 25, cv.c("yellow", 4))
    return cv


# ---------------------------------------------------------------------------
# 2. abi-ogv2-leather-giant-bellows (32x32, 2x2)
# ---------------------------------------------------------------------------

def draw_leather_giant_bellows(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(15.5, 26.0, 12.5, 3.5)

    # Heavy timber cradle frame (legs & stretcher rails)
    for lx in (5, 19):
        cv.fill_rect(lx, 18, 3, 10, cv.c("darkwood", 2))
        cv.vline(lx, 18, 27, cv.c("darkwood", 0))
        cv.vline(lx + 1, 18, 27, cv.c("wood", 4))
        cv.hline(lx, lx + 2, 27, cv.c("darkwood", 0))
    # Cross rail with lit top
    cv.hline(5, 21, 23, cv.c("wood", 5))
    cv.hline(5, 21, 24, cv.c("darkwood", 1))

    # Teardrop helper: half-height at x (wide rounded left x=5..23 -> narrow neck x=23)
    def half_w_at(x: int) -> float:
        if x < 5 or x > 23:
            return -1.0
        if x <= 12:
            # Rounded rear curve
            u = (x - 12.0) / 7.2
            return 5.2 * math.sqrt(max(0.0, 1.0 - u * u))
        # Taper from x=12 (5.2) to x=23 (1.6)
        t = (x - 12.0) / 11.0
        return 5.2 * (1.0 - t) + 1.6 * t

    # Bottom wooden board edge (y around 20..22)
    for x in range(5, 24):
        hw = half_w_at(x)
        yb = int(round(18.5 + hw * 0.55))
        cv.set_px(x, yb + 1, cv.c("wood", 0))
        cv.set_px(x, yb, cv.c("wood", 3))

    # Pleated brown leather accordion body (3 distinct pleats between y_top and y_bot)
    for x in range(5, 24):
        hw = half_w_at(x)
        yt = int(round(10.0 + (5.2 - hw) * 0.35))
        yb = int(round(18.5 + hw * 0.55))
        for y in range(yt + 1, yb):
            rel = (y - yt)
            pleat = rel % 3
            if x == 5 or x == 23:
                col = cv.c("cha", 0)
            elif pleat == 0:
                col = cv.c("cha", 1)  # deep fold crease
            elif pleat == 1:
                col = cv.c("cha", 5 if x < 15 else 4)  # lit leather bulge
            else:
                col = cv.c("cha", 3 if x < 16 else 2)
            cv.set_px(x, y, col)

    # Lit 3/4 top oak paddle board (centered cy=10.5, teardrop x=5..23)
    cy_top = 10.5
    for x in range(5, 24):
        hw = half_w_at(x)
        y0 = int(round(cy_top - hw))
        y1 = int(round(cy_top + hw))
        for y in range(y0, y1 + 1):
            if y == y0 or y == y1 or x == 5 or x == 23:
                cv.set_px(x, y, cv.c("wood", 0))
            elif y == y1 - 1:
                # Bright bevel lip + brass rivets along lower edge
                if x % 3 == 1:
                    cv.set_px(x, y, cv.c("yellow", 5))
                else:
                    cv.set_px(x, y, cv.c("cedar", 6))
            else:
                grain = 4 if (y % 3 == 0 and h2d(x, y, 7) % 3 == 0) else 5
                if y <= y0 + 2 and x < 17:
                    grain = 6
                cv.set_px(x, y, cv.c("cedar", grain))

    # Decorative iron strap & centre medallion on top oak board
    cv.fill_ellipse(12, 10, 2.2, 1.8, cv.c("steel", 2))
    cv.set_px(12, 10, cv.c("yellow", 5))
    cv.vline(20, 9, 12, cv.c("steel", 2))
    cv.vline(21, 9, 12, cv.c("steel", 4))

    # Left wooden pump handle + brass finial
    cv.fill_rect(1, 9, 5, 3, cv.c("wood", 3))
    cv.hline(2, 5, 9, cv.c("cedar", 5))
    cv.hline(1, 5, 11, cv.c("wood", 0))
    cv.vline(1, 9, 11, cv.c("yellow", 4))
    cv.set_px(1, 9, cv.c("yellow", 5))

    # Tapered brass collar & forged iron blast nozzle on right (x=23..30, y=13..17)
    cv.fill_rect(23, 13, 3, 5, cv.c("yellow", 3))
    cv.hline(23, 25, 13, cv.c("yellow", 5))
    cv.hline(23, 25, 17, cv.c("yellow", 1))
    # Iron nozzle pipe
    cv.fill_rect(26, 14, 5, 3, cv.c("steel", 3))
    cv.hline(26, 29, 14, cv.c("steel", 5))
    cv.hline(26, 30, 16, cv.c("steel", 0))
    cv.vline(30, 14, 16, cv.c("kuro", 0))
    return cv


# ---------------------------------------------------------------------------
# 3. abi-ogv2-heavy-horn-anvil-stump (32x32, 2x2)
# ---------------------------------------------------------------------------

def draw_heavy_horn_anvil_stump(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(15.5, 26.5, 12.5, 3.8)

    # Thick cylindrical oak stump (cx=15, y_top=14, rx=9, ry_top=3, body_h=11)
    cv.cylinder34(15, 14, 9, 3, 11, "wood", rim_ramp="cedar", seed=29)
    # Concentric wood-grain ring detail on visible stump top
    cv.stroke_ellipse(15, 14, 7, 2, cv.c("cedar", 3))
    # Bark vertical furrows & flaring root toes
    for bx in (9, 13, 17, 21):
        cv.vline(bx, 17, 25, cv.c("darkwood", 1))
    cv.fill_rect(5, 25, 3, 2, cv.c("wood", 2))
    cv.hline(5, 7, 26, cv.c("wood", 0))
    cv.fill_rect(23, 25, 3, 2, cv.c("wood", 1))
    cv.hline(23, 25, 26, cv.c("wood", 0))

    # Forged steel London-pattern horn anvil on top of stump
    # Stepped base feet (x=10..20, y=12..15)
    cv.fill_rect(10, 13, 11, 3, cv.c("steel", 2))
    cv.hline(10, 20, 15, cv.c("steel", 0))
    cv.hline(11, 19, 13, cv.c("steel", 4))
    # Narrow waist (x=12..18, y=10..12)
    cv.fill_rect(12, 10, 7, 3, cv.c("steel", 3))
    cv.vline(12, 10, 12, cv.c("steel", 0))
    cv.vline(18, 10, 12, cv.c("steel", 1))

    # Heavy upper body & heelfront (x=9..24, y=6..10)
    cv.fill_rect(9, 6, 15, 5, cv.c("steel", 3))
    # Lit flat steel top working face (x=9..23, y=5..8 -> 4px deep 3/4 plane!)
    cv.fill_rect(9, 5, 15, 4, cv.c("steel", 5))
    cv.hline(9, 23, 5, cv.c("steel", 1))
    cv.hline(10, 22, 6, cv.c("steel", 6))
    cv.hline(10, 23, 8, cv.c("coolwhite", 5))  # gleaming front bevel
    cv.vline(24, 6, 9, cv.c("steel", 0))
    cv.hline(9, 23, 10, cv.c("steel", 0))
    # Hardy hole & pritchel hole on top face
    cv.fill_rect(20, 6, 2, 2, cv.c("kuro", 1))
    cv.set_px(18, 7, cv.c("kuro", 1))

    # Conical horn tapering left (x=3..9, y=6..9)
    for x in range(3, 10):
        t = (x - 3) / 6.0  # 0 at tip -> 1 at shoulder
        y_top = 7 if t < 0.45 else 6
        y_bot = 8 if t < 0.35 else (9 if t < 0.75 else 10)
        cv.set_px(x, y_top, cv.c("steel", 1 if x == 3 else 6))
        for y in range(y_top + 1, y_bot):
            cv.set_px(x, y, cv.c("steel", 4 if y == y_top + 1 else 2))
        cv.set_px(x, y_bot, cv.c("steel", 0))

    # Heavy iron hold-down chain wrapping anvil base onto stump
    for cx_p, cy_p in ((11, 15), (12, 17), (13, 19), (19, 15), (18, 17), (17, 19)):
        cv.set_px(cx_p, cy_p, cv.c("kuro", 0))
        cv.set_px(cx_p + 1, cy_p, cv.c("steel", 4))
    cv.fill_rect(12, 20, 2, 2, cv.c("yellow", 4))  # brass staple
    cv.fill_rect(17, 20, 2, 2, cv.c("yellow", 3))

    # Cross-peen hammer resting on left side / stump shoulder
    cv.line(5, 22, 10, 17, cv.c("cedar", 5))
    cv.line(5, 23, 10, 18, cv.c("wood", 1))
    cv.fill_rect(9, 16, 4, 2, cv.c("steel", 5))
    cv.hline(9, 12, 18, cv.c("steel", 0))

    # Blacksmith tongs leaning at bottom-right against stump
    cv.line(23, 17, 27, 27, cv.c("steel", 0))
    cv.line(25, 17, 29, 27, cv.c("steel", 0))
    cv.line(24, 18, 28, 26, cv.c("steel", 4))
    cv.set_px(25, 20, cv.c("yellow", 4))  # rivet hinge
    return cv


# ---------------------------------------------------------------------------
# 4. abi-ogv2-stone-quenching-trough (32x32, 2x2)
# ---------------------------------------------------------------------------

def draw_stone_quenching_trough(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(3, 23, 26, 6)

    # Chiselled granite rectangular trough (x=3..28, top y=9..18, front y=19..27)
    cv.box34(3, 9, 26, 10, 9, "stone", seed=23, grain="stone")

    # Iron corner reinforcement straps
    for cx_b in (3, 26):
        cv.fill_rect(cx_b, 9, 3, 2, cv.c("steel", 3))
        cv.fill_rect(cx_b, 18, 3, 3, cv.c("steel", 2))
        cv.set_px(cx_b + 1, 19, cv.c("yellow", 4))

    # Recessed water interior (x=6..25, y=11..16)
    cv.hline(6, 25, 11, cv.c("stone", 1))  # inner north wall shadow
    for y in range(12, 17):
        for x in range(6, 26):
            idx = 4 if (x + y * 2) % 5 != 0 else 5
            if y == 12 or x == 25:
                idx = 2
            cv.set_px(x, y, cv.c("glass", idx))
    # Bright cool water ripples
    cv.hline(8, 13, 13, cv.c("glass", 6))
    cv.hline(17, 22, 15, cv.c("glass", 6))
    cv.hline(11, 16, 16, cv.c("teal", 4))

    # Damp dark stain & brass drain plug on front stone wall
    cv.hline(13, 19, 19, cv.c("stone", 1))
    cv.fill_rect(15, 23, 3, 3, cv.c("steel", 1))
    cv.set_px(16, 24, cv.c("yellow", 4))

    # Hot glowing sword plunged diagonally across rim into cool water
    # Leather hilt & pommel overhanging top-left (x=6..11, y=6..10)
    cv.fill_rect(5, 6, 2, 2, cv.c("yellow", 4))  # pommel
    cv.line(7, 7, 10, 9, cv.c("cha", 3), thick=2)
    cv.line(9, 11, 12, 8, cv.c("yellow", 5))  # brass crossguard
    cv.line(10, 12, 13, 9, cv.c("yellow", 2))
    # Upper steel blade turning glowing orange-yellow at water entry (x=12..19, y=10..14)
    cv.line(12, 10, 15, 12, cv.c("steel", 5), thick=2)
    cv.line(15, 12, 18, 13, cv.c("orange", 5), thick=2)
    cv.set_px(17, 13, cv.c("yellow", 5))
    cv.set_px(18, 13, cv.c("white", 6))
    # Submerged blade glowing faintly through blue water
    cv.line(19, 14, 23, 15, cv.c("teal", 5))
    # Concentric quench ripple around entry point
    cv.stroke_ellipse(18, 14, 4, 1.6, cv.c("glass", 6))

    # Wisps of rising white-blue steam above quench point (y=2..9)
    steam_pts = [
        (17, 9, 5), (18, 8, 6), (16, 7, 5), (17, 6, 6), (18, 5, 4), (17, 4, 5),
        (21, 9, 4), (22, 8, 6), (21, 7, 5), (22, 6, 4), (21, 5, 5),
        (14, 8, 4), (13, 7, 5), (14, 6, 4),
    ]
    for sx, sy, sidx in steam_pts:
        cv.set_px(sx, sy, cv.c("coolwhite", min(5, sidx)))
    cv.set_px(18, 7, cv.c("white", 6))
    cv.set_px(21, 8, cv.c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 5. abi-ogv2-pedal-grindstone-wheel (32x32, 2x2)
# ---------------------------------------------------------------------------

def draw_pedal_grindstone_wheel(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(4, 24, 24, 5)

    # Back timber frame rail (y=13..15) + back legs
    cv.box34(5, 13, 21, 2, 2, "wood", seed=9, grain="wood")
    cv.vline(6, 15, 25, cv.c("darkwood", 1))
    cv.vline(24, 15, 25, cv.c("darkwood", 1))

    # Round sandstone wheel in 3/4:
    # Draw offset back rim (cx=13, cy=12, r=7) + front face (cx=15, cy=13, r=7) so 3px cylindrical edge shows!
    for dy in range(-7, 8):
        for dx in range(-7, 8):
            d2 = dx * dx + dy * dy
            if d2 <= 52:
                # Back/rim thickness shifted (-2, -1)
                bx, by = 13 + dx, 11 + dy
                if d2 >= 38:
                    cv.set_px(bx, by, cv.c("cream", 0))
                else:
                    cv.set_px(bx, by, cv.c("cream", 5 if dy < 0 else 3))

    # Connect top/left outer cylindrical grinding rim cleanly
    for ang_i in range(60):
        ang = 2.0 * math.pi * ang_i / 60.0
        ox = int(round(math.cos(ang) * 7.0))
        oy = int(round(math.sin(ang) * 7.0))
        if ox <= 2 or oy <= 1:
            is_top_lit = (oy < -2)
            col = cv.c("cream", 6 if is_top_lit else 4)
            cv.line(13 + ox, 11 + oy, 15 + ox, 12 + oy, col)
            if abs(ox) == 7 or abs(oy) == 7:
                cv.set_px(13 + ox, 11 + oy, cv.c("cream", 0))

    # Front circular sandstone face (cx=15, cy=12, r=7)
    for dy in range(-7, 8):
        for dx in range(-7, 8):
            d2 = dx * dx + dy * dy
            x, y = 15 + dx, 12 + dy
            if 40 <= d2 <= 51:
                cv.set_px(x, y, cv.c("stone", 0))
            elif d2 < 40:
                if 16 <= d2 <= 22:
                    idx = 2  # concentric sandstone grit groove
                elif dx + dy < -2:
                    idx = 5
                elif dx + dy < 3:
                    idx = 4
                else:
                    idx = 3
                cv.set_px(x, y, cv.c("cream", idx))

    # Forged iron axle bearing & hub
    cv.fill_rect(14, 11, 3, 3, cv.c("steel", 2))
    cv.set_px(14, 11, cv.c("steel", 6))

    # Front timber frame rail (x=4..26, y=15..18) + angled A-frame front legs
    cv.box34(4, 15, 22, 2, 2, "cedar", seed=14, grain="wood")
    # Front legs
    for lx0, lx1 in ((6, 4), (23, 25)):
        cv.line(lx0, 18, lx1, 27, cv.c("wood", 0))
        cv.line(lx0 + 1, 18, lx1 + 1, 27, cv.c("cedar", 4))
        cv.line(lx0 + 2, 18, lx1 + 2, 27, cv.c("wood", 1))
    # Lower stretcher bar
    cv.hline(6, 24, 24, cv.c("wood", 3))
    cv.hline(6, 24, 25, cv.c("wood", 0))

    # Iron crank arm & connecting rod down to wooden foot treadle
    cv.line(15, 12, 18, 15, cv.c("steel", 5))
    cv.line(18, 15, 18, 25, cv.c("steel", 2))
    # Wooden foot pedal plank (x=11..21, y=25..27) with lit 3/4 top
    cv.fill_rect(11, 25, 11, 2, cv.c("cedar", 5))
    cv.hline(11, 21, 27, cv.c("wood", 0))
    cv.vline(11, 25, 27, cv.c("wood", 0))
    cv.vline(21, 25, 27, cv.c("wood", 0))

    # Small water-drip bucket mounted on right post (x=23..29, y=7..14)
    cv.cylinder34(26, 8, 3, 2, 5, "floorwood", liquid_ramp="glass", seed=3)
    cv.hline(23, 29, 10, cv.c("yellow", 4))  # brass hoop
    cv.set_px(22, 11, cv.c("glass", 5))  # water drip onto wheel
    return cv


# ---------------------------------------------------------------------------
# 6. abi-ogv2-forged-sword-wall-rack (48x32, 3x2)
# ---------------------------------------------------------------------------

def draw_forged_sword_wall_rack(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(3, 25, 42, 5)

    # Oak frame backing & side uprights (x=3..44, y=3..28)
    cv.fill_rect(4, 8, 40, 15, cv.c("darkwood", 1))
    for px_x in range(8, 42, 6):
        cv.vline(px_x, 8, 22, cv.c("darkwood", 0))

    # Lit 3/4 upper oak cornice shelf (x=3..44, y=3..8, 5px top + 2px lip)
    cv.box34(3, 3, 42, 4, 2, "cedar", seed=12, grain="wood")
    # Small whetstone box & weapon-oil bottle on top shelf
    cv.box34(7, 1, 6, 2, 2, "wood", seed=3)
    cv.fill_rect(37, 1, 3, 4, cv.c("glass", 4))
    cv.set_px(38, 0, cv.c("yellow", 4))
    cv.set_px(37, 2, cv.c("glass", 6))

    # Lower 3/4 oak trough base (x=3..44, y=22..28, 4px top ledge + 3px front)
    cv.box34(3, 22, 42, 4, 3, "cedar", seed=21, grain="wood")
    # Recessed weapon-butt groove on lower shelf
    cv.hline(6, 41, 24, cv.c("darkwood", 0))

    # Side oak stiles & wrought-iron peg bar
    for sx in (3, 43):
        cv.fill_rect(sx, 7, 2, 16, cv.c("wood", 3))
        cv.vline(sx, 7, 23, cv.c("wood", 0))
    cv.hline(5, 42, 11, cv.c("steel", 3))
    cv.hline(5, 42, 12, cv.c("steel", 0))
    for rx in (10, 18, 27, 37):
        cv.set_px(rx, 11, cv.c("yellow", 4))

    # Weapon 1: Heavy Steel Broadsword / Claymore (x=8..13, y=7..24)
    cv.set_px(10, 6, cv.c("yellow", 5))  # pommel
    cv.vline(10, 7, 9, cv.c("red", 3))   # crimson leather grip
    cv.hline(8, 12, 10, cv.c("yellow", 4))  # golden crossguard
    cv.set_px(8, 9, cv.c("yellow", 5))
    cv.set_px(12, 9, cv.c("yellow", 5))
    for y in range(11, 23):
        cv.set_px(9, y, cv.c("steel", 0))
        cv.set_px(10, y, cv.c("steel", 6 if y < 19 else 5))
        cv.set_px(11, y, cv.c("steel", 3))
        cv.set_px(12, y, cv.c("steel", 0))
    cv.set_px(10, 23, cv.c("steel", 5))
    cv.set_px(11, 23, cv.c("steel", 1))

    # Weapon 2: Silver Basket-Hilt Rapier (x=17..21, y=7..24)
    cv.fill_ellipse(19, 9, 2.0, 1.8, cv.c("yellow", 4))  # swept golden basket
    cv.set_px(19, 8, cv.c("yellow", 5))
    cv.hline(17, 21, 10, cv.c("steel", 5))
    for y in range(11, 24):
        cv.set_px(19, y, cv.c("coolwhite", 5 if y % 3 != 0 else 4))
        cv.set_px(20, y, cv.c("steel", 1))

    # Weapon 3: Double-Bit Battleaxe (x=24..32, y=7..24)
    cv.vline(28, 7, 24, cv.c("cedar", 4))
    cv.vline(29, 7, 24, cv.c("wood", 1))
    # Crescent twin blades (y=9..16)
    for dy in range(-3, 4):
        y = 13 + dy
        span = 4 if abs(dy) >= 2 else 3
        # Left blade
        for dx in range(1, span + 1):
            col = cv.c("steel", 6 if dx == span else (4 if dy < 0 else 3))
            cv.set_px(28 - dx, y, col)
        cv.set_px(28 - span - 1, y, cv.c("steel", 0))
        # Right blade
        for dx in range(1, span + 1):
            col = cv.c("steel", 5 if dx == span else (3 if dy < 0 else 2))
            cv.set_px(29 + dx, y, col)
        cv.set_px(29 + span + 1, y, cv.c("steel", 0))
    cv.fill_rect(28, 12, 2, 3, cv.c("yellow", 4))  # brass axe socket

    # Weapon 4: Dwarven Steel Warhammer (x=35..41, y=8..24)
    cv.vline(38, 8, 24, cv.c("cedar", 4))
    cv.vline(39, 8, 24, cv.c("wood", 1))
    # Faceted hammer block (x=35..41, y=9..13) with 3/4 top plane
    cv.fill_rect(35, 9, 7, 2, cv.c("steel", 5))
    cv.fill_rect(35, 11, 7, 3, cv.c("steel", 3))
    cv.hline(35, 41, 9, cv.c("steel", 1))
    cv.hline(35, 41, 13, cv.c("steel", 0))
    cv.vline(35, 9, 13, cv.c("steel", 6))  # striking face bevel
    cv.set_px(42, 11, cv.c("steel", 4))    # back armor spike
    cv.set_px(38, 11, cv.c("yellow", 4))
    return cv


# ---------------------------------------------------------------------------
# 7. abi-ogv2-paladin-plate-armor-stand (16x32, 1x2)
# ---------------------------------------------------------------------------

def draw_paladin_plate_armor_stand(ramps: dict) -> Canvas:
    cv = Canvas(1, 2, ramps)
    cv.ground_shadow(7.5, 28.0, 6.0, 2.5)

    # Stepped 3/4 oak plinth at bottom (x=2..13, y=24..29)
    cv.box34(2, 24, 12, 3, 3, "cedar", seed=7, grain="wood")
    cv.set_px(3, 25, cv.c("yellow", 4))
    cv.set_px(12, 25, cv.c("yellow", 4))

    # Central wooden stand pole (x=7..8, y=19..25)
    cv.vline(7, 19, 25, cv.c("wood", 4))
    cv.vline(8, 19, 25, cv.c("wood", 1))

    # Crimson velvet paladin tabard hanging below waist (x=5..10, y=17..22)
    cv.fill_rect(5, 17, 6, 6, cv.c("red", 3))
    cv.vline(5, 17, 22, cv.c("red", 1))
    cv.vline(10, 17, 22, cv.c("red", 1))
    cv.hline(5, 10, 22, cv.c("yellow", 4))  # gold embroidered hem
    cv.vline(7, 18, 21, cv.c("yellow", 4))

    # Layered silver pauldrons (left x=1..5, right x=10..14, y=10..15) with lit 3/4 top domes
    for px0, is_left in ((1, True), (10, False)):
        cv.fill_rect(px0, 10, 5, 5, cv.c("steel", 4 if is_left else 3))
        cv.hline(px0 + 1, px0 + 3, 10, cv.c("coolwhite", 5 if is_left else 4))
        cv.vline(px0 if is_left else px0 + 4, 10, 14, cv.c("steel", 0))
        cv.hline(px0, px0 + 4, 15, cv.c("yellow", 4))  # gold pauldron rim

    # Polished silver plate cuirass (x=4..11, y=10..17)
    cv.fill_rect(4, 10, 8, 8, cv.c("steel", 4))
    cv.fill_rect(5, 10, 4, 3, cv.c("coolwhite", 5))  # 3/4 upper chest highlight
    cv.vline(4, 10, 17, cv.c("steel", 1))
    cv.vline(11, 10, 17, cv.c("steel", 1))
    cv.hline(5, 10, 17, cv.c("yellow", 4))  # golden waist belt
    # Golden holy cross on breastplate
    cv.vline(7, 11, 15, cv.c("yellow", 5))
    cv.hline(6, 9, 12, cv.c("yellow", 5))

    # Crimson & white feather plume arcing from helm crown (y=1..5)
    cv.fill_poly([(7, 1), (12, 2), (13, 5), (9, 4)], cv.c("red", 4))
    cv.line(7, 1, 11, 2, cv.c("white", 6))
    cv.set_px(12, 3, cv.c("red", 2))
    cv.set_px(13, 4, cv.c("red", 0))

    # Visored silver great-helm (x=5..10, y=4..9)
    cv.fill_rect(5, 4, 6, 6, cv.c("steel", 4))
    cv.hline(6, 9, 4, cv.c("coolwhite", 5))  # top dome highlight
    cv.vline(5, 5, 9, cv.c("steel", 0))
    cv.vline(10, 5, 9, cv.c("steel", 0))
    cv.hline(6, 9, 7, cv.c("kuro", 0))       # T-visor eye slit
    cv.vline(7, 6, 9, cv.c("yellow", 4))     # golden nasal cross
    return cv


# ---------------------------------------------------------------------------
# 8. abi-ogv2-crimson-shield-spear-display (32x32, 2x2)
# ---------------------------------------------------------------------------

def draw_crimson_shield_spear_display(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(3, 25, 26, 5)

    # Lit 3/4 oak base platform (x=3..28, y=22..28)
    cv.box34(3, 22, 26, 4, 3, "cedar", seed=17, grain="wood")

    # Upright timber frame posts & upper crossbar (y=11..13)
    for sx in (5, 25):
        cv.fill_rect(sx, 9, 2, 14, cv.c("wood", 3))
        cv.vline(sx, 9, 22, cv.c("wood", 0))
    cv.box34(4, 11, 24, 2, 2, "wood", seed=5)

    # Five steel-tipped pikes standing upright behind shields
    for px_x in (7, 11, 16, 20, 24):
        cv.vline(px_x, 6, 23, cv.c("cedar", 4))
        cv.vline(px_x + 1, 6, 23, cv.c("wood", 1))
        # Diamond spearhead (y=1..6)
        cv.set_px(px_x, 1, cv.c("coolwhite", 5))
        cv.fill_rect(px_x - 1, 2, 3, 3, cv.c("steel", 5))
        cv.vline(px_x + 1, 2, 4, cv.c("steel", 2))
        cv.set_px(px_x - 1, 5, cv.c("steel", 0))
        cv.set_px(px_x + 1, 5, cv.c("steel", 0))
        # Crimson tassel below socket
        cv.hline(px_x - 1, px_x + 1, 6, cv.c("red", 4))

    def heater_shield(x0: int, y0: int, field_ramp: str, emblem: str) -> None:
        # 8px wide x 11px tall heater shield with bright 3/4 top rim
        for dy in range(11):
            shrink = 0 if dy < 6 else (dy - 5) // 2
            xl = x0 + shrink
            xr = x0 + 7 - shrink
            for x in range(xl, xr + 1):
                if dy == 0:
                    col = cv.c("yellow", 5)  # top bevel rim
                elif x == xl or x == xr or dy == 10:
                    col = cv.c("yellow", 2 if x == xr else 4)
                else:
                    col = cv.c(field_ramp, 4 if x < x0 + 4 and dy < 6 else 2)
                cv.set_px(x, y0 + dy, col)
            # Outer dark contour on bottom/right edges
            if dy >= 6:
                cv.set_px(xr + 1, y0 + dy, cv.c(field_ramp, 0))
        if emblem == "lion":
            cv.fill_rect(x0 + 3, y0 + 3, 2, 4, cv.c("yellow", 5))
            cv.set_px(x0 + 2, y0 + 4, cv.c("yellow", 4))
            cv.set_px(x0 + 5, y0 + 5, cv.c("yellow", 4))
        elif emblem == "sun":
            cv.fill_ellipse(x0 + 3.5, y0 + 4.5, 2.0, 2.0, cv.c("yellow", 5))
            cv.set_px(x0 + 3, y0 + 4, cv.c("white", 6))

    # Left: Crimson lion shield; Center: Royal-blue sun shield; Right: Ivory templar round shield
    heater_shield(3, 13, "red", "lion")
    heater_shield(12, 12, "blue", "sun")

    # Right round templar shield (cx=24, cy=18, r=4.2)
    cv.fill_ellipse(24, 18, 4.5, 5.0, cv.c("steel", 0))
    cv.fill_ellipse(24, 18, 3.6, 4.1, cv.c("cream", 5))
    cv.hline(22, 26, 14, cv.c("steel", 6))  # top 3/4 rim highlight
    cv.vline(24, 15, 21, cv.c("red", 3))
    cv.hline(21, 27, 18, cv.c("red", 3))
    cv.fill_rect(23, 17, 2, 2, cv.c("yellow", 5))  # central boss
    return cv


# ---------------------------------------------------------------------------
# 9. abi-ogv2-ingot-coal-crate-stack (32x32, 2x2)
# ---------------------------------------------------------------------------

def draw_ingot_coal_crate_stack(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(3, 24, 26, 6)

    def draw_ingot(x0: int, y0: int, ramp: str) -> None:
        # Crisp 5x3 trapezoidal 3/4 metal ingot bar
        cv.hline(x0 + 1, x0 + 3, y0, cv.c(ramp, 6 if len(cv.R[ramp]) > 6 else 5))
        cv.hline(x0, x0 + 4, y0 + 1, cv.c(ramp, 4))
        cv.hline(x0, x0 + 4, y0 + 2, cv.c(ramp, 1))
        cv.set_px(x0, y0 + 1, cv.c(ramp, 5))

    # 1. Back-left crate (x=2..17, y=4..19) filled with gleaming silver-blue mithril bars
    cv.box34(2, 5, 16, 7, 8, "wood", seed=8, grain="wood")
    cv.fill_rect(4, 6, 12, 5, cv.c("darkwood", 1))
    for ix, iy in ((4, 7), (10, 7), (6, 5), (9, 8)):
        draw_ingot(ix, iy, "glass")
    # Iron corner brackets
    cv.fill_rect(2, 11, 2, 2, cv.c("steel", 4))
    cv.fill_rect(16, 11, 2, 2, cv.c("steel", 3))

    # 2. Right heavy smelter bin (x=16..29, y=9..26) heaped with coal & raw ore
    cv.box34(16, 10, 14, 7, 10, "darkwood", seed=15, grain="wood")
    cv.fill_rect(18, 11, 10, 5, cv.c("kuro", 0))
    # Chunky coal mound rising slightly above rim + sparkling ore veins
    for y in range(8, 16):
        for x in range(18, 28):
            d = ((x - 22.5) / 5.2) ** 2 + ((y - 12.2) / 3.8) ** 2
            if d <= 1.0:
                n = h2d(x, y, 61) % 9
                if n == 0:
                    cv.set_px(x, y, cv.c("glass", 5))  # mithril ore fleck
                elif n == 1:
                    cv.set_px(x, y, cv.c("yellow", 4))  # pyrite/gold fleck
                else:
                    cv.set_px(x, y, cv.c("kuro", 3 if (x + y < 34 and n < 5) else 1))
    # Iron banding across coal bin front
    cv.hline(17, 28, 20, cv.c("steel", 3))
    cv.hline(17, 28, 24, cv.c("steel", 2))

    # 3. Front-left lower crate (x=3..19, y=14..28) packed with copper & gold ingots
    cv.box34(3, 14, 16, 7, 8, "cedar", seed=33, grain="wood")
    cv.fill_rect(5, 15, 12, 5, cv.c("darkwood", 1))
    draw_ingot(5, 16, "orange")
    draw_ingot(11, 16, "orange")
    draw_ingot(7, 14, "yellow")
    draw_ingot(10, 17, "rooftile")
    # Slatted front groove & corner irons
    cv.hline(4, 17, 24, cv.c("wood", 1))
    cv.fill_rect(3, 20, 2, 2, cv.c("steel", 4))
    cv.fill_rect(17, 20, 2, 2, cv.c("steel", 3))

    # Stray copper ingot + small iron shovel head at bottom-right
    draw_ingot(23, 26, "orange")
    return cv


# ---------------------------------------------------------------------------
# 10. abi-ogv2-weapon-shop-glass-counter (48x32, 3x2)
# ---------------------------------------------------------------------------

def draw_weapon_shop_glass_counter(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(3, 24, 42, 6)

    # Main 3/4 oak shop counter (x=2..45, top y=7..16 (10px), front y=17..28 (12px))
    cv.box34(2, 7, 44, 10, 12, "wood", seed=19, grain="wood")

    # Brass corner mouldings along counter rim
    for bx in (2, 33, 44):
        cv.fill_rect(bx, 7, 2, 2, cv.c("yellow", 4))
        cv.fill_rect(bx, 15, 2, 3, cv.c("yellow", 4))

    # Top-left & center glass vitrine top (x=5..32, y=8..15)
    cv.fill_rect(4, 8, 29, 7, cv.c("glass", 2))
    # Plush crimson velvet cushion inside vitrine (x=6..30, y=9..14)
    cv.fill_rect(6, 9, 25, 5, cv.c("red", 2))
    cv.hline(7, 29, 9, cv.c("red", 4))
    cv.set_px(6, 9, cv.c("yellow", 4))
    cv.set_px(30, 9, cv.c("yellow", 4))

    # Ornate jeweled daggers & gilded scabbard resting on velvet cushion
    # Top ornate dagger (x=9..21, y=10)
    cv.set_px(9, 10, cv.c("blue", 5))  # sapphire pommel
    cv.hline(10, 11, 10, cv.c("yellow", 5))
    cv.vline(12, 9, 11, cv.c("yellow", 4))
    cv.hline(13, 20, 10, cv.c("coolwhite", 5))
    # Lower gilded scabbard & emerald-hilted shortblade (x=14..28, y=12..13)
    cv.set_px(14, 12, cv.c("green", 5))
    cv.hline(15, 17, 12, cv.c("yellow", 5))
    cv.hline(18, 27, 12, cv.c("steel", 5))
    cv.hline(20, 28, 13, cv.c("yellow", 4))

    # Crisp glass reflection streaks across top pane
    cv.line(7, 14, 12, 8, cv.c("glass", 6))
    cv.line(21, 14, 27, 8, cv.c("coolwhite", 5))

    # Right oak counter surface: tied leather coin pouch + gold coins + brass service bell
    cv.fill_ellipse(38, 12, 2.6, 2.2, cv.c("cha", 4))
    cv.set_px(38, 9, cv.c("cha", 6))
    cv.hline(37, 39, 10, cv.c("red", 4))  # drawstring
    cv.set_px(42, 13, cv.c("yellow", 5))
    cv.set_px(41, 14, cv.c("yellow", 4))
    # Small brass bell on counter
    cv.fill_rect(35, 9, 2, 2, cv.c("yellow", 5))
    cv.set_px(35, 8, cv.c("steel", 5))

    # Front glass showcase window (x=5..32, y=19..25)
    cv.fill_rect(5, 19, 28, 6, cv.c("glass", 1))
    cv.hline(6, 31, 23, cv.c("red", 2))     # velvet floor visible inside front window
    cv.hline(9, 16, 22, cv.c("yellow", 4))  # gleaming scabbard side view
    cv.hline(21, 28, 22, cv.c("steel", 5))
    cv.line(8, 24, 12, 19, cv.c("glass", 5))
    cv.line(23, 24, 27, 19, cv.c("glass", 5))
    # Brass window bezel
    cv.hline(5, 32, 18, cv.c("yellow", 3))
    cv.hline(5, 32, 25, cv.c("yellow", 2))

    # Right front recessed oak cabinet door (x=35..43, y=19..26)
    cv.fill_rect(35, 19, 8, 7, cv.c("cedar", 3))
    cv.hline(35, 42, 19, cv.c("darkwood", 1))
    cv.vline(35, 19, 25, cv.c("darkwood", 1))
    cv.set_px(37, 22, cv.c("yellow", 5))  # brass knob
    return cv


# ---------------------------------------------------------------------------
# 11. abi-ogv2-tailor-silk-bolt-shelf (48x32, 3x2)
# ---------------------------------------------------------------------------

def draw_tailor_silk_bolt_shelf(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(3, 25, 42, 5)

    # Tall walnut/cedar shelving unit with 3/4 lit top plane (x=3..44, top y=3..8, front y=9..28)
    cv.box34(3, 3, 42, 6, 20, "wood", seed=13, grain="wood")

    # Props on 3/4 top roof: wicker yarn basket + folded pastel silks + brass shears
    cv.box34(8, 1, 9, 3, 3, "straw", seed=5)
    cv.fill_ellipse(10, 1, 1.8, 1.3, cv.c("pink", 4))
    cv.fill_ellipse(13, 1, 1.8, 1.3, cv.c("teal", 4))
    cv.fill_ellipse(15, 2, 1.5, 1.2, cv.c("yellow", 5))
    # Folded cloth stack on top right
    cv.fill_rect(28, 3, 8, 2, cv.c("blue", 4))
    cv.fill_rect(29, 1, 7, 2, cv.c("cream", 5))
    cv.line(38, 5, 42, 4, cv.c("steel", 5))  # tailor shears

    # Carve 3x3 recessed dark shelf cubbies (cols: 5..15, 18..29, 32..42; rows: 10..14, 16..20, 22..26)
    cols = [(5, 11), (18, 12), (32, 11)]
    rows = [(10, 5), (16, 5), (22, 5)]
    for ry, rh in rows:
        # Shelf plank lip below each row
        cv.hline(4, 43, ry + rh, cv.c("cedar", 5))
        for cx0, cw in cols:
            cv.fill_rect(cx0, ry, cw, rh, cv.c("darkwood", 1))
            cv.hline(cx0, cx0 + cw - 1, ry, cv.c("darkwood", 0))

    # Populate cubbies with rich rolled bolts of silk, velvet & spools!
    # Row 1 (top): crimson gold-banded silk, royal azure velvet, emerald & cream bolts
    draw_bolt_horiz(cv, 6, 11, 9, 4, "red", ribbon=True)
    draw_bolt_horiz(cv, 19, 10, 10, 3, "blue", ribbon=True)
    draw_bolt_horiz(cv, 19, 13, 10, 2, "cream")
    draw_bolt_horiz(cv, 33, 11, 9, 4, "green", ribbon=True)

    # Row 2 (mid): plum/pink brocade + draped crimson tongue, gold/orange damask, teal & navy bolts
    draw_bolt_horiz(cv, 6, 17, 9, 4, "pink", ribbon=True)
    draw_bolt_horiz(cv, 19, 17, 10, 4, "orange", ribbon=True)
    # Draped silk tongue hanging over center shelf edge!
    cv.fill_rect(23, 20, 4, 3, cv.c("red", 4))
    cv.hline(23, 26, 22, cv.c("yellow", 4))
    draw_bolt_horiz(cv, 33, 16, 9, 3, "teal")
    draw_bolt_horiz(cv, 33, 19, 9, 2, "navy")

    # Row 3 (bottom): cream linen bolts, crimson/blue stacked bolts, upright yarn spools on right
    draw_bolt_horiz(cv, 6, 23, 9, 4, "cream", ribbon=True)
    draw_bolt_horiz(cv, 19, 22, 10, 3, "red")
    draw_bolt_horiz(cv, 19, 25, 10, 2, "blue")
    # Upright wooden thread spools in bottom-right cubby (x=33..41, y=22..26)
    for sx, sramp in ((33, "red"), (36, "yellow"), (39, "teal")):
        cv.hline(sx, sx + 1, 22, cv.c("cedar", 5))
        cv.fill_rect(sx, 23, 2, 3, cv.c(sramp, 4))
        cv.hline(sx, sx + 1, 26, cv.c("cedar", 3))
    return cv


# ---------------------------------------------------------------------------
# 12. abi-ogv2-mage-robe-mannequin-pair (32x32, 2x2)
# ---------------------------------------------------------------------------

def draw_mage_robe_mannequin_pair(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(9.0, 27.0, 6.5, 2.5)
    cv.ground_shadow(22.5, 28.0, 6.5, 2.5)

    # --- Left Mannequin (cx=9): Indigo Gold-Starred Mage Robe ---
    # Turned wood tripod base & spindle (y=23..28)
    cv.box34(5, 25, 9, 2, 2, "wood", seed=4)
    cv.vline(9, 22, 25, cv.c("wood", 4))
    cv.vline(10, 22, 25, cv.c("darkwood", 1))
    # Wooden neck finial at top (x=8..10, y=3..5)
    cv.fill_rect(8, 3, 3, 3, cv.c("cedar", 5))
    cv.set_px(9, 2, cv.c("yellow", 4))

    # Flared indigo robe skirt (x=4..14, y=14..23)
    cv.fill_poly([(6, 14), (12, 14), (15, 23), (3, 23)], cv.c("navy", 3))
    cv.fill_poly([(6, 14), (9, 14), (8, 23), (4, 23)], cv.c("navy", 4))
    cv.line(3, 23, 6, 14, cv.c("navy", 0))
    cv.line(15, 23, 12, 14, cv.c("navy", 0))
    cv.hline(4, 14, 23, cv.c("yellow", 4))  # gold robe hem

    # Upper mage robe torso, wide sleeves & 3/4 top-lit arcane shoulder collar (y=6..14)
    cv.fill_rect(4, 7, 11, 7, cv.c("navy", 3))
    cv.fill_rect(5, 6, 9, 3, cv.c("blue", 4))  # lit 3/4 shoulder plane
    cv.hline(5, 13, 6, cv.c("navy", 0))
    cv.vline(3, 8, 13, cv.c("navy", 0))
    cv.vline(14, 8, 13, cv.c("navy", 0))
    # Gold arcane V-stole, belt & starry embroidery
    cv.line(6, 7, 9, 12, cv.c("yellow", 5))
    cv.line(12, 7, 9, 12, cv.c("yellow", 4))
    cv.hline(6, 12, 13, cv.c("yellow", 5))
    cv.vline(9, 14, 22, cv.c("yellow", 4))
    for sx, sy in ((6, 17), (12, 16), (5, 20), (12, 20)):
        cv.set_px(sx, sy, cv.c("yellow", 5))

    # --- Right Mannequin (cx=22): Crimson Velvet Noble Cloak with Ermine Fur ---
    cv.box34(18, 26, 9, 2, 2, "wood", seed=9)
    cv.vline(22, 23, 26, cv.c("wood", 4))
    cv.vline(23, 23, 26, cv.c("darkwood", 1))
    cv.fill_rect(21, 4, 3, 3, cv.c("cedar", 5))
    cv.set_px(22, 3, cv.c("yellow", 4))

    # Draped crimson velvet cloak & cream silk doublet center (y=8..24)
    cv.fill_poly([(18, 9), (27, 9), (29, 24), (16, 24)], cv.c("red", 3))
    cv.fill_poly([(18, 9), (22, 9), (20, 24), (17, 24)], cv.c("red", 4))
    cv.fill_rect(21, 11, 3, 12, cv.c("cream", 5))  # cream noble doublet visible at center
    cv.vline(22, 12, 21, cv.c("yellow", 4))        # gold buttons
    cv.line(16, 24, 18, 9, cv.c("maple", 0))
    cv.line(29, 24, 27, 9, cv.c("maple", 0))
    cv.hline(17, 28, 24, cv.c("yellow", 4))

    # Plush white/cream 3/4 ermine-fur shoulder capelet (x=17..28, y=7..11)
    cv.fill_ellipse(22.5, 9.0, 5.5, 2.5, cv.c("cream", 6))
    cv.hline(18, 27, 7, cv.c("cream", 1))
    cv.hline(18, 27, 11, cv.c("cream", 3))
    # V-neck opening & staggered subtle ermine fur tail flecks (no symmetrical eye look)
    cv.fill_rect(22, 7, 2, 2, cv.c("red", 2))
    for fx, fy in ((18, 9), (20, 10), (25, 8), (26, 10)):
        cv.set_px(fx, fy, cv.c("stone", 1))
    # Jeweled golden cloak clasp at throat
    cv.fill_rect(21, 9, 3, 2, cv.c("yellow", 5))
    cv.set_px(22, 9, cv.c("blue", 4))
    return cv


# ---------------------------------------------------------------------------
# 13. abi-ogv2-oak-spinning-loom-frame (48x32, 3x2)
# ---------------------------------------------------------------------------

def draw_oak_spinning_loom_frame(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(4, 23, 31, 6)
    cv.rect_shadow(34, 24, 11, 5)

    # Back legs & rear warp beam (x=5..33, y=9..26)
    for lx in (5, 31):
        cv.fill_rect(lx, 9, 3, 18, cv.c("wood", 3))
        cv.vline(lx, 9, 26, cv.c("wood", 0))
    cv.box34(5, 9, 29, 3, 2, "wood", seed=6)

    # Upper castle gantry for heddle frames (x=11..27, y=3..16)
    for ux in (11, 26):
        cv.fill_rect(ux, 4, 2, 13, cv.c("cedar", 4))
        cv.vline(ux, 4, 16, cv.c("wood", 0))
    # Lit 3/4 top gantry beam (x=10..28, y=3..6)
    cv.box34(10, 3, 19, 2, 2, "cedar", seed=18)
    # Brass pulley wheels
    cv.set_px(15, 6, cv.c("yellow", 5))
    cv.set_px(23, 6, cv.c("yellow", 5))

    # Horizontal 3/4 warp bed (x=8..30, y=11..19):
    # Upper half (y=11..15): taut white/cream warp threads
    cv.fill_rect(8, 11, 23, 5, cv.c("darkwood", 1))
    for x in range(9, 30):
        col = cv.c("white", 6) if x % 2 == 0 else cv.c("cream", 4)
        cv.vline(x, 11, 15, col)

    # Wooden beater bar / reed across center (x=7..31, y=15..16)
    cv.hline(7, 31, 15, cv.c("cedar", 6))
    cv.hline(7, 31, 16, cv.c("wood", 1))

    # Half-woven crimson & gold tapestry on front bed (y=17..20) + draping over breast beam (y=21..25)
    for y in range(17, 25):
        for x in range(9, 30):
            is_front_drape = (y >= 21)
            base_idx = 3 if is_front_drape else 4
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                col = cv.c("yellow", 4 if is_front_drape else 5)
            else:
                col = cv.c("red", base_idx)
            cv.set_px(x, y, col)
    cv.hline(9, 29, 25, cv.c("yellow", 4))  # gold fringe

    # Wooden boat shuttle with gold bobbin sitting on woven cloth
    cv.fill_rect(17, 17, 6, 2, cv.c("cedar", 5))
    cv.set_px(16, 18, cv.c("wood", 0))
    cv.set_px(23, 18, cv.c("wood", 0))
    cv.hline(19, 20, 17, cv.c("yellow", 5))

    # Front oak side rails & front posts (x=4..34, y=14..28)
    cv.box34(4, 19, 30, 2, 2, "cedar", seed=25)
    for fx in (4, 32):
        cv.fill_rect(fx, 14, 3, 14, cv.c("cedar", 4))
        cv.vline(fx, 14, 27, cv.c("wood", 0))
        cv.vline(fx + 2, 14, 27, cv.c("wood", 1))

    # Foot treadles under loom (x=15..23, y=25..28)
    for tx in (15, 18, 21):
        cv.fill_rect(tx, 25, 2, 3, cv.c("cedar", 5))
        cv.set_px(tx, 28, cv.c("wood", 0))

    # Weaver's oak bench on front-right (x=35..45, y=18..28) + yarn bobbin basket
    cv.box34(35, 18, 10, 4, 3, "cedar", seed=31, grain="wood")
    cv.fill_rect(36, 25, 2, 3, cv.c("wood", 2))
    cv.fill_rect(42, 25, 2, 3, cv.c("wood", 2))
    # Small bobbin basket behind bench (x=37..43, y=12..17)
    cv.cylinder34(40, 13, 3, 2, 4, "straw", seed=8)
    cv.set_px(39, 12, cv.c("red", 4))
    cv.set_px(41, 12, cv.c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 14. abi-ogv2-general-goods-barrel-trio (32x32, 2x2)
# ---------------------------------------------------------------------------

def draw_general_goods_barrel_trio(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(15.5, 26.0, 13.0, 4.0)

    # 1. Back-right wooden supply crate (x=14..29, top y=5..10, front y=11..21)
    cv.box34(14, 5, 15, 6, 11, "cedar", seed=11, grain="wood")
    cv.line(15, 12, 27, 20, cv.c("wood", 2))  # crate diagonal brace

    # Coiled hemp rope resting on crate top (cx=21, cy=7)
    cv.fill_ellipse(21, 7.5, 4.5, 2.3, cv.c("straw", 1))
    cv.fill_ellipse(21, 7.2, 3.8, 1.8, cv.c("straw", 4))
    cv.stroke_ellipse(21, 7.2, 2.5, 1.1, cv.c("straw", 2))
    cv.fill_ellipse(21, 7.2, 1.5, 0.8, cv.c("cedar", 3))
    cv.hline(19, 23, 6, cv.c("straw", 5))

    # 2. Back-left open burlap grain sack showing golden wheat (cx=9, y=7..22)
    cv.fill_ellipse(9.5, 16.0, 6.2, 6.5, cv.c("soil", 0))
    cv.fill_ellipse(9.5, 16.0, 5.3, 5.6, cv.c("earth", 3))
    cv.fill_ellipse(8.2, 14.8, 3.5, 4.0, cv.c("straw", 4))
    # Rolled burlap collar & golden wheat grain inside 3/4 opening (y=8..12)
    cv.fill_ellipse(9.5, 10.0, 5.0, 2.6, cv.c("straw", 2))
    cv.fill_ellipse(9.5, 9.8, 3.8, 1.8, cv.c("yellow", 4))
    for wx, wy in ((8, 9), (10, 9), (11, 10), (9, 10)):
        cv.set_px(wx, wy, cv.c("yellow", 5))
    cv.set_px(7, 10, cv.c("orange", 4))

    # 3. Front-left tied plump grain sack (cx=11, y=15..28)
    cv.fill_ellipse(11.0, 22.5, 6.5, 5.5, cv.c("soil", 0))
    cv.fill_ellipse(11.0, 22.5, 5.6, 4.6, cv.c("straw", 3))
    cv.fill_ellipse(9.5, 21.2, 3.6, 3.0, cv.c("straw", 5))
    # Tied sack ears & crimson twine knot at top (x=9..13, y=14..17)
    cv.fill_poly([(8, 15), (11, 17), (14, 15), (11, 14)], cv.c("straw", 4))
    cv.hline(9, 13, 17, cv.c("red", 4))
    cv.set_px(11, 18, cv.c("red", 3))
    # Woven sack patch
    cv.fill_rect(12, 23, 3, 3, cv.c("earth", 2))

    # 4. Front-right glazed terracotta olive-oil amphora jar (cx=23, y=13..28)
    cv.fill_ellipse(23.0, 22.0, 5.2, 6.0, cv.c("brick", 0))
    for dy in range(-5, 6):
        y = 22 + dy
        rx = int(round(4.5 * math.sqrt(max(0.15, 1.0 - (dy / 6.0) ** 2))))
        for dx in range(-rx, rx + 1):
            if abs(dx) == rx:
                cv.set_px(23 + dx, y, cv.c("brick", 0))
            elif dx < -1:
                cv.set_px(23 + dx, y, cv.c("rooftile", 5 if dy < 0 else 4))
            elif dx <= 1:
                cv.set_px(23 + dx, y, cv.c("rooftile", 4 if dy < 1 else 3))
            else:
                cv.set_px(23 + dx, y, cv.c("brick", 2))
    # Glaze specular highlight + twin side handles + corked neck
    cv.vline(21, 19, 21, cv.c("rooftile", 6))
    cv.stroke_ellipse(18.5, 18.5, 1.5, 2.0, cv.c("rooftile", 4))
    cv.stroke_ellipse(27.5, 18.5, 1.5, 2.0, cv.c("brick", 2))
    cv.fill_ellipse(23.0, 15.5, 3.0, 1.5, cv.c("rooftile", 4))
    cv.fill_rect(22, 13, 3, 2, cv.c("straw", 4))  # cork stopper
    cv.hline(22, 24, 15, cv.c("red", 3))          # red wax seal
    return cv


# ---------------------------------------------------------------------------
# 15. abi-ogv2-merchant-abacus-safe-desk (48x32, 3x2)
# ---------------------------------------------------------------------------

def draw_merchant_abacus_safe_desk(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(3, 24, 42, 6)

    # Rich walnut merchant counter desk (x=2..45, top y=7..16, front y=17..28)
    cv.box34(2, 7, 44, 10, 12, "wood", seed=27, grain="wood")
    # Polished cedar desktop inlay (x=4..43, y=8..15)
    cv.fill_rect(4, 8, 40, 7, cv.c("cedar", 4))
    cv.hline(4, 43, 8, cv.c("cedar", 5))
    cv.hline(3, 44, 16, cv.c("cedar", 6))

    # 1. Left on desk (x=6..18, y=9..14): Wooden Bead Abacus (주판)
    cv.fill_rect(6, 9, 13, 6, cv.c("darkwood", 0))
    cv.fill_rect(7, 10, 11, 4, cv.c("darkwood", 2))
    cv.hline(7, 17, 11, cv.c("yellow", 3))  # brass reckoning bar
    for ax in range(8, 17, 2):
        cv.set_px(ax, 10, cv.c("yellow", 5))
        cv.set_px(ax, 12, cv.c("orange", 4))
        cv.set_px(ax, 13, cv.c("cedar", 6))

    # 2. Center on desk (x=21..31, y=3..14): Brass Balance Coin Scale
    cv.fill_rect(25, 13, 3, 2, cv.c("yellow", 4))  # pedestal foot
    cv.vline(26, 3, 13, cv.c("yellow", 5))         # central brass column
    cv.hline(21, 31, 4, cv.c("yellow", 5))         # balance beam
    cv.set_px(26, 2, cv.c("yellow", 5))
    # Left & right suspended brass scale pans
    for px_c in (22, 30):
        cv.line(px_c, 4, px_c - 1, 9, cv.c("yellow", 2))
        cv.line(px_c, 4, px_c + 1, 9, cv.c("yellow", 2))
        cv.hline(px_c - 2, px_c + 2, 10, cv.c("yellow", 5))
        cv.hline(px_c - 1, px_c + 1, 11, cv.c("yellow", 3))
    cv.set_px(22, 9, cv.c("yellow", 5))  # gold coin in pan
    cv.set_px(30, 9, cv.c("steel", 6))   # silver weight in pan

    # 3. Right on desk (x=34..42, y=9..14): Stacked gold/silver coins & red wax seal stamp
    for sy in (13, 12, 11, 10):
        cv.hline(35, 36, sy, cv.c("yellow", 5 if sy == 10 else 4))
    for sy in (13, 12, 11):
        cv.hline(38, 39, sy, cv.c("yellow", 5 if sy == 11 else 3))
    cv.hline(36, 37, 14, cv.c("steel", 6))
    # Sealing wax & brass stamp
    cv.fill_rect(41, 11, 2, 3, cv.c("red", 4))
    cv.set_px(41, 10, cv.c("yellow", 5))

    # Front left drawers (x=5..26, y=19..26)
    for dy0 in (19, 23):
        cv.fill_rect(5, dy0, 21, 3, cv.c("wood", 3))
        cv.hline(5, 25, dy0, cv.c("darkwood", 1))
        cv.hline(13, 17, dy0 + 1, cv.c("yellow", 4))

    # Front right recessed niche housing heavy riveted iron safe (x=29..43, y=18..27)
    cv.fill_rect(29, 18, 15, 10, cv.c("kuro", 0))
    # Riveted wrought-iron strongbox inside niche (x=31..42, y=19..27)
    cv.box34(31, 19, 12, 2, 7, "steel", seed=4, grain="metal")
    for rx in (32, 41):
        for ry in (21, 26):
            cv.set_px(rx, ry, cv.c("steel", 6))
    # Brass combination dial wheel & heavy iron handle
    cv.fill_ellipse(36, 23, 1.8, 1.8, cv.c("yellow", 4))
    cv.set_px(36, 23, cv.c("yellow", 5))
    cv.vline(39, 22, 24, cv.c("steel", 6))
    return cv


# ---------------------------------------------------------------------------
# 16. abi-ogv2-bakery-stone-dome-oven (48x48, 3x3)
# ---------------------------------------------------------------------------

def draw_bakery_stone_dome_oven(ramps: dict) -> Canvas:
    cv = Canvas(3, 3, ramps)
    cv.rect_shadow(4, 41, 40, 6)

    # Brick chimney stack at top-back (x=19..27, y=1..10) with 3/4 cap
    cv.box34(19, 1, 9, 3, 7, "brick", seed=10, grain="stone")
    cv.fill_rect(21, 2, 5, 1, cv.c("kuro", 1))

    # Whitewashed plaster & stone beehive dome (cx=22.5, cy=25, rx=16.5, ry=17)
    for y in range(8, 29):
        for x in range(6, 40):
            dx = (x - 22.5) / 16.5
            dy = (y - 26.0) / 17.5
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d >= 0.86:
                    cv.set_px(x, y, cv.c("stone", 0))
                else:
                    # 3/4 top-left illumination across spherical plaster dome
                    illum = -dx * 0.6 - dy * 0.7
                    n = h2d(x, y, 73) % 19
                    # Rustic exposed red-brick patch on right slope
                    if 0.25 < dx < 0.65 and -0.55 < dy < -0.2 and n < 9:
                        cv.set_px(x, y, cv.c("brick", 4 if (x + y) % 3 != 0 else 2))
                    elif illum > 0.35:
                        cv.set_px(x, y, cv.c("white", 6 if illum > 0.58 else 5))
                    elif illum > 0.0:
                        cv.set_px(x, y, cv.c("cream", 5 if n != 0 else 4))
                    elif illum > -0.3:
                        cv.set_px(x, y, cv.c("kinari", 3))
                    else:
                        cv.set_px(x, y, cv.c("stone", 3))

    # Extended 3/4 stone hearth counter & cooling shelf (x=4..42, top y=27..34, front y=35..45)
    cv.box34(4, 27, 39, 8, 11, "stone", seed=31, grain="stone")
    cv.hline(5, 41, 34, cv.c("cream", 5))  # bright flagstone lip

    # Brick-framed arched oven mouth sitting on the hearth (x=13..31, y=16..28)
    for y in range(16, 29):
        for x in range(13, 32):
            dx = (x - 22.0) / 9.0
            dy = (y - 26.0) / 10.0
            in_arch = (y >= 22 and abs(x - 22) <= 8) or (dx * dx + dy * dy <= 1.0)
            if in_arch:
                inner = (y >= 23 and abs(x - 22) <= 6) or (
                    ((x - 22.0) / 6.5) ** 2 + ((y - 26.0) / 7.2) ** 2 <= 1.0
                )
                if inner:
                    # Glowing wood-fired oven chamber
                    if y >= 26:
                        col = cv.c("orange", 4)
                    elif y >= 23:
                        col = cv.c("yellow", 5 if abs(x - 22) <= 3 else 4)
                    else:
                        col = cv.c("red", 3 if y < 21 else 4)
                    cv.set_px(x, y, col)
                else:
                    # Radial brick arch stones
                    bidx = 5 if x < 22 and y < 23 else (3 if x > 24 else 4)
                    if (x + y) % 3 == 0:
                        bidx = max(1, bidx - 2)
                    cv.set_px(x, y, cv.c("brick", bidx))
    cv.hline(15, 29, 28, cv.c("orange", 3))  # warm glow spilling onto stone shelf

    # Two golden loaves baking inside oven mouth (x=18..21, x=23..26, y=25..27)
    for lx in (18, 23):
        cv.fill_ellipse(lx + 1.5, 26.0, 2.0, 1.3, cv.c("orange", 3))
        cv.hline(lx + 1, lx + 2, 25, cv.c("yellow", 5))

    # Cooling golden crusty loaves on white linen cloth on left & right of 3/4 stone shelf
    cv.fill_rect(6, 29, 10, 4, cv.c("white", 5))
    for lx, ly in ((8, 30), (13, 31), (33, 30)):
        cv.fill_ellipse(lx, ly, 2.8, 1.9, cv.c("orange", 1))
        cv.fill_ellipse(lx, ly - 0.3, 2.3, 1.5, cv.c("orange", 4))
        cv.hline(lx - 1, lx + 1, ly - 1, cv.c("yellow", 5))
        cv.set_px(lx, ly - 1, cv.c("cream", 6))  # flour slash

    # Firewood storage alcove in lower stone front (x=15..29, y=37..44) with stacked log ends
    cv.fill_rect(15, 37, 15, 8, cv.c("kuro", 0))
    cv.hline(15, 29, 36, cv.c("stone", 4))
    for lx, ly in ((17, 43), (21, 43), (25, 43), (28, 43), (19, 40), (23, 40), (26, 40)):
        cv.fill_ellipse(lx, ly, 1.7, 1.5, cv.c("wood", 2))
        cv.set_px(lx, ly, cv.c("cedar", 5))

    # Long wooden baker's bread peel (빵삽) leaning against right side (x=37..44, y=10..44)
    cv.line(38, 10, 41, 35, cv.c("cedar", 5))
    cv.line(39, 10, 42, 35, cv.c("wood", 1))
    # Flat wooden paddle head at bottom-right (x=39..45, y=35..44)
    cv.fill_poly([(39, 36), (44, 35), (45, 43), (40, 44)], cv.c("cedar", 5))
    cv.line(44, 35, 45, 43, cv.c("wood", 0))
    cv.line(40, 44, 45, 43, cv.c("wood", 0))
    cv.line(39, 36, 40, 44, cv.c("wood", 1))
    return cv


# ---------------------------------------------------------------------------
# 17. abi-ogv2-artisan-bread-pastry-rack (48x32, 3x2)
# ---------------------------------------------------------------------------

def draw_artisan_bread_pastry_rack(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(3, 25, 42, 5)

    # Solid darkwood backing recess between slanted tiers so no transparent slits appear
    cv.fill_rect(6, 9, 36, 14, cv.c("darkwood", 1))
    cv.vline(23, 9, 21, cv.c("wood", 2))

    # Stepped slanted pine side uprights (stepping forward from top to bottom for true 3/4 tiers)
    # Tier 1 (top): x=6..41, y=4..10
    # Tier 2 (mid): x=5..42, y=12..18
    # Tier 3 (bot): x=4..43, y=20..28
    cv.box34(6, 4, 36, 5, 2, "straw", seed=12, grain="wood")
    cv.box34(5, 12, 38, 5, 2, "straw", seed=22, grain="wood")
    cv.box34(4, 20, 40, 5, 4, "cedar", seed=32, grain="wood")

    # Pine side support cheeks connecting the 3 slanted trays
    for is_left in (True, False):
        x_top = 5 if is_left else 41
        x_bot = 3 if is_left else 43
        cv.line(x_top, 4, x_bot, 28, cv.c("wood", 0))
        cv.line(x_top + 1, 4, x_bot + 1, 28, cv.c("cedar", 5 if is_left else 3))
        cv.vline(x_bot + (1 if is_left else 0), 22, 28, cv.c("wood", 2))

    # --- Top Tier (y=2..9): Crusty round country boules + wicker basket of slanted baguettes ---
    for bx in (11, 18, 25):
        cv.fill_ellipse(bx, 6.2, 3.0, 2.1, cv.c("orange", 1))
        cv.fill_ellipse(bx, 5.8, 2.5, 1.6, cv.c("orange", 4))
        cv.hline(bx - 1, bx + 1, 5, cv.c("yellow", 5))
        cv.set_px(bx, 5, cv.c("cream", 6))
    # Baguettes angling upward on top-right (x=30..40, y=1..8)
    cv.fill_rect(30, 5, 10, 4, cv.c("straw", 2))
    for gx in (31, 34, 37):
        cv.line(gx, 7, gx + 2, 1, cv.c("orange", 4), thick=2)
        cv.line(gx, 6, gx + 2, 1, cv.c("yellow", 5))
        cv.set_px(gx + 1, 3, cv.c("cream", 6))
        cv.set_px(gx + 2, 1, cv.c("orange", 1))

    # --- Middle Tier (y=11..17): White linen liner + crimson berry tarts, blueberry pie & croissants ---
    cv.fill_rect(7, 13, 34, 3, cv.c("white", 5))
    # Berry tarts (x=10, 17, 24)
    for tx, fill_r in ((10, "red"), (17, "red"), (24, "blue")):
        cv.fill_ellipse(tx, 14.5, 2.8, 1.8, cv.c("cream", 4))
        cv.fill_ellipse(tx, 14.2, 1.9, 1.1, cv.c(fill_r, 4))
        cv.set_px(tx, 14, cv.c("cream", 6))  # pastry lattice dot
    # Golden crescent croissants on right (x=29..39)
    for cx_p in (31, 37):
        cv.stroke_ellipse(cx_p, 14.5, 2.2, 1.3, cv.c("orange", 4))
        cv.hline(cx_p - 1, cx_p + 1, 13, cv.c("yellow", 5))
        cv.set_px(cx_p, 14, cv.c("orange", 2))

    # --- Bottom Tier (y=19..24): Braided brioche loaves & iced sweet rolls ---
    for lx in (9, 16):
        cv.fill_rect(lx, 20, 5, 3, cv.c("orange", 3))
        cv.hline(lx, lx + 4, 20, cv.c("yellow", 5))
        cv.set_px(lx + 1, 21, cv.c("orange", 5))
        cv.set_px(lx + 3, 21, cv.c("orange", 5))
    # Cinnamon iced sweet rolls (x=24..40)
    for rx in (25, 29, 33, 37):
        cv.fill_ellipse(rx, 21.8, 1.8, 1.4, cv.c("cha", 4))
        cv.hline(rx - 1, rx + 1, 21, cv.c("white", 6))
        cv.set_px(rx, 22, cv.c("red", 4))  # glacé cherry
    return cv


# ---------------------------------------------------------------------------
# 18. abi-ogv2-leatherworker-saddle-bench (48x32, 3x2)
# ---------------------------------------------------------------------------

def draw_leatherworker_saddle_bench(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(3, 24, 42, 6)

    # Lower timber legs & shadowed under-bench shelf holding tanned hide rolls (y=19..28)
    cv.fill_rect(6, 21, 36, 5, cv.c("darkwood", 0))
    for lx in (4, 22, 41):
        cv.fill_rect(lx, 19, 3, 9, cv.c("wood", 2))
        cv.vline(lx, 19, 27, cv.c("wood", 0))
    cv.hline(5, 42, 25, cv.c("wood", 4))
    cv.hline(5, 42, 26, cv.c("wood", 0))
    # Rolled hides on bottom shelf
    draw_bolt_horiz(cv, 8, 22, 12, 3, "cha")
    draw_bolt_horiz(cv, 26, 22, 13, 3, "soil")

    # Heavy butcher-block oak workbench tabletop (x=2..45, top y=11..18, front apron y=19..21)
    cv.box34(2, 11, 44, 8, 3, "cedar", seed=28, grain="wood")

    # 1. Left (x=5..20, y=4..17): Stitched leather horse saddle on wooden trestle stand
    # Cream wool saddle blanket draped first (x=6..19, y=9..15)
    cv.fill_poly([(7, 9), (18, 9), (20, 15), (5, 15)], cv.c("cream", 5))
    cv.hline(6, 19, 15, cv.c("red", 3))  # woven blanket stripe
    # Far-side dark leather inner seat between pommel & cantle so no transparent gap shows
    cv.fill_rect(8, 7, 10, 3, cv.c("cha", 2))
    cv.hline(9, 16, 7, cv.c("cha", 5))
    # Rich brown leather saddle seat, high pommel (left) & cantle (right)
    cv.fill_poly([(7, 6), (10, 9), (15, 9), (18, 6), (19, 13), (6, 13)], cv.c("cha", 4))
    cv.fill_rect(7, 5, 2, 2, cv.c("cha", 6))   # high pommel highlight
    cv.fill_rect(16, 5, 3, 2, cv.c("cha", 5))  # raised cantle highlight
    cv.hline(7, 8, 5, cv.c("cha", 0))
    cv.hline(16, 18, 5, cv.c("cha", 0))
    cv.line(6, 13, 7, 6, cv.c("cha", 0))
    cv.line(19, 13, 18, 6, cv.c("cha", 0))
    # Stitched leather flap, brass buckle & steel stirrup hanging over front edge!
    cv.fill_rect(10, 10, 5, 5, cv.c("cha", 3))
    cv.set_px(12, 12, cv.c("yellow", 5))
    cv.vline(12, 14, 18, cv.c("cha", 1))
    cv.stroke_ellipse(12, 19, 1.6, 1.5, cv.c("steel", 5))

    # 2. Center (x=23..32, y=3..16): Stitched leather quiver with feathered arrows fanning out
    # Feathered arrow shafts fanning out top-right (y=3..9)
    for ax, tx in ((25, 23), (26, 26), (27, 29), (28, 31)):
        cv.line(ax, 9, tx, 3, cv.c("cedar", 5))
        # Crimson & white feather fletching with crisp dark outline pixel
        cv.set_px(tx, 2, cv.c("red", 1))
        cv.set_px(tx, 3, cv.c("red", 4))
        cv.set_px(tx + 1, 3, cv.c("white", 6))
        cv.set_px(tx + 1, 4, cv.c("coolwhite", 3))
    # Cylindrical stitched leather quiver body (x=24..29, y=8..16)
    cv.cylinder34(26, 9, 3, 1, 7, "cha", rim_ramp="yellow", seed=16)
    cv.hline(24, 29, 12, cv.c("yellow", 4))  # brass quiver band

    # 3. Right on bench (x=33..43, y=10..17): Rolled suede hide + steel half-moon knife + awl & cord spool
    draw_bolt_horiz(cv, 33, 11, 9, 3, "cha", ribbon=True)
    # Half-moon steel leather-skiving knife (x=34..38, y=15..17)
    cv.hline(34, 38, 16, cv.c("steel", 6))
    cv.hline(35, 37, 17, cv.c("steel", 3))
    cv.vline(36, 14, 15, cv.c("wood", 2))
    # Awl & waxed cord spool
    cv.fill_rect(41, 14, 2, 3, cv.c("cream", 5))
    cv.hline(41, 42, 14, cv.c("wood", 3))
    cv.line(39, 15, 41, 17, cv.c("steel", 5))
    return cv


# ---------------------------------------------------------------------------
# Metadata & Execution
# ---------------------------------------------------------------------------

SPEC = [
    (
        "abi-ogv2-smith-brick-forge-hood",
        draw_smith_brick_forge_hood,
        {
            "id": "abi-ogv2-smith-brick-forge-hood",
            "name": "시뻘건 숯불 적벽돌 대장간 용광로",
            "desc": "시뻘건 숯불과 달궈진 검신이 놓인 리벳 철제 후드 적벽돌 대장간 화덕",
            "w": 3,
            "total_h": 3,
            "h": 1,
            "up": 32,
            "kind": "wall",
            "gate_kind": "structure",
            "category": "forge",
            "category_ko": "대장간",
            "use": ["light"],
            "tags": ["대장간", "용광로", "화덕", "적벽돌", "숯불", "제련"],
        },
    ),
    (
        "abi-ogv2-leather-giant-bellows",
        draw_leather_giant_bellows,
        {
            "id": "abi-ogv2-leather-giant-bellows",
            "name": "황동 노즐 가죽 주름 대형 풀무",
            "desc": "참나무 받침대 위에 올린 황동 징 장식 가죽 주름과 무쇠 노즐 대형 풀무",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "low_furniture",
            "category": "forge",
            "category_ko": "대장간",
            "use": [],
            "tags": ["대장간", "풀무", "가죽", "황동", "송풍기", "공방"],
        },
    ),
    (
        "abi-ogv2-heavy-horn-anvil-stump",
        draw_heavy_horn_anvil_stump,
        {
            "id": "abi-ogv2-heavy-horn-anvil-stump",
            "name": "참나무 그루터기 강철 뿔모루",
            "desc": "굵은 참나무 그루터기에 단단히 고정된 강철 뿔모루와 망치 집게 세트",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "low_furniture",
            "category": "forge",
            "category_ko": "대장간",
            "use": [],
            "tags": ["대장간", "모루", "뿔모루", "그루터기", "망치", "단조"],
        },
    ),
    (
        "abi-ogv2-stone-quenching-trough",
        draw_stone_quenching_trough,
        {
            "id": "abi-ogv2-stone-quenching-trough",
            "name": "달군 검 잠긴 석조 담금질 냉각수조",
            "desc": "차가운 물 위로 하얀 수증기가 피어오르고 달군 검이 걸친 화강암 담금질 수조",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "low_furniture",
            "category": "forge",
            "category_ko": "대장간",
            "use": ["search"],
            "tags": ["대장간", "수조", "담금질", "냉각수조", "석조", "검"],
        },
    ),
    (
        "abi-ogv2-pedal-grindstone-wheel",
        draw_pedal_grindstone_wheel,
        {
            "id": "abi-ogv2-pedal-grindstone-wheel",
            "name": "발판 회전 숫돌 무기 연마기",
            "desc": "목재 삼각틀에 둥근 사암 숫돌 바퀴와 발판 페달 물받이를 갖춘 연마기",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "low_furniture",
            "category": "forge",
            "category_ko": "대장간",
            "use": [],
            "tags": ["대장간", "숫돌", "연마기", "회전숫돌", "발판", "공방"],
        },
    ),
    (
        "abi-ogv2-forged-sword-wall-rack",
        draw_forged_sword_wall_rack,
        {
            "id": "abi-ogv2-forged-sword-wall-rack",
            "name": "대검과 전투도끼 무기점 벽선반",
            "desc": "양손 대검과 은빛 세검 양날 전투도끼 전투망치를 나란히 거치한 참나무 벽선반",
            "w": 3,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "wall",
            "gate_kind": "tall_furniture",
            "category": "weapon",
            "category_ko": "무기",
            "use": ["search"],
            "tags": ["무기점", "벽선반", "대검", "전투도끼", "전투망치", "진열대"],
        },
    ),
    (
        "abi-ogv2-paladin-plate-armor-stand",
        draw_paladin_plate_armor_stand,
        {
            "id": "abi-ogv2-paladin-plate-armor-stand",
            "name": "금테 은빛 성기사 판금갑옷 거치대",
            "desc": "붉은 깃털 투구와 황금 십자 문양 은빛 흉갑을 세워 둔 성기사 판금갑옷 거치대",
            "w": 1,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "weapon",
            "category_ko": "무기",
            "use": ["search"],
            "tags": ["무기점", "판금갑옷", "성기사", "투구", "거치대", "갑주"],
        },
    ),
    (
        "abi-ogv2-crimson-shield-spear-display",
        draw_crimson_shield_spear_display,
        {
            "id": "abi-ogv2-crimson-shield-spear-display",
            "name": "문장 방패와 장창 무기고 진열대",
            "desc": "사자와 태양 십자 문장 방패 세 점 뒤로 강철 장창을 꽂아 둔 무기고 진열대",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "wall",
            "gate_kind": "tall_furniture",
            "category": "weapon",
            "category_ko": "무기",
            "use": ["search"],
            "tags": ["무기고", "방패", "장창", "문장", "진열대", "무기점"],
        },
    ),
    (
        "abi-ogv2-ingot-coal-crate-stack",
        draw_ingot_coal_crate_stack,
        {
            "id": "abi-ogv2-ingot-coal-crate-stack",
            "name": "미스릴과 구리 주괴 광석 보관함",
            "desc": "푸른빛 미스릴 주괴와 구리 금괴 석탄 덩이가 가득 담긴 보강 목재 보관함",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "container",
            "category": "forge",
            "category_ko": "대장간",
            "use": ["search"],
            "tags": ["대장간", "미스릴", "주괴", "광석", "석탄", "보관함"],
        },
    ),
    (
        "abi-ogv2-weapon-shop-glass-counter",
        draw_weapon_shop_glass_counter,
        {
            "id": "abi-ogv2-weapon-shop-glass-counter",
            "name": "벨벳 명검 진열 무기상점 매대",
            "desc": "붉은 벨벳 방석 위 보석 단검과 금장 칼집이 유리창 너머 보이는 무기점 매대",
            "w": 3,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "low_furniture",
            "category": "counter",
            "category_ko": "카운터",
            "use": ["counter"],
            "tags": ["무기점", "카운터", "진열장", "명검", "벨벳", "매대"],
        },
    ),
    (
        "abi-ogv2-tailor-silk-bolt-shelf",
        draw_tailor_silk_bolt_shelf,
        {
            "id": "abi-ogv2-tailor-silk-bolt-shelf",
            "name": "비단과 벨벳 원단 재단사 선반장",
            "desc": "진홍과 군청 비취색 비단 두루마리와 색실 실패가 칸마다 찬 재단사 선반장",
            "w": 3,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "wall",
            "gate_kind": "tall_furniture",
            "category": "shop",
            "category_ko": "상점",
            "use": ["search"],
            "tags": ["재단사", "포목점", "비단", "벨벳", "원단", "선반장"],
        },
    ),
    (
        "abi-ogv2-mage-robe-mannequin-pair",
        draw_mage_robe_mannequin_pair,
        {
            "id": "abi-ogv2-mage-robe-mannequin-pair",
            "name": "금수놓이 마법로브와 망토 마네킹",
            "desc": "별무늬 남색 마법로브와 흰 털깃 진홍 귀족 망토를 입힌 목제 마네킹 한 쌍",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "shop",
            "category_ko": "상점",
            "use": ["search"],
            "tags": ["의상실", "마네킹", "마법로브", "망토", "재단사", "상점"],
        },
    ),
    (
        "abi-ogv2-oak-spinning-loom-frame",
        draw_oak_spinning_loom_frame,
        {
            "id": "abi-ogv2-oak-spinning-loom-frame",
            "name": "금실 무늬 천 짜는 참나무 베틀",
            "desc": "팽팽한 흰 날실 위로 붉은 금실 비단과 북이 놓인 참나무 베틀과 직조 의자",
            "w": 3,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "shop",
            "category_ko": "상점",
            "use": [],
            "tags": ["베틀", "직조기", "비단", "금실", "참나무", "포목점"],
        },
    ),
    (
        "abi-ogv2-general-goods-barrel-trio",
        draw_general_goods_barrel_trio,
        {
            "id": "abi-ogv2-general-goods-barrel-trio",
            "name": "곡물 자루와 기름 단지 잡화 더미",
            "desc": "황금 밀알이 보이는 삼베 곡물 자루와 유약 발린 기름 단지 밧줄 상자 더미",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "container",
            "category": "storage",
            "category_ko": "수납",
            "use": ["search"],
            "tags": ["잡화점", "곡물자루", "기름단지", "밧줄", "수납", "화물"],
        },
    ),
    (
        "abi-ogv2-merchant-abacus-safe-desk",
        draw_merchant_abacus_safe_desk,
        {
            "id": "abi-ogv2-merchant-abacus-safe-desk",
            "name": "나무 주판과 무쇠 금고 상인 계산대",
            "desc": "나무 주판과 황동 양팔 저울 금화 더미 아래 리벳 무쇠 금고를 둔 상인 계산대",
            "w": 3,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "surfaceRow": -1,
            "kind": "floor",
            "gate_kind": "low_furniture",
            "category": "counter",
            "category_ko": "카운터",
            "use": ["counter"],
            "tags": ["상점", "계산대", "주판", "금고", "저울", "카운터"],
        },
    ),
    (
        "abi-ogv2-bakery-stone-dome-oven",
        draw_bakery_stone_dome_oven,
        {
            "id": "abi-ogv2-bakery-stone-dome-oven",
            "name": "황금빛 화덕빵 굽는 아치형 돌가마",
            "desc": "불꽃 타는 벽돌 아치 아궁이와 갓 구운 빵 나무 빵삽을 갖춘 회벽 돔 돌가마",
            "w": 3,
            "total_h": 3,
            "h": 1,
            "up": 32,
            "kind": "wall",
            "gate_kind": "structure",
            "category": "kitchen",
            "category_ko": "주방",
            "use": ["light"],
            "tags": ["빵집", "돌가마", "화덕", "화덕빵", "주방", "베이커리"],
        },
    ),
    (
        "abi-ogv2-artisan-bread-pastry-rack",
        draw_artisan_bread_pastry_rack,
        {
            "id": "abi-ogv2-artisan-bread-pastry-rack",
            "name": "바게트와 과일파이 삼단 빵 진열대",
            "desc": "둥근 시골빵과 바게트 과일 타르트 크루아상을 가득 채운 삼단 등나무 빵 진열대",
            "w": 3,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "shop",
            "category_ko": "상점",
            "use": ["search"],
            "tags": ["빵집", "바게트", "과일파이", "진열대", "타르트", "상점"],
        },
    ),
    (
        "abi-ogv2-leatherworker-saddle-bench",
        draw_leatherworker_saddle_bench,
        {
            "id": "abi-ogv2-leatherworker-saddle-bench",
            "name": "안장과 화살통 가죽공방 작업대",
            "desc": "박음질된 말 안장과 깃털 화살통 무두질 가죽 반달칼을 올린 가죽공방 작업대",
            "w": 3,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "low_furniture",
            "category": "shop",
            "category_ko": "상점",
            "use": ["search"],
            "tags": ["가죽공방", "안장", "화살통", "작업대", "가죽", "상점"],
        },
    ),
]

REQUIRED_KEYS = {
    "id", "name", "desc", "w", "total_h", "h", "up",
    "kind", "gate_kind", "category", "category_ko", "use", "tags",
}


def main() -> None:
    ramps, allowed_rgb, _ = load_ramps("fable-city.json")
    items: list[dict] = []
    reports: list[dict] = []

    for piece_id, builder, meta in SPEC:
        if (set(meta.keys()) - {"surfaceRow"}) != REQUIRED_KEYS:
            raise RuntimeError(f"Key mismatch on {piece_id}: {(set(meta.keys()) - {'surfaceRow'}) ^ REQUIRED_KEYS}")
        for tag in meta["tags"]:
            if ASCII_WORD_RE.search(tag):
                raise RuntimeError(f"ASCII tag '{tag}' in {piece_id}")
        cv = builder(ramps)
        if (cv.w, cv.h) != (meta["w"] * 16, meta["total_h"] * 16):
            raise RuntimeError(f"Size mismatch for {piece_id}: {(cv.w, cv.h)}")
        rep = save_and_verify(cv, PIECES_DIR, piece_id, allowed_rgb, min_colors=8)
        reports.append(rep)
        items.append(meta)

    # Extra uniqueness check on desc
    descs = [m["desc"] for m in items]
    if len(set(descs)) != len(descs):
        raise RuntimeError("Duplicate desc detected in W04 metadata")

    validate_worker_meta(items, 18, "atlas_biome_interior")
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"[W04 PASS] Generated & verified {len(reports)} sprites -> {PIECES_DIR}")
    for r in reports:
        print(f"  - {r['id']} ({r['width']}x{r['height']}, {r['colors']} colors, sha={r['sha']})")


if __name__ == "__main__":
    main()
