#!/usr/bin/env python3
"""Worker W05 — Gothic Manor (`gothic-manor`) Graveyard & Courtyard Props (12 pieces).

Strict 3/4 top-down perspective, visible top surfaces, material-colored contours,
opaque contact shadows, locked `fable-city.json` palette (`pv=0`, `av=0`, `pure_black=0`).
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw

from _pal import Canvas, RAMPS, TRANSPARENT, c, verify_and_publish

THEME_SLUG = "gothic-manor"
WORKER_ID = "w05"


# ---------------------------------------------------------------------------
# Shared pixel-sculpting helpers
# ---------------------------------------------------------------------------


def shadow_ellipse(cv: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Two-step opaque ground contact shadow (only fills transparent pixels)."""
    outer = c("asphalt", 0)
    inner = c("ink", 0)
    for y in range(max(0, int(cy - ry - 1)), min(cv.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(cv.w, int(cx + rx + 2))):
            if cv.get(x, y)[3] != 0:
                continue
            d = ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2
            if d <= 0.55:
                cv.px(x, y, inner)
            elif d <= 1.0:
                cv.px(x, y, outer)


def shadow_band(cv: Canvas, x0: int, y0: int, x1: int, y1: int, chamfer: int = 2) -> None:
    """Chamfered opaque ground contact shadow pad under rectangular plinths."""
    outer = c("asphalt", 0)
    inner = c("ink", 0)
    for y in range(max(0, y0), min(cv.h, y1)):
        for x in range(max(0, x0), min(cv.w, x1)):
            if cv.get(x, y)[3] != 0:
                continue
            dx = min(x - x0, x1 - 1 - x)
            dy = min(y - y0, y1 - 1 - y)
            if dx + dy < chamfer:
                continue
            if dx >= 2 and dy >= 1 and y < y1 - 1:
                cv.px(x, y, inner)
            else:
                cv.px(x, y, outer)


def draw_line(cv: Canvas, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int], thick: int = 1) -> None:
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        x = int(round(x0 + (x1 - x0) * i / steps))
        y = int(round(y0 + (y1 - y0) * i / steps))
        if thick <= 1:
            cv.px(x, y, col)
        else:
            r0 = -(thick // 2)
            r1 = r0 + thick
            cv.rect(x + r0, y + r0, x + r1, y + r1, col)


def moss_tuft(cv: Canvas, x: int, y: int, size: int = 2, bright: bool = False) -> None:
    cv.px(x, y, c("moss", 3 if bright else 2))
    cv.px(x + 1, y, c("moss", 2 if bright else 1))
    if size >= 2:
        cv.px(x, y + 1, c("moss", 1))
        if bright:
            cv.px(x - 1, y, c("moss", 4))


def wax_candle(cv: Canvas, x: int, y_bot: int, h: int = 4, lit: bool = True) -> None:
    """Tiny 2px wide wax memorial candle with optional warm amber flame."""
    y_top = y_bot - h
    for y in range(y_top, y_bot):
        cv.px(x, y, c("cream", 5 if y == y_top else 4))
        cv.px(x + 1, y, c("cream", 3 if y > y_top else 4))
    # Melted wax drip at base
    cv.px(x - 1, y_bot - 1, c("cream", 3))
    if lit:
        cv.px(x, y_top - 2, c("orange", 3))
        cv.px(x, y_top - 1, c("yellow", 5))
        cv.px(x + 1, y_top - 1, c("orange", 4))


def gothic_rose(cv: Canvas, cx: int, cy: int, variant: int = 0) -> None:
    """3x3 / 4x3 rich crimson-burgundy Gothic rose rosette."""
    dark = c("maple", 1)
    mid = c("red", 2) if variant % 2 == 0 else c("maple", 3)
    hi = c("red", 4) if variant % 3 != 2 else c("pink", 3)
    cv.rect(cx - 1, cy - 1, cx + 2, cy + 2, mid)
    cv.px(cx - 1, cy - 1, hi)
    cv.px(cx, cy - 1, hi)
    cv.px(cx, cy, dark)
    cv.px(cx + 1, cy + 1, dark)
    cv.px(cx - 1, cy + 1, c("maple", 2))
    if variant % 2 == 0:
        cv.px(cx + 2, cy, c("red", 1))
        cv.px(cx + 1, cy - 1, c("red", 3))


def gothic_arch_recess(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "stone",
    deep_i: int = 0,
    mid_i: int = 1,
    rim_i: int = 4,
) -> None:
    """Carved Gothic pointed lancet blind-arch recess on stone masonry."""
    w = x1 - x0
    cx = (x0 + x1 - 1) / 2.0
    arch_h = max(2, w // 2 + 1)
    for y in range(y0, y1):
        dy = y - y0
        if dy < arch_h:
            half = max(0.5, (dy + 1) * (w / 2.0) / arch_h)
            lx = int(round(cx - half + 0.5))
            rx = int(round(cx + half - 0.5))
        else:
            lx, rx = x0, x1 - 1
        for x in range(lx, rx + 1):
            if x == lx or dy == 0:
                cv.px(x, y, c(ramp, deep_i))
            elif x == rx or y == y1 - 1:
                cv.px(x, y, c(ramp, rim_i))
            else:
                cv.px(x, y, c(ramp, mid_i))


def ashlar_stone_fill(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "stone",
    base_i: int = 3,
    mortar_i: int = 1,
    hi_i: int = 5,
    row_h: int = 4,
    bw: int = 7,
) -> None:
    for y in range(y0, y1):
        ry = (y - y0) % row_h
        row = (y - y0) // row_h
        off = (bw // 2) if (row % 2 == 1) else 0
        for x in range(x0, x1):
            if ry == row_h - 1 or ((x - x0 + off) % bw == 0):
                cv.px(x, y, c(ramp, mortar_i))
            elif ry == 0 and ((x + row * 3) % 4 != 0):
                cv.px(x, y, c(ramp, hi_i))
            else:
                shade = base_i - 1 if ((x // bw + row) % 3 == 0) else base_i
                cv.px(x, y, c(ramp, shade))


# ---------------------------------------------------------------------------
# 1. gm-w12-gargoyle-fountain (structure, 4x4 = 64x64)
#    붉은 물이 고인 이끼 낀 가고일 삼단 석조 분수대
# ---------------------------------------------------------------------------


def make_gargoyle_fountain() -> Canvas:
    cv = Canvas(4, 4)

    # Ground octagonal contact shadow
    shadow_ellipse(cv, 33.0, 52.5, 28.0, 10.0)

    # --- Tier 1: Wide Octagonal Stone Basin (x=4..60, y=30..60) ---
    # Lower stepped stone plinth (y=54..60)
    for y in range(53, 61):
        cham = max(0, 7 - (60 - y) // 2)
        lx, rx = 4 + cham, 60 - cham
        for x in range(lx, rx):
            if y == 60 or x == lx or x == rx - 1:
                cv.px(x, y, c("stone", 0))
            elif y == 54:
                cv.px(x, y, c("stone", 5 if x < 34 else 4))
            elif x < 16:
                cv.px(x, y, c("stone", 3))
            elif x > 47:
                cv.px(x, y, c("stone", 1))
            else:
                cv.px(x, y, c("stone", 2 if (x + y) % 5 == 0 else 3))

    # Front carved stone apron wall (y=44..54)
    for y in range(43, 54):
        cham = max(0, (47 - y) * 2) if y < 47 else max(0, (y - 50) * 2)
        lx, rx = 6 + cham, 58 - cham
        for x in range(lx, rx):
            if x == lx or x == rx - 1 or y == 53:
                cv.px(x, y, c("stone", 0))
            elif x < 14:
                cv.px(x, y, c("stone", 4 if y % 4 == 0 else 3))
            elif x > 49:
                cv.px(x, y, c("stone", 1 if y % 3 else 2))
            else:
                cv.px(x, y, c("stone", 3 if (x // 6 + y // 4) % 2 == 0 else 2))

    # Carved Gothic blind arches along the front stone apron
    for ax in (15, 24, 34, 43):
        gothic_arch_recess(cv, ax, 46, ax + 7, 53, "stone", deep_i=0, mid_i=1, rim_i=4)
    # Pilaster dividers between arches
    for px_x in (22, 32, 41):
        cv.vline(px_x, 45, 53, c("stone", 4))
        cv.vline(px_x + 1, 45, 53, c("stone", 1))

    # 3/4 Top Elliptical/Octagonal Basin Coping & Crimson Blood Pool (y=29..46)
    cx, cy = 32.0, 38.0
    orx, ory = 27.0, 9.0
    irx, iry = 22.5, 6.2
    for y in range(28, 48):
        for x in range(4, 60):
            do = ((x - cx) / orx) ** 2 + ((y - cy) / ory) ** 2
            if do > 1.0:
                continue
            di = ((x - cx) / irx) ** 2 + ((y - cy) / iry) ** 2
            if di > 1.0:
                # Stone coping rim
                if do > 0.86:
                    cv.px(x, y, c("stone", 0 if y > cy else 1))
                elif y < cy - 1 and x < cx + 8:
                    cv.px(x, y, c("stone", 6 if (x + y) % 4 != 0 else 5))
                elif x > cx + 10 and y > cy:
                    cv.px(x, y, c("stone", 3))
                else:
                    cv.px(x, y, c("stone", 4 if (x // 5) % 2 == 0 else 5))
            else:
                # Inside pool: visible 3/4 north inner vertical stone wall (3px)
                di_water = ((x - cx) / irx) ** 2 + ((y - (cy + 2.4)) / (iry * 0.85)) ** 2
                if y < cy - 1.5 and di_water > 0.92:
                    cv.px(x, y, c("stone", 1 if (x % 4) else 2))
                else:
                    # Crimson blood-water surface with concentric ripples
                    r_dist = math.sqrt(((x - cx) / irx) ** 2 + ((y - (cy + 1.0)) / iry) ** 2)
                    if r_dist > 0.82:
                        cv.px(x, y, c("maple", 1))
                    elif 0.56 < r_dist < 0.65 and (x + y) % 2 == 0:
                        cv.px(x, y, c("red", 3))
                    elif 0.32 < r_dist < 0.40:
                        cv.px(x, y, c("red", 4 if y < cy + 1 else 3))
                    elif r_dist < 0.25:
                        cv.px(x, y, c("maple", 2))
                    else:
                        cv.px(x, y, c("red", 1 if (x + y * 2) % 5 == 0 else 2))

    # Central fluted stone column rising from lower pool (x=27..37, y=30..40)
    for y in range(30, 40):
        for x in range(27, 37):
            if x in (27, 36):
                cv.px(x, y, c("stone", 0))
            elif x in (28, 30):
                cv.px(x, y, c("stone", 4))
            elif x in (34, 35):
                cv.px(x, y, c("stone", 1))
            else:
                cv.px(x, y, c("stone", 2 if x % 2 else 3))
    # Foam/crimson splash ring at column base
    for sx in range(25, 39):
        if sx % 2 == 0:
            cv.px(sx, 39, c("pink", 3))
            cv.px(sx + 1, 40, c("red", 3))

    # --- Tier 2: Scalloped Middle Stone Bowl (x=16..48, y=19..32) ---
    # Underside of scalloped bowl (y=26..32)
    for y in range(26, 32):
        half = 15 - (y - 26) * 2
        for x in range(int(32 - half), int(32 + half)):
            if x in (int(32 - half), int(32 + half) - 1) or y == 31:
                cv.px(x, y, c("stone", 0))
            elif (x - 16) % 4 == 0:
                cv.px(x, y, c("stone", 1))
            elif x < 31:
                cv.px(x, y, c("stone", 3))
            else:
                cv.px(x, y, c("stone", 2))

    # 3/4 Middle Bowl Rim & Crimson Pool (y=19..28)
    mcx, mcy = 32.0, 23.5
    mrx, mry = 15.5, 4.8
    mirx, miry = 12.0, 3.0
    for y in range(18, 29):
        for x in range(16, 49):
            do = ((x - mcx) / mrx) ** 2 + ((y - mcy) / mry) ** 2
            if do > 1.0:
                continue
            di = ((x - mcx) / mirx) ** 2 + ((y - mcy) / miry) ** 2
            if di > 1.0:
                if do > 0.80:
                    cv.px(x, y, c("stone", 0 if y > mcy else 1))
                else:
                    cv.px(x, y, c("stone", 5 if x < 33 and y <= mcy else 4))
            else:
                if y < mcy - 0.8:
                    cv.px(x, y, c("stone", 1))
                else:
                    cv.px(x, y, c("red", 3 if abs(x - 32) < 5 else 2))

    # Four cascading crimson streams spilling from middle bowl into lower pool
    for sx, bot_y in ((20, 38), (26, 41), (38, 41), (44, 38)):
        for y in range(26, bot_y):
            cv.px(sx, y, c("red", 3 if y % 2 == 0 else 2))
            if y % 3 == 0:
                cv.px(sx + (1 if sx > 32 else -1), y, c("maple", 2))
        # Splash droplets in lower pool
        cv.px(sx - 1, bot_y, c("pink", 3))
        cv.px(sx, bot_y, c("red", 4))
        cv.px(sx + 1, bot_y, c("red", 3))

    # --- Tier 3: Upper Pedestal & Winged Stone Gargoyle Spout (x=18..46, y=2..23) ---
    # Upper stone plinth inside middle pool (x=27..37, y=16..24)
    cv.outline_box(27, 17, 37, 24, c("stone", 3), c("stone", 0), hi=c("stone", 5), sh=c("stone", 1))

    # Sculpted folded bat wings of central gargoyle (left x=18..27, right x=37..46, y=3..17)
    for dx in range(1, 10):
        wy_top = max(2, 7 - dx) if dx <= 6 else 1 + (dx - 6) * 2
        scallop = 2 if dx in (4, 7) else 0
        wy_bot = 16 - dx // 3 - scallop
        if wy_top >= wy_bot:
            continue
        # Left wing
        lx = 27 - dx
        for y in range(wy_top, wy_bot):
            if y == wy_top:
                cv.px(lx, y, c("concrete", 6 if dx < 7 else 4))
            elif y == wy_bot - 1 or dx == 9:
                cv.px(lx, y, c("ibushi", 0))
            elif dx in (3, 6):
                cv.px(lx, y, c("concrete", 4 if y < 10 else 3))
            else:
                cv.px(lx, y, c("ibushi", 3 if y < 11 else 2))
        # Right wing (slightly more shaded)
        rx = 36 + dx
        for y in range(wy_top, wy_bot):
            if y == wy_top:
                cv.px(rx, y, c("concrete", 4 if dx < 6 else 3))
            elif y == wy_bot - 1 or dx == 9:
                cv.px(rx, y, c("ibushi", 0))
            elif dx in (3, 6):
                cv.px(rx, y, c("ibushi", 3))
            else:
                cv.px(rx, y, c("ibushi", 2 if y < 10 else 1))

    # Gargoyle crouched torso, clawed hands, & horned head (x=27..37, y=3..18)
    cv.rect(28, 9, 36, 17, c("concrete", 3))
    cv.rect(29, 9, 33, 14, c("concrete", 4))
    cv.vline(27, 10, 17, c("ibushi", 1))
    cv.vline(36, 10, 17, c("ibushi", 0))
    # Clawed feet gripping pedestal
    cv.rect(27, 16, 30, 18, c("concrete", 4))
    cv.rect(34, 16, 37, 18, c("concrete", 3))
    # Horned stone head (x=28..36, y=4..11)
    cv.rect(29, 5, 35, 11, c("concrete", 4))
    cv.hline(30, 34, 5, c("concrete", 6))  # 3/4 sunlit skull crown
    # Curved stone horns
    cv.px(28, 3, c("concrete", 5))
    cv.px(29, 4, c("concrete", 5))
    cv.px(35, 3, c("concrete", 4))
    cv.px(34, 4, c("concrete", 4))
    # Deep stone eye sockets & open fanged spout maw
    cv.px(30, 7, c("ibushi", 0))
    cv.px(33, 7, c("ibushi", 0))
    cv.rect(30, 9, 34, 12, c("ibushi", 0))
    cv.px(30, 9, c("concrete", 5))
    cv.px(33, 9, c("concrete", 5))

    # Crimson water jet spouting from gargoyle's jaws into middle tier!
    for y in range(11, 24):
        cv.px(31, y, c("red", 4 if y < 17 else 3))
        cv.px(32, y, c("red", 2 if y % 2 else 3))
    cv.px(30, 22, c("pink", 3))
    cv.px(33, 23, c("pink", 4))

    # Rich creeping moss tufts across tiers, rim, and apron
    for mx, my, br in (
        (10, 34, True),
        (13, 32, False),
        (48, 34, False),
        (18, 44, True),
        (29, 53, True),
        (43, 52, False),
        (11, 56, True),
        (49, 57, False),
        (20, 22, True),
        (42, 24, False),
        (28, 11, True),
    ):
        moss_tuft(cv, mx, my, 2, br)

    # Crimson stain drips below lower lip
    cv.vline(21, 45, 49, c("maple", 1))
    cv.vline(39, 46, 50, c("maple", 1))

    return cv


# ---------------------------------------------------------------------------
# 2. gm-w12-weeping-angel-tomb (structure, 3x4 = 48x64)
#    날개 접은 대리석 통곡의 천사 묘비상과 석조 제단
# ---------------------------------------------------------------------------


def make_weeping_angel_tomb() -> Canvas:
    cv = Canvas(3, 4)

    # Ground contact shadow
    shadow_band(cv, 4, 56, 46, 63, chamfer=2)

    # --- Stepped Stone Base Plinth (x=3..45, y=55..61) ---
    cv.outline_box(3, 55, 45, 61, c("pavement", 3), c("pavement", 0), hi=c("pavement", 5), sh=c("pavement", 1))
    for jx in (12, 24, 36):
        cv.vline(jx, 56, 60, c("pavement", 1))

    # --- Carved Marble Sarcophagus Altar Chest (x=6..42, y=40..56) ---
    ashlar_stone_fill(cv, 6, 40, 42, 56, ramp="coolwhite", base_i=3, mortar_i=1, hi_i=4, row_h=4, bw=8)
    cv.vline(6, 40, 56, c("coolwhite", 0))
    cv.vline(41, 40, 56, c("coolwhite", 0))
    cv.hline(6, 42, 55, c("coolwhite", 0))
    # Right side deeper shading
    cv.vline(40, 41, 55, c("coolwhite", 1))
    cv.vline(7, 41, 55, c("coolwhite", 4))

    # Three Gothic pointed blind arches on front face
    gothic_arch_recess(cv, 9, 43, 17, 54, "coolwhite", deep_i=0, mid_i=1, rim_i=4)
    gothic_arch_recess(cv, 19, 42, 29, 54, "coolwhite", deep_i=0, mid_i=1, rim_i=4)
    gothic_arch_recess(cv, 31, 43, 39, 54, "coolwhite", deep_i=0, mid_i=1, rim_i=4)
    # Marble relief cross inside center arch
    cv.vline(23, 44, 53, c("white", 5))
    cv.vline(24, 44, 53, c("coolwhite", 3))
    cv.hline(21, 27, 47, c("white", 5))

    # --- Clear 3/4 Horizontal Marble Ledger Top Slab (x=4..44, y=33..41) ---
    cv.rect(5, 33, 43, 40, c("white", 5))
    cv.rect(6, 34, 42, 38, c("coolwhite", 4))
    cv.rect(8, 34, 34, 37, c("white", 6))  # Top-left bright marble plane
    # Slab outer border & front moulded cornice lip
    cv.hline(5, 43, 33, c("coolwhite", 1))
    cv.hline(4, 44, 39, c("white", 6))
    cv.hline(4, 44, 40, c("coolwhite", 2))
    cv.hline(5, 43, 41, c("coolwhite", 0))
    cv.vline(4, 34, 41, c("coolwhite", 0))
    cv.vline(43, 34, 41, c("coolwhite", 0))

    # --- Kneeling Weeping Angel Marble Statue (x=9..39, y=2..37) ---
    # 1) High-arched folded feathered wings (left x=9..22, right x=26..39, y=2..32)
    for side in (-1, 1):
        for dx in range(2, 14):
            x = 24 + side * dx
            # Wing arch peaks around dx=7..9 at y=2..4, sweeps down to y=31
            top_y = int(2 + ((dx - 7.5) ** 2) * 0.28)
            bot_y = int(32 - max(0, dx - 6) * 1.4)
            if top_y >= bot_y:
                continue
            for y in range(top_y, bot_y):
                is_left = side == -1
                if y == top_y or dx == 13:
                    cv.px(x, y, c("coolwhite", 0 if (not is_left and y > top_y + 2) else 1))
                elif y == top_y + 1:
                    cv.px(x, y, c("white", 6 if is_left else 5))
                elif y == bot_y - 1:
                    cv.px(x, y, c("coolwhite", 0))
                else:
                    # Tiered feather scallops every 5px vertically
                    tier = (y - top_y) % 5
                    if tier == 0 and dx % 2 == 0:
                        cv.px(x, y, c("coolwhite", 1 if is_left else 0))
                    elif tier == 1:
                        cv.px(x, y, c("white", 6 if is_left else 4))
                    else:
                        cv.px(x, y, c("white", 4 if is_left else 3) if y < 20 else c("coolwhite", 3 if is_left else 2))

    # Inner shadow cavity between wings behind angel's neck & shoulders (pops silhouette!)
    cv.rect(18, 6, 30, 16, c("coolwhite", 0))
    cv.rect(19, 7, 29, 15, c("coolwhite", 1))

    # 2) Draped kneeling marble robe & folds pooling onto the 3/4 altar slab (x=15..34, y=20..37)
    for y in range(20, 37):
        spread = (y - 20) // 3
        lx = 18 - min(3, spread)
        rx = 30 + min(4, spread)
        for x in range(lx, rx):
            if x == lx or x == rx - 1 or y == 36:
                cv.px(x, y, c("coolwhite", 0 if x > 26 else 1))
            elif (x - lx) % 4 == 0 and y > 23:
                cv.px(x, y, c("coolwhite", 2 if x < 24 else 1))
            elif (x - lx) % 4 == 1 and x < 27:
                cv.px(x, y, c("white", 6 if y < 28 else 5))
            else:
                cv.px(x, y, c("white", 4 if x < 25 else 3))

    # 3) Bowed shoulders, weeping arms, and head buried in hands (x=17..31, y=9..23)
    # Hunched shoulders (visible 3/4 top plane!)
    cv.outline_box(17, 15, 31, 21, c("white", 4), c("coolwhite", 0), hi=c("white", 6))
    # Crossed/folded weeping forearms cradling face (x=18..30, y=18..23)
    cv.rect(18, 18, 30, 22, c("white", 5))
    cv.hline(19, 29, 18, c("white", 6))
    cv.hline(18, 30, 22, c("coolwhite", 0))
    cv.px(23, 19, c("coolwhite", 2))  # Wrist/hand fold
    cv.px(24, 20, c("coolwhite", 1))
    # Bowed marble head & carved hair tresses cascading forward over hands (x=20..28, y=9..18)
    cv.outline_box(20, 9, 28, 17, c("white", 5), c("coolwhite", 0), hi=c("white", 6))
    # Carved wavy hair locks & halo wreath in 3/4 view
    cv.hline(21, 27, 10, c("white", 6))
    cv.hline(20, 28, 12, c("coolwhite", 2))  # Braided hair wreath
    cv.vline(21, 12, 18, c("coolwhite", 2))
    cv.vline(23, 13, 18, c("coolwhite", 1))
    cv.vline(26, 12, 18, c("coolwhite", 1))

    # Memorial wax candles & wilted crimson rose on the 3/4 altar corners
    wax_candle(cv, 8, 37, h=4, lit=True)
    wax_candle(cv, 38, 38, h=3, lit=True)
    wax_candle(cv, 40, 37, h=2, lit=False)
    gothic_rose(cv, 15, 37, variant=0)
    cv.px(13, 37, c("moss", 2))
    cv.px(18, 38, c("red", 2))  # Fallen petal

    # Creeping ivy & moss along left/bottom stone base
    for iy in range(42, 58, 2):
        ix = 6 + ((iy * 3) % 4)
        moss_tuft(cv, ix, iy, 2, bright=(iy < 50))
    moss_tuft(cv, 35, 55, 2, False)
    moss_tuft(cv, 26, 57, 2, True)

    return cv


# ---------------------------------------------------------------------------
# 3. gm-w12-open-grave-coffin (structure, 3x3 = 48x48)
#    파헤쳐진 흙무덤 구덩이와 반쯤 열린 마호가니 관·삽
# ---------------------------------------------------------------------------


def make_open_grave_coffin() -> Canvas:
    cv = Canvas(3, 3)

    # Contact shadows under headstone, turf rim, and dirt mound
    shadow_band(cv, 4, 41, 31, 46, chamfer=2)
    shadow_ellipse(cv, 37.5, 39.0, 8.5, 6.0)

    # Small tilted weathered headstone at north end of grave (x=8..21, y=2..12)
    for y in range(2, 13):
        arch = max(0, 4 - (y - 2)) if y < 6 else 0
        for x in range(8 + arch, 21 - arch):
            if x == 8 + arch or x == 20 - arch or y == 2:
                cv.px(x, y, c("stone", 0 if x > 15 else 1))
            elif y == 3 or (y < 6 and x < 15):
                cv.px(x, y, c("stone", 5))  # 3/4 top arch bevel
            elif x >= 18:
                cv.px(x, y, c("stone", 2))  # Right thickness
            else:
                cv.px(x, y, c("stone", 3 if (x + y) % 4 else 4))
    # Tiny incised cross on headstone
    cv.vline(13, 5, 10, c("stone", 1))
    cv.hline(11, 16, 7, c("stone", 1))
    moss_tuft(cv, 9, 4, 1, True)

    # Torn mossy graveyard sod border around rectangular pit (x=3..31, y=9..44)
    for y in range(9, 45):
        for x in range(3, 32):
            # Jagged outer turf silhouette
            edge = ((x * 7 + y * 5) % 3 == 0)
            if (x in (3, 31) or y in (9, 44)) and edge:
                continue
            cv.px(x, y, c("moss", 2 if (x + y) % 3 else 3))
            if y < 13 and (x + y) % 4 == 0:
                cv.px(x, y, c("moss", 4))
            elif y > 41:
                cv.px(x, y, c("foliage", 1))

    # --- 3/4 Excavated Rectangular Grave Pit (x=6..28, y=12..41) ---
    # Deep pit floor (abyssal ink/darkwood)
    cv.rect(6, 12, 28, 41, c("ink", 0))
    cv.hline(6, 28, 11, c("soil", 0))
    cv.vline(5, 12, 41, c("soil", 0))
    cv.vline(28, 12, 41, c("soil", 0))
    cv.hline(6, 28, 41, c("soil", 1))

    # Visible 3/4 North vertical earthen cut-wall (y=12..22) & Left cut-wall (x=6..9)
    for y in range(12, 23):
        for x in range(6, 28):
            if y == 12:
                cv.px(x, y, c("soil", 1))
            elif y < 16:
                cv.px(x, y, c("soil", 3 if (x + y) % 3 else 4))
            elif y < 20:
                cv.px(x, y, c("soil", 2 if (x * 3 + y) % 4 else 3))
            else:
                cv.px(x, y, c("soil", 1))
    for y in range(22, 41):
        cv.px(6, y, c("soil", 2))
        cv.px(7, y, c("soil", 1))
    # Pale roots & pebbles sticking out of the earthen pit wall
    cv.hline(10, 13, 15, c("straw", 2))
    cv.px(12, 16, c("straw", 1))
    cv.rect(21, 14, 23, 16, c("stone", 4))
    cv.px(16, 18, c("stone", 3))

    # --- Hexagonal Mahogany Coffin Inside Pit with Half-Open Lid (x=9..26, y=18..39) ---
    def coffin_x_bounds(ry: int) -> tuple[int, int]:
        # ry in 0..20, widest shoulders at ry=5..8
        if ry < 5:
            shrink = (5 - ry) // 2
            return 10 + shrink, 24 - shrink
        elif ry <= 9:
            return 9, 25
        else:
            shrink = (ry - 9) // 3
            return 9 + shrink, 25 - shrink

    # Coffin lower box & crimson velvet interior
    for ry in range(0, 21):
        y = 18 + ry
        lx, rx = coffin_x_bounds(ry)
        for x in range(lx, rx):
            if x == lx or x == rx - 1 or ry in (0, 20):
                cv.px(x, y, c("darkwood", 1))
            elif x == lx + 1 or ry == 1:
                cv.px(x, y, c("wood", 4))  # Mahogany rim top plane
            elif ry >= 18:
                cv.px(x, y, c("darkwood", 2))
            else:
                # Crimson tufted velvet interior!
                if ry < 5 and 13 <= x <= 19:
                    cv.px(x, y, c("cream", 3 if (x + y) % 2 else 4))  # Satin head pillow
                else:
                    cv.px(x, y, c("red", 2 if (x + y) % 2 == 0 else 1))

    # Half-slid mahogany coffin lid angled down-right (shifted +3px right, +2px down)
    for ry in range(1, 20):
        y = 20 + ry
        if y >= 41:
            continue
        lx, rx = coffin_x_bounds(ry)
        lx += 3
        rx = min(27, rx + 3)
        for x in range(lx, rx):
            if x == lx or x == rx - 1 or ry in (1, 19):
                cv.px(x, y, c("darkwood", 0))
            elif x == lx + 1 or ry == 2:
                cv.px(x, y, c("brick", 3))  # Polished mahogany bevel highlight
            elif x == rx - 2 or ry == 18:
                cv.px(x, y, c("darkwood", 2))
            else:
                cv.px(x, y, c("brick", 1 if (x + y) % 5 == 0 else 2))

    # Glinting brass cross on the ajar coffin lid
    cv.vline(19, 24, 34, c("yellow", 4))
    cv.vline(20, 24, 34, c("yellow", 2))
    cv.hline(17, 23, 27, c("yellow", 4))
    cv.px(19, 27, c("yellow", 5))

    # --- Freshly Dug Earth Mound on Right (x=28..46, y=22..43) ---
    mcx, mcy = 37.0, 34.0
    for y in range(22, 44):
        for x in range(28, 47):
            # Multi-lobed dirt heap shape
            d1 = ((x - 37.0) / 8.8) ** 2 + ((y - 35.0) / 7.8) ** 2
            d2 = ((x - 34.5) / 6.0) ** 2 + ((y - 29.0) / 5.5) ** 2
            d3 = ((x - 40.0) / 5.8) ** 2 + ((y - 31.5) / 5.5) ** 2
            if min(d1, d2, d3) > 1.0:
                continue
            if y >= 42 or x == 46 or min(d1, d2, d3) > 0.84:
                cv.px(x, y, c("soil", 0 if y > 36 else 1))
            elif x + y < 66:
                cv.px(x, y, c("soil", 4 if (x * 3 + y) % 4 != 0 else 5))
            elif x + y < 73:
                cv.px(x, y, c("soil", 3 if (x + y) % 3 else 2))
            else:
                cv.px(x, y, c("soil", 1 if (x + y) % 2 else 2))
    # Pebbles & clods in mound
    cv.rect(33, 32, 35, 34, c("soil", 5))
    cv.px(41, 36, c("stone", 4))
    cv.px(36, 39, c("soil", 4))

    # --- Iron Grave-Digger's Shovel Stuck into Dirt Mound (x=34..45, y=4..28) ---
    # Curved steel spade blade embedded in mound (x=33..39, y=20..27)
    for y in range(20, 27):
        for x in range(33, 39):
            if y == 26 and x in (33, 38):
                continue
            if x == 33 or y == 20:
                cv.px(x, y, c("steel", 1))
            elif x in (34, 35):
                cv.px(x, y, c("steel", 5 if y < 24 else 4))
            elif x == 38:
                cv.px(x, y, c("steel", 0))
            else:
                cv.px(x, y, c("steel", 3))
    # Soil clod covering bottom of blade so it's firmly planted
    cv.hline(33, 39, 26, c("soil", 4))
    cv.hline(34, 38, 27, c("soil", 2))

    # Diagonal wooden shaft rising from (36, 20) to (42, 6)
    draw_line(cv, 36, 20, 42, 6, c("cedar", 4), thick=1)
    draw_line(cv, 37, 20, 43, 6, c("wood", 1), thick=1)
    # Crisp wooden T-handle at top (x=39..46, y=4..7)
    cv.hline(39, 46, 4, c("cedar", 5))
    cv.hline(39, 46, 5, c("wood", 2))
    cv.px(39, 5, c("wood", 1))
    cv.px(45, 5, c("wood", 1))

    # Small glowing brass grave lantern on front-left of mound (x=28..33, y=34..42)
    cv.hline(29, 32, 34, c("yellow", 3))
    cv.rect(28, 35, 33, 36, c("kuro", 1))
    cv.rect(29, 36, 32, 40, c("yellow", 5))
    cv.px(30, 37, c("cream", 6))
    cv.px(31, 39, c("orange", 4))
    cv.rect(28, 40, 33, 42, c("kuro", 1))
    cv.hline(29, 32, 40, c("yellow", 3))

    return cv


# ---------------------------------------------------------------------------
# 4. gm-w12-tombstone-cluster (prop, 4x2 = 64x32)
#    기울어진 십자가 묘비·켈트 석비·꺼져가는 양초 무리
# ---------------------------------------------------------------------------


def make_tombstone_cluster() -> Canvas:
    cv = Canvas(4, 2)

    # Shared irregular ground contact shadow across the 4-tile cluster
    shadow_band(cv, 3, 25, 62, 31, chamfer=2)

    # Mossy graveyard earth & low stone curb bed (x=3..61, y=21..29)
    for y in range(21, 29):
        for x in range(3, 61):
            if (x < 5 or x > 58) and y < 23:
                continue
            if y >= 27:
                cv.px(x, y, c("stone", 1 if x % 6 == 0 else 2))
            elif y == 26:
                cv.px(x, y, c("stone", 4 if x % 6 != 0 else 2))
            else:
                cv.px(x, y, c("moss", 2 if (x * 3 + y) % 4 else 3))

    # --- 1) Left: Slightly Tilted Round-Arch Gothic Tombstone (x=4..19, y=5..25) ---
    for y in range(5, 26):
        tilt = (25 - y) // 7  # Leans slightly left as it rises
        arch = max(0, 4 - (y - 5)) if y < 9 else 0
        lx = 6 - tilt + arch
        rx = 19 - tilt - arch
        for x in range(lx, rx):
            if x == lx or x == rx - 1 or y == 5:
                cv.px(x, y, c("stone", 0 if x > lx + 4 else 1))
            elif y <= 6 or (y < 9 and x < lx + 5):
                cv.px(x, y, c("stone", 6))  # Crisp 3/4 top arch surface
            elif x >= rx - 3:
                cv.px(x, y, c("stone", 2))  # 3/4 right side slab thickness
            elif x == rx - 4:
                cv.px(x, y, c("stone", 5))  # Front-right bevel edge
            else:
                cv.px(x, y, c("stone", 4 if (x + y) % 5 != 0 else 3))
    # Carved cross & eroded epitaph lines on tilted slab
    cv.vline(10, 9, 17, c("stone", 1))
    cv.hline(8, 13, 11, c("stone", 1))
    cv.hline(8, 14, 19, c("stone", 2))
    cv.hline(8, 13, 21, c("stone", 2))
    moss_tuft(cv, 6, 7, 2, True)
    moss_tuft(cv, 7, 23, 2, False)

    # --- 2) Center: Tall Ornate Celtic Ring-Cross Stele (x=22..38, y=1..26) ---
    # Stepped mossy plinth (x=22..38, y=21..27)
    cv.outline_box(22, 21, 38, 27, c("ibushi", 3), c("ibushi", 0), hi=c("ibushi", 6), sh=c("ibushi", 1))
    # First draw wide Celtic ring halo (cx=30, cy=9.5, outer r=6.8, inner r=4.4 -> crisp pierced holes!)
    for y in range(2, 17):
        for x in range(23, 38):
            d = math.sqrt((x - 30.0) ** 2 + (y - 9.5) ** 2)
            if 4.3 <= d <= 6.6:
                if d > 5.8 or x > 35:
                    cv.px(x, y, c("ibushi", 1))
                elif y < 7:
                    cv.px(x, y, c("ibushi", 6))
                else:
                    cv.px(x, y, c("ibushi", 4))
    # Cross vertical shaft (narrower 5px shaft x=28..33 so 4 quadrant holes pierce cleanly!)
    for y in range(1, 22):
        for x in range(28, 33):
            if x in (28, 32) or y == 1:
                cv.px(x, y, c("ibushi", 0 if x == 32 else 1))
            elif y == 2:
                cv.px(x, y, c("ibushi", 7))  # 3/4 top cap surface
            elif x == 31:
                cv.px(x, y, c("ibushi", 3))  # 3/4 side depth
            else:
                knot = (y % 2 == 0) and (4 <= y <= 19)
                cv.px(x, y, c("ibushi", 3 if knot else 5))
    # Cross horizontal arms (x=22..39, y=8..12)
    for y in range(8, 12):
        for x in range(22, 39):
            if y == 8 and 23 <= x <= 37:
                cv.px(x, y, c("ibushi", 6))  # 3/4 top arm surface!
            elif y == 11 or x in (22, 38):
                cv.px(x, y, c("ibushi", 1))
            elif x == 37:
                cv.px(x, y, c("ibushi", 2))
            elif 29 <= x <= 31 and 9 <= y <= 10:
                cv.px(x, y, c("ibushi", 6 if (x == 29 and y == 9) else 3))
            else:
                cv.px(x, y, c("ibushi", 4 if y > 9 else 5))
    moss_tuft(cv, 24, 21, 2, True)

    # --- 3) Right-Center: Broken Jagged Tablet Monument (x=40..52, y=9..25) ---
    for y in range(9, 26):
        # Diagonal jagged break across top (y=9 at left, y=14 at right)
        jag_top = 9 + (x_dummy := 0)
        for x in range(40, 52):
            top_edge = 9 + (x - 40) // 2 - ((x * 3) % 2)
            if y < top_edge:
                continue
            if x in (40, 51) or y == top_edge:
                cv.px(x, y, c("concrete", 0 if x == 51 else 1))
            elif y <= top_edge + 2:
                cv.px(x, y, c("concrete", 6 if x < 47 else 5))  # 3/4 fractured top plane!
            elif x >= 49:
                cv.px(x, y, c("concrete", 2))  # Right side thickness
            else:
                cv.px(x, y, c("concrete", 3 if (x + y) % 4 == 0 else 4))
    cv.hline(42, 48, 17, c("concrete", 1))
    cv.hline(42, 47, 19, c("concrete", 1))

    # --- 4) Flickering Memorial Wax Candle Cluster & Fallen Leaves ---
    # Offering flat slab on right (x=49..60, y=22..27)
    cv.outline_box(49, 22, 60, 27, c("stone", 4), c("stone", 1), hi=c("stone", 5))
    wax_candle(cv, 18, 25, h=4, lit=True)
    wax_candle(cv, 20, 26, h=2, lit=False)
    wax_candle(cv, 51, 24, h=5, lit=True)
    wax_candle(cv, 54, 25, h=3, lit=True)
    wax_candle(cv, 57, 24, h=4, lit=True)
    gothic_rose(cv, 46, 25, variant=1)

    # Scattered autumn grave leaves
    for lx, ly in ((13, 25), (36, 25), (42, 26), (59, 26)):
        cv.px(lx, ly, c("cha", 4))
        cv.px(lx + 1, ly, c("maple", 2))

    return cv


# ---------------------------------------------------------------------------
# 5. gm-w12-dead-oak-ravens (organic, 4x5 = 64x80)
#    까마귀 두 마리가 앉은 뒤틀린 고목과 앙상한 가지·뿌리
# ---------------------------------------------------------------------------


def draw_bark_limb(
    cv: Canvas,
    pts: list[tuple[int, int, float]],
) -> None:
    """Sculpt a gnarled deadwood bough with top-left sunlit ridge & darkwood underside."""
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        for s in range(steps + 1):
            t = s / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            rad = r0 + (r1 - r0) * t
            ir = int(math.ceil(rad)) + 1
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    d = math.sqrt(dx * dx + dy * dy)
                    if d > rad:
                        continue
                    px_x, px_y = int(round(cx + dx)), int(round(cy + dy))
                    if d > rad - 0.85:
                        cv.px(px_x, px_y, c("darkwood", 0 if dy >= 0 else 1))
                    elif dx + dy < -rad * 0.35:
                        # Top-left weathered bleached deadwood highlight
                        cv.px(px_x, px_y, c("stone", 3) if rad >= 2.2 else c("wood", 4))
                    elif dx + dy < rad * 0.25:
                        furrow = (px_x + px_y * 2) % 5 == 0
                        cv.px(px_x, px_y, c("darkwood", 2) if furrow else c("wood", 3))
                    else:
                        cv.px(px_x, px_y, c("darkwood", 2 if (px_x + px_y) % 3 else 1))


def draw_raven(cv: Canvas, x: int, y: int, facing: int = 1) -> None:
    """Crisp 11x9 glossy blue-black raven perched cleanly above branch (`facing`: 1=right, -1=left)."""
    def rx(dx: int) -> int:
        return x + dx * facing

    # Fanned tail feathers extending down-back
    for ty in range(3, 8):
        cv.px(rx(-5), y + ty, c("kuro", 0))
        cv.px(rx(-4), y + ty - 1, c("kuro", 2))
        cv.px(rx(-3), y + ty - 2, c("navy", 2))
    # Plump corvid body & folded wing
    for dy in range(0, 5):
        for dx in range(-3, 3):
            cv.px(rx(dx), y + dy, c("kuro", 0 if dy == 4 else 1))
    # Crisp 3/4 glossy blue-slate feather sheen on top-back & wing!
    cv.px(rx(-2), y, c("tile", 4))
    cv.px(rx(-1), y, c("tile", 5))
    cv.px(rx(0), y, c("navy", 4))
    cv.px(rx(-2), y + 1, c("navy", 4))
    cv.px(rx(-1), y + 1, c("navy", 3))
    cv.px(rx(0), y + 1, c("kuro", 3))
    cv.px(rx(-1), y + 2, c("tile", 3))
    # Raised head & neck silhouetted cleanly in open air
    for dy in range(-3, 1):
        for dx in range(1, 4):
            cv.px(rx(dx), y + dy, c("kuro", 1))
    cv.px(rx(1), y - 3, c("tile", 5))  # Glossy crown highlight
    cv.px(rx(2), y - 3, c("navy", 4))
    # Glinting crimson/amber eye
    cv.px(rx(2), y - 2, c("orange", 5))
    # Heavy curved golden-horn corvid beak
    cv.px(rx(4), y - 2, c("yellow", 4))
    cv.px(rx(5), y - 2, c("yellow", 3))
    cv.px(rx(4), y - 1, c("straw", 2))
    # Bright claws gripping sunlit branch top
    cv.px(rx(0), y + 5, c("yellow", 4))
    cv.px(rx(2), y + 5, c("yellow", 3))


def make_dead_oak_ravens() -> Canvas:
    cv = Canvas(4, 5)

    # Scalloped Keyaki-style ground contact shadow at base (x=9..56, y=67..78)
    shadow_ellipse(cv, 32.5, 72.0, 22.0, 5.5)

    # Half-buried tilted grave marker clutched by roots on right (x=42..51, y=61..72)
    for y in range(61, 72):
        arch = max(0, 3 - (y - 61))
        for x in range(42 + arch, 51 - arch):
            if x in (42 + arch, 50 - arch) or y == 61:
                cv.px(x, y, c("stone", 0))
            elif y == 62:
                cv.px(x, y, c("stone", 5))
            else:
                cv.px(x, y, c("stone", 3 if x < 48 else 2))

    # --- Gnarled Trunk & Clawed Root Flare (y=32..75) ---
    # Main twisted S-trunk
    draw_bark_limb(cv, [(31, 66, 6.8), (33, 54, 5.8), (30, 42, 5.2), (31, 33, 4.6)])

    # Five sprawling buttress roots gripping the ground
    draw_bark_limb(cv, [(28, 64, 3.4), (20, 69, 2.2), (12, 72, 1.2)])
    draw_bark_limb(cv, [(29, 66, 3.0), (24, 72, 2.0), (19, 75, 1.1)])
    draw_bark_limb(cv, [(33, 66, 3.2), (33, 73, 2.1), (35, 76, 1.1)])
    draw_bark_limb(cv, [(36, 64, 3.5), (43, 69, 2.3), (52, 72, 1.2)])
    draw_bark_limb(cv, [(35, 66, 2.6), (41, 73, 1.8), (45, 75, 1.0)])

    # Spooky dark hollow cavity mid-trunk (x=28..35, y=46..56)
    for y in range(46, 56):
        hw = 3 if 48 <= y <= 53 else 2
        for x in range(32 - hw, 32 + hw):
            cv.px(x, y, c("ink", 0))
        cv.px(32 - hw - 1, y, c("wood", 4))  # Rim highlight
        cv.px(32 + hw, y, c("darkwood", 0))
    # Bracket shelf fungi on trunk
    cv.hline(25, 28, 52, c("straw", 4))
    cv.hline(25, 28, 53, c("cha", 3))
    cv.hline(36, 39, 58, c("straw", 3))

    # --- Sprawling Multi-Tiered Skeletal Boughs & Twigs (y=4..40) ---
    # Left heavy bough (horizontal sunlit perch at x=9..18, y=20 for Raven 1!)
    draw_bark_limb(cv, [(29, 35, 3.8), (22, 26, 2.8), (16, 21, 2.2), (8, 20, 1.5), (3, 17, 0.9)])
    draw_bark_limb(cv, [(24, 28, 2.0), (21, 15, 1.4), (17, 6, 0.8)])
    draw_bark_limb(cv, [(16, 22, 1.6), (9, 28, 1.1), (4, 32, 0.7)])

    # Central crooked crown boughs
    draw_bark_limb(cv, [(31, 33, 3.4), (29, 20, 2.4), (26, 10, 1.5), (23, 4, 0.8)])
    draw_bark_limb(cv, [(29, 20, 2.0), (34, 10, 1.5), (37, 4, 0.8)])

    # Upper-right & sweeping right boughs (clear open-air perch at x=47..56, y=31 for Raven 2!)
    draw_bark_limb(cv, [(33, 34, 3.8), (40, 23, 2.6), (45, 13, 1.7), (51, 6, 1.0)])
    draw_bark_limb(cv, [(40, 23, 1.8), (37, 13, 1.2)])
    draw_bark_limb(cv, [(34, 36, 3.2), (43, 32, 2.3), (53, 31, 1.8), (60, 29, 1.1)])
    draw_bark_limb(cv, [(45, 32, 1.5), (52, 38, 1.0), (58, 41, 0.7)])

    # Fine crooked dead twig spurs (kept clear of the two raven perches!)
    twigs = [
        (17, 6, 12, 4),
        (26, 10, 21, 8),
        (34, 10, 39, 7),
        (45, 13, 53, 12),
        (51, 6, 56, 5),
        (9, 28, 5, 25),
        (20, 34, 13, 36),
        (13, 36, 9, 40),
        (39, 39, 45, 42),
    ]
    for x0, y0, x1, y1 in twigs:
        draw_line(cv, x0, y0, x1, y1, c("darkwood", 2), thick=1)
        cv.px(x1, y1, c("wood", 3))

    # Hanging tattered moss wisps & sparse dead russet leaf pockets
    moss_hangs = [(7, 22, 4), (25, 22, 4), (40, 25, 4), (55, 33, 4), (14, 37, 3)]
    for hx, hy, hl in moss_hangs:
        for dy in range(hl):
            cv.px(hx, hy + dy, c("moss", 2 if dy < 2 else 1))
        cv.px(hx + 1, hy, c("cha", 2))
        cv.px(hx - 1, hy + 1, c("cha", 3))

    # --- Two Perched Black Ravens (silhouetted cleanly against open sky above sunlit limbs!) ---
    draw_raven(cv, 12, 14, facing=1)   # Perched cleanly on left limb (y=20) looking right
    draw_raven(cv, 51, 25, facing=-1)  # Perched cleanly on right limb (y=31) looking left

    # Moss & fallen leaves around roots
    for mx, my in ((23, 68), (30, 70), (38, 68), (44, 70)):
        moss_tuft(cv, mx, my, 2, True)
    for lx, ly in ((15, 74), (27, 75), (49, 74)):
        cv.px(lx, ly, c("cha", 4))

    return cv


# ---------------------------------------------------------------------------
# 6. gm-w12-hearse-carriage (vehicle, 5x3 = 80x48)
#    검은 휘장과 황동 등불이 달린 빅토리아풍 영구 마차 (3/4 측면+윗면)
# ---------------------------------------------------------------------------


def draw_spoked_wheel(cv: Canvas, cx: int, cy: int, r: int) -> None:
    """Crisp Victorian carriage spoked wheel with iron tire, crimson rim, & brass hub."""
    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            d = math.sqrt((x - cx) ** 2 + (y - cy) ** 2)
            if r - 0.8 <= d <= r + 0.55:
                # Outer iron tire & inner crimson felloe
                cv.px(x, y, c("kuro", 0) if d > r - 0.1 else c("maple", 2 if y > cy else 3))
            elif d <= 1.7:
                cv.px(x, y, c("yellow", 4 if (x <= cx and y <= cy) else 2))
    # 8 radial spokes
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg)
        for step in range(2, r):
            sx = int(round(cx + math.cos(rad) * step))
            sy = int(round(cy + math.sin(rad) * step))
            cv.px(sx, sy, c("wood", 3 if sy < cy else 2))


def make_hearse_carriage() -> Canvas:
    cv = Canvas(5, 3)

    # Solid 3/4 vehicle ground contact shadow (x=5..75, y=41..47)
    shadow_band(cv, 5, 41, 75, 47, chamfer=2)

    # Undercarriage axle beam & curved iron leaf springs (visible before foreground wheels)
    cv.rect(14, 34, 62, 37, c("kuro", 1))
    # Leaf springs under rear & front
    for sx in range(13, 28):
        sy = 35 + int(abs(sx - 20) < 5)
        cv.px(sx, sy, c("steel", 2))
    for sx in range(51, 64):
        sy = 36 + int(abs(sx - 57) < 4)
        cv.px(sx, sy, c("steel", 2))

    # Far-side recessed back wheels (peeking 2px offset for 3/4 depth!)
    draw_spoked_wheel(cv, 23, 35, 7)
    draw_spoked_wheel(cv, 59, 36, 6)

    # --- Main Victorian Glass-Sided Hearse Cabin (x=7..52, y=6..35) ---
    # 1) Clear 3/4 Lacquered Roof Top Plane (x=7..51, y=7..16 — ~32% of cabin height!)
    for y in range(7, 17):
        inset = 2 if y in (7, 8) else (1 if y == 9 else 0)
        for x in range(7 + inset, 52 - inset):
            if y == 7 or x in (7 + inset, 51 - inset):
                cv.px(x, y, c("kuro", 0))
            elif y == 16:
                cv.px(x, y, c("yellow", 3))  # Gold cornice moulding line!
            elif y <= 10:
                cv.px(x, y, c("kuro", 4 if (x + y) % 6 != 0 else 5))  # Sunlit top-back roof
            elif y <= 14:
                cv.px(x, y, c("kuro", 3 if x < 42 else 2))
            else:
                cv.px(x, y, c("kuro", 1))

    # Ornate brass rooftop gallery rail & 6 Gothic urn finials (y=3..9)
    cv.hline(9, 49, 6, c("yellow", 3))
    for fx, fy in ((8, 4), (29, 3), (49, 4), (10, 9), (30, 9), (48, 9)):
        cv.vline(fx, fy, fy + 4, c("kuro", 1))
        cv.px(fx, fy, c("yellow", 4))
        cv.px(fx, fy + 1, c("yellow", 3))

    # 2) Glass Viewing Gallery + Mahogany Coffin Inside + Velvet Swag Curtains (y=17..30)
    cv.rect(7, 17, 52, 31, c("glass", 1))
    # Visible polished mahogany coffin resting inside on the bier (x=13..45, y=23..29)
    cv.rect(13, 24, 45, 29, c("brick", 2))
    cv.hline(14, 44, 24, c("wood", 5))  # 3/4 top lid of coffin inside hearse!
    cv.hline(18, 38, 25, c("yellow", 4))  # Brass cross/strip on coffin lid
    cv.vline(26, 24, 27, c("yellow", 4))

    # Diagonal glass sky reflections across the 3 arched window bays
    for bx in (11, 25, 39):
        for d in range(7):
            cv.px(bx + d, 25 - d, c("glass", 5))
            cv.px(bx + d + 1, 25 - d, c("glass", 4))

    # Scalloped crimson-black velvet funeral draperies hanging at top of each bay
    for bay_x0, bay_x1 in ((10, 21), (23, 35), (37, 49)):
        mid_x = (bay_x0 + bay_x1) / 2.0
        for x in range(bay_x0, bay_x1):
            drop = int(4.2 - abs(x - mid_x) * 0.45)
            for dy in range(max(1, drop)):
                cv.px(x, 17 + dy, c("maple", 2 if dy < drop - 1 else 1))
            # Gold fringe tassel at curtain hem
            if x % 2 == 0:
                cv.px(x, 17 + max(1, drop), c("yellow", 3))

    # Carved fluted ebony pillars framing the 3 glass bays (x=7..10, 21..23, 35..37, 49..52)
    for px0, pw in ((7, 3), (21, 2), (35, 2), (49, 3)):
        cv.rect(px0, 17, px0 + pw, 31, c("kuro", 1))
        cv.vline(px0, 17, 31, c("kuro", 3))
        cv.px(px0, 17, c("yellow", 3))

    # 3) Lower Lacquered Body Panel with Gold Filigree Trim (x=6..53, y=30..35)
    cv.outline_box(6, 30, 53, 35, c("kuro", 2), c("kuro", 0), hi=c("kuro", 3))
    cv.hline(8, 51, 32, c("yellow", 2))
    # Rear ornate step & iron scroll bumper (x=3..7, y=31..37)
    cv.rect(3, 33, 7, 36, c("steel", 2))
    cv.hline(3, 7, 33, c("steel", 4))

    # --- Front Elevated Coachman's Box, Footboard, & Hitch Shafts (x=52..78, y=15..38) ---
    # Tufted dark leather driver's seat with 3/4 cushion top (x=52..63, y=17..29)
    cv.outline_box(52, 20, 63, 32, c("kuro", 1), c("kuro", 0), hi=c("kuro", 3))
    # Crimson leather seat cushion 3/4 top plane
    cv.rect(53, 18, 62, 22, c("maple", 2))
    cv.hline(53, 61, 18, c("red", 3))
    # Iron armrest scroll
    cv.hline(53, 60, 16, c("steel", 3))
    cv.vline(53, 16, 20, c("steel", 3))
    # Sloped iron footboard & curved front splash-guard (x=62..70, y=24..34)
    draw_line(cv, 62, 31, 68, 26, c("kuro", 2), thick=2)
    draw_line(cv, 68, 26, 69, 22, c("steel", 3), thick=1)

    # Two foreshortened 3/4 horse hitch shafts extending right (x=65..78, y=30..36)
    draw_line(cv, 64, 31, 76, 29, c("darkwood", 4), thick=1)  # Far shaft
    draw_line(cv, 64, 34, 78, 32, c("cedar", 4), thick=1)     # Near shaft top
    draw_line(cv, 64, 35, 78, 33, c("darkwood", 1), thick=1)  # Near shaft underside
    cv.px(76, 29, c("yellow", 3))
    cv.px(78, 32, c("yellow", 4))

    # --- Ornate Glowing Brass Carriage Lantern (x=49..55, y=13..23) ---
    cv.px(52, 12, c("yellow", 4))
    cv.hline(50, 55, 13, c("yellow", 3))
    cv.hline(49, 56, 14, c("kuro", 1))
    cv.rect(50, 15, 55, 20, c("yellow", 5))
    cv.rect(51, 16, 54, 19, c("cream", 6))  # Bright gaslight core
    cv.px(50, 19, c("orange", 4))
    cv.px(54, 19, c("orange", 4))
    cv.hline(50, 55, 20, c("kuro", 1))
    cv.px(52, 21, c("yellow", 3))

    # --- Foreground Spoked Carriage Wheels (drawn crisp in front!) ---
    draw_spoked_wheel(cv, 19, 36, 8)
    draw_spoked_wheel(cv, 57, 38, 6)

    return cv


# ---------------------------------------------------------------------------
# 7. gm-w12-gas-streetlamp (prop, 1x3 = 16x48)
#    창백한 청록/호박 가스등이 켜진 주철 가로등
# ---------------------------------------------------------------------------


def make_gas_streetlamp() -> Canvas:
    cv = Canvas(1, 3)

    # Ground contact shadow
    shadow_ellipse(cv, 8.5, 44.5, 5.5, 2.5)

    # --- Moulded Cast-Iron Octagonal Plinth Base (x=3..13, y=35..45) ---
    cv.outline_box(3, 41, 13, 45, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
    cv.outline_box(4, 37, 12, 42, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
    # Fluted bell collar (y=34..38)
    cv.hline(5, 11, 35, c("steel", 5))  # 3/4 collar ring highlight
    cv.hline(5, 11, 36, c("kuro", 2))
    moss_tuft(cv, 4, 42, 2, True)
    cv.px(11, 43, c("moss", 2))

    # --- Slender Fluted Iron Post & Ladder Crossbar (x=6..10, y=16..35) ---
    for y in range(16, 35):
        cv.px(6, y, c("kuro", 0))
        cv.px(7, y, c("steel", 4 if y % 4 != 0 else 5))
        cv.px(8, y, c("kuro", 2))
        cv.px(9, y, c("kuro", 0))
    # Decorative mid-post ring
    cv.hline(5, 11, 26, c("steel", 4))
    cv.hline(5, 11, 27, c("kuro", 1))
    # Lamplighter's scrolling crossbar (x=2..14, y=18..20)
    cv.hline(2, 14, 18, c("steel", 4))
    cv.hline(3, 13, 19, c("kuro", 1))
    cv.px(2, 19, c("steel", 5))
    cv.px(13, 19, c("steel", 3))

    # --- Victorian 6-Sided Gas Lantern Head (x=3..13, y=1..16) ---
    # Top finial spike
    cv.px(7, 1, c("steel", 5))
    cv.rect(7, 2, 9, 4, c("kuro", 2))
    # Sloped 3/4 verdigris-iron cupola hood (y=4..8)
    cv.hline(5, 11, 4, c("midori", 4))
    cv.hline(4, 12, 5, c("midori", 3))
    cv.hline(3, 13, 6, c("kuro", 3))
    cv.px(4, 6, c("midori", 5))  # Top-left 3/4 roof facet highlight
    cv.px(5, 6, c("steel", 5))
    cv.hline(2, 14, 7, c("kuro", 0))

    # Tapered glowing cyan-teal glass cage with warm amber gas mantle core (y=8..15)
    for y in range(8, 15):
        inset = 1 if y >= 12 else 0
        lx, rx = 3 + inset, 13 - inset
        for x in range(lx, rx):
            if x in (lx, rx - 1):
                cv.px(x, y, c("kuro", 0))  # Iron corner ribs
            elif y in (10, 11, 12) and x in (7, 8):
                # Warm flickering amber/white gas mantle core!
                cv.px(x, y, c("cream", 6) if y == 11 and x == 7 else c("yellow", 5))
            elif y == 13 and x in (7, 8):
                cv.px(x, y, c("orange", 4))
            elif x <= 6 and y <= 10:
                cv.px(x, y, c("glass", 6))  # Pale cyan-white top-left glow
            else:
                cv.px(x, y, c("teal", 4 if (x + y) % 2 == 0 else 5))
    # Central iron mullion bar
    cv.px(8, 8, c("kuro", 1))
    cv.px(8, 14, c("kuro", 1))
    # Lantern bottom cup collar
    cv.hline(5, 11, 15, c("steel", 3))
    cv.hline(5, 11, 16, c("kuro", 0))

    return cv


# ---------------------------------------------------------------------------
# 8. gm-w12-stone-iron-fence-v (structure, 1x4 = 16x64)
#    석조 기단 위 주철 창살 세로 담장
# ---------------------------------------------------------------------------


def make_stone_iron_fence_v() -> Canvas:
    cv = Canvas(1, 4)

    # Right & bottom opaque contact shadow along the vertical wall
    shadow_band(cv, 11, 8, 15, 63, chamfer=1)
    shadow_band(cv, 4, 59, 15, 64, chamfer=1)

    # --- North Terminal Stone Pier (x=3..13, y=1..16) ---
    # 3/4 pyramidal stone cap (y=2..7)
    cv.px(7, 1, c("steel", 5))
    cv.px(8, 1, c("kuro", 2))
    cv.outline_box(3, 3, 13, 8, c("stone", 5), c("stone", 1), hi=c("stone", 6), sh=c("stone", 3))
    # Ashlar pier shaft (y=8..16)
    ashlar_stone_fill(cv, 4, 8, 12, 16, ramp="stone", base_i=3, mortar_i=1, hi_i=4, row_h=4, bw=6)
    cv.vline(3, 8, 16, c("stone", 0))
    cv.vline(12, 8, 16, c("stone", 0))
    moss_tuft(cv, 4, 5, 1, True)

    # --- Continuous Cut-Stone Plinth Wall Running North-South (x=4..12, y=14..47) ---
    for y in range(14, 47):
        cv.px(4, y, c("stone", 0))
        cv.px(5, y, c("stone", 5 if y % 6 != 0 else 3))  # 3/4 sunlit coping left edge
        cv.px(6, y, c("stone", 4 if y % 6 != 0 else 2))  # 3/4 horizontal coping top!
        cv.px(7, y, c("stone", 4))
        cv.px(8, y, c("stone", 4 if y % 6 != 0 else 2))
        cv.px(9, y, c("stone", 3))
        cv.px(10, y, c("stone", 2 if y % 4 != 0 else 1))  # Right vertical stone face
        cv.px(11, y, c("stone", 0))

    # --- Wrought-Iron Spearhead Railing Spine (x=5..10, y=9..45) ---
    # Continuous dark wrought-iron rails
    cv.vline(6, 11, 45, c("kuro", 2))
    cv.vline(7, 11, 45, c("kuro", 0))
    # Staggered vertical fleur-de-lis spear pickets projecting cleanly to left/top of coping!
    for py in range(11, 44, 5):
        # Sharp glinting spearhead
        cv.px(6, py - 2, c("steel", 6))
        cv.px(5, py - 1, c("steel", 4))
        cv.px(6, py - 1, c("steel", 5))
        cv.px(7, py - 1, c("kuro", 1))
        # Dark wrought-iron bar + cast shadow across pale stone coping
        cv.vline(6, py, py + 4, c("steel", 2))
        cv.vline(7, py, py + 4, c("kuro", 0))
        cv.hline(8, 10, py + 3, c("stone", 1))

    # Thorny rose vine weaving around mid-railing (y=24..34)
    for vy in range(24, 34):
        vx = 6 + (vy % 3)
        cv.px(vx, vy, c("moss", 2 if vy % 2 else 3))
    gothic_rose(cv, 7, 28, variant=0)

    # --- South Foreground Terminal Stone Pier (x=2..14, y=44..62) ---
    # Overhanging 3/4 stone capstone slab (x=2..14, y=44..50)
    cv.outline_box(2, 44, 14, 50, c("stone", 5), c("stone", 0), hi=c("stone", 6), sh=c("stone", 3))
    # Small wrought-iron finial orb on south capstone
    cv.rect(7, 42, 9, 45, c("kuro", 2))
    cv.px(7, 42, c("steel", 5))
    # South pier front face with carved Gothic pointed arch recess (y=50..62)
    ashlar_stone_fill(cv, 3, 50, 13, 62, ramp="stone", base_i=3, mortar_i=1, hi_i=4, row_h=4, bw=6)
    cv.vline(3, 50, 62, c("stone", 0))
    cv.vline(12, 50, 62, c("stone", 0))
    cv.hline(3, 13, 61, c("stone", 0))
    gothic_arch_recess(cv, 5, 52, 11, 60, "stone", deep_i=0, mid_i=1, rim_i=4)
    moss_tuft(cv, 4, 59, 2, True)
    moss_tuft(cv, 9, 46, 1, False)

    return cv


# ---------------------------------------------------------------------------
# 9. gm-w12-thorny-rose-hedge (organic, 3x2 = 48x32)
#    검붉은 장미가 핀 가시 덩굴 생울타리
# ---------------------------------------------------------------------------


def make_thorny_rose_hedge() -> Canvas:
    cv = Canvas(3, 2)

    # Ground contact shadow
    shadow_band(cv, 3, 26, 46, 31, chamfer=2)

    # Low weathered stone garden border curb at base (x=3..45, y=24..29)
    ashlar_stone_fill(cv, 3, 24, 45, 29, ramp="stone", base_i=3, mortar_i=1, hi_i=5, row_h=3, bw=8)
    cv.hline(3, 45, 28, c("stone", 0))
    cv.vline(3, 24, 29, c("stone", 0))
    cv.vline(44, 24, 29, c("stone", 0))

    # --- Multi-Lobed Clustered Briar Hedge (x=2..46, y=3..26) ---
    # Deep interior briar silhouette (jagged multi-lobe clusters, never a smooth capsule!)
    lobes = [
        (9, 14, 7, 8),
        (17, 12, 8, 9),
        (25, 13, 8, 9),
        (33, 12, 8, 9),
        (40, 15, 6, 8),
        (12, 19, 9, 6),
        (24, 19, 10, 6),
        (36, 19, 9, 6),
    ]
    for lcx, lcy, lrx, lry in lobes:
        cv.ellipse_fill(lcx, lcy, lrx, lry, c("foliage", 0))

    # Sculpted overlapping 3-5px jagged leaf clusters:
    # 3/4 Top sunlit crown clusters (y=4..14) vs deeper front face leaf pockets (y=14..24)
    tufts = [
        # Sunlit top-left / crown tufts
        (8, 9, 4, 3, "midori", 4),
        (15, 7, 5, 3, "foliage", 4),
        (22, 8, 5, 3, "midori", 4),
        (29, 7, 5, 3, "foliage", 4),
        (36, 8, 4, 3, "midori", 4),
        (12, 11, 5, 3, "foliage", 3),
        (20, 11, 5, 3, "midori", 3),
        (28, 11, 5, 3, "foliage", 3),
        (35, 11, 5, 3, "midori", 3),
        (41, 11, 4, 3, "foliage", 3),
        # Mid-front dense briar pockets
        (7, 16, 4, 4, "foliage", 2),
        (14, 16, 5, 4, "midori", 2),
        (22, 17, 5, 4, "foliage", 2),
        (30, 16, 5, 4, "midori", 2),
        (38, 17, 5, 4, "foliage", 2),
        # Lower front shadowed recesses above stone curb
        (10, 21, 5, 3, "foliage", 1),
        (19, 21, 5, 3, "midori", 1),
        (28, 21, 5, 3, "foliage", 1),
        (37, 21, 5, 3, "midori", 1),
    ]
    for tcx, tcy, trx, try_, tramp, ti in tufts:
        cv.ellipse_fill(tcx, tcy, trx, try_, c(tramp, ti))
        # Crisp 2px serrated leaf tips on upper-left of each tuft
        cv.rect(tcx - 2, tcy - try_, tcx, tcy - try_ + 1, c(tramp, min(len(RAMPS[tramp]) - 1, ti + 1)))

    # Gnarled woody briar stems & sharp pale thorns weaving across front & edges
    vines = [
        (5, 23, 12, 15),
        (12, 15, 19, 19),
        (18, 24, 25, 14),
        (25, 14, 33, 21),
        (34, 24, 41, 14),
    ]
    for vx0, vy0, vx1, vy1 in vines:
        draw_line(cv, vx0, vy0, vx1, vy1, c("darkwood", 3), thick=1)
        # Sharp pale 1px thorns sticking out!
        mx, my = (vx0 + vx1) // 2, (vy0 + vy1) // 2
        cv.px(mx - 1, my - 1, c("cedar", 5))
        cv.px(vx1 + 1, vy1, c("cedar", 4))

    # Jagged protruding thorn twigs along top/side silhouette
    for tx, ty in ((4, 11), (13, 4), (25, 4), (34, 4), (44, 12), (2, 17), (45, 18)):
        cv.px(tx, ty, c("darkwood", 3))
        cv.px(tx + (1 if tx < 24 else -1), ty + 1, c("cedar", 4))

    # --- 10 Blooming Blood-Crimson & Burgundy Gothic Roses ---
    roses = [
        (9, 10, 0),
        (16, 8, 1),
        (24, 10, 2),
        (32, 8, 0),
        (39, 11, 1),
        (7, 18, 2),
        (15, 16, 0),
        (22, 19, 1),
        (30, 16, 0),
        (38, 19, 2),
    ]
    for rx, ry, rv in roses:
        gothic_rose(cv, rx, ry, variant=rv)

    # Fallen crimson rose petals on the stone curb
    cv.px(13, 26, c("red", 3))
    cv.px(14, 26, c("maple", 2))
    cv.px(31, 25, c("red", 2))
    moss_tuft(cv, 21, 25, 2, True)

    return cv


# ---------------------------------------------------------------------------
# 10. gm-w12-courtyard-well-cursed (structure, 3x3 = 48x48)
#     쇠사슬로 봉인된 저택 뒷마당 이끼 돌우물
# ---------------------------------------------------------------------------


def make_courtyard_well_cursed() -> Canvas:
    cv = Canvas(3, 3)

    # Ground contact shadow
    shadow_ellipse(cv, 25.0, 39.5, 19.5, 7.0)

    # Circular courtyard flagstone apron ring (x=5..43, y=32..45)
    for y in range(32, 46):
        for x in range(5, 44):
            d = ((x - 24.0) / 18.5) ** 2 + ((y - 38.5) / 6.5) ** 2
            if d > 1.0:
                continue
            if d > 0.85 or y == 45:
                cv.px(x, y, c("pavement", 0))
            elif (x + y * 2) % 7 == 0:
                cv.px(x, y, c("moss", 2))
            else:
                cv.px(x, y, c("pavement", 3 if x < 26 else 2))

    # --- Cylindrical Stone Masonry Well Wall (x=9..39, y=25..42) ---
    for y in range(26, 43):
        bot_curve = int(round(3.5 * math.sqrt(max(0.0, 1.0 - ((x_mid := 0) / 15.0) ** 2))))
        row = (y - 26) // 4
        off = 3 if (row % 2 == 1) else 0
        for x in range(9, 39):
            nx = (x - 24.0) / 15.0
            if abs(nx) > 1.0:
                continue
            max_y = 38 + int(round(4.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if y > max_y:
                continue
            if x in (9, 38) or y == max_y:
                cv.px(x, y, c("stone", 0))
            elif (y - 26) % 4 == 3 or ((x + off) % 6 == 0):
                cv.px(x, y, c("stone", 1))
            elif nx < -0.25:
                cv.px(x, y, c("stone", 4 if row < 3 else 3))
            elif nx < 0.35:
                cv.px(x, y, c("stone", 3))
            else:
                cv.px(x, y, c("stone", 2 if nx < 0.7 else 1))

    # --- 3/4 Elliptical Stone Coping Rim & Cursed Plank Seal (y=20..31) ---
    wcx, wcy = 24.0, 25.5
    orx, ory = 15.5, 5.5
    irx, iry = 11.2, 3.6
    for y in range(19, 32):
        for x in range(8, 40):
            do = ((x - wcx) / orx) ** 2 + ((y - wcy) / ory) ** 2
            if do > 1.0:
                continue
            di = ((x - wcx) / irx) ** 2 + ((y - wcy) / iry) ** 2
            if di > 1.0:
                # Cut wedge-stone coping ring
                ang_joint = int((math.atan2(y - wcy, x - wcx) + math.pi) * 4.5)
                if do > 0.80:
                    cv.px(x, y, c("stone", 0 if y > wcy else 1))
                elif (x + y) % 9 == 0 and ang_joint % 2 == 0:
                    cv.px(x, y, c("stone", 2))
                elif y < wcy and x < 28:
                    cv.px(x, y, c("stone", 6 if x < 22 else 5))
                else:
                    cv.px(x, y, c("stone", 4 if x < 28 else 3))
            else:
                # Heavy weathered wooden plank cover with glowing cursed cyan-teal fissures!
                if y in (25, 26) or x in (20, 27) and 24 <= y <= 27:
                    cv.px(x, y, c("glass", 6) if (x == 24 and y == 25) else c("teal", 4))
                else:
                    plank = (y - 22) % 3
                    cv.px(x, y, c("darkwood", 2 if plank == 0 else 3))

    # Heavy Wrought-Iron Chains Crossing in X Over Well Mouth + Front Padlock!
    draw_line(cv, 12, 23, 35, 28, c("steel", 4), thick=1)
    draw_line(cv, 12, 24, 35, 29, c("kuro", 0), thick=1)
    draw_line(cv, 12, 28, 35, 23, c("steel", 5), thick=1)
    draw_line(cv, 12, 29, 35, 24, c("kuro", 1), thick=1)
    # Chain hanging down front stone wall to heavy iron & brass padlock (x=22..27, y=29..37)
    cv.vline(23, 28, 33, c("steel", 4))
    cv.vline(24, 28, 33, c("kuro", 0))
    # Shackle & lock body
    cv.hline(23, 26, 32, c("steel", 5))
    cv.outline_box(22, 33, 27, 38, c("steel", 3), c("kuro", 0), hi=c("steel", 5))
    cv.px(24, 35, c("yellow", 4))  # Brass keyhole!

    # Eerie ghostly cyan wisp motes rising from cursed seal
    cv.px(19, 20, c("teal", 5))
    cv.px(28, 19, c("glass", 6))
    cv.px(23, 18, c("teal", 4))

    # --- Overhead Timber Posts, Chain Windlass, & Steep Gothic Slate Hood (y=1..27) ---
    # Left & right timber posts (x=10..13 and x=35..38, y=12..26)
    for px0 in (10, 35):
        cv.rect(px0, 12, px0 + 3, 26, c("darkwood", 3))
        cv.vline(px0, 12, 26, c("wood", 4))
        cv.vline(px0 + 2, 12, 26, c("darkwood", 0))
    # Horizontal windlass log wrapped in iron chain (x=13..35, y=15..18)
    cv.rect(13, 15, 35, 18, c("wood", 3))
    cv.hline(13, 35, 15, c("wood", 5))
    cv.hline(13, 35, 17, c("darkwood", 1))
    # Coiled iron chain in middle of windlass + dangling broken hook
    for cx_x in range(21, 28):
        cv.vline(cx_x, 14, 18, c("steel", 4 if cx_x % 2 == 0 else 1))
    cv.vline(25, 18, 22, c("steel", 3))
    # Iron crank handle on right post (x=38..42, y=15..20)
    cv.hline(38, 41, 16, c("steel", 4))
    cv.vline(40, 16, 20, c("steel", 3))
    cv.hline(40, 43, 19, c("wood", 4))

    # Steep Gothic pitched slate rooflet (x=7..41, y=2..14)
    for y in range(3, 14):
        half = 4 + int((y - 3) * 1.35)
        lx, rx = 24 - half, 24 + half
        for x in range(lx, rx):
            if x in (lx, rx - 1) or y == 13:
                cv.px(x, y, c("kuro", 0))
            elif y == 3:
                cv.px(x, y, c("kawara", 6))  # Ridge cap highlight
            else:
                # Shingle courses: left slope sunlit, right slope shaded
                ry = (y - 4) % 3
                rx_mod = (x + (y // 3) * 2) % 4
                if x < 24:
                    col_i = 5 if ry == 0 else (2 if rx_mod == 0 else 4)
                elif x == 24:
                    col_i = 5
                else:
                    col_i = 3 if ry == 0 else (1 if rx_mod == 0 else 2)
                cv.px(x, y, c("kawara", col_i))
    # Gothic iron ridge finial at peak
    cv.vline(24, 1, 4, c("steel", 5))
    cv.hline(23, 26, 2, c("kuro", 2))

    # Moss across roof eaves, stone rim, and well base
    for mx, my, br in ((14, 11, True), (12, 23, True), (33, 27, False), (14, 38, True), (31, 40, False)):
        moss_tuft(cv, mx, my, 2, br)

    return cv


# ---------------------------------------------------------------------------
# 11. gm-w12-gargoyle-plinth (prop, 2x3 = 32x48)
#     날개 달린 석조 가고일 수호상 좌대
# ---------------------------------------------------------------------------


def make_gargoyle_plinth() -> Canvas:
    cv = Canvas(2, 3)

    # Ground contact shadow
    shadow_band(cv, 5, 41, 30, 47, chamfer=2)

    # --- Moulded Gothic Limestone Pedestal (x=4..28, y=22..45) ---
    # Stepped base plinth (x=4..28, y=39..45)
    cv.outline_box(4, 39, 28, 45, c("stone", 3), c("stone", 0), hi=c("stone", 5), sh=c("stone", 1))
    # Pedestal shaft (x=6..26, y=26..40)
    ashlar_stone_fill(cv, 6, 26, 26, 40, ramp="stone", base_i=3, mortar_i=1, hi_i=4, row_h=4, bw=6)
    cv.vline(6, 26, 40, c("stone", 0))
    cv.vline(25, 26, 40, c("stone", 0))
    cv.vline(24, 27, 39, c("stone", 1))  # Right 3/4 depth shadow
    # Carved Gothic pointed arch panel on pedestal front
    gothic_arch_recess(cv, 9, 28, 22, 38, "stone", deep_i=0, mid_i=1, rim_i=4)
    # Carved stone diamond boss inside arch
    cv.rect(14, 32, 17, 35, c("stone", 3))
    cv.px(15, 32, c("stone", 5))

    # Overhanging 3/4 Cornice Slab (x=4..28, y=21..27 — crisp horizontal top plane!)
    cv.rect(5, 21, 27, 25, c("stone", 5))
    cv.rect(6, 22, 22, 24, c("stone", 6))
    cv.hline(5, 27, 21, c("stone", 2))
    cv.hline(4, 28, 25, c("stone", 4))
    cv.hline(4, 28, 26, c("stone", 0))
    cv.vline(4, 22, 26, c("stone", 0))
    cv.vline(27, 22, 26, c("stone", 0))

    # --- Perched Winged Stone Gargoyle Guardian (x=2..30, y=2..24) ---
    # 1) Raised bat-like carved stone wings (left x=2..12, right x=20..30, y=2..19)
    for side in (-1, 1):
        is_left = side == -1
        for dx in range(4, 15):
            x = 16 + side * dx
            top_y = max(2, 10 - (dx - 3)) if dx <= 11 else 2 + (dx - 11) * 2
            # Scalloped lower bat-wing membrane edge
            scallop = 2 if dx in (7, 11) else 0
            bot_y = 19 - (dx - 4) // 3 - scallop
            if top_y >= bot_y:
                continue
            for y in range(top_y, bot_y):
                if y == top_y:
                    cv.px(x, y, c("concrete", 6 if is_left else 4))
                elif y == bot_y - 1 or dx == 14:
                    cv.px(x, y, c("ibushi", 0))
                elif dx in (7, 10) and y < bot_y - 1:
                    # Raised wing-finger bone ribs
                    cv.px(x, y, c("concrete", 5 if is_left else 3))
                else:
                    cv.px(x, y, c("ibushi", 3 if is_left else 2) if y < 13 else c("ibushi", 2 if is_left else 1))
        # Wing thumb claw at top peak
        peak_x = 16 + side * 11
        cv.px(peak_x, 1, c("concrete", 6 if is_left else 4))

    # 2) Hunched muscular stone body, tapered waist, crouched haunches, & talons (x=8..24, y=11..25)
    for y in range(11, 22):
        # Hourglass gargoyle anatomy: wide chest (y=11..15), narrow waist (y=16..17), wide haunches (y=18..21)
        half = 6 if y <= 14 else (4 if y <= 17 else 7)
        lx, rx = 16 - half, 16 + half
        for x in range(lx, rx):
            if x in (lx, rx - 1):
                cv.px(x, y, c("ibushi", 0 if x == rx - 1 else 1))
            elif x < 15 and y < 16:
                cv.px(x, y, c("concrete", 5 if y < 14 else 4))
            elif x > 18:
                cv.px(x, y, c("ibushi", 2))
            else:
                cv.px(x, y, c("concrete", 3 if (x + y) % 3 else 2))
    # Sculpted pectoral/rib clefts & crouched outer knee highlights
    cv.vline(15, 13, 18, c("ibushi", 1))
    cv.hline(12, 19, 15, c("ibushi", 1))
    cv.rect(9, 17, 12, 21, c("concrete", 5))   # Left crouched knee top
    cv.rect(20, 17, 23, 21, c("concrete", 3))  # Right crouched knee top
    # Curled stone gargoyle tail wrapping around right cornice!
    draw_line(cv, 22, 20, 26, 23, c("concrete", 3), thick=1)
    draw_line(cv, 26, 23, 25, 27, c("ibushi", 2), thick=1)
    cv.px(25, 28, c("concrete", 4))
    # Four stone talons gripping front cornice edge (y=21..25)
    for tx in (9, 13, 17, 21):
        cv.rect(tx, 21, tx + 2, 24, c("concrete", 4 if tx < 16 else 3))
        cv.px(tx, 24, c("ibushi", 0))
        cv.px(tx + 1, 24, c("concrete", 5))

    # 3) Snarling horned gargoyle head (x=11..21, y=4..13)
    cv.rect(11, 6, 21, 13, c("concrete", 4))
    cv.hline(12, 19, 5, c("concrete", 6))  # 3/4 sunlit skull top!
    cv.vline(11, 6, 12, c("ibushi", 1))
    cv.vline(20, 6, 12, c("ibushi", 0))
    # Swept-back curved horns (y=2..6)
    draw_line(cv, 12, 6, 9, 2, c("concrete", 5), thick=1)
    draw_line(cv, 19, 6, 22, 2, c("concrete", 4), thick=1)
    cv.px(9, 3, c("ibushi", 2))
    cv.px(22, 3, c("ibushi", 1))
    # Pointed stone ears
    cv.px(10, 7, c("concrete", 4))
    cv.px(21, 7, c("concrete", 3))
    # Deep shadowed brow, stone eyes, & snarling fanged jaws
    cv.hline(12, 20, 8, c("ibushi", 1))
    cv.px(13, 8, c("ibushi", 0))
    cv.px(18, 8, c("ibushi", 0))
    cv.rect(13, 10, 19, 12, c("ibushi", 0))
    cv.px(13, 10, c("concrete", 6))  # Left fang
    cv.px(18, 10, c("concrete", 5))  # Right fang

    # Weathering cracks & moss
    cv.px(21, 31, c("stone", 0))
    cv.px(20, 32, c("stone", 0))
    for mx, my, br in ((6, 23, True), (11, 12, True), (7, 40, True), (22, 42, False)):
        moss_tuft(cv, mx, my, 2, br)

    return cv


# ---------------------------------------------------------------------------
# 12. gm-w12-withered-bench-urn (prop, 3x2 = 48x32)
#     깨진 석조 화분과 이끼 낀 주철 정원 벤치
# ---------------------------------------------------------------------------


def make_withered_bench_urn() -> Canvas:
    cv = Canvas(3, 2)

    # Contact shadows under bench & cracked stone urn
    shadow_band(cv, 3, 26, 33, 30, chamfer=2)
    shadow_ellipse(cv, 40.5, 28.0, 6.8, 3.0)

    # --- Left: Mossy Cast-Iron & Weathered Wood Garden Bench (x=2..33, y=6..29) ---
    # Back recessed iron legs (y=22..26)
    for lx in (6, 18, 29):
        cv.vline(lx, 21, 27, c("kuro", 1))

    # Ornate cast-iron Gothic arch backrest (x=4..31, y=6..18)
    # Double-arched top iron crest rail
    for x in range(4, 31):
        dx = min(abs(x - 11), abs(x - 23))
        top_y = 6 + (dx // 3)
        cv.px(x, top_y, c("steel", 4 if x < 22 else 3))
        cv.px(x, top_y + 1, c("kuro", 0))
    cv.vline(4, 8, 18, c("kuro", 1))
    cv.vline(5, 8, 18, c("steel", 3))
    cv.vline(30, 8, 18, c("kuro", 0))
    cv.hline(5, 30, 16, c("kuro", 1))

    # Gothic tracery iron bars inside backrest (transparent openings between bars!)
    for bx in (8, 11, 14, 17, 20, 23, 26):
        top_y = 7 + (min(abs(bx - 11), abs(bx - 23)) // 3)
        cv.vline(bx, top_y + 1, 16, c("kuro", 2 if bx % 2 == 0 else 1))
        if bx in (11, 23):
            # Trefoil iron ring accent
            cv.px(bx - 1, top_y + 3, c("steel", 3))
            cv.px(bx + 1, top_y + 3, c("kuro", 2))

    # Clear 3/4 Horizontal Slatted Wood Seat Plane (x=4..31, y=17..23 — 6px deep!)
    for s_idx, sy in enumerate((17, 19, 21)):
        for x in range(4, 31):
            # Small weathered crack gap in middle slat
            if s_idx == 1 and x in (21, 22):
                cv.px(x, sy, c("darkwood", 0))
                cv.px(x, sy + 1, c("darkwood", 1))
                continue
            tone = 4 if (s_idx == 0 and x < 24) else (3 if (x + s_idx) % 5 != 0 else 2)
            cv.px(x, sy, c("cedar", tone))
            cv.px(x, sy + 1, c("wood", 1 if s_idx == 2 else 2))
    # Front seat iron apron bar
    cv.hline(3, 32, 23, c("kuro", 0))

    # Scrolling cast-iron armrests (left x=2..6, right x=29..33, y=13..23) + front cabriole legs
    for ax in (3, 30):
        cv.hline(ax - 1, ax + 3, 14, c("steel", 4))
        cv.hline(ax - 1, ax + 3, 15, c("kuro", 1))
        cv.vline(ax, 15, 29, c("steel", 3))
        cv.vline(ax + 1, 15, 29, c("kuro", 0))
        cv.px(ax - 1, 28, c("kuro", 1))  # Foot scroll
    # Center front iron support leg
    cv.vline(17, 23, 29, c("steel", 3))
    cv.vline(18, 23, 29, c("kuro", 0))

    # Moss & fallen leaves on bench
    moss_tuft(cv, 6, 8, 2, True)
    moss_tuft(cv, 25, 18, 2, True)
    moss_tuft(cv, 4, 26, 1, False)
    cv.px(12, 19, c("cha", 4))
    cv.px(13, 20, c("maple", 2))

    # --- Right: Cracked Classical Fluted Stone Urn with Withered Stems (x=34..47, y=4..30) ---
    # Square stone plinth base (x=35..45, y=24..29)
    cv.outline_box(35, 24, 45, 29, c("stone", 3), c("stone", 0), hi=c("stone", 5), sh=c("stone", 1))
    # Stemmed urn foot (x=37..43, y=21..24)
    cv.rect(37, 21, 43, 24, c("stone", 2))
    cv.vline(38, 21, 24, c("stone", 4))

    # Bulbous fluted stone urn body (x=34..46, y=12..22) with jagged missing fracture on front-right!
    for y in range(12, 22):
        # Taper towards foot below y=17
        shrink = max(0, (y - 16) // 2)
        lx, rx = 34 + shrink, 46 - shrink
        for x in range(lx, rx):
            # Missing V-shaped broken rim shard on front-right (x=41..44, y=12..16)
            if y <= 15 and x >= 41 + (y - 12):
                continue
            if x in (lx, rx - 1) or y == 21:
                cv.px(x, y, c("stone", 0 if x > 40 else 1))
            elif y <= 14:
                # 3/4 Elliptical urn rim & dark soil inside!
                if lx + 2 <= x <= rx - 3 and y in (13, 14):
                    cv.px(x, y, c("soil", 2 if x < 40 else 1))
                else:
                    cv.px(x, y, c("stone", 6 if x < 41 else 4))
            else:
                # Fluted vertical ribs
                flute = (x - 34) % 2 == 0
                if x < 39:
                    cv.px(x, y, c("stone", 5 if flute else 4))
                elif x < 43:
                    cv.px(x, y, c("stone", 3 if flute else 2))
                else:
                    cv.px(x, y, c("stone", 1))
    # Jagged diagonal crack line down urn belly from the chip
    cv.px(41, 15, c("stone", 0))
    cv.px(40, 16, c("stone", 0))
    cv.px(40, 17, c("stone", 1))
    cv.px(39, 18, c("stone", 0))

    # Broken stone rim shard & spilled soil on ground at bottom-right (x=42..47, y=26..30)
    cv.rect(41, 27, 44, 29, c("soil", 2))
    cv.px(42, 27, c("soil", 4))
    cv.rect(44, 26, 47, 29, c("stone", 4))
    cv.px(44, 26, c("stone", 6))
    cv.hline(44, 47, 28, c("stone", 1))

    # Withered dead briar twigs & dried burgundy/straw flower heads drooping from urn (y=4..14)
    draw_line(cv, 38, 13, 35, 7, c("darkwood", 3), thick=1)
    draw_line(cv, 39, 13, 39, 5, c("straw", 2), thick=1)
    draw_line(cv, 40, 13, 44, 8, c("darkwood", 2), thick=1)
    draw_line(cv, 41, 13, 46, 12, c("straw", 1), thick=1)
    # Dried withered rose/hydrangea heads
    for wx, wy in ((35, 7), (39, 5), (44, 8), (46, 12)):
        cv.rect(wx - 1, wy - 1, wx + 1, wy + 1, c("maple", 2))
        cv.px(wx - 1, wy - 1, c("straw", 3))
        cv.px(wx, wy, c("maple", 0))
    moss_tuft(cv, 36, 25, 2, True)

    return cv


# ---------------------------------------------------------------------------
# 3x Preview Sheet Builder & Main Entry
# ---------------------------------------------------------------------------


def write_preview_3x(items: list[dict], out_path: Path, scale: int = 3) -> None:
    cols = 4
    rows = (len(items) + cols - 1) // cols
    cell_w = 84 * scale
    cell_h = 88 * scale
    pad = 16
    label_h = 22
    sheet_w = cols * cell_w + (cols + 1) * pad
    sheet_h = rows * (cell_h + label_h) + (rows + 1) * pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 32, 44, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, it in enumerate(items):
        r, col_i = divmod(idx, cols)
        ox = pad + col_i * (cell_w + pad)
        oy = pad + r * (cell_h + label_h + pad)

        # Subtle checkerboard card so both dark contours and pale highlights read clearly
        tile_chk = 8 * scale
        for cy in range(0, cell_h, tile_chk):
            for cx in range(0, cell_w, tile_chk):
                c_bg = (58, 56, 72, 255) if ((cx // tile_chk + cy // tile_chk) % 2 == 0) else (50, 48, 64, 255)
                draw.rectangle([ox + cx, oy + cy, ox + min(cell_w, cx + tile_chk) - 1, oy + min(cell_h, cy + tile_chk) - 1], fill=c_bg)
        draw.rectangle([ox, oy, ox + cell_w - 1, oy + cell_h - 1], outline=(96, 92, 116, 255), width=1)

        im_1x = it["canvas"].im
        sw, sh = im_1x.width * scale, im_1x.height * scale
        im_3x = im_1x.resize((sw, sh), Image.Resampling.NEAREST)
        px_x = ox + (cell_w - sw) // 2
        px_y = oy + (cell_h - sh) // 2
        sheet.alpha_composite(im_3x, (px_x, px_y))

        short_id = it["id"].replace("gm-w12-", "")
        caption = f"{short_id} ({it['w']}x{it['h']} {it['type']})"
        draw.text((ox + 4, oy + cell_h + 4), caption, fill=(224, 220, 232, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"[w05] Wrote 3x preview -> {out_path} ({sheet.width}x{sheet.height})")


def main() -> None:
    items = [
        {
            "id": "gm-w12-gargoyle-fountain",
            "name": "붉은 물 고인 이끼 가고일 분수대",
            "type": "structure",
            "w": 4,
            "h": 4,
            "tags": ["gothic-manor", "courtyard", "fountain", "gargoyle", "blood"],
            "description": "붉은 물이 고인 이끼 낀 가고일 삼단 석조 분수대",
            "canvas": make_gargoyle_fountain(),
        },
        {
            "id": "gm-w12-weeping-angel-tomb",
            "name": "통곡의 천사 대리석 묘비상",
            "type": "structure",
            "w": 3,
            "h": 4,
            "tags": ["gothic-manor", "graveyard", "angel", "tomb", "statue"],
            "description": "날개 접은 대리석 통곡의 천사 묘비상과 석조 제단",
            "canvas": make_weeping_angel_tomb(),
        },
        {
            "id": "gm-w12-open-grave-coffin",
            "name": "파헤친 무덤과 반열린 관",
            "type": "structure",
            "w": 3,
            "h": 3,
            "tags": ["gothic-manor", "graveyard", "grave", "coffin", "shovel"],
            "description": "파헤쳐진 흙무덤 구덩이와 반쯤 열린 마호가니 관·삽",
            "canvas": make_open_grave_coffin(),
        },
        {
            "id": "gm-w12-tombstone-cluster",
            "name": "고딕 묘비·켈트 석비 군락",
            "type": "prop",
            "w": 4,
            "h": 2,
            "tags": ["gothic-manor", "graveyard", "tombstone", "celtic-cross", "candles"],
            "description": "기울어진 십자가 묘비·켈트 석비·꺼져가는 양초 무리",
            "canvas": make_tombstone_cluster(),
        },
        {
            "id": "gm-w12-dead-oak-ravens",
            "name": "까마귀 앉은 뒤틀린 고목",
            "type": "organic",
            "w": 4,
            "h": 5,
            "tags": ["gothic-manor", "graveyard", "courtyard", "dead-tree", "raven"],
            "description": "까마귀 두 마리가 앉은 뒤틀린 고목과 앙상한 가지·뿌리",
            "canvas": make_dead_oak_ravens(),
        },
        {
            "id": "gm-w12-hearse-carriage",
            "name": "빅토리아풍 검은 영구 마차",
            "type": "vehicle",
            "w": 5,
            "h": 3,
            "tags": ["gothic-manor", "courtyard", "graveyard", "hearse", "carriage"],
            "description": "검은 휘장과 황동 등불이 달린 빅토리아풍 영구 마차",
            "canvas": make_hearse_carriage(),
        },
        {
            "id": "gm-w12-gas-streetlamp",
            "name": "창백한 주철 가스 가로등",
            "type": "prop",
            "w": 1,
            "h": 3,
            "tags": ["gothic-manor", "courtyard", "streetlamp", "gaslight", "iron"],
            "description": "창백한 청록·호박 가스등이 켜진 주철 가로등",
            "canvas": make_gas_streetlamp(),
        },
        {
            "id": "gm-w12-stone-iron-fence-v",
            "name": "석조 기단 주철 세로 담장",
            "type": "structure",
            "w": 1,
            "h": 4,
            "tags": ["gothic-manor", "courtyard", "graveyard", "fence", "wrought-iron"],
            "description": "석조 기단 위 주철 창살 세로 담장",
            "canvas": make_stone_iron_fence_v(),
        },
        {
            "id": "gm-w12-thorny-rose-hedge",
            "name": "검붉은 가시 장미 생울타리",
            "type": "organic",
            "w": 3,
            "h": 2,
            "tags": ["gothic-manor", "courtyard", "hedge", "rose", "thorns"],
            "description": "검붉은 장미가 핀 가시 덩굴 생울타리",
            "canvas": make_thorny_rose_hedge(),
        },
        {
            "id": "gm-w12-courtyard-well-cursed",
            "name": "쇠사슬 봉인 이끼 돌우물",
            "type": "structure",
            "w": 3,
            "h": 3,
            "tags": ["gothic-manor", "courtyard", "well", "cursed", "chains"],
            "description": "쇠사슬로 봉인된 저택 뒷마당 이끼 돌우물",
            "canvas": make_courtyard_well_cursed(),
        },
        {
            "id": "gm-w12-gargoyle-plinth",
            "name": "석조 가고일 수호상 좌대",
            "type": "prop",
            "w": 2,
            "h": 3,
            "tags": ["gothic-manor", "courtyard", "graveyard", "gargoyle", "statue"],
            "description": "날개 달린 석조 가고일 수호상 좌대",
            "canvas": make_gargoyle_plinth(),
        },
        {
            "id": "gm-w12-withered-bench-urn",
            "name": "깨진 석조 화분과 정원 벤치",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": ["gothic-manor", "courtyard", "bench", "urn", "garden"],
            "description": "깨진 석조 화분과 이끼 낀 주철 정원 벤치",
            "canvas": make_withered_bench_urn(),
        },
    ]

    verify_and_publish(WORKER_ID, THEME_SLUG, items)
    write_preview_3x(items, Path("/tmp/preview_w05.png"), scale=3)


if __name__ == "__main__":
    main()
