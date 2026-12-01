#!/usr/bin/env python3
"""Floor-180 Phase 1 Worker A11 — Snow-North Outdoor Vehicles, Docks & Tundra Nature (19 pieces).

Authors 19 authentic 16px-grid 3/4 top-down Nordic / Tundra outdoor vehicles, structures,
organic flora, containers, and props strictly locked to `fable-city.json`
(0 palette violations, binary alpha 0/255, 0 #000000).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import TRANSPARENT, Canvas, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Shared Nordic / Tundra Drawing Helpers
# ---------------------------------------------------------------------------

def snow_pad(cv: Canvas, cx: float, cy: float, rx: float, ry: float, shadow_dy: int = 2) -> None:
    """Sculpted 3/4 snowdrift base pad with crisp cool-blue contact shadow."""
    cv.ellipse_fill(cx + 1, cy + shadow_dy, rx, ry, c("coolwhite", 0))
    cv.ellipse_fill(cx, cy + 1, rx, ry, c("coolwhite", 2))
    cv.ellipse_fill(cx, cy, rx - 1, max(1.5, ry - 0.8), c("coolwhite", 4))
    cv.ellipse_fill(cx - rx * 0.14, cy - ry * 0.18, max(2.0, rx * 0.78), max(1.2, ry * 0.72), c("white", 5))
    cv.ellipse_fill(cx - rx * 0.25, cy - ry * 0.28, max(1.5, rx * 0.48), max(1.0, ry * 0.45), c("white", 6))


def snow_cap_strip(cv: Canvas, x0: int, x1: int, y_top: int, thickness: int = 3, icicles: bool = False) -> None:
    """Thick crisp snow cushion resting along an upper edge, with optional icicles."""
    for x in range(x0, x1):
        wave = ((x * 5 + 3) % 3) // 2
        h = thickness + wave
        cv.px(x, y_top, c("white", 6))
        for dy in range(1, h):
            cv.px(x, y_top + dy, c("white", 5) if dy < h - 1 else c("coolwhite", 3))
        cv.px(x, y_top + h, c("coolwhite", 1))
        if icicles and (x - x0) % 5 == 2 and x < x1 - 1:
            ih = 2 + ((x * 7) % 4)
            for iy in range(1, ih + 1):
                col = c("white", 6) if iy == 1 else (c("glass", 6) if iy < ih else c("glass", 4))
                cv.px(x, y_top + h + iy, col)


def line_px(cv: Canvas, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int], w: int = 1) -> None:
    """Bresenham-style integer pixel line with optional thickness."""
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        x = int(round(x0 + (x1 - x0) * i / steps))
        y = int(round(y0 + (y1 - y0) * i / steps))
        if w <= 1:
            cv.px(x, y, col)
        else:
            cv.rect(x, y, x + w, y + w, col)


def draw_flame(cv: Canvas, cx: int, base_y: int, w_half: int = 4, height: int = 9) -> None:
    """Layered pixel-clustered fire tongue (never smooth gradient)."""
    for dy in range(height):
        t = dy / max(1, height - 1)
        y = base_y - dy
        span = max(1, int(round(w_half * (1.0 - t * 0.78))))
        sway = -1 if dy in (height - 3, height - 2) else (1 if dy == height // 2 else 0)
        for dx in range(-span, span + 1):
            dist = abs(dx) / max(1, span)
            if t > 0.78 or dist > 0.75:
                col = c("red", 3 if t > 0.85 else 4)
            elif t > 0.45 or dist > 0.42:
                col = c("orange", 4 if t < 0.65 else 3)
            elif t > 0.18:
                col = c("yellow", 4)
            else:
                col = c("yellow", 5)
            cv.px(cx + dx + sway, y, col)
    # Bright white-gold core + sparks
    cv.rect(cx - 1, base_y - 2, cx + 2, base_y, c("cream", 6))
    cv.px(cx - 2, base_y - height - 1, c("orange", 5))
    cv.px(cx + 2, base_y - height, c("yellow", 5))


# ---------------------------------------------------------------------------
# 1. sn-f18-veh-viking-longship (7x3 = 112x48)
#    북방 용머리 롱쉽 함선
# ---------------------------------------------------------------------------
def build_viking_longship() -> Canvas:
    cv = Canvas(7, 3)  # 112 x 48

    # Dark icy fjord water / frost contact shadow under hull (y=39..45)
    cv.ellipse_fill(57, 42, 46, 4.2, c("navy", 0))
    cv.ellipse_fill(56, 42, 42, 2.8, c("glass", 1))
    for fx in (16, 28, 44, 63, 79, 93):
        cv.hline(fx, fx + 5, 43, c("glass", 5))
        cv.px(fx + 2, 44, c("coolwhite", 4))

    # Hull sheer & keel curves across x=14..99
    def hull_bounds(x: int) -> tuple[int, int, int]:
        u = (x - 56.5) / 43.0  # -1..1
        u2 = u * u
        deck_top = int(round(20 - 4.5 * u2))
        gunwale = int(round(28 - 4.0 * u2))
        keel = int(round(40 - 6.5 * u2))
        return deck_top, gunwale, keel

    # 1. Rear gunwale & visible 3/4 oak deck interior (top plane ~35% of hull height)
    for x in range(15, 99):
        dtop, gw, kl = hull_bounds(x)
        # Far gunwale rail
        cv.px(x, dtop - 1, c("darkwood", 0))
        cv.px(x, dtop, c("wood", 5))
        # Deck planks + rower thwarts every 9px
        for y in range(dtop + 1, gw):
            if (x - 18) % 9 in (0, 1) and 22 <= x <= 90:
                cv.px(x, y, c("cedar", 5 if y == dtop + 1 else 4))
            else:
                plank = c("wood", 3 if (y % 3 == 0) else 4)
                cv.px(x, y, plank)

    # 2. Clinker-built overlapping oak strakes on front hull side
    for x in range(14, 100):
        dtop, gw, kl = hull_bounds(x)
        cv.px(x, gw, c("wood", 6))  # bright sheer strake rim
        for y in range(gw + 1, kl):
            rel = y - gw
            if rel % 3 == 0:
                col = c("darkwood", 1)  # clinker strake shadow lap
            elif rel < (kl - gw) // 2:
                col = c("wood", 4 if (x + rel) % 7 != 0 else 5)
            else:
                col = c("wood", 2 if rel < (kl - gw) - 2 else 1)
            cv.px(x, y, col)
        cv.px(x, kl, c("darkwood", 0))

    # 3. Sweeping carved Dragon Figurehead prow on left (x=3..18, y=5..34)
    prow_pts = [
        (16, 32, 4), (14, 28, 4), (12, 24, 4), (10, 20, 4),
        (9, 16, 4), (9, 12, 4), (11, 9, 4), (8, 8, 5), (5, 10, 4),
    ]
    for px, py, pw in prow_pts:
        cv.rect(px - 1, py - 1, px + pw + 1, py + 4, c("darkwood", 0))
    for px, py, pw in prow_pts:
        cv.rect(px, py, px + pw, py + 3, c("wood", 4))
        cv.px(px, py, c("wood", 6))
        cv.px(px + pw - 1, py + 2, c("darkwood", 2))
    # Fierce dragon head details: golden crest horns, open jaws, red tongue, glowing eye
    cv.rect(4, 7, 13, 13, c("wood", 4))
    cv.hline(5, 13, 6, c("wood", 6))
    cv.line_col = c("yellow", 4)
    line_px(cv, 10, 6, 15, 3, c("yellow", 4))
    line_px(cv, 11, 7, 16, 5, c("yellow", 3))
    # Snout & open jaw facing left
    cv.rect(2, 8, 7, 10, c("wood", 5))
    cv.rect(3, 12, 8, 14, c("wood", 3))
    cv.hline(2, 7, 11, c("red", 4))  # fiery red tongue
    cv.px(3, 10, c("cream", 6))      # fang
    cv.px(5, 10, c("cream", 6))
    cv.px(7, 8, c("yellow", 5))      # fierce golden eye
    # Gold rune band on dragon neck
    cv.hline(9, 13, 15, c("yellow", 4))
    cv.hline(10, 14, 20, c("yellow", 3))

    # 4. Coiled Nordic spiral dragon-tail sternpost on right (x=96..108, y=8..33)
    stern_pts = [
        (97, 31, 4), (99, 27, 4), (101, 23, 4), (103, 19, 3),
        (103, 14, 3), (100, 11, 4), (97, 12, 3), (98, 15, 3),
    ]
    for sx, sy, sw in stern_pts:
        cv.rect(sx - 1, sy - 1, sx + sw + 1, sy + 4, c("darkwood", 0))
    for sx, sy, sw in stern_pts:
        cv.rect(sx, sy, sx + sw, sy + 3, c("wood", 4))
        cv.px(sx, sy, c("wood", 6))
    cv.px(99, 14, c("yellow", 4))  # gilt spiral center boss
    # Steering rudder oar (steerboard) at stern
    line_px(cv, 93, 27, 98, 43, c("darkwood", 0), w=2)
    line_px(cv, 93, 27, 98, 42, c("cedar", 4))

    # 5. Stepped central mast, shrouds & horizontal yardarm with furled red-white striped sail
    mast_x = 55
    cv.rect(mast_x - 2, 3, mast_x + 2, 26, c("darkwood", 0))
    cv.rect(mast_x - 1, 4, mast_x + 1, 25, c("wood", 5))
    cv.vline(mast_x, 4, 25, c("cedar", 5))
    cv.rect(mast_x - 2, 2, mast_x + 2, 4, c("yellow", 4))  # gilt masthead finial
    # Red wind pennant streaming right
    cv.hline(mast_x + 2, mast_x + 11, 3, c("red", 4))
    cv.hline(mast_x + 2, mast_x + 8, 4, c("red", 3))
    # Rigging stays
    line_px(cv, mast_x - 1, 6, 20, 22, c("darkwood", 2))
    line_px(cv, mast_x + 1, 6, 92, 22, c("darkwood", 2))

    # Horizontal yardarm & bundled striped wool sail (x=28..84, y=10..17)
    cv.rect(27, 9, 85, 12, c("darkwood", 1))
    cv.hline(28, 84, 10, c("cedar", 5))
    for sx in range(30, 82):
        sag = 1 if 42 <= sx <= 70 else 0
        stripe_red = ((sx - 30) // 5) % 2 == 0
        ramp_s = "red" if stripe_red else "cream"
        hi_i = 4 if stripe_red else 6
        mid_i = 3 if stripe_red else 5
        sh_i = 1 if stripe_red else 2
        cv.px(sx, 11 + sag, c(ramp_s, hi_i))
        cv.px(sx, 12 + sag, c(ramp_s, mid_i))
        cv.px(sx, 13 + sag, c(ramp_s, mid_i))
        cv.px(sx, 14 + sag, c(ramp_s, sh_i))
        cv.px(sx, 15 + sag, c("darkwood", 0))
        if (sx - 32) % 10 == 0:
            cv.vline(sx, 10, 16 + sag, c("straw", 4))  # rope lashings

    # 6. Round painted Viking shields along gunwale + angled oars dipping below
    shield_specs = [
        (25, "red", "yellow"),
        (35, "blue", "white"),
        (45, "yellow", "kuro"),
        (55, "red", "white"),
        (65, "blue", "yellow"),
        (75, "yellow", "red"),
        (85, "red", "yellow"),
    ]
    for scx, r1, r2 in shield_specs:
        _, gw, _ = hull_bounds(scx)
        # Angled spruce oar extending down-left from oarport below shield
        line_px(cv, scx - 2, gw + 4, scx - 7, 43, c("darkwood", 1))
        line_px(cv, scx - 2, gw + 3, scx - 6, 42, c("cedar", 5))
        # Round shield (radius 4)
        sy = gw + 1
        cv.ellipse_fill(scx, sy, 4.4, 4.4, c("darkwood", 0))
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 11:
                    q = (dx >= 0) ^ (dy >= 0)
                    rn = r1 if q else r2
                    tone = 4 if (dx + dy < 0) else 2
                    if rn == "white":
                        tone = 5 if (dx + dy < 0) else 3
                    cv.px(scx + dx, sy + dy, c(rn, tone))
        # Iron rim highlight + central steel boss
        cv.px(scx - 2, sy - 3, c("steel", 5))
        cv.px(scx - 3, sy - 2, c("steel", 5))
        cv.rect(scx - 1, sy - 1, scx + 1, sy + 1, c("steel", 6))
        cv.px(scx, sy, c("steel", 3))

    return cv


# ---------------------------------------------------------------------------
# 2. sn-f18-veh-expedition-dogsled (4x2 = 64x32)
#    탐험대 화물 개썰매
# ---------------------------------------------------------------------------
def build_expedition_dogsled() -> Canvas:
    cv = Canvas(4, 2)  # 64 x 32

    # Crisp snow runner tracks & contact shadow (y=26..30)
    cv.rect(6, 27, 56, 30, c("coolwhite", 0))
    cv.hline(4, 59, 28, c("asphalt", 1))

    # Rear ash-wood runner (3/4 upper-back offset)
    cv.hline(9, 51, 21, c("wood", 2))
    line_px(cv, 51, 21, 58, 16, c("wood", 3))

    # Rear handlebar arch on left (x=5..13, y=7..26)
    cv.vline(7, 9, 26, c("darkwood", 1))
    cv.vline(8, 9, 26, c("wood", 5))
    cv.vline(12, 11, 24, c("wood", 3))
    cv.hline(7, 13, 8, c("darkwood", 0))
    cv.hline(8, 12, 9, c("red", 3))  # leather-wrapped grip

    # 3/4 slatted wooden cargo platform (x=10..50, y=17..22)
    cv.outline_box(10, 17, 50, 22, fill=c("cedar", 4), border=c("darkwood", 0), hi=c("cedar", 6))
    for sx in range(14, 48, 4):
        cv.vline(sx, 18, 21, c("wood", 2))

    # Bulky lashed expedition cargo bundle: fur pelts + crimson tarp + wooden supply crate
    # Rear brown bear/caribou pelt roll (x=12..26, y=9..18)
    cv.ellipse_fill(19, 13, 7.5, 5.0, c("darkwood", 0))
    cv.ellipse_fill(19, 13, 6.5, 4.0, c("cha", 4))
    cv.ellipse_fill(18, 11, 4.8, 2.5, c("cedar", 5))
    for fx in range(14, 24, 2):
        cv.px(fx, 15, c("cha", 2))

    # Central crimson canvas tarp bundle (x=23..42, y=8..19)
    cv.outline_box(23, 8, 42, 19, fill=c("red", 3), border=c("darkwood", 0))
    cv.rect(24, 9, 41, 13, c("red", 4))  # 3/4 sunlit top plane of tarp
    cv.hline(25, 39, 9, c("red", 5))
    cv.rect(24, 15, 41, 18, c("red", 2))
    # Snow crust resting on top of tarp
    cv.hline(26, 35, 8, c("white", 6))
    cv.hline(28, 33, 9, c("coolwhite", 4))
    # Crisscross taut hemp lashing ropes
    line_px(cv, 24, 9, 40, 18, c("cream", 5))
    line_px(cv, 40, 9, 24, 18, c("cream", 4))
    cv.vline(32, 8, 19, c("cream", 5))

    # Strapped wooden ration crate + coiled rope at front (x=41..49, y=11..19)
    cv.outline_box(41, 11, 49, 19, fill=c("cedar", 3), border=c("wood", 0), hi=c("cedar", 5))
    line_px(cv, 42, 12, 47, 17, c("wood", 2))
    # Ash snowshoe strapped horizontally across bundle top
    cv.ellipse_fill(21, 10, 5.2, 2.0, c("cedar", 6))
    cv.ellipse_fill(21, 10, 3.5, 1.0, c("wood", 3))

    # Front curved ash-wood runner + vertical stanchions + upturned brush bow (x=6..60)
    cv.hline(6, 51, 26, c("steel", 4))   # steel runner shoe
    cv.hline(6, 51, 25, c("wood", 5))    # ash runner top
    cv.hline(6, 51, 27, c("darkwood", 0))
    for vx in (12, 22, 32, 42, 48):
        cv.vline(vx, 21, 26, c("wood", 4))
        cv.vline(vx + 1, 21, 26, c("darkwood", 1))
    # Upturned curved brush bow on right (x=50..60, y=15..26)
    line_px(cv, 50, 26, 59, 17, c("darkwood", 0), w=2)
    line_px(cv, 50, 25, 59, 16, c("wood", 5))
    line_px(cv, 49, 18, 59, 16, c("wood", 4))
    # Harness tow ring & rope stub
    cv.rect(59, 16, 62, 18, c("steel", 5))

    # Tall iron lantern post at front-right corner (x=48..56, y=3..18)
    cv.vline(49, 4, 18, c("steel", 1))
    cv.hline(49, 55, 4, c("steel", 3))
    cv.px(54, 5, c("steel", 2))
    # Glowing storm lantern
    cv.outline_box(52, 6, 57, 13, fill=c("yellow", 5), border=c("kuro", 1))
    cv.rect(53, 7, 56, 11, c("yellow", 5))
    cv.px(54, 9, c("orange", 4))
    cv.hline(51, 58, 6, c("steel", 3))
    cv.hline(52, 57, 12, c("steel", 2))

    return cv


# ---------------------------------------------------------------------------
# 3. sn-f18-veh-carved-reindeer-sleigh (4x2 = 64x32)
#    북방 귀족 조각 썰매
# ---------------------------------------------------------------------------
def build_carved_reindeer_sleigh() -> Canvas:
    cv = Canvas(4, 2)  # 64 x 32

    # Ground contact shadow
    cv.ellipse_fill(32, 28, 26, 2.5, c("coolwhite", 0))
    cv.hline(7, 57, 28, c("asphalt", 0))

    # Gilded & steel scrolled sleigh runners (y=22..28)
    cv.hline(8, 53, 27, c("steel", 5))
    cv.hline(8, 53, 26, c("yellow", 3))
    # Graceful swan-scroll runner curl on front-right (x=52..61, y=15..27)
    line_px(cv, 52, 26, 60, 18, c("yellow", 4), w=2)
    cv.rect(57, 15, 61, 18, c("yellow", 5))
    cv.px(58, 16, c("darkwood", 2))
    # Rear runner curl & wrought-iron struts
    cv.rect(5, 24, 9, 27, c("yellow", 4))
    for sx in (15, 28, 41, 49):
        cv.vline(sx, 22, 27, c("yellow", 3))
        cv.vline(sx + 1, 22, 27, c("darkwood", 1))

    # 3/4 Interior cabin (top opening visible y=8..16): darkwood shell + plush white polar fur robe
    cv.ellipse_fill(28, 13, 18, 5.5, c("darkwood", 1))
    cv.ellipse_fill(27, 13, 16, 4.2, c("red", 1))  # deep velvet lining
    # High scrolled backrest on left (x=7..18, y=4..22)
    for y in range(5, 22):
        lx = 7 + max(0, (12 - y) // 2)
        cv.hline(lx, 17, y, c("red", 2 if y > 12 else 4))
        cv.px(lx, y, c("yellow", 4))
    cv.ellipse_fill(10, 6, 3.2, 2.5, c("yellow", 5))
    cv.px(10, 6, c("red", 3))

    # Fluffy white arctic fox / polar bear fur lap robe draped inside & spilling over rim
    cv.ellipse_fill(24, 12, 10.0, 4.0, c("coolwhite", 3))
    cv.ellipse_fill(23, 11, 8.5, 3.2, c("white", 5))
    cv.ellipse_fill(21, 10, 5.5, 2.2, c("white", 6))

    # Sculpted crimson-lacquer & mahogany sleigh hull with swan-neck front hood
    for x in range(10, 54):
        if x < 20:
            top_y = 8 + (x - 10) // 3
        elif x < 38:
            top_y = 13
        else:
            top_y = 13 - (x - 38) // 2
        bot_y = 22 if 13 <= x <= 50 else 21
        cv.px(x, top_y, c("yellow", 5 if x % 2 == 0 else 4))  # gilded gunwale trim
        for y in range(top_y + 1, bot_y):
            tone = 4 if y <= top_y + 2 else (3 if y < bot_y - 2 else 1)
            cv.px(x, y, c("red", tone))
        cv.px(x, bot_y, c("darkwood", 0))

    # Fluffy white fur drape hanging richly over the near side gunwale (x=19..33, y=12..18)
    for fx in range(19, 33):
        drop = 16 + ((fx * 3) % 3)
        cv.vline(fx, 12, drop, c("white", 5 if fx < 28 else 4))
        cv.px(fx, 12, c("white", 6))
        cv.px(fx, drop, c("coolwhite", 2))

    # Carved golden Nordic scrollwork filigree across crimson side panel
    for gx in (15, 16, 18, 35, 36, 38, 40, 42, 45, 46):
        cv.px(gx, 17, c("yellow", 4))
    cv.hline(15, 48, 19, c("yellow", 3))
    for gx in range(17, 47, 6):
        cv.rect(gx, 16, gx + 2, 18, c("yellow", 5))

    # Ornate carved reindeer/swan scroll figurehead on prow (x=50..58, y=5..15)
    cv.ellipse_fill(53, 9, 4.0, 4.0, c("darkwood", 0))
    cv.ellipse_fill(53, 9, 3.0, 3.0, c("yellow", 4))
    cv.ellipse_fill(52, 8, 1.8, 1.8, c("yellow", 5))
    cv.px(53, 9, c("red", 3))
    # Brass coach lamp on front side
    cv.outline_box(45, 9, 49, 14, fill=c("yellow", 5), border=c("darkwood", 1))
    cv.px(47, 8, c("yellow", 4))

    return cv


# ---------------------------------------------------------------------------
# 4. sn-f18-veh-tracked-snowcat (5x3 = 80x48)
#    설원 궤도 탐사 설상차
# ---------------------------------------------------------------------------
def build_tracked_snowcat() -> Canvas:
    cv = Canvas(5, 3)  # 80 x 48

    # Snow-compacted ground contact shadow (y=41..46)
    cv.rect(8, 42, 74, 46, c("asphalt", 0))
    cv.rect(6, 43, 76, 45, c("coolwhite", 0))

    # Rear cargo module + armored safety-orange body in 3/4 view (facing right)
    # 1. Roof rack & snow-dusted 3/4 top deck (x=10..56, y=7..18)
    cv.outline_box(10, 10, 55, 19, fill=c("orange", 4), border=c("kuro", 1), hi=c("orange", 5))
    # Snow patches settled on cab/cargo roof
    cv.ellipse_fill(21, 13, 8.0, 2.4, c("white", 6))
    cv.ellipse_fill(22, 14, 7.0, 1.8, c("coolwhite", 4))
    cv.ellipse_fill(43, 13, 6.0, 2.0, c("white", 5))
    # Steel roof roll-cage rails, red fuel jerrycan, antenna & twin amber searchlights
    cv.hline(11, 54, 8, c("steel", 4))
    for rx in (12, 26, 38, 52):
        cv.vline(rx, 8, 11, c("steel", 3))
    cv.outline_box(15, 5, 22, 10, fill=c("red", 3), border=c("kuro", 0), hi=c("red", 4))  # jerrycan
    cv.vline(32, 2, 9, c("steel", 5))  # whip radio antenna
    cv.px(32, 2, c("red", 4))
    # Twin roof searchlights on right cab brow
    for ly in (7, 10):
        cv.rect(53, ly, 57, ly + 3, c("kuro", 1))
        cv.px(56, ly + 1, c("yellow", 5))

    # 2. Slanted panoramic frosted windshield + front nose hood (x=53..69, y=11..32)
    for dy in range(11):
        y = 12 + dy
        wx0 = 54 + dy // 2
        wx1 = 63 + dy // 2
        cv.hline(wx0 - 1, wx1 + 1, y, c("kuro", 0))
        for wx in range(wx0, wx1):
            diag = (wx + y) % 7
            gcol = c("glass", 6 if diag == 0 else (5 if diag == 1 else (3 if dy < 6 else 2)))
            cv.px(wx, y, gcol)
    # Sloped orange hood & steel radiator grille (x=58..71, y=22..33)
    cv.outline_box(58, 22, 71, 33, fill=c("orange", 3), border=c("kuro", 0), hi=c("orange", 5))
    cv.rect(66, 24, 70, 31, c("steel", 1))
    for gy in range(25, 31, 2):
        cv.hline(67, 70, gy, c("steel", 4))
    # Bright headlights
    cv.rect(68, 23, 71, 25, c("yellow", 5))
    cv.rect(68, 30, 71, 32, c("yellow", 4))

    # 3. Side fuselage: rear expedition bay (x=9..36) + forward driver cab (x=36..60), y=18..33
    cv.outline_box(9, 18, 60, 33, fill=c("orange", 3), border=c("kuro", 0), hi=c("orange", 4), sh=c("orange", 1))
    # High-vis white/steel hazard stripe along beltline
    cv.hline(10, 59, 27, c("white", 5))
    cv.hline(10, 59, 28, c("steel", 3))
    # Rear bay frosted porthole windows + vertical panel seams + rescue cross badge
    cv.vline(36, 18, 33, c("kuro", 1))
    for wx0 in (14, 25):
        cv.outline_box(wx0, 20, wx0 + 8, 26, fill=c("glass", 2), border=c("kuro", 1))
        line_px(cv, wx0 + 1, 24, wx0 + 5, 21, c("glass", 6))
    # Driver cab side window + door handle
    cv.outline_box(40, 19, 52, 26, fill=c("glass", 2), border=c("kuro", 0))
    line_px(cv, 42, 24, 47, 20, c("glass", 6))
    line_px(cv, 45, 24, 49, 21, c("glass", 5))
    cv.hline(41, 44, 29, c("kuro", 1))
    # Rear steel ladder on left tail
    for ly in range(14, 32, 3):
        cv.hline(7, 10, ly, c("steel", 4))
    cv.vline(7, 13, 32, c("steel", 2))

    # 4. Heavy rubber-and-steel continuous caterpillar tracks (x=10..67, y=31..43)
    cv.ellipse_fill(16, 37, 6.0, 5.5, c("kuro", 0))
    cv.ellipse_fill(61, 37, 6.0, 5.5, c("kuro", 0))
    cv.rect(16, 32, 61, 43, c("kuro", 0))
    cv.rect(16, 33, 61, 42, c("kuro", 2))
    # Track rubber grouser cleats along top & bottom runs
    for tx in range(13, 65, 3):
        cv.px(tx, 32, c("steel", 4))
        cv.px(tx, 42, c("steel", 3))
    # Drive sprocket (left), 4 bogie road wheels, front idler (right) + suspension rail
    cv.hline(16, 61, 36, c("steel", 3))
    for wcx in (16, 26, 35, 44, 53, 61):
        cv.ellipse_fill(wcx, 38, 3.4, 3.4, c("kuro", 1))
        cv.ellipse_fill(wcx, 38, 2.3, 2.3, c("steel", 4))
        cv.px(wcx, 38, c("steel", 6))
    # Snow kicked onto lower track frame
    for sx in (21, 31, 48, 57):
        cv.hline(sx, sx + 3, 41, c("white", 5))

    # 5. Front hydraulic steel snow-dozer blade on far right (x=69..77, y=28..42)
    cv.hline(67, 72, 35, c("steel", 2))
    cv.hline(67, 72, 36, c("orange", 3))
    for by in range(29, 42):
        bx = 71 + (1 if by > 38 else (0 if by > 32 else 1))
        cv.rect(bx, by, bx + 5, by + 1, c("steel", 4 if by < 35 else 3))
        cv.px(bx, by, c("kuro", 1))
        cv.px(bx + 4, by, c("steel", 6 if by < 36 else 5))
    cv.rect(72, 40, 77, 43, c("white", 6))  # pushed snow curl at blade toe

    return cv


# ---------------------------------------------------------------------------
# 5. sn-f18-prop-ice-fishing-hole (3x3 = 48x48)
#    얼음 낚시 구멍과 권양기
# ---------------------------------------------------------------------------
def build_ice_fishing_hole() -> Canvas:
    cv = Canvas(3, 3)  # 48 x 48

    # Sculpted snow & ice bank pad around hole
    snow_pad(cv, 24, 33, 20, 11, shadow_dy=2)

    # Circular cut ice hole (center 24, 33): thick pale-cyan ice wall + dark arctic water
    cv.ellipse_fill(24, 33, 11.5, 6.8, c("coolwhite", 2))
    cv.ellipse_fill(24, 33, 10.2, 5.8, c("glass", 6))      # sunlit ice shelf thickness
    cv.ellipse_fill(24, 34, 9.4, 4.8, c("glass", 4))       # submerged ice wall
    cv.ellipse_fill(24, 35, 8.6, 4.0, c("blue", 1))        # deep cold water
    cv.ellipse_fill(24, 35, 6.8, 3.0, c("navy", 0))        # abyssal center
    # Concentric water ripples + red-and-white float bobber
    cv.ellipse_fill(24, 35, 4.5, 1.8, c("blue", 2))
    cv.ellipse_fill(24, 35, 3.2, 1.1, c("navy", 0))
    cv.px(24, 34, c("red", 4))
    cv.px(24, 35, c("white", 6))

    # Tall spruce tripod windlass frame straddling the ice hole (apex at 24, 5)
    # Back-middle leg (behind hole)
    line_px(cv, 24, 6, 25, 26, c("wood", 2), w=2)
    # Left & right front tripod poles
    line_px(cv, 23, 5, 9, 39, c("darkwood", 0), w=2)
    line_px(cv, 23, 6, 9, 38, c("wood", 5))
    line_px(cv, 25, 5, 39, 39, c("darkwood", 0), w=2)
    line_px(cv, 25, 6, 39, 38, c("wood", 4))
    # Rope lashing + snow tuft at tripod apex
    cv.rect(22, 4, 27, 8, c("straw", 4))
    cv.hline(22, 27, 3, c("white", 6))

    # Horizontal windlass roller & iron crank at y=16
    cv.hline(16, 33, 16, c("darkwood", 1))
    cv.hline(16, 33, 15, c("wood", 5))
    # Coiled rope spool + pulley wheel in center
    cv.rect(22, 14, 27, 18, c("straw", 4))
    cv.vline(24, 8, 15, c("steel", 4))
    # Iron hand crank on right pole
    cv.vline(33, 15, 20, c("steel", 4))
    cv.hline(33, 36, 19, c("wood", 5))
    # Taut fishing line dropping straight into bobber
    for ly in range(18, 34, 2):
        cv.px(24, ly, c("coolwhite", 5))

    # Left: three-legged wooden angler's stool (x=3..12, y=26..36)
    cv.ellipse_fill(7, 35, 4.5, 2.0, c("coolwhite", 0))
    line_px(cv, 5, 29, 4, 35, c("darkwood", 1))
    line_px(cv, 7, 29, 7, 36, c("wood", 3))
    line_px(cv, 9, 29, 10, 35, c("wood", 4))
    cv.ellipse_fill(7, 28, 4.5, 2.2, c("darkwood", 0))
    cv.ellipse_fill(7, 27, 3.8, 1.6, c("cedar", 5))

    # Right: woven willow basket overflowing with frozen silver-blue fish (x=35..45, y=28..40)
    cv.ellipse_fill(40, 39, 5.0, 2.0, c("coolwhite", 0))
    cv.outline_box(35, 31, 45, 39, fill=c("straw", 3), border=c("wood", 1), hi=c("straw", 4))
    for wy in (33, 35, 37):
        for wx in range(36, 44, 2):
            cv.px(wx + (wy % 2), wy, c("straw", 1))
    # Frozen arctic char / cod tails sticking up out of basket
    line_px(cv, 37, 31, 36, 27, c("steel", 5), w=2)
    cv.px(35, 26, c("glass", 5))
    cv.px(37, 26, c("glass", 5))
    line_px(cv, 41, 31, 43, 27, c("glass", 5), w=2)
    cv.px(43, 26, c("white", 6))
    cv.px(44, 27, c("steel", 6))

    return cv


# ---------------------------------------------------------------------------
# 6. sn-f18-prop-whalebone-rib-arch (5x4 = 80x64)
#    고대 고래뼈 제단 아치
# ---------------------------------------------------------------------------
def build_whalebone_rib_arch() -> Canvas:
    cv = Canvas(5, 4)  # 80 x 64

    # Left & right snow-banked stone cairn footings + central ritual snow pad
    snow_pad(cv, 17, 54, 13, 6, shadow_dy=2)
    snow_pad(cv, 63, 54, 13, 6, shadow_dy=2)
    snow_pad(cv, 40, 53, 15, 6, shadow_dy=2)

    # Central low carved rune altar slab (x=29..51, y=45..55)
    cv.outline_box(29, 48, 51, 55, fill=c("stone", 2), border=c("stone", 0), sh=c("stone", 1))
    cv.outline_box(28, 44, 52, 49, fill=c("stone", 4), border=c("stone", 1), hi=c("stone", 6))
    # Glowing cyan rune + snow crust on altar top
    cv.hline(35, 45, 46, c("teal", 4))
    cv.vline(40, 45, 48, c("teal", 5))
    cv.hline(29, 35, 44, c("white", 6))
    cv.hline(46, 51, 44, c("white", 5))

    # Helper to draw a curved colossal bleached whale rib bone
    def draw_rib(x_base: int, y_base: int, x_tip: int, y_tip: int, bend_x: int, bend_y: int, r0: float, r1: float, back: bool = False) -> None:
        steps = 48
        pts = []
        for i in range(steps + 1):
            t = i / steps
            bx = (1 - t) ** 2 * x_base + 2 * (1 - t) * t * bend_x + t ** 2 * x_tip
            by = (1 - t) ** 2 * y_base + 2 * (1 - t) * t * bend_y + t ** 2 * y_tip
            rad = r0 * (1 - t * 0.65) + r1 * (t * 0.65)
            pts.append((bx, by, rad))
        # Dark contour pass
        for bx, by, rad in pts:
            cv.ellipse_fill(bx, by, rad + 1.0, rad + 1.0, c("stone", 0))
        # Bone body + sunlit upper-left ivory ridge
        for idx, (bx, by, rad) in enumerate(pts):
            mid = c("cream", 3 if back else 4)
            hi = c("cream", 5) if back else c("white", 6)
            sh = c("cream", 1 if back else 2)
            cv.ellipse_fill(bx, by + 0.5, rad, rad, sh)
            cv.ellipse_fill(bx, by - 0.3, max(1.0, rad * 0.82), max(1.0, rad * 0.82), mid)
            if not back:
                cv.ellipse_fill(bx - 0.6, by - 0.8, max(0.8, rad * 0.45), max(0.8, rad * 0.45), hi)
            if idx % 7 == 3:  # weathered growth/joint striation
                cv.px(int(bx), int(by + rad * 0.4), c("stone", 2))

    # Secondary rear pair of whale ribs (3/4 depth)
    draw_rib(21, 51, 45, 11, 22, 18, 2.8, 1.3, back=True)
    draw_rib(59, 51, 35, 11, 58, 18, 2.8, 1.3, back=True)

    # Primary foreground colossal whale jawbones crossing at apex (y=6..54)
    draw_rib(14, 53, 47, 7, 13, 12, 3.8, 1.6, back=False)
    draw_rib(66, 53, 33, 7, 67, 12, 3.8, 1.6, back=False)

    # Stacked fieldstone cairns anchoring rib bases
    for cx_b in (15, 65):
        for sx, sy, rx, ry in ((-4, 1, 4, 3), (3, 2, 4, 3), (0, -1, 4.5, 3)):
            cv.ellipse_fill(cx_b + sx, 53 + sy, rx, ry, c("stone", 1))
            cv.ellipse_fill(cx_b + sx - 0.5, 52.5 + sy, rx - 1, ry - 0.8, c("stone", 4))
            cv.hline(int(cx_b + sx - 2), int(cx_b + sx + 2), int(51 + sy), c("white", 5))

    # Apex leather lashings + glowing rune keystone + tattered crimson shaman banners
    cv.rect(36, 9, 44, 15, c("darkwood", 1))
    for ly in (10, 12, 14):
        cv.hline(36, 44, ly, c("wood", 4))
    # Glowing rune talisman hung at apex center (x=40, y=16..24)
    cv.vline(40, 15, 18, c("darkwood", 1))
    cv.outline_box(37, 18, 43, 26, fill=c("stone", 2), border=c("stone", 0))
    cv.vline(40, 19, 25, c("teal", 5))
    cv.px(39, 21, c("teal", 4))
    cv.px(41, 23, c("teal", 4))

    # Left & right crimson cloth rune talismans + hanging bone chimes
    for bx in (26, 53):
        cv.rect(bx - 2, 20, bx + 2, 31, c("red", 3))
        cv.vline(bx - 2, 20, 31, c("red", 4))
        cv.px(bx, 23, c("cream", 5))
        cv.px(bx, 26, c("cream", 5))
        cv.px(bx - 1, 31, c("red", 2))
        cv.px(bx + 1, 32, c("red", 2))
    # Hanging bleached bone wind-chimes across the arch span
    for chx, chy, clen in ((31, 17, 6), (34, 15, 8), (46, 15, 8), (49, 17, 6)):
        cv.vline(chx, chy, chy + 3, c("darkwood", 2))
        cv.vline(chx, chy + 3, chy + 3 + clen, c("cream", 5))
        cv.px(chx, chy + 3, c("white", 6))
        cv.px(chx, chy + 2 + clen, c("cream", 2))

    return cv


# ---------------------------------------------------------------------------
# 7. sn-f18-nat-frozen-waterfall-cliff (4x5 = 64x80)
#    얼어붙은 빙폭 절벽
# ---------------------------------------------------------------------------
def build_frozen_waterfall_cliff() -> Canvas:
    cv = Canvas(4, 5)  # 64 x 80

    # Frozen plunge-pool ice apron at bottom (y=64..77)
    cv.ellipse_fill(32, 71, 28, 7, c("coolwhite", 0))
    cv.ellipse_fill(32, 70, 26, 6, c("glass", 3))
    cv.ellipse_fill(32, 69, 22, 4.8, c("blue", 3))
    cv.ellipse_fill(32, 69, 16, 3.4, c("glass", 5))
    cv.hline(20, 44, 68, c("white", 6))

    # Jagged dark granite cliff crag silhouette (x=4..60, y=5..70)
    for y in range(6, 70):
        t = (y - 6) / 64.0
        lx = 7 - int(3 * math.sin(t * 4.5))
        rx = 57 + int(3 * math.cos(t * 3.8))
        cv.hline(lx - 1, rx + 1, y, c("stone", 0))
        for x in range(lx, rx):
            # Blocky vertical granite strata & crevices
            blk = ((x // 6) * 3 + (y // 9) * 5) % 5
            if x % 8 == 0 or (y % 11 == 0 and x % 3 != 0):
                col = c("stone", 0 if y > 22 else 1)
            elif y < 18:
                col = c("stone", 4 if blk < 2 else 3)
            elif blk == 0:
                col = c("kawara", 2)
            elif blk == 1:
                col = c("stone", 3)
            else:
                col = c("stone", 2 if x < 32 else 1)
            cv.px(x, y, col)

    # 3/4 Top snow-blanketed cliff rim ledges (left & right shoulders + upper stream channel)
    snow_pad(cv, 15, 11, 10, 5, shadow_dy=1)
    snow_pad(cv, 49, 11, 10, 5, shadow_dy=1)
    # Upper frozen river channel feeding the waterfall lip (x=22..42, y=4..16)
    cv.ellipse_fill(32, 10, 11, 5, c("blue", 3))
    cv.ellipse_fill(32, 10, 8.5, 3.8, c("glass", 5))
    cv.hline(25, 39, 8, c("white", 6))
    cv.hline(24, 40, 14, c("white", 6))  # frothing frozen waterfall crest

    # Multi-tiered cascading frozen waterfall & jagged icicle columns (x=18..46, y=14..69)
    # Tier 1 upper curtain (y=14..38)
    icicle_cols_1 = [
        (19, 32, 2), (22, 37, 3), (25, 41, 3), (28, 39, 4),
        (32, 43, 4), (36, 40, 3), (39, 36, 3), (42, 31, 2),
    ]
    for ix, y_end, iw in icicle_cols_1:
        for y in range(14, y_end):
            prog = (y - 14) / max(1, y_end - 14)
            cur_w = iw if prog < 0.7 else max(1, iw - 1)
            for dx in range(cur_w):
                if dx == 0:
                    col = c("white", 6) if y < 24 or y % 4 == 0 else c("glass", 6)
                elif dx == cur_w - 1:
                    col = c("blue", 2 if prog > 0.5 else 3)
                else:
                    col = c("glass", 5 if prog < 0.45 else 4)
                cv.px(ix + dx, y, col)
        cv.px(ix, y_end, c("glass", 6))

    # Mid rock shelf jutting through ice at y=38..43 with snow cushion
    cv.rect(17, 38, 47, 42, c("kawara", 1))
    snow_cap_strip(cv, 18, 46, 37, thickness=3, icicles=False)

    # Tier 2 lower cascading ice pillars plunging into pool (y=40..69)
    icicle_cols_2 = [
        (17, 63, 3), (20, 67, 3), (23, 69, 4), (27, 70, 4),
        (31, 70, 5), (36, 69, 4), (40, 67, 3), (43, 64, 3), (46, 58, 2),
    ]
    for ix, y_end, iw in icicle_cols_2:
        for y in range(40, y_end):
            prog = (y - 40) / max(1, y_end - 40)
            cur_w = iw if prog < 0.78 else max(1, iw - 1)
            for dx in range(cur_w):
                if dx == 0:
                    col = c("white", 6) if y < 48 or (y + ix) % 5 == 0 else c("glass", 6)
                elif dx == cur_w - 1:
                    col = c("blue", 2)
                else:
                    col = c("glass", 5 if prog < 0.5 else 4)
                cv.px(ix + dx, y, col)

    # Side secondary icicles clinging to left/right granite ledges + snow boulders at foot
    snow_cap_strip(cv, 6, 17, 28, thickness=2, icicles=True)
    snow_cap_strip(cv, 47, 58, 26, thickness=2, icicles=True)
    for bx, by in ((12, 68), (51, 68)):
        cv.ellipse_fill(bx, by, 6.0, 4.0, c("stone", 1))
        cv.ellipse_fill(bx, by - 1, 5.0, 3.0, c("stone", 3))
        cv.ellipse_fill(bx - 1, by - 2, 4.2, 2.0, c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 8. sn-f18-nat-snow-spruce-giant (4x5 = 64x80)
#    만년설 전나무 거목
# ---------------------------------------------------------------------------
def build_snow_spruce_giant() -> Canvas:
    cv = Canvas(4, 5)  # 64 x 80

    # Sculpted snowy root mound & deep boreal shadow (y=66..78)
    snow_pad(cv, 32, 72, 22, 6, shadow_dy=2)
    cv.ellipse_fill(32, 70, 14, 4, c("coolwhite", 1))

    # Furrowed dark-redwood trunk & root flare (x=27..37, y=54..72)
    cv.rect(28, 54, 36, 71, c("darkwood", 0))
    cv.rect(29, 55, 35, 71, c("wood", 2))
    cv.vline(30, 55, 71, c("wood", 4))
    cv.vline(31, 58, 70, c("wood", 3))
    # Root flares
    line_px(cv, 29, 67, 25, 71, c("wood", 3), w=2)
    line_px(cv, 35, 67, 39, 71, c("darkwood", 1), w=2)

    # 4 tiered conical evergreen bough skirts (bottom to top so upper tiers overhang cleanly)
    tiers = [
        # (y_top, y_bot, half_w_top, half_w_bot, lobes)
        (45, 65, 14, 28, 7),
        (31, 50, 10, 24, 6),
        (18, 36, 6, 19, 5),
        (4, 22, 1, 13, 4),
    ]
    for t_idx, (yt, yb, hwt, hwb, n_lobes) in enumerate(tiers):
        th = max(1, yb - yt)
        # 1. Dark pine foliage skirt with jagged bough scallops along bottom edge
        for y in range(yt, yb + 3):
            prog = min(1.0, max(0.0, (y - yt) / th))
            hw = int(round(hwt + (hwb - hwt) * prog))
            for x in range(32 - hw, 32 + hw + 1):
                rel_x = (x - (32 - hw)) / max(1, 2 * hw)
                scallop = int(2.6 * abs(math.sin(rel_x * math.pi * n_lobes)))
                if y <= yb - scallop:
                    # Clustered dark spruce needles (`foliage` + `midori`, never smooth ellipse)
                    cl = ((x // 2) * 3 + (y // 2) * 5 + t_idx) % 6
                    if y >= yb - scallop - 1 or abs(x - 32) >= hw - 1:
                        col = c("foliage", 0)
                    elif x < 31 and cl < 2:
                        col = c("midori", 3)
                    elif cl < 3:
                        col = c("foliage", 2)
                    else:
                        col = c("foliage", 1)
                    cv.px(x, y, col)

        # 2. Thick pillowy crisp white snow mantle piled on upper/left 3/4 surface of tier
        snow_yb = yt + int(th * 0.68)
        for y in range(yt, snow_yb + 2):
            prog = min(1.0, max(0.0, (y - yt) / max(1, snow_yb - yt)))
            hw = int(round(max(1, hwt - 1) + (hwb - 2 - max(1, hwt - 1)) * prog))
            for x in range(32 - hw, 32 + hw + 1):
                rel_x = (x - (32 - hw)) / max(1, 2 * hw)
                puff = int(2.5 * abs(math.sin(rel_x * math.pi * n_lobes + 0.3)))
                if y <= snow_yb - puff:
                    # Top-left sunlit snow (`white[6]`), mid snow (`white[5]`), cool right/bottom shadow
                    if y == snow_yb - puff:
                        col = c("coolwhite", 2 if x < 34 else 1)
                    elif x < 32 - hw // 5 and y < yt + (snow_yb - yt) * 0.65:
                        col = c("white", 6)
                    elif x > 32 + hw // 3:
                        col = c("coolwhite", 3 if y < snow_yb - puff - 1 else 2)
                    else:
                        col = c("white", 5 if (x + y) % 5 != 0 else 6)
                    cv.px(x, y, col)

    # Crown snow peak finial
    cv.vline(32, 2, 6, c("white", 6))
    cv.px(31, 4, c("white", 6))
    cv.px(33, 4, c("coolwhite", 4))

    return cv


# ---------------------------------------------------------------------------
# 9. sn-f18-nat-frosted-birch-clump (3x4 = 48x64)
#    서리 맺힌 자작나무 군락
# ---------------------------------------------------------------------------
def build_frosted_birch_clump() -> Canvas:
    cv = Canvas(3, 4)  # 48 x 64

    # Snowy tundra hummock base + pale winter grass tufts (y=52..62)
    snow_pad(cv, 24, 57, 17, 5, shadow_dy=2)
    for gx, gy in ((11, 56), (13, 57), (34, 56), (36, 55)):
        cv.vline(gx, gy - 3, gy + 1, c("straw", 3))
        cv.px(gx - 1, gy - 2, c("straw", 4))

    # Helper for papery white birch trunk with `kuro` lenticel eye marks
    def birch_trunk(pts: list[tuple[int, int, int]]) -> None:
        for px, py, pw in pts:
            cv.hline(px - 1, px + pw + 1, py, c("kuro", 1))
        for idx, (px, py, pw) in enumerate(pts):
            for dx in range(pw):
                if py > 52 and (dx == 0 or idx % 2 == 0):
                    col = c("kuro", 2)  # dark fissured basal bark
                elif dx == 0:
                    col = c("white", 6)
                elif dx == pw - 1:
                    col = c("coolwhite", 2)
                else:
                    col = c("white", 5)
                cv.px(px + dx, py, col)
            # Authentic dark horizontal birch "eye" lenticels
            if idx % 5 == 2 and py < 52:
                cv.hline(px, px + min(pw, 2), py, c("kuro", 1))
            elif idx % 7 == 4 and pw >= 3:
                cv.px(px + pw - 2, py, c("kuro", 0))

    # 3 graceful leaning birch trunks: main left, secondary right, young front sapling
    t1 = [(19 - (56 - y) // 9, y, 4 if y > 32 else 3) for y in range(18, 57)]
    t2 = [(28 + (56 - y) // 8, y, 3 if y > 35 else 2) for y in range(22, 57)]
    t3 = [(23 + (57 - y) // 12, y, 2) for y in range(34, 58)]

    # Back hoarfrost canopy pockets first
    frost_clusters = [
        (16, 15, 9, 7, False),
        (27, 13, 8, 6, False),
        (34, 21, 9, 7, False),
        (12, 24, 8, 6, True),
        (23, 19, 9, 7, True),
        (31, 28, 8, 6, True),
        (18, 31, 7, 5, True),
    ]
    for fcx, fcy, frx, fry, front in frost_clusters:
        if not front:
            cv.ellipse_fill(fcx, fcy + 1, frx, fry, c("coolwhite", 1))
            cv.ellipse_fill(fcx, fcy, frx - 1, fry - 1, c("glass", 5))

    # Draw trunks & forked upper silver branches
    birch_trunk(t2)
    birch_trunk(t1)
    birch_trunk(t3)
    branches = [
        (16, 24, 9, 16), (17, 20, 24, 11), (15, 19, 13, 10),
        (32, 26, 39, 18), (31, 22, 27, 13), (25, 36, 19, 30),
    ]
    for x0, y0, x1, y1 in branches:
        line_px(cv, x0, y0, x1, y1, c("kawara", 2))
        line_px(cv, x0, y0 - 1, x1, y1 - 1, c("white", 5))

    # Lacy foreground frosted twig & ice-crystal clusters (2-3px crisp pockets, airy gaps)
    for fcx, fcy, frx, fry, front in frost_clusters:
        for k in range(14):
            ang = k * 0.48 + fcx * 0.2
            rad = ((k * 7 + fcy) % 10) / 10.0
            px = int(round(fcx + math.cos(ang) * (frx - 1) * rad))
            py = int(round(fcy + math.sin(ang) * (fry - 1) * rad))
            if py < fcy - 1 and px <= fcx + 1:
                col = c("white", 6)
            elif (px + py) % 3 == 0:
                col = c("glass", 6)
            elif py > fcy + 1:
                col = c("coolwhite", 3)
            else:
                col = c("coolwhite", 5)
            cv.rect(px, py, px + 2, py + 2, col)
            if k % 4 == 0:
                cv.px(px + 1, py + 2, c("kawara", 3))  # fine dark twig tip

    return cv


# ---------------------------------------------------------------------------
# 10. sn-f18-nat-glacier-crystal-spire (3x4 = 48x64)
#     푸른 빙하 얼음 기둥
# ---------------------------------------------------------------------------
def build_glacier_crystal_spire() -> Canvas:
    cv = Canvas(3, 4)  # 48 x 64

    # Sculpted snowdrift base
    snow_pad(cv, 24, 55, 18, 6, shadow_dy=2)

    def draw_crystal_prism(cx: int, y_tip: int, y_base: int, half_w: int, lean: int = 0) -> None:
        """Faceted 3-plane hexagonal ice crystal spire with crisp ridge highlights."""
        h = max(1, y_base - y_tip)
        crown_h = max(5, h // 4)
        for y in range(y_tip, y_base):
            shift = int(round(lean * (1.0 - (y - y_tip) / h)))
            mx = cx + shift
            if y < y_tip + crown_h:
                hw = max(1, int(round(half_w * (y - y_tip + 1) / crown_h)))
            else:
                hw = half_w + ((y - y_tip) // 18)
            lx, rx = mx - hw, mx + hw
            cv.px(lx - 1, y, c("blue", 0))
            cv.px(rx + 1, y, c("blue", 0))
            mid_ridge = mx - max(1, hw // 4)
            for x in range(lx, rx + 1):
                if y < y_tip + crown_h and x <= mid_ridge:
                    col = c("white", 6)  # bright top-left bevel facet
                elif y < y_tip + crown_h:
                    col = c("glass", 6 if x < mx + 2 else 4)
                elif x == mid_ridge:
                    col = c("white", 6 if y < y_tip + h * 0.65 else 5)  # sharp central ridge
                elif x < mid_ridge:
                    # Sunlit left crystal face with diagonal refraction bands
                    band = (x + y // 2) % 9
                    col = c("glass", 6 if band < 3 else 5)
                else:
                    # Shaded deep glacial blue right face
                    band = (x - y // 2) % 8
                    if x >= rx - 1:
                        col = c("blue", 2)
                    elif band == 0:
                        col = c("glass", 5)
                    else:
                        col = c("blue", 4 if y < y_tip + h * 0.5 else 3)
                cv.px(x, y, col)

    # Rear flanking spires + towering central glacier monolith + foreground shards
    draw_crystal_prism(15, 22, 54, 5, lean=-3)
    draw_crystal_prism(34, 19, 54, 5, lean=3)
    draw_crystal_prism(24, 4, 56, 7, lean=0)
    draw_crystal_prism(11, 39, 55, 3, lean=-2)
    draw_crystal_prism(37, 37, 55, 4, lean=2)
    draw_crystal_prism(28, 35, 57, 4, lean=1)

    # Drifted snow collar banking up around spire bases (y=49..58)
    for sx, sy, rx, ry in ((16, 54, 7, 3), (24, 56, 9, 3.2), (33, 55, 7, 3)):
        cv.ellipse_fill(sx, sy, rx, ry, c("coolwhite", 3))
        cv.ellipse_fill(sx - 1, sy - 1, rx - 1.5, ry - 0.8, c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 11. sn-f18-nat-snowdrift-boulder (3x2 = 48x32)
#     눈 쌓인 화강암 바위
# ---------------------------------------------------------------------------
def build_snowdrift_boulder() -> Canvas:
    cv = Canvas(3, 2)  # 48 x 32

    # Sweeping sculpted snowdrift apron & cool ground shadow
    snow_pad(cv, 24, 24, 20, 6, shadow_dy=2)

    # Angular granite erratic boulder (x=8..39, y=6..25)
    for y in range(7, 26):
        lx = 9 + max(0, (14 - y)) + (1 if y > 22 else 0)
        rx = 39 - max(0, (13 - y) * 3 // 2) - (2 if y > 23 else 0)
        cv.hline(lx - 1, rx + 1, y, c("stone", 0))
        for x in range(lx, rx):
            # Planar rock facets: top plane, sunlit left facet, dark right cleft
            if y < 14:
                col = c("stone", 5 if x < 26 else 4)
            elif x < 22:
                col = c("stone", 4 if (x + y) % 6 != 0 else 3)
            elif x < 30:
                col = c("stone", 3 if y < 20 else 2)
            else:
                col = c("stone", 1 if y > 18 else 2)
            # Diagonal granite fracture crack
            if x - y == 8 or (x + y == 44 and y > 15):
                col = c("stone", 0)
            cv.px(x, y, col)

    # Hardy subarctic dark moss/lichen patches on granite face
    for mx, my in ((16, 18), (17, 19), (18, 18), (27, 20), (28, 21)):
        cv.px(mx, my, c("moss", 2))
    cv.px(17, 18, c("moss", 3))

    # Thick wind-sculpted snow cushion blanketing upper-left crown & wrapping left flank
    cv.ellipse_fill(20, 10, 10.5, 4.5, c("coolwhite", 2))
    cv.ellipse_fill(19, 9, 9.5, 3.8, c("white", 5))
    cv.ellipse_fill(17, 8, 6.5, 2.5, c("white", 6))
    # Drifted snow tongue sweeping up from left ground onto boulder base
    cv.ellipse_fill(12, 21, 8.0, 4.0, c("coolwhite", 3))
    cv.ellipse_fill(11, 20, 6.5, 3.0, c("white", 6))
    cv.ellipse_fill(35, 24, 6.5, 2.5, c("white", 5))

    return cv


# ---------------------------------------------------------------------------
# 12. sn-f18-prop-firewood-snow-shed (3x2 = 48x32)
#     처마 밑 장작 더미 가림막
# ---------------------------------------------------------------------------
def build_firewood_snow_shed() -> Canvas:
    cv = Canvas(3, 2)  # 48 x 32

    # Ground shadow + trampled snow pad
    cv.rect(5, 27, 44, 30, c("asphalt", 0))
    snow_pad(cv, 24, 27, 19, 3.5, shadow_dy=1)

    # Dark interior shed recess (x=7..37, y=12..27)
    cv.rect(7, 12, 37, 27, c("darkwood", 0))
    # Wooden slatted floor pallet
    cv.rect(7, 25, 37, 28, c("wood", 3))
    cv.hline(7, 37, 25, c("cedar", 4))

    # Neatly stacked split pine & white-birch firewood log ends (3 rows)
    for row_i, ry in enumerate((22, 18, 14)):
        x_start = 9 + (1 if row_i % 2 == 1 else 0)
        for lx in range(x_start, 35, 4):
            is_birch = ((lx + row_i * 3) % 3 == 0)
            # Log end face (3x3 with bark rim & heartwood ring)
            bark = c("white", 5) if is_birch else c("darkwood", 1)
            cut_hi = c("cedar", 6) if is_birch else c("cedar", 5)
            cut_mid = c("cedar", 4) if is_birch else c("wood", 4)
            cv.rect(lx, ry, lx + 3, ry + 3, cut_mid)
            cv.hline(lx, lx + 3, ry, bark)
            cv.px(lx + 1, ry + 1, cut_hi)
            cv.px(lx + 2, ry + 2, c("wood", 2))

    # Timber corner posts (left x=6..8, right x=36..38)
    for px in (6, 36):
        cv.rect(px, 11, px + 3, 28, c("darkwood", 1))
        cv.vline(px + 1, 11, 28, c("wood", 4))

    # 3/4 Sloped lean-to plank roof blanketed in thick snow + front eave icicles (x=4..40, y=3..13)
    cv.outline_box(4, 4, 40, 13, fill=c("wood", 3), border=c("darkwood", 0))
    # Heavy snow cushion covering entire top roof plane (y=3..10)
    cv.rect(5, 4, 39, 10, c("white", 5))
    cv.rect(5, 4, 34, 8, c("white", 6))
    cv.hline(5, 39, 10, c("coolwhite", 3))
    cv.hline(5, 39, 11, c("wood", 4))  # exposed timber eave fascia
    # Sparkling icicles dripping along front eave
    for ix in (8, 14, 21, 27, 33):
        ih = 2 + (ix % 3)
        for dy in range(ih):
            cv.px(ix, 12 + dy, c("white", 6) if dy == 0 else c("glass", 5))

    # Side chopping stump + iron splitting axe on right (x=39..45, y=16..28)
    cv.outline_box(39, 21, 45, 28, fill=c("wood", 3), border=c("darkwood", 0))
    cv.rect(40, 20, 44, 22, c("cedar", 5))  # top wood rings
    # Axe embedded in stump at an angle
    line_px(cv, 41, 20, 45, 13, c("cedar", 5))
    cv.rect(39, 18, 43, 21, c("steel", 4))
    cv.vline(39, 18, 21, c("steel", 6))

    return cv


# ---------------------------------------------------------------------------
# 13. sn-f18-prop-smoked-salmon-rack (3x3 = 48x48)
#     연어 훈제 건조 걸이대
# ---------------------------------------------------------------------------
def build_smoked_salmon_rack() -> Canvas:
    cv = Canvas(3, 3)  # 48 x 48

    # Trampled snow pad + circular stone smoking firepit underneath (y=34..45)
    snow_pad(cv, 24, 40, 20, 6, shadow_dy=1)
    cv.ellipse_fill(24, 40, 11.0, 4.2, c("stone", 1))
    cv.ellipse_fill(24, 40, 9.0, 3.0, c("asphalt", 1))  # dark soot & alder wood chips
    # Smoldering embers + cobblestone ring
    for ex, ey, ecol in ((21, 40, "orange"), (24, 39, "yellow"), (26, 40, "red"), (23, 41, "orange")):
        cv.rect(ex, ey, ex + 2, ey + 2, c(ecol, 4))
    for ang_i in range(10):
        ang = ang_i * math.pi * 2 / 10
        sx = int(round(24 + math.cos(ang) * 10.2))
        sy = int(round(40 + math.sin(ang) * 3.8))
        cv.rect(sx - 1, sy - 1, sx + 2, sy + 1, c("stone", 4 if sy < 40 else 2))

    # Rear A-frame spruce poles (3/4 depth offset)
    line_px(cv, 11, 8, 6, 38, c("wood", 2), w=2)
    line_px(cv, 11, 8, 15, 37, c("wood", 2))
    line_px(cv, 37, 8, 33, 37, c("wood", 2))
    line_px(cv, 37, 8, 42, 38, c("wood", 2), w=2)

    # Upper & lower horizontal drying crossbars
    for ry in (11, 24):
        cv.hline(8, 41, ry, c("darkwood", 1))
        cv.hline(8, 41, ry - 1, c("cedar", 5))

    # Hanging rows of rich red-orange cured Nordic salmon fillets (2 tiers x 5 fillets)
    for tier_y in (12, 25):
        for fx in (13, 18, 23, 28, 33):
            # Skewer hook
            cv.px(fx + 1, tier_y - 2, c("straw", 4))
            # Split salmon fillet (3x9 px) with fat striations & silver tail skin
            cv.rect(fx, tier_y, fx + 4, tier_y + 8, c("darkwood", 0))
            for dy in range(7):
                y = tier_y + dy
                if dy == 6:
                    cv.hline(fx + 1, fx + 3, y, c("kawara", 4))  # tail fin
                else:
                    flesh = c("orange", 4) if dy % 2 == 0 else c("red", 3)
                    cv.px(fx + 1, y, c("red", 4) if dy < 3 else flesh)
                    cv.px(fx + 2, y, c("cream", 5) if dy in (1, 3) else c("red", 2))

    # Foreground A-frame spruce poles lashed at top + snow caps on pole tips
    line_px(cv, 10, 6, 4, 42, c("darkwood", 0), w=2)
    line_px(cv, 10, 6, 4, 41, c("wood", 5))
    line_px(cv, 38, 6, 44, 42, c("darkwood", 0), w=2)
    line_px(cv, 38, 6, 44, 41, c("wood", 4))
    for ax in (10, 38):
        cv.rect(ax - 1, 8, ax + 3, 11, c("straw", 4))
        cv.hline(ax - 1, ax + 2, 5, c("white", 6))

    # Wisps of fragrant pale blue-white alder smoke rising from pit
    for wx, wy in ((20, 36), (21, 34), (25, 35), (26, 33), (23, 21), (24, 19)):
        cv.rect(wx, wy, wx + 2, wy + 2, c("coolwhite", 4))

    return cv


# ---------------------------------------------------------------------------
# 14. sn-f18-prop-outdoor-frost-anvil (3x2 = 48x32)
#     야외 룬 모루와 화덕
# ---------------------------------------------------------------------------
def build_outdoor_frost_anvil() -> Canvas:
    cv = Canvas(3, 2)  # 48 x 32

    # Snow-rimmed flagstone work pad
    snow_pad(cv, 24, 25, 20, 5.5, shadow_dy=2)
    cv.ellipse_fill(24, 25, 15, 3.8, c("flagstone", 2))

    # --- Left/Center: Oak Tree Stump + Heavy Horned Frost-Rune Steel Anvil (x=6..28) ---
    # Wide oak stump with iron band
    cv.outline_box(11, 18, 24, 28, fill=c("wood", 3), border=c("darkwood", 0))
    cv.vline(13, 19, 27, c("wood", 5))
    cv.vline(17, 19, 27, c("wood", 4))
    cv.hline(11, 24, 23, c("steel", 2))  # iron hoop around stump
    cv.ellipse_fill(17, 18, 6.2, 2.0, c("cedar", 5))  # top wood rings

    # Anvil base foot, waist (glowing frost rune!), flat working face & pointed left horn
    cv.rect(12, 16, 23, 19, c("steel", 1))
    cv.hline(13, 22, 16, c("steel", 4))
    cv.rect(14, 12, 21, 16, c("steel", 2))
    # Glowing Nordic frost rune etched into anvil waist
    cv.vline(17, 12, 16, c("teal", 5))
    cv.px(16, 13, c("teal", 4))
    cv.px(18, 14, c("teal", 4))
    # Heavy 3/4 flat top face + tapered horn on left + heel on right
    cv.outline_box(11, 8, 25, 13, fill=c("steel", 4), border=c("kuro", 0), hi=c("steel", 6))
    cv.rect(12, 9, 24, 11, c("steel", 5))  # bright 3/4 top working plane
    # Left conical horn
    for hx in range(5, 12):
        hy_span = (hx - 4) // 2
        cv.vline(hx, 10 - hy_span // 2, 11 + (hy_span + 1) // 2, c("steel", 4))
        cv.px(hx, 10 - hy_span // 2, c("steel", 6))
        cv.px(hx, 11 + (hy_span + 1) // 2, c("kuro", 0))
    # Blacksmith hammer resting on anvil heel + tongs leaning against stump
    line_px(cv, 21, 8, 26, 4, c("cedar", 5))
    cv.rect(19, 6, 23, 9, c("steel", 3))
    cv.px(20, 6, c("steel", 6))
    line_px(cv, 9, 27, 12, 19, c("steel", 3))

    # --- Right: Squat Stone & Iron Coal Brazier with Blazing Coals (x=29..43, y=10..27) ---
    cv.outline_box(30, 17, 43, 27, fill=c("stone", 2), border=c("stone", 0), hi=c("stone", 4))
    cv.vline(34, 18, 26, c("stone", 1))
    cv.vline(39, 18, 26, c("stone", 1))
    # Wrought-iron fire bowl rim
    cv.outline_box(29, 14, 44, 18, fill=c("steel", 2), border=c("kuro", 0), hi=c("steel", 4))
    # Heaped glowing orange-gold coals & tongue of flame
    cv.ellipse_fill(36.5, 14, 5.5, 2.2, c("red", 3))
    cv.ellipse_fill(36.5, 13.5, 4.2, 1.6, c("orange", 4))
    draw_flame(cv, 36, 13, w_half=3, height=6)

    return cv


# ---------------------------------------------------------------------------
# 15. sn-f18-prop-rune-beacon-brazier (2x4 = 32x64)
#     설원 길잡이 룬 화톳불 탑
# ---------------------------------------------------------------------------
def build_rune_beacon_brazier() -> Canvas:
    cv = Canvas(2, 4)  # 32 x 64

    # Snow-drifted stepped granite plinth (y=50..61)
    snow_pad(cv, 16, 57, 13, 5, shadow_dy=2)
    cv.outline_box(6, 51, 26, 58, fill=c("stone", 2), border=c("stone", 0), hi=c("stone", 4))
    snow_cap_strip(cv, 7, 25, 49, thickness=2, icicles=False)

    # Tapered square-cut Nordic granite obelisk shaft (x=9..23, y=22..51)
    cv.outline_box(9, 22, 23, 51, fill=c("stone", 3), border=c("stone", 0))
    # Left sunlit chamfer vs right shaded chamfer
    cv.rect(10, 23, 13, 50, c("stone", 4))
    cv.rect(20, 23, 22, 50, c("stone", 1))
    for sy in (30, 39, 46):
        cv.hline(10, 22, sy, c("stone", 2))

    # Glowing arcane cyan-teal runic inscription down center face (y=26..47)
    cv.rect(14, 25, 18, 48, c("teal", 1))  # subtle rune aura recess
    cv.vline(16, 26, 47, c("teal", 5))
    for ry, dx in ((27, -2), (28, -1), (30, 2), (31, 1), (34, -2), (35, -1),
                   (36, 1), (37, 2), (40, -1), (41, -2), (43, 1), (44, 2)):
        cv.px(16 + dx, ry, c("teal", 4))
    cv.px(16, 28, c("glass", 6))
    cv.px(16, 36, c("glass", 6))
    cv.px(16, 43, c("glass", 6))

    # Molded stone capital + wrought-iron ribbed fire basket (x=5..27, y=13..23)
    cv.outline_box(7, 20, 25, 24, fill=c("stone", 4), border=c("stone", 0), hi=c("stone", 5))
    # Flared iron cage ribs
    for bx in (6, 10, 14, 18, 22, 25):
        top_x = bx - 1 if bx < 16 else (bx + 1 if bx > 16 else bx)
        line_px(cv, bx, 20, top_x, 13, c("kuro", 0))
        line_px(cv, bx, 19, top_x, 14, c("steel", 3 if bx < 17 else 2))
    cv.hline(5, 27, 13, c("steel", 4))
    cv.hline(6, 26, 17, c("steel", 2))
    # Glowing coal bed inside iron cage + roaring beacon fire
    cv.rect(8, 15, 24, 19, c("orange", 3))
    cv.rect(10, 16, 22, 18, c("yellow", 4))
    draw_flame(cv, 16, 15, w_half=6, height=12)

    return cv


# ---------------------------------------------------------------------------
# 16. sn-f18-prop-supply-barrel-sled (3x2 = 48x32)
#     보급 통 묶음 썰매
# ---------------------------------------------------------------------------
def build_supply_barrel_sled() -> Canvas:
    cv = Canvas(3, 2)  # 48 x 32

    # Snow runner tracks & contact shadow
    cv.rect(5, 27, 43, 30, c("coolwhite", 0))
    cv.hline(6, 42, 28, c("asphalt", 0))

    # Heavy wooden cargo skid runners + cross-planks (x=5..44, y=20..28)
    cv.outline_box(6, 20, 40, 25, fill=c("wood", 4), border=c("darkwood", 0), hi=c("cedar", 5))
    cv.hline(5, 41, 26, c("wood", 4))
    cv.hline(5, 41, 27, c("steel", 4))  # iron-shod runner bottom
    # Upturned front runner tips on right
    line_px(cv, 40, 27, 45, 22, c("steel", 5), w=2)
    line_px(cv, 39, 25, 44, 21, c("wood", 5))
    for sx in (11, 23, 35):
        cv.vline(sx, 24, 27, c("darkwood", 1))

    # Back-right pine supply crate (x=25..39, y=6..21)
    cv.outline_box(25, 6, 39, 21, fill=c("cedar", 4), border=c("darkwood", 0))
    cv.rect(26, 7, 38, 11, c("cedar", 5))  # 3/4 crate lid
    cv.hline(26, 38, 11, c("wood", 2))
    line_px(cv, 26, 12, 37, 19, c("cedar", 5))
    # Fresh snow dusted on crate corner
    cv.ellipse_fill(33, 8, 4.5, 1.8, c("white", 6))

    # Left upright iron-hooped oak barrel (x=8..21, y=7..22)
    cv.ellipse_fill(14.5, 20, 6.2, 2.2, c("darkwood", 0))
    cv.rect(8, 9, 21, 21, c("darkwood", 0))
    for bx in range(9, 20):
        col = c("wood", 5 if bx < 13 else (4 if bx < 17 else 2))
        if bx in (12, 16):
            col = c("darkwood", 2)  # stave seams
        cv.vline(bx, 10, 20, col)
    # Iron barrel hoops
    for hy in (11, 18):
        cv.hline(8, 21, hy, c("steel", 4))
        cv.hline(9, 14, hy, c("steel", 6))
    # 3/4 Circular top barrel head + snow patch
    cv.ellipse_fill(14.5, 9, 6.2, 2.5, c("darkwood", 0))
    cv.ellipse_fill(14.5, 9, 5.2, 1.8, c("cedar", 5))
    cv.ellipse_fill(12.5, 8.5, 3.0, 1.2, c("white", 6))

    # Foreground small crate + horizontal ale keg nestled in front (x=18..36, y=13..23)
    cv.outline_box(18, 14, 28, 23, fill=c("cedar", 3), border=c("darkwood", 0), hi=c("cedar", 5))
    line_px(cv, 19, 15, 26, 21, c("wood", 2))
    # Small horizontal keg on right front
    cv.outline_box(28, 15, 38, 23, fill=c("wood", 4), border=c("darkwood", 0), hi=c("wood", 5))
    cv.vline(30, 15, 23, c("steel", 4))
    cv.vline(35, 15, 23, c("steel", 4))

    # Taut hemp lashing ropes tying whole load to skids
    line_px(cv, 10, 24, 20, 9, c("straw", 4))
    line_px(cv, 20, 9, 36, 24, c("straw", 4))
    cv.vline(28, 7, 24, c("straw", 5))

    return cv


# ---------------------------------------------------------------------------
# 17. sn-f18-prop-nordic-waypost (2x3 = 32x48)
#     눈 덮인 갈림길 이정표
# ---------------------------------------------------------------------------
def build_nordic_waypost() -> Canvas:
    cv = Canvas(2, 3)  # 32 x 48

    # Snow-banked stone cairn base (y=36..46)
    snow_pad(cv, 16, 42, 11, 4.5, shadow_dy=2)
    for sx, sy, rx, ry in ((12, 41, 4, 2.5), (19, 41, 4, 2.5), (16, 39, 4.5, 2.8)):
        cv.ellipse_fill(sx, sy, rx, ry, c("stone", 1))
        cv.ellipse_fill(sx - 0.5, sy - 0.5, rx - 1, ry - 0.8, c("stone", 4))
    cv.hline(12, 19, 37, c("white", 6))

    # Central carved oak post (x=14..18, y=7..40)
    cv.rect(14, 7, 18, 40, c("darkwood", 0))
    cv.vline(15, 8, 39, c("wood", 5))
    cv.vline(16, 8, 39, c("wood", 3))

    # Carved dragon-head finial crowning post top (x=12..21, y=3..9)
    cv.outline_box(12, 4, 21, 9, fill=c("wood", 4), border=c("darkwood", 0), hi=c("wood", 6))
    cv.rect(19, 5, 22, 8, c("wood", 5))  # snout
    cv.px(18, 6, c("yellow", 5))         # gilt eye
    cv.hline(13, 19, 3, c("white", 6))   # snow cap on dragon head

    # Upper directional arrow board pointing LEFT (x=2..17, y=11..17)
    for y in range(11, 18):
        tip_dx = abs(y - 14)
        cv.hline(2 + tip_dx, 18, y, c("darkwood", 0))
        if 12 <= y <= 16:
            cv.hline(3 + tip_dx, 17, y, c("cedar", 5 if y == 12 else 4))
    # Carved dark rune marks + snow strip on top edge
    for rx in (7, 9, 12, 14):
        cv.vline(rx, 13, 16, c("darkwood", 1))
    snow_cap_strip(cv, 5, 17, 10, thickness=2, icicles=False)

    # Lower directional arrow board pointing RIGHT (x=14..30, y=18..24)
    for y in range(18, 25):
        tip_dx = abs(y - 21)
        cv.hline(14, 30 - tip_dx, y, c("darkwood", 0))
        if 19 <= y <= 23:
            cv.hline(15, 29 - tip_dx, y, c("cedar", 4 if y > 19 else 5))
    for rx in (17, 20, 22, 25):
        cv.vline(rx, 20, 23, c("darkwood", 1))
    snow_cap_strip(cv, 15, 27, 17, thickness=2, icicles=False)

    # Wrought-iron bracket + hanging glowing storm lantern on left (x=5..14, y=24..35)
    cv.hline(8, 14, 25, c("steel", 3))
    line_px(cv, 10, 25, 14, 29, c("steel", 2))
    cv.px(8, 26, c("steel", 4))
    # Lantern hood, glowing amber glass & base
    cv.hline(6, 11, 27, c("kuro", 1))
    cv.outline_box(6, 28, 11, 34, fill=c("yellow", 5), border=c("kuro", 1))
    cv.px(8, 30, c("orange", 4))
    cv.px(8, 29, c("cream", 6))

    return cv


# ---------------------------------------------------------------------------
# 18. sn-f18-prop-village-snowman (2x2 = 32x32)
#     털모자 눈사람과 횃불
# ---------------------------------------------------------------------------
def build_village_snowman() -> Canvas:
    cv = Canvas(2, 2)  # 32 x 32

    # Ground snow pad & shadow
    snow_pad(cv, 15, 27, 10, 3.2, shadow_dy=1)

    # Left gnarled twig arm (x=3..9, y=15..19)
    line_px(cv, 9, 18, 3, 15, c("wood", 3))
    cv.px(4, 14, c("wood", 4))
    cv.px(3, 17, c("darkwood", 1))

    # Plump lower snowball body (center 15, 21, rx=7.5, ry=6.5)
    cv.ellipse_fill(15, 21, 7.6, 6.6, c("coolwhite", 1))
    cv.ellipse_fill(15, 21, 6.6, 5.6, c("coolwhite", 3))
    cv.ellipse_fill(14, 20, 5.6, 4.8, c("white", 5))
    cv.ellipse_fill(12.5, 18.5, 3.5, 3.0, c("white", 6))
    # Coal belly buttons
    cv.px(15, 19, c("kuro", 0))
    cv.px(15, 22, c("kuro", 0))
    cv.px(15, 25, c("kuro", 0))

    # Plump upper snowball head (center 15, 11, rx=5.5, ry=5.0)
    cv.ellipse_fill(15, 11, 5.6, 5.0, c("coolwhite", 1))
    cv.ellipse_fill(15, 11, 4.6, 4.1, c("coolwhite", 3))
    cv.ellipse_fill(14, 10.5, 3.8, 3.4, c("white", 5))
    cv.ellipse_fill(13, 9.5, 2.2, 2.0, c("white", 6))

    # Coal eyes, cheerful smile & orange carrot nose pointing right-front
    cv.px(13, 10, c("kuro", 0))
    cv.px(17, 10, c("kuro", 0))
    cv.hline(16, 20, 11, c("orange", 4))
    cv.px(15, 11, c("orange", 3))
    cv.px(19, 11, c("orange", 5))
    for sx, sy in ((13, 13), (14, 13), (16, 13)):
        cv.px(sx, sy, c("kuro", 1))

    # Cozy Nordic blue-and-white fair-isle knit beanie hat + white pom-pom (y=2..8)
    cv.ellipse_fill(15, 6, 5.2, 3.0, c("blue", 1))
    cv.ellipse_fill(14.5, 5.5, 4.2, 2.3, c("blue", 4))
    cv.hline(10, 20, 7, c("white", 6))  # white knit cuff
    for kx in range(11, 20, 2):
        cv.px(kx, 6, c("white", 5))     # fair-isle stitch
    cv.ellipse_fill(14, 3, 2.0, 1.8, c("white", 6))  # fluffy pom-pom

    # Bright crimson knit scarf wrapped around neck + fringed tail fluttering left
    cv.hline(10, 20, 15, c("red", 4))
    cv.hline(10, 20, 16, c("red", 3))
    cv.vline(11, 16, 22, c("red", 4))
    cv.vline(12, 16, 21, c("red", 2))
    cv.px(11, 22, c("cream", 5))  # scarf fringe

    # Right twig arm holding an angled blazing wooden pitch torch (x=20..29, y=4..22)
    line_px(cv, 20, 18, 25, 16, c("wood", 3))
    line_px(cv, 24, 22, 27, 11, c("darkwood", 1))
    line_px(cv, 23, 22, 26, 11, c("wood", 5))
    cv.rect(25, 10, 28, 13, c("darkwood", 2))  # pitch-soaked wrap
    draw_flame(cv, 26, 10, w_half=3, height=6)

    return cv


# ---------------------------------------------------------------------------
# 19. sn-f18-prop-frozen-well-windlass (3x3 = 48x48)
#     고드름 매달린 돌우물
# ---------------------------------------------------------------------------
def build_frozen_well_windlass() -> Canvas:
    cv = Canvas(3, 3)  # 48 x 48

    # Snow-covered stone apron around well
    snow_pad(cv, 24, 39, 19, 6.5, shadow_dy=2)

    # Rear timber roof post edges (behind curb rim)
    cv.rect(11, 14, 14, 32, c("darkwood", 0))
    cv.vline(12, 14, 32, c("wood", 4))
    cv.rect(34, 14, 37, 32, c("darkwood", 0))
    cv.vline(35, 14, 32, c("wood", 4))

    # Circular mortared cobblestone well curb (x=10..38, y=27..42)
    # 1. Cylindrical stone wall
    for y in range(30, 42):
        curve = int(round(2.0 * math.sin(((y - 30) / 11.0) * math.pi * 0.5)))
        cv.hline(10, 38, y, c("stone", 0))
        row_idx = (y - 30) // 3
        off = 3 if row_idx % 2 else 0
        for x in range(11, 37):
            if (y - 30) % 3 == 2 or (x + off) % 6 == 0:
                col = c("stone", 1)  # mortar joint
            elif x < 20:
                col = c("stone", 4)
            elif x < 29:
                col = c("stone", 3)
            else:
                col = c("stone", 2)
            cv.px(x, y, col)
    # Curved bottom rim of cylinder
    cv.ellipse_fill(24, 40, 14.0, 3.2, c("stone", 0))
    cv.ellipse_fill(24, 39.5, 13.0, 2.5, c("stone", 2))

    # 2. 3/4 Top stone coping ring + snow cushion + dark icy well shaft
    cv.ellipse_fill(24, 29, 14.5, 4.6, c("stone", 0))
    cv.ellipse_fill(24, 29, 13.5, 3.8, c("white", 5))      # snowy coping top
    cv.ellipse_fill(22, 28.5, 11.0, 3.0, c("white", 6))
    cv.ellipse_fill(24, 29.5, 9.8, 2.6, c("glass", 4))     # frozen inner rim
    cv.ellipse_fill(24, 30, 8.2, 2.0, c("navy", 0))        # dark well shaft

    # Horizontal wooden windlass roller, coiled rope & iron crank (y=19..24)
    cv.hline(13, 35, 21, c("darkwood", 1))
    cv.hline(13, 35, 20, c("wood", 5))
    cv.rect(20, 19, 27, 23, c("straw", 4))  # coiled rope drum
    cv.vline(24, 23, 30, c("straw", 5))     # frozen rope going down into shaft
    # Iron crank handle on right outside post
    cv.hline(37, 40, 21, c("steel", 4))
    cv.vline(40, 21, 25, c("steel", 4))
    cv.hline(40, 43, 24, c("wood", 5))

    # Ice-crusted oak bucket perched on front-right coping / beside well (x=32..41, y=33..43)
    cv.outline_box(33, 35, 41, 43, fill=c("wood", 4), border=c("darkwood", 0), hi=c("wood", 5))
    cv.hline(33, 41, 37, c("steel", 4))
    cv.hline(33, 41, 41, c("steel", 3))
    cv.ellipse_fill(37, 35, 3.5, 1.4, c("glass", 6))  # frozen water disc in bucket
    cv.hline(34, 40, 33, c("steel", 4))               # iron bucket bail

    # Snow-capped pitched shingle roof + hanging icicles (x=6..42, y=3..18)
    for y in range(4, 17):
        prog = (y - 4) / 12.0
        hw = int(round(5 + 14 * prog))
        lx, rx = 24 - hw, 24 + hw
        cv.hline(lx - 1, rx + 1, y, c("darkwood", 0))
        for x in range(lx, rx + 1):
            # Thick snow blanket covering upper 70% of pitched roof, dark shingles peeking at eaves
            if y < 13:
                if x < 23:
                    col = c("white", 6 if y < 10 else 5)
                elif x == 24:
                    col = c("coolwhite", 4)
                else:
                    col = c("coolwhite", 4 if y < 10 else 3)
            else:
                col = c("kawara", 3 if (x + y) % 3 != 0 else 1)
            cv.px(x, y, col)
    # Timber gable crossbeam + sparkling icicles hanging along front roof eave
    cv.hline(7, 41, 16, c("wood", 4))
    for ix in (8, 13, 18, 23, 28, 33, 38):
        ih = 2 + ((ix * 3) % 4)
        for dy in range(1, ih + 1):
            cv.px(ix, 16 + dy, c("white", 6) if dy == 1 else c("glass", 5 if dy < ih else 4))

    return cv


# ---------------------------------------------------------------------------
# Assemble & Publish All 19 `snow-north` Pieces for Worker A11
# ---------------------------------------------------------------------------
def build_all() -> list[dict]:
    return [
        {
            "id": "sn-f18-veh-viking-longship",
            "name": "북방 용머리 롱쉽 함선",
            "type": "vehicle",
            "w": 7,
            "h": 3,
            "passage": "blocked",
            "tags": ["snow-north", "nordic", "viking", "longship", "ship", "vehicle"],
            "description": "용머리 조각 뱃머리와 둥근 방패열·줄무늬 접힌 돛을 갖춘 클링커 참나무 북방 롱쉽 함선",
            "canvas": build_viking_longship(),
        },
        {
            "id": "sn-f18-veh-expedition-dogsled",
            "name": "탐험대 화물 개썰매",
            "type": "vehicle",
            "w": 4,
            "h": 2,
            "passage": "blocked",
            "tags": ["snow-north", "tundra", "dogsled", "sled", "expedition", "vehicle"],
            "description": "휜 물푸레나무 활주대와 모피·붉은 방수포 보급 꾸러미·등불 기둥을 갖춘 탐험대 화물 개썰매",
            "canvas": build_expedition_dogsled(),
        },
        {
            "id": "sn-f18-veh-carved-reindeer-sleigh",
            "name": "북방 귀족 조각 썰매",
            "type": "vehicle",
            "w": 4,
            "h": 2,
            "passage": "blocked",
            "tags": ["snow-north", "nordic", "sleigh", "reindeer", "noble", "vehicle"],
            "description": "진홍 칠과 황금 당초 조각 장식·흰 북극여우 털 무릎담요를 얹은 북방 귀족 순록 썰매",
            "canvas": build_carved_reindeer_sleigh(),
        },
        {
            "id": "sn-f18-veh-tracked-snowcat",
            "name": "설원 궤도 탐사 설상차",
            "type": "vehicle",
            "w": 5,
            "h": 3,
            "passage": "blocked",
            "tags": ["snow-north", "tundra", "snowcat", "crawler", "expedition", "vehicle"],
            "description": "주황 장갑 차체와 강철·고무 무한궤도·서리 낀 전면창·제설 삽날을 갖춘 설원 탐사 설상차",
            "canvas": build_tracked_snowcat(),
        },
        {
            "id": "sn-f18-prop-ice-fishing-hole",
            "name": "얼음 낚시 구멍과 권양기",
            "type": "prop",
            "w": 3,
            "h": 3,
            "passage": "blocked",
            "tags": ["snow-north", "ice", "fishing", "pulley", "tundra", "prop"],
            "description": "둥글게 뚫은 빙판 낚시 구멍과 삼각 목재 도르래 권양기·의자·언 생선 바구니",
            "canvas": build_ice_fishing_hole(),
        },
        {
            "id": "sn-f18-prop-whalebone-rib-arch",
            "name": "고대 고래뼈 제단 아치",
            "type": "structure",
            "w": 5,
            "h": 4,
            "passage": "blocked",
            "tags": ["snow-north", "whalebone", "altar", "arch", "nordic", "structure"],
            "description": "하얗게 풍화된 거대 고래 갈비뼈를 교차해 룬 부적과 뼈 풍경을 매단 고대 북방 제단 아치",
            "canvas": build_whalebone_rib_arch(),
        },
        {
            "id": "sn-f18-nat-frozen-waterfall-cliff",
            "name": "얼어붙은 빙폭 절벽",
            "type": "prop",
            "w": 4,
            "h": 5,
            "passage": "blocked",
            "tags": ["snow-north", "waterfall", "cliff", "icicle", "ice", "nature"],
            "description": "검회색 화강암 절벽 위로 날카로운 푸른 고드름 기둥이 겹겹이 얼어붙은 빙폭 절벽",
            "canvas": build_frozen_waterfall_cliff(),
        },
        {
            "id": "sn-f18-nat-snow-spruce-giant",
            "name": "만년설 전나무 거목",
            "type": "organic",
            "w": 4,
            "h": 5,
            "passage": "blocked",
            "tags": ["snow-north", "spruce", "tree", "snow", "forest", "organic"],
            "description": "짙은 침엽 가지 층마다 두툼한 만년설 눈더미가 소복이 내려앉은 북방 전나무 거목",
            "canvas": build_snow_spruce_giant(),
        },
        {
            "id": "sn-f18-nat-frosted-birch-clump",
            "name": "서리 맺힌 자작나무 군락",
            "type": "organic",
            "w": 3,
            "h": 4,
            "passage": "blocked",
            "tags": ["snow-north", "birch", "tree", "frost", "tundra", "organic"],
            "description": "검은 눈 자국이 선명한 흰 수피 줄기와 은빛 상고대 서리 잔가지가 어우러진 자작나무 군락",
            "canvas": build_frosted_birch_clump(),
        },
        {
            "id": "sn-f18-nat-glacier-crystal-spire",
            "name": "푸른 빙하 얼음 기둥",
            "type": "prop",
            "w": 3,
            "h": 4,
            "passage": "blocked",
            "tags": ["snow-north", "glacier", "ice", "crystal", "spire", "nature"],
            "description": "눈더미를 뚫고 솟아오른 다면체 청백색 만년 빙하 결정 기둥",
            "canvas": build_glacier_crystal_spire(),
        },
        {
            "id": "sn-f18-nat-snowdrift-boulder",
            "name": "눈 쌓인 화강암 바위",
            "type": "prop",
            "w": 3,
            "h": 2,
            "passage": "blocked",
            "tags": ["snow-north", "boulder", "rock", "snowdrift", "tundra", "nature"],
            "description": "바람에 깎인 눈더미 속에 반쯤 파묻힌 이끼 낀 회색 화강암 바위",
            "canvas": build_snowdrift_boulder(),
        },
        {
            "id": "sn-f18-prop-firewood-snow-shed",
            "name": "처마 밑 장작 더미 가림막",
            "type": "container",
            "w": 3,
            "h": 2,
            "passage": "blocked",
            "tags": ["snow-north", "firewood", "shed", "logs", "village", "container"],
            "description": "눈 덮인 경사 가림막 지붕 아래 자작나무와 소나무 장작을 차곡차곡 쌓은 장작 더미와 도끼",
            "canvas": build_firewood_snow_shed(),
        },
        {
            "id": "sn-f18-prop-smoked-salmon-rack",
            "name": "연어 훈제 건조 걸이대",
            "type": "prop",
            "w": 3,
            "h": 3,
            "passage": "blocked",
            "tags": ["snow-north", "salmon", "drying-rack", "dock", "food", "prop"],
            "description": "연기 피어오르는 화덕 위 A자 가문비나무 걸이대에 붉은 염장 연어 살점을 줄지어 매단 훈제대",
            "canvas": build_smoked_salmon_rack(),
        },
        {
            "id": "sn-f18-prop-outdoor-frost-anvil",
            "name": "야외 룬 모루와 화덕",
            "type": "prop",
            "w": 3,
            "h": 2,
            "passage": "blocked",
            "tags": ["snow-north", "anvil", "forge", "brazier", "rune", "prop"],
            "description": "참나무 그루터기 위 푸른 서리 룬이 새겨진 강철 모루와 붉은 석탄 돌화덕",
            "canvas": build_outdoor_frost_anvil(),
        },
        {
            "id": "sn-f18-prop-rune-beacon-brazier",
            "name": "설원 길잡이 룬 화톳불 탑",
            "type": "prop",
            "w": 2,
            "h": 4,
            "passage": "blocked",
            "tags": ["snow-north", "beacon", "rune", "brazier", "fire", "prop"],
            "description": "청록빛 고대 룬 문자가 빛나는 석조 기둥 꼭대기에 쇠 화톳불 바구니가 타오르는 설원 등대 탑",
            "canvas": build_rune_beacon_brazier(),
        },
        {
            "id": "sn-f18-prop-supply-barrel-sled",
            "name": "보급 통 묶음 썰매",
            "type": "container",
            "w": 3,
            "h": 2,
            "passage": "blocked",
            "tags": ["snow-north", "supply", "barrel", "crate", "sled", "container"],
            "description": "나무 스키드 썰매 위에 쇠테 오크통과 서리 낀 보급 상자를 밧줄로 단단히 묶은 화물 썰매",
            "canvas": build_supply_barrel_sled(),
        },
        {
            "id": "sn-f18-prop-nordic-waypost",
            "name": "눈 덮인 갈림길 이정표",
            "type": "prop",
            "w": 2,
            "h": 3,
            "passage": "blocked",
            "tags": ["snow-north", "waypost", "signpost", "lantern", "nordic", "prop"],
            "description": "용머리 조각 기둥에 눈 쌓인 양방향 화살표 판과 흔들리는 폭풍 등불을 매단 갈림길 이정표",
            "canvas": build_nordic_waypost(),
        },
        {
            "id": "sn-f18-prop-village-snowman",
            "name": "털모자 눈사람과 횃불",
            "type": "prop",
            "w": 2,
            "h": 2,
            "passage": "blocked",
            "tags": ["snow-north", "snowman", "torch", "village", "winter", "prop"],
            "description": "북유럽 털모자와 빨간 목도리를 두르고 당근 코와 나뭇가지 팔에 횃불을 든 통통한 눈사람",
            "canvas": build_village_snowman(),
        },
        {
            "id": "sn-f18-prop-frozen-well-windlass",
            "name": "고드름 매달린 돌우물",
            "type": "prop",
            "w": 3,
            "h": 3,
            "passage": "blocked",
            "tags": ["snow-north", "well", "icicle", "frozen", "village", "prop"],
            "description": "눈 덮인 너와 지붕 처마에 고드름이 매달린 돌우물과 권양기·얼어붙은 두레박",
            "canvas": build_frozen_well_windlass(),
        },
    ]


if __name__ == "__main__":
    built = build_all()
    verify_and_publish("a11", "snow-north", built)
