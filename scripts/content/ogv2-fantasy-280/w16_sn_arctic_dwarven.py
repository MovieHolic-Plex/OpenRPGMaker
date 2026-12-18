#!/usr/bin/env python3
"""Worker W16 — `fantasy-ogv2-280` Track 5 (`snow_north`):
Northern Snow, Viking Mead-Hall & Dwarven Frost-Forge Props (20 sprites).

Palette lock: `snow-north.json` via `load_ramps("snow-north.json")`.
All 20 sprites strictly pass `save_and_verify(..., min_colors=10)` (`pv=0`, `av=0`,
`#000000=0px`, binary alpha 0/255, authentic 3/4 top planes, zero Latin text/numbers)
and `validate_worker_meta(items, 20, "snow_north")`.
"""
from __future__ import annotations

import json
import math
import re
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

OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-280" / "track5-snow"
PIECES_DIR = OUT_DIR / "pieces"
META_PATH = OUT_DIR / "meta_w16.json"


# ---------------------------------------------------------------------------
# Shared Northern Snow, Viking & Dwarven 3/4 Craft Helpers
# ---------------------------------------------------------------------------
def snow_drift_pad(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    seed: int = 13,
) -> None:
    """Grounded 3/4 snowbank cushion with glacier shadow rim and crisp top-left powder."""
    cv.ground_shadow(cx, cy + 0.5, rx + 1.0, ry + 0.6, "pavement")
    cv.fill_ellipse(cx, cy, rx, ry, cv.c("coolwhite", 0))
    cv.fill_ellipse(cx, cy - 0.5, max(1.5, rx - 0.8), max(1.2, ry - 0.7), cv.c("coolwhite", 2))
    cv.fill_ellipse(cx - 0.4, cy - 1.0, max(1.2, rx - 1.6), max(1.0, ry - 1.3), cv.c("white", 4))
    cv.fill_ellipse(cx - 1.2, cy - 1.4, max(1.0, rx * 0.62), max(0.8, ry * 0.55), cv.c("white", 6))
    x0 = max(0, int(cx - rx))
    x1 = min(cv.w - 1, int(cx + rx))
    y0 = max(0, int(cy - ry))
    y1 = min(cv.h - 1, int(cy + ry))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if cv.get_px(x, y)[3] != 0 and h2d(x, y, seed) % 19 == 0:
                cv.set_px(x, y, cv.c("white", 5 if y <= cy else 3))


