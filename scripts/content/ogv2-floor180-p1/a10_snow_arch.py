#!/usr/bin/env python3
"""Worker A10 — `snow-north` Nordic / Frostlands / Alpine Architecture & Floors (19 pieces).

Part A: 3 toroidal-seamless 4x4 (64x64px) low-contrast floors (`type="terrain"`, `place="ground"`)
        passing `--max-oklab-dl 20.0 --max-adj-dl 3.2` with 100% opacity.
Part B: 10 authentic 3/4 top-down Nordic / Frostland / Alpine buildings (`type="building"`).
Part C: 6 fortification & bridge structures (`type="structure"`).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from _pal import TRANSPARENT, Canvas, c, verify_and_publish  # noqa: E402


# ==============================================================================
#SHARED PIXEL SCULPTING & TOROIDAL HELPERS
# ==============================================================================


def _h2(x: int, y: int, seed: int = 17) -> int:
    """Deterministic integer hash for repeatable organic pixel placement."""
    v = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    v = ((v >> 13) ^ v) * 1274126177
    return (v ^ (v >> 16)) & 0xFFFF


def _line(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    col: tuple[int, int, int, int],
    thick: int = 1,
) -> None:
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        x = round(x0 + (x1 - x0) * i / steps)
        y = round(y0 + (y1 - y0) * i / steps)
        if thick <= 1:
            cv.px(x, y, col)
        else:
            r0 = -(thick // 2)
            cv.rect(x + r0, y + r0, x + r0 + thick, y + r0 + thick, col)


def _poly_fill(cv: Canvas, pts: list[tuple[float, float]], col: tuple[int, int, int, int]) -> None:
    ys = [p[1] for p in pts]
    y_min = max(0, int(math.floor(min(ys))))
    y_max = min(cv.h - 1, int(math.ceil(max(ys))))
    n = len(pts)
    for y in range(y_min, y_max + 1):
        py = y + 0.5
        xs: list[float] = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= py < y2) or (y2 <= py < y1):
                xs.append(x1 + (py - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            xa = max(0, int(math.ceil(xs[k] - 0.5)))
            xb = min(cv.w, int(math.floor(xs[k + 1] + 0.5)) + 1)
            for x in range(xa, xb):
                cv.px(x, y, col)


def draw_icicles(cv: Canvas, x0: int, x1: int, y_eave: int, max_len: int = 5, seed: int = 7) -> None:
    """Crisp crystalline icicles hanging along an eave line."""
    for x in range(x0, x1):
        h = _h2(x, y_eave, seed)
        if (x - x0) % 3 == 0:
            ln = 2 + (h % max(2, max_len - 1))
        elif (x - x0) % 3 == 1 and (h % 3 == 0):
            ln = 1 + (h % 2)
        else:
            ln = 1 if (h % 2 == 0) else 0
        for dy in range(ln):
            if dy == 0:
                col = c("white", 6)
            elif dy == ln - 1 and ln >= 3:
                col = c("glass", 5)
            elif dy % 2 == 1:
                col = c("glass", 6)
            else:
                col = c("coolwhite", 4)
            cv.px(x, y_eave + dy, col)


def draw_dragon_prow(cv: Canvas, cx: int, cy: int, side: int = -1, ramp: str = "wood") -> None:
    """Carved Norse dragon-head gable finial curving outward (`side` = -1 left, +1 right)."""
    # Neck rising diagonally outward
    for i in range(6):
        nx = cx + side * (i * 4 // 5)
        ny = cy - i
        cv.px(nx, ny, c("darkwood", 0))
        cv.px(nx - side, ny, c(ramp, 4 if i < 4 else 5))
        cv.px(nx, ny + 1, c(ramp, 2))
    # Snout & open jaw + crest horn
    hx = cx + side * 5
    hy = cy - 6
    cv.rect(min(hx, hx + side * 2), hy, max(hx, hx + side * 2) + 1, hy + 2, c(ramp, 5))
    cv.px(hx + side * 2, hy, c(ramp, 6))
    cv.px(hx + side * 2, hy + 2, c(ramp, 3))  # lower jaw
    cv.px(hx, hy - 1, c("darkwood", 1))
    # Curved crest horn pointing back inward-up
    cv.px(hx - side, hy - 1, c(ramp, 5))
    cv.px(hx - side * 2, hy - 2, c("white", 5))  # snow-dusted tip
    cv.px(hx, hy + 1, c("yellow", 4))  # carved amber eye


def draw_snow_roof_trapezoid(
    cv: Canvas,
    top_y: int,
    bot_y: int,
    top_x0: int,
    top_x1: int,
    bot_x0: int,
    bot_x1: int,
    shingle_ramp: str = "darkwood",
    snow_ratio: float = 0.80,
    seed: int = 11,
) -> None:
    """3/4 pitched Nordic gable roof: flared timber bargeboards, stave shingles, sculpted snow pillows."""
    rh = max(1, bot_y - top_y)
    # 1. Underlying steep timber/slate shingle slope
    for y in range(top_y, bot_y):
        t = (y - top_y) / max(1, rh - 1)
        lx = round(top_x0 + (bot_x0 - top_x0) * t)
        rx = round(top_x1 + (bot_x1 - top_x1) * t)
        ry = (y - top_y) % 4
        row_i = (y - top_y) // 4
        off = 3 if (row_i % 2) else 0
        for x in range(lx, rx):
            if x in (lx, rx - 1):
                cv.px(x, y, c("darkwood", 0))
            elif x in (lx + 1, rx - 2):
                cv.px(x, y, c("wood", 4 if x == lx + 1 else 2))
            else:
                if ry == 3:
                    cv.px(x, y, c(shingle_ramp, 1))
                elif (x + off) % 6 == 0:
                    cv.px(x, y, c(shingle_ramp, 2))
                elif ry == 0:
                    cv.px(x, y, c(shingle_ramp, 4))
                else:
                    cv.px(x, y, c(shingle_ramp, 3))

    # 2. Thick undulating snow blanket draped over roof with scalloped eave lip
    for x in range(bot_x0 + 2, bot_x1 - 2):
        # Compute local top/bottom of roof at column x
        wave = int(1.6 * math.sin((x + seed * 3) * 0.35) + 1.0 * math.cos((x - seed) * 0.19))
        snow_bot = bot_y - 2 + max(-2, min(1, wave))
        for y in range(top_y + 2, min(bot_y, snow_bot)):
            t = (y - top_y) / max(1, rh - 1)
            lx = round(top_x0 + (bot_x0 - top_x0) * t) + 2
            rx = round(top_x1 + (bot_x1 - top_x1) * t) - 2
            if x < lx or x >= rx:
                continue
            # Occasional exposed shingle patch peeking through lower snow
            patch_h = _h2(x // 5, y // 3, seed + 5)
            if t > snow_ratio and (patch_h % 7 == 0):
                continue

            dy_from_bot = snow_bot - 1 - y
            pillow = (y - top_y) % 6
            drift_wave = int(1.2 * math.sin(x * 0.28 + (y // 6) * 1.7))
            if dy_from_bot == 0:
                col = c("coolwhite", 2)
            elif dy_from_bot == 1:
                col = c("coolwhite", 3)
            elif y <= top_y + 4:
                col = c("white", 6 if (x + y) % 3 != 0 else 5)
            elif (pillow + drift_wave) % 6 == 0:
                col = c("coolwhite", 3)
            elif (pillow + drift_wave) % 6 in (1, 2) and x < (lx + rx) // 2 + 8:
                col = c("white", 6 if pillow == 1 else 5)
            elif x > rx - 6:
                col = c("coolwhite", 3 if dy_from_bot < 4 else 4)
            else:
                col = c("white", 4 if (x // 4 + y // 3) % 3 == 0 else 5)
            cv.px(x, y, col)

    # 3. Ridge beam & snow crest
    cv.hline(top_x0, top_x1, top_y, c("darkwood", 0))
    cv.hline(top_x0 + 1, top_x1 - 1, top_y + 1, c("wood", 3))
    for x in range(top_x0 + 2, top_x1 - 2):
        if _h2(x, top_y, seed + 9) % 4 != 0:
            cv.px(x, top_y + 1, c("white", 6))
            cv.px(x, top_y + 2, c("white", 5))

    # 4. Eave fascia shadow bar
    cv.hline(bot_x0, bot_x1, bot_y - 1, c("darkwood", 0))


def draw_log_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "wood",
    accent_ramp: str = "cedar",
    notch_corners: bool = True,
) -> None:
    """Horizontal round-log cabin wall with 4px courses and saddle-notched corner log ends."""
    for y in range(y0, y1):
        ry = (y - y0) % 4
        log_i = (y - y0) // 4
        for x in range(x0, x1):
            if x in (x0, x1 - 1):
                cv.px(x, y, c("darkwood", 0))
                continue
            grain = _h2(x // 6, log_i, 31) % 5
            if ry == 0:
                col = c(accent_ramp, 4 if grain != 0 else 3)
            elif ry == 1:
                col = c(accent_ramp, 3) if grain < 2 else c(ramp, 4)
            elif ry == 2:
                col = c(ramp, 3 if grain != 1 else 4)
            else:
                col = c("darkwood", 1 if (x + log_i) % 4 != 0 else 2)
            # Subtle under-eave shadow on top 2 rows
            if y - y0 < 2:
                col = c("darkwood", 1 if y == y0 else 2)
            cv.px(x, y, col)

    if notch_corners:
        for log_y in range(y0 + 1, y1 - 3, 4):
            for cx in (x0 + 1, x1 - 5):
                cv.rect(cx, log_y, cx + 4, log_y + 3, c("darkwood", 1))
                cv.rect(cx + 1, log_y, cx + 3, log_y + 2, c(accent_ramp, 5))
                cv.px(cx + 1, log_y + 1, c(ramp, 3))


def draw_stone_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "stone",
    frosted: bool = True,
    seed: int = 41,
) -> None:
    """Dressed Nordic granite block masonry with top-left frost bevels."""
    for y in range(y0, y1):
        ry = (y - y0) % 5
        row_i = (y - y0) // 5
        off = 5 if (row_i % 2 == 1) else 0
        for x in range(x0, x1):
            if x in (x0, x1 - 1):
                cv.px(x, y, c("ink", 0))
                continue
            bx = (x - x0 + off) // 9
            rx = (x - x0 + off) % 9
            h = _h2(bx, row_i, seed)
            if ry == 4 or rx == 0:
                col = c(ramp, 1)
            elif ry == 0 and rx in range(1, 8):
                col = c("coolwhite", 3) if (frosted and h % 4 == 0) else c(ramp, 5)
            else:
                tone = 3 + (1 if h % 3 == 0 else (-1 if h % 5 == 0 else 0))
                col = c(ramp, tone)
            if y == y0:
                col = c(ramp, 1)
            cv.px(x, y, col)


def draw_stave_wall(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Vertical tarred Norwegian stave planks with carved corner posts."""
    for y in range(y0, y1):
        for x in range(x0, x1):
            if x in (x0, x1 - 1) or y in (y0, y1 - 1):
                cv.px(x, y, c("darkwood", 0))
            elif x in (x0 + 1, x0 + 2, x1 - 3, x1 - 2):
                # Heavy corner stave columns
                cv.px(x, y, c("wood", 4 if x in (x0 + 1, x1 - 3) else 2))
            else:
                px_mod = (x - x0) % 4
                if px_mod == 0:
                    cv.px(x, y, c("darkwood", 1))
                elif px_mod == 1:
                    cv.px(x, y, c("wood", 3 if (y + x) % 7 != 0 else 4))
                else:
                    cv.px(x, y, c("darkwood", 3 if px_mod == 2 else 2))
        if y == y0 + 1:
            cv.hline(x0 + 1, x1 - 1, y, c("darkwood", 1))


