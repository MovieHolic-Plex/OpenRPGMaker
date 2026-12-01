#!/usr/bin/env python3
"""Worker W04 — `gothic-manor` Terrains & Gothic Architecture (Wave 1+2).

Produces 12 pieces:
  4 seamless 4x4 low-contrast ground terrains (`place="ground"`):
    - gm-w12-ter-cobble-dark     (4x4, tarmac[1..4], dL <= 14.4, adj <= 2.6)
    - gm-w12-ter-graveyard-soil  (4x4, earth[0..3] subset earth[1..3], dL <= 13)
    - gm-w12-ter-dead-lawn       (4x4, lawn[2..4] + moss[3], dL <= 11)
    - gm-w12-ter-manor-parquet   (4x4, darkwood[3..5] + wood[2..4], dL <= 16.8)
  8 Gothic Horror/Mystery exterior buildings & perimeter structures:
    - gm-w12-manor-main-wing     (building, 10x8)
    - gm-w12-crimson-chapel      (building, 8x9)
    - gm-w12-clock-belltower     (building, 5x9)
    - gm-w12-family-mausoleum    (building, 5x6)
    - gm-w12-conservatory-glass  (building, 7x6)
    - gm-w12-caretaker-lodge     (building, 5x6)
    - gm-w12-wrought-iron-gate   (structure, 6x4)
    - gm-w12-stone-iron-fence-h  (structure, 4x2)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "harness" / "object-gen-v2"))

from _pal import Canvas, ROOT, TRANSPARENT, c, verify_and_publish  # noqa: E402
from objectgen_v2.palette import verify_sprite  # noqa: E402


# ---------------------------------------------------------------------------
# Helpers for Gothic Masonry, Roof Slates, Pointed Arches, Gargoyles & Glass
# ---------------------------------------------------------------------------

def ashlar_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "pavement",
    mortar_i: int = 1,
    dark_i: int = 2,
    mid_i: int = 3,
    hi_i: int = 4,
    row_h: int = 5,
    block_w: int = 10,
) -> None:
    """Weathered Gothic ashlar stone courses with top-left light bevels and damp blocks."""
    for y in range(y0, y1):
        ry = (y - y0) % row_h
        r_idx = (y - y0) // row_h
        off = (block_w // 2) if (r_idx % 2 == 1) else 0
        for x in range(x0, x1):
            rx = (x - x0 + off) % block_w
            b_idx = (x - x0 + off) // block_w
            hval = (b_idx * 7 + r_idx * 13) % 11
            if ry == row_h - 1 or rx == 0:
                cv.px(x, y, c(ramp, mortar_i))
            elif ry == 0 and rx > 1 and hval < 6:
                cv.px(x, y, c(ramp, hi_i))
            else:
                tone = dark_i if hval in (0, 3, 8) else mid_i
                cv.px(x, y, c(ramp, tone))


def quoins(
    cv: Canvas,
    x: int,
    y0: int,
    y1: int,
    side: str = "left",
    ramp: str = "stone",
    dark_i: int = 1,
    mid_i: int = 3,
    hi_i: int = 4,
) -> None:
    """Alternating long-and-short dressed corner quoins."""
    step = 4
    for idx, y in enumerate(range(y0, y1, step)):
        yb = min(y1, y + step)
        w = 5 if (idx % 2 == 0) else 3
        xa = x if side == "left" else x - w
        xb = x + w if side == "left" else x
        cv.rect(xa, y, xb, yb, c(ramp, mid_i))
        cv.hline(xa, xb, y, c(ramp, hi_i))
        cv.hline(xa, xb, yb - 1, c(ramp, dark_i))
        if side == "left":
            cv.vline(xb - 1, y, yb, c(ramp, dark_i))
        else:
            cv.vline(xa, y, yb, c(ramp, dark_i))


def slate_slope(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "kawara",
    dark_i: int = 1,
    mid_i: int = 3,
    hi_i: int = 4,
    fishscale: bool = True,
    roof_y0: int | None = None,
    roof_y1: int | None = None,
) -> None:
    """Blue-grey Gothic slate roof slope with overlapping scalloped courses."""
    step_y = 4
    step_x = 6
    ry_base = y0 if roof_y0 is None else roof_y0
    ry_end = y1 if roof_y1 is None else roof_y1
    h_span = max(1, ry_end - ry_base)
    for y in range(y0, y1):
        ry = (y - ry_base) % step_y
        r_idx = (y - ry_base) // step_y
        off = (step_x // 2) if (r_idx % 2 == 1) else 0
        upper_zone = (y - ry_base) < (h_span * 0.42)
        lower_zone = (y - ry_base) > (h_span * 0.78)
        for x in range(x0, x1):
            rx = (x - x0 + off) % step_x
            if ry == step_y - 1:
                if fishscale and rx in (2, 3):
                    cv.px(x, y, c(ramp, max(dark_i, mid_i - 1)))
                else:
                    cv.px(x, y, c(ramp, dark_i))
            elif rx == 0:
                cv.px(x, y, c(ramp, dark_i if lower_zone else max(dark_i, mid_i - 1)))
            elif ry == 0 and rx in (1, 2, 3, 4):
                cv.px(x, y, c(ramp, hi_i if upper_zone else mid_i))
            else:
                base = mid_i if not lower_zone else max(dark_i, mid_i - 1)
                if ((x // step_x + r_idx * 3) % 7 == 0) and upper_zone:
                    base = min(len_ramp(ramp) - 1, hi_i)
                cv.px(x, y, c(ramp, base))


def len_ramp(name: str) -> int:
    from _pal import RAMPS
    return len(RAMPS[name])


def draw_gable_triangle(
    cv: Canvas,
    cx: int,
    y_peak: int,
    y_base: int,
    half_w: int,
    wall_fn,
    coping_ramp: str = "stone",
    ridge_north_y: int | None = None,
    roof_ramp: str = "kawara",
) -> None:
    """Draw a 3/4 projecting Gothic gable with solid north-receding roof cheeks & ridge (`requireGableFront`)."""
    h = max(1, y_base - y_peak)
    if ridge_north_y is not None and ridge_north_y < y_peak:
        depth = y_peak - ridge_north_y
        # Solid 3/4 left (lit) and right (shaded) pitched roof cheeks receding north by `depth` pixels
        for dy in range(h):
            span = int(round((dy / h) * half_w))
            for d in range(1, depth + 1):
                yy = y_peak + dy - d
                row_shingle = (yy % 4 == 3)
                # Fill 3px band inside each raking edge so roof slopes meet cleanly without stray dots
                lx0 = cx - span - 1
                rx1 = cx + span + 2
                cv.hline(lx0, cx, yy, c(roof_ramp, 1 if row_shingle else 4))
                cv.hline(cx + 1, rx1, yy, c(roof_ramp, 1 if row_shingle else 2))
                cv.px(lx0, yy, c("kuro", 1))
                cv.px(rx1 - 1, yy, c("kuro", 0))
        # Crisp north-receding central ridge line
        cv.vline(cx - 1, ridge_north_y, y_peak + 1, c(coping_ramp, 5 if len_ramp(coping_ramp) > 5 else 4))
        cv.vline(cx, ridge_north_y, y_peak + 1, c(coping_ramp, 4))
        cv.vline(cx + 1, ridge_north_y, y_peak + 1, c(roof_ramp, 1))

    # Fill triangular gable wall face (overwrites lower overlap cleanly)
    for dy in range(h):
        y = y_peak + dy
        span = int(round((dy / h) * half_w))
        wall_fn(cx - span, y, cx + span + 1, y + 1)
        # Clean stepped stone coping along left & right raking slopes
        cv.rect(cx - span - 2, y, cx - span + 1, y + 2, c(coping_ramp, 4 if dy % 4 != 3 else 3))
        cv.rect(cx + span, y, cx + span + 3, y + 2, c(coping_ramp, 3 if dy % 4 != 3 else 2))
        cv.px(cx - span - 2, y + 1, c("kuro", 0))
        cv.px(cx + span + 2, y + 1, c("kuro", 0))
    # Finial at peak
    cv.vline(cx, y_peak - 5, y_peak + 1, c("kuro", 1))
    cv.hline(cx - 2, cx + 3, y_peak - 3, c("kuro", 2))
    cv.px(cx, y_peak - 5, c("steel", 4))


def lancet_window(
    cv: Canvas,
    cx: int,
    y_top: int,
    y_bot: int,
    half_w: int,
    style: str = "candle",
    frame_ramp: str = "stone",
) -> None:
    """Pointed-arch Gothic lancet window with stone hood mould, mullions, and candle/stained glow."""
    arch_h = max(4, half_w + 3)
    for y in range(y_top - 1, y_bot + 2):
        dy = y - y_top
        if dy < 0:
            span = 1
        elif dy < arch_h:
            t = dy / arch_h
            span = max(1, int(round(math.sin(t * math.pi * 0.5) * (half_w + 1))))
        else:
            span = half_w + 1
        for x in range(cx - span, cx + span + 1):
            dist_edge = span - abs(x - cx)
            if y == y_bot + 1:
                cv.px(x, y, c(frame_ramp, 1))
            elif y == y_bot:
                cv.px(x, y, c(frame_ramp, 4 if x <= cx else 3))
            elif dist_edge == 0 or dy <= 0:
                cv.px(x, y, c(frame_ramp, 4 if x < cx else 2))
            elif dist_edge == 1 and dy > 1:
                cv.px(x, y, c("kuro", 0))
            else:
                # Interior glass
                rel_y = (y - y_top) / max(1, y_bot - y_top)
                if x == cx and half_w >= 4 and dy > 3:
                    cv.px(x, y, c("kuro", 1))
                elif (y - y_top) % 5 == 0 and dy > 3:
                    cv.px(x, y, c("kuro", 1))
                elif style == "candle":
                    if rel_y > 0.62:
                        col = c("yellow", 5) if (abs(x - cx) <= 1 and rel_y > 0.74) else c("orange", 4 if rel_y > 0.75 else 3)
                    elif rel_y > 0.38:
                        col = c("orange", 2) if (x + y) % 2 == 0 else c("navy", 2)
                    else:
                        col = c("glass", 3) if (x < cx and dy < arch_h + 2) else c("navy", 1)
                    cv.px(x, y, col)
                elif style == "crimson":
                    if (x + y) % 4 == 0:
                        col = c("blue", 4 if rel_y < 0.5 else 3)
                    elif rel_y > 0.68 and abs(x - cx) <= 1:
                        col = c("yellow", 4)
                    else:
                        col = c("red", 4 if rel_y < 0.55 else 3) if (x + y) % 2 == 0 else c("maple", 3)
                    cv.px(x, y, col)
                else:  # dark slit / belfry
                    cv.px(x, y, c("ink", 0) if rel_y > 0.3 else c("kuro", 0))


def rose_window(
    cv: Canvas,
    cx: int,
    cy: int,
    r: int,
    crimson: bool = True,
) -> None:
    """Ornate Gothic rose window with stone ring, 8-spoke wheel tracery, and glowing stained glass."""
    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            dx, dy = x - cx, y - cy
            dist = math.hypot(dx, dy)
            if dist > r + 0.8:
                continue
            if dist >= r - 0.6:
                cv.px(x, y, c("stone", 4 if (dx + dy) < 0 else 2))
            elif dist >= r - 1.7:
                cv.px(x, y, c("kuro", 0))
            elif dist <= 1.8:
                cv.px(x, y, c("yellow", 5) if dist < 1.1 else c("orange", 4))
            else:
                # 8 radial stone spokes + inner trefoil ring
                on_hv = (dx == 0 or dy == 0)
                on_diag = abs(abs(dx) - abs(dy)) == 0 and dist > 3.2
                on_ring = abs(dist - r * 0.55) < 0.65
                if on_hv or on_diag or on_ring:
                    cv.px(x, y, c("kuro", 1))
                else:
                    ang_sector = int((math.atan2(dy, dx) + math.pi) / (math.pi / 4)) % 8
                    if crimson:
                        if dist < r * 0.55:
                            col = c("red", 4) if ang_sector % 2 == 0 else c("orange", 4)
                        else:
                            col = c("red", 3 if ang_sector % 2 == 0 else 4) if ang_sector % 3 != 0 else c("blue", 4)
                    else:
                        if dist < r * 0.55:
                            col = c("orange", 4) if ang_sector % 2 == 0 else c("yellow", 4)
                        else:
                            col = c("glass", 4) if ang_sector % 2 == 0 else c("red", 3)
                    cv.px(x, y, col)


def gargoyle_statue(cv: Canvas, cx: int, y_base: int, facing: int = 1) -> None:
    """Perched horned winged stone gargoyle (`facing`: +1 right, -1 left, 0 front)."""
    # Pedestal pad
    cv.rect(cx - 5, y_base - 2, cx + 6, y_base, c("stone", 2))
    cv.hline(cx - 5, cx + 6, y_base - 2, c("stone", 4))
    # Folded bat wings rising behind shoulders
    for wy in range(9):
        y = y_base - 3 - wy
        w_span = 5 + (wy // 2)
        cv.px(cx - w_span, y, c("pavement", 4))
        cv.px(cx - w_span + 1, y, c("pavement", 2))
        cv.px(cx + w_span, y, c("pavement", 2))
        cv.px(cx + w_span - 1, y, c("pavement", 1))
    # Wing tips / horns
    cv.px(cx - 8, y_base - 12, c("stone", 4))
    cv.px(cx + 8, y_base - 12, c("stone", 3))
    # Hunched muscular stone torso & claws
    cv.rect(cx - 4, y_base - 9, cx + 5, y_base - 2, c("pavement", 3))
    cv.vline(cx - 4, y_base - 9, y_base - 2, c("stone", 4))
    cv.vline(cx + 4, y_base - 9, y_base - 2, c("pavement", 1))
    cv.px(cx - 3, y_base - 2, c("stone", 4))
    cv.px(cx + 3, y_base - 2, c("stone", 3))
    # Horned gargoyle head
    hx = cx + facing
    cv.rect(hx - 3, y_base - 13, hx + 4, y_base - 8, c("stone", 3))
    cv.hline(hx - 3, hx + 4, y_base - 13, c("stone", 5))
    # Horns
    cv.px(hx - 3, y_base - 14, c("stone", 5))
    cv.px(hx + 3, y_base - 14, c("stone", 4))
    # Glowing crimson-ember eyes & dark maw
    cv.px(hx - 1, y_base - 11, c("red", 4))
    cv.px(hx + 2, y_base - 11, c("red", 4))
    cv.hline(hx - 1, hx + 2, y_base - 9, c("ink", 0))


def wall_lantern(cv: Canvas, cx: int, cy: int) -> None:
    """Warm flickering wrought-iron gothic wall lantern."""
    cv.hline(cx - 2, cx + 3, cy - 4, c("kuro", 0))
    cv.px(cx, cy - 5, c("kuro", 1))
    cv.rect(cx - 2, cy - 3, cx + 3, cy + 2, c("orange", 4))
    cv.rect(cx - 1, cy - 2, cx + 2, cy + 1, c("yellow", 5))
    cv.vline(cx - 2, cy - 3, cy + 2, c("kuro", 1))
    cv.vline(cx + 2, cy - 3, cy + 2, c("kuro", 0))
    cv.hline(cx - 2, cx + 3, cy + 2, c("kuro", 0))
    cv.px(cx, cy + 3, c("kuro", 1))


# ---------------------------------------------------------------------------
# PART 1: 4 Low-Contrast Seamless 4x4 Ground Terrains (`place="ground"`)
# ---------------------------------------------------------------------------

def build_ter_cobble_dark() -> Canvas:
    """gm-w12-ter-cobble-dark: 젖은 밤안개 성채 판석 바닥 (ONLY tarmac[1..4], dL <= 14.4, adj <= 2.6)."""
    cv = Canvas(4, 4)
    # 8 courses of 8px height = 64px; block widths per row sum to 64 for exact toroidal wrap
    courses = [
        (0, [16, 12, 20, 16]),
        (7, [14, 18, 14, 18]),
        (3, [18, 14, 16, 16]),
        (10, [12, 20, 14, 18]),
        (5, [16, 16, 18, 14]),
        (12, [20, 12, 16, 16]),
        (2, [14, 16, 20, 14]),
        (9, [18, 14, 14, 18]),
    ]
    for r_idx in range(8):
        shift, widths = courses[r_idx]
        y0 = r_idx * 8
        # Build lookup along 0..63
        starts = []
        acc = 0
        for w in widths:
            starts.append((acc, w))
            acc += w
        for dy in range(8):
            y = y0 + dy
            for x in range(64):
                wx = (x - shift) % 64
                # Find block index & local rx
                b_i = 0
                rx = 0
                bw = 16
                for idx_s, (st, w) in enumerate(starts):
                    if st <= wx < st + w:
                        b_i = idx_s
                        rx = wx - st
                        bw = w
                        break
                slab_tone = 3 if ((b_i + r_idx) % 2 == 0) else 2
                if dy == 7 or rx == 0:
                    col = c("tarmac", 1)  # 1px recessed wet mortar
                elif (rx == 1 and dy == 6) or (rx == bw - 1 and dy == 6):
                    col = c("tarmac", 1)  # subtle rounded ashlar corner
                elif dy == 0 and 2 <= rx <= min(bw - 3, 8) and ((b_i + r_idx * 3) % 3 != 0):
                    col = c("tarmac", 4)  # wet night-mist glint (~6.5% of pixels)
                elif dy in (3, 4) and 4 <= rx <= bw - 5 and ((b_i * 5 + r_idx) % 3 == 0):
                    col = c("tarmac", 2 if slab_tone == 3 else 3)  # damp interior patch
                else:
                    col = c("tarmac", slab_tone)
                cv.px(x, y, col)
    return cv


def build_ter_graveyard_soil() -> Canvas:
    """gm-w12-ter-graveyard-soil: 묘지 다진 흙바닥 (ONLY earth[0..3] subset earth[1..3], dL <= 13)."""
    cv = Canvas(4, 4, bg=c("earth", 2))
    # Toroidal clod & tamped furrow clusters using ONLY earth[1], earth[2], earth[3] (dL = 10.04 <= 13)
    clods = [
        (4, 3, 5, 2), (18, 6, 4, 2), (33, 2, 6, 2), (49, 5, 5, 2),
        (10, 13, 5, 2), (26, 15, 4, 2), (41, 11, 5, 2), (57, 14, 4, 2),
        (2, 22, 4, 2), (15, 20, 6, 2), (30, 24, 5, 2), (46, 21, 5, 2),
        (8, 30, 5, 2), (22, 33, 4, 2), (37, 29, 6, 2), (53, 32, 5, 2),
        (5, 40, 4, 2), (19, 43, 5, 2), (35, 39, 4, 2), (50, 42, 6, 2),
        (12, 49, 5, 2), (27, 52, 5, 2), (43, 48, 4, 2), (58, 51, 5, 2),
        (3, 58, 6, 2), (20, 60, 4, 2), (36, 57, 5, 2), (51, 61, 4, 2),
    ]
    for cx, cy, cw, ch in clods:
        # Upper dry clod crest in earth[3]
        for dy in range(ch):
            for dx in range(cw - dy):
                cv.px((cx + dx) % 64, (cy + dy) % 64, c("earth", 3))
        # Lower-right damp soil tuck in earth[1]
        for dx in range(1, cw + 1):
            cv.px((cx + dx) % 64, (cy + ch) % 64, c("earth", 1))
            if dx < cw - 1:
                cv.px((cx + dx) % 64, (cy + ch + 1) % 64, c("earth", 1))
    # Subtle 3x1 pebble/root depressions
    for i in range(16):
        px = (i * 19 + 7) % 64
        py = (i * 23 + 11) % 64
        cv.px(px, py, c("earth", 3))
        cv.px((px + 1) % 64, py, c("earth", 3))
        cv.px((px + 1) % 64, (py + 1) % 64, c("earth", 1))
        cv.px((px + 2) % 64, (py + 1) % 64, c("earth", 1))
    return cv


def build_ter_dead_lawn() -> Canvas:
    """gm-w12-ter-dead-lawn: 시든 저택 잔디밭 (ONLY lawn[2..4] + moss[3], dL <= 11)."""
    cv = Canvas(4, 4, bg=c("moss", 3))
    # Dominant withered olive-ochre turf (moss[3]) interleaved with damp dark grass patches (lawn[2], lawn[3])
    for y in range(64):
        band = y // 3
        for x in range(64):
            wx = (x + band * 7) % 16
            if wx in (0, 1, 2, 3, 4) and (band % 2 == 0):
                cv.px(x, y, c("lawn", 2))
            elif wx in (8, 9, 10, 11) and (band % 3 != 2):
                cv.px(x, y, c("lawn", 3))
    # Clustered 2-4px Beodeul `737`-style grass blade tufts (dark pocket lawn[2] + withered/pale tips)
    tufts = [
        (3, 4), (11, 2), (20, 5), (29, 3), (38, 6), (47, 2), (56, 5),
        (7, 11), (16, 14), (25, 10), (34, 13), (43, 11), (52, 14), (61, 10),
        (2, 19), (12, 22), (21, 18), (30, 21), (39, 23), (48, 19), (58, 22),
        (6, 28), (15, 26), (24, 29), (33, 27), (42, 30), (51, 26), (60, 29),
        (4, 36), (13, 39), (22, 35), (31, 38), (40, 36), (49, 39), (57, 35),
        (8, 44), (17, 42), (26, 45), (35, 43), (44, 46), (53, 42), (62, 45),
        (3, 52), (11, 55), (20, 51), (29, 54), (38, 52), (47, 55), (55, 51),
        (7, 60), (16, 58), (25, 61), (34, 59), (43, 62), (52, 58), (61, 61),
    ]
    for idx, (tx, ty) in enumerate(tufts):
        tip_col = c("moss", 3) if (idx % 4 != 0) else c("lawn", 4)
        for dx in range(3):
            cv.px((tx + dx) % 64, ty % 64, tip_col)
        cv.px((tx + 1) % 64, (ty - 1) % 64, tip_col)
        for dx in range(3):
            cv.px((tx + dx) % 64, (ty + 1) % 64, c("lawn", 2))
    return cv


def build_ter_manor_parquet() -> Canvas:
    """gm-w12-ter-manor-parquet: 대저택 고목 헤링본 마루 (ONLY darkwood[3..5] + wood[2..4], dL <= 16.8)."""
    cv = Canvas(4, 4)
    # Exact bijective 45-deg herringbone tiling on 4x4px subgrid (8x4 H-staves & 4x8 V-staves, period 16x16 & 64x64)
    # Adjacent steps buffered so no pixel jumps >7 dL across stave seams (adj_oklab_dl ~ 1.6 <= 3.2).
    for y in range(64):
        cy = y // 4
        ly = y % 4
        for x in range(64):
            cx = x // 4
            lx = x % 4
            d = (cx - cy) % 4
            if d in (0, 1):
                # Horizontal 8x4 stave: cross-lit warm walnut (wood[3], darkwood[5], wood[4])
                px_local = d * 4 + lx  # 0..7
                py_local = ly          # 0..3
                stave_id = ((cx - d) * 3 + cy * 7) % 5
                if py_local == 3 or px_local == 7:
                    col = c("darkwood", 4) if not (px_local == 7 and py_local == 3) else c("wood", 2)
                elif py_local == 1 and 2 <= px_local <= 5 and stave_id in (0, 2, 3):
                    col = c("wood", 4)
                elif py_local == 0:
                    col = c("wood", 3) if px_local in (0, 6) else c("darkwood", 5)
                else:
                    col = c("darkwood", 5) if stave_id != 4 else c("wood", 3)
            else:
                # Vertical 4x8 stave: deeper aged mahogany (darkwood[3], wood[2], darkwood[4], wood[3])
                top_cy = cy if d == 3 else (cy - 1)
                px_local = lx                        # 0..3
                py_local = (0 if d == 3 else 4) + ly # 0..7
                stave_id = (cx * 5 + top_cy * 11) % 5
                if py_local == 7:
                    col = c("darkwood", 3) if px_local in (2, 3) else c("wood", 2)
                elif px_local == 3:
                    col = c("wood", 2) if py_local >= 4 else c("darkwood", 4)
                elif px_local == 1 and 1 <= py_local <= 5 and stave_id in (0, 2):
                    col = c("wood", 3)
                else:
                    col = c("darkwood", 4)
            cv.px(x, y, col)
    return cv


# ---------------------------------------------------------------------------
# PART 2: 8 Gothic Horror/Mystery Exterior Buildings & Perimeter Structures
# ---------------------------------------------------------------------------

def build_manor_main_wing() -> Canvas:
    """gm-w12-manor-main-wing (10x8 = 160x128): 폭풍의 고딕 대저택 본관."""
    cv = Canvas(10, 8)

    # 1. Rear/central 3/4 mansard slate roof spanning main hall (x=26..134, y=18..54)
    for dy in range(36):
        y = 18 + dy
        inset = max(0, (30 - dy) // 4)
        slate_slope(cv, 26 + inset, y, 134 - inset, y + 1, ramp="kawara", dark_i=1, mid_i=3, hi_i=5, roof_y0=18, roof_y1=54)
    # Flat leaded roof-walk deck at ridge (x=34..126, y=14..20) + wrought-iron roof cresting
    cv.outline_box(34, 15, 126, 20, c("ibushi", 3), c("kuro", 1), hi=c("ibushi", 5))
    for rx in range(36, 125, 4):
        cv.vline(rx, 10, 15, c("kuro", 1))
        if rx % 8 == 4:
            cv.px(rx, 9, c("steel", 4))
    cv.hline(35, 125, 12, c("kuro", 2))

    # Twin tall Gothic stone chimneys (x=45..54, y=4..22 and x=106..115, y=4..22) with 3/4 top pots
    for chx in (45, 106):
        ashlar_wall(cv, chx, 6, chx + 9, 22, ramp="pavement", mortar_i=0, dark_i=1, mid_i=2, hi_i=4, row_h=4, block_w=6)
        cv.outline_box(chx - 1, 5, chx + 10, 8, c("stone", 3), c("kuro", 0), hi=c("stone", 5))
        cv.rect(chx + 2, 3, chx + 4, 6, c("rooftile", 2))
        cv.rect(chx + 6, 3, chx + 8, 6, c("rooftile", 2))

    # 2. Left & Right Octagonal Witch-Hat Turret Towers (x=6..42 and x=118..154)
    for tx in (6, 118):
        tcx = tx + 18
        # Turret masonry body (y=44..122)
        ashlar_wall(cv, tx + 2, 44, tx + 34, 122, ramp="pavement", mortar_i=1, dark_i=2, mid_i=3, hi_i=4)
        # Right-side 3D turret facet shading
        ashlar_wall(cv, tx + 24, 44, tx + 34, 122, ramp="pavement", mortar_i=0, dark_i=1, mid_i=2, hi_i=3)
        quoins(cv, tx + 2, 46, 120, "left", ramp="stone")
        quoins(cv, tx + 34, 46, 120, "right", ramp="pavement", dark_i=0, mid_i=2, hi_i=3)
        # Steep 3-facet 3/4 conical spire roof (y=6..46)
        for dy in range(40):
            y = 6 + dy
            hw = max(1, int(round((dy / 39) * 19)))
            for x in range(tcx - hw, tcx + hw + 1):
                rel = (x - tcx) / max(1, hw)
                if dy % 4 == 3:
                    col = c("kawara", 1)
                elif rel < -0.32:
                    col = c("kawara", 5 if dy < 20 else 4)
                elif rel < 0.28:
                    col = c("kawara", 3)
                else:
                    col = c("kawara", 2 if rel < 0.7 else 1)
                cv.px(x, y, col)
            cv.px(tcx - hw, y, c("kuro", 1))
            cv.px(tcx + hw, y, c("kuro", 0))
        # Turret finial lightning spire
        cv.vline(tcx, 1, 7, c("kuro", 1))
        cv.hline(tcx - 2, tcx + 3, 3, c("steel", 3))
        cv.px(tcx, 1, c("steel", 5))
        # Turret dormer lucarne on spire
        cv.outline_box(tcx - 4, 26, tcx + 5, 38, c("pavement", 2), c("kuro", 0), hi=c("stone", 4))
        cv.rect(tcx - 2, 29, tcx + 3, 36, c("orange", 4))
        cv.rect(tcx - 1, 31, tcx + 2, 35, c("yellow", 5))
        # Cornice corbel belt under spire (y=44..48)
        cv.outline_box(tx, 44, tx + 36, 48, c("stone", 3), c("kuro", 0), hi=c("stone", 5))

    # 3. Main Manor Hall Facade (x=38..122, y=50..122)
    ashlar_wall(cv, 38, 50, 122, 122, ramp="pavement", mortar_i=1, dark_i=2, mid_i=3, hi_i=4)
    # Molded cornice under main eaves & mid-floor stringcourse
    cv.outline_box(36, 49, 124, 53, c("stone", 3), c("kuro", 0), hi=c("stone", 5))
    cv.outline_box(6, 84, 154, 88, c("stone", 3), c("kuro", 0), hi=c("stone", 4))
    # Heavy rusticated foundation plinth (y=114..123)
    ashlar_wall(cv, 6, 114, 154, 123, ramp="pavement", mortar_i=0, dark_i=1, mid_i=2, hi_i=3, row_h=4, block_w=12)
    cv.hline(6, 154, 114, c("stone", 4))
    cv.hline(6, 154, 122, c("kuro", 0))

    # 4. Central Steep Gothic Gable Projection (x=54..106, y=22..54) with north-receding ridge to y=15!
    draw_gable_triangle(
        cv,
        cx=80,
        y_peak=22,
        y_base=54,
        half_w=26,
        wall_fn=lambda xa, ya, xb, yb: ashlar_wall(cv, xa, ya, xb, yb, ramp="pavement", mortar_i=1, dark_i=2, mid_i=3, hi_i=4),
        coping_ramp="stone",
        ridge_north_y=15,
        roof_ramp="kawara",
    )
    # Vertical stone pilaster buttresses framing central pavilion (x=52..57 and x=103..108)
    for bx in (52, 103):
        cv.outline_box(bx, 52, bx + 5, 122, c("stone", 2), c("kuro", 0), hi=c("stone", 4))
        cv.hline(bx - 1, bx + 6, 84, c("stone", 5))

    # 5. Grand Rose Window in Central Gable (cx=80, cy=45, r=9)
    rose_window(cv, 80, 45, 9, crimson=False)

    # 6. Candlelit Gothic Lancet Windows across 2F and 1F
    # Turret 2F & 1F windows
    for tcx in (24, 136):
        lancet_window(cv, tcx - 6, 56, 78, 3, style="candle")
        lancet_window(cv, tcx + 6, 56, 78, 3, style="candle")
        lancet_window(cv, tcx - 6, 92, 112, 3, style="candle")
        lancet_window(cv, tcx + 6, 92, 112, 3, style="candle")
    # Recessed bay windows (x=45 and x=115) + central 2F flanking lancets (x=64, x=96)
    for wx in (45, 115):
        lancet_window(cv, wx, 58, 79, 3, style="candle")
        lancet_window(cv, wx, 92, 112, 3, style="candle")
    for wx in (64, 96):
        lancet_window(cv, wx, 58, 78, 4, style="candle")

    # 7. Grand Projecting Porte-Cochere / Double-Door Entrance Porch (x=58..102, y=76..125)
    draw_gable_triangle(
        cv,
        cx=80,
        y_peak=76,
        y_base=90,
        half_w=20,
        wall_fn=lambda xa, ya, xb, yb: ashlar_wall(cv, xa, ya, xb, yb, ramp="stone", mortar_i=1, dark_i=2, mid_i=3, hi_i=5),
        coping_ramp="stone",
        ridge_north_y=71,
        roof_ramp="kawara",
    )
    # Coat of arms shield on porch gable
    cv.rect(78, 82, 83, 87, c("red", 3))
    cv.px(80, 84, c("yellow", 4))
    # Porch columns & entablature
    cv.outline_box(60, 89, 100, 122, c("pavement", 1), c("kuro", 0))
    cv.outline_box(60, 89, 66, 120, c("stone", 3), c("kuro", 0), hi=c("stone", 5))
    cv.outline_box(94, 89, 100, 120, c("stone", 3), c("kuro", 0), hi=c("stone", 4))
    # Pointed arch surround + Grand Double Oak Doors (x=68..92, y=92..118)
    for y in range(92, 119):
        dy = y - 92
        span = 12 if dy > 7 else max(2, int(round(math.sin((dy / 7) * math.pi * 0.5) * 12)))
        for x in range(80 - span, 80 + span + 1):
            if abs(x - 80) >= span - 1 or dy == 0:
                cv.px(x, y, c("stone", 4 if x < 80 else 2))
            elif dy < 6:
                # Fanlight transom with warm foyer chandelier glow
                cv.px(x, y, c("yellow", 4) if (x + y) % 2 == 0 else c("orange", 3))
            else:
                # Double carved darkwood doors
                if x == 80 or dy == 6:
                    cv.px(x, y, c("darkwood", 0))
                elif (x in (72, 77, 83, 88) and 9 <= dy <= 23) or dy in (9, 16, 23):
                    cv.px(x, y, c("darkwood", 2))
                else:
                    cv.px(x, y, c("wood", 2) if x < 80 else c("darkwood", 3))
    # Iron strap hinges & brass knockers
    cv.hline(69, 75, 102, c("steel", 3))
    cv.hline(86, 92, 102, c("steel", 3))
    cv.px(78, 107, c("yellow", 4))
    cv.px(82, 107, c("yellow", 4))
    # Flanking porch wall lanterns
    wall_lantern(cv, 63, 98)
    wall_lantern(cv, 97, 98)
    # Broad 3-step stone porch staircase (x=56..104, y=118..125)
    for s_i, sy in enumerate((118, 120, 122)):
        sw = 18 + s_i * 3
        cv.rect(80 - sw, sy, 80 + sw, sy + 3, c("stone", 3 - (s_i % 2)))
        cv.hline(80 - sw, 80 + sw, sy, c("stone", 5 if s_i == 0 else 4))
        cv.hline(80 - sw, 80 + sw, sy + 2, c("kuro", 0))

    # 8. Ground contact shadow (bottom & right edge)
    cv.drop_shadow(8, 123, 156, 126, c("asphalt", 0))
    cv.drop_shadow(154, 50, 157, 125, c("asphalt", 0))
    return cv


def build_crimson_chapel() -> Canvas:
    """gm-w12-crimson-chapel (8x9 = 128x144): 핏빛 스테인드글라스 고딕 예배당."""
    cv = Canvas(8, 9)

    # 1. 3/4 Nave Roof behind the front gable (x=18..110, y=28..64)
    for dy in range(36):
        y = 28 + dy
        inset = max(0, (34 - dy) // 3)
        slate_slope(cv, 18 + inset, y, 110 - inset, y + 1, ramp="kawara", dark_i=1, mid_i=3, hi_i=4, roof_y0=28, roof_y1=64)
    # Nave ridge cresting
    cv.hline(29, 99, 27, c("stone", 4))
    for rx in range(32, 98, 6):
        cv.vline(rx, 24, 28, c("kuro", 1))

    # 2. Soaring Central Belfry Spire (Flèche) rising from crossing (x=50..78, y=2..38)
    # Iron cross finial at apex (y=2..9)
    cv.vline(64, 2, 10, c("steel", 4))
    cv.hline(61, 68, 5, c("steel", 5))
    cv.px(64, 2, c("white", 5))
    # Needle slate spire (y=9..25)
    for dy in range(16):
        y = 9 + dy
        hw = max(1, int(round((dy / 15) * 11)))
        for x in range(64 - hw, 64 + hw + 1):
            rel = (x - 64) / max(1, hw)
            col = c("kawara", 4 if rel < -0.2 else (3 if rel < 0.3 else 1))
            if dy % 4 == 3:
                col = c("kuro", 1)
            cv.px(x, y, col)
    # Open belfry lantern housing (x=52..76, y=25..36) with bronze bell glint
    cv.outline_box(52, 25, 76, 36, c("stone", 3), c("kuro", 0), hi=c("stone", 5))
    for bx in (57, 67):
        cv.rect(bx, 28, bx + 5, 34, c("ink", 0))
        cv.rect(bx + 1, 30, bx + 4, 33, c("yellow", 3))
        cv.px(bx + 2, 29, c("yellow", 5))

    # 3. Main Chapel Facade Body (x=14..114, y=60..138)
    ashlar_wall(cv, 14, 60, 114, 138, ramp="pavement", mortar_i=1, dark_i=2, mid_i=3, hi_i=4)
    # Grand Steep Nave Front Gable (cx=64, y_peak=36..64) with north-receding ridge to y=31
    draw_gable_triangle(
        cv,
        cx=64,
        y_peak=36,
        y_base=64,
        half_w=42,
        wall_fn=lambda xa, ya, xb, yb: ashlar_wall(cv, xa, ya, xb, yb, ramp="pavement", mortar_i=1, dark_i=2, mid_i=3, hi_i=4),
        coping_ramp="stone",
        ridge_north_y=31,
        roof_ramp="kawara",
    )
    # Crockets along gable slopes
    for step in range(6, 40, 7):
        gy = 34 + int(step * 30 / 42)
        cv.rect(64 - step - 3, gy - 2, 64 - step - 1, gy, c("stone", 5))
        cv.rect(64 + step + 2, gy - 2, 64 + step + 4, gy, c("stone", 3))

    # 4. Four Stepped Gothic Stone Buttresses + Outer Pinnacle Turrets!
    # Outer buttresses (x=10..22, x=106..118) with tall stone spires (y=20..60)
    for side_idx, bx in enumerate((10, 106)):
        pcx = bx + 6
        # Spirelet pinnacle
        for dy in range(18):
            y = 22 + dy
            hw = max(1, (dy * 5) // 17)
            cv.hline(pcx - hw, pcx + hw + 1, y, c("stone", 4 if side_idx == 0 else 3))
            cv.px(pcx + hw, y, c("pavement", 1))
        cv.vline(pcx, 18, 23, c("kuro", 1))
        # 3 stepped buttress tiers widening downward
        for tier, (ty0, ty1, pad) in enumerate(((40, 72, 0), (72, 106, 1), (106, 138, 2))):
            xa = bx - pad if side_idx == 0 else bx
            xb = bx + 12 if side_idx == 0 else bx + 12 + pad
            ashlar_wall(cv, xa, ty0, xb, ty1, ramp="stone", mortar_i=1, dark_i=2, mid_i=3, hi_i=4, row_h=5, block_w=8)
            # 3/4 sloped weathering cap
            cv.rect(xa - 1, ty0, xb + 1, ty0 + 3, c("stone", 5 if side_idx == 0 else 4))
            cv.hline(xa - 1, xb + 1, ty0 + 3, c("kuro", 0))

    # Inner nave buttresses framing central portal & rose bay (x=40..47 and x=81..88)
    for bx in (40, 81):
        for ty0, ty1, pad in ((56, 92, 0), (92, 138, 1)):
            ashlar_wall(cv, bx - pad, ty0, bx + 7 + pad, ty1, ramp="stone", mortar_i=1, dark_i=2, mid_i=3, hi_i=4)
            cv.rect(bx - pad - 1, ty0, bx + 8 + pad, ty0 + 3, c("stone", 5))
            cv.hline(bx - pad - 1, bx + 8 + pad, ty0 + 3, c("kuro", 0))

    # 5. Blood-Crimson & Sapphire Rose Window (cx=64, cy=66, r=13) + Side Crimson Lancets!
    rose_window(cv, 64, 66, 13, crimson=True)
    # Small trefoil lancet in upper gable apex
    lancet_window(cv, 64, 42, 51, 3, style="crimson")
    # Tall crimson stained-glass lancets in left & right bays (x=31, x=97, y=68..112)
    for wx in (31, 97):
        lancet_window(cv, wx, 68, 112, 5, style="crimson")
        # Subtle crimson stained-glass light spill on stone sill
        cv.hline(wx - 4, wx + 5, 113, c("brick", 3))

    # 6. Triple-Archivolt Pointed Gothic Sanctuary Portal (x=48..80, y=90..136)
    for y in range(90, 136):
        dy = y - 90
        arch_h = 16
        span = 15 if dy >= arch_h else max(2, int(round(math.sin((dy / arch_h) * math.pi * 0.5) * 15)))
        for x in range(64 - span, 64 + span + 1):
            d_edge = span - abs(x - 64)
            if d_edge <= 1:
                cv.px(x, y, c("stone", 5 if x < 64 else 2))
            elif d_edge <= 3:
                cv.px(x, y, c("pavement", 1))
            elif d_edge <= 5:
                cv.px(x, y, c("stone", 4 if x < 64 else 3))
            elif dy < arch_h:
                # Carved crimson-lit tympanum relief
                cv.px(x, y, c("red", 3) if (abs(x - 64) <= 2 or dy == arch_h - 3) else c("brick", 1))
            else:
                # Sanctuary double doors
                if x == 64 or dy == arch_h:
                    cv.px(x, y, c("ink", 0))
                elif dy in (20, 30, 40):
                    cv.px(x, y, c("steel", 3))
                else:
                    cv.px(x, y, c("darkwood", 3 if x < 64 else 2))
    # Flanking sanctuary wall lanterns
    wall_lantern(cv, 44, 108)
    wall_lantern(cv, 84, 108)
    # Broad sanctuary stone steps (x=36..92, y=134..141)
    for s_i, sy in enumerate((134, 136, 138)):
        sw = 22 + s_i * 4
        cv.rect(64 - sw, sy, 64 + sw, sy + 3, c("stone", 4 - s_i))
        cv.hline(64 - sw, 64 + sw, sy, c("stone", 5 if s_i == 0 else 4))
        cv.hline(64 - sw, 64 + sw, sy + 2, c("kuro", 0))

    # 7. Ground contact shadow
    cv.drop_shadow(10, 138, 121, 142, c("asphalt", 0))
    cv.drop_shadow(118, 44, 122, 140, c("asphalt", 0))
    return cv


def build_clock_belltower() -> Canvas:
    """gm-w12-clock-belltower (5x9 = 80x144): 자정 괘종 종탑 별관."""
    cv = Canvas(5, 9)
    cx = 40

    # 1. Midnight Dark-Navy Pointed Spire (y=2..50)
    # Wrought-iron weathervane / spire finial (y=2..9)
    cv.vline(cx, 2, 10, c("steel", 4))
    cv.hline(cx - 3, cx + 4, 5, c("steel", 3))
    cv.px(cx + 4, 4, c("yellow", 4))
    cv.px(cx, 2, c("white", 5))
    # Steep multi-faceted dark-blue slate spire (y=9..48)
    for dy in range(39):
        y = 9 + dy
        # Flared gothic witch-hat eaves at bottom of spire
        t = dy / 38.0
        hw = max(1, int(round((t ** 0.88) * 26 + (3 if dy > 33 else 0))))
        for x in range(cx - hw, cx + hw + 1):
            rel = (x - cx) / max(1, hw)
            if dy % 4 == 3:
                col = c("navy", 0)
            elif rel < -0.30:
                col = c("tile", 3 if dy < 22 else 2)
            elif rel < 0.25:
                col = c("navy", 2 if (x + dy) % 3 != 0 else 3)
            else:
                col = c("navy", 1 if rel < 0.68 else 0)
            cv.px(x, y, col)
        cv.px(cx - hw, y, c("kuro", 1))
        cv.px(cx + hw, y, c("ink", 0))
    # Small spire lucarne dormer (cx, y=27..38)
    cv.outline_box(cx - 4, 28, cx + 5, 39, c("stone", 3), c("kuro", 0), hi=c("stone", 5))
    cv.rect(cx - 2, 31, cx + 3, 37, c("yellow", 4))

    # 2. 3/4 Cantilevered Stone Parapet & Gargoyle Eaves (y=47..55)
    cv.outline_box(12, 48, 68, 54, c("stone", 3), c("kuro", 0), hi=c("stone", 5))
    for mx in range(14, 66, 6):
        cv.rect(mx, 46, mx + 4, 49, c("stone", 4))
    # Protruding Stone Gargoyles jutting from left (x=2..14) and right (x=66..78) eaves!
    # Left gargoyle lunging left
    cv.rect(4, 49, 13, 53, c("stone", 3))
    cv.hline(4, 13, 49, c("stone", 5))
    cv.rect(2, 50, 6, 54, c("stone", 4))   # snout/head
    cv.px(3, 48, c("stone", 5))            # horn
    cv.px(7, 46, c("pavement", 4))         # wing tip
    cv.rect(6, 47, 11, 50, c("pavement", 3))
    cv.px(3, 51, c("red", 4))              # ember eye
    cv.hline(2, 5, 53, c("ink", 0))
    # Right gargoyle lunging right
    cv.rect(67, 49, 76, 53, c("pavement", 2))
    cv.hline(67, 76, 49, c("stone", 4))
    cv.rect(74, 50, 78, 54, c("stone", 3)) # snout/head
    cv.px(76, 48, c("stone", 4))           # horn
    cv.px(72, 46, c("pavement", 3))        # wing tip
    cv.rect(69, 47, 74, 50, c("pavement", 2))
    cv.px(76, 51, c("red", 4))             # ember eye
    cv.hline(75, 78, 53, c("ink", 0))

    # 3. Main Stone Tower Shaft (x=14..66, y=54..139) with right-side 3/4 facet shadow
    ashlar_wall(cv, 14, 54, 66, 139, ramp="pavement", mortar_i=1, dark_i=2, mid_i=3, hi_i=4)
    ashlar_wall(cv, 56, 54, 66, 139, ramp="pavement", mortar_i=0, dark_i=1, mid_i=2, hi_i=3)
    quoins(cv, 14, 55, 137, "left", ramp="stone")
    quoins(cv, 66, 55, 137, "right", ramp="pavement", dark_i=0, mid_i=2, hi_i=3)

    # 4. Open Belfry Stage (y=56..76) with Twin Arches & Hanging Bronze Bells
    for bx in (28, 50):
        lancet_window(cv, bx, 58, 74, 6, style="dark")
        # Hanging bronze bell inside arch
        cv.vline(bx, 59, 63, c("kuro", 2))
        cv.rect(bx - 2, 63, bx + 3, 68, c("yellow", 3))
        cv.hline(bx - 3, bx + 4, 68, c("yellow", 4))
        cv.vline(bx - 1, 63, 68, c("yellow", 5))
        cv.px(bx, 70, c("orange", 4))  # bell clapper
        # Stone balustrade at base of belfry arch
        for rx in range(bx - 5, bx + 6, 2):
            cv.vline(rx, 71, 75, c("stone", 3))
    cv.outline_box(12, 75, 68, 78, c("stone", 3), c("kuro", 0), hi=c("stone", 5))

    # 5. Luminous Midnight Roman-Numeral Clock Stage (y=78..112)
    cv.outline_box(17, 80, 63, 110, c("pavement", 1), c("kuro", 0), hi=c("stone", 4))
    # Corner brass spandrel ornaments
    for sx, sy in ((19, 82), (59, 82), (19, 106), (59, 106)):
        cv.rect(sx, sy, sx + 2, sy + 2, c("yellow", 3))
    # Glowing circular clock face (cx=40, cy=95, r=13)
    clk_y = 95
    clk_r = 13
    for y in range(clk_y - clk_r - 1, clk_y + clk_r + 2):
        for x in range(cx - clk_r - 1, cx + clk_r + 2):
            dx, dy = x - cx, y - clk_y
            dist = math.hypot(dx, dy)
            if dist > clk_r + 0.6:
                continue
            if dist >= clk_r - 0.8:
                cv.px(x, y, c("yellow", 3 if (dx + dy) < 0 else 2))
            elif dist >= clk_r - 1.9:
                cv.px(x, y, c("kuro", 0))
            else:
                # Glowing moonlit amber-cream dial
                col = c("cream", 6) if dist < 6.5 else (c("cream", 5) if dist < 9.8 else c("yellow", 5))
                cv.px(x, y, col)
    # Crisp Roman numeral hour markers (XII, III, VI, IX + 8 intermediate ticks)
    # XII at top (y=84..87)
    cv.vline(cx - 2, 85, 88, c("ink", 0))
    cv.vline(cx, 85, 88, c("ink", 0))
    cv.vline(cx + 2, 85, 88, c("ink", 0))
    # VI at bottom (y=103..106)
    cv.vline(cx - 1, 103, 106, c("ink", 0))
    cv.vline(cx + 1, 103, 106, c("ink", 0))
    # IX at left (x=29..32) & III at right (x=48..51)
    cv.hline(29, 32, clk_y, c("ink", 0))
    cv.hline(49, 52, clk_y, c("ink", 0))
    cv.hline(49, 52, clk_y - 2, c("ink", 0))
    cv.hline(49, 52, clk_y + 2, c("ink", 0))
    for ang_deg in (30, 60, 120, 150, 210, 240, 300, 330):
        rad = math.radians(ang_deg)
        tx = int(round(cx + math.sin(rad) * 10.0))
        ty = int(round(clk_y - math.cos(rad) * 10.0))
        cv.px(tx, ty, c("ink", 1))
    # Midnight Clock Hands (11:58 — both hands pointing steeply upward to XII!)
    cv.vline(cx, clk_y - 9, clk_y + 2, c("ink", 0))       # long minute hand at 12
    cv.vline(cx - 1, clk_y - 6, clk_y + 1, c("ink", 0))   # hour hand just nudging XII
    cv.px(cx - 2, clk_y - 5, c("ink", 0))
    cv.px(cx, clk_y, c("red", 3))                         # brass/ruby center arbor

    cv.outline_box(12, 111, 68, 114, c("stone", 3), c("kuro", 0), hi=c("stone", 5))

    # 6. Lower Tower Base, Slit Windows & Arched Service Door (y=114..140)
    lancet_window(cv, 23, 118, 130, 2, style="candle")
    lancet_window(cv, 57, 118, 130, 2, style="candle")
    # Arched tower door (cx=40, y=118..137)
    for y in range(118, 138):
        dy = y - 118
        span = 7 if dy > 5 else max(2, int(round(math.sin((dy / 5) * math.pi * 0.5) * 7)))
        for x in range(cx - span, cx + span + 1):
            if abs(x - cx) >= span - 1 or dy == 0:
                cv.px(x, y, c("stone", 4 if x < cx else 2))
            else:
                cv.px(x, y, c("darkwood", 2 if x != cx else 0))
    cv.hline(35, 46, 126, c("steel", 3))
    cv.px(43, 129, c("yellow", 4))
    # Stepped plinth & threshold
    cv.outline_box(10, 136, 70, 140, c("stone", 2), c("kuro", 0), hi=c("stone", 4))
    cv.rect(28, 138, 52, 141, c("stone", 4))

    cv.drop_shadow(10, 140, 72, 143, c("asphalt", 0))
    cv.drop_shadow(66, 55, 70, 141, c("asphalt", 0))
    return cv


def build_family_mausoleum() -> Canvas:
    """gm-w12-family-mausoleum (5x6 = 80x96): 귀족 가문 석조 영묘 납골당."""
    cv = Canvas(5, 6)
    cx = 40

    # 1. 3/4 Stepped Stone Vault Roof + Elevated Sarcophagus Crest (y=6..38)
    # Lower vault roof tier (x=10..70, y=18..38)
    for tier, (xa, xb, ya, yb) in enumerate(((10, 70, 22, 38), (16, 64, 15, 24), (24, 56, 10, 16))):
        ashlar_wall(cv, xa, ya, xb, yb, ramp="stone", mortar_i=1, dark_i=2, mid_i=4 - (tier % 2), hi_i=5, row_h=4, block_w=10)
        cv.hline(xa, xb, ya, c("stone", 5))
        cv.hline(xa, xb, yb - 1, c("pavement", 0))
        cv.vline(xa, ya, yb, c("stone", 5))
        cv.vline(xb - 1, ya, yb, c("pavement", 1))
    # Damp graveyard moss patches along roof ledges
    for mx, my in ((13, 21), (14, 21), (61, 21), (62, 21), (19, 14), (58, 14)):
        cv.rect(mx, my, mx + 3, my + 2, c("moss", 2))
    # Carved Stone Sarcophagus Monument crowning the ridge (x=28..52, y=5..13)
    cv.outline_box(28, 7, 52, 13, c("stone", 3), c("pavement", 0), hi=c("stone", 5))
    cv.rect(31, 5, 49, 8, c("stone", 4))
    cv.hline(32, 48, 5, c("stone", 6))
    # Corner funerary obelisk finials (x=11..16 and x=64..69)
    for ox in (11, 64):
        cv.outline_box(ox, 13, ox + 5, 23, c("stone", 3), c("pavement", 0), hi=c("stone", 5))
        cv.rect(ox + 1, 10, ox + 4, 13, c("stone", 4))
        cv.px(ox + 2, 9, c("stone", 6))

    # 2. Classical-Gothic Pediment Gable with Carved Skull & Wings Relief (y=22..46)
    draw_gable_triangle(
        cv,
        cx=cx,
        y_peak=22,
        y_base=46,
        half_w=30,
        wall_fn=lambda xa, ya, xb, yb: cv.rect(xa, ya, xb, yb, c("pavement", 1)),
        coping_ramp="stone",
        ridge_north_y=16,
        roof_ramp="stone",
    )
    # Bas-relief Stone Skull & Bat/Angel Wings in tympanum (cx=40, y=31..43)
    # Wings spreading left/right
    for wx in range(4, 13):
        wy = 37 + (wx // 4)
        cv.hline(cx - wx, cx - 3, wy, c("stone", 4 if wx % 2 == 0 else 3))
        cv.hline(cx + 4, cx + wx + 1, wy, c("stone", 3 if wx % 2 == 0 else 2))
    # Skull cranium (cx-4..cx+5, y=32..39) + jaw (y=39..42)
    cv.rect(cx - 4, 33, cx + 5, 39, c("stone", 5))
    cv.hline(cx - 3, cx + 4, 32, c("stone", 6))
    cv.rect(cx - 3, 39, cx + 4, 42, c("stone", 4))
    # Eye sockets, nasal cavity & teeth
    cv.rect(cx - 3, 35, cx - 1, 37, c("ink", 0))
    cv.rect(cx + 2, 35, cx + 4, 37, c("ink", 0))
    cv.px(cx, 38, c("ink", 0))
    for tx in (cx - 2, cx, cx + 2):
        cv.px(tx, 41, c("pavement", 0))

    # 3. Heavy Rusticated Stone Crypt Walls & Corner Pilasters (x=8..72, y=46..89)
    ashlar_wall(cv, 8, 46, 72, 89, ramp="pavement", mortar_i=0, dark_i=2, mid_i=3, hi_i=4, row_h=5, block_w=10)
    cv.outline_box(6, 45, 74, 49, c("stone", 3), c("pavement", 0), hi=c("stone", 5))
    # Fluted stone pilasters on left & right bays + funerary urn niches
    for px0 in (9, 64):
        cv.outline_box(px0, 49, px0 + 7, 87, c("stone", 3), c("pavement", 0), hi=c("stone", 5))
        cv.vline(px0 + 2, 51, 85, c("pavement", 2))
        cv.vline(px0 + 4, 51, 85, c("pavement", 2))
    for nx in (20, 59):
        lancet_window(cv, nx, 56, 74, 3, style="dark", frame_ramp="stone")
        # Stone funerary urn silhouette inside niche
        cv.rect(nx - 2, 66, nx + 3, 72, c("stone", 3))
        cv.hline(nx - 1, nx + 2, 65, c("stone", 5))
        # Eerie teal spirit sconce flame above niche
        cv.px(nx, 53, c("teal", 4))
        cv.px(nx, 52, c("teal", 5))

    # 4. Iron-Grille Stone Crypt Portal (x=27..53, y=52..88)
    cv.outline_box(26, 52, 54, 88, c("stone", 3), c("pavement", 0), hi=c("stone", 5))
    # Keystone at top center
    cv.outline_box(37, 50, 43, 55, c("stone", 4), c("pavement", 0), hi=c("stone", 6))
    # Pitch-dark subterranean crypt stair interior
    cv.rect(29, 55, 51, 88, c("ink", 0))
    for step_y in (78, 81, 84):
        cv.hline(31, 49, step_y, c("pavement", 1))
    # Heavy Wrought-Iron Portcullis Grille Bars!
    for gx in range(31, 50, 3):
        cv.vline(gx, 55, 88, c("steel", 2))
        cv.vline(gx, 56, 72, c("steel", 3 if gx < 40 else 2))
        cv.px(gx, 56, c("steel", 4))
    for gy in (60, 70, 80):
        cv.hline(29, 51, gy, c("steel", 2))
        cv.hline(29, 51, gy + 1, c("kuro", 0))
    # Heavy iron padlock / central lock-plate
    cv.rect(38, 70, 43, 75, c("steel", 3))
    cv.px(40, 72, c("yellow", 3))

    # 5. Cracked Stone Threshold Steps & Mossy Plinth (y=87..93)
    cv.outline_box(6, 86, 74, 90, c("stone", 2), c("pavement", 0), hi=c("stone", 4))
    cv.rect(20, 88, 60, 91, c("stone", 4))
    cv.rect(16, 90, 64, 93, c("stone", 3))
    cv.hline(16, 64, 92, c("pavement", 0))
    cv.rect(9, 87, 14, 89, c("moss", 2))

    cv.drop_shadow(8, 92, 75, 95, c("asphalt", 0))
    cv.drop_shadow(72, 48, 76, 93, c("asphalt", 0))
    return cv


def build_conservatory_glass() -> Canvas:
    """gm-w12-conservatory-glass (7x6 = 112x96): 독초가 자라는 깨진 유리 온실 별채."""
    cv = Canvas(7, 6)

    # 1. 3/4 Barrel-Vaulted Cast-Iron & Glazed Greenhouse Roof (x=8..104, y=12..46)
    for dy in range(34):
        y = 12 + dy
        t = dy / 33.0
        # Curved barrel-vault profile widening smoothly toward the eaves
        inset = int(round((1.0 - math.sin(t * math.pi * 0.5)) * 14))
        xa, xb = 8 + inset, 104 - inset
        for x in range(xa, xb):
            bay = (x - 8) // 14
            bx_mod = (x - 8) % 14
            if bx_mod == 0 or dy in (0, 11, 22, 33):
                cv.px(x, y, c("steel", 1 if x > 64 else 2))
            elif bx_mod == 1 and dy not in (0, 33):
                cv.px(x, y, c("steel", 4 if dy < 16 else 3))
            else:
                # Diagonal sky sheen on glass panes
                diag = (bx_mod + dy) % 13
                if dy < 10:
                    col = c("glass", 5 if diag in (3, 4) else 4)
                elif dy < 23:
                    col = c("glass", 4 if diag in (4, 5) else 3)
                else:
                    col = c("glass", 2 if x > 64 else 3)
                # Tinted toxic foliage shadow visible beneath lower roof glass
                if dy > 24 and ((x * 3 + dy) % 5 == 0):
                    col = c("midori", 2)
                cv.px(x, y, col)

    # Elevated Ridge Clerestory Lantern Monitor (x=24..88, y=5..15) + Iron Cresting Finials
    cv.outline_box(24, 7, 88, 15, c("glass", 3), c("steel", 1), hi=c("steel", 4))
    for rx in range(24, 89, 8):
        cv.vline(rx, 7, 15, c("steel", 2))
        cv.vline(rx, 3, 7, c("kuro", 1))
        if rx % 16 == 8:
            cv.px(rx, 2, c("steel", 5))
    cv.hline(25, 87, 5, c("steel", 2))

    # SHATTERED ROOF PANES (Bay 2 at x=24..35, y=16..28 and Bay 5 at x=79..90, y=23..35) + Escaping Vines!
    for sx0, sy0 in ((24, 16), (79, 23)):
        cv.rect(sx0 + 1, sy0 + 1, sx0 + 10, sy0 + 10, c("ink", 0))
        # Jagged broken glass shard teeth around hole
        for dx, dy_top, dy_bot in ((1, 3, 8), (3, 2, 9), (5, 1, 7), (7, 3, 9), (9, 2, 8)):
            cv.vline(sx0 + dx, sy0, sy0 + dy_top, c("glass", 6))
            cv.vline(sx0 + dx, sy0 + dy_bot, sy0 + 11, c("glass", 5))
        # Creeping poisonous thorny vines & toxic magenta/crimson blooms bursting out!
        cv.foliage_mound(sx0 + 5, sy0 + 5, 6, 4, ramp="foliage", seed=sx0)
        cv.px(sx0 + 3, sy0 + 3, c("pink", 4))
        cv.px(sx0 + 4, sy0 + 2, c("pink", 5))
        cv.px(sx0 + 8, sy0 + 6, c("red", 4))
        # Trailing tendril across roof glass
        for t_i in range(7):
            cv.px(sx0 + 6 + t_i, sy0 + 7 + (t_i // 2), c("foliage", 2 if t_i % 2 else 4))

    # 2. Cast-Iron Eaves Cornice & Glazed Gothic Front Wall (x=8..104, y=45..90)
    cv.outline_box(6, 45, 106, 49, c("steel", 2), c("kuro", 0), hi=c("steel", 5))
    # Glazed upper wall bays (y=49..75) with lush toxic interior plants behind glass!
    cv.rect(8, 49, 104, 75, c("glass", 1))
    # Interior toxic jungle silhouettes (belladonna, giant ferns, crimson pitcher plants)
    plant_mounds = [
        (18, 67, 8, 7, "midori"),
        (32, 65, 9, 8, "foliage"),
        (80, 66, 9, 8, "foliage"),
        (94, 68, 7, 6, "midori"),
    ]
    for pcx, pcy, prx, pry, pramp in plant_mounds:
        cv.foliage_mound(pcx, pcy, prx, pry, ramp=pramp, seed=pcx)
    # Toxic glowing flowers & terracotta pots inside the glass
    for fx, fy, fcol in (
        (16, 62, c("pink", 4)), (21, 65, c("red", 4)), (30, 60, c("yellow", 4)),
        (35, 64, c("pink", 3)), (78, 61, c("red", 4)), (84, 64, c("pink", 4)), (93, 63, c("red", 3)),
    ):
        cv.rect(fx, fy, fx + 2, fy + 2, fcol)
    for pot_x in (16, 30, 79, 92):
        cv.rect(pot_x, 71, pot_x + 5, 75, c("rooftile", 3))

    # Semi-reflective glass streaks & cast-iron pointed-arch mullions over front bays
    for bx in range(8, 105, 12):
        cv.vline(bx, 49, 76, c("steel", 1))
        cv.vline(bx + 1, 49, 76, c("steel", 3))
        if bx < 100 and not (44 <= bx <= 68):
            # Gothic arch transom in each bay
            cv.hline(bx + 2, bx + 12, 55, c("steel", 2))
            cv.px(bx + 3, 52, c("steel", 2))
            cv.px(bx + 10, 52, c("steel", 2))
            # Diagonal glass specular highlight
            for d in range(5):
                cv.px(bx + 3 + d, 57 + d, c("glass", 5))
                cv.px(bx + 4 + d, 57 + d, c("glass", 4))

    # Broken Front Window Pane at right bay (x=82..90, y=57..68) with vine spilling over sill!
    cv.rect(83, 58, 90, 66, c("ink", 0))
    cv.vline(83, 56, 60, c("glass", 6))
    cv.vline(89, 57, 61, c("glass", 6))
    cv.hline(84, 88, 66, c("glass", 5))
    for vy in range(62, 81):
        vx = 86 + ((vy % 3) - 1)
        cv.rect(vx, vy, vx + 3, vy + 2, c("foliage", 3 if vy % 2 else 2))
    cv.px(87, 77, c("pink", 4))

    # 3. Weathered Stone Knee-Wall Dado (y=75..90)
    ashlar_wall(cv, 8, 75, 104, 90, ramp="pavement", mortar_i=0, dark_i=2, mid_i=3, hi_i=4, row_h=4, block_w=9)
    cv.hline(7, 105, 75, c("stone", 4))
    cv.hline(7, 105, 89, c("kuro", 0))
    # Damp moss at stone base
    cv.rect(12, 86, 20, 89, c("moss", 2))
    cv.rect(85, 85, 94, 89, c("moss", 2))

    # 4. Central Arched Cast-Iron & Glass Conservatory Double Entrance (x=42..70, y=42..91)
    draw_gable_triangle(
        cv,
        cx=56,
        y_peak=38,
        y_base=50,
        half_w=15,
        wall_fn=lambda xa, ya, xb, yb: cv.rect(xa, ya, xb, yb, c("glass", 4)),
        coping_ramp="steel",
        ridge_north_y=33,
        roof_ramp="steel",
    )
    cv.outline_box(43, 50, 69, 90, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    # Glazed double iron doors
    for side_x in (46, 57):
        cv.outline_box(side_x, 53, side_x + 9, 88, c("glass", 2), c("steel", 1), hi=c("glass", 5))
        cv.rect(side_x + 1, 75, side_x + 8, 87, c("steel", 2))
        # Interior vine visible behind left door glass
        cv.foliage_mound(side_x + 4, 66, 3, 5, ramp="foliage", seed=side_x)
    cv.vline(56, 50, 90, c("kuro", 0))
    cv.px(54, 74, c("yellow", 4))
    cv.px(58, 74, c("yellow", 4))
    # Stone threshold step
    cv.rect(38, 89, 74, 93, c("stone", 3))
    cv.hline(38, 74, 89, c("stone", 5))
    cv.hline(38, 74, 92, c("kuro", 0))

    cv.drop_shadow(8, 91, 107, 95, c("asphalt", 0))
    cv.drop_shadow(104, 48, 108, 93, c("asphalt", 0))
    return cv


def build_caretaker_lodge() -> Canvas:
    """gm-w12-caretaker-lodge (5x6 = 80x96): 묘지기 석조 오두막."""
    cv = Canvas(5, 6)

    # 1. Steep 3/4 Dark-Wood & Weathered Slate Shingle Roof (x=6..74, y=18..50)
    for dy in range(32):
        y = 18 + dy
        inset = max(0, (28 - dy) // 3)
        slate_slope(cv, 6 + inset, y, 74 - inset, y + 1, ramp="kuro", dark_i=1, mid_i=2, hi_i=4, roof_y0=18, roof_y1=50)
    # Ridge timber beam & mossy patches on damp eaves
    cv.hline(15, 65, 17, c("darkwood", 4))
    cv.hline(15, 65, 18, c("darkwood", 2))
    for mx, my in ((10, 44), (11, 45), (50, 43), (64, 45)):
        cv.rect(mx, my, mx + 5, my + 3, c("moss", 2))
        cv.px(mx + 1, my, c("moss", 3))

    # 2. Fieldstone Chimney Stack rising through right roof slope (x=54..65, y=12..34) + Curling Night Smoke!
    ashlar_wall(cv, 54, 14, 65, 34, ramp="stone", mortar_i=1, dark_i=2, mid_i=3, hi_i=4, row_h=4, block_w=6)
    cv.hline(53, 66, 34, c("kuro", 0))  # lead flashing at roof intersection
    cv.outline_box(53, 12, 66, 15, c("stone", 4), c("kuro", 0), hi=c("stone", 5))
    cv.rect(57, 9, 62, 13, c("rooftile", 2))
    cv.hline(57, 62, 9, c("rooftile", 4))
    smoke_puffs = [
        (59, 7, 3, 2, c("ibushi", 4)),
        (61, 5, 4, 2, c("ibushi", 5)),
        (64, 3, 5, 2, c("coolwhite", 2)),
        (68, 2, 4, 2, c("ibushi", 4)),
    ]
    for sx, sy, sw, sh, scol in smoke_puffs:
        cv.rect(sx, sy, sx + sw, sy + sh, scol)
        cv.px(sx + 1, sy - 1, c("ibushi", 6) if sy <= 4 else scol)

    # 3. Rubble-Stone Cottage Walls (x=8..72, y=48..90) + Dark-Timber Corner Posts
    ashlar_wall(cv, 8, 48, 72, 90, ramp="flagstone", mortar_i=0, dark_i=1, mid_i=2, hi_i=3, row_h=5, block_w=9)
    # Dark-timber structural posts
    for tx in (8, 44, 69):
        cv.rect(tx, 48, tx + 3, 90, c("darkwood", 2))
        cv.vline(tx, 48, 90, c("darkwood", 4))
    # Heavy stone foundation
    ashlar_wall(cv, 7, 83, 73, 90, ramp="pavement", mortar_i=0, dark_i=1, mid_i=2, hi_i=3, row_h=4, block_w=10)
    cv.hline(7, 73, 89, c("kuro", 0))

    # 4. Prominent Dark-Timber Front Gable (cx=27, y_peak=22..50) with north-receding ridge to y=18!
    draw_gable_triangle(
        cv,
        cx=27,
        y_peak=22,
        y_base=50,
        half_w=19,
        wall_fn=lambda xa, ya, xb, yb: ashlar_wall(cv, xa, ya, xb, yb, ramp="stone", mortar_i=1, dark_i=2, mid_i=3, hi_i=4),
        coping_ramp="darkwood",
        ridge_north_y=18,
        roof_ramp="kuro",
    )
    # Exposed dark-oak king-post truss & collar beam inside gable!
    cv.hline(12, 43, 45, c("darkwood", 2))
    cv.hline(12, 43, 46, c("darkwood", 1))
    cv.hline(18, 37, 35, c("darkwood", 2))
    cv.vline(27, 25, 45, c("darkwood", 2))
    # Small diamond-pane attic window in gable
    cv.outline_box(24, 37, 31, 44, c("orange", 3), c("darkwood", 1))
    cv.rect(26, 39, 29, 42, c("yellow", 4))

    # 5. Warmly Lit Cottage Casement Window with Wooden Shutters (x=14..38, y=57..76)
    # Left & right crooked darkwood shutters
    cv.outline_box(13, 57, 19, 76, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 3))
    cv.outline_box(35, 57, 41, 76, c("darkwood", 2), c("darkwood", 0), hi=c("darkwood", 4))
    # Glowing mullioned window
    cv.outline_box(19, 57, 35, 76, c("orange", 4), c("darkwood", 1), hi=c("yellow", 5))
    cv.rect(22, 61, 32, 73, c("yellow", 5))
    cv.vline(27, 58, 75, c("darkwood", 1))
    cv.hline(20, 34, 66, c("darkwood", 1))
    # Stone window sill
    cv.rect(17, 76, 37, 79, c("stone", 4))
    cv.hline(17, 37, 78, c("kuro", 0))

    # 6. Lantern Entrance Porch on Right Wing (x=44..72, y=49..92)
    # 3/4 Lean-to timber porch canopy (y=48..58)
    slate_slope(cv, 43, 48, 73, 57, ramp="darkwood", dark_i=1, mid_i=3, hi_i=4, fishscale=False)
    cv.hline(43, 73, 57, c("darkwood", 0))
    # Porch timber posts
    cv.rect(45, 57, 48, 89, c("darkwood", 3))
    cv.vline(45, 57, 89, c("wood", 4))
    cv.rect(68, 57, 71, 89, c("darkwood", 2))
    # Heavy Oak Plank Door (x=52..65, y=60..88)
    cv.outline_box(51, 59, 66, 89, c("wood", 2), c("darkwood", 0), hi=c("wood", 4))
    for vx in (55, 59, 62):
        cv.vline(vx, 60, 88, c("darkwood", 2))
    cv.hline(52, 64, 65, c("steel", 2))
    cv.hline(52, 64, 80, c("steel", 2))
    cv.px(63, 73, c("yellow", 4))
    # Glowing Hanging Porch Lantern (x=48, y=62) + Warm Light Spill!
    wall_lantern(cv, 48, 63)
    cv.vline(47, 60, 67, c("orange", 4))  # warm amber light on timber post!
    # Gravekeeper's iron shovel leaning against right post + stacked firewood
    cv.vline(67, 68, 85, c("wood", 4))
    cv.rect(66, 84, 70, 89, c("steel", 3))
    cv.hline(66, 70, 84, c("steel", 5))
    # Porch stone steps
    cv.rect(44, 88, 70, 91, c("stone", 4))
    cv.rect(42, 90, 72, 93, c("stone", 3))
    cv.hline(42, 72, 92, c("kuro", 0))

    cv.drop_shadow(8, 91, 75, 95, c("asphalt", 0))
    cv.drop_shadow(72, 50, 76, 93, c("asphalt", 0))
    return cv


def build_wrought_iron_gate() -> Canvas:
    """gm-w12-wrought-iron-gate (6x4 = 96x64): 대저택 정문 주철 창살 아치 대문과 가고일 석기둥 한 쌍."""
    cv = Canvas(6, 4)

    # 1. Twin Monumental Stone Gate Piers (left x=4..24, right x=72..92, y=19..60)
    for idx, px0 in enumerate((4, 72)):
        pcx = px0 + 10
        # 3/4 Beveled Stone Pier Cap (y=19..25)
        cv.outline_box(px0 - 1, 19, px0 + 21, 25, c("stone", 4), c("kuro", 0), hi=c("stone", 6))
        cv.rect(px0 + 1, 17, px0 + 19, 20, c("stone", 5))
        # Ashlar shaft (y=25..54)
        ashlar_wall(cv, px0, 25, px0 + 20, 54, ramp="pavement", mortar_i=0, dark_i=2, mid_i=3, hi_i=4, row_h=5, block_w=10)
        # Recessed carved gothic panel on front of pier
        cv.outline_box(px0 + 4, 29, px0 + 16, 50, c("pavement", 1), c("kuro", 0), hi=c("stone", 3))
        cv.vline(pcx, 32, 47, c("stone", 3))
        cv.hline(px0 + 7, px0 + 13, 37, c("stone", 3))
        # Heavy stepped stone plinth (y=54..60)
        cv.outline_box(px0 - 2, 54, px0 + 22, 60, c("stone", 3), c("kuro", 0), hi=c("stone", 5))
        # Perched Stone Gargoyle atop each pier (facing inward toward gate!)
        gargoyle_statue(cv, pcx, 17, facing=(1 if idx == 0 else -1))

    # Mounted wrought-iron gate lanterns on inner pier faces
    wall_lantern(cv, 26, 33)
    wall_lantern(cv, 70, 33)

    # 2. Soaring Wrought-Iron Arch Overthrow & Double Spear Gates (x=24..72, y=6..59)
    # Arched top rail + double scroll arch (`y_arch(x)`)
    for x in range(24, 72):
        t = (x - 47.5) / 24.0
        y_arch = int(round(10 + (t * t) * 14))
        cv.px(x, y_arch, c("steel", 4 if x < 48 else 3))
        cv.px(x, y_arch + 1, c("kuro", 0))
        cv.px(x, y_arch + 5, c("kuro", 1))
        # Scrollwork filigree bars between upper & lower arch curves
        if (x - 24) % 4 == 2:
            cv.vline(x, y_arch + 2, y_arch + 5, c("steel", 2))
        # Spear finials along top of arch!
        if (x - 24) % 6 == 3:
            cv.vline(x, y_arch - 3, y_arch, c("kuro", 1))
            cv.px(x, y_arch - 4, c("yellow", 4))

    # Central Gothic Crest Medallion at top of arch (cx=48, y=3..16)
    cv.outline_box(44, 7, 52, 16, c("kuro", 1), c("kuro", 0), hi=c("steel", 4))
    cv.rect(46, 9, 50, 14, c("red", 3))
    cv.px(48, 11, c("yellow", 4))
    cv.vline(48, 2, 7, c("steel", 4))
    cv.hline(46, 51, 4, c("steel", 3))
    cv.px(48, 2, c("yellow", 5))

    # Horizontal wrought-iron lock rails across double gates (y=26..28, y=43..45, y=56..58)
    for ry in (26, 43, 56):
        cv.hline(24, 72, ry, c("steel", 3))
        cv.hline(24, 72, ry + 1, c("kuro", 0))

    # Crisp Vertical Wrought-Iron Spear Pickets (transparent gaps between bars -> binary alpha!)
    for bx in range(27, 71, 4):
        t = (bx - 47.5) / 24.0
        y_top = int(round(15 + (t * t) * 11))
        cv.vline(bx, y_top, 58, c("kuro", 0))
        cv.vline(bx - 1, y_top + 2, 58, c("steel", 2 if bx > 48 else 3))
        # Decorative ring collars between lower rails
        if bx + 2 < 71:
            cv.px(bx + 1, 50, c("kuro", 1))
            cv.px(bx + 2, 50, c("kuro", 1))
    # Central meeting stile & ornate lock-box (x=47..50, y=16..59)
    cv.rect(47, 16, 49, 59, c("kuro", 0))
    cv.outline_box(45, 38, 51, 44, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    cv.px(48, 41, c("yellow", 4))

    # Ground contact shadows under piers & iron gate
    cv.drop_shadow(3, 60, 26, 63, c("asphalt", 0))
    cv.drop_shadow(71, 60, 94, 63, c("asphalt", 0))
    for bx in range(26, 71, 4):
        cv.drop_shadow(bx - 1, 59, bx + 2, 61, c("asphalt", 0))
    return cv


def build_stone_iron_fence_h() -> Canvas:
    """gm-w12-stone-iron-fence-h (4x2 = 64x32): 석조 기단 위 뾰족 주철 창살 가로 담장."""
    cv = Canvas(4, 2)

    # 1. 3/4 Stone Plinth Base Wall spanning full width x=0..64 (horizontally tileable!)
    # Top 3/4 stone coping slab (y=18..22)
    cv.rect(0, 18, 64, 21, c("stone", 4))
    cv.hline(0, 64, 18, c("stone", 5))
    cv.hline(0, 64, 21, c("kuro", 0))
    # Ashlar plinth courses (y=22..29)
    ashlar_wall(cv, 0, 22, 64, 29, ramp="pavement", mortar_i=0, dark_i=2, mid_i=3, hi_i=4, row_h=4, block_w=8)
    cv.hline(0, 64, 29, c("kuro", 0))
    # Damp moss touches on lower stone plinth
    cv.rect(11, 26, 16, 29, c("moss", 2))
    cv.rect(45, 27, 50, 29, c("moss", 2))

    # 2. Horizontal Wrought-Iron Fence Rails (x=0..64, y=8..10 and y=15..17)
    for ry in (8, 16):
        cv.hline(0, 64, ry, c("steel", 3))
        cv.hline(0, 64, ry + 1, c("kuro", 0))

    # 3. Spiked Wrought-Iron Spear Pickets every 4px (alternating tall & medium spears)
    for idx, bx in enumerate(range(6, 60, 4)):
        if 27 <= bx <= 36:
            continue
        tall = (idx % 2 == 0)
        y_tip = 2 if tall else 5
        cv.vline(bx, y_tip + 2, 18, c("kuro", 0))
        cv.vline(bx - 1, y_tip + 3, 18, c("steel", 3))
        # Fleur-de-lis / spearhead tip
        cv.px(bx, y_tip, c("yellow", 4) if tall else c("steel", 4))
        cv.px(bx - 1, y_tip + 1, c("steel", 4))
        cv.px(bx, y_tip + 1, c("steel", 3))
        cv.px(bx + 1, y_tip + 2, c("kuro", 1))
        # Gothic ring ornament between rails (y=11..14)
        if idx % 2 == 0 and bx + 3 < 60 and not (25 <= bx + 2 <= 37):
            cv.px(bx + 1, 12, c("kuro", 1))
            cv.px(bx + 2, 12, c("steel", 2))
            cv.px(bx + 1, 13, c("steel", 2))
            cv.px(bx + 2, 13, c("kuro", 1))

    # 4. Seamless Stone Fence Piers:
    #    - Split seam pier at x=0..5 and x=59..64 (forms a 10px pier across tile seam!)
    #    - Center pier at x=27..37 (10px wide)
    def draw_pier_slice(xa: int, xb: int, cap_center: int) -> None:
        ashlar_wall(cv, xa, 8, xb, 29, ramp="stone", mortar_i=1, dark_i=2, mid_i=3, hi_i=4, row_h=5, block_w=8)
        cv.hline(xa, xb, 29, c("kuro", 0))
        # 3/4 Pyramid Stone Cap (y=4..9)
        cv.rect(xa, 6, xb, 9, c("stone", 4))
        cv.hline(xa, xb, 6, c("stone", 5))
        cv.hline(xa, xb, 9, c("kuro", 0))
        for x in range(xa, xb):
            if abs(x - cap_center) <= 3:
                cv.px(x, 5, c("stone", 5))
            if abs(x - cap_center) <= 1:
                cv.px(x, 4, c("stone", 6))
                cv.px(x, 3, c("kuro", 1))

    draw_pier_slice(0, 5, 0)
    draw_pier_slice(59, 64, 64)
    draw_pier_slice(27, 37, 32)
    cv.vline(27, 6, 29, c("stone", 5))
    cv.vline(36, 6, 29, c("pavement", 1))

    # 5. Ground contact shadow along bottom
    cv.drop_shadow(0, 30, 64, 32, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# Strict Per-Terrain Verification & 3x Preview Sheet Generation
# ---------------------------------------------------------------------------

def render_preview_3x(built_items: list[dict], out_path: Path) -> None:
    """Render all 12 sprites at 3x NEAREST onto a dark gothic checkerboard QA canvas."""
    scale = 3
    pad = 24
    label_h = 20
    cols = 4
    scaled: list[tuple[str, Image.Image]] = []
    for it in built_items:
        im = it["canvas"].im
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        scaled.append((f"{it['id']} ({it['w']}x{it['h']})", up))

    rows: list[list[tuple[str, Image.Image]]] = [
        scaled[i : i + cols] for i in range(0, len(scaled), cols)
    ]
    row_heights = [max(im.height for _, im in r) + label_h + pad for r in rows]
    col_widths = [0] * cols
    for r in rows:
        for ci, (_, im) in enumerate(r):
            col_widths[ci] = max(col_widths[ci], im.width + pad)

    total_w = sum(col_widths) + pad
    total_h = sum(row_heights) + pad
    sheet = Image.new("RGBA", (total_w, total_h), (28, 26, 38, 255))
    draw = ImageDraw.Draw(sheet)

    y_cur = pad
    for r, rh in zip(rows, row_heights):
        x_cur = pad
        for ci, (lbl, im) in enumerate(r):
            cw = col_widths[ci]
            # Subtle checker backdrop behind sprite so alpha edges are clearly visible
            bx0 = x_cur + (cw - pad - im.width) // 2
            by0 = y_cur + label_h
            for cy in range(0, im.height, 12):
                for cx in range(0, im.width, 12):
                    chk = (42, 40, 54, 255) if ((cx // 12 + cy // 12) % 2 == 0) else (34, 32, 44, 255)
                    draw.rectangle(
                        [bx0 + cx, by0 + cy, min(bx0 + im.width - 1, bx0 + cx + 11), min(by0 + im.height - 1, by0 + cy + 11)],
                        fill=chk,
                    )
            sheet.alpha_composite(im, (bx0, by0))
            draw.text((x_cur, y_cur + 2), lbl, fill=(224, 220, 232, 255))
            x_cur += cw
        y_cur += rh

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"[w04] Saved 3x QA preview -> {out_path} ({sheet.width}x{sheet.height})")


def main() -> None:
    items = [
        {
            "id": "gm-w12-ter-cobble-dark",
            "name": "젖은 밤안개 성채 판석 바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["gothic-manor", "terrain", "cobble", "stone", "dark"],
            "description": "젖은 밤안개가 내려앉은 8px 엇갈림 고딕 성채 판석 바닥",
            "canvas": build_ter_cobble_dark(),
        },
        {
            "id": "gm-w12-ter-graveyard-soil",
            "name": "묘지 다진 흙바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["gothic-manor", "terrain", "soil", "graveyard", "earth"],
            "description": "묘지 산책로와 봉분 주변의 습기 어린 다진 흙바닥",
            "canvas": build_ter_graveyard_soil(),
        },
        {
            "id": "gm-w12-ter-dead-lawn",
            "name": "시든 저택 잔디밭",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["gothic-manor", "terrain", "lawn", "grass", "withered"],
            "description": "황록색 이끼와 시든 풀포기가 엉킨 고딕 대저택 잔디밭",
            "canvas": build_ter_dead_lawn(),
        },
        {
            "id": "gm-w12-ter-manor-parquet",
            "name": "대저택 고목 헤링본 마루",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["gothic-manor", "terrain", "floor", "parquet", "wood", "indoor"],
            "description": "대저택 복도와 홀에 깔린 짙은 호두나무 헤링본 원목 마루",
            "canvas": build_ter_manor_parquet(),
        },
        {
            "id": "gm-w12-manor-main-wing",
            "name": "폭풍의 고딕 대저택 본관",
            "type": "building",
            "w": 10,
            "h": 8,
            "tags": ["gothic-manor", "building", "manor", "mansion", "exterior"],
            "description": "청회색 슬레이트 첨탑 지붕과 장미창, 촛불 비치는 아치창과 쌍문 현관 포치를 갖춘 고딕 대저택 본관",
            "canvas": build_manor_main_wing(),
        },
        {
            "id": "gm-w12-crimson-chapel",
            "name": "핏빛 스테인드글라스 고딕 예배당",
            "type": "building",
            "w": 8,
            "h": 9,
            "tags": ["gothic-manor", "building", "chapel", "church", "stained-glass"],
            "description": "종탑 첨탑과 단차 석조 버트레스 기둥, 진홍·청색 장미 스테인드글라스와 아치 정문이 선명한 고딕 예배당",
            "canvas": build_crimson_chapel(),
        },
        {
            "id": "gm-w12-clock-belltower",
            "name": "자정 괘종 종탑 별관",
            "type": "building",
            "w": 5,
            "h": 9,
            "tags": ["gothic-manor", "building", "clocktower", "belltower", "gargoyle"],
            "description": "자정을 가리키는 로마 숫자 발광 시계판과 가고일 처마, 검푸른 뾰족 첨탑 지붕의 종탑 별관",
            "canvas": build_clock_belltower(),
        },
        {
            "id": "gm-w12-family-mausoleum",
            "name": "귀족 가문 석조 영묘 납골당",
            "type": "building",
            "w": 5,
            "h": 6,
            "tags": ["gothic-manor", "building", "mausoleum", "crypt", "graveyard"],
            "description": "석관 지붕과 날개 해골 부조 박공, 쇠창살 석문을 갖춘 귀족 가문 석조 영묘",
            "canvas": build_family_mausoleum(),
        },
        {
            "id": "gm-w12-conservatory-glass",
            "name": "독초가 자라는 깨진 유리 온실 별채",
            "type": "building",
            "w": 7,
            "h": 6,
            "tags": ["gothic-manor", "building", "conservatory", "greenhouse", "glass"],
            "description": "주철 아치 격자 지붕의 깨진 유리창 사이로 맹독성 덩굴과 독초가 삐져나온 고딕 온실 별채",
            "canvas": build_conservatory_glass(),
        },
        {
            "id": "gm-w12-caretaker-lodge",
            "name": "묘지기 석조 오두막",
            "type": "building",
            "w": 5,
            "h": 6,
            "tags": ["gothic-manor", "building", "cottage", "lodge", "caretaker"],
            "description": "밤연기 피어오르는 돌굴뚝과 어두운 목조 박공, 따뜻한 랜턴 현관을 지닌 묘지기 석조 오두막",
            "canvas": build_caretaker_lodge(),
        },
        {
            "id": "gm-w12-wrought-iron-gate",
            "name": "대저택 정문 주철 아치 대문과 가고일 석기둥",
            "type": "structure",
            "w": 6,
            "h": 4,
            "tags": ["gothic-manor", "structure", "gate", "iron", "gargoyle"],
            "description": "가고일 석조 조각상이 내려다보는 한 쌍의 교각과 뾰족 주철 창살 아치 정문",
            "canvas": build_wrought_iron_gate(),
        },
        {
            "id": "gm-w12-stone-iron-fence-h",
            "name": "석조 기단 위 뾰족 주철 창살 가로 담장",
            "type": "structure",
            "w": 4,
            "h": 2,
            "tags": ["gothic-manor", "structure", "fence", "wall", "iron"],
            "description": "좌우 연속 배치가 가능한 3/4 석조 기단과 뾰족 창살 주철 가로 담장",
            "canvas": build_stone_iron_fence_h(),
        },
    ]

    verify_and_publish("w04", "gothic-manor", items)

    # Extra strict per-terrain assertions matching W04 brief caps
    pieces_dir = ROOT / "tiledata" / "gothic-manor" / "ogv2-w12" / "pieces"
    strict_caps = {
        "gm-w12-ter-cobble-dark": (14.4, 2.6, {c("tarmac", i)[:3] for i in range(1, 5)}),
        "gm-w12-ter-graveyard-soil": (13.0, 2.6, {c("earth", i)[:3] for i in range(0, 4)}),
        "gm-w12-ter-dead-lawn": (11.0, 3.2, {c("lawn", 2)[:3], c("lawn", 3)[:3], c("lawn", 4)[:3], c("moss", 3)[:3]}),
        "gm-w12-ter-manor-parquet": (
            16.8,
            3.2,
            {c("darkwood", 3)[:3], c("darkwood", 4)[:3], c("darkwood", 5)[:3], c("wood", 2)[:3], c("wood", 3)[:3], c("wood", 4)[:3]},
        ),
    }
    for tid, (max_dl, max_adj, sub_pal) in strict_caps.items():
        rep = verify_sprite(
            pieces_dir / f"{tid}.png",
            sub_pal,
            forbid_pure_black=True,
            max_oklab_dl=max_dl,
            max_adj_dl=max_adj,
        )
        assert rep.ok, f"Strict terrain check failed for {tid}: {rep.errors}"
        print(f"  [strict-ok] {tid}: dL={rep.oklab_dl_span:.2f}<={max_dl}, adj={rep.adj_oklab_dl:.2f}<={max_adj}, colors={rep.unique_colors}")

    render_preview_3x(items, Path("/tmp/preview_w04.png"))


if __name__ == "__main__":
    main()