def snow_cap_strip(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    *,
    icicles: bool = False,
    seed: int = 29,
) -> None:
    """Pillowy 3/4 snow accumulation cap with top-left highlight, wavy drip lip, and icicles."""
    for y in range(y0, y0 + top_h):
        ry = y - y0
        for x in range(x0, x0 + w):
            edge = x == x0 or x == x0 + w - 1 or ry == 0
            if edge:
                cv.set_px(x, y, cv.c("coolwhite", 1 if ry == 0 else 0))
            elif ry <= max(1, top_h // 2):
                col = cv.c("white", 6 if (x < x0 + (w * 2) // 3 or h2d(x, y, seed) % 5 == 0) else 5)
                cv.set_px(x, y, col)
            else:
                cv.set_px(x, y, cv.c("coolwhite", 4 if x < x0 + w // 2 else 3))
    # Scalloped snow overhang lip
    lip_y = y0 + top_h
    for x in range(x0, x0 + w):
        drop = (h2d(x, lip_y, seed + 7) % 3)
        for dy in range(drop + 1):
            col = cv.c("coolwhite", 2 if dy == drop else 4)
            if x in (x0, x0 + w - 1):
                col = cv.c("coolwhite", 0)
            cv.set_px(x, lip_y + dy, col)
        if icicles and x0 + 2 <= x <= x0 + w - 3 and (x - x0) % 5 == 2:
            ic_len = 2 + (h2d(x, lip_y, seed + 41) % 3)
            for iy in range(1, ic_len + 1):
                cv.set_px(
                    x,
                    lip_y + drop + iy,
                    cv.c("glass", 6 if iy == 1 else (5 if iy < ic_len else 3)),
                )


def fjord_plinth(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    seed: int = 17,
    snow_corners: bool = True,
) -> None:
    """Chiseled Nordic fjord granite 3/4 plinth with frost mortar and corner snow."""
    cv.rect_shadow(x0, y0 + top_h + max(0, front_h - 3), w, 4, "pavement")
    cv.box34(x0, y0, w, top_h, front_h, "stone", seed=seed, grain="stone")
    y_bot = y0 + top_h + front_h - 1
    for y in range(y0 + top_h + 1, y_bot):
        for x in range(x0 + 1, x0 + w - 1):
            hv = h2d(x, y, seed + 9)
            if hv % 13 == 0:
                cv.set_px(x, y, cv.c("ibushi", 3))
            elif hv % 19 == 0:
                cv.set_px(x, y, cv.c("rooftile", 5))
    if snow_corners and w >= 12:
        snow_cap_strip(cv, x0 + 1, y0, max(5, w // 3), max(2, top_h // 2), seed=seed + 3)
        cv.fill_ellipse(x0 + 3, y_bot, 3.2, 1.6, cv.c("white", 5))
        cv.fill_ellipse(x0 + w - 3, y_bot, 2.8, 1.5, cv.c("coolwhite", 4))


def spruce_tuft(cv: Canvas, cx: int, cy: int, rx: int, ry: int, *, snow: bool = True) -> None:
    """Dark evergreen Nordic spruce bough tuft with snowy tips."""
    cv.fill_ellipse(cx, cy, rx, ry, cv.c("foliage", 0))
    cv.fill_ellipse(cx, cy - 0.5, max(1.2, rx - 0.8), max(1.0, ry - 0.6), cv.c("foliage", 2))
    for dx in range(-rx + 1, rx, 2):
        cv.line(cx, cy - ry, cx + dx, cy + ry - 1, cv.c("foliage", 4 if dx <= 0 else 1))
    if snow:
        cv.fill_ellipse(cx - 0.6, cy - ry * 0.45, max(1.2, rx * 0.65), max(1.0, ry * 0.45), cv.c("white", 5))
        cv.set_px(cx - 1, int(cy - ry * 0.5), cv.c("white", 6))


def viking_shield(
    cv: Canvas,
    cx: int,
    cy: int,
    r: int,
    primary: str = "red",
    secondary: str = "cream",
) -> None:
    """Crisp circular Nordic wooden shield with steel rim, quartered paint, and iron boss."""
    cv.fill_ellipse(cx + 0.6, cy + 0.8, r, r, cv.c("ink", 0))
    cv.fill_ellipse(cx, cy, r, r, cv.c("steel", 1))
    cv.fill_ellipse(cx, cy, max(1.5, r - 0.9), max(1.5, r - 0.9), cv.c("steel", 4))
    inner = max(1.2, r - 1.7)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= inner * inner:
                quad = (dx >= 0) ^ (dy >= 0)
                rp = primary if quad else secondary
                shade = 4 if (dx + dy) <= 0 else 2
                cv.set_px(cx + dx, cy + dy, cv.c(rp, shade))
    # Rivets & central iron umbo boss
    for rx_off, ry_off in ((-r + 1, 0), (r - 1, 0), (0, -r + 1), (0, r - 1)):
        cv.set_px(cx + rx_off, cy + ry_off, cv.c("steel", 6))
    cv.fill_ellipse(cx, cy, max(1.2, r * 0.34), max(1.2, r * 0.34), cv.c("steel", 1))
    cv.set_px(cx, cy, cv.c("steel", 5))
    cv.set_px(cx - 1, cy - 1, cv.c("steel", 6))


def frost_rune_sigil(cv: Canvas, cx: int, cy: int, half_h: int = 5) -> None:
    """Geometric Nordic diamond-branch frost sigil (zero Latin characters)."""
    # Soft outer glacier aura
    for dy in range(-half_h - 1, half_h + 2):
        for dx in range(-4, 5):
            if abs(dx) + abs(dy) <= half_h + 2 and cv.get_px(cx + dx, cy + dy)[3] != 0:
                if abs(dx) + abs(dy) >= half_h:
                    cv.set_px(cx + dx, cy + dy, cv.c("glass", 3))
    cv.vline(cx, cy - half_h, cy + half_h, cv.c("teal", 5))
    # Diamond core + angular branches
    cv.line(cx, cy - half_h + 1, cx - 3, cy - 1, cv.c("teal", 4))
    cv.line(cx, cy - half_h + 1, cx + 3, cy - 1, cv.c("teal", 4))
    cv.line(cx - 3, cy - 1, cx, cy + 2, cv.c("glass", 6))
    cv.line(cx + 3, cy - 1, cx, cy + 2, cv.c("glass", 5))
    cv.line(cx - 2, cy + half_h - 2, cx + 2, cy + half_h - 2, cv.c("teal", 4))
    cv.set_px(cx, cy - 1, cv.c("white", 6))
    cv.set_px(cx, cy - half_h, cv.c("white", 6))


def horizontal_mead_cask(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    spigot: bool = True,
    snow_top: bool = True,
    seed: int = 37,
) -> None:
    """3/4 horizontal oak mead barrel with staves, iron hoops, circular head, and brass tap."""
    ry = h // 2
    cy = y0 + ry
    # Stave body
    for dy in range(-ry, ry + 1):
        u = dy / max(1.0, float(ry))
        bulge = int(round(1.4 * math.sqrt(max(0.0, 1.0 - u * u))))
        xa = x0 - bulge
        xb = x0 + w - 1 + bulge
        for x in range(xa, xb + 1):
            if abs(dy) == ry or x in (xa, xb):
                col = cv.c("wood", 0)
            else:
                if u < -0.45:
                    idx = 6
                elif u < -0.05:
                    idx = 5
                elif u < 0.35:
                    idx = 4
                elif u < 0.72:
                    idx = 3
                else:
                    idx = 2
                if dy in (-2, 1, 4):
                    idx = max(1, idx - 1)
                if h2d(x, cy + dy, seed) % 11 == 0:
                    idx = min(6, idx + 1)
                col = cv.c("cha", idx)
            cv.set_px(x, cy + dy, col)
    # Iron hoops
    for hx in (x0 + 2, x0 + w // 2, x0 + w - 4):
        for dy in range(-ry, ry + 1):
            if abs(dy) == ry:
                cv.set_px(hx, cy + dy, cv.c("steel", 0))
            else:
                cv.set_px(hx, cy + dy, cv.c("steel", 5 if dy < 0 else 2))
                cv.set_px(hx + 1, cy + dy, cv.c("steel", 1))
    # Front elliptical oak head on right end
    head_cx = x0 + w - 2
    cv.fill_ellipse(head_cx, cy, 3.2, max(2.0, ry - 0.4), cv.c("wood", 0))
    cv.fill_ellipse(head_cx, cy, 2.3, max(1.4, ry - 1.3), cv.c("cedar", 3))
    cv.vline(head_cx, cy - ry + 2, cy + ry - 2, cv.c("wood", 2))
    if spigot:
        cv.hline(head_cx, head_cx + 2, cy + 1, cv.c("yellow", 4))
        cv.set_px(head_cx + 2, cy, cv.c("yellow", 5))
        cv.set_px(head_cx + 2, cy + 2, cv.c("orange", 4))
    if snow_top:
        snow_cap_strip(cv, x0 + 2, y0 - 1, max(4, w - 5), 2, seed=seed + 5)


# ---------------------------------------------------------------------------
# 20 Bespoke 3/4 Northern Snow, Viking & Dwarven Draw Functions
# ---------------------------------------------------------------------------
def draw_01_frost_rune_menhir(ramps: dict) -> Canvas:
    """2x3 (32x48): 서리 룬 문양이 푸르게 빛나는 눈 덮인 북방 거석 비석."""
    cv = Canvas(2, 3, ramps)
    snow_drift_pad(cv, 16, 42, 13.5, 4.5, seed=101)
    fjord_plinth(cv, 5, 34, 22, 4, 7, seed=103)
    # Small flanking stone & spruce tuft
    spruce_tuft(cv, 6, 39, 3, 2, snow=True)
    cv.fill_ellipse(26, 40, 3.5, 2.2, cv.c("stone", 1))
    cv.fill_ellipse(25.5, 39.2, 2.6, 1.5, cv.c("stone", 4))
    cv.fill_ellipse(25.5, 38.4, 2.2, 1.0, cv.c("white", 5))

    # Tapered 3/4 monolith shaft: lit left bevel (x=9..12), broad front face (x=13..22), dark right edge
    for y in range(7, 36):
        t = (y - 7) / 29.0
        lx = int(round(10 - 1.5 * t))
        mx = int(round(13 - 0.8 * t))
        rx = int(round(21 + 1.8 * t))
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 35:
                col = cv.c("stone", 0)
            elif x < mx:
                # 3/4 left side plane (lit)
                idx = 5 if (h2d(x, y, 107) % 5 != 0) else 6
                col = cv.c("stone", idx)
            elif x == mx:
                col = cv.c("stone", 4)
            else:
                # Chiseled front face
                idx = 3 if x < rx - 2 else 2
                if (y % 6 == 0) or (h2d(x, y, 109) % 11 == 0):
                    idx = max(1, idx - 1)
                col = cv.c("ibushi", idx)
            cv.set_px(x, y, col)

    # Slanted 3/4 top plane + thick snow cap & icicles
    cv.fill_poly([(10, 8), (14, 4), (21, 6), (20, 10)], cv.c("stone", 5))
    snow_cap_strip(cv, 9, 3, 13, 4, icicles=True, seed=113)

    # Luminous blue/teal carved frost rune network down front face + bounce glow on snow
    frost_rune_sigil(cv, 17, 17, half_h=5)
    frost_rune_sigil(cv, 17, 28, half_h=4)
    cv.vline(17, 12, 32, cv.c("teal", 5))
    cv.set_px(17, 17, cv.c("white", 6))
    cv.set_px(17, 27, cv.c("white", 6))
    # Subtle cyan frost bounce on snow front
    for x in range(13, 22):
        cv.set_px(x, 35, cv.c("glass", 5 if abs(x - 17) <= 2 else 4))
    return cv


def draw_02_viking_dragon_shrine(ramps: dict) -> Canvas:
    """3x3 (48x48): 눈 쌓인 목조 기단 위 붉은 방패와 용머리 뱃머리를 세운 북방 제단."""
    cv = Canvas(3, 3, ramps)
    snow_drift_pad(cv, 24, 42, 21.0, 4.8, seed=201)
    # Lower fjord stone foundation + upper 3/4 spruce plank shrine deck
    fjord_plinth(cv, 4, 34, 40, 4, 7, seed=203)
    cv.box34(7, 26, 34, 6, 6, "wood", seed=205, grain="wood")
    # Plank seams on top 3/4 shrine deck
    for px in range(11, 38, 5):
        cv.vline(px, 27, 31, cv.c("darkwood", 2))
    snow_cap_strip(cv, 7, 25, 10, 2, seed=207)
    snow_cap_strip(cv, 32, 25, 9, 2, seed=209)

    # Left & right short shrine posts with hanging crimson Viking clan banners
    for bx in (9, 36):
        cv.box34(bx, 13, 4, 2, 14, "darkwood", seed=211 + bx, grain="wood")
        snow_cap_strip(cv, bx, 12, 4, 2, seed=213 + bx)
        # Red banner with gold trim
        for y in range(16, 26):
            for x in range(bx, bx + 4):
                if y == 25 and x in (bx, bx + 3):
                    continue
                col = cv.c("yellow", 4) if y in (16, 23) else cv.c("red", 4 if x < bx + 2 else 2)
                cv.set_px(x, y, col)

    # Central sweeping carved oak Viking dragon-prow post rising high
    # Curved S-neck (y=7..28)
    for y in range(8, 29):
        t = (y - 8) / 20.0
        cx = int(round(23 - 2.5 * math.sin(t * math.pi)))
        hw = 3 if y < 18 else 4
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if abs(dx) == hw:
                col = cv.c("darkwood", 0)
            elif dx == -hw + 1:
                col = cv.c("cha", 6)
            elif dx <= 0:
                col = cv.c("cha", 4 if y % 3 != 0 else 5)
            else:
                col = cv.c("wood", 2 if y % 2 == 0 else 3)
            cv.set_px(x, y, col)
        # Spiny dorsal crest on right of neck
        if y % 3 == 1 and y < 24:
            cv.set_px(cx + hw + 1, y, cv.c("red", 3))

    # Fierce carved dragon head facing left-front at top (y=2..11, x=15..27)
    cv.fill_poly([(15, 7), (22, 3), (28, 5), (26, 11), (17, 10)], cv.c("darkwood", 0))
    cv.fill_poly([(16, 7), (22, 4), (27, 6), (25, 10), (18, 9)], cv.c("cha", 4))
    # Open jaws, ivory fangs, glowing amber eye, swept horn, snow on crown
    cv.hline(15, 21, 8, cv.c("red", 2))
    cv.hline(16, 21, 10, cv.c("cha", 3))
    cv.set_px(16, 8, cv.c("cream", 6))
    cv.set_px(18, 8, cv.c("cream", 5))
    cv.set_px(17, 9, cv.c("cream", 6))
    cv.set_px(21, 6, cv.c("orange", 5))
    cv.set_px(22, 6, cv.c("yellow", 5))
    cv.line(23, 4, 29, 2, cv.c("cha", 6))
    cv.line(24, 5, 29, 3, cv.c("wood", 2))
    snow_cap_strip(cv, 18, 2, 7, 2, seed=223)

    # Two overlapping Viking round shields mounted at prow base + bronze ember bowl
    viking_shield(cv, 16, 25, 5, "red", "cream")
    viking_shield(cv, 32, 25, 5, "red", "yellow")
    # Offering brazier bowl in front of prow
    cv.fill_ellipse(24, 29, 4.2, 2.2, cv.c("steel", 0))
    cv.fill_ellipse(24, 28.5, 3.2, 1.5, cv.c("orange", 3))
    cv.flame(24, 29, 5, "orange", "yellow")
    return cv


def draw_03_dwarven_coal_brazier(ramps: dict) -> Canvas:
    """2x2 (32x32): 주홍빛 석탄 불꽃이 타오르는 눈 덮인 드워프 무쇠 삼각 화로."""
    cv = Canvas(2, 2, ramps)
    # Snow-ringed flagstones with warm firelight glow in center
    snow_drift_pad(cv, 16, 26, 13.0, 4.5, seed=301)
    cv.fill_ellipse(16, 26, 9.5, 3.2, cv.c("flagstone", 1))
    cv.fill_ellipse(16, 25.6, 7.5, 2.4, cv.c("cha", 3))
    cv.fill_ellipse(16, 25.5, 5.0, 1.6, cv.c("orange", 2))

    # Three heavy riveted iron tripod legs (left, right, front-center) with snow on feet
    legs = [(9, 17, 5, 27), (23, 17, 27, 27), (16, 19, 16, 29)]
    for x0, y0, x1, y1 in legs:
        cv.line(x0, y0, x1, y1, cv.c("kuro", 0), thick=3)
        cv.line(x0, y0, x1, y1, cv.c("steel", 3), thick=1)
        # Clawed iron foot + tiny snow clump on outer legs
        cv.fill_rect(x1 - 2, y1 - 1, 4, 2, cv.c("steel", 1))
        cv.set_px(x1 - 1, y1 - 1, cv.c("steel", 5))
    cv.fill_ellipse(5, 28, 2.2, 1.1, cv.c("white", 5))
    cv.fill_ellipse(27, 28, 2.2, 1.1, cv.c("coolwhite", 4))

    # Heavy Dwarven iron cauldron-brazier pan with brass chevron collar
    cv.cylinder34(16, 12, 10, 4, 7, "kuro", rim_ramp="steel", seed=307)
    # Dwarven brass angular trim & rivets around iron belly
    for dx in range(-8, 9, 4):
        cv.line(16 + dx, 15, 16 + dx + 2, 17, cv.c("yellow", 4))
        cv.line(16 + dx + 2, 17, 16 + dx + 4, 15, cv.c("yellow", 3))
        cv.set_px(16 + dx, 14, cv.c("steel", 6))
    # Forged iron side handles
    cv.stroke_ellipse(5, 15, 2, 2, cv.c("steel", 2))
    cv.stroke_ellipse(27, 15, 2, 2, cv.c("steel", 2))

    # Wide 3/4 elliptical coal bed packed with glowing crimson-orange coals & slag
    cv.fill_ellipse(16, 12, 8.6, 3.2, cv.c("red", 1))
    cv.fill_ellipse(16, 11.8, 7.6, 2.6, cv.c("red", 3))
    for cx_off, cy_off, r_c, rp, idx in (
        (-5, 0, 2.0, "orange", 4),
        (-2, 1, 2.2, "yellow", 4),
        (2, 0, 2.4, "orange", 5),
        (5, 1, 1.8, "red", 4),
        (-4, -1, 1.5, "kuro", 1),
        (3, -1, 1.5, "kuro", 2),
    ):
        cv.fill_ellipse(16 + cx_off, 12 + cy_off, r_c, r_c * 0.65, cv.c(rp, idx))

    # Multi-tongue roaring Dwarven flames + rising sparks
    cv.flame(13, 12, 7, "red", "orange")
    cv.flame(19, 12, 8, "orange", "yellow")
    cv.flame(16, 12, 10, "orange", "yellow")
    cv.set_px(11, 4, cv.c("orange", 5))
    cv.set_px(16, 1, cv.c("yellow", 5))
    cv.set_px(21, 3, cv.c("red", 4))
    return cv


def draw_04_mammoth_horn_rack(ramps: dict) -> Canvas:
    """3x2 (48x32): 거대 뿔피리와 서리 도끼 모피 망토를 건 참나무 무구 거치대."""
    cv = Canvas(3, 2, ramps)
    snow_drift_pad(cv, 24, 27, 20.5, 3.8, seed=401)
    # 3/4 Oak sled-style base runners + slatted lower plank shelf
    cv.box34(6, 22, 36, 3, 4, "wood", seed=403, grain="wood")
    for px in range(10, 39, 5):
        cv.vline(px, 23, 24, cv.c("darkwood", 1))
    # Left & right heavy oak upright posts + top crossbeam with iron brackets
    cv.box34(8, 5, 4, 2, 18, "darkwood", seed=405, grain="wood")
    cv.box34(36, 5, 4, 2, 18, "darkwood", seed=407, grain="wood")
    cv.box34(6, 4, 36, 3, 3, "wood", seed=409, grain="wood")
    snow_cap_strip(cv, 6, 3, 14, 2, seed=411)
    snow_cap_strip(cv, 30, 3, 12, 2, seed=413)
    # Iron hooks
    for hx in (16, 28):
        cv.vline(hx, 8, 11, cv.c("steel", 1))
        cv.set_px(hx, 11, cv.c("steel", 5))

    # Left: leaning Dwarven frost-edged double battle-axe (x=10..18, y=9..24)
    cv.line(15, 8, 12, 24, cv.c("cha", 5), thick=2)
    cv.line(14, 8, 11, 24, cv.c("wood", 0), thick=1)
    # Frost-steel double crescent axe blades
    cv.fill_poly([(10, 10), (14, 12), (13, 16), (9, 15)], cv.c("steel", 4))
    cv.fill_poly([(19, 11), (15, 12), (14, 16), (18, 17)], cv.c("steel", 3))
    cv.line(10, 10, 9, 15, cv.c("glass", 6))
    cv.line(19, 11, 18, 17, cv.c("teal", 5))

    # Center: sweeping giant curved mammoth-ivory war horn with brass bands!
    for t_i in range(42):
        t = t_i / 41.0
        ang = math.pi * (0.15 + 0.72 * t)
        hx = int(round(23 + 10.5 * math.cos(ang)))
        hy = int(round(10 + 7.5 * math.sin(ang)))
        rad = 1.1 + 2.4 * (1.0 - t)  # wide bell on right (t=0), narrow mouthpiece on left (t=1)
        cv.fill_ellipse(hx, hy + 0.6, rad + 0.5, rad + 0.5, cv.c("wood", 0))
        is_band = t_i in (5, 6, 18, 19, 32, 33)
        rp = "yellow" if is_band else "cream"
        cv.fill_ellipse(hx, hy, rad, rad, cv.c(rp, 4 if is_band else 5))
        cv.set_px(hx, int(hy - rad * 0.4), cv.c(rp, 5 if is_band else 6))
    # Hollow dark bell opening on right end of mammoth horn
    cv.fill_ellipse(33, 13, 2.2, 3.0, cv.c("yellow", 4))
    cv.fill_ellipse(33.4, 13, 1.3, 2.0, cv.c("darkwood", 0))

    # Right post: shaggy winter fur cloak with white wolf-fur collar & red clasp
    cv.fill_poly([(33, 8), (41, 8), (43, 24), (32, 24)], cv.c("darkwood", 0))
    cv.fill_poly([(34, 9), (40, 9), (42, 23), (33, 23)], cv.c("cedar", 3))
    for y in range(11, 23, 2):
        for x in range(34, 41):
            if h2d(x, y, 419) % 3 == 0:
                cv.set_px(x, y, cv.c("cedar", 5 if x < 38 else 2))
    # Fluffy white fur shoulder mantle + red brooch
    cv.fill_ellipse(37, 9.5, 4.5, 2.5, cv.c("coolwhite", 2))
    cv.fill_ellipse(37, 9.0, 3.8, 1.8, cv.c("white", 5))
    cv.set_px(36, 10, cv.c("red", 4))
    cv.set_px(37, 10, cv.c("yellow", 5))
    return cv


def draw_05_mead_barrel_sled(ramps: dict) -> Canvas:
    """3x2 (48x32): 눈썰매 나무 틀 위에 놋쇠 꼭지 벌꿀술 오크통 세 개를 얹은 주류 수레."""
    cv = Canvas(3, 2, ramps)
    snow_drift_pad(cv, 24, 27, 21.5, 3.8, seed=501)

    # Forged steel sled runners with curved front scroll tips on right & left
    for ry in (24, 28):
        cv.hline(6, 40, ry, cv.c("steel", 1))
        cv.hline(7, 39, ry - 1, cv.c("steel", 4))
        # Curved front upturned runner tip on right (x=40..44)
        cv.line(40, ry, 44, ry - 4, cv.c("steel", 2), thick=2)
        cv.set_px(44, ry - 5, cv.c("steel", 5))
    # Vertical stanchions connecting runners to 3/4 plank sled bed
    for sx in (10, 22, 35):
        cv.fill_rect(sx, 21, 2, 6, cv.c("darkwood", 1))
    cv.box34(6, 18, 35, 4, 3, "floorwood", seed=503, grain="wood")

    # Two lower horizontal oak mead barrels + one cradled top barrel
    horizontal_mead_cask(cv, 8, 10, 14, 10, spigot=True, snow_top=False, seed=507)
    horizontal_mead_cask(cv, 23, 11, 14, 10, spigot=True, snow_top=False, seed=509)
    horizontal_mead_cask(cv, 15, 3, 14, 10, spigot=True, snow_top=True, seed=511)

    # Hemp lashing ropes strapping the pyramid of casks
    cv.line(18, 3, 14, 21, cv.c("straw", 4))
    cv.line(25, 3, 29, 21, cv.c("straw", 3))

    # Frothy wooden mead tankard resting on front-right sled corner (x=38..42, y=14..20)
    cv.cylinder34(40, 15, 2, 1, 5, "cha", rim_ramp="yellow", seed=515)
    cv.fill_ellipse(40, 14.5, 2.2, 1.2, cv.c("white", 6))
    cv.set_px(42, 17, cv.c("yellow", 4))
    return cv


def draw_06_ice_fishing_camp(ramps: dict) -> Canvas:
    """3x2 (48x32): 둥근 얼음 낚시 구멍 옆에 나무 의자와 어망 생선 바구니를 둔 낚시터."""
    cv = Canvas(3, 2, ramps)
    # Wide 3/4 glacier snow-and-ice shelf base
    cv.ground_shadow(24, 27, 21.5, 4.2, "pavement")
    cv.fill_ellipse(24, 22, 21.5, 8.2, cv.c("coolwhite", 0))
    cv.fill_ellipse(24, 20.5, 20.8, 7.6, cv.c("glass", 4))
    cv.fill_ellipse(24, 19.5, 20.2, 7.0, cv.c("coolwhite", 4))
    cv.fill_ellipse(23.5, 18.8, 18.8, 6.2, cv.c("white", 5))
    cv.fill_ellipse(21.0, 18.0, 14.0, 4.8, cv.c("white", 6))

    # Augered 3/4 elliptical ice-fishing hole (left-center cx=16, cy=20)
    # Raised slush snow berm -> vertical cut glacier wall -> dark arctic water + ripples
    cv.fill_ellipse(16, 20, 7.5, 4.2, cv.c("coolwhite", 2))
    cv.fill_ellipse(16, 20, 6.4, 3.4, cv.c("glass", 6))
    cv.fill_ellipse(16, 20.6, 5.8, 2.9, cv.c("glass", 4))
    cv.fill_ellipse(16, 21.0, 5.4, 2.5, cv.c("ink", 1))
    cv.fill_ellipse(16, 21.2, 4.4, 1.9, cv.c("glass", 2))
    cv.stroke_ellipse(16, 21.2, 2.8, 1.1, cv.c("glass", 5))
    # Red-and-white wooden bobber floating in hole!
    cv.set_px(16, 20, cv.c("red", 4))
    cv.set_px(16, 21, cv.c("white", 6))

    # Steel spiral ice auger standing upright in snow at far left (x=7, y=5..21)
    cv.hline(4, 10, 5, cv.c("wood", 1))
    cv.hline(5, 9, 4, cv.c("cha", 5))
    cv.vline(7, 5, 20, cv.c("steel", 2))
    for sy in range(11, 19, 2):
        cv.line(5, sy, 9, sy + 1, cv.c("steel", 5))
        cv.line(5, sy + 1, 9, sy + 2, cv.c("steel", 1))

    # Propped wooden fishing rod angled over the hole + taut fishing line
    cv.line(27, 19, 15, 8, cv.c("cha", 5), thick=1)
    cv.line(27, 20, 22, 14, cv.c("wood", 1), thick=1)
    cv.line(15, 8, 16, 20, cv.c("coolwhite", 2))

    # Right-back: 3/4 camp stool with furry seat cushion (x=28..36, y=9..19)
    cv.line(29, 13, 28, 19, cv.c("wood", 1), thick=2)
    cv.line(35, 13, 36, 19, cv.c("wood", 0), thick=2)
    cv.line(31, 14, 30, 20, cv.c("darkwood", 1))
    cv.fill_ellipse(32, 12, 4.8, 2.3, cv.c("wood", 0))
    cv.fill_ellipse(32, 11.5, 4.0, 1.8, cv.c("cream", 5))
    cv.set_px(31, 11, cv.c("white", 6))

    # Right-front: woven wicker creel basket + landing net + fresh silver/salmon catch!
    cv.line(31, 23, 43, 18, cv.c("moss", 2))
    cv.stroke_ellipse(41, 19, 3.2, 1.8, cv.c("straw", 3))
    cv.cylinder34(35, 19, 5, 2, 6, "yellow", rim_ramp="straw", seed=611)
    # Cross-woven basket texture
    for by in range(20, 25, 2):
        for bx in range(31, 40, 2):
            cv.set_px(bx, by, cv.c("cha", 3))
    # Freshly caught fish tails & bellies peeking from basket top
    cv.fill_ellipse(34, 18.5, 2.8, 1.3, cv.c("steel", 5))
    cv.fill_ellipse(37, 19.0, 2.5, 1.2, cv.c("red", 4))
    cv.set_px(33, 18, cv.c("white", 6))
    cv.set_px(39, 18, cv.c("steel", 6))
    return cv


def draw_07_smoked_salmon_rack(ramps: dict) -> Canvas:
    """3x2 (48x32): 눈 쌓인 통나무 가로대에 붉은 연어와 북방 건어물을 매단 훈제 덕장."""
    cv = Canvas(3, 2, ramps)
    snow_drift_pad(cv, 24, 27, 21.0, 3.8, seed=701)

    # Low stone-ringed alder-wood smoke pit in center-bottom
    cv.fill_ellipse(24, 26, 8.5, 3.0, cv.c("stone", 0))
    cv.fill_ellipse(24, 25.5, 7.2, 2.3, cv.c("stone", 3))
    cv.fill_ellipse(24, 25.5, 5.2, 1.5, cv.c("darkwood", 1))
    cv.fill_ellipse(23, 25.5, 3.0, 1.0, cv.c("orange", 4))
    cv.set_px(24, 25, cv.c("yellow", 5))
    # Stone nodules around fire ring
    for ang_i in range(8):
        ang = 2.0 * math.pi * ang_i / 8.0
        sx = int(round(24 + 7.2 * math.cos(ang)))
        sy = int(round(25.8 + 2.3 * math.sin(ang)))
        cv.fill_ellipse(sx, sy, 1.6, 1.1, cv.c("stone", 4 if sy < 26 else 2))

    # Back leg & front leg pairs of 3/4 spruce log A-frame trestles (left & right)
    cv.line(9, 6, 13, 26, cv.c("darkwood", 1), thick=2)
    cv.line(39, 6, 35, 26, cv.c("darkwood", 1), thick=2)
    cv.line(9, 6, 5, 28, cv.c("wood", 3), thick=3)
    cv.line(8, 6, 4, 28, cv.c("wood", 0), thick=1)
    cv.line(39, 6, 43, 28, cv.c("wood", 2), thick=3)
    cv.line(40, 6, 44, 28, cv.c("wood", 0), thick=1)

    # Main horizontal top spruce pole + snow cap along top
    cv.box34(5, 5, 38, 2, 3, "cha", seed=707, grain="wood")
    snow_cap_strip(cv, 6, 3, 36, 2, icicles=True, seed=709)

    # 5 hanging split crimson-salmon fillets & cured whitefish on twine loops
    fish_specs = [
        (12, "red", True),
        (18, "orange", True),
        (24, "red", True),
        (30, "cream", False),
        (35, "red", True),
    ]
    for fx, rp, is_salmon in fish_specs:
        cv.vline(fx, 8, 10, cv.c("straw", 4))
        # Split tail V at top + cured fillet body
        cv.set_px(fx - 1, 10, cv.c("steel", 4))
        cv.set_px(fx + 1, 10, cv.c("steel", 5))
        for fy in range(11, 21):
            hw = 2 if 12 <= fy <= 18 else 1
            for dx in range(-hw, hw + 1):
                if abs(dx) == hw:
                    col = cv.c("wood", 0)
                elif is_salmon:
                    col = cv.c("pink", 4) if (fy % 3 == 0 and dx == 0) else cv.c(rp, 4 if dx <= 0 else 2)
                else:
                    col = cv.c("cream", 5 if dx <= 0 else 3)
                cv.set_px(fx + dx, fy, col)

    # Curling smoke wisps rising gently past salmon + small wooden salt tub on left
    for wx, wy in ((21, 22), (22, 20), (26, 21), (25, 19)):
        cv.set_px(wx, wy, cv.c("kinari", 4))
    cv.cylinder34(9, 23, 3, 1, 4, "cedar", rim_ramp="wood", liquid_ramp="white", seed=713)
    return cv


def draw_08_arctic_pack_sled(ramps: dict) -> Canvas:
    """3x2 (48x32): 방수 천막과 밧줄 등잔 곡괭이를 단단히 묶은 설원 탐사 짐썰매."""
    cv = Canvas(3, 2, ramps)
    snow_drift_pad(cv, 24, 27, 21.5, 3.8, seed=801)

    # Long expedition toboggan runners + upturned brush-bow at front-right (x=38..45)
    for ry in (24, 28):
        cv.hline(5, 39, ry, cv.c("steel", 1))
        cv.hline(6, 38, ry - 1, cv.c("cha", 5))
        cv.line(39, ry, 44, ry - 6, cv.c("cha", 4), thick=2)
        cv.line(40, ry, 45, ry - 6, cv.c("wood", 0), thick=1)
    cv.line(44, 18, 44, 22, cv.c("straw", 3))
    cv.box34(6, 18, 33, 4, 3, "wood", seed=803, grain="wood")

    # Wooden supply crate at rear-left (x=7..18, y=9..19)
    cv.box34(7, 9, 11, 4, 7, "cha", seed=805, grain="wood")
    snow_cap_strip(cv, 7, 8, 9, 2, seed=807)

    # Bulky 3/4 mounded oiled waterproof canvas tarp (center x=15..36, y=6..19)
    cv.fill_ellipse(25, 14, 11.0, 6.0, cv.c("midori", 0))
    cv.fill_ellipse(25, 13.2, 10.2, 5.2, cv.c("midori", 3))
    cv.fill_ellipse(24, 11.2, 8.8, 3.8, cv.c("midori", 5))
    cv.fill_ellipse(23, 10.0, 6.0, 2.4, cv.c("midori", 6))
    # Snow patch on top of canvas bundle + criss-cross hemp tie-down ropes
    snow_cap_strip(cv, 19, 7, 10, 2, seed=809)
    for rx_rope in (19, 25, 31):
        cv.line(rx_rope - 2, 8, rx_rope + 1, 20, cv.c("straw", 4))
        cv.line(rx_rope - 1, 8, rx_rope + 2, 20, cv.c("wood", 1))

    # Coiled hemp climbing rope on rear corner + strapped steel mountaineering pickaxe on side
    cv.fill_ellipse(11, 17, 3.4, 2.0, cv.c("wood", 0))
    cv.fill_ellipse(11, 16.6, 2.6, 1.4, cv.c("straw", 4))
    cv.set_px(11, 16, cv.c("wood", 1))
    # Pickaxe handle & curved steel head across front of tarp
    cv.line(16, 17, 32, 13, cv.c("cha", 6), thick=2)
    cv.line(16, 18, 32, 14, cv.c("wood", 0), thick=1)
    cv.line(29, 10, 34, 17, cv.c("steel", 5), thick=2)
    cv.set_px(29, 9, cv.c("steel", 6))
    cv.set_px(34, 18, cv.c("steel", 2))

    # Warm glowing brass expedition lantern on front wooden post (x=39..43, y=9..17)
    cv.vline(39, 9, 19, cv.c("darkwood", 1))
    cv.hline(39, 42, 9, cv.c("steel", 2))
    cv.fill_rect(40, 11, 4, 5, cv.c("steel", 0))
    cv.fill_rect(41, 12, 2, 3, cv.c("orange", 4))
    cv.set_px(41, 12, cv.c("yellow", 5))
    cv.hline(40, 43, 10, cv.c("steel", 4))
    return cv


def draw_09_frozen_hero_statue(ramps: dict) -> Canvas:
    """2x3 (32x48): 투명한 푸른 빙결 수정 속에 고대 전사의 검과 방패가 얼어붙은 동상."""
    cv = Canvas(2, 3, ramps)
    snow_drift_pad(cv, 16, 42, 13.5, 4.5, seed=901)
    fjord_plinth(cv, 5, 34, 22, 4, 7, seed=903)

    # Flanking small blue glacier crystal spikes at base
    cv.crystal_spire(8, 36, 3, 9, "glass", tilt=-2)
    cv.crystal_spire(24, 36, 3, 8, "glass", tilt=2)

    # Tall translucent 3/4 glacier crystal prism block (x=7..25, y=3..35)
    # Left lit facet, top 3/4 crystal crown bevel, right shaded facet
    cv.fill_poly([(16, 2), (7, 8), (8, 35), (16, 36), (24, 35), (25, 9)], cv.c("glass", 1))
    cv.fill_poly([(16, 3), (8, 8), (9, 34), (16, 35)], cv.c("glass", 5))
    cv.fill_poly([(16, 3), (24, 9), (23, 34), (16, 35)], cv.c("glass", 3))
    # Distinct 3/4 top crystal facet plane
    cv.fill_poly([(16, 3), (9, 8), (16, 11), (23, 9)], cv.c("coolwhite", 5))
    cv.line(9, 8, 16, 11, cv.c("white", 6))
    cv.line(16, 11, 23, 9, cv.c("glass", 6))

    # Ancient hero silhouette + raised sword & emblazoned shield encased inside the ice!
    # Horned steel helm & shoulders (x=12..19, y=12..29)
    cv.fill_ellipse(15, 15, 2.6, 2.8, cv.c("navy", 2))
    cv.line(12, 13, 10, 11, cv.c("cream", 4))
    cv.line(18, 13, 20, 11, cv.c("cream", 3))
    cv.fill_rect(12, 18, 7, 11, cv.c("navy", 1))
    cv.fill_rect(13, 19, 5, 9, cv.c("steel", 3))
    # Raised ancient broadsword on left-center (x=12, y=7..23)
    cv.vline(12, 8, 22, cv.c("steel", 5))
    cv.vline(13, 9, 22, cv.c("blue", 4))
    cv.hline(10, 14, 19, cv.c("yellow", 4))
    # Round warrior shield held in front-right (cx=18, cy=23, r=4)
    viking_shield(cv, 18, 23, 4, "red", "yellow")

    # Diagonal translucent ice refraction streaks & frost highlights OVER the encased hero!
    cv.line(9, 14, 21, 26, cv.c("glass", 6))
    cv.line(10, 15, 22, 27, cv.c("white", 6))
    cv.line(11, 22, 19, 30, cv.c("glass", 5))
    cv.vline(16, 11, 34, cv.c("coolwhite", 4))
    snow_cap_strip(cv, 10, 3, 7, 2, seed=911)
    return cv


def draw_10_hot_spring_footbath(ramps: dict) -> Canvas:
    """3x2 (48x32): 하얀 김이 피어오르는 옥빛 온천수와 눈 쌓인 삼나무 족욕 수조."""
    cv = Canvas(3, 2, ramps)
    snow_drift_pad(cv, 24, 26, 21.5, 4.5, seed=1001)

    # Main 3/4 rectangular cedar-plank hot-spring tub (x=8..40, y=9..27)
    cv.box34(8, 9, 32, 11, 8, "cedar", seed=1003, grain="wood")
    # Forged iron corner bands around cedar tub exterior
    for by in (21, 25):
        cv.hline(8, 39, by, cv.c("steel", 1))
    for bx in (8, 39):
        cv.vline(bx, 9, 26, cv.c("wood", 0))

    # Recessed inner cedar wall + wide 3/4 jade-turquoise hot spring water plane!
    cv.fill_rect(11, 11, 26, 7, cv.c("wood", 2))
    cv.fill_rect(11, 12, 26, 6, cv.c("teal", 2))
    cv.fill_ellipse(24, 15, 12.5, 2.8, cv.c("teal", 3))
    cv.fill_ellipse(23, 14.8, 9.5, 2.1, cv.c("teal", 4))
    cv.fill_ellipse(21, 14.5, 5.5, 1.3, cv.c("teal", 5))
    # Water ripples + floating small cedar bath bucket inside tub
    cv.stroke_ellipse(18, 15, 3.8, 1.2, cv.c("white", 5))
    cv.fill_ellipse(31, 15.5, 2.4, 1.3, cv.c("cha", 5))
    cv.fill_ellipse(31, 15.2, 1.5, 0.8, cv.c("teal", 5))

    # Snow-capped fjord boulders at upper-left with wooden hot-water spout pouring in!
    cv.fill_ellipse(9, 11, 5.5, 4.2, cv.c("stone", 1))
    cv.fill_ellipse(9, 10.2, 4.6, 3.3, cv.c("stone", 4))
    snow_cap_strip(cv, 5, 6, 8, 2, seed=1007)
    # Wooden spout + pouring jade water stream + splash
    cv.line(10, 10, 15, 12, cv.c("cha", 5), thick=2)
    cv.vline(15, 12, 15, cv.c("teal", 5))
    cv.set_px(15, 15, cv.c("white", 6))

    # Snow patches resting on outer cedar rim bench + wooden step bench in front
    snow_cap_strip(cv, 29, 8, 11, 2, seed=1009)
    cv.box34(15, 25, 18, 2, 3, "cha", seed=1011, grain="wood")

    # Crisp rising white steam wisps above hot jade water
    for sx, sy in ((19, 8), (18, 6), (19, 4), (26, 9), (27, 7), (26, 5), (33, 7), (32, 5)):
        cv.set_px(sx, sy, cv.c("white", 6 if sy % 2 == 0 else 4))
    return cv


def draw_11_snow_pine_waypost(ramps: dict) -> Canvas:
    """2x3 (32x48): 흰 눈이 소복한 가문비나무 기둥에 주황빛 철제 등불을 매단 설원 이정표."""
    cv = Canvas(2, 3, ramps)
    snow_drift_pad(cv, 16, 42, 12.5, 4.2, seed=1101)
    # Stacked fjord stones & snowy spruce bush around base
    cv.fill_ellipse(15, 40, 6.5, 3.0, cv.c("stone", 1))
    cv.fill_ellipse(14.5, 39.2, 5.2, 2.2, cv.c("stone", 4))
    spruce_tuft(cv, 9, 39, 4, 3, snow=True)
    spruce_tuft(cv, 22, 40, 3, 2, snow=True)

    # Tall squared 3/4 dark-spruce post (x=13..17, y=6..40) with carved chevron band
    cv.box34(13, 6, 5, 2, 34, "wood", seed=1103, grain="wood")
    for ry in (22, 24):
        cv.hline(13, 17, ry, cv.c("red", 4))
    cv.hline(13, 17, 36, cv.c("steel", 2))
    snow_cap_strip(cv, 12, 4, 7, 2, seed=1105)

    # Left directional arrow sign-plank (x=3..14, y=11..17) with snow top — zero text!
    cv.fill_poly([(2, 14), (6, 11), (14, 11), (14, 17), (6, 17)], cv.c("darkwood", 0))
    cv.fill_poly([(3, 14), (6, 12), (13, 12), (13, 16), (6, 16)], cv.c("cha", 5))
    # Painted Nordic compass diamond emblem on plank
    cv.set_px(8, 14, cv.c("red", 3))
    cv.set_px(9, 13, cv.c("yellow", 5))
    cv.set_px(9, 15, cv.c("yellow", 4))
    cv.set_px(10, 14, cv.c("red", 3))
    snow_cap_strip(cv, 5, 10, 9, 2, seed=1107)

    # Right forged iron scroll arm (x=18..26, y=9..14) + warm hanging iron lantern!
    cv.hline(18, 26, 10, cv.c("steel", 1))
    cv.hline(18, 25, 9, cv.c("steel", 4))
    cv.line(18, 14, 23, 10, cv.c("steel", 2))
    cv.vline(25, 10, 13, cv.c("steel", 1))

    # Octagonal iron lantern (cx=25, y=13..23) + snow cap + warm amber glow
    cv.fill_poly([(22, 15), (25, 13), (28, 15), (22, 15)], cv.c("steel", 2))
    snow_cap_strip(cv, 22, 12, 7, 2, seed=1109)
    cv.fill_rect(22, 15, 7, 7, cv.c("kuro", 0))
    cv.fill_rect(23, 16, 5, 5, cv.c("orange", 4))
    cv.fill_rect(24, 17, 3, 3, cv.c("yellow", 5))
    cv.vline(25, 15, 21, cv.c("kuro", 1))
    cv.hline(23, 27, 22, cv.c("steel", 3))
    cv.set_px(25, 23, cv.c("steel", 1))
    # Warm lantern light cast on post right side & snow below
    for ly in range(15, 24):
        cv.set_px(17, ly, cv.c("cha", 6))
    cv.fill_ellipse(24, 41, 3.5, 1.4, cv.c("yellow", 4))
    return cv


def draw_12_dwarven_frost_anvil(ramps: dict) -> Canvas:
    """3x2 (48x32): 청록 룬 문양 모루와 달궈진 강철괴 나무 물통을 갖춘 북방 야외 단조대."""
    cv = Canvas(3, 2, ramps)
    snow_drift_pad(cv, 24, 27, 21.5, 4.0, seed=1201)
    # Dark stone forge paving pad bordered by snow
    cv.box34(6, 21, 36, 5, 3, "flagstone", seed=1203, grain="stone")
    snow_cap_strip(cv, 5, 20, 8, 2, seed=1205)
    snow_cap_strip(cv, 36, 20, 7, 2, seed=1207)

    # Wide iron-banded oak stump base under anvil (cx=19, y=15..24)
    cv.cylinder34(19, 15, 8, 3, 9, "wood", rim_ramp="cedar", seed=1209)
    cv.hline(12, 26, 19, cv.c("steel", 2))
    cv.hline(12, 26, 20, cv.c("steel", 0))

    # Massive 3/4 Dwarven horned steel anvil (x=7..29, y=6..16)
    # Tapered horn on left (x=7..13), wide flat 3/4 top face (x=13..28, y=6..11), waist & flared feet
    cv.fill_poly([(6, 9), (13, 6), (28, 6), (29, 11), (13, 11)], cv.c("steel", 0))
    cv.fill_poly([(7, 9), (13, 7), (27, 7), (28, 10), (13, 10)], cv.c("steel", 5))
    cv.hline(14, 26, 8, cv.c("steel", 6))
    cv.hline(13, 27, 10, cv.c("steel", 4))
    cv.set_px(25, 8, cv.c("kuro", 0))  # hardy hole on top face
    # Anvil waist & heavy feet (y=11..16) planted firmly onto oak stump top
    cv.fill_rect(14, 11, 11, 4, cv.c("steel", 2))
    cv.vline(14, 11, 15, cv.c("kuro", 0))
    cv.vline(24, 11, 15, cv.c("kuro", 0))
    cv.fill_rect(12, 14, 15, 3, cv.c("steel", 1))
    cv.hline(12, 26, 16, cv.c("kuro", 0))
    # Glowing cyan frost-rune engraved on anvil waist!
    cv.hline(17, 21, 12, cv.c("teal", 5))
    cv.vline(19, 11, 14, cv.c("glass", 6))
    cv.set_px(19, 12, cv.c("white", 6))

    # Red-hot glowing steel bar + Dwarven smithing hammer on anvil top plane!
    cv.line(15, 8, 21, 9, cv.c("orange", 5), thick=2)
    cv.set_px(17, 8, cv.c("yellow", 5))
    cv.set_px(15, 8, cv.c("red", 4))
    cv.line(22, 5, 26, 9, cv.c("cha", 5))
    cv.fill_rect(21, 4, 3, 2, cv.c("steel", 4))

    # Right side: iron-hooped wooden quenching slack-tub barrel with icy water + tongs (cx=36)
    cv.cylinder34(36, 13, 6, 3, 10, "cha", rim_ramp="wood", liquid_ramp="glass", seed=1213)
    for hy in (16, 20):
        cv.hline(31, 41, hy, cv.c("steel", 2))
    # Floating ice chunk & steam wisp in slack-tub + leaning iron tongs
    cv.set_px(35, 13, cv.c("white", 6))
    cv.set_px(36, 10, cv.c("white", 5))
    cv.line(30, 10, 32, 22, cv.c("kuro", 1))
    cv.line(31, 10, 31, 22, cv.c("steel", 3))
    return cv


def draw_13_polar_bear_chieftain_seat(ramps: dict) -> Canvas:
    """2x3 (32x48): 흰 곰 모피와 사슴 뿔 등받이를 장식한 북방 족장 통나무 의자."""
    cv = Canvas(2, 3, ramps)
    snow_drift_pad(cv, 16, 43, 13.5, 4.0, seed=1301)
    # 3/4 Timber dais step with crimson clan runner rug
    cv.box34(4, 36, 24, 4, 5, "wood", seed=1303, grain="wood")
    cv.fill_rect(12, 36, 8, 9, cv.c("red", 3))
    cv.vline(12, 36, 44, cv.c("yellow", 4))
    cv.vline(19, 36, 44, cv.c("yellow", 4))

    # Sweeping stag antlers crowning the backrest top (y=2..13, x=4..27)
    for side in (-1, 1):
        ax0 = 16 + side * 3
        cv.line(ax0, 11, 16 + side * 10, 4, cv.c("cream", 4), thick=2)
        cv.line(ax0, 12, 16 + side * 10, 5, cv.c("wood", 1), thick=1)
        # Antler tines pointing upward
        for tx, ty in ((6, 7), (8, 5), (10, 4)):
            cv.line(16 + side * tx, ty + 2, 16 + side * tx, ty - 2, cv.c("cream", 5))
            cv.set_px(16 + side * tx, ty - 2, cv.c("white", 6))

    # Tall carved timber throne backrest & heavy log armrests
    cv.box34(8, 10, 16, 3, 22, "darkwood", seed=1307, grain="wood")
    # Plush white polar-bear pelt draped over backrest, 3/4 seat plane, and front apron!
    cv.fill_ellipse(16, 20, 7.2, 8.2, cv.c("coolwhite", 1))
    cv.fill_ellipse(16, 19.5, 6.2, 7.4, cv.c("white", 4))
    for fy in range(15, 24, 2):
        for fx in range(11, 21, 2):
            if h2d(fx, fy, 1309) % 3 == 0:
                cv.set_px(fx, fy, cv.c("white", 6 if fx < 16 else 3))
                cv.set_px(fx + 1, fy + 1, cv.c("coolwhite", 3))
    # Sculpted 3/4 polar-bear head crest resting at top of backrest (cx=16, cy=11)
    cv.fill_ellipse(13, 9, 1.8, 1.8, cv.c("coolwhite", 3))
    cv.fill_ellipse(19, 9, 1.8, 1.8, cv.c("coolwhite", 3))
    cv.fill_ellipse(16, 11, 4.2, 3.4, cv.c("coolwhite", 1))
    cv.fill_ellipse(16, 10.6, 3.5, 2.8, cv.c("white", 6))
    cv.set_px(14, 10, cv.c("ink", 0))
    cv.set_px(18, 10, cv.c("ink", 0))
    cv.fill_rect(15, 12, 2, 2, cv.c("ink", 0))

    # Left & right heavy carved log armrests (y=22..37) + polar bear paws draped over front
    cv.box34(6, 23, 5, 4, 14, "cha", seed=1311, grain="wood")
    cv.box34(21, 23, 5, 4, 14, "cha", seed=1313, grain="wood")

    # Distinct 3/4 horizontal fur seat cushion plane (x=11..20, y=24..30) with backrest crease!
    cv.hline(11, 20, 24, cv.c("coolwhite", 1))
    cv.hline(11, 20, 25, cv.c("coolwhite", 3))
    cv.fill_rect(11, 26, 10, 5, cv.c("white", 5))
    cv.hline(12, 19, 27, cv.c("white", 6))
    cv.hline(11, 20, 30, cv.c("coolwhite", 2))
    # Shaggy pelt apron hanging below seat lip (y=31..37) + front wooden seat rail
    cv.fill_rect(11, 31, 10, 4, cv.c("wood", 2))
    cv.fill_poly([(12, 31), (19, 31), (18, 37), (13, 37)], cv.c("coolwhite", 4))
    cv.vline(15, 32, 36, cv.c("white", 6))
    # Clawed polar bear paws hanging over armrests + brass studs
    cv.fill_ellipse(8, 28, 2.0, 2.4, cv.c("white", 5))
    cv.fill_ellipse(23, 28, 2.0, 2.4, cv.c("coolwhite", 4))
    cv.set_px(7, 30, cv.c("ink", 1))
    cv.set_px(9, 30, cv.c("ink", 1))
    cv.set_px(22, 30, cv.c("ink", 1))
    cv.set_px(24, 30, cv.c("ink", 1))
    cv.set_px(8, 33, cv.c("yellow", 5))
    cv.set_px(23, 33, cv.c("yellow", 5))
    return cv


def draw_14_snowbound_firewood_shed(ramps: dict) -> Canvas:
    """3x2 (48x32): 눈 덮인 경사 지붕 아래 자작나무 장작더미와 도끼 그루터기를 둔 장작간."""
    cv = Canvas(3, 2, ramps)
    snow_drift_pad(cv, 23, 27, 21.5, 4.0, seed=1401)

    # Shed timber floor & corner posts (x=4..34, y=6..27)
    cv.box34(4, 23, 30, 3, 3, "wood", seed=1403, grain="wood")
    for px in (5, 31):
        cv.box34(px, 8, 3, 2, 17, "darkwood", seed=1405 + px, grain="wood")

    # Tightly stacked split silver-birch & oak firewood logs inside shed (x=8..30, y=11..24)
    cv.fill_rect(8, 11, 23, 13, cv.c("darkwood", 0))
    for row_i, ly in enumerate(range(23, 11, -3)):
        x_start = 9 + (row_i % 2)
        for lx in range(x_start, 30, 3):
            is_birch = (lx + row_i) % 2 == 0
            # Short 3/4 bark cylinder top + bright circular end-grain cut face
            cv.set_px(lx, ly - 2, cv.c("white" if is_birch else "wood", 4))
            cv.fill_ellipse(lx, ly, 1.4, 1.3, cv.c("wood", 0))
            cv.fill_ellipse(
                lx,
                ly,
                1.0,
                0.9,
                cv.c("cream" if is_birch else "cha", 5 if is_birch else 6),
            )

    # Wide 3/4 sloped plank roof blanketed in thick snowdrift cap + icicles (x=3..35, y=2..11)
    cv.box34(3, 4, 32, 5, 3, "cedar", seed=1409, grain="wood")
    snow_cap_strip(cv, 3, 2, 32, 5, icicles=True, seed=1411)

    # Foreground right (cx=40, y=18..28): broad chopping block stump + embedded steel axe!
    cv.cylinder34(40, 20, 5, 2, 7, "wood", rim_ramp="cedar", seed=1413)
    cv.stroke_ellipse(40, 20, 3.2, 1.2, cv.c("cha", 4))
    # Steel splitting axe blade wedged into stump top + angled hickory handle
    cv.fill_poly([(38, 16), (42, 17), (41, 20), (38, 20)], cv.c("steel", 4))
    cv.line(38, 16, 42, 17, cv.c("steel", 6))
    cv.line(40, 17, 45, 10, cv.c("cha", 6), thick=2)
    cv.line(40, 18, 45, 11, cv.c("wood", 1), thick=1)
    return cv


def draw_15_aurora_prism_cluster(ramps: dict) -> Canvas:
    """2x3 (32x48): 눈밭 바위 위로 청록과 보랏빛 오로라 광채가 솟아난 마석 군락."""
    cv = Canvas(2, 3, ramps)
    snow_drift_pad(cv, 16, 42, 13.5, 4.5, seed=1501)
    # Glowing aurora bounce tint on the snowbank (left teal, right violet-pink)
    cv.fill_ellipse(11, 41, 5.5, 2.0, cv.c("teal", 4))
    cv.fill_ellipse(21, 41, 5.5, 2.0, cv.c("pink", 4))

    # Jagged dark fjord crag boulder base (cx=16, y=32..41)
    cv.fill_ellipse(16, 37, 11.5, 4.5, cv.c("kuro", 0))
    cv.fill_ellipse(16, 36.2, 10.2, 3.8, cv.c("stone", 2))
    cv.fill_ellipse(14, 35.0, 6.5, 2.4, cv.c("white", 5))

    # Radial cluster of 7 faceted 3/4 mana prisms (aurora cyan, glacier blue, & violet-rose!)
    cv.crystal_spire(6, 36, 2, 11, "glass", tilt=-3)
    cv.crystal_spire(26, 36, 2, 12, "navy", tilt=3)
    cv.crystal_spire(9, 37, 3, 18, "teal", tilt=-2)
    cv.crystal_spire(23, 37, 3, 19, "pink", tilt=2)
    cv.crystal_spire(12, 38, 4, 26, "pink", tilt=-1)
    cv.crystal_spire(20, 38, 4, 27, "glass", tilt=1)
    # Tall central hero prism with crisp 3/4 top bevel crown (cx=16, y=5..38)
    cv.fill_poly([(16, 4), (11, 10), (12, 38), (16, 39), (20, 38), (21, 10)], cv.c("navy", 0))
    cv.fill_poly([(16, 5), (12, 10), (13, 37), (16, 38)], cv.c("teal", 4))
    cv.fill_poly([(16, 5), (20, 10), (19, 37), (16, 38)], cv.c("pink", 3))
    # Crisp 3/4 top bevel plane on central prism
    cv.fill_poly([(16, 5), (12, 10), (16, 13), (20, 10)], cv.c("glass", 6))
    cv.line(12, 10, 16, 13, cv.c("white", 6))
    cv.line(16, 13, 16, 37, cv.c("white", 6))

    # Luminous star-cross sparkles & soft aurora shimmer motes around prism tips
    for sx, sy, col_r in ((16, 3, "teal"), (9, 15, "teal"), (23, 14, "pink"), (6, 21, "glass"), (26, 20, "pink")):
        cv.set_px(sx, sy, cv.c("white", 6))
        cv.set_px(sx - 1, sy, cv.c(col_r, 5))
        cv.set_px(sx + 1, sy, cv.c(col_r, 5))
        cv.set_px(sx, sy - 1, cv.c(col_r, 4))
    return cv


def draw_16_reindeer_hay_manger(ramps: dict) -> Canvas:
    """3x2 (48x32): 눈 쌓인 통나무 지붕 아래 노란 건초와 물통을 채운 순록 여물통."""
    cv = Canvas(3, 2, ramps)
    snow_drift_pad(cv, 24, 27, 21.5, 3.8, seed=1601)

    # Back & front spruce timber posts supporting canopy roof
    for px in (7, 31):
        cv.box34(px, 7, 3, 2, 19, "darkwood", seed=1603 + px, grain="wood")

    # Long 3/4 wooden fodder trough (x=6..34, y=14..25) with splayed leg trestles
    cv.box34(6, 15, 28, 5, 6, "wood", seed=1607, grain="wood")
    for tx in (9, 30):
        cv.vline(tx, 20, 26, cv.c("darkwood", 1))

    # Lush mounded golden-yellow hay filling the 3/4 top trough plane & spilling over!
    cv.fill_ellipse(20, 16.5, 12.5, 3.2, cv.c("yellow", 2))
    cv.fill_ellipse(20, 15.8, 11.5, 2.6, cv.c("orange", 4))
    cv.fill_ellipse(19, 15.2, 9.8, 2.0, cv.c("yellow", 4))
    for hx in range(9, 31, 2):
        hy = 15 + (h2d(hx, 15, 1609) % 3)
        cv.line(hx, hy, hx + (1 if hx % 4 == 0 else -1), hy + 3, cv.c("yellow", 5))

    # Sloped 3/4 spruce-log canopy roof above trough blanketed in thick snow + icicles
    cv.box34(4, 4, 32, 4, 3, "cha", seed=1611, grain="wood")
    snow_cap_strip(cv, 4, 2, 32, 4, icicles=True, seed=1613)

    # Hanging mineral salt block on rope under roof right corner
    cv.vline(33, 8, 12, cv.c("straw", 4))
    cv.box34(32, 12, 3, 2, 2, "pink", seed=1615, grain="stone")

    # Right side (cx=40, y=17..26): wooden stave water bucket with icy blue water top!
    cv.cylinder34(40, 18, 5, 2, 8, "cedar", rim_ramp="wood", liquid_ramp="glass", seed=1617)
    cv.hline(36, 44, 21, cv.c("steel", 2))
    cv.hline(36, 44, 24, cv.c("steel", 1))
    cv.set_px(39, 18, cv.c("white", 6))
    return cv


def draw_17_frost_supply_chest(ramps: dict) -> Canvas:
    """2x2 (32x32): 고드름과 흰 눈이 얹힌 무쇠 징 장식 북방 보급 보물상자."""
    cv = Canvas(2, 2, ramps)
    snow_drift_pad(cv, 16, 26, 13.5, 4.2, seed=1701)

    # Heavy 3/4 Nordic oak supply chest (x=4..28, y=7..25): vaulted 3/4 top lid + plank front
    cv.box34(4, 8, 24, 7, 10, "cha", seed=1703, grain="wood")
    # Vaulted arch highlight along 3/4 lid top
    cv.fill_ellipse(16, 9, 11.0, 2.5, cv.c("cha", 5))
    cv.hline(6, 25, 14, cv.c("darkwood", 0))  # lid seam

    # Heavy forged steel strapping bands + corner brackets + rivets
    for sx in (5, 11, 20, 26):
        cv.vline(sx, 8, 24, cv.c("steel", 2 if sx in (5, 26) else 4))
        cv.vline(sx + 1 if sx < 26 else sx - 1, 8, 24, cv.c("steel", 0))
        cv.set_px(sx, 10, cv.c("steel", 6))
        cv.set_px(sx, 19, cv.c("steel", 6))
    cv.hline(4, 27, 24, cv.c("steel", 0))

    # Central iron shield lockplate with brass padlock & frost-rune glint (cx=16, y=13..20)
    cv.fill_rect(14, 13, 5, 6, cv.c("steel", 1))
    cv.fill_rect(15, 14, 3, 4, cv.c("yellow", 4))
    cv.set_px(16, 15, cv.c("teal", 5))
    cv.set_px(16, 16, cv.c("white", 6))

    # Pillowy snowdrift cap draped across left-to-center 3/4 lid + gleaming icicles on front lip!
    snow_cap_strip(cv, 5, 6, 17, 4, icicles=True, seed=1707)
    # Small blue frost crystal cluster at bottom-left chest corner
    cv.crystal_spire(6, 26, 2, 6, "glass", tilt=-1)
    return cv


def draw_18_ice_griffin_pedestal(ramps: dict) -> Canvas:
    """2x3 (32x48): 반투명 하늘빛 통얼음을 깎아 날개 편 그리핀을 조각한 빙하 석대."""
    cv = Canvas(2, 3, ramps)
    snow_drift_pad(cv, 16, 43, 13.0, 4.2, seed=1801)
    fjord_plinth(cv, 5, 33, 22, 4, 8, seed=1803)
    # Chiseled glacier-ice sub-plinth (x=8..24, y=29..34)
    cv.box34(8, 29, 16, 3, 3, "glass", seed=1805, grain="stone")

    # Sweeping left & right sculpted crystalline ice wings (y=5..25)
    # Left wing (lit cyan-white)
    cv.fill_poly([(14, 19), (3, 7), (4, 16), (8, 23), (14, 24)], cv.c("glass", 2))
    cv.fill_poly([(13, 19), (4, 8), (5, 15), (9, 22), (13, 23)], cv.c("glass", 5))
    for wy in (10, 14, 18):
        cv.line(5, wy, 13, wy + 3, cv.c("white", 6))
    # Right wing (deeper glacier blue with crisp white top edge)
    cv.fill_poly([(18, 19), (29, 7), (28, 16), (24, 23), (18, 24)], cv.c("glass", 1))
    cv.fill_poly([(19, 19), (28, 8), (27, 15), (23, 22), (19, 23)], cv.c("glass", 4))
    cv.line(18, 19, 28, 8, cv.c("coolwhite", 5))
    for wy in (11, 15, 19):
        cv.line(19, wy + 3, 27, wy, cv.c("glass", 6))

    # Proud 3/4 ice griffin body, lion hindquarters, foretalons & eagle head!
    cv.fill_ellipse(16, 24, 5.2, 5.5, cv.c("glass", 2))
    cv.fill_ellipse(15.5, 23.5, 4.2, 4.6, cv.c("glass", 5))
    cv.fill_ellipse(15, 22, 2.8, 3.0, cv.c("coolwhite", 5))
    # Eagle head & hooked beak facing 3/4 front-left (cx=15, cy=13)
    cv.fill_ellipse(15, 13, 3.4, 3.2, cv.c("glass", 5))
    cv.fill_ellipse(14.5, 12.5, 2.5, 2.2, cv.c("white", 6))
    # Hooked crystalline beak + ear tufts + glowing blue eye
    cv.fill_poly([(10, 14), (13, 12), (13, 15)], cv.c("coolwhite", 5))
    cv.set_px(10, 15, cv.c("white", 6))
    cv.set_px(14, 12, cv.c("blue", 2))
    cv.line(16, 10, 19, 8, cv.c("white", 6))
    # Talons planted on plinth lip + curled lion tail on right
    cv.fill_rect(12, 28, 3, 2, cv.c("coolwhite", 5))
    cv.fill_rect(17, 28, 3, 2, cv.c("glass", 6))
    cv.line(20, 27, 24, 24, cv.c("glass", 5))
    return cv


def draw_19_viking_oath_arch(ramps: dict) -> Canvas:
    """3x3 (48x48, mode='arch'): 붉은 매듭 문양 통나무 기둥과 눈 덮인 들보를 얹은 북방 맹세 아치문."""
    cv = Canvas(3, 3, ramps)
    # Left & right grounded snow + fjord-stone column bases (center x=14..33 stays 100% open!)
    snow_drift_pad(cv, 8, 43, 6.5, 3.2, seed=1901)
    snow_drift_pad(cv, 40, 43, 6.5, 3.2, seed=1903)
    fjord_plinth(cv, 3, 37, 10, 3, 6, seed=1905, snow_corners=False)
    fjord_plinth(cv, 35, 37, 10, 3, 6, seed=1907, snow_corners=False)

    # Thick carved spruce-log pillars on left (x=5..11) and right (x=37..43), y=12..38
    for px in (5, 37):
        cv.box34(px, 12, 6, 2, 26, "wood", seed=1909 + px, grain="wood")
        # Crimson & gold Nordic knotwork bands woven down the timber posts
        for ky in range(17, 34, 4):
            cv.hline(px + 1, px + 4, ky, cv.c("red", 4))
            cv.hline(px + 1, px + 4, ky + 1, cv.c("orange", 4))
            cv.set_px(px + 2, ky, cv.c("yellow", 5))
            cv.set_px(px + 3, ky + 1, cv.c("red", 2))
        # Iron reinforcement collars
        cv.hline(px, px + 5, 15, cv.c("steel", 3))
        cv.hline(px, px + 5, 35, cv.c("steel", 2))

    # Curved timber arch knee-braces high under the lintel (leaving y>=18, x=14..33 clear!)
    cv.fill_poly([(11, 13), (18, 13), (11, 20)], cv.c("cha", 4))
    cv.line(11, 20, 18, 13, cv.c("darkwood", 0))
    cv.fill_poly([(37, 13), (30, 13), (37, 20)], cv.c("cha", 3))
    cv.line(37, 20, 30, 13, cv.c("darkwood", 0))

    # Massive 3/4 double-beam lintel spanning top (x=2..46, y=4..14) + dragon-horn finials
    cv.box34(2, 5, 44, 5, 5, "darkwood", seed=1915, grain="wood")
    cv.hline(4, 43, 11, cv.c("red", 3))
    # Outward-curving carved horn/prow finials on both upper ends
    cv.line(3, 6, 0, 2, cv.c("cha", 5), thick=2)
    cv.line(44, 6, 47, 2, cv.c("cha", 4), thick=2)
    # Thick snowdrift blanket along lintel top + icicles
    snow_cap_strip(cv, 3, 2, 42, 4, icicles=True, seed=1917)

    # Central glowing frost-oath keystone plaque + flanking Viking round shields!
    cv.box34(21, 7, 6, 2, 7, "stone", seed=1919, grain="stone")
    frost_rune_sigil(cv, 24, 11, half_h=3)
    viking_shield(cv, 8, 25, 4, "red", "yellow")
    viking_shield(cv, 40, 25, 4, "red", "cream")

    # Enforce strict transparent walkthrough opening in center archway
    for y in range(18, 48):
        for x in range(14, 34):
            cv.set_px(x, y, TRANSPARENT)
    return cv


def draw_20_boiling_stew_cauldron(ramps: dict) -> Canvas:
    """2x2 (32x32): 눈밭 돌 화덕 위 삼각대에 걸려 진한 고기 스튜가 끓는 무쇠 가마솥."""
    cv = Canvas(2, 2, ramps)
    snow_drift_pad(cv, 16, 26, 13.5, 4.5, seed=2001)

    # Stone hearth ring + blazing firewood & coals underneath cauldron
    cv.fill_ellipse(16, 26, 10.2, 3.6, cv.c("stone", 0))
    cv.fill_ellipse(16, 25.5, 8.8, 2.8, cv.c("darkwood", 1))
    for ang_i in range(10):
        ang = 2.0 * math.pi * ang_i / 10.0
        sx = int(round(16 + 9.0 * math.cos(ang)))
        sy = int(round(26 + 2.9 * math.sin(ang)))
        cv.fill_ellipse(sx, sy, 1.8, 1.2, cv.c("stone", 4 if sy < 26 else 2))
    # Blazing fire tongues licking cauldron belly
    cv.flame(13, 26, 5, "red", "orange")
    cv.flame(19, 26, 5, "orange", "yellow")
    cv.flame(16, 26, 6, "orange", "yellow")

    # Forged black-iron tripod frame straddling the hearth (apex at cx=16, y=2)
    cv.line(16, 2, 4, 28, cv.c("kuro", 1), thick=2)
    cv.line(16, 2, 28, 28, cv.c("kuro", 1), thick=2)
    cv.line(16, 2, 16, 9, cv.c("steel", 4), thick=1)  # hanging chain

    # Round-bellied 3/4 cast-iron cauldron (cx=16, cy=16)
    cv.fill_ellipse(16, 17, 8.5, 6.2, cv.c("kuro", 0))
    cv.fill_ellipse(16, 16.6, 7.6, 5.4, cv.c("kuro", 2))
    cv.fill_ellipse(14, 16.0, 4.5, 3.8, cv.c("steel", 3))
    # Iron bail handle + side ring ears
    cv.stroke_ellipse(16, 11, 7.2, 3.8, cv.c("steel", 2))
    cv.set_px(8, 14, cv.c("steel", 5))
    cv.set_px(24, 14, cv.c("steel", 4))

    # Wide 3/4 elliptical cauldron rim + rich bubbling meat-and-vegetable stew!
    cv.fill_ellipse(16, 12, 7.8, 3.2, cv.c("kuro", 0))
    cv.fill_ellipse(16, 12, 6.8, 2.5, cv.c("cha", 4))
    cv.fill_ellipse(16, 12, 5.6, 1.9, cv.c("cha", 5))
    # Stew chunks (meat, orange carrots, cream potato dumplings, golden broth bubbles)
    cv.set_px(13, 12, cv.c("orange", 5))
    cv.set_px(18, 12, cv.c("orange", 4))
    cv.set_px(15, 11, cv.c("cream", 5))
    cv.set_px(17, 13, cv.c("red", 3))
    cv.set_px(16, 12, cv.c("yellow", 5))
    # Wooden ladle handle resting out of stew to upper-right + warm steam wisps
    cv.line(18, 12, 23, 7, cv.c("cha", 6), thick=1)
    for wx, wy in ((14, 8), (13, 6), (18, 7), (19, 5)):
        cv.set_px(wx, wy, cv.c("white", 6 if wy % 2 == 0 else 4))
    return cv


# ---------------------------------------------------------------------------
# Strict Worker W16 Spec Table (20 Northern Snow, Viking & Dwarven Props)
# ---------------------------------------------------------------------------
SPECS: list[tuple[dict, object]] = [
    (
        {
            "id": "sn-ogv2-frost-rune-standing-menhir",
            "name": "서리 룬 문양 북방 거석 비석",
            "desc": "서리 룬 문양이 푸르게 빛나는 눈 덮인 북방 거석 비석",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["설원", "거석비석", "서리룬", "북방유적", "마력비석"],
        },
        draw_01_frost_rune_menhir,
    ),
    (
        {
            "id": "sn-ogv2-viking-dragon-prow-shrine",
            "name": "용머리 뱃머리 북방 전사 제단",
            "desc": "눈 쌓인 목조 기단 위 붉은 방패와 용머리 뱃머리를 세운 북방 제단",
            "w": 3,
            "h": 3,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["설원", "북방제단", "용머리뱃머리", "방패장식", "전사성소"],
        },
        draw_02_viking_dragon_shrine,
    ),
    (
        {
            "id": "sn-ogv2-dwarven-coal-brazier-tripod",
            "name": "석탄 불꽃 드워프 무쇠 삼각 화로",
            "desc": "주홍빛 석탄 불꽃이 타오르는 눈 덮인 드워프 무쇠 삼각 화로",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["설원", "삼각화로", "무쇠화로", "석탄불꽃", "드워프조명"],
        },
        draw_03_dwarven_coal_brazier,
    ),
    (
        {
            "id": "sn-ogv2-mammoth-ivory-horn-rack",
            "name": "거대 상아 뿔피리 참나무 무구 거치대",
            "desc": "거대 뿔피리와 서리 도끼 모피 망토를 건 참나무 무구 거치대",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["설원", "무구거치대", "뿔피리", "서리도끼", "모피망토"],
        },
        draw_04_mammoth_horn_rack,
    ),
    (
        {
            "id": "sn-ogv2-mead-oak-barrel-tap-sled",
            "name": "벌꿀술 오크통 눈썰매 주류 수레",
            "desc": "눈썰매 나무 틀 위에 놋쇠 꼭지 벌꿀술 오크통 세 개를 얹은 주류 수레",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "tags": ["설원", "벌꿀술통", "눈썰매", "주류수레", "놋쇠꼭지"],
        },
        draw_05_mead_barrel_sled,
    ),
    (
        {
            "id": "sn-ogv2-ice-fishing-auger-hole-camp",
            "name": "얼음 구멍과 어망 통나무 낚시터",
            "desc": "둥근 얼음 낚시 구멍 옆에 나무 의자와 어망 생선 바구니를 둔 낚시터",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["설원", "얼음낚시", "생선바구니", "나무의자", "낚시구멍"],
        },
        draw_06_ice_fishing_camp,
    ),
    (
        {
            "id": "sn-ogv2-smoked-salmon-drying-rack",
            "name": "붉은 연어 통나무 북방 훈제 덕장",
            "desc": "눈 쌓인 통나무 가로대에 붉은 연어와 북방 건어물을 매단 훈제 덕장",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["설원", "훈제덕장", "붉은연어", "건어물", "통나무걸이"],
        },
        draw_07_smoked_salmon_rack,
    ),
    (
        {
            "id": "sn-ogv2-arctic-expedition-pack-sled",
            "name": "방수 천막과 곡괭이 설원 탐사 짐썰매",
            "desc": "방수 천막과 밧줄 등잔 곡괭이를 단단히 묶은 설원 탐사 짐썰매",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "tags": ["설원", "탐사짐썰매", "방수천막", "곡괭이", "보급썰매"],
        },
        draw_08_arctic_pack_sled,
    ),
    (
        {
            "id": "sn-ogv2-frozen-hero-shield-statue",
            "name": "빙결 수정 고대 전사 검방패 동상",
            "desc": "투명한 푸른 빙결 수정 속에 고대 전사의 검과 방패가 얼어붙은 동상",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["설원", "빙결동상", "고대전사", "얼음수정", "검과방패"],
        },
        draw_09_frozen_hero_statue,
    ),
    (
        {
            "id": "sn-ogv2-hot-spring-cedar-footbath",
            "name": "옥빛 온천수 삼나무 설원 족욕 수조",
            "desc": "하얀 김이 피어오르는 옥빛 온천수와 눈 쌓인 삼나무 족욕 수조",
            "w": 3,
            "h": 2,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["설원", "온천수조", "삼나무족욕탕", "옥빛온천", "노천온천"],
        },
        draw_10_hot_spring_footbath,
    ),
    (
        {
            "id": "sn-ogv2-snow-pine-lantern-waypost",
            "name": "눈 덮인 가문비 기둥 철제 등불 이정표",
            "desc": "흰 눈이 소복한 가문비나무 기둥에 주황빛 철제 등불을 매단 설원 이정표",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["설원", "설원이정표", "철제등불", "가문비기둥", "길잡이등"],
        },
        draw_11_snow_pine_waypost,
    ),
    (
        {
            "id": "sn-ogv2-dwarven-frost-anvil-forge",
            "name": "청록 룬 모루 북방 드워프 야외 단조대",
            "desc": "청록 룬 문양 모루와 달궈진 강철괴 나무 물통을 갖춘 북방 야외 단조대",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["설원", "드워프모루", "야외단조대", "청록룬", "대장간기물"],
        },
        draw_12_dwarven_frost_anvil,
    ),
    (
        {
            "id": "sn-ogv2-polar-bear-pelt-chieftain-seat",
            "name": "흰 곰 모피 사슴뿔 북방 족장 의자",
            "desc": "흰 곰 모피와 사슴 뿔 등받이를 장식한 북방 족장 통나무 의자",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["설원", "족장의자", "흰곰모피", "사슴뿔장식", "북방가구"],
        },
        draw_13_polar_bear_chieftain_seat,
    ),
    (
        {
            "id": "sn-ogv2-snowbound-firewood-axe-shed",
            "name": "눈 덮인 자작나무 장작더미와 도끼 장작간",
            "desc": "눈 덮인 경사 지붕 아래 자작나무 장작더미와 도끼 그루터기를 둔 장작간",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["설원", "장작간", "자작나무장작", "도끼그루터기", "경사지붕"],
        },
        draw_14_snowbound_firewood_shed,
    ),
    (
        {
            "id": "sn-ogv2-aurora-mana-prism-cluster",
            "name": "청록 보랏빛 오로라 설원 마석 군락",
            "desc": "눈밭 바위 위로 청록과 보랏빛 오로라 광채가 솟아난 마석 군락",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["설원", "마석군락", "오로라광채", "빙하수정", "마력광석"],
        },
        draw_15_aurora_prism_cluster,
    ),
    (
        {
            "id": "sn-ogv2-reindeer-fodder-hay-manger",
            "name": "통나무 지붕 건초와 물통 순록 여물통",
            "desc": "눈 쌓인 통나무 지붕 아래 노란 건초와 물통을 채운 순록 여물통",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["설원", "순록여물통", "건초구유", "통나무지붕", "축사기물"],
        },
        draw_16_reindeer_hay_manger,
    ),
    (
        {
            "id": "sn-ogv2-ironbound-frost-supply-chest",
            "name": "고드름 무쇠 징 북방 보급 보물상자",
            "desc": "고드름과 흰 눈이 얹힌 무쇠 징 장식 북방 보급 보물상자",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "tags": ["설원", "보급상자", "보물상자", "무쇠징장식", "고드름상자"],
        },
        draw_17_frost_supply_chest,
    ),
    (
        {
            "id": "sn-ogv2-ice-carved-griffin-pedestal",
            "name": "통얼음 조각 날개 편 그리핀 빙하 석대",
            "desc": "반투명 하늘빛 통얼음을 깎아 날개 편 그리핀을 조각한 빙하 석대",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["설원", "얼음조각상", "그리핀석대", "빙하조각", "통얼음동상"],
        },
        draw_18_ice_griffin_pedestal,
    ),
    (
        {
            "id": "sn-ogv2-viking-carved-oath-arch",
            "name": "붉은 매듭 문양 통나무 북방 맹세 아치문",
            "desc": "붉은 매듭 문양 통나무 기둥과 눈 덮인 들보를 얹은 북방 맹세 아치문",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "arch",
            "gate_kind": "structure",
            "tags": ["설원", "맹세아치문", "통나무기둥", "매듭문양", "북방관문"],
        },
        draw_19_viking_oath_arch,
    ),
    (
        {
            "id": "sn-ogv2-boiling-stew-iron-cauldron",
            "name": "돌 화덕 삼각대 끓는 스튜 무쇠 가마솥",
            "desc": "눈밭 돌 화덕 위 삼각대에 걸려 진한 고기 스튜가 끓는 무쇠 가마솥",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["설원", "무쇠가마솥", "고기스튜", "삼각대화덕", "야영요리"],
        },
        draw_20_boiling_stew_cauldron,
    ),
]


def main() -> None:
    ramps, allowed_rgb, pal_path = load_ramps("snow-north.json")
    items = [meta for meta, _ in SPECS]

    expected_keys = {"id", "name", "desc", "w", "h", "foot_h", "mode", "gate_kind", "tags"}
    allowed_gate_kinds = {
        "low_furniture",
        "tall_furniture",
        "container",
        "foliage",
        "lighting",
        "signage",
        "structure",
    }
    descs: set[str] = set()
    ascii_any = re.compile(r"[A-Za-z]")
    for it in items:
        if set(it.keys()) != expected_keys:
            raise RuntimeError(f"Exact key mismatch on {it.get('id')}: {set(it.keys())}")
        if it["gate_kind"] not in allowed_gate_kinds:
            raise RuntimeError(f"Invalid gate_kind on {it['id']}: {it['gate_kind']}")
        if len(it["desc"]) > 56:
            raise RuntimeError(f"desc > 56 chars on {it['id']}: {len(it['desc'])}")
        if it["desc"] in descs:
            raise RuntimeError(f"Duplicate desc: {it['desc']}")
        descs.add(it["desc"])
        if ascii_any.search(it["name"]) or ascii_any.search(it["desc"]):
            raise RuntimeError(f"ASCII letter in Korean name/desc on {it['id']}")
        for tg in it["tags"]:
            if ascii_any.search(tg):
                raise RuntimeError(f"ASCII letter in Korean tag '{tg}' ({it['id']})")

    validate_worker_meta(items, 20, "snow_north")

    results: list[dict] = []
    for meta, draw_fn in SPECS:
        cv = draw_fn(ramps)
        if (cv.w, cv.h) != (meta["w"] * 16, meta["h"] * 16):
            raise RuntimeError(f"Size mismatch for {meta['id']}: {(cv.w, cv.h)}")
        rep = save_and_verify(cv, PIECES_DIR, meta["id"], allowed_rgb, min_colors=10)
        results.append(rep)
        print(
            f"PASS | {rep['id']}.png | {rep['width']}x{rep['height']} | "
            f"colors={rep['colors']} | sha={rep['sha']} | pal={pal_path.name}"
        )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"WROTE {len(results)} sprites -> {PIECES_DIR}")
    print(f"WROTE metadata -> {META_PATH}")


if __name__ == "__main__":
    main()
