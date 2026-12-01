#!/usr/bin/env python3
"""Floor-180 Phase 1 Worker A16 — Prehistoric Tribal Camp, Crafting & Hunting Props (21 pieces).

Authors 21 authentic 16px-grid 3/4 top-down Prehistoric camp, crafting, hunting,
and shamanic props strictly locked to `fable-city.json` (0 palette violations,
binary alpha, 0 #000000).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import TRANSPARENT, Canvas, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Prehistoric Material & Geometry Helpers
# ---------------------------------------------------------------------------

def shadow_disc(cv: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Opaque ground contact shadow placed only on transparent pixels."""
    sc = c("asphalt", 0)
    for y in range(max(0, int(cy - ry - 1)), min(cv.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(cv.w, int(cx + rx + 2))):
            if ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1.0:
                if cv.get(x, y) == TRANSPARENT:
                    cv.px(x, y, sc)


def cobble(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    ramp: str = "stone",
    hi_boost: int = 0,
) -> None:
    """3/4 faceted river stone / boulder with top-left light and lower-right shadow."""
    cv.ellipse_fill(cx, cy + 1, rx, ry, c(ramp, 0))
    cv.ellipse_fill(cx, cy, rx, ry, c(ramp, 2))
    cv.ellipse_fill(cx - 0.3, cy - 0.4, max(1.0, rx - 0.8), max(1.0, ry - 0.8), c(ramp, 3 + hi_boost))
    cv.ellipse_fill(
        cx - rx * 0.28,
        cy - ry * 0.30,
        max(1.0, rx * 0.55),
        max(1.0, ry * 0.50),
        c(ramp, min(6, 5 + hi_boost)),
    )
    if rx >= 3 and ry >= 2:
        cv.px(int(cx - rx * 0.35), int(cy - ry * 0.35), c(ramp, 6))


def draw_pole(
    cv: Canvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    radius: float = 1.6,
    ramp: str = "wood",
) -> None:
    """Cylindrical peeled timber pole between two points with 3/4 top-left lighting."""
    dx = x1 - x0
    dy = y1 - y0
    length = max(1.0, math.hypot(dx, dy))
    nx, ny = -dy / length, dx / length
    # Orient normal so negative side faces top-left light (-0.7, -0.7)
    if nx * (-0.7) + ny * (-0.7) < 0:
        nx, ny = -nx, -ny

    xmin = max(0, int(min(x0, x1) - radius - 2))
    xmax = min(cv.w, int(max(x0, x1) + radius + 3))
    ymin = max(0, int(min(y0, y1) - radius - 2))
    ymax = min(cv.h, int(max(y0, y1) + radius + 3))

    for y in range(ymin, ymax):
        for x in range(xmin, xmax):
            # Projection along segment
            px_v = x - x0
            py_v = y - y0
            t = (px_v * dx + py_v * dy) / (length * length)
            t_clamped = max(0.0, min(1.0, t))
            cx = x0 + t_clamped * dx
            cy = y0 + t_clamped * dy
            dist = math.hypot(x - cx, y - cy)
            if dist <= radius:
                # Signed offset toward light normal
                side = (x - cx) * nx + (y - cy) * ny
                grain = ((x * 3 + y * 5) % 7 == 0)
                if dist > radius - 0.65:
                    col = c(ramp, 1 if side > 0 else 0)
                elif side > radius * 0.22:
                    col = c(ramp, 5 if not grain else 4)
                elif side > -radius * 0.25:
                    col = c(ramp, 4 if not grain else 3)
                else:
                    col = c(ramp, 2)
                cv.px(x, y, col)


def lash_knot(cv: Canvas, cx: int, cy: int, r: int = 2) -> None:
    """Crisscross rawhide/sinew binding knot."""
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if abs(dx) + abs(dy) <= r + 1:
                if (dx + dy) % 2 == 0:
                    cv.px(cx + dx, cy + dy, c("straw", 4 if dy <= 0 else 2))
                else:
                    cv.px(cx + dx, cy + dy, c("straw", 1))
    cv.px(cx - 1, cy - 1, c("straw", 5))


def draw_flames(cv: Canvas, cx: int, base_y: int, half_w: int, height: int) -> None:
    """Multi-tongued roaring campfire flames with red skirt, orange body & yellow core."""
    tongues = [
        (-half_w * 0.65, int(height * 0.62)),
        (-half_w * 0.28, int(height * 0.88)),
        (0.0, height),
        (half_w * 0.32, int(height * 0.82)),
        (half_w * 0.68, int(height * 0.56)),
    ]
    # Outer red tongues
    for ox, th in tongues:
        for dy in range(th):
            prog = dy / max(1, th)
            tw = max(1.0, (half_w * 0.42) * (1.0 - prog * 0.85))
            sway = math.sin(dy * 0.55 + ox) * 0.8
            y = base_y - dy
            for x in range(int(cx + ox + sway - tw), int(cx + ox + sway + tw + 1)):
                cv.px(x, y, c("red", 3 if prog < 0.6 else 2))
    # Mid orange flames
    for ox, th in tongues:
        th2 = max(2, int(th * 0.82))
        for dy in range(th2):
            prog = dy / max(1, th2)
            tw = max(0.8, (half_w * 0.30) * (1.0 - prog * 0.85))
            sway = math.sin(dy * 0.55 + ox) * 0.6
            y = base_y - dy
            for x in range(int(cx + ox * 0.85 + sway - tw), int(cx + ox * 0.85 + sway + tw + 1)):
                cv.px(x, y, c("orange", 4 if prog < 0.5 else 3))
    # Bright yellow inner core
    core_h = max(3, int(height * 0.56))
    for dy in range(core_h):
        prog = dy / max(1, core_h)
        tw = max(0.8, (half_w * 0.44) * (1.0 - prog * 0.82))
        y = base_y - dy
        for x in range(int(cx - tw), int(cx + tw + 1)):
            cv.px(x, y, c("yellow", 5 if dy < core_h * 0.45 else 4))
    # Sparks
    cv.px(cx - 3, base_y - height - 2, c("orange", 4))
    cv.px(cx + 2, base_y - height - 1, c("yellow", 5))
    cv.px(cx + 5, base_y - int(height * 0.78), c("orange", 5))


def draw_comb_pot(cv: Canvas, cx: int, bot_y: int, rx: int, h: int, ramp: str = "brick") -> None:
    """Authentic 3/4 comb-patterned prehistoric clay vessel (빗살무늬토기)."""
    top_y = bot_y - h
    for y in range(top_y + 2, bot_y + 1):
        t = (y - (top_y + 2)) / max(1, h - 2)
        # Swelled upper-mid belly tapering toward rounded conical base
        profile = math.sin(min(1.0, t * 0.92 + 0.15) * math.pi * 0.88)
        w_cur = max(2, int(round(rx * (0.55 + 0.50 * profile))))
        for x in range(cx - w_cur, cx + w_cur + 1):
            nx = (x - cx) / max(1, w_cur)
            # Comb herringbone diagonal incisions
            comb = ((x + y) % 3 == 0) if (int(t * 6) % 2 == 0) else ((x - y) % 3 == 0)
            if abs(x - cx) == w_cur:
                idx = 1
            elif nx < -0.25:
                idx = 5 if not comb else 3
            elif nx < 0.30:
                idx = 4 if not comb else 2
            else:
                idx = 2 if not comb else 1
            cv.px(x, y, c(ramp, idx))
    # Flared mouth rim & dark interior cavity
    rim_rx = max(2, rx - 1)
    cv.ellipse_fill(cx, top_y + 2, rim_rx, 2, c(ramp, 5))
    cv.ellipse_fill(cx, top_y + 2, max(1, rim_rx - 1), 1, c("darkwood", 0))
    cv.hline(cx - rim_rx + 1, cx + rim_rx, top_y + 1, c(ramp, 6))


# ---------------------------------------------------------------------------
# 1. ph-f18-prop-boar-spit-bonfire (4x3 = 64x48)
# ---------------------------------------------------------------------------

def build_boar_spit_bonfire() -> Canvas:
    cv = Canvas(4, 3)
    cx, cy = 32, 34
    shadow_disc(cv, cx + 1, cy + 2, 26, 11)
    shadow_disc(cv, 9, 39, 5, 3)
    shadow_disc(cv, 55, 39, 5, 3)

    # Ash & glowing coal bed inside stone ring
    cv.ellipse_fill(cx, cy, 21, 8, c("darkwood", 1))
    cv.ellipse_fill(cx, cy, 17, 6, c("kuro", 1))
    cv.ellipse_fill(cx, cy, 13, 4.5, c("red", 1))
    cv.ellipse_fill(cx, cy, 9, 3, c("orange", 3))

    # Back half of river stone ring
    for deg in range(195, 355, 22):
        rad = math.radians(deg)
        sx = int(cx + math.cos(rad) * 21)
        sy = int(cy + math.sin(rad) * 8)
        cobble(cv, sx, sy, 4, 3, "stone")

    # Charred crossed firewood logs in pit
    draw_pole(cv, 17, 36, 46, 30, 2.0, "darkwood")
    draw_pole(cv, 19, 29, 45, 37, 2.0, "darkwood")
    for ex, ey in [(25, 33), (30, 35), (34, 33), (38, 35), (29, 31), (35, 31)]:
        cv.rect(ex, ey, ex + 2, ey + 2, c("orange", 4))
        cv.px(ex, ey, c("yellow", 5))

    # Lower flames licking underneath the roast
    draw_flames(cv, cx, 34, 13, 14)

    # Left & right Y-fork support stakes
    draw_pole(cv, 9, 40, 9, 17, 2.1, "wood")
    draw_pole(cv, 9, 19, 5, 11, 1.5, "wood")
    draw_pole(cv, 9, 19, 13, 12, 1.5, "wood")
    lash_knot(cv, 9, 20, 2)

    draw_pole(cv, 55, 40, 55, 17, 2.1, "wood")
    draw_pole(cv, 55, 19, 51, 12, 1.5, "wood")
    draw_pole(cv, 55, 19, 59, 11, 1.5, "wood")
    lash_knot(cv, 55, 20, 2)

    # Horizontal spit pole + hand-crank end
    draw_pole(cv, 4, 15, 60, 15, 1.3, "cedar")
    draw_pole(cv, 60, 15, 61, 20, 1.1, "cedar")

    # Giant roasted boar haunch skewered in center (x=19..45, y=8..23)
    # Bone shank ends sticking out left & right
    cv.rect(16, 14, 21, 17, c("cream", 5))
    cv.hline(16, 21, 16, c("cream", 2))
    cv.ellipse_fill(16, 14, 1.5, 2, c("cream", 6))
    cv.rect(43, 14, 48, 17, c("cream", 5))
    cv.hline(43, 48, 16, c("cream", 2))
    cv.ellipse_fill(48, 15, 1.5, 2, c("cream", 6))

    # Plump meat haunch with glazed crust, score marks, and sizzling fat
    for y in range(8, 24):
        for x in range(20, 45):
            nx = (x - 32.0) / 12.5
            ny = (y - 15.5) / 7.5
            d = nx * nx + ny * ny
            if d <= 1.0:
                score = ((x + y * 2) % 6 == 0)
                if d > 0.80:
                    col = c("cha", 1 if ny > 0 else 2)
                elif ny < -0.30 and nx < 0.35:
                    col = c("orange", 5) if ((x * 5 + y) % 7 == 0) else c("cha", 6 if not score else 4)
                elif ny < 0.18:
                    col = c("brick", 5 if not score else 3)
                else:
                    col = c("brick", 3 if not score else 2)
                cv.px(x, y, col)
    # Cut meat cross-section ring on left haunch face
    cv.ellipse_fill(23, 15, 3, 5, c("brick", 5))
    cv.ellipse_fill(23, 15, 2, 3.5, c("red", 4))
    cv.px(23, 15, c("cream", 6))  # marrow bone center
    # Sizzling fat drips falling into fire
    cv.px(29, 25, c("yellow", 5))
    cv.px(35, 26, c("orange", 5))

    # Front tongues of fire & front half of river stone ring
    draw_flames(cv, cx - 5, 36, 6, 8)
    draw_flames(cv, cx + 6, 36, 6, 7)
    for deg in range(10, 178, 20):
        rad = math.radians(deg)
        sx = int(cx + math.cos(rad) * 22)
        sy = int(cy + math.sin(rad) * 8.5)
        cobble(cv, sx, sy, 4, 3, "stone", hi_boost=1 if deg > 90 else 0)

    return cv


# ---------------------------------------------------------------------------
# 2. ph-f18-prop-flint-knapping-anvil (3x2 = 48x32)
# ---------------------------------------------------------------------------

def build_flint_knapping_anvil() -> Canvas:
    cv = Canvas(3, 2)
    shadow_disc(cv, 22, 24, 19, 6)
    shadow_disc(cv, 39, 24, 7, 4)

    # Bark tool tray on the right with finished arrowheads
    cv.ellipse_fill(38, 22, 7, 4.5, c("wood", 1))
    cv.ellipse_fill(38, 21, 6.5, 3.8, c("wood", 3))
    cv.ellipse_fill(38, 21, 5.2, 2.8, c("cedar", 4))
    # 3 sharp leaf arrowheads (obsidian & flint)
    for ax, ay, rmp in [(35, 20, "kuro"), (38, 21, "stone"), (41, 20, "kuro")]:
        cv.vline(ax, ay - 2, ay + 2, c(rmp, 2))
        cv.px(ax - 1, ay, c(rmp, 4))
        cv.px(ax + 1, ay, c(rmp, 1))
        cv.px(ax, ay - 2, c("navy", 5) if rmp == "kuro" else c("stone", 6))

    # Flat-topped anvil boulder (x=5..33, y=6..27)
    # Chiseled vertical front/side faces
    for y in range(13, 27):
        for x in range(5, 34):
            nx = (x - 19.0) / 14.5
            ny = (y - 19.0) / 8.0
            if nx * nx + ny * ny <= 1.05:
                facet = ((x // 4 + y // 3) % 3)
                if y >= 25 or x == 5 or x == 33:
                    col = c("stone", 0)
                elif nx < -0.35:
                    col = c("stone", 3 if facet != 0 else 4)
                elif nx < 0.35:
                    col = c("stone", 2 if facet != 1 else 3)
                else:
                    col = c("stone", 1)
                cv.px(x, y, col)

    # Broad flat 3/4 top working plane (y=6..17)
    cv.ellipse_fill(19, 12, 13.5, 6.0, c("stone", 2))
    cv.ellipse_fill(19, 11.5, 12.5, 5.2, c("stone", 5))
    cv.ellipse_fill(18, 11, 10.5, 4.0, c("stone", 6))
    # Subtle pecking marks on stone anvil top
    for px_x, px_y in [(14, 11), (16, 13), (21, 12), (24, 10)]:
        cv.px(px_x, px_y, c("stone", 4))

    # Tanned buckskin protective pad draped on front-left edge
    for y in range(11, 20):
        for x in range(7, 15):
            if (x - 10) ** 2 + (y - 14) ** 2 <= 18:
                cv.px(x, y, c("cha", 5 if y < 14 else (4 if y < 17 else 2)))

    # Glossy black obsidian core on anvil top (x=16..24, y=7..13)
    cv.ellipse_fill(20, 10, 4.2, 3.0, c("kuro", 0))
    cv.ellipse_fill(19.5, 9.5, 3.4, 2.3, c("kuro", 2))
    # Conchoidal glassy fracture ridges in navy & coolwhite
    cv.hline(17, 21, 8, c("navy", 4))
    cv.px(18, 8, c("coolwhite", 5))
    cv.px(21, 10, c("navy", 3))
    cv.px(19, 11, c("kuro", 1))

    # Curved antler billet hammer resting on right half of anvil
    draw_pole(cv, 24, 14, 30, 9, 1.4, "cream")
    draw_pole(cv, 26, 12, 24, 8, 1.0, "cream")
    cv.px(24, 14, c("cedar", 3))  # antler burr base

    # Scattered obsidian chips & raw nodule at front base
    cobble(cv, 10, 26, 3, 2, "kuro")
    cv.px(9, 25, c("navy", 4))
    for fx, fy in [(16, 27), (20, 28), (27, 27), (31, 26)]:
        cv.rect(fx, fy, fx + 2, fy + 1, c("kuro", 1))
        cv.px(fx, fy, c("navy", 4))

    return cv


# ---------------------------------------------------------------------------
# 3. ph-f18-prop-hide-stretching-frame (3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_hide_stretching_frame() -> Canvas:
    cv = Canvas(3, 3)
    shadow_disc(cv, 24, 42, 19, 4)

    # Rear angled support struts (3/4 depth behind main frame)
    draw_pole(cv, 12, 9, 18, 39, 1.3, "darkwood")
    draw_pole(cv, 36, 9, 41, 39, 1.3, "darkwood")

    # Taut lacing cords stretched between frame and saber-cat pelt
    lacing_anchors = [
        (10, 11, 15, 14), (24, 8, 24, 12), (38, 11, 33, 14),
        (8, 22, 14, 22), (40, 22, 34, 22),
        (7, 33, 13, 31), (24, 37, 24, 33), (41, 33, 35, 31),
        (11, 16, 16, 17), (37, 16, 32, 17),
        (9, 28, 15, 27), (39, 28, 33, 27),
    ]
    for x0, y0, x1, y1 in lacing_anchors:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            lx = int(round(x0 + (x1 - x0) * s / steps))
            ly = int(round(y0 + (y1 - y0) * s / steps))
            cv.px(lx, ly, c("straw", 4 if s % 2 == 0 else 3))

    # Stretched spotted saber-cat pelt (x=13..35, y=11..34)
    for y in range(11, 35):
        for x in range(13, 36):
            dx = x - 24.0
            dy = y - 22.5
            # Organic animal-pelt silhouette: flared leg corners + neck top + tail bottom
            leg_flare = 3.2 if (abs(dy) > 6.5 and abs(dx) > 5.0) else 0.0
            neck_tab = 2.0 if (dy < -8.0 and abs(dx) < 3.5) else 0.0
            half_w = 8.2 + leg_flare + neck_tab - (0.12 * abs(dy) if leg_flare == 0 else 0)
            if abs(dx) <= half_w and abs(dy) <= 11.2:
                edge = (abs(dx) >= half_w - 1.1) or (abs(dy) >= 10.2)
                # Spots / saber-cat rosettes
                spot = (
                    ((x - 18) ** 2 + (y - 17) ** 2 <= 2)
                    or ((x - 28) ** 2 + (y - 16) ** 2 <= 2)
                    or ((x - 22) ** 2 + (y - 22) ** 2 <= 2)
                    or ((x - 30) ** 2 + (y - 24) ** 2 <= 2)
                    or ((x - 19) ** 2 + (y - 28) ** 2 <= 2)
                    or ((x - 27) ** 2 + (y - 29) ** 2 <= 2)
                    or ((x - 24) ** 2 + (y - 14) ** 2 <= 1)
                )
                spot_ring = (
                    ((x - 18) ** 2 + (y - 17) ** 2 == 3)
                    or ((x - 28) ** 2 + (y - 16) ** 2 == 3)
                    or ((x - 22) ** 2 + (y - 22) ** 2 == 3)
                    or ((x - 30) ** 2 + (y - 24) ** 2 == 3)
                )
                if edge:
                    col = c("cream", 4 if dy < 0 else 3)
                elif spot:
                    col = c("kuro", 1)
                elif spot_ring:
                    col = c("cha", 2)
                elif abs(dx) > half_w - 2.4:
                    col = c("cream", 5)
                elif dx + dy * 0.4 < -2:
                    col = c("orange", 5)
                elif dx + dy * 0.4 < 5:
                    col = c("orange", 4)
                else:
                    col = c("cha", 4)
                cv.px(x, y, col)
    # Tail tip at bottom center
    cv.vline(24, 34, 37, c("orange", 3))
    cv.px(24, 37, c("kuro", 1))

    # Main tilted A-frame / rectangular timber poles
    draw_pole(cv, 11, 5, 6, 43, 1.8, "wood")
    draw_pole(cv, 37, 5, 42, 43, 1.8, "wood")
    draw_pole(cv, 7, 8, 41, 8, 1.6, "cedar")
    draw_pole(cv, 5, 37, 43, 37, 1.6, "cedar")

    lash_knot(cv, 10, 8, 2)
    lash_knot(cv, 38, 8, 2)
    lash_knot(cv, 7, 37, 2)
    lash_knot(cv, 41, 37, 2)

    # Small tanning bowl & flint hide-scraper on ground in front
    cobble(cv, 15, 42, 4, 2, "stone")
    cv.ellipse_fill(15, 41, 2.5, 1, c("cha", 3))
    cv.rect(28, 42, 32, 44, c("cedar", 4))
    cv.rect(31, 41, 34, 44, c("kuro", 2))

    return cv


# ---------------------------------------------------------------------------
# 4. ph-f18-prop-meat-smoking-tipi (3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_meat_smoking_tipi() -> Canvas:
    cv = Canvas(3, 3)
    shadow_disc(cv, 24, 40, 18, 6)

    # Smoldering ember pit at center ground (cx=24, cy=39)
    cv.ellipse_fill(24, 39, 12, 4.5, c("darkwood", 1))
    cv.ellipse_fill(24, 39, 9, 3.2, c("red", 1))
    cv.ellipse_fill(24, 39, 6, 2.0, c("orange", 3))
    for ex, ey in [(21, 39), (24, 38), (27, 39), (23, 40)]:
        cv.px(ex, ey, c("yellow", 4))
    for deg in range(0, 360, 36):
        rad = math.radians(deg)
        cobble(cv, int(24 + math.cos(rad) * 12), int(39 + math.sin(rad) * 4.5), 3, 2, "stone")

    # Rear-center tripod pole (drawn behind meat rack)
    draw_pole(cv, 24, 5, 25, 35, 1.5, "darkwood")

    # Subtle rising smoke puffs
    for sx, sy in [(22, 33), (26, 31), (23, 29), (25, 13), (23, 10)]:
        cv.rect(sx, sy, sx + 2, sy + 2, c("stone", 5))
        cv.px(sx, sy, c("white", 4))

    # Horizontal smoking crossbars (upper y=17, lower y=24)
    draw_pole(cv, 14, 17, 34, 17, 1.2, "cedar")
    draw_pole(cv, 11, 25, 37, 25, 1.2, "cedar")

    # Hanging strips of cured red meat & ribs
    upper_strips = [(17, 18, 7), (21, 18, 8), (25, 18, 7), (29, 18, 8)]
    for mx, my, mh in upper_strips:
        cv.px(mx, my - 1, c("straw", 4))
        for dy in range(mh):
            w_m = 2 if (1 <= dy <= mh - 2) else 1
            for dx in range(-w_m // 2, w_m // 2 + 1):
                col = c("red", 4 if dx <= 0 and dy < 4 else 3) if dy % 3 != 2 else c("brick", 3)
                cv.px(mx + dx, my + dy, col)
        cv.px(mx, my + 2, c("cream", 5))  # fat marbling

    lower_strips = [(14, 26, 8), (18, 26, 9), (23, 26, 8), (28, 26, 9), (32, 26, 8)]
    for mx, my, mh in lower_strips:
        cv.px(mx, my - 1, c("straw", 4))
        for dy in range(mh):
            cv.px(mx - 1, my + dy, c("red", 4 if dy < 5 else 3))
            cv.px(mx, my + dy, c("brick", 4 if dy % 2 == 0 else 2))
            if 2 <= dy <= mh - 3:
                cv.px(mx + 1, my + dy, c("red", 1))
        cv.px(mx - 1, my + 3, c("cream", 5))

    # Front-left and front-right tripod poles converging at apex
    draw_pole(cv, 25, 4, 6, 43, 1.8, "wood")
    draw_pole(cv, 23, 4, 42, 43, 1.8, "wood")
    lash_knot(cv, 24, 7, 2)
    lash_knot(cv, 16, 17, 1)
    lash_knot(cv, 32, 17, 1)
    lash_knot(cv, 13, 25, 1)
    lash_knot(cv, 35, 25, 1)

    return cv


# ---------------------------------------------------------------------------
# 5. ph-f18-prop-earthen-pottery-kiln (3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_earthen_pottery_kiln() -> Canvas:
    cv = Canvas(3, 3)
    shadow_disc(cv, 20, 39, 17, 6)
    shadow_disc(cv, 39, 40, 8, 4)

    # Clay foundation ring of boulders & packed earth around kiln base
    cv.ellipse_fill(19, 38, 16, 5.5, c("earth", 0))
    for deg in range(15, 175, 28):
        rad = math.radians(deg)
        cobble(cv, int(19 + math.cos(rad) * 15), int(38 + math.sin(rad) * 5), 3, 2, "stone")

    # Beehive red-clay dome kiln (cx=19, top=8, base=38, rx=14)
    for y in range(8, 39):
        t = (y - 8) / 30.0
        # Beehive parabolic dome profile
        rx_y = max(4.0, 14.5 * math.sin(min(1.0, 0.22 + t * 0.78) * math.pi * 0.56))
        coil_band = (y % 5 == 0)
        for x in range(int(19 - rx_y), int(19 + rx_y + 1)):
            nx = (x - 19.0) / max(1.0, rx_y)
            crack = ((x * 7 + y * 3) % 23 == 0)
            if abs(x - 19.0) >= rx_y - 1.0:
                col = c("brick", 1)
            elif coil_band:
                col = c("earth", 2 if nx > 0 else 4)
            elif nx < -0.30 and t < 0.75:
                col = c("brick", 6 if t < 0.35 else 5)
            elif nx < 0.25:
                col = c("brick", 4) if not crack else c("earth", 3)
            else:
                col = c("brick", 2) if not crack else c("brick", 1)
            cv.px(x, y, col)

    # 3/4 top smoke-vent collar on dome crown
    cv.ellipse_fill(19, 9, 5.5, 2.5, c("brick", 5))
    cv.ellipse_fill(19, 9, 3.8, 1.5, c("kuro", 1))
    cv.ellipse_fill(19, 9.5, 2.5, 1.0, c("orange", 3))
    cv.hline(15, 23, 7, c("brick", 6))

    # Arched glowing stoking fire-mouth at front (x=13..25, y=26..39)
    for y in range(26, 40):
        arch_w = 6 if y >= 30 else max(2, 6 - (30 - y))
        for x in range(19 - arch_w, 19 + arch_w + 1):
            if abs(x - 19) >= arch_w - 1 or y == 26:
                cv.px(x, y, c("brick", 1) if x > 19 else c("earth", 4))
            else:
                # Glowing kiln interior
                dist_c = abs(x - 19) + max(0, 35 - y) * 0.5
                if dist_c < 2.5:
                    cv.px(x, y, c("yellow", 5))
                elif dist_c < 4.2:
                    cv.px(x, y, c("orange", 4))
                else:
                    cv.px(x, y, c("red", 3))
    # Glowing coals & warm floor spill in front of stoke mouth
    cv.ellipse_fill(19, 40, 5, 1.8, c("orange", 3))
    cv.rect(17, 39, 21, 41, c("yellow", 4))

    # Newly baked comb-patterned clay pots beside kiln (right side)
    draw_comb_pot(cv, 37, 39, 5, 12, "brick")
    draw_comb_pot(cv, 42, 43, 4, 9, "cha")
    # Unfired pale clay pot drying in front-left
    draw_comb_pot(cv, 8, 43, 3, 7, "earth")

    return cv


# ---------------------------------------------------------------------------
# 6. ph-f18-prop-stone-saddle-quern (2x2 = 32x32)
# ---------------------------------------------------------------------------

def build_stone_saddle_quern() -> Canvas:
    cv = Canvas(2, 2)
    shadow_disc(cv, 14, 24, 12, 5)
    shadow_disc(cv, 24, 15, 6, 4)

    # Woven reed basket brimming with golden wild grain seeds (top-right x=18..30, y=4..17)
    for y in range(7, 17):
        t = (y - 7) / 9.0
        rx_b = int(round(5.8 - t * 1.2))
        for x in range(24 - rx_b, 24 + rx_b + 1):
            weave = ((x + y) % 2 == 0)
            if abs(x - 24) == rx_b or y == 16:
                col = c("straw", 1)
            elif x < 24:
                col = c("straw", 4 if weave else 3)
            else:
                col = c("cedar", 3 if weave else 2)
            cv.px(x, y, col)
    cv.ellipse_fill(24, 7, 5.5, 2.6, c("straw", 5))
    cv.ellipse_fill(24, 7, 4.4, 2.0, c("yellow", 4))
    for gx, gy in [(22, 6), (24, 7), (26, 6), (23, 8), (25, 8)]:
        cv.px(gx, gy, c("yellow", 5))

    # Heavy concave saddle quern granite slab (x=2..23, y=11..28)
    for y in range(15, 28):
        for x in range(2, 24):
            nx = (x - 12.5) / 11.0
            ny = (y - 21.0) / 6.8
            if nx * nx + ny * ny <= 1.0:
                if y >= 26 or x == 2 or x == 23:
                    col = c("stone", 0)
                elif nx < -0.25:
                    col = c("stone", 3)
                elif nx < 0.35:
                    col = c("stone", 2)
                else:
                    col = c("stone", 1)
                cv.px(x, y, col)

    # Concave dished upper grinding bed
    cv.ellipse_fill(12.5, 16, 10.5, 5.2, c("stone", 4))
    cv.ellipse_fill(12.5, 15.5, 9.2, 4.3, c("stone", 5))
    cv.ellipse_fill(12.5, 16, 7.2, 3.2, c("stone", 3))  # concave dip shadow
    # Crushed golden meal & pale flour spread in center trough
    cv.ellipse_fill(12.5, 16.5, 5.8, 2.4, c("straw", 5))
    cv.ellipse_fill(13, 17, 4.0, 1.6, c("cream", 6))
    for sx, sy in [(9, 15), (16, 18), (11, 18), (15, 15)]:
        cv.px(sx, sy, c("yellow", 4))

    # Two-handed cylindrical rolling stone (mano) resting across saddle (x=6..19, y=12..16)
    draw_pole(cv, 6, 15, 19, 13, 2.1, "stone")
    cv.hline(8, 17, 13, c("stone", 6))

    # Small spilled flour catch-hide & seeds at front-right
    cv.ellipse_fill(23, 24, 4.5, 2.5, c("cha", 4))
    cv.ellipse_fill(23, 24, 2.8, 1.4, c("cream", 5))
    cv.px(22, 24, c("yellow", 5))

    return cv


# ---------------------------------------------------------------------------
# 7. ph-f18-prop-mammoth-war-drum (3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_mammoth_war_drum() -> Canvas:
    cv = Canvas(3, 3)
    cx = 23
    shadow_disc(cv, cx + 1, 40, 19, 6)

    # Flared hollow giant tree-stump body (y=16..42)
    for y in range(16, 43):
        t = (y - 16) / 26.0
        # Slight waist in middle, flaring root buttresses at bottom
        flare = 3.5 * (t ** 2.4)
        rx_d = 14.0 - 1.0 * math.sin(t * math.pi) + flare
        for x in range(int(cx - rx_d), int(cx + rx_d + 1)):
            nx = (x - cx) / max(1.0, rx_d)
            bark_groove = ((x + (y // 4)) % 4 == 0)
            if abs(x - cx) >= rx_d - 1.0 or y == 42:
                col = c("darkwood", 0)
            elif nx < -0.35:
                col = c("wood", 5 if not bark_groove else 3)
            elif nx < 0.25:
                col = c("wood", 4 if not bark_groove else 2)
            else:
                col = c("wood", 2 if not bark_groove else 1)
            cv.px(x, y, col)

    # Carved tribal relief band around mid-belly of stump (y=29..33)
    for x in range(cx - 13, cx + 14):
        zig = (x % 4)
        if zig in (0, 2):
            cv.px(x, 30 + (1 if zig == 2 else 0), c("red", 3))
            cv.px(x, 32, c("cream", 4))

    # Stretched mammoth-hide skirt & zigzag rawhide tension thongs (y=16..24)
    for y in range(17, 23):
        rx_h = 14.3
        for x in range(int(cx - rx_h), int(cx + rx_h + 1)):
            scallop = 20 + ((x * 3) % 3)
            if y <= scallop:
                nx = (x - cx) / rx_h
                cv.px(x, y, c("cream", 4 if nx < -0.2 else (3 if nx < 0.3 else 2)))
    # Zigzag rawhide cords down to wooden tension pegs
    for px_i in range(cx - 12, cx + 13, 4):
        cv.px(px_i, 25, c("cedar", 5))
        cv.px(px_i, 26, c("darkwood", 1))
        draw_pole(cv, px_i - 2, 20, px_i, 25, 0.6, "straw")
        draw_pole(cv, px_i + 2, 20, px_i, 25, 0.6, "straw")

    # 3/4 Top stretched mammoth-hide drumhead (cx=23, cy=15, rx=14.5, ry=6.8)
    cv.ellipse_fill(cx, 15.5, 14.8, 7.0, c("cream", 1))
    cv.ellipse_fill(cx, 15, 14.0, 6.4, c("cream", 5))
    cv.ellipse_fill(cx - 1.5, 14.2, 10.5, 4.6, c("cream", 6))

    # Painted red ochre tribal sun-ring & spiral war markings on drumhead
    for deg in range(0, 360, 8):
        rad = math.radians(deg)
        cv.px(int(round(cx + math.cos(rad) * 9.5)), int(round(15 + math.sin(rad) * 4.2)), c("red", 3))
        if deg % 45 == 0:
            cv.px(int(round(cx + math.cos(rad) * 11.5)), int(round(15 + math.sin(rad) * 5.0)), c("red", 2))
    cv.ellipse_fill(cx, 15, 3.2, 1.6, c("red", 3))
    cv.ellipse_fill(cx, 15, 1.5, 0.8, c("cream", 6))

    # Heavy bone drumsticks: one resting on drumhead, one leaning against right side
    draw_pole(cv, 14, 11, 25, 14, 1.1, "cream")
    cv.ellipse_fill(26, 14, 2.2, 1.6, c("cha", 4))
    cv.px(25, 13, c("cha", 6))

    draw_pole(cv, 39, 22, 43, 41, 1.3, "cream")
    cv.ellipse_fill(38.5, 21.5, 2.4, 2.0, c("cha", 4))
    cv.px(38, 20, c("cha", 6))

    return cv


# ---------------------------------------------------------------------------
# 8. ph-f18-prop-painted-totem-tall (2x5 = 32x80)
# ---------------------------------------------------------------------------

def build_painted_totem_tall() -> Canvas:
    cv = Canvas(2, 5)
    cx = 16
    shadow_disc(cv, cx, 74, 12, 4)

    # Stone cairn socket around base (y=67..76)
    for sx, sy, rx, ry in [(9, 72, 4, 2), (23, 72, 4, 2), (12, 74, 4, 3), (20, 74, 4, 3), (16, 75, 5, 2)]:
        cobble(cv, sx, sy, rx, ry, "stone")

    # Central carved cedar trunk column (x=9..22, y=7..73)
    for y in range(8, 73):
        for x in range(9, 23):
            nx = (x - 15.5) / 7.0
            grain = ((x * 3 + y) % 9 == 0)
            if x in (9, 22):
                col = c("wood", 0)
            elif nx < -0.30:
                col = c("cedar", 5 if not grain else 4)
            elif nx < 0.28:
                col = c("wood", 5 if not grain else 4)
            else:
                col = c("wood", 2 if not grain else 1)
            cv.px(x, y, col)

    # Outstretched Thunder-Bird / Eagle wings at top tier (x=1..30, y=12..25)
    for side in (-1, 1):
        for dx in range(6, 16):
            x = cx + side * dx
            lift = (dx - 6) // 3
            y_top = 14 - lift
            y_bot = 24 - lift // 2
            for y in range(y_top, y_bot + 1):
                feather_col = (dx - 6) % 3
                if y == y_top:
                    col = c("wood", 1)
                elif y <= y_top + 2:
                    col = c("red", 4 if side < 0 else 3)
                elif y <= y_top + 5:
                    col = c("teal", 4 if feather_col != 0 else 2)
                elif y == y_bot:
                    col = c("wood", 0)
                else:
                    col = c("yellow", 5 if feather_col == 1 else 3)
                cv.px(x, y, col)

    # Top Tier: Thunder-Eagle head + 3/4 flat carved crown (y=5..27)
    cv.ellipse_fill(cx, 7, 6.5, 2.5, c("cedar", 5))
    cv.hline(11, 21, 5, c("cedar", 6))
    # Feather crest tufts
    cv.vline(13, 3, 6, c("red", 4))
    cv.vline(16, 2, 6, c("teal", 4))
    cv.vline(19, 3, 6, c("red", 3))
    # Eagle face: teal eye-masks & curved yellow hooked beak
    cv.rect(11, 10, 15, 14, c("teal", 4))
    cv.rect(17, 10, 21, 14, c("teal", 3))
    cv.px(12, 11, c("yellow", 5))
    cv.px(19, 11, c("yellow", 5))
    cv.px(13, 12, c("kuro", 0))
    cv.px(18, 12, c("kuro", 0))
    # Protruding hooked yellow beak
    cv.rect(14, 13, 18, 19, c("yellow", 4))
    cv.vline(15, 13, 20, c("yellow", 5))
    cv.px(16, 20, c("orange", 3))
    # Painted eagle breast chevron
    for dy in range(21, 27):
        cv.hline(12, 20, dy, c("red", 3) if dy % 2 == 0 else c("cream", 5))

    # Tier divider groove
    cv.hline(9, 23, 27, c("darkwood", 0))
    cv.hline(10, 22, 28, c("cedar", 5))

    # Middle Tier: Cave-Bear spirit (y=29..49)
    # Round carved bear ears sticking out
    cv.rect(8, 29, 11, 33, c("wood", 4))
    cv.rect(21, 29, 24, 33, c("wood", 2))
    cv.px(9, 30, c("red", 3))
    cv.px(22, 30, c("red", 2))
    # Teal war-paint brows & fierce eyes
    cv.hline(11, 15, 32, c("teal", 5))
    cv.hline(17, 21, 32, c("teal", 4))
    cv.rect(11, 33, 14, 35, c("cream", 6))
    cv.rect(18, 33, 21, 35, c("cream", 5))
    cv.px(12, 34, c("kuro", 0))
    cv.px(19, 34, c("kuro", 0))
    # Snout & fanged red maw
    cv.rect(13, 35, 19, 38, c("cedar", 5))
    cv.rect(15, 35, 17, 37, c("kuro", 1))
    cv.outline_box(11, 38, 21, 43, c("red", 3), c("wood", 1))
    for fx in (12, 15, 17, 19):
        cv.px(fx, 39, c("cream", 6))
        cv.px(fx, 41, c("cream", 5))
    # Bear claws clutching teal/yellow sun-shield on belly
    cv.ellipse_fill(cx, 46, 3.8, 2.5, c("teal", 4))
    cv.ellipse_fill(cx, 46, 2.0, 1.3, c("yellow", 5))
    cv.rect(10, 44, 13, 48, c("wood", 4))
    cv.rect(19, 44, 22, 48, c("wood", 3))

    # Tier divider groove
    cv.hline(9, 23, 49, c("darkwood", 0))
    cv.hline(10, 22, 50, c("cedar", 5))

    # Bottom Tier: Horned Ceratopsian / Dino guardian (y=51..71)
    # Painted frill crest fanning slightly wider (x=7..25, y=51..57)
    for y in range(51, 57):
        cv.hline(7, 25, y, c("red", 3 if y < 54 else 2))
    for kx in (8, 12, 16, 20, 23):
        cv.rect(kx, 51, kx + 2, 53, c("yellow", 5))
        cv.px(kx, 54, c("teal", 4))
    # Brow horns & nasal horn protruding in cream
    draw_pole(cv, 11, 57, 6, 54, 1.1, "cream")
    draw_pole(cv, 21, 57, 26, 54, 1.1, "cream")
    cv.rect(15, 60, 17, 64, c("cream", 6))
    # Dino eyes & heavy jaw
    cv.rect(11, 58, 14, 60, c("yellow", 5))
    cv.rect(18, 58, 21, 60, c("yellow", 4))
    cv.px(12, 59, c("kuro", 0))
    cv.px(19, 59, c("kuro", 0))
    cv.outline_box(11, 64, 21, 70, c("teal", 2), c("wood", 1))
    for tx in range(12, 20, 2):
        cv.px(tx, 66, c("cream", 6))

    return cv


# ---------------------------------------------------------------------------
# 9. ph-f18-prop-bone-chime-arch (3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_bone_chime_arch() -> Canvas:
    cv = Canvas(3, 3)
    shadow_disc(cv, 9, 42, 7, 3)
    shadow_disc(cv, 39, 42, 7, 3)
    shadow_disc(cv, 24, 43, 12, 2)

    # Stone cairn bases on left & right
    for sx, sy in [(6, 41), (11, 41), (8, 43), (37, 41), (42, 41), (40, 43)]:
        cobble(cv, sx, sy, 4, 2, "stone")

    # Hanging cords, bleached bones, spiral shells & turquoise feathers (drawn before top arch knots)
    chimes = [
        (13, 14, 29, "feather"),
        (17, 10, 33, "bone"),
        (21, 8, 27, "shell"),
        (24, 8, 35, "skull"),
        (27, 8, 28, "feather"),
        (31, 10, 33, "bone"),
        (35, 14, 29, "shell"),
    ]
    for cx, y_top, y_bot, kind in chimes:
        # Sinew cord
        for y in range(y_top, y_bot - 5):
            cv.px(cx, y, c("straw", 3 if y % 2 == 0 else 4))
        if kind == "bone":
            # Bleached femur / rib bone chime
            cv.vline(cx, y_bot - 7, y_bot, c("cream", 5))
            cv.vline(cx + 1, y_bot - 6, y_bot - 1, c("cream", 3))
            cv.rect(cx - 1, y_bot - 7, cx + 2, y_bot - 5, c("cream", 6))
            cv.rect(cx - 1, y_bot - 1, cx + 2, y_bot + 1, c("cream", 4))
        elif kind == "feather":
            # Turquoise / teal shamanic feather with cream quill
            cv.vline(cx, y_bot - 7, y_bot + 1, c("cream", 5))
            for dy in range(1, 7):
                cv.px(cx - 1, y_bot - dy, c("teal", 5 if dy > 3 else 4))
                cv.px(cx + 1, y_bot - dy, c("teal", 3 if dy > 3 else 2))
            cv.px(cx, y_bot, c("teal", 5))
        elif kind == "shell":
            # Spiral seashell & amber bead
            cv.px(cx, y_bot - 7, c("orange", 4))
            cv.ellipse_fill(cx, y_bot - 3, 2.2, 2.8, c("kinari", 4))
            cv.px(cx - 1, y_bot - 4, c("cream", 6))
            cv.px(cx, y_bot - 3, c("orange", 3))
            # Lower small teal feather tail
            cv.vline(cx, y_bot, y_bot + 3, c("teal", 4))
        elif kind == "skull":
            # Center bird/fox skull amulet + dangling turquoise feathers
            cv.ellipse_fill(cx, y_bot - 11, 3.2, 2.5, c("cream", 5))
            cv.px(cx - 1, y_bot - 12, c("cream", 6))
            cv.px(cx - 1, y_bot - 11, c("kuro", 1))
            cv.px(cx + 1, y_bot - 11, c("kuro", 1))
            cv.vline(cx, y_bot - 9, y_bot - 6, c("cream", 4))
            # Twin teal feathers below skull
            for ox in (-2, 2):
                for dy in range(5):
                    cv.px(cx + ox, y_bot - 5 + dy, c("teal", 5 if ox < 0 else 3))
                    cv.px(cx + ox // 2, y_bot - 4 + dy, c("teal", 4))

    # Curved driftwood & antler arch frame
    arch_pts = [(8, 41), (8, 25), (12, 13), (18, 7), (24, 6), (30, 7), (36, 13), (40, 25), (40, 41)]
    for i in range(len(arch_pts) - 1):
        x0, y0 = arch_pts[i]
        x1, y1 = arch_pts[i + 1]
        draw_pole(cv, x0, y0, x1, y1, 1.8, "wood" if i in (0, 1, 6, 7) else "cedar")

    # Antler tines branching off upper arch shoulders
    draw_pole(cv, 12, 13, 6, 7, 1.1, "cream")
    draw_pole(cv, 9, 10, 11, 5, 0.9, "cream")
    draw_pole(cv, 36, 13, 42, 7, 1.1, "cream")
    draw_pole(cv, 39, 10, 37, 5, 0.9, "cream")

    lash_knot(cv, 12, 13, 2)
    lash_knot(cv, 24, 6, 2)
    lash_knot(cv, 36, 13, 2)

    return cv


# ---------------------------------------------------------------------------
# 10. ph-f18-prop-spear-atlatl-rack (3x2 = 48x32)
# ---------------------------------------------------------------------------

def build_spear_atlatl_rack() -> Canvas:
    cv = Canvas(3, 2)
    shadow_disc(cv, 24, 27, 20, 3.5)

    # 3/4 Base runners (left & right timber skids)
    draw_pole(cv, 6, 24, 11, 29, 1.5, "darkwood")
    draw_pole(cv, 37, 24, 42, 29, 1.5, "darkwood")

    # Rear uprights & rear rail
    draw_pole(cv, 7, 24, 10, 10, 1.4, "darkwood")
    draw_pole(cv, 38, 24, 36, 10, 1.4, "darkwood")
    draw_pole(cv, 8, 13, 40, 13, 1.2, "wood")

    # 5 Flint & obsidian-tipped hunting spears leaning in rack
    spear_xs = [13, 18, 23, 28, 33]
    for idx, sx in enumerate(spear_xs):
        # Hardwood shaft
        draw_pole(cv, sx + 1, 28, sx - 1, 6, 0.9, "cedar" if idx % 2 == 0 else "wood")
        # Sinew binding below spearhead
        cv.rect(sx - 2, 6, sx + 1, 8, c("straw", 4))
        # Red feather tassel on alternate spears
        if idx in (0, 2, 4):
            cv.px(sx - 3, 7, c("red", 4))
            cv.px(sx - 3, 8, c("red", 3))
        # Knapped leaf spearhead (alternating obsidian & pale flint)
        rmp = "kuro" if idx % 2 == 0 else "stone"
        for dy in range(5):
            hw = 1 if dy in (1, 2, 3) else 0
            for dx in range(-hw, hw + 1):
                col = c("navy", 4) if (rmp == "kuro" and dx < 0) else c(rmp, 5 if dx <= 0 else 2)
                cv.px(sx - 1 + dx, 1 + dy, col)

    # Front A-frame uprights & front crossbar
    draw_pole(cv, 10, 28, 10, 11, 1.5, "wood")
    draw_pole(cv, 41, 28, 37, 11, 1.5, "wood")
    draw_pole(cv, 8, 19, 42, 19, 1.3, "cedar")
    lash_knot(cv, 10, 19, 1)
    lash_knot(cv, 39, 19, 1)

    # Two carved bone & wood hooked atlatls (spear-throwers) resting across front hooks
    # Upper bone atlatl (x=14..35, y=16..18)
    draw_pole(cv, 14, 17, 34, 16, 1.1, "cream")
    cv.px(34, 14, c("cream", 6))  # atlatl spur hook
    cv.px(34, 15, c("cream", 5))
    cv.rect(15, 16, 18, 19, c("cha", 4))  # leather finger loop grip
    cv.px(23, 17, c("stone", 4))  # polished bannerstone counterweight

    # Lower wood & bone atlatl (x=15..36, y=22..24)
    draw_pole(cv, 15, 23, 35, 22, 1.1, "cedar")
    cv.px(35, 20, c("cream", 6))  # bone spur hook
    cv.px(35, 21, c("cream", 4))
    cv.rect(16, 22, 19, 25, c("straw", 4))

    return cv


# ---------------------------------------------------------------------------
# 11. ph-f18-prop-wicker-fish-weir (3x2 = 48x32)
# ---------------------------------------------------------------------------

def build_wicker_fish_weir() -> Canvas:
    cv = Canvas(3, 2)
    shadow_disc(cv, 24, 24, 20, 6)

    # Drying woven fish net draped across wooden stakes at rear-right (x=22..45, y=4..26)
    draw_pole(cv, 25, 4, 24, 22, 1.2, "wood")
    draw_pole(cv, 44, 6, 43, 26, 1.2, "wood")
    # Diamond mesh net between stakes & ground
    for y in range(6, 25):
        sag = int(2.5 * math.sin(((y - 6) / 18.0) * math.pi))
        for x in range(25, 44):
            top_rope = 6 + int((x - 25) * 2 / 19) + int(1.8 * math.sin((x - 25) * math.pi / 19))
            if y >= top_rope:
                if (x + y + sag) % 3 == 0 or y == top_rope:
                    cv.px(x, y, c("straw", 4 if y == top_rope else 2))
    # Wooden cork floats along top rope & stone sinkers at bottom
    for fx in (28, 33, 38, 42):
        fy = 6 + int((fx - 25) * 2 / 19) + 1
        cv.rect(fx, fy, fx + 2, fy + 2, c("cedar", 5))
        cobble(cv, fx, 25, 2, 1, "stone")

    # Second angled conical willow weir trap behind (x=15..36, y=6..18)
    for dx in range(20):
        x = 16 + dx
        t = dx / 19.0
        ry = max(1.2, 5.2 * (1.0 - t * 0.78))
        cy = 12 - dx * 0.12
        hoop = (dx % 5 == 1)
        for y in range(int(cy - ry), int(cy + ry + 1)):
            rib = ((y + dx) % 2 == 0)
            if hoop:
                col = c("cedar", 4 if y < cy else 2)
            else:
                col = c("straw", 4 if (y < cy and rib) else (3 if rib else 2))
            cv.px(x, y, col)

    # Primary foreground conical woven fish-weir basket (mouth at left x=6, tail at x=33, cy=21)
    for dx in range(28):
        x = 6 + dx
        t = dx / 27.0
        ry = max(1.4, 6.8 * (1.0 - t * 0.80))
        cy = 20.5 + t * 1.5
        hoop = (dx in (1, 7, 14, 21, 26))
        for y in range(int(cy - ry), int(cy + ry + 1)):
            ny = (y - cy) / max(1.0, ry)
            rib = (y % 2 == 0)
            if abs(ny) > 0.82:
                col = c("straw", 1)
            elif hoop:
                col = c("cedar", 5 if ny < 0 else 2)
            elif ny < -0.25:
                col = c("straw", 5 if rib else 4)
            elif ny < 0.30:
                col = c("straw", 4 if rib else 3)
            else:
                col = c("cedar", 2 if rib else 1)
            cv.px(x, y, col)

    # Inverted funnel mouth at left end of primary fish weir (x=4..9, cy=20.5)
    cv.ellipse_fill(6, 20.5, 2.8, 6.5, c("cedar", 4))
    cv.ellipse_fill(6.5, 20.5, 1.8, 4.8, c("straw", 2))
    cv.ellipse_fill(7, 20.5, 1.2, 2.8, c("darkwood", 0))

    # Freshly caught silver-teal river fish gleaming on net/ground at front-right (x=32..40, y=24..28)
    cv.ellipse_fill(36, 26, 3.5, 1.8, c("teal", 4))
    cv.hline(34, 38, 25, c("coolwhite", 5))
    cv.px(39, 25, c("teal", 3))
    cv.px(39, 27, c("teal", 3))
    cv.px(34, 26, c("kuro", 0))

    return cv


# ---------------------------------------------------------------------------
# 12. ph-f18-prop-berry-dye-vats (3x2 = 48x32)
# ---------------------------------------------------------------------------

def draw_hollow_log_vat(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    dye_ramp: str,
) -> None:
    """3/4 hollowed half-log trough brimming with liquid dye."""
    w = x1 - x0
    # Rounded bark exterior & cut log end-grain
    for y in range(y0 + 3, y1):
        t = (y - (y0 + 3)) / max(1, y1 - (y0 + 3))
        inset = 1 if t > 0.82 else 0
        for x in range(x0 + inset, x1 - inset):
            bark = ((x + y * 2) % 5 == 0)
            if y == y1 - 1 or x in (x0 + inset, x1 - inset - 1):
                col = c("wood", 0)
            elif y < y0 + 8:
                col = c("cedar", 4)
            elif t < 0.55:
                col = c("wood", 4 if not bark else 3)
            else:
                col = c("wood", 2 if not bark else 1)
            cv.px(x, y, col)

    # Top cut rim of hollowed log (3/4 open top ~42% height)
    rim_h = max(7, (y1 - y0) // 2)
    cv.outline_box(x0 + 1, y0, x1 - 1, y0 + rim_h, c("cedar", 4), c("wood", 1), hi=c("cedar", 5))
    # End-grain rings on front-left/right corners
    cv.px(x0 + 2, y0 + rim_h + 1, c("cedar", 5))
    cv.px(x1 - 3, y0 + rim_h + 1, c("cedar", 3))

    # Brimming dye pool inside cavity
    cv.rect(x0 + 3, y0 + 2, x1 - 3, y0 + rim_h - 1, c(dye_ramp, 2))
    cv.rect(x0 + 4, y0 + 3, x1 - 4, y0 + rim_h - 2, c(dye_ramp, 3))
    # Liquid surface ripples & specular highlight
    cv.hline(x0 + 5, x0 + w // 2 + 2, y0 + 3, c(dye_ramp, 5))
    cv.hline(x0 + w // 2, x1 - 5, y0 + 5, c(dye_ramp, 4))


def build_berry_dye_vats() -> Canvas:
    cv = Canvas(3, 2)
    shadow_disc(cv, 13, 24, 11, 4)
    shadow_disc(cv, 35, 26, 11, 4)

    # Left hollowed log vat: Crimson berry dye (x=3..23, y=6..24)
    draw_hollow_log_vat(cv, 3, 6, 23, 24, "red")
    # Floating crushed berries & wooden stirring paddle sticking out
    for bx, by in [(8, 10), (14, 11), (18, 9)]:
        cv.px(bx, by, c("red", 5))
        cv.px(bx + 1, by, c("red", 1))
    draw_pole(cv, 16, 11, 21, 2, 1.0, "cedar")
    cv.px(16, 11, c("red", 4))

    # Right hollowed log vat: Deep blue woad dye (x=24..45, y=9..27)
    draw_hollow_log_vat(cv, 24, 9, 45, 27, "blue")
    # Half-dyed pale hide/cloth draped out over front rim of woad vat (x=31..38, y=13..26)
    for y in range(13, 26):
        for x in range(31, 38):
            if y < 17:
                col = c("blue", 4 if x < 35 else 3)
            elif y < 20:
                col = c("blue", 5 if (x + y) % 2 == 0 else 4)
            else:
                col = c("cream", 5 if x < 35 else 3)
            cv.px(x, y, col)

    # Small basket of red berries & blue woad leaves at front-left (x=5..13, y=22..29)
    cv.ellipse_fill(9, 26, 4.2, 2.8, c("straw", 2))
    cv.ellipse_fill(9, 25, 3.5, 2.0, c("straw", 4))
    for rx_p, ry_p in [(7, 24), (9, 25), (11, 24), (8, 25)]:
        cv.px(rx_p, ry_p, c("red", 4))
    cv.px(10, 24, c("red", 5))

    return cv


# ---------------------------------------------------------------------------
# 13. ph-f18-prop-gourd-water-cluster (2x2 = 32x32)
# ---------------------------------------------------------------------------

def build_gourd_water_cluster() -> Canvas:
    cv = Canvas(2, 2)
    shadow_disc(cv, 16, 26, 13, 4.5)

    # Woven straw ring pad under large cord-marked clay water jar (right x=15..29, y=8..28)
    cv.ellipse_fill(22, 27, 6.5, 2.2, c("straw", 3))
    draw_comb_pot(cv, 22, 27, 6, 17, "brick")
    # Brimming fresh water gleam in clay jar mouth
    cv.ellipse_fill(22, 12, 3.5, 1.2, c("glass", 3))
    cv.hline(20, 24, 12, c("glass", 5))
    # Rope neck collar on clay jar
    cv.hline(18, 26, 14, c("straw", 4))
    cv.hline(18, 26, 15, c("straw", 2))

    # Giant double-bulbed calabash gourd in knotted rope net (left x=3..17, y=5..28)
    cv.ellipse_fill(10, 27, 5.8, 2.0, c("straw", 3))
    for y in range(7, 28):
        if y < 15:
            # Upper gourd bulb
            t = (y - 7) / 8.0
            rx_g = 1.5 + 2.8 * math.sin(t * math.pi)
        else:
            # Larger lower gourd belly
            t = (y - 14) / 13.0
            rx_g = 2.2 + 4.3 * math.sin(t * math.pi * 0.92)
        for x in range(int(round(10 - rx_g)), int(round(10 + rx_g + 1))):
            nx = (x - 10.0) / max(1.0, rx_g)
            rope = ((x + y) % 4 == 0) or ((x - y) % 4 == 0)
            if abs(x - 10.0) >= rx_g - 0.8:
                col = c("orange", 1)
            elif rope and y >= 10:
                col = c("straw", 5 if nx < 0 else 3)
            elif nx < -0.25:
                col = c("orange", 5)
            elif nx < 0.30:
                col = c("orange", 4 if y != 15 else 2)
            else:
                col = c("orange", 2)
            cv.px(x, y, col)
    # Wooden cork stopper in top of giant gourd
    cv.rect(9, 4, 12, 7, c("wood", 4))
    cv.hline(9, 12, 4, c("cedar", 5))
    cv.hline(8, 13, 15, c("straw", 4))  # waist cinch cord

    # Smaller pale yellow-orange canteen gourd resting in front-center (x=13..21, y=19..29)
    cv.ellipse_fill(17, 25, 3.8, 3.5, c("straw", 2))
    cv.ellipse_fill(16.8, 24.5, 3.2, 3.0, c("orange", 4))
    cv.ellipse_fill(16, 23.5, 1.8, 1.6, c("yellow", 5))
    cv.rect(16, 20, 18, 22, c("orange", 5))
    cv.rect(16, 19, 18, 20, c("wood", 3))
    cv.hline(14, 20, 25, c("straw", 4))

    return cv


# ---------------------------------------------------------------------------
# 14. ph-f18-prop-travois-drag-sled (4x2 = 64x32)
# ---------------------------------------------------------------------------

def build_travois_drag_sled() -> Canvas:
    cv = Canvas(4, 2)
    shadow_disc(cv, 33, 22, 23, 6)

    # Rear-upper pole of V-frame (nose hitch at left x=4,y=13 -> drag tail at right x=58,y=18)
    draw_pole(cv, 4, 13, 58, 18, 1.6, "wood")
    # Cross-braces & rawhide cargo net platform between poles
    draw_pole(cv, 17, 13, 14, 21, 1.2, "cedar")
    draw_pole(cv, 45, 16, 43, 26, 1.2, "cedar")

    for x in range(16, 46):
        t = (x - 16) / 30.0
        y_hi = int(14 + t * 3)
        y_lo = int(20 + t * 5)
        for y in range(y_hi, y_lo + 1):
            if (x + y) % 3 == 0 or (x - y) % 3 == 0:
                cv.px(x, y, c("straw", 4 if y < (y_hi + y_lo) // 2 else 2))

    # Loaded cargo bundle on travois: rolled pelts, spotted fur, leather sack & curved tusks (x=18..44, y=5..22)
    # Bottom brown bear/bison hide roll
    cv.ellipse_fill(30, 16, 12, 5.5, c("wood", 1))
    cv.ellipse_fill(30, 15, 11, 4.8, c("cha", 3))
    cv.ellipse_fill(29, 14, 9, 3.5, c("cha", 5))
    # Rolled spiral end of fur bundle facing right
    cv.ellipse_fill(40, 16, 2.8, 3.8, c("cha", 2))
    cv.ellipse_fill(40, 16, 1.6, 2.2, c("cream", 4))

    # Upper spotted hide & ochre leather pouch
    cv.ellipse_fill(26, 10, 7.5, 4.2, c("orange", 3))
    cv.ellipse_fill(25.5, 9.5, 6.2, 3.2, c("orange", 5))
    for sx, sy in [(23, 9), (26, 10), (29, 9), (25, 11)]:
        cv.px(sx, sy, c("kuro", 1))
    cv.ellipse_fill(35, 11, 4.5, 3.5, c("brick", 4))
    cv.ellipse_fill(34.5, 10.5, 3.0, 2.2, c("brick", 5))

    # Twin curved ivory mammoth/boar tusks strapped across top!
    for ty_off in (0, 3):
        for dx in range(16):
            tx = 22 + dx
            ty = int(round(7 + ty_off + 2.5 * math.sin((dx / 15.0) * math.pi) - dx * 0.12))
            cv.px(tx, ty, c("cream", 6 if dx > 6 else 5))
            cv.px(tx, ty + 1, c("cream", 3))

    # Criss-crossing tie-down rawhide ropes securing cargo
    for rx_l in (23, 30, 36):
        for ry_l in range(7, 21):
            if cv.get(rx_l, ry_l) != TRANSPARENT:
                cv.px(rx_l, ry_l, c("straw", 4 if ry_l < 13 else 2))

    # Front-lower pole of V-frame (nose hitch x=4,y=15 -> drag tail x=60,y=28)
    draw_pole(cv, 4, 15, 60, 28, 1.7, "cedar")

    # Lashed hitch nose & leather pull-loop on left + dusty drag-scuff at right tails
    lash_knot(cv, 8, 15, 2)
    lash_knot(cv, 15, 19, 1)
    lash_knot(cv, 44, 25, 1)
    cv.ellipse_fill(4, 15, 2.2, 2.0, c("straw", 4))
    cv.px(4, 15, c("asphalt", 0))

    return cv


# ---------------------------------------------------------------------------
# 15. ph-f18-prop-raptor-wood-cage (3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_raptor_wood_cage() -> Canvas:
    cv = Canvas(3, 3)
    shadow_disc(cv, 25, 42, 19, 5)

    # Dark interior box & rear bars (x=8..40, y=9..42)
    cv.rect(9, 11, 39, 41, c("darkwood", 0))
    for rx_b in range(12, 38, 5):
        cv.vline(rx_b, 12, 36, c("darkwood", 2))

    # Golden straw bedding piled across cage floor & poking through lower bars (y=32..42)
    for y in range(33, 42):
        for x in range(9, 39):
            straw_var = (x * 5 + y * 3) % 5
            if y > 34 or straw_var in (0, 1, 2):
                col = c("straw", 5 if straw_var == 0 else (4 if straw_var in (1, 2) else 2))
                cv.px(x, y, col)
    # Meat-on-bone lure inside cage on straw
    cv.rect(20, 33, 28, 37, c("red", 3))
    cv.hline(21, 27, 33, c("red", 4))
    cv.rect(18, 34, 21, 36, c("cream", 5))
    cv.rect(27, 34, 30, 36, c("cream", 5))

    # 3/4 Top log-grate roof (x=6..42, y=6..19 — ~34% height clearly visible!)
    # Side roof rails receding slightly
    draw_pole(cv, 9, 7, 7, 18, 1.6, "wood")
    draw_pole(cv, 39, 7, 41, 18, 1.6, "wood")
    # 5 Heavy horizontal roof logs with dark gaps between them
    for ly in (7, 10, 13, 16, 19):
        inset = (19 - ly) // 5
        draw_pole(cv, 7 + inset, ly, 41 - inset, ly, 1.3, "cedar" if ly == 19 else "wood")
    # Diagonal top reinforcement cross-brace
    draw_pole(cv, 10, 8, 38, 18, 1.0, "cedar")

    # Heavy vertical corner timber posts & bottom sill log
    draw_pole(cv, 7, 17, 7, 43, 2.0, "wood")
    draw_pole(cv, 41, 17, 41, 43, 2.0, "wood")
    draw_pole(cv, 6, 41, 42, 41, 1.7, "darkwood")

    # Front vertical log bars + central sliding drop-gate frame
    for bx in (12, 16, 21, 26, 31, 36):
        draw_pole(cv, bx, 19, bx, 41, 1.2, "wood" if bx not in (21, 26) else "cedar")

    # Horizontal gate cross-battens (x=15..33, y=24 and y=35)
    draw_pole(cv, 15, 24, 33, 24, 1.1, "cedar")
    draw_pole(cv, 15, 35, 33, 35, 1.1, "cedar")

    #Straw wisps poking out front bottom
    for sx in (11, 14, 19, 24, 29, 34, 38):
        cv.px(sx, 42, c("straw", 4))
        cv.px(sx + 1, 43, c("straw", 3))

    # Heavy carved white bone latch bar locking front drop-gate (x=18..31, y=27..30)
    cv.rect(18, 27, 30, 30, c("cream", 5))
    cv.hline(19, 29, 27, c("cream", 6))
    cv.hline(18, 30, 29, c("cream", 2))
    cv.rect(17, 26, 19, 31, c("cream", 6))  # bone knuckle end
    cv.rect(29, 26, 31, 31, c("cream", 4))
    # Sinew keeper loops holding bone latch
    cv.vline(20, 26, 31, c("straw", 3))
    cv.vline(27, 26, 31, c("straw", 3))

    # Corner vine/rawhide lashings
    lash_knot(cv, 8, 19, 2)
    lash_knot(cv, 40, 19, 2)
    lash_knot(cv, 8, 40, 2)
    lash_knot(cv, 40, 40, 2)

    return cv


# ---------------------------------------------------------------------------
# 16. ph-f18-prop-skull-torch-post (1x3 = 16x48)
# ---------------------------------------------------------------------------

def build_skull_torch_post() -> Canvas:
    cv = Canvas(1, 3)
    shadow_disc(cv, 8, 44, 6, 2.5)

    # Base stones wedging stake upright
    cobble(cv, 5, 43, 3, 2, "stone")
    cobble(cv, 11, 43, 3, 2, "stone")
    cobble(cv, 8, 44, 3, 2, "stone")

    # Tall sharpened wooden stake (x=6..10, y=15..44)
    draw_pole(cv, 8, 14, 8, 43, 2.0, "wood")
    lash_knot(cv, 8, 29, 2)
    # Hanging red/teal fetish cord under skull
    cv.vline(6, 28, 34, c("red", 3))
    cv.vline(10, 28, 33, c("teal", 4))

    # Pitch-soaked resin torch bowl mounted atop stake behind skull crown (y=11..16)
    cv.outline_box(5, 11, 11, 16, c("darkwood", 2), c("darkwood", 0), hi=c("wood", 4))
    cv.hline(6, 10, 11, c("orange", 4))

    # Blazing resin torch flame (y=2..12)
    draw_flames(cv, 8, 11, 5, 9)

    # Bleached horned beast skull mounted on upper stake (y=15..28)
    # Curved horns sweeping left & right (x=1..15)
    for dx in range(3, 8):
        hy = 18 - (dx - 3) // 2
        cv.px(8 - dx, hy, c("cream", 5 if dx < 6 else 3))
        cv.px(8 - dx, hy + 1, c("straw", 2))
        cv.px(8 + dx, hy, c("cream", 4 if dx < 6 else 2))
        cv.px(8 + dx, hy + 1, c("straw", 1))
    cv.px(1, 15, c("cream", 6))
    cv.px(14, 15, c("cream", 4))

    # Cranium & tapered nasal bone
    cv.ellipse_fill(8, 19, 4.2, 3.2, c("cream", 5))
    cv.ellipse_fill(7.5, 18, 2.8, 2.0, c("cream", 6))
    for y in range(21, 27):
        hw = max(1, 3 - (y - 21) // 2)
        for x in range(8 - hw, 8 + hw + 1):
            cv.px(x, y, c("cream", 5 if x <= 8 else 3))
    # Dark eye sockets & nasal cavity
    cv.rect(5, 19, 7, 21, c("kuro", 0))
    cv.rect(9, 19, 11, 21, c("kuro", 0))
    cv.px(8, 24, c("kuro", 1))
    # Teeth notches at bottom of snout
    cv.px(7, 27, c("cream", 6))
    cv.px(9, 27, c("cream", 4))

    return cv


# ---------------------------------------------------------------------------
# 17. ph-f18-prop-tribal-pelt-banner (2x4 = 32x64)
# ---------------------------------------------------------------------------

def build_tribal_pelt_banner() -> Canvas:
    cv = Canvas(2, 4)
    cx = 16
    shadow_disc(cv, cx, 59, 10, 3.5)

    # Stone cairn & antler tripod brace at base (y=50..60)
    draw_pole(cv, 16, 48, 8, 58, 1.2, "cedar")
    draw_pole(cv, 16, 48, 24, 58, 1.2, "cedar")
    for sx, sy in [(11, 57), (21, 57), (16, 59)]:
        cobble(cv, sx, sy, 4, 2, "stone")

    # Central vertical banner pole (x=14..18, y=5..58)
    draw_pole(cv, cx, 5, cx, 58, 1.8, "wood")

    # Hanging tanned pelt banner (x=5..27, y=13..50)
    for y in range(13, 51):
        dy = y - 31.0
        # Organic hide shape: flared top & bottom leg tabs, slightly waisted middle
        flare = 2.5 if (abs(dy) > 12.0) else -1.0 * math.cos((dy / 18.0) * math.pi * 0.5)
        hw = 8.8 + flare
        # Bottom tail/ragged scallops
        if y >= 47:
            in_tab = (abs(dy) <= 19) and (abs(cx - 16) >= 0)
            scallop_ok = (y <= 48) or (abs(x_test := 0) >= 0)
        for x in range(4, 29):
            dx = x - 16.0
            if y >= 48 and not (abs(dx) < 2.2 or 5.5 <= abs(dx) <= 9.5):
                continue
            if abs(dx) <= hw:
                edge_dist = hw - abs(dx)
                if edge_dist < 1.0 or y == 13 or y == 50:
                    col = c("cha", 2 if dx > 0 else 3)
                elif edge_dist < 2.4 or y < 16 or y > 45:
                    col = c("cha", 5 if dx < 0 else 4)
                else:
                    # Pale scraped inner hide canvas
                    shade = 6 if (dx + dy * 0.25 < -2) else (5 if dx < 4 else 4)
                    col = c("cream", shade)
                cv.px(x, y, col)

    # Lacing loops from crossbar to top of pelt
    for lx in (8, 12, 16, 20, 24):
        cv.vline(lx, 11, 15, c("straw", 4))

    # Bold red ochre tribal OPEN HANDPRINT painted in center of hide (y=21..39)
    # Palm pad (cx=16, cy=33, rx=4.2, ry=4.5)
    cv.ellipse_fill(16, 33, 4.2, 4.5, c("red", 3))
    cv.ellipse_fill(15.5, 32.5, 2.8, 3.0, c("red", 4))
    # 5 spread fingers: thumb on left + index, middle, ring, pinky
    fingers = [
        (12, 33, 9, 29),   # thumb
        (13, 29, 12, 22),  # index
        (15, 28, 15, 20),  # middle
        (18, 28, 18, 21),  # ring
        (20, 30, 21, 24),  # pinky
    ]
    for x0, y0, x1, y1 in fingers:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            fx = int(round(x0 + (x1 - x0) * s / steps))
            fy = int(round(y0 + (y1 - y0) * s / steps))
            cv.px(fx, fy, c("red", 3))
            if s < steps:
                cv.px(fx + 1, fy, c("red", 2))
    # Ochre ritual dots circling the handprint
    for dx, dy in [(-6, -9), (0, -13), (6, -9), (-6, 6), (6, 6), (0, 9)]:
        cv.px(16 + dx, 31 + dy, c("red", 3))

    # Curved mammoth-rib bone crossbar (x=2..30, y=9..13)
    for x in range(2, 30):
        curve = int(round(2.0 * (((x - 16.0) / 14.0) ** 2)))
        by = 11 - curve
        cv.px(x, by - 1, c("cream", 6 if x < 20 else 5))
        cv.px(x, by, c("cream", 4))
        cv.px(x, by + 1, c("cream", 2))

    # Hanging feather & bead tassels from crossbar tips
    for tx in (3, 28):
        cv.vline(tx, 10, 19, c("straw", 4))
        cv.rect(tx - 1, 14, tx + 2, 16, c("red", 4))
        cv.vline(tx, 16, 22, c("teal", 4))
        cv.px(tx - 1, 18, c("teal", 5))

    # Pole finial skull/horn ornament & central lashing
    lash_knot(cv, cx, 11, 2)
    cv.ellipse_fill(cx, 5, 2.5, 2.5, c("cream", 6))
    cv.px(cx - 3, 4, c("cream", 5))
    cv.px(cx + 3, 4, c("cream", 4))

    return cv


# ---------------------------------------------------------------------------
# 18. ph-f18-prop-ochre-pigment-stones (2x2 = 32x32)
# ---------------------------------------------------------------------------

def draw_pigment_mortar(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    pig_ramp: str,
    hi_idx: int = 5,
    mid_idx: int = 3,
) -> None:
    """Hollowed round stone mortar bowl heaped with vivid mineral pigment powder."""
    # Thick stone bowl body
    cv.ellipse_fill(cx, cy + 2, rx, ry, c("stone", 0))
    cv.ellipse_fill(cx, cy + 1, rx, ry, c("stone", 2))
    cv.ellipse_fill(cx, cy - 0.5, rx, ry - 0.5, c("stone", 5))
    cv.ellipse_fill(cx, cy - 0.5, rx - 1.5, ry - 1.3, c("stone", 1))
    # Conical mound of ground pigment powder inside bowl
    cv.ellipse_fill(cx, cy - 0.5, rx - 1.8, ry - 1.5, c(pig_ramp, mid_idx))
    cv.ellipse_fill(cx - 0.6, cy - 1.2, max(1.2, rx - 3.0), max(1.0, ry - 2.2), c(pig_ramp, hi_idx))
    cv.px(cx - 1, cy - 2, c(pig_ramp, 6 if pig_ramp == "white" else hi_idx))


def build_ochre_pigment_stones() -> Canvas:
    cv = Canvas(2, 2)
    shadow_disc(cv, 16, 18, 14, 10)

    # Tanned hide / bark work mat underneath pigment bowls
    for y in range(6, 28):
        for x in range(3, 29):
            nx = (x - 16.0) / 13.0
            ny = (y - 17.0) / 11.0
            if nx * nx + ny * ny <= 1.0:
                edge = (nx * nx + ny * ny > 0.80)
                cv.px(x, y, c("wood", 1) if edge else c("cha", 3 if (x + y) % 5 != 0 else 2))

    # 1) Upper-left stone bowl: Red ochre powder
    draw_pigment_mortar(cv, 10, 12, 6, 4, "red", hi_idx=5, mid_idx=3)
    # Small stone pestle sticking out of red bowl
    draw_pole(cv, 11, 11, 14, 7, 1.1, "stone")
    cv.px(11, 11, c("red", 4))

    # 2) Upper-right stone bowl: Yellow clay pigment
    draw_pigment_mortar(cv, 22, 13, 6, 4, "yellow", hi_idx=5, mid_idx=3)

    # 3) Front-center stone bowl: White chalk powder
    draw_pigment_mortar(cv, 15, 21, 6, 4, "white", hi_idx=6, mid_idx=4)

    # Raw red ochre & white chalk mineral lumps on left & right
    cv.ellipse_fill(6, 20, 2.2, 1.6, c("red", 3))
    cv.px(5, 19, c("red", 5))
    cv.ellipse_fill(25, 20, 2.0, 1.5, c("white", 5))
    cv.px(24, 19, c("white", 6))

    # Two chewed-twig / animal-hair cave brushes resting at bottom-right (x=19..28, y=22..27)
    draw_pole(cv, 20, 26, 27, 22, 0.8, "cedar")
    cv.rect(19, 25, 21, 27, c("red", 4))
    draw_pole(cv, 21, 28, 28, 24, 0.8, "cedar")
    cv.rect(20, 27, 22, 29, c("yellow", 5))

    return cv


# ---------------------------------------------------------------------------
# 19. ph-f18-prop-shell-barter-mat (3x2 = 48x32)
# ---------------------------------------------------------------------------

def build_shell_barter_mat() -> Canvas:
    cv = Canvas(3, 2)
    # Ground contact shadow along right & bottom edges of mat
    cv.drop_shadow(5, 26, 45, 28)
    cv.drop_shadow(43, 7, 45, 28)

    # Woven reed/grass barter mat (x=4..43, y=5..26) with herringbone weave
    for y in range(5, 26):
        for x in range(4, 43):
            herring = ((x + (y if (y // 3) % 2 == 0 else -y)) % 4)
            if y in (5, 25) or x in (4, 42):
                col = c("cedar", 3 if y == 5 or x == 4 else 1)
            elif herring == 0:
                col = c("straw", 5 if x + y < 42 else 4)
            elif herring in (1, 2):
                col = c("straw", 4 if x + y < 40 else 3)
            else:
                col = c("straw", 2)
            cv.px(x, y, col)

    # Woven grass fringes along left & right short ends
    for fy in range(6, 25, 2):
        cv.hline(2, 4, fy, c("straw", 4))
        cv.hline(43, 45, fy, c("straw", 3))
        cv.px(44, fy + 1, c("asphalt", 0))
    # Red dyed Binding stripes near mat ends
    cv.vline(7, 6, 25, c("red", 3))
    cv.vline(39, 6, 25, c("red", 3))

    # Left section: Spiral conch & cowrie shells (x=9..18, y=8..22)
    # Large pink-cream spiral conch shell
    cv.ellipse_fill(13, 12, 3.8, 2.5, c("kinari", 2))
    cv.ellipse_fill(13, 11.5, 3.0, 2.0, c("cream", 5))
    cv.px(12, 11, c("cream", 6))
    cv.px(13, 12, c("pink", 3))
    cv.px(15, 12, c("pink", 4))
    # Smaller spiral & cowrie shells arranged below
    for sx, sy in [(10, 17), (14, 18), (11, 21), (16, 21)]:
        cv.ellipse_fill(sx, sy, 2.0, 1.4, c("cream", 5))
        cv.px(sx, sy, c("kinari", 2))
        cv.px(sx - 1, sy - 1, c("cream", 6))

    # Center section: Dark hide swatch displaying curved white boar tusks (x=19..29, y=8..23)
    cv.outline_box(19, 8, 29, 23, c("darkwood", 2), c("darkwood", 1))
    # Pair of curved ivory boar tusks
    for ty0 in (12, 18):
        for dx in range(7):
            tx = 21 + dx
            ty = ty0 - int(1.8 * math.sin((dx / 6.0) * math.pi))
            cv.px(tx, ty, c("cream", 6 if dx > 2 else 4))
            cv.px(tx, ty + 1, c("cream", 3))
        cv.px(21, ty0, c("cha", 4))  # root band

    # Right section: Glowing golden-orange amber nodules & strung bead necklace (x=31..38, y=8..23)
    # Loop of strung amber & turquoise beads
    for deg in range(0, 360, 36):
        rad = math.radians(deg)
        bx = int(round(34.5 + math.cos(rad) * 3.0))
        by = int(round(12.5 + math.sin(rad) * 2.5))
        if deg == 90:
            cv.rect(bx, by, bx + 2, by + 2, c("teal", 4))
        else:
            cv.px(bx, by, c("orange", 4))
            cv.px(bx, by - 1, c("yellow", 5))
    # Raw amber chunks below necklace
    for ax, ay in [(32, 19), (36, 18), (34, 21)]:
        cv.ellipse_fill(ax, ay, 2.0, 1.5, c("orange", 2))
        cv.rect(ax - 1, ay - 1, ax + 1, ay + 1, c("orange", 4))
        cv.px(ax - 1, ay - 1, c("yellow", 5))

    return cv


# ---------------------------------------------------------------------------
# 20. ph-f18-prop-stone-axe-stump (2x2 = 32x32)
# ---------------------------------------------------------------------------

def build_stone_axe_stump() -> Canvas:
    cv = Canvas(2, 2)
    cx = 15
    shadow_disc(cv, cx + 1, 26, 12, 4.5)

    # Cylindrical bark-covered stump with flaring root buttresses (y=13..28)
    for y in range(13, 29):
        t = (y - 13) / 15.0
        root_flare = 3.2 * (t ** 2.2)
        rx_s = 8.8 + root_flare
        for x in range(int(cx - rx_s), int(cx + rx_s + 1)):
            # Root notches along bottom edge
            if y >= 26 and ((x - cx) in (-5, -4, 2, 3)):
                continue
            nx = (x - cx) / max(1.0, rx_s)
            furrow = ((x + (y // 5)) % 3 == 0)
            if abs(x - cx) >= rx_s - 1.0 or y == 28:
                col = c("darkwood", 0)
            elif nx < -0.30:
                col = c("wood", 5 if not furrow else 3)
            elif nx < 0.25:
                col = c("wood", 3 if not furrow else 2)
            else:
                col = c("wood", 2 if not furrow else 1)
            cv.px(x, y, col)

    # 3/4 Cut cross-section top with concentric tree-growth rings (cx=15, cy=13, rx=9, ry=4.5)
    cv.ellipse_fill(cx, 13.5, 9.2, 4.6, c("wood", 1))
    cv.ellipse_fill(cx, 13, 8.2, 3.8, c("cedar", 5))
    for r_ring, idx in [(6.4, 4), (4.8, 6), (3.0, 4), (1.4, 5)]:
        cv.ellipse_fill(cx, 13, r_ring, r_ring * 0.46, c("cedar", idx))
    # Radial wood-split check line
    cv.hline(cx - 7, cx - 2, 13, c("wood", 2))

    # Scattered pale wood chips around stump roots
    for wx, wy in [(5, 25), (8, 28), (22, 28), (26, 26), (25, 23)]:
        cv.rect(wx, wy, wx + 2, wy + 1, c("cedar", 5))
        cv.px(wx + 1, wy + 1, c("cedar", 3))

    # Chipped-stone celt axe embedded deep in stump top & angled hardwood handle
    # Stone axe blade wedged into wood at (x=13..19, y=8..14)
    cv.hline(13, 19, 13, c("wood", 1))  # split kerf shadow
    for y in range(7, 14):
        for x in range(13, 20):
            if x + y >= 21 and x - y <= 11:
                flint_hi = (x <= 15 and y <= 10)
                cv.px(x, y, c("stone", 6 if flint_hi else (4 if x < 18 else 2)))
    cv.vline(13, 9, 13, c("stone", 6))  # sharp chipped cutting edge

    # Angled wooden axe haft rising to upper-right (x=16,y=9 -> x=28,y=3)
    draw_pole(cv, 15, 10, 28, 3, 1.5, "cedar")
    # Split-socket rawhide lashing binding stone head to handle
    lash_knot(cv, 18, 9, 2)

    return cv


# ---------------------------------------------------------------------------
# 21. ph-f18-prop-wild-beehive-log (2x2 = 32x32)
# ---------------------------------------------------------------------------

def build_wild_beehive_log() -> Canvas:
    cv = Canvas(2, 2)
    cx = 15
    shadow_disc(cv, cx + 1, 27, 11, 4)

    # Flat river-stone foundation slab keeping hive off damp ground (y=24..29)
    cv.ellipse_fill(cx, 26, 10.5, 3.5, c("stone", 1))
    cv.ellipse_fill(cx, 25, 10.0, 3.0, c("stone", 4))

    # Upright hollow log hive body (x=8..22, y=8..26)
    for y in range(8, 26):
        for x in range(8, 23):
            nx = (x - 15.0) / 7.5
            bark = ((x * 2 + y // 3) % 4 == 0)
            if x in (8, 22) or y == 25:
                col = c("wood", 0)
            elif y <= 10:
                col = c("wood", 1)  # shadow under stone roof overhang
            elif nx < -0.30:
                col = c("wood", 5 if not bark else 4)
            elif nx < 0.28:
                col = c("wood", 4 if not bark else 2)
            else:
                col = c("wood", 2 if not bark else 1)
            cv.px(x, y, col)

    # Woven straw binding band around lower log
    cv.hline(9, 22, 22, c("straw", 4))
    cv.hline(9, 22, 23, c("straw", 2))

    # Dark arched bee-entrance hollow & oozing golden honeycomb drip (x=12..19, y=13..24)
    cv.ellipse_fill(15, 16, 3.0, 2.8, c("darkwood", 0))
    # Visible golden wax comb cells inside & overflowing rim
    for hx, hy in [(13, 14), (15, 14), (17, 15), (12, 16), (18, 16)]:
        cv.rect(hx, hy, hx + 2, hy + 2, c("yellow", 4))
        cv.px(hx, hy, c("yellow", 5))
    # Thick golden honey drips running down the bark
    drips = [(13, 17, 21), (15, 17, 24), (17, 17, 20)]
    for dx, y0, y1 in drips:
        for y in range(y0, y1):
            cv.px(dx, y, c("yellow", 5 if y == y0 else 4))
            cv.px(dx + 1, y, c("orange", 4 if y < y1 - 1 else 3))
        cv.px(dx, y1, c("orange", 5))

    # Small clay honey-catching dish at front-right base (x=20..27, y=24..29)
    cv.ellipse_fill(23, 27, 3.5, 2.0, c("brick", 2))
    cv.ellipse_fill(23, 26, 3.0, 1.5, c("brick", 5))
    cv.ellipse_fill(23, 26, 2.0, 1.0, c("yellow", 4))
    cv.px(22, 26, c("yellow", 5))

    # Heavy overhanging flat slate/stone cap roof on top (x=5..25, y=3..10)
    cv.ellipse_fill(cx, 8, 10.2, 3.6, c("stone", 1))
    cv.ellipse_fill(cx, 7, 10.0, 3.4, c("stone", 3))
    cv.ellipse_fill(cx - 0.5, 6, 9.0, 2.8, c("stone", 5))
    cv.ellipse_fill(cx - 1.5, 5.5, 6.0, 1.8, c("stone", 6))
    # Smaller anchor stone sitting on top of slate cap
    cobble(cv, 15, 4, 3, 2, "stone")

    # 3 tiny golden honeybees hovering near entrance
    for bx, by in [(5, 14), (25, 13), (24, 18)]:
        cv.px(bx, by, c("yellow", 5))
        cv.px(bx + 1, by, c("darkwood", 1))
        cv.px(bx, by - 1, c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# Manifest Assembly & Verification
# ---------------------------------------------------------------------------

def build_all() -> list[dict]:
    return [
        {
            "id": "ph-f18-prop-boar-spit-bonfire",
            "name": "부족 모닥불 통구이 화덕",
            "type": "prop",
            "w": 4,
            "h": 3,
            "passage": "blocked",
            "tags": ["prehistoric", "camp", "bonfire", "roast", "cooking", "prop"],
            "description": "강돌 화덕 둘레 위 타오르는 모닥불과 Y자 나무 거치대에 꿰어 굽는 멧돼지 통구이",
            "canvas": build_boar_spit_bonfire(),
        },
        {
            "id": "ph-f18-prop-flint-knapping-anvil",
            "name": "석기 타제 모루돌과 흑요석",
            "type": "prop",
            "w": 3,
            "h": 2,
            "passage": "blocked",
            "tags": ["prehistoric", "crafting", "flint", "obsidian", "anvil", "prop"],
            "description": "평평한 모루 바위 작업대와 흑요석 몸돌, 사슴뿔 망치 및 타제 돌화살촉",
            "canvas": build_flint_knapping_anvil(),
        },
        {
            "id": "ph-f18-prop-hide-stretching-frame",
            "name": "맹수 가죽 무두질 건조 틀",
            "type": "prop",
            "w": 3,
            "h": 3,
            "passage": "blocked",
            "tags": ["prehistoric", "crafting", "hide", "tanning", "pelt", "prop"],
            "description": "끈으로 결속한 나무 A자 건조 틀에 팽팽히 펼쳐 말리는 점박이 검치호 가죽",
            "canvas": build_hide_stretching_frame(),
        },
        {
            "id": "ph-f18-prop-meat-smoking-tipi",
            "name": "건육 훈제 삼각 건조대",
            "type": "prop",
            "w": 3,
            "h": 3,
            "passage": "blocked",
            "tags": ["prehistoric", "camp", "meat", "smoking", "drying", "prop"],
            "description": "연기 피어오르는 숯불 구덩이 위 삼각 나무 장대에 매단 붉은 육포 훈제 건조대",
            "canvas": build_meat_smoking_tipi(),
        },
        {
            "id": "ph-f18-prop-earthen-pottery-kiln",
            "name": "원시 빗살무늬토기 가마",
            "type": "prop",
            "w": 3,
            "h": 3,
            "passage": "blocked",
            "tags": ["prehistoric", "crafting", "kiln", "pottery", "clay", "prop"],
            "description": "불길이 일렁이는 벌집 모양 적토 가마와 갓 구워낸 빗살무늬토기들",
            "canvas": build_earthen_pottery_kiln(),
        },
        {
            "id": "ph-f18-prop-stone-saddle-quern",
            "name": "돌확·갈돌 곡물 절구대",
            "type": "prop",
            "w": 2,
            "h": 2,
            "passage": "blocked",
            "tags": ["prehistoric", "camp", "quern", "grain", "grinding", "prop"],
            "description": "오목한 화강암 돌확과 원통 갈돌, 황금빛 야생 곡물 씨앗이 담긴 풀바구니",
            "canvas": build_stone_saddle_quern(),
        },
        {
            "id": "ph-f18-prop-mammoth-war-drum",
            "name": "매머드 가죽 부족 대북",
            "type": "prop",
            "w": 3,
            "h": 3,
            "passage": "blocked",
            "tags": ["prehistoric", "tribal", "drum", "ritual", "mammoth", "prop"],
            "description": "속을 파낸 거목 밑동에 붉은 태양 문양 매머드 가죽을 씌운 부족 대북과 뼈 북채",
            "canvas": build_mammoth_war_drum(),
        },
        {
            "id": "ph-f18-prop-painted-totem-tall",
            "name": "삼단 정령 조각 토템폴",
            "type": "prop",
            "w": 2,
            "h": 5,
            "passage": "blocked",
            "tags": ["prehistoric", "tribal", "totem", "spirit", "shaman", "prop"],
            "description": "날개 펼친 수리·동굴곰·뿔공룡 수호령을 삼단으로 조각하고 채색한 대형 토템 기둥",
            "canvas": build_painted_totem_tall(),
        },
        {
            "id": "ph-f18-prop-bone-chime-arch",
            "name": "뼈풍경 주술 걸이대",
            "type": "prop",
            "w": 3,
            "h": 3,
            "passage": "blocked",
            "tags": ["prehistoric", "tribal", "shaman", "bone", "chime", "prop"],
            "description": "구부린 나뭇가지와 뿔 아치에 표백된 뼈·고둥 조개·청록 깃털을 매단 주술 풍경 걸이대",
            "canvas": build_bone_chime_arch(),
        },
        {
            "id": "ph-f18-prop-spear-atlatl-rack",
            "name": "석창·투창기 무기 거치대",
            "type": "prop",
            "w": 3,
            "h": 2,
            "passage": "blocked",
            "tags": ["prehistoric", "hunting", "spear", "atlatl", "weapons", "prop"],
            "description": "흑요석·부싯돌 창끝 사냥창과 뼈 갈고리 투창기(아틀라틀)를 걸어둔 나무 거치대",
            "canvas": build_spear_atlatl_rack(),
        },
        {
            "id": "ph-f18-prop-wicker-fish-weir",
            "name": "버들가지 통발 어망 바구니",
            "type": "container",
            "w": 3,
            "h": 2,
            "passage": "blocked",
            "tags": ["prehistoric", "fishing", "weir", "basket", "net", "container"],
            "description": "원뿔형 버들가지 엮음 통발 바구니 쌍과 돌추·나무찌가 달린 건조 어망",
            "canvas": build_wicker_fish_weir(),
        },
        {
            "id": "ph-f18-prop-berry-dye-vats",
            "name": "열매 염색 통나무 수조",
            "type": "prop",
            "w": 3,
            "h": 2,
            "passage": "blocked",
            "tags": ["prehistoric", "crafting", "dye", "vat", "trough", "prop"],
            "description": "붉은 산열매 염액과 푸른 대청 염액이 가득 담긴 쌍둥이 통나무 수조",
            "canvas": build_berry_dye_vats(),
        },
        {
            "id": "ph-f18-prop-gourd-water-cluster",
            "name": "조롱박·토기 물항아리 묶음",
            "type": "container",
            "w": 2,
            "h": 2,
            "passage": "blocked",
            "tags": ["prehistoric", "camp", "gourd", "water", "jar", "container"],
            "description": "새끼줄 그물로 감싼 대형 조롱박 물통들과 새끼줄무늬 적토 물항아리 묶음",
            "canvas": build_gourd_water_cluster(),
        },
        {
            "id": "ph-f18-prop-travois-drag-sled",
            "name": "사냥감 운반 통나무 끌개",
            "type": "prop",
            "w": 4,
            "h": 2,
            "passage": "blocked",
            "tags": ["prehistoric", "hunting", "travois", "sled", "pelts", "prop"],
            "description": "V자로 결속한 통나무 장대와 생가죽 그물 위에 모피 묶음과 엄니를 실은 운반 끌개",
            "canvas": build_travois_drag_sled(),
        },
        {
            "id": "ph-f18-prop-raptor-wood-cage",
            "name": "새끼 공룡 포획 나무우리",
            "type": "structure",
            "w": 3,
            "h": 3,
            "passage": "blocked",
            "tags": ["prehistoric", "hunting", "raptor", "cage", "log", "structure"],
            "description": "굵은 통나무를 엮어 만들고 뼈 빗장과 짚단 깔개를 갖춘 포획용 나무우리",
            "canvas": build_raptor_wood_cage(),
        },
        {
            "id": "ph-f18-prop-skull-torch-post",
            "name": "뿔해골 횃불 말뚝",
            "type": "prop",
            "w": 1,
            "h": 3,
            "passage": "blocked",
            "tags": ["prehistoric", "tribal", "skull", "torch", "post", "prop"],
            "description": "뿔 달린 짐승 해골 장식과 타오르는 송진 횃불을 얹은 경계 나무 말뚝",
            "canvas": build_skull_torch_post(),
        },
        {
            "id": "ph-f18-prop-tribal-pelt-banner",
            "name": "부족 손바닥 문양 가죽 깃발",
            "type": "prop",
            "w": 2,
            "h": 4,
            "passage": "blocked",
            "tags": ["prehistoric", "tribal", "banner", "pelt", "handprint", "prop"],
            "description": "뼈 가로대에 매단 무두질 가죽 위에 붉은 황토 손바닥 문양을 찍은 부족 깃발",
            "canvas": build_tribal_pelt_banner(),
        },
        {
            "id": "ph-f18-prop-ochre-pigment-stones",
            "name": "벽화 안료 돌절구 세트",
            "type": "prop",
            "w": 2,
            "h": 2,
            "passage": "blocked",
            "tags": ["prehistoric", "crafting", "ochre", "pigment", "mortar", "prop"],
            "description": "붉은 황토·노란 진흙·하얀 백악 가루가 담긴 돌절구 3종과 동굴벽화 붓 세트",
            "canvas": build_ochre_pigment_stones(),
        },
        {
            "id": "ph-f18-prop-shell-barter-mat",
            "name": "조개·호박 물물교환 자리",
            "type": "prop",
            "w": 3,
            "h": 2,
            "passage": "blocked",
            "tags": ["prehistoric", "tribal", "barter", "shells", "amber", "prop"],
            "description": "엮은 풀자리 위에 나선 고둥 조개·멧돼지 엄니·호박 구슬 목걸이를 진열한 물물교환 매트",
            "canvas": build_shell_barter_mat(),
        },
        {
            "id": "ph-f18-prop-stone-axe-stump",
            "name": "돌도끼 박힌 통나무 모루",
            "type": "prop",
            "w": 2,
            "h": 2,
            "passage": "blocked",
            "tags": ["prehistoric", "crafting", "axe", "stump", "woodworking", "prop"],
            "description": "나이테가 선명한 넓은 통나무 모루 윗면에 생가죽으로 묶은 돌도끼가 깊게 박힌 작업대",
            "canvas": build_stone_axe_stump(),
        },
        {
            "id": "ph-f18-prop-wild-beehive-log",
            "name": "야생 꿀벌 통나무 벌통",
            "type": "prop",
            "w": 2,
            "h": 2,
            "passage": "blocked",
            "tags": ["prehistoric", "camp", "beehive", "honey", "log", "prop"],
            "description": "넓적한 돌판 지붕을 얹고 황금빛 벌집 꿀이 흘러내리는 속 빈 통나무 벌통",
            "canvas": build_wild_beehive_log(),
        },
    ]


if __name__ == "__main__":
    items = build_all()
    verify_and_publish("a16", "prehistoric", items)
