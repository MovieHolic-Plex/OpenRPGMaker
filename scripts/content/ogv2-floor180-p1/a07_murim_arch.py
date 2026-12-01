#!/usr/bin/env python3
"""Worker A07 — murim-wuxia Terrains & Jianghu Architecture (22 pieces).

Authors 6 seamless 4x4 low-contrast ground terrains + 10 Jianghu signature buildings +
6 courtyard walls, corridors & pavilions in strict 3/4 top-down pixel art locked to
`fable-city.json` (0 palette violations, binary alpha, 0 pure black).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import TRANSPARENT, Canvas, c, verify_and_publish  # noqa: E402

THEME_SLUG = "murim-wuxia"
WORKER_ID = "a07"


# ==============================================================================
# Shared Wuxia / Jianghu Architectural Pixel-Art Helpers
# ==============================================================================


def _hash2(x: int, y: int, seed: int = 17) -> int:
    v = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (v ^ (v >> 13)) & 0xFFFF


def draw_feiyan_roof(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "kawara",
    ridge_ramp: str | None = None,
    trim_ramp: str | None = None,
    flair: int = 4,
    dark_i: int = 1,
    mid_i: int = 3,
    light_i: int = 5,
    ornate_finial: str = "chiwen",
) -> None:
    """Draw a 3/4 Chinese hip-and-gable roof with sweeping upturned flying eaves (feiyan)."""
    rr = ridge_ramp or ramp
    tr = trim_ramp or rr
    h = max(6, y1 - y0)
    ridge_y = y0 + 3
    slope_h = max(4, h - 4)

    # Sweeping curved silhouette: flares wider toward bottom eave, with upturned wing tips
    for dy in range(slope_h):
        y = ridge_y + dy
        t = dy / max(1, slope_h - 1)
        # Concave swoop curve characteristic of Chinese flying eaves
        inset = int(round((1.0 - (t ** 0.78)) * (flair + 5)))
        lx = x0 + inset
        rx = x1 - inset

        # Upturned corner flare on last 4 rows: tips curl outward & upward
        tip_lift = 0
        if dy >= slope_h - 4:
            extra = dy - (slope_h - 4)
            lx -= extra
            rx += extra
            tip_lift = 1 if extra >= 2 else 0

        row_step = dy % 4
        for x in range(lx, rx):
            # Distance from left/right sloping hip edges
            d_left = x - lx
            d_right = (rx - 1) - x
            edge_d = min(d_left, d_right)

            # Outline & flying hip ribs (추녀마루)
            if edge_d == 0:
                cv.px(x, y - tip_lift, c(ramp, max(0, dark_i - 1)))
                if tip_lift:
                    cv.px(x, y, c(tr, min(5, mid_i + 1)))
            elif edge_d == 1:
                cv.px(x, y - tip_lift, c(tr, min(5, light_i)))
                if tip_lift:
                    cv.px(x, y, c(ramp, dark_i))
            elif edge_d == 2:
                cv.px(x, y, c(tr, mid_i))
            else:
                # Corrugated barrel-tile (원와/평와) columns every 4px
                col_phase = (x - (x0 + x1) // 2) % 4
                is_upper = t < 0.45
                if row_step == 3:
                    col = c(ramp, dark_i)
                elif col_phase == 0:
                    # Raised semi-cylindrical barrel tile ridge
                    col = c(ramp, light_i if is_upper else min(light_i, mid_i + 1))
                elif col_phase == 1:
                    col = c(ramp, mid_i + (1 if is_upper else 0))
                elif col_phase == 3:
                    col = c(ramp, max(0, dark_i))
                else:
                    col = c(ramp, mid_i if is_upper else max(dark_i, mid_i - 1))
                cv.px(x, y, col)

    # Main horizontal ridge beam (정마루)
    rx0 = x0 + flair + 4
    rx1 = x1 - flair - 4
    cv.hline(rx0, rx1, ridge_y - 2, c(rr, max(0, dark_i - 1)))
    cv.hline(rx0, rx1, ridge_y - 1, c(rr, light_i))
    cv.hline(rx0, rx1, ridge_y, c(rr, mid_i))
    for x in range(rx0 + 2, rx1 - 2, 4):
        cv.px(x, ridge_y - 1, c(rr, min(len(c_len_helper(rr)) - 1, light_i + 1)))

    # Ridge finials (치미 / 용두) at left & right ends of main ridge
    if ornate_finial == "dragon":
        for side_x, sgn in ((rx0, -1), (rx1 - 1, 1)):
            cv.rect(side_x - 1, ridge_y - 5, side_x + 2, ridge_y, c("yellow", 3))
            cv.px(side_x + sgn, ridge_y - 6, c("yellow", 5))
            cv.px(side_x, ridge_y - 5, c("yellow", 5))
            cv.px(side_x - sgn, ridge_y - 4, c("yellow", 2))
            cv.px(side_x + sgn * 2, ridge_y - 4, c("yellow", 4))
        # Central宝珠 flaming pearl finial
        mcx = (x0 + x1) // 2
        cv.rect(mcx - 2, ridge_y - 5, mcx + 2, ridge_y - 2, c("yellow", 4))
        cv.px(mcx - 1, ridge_y - 6, c("yellow", 5))
        cv.px(mcx, ridge_y - 6, c("yellow", 5))
        cv.px(mcx - 2, ridge_y - 2, c("yellow", 2))
        cv.px(mcx + 1, ridge_y - 2, c("yellow", 2))
    elif ornate_finial == "horn":
        for side_x, sgn in ((rx0, -1), (rx1 - 1, 1)):
            cv.vline(side_x, ridge_y - 6, ridge_y, c("red", 3))
            cv.px(side_x + sgn, ridge_y - 7, c("red", 4))
            cv.px(side_x + sgn * 2, ridge_y - 8, c("red", 5))
            cv.px(side_x - sgn, ridge_y - 4, c("kuro", 1))
    elif ornate_finial == "chiwen":
        for side_x, sgn in ((rx0, -1), (rx1 - 1, 1)):
            cv.rect(side_x - 1, ridge_y - 4, side_x + 2, ridge_y, c(tr, mid_i))
            cv.px(side_x + sgn, ridge_y - 5, c(tr, light_i))
            cv.px(side_x, ridge_y - 4, c(tr, light_i))

    # Eave drip line with round wadang (막새기와) tile-ends & upturned corner tips
    ey = y1 - 2
    ex0 = x0 - 2
    ex1 = x1 + 2
    cv.hline(ex0 + 2, ex1 - 2, ey, c(ramp, max(0, dark_i - 1)))
    for x in range(ex0 + 3, ex1 - 3, 2):
        cv.px(x, ey, c(tr, light_i if (x % 4 == 0) else mid_i))
    cv.hline(ex0 + 3, ex1 - 3, ey + 1, c(ramp, 0))
    # Upturned wing-tip hooks at far left & right
    for sx, sgn in ((ex0 + 2, -1), (ex1 - 3, 1)):
        cv.px(sx + sgn, ey - 2, c(tr, light_i))
        cv.px(sx + sgn * 2, ey - 3, c(tr, light_i))
        cv.px(sx + sgn, ey - 1, c(ramp, dark_i))


def c_len_helper(ramp: str) -> list:
    from _pal import RAMPS
    return RAMPS[ramp]


def draw_dougong_frieze(cv: Canvas, x0: int, x1: int, y: int, bracket_ramp: str = "red", beam_ramp: str = "teal") -> None:
    """Draw traditional Chinese bracket sets (두공) & painted architrave beam under eaves."""
    cv.hline(x0, x1, y, c("kuro", 0))
    cv.hline(x0, x1, y + 1, c(beam_ramp, 2))
    cv.hline(x0, x1, y + 2, c(bracket_ramp, 1))
    for x in range(x0 + 3, x1 - 3, 6):
        cv.rect(x - 1, y, x + 2, y + 2, c(bracket_ramp, 3))
        cv.px(x, y, c("yellow", 4))
        cv.px(x, y + 2, c(beam_ramp, 4))


def draw_pillar(cv: Canvas, x: int, y0: int, y1: int, ramp: str = "red", base_ramp: str = "stone") -> None:
    """Draw a 3px-wide cylindrical vermilion/wood column with carved stone drum plinth."""
    cv.vline(x - 1, y0, y1 - 2, c(ramp, 1))
    cv.vline(x, y0, y1 - 2, c(ramp, 3))
    cv.vline(x + 1, y0, y1 - 2, c(ramp, 2))
    # Top capital ring
    cv.hline(x - 1, x + 2, y0, c(ramp, 0))
    cv.px(x, y0 + 1, c("yellow", 3))
    # Carved stone drum base (주초석)
    cv.rect(x - 2, y1 - 2, x + 3, y1, c(base_ramp, 3))
    cv.hline(x - 2, x + 3, y1 - 2, c(base_ramp, 5))
    cv.px(x + 2, y1 - 1, c(base_ramp, 1))


def draw_plaque(
    cv: Canvas,
    cx: int,
    y0: int,
    w_px: int = 22,
    h_px: int = 8,
    board_ramp: str = "darkwood",
    frame_ramp: str = "yellow",
    ink_ramp: str = "yellow",
) -> None:
    """Draw an inscribed Jianghu signboard (편액/현판) with crisp 3-glyph pixel calligraphy."""
    x0 = cx - w_px // 2
    x1 = x0 + w_px
    y1 = y0 + h_px
    cv.outline_box(x0, y0, x1, y1, c(board_ramp, 1), c(frame_ramp, 3), hi=c(frame_ramp, 4), sh=c(board_ramp, 0))
    # Three crisp calligraphy glyphs inside
    gy = y0 + 2
    gh = max(3, h_px - 4)
    step = max(5, (w_px - 4) // 3)
    for idx in range(3):
        gx = x0 + 3 + idx * step
        cv.hline(gx, gx + 3, gy, c(ink_ramp, 5))
        cv.vline(gx + 1, gy, gy + gh, c(ink_ramp, 4))
        if gh >= 4:
            cv.hline(gx, gx + 3, gy + gh - 1, c(ink_ramp, 4))
        cv.px(gx + 2, gy + 1, c(ink_ramp, 5))


def draw_red_lantern(cv: Canvas, cx: int, y0: int, scale: int = 1) -> None:
    """Draw a glowing silk palace lantern (홍등) with gold caps & tassel."""
    cv.px(cx, y0, c("wood", 1))
    if scale == 1:
        cv.hline(cx - 1, cx + 2, y0 + 1, c("yellow", 3))
        cv.rect(cx - 2, y0 + 2, cx + 3, y0 + 5, c("red", 3))
        cv.rect(cx - 1, y0 + 2, cx + 2, y0 + 5, c("red", 4))
        cv.px(cx, y0 + 3, c("yellow", 5))
        cv.hline(cx - 1, cx + 2, y0 + 5, c("yellow", 3))
        cv.vline(cx, y0 + 6, y0 + 8, c("red", 3))
    else:
        cv.hline(cx - 2, cx + 3, y0 + 1, c("yellow", 3))
        cv.ellipse_fill(cx, y0 + 4, 3.2, 2.6, c("red", 3))
        cv.rect(cx - 1, y0 + 3, cx + 2, y0 + 6, c("red", 4))
        cv.px(cx, y0 + 4, c("yellow", 5))
        cv.hline(cx - 2, cx + 3, y0 + 7, c("yellow", 3))
        cv.vline(cx, y0 + 8, y0 + 10, c("yellow", 4))


def draw_lattice_window(cv: Canvas, x0: int, y0: int, x1: int, y1: int, frame_ramp: str = "red", lit: bool = True) -> None:
    """Draw traditional Chinese lattice window with warm candlelit rice-paper backing."""
    bg = c("cream", 4) if lit else c("darkwood", 1)
    hi = c("yellow", 5) if lit else c("darkwood", 2)
    cv.outline_box(x0, y0, x1, y1, bg, c(frame_ramp, 1))
    if lit and x1 - x0 > 4 and y1 - y0 > 4:
        cv.rect(x0 + 2, y0 + 2, x1 - 2, (y0 + y1) // 2, hi)
    # Lattice mullions
    for x in range(x0 + 3, x1 - 1, 3):
        cv.vline(x, y0 + 1, y1 - 1, c(frame_ramp, 2))
    for y in range(y0 + 3, y1 - 1, 3):
        cv.hline(x0 + 1, x1 - 1, y, c(frame_ramp, 2))
    # Sill
    cv.hline(x0 - 1, x1 + 1, y1, c("wood", 2))


def draw_stone_plinth_and_stairs(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    sx0: int,
    sx1: int,
    ramp: str = "stone",
    imperial_ramp_carving: bool = False,
) -> None:
    """Draw 3/4 ashlar stone foundation terrace (기단) + south central steps + drop shadow."""
    # Top terrace edge
    cv.hline(x0, x1, y0, c(ramp, 6))
    cv.hline(x0, x1, y0 + 1, c(ramp, 5))
    # Ashlar front courses
    for y in range(y0 + 2, y1):
        ry = (y - (y0 + 2)) % 4
        row_idx = (y - (y0 + 2)) // 4
        off = 5 if (row_idx % 2) else 0
        for x in range(x0, x1):
            if x == x0 or x == x1 - 1 or y == y1 - 1:
                cv.px(x, y, c(ramp, 1))
            elif ry == 3 or ((x - x0 + off) % 10 == 0):
                cv.px(x, y, c(ramp, 2))
            elif ry == 0:
                cv.px(x, y, c(ramp, 5))
            else:
                cv.px(x, y, c(ramp, 3 if (x + row_idx) % 7 == 0 else 4))

    # Central protruding stone stairs (계단 + 소맷돌 cheek-stones)
    cv.rect(sx0 - 2, y0, sx0, y1 + 1, c(ramp, 5))
    cv.vline(sx0 - 3, y0 + 1, y1 + 1, c(ramp, 2))
    cv.rect(sx1, y0, sx1 + 2, y1 + 1, c(ramp, 4))
    cv.vline(sx1 + 2, y0 + 1, y1 + 1, c(ramp, 1))

    for y in range(y0, y1 + 1):
        step_phase = (y - y0) % 2
        col = c(ramp, 6 if step_phase == 0 else 3)
        cv.hline(sx0, sx1, y, col)

    if imperial_ramp_carving and (sx1 - sx0) >= 18:
        # Carved marble cloud slab (단폐석) in middle of grand staircase
        mcx = (sx0 + sx1) // 2
        cv.outline_box(mcx - 4, y0 + 1, mcx + 4, y1, c(ramp, 5), c(ramp, 2))
        for y in range(y0 + 2, y1 - 1, 2):
            cv.px(mcx - 1 + (y % 3), y, c(ramp, 6))
            cv.px(mcx + 1 - (y % 3), y, c(ramp, 3))

    # Ground contact shadow (strictly non-black)
    cv.drop_shadow(x0 + 1, y1, x1 + 2, y1 + 2, c("asphalt", 0))
    cv.drop_shadow(x1, y0 + 2, x1 + 2, y1 + 1, c("asphalt", 0))


# ==============================================================================
# PART A — 6 Toroidal Seamless 4x4 (64x64px) Ground Terrains
# ==============================================================================


def build_ter_mountain_soil() -> dict:
    """1. mu-f18-ter-mountain-soil: warm mountain packed soil using earth 2,3."""
    cv = Canvas(4, 4, c("earth", 2))
    # Smooth periodic multi-harmonic packed-earth undulations on 64x64 torus
    for y in range(64):
        wy = math.sin(2.0 * math.pi * y / 64.0) * 1.1 + math.cos(4.0 * math.pi * y / 64.0) * 0.6
        for x in range(64):
            wx = math.sin(2.0 * math.pi * (x + y * 0.5) / 32.0) * 0.9 + math.cos(2.0 * math.pi * (x - y) / 64.0) * 0.8
            v = wy + wx
            if v > 0.25:
                cv.px(x, y, c("earth", 3))
            else:
                cv.px(x, y, c("earth", 2))

    # Toroidal packed-clay sunlit pads (earth 4 buffered by earth 3) & tamped hollows (earth 1 buffered by earth 2)
    for k in range(26):
        cx = (_hash2(k, 3, 11)) % 64
        cy = (_hash2(k, 9, 23)) % 64
        is_hi = (k % 2 == 0)
        outer = c("earth", 3 if is_hi else 2)
        inner = c("earth", 4 if is_hi else 1)
        for dy in range(-2, 3):
            for dx in range(-4, 5):
                if dx * dx + (dy * 2) * (dy * 2) <= 16:
                    cv.px((cx + dx) % 64, (cy + dy) % 64, outer)
                if dx * dx + (dy * 2) * (dy * 2) <= 5:
                    cv.px((cx + dx) % 64, (cy + dy) % 64, inner)

    return {
        "id": "mu-f18-ter-mountain-soil",
        "name": "강호 산길 다진 황토 바탕",
        "type": "terrain",
        "w": 4,
        "h": 4,
        "place": "ground",
        "tags": ["murim", "wuxia", "terrain", "soil", "mountain", "ground"],
        "description": "강호 산길과 문파 외곽의 단단히 다져진 황토 지형 (64x64 심리스)",
        "canvas": cv,
    }


def build_ter_jade_stream() -> dict:
    """2. mu-f18-ter-jade-stream: calm emerald jade water (teal 3,4 + midori 4,5 buffer, span 15.3 <= 20)."""
    cv = Canvas(4, 4, c("teal", 3))
    # Toroidal horizontal emerald currents
    for y in range(64):
        for x in range(64):
            ang1 = 2.0 * math.pi * (y / 32.0 + 0.125 * math.sin(2.0 * math.pi * x / 32.0))
            ang2 = 2.0 * math.pi * ((x + 2 * y) / 64.0)
            wave = math.sin(ang1) + 0.55 * math.cos(ang2)
            if wave < -0.65:
                cv.px(x, y, c("midori", 4))
            else:
                cv.px(x, y, c("teal", 3))

    # Soft teal[4] jade water ripples buffered by midori[5] so adjacent dL stays ultra-low
    ripple_anchors = [
        (8, 6, 7), (38, 10, 8), (22, 20, 6), (52, 24, 7),
        (12, 36, 8), (44, 40, 6), (28, 52, 7), (58, 56, 6),
    ]
    for rx, ry, rw in ripple_anchors:
        for dy in (-1, 0, 1):
            for dx in range(-rw - 1, rw + 2):
                cv.px((rx + dx) % 64, (ry + dy) % 64, c("midori", 5))
        for dx in range(-rw + 1, rw):
            cv.px((rx + dx) % 64, ry % 64, c("teal", 4))

    return {
        "id": "mu-f18-ter-jade-stream",
        "name": "비취 계곡 맑은 수면",
        "type": "terrain",
        "w": 4,
        "h": 4,
        "place": "ground",
        "passage": "blocked",
        "tags": ["murim", "wuxia", "terrain", "water", "jade", "stream", "ground"],
        "description": "약왕곡과 명문 정파 계곡을 흐르는 맑은 비취빛 수면 지형 (64x64 심리스, 통행 불가)",
        "canvas": cv,
    }


def build_ter_bluestone_road() -> dict:
    """3. mu-f18-ter-bluestone-road: ashlar blue-grey stone slabs using kawara 3,4 (+ subtle lane bevel)."""
    cv = Canvas(4, 4, c("kawara", 4))
    # 8 rows of 8px-high x 16px-wide running-bond ashlar bluestone slabs (exact 64x64 torus)
    for row in range(8):
        y0 = row * 8
        off = 8 if (row % 2 == 1) else 0
        for col_i in range(4):
            sx0 = col_i * 16 + off
            tone = c("pavement", 3) if ((row + col_i) % 3 == 0) else c("kawara", 4)
            for dy in range(8):
                y = (y0 + dy) % 64
                for dx in range(16):
                    x = (sx0 + dx) % 64
                    if dy == 7 or dx == 15:
                        # Mortar seam
                        cv.px(x, y, c("kawara", 3))
                    elif dy == 0 and 2 <= dx <= 12:
                        # Subtle top-edge slab highlight
                        cv.px(x, y, c("lane", 2))
                    else:
                        cv.px(x, y, tone)
            # Subtle weathered chisel dimple inside slab
            cx = (sx0 + 5 + ((row * 3 + col_i * 5) % 6)) % 64
            cy = (y0 + 3 + ((row + col_i) % 2)) % 64
            cv.px(cx, cy, c("kawara", 3))
            cv.px((cx + 1) % 64, cy, c("kawara", 3))

    return {
        "id": "mu-f18-ter-bluestone-road",
        "name": "청석판 문파 광장 바닥",
        "type": "terrain",
        "w": 4,
        "h": 4,
        "place": "ground",
        "tags": ["murim", "wuxia", "terrain", "stone", "bluestone", "plaza", "ground"],
        "description": "무림 명문대파 연무장과 대웅전 광장에 깔린 정교한 청석판 석재 바닥 (64x64 심리스)",
        "canvas": cv,
    }


def build_ter_bamboo_moss() -> dict:
    """4. mu-f18-ter-bamboo-moss: lush green bamboo-forest moss turf using lawn 2,3 (+ lawn 4 / moss 3)."""
    cv = Canvas(4, 4, c("lawn", 2))
    # Soft organic moss cushions (periodic on 64x64)
    for y in range(64):
        for x in range(64):
            w = (
                math.sin(2.0 * math.pi * x / 32.0)
                + math.cos(2.0 * math.pi * y / 32.0)
                + 0.7 * math.sin(2.0 * math.pi * (x + y) / 32.0)
            )
            if w > -0.15:
                cv.px(x, y, c("lawn", 3))

    # Clustered 3-4px moss tufts & bamboo-leaf turf blades (no 1px salt noise!)
    for k in range(36):
        tx = (_hash2(k, 5, 41)) % 64
        ty = (_hash2(k, 13, 73)) % 64
        col = c("lawn", 4) if (k % 3 == 0) else (c("moss", 3) if (k % 3 == 1) else c("lawn", 2))
        buf = c("lawn", 3)
        for dy in range(-1, 2):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 2:
                    cv.px((tx + dx) % 64, (ty + dy) % 64, buf)
        cv.px(tx, ty, col)
        cv.px((tx + 1) % 64, ty, col)
        cv.px(tx, (ty + 1) % 64, col)

    return {
        "id": "mu-f18-ter-bamboo-moss",
        "name": "죽림 이끼 풀밭",
        "type": "terrain",
        "w": 4,
        "h": 4,
        "place": "ground",
        "tags": ["murim", "wuxia", "terrain", "bamboo", "moss", "grass", "ground"],
        "description": "은거 고수의 죽림과 매화림 바닥을 덮은 촉촉한 청록 이끼 풀밭 (64x64 심리스)",
        "canvas": cv,
    }


def build_ter_courtyard_brick() -> dict:
    """5. mu-f18-ter-courtyard-brick: herringbone grey courtyard bricks using flagstone 2,3."""
    cv = Canvas(4, 4, c("flagstone", 3))
    # Exact mathematical domino herringbone tiling on 4px subgrid -> 8x4 and 4x8 bricks, period 16x16 (4x4 in 64x64)
    # Using stone[2] (L=50.9) & flagstone[2] (L=48.2) mortar + flagstone[3] (L=58.2) body + lane[2] (L=60.9) top glint
    for y in range(64):
        gy, ly = y // 4, y % 4
        for x in range(64):
            gx, lx = x // 4, x % 4
            d = (gx + gy) % 4
            if d in (0, 1):
                # Horizontal 8x4 brick spanning d=0 (left half) and d=1 (right half)
                bx = lx + (4 if d == 1 else 0)
                by = ly
                brick_id = ((gx - (1 if d == 1 else 0)) * 7 + gy * 13) & 7
                is_mortar = (by == 3) or (bx == 7)
                is_corner = (by == 3) and (bx == 7)
                is_hi = (by == 0) and (1 <= bx <= 5) and (brick_id % 2 == 0)
            else:
                # Vertical 4x8 brick spanning d=2 (top half) and d=3 (bottom half)
                bx = lx
                by = ly + (4 if d == 3 else 0)
                brick_id = (gx * 11 + (gy - (1 if d == 3 else 0)) * 5) & 7
                is_mortar = (bx == 3) or (by == 7)
                is_corner = (bx == 3) and (by == 7)
                is_hi = (bx == 0) and (1 <= by <= 5) and (brick_id % 2 == 1)

            if is_corner:
                cv.px(x, y, c("flagstone", 2))
            elif is_mortar:
                cv.px(x, y, c("stone", 2))
            elif is_hi:
                cv.px(x, y, c("lane", 2))
            else:
                cv.px(x, y, c("lane", 1) if brick_id == 0 else c("flagstone", 3))

    return {
        "id": "mu-f18-ter-courtyard-brick",
        "name": "중원 전돌 마당 바닥",
        "type": "terrain",
        "w": 4,
        "h": 4,
        "place": "ground",
        "tags": ["murim", "wuxia", "terrain", "brick", "courtyard", "herringbone", "ground"],
        "description": "중원 세가와 표국 안마당에 어슷물림(헤링본)으로 촘촘히 깐 회색 전돌 바닥 (64x64 심리스)",
        "canvas": cv,
    }


def build_ter_wood_hall_floor() -> dict:
    """6. mu-f18-ter-wood-hall-floor: polished lacquered wood hall planks using floorwood 2,3."""
    cv = Canvas(4, 4, c("floorwood", 3))
    # 8 rows of 8px-tall x 32px-long staggered polished nanmu lacquered planks
    for row in range(8):
        y0 = row * 8
        off = 16 if (row % 2 == 1) else 0
        for p_idx in range(2):
            px0 = p_idx * 32 + off
            warm_alt = ((row + p_idx) % 2 == 0)
            for dy in range(8):
                y = (y0 + dy) % 64
                for dx in range(32):
                    x = (px0 + dx) % 64
                    if dy == 7 or dx == 31:
                        cv.px(x, y, c("floorwood", 2))
                    elif dy in (2, 5) and ((dx + row * 5) % 11 < 5):
                        # Smooth lacquered reddish-amber woodgrain wave
                        cv.px(x, y, c("aka", 4) if warm_alt else c("cha", 4))
                    else:
                        cv.px(x, y, c("floorwood", 3))

    return {
        "id": "mu-f18-ter-wood-hall-floor",
        "name": "대전 붉은 남목 마루",
        "type": "terrain",
        "w": 4,
        "h": 4,
        "place": "ground",
        "tags": ["murim", "wuxia", "terrain", "wood", "floor", "hall", "ground"],
        "description": "장문인 대전과 누각 실내에 옻칠해 윤기를 낸 붉은 금사남목 마루 바닥 (64x64 심리스)",
        "canvas": cv,
    }


# ==============================================================================
# PART B — 10 Jianghu Signature Buildings
# ==============================================================================


def build_bld_orthodox_grand_hall() -> dict:
    """7. mu-f18-bld-orthodox-grand-hall (w=9, h=7 -> 144x112px): Orthodox sect grand hall."""
    cv = Canvas(9, 7)  # 144 x 112

    # Lower colonnade wall backing before roofs so eaves overhang naturally
    cv.rect(14, 52, 130, 93, c("red", 1))
    cv.rect(18, 54, 126, 92, c("cream", 4))
    # Dado wainscotting along lower wall
    cv.rect(18, 80, 126, 92, c("red", 2))
    cv.hline(18, 126, 80, c("yellow", 3))

    # Upper clerestory wall between upper & lower eaves
    cv.rect(24, 28, 120, 38, c("red", 2))
    draw_dougong_frieze(cv, 22, 122, 29, bracket_ramp="red", beam_ramp="teal")

    # Lower sweeping jade/sapphire glazed eave skirt (중첨 하단 비처마)
    draw_feiyan_roof(
        cv, 8, 34, 136, 56,
        ramp="teal", ridge_ramp="kawara", trim_ramp="yellow",
        flair=5, dark_i=1, mid_i=3, light_i=4, ornate_finial="chiwen",
    )
    # Upper majestic sapphire/jade hip-and-gable roof with golden dragon finials
    draw_feiyan_roof(
        cv, 18, 5, 126, 31,
        ramp="teal", ridge_ramp="yellow", trim_ramp="yellow",
        flair=5, dark_i=1, mid_i=3, light_i=5, ornate_finial="dragon",
    )
    # Subtle kawara structural hip accents along lower eave shadow
    draw_dougong_frieze(cv, 14, 130, 55, bracket_ramp="red", beam_ramp="kawara")

    # Imperial plaque "정무전" centered under upper/lower eave
    draw_plaque(cv, 72, 33, w_px=28, h_px=9, board_ramp="navy", frame_ramp="yellow", ink_ramp="yellow")

    # Grand central south 4-leaf palace doorway (x=54..90, y=60..92)
    cv.outline_box(52, 58, 92, 93, c("darkwood", 0), c("yellow", 3))
    # Open center gap revealing red-carpeted ceremonial hall & golden altar gleam
    cv.rect(65, 61, 79, 92, c("darkwood", 1))
    cv.rect(67, 76, 77, 92, c("red", 2))
    cv.hline(68, 76, 67, c("yellow", 4))
    cv.rect(69, 68, 75, 73, c("yellow", 3))
    # Left & right open vermilion door leaves with gold stud rows & lattice tops
    for dx0, dx1 in ((54, 65), (79, 90)):
        cv.outline_box(dx0, 60, dx1, 92, c("red", 2), c("red", 0))
        draw_lattice_window(cv, dx0 + 1, 61, dx1 - 1, 74, frame_ramp="red", lit=True)
        for sy in (77, 81, 85, 89):
            for sx in range(dx0 + 2, dx1 - 1, 3):
                cv.px(sx, sy, c("yellow", 4))

    # Flanking tall lattice windows on left & right bays
    draw_lattice_window(cv, 24, 61, 44, 79, frame_ramp="red", lit=True)
    draw_lattice_window(cv, 100, 61, 120, 79, frame_ramp="red", lit=True)

    # 6 Vermilion colonnade pillars with white marble drum bases
    for px_col in (17, 47, 52, 91, 96, 126):
        draw_pillar(cv, px_col, 57, 93, ramp="red", base_ramp="white")

    # Hanging palace lanterns
    draw_red_lantern(cv, 34, 57, scale=2)
    draw_red_lantern(cv, 110, 57, scale=2)

    # White marble plinth & carved cloud-dragon imperial staircase
    draw_stone_plinth_and_stairs(cv, 10, 92, 134, 109, 54, 90, ramp="white", imperial_ramp_carving=True)
    # Marble corner balustrade posts on terrace flanks
    for bx in range(14, 50, 8):
        cv.rect(bx, 88, bx + 3, 93, c("coolwhite", 5))
        cv.px(bx + 1, 87, c("white", 6))
        cv.rect(bx + 3, 90, bx + 8, 92, c("coolwhite", 3))
    for bx in range(94, 128, 8):
        cv.rect(bx, 88, bx + 3, 93, c("coolwhite", 5))
        cv.px(bx + 1, 87, c("white", 6))
        if bx + 8 <= 130:
            cv.rect(bx + 3, 90, bx + 8, 92, c("coolwhite", 3))

    return {
        "id": "mu-f18-bld-orthodox-grand-hall",
        "name": "정파 본산 장문인 대전",
        "type": "building",
        "w": 9,
        "h": 7,
        "tags": ["murim", "wuxia", "orthodox", "sect", "grand-hall", "palace", "building"],
        "description": "비취빛 유리기와 중첨 지붕과 황금 용두 치미, 주칠 대열주와 백옥 기단을 갖춘 정파 본산 장문인 대전",
        "canvas": cv,
    }


def build_bld_demonic_blood_pavilion() -> dict:
    """8. mu-f18-bld-demonic-blood-pavilion (w=8, h=6 -> 128x96px): Demonic cult blood pavilion."""
    cv = Canvas(8, 6)  # 128 x 96

    # Obsidian dark stone facade backing
    cv.rect(14, 44, 114, 79, c("kuro", 1))
    cv.brick_course(16, 46, 112, 78, ramp="kuro", base_i=2, mortar_i=0, hi_i=3, row_h=4, brick_w=8)

    # Upper & lower sharp horned obsidian roofs with blood-crimson ridge & eave trim
    draw_feiyan_roof(
        cv, 8, 22, 120, 47,
        ramp="kuro", ridge_ramp="red", trim_ramp="red",
        flair=6, dark_i=1, mid_i=2, light_i=4, ornate_finial="horn",
    )
    draw_feiyan_roof(
        cv, 20, 4, 108, 25,
        ramp="kuro", ridge_ramp="red", trim_ramp="red",
        flair=5, dark_i=0, mid_i=2, light_i=4, ornate_finial="horn",
    )
    draw_dougong_frieze(cv, 14, 114, 46, bracket_ramp="red", beam_ramp="kuro")

    # Crimson cult plaque ("흑혈전")
    draw_plaque(cv, 64, 26, w_px=24, h_px=8, board_ramp="kuro", frame_ramp="red", ink_ramp="red")

    # Menacing double portal (x=46..82, y=50..79) glowing with sinister crimson-amber firelight
    cv.outline_box(45, 49, 83, 79, c("kuro", 0), c("red", 2))
    cv.rect(56, 52, 72, 79, c("ink", 0))
    cv.rect(59, 64, 69, 79, c("red", 1))
    cv.rect(61, 69, 67, 79, c("red", 3))
    cv.hline(62, 66, 72, c("orange", 4))
    # Heavy iron-spiked crimson door leaves pulled back on sides
    for dx0, dx1 in ((47, 56), (72, 81)):
        cv.outline_box(dx0, 51, dx1, 78, c("maple", 2), c("kuro", 0))
        for sy in (55, 61, 67, 73):
            cv.px(dx0 + 3, sy, c("steel", 5))
            cv.px(dx0 + 6, sy, c("steel", 5))

    # Narrow slit cult windows glowing crimson + tattered blood banners
    for wx0 in (23, 95):
        cv.outline_box(wx0, 53, wx0 + 10, 70, c("red", 1), c("kuro", 0))
        cv.vline(wx0 + 4, 55, 68, c("red", 4))
        cv.vline(wx0 + 5, 55, 68, c("orange", 4))
        cv.vline(wx0 + 2, 54, 69, c("kuro", 1))
        cv.vline(wx0 + 7, 54, 69, c("kuro", 1))

    # Dark crimson-lacquered pillars + hanging blood banners
    for px_col in (18, 43, 84, 109):
        draw_pillar(cv, px_col, 48, 79, ramp="maple", base_ramp="kuro")
    for bx in (36, 90):
        cv.rect(bx, 49, bx + 4, 68, c("red", 2))
        cv.vline(bx + 1, 50, 66, c("red", 3))
        cv.px(bx, 68, c("red", 2))
        cv.px(bx + 3, 68, c("red", 2))

    # Dark basalt plinth
    draw_stone_plinth_and_stairs(cv, 10, 78, 118, 93, 48, 80, ramp="kuro")

    # Twin iron chain braziers flanking south doorway with roaring crimson flames
    for bcx in (30, 98):
        # Diagonal iron chains from eave to brazier
        for i in range(10):
            cv.px(bcx - 5 + i // 2, 48 + i * 2, c("steel", 3 if i % 2 == 0 else 1))
            cv.px(bcx + 5 - i // 2, 48 + i * 2, c("steel", 3 if i % 2 == 0 else 1))
        # Iron cauldron bowl & tripod legs
        cv.ellipse_fill(bcx, 73, 6, 3, c("steel", 2))
        cv.hline(bcx - 6, bcx + 7, 71, c("steel", 4))
        cv.vline(bcx - 4, 75, 83, c("kuro", 1))
        cv.vline(bcx + 4, 75, 83, c("kuro", 1))
        cv.vline(bcx, 76, 84, c("kuro", 0))
        # Crimson-orange fire tongue
        cv.ellipse_fill(bcx, 69, 4.5, 3.0, c("red", 3))
        cv.ellipse_fill(bcx, 68, 3.0, 2.5, c("orange", 4))
        cv.rect(bcx - 1, 66, bcx + 2, 69, c("yellow", 5))
        cv.px(bcx, 64, c("red", 4))

    return {
        "id": "mu-f18-bld-demonic-blood-pavilion",
        "name": "마교 흑혈전 누각",
        "type": "building",
        "w": 8,
        "h": 6,
        "tags": ["murim", "wuxia", "demonic", "cult", "pavilion", "dark", "building"],
        "description": "흑요석 기와와 핏빛 처마선, 쇠사슬 화로와 적색 안광이 감도는 마교 흑혈전 본전 누각",
        "canvas": cv,
    }


def build_bld_beggar_clan_tavern() -> dict:
    """9. mu-f18-bld-beggar-clan-tavern (w=7, h=5 -> 112x80px): Rustic tavern with wine flag & jars."""
    cv = Canvas(7, 5)  # 112 x 80

    # Rustic timber & plaster tavern body
    cv.rect(12, 32, 96, 68, c("wood", 2))
    cv.rect(15, 34, 93, 67, c("cream", 3))
    # Lower timber wainscoting
    for x in range(15, 93):
        cv.vline(x, 54, 67, c("wood", 2 if x % 3 == 0 else 3))

    # Grey kawara tile roof with rustic moss tufts
    draw_feiyan_roof(
        cv, 8, 4, 100, 33,
        ramp="kawara", ridge_ramp="kawara", trim_ramp="ibushi",
        flair=4, dark_i=1, mid_i=3, light_i=5, ornate_finial="chiwen",
    )
    # Moss patches on rustic roof
    for mx, my in ((26, 16), (28, 17), (74, 21), (76, 22)):
        cv.rect(mx, my, mx + 4, my + 2, c("moss", 3))
        cv.px(mx + 1, my, c("moss", 4))

    # Projecting woven bamboo & straw porch awning over front
    for dy in range(10):
        y = 33 + dy
        ax0 = 10 - dy // 3
        ax1 = 98 + dy // 3
        for x in range(ax0, ax1):
            if dy == 9:
                cv.px(x, y, c("wood", 1))
            elif (x + dy) % 4 == 0:
                cv.px(x, y, c("moss", 3))
            else:
                cv.px(x, y, c("straw", 4 if dy < 4 else 3))
    # Bamboo cross-poles on awning
    cv.hline(9, 99, 36, c("moss", 2))
    cv.hline(8, 100, 40, c("moss", 2))

    # Diagonal bamboo pole on right projecting a gourd + fluttering wine banner (酒旗)
    for i in range(16):
        cv.px(92 + i, 24 - i // 2, c("straw", 4))
        cv.px(92 + i, 25 - i // 2, c("moss", 2))
    # Hanging double-bulb calabash gourd (표주박)
    cv.ellipse_fill(106, 21, 2.2, 2.0, c("straw", 4))
    cv.ellipse_fill(106, 25, 3.2, 2.8, c("straw", 3))
    cv.px(105, 24, c("straw", 5))
    cv.px(106, 18, c("red", 3))
    # Wine flag (straw cloth + crimson serrated border + red glyph)
    cv.outline_box(95, 26, 109, 44, c("straw", 5), c("red", 3))
    # Serrated swallowtail bottom on flag
    for fx in range(95, 109, 2):
        cv.px(fx, 44, c("red", 3))
        cv.px(fx, 45, c("red", 2))
    # Pixel glyph '酒' on banner
    cv.vline(98, 30, 39, c("red", 2))
    cv.rect(100, 30, 106, 40, c("red", 3))
    cv.rect(101, 32, 105, 38, c("straw", 5))
    cv.hline(100, 106, 35, c("red", 2))

    # Open tavern doorway & warm counter window
    cv.outline_box(40, 44, 66, 68, c("darkwood", 1), c("wood", 1))
    # Warm tavern interior table & lantern glow inside open south doorway
    cv.rect(44, 46, 62, 67, c("darkwood", 2))
    cv.rect(46, 56, 60, 62, c("cedar", 3))
    cv.rect(50, 48, 56, 52, c("yellow", 4))
    draw_lattice_window(cv, 19, 45, 35, 57, frame_ramp="wood", lit=True)
    draw_lattice_window(cv, 71, 45, 88, 57, frame_ramp="wood", lit=True)

    # Tavern signboard ("취선루") & red lantern
    draw_plaque(cv, 53, 33, w_px=20, h_px=7, board_ramp="wood", frame_ramp="cedar", ink_ramp="yellow")
    draw_red_lantern(cv, 37, 43, scale=1)

    # Stone threshold base
    draw_stone_plinth_and_stairs(cv, 10, 67, 98, 77, 42, 64, ramp="flagstone")

    # Stacked terracotta wine jars (술독) sealed with red cloth covers out front on right & left!
    jar_positions = [(74, 65), (83, 66), (78, 60), (22, 66), (29, 67)]
    for jx, jy in jar_positions:
        cv.ellipse_fill(jx, jy + 5, 4.2, 4.2, c("cha", 3))
        cv.ellipse_fill(jx - 1, jy + 4, 2.8, 3.0, c("cha", 4))
        cv.px(jx - 1, jy + 3, c("cha", 5))
        # Red cloth seal tied around jar mouth
        cv.rect(jx - 3, jy, jx + 3, jy + 2, c("red", 3))
        cv.hline(jx - 2, jx + 2, jy, c("red", 4))
        cv.hline(jx - 3, jx + 3, jy + 2, c("straw", 4))

    return {
        "id": "mu-f18-bld-beggar-clan-tavern",
        "name": "개방 주막 취선루",
        "type": "building",
        "w": 7,
        "h": 5,
        "tags": ["murim", "wuxia", "tavern", "inn", "beggar-clan", "wine", "building"],
        "description": "대나무 차양과 표주박 주령기, 붉은 보자기로 봉한 술독이 쌓인 강호 개방의 단골 주막 취선루",
        "canvas": cv,
    }


def build_bld_escort_biaoju() -> dict:
    """10. mu-f18-bld-escort-biaoju (w=8, h=6 -> 128x96px): Fortified escort agency gatehouse."""
    cv = Canvas(8, 6)  # 128 x 96

    # Fortified battered white plaster courtyard gatehouse walls + stone lower dado
    cv.rect(10, 40, 118, 80, c("white", 4))
    cv.rect(10, 40, 118, 43, c("white", 2))
    # Stone ashlar fortified lower half
    cv.brick_course(10, 62, 118, 80, ramp="pavement", base_i=3, mortar_i=1, hi_i=4, row_h=4, brick_w=8)
    cv.hline(10, 118, 61, c("kawara", 2))

    # Central raised gatehouse roof (문루) + flanking lower wing roofs
    draw_feiyan_roof(
        cv, 6, 22, 44, 41,
        ramp="kawara", ridge_ramp="kawara", trim_ramp="kawara",
        flair=3, dark_i=1, mid_i=3, light_i=5, ornate_finial="chiwen",
    )
    draw_feiyan_roof(
        cv, 84, 22, 122, 41,
        ramp="kawara", ridge_ramp="kawara", trim_ramp="kawara",
        flair=3, dark_i=1, mid_i=3, light_i=5, ornate_finial="chiwen",
    )
    # Central elevated watchtower gatehouse roof
    cv.rect(38, 25, 90, 42, c("wood", 2))
    draw_lattice_window(cv, 46, 27, 82, 37, frame_ramp="red", lit=True)
    draw_feiyan_roof(
        cv, 30, 5, 98, 27,
        ramp="kawara", ridge_ramp="yellow", trim_ramp="kawara",
        flair=5, dark_i=1, mid_i=3, light_i=5, ornate_finial="dragon",
    )
    draw_dougong_frieze(cv, 36, 92, 26, bracket_ramp="red", beam_ramp="teal")

    # Plaque "용문표국" above archway
    draw_plaque(cv, 64, 38, w_px=26, h_px=8, board_ramp="darkwood", frame_ramp="yellow", ink_ramp="yellow")

    # Grand stone-arched vermilion double gates (x=46..82, y=48..80)
    cv.outline_box(44, 48, 84, 80, c("pavement", 2), c("pavement", 0))
    # Arched stone lintel corners
    for dx in range(5):
        cv.hline(45, 50 - dx, 49 + dx, c("pavement", 4))
        cv.hline(78 + dx, 83, 49 + dx, c("pavement", 4))
    # Vermilion gate leaves with golden brass stud rows & center dark ajar seam
    cv.rect(47, 51, 81, 80, c("red", 2))
    cv.vline(63, 51, 80, c("darkwood", 0))
    cv.vline(64, 51, 80, c("darkwood", 0))
    for sy in (55, 60, 65, 70, 75):
        for sx in (50, 54, 58, 69, 73, 77):
            cv.px(sx, sy, c("yellow", 4))
    # Brass ring knockers
    cv.rect(59, 64, 62, 67, c("yellow", 5))
    cv.rect(66, 64, 69, 67, c("yellow", 5))

    # Fortified watch windows on left & right white plaster wings
    for wx0 in (20, 96):
        cv.outline_box(wx0, 47, wx0 + 12, 57, c("darkwood", 1), c("kawara", 2))
        for bx in range(wx0 + 3, wx0 + 10, 3):
            cv.vline(bx, 48, 56, c("steel", 3))

    # Tall timber flagpole frame on left wing flying golden-crimson Biaoju escort flag (표기)
    cv.vline(15, 3, 82, c("wood", 1))
    cv.vline(16, 3, 82, c("cedar", 3))
    cv.rect(13, 18, 19, 21, c("wood", 2))  # Crow's-nest / flag bracket
    cv.px(16, 2, c("yellow", 5))
    # Fluttering triangular/scalloped escort banner
    for dy in range(15):
        w_row = max(3, 20 - dy)
        y = 4 + dy
        cv.hline(17, 17 + w_row, y, c("yellow", 4 if dy < 8 else 3))
        cv.px(17 + w_row, y, c("red", 3))
        cv.px(17 + w_row - 1, y, c("red", 2))
        if dy in (0, 14):
            cv.hline(17, 17 + w_row, y, c("red", 3))
    # Bold crimson crest inside escort banner
    cv.rect(20, 7, 26, 14, c("red", 2))
    cv.rect(21, 8, 25, 13, c("yellow", 5))
    cv.vline(23, 7, 14, c("red", 2))
    cv.hline(20, 26, 10, c("red", 2))

    # Stone foundation & central entry threshold
    draw_stone_plinth_and_stairs(cv, 8, 79, 120, 93, 46, 82, ramp="stone")

    # Pair of carved stone guardian lions (석사자) flanking the gate on stone pedestals!
    for lcx, face_dir in ((37, 1), (91, -1)):
        # Pedestal
        cv.outline_box(lcx - 5, 79, lcx + 5, 89, c("stone", 4), c("stone", 1), hi=c("stone", 6))
        # Lion body & curly mane head
        cv.ellipse_fill(lcx, 75, 4.0, 4.2, c("stone", 4))
        cv.ellipse_fill(lcx + face_dir, 71, 3.6, 3.2, c("stone", 5))
        cv.px(lcx + face_dir * 2, 70, c("stone", 6))
        cv.px(lcx + face_dir * 2, 71, c("stone", 1))  # eye
        cv.px(lcx - face_dir * 2, 73, c("stone", 2))  # mane curl
        cv.rect(lcx - 3, 77, lcx + 3, 79, c("stone", 5))
        # Red silk ribbon around neck
        cv.hline(lcx - 3, lcx + 3, 73, c("red", 3))

    return {
        "id": "mu-f18-bld-escort-biaoju",
        "name": "용문표국 본관",
        "type": "building",
        "w": 8,
        "h": 6,
        "tags": ["murim", "wuxia", "escort", "biaoju", "gatehouse", "fortress", "building"],
        "description": "높은 표기 깃대와 백회 성벽, 두 쌍의 석사자가 주칠 대문을 수호하는 강호 용문표국 본관",
        "canvas": cv,
    }


def build_bld_jianghu_pawnshop() -> dict:
    """11. mu-f18-bld-jianghu-pawnshop (w=6, h=5 -> 96x80px): Tall brick security pawnshop."""
    cv = Canvas(6, 5)  # 96 x 80

    # Stepped Huizhou/Jianghu horse-head fire-gables (마두장) on left & right flanks
    for side_x0, side_x1 in ((6, 13), (83, 90)):
        cv.rect(side_x0, 12, side_x1, 70, c("pavement", 3))
        cv.vline(side_x0, 12, 70, c("pavement", 1))
        cv.vline(side_x1 - 1, 12, 70, c("pavement", 1))
        # Stepped kawara cap tiers
        cv.rect(side_x0 - 1, 10, side_x1 + 1, 13, c("kawara", 2))
        cv.hline(side_x0 - 1, side_x1 + 1, 10, c("kawara", 5))
        cv.rect(side_x0 - 1, 22, side_x1 + 1, 25, c("kawara", 2))
        cv.hline(side_x0 - 1, side_x1 + 1, 22, c("kawara", 5))

    # Tall fortified grey brick facade
    cv.brick_course(13, 28, 83, 69, ramp="pavement", base_i=3, mortar_i=1, hi_i=4, row_h=4, brick_w=8)

    # Heavy dark kawara pitched roof set between the fire-gable parapet walls
    draw_feiyan_roof(
        cv, 11, 5, 85, 30,
        ramp="kawara", ridge_ramp="ibushi", trim_ramp="kawara",
        flair=2, dark_i=1, mid_i=3, light_i=5, ornate_finial="chiwen",
    )

    # Prominent carved wooden sign plaque ("당포관" / 當) + hanging golden pawnshop emblem
    draw_plaque(cv, 48, 31, w_px=24, h_px=9, board_ramp="wood", frame_ramp="yellow", ink_ramp="yellow")
    # Hanging vertical carved wooden pawnshop sign on right
    cv.vline(86, 30, 35, c("steel", 2))
    cv.outline_box(82, 35, 91, 54, c("cedar", 3), c("wood", 1), hi=c("cedar", 5))
    cv.vline(86, 38, 51, c("darkwood", 0))
    cv.hline(84, 89, 41, c("darkwood", 0))
    cv.hline(84, 89, 47, c("darkwood", 0))

    # Barred high security counter windows on left & right of entrance
    for wx0 in (18, 64):
        cv.outline_box(wx0, 42, wx0 + 14, 55, c("darkwood", 0), c("pavement", 1))
        # Stone lintel & sill
        cv.hline(wx0 - 1, wx0 + 15, 41, c("pavement", 5))
        cv.hline(wx0 - 1, wx0 + 15, 55, c("pavement", 5))
        # Heavy iron security bars
        for bx in range(wx0 + 2, wx0 + 13, 3):
            cv.vline(bx, 43, 54, c("steel", 4))
            cv.px(bx + 1, 48, c("steel", 1))
        cv.hline(wx0 + 1, wx0 + 13, 48, c("steel", 3))

    # Heavy iron-bound wooden south portal with interior wooden privacy screen (조벽/차폐막)
    cv.outline_box(37, 43, 59, 69, c("wood", 1), c("pavement", 0))
    cv.rect(40, 46, 56, 69, c("darkwood", 1))
    # Carved wooden screen visible just inside doorway
    cv.outline_box(42, 49, 54, 67, c("wood", 3), c("wood", 1), hi=c("cedar", 4))
    cv.rect(45, 52, 51, 58, c("yellow", 3))

    # Stone foundation & south steps
    draw_stone_plinth_and_stairs(cv, 6, 68, 90, 78, 38, 58, ramp="pavement")

    return {
        "id": "mu-f18-bld-jianghu-pawnshop",
        "name": "강호 전당포 당포관",
        "type": "building",
        "w": 6,
        "h": 5,
        "tags": ["murim", "wuxia", "pawnshop", "commerce", "brick", "security", "building"],
        "description": "높은 마두장 방화벽과 쇠창살 고창, 조각 현판을 갖춘 철통 보안의 강호 전당포 당포관",
        "canvas": cv,
    }


def build_bld_herbalist_hall() -> dict:
    """12. mu-f18-bld-herbalist-hall (w=7, h=5 -> 112x80px): Apothecary hall with herb-drying trays."""
    cv = Canvas(7, 5)  # 112 x 80

    # Timber & warm cream plaster apothecary facade
    cv.rect(12, 31, 100, 66, c("cream", 5))
    cv.rect(12, 56, 100, 66, c("cedar", 2))

    # Kawara roof with emerald green-glazed (midori) ridge, hip & eave trim!
    draw_feiyan_roof(
        cv, 6, 4, 106, 33,
        ramp="kawara", ridge_ramp="midori", trim_ramp="midori",
        flair=5, dark_i=1, mid_i=3, light_i=5, ornate_finial="chiwen",
    )
    draw_dougong_frieze(cv, 12, 100, 33, bracket_ramp="cedar", beam_ramp="midori")

    # Green-and-gold apothecary plaque ("백초당")
    draw_plaque(cv, 56, 34, w_px=22, h_px=8, board_ramp="midori", frame_ramp="yellow", ink_ramp="cream")

    # Wide open south shopfront revealing wooden 백자궤 medicine drawer cabinet & dispensing counter!
    cv.outline_box(34, 43, 78, 66, c("darkwood", 2), c("wood", 1))
    # Multi-drawer wooden herb cabinet along back wall (x=37..75, y=45..58)
    cv.rect(37, 45, 75, 59, c("wood", 3))
    for dy in range(46, 58, 3):
        for dx in range(38, 74, 4):
            cv.rect(dx, dy, dx + 3, dy + 2, c("cedar", 3))
            cv.px(dx + 1, dy + 1, c("yellow", 4))
    # Wooden apothecary counter in lower half of shopfront (leaving center passable aisle x=50..62)
    cv.outline_box(36, 58, 50, 66, c("cedar", 3), c("wood", 1), hi=c("cedar", 5))
    cv.outline_box(62, 58, 76, 66, c("cedar", 3), c("wood", 1), hi=c("cedar", 5))
    # Blue-and-white porcelain medicine jars on counter
    for jx in (40, 45, 67):
        cv.rect(jx, 55, jx + 3, 58, c("coolwhite", 5))
        cv.hline(jx, jx + 3, 56, c("blue", 3))

    # Flanking round-lattice cedar windows + hanging dried herb bundles under eaves
    draw_lattice_window(cv, 16, 44, 30, 56, frame_ramp="cedar", lit=True)
    draw_lattice_window(cv, 82, 44, 96, 56, frame_ramp="cedar", lit=True)
    for hx in (20, 26, 85, 91):
        cv.vline(hx, 36, 42, c("straw", 3))
        cv.rect(hx - 1, 39, hx + 2, 43, c("moss", 3 if hx % 2 == 0 else 4))

    # Cedar porch columns
    for px_col in (14, 33, 79, 98):
        draw_pillar(cv, px_col, 36, 66, ramp="cedar", base_ramp="stone")

    # Stone foundation & central step
    draw_stone_plinth_and_stairs(cv, 10, 65, 102, 76, 46, 66, ramp="stone")

    # Woven bamboo herb-drying trays (약초 채반) on wooden racks out front under porch!
    trays = [
        (22, 66, "foliage", 4),   # green medicinal leaves
        (34, 68, "red", 3),       # red goji / jujube berries
        (78, 68, "yellow", 4),    # golden chrysanthemum flowers
        (90, 66, "moss", 4),      # dried mugwort / ginseng slices
    ]
    for tx, ty, hramp, hi_idx in trays:
        # Trestle legs
        cv.vline(tx - 5, ty + 3, ty + 9, c("wood", 2))
        cv.vline(tx + 5, ty + 3, ty + 9, c("wood", 2))
        # Round woven bamboo tray rim & bed
        cv.ellipse_fill(tx, ty + 2, 6.2, 3.8, c("straw", 2))
        cv.ellipse_fill(tx, ty + 2, 5.2, 2.8, c("straw", 4))
        # Colorful drying herbs clustered inside tray
        cv.ellipse_fill(tx - 1, ty + 2, 3.5, 1.8, c(hramp, hi_idx))
        cv.px(tx + 2, ty + 1, c(hramp, min(len(c_len_helper(hramp)) - 1, hi_idx + 1)))
        cv.px(tx - 2, ty + 2, c(hramp, max(1, hi_idx - 1)))

    return {
        "id": "mu-f18-bld-herbalist-hall",
        "name": "약왕곡 약방 백초당",
        "type": "building",
        "w": 7,
        "h": 5,
        "tags": ["murim", "wuxia", "herbalist", "apothecary", "medicine", "shop", "building"],
        "description": "청록 유리기와 처마 아래 약초 건조 채반이 널리고 실내 백자궤 약장이 들여다보이는 약왕곡 백초당",
        "canvas": cv,
    }


def build_bld_silk_brocade_shop() -> dict:
    """13. mu-f18-bld-silk-brocade-shop (w=6, h=5 -> 96x80px): 2-story Jiangnan silk brocade shop."""
    cv = Canvas(6, 5)  # 96 x 80

    # Two-story lacquered cedar & vermilion shop body
    cv.rect(10, 24, 86, 68, c("red", 1))
    cv.rect(13, 26, 83, 67, c("cream", 5))

    # Graceful Jiangnan upturned kawara roof
    draw_feiyan_roof(
        cv, 6, 3, 90, 25,
        ramp="kawara", ridge_ramp="kawara", trim_ramp="red",
        flair=5, dark_i=1, mid_i=3, light_i=5, ornate_finial="chiwen",
    )

    # Ornate 2nd-story carved lattice gallery & projecting red/cedar balcony (y=26..45)
    draw_lattice_window(cv, 16, 27, 36, 40, frame_ramp="red", lit=True)
    draw_lattice_window(cv, 60, 27, 80, 40, frame_ramp="red", lit=True)
    draw_plaque(cv, 48, 28, w_px=20, h_px=8, board_ramp="red", frame_ramp="yellow", ink_ramp="yellow")

    # Projecting 2nd-floor carved wooden balustrade (미인고 난간) + draped silk swags
    cv.rect(8, 40, 88, 46, c("red", 2))
    cv.hline(8, 88, 40, c("cedar", 5))
    cv.hline(8, 88, 45, c("wood", 1))
    for bx in range(10, 86, 4):
        cv.vline(bx, 41, 45, c("yellow", 3) if bx % 8 == 0 else c("red", 4))
    # Silk brocade swags draped from balcony rail
    for sx, sramp in ((20, "pink"), (48, "yellow"), (74, "teal")):
        cv.ellipse_fill(sx, 46, 5.0, 2.2, c(sramp, 4))
        cv.hline(sx - 4, sx + 5, 45, c(sramp, 5))

    # Hanging silk palace lanterns under balcony
    draw_red_lantern(cv, 13, 46, scale=1)
    draw_red_lantern(cv, 83, 46, scale=1)

    # Ground-floor central south doorway (x=37..59, y=47..68)
    cv.outline_box(36, 47, 60, 68, c("darkwood", 1), c("red", 2))
    # Glimpse of rich silk bolts stacked inside shop
    cv.rect(40, 49, 56, 67, c("darkwood", 2))
    cv.hline(42, 54, 53, c("pink", 4))
    cv.hline(42, 54, 56, c("teal", 4))
    cv.hline(42, 54, 59, c("yellow", 4))
    for px_col in (12, 35, 60, 83):
        draw_pillar(cv, px_col, 46, 68, ramp="red", base_ramp="stone")

    # Stone plinth & central steps
    draw_stone_plinth_and_stairs(cv, 8, 67, 88, 77, 38, 58, ramp="stone")

    # Colorful silk brocade bolts (pink, teal, yellow) displayed upright & draped on wooden racks by entrance!
    for rx0, ramps in ((16, ("pink", "teal", "yellow")), (63, ("yellow", "pink", "teal"))):
        # Wooden A-frame display rack
        cv.outline_box(rx0, 53, rx0 + 17, 72, c("wood", 2), c("wood", 0), hi=c("cedar", 4))
        for idx, sr in enumerate(ramps):
            bx = rx0 + 2 + idx * 5
            # Upright rolled silk bolt with gold brocade pattern dots & white core top
            cv.rect(bx, 51, bx + 4, 70, c(sr, 3))
            cv.vline(bx + 1, 51, 70, c(sr, 4))
            cv.hline(bx, bx + 4, 51, c("white", 6))
            cv.px(bx + 2, 56, c("yellow", 5))
            cv.px(bx + 1, 62, c("yellow", 5))
            cv.px(bx + 2, 67, c(sr, 5))

    return {
        "id": "mu-f18-bld-silk-brocade-shop",
        "name": "강남 비단방 금수각",
        "type": "building",
        "w": 6,
        "h": 5,
        "tags": ["murim", "wuxia", "silk", "brocade", "shop", "jiangnan", "building"],
        "description": "화려한 2층 조각 난간과 입구 양옆 오색 비단 두루마리 진열대가 돋보이는 강남 비단방 금수각",
        "canvas": cv,
    }


def build_bld_cangjingge_library() -> dict:
    """14. mu-f18-bld-cangjingge-library (w=7, h=7 -> 112x112px): 3-tier martial scripture pagoda."""
    cv = Canvas(7, 7)  # 112 x 112

    # --- Tier 1 (Ground floor, widest: x=14..98, y=64..97) ---
    cv.rect(18, 74, 94, 97, c("red", 1))
    cv.rect(21, 75, 91, 96, c("cream", 4))
    draw_lattice_window(cv, 25, 78, 41, 90, frame_ramp="red", lit=True)
    draw_lattice_window(cv, 71, 78, 87, 90, frame_ramp="red", lit=True)
    # Sacred central south double doors (x=45..67, y=77..97)
    cv.outline_box(45, 76, 67, 97, c("red", 2), c("wood", 0))
    cv.vline(55, 77, 97, c("darkwood", 0))
    cv.vline(56, 77, 97, c("darkwood", 0))
    for sy in (80, 84, 88, 92):
        for sx in (48, 52, 59, 63):
            cv.px(sx, sy, c("yellow", 4))
    for px_col in (20, 43, 68, 91):
        draw_pillar(cv, px_col, 74, 97, ramp="red", base_ramp="stone")

    # Tier 1 sweeping kawara eave skirt
    draw_feiyan_roof(
        cv, 8, 57, 104, 75,
        ramp="kawara", ridge_ramp="kawara", trim_ramp="red",
        flair=5, dark_i=1, mid_i=3, light_i=5, ornate_finial="chiwen",
    )
    # Bronze corner wind-bells under Tier 1 eaves
    cv.vline(10, 74, 77, c("yellow", 4))
    cv.vline(101, 74, 77, c("yellow", 4))

    # --- Tier 2 (Middle floor: x=24..88, y=38..59) ---
    cv.rect(26, 46, 86, 59, c("red", 2))
    draw_lattice_window(cv, 30, 48, 45, 56, frame_ramp="wood", lit=True)
    draw_lattice_window(cv, 67, 48, 82, 56, frame_ramp="wood", lit=True)
    draw_plaque(cv, 56, 47, w_px=20, h_px=8, board_ramp="darkwood", frame_ramp="yellow", ink_ramp="yellow")
    # Wrap-around wooden balcony balustrade (평좌 난간)
    cv.rect(22, 56, 90, 59, c("wood", 3))
    cv.hline(22, 90, 56, c("cedar", 5))
    for bx in range(24, 89, 4):
        cv.px(bx, 57, c("red", 3))

    draw_feiyan_roof(
        cv, 16, 31, 96, 47,
        ramp="kawara", ridge_ramp="kawara", trim_ramp="red",
        flair=5, dark_i=1, mid_i=3, light_i=5, ornate_finial="chiwen",
    )
    cv.vline(18, 46, 49, c("yellow", 4))
    cv.vline(93, 46, 49, c("yellow", 4))

    # --- Tier 3 (Top octagonal/square crown floor: x=32..80, y=13..33) ---
    cv.rect(34, 24, 78, 33, c("red", 2))
    draw_lattice_window(cv, 39, 25, 73, 31, frame_ramp="red", lit=True)
    cv.rect(31, 31, 81, 33, c("wood", 3))
    cv.hline(31, 81, 31, c("cedar", 5))

    # Pyramidal/octagonal top pagoda roof
    for dy in range(14):
        y = 11 + dy
        t = dy / 13.0
        hw = int(round(4 + (t ** 0.82) * 25)) + (dy - 10 if dy >= 10 else 0)
        lx, rx = 56 - hw, 56 + hw
        for x in range(lx, rx):
            edge_d = min(x - lx, rx - 1 - x)
            if edge_d == 0:
                cv.px(x, y - (1 if dy >= 12 else 0), c("kawara", 0))
            elif edge_d == 1 or abs(x - 56) == int(hw * 0.45):
                # Octagonal hip ribs
                cv.px(x, y, c("kawara", 5))
            elif dy % 3 == 2:
                cv.px(x, y, c("kawara", 1))
            else:
                cv.px(x, y, c("kawara", 4 if dy < 7 else 3))
    cv.vline(28, 24, 27, c("yellow", 4))
    cv.vline(83, 24, 27, c("yellow", 4))

    # Tall bronze bell spire finial (상륜부 + 보주) at apex (y=1..12)
    cv.vline(55, 2, 12, c("yellow", 3))
    cv.vline(56, 1, 12, c("yellow", 5))
    cv.hline(53, 59, 10, c("yellow", 3))
    cv.hline(54, 58, 7, c("yellow", 4))
    cv.rect(54, 3, 58, 6, c("yellow", 4))
    cv.px(55, 4, c("yellow", 5))

    # Grand ashlar stone foundation & central stair
    draw_stone_plinth_and_stairs(cv, 12, 96, 100, 109, 44, 68, ramp="stone", imperial_ramp_carving=True)

    return {
        "id": "mu-f18-bld-cangjingge-library",
        "name": "장경각 무공 비급루",
        "type": "building",
        "w": 7,
        "h": 7,
        "tags": ["murim", "wuxia", "pagoda", "library", "cangjingge", "tower", "building"],
        "description": "청동 상륜 종과 삼층 비처마 풍경, 붉은 평좌 난간을 갖춘 문파 최고 비급 보관소 장경각",
        "canvas": cv,
    }


def build_bld_hermit_bamboo_hut() -> dict:
    """15. mu-f18-bld-hermit-bamboo-hut (w=5, h=5 -> 80x80px): Hermit's woven bamboo & thatch hut."""
    cv = Canvas(5, 5)  # 80 x 80

    # Woven bamboo mat walls (x=12..68, y=34..60)
    for y in range(34, 61):
        for x in range(12, 68):
            weave = ((x // 2) + (y // 2)) % 2
            cv.px(x, y, c("straw", 4 if weave == 0 else 3))
    cv.hline(12, 68, 34, c("straw", 1))

    # Thick layered thatch & split-bamboo roof (y=5..36)
    for dy in range(29):
        y = 7 + dy
        t = dy / 28.0
        inset = int(round((1.0 - (t ** 0.85)) * 12))
        lx, rx = 6 + inset, 74 - inset
        tier = dy // 6
        tier_ry = dy % 6
        for x in range(lx, rx):
            if x == lx or x == rx - 1:
                cv.px(x, y, c("straw", 0))
            elif tier_ry == 5:
                # Layered thatch bundle shadow edge
                cv.px(x, y, c("straw", 1 if (x % 3 != 0) else 2))
            elif (x + tier * 3) % 5 == 0:
                cv.px(x, y, c("straw", 2))
            elif tier <= 1 and tier_ry <= 2:
                cv.px(x, y, c("straw", 5))
            else:
                cv.px(x, y, c("straw", 4 if (x % 2 == 0) else 3))

    # Green bamboo culm ridge pole lashed at top + lush moss patches on thatch
    cv.rect(17, 5, 63, 8, c("moss", 3))
    cv.hline(17, 63, 5, c("moss", 5))
    for bx in range(21, 61, 8):
        cv.vline(bx, 5, 8, c("straw", 1))  # hemp lashings & bamboo nodes
    for mx, my in ((22, 16), (52, 21), (48, 13)):
        cv.ellipse_fill(mx, my, 4.5, 2.2, c("moss", 3))
        cv.rect(mx - 2, my - 1, mx + 2, my + 1, c("moss", 4))

    # Serene circular bamboo-lattice moon window on left wall (cx=25, cy=46, r=6)
    cv.ellipse_fill(25, 46, 6.5, 6.5, c("moss", 1))
    cv.ellipse_fill(25, 46, 5.2, 5.2, c("cream", 5))
    # Bamboo lattice cross inside round window
    cv.vline(25, 41, 52, c("moss", 2))
    cv.hline(20, 31, 46, c("moss", 2))
    cv.vline(23, 42, 51, c("moss", 3))
    cv.vline(27, 42, 51, c("moss", 3))

    # South doorway (x=40..56, y=39..60) with half-rolled bamboo blind (주렴)
    cv.outline_box(40, 39, 56, 60, c("darkwood", 1), c("moss", 1))
    # Rolled bamboo blind at top of doorway
    for by in range(40, 46):
        cv.hline(41, 55, by, c("straw", 5 if by % 2 == 0 else 2))
    cv.px(44, 46, c("red", 3))
    cv.px(51, 46, c("red", 3))

    # Segmented green bamboo structural posts
    for px_col in (13, 37, 58, 66):
        cv.vline(px_col - 1, 35, 61, c("moss", 1))
        cv.vline(px_col, 35, 61, c("moss", 4))
        cv.vline(px_col + 1, 35, 61, c("moss", 2))
        for ny in range(39, 60, 6):
            cv.hline(px_col - 1, px_col + 2, ny, c("straw", 5))

    # Raised split-bamboo veranda deck (죽마루, y=60..73) on stone stilts + stepping stone
    cv.outline_box(8, 60, 72, 72, c("moss", 3), c("moss", 1))
    for vx in range(10, 70, 3):
        cv.vline(vx, 61, 70, c("moss", 4))
        cv.vline(vx + 1, 61, 70, c("straw", 4))
    # Low bamboo railing on left half of veranda (leaving south entry open at x=38..58)
    cv.hline(8, 38, 57, c("moss", 4))
    cv.hline(8, 38, 58, c("moss", 2))
    for rx in (10, 19, 28, 37):
        cv.vline(rx, 57, 61, c("moss", 2))
    # Tiny celadon tea set on left veranda!
    cv.rect(18, 63, 22, 66, c("teal", 4))
    cv.px(16, 65, c("teal", 5))
    cv.px(24, 65, c("teal", 5))

    # Bamboo stilts & stepping stones at south doorway
    for sx in (12, 28, 60, 68):
        cv.rect(sx - 2, 72, sx + 2, 76, c("stone", 3))
    cv.outline_box(41, 71, 55, 76, c("stone", 4), c("stone", 1), hi=c("stone", 6))
    cv.outline_box(43, 75, 53, 79, c("stone", 4), c("stone", 2), hi=c("stone", 5))
    cv.drop_shadow(9, 75, 73, 78, c("asphalt", 0))

    return {
        "id": "mu-f18-bld-hermit-bamboo-hut",
        "name": "은거 기인 죽림 초당",
        "type": "building",
        "w": 5,
        "h": 5,
        "tags": ["murim", "wuxia", "hermit", "bamboo", "hut", "thatch", "building"],
        "description": "원형 죽창과 대나무 평상 마루, 이끼 낀 띠풀 지붕이 고즈넉한 은거 기인의 죽림 초당",
        "canvas": cv,
    }


def build_bld_ancient_sword_tomb() -> dict:
    """16. mu-f18-bld-ancient-sword-tomb (w=7, h=5 -> 112x80px): Mossy cliff arch & giant swords."""
    cv = Canvas(7, 5)  # 112 x 80

    # Layered craggy 3/4 cliff rock mass (top rocky terrace visible at y=4..28, vertical sheer cliff y=28..73)
    rock_blobs = [
        (56, 38, 50, 34, 1),
        (32, 34, 28, 28, 2),
        (80, 35, 28, 28, 2),
        (56, 20, 42, 15, 4),
        (28, 22, 22, 13, 4),
        (84, 23, 22, 13, 3),
        (52, 14, 30, 9, 5),
    ]
    for rcx, rcy, rrx, rry, ci in rock_blobs:
        cv.ellipse_fill(rcx, rcy, rrx, rry, c("stone", ci))

    # Sculpt angular cliff strata & vertical rock fissures across cliff face
    for y in range(12, 72):
        for x in range(6, 106):
            if cv.get(x, y)[3] == 0:
                continue
            if y in (18, 27, 39, 52) and ((x + y) % 5 != 0):
                cv.px(x, y, c("stone", 1))
            elif y in (19, 28) and 14 < x < 98 and ((x * 3) % 4 != 0):
                cv.px(x, y, c("stone", 5))
            elif (x in (20, 33, 79, 92)) and 28 <= y <= 68 and ((y + x) % 3 != 0):
                cv.px(x, y, c("stone", 1))

    # Lush hanging moss & ancient creeping vines on upper cliff crown (3/4 top surface)
    for mcx, mcy, mrx, mry in ((26, 15, 13, 6), (56, 11, 18, 6), (84, 16, 13, 6), (40, 24, 9, 4), (74, 25, 9, 4)):
        cv.foliage_mound(mcx, mcy, mrx, mry, ramp="moss", seed=mcx)
    # Hanging moss tendrils over cliff brow
    for vx in (28, 35, 76, 83):
        cv.vline(vx, 24, 35 + (vx % 5), c("moss", 2))
        cv.vline(vx + 1, 24, 32 + (vx % 4), c("moss", 4))

    # Carved ancient stone seal post-and-lintel frame (석문 인방, x=34..78, y=28..74)
    # Massive monolithic lintel beam
    cv.outline_box(32, 28, 80, 40, c("stone", 4), c("stone", 0), hi=c("stone", 6), sh=c("stone", 2))
    # Archaic red/dark seal-script carvings ("劍塚") engraved into stone lintel
    for gx in (42, 53, 64):
        cv.rect(gx, 31, gx + 6, 37, c("stone", 2))
        cv.vline(gx + 2, 31, 37, c("maple", 3))
        cv.hline(gx + 1, gx + 5, 33, c("maple", 3))
        cv.px(gx + 4, 35, c("maple", 4))
    # Massive carved stone side jamb pillars
    cv.outline_box(34, 40, 42, 74, c("stone", 3), c("stone", 0), hi=c("stone", 5))
    cv.outline_box(70, 40, 78, 74, c("stone", 3), c("stone", 0), hi=c("stone", 5))

    # Deep pitch-dark cavern mouth at south center (x=42..70, y=40..74)
    cv.rect(42, 40, 70, 74, c("kuro", 0))
    cv.ellipse_fill(56, 56, 11, 14, c("ink", 0))
    # Stone threshold steps emerging out of cave mouth
    cv.rect(40, 72, 72, 77, c("flagstone", 3))
    cv.hline(40, 72, 72, c("flagstone", 4))
    cv.hline(42, 70, 75, c("flagstone", 2))

    # Plunged giant rusted & ancient swords flanking cave mouth in rocky cairns!
    # Sword spec: (tip_x, hilt_y, blade_h, lean, width, rust_heavy)
    swords = [
        (16, 38, 28, -1, 3, True),   # Colossal greatsword on far left
        (27, 46, 22, 0,  2, False),  # Iron jian sword on left-inner
        (86, 44, 24, 0,  2, True),   # Rusted broadsword on right-inner
        (96, 36, 30, 1,  3, False),  # Giant heavy cleaver-sword on far right
    ]
    for sx, hy, bh, lean, bw, rusty in swords:
        # Hilt pommel & tattered crimson/straw tassel
        cv.rect(sx - 1, hy - 6, sx + 2, hy - 1, c("wood", 2))
        cv.hline(sx - 2, sx + 3, hy - 7, c("yellow", 2))
        cv.px(sx + (2 if lean >= 0 else -2), hy - 6, c("red", 2))
        cv.px(sx + (3 if lean >= 0 else -3), hy - 5, c("red", 3))
        # Wide crossguard (코등이)
        cv.rect(sx - bw - 2, hy - 1, sx + bw + 3, hy + 2, c("rooftile", 2) if rusty else c("steel", 2))
        cv.hline(sx - bw - 1, sx + bw + 2, hy - 1, c("cha", 4) if rusty else c("steel", 4))
        # Plunged giant blade buried into rock mound
        for dy in range(bh):
            bx = sx + (dy * lean) // 8
            y = hy + 2 + dy
            cv.rect(bx - bw, y, bx + bw + 1, y + 1, c("steel", 2))
            cv.px(bx - bw + 1, y, c("steel", 4))  # central fuller highlight
            cv.px(bx + bw, y, c("steel", 0))
            if rusty and (dy % 3 != 0):
                cv.px(bx, y, c("rooftile", 3 if dy % 2 == 0 else 2))
        # Cracked rock mound around buried blade point
        by_end = hy + 2 + bh
        bx_end = sx + (bh * lean) // 8
        cv.ellipse_fill(bx_end, by_end, bw + 3, 2.5, c("stone", 2))
        cv.hline(bx_end - bw - 2, bx_end + bw + 2, by_end - 1, c("stone", 4))

    cv.drop_shadow(8, 73, 105, 77, c("asphalt", 0))

    return {
        "id": "mu-f18-bld-ancient-sword-tomb",
        "name": "고대 검총 석굴 입구",
        "type": "building",
        "w": 7,
        "h": 5,
        "tags": ["murim", "wuxia", "sword-tomb", "cave", "cliff", "dungeon", "building"],
        "description": "이끼 덮인 기암절벽 아래 고대 전서 인방이 새겨지고 녹슨 대검들이 꽂혀 있는 고대 검총 석굴 입구",
        "canvas": cv,
    }


# ==============================================================================
# PART C — 6 Courtyard Walls, Corridors & Pavilions (`type="structure"`)
# ==============================================================================


def build_str_glazed_wall_h() -> dict:
    """17. mu-f18-str-glazed-wall-h (w=4, h=3 -> 64x48px): Horizontal green-glazed white wall."""
    cv = Canvas(4, 3)  # 64 x 48 (horizontally tileable 0..64)

    # 3/4 green-glazed pitched coping roof (y=6..21: north slope + ridge + sunlit south barrel tiles)
    cv.hline(0, 64, 6, c("midori", 1))
    cv.rect(0, 7, 64, 10, c("midori", 3))
    # Glazed ridge beam
    cv.hline(0, 64, 10, c("teal", 5))
    cv.hline(0, 64, 11, c("teal", 3))
    # Corrugated green-glazed south slope (y=12..20)
    for y in range(12, 20):
        for x in range(64):
            phase = x % 4
            if y == 19:
                cv.px(x, y, c("teal", 4) if phase in (0, 1) else c("midori", 1))
            elif phase == 0:
                cv.px(x, y, c("teal", 4 if y < 16 else 3))
            elif phase == 1:
                cv.px(x, y, c("midori", 5 if y < 15 else 4))
            elif phase == 3:
                cv.px(x, y, c("midori", 2))
            else:
                cv.px(x, y, c("teal", 2))
    # Eave shadow & decorative grey brick frieze band under coping
    cv.hline(0, 64, 20, c("midori", 0))
    for x in range(64):
        cv.px(x, 21, c("kawara", 4 if (x % 4 < 2) else 2))

    # Whitewashed plaster wall body (y=22..40) with subtle warm cream plaster variations & carved floral tile medallion
    cv.rect(0, 22, 64, 40, c("white", 5))
    cv.hline(0, 64, 22, c("white", 6))
    cv.hline(0, 64, 39, c("white", 3))
    for px, py in ((8, 28), (24, 34), (44, 27), (56, 35)):
        cv.rect(px, py, px + 5, py + 2, c("cream", 5))
    # Subtle grey brick diamond lattice vent (화창) in middle of wall segment
    for mcx in (16, 48):
        cv.outline_box(mcx - 4, 27, mcx + 5, 35, c("kawara", 2), c("kawara", 4))
        cv.vline(mcx, 28, 34, c("kawara", 5))
        cv.hline(mcx - 3, mcx + 4, 31, c("kawara", 5))

    # Carved bluestone dado base (y=40..46) + 2px contact shadow
    cv.brick_course(0, 40, 64, 46, ramp="kawara", base_i=3, mortar_i=1, hi_i=5, row_h=3, brick_w=8)
    cv.rect(0, 46, 64, 48, c("asphalt", 0))

    return {
        "id": "mu-f18-str-glazed-wall-h",
        "name": "유리기와 백벽 담장 가로",
        "type": "structure",
        "w": 4,
        "h": 3,
        "tags": ["murim", "wuxia", "wall", "courtyard", "glazed", "horizontal", "structure"],
        "description": "비취색 유리기와 지붕과 투각 화창, 청석 기단을 갖춘 중원 백벽 담장 가로 구간",
        "canvas": cv,
    }


def build_str_glazed_wall_v() -> dict:
    """18. mu-f18-str-glazed-wall-v (w=2, h=4 -> 32x64px): Vertical green-glazed courtyard wall."""
    cv = Canvas(2, 4)  # 32 x 64

    # Pitched green-glazed roof running vertically (x=6..26, y=0..49) in 3/4 view
    for y in range(0, 50):
        row_mod = y % 4
        for x in range(6, 26):
            if x == 6 or x == 25:
                cv.px(x, y, c("midori", 0))
            elif x in (15, 16):
                # Central north-south ridge spine
                cv.px(x, y, c("teal", 5) if x == 15 else c("teal", 3))
            elif x < 15:
                # Sunlit west/left roof slope
                if row_mod == 3:
                    cv.px(x, y, c("midori", 3))
                elif x in (7, 8):
                    cv.px(x, y, c("teal", 4))
                else:
                    cv.px(x, y, c("midori", 5 if row_mod == 0 else 4))
            else:
                # Shaded east/right roof slope
                if row_mod == 3:
                    cv.px(x, y, c("midori", 1))
                elif x == 24:
                    cv.px(x, y, c("teal", 3))
                else:
                    cv.px(x, y, c("teal", 2 if row_mod == 0 else 1))

    # Visible south gable end face (y=49..62) showing white plaster wall + stone base!
    cv.hline(6, 26, 49, c("midori", 0))
    cv.outline_box(8, 50, 24, 59, c("white", 5), c("white", 2), hi=c("white", 6))
    cv.rect(10, 53, 22, 56, c("cream", 5))
    # Stone plinth base at south end
    cv.outline_box(7, 58, 25, 62, c("kawara", 3), c("kawara", 1), hi=c("kawara", 5))
    # Right-side & south ground contact shadow
    cv.drop_shadow(26, 2, 28, 62, c("asphalt", 0))
    cv.drop_shadow(8, 62, 28, 64, c("asphalt", 0))

    return {
        "id": "mu-f18-str-glazed-wall-v",
        "name": "유리기와 백벽 담장 세로",
        "type": "structure",
        "w": 2,
        "h": 4,
        "tags": ["murim", "wuxia", "wall", "courtyard", "glazed", "vertical", "structure"],
        "description": "남북으로 이어지는 청록 유리기와 지붕과 남단 백벽 박공면이 보이는 세로 담장 구간",
        "canvas": cv,
    }


def build_str_moon_gate_arch() -> dict:
    """19. mu-f18-str-moon-gate-arch (w=5, h=4 -> 80x64px): White wall with circular moon gate."""
    cv = Canvas(5, 4)  # 80 x 64

    # Flanking lower white courtyard walls (x=0..80, y=18..61) + elevated central roofed wall (x=16..64, y=10..61)
    cv.rect(0, 20, 80, 56, c("white", 5))
    cv.rect(16, 14, 64, 56, c("white", 5))
    cv.hline(0, 80, 55, c("white", 3))
    # Subtle warm cream plaster patches on flanking walls
    cv.rect(4, 30, 12, 34, c("cream", 5))
    cv.rect(68, 32, 76, 36, c("cream", 5))

    # Stone foundation dado on left & right piers
    cv.brick_course(0, 55, 24, 62, ramp="kawara", base_i=3, mortar_i=1, hi_i=5, row_h=3, brick_w=8)
    cv.brick_course(56, 55, 80, 62, ramp="kawara", base_i=3, mortar_i=1, hi_i=5, row_h=3, brick_w=8)
    cv.drop_shadow(0, 62, 24, 64, c("asphalt", 0))
    cv.drop_shadow(56, 62, 80, 64, c("asphalt", 0))

    # Flanking kawara coping roofs (y=11..21) + elevated central feiyan gate roof (y=3..16)
    for rx0, rx1 in ((0, 20), (60, 80)):
        cv.rect(rx0, 12, rx1, 20, c("kawara", 3))
        cv.hline(rx0, rx1, 11, c("kawara", 5))
        for x in range(rx0, rx1, 3):
            cv.vline(x, 13, 19, c("kawara", 4))
        cv.hline(rx0, rx1, 20, c("kawara", 0))

    draw_feiyan_roof(
        cv, 14, 2, 66, 17,
        ramp="kawara", ridge_ramp="kawara", trim_ramp="kawara",
        flair=4, dark_i=1, mid_i=3, light_i=5, ornate_finial="chiwen",
    )
    # Small poetic stone plaque ("월문") above circular arch
    draw_plaque(cv, 40, 17, w_px=16, h_px=6, board_ramp="stone", frame_ramp="kawara", ink_ramp="kawara")

    # Circular grey-brick trimmed Moon Gate (원형 월문, cx=40, cy=43):
    # Inner open radius = 15.5 -> spans x=24..56 (exact 32px = 2 center cols passable!) and opens cleanly through bottom!
    mcx, mcy = 40.0, 43.0
    r_outer = 19.5
    r_inner = 15.2
    for y in range(22, 64):
        for x in range(18, 63):
            dist = math.hypot(x - mcx, (y - mcy) * 1.02)
            if dist <= r_inner:
                # Carve clean open passable moon doorway!
                cv.px(x, y, TRANSPARENT)
            elif dist <= r_outer:
                # Radial grey kawara brick ring around moon opening
                ang = math.atan2(y - mcy, x - mcx)
                spoke = int((ang + math.pi) / (math.pi / 12.0))
                if abs(dist - r_inner) < 1.1 or abs(dist - r_outer) < 1.0:
                    cv.px(x, y, c("kawara", 1))
                elif spoke % 2 == 0:
                    cv.px(x, y, c("kawara", 4 if y < mcy else 3))
                else:
                    cv.px(x, y, c("kawara", 5 if y < mcy else 2))

    # Also ensure the bottom floor gap between piers (x=24..56, y=56..64) is passable transparent with thin recessed threshold bevels at pier edges
    for y in range(54, 64):
        for x in range(25, 55):
            if math.hypot(x - mcx, (y - mcy) * 1.02) <= r_outer:
                if x in (25, 54) and y >= 57:
                    cv.px(x, y, c("kawara", 2))
                else:
                    cv.px(x, y, TRANSPARENT)

    return {
        "id": "mu-f18-str-moon-gate-arch",
        "name": "원형 월문 정원 통로",
        "type": "structure",
        "w": 5,
        "h": 4,
        "block": [[0, 2], [4, 2], [0, 3], [4, 3]],
        "tags": ["murim", "wuxia", "moon-gate", "arch", "garden", "courtyard", "structure"],
        "description": "청기와 테두리의 둥근 월문 통로가 백벽 정원 담장 한가운데 뚫려 있는 강남·중원식 원형 월문",
        "canvas": cv,
    }


def build_str_marble_balustrade_h() -> dict:
    """20. mu-f18-str-marble-balustrade-h (w=4, h=2 -> 64x32px): Carved white marble lotus railing."""
    cv = Canvas(4, 2)  # 64 x 32

    # Continuous base curb beam (지복석, y=23..29)
    cv.outline_box(0, 23, 64, 29, c("coolwhite", 4), c("coolwhite", 1), hi=c("white", 6))
    # Top carved handrail (심방/난간대, y=10..14) showing 3/4 top surface + front edge
    cv.rect(0, 10, 64, 12, c("white", 6))
    cv.hline(0, 64, 9, c("coolwhite", 2))
    cv.hline(0, 64, 12, c("coolwhite", 4))
    cv.hline(0, 64, 13, c("coolwhite", 1))

    # Carved openwork cloud-scroll marble panels (운문 화판, y=14..23) between posts
    for px0, px1 in ((5, 19), (25, 39), (45, 59)):
        cv.outline_box(px0, 14, px1, 23, c("coolwhite", 3), c("coolwhite", 1))
        # Openwork slots on left/right of central carved cloud medallion
        cv.rect(px0 + 2, 16, px0 + 4, 21, TRANSPARENT)
        cv.rect(px1 - 4, 16, px1 - 2, 21, TRANSPARENT)
        mcx = (px0 + px1) // 2
        cv.outline_box(mcx - 3, 15, mcx + 3, 22, c("white", 5), c("coolwhite", 2))
        cv.px(mcx, 18, c("white", 6))

    # 4 Carved marble posts (망주석) with sculpted lotus-bud finials (연꽃 봉오리 주두) at x=2, 22, 42, 61
    for post_x in (2, 22, 42, 61):
        # Post shaft
        cv.outline_box(post_x - 2, 9, post_x + 3, 29, c("white", 5), c("coolwhite", 1))
        cv.vline(post_x - 1, 10, 28, c("white", 6))
        # Lotus petal collar & lotus bud finial (y=3..9)
        cv.hline(post_x - 3, post_x + 4, 8, c("coolwhite", 3))
        cv.hline(post_x - 2, post_x + 3, 7, c("white", 6))
        cv.ellipse_fill(post_x, 5, 2.2, 2.5, c("white", 5))
        cv.px(post_x, 3, c("white", 6))
        cv.px(post_x - 1, 4, c("white", 6))
        cv.px(post_x + 1, 6, c("coolwhite", 2))

    cv.drop_shadow(0, 29, 64, 31, c("asphalt", 0))

    return {
        "id": "mu-f18-str-marble-balustrade-h",
        "name": "백옥 조각 난간 가로",
        "type": "structure",
        "w": 4,
        "h": 2,
        "tags": ["murim", "wuxia", "marble", "balustrade", "railing", "lotus", "structure"],
        "description": "연꽃 봉오리 주두와 구름 무늬 화판을 정교하게 조각한 백옥 석조 난간 가로 구간",
        "canvas": cv,
    }


def build_str_covered_corridor_h() -> dict:
    """21. mu-f18-str-covered-corridor-h (w=5, h=4 -> 80x64px): Red-pillared covered garden walkway."""
    cv = Canvas(5, 4)  # 80 x 64

    # Raised stone & wood walkway deck at base (y=46..61)
    cv.brick_course(0, 55, 80, 62, ramp="stone", base_i=3, mortar_i=1, hi_i=5, row_h=3, brick_w=10)
    # Polished walkway floor visible between open columns (y=47..55)
    for y in range(47, 55):
        cv.hline(0, 80, y, c("floorwood", 3 if y % 3 != 0 else 2))

    # Rear (north) bench-railing visible in background depth (y=42..47)
    cv.hline(0, 80, 42, c("cedar", 4))
    cv.rect(0, 43, 80, 47, c("wood", 2))
    for rx in range(2, 80, 5):
        cv.px(rx, 45, c("darkwood", 0))

    # Rear vermilion columns (slightly darker for 3/4 depth)
    for px_col in (6, 30, 50, 74):
        cv.vline(px_col - 1, 26, 48, c("red", 0))
        cv.vline(px_col, 26, 48, c("red", 2))

    # Open-sided painted corridor beam & hanging openwork wooden valance (걸낙/화아자, y=24..31)
    draw_dougong_frieze(cv, 0, 80, 24, bracket_ramp="red", beam_ramp="teal")
    for x in range(0, 80):
        cv.px(x, 27, c("red", 3))
        if x % 8 in (0, 1, 6, 7) or (x in (5, 6, 7, 29, 30, 31, 49, 50, 51, 73, 74, 75)):
            cv.vline(x, 28, 31, c("red", 2))
            cv.px(x, 29, c("yellow", 3))

    # Foreground vermilion columns + bench-railings (미인고 난간) on left/right bays (leaving center bay open!)
    for bx0, bx1 in ((0, 30), (50, 80)):
        cv.hline(bx0, bx1, 49, c("cedar", 5))
        cv.hline(bx0, bx1, 50, c("wood", 3))
        for rx in range(bx0 + 2, bx1 - 1, 4):
            cv.vline(rx, 51, 55, c("wood", 4))
            cv.vline(rx + 1, 51, 55, c("wood", 1))
        cv.hline(bx0, bx1, 54, c("wood", 2))

    for px_col in (6, 30, 50, 74):
        draw_pillar(cv, px_col, 26, 56, ramp="red", base_ramp="stone")

    # Hanging palace lantern in center bay
    draw_red_lantern(cv, 40, 27, scale=1)

    # Central stepping stone on front corridor opening (x=32..48)
    cv.outline_box(33, 55, 47, 62, c("stone", 5), c("stone", 1), hi=c("stone", 6))

    # Continuous pitched kawara tile roof (y=4..25) showing both north & south slopes
    cv.hline(0, 80, 4, c("kawara", 1))
    cv.rect(0, 5, 80, 9, c("kawara", 3))
    cv.hline(0, 80, 9, c("kawara", 6))
    cv.hline(0, 80, 10, c("kawara", 4))
    for y in range(11, 23):
        ry = (y - 11) % 4
        for x in range(80):
            phase = x % 4
            if y == 22:
                cv.px(x, y, c("kawara", 5 if phase == 0 else 1))
            elif ry == 3:
                cv.px(x, y, c("kawara", 1))
            elif phase == 0:
                cv.px(x, y, c("kawara", 5 if y < 17 else 4))
            elif phase == 3:
                cv.px(x, y, c("kawara", 2))
            else:
                cv.px(x, y, c("kawara", 3))
    cv.hline(0, 80, 23, c("kawara", 0))
    cv.rect(0, 62, 80, 64, c("asphalt", 0))

    return {
        "id": "mu-f18-str-covered-corridor-h",
        "name": "붉은 기둥 회랑 가로",
        "type": "structure",
        "w": 5,
        "h": 4,
        "tags": ["murim", "wuxia", "corridor", "walkway", "covered", "courtyard", "structure"],
        "description": "청기와 지붕과 붉은 주칠 기둥, 목재 걸터앉기 난간이 이어지는 정원 회랑 가로 구간",
        "canvas": cv,
    }


def build_str_hex_plum_pavilion() -> dict:
    """22. mu-f18-str-hex-plum-pavilion (w=5, h=5 -> 80x80px): Open hexagonal plum garden gazebo."""
    cv = Canvas(5, 5)  # 80 x 80

    # Hexagonal stone garden terrace platform (y=52..75)
    for y in range(52, 74):
        if y < 60:
            inset = (60 - y) * 2
        elif y > 66:
            inset = (y - 66) * 2
        else:
            inset = 0
        lx, rx = 10 + inset, 70 - inset
        for x in range(lx, rx):
            if x == lx or x == rx - 1 or y == 73:
                cv.px(x, y, c("stone", 1))
            elif y >= 68:
                # Vertical front ashlar riser of hexagonal plinth
                cv.px(x, y, c("stone", 3 if (x % 6 == 0) else 4))
            elif y == 52 or y == 67:
                cv.px(x, y, c("stone", 6))
            else:
                # Hexagonal stone floor pattern inside gazebo
                ring = int(math.hypot(x - 40, (y - 60) * 1.5))
                cv.px(x, y, c("flagstone", 3 if ring % 4 == 0 else 4))

    # South stone steps leading up into gazebo (x=32..48, y=67..77)
    cv.outline_box(31, 67, 49, 77, c("stone", 5), c("stone", 1))
    for sy in (69, 72, 75):
        cv.hline(32, 48, sy, c("stone", 3))
        cv.hline(32, 48, sy - 1, c("stone", 6))

    # Rear hexagonal columns (back left x=24, back right x=56)
    for rpx in (25, 55):
        cv.vline(rpx - 1, 33, 55, c("red", 1))
        cv.vline(rpx, 33, 55, c("red", 2))

    # Central round stone table & 2 stone drum stools + blooming pink plum-blossom vase inside gazebo!
    cv.ellipse_fill(40, 59, 6.0, 3.2, c("stone", 2))
    cv.ellipse_fill(40, 57, 6.0, 3.0, c("stone", 5))
    cv.hline(36, 44, 56, c("stone", 6))
    # Tiny porcelain vase with pink plum blossoms (매화 가지) on stone table
    cv.rect(39, 53, 42, 57, c("white", 6))
    cv.px(38, 51, c("wood", 2))
    cv.px(40, 52, c("wood", 2))
    cv.px(42, 50, c("wood", 2))
    for bx, by in ((37, 50), (40, 49), (43, 50), (41, 51)):
        cv.px(bx, by, c("pink", 4))
    cv.px(40, 50, c("pink", 5))
    # Flanking stone drum seats
    for scx in (29, 51):
        cv.ellipse_fill(scx, 60, 3.0, 2.2, c("stone", 3))
        cv.ellipse_fill(scx, 58, 3.0, 1.8, c("stone", 5))

    # Carved stone/wood side benches along left & right outer edges of hexagon (leaving south center open)
    for bx0, bx1 in ((13, 30), (50, 67)):
        cv.outline_box(bx0, 61, bx1, 66, c("stone", 4), c("stone", 1), hi=c("stone", 6))

    # 4 Foreground vermilion hexagonal columns (far-left 13, front-left 28, front-right 52, far-right 67)
    for fpx, base_y in ((13, 62), (28, 67), (52, 67), (67, 62)):
        draw_pillar(cv, fpx, 32, base_y, ramp="red", base_ramp="stone")

    # Ornate openwork red frieze & plum-blossom brackets under hexagonal eave
    cv.hline(12, 68, 32, c("red", 1))
    cv.hline(12, 68, 33, c("red", 3))
    for fx in range(14, 67, 4):
        cv.px(fx, 34, c("yellow", 4) if fx % 8 == 2 else c("red", 2))
    draw_plaque(cv, 40, 32, w_px=16, h_px=6, board_ramp="darkwood", frame_ramp="yellow", ink_ramp="pink")

    # Sweeping 6-ribbed hexagonal pagoda roof (육모정 비처마 지붕, y=5..33) with golden gourd finial!
    for dy in range(25):
        y = 8 + dy
        t = dy / 24.0
        # Concave swoop from apex out to 6 upturned eave tips
        hw = int(round(2 + (t ** 0.80) * 32))
        tip_up = 0
        if dy >= 21:
            hw += (dy - 20) * 2
            tip_up = 1 if dy >= 23 else 0
        lx, rx = 40 - hw, 40 + hw
        rib_off = int(round(hw * 0.46))

        for x in range(lx, rx):
            edge_d = min(x - lx, rx - 1 - x)
            is_front_rib = abs(abs(x - 40) - rib_off) <= 0
            if edge_d == 0:
                cv.px(x, y - tip_up, c("kawara", 0))
                if tip_up:
                    cv.px(x, y, c("kawara", 4))
            elif edge_d == 1 or is_front_rib:
                # 4 visible hexagonal hip ridges radiating from central finial to flying eave corners!
                cv.px(x, y - tip_up, c("kawara", 6 if dy < 14 else 5))
            elif dy == 24:
                cv.px(x, y, c("kawara", 5 if (x % 3 == 0) else 1))
            elif dy % 4 == 3:
                cv.px(x, y, c("kawara", 1))
            else:
                col_p = (x - 40) % 3
                lit_zone = x < 40 + rib_off // 2
                if col_p == 0:
                    cv.px(x, y, c("kawara", 5 if (dy < 11 and lit_zone) else 4))
                else:
                    cv.px(x, y, c("kawara", 3 if lit_zone else 2))

    # Upturned front-left & front-right hexagonal corner eave ornaments + pink plum petal accents on roof
    for rkx in (40 - 16, 40 + 16):
        cv.px(rkx, 31, c("yellow", 4))
        cv.px(rkx, 32, c("kawara", 5))
    for px, py in ((27, 21), (31, 24), (50, 19)):
        cv.px(px, py, c("pink", 5))

    # Golden gourd/lotus finial at hexagonal apex (y=2..9)
    cv.vline(40, 2, 9, c("yellow", 5))
    cv.rect(38, 6, 43, 9, c("yellow", 3))
    cv.ellipse_fill(40, 5, 2.0, 2.0, c("yellow", 4))
    cv.px(40, 4, c("yellow", 5))

    cv.drop_shadow(14, 74, 68, 78, c("asphalt", 0))

    return {
        "id": "mu-f18-str-hex-plum-pavilion",
        "name": "육각 매화 정자",
        "type": "structure",
        "w": 5,
        "h": 5,
        "tags": ["murim", "wuxia", "pavilion", "gazebo", "hexagonal", "plum", "garden", "structure"],
        "description": "여섯 추녀마루가 날렵하게 치솟고 매화 화병과 석탁·석고상이 놓인 강호 명원의 육각 매화 정자",
        "canvas": cv,
    }


def main() -> None:
    items = [
        # Part A — 6 Toroidal 4x4 Ground Terrains
        build_ter_mountain_soil(),
        build_ter_jade_stream(),
        build_ter_bluestone_road(),
        build_ter_bamboo_moss(),
        build_ter_courtyard_brick(),
        build_ter_wood_hall_floor(),
        # Part B — 10 Jianghu Signature Buildings
        build_bld_orthodox_grand_hall(),
        build_bld_demonic_blood_pavilion(),
        build_bld_beggar_clan_tavern(),
        build_bld_escort_biaoju(),
        build_bld_jianghu_pawnshop(),
        build_bld_herbalist_hall(),
        build_bld_silk_brocade_shop(),
        build_bld_cangjingge_library(),
        build_bld_hermit_bamboo_hut(),
        build_bld_ancient_sword_tomb(),
        # Part C — 6 Courtyard Walls, Corridors & Pavilions
        build_str_glazed_wall_h(),
        build_str_glazed_wall_v(),
        build_str_moon_gate_arch(),
        build_str_marble_balustrade_h(),
        build_str_covered_corridor_h(),
        build_str_hex_plum_pavilion(),
    ]
    verify_and_publish(WORKER_ID, THEME_SLUG, items)


if __name__ == "__main__":
    main()
