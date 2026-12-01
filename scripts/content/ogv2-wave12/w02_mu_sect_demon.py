#!/usr/bin/env python3
"""Wave 1+2 Worker W02 — Murim-Wuxia Sect Towers & Demon Cult Structures (12 pieces).

Theme: `murim-wuxia` | Worker: `w02`
Strict 3/4 top-down pixel art locked to `fable-city.json` (zero #000000, binary alpha).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import Canvas, TRANSPARENT, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Shared Wuxia Architectural & Organic Sculpting Helpers
# ---------------------------------------------------------------------------

def draw_curved_eave_roof(
    cv: Canvas,
    cx: int,
    y_top: int,
    y_bot: int,
    w_top_half: int,
    w_bot_half: int,
    *,
    ramp_main: str = "tile",
    ramp_sub: str = "kawara",
    ridge_gold: bool = False,
    wind_bells: bool = True,
    upturn: int = 3,
    extra_hips: bool = False,
) -> None:
    """Sculpt a 3/4 East Asian glazed roof tier with seamless flying eaves & tile flutes."""
    h = max(4, y_bot - y_top)

    # 1. Roof slope courses (solid fill under upturned eaves so zero 1px air gaps appear)
    for dy in range(h):
        y = y_top + dy
        t = dy / max(1, h - 1)
        cur_half = int(round(w_top_half + (w_bot_half - w_top_half) * (t ** 1.18)))
        lx = cx - cur_half
        rx = cx + cur_half

        for x in range(lx, rx):
            dx = x - cx
            dist_edge = min(x - lx, (rx - 1) - x)
            y_shift = 0
            if t > 0.50 and dist_edge < 8:
                y_shift = -int(round(((8 - dist_edge) / 8.0) * upturn * ((t - 0.50) / 0.50)))
            py = y + y_shift

            if x == lx or x == rx - 1:
                cv.px(x, py, c(ramp_sub, 0))
                if y_shift < 0:
                    cv.px(x, py + 1, c(ramp_sub, 0))
                continue

            is_left_lit = dx < -2
            is_right_sh = dx > 4
            flute = (x - cx) % 3
            course = dy % 4

            if dy == h - 1:
                # Eave drip line with round sumaksae end-tiles + solid dark soffit underneath
                eave_col = c(ramp_main, 5 if is_left_lit else 4) if flute == 0 else c(ramp_sub, 2)
                cv.px(x, py, eave_col)
                cv.px(x, py + 1, c(ramp_sub, 0))
                if dist_edge < 7:
                    cv.px(x, py + 2, c("darkwood", 0))
            elif dy == h - 2:
                cv.px(x, py, c(ramp_main, 3 if flute == 0 else 1))
                cv.px(x, py + 1, c(ramp_sub, 1))
            else:
                if flute == 0:
                    idx = 4 if is_left_lit else (3 if not is_right_sh else 2)
                    if course == 0 and t < 0.55:
                        idx = min(5, idx + 1)
                    col = c(ramp_main, idx)
                elif course == 3:
                    col = c(ramp_sub, 1)
                else:
                    idx = 2 if is_left_lit else (1 if is_right_sh else 2)
                    col = c(ramp_main if not is_right_sh else ramp_sub, idx)
                cv.px(x, py, col)
                if y_shift < 0:
                    cv.px(x, py + 1, col)

        # Outer diagonal hip ridges (추녀마루)
        hip_l = lx + max(1, int(2 + (1.0 - t) * 2))
        hip_r = rx - 1 - max(1, int(2 + (1.0 - t) * 2))
        y_hip_shift = -int(round(upturn * 0.45 * max(0.0, (t - 0.55) / 0.45)))
        cv.px(hip_l, y + y_hip_shift, c(ramp_sub, 5))
        cv.px(hip_l + 1, y + y_hip_shift, c(ramp_main, 4))
        cv.px(hip_r, y + y_hip_shift, c(ramp_sub, 4))
        cv.px(hip_r - 1, y + y_hip_shift, c(ramp_sub, 2))

        # Optional inner octagonal Bagua hip ribs
        if extra_hips:
            in_l = cx - int(round(w_top_half * 0.55 + (w_bot_half * 0.52 - w_top_half * 0.55) * t))
            in_r = cx + int(round(w_top_half * 0.55 + (w_bot_half * 0.52 - w_top_half * 0.55) * t))
            cv.px(in_l, y, c(ramp_sub, 5))
            cv.px(in_r, y, c(ramp_sub, 4))

    # 2. Main top ridge beam (용마루) & end owl-tail ornaments (치미)
    rl = cx - w_top_half
    rr = cx + w_top_half
    if w_top_half >= 4:
        cv.hline(rl, rr, y_top - 1, c(ramp_sub, 1))
        cv.hline(rl + 1, rr - 1, y_top, c("yellow", 3) if ridge_gold else c(ramp_sub, 5))
        cv.hline(rl + 1, rr - 1, y_top + 1, c(ramp_sub, 2))
        for sx in (rl, rr - 2):
            cv.rect(sx, y_top - 3, sx + 2, y_top + 1, c("yellow", 4) if ridge_gold else c(ramp_main, 5))
            cv.px(sx, y_top - 4, c(ramp_sub, 0))

    # 3. Hanging bronze wind-bells (풍경) at upturned eave tips
    if wind_bells:
        lx_tip = cx - w_bot_half + 1
        rx_tip = cx + w_bot_half - 2
        by = y_bot - upturn + 2
        for bx in (lx_tip, rx_tip):
            cv.px(bx, by, c("darkwood", 1))
            cv.px(bx, by + 1, c("yellow", 4))
            cv.rect(bx - 1, by + 2, bx + 2, by + 4, c("yellow", 3))
            cv.px(bx - 1, by + 2, c("yellow", 5))
            cv.px(bx, by + 4, c("red", 3))
            cv.px(bx, by + 5, c("red", 4))


def draw_vermilion_railing(cv: Canvas, x0: int, x1: int, y_top: int) -> None:
    """3/4 vermilion wooden temple balustrade (주칠 난간)."""
    cv.hline(x0, x1, y_top, c("aka", 5))
    cv.hline(x0, x1, y_top + 1, c("red", 3))
    cv.hline(x0, x1, y_top + 4, c("red", 1))
    cv.hline(x0, x1, y_top + 5, c("aka", 0))
    for x in range(x0, x1):
        if x in (x0, x1 - 1) or (x - x0) % 8 == 0:
            cv.px(x, y_top - 1, c("yellow", 4))
            cv.vline(x, y_top, y_top + 5, c("red", 4) if x < (x0 + x1) // 2 else c("red", 2))
        elif (x - x0) % 3 == 0:
            cv.vline(x, y_top + 1, y_top + 4, c("red", 2))
        else:
            cv.vline(x, y_top + 2, y_top + 4, c("darkwood", 0))


def draw_leaf_tuft(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    cols: list[tuple[int, int, int, int]],
    seed: int = 1,
) -> None:
    """Scalloped, irregular foliage cluster (NEVER a smooth radial sphere)."""
    c_outline, c_deep, c_mid, c_lit, c_tip = cols
    for y in range(cy - ry - 2, cy + ry + 3):
        for x in range(cx - rx - 2, cx + rx + 3):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            ang_hash = ((x * 13 + y * 29 + seed * 17) % 11) / 11.0
            scallop = 0.82 + 0.28 * math.sin((x - cx) * 1.3 + seed) * math.cos((y - cy) * 1.1 - seed) + 0.14 * ang_hash
            d2 = dx * dx + dy * dy
            if d2 > scallop:
                continue
            if d2 > scallop - 0.20 and (dy > 0.15 or dx > 0.35):
                cv.px(x, y, c_outline)
            elif dy > 0.32 or (dx > 0.38 and dy > -0.1):
                cv.px(x, y, c_deep)
            elif dx < -0.12 and dy < -0.12:
                if ((x // 2 + y // 2 + seed) % 3) == 0:
                    cv.px(x, y, c_tip)
                else:
                    cv.px(x, y, c_lit)
            elif dy < 0.08 and ((x + y * 2 + seed) % 4 != 0):
                cv.px(x, y, c_lit if dx < 0.15 else c_mid)
            else:
                cv.px(x, y, c_mid if ((x + y + seed) % 5 != 0) else c_deep)


def draw_faceted_crag(
    cv: Canvas,
    x0: int,
    y_top: int,
    w: int,
    h: int,
    ramp: str = "stone",
    lit_left: bool = True,
) -> None:
    """Draw an angular, faceted Wuxia mountain rock block (never a flat oval pancake)."""
    for dy in range(h):
        y = y_top + dy
        t = dy / max(1, h - 1)
        # Tapered craggy polygon profile
        in_l = int((1.0 - t) * (w * 0.22)) + ((dy * 3) % 2 if dy > 2 else 0)
        in_r = int((1.0 - t) * (w * 0.20)) + ((dy * 5) % 2 if dy > 2 else 0)
        lx = x0 + in_l
        rx = x0 + w - in_r
        ridge_x = lx + int((rx - lx) * (0.44 if lit_left else 0.56)) + ((dy // 3) % 2)
        for x in range(lx, rx):
            if x == lx or x == rx - 1 or dy == h - 1:
                cv.px(x, y, c(ramp, 0))
            elif dy <= 1:
                cv.px(x, y, c(ramp, 5 if x <= ridge_x else 4))
            elif x < ridge_x:
                # Sunlit left rock facet with horizontal fissure lines
                sh = 4 if (dy % 5 != 0) else 2
                if dy < h // 3 and x < ridge_x - 2:
                    sh = 5
                cv.px(x, y, c(ramp, sh))
            elif x == ridge_x:
                cv.px(x, y, c(ramp, 5))
            else:
                # Shaded right rock facet
                sh = 2 if (dy % 4 != 0) else 1
                cv.px(x, y, c(ramp, sh))


# ---------------------------------------------------------------------------
# 1. mu-w12-sutra-pagoda (building, 6x9 -> 96x144)
# ---------------------------------------------------------------------------

def build_sutra_pagoda() -> Canvas:
    cv = Canvas(6, 9)  # 96x144
    cx = 48

    # Ground contact shadow
    cv.ellipse_fill(cx + 3, 137, 43, 6, c("asphalt", 0))
    cv.rect(10, 136, 90, 142, c("asphalt", 0))

    # Stone Sumeru pedestal (석조 수미좌 기단, y=127..140)
    cv.outline_box(8, 127, 88, 140, c("stone", 3), c("stone", 0), hi=c("stone", 5), sh=c("stone", 1))
    cv.hline(10, 86, 132, c("stone", 1))
    cv.hline(10, 86, 133, c("stone", 4))
    for x in range(12, 84, 6):
        cv.rect(x, 129, x + 3, 132, c("stone", 2))
        cv.rect(x, 135, x + 4, 138, c("stone", 2))

    # Central stone stairway (y=127..142, x=35..61)
    cv.outline_box(35, 127, 61, 142, c("stone", 4), c("stone", 0))
    for sy in range(129, 141, 3):
        cv.hline(37, 59, sy, c("stone", 6))
        cv.hline(37, 59, sy + 1, c("stone", 3))
        cv.hline(37, 59, sy + 2, c("stone", 1))
    cv.outline_box(33, 126, 37, 142, c("stone", 4), c("stone", 0), hi=c("stone", 6))
    cv.outline_box(59, 126, 63, 142, c("stone", 3), c("stone", 0), hi=c("stone", 5))

    # --- 1F Main Hall Body (y=108..127, x=14..82) ---
    cv.outline_box(14, 108, 82, 128, c("cream", 3), c("darkwood", 0), hi=c("cream", 4), sh=c("wood", 1))
    cv.rect(15, 108, 81, 112, c("midori", 2))
    for x in range(16, 80, 4):
        cv.px(x, 109, c("teal", 4))
        cv.px(x + 1, 109, c("red", 3))
        cv.px(x, 110, c("yellow", 3))

    # Side lattice hanji windows (1F)
    for wx in (20, 64):
        cv.outline_box(wx, 113, wx + 12, 123, c("cream", 5), c("wood", 1))
        for gx in range(wx + 3, wx + 11, 3):
            cv.vline(gx, 114, 122, c("cedar", 3))
        cv.hline(wx + 1, wx + 11, 117, c("cedar", 3))

    # Central Monastery Double Doors (x=38..58, y=112..127)
    cv.outline_box(38, 112, 58, 128, c("red", 2), c("darkwood", 0), hi=c("red", 4))
    cv.vline(47, 113, 127, c("darkwood", 0))
    cv.vline(48, 113, 127, c("red", 1))
    for dy in (115, 118, 124):
        for dx in (41, 44, 51, 54):
            cv.px(dx, dy, c("yellow", 4))
    cv.rect(44, 120, 46, 122, c("yellow", 5))
    cv.rect(50, 120, 52, 122, c("yellow", 5))

    # Vermilion columns (1F)
    for px in (15, 35, 59, 79):
        cv.rect(px, 109, px + 3, 127, c("red", 3))
        cv.vline(px, 109, 127, c("red", 4))
        cv.vline(px + 2, 109, 127, c("red", 1))
        cv.rect(px - 1, 126, px + 4, 128, c("stone", 4))

    # --- 1F Tier Roof (y=88..110, flaring to x=4..92) ---
    draw_curved_eave_roof(cv, cx, 88, 110, 32, 44, wind_bells=True, upturn=4)

    # Ornate Sutra Plaque (藏經閣 현판, x=36..60, y=100..109) — authentic Hanja brush strokes!
    cv.outline_box(36, 100, 60, 109, c("navy", 0), c("yellow", 3), hi=c("navy", 1))
    # Character 1: 藏 (top grass crown + dense strokes)
    cv.hline(39, 43, 102, c("yellow", 5))
    cv.px(40, 101, c("yellow", 4))
    cv.px(42, 101, c("yellow", 4))
    cv.hline(39, 43, 104, c("yellow", 4))
    cv.vline(40, 103, 107, c("yellow", 5))
    cv.px(42, 105, c("orange", 4))
    cv.px(42, 106, c("yellow", 5))
    # Character 2: 經 (silk left + warp right)
    cv.vline(46, 102, 107, c("yellow", 5))
    cv.hline(48, 51, 102, c("yellow", 5))
    cv.hline(48, 51, 104, c("yellow", 4))
    cv.hline(47, 51, 106, c("yellow", 5))
    cv.px(49, 103, c("orange", 4))
    cv.px(49, 105, c("yellow", 4))
    # Character 3: 閣 (gate enclosure 門 + inner strokes)
    cv.vline(53, 102, 107, c("yellow", 5))
    cv.vline(57, 102, 107, c("yellow", 4))
    cv.hline(53, 58, 102, c("yellow", 5))
    cv.hline(54, 57, 104, c("orange", 4))
    cv.px(55, 105, c("yellow", 5))

    # --- 2F Story Wall & Vermilion Balustrade (y=72..89, x=19..77) ---
    cv.outline_box(20, 72, 76, 88, c("wood", 2), c("darkwood", 0))
    cv.rect(21, 72, 75, 75, c("midori", 2))
    for x in range(22, 74, 4):
        cv.px(x, 73, c("teal", 4))
        cv.px(x + 2, 73, c("red", 4))
    for wx in (25, 42, 59):
        cv.outline_box(wx, 75, wx + 12, 85, c("orange", 4) if wx == 42 else c("cedar", 4), c("darkwood", 1))
        cv.vline(wx + 4, 76, 84, c("wood", 2))
        cv.vline(wx + 7, 76, 84, c("wood", 2))
        cv.hline(wx + 1, wx + 11, 79, c("wood", 2))
    for px in (21, 38, 56, 73):
        cv.rect(px, 73, px + 2, 85, c("red", 3))
        cv.vline(px, 73, 85, c("red", 4))
    draw_vermilion_railing(cv, 17, 79, 83)

    # --- 2F Tier Roof (y=52..73, flaring to x=9..87) ---
    draw_curved_eave_roof(cv, cx, 52, 73, 26, 39, wind_bells=True, upturn=4)

    # --- 3F Story Wall & Vermilion Balustrade (y=38..53, x=25..71) ---
    cv.outline_box(26, 38, 70, 52, c("wood", 2), c("darkwood", 0))
    cv.rect(27, 38, 69, 41, c("midori", 2))
    for x in range(28, 68, 4):
        cv.px(x, 39, c("teal", 4))
    for wx in (31, 44, 57):
        cv.outline_box(wx, 41, wx + 8, 49, c("yellow", 4) if wx == 44 else c("cedar", 4), c("darkwood", 1))
        cv.vline(wx + 4, 42, 48, c("wood", 2))
    for px in (27, 41, 54, 67):
        cv.rect(px, 39, px + 2, 49, c("red", 3))
    draw_vermilion_railing(cv, 23, 73, 48)

    # --- 3F Top Pagoda Roof (y=18..39, flaring to x=15..81) ---
    draw_curved_eave_roof(cv, cx, 18, 39, 14, 33, ridge_gold=True, wind_bells=True, upturn=4)

    # --- Golden Dharma Finial / Spire (찰주·보륜·보주, y=2..19) ---
    cv.outline_box(43, 15, 53, 19, c("yellow", 3), c("cha", 1), hi=c("yellow", 5))
    cv.vline(47, 3, 16, c("yellow", 4))
    cv.vline(48, 3, 16, c("yellow", 2))
    for ry in (6, 8, 10, 12, 14):
        w_r = 2 + (ry - 6) // 3
        cv.hline(cx - w_r, cx + w_r, ry, c("yellow", 4))
        cv.px(cx - w_r, ry, c("yellow", 5))
        cv.px(cx + w_r - 1, ry, c("orange", 2))
    cv.rect(46, 2, 50, 5, c("yellow", 5))
    cv.px(46, 2, c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 2. mu-w12-alchemy-furnace-hall (building, 6x6 -> 96x96)
# ---------------------------------------------------------------------------

def build_alchemy_furnace_hall() -> Canvas:
    cv = Canvas(6, 6)  # 96x96
    cx = 48

    # Ground contact shadow
    cv.ellipse_fill(cx + 3, 89, 43, 6, c("asphalt", 0))
    cv.rect(10, 88, 90, 94, c("asphalt", 0))

    # Octagonal/chamfered granite plinth (y=80..92)
    cv.outline_box(8, 80, 88, 92, c("stone", 3), c("stone", 0), hi=c("stone", 5), sh=c("stone", 1))
    for i in range(5):
        cv.hline(8, 13 - i, 80 + i, TRANSPARENT)
        cv.hline(83 + i, 88, 80 + i, TRANSPARENT)
        cv.px(13 - i, 80 + i, c("stone", 0))
        cv.px(82 + i, 80 + i, c("stone", 0))
    cv.outline_box(35, 80, 61, 94, c("stone", 4), c("stone", 0))
    for sy in (82, 85, 88, 91):
        cv.hline(37, 59, sy, c("stone", 6))
        cv.hline(37, 59, sy + 1, c("stone", 2))

    # --- Hall Main Facade (주홍 기둥·팔괘창·청동 장식문, y=52..81) ---
    cv.outline_box(11, 54, 23, 80, c("cream", 2), c("darkwood", 0))
    cv.outline_box(73, 54, 85, 80, c("cream", 1), c("darkwood", 0))
    cv.outline_box(21, 52, 75, 81, c("cream", 4), c("darkwood", 0), hi=c("cream", 5))
    cv.rect(12, 52, 84, 56, c("midori", 2))
    for x in range(14, 82, 4):
        cv.px(x, 53, c("yellow", 4))
        cv.px(x + 2, 53, c("red", 4))
        cv.px(x, 54, c("teal", 3))

    # Vermilion Pillars (주홍 기둥) with bronze bases
    for px in (12, 21, 34, 59, 72, 81):
        cv.rect(px, 53, px + 3, 80, c("red", 3) if px < 50 else c("red", 2))
        cv.vline(px, 53, 80, c("red", 4) if px < 50 else c("red", 3))
        cv.vline(px + 2, 53, 80, c("red", 1))
        cv.rect(px - 1, 78, px + 4, 80, c("yellow", 3))

    # Left & Right Octagonal Bagua Windows glowing with alchemy furnace fire
    for wx in (25, 63):
        cv.outline_box(wx, 59, wx + 8, 69, c("orange", 4), c("darkwood", 1))
        for dx, dy in [(0, 0), (7, 0), (0, 9), (7, 9)]:
            cv.px(wx + dx, 59 + dy, c("cream", 4))
        cv.rect(wx + 2, 61, wx + 6, 67, c("yellow", 4))
        cv.px(wx + 3, 63, c("yellow", 5))
        cv.vline(wx + 3, 60, 68, c("midori", 2))
        cv.hline(wx + 1, wx + 7, 64, c("midori", 2))

    # Central Heavy Patinated Bronze Double Doors (청동 장식문, x=37..59, y=55..80)
    cv.outline_box(37, 55, 59, 81, c("midori", 2), c("kuro", 0), hi=c("yellow", 4))
    cv.outline_box(38, 56, 58, 80, c("midori", 3), c("yellow", 3))
    cv.vline(47, 56, 80, c("kuro", 0))
    cv.vline(48, 56, 80, c("yellow", 2))
    for lx in (40, 50):
        cv.outline_box(lx, 58, lx + 6, 65, c("midori", 4), c("midori", 1))
        cv.hline(lx + 1, lx + 5, 60, c("yellow", 4))
        cv.hline(lx + 1, lx + 5, 62, c("yellow", 3))
        cv.rect(lx + 2, 67, lx + 5, 70, c("yellow", 4))
        cv.px(lx + 3, 68, c("midori", 1))
        cv.outline_box(lx, 72, lx + 6, 78, c("red", 2), c("midori", 1))
        cv.hline(lx + 1, lx + 5, 74, c("orange", 4))
        cv.hline(lx + 1, lx + 5, 76, c("yellow", 4))

    # Foreground Alchemy Gourd Censers on plinth corners
    for ux in (18, 74):
        cv.ellipse_fill(ux, 84, 3.2, 2.8, c("cha", 4))
        cv.ellipse_fill(ux - 0.5, 81, 2.2, 2.0, c("yellow", 4))
        cv.px(ux - 1, 80, c("yellow", 5))
        cv.rect(ux - 2, 86, ux + 3, 88, c("midori", 1))

    # --- 3/4 Bagua Octagonal-Hipped Roof (y=24..54, x=4..92) ---
    draw_curved_eave_roof(
        cv, cx, 25, 53, 20, 44,
        ramp_main="kawara", ramp_sub="kuro", ridge_gold=True, wind_bells=True, upturn=3, extra_hips=True
    )
    # Auxiliary bronze gourd roof vents on left & right slopes
    for vx, drift in [(23, 2), (72, 3)]:
        cv.outline_box(vx - 2, 34, vx + 3, 41, c("midori", 3), c("kuro", 0), hi=c("midori", 5))
        cv.rect(vx - 1, 31, vx + 2, 34, c("yellow", 4))
        cv.ellipse_fill(vx + 1, 28, 2.2, 1.5, c("coolwhite", 4))
        cv.ellipse_fill(vx + drift, 25, 1.8, 1.3, c("white", 5))

    # Central Front Bagua Gable & Yin-Yang Bronze Mirror (팔괘 태극경, y=38..52)
    cv.outline_box(39, 39, 57, 51, c("red", 2), c("yellow", 3), hi=c("yellow", 4))
    cv.ellipse_fill(cx, 45, 5.5, 4.8, c("yellow", 4))
    cv.ellipse_fill(cx, 45, 3.6, 3.2, c("ink", 0))
    cv.rect(cx - 3, 43, cx, 46, c("white", 6))
    cv.rect(cx - 1, 42, cx + 1, 45, c("white", 6))
    cv.px(cx - 2, 44, c("ink", 0))
    cv.px(cx + 1, 46, c("white", 6))

    # --- Rooftop Octagonal Bronze Smoke Cupola & Natural Rising Plume (y=1..27) ---
    # Natural asymmetric curling alchemy smoke drifting upward-right (NOT symmetrical ears!)
    plume = [
        (51, 11, 4.5, 2.5, "coolwhite", 3),
        (55, 8,  5.2, 2.8, "coolwhite", 4),
        (46, 8,  3.5, 2.2, "coolwhite", 4),
        (60, 5,  5.8, 2.6, "coolwhite", 5),
        (52, 4,  4.2, 2.2, "white", 5),
        (66, 3,  4.2, 2.0, "white", 6),
        (71, 2,  2.6, 1.5, "coolwhite", 4),
    ]
    for sx, sy, srx, sry, sramp, si in plume:
        cv.ellipse_fill(sx, sy, srx, sry, c(sramp, si))
        cv.px(int(sx - 1), int(sy - 1), c("white", 6))

    # Octagonal bronze vent cupola sitting cleanly in front of lower smoke base
    cv.outline_box(36, 20, 60, 27, c("midori", 2), c("kuro", 0), hi=c("yellow", 3))
    cv.outline_box(39, 13, 57, 21, c("midori", 3), c("kuro", 0), hi=c("midori", 5))
    for lx in (42, 47, 52):
        cv.rect(lx, 15, lx + 3, 19, c("orange", 3))
        cv.px(lx + 1, 16, c("yellow", 4))
    cv.hline(37, 59, 12, c("yellow", 4))
    cv.hline(40, 56, 11, c("midori", 4))
    cv.rect(45, 8, 51, 11, c("yellow", 4))
    cv.px(47, 7, c("yellow", 5))

    return cv


# ---------------------------------------------------------------------------
# 3. mu-w12-demon-blood-altar (structure, 6x5 -> 96x80)
# ---------------------------------------------------------------------------

def build_demon_blood_altar() -> Canvas:
    cv = Canvas(6, 5)  # 96x80
    cx = 48

    # Ground shadow
    cv.ellipse_fill(cx + 2, 74, 44, 5, c("asphalt", 0))
    cv.rect(6, 72, 92, 78, c("asphalt", 0))

    # --- Lower 3/4 Obsidian Terrace (x=6..90, y=42..74) ---
    cv.outline_box(6, 42, 90, 59, c("kuro", 2), c("kuro", 0), hi=c("kuro", 4))
    for gx in range(14, 86, 12):
        cv.vline(gx, 43, 58, c("kuro", 1))
    cv.hline(8, 88, 50, c("kuro", 1))
    cv.hline(16, 80, 46, c("maple", 2))
    cv.hline(16, 80, 54, c("red", 2))
    cv.vline(16, 46, 55, c("red", 3))
    cv.vline(79, 46, 55, c("red", 3))

    cv.outline_box(6, 58, 90, 74, c("kuro", 1), c("kuro", 0), hi=c("kuro", 3))
    for bx in range(12, 86, 10):
        cv.vline(bx, 59, 73, c("ink", 0))
        cv.px(bx + 2, 60, c("kuro", 4))
        if bx not in (32, 42, 52):
            cv.rect(bx + 3, 63, bx + 7, 68, c("maple", 2))
            cv.px(bx + 4, 64, c("red", 4))
            cv.px(bx + 5, 66, c("red", 3))

    # --- Upper 3/4 Obsidian Altar Deck (x=18..78, y=22..49) ---
    cv.outline_box(18, 22, 78, 40, c("kuro", 2), c("kuro", 0), hi=c("kuro", 4))
    cv.outline_box(18, 39, 78, 50, c("kuro", 1), c("kuro", 0), hi=c("kuro", 3))
    cv.hline(20, 34, 23, c("kuro", 5))
    cv.hline(62, 76, 23, c("kuro", 4))

    # --- Sunken Crimson Blood Pool (혈지, x=29..67, y=26..37) ---
    cv.outline_box(29, 26, 67, 37, c("kuro", 0), c("kuro", 4))
    cv.rect(31, 28, 65, 36, c("maple", 2))
    cv.ellipse_fill(cx, 32, 15, 3.6, c("red", 2))
    cv.ellipse_fill(cx - 2, 31.5, 10, 2.4, c("red", 3))
    for bx, by in [(36, 30), (44, 33), (51, 29), (58, 32), (47, 31)]:
        cv.rect(bx, by, bx + 3, by + 2, c("red", 4))
        cv.px(bx + 1, by, c("orange", 4))

    # --- Heavenly Demon Obsidian Stele & Crescent Blood-Flame Totem (천마 혈월비, y=4..27) ---
    for dy in range(22):
        y = 5 + dy
        hw = 5 + (dy * 7) // 22
        cv.hline(cx - hw, cx + hw, y, c("kuro", 1 if dy > 8 else 2))
        cv.px(cx - hw, y, c("kuro", 4))
        cv.px(cx + hw - 1, y, c("kuro", 0))
    # Twin obsidian demon horns curving outward/upward
    for i in range(7):
        cv.rect(36 - i // 2, 10 - i, 39 - i // 2, 13 - i, c("kuro", 2))
        cv.px(36 - i // 2, 10 - i, c("kuro", 5))
        cv.rect(57 + i // 2, 10 - i, 60 + i // 2, 13 - i, c("kuro", 1))
        cv.px(59 + i // 2, 10 - i, c("kuro", 0))
    # Authentic Heavenly Demon Cult Emblem: Upward Crescent Blood Moon + Central Demon Flame Eye!
    cv.ellipse_fill(cx, 16.5, 5.2, 4.8, c("red", 4))
    cv.ellipse_fill(cx, 14.5, 4.0, 3.8, c("kuro", 1))  # Carves crisp upward-horned blood crescent!
    # Central Heavenly Demon Eye / Flame pearl floating inside crescent
    cv.rect(cx - 1, 11, cx + 2, 16, c("red", 4))
    cv.rect(cx - 1, 12, cx + 2, 15, c("orange", 4))
    cv.px(cx, 10, c("red", 5))
    cv.px(cx, 13, c("yellow", 5))

    # --- Obsidian Central Stairway (흑요 계단, x=34..62, y=46..76) ---
    cv.outline_box(34, 46, 62, 76, c("kuro", 2), c("kuro", 0))
    for sy in range(47, 75, 4):
        cv.hline(36, 60, sy, c("kuro", 4))
        cv.hline(36, 60, sy + 1, c("kuro", 2))
        cv.hline(36, 60, sy + 2, c("kuro", 1))
        cv.hline(36, 60, sy + 3, c("ink", 0))
        cv.hline(44, 52, sy, c("red", 4))
        cv.hline(44, 52, sy + 1, c("red", 2))
        cv.hline(44, 52, sy + 2, c("maple", 2))
    for sx in (33, 61):
        cv.outline_box(sx, 45, sx + 3, 76, c("kuro", 3), c("kuro", 0))
        cv.px(sx + 1, 44, c("kuro", 5))
        cv.px(sx + 1, 74, c("red", 4))

    # --- Twin Demon Cult Banners (마교 깃발, rear left & right) ---
    for bx, flip in [(12, 1), (83, -1)]:
        cv.vline(bx, 3, 46, c("steel", 3))
        cv.vline(bx + 1, 3, 46, c("kuro", 0))
        cv.rect(bx - 1, 1, bx + 2, 4, c("steel", 5))
        cv.px(bx, 0, c("white", 5))
        hx0, hx1 = (bx - 2, bx + 11) if flip == 1 else (bx - 10, bx + 3)
        cv.hline(hx0, hx1, 6, c("yellow", 3))
        fx0, fx1 = (bx + 1, bx + 10) if flip == 1 else (bx - 9, bx)
        for fy in range(7, 35):
            wave = ((fy // 4) % 2) * flip
            if fy > 30 and ((fy + fx0) % 3 == 0):
                continue
            cv.hline(fx0 + wave, fx1 + wave, fy, c("maple", 2 if fy < 22 else 1))
            cv.px(fx0 + wave, fy, c("red", 3))
            cv.px(fx1 + wave - 1, fy, c("maple", 0))
        # Crescent flame sigil on banner
        mx = (fx0 + fx1) // 2
        cv.ellipse_fill(mx, 17, 2.8, 2.6, c("yellow", 4))
        cv.ellipse_fill(mx, 15.8, 2.0, 2.0, c("maple", 2))
        cv.px(mx, 15, c("orange", 5))

    # --- 4 Crimson Blood-Fire Braziers (적색 혈지 화로 4기) ---
    braziers = [(23, 24), (72, 24), (13, 48), (82, 48)]
    for bx, by in braziers:
        cv.rect(bx - 3, by + 5, bx + 4, by + 11, c("kuro", 1))
        cv.vline(bx - 2, by + 5, by + 11, c("kuro", 3))
        cv.outline_box(bx - 5, by + 1, bx + 6, by + 6, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
        cv.px(bx - 5, by, c("steel", 4))
        cv.px(bx + 5, by, c("steel", 3))
        cv.hline(bx - 3, bx + 4, by + 2, c("red", 3))
        cv.rect(bx - 3, by - 3, bx + 4, by + 2, c("red", 3))
        cv.rect(bx - 2, by - 6, bx + 3, by, c("red", 4))
        cv.rect(bx - 1, by - 8, bx + 2, by - 2, c("orange", 4))
        cv.px(bx, by - 9, c("red", 5))
        cv.px(bx, by - 5, c("yellow", 5))
        cv.px(bx - 2, by - 4, c("maple", 3))

    return cv


# ---------------------------------------------------------------------------
# 4. mu-w12-poison-valley-cauldron (structure, 4x4 -> 64x64)
# ---------------------------------------------------------------------------

def build_poison_valley_cauldron() -> Canvas:
    cv = Canvas(4, 4)  # 64x64
    cx = 32

    # Ground shadow + toxic spilled puddle
    cv.ellipse_fill(cx + 2, 56, 25, 6, c("asphalt", 0))
    cv.ellipse_fill(16, 58, 6.5, 2.5, c("green", 2))
    cv.ellipse_fill(16, 58, 4.0, 1.5, c("green", 4))

    # --- Stone Fire Pit & Blazing Firewood Underneath (장작불, y=46..58) ---
    for sx in (14, 20, 41, 47):
        cv.ellipse_fill(sx, 55, 3.5, 2.5, c("stone", 2))
        cv.px(sx - 1, 54, c("stone", 4))
    for i in range(-12, 13):
        cv.rect(cx + i, 53 + (i // 5), cx + i + 2, 56 + (i // 5), c("darkwood", 2))
        cv.rect(cx + i, 54 - (i // 5), cx + i + 2, 57 - (i // 5), c("wood", 2))
    for fx, fy in [(23, 49), (27, 47), (31, 46), (35, 47), (39, 49)]:
        cv.rect(fx - 2, fy, fx + 3, 55, c("red", 3))
        cv.rect(fx - 1, fy + 1, fx + 2, 54, c("orange", 4))
        cv.rect(fx, fy + 2, fx + 1, 53, c("yellow", 5))

    # --- Bronze Cauldron Belly (청동 백독 대가마솥, y=24..49) ---
    for y in range(24, 49):
        t = (y - 24) / 24.0
        bulge = math.sin(t * math.pi * 0.88)
        hw = int(17 + 5.5 * bulge)
        for x in range(cx - hw, cx + hw):
            dx = (x - cx) / max(1, hw)
            if x == cx - hw or x == cx + hw - 1 or y == 48:
                cv.px(x, y, c("midori", 0))
            elif y == 33:
                cv.px(x, y, c("cha", 4 if dx < 0 else 2))
            elif y == 40:
                cv.px(x, y, c("midori", 0))
            elif 34 <= y <= 39 and ((x - cx) % 6 in (0, 1, 2)):
                # Embossed bronze poison-viper / taotie relief band strictly inside curved belly
                cv.px(x, y, c("yellow", 4) if (y == 36 and (x - cx) % 6 == 1) else c("cha", 3 if dx < 0.2 else 2))
            elif dx < -0.45:
                cv.px(x, y, c("midori", 4) if y < 37 else c("midori", 3))
            elif dx < -0.15:
                cv.px(x, y, c("midori", 5) if y < 33 else c("midori", 3))
            elif dx < 0.35:
                cv.px(x, y, c("midori", 2) if y < 42 else c("cha", 2))
            else:
                cv.px(x, y, c("midori", 1))

    # Three heavy clawed bronze tripod legs (솥다리)
    for lx, ly_end in [(16, 56), (31, 58), (46, 56)]:
        cv.outline_box(lx - 2, 44, lx + 3, ly_end, c("midori", 2), c("midori", 0), hi=c("cha", 4))
        cv.rect(lx - 3, ly_end - 2, lx + 4, ly_end + 1, c("cha", 3))
        cv.px(lx - 2, ly_end - 2, c("yellow", 3))

    # Twin Upright Bronze Loop Handles ("ears" 방이)
    for hx0, hx1 in [(8, 14), (50, 56)]:
        cv.outline_box(hx0, 14, hx1, 26, c("cha", 4), c("midori", 0), hi=c("yellow", 4))
        cv.rect(hx0 + 2, 17, hx1 - 2, 24, TRANSPARENT)
        cv.vline(hx0 + 1, 16, 24, c("midori", 0))

    # --- Wide 3/4 Cauldron Rim & Boiling Venom Brew (y=17..31) ---
    cv.ellipse_fill(cx, 24, 21.5, 8.2, c("midori", 0))
    cv.ellipse_fill(cx, 24, 20.2, 7.2, c("cha", 4))
    cv.ellipse_fill(cx - 1, 23.5, 19.0, 6.4, c("yellow", 3))
    cv.ellipse_fill(cx, 24.5, 17.5, 5.6, c("midori", 0))
    cv.ellipse_fill(cx, 25.0, 16.5, 4.9, c("green", 2))
    cv.ellipse_fill(cx - 1, 25.0, 13.5, 3.8, c("green", 3))
    cv.ellipse_fill(cx - 2, 24.8, 9.5, 2.6, c("green", 4))
    for bx, by, br in [(22, 25, 2), (29, 23, 2), (36, 26, 3), (41, 24, 2), (26, 27, 1)]:
        cv.ellipse_fill(bx, by, br, max(1.2, br * 0.65), c("green", 5))
        cv.px(bx - 1, by - 1, c("straw", 5))
    # Bobbing skull in poison brew
    cv.ellipse_fill(33, 24.5, 2.4, 1.9, c("cream", 5))
    cv.px(32, 24, c("ink", 0))
    cv.px(34, 24, c("ink", 0))

    # --- Rising Noxious Green Poison Mist & Bubbles (녹색 독무 기포) ---
    mist_blobs = [
        (24, 16, 4.2, 2.6, "green", 3),
        (37, 15, 4.8, 2.8, "teal", 3),
        (29, 11, 5.2, 3.0, "green", 4),
        (41, 9,  3.6, 2.4, "green", 3),
        (21, 9,  3.2, 2.2, "teal", 4),
        (33, 5,  4.0, 2.4, "green", 5),
    ]
    for mx, my, mrx, mry, mramp, mi in mist_blobs:
        cv.ellipse_fill(mx, my, mrx, mry, c(mramp, mi))
        cv.px(int(mx - 1), int(my - 1), c("green", 5))
    for bx, by in [(17, 13), (25, 5), (44, 13), (39, 3), (28, 2)]:
        cv.rect(bx, by, bx + 3, by + 3, c("green", 4))
        cv.px(bx, by, c("green", 5))
        cv.px(bx + 1, by + 1, c("straw", 5))

    # --- Sculpted Bleached Skulls & Bone Shards on Ground (해골 조각) ---
    # Left skull (rounded cranium + narrow jaw + eye sockets)
    cv.ellipse_fill(9, 52.5, 3.4, 2.8, c("cream", 5))
    cv.px(8, 50, c("cream", 6))
    cv.rect(7, 54, 11, 57, c("cream", 3))
    cv.px(8, 56, c("stone", 1))
    cv.px(10, 56, c("stone", 1))
    cv.px(7, 53, c("ink", 0))
    cv.px(10, 53, c("ink", 0))
    # Right skull fragment + femur bone
    cv.ellipse_fill(53, 53.5, 3.0, 2.5, c("cream", 4))
    cv.px(52, 52, c("cream", 6))
    cv.px(52, 54, c("ink", 0))
    cv.px(54, 54, c("ink", 0))
    cv.hline(46, 52, 58, c("cream", 5))
    cv.rect(45, 57, 47, 59, c("cream", 6))
    cv.rect(51, 57, 53, 59, c("cream", 4))

    return cv


# ---------------------------------------------------------------------------
# 5. mu-w12-sword-graveyard (structure, 5x4 -> 80x64)
# ---------------------------------------------------------------------------

def _draw_planted_sword(
    cv: Canvas,
    bx: int,
    by_tip_in_rock: int,
    length: int,
    lean: int,
    blade_ramp: str,
    hilt_ramp: str,
    width: int = 2,
    tassel: bool = False,
    broken: bool = False,
) -> None:
    """Draw an ancient sword plunged blade-down into the rocky mound."""
    start_d = 3 if broken else 0
    for d in range(start_d, length):
        y = by_tip_in_rock - d
        x = bx + (d * lean) // max(1, length)
        if width == 2:
            cv.px(x, y, c(blade_ramp, 5 if d > length // 2 else 4))
            cv.px(x + 1, y, c(blade_ramp, 2))
            cv.px(x - 1, y, c(blade_ramp, 0))
        else:
            cv.px(x, y, c(blade_ramp, 4))
            cv.px(x + 1, y, c(blade_ramp, 1))
    if broken:
        yt = by_tip_in_rock - length
        xt = bx + lean
        cv.px(xt, yt, c(blade_ramp, 5))
        return

    gy = by_tip_in_rock - length
    gx = bx + lean
    cv.hline(gx - 2, gx + width + 2, gy, c(hilt_ramp, 4))
    cv.hline(gx - 1, gx + width + 1, gy + 1, c(hilt_ramp, 1))
    for h in range(1, 5):
        cv.px(gx, gy - h, c("darkwood", 3 if h % 2 else 1))
        if width >= 2:
            cv.px(gx + 1, gy - h, c("darkwood", 1))
    cv.rect(gx - 1, gy - 6, gx + width, gy - 4, c(hilt_ramp, 4))
    if tassel:
        cv.px(gx + width, gy - 5, c("red", 4))
        cv.px(gx + width + 1, gy - 4, c("red", 3))
        cv.px(gx + width + 1, gy - 3, c("red", 2))


def build_sword_graveyard() -> Canvas:
    cv = Canvas(5, 4)  # 80x64

    # Ground shadow
    cv.ellipse_fill(41, 57, 36, 6, c("asphalt", 0))

    # --- Rear Row of Ancient Swords (8 blades behind rocky peak) ---
    rear_swords = [
        (13, 38, 16, -2, "steel", "cha", 2, False, False),
        (19, 34, 18, -1, "ibushi", "yellow", 2, True, False),
        (25, 30, 17, -1, "steel", "midori", 2, False, False),
        (31, 27, 16, 0, "glass", "yellow", 2, False, False),
        (46, 28, 17, 1, "steel", "cha", 2, True, False),
        (52, 31, 15, 2, "ibushi", "yellow", 2, False, True),
        (58, 35, 17, 2, "steel", "midori", 2, False, False),
        (64, 40, 15, 3, "cha", "cha", 2, False, False),
    ]
    for args in rear_swords:
        _draw_planted_sword(cv, *args)

    # --- Rugged Faceted Mountain Crag Mound (각진 암봉 언덕, y=26..60) ---
    draw_faceted_crag(cv, 22, 26, 34, 24, "stone", lit_left=True)
    draw_faceted_crag(cv, 8,  36, 26, 21, "flagstone", lit_left=True)
    draw_faceted_crag(cv, 44, 35, 28, 22, "stone", lit_left=False)
    draw_faceted_crag(cv, 16, 44, 46, 16, "stone", lit_left=True)
    draw_faceted_crag(cv, 4,  46, 18, 13, "pavement", lit_left=True)
    draw_faceted_crag(cv, 56, 46, 20, 13, "flagstone", lit_left=False)

    # Moss cushions nestled in crag ledges
    for mx, my in [(13, 45), (26, 43), (45, 48), (34, 55), (65, 50)]:
        cv.rect(mx, my, mx + 5, my + 2, c("moss", 3))
        cv.px(mx + 1, my, c("moss", 4))

    # --- Centerpiece: Heavy Black-Iron Greatsword (현철중검 玄鐵重劍, x=35..44, y=2..38) ---
    cv.hline(32, 46, 37, c("kuro", 0))
    cv.hline(34, 44, 38, c("stone", 5))
    # Broad heavy meteoric-iron blade (`kuro` + `asphalt`, 8px wide)
    cv.outline_box(35, 13, 43, 38, c("kuro", 2), c("kuro", 0))
    cv.vline(36, 14, 37, c("kuro", 4))
    cv.vline(37, 14, 37, c("kuro", 3))
    cv.vline(39, 15, 36, c("kuro", 0))  # Central fuller groove
    cv.vline(40, 15, 36, c("kuro", 1))
    cv.vline(41, 14, 37, c("asphalt", 1))
    # Heavy archaic dark-bronze crossguard
    cv.outline_box(31, 10, 47, 14, c("cha", 3), c("kuro", 0), hi=c("yellow", 3))
    cv.rect(37, 11, 41, 13, c("yellow", 4))
    # Thick iron-wrapped two-handed grip & ring pommel
    cv.outline_box(37, 4, 41, 11, c("darkwood", 2), c("kuro", 0))
    for gy in (5, 7, 9):
        cv.hline(38, 40, gy, c("cha", 4))
    cv.outline_box(36, 1, 42, 5, c("kuro", 4), c("kuro", 0), hi=c("steel", 5))
    cv.rect(38, 2, 40, 4, TRANSPARENT)
    # Fluttering crimson silk tassel on pommel
    for tx, ty in [(42, 3), (43, 4), (45, 5), (46, 6), (44, 6), (47, 7)]:
        cv.px(tx, ty, c("red", 4 if tx < 45 else 3))

    # --- Mid & Foreground Swords Bristling Across Mound (10 more distinct swords!) ---
    front_swords = [
        (9,  49, 16, -2, "steel", "yellow", 2, False, False),
        (16, 46, 17, -1, "teal", "yellow", 2, True, False),
        (23, 43, 15, -1, "steel", "cha", 2, False, False),
        (29, 41, 16, 0, "glass", "steel", 2, True, False),
        (46, 41, 16, 1, "steel", "yellow", 2, False, False),
        (51, 45, 14, 2, "cha", "cha", 2, False, True),
        (20, 54, 13, -2, "ibushi", "red", 2, False, False),
        (33, 52, 12, -1, "steel", "yellow", 2, False, True),
        (44, 53, 13, 1, "steel", "cha", 2, True, False),
        (69, 50, 15, 2, "steel", "yellow", 2, False, False),
    ]
    for args in front_swords:
        _draw_planted_sword(cv, *args)

    # --- Weathered Stone Stele "劍塚" (검총 비석, x=54..67, y=38..56) ---
    cv.outline_box(54, 38, 67, 56, c("stone", 4), c("stone", 0), hi=c("stone", 6))
    cv.px(54, 38, TRANSPARENT)
    cv.px(66, 38, TRANSPARENT)
    # Calligraphic vermilion "劍" (top, y=41..46) & "塚" (bottom, y=48..53)
    cv.hline(57, 64, 41, c("red", 3))
    cv.vline(59, 41, 46, c("red", 3))
    cv.vline(63, 41, 46, c("red", 2))
    cv.hline(57, 61, 43, c("red", 3))
    cv.px(58, 45, c("red", 2))
    cv.vline(58, 48, 53, c("red", 3))
    cv.hline(60, 64, 48, c("red", 3))
    cv.hline(60, 64, 50, c("red", 2))
    cv.vline(62, 49, 54, c("red", 3))
    cv.px(60, 52, c("red", 2))

    return cv


# ---------------------------------------------------------------------------
# 6. mu-w12-plum-blossom-poles (structure, 4x3 -> 64x48)
# ---------------------------------------------------------------------------

def _draw_timber_pole(cv: Canvas, cx: int, y_base: int, height: int, radius_x: int = 4, iron_band: bool = False) -> None:
    """Draw a true cylindrical 3/4 timber pole with clean rounded top & stone collar."""
    y_top = y_base - height
    cv.ellipse_fill(cx + 2, y_base + 1, radius_x + 2, 2.5, c("asphalt", 0))
    cv.ellipse_fill(cx, y_base, radius_x + 1, 2.2, c("stone", 2))
    cv.ellipse_fill(cx - 0.5, y_base - 0.3, radius_x + 0.5, 1.8, c("stone", 4))

    # Start outer columns 1–2px below `y_top` so cylinder top curves cleanly without square ears!
    for x in range(cx - radius_x, cx + radius_x + 1):
        dx = x - cx
        top_drop = 2 if abs(dx) == radius_x else (1 if abs(dx) == radius_x - 1 else 0)
        bot_lift = -1 if abs(dx) == radius_x else 0
        for y in range(y_top + top_drop, y_base + 1 + bot_lift):
            if abs(dx) == radius_x or y == y_base + bot_lift:
                cv.px(x, y, c("darkwood", 0))
            elif iron_band and y in (y_top + 4, y_top + 5):
                cv.px(x, y, c("steel", 4 if dx < 0 else 2))
            elif dx < -1:
                cv.px(x, y, c("wood", 4))
            elif dx <= 0:
                cv.px(x, y, c("wood", 3 if (y + cx) % 4 != 0 else 2))
            elif dx <= 2:
                cv.px(x, y, c("wood", 2))
            else:
                cv.px(x, y, c("darkwood", 2))

    # Crisp 3/4 Oval Cut-Wood Top Face
    cv.ellipse_fill(cx, y_top + 1, radius_x + 0.3, 2.5, c("darkwood", 1))
    cv.ellipse_fill(cx, y_top + 1, radius_x - 0.5, 1.8, c("cedar", 5))
    cv.ellipse_fill(cx - 0.4, y_top + 1, max(1.2, radius_x - 2.0), 1.0, c("cedar", 4))
    cv.px(cx - 1, y_top, c("cream", 5))
    cv.px(cx, y_top + 1, c("wood", 3))


def build_plum_blossom_poles() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    cv.ellipse_fill(18, 36, 15, 8, c("earth", 1))
    cv.ellipse_fill(46, 36, 15, 8, c("earth", 1))
    cv.ellipse_fill(18, 36, 13, 6.5, c("earth", 2))
    cv.ellipse_fill(46, 36, 13, 6.5, c("earth", 2))

    # 11 poles sorted strictly back-to-front by `y_base`
    poles = [
        (18, 28, 17, 4, False),
        (32, 29, 25, 4, True),   # Central high master pole
        (46, 28, 19, 4, False),
        (8,  34, 12, 4, False),
        (25, 34, 21, 4, True),
        (39, 34, 15, 4, False),
        (56, 34, 13, 4, False),
        (17, 38, 16, 4, False),
        (47, 38, 22, 4, True),
        (11, 44, 10, 4, False),
        (53, 44, 14, 4, False),
    ]
    assert len(poles) == 11
    for px, py_base, ph, prx, ib in sorted(poles, key=lambda t: t[1]):
        _draw_timber_pole(cv, px, py_base, ph, prx, ib)

    return cv


# ---------------------------------------------------------------------------
# 7. mu-w12-wooden-dummy-pair (prop, 3x2 -> 48x32)
# ---------------------------------------------------------------------------

def _draw_murenzhuang(cv: Canvas, cx: int, framed: bool) -> None:
    """Draw a 3/4 Wing Chun / Shaolin wooden dummy with peg arms, bent leg & strike scuffs."""
    if framed:
        cv.ellipse_fill(cx + 1, 29, 11, 2.8, c("asphalt", 0))
        for sx in (cx - 10, cx + 7):
            cv.outline_box(sx - 1, 25, sx + 4, 30, c("stone", 3), c("stone", 0), hi=c("stone", 5))
            cv.outline_box(sx, 3, sx + 3, 26, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 4))
        for sy in (8, 21):
            cv.hline(cx - 10, cx + 10, sy, c("wood", 4))
            cv.hline(cx - 10, cx + 10, sy + 1, c("darkwood", 1))
    else:
        cv.ellipse_fill(cx + 1, 29, 9.5, 2.8, c("asphalt", 0))
        cv.outline_box(cx - 8, 26, cx + 9, 30, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 4))
        cv.outline_box(cx - 4, 24, cx + 5, 30, c("wood", 3), c("darkwood", 0), hi=c("cedar", 4))

    # Main cylindrical hardwood dummy body (8px wide: cx-4..cx+4, y=2..27)
    for x in range(cx - 4, cx + 4):
        dx = x - cx
        top_d = 1 if dx in (-4, 3) else 0
        for y in range(2 + top_d, 27):
            if dx in (-4, 3):
                cv.px(x, y, c("darkwood", 0))
            elif dx < -1:
                cv.px(x, y, c("cedar", 5 if y < 14 else 4))
            elif dx <= 0:
                cv.px(x, y, c("cedar", 3))
            else:
                cv.px(x, y, c("wood", 2))

    # Top cut-grain cap
    cv.ellipse_fill(cx - 0.5, 2.5, 3.6, 1.8, c("cedar", 5))
    cv.px(cx - 1, 2, c("cream", 5))

    # Strike pad & pale scuff bruises
    if framed:
        cv.rect(cx - 3, 10, cx + 3, 16, c("red", 3))
        cv.vline(cx - 3, 10, 16, c("red", 4))
        cv.rect(cx - 1, 11, cx + 1, 13, c("kinari", 4))
        cv.px(cx + 1, 14, c("kinari", 3))
    else:
        for wy in range(10, 16):
            cv.hline(cx - 3, cx + 3, wy, c("straw", 4 if wy % 2 == 0 else 2))
        cv.rect(cx - 2, 6, cx, 8, c("cedar", 6))
        cv.px(cx + 1, 18, c("cedar", 6))

    # Two upper offset wooden peg arms jutting out in 3/4
    for i in range(6):
        ax = cx - 3 - i
        ay = 9 + (i // 2)
        cv.rect(ax, ay, ax + 2, ay + 2, c("cedar", 5 if i > 3 else 3))
        cv.px(ax, ay + 2, c("darkwood", 0))
    for i in range(6):
        ax = cx + 2 + i
        ay = 10 + (i // 2)
        cv.rect(ax, ay, ax + 2, ay + 2, c("cedar", 4 if i > 3 else 2))
        cv.px(ax, ay + 2, c("darkwood", 0))

    # Middle centerline arm + cast shadow on trunk
    cv.outline_box(cx - 2, 15, cx + 2, 19, c("cedar", 5), c("darkwood", 0))
    cv.px(cx - 1, 16, c("cream", 5))
    cv.hline(cx - 1, cx + 2, 19, c("darkwood", 1))

    # Lower bent wooden kicking leg peg
    cv.rect(cx - 2, 20, cx + 1, 23, c("wood", 4))
    cv.outline_box(cx - 3, 22, cx + 1, 27, c("cedar", 4), c("darkwood", 0), hi=c("cedar", 5))


def build_wooden_dummy_pair() -> Canvas:
    cv = Canvas(3, 2)  # 48x32
    _draw_murenzhuang(cv, 12, framed=False)
    _draw_murenzhuang(cv, 35, framed=True)
    return cv


# ---------------------------------------------------------------------------
# 8. mu-w12-bamboo-bridge-v (structure, 3x5 -> 48x80)
# ---------------------------------------------------------------------------

def build_bamboo_bridge_v() -> Canvas:
    cv = Canvas(3, 5)  # 48x80

    # Gorge chasm drop-shadow along right & under-deck edges
    for y in range(2, 78):
        sag = int(round(2.0 * math.sin((y / 79.0) * math.pi)))
        lx = 8 + sag
        rx = 40 - sag
        cv.rect(rx, y, rx + 3, y + 1, c("asphalt", 0))
        cv.px(lx - 1, y, c("kuro", 0))

    # Natural Craggy Mountain Cliff Ledges at North (y=0..10) & South (y=69..79)
    draw_faceted_crag(cv, 3, 0, 42, 11, "stone", lit_left=True)
    draw_faceted_crag(cv, 3, 69, 42, 11, "stone", lit_left=True)
    cv.rect(6, 2, 10, 5, c("moss", 3))
    cv.rect(38, 73, 42, 76, c("moss", 3))

    # --- Longitudinal Green Bamboo Stringers & Transverse Timber/Bamboo Planks ---
    for y in range(4, 76):
        sag = int(round(2.0 * math.sin((y / 79.0) * math.pi)))
        lx = 9 + sag
        rx = 39 - sag
        plank_idx = (y - 4) // 5
        ry_in_plank = (y - 4) % 5

        if ry_in_plank == 4:
            cv.hline(lx, rx, y, c("kuro", 0))
            for bx in (lx + 3, rx - 5):
                cv.rect(bx, y, bx + 2, y + 1, c("green", 2))
        else:
            use_bamboo_slat = (plank_idx % 3 == 1)
            for x in range(lx, rx):
                if x == lx or x == rx - 1:
                    cv.px(x, y, c("darkwood", 0))
                elif ry_in_plank == 0:
                    cv.px(x, y, c("straw", 4) if use_bamboo_slat else c("cedar", 5))
                elif ry_in_plank == 3:
                    cv.px(x, y, c("straw", 1) if use_bamboo_slat else c("wood", 2))
                else:
                    grain = ((x + plank_idx * 5) % 9 == 0)
                    if use_bamboo_slat:
                        cv.px(x, y, c("straw", 2 if grain else 3))
                    else:
                        cv.px(x, y, c("cedar", 3 if grain else 4))
            if ry_in_plank in (1, 2):
                cv.rect(lx + 2, y, lx + 4, y + 1, c("straw", 4))
                cv.rect(rx - 4, y, rx - 2, y + 1, c("straw", 3))

    # --- Elevated 3/4 Green Bamboo Handrails & Lashed Stanchions (청죽 난간) ---
    for side in (-1, 1):
        for py in (5, 19, 33, 47, 61, 73):
            sag = int(round(2.0 * math.sin((py / 79.0) * math.pi)))
            px = (7 + sag) if side == -1 else (38 - sag)
            cv.outline_box(px, py - 5, px + 3, py + 3, c("green", 3), c("foliage", 0), hi=c("green", 5))
            cv.hline(px, px + 3, py - 3, c("straw", 4))
            cv.rect(px, py - 1, px + 3, py + 1, c("straw", 3))

        for y in range(1, 76):
            sag = int(round(2.0 * math.sin(((y + 3) / 79.0) * math.pi)))
            rx_rail = (6 + sag) if side == -1 else (39 - sag)
            is_node = (y % 9 == 0)
            cv.px(rx_rail - 1, y, c("foliage", 0))
            cv.px(rx_rail, y, c("straw", 5) if is_node else c("green", 5))
            cv.px(rx_rail + 1, y, c("straw", 3) if is_node else c("green", 3))
            cv.px(rx_rail + 2, y, c("foliage", 1))
            if y % 6 in (2, 3):
                inward = rx_rail + (3 if side == -1 else -2)
                cv.px(inward, y + 2, c("straw", 2))

    # Heavy Anchor Bamboo Posts & Rope Moorings at all 4 corners
    for ax, ay in [(5, 1), (38, 1), (5, 67), (38, 67)]:
        cv.outline_box(ax, ay, ax + 5, ay + 11, c("green", 3), c("foliage", 0), hi=c("green", 5))
        cv.hline(ax + 1, ax + 4, ay + 1, c("straw", 5))
        cv.rect(ax, ay + 4, ax + 5, ay + 7, c("straw", 3))
        cv.px(ax + 1, ay + 5, c("straw", 5))

    return cv


# ---------------------------------------------------------------------------
# 9. mu-w12-weeping-willow (organic, 4x5 -> 64x80)
# ---------------------------------------------------------------------------

def build_weeping_willow() -> Canvas:
    cv = Canvas(4, 5)  # 64x80

    # Ground contact shadow
    cv.ellipse_fill(34, 74, 23, 5, c("asphalt", 0))

    # --- Craggy Riverside Boulders & Gnarled Roots (기암 뿌리, y=62..76) ---
    draw_faceted_crag(cv, 10, 64, 18, 11, "stone", lit_left=True)
    draw_faceted_crag(cv, 36, 65, 19, 11, "flagstone", lit_left=False)
    draw_faceted_crag(cv, 25, 68, 15, 8, "stone", lit_left=True)
    cv.rect(13, 64, 19, 67, c("moss", 3))
    cv.px(14, 64, c("moss", 5))
    cv.rect(45, 66, 50, 68, c("moss", 3))

    # --- Leaning Furrowed Ancient Willow Trunk & Spreading Boughs (y=28..73) ---
    for y in range(30, 73):
        t = (y - 30) / 42.0
        tx = int(31 + 3.0 * math.sin(t * 2.2) - 1.5 * t)
        hw = int(3.2 + 3.2 * (t ** 1.6))
        for x in range(tx - hw, tx + hw + 1):
            dx = x - tx
            if dx == -hw or dx == hw:
                cv.px(x, y, c("darkwood", 0))
            elif dx < -1:
                cv.px(x, y, c("wood", 4))
            elif (x + y // 3) % 3 == 0:
                cv.px(x, y, c("darkwood", 2))
            else:
                cv.px(x, y, c("wood", 3 if dx <= 1 else 2))
    for i in range(9):
        cv.rect(25 - i, 68 + i // 2, 28 - i, 70 + i // 2, c("wood", 3))
        cv.px(25 - i, 70 + i // 2, c("darkwood", 0))
        cv.rect(35 + i, 68 + i // 2, 38 + i, 70 + i // 2, c("wood", 2))
        cv.px(37 + i, 70 + i // 2, c("darkwood", 0))
    for i in range(14):
        cv.rect(29 - i, 35 - i // 2, 32 - i, 38 - i // 2, c("darkwood", 2))
        cv.rect(32 + i, 36 - i // 2, 35 + i, 39 - i // 2, c("darkwood", 1))

    # --- Multi-Lobed Willow Crown & Organic Clustered Draping Fronds ---
    willow_cols = [c("foliage", 0), c("foliage", 2), c("foliage", 4), c("foliage", 5), c("foliage", 6)]
    moss_cols   = [c("foliage", 0), c("moss", 2),    c("moss", 3),    c("moss", 4),    c("moss", 5)]

    # Deep canopy backdrop lobes
    draw_leaf_tuft(cv, 21, 23, 14, 11, willow_cols, seed=3)
    draw_leaf_tuft(cv, 43, 25, 15, 11, willow_cols, seed=8)
    draw_leaf_tuft(cv, 13, 33, 9,  9,  moss_cols,   seed=12)
    draw_leaf_tuft(cv, 51, 34, 9,  9,  willow_cols, seed=16)

    # Organic irregularly-spaced hanging willow frond bundles (avoids uniform pinstripe comb!)
    rear_x_list = [6, 7, 10, 12, 13, 16, 18, 21, 22, 25, 29, 34, 37, 38, 41, 43, 46, 47, 50, 52, 53, 56, 57]
    for idx, sx in enumerate(rear_x_list):
        if 27 <= sx <= 35:
            max_y = 45 + ((idx * 5) % 6)
        else:
            max_y = 62 - (abs(sx - 32) // 4) + ((idx * 7) % 7) - 3
        top_y = 22 + (abs(sx - 32) // 5)
        drift_dir = -1 if sx < 24 else (1 if sx > 40 else 0)
        for y in range(top_y, max_y):
            dy = y - top_y
            px = sx + (drift_dir if dy > 16 else 0) + (1 if (dy // 7 + idx) % 3 == 0 else 0)
            # Natural leaf-bead cadence along vine
            if (dy + idx * 3) % 8 == 7:
                continue
            is_left = sx < 31
            col = c("foliage", 4 if is_left else 2) if dy < 14 else c("moss", 4 if is_left else 2)
            if y >= max_y - 3:
                col = c("foliage", 5 if is_left else 3)
            cv.px(px, y, col)
            if dy < 11 and idx % 2 == 0:
                cv.px(px + 1, y, c("foliage", 1))

    # Sculpted Sunlit Upper Crown Clusters
    crown_lobes = [
        (31, 12, 12, 8, willow_cols, 11),
        (17, 18, 11, 8, moss_cols,   5),
        (46, 19, 11, 8, willow_cols, 14),
        (10, 27, 8,  7, willow_cols, 19),
        (53, 28, 8,  7, moss_cols,   23),
        (25, 22, 10, 7, moss_cols,   29),
        (39, 24, 10, 7, willow_cols, 31),
    ]
    for lx, ly, lrx, lry, lcols, lseed in crown_lobes:
        draw_leaf_tuft(cv, lx, ly, lrx, lry, lcols, seed=lseed)

    # Foreground sunlit willow tresses with soft 2px leaf-clusters along strands
    fg_tresses = [
        (8, 26, 55, True),  (11, 22, 60, True),  (15, 19, 57, True),
        (19, 18, 53, True), (23, 21, 47, True),  (27, 24, 42, True),
        (38, 23, 45, False), (42, 20, 53, False), (46, 21, 59, False),
        (50, 24, 57, False), (55, 27, 52, False),
    ]
    for idx, (sx, y0, y1, bright) in enumerate(fg_tresses):
        for y in range(y0, y1):
            dy = y - y0
            sway = -1 if (bright and dy > 20) else (1 if (not bright and dy > 18) else 0)
            px = sx + sway
            if (dy + idx * 2) % 7 == 6:
                continue
            if bright:
                col = c("foliage", 6 if dy < 11 else 5) if (y % 2 == 0) else c("moss", 5 if dy < 8 else 4)
            else:
                col = c("foliage", 4 if dy < 11 else 3) if (y % 2 == 0) else c("foliage", 2)
            cv.px(px, y, col)
            if dy % 4 in (0, 1) and dy < (y1 - y0 - 4):
                cv.px(px + 1, y, c("foliage", 4 if bright else 1))

    return cv


# ---------------------------------------------------------------------------
# 10. mu-w12-red-maple-tree (organic, 4x5 -> 64x80)
# ---------------------------------------------------------------------------

def build_red_maple_tree() -> Canvas:
    cv = Canvas(4, 5)  # 64x80

    # Ground shadow + scattered fallen crimson maple leaves
    cv.ellipse_fill(34, 73, 21, 5, c("asphalt", 0))
    fallen = [(12, 73), (17, 75), (22, 71), (26, 76), (41, 75), (47, 73), (52, 71), (36, 77), (19, 69)]
    for fx, fy in fallen:
        cv.rect(fx, fy, fx + 2, fy + 1, c("red", 4 if fx % 2 == 0 else 3))
        cv.px(fx, fy - 1, c("orange", 4) if fx % 3 == 0 else c("maple", 4))

    # Craggy Mount Hua stone outcrop at root base
    draw_faceted_crag(cv, 17, 66, 15, 8, "stone", lit_left=True)

    # --- Ancient S-Curved Mount Hua Maple Trunk & Exposed Boughs ---
    for y in range(28, 74):
        t = (y - 28) / 45.0
        tx = int(33 + 4.5 * math.sin(t * 3.0))
        hw = int(2.5 + 3.0 * (t ** 1.5))
        for x in range(tx - hw, tx + hw + 1):
            dx = x - tx
            if dx == -hw or dx == hw:
                cv.px(x, y, c("darkwood", 0))
            elif dx < 0:
                cv.px(x, y, c("wood", 4 if (y % 4 != 0) else 3))
            elif dx == 0:
                cv.px(x, y, c("darkwood", 3))
            else:
                cv.px(x, y, c("darkwood", 1))

    for i in range(16):
        cv.rect(31 - i, 44 - i // 3, 34 - i, 47 - i // 3, c("darkwood", 2))
        cv.px(31 - i, 44 - i // 3, c("wood", 4))
        cv.rect(34 + i, 47 - i // 4, 37 + i, 50 - i // 4, c("darkwood", 1))
        cv.px(34 + i, 47 - i // 4, c("wood", 3))
    for i in range(7):
        cv.rect(31 - i, 69 + i // 2, 34 - i, 71 + i // 2, c("wood", 3))
        cv.rect(36 + i, 69 + i // 2, 39 + i, 71 + i // 2, c("darkwood", 2))

    # --- Multi-Tiered Clustered Crimson Maple Canopy (`maple` + `red` + `orange`) ---
    maple_deep = [c("maple", 0), c("maple", 1), c("maple", 3), c("red", 3), c("red", 4)]
    maple_mid  = [c("maple", 0), c("maple", 2), c("maple", 4), c("red", 4), c("red", 5)]
    maple_sun  = [c("maple", 1), c("maple", 3), c("red", 3),   c("red", 4), c("orange", 4)]

    # Tier 1: Lower-Right Sweeping Maple Cloud Pad
    draw_leaf_tuft(cv, 49, 43, 11, 7, maple_deep, seed=4)
    draw_leaf_tuft(cv, 43, 40, 10, 7, maple_mid,  seed=9)
    draw_leaf_tuft(cv, 53, 39, 8,  6, maple_mid,  seed=12)

    # Tier 2: Mid-Left Sweeping Maple Cloud Pad
    draw_leaf_tuft(cv, 15, 37, 11, 7, maple_deep, seed=7)
    draw_leaf_tuft(cv, 12, 32, 9,  6, maple_sun,  seed=15)
    draw_leaf_tuft(cv, 23, 33, 10, 7, maple_mid,  seed=18)

    # Central Bridge Tuft (connects crown depth while keeping lower bough forks visible!)
    draw_leaf_tuft(cv, 34, 27, 9, 6, maple_deep, seed=20)

    # Tier 3: Upper-Right Secondary Crown
    draw_leaf_tuft(cv, 45, 23, 10, 7, maple_deep, seed=21)
    draw_leaf_tuft(cv, 40, 19, 9,  6, maple_mid,  seed=25)

    # Tier 4: Dominant Sunlit Upper Crown
    draw_leaf_tuft(cv, 29, 17, 13, 8, maple_mid, seed=31)
    draw_leaf_tuft(cv, 21, 13, 10, 7, maple_sun, seed=35)
    draw_leaf_tuft(cv, 33, 10, 10, 6, maple_sun, seed=41)
    draw_leaf_tuft(cv, 26, 8,  8,  5, maple_sun, seed=47)

    # Crisp pointed maple star-leaf accents along sunlit upper-left rims
    star_tips = [(15, 10), (23, 5), (32, 6), (8, 29), (18, 27), (38, 15), (47, 35)]
    for sx, sy in star_tips:
        cv.px(sx, sy, c("orange", 5))
        cv.px(sx - 1, sy + 1, c("red", 5))
        cv.px(sx + 1, sy + 1, c("red", 4))
        cv.px(sx, sy + 1, c("maple", 5))

    return cv


# ---------------------------------------------------------------------------
# 11. mu-w12-stone-chess-pavilion (structure, 4x4 -> 64x64)
# ---------------------------------------------------------------------------

def build_stone_chess_pavilion() -> Canvas:
    cv = Canvas(4, 4)  # 64x64
    cx = 32

    # Ground shadow
    cv.ellipse_fill(cx + 2, 58, 27, 5, c("asphalt", 0))

    # --- Hexagonal Stone Terrace Base (육각 석조 기단, y=42..60) ---
    for y in range(42, 54):
        if y < 47:
            hw = 16 + (y - 42) * 2
        else:
            hw = 26 - (y - 47) * 2
        cv.hline(cx - hw, cx + hw, y, c("stone", 4 if y < 48 else 5))
        cv.px(cx - hw, y, c("stone", 0))
        cv.px(cx + hw - 1, y, c("stone", 0))
    cv.hline(18, 46, 47, c("stone", 3))
    cv.vline(32, 43, 53, c("stone", 3))

    for x in range(6, 58):
        dx = abs(x - cx)
        y_top_face = 53 if dx <= 12 else (53 - (dx - 12) // 2)
        y_bot_face = y_top_face + 6
        shade = 4 if x < cx - 12 else (3 if dx <= 12 else 2)
        for y in range(y_top_face, y_bot_face):
            if y == y_top_face:
                cv.px(x, y, c("stone", 6 if shade >= 3 else 4))
            elif y == y_bot_face - 1 or x in (6, 19, 44, 57):
                cv.px(x, y, c("stone", 0))
            else:
                cv.px(x, y, c("stone", shade))

    # Front Stone Steps (x=24..40, y=52..61)
    cv.outline_box(24, 52, 40, 61, c("stone", 4), c("stone", 0))
    for sy in (54, 57, 59):
        cv.hline(26, 38, sy, c("stone", 6))
        cv.hline(26, 38, sy + 1, c("stone", 2))

    # Rear Columns
    for rx in (21, 42):
        cv.rect(rx, 26, rx + 2, 44, c("red", 1))
        cv.vline(rx, 26, 44, c("red", 2))

    # Low wooden side-rail benches on left & right angled bays
    for lx0, lx1 in [(9, 19), (45, 55)]:
        cv.hline(lx0, lx1, 44, c("red", 3))
        cv.hline(lx0, lx1, 45, c("aka", 1))
        cv.vline((lx0 + lx1) // 2, 45, 49, c("red", 2))

    # --- Central Stone Go/Baduk Table & Drum Stools (돌바둑판과 돌의자) ---
    for sx in (21, 43):
        cv.ellipse_fill(sx, 48, 3.0, 1.5, c("stone", 0))
        cv.outline_box(sx - 2, 43, sx + 3, 48, c("stone", 3), c("stone", 0), hi=c("stone", 5))
        cv.ellipse_fill(sx, 43, 2.6, 1.3, c("stone", 6))

    cv.outline_box(29, 43, 35, 50, c("stone", 2), c("stone", 0), hi=c("stone", 4))
    cv.outline_box(25, 39, 39, 45, c("stone", 5), c("stone", 0), hi=c("stone", 6))
    cv.rect(27, 40, 37, 44, c("cream", 4))
    for gx in (29, 31, 33, 35):
        cv.vline(gx, 40, 44, c("cream", 3))
    cv.px(28, 41, c("ink", 0))
    cv.px(30, 41, c("white", 6))
    cv.px(31, 42, c("ink", 0))
    cv.px(33, 41, c("ink", 0))
    cv.px(34, 42, c("white", 6))
    cv.px(30, 43, c("white", 6))
    cv.px(35, 43, c("ink", 0))

    # --- Fore & Side Hexagonal Pavilion Columns ---
    for px, y_end, lit in [(8, 48, True), (18, 52, True), (44, 52, False), (54, 48, False)]:
        cv.rect(px, 26, px + 3, y_end, c("red", 3 if lit else 2))
        cv.vline(px, 26, y_end, c("red", 4 if lit else 3))
        cv.vline(px + 2, 26, y_end, c("aka", 0))
        cv.rect(px - 1, y_end - 1, px + 4, y_end + 1, c("stone", 5))

    # --- Hexagonal Glazed Blue-Tile Pavilion Roof (청기와 육각 지붕, y=2..29) ---
    cv.rect(8, 25, 56, 28, c("midori", 2))
    for x in range(10, 54, 4):
        cv.px(x, 26, c("teal", 4))
        cv.px(x + 2, 26, c("yellow", 4))

    y_apex = 6
    y_eave = 26
    h_roof = y_eave - y_apex
    for dy in range(h_roof + 1):
        y = y_apex + dy
        t = dy / h_roof
        hw_outer = int(round(2 + 27 * (t ** 1.22)))
        hw_inner = int(round(1 + 13 * (t ** 1.18)))
        lx_out, rx_out = cx - hw_outer, cx + hw_outer
        lx_in, rx_in = cx - hw_inner, cx + hw_inner

        for x in range(lx_out, rx_out + 1):
            dist_corner = min(abs(x - lx_out), abs(x - rx_out), abs(x - lx_in), abs(x - rx_in))
            y_up = -2 if (t > 0.80 and dist_corner <= 2) else (-1 if (t > 0.72 and dist_corner <= 3) else 0)
            py = y + y_up

            if x in (lx_out, rx_out):
                cv.px(x, py, c("kawara", 0))
            elif x == lx_in or x == rx_in:
                cv.px(x, py, c("kawara", 6 if x < cx else 5))
                cv.px(x + (1 if x < cx else -1), py, c("tile", 4))
            elif x == lx_out + 1:
                cv.px(x, py, c("kawara", 5))
            elif x == rx_out - 1:
                cv.px(x, py, c("kawara", 4))
            else:
                flute = (x - cx) % 3
                if x < lx_in:
                    base_col = c("tile", 5 if flute == 0 else 3)
                elif x <= rx_in:
                    base_col = c("tile", 4 if flute == 0 else 2)
                else:
                    base_col = c("tile", 3 if flute == 0 else 1)
                if dy == h_roof:
                    cv.px(x, py, c("tile", 5 if flute == 0 else 2))
                    cv.px(x, py + 1, c("kawara", 0))
                elif dy % 4 == 3:
                    cv.px(x, py, c("kawara", 1))
                else:
                    cv.px(x, py, base_col)
                if y_up < 0:
                    cv.px(x, py + 1, c("kawara", 0))

    cv.outline_box(29, 5, 35, 8, c("tile", 5), c("kawara", 0), hi=c("white", 5))
    cv.rect(30, 3, 34, 6, c("yellow", 4))
    cv.px(31, 2, c("yellow", 5))
    cv.px(32, 2, c("yellow", 3))

    return cv


# ---------------------------------------------------------------------------
# 12. mu-w12-cliff-waterfall-pool (structure, 4x5 -> 64x80)
# ---------------------------------------------------------------------------

def build_cliff_waterfall_pool() -> Canvas:
    cv = Canvas(4, 5)  # 64x80

    # Ground contact shadow around pool boulders
    cv.ellipse_fill(34, 73, 27, 6, c("asphalt", 0))

    # --- Natural Fractured Mountain Cliff Wall (절벽 암벽, y=3..56, irregular rock crags) ---
    crag_cols_x = [4, 11, 19, 25, 39, 46, 53, 60]
    for y in range(3, 56):
        lx = 4 + int(2.2 * math.sin(y * 0.27 + 0.5)) + (2 if y > 44 else 0)
        rx = 60 - int(2.2 * math.cos(y * 0.23 + 1.1)) - (2 if y > 44 else 0)
        for x in range(lx, rx):
            if x == lx or x == rx - 1:
                cv.px(x, y, c("pavement", 0))
                continue
            if y < 12:
                # 3/4 Top cliff ledge plane
                cv.px(x, y, c("stone", 4 if x < 30 else 3))
                if y == 11:
                    cv.px(x, y, c("stone", 5 if x < 24 else 4))
                continue

            # Organic jagged vertical fissures + stepped horizontal rock shelves
            jitter = int(1.6 * math.sin(y * 0.35 + x * 0.12))
            is_v_crack = any(abs((x + jitter) - cx_f) == 0 for cx_f in crag_cols_x)
            shelf_y = (y + (x // 8) * 5 + jitter) % 11
            wet_near_falls = (19 <= x <= 45)

            if is_v_crack:
                cv.px(x, y, c("pavement", 0))
            elif shelf_y == 0:
                cv.px(x, y, c("pavement", 0) if wet_near_falls else c("stone", 1))
            elif shelf_y == 1:
                cv.px(x, y, c("pavement", 3) if wet_near_falls else c("stone", 5 if x < 25 else 4))
            else:
                if wet_near_falls:
                    cv.px(x, y, c("pavement", 1 if x > 32 else 2))
                else:
                    cv.px(x, y, c("stone", 3 if x < 25 else 2))

    # Clinging cliff moss & mountain fern clusters
    moss_cols = [c("foliage", 0), c("moss", 1), c("moss", 3), c("moss", 4), c("foliage", 5)]
    draw_leaf_tuft(cv, 13, 8,  7, 4, moss_cols, seed=2)
    draw_leaf_tuft(cv, 50, 9,  8, 4, moss_cols, seed=6)
    draw_leaf_tuft(cv, 10, 28, 5, 3, moss_cols, seed=11)
    draw_leaf_tuft(cv, 54, 33, 5, 3, moss_cols, seed=17)

    # --- Deep Plunge Pool Basin (수련 담소 웅덩이, y=48..75) ---
    cv.ellipse_fill(32, 62, 26, 12, c("pavement", 0))
    cv.ellipse_fill(32, 62, 23, 10, c("glass", 1))
    cv.ellipse_fill(31, 61, 19, 8.2, c("glass", 2))
    cv.ellipse_fill(31, 59, 14, 6.0, c("glass", 3))

    # --- Upper Gorge Stream & Cascading Multi-Stage Waterfall (`glass` + `coolwhite`) ---
    cv.rect(24, 3, 40, 13, c("glass", 2))
    cv.rect(26, 3, 38, 13, c("glass", 4))
    cv.hline(25, 39, 11, c("coolwhite", 4))
    cv.hline(24, 40, 12, c("white", 6))

    for y in range(13, 56):
        widen = (y - 13) // 11
        wx0 = 24 - widen
        wx1 = 40 + widen
        for x in range(wx0, wx1):
            streak = (x * 3 + y // 4) % 7
            if x in (wx0, wx1 - 1):
                cv.px(x, y, c("glass", 3))
            elif streak in (0, 1):
                cv.px(x, y, c("white", 6) if (y % 5 != 0) else c("coolwhite", 5))
            elif streak in (2, 3):
                cv.px(x, y, c("coolwhite", 4 if y < 35 else 5))
            elif streak == 4:
                cv.px(x, y, c("glass", 6))
            else:
                cv.px(x, y, c("glass", 4 if x < 33 else 3))

    # Mid-fall wet rock splitter shelf breaking the cascade
    cv.ellipse_fill(33, 32, 4.5, 2.5, c("pavement", 0))
    cv.ellipse_fill(33, 31.5, 3.5, 1.8, c("pavement", 2))
    cv.hline(30, 36, 30, c("coolwhite", 5))
    for sx, sy in [(28, 32), (37, 32), (27, 34), (38, 34), (32, 34), (34, 35)]:
        cv.rect(sx, sy, sx + 2, sy + 2, c("white", 6))

    # --- Billowing Waterfall Plunge Mist & Concentric Foam Ripples ---
    spray_puffs = [
        (25, 55, 5.0, 2.8, "coolwhite", 4),
        (38, 56, 5.2, 2.8, "coolwhite", 3),
        (31, 54, 6.0, 3.2, "coolwhite", 5),
        (29, 53, 3.8, 2.2, "white", 6),
        (35, 54, 3.5, 2.0, "white", 5),
    ]
    for sx, sy, srx, sry, sramp, si in spray_puffs:
        cv.ellipse_fill(sx, sy, srx, sry, c(sramp, si))
    for rx_r, ry_r, rcol in [(16, 5.5, c("glass", 5)), (20, 7.2, c("glass", 4))]:
        for ang in range(0, 360, 14):
            rad = math.radians(ang)
            px = int(round(31 + rx_r * math.cos(rad)))
            py = int(round(59 + ry_r * math.sin(rad)))
            if py >= 56 and (ang // 14) % 2 == 0:
                cv.px(px, py, rcol)

    # --- Ring of Wet Pool Boulders & Flat-Topped Meditation Rock (수련암) ---
    draw_faceted_crag(cv, 6,  54, 11, 8, "pavement", lit_left=True)
    draw_faceted_crag(cv, 5,  61, 12, 9, "stone",    lit_left=True)
    draw_faceted_crag(cv, 11, 68, 14, 8, "stone",    lit_left=True)
    draw_faceted_crag(cv, 23, 70, 15, 7, "flagstone", lit_left=True)
    draw_faceted_crag(cv, 50, 54, 11, 9, "pavement", lit_left=False)

    # Prominent Flat-Topped Martial Arts Meditation Boulder (수련암, x=39..57, y=61..74)
    cv.ellipse_fill(48, 68, 9.5, 5.5, c("pavement", 0))
    cv.ellipse_fill(48, 67.5, 8.5, 4.6, c("stone", 2))
    cv.ellipse_fill(47.5, 65.5, 7.5, 3.4, c("stone", 4))
    cv.ellipse_fill(46.5, 65.0, 5.5, 2.3, c("stone", 5))
    cv.hline(39, 46, 69, c("coolwhite", 4))
    cv.hline(41, 48, 71, c("glass", 5))

    return cv


# ---------------------------------------------------------------------------
# Preview Contact Sheet Builder (3x Nearest-Neighbor) & Main Entry
# ---------------------------------------------------------------------------

def render_preview_3x(items: list[dict], out_path: Path) -> None:
    """Compose a clean 3x pixel-perfect inspection sheet at `/tmp/preview_w02.png`."""
    scale = 3
    cols = 4
    pad = 18
    label_h = 26

    cards: list[tuple[str, str, Image.Image]] = []
    max_cw = 0
    max_ch = 0
    for it in items:
        im1x = it["canvas"].im
        im3x = im1x.resize((im1x.width * scale, im1x.height * scale), Image.Resampling.NEAREST)
        cards.append((it["id"], f"{it['w']}x{it['h']} ({im1x.width}x{im1x.height})", im3x))
        max_cw = max(max_cw, im3x.width + 24)
        max_ch = max(max_ch, im3x.height + label_h + 20)

    rows = math.ceil(len(cards) / cols)
    sheet_w = pad + cols * (max_cw + pad)
    sheet_h = pad + rows * (max_ch + pad)
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (pid, dim_txt, im3x) in enumerate(cards):
        r = idx // cols
        col = idx % cols
        x0 = pad + col * (max_cw + pad)
        y0 = pad + r * (max_ch + pad)
        draw.rectangle([x0, y0, x0 + max_cw, y0 + max_ch], fill=(42, 44, 58, 255), outline=(78, 82, 104, 255))
        ix = x0 + (max_cw - im3x.width) // 2
        iy = y0 + 10 + (max_ch - label_h - 16 - im3x.height) // 2
        step = 12
        for cy in range(iy, iy + im3x.height, step):
            for cx_i in range(ix, ix + im3x.width, step):
                chk = ((cx_i - ix) // step + (cy - iy) // step) % 2
                col_chk = (54, 57, 72, 255) if chk == 0 else (46, 49, 63, 255)
                draw.rectangle(
                    [cx_i, cy, min(ix + im3x.width, cx_i + step) - 1, min(iy + im3x.height, cy + step) - 1],
                    fill=col_chk,
                )
        sheet.alpha_composite(im3x, (ix, iy))
        short_id = pid.replace("mu-w12-", "")
        draw.text((x0 + 8, y0 + max_ch - label_h + 2), short_id, fill=(235, 235, 245, 255))
        draw.text((x0 + 8, y0 + max_ch - label_h + 13), dim_txt, fill=(165, 175, 195, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"[w02] Saved 3x visual preview -> {out_path} ({sheet_w}x{sheet_h})")


def main() -> None:
    items = [
        {
            "id": "mu-w12-sutra-pagoda",
            "name": "장경각 삼층 목탑",
            "type": "building",
            "w": 6,
            "h": 9,
            "tags": ["murim", "sect", "pagoda", "shaolin", "sutra", "tower", "building"],
            "description": "소림·명문정파 삼층 장경각 목탑 (3단 겹처마 청기와·풍경·주칠 난간·장경각 현판)",
            "canvas": build_sutra_pagoda(),
        },
        {
            "id": "mu-w12-alchemy-furnace-hall",
            "name": "단약방 팔괘 연단전",
            "type": "building",
            "w": 6,
            "h": 6,
            "tags": ["murim", "sect", "alchemy", "bagua", "furnace", "hall", "building"],
            "description": "단약방 팔괘 연단전 (옥상 청동 연기 배출구·태극 팔괘경·청동 장식문·주홍 기둥)",
            "canvas": build_alchemy_furnace_hall(),
        },
        {
            "id": "mu-w12-demon-blood-altar",
            "name": "천마신교 흑요석 혈단",
            "type": "structure",
            "w": 6,
            "h": 5,
            "tags": ["murim", "demon-cult", "altar", "obsidian", "blood", "brazier"],
            "description": "천마신교 흑요석 혈단 제단 (흑요 계단·적색 혈지·혈화 화로 4기·마교 깃발)",
            "canvas": build_demon_blood_altar(),
        },
        {
            "id": "mu-w12-poison-valley-cauldron",
            "name": "만독곡 백독 대가마솥",
            "type": "structure",
            "w": 4,
            "h": 4,
            "tags": ["murim", "poison-valley", "cauldron", "venom", "bronze", "skull"],
            "description": "만독곡 청동 백독 대가마솥 (녹색 독무 기포·해골 조각·장작불)",
            "canvas": build_poison_valley_cauldron(),
        },
        {
            "id": "mu-w12-sword-graveyard",
            "name": "은거지 검총 칼무덤",
            "type": "structure",
            "w": 5,
            "h": 4,
            "tags": ["murim", "sword-graveyard", "greatsword", "hermit", "blades", "mound"],
            "description": "고수 은거지 검총 칼무덤 (바위 언덕에 꽂힌 수십 자루 고검과 중앙 현철중검·검총 비석)",
            "canvas": build_sword_graveyard(),
        },
        {
            "id": "mu-w12-plum-blossom-poles",
            "name": "경공 매화장 말뚝 진법",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["murim", "training", "qinggong", "plum-blossom-poles", "martial-arts"],
            "description": "경공 수련용 매화장 말뚝 진법 (높낮이가 다른 통나무 말뚝 11본)",
            "canvas": build_plum_blossom_poles(),
        },
        {
            "id": "mu-w12-wooden-dummy-pair",
            "name": "무관 목인장 한 쌍",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": ["murim", "training", "wooden-dummy", "murenzhuang", "martial-arts"],
            "description": "무관 목인장 수련 인형 한 쌍 (팔다리 빗장 목인장 2기와 타격 흔적)",
            "canvas": build_wooden_dummy_pair(),
        },
        {
            "id": "mu-w12-bamboo-bridge-v",
            "name": "산곡 청죽 세로 출렁다리",
            "type": "structure",
            "w": 3,
            "h": 5,
            "tags": ["murim", "bridge", "bamboo", "vertical", "mountain", "gorge"],
            "description": "산곡 청죽 엮음 세로 출렁다리 (청죽 대나무 난간·널빤지 상판·석조 교대)",
            "canvas": build_bamboo_bridge_v(),
        },
        {
            "id": "mu-w12-weeping-willow",
            "name": "강변 수양버들 거목",
            "type": "organic",
            "w": 4,
            "h": 5,
            "tags": ["murim", "tree", "willow", "weeping-willow", "riverside", "organic"],
            "description": "강변 수양버들 거목 (늘어진 연녹색 버들가지 군집 수관과 기암 뿌리)",
            "canvas": build_weeping_willow(),
        },
        {
            "id": "mu-w12-red-maple-tree",
            "name": "화산파 단풍 고목",
            "type": "organic",
            "w": 4,
            "h": 5,
            "tags": ["murim", "tree", "maple", "mount-hua", "crimson", "organic"],
            "description": "화산파 단풍 고목 (단풍잎 다층 클러스터 수관 maple/red 램프와 낙엽)",
            "canvas": build_red_maple_tree(),
        },
        {
            "id": "mu-w12-stone-chess-pavilion",
            "name": "산정 육각 바둑 정자",
            "type": "structure",
            "w": 4,
            "h": 4,
            "tags": ["murim", "pavilion", "weiqi", "baduk", "hexagonal", "mountain"],
            "description": "산정 육각 바둑 정자 (청기와 육각 지붕·돌바둑판과 돌의자)",
            "canvas": build_stone_chess_pavilion(),
        },
        {
            "id": "mu-w12-cliff-waterfall-pool",
            "name": "절벽 폭포수와 수련 담소",
            "type": "structure",
            "w": 4,
            "h": 5,
            "tags": ["murim", "waterfall", "cliff", "pool", "meditation", "nature"],
            "description": "절벽 폭포수와 수련 담소 바위 웅덩이 (glass/coolwhite 물보라와 암벽·수련암)",
            "canvas": build_cliff_waterfall_pool(),
        },
    ]

    verify_and_publish("w02", "murim-wuxia", items)
    render_preview_3x(items, Path("/tmp/preview_w02.png"))


if __name__ == "__main__":
    main()
