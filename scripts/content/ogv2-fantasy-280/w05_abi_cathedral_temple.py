#!/usr/bin/env python3
"""Worker W05 — Cathedral Sanctum, Temple Shrine & Sacred Library (18 sprites).

Track 1 (`atlas_biome_interior`) of `fantasy-ogv2-280`.
Locked 100% to `fable-city.json` (`pv=0`, `av=0`, `#000000=0px`, binary alpha 0/255).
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

OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-280" / "track1-interior"
PIECES_DIR = OUT_DIR / "pieces"
META_PATH = OUT_DIR / "meta_w05.json"


# ---------------------------------------------------------------------------
# Shared Cathedral / Marble / Gothic Craft Helpers
# ---------------------------------------------------------------------------

def marble_block(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    seed: int = 11,
    bevel_gold: bool = False,
) -> None:
    """Luminous 3/4 white-marble volume with stone[0]/stone[1] dark contours and coolwhite veining."""
    dk0 = cv.c("stone", 0)
    dk1 = cv.c("stone", 1)
    w2 = cv.c("white", 2)
    w3 = cv.c("white", 3)
    w4 = cv.c("white", 4)
    w5 = cv.c("white", 5)
    w6 = cv.c("white", 6)
    cw3 = cv.c("coolwhite", 3)
    cw4 = cv.c("coolwhite", 4)

    # Top plane
    for y in range(y0, y0 + top_h):
        for x in range(x0, x0 + w):
            if x == x0 or x == x0 + w - 1 or y == y0:
                cv.set_px(x, y, dk1 if (y == y0 and x0 < x < x0 + w - 1) else dk0)
            else:
                n = h2d(x, y, seed) % 13
                col = w6 if (y <= y0 + 2 or x <= x0 + w // 3) else w5
                # Diagonal marble vein
                if (x + y * 2 + seed) % 11 == 0 and n < 7:
                    col = cw4
                elif (x + y * 2 + seed) % 17 == 0 and n < 5:
                    col = cw3
                elif n == 0:
                    col = w4
                cv.set_px(x, y, col)

    lip_y = y0 + top_h
    if top_h >= 2:
        if bevel_gold:
            cv.hline(x0 + 1, x0 + w - 2, lip_y - 1, cv.c("yellow", 4))
            cv.hline(x0 + 2, x0 + w // 2, lip_y - 1, cv.c("yellow", 5))
        else:
            cv.hline(x0 + 1, x0 + w - 2, lip_y - 1, w6)

    # Front vertical face
    for y in range(lip_y, lip_y + front_h):
        ry = y - lip_y
        for x in range(x0, x0 + w):
            if x == x0 or x == x0 + w - 1 or y == lip_y + front_h - 1:
                cv.set_px(x, y, dk0)
            elif ry == 0:
                cv.set_px(x, y, cv.c("yellow", 2) if bevel_gold else w2)
            else:
                right_shade = 1 if x >= x0 + (w * 3) // 4 else 0
                bot_shade = 1 if ry >= (front_h * 2) // 3 else 0
                lvl = 4 - right_shade - bot_shade
                n = h2d(x, y, seed + 29) % 15
                if (x - x0 + ry * 2) % 12 == 0 and n < 6:
                    col = cw3 if lvl >= 3 else w2
                elif n == 1 and lvl < 5:
                    col = cv.c("white", lvl + 1)
                else:
                    col = cv.c("white", max(2, lvl))
                cv.set_px(x, y, col)


def gothic_niche(cv: Canvas, x0: int, y0: int, w: int, h: int, *, fill_ramp: str = "white", dark_interior: bool = False) -> None:
    """Pointed gothic arch panel carved into marble or oak."""
    cx = x0 + (w - 1) / 2.0
    arch_h = max(2, w // 2)
    outline = cv.c("stone", 1) if fill_ramp == "white" else cv.c("darkwood", 0)
    shadow = cv.c("coolwhite", 2) if fill_ramp == "white" else cv.c("darkwood", 1)
    body = cv.c("coolwhite", 3) if fill_ramp == "white" else cv.c("wood", 2)
    if dark_interior:
        shadow = cv.c("kuro", 0)
        body = cv.c("kuro", 1)
    for dy in range(h):
        y = y0 + dy
        if dy < arch_h:
            t = (dy + 0.6) / arch_h
            hw = max(0, int(round((w / 2.0 - 0.5) * math.sin(t * math.pi / 2.0))))
        else:
            hw = int(w // 2)
        xa = int(round(cx - hw))
        xb = int(round(cx + hw))
        for x in range(xa, xb + 1):
            if x == xa or x == xb or dy == 0 or dy == h - 1:
                cv.set_px(x, y, outline)
            elif dy == 1 or x == xa + 1:
                cv.set_px(x, y, shadow)
            else:
                cv.set_px(x, y, body)


def tiny_candle(cv: Canvas, x: int, y_base: int, wax_h: int = 3, holder: bool = True) -> None:
    """Crisp wax candle with glowing flame tip."""
    if holder:
        cv.set_px(x - 1, y_base, cv.c("yellow", 2))
        cv.set_px(x, y_base, cv.c("yellow", 4))
        cv.set_px(x + 1, y_base, cv.c("orange", 2))
    for i in range(1, wax_h + 1):
        cv.set_px(x, y_base - i, cv.c("cream", 6 if i == wax_h else 5))
    fy = y_base - wax_h - 1
    cv.set_px(x, fy, cv.c("yellow", 5))
    cv.set_px(x, fy - 1, cv.c("orange", 4))


# ---------------------------------------------------------------------------
# 1. abi-ogv2-cathedral-high-altar-gold (4x2 -> 64x32)
# ---------------------------------------------------------------------------

def draw_cathedral_high_altar_gold(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(4, 2, ramps)
    # Contact shadow
    cv.rect_shadow(3, 25, 58, 6)

    # Stepped white marble plinth
    marble_block(cv, 2, 24, 60, 2, 4, seed=101)
    # Main carved marble mensa (top y=10..17, front y=18..26)
    marble_block(cv, 5, 10, 54, 8, 9, seed=103, bevel_gold=True)

    # Left & right gothic trefoil marble niches with gold crosses
    for nx in (8, 14, 45, 51):
        gothic_niche(cv, nx, 19, 5, 7, fill_ramp="white")
        cv.vline(nx + 2, 21, 24, cv.c("yellow", 3))
        cv.hline(nx + 1, nx + 3, 22, cv.c("yellow", 4))

    # White-and-gold brocade altar cloth (antependium) draped over center (x=21..42)
    # Top runner across y=10..17
    for y in range(11, 18):
        for x in range(21, 43):
            if x in (21, 42):
                cv.set_px(x, y, cv.c("red", 2))
            elif x in (22, 41):
                cv.set_px(x, y, cv.c("yellow", 4))
            else:
                brocade = ((x + y) % 4 == 0)
                cv.set_px(x, y, cv.c("yellow", 5) if brocade else cv.c("white", 6))
    # Front hanging antependium (y=18..26)
    for y in range(18, 27):
        for x in range(21, 43):
            if y == 26:
                # Golden fringe tassels
                cv.set_px(x, y, cv.c("yellow", 4) if x % 2 == 0 else cv.c("orange", 2))
            elif x in (21, 42):
                cv.set_px(x, y, cv.c("maple", 1))
            elif x in (22, 41) or y == 25:
                cv.set_px(x, y, cv.c("red", 3))
            elif x in (23, 40):
                cv.set_px(x, y, cv.c("yellow", 3))
            else:
                fold = (x - 24) % 4 == 0
                cv.set_px(x, y, cv.c("white", 4 if fold else 5))

    # Radiant sun emblem embroidered on front cloth (cx=31..32, cy=21..22)
    cv.fill_ellipse(31.5, 21.5, 3.2, 2.4, cv.c("yellow", 4))
    for dx, dy in ((-4, 0), (5, 0), (0, -3), (1, -3), (-3, -2), (4, -2), (-3, 2), (4, 2)):
        cv.set_px(31 + dx, 21 + dy, cv.c("orange", 4))
    cv.fill_rect(31, 21, 2, 2, cv.c("blue", 4))
    cv.set_px(31, 21, cv.c("white", 6))

    # Small crimson-and-gold altar missal book on left mensa (x=13..19, y=12..16)
    cv.fill_poly([(13, 15), (18, 12), (20, 14), (15, 16)], cv.c("red", 2))
    cv.fill_poly([(14, 14), (18, 12), (19, 13), (15, 15)], cv.c("cream", 6))
    cv.set_px(16, 13, cv.c("yellow", 4))

    # Golden chalice on right mensa (x=44..47, y=10..15)
    cv.hline(44, 47, 15, cv.c("orange", 2))
    cv.vline(45, 12, 14, cv.c("yellow", 4))
    cv.fill_rect(44, 10, 4, 3, cv.c("yellow", 4))
    cv.hline(44, 47, 10, cv.c("yellow", 5))
    cv.set_px(45, 11, cv.c("red", 3))

    # Twin tall golden candlesticks (x=9 and x=54)
    for cx in (9, 54):
        # Base on altar top (y=13..15)
        cv.fill_ellipse(cx, 14, 2.5, 1.3, cv.c("yellow", 0))
        cv.hline(cx - 2, cx + 2, 14, cv.c("yellow", 3))
        cv.set_px(cx - 1, 13, cv.c("yellow", 5))
        # Stem & drip pan (y=8..13)
        cv.vline(cx - 1, 9, 13, cv.c("yellow", 0))
        cv.vline(cx, 8, 13, cv.c("yellow", 4))
        cv.vline(cx + 1, 9, 13, cv.c("orange", 2))
        cv.hline(cx - 2, cx + 2, 8, cv.c("yellow", 4))
        cv.set_px(cx - 2, 8, cv.c("yellow", 0))
        cv.set_px(cx + 2, 8, cv.c("yellow", 0))
        cv.set_px(cx - 1, 8, cv.c("yellow", 5))
        # Tall cream taper with crisp side contour (y=4..7)
        cv.vline(cx - 1, 5, 7, cv.c("stone", 2))
        cv.vline(cx, 4, 7, cv.c("cream", 6))
        cv.vline(cx + 1, 4, 7, cv.c("stone", 1))
        # Warm glowing flame (y=1..3)
        cv.fill_ellipse(cx, 2.5, 1.5, 1.8, cv.c("orange", 3))
        cv.set_px(cx, 1, cv.c("orange", 4))
        cv.set_px(cx, 2, cv.c("yellow", 5))
        cv.set_px(cx, 3, cv.c("white", 6))

    # Center Radiant Golden Sun Monstrance / Reliquary (cx=31..32, y=0..14)
    # Foot & stem on altar top
    cv.fill_ellipse(31.5, 14, 4.0, 1.6, cv.c("yellow", 0))
    cv.fill_ellipse(31.5, 13.7, 3.0, 1.1, cv.c("yellow", 4))
    cv.fill_rect(31, 9, 2, 5, cv.c("yellow", 4))
    cv.set_px(30, 11, cv.c("yellow", 0))
    cv.set_px(33, 11, cv.c("orange", 3))
    # Symmetrical 8-ray golden sunburst around (31.5, 5.5)
    for lx, ly, rx_p, ry_p, col_i in (
        (26, 5, 37, 5, 4),
        (26, 6, 37, 6, 3),
        (27, 2, 36, 2, 4),
        (27, 9, 36, 9, 3),
    ):
        cv.line(31, 5, lx, ly, cv.c("yellow", col_i))
        cv.line(32, 5, rx_p, ry_p, cv.c("yellow", col_i))
        cv.set_px(lx, ly, cv.c("orange", 2))
        cv.set_px(rx_p, ry_p, cv.c("orange", 2))
    # Tiny cross atop monstrance
    cv.vline(31, 0, 2, cv.c("yellow", 5))
    cv.vline(32, 0, 2, cv.c("orange", 3))
    cv.hline(30, 33, 1, cv.c("yellow", 4))
    # Golden halo & sapphire/host lunette
    cv.fill_ellipse(31.5, 5.5, 3.8, 3.2, cv.c("yellow", 0))
    cv.fill_ellipse(31.5, 5.5, 3.0, 2.5, cv.c("yellow", 5))
    cv.fill_ellipse(31.5, 5.5, 1.9, 1.7, cv.c("blue", 4))
    cv.fill_rect(31, 5, 2, 2, cv.c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 2. abi-ogv2-cathedral-pipe-organ-grand (4x3 -> 64x48)
# ---------------------------------------------------------------------------

def _draw_pipe_rank(cv: Canvas, x0: int, x1: int, y_top_fn, y_mouth_fn, y_bot: int, metal: str) -> None:
    """Draws symmetrical ranks of cylindrical brass or silver organ pipes."""
    px = x0
    idx = 0
    while px <= x1 - 1:
        pw = 2 if (x1 - x0) >= 8 else 2
        yt = max(3, int(y_top_fn(px)))
        ym = int(y_mouth_fn(px))
        if metal == "brass":
            lit = cv.c("yellow", 5 if idx % 2 == 0 else 4)
            shd = cv.c("orange", 3 if idx % 2 == 0 else 2)
            lip = cv.c("yellow", 0)
        else:
            lit = cv.c("coolwhite", 5 if idx % 2 == 0 else 4)
            shd = cv.c("steel", 4 if idx % 2 == 0 else 3)
            lip = cv.c("steel", 0)
        for y in range(yt, y_bot + 1):
            if y == ym:
                cv.set_px(px, y, lip)
                if px + 1 <= x1:
                    cv.set_px(px + 1, y, lip)
            else:
                cv.set_px(px, y, lit)
                if px + 1 <= x1:
                    cv.set_px(px + 1, y, shd)
        cv.set_px(px, yt, cv.c("darkwood", 0))
        px += pw
        idx += 1


def draw_cathedral_pipe_organ_grand(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(4, 3, ramps)
    cv.rect_shadow(3, 42, 58, 5)

    # Lower oak organ chest (x=3..60, y=27..44)
    cv.box34(3, 26, 58, 4, 15, "wood", seed=201, grain="wood")
    # Carved recessed panels on left & right case flanks
    for px in (5, 11, 49, 55):
        gothic_niche(cv, px, 31, 5, 11, fill_ramp="wood")

    # Five gothic pipe case sections:
    # Left outer tower (x=3..14, y=6..27), Left flat (x=15..24, y=10..27),
    # Center grand tower (x=25..38, y=2..27), Right flat (x=39..48, y=10..27), Right outer tower (x=49..60, y=6..27)
    towers = [
        (3, 14, 6, 27, "brass"),
        (15, 24, 11, 27, "silver"),
        (25, 38, 3, 27, "brass"),
        (39, 48, 11, 27, "silver"),
        (49, 60, 6, 27, "brass"),
    ]
    for xa, xb, yt, yb, mtype in towers:
        # Dark oak interior pipe box
        cv.fill_rect(xa, yt, xb - xa + 1, yb - yt + 1, cv.c("darkwood", 0))
        cv.fill_rect(xa + 1, yt + 2, xb - xa - 1, yb - yt - 2, cv.c("darkwood", 1))
        cx = (xa + xb) / 2.0
        hw = max(1.0, (xb - xa) / 2.0)
        _draw_pipe_rank(
            cv,
            xa + 2,
            xb - 2,
            lambda x, c=cx, w=hw, top=yt: top + 2 + int(abs(x - c) / w * 4),
            lambda x, c=cx, w=hw, bot=yb: bot - 3 - int((1.0 - abs(x - c) / w) * 2),
            yb - 1,
            mtype,
        )
        # Carved oak cornice & gothic tracery valence at top of each bay
        cv.fill_rect(xa, yt, xb - xa + 1, 3, cv.c("wood", 3))
        cv.hline(xa, xb, yt, cv.c("darkwood", 0))
        cv.hline(xa + 1, xb - 1, yt + 1, cv.c("cedar", 5))
        # Hanging gothic wood pipe-shade tracery
        for x in range(xa + 1, xb):
            drop = 2 + int((x - xa) % 3 == 1)
            for dy in range(drop):
                cv.set_px(x, yt + 2 + dy, cv.c("wood", 2 if dy == drop - 1 else 4))
        # Vertical oak pilasters
        cv.vline(xa, yt, yb, cv.c("darkwood", 0))
        cv.vline(xa + 1, yt + 1, yb, cv.c("wood", 4))
        cv.vline(xb - 1, yt + 1, yb, cv.c("wood", 2))
        cv.vline(xb, yt, yb, cv.c("darkwood", 0))

    # Towering gothic crown & golden finials on the 3 main towers
    for c_mid, top_y in ((8, 3), (31, 0), (54, 3)):
        cv.fill_poly([(c_mid, top_y), (c_mid - 4, top_y + 4), (c_mid + 5, top_y + 4)], cv.c("wood", 4))
        cv.line(c_mid, top_y, c_mid - 4, top_y + 4, cv.c("darkwood", 0))
        cv.line(c_mid + 1, top_y, c_mid + 5, top_y + 4, cv.c("darkwood", 0))
        cv.set_px(c_mid, top_y, cv.c("yellow", 5))
        cv.set_px(c_mid + 1, top_y + 1, cv.c("yellow", 4))
    # Center golden sunburst medallion on crown
    cv.fill_rect(31, 4, 2, 2, cv.c("yellow", 5))
    cv.set_px(30, 4, cv.c("orange", 4))
    cv.set_px(33, 4, cv.c("orange", 4))

    # Protruding 3/4 Dual-Manual Console Desk (x=17..46, y=28..44)
    cv.box34(17, 28, 30, 4, 13, "darkwood", seed=205, grain="wood")
    # Music desk & open illuminated choir score (x=26..37, y=27..31)
    cv.fill_rect(25, 27, 14, 5, cv.c("wood", 1))
    cv.fill_rect(26, 28, 5, 3, cv.c("cream", 6))
    cv.fill_rect(32, 28, 5, 3, cv.c("cream", 5))
    cv.set_px(27, 29, cv.c("red", 3))
    cv.hline(33, 35, 29, cv.c("stone", 2))

    # Brass stop knobs on left/right jambs (x=19..21, x=42..44)
    for sy in (33, 35):
        for sx in (19, 21, 42, 44):
            cv.set_px(sx, sy, cv.c("yellow", 5))

    # Stepped Dual-Manual Ivory & Ebony Keyboards (x=22..41, y=32..36)
    cv.fill_rect(21, 32, 22, 5, cv.c("darkwood", 0))
    for my in (33, 35):
        for kx in range(22, 42):
            cv.set_px(kx, my, cv.c("white", 6) if kx % 2 == 0 else cv.c("cream", 5))
            if kx % 3 != 0:
                cv.set_px(kx, my - 1, cv.c("ink", 0))

    # Recessed wooden pedalboard (x=24..39, y=41..44)
    cv.fill_rect(23, 40, 18, 4, cv.c("ink", 0))
    for px in range(24, 39, 2):
        cv.vline(px, 41, 43, cv.c("cedar", 4))

    # 3/4 Oak Organist Bench in front (x=22..41, y=39..46)
    cv.box34(22, 38, 20, 4, 4, "cedar", seed=209, grain="wood")
    # Bench legs
    cv.fill_rect(23, 42, 3, 4, cv.c("darkwood", 1))
    cv.fill_rect(38, 42, 3, 4, cv.c("darkwood", 1))
    cv.vline(23, 42, 45, cv.c("darkwood", 0))
    cv.vline(40, 42, 45, cv.c("darkwood", 0))
    # Crimson velvet pad on bench center
    cv.fill_rect(25, 39, 14, 2, cv.c("red", 3))
    cv.hline(26, 37, 39, cv.c("red", 4))
    return cv


# ---------------------------------------------------------------------------
# 3. abi-ogv2-goddess-wings-marble-statue (2x3 -> 32x48)
# ---------------------------------------------------------------------------

def draw_goddess_wings_marble_statue(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(15.5, 43.5, 11.5, 3.0)

    # Octagonal stepped white marble plinth (y=31..45)
    # Bottom wide octagon step
    cv.fill_poly([(5, 42), (9, 39), (22, 39), (26, 42), (26, 44), (22, 45), (9, 45), (5, 44)], cv.c("stone", 0))
    cv.fill_poly([(6, 42), (9, 40), (22, 40), (25, 42), (25, 43), (22, 44), (9, 44), (6, 43)], cv.c("white", 4))
    # Main octagonal pedestal column (x=6..25, y=31..42)
    marble_block(cv, 6, 31, 20, 5, 8, seed=301, bevel_gold=True)
    # Chamfered octagonal corners on pedestal
    for y in range(31, 43):
        cv.set_px(6, y, TRANSPARENT if y in (31, 42) else cv.c("stone", 0))
        cv.set_px(25, y, TRANSPARENT if y in (31, 42) else cv.c("stone", 0))
    # Carved gothic arch & sapphire gem on pedestal front
    gothic_niche(cv, 12, 37, 8, 5, fill_ramp="white")
    cv.fill_rect(15, 38, 2, 2, cv.c("blue", 4))
    cv.set_px(15, 38, cv.c("yellow", 4))

    # Grand Sculpted Marble Wings (sweeping out x=2..12 and x=19..29, y=5..26)
    # Left wing silhouette
    l_wing = [(13, 14), (9, 6), (4, 5), (2, 10), (3, 17), (6, 23), (11, 25)]
    r_wing = [(18, 14), (22, 6), (27, 5), (29, 10), (28, 17), (25, 23), (20, 25)]
    cv.fill_poly(l_wing, cv.c("stone", 1))
    cv.fill_poly(r_wing, cv.c("stone", 0))
    cv.fill_poly([(13, 15), (9, 7), (5, 6), (3, 10), (4, 16), (7, 22), (11, 24)], cv.c("white", 6))
    cv.fill_poly([(18, 15), (22, 7), (26, 6), (28, 10), (27, 16), (24, 22), (20, 24)], cv.c("white", 4))
    # Layered feather tiers
    for ry in (10, 14, 18, 21):
        cv.line(4, ry, 11, ry + 2, cv.c("coolwhite", 3))
        cv.line(5, ry - 1, 11, ry + 1, cv.c("white", 6))
        cv.line(27, ry, 20, ry + 2, cv.c("coolwhite", 2))
        cv.line(26, ry - 1, 20, ry + 1, cv.c("white", 5))

    # Flowing pleated marble robes (x=10..21, y=13..33)
    cv.fill_poly([(12, 13), (19, 13), (22, 32), (9, 32)], cv.c("stone", 0))
    for y in range(14, 33):
        half = 3 + (y - 14) * 3 // 18
        xa, xb = 15 - half, 16 + half
        for x in range(xa, xb + 1):
            if x == xa or x == xb or y == 32:
                cv.set_px(x, y, cv.c("stone", 1 if x == xa else 0))
            else:
                pleat = (x - xa) % 3 == 0
                if x < 16:
                    col = cv.c("coolwhite", 4) if pleat else cv.c("white", 6)
                else:
                    col = cv.c("coolwhite", 2) if pleat else cv.c("white", 4)
                cv.set_px(x, y, col)
    # Golden hem & sash
    cv.hline(11, 20, 31, cv.c("yellow", 4))

    # Golden Halo & Serene Sculpted Marble Head (cx=15.5, cy=8)
    cv.fill_ellipse(15.5, 7.8, 5.4, 4.8, cv.c("yellow", 1))
    cv.fill_ellipse(15.5, 7.8, 4.5, 4.0, cv.c("yellow", 4))
    cv.fill_ellipse(15.5, 8.0, 3.3, 3.0, cv.c("yellow", 5))
    cv.set_px(15, 2, cv.c("yellow", 5))
    cv.set_px(16, 2, cv.c("yellow", 4))
    # Sculpted marble hair & serene face
    cv.fill_ellipse(15.5, 9.0, 2.8, 3.0, cv.c("coolwhite", 2))
    cv.fill_ellipse(15.5, 9.0, 2.0, 2.2, cv.c("white", 6))
    cv.set_px(16, 9, cv.c("coolwhite", 4))
    # Golden diadem crown
    cv.hline(14, 17, 6, cv.c("yellow", 5))
    cv.set_px(15, 5, cv.c("orange", 4))

    # Sculpted arms clasping the Glowing Golden Chalice (x=13..18, y=14..20)
    cv.line(12, 15, 14, 18, cv.c("white", 6))
    cv.line(19, 15, 17, 18, cv.c("white", 4))
    # Radiant aura around chalice
    cv.set_px(13, 14, cv.c("glass", 6))
    cv.set_px(18, 14, cv.c("glass", 6))
    cv.set_px(15, 13, cv.c("white", 6))
    # Golden chalice cup & base
    cv.fill_rect(14, 15, 4, 3, cv.c("yellow", 5))
    cv.set_px(17, 16, cv.c("orange", 3))
    cv.hline(14, 17, 15, cv.c("blue", 5))
    cv.vline(15, 18, 19, cv.c("yellow", 4))
    cv.hline(14, 17, 20, cv.c("orange", 3))
    return cv


# ---------------------------------------------------------------------------
# 4. abi-ogv2-carved-oak-church-pew (3x1 -> 48x16)
# ---------------------------------------------------------------------------

def draw_carved_oak_church_pew(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 1, ramps)
    cv.rect_shadow(3, 12, 42, 3)

    # Angled oak backrest (x=5..42, y=2..8)
    cv.box34(5, 2, 38, 2, 5, "wood", seed=401, grain="wood")
    # Recessed gothic panels along backrest front
    for bx in range(7, 39, 6):
        cv.fill_rect(bx, 5, 4, 2, cv.c("darkwood", 2))
        cv.hline(bx, bx + 3, 4, cv.c("darkwood", 1))
    # Gilded top rail accent
    cv.hline(6, 41, 2, cv.c("cedar", 5))

    # 3/4 Seat plane (x=5..42, y=7..12) with plush crimson velvet cushion
    cv.box34(5, 8, 38, 3, 3, "wood", seed=403, grain="wood")
    # Crimson velvet seat cushion (x=6..41, y=7..10)
    for y in range(7, 11):
        for x in range(6, 42):
            if y == 7:
                cv.set_px(x, y, cv.c("maple", 1))
            elif y == 10:
                cv.set_px(x, y, cv.c("yellow", 4) if x % 4 == 0 else cv.c("maple", 2))
            else:
                tuft = (x - 8) % 5 == 0 and y == 8
                cv.set_px(x, y, cv.c("maple", 1) if tuft else cv.c("red", 4 if y == 8 else 3))

    # Wooden kneeler bar underneath (x=7..40, y=12..13)
    cv.hline(7, 40, 12, cv.c("darkwood", 1))
    cv.hline(7, 40, 13, cv.c("red", 2))

    # Left & Right Carved Fleur-de-Lis Oak End Panels (x=2..6 and x=41..45)
    for ex, lit_left in ((2, True), (41, False)):
        # Upright standard body (y=4..14)
        cv.fill_rect(ex, 4, 5, 11, cv.c("darkwood", 0))
        cv.fill_rect(ex + 1, 5, 3, 9, cv.c("wood", 4 if lit_left else 3))
        # Curved armrest bevel (y=7..9)
        cv.hline(ex + 1, ex + 3, 7, cv.c("cedar", 5))
        cv.vline(ex + 1, 5, 13, cv.c("cedar", 4))
        # Carved Fleur-de-Lis finial on top (y=0..4)
        cx = ex + 2
        cv.vline(cx, 0, 4, cv.c("cedar", 5))
        cv.set_px(cx, 0, cv.c("yellow", 4))
        cv.set_px(cx - 1, 1, cv.c("darkwood", 0))
        cv.set_px(cx + 1, 1, cv.c("darkwood", 0))
        cv.hline(cx - 2, cx + 2, 2, cv.c("yellow", 4))
        cv.set_px(cx - 2, 3, cv.c("wood", 5))
        cv.set_px(cx + 2, 3, cv.c("wood", 2))
        cv.hline(cx - 1, cx + 1, 4, cv.c("yellow", 3))
    return cv


# ---------------------------------------------------------------------------
# 5. abi-ogv2-holy-water-marble-font (1x2 -> 16x32)
# ---------------------------------------------------------------------------

def draw_holy_water_marble_font(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(1, 2, ramps)
    cv.ground_shadow(7.5, 28.0, 5.5, 2.0)

    # Stepped octagonal marble base (x=3..12, y=24..29)
    marble_block(cv, 3, 25, 10, 2, 3, seed=501)
    cv.set_px(3, 25, TRANSPARENT)
    cv.set_px(12, 25, TRANSPARENT)

    # Fluted marble column shaft (x=5..10, y=15..25)
    for y in range(15, 26):
        for x in range(5, 11):
            if x in (5, 10):
                cv.set_px(x, y, cv.c("stone", 0))
            elif x == 6:
                cv.set_px(x, y, cv.c("white", 6))
            elif x == 7:
                cv.set_px(x, y, cv.c("coolwhite", 3))
            elif x == 8:
                cv.set_px(x, y, cv.c("white", 5))
            else:
                cv.set_px(x, y, cv.c("white", 2))
    # Golden collar ring below bowl
    cv.hline(5, 10, 15, cv.c("yellow", 4))
    cv.set_px(6, 15, cv.c("yellow", 5))
    cv.hline(5, 10, 24, cv.c("yellow", 3))

    # Scalloped shell-carved white marble basin (x=1..14, y=6..15)
    for y in range(9, 15):
        ry = y - 9
        inset = ry // 2
        xa, xb = 1 + inset, 14 - inset
        for x in range(xa, xb + 1):
            if x == xa or x == xb or y == 14:
                cv.set_px(x, y, cv.c("stone", 0))
            else:
                # Radial shell scallop ribs
                rib = (x + (ry // 2)) % 2 == 0
                if x < 8:
                    col = cv.c("white", 6 if rib else 4)
                else:
                    col = cv.c("white", 4 if rib else 2)
                cv.set_px(x, y, col)

    # Elliptical scalloped golden rim (cx=7.5, cy=8.0, rx=6.5, ry=3.2)
    cv.fill_ellipse(7.5, 8.0, 6.5, 3.3, cv.c("stone", 0))
    cv.fill_ellipse(7.5, 8.0, 5.6, 2.6, cv.c("yellow", 4))
    # Scalloped inner marble lip
    cv.fill_ellipse(7.5, 8.0, 4.8, 2.1, cv.c("white", 6))
    # Sparkling azure holy water pool
    cv.fill_ellipse(7.5, 8.2, 4.0, 1.6, cv.c("blue", 3))
    cv.fill_ellipse(7.0, 8.0, 3.0, 1.2, cv.c("glass", 5))
    cv.set_px(6, 7, cv.c("white", 6))
    cv.set_px(9, 8, cv.c("glass", 6))
    cv.set_px(7, 9, cv.c("blue", 5))
    # Tiny golden cross emblem on front of shell bowl
    cv.set_px(7, 12, cv.c("yellow", 5))
    cv.set_px(8, 12, cv.c("orange", 3))
    return cv


# ---------------------------------------------------------------------------
# 6. abi-ogv2-confessional-carved-booth (2x3 -> 32x48)
# ---------------------------------------------------------------------------

def draw_confessional_carved_booth(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.rect_shadow(2, 42, 28, 5)

    # Main dark-oak twin-bay cabinet body (x=2..29, y=12..45)
    cv.box34(2, 11, 28, 4, 31, "darkwood", seed=601, grain="wood")

    # Pitched 3/4 gothic gable roof over center & side pinnacles (y=1..13)
    # 3/4 sloped roof plane behind gable
    cv.fill_poly([(3, 12), (9, 7), (22, 7), (28, 12)], cv.c("wood", 3))
    cv.hline(9, 22, 7, cv.c("darkwood", 0))
    # Center pointed gable pediment
    cv.fill_poly([(15, 5), (8, 12), (23, 12)], cv.c("wood", 4))
    cv.line(15, 5, 8, 12, cv.c("darkwood", 0))
    cv.line(16, 5, 23, 12, cv.c("darkwood", 0))
    cv.line(15, 6, 9, 12, cv.c("cedar", 5))
    # Golden cross finial at peak (x=14..17, y=1..5)
    cv.vline(15, 1, 5, cv.c("yellow", 5))
    cv.vline(16, 1, 5, cv.c("orange", 3))
    cv.hline(14, 17, 2, cv.c("yellow", 5))
    # Side oak finials
    for fx in (3, 28):
        cv.vline(fx, 8, 11, cv.c("cedar", 4))
        cv.set_px(fx, 8, cv.c("yellow", 4))

    # Center dividing pilaster & outer pilasters
    for px in (2, 15, 28):
        cv.fill_rect(px, 14, 2, 30, cv.c("wood", 2))
        cv.vline(px, 14, 44, cv.c("darkwood", 0))

    # Left Bay (x=4..14, y=16..43): Priest's carved oak door with lattice screen window
    cv.fill_rect(4, 16, 11, 27, cv.c("wood", 2))
    cv.hline(4, 14, 16, cv.c("darkwood", 0))
    # Gothic arched lattice window (x=6..12, y=18..29) with warm interior amber glow
    gothic_niche(cv, 6, 18, 7, 11, fill_ramp="wood", dark_interior=True)
    for y in range(20, 28):
        for x in range(7, 12):
            if (x + y) % 2 == 0:
                cv.set_px(x, y, cv.c("cedar", 4))
            else:
                cv.set_px(x, y, cv.c("orange", 3 if y < 24 else 1))
    # Lower recessed oak panel & brass latch
    cv.fill_rect(6, 32, 7, 9, cv.c("darkwood", 2))
    cv.hline(6, 12, 32, cv.c("darkwood", 0))
    cv.set_px(13, 31, cv.c("yellow", 5))
    cv.set_px(13, 32, cv.c("orange", 3))

    # Right Bay (x=17..27, y=16..43): Penitent's arched opening with crimson velvet curtain
    gothic_niche(cv, 17, 16, 11, 27, fill_ramp="wood", dark_interior=True)
    # Interior wooden kneeler glimpsed at bottom right
    cv.fill_rect(19, 39, 7, 3, cv.c("wood", 3))
    cv.hline(19, 25, 39, cv.c("cedar", 4))
    # Draped crimson velvet curtains tied back to left & right sides of arch
    for y in range(18, 42):
        # Left drape fold
        w_l = 5 if y < 29 else (3 if y < 35 else 4)
        for dx in range(w_l):
            x = 18 + dx
            col = cv.c("red", 4 if dx == 1 else (3 if dx % 2 == 0 else 2))
            if dx == w_l - 1:
                col = cv.c("maple", 1)
            cv.set_px(x, y, col)
        # Right drape fold
        w_r = 4 if y < 29 else 2
        for dx in range(w_r):
            x = 26 - dx
            col = cv.c("red", 3 if dx == 1 else 2)
            if dx == w_r - 1:
                col = cv.c("maple", 0)
            cv.set_px(x, y, col)
    # Golden curtain rod & tieback tassel
    cv.hline(18, 26, 18, cv.c("yellow", 4))
    cv.hline(18, 21, 30, cv.c("yellow", 4))
    cv.set_px(21, 31, cv.c("yellow", 5))
    cv.set_px(25, 30, cv.c("yellow", 4))

    # Moulded dark-oak plinth base (y=43..45)
    cv.fill_rect(2, 43, 28, 2, cv.c("darkwood", 1))
    cv.hline(2, 29, 44, cv.c("darkwood", 0))
    return cv


# ---------------------------------------------------------------------------
# 7. abi-ogv2-votive-candle-tier-stand (2x2 -> 32x32)
# ---------------------------------------------------------------------------

def draw_votive_candle_tier_stand(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(4, 26, 24, 5)

    # Wrought-iron legs, gothic scrolled back-arch & brackets (y=2..29)
    iron0 = cv.c("kuro", 0)
    iron2 = cv.c("kuro", 2)
    iron4 = cv.c("kuro", 4)
    # Wrought-iron dark scrollwork grille under tiers (x=6..25, y=20..26)
    cv.fill_rect(6, 20, 20, 6, cv.c("kuro", 1))
    for gx in range(7, 25, 3):
        cv.vline(gx, 20, 25, iron0)
    # Wrought-iron arched rail behind top tier (x=6..25, y=2..7) so top candles pop cleanly
    cv.fill_rect(6, 3, 20, 4, iron0)
    cv.fill_rect(7, 4, 18, 3, cv.c("kuro", 1))
    cv.hline(10, 21, 2, iron0)
    cv.vline(15, 0, 3, cv.c("yellow", 4))
    cv.hline(14, 16, 1, cv.c("yellow", 5))

    for lx in (5, 26):
        cv.vline(lx, 12, 29, iron0)
        cv.vline(lx + (1 if lx < 16 else -1), 13, 28, iron2)
        # Brass foot pads
        cv.hline(lx - 1, lx + 1, 29, cv.c("yellow", 3))
    # Back inner legs
    cv.vline(9, 18, 27, iron0)
    cv.vline(22, 18, 27, iron0)
    # Lower horizontal stretcher & small brass taper/sand box (y=24..28)
    cv.hline(5, 26, 25, iron0)
    cv.hline(6, 25, 24, iron4)
    cv.box34(11, 22, 10, 2, 4, "wood", seed=701, grain="wood")
    cv.hline(12, 19, 23, cv.c("yellow", 4))

    # Three stepped wrought-iron sand trays (back-top, middle, front-bottom)
    tiers = [
        (6, 6, 20, 4, [8, 11, 14, 17, 20, 23]),          # Top back tier (6 candles)
        (5, 11, 22, 4, [7, 10, 13, 16, 19, 22, 24]),     # Middle tier (7 candles)
        (4, 16, 24, 5, [6, 9, 12, 15, 18, 21, 24, 26]),  # Front tier (8 candles)
    ]
    for tx, ty, tw, th, candle_xs in tiers:
        # Tray iron box
        cv.fill_rect(tx, ty, tw, th, iron0)
        cv.fill_rect(tx + 1, ty + 1, tw - 2, 2, cv.c("straw", 4))
        # Sand texture
        for sx in range(tx + 1, tx + tw - 1):
            if (sx + ty) % 3 == 0:
                cv.set_px(sx, ty + 1, cv.c("cream", 4))
        # Front iron face with brass corner rivets
        cv.hline(tx + 1, tx + tw - 2, ty + th - 2, iron2)
        cv.set_px(tx + 1, ty + th - 2, cv.c("yellow", 4))
        cv.set_px(tx + tw - 2, ty + th - 2, cv.c("yellow", 4))

        # Populate tiny glowing wax votive candles on this tier
        for idx, cx in enumerate(candle_xs):
            wh = 2
            cy = ty + 1
            if ty == 16 and idx % 2 == 1:
                cv.set_px(cx, cy, cv.c("red", 3))
            else:
                cv.set_px(cx, cy, cv.c("yellow", 3))
            for k in range(1, wh + 1):
                cv.set_px(cx, cy - k, cv.c("cream", 6 if k == wh else 5))
            # Flickering flame with warm amber halo
            fy = cy - wh - 1
            cv.set_px(cx - 1, fy, cv.c("orange", 2))
            cv.set_px(cx + 1, fy, cv.c("orange", 2))
            cv.set_px(cx, fy, cv.c("white", 6) if idx % 2 == 0 else cv.c("yellow", 5))
            cv.set_px(cx, fy - 1, cv.c("orange", 4))
    return cv


# ---------------------------------------------------------------------------
# 8. abi-ogv2-sacred-flame-gold-brazier (1x2 -> 16x32)
# ---------------------------------------------------------------------------

def draw_sacred_flame_gold_brazier(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(1, 2, ramps)
    cv.ground_shadow(7.5, 28.0, 5.8, 2.2)

    # Stepped white-marble plinth disc (x=2..13, y=24..29) grounding tripod feet cleanly
    marble_block(cv, 2, 25, 12, 2, 3, seed=801)
    cv.set_px(2, 25, TRANSPARENT)
    cv.set_px(13, 25, TRANSPARENT)

    # Dark wrought-iron inner core support under bowl (prevents bright holes between tripod legs)
    cv.fill_rect(5, 19, 6, 6, cv.c("cha", 1))

    # Gilded tripod legs with lion-paw feet (y=18..26)
    cv.line(4, 18, 2, 25, cv.c("yellow", 0))
    cv.line(5, 18, 3, 25, cv.c("yellow", 4))
    cv.line(11, 18, 13, 25, cv.c("yellow", 0))
    cv.line(10, 18, 12, 25, cv.c("orange", 3))
    # Center front leg
    cv.vline(7, 19, 26, cv.c("yellow", 5))
    cv.vline(8, 19, 26, cv.c("orange", 2))
    # Stretcher ring at y=22
    cv.hline(4, 11, 22, cv.c("yellow", 3))
    cv.set_px(6, 22, cv.c("yellow", 5))

    # Fluted gilded bronze fire bowl (x=1..14, y=12..19)
    for y in range(13, 19):
        ry = y - 13
        inset = ry // 2
        xa, xb = 1 + inset, 14 - inset
        for x in range(xa, xb + 1):
            if x == xa or x == xb or y == 18:
                cv.set_px(x, y, cv.c("orange", 0))
            else:
                flute = (x % 2 == 0)
                if x < 8:
                    col = cv.c("yellow", 5 if flute else 3)
                else:
                    col = cv.c("orange", 4 if flute else 2)
                cv.set_px(x, y, col)
    # Bowl rim & glowing coal bed (y=11..14)
    cv.fill_ellipse(7.5, 12.5, 6.5, 2.5, cv.c("orange", 0))
    cv.fill_ellipse(7.5, 12.5, 5.6, 1.9, cv.c("yellow", 4))
    cv.fill_ellipse(7.5, 12.5, 4.5, 1.3, cv.c("red", 3))
    cv.fill_ellipse(7.5, 12.3, 3.5, 1.0, cv.c("orange", 5))

    # Towering Sacred Golden-White Flame (y=1..13) with rich crimson-amber outer edge
    cv.fill_poly([(7, 0), (2, 9), (3, 12), (12, 12), (13, 8), (8, 1)], cv.c("orange", 2))
    cv.fill_poly([(7, 1), (3, 9), (4, 12), (11, 12), (12, 8), (8, 2)], cv.c("orange", 4))
    cv.fill_poly([(7, 2), (4, 9), (5, 12), (10, 12), (11, 8), (8, 3)], cv.c("yellow", 4))
    cv.fill_poly([(7, 3), (5, 9), (6, 12), (9, 12), (10, 9)], cv.c("yellow", 5))
    # Pure-white sacred core
    cv.fill_poly([(7, 5), (6, 9), (6, 12), (9, 12), (9, 9), (8, 6)], cv.c("cream", 6))
    cv.fill_rect(7, 7, 2, 5, cv.c("white", 6))
    cv.set_px(7, 5, cv.c("white", 6))
    # Rising sacred sparks
    cv.set_px(4, 3, cv.c("orange", 3))
    cv.set_px(11, 4, cv.c("orange", 3))
    cv.set_px(7, 0, cv.c("orange", 3))
    return cv


# ---------------------------------------------------------------------------
# 9. abi-ogv2-reliquary-glass-shrine (2x2 -> 32x32)
# ---------------------------------------------------------------------------

def draw_reliquary_glass_shrine(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(4, 26, 24, 5)

    # Carved stone & white-marble pedestal base (x=4..27, y=19..29)
    marble_block(cv, 4, 19, 24, 3, 7, seed=901, bevel_gold=True)
    for nx in (6, 13, 20):
        gothic_niche(cv, nx, 23, 5, 5, fill_ramp="white")
    # Small golden seal on center niche
    cv.fill_rect(15, 24, 2, 2, cv.c("yellow", 4))

    # Brass-and-Crystal Gothic Reliquary Case (x=6..25, y=2..20)
    # Gilded lower tray frame
    cv.fill_rect(5, 18, 22, 3, cv.c("orange", 2))
    cv.hline(5, 26, 18, cv.c("yellow", 5))
    cv.hline(5, 26, 20, cv.c("yellow", 0))

    # Transparent-style crystal glass enclosure (x=6..25, y=8..18)
    for y in range(8, 18):
        for x in range(6, 26):
            # Specular diagonal glass sheen
            d = (x + y) % 9
            if d == 0:
                col = cv.c("glass", 6)
            elif d == 1:
                col = cv.c("glass", 5)
            elif x < 16:
                col = cv.c("glass", 4)
            else:
                col = cv.c("glass", 3)
            cv.set_px(x, y, col)

    # Back mullion dimly visible inside glass
    cv.vline(15, 8, 15, cv.c("glass", 2))

    # Plush crimson velvet pillow inside case (x=9..22, y=14..18)
    cv.fill_ellipse(15.5, 16.2, 6.2, 2.0, cv.c("maple", 0))
    cv.fill_ellipse(15.5, 16.0, 5.5, 1.5, cv.c("red", 3))
    cv.hline(11, 19, 15, cv.c("red", 4))
    # Gold corner tassels on pillow
    cv.set_px(9, 17, cv.c("yellow", 4))
    cv.set_px(22, 17, cv.c("yellow", 4))

    # Jeweled Golden Saint's Crown resting on pillow (x=11..20, y=10..15)
    cv.fill_rect(11, 13, 10, 3, cv.c("orange", 3))
    cv.hline(11, 20, 14, cv.c("yellow", 5))
    cv.hline(11, 20, 15, cv.c("yellow", 0))
    # Crown points / fleurs
    for px in (11, 14, 17, 20):
        cv.vline(px, 10 if px in (14, 17) else 11, 13, cv.c("yellow", 5))
    # Arched gold band & cross orb at crown peak
    cv.hline(14, 17, 10, cv.c("yellow", 4))
    cv.set_px(15, 9, cv.c("white", 6))
    # Sapphire & ruby gems on crown band
    cv.set_px(13, 14, cv.c("blue", 4))
    cv.set_px(15, 14, cv.c("red", 4))
    cv.set_px(16, 14, cv.c("red", 3))
    cv.set_px(18, 14, cv.c("blue", 4))

    # Gilded brass corner mullions & gothic arch vitrine roof (y=2..18)
    for mx in (6, 25):
        cv.vline(mx, 7, 18, cv.c("yellow", 0))
        cv.vline(mx + (1 if mx == 6 else -1), 8, 17, cv.c("yellow", 4 if mx == 6 else 2))

    # Gothic gabled brass roof & cresting (y=2..8)
    cv.fill_poly([(6, 8), (11, 4), (20, 4), (25, 8)], cv.c("orange", 3))
    cv.fill_poly([(15, 3), (10, 8), (21, 8)], cv.c("yellow", 4))
    cv.line(15, 3, 10, 8, cv.c("yellow", 5))
    cv.line(16, 3, 21, 8, cv.c("orange", 2))
    cv.hline(6, 25, 8, cv.c("yellow", 0))
    cv.hline(7, 24, 7, cv.c("yellow", 5))
    # Roof finials (left, center cross, right)
    cv.vline(6, 5, 7, cv.c("yellow", 5))
    cv.vline(25, 5, 7, cv.c("yellow", 4))
    cv.vline(15, 1, 3, cv.c("yellow", 5))
    cv.hline(14, 16, 2, cv.c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 10. abi-ogv2-temple-sun-mosaic-medallion (3x3 -> 48x48, flat)
# ---------------------------------------------------------------------------

def draw_temple_sun_mosaic_medallion(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 3, ramps)
    # kind="flat": NO drop shadow! Circular inlaid marble floor medallion
    cx, cy = 23.5, 23.5
    r_outer = 22.2

    for y in range(48):
        for x in range(48):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if d > r_outer:
                continue
            ang = math.atan2(dy, dx)  # -pi .. pi
            # Tesserae grout grid feel
            grout = ((x % 3 == 0 and y % 3 == 0) or int(round(d)) in (21, 18, 15))
            if d >= 21.0:
                col = cv.c("stone", 0)
            elif d >= 18.2:
                # Ivory & gold outer Greek-meander / tesserae border
                sector = int((ang + math.pi) / (math.pi / 12.0))
                if grout:
                    col = cv.c("stone", 2)
                elif sector % 2 == 0:
                    col = cv.c("white", 6 if (x + y) % 2 == 0 else 5)
                else:
                    col = cv.c("cream", 4 if (x + y) % 2 == 0 else 5)
            elif d >= 16.6:
                col = cv.c("yellow", 3 if grout else 4)
            else:
                # Deep lapis-lazuli blue mosaic field
                n = h2d(x, y, 1009) % 7
                if (x + y) % 4 == 0 and n < 2:
                    col = cv.c("navy", 2)
                elif n == 0:
                    col = cv.c("blue", 4)
                elif n < 3:
                    col = cv.c("blue", 3)
                else:
                    col = cv.c("blue", 2)
            cv.set_px(x, y, col)

    # 8-pointed Radiant Golden Sun Star over the lapis mosaic
    # First 4 diagonal rays (slightly shorter, warm antique gold)
    for k in range(8):
        ang = k * (math.pi / 4.0)
        r_tip = 16.2 if k % 2 == 0 else 13.8
        spread = 0.24 if k % 2 == 0 else 0.20
        tx = cx + math.cos(ang) * r_tip
        ty = cy + math.sin(ang) * r_tip
        lx = cx + math.cos(ang - spread) * 5.8
        ly = cy + math.sin(ang - spread) * 5.8
        rx_pt = cx + math.cos(ang + spread) * 5.8
        ry_pt = cy + math.sin(ang + spread) * 5.8
        # Faceted two-tone gold ray (lit half vs shaded half)
        cv.fill_poly([(cx, cy), (lx, ly), (tx, ty)], cv.c("yellow", 5 if k % 2 == 0 else 4))
        cv.fill_poly([(cx, cy), (tx, ty), (rx_pt, ry_pt)], cv.c("orange", 3 if k % 2 == 0 else 2))
        cv.line(int(round(lx)), int(round(ly)), int(round(tx)), int(round(ty)), cv.c("yellow", 1))
        cv.line(int(round(rx_pt)), int(round(ry_pt)), int(round(tx)), int(round(ty)), cv.c("yellow", 0))

    # Small golden flame tongues between the 8 star points
    for k in range(8):
        ang = (k + 0.5) * (math.pi / 4.0)
        fx = int(round(cx + math.cos(ang) * 10.2))
        fy = int(round(cy + math.sin(ang) * 10.2))
        bx = int(round(cx + math.cos(ang) * 6.8))
        by = int(round(cy + math.sin(ang) * 6.8))
        cv.line(bx, by, fx, fy, cv.c("yellow", 4))

    # Center crimson-and-ivory solar medallion core
    cv.fill_ellipse(cx, cy, 6.2, 6.2, cv.c("yellow", 0))
    cv.fill_ellipse(cx, cy, 5.2, 5.2, cv.c("red", 3))
    cv.fill_ellipse(cx, cy, 4.0, 4.0, cv.c("yellow", 4))
    cv.fill_ellipse(cx - 0.5, cy - 0.5, 2.8, 2.8, cv.c("yellow", 5))
    cv.fill_ellipse(cx - 0.5, cy - 0.5, 1.5, 1.5, cv.c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 11. abi-ogv2-monastery-scriptorium-desk (2x2 -> 32x32)
# ---------------------------------------------------------------------------

def draw_monastery_scriptorium_desk(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(4, 24, 24, 6)

    # Main carved oak scriptorium desk base (x=3..28, y=16..27)
    cv.box34(3, 15, 26, 3, 10, "wood", seed=1101, grain="wood")
    # Side cubbies with colorful leather-bound codices (left x=5..10, right x=21..26)
    cv.fill_rect(5, 19, 6, 6, cv.c("darkwood", 0))
    cv.fill_rect(6, 20, 2, 5, cv.c("red", 3))
    cv.fill_rect(8, 21, 2, 4, cv.c("blue", 3))
    cv.fill_rect(21, 19, 6, 6, cv.c("darkwood", 0))
    cv.fill_rect(22, 20, 2, 5, cv.c("green", 3))
    cv.fill_rect(24, 20, 2, 5, cv.c("orange", 3))

    # Upper flat gallery shelf for ink & pigments (x=3..28, y=4..8)
    cv.box34(3, 4, 26, 3, 2, "wood", seed=1103, grain="wood")
    # Pigment pots on upper shelf (vermilion, lapis blue, emerald, gold leaf)
    pots = [(6, "red", 4), (10, "blue", 4), (14, "green", 4), (18, "yellow", 5)]
    for px, pramp, pidx in pots:
        cv.fill_rect(px, 3, 3, 3, cv.c("stone", 1))
        cv.set_px(px + 1, 3, cv.c(pramp, pidx))
        cv.set_px(px + 1, 4, cv.c("white", 5))
    # Brass candlestick on top-right of shelf (x=24..26, y=0..5)
    tiny_candle(cv, 25, 5, wax_h=3, holder=True)

    # Sloped 3/4 oak lectern writing surface (x=3..28, y=8..17)
    for y in range(8, 17):
        for x in range(3, 29):
            if x in (3, 28) or y == 16:
                cv.set_px(x, y, cv.c("darkwood", 0))
            elif x in (4, 27):
                cv.set_px(x, y, cv.c("cedar", 5 if x == 4 else 3))
            elif y == 15:
                # Wooden book-stop ledge
                cv.set_px(x, y, cv.c("cedar", 5))
            else:
                cv.set_px(x, y, cv.c("wood", 5 if y < 12 else 4))

    # Open Illuminated Gold-Leaf Manuscript on sloped desk (x=6..20, y=9..15)
    cv.fill_rect(6, 9, 15, 6, cv.c("maple", 1))  # Leather binding edge
    # Left folio (x=7..12, y=9..14)
    cv.fill_rect(7, 9, 6, 5, cv.c("cream", 6))
    # Illuminated gold/crimson/sapphire miniature block (pure geometric, zero text!)
    cv.fill_rect(8, 10, 3, 3, cv.c("yellow", 4))
    cv.set_px(8, 10, cv.c("red", 4))
    cv.set_px(10, 11, cv.c("blue", 4))
    cv.hline(8, 11, 13, cv.c("stone", 3))
    # Right folio (x=14..19, y=9..14)
    cv.fill_rect(14, 9, 6, 5, cv.c("cream", 5))
    cv.vline(13, 9, 14, cv.c("cream", 2))  # Center spine crease
    for ry in (10, 12, 13):
        cv.hline(15, 18, ry, cv.c("stone", 2))
    cv.set_px(15, 10, cv.c("blue", 4))
    # Golden ribbon bookmark
    cv.vline(13, 14, 16, cv.c("yellow", 4))

    # Inkwell & white feather quill on right side of slope (x=22..26, y=9..14)
    cv.fill_rect(22, 12, 3, 3, cv.c("kuro", 1))
    cv.set_px(23, 12, cv.c("ink", 0))
    # Feather quill angling up-right
    cv.line(23, 12, 26, 8, cv.c("white", 6))
    cv.line(24, 11, 26, 9, cv.c("coolwhite", 4))

    # Monk's oak stool tucked in front center (x=11..20, y=21..30)
    cv.ground_shadow(15.5, 29.0, 5.5, 1.8)
    # Four stool legs
    for lx in (12, 19):
        cv.vline(lx, 24, 29, cv.c("darkwood", 0))
        cv.vline(lx + (1 if lx == 12 else -1), 24, 29, cv.c("wood", 4 if lx == 12 else 2))
    cv.hline(13, 18, 27, cv.c("darkwood", 1))
    # Round/octagonal cushioned stool top (y=21..25)
    cv.fill_ellipse(15.5, 23.0, 5.0, 2.2, cv.c("darkwood", 0))
    cv.fill_ellipse(15.5, 22.6, 4.2, 1.6, cv.c("red", 3))
    cv.fill_ellipse(15.0, 22.3, 2.8, 1.0, cv.c("red", 4))
    return cv


# ---------------------------------------------------------------------------
# 12. abi-ogv2-ancient-chronicle-globe-stand (2x2 -> 32x32)
# ---------------------------------------------------------------------------

def draw_ancient_chronicle_globe_stand(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(15.5, 28.0, 10.5, 2.8)

    # Four-legged carved walnut cradle base & cross-stretchers (y=17..29)
    dw0 = cv.c("darkwood", 0)
    dw2 = cv.c("darkwood", 2)
    dw4 = cv.c("darkwood", 4)
    w5 = cv.c("wood", 5)

    # Cross stretchers at y=25..27
    cv.line(6, 27, 25, 24, dw0, thick=2)
    cv.line(6, 24, 25, 27, dw0, thick=2)
    cv.line(7, 26, 24, 24, dw4)
    cv.line(7, 24, 24, 26, dw2)
    # Central brass compass hub on cross-stretcher (x=13..18, y=24..27)
    cv.fill_ellipse(15.5, 25.5, 3.0, 1.6, cv.c("yellow", 0))
    cv.fill_ellipse(15.5, 25.3, 2.2, 1.1, cv.c("yellow", 4))
    cv.set_px(15, 25, cv.c("red", 4))

    # Back two legs (x=9, x=22)
    for lx in (9, 22):
        cv.vline(lx, 17, 26, dw0)
        cv.vline(lx + 1, 17, 25, dw2)

    # Back half of wooden horizon ring (y=13..16)
    for deg in range(180, 361, 4):
        rad = math.radians(deg)
        hx = int(round(15.5 + math.cos(rad) * 12.5))
        hy = int(round(15.5 + math.sin(rad) * 4.2))
        cv.set_px(hx, hy, dw0)
        cv.set_px(hx, hy + 1, cv.c("cedar", 4))

    # Large 3/4 Terrestrial Globe (cx=15.5, cy=13.0, r=9.6)
    cx, cy, r = 15.5, 13.0, 9.6
    for y in range(3, 24):
        for x in range(5, 27):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if d > r:
                continue
            if d >= r - 1.0:
                cv.set_px(x, y, cv.c("ink", 0))
                continue
            # Spherical lighting factor (-1 shaded bottom-right .. +1 lit top-left)
            nx = dx / r
            ny = dy / r
            nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
            illum = (-0.5 * nx - 0.55 * ny + 0.67 * nz)

            # Continent map procedural landmasses (2 main ancient continents + islands)
            lon = math.atan2(nx, nz)
            lat = ny
            continent = (
                (-0.75 < lon < -0.05 and -0.55 < lat < 0.35)
                or (0.18 < lon < 0.85 and -0.35 < lat < 0.55)
                or (-0.3 < lon < 0.15 and -0.75 < lat < -0.45)
            )
            coast = (
                (-0.82 < lon < 0.02 and -0.60 < lat < 0.40)
                and not (-0.68 < lon < -0.12 and -0.48 < lat < 0.28)
            )
            if continent:
                if illum > 0.55:
                    col = cv.c("cream", 6)
                elif illum > 0.25:
                    col = cv.c("cream", 5) if not coast else cv.c("straw", 4)
                elif illum > -0.05:
                    col = cv.c("cream", 3)
                else:
                    col = cv.c("cream", 1)
                # Organic green heartland patch inside western & eastern continents
                inland = (-0.58 < lon < -0.22 and -0.35 < lat < 0.12) or (0.35 < lon < 0.68 and -0.15 < lat < 0.30)
                if inland and illum > 0.05:
                    col = cv.c("moss", 4 if illum > 0.38 else 2)
            else:
                # Deep ocean seas + faint rhumb grid
                grid = (int(round((lon + 3.14) * 5)) % 4 == 0) or (abs(lat) < 0.06)
                if illum > 0.62:
                    col = cv.c("glass", 6)
                elif illum > 0.30:
                    col = cv.c("teal", 4) if not grid else cv.c("teal", 3)
                elif illum > 0.0:
                    col = cv.c("teal", 3) if not grid else cv.c("teal", 2)
                else:
                    col = cv.c("teal", 1)
            cv.set_px(x, y, col)

    # Tilted Gilded Brass Meridian Ring sweeping over globe from top-left pole to right-bottom
    for deg in range(-105, 110, 4):
        rad = math.radians(deg)
        mx = int(round(cx + math.cos(rad) * 10.3 * 0.72 - math.sin(rad) * 2.2))
        my = int(round(cy + math.sin(rad) * 10.3))
        cv.set_px(mx, my, cv.c("yellow", 5 if deg < 10 else 3))
        cv.set_px(mx + 1, my, cv.c("yellow", 0))
    # North pole brass finial anchored cleanly onto top meridian (x=16..18, y=1..3)
    cv.fill_rect(16, 2, 2, 2, cv.c("yellow", 4))
    cv.set_px(16, 1, cv.c("yellow", 5))
    cv.set_px(17, 1, cv.c("orange", 3))

    # Front half of carved walnut & parchment horizon ring (y=15..20)
    for deg in range(0, 181, 3):
        rad = math.radians(deg)
        hx = int(round(15.5 + math.cos(rad) * 13.0))
        hy = int(round(15.5 + math.sin(rad) * 4.5))
        cv.set_px(hx, hy - 1, cv.c("cream", 5 if deg % 18 != 0 else 2))
        cv.set_px(hx, hy, w5 if hx < 16 else dw4)
        cv.set_px(hx, hy + 1, dw0)

    # Front two turned walnut legs (x=5..6 and x=25..26, y=17..29)
    for lx, lit in ((5, True), (25, False)):
        cv.vline(lx, 17, 29, dw0 if not lit else w5)
        cv.vline(lx + 1, 17, 29, dw0)
        cv.set_px(lx, 21, cv.c("yellow", 4))  # Brass leg ferrule
        cv.set_px(lx, 29, cv.c("yellow", 3))
    return cv


# ---------------------------------------------------------------------------
# 13. abi-ogv2-sanctuary-bell-rope-frame (2x3 -> 32x48)
# ---------------------------------------------------------------------------

def draw_sanctuary_bell_rope_frame(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.rect_shadow(2, 42, 28, 5)

    # Heavy stone sill blocks anchoring left & right timber posts
    marble_block(cv, 2, 40, 9, 2, 4, seed=1301)
    marble_block(cv, 21, 40, 9, 2, 4, seed=1302)
    # Wooden floor cross-tie beam between sills
    cv.box34(9, 41, 14, 2, 3, "darkwood", seed=1303, grain="wood")

    # Massive vertical oak belfry posts (left x=4..8, right x=23..27, y=5..41)
    for px in (4, 23):
        cv.fill_rect(px, 5, 5, 36, cv.c("darkwood", 0))
        cv.fill_rect(px + 1, 6, 2, 34, cv.c("wood", 5 if px == 4 else 4))
        cv.vline(px + 3, 6, 39, cv.c("wood", 2))
        # Iron bolt plates at joints
        for by in (10, 26, 38):
            cv.fill_rect(px + 1, by, 3, 2, cv.c("kuro", 2))
            cv.set_px(px + 2, by, cv.c("steel", 5))

    # Diagonal timber knee-braces (top & bottom)
    cv.line(8, 13, 13, 8, cv.c("wood", 4), thick=2)
    cv.line(8, 14, 13, 9, cv.c("darkwood", 0))
    cv.line(23, 13, 18, 8, cv.c("wood", 3), thick=2)
    cv.line(23, 14, 18, 9, cv.c("darkwood", 0))
    cv.line(8, 36, 12, 41, cv.c("wood", 4), thick=2)
    cv.line(23, 36, 19, 41, cv.c("wood", 2), thick=2)

    # Heavy 3/4 horizontal oak headstock beam at top (x=2..29, y=3..9)
    cv.box34(2, 3, 28, 3, 4, "wood", seed=1307, grain="wood")
    # Iron yoke mount in center (x=13..18, y=7..11)
    cv.fill_rect(13, 7, 6, 4, cv.c("kuro", 1))
    cv.hline(14, 17, 8, cv.c("steel", 4))

    # Spoked wooden ringing wheel on right side of headstock (cx=23, cy=11, r=5)
    cv.stroke_ellipse(23.0, 11.0, 4.5, 5.5, cv.c("darkwood", 0))
    cv.stroke_ellipse(23.0, 11.0, 3.8, 4.8, cv.c("cedar", 5))
    cv.line(19, 11, 27, 11, cv.c("wood", 4))
    cv.line(23, 6, 23, 16, cv.c("wood", 4))

    # Cast Antique-Bronze Sanctuary Bell (cx=15.5, y=11..28)
    for y in range(11, 27):
        t = (y - 11) / 15.0  # 0 top crown .. 1 flared sound-bow
        hw = int(round(3.2 + (t ** 2.2) * 4.5))
        xa, xb = int(round(15.5 - hw)), int(round(15.5 + hw))
        for x in range(xa, xb + 1):
            if x == xa or x == xb or y == 11:
                cv.set_px(x, y, cv.c("cha", 0))
            else:
                u = (x - 15.5) / max(1.0, float(hw))
                # Embossed decorative band at y=15 and y=23
                band = y in (15, 23)
                if u < -0.45:
                    col = cv.c("orange", 4 if band else 3)
                elif u < 0.0:
                    col = cv.c("yellow", 5 if band else 4)
                elif u < 0.4:
                    col = cv.c("orange", 3 if band else 2)
                else:
                    col = cv.c("cha", 3 if band else 2)
                cv.set_px(x, y, col)

    # 3/4 Flared Bell Mouth & Dark Hollow + Gleaming Clapper (y=25..30)
    cv.fill_ellipse(15.5, 26.5, 7.5, 2.5, cv.c("cha", 0))
    cv.fill_ellipse(15.5, 26.3, 6.6, 1.9, cv.c("yellow", 4))
    cv.fill_ellipse(15.5, 26.8, 5.2, 1.3, cv.c("ink", 0))
    # Bronze clapper ball hanging out bottom center
    cv.fill_rect(15, 27, 2, 3, cv.c("yellow", 5))
    cv.set_px(16, 29, cv.c("orange", 3))
    cv.set_px(15, 30, cv.c("cha", 0))

    # Braided Hemp Pull Rope hanging down from wheel (x=21, y=15..43)
    for y in range(15, 43):
        rx = 21 if y < 36 else 20 + ((y - 36) // 3)
        if 30 <= y <= 35:
            # Crimson & gold wool bell-ringer sally grip!
            cv.set_px(rx - 1, y, cv.c("maple", 1))
            cv.set_px(rx, y, cv.c("red", 4) if y % 2 == 0 else cv.c("yellow", 4))
            cv.set_px(rx + 1, y, cv.c("maple", 0))
        else:
            cv.set_px(rx, y, cv.c("cream", 5 if y % 2 == 0 else 3))
            cv.set_px(rx + 1, y, cv.c("straw", 1))
    # Coiled rope tail on floor (x=18..22, y=42..44)
    cv.fill_ellipse(20.0, 43.2, 2.5, 1.3, cv.c("straw", 1))
    cv.hline(19, 21, 43, cv.c("cream", 4))
    return cv


# ---------------------------------------------------------------------------
# 14. abi-ogv2-healing-spring-lily-basin (3x2 -> 48x32)
# ---------------------------------------------------------------------------

def draw_healing_spring_lily_basin(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(3, 25, 42, 6)

    # Outer stepped white-marble pool curb (x=2..45, top y=4..24, front apron y=24..29)
    marble_block(cv, 2, 4, 44, 20, 5, seed=1401, bevel_gold=True)
    # Carved relief slots on front marble apron (y=25..27)
    for ax in (8, 17, 26, 35):
        cv.fill_rect(ax, 25, 6, 2, cv.c("coolwhite", 2))
        cv.hline(ax + 1, ax + 4, 26, cv.c("yellow", 4))

    # Recessed inner healing pool (x=6..41, y=7..21)
    cv.fill_rect(6, 7, 36, 15, cv.c("stone", 0))
    # Inner submerged white-marble top wall visible at y=8..9 (3/4 pool depth!)
    cv.fill_rect(7, 8, 34, 2, cv.c("glass", 5))
    cv.hline(7, 40, 8, cv.c("white", 5))

    # Luminous glowing teal-azure healing water (x=7..40, y=10..21)
    for y in range(10, 22):
        for x in range(7, 41):
            dx = (x - 23.5) / 17.0
            dy = (y - 15.5) / 6.0
            r = math.hypot(dx, dy)
            if r < 0.35:
                col = cv.c("teal", 5)
            elif r < 0.65:
                col = cv.c("teal", 4)
            elif r < 0.90:
                col = cv.c("teal", 3)
            else:
                col = cv.c("teal", 2)
            # Concentric ripple ring
            if 0.48 < r < 0.56 and (x + y) % 2 == 0:
                col = cv.c("glass", 6)
            cv.set_px(x, y, col)

    # Floating green lily pads (3/4 ellipses with notch)
    pads = [(13, 14, 3.2, 1.8), (24, 16, 3.8, 2.0), (34, 13, 3.0, 1.7), (19, 19, 2.5, 1.3), (31, 18, 2.6, 1.4)]
    for px, py, rx, ry in pads:
        cv.fill_ellipse(px, py, rx, ry, cv.c("foliage", 1))
        cv.fill_ellipse(px, py - 0.3, rx - 0.6, ry - 0.4, cv.c("green", 4))
        cv.set_px(int(px + rx - 1), int(py), cv.c("teal", 3))  # Lily-pad notch

    # Radiant white & blush-pink lotus blossoms atop 3 main pads
    lotuses = [(13, 13), (24, 15), (34, 12)]
    for lx, ly in lotuses:
        # Outer blush petals
        cv.hline(lx - 2, lx + 2, ly, cv.c("pink", 4))
        cv.hline(lx - 1, lx + 1, ly + 1, cv.c("pink", 5))
        # Pure white upright lotus petals
        cv.hline(lx - 1, lx + 1, ly - 1, cv.c("white", 6))
        cv.set_px(lx - 2, ly - 1, cv.c("white", 5))
        cv.set_px(lx + 2, ly - 1, cv.c("white", 5))
        cv.set_px(lx, ly - 2, cv.c("white", 6))
        # Glowing golden stamen center
        cv.set_px(lx, ly, cv.c("yellow", 5))

    # Sparkling healing light motes rising from spring
    for mx, my in ((17, 11), (28, 11), (22, 9), (11, 18), (37, 16)):
        cv.set_px(mx, my, cv.c("white", 6))

    # Four ornate Golden Corner Finials on square marble corner piers
    corners = [(2, 2), (42, 2), (2, 20), (42, 20)]
    for cx, cy in corners:
        cv.fill_rect(cx, cy + 2, 4, 4, cv.c("stone", 0))
        cv.fill_rect(cx + 1, cy + 2, 2, 3, cv.c("white", 6))
        # Golden lotus-bud finial
        cv.fill_rect(cx + 1, cy, 2, 3, cv.c("yellow", 4))
        cv.set_px(cx + 1, cy, cv.c("yellow", 5))
        cv.set_px(cx + 2, cy + 1, cv.c("orange", 3))
    return cv


# ---------------------------------------------------------------------------
# 15. abi-ogv2-knight-tomb-effigy-white (3x2 -> 48x32)
# ---------------------------------------------------------------------------

def draw_knight_tomb_effigy_white(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(3, 25, 42, 5)

    # Stepped dark-stone & marble plinth (x=2..45, y=24..28)
    marble_block(cv, 2, 24, 44, 2, 3, seed=1501)

    # Sculpted white-marble sarcophagus chest (x=4..43, lid y=8..16, front y=17..25)
    marble_block(cv, 4, 8, 40, 9, 8, seed=1503, bevel_gold=False)

    # Three gothic niches with carved heraldic shields on front face (y=18..24)
    shield_specs = [(8, "blue"), (21, "red"), (34, "blue")]
    for sx, sramp in shield_specs:
        gothic_niche(cv, sx, 18, 6, 6, fill_ramp="white")
        # Heraldic shield with golden cross
        cv.fill_rect(sx + 1, 19, 4, 3, cv.c(sramp, 3))
        cv.hline(sx + 2, sx + 3, 22, cv.c(sramp, 2))
        cv.vline(sx + 2, 19, 22, cv.c("yellow", 4))
        cv.hline(sx + 1, sx + 4, 20, cv.c("yellow", 5))

    # Carved tasseled marble pillow under knight's head on left of lid (x=6..13, y=9..14)
    cv.fill_rect(6, 9, 7, 6, cv.c("stone", 1))
    cv.fill_rect(7, 10, 5, 4, cv.c("coolwhite", 4))
    cv.set_px(6, 9, cv.c("yellow", 4))
    cv.set_px(6, 14, cv.c("yellow", 4))

    # Recumbent Sculpted Paladin Effigy lying on top slab (head left x=8..13 -> feet right x=38..41)
    # Subtle dark relief shadow beneath effigy on the slab
    cv.fill_rect(8, 14, 33, 2, cv.c("coolwhite", 2))

    # Visored paladin helm & golden circlet (x=8..13, y=8..13)
    cv.fill_ellipse(10.5, 11.0, 3.0, 2.6, cv.c("stone", 0))
    cv.fill_ellipse(10.5, 10.7, 2.2, 2.0, cv.c("white", 6))
    cv.vline(11, 9, 12, cv.c("stone", 2))  # Visor slit
    cv.vline(9, 9, 12, cv.c("yellow", 4))   # Crown band on helm

    # Sculpted pauldrons, breastplate & tabard (x=14..26, y=8..14)
    cv.fill_rect(14, 8, 12, 6, cv.c("stone", 1))
    cv.fill_rect(14, 9, 5, 4, cv.c("white", 6))   # Pauldron & chest
    cv.fill_rect(19, 9, 7, 4, cv.c("white", 5))   # Surcoat / fauld
    # Gauntleted hands clasped in prayer at chest (x=16..19, y=10..12)
    cv.fill_rect(16, 10, 3, 3, cv.c("coolwhite", 5))
    cv.set_px(17, 10, cv.c("white", 6))

    # Armored greaves & sabatons (x=26..38, y=9..13) — keeping y=8 top slab contour unbroken!
    cv.fill_rect(26, 9, 11, 4, cv.c("white", 5))
    cv.hline(26, 36, 9, cv.c("white", 6))
    cv.hline(26, 36, 13, cv.c("stone", 1))
    cv.vline(31, 9, 12, cv.c("coolwhite", 3))  # Poleyn knee joint
    # Pointed sabatons protruding slightly above lid at x=37..38 WITH crisp stone[0] top contour
    cv.hline(37, 38, 7, cv.c("stone", 0))
    cv.set_px(36, 8, cv.c("stone", 0))
    cv.set_px(39, 8, cv.c("stone", 0))
    cv.fill_rect(37, 8, 2, 5, cv.c("white", 6))
    # Carved crouching lion at feet (x=39..42, y=9..14)
    cv.fill_rect(39, 10, 3, 4, cv.c("coolwhite", 4))
    cv.fill_rect(40, 9, 2, 2, cv.c("white", 6))
    cv.set_px(42, 11, cv.c("stone", 1))

    # Holy Longsword clasped lengthwise down center (y=11, pommel x=14, crossguard x=19, blade x=20..36)
    cv.set_px(14, 11, cv.c("yellow", 5))          # Golden pommel
    cv.hline(15, 18, 11, cv.c("red", 3))          # Crimson grip under clasped hands
    cv.set_px(19, 7, cv.c("yellow", 0))
    cv.vline(19, 8, 14, cv.c("yellow", 5))        # Wide golden crossguard!
    cv.vline(20, 9, 13, cv.c("orange", 3))
    cv.hline(20, 35, 11, cv.c("coolwhite", 5))    # Gleaming blade
    cv.hline(20, 34, 10, cv.c("white", 6))
    cv.set_px(36, 11, cv.c("steel", 3))
    return cv


# ---------------------------------------------------------------------------
# 16. abi-ogv2-stained-triptych-arch-window (3x3 -> 48x48, hang)
# ---------------------------------------------------------------------------

def draw_stained_triptych_arch_window(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 3, ramps)
    # kind="hang": NO ground contact shadow! Wall-mounted gothic triptych window.

    # Outer carved gothic arch stone frame (x=2..45, y=1..46)
    cx = 23.5
    for y in range(1, 43):
        if y < 18:
            t = (y - 1) / 17.0
            hw = 3.0 + math.sin(t * math.pi / 2.0) * 18.5
        else:
            hw = 21.5
        xa, xb = int(round(cx - hw)), int(round(cx + hw))
        for x in range(xa, xb + 1):
            dist_edge = min(x - xa, xb - x)
            if dist_edge == 0 or y == 1:
                cv.set_px(x, y, cv.c("stone", 0))
            elif dist_edge == 1:
                cv.set_px(x, y, cv.c("white", 5 if x < 24 else 3))
            elif dist_edge == 2:
                cv.set_px(x, y, cv.c("stone", 2))
            else:
                cv.set_px(x, y, cv.c("kuro", 0))  # Dark leaded glass backing

    # Bevelled 3/4 stone window sill at bottom (x=1..46, y=42..46)
    marble_block(cv, 1, 42, 46, 2, 3, seed=1601)

    # Helper to fill leaded diamond stained glass inside a lancet box
    def fill_lancet(x0: int, x1: int, y_arch: int, y_bot: int, side: str) -> None:
        lcx = (x0 + x1) / 2.0
        lhw = (x1 - x0) / 2.0
        for y in range(y_arch, y_bot + 1):
            if y < y_arch + 6:
                t = (y - y_arch + 0.8) / 6.0
                hw = lhw * math.sin(min(1.0, t) * math.pi / 2.0)
            else:
                hw = lhw
            xa, xb = int(round(lcx - hw)), int(round(lcx + hw))
            for x in range(xa, xb + 1):
                if x == xa or x == xb or y == y_bot:
                    cv.set_px(x, y, cv.c("kuro", 0))
                    continue
                # Lead came diamond grid
                if (x + y) % 6 == 0 or (x - y) % 6 == 0:
                    cv.set_px(x, y, cv.c("kuro", 0))
                    continue
                # Diagonal sunbeam highlight
                sunbeam = -4 <= (x - y + 8) <= 1
                if side == "center":
                    col = cv.c("blue", 5 if sunbeam else 3) if (x + y) % 3 else cv.c("teal", 4)
                else:
                    col = cv.c("blue", 4 if sunbeam else 2) if y % 5 else cv.c("glass", 5)
                cv.set_px(x, y, col)

    # Three gothic lancets: Left (x=6..15, y=17..41), Center (x=18..29, y=15..41), Right (x=32..41, y=17..41)
    fill_lancet(6, 15, 17, 41, "left")
    fill_lancet(18, 29, 15, 41, "center")
    fill_lancet(32, 41, 17, 41, "right")

    # Stone mullions separating the 3 lancets (x=16..17 and x=30..31)
    for mx in (16, 30):
        cv.vline(mx, 14, 41, cv.c("white", 4))
        cv.vline(mx + 1, 14, 41, cv.c("stone", 1))

    # Central Lancet Figure: Haloed Golden Saint (x=20..27, y=19..40)
    # Radiant golden halo
    cv.fill_ellipse(23.5, 22.0, 3.6, 3.4, cv.c("kuro", 0))
    cv.fill_ellipse(23.5, 22.0, 2.8, 2.6, cv.c("yellow", 5))
    # Saint face & golden/ivory robes
    cv.fill_rect(23, 21, 2, 3, cv.c("cream", 6))
    cv.fill_poly([(22, 25), (25, 25), (27, 40), (20, 40)], cv.c("kuro", 0))
    cv.fill_poly([(22, 26), (25, 26), (26, 39), (21, 39)], cv.c("yellow", 4))
    # White & crimson stole down center + lead line
    cv.vline(23, 26, 39, cv.c("white", 6))
    cv.vline(24, 26, 39, cv.c("red", 4))
    cv.hline(21, 26, 32, cv.c("kuro", 0))

    # Left & Right Lancets: Ruby-Crimson & Rose-Gold Angel Wings (y=21..37)
    # Left wing curving inward toward center saint
    cv.fill_poly([(8, 21), (14, 24), (14, 35), (9, 38), (7, 29)], cv.c("kuro", 0))
    cv.fill_poly([(9, 22), (13, 25), (13, 34), (9, 36), (8, 29)], cv.c("red", 4))
    cv.vline(10, 23, 34, cv.c("pink", 5))
    cv.vline(12, 25, 33, cv.c("orange", 4))
    cv.hline(8, 13, 29, cv.c("kuro", 0))

    # Right wing (mirrored)
    cv.fill_poly([(39, 21), (33, 24), (33, 35), (38, 38), (40, 29)], cv.c("kuro", 0))
    cv.fill_poly([(38, 22), (34, 25), (34, 34), (38, 36), (39, 29)], cv.c("red", 4))
    cv.vline(37, 23, 34, cv.c("pink", 5))
    cv.vline(35, 25, 33, cv.c("orange", 4))
    cv.hline(34, 39, 29, cv.c("kuro", 0))

    # Upper Rose Oculus Window in gothic peak (cx=23.5, cy=9.5, r=4.8)
    cv.fill_ellipse(23.5, 9.5, 5.2, 5.0, cv.c("stone", 2))
    cv.fill_ellipse(23.5, 9.5, 4.2, 4.0, cv.c("kuro", 0))
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        px = int(round(23.5 + math.cos(rad) * 2.5))
        py = int(round(9.5 + math.sin(rad) * 2.5))
        cv.set_px(px, py, cv.c("red", 4) if deg % 90 == 0 else cv.c("blue", 5))
    cv.fill_rect(23, 9, 2, 2, cv.c("yellow", 5))
    cv.set_px(23, 9, cv.c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 17. abi-ogv2-incense-censer-pillar-pair (2x2 -> 32x32)
# ---------------------------------------------------------------------------

def _draw_single_censer_pillar(cv: Canvas, cx: int, smoke_dir: int) -> None:
    """Draws one carved short marble column topped with a gilded brass censer & silver smoke."""
    cv.ground_shadow(cx, 28.0, 5.5, 2.0)

    # Stepped marble base (x=cx-5..cx+5, y=26..29)
    marble_block(cv, cx - 5, 26, 11, 2, 3, seed=1700 + cx)

    # Fluted marble shaft (x=cx-3..cx+3, y=18..26)
    for y in range(18, 27):
        for dx in range(-3, 4):
            x = cx + dx
            if abs(dx) == 3:
                cv.set_px(x, y, cv.c("stone", 0))
            elif dx == -2:
                cv.set_px(x, y, cv.c("white", 6))
            elif dx == 0:
                cv.set_px(x, y, cv.c("white", 5))
            elif dx == -1:
                cv.set_px(x, y, cv.c("coolwhite", 3))
            else:
                cv.set_px(x, y, cv.c("white", 2))

    # Moulded marble capital (x=cx-5..cx+5, y=15..18)
    marble_block(cv, cx - 5, 15, 11, 2, 2, seed=1710 + cx, bevel_gold=True)

    # Perforated Gilded-Brass Thurible Censer on top (y=9..15)
    # Footed bowl (y=12..15)
    cv.fill_ellipse(cx, 13.5, 3.8, 2.0, cv.c("yellow", 0))
    cv.fill_ellipse(cx, 13.2, 3.0, 1.4, cv.c("orange", 3))
    cv.hline(cx - 2, cx + 1, 13, cv.c("yellow", 4))
    # Domed pierced brass cover (y=9..12)
    cv.fill_poly([(cx, 9), (cx - 3, 12), (cx + 3, 12)], cv.c("yellow", 4))
    cv.line(cx, 9, cx - 3, 12, cv.c("yellow", 5))
    cv.line(cx, 9, cx + 3, 12, cv.c("orange", 2))
    # Perforation holes & glowing red/orange incense ember inside!
    cv.set_px(cx - 1, 11, cv.c("red", 4))
    cv.set_px(cx + 1, 11, cv.c("orange", 5))
    cv.set_px(cx, 12, cv.c("yellow", 0))
    cv.set_px(cx, 8, cv.c("yellow", 5))  # Top finial ring

    # Curling pale-silver smoke wisps (100% binary opaque pixels in coolwhite/white with shaded edge)
    wisp_pts = [
        (cx, 7, "white", 6, "coolwhite", 2),
        (cx + smoke_dir, 6, "white", 6, "coolwhite", 3),
        (cx + smoke_dir, 5, "coolwhite", 5, "coolwhite", 2),
        (cx, 4, "white", 6, "coolwhite", 2),
        (cx - smoke_dir, 3, "coolwhite", 5, "coolwhite", 2),
        (cx - smoke_dir, 2, "white", 5, "coolwhite", 2),
        (cx, 1, "coolwhite", 4, "coolwhite", 2),
    ]
    for wx, wy, wr, wi, sr, si in wisp_pts:
        cv.set_px(wx, wy, cv.c(wr, wi))
        cv.set_px(wx + smoke_dir, wy, cv.c(sr, si))
    # Secondary airy smoke motes
    cv.set_px(cx - smoke_dir * 2, 4, cv.c("coolwhite", 3))
    cv.set_px(cx + smoke_dir * 2, 2, cv.c("coolwhite", 3))


def draw_incense_censer_pillar_pair(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    _draw_single_censer_pillar(cv, 8, smoke_dir=1)
    _draw_single_censer_pillar(cv, 23, smoke_dir=-1)
    return cv


# ---------------------------------------------------------------------------
# 18. abi-ogv2-bishop-gilded-lectern-eagle (1x2 -> 16x32)
# ---------------------------------------------------------------------------

def draw_bishop_gilded_lectern_eagle(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(1, 2, ramps)
    cv.ground_shadow(7.5, 28.0, 5.8, 2.2)

    # Stepped marble & gilded-brass claw-foot base (x=2..13, y=24..29)
    marble_block(cv, 2, 26, 12, 2, 2, seed=1801)
    # Gilded lion-claw tripod base on marble plinth (y=23..26)
    cv.fill_poly([(7, 22), (3, 26), (12, 26), (8, 22)], cv.c("orange", 3))
    cv.line(7, 22, 3, 26, cv.c("yellow", 5))
    cv.line(6, 22, 2, 26, cv.c("yellow", 0))
    cv.line(8, 22, 12, 26, cv.c("yellow", 0))
    cv.set_px(3, 26, cv.c("yellow", 4))
    cv.set_px(12, 26, cv.c("yellow", 4))
    cv.set_px(7, 26, cv.c("yellow", 5))

    # Turned gilded brass shaft with central knop & globe orb (y=13..22)
    for y in range(16, 23):
        cv.set_px(6, y, cv.c("yellow", 0))
        cv.set_px(7, y, cv.c("yellow", 5))
        cv.set_px(8, y, cv.c("orange", 3))
        cv.set_px(9, y, cv.c("yellow", 0))
    # Central knop ring at y=19
    cv.hline(5, 10, 19, cv.c("yellow", 4))
    cv.set_px(5, 19, cv.c("yellow", 0))
    cv.set_px(10, 19, cv.c("yellow", 0))
    cv.set_px(6, 19, cv.c("white", 6))
    # Gilded brass orb under eagle's talons (cx=7.5, cy=14.5)
    cv.fill_ellipse(7.5, 14.5, 2.8, 2.2, cv.c("yellow", 0))
    cv.fill_ellipse(7.5, 14.3, 2.0, 1.5, cv.c("yellow", 4))
    cv.set_px(7, 14, cv.c("yellow", 5))

    # Sculpted Gilded Eagle with Outstretched Wings (x=1..14, y=6..13)
    # Left & right outstretched feathered wings with full dark-bronze outer silhouette contour
    cv.fill_poly([(7, 12), (1, 6), (1, 10), (5, 13)], cv.c("yellow", 0))
    cv.fill_poly([(8, 12), (14, 6), (14, 10), (10, 13)], cv.c("yellow", 0))
    cv.fill_poly([(7, 11), (2, 7), (2, 9), (5, 12)], cv.c("yellow", 5))
    cv.fill_poly([(8, 11), (13, 7), (13, 9), (10, 12)], cv.c("orange", 3))
    # Feather notch details
    cv.set_px(3, 9, cv.c("orange", 3))
    cv.set_px(4, 10, cv.c("orange", 3))
    cv.set_px(12, 9, cv.c("yellow", 4))
    cv.set_px(11, 10, cv.c("yellow", 4))
    # Sculpted eagle chest & proud head facing slightly left (x=6..9, y=7..12)
    cv.fill_rect(6, 8, 4, 5, cv.c("yellow", 4))
    cv.fill_rect(6, 7, 3, 2, cv.c("yellow", 5))
    cv.set_px(5, 8, cv.c("orange", 4))  # Curved golden beak!
    cv.set_px(7, 7, cv.c("white", 6))

    # Sloped Crimson-Bound Holy Scripture resting atop the eagle's wings (x=2..13, y=2..7)
    cv.fill_rect(2, 2, 12, 6, cv.c("maple", 0))
    cv.fill_rect(3, 2, 10, 5, cv.c("red", 3))
    # Open illuminated parchment pages (x=3..7 and x=8..12, y=3..6)
    cv.fill_rect(3, 3, 4, 3, cv.c("cream", 6))
    cv.fill_rect(9, 3, 4, 3, cv.c("cream", 5))
    cv.vline(7, 3, 6, cv.c("red", 2))
    cv.vline(8, 3, 6, cv.c("yellow", 4))
    # Illuminated miniature dots on pages (zero text!)
    cv.set_px(4, 4, cv.c("red", 4))
    cv.set_px(5, 4, cv.c("yellow", 4))
    cv.set_px(10, 4, cv.c("blue", 4))
    cv.set_px(11, 5, cv.c("stone", 2))

    # Hanging crimson & gold bookmark ribbon down front of eagle (x=8, y=7..13)
    cv.vline(8, 7, 11, cv.c("red", 4))
    cv.set_px(8, 12, cv.c("yellow", 5))
    cv.set_px(9, 12, cv.c("yellow", 4))
    return cv


# ---------------------------------------------------------------------------
# Metadata & Execution
# ---------------------------------------------------------------------------

SPECS: list[tuple[dict, object]] = [
    (
        {
            "id": "abi-ogv2-cathedral-high-altar-gold",
            "name": "황금 태양 성유물함 대성당 주성단",
            "desc": "백색과 금빛 비단 제단보를 드리우고 태양 성광기와 쌍촛대를 올린 대리석 주성단",
            "w": 4,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "chapel",
            "category_ko": "성당",
            "use": ["read", "heal"],
            "tags": ["성당", "주성단", "성유물함", "대리석", "촛대", "신전"],
        },
        draw_cathedral_high_altar_gold,
    ),
    (
        {
            "id": "abi-ogv2-cathedral-pipe-organ-grand",
            "name": "황금 파이프 열 대성당 파이프오르간",
            "desc": "대칭을 이루는 황동·은빛 파이프 열과 이단 상아 건반을 갖춘 참나무 대성당 오르간",
            "w": 4,
            "total_h": 3,
            "h": 1,
            "up": 32,
            "kind": "wall",
            "gate_kind": "structure",
            "category": "chapel",
            "category_ko": "성당",
            "use": ["sit"],
            "tags": ["성당", "파이프오르간", "오르간", "악기", "성가대", "참나무"],
        },
        draw_cathedral_pipe_organ_grand,
    ),
    (
        {
            "id": "abi-ogv2-goddess-wings-marble-statue",
            "name": "성배 받든 날개 여신 백대리석상",
            "desc": "팔각 대리석 기단 위에서 빛나는 황금 성배를 두 손으로 받쳐 든 날개 여신 조각상",
            "w": 2,
            "total_h": 3,
            "h": 1,
            "up": 32,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "chapel",
            "category_ko": "성당",
            "use": ["heal", "save"],
            "tags": ["성당", "여신상", "석상", "대리석", "성배", "신전"],
        },
        draw_goddess_wings_marble_statue,
    ),
    (
        {
            "id": "abi-ogv2-carved-oak-church-pew",
            "name": "백합 조각 옆판 성당 참나무 신도석",
            "desc": "백합 문양을 조각한 참나무 옆판과 진홍 벨벳 좌석 방석을 갖춘 성당 긴 신도석",
            "w": 3,
            "total_h": 1,
            "h": 1,
            "up": 0,
            "kind": "floor",
            "gate_kind": "low_furniture",
            "category": "chair",
            "category_ko": "의자",
            "use": ["sit"],
            "tags": ["성당", "신도석", "긴의자", "참나무", "의자", "예배당"],
        },
        draw_carved_oak_church_pew,
    ),
    (
        {
            "id": "abi-ogv2-holy-water-marble-font",
            "name": "조개 조각 대리석 성당 성수반",
            "desc": "세로 홈 기둥 위에 황금 테두리와 맑은 푸른 성수를 담은 조개 모양 대리석 성수반",
            "w": 1,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "chapel",
            "category_ko": "성당",
            "use": ["heal"],
            "tags": ["성당", "성수반", "성수", "대리석", "정화", "예배당"],
        },
        draw_holy_water_marble_font,
    ),
    (
        {
            "id": "abi-ogv2-confessional-carved-booth",
            "name": "격자 창과 벨벳 커튼 참나무 고해소",
            "desc": "나무 격자 창문과 진홍 벨벳 커튼, 십자 첨탑 지붕을 갖춘 이칸식 참나무 고해소",
            "w": 2,
            "total_h": 3,
            "h": 1,
            "up": 32,
            "kind": "wall",
            "gate_kind": "tall_furniture",
            "category": "chapel",
            "category_ko": "성당",
            "use": ["open"],
            "tags": ["성당", "고해소", "참나무", "벨벳커튼", "예배당", "성소"],
        },
        draw_confessional_carved_booth,
    ),
    (
        {
            "id": "abi-ogv2-votive-candle-tier-stand",
            "name": "봉헌 촛불 가득한 연철 계단식 촛대",
            "desc": "모래 받침 위 삼단 연철 선반마다 따뜻한 봉헌 밀랍초 불빛이 가득 켜진 성소 촛대",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "lighting",
            "category_ko": "조명",
            "use": ["light"],
            "tags": ["성당", "봉헌촛대", "촛대", "조명", "촛불", "기도"],
        },
        draw_votive_candle_tier_stand,
    ),
    (
        {
            "id": "abi-ogv2-sacred-flame-gold-brazier",
            "name": "순백 성화 타오르는 황금 성소 화로",
            "desc": "세 발 달린 도금 청동 화로 위에서 순백과 황금빛 성화가 타오르는 신전 성화대",
            "w": 1,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "lighting",
            "category_ko": "조명",
            "use": ["light"],
            "tags": ["성당", "성화대", "화로", "조명", "황금", "신전"],
        },
        draw_sacred_flame_gold_brazier,
    ),
    (
        {
            "id": "abi-ogv2-reliquary-glass-shrine",
            "name": "성자의 왕관 안치된 유리 성유물함",
            "desc": "석조 기단 위 황동·수정 유리관 속 진홍 베개에 보석 왕관을 모신 고딕 성유물함",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "chapel",
            "category_ko": "성당",
            "use": ["read"],
            "tags": ["성당", "성유물함", "왕관", "유리관", "성소", "유물"],
        },
        draw_reliquary_glass_shrine,
    ),
    (
        {
            "id": "abi-ogv2-temple-sun-mosaic-medallion",
            "name": "황금과 청금석 태양 신전 모자이크",
            "desc": "청금석과 상아색 돌조각 바탕에 팔각 황금 태양별을 상감한 원형 대리석 바닥 문양",
            "w": 3,
            "total_h": 3,
            "h": 3,
            "up": 0,
            "kind": "flat",
            "gate_kind": "other",
            "category": "rug",
            "category_ko": "깔개",
            "use": ["walk"],
            "tags": ["성당", "모자이크", "태양문양", "바닥장식", "신전", "청금석"],
        },
        draw_temple_sun_mosaic_medallion,
    ),
    (
        {
            "id": "abi-ogv2-monastery-scriptorium-desk",
            "name": "채색 필사본과 잉크 수도원 필사대",
            "desc": "금박 채색 필사본과 안료 단지, 깃펜 및 작은 걸상을 갖춘 경사진 참나무 필사대",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "low_furniture",
            "category": "desk",
            "category_ko": "책상",
            "use": ["read"],
            "tags": ["수도원", "필사대", "책상", "필사본", "서재", "깃펜"],
        },
        draw_monastery_scriptorium_desk,
    ),
    (
        {
            "id": "abi-ogv2-ancient-chronicle-globe-stand",
            "name": "고대 대륙 해도 목재 지구본 거치대",
            "desc": "호두나무 사각 받침대와 황동 자오선 고리 안에 양피지빛 고대 대륙을 그린 지구본",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "library",
            "category_ko": "서재",
            "use": ["read"],
            "tags": ["서재", "지구본", "고대지도", "수도원", "도서관", "거치대"],
        },
        draw_ancient_chronicle_globe_stand,
    ),
    (
        {
            "id": "abi-ogv2-sanctuary-bell-rope-frame",
            "name": "청동 대종 매달린 종탑 목조 가구",
            "desc": "두꺼운 대각 버팀목 목조 틀에 주조 청동 대종과 땋은 당김 밧줄을 매단 종탑 가구",
            "w": 2,
            "total_h": 3,
            "h": 1,
            "up": 32,
            "kind": "floor",
            "gate_kind": "structure",
            "category": "chapel",
            "category_ko": "성당",
            "use": ["switch"],
            "tags": ["성당", "종탑", "청동종", "대종", "밧줄", "목조틀"],
        },
        draw_sanctuary_bell_rope_frame,
    ),
    (
        {
            "id": "abi-ogv2-healing-spring-lily-basin",
            "name": "빛나는 수련 핀 신전 치유 수반",
            "desc": "황금 모서리 장식 백대리석 계단 수조에 청록 치유수와 흰 수련이 떠 있는 성소 수반",
            "w": 3,
            "total_h": 2,
            "h": 2,
            "up": 0,
            "kind": "floor",
            "gate_kind": "structure",
            "category": "chapel",
            "category_ko": "성당",
            "use": ["heal"],
            "tags": ["성당", "치유수반", "수련", "대리석", "신전", "성소"],
        },
        draw_healing_spring_lily_basin,
    ),
    (
        {
            "id": "abi-ogv2-knight-tomb-effigy-white",
            "name": "성검 품은 성기사 백대리석 석관",
            "desc": "방패 부조 석관 뚜껑 위에 장검을 가슴에 품고 누운 갑옷 성기사상을 조각한 대리석관",
            "w": 3,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "low_furniture",
            "category": "chapel",
            "category_ko": "성당",
            "use": ["read"],
            "tags": ["성당", "석관", "성기사", "백대리석", "성검", "기념비"],
        },
        draw_knight_tomb_effigy_white,
    ),
    (
        {
            "id": "abi-ogv2-stained-triptych-arch-window",
            "name": "성녀와 천사 삼연 아치 색유리 대창",
            "desc": "후광 두른 황금 성녀와 청색·홍옥빛 천사 날개가 빛나는 고딕 삼연 아치 스테인드글라스",
            "w": 3,
            "total_h": 3,
            "h": 0,
            "up": 48,
            "kind": "hang",
            "gate_kind": "wall_mounted",
            "category": "window",
            "category_ko": "창문",
            "use": [],
            "tags": ["성당", "색유리창", "스테인드글라스", "창문", "아치창", "대성당"],
        },
        draw_stained_triptych_arch_window,
    ),
    (
        {
            "id": "abi-ogv2-incense-censer-pillar-pair",
            "name": "은빛 향연 피어오르는 쌍둥이 향로기둥",
            "desc": "조각된 짧은 돌기둥 한 쌍 위에 타공 황동 향로와 은백색 향연이 피어오르는 성소 기둥",
            "w": 2,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "chapel",
            "category_ko": "성당",
            "use": ["light"],
            "tags": ["성당", "향로", "향로기둥", "조명", "신전", "성소"],
        },
        draw_incense_censer_pillar_pair,
    ),
    (
        {
            "id": "abi-ogv2-bishop-gilded-lectern-eagle",
            "name": "황금 독수리 날개 성전 대주교 강단",
            "desc": "날개를 활짝 편 도금 황동 독수리 받침 위에 진홍 표지 성경과 금빛 책갈피를 얹은 강단",
            "w": 1,
            "total_h": 2,
            "h": 1,
            "up": 16,
            "kind": "floor",
            "gate_kind": "tall_furniture",
            "category": "chapel",
            "category_ko": "성당",
            "use": ["read"],
            "tags": ["성당", "독수리강단", "강단", "성경", "예배당", "황금"],
        },
        draw_bishop_gilded_lectern_eagle,
    ),
]


def main() -> None:
    ramps, allowed_rgb, _ = load_ramps("fable-city.json")
    items = [meta for meta, _ in SPECS]

    # Extra uniqueness & required-key checks in addition to validate_worker_meta
    required_keys = {
        "id", "name", "desc", "w", "total_h", "h", "up",
        "kind", "gate_kind", "category", "category_ko", "use", "tags",
    }
    seen_descs: set[str] = set()
    for it in items:
        if set(it.keys()) != required_keys:
            raise RuntimeError(f"Key mismatch on {it.get('id')}: {set(it.keys()) ^ required_keys}")
        if it["desc"] in seen_descs:
            raise RuntimeError(f"Duplicate desc on {it['id']}")
        seen_descs.add(it["desc"])

    validate_worker_meta(items, 18, "atlas_biome_interior")

    reports: list[dict] = []
    for meta, fn in SPECS:
        cv: Canvas = fn(ramps)
        if cv.w != meta["w"] * 16 or cv.h != meta["total_h"] * 16:
            raise RuntimeError(
                f"Dimension mismatch for {meta['id']}: got {cv.w}x{cv.h}, "
                f"expected {meta['w'] * 16}x{meta['total_h'] * 16}"
            )
        rep = save_and_verify(cv, PIECES_DIR, meta["id"], allowed_rgb, min_colors=8)
        reports.append(rep)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"[W05 PASS] Generated and verified {len(reports)} Cathedral/Temple/Sacred Library sprites -> {PIECES_DIR}")
    for r in reports:
        print(f"  - {r['id']} ({r['width']}x{r['height']}, colors={r['colors']}, sha={r['sha']})")


if __name__ == "__main__":
    main()
