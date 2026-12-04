#!/usr/bin/env python3
"""Worker W01 — Track 1 (`atlas_biome_interior`): Royal Throne Room, Castle Great Hall & Noble Chambers (18 sprites).

Generates 18 hand-crafted 1x 3/4 top-down pixel-art sprites locked to `fable-city.json`
and writes `tiledata/fantasy-ogv2-280/track1-interior/meta_w01.json`.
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
    TRANSPARENT,
    Canvas,
    h2d,
    load_ramps,
    save_and_verify,
    validate_worker_meta,
)

OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-280" / "track1-interior"
PIECES_DIR = OUT_DIR / "pieces"
META_PATH = OUT_DIR / "meta_w01.json"


# ---------------------------------------------------------------------------
# Shared micro-ornament helpers
# ---------------------------------------------------------------------------

def draw_candle(cv: Canvas, cx: int, y_flame_top: int, wax_h: int = 3, holder: bool = True) -> None:
    """Crisp 1x royal taper candle with dark-rimmed wax, brass drip pan and warm flickering flame."""
    # Flame (3px tall) with warm amber halo
    cv.set_px(cx, y_flame_top, cv.c("orange", 3))
    cv.set_px(cx, y_flame_top + 1, cv.c("white", 6))
    cv.set_px(cx - 1, y_flame_top + 1, cv.c("orange", 4))
    cv.set_px(cx + 1, y_flame_top + 1, cv.c("orange", 2))
    cv.set_px(cx, y_flame_top + 2, cv.c("yellow", 5))
    # Wax body with crisp right/left contour so it reads on light or dark backgrounds
    wy0 = y_flame_top + 3
    for dy in range(wax_h):
        cv.set_px(cx - 1, wy0 + dy, cv.c("cream", 5) if dy > 0 else cv.c("white", 6))
        cv.set_px(cx, wy0 + dy, cv.c("cream", 2))
    if holder:
        hy = wy0 + wax_h
        cv.hline(cx - 2, cx + 1, hy, cv.c("yellow", 4))
        cv.set_px(cx - 2, hy, cv.c("yellow", 1))
        cv.set_px(cx + 1, hy, cv.c("yellow", 0))
        cv.set_px(cx - 1, hy + 1, cv.c("yellow", 3))
        cv.set_px(cx, hy + 1, cv.c("yellow", 0))


def draw_gem(cv: Canvas, cx: int, cy: int, ramp: str, size: int = 2) -> None:
    """Cabochon jewel with dark bezel, rich mid-tone, and upper-left glint."""
    if size == 1:
        cv.set_px(cx, cy, cv.c(ramp, 4))
        return
    cv.fill_rect(cx - 1, cy - 1, 3, 3, cv.c(ramp, 1))
    cv.set_px(cx, cy, cv.c(ramp, 4))
    cv.set_px(cx - 1, cy - 1, cv.c("white", 6))
    cv.set_px(cx, cy - 1, cv.c(ramp, 5))
    cv.set_px(cx - 1, cy, cv.c(ramp, 4))
    cv.set_px(cx + 1, cy + 1, cv.c(ramp, 0))


def marble_block_top(cv: Canvas, x0: int, y0: int, w: int, h: int, seed: int = 11) -> None:
    """Lit 3/4 pale Carrara/cream marble platform top plane with subtle veining and block joints."""
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if x == x0 or x == x0 + w - 1 or y == y0:
                cv.set_px(x, y, cv.c("stone", 1) if y == y0 else cv.c("stone", 0))
            elif y == y0 + h - 1:
                cv.set_px(x, y, cv.c("white", 6) if x < x0 + w - 3 else cv.c("cream", 5))
            else:
                n = h2d(x, y, seed) % 19
                col = cv.c("cream", 6) if (x + y) % 5 != 0 else cv.c("white", 5)
                if (x - x0) % 10 == 0 or (y - y0) % 6 == 0:
                    col = cv.c("stone", 4)
                elif (x + y * 2) % 13 == 0 and n < 7:
                    col = cv.c("stone", 5)
                elif n == 0:
                    col = cv.c("white", 6)
                cv.set_px(x, y, col)


def marble_riser_front(cv: Canvas, x0: int, y0: int, w: int, h: int, seed: int = 23) -> None:
    """Shaded front marble step riser with ashlar joints and dark base contour."""
    for y in range(y0, y0 + h):
        ry = y - y0
        for x in range(x0, x0 + w):
            if x == x0 or x == x0 + w - 1 or y == y0 + h - 1:
                cv.set_px(x, y, cv.c("stone", 0))
            elif ry == 0:
                cv.set_px(x, y, cv.c("stone", 2))
            else:
                shade = 1 if x > x0 + (w * 3) // 4 else 0
                col = cv.c("cream", 4 - shade) if ry == 1 else cv.c("stone", 5 - shade)
                if (x - x0) % 8 == 0:
                    col = cv.c("stone", 2)
                elif h2d(x, y, seed) % 11 == 0:
                    col = cv.c("cream", 5)
                cv.set_px(x, y, col)


# ---------------------------------------------------------------------------
# 1. abi-ogv2-royal-lion-throne-dais (64x48, w=4, total_h=3)
# ---------------------------------------------------------------------------

def make_royal_lion_throne_dais(ramps: dict) -> Canvas:
    cv = Canvas(4, 3, ramps)
    # Grounded contact shadow under lower dais
    cv.rect_shadow(3, 41, 58, 5)
    cv.fill_ellipse(32, 44, 28, 3, cv.c("pavement", 0))
    cv.fill_ellipse(33, 45, 29, 2.5, cv.c("pavement", 1))

    # Lower marble dais step (x=2..61): top y=29..39, riser y=40..44
    marble_block_top(cv, 2, 29, 60, 11, seed=101)
    marble_riser_front(cv, 2, 40, 60, 5, seed=102)
    # Gold inlay molding along lower step
    cv.hline(3, 60, 41, cv.c("yellow", 3))

    # Upper marble dais step (x=8..55): top y=21..33, riser y=34..38
    cv.fill_rect(9, 38, 48, 2, cv.c("stone", 1))  # upper step shadow onto lower step
    marble_block_top(cv, 8, 21, 48, 13, seed=103)
    marble_riser_front(cv, 8, 34, 48, 5, seed=104)
    cv.hline(9, 54, 35, cv.c("yellow", 3))

    # Ornate gilded corner balusters / flame-urn pillars on dais corners
    for bx in (5, 55):
        cv.box34(bx, 24, 4, 3, 9, "stone", seed=bx, grain="stone")
        cv.fill_rect(bx, 22, 4, 3, cv.c("yellow", 3))
        cv.set_px(bx + 1, 21, cv.c("yellow", 5))
        cv.set_px(bx + 2, 21, cv.c("yellow", 4))
        cv.set_px(bx, 22, cv.c("yellow", 0))
        cv.set_px(bx + 3, 22, cv.c("yellow", 0))

    # Crimson & gold royal carpet cascading down center (x=21..42)
    for y in range(22, 45):
        is_riser = y in (34, 35, 36, 37, 40, 41, 42, 43)
        is_lip = y in (33, 39)
        for x in range(21, 43):
            dx = min(x - 21, 42 - x)
            if dx == 0:
                col = cv.c("maple", 0)
            elif dx == 1:
                col = cv.c("yellow", 5 if is_lip else (3 if is_riser else 4))
            elif dx == 2:
                col = cv.c("maple", 1 if is_riser else 2)
            else:
                base = 2 if is_riser else (4 if is_lip else 3)
                col = cv.c("red" if (x + y) % 5 == 0 and not is_riser else "maple", base)
                if not is_riser and (x - 32) ** 2 + (y - 30) ** 2 in (9, 10, 11, 12):
                    col = cv.c("yellow", 4)
            cv.set_px(x, y, col)
    # Golden carpet fringe on bottom riser
    for x in range(22, 42):
        cv.set_px(x, 44, cv.c("yellow", 4 if x % 2 == 0 else 2))

    # Throne shadow on upper dais
    cv.fill_ellipse(32, 30, 14, 3, cv.c("maple", 0))

    # Grand High-Back Gilded Throne (x=19..44, y=1..30)
    # Gothic/baroque arched gilded back frame
    for y in range(4, 24):
        half = 11 if y >= 8 else 11 - (8 - y)
        x0, x1 = 32 - half, 31 + half
        for x in range(x0, x1 + 1):
            on_edge = x in (x0, x1) or y == 4
            in_border = x <= x0 + 2 or x >= x1 - 2 or y <= 6
            if on_edge:
                cv.set_px(x, y, cv.c("yellow", 0))
            elif in_border:
                cv.set_px(x, y, cv.c("yellow", 5 if x < 32 and y < 14 else 3))
            else:
                # Tufted crimson velvet backrest
                tuft = (x + y) % 4 == 0 and (x - y) % 4 == 0
                if tuft:
                    cv.set_px(x, y, cv.c("yellow", 4))
                elif (x + y) % 4 == 0 or (x - y) % 4 == 0:
                    cv.set_px(x, y, cv.c("maple", 1))
                else:
                    cv.set_px(x, y, cv.c("red", 3) if x < 33 and y < 15 else cv.c("maple", 3))

    # Side golden spires on throne back (x=20..21 and x=42..43)
    for sx in (20, 42):
        cv.vline(sx, 2, 9, cv.c("yellow", 0))
        cv.vline(sx + 1, 2, 9, cv.c("yellow", 4 if sx < 32 else 3))
        cv.set_px(sx, 1, cv.c("yellow", 0))
        cv.set_px(sx + 1, 1, cv.c("yellow", 0))
        cv.set_px(sx + 1, 2, cv.c("yellow", 5))

    # Central peaked crown pediment + glowing ruby finial (y=0..6, x=27..36)
    cv.fill_poly([(31, 0), (32, 0), (37, 5), (26, 5)], cv.c("yellow", 0))
    cv.fill_poly([(31, 1), (32, 1), (36, 5), (27, 5)], cv.c("yellow", 4))
    cv.hline(28, 34, 2, cv.c("yellow", 5))
    draw_gem(cv, 31, 4, "red", size=2)

    # Lion crest medallion embroidered on upper backrest
    cv.fill_rect(30, 9, 4, 4, cv.c("yellow", 4))
    cv.set_px(30, 9, cv.c("white", 6))
    cv.set_px(33, 12, cv.c("orange", 2))

    # Visible 3/4 cushioned crimson velvet seat top plane (x=22..41, y=19..24)
    for y in range(19, 25):
        for x in range(22, 42):
            if y == 19:
                cv.set_px(x, y, cv.c("maple", 1))
            elif y == 24:
                cv.set_px(x, y, cv.c("yellow", 4 if x % 2 == 0 else 5))
            else:
                cv.set_px(x, y, cv.c("red", 4 if y <= 21 and x < 35 else 3))
    # Throne front apron & gilded skirt (y=25..29)
    for y in range(25, 30):
        for x in range(22, 42):
            if y == 29:
                cv.set_px(x, y, cv.c("maple", 0))
            elif y == 28:
                cv.set_px(x, y, cv.c("yellow", 3 if x % 2 else 4))
            else:
                cv.set_px(x, y, cv.c("maple", 2 if y == 25 else 1))
    draw_gem(cv, 31, 26, "blue", size=2)

    # Unmistakable Sculpted Golden Lion Armrests (left x=18..23, right x=40..45)
    for lx, is_left in ((18, True), (40, False)):
        # 3/4 golden arm rail sloping forward (y=16..20)
        cv.fill_rect(lx + 1, 16, 4, 4, cv.c("yellow", 0))
        cv.fill_rect(lx + 1, 16, 3, 2, cv.c("yellow", 5 if is_left else 4))
        cv.fill_rect(lx + 1, 18, 3, 2, cv.c("orange", 3))
        # Sculpted Lion Head & Mane (y=18..24, 6px wide!)
        cv.fill_rect(lx, 18, 6, 6, cv.c("yellow", 0))
        # Mane ring
        cv.fill_rect(lx + 1, 18, 4, 5, cv.c("orange", 3))
        cv.hline(lx + 1, lx + 4, 18, cv.c("yellow", 5))
        # Face & snout
        cv.fill_rect(lx + 1, 19, 4, 3, cv.c("yellow", 4))
        cv.set_px(lx + 2, 19, cv.c("white", 6))  # brow glint
        cv.set_px(lx + 1, 20, cv.c("kuro", 0))   # left eye
        cv.set_px(lx + 4, 20, cv.c("kuro", 0))   # right eye
        cv.hline(lx + 2, lx + 3, 21, cv.c("yellow", 5))  # snout bridge
        cv.hline(lx + 2, lx + 3, 22, cv.c("orange", 2))  # mouth/mane shadow
        # Muscular golden lion leg & clawed paw (y=24..30)
        cv.fill_rect(lx + 1, 24, 4, 6, cv.c("yellow", 0))
        cv.vline(lx + 2, 24, 28, cv.c("yellow", 4 if is_left else 3))
        cv.vline(lx + 3, 24, 28, cv.c("orange", 3 if is_left else 2))
        # Clawed paw on dais
        cv.hline(lx, lx + 4, 29, cv.c("yellow", 4))
        cv.set_px(lx + 1, 29, cv.c("yellow", 1))
        cv.set_px(lx + 3, 29, cv.c("yellow", 1))
        cv.hline(lx, lx + 5, 30, cv.c("yellow", 0))

    return cv


# ---------------------------------------------------------------------------
# 2. abi-ogv2-council-war-map-table (64x32, w=4, total_h=2)
# ---------------------------------------------------------------------------

def make_council_war_map_table(ramps: dict) -> Canvas:
    cv = Canvas(4, 2, ramps)
    # Grounded shadow under legs and stretcher
    cv.rect_shadow(4, 25, 55, 5)

    # Back legs & heavy H-stretcher (drawn behind front apron)
    for lx in (8, 52):
        cv.fill_rect(lx, 21, 4, 6, cv.c("darkwood", 0))
        cv.vline(lx + 1, 21, 26, cv.c("darkwood", 2))
    cv.fill_rect(7, 25, 49, 2, cv.c("darkwood", 1))
    cv.hline(7, 55, 24, cv.c("wood", 3))
    cv.hline(7, 55, 26, cv.c("darkwood", 0))

    # Broad 3/4 carved oak war-table volume: top y=4..18 (15px deep!), front apron y=19..23
    cv.box34(2, 4, 60, 15, 5, "wood", seed=201, grain="wood")

    # Brass corner brackets on heavy oak border
    for bx, by in ((2, 4), (58, 4), (2, 16), (58, 16)):
        cv.fill_rect(bx, by, 4, 3, cv.c("yellow", 0))
        cv.fill_rect(bx + 1, by + 1, 2, 1, cv.c("yellow", 5 if bx < 30 else 4))

    # Carved front apron shields & moldings
    for sx in (14, 30, 46):
        cv.fill_rect(sx, 20, 4, 3, cv.c("yellow", 1))
        cv.fill_rect(sx + 1, 20, 2, 2, cv.c("yellow", 4))
    # Four stout turned front/middle legs reaching floor (y=20..29)
    for lx in (4, 21, 39, 55):
        cv.fill_rect(lx, 20, 5, 9, cv.c("wood", 0))
        cv.vline(lx + 1, 20, 28, cv.c("wood", 5))
        cv.vline(lx + 2, 20, 28, cv.c("wood", 3))
        cv.vline(lx + 3, 20, 28, cv.c("wood", 1))
        cv.hline(lx + 1, lx + 3, 24, cv.c("yellow", 4))  # brass leg ring
        cv.hline(lx, lx + 4, 29, cv.c("wood", 0))

    # Recessed dark-oak map basin (x=6..57, y=6..16)
    cv.fill_rect(6, 6, 52, 11, cv.c("darkwood", 1))
    cv.hline(6, 57, 6, cv.c("darkwood", 0))
    cv.hline(6, 57, 16, cv.c("cedar", 4))

    # Unrolled parchment continent map (x=9..54, y=6..15) with curled scroll ends
    for y in range(6, 16):
        for x in range(10, 54):
            # Ocean on left/bottom-right, landmass in center
            is_sea = (x < 17 and y > 9) or (x > 45 and y < 11) or (26 <= x <= 30 and y >= 13)
            if is_sea:
                col = cv.c("blue", 4 if (x + y) % 3 else 3)
            else:
                n = h2d(x, y, 205) % 9
                col = cv.c("cream", 5 if n < 5 else (6 if n == 5 else 4))
            cv.set_px(x, y, col)
    # Rolled parchment edges on left & right
    cv.vline(9, 6, 15, cv.c("kinari", 1))
    cv.vline(10, 6, 15, cv.c("white", 6))
    cv.vline(53, 6, 15, cv.c("cream", 3))
    cv.vline(54, 6, 15, cv.c("kinari", 0))

    # Painted terrain: green forest cluster, mountain peaks, river, red dotted march route
    for fx, fy in ((24, 9), (25, 8), (26, 9), (27, 9), (25, 10), (35, 12), (36, 11), (37, 12)):
        cv.set_px(fx, fy, cv.c("foliage", 3 if (fx + fy) % 2 else 4))
    for mx, my in ((31, 7), (32, 6), (33, 7), (34, 7), (35, 6), (36, 7)):
        cv.set_px(mx, my, cv.c("stone", 2 if my == 7 else 5))
    # Red dotted battle line
    for rx, ry in ((22, 12), (24, 12), (26, 11), (28, 11), (30, 11), (34, 10), (36, 10)):
        cv.set_px(rx, ry, cv.c("red", 3))

    # Miniature painted castle keep figurine (x=17..23, y=3..10 — protrudes above table plane!)
    cv.fill_rect(17, 6, 7, 5, cv.c("stone", 0))
    cv.fill_rect(18, 7, 5, 3, cv.c("stone", 5))
    # Twin blue-roofed turrets
    for tx in (17, 21):
        cv.fill_rect(tx, 4, 3, 6, cv.c("stone", 0))
        cv.vline(tx + 1, 5, 9, cv.c("white", 5))
        cv.set_px(tx + 1, 3, cv.c("blue", 4))
        cv.hline(tx, tx + 2, 4, cv.c("blue", 3))
    cv.set_px(20, 9, cv.c("darkwood", 0))  # tiny castle gate

    # Miniature crimson & azure army banner figurines on wooden bases
    # Crimson legion banner at (31, 6..11)
    cv.fill_rect(30, 10, 3, 2, cv.c("yellow", 3))
    cv.vline(31, 4, 10, cv.c("steel", 5))
    cv.fill_rect(32, 4, 4, 3, cv.c("red", 3))
    cv.set_px(33, 5, cv.c("yellow", 5))
    # Azure knight figurine at (40, 6..11)
    cv.fill_rect(39, 10, 3, 2, cv.c("steel", 2))
    cv.vline(40, 5, 10, cv.c("yellow", 4))
    cv.fill_rect(41, 5, 4, 3, cv.c("blue", 4))
    cv.set_px(42, 6, cv.c("white", 6))

    # Brass dividers / compass on right side of map (x=47..51, y=10..14)
    cv.line(49, 10, 47, 14, cv.c("yellow", 4))
    cv.line(49, 10, 51, 14, cv.c("yellow", 3))
    cv.set_px(49, 10, cv.c("white", 6))

    # Two lit royal candles on the oak corners
    draw_candle(cv, 6, 1, wax_h=3, holder=True)
    draw_candle(cv, 57, 2, wax_h=3, holder=True)

    return cv


# ---------------------------------------------------------------------------
# 3. abi-ogv2-heraldic-sword-shield-crest (32x32, w=2, total_h=2, kind="hang")
# ---------------------------------------------------------------------------

def make_heraldic_sword_shield_crest(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    # NO drop shadow (`kind == "hang"`)

    # Crossed Silver Greatswords behind shield:
    # Blade 1: hilt top-left (3,3) -> tip bottom-right (28,28)
    # Blade 2: hilt top-right (28,3) -> tip bottom-left (3,28)
    for i in range(6, 29):
        # Left-to-right blade
        cv.set_px(i, i, cv.c("white", 6 if i < 14 else 5))
        cv.set_px(i - 1, i, cv.c("steel", 4))
        cv.set_px(i, i - 1, cv.c("steel", 5))
        cv.set_px(i - 2, i, cv.c("steel", 0))
        cv.set_px(i, i - 2, cv.c("steel", 0))
        cv.set_px(i + 1, i, cv.c("steel", 1))
        cv.set_px(i, i + 1, cv.c("steel", 0))
        # Right-to-left blade
        rx = 31 - i
        cv.set_px(rx, i, cv.c("coolwhite", 5))
        cv.set_px(rx + 1, i, cv.c("steel", 3))
        cv.set_px(rx, i - 1, cv.c("steel", 5))
        cv.set_px(rx + 2, i, cv.c("steel", 0))
        cv.set_px(rx, i - 2, cv.c("steel", 0))
        cv.set_px(rx - 1, i, cv.c("steel", 0))
        cv.set_px(rx, i + 1, cv.c("steel", 0))
    # Crisp pointy sword tips at (29,29) and (2,29)
    for tx, sx in ((29, -1), (2, 1)):
        cv.set_px(tx, 29, cv.c("steel", 0))
        cv.set_px(tx + sx, 28, cv.c("white", 6))
        cv.set_px(tx, 28, cv.c("steel", 0))
        cv.set_px(tx + sx, 29, cv.c("steel", 0))

    # Gilded greatsword hilts, leather grips & ruby pommels at top-left and top-right
    # Top-left hilt
    cv.line(2, 2, 6, 6, cv.c("darkwood", 2), thick=2)
    cv.line(4, 9, 9, 4, cv.c("yellow", 0), thick=2)
    cv.line(5, 8, 8, 5, cv.c("yellow", 5))
    draw_gem(cv, 2, 2, "red", size=2)
    # Top-right hilt
    cv.line(29, 2, 25, 6, cv.c("darkwood", 2), thick=2)
    cv.line(27, 9, 22, 4, cv.c("yellow", 0), thick=2)
    cv.line(26, 8, 23, 5, cv.c("yellow", 4))
    draw_gem(cv, 29, 2, "red", size=2)

    # Flowing crimson & gold heraldic ribbons fluttering out left and right
    for side in (-1, 1):
        cx = 15 if side == -1 else 16
        for step in range(4, 13):
            rx = cx + side * step
            ry = 12 + (step - 4) // 2 + (1 if step % 3 == 0 else 0)
            cv.set_px(rx, ry - 1, cv.c("maple", 0))
            cv.set_px(rx, ry, cv.c("red", 4 if side == -1 else 3))
            cv.set_px(rx, ry + 1, cv.c("maple", 2))
            cv.set_px(rx, ry + 2, cv.c("maple", 0))
            if step >= 11:
                cv.set_px(rx, ry + 1, cv.c("yellow", 4))

    # Ornate Royal Heater Shield centered (x=8..23, y=5..27)
    for y in range(5, 28):
        if y <= 14:
            half = 8
        else:
            t = (y - 14) / 13.0
            half = max(0, int(round(8 * (1.0 - t ** 1.35))))
        x0, x1 = 15 - half, 16 + half
        if y == 27:
            x0, x1 = 15, 16
        for x in range(x0, x1 + 1):
            dx_edge = min(x - x0, x1 - x)
            if y == 5 or y == 27 or dx_edge == 0:
                cv.set_px(x, y, cv.c("yellow", 0))
            elif y == 6 or dx_edge == 1:
                # Beveled golden rim with rivets
                is_rivet = (y - 6) % 4 == 0 and dx_edge == 1
                cv.set_px(x, y, cv.c("white", 6) if is_rivet else cv.c("yellow", 5 if x < 16 and y < 18 else 3))
            elif y == 7 or dx_edge == 2:
                cv.set_px(x, y, cv.c("yellow", 2))
            else:
                # Quartered royal field: crimson (top-left/bot-right) & sapphire-navy (top-right/bot-left)
                q_red = (x <= 15 and y <= 15) or (x >= 16 and y >= 16)
                if x in (15, 16) or y in (15, 16):
                    col = cv.c("maple", 1) if q_red else cv.c("navy", 1)
                else:
                    col = cv.c("red" if x < 15 and y < 13 else "maple", 3) if q_red else cv.c("blue", 3 if x < 20 else 2)
                cv.set_px(x, y, col)

    # Golden Crowned Lion Blazon centered on shield (x=12..19, y=9..21)
    # Tiny crown at y=9..10
    cv.hline(14, 17, 10, cv.c("yellow", 5))
    cv.set_px(14, 9, cv.c("yellow", 5))
    cv.set_px(16, 9, cv.c("white", 6))
    cv.set_px(17, 9, cv.c("yellow", 4))
    # Rampant lion silhouette
    lion_px = [
        (14, 11), (15, 11), (16, 11),
        (13, 12), (14, 12), (15, 12), (16, 12), (17, 12),
        (12, 13), (14, 13), (15, 13), (16, 13), (18, 13),
        (14, 14), (15, 14), (16, 14), (17, 14), (19, 14),
        (13, 15), (15, 15), (16, 15), (19, 15),
        (14, 16), (15, 16), (16, 16), (18, 16),
        (13, 17), (14, 17), (16, 17), (17, 17),
        (13, 18), (17, 18), (14, 19), (17, 19),
    ]
    for lx, ly in lion_px:
        cv.set_px(lx, ly, cv.c("yellow", 5 if lx <= 15 and ly <= 15 else 4))
    cv.set_px(14, 12, cv.c("white", 6))
    cv.set_px(15, 14, cv.c("orange", 3))

    return cv


# ---------------------------------------------------------------------------
# 4. abi-ogv2-velvet-royal-banner-gold (16x48, w=1, total_h=3, kind="hang")
# ---------------------------------------------------------------------------

def make_velvet_royal_banner_gold(ramps: dict) -> Canvas:
    cv = Canvas(1, 3, ramps)
    # Top brass hanging ring & chains with dark brass contour
    cv.fill_rect(6, 0, 4, 2, cv.c("yellow", 0))
    cv.fill_rect(7, 0, 2, 2, cv.c("yellow", 5))
    cv.line(7, 1, 4, 4, cv.c("yellow", 2))
    cv.line(8, 1, 11, 4, cv.c("yellow", 1))

    # Brass crossbar with ornate fleur finials (y=3..6, x=0..15)
    cv.hline(1, 14, 4, cv.c("yellow", 5))
    cv.hline(1, 14, 5, cv.c("yellow", 2))
    cv.hline(2, 13, 3, cv.c("yellow", 0))
    cv.hline(2, 13, 6, cv.c("yellow", 0))
    # Left & right brass finials
    for fx in (0, 14):
        cv.fill_rect(fx, 3, 2, 3, cv.c("yellow", 0))
        cv.set_px(fx + (1 if fx == 0 else 0), 4, cv.c("white", 6))
        cv.set_px(fx, 4, cv.c("yellow", 4))

    # Long swallowtail crimson velvet banner (x=2..13, y=6..43)
    for y in range(6, 44):
        # Swallowtail V-notch from y=36..43
        notch_half = 0
        if y >= 36:
            notch_half = (y - 35) // 2  # widens downward in center
        for x in range(2, 14):
            if y >= 36 and (7 - notch_half + 1) <= x <= (8 + notch_half - 1):
                continue
            # Outer side taper on swallowtail tips
            if y >= 41 and (x == 2 or x == 13):
                continue
            on_outer = (
                x == 2 or x == 13
                or (y >= 41 and x in (3, 12))
                or (y >= 36 and x in (7 - notch_half, 8 + notch_half))
                or y == 43
            )
            on_gold_trim = (
                x in (3, 12) and y < 41
            ) or (
                y >= 35 and x in (8 - notch_half - 1, 7 + notch_half + 1)
            )
            if on_outer:
                cv.set_px(x, y, cv.c("maple", 0))
            elif on_gold_trim or y == 7:
                cv.set_px(x, y, cv.c("yellow", 4 if (x + y) % 2 == 0 else 3))
            else:
                # Velvet vertical fold shading
                fold = 4 if x in (5, 6) else (3 if x in (4, 7, 8, 10) else 2)
                if y > 32:
                    fold = max(1, fold - 1)
                col = cv.c("red", 3) if (fold == 4 and y < 28) else cv.c("maple", fold)
                cv.set_px(x, y, col)

    # Golden hanging sleeve loops along top bar
    for lx in (3, 6, 9, 12):
        cv.vline(lx, 4, 6, cv.c("yellow", 5))

    # Embroidered Golden Sun-Crown Crest (y=11..29, x=4..11)
    # Royal 3-point crown at y=11..15
    cv.hline(5, 10, 15, cv.c("yellow", 4))
    cv.hline(5, 10, 14, cv.c("yellow", 5))
    for cx_pt, cy_pt in ((5, 12), (7, 11), (8, 11), (10, 12)):
        cv.vline(cx_pt, cy_pt, 13, cv.c("yellow", 5))
    cv.set_px(7, 14, cv.c("red", 4))  # crown ruby
    cv.set_px(8, 14, cv.c("white", 6))

    # Radiant 8-ray golden sunburst below crown (center 7.5, 22)
    for dy in range(-5, 6):
        for dx in range(-3, 4):
            cx, cy = 7 + (1 if dx > 0 else 0) + dx, 22 + dy
            if 4 <= cx <= 11 and 17 <= cy <= 28:
                dist = abs(dx) + abs(dy)
                if dist <= 2:
                    cv.set_px(cx, cy, cv.c("white", 6) if dist == 0 else cv.c("yellow", 5))
                elif (dx == 0 or dy == 0 or abs(dx) == abs(dy)) and dist <= 5:
                    cv.set_px(cx, cy, cv.c("yellow", 4 if dist <= 3 else 3))
                elif dist == 3:
                    cv.set_px(cx, cy, cv.c("orange", 3))

    # Lower golden filigree lozenge at y=31..34
    cv.set_px(7, 31, cv.c("yellow", 4))
    cv.set_px(8, 31, cv.c("yellow", 4))
    cv.hline(6, 9, 32, cv.c("yellow", 5))
    cv.hline(7, 8, 33, cv.c("yellow", 3))

    # Three golden silk tassels hanging from swallowtail tips & center V
    for tx, ty in ((4, 43), (11, 43), (7, 36)):
        cv.set_px(tx, ty, cv.c("yellow", 5))
        cv.set_px(tx, ty + 1, cv.c("yellow", 4))
        cv.set_px(tx, ty + 2, cv.c("yellow", 3))
        if ty + 3 < 48:
            cv.set_px(tx, ty + 3, cv.c("yellow", 1))

    return cv


# ---------------------------------------------------------------------------
# 5. abi-ogv2-azure-knight-banner-silver (16x48, w=1, total_h=3, kind="hang")
# ---------------------------------------------------------------------------

def make_azure_knight_banner_silver(ramps: dict) -> Canvas:
    cv = Canvas(1, 3, ramps)
    # Silver spear-tip finial rising at center (x=6..9, y=0..4) with crisp steel contour
    cv.fill_rect(7, 0, 2, 1, cv.c("steel", 0))
    cv.fill_rect(6, 1, 4, 3, cv.c("steel", 0))
    cv.set_px(7, 1, cv.c("white", 6))
    cv.set_px(8, 1, cv.c("steel", 4))
    cv.set_px(7, 2, cv.c("white", 6))
    cv.set_px(8, 2, cv.c("steel", 5))
    cv.hline(7, 8, 3, cv.c("steel", 3))

    # Steel & silver horizontal crossbar with flared halberd-like tips (y=4..6, x=0..15)
    cv.hline(1, 14, 4, cv.c("coolwhite", 5))
    cv.hline(1, 14, 5, cv.c("steel", 3))
    cv.hline(2, 13, 6, cv.c("steel", 0))
    for fx in (0, 14):
        cv.fill_rect(fx, 3, 2, 4, cv.c("steel", 0))
        cv.set_px(fx + (1 if fx == 0 else 0), 4, cv.c("white", 6))
        cv.set_px(fx + (1 if fx == 0 else 0), 5, cv.c("steel", 4))

    # Royal navy-azure knightly banner with pointed shield-tip bottom (x=2..13, y=6..43)
    for y in range(6, 44):
        inset = 0
        if y >= 36:
            inset = (y - 35) // 2
        x0, x1 = 2 + inset, 13 - inset
        for x in range(x0, x1 + 1):
            dx = min(x - x0, x1 - x)
            if dx == 0 or y == 43:
                cv.set_px(x, y, cv.c("navy", 0))
            elif dx == 1 or y == 7:
                cv.set_px(x, y, cv.c("coolwhite", 5 if (x + y) % 2 == 0 else 3))
            else:
                # Deep azure/navy satin sheen
                if x in (5, 6):
                    col = cv.c("blue", 4 if y < 28 else 3)
                elif x in (4, 7, 8):
                    col = cv.c("blue", 3 if y < 32 else 2)
                else:
                    col = cv.c("navy", 3 if x < 11 else 2)
                # Knightly silver chevron stripe at y=30..34
                chev_y = 30 + abs(x - 7) // 2
                if y in (chev_y, chev_y + 1):
                    col = cv.c("coolwhite", 4 if y == chev_y else 2)
                cv.set_px(x, y, col)

    # Silver Twin-Wing Eagle Crest (x=4..11, y=11..27)
    # Proud eagle head & beak (y=11..13)
    cv.set_px(7, 11, cv.c("white", 6))
    cv.set_px(8, 11, cv.c("coolwhite", 4))
    cv.set_px(6, 12, cv.c("yellow", 4))  # golden beak facing left!
    cv.set_px(7, 12, cv.c("white", 6))
    cv.set_px(8, 12, cv.c("coolwhite", 4))
    cv.hline(7, 8, 13, cv.c("coolwhite", 3))

    # Spread silver wings (x=4..11, y=13..22)
    wing_rows = {
        13: (4, 5, 10, 11),
        14: (4, 5, 6, 9, 10, 11),
        15: (4, 5, 6, 7, 8, 9, 10, 11),
        16: (4, 5, 6, 7, 8, 9, 10, 11),
        17: (5, 6, 7, 8, 9, 10),
        18: (5, 6, 7, 8, 9, 10),
        19: (5, 7, 8, 10),
        20: (6, 7, 8, 9),
        21: (7, 8),
        22: (6, 7, 8, 9),
        23: (5, 7, 8, 10),
        24: (6, 7, 8, 9),
        25: (7, 8),
    }
    for wy, xs in wing_rows.items():
        for wx in xs:
            is_bright = wx <= 7 and wy <= 17
            cv.set_px(wx, wy, cv.c("white", 6) if is_bright else cv.c("coolwhite", 4 if wx <= 8 else 3))
    # Sapphire escutcheon on eagle chest
    cv.fill_rect(7, 16, 2, 3, cv.c("blue", 5))
    cv.set_px(7, 16, cv.c("white", 6))

    # Silver fringe & central tassel along pointed bottom (y=37..47)
    for x in range(3, 13):
        by = 36 + max(0, 7 - abs(x - 7) * 2 + (1 if x >= 8 else 0))
        by = min(43, max(37, 43 - abs(x - 7) * 2))
        cv.set_px(x, by + 1, cv.c("coolwhite", 5 if x % 2 == 0 else 3))
        cv.set_px(x, by + 2, cv.c("steel", 4 if x % 2 == 0 else 2))
    # Central silver spear-tassel at bottom tip
    cv.vline(7, 44, 46, cv.c("white", 6))
    cv.vline(8, 44, 46, cv.c("steel", 4))
    cv.set_px(7, 47, cv.c("steel", 1))

    return cv


# ---------------------------------------------------------------------------
# 6. abi-ogv2-palace-feast-roast-table (64x32, w=4, total_h=2)
# ---------------------------------------------------------------------------

def make_palace_feast_roast_table(ramps: dict) -> Canvas:
    cv = Canvas(4, 2, ramps)
    # Grounded contact shadow
    cv.rect_shadow(3, 25, 57, 5)

    # Turned oak legs underneath tablecloth
    for lx in (5, 21, 39, 55):
        cv.fill_rect(lx, 21, 4, 8, cv.c("wood", 0))
        cv.vline(lx + 1, 22, 28, cv.c("wood", 4))
        cv.vline(lx + 2, 22, 28, cv.c("wood", 2))
    cv.hline(6, 57, 25, cv.c("darkwood", 1))

    # Banquet table 3/4 top (x=2..61, y=7..18) + scalloped linen & crimson front drape (y=19..24)
    cv.box34(2, 7, 60, 12, 6, "wood", seed=601, grain="wood")

    # Crisp white linen tablecloth covering top & overhanging front in scallops
    for y in range(7, 24):
        for x in range(3, 61):
            if y == 7:
                cv.set_px(x, y, cv.c("white", 2))
            elif y <= 18:
                col = cv.c("white", 6 if y == 18 or (x + y) % 7 != 0 else 5)
                cv.set_px(x, y, col)
            else:
                # Scalloped front overhang (y=19..23)
                scallop_h = 23 if ((x - 3) // 4) % 2 == 0 else 22
                if y < scallop_h:
                    cv.set_px(x, y, cv.c("white", 4 if y == 19 else 3))
                elif y == scallop_h:
                    cv.set_px(x, y, cv.c("yellow", 4) if x % 2 == 0 else cv.c("white", 1))

    # Rich crimson & gold banquet runner across the center length & down left/right/center front
    for x in range(3, 61):
        for y in range(11, 16):
            if y in (11, 15):
                cv.set_px(x, y, cv.c("yellow", 4 if (x + y) % 2 == 0 else 3))
            else:
                cv.set_px(x, y, cv.c("red" if x % 6 == 0 else "maple", 3))
    # Central crimson heraldic banner drop on front skirt (x=27..36, y=18..25)
    for y in range(18, 26):
        for x in range(27, 37):
            if x in (27, 36) or y == 25:
                cv.set_px(x, y, cv.c("maple", 0))
            elif x in (28, 35) or y == 24:
                cv.set_px(x, y, cv.c("yellow", 4))
            else:
                cv.set_px(x, y, cv.c("maple", 3 if y < 22 else 2))
    cv.fill_rect(31, 20, 2, 2, cv.c("yellow", 5))

    # --- Feast Centerpiece 1: Grand Silver Platter with Glazed Roast Boar (x=23..39, y=5..15) ---
    cv.fill_ellipse(31, 12, 8.5, 3.5, cv.c("steel", 1))
    cv.fill_ellipse(31, 11.5, 7.5, 3.0, cv.c("white", 6))
    cv.fill_ellipse(31, 11.5, 6.5, 2.3, cv.c("steel", 4))
    # Green herb garnish bed
    for gx, gy in ((25, 12), (26, 13), (28, 13), (34, 13), (36, 12), (37, 11), (26, 10), (35, 10)):
        cv.set_px(gx, gy, cv.c("foliage", 4 if gx % 2 else 3))
    # Glazed golden-brown roast boar/haunch mound (y=5..12)
    cv.fill_ellipse(31, 9.5, 5.5, 3.5, cv.c("cha", 1))
    cv.fill_ellipse(31, 9.0, 4.8, 3.0, cv.c("orange", 3))
    cv.fill_ellipse(30.5, 8.2, 3.5, 2.0, cv.c("orange", 4))
    cv.hline(29, 32, 7, cv.c("yellow", 5))  # crispy glaze highlight
    cv.set_px(30, 7, cv.c("white", 6))
    # Roast score lines, white bone/tusk & red apple garnish
    cv.line(29, 8, 28, 11, cv.c("cha", 2))
    cv.line(32, 8, 31, 11, cv.c("cha", 2))
    cv.set_px(25, 10, cv.c("red", 4))    # red apple in snout
    cv.set_px(25, 9, cv.c("white", 6))   # ivory tusk
    cv.hline(36, 37, 9, cv.c("white", 6))  # shank bone frill

    # --- Feast Piece 2: 3-Branch Silver Candelabra (left, x=10..18, y=0..13) ---
    # Base on tablecloth
    cv.fill_ellipse(14, 12, 2.5, 1.2, cv.c("steel", 1))
    cv.hline(13, 15, 12, cv.c("white", 6))
    # Central silver stem & curved 3-branch arms
    cv.vline(14, 5, 11, cv.c("steel", 5))
    cv.vline(15, 6, 11, cv.c("steel", 1))
    cv.line(14, 8, 10, 6, cv.c("steel", 5))
    cv.line(14, 8, 18, 6, cv.c("steel", 4))
    cv.hline(11, 17, 8, cv.c("steel", 2))
    # Three lit tapers with shaded wax edge
    for cx_c, fy in ((10, 1), (14, 0), (18, 1)):
        cv.set_px(cx_c, fy, cv.c("orange", 3))
        cv.set_px(cx_c, fy + 1, cv.c("white", 6))
        cv.set_px(cx_c - 1, fy + 1, cv.c("orange", 4))
        cv.vline(cx_c, fy + 2, fy + 4, cv.c("cream", 6))
        cv.vline(cx_c + 1, fy + 2, fy + 4, cv.c("stone", 2))
        cv.hline(cx_c - 1, cx_c + 1, fy + 5, cv.c("steel", 1))
        cv.set_px(cx_c, fy + 5, cv.c("white", 6))

    # --- Feast Piece 3: Footed Golden Fruit Compote Bowl (right, x=43..52, y=5..13) ---
    cv.fill_ellipse(47.5, 13, 2.5, 1.0, cv.c("yellow", 1))
    cv.hline(46, 49, 13, cv.c("yellow", 4))
    cv.vline(47, 10, 12, cv.c("yellow", 5))
    cv.vline(48, 10, 12, cv.c("yellow", 2))
    # Golden bowl
    cv.fill_ellipse(47.5, 9.5, 4.5, 2.0, cv.c("yellow", 0))
    cv.fill_ellipse(47.5, 9.2, 3.8, 1.5, cv.c("yellow", 4))
    # Overflowing grapes, red apples, golden pear & emerald leaf
    for gx, gy in ((45, 8), (46, 7), (47, 8), (46, 9), (44, 9)):
        cv.set_px(gx, gy, cv.c("navy", 4 if (gx + gy) % 2 else 2))
    cv.set_px(45, 7, cv.c("pink", 4))
    cv.fill_rect(48, 7, 2, 2, cv.c("red", 4))
    cv.set_px(48, 7, cv.c("white", 6))
    cv.fill_rect(50, 8, 2, 2, cv.c("yellow", 5))
    cv.set_px(49, 6, cv.c("foliage", 4))

    # --- Place settings: Silver plates, golden wine goblets & crusty bread loaves ---
    for px in (6, 20, 41, 55):
        # Silver plate on front place
        cv.fill_ellipse(px + 1, 15.5, 2.2, 1.2, cv.c("steel", 2))
        cv.hline(px, px + 2, 15, cv.c("white", 6))
    # Golden wine goblets with ruby wine
    for gx, gy in ((8, 9), (20, 8), (41, 8), (54, 9)):
        cv.fill_rect(gx, gy, 3, 2, cv.c("yellow", 4))
        cv.set_px(gx + 1, gy, cv.c("red", 3))
        cv.set_px(gx, gy, cv.c("white", 6))
        cv.set_px(gx + 1, gy + 2, cv.c("yellow", 3))
        cv.hline(gx, gx + 2, gy + 3, cv.c("yellow", 2))
    # Crusty golden bread loaf at far right (x=56..59, y=12..14)
    cv.fill_ellipse(57.5, 13, 2.2, 1.3, cv.c("floorwood", 2))
    cv.hline(57, 58, 12, cv.c("cream", 5))

    return cv


# ---------------------------------------------------------------------------
# 7. abi-ogv2-royal-canopy-bed-crimson (48x48, w=3, total_h=3)
# ---------------------------------------------------------------------------

def make_royal_canopy_bed_crimson(ramps: dict) -> Canvas:
    cv = Canvas(3, 3, ramps)
    # Grounded contact shadow beneath bedframe & posts
    cv.rect_shadow(4, 41, 40, 5)

    # Rear carved walnut posts (x=6..8, x=39..41) & rear silk curtain backdrop (y=12..32)
    for y in range(13, 30):
        for x in range(8, 40):
            # Pleated deep crimson curtain behind headboard
            fold = 1 if (x % 4 == 0) else (3 if x % 4 == 2 else 2)
            cv.set_px(x, y, cv.c("maple", fold))

    # Carved walnut & gold headboard (x=9..38, y=16..26)
    cv.fill_rect(9, 17, 30, 9, cv.c("darkwood", 0))
    cv.fill_rect(10, 18, 28, 7, cv.c("wood", 3))
    cv.hline(11, 36, 17, cv.c("yellow", 4))
    # Arched headboard crest & golden sun emblem
    cv.fill_poly([(23, 14), (24, 14), (31, 18), (16, 18)], cv.c("darkwood", 0))
    cv.fill_poly([(23, 15), (24, 15), (30, 18), (17, 18)], cv.c("wood", 4))
    cv.fill_rect(22, 16, 4, 3, cv.c("yellow", 5))
    cv.set_px(23, 16, cv.c("red", 4))

    # Tied-back rear curtains on left (x=7..14) and right (x=33..40)
    for is_left in (True, False):
        cx0 = 7 if is_left else 34
        for y in range(14, 31):
            w_cur = 7 - abs(y - 23) // 3
            xs = range(cx0, cx0 + w_cur) if is_left else range(cx0 + 7 - w_cur, cx0 + 7)
            for x in xs:
                if x in (min(xs), max(xs)):
                    cv.set_px(x, y, cv.c("maple", 0))
                else:
                    cv.set_px(x, y, cv.c("red" if (x + y) % 3 == 0 else "maple", 3))
        # Golden tie-back sash at y=23..24
        sx = cx0 + 1 if is_left else cx0 + 2
        cv.hline(sx, sx + 3, 23, cv.c("yellow", 5))
        cv.hline(sx, sx + 3, 24, cv.c("yellow", 2))

    # 3/4 Mattress, Embroidered Pillows & Gold-Trimmed Crimson Quilt (x=7..40, y=22..41)
    # Plump white & gold-embroidered bolster pillows (y=21..26)
    for px0 in (10, 25):
        cv.fill_rect(px0, 21, 13, 5, cv.c("stone", 1))
        cv.fill_rect(px0 + 1, 22, 11, 3, cv.c("white", 6))
        cv.hline(px0 + 2, px0 + 10, 24, cv.c("cream", 5))
        cv.hline(px0 + 3, px0 + 9, 23, cv.c("yellow", 4))  # gold embroidery stripe

    # Crisp folded white silk top sheet turn-down (y=26..28)
    cv.fill_rect(7, 26, 34, 3, cv.c("white", 5))
    cv.hline(8, 39, 26, cv.c("white", 6))
    cv.hline(8, 39, 28, cv.c("yellow", 4))

    # Sumptuous crimson brocade quilt top plane (y=29..36) + draped sides (y=36..40)
    for y in range(29, 40):
        is_front = y >= 37
        for x in range(7, 41):
            if x in (7, 40):
                cv.set_px(x, y, cv.c("maple", 0))
            elif y == 36:
                cv.set_px(x, y, cv.c("yellow", 5 if x % 2 == 0 else 4))
            else:
                brocade = ((x - 24) + (y - 29)) % 6 == 0 or ((x - 24) - (y - 29)) % 6 == 0
                if brocade and not is_front:
                    col = cv.c("yellow", 4 if y < 34 else 3)
                else:
                    col = cv.c("maple", 2 if is_front else 3)
                    if not is_front and x < 28 and y < 33:
                        col = cv.c("red", 3)
                cv.set_px(x, y, col)

    # Carved walnut footboard & bedframe rails (x=6..41, y=36..43)
    cv.box34(7, 36, 34, 2, 6, "darkwood", seed=701, grain="wood")
    # Gilded panels on footboard
    for fx in (11, 21, 31):
        cv.fill_rect(fx, 39, 6, 2, cv.c("yellow", 3))
        cv.hline(fx + 1, fx + 4, 39, cv.c("yellow", 5))

    # Four tall turned walnut bedposts + front silk tie-back drapes
    for px in (4, 41):
        is_left = px < 24
        # Tall post from canopy (y=8) to floor (y=44)
        cv.fill_rect(px, 8, 3, 37, cv.c("darkwood", 0))
        cv.vline(px + 1, 9, 43, cv.c("wood", 4 if is_left else 3))
        for ry in (15, 25, 35, 42):
            cv.hline(px, px + 2, ry, cv.c("yellow", 4))
        # Front post tie-back crimson drape (y=15..33)
        dx0 = px + 3 if is_left else px - 4
        for y in range(15, 33):
            w_d = 4 if y < 23 else max(1, 4 - (y - 22) // 3)
            xs = range(dx0, dx0 + w_d) if is_left else range(px - w_d, px)
            for x in xs:
                cv.set_px(x, y, cv.c("red" if y < 22 and x % 2 == 0 else "maple", 3 if y < 26 else 2))
        # Gold tie cord & tassel at y=25
        tx = px + 2 if is_left else px - 2
        cv.hline(tx - 1, tx + 1, 25, cv.c("yellow", 5))
        cv.vline(tx, 26, 28, cv.c("yellow", 4))

    # --- Upper 3/4 Tester Canopy & Gilded Crown Crest (x=3..44, y=0..16) ---
    # Canopy 3/4 sunken crimson-and-gold roof top plane (x=4..43, y=4..10)
    cv.fill_rect(4, 4, 40, 7, cv.c("darkwood", 0))
    for y in range(5, 10):
        for x in range(5, 43):
            if x in (5, 42) or y == 5:
                cv.set_px(x, y, cv.c("yellow", 4))
            else:
                cv.set_px(x, y, cv.c("red" if (x + y) % 5 == 0 else "maple", 4 if y <= 7 else 3))
    # Canopy gilded cornice frieze (y=10..12)
    cv.fill_rect(3, 10, 42, 3, cv.c("yellow", 0))
    cv.hline(4, 43, 10, cv.c("yellow", 5))
    cv.hline(4, 43, 11, cv.c("yellow", 3))
    # Corner golden finials on tester roof (y=2..5)
    for fx in (4, 42):
        cv.fill_rect(fx, 2, 2, 3, cv.c("yellow", 0))
        cv.set_px(fx, 3, cv.c("yellow", 5))
    # Scalloped crimson silk valance + golden tassels along front of canopy (y=13..16)
    for x in range(4, 44):
        vh = 15 if ((x - 4) // 5) % 2 == 0 else 14
        for y in range(13, vh + 1):
            cv.set_px(x, y, cv.c("maple", 3 if y == 13 else 2))
        cv.set_px(x, vh + 1, cv.c("yellow", 5 if x % 2 == 0 else 2))

    # Central Sculpted Golden Crown Crest crowning the canopy (x=17..30, y=0..9)
    cv.fill_poly([(18, 9), (29, 9), (30, 3), (17, 3)], cv.c("yellow", 0))
    # Dark contour silhouettes for crown spikes first
    for sx, sy in ((18, 2), (21, 1), (23, 0), (24, 0), (26, 1), (29, 2)):
        cv.fill_rect(sx - 1, sy, 3, 6 - sy, cv.c("yellow", 0))
    cv.fill_rect(19, 6, 10, 3, cv.c("yellow", 4))
    cv.hline(19, 28, 6, cv.c("yellow", 5))
    for sx, sy in ((18, 2), (21, 1), (23, 0), (24, 0), (26, 1), (29, 2)):
        cv.vline(sx, sy + 1, 5, cv.c("yellow", 5 if sx <= 24 else 4))
        cv.set_px(sx, sy, cv.c("yellow", 0))
    # Crown jewels
    cv.set_px(20, 7, cv.c("blue", 4))
    draw_gem(cv, 23, 7, "red", size=2)
    cv.set_px(27, 7, cv.c("blue", 4))

    return cv


# ---------------------------------------------------------------------------
# 8. abi-ogv2-carved-oak-throne-chair (16x32, w=1, total_h=2)
# ---------------------------------------------------------------------------

def make_carved_oak_throne_chair(ramps: dict) -> Canvas:
    cv = Canvas(1, 2, ramps)
    # Grounded shadow
    cv.rect_shadow(2, 26, 12, 4)

    # Rear legs & H-stretcher underneath
    cv.vline(3, 23, 27, cv.c("darkwood", 1))
    cv.vline(12, 23, 27, cv.c("darkwood", 0))
    cv.hline(3, 12, 26, cv.c("darkwood", 1))

    # Tall carved oak stiles & arched top crest rail (x=2..13, y=1..17)
    cv.fill_rect(2, 3, 12, 15, cv.c("wood", 0))
    # Brass acorn finials on left/right stiles
    for fx in (2, 12):
        cv.fill_rect(fx, 1, 2, 3, cv.c("yellow", 0))
        cv.set_px(fx, 1, cv.c("yellow", 5))
        cv.set_px(fx + 1, 2, cv.c("yellow", 3))
    # Central carved golden shell/crown crest (x=5..10, y=1..5)
    cv.fill_rect(5, 2, 6, 3, cv.c("wood", 0))
    cv.hline(6, 9, 1, cv.c("yellow", 0))
    cv.hline(6, 9, 2, cv.c("yellow", 5))
    cv.hline(5, 10, 3, cv.c("yellow", 4))
    cv.set_px(7, 3, cv.c("red", 4))
    # Oak stiles with brass nailhead studs
    for y in range(5, 17):
        cv.set_px(3, y, cv.c("yellow", 4) if y % 3 == 0 else cv.c("wood", 5))
        cv.set_px(12, y, cv.c("yellow", 3) if y % 3 == 0 else cv.c("wood", 3))

    # Tufted crimson velvet backrest (x=4..11, y=5..16)
    for y in range(5, 17):
        for x in range(4, 12):
            if (x + y) % 4 == 0 and (x - y) % 4 == 0:
                cv.set_px(x, y, cv.c("yellow", 4))
            elif (x + y) % 4 == 0:
                cv.set_px(x, y, cv.c("maple", 1))
            else:
                cv.set_px(x, y, cv.c("red", 3) if x < 9 and y < 12 else cv.c("maple", 3))

    # Visible 3/4 cushioned crimson velvet seat top plane (x=3..12, y=16..21)
    for y in range(16, 22):
        for x in range(3, 13):
            if y == 16:
                cv.set_px(x, y, cv.c("maple", 1))
            elif y == 21:
                cv.set_px(x, y, cv.c("yellow", 4 if x % 2 == 0 else 3))
            else:
                cv.set_px(x, y, cv.c("red", 4 if y <= 18 and x <= 9 else 3))

    # Carved oak front seat rail (y=22..24) + cabriole front legs (y=22..29)
    cv.fill_rect(2, 22, 12, 3, cv.c("wood", 0))
    cv.hline(3, 12, 23, cv.c("wood", 4))
    cv.hline(6, 9, 23, cv.c("yellow", 4))
    for lx in (2, 11):
        cv.fill_rect(lx, 24, 3, 6, cv.c("wood", 0))
        cv.vline(lx + 1, 24, 28, cv.c("wood", 5 if lx < 8 else 3))
        cv.set_px(lx + 1, 28, cv.c("yellow", 4))  # brass foot shoe

    # Carved oak scroll armrests curving forward on left (x=1..3) and right (x=12..14)
    for ax, is_l in ((1, True), (12, False)):
        # Sloping 3/4 top of arm (y=13..17)
        cv.fill_rect(ax, 13, 3, 6, cv.c("wood", 0))
        cv.vline(ax + 1, 13, 17, cv.c("cedar", 5 if is_l else 4))
        # Volute scroll knuckle at front of arm (y=16..20)
        cv.fill_rect(ax, 16, 3, 5, cv.c("wood", 0))
        cv.set_px(ax + 1, 17, cv.c("cedar", 6 if is_l else 5))
        cv.set_px(ax + 1, 18, cv.c("yellow", 5))  # brass scroll stud
        cv.vline(ax + 1, 19, 22, cv.c("wood", 4 if is_l else 2))

    return cv


# ---------------------------------------------------------------------------
# 9. abi-ogv2-gilded-treasure-coffer (32x32, w=2, total_h=2)
# ---------------------------------------------------------------------------

def make_gilded_treasure_coffer(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    # Grounded contact shadow
    cv.rect_shadow(4, 25, 24, 5)

    # Domed barrel-vaulted 3/4 lid (x=4..27, y=6..16)
    for x in range(4, 28):
        # Slight arch across X + curved 3/4 barrel depth along Y
        arch = 0 if 7 <= x <= 24 else (1 if x in (5, 6, 25, 26) else 2)
        y_top = 6 + arch
        for y in range(y_top, 17):
            on_edge = x in (4, 27) or y == y_top
            is_strap = x in (5, 6, 14, 15, 16, 17, 25, 26)
            if on_edge:
                cv.set_px(x, y, cv.c("yellow", 0))
            elif y == 16:
                cv.set_px(x, y, cv.c("yellow", 5 if x < 22 else 4))
            elif is_strap:
                # Burnished golden straps over the dome
                shade = 5 if y <= y_top + 3 else (4 if y <= 13 else 3)
                if x >= 25:
                    shade = max(2, shade - 1)
                cv.set_px(x, y, cv.c("white", 6) if (y == y_top + 2 and x in (6, 15)) else cv.c("yellow", shade))
            else:
                # Royal crimson enamel / gilded filigree dome field
                if y in (y_top + 1, 15):
                    cv.set_px(x, y, cv.c("yellow", 4 if y == y_top + 1 else 3))
                else:
                    cv.set_px(x, y, cv.c("red" if y <= 10 and x < 20 else "maple", 3 if y <= 12 else 2))

    # Jewel cabochons studded on the domed lid!
    draw_gem(cv, 10, 11, "blue", size=2)
    draw_gem(cv, 21, 11, "blue", size=2)
    draw_gem(cv, 15, 9, "red", size=2)

    # Heavy coffer body front & sides (x=4..27, y=17..26)
    for y in range(17, 27):
        for x in range(4, 28):
            is_strap = x in (5, 6, 14, 15, 16, 17, 25, 26)
            if x in (4, 27) or y == 26:
                cv.set_px(x, y, cv.c("yellow", 0))
            elif y in (17, 25):
                cv.set_px(x, y, cv.c("yellow", 2 if y == 17 else 3))
            elif is_strap:
                cv.set_px(x, y, cv.c("yellow", 4 if x < 18 and y < 23 else 3))
            else:
                # Recessed crimson & gold panel with rivets
                if (x + y) % 5 == 0:
                    cv.set_px(x, y, cv.c("yellow", 3))
                else:
                    cv.set_px(x, y, cv.c("maple", 2 if x < 18 else 1))

    # Front panel sapphires & rubies
    cv.set_px(10, 21, cv.c("red", 4))
    cv.set_px(9, 20, cv.c("white", 6))
    cv.set_px(21, 21, cv.c("red", 4))
    cv.set_px(20, 20, cv.c("pink", 5))

    # Side heavy carrying rings (x=2..3 and x=28..29 at y=18..22)
    for rx, is_l in ((2, True), (28, False)):
        cv.fill_rect(rx, 18, 2, 5, cv.c("yellow", 0))
        cv.vline(rx + (0 if is_l else 1), 19, 21, cv.c("yellow", 5 if is_l else 3))

    # Ornate Sculpted Golden Lion-Head Clasp centered on lockplate (x=12..19, y=14..23)
    cv.fill_rect(12, 14, 8, 8, cv.c("yellow", 0))
    cv.fill_rect(13, 15, 6, 6, cv.c("orange", 3))  # mane
    cv.hline(13, 18, 15, cv.c("yellow", 5))
    cv.fill_rect(14, 16, 4, 4, cv.c("yellow", 4))  # lion face
    cv.set_px(15, 16, cv.c("white", 6))
    cv.set_px(14, 17, cv.c("kuro", 0))  # eyes
    cv.set_px(17, 17, cv.c("kuro", 0))
    cv.hline(15, 16, 18, cv.c("yellow", 5))  # snout
    # Golden ring held in lion's jaws (y=20..23)
    cv.stroke_ellipse(15.5, 21.5, 2.0, 1.5, cv.c("yellow", 5))
    cv.set_px(15, 21, cv.c("maple", 0))
    cv.set_px(16, 21, cv.c("maple", 0))

    # Four gilded clawed lion-paw feet (y=26..29)
    for fx in (4, 24):
        cv.fill_rect(fx, 26, 4, 3, cv.c("yellow", 0))
        cv.hline(fx + 1, fx + 2, 27, cv.c("yellow", 5 if fx < 16 else 4))
        cv.hline(fx, fx + 3, 28, cv.c("yellow", 3))
        cv.hline(fx, fx + 3, 29, cv.c("yellow", 0))

    return cv


# ---------------------------------------------------------------------------
# 10. abi-ogv2-marble-bust-pedestal-king (16x32, w=1, total_h=2)
# ---------------------------------------------------------------------------

def make_marble_bust_pedestal_king(ramps: dict) -> Canvas:
    cv = Canvas(1, 2, ramps)
    # Grounded shadow under plinth
    cv.rect_shadow(2, 26, 12, 4)

    # --- Fluted Pale Marble Pedestal (y=15..29) ---
    # 3/4 square marble capital top plane (x=2..13, y=15..18)
    cv.fill_rect(2, 15, 12, 4, cv.c("stone", 0))
    cv.fill_rect(3, 16, 10, 2, cv.c("white", 5))
    cv.hline(3, 12, 17, cv.c("white", 6))
    # Golden egg-and-dart collar trim at y=18
    for x in range(3, 13):
        cv.set_px(x, 18, cv.c("yellow", 5 if x % 2 == 0 else 3))

    # Fluted vertical marble shaft (x=3..12, y=19..25)
    cv.fill_rect(3, 19, 10, 7, cv.c("stone", 0))
    for y in range(19, 26):
        for x in range(4, 12):
            # Vertical flutes at x=5, 7, 9
            if x in (5, 7, 9):
                col = cv.c("stone", 4 if x < 9 else 3)
            else:
                col = cv.c("white", 6 if x <= 6 else (5 if x <= 10 else 3))
            cv.set_px(x, y, col)
    # Small gilded relief emblem (no text!) at center of shaft
    cv.fill_rect(6, 21, 4, 3, cv.c("yellow", 2))
    cv.fill_rect(7, 21, 2, 2, cv.c("yellow", 5))

    # Molded stepped marble base (x=2..13, y=26..29)
    cv.fill_rect(2, 26, 12, 4, cv.c("stone", 0))
    cv.hline(3, 12, 26, cv.c("white", 5))
    cv.hline(3, 12, 27, cv.c("cream", 5))
    cv.hline(2, 13, 28, cv.c("stone", 4))
    cv.set_px(2, 28, cv.c("stone", 0))
    cv.set_px(13, 28, cv.c("stone", 0))

    # --- Sculpted Bearded King Bust on Turned Socle (y=1..15) ---
    # Marble socle neck (x=6..9, y=14..15)
    cv.fill_rect(5, 14, 6, 2, cv.c("stone", 0))
    cv.hline(6, 9, 14, cv.c("stone", 4))
    cv.hline(6, 9, 15, cv.c("white", 5))

    # Draped royal cloak & shoulders (x=2..13, y=9..14) with crisp dark stone contour!
    shoulder_spans = {
        9: (4, 11),
        10: (3, 12),
        11: (2, 13),
        12: (2, 13),
        13: (3, 12),
        14: (4, 11),
    }
    for y, (sx0, sx1) in shoulder_spans.items():
        for x in range(sx0, sx1 + 1):
            if x in (sx0, sx1) or y == 14:
                cv.set_px(x, y, cv.c("stone", 0))
            else:
                fold = (x + y) % 3 == 0
                col = cv.c("stone", 4) if fold else cv.c("white", 6 if x <= 8 else 4)
                cv.set_px(x, y, col)
    # Restore socle highlight at neck bottom (y=14..15)
    cv.hline(6, 9, 14, cv.c("stone", 4))
    cv.hline(6, 9, 15, cv.c("white", 5))
    # Golden royal brooch clasping cloak at right shoulder (9..10, 10..11)
    cv.fill_rect(9, 10, 2, 2, cv.c("yellow", 5))
    cv.set_px(10, 11, cv.c("red", 4))

    # Sculpted King Head & Flowing Beard (x=5..10, y=3..11)
    cv.fill_rect(4, 3, 8, 7, cv.c("stone", 0))
    # Hair & face in pale Carrara marble
    cv.fill_rect(5, 4, 6, 5, cv.c("white", 5))
    cv.vline(5, 4, 8, cv.c("white", 6))
    cv.vline(10, 4, 8, cv.c("stone", 4))
    # Sculpted eye sockets & nose ridge
    cv.set_px(6, 6, cv.c("stone", 3))
    cv.set_px(9, 6, cv.c("stone", 3))
    cv.vline(7, 5, 7, cv.c("white", 6))  # proud marble nose bridge
    # Full forked royal marble beard (x=5..10, y=8..11)
    for bx, by, bi in (
        (5, 8, 5), (6, 8, 6), (7, 8, 5), (8, 8, 5), (9, 8, 4), (10, 8, 3),
        (5, 9, 4), (6, 9, 6), (7, 9, 5), (8, 9, 4), (9, 9, 4),
        (6, 10, 5), (7, 10, 4), (8, 10, 5), (9, 10, 3),
        (6, 11, 4), (9, 11, 3),
    ):
        cv.set_px(bx, by, cv.c("white", bi) if bi >= 5 else cv.c("coolwhite", bi))

    # Gilded Laurel-Crown (x=4..11, y=1..4)
    cv.hline(5, 10, 1, cv.c("yellow", 0))
    cv.hline(5, 10, 3, cv.c("yellow", 5))
    cv.hline(4, 11, 4, cv.c("yellow", 3))
    cv.set_px(4, 4, cv.c("yellow", 0))
    cv.set_px(11, 4, cv.c("yellow", 0))
    # Crown spikes & laurel leaves
    for cx_pt in (5, 7, 8, 10):
        cv.set_px(cx_pt, 2, cv.c("white", 6) if cx_pt == 7 else cv.c("yellow", 5))
    cv.set_px(5, 4, cv.c("moss", 4))
    cv.set_px(10, 4, cv.c("moss", 3))

    return cv


# ---------------------------------------------------------------------------
# 11. abi-ogv2-wrought-chandelier-brazier (32x32, w=2, total_h=2)
# ---------------------------------------------------------------------------

def make_wrought_chandelier_brazier(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    # Grounded shadow beneath tripod stand
    cv.ground_shadow(15.5, 27.5, 11.0, 2.8)

    # --- Heavy Wrought-Iron Tripod Stand (y=16..29) ---
    # Rear/side scrolled legs first
    cv.line(15, 21, 5, 28, cv.c("kuro", 0), thick=2)
    cv.line(15, 21, 6, 28, cv.c("kuro", 3))
    cv.line(16, 21, 26, 28, cv.c("kuro", 0), thick=2)
    cv.line(16, 21, 25, 28, cv.c("kuro", 2))
    # Curled iron scroll volutes at feet (5, 27..28) and (26, 27..28)
    for fx, dx in ((4, 1), (26, -1)):
        cv.fill_rect(fx, 27, 3, 2, cv.c("kuro", 0))
        cv.set_px(fx + 1, 27, cv.c("steel", 4))
    # Iron stretcher ring joining the three legs at y=24..25
    cv.stroke_ellipse(15.5, 24.5, 6.5, 1.8, cv.c("kuro", 1))
    cv.hline(11, 20, 25, cv.c("yellow", 3))  # bronze stretcher band

    # Central twisted wrought-iron column & front scrolled leg (x=14..17, y=16..29)
    cv.fill_rect(14, 16, 4, 10, cv.c("kuro", 0))
    for y in range(16, 26):
        cv.set_px(15, y, cv.c("steel", 4 if y % 2 == 0 else 2))
        cv.set_px(16, y, cv.c("kuro", 2 if y % 2 == 0 else 4))
    # Bronze decorative collar at y=20..21
    cv.hline(13, 18, 20, cv.c("yellow", 5))
    cv.hline(13, 18, 21, cv.c("yellow", 2))
    # Front center tripod foot (y=25..29)
    cv.fill_rect(14, 26, 4, 4, cv.c("kuro", 0))
    cv.vline(15, 26, 28, cv.c("steel", 4))
    cv.hline(13, 18, 29, cv.c("kuro", 0))

    # --- 3/4 Hexagonal Wrought-Iron & Bronze Candle Ring + Ember Bowl (y=6..17) ---
    # Back arc of hexagonal bronze/iron corona (y=6..11)
    hex_pts = [(3, 11), (9, 7), (22, 7), (28, 11), (22, 15), (9, 15)]
    for i in range(6):
        x1, y1 = hex_pts[i]
        x2, y2 = hex_pts[(i + 1) % 6]
        cv.line(x1, y1, x2, y2, cv.c("kuro", 0), thick=3)
        cv.line(x1, y1, x2, y2, cv.c("yellow", 4 if y1 <= 11 and y2 <= 11 else 5))

    # Radial iron struts supporting central bowl
    for vx, vy in hex_pts:
        cv.line(vx, vy, 15, 11, cv.c("kuro", 1))

    # Back-arc candles (drawn before central fire bowl so perspective overlaps cleanly!)
    draw_candle(cv, 9, 1, wax_h=3, holder=True)
    draw_candle(cv, 22, 1, wax_h=3, holder=True)

    # Central Wrought-Iron Ember Bowl with Glowing Coals & Fire (x=9..22, y=8..16)
    cv.fill_ellipse(15.5, 12.5, 6.5, 3.5, cv.c("kuro", 0))
    cv.fill_ellipse(15.5, 13.0, 5.5, 2.8, cv.c("kuro", 2))
    cv.hline(11, 20, 14, cv.c("yellow", 3))  # bronze bowl rim band
    # Glowing red-hot coal bed inside bowl
    cv.fill_ellipse(15.5, 11.2, 5.2, 2.2, cv.c("red", 2))
    for cx_e, cy_e, col_e in (
        (12, 11, ("orange", 4)), (14, 12, ("yellow", 4)), (16, 11, ("yellow", 5)),
        (18, 12, ("orange", 4)), (19, 11, ("red", 4)), (15, 10, ("orange", 5)),
    ):
        cv.set_px(cx_e, cy_e, cv.c(*col_e))
    # Dancing central brazier flames (y=5..11)
    cv.flame(15, 11, 6, "orange", "yellow")
    cv.flame(13, 11, 4, "red", "orange")
    cv.flame(18, 11, 5, "orange", "yellow")
    cv.set_px(15, 8, cv.c("white", 6))

    # Re-affirm crisp front corona bar in front of bowl (from (3,11)->(9,15)->(22,15)->(28,11))
    for i in (3, 4, 5):
        x1, y1 = hex_pts[i]
        x2, y2 = hex_pts[(i + 1) % 6]
        cv.line(x1, y1, x2, y2, cv.c("kuro", 0), thick=3)
        cv.line(x1, y1 - 1, x2, y2 - 1, cv.c("yellow", 5))
        cv.line(x1, y1, x2, y2, cv.c("yellow", 3))

    # Side & Front-arc lit wax candles (4 more -> 6 candles around the hexagon!)
    draw_candle(cv, 3, 5, wax_h=3, holder=True)
    draw_candle(cv, 28, 5, wax_h=3, holder=True)
    draw_candle(cv, 9, 9, wax_h=3, holder=True)
    draw_candle(cv, 22, 9, wax_h=3, holder=True)

    return cv


# ---------------------------------------------------------------------------
# 12. abi-ogv2-royal-red-gold-runner (48x32, w=3, total_h=2, kind="flat")
# ---------------------------------------------------------------------------

def make_royal_red_gold_runner(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    # NO drop shadow (`kind == "flat"`)

    # Woven end fringes on left (x=0..2) and right (x=45..47)
    for y in range(1, 31):
        if y % 2 == 1:
            # Individual cream/gold fringe tassels with transparent gaps at extreme tips
            cv.set_px(0, y, cv.c("cream", 5))
            cv.set_px(1, y, cv.c("yellow", 5))
            cv.set_px(2, y, cv.c("yellow", 3))
            cv.set_px(45, y, cv.c("yellow", 3))
            cv.set_px(46, y, cv.c("yellow", 5))
            cv.set_px(47, y, cv.c("cream", 4))
        else:
            cv.set_px(1, y, cv.c("yellow", 1))
            cv.set_px(2, y, cv.c("maple", 0))
            cv.set_px(45, y, cv.c("maple", 0))
            cv.set_px(46, y, cv.c("yellow", 1))

    # Main woven palace carpet body (x=2..45, y=0..31)
    for y in range(0, 32):
        for x in range(2, 46):
            dx = min(x - 2, 45 - x)
            dy = min(y, 31 - y)
            d = min(dx, dy)
            if d == 0:
                col = cv.c("maple", 0)
            elif d == 1:
                col = cv.c("maple", 2 if (x + y) % 2 == 0 else 1)
            elif d == 2:
                col = cv.c("yellow", 4 if (x + y) % 2 == 0 else 3)
            elif d in (3, 4, 5):
                # Wide gold filigree vine / meander border on dark crimson band
                vine = (
                    (d == 4 and (x + y) % 2 == 0)
                    or (d == 3 and (x % 4 in (0, 1) if dy <= 5 else y % 4 in (0, 1)))
                    or (d == 5 and (x % 4 in (2, 3) if dy <= 5 else y % 4 in (2, 3)))
                )
                col = cv.c("yellow", 5 if d == 4 else 4) if vine else cv.c("maple", 1)
            elif d == 6:
                col = cv.c("yellow", 3 if (x + y) % 2 else 4)
            else:
                # Inner royal crimson damask field (x=9..38, y=7..24)
                damask = ((x - 24) + (y - 16)) % 6 == 0 and ((x - 24) - (y - 16)) % 6 == 0
                weave = (x + y) % 2 == 0
                if damask:
                    col = cv.c("orange", 3)
                else:
                    col = cv.c("red", 3) if (weave and (x % 4 == 0 or y % 4 == 0)) else cv.c("maple", 3 if weave else 2)
            cv.set_px(x, y, col)

    # Four Sapphire Corner Medallions (at corners of the border/field: (7,6), (40,6), (7,25), (40,25))
    for mx, my in ((7, 6), (40, 6), (7, 25), (40, 25)):
        cv.fill_rect(mx - 2, my - 2, 5, 5, cv.c("yellow", 4))
        cv.fill_rect(mx - 1, my - 1, 3, 3, cv.c("blue", 2))
        cv.set_px(mx, my, cv.c("blue", 5))
        cv.set_px(mx - 1, my - 1, cv.c("white", 6))

    # Grand Central Golden Royal Sun-Lotus Medallion (center 23.5, 15.5)
    for y in range(9, 23):
        for x in range(16, 32):
            dd = abs(x - 23.5) * 0.85 + abs(y - 15.5) * 1.15
            if dd <= 2.2:
                cv.set_px(x, y, cv.c("white", 6) if dd <= 1.0 else cv.c("blue", 4))
            elif dd <= 3.8:
                cv.set_px(x, y, cv.c("yellow", 5))
            elif dd <= 5.5:
                petal = int(abs(x - 23.5)) == int(abs(y - 15.5)) or abs(x - 23.5) < 1.2 or abs(y - 15.5) < 1.2
                cv.set_px(x, y, cv.c("yellow", 4) if petal else cv.c("red", 4))
            elif dd <= 6.6:
                cv.set_px(x, y, cv.c("yellow", 3))

    # Flanking Sapphire-and-Gold Lozenges at left (13, 15.5) and right (34, 15.5)
    for lx in (13, 34):
        for dy in range(-3, 4):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 3:
                    col = cv.c("blue", 4) if abs(dx) + abs(dy) <= 1 else cv.c("yellow", 4)
                    cv.set_px(lx + dx, 15 + dy, col)
        cv.set_px(lx, 15, cv.c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 13. abi-ogv2-stained-lancet-sun-window (32x48, w=2, total_h=3, kind="hang")
# ---------------------------------------------------------------------------

def make_stained_lancet_sun_window(ramps: dict) -> Canvas:
    cv = Canvas(2, 3, ramps)
    # NO drop shadow (`kind == "hang"`)

    def arch_half_w(y: int) -> int:
        if y >= 18:
            return 13
        # Pointed gothic lancet arch from y=1 (half=1) to y=18 (half=13)
        t = (y - 1) / 17.0
        return max(1, int(round(1 + 12 * math.sin(t * math.pi * 0.5))))

    # Outer carved Gothic limestone arch & jambs (y=1..42)
    for y in range(1, 43):
        hw = arch_half_w(y)
        x0, x1 = 15 - hw, 16 + hw
        glass_hw = max(0, hw - 4)
        gx0, gx1 = 15 - glass_hw, 16 + glass_hw
        for x in range(x0, x1 + 1):
            if y >= 5 and gx0 <= x <= gx1 and glass_hw >= 1:
                continue  # stained glass cavity filled next
            on_outer = x in (x0, x1) or y == 1
            on_inner = y >= 4 and (x in (gx0 - 1, gx1 + 1) or (y == 4 and gx0 <= x <= gx1))
            if on_outer or on_inner:
                cv.set_px(x, y, cv.c("stone", 0))
            else:
                # Ashlar voussoir / colonnette shading
                voussoir = ((y // 4) + (0 if x < 16 else 1)) % 2 == 0
                if y in (18, 19):
                    # Carved column capitals
                    col = cv.c("cream", 6 if y == 18 else 3)
                elif x < 16:
                    col = cv.c("cream", 5 if voussoir else 4)
                    if x == x0 + 1:
                        col = cv.c("white", 5)
                else:
                    col = cv.c("stone", 5 if voussoir else 4)
                cv.set_px(x, y, col)

    # Stained-glass lancet interior (y=5..41) with gothic lead cames & jewel colors
    sun_cx, sun_cy = 15.5, 14.5
    for y in range(5, 42):
        glass_hw = max(1, arch_half_w(y) - 4)
        gx0, gx1 = 15 - glass_hw, 16 + glass_hw
        for x in range(gx0, gx1 + 1):
            # Lead cames & central stone mullion
            if y >= 22 and x in (15, 16):
                cv.set_px(x, y, cv.c("stone", 2 if x == 15 else 0))
                continue
            if y in (22, 32):
                cv.set_px(x, y, cv.c("kuro", 0))
                continue

            if y < 22:
                # Upper gothic rose-arch: Golden Sunburst in Royal Azure Sky!
                dx, dy = x - sun_cx, y - sun_cy
                dist = math.hypot(dx, dy)
                ang_ray = (abs(dx) < 1.2 or abs(dy) < 1.2 or abs(abs(dx) - abs(dy)) < 1.3)
                if dist <= 2.3:
                    col = cv.c("white", 6) if dist <= 1.2 else cv.c("yellow", 5)
                elif dist <= 3.3:
                    col = cv.c("kuro", 0)  # lead ring around sun core
                elif dist <= 6.8 and ang_ray:
                    col = cv.c("yellow", 5 if dist < 5.0 else 4) if (x + y) % 2 == 0 else cv.c("orange", 4)
                elif int(round(dist)) == 7:
                    col = cv.c("kuro", 0)  # rose tracery circle
                else:
                    col = cv.c("blue", 5 if y < 12 else (4 if (x + y) % 3 else 3))
            else:
                # Lower twin stained-glass lights: diamond quarry mosaic of ruby, emerald, sapphire, gold!
                # Lead diamond grid every 4px
                on_came = ((x + y) % 6 == 0) or ((x - y) % 6 == 0)
                if on_came:
                    col = cv.c("kuro", 0)
                else:
                    cell = ((x + y) // 6 + (x - y) // 6) % 4
                    if x in (gx0, gx1):
                        # Ruby & gold border quarries
                        col = cv.c("yellow", 4) if (y // 3) % 2 == 0 else cv.c("red", 4)
                    elif cell == 0:
                        col = cv.c("blue", 4 if (x + y) < 52 else 3)
                    elif cell == 1:
                        col = cv.c("red", 4 if y < 32 else 3)
                    elif cell == 2:
                        col = cv.c("green", 4 if x < 16 else 3)
                    else:
                        col = cv.c("yellow", 5 if y < 30 else 4)
                    # Diagonal sunlit crystal sheen across glass
                    if -2 <= (x - (y - 16)) <= -1:
                        col = cv.c("white", 6) if cell == 3 else cv.c("glass", 6)
            cv.set_px(x, y, col)

    # Projecting 3/4 carved stone window sill at bottom (x=1..30, y=42..46)
    cv.box34(1, 42, 30, 3, 3, "stone", seed=1301, grain="stone")
    # Colorful stained-glass light wash cast onto the top of the stone sill!
    for x in range(6, 26):
        if x < 12:
            cv.set_px(x, 43, cv.c("pink", 5))
        elif x < 19:
            cv.set_px(x, 43, cv.c("yellow", 5))
        else:
            cv.set_px(x, 43, cv.c("glass", 6))

    return cv


# ---------------------------------------------------------------------------
# 14. abi-ogv2-nobles-wine-goblet-sideboard (48x32, w=3, total_h=2, kind="wall")
# ---------------------------------------------------------------------------

def make_nobles_wine_goblet_sideboard(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    # Grounded shadow
    cv.rect_shadow(3, 26, 42, 4)

    # Low carved walnut backguard / gallery rail (x=3..44, y=5..9)
    cv.fill_rect(3, 6, 42, 4, cv.c("darkwood", 0))
    cv.hline(4, 43, 7, cv.c("wood", 4))
    cv.hline(4, 43, 6, cv.c("yellow", 3))
    for fx in (3, 23, 43):
        cv.fill_rect(fx, 4, 2, 3, cv.c("yellow", 0))
        cv.set_px(fx, 4, cv.c("yellow", 5))

    # Main 3/4 Carved Walnut Buffet Sideboard: top y=9..17 (9px deep!), front cabinet y=18..27
    cv.box34(2, 9, 44, 9, 10, "wood", seed=1401, grain="wood")

    # Carved front cabinet doors (3 arched burl-walnut doors + golden pulls + bracket feet)
    for dx0, dw in ((5, 11), (18, 12), (32, 11)):
        cv.fill_rect(dx0, 19, dw, 7, cv.c("darkwood", 0))
        cv.fill_rect(dx0 + 1, 20, dw - 2, 5, cv.c("darkwood", 3))
        cv.hline(dx0 + 2, dx0 + dw - 3, 20, cv.c("wood", 5))
        # Golden rosette pull
        mx = dx0 + dw // 2
        cv.fill_rect(mx - 1, 22, 2, 2, cv.c("yellow", 5))
        cv.set_px(mx, 23, cv.c("yellow", 2))
    # Fluted pilasters with gold capitals between doors
    for px in (3, 16, 30, 43):
        cv.vline(px, 19, 26, cv.c("cedar", 4))
        cv.set_px(px, 19, cv.c("yellow", 4))
    # Carved bracket feet (y=27..29)
    for fx in (3, 16, 30, 42):
        cv.fill_rect(fx, 27, 3, 2, cv.c("darkwood", 0))
        cv.set_px(fx + 1, 27, cv.c("wood", 4))

    # White & cream scalloped lace runner across middle of top plane (x=8..39, y=10..19)
    for y in range(10, 20):
        for x in range(8, 40):
            if y <= 17:
                lace_hole = (x in (8, 39) or y == 10) and (x + y) % 2 == 1
                if not lace_hole:
                    cv.set_px(x, y, cv.c("white", 6 if y == 17 or (x + y) % 3 else 4))
            else:
                # Overhanging lace scallops on front lip (y=18..19)
                if y == 18 or (x % 3 != 0):
                    cv.set_px(x, y, cv.c("white", 5 if y == 18 else 3))

    # --- Top-plane Royal Drinkware ---
    # 1) Tall Silver Wine Ewer with arched handle & spout (x=10..16, y=2..14)
    cv.fill_ellipse(13, 13.5, 2.5, 1.0, cv.c("steel", 1))
    cv.fill_ellipse(13, 10, 2.8, 3.2, cv.c("steel", 0))
    cv.fill_ellipse(13, 10, 2.0, 2.5, cv.c("steel", 5))
    cv.vline(12, 8, 12, cv.c("white", 6))  # silver belly specular
    # Narrow neck & flared pouring spout
    cv.fill_rect(12, 4, 3, 4, cv.c("steel", 0))
    cv.vline(13, 4, 7, cv.c("white", 6))
    cv.set_px(11, 3, cv.c("white", 6))   # spout lip
    cv.hline(12, 14, 3, cv.c("steel", 5))
    cv.set_px(13, 2, cv.c("yellow", 5))  # gilded lid finial
    # Sweeping silver handle on right (x=15..16, y=4..10)
    cv.vline(16, 5, 9, cv.c("steel", 4))
    cv.set_px(15, 4, cv.c("steel", 5))
    cv.set_px(15, 10, cv.c("steel", 2))

    # 2) Bulbous Ruby Crystal Decanter with gold stopper (x=20..25, y=3..14)
    cv.fill_ellipse(22.5, 11, 3.0, 2.8, cv.c("maple", 0))
    cv.fill_ellipse(22.5, 11, 2.2, 2.0, cv.c("red", 3))
    cv.set_px(21, 10, cv.c("white", 6))   # crystal glass highlight
    cv.set_px(22, 10, cv.c("pink", 4))
    cv.fill_rect(22, 6, 2, 3, cv.c("glass", 5))
    cv.vline(21, 6, 8, cv.c("glass", 1))
    cv.vline(24, 6, 8, cv.c("glass", 1))
    # Faceted golden stopper (y=3..5)
    cv.fill_rect(22, 3, 2, 3, cv.c("yellow", 5))
    cv.set_px(23, 4, cv.c("yellow", 2))

    # 3) Slender Emerald/Ruby Bottle behind/right (x=27..30, y=4..13)
    cv.fill_rect(27, 7, 4, 6, cv.c("maple", 0))
    cv.fill_rect(28, 8, 2, 4, cv.c("maple", 3))
    cv.set_px(28, 8, cv.c("pink", 5))
    cv.fill_rect(28, 5, 2, 3, cv.c("yellow", 4))  # gold foil neck
    cv.set_px(28, 4, cv.c("cream", 5))            # cork

    # 4) Three Jewel-Set Golden Chalices / Goblets on silver tray & left side
    # Silver round tray under right chalices (x=32..42, y=11..15)
    cv.fill_ellipse(37, 13, 5.0, 2.0, cv.c("steel", 1))
    cv.fill_ellipse(37, 12.8, 4.2, 1.4, cv.c("coolwhite", 5))
    for gx, gy in ((5, 8), (33, 7), (38, 8)):
        # Golden goblet cup, ruby wine surface, jeweled stem & foot
        cv.fill_rect(gx, gy, 4, 3, cv.c("yellow", 0))
        cv.hline(gx + 1, gx + 2, gy, cv.c("red", 3))      # wine inside rim
        cv.set_px(gx, gy + 1, cv.c("white", 6))
        cv.hline(gx + 1, gx + 2, gy + 1, cv.c("yellow", 5))
        cv.hline(gx + 1, gx + 2, gy + 2, cv.c("yellow", 3))
        cv.set_px(gx + 1, gy + 3, cv.c("blue", 4))        # sapphire stem node
        cv.set_px(gx + 2, gy + 3, cv.c("yellow", 2))
        cv.hline(gx, gx + 3, gy + 4, cv.c("yellow", 4))

    return cv


# ---------------------------------------------------------------------------
# 15. abi-ogv2-court-scribe-lectern-desk (32x32, w=2, total_h=2, kind="floor")
# ---------------------------------------------------------------------------

def make_court_scribe_lectern_desk(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    # Grounded shadow
    cv.rect_shadow(4, 25, 24, 5)

    # Pedestal desk front body (x=4..27, y=19..28)
    cv.box34(4, 7, 24, 12, 10, "wood", seed=1501, grain="wood")

    # Carved front pedestal: recessed royal seal arch in center + side drawers
    cv.fill_rect(11, 21, 10, 7, cv.c("darkwood", 0))
    cv.fill_rect(12, 22, 8, 5, cv.c("darkwood", 3))
    # Golden royal emblem in center panel
    cv.fill_rect(15, 23, 2, 3, cv.c("yellow", 5))
    cv.hline(14, 17, 24, cv.c("yellow", 4))
    # Side drawer brass pulls
    for dx in (6, 23):
        cv.fill_rect(dx, 21, 4, 2, cv.c("darkwood", 2))
        cv.set_px(dx + 1, 22, cv.c("yellow", 5))
        cv.fill_rect(dx, 25, 4, 2, cv.c("darkwood", 2))
        cv.set_px(dx + 1, 26, cv.c("yellow", 4))
    # Carved bracket feet at bottom corners (y=28..29)
    for fx in (4, 25):
        cv.fill_rect(fx, 28, 3, 2, cv.c("wood", 0))
        cv.set_px(fx + 1, 28, cv.c("wood", 4))

    # Rear flat gallery shelf (y=6..10, x=4..27) + brass gallery rail
    cv.hline(4, 27, 6, cv.c("yellow", 4))
    cv.set_px(4, 5, cv.c("yellow", 5))
    cv.set_px(27, 5, cv.c("yellow", 4))
    cv.hline(5, 26, 10, cv.c("darkwood", 1))

    # Slanted 3/4 emerald-leather writing slope (x=6..25, y=11..17) + brass book-stop lip (y=18)
    for y in range(11, 18):
        for x in range(6, 26):
            if x in (6, 25) or y == 11:
                cv.set_px(x, y, cv.c("midori", 0))
            else:
                cv.set_px(x, y, cv.c("midori", 3 if y <= 14 and x < 20 else 2))
    cv.hline(5, 26, 18, cv.c("yellow", 5))  # brass book-stop rail

    # --- Chancellor's Props on Desk ---
    # 1) Rolled spare parchment scroll on rear shelf (x=10..17, y=7..9)
    cv.fill_rect(10, 7, 8, 3, cv.c("kinari", 1))
    cv.hline(11, 16, 7, cv.c("white", 6))
    cv.hline(11, 16, 8, cv.c("cream", 5))
    cv.vline(13, 7, 8, cv.c("red", 3))  # crimson ribbon around spare scroll

    # 2) Unrolled Royal Parchment Imperial Edict Scroll overhanging front lip (x=8..19, y=10..21)
    cv.fill_rect(8, 10, 12, 11, cv.c("kinari", 1))
    cv.fill_rect(9, 10, 10, 10, cv.c("cream", 6))
    # Rolled top cylinder (y=10) & rolled overhanging bottom cylinder (y=20..21)
    cv.hline(8, 19, 10, cv.c("white", 6))
    cv.hline(8, 19, 20, cv.c("cream", 5))
    cv.hline(8, 19, 21, cv.c("kinari", 1))
    # Abstract wavy ink script strokes (irregular dashes — ZERO letters!)
    for sx, sy in (
        (10, 12), (11, 12), (13, 12), (14, 12), (15, 12), (17, 12),
        (10, 14), (12, 14), (13, 14), (15, 14), (16, 14),
        (10, 16), (11, 16), (12, 16), (14, 16),
    ):
        cv.set_px(sx, sy, cv.c("ink", 2))
    # Bright Crimson Wax Seal & Hanging Ribbons at (15..17, y=17..22)
    cv.vline(15, 19, 22, cv.c("red", 3))
    cv.vline(17, 19, 21, cv.c("maple", 2))
    draw_gem(cv, 16, 18, "red", size=2)

    # 3) Brass Inkwell & Sweeping White Feather Quill with crisp dark feather contour (x=21..29, y=1..14)
    # Brass inkwell pot at (21..24, y=11..14)
    cv.fill_rect(21, 11, 4, 4, cv.c("yellow", 0))
    cv.fill_rect(22, 12, 2, 2, cv.c("yellow", 5))
    cv.set_px(22, 11, cv.c("ink", 0))  # ink opening
    # Dark silhouette outline around the angled white goose-feather plume so it pops on any floor!
    plume_px = [(24, 8), (25, 7), (25, 6), (26, 5), (26, 4), (27, 3), (28, 2)]
    for qx, qy in plume_px:
        for ox in (-2, -1, 0, 1, 2):
            for oy in (-1, 0, 1, 2):
                if abs(ox) + abs(oy) <= 2:
                    cv.set_px(qx + ox, qy + oy, cv.c("steel", 1))
    cv.line(22, 11, 28, 2, cv.c("coolwhite", 4))
    for qx, qy in plume_px:
        cv.set_px(qx, qy, cv.c("white", 6))
        cv.set_px(qx + 1, qy + 1, cv.c("coolwhite", 5))
        cv.set_px(qx - 1, qy, cv.c("white", 6))

    # 4) Lit Brass Candlestick on top-left corner (x=6, y=1..9)
    draw_candle(cv, 6, 1, wax_h=4, holder=True)

    return cv


# ---------------------------------------------------------------------------
# 16. abi-ogv2-ceremonial-halberd-rack (48x32, w=3, total_h=2, kind="wall")
# ---------------------------------------------------------------------------

def make_ceremonial_halberd_rack(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    # Grounded shadow under oak rack base
    cv.rect_shadow(3, 26, 42, 4)

    # Rear notched oak crossbar (x=4..43, y=13..16)
    cv.fill_rect(4, 13, 40, 4, cv.c("wood", 0))
    cv.hline(5, 42, 14, cv.c("wood", 5))
    cv.hline(5, 42, 15, cv.c("wood", 3))

    # Base oak trough in 3/4 (x=3..44, y=20..28): recessed crimson-velvet liner + oak plinth
    cv.box34(3, 20, 42, 5, 4, "wood", seed=1601, grain="wood")
    # Recessed crimson velvet cushion inside base trough (x=6..41, y=21..23)
    cv.fill_rect(6, 21, 36, 3, cv.c("maple", 2))
    cv.hline(6, 41, 21, cv.c("maple", 0))
    # Brass corner plates on base plinth
    for bx in (3, 41):
        cv.fill_rect(bx, 24, 4, 4, cv.c("yellow", 0))
        cv.fill_rect(bx + 1, 25, 2, 2, cv.c("yellow", 5 if bx < 24 else 4))

    # Upright carved oak side posts (x=4..7 and x=40..43, y=8..25) with brass finials
    for px in (4, 40):
        cv.fill_rect(px, 9, 4, 16, cv.c("wood", 0))
        cv.vline(px + 1, 10, 24, cv.c("wood", 5 if px < 24 else 4))
        cv.vline(px + 2, 10, 24, cv.c("wood", 3))
        cv.fill_rect(px, 6, 4, 3, cv.c("yellow", 0))
        cv.fill_rect(px + 1, 7, 2, 2, cv.c("yellow", 5))
        cv.hline(px, px + 3, 9, cv.c("yellow", 3))

    # Helper to draw a ceremonial halberd (shaft + crescent axe + rear beak + spike + crimson tassel)
    def draw_halberd(sx: int, face_dir: int) -> None:
        # Polished mahogany/oak shaft from y=7..23
        cv.vline(sx, 7, 23, cv.c("darkwood", 4))
        cv.vline(sx + 1, 7, 23, cv.c("darkwood", 0))
        cv.set_px(sx, 18, cv.c("yellow", 4))  # brass shaft band
        # Tall spear spike at top (y=0..6) with crisp steel[0] tip & side outline
        cv.fill_rect(sx - 1, 1, 4, 6, cv.c("steel", 0))
        cv.set_px(sx, 0, cv.c("steel", 0))
        cv.set_px(sx + 1, 0, cv.c("steel", 0))
        cv.vline(sx, 1, 6, cv.c("white", 6))
        cv.vline(sx + 1, 2, 6, cv.c("steel", 4))
        # Gilded collar & flowing crimson silk tassel (y=7..12)
        cv.hline(sx - 1, sx + 2, 7, cv.c("yellow", 5))
        tx = sx - face_dir * 2
        cv.line(sx, 8, tx, 11, cv.c("maple", 0), thick=2)
        cv.line(sx, 8, tx, 11, cv.c("red", 4))
        cv.set_px(tx, 12, cv.c("yellow", 4))
        # Gleaming crescent steel axe blade on `face_dir` side (y=1..9) with dark steel[0] outer contour!
        blade_rows = ((1, 3), (2, 4), (3, 5), (4, 5), (5, 4), (6, 4), (7, 5), (8, 4), (9, 3))
        for dy, bw in blade_rows:
            for step in range(1, bw + 1):
                bx = sx + (1 if face_dir > 0 else 0) + face_dir * step
                if step == bw or dy in (1, 9):
                    col = cv.c("steel", 0)
                elif step == bw - 1:
                    col = cv.c("white", 6)
                elif step == 1:
                    col = cv.c("yellow", 4)
                else:
                    col = cv.c("steel", 5 if dy < 6 else 3)
                cv.set_px(bx, dy, col)
        # Rear armor-piercing beak fluke on `-face_dir` side (y=4..6)
        for step, fy in ((1, 4), (2, 5), (3, 6)):
            bx = sx + (0 if face_dir > 0 else 1) - face_dir * step
            cv.set_px(bx, fy - 1, cv.c("steel", 0))
            cv.set_px(bx, fy + 1, cv.c("steel", 0))
            cv.set_px(bx, fy, cv.c("steel", 5 if step < 3 else 0))

    # Left & Right Ceremonial Halberds facing outward!
    draw_halberd(11, -1)
    draw_halberd(35, 1)

    # Inner Pair: Tasseled Royal Winged Partisans / Spears (at x=18 and x=29)
    for sx, tc in ((18, "blue"), (29, "red")):
        cv.vline(sx, 7, 23, cv.c("cedar", 4))
        cv.vline(sx + 1, 7, 23, cv.c("wood", 0))
        # Spearhead & gilded lugs (y=1..7) with dark steel/gold contour
        cv.fill_rect(sx - 1, 2, 4, 5, cv.c("steel", 0))
        cv.set_px(sx, 1, cv.c("steel", 0))
        cv.vline(sx, 2, 6, cv.c("white", 6))
        cv.vline(sx + 1, 3, 6, cv.c("steel", 4))
        cv.fill_rect(sx - 2, 5, 6, 3, cv.c("yellow", 0))
        cv.hline(sx - 2, sx + 3, 6, cv.c("yellow", 5))
        cv.set_px(sx - 2, 5, cv.c("yellow", 4))
        cv.set_px(sx + 3, 5, cv.c("yellow", 3))
        # Colored silk tassel at y=7..10
        cv.vline(sx - 1, 7, 10, cv.c(tc, 4))
        cv.set_px(sx - 1, 10, cv.c("yellow", 4))

    # Centerpiece: Royal Dress Broadsword in Crimson-and-Gold Scabbard (x=23..24, y=3..23)
    # Ruby pommel & wire-wrapped grip (y=3..8)
    draw_gem(cv, 23, 4, "red", size=2)
    cv.vline(23, 6, 8, cv.c("darkwood", 4))
    cv.vline(24, 6, 8, cv.c("yellow", 3))
    # Wide golden cruciform guard (x=20..27, y=8..10)
    cv.fill_rect(20, 8, 8, 3, cv.c("yellow", 0))
    cv.hline(20, 27, 9, cv.c("yellow", 5))
    # Crimson velvet scabbard with gold chape & lockets (y=11..23)
    for y in range(11, 24):
        if y in (11, 16, 22, 23):
            cv.set_px(23, y, cv.c("yellow", 5))
            cv.set_px(24, y, cv.c("yellow", 3))
        else:
            cv.set_px(23, y, cv.c("red", 4))
            cv.set_px(24, y, cv.c("maple", 2))

    # Front lip of oak base trough overlapping weapon butts (y=24)
    cv.hline(4, 43, 24, cv.c("cedar", 5))

    return cv


# ---------------------------------------------------------------------------
# 17. abi-ogv2-palace-hearth-mantelpiece (48x48, w=3, total_h=3, kind="wall")
# ---------------------------------------------------------------------------

def make_palace_hearth_mantelpiece(ramps: dict) -> Canvas:
    cv = Canvas(3, 3, ramps)
    # Grounded shadow beneath raised marble hearth apron
    cv.rect_shadow(3, 42, 42, 5)

    # --- Upper Overmantel Chimney Breast (x=7..40, y=1..18) ---
    cv.box34(7, 1, 34, 3, 15, "cream", seed=1701, grain="stone")
    # Molded stone cornice at y=3..4
    cv.hline(6, 41, 3, cv.c("white", 6))
    cv.hline(6, 41, 4, cv.c("stone", 2))
    # Recessed cream marble panel with golden frame (x=10..37, y=6..17)
    cv.fill_rect(10, 6, 28, 12, cv.c("stone", 3))
    cv.fill_rect(11, 7, 26, 10, cv.c("cream", 5))

    # Ornate Gilded Baroque Clock / Royal Sunburst Crest centered on overmantel (x=18..29, y=6..16)
    cv.fill_ellipse(23.5, 11.5, 5.5, 4.8, cv.c("yellow", 1))
    cv.fill_ellipse(23.5, 11.5, 4.5, 4.0, cv.c("yellow", 5))
    # Crown spire atop clock
    cv.hline(22, 25, 6, cv.c("yellow", 5))
    cv.set_px(23, 5, cv.c("white", 6))
    # Enamel clock dial face & delicate hands (NO numbers!)
    cv.fill_ellipse(23.5, 11.5, 2.8, 2.8, cv.c("white", 6))
    cv.line(23, 11, 23, 9, cv.c("kuro", 0))
    cv.line(23, 11, 25, 12, cv.c("kuro", 1))
    cv.set_px(23, 11, cv.c("red", 4))

    # Pair of lit brass candlesticks resting on the mantel shelf (x=10 and x=37, y=11..19)
    draw_candle(cv, 10, 11, wax_h=4, holder=True)
    draw_candle(cv, 37, 11, wax_h=4, holder=True)

    # --- Projecting 3/4 Cream-Marble Mantel Shelf (x=2..45, y=18..24) ---
    marble_block_top(cv, 2, 18, 44, 4, seed=1702)
    # Molded frieze under shelf with gilded scrollwork (y=22..25)
    cv.fill_rect(3, 22, 42, 4, cv.c("stone", 0))
    cv.hline(4, 43, 22, cv.c("stone", 2))
    for x in range(4, 44):
        cv.set_px(x, 23, cv.c("yellow", 5 if x % 3 == 0 else 4) if 12 <= x <= 35 else cv.c("cream", 5))
        cv.set_px(x, 24, cv.c("yellow", 2) if 12 <= x <= 35 and x % 2 == 0 else cv.c("cream", 4))
    # Central golden royal escutcheon on frieze (x=22..25, y=22..25)
    cv.fill_rect(22, 22, 4, 4, cv.c("yellow", 4))
    draw_gem(cv, 23, 23, "red", size=2)

    # --- Raised 3/4 Marble Hearth Apron Slab at Floor (x=2..45, y=38..44) ---
    marble_block_top(cv, 2, 38, 44, 4, seed=1703)
    marble_riser_front(cv, 2, 42, 44, 3, seed=1704)

    # --- Deep Firebrick Hearth Box (x=12..35, y=25..39) ---
    for y in range(25, 40):
        for x in range(12, 36):
            if x in (12, 35) or y == 25:
                cv.set_px(x, y, cv.c("kuro", 0))
            else:
                # Sooty herringbone firebrick glowing warm near bottom center
                dist_fire = math.hypot((x - 23.5) * 0.8, y - 35)
                mortar = (y % 3 == 0) or ((x + (y // 3) * 2) % 4 == 0)
                if dist_fire < 9.5 and not mortar:
                    col = cv.c("brick", 3 if dist_fire < 6.5 else 2)
                else:
                    col = cv.c("kuro", 1 if mortar else 2)
                cv.set_px(x, y, col)

    # Split charred oak logs & glowing ember bed (x=15..32, y=35..39)
    cv.fill_rect(15, 36, 18, 3, cv.c("darkwood", 1))
    cv.line(16, 36, 30, 38, cv.c("darkwood", 3), thick=2)
    cv.line(17, 38, 31, 36, cv.c("wood", 2), thick=2)
    for ex in range(17, 31):
        if ex % 2 == 0:
            cv.set_px(ex, 38, cv.c("red", 4))
            cv.set_px(ex, 37, cv.c("orange", 4))

    # Roaring Multi-Tongue Hearth Fire (x=16..31, y=27..37) — warm blazing red/orange/gold!
    cv.flame(23, 37, 10, "red", "orange")
    cv.flame(19, 37, 8, "red", "orange")
    cv.flame(27, 37, 8, "red", "orange")
    cv.flame(21, 37, 7, "orange", "yellow")
    cv.flame(25, 37, 7, "orange", "yellow")
    cv.flame(23, 37, 6, "orange", "yellow")
    for hx, hy in ((21, 34), (23, 33), (23, 34), (25, 34)):
        cv.set_px(hx, hy, cv.c("white", 6))
    # Sparks rising in chimney
    for sx, sy in ((20, 27), (24, 26), (27, 28)):
        cv.set_px(sx, sy, cv.c("yellow", 5))

    # Warm orange firelight cast onto the front marble hearth slab!
    for y in range(39, 42):
        for x in range(14, 34):
            if abs(x - 23.5) + (y - 39) * 3 < 11:
                cv.set_px(x, y, cv.c("orange", 5) if abs(x - 23.5) < 5 and y == 39 else cv.c("cream", 6))

    # Gleaming Brass Andirons (firedogs) framing the logs (x=14..16 and x=31..33, y=33..40)
    for ax in (14, 31):
        cv.fill_rect(ax, 33, 3, 7, cv.c("yellow", 0))
        cv.vline(ax + 1, 34, 39, cv.c("yellow", 5))
        cv.set_px(ax + 1, 33, cv.c("white", 6))  # brass ball finial
        cv.hline(ax, ax + 2, 39, cv.c("yellow", 4))

    # --- Carved Marble Lion Corbel Jambs on Left (x=4..11) and Right (x=36..43, y=25..40) ---
    for jx, is_l in ((4, True), (36, False)):
        cv.fill_rect(jx, 25, 8, 16, cv.c("stone", 0))
        cv.fill_rect(jx + 1, 26, 6, 14, cv.c("cream", 5 if is_l else 4))
        # Sculpted Marble Lion Head Corbel (y=26..33)
        cv.fill_rect(jx + 1, 26, 6, 7, cv.c("stone", 3))      # carved mane relief
        cv.hline(jx + 1, jx + 6, 26, cv.c("white", 6))
        cv.fill_rect(jx + 2, 27, 4, 4, cv.c("white", 6 if is_l else 5))  # lion face
        cv.set_px(jx + 2, 28, cv.c("stone", 1))               # left eye
        cv.set_px(jx + 5, 28, cv.c("stone", 1))               # right eye
        cv.hline(jx + 3, jx + 4, 29, cv.c("cream", 6))        # snout
        cv.hline(jx + 2, jx + 5, 31, cv.c("yellow", 4))       # gilded collar ring
        # Fluted pilaster lower shaft & plinth (y=33..39)
        for fx in (jx + 2, jx + 4):
            cv.vline(fx, 33, 38, cv.c("stone", 4))
        cv.hline(jx + 1, jx + 6, 39, cv.c("white", 5))

    return cv


# ---------------------------------------------------------------------------
# 18. abi-ogv2-gilded-folding-screen (48x32, w=3, total_h=2, kind="floor")
# ---------------------------------------------------------------------------

def make_gilded_folding_screen(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)

    # Zig-zag 3/4 panel geometry:
    # Panel 0 (x=3..17): slopes UP from (3, 5) -> (17, 2)
    # Panel 1 (x=17..30): slopes DOWN from (17, 2) -> (30, 5)
    # Panel 2 (x=30..44): slopes UP from (30, 5) -> (44, 2)
    def panel_y_top(x: int) -> int:
        if x <= 17:
            return int(round(5.0 - 3.0 * (x - 3) / 14.0))
        if x <= 30:
            return int(round(2.0 + 3.0 * (x - 17) / 13.0))
        return int(round(5.0 - 3.0 * (x - 30) / 14.0))

    # Grounded zig-zag contact shadow following the 3 angled panels!
    for x in range(4, 46):
        yt = panel_y_top(min(44, max(3, x - 1)))
        yb = yt + 22
        cv.vline(x, yb + 1, yb + 3, cv.c("pavement", 1))
        if 5 <= x <= 44:
            cv.vline(x, yb + 1, yb + 2, cv.c("pavement", 0))

    # Draw each of the 3 folding screen panels (height = 21px + 2px 3/4 top edge + feet)
    for x in range(3, 45):
        yt = panel_y_top(x)
        yb = yt + 21
        panel_idx = 0 if x < 17 else (1 if x <= 30 else 2)
        in_fold = x in (3, 17, 30, 44)
        near_frame = x in (4, 16, 18, 29, 31, 43)

        # 2px visible 3/4 top thickness of lacquer frame!
        cv.set_px(x, yt, cv.c("darkwood", 0))
        if x in (3, 4, 16, 17, 18, 29, 30, 31, 43, 44):
            cv.set_px(x, yt + 1, cv.c("yellow", 5 if panel_idx != 1 else 4))  # brass corner caps
        else:
            cv.set_px(x, yt + 1, cv.c("wood", 5 if panel_idx != 1 else 4))

        for y in range(yt + 2, yb + 1):
            ry = y - (yt + 2)  # 0..19
            if in_fold or ry in (0, 19):
                cv.set_px(x, y, cv.c("darkwood", 0))
            elif near_frame or ry in (1, 14, 18):
                # Dark-lacquer stiles & middle rail
                cv.set_px(x, y, cv.c("darkwood", 4 if panel_idx != 1 else 3))
            elif ry >= 15:
                # Lower crimson & gold brocade dado panel (ry=15..17)
                fret = (x + ry) % 2 == 0 and ry == 16
                cv.set_px(x, y, cv.c("yellow", 4 if panel_idx != 1 else 3) if fret else cv.c("maple", 3 if panel_idx != 1 else 2))
            else:
                # Burnished gold-leaf brocade upper mural field (ry=2..13) — warm gold so white cranes pop!
                dither = (x + y) % 3 == 0
                if panel_idx == 1:
                    # Center angled-back panel slightly shaded for unmistakable 3D fold!
                    col = cv.c("yellow", 2) if dither else cv.c("yellow", 3)
                else:
                    col = cv.c("yellow", 3) if dither else cv.c("yellow", 4 if ry >= 6 else 5)
                cv.set_px(x, y, col)

        # Short lacquer stile feet with brass shoes at the 4 fold/end posts
        if x in (3, 4, 16, 17, 30, 31, 43, 44):
            cv.set_px(x, yb + 1, cv.c("darkwood", 0))
            cv.set_px(x, yb + 2, cv.c("yellow", 4 if x % 2 == 0 else 0))

    # Brass double hinges on the two fold stiles (x=16..18 and x=29..31)
    for hx in (16, 29):
        hy_top = panel_y_top(hx + 1)
        for dy in (6, 15):
            cv.hline(hx, hx + 2, hy_top + dy, cv.c("yellow", 5))
            cv.hline(hx, hx + 2, hy_top + dy + 1, cv.c("yellow", 2))

    # --- Hand-Painted Pine/Vine Boughs, Red Blossoms & White-and-Gold Cranes across the 3 Panels ---
    # Sweeping dark-wood pine/plum branch & emerald foliage across panels 1 -> 2 -> 3
    branch_pts = [
        (6, 15), (7, 14), (8, 13), (9, 13), (10, 12), (11, 12), (12, 11), (13, 11), (14, 10),
        (20, 10), (21, 11), (22, 11), (23, 12), (24, 13), (25, 13), (26, 14),
        (33, 14), (34, 13), (35, 12), (36, 11), (37, 11), (38, 10), (39, 9), (40, 9),
    ]
    for bx, by in branch_pts:
        cv.set_px(bx, by, cv.c("darkwood", 2))
    # Emerald pine needles / vine leaves & crimson blossoms
    for lx, ly in ((8, 12), (9, 12), (12, 10), (13, 10), (21, 10), (22, 10), (36, 10), (37, 10), (39, 8), (40, 8)):
        cv.set_px(lx, ly, cv.c("foliage", 3))
    for rx, ry in ((10, 11), (14, 9), (23, 11), (35, 11), (38, 9)):
        cv.set_px(rx, ry, cv.c("red", 3))

    # Painted Crane 1 in flight on left panel (crisp white wings, black wingtips, red crown!)
    for cx_p, cy_p, col_c in (
        (7, 7, ("kuro", 0)), (8, 7, ("white", 6)), (9, 7, ("white", 6)),
        (8, 8, ("white", 6)), (9, 8, ("white", 6)), (10, 8, ("white", 6)), (11, 8, ("white", 6)),
        (10, 9, ("kuro", 0)), (11, 9, ("kuro", 1)),
        (12, 7, ("white", 6)), (13, 6, ("red", 3)), (14, 6, ("darkwood", 1)),
    ):
        cv.set_px(cx_p, cy_p, cv.c(*col_c))

    # Crimson sun disc on center panel (x=23..25, y=6..8) + Crane 2 on right panel
    cv.fill_rect(23, 6, 3, 3, cv.c("red", 3))
    cv.set_px(24, 7, cv.c("orange", 4))
    for cx_p, cy_p, col_c in (
        (39, 6, ("kuro", 0)), (38, 6, ("white", 6)), (37, 7, ("white", 6)), (38, 7, ("white", 6)),
        (35, 8, ("white", 6)), (36, 8, ("white", 6)), (37, 8, ("white", 6)),
        (35, 9, ("kuro", 0)), (36, 9, ("kuro", 1)),
        (34, 7, ("white", 6)), (33, 6, ("red", 3)), (32, 6, ("darkwood", 1)),
    ):
        cv.set_px(cx_p, cy_p, cv.c(*col_c))

    return cv


# ---------------------------------------------------------------------------
# Metadata & Execution
# ---------------------------------------------------------------------------

SPRITE_SPECS: list[tuple[dict, object]] = [
    (
        {
            "id": "abi-ogv2-royal-lion-throne-dais",
            "name": "왕성 사자문장 진홍 단상 대옥좌",
            "desc": "이단 백대리석 진홍 양탄자 단상 위에 황금 사자 팔걸이와 홍옥 보주 대옥좌를 올린 알현실 중심 좌석",
            "w": 4, "total_h": 3, "h": 2, "up": 16,
            "kind": "floor", "gate_kind": "tall_furniture",
            "category": "throne", "category_ko": "알현실",
            "use": ["sit"],
            "tags": ["왕성", "옥좌", "알현실", "단상", "사자문장", "왕실"],
        },
        make_royal_lion_throne_dais,
    ),
    (
        {
            "id": "abi-ogv2-council-war-map-table",
            "name": "왕국 전략 지형모형 작전 원탁",
            "desc": "양피지 대륙 지도 위에 채색 성채와 군기 모형 및 황동 컴퍼스와 촛불을 배치한 참나무 작전 탁자",
            "w": 4, "total_h": 2, "h": 1, "up": 16,
            "kind": "floor", "gate_kind": "low_furniture",
            "category": "throne", "category_ko": "알현실",
            "use": ["read"],
            "tags": ["작전탁자", "전략지도", "지형모형", "왕성", "알현실", "회의"],
        },
        make_council_war_map_table,
    ),
    (
        {
            "id": "abi-ogv2-heraldic-sword-shield-crest",
            "name": "쌍검 교차 왕가 방패 벽장식",
            "desc": "은빛 대검 두 자루를 교차하고 황금 사자 문장과 진홍 리본을 두른 왕가 방패를 건 벽면 장식",
            "w": 2, "total_h": 2, "h": 0, "up": 32,
            "kind": "hang", "gate_kind": "wall_mounted",
            "category": "decor", "category_ko": "장식",
            "use": ["read"],
            "tags": ["방패장식", "쌍검", "왕가문장", "벽장식", "기사", "왕성"],
        },
        make_heraldic_sword_shield_crest,
    ),
    (
        {
            "id": "abi-ogv2-velvet-royal-banner-gold",
            "name": "금수놓이 진홍 왕실 수직 배너",
            "desc": "황동 가로봉 아래 황금 태양 왕관 자수와 금실 술을 매단 제비꼬리 진홍 벨벳 왕실 배너",
            "w": 1, "total_h": 3, "h": 0, "up": 48,
            "kind": "hang", "gate_kind": "wall_mounted",
            "category": "decor", "category_ko": "장식",
            "use": [],
            "tags": ["왕실배너", "진홍깃발", "금수", "벽걸이", "알현실", "왕관문양"],
        },
        make_velvet_royal_banner_gold,
    ),
    (
        {
            "id": "abi-ogv2-azure-knight-banner-silver",
            "name": "은빛 독수리 청색 기사단 배너",
            "desc": "창끝 장식봉에 걸린 짙은 청색 비단 바탕 위 은빛 쌍날개 독수리 문장과 은술 기사단 배너",
            "w": 1, "total_h": 3, "h": 0, "up": 48,
            "kind": "hang", "gate_kind": "wall_mounted",
            "category": "decor", "category_ko": "장식",
            "use": [],
            "tags": ["기사단배너", "청색깃발", "독수리문장", "은술", "벽걸이", "왕성"],
        },
        make_azure_knight_banner_silver,
    ),
    (
        {
            "id": "abi-ogv2-palace-feast-roast-table",
            "name": "통구이 만찬과 은촛대 연회 식탁",
            "desc": "백색 식탁보와 진홍 러너 위에 노릇한 통구이 대접시와 과일 그릇 및 삼지 은촛대를 차린 연회상",
            "w": 4, "total_h": 2, "h": 1, "up": 16,
            "kind": "floor", "gate_kind": "low_furniture",
            "category": "table", "category_ko": "식탁",
            "use": ["sit"],
            "tags": ["연회식탁", "만찬", "통구이", "은촛대", "궁전연회", "식탁"],
        },
        make_palace_feast_roast_table,
    ),
    (
        {
            "id": "abi-ogv2-royal-canopy-bed-crimson",
            "name": "금관 천개 진홍 비단 왕실 침대",
            "desc": "황금 왕관 천개와 묶어 올린 진홍 비단 휘장 및 금박 자수 침구를 갖춘 호두나무 사주 왕실 침대",
            "w": 3, "total_h": 3, "h": 2, "up": 16,
            "kind": "floor", "gate_kind": "tall_furniture",
            "category": "bed", "category_ko": "침대",
            "use": ["sleep"],
            "tags": ["왕실침대", "천개침대", "진홍휘장", "귀족침실", "호두나무", "침구"],
        },
        make_royal_canopy_bed_crimson,
    ),
    (
        {
            "id": "abi-ogv2-carved-oak-throne-chair",
            "name": "금장 조각 참나무 귀빈 팔걸이의자",
            "desc": "누빔 진홍 벨벳 등받이와 황동 징을 박고 소용돌이 조각 팔걸이를 더한 참나무 귀빈 의자",
            "w": 1, "total_h": 2, "h": 1, "up": 16,
            "kind": "floor", "gate_kind": "low_furniture",
            "category": "chair", "category_ko": "의자",
            "use": ["sit"],
            "tags": ["귀빈의자", "팔걸이의자", "벨벳의자", "참나무", "왕성가구", "좌석"],
        },
        make_carved_oak_throne_chair,
    ),
    (
        {
            "id": "abi-ogv2-gilded-treasure-coffer",
            "name": "보석 박힌 왕실 황금 보물궤",
            "desc": "둥근 금장 덮개에 청옥과 홍옥을 박고 정면에 황금 사자 머리 걸쇠를 단 중후한 왕실 보물궤",
            "w": 2, "total_h": 2, "h": 1, "up": 16,
            "kind": "floor", "gate_kind": "container",
            "category": "storage", "category_ko": "수납",
            "use": ["open"],
            "tags": ["보물궤", "황금상자", "보석상자", "왕실금고", "수납함", "사자장식"],
        },
        make_gilded_treasure_coffer,
    ),
    (
        {
            "id": "abi-ogv2-marble-bust-pedestal-king",
            "name": "초대 국왕 백대리석 흉상 기단",
            "desc": "월계 왕관과 망토를 두른 수염 난 국왕 흉상을 세로 홈 조각 백대리석 기단 위에 올린 조형물",
            "w": 1, "total_h": 2, "h": 1, "up": 16,
            "kind": "floor", "gate_kind": "tall_furniture",
            "category": "decor", "category_ko": "장식",
            "use": ["read"],
            "tags": ["대리석흉상", "국왕조각", "기단", "궁전장식", "조각상", "왕실"],
        },
        make_marble_bust_pedestal_king,
    ),
    (
        {
            "id": "abi-ogv2-wrought-chandelier-brazier",
            "name": "육각 연철 촛불 대형 입식 화로대",
            "desc": "묵직한 삼각 연철 받침 위에 붉은 숯불 화구와 촛불 여섯 개를 두른 청동 고리형 입식 화로대",
            "w": 2, "total_h": 2, "h": 1, "up": 16,
            "kind": "floor", "gate_kind": "tall_furniture",
            "category": "lighting", "category_ko": "조명",
            "use": ["light"],
            "tags": ["입식화로", "촛불조명", "연철받침", "화로대", "궁전조명", "불빛"],
        },
        make_wrought_chandelier_brazier,
    ),
    (
        {
            "id": "abi-ogv2-royal-red-gold-runner",
            "name": "황금 테두리 진홍 궁전 직조 양탄자",
            "desc": "진홍 바탕에 황금 덩굴 테두리와 네 귀퉁이 청옥 메달리온 및 양끝 술을 직조한 궁전 양탄자",
            "w": 3, "total_h": 2, "h": 2, "up": 0,
            "kind": "flat", "gate_kind": "other",
            "category": "rug", "category_ko": "깔개",
            "use": ["walk"],
            "tags": ["궁전양탄자", "진홍카펫", "금박문양", "깔개", "알현실바닥", "직조러그"],
        },
        make_royal_red_gold_runner,
    ),
    (
        {
            "id": "abi-ogv2-stained-lancet-sun-window",
            "name": "태양문양 첨두 스테인드글라스 창",
            "desc": "뾰족한 석조 아치 틀 안에 황금 태양광과 청색 하늘 및 보석빛 색유리를 끼운 궁전 첨두창",
            "w": 2, "total_h": 3, "h": 0, "up": 48,
            "kind": "hang", "gate_kind": "wall_mounted",
            "category": "window", "category_ko": "창문",
            "use": [],
            "tags": ["스테인드글라스", "첨두창", "태양문양", "색유리창", "석조아치", "궁전창문"],
        },
        make_stained_lancet_sun_window,
    ),
    (
        {
            "id": "abi-ogv2-nobles-wine-goblet-sideboard",
            "name": "황금 성배와 포도주병 귀족 찬장",
            "desc": "레이스 덮개를 깐 호두나무 찬장 위에 은주전자와 홍빛 포도주병 및 황금 잔을 진열한 가구",
            "w": 3, "total_h": 2, "h": 1, "up": 16,
            "kind": "wall", "gate_kind": "low_furniture",
            "category": "storage", "category_ko": "수납",
            "use": ["search"],
            "tags": ["귀족찬장", "포도주병", "황금성배", "호두나무", "연회가구", "수납장"],
        },
        make_nobles_wine_goblet_sideboard,
    ),
    (
        {
            "id": "abi-ogv2-court-scribe-lectern-desk",
            "name": "양피지 칙서와 깃펜 재상 집무대",
            "desc": "밀랍 인장을 찍은 양피지 칙서와 흰 깃펜 및 황동 잉크병과 촛불을 올린 경사형 재상 집무대",
            "w": 2, "total_h": 2, "h": 1, "up": 16,
            "kind": "floor", "gate_kind": "low_furniture",
            "category": "desk", "category_ko": "책상",
            "use": ["read", "search"],
            "tags": ["재상집무대", "경사책상", "양피지칙서", "깃펜", "잉크병", "궁전서재"],
        },
        make_court_scribe_lectern_desk,
    ),
    (
        {
            "id": "abi-ogv2-ceremonial-halberd-rack",
            "name": "금장 미늘창과 의장검 거치 선반",
            "desc": "붉은 술이 달린 은빛 금장 미늘창과 왕실 의장검을 나란히 세워 보관하는 참나무 무기 거치대",
            "w": 3, "total_h": 2, "h": 1, "up": 16,
            "kind": "wall", "gate_kind": "tall_furniture",
            "category": "weapon", "category_ko": "무기",
            "use": ["search"],
            "tags": ["무기거치대", "미늘창", "의장검", "근위대", "왕성무기고", "창거치대"],
        },
        make_ceremonial_halberd_rack,
    ),
    (
        {
            "id": "abi-ogv2-palace-hearth-mantelpiece",
            "name": "사자 부조 대리석 궁전 대벽난로",
            "desc": "사자 머리 기둥과 금장 상부 장식을 갖추고 황동 장작받침 뒤로 불꽃이 타오르는 대리석 벽난로",
            "w": 3, "total_h": 3, "h": 1, "up": 32,
            "kind": "wall", "gate_kind": "structure",
            "category": "hearth", "category_ko": "벽난로",
            "use": ["light"],
            "tags": ["대리석벽난로", "궁전난로", "사자부조", "장작불", "귀족침실", "난방"],
        },
        make_palace_hearth_mantelpiece,
    ),
    (
        {
            "id": "abi-ogv2-gilded-folding-screen",
            "name": "금박 문양 삼폭 귀족 탈의 병풍",
            "desc": "황동 경첩으로 이은 흑단 틀 안에 황금 학과 덩굴 그림 비단을 장식한 삼폭 접이식 귀족 병풍",
            "w": 3, "total_h": 2, "h": 1, "up": 16,
            "kind": "floor", "gate_kind": "tall_furniture",
            "category": "decor", "category_ko": "장식",
            "use": [],
            "tags": ["삼폭병풍", "금박병풍", "학문양", "귀족침실", "접이식가림막", "궁전장식"],
        },
        make_gilded_folding_screen,
    ),
]

REQUIRED_KEYS = {
    "id", "name", "desc", "w", "total_h", "h", "up",
    "kind", "gate_kind", "category", "category_ko", "use", "tags",
}


def main() -> None:
    ramps, allowed_rgb, _ = load_ramps("fable-city.json")
    items: list[dict] = []
    seen_descs: set[str] = set()

    for meta, builder in SPRITE_SPECS:
        if set(meta.keys()) != REQUIRED_KEYS:
            raise RuntimeError(f"Key mismatch on {meta['id']}: {set(meta.keys()) ^ REQUIRED_KEYS}")
        if meta["kind"] == "hang":
            if meta["h"] != 0 or meta["up"] != meta["total_h"] * 16:
                raise RuntimeError(f"Invalid hang dimensions on {meta['id']}")
        else:
            if meta["total_h"] != meta["h"] + (meta["up"] // 16):
                raise RuntimeError(f"Invalid floor/wall/flat dimensions on {meta['id']}")
        if meta["desc"] in seen_descs:
            raise RuntimeError(f"Duplicate desc on {meta['id']}")
        seen_descs.add(meta["desc"])
        for t in meta["tags"]:
            if ASCII_WORD_RE.search(t):
                raise RuntimeError(f"ASCII tag '{t}' on {meta['id']}")

        cv = builder(ramps)
        if cv.w != meta["w"] * 16 or cv.h != meta["total_h"] * 16:
            raise RuntimeError(f"Canvas size mismatch on {meta['id']}: {cv.w}x{cv.h}")

        rep = save_and_verify(cv, PIECES_DIR, meta["id"], allowed_rgb, min_colors=8)
        items.append(meta)
        print(
            f"[OK] {rep['id']:40s} {rep['width']:2d}x{rep['height']:2d}  "
            f"colors={rep['colors']:2d}  sha={rep['sha']}"
        )

    validate_worker_meta(items, 18, "atlas_biome_interior")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n[DONE] W01 generated & verified {len(items)} sprites -> {META_PATH}")


if __name__ == "__main__":
    main()
