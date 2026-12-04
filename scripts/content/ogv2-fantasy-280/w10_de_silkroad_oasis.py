#!/usr/bin/env python3
"""Worker W10 — Fantasy Prop Expansion (`fantasy-ogv2-280`, Track 3A: `desert_east`).

Generates 20 Carbon-grade 1x pixel-art sprites for Silk Road Bazaar, Oasis Palace &
Pyramid Relics locked strictly to `fable-city.json`, plus `meta_w10.json`.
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
    Color,
    h2d,
    load_ramps,
    save_and_verify,
    validate_worker_meta,
)

OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-280" / "track3-desert"
PIECES_DIR = OUT_DIR / "pieces"
META_PATH = OUT_DIR / "meta_w10.json"


def ring_ellipse(cv: Canvas, cx: float, cy: float, rx: float, ry: float, thick: float, col: Color) -> None:
    rxi = max(0.2, rx - thick)
    ryi = max(0.2, ry - thick)
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(cv.w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(cv.h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            do = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            di = ((x - cx) / rxi) ** 2 + ((y - cy) / ryi) ** 2
            if do <= 1.0 and di >= 1.0:
                cv.set_px(x, y, col)


def soft_outline(cv: Canvas, dark_col: Color, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
    xa = max(0, x0)
    ya = max(0, y0)
    xb = cv.w - 1 if x1 is None else min(cv.w - 1, x1)
    yb = cv.h - 1 if y1 is None else min(cv.h - 1, y1)
    marks: list[tuple[int, int]] = []
    for y in range(ya, yb + 1):
        for x in range(xa, xb + 1):
            if cv.get_px(x, y)[3] == 0:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if xa <= nx <= xb and ya <= ny <= yb and cv.get_px(nx, ny)[3] == 255:
                        marks.append((x, y))
                        break
    for x, y in marks:
        cv.set_px(x, y, dark_col)


# ---------------------------------------------------------------------------
# 1. de-ogv2-magic-carpet-merchant-stall (48x48, 3x3)
# ---------------------------------------------------------------------------
def draw_magic_carpet_merchant_stall(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 3, ramps)
    cv.rect_shadow(4, 40, 40, 6, "pavement")

    # Back & side cedar frame posts + shaded interior under eaves
    cv.fill_rect(6, 11, 36, 6, cv.c("darkwood", 1))
    for px_x in (4, 42):
        cv.fill_rect(px_x, 9, 3, 35, cv.c("wood", 0))
        cv.fill_rect(px_x + 1, 10, 1, 33, cv.c("cedar", 3))
    cv.hline(4, 44, 14, cv.c("wood", 1))
    cv.hline(4, 44, 15, cv.c("cedar", 4))

    # Hanging Persian Carpet Left (crimson + gold + lapis medallion)
    cv.fill_rect(7, 15, 16, 20, cv.c("red", 0))
    cv.fill_rect(8, 16, 14, 18, cv.c("red", 2))
    cv.fill_rect(9, 17, 12, 16, cv.c("navy", 2))
    cv.fill_rect(10, 18, 10, 14, cv.c("red", 3))
    # Central medallion
    cv.fill_ellipse(14.5, 24.5, 3.8, 4.8, cv.c("yellow", 3))
    cv.fill_ellipse(14.5, 24.5, 2.5, 3.2, cv.c("teal", 3))
    cv.set_px(14, 24, cv.c("yellow", 5))
    cv.set_px(15, 24, cv.c("white", 5))
    for cx_c, cy_c in ((10, 18), (19, 18), (10, 31), (19, 31)):
        cv.set_px(cx_c, cy_c, cv.c("yellow", 4))
    for x in range(8, 22, 2):
        cv.set_px(x, 34, cv.c("cream", 5))

    # Hanging Persian Carpet Right (lapis + turquoise + gold geometric)
    cv.fill_rect(25, 15, 16, 20, cv.c("navy", 0))
    cv.fill_rect(26, 16, 14, 18, cv.c("blue", 2))
    cv.fill_rect(27, 17, 12, 16, cv.c("yellow", 3))
    cv.fill_rect(28, 18, 10, 14, cv.c("blue", 3))
    for dy, y in enumerate(range(20, 30, 3)):
        cv.hline(30, 35, y, cv.c("teal", 4) if dy % 2 == 0 else cv.c("red", 3))
        cv.set_px(32, y, cv.c("yellow", 5))
        cv.set_px(33, y, cv.c("cream", 6))
    for x in range(26, 40, 2):
        cv.set_px(x, 34, cv.c("yellow", 4))

    # Foreground 3/4 cedar display platform
    cv.box34(5, 32, 38, 6, 6, "cedar", grain="wood", seed=11)

    # Stacked folded rugs on platform left (3/4 top + front folds)
    cv.box34(7, 29, 13, 4, 4, "red", grain="dark", seed=3)
    cv.hline(9, 18, 30, cv.c("yellow", 4))
    cv.hline(10, 17, 31, cv.c("teal", 4))
    cv.box34(8, 26, 11, 3, 3, "teal", grain="dark", seed=5)
    cv.hline(10, 17, 27, cv.c("yellow", 5))

    # Stacked folded & rolled rugs on platform right
    cv.box34(22, 29, 13, 4, 4, "orange", grain="dark", seed=9)
    cv.hline(24, 33, 30, cv.c("navy", 2))
    cv.hline(25, 32, 31, cv.c("cream", 5))
    # Leaning rolled magic carpets at front-right with spiral ends
    for rx0, ry0, rcol in ((35, 24, "maple"), (38, 26, "blue")):
        cv.line(rx0, ry0, rx0 + 3, ry0 + 14, cv.c(rcol, 0), thick=3)
        cv.line(rx0, ry0, rx0 + 3, ry0 + 14, cv.c(rcol, 3), thick=2)
        cv.line(rx0, ry0 + 4, rx0 + 2, ry0 + 6, cv.c("yellow", 4))
        cv.fill_ellipse(rx0, ry0, 2.0, 1.5, cv.c("cream", 5))
        cv.set_px(rx0, ry0, cv.c(rcol, 2))

    # Sloped 3/4 tasseled crimson-and-gold canopy at top
    for y in range(2, 11):
        inset = (10 - y) // 2
        xa, xb = 3 + inset, 44 - inset
        for x in range(xa, xb + 1):
            stripe = ((x - xa) // 4) % 3
            if x in (xa, xb) or y == 2:
                col = cv.c("red", 0)
            elif stripe == 0:
                col = cv.c("red", 4 if y < 7 else 3)
            elif stripe == 1:
                col = cv.c("maple", 3 if y < 7 else 2)
            else:
                col = cv.c("yellow", 4 if y < 7 else 3)
            cv.set_px(x, y, col)
    # Scalloped valance & gold tassels
    for x in range(3, 45):
        drop = 2 if (x % 4) in (1, 2) else 1
        for dy in range(drop + 1):
            cv.set_px(x, 11 + dy, cv.c("red", 2 if dy < drop else 0))
        if x % 4 == 2:
            cv.set_px(x, 14, cv.c("yellow", 4))
            cv.set_px(x, 15, cv.c("yellow", 3))
    cv.hline(4, 43, 10, cv.c("yellow", 4))
    # Brass corner finials anchored on roof ridge corners
    for fx in (7, 40):
        cv.set_px(fx, 1, cv.c("yellow", 5))
        cv.set_px(fx, 2, cv.c("orange", 3))
    return cv


# ---------------------------------------------------------------------------
# 2. de-ogv2-brass-lamp-lantern-stall (48x48, 3x3)
# ---------------------------------------------------------------------------
def draw_brass_lamp_lantern_stall(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 3, ramps)
    cv.rect_shadow(4, 40, 40, 6, "pavement")

    # Back dark backdrop & side posts
    cv.fill_rect(6, 13, 36, 16, cv.c("darkwood", 1))
    for px_x in (4, 42):
        cv.fill_rect(px_x, 10, 3, 34, cv.c("wood", 0))
        cv.fill_rect(px_x + 1, 11, 1, 32, cv.c("cedar", 4))

    # Hanging stained-glass mosaic lanterns (4 lanterns at staggered heights)
    lanterns = [
        (11, 14, 5, "pink", "red"),
        (19, 13, 6, "teal", "glass"),
        (29, 14, 6, "yellow", "orange"),
        (37, 13, 5, "blue", "glass"),
    ]
    for lx, ly, lh, g1, g2 in lanterns:
        cv.vline(lx, 12, ly, cv.c("yellow", 2))
        cv.hline(lx - 1, lx + 1, ly, cv.c("yellow", 4))
        cv.fill_ellipse(lx, ly + lh // 2 + 1, 2.6, lh / 2.0, cv.c("ink", 0))
        cv.fill_ellipse(lx, ly + lh // 2 + 1, 1.9, max(1.5, lh / 2.0 - 0.7), cv.c(g1, 4))
        cv.set_px(lx, ly + lh // 2 + 1, cv.c("yellow", 5))
        cv.set_px(lx - 1, ly + lh // 2, cv.c(g2, 5))
        cv.hline(lx - 1, lx + 1, ly + lh + 1, cv.c("yellow", 3))
        cv.set_px(lx, ly + lh + 2, cv.c("orange", 3))

    # 3/4 Counter booth with arched lower niche
    cv.box34(4, 28, 40, 7, 10, "cedar", grain="wood", seed=21)
    # Burgundy & gold table runner across counter top & front
    cv.fill_rect(7, 29, 34, 5, cv.c("maple", 2))
    cv.hline(7, 40, 29, cv.c("yellow", 3))
    cv.hline(7, 40, 33, cv.c("yellow", 4))
    # Front central runner flap + arched shelf holding extra brass ewers
    cv.fill_rect(14, 36, 20, 7, cv.c("darkwood", 0))
    cv.hline(14, 33, 36, cv.c("cedar", 2))
    for ex in (18, 24, 30):
        cv.fill_ellipse(ex, 40.5, 2.0, 2.2, cv.c("orange", 3))
        cv.set_px(ex, 38, cv.c("yellow", 4))
        cv.set_px(ex - 1, 40, cv.c("yellow", 5))

    # Three gleaming golden genie oil lamps on counter top (y=24..32)
    for gx, gy in ((11, 29), (22, 30), (32, 29)):
        # Lamp pedestal
        cv.hline(gx - 1, gx + 2, gy + 2, cv.c("orange", 2))
        # Boat-shaped oil body
        cv.fill_ellipse(gx + 0.5, gy, 3.2, 1.8, cv.c("yellow", 3))
        cv.hline(gx - 1, gx + 2, gy - 1, cv.c("yellow", 4))
        cv.set_px(gx, gy - 2, cv.c("yellow", 5))
        # Long curved genie spout to left
        cv.line(gx - 2, gy, gx - 5, gy - 2, cv.c("yellow", 4))
        cv.set_px(gx - 5, gy - 2, cv.c("yellow", 5))
        # Loop handle at right
        cv.set_px(gx + 4, gy - 1, cv.c("orange", 3))
        cv.set_px(gx + 4, gy, cv.c("yellow", 3))

    # Tall hammered brass ewer on right end of counter
    cv.fill_ellipse(39, 29, 2.5, 3.0, cv.c("orange", 3))
    cv.fill_ellipse(38.5, 28.5, 1.6, 2.2, cv.c("yellow", 4))
    cv.vline(39, 24, 26, cv.c("yellow", 4))
    cv.set_px(39, 23, cv.c("yellow", 5))
    cv.line(37, 27, 36, 25, cv.c("yellow", 5))

    # Striped desert awning roof (cream + turquoise + gold)
    for y in range(2, 11):
        inset = (10 - y) // 2
        xa, xb = 3 + inset, 44 - inset
        for x in range(xa, xb + 1):
            band = ((x - xa) // 4) % 2
            if x in (xa, xb) or y == 2:
                col = cv.c("teal", 0)
            elif band == 0:
                col = cv.c("cream", 5 if y < 7 else 4)
            else:
                col = cv.c("teal", 4 if y < 7 else 3)
            cv.set_px(x, y, col)
    cv.hline(3, 44, 11, cv.c("yellow", 3))
    for x in range(3, 45):
        cv.set_px(x, 12, cv.c("teal", 1) if x % 2 == 0 else cv.c("yellow", 4))
    return cv


# ---------------------------------------------------------------------------
# 3. de-ogv2-jeweled-hookah-cushion-lounge (48x32, 3x2)
# ---------------------------------------------------------------------------
def draw_jeweled_hookah_cushion_lounge(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(3, 24, 42, 6, "pavement")

    # Woven kilim rug in 3/4 view (x=3..44, y=9..28)
    cv.fill_rect(3, 9, 42, 20, cv.c("navy", 0))
    cv.fill_rect(4, 10, 40, 18, cv.c("navy", 2))
    cv.fill_rect(6, 11, 36, 16, cv.c("yellow", 3))
    cv.fill_rect(7, 12, 34, 14, cv.c("red", 2))
    # Rug kilim geometric diamonds
    for dx in (13, 24, 35):
        cv.fill_ellipse(dx, 19, 3.2, 2.2, cv.c("teal", 3))
        cv.set_px(dx, 19, cv.c("yellow", 5))
    # Cream rug fringes left & right
    for y in range(10, 28, 2):
        cv.set_px(2, y, cv.c("cream", 5))
        cv.set_px(45, y, cv.c("cream", 4))

    # Back-left plump crimson silk cushion
    cv.fill_ellipse(12, 11, 6.2, 4.2, cv.c("red", 0))
    cv.fill_ellipse(12, 10.5, 5.4, 3.3, cv.c("red", 3))
    cv.fill_ellipse(11.5, 9.5, 3.8, 2.0, cv.c("red", 4))
    cv.hline(8, 16, 11, cv.c("yellow", 4))
    cv.set_px(6, 11, cv.c("yellow", 5))
    cv.set_px(18, 11, cv.c("yellow", 4))

    # Back-right plump teal silk cushion
    cv.fill_ellipse(35, 11, 6.2, 4.2, cv.c("teal", 0))
    cv.fill_ellipse(35, 10.5, 5.4, 3.3, cv.c("teal", 3))
    cv.fill_ellipse(34.5, 9.5, 3.8, 2.0, cv.c("teal", 4))
    cv.hline(31, 39, 11, cv.c("yellow", 4))
    cv.set_px(29, 11, cv.c("yellow", 5))
    cv.set_px(41, 11, cv.c("yellow", 4))

    # Front-left sapphire pouf cushion
    cv.fill_ellipse(10, 22, 5.2, 3.8, cv.c("blue", 0))
    cv.fill_ellipse(10, 21.3, 4.4, 2.9, cv.c("blue", 3))
    cv.fill_ellipse(9.5, 20.5, 3.0, 1.8, cv.c("blue", 4))
    cv.set_px(10, 21, cv.c("yellow", 5))

    # Front-right rose-burgundy pouf cushion
    cv.fill_ellipse(37, 22, 5.2, 3.8, cv.c("maple", 0))
    cv.fill_ellipse(37, 21.3, 4.4, 2.9, cv.c("pink", 3))
    cv.fill_ellipse(36.5, 20.5, 3.0, 1.8, cv.c("pink", 4))
    cv.set_px(37, 21, cv.c("yellow", 5))

    # Low octagonal engraved brass tea table (center-right)
    cv.fill_ellipse(26.5, 23.5, 5.5, 2.8, cv.c("wood", 0))
    cv.fill_ellipse(26, 20.5, 5.8, 3.2, cv.c("orange", 2))
    cv.fill_ellipse(26, 20.0, 5.0, 2.6, cv.c("yellow", 4))
    cv.set_px(25, 19, cv.c("yellow", 5))
    # Two tiny mint tea glasses on brass tray
    cv.fill_rect(23, 18, 2, 3, cv.c("glass", 5))
    cv.set_px(23, 18, cv.c("white", 6))
    cv.fill_rect(28, 18, 2, 3, cv.c("teal", 4))
    cv.set_px(28, 18, cv.c("white", 6))

    # Tall turquoise-glass & gold hookah (x=16..23, y=2..23)
    # Bell-shaped turquoise glass base
    cv.fill_poly([(18, 14), (21, 14), (23, 21), (16, 21)], cv.c("teal", 0))
    cv.fill_poly([(18.5, 15), (20.5, 15), (22, 20.5), (17, 20.5)], cv.c("teal", 3))
    cv.hline(17, 21, 21, cv.c("yellow", 3))
    cv.vline(18, 16, 19, cv.c("glass", 6))
    cv.set_px(20, 18, cv.c("yellow", 4))
    # Ornate golden stem & tray
    cv.vline(19, 5, 14, cv.c("orange", 2))
    cv.vline(20, 5, 14, cv.c("yellow", 4))
    cv.hline(17, 22, 7, cv.c("yellow", 4))
    cv.hline(18, 21, 10, cv.c("yellow", 5))
    # Top clay/gold ember bowl with glowing coal
    cv.fill_rect(18, 3, 4, 3, cv.c("brick", 3))
    cv.hline(18, 21, 2, cv.c("red", 4))
    cv.set_px(19, 2, cv.c("yellow", 5))
    # Coiled crimson-and-gold hose draping toward left cushion
    hose_pts = [(18, 12), (16, 14), (15, 17), (16, 23), (14, 24), (12, 22)]
    for i in range(len(hose_pts) - 1):
        cv.line(hose_pts[i][0], hose_pts[i][1], hose_pts[i + 1][0], hose_pts[i + 1][1], cv.c("red", 2))
    cv.set_px(15, 17, cv.c("yellow", 4))
    cv.line(12, 22, 11, 20, cv.c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 4. de-ogv2-turquoise-tile-dome-well (32x48, 2x3)
# ---------------------------------------------------------------------------
def draw_turquoise_tile_dome_well(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(15.5, 42.0, 13.5, 4.2, "pavement")

    # Circular sandstone base step
    cv.fill_ellipse(15.5, 41.0, 13.0, 4.2, cv.c("stone", 0))
    cv.fill_ellipse(15.5, 40.3, 12.2, 3.6, cv.c("cream", 3))

    # 3/4 Cylindrical sandstone well curb + oasis water inside
    cv.cylinder34(15, 30, 10, 4, 10, "cream", rim_ramp="cream", liquid_ramp="teal", seed=33)
    # Stone block mortar lines on well wall
    for y in (34, 38):
        for dx in range(-9, 10):
            drop = int(round(3.0 * math.sqrt(max(0.0, 1.0 - (dx / 10.0) ** 2))))
            if y + drop < 41:
                cv.set_px(15 + dx, y + drop, cv.c("stone", 2))
    # Shimmering water highlights inside well mouth
    cv.hline(12, 16, 30, cv.c("glass", 6))
    cv.hline(14, 18, 31, cv.c("teal", 4))

    # Twin carved sandstone pillars rising from curb
    for px_x in (5, 23):
        cv.fill_rect(px_x, 15, 4, 16, cv.c("stone", 0))
        cv.fill_rect(px_x + 1, 16, 2, 14, cv.c("cream", 4))
        cv.vline(px_x + 1, 16, 29, cv.c("cream", 5))
        cv.hline(px_x, px_x + 3, 16, cv.c("teal", 3))
        cv.hline(px_x, px_x + 3, 28, cv.c("yellow", 3))

    # Crossbeam, brass pulley & bucket rope
    cv.hline(8, 23, 17, cv.c("wood", 1))
    cv.hline(8, 23, 18, cv.c("cedar", 3))
    cv.fill_ellipse(15, 19, 2.2, 2.2, cv.c("orange", 2))
    cv.set_px(15, 19, cv.c("yellow", 5))
    cv.vline(15, 21, 30, cv.c("straw", 4))

    # Lapis & sandstone arch band (y=12..16)
    cv.fill_rect(4, 12, 24, 5, cv.c("blue", 0))
    cv.fill_rect(5, 13, 22, 3, cv.c("blue", 3))
    for x in range(6, 26, 3):
        cv.set_px(x, 14, cv.c("yellow", 4))
    # Pointed arch cutout underneath
    cv.fill_poly([(9, 16), (15, 13), (21, 16)], cv.c("darkwood", 1))

    # Glazed turquoise-tile 3/4 dome arch crown (y=3..12)
    for dy in range(10):
        y = 12 - dy
        hw = int(round(11.5 * math.sqrt(max(0.0, 1.0 - (dy / 10.2) ** 2))))
        for dx in range(-hw, hw + 1):
            x = 15 + dx
            if abs(dx) == hw or dy == 9:
                col = cv.c("teal", 0)
            else:
                u = dx / max(1.0, float(hw))
                idx = 5 if u < -0.35 else (4 if u < 0.15 else (3 if u < 0.55 else 2))
                # Glazed diamond tile pattern
                if (x + y) % 4 == 0 and idx < 5:
                    col = cv.c("glass", 5) if u < 0 else cv.c("blue", 3)
                else:
                    col = cv.c("teal", idx)
            cv.set_px(x, y, col)
    # Golden spire finial at dome apex
    cv.vline(15, 1, 3, cv.c("yellow", 4))
    cv.set_px(15, 1, cv.c("yellow", 5))
    cv.hline(14, 16, 3, cv.c("orange", 3))

    # Hammered copper water pitcher at front-right base (x=21..28, y=35..44)
    cv.fill_ellipse(24.5, 41.0, 3.2, 3.2, cv.c("brick", 0))
    cv.fill_ellipse(24.5, 41.0, 2.4, 2.4, cv.c("orange", 3))
    cv.set_px(23, 40, cv.c("orange", 5))
    cv.fill_rect(23, 36, 3, 3, cv.c("orange", 3))
    cv.hline(22, 26, 36, cv.c("yellow", 4))
    cv.line(26, 37, 28, 40, cv.c("orange", 2))
    return cv


# ---------------------------------------------------------------------------
# 5. de-ogv2-caravan-royal-howdah-litter (48x48, 3x3, foot_h=2)
# ---------------------------------------------------------------------------
def draw_caravan_royal_howdah_litter(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 3, ramps)
    cv.rect_shadow(6, 38, 36, 7, "pavement")

    # Back carrying pole (3/4 depth)
    cv.hline(3, 44, 29, cv.c("wood", 0))
    cv.hline(3, 44, 30, cv.c("cedar", 3))
    for gx in (3, 4, 43, 44):
        cv.set_px(gx, 29, cv.c("yellow", 4))
        cv.set_px(gx, 30, cv.c("orange", 3))

    # Carved resting legs under litter box
    for lx in (11, 35):
        cv.fill_rect(lx, 36, 3, 7, cv.c("wood", 0))
        cv.vline(lx + 1, 36, 41, cv.c("yellow", 3))
        cv.hline(lx, lx + 2, 42, cv.c("orange", 3))

    # Cozy shaded interior + silk cushions
    cv.fill_rect(12, 16, 24, 16, cv.c("maple", 0))
    cv.fill_ellipse(21, 28, 6.5, 3.0, cv.c("teal", 3))
    cv.fill_ellipse(20, 27.5, 4.5, 1.8, cv.c("teal", 4))
    cv.fill_ellipse(28, 27, 4.5, 2.8, cv.c("yellow", 4))
    cv.set_px(27, 26, cv.c("yellow", 5))

    # Gilded cedar palanquin base box (3/4)
    cv.box34(10, 29, 28, 4, 8, "cedar", grain="wood", seed=41)
    # Gold arabesque panel trim on front of litter
    cv.fill_rect(12, 34, 24, 4, cv.c("yellow", 2))
    for x in range(13, 35, 3):
        cv.set_px(x, 35, cv.c("yellow", 5))
        cv.set_px(x + 1, 36, cv.c("teal", 4))

    # Front carrying pole across lower body
    cv.hline(1, 46, 36, cv.c("wood", 0))
    cv.hline(1, 46, 37, cv.c("cedar", 4))
    cv.hline(1, 46, 38, cv.c("wood", 1))
    for gx in (1, 2, 45, 46):
        cv.vline(gx, 36, 38, cv.c("yellow", 4))

    # Four gilded corner columns + draped crimson silk curtains
    for cx_p in (11, 36):
        cv.vline(cx_p, 15, 29, cv.c("orange", 2))
        cv.vline(cx_p + 1, 15, 29, cv.c("yellow", 4))
    # Left tied-back crimson curtain
    cv.fill_poly([(12, 15), (20, 15), (16, 23), (18, 29), (12, 29)], cv.c("red", 2))
    cv.line(13, 16, 15, 23, cv.c("red", 4))
    cv.hline(12, 17, 23, cv.c("yellow", 4))
    # Right tied-back crimson curtain
    cv.fill_poly([(28, 15), (36, 15), (36, 29), (30, 29), (32, 23)], cv.c("red", 2))
    cv.line(34, 16, 32, 23, cv.c("red", 3))
    cv.hline(31, 36, 23, cv.c("yellow", 4))

    # 3/4 Domed crimson-and-gold canopy roof (y=3..16)
    for dy in range(11):
        y = 14 - dy
        hw = int(round(15.0 * math.sqrt(max(0.0, 1.0 - (dy / 11.5) ** 2))))
        for dx in range(-hw, hw + 1):
            x = 24 + dx
            if abs(dx) == hw or dy == 10:
                col = cv.c("red", 0)
            elif abs(dx) % 5 == 0:
                col = cv.c("yellow", 4 if dx <= 0 else 3)
            else:
                col = cv.c("red", 4 if dx < -3 else (3 if dx < 5 else 2))
            cv.set_px(x, y, col)
    # Eave cornice & gold tassels
    cv.hline(9, 39, 14, cv.c("yellow", 4))
    cv.hline(8, 40, 15, cv.c("red", 1))
    for x in range(10, 39, 3):
        cv.set_px(x, 16, cv.c("yellow", 5))
        cv.set_px(x, 17, cv.c("orange", 3))
    # Top brass lotus finial
    cv.vline(24, 1, 3, cv.c("yellow", 5))
    cv.hline(23, 25, 3, cv.c("yellow", 4))
    return cv


# ---------------------------------------------------------------------------
# 6. de-ogv2-terracotta-olive-amphora-cluster (32x32, 2x2)
# ---------------------------------------------------------------------------
def draw_terracotta_olive_amphora_cluster(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(15.5, 25.5, 13.0, 4.5, "pavement")

    # Woven reed mat in 3/4 perspective
    cv.fill_ellipse(15.5, 24.5, 12.5, 4.5, cv.c("straw", 0))
    cv.fill_ellipse(15.5, 24.0, 11.5, 3.7, cv.c("straw", 3))
    for y in range(21, 28):
        for x in range(5, 26):
            if cv.get_px(x, y) == cv.c("straw", 3) and (x + y) % 2 == 0:
                cv.set_px(x, y, cv.c("straw", 4))

    # 1) Back-left tall two-handled painted terracotta amphora (cx=10, y=3..24)
    for dy in range(19):
        y = 5 + dy
        t = dy / 18.0
        hw = int(round(1.8 + 3.8 * math.sin(math.pi * (t ** 0.85))))
        if dy < 3:
            hw = 2
        for dx in range(-hw, hw + 1):
            x = 10 + dx
            if abs(dx) == hw or dy == 18:
                col = cv.c("brick", 0)
            elif dy in (8, 12):
                col = cv.c("cream", 5 if dx <= 0 else 3)
            elif dy in (9, 10, 11):
                col = cv.c("ink", 1) if (x + dy) % 2 == 0 else cv.c("orange", 4 if dx <= 0 else 3)
            else:
                col = cv.c("brick", 5 if dx < -1 else (4 if dx <= 1 else 2))
            cv.set_px(x, y, col)
    # Amphora rim & twin loop handles
    cv.fill_ellipse(10, 4.5, 3.0, 1.3, cv.c("brick", 1))
    cv.fill_ellipse(10, 4.3, 2.0, 0.8, cv.c("cream", 4))
    cv.line(7, 6, 5, 9, cv.c("brick", 4))
    cv.line(5, 9, 6, 12, cv.c("brick", 2))
    cv.line(13, 6, 15, 9, cv.c("brick", 2))
    cv.line(15, 9, 14, 12, cv.c("brick", 1))

    # 2) Back-right linen-sealed wide olive jar (cx=21, y=7..25)
    for dy in range(16):
        y = 9 + dy
        hw = int(round(2.5 + 3.5 * math.sin(math.pi * (dy / 15.0))))
        for dx in range(-hw, hw + 1):
            x = 21 + dx
            if abs(dx) == hw or dy == 15:
                col = cv.c("aka", 0)
            elif dy in (6, 7):
                col = cv.c("teal", 3 if dx > 0 else 4)
            else:
                col = cv.c("orange", 4 if dx < 0 else (3 if dx < 2 else 1))
            cv.set_px(x, y, col)
    # Cream linen cloth seal & crimson cord
    cv.fill_ellipse(21, 8.0, 3.5, 1.8, cv.c("cream", 5))
    cv.hline(18, 24, 9, cv.c("red", 3))

    # 3) Front-center open terracotta olive pot (cx=15, y=14..28)
    cv.cylinder34(15, 16, 5, 2, 10, "brick", rim_ramp="orange", liquid_ramp="foliage", seed=7)
    cv.hline(11, 19, 21, cv.c("cream", 4))
    # Individual green olives peeking at rim
    for ox, oy in ((13, 16), (15, 15), (17, 16), (14, 17)):
        cv.set_px(ox, oy, cv.c("foliage", 5))
    cv.set_px(15, 16, cv.c("red", 4))

    # Gleaming brass ladle resting diagonally at front-right
    cv.line(20, 27, 26, 17, cv.c("yellow", 4))
    cv.line(21, 27, 27, 17, cv.c("orange", 2))
    cv.fill_ellipse(20, 27, 2.2, 1.4, cv.c("yellow", 4))
    cv.set_px(19, 27, cv.c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 7. de-ogv2-golden-anubis-guardian-statue (32x48, 2x3)
# ---------------------------------------------------------------------------
def draw_golden_anubis_guardian_statue(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.rect_shadow(5, 40, 22, 6, "pavement")

    # 2-tier sandstone stepped pedestal
    cv.box34(4, 37, 24, 3, 6, "cream", grain="stone", seed=13)
    cv.box34(6, 31, 20, 3, 5, "cream", grain="stone", seed=17)
    # Lapis & gold sun-disc frieze on pedestal front
    cv.fill_rect(9, 34, 14, 2, cv.c("blue", 2))
    cv.hline(11, 20, 34, cv.c("yellow", 4))
    cv.set_px(15, 34, cv.c("yellow", 5))
    cv.set_px(16, 34, cv.c("red", 3))

    # Striding obsidian legs & paws on pedestal top (y=24..32)
    cv.fill_rect(12, 24, 3, 8, cv.c("kuro", 1))
    cv.vline(13, 25, 31, cv.c("kuro", 3))
    cv.fill_rect(17, 24, 3, 7, cv.c("kuro", 0))
    cv.vline(18, 25, 30, cv.c("kuro", 2))
    cv.hline(11, 14, 32, cv.c("yellow", 4))  # golden anklets
    cv.hline(17, 20, 31, cv.c("yellow", 3))

    # Pleated white-and-gold royal shendyt kilt (y=19..25)
    cv.fill_rect(11, 19, 10, 6, cv.c("cream", 4))
    cv.hline(11, 20, 19, cv.c("yellow", 4))
    cv.vline(15, 20, 25, cv.c("yellow", 4))
    cv.vline(16, 20, 25, cv.c("orange", 3))

    # Sleek obsidian torso & broad golden usekh collar (y=13..19)
    cv.fill_poly([(10, 13), (21, 13), (20, 19), (12, 19)], cv.c("kuro", 1))
    cv.fill_poly([(11, 14), (16, 14), (15, 18), (12, 18)], cv.c("kuro", 3))
    # Golden & turquoise broad collar
    cv.fill_ellipse(15.5, 14.0, 5.2, 2.0, cv.c("yellow", 4))
    cv.hline(12, 19, 14, cv.c("teal", 4))
    cv.hline(13, 18, 15, cv.c("yellow", 5))

    # Arms: left arm extended holding golden staff, right arm at side with gold bracer
    cv.line(11, 15, 8, 17, cv.c("kuro", 2), thick=2)
    cv.set_px(8, 17, cv.c("yellow", 4))
    cv.fill_rect(20, 15, 2, 7, cv.c("kuro", 1))
    cv.hline(20, 21, 20, cv.c("yellow", 4))

    # Striped lapis-and-gold pharaoh nemes headdress lappets
    cv.fill_rect(11, 7, 10, 8, cv.c("blue", 2))
    for y in range(7, 15, 2):
        cv.hline(11, 20, y, cv.c("yellow", 4))

    # Sleek obsidian jackal head & tall pointed ears (y=2..12)
    # Left & right tall ears
    cv.fill_poly([(13, 2), (15, 7), (12, 7)], cv.c("kuro", 1))
    cv.vline(13, 3, 6, cv.c("yellow", 4))
    cv.fill_poly([(18, 2), (20, 7), (17, 7)], cv.c("kuro", 0))
    cv.vline(18, 3, 6, cv.c("yellow", 3))
    # Cranium & elongated canine snout pointing 3/4 left
    cv.fill_ellipse(15.0, 9.0, 3.8, 2.8, cv.c("kuro", 1))
    cv.fill_poly([(8, 10), (14, 8), (14, 12), (9, 12)], cv.c("kuro", 2))
    cv.hline(9, 13, 9, cv.c("kuro", 4))
    cv.set_px(8, 10, cv.c("yellow", 4))
    # Glowing golden deity eye
    cv.set_px(13, 9, cv.c("yellow", 5))
    cv.set_px(14, 9, cv.c("orange", 4))

    soft_outline(cv, cv.c("kuro", 0), 7, 1, 23, 32)

    # Tall gleaming golden Was-scepter in left hand (x=7..8, y=5..32)
    cv.vline(7, 7, 31, cv.c("yellow", 4))
    cv.vline(8, 7, 31, cv.c("orange", 2))
    cv.line(7, 7, 5, 5, cv.c("yellow", 5))
    cv.line(7, 7, 9, 6, cv.c("yellow", 4))
    cv.set_px(6, 32, cv.c("yellow", 4))
    cv.set_px(8, 32, cv.c("yellow", 3))
    return cv


# ---------------------------------------------------------------------------
# 8. de-ogv2-lapis-scarab-obelisk-tall (32x64, 2x4)
# ---------------------------------------------------------------------------
def draw_lapis_scarab_obelisk_tall(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 4, ramps)
    cv.rect_shadow(4, 56, 24, 6, "pavement")

    # Two-tier sandstone & lapis temple base (y=46..60)
    cv.box34(4, 53, 24, 3, 5, "cream", grain="stone", seed=5)
    cv.box34(6, 46, 20, 3, 5, "cream", grain="stone", seed=9)
    # Winged lapis & gold sun relief on upper plinth
    cv.hline(9, 22, 50, cv.c("blue", 3))
    cv.hline(11, 20, 49, cv.c("teal", 4))
    cv.fill_rect(14, 49, 4, 2, cv.c("yellow", 4))
    cv.set_px(15, 49, cv.c("yellow", 5))

    # Tall tapering 3/4 sandstone needle shaft (y=12..47)
    # Left/front sunlit face + right 3/4 shaded bevel face
    for y in range(12, 47):
        t = (y - 12) / 34.0
        half_w = int(round(5.0 + 2.5 * t))
        xa = 15 - half_w
        xb = 16 + half_w
        split_x = xb - max(3, half_w // 2)
        for x in range(xa, xb + 1):
            if x in (xa, xb):
                col = cv.c("stone", 0)
            elif x == split_x:
                col = cv.c("cream", 5)  # crisp 3/4 corner ridge
            elif x < split_x:
                # Sunlit front face
                col = cv.c("cream", 4 if (y % 6 != 0) else 3)
            else:
                # Shaded right 3/4 side face
                col = cv.c("cream", 2 if (y % 6 != 0) else 1)
            cv.set_px(x, y, col)

    # Carved geometric hieroglyphic bands (purely pictorial dots/bars/ankh-like pixels, ZERO letters)
    for gy in range(15, 44, 3):
        if 22 <= gy <= 32:
            continue
        cv.set_px(13, gy, cv.c("stone", 2))
        cv.set_px(14, gy, cv.c("yellow", 2))
        cv.set_px(15, gy + 1, cv.c("blue", 2))

    # Central inlaid lapis sun-scarab medallion (y=23..32)
    cv.fill_rect(11, 23, 7, 9, cv.c("yellow", 2))
    cv.fill_rect(12, 24, 5, 7, cv.c("cream", 5))
    # Golden sun disc at top of medallion
    cv.fill_ellipse(14, 25, 1.6, 1.5, cv.c("yellow", 5))
    cv.set_px(14, 25, cv.c("orange", 4))
    # Lapis scarab beetle body + turquoise wings
    cv.fill_ellipse(14, 28.5, 1.8, 2.2, cv.c("blue", 2))
    cv.set_px(14, 28, cv.c("blue", 4))
    cv.vline(12, 27, 29, cv.c("teal", 4))
    cv.vline(16, 27, 29, cv.c("teal", 3))

    # Gilded electrum pyramidion cap (y=2..12)
    apex_x, apex_y = 15, 2
    # Left sunlit golden facet
    cv.fill_poly([(apex_x, apex_y), (10, 12), (17, 12)], cv.c("yellow", 4))
    # Right shaded golden 3/4 facet
    cv.fill_poly([(apex_x, apex_y), (17, 12), (21, 12)], cv.c("orange", 3))
    cv.line(apex_x, apex_y, 10, 12, cv.c("yellow", 1))
    cv.line(apex_x, apex_y, 21, 12, cv.c("yellow", 1))
    cv.line(apex_x, apex_y, 17, 12, cv.c("yellow", 5))
    cv.hline(10, 21, 12, cv.c("orange", 2))
    cv.set_px(15, 3, cv.c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 9. de-ogv2-sandstone-sphinx-lion-idol (48x32, 3x2)
# ---------------------------------------------------------------------------
def draw_sandstone_sphinx_lion_idol(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(3, 24, 42, 6, "pavement")

    # Carved sandstone plinth + golden desert sand drifts
    cv.box34(4, 22, 39, 3, 5, "cream", grain="stone", seed=29)

    # Recumbent lion body in 3/4 view (x=15..41, y=11..23)
    cv.fill_ellipse(29.0, 17.5, 12.0, 5.8, cv.c("cream", 3))
    cv.fill_ellipse(28.0, 16.0, 10.5, 4.5, cv.c("cream", 4))
    cv.fill_ellipse(26.5, 14.5, 7.5, 2.8, cv.c("cream", 5))
    # Haunch & curled lion tail on right
    cv.fill_ellipse(36.5, 18.5, 5.2, 4.2, cv.c("cream", 2))
    cv.line(39, 20, 42, 15, cv.c("cedar", 4))
    cv.fill_rect(41, 13, 2, 2, cv.c("cedar", 3))
    # Stone weathering courses across flank
    cv.hline(20, 36, 17, cv.c("stone", 3))
    cv.hline(23, 38, 20, cv.c("cream", 2))

    # Outstretched lion forepaws at front-left (x=4..20, y=19..25)
    # Far right paw
    cv.box34(6, 18, 12, 2, 3, "cream", grain="stone", seed=2)
    # Near left paw
    cv.box34(4, 21, 14, 2, 3, "cream", grain="stone", seed=4)
    for px_paw in (4, 6, 8):
        cv.vline(px_paw, 22, 24, cv.c("stone", 2))

    # Striped royal nemes headdress & broad collar (x=9..23, y=3..19)
    cv.fill_ellipse(16.0, 10.5, 6.8, 6.8, cv.c("blue", 2))
    for y in range(4, 18, 2):
        xa = max(9, 16 - int(round(6.5 * math.sqrt(max(0.0, 1.0 - ((y - 10.5) / 7.0) ** 2)))))
        xb = min(22, 16 + int(round(6.5 * math.sqrt(max(0.0, 1.0 - ((y - 10.5) / 7.0) ** 2)))))
        cv.hline(xa, xb, y, cv.c("yellow", 4))
    # Turquoise & gold chest collar
    cv.hline(12, 20, 17, cv.c("teal", 4))
    cv.hline(13, 19, 18, cv.c("yellow", 4))

    # Carved sandstone pharaoh face facing 3/4 left (x=10..18, y=6..15)
    cv.fill_ellipse(13.8, 10.5, 3.6, 4.2, cv.c("cream", 4))
    cv.fill_ellipse(13.0, 10.0, 2.5, 3.2, cv.c("cream", 5))
    # Brow, calm eye, nose & ceremonial beard
    cv.hline(11, 15, 8, cv.c("stone", 2))
    cv.set_px(13, 9, cv.c("wood", 1))
    cv.vline(11, 10, 12, cv.c("cream", 5))
    cv.hline(12, 14, 13, cv.c("cedar", 3))
    # Golden uraeus cobra on brow
    cv.vline(12, 4, 6, cv.c("yellow", 5))
    cv.set_px(12, 4, cv.c("red", 4))
    # Braided ceremonial chin beard
    cv.fill_rect(12, 15, 2, 4, cv.c("stone", 2))

    soft_outline(cv, cv.c("stone", 0), 3, 3, 43, 25)

    # Golden sand drifts lapping against base corners
    cv.fill_ellipse(39, 26, 6.0, 2.2, cv.c("straw", 4))
    cv.fill_ellipse(38, 26.5, 4.5, 1.4, cv.c("cream", 5))
    cv.fill_ellipse(10, 26.5, 5.0, 1.6, cv.c("straw", 4))
    return cv


# ---------------------------------------------------------------------------
# 10. de-ogv2-bazaar-silk-canopy-arch (64x48, 4x3, mode="arch")
#     IMPORTANT: Center portal (x=16..47, y=22..47) left transparent/walkable!
# ---------------------------------------------------------------------------
def draw_bazaar_silk_canopy_arch(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(4, 3, ramps)

    # Local shadows ONLY beneath left & right column bases (leaving center clear)
    cv.rect_shadow(2, 41, 13, 5, "pavement")
    cv.rect_shadow(48, 41, 13, 5, "pavement")

    # Twin carved sandstone columns (left x=3..14, right x=49..60)
    for cx0 in (3, 49):
        # Stepped 3/4 plinth base
        cv.box34(cx0, 38, 12, 3, 6, "cream", grain="stone", seed=cx0)
        # Fluted sandstone shaft (y=16..38)
        cv.fill_rect(cx0 + 2, 16, 8, 23, cv.c("stone", 0))
        for y in range(16, 38):
            for dx in range(1, 7):
                col = cv.c("cream", 5 if dx <= 2 else (4 if dx <= 4 else 2))
                if dx == 3 and y % 2 == 0:
                    col = cv.c("cream", 3)
                cv.set_px(cx0 + 2 + dx, y, col)
        # Turquoise & lapis mosaic rings on column shaft
        for ry in (19, 20, 33, 34):
            cv.hline(cx0 + 3, cx0 + 8, ry, cv.c("teal", 4) if ry % 2 == 1 else cv.c("blue", 3))
            cv.set_px(cx0 + 5, ry, cv.c("yellow", 5))
        # Carved lotus capital (y=12..16)
        cv.box34(cx0 + 1, 12, 10, 2, 3, "cream", grain="stone", seed=cx0 + 3)
        cv.hline(cx0 + 2, cx0 + 9, 14, cv.c("yellow", 4))

    # Overhead carved sandstone architrave beam (y=9..14)
    cv.fill_rect(3, 10, 58, 4, cv.c("stone", 0))
    cv.hline(4, 59, 11, cv.c("cream", 4))
    cv.hline(4, 59, 12, cv.c("yellow", 3))

    # Billowing vermilion & sapphire 3/4 silk canopy roof (x=2..61, y=2..17)
    for y in range(2, 12):
        inset = (11 - y) // 3
        xa, xb = 2 + inset, 61 - inset
        for x in range(xa, xb + 1):
            seg = ((x - 2) // 6) % 2
            sag = int(round(1.2 * math.sin(((x - 2) % 6) / 6.0 * math.pi)))
            if x in (xa, xb) or y == 2:
                col = cv.c("ink", 0)
            elif ((x - 2) % 6) == 0:
                col = cv.c("yellow", 4 if y < 7 else 3)
            elif seg == 0:
                col = cv.c("red", 4 if y < 6 + sag else (3 if y < 9 + sag else 2))
            else:
                col = cv.c("blue", 4 if y < 6 + sag else (3 if y < 9 + sag else 2))
            cv.set_px(x, y, col)

    # Billowing draped silk swags & tassels over portal (y=12..18, leaving y>=22 100% open!)
    for s_idx in range(4):
        sx0 = 14 + s_idx * 9
        ramp = "red" if s_idx % 2 == 0 else "blue"
        for dx in range(9):
            drop = int(round(4.0 * math.sin((dx / 8.0) * math.pi)))
            for y in range(12, 13 + drop):
                cv.set_px(sx0 + dx, y, cv.c(ramp, 3 if y < 11 + drop else 1))
            cv.set_px(sx0 + dx, 13 + drop, cv.c("yellow", 4))
        cv.set_px(sx0 + 4, 18, cv.c("yellow", 5))

    # Two small hanging pierced-brass bazaar lamps at y=16..21 (clear of y>=22)
    for lx in (23, 40):
        cv.vline(lx, 15, 17, cv.c("yellow", 3))
        cv.fill_rect(lx - 1, 18, 3, 3, cv.c("orange", 3))
        cv.set_px(lx, 19, cv.c("yellow", 5))
        cv.set_px(lx, 21, cv.c("orange", 2))
    return cv


# ---------------------------------------------------------------------------
# 11. de-ogv2-oasis-peacock-mosaic-fountain (48x48, 3x3, foot_h=2)
# ---------------------------------------------------------------------------
def draw_oasis_peacock_mosaic_fountain(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 3, ramps)
    cv.ground_shadow(24.0, 36.0, 20.5, 9.0, "pavement")

    # Octagonal basin helper
    def oct_pts(cx: float, cy: float, rx: float, ry: float) -> list[tuple[float, float]]:
        pts: list[tuple[float, float]] = []
        for i in range(8):
            ang = math.pi / 8.0 + i * (math.pi / 4.0)
            pts.append((cx + rx * math.cos(ang), cy + ry * math.sin(ang)))
        return pts

    # Front vertical octagonal wall (y shifted +7 from top plane)
    for dy in range(7, 0, -1):
        col = cv.c("stone", 0) if dy in (7, 1) else cv.c("blue", 2)
        cv.fill_poly(oct_pts(24.0, 29.0 + dy, 20.0, 10.5), col)

    # Peacock tile mosaic medallions along front visible facets (y=34..42)
    for px_m, py_m in ((11, 36), (19, 39), (28, 39), (36, 36)):
        cv.fill_ellipse(px_m, py_m, 2.6, 2.0, cv.c("teal", 4))
        cv.set_px(px_m, py_m, cv.c("yellow", 5))
        cv.set_px(px_m, py_m - 1, cv.c("blue", 4))

    # Cream marble 3/4 octagonal top coping rim
    cv.fill_poly(oct_pts(24.0, 29.0, 20.5, 10.8), cv.c("stone", 1))
    cv.fill_poly(oct_pts(24.0, 29.0, 19.5, 10.0), cv.c("cream", 5))
    # Inner mosaic liner & clear oasis water pool
    cv.fill_poly(oct_pts(24.0, 29.0, 16.8, 8.2), cv.c("blue", 2))
    cv.fill_poly(oct_pts(24.0, 29.5, 15.6, 7.4), cv.c("teal", 3))
    # Concentric shimmering water ripples
    ring_ellipse(cv, 24.0, 29.5, 12.5, 5.5, 1.0, cv.c("glass", 5))
    ring_ellipse(cv, 24.0, 29.5, 8.5, 3.6, 1.0, cv.c("white", 6))

    # Central tiered brass & peacock-tile lotus pedestal (cx=24, y=7..30)
    cv.cylinder34(24, 21, 3, 1, 9, "teal", rim_ramp="yellow", seed=12)
    # Middle scalloped brass lotus bowl
    cv.fill_ellipse(24.0, 20.5, 8.0, 3.6, cv.c("orange", 1))
    cv.fill_ellipse(24.0, 19.8, 7.2, 3.0, cv.c("yellow", 4))
    cv.fill_ellipse(24.0, 19.5, 5.5, 2.0, cv.c("teal", 4))
    # Water droplets cascading off lotus bowl into main basin
    for wx in (17, 20, 24, 28, 31):
        cv.vline(wx, 21, 27, cv.c("glass", 5))
        cv.set_px(wx, 28, cv.c("white", 6))

    # Upper brass lotus spire nozzle (y=8..19)
    cv.vline(23, 9, 19, cv.c("yellow", 4))
    cv.vline(24, 8, 19, cv.c("yellow", 5))
    cv.vline(25, 9, 19, cv.c("orange", 3))
    cv.fill_ellipse(24.0, 12.0, 3.5, 1.6, cv.c("yellow", 4))

    # Sparkling fountain water arcs spouting from top nozzle (y=2..12)
    cv.vline(24, 2, 8, cv.c("white", 6))
    for side in (-1, 1):
        for step in range(1, 8):
            ax = 24 + side * step
            ay = 3 + (step * step) // 6
            cv.set_px(ax, ay, cv.c("white", 6) if step < 4 else cv.c("glass", 5))
            if step in (4, 6):
                cv.set_px(ax, ay + 2, cv.c("glass", 6))
    return cv


# ---------------------------------------------------------------------------
# 12. de-ogv2-desert-nomad-striped-tent (64x48, 4x3, foot_h=2)
# ---------------------------------------------------------------------------
def draw_desert_nomad_striped_tent(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(4, 3, ramps)
    cv.rect_shadow(6, 34, 52, 9, "pavement")

    # Patterned crimson & turquoise threshold rug in front of tent opening
    cv.fill_poly([(18, 35), (44, 35), (47, 43), (15, 43)], cv.c("navy", 1))
    cv.fill_poly([(20, 36), (42, 36), (44, 42), (18, 42)], cv.c("red", 3))
    for rx in (24, 31, 38):
        cv.fill_ellipse(rx, 39, 2.2, 1.3, cv.c("teal", 4))
        cv.set_px(rx, 39, cv.c("yellow", 5))

    # Shaded Bedouin tent interior visible inside front opening (x=18..44, y=21..36)
    cv.fill_rect(18, 21, 26, 15, cv.c("darkwood", 0))
    # Interior cushions & brass lamp glow
    cv.fill_ellipse(25, 33, 5.0, 2.2, cv.c("orange", 3))
    cv.fill_ellipse(36, 33, 4.5, 2.0, cv.c("teal", 3))
    cv.set_px(31, 25, cv.c("yellow", 5))
    cv.set_px(31, 26, cv.c("orange", 4))

    # Sweeping low-slung 3/4 woven tent body & roof (x=6..57, y=6..36)
    # Two ridge peaks at x=21, y=6 and x=42, y=6 with gentle saddle dip between
    for x in range(6, 58):
        if x < 21:
            top_y = int(round(6 + ((21 - x) / 15.0) ** 1.2 * 13))
        elif x <= 42:
            mid_d = abs(x - 31.5) / 10.5
            top_y = int(round(8 - 2.0 * (mid_d ** 2)))
        else:
            top_y = int(round(6 + ((x - 42) / 15.0) ** 1.2 * 13))

        # Eave bottom line (higher over central doorway x=20..42)
        if 21 <= x <= 41:
            bot_y = 22
        elif 16 <= x < 21:
            bot_y = 22 + (21 - x) * 3
        elif 41 < x <= 46:
            bot_y = 22 + (x - 41) * 3
        else:
            bot_y = 36

        for y in range(top_y, bot_y + 1):
            ry = y - top_y
            band = (ry // 3) % 4
            shade = 0 if x < 40 else 1
            if y in (top_y, bot_y) or x in (6, 57):
                col = cv.c("maple", 0)
            elif band == 0:
                col = cv.c("maple", max(1, 3 - shade))
            elif band == 1:
                col = cv.c("cream", max(2, 5 - shade))
            elif band == 2:
                col = cv.c("kuro", max(1, 2 - shade))
            else:
                col = cv.c("orange", max(2, 4 - shade)) if (x + y) % 2 == 0 else cv.c("red", 3)
            cv.set_px(x, y, col)

    # Wooden ridge & eave poles + taut guy ropes to ground pegs
    for px_r in (21, 42):
        cv.vline(px_r, 3, 6, cv.c("cedar", 4))
        cv.set_px(px_r, 3, cv.c("yellow", 4))
    cv.vline(31, 22, 36, cv.c("wood", 2))  # center tent pole
    cv.line(6, 19, 1, 37, cv.c("straw", 3))
    cv.vline(1, 36, 39, cv.c("wood", 2))
    cv.line(57, 19, 62, 37, cv.c("straw", 2))
    cv.vline(62, 36, 39, cv.c("wood", 1))

    # Brass tea kettle on small ember brazier at front-right (x=47..54, y=34..43)
    cv.fill_ellipse(50.5, 41.5, 3.5, 2.0, cv.c("steel", 1))
    cv.hline(49, 52, 40, cv.c("red", 4))
    cv.fill_ellipse(50.5, 38.0, 2.8, 2.4, cv.c("yellow", 4))
    cv.set_px(50, 35, cv.c("yellow", 5))
    cv.line(48, 38, 46, 36, cv.c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 13. de-ogv2-frankincense-gold-burner (16x32, 1x2)
# ---------------------------------------------------------------------------
def draw_frankincense_gold_burner(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(1, 2, ramps)
    cv.ground_shadow(8.0, 28.0, 5.5, 2.2, "pavement")

    # Tripod curved golden legs (y=21..29)
    cv.line(6, 21, 3, 28, cv.c("orange", 2))
    cv.line(7, 21, 4, 28, cv.c("yellow", 4))
    cv.line(10, 21, 12, 28, cv.c("orange", 2))
    cv.line(9, 21, 11, 28, cv.c("yellow", 3))
    cv.vline(8, 21, 29, cv.c("yellow", 4))
    cv.hline(5, 10, 25, cv.c("orange", 3))
    for fx in (3, 8, 12):
        cv.set_px(fx, 29, cv.c("yellow", 5))

    # Goblet-shaped golden incense bowl (cx=8, y=14..21)
    for dy in range(7):
        y = 15 + dy
        hw = 5 if dy < 3 else (4 if dy < 5 else 2)
        for dx in range(-hw, hw + 1):
            x = 8 + dx
            if abs(dx) == hw:
                col = cv.c("yellow", 0)
            else:
                col = cv.c("yellow", 5 if dx < -1 else (4 if dx <= 1 else 2))
            cv.set_px(x, y, col)

    # Glowing frankincense resin & charcoal embers along rim (y=14..15)
    cv.hline(4, 12, 14, cv.c("orange", 3))
    for ex in (5, 7, 9, 11):
        cv.set_px(ex, 14, cv.c("red", 4))
    cv.set_px(8, 14, cv.c("yellow", 5))

    # Tall pierced-brass domed Arabian lid (y=7..13)
    for dy in range(7):
        y = 13 - dy
        hw = max(1, 5 - (dy * 4) // 6)
        for dx in range(-hw, hw + 1):
            x = 8 + dx
            if abs(dx) == hw:
                col = cv.c("orange", 1)
            elif (dx + dy) % 2 == 0 and dy < 5:
                col = cv.c("orange", 4) if dy < 2 else cv.c("ink", 1)
            else:
                col = cv.c("yellow", 4 if dx <= 0 else 3)
            cv.set_px(x, y, col)
    # Finial spire
    cv.set_px(8, 6, cv.c("yellow", 5))

    # Fragrant pale S-curved smoke wisps (opaque crisp pixels, y=1..5)
    smoke_pts = [
        (7, 5, "white", 4),
        (6, 4, "white", 5),
        (7, 3, "coolwhite", 5),
        (9, 3, "white", 4),
        (9, 2, "white", 6),
        (8, 1, "coolwhite", 4),
    ]
    for sx, sy, sr, si in smoke_pts:
        cv.set_px(sx, sy, cv.c(sr, si))
    return cv


# ---------------------------------------------------------------------------
# 14. de-ogv2-date-harvest-wicker-crates (32x32, 2x2)
# ---------------------------------------------------------------------------
def draw_date_harvest_wicker_crates(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(3, 24, 26, 6, "pavement")

    # Low cedar slat display base
    cv.box34(3, 23, 26, 2, 4, "cedar", grain="wood", seed=14)

    # 1) Back-left woven wicker basket heaped with amber dates (cx=9, y=6..23)
    cv.cylinder34(9, 10, 6, 3, 12, "straw", rim_ramp="straw", seed=22)
    # Woven palm checker texture on basket body
    for y in range(13, 22):
        for x in range(4, 15):
            if (x + y) % 2 == 0 and cv.get_px(x, y) != cv.c("straw", 0):
                cv.set_px(x, y, cv.c("cedar", 3 if x > 9 else 4))
    # Overflowing mound of glossy amber dates + palm leaf
    cv.fill_ellipse(9.0, 9.0, 5.2, 3.2, cv.c("cha", 3))
    for dx, dy in ((-3, 0), (-1, -1), (1, 0), (3, 0), (-2, 1), (0, 1), (2, 1), (0, -2)):
        cv.set_px(9 + dx, 9 + dy, cv.c("orange", 4))
        cv.set_px(9 + dx, 8 + dy, cv.c("yellow", 4))
    cv.line(4, 8, 2, 5, cv.c("foliage", 4))
    cv.line(5, 8, 3, 6, cv.c("foliage", 5))

    # 2) Back-right wicker crate overflowing with ruby pomegranates (x=16..28, y=7..23)
    cv.box34(16, 10, 12, 4, 11, "straw", grain="wood", seed=25)
    for cx_p, cy_p in ((19, 9), (23, 8), (26, 10), (21, 11)):
        cv.fill_ellipse(cx_p, cy_p, 2.2, 2.0, cv.c("maple", 2))
        cv.fill_ellipse(cx_p - 0.4, cy_p - 0.4, 1.4, 1.3, cv.c("red", 4))
        cv.set_px(cx_p, cy_p - 2, cv.c("red", 3))
    # Split pomegranate showing sparkling ruby arils & cream pith
    cv.fill_ellipse(24.5, 11.5, 2.3, 1.8, cv.c("cream", 5))
    cv.fill_ellipse(24.5, 11.5, 1.4, 1.1, cv.c("red", 3))
    cv.set_px(24, 11, cv.c("pink", 5))

    # 3) Front-center shallow palm basket with green & purple-blushed figs (cx=15, y=16..28)
    cv.cylinder34(15, 19, 7, 3, 7, "straw", rim_ramp="cedar", seed=28)
    for fx, fy, col_r in (
        (11, 18, "foliage"),
        (14, 17, "foliage"),
        (17, 18, "moss"),
        (19, 19, "foliage"),
        (13, 19, "moss"),
        (16, 19, "foliage"),
    ):
        cv.fill_ellipse(fx, fy, 1.8, 1.5, cv.c(col_r, 4))
        cv.set_px(fx, fy - 1, cv.c(col_r, 6 if col_r == "foliage" else 5))
        cv.set_px(fx + 1, fy, cv.c("maple", 3))
    return cv


# ---------------------------------------------------------------------------
# 15. de-ogv2-copper-smith-hammered-tray-rack (48x32, 3x2)
# ---------------------------------------------------------------------------
def draw_copper_smith_hammered_tray_rack(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(4, 24, 40, 6, "pavement")

    # Cedar & wrought-iron stepped smith display rack
    for rx in (5, 23, 41):
        cv.fill_rect(rx, 4, 2, 24, cv.c("darkwood", 0))
    cv.hline(5, 42, 6, cv.c("cedar", 3))
    cv.hline(5, 42, 15, cv.c("cedar", 2))

    # Three large round hammered platters leaning in 3/4 view on upper rack
    platters = [
        (12, 11, 6.5, 7.0, "orange", "brick", "yellow"),
        (25, 10, 7.5, 7.8, "yellow", "orange", "cream"),
        (37, 11, 6.0, 6.5, "steel", "pavement", "orange"),
    ]
    for px_c, py_c, rx, ry, r_main, r_dark, r_acc in platters:
        cv.fill_ellipse(px_c, py_c, rx, ry, cv.c(r_dark, 0))
        cv.fill_ellipse(px_c, py_c, rx - 0.9, ry - 0.9, cv.c(r_main, 4))
        ring_ellipse(cv, px_c, py_c, rx - 2.0, ry - 2.2, 1.0, cv.c(r_dark, 2))
        cv.fill_ellipse(px_c - 1.2, py_c - 1.5, rx * 0.45, ry * 0.45, cv.c(r_main, 5))
        # Engraved center star rosette
        cv.set_px(px_c, py_c, cv.c(r_acc, 5))
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.set_px(px_c + dx, py_c + dy, cv.c(r_dark, 3))

    # Front lower display shelf (3/4 counter covered in dark blue cloth)
    cv.box34(4, 19, 40, 4, 6, "cedar", grain="wood", seed=51)
    cv.fill_rect(6, 20, 36, 2, cv.c("navy", 2))

    # Long-spouted Arabian dallah coffee pots & hammered goblets on shelf
    for dx, r_pot in ((10, "yellow"), (20, "orange"), (30, "yellow")):
        # Pot waisted body
        cv.fill_poly([(dx - 2, 22), (dx + 2, 22), (dx + 1, 18), (dx - 1, 18)], cv.c(r_pot, 4))
        cv.vline(dx + 1, 18, 22, cv.c(r_pot, 2))
        # Tall spire lid
        cv.vline(dx, 15, 17, cv.c(r_pot, 5))
        # Iconic curved beak spout to left & handle to right
        cv.line(dx - 1, 19, dx - 4, 17, cv.c(r_pot, 5))
        cv.line(dx + 2, 18, dx + 3, 21, cv.c(r_pot, 3))

    # Row of small hammered copper & brass goblets at right
    for gx in (35, 38, 41):
        cv.fill_rect(gx, 19, 2, 3, cv.c("orange", 4) if gx != 38 else cv.c("yellow", 5))
        cv.set_px(gx, 22, cv.c("orange", 2))
    return cv


# ---------------------------------------------------------------------------
# 16. de-ogv2-sand-sail-wind-skiff (48x32, 3x2)
# ---------------------------------------------------------------------------
def draw_sand_sail_wind_skiff(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.ground_shadow(24.0, 26.5, 19.5, 3.5, "pavement")

    # Far bronze-shod runner (3/4 depth)
    cv.hline(10, 42, 22, cv.c("orange", 2))
    # Near front bronze-shod ski runner with upturned tip at left
    cv.hline(7, 41, 27, cv.c("yellow", 4))
    cv.hline(7, 41, 28, cv.c("orange", 1))
    cv.line(7, 27, 4, 24, cv.c("yellow", 4))
    cv.line(7, 28, 4, 25, cv.c("orange", 2))
    cv.set_px(4, 24, cv.c("yellow", 5))
    # Struts connecting runners to hull
    for sx in (13, 25, 36):
        cv.vline(sx, 23, 27, cv.c("wood", 1))

    # Sleek cedar wind-skiff hull in 3/4 view (x=4..43, y=16..24)
    # Interior cockpit planks (lit 3/4 opening)
    cv.fill_poly([(10, 17), (38, 17), (40, 21), (8, 21)], cv.c("floorwood", 2))
    cv.hline(12, 36, 18, cv.c("floorwood", 4))
    # Hull front gunwale & side planks
    cv.fill_poly([(4, 16), (11, 19), (39, 19), (42, 16), (39, 23), (10, 23)], cv.c("cedar", 3))
    cv.hline(11, 38, 19, cv.c("cedar", 5))
    cv.hline(11, 38, 22, cv.c("wood", 1))
    cv.hline(10, 39, 23, cv.c("wood", 0))
    # Brass prow cap at front-left & rudder tiller at stern-right
    cv.line(4, 16, 7, 19, cv.c("yellow", 4), thick=2)
    cv.line(41, 17, 45, 22, cv.c("cedar", 2), thick=2)  # rudder blade
    cv.line(42, 16, 36, 14, cv.c("cedar", 5))  # tiller arm

    # Raked timber mast & long curved lateen yardarm
    cv.line(21, 20, 22, 4, cv.c("wood", 1), thick=2)
    cv.vline(21, 5, 19, cv.c("cedar", 4))

    # Billowing cream-and-crimson lateen triangular sail (y=2..17)
    sail_pts = [(11, 15), (37, 2), (33, 15)]
    cv.fill_poly(sail_pts, cv.c("cream", 5))
    # Curved belly highlight & crimson desert stripes across sail
    for y in range(3, 16):
        for x in range(11, 38):
            if cv.get_px(x, y) == cv.c("cream", 5):
                if (x + y) in (27, 28, 35, 36):
                    cv.set_px(x, y, cv.c("red", 3 if x < 30 else 2))
                elif x > 28:
                    cv.set_px(x, y, cv.c("cream", 4))
                elif x < 20 and y < 13:
                    cv.set_px(x, y, cv.c("cream", 6))
    # Curved lateen yardarm & taut rigging lines
    cv.line(10, 15, 37, 2, cv.c("cedar", 2))
    cv.line(11, 15, 33, 15, cv.c("straw", 2))
    cv.line(33, 15, 39, 18, cv.c("straw", 3))
    cv.set_px(37, 2, cv.c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 17. de-ogv2-palace-ivory-inlay-wardrobe (32x48, 2x3)
# ---------------------------------------------------------------------------
def draw_palace_ivory_inlay_wardrobe(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.rect_shadow(4, 41, 24, 5, "pavement")

    # Four short carved cedar bracket feet
    for fx in (5, 24):
        cv.fill_rect(fx, 41, 3, 4, cv.c("wood", 0))
        cv.set_px(fx + 1, 42, cv.c("cedar", 3))

    # Main 3/4 cedarwood armoire body (top plane y=6..13, front face y=13..42)
    cv.box34(4, 6, 24, 7, 29, "cedar", grain="wood", seed=61)

    # Ornate palace crenellated back cresting along rear of top plane (y=3..6)
    for x in range(5, 27, 3):
        cv.fill_rect(x, 4, 2, 2, cv.c("cedar", 3))
        cv.set_px(x, 4, cv.c("white", 5))
    # Ivory geometric border inlaid on 3/4 top surface
    cv.hline(6, 25, 8, cv.c("cream", 5))
    cv.hline(6, 25, 11, cv.c("white", 5))

    # Twin pointed-arch palace doors on front face (x=6..15 and x=16..25, y=15..36)
    cv.vline(15, 14, 37, cv.c("darkwood", 0))
    cv.vline(16, 14, 37, cv.c("wood", 1))
    for dx0 in (6, 17):
        # Recessed dark cedar door panel
        cv.fill_rect(dx0, 18, 8, 18, cv.c("wood", 1))
        cv.fill_poly([(dx0, 18), (dx0 + 4, 15), (dx0 + 7, 18)], cv.c("wood", 1))
        # Pointed-arch ivory outline
        cv.line(dx0, 18, dx0 + 3, 15, cv.c("cream", 5))
        cv.line(dx0 + 4, 15, dx0 + 7, 18, cv.c("cream", 4))
        # Upper mother-of-pearl & ivory star rosette
        rcx, rcy = dx0 + 3, 22
        cv.set_px(rcx, rcy, cv.c("glass", 6))
        for ox, oy in ((-1, 0), (2, 0), (0, -1), (1, -1), (0, 1), (1, 1)):
            cv.set_px(rcx + ox, rcy + oy, cv.c("white", 6))
        for ox, oy in ((-2, 0), (3, 0), (0, -2), (1, 2)):
            cv.set_px(rcx + ox, rcy + oy, cv.c("teal", 4))
        # Lower ivory star medallion
        lcx, lcy = dx0 + 3, 31
        cv.fill_rect(lcx, lcy, 2, 2, cv.c("white", 5))
        cv.set_px(lcx - 1, lcy, cv.c("cream", 5))
        cv.set_px(lcx + 2, lcy + 1, cv.c("glass", 5))

    # Gleaming brass ring pulls at center door meeting
    for bx in (13, 18):
        cv.set_px(bx, 26, cv.c("yellow", 5))
        cv.set_px(bx, 27, cv.c("orange", 3))

    # Lower drawer with ivory diamond band (y=38..41)
    cv.hline(5, 26, 37, cv.c("darkwood", 0))
    for x in range(7, 25, 3):
        cv.set_px(x, 39, cv.c("white", 5))
        cv.set_px(x + 1, 39, cv.c("yellow", 4))
    return cv


# ---------------------------------------------------------------------------
# 18. de-ogv2-canopic-alabaster-jar-chest (32x32, 2x2)
# ---------------------------------------------------------------------------
def draw_canopic_alabaster_jar_chest(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(4, 24, 24, 6, "pavement")

    # Gold-trimmed cedar shrine chest base (x=4..27, y=13..28)
    cv.box34(4, 13, 24, 6, 9, "cedar", grain="wood", seed=77)
    # Gilded corner bands & lapis scarab bar on front wall
    cv.hline(4, 27, 19, cv.c("yellow", 4))
    cv.hline(4, 27, 27, cv.c("yellow", 3))
    for gx in (5, 6, 25, 26):
        cv.vline(gx, 19, 27, cv.c("yellow", 4))
    cv.fill_rect(11, 22, 10, 3, cv.c("blue", 2))
    cv.hline(13, 18, 23, cv.c("yellow", 5))
    cv.set_px(15, 23, cv.c("teal", 4))

    # Open recessed interior divided into 4 compartments (2x2 in 3/4 view)
    cv.fill_rect(6, 14, 20, 4, cv.c("darkwood", 0))
    cv.vline(15, 14, 18, cv.c("yellow", 3))
    cv.hline(6, 25, 16, cv.c("yellow", 3))

    # Helper to draw a white alabaster jar + animal deity stopper
    def jar(cx: int, y_base: int, head_kind: str) -> None:
        # Alabaster body
        for dy in range(6):
            y = y_base - dy
            hw = 3 if 1 <= dy <= 4 else 2
            for dx in range(-hw, hw + 1):
                if abs(dx) == hw:
                    col = cv.c("white", 1)
                else:
                    col = cv.c("white", 6 if dx <= 0 else 4)
                cv.set_px(cx + dx, y, col)
        cv.hline(cx - 2, cx + 2, y_base - 3, cv.c("cream", 4))
        # Distinct sculpted stopper heads
        hy = y_base - 6
        if head_kind == "jackal":
            cv.fill_rect(cx - 2, hy - 1, 4, 3, cv.c("kuro", 1))
            cv.vline(cx - 2, hy - 3, hy - 1, cv.c("kuro", 2))
            cv.vline(cx + 1, hy - 3, hy - 1, cv.c("kuro", 1))
            cv.set_px(cx - 3, hy, cv.c("kuro", 2))
            cv.set_px(cx - 1, hy - 1, cv.c("yellow", 5))
        elif head_kind == "falcon":
            cv.fill_ellipse(cx, hy, 2.3, 2.0, cv.c("yellow", 4))
            cv.set_px(cx - 2, hy, cv.c("orange", 4))
            cv.set_px(cx - 1, hy - 1, cv.c("ink", 0))
            cv.hline(cx - 2, cx + 2, hy + 1, cv.c("blue", 3))
        elif head_kind == "human":
            cv.fill_rect(cx - 2, hy - 1, 5, 3, cv.c("blue", 3))
            cv.hline(cx - 2, cx + 2, hy - 1, cv.c("yellow", 4))
            cv.fill_rect(cx - 1, hy, 3, 2, cv.c("cream", 5))
        else:  # baboon
            cv.fill_ellipse(cx, hy, 2.5, 2.2, cv.c("stone", 4))
            cv.fill_rect(cx - 2, hy, 2, 2, cv.c("cream", 4))
            cv.set_px(cx - 1, hy - 1, cv.c("yellow", 4))

    # Back two jars (jackal & falcon) staggered cleanly behind front two jars (human & baboon)
    jar(9, 13, "jackal")
    jar(19, 13, "falcon")
    jar(12, 18, "human")
    jar(22, 18, "baboon")
    return cv


# ---------------------------------------------------------------------------
# 19. de-ogv2-mirage-starlight-astrolabe (32x48, 2x3)
# ---------------------------------------------------------------------------
def draw_mirage_starlight_astrolabe(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(16.0, 42.0, 11.0, 3.8, "pavement")

    # Stepped mosaic stone pedestal base (y=34..44)
    cv.box34(6, 38, 20, 3, 5, "cream", grain="stone", seed=81)
    cv.box34(9, 34, 14, 2, 4, "cream", grain="stone", seed=83)
    for mx in (11, 15, 19):
        cv.set_px(mx, 41, cv.c("teal", 4))
        cv.set_px(mx + 1, 41, cv.c("blue", 3))

    # Turned brass cradle & pillar (y=26..34)
    cv.vline(15, 27, 34, cv.c("yellow", 4))
    cv.vline(16, 27, 34, cv.c("orange", 2))
    cv.line(11, 24, 15, 29, cv.c("yellow", 4))
    cv.line(20, 24, 16, 29, cv.c("orange", 3))

    # Large pierced-brass astrolabe disc (cx=15.5, cy=15.5, rx=10.5, ry=10.5)
    # Slight 3/4 thickness shadow ring on right
    cv.fill_ellipse(16.5, 16.0, 10.5, 10.5, cv.c("orange", 1))
    # Starry lapis tympan backdrop inside ring
    cv.fill_ellipse(15.5, 15.5, 9.5, 9.5, cv.c("navy", 1))
    cv.fill_ellipse(15.0, 15.0, 7.8, 7.8, cv.c("blue", 2))
    # Outer engraved brass limb ring
    ring_ellipse(cv, 15.5, 15.5, 10.5, 10.5, 2.2, cv.c("yellow", 4))
    ring_ellipse(cv, 15.5, 15.5, 10.5, 10.5, 0.9, cv.c("yellow", 1))
    # Degree tick highlights on limb
    for ang_i in range(0, 360, 30):
        rad = math.radians(ang_i)
        tx = int(round(15.5 + 9.2 * math.cos(rad)))
        ty = int(round(15.5 + 9.2 * math.sin(rad)))
        cv.set_px(tx, ty, cv.c("yellow", 5) if ang_i < 210 else cv.c("orange", 3))

    # Pierced golden rete zodiac ring (eccentric upper circle) & crossbars
    ring_ellipse(cv, 15.5, 13.5, 5.5, 5.5, 1.3, cv.c("yellow", 4))
    cv.hline(7, 24, 15, cv.c("orange", 3))
    cv.vline(15, 7, 24, cv.c("orange", 3))

    # Diagonal sighting alidade arm + star pointer gems
    cv.line(9, 21, 22, 10, cv.c("yellow", 5))
    cv.set_px(15, 15, cv.c("red", 4))
    for sx, sy in ((12, 12), (19, 13), (13, 19), (18, 18)):
        cv.set_px(sx, sy, cv.c("glass", 6))

    # Top brass suspension throne (`kursi`) & ring solidly anchored to limb (y=1..6)
    cv.fill_poly([(13, 6), (18, 6), (17, 4), (14, 4)], cv.c("orange", 2))
    cv.hline(14, 17, 5, cv.c("yellow", 4))
    ring_ellipse(cv, 15.5, 2.5, 1.8, 1.6, 0.9, cv.c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 20. de-ogv2-oasis-palm-hammock-shade (48x32, 3x2)
# ---------------------------------------------------------------------------
def draw_oasis_palm_hammock_shade(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.ground_shadow(23.5, 24.5, 19.0, 4.2, "pavement")

    # Small patterned kilim floor mat under hammock center
    cv.fill_poly([(13, 22), (31, 22), (33, 27), (11, 27)], cv.c("teal", 2))
    cv.fill_poly([(15, 23), (29, 23), (30, 26), (14, 26)], cv.c("cream", 4))
    cv.hline(17, 27, 24, cv.c("red", 3))

    # Carved palm-wood support posts at left (x=4..7) & right (x=40..43)
    for px_x in (4, 40):
        # Sandstone anchor block
        cv.box34(px_x - 1, 22, 6, 2, 4, "cream", grain="stone", seed=px_x)
        # Carved timber post
        cv.fill_rect(px_x, 6, 4, 17, cv.c("wood", 0))
        for y in range(6, 23):
            cv.set_px(px_x + 1, y, cv.c("cedar", 4 if y % 3 != 0 else 3))
            cv.set_px(px_x + 2, y, cv.c("cedar", 2))
        # Brass mounting ring & top finial
        cv.hline(px_x, px_x + 3, 6, cv.c("yellow", 4))
        cv.set_px(px_x + 1, 5, cv.c("yellow", 5))
        cv.set_px(px_x + 2, 11, cv.c("yellow", 5))

    # Lush oasis palm-frond shade tufts arching from top of both posts
    palm_arcs = [
        (5, 5, 13, 2), (5, 5, 15, 5), (5, 5, 1, 4),
        (41, 5, 33, 2), (41, 5, 31, 5), (41, 5, 46, 4),
    ]
    for x0, y0, x1, y1 in palm_arcs:
        cv.line(x0, y0, x1, y1, cv.c("foliage", 2), thick=2)
        cv.line(x0, y0, x1, y1, cv.c("foliage", 5))

    # Rope clews suspending hammock from brass rings
    for ry_off in (-2, 0, 2):
        cv.line(7, 11, 12, 13 + ry_off, cv.c("straw", 4))
        cv.line(40, 11, 35, 13 + ry_off, cv.c("straw", 3))

    # Curved 3/4 woven crimson-and-cream silk hammock bed (x=11..36, y=10..21)
    for x in range(11, 37):
        u = (x - 23.5) / 12.5
        sag = int(round(4.2 * (1.0 - u * u)))
        y_top = 10 + sag
        y_bot = 15 + sag
        stripe = ((x - 11) // 3) % 3
        for y in range(y_top, y_bot + 1):
            if y in (y_top, y_bot):
                col = cv.c("red", 0)
            elif stripe == 0:
                col = cv.c("red", 4 if y <= y_top + 2 else 2)
            elif stripe == 1:
                col = cv.c("cream", 5 if y <= y_top + 2 else 3)
            else:
                col = cv.c("teal", 4 if y <= y_top + 2 else 2)
            cv.set_px(x, y, col)
        # Golden fringe tassels along lower hammock edge
        if x % 2 == 0 and 13 <= x <= 34:
            cv.set_px(x, y_bot + 1, cv.c("yellow", 4))
            cv.set_px(x, y_bot + 2, cv.c("red", 3))

    # Plump cream-and-gold silk pillow at left end of hammock
    cv.fill_ellipse(14.5, 13.0, 3.2, 2.0, cv.c("cream", 6))
    cv.hline(13, 16, 13, cv.c("yellow", 4))

    # Small round engraved brass tea tray on stand at front-right (x=31..40, y=21..29)
    cv.line(33, 24, 32, 29, cv.c("wood", 1))
    cv.line(38, 24, 39, 29, cv.c("wood", 0))
    cv.fill_ellipse(35.5, 23.5, 4.8, 2.2, cv.c("orange", 2))
    cv.fill_ellipse(35.5, 23.0, 4.0, 1.7, cv.c("yellow", 4))
    # Tiny brass teapot & turquoise cup on tray
    cv.fill_rect(34, 20, 3, 3, cv.c("yellow", 5))
    cv.set_px(33, 21, cv.c("yellow", 5))
    cv.fill_rect(38, 21, 2, 2, cv.c("teal", 4))
    return cv


# ---------------------------------------------------------------------------
# Metadata & Batch Runner
# ---------------------------------------------------------------------------
ITEMS_SPEC: list[tuple[dict, object]] = [
    (
        {
            "id": "de-ogv2-magic-carpet-merchant-stall",
            "name": "실크로드 진홍 페르시아 양탄자 매대",
            "desc": "삼나무 틀에 진홍과 청금석 무늬 양탄자를 걸고 접은 융단을 쌓은 상점 매대",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["사막", "바자르", "양탄자", "매대", "실크로드"],
        },
        draw_magic_carpet_merchant_stall,
    ),
    (
        {
            "id": "de-ogv2-brass-lamp-lantern-stall",
            "name": "황금 요술램프와 색유리 등불 세공점",
            "desc": "줄무늬 차양 아래 황금 기름램프와 모자이크 색유리 등불을 진열한 공방 매대",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["사막", "바자르", "요술램프", "등불", "황동"],
        },
        draw_brass_lamp_lantern_stall,
    ),
    (
        {
            "id": "de-ogv2-jeweled-hookah-cushion-lounge",
            "name": "비단 방석과 황동 물담배 찻집 좌석",
            "desc": "킬림 깔개 위에 진홍과 청록 비단 방석, 팔각 황동상과 유리 물담배를 둔 좌석",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["사막", "찻집", "방석", "물담배", "휴식처"],
        },
        draw_jeweled_hookah_cushion_lounge,
    ),
    (
        {
            "id": "de-ogv2-turquoise-tile-dome-well",
            "name": "청록 타일 아치지붕 도르래 오아시스 우물",
            "desc": "유약 바른 청록 타일 돔 지붕과 황동 도르래, 구리 물주전자를 갖춘 사암 우물",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["사막", "오아시스", "우물", "청록타일", "사암"],
        },
        draw_turquoise_tile_dome_well,
    ),
    (
        {
            "id": "de-ogv2-caravan-royal-howdah-litter",
            "name": "금실 비단 차양 대상 귀족 가마",
            "desc": "운반 장대 위에 진홍 비단 휘장과 황금 술 장식 지붕을 얹은 화려한 귀족 가마",
            "w": 3,
            "h": 3,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["사막", "대상", "가마", "귀족", "비단차양"],
        },
        draw_caravan_royal_howdah_litter,
    ),
    (
        {
            "id": "de-ogv2-terracotta-olive-amphora-cluster",
            "name": "기하학 무늬 테라코타 암포라 단지군",
            "desc": "갈대 자리 위에 기하학 무늬 손잡이 암포라 세 개와 올리브 단지, 국자를 모은 소품",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "tags": ["사막", "암포라", "테라코타", "항아리", "올리브"],
        },
        draw_terracotta_olive_amphora_cluster,
    ),
    (
        {
            "id": "de-ogv2-golden-anubis-guardian-statue",
            "name": "황금 홀을 쥔 흑요석 자칼 수호신상",
            "desc": "계단형 사암 기단 위에서 황금 목장식과 지팡이를 쥔 검은 흑요석 자칼 신상",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["사막", "유적", "수호신상", "흑요석", "피라미드"],
        },
        draw_golden_anubis_guardian_statue,
    ),
    (
        {
            "id": "de-ogv2-lapis-scarab-obelisk-tall",
            "name": "청금석 태양원반 사암 오벨리스크",
            "desc": "도금 피라미드 꼭대기와 청금석 풍뎅이 원반, 고대 그림문자를 새긴 사암 방첨탑",
            "w": 2,
            "h": 4,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["사막", "유적", "오벨리스크", "청금석", "사암"],
        },
        draw_lapis_scarab_obelisk_tall,
    ),
    (
        {
            "id": "de-ogv2-sandstone-sphinx-lion-idol",
            "name": "네메스 두건 쓴 사암 스핑크스 석상",
            "desc": "줄무늬 왕실 두건을 쓰고 앞발을 뻗은 채 모래언덕에 엎드린 풍화된 사암 스핑크스",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["사막", "유적", "스핑크스", "사암석상", "피라미드"],
        },
        draw_sandstone_sphinx_lion_idol,
    ),
    (
        {
            "id": "de-ogv2-bazaar-silk-canopy-arch",
            "name": "주홍과 청색 비단 천막 바자르 아치문",
            "desc": "조각 사암 기둥 사이에 주홍과 푸른 비단 차양, 황동 등불을 드리운 시장 입구 아치",
            "w": 4,
            "h": 3,
            "foot_h": 1,
            "mode": "arch",
            "gate_kind": "structure",
            "tags": ["사막", "바자르", "아치문", "비단차양", "시장입구"],
        },
        draw_bazaar_silk_canopy_arch,
    ),
    (
        {
            "id": "de-ogv2-oasis-peacock-mosaic-fountain",
            "name": "공작 타일 수반 궁정 팔각 분수대",
            "desc": "청록과 청금석 모자이크 팔각 수반 한가운데 황동 연꽃 노즐에서 물이 솟는 분수대",
            "w": 3,
            "h": 3,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["사막", "오아시스", "궁정", "분수대", "모자이크"],
        },
        draw_oasis_peacock_mosaic_fountain,
    ),
    (
        {
            "id": "de-ogv2-desert-nomad-striped-tent",
            "name": "검붉은 직조 천 유목민 베두인 천막",
            "desc": "나무 지주대로 세운 검붉고 흰 줄무늬 직조 천막과 문 앞 양탄자, 황동 주전자",
            "w": 4,
            "h": 3,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["사막", "유목민", "천막", "베두인", "야영지"],
        },
        draw_desert_nomad_striped_tent,
    ),
    (
        {
            "id": "de-ogv2-frankincense-gold-burner",
            "name": "투각 뚜껑 유향 연기 황금 향로대",
            "desc": "세 발 받침과 별무늬 투각 뚜껑 사이로 붉은 숯불과 은은한 유향 연기가 피는 향로",
            "w": 1,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["사막", "궁정", "향로", "유향", "황금세공"],
        },
        draw_frankincense_gold_burner,
    ),
    (
        {
            "id": "de-ogv2-date-harvest-wicker-crates",
            "name": "대추야자와 석류 야자잎 과일 바구니대",
            "desc": "엮은 야자잎 바구니마다 호박빛 대추야자와 붉은 석류, 푸른 무화과를 가득 담은 매대",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "tags": ["사막", "바자르", "대추야자", "석류", "과일바구니"],
        },
        draw_date_harvest_wicker_crates,
    ),
    (
        {
            "id": "de-ogv2-copper-smith-hammered-tray-rack",
            "name": "망치질 구리 쟁반과 주전자 세공 가판",
            "desc": "문양 새긴 둥근 구리 쟁반들과 긴 부리 황동 커피 주전자, 잔을 진열한 세공 가판",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["사막", "바자르", "구리세공", "쟁반", "황동주전자"],
        },
        draw_copper_smith_hammered_tray_rack,
    ),
    (
        {
            "id": "de-ogv2-sand-sail-wind-skiff",
            "name": "삼각 흰 돛 사막 모래바다 바람썰매",
            "desc": "청동 덧신을 댄 날렵한 나무 선체에 붉은 줄무늬 삼각 돛과 조타봉을 단 모래 썰매",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["사막", "바람썰매", "모래바다", "삼각돛", "탈것"],
        },
        draw_sand_sail_wind_skiff,
    ),
    (
        {
            "id": "de-ogv2-palace-ivory-inlay-wardrobe",
            "name": "자개와 상아 별무늬 상감 삼나무 옷장",
            "desc": "뾰족아치 문짝에 상아와 자개 기하학 별무늬를 박고 황동 손잡이를 단 궁정 삼나무 옷장",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["사막", "궁정", "옷장", "상아상감", "삼나무가구"],
        },
        draw_palace_ivory_inlay_wardrobe,
    ),
    (
        {
            "id": "de-ogv2-canopic-alabaster-jar-chest",
            "name": "네 개 설화석고 수호단지 금테 묘실궤",
            "desc": "금테 두른 열린 삼나무 궤짝 안에 동물 머리 뚜껑의 흰 설화석고 단지 넷을 담은 유물",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "tags": ["사막", "유적", "설화석고", "수호단지", "피라미드"],
        },
        draw_canopic_alabaster_jar_chest,
    ),
    (
        {
            "id": "de-ogv2-mirage-starlight-astrolabe",
            "name": "사막 천문가 대형 황동 아스트롤라베",
            "desc": "모자이크 석재 기단 위에 정교한 눈금 고리와 조준 막대를 맞물린 대형 황동 천문기",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["사막", "천문기", "아스트롤라베", "황동", "별자리"],
        },
        draw_mirage_starlight_astrolabe,
    ),
    (
        {
            "id": "de-ogv2-oasis-palm-hammock-shade",
            "name": "비단 그물 해먹과 황동찻상 그늘 쉼터",
            "desc": "조각 나무 기둥 사이에 술 달린 진홍 비단 해먹을 매고 작은 황동 찻상을 곁들인 쉼터",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["사막", "오아시스", "해먹", "쉼터", "황동찻상"],
        },
        draw_oasis_palm_hammock_shade,
    ),
]


def main() -> None:
    ramps, allowed_rgb, _ = load_ramps("fable-city.json")
    items_meta = [meta for meta, _ in ITEMS_SPEC]

    # Strict worker metadata & unique desc verification
    validate_worker_meta(items_meta, 20, "desert_east")
    descs = [m["desc"] for m in items_meta]
    if len(set(descs)) != len(descs):
        raise RuntimeError("Duplicate desc detected in ITEMS_SPEC!")

    required_keys = {"id", "name", "desc", "w", "h", "foot_h", "mode", "gate_kind", "tags"}
    results: list[dict] = []
    for meta, fn in ITEMS_SPEC:
        if set(meta.keys()) != required_keys:
            raise RuntimeError(f"Key mismatch on {meta['id']}: {set(meta.keys())}")
        cv: Canvas = fn(ramps)  # type: ignore[operator]
        if (cv.w, cv.h) != (meta["w"] * 16, meta["h"] * 16):
            raise RuntimeError(f"Dimension mismatch for {meta['id']}: got {(cv.w, cv.h)}")
        cv.outline_silhouette(cv.c("wood", 0))
        rep = save_and_verify(cv, PIECES_DIR, meta["id"], allowed_rgb, min_colors=8)
        results.append(rep)
        print(f"  [OK] {rep['id']:42s} {rep['width']:2d}x{rep['height']:2d}  colors={rep['colors']:2d}  sha={rep['sha']}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps(items_meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n[W10 DONE] Generated & verified {len(results)} sprites + {META_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
