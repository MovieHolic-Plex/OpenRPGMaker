#!/usr/bin/env python3
"""Worker W13 (`fantasy-ogv2-280`, Track 3D): `gothic_manor` Vampire Castle Interiors,
Crypt & Moonlit Graveyard — 20 Carbon-Medium 1-Pass 3/4 Pixel-Art Sprites (10 indoor + 10 outdoor).

Strictly locked to `harness/object-gen-v2/palettes/gothic-manor.json`:
  - `yellow`   = tarnished antique silver
  - `orange`   = warm amber candle / lantern / torch flame
  - `red`/`maple` = blood crimson velvet, satin, roses & ruby wine
  - `stone`/`white` = pale bone ashlar & moonlit marble
  - `wood`/`darkwood` = moonlit ebony & aged rosewood
  - `kuro`/`steel`/`ink` = forged wrought iron, obsidian & raven plumage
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
    TRANSPARENT,
    Canvas,
    Color,
    h2d,
    load_ramps,
    save_and_verify,
    validate_worker_meta,
)

ROOT = SCRIPT_DIR.parents[2]
OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-280" / "track3-gothic"
PIECES_DIR = OUT_DIR / "pieces"
META_PATH = OUT_DIR / "meta_w13.json"


# ---------------------------------------------------------------------------
# Gothic Manor Material & Micro-Detail Helpers
# ---------------------------------------------------------------------------

def draw_candle_flame(cv: Canvas, cx: int, y_tip: int, tall: bool = False) -> None:
    """Warm amber candle flame (since `yellow` is silver in gothic-manor.json)."""
    if tall:
        cv.set_px(cx, y_tip, cv.c("orange", 3))
        cv.hline(cx - 1, cx + 1, y_tip + 1, cv.c("orange", 4))
        cv.set_px(cx, y_tip + 1, cv.c("orange", 5))
        cv.hline(cx - 1, cx + 1, y_tip + 2, cv.c("orange", 3))
        cv.set_px(cx, y_tip + 2, cv.c("white", 6))
        cv.set_px(cx, y_tip + 3, cv.c("orange", 4))
    else:
        cv.set_px(cx, y_tip, cv.c("orange", 4))
        cv.hline(cx - 1, cx + 1, y_tip + 1, cv.c("orange", 3))
        cv.set_px(cx, y_tip + 1, cv.c("white", 6))
        cv.set_px(cx, y_tip + 2, cv.c("orange", 5))


def draw_crimson_rose(cv: Canvas, cx: int, cy: int, big: bool = False) -> None:
    """Crisp gothic blood-crimson rose blossom with dark-teal briar leaves."""
    cv.set_px(cx - 1, cy + 1, cv.c("foliage", 2))
    cv.set_px(cx + 1, cy + 1, cv.c("foliage", 3))
    if big:
        cv.fill_rect(cx - 1, cy - 1, 3, 3, cv.c("maple", 2))
        cv.set_px(cx - 2, cy, cv.c("foliage", 3))
        cv.set_px(cx + 2, cy + 1, cv.c("foliage", 1))
        cv.set_px(cx - 1, cy - 1, cv.c("red", 4))
        cv.set_px(cx, cy - 1, cv.c("red", 5))
        cv.set_px(cx + 1, cy - 1, cv.c("red", 2))
        cv.set_px(cx - 1, cy, cv.c("red", 3))
        cv.set_px(cx, cy, cv.c("maple", 1))
        cv.set_px(cx + 1, cy, cv.c("red", 3))
        cv.set_px(cx, cy + 1, cv.c("maple", 0))
    else:
        cv.set_px(cx, cy, cv.c("red", 3))
        cv.set_px(cx - 1, cy, cv.c("red", 4))
        cv.set_px(cx, cy - 1, cv.c("red", 5))
        cv.set_px(cx + 1, cy, cv.c("maple", 1))


def draw_mini_skull(cv: Canvas, cx: int, cy: int) -> None:
    """3x3 / 4x3 miniature pale catacomb skull with hollow dark eye sockets."""
    cv.hline(cx - 1, cx + 1, cy - 1, cv.c("white", 5))
    cv.set_px(cx - 1, cy - 1, cv.c("white", 6))
    cv.hline(cx - 1, cx + 1, cy, cv.c("cream", 4))
    cv.set_px(cx - 1, cy, cv.c("kuro", 0))
    cv.set_px(cx + 1, cy, cv.c("kuro", 0))
    cv.set_px(cx, cy, cv.c("white", 4))
    cv.set_px(cx, cy + 1, cv.c("cream", 2))


def draw_perched_raven(cv: Canvas, x: int, y: int, facing: int = -1) -> None:
    """Glossy obsidian raven (`facing=-1` looks left, `+1` looks right)."""
    # Body
    for dy in range(4):
        for dx in range(-2, 3):
            if abs(dx) == 2 and dy in (0, 3):
                continue
            col = cv.c("kuro", 1 if dx * facing < 0 else 2)
            if dy == 1 and dx == 0:
                col = cv.c("navy", 2)  # iridescent wing sheen
            cv.set_px(x + dx, y + dy, col)
    # Tail feathers angled down-back
    tx = x - facing * 2
    cv.set_px(tx, y + 3, cv.c("kuro", 0))
    cv.set_px(tx - facing, y + 4, cv.c("kuro", 1))
    cv.set_px(tx - facing * 2, y + 5, cv.c("kuro", 0))
    # Head, crimson eye, and silver-slate beak
    hx = x + facing * 1
    hy = y - 2
    cv.fill_rect(hx - 1, hy, 3, 2, cv.c("kuro", 1))
    cv.set_px(hx - facing, hy, cv.c("kuro", 3))
    cv.set_px(hx, hy + 1, cv.c("red", 4))  # glowing red eye
    cv.set_px(hx + facing * 2, hy + 1, cv.c("yellow", 3))  # sharp beak
    cv.set_px(hx + facing * 3, hy + 1, cv.c("yellow", 1))
    # Talons
    cv.set_px(x - 1, y + 4, cv.c("yellow", 2))
    cv.set_px(x + 1, y + 4, cv.c("yellow", 2))


def gothic_shadow(cv: Canvas, x0: int, y0: int, w: int, h: int) -> None:
    """2-tone grounded contact shadow in dark slate / asphalt."""
    cv.fill_rect(x0, y0, w, h, cv.c("pavement", 1))
    cv.fill_rect(x0 + 1, y0 + 1, max(1, w - 2), max(1, h - 2), cv.c("asphalt", 0))
    cv.set_px(x0, y0, TRANSPARENT)
    cv.set_px(x0 + w - 1, y0, TRANSPARENT)
    cv.set_px(x0, y0 + h - 1, TRANSPARENT)
    cv.set_px(x0 + w - 1, y0 + h - 1, TRANSPARENT)


# ===========================================================================
# INDOOR SPRITES (1..10)
# ===========================================================================

def build_01_pipe_organ(ramps: dict[str, list[Color]]) -> Canvas:
    """1. gm-ogv2-pipe-organ-crimson-velvet (4x3 = 64x48)."""
    cv = Canvas(4, 3, ramps)
    gothic_shadow(cv, 4, 39, 57, 6)
    gothic_shadow(cv, 18, 42, 29, 5)

    # Main 3/4 Ebony Case Body (x=5..58, y=6..41)
    cv.box34(5, 7, 54, 4, 34, "darkwood", grain="wood", seed=11)
    # Left & Right Projecting Gothic Pipe Towers (x=5..17, x=46..58, y=3..25)
    for tx in (5, 46):
        cv.box34(tx, 4, 13, 3, 21, "wood", grain="wood", seed=tx)
        # Pointed gothic gables & antique-silver spire finials
        cv.line(tx + 1, 4, tx + 6, 1, cv.c("darkwood", 0))
        cv.line(tx + 11, 4, tx + 6, 1, cv.c("darkwood", 0))
        cv.hline(tx + 3, tx + 9, 3, cv.c("wood", 4))
        cv.hline(tx + 5, tx + 7, 2, cv.c("wood", 5))
        cv.set_px(tx + 6, 0, cv.c("yellow", 5))
        cv.set_px(tx + 6, 1, cv.c("yellow", 3))
        cv.set_px(tx + 1, 2, cv.c("yellow", 4))
        cv.set_px(tx + 11, 2, cv.c("yellow", 3))
        # Recessed dark pipe bay
        cv.fill_rect(tx + 2, 7, 9, 16, cv.c("kuro", 0))
        # 3 large silver organ pipes per side tower
        for pi, px0 in enumerate((tx + 2, tx + 5, tx + 8)):
            top_y = 8 if pi != 1 else 7
            for y in range(top_y, 23):
                cv.set_px(px0, y, cv.c("yellow", 5 if y < 16 else 4))
                cv.set_px(px0 + 1, y, cv.c("yellow", 3))
                cv.set_px(px0 + 2, y, cv.c("steel", 1))
            # Pipe mouth & crimson collar
            cv.hline(px0, px0 + 1, 20, cv.c("kuro", 0))
            cv.hline(px0, px0 + 1, 21, cv.c("red", 3))
            cv.set_px(px0, top_y + 1, cv.c("white", 6))

    # Central Wide Gothic Arch Pipe Bay (x=18..45, y=2..24)
    cv.fill_rect(18, 6, 28, 18, cv.c("darkwood", 1))
    cv.fill_rect(20, 8, 24, 15, cv.c("kuro", 0))
    # Bat-wing scrollwork pediment & central spire (x=21..42, y=1..7)
    for dx in range(11):
        wing_y = 5 - (dx // 3)
        cv.hline(31 - dx, 32 + dx, 6, cv.c("darkwood", 0))
        cv.set_px(31 - dx, wing_y + (dx % 2), cv.c("wood", 4))
        cv.set_px(32 + dx, wing_y + (dx % 2), cv.c("wood", 3))
    cv.vline(31, 0, 5, cv.c("yellow", 5))
    cv.vline(32, 1, 5, cv.c("yellow", 2))
    cv.hline(29, 34, 4, cv.c("red", 3))  # crimson bat-heart cabochon

    # 11 Central Antique-Silver Pipes in V-and-Crown Formation (x=21..42)
    heights = [9, 11, 12, 10, 8, 7, 8, 10, 12, 11, 9]
    for idx, px0 in enumerate(range(21, 43, 2)):
        ty = heights[idx]
        for y in range(ty, 23):
            cv.set_px(px0, y, cv.c("yellow", 5 if idx % 2 == 0 else 4))
            cv.set_px(px0 + 1, y, cv.c("yellow", 2))
        cv.set_px(px0, 20, cv.c("kuro", 0))
        cv.set_px(px0, ty + 1, cv.c("white", 6))
    cv.hline(19, 44, 22, cv.c("wood", 4))
    cv.hline(19, 44, 23, cv.c("darkwood", 0))

    # Projecting 3/4 Console Desk & Two-Manual Keyboard (x=7..56, y=24..33)
    cv.box34(7, 24, 50, 4, 6, "wood", grain="wood", seed=29)
    # Open score book on silver music desk (pure dot-and-bar notes, NO letters!)
    cv.fill_rect(26, 22, 12, 6, cv.c("darkwood", 0))
    cv.fill_rect(27, 23, 5, 4, cv.c("white", 5))
    cv.fill_rect(32, 23, 5, 4, cv.c("cream", 4))
    for ny in (24, 26):
        cv.set_px(28, ny, cv.c("red", 3))
        cv.hline(29, 30, ny, cv.c("kuro", 2))
        cv.hline(33, 35, ny, cv.c("kuro", 2))
    cv.hline(26, 37, 27, cv.c("yellow", 4))

    # Silver stop-knobs left & right of manuals
    for sx in (10, 13, 50, 53):
        for sy in (28, 30):
            cv.set_px(sx, sy, cv.c("yellow", 5))
            cv.set_px(sx + 1, sy, cv.c("red", 3))

    # Upper & Lower Organ Manuals (x=16..47, y=28..32)
    cv.fill_rect(16, 28, 32, 5, cv.c("kuro", 0))
    for my in (29, 31):
        cv.hline(17, 46, my, cv.c("white", 6 if my == 31 else 5))
        for kx in range(18, 46, 3):
            cv.set_px(kx, my - 1, cv.c("kuro", 0))
            cv.set_px(kx, my, cv.c("kuro", 1))
    cv.hline(8, 55, 33, cv.c("yellow", 3))

    # Twin Silver Candle Sconces on Tower Cheeks (x=11 and x=52)
    for scx in (11, 52):
        cv.hline(scx - 2, scx + 2, 21, cv.c("yellow", 4))
        cv.vline(scx, 21, 23, cv.c("yellow", 2))
        for cx_off in (-2, 2):
            cv.vline(scx + cx_off, 18, 20, cv.c("cream", 5))
            cv.set_px(scx + cx_off, 19, cv.c("red", 3))  # wax drip
            draw_candle_flame(cv, scx + cx_off, 15)

    # Recessed Pedalboard & Gothic Paneling under Console (x=10..53, y=34..40)
    cv.fill_rect(10, 34, 44, 7, cv.c("darkwood", 1))
    for px in range(21, 43, 2):
        cv.vline(px, 37, 40, cv.c("wood", 4 if px % 4 == 1 else 2))

    # Foreground 3/4 Tufted Blood-Crimson Velvet Bench (x=19..44, y=35..45)
    cv.fill_rect(19, 35, 26, 5, cv.c("red", 2))
    cv.hline(20, 43, 35, cv.c("red", 4))
    cv.hline(20, 43, 36, cv.c("red", 3))
    cv.hline(19, 44, 39, cv.c("maple", 0))
    cv.set_px(19, 35, TRANSPARENT)
    cv.set_px(44, 35, TRANSPARENT)
    for tx in (23, 28, 35, 40):
        cv.set_px(tx, 37, cv.c("maple", 0))
        cv.set_px(tx - 1, 36, cv.c("red", 5))
    # Bench ebony apron, silver studs & 4 legs
    cv.fill_rect(19, 40, 26, 2, cv.c("darkwood", 2))
    cv.set_px(20, 40, cv.c("yellow", 4))
    cv.set_px(43, 40, cv.c("yellow", 3))
    for lx in (19, 42):
        cv.fill_rect(lx, 41, 3, 5, cv.c("darkwood", 0))
        cv.vline(lx + 1, 41, 44, cv.c("wood", 4 if lx == 19 else 2))
    cv.vline(23, 42, 44, cv.c("darkwood", 0))
    cv.vline(40, 42, 44, cv.c("darkwood", 0))
    return cv


def build_02_vampire_coffin(ramps: dict[str, list[Color]]) -> Canvas:
    """2. gm-ogv2-vampire-rose-coffin-open (2x3 = 32x48)."""
    cv = Canvas(2, 3, ramps)
    gothic_shadow(cv, 3, 38, 27, 8)
    gothic_shadow(cv, 4, 24, 25, 16)

    def coffin_bounds(y: int) -> tuple[int, int]:
        # Hexagonal coffin silhouette: head y=5, shoulders y=15, foot y=39
        if y <= 15:
            t = (y - 5) / 10.0
            xl = int(round(8 - t * 5))
            xr = int(round(16 + t * 5))
        else:
            t = (y - 15) / 24.0
            xl = int(round(3 + t * 4))
            xr = int(round(21 - t * 4))
        return xl, xr

    # 1) Coffin Lower Ebony Box Side Walls (3/4 front/side drop of 6px below rim)
    for y in range(11, 45):
        ry = min(39, y)
        xl, xr = coffin_bounds(ry - 5 if y > 39 else min(39, y))
        if y > 39:
            xl, xr = coffin_bounds(39)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 44:
                cv.set_px(x, y, cv.c("darkwood", 0))
            elif y == 43:
                cv.set_px(x, y, cv.c("yellow", 2))  # silver base trim
            else:
                shade = 3 if x < (xl + xr) // 2 else 1
                if (x + y) % 6 == 0:
                    shade = max(1, shade - 1)
                cv.set_px(x, y, cv.c("darkwood", shade))

    # Silver carrying handles on left coffin flank
    for hy in (18, 30):
        cv.vline(3 if hy == 18 else 5, hy, hy + 3, cv.c("yellow", 4))
        cv.set_px(4 if hy == 18 else 6, hy, cv.c("yellow", 5))

    # 2) Coffin 3/4 Rim & Plush Tufted Blood-Crimson Satin Interior (y=5..39)
    for y in range(5, 40):
        xl, xr = coffin_bounds(y)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (5, 39):
                cv.set_px(x, y, cv.c("darkwood", 0))
            elif x in (xl + 1, xr - 1) or y in (6, 38):
                # Lit 3/4 ebony rim bevel with silver corner studs
                col = cv.c("wood", 5 if (x <= xl + 2 or y <= 8) else 3)
                if y in (6, 15, 38) and x in (xl + 1, xr - 1):
                    col = cv.c("yellow", 5)
                cv.set_px(x, y, col)
            else:
                # Diamond-tufted blood-crimson satin interior
                d = ((x - 12) + (y - 7)) % 4 == 0 and ((x - 12) - (y - 7)) % 4 == 0
                fold = ((x + y) % 4 == 0)
                if d:
                    cv.set_px(x, y, cv.c("maple", 0))
                elif fold:
                    cv.set_px(x, y, cv.c("red", 4 if x < 13 else 3))
                else:
                    cv.set_px(x, y, cv.c("red", 2) if x < 14 else cv.c("maple", 2))

    # 3) Plump Ruched Crimson Satin Pillow at Head (x=7..17, y=8..14)
    cv.fill_rect(8, 8, 9, 6, cv.c("red", 3))
    cv.hline(9, 15, 8, cv.c("red", 5))
    cv.hline(8, 16, 9, cv.c("red", 4))
    cv.hline(8, 16, 13, cv.c("maple", 1))
    cv.set_px(10, 11, cv.c("maple", 0))
    cv.set_px(14, 11, cv.c("maple", 0))
    cv.set_px(7, 9, cv.c("yellow", 4))   # silver tassel
    cv.set_px(17, 9, cv.c("yellow", 3))

    # 4) Long-Stemmed Gothic Crimson Rose Lying Inside Coffin (y=17..29)
    cv.line(13, 29, 10, 19, cv.c("foliage", 0), thick=2)
    cv.line(13, 28, 10, 19, cv.c("foliage", 4))
    cv.set_px(12, 24, cv.c("foliage", 5))
    cv.set_px(13, 23, cv.c("foliage", 3))
    cv.set_px(9, 25, cv.c("foliage", 4))
    # Outlined high-contrast rose head at (10, 19) so it pops against crimson satin
    cv.fill_rect(8, 17, 5, 5, cv.c("darkwood", 0))
    cv.fill_rect(9, 18, 3, 3, cv.c("red", 4))
    cv.set_px(9, 18, cv.c("pink", 5))
    cv.set_px(10, 18, cv.c("red", 5))
    cv.set_px(10, 19, cv.c("maple", 0))
    cv.set_px(11, 19, cv.c("pink", 4))
    cv.set_px(8, 21, cv.c("foliage", 4))
    cv.set_px(12, 21, cv.c("foliage", 3))

    # 5) Propped-Open Tilted Hexagonal Ebony Lid on Right (x=18..29, y=7..42)
    for y in range(7, 43):
        if y <= 17:
            t = (y - 7) / 10.0
            lx = int(round(20 - t * 2))
            rx = int(round(25 + t * 4))
        else:
            t = (y - 17) / 25.0
            lx = int(round(18 + t * 2))
            rx = int(round(29 - t * 3))
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y in (7, 42):
                cv.set_px(x, y, cv.c("darkwood", 0))
            elif x == lx + 1:
                # Visible crimson satin underside edge of tilted lid
                cv.set_px(x, y, cv.c("red", 3 if y < 28 else 2))
            elif x == lx + 2:
                # Bright ebony/rosewood 3/4 lid bevel
                cv.set_px(x, y, cv.c("wood", 5))
            else:
                cv.set_px(x, y, cv.c("wood", 3 if x < rx - 2 else 1))

    # Ornate Antique-Silver Bat-Crest Emblem on Lid Exterior (x=22..27, y=15..24)
    cv.vline(24, 15, 23, cv.c("yellow", 5))
    cv.hline(22, 26, 18, cv.c("yellow", 4))
    cv.set_px(21, 17, cv.c("yellow", 5))
    cv.set_px(27, 17, cv.c("yellow", 3))
    cv.set_px(24, 18, cv.c("red", 4))  # ruby center gem
    return cv


def build_03_ancestor_portraits(ramps: dict[str, list[Color]]) -> Canvas:
    """3. gm-ogv2-ancestor-cursed-portrait-pair (3x2 = 48x32, hang)."""
    cv = Canvas(3, 2, ramps)

    def draw_gothic_frame(x0: int, y0: int, w: int, h: int, is_lord: bool) -> None:
        # Subtle wall drop shadow (down-right 1..2px, no floor shadow)
        cv.fill_rect(x0 + 2, y0 + 3, w, h - 1, cv.c("ink", 0))
        # Outer dark steel contour & sculpted antique-silver frame
        for y in range(y0 + 2, y0 + h):
            arch_in = max(0, (y0 + 6) - y)
            xl = x0 + arch_in
            xr = x0 + w - 1 - arch_in
            for x in range(xl, xr + 1):
                on_out = x in (xl, xr) or y == y0 + h - 1 or (y == y0 + 2)
                in_canvas = (x0 + 3 <= x <= x0 + w - 4) and (y0 + 5 <= y <= y0 + h - 4) and (y - (y0 + 5) >= abs(x - (x0 + w // 2)) // 3)
                if on_out:
                    cv.set_px(x, y, cv.c("steel", 0))
                elif not in_canvas:
                    # 3/4 Top-left lit silver frame molding
                    lit = (y <= y0 + 5) or (x <= x0 + 2)
                    orn = (x + y) % 3 == 0
                    idx = (5 if orn else 4) if lit else (3 if orn else 2)
                    cv.set_px(x, y, cv.c("yellow", idx))
                else:
                    # Dark stormy / moonlit portrait canvas background
                    bg = cv.c("navy", 1 if (x + y) % 4 else 2) if is_lord else cv.c("glass", 1 if y > y0 + 11 else 2)
                    cv.set_px(x, y, bg)

        # Top silver bat/crown crest & bottom ruby cabochon
        mid = x0 + w // 2
        cv.hline(mid - 2, mid + 2, y0 + 1, cv.c("yellow", 5))
        cv.set_px(mid, y0, cv.c("red", 4))
        cv.set_px(mid - 3, y0 + 2, cv.c("yellow", 4))
        cv.set_px(mid + 3, y0 + 2, cv.c("yellow", 3))
        cv.set_px(mid, y0 + h - 2, cv.c("red", 3))

        # Portrait Bust Painting inside Canvas
        cx = mid
        if is_lord:
            # Pale moon-crescent in upper right corner
            cv.set_px(x0 + w - 6, y0 + 7, cv.c("white", 6))
            cv.set_px(x0 + w - 5, y0 + 8, cv.c("white", 5))
            # High-collared blood-crimson vampire cloak & shoulders
            cv.fill_poly([(cx - 5, y0 + 15), (cx - 2, y0 + 11), (cx + 2, y0 + 11), (cx + 5, y0 + 15)], cv.c("red", 2))
            cv.fill_rect(cx - 6, y0 + 16, 13, 7, cv.c("maple", 1))
            cv.fill_rect(cx - 4, y0 + 16, 9, 7, cv.c("red", 2))
            # White cravat & ruby brooch
            cv.vline(cx, y0 + 16, y0 + 20, cv.c("white", 5))
            cv.set_px(cx, y0 + 17, cv.c("red", 4))
            # Pale aristocratic head & swept widow's-peak hair
            cv.fill_rect(cx - 2, y0 + 9, 5, 6, cv.c("coolwhite", 4))
            cv.hline(cx - 2, cx + 2, y0 + 8, cv.c("kuro", 0))
            cv.set_px(cx, y0 + 9, cv.c("kuro", 0))  # widow's peak
            cv.vline(cx - 3, y0 + 9, y0 + 12, cv.c("kuro", 1))
            cv.vline(cx + 3, y0 + 9, y0 + 12, cv.c("kuro", 0))
            # Cursed glowing crimson eyes!
            cv.set_px(cx - 1, y0 + 11, cv.c("red", 5))
            cv.set_px(cx + 1, y0 + 11, cv.c("red", 4))
            cv.hline(cx - 1, cx + 1, y0 + 13, cv.c("maple", 2))
        else:
            # Vampire Countess: swept dark hair, silver tiara, crimson gown
            cv.fill_rect(cx - 6, y0 + 17, 13, 6, cv.c("red", 2))
            cv.hline(cx - 4, cx + 4, y0 + 17, cv.c("red", 4))
            cv.fill_rect(cx - 2, y0 + 15, 5, 2, cv.c("coolwhite", 4))
            cv.hline(cx - 2, cx + 2, y0 + 16, cv.c("maple", 1))
            cv.set_px(cx, y0 + 16, cv.c("red", 5))  # ruby choker
            # Flowing rounded dark hair & silver tiara
            cv.fill_rect(cx - 3, y0 + 9, 7, 7, cv.c("kuro", 0))
            cv.vline(cx - 4, y0 + 11, y0 + 16, cv.c("kuro", 1))
            cv.vline(cx + 4, y0 + 11, y0 + 16, cv.c("kuro", 0))
            cv.fill_rect(cx - 2, y0 + 10, 5, 5, cv.c("coolwhite", 5))
            cv.set_px(cx, y0 + 10, cv.c("kuro", 0))
            cv.hline(cx - 2, cx + 2, y0 + 8, cv.c("yellow", 5))
            cv.set_px(cx, y0 + 7, cv.c("red", 4))
            # Glowing cursed crimson eyes
            cv.set_px(cx - 1, y0 + 12, cv.c("red", 5))
            cv.set_px(cx + 1, y0 + 12, cv.c("red", 4))
            cv.set_px(cx, y0 + 14, cv.c("red", 3))

    draw_gothic_frame(3, 2, 19, 26, is_lord=True)
    draw_gothic_frame(26, 2, 19, 26, is_lord=False)

    # Crimson velvet wall swag & silver crest linking the pair (x=21..26, y=12..22)
    cv.line(21, 14, 24, 17, cv.c("red", 3))
    cv.line(26, 14, 23, 17, cv.c("red", 2))
    cv.vline(23, 17, 21, cv.c("yellow", 4))
    cv.set_px(24, 21, cv.c("red", 4))
    return cv


def build_04_silver_candelabra(ramps: dict[str, list[Color]]) -> Canvas:
    """4. gm-ogv2-silver-candelabra-floor-tall (1x3 = 16x48)."""
    cv = Canvas(1, 3, ramps)
    gothic_shadow(cv, 2, 41, 13, 6)

    # 3/4 Tripartite Clawed Antique-Silver Base (x=2..13, y=37..44)
    cv.fill_ellipse(7.5, 41.5, 5.5, 2.5, cv.c("steel", 0))
    cv.fill_ellipse(7.5, 41.0, 4.5, 2.0, cv.c("yellow", 3))
    cv.fill_ellipse(7.0, 40.5, 3.2, 1.4, cv.c("yellow", 5))
    # Clawed gothic feet
    for fx, fy in ((2, 43), (7, 44), (13, 43)):
        cv.set_px(fx, fy, cv.c("yellow", 4))
        cv.set_px(fx, fy + 1, cv.c("steel", 0))

    # Slender Knopped Antique-Silver Central Column (x=6..9, y=14..40)
    for y in range(14, 40):
        knop = y in (20, 27, 34, 38)
        if knop:
            cv.hline(5, 10, y, cv.c("steel", 0))
            cv.hline(6, 9, y, cv.c("yellow", 5))
            cv.set_px(9, y, cv.c("yellow", 2))
        else:
            cv.set_px(6, y, cv.c("steel", 0))
            cv.set_px(7, y, cv.c("yellow", 5 if y % 3 != 0 else 4))
            cv.set_px(8, y, cv.c("yellow", 2))
            cv.set_px(9, y, cv.c("steel", 0))
    # Central blood-ruby cabochon boss at y=27
    cv.set_px(7, 27, cv.c("red", 5))
    cv.set_px(8, 27, cv.c("red", 3))

    # Sweeping Scrolled Gothic Silver Arms for 7 Discrete Branches (x=1..14, y=10..23)
    arm_xs = [1, 3, 5, 7, 9, 11, 13]
    cup_ys = [17, 15, 13, 11, 13, 15, 17]
    for ax, cy in zip(arm_xs, cup_ys):
        join_y = 23 if abs(ax - 7) >= 5 else (20 if abs(ax - 7) >= 3 else 17)
        cv.line(ax, cy + 1, 7 if ax <= 7 else 8, join_y, cv.c("yellow", 4 if ax <= 7 else 2))
        cv.set_px(ax, cy + 2, cv.c("steel", 0))
    for ax, cy in zip(arm_xs, cup_ys):
        # Crisp 1px-separated silver drip cup & slender bone-wax taper
        cv.set_px(ax, cy, cv.c("yellow", 5 if ax <= 7 else 4))
        cv.set_px(ax, cy + 1, cv.c("steel", 1))
        c_top = cy - 4
        for wy in range(c_top, cy):
            cv.set_px(ax, wy, cv.c("cream", 6 if wy == c_top else 4))
        # Dripping blood-crimson wax bead on each candle + wax icicle below outer cups
        cv.set_px(ax, c_top + 1, cv.c("red", 4))
        if ax in (1, 5, 9, 13):
            cv.set_px(ax, c_top + 2, cv.c("red", 2))
            cv.set_px(ax, cy + 2, cv.c("red", 3))
        # Individual discrete warm amber flame tip (1px wide so 7 flames never merge!)
        cv.set_px(ax, c_top - 3, cv.c("orange", 3))
        cv.set_px(ax, c_top - 2, cv.c("orange", 5))
        cv.set_px(ax, c_top - 1, cv.c("white", 6))
        if ax == 7:
            cv.set_px(ax, c_top - 4, cv.c("orange", 3))
    return cv


def build_05_apothecary_cabinet(ramps: dict[str, list[Color]]) -> Canvas:
    """5. gm-ogv2-apothecary-poison-cabinet (3x2 = 48x32)."""
    cv = Canvas(3, 2, ramps)
    gothic_shadow(cv, 3, 26, 43, 5)

    # 1) Upper 3/4 Ebony Gothic Cabinet Hutch (x=4..43, y=2..20)
    cv.box34(4, 3, 40, 4, 15, "darkwood", grain="wood", seed=51)
    # Twin pointed gothic pediment finials & silver crest
    for gx in (14, 33):
        cv.line(gx - 6, 3, gx, 0, cv.c("darkwood", 0))
        cv.line(gx + 6, 3, gx, 0, cv.c("darkwood", 0))
        cv.hline(gx - 4, gx + 4, 2, cv.c("wood", 4))
        cv.set_px(gx, 0, cv.c("yellow", 5))
    cv.set_px(23, 1, cv.c("yellow", 4))
    cv.set_px(24, 1, cv.c("yellow", 3))

    # Two Recessed Pointed-Arch Display Bays (Left x=6..22, Right x=25..41, y=7..19)
    for bx0 in (6, 25):
        cv.fill_rect(bx0, 7, 17, 13, cv.c("kuro", 0))
        cv.fill_rect(bx0 + 1, 8, 15, 11, cv.c("ink", 1))
        # Mid shelf inside bay at y=13
        cv.hline(bx0, bx0 + 16, 13, cv.c("wood", 4))
        cv.hline(bx0, bx0 + 16, 14, cv.c("darkwood", 0))

    # Top-left shelf: Crimson & Teal Glass Poison Vials with Silver Skull Stoppers!
    vials_top = [
        (8, "red", True),
        (13, "teal", True),
        (18, "blue", False),
        (27, "teal", True),
        (32, "red", True),
        (37, "glass", False),
    ]
    for vx, vramp, skull_cap in vials_top:
        # Flask body (y=10..12)
        cv.fill_rect(vx - 1, 10, 3, 3, cv.c(vramp, 3))
        cv.set_px(vx - 1, 10, cv.c("white", 6))
        cv.set_px(vx + 1, 12, cv.c(vramp, 1))
        if skull_cap:
            # Tiny gleaming silver skull stopper (y=8..9)
            cv.hline(vx - 1, vx + 1, 8, cv.c("yellow", 5))
            cv.set_px(vx - 1, 9, cv.c("kuro", 0))
            cv.set_px(vx, 9, cv.c("white", 5))
            cv.set_px(vx + 1, 9, cv.c("kuro", 0))
        else:
            cv.set_px(vx, 9, cv.c("yellow", 4))

    # Mid-left shelf: Bell-jar poison decanter + glowing amber & ruby vials (y=15..18)
    cv.fill_rect(8, 15, 4, 4, cv.c("red", 3))
    cv.set_px(9, 16, cv.c("red", 5))
    cv.hline(9, 10, 14, cv.c("yellow", 5))
    cv.fill_rect(14, 16, 3, 3, cv.c("orange", 4))
    cv.set_px(15, 15, cv.c("white", 6))
    cv.fill_rect(18, 15, 3, 4, cv.c("teal", 4))
    cv.set_px(19, 14, cv.c("yellow", 5))

    # Mid-right shelf: Leather Poison Grimoire Tomes + Silver Mortar & Vial (y=15..18)
    tomes = [(27, 2, "brick"), (29, 2, "cha"), (31, 2, "maple"), (33, 2, "navy")]
    for tx, tw, tramp in tomes:
        cv.fill_rect(tx, 15, tw, 4, cv.c(tramp, 3))
        cv.hline(tx, tx + tw - 1, 16, cv.c("yellow", 4))
    # Tiny silver mortar & pestle at x=37..40
    cv.fill_rect(37, 16, 4, 3, cv.c("yellow", 4))
    cv.set_px(40, 15, cv.c("yellow", 5))

    # 2) Projecting 3/4 Lower Apothecary Drawer Chest (x=3..44, y=19..29)
    cv.box34(3, 19, 42, 3, 8, "wood", grain="wood", seed=63)
    # 6 Apothecary Drawers (3 columns x 2 rows) with silver label plates & pulls
    for col_i, dx0 in enumerate((5, 18, 31)):
        for row_i, dy0 in enumerate((22, 25)):
            cv.fill_rect(dx0, dy0, 11, 3, cv.c("darkwood", 2 if col_i < 2 else 1))
            cv.hline(dx0, dx0 + 10, dy0, cv.c("wood", 4))
            # Silver pull & tiny color-coded gem dot
            cv.hline(dx0 + 4, dx0 + 6, dy0 + 1, cv.c("yellow", 5))
            cv.set_px(dx0 + 5, dy0 + 2, cv.c("red" if (col_i + row_i) % 2 == 0 else "teal", 3))
    return cv


def build_06_spinning_wheel(ramps: dict[str, list[Color]]) -> Canvas:
    """6. gm-ogv2-spiderweb-spinning-wheel (2x2 = 32x32)."""
    cv = Canvas(2, 2, ramps)
    gothic_shadow(cv, 4, 25, 25, 6)

    # 1) Delicate Silver Moonlit Cobwebs (drawn behind & between frame members)
    # Under-bench web
    cv.line(8, 22, 16, 27, cv.c("coolwhite", 2))
    cv.line(18, 21, 10, 27, cv.c("coolwhite", 2))
    cv.line(11, 24, 15, 23, cv.c("coolwhite", 4))
    # Distaff-to-wheel upper cobweb fan
    cv.line(8, 7, 19, 6, cv.c("coolwhite", 4))
    cv.line(8, 10, 16, 9, cv.c("coolwhite", 3))
    cv.line(11, 7, 13, 13, cv.c("coolwhite", 3))
    cv.set_px(13, 8, cv.c("white", 6))

    # 2) Three Splayed Turned Ebony Legs & Foot Treadle (y=20..29)
    cv.line(7, 21, 5, 28, cv.c("darkwood", 0), thick=2)
    cv.line(7, 21, 5, 27, cv.c("wood", 4))
    cv.line(22, 19, 25, 28, cv.c("darkwood", 0), thick=2)
    cv.line(22, 19, 25, 27, cv.c("wood", 3))
    cv.vline(14, 21, 27, cv.c("darkwood", 1))
    # Foot treadle paddle
    cv.line(9, 27, 19, 26, cv.c("wood", 3))
    cv.line(9, 28, 19, 27, cv.c("darkwood", 0))
    cv.vline(19, 16, 26, cv.c("steel", 3))  # pitman drive rod

    # 3) Slanted 3/4 Ebony Table Stock (x=4..25, y=17..22)
    stock_pts = [(4, 19), (23, 16), (25, 19), (6, 22)]
    cv.fill_poly(stock_pts, cv.c("wood", 4))
    cv.line(4, 19, 23, 16, cv.c("wood", 6))
    cv.line(6, 22, 25, 19, cv.c("darkwood", 1))
    cv.line(6, 23, 25, 20, cv.c("darkwood", 0))

    # 4) Large Spoked Ebony Drive Wheel on Right (cx=21, cy=12, rx=7.5, ry=7.5)
    cx, cy = 21, 12
    # 8 Spokes + silver cobweb arcs between spokes
    for i in range(8):
        ang = i * math.pi / 4.0
        sx = int(round(cx + 7 * math.cos(ang)))
        sy = int(round(cy + 7 * math.sin(ang)))
        cv.line(cx, cy, sx, sy, cv.c("wood", 3 if i < 4 else 2))
    # Cobweb rings inside wheel spokes
    cv.stroke_ellipse(cx, cy, 4.2, 4.2, cv.c("coolwhite", 3))
    cv.set_px(cx - 3, cy - 2, cv.c("white", 6))
    cv.set_px(cx + 2, cy + 3, cv.c("coolwhite", 5))
    # 3/4 Double-beveled wheel rim
    cv.stroke_ellipse(cx + 1, cy, 7.5, 7.5, cv.c("darkwood", 0))
    cv.stroke_ellipse(cx, cy, 7.5, 7.5, cv.c("wood", 5))
    cv.stroke_ellipse(cx, cy, 6.5, 6.5, cv.c("darkwood", 1))
    # Antique-silver axle hub
    cv.fill_rect(cx - 1, cy - 1, 3, 3, cv.c("yellow", 5))
    cv.set_px(cx + 1, cy + 1, cv.c("steel", 1))

    # 5) Left Distaff Post, Flyer & Blood-Crimson Thread Spool (x=5..12, y=5..19)
    cv.vline(6, 5, 19, cv.c("darkwood", 0))
    cv.vline(7, 6, 19, cv.c("wood", 4))
    cv.set_px(6, 4, cv.c("yellow", 5))
    # Crimson silk roving & bobbin spool (x=7..12, y=12..16)
    cv.fill_rect(8, 13, 4, 3, cv.c("red", 3))
    cv.hline(8, 11, 13, cv.c("red", 5))
    cv.hline(8, 11, 15, cv.c("maple", 1))
    cv.vline(7, 12, 16, cv.c("yellow", 4))
    cv.vline(12, 12, 16, cv.c("yellow", 3))
    # Taut crimson drive/thread band from spool to wheel
    cv.line(12, 13, 20, 6, cv.c("red", 4))
    cv.line(12, 15, 20, 18, cv.c("red", 2))
    # Dangling silver spider on thread below stock
    cv.vline(27, 18, 22, cv.c("coolwhite", 4))
    cv.set_px(27, 23, cv.c("kuro", 0))
    cv.set_px(27, 22, cv.c("red", 4))
    return cv


def build_07_vanity_mirror(ramps: dict[str, list[Color]]) -> Canvas:
    """7. gm-ogv2-silver-vanity-cracked-mirror (2x3 = 32x48)."""
    cv = Canvas(2, 3, ramps)
    gothic_shadow(cv, 3, 40, 27, 6)

    # 1) Tall Sculpted Antique-Silver Oval Mirror (cx=15.5, cy=15, rx=9.5, ry=11.5)
    mcx, mcy = 15.5, 15.0
    # Mirror upright ebony/silver stanchions (x=6..7 and x=24..25, y=15..27)
    for sx in (6, 24):
        cv.vline(sx, 14, 27, cv.c("darkwood", 0))
        cv.vline(sx + 1, 14, 27, cv.c("yellow", 4 if sx == 6 else 2))

    for y in range(3, 27):
        for x in range(5, 27):
            d = math.hypot((x - mcx) / 9.2, (y - mcy) / 11.2)
            if d > 1.03:
                continue
            if d > 0.90:
                cv.set_px(x, y, cv.c("steel", 0))
            elif d > 0.72:
                # Ornate tarnished-silver frame with top-left moonlight
                lit = (x < 16 and y < 16)
                bead = (x + y) % 3 == 0
                cv.set_px(x, y, cv.c("yellow", (5 if bead else 4) if lit else (3 if bead else 2)))
            else:
                # Cold moonlit glass reflection
                sheen = (x - 9) + (y - 6)
                if sheen in (5, 6, 12):
                    cv.set_px(x, y, cv.c("glass", 6))
                elif sheen in (7, 13):
                    cv.set_px(x, y, cv.c("glass", 5))
                elif y < 14:
                    cv.set_px(x, y, cv.c("glass", 3))
                else:
                    cv.set_px(x, y, cv.c("glass", 2))

    # Jagged Cursed Crack Across Mirror Glass (with bright moonlight edge glint!)
    cv.line(12, 8, 16, 15, cv.c("kuro", 0))
    cv.line(16, 15, 20, 21, cv.c("kuro", 0))
    cv.line(16, 15, 11, 19, cv.c("kuro", 0))
    cv.line(16, 15, 20, 12, cv.c("kuro", 0))
    cv.set_px(13, 9, cv.c("white", 6))
    cv.set_px(17, 15, cv.c("white", 6))
    cv.set_px(19, 20, cv.c("white", 6))

    # Silver Bat-and-Ruby Crown Crest at Mirror Peak (y=1..4)
    cv.hline(12, 19, 3, cv.c("yellow", 5))
    cv.set_px(11, 2, cv.c("yellow", 4))
    cv.set_px(20, 2, cv.c("yellow", 3))
    cv.set_px(15, 1, cv.c("yellow", 5))
    cv.set_px(16, 1, cv.c("yellow", 4))
    cv.set_px(15, 3, cv.c("red", 4))
    cv.set_px(16, 3, cv.c("red", 3))

    # 2) 3/4 Ebony Dressing Table with Kneehole & Cabriole Legs (x=3..28, y=26..44)
    cv.box34(3, 26, 26, 5, 4, "wood", grain="wood", seed=77)
    # Left & Right Side Drawer Pedestals (x=4..11 and x=20..27, y=31..36)
    for px0 in (4, 20):
        cv.fill_rect(px0, 31, 8, 6, cv.c("darkwood", 1))
        cv.fill_rect(px0 + 1, 32, 6, 4, cv.c("wood", 2))
        cv.hline(px0 + 3, px0 + 4, 33, cv.c("yellow", 5))
        cv.hline(px0, px0 + 7, 36, cv.c("darkwood", 0))
    # Curved center kneehole arch (x=12..19, y=31..34)
    cv.hline(12, 19, 31, cv.c("darkwood", 2))
    cv.set_px(12, 32, cv.c("darkwood", 0))
    cv.set_px(19, 32, cv.c("darkwood", 0))
    cv.set_px(15, 31, cv.c("yellow", 4))

    # Four Slender Ebony Cabriole Legs (y=36..44)
    for lx, lit in ((4, True), (10, False), (20, False), (26, True)):
        end_y = 44 if lx in (4, 26) else 41
        cv.vline(lx, 36, end_y, cv.c("darkwood", 0))
        cv.vline(lx + 1, 36, end_y, cv.c("wood", 4 if lit else 2))
        cv.set_px(lx + 1, end_y, cv.c("yellow", 3))

    # 3) Tabletop Props: Ruby Perfume Atomizer (left) + Silver Jewelry Box & Candle (right)
    # Faceted ruby atomizer (x=6..9, y=23..28)
    cv.fill_rect(6, 25, 4, 4, cv.c("red", 3))
    cv.set_px(6, 25, cv.c("red", 5))
    cv.set_px(9, 28, cv.c("maple", 0))
    cv.hline(7, 8, 24, cv.c("yellow", 5))
    cv.set_px(10, 25, cv.c("red", 4))  # squeeze bulb
    # Velvet-lined silver jewelry casket (x=19..24, y=24..28)
    cv.fill_rect(19, 25, 6, 4, cv.c("yellow", 3))
    cv.hline(19, 24, 25, cv.c("yellow", 5))
    cv.hline(20, 23, 26, cv.c("red", 4))
    cv.hline(19, 24, 28, cv.c("steel", 0))
    # Lit silver taper candle (x=26, y=20..26)
    cv.vline(26, 22, 26, cv.c("cream", 5))
    cv.set_px(26, 27, cv.c("yellow", 4))
    draw_candle_flame(cv, 26, 19)
    return cv


def build_08_crypt_ossuary(ramps: dict[str, list[Color]]) -> Canvas:
    """8. gm-ogv2-crypt-ossuary-skull-niche (3x2 = 48x32)."""
    cv = Canvas(3, 2, ramps)
    gothic_shadow(cv, 2, 26, 44, 5)

    # 1) Heavy 3/4 Ashlar-Stone Catacomb Wall Block (x=2..45, y=2..29)
    cv.box34(2, 2, 44, 5, 23, "stone", grain="stone", seed=88)

    # Carved Latin-free Gothic Stone Rosettes along frieze (y=7..9)
    for rx in (11, 24, 37):
        cv.set_px(rx, 8, cv.c("yellow", 5))
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.set_px(rx + dx, 8 + dy, cv.c("stone", 5))

    # 2) Three Pointed-Arch Recessed Ossuary Niches (x=6..15, 19..28, 32..41, y=10..24)
    for bi, nx0 in enumerate((6, 19, 32)):
        for y in range(10, 25):
            arch_in = max(0, 12 - y)
            xl = nx0 + arch_in
            xr = nx0 + 9 - arch_in
            for x in range(xl, xr + 1):
                if x == xl or y == 10:
                    cv.set_px(x, y, cv.c("stone", 0))
                elif x == xr:
                    cv.set_px(x, y, cv.c("stone", 4))  # moonlight catching inner right reveal
                else:
                    cv.set_px(x, y, cv.c("ink", 0 if y < 18 else 1))

        # Internal stone bone-shelf at y=17
        cv.hline(nx0 + 1, nx0 + 8, 17, cv.c("stone", 3))
        cv.hline(nx0 + 1, nx0 + 8, 18, cv.c("stone", 0))

        # Stacked pale bone skulls (upper tier y=14..16, lower tier y=21..23)
        draw_mini_skull(cv, nx0 + 3, 15)
        draw_mini_skull(cv, nx0 + 6, 15)
        draw_mini_skull(cv, nx0 + 2, 22)
        draw_mini_skull(cv, nx0 + 5, 22)
        draw_mini_skull(cv, nx0 + 7, 22)
        # Stacked long femur cross-bones at y=19..20
        cv.hline(nx0 + 2, nx0 + 7, 19, cv.c("cream", 4))
        cv.hline(nx0 + 3, nx0 + 6, 20, cv.c("white", 3))

    # 3) Projecting 3/4 Lower Stone Ledge & Flickering Crypt Candles (x=2..45, y=25..29)
    cv.box34(2, 25, 44, 2, 3, "pavement", grain="stone", seed=91)
    for cx, is_red in ((16, True), (29, False), (42, True)):
        cv.vline(cx, 22, 24, cv.c("red" if is_red else "cream", 4))
        cv.set_px(cx + 1, 23, cv.c("red", 2))
        draw_candle_flame(cv, cx, 19)
    return cv


def build_09_chess_raven_table(ramps: dict[str, list[Color]]) -> Canvas:
    """9. gm-ogv2-gothic-chess-raven-table (2x2 = 32x32)."""
    cv = Canvas(2, 2, ramps)
    gothic_shadow(cv, 5, 24, 23, 7)

    # 1) Central Turned Ebony Pedestal & 4 Clawed Gothic Feet (y=19..29)
    cv.fill_rect(14, 19, 4, 7, cv.c("darkwood", 1))
    cv.vline(14, 19, 25, cv.c("wood", 4))
    cv.hline(13, 18, 22, cv.c("yellow", 3))  # silver collar ring
    # 4 splayed clawed feet
    cv.line(14, 25, 8, 28, cv.c("darkwood", 0), thick=2)
    cv.line(14, 25, 9, 27, cv.c("wood", 4))
    cv.line(17, 25, 23, 28, cv.c("darkwood", 0), thick=2)
    cv.line(17, 25, 22, 27, cv.c("wood", 2))
    cv.line(14, 24, 10, 23, cv.c("darkwood", 1))
    cv.line(17, 24, 21, 23, cv.c("darkwood", 0))
    cv.set_px(8, 28, cv.c("yellow", 4))
    cv.set_px(23, 28, cv.c("yellow", 3))

    # 2) Octagonal 3/4 Darkwood Parlor Tabletop (x=3..28, y=7..20)
    def oct_Span(y: int) -> tuple[int, int]:
        if y <= 10:
            d = 10 - y
            return 3 + d * 2, 28 - d * 2
        if y >= 15:
            d = y - 15
            return 3 + d * 2, 28 - d * 2
        return 3, 28

    # Apron drop (3px thick 3/4 front bevel under top plane)
    for y in range(10, 21):
        ry = max(7, min(18, y - 2))
        xl, xr = oct_Span(ry)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 20:
                cv.set_px(x, y, cv.c("darkwood", 0))
            else:
                cv.set_px(x, y, cv.c("darkwood", 2 if x < 16 else 1))

    # Lit 3/4 Octagonal Top Plane (y=7..18)
    for y in range(7, 19):
        xl, xr = oct_Span(y)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (7, 18):
                cv.set_px(x, y, cv.c("darkwood", 0))
            elif y == 17 or x == xl + 1:
                cv.set_px(x, y, cv.c("wood", 5 if x < 20 else 4))
            else:
                cv.set_px(x, y, cv.c("wood", 3 if (x + y) % 5 != 0 else 4))

    # 3) Inlaid Silver-and-Obsidian 3/4 Chessboard (x=9..20, y=9..16)
    cv.fill_rect(8, 9, 14, 8, cv.c("yellow", 2))
    for cy in range(9, 16):
        for cx in range(9, 21):
            sq = ((cx - 9) // 2 + (cy - 9) // 2) % 2
            cv.set_px(cx, cy, cv.c("yellow", 5) if sq == 0 else cv.c("kuro", 0))

    # Standing Miniature Silver & Blood-Obsidian Chess Pieces!
    for px, py, is_silver in ((10, 9, True), (13, 10, True), (17, 10, False), (12, 14, True), (16, 14, False), (19, 13, False)):
        cv.vline(px, py - 2, py, cv.c("white", 6) if is_silver else cv.c("red", 3))
        cv.set_px(px, py, cv.c("yellow", 3) if is_silver else cv.c("maple", 0))

    # 4) Silver-Stemmed Goblet of Blood-Crimson Wine on Left (x=6..8, y=9..14)
    cv.hline(6, 8, 10, cv.c("yellow", 5))
    cv.hline(6, 8, 11, cv.c("red", 4))
    cv.set_px(7, 12, cv.c("red", 2))
    cv.vline(7, 13, 14, cv.c("yellow", 4))
    cv.hline(6, 8, 14, cv.c("yellow", 3))

    # 5) Perched Glossy Dark Raven on Right Rim (x=23, y=7, looking left over chessboard!)
    draw_perched_raven(cv, 24, 7, facing=-1)
    return cv


def build_10_crimson_throne_pair(ramps: dict[str, list[Color]]) -> Canvas:
    """10. gm-ogv2-crimson-brocade-throne-pair (3x2 = 48x32)."""
    cv = Canvas(3, 2, ramps)
    gothic_shadow(cv, 2, 26, 44, 5)

    # 1) Silver-Trimmed 3/4 Stone & Crimson-Carpeted Dais Step (x=2..45, y=22..29)
    cv.box34(2, 22, 44, 4, 4, "pavement", grain="stone", seed=101)
    # Silver dais nosing strip + rich blood-crimson carpet runner across dais
    cv.hline(3, 44, 25, cv.c("yellow", 4))
    cv.fill_rect(6, 22, 36, 4, cv.c("maple", 2))
    cv.hline(6, 41, 25, cv.c("red", 4))
    cv.fill_rect(6, 26, 36, 3, cv.c("maple", 1))
    cv.vline(6, 22, 28, cv.c("yellow", 4))
    cv.vline(41, 22, 28, cv.c("yellow", 3))

    def draw_throne(x0: int, y_top: int, w: int) -> None:
        mid = x0 + w // 2
        # Bat-wing & pointed gothic spire backrest crest
        for dx in range(w // 2 + 1):
            wy = y_top + 2 + (dx % 2)
            cv.vline(mid - dx, wy, 20, cv.c("darkwood", 0))
            cv.vline(mid + dx, wy, 20, cv.c("darkwood", 0))
        # Outer ebony stiles & silver finials
        cv.vline(x0 + 1, y_top + 2, 25, cv.c("wood", 4))
        cv.vline(x0 + w - 2, y_top + 2, 25, cv.c("wood", 2))
        cv.set_px(x0 + 1, y_top + 1, cv.c("yellow", 5))
        cv.set_px(x0 + w - 2, y_top + 1, cv.c("yellow", 4))
        cv.vline(mid, y_top, y_top + 3, cv.c("yellow", 5))
        cv.set_px(mid, y_top + 2, cv.c("red", 4))
        # Bat-wing carved top rails
        cv.line(x0 + 2, y_top + 3, mid - 1, y_top + 1, cv.c("wood", 5))
        cv.line(mid + 1, y_top + 1, x0 + w - 3, y_top + 3, cv.c("wood", 3))

        # Tufted Blood-Crimson Brocade Backrest (y=y_top+4 .. 17)
        for y in range(y_top + 4, 18):
            for x in range(x0 + 2, x0 + w - 2):
                tuft = ((x - x0) + y) % 4 == 0 and ((x - x0) - y) % 4 == 0
                if tuft:
                    cv.set_px(x, y, cv.c("maple", 0))
                else:
                    cv.set_px(x, y, cv.c("red", 4 if (x < mid and y < 12) else (3 if x < mid + 2 else 2)))

        # 3/4 Cushioned Crimson Seat Plane (y=17..20)
        cv.fill_rect(x0 + 2, 17, w - 4, 4, cv.c("red", 3))
        cv.hline(x0 + 2, x0 + w - 3, 17, cv.c("red", 5))
        cv.hline(x0 + 2, x0 + w - 3, 20, cv.c("maple", 0))

        # Scrolled Ebony Armrests with Silver Claw Knuckles & Front Legs (y=15..25)
        for ax, lit in ((x0, True), (x0 + w - 2, False)):
            cv.fill_rect(ax, 15, 2, 11, cv.c("darkwood", 0))
            cv.vline(ax, 15, 24, cv.c("wood", 4 if lit else 2))
            cv.set_px(ax, 15, cv.c("yellow", 5 if lit else 3))
            cv.set_px(ax, 25, cv.c("yellow", 4 if lit else 2))
        # Carved front apron with silver stud
        cv.fill_rect(x0 + 2, 21, w - 4, 2, cv.c("darkwood", 2))
        cv.set_px(mid, 21, cv.c("yellow", 5))

    # Left Lord's Throne (slightly taller: y_top=1, w=17) & Right Lady's Throne (y_top=3, w=16)
    draw_throne(6, 1, 17)
    draw_throne(25, 3, 17)
    return cv


# ===========================================================================
# OUTDOOR SPRITES (11..20)
# ===========================================================================

def build_11_weeping_angel(ramps: dict[str, list[Color]]) -> Canvas:
    """11. gm-ogv2-weeping-angel-grave-monument (2x3 = 32x48)."""
    cv = Canvas(2, 3, ramps)
    gothic_shadow(cv, 4, 40, 25, 7)

    # 1) Stepped Mossy Bone-Ashlar Plinth (x=5..26, y=29..45)
    cv.box34(5, 38, 22, 3, 4, "stone", grain="stone", seed=111)
    cv.box34(7, 29, 18, 3, 7, "white", grain="stone", seed=113)
    # Graveyard moss patches creeping up plinth
    for mx, my, mw in ((6, 40, 4), (20, 39, 5), (8, 35, 4), (19, 31, 4)):
        cv.hline(mx, mx + mw - 1, my, cv.c("moss", 3))
        cv.hline(mx + 1, mx + mw - 1, my + 1, cv.c("midori", 2))

    # 2) Sculpted Stone Funerary Urn on Plinth Right-Center (x=15..22, y=19..29)
    cv.cylinder34(18, 20, 3, 2, 9, "stone", rim_ramp="white", seed=115)
    cv.hline(16, 20, 19, cv.c("white", 5))

    # 3) Sweeping Feathered Pale-Marble Angel Wings (Left x=3..13, Right x=18..28, y=4..25)
    left_wing = [(12, 14), (7, 4), (3, 8), (4, 17), (7, 24), (12, 21)]
    right_wing = [(18, 14), (24, 5), (28, 9), (27, 18), (23, 24), (18, 21)]
    cv.fill_poly(left_wing, cv.c("white", 5))
    cv.fill_poly(right_wing, cv.c("white", 3))
    # Wing contour & layered primary feather notches
    cv.line(12, 14, 7, 4, cv.c("stone", 1))
    cv.line(7, 4, 3, 8, cv.c("white", 6))
    cv.line(3, 8, 4, 17, cv.c("stone", 1))
    cv.line(4, 17, 7, 24, cv.c("stone", 0))
    cv.line(18, 14, 24, 5, cv.c("stone", 1))
    cv.line(24, 5, 28, 9, cv.c("white", 4))
    cv.line(28, 9, 27, 18, cv.c("stone", 0))
    for fy in range(9, 22, 3):
        cv.line(5, fy, 11, fy + 2, cv.c("white", 2))
        cv.line(26, fy, 20, fy + 2, cv.c("stone", 2))

    # 4) Weeping Angel Draped Robes, Bowed Head & Folded Arms Over Urn (x=9..19, y=10..30)
    # Flowing marble gown cascading down plinth
    cv.fill_poly([(10, 17), (16, 17), (18, 30), (9, 30)], cv.c("white", 4))
    cv.line(11, 19, 10, 29, cv.c("white", 6))
    cv.line(13, 19, 13, 30, cv.c("stone", 2))
    cv.line(15, 19, 16, 29, cv.c("white", 2))
    cv.hline(9, 17, 30, cv.c("stone", 1))
    # Bowed head & sculpted hair + arms burying face on urn top
    cv.fill_rect(12, 11, 5, 5, cv.c("white", 3))
    cv.hline(12, 16, 11, cv.c("white", 6))
    cv.line(12, 15, 19, 18, cv.c("white", 5), thick=2)  # draped weeping arm
    cv.set_px(15, 15, cv.c("stone", 1))

    # 5) Tribute of Blood-Crimson Roses at Base of Plinth (y=41..45)
    draw_crimson_rose(cv, 9, 43, big=True)
    draw_crimson_rose(cv, 14, 44, big=False)
    draw_crimson_rose(cv, 22, 43, big=False)
    return cv


def build_12_hearse_carriage(ramps: dict[str, list[Color]]) -> Canvas:
    """12. gm-ogv2-black-hearse-carriage (4x3 = 64x48)."""
    cv = Canvas(4, 3, ramps)
    gothic_shadow(cv, 4, 38, 56, 8)

    # 1) Far-Side Wheel Hints Peeking Behind Chassis
    cv.stroke_ellipse(16, 35, 5.5, 5.5, cv.c("kuro", 0))
    cv.stroke_ellipse(49, 34, 6.5, 6.5, cv.c("kuro", 0))

    # 2) Ornate 3/4 Ebony & Wrought-Iron Hearse Cabin (x=17..56, y=6..33)
    # Gently domed 3/4 roof plane (x=17..56, y=7..13)
    cv.box34(17, 7, 40, 5, 21, "darkwood", grain="wood", seed=121)
    cv.fill_rect(18, 8, 38, 3, cv.c("kuro", 3))
    cv.hline(19, 54, 8, cv.c("kuro", 5))
    # Silver gothic roof railing & 4 funerary urn finials (y=3..7)
    cv.hline(18, 55, 6, cv.c("yellow", 3))
    for fx in range(20, 55, 4):
        cv.set_px(fx, 5, cv.c("yellow", 4))
    for ux in (18, 30, 43, 55):
        cv.vline(ux, 3, 6, cv.c("yellow", 5))
        cv.set_px(ux + 1, 4, cv.c("yellow", 2))

    # Crimson chassis pinstripe molding at y=28..32
    cv.hline(18, 55, 29, cv.c("red", 3))
    cv.hline(18, 55, 32, cv.c("yellow", 2))

    # 3) Three Arched Glass Side Windows with Crimson Drapes & Coffin Silhouette Inside!
    for wx0 in (20, 32, 44):
        cv.fill_rect(wx0, 14, 10, 13, cv.c("kuro", 0))
        cv.fill_rect(wx0 + 1, 15, 8, 11, cv.c("glass", 2))
        # Glass diagonal moon glint
        cv.line(wx0 + 2, 16, wx0 + 5, 19, cv.c("glass", 5))
        # Coffin silhouette & crimson trim visible across lower window span (y=22..25)
        cv.fill_rect(wx0 + 1, 22, 8, 4, cv.c("darkwood", 2))
        cv.hline(wx0 + 1, wx0 + 8, 22, cv.c("red", 3))
        cv.set_px(wx0 + 4, 23, cv.c("yellow", 4))
        # Looped blood-crimson velvet curtains at top corners of window!
        cv.fill_poly([(wx0 + 1, 15), (wx0 + 5, 15), (wx0 + 1, 21)], cv.c("red", 3))
        cv.fill_poly([(wx0 + 8, 15), (wx0 + 5, 15), (wx0 + 8, 21)], cv.c("maple", 2))
        cv.set_px(wx0 + 2, 16, cv.c("red", 5))

    # 4) Left Front Coachman's Box Seat, Dashboard & Hitch Shafts (x=2..17, y=16..34)
    cv.box34(7, 19, 10, 4, 9, "darkwood", grain="wood", seed=125)
    # Tufted crimson driver cushion
    cv.fill_rect(8, 17, 8, 3, cv.c("red", 3))
    cv.hline(8, 15, 17, cv.c("red", 5))
    # Curved iron dashboard & footboard + hitch pole
    cv.line(7, 25, 3, 22, cv.c("kuro", 1), thick=2)
    cv.line(3, 22, 4, 18, cv.c("yellow", 4))
    cv.line(2, 33, 18, 32, cv.c("kuro", 2))
    # Curved leaf-spring undercarriage connecting front & rear axles
    cv.line(12, 33, 24, 30, cv.c("steel", 3))
    cv.line(38, 30, 50, 33, cv.c("steel", 2))

    # 5) Twin Glowing Silver Coach Lanterns (Front x=15..18, Rear x=55..58)
    for lx, ly in ((15, 14), (55, 15)):
        cv.fill_rect(lx, ly, 4, 6, cv.c("steel", 0))
        cv.hline(lx, lx + 3, ly, cv.c("yellow", 5))
        cv.fill_rect(lx + 1, ly + 1, 2, 4, cv.c("orange", 4))
        cv.set_px(lx + 1, ly + 2, cv.c("white", 6))
        cv.set_px(lx + 1, ly - 1, cv.c("yellow", 4))

    # 6) Spoked Wrought-Iron & Crimson-Rimmed Wheels (Front cx=13, cy=37, r=6; Rear cx=46, cy=36, r=7)
    for wcx, wcy, wr in ((13, 37, 6), (46, 36, 7)):
        # Dark undercarriage shadow behind upper wheel quadrant so zero sky-white leaks
        cv.fill_ellipse(float(wcx), float(wcy), wr - 0.5, wr - 0.5, cv.c("asphalt", 0))
        for i in range(8):
            ang = i * math.pi / 4.0
            sx = int(round(wcx + wr * math.cos(ang)))
            sy = int(round(wcy + wr * math.sin(ang)))
            cv.line(wcx, wcy, sx, sy, cv.c("wood", 4 if i < 4 else 3))
        cv.stroke_ellipse(wcx + 1, wcy, wr + 0.4, wr + 0.4, cv.c("kuro", 0))
        cv.stroke_ellipse(wcx, wcy, wr + 0.4, wr + 0.4, cv.c("steel", 4))
        cv.stroke_ellipse(wcx, wcy, wr - 0.6, wr - 0.6, cv.c("red", 2))
        cv.fill_rect(wcx - 1, wcy - 1, 3, 3, cv.c("yellow", 5))
    return cv


def build_13_cemetery_arch(ramps: dict[str, list[Color]]) -> Canvas:
    """13. gm-ogv2-wrought-iron-cemetery-arch (4x3 = 64x48, mode=arch)."""
    cv = Canvas(4, 3, ramps)
    # Pier-only contact shadows so central walkway (x=18..45, y=20..47) stays open!
    gothic_shadow(cv, 2, 41, 15, 6)
    gothic_shadow(cv, 47, 41, 15, 6)

    # 1) Twin 3/4 Weathered Ashlar-Stone Gate Piers (Left x=3..15, Right x=48..60, y=13..45)
    for px0 in (3, 48):
        cv.box34(px0, 14, 13, 4, 27, "stone", grain="stone", seed=px0 + 7)
        cv.box34(px0 - 1, 40, 15, 2, 4, "pavement", grain="stone", seed=px0 + 19)
        # Mossy weathering near base
        cv.hline(px0 + 1, px0 + 6, 39, cv.c("moss", 2))
        cv.hline(px0 + 2, px0 + 8, 43, cv.c("moss", 3))
        # Crouching Stone Gargoyle Finial atop each Pier (y=5..14)
        gx = px0 + 6
        facing = 1 if px0 < 30 else -1
        # Folded stone wing
        cv.fill_poly([(gx - facing * 5, 6), (gx - facing * 1, 8), (gx - facing * 4, 14)], cv.c("stone", 4))
        cv.line(gx - facing * 5, 6, gx - facing * 4, 14, cv.c("stone", 0))
        # Gargoyle body & horned head
        cv.fill_rect(gx - 2, 8, 5, 6, cv.c("stone", 3))
        cv.fill_rect(gx + facing, 7, 3, 4, cv.c("stone", 5))
        cv.set_px(gx, 6, cv.c("stone", 6))  # horn
        cv.set_px(gx + facing * 2, 8, cv.c("red", 4))  # glowing red eye!

    # 2) Spanning Spiked Wrought-Iron Cemetery Archway (x=14..49, y=2..21)
    for x in range(14, 50):
        u = (x - 31.5) / 18.0
        arch_low = int(round(13 + 6 * (u * u)))
        arch_high = int(round(6 + 6 * (u * u)))
        # Lower & upper forged iron arch ribs
        cv.set_px(x, arch_low, cv.c("kuro", 0))
        cv.set_px(x, arch_low - 1, cv.c("steel", 4))
        cv.set_px(x, arch_high, cv.c("steel", 5))
        cv.set_px(x, arch_high - 1, cv.c("kuro", 0))
        # Vertical wrought-iron bars & spearhead finials every 3px!
        if (x - 15) % 3 == 0:
            cv.vline(x, arch_high - 3, arch_low - 1, cv.c("kuro", 1))
            cv.set_px(x, arch_high - 4, cv.c("yellow", 5))  # silver spear tip
            cv.set_px(x - 1, arch_high - 2, cv.c("yellow", 3))
            cv.set_px(x + 1, arch_high - 2, cv.c("yellow", 3))
        elif (x - 15) % 3 == 1 and arch_low - arch_high >= 5:
            # Scrollwork ring between bars
            cv.set_px(x, (arch_high + arch_low) // 2, cv.c("steel", 3))

    # Central Wrought-Iron Medallion & Crimson Rose-Cross Finial (NO letters!)
    cv.fill_rect(29, 4, 6, 6, cv.c("kuro", 0))
    cv.stroke_ellipse(31.5, 6.5, 3.2, 3.2, cv.c("yellow", 4))
    cv.set_px(31, 6, cv.c("red", 4))
    cv.set_px(32, 6, cv.c("red", 5))
    cv.vline(31, 1, 3, cv.c("yellow", 5))
    cv.hline(30, 32, 2, cv.c("yellow", 4))

    # 3) Twin Hanging Wrought-Iron Amber Lanterns Inside Pier Shoulders (x=16..19, x=44..47)
    for lx, anchor_x in ((16, 15), (44, 48)):
        cv.line(anchor_x, 18, lx + 1, 18, cv.c("kuro", 0))
        cv.set_px(lx + 1, 19, cv.c("steel", 4))
        cv.fill_rect(lx, 20, 4, 6, cv.c("kuro", 0))
        cv.hline(lx, lx + 3, 20, cv.c("yellow", 4))
        cv.fill_rect(lx + 1, 21, 2, 4, cv.c("orange", 4))
        cv.set_px(lx + 1, 22, cv.c("white", 6))
        cv.set_px(lx + 2, 23, cv.c("orange", 5))
        cv.hline(lx + 1, lx + 2, 26, cv.c("kuro", 1))
    return cv


def build_14_gargoyle_plinth(ramps: dict[str, list[Color]]) -> Canvas:
    """14. gm-ogv2-gargoyle-perched-plinth (2x3 = 32x48)."""
    cv = Canvas(2, 3, ramps)
    gothic_shadow(cv, 4, 40, 25, 7)

    # 1) Fluted Dark-Slate Gothic Pedestal (x=5..26, y=24..45)
    cv.box34(5, 39, 22, 3, 4, "pavement", grain="stone", seed=141)
    cv.box34(7, 28, 18, 2, 10, "kawara", grain="stone", seed=143)
    # Vertical fluting grooves on pedestal shaft
    for fx in (10, 13, 16, 19, 22):
        cv.vline(fx, 30, 38, cv.c("kawara", 1))
        cv.vline(fx + 1, 30, 38, cv.c("kawara", 5 if fx < 17 else 3))
    # Projecting 3/4 stone cornice capital (x=5..26, y=24..28)
    cv.box34(5, 24, 22, 3, 2, "stone", grain="stone", seed=145)
    cv.hline(6, 20, 42, cv.c("moss", 2))

    # 2) Folded Stone Bat-Wings Rising High on Left & Right (x=2..29, y=3..22)
    l_wing = [(12, 14), (7, 3), (3, 7), (2, 15), (6, 21), (11, 20)]
    r_wing = [(19, 14), (24, 3), (28, 7), (29, 15), (25, 21), (20, 20)]
    cv.fill_poly(l_wing, cv.c("stone", 4))
    cv.fill_poly(r_wing, cv.c("stone", 2))
    # Wing thumb claws & ribbed bat membrane webs
    cv.set_px(7, 2, cv.c("white", 5))
    cv.set_px(24, 2, cv.c("stone", 5))
    cv.line(7, 3, 3, 7, cv.c("stone", 6))
    cv.line(3, 7, 2, 15, cv.c("stone", 0))
    cv.line(24, 3, 28, 7, cv.c("stone", 4))
    cv.line(28, 7, 29, 15, cv.c("stone", 0))
    cv.line(7, 4, 5, 19, cv.c("stone", 2))
    cv.line(7, 4, 9, 19, cv.c("stone", 5))
    cv.line(24, 4, 26, 19, cv.c("stone", 1))
    cv.line(24, 4, 22, 19, cv.c("stone", 3))

    # 3) Crouching Muscular Stone Gargoyle Body, Horns & Glowing Red Eyes (x=9..22, y=7..26)
    # Hunched torso & haunches
    cv.fill_ellipse(15.5, 18.0, 5.5, 5.5, cv.c("stone", 3))
    cv.fill_ellipse(14.5, 17.0, 4.0, 4.0, cv.c("stone", 5))
    # Forelimbs & taloned feet gripping cornice lip!
    for tx in (9, 13, 18, 21):
        cv.vline(tx, 19, 25, cv.c("stone", 4 if tx < 16 else 2))
        cv.set_px(tx, 26, cv.c("stone", 0))
        cv.set_px(tx + 1, 25, cv.c("white", 4))
    # Swept stone horns & grotesque fanged head (x=11..20, y=6..15)
    cv.line(12, 9, 9, 5, cv.c("stone", 6))
    cv.line(19, 9, 22, 5, cv.c("stone", 4))
    cv.fill_rect(12, 9, 8, 6, cv.c("stone", 4))
    cv.hline(12, 18, 9, cv.c("stone", 6))
    cv.hline(11, 20, 8, cv.c("stone", 0))
    # Glowing crimson eyes & stone fangs!
    cv.set_px(13, 11, cv.c("red", 4))
    cv.set_px(14, 11, cv.c("orange", 5))
    cv.set_px(17, 11, cv.c("orange", 5))
    cv.set_px(18, 11, cv.c("red", 4))
    cv.hline(13, 18, 14, cv.c("stone", 0))
    cv.set_px(13, 14, cv.c("white", 5))
    cv.set_px(18, 14, cv.c("white", 5))
    return cv


def build_15_blood_fountain(ramps: dict[str, list[Color]]) -> Canvas:
    """15. gm-ogv2-blood-moon-sundial-fountain (3x3 = 48x48)."""
    cv = Canvas(3, 3, ramps)
    gothic_shadow(cv, 3, 37, 42, 9)

    def oct_basin(y: int, y0: int, y1: int, x0: int, x1: int) -> tuple[int, int]:
        mid_top = y0 + 4
        mid_bot = y1 - 4
        if y < mid_top:
            d = mid_top - y
            return x0 + d * 2, x1 - d * 2
        if y > mid_bot:
            d = y - mid_bot
            return x0 + d * 2, x1 - d * 2
        return x0, x1

    # 1) Octagonal Slate-Stone Fountain Wall Skirt (y=29..43)
    for y in range(29, 44):
        ry = max(21, min(35, y - 8))
        xl, xr = oct_basin(ry, 21, 35, 4, 43)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 43:
                cv.set_px(x, y, cv.c("stone", 0))
            else:
                panel = x in (12, 35) or y == 37
                idx = 1 if panel else (4 if x < 18 else (3 if x < 31 else 2))
                if y >= 41 and (x + y) % 5 == 0:
                    cv.set_px(x, y, cv.c("moss", 2))
                else:
                    cv.set_px(x, y, cv.c("kawara", idx))

    # 2) Thick 3/4 Octagonal Stone Coping Rim & Blood-Crimson Water Pool (y=21..35)
    for y in range(21, 36):
        xl, xr = oct_basin(y, 21, 35, 4, 43)
        ixl, ixr = oct_basin(y, 24, 32, 8, 39)
        for x in range(xl, xr + 1):
            in_water = (24 <= y <= 32) and (ixl <= x <= ixr)
            if x in (xl, xr) or y in (21, 35):
                cv.set_px(x, y, cv.c("stone", 0))
            elif not in_water:
                lit = (y <= 24 or x <= xl + 3)
                cv.set_px(x, y, cv.c("stone", 6 if (y == 34 and x < 30) else (5 if lit else 3)))
            else:
                # Dark blood-crimson moonlit water with concentric ripples
                dist = math.hypot((x - 23.5) / 13.0, (y - 28.0) / 4.2)
                if y == 24:
                    cv.set_px(x, y, cv.c("stone", 1))  # inner rim wall
                elif 0.52 <= dist <= 0.62 or 0.82 <= dist <= 0.90:
                    cv.set_px(x, y, cv.c("red", 4 if x < 26 else 3))
                else:
                    cv.set_px(x, y, cv.c("maple", 2 if x < 24 else 1))

    # Floating crimson rose petals & stray pale leaf on water surface
    for px, py in ((12, 27), (15, 30), (31, 26), (34, 29), (20, 31)):
        cv.set_px(px, py, cv.c("red", 5))
        cv.set_px(px + 1, py, cv.c("red", 3))
    cv.set_px(29, 31, cv.c("moss", 4))

    # 3) Central Bat-Winged Sundial & Urn Pedestal Rising from Water (x=17..30, y=5..28)
    cv.cylinder34(24, 18, 4, 2, 10, "stone", rim_ramp="yellow", liquid_ramp="red", seed=151)
    # Sculpted bat-wing silver volutes flanking upper urn (x=16..31, y=12..19)
    cv.fill_poly([(20, 16), (15, 11), (16, 18)], cv.c("yellow", 4))
    cv.fill_poly([(28, 16), (33, 11), (32, 18)], cv.c("yellow", 2))
    cv.line(15, 11, 20, 16, cv.c("steel", 0))
    cv.line(33, 11, 28, 16, cv.c("steel", 0))
    # Upper silver sundial disc & angled gnomon spire (y=5..15)
    cv.fill_ellipse(24.0, 12.0, 4.5, 2.2, cv.c("yellow", 5))
    cv.stroke_ellipse(24.0, 12.0, 4.5, 2.2, cv.c("steel", 1))
    cv.fill_poly([(24, 5), (22, 12), (26, 12)], cv.c("yellow", 4))
    cv.line(24, 5, 22, 12, cv.c("white", 6))
    cv.set_px(24, 4, cv.c("red", 4))  # blood-moon ruby tip
    # Trickling crimson water streams splashing from urn into basin!
    for sx in (19, 24, 29):
        cv.vline(sx, 19, 27, cv.c("red", 4 if sx <= 24 else 3))
        cv.set_px(sx, 28, cv.c("pink", 5))
    return cv


def build_16_dead_willow_tree(ramps: dict[str, list[Color]]) -> Canvas:
    """16. gm-ogv2-raven-dead-willow-tree (3x4 = 48x64)."""
    cv = Canvas(3, 4, ramps)
    gothic_shadow(cv, 7, 55, 35, 8)

    def bark_limb(x0: int, y0: int, x1: int, y1: int, r0: float, r1: float) -> None:
        steps = max(12, int(math.hypot(x1 - x0, y1 - y0) * 2))
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            r = r0 + (r1 - r0) * t
            ir = max(1, int(round(r)))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    if dx * dx + dy * dy <= r * r + 0.3:
                        px, py = int(round(cx + dx)), int(round(cy + dy))
                        edge = (dx * dx + dy * dy >= (r - 0.85) ** 2) and r >= 1.5
                        if edge and (dx > 0 or dy > 0):
                            col = cv.c("darkwood", 0)
                        elif dx < -r * 0.25 or dy < -r * 0.35:
                            col = cv.c("cedar", 4 if (px + py) % 4 != 0 else 5)
                        elif dx < r * 0.25:
                            col = cv.c("wood", 3 if (py % 3 != 0) else 2)
                        else:
                            col = cv.c("darkwood", 2)
                        cv.set_px(px, py, col)

    # 1) Spreading Gnarled Roots (y=49..60)
    bark_limb(22, 50, 9, 58, 3.2, 1.0)
    bark_limb(24, 51, 18, 60, 2.8, 1.0)
    bark_limb(26, 50, 38, 58, 3.2, 1.0)
    bark_limb(25, 52, 31, 60, 2.5, 1.0)

    # 2) Twisted Main Trunk (y=24..53)
    bark_limb(24, 52, 21, 38, 5.5, 4.8)
    bark_limb(21, 38, 24, 24, 4.8, 3.8)

    # 3) Skeletal Gnarled Boughs & Forks (y=4..28)
    # Left sweeping limbs
    bark_limb(22, 26, 12, 16, 3.2, 1.8)
    bark_limb(12, 16, 4, 11, 1.8, 0.8)
    bark_limb(12, 16, 8, 5, 1.5, 0.7)
    bark_limb(16, 21, 6, 23, 1.6, 0.8)
    # Center crown limbs
    bark_limb(24, 24, 21, 11, 2.8, 1.4)
    bark_limb(21, 11, 16, 4, 1.4, 0.7)
    bark_limb(21, 11, 26, 4, 1.4, 0.7)
    # Right sweeping limbs
    bark_limb(25, 25, 36, 17, 3.0, 1.8)
    bark_limb(36, 17, 44, 11, 1.8, 0.8)
    bark_limb(36, 17, 40, 6, 1.4, 0.7)
    bark_limb(33, 21, 43, 25, 1.6, 0.8)

    # 4) Eerie Hollow Trunk Knot / Face-Like Cavity (x=19..26, y=35..46)
    cv.fill_ellipse(22.5, 41.0, 3.2, 4.5, cv.c("wood", 4))
    cv.fill_ellipse(22.5, 41.5, 2.2, 3.5, cv.c("ink", 0))
    # Upper knot eye-hollows
    cv.fill_rect(19, 34, 2, 2, cv.c("ink", 0))
    cv.fill_rect(24, 34, 2, 2, cv.c("ink", 0))
    cv.set_px(19, 33, cv.c("cedar", 4))
    cv.set_px(25, 33, cv.c("cedar", 4))

    # 5) Trailing Silvery Graveyard Willow Moss Wisps Hanging from Limbs!
    wisps = [(5, 12, 7), (9, 17, 8), (15, 12, 6), (26, 6, 7), (32, 19, 8), (41, 13, 8), (43, 25, 6)]
    for wx, wy, wh in wisps:
        for dy in range(wh):
            col = cv.c("moss", 4 if dy < 3 else (3 if dy < 6 else 2))
            if dy == 1:
                col = cv.c("coolwhite", 4)
            cv.set_px(wx + (dy // 4), wy + dy, col)

    # 6) Two Perched Dark Ravens + Root Briar Rose
    draw_perched_raven(cv, 12, 12, facing=1)
    draw_perched_raven(cv, 37, 20, facing=-1)
    draw_crimson_rose(cv, 15, 56, big=False)
    return cv


def build_17_celtic_tombstones(ramps: dict[str, list[Color]]) -> Canvas:
    """17. gm-ogv2-celtic-cross-tombstone-trio (3x2 = 48x32)."""
    cv = Canvas(3, 2, ramps)
    gothic_shadow(cv, 2, 24, 44, 7)

    # Mossy graveyard turf & earth mound across base (x=3..44, y=23..29)
    cv.fill_ellipse(23.5, 26.5, 20.0, 3.2, cv.c("soil", 1))
    cv.fill_ellipse(22.5, 26.0, 17.5, 2.4, cv.c("moss", 2))

    # 1) Left Tilted Weathered Arched Headstone (x=3..12, y=11..27)
    pts_left = [(4, 12), (10, 11), (12, 26), (5, 27)]
    cv.fill_poly(pts_left, cv.c("pavement", 4))
    cv.line(4, 12, 10, 11, cv.c("stone", 6))
    cv.line(4, 12, 5, 27, cv.c("stone", 0))
    cv.line(10, 11, 12, 26, cv.c("stone", 0))
    # Carved gothic arch groove (zero letters!)
    cv.stroke_ellipse(8.0, 17.0, 2.0, 3.0, cv.c("pavement", 1))
    cv.hline(6, 10, 24, cv.c("moss", 3))

    # 2) Center Tall Carved Celtic Ring-Cross Monument with Ivy (x=13..26, y=2..27)
    # 3/4 Stone plinth
    cv.box34(13, 23, 13, 2, 3, "stone", grain="stone", seed=171)
    # Vertical shaft & horizontal crossbeam
    cv.box34(17, 2, 5, 2, 21, "white", grain="stone", seed=173)
    cv.box34(13, 7, 13, 2, 3, "white", grain="stone", seed=175)
    # Pierced Celtic halo ring (cx=19, cy=8.5, r=4.8) with open sky quadrants!
    cv.stroke_ellipse(19.0, 8.5, 5.0, 5.0, cv.c("stone", 0))
    cv.stroke_ellipse(19.0, 8.5, 4.2, 4.2, cv.c("white", 4))
    for qx, qy in ((16, 6), (22, 6), (16, 11), (22, 11)):
        cv.set_px(qx, qy, TRANSPARENT)
    # Carved central boss (no text)
    cv.set_px(19, 8, cv.c("yellow", 5))
    cv.set_px(19, 9, cv.c("stone", 2))
    # Trailing dark ivy vine winding up the shaft & cross arm!
    ivy_pts = [(16, 23), (17, 21), (18, 19), (20, 17), (20, 15), (18, 13), (15, 10), (14, 8)]
    for ix, iy in ivy_pts:
        cv.set_px(ix, iy, cv.c("foliage", 2))
        cv.set_px(ix + 1, iy, cv.c("midori", 4))

    # 3) Right 3/4 Mossy Grave Ledger Slab + Flickering Grave Lantern (x=27..44, y=10..29)
    cv.box34(27, 20, 17, 5, 4, "stone", grain="stone", seed=177)
    cv.hline(29, 34, 22, cv.c("moss", 3))
    draw_crimson_rose(cv, 31, 22, big=False)
    # Wrought-iron grave lantern standing on right end of ledger slab (x=37..42, y=11..22)
    cv.fill_rect(37, 13, 5, 8, cv.c("kuro", 0))
    cv.hline(36, 42, 13, cv.c("kuro", 2))
    cv.hline(38, 40, 11, cv.c("yellow", 4))
    cv.set_px(39, 10, cv.c("yellow", 5))
    cv.fill_rect(38, 14, 3, 5, cv.c("orange", 4))
    cv.set_px(39, 15, cv.c("white", 6))
    cv.set_px(39, 16, cv.c("orange", 5))
    return cv


def build_18_hanging_gibbet(ramps: dict[str, list[Color]]) -> Canvas:
    """18. gm-ogv2-iron-cage-hanging-gibbet (2x3 = 32x48)."""
    cv = Canvas(2, 3, ramps)
    gothic_shadow(cv, 3, 40, 26, 7)

    # 1) 3/4 Weathered Stone Plinth Base (x=3..16, y=36..45)
    cv.box34(3, 36, 14, 4, 6, "stone", grain="stone", seed=181)
    cv.hline(5, 11, 41, cv.c("moss", 3))

    # 2) Tall Iron-Strapped Dark Timber Gallows Post (x=7..12, y=4..38)
    cv.box34(7, 4, 5, 2, 33, "darkwood", grain="wood", seed=183)
    cv.vline(8, 6, 37, cv.c("wood", 4))
    # Forged iron reinforcement straps & spike finial
    for sy in (10, 22, 33):
        cv.hline(7, 11, sy, cv.c("steel", 4))
        cv.hline(7, 11, sy + 1, cv.c("kuro", 0))
    cv.vline(9, 1, 4, cv.c("steel", 5))
    cv.set_px(9, 1, cv.c("yellow", 5))

    # 3) Horizontal 3/4 Timber Jib Arm & Diagonal Iron-Braced Strut (x=5..28, y=5..17)
    cv.box34(5, 5, 23, 2, 3, "wood", grain="wood", seed=185)
    cv.line(12, 16, 19, 9, cv.c("darkwood", 0), thick=2)
    cv.line(12, 15, 18, 9, cv.c("wood", 4))
    # Iron end-cap & hanging shackle at x=22..24
    cv.fill_rect(22, 5, 3, 5, cv.c("kuro", 0))
    cv.set_px(23, 6, cv.c("steel", 5))

    # 4) Heavy Wrought-Iron Suspension Chain (x=22..23, y=10..17)
    for cy in range(10, 18):
        cv.set_px(22, cy, cv.c("steel", 5 if cy % 2 == 0 else 1))
        cv.set_px(23, cy, cv.c("kuro", 0 if cy % 2 == 0 else 4))

    # 5) Empty Cylindrical 3/4 Wrought-Iron Crow Cage (x=17..28, y=17..35)
    # Conical iron crown ribs (y=17..20)
    cv.line(22, 17, 17, 20, cv.c("steel", 4))
    cv.line(23, 17, 28, 20, cv.c("kuro", 1))
    cv.line(22, 17, 20, 20, cv.c("steel", 5))
    cv.line(23, 17, 25, 20, cv.c("steel", 2))
    # Vertical cage bars (open transparent air between bars!)
    for bx in (17, 20, 23, 25, 28):
        shade = 5 if bx <= 20 else (3 if bx <= 25 else 1)
        cv.vline(bx, 20, 33, cv.c("steel", shade) if bx != 28 else cv.c("kuro", 0))
    # Three 3/4 iron barrel hoops (top y=20, mid y=26, bottom y=33)
    for hy in (20, 26, 33):
        cv.stroke_ellipse(22.5, float(hy), 5.5, 1.6, cv.c("kuro", 0))
        cv.hline(18, 27, hy + 1, cv.c("steel", 4))
    # Bottom iron cross-floor & dangling iron spike (y=34..36)
    cv.vline(22, 34, 36, cv.c("kuro", 0))
    cv.set_px(22, 35, cv.c("steel", 4))
    return cv


def build_19_thorn_rose_hedge(ramps: dict[str, list[Color]]) -> Canvas:
    """19. gm-ogv2-thorn-briar-rose-hedge (3x2 = 48x32)."""
    cv = Canvas(3, 2, ramps)
    gothic_shadow(cv, 2, 25, 44, 6)

    # 1) Low Weathered Stone Curb Plinth (x=3..44, y=24..28)
    cv.box34(3, 24, 42, 2, 4, "stone", grain="stone", seed=191)

    # 2) Wrought-Iron Fence Spear Finials Poking Through Hedge Crest!
    for fx in (7, 15, 24, 32, 40):
        cv.vline(fx, 3, 24, cv.c("kuro", 0))
        cv.vline(fx - 1, 5, 10, cv.c("steel", 3))
        cv.set_px(fx, 2, cv.c("yellow", 5))
        cv.set_px(fx - 1, 4, cv.c("yellow", 4))
        cv.set_px(fx + 1, 4, cv.c("yellow", 2))
    cv.hline(5, 42, 8, cv.c("kuro", 1))

    # 3) Dense Tangled 3/4 Dark-Teal Thorny Briar Hedge Mass (x=2..45, y=7..25)
    lobes = [
        (8, 13, 6, 5), (15, 13, 7, 5), (24, 13, 8, 5), (33, 13, 7, 5), (40, 13, 6, 5),
        (7, 20, 6, 5), (15, 20, 8, 5), (24, 20, 8, 5), (33, 20, 8, 5), (40, 20, 6, 5),
    ]
    for cx, cy, rx, ry in lobes:
        cv.fill_ellipse(cx, cy, rx, ry, cv.c("foliage", 0))

    for y in range(8, 25):
        for x in range(2, 46):
            if cv.get_px(x, y)[3] == 0:
                continue
            # Keep spear tips above y=7 untouched
            edge = any(cv.get_px(x + dx, y + dy)[3] == 0 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if edge and (y >= 22 or x >= 43):
                cv.set_px(x, y, cv.c("foliage", 0))
                continue
            n = h2d(x, y, 193) % 13
            # 3/4 top crown (y=8..14) is moonlit teal-foliage; front wall (y=15..24) is deeper shadowed briar
            if y <= 13:
                col = cv.c("foliage", 4 if n < 4 else (3 if n < 9 else 2))
                if n == 0:
                    col = cv.c("teal", 4)
            elif y <= 18:
                col = cv.c("foliage", 3 if n < 3 else (2 if n < 9 else 1))
            else:
                col = cv.c("foliage", 2 if n < 3 else 1)
            cv.set_px(x, y, col)

    # Intertwined thorny darkwood briar stems & sharp pale thorns
    cv.line(5, 22, 14, 13, cv.c("darkwood", 2))
    cv.line(18, 23, 28, 12, cv.c("wood", 3))
    cv.line(31, 22, 41, 14, cv.c("darkwood", 2))
    for tx, ty in ((10, 16), (21, 15), (26, 19), (36, 16)):
        cv.set_px(tx, ty, cv.c("cedar", 5))

    # 4) Nine Lush Blood-Crimson Gothic Roses & Buds Studding the Hedge!
    for rx, ry, big in (
        (6, 15, False), (11, 12, True), (18, 18, True), (23, 11, True),
        (28, 16, False), (32, 20, True), (36, 12, True), (41, 17, False), (13, 21, False),
    ):
        draw_crimson_rose(cv, rx, ry, big=big)
    return cv


def build_20_crypt_stairwell(ramps: dict[str, list[Color]]) -> Canvas:
    """20. gm-ogv2-crypt-stairwell-stone-hood (3x3 = 48x48)."""
    cv = Canvas(3, 3, ramps)
    gothic_shadow(cv, 4, 39, 41, 8)

    # 1) 3/4 Stone Bulkhead Side Walls & Recessed Back Mass (x=6..41, y=10..42)
    cv.box34(7, 12, 34, 6, 26, "stone", grain="stone", seed=201)

    # 2) Pitched 3/4 Gothic Gable Slate-and-Stone Hood Roof (x=4..43, y=3..23)
    # Receding 3/4 upper roof ridge (from front peak (24, 6) back-up to (24, 3))
    left_roof = [(24, 3), (24, 7), (5, 20), (8, 14)]
    right_roof = [(24, 3), (24, 7), (42, 20), (39, 14)]
    cv.fill_poly(left_roof, cv.c("kawara", 5))
    cv.fill_poly(right_roof, cv.c("kawara", 2))
    # Slate roof tile courses & moss weathering
    for ry in range(6, 19, 3):
        span = int((ry - 4) * 1.3)
        cv.hline(max(6, 24 - span), 23, ry, cv.c("kawara", 3))
        cv.hline(25, min(41, 24 + span), ry, cv.c("kawara", 1))
    cv.hline(10, 15, 14, cv.c("moss", 3))
    cv.hline(32, 37, 15, cv.c("moss", 2))

    # Front Gable Ashlar Stone Coping & Portal Arch Face (y=6..42)
    for d in range(20):
        # Left & right thick stone gable rakes
        cv.fill_rect(24 - d, 6 + (d * 3) // 4, 2, 3, cv.c("stone", 6 if d > 0 else 5))
        cv.fill_rect(23 + d, 6 + (d * 3) // 4, 2, 3, cv.c("stone", 4))
        cv.set_px(24 - d, 5 + (d * 3) // 4, cv.c("stone", 0))
        cv.set_px(24 + d, 5 + (d * 3) // 4, cv.c("stone", 0))

    # Carved Stone Cross/Fleur Finial at Gable Peak (x=22..25, y=1..6)
    cv.vline(23, 1, 6, cv.c("white", 5))
    cv.vline(24, 1, 6, cv.c("stone", 3))
    cv.hline(22, 25, 3, cv.c("white", 5))

    # Front Masonry Portal Wall & Full Gable Tympanum Around Opening (x=7..40, y=8..42)
    for y in range(8, 43):
        for x in range(7, 41):
            if 7 <= x <= 40 and y >= 6 + (abs(x - 23.5) * 0.75) + 1:
                mortar = (y % 4 == 0) or ((x + (y // 4) * 3) % 6 == 0)
                idx = 1 if mortar else (4 if x < 24 else 3)
                if x in (7, 40) or y == 42:
                    idx = 0
                cv.set_px(x, y, cv.c("stone", idx))

    # 3) Pointed-Arch Dark Stairwell Mouth & Descending Stone Steps! (x=14..33, y=18..44)
    for y in range(18, 44):
        arch_in = max(0, 23 - y)
        xl = 14 + arch_in
        xr = 33 - arch_in
        for x in range(xl, xr + 1):
            if x == xl or y == 18:
                cv.set_px(x, y, cv.c("stone", 0))
            elif x == xr:
                cv.set_px(x, y, cv.c("stone", 5))  # lit right inner stone reveal
            else:
                cv.set_px(x, y, cv.c("ink", 0))

    # 5 Descending Stone Steps Receding Down into Darkness (y=43 up to y=28!)
    steps = [
        (41, 14, 33, 5),  # Threshold step (brightest)
        (38, 15, 32, 4),
        (35, 15, 32, 3),
        (32, 16, 31, 2),
        (29, 17, 30, 1),  # Deepest visible step before pitch ink[0] abyss
    ]
    for sy, sxl, sxr, s_idx in steps:
        cv.hline(sxl, sxr, sy, cv.c("stone", s_idx))
        cv.hline(sxl, sxr, sy + 1, cv.c("pavement", max(0, s_idx - 2)))
        cv.hline(sxl, sxr, sy + 2, cv.c("ink", 0))

    # Low 3/4 Projecting Stone Cheek-Curbs Flanking Threshold (x=9..14 and x=33..38, y=34..45)
    cv.box34(9, 34, 6, 4, 7, "stone", grain="stone", seed=205)
    cv.box34(33, 34, 6, 4, 7, "stone", grain="stone", seed=207)

    # 4) Twin Blazing Wrought-Iron Wall Torch Sconces Flanking Archway (x=10, x=37, y=21..29)
    for tx in (10, 37):
        # Warm torchlight glow on adjacent stone blocks
        cv.set_px(tx + (1 if tx < 24 else -1), 23, cv.c("cha", 5))
        # Wrought-iron bracket & torch cup
        cv.vline(tx, 24, 29, cv.c("kuro", 0))
        cv.hline(tx - 1, tx + 1, 24, cv.c("steel", 4))
        cv.set_px(tx, 26, cv.c("steel", 3))
        # Blazing amber torch flame
        draw_candle_flame(cv, tx, 20, tall=True)
    return cv


# ===========================================================================
# METADATA & MAIN ENTRY POINT
# ===========================================================================

ITEMS_META: list[dict] = [
    # --- 10 Indoor Sprites ---
    {
        "id": "gm-ogv2-pipe-organ-crimson-velvet",
        "scope": "indoor",
        "name": "은빛 파이프와 진홍 벨벳 고딕 오르간",
        "desc": "박쥐 조각 흑단 몸체에 은빛 관과 진홍 의자를 갖춘 대오르간",
        "w": 4, "total_h": 3, "h": 1, "up": 32,
        "kind": "wall", "gate_kind": "structure",
        "category": "gm-hall", "category_ko": "저택 홀·침실",
        "use": ["sit"],
        "tags": ["오르간", "파이프오르간", "악기", "뱀파이어", "저택홀"],
    },
    {
        "id": "gm-ogv2-vampire-rose-coffin-open",
        "scope": "indoor",
        "name": "진홍 공단 안감 흑장미 뱀파이어 관",
        "desc": "진홍 공단 베개와 붉은 장미가 놓인 반쯤 열린 육각 흑단 관",
        "w": 2, "total_h": 3, "h": 2, "up": 16,
        "kind": "floor", "gate_kind": "low_furniture",
        "category": "gm-crypt", "category_ko": "지하묘·서재",
        "use": ["sleep", "open"],
        "tags": ["관", "뱀파이어", "지하묘", "장미", "침구"],
    },
    {
        "id": "gm-ogv2-ancestor-cursed-portrait-pair",
        "scope": "indoor",
        "name": "창백한 백작 부부 은장 초상화 쌍",
        "desc": "붉은 눈빛이 감도는 창백한 백작 부부의 은테 벽걸이 초상화 쌍",
        "w": 3, "total_h": 2, "h": 0, "up": 32,
        "kind": "hang", "gate_kind": "wall_mounted",
        "category": "gm-hall", "category_ko": "저택 홀·침실",
        "use": ["read"],
        "tags": ["초상화", "액자", "백작", "벽장식", "고딕저택"],
    },
    {
        "id": "gm-ogv2-silver-candelabra-floor-tall",
        "scope": "indoor",
        "name": "붉은 촛농 흐르는 칠지 은제 대촛대",
        "desc": "일곱 갈래 은빛 가지마다 붉은 촛농과 호박빛 불꽃이 타는 촛대",
        "w": 1, "total_h": 3, "h": 1, "up": 32,
        "kind": "floor", "gate_kind": "tall_furniture",
        "category": "gm-hall", "category_ko": "저택 홀·침실",
        "use": ["light"],
        "tags": ["촛대", "대촛대", "은촛대", "조명", "양초"],
    },
    {
        "id": "gm-ogv2-apothecary-poison-cabinet",
        "scope": "indoor",
        "name": "은해골 마개 약병 흑단 비약 진열장",
        "desc": "은해골 마개 독약병과 고서를 수납한 뾰족아치 흑단 약장",
        "w": 3, "total_h": 2, "h": 1, "up": 16,
        "kind": "wall", "gate_kind": "tall_furniture",
        "category": "gm-crypt", "category_ko": "지하묘·서재",
        "use": ["search"],
        "tags": ["약장", "진열장", "비약", "독약병", "연금술"],
    },
    {
        "id": "gm-ogv2-spiderweb-spinning-wheel",
        "scope": "indoor",
        "name": "은빛 거미줄 걸린 고풍 흑단 물레",
        "desc": "진홍 실타래와 달빛 거미줄이 얽힌 고풍스러운 흑단 바퀴 물레",
        "w": 2, "total_h": 2, "h": 1, "up": 16,
        "kind": "floor", "gate_kind": "low_furniture",
        "category": "gm-hall", "category_ko": "저택 홀·침실",
        "use": [],
        "tags": ["물레", "거미줄", "흑단가구", "방적기", "고딕소품"],
    },
    {
        "id": "gm-ogv2-silver-vanity-cracked-mirror",
        "scope": "indoor",
        "name": "달빛 타원 은거울 귀부인 화장대",
        "desc": "금 간 달빛 타원 은거울과 루비 향수병이 놓인 흑단 화장대",
        "w": 2, "total_h": 3, "h": 1, "up": 32,
        "kind": "wall", "gate_kind": "tall_furniture",
        "category": "gm-hall", "category_ko": "저택 홀·침실",
        "use": ["search"],
        "tags": ["화장대", "거울", "은거울", "침실가구", "향수병"],
    },
    {
        "id": "gm-ogv2-crypt-ossuary-skull-niche",
        "scope": "indoor",
        "name": "아치 석벽 해골과 촛불 지하 납골벽",
        "desc": "세 칸 아치 석조 감실에 창백한 해골과 촛불을 안치한 납골벽",
        "w": 3, "total_h": 2, "h": 1, "up": 16,
        "kind": "wall", "gate_kind": "tall_furniture",
        "category": "gm-crypt", "category_ko": "지하묘·서재",
        "use": ["search"],
        "tags": ["납골벽", "해골", "지하묘지", "석벽", "카타콤"],
    },
    {
        "id": "gm-ogv2-gothic-chess-raven-table",
        "scope": "indoor",
        "name": "까마귀 앉은 은흑요석 체스 응접탁",
        "desc": "은과 흑요석 체스판 옆에 루비 잔과 까마귀가 앉은 팔각 탁자",
        "w": 2, "total_h": 2, "h": 1, "up": 16,
        "kind": "floor", "gate_kind": "low_furniture",
        "category": "gm-hall", "category_ko": "저택 홀·침실",
        "use": ["sit"],
        "tags": ["체스판", "응접탁", "까마귀", "탁자", "저택홀"],
    },
    {
        "id": "gm-ogv2-crimson-brocade-throne-pair",
        "scope": "indoor",
        "name": "박쥐 날개 조각 백작 부부 쌍옥좌",
        "desc": "은테 단상 위에 나란히 놓인 진홍 양단 박쥐 조각 흑단 쌍옥좌",
        "w": 3, "total_h": 2, "h": 1, "up": 16,
        "kind": "floor", "gate_kind": "low_furniture",
        "category": "gm-hall", "category_ko": "저택 홀·침실",
        "use": ["sit"],
        "tags": ["옥좌", "왕좌", "의자", "뱀파이어성", "단상"],
    },
    # --- 10 Outdoor Sprites ---
    {
        "id": "gm-ogv2-weeping-angel-grave-monument",
        "scope": "outdoor",
        "name": "얼굴 가린 창백한 통곡 천사 묘비상",
        "desc": "이끼 낀 석단과 붉은 장미 위에서 항아리에 기대 우는 천사상",
        "w": 2, "h": 3, "foot_h": 1,
        "mode": "prop", "gate_kind": "tall_furniture",
        "tags": ["천사상", "묘비", "석상", "공동묘지", "추모비"],
    },
    {
        "id": "gm-ogv2-black-hearse-carriage",
        "scope": "outdoor",
        "name": "은제 등불과 진홍 휘장 사륜 영구마차",
        "desc": "유리창 너머 관이 비치고 은등불이 달린 흑단 사륜 영구마차",
        "w": 4, "h": 3, "foot_h": 2,
        "mode": "prop", "gate_kind": "structure",
        "tags": ["영구마차", "마차", "장례마차", "고딕저택", "탈것"],
    },
    {
        "id": "gm-ogv2-wrought-iron-cemetery-arch",
        "scope": "outdoor",
        "name": "창끝 연철 창살과 등불 묘지 정문아치",
        "desc": "가고일 석주 사이로 연철 창살 아치와 호박빛 등불이 걸린 정문",
        "w": 4, "h": 3, "foot_h": 1,
        "mode": "arch", "gate_kind": "structure",
        "tags": ["정문아치", "철문", "공동묘지", "가고일", "입구"],
    },
    {
        "id": "gm-ogv2-gargoyle-perched-plinth",
        "scope": "outdoor",
        "name": "석주 위 날개 접은 성채 가고일 석상",
        "desc": "세로 홈 파인 어두운 석주 위에서 붉은 눈을 번뜩이는 가고일상",
        "w": 2, "h": 3, "foot_h": 1,
        "mode": "prop", "gate_kind": "tall_furniture",
        "tags": ["가고일", "석상", "석주", "괴수상", "성채장식"],
    },
    {
        "id": "gm-ogv2-blood-moon-sundial-fountain",
        "scope": "outdoor",
        "name": "검붉은 장미잎 떠 있는 고딕 팔각수반",
        "desc": "장미 꽃잎이 뜬 핏빛 물과 박쥐 해시계 기둥이 솟은 팔각 분수",
        "w": 3, "h": 3, "foot_h": 2,
        "mode": "prop", "gate_kind": "structure",
        "tags": ["분수", "수반", "팔각분수", "해시계", "정원구조물"],
    },
    {
        "id": "gm-ogv2-raven-dead-willow-tree",
        "scope": "outdoor",
        "name": "까마귀 앉은 뒤틀린 고사목과 옹이굴",
        "desc": "기괴한 옹이 구멍과 창백한 이끼 가지에 까마귀가 앉은 고사목",
        "w": 3, "h": 4, "foot_h": 1,
        "mode": "prop", "gate_kind": "organic",
        "tags": ["고사목", "죽은나무", "버드나무", "까마귀", "묘지나무"],
    },
    {
        "id": "gm-ogv2-celtic-cross-tombstone-trio",
        "scope": "outdoor",
        "name": "담쟁이 감긴 켈트 십자가 고묘비 군",
        "desc": "담쟁이 얽힌 원형 십자가 비석과 등불 놓인 평묘석이 모인 묘비",
        "w": 3, "h": 2, "foot_h": 1,
        "mode": "prop", "gate_kind": "low_furniture",
        "tags": ["묘비", "십자가비석", "고묘비", "공동묘지", "등불"],
    },
    {
        "id": "gm-ogv2-iron-cage-hanging-gibbet",
        "scope": "outdoor",
        "name": "쇠사슬 철제 새장 흔들리는 경고 기둥",
        "desc": "돌기단 위 목재 가로대에 쇠사슬로 빈 철제 우리가 매달린 기둥",
        "w": 2, "h": 3, "foot_h": 1,
        "mode": "prop", "gate_kind": "structure",
        "tags": ["철제우리", "경고기둥", "쇠사슬", "교수대기둥", "묘지소품"],
    },
    {
        "id": "gm-ogv2-thorn-briar-rose-hedge",
        "scope": "outdoor",
        "name": "검푸른 가시덩굴과 핏빛 장미 생울타리",
        "desc": "뾰족한 연철 창끝과 핏빛 흑장미가 촘촘히 박힌 가시 생울타리",
        "w": 3, "h": 2, "foot_h": 1,
        "mode": "prop", "gate_kind": "organic",
        "tags": ["생울타리", "가시덩굴", "흑장미", "울타리", "정원식물"],
    },
    {
        "id": "gm-ogv2-crypt-stairwell-stone-hood",
        "scope": "outdoor",
        "name": "박공 석조 지붕 지하묘지 하강 계단구",
        "desc": "양옆 횃불이 타오르는 박공 석조 지붕 아래 어둠으로 내려가는 입구",
        "w": 3, "h": 3, "foot_h": 2,
        "mode": "prop", "gate_kind": "structure",
        "tags": ["지하묘지입구", "하강계단", "석조계단", "납골당입구", "횃불"],
    },
]

BUILDERS = {
    "gm-ogv2-pipe-organ-crimson-velvet": build_01_pipe_organ,
    "gm-ogv2-vampire-rose-coffin-open": build_02_vampire_coffin,
    "gm-ogv2-ancestor-cursed-portrait-pair": build_03_ancestor_portraits,
    "gm-ogv2-silver-candelabra-floor-tall": build_04_silver_candelabra,
    "gm-ogv2-apothecary-poison-cabinet": build_05_apothecary_cabinet,
    "gm-ogv2-spiderweb-spinning-wheel": build_06_spinning_wheel,
    "gm-ogv2-silver-vanity-cracked-mirror": build_07_vanity_mirror,
    "gm-ogv2-crypt-ossuary-skull-niche": build_08_crypt_ossuary,
    "gm-ogv2-gothic-chess-raven-table": build_09_chess_raven_table,
    "gm-ogv2-crimson-brocade-throne-pair": build_10_crimson_throne_pair,
    "gm-ogv2-weeping-angel-grave-monument": build_11_weeping_angel,
    "gm-ogv2-black-hearse-carriage": build_12_hearse_carriage,
    "gm-ogv2-wrought-iron-cemetery-arch": build_13_cemetery_arch,
    "gm-ogv2-gargoyle-perched-plinth": build_14_gargoyle_plinth,
    "gm-ogv2-blood-moon-sundial-fountain": build_15_blood_fountain,
    "gm-ogv2-raven-dead-willow-tree": build_16_dead_willow_tree,
    "gm-ogv2-celtic-cross-tombstone-trio": build_17_celtic_tombstones,
    "gm-ogv2-iron-cage-hanging-gibbet": build_18_hanging_gibbet,
    "gm-ogv2-thorn-briar-rose-hedge": build_19_thorn_rose_hedge,
    "gm-ogv2-crypt-stairwell-stone-hood": build_20_crypt_stairwell,
}


def main() -> None:
    validate_worker_meta(ITEMS_META, 20, "gothic_manor")

    # Extra strict checks: unique desc, pure Korean tags, exact indoor/outdoor keysets
    indoor_keys = {
        "id", "scope", "name", "desc", "w", "total_h", "h", "up",
        "kind", "gate_kind", "category", "category_ko", "use", "tags",
    }
    outdoor_keys = {
        "id", "scope", "name", "desc", "w", "h", "foot_h",
        "mode", "gate_kind", "tags",
    }
    seen_descs: set[str] = set()
    for it in ITEMS_META:
        desc = it["desc"]
        if desc in seen_descs:
            raise RuntimeError(f"Duplicate desc: {desc}")
        seen_descs.add(desc)
        for tg in it["tags"]:
            if ASCII_WORD_RE.search(tg):
                raise RuntimeError(f"ASCII in tag '{tg}' on {it['id']}")
        actual_keys = set(it.keys())
        expected_keys = indoor_keys if it["scope"] == "indoor" else outdoor_keys
        if actual_keys != expected_keys:
            raise RuntimeError(f"Key mismatch on {it['id']}: {actual_keys ^ expected_keys}")

    ramps, allowed_rgb, pal_path = load_ramps("gothic-manor.json")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    print(f"[W13] Palette locked: {pal_path.name} ({len(allowed_rgb)} unique RGB colors)")
    for idx, it in enumerate(ITEMS_META, 1):
        pid = it["id"]
        cv = BUILDERS[pid](ramps)
        exp_w = it["w"] * 16
        exp_h = (it["total_h"] if it["scope"] == "indoor" else it["h"]) * 16
        if (cv.w, cv.h) != (exp_w, exp_h):
            raise RuntimeError(f"Size mismatch on {pid}: got {(cv.w, cv.h)}, expected {(exp_w, exp_h)}")
        info = save_and_verify(cv, PIECES_DIR, pid, allowed_rgb, min_colors=8)
        print(
            f"  [{idx:02d}/20] {pid:40s} | {info['width']:2d}x{info['height']:2d} "
            f"| colors={info['colors']:2d} | sha={info['sha']} | PASS"
        )

    META_PATH.write_text(json.dumps(ITEMS_META, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[W13] Wrote {META_PATH.relative_to(ROOT)} ({len(ITEMS_META)} items) — ALL PASS")


if __name__ == "__main__":
    main()
