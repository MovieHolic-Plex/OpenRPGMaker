#!/usr/bin/env python3
"""Worker W03 — `atlas_biome_interior` Alchemy Atelier, Apothecary & Mage Study (18 sprites).

Generates 18 Carbon-grade 1x pixel-art sprites locked to `fable-city.json` (`pv=0`, `av=0`, `#000000=0px`)
and writes `tiledata/fantasy-ogv2-280/track1-interior/meta_w03.json`.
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
    ROOT,
    TRANSPARENT,
    Canvas,
    h2d,
    load_ramps,
    save_and_verify,
    validate_worker_meta,
)

OUT_TRACK = ROOT / "tiledata" / "fantasy-ogv2-280" / "track1-interior"
PIECES_DIR = OUT_TRACK / "pieces"
META_PATH = OUT_TRACK / "meta_w03.json"


# ---------------------------------------------------------------------------
# Reusable miniature pixel-art micro-primitives
# ---------------------------------------------------------------------------

def draw_phial(
    cv: Canvas,
    x: int,
    y_bot: int,
    w: int,
    h: int,
    liq_ramp: str,
    *,
    bulb: bool = False,
) -> None:
    """Draws a crisp glowing potion phial / bottle with cork stopper & glass glint."""
    neck_y = y_bot - h + 1
    body_top = neck_y + 2
    # Cork + glass rim
    cx = x + w // 2
    cv.hline(cx - 1, cx + (0 if w % 2 == 1 else 1), neck_y - 1, cv.c("cedar", 4))
    cv.hline(cx - 1, cx + (0 if w % 2 == 1 else 1), neck_y, cv.c("glass", 5))
    # Bottle body
    for py in range(body_top, y_bot + 1):
        expand = 1 if (bulb and py >= body_top + (y_bot - body_top) // 2) else 0
        lx = x - expand
        rx = x + w - 1 + expand
        for px in range(lx, rx + 1):
            if px == lx or px == rx or py == y_bot:
                cv.set_px(px, py, cv.c("glass", 0))
            elif py == body_top:
                cv.set_px(px, py, cv.c("glass", 4))
            else:
                # Liquid level starts 1px below shoulder
                if py == body_top + 1:
                    cv.set_px(px, py, cv.c(liq_ramp, 5))
                elif px == lx + 1:
                    cv.set_px(px, py, cv.c(liq_ramp, 5))
                elif px == rx - 1:
                    cv.set_px(px, py, cv.c(liq_ramp, 2))
                else:
                    cv.set_px(px, py, cv.c(liq_ramp, 4))
    # Specular glass highlight
    if y_bot - body_top >= 2:
        cv.set_px(x + (0 if bulb else 1), body_top + 1, cv.c("white", 6))


def draw_bench_frame(
    cv: Canvas,
    x0: int,
    y_top: int,
    w: int,
    top_h: int,
    apron_h: int,
    leg_bot: int,
    wood_ramp: str = "wood",
    dark_ramp: str = "darkwood",
    *,
    shelf_y: int | None = None,
    drawers: int = 2,
) -> None:
    """Draws a 3/4 sturdy workshop bench with lit plank top, drawers, legs, and optional lower shelf."""
    # Under-bench recess shadow
    cv.fill_rect(x0 + 3, y_top + top_h + apron_h, w - 6, leg_bot - (y_top + top_h + apron_h) - 1, cv.c(dark_ramp, 0))
    if shelf_y is not None:
        # Lower stretcher shelf with 3/4 depth
        cv.box34(x0 + 3, shelf_y, w - 6, 3, 2, dark_ramp, seed=41, grain="wood")
    # Four legs (front pair + rear inner pair)
    leg_top = y_top + top_h + apron_h - 1
    for lx in (x0 + 1, x0 + w - 4):
        cv.fill_rect(lx, leg_top, 3, leg_bot - leg_top + 1, cv.c(wood_ramp, 0))
        cv.vline(lx + 1, leg_top, leg_bot - 1, cv.c(wood_ramp, 4))
        cv.vline(lx + 2, leg_top, leg_bot - 1, cv.c(wood_ramp, 2))
        cv.hline(lx, lx + 2, leg_bot, cv.c(dark_ramp, 0))
    # Rear inner legs
    for rlx in (x0 + 6, x0 + w - 8):
        cv.vline(rlx, leg_top, leg_bot - 2, cv.c(dark_ramp, 1))
        cv.vline(rlx + 1, leg_top, leg_bot - 2, cv.c(dark_ramp, 2))
    # Tabletop + front apron
    cv.box34(x0, y_top, w, top_h, apron_h, wood_ramp, seed=19, grain="wood")
    # Plank seams on top plane
    for py in range(y_top + 3, y_top + top_h - 1, 3):
        cv.hline(x0 + 1, x0 + w - 2, py, cv.c(wood_ramp, 3))
    # Drawers along apron
    if drawers > 0 and apron_h >= 4:
        dy = y_top + top_h + 1
        dh = apron_h - 2
        usable = w - 8
        dw = usable // drawers - 2
        for i in range(drawers):
            dx = x0 + 4 + i * (dw + 2)
            cv.fill_rect(dx, dy, dw, dh, cv.c(dark_ramp, 1))
            cv.fill_rect(dx + 1, dy + 1, dw - 2, max(1, dh - 2), cv.c(wood_ramp, 3))
            # Brass pull
            px = dx + dw // 2
            py = dy + dh // 2
            cv.hline(px - 1, px + 1, py, cv.c("yellow", 4))
            cv.set_px(px, py, cv.c("yellow", 5))


# ---------------------------------------------------------------------------
# 1. abi-ogv2-copper-alembic-distiller (48x32)
# ---------------------------------------------------------------------------

def build_copper_alembic_distiller(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)  # 48x32
    cv.rect_shadow(3, 27, 42, 4)
    draw_bench_frame(cv, 2, 14, 44, 6, 5, 29, "wood", "darkwood", shelf_y=25, drawers=2)

    # Spare bottles on lower shelf
    draw_phial(cv, 10, 26, 4, 4, "teal")
    draw_phial(cv, 16, 26, 3, 4, "red")
    cv.cylinder34(34, 23, 3, 1, 3, "stone", seed=5)

    # Left: Stone & iron brazier burner + spirit flame + hammered copper alembic retort
    # Brazier stand (x=6..17, y=13..17)
    cv.fill_ellipse(11.5, 16.5, 5.5, 2.0, cv.c("kuro", 0))
    cv.fill_ellipse(11.5, 16.0, 4.5, 1.5, cv.c("steel", 2))
    # Spirit flame under retort
    cv.fill_ellipse(11.5, 14.5, 3.0, 1.5, cv.c("teal", 3))
    cv.flame(11, 16, 4, "orange", "yellow")
    cv.set_px(10, 14, cv.c("teal", 5))
    cv.set_px(13, 14, cv.c("teal", 4))
    # Iron tripod legs around burner
    for lx in (7, 11, 16):
        cv.vline(lx, 12, 17, cv.c("kuro", 1))

    # Bulbous hammered copper alembic belly (cx=11.5, cy=9.5, rx=5.5, ry=4.5)
    for y in range(5, 14):
        for x in range(5, 18):
            d2 = ((x - 11.5) / 5.6) ** 2 + ((y - 9.5) / 4.3) ** 2
            if d2 <= 1.0:
                if d2 > 0.74:
                    col = cv.c("cha", 0)
                else:
                    u = (x - 11.5) / 5.6 + (y - 9.5) / 8.0
                    if u < -0.45:
                        col = cv.c("yellow", 5)
                    elif u < -0.1:
                        col = cv.c("orange", 5)
                    elif u < 0.28:
                        col = cv.c("orange", 4)
                    elif u < 0.6:
                        col = cv.c("orange", 3)
                    else:
                        col = cv.c("cha", 2)
                    # Hammered dimple texture
                    if (x + y) % 3 == 0 and -0.35 < u < 0.45:
                        col = cv.c("orange", 3 if u < 0.1 else 2)
                cv.set_px(x, y, col)
    # Riveted copper collar & dome cap (chapitel)
    cv.hline(8, 15, 6, cv.c("cha", 1))
    for rx in (9, 11, 13, 15):
        cv.set_px(rx, 6, cv.c("yellow", 5))
    cv.fill_ellipse(11.5, 4.2, 4.0, 2.2, cv.c("cha", 0))
    cv.fill_ellipse(11.5, 4.2, 3.0, 1.5, cv.c("orange", 4))
    cv.set_px(10, 3, cv.c("yellow", 5))

    # Continuous arching copper swan-neck vapor pipe from (13, 3) -> (26, 5)
    for px in range(13, 27):
        t = (px - 13) / 13.0
        py = int(round(3.5 - 1.8 * math.sin(math.pi * t) + 1.5 * t))
        cv.set_px(px, py - 1, cv.c("cha", 0))
        cv.set_px(px, py, cv.c("yellow", 5 if px < 19 else 4))
        cv.set_px(px, py + 1, cv.c("orange", 3))
        cv.set_px(px, py + 2, cv.c("cha", 0))

    # Center: Wooden/brass condenser stand + glass cooling column with spiral copper coil
    # Darkwood stand base & post
    cv.fill_ellipse(27.5, 16.5, 5.0, 2.0, cv.c("darkwood", 0))
    cv.fill_ellipse(27.5, 16.0, 4.0, 1.4, cv.c("darkwood", 4))
    cv.vline(23, 7, 16, cv.c("darkwood", 1))
    cv.hline(23, 25, 10, cv.c("yellow", 3))
    # Glass condenser jacket (x=24..31, y=5..15)
    for y in range(5, 16):
        for x in range(24, 32):
            if x in (24, 31) or y in (5, 15):
                cv.set_px(x, y, cv.c("glass", 1 if y == 5 else 0))
            else:
                cv.set_px(x, y, cv.c("glass", 3 if x <= 26 else 2))
    # Top 3/4 rim of glass column
    cv.hline(25, 30, 5, cv.c("glass", 6))
    # Helical gleaming copper condenser coil inside glass (3 turns)
    for cy_turn in (7, 10, 13):
        cv.line(25, cy_turn, 30, cy_turn + 1, cv.c("orange", 4))
        cv.set_px(26, cy_turn, cv.c("yellow", 5))
        cv.set_px(27, cy_turn, cv.c("orange", 5))
        cv.set_px(29, cy_turn + 1, cv.c("cha", 2))
    # Glass vertical reflection glint
    cv.vline(25, 6, 14, cv.c("glass", 6))

    # Outlet drip spout from condenser (31, 14) -> receiver neck (38, 10)
    cv.line(31, 13, 37, 11, cv.c("cha", 0))
    cv.line(31, 12, 37, 10, cv.c("orange", 4))

    # Right: Glowing cyan receiver flask on brass ring stand (x=34..43, y=9..17)
    cv.fill_ellipse(38.5, 16.8, 4.5, 1.6, cv.c("yellow", 1))
    # Round-bottom glass flask with luminous cyan/teal distillate
    cv.hline(37, 40, 9, cv.c("glass", 5))
    cv.hline(37, 40, 10, cv.c("glass", 2))
    for y in range(11, 17):
        for x in range(34, 44):
            d2 = ((x - 38.5) / 4.4) ** 2 + ((y - 13.8) / 3.1) ** 2
            if d2 <= 1.0:
                if d2 > 0.72:
                    cv.set_px(x, y, cv.c("glass", 0))
                elif y <= 12:
                    cv.set_px(x, y, cv.c("glass", 4 if x < 39 else 2))
                else:
                    # Luminous cyan liquid
                    if y == 13:
                        cv.set_px(x, y, cv.c("teal", 5))
                    elif x <= 37:
                        cv.set_px(x, y, cv.c("teal", 5))
                    elif x <= 40:
                        cv.set_px(x, y, cv.c("teal", 4))
                    else:
                        cv.set_px(x, y, cv.c("teal", 2))
    cv.set_px(36, 12, cv.c("white", 6))
    cv.set_px(38, 12, cv.c("teal", 5))  # falling cyan drop!

    # Small amber & ruby reagent vials at front-left of bench
    draw_phial(cv, 18, 18, 3, 5, "red")
    cv.fill_rect(42, 15, 2, 3, cv.c("cream", 5))  # small corked stopper note/wax
    return cv


# ---------------------------------------------------------------------------
# 2. abi-ogv2-bubbling-ruby-cauldron (32x32)
# ---------------------------------------------------------------------------

def build_bubbling_ruby_cauldron(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)  # 32x32
    cv.ground_shadow(15.5, 27.5, 13.0, 3.2)

    # Carved circular stone fire-ring base (y=22..29)
    for y in range(21, 30):
        for x in range(3, 29):
            d_top = ((x - 15.5) / 12.2) ** 2 + ((y - 24.5) / 4.2) ** 2
            if d_top <= 1.0:
                if d_top > 0.78:
                    cv.set_px(x, y, cv.c("stone", 0))
                elif y >= 27:
                    stone_sep = (x % 5 == 0)
                    cv.set_px(x, y, cv.c("stone", 1 if stone_sep else (3 if x < 16 else 2)))
                else:
                    cv.set_px(x, y, cv.c("stone", 4 if x < 16 else 3))

    # Glowing charcoal & ember bed inside stone ring (y=22..26)
    cv.fill_ellipse(15.5, 24.2, 8.8, 2.5, cv.c("red", 1))
    cv.fill_ellipse(15.5, 24.2, 7.2, 2.0, cv.c("red", 3))
    cv.fill_ellipse(15.0, 24.0, 5.2, 1.4, cv.c("orange", 4))
    for ex, ey, rmp, idx in (
        (11, 24, "yellow", 5), (14, 25, "yellow", 5), (17, 24, "yellow", 4),
        (19, 25, "orange", 5), (13, 23, "orange", 5), (21, 24, "red", 4),
    ):
        cv.set_px(ex, ey, cv.c(rmp, idx))

    # Three cast-iron lion-claw cauldron feet
    for fx, fy in ((8, 24), (15, 26), (22, 24)):
        cv.fill_rect(fx, fy - 2, 3, 4, cv.c("kuro", 0))
        cv.vline(fx + 1, fy - 2, fy + 1, cv.c("steel", 2))
        cv.set_px(fx + 1, fy + 1, cv.c("orange", 3))  # warm under-glow reflection!

    # Belly cast-iron cauldron body (cx=15.5, cy=16.5, rx=11.5, ry=8.2)
    for y in range(9, 25):
        for x in range(4, 28):
            d2 = ((x - 15.5) / 11.4) ** 2 + ((y - 16.5) / 7.8) ** 2
            if d2 <= 1.0:
                if d2 > 0.80:
                    col = cv.c("kuro", 0)
                else:
                    u = (x - 15.5) / 11.4
                    v = (y - 16.5) / 7.8
                    if v > 0.55:
                        # Warm ember bounce light on lower belly!
                        col = cv.c("aka", 2) if abs(u) < 0.5 else cv.c("kuro", 1)
                    elif u < -0.55:
                        col = cv.c("steel", 2)
                    elif u < -0.15:
                        col = cv.c("steel", 4 if v < 0.1 else 3)
                    elif u < 0.25:
                        col = cv.c("kuro", 3)
                    elif u < 0.65:
                        col = cv.c("kuro", 2)
                    else:
                        col = cv.c("kuro", 1)
                cv.set_px(x, y, col)
    # Cast-iron specular sheen + decorative belly band
    for x in range(6, 26):
        by = 17 + int(round(1.4 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 10.5) ** 2))))
        if 0 <= by < 32:
            cv.set_px(x, by, cv.c("kuro", 0))
            cv.set_px(x, by - 1, cv.c("steel", 3 if x < 16 else 1))
    cv.set_px(9, 14, cv.c("steel", 5))
    cv.set_px(10, 14, cv.c("steel", 5))
    cv.set_px(9, 15, cv.c("steel", 4))

    # Wrought-iron side ring handles
    for hx, side in ((3, -1), (27, 1)):
        cv.fill_rect(hx, 13, 2, 5, cv.c("kuro", 0))
        cv.vline(hx + (0 if side < 0 else 1), 14, 16, cv.c("steel", 4))

    # Wide 3/4 rolled iron cauldron mouth rim (cx=15.5, cy=9.8, rx=10.5, ry=4.4)
    cv.fill_ellipse(15.5, 9.8, 10.6, 4.5, cv.c("kuro", 0))
    cv.fill_ellipse(15.5, 9.8, 9.6, 3.6, cv.c("steel", 3))
    cv.fill_ellipse(15.0, 9.5, 9.0, 3.2, cv.c("steel", 4))
    cv.fill_ellipse(15.5, 10.0, 8.4, 2.9, cv.c("kuro", 0))

    # Swirling ruby potion inside mouth (cx=15.5, cy=10.2, rx=7.8, ry=2.5)
    cv.fill_ellipse(15.5, 10.2, 7.7, 2.4, cv.c("red", 2))
    cv.fill_ellipse(15.2, 10.1, 6.5, 1.9, cv.c("red", 4))
    # Swirl spiral highlights
    for sx, sy, rmp, idx in (
        (11, 10, "red", 5), (12, 9, "pink", 4), (13, 9, "pink", 5),
        (14, 10, "red", 5), (15, 11, "red", 5), (17, 11, "pink", 4),
        (18, 10, "red", 3), (19, 9, "red", 4),
    ):
        cv.set_px(sx, sy, cv.c(rmp, idx))

    # Carved wooden ladle resting diagonally out of the ruby brew (handle -> upper right)
    cv.line(17, 10, 26, 2, cv.c("darkwood", 0), thick=2)
    cv.line(17, 10, 26, 2, cv.c("cedar", 4))
    cv.set_px(26, 2, cv.c("cedar", 6))
    cv.set_px(25, 3, cv.c("cedar", 5))
    # Potion drip on ladle rim
    cv.fill_ellipse(17.5, 10.2, 2.0, 1.2, cv.c("red", 4))

    # Plump rising ruby potion bubbles & magical vapor motes above cauldron
    bubbles = [
        (11, 8, 1.8), (15, 7, 2.1), (19, 9, 1.5), (13, 5, 1.3),
    ]
    for bx, by, br in bubbles:
        cv.fill_ellipse(bx, by, br, br, cv.c("red", 1))
        cv.fill_ellipse(bx, by, max(0.8, br - 0.6), max(0.8, br - 0.6), cv.c("red", 4))
        cv.set_px(int(bx - 0.4), int(by - 0.4), cv.c("pink", 5))
    # Tiny glowing ruby sparks
    cv.set_px(10, 4, cv.c("pink", 5))
    cv.set_px(16, 3, cv.c("pink", 4))
    cv.set_px(14, 2, cv.c("red", 4))
    return cv


# ---------------------------------------------------------------------------
# 3. abi-ogv2-apothecary-herb-drawer-wall (48x32)
# ---------------------------------------------------------------------------

def build_apothecary_herb_drawer_wall(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)  # 48x32
    cv.rect_shadow(2, 28, 44, 3)

    # Tall darkwood & cedar apothecary wall cabinet:
    # Stepped back gallery cornice (x=2..45, y=1..13) + wider lower 24-drawer chest (x=2..45, y=12..29)
    # Upper cornice 3/4 top plane (y=1..4) & recessed porcelain jar gallery (y=5..12)
    cv.box34(3, 1, 42, 3, 9, "darkwood", seed=13, grain="wood")
    # Dark interior recess behind jars
    cv.fill_rect(5, 4, 38, 8, cv.c("darkwood", 0))
    cv.hline(5, 42, 4, cv.c("darkwood", 1))
    # Vertical gallery dividers (3 bays of 2 porcelain jars each = 6 jars)
    for vx in (17, 30):
        cv.vline(vx, 4, 11, cv.c("darkwood", 3))
        cv.vline(vx + 1, 4, 11, cv.c("darkwood", 1))

    # 6 Blue-and-white porcelain apothecary药 jars sitting in gallery (y=5..11)
    jar_xs = [7, 12, 20, 25, 33, 38]
    for idx, jx in enumerate(jar_xs):
        # Jar body (4x6)
        cv.fill_rect(jx, 6, 4, 6, cv.c("white", 0))
        cv.fill_rect(jx + 1, 6, 2, 5, cv.c("white", 6))
        cv.vline(jx + 3, 7, 10, cv.c("white", 3))
        cv.vline(jx, 7, 10, cv.c("coolwhite", 2))
        # Cobalt blue porcelain floral band & shoulder
        cv.hline(jx + 1, jx + 2, 7, cv.c("blue", 3))
        cv.set_px(jx + 1, 9, cv.c("blue", 4))
        cv.set_px(jx + 2, 9, cv.c("blue", 2))
        cv.set_px(jx + 1, 10, cv.c("blue", 3))
        # Red cloth / cork lid knob
        lid_ramp = "red" if idx % 2 == 0 else "blue"
        cv.hline(jx + 1, jx + 2, 5, cv.c(lid_ramp, 4))
        cv.set_px(jx + 1, 6, cv.c("white", 6))

    # Protruding 3/4 waist counter ledge (y=11..14) + lower chest body (y=14..29)
    cv.box34(2, 11, 44, 3, 16, "darkwood", seed=29, grain="wood")
    # Small herb bundle & brass weight on counter ledge left/right
    cv.hline(5, 8, 12, cv.c("foliage", 4))
    cv.set_px(42, 12, cv.c("yellow", 5))

    # 24 Herb drawers! (6 columns x 4 rows inside x=4..43, y=15..27)
    # Each drawer cell: width=6, height=3, 1px darkwood stiles/rails
    # 6*6 + 5*1 = 41px -> x=4..44 (let's make outer frame x=2..45: inner x=4..44 is 41px!)
    cv.fill_rect(3, 14, 42, 14, cv.c("darkwood", 0))
    for r in range(4):
        dy = 15 + r * 3
        for c_idx in range(6):
            dx = 4 + c_idx * 7 if c_idx < 5 else 39  # 4,11,18,25,32,39 (each width 5 or 6)
            dw = 6 if c_idx < 5 else 5
            # Warm cedar drawer face
            shade = 4 if (r < 2 and c_idx < 4) else 3
            cv.fill_rect(dx, dy, dw, 2, cv.c("cedar", shade))
            cv.hline(dx, dx + dw - 1, dy, cv.c("cedar", shade + 1))
            # Tiny cream herb label speck on top-left & gleaming brass pull in center
            cv.set_px(dx + 1, dy, cv.c("cream", 6))
            pull_x = dx + dw // 2
            cv.set_px(pull_x, dy + 1, cv.c("yellow", 5))
            if dw >= 6:
                cv.set_px(pull_x + 1, dy + 1, cv.c("orange", 3))

    # Molded darkwood plinth & bracket feet (y=28..29) grounded on shadow
    cv.hline(2, 45, 28, cv.c("darkwood", 2))
    cv.hline(2, 45, 29, cv.c("darkwood", 0))
    cv.fill_rect(8, 29, 12, 1, cv.c("pavement", 0))
    cv.fill_rect(28, 29, 12, 1, cv.c("pavement", 0))
    return cv


# ---------------------------------------------------------------------------
# 4. abi-ogv2-glowing-elixir-display-case (48x32)
# ---------------------------------------------------------------------------

def build_glowing_elixir_display_case(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)  # 48x32
    cv.rect_shadow(2, 28, 44, 3)

    # Rich mahogany ("cha" + "aka" + "darkwood") 3-bay glass-fronted display cabinet
    cv.box34(2, 2, 44, 5, 23, "cha", seed=23, grain="wood")
    # Brass corner finials on 3/4 cornice
    for fx in (3, 23, 44):
        cv.set_px(fx, 1, cv.c("yellow", 5))
        cv.set_px(fx, 2, cv.c("orange", 4))

    # Three glazed cabinet bays: (4..16), (18..29), (31..43), y=8..26
    bays = [(4, 13), (18, 12), (31, 13)]
    for b_idx, (bx, bw) in enumerate(bays):
        # Dark glass interior
        cv.fill_rect(bx, 8, bw, 18, cv.c("glass", 0))
        cv.fill_rect(bx + 1, 9, bw - 2, 16, cv.c("glass", 1))
        # Interior shelf at y=17 (2px 3/4 shelf lip)
        cv.hline(bx + 1, bx + bw - 2, 16, cv.c("cha", 4))
        cv.hline(bx + 1, bx + bw - 2, 17, cv.c("darkwood", 1))
        cv.hline(bx + 1, bx + bw - 2, 25, cv.c("cha", 3))

    # Populate luminous elixir phials across upper (y_bot=15) & lower (y_bot=24) shelves!
    # Bay 0: Crimson & Golden elixirs
    draw_phial(cv, 6, 15, 3, 6, "red", bulb=True)
    draw_phial(cv, 12, 15, 3, 5, "yellow")
    draw_phial(cv, 6, 24, 3, 5, "orange")
    draw_phial(cv, 11, 24, 4, 6, "red", bulb=True)
    # Bay 1: Emerald & Cyan mana elixirs
    draw_phial(cv, 20, 15, 4, 6, "teal", bulb=True)
    draw_phial(cv, 25, 15, 3, 5, "green")
    draw_phial(cv, 20, 24, 3, 6, "blue")
    draw_phial(cv, 25, 24, 3, 5, "teal", bulb=True)
    # Bay 2: Sapphire, Golden & Violet-pink elixirs
    draw_phial(cv, 33, 15, 3, 5, "blue", bulb=True)
    draw_phial(cv, 38, 15, 4, 6, "yellow", bulb=True)
    draw_phial(cv, 33, 24, 4, 6, "green", bulb=True)
    draw_phial(cv, 39, 24, 3, 5, "pink")

    # Crisp diagonal glass pane reflections + brass door latches OVER interior
    for b_idx, (bx, bw) in enumerate(bays):
        # Outer inner mullion border
        cv.hline(bx, bx + bw - 1, 8, cv.c("darkwood", 0))
        cv.hline(bx, bx + bw - 1, 25, cv.c("darkwood", 0))
        # Diagonal glass reflection streaks
        cv.line(bx + 1, 11, bx + 4, 8, cv.c("glass", 5))
        cv.set_px(bx + 2, 10, cv.c("glass", 6))
        cv.line(bx + bw - 5, 23, bx + bw - 2, 20, cv.c("glass", 5))
        # Brass door knob on stile
        kx = bx + bw - 1 if b_idx < 2 else bx
        cv.set_px(kx, 17, cv.c("yellow", 5))
        cv.set_px(kx, 18, cv.c("orange", 3))

    # Molded mahogany base & carved feet
    cv.hline(2, 45, 27, cv.c("cha", 2))
    cv.hline(2, 45, 28, cv.c("darkwood", 0))
    for fx in (3, 42):
        cv.fill_rect(fx, 28, 3, 2, cv.c("darkwood", 0))
        cv.set_px(fx + 1, 28, cv.c("cha", 3))
    return cv


# ---------------------------------------------------------------------------
# 5. abi-ogv2-alchemist-mortar-scale-bench (48x32)
# ---------------------------------------------------------------------------

def build_alchemist_mortar_scale_bench(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)  # 48x32
    cv.rect_shadow(3, 27, 42, 4)
    draw_bench_frame(cv, 2, 12, 44, 7, 5, 29, "wood", "darkwood", shelf_y=25, drawers=3)

    # Lower shelf: woven herb basket & stoneware oil jug
    cv.box34(8, 23, 8, 2, 3, "straw", seed=3, grain="wood")
    cv.cylinder34(35, 22, 3, 1, 4, "cream", rim_ramp="cha", seed=9)

    # Left on tabletop: Parchment sheet with crushed glowing crystal powder + Green Jade Mortar & Pestle
    # Parchment square (x=13..19, y=14..17)
    cv.fill_poly([(13, 15), (18, 14), (19, 17), (14, 18)], cv.c("cream", 5))
    # Crushed luminous cyan/sapphire crystal powder mound
    cv.set_px(15, 16, cv.c("teal", 4))
    cv.set_px(16, 15, cv.c("teal", 5))
    cv.set_px(16, 16, cv.c("blue", 4))
    cv.set_px(17, 16, cv.c("white", 6))

    # Carved Green Jade Mortar (cx=8.5, y=10..16) + Jade Pestle
    cv.fill_ellipse(8.5, 15.5, 4.2, 1.8, cv.c("green", 0))
    for y in range(11, 16):
        for x in range(5, 13):
            d2 = ((x - 8.5) / 4.0) ** 2 + ((y - 12.8) / 3.0) ** 2
            if d2 <= 1.0:
                if x in (5, 12) or y == 15:
                    cv.set_px(x, y, cv.c("green", 0))
                else:
                    cv.set_px(x, y, cv.c("green", 4 if x <= 8 else 2))
    # Mortar 3/4 rim + crushed crystal inside
    cv.fill_ellipse(8.5, 11.2, 3.8, 1.6, cv.c("green", 0))
    cv.fill_ellipse(8.5, 11.2, 3.0, 1.1, cv.c("green", 5))
    cv.fill_ellipse(8.5, 11.3, 2.0, 0.8, cv.c("teal", 4))
    cv.set_px(8, 11, cv.c("white", 6))
    # Angled jade pestle sticking out to top-right
    cv.line(9, 11, 12, 7, cv.c("green", 0), thick=2)
    cv.line(9, 11, 12, 7, cv.c("green", 5))
    cv.set_px(12, 7, cv.c("white", 6))

    # Center: Ornate Two-Pan Brass Balance Scale (cx=24, y=3..16)
    # Stepped brass base
    cv.fill_ellipse(24, 15.5, 4.0, 1.5, cv.c("yellow", 0))
    cv.fill_ellipse(24, 15.0, 3.0, 1.1, cv.c("yellow", 4))
    # Brass central pillar
    cv.vline(24, 3, 15, cv.c("yellow", 4))
    cv.vline(25, 4, 15, cv.c("orange", 2))
    cv.set_px(24, 3, cv.c("yellow", 5))
    # Horizontal balance beam (x=18..30, y=5) slightly tilted!
    cv.line(18, 6, 30, 5, cv.c("yellow", 0))
    cv.line(18, 5, 30, 4, cv.c("yellow", 5))
    # Left pan (x=16..20, y=12) + chain strings
    cv.line(18, 6, 16, 11, cv.c("yellow", 2))
    cv.line(18, 6, 20, 11, cv.c("yellow", 2))
    cv.fill_ellipse(18, 12, 2.8, 1.2, cv.c("yellow", 0))
    cv.fill_ellipse(18, 11.6, 2.2, 0.9, cv.c("yellow", 5))
    cv.set_px(18, 11, cv.c("red", 4))  # ruby crystal being weighed!
    # Right pan (x=28..32, y=11) + brass weights
    cv.line(30, 5, 28, 10, cv.c("yellow", 2))
    cv.line(30, 5, 32, 10, cv.c("yellow", 2))
    cv.fill_ellipse(30, 11, 2.8, 1.2, cv.c("yellow", 0))
    cv.fill_ellipse(30, 10.6, 2.2, 0.9, cv.c("yellow", 5))
    cv.set_px(30, 10, cv.c("yellow", 4))

    # Right: Wooden Test-Tube Rack with 4 Glowing Glass Test Tubes (x=34..44, y=7..16)
    # Rack end posts + upper/lower rails
    cv.fill_rect(34, 10, 10, 6, cv.c("darkwood", 0))
    cv.hline(34, 43, 11, cv.c("cedar", 4))
    cv.hline(34, 43, 15, cv.c("cedar", 3))
    cv.fill_rect(35, 12, 8, 3, cv.c("wood", 2))
    tube_specs = [(35, "red"), (37, "teal"), (39, "yellow"), (41, "blue")]
    for tx, trmp in tube_specs:
        cv.vline(tx, 7, 14, cv.c(trmp, 4))
        cv.vline(tx + 1, 7, 14, cv.c(trmp, 2))
        cv.hline(tx, tx + 1, 7, cv.c("glass", 6))
        cv.set_px(tx, 9, cv.c(trmp, 5))
    return cv


# ---------------------------------------------------------------------------
# 6. abi-ogv2-herb-drying-ceiling-rack (48x32) — kind="hang", NO ground shadow!
# ---------------------------------------------------------------------------

def build_herb_drying_ceiling_rack(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)  # 48x32 — ceiling/wall-hung, NO ground shadow!

    # Two wrought-iron ceiling chains & ring brackets (x=10, x=37, y=0..6)
    for cx in (10, 37):
        cv.fill_rect(cx - 1, 0, 4, 2, cv.c("kuro", 0))
        cv.hline(cx, cx + 1, 0, cv.c("steel", 4))
        for cy in range(2, 7):
            cv.set_px(cx, cy, cv.c("kuro", 0))
            cv.set_px(cx + 1, cy, cv.c("steel", 4 if cy % 2 == 0 else 2))
        # Brass mounting ring on beam
        cv.fill_rect(cx - 1, 6, 4, 2, cv.c("yellow", 3))
        cv.set_px(cx, 6, cv.c("yellow", 5))

    # Suspended 3/4 rectangular cedar drying beam (x=3..44, y=6..12)
    cv.box34(3, 6, 42, 3, 4, "cedar", seed=31, grain="wood")
    # Iron end caps with rivets
    for ex in (3, 43):
        cv.fill_rect(ex, 6, 2, 7, cv.c("kuro", 1))
        cv.set_px(ex, 8, cv.c("steel", 5))
        cv.set_px(ex, 10, cv.c("steel", 4))

    # 5 Hanging botanical bundles tied upside-down with straw twine from iron S-hooks:
    # Helper for hook + twine tie
    def hook_tie(hx: int) -> None:
        cv.set_px(hx, 11, cv.c("kuro", 0))
        cv.set_px(hx, 12, cv.c("steel", 5))
        cv.hline(hx - 1, hx + 1, 13, cv.c("straw", 4))
        cv.set_px(hx, 13, cv.c("straw", 5))

    # Bundle 1 (x=5..11): Purple-pink Lavender cluster
    hook_tie(8)
    for sx, sy0, sy1 in ((7, 14, 20), (8, 14, 22), (9, 14, 20)):
        cv.vline(sx, sy0, sy1, cv.c("foliage", 2))
    lav_pts = [
        (6, 19, 25), (7, 18, 27), (8, 19, 29), (9, 18, 27), (10, 19, 24),
    ]
    for lx, y0, y1 in lav_pts:
        for ly in range(y0, y1 + 1):
            if lx in (6, 10) or ly == y1:
                cv.set_px(lx, ly, cv.c("pink", 0))
            elif (lx + ly) % 2 == 0:
                cv.set_px(lx, ly, cv.c("pink", 4 if lx <= 8 else 3))
            else:
                cv.set_px(lx, ly, cv.c("navy", 4 if lx <= 8 else 2))
    cv.set_px(7, 21, cv.c("pink", 5))
    cv.set_px(8, 24, cv.c("pink", 5))

    # Bundle 2 (x=13..20): Crimson Nightshade & Scarlet Berry Sprig
    hook_tie(16)
    for ly in range(14, 26):
        w = 1 + (ly - 14) // 3
        for lx in range(16 - w, 17 + w):
            if abs(lx - 16) == w or ly == 25:
                cv.set_px(lx, ly, cv.c("foliage", 0))
            else:
                cv.set_px(lx, ly, cv.c("foliage", 4 if lx <= 16 else 2))
    # Hanging crimson nightshade berries & bell flowers
    for bx, by in ((15, 20), (17, 21), (14, 23), (16, 25), (18, 24), (16, 27)):
        cv.fill_rect(bx, by, 2, 2, cv.c("red", 1))
        cv.set_px(bx, by, cv.c("red", 5))
        cv.set_px(bx + 1, by, cv.c("red", 3))
        cv.set_px(bx, by + 1, cv.c("red", 4))

    # Bundle 3 (x=21..27): Braided Golden Ginseng / Mandrake Roots
    hook_tie(24)
    # Central braided golden root body + forked root tendrils
    for ry in range(14, 24):
        rw = 2 if 16 <= ry <= 21 else 1
        for rx in range(24 - rw, 25 + rw):
            if abs(rx - 24) == rw:
                cv.set_px(rx, ry, cv.c("yellow", 0))
            else:
                cv.set_px(rx, ry, cv.c("yellow", 5 if (rx + ry) % 2 == 0 and rx <= 24 else 3))
    # Forked golden root legs
    cv.line(23, 23, 21, 29, cv.c("yellow", 0))
    cv.line(23, 22, 22, 28, cv.c("yellow", 4))
    cv.line(25, 23, 27, 29, cv.c("yellow", 0))
    cv.line(25, 22, 26, 28, cv.c("orange", 4))
    cv.vline(24, 23, 27, cv.c("straw", 4))

    # Bundle 4 (x=29..36): Glowing Bioluminescent Teal Mushrooms (upside-down!)
    hook_tie(32)
    # Pale cream stems hanging down from tie
    cv.line(32, 14, 30, 21, cv.c("cream", 4))
    cv.line(32, 14, 33, 24, cv.c("cream", 5))
    cv.line(32, 14, 35, 19, cv.c("cream", 3))
    # Upside-down glowing teal mushroom caps!
    caps = [(30, 22, 2.6, 1.8), (33, 25, 3.2, 2.2), (35, 20, 2.2, 1.6)]
    for mcx, mcy, mrx, mry in caps:
        cv.fill_ellipse(mcx, mcy, mrx, mry, cv.c("teal", 0))
        cv.fill_ellipse(mcx, mcy + 0.3, mrx - 0.8, mry - 0.6, cv.c("teal", 4))
        cv.set_px(int(mcx - 1), int(mcy), cv.c("teal", 5))
        cv.set_px(int(mcx), int(mcy + 1), cv.c("glass", 6))
    # Glowing spore specks
    cv.set_px(31, 27, cv.c("teal", 5))
    cv.set_px(35, 28, cv.c("glass", 6))

    # Bundle 5 (x=38..44): Sage Rosemary & Silver Moonflower Bundle
    hook_tie(41)
    for ly in range(14, 25):
        w = 1 + (ly - 14) // 4
        for lx in range(41 - w, 42 + w):
            if abs(lx - 41) == w or ly == 24:
                cv.set_px(lx, ly, cv.c("midori", 0))
            else:
                cv.set_px(lx, ly, cv.c("midori", 5 if lx <= 41 else 3))
    # Moonflower blossoms at tips
    for mx, my in ((40, 24), (42, 25), (41, 27)):
        cv.fill_rect(mx, my, 2, 2, cv.c("white", 1))
        cv.set_px(mx, my, cv.c("white", 6))
        cv.set_px(mx + 1, my, cv.c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 7. abi-ogv2-arcane-enchants-rune-table (48x32)
# ---------------------------------------------------------------------------

def build_arcane_enchants_rune_table(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)  # 48x32
    cv.rect_shadow(3, 27, 42, 4)

    # Dark gothic arcane workbench (darkwood + kuro slate + gilded brass corners)
    draw_bench_frame(cv, 2, 10, 44, 10, 5, 29, "darkwood", "kuro", shelf_y=25, drawers=2)
    # Glowing rune tomes on lower shelf
    cv.fill_rect(14, 23, 6, 3, cv.c("navy", 3))
    cv.hline(15, 19, 24, cv.c("cream", 5))
    cv.fill_rect(26, 23, 6, 3, cv.c("red", 3))
    cv.hline(27, 31, 24, cv.c("cream", 5))

    # Gilded brass corner clasps on tabletop
    for gx, gy in ((2, 10), (43, 10), (2, 18), (43, 18)):
        cv.fill_rect(gx, gy, 3, 2, cv.c("yellow", 4))
        cv.set_px(gx + 1, gy, cv.c("yellow", 5))

    # Inset dark obsidian-slate rune tablet on tabletop (x=6..34, y=11..18)
    cv.fill_rect(6, 11, 29, 8, cv.c("kuro", 0))
    cv.fill_rect(7, 12, 27, 6, cv.c("kuro", 1))

    # Glowing 3/4 elliptical cyan/silver rune circle + geometric hexagram on slate (cx=20.5, cy=15.0)
    cv.stroke_ellipse(20.5, 15.0, 11.0, 2.8, cv.c("teal", 3))
    cv.stroke_ellipse(20.5, 15.0, 7.0, 1.9, cv.c("teal", 4))
    # Geometric inscribed diamond / hexagram lines
    cv.line(13, 15, 20, 13, cv.c("teal", 4))
    cv.line(20, 13, 28, 15, cv.c("teal", 4))
    cv.line(28, 15, 20, 17, cv.c("teal", 5))
    cv.line(20, 17, 13, 15, cv.c("teal", 5))
    # Luminous node dots around rune circle (purely geometric, zero letters!)
    for rx, ry in ((10, 15), (31, 15), (20, 12), (20, 18), (15, 13), (26, 13), (15, 17), (26, 17)):
        cv.set_px(rx, ry, cv.c("glass", 6))

    # Dark cast shadow directly under floating crystal + cyan glow center
    cv.fill_ellipse(20.5, 15.2, 2.5, 1.0, cv.c("teal", 5))

    # Levitating faceted cyan-sapphire mana gem floating above rune circle (cx=20, y=1..10)
    # Upper spire + lower inverted cone = full floating diamond crystal!
    cv.crystal_spire(20, 7, 4, 6, "teal", tilt=0)
    # Lower inverted pyramid of floating gem (y=7..11)
    cv.fill_poly([(16, 6), (20, 11), (20, 6)], cv.c("teal", 3))
    cv.fill_poly([(24, 6), (20, 11), (20, 6)], cv.c("blue", 3))
    cv.line(16, 6, 20, 11, cv.c("teal", 0))
    cv.line(24, 6, 20, 11, cv.c("blue", 0))
    cv.vline(20, 2, 9, cv.c("glass", 6))
    # Orbiting cyan arcane sparkles around floating gem
    for sx, sy, rmp, idx in ((13, 5, "teal", 5), (27, 4, "glass", 6), (15, 9, "teal", 4), (26, 8, "teal", 5)):
        cv.set_px(sx, sy, cv.c(rmp, idx))

    # Right side of tabletop (x=36..44, y=11..18): Silver Chisel & Ceremonial Athame Dagger
    # Silver rune chisel (x=36..38, y=12..17)
    cv.line(36, 12, 37, 15, cv.c("wood", 4))
    cv.line(37, 15, 38, 17, cv.c("steel", 6))
    # Ceremonial dagger (x=40..43, y=11..18)
    cv.set_px(41, 11, cv.c("red", 4))  # ruby pommel
    cv.vline(41, 12, 13, cv.c("darkwood", 3))
    cv.hline(39, 43, 14, cv.c("yellow", 5))  # golden crossguard
    cv.vline(41, 15, 18, cv.c("steel", 6))
    cv.vline(42, 15, 17, cv.c("steel", 3))
    return cv


# ---------------------------------------------------------------------------
# 8. abi-ogv2-brass-celestial-armillary (32x48)
# ---------------------------------------------------------------------------

def build_brass_celestial_armillary(ramps: dict) -> Canvas:
    cv = Canvas(2, 3, ramps)  # 32x48
    cv.ground_shadow(15.5, 44.0, 11.5, 3.0)

    # Stepped carved stone & darkwood pedestal plinth (x=5..26, y=31..45)
    # Stone base step (y=41..45)
    cv.box34(5, 41, 22, 2, 3, "stone", seed=7, grain="stone")
    # Fluted darkwood pedestal column (x=8..23, y=34..41)
    cv.box34(8, 31, 16, 3, 8, "darkwood", seed=17, grain="wood")
    # Brass trim collar & recessed carved stone panel on pedestal front
    cv.hline(8, 23, 34, cv.c("yellow", 4))
    cv.fill_rect(11, 36, 10, 4, cv.c("navy", 2))
    cv.set_px(15, 37, cv.c("yellow", 5))
    cv.set_px(17, 38, cv.c("yellow", 4))

    # Brass cradle yoke supporting sphere from pedestal (cx=15.5, y=24..32)
    cv.fill_rect(14, 29, 4, 3, cv.c("yellow", 0))
    cv.vline(15, 29, 31, cv.c("yellow", 5))
    cv.vline(16, 29, 31, cv.c("orange", 3))
    # Semi-circular outer brass cradle arc (r=13.5, bottom half y=16..29)
    for deg in range(15, 166, 3):
        rad = math.radians(deg)
        px = int(round(15.5 + 13.0 * math.cos(rad)))
        py = int(round(16.0 + 13.0 * math.sin(rad)))
        cv.set_px(px, py + 1, cv.c("cha", 0))
        cv.set_px(px, py, cv.c("yellow", 4 if px < 16 else 3))

    # Interlocking concentric brass rings around (cx=15.5, cy=16.0):
    def draw_tilted_ring(rx: float, ry: float, tilt_deg: float, back_half: bool) -> None:
        t = math.radians(tilt_deg)
        ct, st = math.cos(t), math.sin(t)
        for i in range(96):
            ang = 2.0 * math.pi * i / 96.0
            # Back half is sin(ang) < 0, front half is sin(ang) >= 0
            is_front = math.sin(ang) >= 0
            if is_front == back_half:
                continue
            ux = rx * math.cos(ang)
            uy = ry * math.sin(ang)
            px = int(round(15.5 + ux * ct - uy * st))
            py = int(round(16.0 + ux * st + uy * ct))
            if back_half:
                cv.set_px(px, py, cv.c("orange", 2))
            else:
                cv.set_px(px, py + 1, cv.c("cha", 0))
                cv.set_px(px, py, cv.c("yellow", 5 if px <= 15 and py <= 16 else 4))

    # 1) Back halves of inner tilted rings
    draw_tilted_ring(10.8, 4.2, -26.0, back_half=True)
    draw_tilted_ring(11.2, 4.8, 24.0, back_half=True)
    draw_tilted_ring(4.5, 11.2, 8.0, back_half=True)

    # 2) Central Polar Axis Rod (tilted)
    cv.line(10, 6, 21, 26, cv.c("orange", 3))

    # 3) Glowing Golden Sun-Core at (15.5, 16) + Orbiting Azure Earth & Silver Moon!
    cv.fill_ellipse(15.5, 16.0, 3.4, 3.4, cv.c("orange", 1))
    cv.fill_ellipse(15.5, 16.0, 2.6, 2.6, cv.c("orange", 4))
    cv.fill_ellipse(15.2, 15.7, 1.8, 1.8, cv.c("yellow", 5))
    cv.set_px(15, 15, cv.c("white", 6))

    # Orbiting Azure-Teal Earth globe at (21, 13)
    cv.fill_ellipse(21, 13, 1.8, 1.8, cv.c("blue", 0))
    cv.set_px(21, 13, cv.c("blue", 4))
    cv.set_px(20, 12, cv.c("teal", 5))
    # Orbiting Silver Moon bead at (10, 19)
    cv.fill_rect(9, 18, 2, 2, cv.c("steel", 1))
    cv.set_px(9, 18, cv.c("white", 6))

    # 4) Outer full Meridian Brass Ring (r=11.8)
    for i in range(120):
        ang = 2.0 * math.pi * i / 120.0
        px = int(round(15.5 + 11.5 * math.cos(ang)))
        py = int(round(16.0 + 11.5 * math.sin(ang)))
        cv.set_px(px + 1, py + 1, cv.c("cha", 0))
    for i in range(120):
        ang = 2.0 * math.pi * i / 120.0
        px = int(round(15.5 + 11.5 * math.cos(ang)))
        py = int(round(16.0 + 11.5 * math.sin(ang)))
        lit = (px <= 15 and py <= 16)
        cv.set_px(px, py, cv.c("yellow", 5 if lit else (4 if px < 19 else 3)))

    # 5) Front halves of tilted ecliptic & equatorial brass bands (wide zodiac band!)
    draw_tilted_ring(4.5, 11.2, 8.0, back_half=False)
    draw_tilted_ring(10.8, 4.2, -26.0, back_half=False)
    draw_tilted_ring(11.2, 4.8, 24.0, back_half=False)

    # Top brass finial spire (cx=15..16, y=1..5)
    cv.fill_rect(14, 3, 4, 2, cv.c("yellow", 0))
    cv.hline(15, 16, 3, cv.c("yellow", 5))
    cv.vline(15, 1, 3, cv.c("yellow", 5))
    cv.vline(16, 2, 3, cv.c("orange", 3))
    return cv


# ---------------------------------------------------------------------------
# 9. abi-ogv2-grimoire-pedestal-open (16x32)
# ---------------------------------------------------------------------------

def build_grimoire_pedestal_open(ramps: dict) -> Canvas:
    cv = Canvas(1, 2, ramps)  # 16x32
    cv.ground_shadow(7.5, 28.5, 6.0, 2.2)

    # Stepped dark-oak & gilded brass pedestal base (x=2..13, y=25..29)
    cv.box34(2, 25, 12, 2, 3, "darkwood", seed=5, grain="wood")
    cv.hline(3, 12, 26, cv.c("yellow", 4))

    # Fluted dark-oak vertical column (x=5..10, y=14..25)
    for y in range(14, 26):
        cv.set_px(5, y, cv.c("darkwood", 0))
        cv.set_px(6, y, cv.c("wood", 4))
        cv.set_px(7, y, cv.c("darkwood", 3))
        cv.set_px(8, y, cv.c("darkwood", 4))
        cv.set_px(9, y, cv.c("darkwood", 2))
        cv.set_px(10, y, cv.c("darkwood", 0))
    # Brass collar ring around pedestal shaft
    cv.hline(4, 11, 19, cv.c("yellow", 0))
    cv.hline(5, 10, 18, cv.c("yellow", 5))
    cv.set_px(10, 18, cv.c("orange", 3))

    # Angled 3/4 dark-oak lectern desk (x=1..14, y=4..15)
    cv.box34(1, 4, 14, 8, 3, "darkwood", seed=11, grain="wood")
    # Gilded brass corner clasps on lectern
    for gx, gy in ((1, 4), (13, 4), (1, 11), (13, 11)):
        cv.fill_rect(gx, gy, 2, 2, cv.c("yellow", 4))
        cv.set_px(gx, gy, cv.c("yellow", 5))

    # Thick jeweled crimson leather grimoire open on lectern (x=2..13, y=5..13)
    # Crimson leather cover & thick page fore-edge
    cv.fill_rect(2, 5, 12, 8, cv.c("maple", 0))
    cv.fill_rect(2, 5, 12, 7, cv.c("red", 3))
    # Thick gilded page block edge at bottom (y=11..12)
    cv.hline(3, 12, 12, cv.c("yellow", 3))
    cv.hline(3, 12, 11, cv.c("cream", 4))

    # Left & Right illuminated parchment pages (x=3..7 and x=8..12, y=5..10)
    cv.fill_rect(3, 5, 4, 6, cv.c("cream", 6))
    cv.vline(7, 5, 11, cv.c("cream", 2))  # spine crease!
    cv.fill_rect(8, 5, 5, 6, cv.c("cream", 5))
    cv.vline(12, 5, 10, cv.c("cream", 3))

    # Left page: Illuminated glowing cyan-sapphire rune circle
    cv.fill_rect(4, 6, 3, 3, cv.c("blue", 4))
    cv.set_px(5, 7, cv.c("teal", 5))
    cv.hline(4, 6, 10, cv.c("ink", 2))

    # Right page: Ruby header gem + horizontal ink bars (no letters!)
    cv.set_px(9, 6, cv.c("red", 4))
    cv.set_px(10, 6, cv.c("yellow", 5))
    cv.hline(9, 11, 8, cv.c("ink", 2))
    cv.hline(9, 11, 10, cv.c("ink", 2))

    # Crimson silk bookmark ribbon with golden tassel hanging down front (x=7..8, y=12..21)
    cv.vline(7, 12, 19, cv.c("red", 4))
    cv.vline(8, 13, 18, cv.c("red", 2))
    cv.set_px(7, 20, cv.c("yellow", 5))
    cv.set_px(8, 20, cv.c("orange", 4))
    return cv


# ---------------------------------------------------------------------------
# 10. abi-ogv2-scroll-cubby-arch-shelf (48x32)
# ---------------------------------------------------------------------------

def build_scroll_cubby_arch_shelf(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)  # 48x32
    cv.rect_shadow(2, 28, 44, 3)

    # 3-bay arched dark-oak cubby bookcase (x=2..45, y=3..29)
    cv.box34(2, 3, 44, 5, 21, "wood", seed=37, grain="wood")
    # Props on 3/4 top cornice: brass scroll case + blue inkpot with dark-contoured quill feather!
    cv.hline(8, 17, 4, cv.c("yellow", 4))
    cv.hline(8, 17, 5, cv.c("orange", 3))
    cv.set_px(8, 4, cv.c("red", 4))
    cv.fill_rect(34, 3, 4, 3, cv.c("navy", 0))
    cv.fill_rect(35, 4, 2, 2, cv.c("blue", 4))
    cv.line(37, 3, 40, 0, cv.c("darkwood", 0), thick=2)
    cv.line(37, 3, 40, 0, cv.c("cream", 6))
    cv.set_px(39, 1, cv.c("white", 6))

    # Three arched bays: (4..16), (18..29), (31..43), y=9..26
    bays = [(4, 13), (18, 12), (31, 13)]
    ribbon_ramps = ["red", "blue", "yellow"]
    scroll_idx = 0
    for b_idx, (bx, bw) in enumerate(bays):
        # Dark recessed interior
        cv.fill_rect(bx, 10, bw, 17, cv.c("darkwood", 0))
        # Carved arch spandrels at top corners (y=9..12)
        cv.hline(bx + 2, bx + bw - 3, 9, cv.c("darkwood", 0))
        cv.fill_rect(bx, 9, 2, 2, cv.c("wood", 3))
        cv.fill_rect(bx + bw - 2, 9, 2, 2, cv.c("wood", 2))
        cv.set_px(bx + 2, 10, cv.c("darkwood", 2))
        cv.set_px(bx + bw - 3, 10, cv.c("darkwood", 2))

        # Diamond / diagonal X-lattice wooden cubby dividers inside each bay!
        cx_mid = bx + bw // 2
        for y in range(11, 27):
            # Horizontal shelf at y=18
            if y == 18:
                cv.hline(bx, bx + bw - 1, y, cv.c("wood", 4))
                cv.hline(bx, bx + bw - 1, y + 1, cv.c("darkwood", 2))
        # Diagonal lattice slats in upper (y=11..17) and lower (y=20..26) halves
        for y0 in (11, 20):
            cv.line(bx + 1, y0, bx + bw - 2, y0 + 6, cv.c("wood", 3))
            cv.line(bx + bw - 2, y0, bx + 1, y0 + 6, cv.c("wood", 4))

        # Stuff rolled parchment scroll ends (3x3 spiral ends with colored ribbon dot!) into cubby triangles/cells
        cubby_spots = [
            (cx_mid - 1, 11),      # top diamond
            (bx + 1, 13),          # mid-left
            (bx + bw - 4, 13),     # mid-right
            (cx_mid - 1, 15),      # bottom of upper
            (cx_mid - 1, 20),      # top of lower
            (bx + 1, 22),          # lower-left
            (bx + bw - 4, 22),     # lower-right
            (cx_mid - 1, 24),      # bottom diamond
        ]
        for sx, sy in cubby_spots:
            r_ramp = ribbon_ramps[scroll_idx % 3]
            scroll_idx += 1
            # Rolled parchment cylinder end (3x2 or 3x3)
            cv.fill_rect(sx, sy, 3, 2, cv.c("cream", 5))
            cv.set_px(sx, sy, cv.c("cream", 6))
            cv.set_px(sx + 2, sy + 1, cv.c("cream", 3))
            # Spiral center / ribbon wax seal!
            cv.set_px(sx + 1, sy, cv.c(r_ramp, 4))
            cv.set_px(sx + 1, sy + 1, cv.c("cream", 2))

    # Molded oak plinth (y=27..29)
    cv.hline(2, 45, 27, cv.c("wood", 4))
    cv.hline(2, 45, 28, cv.c("darkwood", 1))
    cv.hline(2, 45, 29, cv.c("darkwood", 0))
    return cv


# ---------------------------------------------------------------------------
# 11. abi-ogv2-crystal-scrying-orb-table (32x32)
# ---------------------------------------------------------------------------

def build_crystal_scrying_orb_table(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)  # 32x32
    cv.ground_shadow(15.5, 28.0, 12.0, 3.0)

    # Carved darkwood tripod table legs peeking under velvet drape (y=23..29)
    for lx in (7, 15, 23):
        cv.fill_rect(lx, 24, 3, 5, cv.c("darkwood", 0))
        cv.vline(lx + 1, 24, 28, cv.c("wood", 4))

    # Round table draped in deep-navy star-trimmed velvet cloth (cx=15.5, top cy=15.5, rx=12.5, ry=5.2)
    # Pleated vertical velvet skirt (y=15..26)
    for x in range(3, 29):
        dx = (x - 15.5) / 12.5
        if abs(dx) > 1.0:
            continue
        drop = int(round(5.0 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        skirt_bot = 21 + drop + (1 if (x % 4 in (1, 2)) else 0)  # scalloped border!
        for y in range(15, skirt_bot + 1):
            if x in (3, 28) or y == skirt_bot:
                cv.set_px(x, y, cv.c("navy", 0))
            elif y == skirt_bot - 1:
                # Golden trim border along scalloped hem!
                cv.set_px(x, y, cv.c("yellow", 4 if x < 18 else 3))
            else:
                pleat = (x % 4 == 0)
                base_idx = 3 if dx < -0.2 else (2 if dx < 0.35 else 1)
                if pleat:
                    base_idx = max(0, base_idx - 1)
                cv.set_px(x, y, cv.c("navy", base_idx))

    # Golden embroidered stars on navy velvet skirt
    for sx, sy in ((8, 21), (13, 23), (18, 23), (23, 21)):
        cv.set_px(sx, sy, cv.c("yellow", 5))

    # 3/4 Elliptical tabletop surface in rich navy velvet with golden inner ring
    cv.fill_ellipse(15.5, 15.0, 12.2, 5.0, cv.c("navy", 0))
    cv.fill_ellipse(15.5, 15.0, 11.4, 4.3, cv.c("navy", 3))
    cv.fill_ellipse(15.0, 14.7, 9.6, 3.5, cv.c("navy", 4))
    cv.stroke_ellipse(15.5, 15.0, 10.2, 3.8, cv.c("yellow", 3))

    # Two gilded tarot-style geometric cards on left/front-right (no text!)
    cv.fill_rect(9, 15, 3, 2, cv.c("cream", 5))
    cv.set_px(10, 15, cv.c("yellow", 4))
    cv.fill_rect(20, 16, 3, 2, cv.c("cream", 5))
    cv.set_px(21, 16, cv.c("red", 4))

    # Flanking lit beeswax ritual candles (left x=6..7, right x=24..25)
    for cx_c, cy_bot in ((6, 15), (24, 15)):
        cv.fill_rect(cx_c, cy_bot - 4, 2, 5, cv.c("cream", 5))
        cv.vline(cx_c + 1, cy_bot - 4, cy_bot, cv.c("cream", 3))
        cv.set_px(cx_c, cy_bot - 5, cv.c("orange", 4))
        cv.set_px(cx_c, cy_bot - 6, cv.c("yellow", 5))
        cv.set_px(cx_c + 1, cy_bot - 5, cv.c("yellow", 4))

    # Center: Three-clawed Brass Stand (y=12..16) + Luminous Cyan-Violet Crystal Scrying Orb (cx=15.5, cy=9.0, r=5.6)
    cv.fill_ellipse(15.5, 14.8, 4.5, 1.8, cv.c("yellow", 0))
    for claw_x in (12, 15, 19):
        cv.line(claw_x, 15, claw_x + (1 if claw_x < 15 else (-1 if claw_x > 15 else 0)), 13, cv.c("yellow", 5))
    cv.hline(13, 18, 14, cv.c("orange", 4))

    # Crystal Scrying Orb with swirling cyan-teal & violet-pink nebula!
    for y in range(3, 15):
        for x in range(9, 23):
            d2 = ((x - 15.5) / 5.6) ** 2 + ((y - 9.0) / 5.6) ** 2
            if d2 <= 1.0:
                if d2 > 0.78:
                    col = cv.c("navy", 0)
                else:
                    # Swirling nebula bands inside orb
                    swirl = math.sin((x - 15.5) * 0.6 + (y - 9.0) * 0.7)
                    if d2 < 0.22:
                        col = cv.c("teal", 5)
                    elif swirl > 0.35:
                        col = cv.c("teal", 4 if x < 17 else 3)
                    elif swirl < -0.30:
                        col = cv.c("pink", 4 if y < 10 else 3)
                    else:
                        col = cv.c("glass", 4 if (x + y) < 24 else 2)
                cv.set_px(x, y, col)
    # Crisp curved glass specular highlight at top-left + rim bounce at bottom-right
    for hx, hy in ((12, 6), (13, 5), (14, 5), (12, 7)):
        cv.set_px(hx, hy, cv.c("white", 6))
    cv.set_px(18, 12, cv.c("teal", 5))
    return cv


# ---------------------------------------------------------------------------
# 12. abi-ogv2-mana-battery-glass-tank (32x48)
# ---------------------------------------------------------------------------

def build_mana_battery_glass_tank(ramps: dict) -> Canvas:
    cv = Canvas(2, 3, ramps)  # 32x48
    cv.ground_shadow(15.5, 44.0, 12.5, 3.2)

    # Copper side pressure conduit pipe on right (x=25..28, y=11..39)
    for y in range(11, 39):
        cv.set_px(25, y, cv.c("cha", 1))
        cv.set_px(26, y, cv.c("orange", 4))
        cv.set_px(27, y, cv.c("yellow", 4 if y % 6 != 0 else 5))
        cv.set_px(28, y, cv.c("cha", 0))
    cv.hline(23, 27, 12, cv.c("orange", 4))
    cv.hline(23, 27, 35, cv.c("orange", 3))

    # Heavy riveted brass & dark-steel octagonal base (x=4..25, y=33..45)
    cv.cylinder34(15, 34, 10, 3, 10, "kuro", rim_ramp="yellow", seed=21)
    # Brass upper & lower base collars with rivets
    for by in (35, 42):
        for dx in range(-10, 11):
            drop = int(round(2.5 * math.sqrt(max(0.0, 1.0 - (dx / 10.0) ** 2))))
            py = by + drop
            cv.set_px(15 + dx, py, cv.c("yellow", 4 if dx < 2 else 2))
            if dx % 4 == 0 and abs(dx) < 9:
                cv.set_px(15 + dx, py - 1, cv.c("yellow", 5))

    # Two circular brass pressure gauges on front of base (cx=10, cy=39) & (cx=20, cy=39)
    for gx in (10, 20):
        cv.fill_rect(gx - 2, 37, 5, 5, cv.c("yellow", 1))
        cv.fill_rect(gx - 1, 38, 3, 3, cv.c("cream", 6))
        cv.set_px(gx, 39, cv.c("red", 3))
        cv.set_px(gx + 1, 38, cv.c("red", 4))  # gauge needle!

    # Tall Cylindrical Thick Glass Containment Tank (cx=15, rx=9, y=9..35)
    for y in range(9, 35):
        for dx in range(-9, 10):
            x = 15 + dx
            bot_curve = int(round(2.4 * math.sqrt(max(0.0, 1.0 - (dx / 9.0) ** 2)))) if y == 34 else 0
            for ey in range(y, y + bot_curve + 1):
                if abs(dx) == 9:
                    cv.set_px(x, ey, cv.c("glass", 0))
                elif abs(dx) == 8:
                    cv.set_px(x, ey, cv.c("glass", 4 if dx < 0 else 1))
                else:
                    # Deep luminous blue-teal ether fluid gradient
                    u = dx / 8.0
                    if y <= 11:
                        col = cv.c("teal", 4 if u < 0 else 3)
                    elif u < -0.35:
                        col = cv.c("glass", 4)
                    elif u < 0.25:
                        col = cv.c("blue", 3 if y < 26 else 2)
                    else:
                        col = cv.c("blue", 2 if y < 24 else 1)
                    cv.set_px(x, ey, col)

    # Top & bottom brass electrode spikes inside tank (cx=15)
    cv.vline(15, 10, 14, cv.c("yellow", 4))
    cv.vline(15, 29, 34, cv.c("yellow", 4))

    # Suspended Luminous Sapphire-Cyan Mana Crystal inside tank (cx=15, y=15..28)
    # Upper crystal pyramid (y=15..22) + lower pyramid (y=22..28)
    cv.crystal_spire(15, 22, 4, 7, "teal", tilt=0)
    cv.fill_poly([(11, 21), (15, 28), (15, 21)], cv.c("teal", 4))
    cv.fill_poly([(19, 21), (15, 28), (15, 21)], cv.c("blue", 4))
    cv.line(11, 21, 15, 28, cv.c("blue", 1))
    cv.line(19, 21, 15, 28, cv.c("blue", 1))
    # White-hot crystal core & arcing cyan lightning filaments!
    cv.vline(15, 17, 25, cv.c("white", 6))
    cv.vline(14, 19, 24, cv.c("teal", 5))
    cv.line(15, 15, 13, 12, cv.c("glass", 6))
    cv.line(13, 12, 15, 10, cv.c("teal", 5))
    cv.line(15, 28, 17, 31, cv.c("glass", 6))
    cv.line(17, 31, 15, 33, cv.c("teal", 5))
    # Rising mana bubbles
    for bx, by in ((10, 28), (11, 22), (10, 15), (19, 26), (20, 18), (18, 13)):
        cv.set_px(bx, by, cv.c("glass", 6))

    # Crisp vertical glass cylinder specular reflection bar (x=8..9)
    cv.vline(8, 11, 33, cv.c("glass", 6))
    cv.vline(9, 12, 26, cv.c("white", 6))

    # Domed Riveted Brass Top Cap (cx=15, y=4..10) + Top Glowing Valve Gem (y=1..4)
    cv.cylinder34(15, 5, 10, 3, 4, "orange", rim_ramp="yellow", seed=33)
    for rx in (8, 11, 15, 19, 22):
        cv.set_px(rx, 8, cv.c("yellow", 5))
    # Top glowing sapphire valve node
    cv.fill_rect(13, 2, 5, 3, cv.c("teal", 0))
    cv.fill_rect(14, 2, 3, 2, cv.c("teal", 5))
    cv.set_px(15, 1, cv.c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 13. abi-ogv2-homunculus-specimen-shelf (32x32)
# ---------------------------------------------------------------------------

def build_homunculus_specimen_shelf(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)  # 32x32
    cv.rect_shadow(2, 28, 28, 3)

    # Two-shelf darkwood curiosity wall rack (x=2..29, y=2..29)
    cv.box34(2, 2, 28, 4, 23, "darkwood", seed=43, grain="wood")
    # Brass corner brackets
    for bx in (3, 28):
        cv.set_px(bx, 6, cv.c("yellow", 5))
        cv.set_px(bx, 17, cv.c("yellow", 4))

    # Recessed upper & lower shelf niches:
    # Upper niche: x=4..27, y=7..16; Middle 3/4 shelf: y=16..18; Lower niche: x=4..27, y=18..27
    cv.fill_rect(4, 7, 24, 9, cv.c("darkwood", 0))
    cv.fill_rect(4, 18, 24, 9, cv.c("darkwood", 0))
    # Middle shelf 3/4 lit front & surface
    cv.hline(3, 28, 16, cv.c("wood", 5))
    cv.hline(3, 28, 17, cv.c("darkwood", 3))
    # Bottom shelf ledge
    cv.hline(3, 28, 27, cv.c("wood", 4))
    cv.hline(2, 29, 28, cv.c("darkwood", 1))
    cv.hline(2, 29, 29, cv.c("darkwood", 0))

    # Helper to draw a sealed glass specimen bell-jar (w=6, h=8)
    def bell_jar(jx: int, jy_bot: int, fluid_ramp: str | None = None) -> None:
        # Brass base ring
        cv.hline(jx, jx + 5, jy_bot, cv.c("yellow", 3))
        cv.set_px(jx + 1, jy_bot, cv.c("yellow", 5))
        # Glass dome (y = jy_bot - 7 .. jy_bot - 1)
        for y in range(jy_bot - 6, jy_bot):
            narrow = 1 if y == jy_bot - 6 else 0
            lx, rx = jx + narrow, jx + 5 - narrow
            for x in range(lx, rx + 1):
                if x in (lx, rx) or y == jy_bot - 6:
                    cv.set_px(x, y, cv.c("glass", 3 if x == lx else 1))
                elif fluid_ramp and y >= jy_bot - 4:
                    cv.set_px(x, y, cv.c(fluid_ramp, 2))
                else:
                    cv.set_px(x, y, cv.c("glass", 1))
        # Cork / brass knob on dome top
        cv.hline(jx + 2, jx + 3, jy_bot - 7, cv.c("yellow", 4))

    # Upper Shelf Specimens (jy_bot=15):
    # 1) Left (x=5..10): Glowing Cyan-White Wisp Core!
    bell_jar(5, 15, "teal")
    cv.fill_rect(7, 11, 3, 3, cv.c("teal", 4))
    cv.set_px(8, 12, cv.c("white", 6))
    cv.set_px(7, 11, cv.c("teal", 5))
    cv.set_px(6, 10, cv.c("glass", 6))

    # 2) Center (x=13..18): Shimmering Crimson-Gold Dragon Scales!
    bell_jar(13, 15)
    for sy, sx in ((13, 15), (12, 16), (11, 15), (13, 16), (14, 15)):
        cv.set_px(sx, sy, cv.c("red", 4))
    cv.set_px(15, 11, cv.c("yellow", 5))
    cv.set_px(16, 13, cv.c("red", 5))
    cv.set_px(14, 10, cv.c("glass", 6))

    # 3) Right (x=21..26): Golden Amber Homunculus Orb!
    bell_jar(21, 15, "orange")
    cv.fill_rect(23, 11, 3, 3, cv.c("orange", 4))
    cv.set_px(23, 11, cv.c("yellow", 5))
    cv.set_px(24, 12, cv.c("yellow", 5))
    cv.set_px(22, 10, cv.c("glass", 6))

    # Lower Shelf Specimens (jy_bot=26):
    # 4) Left (x=5..10): Branching Pink-Red Arcane Coral!
    bell_jar(5, 26)
    cv.vline(7, 22, 25, cv.c("pink", 4))
    cv.set_px(6, 23, cv.c("pink", 5))
    cv.set_px(8, 22, cv.c("red", 4))
    cv.set_px(9, 24, cv.c("pink", 4))
    cv.set_px(6, 21, cv.c("glass", 6))

    # 5) Center (x=13..18): Emerald Mandrake Sprout in Teal Fluid!
    bell_jar(13, 26, "green")
    cv.vline(15, 22, 25, cv.c("straw", 4))
    cv.set_px(16, 24, cv.c("straw", 3))
    cv.hline(14, 17, 21, cv.c("green", 5))
    cv.set_px(15, 20, cv.c("green", 4))
    cv.set_px(14, 21, cv.c("glass", 6))

    # 6) Right (x=21..26): Sapphire-Violet Star Crystal Cluster!
    bell_jar(21, 26, "blue")
    cv.vline(23, 21, 25, cv.c("blue", 5))
    cv.vline(24, 22, 25, cv.c("navy", 4))
    cv.set_px(23, 21, cv.c("white", 6))
    cv.set_px(22, 23, cv.c("teal", 5))
    return cv


# ---------------------------------------------------------------------------
# 14. abi-ogv2-star-chart-easel-board (32x32)
# ---------------------------------------------------------------------------

def build_star_chart_easel_board(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)  # 32x32
    # Grounded 2-tone contact shadow spanning easel tripod footprint
    cv.ground_shadow(15.5, 28.5, 11.5, 2.5)

    # Rear center support leg of A-frame easel (x=15..16, y=21..27)
    cv.vline(15, 21, 27, cv.c("darkwood", 2))
    cv.vline(16, 21, 27, cv.c("darkwood", 0))

    # Front left & right angled oak easel legs (y=21..30)
    for step in range(9):
        ly = 21 + step
        lx = 9 - step // 2
        rx = 21 + step // 2
        # Left leg
        cv.set_px(lx - 1, ly, cv.c("wood", 0))
        cv.set_px(lx, ly, cv.c("cedar", 4))
        cv.set_px(lx + 1, ly, cv.c("wood", 2))
        # Right leg
        cv.set_px(rx - 1, ly, cv.c("wood", 0))
        cv.set_px(rx, ly, cv.c("cedar", 3))
        cv.set_px(rx + 1, ly, cv.c("wood", 0))
    # Horizontal cross-brace between front legs (y=25..26)
    cv.hline(8, 22, 25, cv.c("cedar", 3))
    cv.hline(8, 22, 26, cv.c("wood", 0))

    # Top oak easel mast & clamp above chart (x=14..17, y=1..5)
    cv.fill_rect(14, 1, 4, 4, cv.c("wood", 0))
    cv.fill_rect(15, 1, 2, 3, cv.c("cedar", 5))
    cv.hline(13, 18, 3, cv.c("yellow", 4))  # brass clamp screw

    # Framed Deep-Indigo Constellation Chart Board (x=3..28, y=4..20)
    # 3/4 Top plane of wooden frame (y=4..5) + carved wood/brass border
    cv.box34(3, 4, 26, 2, 15, "wood", seed=53, grain="wood")
    # Inner gilded fillet & midnight-indigo sky canvas (x=5..26, y=6..19)
    cv.fill_rect(5, 6, 22, 13, cv.c("yellow", 2))
    cv.fill_rect(6, 7, 20, 11, cv.c("navy", 1))
    # Subtle diagonal Milky Way band across indigo sky
    for mx in range(7, 25):
        my = 17 - (mx - 7) // 2
        if 7 <= my <= 17:
            cv.set_px(mx, my, cv.c("navy", 2))
            if 8 <= my - 1 <= 17:
                cv.set_px(mx, my - 1, cv.c("blue", 2))

    # Golden orbital zodiac ellipse on chart
    cv.stroke_ellipse(15.5, 12.5, 7.5, 4.0, cv.c("navy", 3))
    # Golden constellation lines (purely geometric dipper/kite, zero letters!)
    constellation = [(9, 10), (12, 9), (15, 11), (18, 10), (21, 13), (17, 15), (15, 11)]
    for i in range(len(constellation) - 1):
        x1, y1 = constellation[i]
        x2, y2 = constellation[i + 1]
        cv.line(x1, y1, x2, y2, cv.c("yellow", 3))
    # Bright golden & white star points!
    for sx, sy, rmp, idx in (
        (9, 10, "yellow", 5), (12, 9, "white", 6), (15, 11, "yellow", 5),
        (18, 10, "yellow", 5), (21, 13, "white", 6), (17, 15, "yellow", 4),
        (8, 15, "teal", 5), (23, 9, "yellow", 5), (24, 8, "orange", 4),  # crescent moon!
        (23, 8, "yellow", 5), (11, 16, "yellow", 4),
    ):
        cv.set_px(sx, sy, cv.c(rmp, idx))

    # Protruding 3/4 Horizontal Oak Tray Ledge (x=2..29, y=19..22) with Brass Compass & Scroll!
    cv.box34(2, 19, 28, 2, 2, "cedar", seed=61, grain="wood")
    # Gleaming brass dividers/compass on tray left (x=6..10, y=18..20)
    cv.line(8, 17, 6, 19, cv.c("yellow", 5))
    cv.line(8, 17, 10, 19, cv.c("orange", 4))
    cv.set_px(8, 17, cv.c("white", 6))
    # White chalk stick & rolled star scroll on tray right (x=19..26)
    cv.hline(14, 16, 19, cv.c("white", 6))
    cv.fill_rect(20, 18, 6, 2, cv.c("cream", 5))
    cv.set_px(23, 18, cv.c("red", 4))
    return cv


# ---------------------------------------------------------------------------
# 15. abi-ogv2-wizard-arched-bookcase (48x48)
# ---------------------------------------------------------------------------

def build_wizard_arched_bookcase(ramps: dict) -> Canvas:
    cv = Canvas(3, 3, ramps)  # 48x48
    cv.rect_shadow(2, 44, 44, 3)

    # Tall 3-bay Gothic Arched Bookcase (x=2..45, y=7..45)
    # 3/4 Top cornice platform (y=7..11) + carved front body (y=12..45)
    cv.box34(2, 7, 44, 4, 34, "darkwood", seed=71, grain="wood")
    cv.hline(3, 44, 10, cv.c("wood", 5))

    # Top-of-bookcase wizard curiosities (y=1..9):
    # 1) Brass & Azure Celestial Globe (cx=12, cy=5)
    cv.hline(10, 14, 8, cv.c("yellow", 4))
    cv.fill_ellipse(12, 5, 3.2, 3.2, cv.c("blue", 0))
    cv.fill_ellipse(12, 5, 2.4, 2.4, cv.c("blue", 4))
    cv.set_px(11, 4, cv.c("teal", 5))
    cv.line(9, 6, 15, 4, cv.c("yellow", 5))
    # 2) Stacked horizontal leather tomes (x=21..29, y=5..8)
    cv.fill_rect(21, 7, 8, 2, cv.c("red", 3))
    cv.hline(22, 28, 8, cv.c("cream", 5))
    cv.fill_rect(22, 5, 6, 2, cv.c("navy", 3))
    cv.hline(23, 27, 6, cv.c("cream", 5))
    # 3) Glowing teal wisp lantern jar (x=36..39, y=3..8)
    draw_phial(cv, 36, 8, 4, 6, "teal", bulb=True)

    # Three Gothic Arched Bays: (4..16), (18..29), (31..43), y=12..42
    bays = [(4, 13), (18, 12), (31, 13)]
    shelf_ys = [20, 28, 36, 43]  # 4 tiers of shelves!
    book_ramps = ["red", "navy", "green", "cha", "yellow", "teal", "pink", "maple", "blue"]

    for b_idx, (bx, bw) in enumerate(bays):
        cv.fill_rect(bx, 12, bw, 31, cv.c("darkwood", 0))
        # Gothic pointed/rounded arch spandrels (y=12..15)
        cv.fill_rect(bx, 12, 3, 2, cv.c("wood", 3))
        cv.fill_rect(bx + bw - 3, 12, 3, 2, cv.c("wood", 2))
        cv.set_px(bx, 14, cv.c("wood", 3))
        cv.set_px(bx + bw - 1, 14, cv.c("wood", 2))
        # Keystone brass ornament at arch apex
        cv.set_px(bx + bw // 2, 11, cv.c("yellow", 5))

        # Populate 4 shelf tiers with rich leather-bound spellbooks!
        for t_idx, sy in enumerate(shelf_ys):
            # Shelf plank
            cv.hline(bx, bx + bw - 1, sy, cv.c("wood", 4))
            if sy < 43:
                cv.hline(bx, bx + bw - 1, sy + 1, cv.c("darkwood", 2))
            # Books standing on shelf (y_bot = sy - 1)
            cur_x = bx + 1
            b_num = 0
            while cur_x < bx + bw - 2:
                # Special wizard curio in center bay tier 1: glowing cyan potion + skull/orb!
                if b_idx == 1 and t_idx == 1 and cur_x >= bx + 6:
                    draw_phial(cv, cur_x + 1, sy - 1, 3, 5, "teal")
                    break
                bw_book = 2 if (b_idx + t_idx + b_num) % 3 != 0 else 3
                if cur_x + bw_book > bx + bw - 1:
                    bw_book = bx + bw - 1 - cur_x
                if bw_book <= 0:
                    break
                bh = 5 if (b_num + t_idx) % 2 == 0 else 6
                if t_idx == 0 and (cur_x <= bx + 2 or cur_x >= bx + bw - 3):
                    bh = 4  # fit neatly under gothic arch!
                rmp = book_ramps[(b_idx * 7 + t_idx * 5 + b_num * 2) % len(book_ramps)]
                y0_b = sy - bh
                cv.fill_rect(cur_x, y0_b, bw_book, bh, cv.c(rmp, 3))
                cv.vline(cur_x, y0_b, sy - 1, cv.c(rmp, 4))
                if bw_book >= 2:
                    cv.vline(cur_x + bw_book - 1, y0_b, sy - 1, cv.c(rmp, 1))
                # Top page edge + gilded spine band
                cv.hline(cur_x, cur_x + bw_book - 1, y0_b, cv.c("cream", 5))
                cv.set_px(cur_x, y0_b + 2, cv.c("yellow", 5))
                cur_x += bw_book
                b_num += 1

    # Molded bookcase plinth (y=44..45)
    cv.hline(2, 45, 44, cv.c("wood", 3))
    cv.hline(2, 45, 45, cv.c("darkwood", 0))

    # Gleaming Horizontal Brass Sliding Rail (y=16, x=3..44)
    cv.hline(3, 44, 16, cv.c("yellow", 5))
    cv.hline(3, 44, 17, cv.c("orange", 2))
    for rx in (4, 17, 30, 43):
        cv.set_px(rx, 15, cv.c("yellow", 4))

    # Angled Brass & Oak Sliding Library Ladder leaning on right bay (x=29..40, y=15..46)
    # Brass hook rollers at top (x=31, x=37, y=15..16)
    for hx in (31, 37):
        cv.fill_rect(hx, 15, 2, 2, cv.c("yellow", 5))
    # Slight drop-shadow behind ladder rails
    cv.line(33, 17, 30, 45, cv.c("darkwood", 0))
    cv.line(39, 17, 36, 45, cv.c("darkwood", 0))
    # Ladder rungs first (6 rungs)
    for r_i, ry in enumerate((21, 25, 29, 33, 37, 41)):
        shift = (ry - 17) * 3 // 29
        lx_r = 31 - shift
        rx_r = 37 - shift
        cv.hline(lx_r, rx_r, ry, cv.c("yellow", 4))
        cv.hline(lx_r, rx_r, ry + 1, cv.c("cha", 1))
    # Twin brass side rails (leaning forward-left slightly at bottom for 3/4 depth!)
    for y in range(16, 47):
        shift = (y - 16) * 3 // 30
        for base_x in (31, 37):
            rx = base_x - shift
            cv.set_px(rx, y, cv.c("yellow", 5))
            cv.set_px(rx + 1, y, cv.c("orange", 3))
    return cv


# ---------------------------------------------------------------------------
# 16. abi-ogv2-rune-chalk-study-rug (48x48) — kind="flat", h=3, up=0, NO shadow!
# ---------------------------------------------------------------------------

def build_rune_chalk_study_rug(ramps: dict) -> Canvas:
    cv = Canvas(3, 3, ramps)  # 48x48 — flat floor rug, NO contact shadow!

    cx, cy = 23.5, 23.5
    rx_outer, ry_outer = 21.2, 20.2

    # Attached woven golden-cream fringe border (connected directly into outer dark binding, zero floating dots!)
    for deg in range(0, 360, 8):
        rad = math.radians(deg)
        bx = int(round(cx + (rx_outer - 0.2) * math.cos(rad)))
        by = int(round(cy + (ry_outer - 0.2) * math.sin(rad)))
        fx = int(round(cx + (rx_outer + 0.8) * math.cos(rad)))
        fy = int(round(cy + (ry_outer + 0.8) * math.sin(rad)))
        cv.line(bx, by, fx, fy, cv.c("yellow", 2))
        cv.set_px(fx, fy, cv.c("cream", 4 if (deg // 8) % 2 == 0 else 3))

    # Main woven circular rug field: crimson-gold outer border, teal band, deep midnight-indigo field
    for y in range(1, 47):
        for x in range(1, 47):
            d = math.sqrt(((x - cx) / rx_outer) ** 2 + ((y - cy) / ry_outer) ** 2)
            if d > 1.0:
                continue
            weave = (x + y) % 2
            if d > 0.94:
                col = cv.c("navy", 0)  # crisp dark woven binding edge
            elif d > 0.86:
                col = cv.c("red", 3 if weave == 0 else 2)  # crimson brocade outer border
            elif d > 0.81:
                col = cv.c("yellow", 4 if weave == 0 else 3)  # outer golden ring
            elif d > 0.68:
                col = cv.c("teal", 2 if weave == 0 else 1)  # rich teal alchemy band
            elif d > 0.63:
                col = cv.c("yellow", 4 if weave == 0 else 3)  # inner golden ring
            else:
                col = cv.c("navy", 2 if weave == 0 else 1)  # midnight indigo inner field
            cv.set_px(x, y, col)

    # Geometric Alchemy Hexagram (two interlocking equilateral triangles) inside inner circle (r=12.5)
    for offset_deg, col_idx in ((90.0, 4), (270.0, 5)):
        pts: list[tuple[int, int]] = []
        for k in range(3):
            rad = math.radians(offset_deg + k * 120.0)
            px = int(round(cx + 12.2 * math.cos(rad)))
            py = int(round(cy + 11.6 * math.sin(rad)))
            pts.append((px, py))
        for k in range(3):
            x1, y1 = pts[k]
            x2, y2 = pts[(k + 1) % 3]
            cv.line(x1, y1, x2, y2, cv.c("yellow", col_idx))

    # Inner inscribed circle + glowing cyan-gold sun-rose medallion at center!
    cv.stroke_ellipse(cx, cy, 6.2, 5.9, cv.c("yellow", 4))
    cv.fill_ellipse(cx, cy, 3.8, 3.6, cv.c("teal", 3))
    cv.fill_ellipse(cx, cy, 2.2, 2.2, cv.c("yellow", 5))
    cv.set_px(23, 23, cv.c("white", 6))
    cv.set_px(24, 23, cv.c("white", 6))

    # 8 Geometric star-dots in the teal ring (no letters/numbers!)
    for k in range(8):
        rad = math.radians(k * 45.0)
        sx = int(round(cx + 16.0 * math.cos(rad)))
        sy = int(round(cy + 15.2 * math.sin(rad)))
        cv.set_px(sx, sy, cv.c("yellow", 5 if k % 2 == 0 else 4))
        if k % 2 == 0:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                cv.set_px(sx + dx, sy + dy, cv.c("teal", 4))

    # Four corner woven spandrel star medallions at the 4 corners of the 3x3 tile area!
    for mx, my in ((6, 6), (41, 6), (6, 41), (41, 41)):
        # Small diamond woven corner ruglet/tassel accent? Wait: keep rug cleanly circular OR add tiny corner star knots?
        # Wait: prompt says "circular study rug with intricate concentric golden geometric alchemy circle & corner stars"
        # Putting 4 radiant compass-corner stars on the outer diagonal quadrants of the rug (inside the rug border so silhouette stays a clean circular medallion!) looks super natural and avoids detached floating pixels!
        pass
    for deg in (45, 135, 225, 315):
        rad = math.radians(deg)
        sx = int(round(cx + 16.0 * math.cos(rad)))
        sy = int(round(cy + 15.2 * math.sin(rad)))
        cv.set_px(sx, sy, cv.c("white", 6))
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.set_px(sx + dx, sy + dy, cv.c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 17. abi-ogv2-gem-cutting-loupe-desk (32x32)
# ---------------------------------------------------------------------------

def build_gem_cutting_loupe_desk(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)  # 32x32
    cv.rect_shadow(3, 27, 26, 4)

    # Jeweler's oak workbench (x=2..29, top y=11..18, apron y=19..22, legs to y=29)
    draw_bench_frame(cv, 2, 11, 28, 7, 4, 29, "wood", "darkwood", shelf_y=25, drawers=2)
    # Foot treadle wheel under left side of bench (x=8..13, y=22..27)
    cv.stroke_ellipse(10.5, 24.5, 2.5, 2.5, cv.c("yellow", 3))
    cv.set_px(10, 24, cv.c("yellow", 5))

    # Left on tabletop (x=5..12, y=6..15): Brass-mounted Lapidary Grinding Wheel!
    # Brass fork bracket
    cv.fill_rect(5, 13, 7, 3, cv.c("yellow", 1))
    cv.hline(6, 11, 13, cv.c("yellow", 4))
    # Vertical stone/steel grinding wheel (cx=8.5, cy=10, rx=2.2, ry=4.2)
    cv.fill_ellipse(8.5, 10.0, 2.4, 4.2, cv.c("steel", 0))
    cv.fill_ellipse(8.5, 10.0, 1.6, 3.3, cv.c("steel", 5))
    cv.vline(8, 7, 13, cv.c("white", 6))
    # Brass axle & crank
    cv.hline(6, 11, 10, cv.c("yellow", 5))
    # Tiny copper water drip cup above wheel
    cv.fill_rect(7, 4, 3, 2, cv.c("orange", 4))
    cv.set_px(8, 6, cv.c("teal", 5))

    # Center-Right on tabletop (x=13..26, y=12..17): Velvet Jeweler's Gem Tray!
    cv.fill_rect(13, 12, 14, 5, cv.c("darkwood", 0))
    cv.fill_rect(14, 13, 12, 3, cv.c("navy", 1))
    # Cut Rubies, Emeralds & Sapphires sparkling on velvet tray!
    # Cut Ruby (x=15..16, y=13..14)
    cv.fill_rect(15, 13, 2, 2, cv.c("red", 4))
    cv.set_px(15, 13, cv.c("pink", 5))
    # Cut Emerald (x=19..20, y=14..15)
    cv.fill_rect(19, 14, 2, 2, cv.c("green", 4))
    cv.set_px(19, 14, cv.c("green", 5))
    # Cut Sapphire (x=23..24, y=13..14)
    cv.fill_rect(23, 13, 2, 2, cv.c("blue", 4))
    cv.set_px(23, 13, cv.c("white", 6))
    # Uncut golden topaz speck & silver tweezers on right
    cv.set_px(17, 15, cv.c("yellow", 5))
    cv.line(26, 15, 28, 17, cv.c("steel", 5))

    # Articulated Brass Magnifying Loupe Arm clamped at rear-right (x=26, y=11) arching over tray!
    cv.fill_rect(25, 9, 3, 3, cv.c("yellow", 3))
    cv.line(26, 9, 24, 5, cv.c("yellow", 0), thick=2)
    cv.line(26, 9, 24, 5, cv.c("yellow", 5))
    cv.line(24, 5, 19, 6, cv.c("yellow", 0), thick=2)
    cv.line(24, 5, 19, 6, cv.c("yellow", 5))
    cv.set_px(24, 5, cv.c("orange", 4))  # brass elbow joint

    # Circular Brass-Rimmed Glass Magnifying Lens hovering at (cx=17.5, cy=7.5)!
    cv.fill_ellipse(17.5, 7.5, 3.2, 2.6, cv.c("yellow", 1))
    cv.fill_ellipse(17.5, 7.5, 2.5, 1.9, cv.c("yellow", 5))
    cv.fill_ellipse(17.5, 7.5, 1.8, 1.3, cv.c("glass", 5))
    cv.set_px(17, 7, cv.c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 18. abi-ogv2-alchemical-furnace-athanor (32x48)
# ---------------------------------------------------------------------------

def build_alchemical_furnace_athanor(ramps: dict) -> Canvas:
    cv = Canvas(2, 3, ramps)  # 32x48
    cv.rect_shadow(3, 44, 26, 3)

    # Stepped stone & iron hearth base (x=3..28, y=38..45)
    cv.box34(3, 38, 26, 3, 4, "stone", seed=83, grain="stone")
    # Glowing ash-pit draft slot in lower stone base (x=12..19, y=42..44)
    cv.fill_rect(12, 42, 8, 2, cv.c("kuro", 0))
    cv.hline(14, 17, 43, cv.c("orange", 4))
    cv.set_px(15, 43, cv.c("yellow", 5))

    # Cylindrical Red-Brick Alchemical Tower Body (cx=16, rx=10, y=15..39)
    for y in range(15, 40):
        row = (y - 15) // 3
        for dx in range(-10, 11):
            x = 16 + dx
            bot_curve = int(round(2.2 * math.sqrt(max(0.0, 1.0 - (dx / 10.0) ** 2)))) if y == 39 else 0
            for ey in range(y, y + bot_curve + 1):
                if abs(dx) == 10 or (y == 39 and ey == y + bot_curve):
                    cv.set_px(x, ey, cv.c("brick", 0))
                else:
                    # Staggered brick mortar courses
                    mortar = ((ey - 15) % 3 == 0) or ((dx + 10 + (row % 2) * 3) % 5 == 0)
                    u = dx / 10.0
                    base_idx = 5 if u < -0.35 else (4 if u < 0.25 else (3 if u < 0.65 else 2))
                    if mortar:
                        base_idx = max(1, base_idx - 2)
                    cv.set_px(x, ey, cv.c("brick", base_idx))

    # Riveted Brass Reinforcement Bands around brick tower (y=17, y=34)
    for by in (17, 34):
        for dx in range(-10, 11):
            x = 16 + dx
            drop = int(round(2.0 * math.sqrt(max(0.0, 1.0 - (dx / 10.0) ** 2))))
            py = by + drop
            cv.set_px(x, py + 1, cv.c("cha", 0))
            cv.set_px(x, py, cv.c("yellow", 4 if dx < 2 else 3))
            if dx % 4 == 0 and abs(dx) < 9:
                cv.set_px(x, py, cv.c("yellow", 5))

    # Domed Brick & Hammered-Copper Upper Crown (cx=16, y=8..16)
    for y in range(8, 16):
        t = (16 - y) / 8.0
        rx_d = int(round(10.0 * math.sqrt(max(0.05, 1.0 - t * t * 0.72))))
        for dx in range(-rx_d, rx_d + 1):
            x = 16 + dx
            if abs(dx) == rx_d or y == 8:
                cv.set_px(x, y, cv.c("cha", 0))
            else:
                u = dx / max(1.0, float(rx_d))
                rmp = "orange" if y <= 11 else "brick"
                idx = 5 if u < -0.3 else (4 if u < 0.25 else 2)
                cv.set_px(x, y, cv.c(rmp, idx))

    # Riveted Copper Chimney Stack with 3/4 Open Top Mouth & Warm Ember Glow (cx=16, rx=4, y=1..9)
    cv.cylinder34(16, 2, 4, 2, 7, "orange", rim_ramp="yellow", seed=91)
    # Dark soot mouth with glowing orange ember heat inside chimney!
    cv.fill_ellipse(16, 2, 2.6, 1.1, cv.c("kuro", 0))
    cv.set_px(16, 2, cv.c("orange", 4))
    cv.set_px(15, 2, cv.c("red", 3))

    # Arched Brass & Iron Fire-Observation Window on Tower Front (x=11..21, y=21..33)
    for y in range(21, 34):
        arch_narrow = 2 if y == 21 else (1 if y == 22 else 0)
        lx, rx = 11 + arch_narrow, 21 - arch_narrow
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y in (21, 33):
                cv.set_px(x, y, cv.c("yellow", 4 if (x < 17 and y < 30) else 2))
            else:
                cv.set_px(x, y, cv.c("red", 1))
    # Roaring layered alchemical fire + glowing philosophical egg vessel inside window!
    cv.fill_rect(13, 24, 6, 8, cv.c("red", 3))
    cv.flame(16, 32, 8, "orange", "yellow")
    cv.set_px(16, 29, cv.c("white", 6))
    cv.set_px(15, 30, cv.c("white", 6))
    # Vertical dark-iron protective bars across fire window
    for bx in (14, 18):
        cv.vline(bx, 23, 32, cv.c("kuro", 1))

    # Protruding 3/4 Stone & Brass Crucible Shelf on left-front (x=2..11, y=30..35)
    cv.box34(2, 30, 9, 3, 2, "stone", seed=97, grain="stone")
    # Glowing hot clay crucible with molten gold on the shelf (x=4..8, y=27..31)
    cv.cylinder34(6, 28, 2, 1, 3, "cha", rim_ramp="cha", liquid_ramp="yellow", seed=12)
    cv.set_px(6, 28, cv.c("white", 6))
    # Wrought-iron crucible tongs leaning at right (x=25..28, y=31..43)
    cv.line(26, 31, 27, 43, cv.c("kuro", 0))
    cv.line(25, 31, 26, 43, cv.c("steel", 4))
    cv.set_px(25, 30, cv.c("steel", 5))
    cv.set_px(27, 30, cv.c("steel", 3))
    return cv


# ---------------------------------------------------------------------------
# Metadata & Entrypoint
# ---------------------------------------------------------------------------

SPEC_BUILDERS = [
    (
        {
            "id": "abi-ogv2-copper-alembic-distiller",
            "name": "나선 냉각관 구리 증류기 실험대",
            "desc": "망치질한 구리 증류솥과 나선형 냉각관, 청록 플라스크를 갖춘 증류 실험대",
            "w": 3,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "alchemy",
            "category_ko": "연금술",
            "use": ["search"],
            "tags": ["연금술", "증류기", "구리솥", "실험대", "플라스크"],
        },
        build_copper_alembic_distiller,
    ),
    (
        {
            "id": "abi-ogv2-bubbling-ruby-cauldron",
            "name": "루비빛 영약 끓는 무쇠 가마솥",
            "desc": "달아오른 숯불 화덕 위에서 루비빛 영약 거품이 보글거리는 둥근 무쇠 가마솥",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "low_furniture",
            "category": "alchemy",
            "category_ko": "연금술",
            "use": ["open"],
            "tags": ["연금술", "가마솥", "영약", "무쇠솥", "화덕"],
        },
        build_bubbling_ruby_cauldron,
    ),
    (
        {
            "id": "abi-ogv2-apothecary-herb-drawer-wall",
            "name": "백자 약단지와 다칸 약재 서랍장",
            "desc": "청화백자 약단지가 줄지어 놓인 상단 선반과 황동 손잡이 다칸 약재 서랍장",
            "w": 3,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "wall",
            "gate_kind": "tall_furniture",
            "category": "alchemy",
            "category_ko": "연금술",
            "use": ["search"],
            "tags": ["약재장", "서랍장", "백자단지", "연금술", "약방"],
        },
        build_apothecary_herb_drawer_wall,
    ),
    (
        {
            "id": "abi-ogv2-glowing-elixir-display-case",
            "name": "적청금 비약병 발광 유리 진열장",
            "desc": "붉고 푸른 황금빛 비약 유리병들이 은은하게 빛나는 마호가니 유리 진열장",
            "w": 3,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "wall",
            "gate_kind": "tall_furniture",
            "category": "alchemy",
            "category_ko": "연금술",
            "use": ["search"],
            "tags": ["진열장", "비약병", "포션", "연금술", "유리장"],
        },
        build_glowing_elixir_display_case,
    ),
    (
        {
            "id": "abi-ogv2-alchemist-mortar-scale-bench",
            "name": "옥 약절구와 황동 천칭 조제 작업대",
            "desc": "푸른 옥 약절구와 양팔 황동 천칭, 시험관 꽂이가 놓인 약제 조제 작업대",
            "w": 3,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "low_furniture",
            "category": "alchemy",
            "category_ko": "연금술",
            "use": ["search"],
            "tags": ["약절구", "황동천칭", "조제대", "시험관", "연금술"],
        },
        build_alchemist_mortar_scale_bench,
    ),
    (
        {
            "id": "abi-ogv2-herb-drying-ceiling-rack",
            "name": "라벤더와 발광버섯 약초 건조걸이",
            "desc": "보랏빛 라벤더와 붉은 독초, 청록 발광버섯 다발을 매단 삼나무 건조걸이",
            "w": 3,
            "total_h": 2,
            "h": 0,
            "up": 32,
            "kind": "hang",
            "gate_kind": "wall_mounted",
            "category": "alchemy",
            "category_ko": "연금술",
            "use": [],
            "tags": ["약초", "건조걸이", "발광버섯", "라벤더", "연금술"],
        },
        build_herb_drying_ceiling_rack,
    ),
    (
        {
            "id": "abi-ogv2-arcane-enchants-rune-table",
            "name": "은빛 룬 각인판 마법부여 작업대",
            "desc": "청록빛 마법진 석판과 떠오른 마력석, 은 끌이 놓인 마법부여 작업대",
            "w": 3,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "low_furniture",
            "category": "magic",
            "category_ko": "마법",
            "use": ["read"],
            "tags": ["마법부여", "룬석판", "마력석", "마법진", "작업대"],
        },
        build_arcane_enchants_rune_table,
    ),
    (
        {
            "id": "abi-ogv2-brass-celestial-armillary",
            "name": "다중 황동 궤도 고리 대형 혼천의",
            "desc": "조각된 석재 받침 위 황금 태양핵과 푸른 천구를 감싼 다중 황동 혼천의",
            "w": 2,
            "total_h": 3,
            "h": 1,
            "up": 32,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "magic",
            "category_ko": "마법",
            "use": ["read"],
            "tags": ["혼천의", "천구의", "황동고리", "마법기구", "성좌"],
        },
        build_brass_celestial_armillary,
    ),
    (
        {
            "id": "abi-ogv2-grimoire-pedestal-open",
            "name": "보석 장정 고대 마도서 독서대",
            "desc": "금장 경첩과 보석 장식 고대 마도서가 펼쳐진 어두운 참나무 독서대",
            "w": 1,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "magic",
            "category_ko": "마법",
            "use": ["read"],
            "tags": ["마도서", "독서대", "마법서", "고서", "마법"],
        },
        build_grimoire_pedestal_open,
    ),
    (
        {
            "id": "abi-ogv2-scroll-cubby-arch-shelf",
            "name": "봉인 양피지 격자 두루마리 서가",
            "desc": "적청금 리본으로 묶은 양피지 두루마리가 빼곡한 아치형 격자 서가",
            "w": 3,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "wall",
            "gate_kind": "tall_furniture",
            "category": "library",
            "category_ko": "서재",
            "use": ["read", "search"],
            "tags": ["서가", "두루마리", "양피지", "서재", "보관장"],
        },
        build_scroll_cubby_arch_shelf,
    ),
    (
        {
            "id": "abi-ogv2-crystal-scrying-orb-table",
            "name": "성운 감도는 예언 수정구 벨벳 원탁",
            "desc": "별무늬 남색 벨벳 식탁보 위 황동 발톱 받침에 놓인 예언 수정구 원탁",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "low_furniture",
            "category": "magic",
            "category_ko": "마법",
            "use": ["read"],
            "tags": ["수정구", "예언", "점성술", "벨벳원탁", "마법"],
        },
        build_crystal_scrying_orb_table,
    ),
    (
        {
            "id": "abi-ogv2-mana-battery-glass-tank",
            "name": "청색 에테르 결정 황동 유리 수조",
            "desc": "리벳 박힌 황동 덮개와 압력계 사이 푸른 마력 결정이 떠 있는 유리 수조",
            "w": 2,
            "total_h": 3,
            "h": 1,
            "up": 32,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "magic",
            "category_ko": "마법",
            "use": ["search"],
            "tags": ["마력수조", "에테르결정", "마법공학", "유리수조", "마법"],
        },
        build_mana_battery_glass_tank,
    ),
    (
        {
            "id": "abi-ogv2-homunculus-specimen-shelf",
            "name": "정령핵과 용비늘 유리 표본 선반장",
            "desc": "빛나는 정령핵과 붉은 용비늘, 산호 표본 유리병을 진열한 이단 선반장",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "wall",
            "gate_kind": "tall_furniture",
            "category": "alchemy",
            "category_ko": "연금술",
            "use": ["search"],
            "tags": ["표본장", "정령핵", "용비늘", "유리종", "연금술"],
        },
        build_homunculus_specimen_shelf,
    ),
    (
        {
            "id": "abi-ogv2-star-chart-easel-board",
            "name": "남색 별자리 성도 삼각 목재 이젤",
            "desc": "황금 별자리 선이 그려진 남색 성도 액자와 황동 컴퍼스를 받친 목재 이젤",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "magic",
            "category_ko": "마법",
            "use": ["read"],
            "tags": ["성도", "별자리", "이젤", "점성술", "마법"],
        },
        build_star_chart_easel_board,
    ),
    (
        {
            "id": "abi-ogv2-wizard-arched-bookcase",
            "name": "사다리 달린 아치형 마법 대서가",
            "desc": "다채로운 가죽 장정 마법서와 황동 이동식 사다리, 천구의가 있는 대서가",
            "w": 3,
            "total_h": 3,
            "h": 1,
            "up": 32,
            "kind": "wall",
            "gate_kind": "tall_furniture",
            "category": "library",
            "category_ko": "서재",
            "use": ["read", "search"],
            "tags": ["대서가", "마법서장", "책장", "사다리", "서재"],
        },
        build_wizard_arched_bookcase,
    ),
    (
        {
            "id": "abi-ogv2-rune-chalk-study-rug",
            "name": "금빛 기하학 연성진 원형 연구 깔개",
            "desc": "짙은 남색과 청록 직물 위에 금빛 기하학 연성진을 수놓은 원형 연구 깔개",
            "w": 3,
            "total_h": 3,
            "h": 3,
            "up": 0,
            "kind": "flat",
            "gate_kind": "other",
            "category": "rug",
            "category_ko": "깔개",
            "use": ["walk"],
            "tags": ["깔개", "양탄자", "연성진", "마법진", "연구실"],
        },
        build_rune_chalk_study_rug,
    ),
    (
        {
            "id": "abi-ogv2-gem-cutting-loupe-desk",
            "name": "루비와 사파이어 원석 보석세공대",
            "desc": "황동 연마 휠과 확대경 암, 깎아낸 루비와 사파이어가 놓인 보석세공대",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "low_furniture",
            "category": "alchemy",
            "category_ko": "연금술",
            "use": ["search"],
            "tags": ["보석세공", "원석", "연마대", "확대경", "연금술"],
        },
        build_gem_cutting_loupe_desk,
    ),
    (
        {
            "id": "abi-ogv2-alchemical-furnace-athanor",
            "name": "불꽃 관측창 벽돌 연금술 아타노르",
            "desc": "주황빛 불꽃이 타오르는 아치형 화구와 구리 굴뚝을 갖춘 벽돌 연금술 화로",
            "w": 2,
            "total_h": 3,
            "h": 1,
            "up": 32,
            "kind": "wall",
            "gate_kind": "structure",
            "category": "alchemy",
            "category_ko": "연금술",
            "use": ["light"],
            "tags": ["아타노르", "연금술화로", "용광로", "도가니", "연금술"],
        },
        build_alchemical_furnace_athanor,
    ),
]


def main() -> None:
    ramps, allowed_rgb, _ = load_ramps("fable-city.json")
    items: list[dict] = []
    reports: list[dict] = []
    seen_descs: set[str] = set()
    required_keys = {
        "id", "name", "desc", "w", "total_h", "h", "up",
        "kind", "gate_kind", "category", "category_ko", "use", "tags",
    }

    for meta, builder in SPEC_BUILDERS:
        if set(meta.keys()) != required_keys:
            raise RuntimeError(f"Key mismatch on {meta.get('id')}: {set(meta.keys()) ^ required_keys}")
        if meta["desc"] in seen_descs:
            raise RuntimeError(f"Duplicate desc on {meta['id']}: {meta['desc']}")
        seen_descs.add(meta["desc"])

        cv = builder(ramps)
        if cv.w != meta["w"] * 16 or cv.h != meta["total_h"] * 16:
            raise RuntimeError(f"Dimension mismatch on {meta['id']}: {(cv.w, cv.h)}")

        rep = save_and_verify(cv, PIECES_DIR, meta["id"], allowed_rgb, min_colors=8)
        items.append(meta)
        reports.append(rep)
        print(
            f"[OK] {rep['id']:<40} {rep['width']:>2}x{rep['height']:<2} "
            f"colors={rep['colors']:>2} sha={rep['sha']}"
        )

    validate_worker_meta(items, 18, "atlas_biome_interior")
    OUT_TRACK.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n[W03 PASS] Generated & verified {len(items)} sprites -> {META_PATH}")


if __name__ == "__main__":
    main()