def draw_warm_window(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    shutters: bool = True,
    shutter_ramp: str = "red",
    snow_sill: bool = True,
) -> None:
    """Warm amber hearth-lit mullioned window with optional wooden shutters & snow-dusted sill."""
    if shutters:
        sw = max(2, w // 4)
        for sx0 in (x0 - sw, x0 + w):
            cv.outline_box(sx0, y0 + 1, sx0 + sw, y0 + h - 1, c(shutter_ramp, 3), c("darkwood", 0))
            for sy in range(y0 + 2, y0 + h - 2, 2):
                cv.hline(sx0 + 1, sx0 + sw - 1, sy, c(shutter_ramp, 4 if sy == y0 + 2 else 2))

    cv.outline_box(x0, y0, x0 + w, y0 + h, c("orange", 3), c("darkwood", 0))
    # Glowing amber glass gradient (bright yellow upper-left -> warm orange lower-right)
    for dy in range(1, h - 1):
        for dx in range(1, w - 1):
            dist = dx + dy
            if dist <= (w + h) // 4:
                col = c("yellow", 5)
            elif dist <= (w + h) // 2:
                col = c("yellow", 4)
            elif dist <= (w + h) * 3 // 4:
                col = c("orange", 4)
            else:
                col = c("orange", 3)
            cv.px(x0 + dx, y0 + dy, col)
    # Cross mullions
    if w >= 6:
        cv.vline(x0 + w // 2, y0 + 1, y0 + h - 1, c("darkwood", 1))
    if h >= 6:
        cv.hline(x0 + 1, x0 + w - 1, y0 + h // 2, c("darkwood", 1))
    # Window sill + snow
    cv.hline(x0 - 1, x0 + w + 1, y0 + h, c("wood", 4))
    if snow_sill:
        cv.hline(x0, x0 + w, y0 + h - 1, c("white", 5))


def draw_nordic_door(
    cv: Canvas,
    cx: int,
    y_bot: int,
    w: int = 14,
    h: int = 20,
    double: bool = False,
    arched: bool = True,
    door_ramp: str = "wood",
) -> None:
    """South oak doorway with iron strap hinges, carved frame & swept stone threshold."""
    x0 = cx - w // 2
    x1 = x0 + w
    y0 = y_bot - h
    # Outer carved timber/stone surround
    cv.rect(x0 - 2, y0 - 2, x1 + 2, y_bot, c("darkwood", 1))
    cv.hline(x0 - 2, x1 + 2, y0 - 2, c("cedar", 4))
    cv.vline(x0 - 2, y0 - 2, y_bot, c("cedar", 3))
    cv.vline(x1 + 1, y0 - 2, y_bot, c("cedar", 2))

    # Door planks
    for y in range(y0, y_bot - 1):
        for x in range(x0, x1):
            if arched and (y - y0) < 3:
                dx_edge = min(x - x0, x1 - 1 - x)
                if (y - y0) == 0 and dx_edge < 3:
                    cv.px(x, y, c("darkwood", 0))
                    continue
                if (y - y0) == 1 and dx_edge < 1:
                    cv.px(x, y, c("darkwood", 0))
                    continue
            plank = (x - x0) % 3
            if plank == 0:
                col = c(door_ramp, 2)
            elif plank == 1:
                col = c(door_ramp, 4 if y < y0 + h // 2 else 3)
            else:
                col = c(door_ramp, 3)
            cv.px(x, y, col)

    cv.hline(x0, x1, y0, c("darkwood", 0))
    cv.vline(x0, y0, y_bot - 1, c("darkwood", 0))
    cv.vline(x1 - 1, y0, y_bot - 1, c("darkwood", 0))

    if double:
        cv.vline(cx, y0 + 1, y_bot - 1, c("darkwood", 0))
        # Iron strap hinges & brass/iron ring handles
        for hy in (y0 + 5, y_bot - 6):
            cv.hline(x0 + 1, cx - 1, hy, c("steel", 2))
            cv.hline(cx + 1, x1 - 1, hy, c("steel", 2))
            cv.px(x0 + 2, hy, c("steel", 4))
            cv.px(x1 - 3, hy, c("steel", 4))
        cv.px(cx - 2, y0 + h // 2, c("yellow", 4))
        cv.px(cx + 2, y0 + h // 2, c("yellow", 4))
    else:
        for hy in (y0 + 5, y_bot - 6):
            cv.hline(x0 + 1, x1 - 3, hy, c("steel", 2))
            cv.px(x0 + 2, hy, c("steel", 4))
        cv.px(x1 - 3, y0 + h // 2, c("yellow", 4))

    # Swept stone threshold step
    cv.rect(x0 - 3, y_bot - 2, x1 + 3, y_bot, c("stone", 4))
    cv.hline(x0 - 3, x1 + 3, y_bot - 1, c("stone", 2))


def draw_snow_foundation(
    cv: Canvas,
    x0: int,
    x1: int,
    y_bot: int,
    door_cx: int | None = None,
    door_w: int = 16,
    seed: int = 19,
) -> None:
    """Sculpted snowdrifts & crisp bottom-right contact shadow along building base."""
    # Contact shadow along bottom & right edge
    cv.drop_shadow(x0 + 2, y_bot, x1 + 2, min(cv.h, y_bot + 2), c("coolwhite", 0))
    for x in range(x0 - 2, x1 + 2):
        if door_cx is not None and abs(x - door_cx) < door_w // 2 + 2:
            continue
        mound = 2 + (_h2(x // 4, y_bot, seed) % 3)
        for dy in range(mound):
            yy = y_bot - 1 - dy
            if dy == 0:
                col = c("coolwhite", 2)
            elif dy == mound - 1:
                col = c("white", 6 if (x + seed) % 3 != 0 else 5)
            else:
                col = c("white", 4 if x > (x0 + x1) // 2 else 5)
            cv.px(x, yy, col)


def draw_brazier(cv: Canvas, cx: int, cy: int, r: int = 5) -> None:
    """Wrought-iron bowl brazier with roaring layered beacon fire."""
    # Bowl & tripod legs
    cv.ellipse_fill(cx, cy + 2, r, 2.5, c("steel", 1))
    cv.hline(cx - r, cx + r + 1, cy + 1, c("steel", 3))
    cv.vline(cx - r + 1, cy + 2, cy + 6, c("steel", 0))
    cv.vline(cx + r - 1, cy + 2, cy + 6, c("steel", 1))
    cv.vline(cx, cy + 3, cy + 6, c("steel", 2))
    # Glowing coal bed
    cv.hline(cx - r + 1, cx + r, cy, c("red", 3))
    # Layered fire tongues
    cv.ellipse_fill(cx, cy - 2, r - 1, 3.2, c("orange", 3))
    cv.ellipse_fill(cx, cy - 3, max(2, r - 2), 2.8, c("orange", 4))
    cv.ellipse_fill(cx, cy - 3, max(1.5, r - 3), 2.0, c("yellow", 4))
    cv.rect(cx - 1, cy - 5, cx + 1, cy - 2, c("yellow", 5))
    cv.px(cx, cy - 7, c("orange", 4))
    cv.px(cx - 2, cy - 6, c("red", 4))
    cv.px(cx + 1, cy - 6, c("yellow", 5))


# ==============================================================================
# PART A — 3 TOROIDAL SEAMLESS 4x4 (64x64px) FLOORS (`place="ground"`)
# ==============================================================================


def make_ter_nordic_plank() -> Canvas:
    """1. `sn-f18-ter-nordic-plank` (4x4): warm pine plank floor (`cedar[2,3]` + `wood[3,4,5]`).
    100% opaque, toroidal seamless, dL=17.4 <= 20.0, adj_dl ~ 1.7 <= 3.2.
    """
    cv = Canvas(4, 4, bg=c("cedar", 2))
    # 8 courses of 8px-tall wide Nordic pine hall planks; butt-joint spans sum to 64
    row_joints = [
        [0, 22, 44, 64],
        [0, 14, 36, 54, 64],
        [0, 24, 46, 64],
        [0, 12, 32, 50, 64],
        [0, 20, 42, 64],
        [0, 16, 38, 56, 64],
        [0, 22, 46, 64],
        [0, 14, 34, 52, 64],
    ]
    for y in range(64):
        row = y // 8
        ry = y % 8
        cuts = row_joints[row]
        off = (row * 8) % 64
        for x in range(64):
            sx = (x + off) % 64
            pi = 0
            p_start = 0
            p_end = 64
            for k in range(len(cuts) - 1):
                if cuts[k] <= sx < cuts[k + 1]:
                    pi = k
                    p_start = cuts[k]
                    p_end = cuts[k + 1]
                    break
            rx = sx - p_start
            pw = p_end - p_start
            h = _h2(pi, row, 13)
            # Base warm pine tone alternates gently between cedar[2] (L=48.1) & wood[4] (L=48.7)
            body_col = c("cedar", 2) if (pi + row) % 2 == 0 else c("wood", 4)
            hi_col = c("cedar", 3) if (pi + row) % 2 == 0 else c("wood", 5)

            if ry == 7:
                # 1px horizontal plank groove in wood[3] (L=40.5)
                col = c("wood", 3)
            elif rx == 0:
                # Vertical butt-joint seam
                col = c("wood", 3)
            elif rx in (2, pw - 3) and ry in (2, 5):
                # Treenail wooden pegs near plank ends
                col = c("wood", 3) if ry == 2 else hi_col
            elif ry == 0 and 2 <= rx <= pw - 3 and ((rx + h) % 4 != 0):
                # Soft sunlit top plank bevel
                col = hi_col
            else:
                # Smooth horizontal pine cathedral grain band in center of plank
                grain_wave = int(1.2 * math.sin((rx / max(1, pw)) * math.pi))
                if ry == 3 + (grain_wave % 2) and 4 <= rx <= pw - 5 and (h % 2 == 0):
                    col = hi_col
                else:
                    col = body_col
            cv.px(x, y, col)
    return cv


def make_ter_runic_flagstone() -> Canvas:
    """2. `sn-f18-ter-runic-flagstone` (4x4): frosted dark basalt pavers (`kawara[2,3,4]` + `tile[3]`).
    100% opaque, toroidal seamless, dL=17.6 <= 20.0, adj_dl ~ 1.8 <= 3.2.
    """
    cv = Canvas(4, 4, bg=c("kawara", 3))
    # 8 courses of 8px height; rows 0 & 4 are 16px runic frieze pavers, others staggered ashlar
    ashlar_spans = [
        [0, 16, 32, 48, 64],
        [0, 20, 36, 50, 64],
        [0, 14, 32, 46, 64],
        [0, 18, 34, 52, 64],
        [0, 16, 32, 48, 64],
        [0, 14, 30, 48, 64],
        [0, 20, 38, 52, 64],
        [0, 16, 30, 46, 64],
    ]
    for y in range(64):
        row = y // 8
        ry = y % 8
        cuts = ashlar_spans[row]
        is_rune_band = row in (0, 4)
        off = 0 if is_rune_band else ((row * 8) % 64)
        for x in range(64):
            sx = (x + off) % 64
            si = 0
            s0, s1 = 0, 64
            for k in range(len(cuts) - 1):
                if cuts[k] <= sx < cuts[k + 1]:
                    si, s0, s1 = k, cuts[k], cuts[k + 1]
                    break
            rx = sx - s0
            sw = s1 - s0
            h = _h2(si, row, 29)

            if ry == 7 or rx == 0:
                col = c("kawara", 2)
            elif ry == 0 and 2 <= rx <= sw - 3 and ((rx + h) % 3 != 0):
                # Frosted top bevel on dark basalt
                col = c("kawara", 4)
            elif is_rune_band and 4 <= rx <= 11 and 2 <= ry <= 5:
                # Subtle geometric Nordic angular rune inlay (`tile[3]` L=51.9, buffered inside `kawara[3]` L=47.2)
                gx = rx - 4
                gy = ry - 2
                is_glyph = (
                    (gx in (1, 6) and gy in (0, 1, 2, 3))
                    or (gy in (0, 3) and 2 <= gx <= 5 and (gx + si) % 2 == 0)
                    or (gx == 3 and gy in (1, 2))
                )
                col = c("kawara", 4) if (is_glyph and gy == 0) else (c("tile", 3) if is_glyph else c("kawara", 3))
            else:
                # Subtle mineral frost cluster on basalt slab
                col = c("tile", 3) if ((rx // 4 + ry // 2 + h) % 7 == 0 and 2 <= ry <= 5) else c("kawara", 3)
            cv.px(x, y, col)
    return cv


def make_ter_glacial_crystal() -> Canvas:
    """3. `sn-f18-ter-glacial-crystal` (4x4): pale ice-blue crystal temple tiles (`glass[4,5]`, `blue[4,5]`, `tile[5]`).
    100% opaque, toroidal 16x16 & 64x64 seamless, dL=17.3 <= 20.0, adj_dl ~ 1.75 <= 3.2.
    """
    cv = Canvas(4, 4, bg=c("tile", 5))
    # 16x16 faceted sanctuary crystal grid with subtle 64x64 harmonic shimmer
    for y in range(64):
        ty = y // 16
        ly = y % 16
        for x in range(64):
            tx = x // 16
            lx = x % 16
            # Manhattan distance from tile center (7.5, 7.5) creates octagonal/diamond crystal facets
            dx = abs(lx - 7.5)
            dy = abs(ly - 7.5)
            md = dx + dy
            shimmer = (tx + ty) % 2

            if lx == 15 or ly == 15:
                # Soft recessed crystal joint (`glass[4]` L=62.2, buffered by `blue[4]` L=66.9)
                col = c("glass", 4) if (lx == 15 and ly == 15) or ((lx + ly) % 2 == 0) else c("blue", 4)
            elif lx == 0 or ly == 0:
                # Sunlit top-left crystal bevel (`glass[5]` L=75.3 / `blue[5]` L=79.5)
                col = c("blue", 5) if (lx < 10 and ly < 10 and (lx == 0 or ly == 0)) else c("glass", 5)
            elif lx in (1, 14) or ly in (1, 14):
                col = c("glass", 5) if (lx == 1 or ly == 1) else c("blue", 4)
            elif md <= 3.2:
                # Inner glacial star-facet core
                col = c("blue", 5) if (lx <= 7 or ly <= 7) else c("glass", 5)
            elif md <= 6.2:
                # Mid crystal facet plane (top-left lit, bottom-right cool blue)
                if lx + ly < 14:
                    col = c("glass", 5)
                elif lx + ly > 16:
                    col = c("blue", 4) if shimmer == 0 else c("tile", 5)
                else:
                    col = c("tile", 5)
            else:
                # Outer octagonal facet bevel
                col = c("glass", 5) if (lx + ly < 14) else c("tile", 5)
            cv.px(x, y, col)
    return cv


# ==============================================================================
# PART B — 10 NORDIC / FROSTLAND BUILDINGS (`type="building"`)
# ==============================================================================


def make_bld_jarl_mead_hall() -> Canvas:
    """4. `sn-f18-bld-jarl-mead-hall` (9x7 = 144x112px): Jarl's dragon-prow stave mead-hall."""
    cv = Canvas(9, 7)
    # Stone plinth & log hall walls (y=58..106)
    draw_stone_wall(cv, 6, 98, 138, 107, "stone", frosted=True, seed=3)
    draw_log_wall(cv, 8, 56, 136, 99, ramp="wood", accent_ramp="cedar", notch_corners=True)

    # Steep snow-draped stave-shingle main roof (y=12..58)
    draw_snow_roof_trapezoid(cv, 12, 58, 16, 128, 3, 141, shingle_ramp="darkwood", snow_ratio=0.82, seed=5)
    draw_icicles(cv, 5, 139, 58, max_len=5, seed=5)

    # Twin carved Norse dragon prows at ridge ends
    draw_dragon_prow(cv, 16, 13, side=-1, ramp="cedar")
    draw_dragon_prow(cv, 127, 13, side=1, ramp="cedar")

    # Central smoke-vent ridge louver with warm hearth glow inside
    cv.outline_box(60, 7, 84, 17, c("darkwood", 2), c("darkwood", 0))
    draw_snow_roof_trapezoid(cv, 4, 11, 62, 82, 57, 87, shingle_ramp="darkwood", snow_ratio=0.85, seed=9)
    for sx in range(63, 81, 3):
        cv.px(sx, 12, c("orange", 4))
        cv.px(sx + 1, 12, c("yellow", 4))

    # Painted round Viking clan shields hung along the main eaves beam
    shield_colors = [("red", "yellow"), ("blue", "white"), ("teal", "yellow"), ("red", "white"), ("blue", "yellow"), ("maple", "cream")]
    shield_xs = [20, 35, 50, 94, 109, 124]
    for idx, sx in enumerate(shield_xs):
        r1, r2 = shield_colors[idx % len(shield_colors)]
        cv.ellipse_fill(sx, 62, 4.5, 4.5, c("darkwood", 0))
        cv.ellipse_fill(sx, 62, 3.5, 3.5, c(r1, 3))
        cv.hline(sx - 3, sx + 4, 62, c(r2, 5))
        cv.vline(sx, 59, 66, c(r2, 5))
        cv.rect(sx - 1, 61, sx + 2, 64, c("steel", 5))  # iron shield boss

    # Warm amber mullioned hall windows on left & right wings
    for wx in (17, 36, 98, 117):
        draw_warm_window(cv, wx, 72, 10, 12, shutters=True, shutter_ramp="red")

    # Projecting central carved rune portal gable (x=54..90, y=42..107)
    _poly_fill(cv, [(72, 36), (51, 58), (93, 58)], c("darkwood", 0))
    _poly_fill(cv, [(72, 38), (54, 57), (90, 57)], c("darkwood", 2))
    # Snow cap on portal gable slopes
    _line(cv, 72, 36, 51, 57, c("white", 6), thick=2)
    _line(cv, 72, 36, 93, 57, c("coolwhite", 4), thick=2)
    draw_dragon_prow(cv, 72, 36, side=-1, ramp="cedar")
    # Gold/amber rune knotwork tympanum
    for rx in range(62, 83, 4):
        cv.px(rx, 51, c("yellow", 4))
        cv.px(rx + 1, 52, c("orange", 4))
    # Carved rune portal pillars + double iron-bound mead-hall doors
    cv.outline_box(55, 58, 61, 105, c("cedar", 3), c("darkwood", 0))
    cv.outline_box(83, 58, 89, 105, c("cedar", 3), c("darkwood", 0))
    for ry in range(62, 102, 5):
        cv.rect(57, ry, 59, ry + 3, c("yellow", 4))
        cv.rect(85, ry, 87, ry + 3, c("yellow", 4))
    draw_nordic_door(cv, 72, 107, w=20, h=30, double=True, arched=True, door_ramp="cedar")

    # Twin iron wall braziers flanking the rune portal
    draw_brazier(cv, 49, 88, r=4)
    draw_brazier(cv, 95, 88, r=4)

    draw_snow_foundation(cv, 6, 138, 107, door_cx=72, door_w=24, seed=21)
    return cv


def make_bld_stave_sanctuary() -> Canvas:
    """5. `sn-f18-bld-stave-sanctuary` (7x7 = 112x112px): multi-tiered Norwegian stave church."""
    cv = Canvas(7, 7)
    cx = 56

    # Stone plinth & Tier 1 wide ambulatory stave wall (y=72..106)
    draw_stone_wall(cv, 10, 99, 102, 107, "stone", frosted=True, seed=12)
    draw_stave_wall(cv, 12, 72, 100, 100)

    # Tier 1 lower roof (y=52..74)
    draw_snow_roof_trapezoid(cv, 52, 74, 18, 94, 8, 104, shingle_ramp="kawara", snow_ratio=0.78, seed=14)
    draw_icicles(cv, 10, 102, 74, max_len=4, seed=14)
    draw_dragon_prow(cv, 18, 53, side=-1, ramp="wood")
    draw_dragon_prow(cv, 93, 53, side=1, ramp="wood")

    # Tier 2 raised nave clerestory stave wall (y=42..54) & Tier 2 roof (y=26..44)
    draw_stave_wall(cv, 24, 42, 88, 54)
    for wx in (32, 46, 60, 74):
        cv.outline_box(wx, 45, wx + 5, 51, c("yellow", 4), c("darkwood", 0))
        cv.px(wx + 2, 47, c("yellow", 5))
    draw_snow_roof_trapezoid(cv, 26, 44, 30, 82, 20, 92, shingle_ramp="darkwood", snow_ratio=0.80, seed=18)
    draw_icicles(cv, 22, 90, 44, max_len=3, seed=18)
    draw_dragon_prow(cv, 30, 27, side=-1, ramp="wood")
    draw_dragon_prow(cv, 81, 27, side=1, ramp="wood")

    # Tier 3 belfry tower & steep shingled spire (y=3..28)
    draw_stave_wall(cv, 44, 18, 68, 28)
    cv.outline_box(52, 20, 60, 26, c("yellow", 4), c("darkwood", 0))
    _poly_fill(cv, [(cx, 5), (41, 19), (71, 19)], c("darkwood", 0))
    _poly_fill(cv, [(cx, 7), (43, 18), (69, 18)], c("darkwood", 3))
    # Snow-draped left/upper spire slope
    _poly_fill(cv, [(cx, 7), (44, 17), (cx + 3, 17)], c("white", 5))
    _line(cv, cx, 7, 45, 17, c("white", 6))
    # Wrought-iron sun-cross finial at peak (y=1..6)
    cv.vline(cx, 1, 7, c("steel", 5))
    cv.hline(cx - 3, cx + 4, 3, c("yellow", 4))
    cv.px(cx, 3, c("yellow", 5))

    # Ground-floor lancet windows + central arched oak sanctuary portal
    draw_warm_window(cv, 20, 79, 9, 13, shutters=False)
    draw_warm_window(cv, 83, 79, 9, 13, shutters=False)
    # Steep portal gable hood over arched oak door
    _poly_fill(cv, [(cx, 62), (41, 76), (71, 76)], c("darkwood", 0))
    _poly_fill(cv, [(cx, 64), (43, 75), (69, 75)], c("wood", 3))
    _line(cv, cx, 62, 41, 75, c("white", 6), thick=2)
    _line(cv, cx, 62, 71, 75, c("coolwhite", 4), thick=2)
    draw_nordic_door(cv, cx, 107, w=16, h=27, double=True, arched=True, door_ramp="wood")

    draw_snow_foundation(cv, 10, 102, 107, door_cx=cx, door_w=20, seed=25)
    return cv


def make_bld_dwarven_frost_forge() -> Canvas:
    """6. `sn-f18-bld-dwarven-frost-forge` (7x6 = 112x96px): granite & iron bunker-hall with magma chimney."""
    cv = Canvas(7, 6)
    # Cyclopean granite & riveted iron bunker walls (y=44..90)
    draw_stone_wall(cv, 6, 44, 106, 91, "stone", frosted=True, seed=33)
    # Heavy battered granite corner buttresses with iron bands
    for bx in (6, 94):
        draw_stone_wall(cv, bx, 42, bx + 12, 91, "kawara", frosted=True, seed=35)
        for iy in (52, 68, 82):
            cv.rect(bx + 1, iy, bx + 11, iy + 3, c("steel", 2))
            cv.px(bx + 3, iy + 1, c("steel", 5))
            cv.px(bx + 8, iy + 1, c("steel", 5))

    # Stepped iron-ribbed granite bunker roof with thick snow cap (y=14..45)
    draw_snow_roof_trapezoid(cv, 14, 45, 14, 98, 4, 108, shingle_ramp="steel", snow_ratio=0.74, seed=37)
    # Iron roof ribs peeking through snow
    for rx in (28, 54, 78):
        cv.vline(rx, 16, 44, c("steel", 2))
        cv.vline(rx + 1, 16, 44, c("steel", 4))
    draw_icicles(cv, 6, 106, 45, max_len=4, seed=37)

    # Massive dwarven smelter chimney on upper-right (x=74..96, y=3..34) with glowing magma throat!
    draw_stone_wall(cv, 74, 8, 96, 34, "kawara", frosted=True, seed=39)
    cv.rect(72, 6, 98, 11, c("steel", 2))
    cv.hline(73, 97, 7, c("steel", 5))
    # Magma glow crowning the chimney mouth
    cv.rect(76, 4, 94, 7, c("red", 3))
    cv.rect(78, 3, 92, 6, c("orange", 4))
    cv.rect(81, 2, 89, 5, c("yellow", 5))
    cv.px(79, 1, c("orange", 5))
    cv.px(85, 0, c("yellow", 5))
    cv.px(90, 1, c("red", 4))

    # Dwarven geometric rune-carved stone lintel across facade (y=47..55)
    cv.outline_box(18, 47, 94, 55, c("steel", 1), c("ink", 0))
    for rx in range(22, 90, 6):
        cv.rect(rx, 49, rx + 3, 53, c("orange", 4 if (rx // 6) % 2 == 0 else 3))
        cv.px(rx + 1, 50, c("yellow", 5))

    # South doorway (left-center, x=30..54) + Open glowing magma forge bay (right-center, x=60..90)
    draw_nordic_door(cv, 42, 91, w=18, h=28, double=True, arched=False, door_ramp="darkwood")
    # Glowing open forge arch on right
    cv.outline_box(62, 60, 90, 89, c("ink", 0), c("steel", 1))
    cv.ellipse_fill(76, 74, 10, 9, c("red", 3))
    cv.ellipse_fill(76, 75, 7, 6, c("orange", 4))
    cv.ellipse_fill(76, 76, 4, 4, c("yellow", 5))
    # Iron grate & dwarven anvil silhouette in foreground of forge bay
    cv.rect(68, 81, 82, 84, c("steel", 3))
    cv.hline(66, 84, 81, c("steel", 5))  # anvil horn & face
    cv.rect(72, 84, 78, 89, c("steel", 1))

    # Left slit window
    draw_warm_window(cv, 20, 63, 7, 12, shutters=False)

    draw_snow_foundation(cv, 6, 106, 91, door_cx=42, door_w=22, seed=43)
    return cv


def make_bld_hunter_fur_lodge() -> Canvas:
    """7. `sn-f18-bld-hunter-fur-lodge` (6x5 = 96x80px): notched log walls, snow gable roof, giant elk antlers."""
    cv = Canvas(6, 5)
    cx = 48
    # Stone chimney on upper-left behind/through roof
    draw_stone_wall(cv, 14, 3, 25, 24, "stone", frosted=True, seed=51)
    cv.rect(13, 2, 26, 5, c("white", 5))
    cv.px(19, 1, c("coolwhite", 4))

    # Notched log cabin walls (y=38..74)
    draw_stone_wall(cv, 8, 69, 88, 75, "stone", frosted=True, seed=52)
    draw_log_wall(cv, 8, 38, 88, 70, ramp="wood", accent_ramp="cedar", notch_corners=True)

    # Steep snow-blanketed gable roof (y=8..40)
    draw_snow_roof_trapezoid(cv, 8, 40, 12, 84, 3, 93, shingle_ramp="darkwood", snow_ratio=0.84, seed=53)
    draw_icicles(cv, 5, 91, 40, max_len=4, seed=53)

    # Projecting south porch canopy & posts (x=28..68, y=22..74)
    _poly_fill(cv, [(cx, 20), (26, 44), (70, 44)], c("darkwood", 0))
    _poly_fill(cv, [(cx, 22), (28, 43), (68, 43)], c("darkwood", 2))
    _line(cv, cx, 20, 26, 43, c("white", 6), thick=2)
    _line(cv, cx, 20, 70, 43, c("coolwhite", 4), thick=2)
    cv.vline(33, 44, 73, c("cedar", 4))
    cv.vline(34, 44, 73, c("wood", 2))
    cv.vline(62, 44, 73, c("cedar", 4))
    cv.vline(63, 44, 73, c("wood", 2))

    # GIANT ELK ANTLERS mounted on dark oak shield against dark porch gable + dark outline so it pops at 1x!
    cv.ellipse_fill(cx, 37, 4.5, 4.5, c("darkwood", 0))
    cv.ellipse_fill(cx, 37, 3.2, 3.2, c("red", 2))  # guild trophy plaque
    cv.ellipse_fill(cx, 37, 2.0, 2.2, c("cream", 6))  # elk skull boss
    for sgn in (-1, 1):
        # Dark outline pass first so ivory antlers contrast sharply against snow & timber alike
        _line(cv, cx + sgn * 2, 36, cx + sgn * 11, 32, c("darkwood", 0), thick=4)
        _line(cv, cx + sgn * 11, 32, cx + sgn * 17, 25, c("darkwood", 0), thick=3)
        for tx, ty in ((6, 28), (10, 25), (14, 22), (18, 27)):
            _line(cv, cx + sgn * (tx - 1), 33 - (tx // 4), cx + sgn * tx, ty, c("darkwood", 0), thick=3)
        # Bright ivory antler beams & palmate tines
        _line(cv, cx + sgn * 2, 36, cx + sgn * 11, 32, c("cream", 4), thick=2)
        _line(cv, cx + sgn * 11, 32, cx + sgn * 17, 25, c("cream", 6), thick=1)
        for tx, ty in ((6, 28), (10, 25), (14, 22), (18, 27)):
            _line(cv, cx + sgn * (tx - 1), 33 - (tx // 4), cx + sgn * tx, ty, c("cream", 6), thick=1)

    # Warm lit windows + stretched fur pelt drying frame on right wall + porch lanterns
    draw_warm_window(cv, 16, 48, 9, 11, shutters=True, shutter_ramp="red")
    draw_warm_window(cv, 71, 48, 9, 11, shutters=False)
    # Stretched tan bear/wolf pelt rack on left-front snowbank/wall (x=66..76, y=58..72)
    cv.outline_box(66, 60, 75, 72, c("soil", 4), c("wood", 2))
    cv.rect(68, 62, 73, 70, c("cream", 3))
    cv.px(70, 61, c("cream", 4))

    # Warm porch lantern & south door
    cv.rect(37, 47, 40, 51, c("yellow", 5))
    cv.px(38, 46, c("steel", 1))
    draw_nordic_door(cv, cx, 75, w=13, h=23, double=False, arched=True, door_ramp="cedar")

    draw_snow_foundation(cv, 8, 88, 75, door_cx=cx, door_w=17, seed=55)
    return cv


def make_bld_icefisher_boathouse() -> Canvas:
    """8. `sn-f18-bld-icefisher-boathouse` (6x5 = 96x80px): weathered timber cabin, nets, icicles & sleds."""
    cv = Canvas(6, 5)
    # Weathered blue-slate & driftwood plank walls (y=37..74)
    draw_stone_wall(cv, 8, 69, 86, 75, "kawara", frosted=True, seed=61)
    for y in range(37, 70):
        for x in range(8, 86):
            if x in (8, 85):
                cv.px(x, y, c("darkwood", 0))
            else:
                plank = (x - 8) % 5
                if plank == 0:
                    col = c("tile", 1)
                elif plank in (1, 2):
                    col = c("tile", 3 if (y + x) % 6 != 0 else 4)
                else:
                    col = c("wood", 3 if y > 54 else 4)
                cv.px(x, y, col)

    # Iron stove pipe on upper-right
    cv.rect(72, 3, 77, 18, c("steel", 2))
    cv.vline(73, 4, 18, c("steel", 4))
    cv.hline(71, 78, 3, c("steel", 1))
    cv.px(74, 1, c("coolwhite", 4))

    # Snow-draped weathered slate/wood gable roof (y=8..39) + extra-long lake icicles!
    draw_snow_roof_trapezoid(cv, 8, 39, 12, 82, 4, 90, shingle_ramp="tile", snow_ratio=0.80, seed=63)
    draw_icicles(cv, 5, 89, 39, max_len=7, seed=64)

    # South door (left-center x=28) + brass storm lantern + warm window
    draw_nordic_door(cv, 28, 75, w=13, h=24, double=False, arched=False, door_ramp="wood")
    cv.rect(17, 52, 20, 56, c("yellow", 5))
    cv.hline(16, 21, 51, c("steel", 2))
    draw_warm_window(cv, 43, 47, 11, 11, shutters=True, shutter_ramp="blue")

    # Hung rope fishing nets & teal glass floats draped across right facade (x=58..82, y=45..67)
    for y in range(46, 65):
        sag = int(3.0 * math.sin(((y - 46) / 18.0) * math.pi))
        for x in range(58, 82):
            if (x + y) % 3 == 0 and y <= 61 + (sag if 62 <= x <= 78 else 0):
                cv.px(x, y, c("straw", 3 if (x % 2 == 0) else 4))
    for fx in (60, 67, 74, 80):
        cv.rect(fx, 45, fx + 2, 47, c("teal", 4))  # glass buoy floats
    # Drying silver lake-trout rack
    for fx in (62, 68, 74):
        cv.vline(fx, 62, 67, c("steel", 5))
        cv.px(fx + 1, 64, c("steel", 3))

    # Stacked wooden dog/ice sleds leaning on right snowbank (x=82..93, y=52..74)
    cv.outline_box(82, 54, 92, 73, c("cedar", 4), c("wood", 1))
    cv.vline(84, 55, 72, c("cedar", 5))
    cv.vline(89, 55, 72, c("cedar", 3))
    for ry in (58, 63, 68):
        cv.hline(83, 91, ry, c("wood", 2))
    # Curved steel sled runners at bottom
    cv.hline(81, 93, 73, c("steel", 4))

    draw_snow_foundation(cv, 8, 90, 75, door_cx=28, door_w=16, seed=67)
    return cv


def make_bld_glacial_watchtower() -> Canvas:
    """9. `sn-f18-bld-glacial-watchtower` (5x7 = 80x112px): tapered frost-stone tower & blazing signal brazier."""
    cv = Canvas(5, 7)
    cx = 40

    # Tapered frost-stone shaft (wider flared plinth at bottom y=42..106)
    for y in range(42, 107):
        t = (y - 42) / 64.0
        half_w = round(20 + 8 * (t ** 1.3))
        lx, rx = cx - half_w, cx + half_w
        ry = (y - 42) % 5
        row_i = (y - 42) // 5
        off = 4 if (row_i % 2) else 0
        for x in range(lx, rx):
            if x in (lx, rx - 1):
                cv.px(x, y, c("ink", 0))
            elif ry == 4 or (x - lx + off) % 8 == 0:
                cv.px(x, y, c("kawara", 2))
            elif ry == 0:
                cv.px(x, y, c("coolwhite", 3 if x < cx + 4 else 2))
            else:
                shade = 4 if x < cx - 4 else (3 if x < cx + 8 else 2)
                cv.px(x, y, c("stone", shade))

    # Cantilevered timber hoarding gallery (x=12..68, y=24..44) with diagonal corbel struts
    for sx in (18, 28, 51, 61):
        _line(cv, sx, 43, sx + (3 if sx < cx else -3), 48, c("darkwood", 1), thick=2)
    draw_stave_wall(cv, 12, 25, 68, 43)
    draw_icicles(cv, 13, 67, 43, max_len=4, seed=71)
    # Warm watchman lookout windows in hoarding
    draw_warm_window(cv, 22, 29, 8, 9, shutters=False)
    draw_warm_window(cv, 50, 29, 8, 9, shutters=False)

    # Snow-rimmed crenellated roof parapet & top deck (x=10..70, y=12..26)
    cv.outline_box(10, 14, 70, 26, c("kawara", 3), c("ink", 0))
    cv.rect(13, 16, 67, 23, c("coolwhite", 3))
    # Merlons with thick white snow caps along north & south rims
    for mx in range(10, 68, 12):
        cv.outline_box(mx, 11, min(70, mx + 8), 16, c("stone", 3), c("ink", 0))
        cv.rect(mx + 1, 10, min(69, mx + 7), 13, c("white", 6))
        cv.outline_box(mx, 22, min(70, mx + 8), 27, c("stone", 3), c("ink", 0))
        cv.rect(mx + 1, 21, min(69, mx + 7), 24, c("white", 5))

    # Blazing wrought-iron signal beacon brazier on roof center (y=2..19)
    draw_brazier(cv, cx, 13, r=7)
    cv.rect(cx - 2, 3, cx + 2, 7, c("yellow", 5))
    cv.px(cx, 1, c("orange", 4))

    # Blue Nordic frost-guard banner hanging down shaft + arrow slit + south arched door
    cv.rect(cx - 4, 52, cx + 4, 70, c("blue", 3))
    cv.vline(cx - 4, 52, 70, c("navy", 1))
    cv.vline(cx + 3, 52, 70, c("navy", 1))
    cv.vline(cx, 54, 68, c("white", 5))
    cv.hline(cx - 2, cx + 3, 58, c("white", 5))

    draw_nordic_door(cv, cx, 107, w=15, h=25, double=False, arched=True, door_ramp="darkwood")
    draw_snow_foundation(cv, 12, 68, 107, door_cx=cx, door_w=18, seed=73)
    return cv


def make_bld_alpine_hearth_inn() -> Canvas:
    """10. `sn-f18-bld-alpine-hearth-inn` (7x6 = 112x96px): stone ground + half-timber upper, thick snow roof & lantern sign."""
    cv = Canvas(7, 6)
    cx = 54
    # Tall cobblestone hearth chimney on right side (x=82..94, y=2..28)
    draw_stone_wall(cv, 82, 3, 94, 28, "stone", frosted=True, seed=81)
    cv.rect(80, 2, 96, 5, c("white", 6))
    cv.px(88, 1, c("orange", 4))  # warm hearth spark

    # Stone ground floor (y=64..90)
    draw_stone_wall(cv, 10, 64, 98, 91, "stone", frosted=True, seed=82)

    # Cantilevered cream plaster & dark-timber half-timbered upper story (x=7..101, y=38..65)
    cv.outline_box(7, 38, 101, 65, c("cream", 4), c("darkwood", 0))
    # Half-timber framing posts, horizontal belt & diagonal Alpine X-braces
    cv.rect(7, 62, 101, 65, c("wood", 3))
    for tx in (7, 26, 54, 82, 99):
        cv.rect(tx, 38, min(101, tx + 2), 64, c("wood", 2))
    _line(cv, 9, 40, 25, 61, c("wood", 3))
    _line(cv, 25, 40, 9, 61, c("wood", 3))
    _line(cv, 84, 40, 98, 61, c("wood", 3))
    _line(cv, 98, 40, 84, 61, c("wood", 3))

    # Thick overhanging Alpine snow roof (y=8..40) + central peaked gable dormer
    draw_snow_roof_trapezoid(cv, 8, 40, 14, 94, 3, 105, shingle_ramp="cedar", snow_ratio=0.86, seed=83)
    _poly_fill(cv, [(cx, 16), (38, 39), (70, 39)], c("darkwood", 0))
    _poly_fill(cv, [(cx, 19), (41, 38), (67, 38)], c("cream", 4))
    _line(cv, cx, 15, 37, 38, c("white", 6), thick=3)
    _line(cv, cx, 15, 71, 38, c("coolwhite", 4), thick=3)
    draw_warm_window(cv, cx - 4, 25, 8, 10, shutters=False)
    draw_icicles(cv, 5, 103, 40, max_len=5, seed=84)

    # Upper story cozy mullioned windows
    draw_warm_window(cv, 32, 45, 12, 12, shutters=True, shutter_ramp="foliage")
    draw_warm_window(cv, 64, 45, 12, 12, shutters=True, shutter_ramp="foliage")

    # Ground floor tavern windows + arched oak entrance + stacked firewood
    draw_warm_window(cv, 18, 70, 14, 12, shutters=True, shutter_ramp="red")
    draw_warm_window(cv, 74, 70, 12, 12, shutters=False)
    draw_nordic_door(cv, cx, 91, w=16, h=25, double=True, arched=True, door_ramp="cedar")

    # Hanging wrought-iron inn sign & glowing amber lantern projecting on right (x=98..110, y=54..70)
    cv.hline(98, 110, 56, c("steel", 1))
    _line(cv, 98, 61, 105, 56, c("steel", 2))
    cv.outline_box(100, 58, 109, 67, c("cedar", 4), c("darkwood", 0))
    cv.rect(103, 60, 106, 65, c("yellow", 5))  # golden ale mug / lantern sign
    cv.rect(40, 69, 44, 75, c("yellow", 5))  # doorway lantern

    draw_snow_foundation(cv, 10, 98, 91, door_cx=cx, door_w=20, seed=85)
    return cv


def make_bld_reindeer_timber_barn() -> Canvas:
    """11. `sn-f18-bld-reindeer-timber-barn` (7x5 = 112x80px): wide A-frame barn, hayloft, double barn doors & trough."""
    cv = Canvas(7, 5)
    cx = 48  # Barn centered slightly left so hay trough sits cleanly beside/front-right

    # Timber vertical board-and-batten barn walls (x=6..94, y=38..74)
    draw_stone_wall(cv, 6, 69, 94, 75, "stone", frosted=True, seed=91)
    for y in range(38, 70):
        for x in range(6, 94):
            if x in (6, 93):
                cv.px(x, y, c("darkwood", 0))
            else:
                m = (x - 6) % 4
                cv.px(x, y, c("wood", 2 if m == 0 else (4 if m == 1 else 3)))

    # Wide steep A-frame / gambrel snow-capped roof (y=6..40)
    draw_snow_roof_trapezoid(cv, 6, 40, 14, 86, 3, 97, shingle_ramp="wood", snow_ratio=0.80, seed=92)
    draw_icicles(cv, 5, 95, 40, max_len=4, seed=92)

    # Central projecting hayloft gable hood + hoist beam & overflowing golden straw!
    _poly_fill(cv, [(cx, 12), (32, 39), (64, 39)], c("darkwood", 0))
    _poly_fill(cv, [(cx, 15), (35, 38), (61, 38)], c("wood", 3))
    _line(cv, cx, 12, 32, 38, c("white", 6), thick=2)
    _line(cv, cx, 12, 64, 38, c("coolwhite", 4), thick=2)
    cv.vline(cx, 15, 22, c("cedar", 5))  # hoist beam
    # Open hayloft hatch packed with golden straw
    cv.outline_box(cx - 7, 24, cx + 7, 38, c("darkwood", 1), c("darkwood", 0))
    for hy in range(31, 39):
        for hx in range(cx - 6, cx + 6):
            cv.px(hx, hy, c("straw", 5 if (hx + hy) % 3 == 0 else (4 if hy < 35 else 3)))

    # Wide double X-braced reindeer barn doors at south center (x=34..62, y=45..74)
    cv.outline_box(34, 45, 62, 74, c("cedar", 3), c("darkwood", 0))
    cv.vline(cx, 45, 74, c("darkwood", 0))
    # Crisp cream X-braces on both barn leaves
    for lx0, lx1 in ((35, cx - 1), (cx + 1, 60)):
        cv.outline_box(lx0, 46, lx1 + 1, 73, c("cedar", 3), c("cream", 5))
        _line(cv, lx0, 46, lx1, 72, c("cream", 5))
        _line(cv, lx1, 46, lx0, 72, c("cream", 5))
    cv.rect(34, 73, 62, 75, c("stone", 3))

    # Warm stall windows on left & right
    draw_warm_window(cv, 15, 49, 10, 10, shutters=False)
    draw_warm_window(cv, 71, 49, 10, 10, shutters=False)

    # Snow-dusted outdoor wooden hay trough on right side (x=86..108, y=58..74)
    cv.outline_box(86, 61, 108, 73, c("wood", 3), c("darkwood", 0))
    cv.rect(88, 58, 106, 64, c("straw", 4))
    for sx in range(89, 105, 2):
        cv.px(sx, 57 + (sx % 3), c("straw", 5))
    cv.hline(87, 107, 64, c("cedar", 5))

    draw_snow_foundation(cv, 6, 108, 75, door_cx=cx, door_w=30, seed=94)
    return cv


def make_bld_aurora_mage_tower() -> Canvas:
    """12. `sn-f18-bld-aurora-mage-tower` (6x7 = 96x112px): octagonal blue-slate spire & levitating cyan crystal."""
    cv = Canvas(6, 7)
    cx = 48

    # Octagonal frost-stone & navy-slate tower body (3 faceted vertical faces: left, center, right, y=44..106)
    for y in range(44, 107):
        ry = (y - 44) % 6
        # Left angled facet (x=18..30)
        for x in range(18, 30):
            col = c("navy", 1) if x == 18 else (c("coolwhite", 3) if ry == 0 else c("blue", 3 if (x + y) % 5 != 0 else 4))
            cv.px(x, y, col)
        # Center front facet (x=30..66)
        for x in range(30, 66):
            if x in (30, 65):
                col = c("coolwhite", 4)  # silver-frost corner pilaster rib
            elif ry == 5:
                col = c("navy", 2)
            elif ry == 0:
                col = c("coolwhite", 3)
            else:
                col = c("kawara", 4 if x < cx else 3)
            cv.px(x, y, col)
        # Right shadowed angled facet (x=66..78)
        for x in range(66, 78):
            col = c("navy", 0) if x == 77 else (c("blue", 2) if ry == 0 else c("navy", 2 if (x + y) % 4 != 0 else 3))
            cv.px(x, y, col)

    # Glowing cyan aurora rune frieze around upper belt (y=46..52)
    cv.rect(19, 46, 77, 52, c("navy", 1))
    for rx in range(22, 75, 5):
        cv.rect(rx, 47, rx + 2, 51, c("teal", 4))
        cv.px(rx, 48, c("glass", 6))

    # Steep octagonal blue-slate & snow spire roof (y=18..45)
    _poly_fill(cv, [(cx, 18), (12, 45), (84, 45)], c("navy", 0))
    _poly_fill(cv, [(cx, 20), (15, 44), (cx, 44)], c("blue", 3))
    _poly_fill(cv, [(cx, 20), (cx, 44), (81, 44)], c("navy", 2))
    # Faceted snow pillows draped on spire
    _poly_fill(cv, [(cx, 20), (20, 38), (cx - 2, 40)], c("white", 5))
    _poly_fill(cv, [(cx, 20), (cx - 2, 39), (74, 37)], c("coolwhite", 3))
    _line(cv, cx, 19, 15, 44, c("white", 6), thick=2)
    _line(cv, cx, 19, 81, 44, c("coolwhite", 4), thick=2)
    _line(cv, cx, 20, cx, 44, c("coolwhite", 5))
    draw_icicles(cv, 15, 81, 45, max_len=4, seed=101)

    # LEVITATING CYAN AURORA CRYSTAL FINIAL (y=1..16) + orbiting mana motes!
    _poly_fill(cv, [(cx, 1), (cx - 6, 8), (cx, 15), (cx + 6, 8)], c("teal", 2))
    _poly_fill(cv, [(cx, 2), (cx - 5, 8), (cx, 14)], c("glass", 6))
    _poly_fill(cv, [(cx, 2), (cx, 14), (cx + 5, 8)], c("teal", 4))
    cv.vline(cx, 2, 14, c("white", 6))
    # Orbiting aurora sparkles
    for mx, my in ((cx - 10, 6), (cx + 10, 5), (cx - 8, 13), (cx + 9, 12)):
        cv.rect(mx, my, mx + 2, my + 2, c("teal", 5))
        cv.px(mx, my, c("white", 6))

    # Tall arched stained-glass observatory window (center y=56..74) + side lancets
    cv.outline_box(cx - 7, 56, cx + 7, 74, c("glass", 5), c("navy", 0))
    cv.rect(cx - 5, 58, cx + 5, 66, c("teal", 5))
    cv.rect(cx - 5, 66, cx + 5, 72, c("yellow", 5))
    cv.vline(cx, 57, 73, c("navy", 1))
    cv.hline(cx - 6, cx + 6, 65, c("navy", 1))

    # Grand south rune-arch portal + flanking frost-crystal obelisks
    draw_nordic_door(cv, cx, 107, w=16, h=26, double=True, arched=True, door_ramp="navy")
    for ox in (21, 71):
        _poly_fill(cv, [(ox + 2, 86), (ox, 105), (ox + 5, 105)], c("teal", 4))
        cv.vline(ox + 1, 88, 105, c("glass", 6))

    draw_snow_foundation(cv, 16, 80, 107, door_cx=cx, door_w=20, seed=103)
    return cv


def make_bld_hotspring_log_bath() -> Canvas:
    """13. `sn-f18-bld-hotspring-log-bath` (6x5 = 96x80px): cedar gable bathhouse, blue Noren & warm steam vent."""
    cv = Canvas(6, 5)
    # Aromatic warm cedar log/plank bathhouse walls (x=6..76, y=38..74) + outdoor rock onsen corner on right (x=72..92)
    draw_stone_wall(cv, 6, 69, 76, 75, "stone", frosted=True, seed=111)
    draw_log_wall(cv, 6, 38, 76, 70, ramp="cedar", accent_ramp="cedar", notch_corners=True)

    # Raised wooden steam-vent monitor on ridge (x=28..54, y=3..13) with warm rising steam wisps!
    cv.outline_box(28, 6, 54, 13, c("cedar", 3), c("darkwood", 0))
    cv.rect(26, 4, 56, 7, c("white", 6))
    for sx in range(31, 52, 4):
        cv.px(sx, 9, c("yellow", 4))
    # Rising warm steam puffs above vent
    for sx, sy in ((33, 1), (41, 0), (49, 1)):
        cv.ellipse_fill(sx, sy + 1, 2.5, 1.5, c("coolwhite", 5))
        cv.px(sx, sy, c("white", 6))

    # Cedar & dark-kawara gable roof draped in thick snow (y=10..40)
    draw_snow_roof_trapezoid(cv, 10, 40, 12, 70, 3, 79, shingle_ramp="kawara", snow_ratio=0.82, seed=113)
    draw_icicles(cv, 5, 77, 40, max_len=4, seed=113)

    # Warm lattice shoji bath window on left (x=13..26, y=47..59)
    draw_warm_window(cv, 13, 47, 13, 12, shutters=False)
    cv.vline(17, 48, 58, c("cedar", 2))
    cv.vline(21, 48, 58, c("cedar", 2))

    # South sliding cedar entrance (x=31..55, y=45..74) draped with iconic INDIGO-BLUE NOREN CURTAIN!
    draw_nordic_door(cv, 43, 75, w=22, h=28, double=True, arched=False, door_ramp="cedar")
    # Glowing amber interior visible through upper lattice & gap
    cv.rect(34, 56, 52, 71, c("yellow", 4))
    for gx in range(36, 52, 3):
        cv.vline(gx, 56, 72, c("cedar", 3))
    # 3-panel indigo-blue Noren banner hanging across top half of doorway (x=32..54, y=45..58)
    cv.hline(31, 55, 45, c("cedar", 5))  # bamboo/cedar Noren rod
    for panel_x in (32, 40, 48):
        cv.outline_box(panel_x, 46, panel_x + 6, 58, c("blue", 3), c("navy", 1))
        cv.vline(panel_x + 1, 47, 57, c("blue", 4))
        # Crisp white hot-spring wave/steam emblem on Noren
        cv.hline(panel_x + 2, panel_x + 5, 51, c("white", 6))
        cv.px(panel_x + 3, 49, c("white", 6))
        cv.px(panel_x + 2, 54, c("white", 5))
        cv.px(panel_x + 4, 54, c("white", 5))

    # Steaming outdoor rock-lined hot-spring basin attached on right (x=66..93, y=52..75)
    cv.ellipse_fill(80, 65, 13, 8, c("stone", 2))
    cv.ellipse_fill(80, 64, 11, 6, c("stone", 4))
    cv.ellipse_fill(80, 64, 8.5, 4.5, c("teal", 4))
    cv.ellipse_fill(79, 64, 6.0, 3.0, c("glass", 6))
    # Snow caps on hot-spring boulders + bamboo water spout + rising white steam wisps
    for bx, by in ((69, 60), (76, 57), (86, 58), (90, 63)):
        cv.rect(bx, by, bx + 4, by + 2, c("white", 6))
    cv.rect(65, 57, 73, 60, c("cedar", 4))  # wooden hot-water spout
    cv.vline(72, 60, 64, c("glass", 6))
    for sx, sy in ((77, 52), (83, 49), (80, 45)):
        cv.ellipse_fill(sx, sy, 2.5, 1.8, c("white", 5))
        cv.px(sx, sy - 1, c("white", 6))

    draw_snow_foundation(cv, 6, 92, 75, door_cx=43, door_w=24, seed=115)
    return cv


# ==============================================================================
# PART C — 6 FORTIFICATION & BRIDGE STRUCTURES (`type="structure"`)
# ==============================================================================


def make_str_palisade_snow_h() -> Canvas:
    """14. `sn-f18-str-palisade-snow-h` (4x3 = 64x48px): horizontal sharpened spruce log palisade with snow caps."""
    cv = Canvas(4, 3)
    # 10 thick vertical spruce logs across 64px (each 6px wide + 2px corner overlap, tileable horizontally!)
    log_xs = [0, 6, 13, 19, 26, 32, 38, 45, 51, 58]
    widths = [6, 7, 6, 7, 6, 6, 7, 6, 7, 6]
    for i, lx in enumerate(log_xs):
        lw = widths[i]
        tip_y = 5 + ((i * 3) % 4)
        cx = lx + lw // 2
        # Conical sharpened spruce stake tip capped with snow!
        _poly_fill(cv, [(cx, tip_y), (lx, tip_y + 8), (lx + lw - 1, tip_y + 8)], c("cedar", 4))
        _poly_fill(cv, [(cx, tip_y), (lx, tip_y + 5), (cx + 1, tip_y + 6)], c("white", 6))
        _poly_fill(cv, [(cx, tip_y + 1), (cx + 1, tip_y + 6), (lx + lw - 1, tip_y + 5)], c("coolwhite", 3))
        # Vertical round spruce log trunk (y=tip_y+8 .. 43)
        for y in range(tip_y + 8, 44):
            for x in range(lx, lx + lw):
                if x == lx:
                    col = c("darkwood", 0)
                elif x == lx + 1:
                    col = c("cedar", 4 if (y + i) % 5 != 0 else 3)
                elif x == lx + lw - 1:
                    col = c("darkwood", 1)
                elif x == lx + lw - 2:
                    col = c("wood", 2)
                else:
                    col = c("wood", 4 if x <= cx else 3)
                cv.px(x, y, col)

    # Heavy horizontal lashing beams & hemp rope bindings across front
    for by in (20, 34):
        cv.rect(0, by, 64, by + 4, c("darkwood", 1))
        cv.hline(0, 64, by + 1, c("wood", 4))
        cv.hline(0, 64, by + 2, c("wood", 3))
        for lx in log_xs:
            cv.rect(lx + 1, by, lx + 4, by + 4, c("straw", 4))
            cv.px(lx + 2, by + 1, c("straw", 5))

    # Snowdrifts banked along base (y=40..46) + contact shadow
    cv.drop_shadow(0, 44, 64, 47, c("coolwhite", 0))
    for x in range(64):
        sh = 3 + (_h2(x // 3, 1, 121) % 3)
        for dy in range(sh):
            yy = 44 - dy
            cv.px(x, yy, c("coolwhite", 2) if dy == 0 else (c("white", 6) if dy == sh - 1 else c("white", 4)))
    return cv


def make_str_palisade_snow_v() -> Canvas:
    """15. `sn-f18-str-palisade-snow-v` (2x4 = 32x64px): vertical timber palisade wall."""
    cv = Canvas(2, 4)
    # 3/4 view of a north-south spruce log palisade wall (x=7..25, y=0..64):
    # Left sunlit vertical log flank (x=7..14), central snow-capped stake ridge (x=11..21),
    # right shadowed log flank & bracing beam (x=19..25), and full front-end stake face at south end (y=42..61)!
    for y in range(0, 62):
        for x in range(8, 24):
            if x in (8, 23):
                col = c("darkwood", 0)
            elif x in (9, 10):
                col = c("cedar", 4 if (y // 6) % 2 == 0 else 3)
            elif x in (11, 12):
                col = c("wood", 4)
            elif x in (20, 21, 22):
                col = c("wood", 2 if x < 22 else 1)
            else:
                col = c("wood", 3)
            cv.px(x, y, col)
        # Horizontal log-ring / lashing joints every 10px along side flanks
        if y % 10 in (8, 9):
            cv.hline(9, 12, y, c("straw", 4 if y % 10 == 8 else 3))
            cv.hline(20, 23, y, c("wood", 1))

    # Staggered snow-capped stake tips stepping down the ridge crest (y=0..44), leaving front stake trunk (y=44..61) clearly visible!
    for i in range(6):
        ty = i * 7
        cx = 15 + (1 if i % 2 else -1)
        # Darkwood stake shoulder + conical snow cap
        cv.hline(11, 21, ty + 5, c("darkwood", 1))
        _poly_fill(cv, [(cx, ty), (10, ty + 4), (21, ty + 4)], c("coolwhite", 3))
        _poly_fill(cv, [(cx, ty), (10, ty + 4), (cx + 1, ty + 4)], c("white", 6))
        cv.hline(11, 20, ty + 4, c("coolwhite", 2))

    # Front-most south stake cylinder & lashing ropes (y=44..61) so 3/4 vertical height is unmistakable
    for x in range(9, 23):
        for y in range(45, 61):
            if x in (9, 15, 22):
                col = c("darkwood", 0)
            elif x in (10, 16):
                col = c("cedar", 4)
            elif x in (14, 21):
                col = c("wood", 2)
            else:
                col = c("wood", 3)
            cv.px(x, y, col)
    for by in (48, 56):
        cv.rect(9, by, 23, by + 3, c("straw", 4))
        cv.hline(9, 23, by + 2, c("wood", 2))

    # Snowbanks hugging east, west & south foot of vertical palisade
    for y in range(62):
        sw = 2 + (_h2(1, y // 5, 131) % 2)
        for dx in range(sw):
            cv.px(8 - 1 - dx, y, c("white", 5 if dx == 0 else 6))
            cv.px(23 + dx, y, c("coolwhite", 3 if dx == 0 else 1))
    cv.rect(8, 60, 24, 63, c("white", 5))
    cv.hline(9, 23, 60, c("white", 6))
    cv.hline(8, 24, 63, c("coolwhite", 0))
    return cv


def make_str_horn_arch_gate() -> Canvas:
    """16. `sn-f18-str-horn-arch-gate` (6x4 = 96x64px): mammoth-tusk northern gatehouse (center 2 cols passable!)."""
    cv = Canvas(6, 4)
    # Center 2 cols (x=32..64) MUST remain open gateway on lower rows (y=26..64) so characters walk straight through!

    # Left bastion tower pier (cols 0..1: x=4..32, y=14..61) & Right bastion tower pier (cols 4..5: x=64..92, y=14..61)
    for px0, px1 in ((4, 32), (64, 92)):
        draw_stone_wall(cv, px0, 46, px1, 61, "stone", frosted=True, seed=141 + px0)
        draw_log_wall(cv, px0 + 1, 18, px1 - 1, 47, ramp="wood", accent_ramp="cedar", notch_corners=True)
        # Flat snow-topped bastion platform + blazing iron brazier on each pier!
        cv.outline_box(px0, 13, px1, 20, c("wood", 3), c("darkwood", 0))
        cv.rect(px0 + 2, 12, px1 - 2, 16, c("white", 5))
        cv.hline(px0 + 3, px1 - 3, 12, c("white", 6))
        draw_brazier(cv, (px0 + px1) // 2, 10, r=5)

    # Overhead snow-draped timber lintel bridge spanning x=26..70, y=12..25 (solely in rows 0..1!)
    cv.outline_box(26, 14, 70, 25, c("wood", 3), c("darkwood", 0))
    cv.rect(28, 11, 68, 15, c("white", 5))
    cv.hline(29, 67, 11, c("white", 6))
    draw_icicles(cv, 32, 64, 25, max_len=4, seed=145)
    # Carved clan skull/shield emblem at arch keystone (x=44..52, y=16..24)
    cv.ellipse_fill(48, 20, 4, 4, c("red", 3))
    cv.ellipse_fill(48, 20, 2, 2, c("yellow", 5))

    # COLOSSAL CURVED IVORY MAMMOTH TUSKS with crisp dark outline & iron collars!
    tusk_pts: list[tuple[int, int, int]] = []
    for t in range(52):
        u = t / 51.0
        lx = round(23 - 6 * math.sin(u * math.pi * 0.85) + 23 * (u ** 1.85))
        ty = round(56 - 52 * (u ** 0.86))
        r = max(1, round(3.0 * (1.0 - 0.65 * u)))
        tusk_pts.append((lx, ty, r))

    # Pass 1: crisp darkwood/ink casing outline around both tusks
    for lx, ty, r in tusk_pts:
        rx = 95 - lx
        cv.ellipse_fill(lx, ty, r + 1.1, r + 1.1, c("darkwood", 0))
        cv.ellipse_fill(rx, ty, r + 1.1, r + 1.1, c("darkwood", 0))

    # Pass 2: sculpted ivory tusk body, sunlit upper edge & wrought-iron binding bands
    for idx, (lx, ty, r) in enumerate(tusk_pts):
        u = idx / 51.0
        rx = 95 - lx
        is_band = abs(u - 0.22) < 0.035 or abs(u - 0.52) < 0.035 or abs(u - 0.78) < 0.035
        if is_band:
            cv.ellipse_fill(lx, ty, r + 0.3, r + 0.3, c("steel", 2))
            cv.px(lx - 1, ty - 1, c("steel", 5))
            cv.ellipse_fill(rx, ty, r + 0.3, r + 0.3, c("steel", 2))
            cv.px(rx - 1, ty - 1, c("steel", 5))
        else:
            cv.ellipse_fill(lx, ty, r + 0.2, r + 0.2, c("cream", 4))
            cv.ellipse_fill(lx - 0.5, ty - 0.5, max(0.8, r - 0.6), max(0.8, r - 0.6), c("cream", 6))
            cv.ellipse_fill(rx, ty, r + 0.2, r + 0.2, c("cream", 4))
            cv.ellipse_fill(rx - 0.5, ty - 0.5, max(0.8, r - 0.6), max(0.8, r - 0.6), c("cream", 6))

    for px0, px1 in ((4, 32), (64, 92)):
        draw_snow_foundation(cv, px0, px1, 61, door_cx=None, seed=143 + px0)

    return cv


def make_str_frost_stone_wall_h() -> Canvas:
    """17. `sn-f18-str-frost-stone-wall-h` (4x2 = 64x32px): granite wall with snow-drifted crenellations."""
    cv = Canvas(4, 2)
    # 3/4 top wall-walk thickness (y=5..13) + vertical dressed granite face (y=13..28)
    draw_stone_wall(cv, 0, 12, 64, 29, "stone", frosted=True, seed=151)
    # Make left/right edges seamless horizontally (no vertical black border at x=0/63!)
    for y in range(12, 29):
        ry = (y - 12) % 5
        for x in (0, 63):
            cv.px(x, y, c("stone", 1 if ry == 4 else (5 if ry == 0 else 3)))

    # Recessed snow-dusted wall-walk top (y=7..13)
    cv.rect(0, 7, 64, 13, c("coolwhite", 3))
    cv.hline(0, 64, 12, c("ink", 0))

    # 4 crenellated merlons across 64px (repeating every 16px for crisp horizontal tiling!)
    for mx in (1, 17, 33, 49):
        cv.outline_box(mx, 3, mx + 11, 11, c("stone", 3), c("ink", 0))
        # Fluffy snow pillow crowning each merlon
        cv.rect(mx + 1, 2, mx + 10, 6, c("white", 5))
        cv.hline(mx + 2, mx + 9, 2, c("white", 6))
        cv.hline(mx + 1, mx + 10, 6, c("coolwhite", 3))

    draw_icicles(cv, 0, 64, 13, max_len=3, seed=153)
    # Snow-drifted base along y=26..31
    cv.drop_shadow(0, 29, 64, 31, c("coolwhite", 0))
    for x in range(64):
        sh = 2 + (_h2(x // 4, 2, 155) % 3)
        for dy in range(sh):
            yy = 29 - dy
            cv.px(x, yy, c("coolwhite", 2) if dy == 0 else (c("white", 6) if dy == sh - 1 else c("white", 5)))
    return cv


def make_str_glacial_ice_bridge_h() -> Canvas:
    """18. `sn-f18-str-glacial-ice-bridge-h` (6x3 = 96x48px): translucent-look sculpted ice arch bridge & rune pillars."""
    cv = Canvas(6, 3)
    # Walkable arched crystal deck spanning x=0..96 across middle band (y=12..31) with slight graceful arch!
    for x in range(96):
        arch = int(3.5 * math.sin((x / 95.0) * math.pi))
        deck_top = 13 - arch
        deck_bot = 31 - arch

        # North crystal balustrade rail (y = deck_top - 5 .. deck_top)
        cv.px(x, deck_top - 5, c("white", 6))
        cv.px(x, deck_top - 4, c("glass", 6))
        cv.px(x, deck_top - 3, c("glass", 5 if x % 8 != 0 else 3))
        cv.px(x, deck_top - 2, c("blue", 4))
        cv.px(x, deck_top - 1, c("glass", 3))

        # Walkable faceted ice deck (y = deck_top .. deck_bot)
        for y in range(deck_top, deck_bot):
            ly = y - deck_top
            if x % 12 == 0:
                col = c("glass", 4)
            elif (x + ly) % 11 in (0, 1) and 4 <= ly <= 13:
                col = c("white", 5)  # specular ice refraction streak
            elif ly in (7, 8, 9) and (x % 12 in (4, 5, 6, 7)):
                col = c("teal", 5)  # carved glowing cyan deck rune!
            else:
                col = c("glass", 5 if ly < 9 else 6) if (x // 12) % 2 == 0 else c("coolwhite", 4)
            cv.px(x, y, col)

        # South crystal balustrade rail + sculpted ice arch spandrel underneath!
        cv.px(x, deck_bot, c("white", 6))
        cv.px(x, deck_bot + 1, c("glass", 6))
        cv.px(x, deck_bot + 2, c("glass", 4))
        cv.px(x, deck_bot + 3, c("glass", 2))

        # Vaulted ice arch thickness underneath (thickest at abutments x=0..18 & x=78..95, thin high arch in center!)
        vault_depth = round(12 - 8.5 * math.sin((x / 95.0) * math.pi))
        for dy in range(4, 4 + vault_depth):
            yy = deck_bot + dy
            if yy < 48:
                if dy == 4 + vault_depth - 1:
                    col = c("glass", 1)
                elif (x + dy) % 7 == 0:
                    col = c("glass", 5)
                else:
                    col = c("blue", 3 if dy < 7 else 2)
                cv.px(x, yy, col)

        # Hanging icicles under arch rib
        if x % 4 == 1 and 14 <= x <= 82:
            ic_y = deck_bot + 4 + vault_depth
            cv.px(x, min(47, ic_y), c("glass", 6))
            if ic_y + 1 < 48:
                cv.px(x, ic_y + 1, c("white", 6))

    # 4 Sculpted Rune Crystal Pillars at bridge corners (north & south ends at x=3..11 and x=85..93)
    for px0 in (3, 85):
        for py0 in (3, 24):
            cv.outline_box(px0, py0, px0 + 8, py0 + 14, c("blue", 3), c("glass", 1))
            _poly_fill(cv, [(px0 + 4, py0 - 4), (px0, py0 + 1), (px0 + 7, py0 + 1)], c("glass", 6))
            cv.vline(px0 + 2, py0 - 2, py0 + 12, c("white", 6))
            # Glowing cyan rune core on each pillar
            cv.rect(px0 + 3, py0 + 4, px0 + 6, py0 + 9, c("teal", 5))
            cv.px(px0 + 4, py0 + 6, c("white", 6))
    return cv


def make_str_timber_creek_bridge_v() -> Canvas:
    """19. `sn-f18-str-timber-creek-bridge-v` (3x5 = 48x80px): vertical plank bridge with snow-dusted rope/post rails."""
    cv = Canvas(3, 5)
    # Heavy longitudinal stringer beams underneath edges (x=8..12 and x=36..40, y=0..80)
    cv.rect(8, 0, 13, 80, c("darkwood", 1))
    cv.rect(35, 0, 40, 80, c("darkwood", 1))

    # 16 sturdy horizontal cross-planks (5px each across y=0..80, x=9..39) -> center col x=16..32 wide open!
    for p_idx in range(16):
        y0 = p_idx * 5
        for dy in range(5):
            y = y0 + dy
            for x in range(9, 39):
                if x in (9, 38):
                    col = c("darkwood", 0)
                elif dy == 4:
                    col = c("darkwood", 1)  # gap between bridge planks
                elif dy == 0:
                    col = c("cedar", 4 if (x + p_idx) % 4 != 0 else 3)
                else:
                    col = c("wood", 4 if (p_idx % 2 == 0) else 3) if 14 <= x <= 33 else c("wood", 3)
                cv.px(x, y, col)

        # Light snow drifts dusted along left & right curb edges of planks (leaving center tread clear!)
        for sx in (10, 11, 12, 35, 36, 37):
            if _h2(sx, p_idx, 161) % 3 != 0:
                cv.px(sx, y0 + 1, c("white", 5 if sx < 24 else 4))
                if sx in (10, 37):
                    cv.px(sx, y0 + 2, c("coolwhite", 3))

    # 4 pairs of snow-capped timber handrail posts along left (x=5..11) & right (x=37..43)
    post_ys = [4, 26, 48, 70]
    for py in post_ys:
        for px0 in (5, 37):
            cv.outline_box(px0, py - 4, px0 + 6, py + 7, c("wood", 3), c("darkwood", 0))
            cv.vline(px0 + 1, py - 2, py + 6, c("cedar", 4))
            # Fluffy white snow cap on top of post
            cv.rect(px0 + 1, py - 5, px0 + 5, py - 2, c("white", 6))
            cv.hline(px0 + 1, px0 + 5, py - 2, c("coolwhite", 3))

    # Sagging twisted hemp guard ropes connecting the posts on left & right rails
    for seg in range(len(post_ys) - 1):
        ya = post_ys[seg] - 1
        yb = post_ys[seg + 1] - 1
        for y in range(ya, yb):
            u = (y - ya) / max(1, yb - ya)
            sag_x = round(1.5 * math.sin(u * math.pi))
            for base_x in (7 + sag_x, 39 - sag_x):
                cv.px(base_x, y, c("straw", 4 if y % 2 == 0 else 3))
                cv.px(base_x + 1, y, c("wood", 2))
                if y % 3 == 0:
                    cv.px(base_x, y - 1, c("white", 5))  # snow frosting on rope
    return cv


# ==============================================================================
# MANIFEST & VERIFICATION ENTRY POINT
# ==============================================================================


def build_all() -> list[dict]:
    return [
        # --- Part A: 3 Seamless 4x4 Floors (`type="terrain"`, `place="ground"`) ---
        {
            "id": "sn-f18-ter-nordic-plank",
            "name": "북방 통나무 연회장 마루",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["snow-north", "terrain", "floor", "indoor", "wood", "plank", "nordic"],
            "description": "북방 연회장·산장 실내의 따뜻한 적삼목·소나무 널마루 바닥 (4x4 심리스).",
            "canvas": make_ter_nordic_plank(),
        },
        {
            "id": "sn-f18-ter-runic-flagstone",
            "name": "설원 요새 현무암 석판 바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["snow-north", "terrain", "floor", "stone", "flagstone", "rune", "fortress"],
            "description": "살얼음 서리와 은은한 북방 룬 문양이 새겨진 현무암 석판 바닥 (4x4 심리스).",
            "canvas": make_ter_runic_flagstone(),
        },
        {
            "id": "sn-f18-ter-glacial-crystal",
            "name": "빙하 수정 신전 바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["snow-north", "terrain", "floor", "ice", "crystal", "temple", "glacial"],
            "description": "창백한 빙하빛 결정면이 반사되는 수정 신전·마탑 바닥 타일 (4x4 심리스).",
            "canvas": make_ter_glacial_crystal(),
        },
        # --- Part B: 10 Nordic / Frostland Buildings (`type="building"`) ---
        {
            "id": "sn-f18-bld-jarl-mead-hall",
            "name": "북방 족장 대연회장 미드홀",
            "type": "building",
            "w": 9,
            "h": 7,
            "tags": ["snow-north", "building", "mead-hall", "jarl", "viking", "longhouse"],
            "description": "용머리 박공 장식과 처마 원형 방패열·조각 룬 대문이 달린 북방 족장 대연회장 미드홀.",
            "canvas": make_bld_jarl_mead_hall(),
        },
        {
            "id": "sn-f18-bld-stave-sanctuary",
            "name": "설원 목조 첨탑 성당",
            "type": "building",
            "w": 7,
            "h": 7,
            "tags": ["snow-north", "building", "church", "stave", "sanctuary", "nordic"],
            "description": "다층 급경사 목조 지붕과 용머리 추녀·아치형 참나무 문이 있는 노르웨이풍 목조 첨탑 성당.",
            "canvas": make_bld_stave_sanctuary(),
        },
        {
            "id": "sn-f18-bld-dwarven-frost-forge",
            "name": "빙산 드워프 대장간",
            "type": "building",
            "w": 7,
            "h": 6,
            "tags": ["snow-north", "building", "forge", "smithy", "dwarven", "granite"],
            "description": "중후한 화강석·강철 벙커 외벽과 용암 불꽃 굴뚝·룬 상인방이 있는 빙산 드워프 대장간.",
            "canvas": make_bld_dwarven_frost_forge(),
        },
        {
            "id": "sn-f18-bld-hunter-fur-lodge",
            "name": "설원 사냥꾼 길드 산장",
            "type": "building",
            "w": 6,
            "h": 5,
            "tags": ["snow-north", "building", "lodge", "hunter", "guild", "cabin"],
            "description": "귀틀집 통나무 벽과 눈 덮인 박공 지붕, 포치 위 거대 엘크 뿔 장식이 걸린 설원 사냥꾼 길드 산장.",
            "canvas": make_bld_hunter_fur_lodge(),
        },
        {
            "id": "sn-f18-bld-icefisher-boathouse",
            "name": "얼음호수 어부 선착 오두막",
            "type": "building",
            "w": 6,
            "h": 5,
            "tags": ["snow-north", "building", "boathouse", "fisher", "cabin", "lake"],
            "description": "그물과 부표·고드름 처마·세워 둔 얼음썰매가 있는 얼음호수 어부 선착 오두막.",
            "canvas": make_bld_icefisher_boathouse(),
        },
        {
            "id": "sn-f18-bld-glacial-watchtower",
            "name": "북벽 성채 봉화 망루",
            "type": "building",
            "w": 5,
            "h": 7,
            "tags": ["snow-north", "building", "watchtower", "beacon", "fortress", "tower"],
            "description": "서리 낀 석조 탑신과 목조 돌출 망대·옥상 대형 봉화 화로가 타오르는 북벽 성채 봉화 망루.",
            "canvas": make_bld_glacial_watchtower(),
        },
        {
            "id": "sn-f18-bld-alpine-hearth-inn",
            "name": "눈보라 고개 여관 설화정",
            "type": "building",
            "w": 7,
            "h": 6,
            "tags": ["snow-north", "building", "inn", "tavern", "alpine", "hearth"],
            "description": "1층 석조·2층 하프팀버 외벽과 두꺼운 설원 지붕·돌굴뚝·등불 간판이 달린 눈보라 고개 여관 설화정.",
            "canvas": make_bld_alpine_hearth_inn(),
        },
        {
            "id": "sn-f18-bld-reindeer-timber-barn",
            "name": "순록·썰매개 목조 축사",
            "type": "building",
            "w": 7,
            "h": 5,
            "tags": ["snow-north", "building", "barn", "reindeer", "stable", "livestock"],
            "description": "건초 다락창과 X자 양개 대문·여물통이 갖춰진 넓은 A프레임 순록·썰매개 목조 축사.",
            "canvas": make_bld_reindeer_timber_barn(),
        },
        {
            "id": "sn-f18-bld-aurora-mage-tower",
            "name": "오로라 룬 마탑",
            "type": "building",
            "w": 6,
            "h": 7,
            "tags": ["snow-north", "building", "mage-tower", "aurora", "rune", "magic"],
            "description": "청슬레이트 팔각 첨탑 위에 청록 마력 수정이 부유하는 설원 오로라 룬 마탑.",
            "canvas": make_bld_aurora_mage_tower(),
        },
        {
            "id": "sn-f18-bld-hotspring-log-bath",
            "name": "설원 노천온천 목욕탕",
            "type": "building",
            "w": 6,
            "h": 5,
            "tags": ["snow-north", "building", "hotspring", "bathhouse", "onsen", "cedar"],
            "description": "수증기 환기창과 남색 노렌 천·김이 피어오르는 노천 탕이 딸린 설원 적삼목 온천 목욕탕.",
            "canvas": make_bld_hotspring_log_bath(),
        },
        # --- Part C: 6 Fortification & Bridge Structures (`type="structure"`) ---
        {
            "id": "sn-f18-str-palisade-snow-h",
            "name": "눈 덮인 통나무 성책 가로",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["snow-north", "structure", "palisade", "wall", "defense", "horizontal"],
            "description": "뾰족하게 깎은 가문비나무 말뚝 끝에 눈이 소복이 쌓인 북방 통나무 성책 가로벽.",
            "canvas": make_str_palisade_snow_h(),
        },
        {
            "id": "sn-f18-str-palisade-snow-v",
            "name": "눈 덮인 통나무 성책 세로",
            "type": "structure",
            "w": 2,
            "h": 4,
            "tags": ["snow-north", "structure", "palisade", "wall", "defense", "vertical"],
            "description": "남북 방향으로 이어지는 눈 덮인 북방 가문비나무 통나무 성책 세로벽.",
            "canvas": make_str_palisade_snow_v(),
        },
        {
            "id": "sn-f18-str-horn-arch-gate",
            "name": "맘모스 뿔 북방 성문",
            "type": "structure",
            "w": 6,
            "h": 4,
            "block": [
                [0, 1], [1, 1], [4, 1], [5, 1],
                [0, 2], [1, 2], [4, 2], [5, 2],
                [0, 3], [1, 3], [4, 3], [5, 3],
            ],
            "tags": ["snow-north", "structure", "gate", "arch", "mammoth", "fortress"],
            "description": "거대한 상아 맘모스 뿔 아치와 화로 망루가 세워진 북방 성문 (중앙 2열 통행 가능).",
            "canvas": make_str_horn_arch_gate(),
        },
        {
            "id": "sn-f18-str-frost-stone-wall-h",
            "name": "설원 석조 흉벽 가로",
            "type": "structure",
            "w": 4,
            "h": 2,
            "tags": ["snow-north", "structure", "wall", "battlement", "stone", "horizontal"],
            "description": "총안 머론마다 두꺼운 눈더미와 고드름이 맺힌 설원 화강석 석조 흉벽 가로.",
            "canvas": make_str_frost_stone_wall_h(),
        },
        {
            "id": "sn-f18-str-glacial-ice-bridge-h",
            "name": "얼음 결정 아치교 가로",
            "type": "structure",
            "w": 6,
            "h": 3,
            "block": [
                [0, 0], [1, 0], [2, 0], [3, 0], [4, 0], [5, 0],
                [0, 2], [1, 2], [2, 2], [3, 2], [4, 2], [5, 2],
            ],
            "tags": ["snow-north", "structure", "bridge", "ice", "crystal", "horizontal"],
            "description": "발광 룬 기둥과 투명한 결정 질감 아치 난간으로 조각된 빙하 얼음 아치교 가로.",
            "canvas": make_str_glacial_ice_bridge_h(),
        },
        {
            "id": "sn-f18-str-timber-creek-bridge-v",
            "name": "눈 쌓인 통나무 다리 세로",
            "type": "structure",
            "w": 3,
            "h": 5,
            "block": [
                [0, 0], [2, 0],
                [0, 1], [2, 1],
                [0, 2], [2, 2],
                [0, 3], [2, 3],
                [0, 4], [2, 4],
            ],
            "tags": ["snow-north", "structure", "bridge", "timber", "creek", "vertical"],
            "description": "눈 덮인 기둥과 밧줄 난간이 양옆을 지키는 설원 개울 통나무 널다리 세로.",
            "canvas": make_str_timber_creek_bridge_v(),
        },
    ]


def main() -> None:
    items = build_all()
    assert len(items) == 19, f"Expected 19 pieces, got {len(items)}"
    # Strictly assert 100% opacity on all 3 ground tiles before staging
    for it in items:
        if it.get("place") == "ground":
            cv: Canvas = it["canvas"]
            for y in range(cv.h):
                for x in range(cv.w):
                    assert cv.get(x, y)[3] == 255, f"{it['id']} has transparent pixel at ({x},{y})"
    verify_and_publish("a10", "snow-north", items)


if __name__ == "__main__":
    main()
