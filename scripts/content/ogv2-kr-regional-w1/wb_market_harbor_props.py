#!/usr/bin/env python3
"""Worker B — Wave 1 Korean Regional Cities Market & Harbor Props (6 sprites).

Pure 1-pass high-craft pixel-art generator locked to `fable-city.json`:
  1. mc-prop-kr-oiljang-tent-a.png    (48x32, 3x2, >= 34 colors)
  2. mc-prop-kr-oiljang-tent-b.png    (48x32, 3x2, >= 32 colors)
  3. mc-prop-kr-fertilizer-pallet.png (32x32, 2x2, >= 24 colors)
  4. mc-prop-kr-fish-tank-blue.png    (32x32, 2x2, >= 26 colors)
  5. mc-prop-kr-icebox-stack.png      (32x32, 2x2, >= 22 colors)
  6. mc-prop-kr-hill-railing.png      (32x16, 2x1, >= 18 colors, seamless 32px)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from common import Canvas, PB, RGBA, color_temp_stats, h2, save_and_verify  # noqa: E402


def _ellipse_fill(cv: Canvas, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
    x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
    y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                cv.set(x, y, col)


# ---------------------------------------------------------------------------
# 1. mc-prop-kr-oiljang-tent-a.png (48x32, 3x2, target >= 34 unique colors)
# ---------------------------------------------------------------------------
def _draw_cabbage(cv: Canvas, cx: int, cy: int, salt: int) -> None:
    """Sculpt a 6x5 crinkled Korean napa cabbage head with white leaf ribs."""
    for dy in range(-2, 3):
        for dx in range(-3, 3):
            dist = (dx + 0.3) ** 2 / 7.2 + (dy + 0.1) ** 2 / 5.4
            if dist > 1.05:
                continue
            x, y = cx + dx, cy + dy
            n = h2(x, y, salt)
            if dist > 0.82 and n > 72:
                continue
            if dist > 0.80:
                col = PB.c("foliage", 1) if dy >= 1 or dx >= 1 else PB.c("green", 2)
            elif dx >= 0 and dy >= 0 and (dx + dy >= 1):
                if dx == 1 and dy == 1:
                    col = PB.c("white", 6)
                elif (dx + dy) % 2 == 0:
                    col = PB.c("coolwhite", 5)
                else:
                    col = PB.c("midori", 6)
            elif dx <= -1 and dy <= 0:
                col = PB.c("green", 4 if n < 55 else 5)
            else:
                col = PB.c("foliage", 4 if n < 50 else 5) if n % 2 == 0 else PB.c("midori", 4)
            cv.set(x, y, col)
    cv.set(cx + 1, cy + 1, PB.c("white", 6))
    cv.set(cx, cy + 1, PB.c("coolwhite", 4))
    cv.set(cx - 1, cy - 1, PB.c("green", 5))
    cv.set(cx + 2, cy + 2, PB.c("foliage", 0))


def _draw_daikon(cv: Canvas, x0: int, y0: int, salt: int) -> None:
    """Sculpt a plump diagonal Korean radish (조선무) with green crown & leafy top."""
    cv.set(x0 - 1, y0 - 1, PB.c("green", 3))
    cv.set(x0, y0 - 1, PB.c("foliage", 4))
    cv.set(x0 - 2, y0, PB.c("foliage", 2))
    cv.set(x0 - 1, y0, PB.c("green", 4))
    cv.set(x0, y0, PB.c("midori", 6))
    cv.set(x0 + 1, y0, PB.c("white", 6))
    cv.set(x0, y0 + 1, PB.c("coolwhite", 4))
    cv.set(x0 + 1, y0 + 1, PB.c("white", 6))
    cv.set(x0 + 2, y0 + 1, PB.c("white", 5))
    cv.set(x0 + 1, y0 + 2, PB.c("coolwhite", 2))
    cv.set(x0 + 2, y0 + 2, PB.c("coolwhite", 4 if salt % 2 == 0 else 5))
    cv.set(x0 + 3, y0 + 2, PB.c("coolwhite", 3))


def build_oiljang_tent_a() -> None:
    cv = Canvas(48, 32)

    # 1) 2-step asphalt ground shadow (outer penumbra + inner core)
    _ellipse_fill(cv, 24.5, 28.6, 21.5, 2.3, PB.c("asphalt", 2))
    cv.rect(4, 28, 45, 29, PB.c("asphalt", 1))
    cv.rect(6, 27, 43, 28, PB.c("asphalt", 0))
    _ellipse_fill(cv, 17.0, 29.3, 7.0, 1.6, PB.c("asphalt", 1))
    _ellipse_fill(cv, 17.0, 29.0, 5.8, 1.3, PB.c("asphalt", 0))

    # 2) Under-canopy steel scissor truss & rear poles (y=13..17)
    for y in range(13, 18):
        cv.set(8, y, PB.c("steel", 2))
        cv.set(9, y, PB.c("kuro", 1))
        cv.set(39, y, PB.c("steel", 2))
        cv.set(40, y, PB.c("kuro", 1))
    cv.hline(6, 41, 14, PB.c("kuro", 1))
    for x in range(8, 40):
        if (x % 6) in (0, 1):
            cv.set(x, 13, PB.c("steel", 3))
            cv.set(x + 1, 14, PB.c("steel", 2))
        else:
            cv.set(x, 13, PB.c("navy", 0))

    # 3) Tilted display table bed & draped cobalt-blue PE tarp skirt (y=15..27)
    for y in range(15, 23):
        inset = max(0, (20 - y) // 2)
        cv.hline(5 + inset, 42 - inset, y, PB.c("navy", 0) if y < 18 else PB.c("kuro", 0))

    cv.hline(5, 42, 22, PB.c("blue", 4))
    for x in range(5, 43):
        if (x - 5) % 7 == 0:
            cv.set(x, 22, PB.c("steel", 5))
        elif (x % 5) in (1, 2):
            cv.set(x, 22, PB.c("blue", 5))
        hem_y = 27 if ((x + 1) % 6) in (0, 1, 2, 3) else 26
        for y in range(23, hem_y + 1):
            pleat = (x + (y - 23) // 2) % 6
            if y == hem_y:
                col = PB.c("kuro", 0) if pleat in (0, 5) else PB.c("navy", 1)
            elif pleat == 1:
                col = PB.c("blue", 4) if y <= 24 else PB.c("blue", 3)
            elif pleat in (2, 3):
                col = PB.c("blue", 2 if y <= 25 else 1)
            elif pleat == 4:
                col = PB.c("navy", 2)
            else:
                col = PB.c("navy", 1 if y == 23 else 0)
            cv.set(x, y, col)

    # 4) Individually pixel-sculpted Korean produce clusters on table (y=15..22)
    for idx, (cx, cy) in enumerate(((9, 17), (14, 17), (19, 17), (8, 20), (13, 20), (18, 20))):
        _draw_cabbage(cv, cx, cy, 10 + idx * 7)

    for idx, (rx, ry) in enumerate(((22, 16), (25, 16), (21, 19), (24, 19), (26, 18))):
        _draw_daikon(cv, rx, ry, 31 + idx * 5)

    # Woven market basket mounded with crimson chili peppers (x=29..36)
    _ellipse_fill(cv, 32.5, 20.3, 3.8, 1.9, PB.c("wood", 1))
    _ellipse_fill(cv, 32.5, 19.8, 3.6, 1.6, PB.c("wood", 2))
    cv.hline(30, 35, 21, PB.c("cha", 2))
    chili_pts = (
        (30, 19, "red", 3), (31, 19, "red", 4), (32, 19, "aka", 2), (33, 19, "red", 3), (34, 19, "maple", 3), (35, 19, "red", 2),
        (30, 18, "aka", 3), (31, 18, "red", 5), (32, 18, "red", 3), (33, 18, "aka", 4), (34, 18, "red", 4), (35, 18, "maple", 2),
        (31, 17, "red", 3), (32, 17, "pink", 5), (33, 17, "red", 4), (34, 17, "aka", 2),
        (32, 16, "red", 3), (33, 16, "green", 3), (30, 20, "maple", 3), (32, 20, "red", 4), (34, 20, "aka", 3),
    )
    for px, py, rmp, ridx in chili_pts:
        cv.set(px, py, PB.c(rmp, ridx))
    cv.set(31, 18, PB.c("white", 6))
    cv.set(30, 17, PB.c("green", 3))

    # Tied scallion / green-onion bundles on right (x=36..41)
    for bx, by in ((37, 20), (39, 20), (38, 18)):
        cv.set(bx - 1, by + 1, PB.c("white", 6))
        cv.set(bx, by + 1, PB.c("coolwhite", 4))
        cv.set(bx, by, PB.c("red", 3))
        cv.set(bx + 1, by - 1, PB.c("green", 4))
        cv.set(bx + 2, by - 2, PB.c("green", 3))
        cv.set(bx + 1, by - 2, PB.c("teal", 4))
        cv.set(bx + 2, by - 1, PB.c("foliage", 3))

    # Crisp 3x2 white price cards (proportionate so produce clusters stay unobstructed)
    for tx, ty in ((15, 15), (32, 15)):
        cv.rect(tx, ty, tx + 2, ty + 1, PB.c("white", 6))
        cv.set(tx + 1, ty, PB.c("red", 3))
        cv.set(tx + 2, ty + 1, PB.c("blue", 3))
        cv.set(tx + 1, ty + 2, PB.c("steel", 4))

    # 5) Front floor: round blue rubber basin (다라이) + slatted produce crate
    _ellipse_fill(cv, 16.5, 27.6, 5.8, 2.5, PB.c("kuro", 0))
    _ellipse_fill(cv, 16.5, 27.3, 5.4, 2.2, PB.c("blue", 2))
    _ellipse_fill(cv, 16.5, 26.6, 5.2, 1.8, PB.c("blue", 4))
    _ellipse_fill(cv, 16.5, 26.5, 4.1, 1.2, PB.c("navy", 0))
    for rx in range(13, 21):
        cv.set(rx, 25, PB.c("blue", 5 if rx < 18 else 4))
    cv.set(14, 26, PB.c("glass", 5))
    cv.set(15, 26, PB.c("green", 4))
    cv.set(16, 26, PB.c("green", 5))
    cv.set(17, 26, PB.c("white", 6))
    cv.set(18, 26, PB.c("foliage", 4))
    cv.set(19, 26, PB.c("glass", 6))
    cv.set(15, 27, PB.c("green", 3))
    cv.set(17, 27, PB.c("coolwhite", 5))
    cv.hline(14, 19, 28, PB.c("blue", 3))

    cv.rect(27, 25, 34, 29, PB.c("kuro", 0))
    cv.rect(28, 26, 33, 28, PB.c("blue", 3))
    cv.hline(28, 33, 25, PB.c("blue", 4))
    cv.vline(33, 26, 28, PB.c("blue", 1))
    cv.set(29, 27, PB.c("navy", 0))
    cv.set(31, 27, PB.c("navy", 0))
    cv.set(29, 25, PB.c("white", 6))
    cv.set(30, 25, PB.c("coolwhite", 4))
    cv.set(31, 25, PB.c("green", 4))
    cv.set(32, 24, PB.c("foliage", 4))

    # 6) Front tubular steel tent poles (x=3..4, x=43..44, y=13..29) + LED bulb
    for px in (3, 43):
        for y in range(13, 29):
            cv.set(px, y, PB.c("steel", 5 if y % 5 != 0 else 6))
            cv.set(px + 1, y, PB.c("steel", 2))
        cv.set(px, 29, PB.c("kuro", 1))
        cv.set(px + 1, 29, PB.c("kuro", 0))
    cv.set(24, 13, PB.c("kuro", 1))
    cv.set(24, 14, PB.c("white", 6))
    cv.set(25, 14, PB.c("glass", 6))

    # 7) 3/4 Pitched Folding Gazebo Canopy (y=1..14) with smooth ridge & 7 stripes
    for y in range(2, 11):
        t = (y - 2) / 8.0
        sag_in = 0.65 * math.sin(t * math.pi)
        xl_f = 15.0 * (1.0 - t) + 2.0 * t + sag_in
        xr_f = 32.0 * (1.0 - t) + 45.0 * t - sag_in
        xl, xr = int(round(xl_f)), int(round(xr_f))
        span = max(1.0, xr_f - xl_f)
        for x in range(xl, xr + 1):
            u = max(0.0, min(0.999, (x - xl_f) / span))
            stripe = int(u * 7.0)
            local_u = u * 7.0 - stripe
            is_blue = (stripe % 2 == 0)
            if x == xl or x == xr:
                cv.set(x, y, PB.c("navy", 1) if y <= 3 else PB.c("kuro", 0 if x == xr else 1))
                continue
            sun = 1 if u < 0.48 else (0 if u < 0.78 else -1)
            slope_shade = 1 if t < 0.35 else (0 if t < 0.75 else -1)
            seam = local_u < 0.11 or local_u > 0.89
            if is_blue:
                idx = 3 + sun + slope_shade - (1 if seam else 0)
                if y == 10:
                    idx = max(2, idx + 1)
                col = PB.c("blue", max(1, min(5, idx)))
            else:
                if sun >= 1 and slope_shade >= 1 and not seam:
                    col = PB.c("white", 6)
                else:
                    idx = 4 + sun + slope_shade - (1 if seam else 0)
                    col = PB.c("white", 5) if (y == 10 and not seam) else PB.c("coolwhite", max(1, min(5, idx)))
            cv.set(x, y, col)

    # Smooth continuous ridge peak bar (y=1..2, x=16..31) — no stray ear spikes
    cv.hline(17, 30, 1, PB.c("navy", 1))
    cv.hline(20, 27, 1, PB.c("blue", 3))
    for rx in range(16, 32):
        u = (rx - 16) / 16.0
        st = min(6, int(u * 7.0))
        cv.set(rx, 2, PB.c("blue", 5) if st % 2 == 0 else PB.c("white", 6))
    cv.set(15, 2, PB.c("navy", 1))
    cv.set(32, 2, PB.c("navy", 1))

    # Scalloped front valance (y=11..14, x=2..45)
    span_eave = 43.0
    for x in range(2, 46):
        u = max(0.0, min(0.999, (x - 2.0) / span_eave))
        stripe = int(u * 7.0)
        local_u = u * 7.0 - stripe
        is_blue = (stripe % 2 == 0)
        lobe_bot = 14 if 0.20 <= local_u <= 0.80 else 13
        seam = local_u < 0.12 or local_u > 0.88
        right_dim = 1 if u > 0.68 else 0
        for y in range(11, lobe_bot + 1):
            if x in (2, 45):
                cv.set(x, y, PB.c("kuro", 0))
            elif y == lobe_bot:
                cv.set(x, y, PB.c("navy", 0) if is_blue else PB.c("coolwhite", 0))
            elif is_blue:
                idx = (3 if y == 11 else 2) - right_dim - (1 if seam else 0)
                cv.set(x, y, PB.c("blue", max(0, idx)))
            else:
                idx = (3 if y == 11 else 2) - right_dim - (1 if seam else 0)
                cv.set(x, y, PB.c("coolwhite", max(0, idx)))

    rep = save_and_verify(cv.img, "mc-prop-kr-oiljang-tent-a.png")
    _, wy = color_temp_stats(cv.img)
    assert rep.unique_colors >= 34, f"tent-a colors={rep.unique_colors} < 34"
    assert wy <= 2.5, f"tent-a warmY={wy:.2f}% > 2.5%"


# ---------------------------------------------------------------------------
# 2. mc-prop-kr-oiljang-tent-b.png (48x32, 3x2, target >= 32 unique colors)
# ---------------------------------------------------------------------------
def _point_in_poly(px: float, py: float, verts: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(verts)
    j = n - 1
    for i in range(n):
        xi, yi = verts[i]
        xj, yj = verts[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside


def _dist_seg(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    denom = vx * vx + vy * vy
    t = 0.0 if denom <= 1e-9 else max(0.0, min(1.0, (wx * vx + wy * vy) / denom))
    dx, dy = px - (ax + t * vx), py - (ay + t * vy)
    return math.hypot(dx, dy)


def build_oiljang_tent_b() -> None:
    cv = Canvas(48, 32)

    # 1) 2-step asphalt ground shadow under fish table, tub & cooler chest
    cv.rect(5, 28, 46, 30, PB.c("asphalt", 2))
    cv.rect(6, 27, 45, 29, PB.c("asphalt", 1))
    cv.rect(8, 27, 32, 28, PB.c("asphalt", 0))
    cv.rect(35, 27, 45, 28, PB.c("asphalt", 0))

    # 2) Under-counter steel frame legs, blue rubber tub & mesh basket (y=24..29)
    for lx in (7, 31):
        for y in range(24, 30):
            cv.set(lx, y, PB.c("steel", 4))
            cv.set(lx + 1, y, PB.c("steel", 1))
    cv.hline(8, 31, 26, PB.c("steel", 2))

    cv.rect(9, 26, 12, 29, PB.c("teal", 1))
    cv.hline(9, 12, 26, PB.c("teal", 4))
    cv.set(10, 27, PB.c("teal", 3))
    cv.set(11, 28, PB.c("green", 2))

    _ellipse_fill(cv, 19.5, 27.6, 5.5, 2.0, PB.c("kuro", 0))
    _ellipse_fill(cv, 19.5, 27.2, 5.1, 1.7, PB.c("blue", 2))
    _ellipse_fill(cv, 19.5, 26.5, 4.9, 1.4, PB.c("blue", 4))
    _ellipse_fill(cv, 19.5, 26.5, 3.8, 0.9, PB.c("navy", 0))
    cv.hline(17, 22, 26, PB.c("glass", 4))
    cv.set(19, 26, PB.c("white", 6))
    cv.vline(19, 24, 26, PB.c("teal", 3))
    cv.set(20, 25, PB.c("glass", 5))

    # 3) Brushed stainless-steel tilted fishmonger tray (x=6..34, y=16..24)
    cv.rect(6, 16, 33, 24, PB.c("kuro", 0))
    cv.hline(7, 32, 16, PB.c("steel", 4))
    cv.vline(6, 16, 23, PB.c("steel", 5))
    cv.vline(33, 16, 23, PB.c("steel", 2))
    for x in range(7, 33):
        in_umb_sh = x < 21
        cv.set(x, 22, PB.c("coolwhite", 4) if in_umb_sh else PB.c("white", 6))
        cv.set(x, 23, PB.c("steel", 3 if in_umb_sh else (5 if x % 4 != 0 else 4)))
        cv.set(x, 24, PB.c("steel", 1))

    # Glistening crushed ice bed inside tray (x=7..32, y=17..21)
    for y in range(17, 22):
        for x in range(7, 33):
            n = h2(x, y, 61)
            shaded = (x + (y - 17)) < 22
            if shaded:
                col = (
                    PB.c("glass", 4) if n < 30 else
                    PB.c("coolwhite", 3) if n < 62 else
                    PB.c("tile", 5) if n < 84 else
                    PB.c("glass", 5)
                )
            else:
                col = (
                    PB.c("white", 6) if n < 38 else
                    PB.c("glass", 6) if n < 68 else
                    PB.c("coolwhite", 5) if n < 88 else
                    PB.c("glass", 5)
                )
            cv.set(x, y, col)

    # Diagonal rows of silver-blue Mackerel (x=8..19)
    for fx, fy in ((8, 17), (11, 17), (14, 17), (17, 17)):
        cv.set(fx, fy, PB.c("kuro", 0))
        cv.set(fx + 1, fy, PB.c("navy", 2))
        cv.set(fx, fy + 1, PB.c("coolwhite", 5))
        cv.set(fx + 1, fy + 1, PB.c("blue", 3))
        cv.set(fx + 2, fy + 1, PB.c("navy", 1))
        cv.set(fx + 1, fy + 2, PB.c("white", 6))
        cv.set(fx + 2, fy + 2, PB.c("steel", 5))
        cv.set(fx + 3, fy + 2, PB.c("blue", 4))
        cv.set(fx + 2, fy + 3, PB.c("steel", 6))
        cv.set(fx + 3, fy + 3, PB.c("steel", 3))
        cv.set(fx + 4, fy + 3, PB.c("blue", 2))

    # Gleaming silver Hairtail ribbons (x=20..25)
    for hx in (21, 23, 25):
        cv.set(hx - 1, 17, PB.c("steel", 5))
        cv.set(hx, 18, PB.c("white", 6))
        cv.set(hx, 19, PB.c("glass", 6))
        cv.set(hx + 1, 20, PB.c("white", 6))
        cv.set(hx + 1, 21, PB.c("steel", 4))

    # Red plastic tray of Octopus & Shellfish (x=26..32, y=17..21)
    cv.rect(26, 17, 32, 21, PB.c("aka", 1))
    cv.frame(26, 17, 32, 21, PB.c("red", 3))
    octopus_pts = (
        (27, 18, "aka", 3), (28, 18, "pink", 3), (29, 18, "aka", 4),
        (27, 19, "pink", 4), (28, 19, "white", 6), (29, 19, "red", 4),
        (27, 20, "aka", 2), (28, 20, "pink", 3),
        (30, 18, "kuro", 1), (31, 18, "navy", 2),
        (30, 19, "tile", 4), (31, 19, "kuro", 2),
        (30, 20, "navy", 1), (31, 20, "coolwhite", 4),
    )
    for px, py, rmp, ridx in octopus_pts:
        cv.set(px, py, PB.c(rmp, ridx))

    cv.rect(28, 15, 30, 16, PB.c("white", 6))
    cv.set(29, 15, PB.c("red", 3))

    # 4) Tilted steel umbrella pole & dark rib hub (x=17..19, y=12..17)
    cv.rect(15, 13, 21, 14, PB.c("kuro", 0))
    for y in range(12, 18):
        px = 18 + (1 if y >= 15 else 0)
        cv.set(px - 1, y, PB.c("kuro", 1))
        cv.set(px, y, PB.c("steel", 5))
        cv.set(px + 1, y, PB.c("steel", 2))

    # 5) Detailed blue-and-white insulated cooler chest on right (x=34..45, y=14..27)
    cv.rect(34, 15, 45, 27, PB.c("kuro", 0))
    cv.hline(35, 43, 14, PB.c("kuro", 1))
    cv.rect(35, 15, 42, 16, PB.c("white", 6))
    cv.rect(43, 15, 44, 16, PB.c("coolwhite", 4))
    cv.set(37, 15, PB.c("coolwhite", 3))
    cv.set(38, 15, PB.c("tile", 5))
    cv.set(40, 15, PB.c("coolwhite", 3))
    cv.set(41, 15, PB.c("tile", 5))
    cv.hline(35, 42, 17, PB.c("coolwhite", 3))
    cv.hline(43, 44, 17, PB.c("coolwhite", 1))

    for y in range(18, 27):
        for x in range(35, 43):
            if y == 18:
                col = PB.c("blue", 2)
            elif y == 22:
                col = PB.c("blue", 5 if x < 40 else 4)
            elif x <= 36:
                col = PB.c("blue", 4)
            else:
                col = PB.c("blue", 3)
            cv.set(x, y, col)
        for x in range(43, 45):
            cv.set(x, y, PB.c("blue", 1) if x == 43 else PB.c("navy", 1))

    for lx in (36, 41):
        cv.set(lx, 17, PB.c("steel", 6))
        cv.set(lx, 18, PB.c("steel", 2))
    cv.rect(38, 20, 40, 21, PB.c("white", 6))
    cv.set(39, 20, PB.c("teal", 4))
    cv.set(39, 21, PB.c("blue", 2))
    cv.set(43, 19, PB.c("white", 6))
    cv.set(44, 19, PB.c("coolwhite", 4))
    cv.set(44, 20, PB.c("white", 5))
    cv.set(43, 20, PB.c("navy", 0))
    cv.set(44, 25, PB.c("white", 6))

    # 6) Cleanly sculpted 3/4 8-gore octagonal market umbrella (x=2..33, y=1..14)
    # Explicit 8-vertex tilted 3/4 octagon so all 8 wedges & front valance edges are razor-clean
    crown_x, crown_y = 17.2, 4.2
    verts: list[tuple[float, float]] = [
        (33.0, 8.0),   # 0: right tip
        (26.5, 12.0),  # 1: front-right corner
        (17.5, 13.0),  # 2: front-center corner
        (8.5, 11.6),   # 3: front-left corner
        (2.0, 7.2),    # 4: left tip
        (8.0, 2.8),    # 5: back-left corner
        (17.2, 1.5),   # 6: back-top corner
        (26.5, 3.2),   # 7: back-right corner
    ]

    def gore_and_rib(px: float, py: float) -> tuple[int, bool]:
        ang = math.atan2((py - crown_y) * 1.5, px - crown_x)
        gore_idx = 0
        for k in range(8):
            v0x, v0y = verts[k][0] - crown_x, (verts[k][1] - crown_y) * 1.5
            v1x, v1y = verts[(k + 1) % 8][0] - crown_x, (verts[(k + 1) % 8][1] - crown_y) * 1.5
            a0 = math.atan2(v0y, v0x)
            a1 = math.atan2(v1y, v1x)
            d = (ang - a0 + math.pi * 4.0) % (math.pi * 2.0)
            span_a = (a1 - a0 + math.pi * 4.0) % (math.pi * 2.0)
            if d <= span_a + 1e-6:
                gore_idx = k
                break
        min_d = min(_dist_seg(px, py, crown_x, crown_y, vx, vy) for vx, vy in verts)
        return gore_idx, (min_d < 0.50)

    # Column-wise clean dome + 2px front valance (zero disconnected stair noise!)
    for x in range(2, 34):
        ys_in = [y for y in range(1, 14) if _point_in_poly(float(x), float(y), verts)]
        if not ys_in:
            continue
        yt, yb = min(ys_in), max(ys_in)
        for y in range(yt, yb + 1):
            gore, on_rib = gore_and_rib(float(x), float(y))
            is_teal = (gore % 2 == 0)
            nx = (x - crown_x) / 15.5
            ny = (y - crown_y) / 8.5
            light = -0.62 * nx - 0.62 * ny + 0.32
            if y == yt or x in (2, 33):
                col = PB.c("navy", 0) if not is_teal else PB.c("teal", 0)
                if y <= 3:
                    col = PB.c("kuro", 1)
            elif on_rib:
                col = PB.c("teal", 1 if light < 0.2 else 2) if is_teal else PB.c("navy", 0 if light < 0.2 else 1)
            elif is_teal:
                idx = 5 if light > 0.68 else (4 if light > 0.36 else (3 if light > 0.05 else (2 if light > -0.25 else 1)))
                col = PB.c("teal", idx)
            else:
                if light > 0.68:
                    col = PB.c("blue", 4)
                else:
                    idx = 4 if light > 0.38 else (3 if light > 0.08 else (2 if light > -0.22 else 1))
                    col = PB.c("navy", idx)
            cv.set(x, y, col)

        # Clean 2px hanging front valance skirt along the front eave (x=3..32)
        if 3 <= x <= 32:
            gore, _ = gore_and_rib(float(x), float(yb))
            is_teal = (gore % 2 == 0)
            # Crisp 1px eave fold highlight on yb, 1px vertical valance flap on yb+1, dark hem on yb+2
            cv.set(x, yb, PB.c("teal", 4 if x < 20 else 3) if is_teal else PB.c("blue", 3 if x < 20 else 2))
            cv.set(x, yb + 1, PB.c("teal", 2 if x < 20 else 1) if is_teal else PB.c("navy", 2 if x < 20 else 1))
            if 5 <= x <= 30:
                cv.set(x, yb + 2, PB.c("teal", 0) if is_teal else PB.c("navy", 0))

    # Crown finial & 5 crisp silver rib tips at the front octagon vertices
    cv.set(17, 1, PB.c("kuro", 1))
    cv.set(17, 3, PB.c("white", 6))
    cv.set(18, 3, PB.c("steel", 5))
    cv.set(16, 4, PB.c("glass", 6))
    for rx, ry_tip in ((2, 8), (8, 13), (17, 15), (26, 14), (33, 9)):
        cv.set(rx, ry_tip, PB.c("steel", 5))

    rep = save_and_verify(cv.img, "mc-prop-kr-oiljang-tent-b.png")
    _, wy = color_temp_stats(cv.img)
    assert rep.unique_colors >= 32, f"tent-b colors={rep.unique_colors} < 32"
    assert wy <= 2.5, f"tent-b warmY={wy:.2f}% > 2.5%"


# ---------------------------------------------------------------------------
# 3. mc-prop-kr-fertilizer-pallet.png (32x32, 2x2, target >= 24 unique colors)
# ---------------------------------------------------------------------------
def _draw_pillow_sack(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    body_ramp: str,
    stripe_ramp: str,
    show_top: bool,
    orient: str,
    salt: int,
) -> None:
    """Sculpt a rounded, gusseted 20kg woven-PP sack with curved belly, ears & 3D pillow shading."""
    w = x1 - x0 + 1
    h = y1 - y0 + 1
    cx = x0 + w * 0.42
    cy = y0 + h * (0.36 if show_top else 0.44)
    rx = w * 0.54
    ry = h * 0.56

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            # Rounded pillow corners (top & bottom corners inset)
            in_tl = (x - x0) + (y - y0) <= 1
            in_tr = (x1 - x) + (y - y0) <= 1
            in_bl = (x - x0) + (y1 - y) <= 1
            in_br = (x1 - x) + (y1 - y) <= 1
            if in_tl or in_tr or in_bl or in_br:
                continue

            if y == y1:
                cv.set(x, y, PB.c("kuro", 0) if x > (x0 + x1) // 2 else PB.c("navy", 0))
                continue
            if x == x1:
                cv.set(x, y, PB.c("navy", 1) if body_ramp != "coolwhite" else PB.c("coolwhite", 0))
                continue
            if y == y0:
                cv.set(x, y, PB.c("coolwhite", 2) if body_ramp == "coolwhite" else PB.c(body_ramp, 2))
                continue
            if x == x0:
                cv.set(x, y, PB.c("coolwhite", 3) if body_ramp == "coolwhite" else PB.c(body_ramp, 3))
                continue

            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            weave = 1 if h2(x, y, salt) > 76 else 0

            if body_ramp == "coolwhite":
                if d < 0.36:
                    col = PB.c("white", 6)
                elif d < 0.58:
                    col = PB.c("white", 5) if weave == 0 else PB.c("coolwhite", 5)
                elif d < 0.80:
                    col = PB.c("coolwhite", 4 - weave)
                elif d < 1.02:
                    col = PB.c("coolwhite", 2)
                else:
                    col = PB.c("coolwhite", 1)
            else:
                if d < 0.34:
                    col = PB.c("glass", 5) if body_ramp == "teal" else PB.c(body_ramp, 5)
                elif d < 0.58:
                    col = PB.c(body_ramp, 5 - weave)
                elif d < 0.82:
                    col = PB.c(body_ramp, 4 - weave)
                elif d < 1.02:
                    col = PB.c(body_ramp, 2)
                else:
                    col = PB.c(body_ramp, 1)
            cv.set(x, y, col)

    # Pinched/crimped stitched bag ears jutting out at gusset corners
    ear_y = y0 + (h // 2)
    cv.set(x0 - 1, ear_y, PB.c("coolwhite", 3) if body_ramp == "coolwhite" else PB.c(body_ramp, 3))
    cv.set(x1 + 1, ear_y, PB.c("coolwhite", 1) if body_ramp == "coolwhite" else PB.c(body_ramp, 1))
    if orient == "cross":
        cv.set(x1, ear_y, PB.c("red", 3))
    else:
        cv.set(x0 + 1, ear_y, PB.c("aka", 3))

    # Printed Nonghyup-style label & stripe graphics on sack face
    mid_y = (y0 + y1) // 2
    lx0, lx1 = x0 + 2, x1 - 2
    if lx1 - lx0 >= 3:
        if show_top:
            belly_y = y1 - 2
            for bx in range(x0 + 2, x1 - 1):
                cv.set(bx, belly_y, PB.c("coolwhite", 2) if body_ramp == "coolwhite" else PB.c(body_ramp, 2))
            if body_ramp == "coolwhite":
                cv.hline(lx0 + 1, lx1 - 1, y0 + 2, PB.c(stripe_ramp, 4))
                cv.hline(lx0 + 1, lx1 - 1, y0 + 3, PB.c("blue", 3))
                cv.set(lx0 + 1, y0 + 2, PB.c("green", 3))
                cv.set(lx1 - 1, y0 + 3, PB.c("red", 3))
            else:
                cv.rect(lx0 + 1, y0 + 2, lx1 - 1, y0 + 3, PB.c("white", 6))
                cv.hline(lx0 + 1, lx1 - 1, y0 + 3, PB.c("coolwhite", 4))
                cv.set(lx0 + 2, y0 + 2, PB.c(stripe_ramp, 3))
                if lx0 + 4 <= lx1 - 1:
                    cv.set(lx0 + 4, y0 + 2, PB.c("green", 3))
        else:
            if body_ramp == "coolwhite":
                cv.hline(lx0 + 1, lx1 - 1, mid_y, PB.c(stripe_ramp, 3))
                cv.set(lx0 + 1, mid_y - 1, PB.c("green", 3))
                if lx0 + 2 <= lx1 - 1:
                    cv.set(lx0 + 2, mid_y - 1, PB.c("midori", 4))
            else:
                cv.hline(lx0 + 1, lx1 - 1, mid_y, PB.c("white", 6))
                cv.set(lx0 + 1, mid_y, PB.c(stripe_ramp, 3))
                cv.set(lx1 - 1, mid_y, PB.c("coolwhite", 4))


def build_fertilizer_pallet() -> None:
    cv = Canvas(32, 32)

    # 1) Ground drop shadow (y=25..30)
    cv.rect(2, 26, 30, 30, PB.c("asphalt", 2))
    cv.rect(3, 25, 29, 29, PB.c("asphalt", 1))
    cv.rect(4, 26, 27, 28, PB.c("asphalt", 0))

    # 2) Heavy-duty 3/4 slatted dark-blue HDPE pallet (x=2..28, y=22..28)
    for y in range(22, 25):
        xr = 26 + (y - 22)
        for x in range(2, xr + 1):
            if (x - 2) % 5 == 4:
                col = PB.c("kuro", 0)
            elif y == 22:
                col = PB.c("tile", 3)
            elif y == 23:
                col = PB.c("blue", 3 if x < 20 else 2)
            else:
                col = PB.c("blue", 4 if x < 18 else 3)
            cv.set(x, y, col)

    cv.rect(2, 25, 25, 28, PB.c("kuro", 0))
    cv.hline(2, 25, 28, PB.c("navy", 1))
    for bx in (2, 12, 22):
        cv.rect(bx, 25, bx + 3, 27, PB.c("blue", 2))
        cv.hline(bx, bx + 3, 25, PB.c("blue", 3))
        cv.vline(bx + 3, 25, 27, PB.c("navy", 1))
    for tx0, tx1 in ((6, 11), (16, 21)):
        cv.rect(tx0, 25, tx1, 27, PB.c("kuro", 0))
        cv.hline(tx0, tx1, 27, PB.c("asphalt", 0))
        cv.set(tx0 + 1, 26, PB.c("kuro", 1))
    for y in range(23, 28):
        cv.set(26, y, PB.c("blue", 1))
        cv.set(27, y, PB.c("navy", 1))
        if y <= 26:
            cv.set(28, y, PB.c("navy", 0))

    # 3) 6 sculpted 20kg pillow sacks in true alternating cross-bond orientation!
    # Tier 1 (bottom, y=17..23): seam at x=14..15 (lengthwise left + lengthwise right)
    _draw_pillow_sack(cv, 3, 17, 14, 23, "coolwhite", "blue", False, "front", 11)
    _draw_pillow_sack(cv, 15, 17, 26, 23, "blue", "teal", False, "cross", 23)
    cv.vline(14, 18, 22, PB.c("navy", 0))

    # Tier 2 (middle cross-bonded, y=11..17): wide front sack (x=3..16) + end-on cross sack (x=17..26) -> seam at x=16..17!
    _draw_pillow_sack(cv, 3, 11, 16, 17, "teal", "green", False, "cross", 37)
    _draw_pillow_sack(cv, 17, 11, 26, 17, "coolwhite", "blue", False, "front", 53)
    cv.vline(16, 12, 16, PB.c("kuro", 1))

    # Tier 3 (top 3/4 pillow faces, y=4..11): end-on left sack (x=4..12) + wide right pillow sack (x=13..26) -> seam at x=12..13!
    _draw_pillow_sack(cv, 4, 5, 12, 11, "blue", "teal", True, "cross", 89)
    _draw_pillow_sack(cv, 13, 4, 26, 11, "coolwhite", "green", True, "front", 71)
    cv.vline(12, 6, 10, PB.c("navy", 0))

    rep = save_and_verify(cv.img, "mc-prop-kr-fertilizer-pallet.png")
    _, wy = color_temp_stats(cv.img)
    assert rep.unique_colors >= 24, f"fertilizer-pallet colors={rep.unique_colors} < 24"
    assert wy <= 2.5, f"fertilizer-pallet warmY={wy:.2f}% > 2.5%"


# ---------------------------------------------------------------------------
# 4. mc-prop-kr-fish-tank-blue.png (32x32, 2x2, target >= 26 unique colors)
# ---------------------------------------------------------------------------
def build_fish_tank_blue() -> None:
    cv = Canvas(32, 32)

    # 1) Ground shadow + caster wheels (y=27..30)
    cv.rect(2, 28, 30, 30, PB.c("asphalt", 2))
    cv.rect(3, 27, 29, 29, PB.c("asphalt", 1))
    cv.rect(4, 27, 26, 28, PB.c("asphalt", 0))
    for wx in (4, 12, 19, 26):
        cv.set(wx, 28, PB.c("steel", 3))
        cv.set(wx + 1, 28, PB.c("kuro", 1))
        cv.set(wx, 29, PB.c("kuro", 0))
        cv.set(wx + 1, 29, PB.c("kuro", 0))

    # 2) Molded Royal-Blue FRP Base Skirt (x=2..24, y=22..27)
    cv.rect(2, 22, 24, 27, PB.c("kuro", 0))
    cv.rect(3, 22, 20, 26, PB.c("blue", 3))
    cv.hline(3, 20, 22, PB.c("blue", 5))
    for px0, px1 in ((4, 11), (12, 19)):
        cv.frame(px0, 23, px1, 26, PB.c("blue", 1))
        cv.rect(px0 + 1, 24, px1 - 1, 25, PB.c("blue", 2))
    cv.set(10, 24, PB.c("steel", 5))
    cv.set(13, 24, PB.c("steel", 5))
    cv.rect(21, 21, 23, 26, PB.c("blue", 1))
    cv.vline(23, 21, 26, PB.c("navy", 1))
    cv.hline(2, 23, 27, PB.c("navy", 0))

    # 3) Side air-pump / chiller motor unit on right (x=25..29, y=17..27)
    cv.rect(24, 17, 29, 27, PB.c("kuro", 0))
    cv.rect(25, 18, 28, 26, PB.c("coolwhite", 3))
    cv.hline(25, 28, 18, PB.c("coolwhite", 5))
    cv.vline(28, 18, 26, PB.c("steel", 2))
    cv.rect(26, 21, 27, 24, PB.c("kuro", 1))
    cv.set(26, 22, PB.c("steel", 3))
    cv.set(27, 23, PB.c("steel", 2))
    cv.set(26, 19, PB.c("teal", 5))
    cv.vline(25, 12, 17, PB.c("blue", 4))
    cv.vline(26, 12, 17, PB.c("steel", 4))
    cv.hline(23, 25, 12, PB.c("blue", 4))
    cv.vline(24, 7, 12, PB.c("teal", 4))
    cv.set(23, 7, PB.c("teal", 5))

    # 4) Lower Wider Main Glass Tank (x=2..24, y=13..22)
    cv.rect(2, 13, 24, 22, PB.c("steel", 1))
    cv.hline(2, 21, 13, PB.c("steel", 5))
    cv.hline(3, 19, 13, PB.c("white", 6))
    cv.hline(2, 21, 22, PB.c("steel", 4))
    cv.vline(2, 13, 22, PB.c("steel", 5))
    cv.vline(3, 14, 21, PB.c("steel", 3))
    cv.vline(20, 13, 22, PB.c("steel", 5))
    cv.vline(21, 13, 22, PB.c("steel", 2))
    cv.vline(24, 12, 21, PB.c("steel", 2))

    for y in range(14, 22):
        for x in range(4, 20):
            if y == 14:
                col = PB.c("glass", 6 if x % 3 != 0 else 5)
            elif y <= 16:
                col = PB.c("glass", 4) if (x + y) % 3 != 0 else PB.c("teal", 3)
            elif y <= 19:
                col = PB.c("glass", 3) if x < 14 else PB.c("teal", 2)
            else:
                col = PB.c("glass", 2) if x % 2 == 0 else PB.c("blue", 2)
            cv.set(x, y, col)
    for y in range(13, 21):
        for x in (22, 23):
            cv.set(x, y, PB.c("glass", 5 if y == 13 else (2 if y < 18 else 1)))

    # Blue PVC standpipe on left inside tank
    cv.vline(5, 14, 21, PB.c("blue", 4))
    cv.set(5, 14, PB.c("white", 6))
    cv.vline(6, 15, 21, PB.c("blue", 2))

    # Rising white/cyan air bubbles on right
    cv.set(18, 21, PB.c("pink", 3))
    for by, bx, bcol in (
        (20, 18, PB.c("glass", 6)),
        (19, 19, PB.c("white", 6)),
        (17, 18, PB.c("teal", 5)),
        (16, 19, PB.c("white", 6)),
        (15, 18, PB.c("glass", 6)),
        (14, 18, PB.c("white", 6)),
    ):
        cv.set(bx, by, bcol)

    # Fish 1: Silver Sea Bream (참돔)
    cv.set(7, 17, PB.c("kuro", 0))
    cv.set(8, 16, PB.c("pink", 4))
    cv.set(9, 16, PB.c("steel", 6))
    cv.set(10, 16, PB.c("coolwhite", 5))
    cv.set(8, 17, PB.c("white", 6))
    cv.set(9, 17, PB.c("white", 6))
    cv.set(10, 17, PB.c("steel", 5))
    cv.set(11, 17, PB.c("steel", 4))
    cv.set(8, 18, PB.c("coolwhite", 4))
    cv.set(9, 18, PB.c("steel", 5))
    cv.set(12, 16, PB.c("steel", 4))
    cv.set(12, 18, PB.c("steel", 3))

    # Fish 2: Dark Flounder (광어) on tank floor
    cv.hline(9, 13, 20, PB.c("kawara", 2))
    cv.set(10, 20, PB.c("kawara", 3))
    cv.set(12, 20, PB.c("kuro", 1))
    cv.hline(8, 14, 21, PB.c("kawara", 1))
    cv.set(9, 21, PB.c("coolwhite", 4))

    # Fish 3: Red/Pink Snapper accent (홍돔)
    cv.set(13, 17, PB.c("red", 3))
    cv.set(14, 17, PB.c("red", 4))
    cv.set(15, 17, PB.c("pink", 4))
    cv.set(16, 17, PB.c("pink", 5))
    cv.set(17, 17, PB.c("kuro", 0))
    cv.set(14, 18, PB.c("aka", 3))
    cv.set(15, 18, PB.c("white", 6))
    cv.set(16, 18, PB.c("pink", 3))

    # Diagonal glass specular reflection streaks
    cv.set(7, 15, PB.c("white", 6))
    cv.set(6, 16, PB.c("glass", 6))
    cv.set(15, 15, PB.c("glass", 6))
    cv.set(14, 16, PB.c("white", 6))

    # 5) Upper Narrower Stepped Glass Tank (x=3..23, y=3..13) with closed 3/4 stainless collar
    cv.rect(3, 4, 23, 12, PB.c("steel", 1))
    cv.hline(4, 22, 3, PB.c("steel", 3))   # crisp back stainless rim closing top water surface
    cv.hline(4, 20, 5, PB.c("white", 6))   # bright front stainless rim
    for x in range(4, 22):
        cv.set(x, 4, PB.c("teal", 4) if (x // 3) % 2 == 0 else PB.c("glass", 5))
    cv.set(9, 4, PB.c("glass", 6))
    cv.set(15, 4, PB.c("white", 6))
    cv.vline(3, 4, 12, PB.c("steel", 5))
    cv.vline(20, 5, 12, PB.c("steel", 5))
    cv.vline(23, 4, 11, PB.c("steel", 2))

    for y in range(6, 13):
        for x in range(4, 20):
            if y == 6:
                col = PB.c("glass", 6 if x % 4 != 0 else 5)
            elif y <= 9:
                col = PB.c("teal", 3 if (x + y) % 2 == 0 else 4)
            else:
                col = PB.c("glass", 3 if x < 14 else 2)
            cv.set(x, y, col)
    for y in range(5, 12):
        for x in (21, 22):
            cv.set(x, y, PB.c("teal", 2 if y < 9 else 1))

    for by in (11, 9, 7):
        cv.set(6, by, PB.c("white", 6))
    cv.set(7, 10, PB.c("glass", 6))
    cv.set(9, 8, PB.c("kuro", 0))
    cv.set(10, 8, PB.c("blue", 4))
    cv.set(11, 8, PB.c("steel", 6))
    cv.set(12, 8, PB.c("blue", 3))
    cv.set(10, 9, PB.c("white", 6))
    cv.set(11, 9, PB.c("coolwhite", 5))
    cv.set(13, 9, PB.c("steel", 4))
    cv.set(15, 9, PB.c("red", 3))
    cv.set(16, 9, PB.c("pink", 4))
    cv.set(17, 9, PB.c("pink", 5))
    cv.set(18, 9, PB.c("kuro", 0))
    cv.set(16, 10, PB.c("white", 5))
    cv.set(8, 7, PB.c("white", 6))
    cv.set(12, 12, PB.c("white", 6))
    cv.set(12, 13, PB.c("glass", 6))
    cv.set(12, 14, PB.c("white", 6))

    # Blue scoop net (뜰채) resting across top-left rim
    cv.hline(3, 6, 3, PB.c("blue", 4))
    cv.set(2, 4, PB.c("steel", 5))
    cv.set(4, 4, PB.c("coolwhite", 4))
    cv.set(5, 4, PB.c("blue", 5))

    rep = save_and_verify(cv.img, "mc-prop-kr-fish-tank-blue.png")
    _, wy = color_temp_stats(cv.img)
    assert rep.unique_colors >= 26, f"fish-tank-blue colors={rep.unique_colors} < 26"
    assert wy <= 2.5, f"fish-tank-blue warmY={wy:.2f}% > 2.5%"


# ---------------------------------------------------------------------------
# 5. mc-prop-kr-icebox-stack.png (32x32, 2x2, target >= 22 unique colors)
# ---------------------------------------------------------------------------
def _draw_closed_eps_box(
    cv: Canvas,
    x0: int,
    y0: int,
    xf1: int,
    x1: int,
    y1: int,
    tape_ramp: str,
    tape_cols: tuple[int, ...],
    sticker: tuple[int, int, str] | None = None,
) -> None:
    """Sculpt a 3/4 molded white EPS styrofoam box with corner ribs, lid lip seam & OPP tape."""
    cv.rect(x0, y0, x1, y1, PB.c("tile", 2))
    cv.hline(x0 + 1, x1 - 1, y0, PB.c("coolwhite", 2))
    cv.vline(x0, y0 + 1, y1 - 1, PB.c("coolwhite", 1))
    cv.hline(x0, x1, y1, PB.c("kuro", 1))

    cv.hline(x0 + 1, xf1, y0 + 1, PB.c("white", 6))
    cv.hline(xf1 + 1, x1 - 1, y0 + 1, PB.c("coolwhite", 4))
    cv.hline(x0 + 1, xf1, y0 + 2, PB.c("white", 6))
    cv.hline(xf1 + 1, x1 - 1, y0 + 2, PB.c("coolwhite", 3))
    cv.hline(x0 + 1, xf1, y0 + 3, PB.c("tile", 5))
    cv.hline(xf1 + 1, x1 - 1, y0 + 3, PB.c("tile", 3))

    for y in range(y0 + 4, y1):
        for x in range(x0 + 1, xf1 + 1):
            dx = x - (x0 + 1)
            if dx in (0, 1) or x == xf1:
                col = PB.c("white", 6) if dx == 0 else PB.c("coolwhite", 5)
            elif dx % 4 == 2:
                col = PB.c("coolwhite", 3)
            elif dx % 4 == 3:
                col = PB.c("white", 6)
            else:
                col = PB.c("coolwhite", 4 if y < y1 - 1 else 3)
            cv.set(x, y, col)

    for y in range(y0 + 4, y1):
        for x in range(xf1 + 1, x1):
            col = PB.c("coolwhite", 2) if x == xf1 + 1 else PB.c("tile", 4)
            cv.set(x, y, col)
    grip_y = y0 + 4
    if xf1 + 2 < x1 and grip_y < y1 - 1:
        cv.set(xf1 + 1, grip_y, PB.c("tile", 2))
        cv.set(xf1 + 2, grip_y, PB.c("tile", 3))

    cv.hline(x0 + 1, xf1, y0 + 3, PB.c(tape_ramp, 4))
    cv.hline(xf1 + 1, x1 - 1, y0 + 3, PB.c(tape_ramp, 2))
    for tx in tape_cols:
        if x0 < tx <= xf1:
            cv.set(tx, y0 + 1, PB.c(tape_ramp, 5))
            cv.set(tx, y0 + 2, PB.c(tape_ramp, 4))
            for ty in range(y0 + 3, min(y1, y0 + 7)):
                cv.set(tx, ty, PB.c(tape_ramp, 3))

    if sticker is not None:
        sx, sy, s_ramp = sticker
        cv.rect(sx, sy, sx + 2, sy + 1, PB.c("white", 6))
        cv.set(sx, sy, PB.c(s_ramp, 3))
        cv.set(sx + 1, sy, PB.c(s_ramp, 4))
        cv.set(sx + 2, sy + 1, PB.c("blue", 3))


def build_icebox_stack() -> None:
    cv = Canvas(32, 32)

    # 1) Ground shadow + blue harbor meltwater drainage puddle at base (y=26..30)
    cv.rect(2, 27, 30, 30, PB.c("asphalt", 2))
    cv.rect(3, 27, 29, 29, PB.c("asphalt", 0))
    _ellipse_fill(cv, 8.5, 29.0, 6.2, 1.5, PB.c("tile", 2))
    _ellipse_fill(cv, 8.5, 28.9, 5.0, 1.1, PB.c("glass", 3))
    cv.hline(6, 11, 29, PB.c("glass", 4))
    cv.set(7, 29, PB.c("glass", 5))
    cv.set(9, 29, PB.c("white", 6))
    cv.set(5, 28, PB.c("blue", 3))

    # 2) Bottom-Left EPS Box (x=2..15, y=19..28) with royal-blue OPP straps
    _draw_closed_eps_box(cv, 2, 19, 12, 15, 28, "blue", (5, 10), (7, 24, "red"))
    cv.set(4, 27, PB.c("navy", 1))
    cv.set(4, 28, PB.c("glass", 5))

    # 3) Bottom-Right EPS Box (x=15..29, y=20..29, offset 1px lower/forward) with teal straps
    _draw_closed_eps_box(cv, 15, 20, 25, 29, 29, "teal", (18, 23), (20, 25, "blue"))
    cv.vline(15, 20, 28, PB.c("kuro", 1))
    # Extra molded vertical rib on wide 3/4 right side wall of Box 2
    cv.vline(27, 24, 28, PB.c("coolwhite", 3))

    # 5) Middle Offset/Bridging EPS Box (x=5..24, y=12..20) + overhang shadow
    cv.hline(6, 15, 20, PB.c("tile", 2))
    cv.hline(16, 24, 21, PB.c("tile", 3))
    _draw_closed_eps_box(cv, 5, 12, 19, 24, 20, "blue", (9, 16), (11, 17, "aka"))

    # 6) Open Top EPS Box (x=7..23, y=4..12) packed with sparkling crushed ice & 2 mackerel tails
    cv.hline(8, 22, 13, PB.c("tile", 3))
    cv.rect(7, 4, 23, 12, PB.c("tile", 2))
    cv.hline(8, 22, 4, PB.c("coolwhite", 2))
    for y in range(8, 12):
        for x in range(8, 20):
            dx = x - 8
            col = PB.c("white", 6) if dx % 4 in (0, 3) else PB.c("coolwhite", 4 if dx % 4 == 1 else 3)
            cv.set(x, y, col)
        for x in range(20, 23):
            cv.set(x, y, PB.c("coolwhite", 2) if x == 20 else PB.c("tile", 4))
    cv.hline(7, 23, 12, PB.c("kuro", 1))
    cv.vline(13, 8, 11, PB.c("teal", 3))
    cv.set(13, 8, PB.c("teal", 4))
    cv.set(16, 9, PB.c("aka", 3))
    cv.set(17, 9, PB.c("blue", 3))

    # Open 3/4 molded foam rim (y=5..8)
    cv.hline(8, 21, 5, PB.c("white", 6))
    cv.hline(8, 19, 8, PB.c("white", 6))
    cv.vline(8, 5, 8, PB.c("white", 6))
    cv.vline(21, 5, 7, PB.c("coolwhite", 4))
    cv.vline(22, 5, 8, PB.c("coolwhite", 3))

    # Sparkling crushed ice inside open cavity (x=9..20, y=5..7)
    for y in range(5, 8):
        for x in range(9, 21):
            n = h2(x, y, 93)
            col = (
                PB.c("white", 6) if n < 38 else
                PB.c("glass", 5) if n < 68 else
                PB.c("glass", 6) if n < 88 else
                PB.c("coolwhite", 4)
            )
            cv.set(x, y, col)

    # 2 silver-blue Mackerel tails peeking diagonally out of the crushed ice
    for mx in (11, 16):
        cv.set(mx - 1, 3, PB.c("navy", 2))
        cv.set(mx + 1, 3, PB.c("steel", 4))
        cv.set(mx, 4, PB.c("blue", 3))
        cv.set(mx + 1, 4, PB.c("steel", 6))
        cv.set(mx, 5, PB.c("navy", 1))
        cv.set(mx + 1, 5, PB.c("white", 6))
        cv.set(mx + 2, 5, PB.c("blue", 4))
        cv.set(mx + 1, 6, PB.c("blue", 2))
        cv.set(mx + 2, 6, PB.c("steel", 5))
        cv.set(mx + 2, 7, PB.c("white", 6))

    rep = save_and_verify(cv.img, "mc-prop-kr-icebox-stack.png")
    _, wy = color_temp_stats(cv.img)
    assert rep.unique_colors >= 22, f"icebox-stack colors={rep.unique_colors} < 22"
    assert wy <= 2.5, f"icebox-stack warmY={wy:.2f}% > 2.5%"


# ---------------------------------------------------------------------------
# 6. mc-prop-kr-hill-railing.png (32x16, 2x1, target >= 18 unique colors)
# ---------------------------------------------------------------------------
def build_hill_railing() -> None:
    cv = Canvas(32, 16)

    def sx(x: int, y: int, col: RGBA) -> None:
        cv.set(x % 32, y, col)

    # 1) Dressed granite curb sill at bottom (y=12..15), seamless mod 32
    for x in range(32):
        is_joint = (x % 16) == 7
        after_joint = (x % 16) == 8
        n = h2(x % 16, 12, 41)
        if is_joint:
            sx(x, 12, PB.c("kawara", 2))
            sx(x, 13, PB.c("kawara", 1))
            sx(x, 14, PB.c("kuro", 1))
            sx(x, 15, PB.c("asphalt", 0))
            continue

        sx(x, 12, PB.c("kawara", 7) if after_joint else PB.c("kawara", 6 if n < 55 else 5))
        n13 = h2(x % 16, 13, 47)
        sx(x, 13, PB.c("kawara", 4 if n13 < 48 else 5) if n13 < 82 else PB.c("steel", 4))
        n14 = h2(x % 16, 14, 53)
        sx(x, 14, PB.c("teal", 1) if (x % 16) == 6 else (PB.c("kawara", 3 if n14 < 58 else 2) if n14 < 86 else PB.c("steel", 2)))
        sx(x, 15, PB.c("asphalt", 0 if (x % 4) != 0 else 1))

    # 2) Continuous top white/silver tubular handrail (y=2..4) & mid royal-blue rail (y=7..8)
    # Crisp dark-slate top contour at y=2 + gleaming white/silver pipe core at y=3 + steel bevel at y=4
    # so the white/silver handrail pops against BOTH bright sky & dark cliff backgrounds!
    for x in range(32):
        sx(x, 2, PB.c("steel", 2) if (x % 8) != 7 else PB.c("tile", 2))
        sx(x, 3, PB.c("white", 6) if (x % 4) != 0 else PB.c("coolwhite", 5))
        sx(x, 4, PB.c("steel", 3) if (x % 8) != 6 else PB.c("tile", 3))

        # Mid royal-blue tubular rail (y=7..8)
        sx(x, 7, PB.c("blue", 5) if (x % 8) in (5, 6, 7) else PB.c("blue", 4))
        sx(x, 8, PB.c("blue", 2) if (x % 8) != 0 else PB.c("navy", 1))

    # 3) Decorative coastal wave & diamond safety grille inside each clear 5px opening (xp+2 .. xp+6)
    for xp in (3, 11, 19, 27):
        g0 = xp + 2  # 5px clear span: g0+0 .. g0+4 between 3px posts!
        # Upper coastal gull-wave arch (y=5..6)
        sx(g0 + 0, 6, PB.c("tile", 4))
        sx(g0 + 1, 5, PB.c("tile", 5))
        sx(g0 + 2, 5, PB.c("glass", 5))
        sx(g0 + 2, 6, PB.c("blue", 4))   # central vertical ring tie
        sx(g0 + 3, 5, PB.c("tile", 4))
        sx(g0 + 4, 6, PB.c("tile", 3))

        # Lower municipal diamond lattice (y=9..11)
        sx(g0 + 0, 9, PB.c("blue", 3))
        sx(g0 + 1, 10, PB.c("blue", 4))
        sx(g0 + 0, 11, PB.c("tile", 4))
        sx(g0 + 2, 9, PB.c("tile", 5))   # center spindle
        sx(g0 + 2, 10, PB.c("coolwhite", 4))
        sx(g0 + 2, 11, PB.c("tile", 3))
        sx(g0 + 4, 9, PB.c("blue", 2))
        sx(g0 + 3, 10, PB.c("tile", 4))
        sx(g0 + 4, 11, PB.c("navy", 2))

    # 4) 4 Flanged 3D cylindrical steel posts (x=3, 11, 19, 27, y=2..13) + baseplate bolts
    for xp in (3, 11, 19, 27):
        # Continuous top rail contour at y=2 with welded T-joint highlight at y=3..4
        sx(xp - 1, 2, PB.c("steel", 1))
        sx(xp, 2, PB.c("steel", 2))
        sx(xp + 1, 2, PB.c("steel", 1))
        sx(xp - 1, 3, PB.c("white", 6))
        sx(xp, 3, PB.c("white", 6))
        sx(xp + 1, 3, PB.c("coolwhite", 4))

        # Cylindrical post shaft (y=4..11): left bevel (xp-1), bright spine (xp), shaded right edge (xp+1)
        for y in range(4, 12):
            if y in (7, 8):
                sx(xp - 1, y, PB.c("blue", 3 if y == 7 else 2))
                sx(xp, y, PB.c("glass", 6) if y == 7 else PB.c("blue", 4))
                sx(xp + 1, y, PB.c("navy", 2 if y == 7 else 1))
            else:
                sx(xp - 1, y, PB.c("steel", 3))
                sx(xp, y, PB.c("white", 6) if y == 5 else PB.c("coolwhite", 5 if y < 9 else 4))
                sx(xp + 1, y, PB.c("steel", 1) if y % 2 == 0 else PB.c("kuro", 2))

        # Flanged steel baseplate + 2 anchor bolts on granite sill (y=12..13)
        sx(xp - 1, 12, PB.c("white", 6))   # left anchor bolt glint
        sx(xp, 12, PB.c("steel", 4))
        sx(xp + 1, 12, PB.c("coolwhite", 4))  # right anchor bolt
        sx(xp - 1, 13, PB.c("steel", 2))
        sx(xp, 13, PB.c("steel", 1))
        sx(xp + 1, 13, PB.c("kuro", 0))

    rep = save_and_verify(cv.img, "mc-prop-kr-hill-railing.png")
    _, wy = color_temp_stats(cv.img)
    assert rep.unique_colors >= 18, f"hill-railing colors={rep.unique_colors} < 18"
    assert wy <= 2.5, f"hill-railing warmY={wy:.2f}% > 2.5%"


def main() -> None:
    build_oiljang_tent_a()
    build_oiljang_tent_b()
    build_fertilizer_pallet()
    build_fish_tank_blue()
    build_icebox_stack()
    build_hill_railing()


if __name__ == "__main__":
    main()
