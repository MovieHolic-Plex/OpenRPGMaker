#!/usr/bin/env python3
"""Wave 12 Worker W01 — Murim-Wuxia Escort & Market Architecture (12 pieces).

Authors 12 authentic 16px-grid 3/4 top-down Wuxia buildings, structures, and props
strictly locked to `fable-city.json` (0 palette violations, binary alpha, 0 #000000).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import Canvas, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Reusable Wuxia Architectural & Prop Helpers
# ---------------------------------------------------------------------------

def eave_curve_dy(x: int, x0: int, x1: int, lift: int = 3) -> int:
    """Upward flying-eave curve (비첨) near left/right roof tips."""
    span = max(1, (x1 - x0) // 2)
    wing = min(14, max(5, span // 3))
    if x - x0 < wing:
        t = wing - (x - x0)
        return -min(lift, (t * lift + wing - 1) // wing)
    if (x1 - 1) - x < wing:
        t = wing - ((x1 - 1) - x)
        return -min(lift, (t * lift + wing - 1) // wing)
    return 0


def draw_wuxia_roof(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "kawara",
    ridge_ramp: str = "ibushi",
    finial_col: str = "yellow",
    taper: int = 8,
    lift: int = 3,
    rib_step: int = 3,
    gable_w: int = 0,
) -> None:
    """3/4 pitched Wuxia tiled roof with flying eaves (비첨), tile ribs (기와골),
    ornamental ridge (용마루) + chiwen dragon-tail finials (치미), and drip tiles (와당).
    """
    h = max(6, y1 - y0)
    ridge_y = y0 + 2
    slope_top = ridge_y + 3

    # 1. Sloped tiled body with flared trapezoidal silhouette + curved flying eaves
    for y in range(slope_top, y1):
        prog = (y - slope_top) / max(1, (y1 - 1 - slope_top))
        inset = int(round(taper * (1.0 - prog)))
        lx = x0 + inset
        rx = x1 - inset
        for x in range(lx, rx):
            dy = eave_curve_dy(x, lx, rx, lift=lift if prog > 0.45 else 1)
            yy = y + dy
            rel_x = x - lx
            rib = rel_x % rib_step
            row_band = (y - slope_top) % 4
            # Sunlit top-left bias
            sun_bias = 1 if (prog < 0.42 and x < (lx + rx) * 0.62) else 0
            # Occasional weathered accent tile (like jp-bldg-c-teishoku)
            weather = ((x * 7 + y * 13) % 29 == 0)
            if row_band == 3:
                idx = 1 + sun_bias
            elif rib == 0:
                idx = 2
            elif rib == 1:
                idx = min(6, 4 + sun_bias + (1 if weather else 0))
            else:
                idx = 3 + sun_bias - (1 if weather and sun_bias == 0 else 0)
            col = c(ramp, idx)
            cv.px(x, yy, col)
            if dy < 0:
                cv.px(x, yy + 1, col)

    # 2. Front curved eave lip: bright round drip-tiles (막새기와/와당) + dark eave soffit
    for x in range(x0, x1):
        dy = eave_curve_dy(x, x0, x1, lift=lift)
        ey = y1 - 1 + dy
        if (x - x0) % rib_step == 1:
            cv.px(x, ey - 1, c(ramp, 6))
            cv.px(x, ey, c(ramp, 4))
        else:
            cv.px(x, ey - 1, c(ramp, 2))
            cv.px(x, ey, c(ramp, 0))
        cv.px(x, ey + 1, c("ink", 0))

    # Diagonal hip rafters (추녀마루) from ridge ends to flying eave corners
    rx_l = x0 + taper
    rx_r = x1 - 1 - taper
    steps = max(1, y1 - 1 - slope_top)
    for s in range(steps + 1):
        t = s / steps
        lx = int(round(rx_l * (1 - t) + x0 * t))
        rx = int(round(rx_r * (1 - t) + (x1 - 1) * t))
        yy = slope_top + s + (eave_curve_dy(lx, x0, x1, lift=lift) if t > 0.6 else 0)
        cv.px(lx, yy, c(ridge_ramp, 5))
        cv.px(lx + 1, yy, c(ridge_ramp, 2))
        cv.px(rx, yy, c(ridge_ramp, 4))
        cv.px(rx - 1, yy, c(ridge_ramp, 1))

    # 3. Raised ornamental main ridge (용마루)
    rl0, rl1 = x0 + taper - 1, x1 - taper + 1
    cv.hline(rl0, rl1, ridge_y, c(ridge_ramp, 6))
    cv.hline(rl0, rl1, ridge_y + 1, c(ridge_ramp, 4))
    cv.hline(rl0, rl1, ridge_y + 2, c(ridge_ramp, 1))
    for x in range(rl0 + 2, rl1 - 2, 3):
        cv.px(x, ridge_y, c(ridge_ramp, 7))
        cv.px(x, ridge_y + 1, c(ridge_ramp, 2))

    # 4. Upturned Chiwen dragon-tail finials (치미) at both ends of ridge
    for sx, sgn in ((rl0, -1), (rl1 - 1, 1)):
        cv.rect(sx - 1, ridge_y - 2, sx + 2, ridge_y + 2, c(ridge_ramp, 3))
        cv.px(sx, ridge_y - 3, c(finial_col, 4))
        cv.px(sx + sgn, ridge_y - 3, c(finial_col, 5))
        cv.px(sx + sgn, ridge_y - 2, c(finial_col, 3))
        cv.px(sx - sgn, ridge_y - 1, c(ridge_ramp, 6))

    # 5. Optional central decorative gable pediment (합각/중심 박공)
    if gable_w >= 10:
        cx = (x0 + x1) // 2
        gw = gable_w // 2
        gy_base = y1 - 1
        gy_peak = max(ridge_y + 3, y1 - gw - 2)
        for gy in range(gy_peak, gy_base + 1):
            span_x = int(round((gy - gy_peak + 1) * gw / max(1, gy_base - gy_peak + 1)))
            # Carved wooden/gold gable interior
            cv.hline(cx - span_x, cx + span_x + 1, gy, c("darkwood", 2))
            if gy > gy_peak + 1 and span_x > 2:
                cv.hline(cx - span_x + 2, cx + span_x - 1, gy, c("cedar", 4 if (gy % 2 == 0) else 2))
            # Sloped gable bargeboard roof trim
            cv.px(cx - span_x - 1, gy, c(ridge_ramp, 6))
            cv.px(cx - span_x, gy, c(ridge_ramp, 3))
            cv.px(cx + span_x + 1, gy, c(ridge_ramp, 5))
            cv.px(cx + span_x, gy, c(ridge_ramp, 2))
        # Peak finial
        cv.px(cx, gy_peak - 1, c(finial_col, 5))
        cv.px(cx, gy_peak, c(finial_col, 4))


def draw_pent_eave(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "kawara",
    lift: int = 2,
    rib_step: int = 3,
) -> None:
    """Sloped intermediate mezzanine skirt roof (겹처마 허리지붕)."""
    for y in range(y0, y1):
        prog = (y - y0) / max(1, y1 - 1 - y0)
        inset = int(round(3 * (1.0 - prog)))
        lx, rx = x0 + inset, x1 - inset
        for x in range(lx, rx):
            dy = eave_curve_dy(x, lx, rx, lift=lift if prog > 0.4 else 1)
            rib = (x - lx) % rib_step
            if y == y0:
                idx = 5
            elif rib == 0:
                idx = 1
            elif rib == 1:
                idx = 5 if prog < 0.5 else 4
            else:
                idx = 3
            col = c(ramp, idx)
            cv.px(x, y + dy, col)
            if dy < 0:
                cv.px(x, y + dy + 1, col)
    for x in range(x0, x1):
        dy = eave_curve_dy(x, x0, x1, lift=lift)
        ey = y1 - 1 + dy
        cv.px(x, ey, c(ramp, 6 if (x - x0) % rib_step == 1 else 1))
        cv.px(x, ey + 1, c("ink", 0))


def draw_dougong_row(cv: Canvas, x0: int, x1: int, y: int, step: int = 8, col_ramp: str = "aka") -> None:
    """Bracket sets (두공) under eaves."""
    cv.hline(x0, x1, y, c("darkwood", 1))
    cv.hline(x0, x1, y + 1, c(col_ramp, 2))
    for x in range(x0 + 2, x1 - 3, step):
        cv.rect(x, y, x + 3, y + 2, c(col_ramp, 4))
        cv.px(x + 1, y, c("yellow", 4))
        cv.px(x + 1, y + 2, c("darkwood", 3))


def draw_vermilion_pillar(cv: Canvas, x: int, y0: int, y1: int, w: int = 3, base: bool = True) -> None:
    """3D shaded vermilion lacquer column (주칠 기둥) + carved stone drum base (주초석)."""
    pend = y1 - (3 if base else 0)
    for y in range(y0, pend):
        if w >= 4:
            cv.px(x, y, c("aka", 1))
            cv.px(x + 1, y, c("red", 4))
            cv.px(x + 2, y, c("red", 2))
            cv.px(x + 3, y, c("aka", 0))
        else:
            cv.px(x, y, c("aka", 1))
            cv.px(x + 1, y, c("red", 4 if y > y0 + 2 else 2))
            cv.px(x + 2, y, c("aka", 1))
    if base:
        cv.hline(x - 1, x + w + 1, y1 - 3, c("stone", 5))
        cv.hline(x - 1, x + w + 1, y1 - 2, c("stone", 3))
        cv.hline(x - 1, x + w + 1, y1 - 1, c("stone", 1))


def draw_plaster_wall(cv: Canvas, x0: int, y0: int, x1: int, y1: int, dado_h: int = 8, tone: str = "kinari") -> None:
    """White/cream lime plaster wall (백회벽) with eave top-shadow and lower brick dado."""
    dado_y = y1 - dado_h
    for y in range(y0, dado_y):
        if y == y0:
            col = c(tone, 1)
        elif y == y0 + 1:
            col = c(tone, 2)
        else:
            col = c(tone, 4)
        for x in range(x0, x1):
            c_use = col
            if y > y0 + 2:
                hsh = (x * 11 + y * 17) % 23
                if hsh == 0:
                    c_use = c(tone, 3)
                elif hsh == 1 and x < (x0 + x1) // 2:
                    c_use = c(tone, 5)
            cv.px(x, y, c_use)
    # Grey brick wainscot dado at bottom
    if dado_h > 0:
        cv.hline(x0, x1, dado_y, c("stone", 4))
        cv.brick_course(x0, dado_y + 1, x1, y1, ramp="pavement", base_i=3, mortar_i=1, hi_i=4, row_h=3, brick_w=6)


def draw_stone_plinth(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    stair_x0: int | None = None,
    stair_x1: int | None = None,
) -> None:
    """Cut ashlar foundation platform (기단) + optional front stone steps + ground drop shadow."""
    cv.hline(x0, x1, y0, c("stone", 5))
    cv.hline(x0, x1, y0 + 1, c("stone", 4))
    for y in range(y0 + 2, y1 - 1):
        for x in range(x0, x1):
            joint = ((x + (4 if (y - y0) % 4 >= 2 else 0)) % 8 == 0) or ((y - y0) % 3 == 0)
            cv.px(x, y, c("pavement", 1 if joint else 3))
    cv.hline(x0, x1, y1 - 1, c("pavement", 0))
    cv.vline(x0, y0, y1, c("pavement", 1))
    cv.vline(x1 - 1, y0, y1, c("pavement", 0))

    if stair_x0 is not None and stair_x1 is not None:
        h = y1 - y0
        for sy in range(y0, y1 + 1):
            step_idx = (sy - y0) // max(1, h // 3)
            col = c("stone", 5 if (sy - y0) % 2 == 0 else 3)
            cv.hline(stair_x0, stair_x1, min(cv.h - 2, sy), col)
            # Cheek blocks (소매돌)
            cv.px(stair_x0 - 1, min(cv.h - 2, sy), c("stone", 4 - min(3, step_idx)))
            cv.px(stair_x1, min(cv.h - 2, sy), c("stone", 2))
        cv.hline(stair_x0 - 1, stair_x1 + 1, min(cv.h - 1, y1), c("pavement", 0))

    # Crisp bottom-right opaque contact shadow
    cv.drop_shadow(x0 + 2, y1, x1 + 2, min(cv.h, y1 + 2))
    cv.drop_shadow(x1, y0 + 2, min(cv.w, x1 + 2), min(cv.h, y1 + 2))


def draw_red_lantern(cv: Canvas, cx: int, y_top: int, size: int = 3) -> None:
    """Glowing silk red lantern (홍등) with gold trim & tassel."""
    cv.px(cx, y_top, c("darkwood", 1))
    if size >= 3:
        cv.hline(cx - 1, cx + 2, y_top + 1, c("yellow", 3))
        cv.ellipse_fill(cx, y_top + 4, 2.6, 2.4, c("red", 2))
        cv.ellipse_fill(cx, y_top + 4, 1.8, 1.8, c("red", 4))
        cv.px(cx, y_top + 3, c("yellow", 5))
        cv.px(cx, y_top + 4, c("orange", 4))
        cv.hline(cx - 1, cx + 2, y_top + 6, c("yellow", 3))
        cv.px(cx, y_top + 7, c("red", 3))
        cv.px(cx, y_top + 8, c("red", 4))
    else:
        cv.rect(cx - 1, y_top + 1, cx + 2, y_top + 4, c("red", 3))
        cv.px(cx, y_top + 2, c("yellow", 5))
        cv.px(cx, y_top + 4, c("yellow", 3))
        cv.px(cx, y_top + 5, c("red", 4))


def draw_plaque(cv: Canvas, x0: int, y0: int, x1: int, y1: int, border_ramp: str = "aka", glyphs: int = 4) -> None:
    """Framed lacquer signboard (편액) with crisp golden calligraphy pixel strokes."""
    cv.outline_box(x0, y0, x1, y1, fill=c("ink", 0), border=c(border_ramp, 3))
    cv.px(x0, y0, c("yellow", 4))
    cv.px(x1 - 1, y0, c("yellow", 4))
    cv.px(x0, y1 - 1, c("yellow", 3))
    cv.px(x1 - 1, y1 - 1, c("yellow", 3))
    inner_w = (x1 - 1) - (x0 + 2)
    step = max(4, inner_w // max(1, glyphs))
    patterns = [
        [(0, 0), (1, 0), (2, 0), (3, 0), (1, 1), (0, 2), (1, 2), (2, 2), (3, 2), (0, 3), (3, 3), (1, 4), (2, 4)],
        [(0, 0), (1, 0), (3, 0), (0, 1), (3, 1), (0, 2), (1, 2), (2, 2), (3, 2), (0, 3), (3, 3), (0, 4), (3, 4)],
        [(1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (3, 1), (1, 2), (2, 2), (0, 3), (1, 3), (3, 3), (0, 4), (2, 4)],
        [(0, 0), (1, 0), (2, 0), (3, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (3, 2), (2, 3), (1, 4), (2, 4)],
    ]
    for g in range(glyphs):
        gx = x0 + 3 + g * step
        gy = y0 + max(1, (y1 - y0 - 5) // 2)
        pat = patterns[g % len(patterns)]
        for dx, dy in pat:
            if gx + dx < x1 - 1 and gy + dy < y1 - 1:
                cv.px(gx + dx, gy + dy, c("yellow", 5 if dy < 2 else 4))


def draw_lattice_window(cv: Canvas, x0: int, y0: int, x1: int, y1: int, lit: bool = True) -> None:
    """Warm amber-lit Wuxia wooden lattice window (격자창)."""
    cv.outline_box(x0, y0, x1, y1, fill=c("yellow", 4) if lit else c("ink", 1), border=c("darkwood", 1))
    for y in range(y0 + 1, y1 - 1):
        for x in range(x0 + 1, x1 - 1):
            if (x - x0) % 3 == 0 or (y - y0) % 3 == 0:
                cv.px(x, y, c("wood", 2))
            elif lit:
                cv.px(x, y, c("yellow", 5 if (y < (y0 + y1) // 2) else 3))
    # Window sill
    cv.hline(x0 - 1, x1 + 1, y1, c("wood", 4))
    cv.hline(x0 - 1, x1 + 1, y1 + 1, c("darkwood", 1))


def draw_balustrade(cv: Canvas, x0: int, x1: int, y0: int, y1: int, ramp: str = "wood", rail_hi: str = "cedar") -> None:
    """Carved 2F wooden balcony railing (목조 조각 난간)."""
    cv.hline(x0, x1, y0, c(rail_hi, 5))
    cv.hline(x0, x1, y0 + 1, c(ramp, 3))
    cv.hline(x0, x1, y1 - 1, c(ramp, 1))
    cv.hline(x0, x1, y1 - 2, c(ramp, 3))
    for x in range(x0, x1):
        rel = (x - x0) % 6
        if rel == 0:
            cv.vline(x, y0, y1, c(ramp, 2))
            cv.px(x, y0 - 1, c(rail_hi, 5))
        elif rel in (2, 4):
            cv.vline(x, y0 + 2, y1 - 2, c(ramp, 4))
        elif rel == 3 and (y1 - y0) >= 6:
            cv.px(x, (y0 + y1) // 2, c(rail_hi, 4))


def draw_wine_jar(cv: Canvas, cx: int, cy: int, r: int = 5, label: bool = True) -> None:
    """Rotund glazed Shaoxing wine jar (붉은 봉인 소흥주 술독) with cloth cover & 酒 diamond."""
    # Glazed ceramic body
    cv.ellipse_fill(cx, cy + 1, r, r - 0.5, c("cha", 1))
    cv.ellipse_fill(cx - 0.5, cy + 0.5, r - 0.8, r - 1.2, c("cha", 3))
    cv.ellipse_fill(cx - 1.2, cy - 0.5, max(1.5, r * 0.55), max(1.2, (r - 1) * 0.5), c("cha", 5))
    cv.px(cx - max(1, r // 2), cy - 1, c("cha", 6))
    # Rope net waist tie
    cv.hline(cx - r + 1, cx + r, cy + 1, c("straw", 3))
    # Red diamond '酒' paper label on belly
    if label and r >= 4:
        for dy in (-1, 0, 1):
            span = 1 - abs(dy)
            cv.hline(cx - span, cx + span + 1, cy + 2 + dy, c("red", 3))
        cv.px(cx, cy + 2, c("cream", 5))
    # Ruffled crimson cloth seal over mouth
    ry = cy - r + 1
    cv.hline(cx - 3, cx + 4, ry + 1, c("red", 2))
    cv.hline(cx - 2, cx + 3, ry, c("red", 4))
    cv.hline(cx - 1, cx + 2, ry - 1, c("red", 5))
    cv.hline(cx - 2, cx + 3, ry + 1, c("straw", 4))


# ---------------------------------------------------------------------------
# 1. mu-w12-escort-bureau (8x7 = 128x112)
#    용문표국 본채 대문·망루·청기와 겹처마·표기 깃발·백회벽과 주칠 기둥
# ---------------------------------------------------------------------------
def build_escort_bureau() -> Canvas:
    cv = Canvas(8, 7)  # 128 x 112

    # Stone foundation across compound gatehouse (x=4..122, y=97..107)
    draw_stone_plinth(cv, 5, 97, 121, 107, stair_x0=48, stair_x1=78)

    # Left & Right white lime-plaster fortress wings (백회벽)
    draw_plaster_wall(cv, 7, 60, 42, 97, dado_h=9, tone="kinari")
    draw_plaster_wall(cv, 84, 60, 119, 97, dado_h=9, tone="kinari")

    # Wing wall coping roofs (담장 기와 지붕)
    draw_pent_eave(cv, 4, 52, 43, 60, ramp="kawara", lift=2)
    draw_pent_eave(cv, 83, 52, 122, 60, ramp="kawara", lift=2)

    # Octagonal Wuxia lattice flower windows (팔각 화창) in wing walls
    for wx in (23, 101):
        wy = 74
        cv.ellipse_fill(wx, wy, 6.5, 6.5, c("darkwood", 1))
        cv.ellipse_fill(wx, wy, 5.0, 5.0, c("yellow", 3))
        cv.hline(wx - 5, wx + 6, wy, c("aka", 3))
        cv.vline(wx, wy - 5, wy + 6, c("aka", 3))
        cv.px(wx - 2, wy - 2, c("yellow", 5))
        cv.px(wx + 2, wy - 2, c("yellow", 5))

    # Central Grand Gatehouse 1F structure (x=38..88, y=54..97)
    cv.rect(40, 54, 86, 97, c("darkwood", 1))
    # Recessed open studded crimson double gates + stone courtyard inside
    cv.rect(50, 66, 76, 97, c("pavement", 2))
    # Courtyard spirit-screen glimpse inside open gateway
    cv.rect(56, 71, 70, 88, c("kinari", 3))
    cv.hline(55, 71, 70, c("kawara", 2))
    cv.ellipse_fill(63, 79, 3.5, 3.5, c("aka", 3))
    cv.px(63, 79, c("yellow", 4))
    # Heavy crimson gate leaves swung halfway open with brass bosses (문못)
    for lx0, lx1 in ((48, 56), (70, 78)):
        cv.outline_box(lx0, 65, lx1, 97, fill=c("aka", 2), border=c("darkwood", 0))
        for my in (70, 75, 80, 89):
            for mx in range(lx0 + 2, lx1 - 1, 2):
                cv.px(mx, my, c("yellow", 4))
        # Brass beast-head ring knocker
        rx = lx1 - 2 if lx0 < 60 else lx0 + 1
        cv.px(rx, 83, c("yellow", 5))
        cv.px(rx, 84, c("orange", 3))

    # 4 Grand Vermilion Pillars (주칠 기둥)
    for px in (39, 46, 78, 84):
        draw_vermilion_pillar(cv, px, 55, 97, w=3, base=True)

    # Dougong brackets & Grand Plaque "龍門鏢局"
    draw_dougong_row(cv, 38, 88, 54, step=7, col_ramp="aka")
    draw_plaque(cv, 49, 55, 77, 64, border_ramp="aka", glyphs=4)

    # Twin glowing red lanterns hanging at gatehouse eaves
    draw_red_lantern(cv, 44, 57, size=3)
    draw_red_lantern(cv, 82, 57, size=3)

    # Lower broad gatehouse roof (1층 대문 청기와 지붕, x=28..98, y=36..54)
    draw_wuxia_roof(cv, 28, 36, 98, 54, ramp="kawara", ridge_ramp="ibushi", taper=7, lift=3, gable_w=16)

    # Upper Watchtower / Drum Pavilion (2층 망루, x=38..88, y=4..38)
    # Watchtower open gallery & balustrade (y=23..37)
    cv.rect(42, 22, 84, 37, c("darkwood", 1))
    draw_lattice_window(cv, 48, 24, 58, 33, lit=True)
    draw_lattice_window(cv, 68, 24, 78, 33, lit=True)
    # Watchtower alarm drum visible in center bay
    cv.ellipse_fill(63, 28, 3.5, 3.5, c("red", 3))
    cv.ellipse_fill(63, 28, 2.2, 2.2, c("cream", 5))
    for px in (42, 59, 66, 82):
        draw_vermilion_pillar(cv, px, 22, 36, w=2, base=False)
    draw_balustrade(cv, 40, 86, 32, 37, ramp="aka", rail_hi="yellow")

    # Watchtower sweeping upper roof (y=4..23)
    draw_wuxia_roof(cv, 34, 4, 92, 23, ramp="kawara", ridge_ramp="ibushi", finial_col="yellow", taper=9, lift=3)

    # Carved Guardian Stone Drums (문당석/석고) flanking entrance stairs
    for sx in (43, 81):
        cv.rect(sx - 2, 98, sx + 3, 108, c("stone", 2))
        cv.ellipse_fill(sx, 100, 3.0, 3.0, c("stone", 4))
        cv.ellipse_fill(sx, 100, 1.8, 1.8, c("stone", 5))
        cv.px(sx, 100, c("stone", 2))

    # Escort Bureau Tall Flagpole & Fluttering Crimson-Gold Escort Banner (표기 깃발) on right
    mast_x = 109
    cv.vline(mast_x, 6, 99, c("darkwood", 2))
    cv.vline(mast_x + 1, 6, 99, c("cedar", 4))
    # Stone flagpole clamp at base
    cv.rect(mast_x - 2, 92, mast_x + 4, 99, c("stone", 4))
    cv.vline(mast_x - 2, 92, 99, c("stone", 2))
    # Spear finial + red horsehair tuft
    cv.vline(mast_x, 2, 6, c("steel", 6))
    cv.px(mast_x + 1, 4, c("steel", 4))
    cv.rect(mast_x - 1, 6, mast_x + 3, 9, c("red", 4))
    # Crossbar & Grand Serrated Wuxia Escort Flag (x=111..126, y=9..42)
    cv.hline(106, 126, 9, c("cedar", 5))
    for fy in range(10, 40):
        wave = 1 if ((fy // 5) % 2 == 1) else 0
        # Serrated dragon-tooth right edge
        tooth = (fy % 4)
        rx_end = 125 - tooth + wave
        for fx in range(111, min(127, rx_end)):
            border = (fy in (10, 11, 38, 39)) or (fx >= rx_end - 2)
            cv.px(fx, fy, c("yellow", 4) if border else c("red", 3 if (fx + fy) % 5 else 4))
    # Crisp Gold '鏢' / Dragon emblem in center of flag
    cv.ellipse_fill(117, 23, 4.2, 5.2, c("ink", 0))
    for dx, dy in [(-2, -3), (-1, -3), (0, -3), (1, -3), (2, -3),
                   (-1, -1), (0, -1), (1, -1), (0, -2), (0, 0),
                   (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1),
                   (0, 2), (-2, 3), (0, 3), (2, 3)]:
        cv.px(117 + dx, 23 + dy, c("yellow", 5))

    # Left forecourt: Sealed Escort Strongbox Chest + Halberd Rack (표행 화물 상자·병기)
    cv.outline_box(12, 89, 28, 98, fill=c("wood", 3), border=c("darkwood", 0), hi=c("cedar", 5))
    cv.vline(16, 89, 98, c("steel", 3))
    cv.vline(23, 89, 98, c("steel", 3))
    # Red diagonal paper escort seal strip + brass lock
    cv.px(19, 92, c("yellow", 5))
    cv.px(20, 92, c("yellow", 4))
    cv.px(18, 94, c("red", 4))
    cv.px(21, 94, c("red", 4))

    return cv


# ---------------------------------------------------------------------------
# 2. mu-w12-grand-inn-2f (8x8 = 128x128)
#    용문객잔 이층 목조 대주루(2층 난간 홍등·청기와 용마루·1층 열린 주방/술독)
# ---------------------------------------------------------------------------
def build_grand_inn_2f() -> Canvas:
    cv = Canvas(8, 8)  # 128 x 128

    # Stone foundation (y=114..124) with wide central tavern steps
    draw_stone_plinth(cv, 6, 114, 116, 124, stair_x0=48, stair_x1=76)

    # Kitchen brick chimney rising behind right roof (x=96..106, y=4..26)
    cv.brick_course(96, 6, 105, 26, ramp="pavement", base_i=3, mortar_i=1, hi_i=4, row_h=3, brick_w=5)
    cv.hline(95, 106, 5, c("stone", 5))
    cv.hline(95, 106, 6, c("stone", 2))
    # Wisps of pale cooking smoke
    for sx, sy in ((100, 3), (101, 2), (102, 2), (103, 1), (104, 1)):
        cv.px(sx, sy, c("white", 5))

    # Grand 2F Hip-and-Gable Blue-Grey Roof (청기와 용마루 지붕, x=4..118, y=6..44)
    draw_wuxia_roof(cv, 4, 6, 118, 44, ramp="kawara", ridge_ramp="ibushi", finial_col="yellow", taper=12, lift=4, gable_w=20)

    # 2F Timber Banquet Hall & Recessed Veranda (y=44..74)
    cv.rect(10, 44, 112, 74, c("darkwood", 1))
    draw_plaster_wall(cv, 12, 45, 110, 72, dado_h=0, tone="kinari")

    # 3 Wide Warm-Lit 2F Lattice Banquet Doors/Windows
    for wx0, wx1 in ((18, 40), (48, 74), (82, 104)):
        draw_lattice_window(cv, wx0, 48, wx1, 68, lit=True)
        # Tiny silhouette of wine pot & cups inside 2F banquet window
        mx = (wx0 + wx1) // 2
        cv.hline(mx - 4, mx + 5, 63, c("cha", 2))
        cv.rect(mx - 1, 60, mx + 2, 63, c("teal", 3))

    # 2F Vermilion & Timber Columns
    for px in (11, 42, 78, 108):
        draw_vermilion_pillar(cv, px, 44, 74, w=3, base=False)

    # Continuous 2F Carved Wooden Balustrade Railing (2층 난간, y=65..74)
    draw_balustrade(cv, 9, 113, 65, 74, ramp="wood", rail_hi="cedar")

    # 4 Glowing Red Silk Lanterns (2층 난간 홍등) hanging from 2F eaves
    for lx in (16, 45, 76, 105):
        draw_red_lantern(cv, lx, 45, size=3)

    # Projecting Side Inn Tavern Banner ('酒' 주류 깃발, right side x=113..126, y=42..78)
    cv.hline(110, 126, 43, c("darkwood", 3))
    cv.hline(110, 126, 44, c("cedar", 5))
    cv.px(125, 42, c("yellow", 4))
    for by in range(45, 74):
        for bx in range(114, 125):
            bdr = bx in (114, 124) or by in (45, 72, 73)
            cv.px(bx, by, c("navy", 2) if bdr else c("cream", 5 if (bx + by) % 7 else 4))
    # Crisp pixel '酒' character on tavern banner
    for dx, dy in [(-3, -3), (-2, -1), (-3, 2), (-2, 3),
                   (-1, -4), (0, -4), (1, -4), (2, -4), (3, -4),
                   (0, -3), (2, -3),
                   (-1, -1), (0, -1), (1, -1), (2, -1), (3, -1),
                   (-1, 0), (3, 0), (-1, 1), (0, 1), (1, 1), (2, 1), (3, 1),
                   (-1, 2), (3, 2), (-1, 3), (0, 3), (1, 3), (2, 3), (3, 3)]:
        cv.px(119 + dx, 58 + dy, c("aka", 2))
    # Tassel fringe at banner bottom
    for bx in range(115, 125, 2):
        cv.vline(bx, 74, 77, c("red", 3))

    # Mezzanine Pent Eave Roof (1·2층 사이 겹처마, x=4..118, y=74..86)
    draw_pent_eave(cv, 4, 74, 118, 86, ramp="kawara", lift=3)

    # Grand Plaque "龍門客棧" centered on mezzanine eave
    draw_plaque(cv, 44, 77, 80, 87, border_ramp="aka", glyphs=4)

    # 1F Open Tavern Ground Story (y=86..114)
    cv.rect(10, 86, 112, 114, c("darkwood", 0))

    # --- Left Bay (x=12..46): Open Steaming Wuxia Kitchen (1층 열린 주방) ---
    cv.rect(13, 88, 45, 114, c("darkwood", 2))
    # Hanging glazed roast ducks / meats from top kitchen rail
    cv.hline(14, 44, 90, c("cedar", 4))
    for dx in (18, 25, 32):
        cv.px(dx, 91, c("straw", 4))
        cv.ellipse_fill(dx, 94, 2.0, 2.8, c("orange", 3))
        cv.px(dx - 1, 93, c("orange", 5))
    # Brick wok stove (화덕) + stacked bamboo steamer baskets (대나무 찜기) + fire glow
    cv.brick_course(14, 102, 33, 114, ramp="brick", base_i=3, mortar_i=1, hi_i=5, row_h=3, brick_w=6)
    cv.hline(13, 34, 101, c("stone", 4))
    # Firebox glow
    cv.rect(18, 107, 24, 113, c("ink", 0))
    cv.rect(19, 109, 23, 113, c("orange", 4))
    cv.rect(20, 110, 22, 112, c("yellow", 5))
    # Iron wok + bamboo steamers
    cv.hline(16, 25, 100, c("steel", 2))
    cv.hline(17, 24, 99, c("steel", 4))
    for sy in (99, 97, 95):
        cv.rect(26, sy, 33, sy + 2, c("straw", 4))
        cv.hline(26, 33, sy + 1, c("cedar", 2))
    cv.hline(27, 32, 94, c("straw", 5))
    # Steam wisps
    cv.px(20, 96, c("white", 5))
    cv.px(29, 92, c("white", 6))
    cv.px(30, 91, c("white", 4))
    # Wooden serving counter with celadon bowls
    cv.rect(33, 103, 45, 114, c("wood", 3))
    cv.hline(33, 45, 102, c("cedar", 5))
    cv.rect(35, 100, 38, 102, c("teal", 4))
    cv.rect(40, 100, 43, 102, c("white", 5))

    # --- Center Bay (x=48..76): Open Inn Threshold & Dining Hall Glimpse ---
    cv.rect(49, 88, 75, 114, c("darkwood", 1))
    # Interior plank floor in lower doorway
    for fy in range(104, 114):
        cv.hline(52, 72, fy, c("floorwood", 2 if fy % 2 == 0 else 1))
    # Open folded lattice door leaves on left & right of threshold
    for dx0, dx1 in ((49, 53), (71, 75)):
        cv.outline_box(dx0, 92, dx1, 114, fill=c("wood", 3), border=c("darkwood", 0))
        for ly in range(95, 112, 3):
            cv.px(dx0 + 1, ly, c("yellow", 4))
            cv.px(dx0 + 2, ly, c("yellow", 4))
    # Warm wooden tavern table & benches + wine pot visible inside hall
    cv.outline_box(55, 101, 69, 108, fill=c("floorwood", 4), border=c("darkwood", 1), hi=c("cedar", 6))
    cv.rect(53, 105, 56, 112, c("wood", 3))
    cv.rect(68, 105, 71, 112, c("wood", 3))
    cv.rect(59, 98, 62, 101, c("teal", 4))
    cv.px(64, 99, c("white", 6))
    draw_red_lantern(cv, 62, 92, size=2)
    # Rolled bamboo & crimson valance curtain (주렴) at top of doorway
    for x in range(49, 75):
        cv.vline(x, 88, 92 + (1 if x % 4 < 2 else 0), c("aka", 3 if x % 2 == 0 else 4))
    cv.hline(49, 75, 91, c("yellow", 4))

    # --- Right Bay (x=78..111): Stacked Shaoxing Wine Jars & Counter (술독) ---
    draw_plaster_wall(cv, 79, 88, 109, 114, dado_h=8, tone="kinari")
    draw_lattice_window(cv, 83, 91, 104, 102, lit=True)
    # Cluster of red-sealed wine jars stacked in front of right bay
    draw_wine_jar(cv, 85, 109, r=5, label=True)
    draw_wine_jar(cv, 95, 109, r=5, label=True)
    draw_wine_jar(cv, 104, 110, r=4, label=False)
    draw_wine_jar(cv, 90, 101, r=4, label=True)

    # 1F Main Vermilion Columns
    for px in (10, 45, 76, 109):
        draw_vermilion_pillar(cv, px, 86, 114, w=3, base=True)

    return cv


# ---------------------------------------------------------------------------
# 3. mu-w12-courtesan-pavilion (7x7 = 112x112)
#    취홍루 강남 수변 화방 기루(분홍 비단 휘장·조각 난간·유리기와)
# ---------------------------------------------------------------------------
def build_courtesan_pavilion() -> Canvas:
    cv = Canvas(7, 7)  # 112 x 112

    # White Jiangnan marble waterside terrace base & carved stone balustrade (y=98..108)
    draw_stone_plinth(cv, 8, 98, 104, 108, stair_x0=44, stair_x1=68)
    # White marble corner posts on terrace
    for mx in (9, 41, 69, 101):
        cv.rect(mx, 94, mx + 3, 99, c("white", 5))
        cv.px(mx + 1, 93, c("white", 6))

    # Glazed Emerald-Jade & Gold Upper Pavilion Roof (유리기와, x=6..106, y=4..38)
    draw_wuxia_roof(cv, 6, 4, 106, 38, ramp="teal", ridge_ramp="rooftile", finial_col="yellow", taper=11, lift=4, gable_w=18)
    # Extra golden phoenix/lotus central crown on ridge
    cv.rect(54, 2, 58, 6, c("yellow", 4))
    cv.px(55, 1, c("yellow", 5))
    cv.px(56, 1, c("pink", 4))

    # 2F Silk-Draped Music Veranda (분홍 비단 휘장·조각 난간, y=38..66)
    cv.rect(14, 38, 98, 66, c("maple", 0))
    draw_plaster_wall(cv, 16, 39, 96, 64, dado_h=0, tone="kinari")

    # Central circular Moon-Gate Window (월창) glowing warm amber with pipa/floral silhouette
    cv.ellipse_fill(56, 51, 10.5, 9.5, c("aka", 2))
    cv.ellipse_fill(56, 51, 8.5, 7.8, c("yellow", 4))
    cv.ellipse_fill(56, 49, 6.0, 5.0, c("yellow", 5))
    # Delicate folding screen & floral silhouette inside moon window
    cv.vline(52, 46, 57, c("orange", 3))
    cv.vline(60, 46, 57, c("orange", 3))
    cv.ellipse_fill(56, 53, 2.2, 3.2, c("maple", 3))
    cv.vline(56, 47, 52, c("darkwood", 2))

    # Side lattice windows on 2F
    draw_lattice_window(cv, 22, 44, 38, 58, lit=True)
    draw_lattice_window(cv, 74, 44, 90, 58, lit=True)

    # Lush Draped Pink Silk Curtains & Swags (분홍 비단 휘장) across 2F veranda bays
    for bx0, bx1 in ((16, 42), (43, 69), (70, 96)):
        mid = (bx0 + bx1) // 2
        for x in range(bx0, bx1):
            dist = abs(x - mid) / max(1, (bx1 - bx0) / 2)
            swag_h = int(round(3 + 4 * dist))
            for dy in range(swag_h):
                shade = 5 if dy < 2 else (4 if (x % 3 != 0) else 2)
                cv.px(x, 39 + dy, c("pink", shade))
        # Tied vertical silk sashes at pillar sides
        for sx in (bx0 + 1, bx1 - 3):
            cv.rect(sx, 42, sx + 2, 58, c("pink", 3))
            cv.vline(sx, 42, 58, c("pink", 5))
            cv.hline(sx - 1, sx + 3, 50, c("yellow", 4))

    # Slender Crimson Pillars on 2F
    for px in (14, 41, 69, 96):
        draw_vermilion_pillar(cv, px, 38, 66, w=2, base=False)

    # Ornate Carved Vermilion & Gold Railing (조각 난간, y=57..66)
    draw_balustrade(cv, 12, 100, 57, 66, ramp="aka", rail_hi="pink")

    # Hanging Pink-Gold Lotus Lanterns (연꽃 등롱) under upper flying eaves
    for lx in (11, 40, 71, 100):
        cv.px(lx, 38, c("yellow", 4))
        cv.ellipse_fill(lx, 41, 2.5, 2.2, c("pink", 4))
        cv.px(lx, 40, c("yellow", 5))
        cv.hline(lx - 2, lx + 3, 42, c("pink", 5))
        cv.px(lx, 44, c("red", 4))

    # Mezzanine Glazed Pent Roof (1·2층 유리기와 처마, x=6..106, y=66..77)
    draw_pent_eave(cv, 6, 66, 106, 77, ramp="teal", lift=3)
    # Golden ridge trim along pent roof top
    cv.hline(9, 103, 66, c("rooftile", 5))

    # Gilded Plaque "翠紅樓"
    draw_plaque(cv, 41, 68, 71, 77, border_ramp="pink", glyphs=3)

    # 1F Jiangnan Pavilion Facade (y=77..98)
    draw_plaster_wall(cv, 14, 77, 98, 98, dado_h=6, tone="white")

    # 1F Central Silk-Parted Entrance Doorway
    cv.rect(45, 78, 67, 98, c("maple", 1))
    cv.rect(48, 80, 64, 98, c("aka", 2))
    # Warm carpeted interior hall + golden screen glimpse
    cv.rect(51, 82, 61, 98, c("red", 3))
    cv.rect(53, 83, 59, 91, c("yellow", 4))
    # Parted sheer pink silk curtains on left & right of 1F entrance
    for sx0, sx1 in ((46, 52), (60, 66)):
        for y in range(79, 97):
            w = max(2, 6 - (y - 79) // 4)
            if sx0 < 55:
                cv.hline(sx0, sx0 + w, y, c("pink", 4 if y % 2 == 0 else 3))
            else:
                cv.hline(sx1 - w, sx1, y, c("pink", 4 if y % 2 == 0 else 3))
    cv.hline(46, 50, 89, c("yellow", 5))
    cv.hline(62, 66, 89, c("yellow", 5))

    # 1F Round Floral Lattice Windows
    for wx in (27, 85):
        cv.ellipse_fill(wx, 86, 6.0, 6.0, c("aka", 2))
        cv.ellipse_fill(wx, 86, 4.5, 4.5, c("yellow", 4))
        cv.hline(wx - 4, wx + 5, 86, c("pink", 3))
        cv.vline(wx, 82, 91, c("pink", 3))
        cv.px(wx - 1, 84, c("yellow", 5))

    # 1F Vermilion Pillars
    for px in (14, 43, 67, 95):
        draw_vermilion_pillar(cv, px, 77, 98, w=3, base=True)

    # Blooming Potted Peony Shrubs (모란 화분) flanking terrace entrance
    for px in (20, 90):
        # Blue-and-white porcelain planter pot
        cv.ellipse_fill(px, 96, 4.5, 2.8, c("blue", 3))
        cv.hline(px - 4, px + 5, 94, c("white", 6))
        cv.hline(px - 3, px + 4, 96, c("white", 5))
        # Foliage + pink peony blossoms
        cv.foliage_mound(px, 90, 5, 4, ramp="foliage", seed=px)
        for dx, dy in ((-3, -1), (1, -2), (3, 0), (-1, 1)):
            cv.rect(px + dx, 90 + dy, px + dx + 2, 90 + dy + 2, c("pink", 4))
            cv.px(px + dx, 90 + dy, c("pink", 5))

    return cv


# ---------------------------------------------------------------------------
# 4. mu-w12-black-market-den (6x6 = 96x96)
#    귀시 암시장 비밀 전당포(검푸른 기와·해골 등롱·철창 창구)
# ---------------------------------------------------------------------------
def build_black_market_den() -> Canvas:
    cv = Canvas(6, 6)  # 96 x 96

    # Weathered dark slate stepped foundation (y=83..92)
    draw_stone_plinth(cv, 6, 83, 88, 92, stair_x0=14, stair_x1=36)

    # Crooked stone vent chimney on left rear roof
    cv.brick_course(16, 4, 24, 18, ramp="asphalt", base_i=2, mortar_i=0, hi_i=4, row_h=3, brick_w=5)
    cv.hline(15, 25, 4, c("kuro", 5))
    cv.px(19, 2, c("teal", 4))
    cv.px(21, 1, c("teal", 5))

    # Brooding Dark Indigo-Black Roof (검푸른 기와, x=4..90, y=6..38)
    draw_wuxia_roof(cv, 4, 6, 90, 38, ramp="kuro", ridge_ramp="navy", finial_col="steel", taper=9, lift=3)
    # Tint roof ribs with deep midnight indigo (`tile[1..3]`) & damp moss clusters
    for ry in range(11, 36):
        for rx in range(6, 88):
            cur = cv.get(rx, ry)
            if cur == c("kuro", 3):
                cv.px(rx, ry, c("tile", 1))
            elif cur == c("kuro", 4):
                cv.px(rx, ry, c("tile", 2))
    for mx, my in ((22, 22), (24, 23), (58, 18), (60, 19), (61, 20), (72, 28), (74, 29)):
        cv.rect(mx, my, mx + 3, my + 2, c("moss", 3))
        cv.px(mx + 1, my, c("moss", 4))

    # Weathered stone & dark timber facade (y=38..83)
    cv.rect(9, 38, 85, 83, c("asphalt", 0))
    cv.brick_course(10, 39, 84, 83, ramp="pavement", base_i=2, mortar_i=0, hi_i=3, row_h=4, brick_w=8)
    # Dark charred timber posts & crossbeam
    for px in (9, 38, 82):
        cv.rect(px, 38, px + 3, 83, c("darkwood", 1))
        cv.vline(px + 1, 38, 83, c("darkwood", 3))
    cv.hline(9, 85, 46, c("darkwood", 2))
    cv.hline(9, 85, 47, c("ink", 0))

    # --- Left Bay (x=13..36): Recessed Iron-Studded Secret Door (비밀 철문) ---
    cv.outline_box(14, 50, 35, 83, fill=c("darkwood", 1), border=c("ink", 0))
    cv.outline_box(16, 52, 33, 83, fill=c("darkwood", 2), border=c("steel", 1))
    # Iron strap hinges & rivets
    for hy in (56, 67, 77):
        cv.hline(16, 33, hy, c("steel", 2))
        for rx in (18, 24, 30):
            cv.px(rx, hy, c("steel", 5))
    # Sliding peep-slot glowing eerie jade green + beast knocker
    cv.outline_box(21, 59, 29, 64, fill=c("ink", 0), border=c("steel", 3))
    cv.px(23, 61, c("teal", 5))
    cv.px(26, 61, c("teal", 4))
    cv.px(25, 70, c("yellow", 4))
    cv.px(25, 71, c("yellow", 2))

    # --- Right Bay (x=42..80): High Fortified Iron-Barred Pawn Counter Window (철창 창구) ---
    cv.outline_box(43, 49, 77, 73, fill=c("ink", 0), border=c("steel", 1))
    # Interior pawn vault depth: eerie jade lantern glow + gold ingot + silhouette
    cv.rect(45, 51, 75, 71, c("navy", 0))
    cv.ellipse_fill(55, 58, 5.0, 4.0, c("teal", 2))
    cv.ellipse_fill(55, 58, 2.5, 2.0, c("teal", 4))
    # Gold sycee ingot & ledger on counter inside bars
    cv.rect(63, 66, 68, 69, c("yellow", 4))
    cv.px(65, 65, c("yellow", 5))
    cv.rect(48, 67, 54, 70, c("aka", 3))
    # Heavy Vertical Iron Bars (철창) + cross-bar
    cv.hline(44, 76, 60, c("steel", 2))
    for bx in range(46, 76, 4):
        cv.vline(bx, 50, 72, c("steel", 4))
        cv.vline(bx + 1, 50, 72, c("steel", 1))
        cv.px(bx, 53, c("steel", 6))
    # Heavy projecting stone trade shelf sill (전당 거래 선반)
    cv.rect(41, 72, 79, 76, c("stone", 4))
    cv.hline(41, 79, 72, c("stone", 5))
    cv.hline(41, 79, 75, c("pavement", 0))

    # Tattered Indigo Ghost-Pawn Banner ('當' 전당포 깃발) on far right (x=80..93, y=41..74)
    cv.hline(78, 94, 41, c("steel", 3))
    for by in range(42, 71):
        # Tattered ragged bottom edge
        rag = ((by * 5) % 4) if by > 66 else 0
        if rag < 3:
            for bx in range(81, 93 - (1 if by > 68 and bx_mod(by) else 0)):
                bdr = bx in (81, 92) or by == 42
                cv.px(bx, by, c("kuro", 3) if bdr else c("navy", 1 if (bx + by) % 6 == 0 else 2))
    # Crisp pale '當' pixel character on dark indigo cloth
    for dx, dy in [(0, -5), (-2, -4), (2, -4),
                   (-3, -2), (-2, -2), (-1, -2), (0, -2), (1, -2), (2, -2), (3, -2),
                   (-3, -1), (3, -1),
                   (-1, 0), (0, 0), (1, 0),
                   (-2, 2), (-1, 2), (0, 2), (1, 2), (2, 2),
                   (-2, 3), (0, 3), (2, 3),
                   (-2, 4), (-1, 4), (0, 4), (1, 4), (2, 4),
                   (-2, 5), (-1, 5), (0, 5), (1, 5), (2, 5)]:
        cv.px(87 + dx, 55 + dy, c("coolwhite", 5))

    # Twin Hanging Skull Lanterns (해골 등롱) under left & center-right eaves
    for lx in (11, 40):
        # Iron hook & chain
        cv.vline(lx, 38, 43, c("steel", 4))
        cv.hline(lx - 2, lx + 3, 43, c("ink", 0))
        # Dark contour halo + sculpted bone cranium
        cv.ellipse_fill(lx, 47, 4.0, 3.6, c("ink", 0))
        cv.ellipse_fill(lx, 46, 3.2, 2.5, c("cream", 5))
        cv.px(lx - 1, 44, c("white", 6))
        # Jawbone + teeth
        cv.rect(lx - 2, 48, lx + 3, 51, c("cream", 4))
        cv.px(lx - 1, 50, c("ink", 0))
        cv.px(lx + 1, 50, c("ink", 0))
        # Eerie glowing ghost-fire eyes & nasal cavity
        cv.rect(lx - 2, 46, lx, 48, c("ink", 0))
        cv.rect(lx + 1, 46, lx + 3, 48, c("ink", 0))
        cv.px(lx - 1, 46, c("teal", 5))
        cv.px(lx + 1, 46, c("teal", 5))
        cv.px(lx, 48, c("ink", 0))
        # Dark crimson tattered tassel below skull
        cv.vline(lx, 51, 54, c("maple", 3))

    # Forecourt Contraband Iron-Bound Chest & Sealed Black Urn (x=45..76, y=76..84)
    cv.outline_box(46, 76, 61, 84, fill=c("darkwood", 1), border=c("ink", 0), hi=c("steel", 3))
    cv.vline(50, 76, 84, c("steel", 4))
    cv.vline(56, 76, 84, c("steel", 4))
    cv.px(53, 79, c("teal", 4))  # cursed jade talisman seal
    # Sealed dark ceramic urn
    cv.ellipse_fill(69, 80, 4.0, 3.6, c("kuro", 2))
    cv.ellipse_fill(68, 79, 2.2, 2.0, c("kuro", 4))
    cv.hline(67, 72, 76, c("maple", 3))
    cv.px(69, 75, c("yellow", 4))

    return cv


def bx_mod(v: int) -> bool:
    return (v % 2) == 0


# ---------------------------------------------------------------------------
# 5. mu-w12-herb-drying-pavilion (6x6 = 96x96)
#    약왕곡 약초 건조 정자 공방(채반 위 오색 약재·호리병 간판)
# ---------------------------------------------------------------------------
def build_herb_drying_pavilion() -> Canvas:
    cv = Canvas(6, 6)  # 96 x 96

    # Rustic cut-stone & timber foundation platform (y=80..91)
    draw_stone_plinth(cv, 6, 80, 86, 91, stair_x0=36, stair_x1=56)

    # Moss-kissed Blue-Green & Cedar Apothecary Pavilion Roof (x=4..86, y=3..35)
    draw_wuxia_roof(cv, 4, 3, 86, 35, ramp="midori", ridge_ramp="kawara", finial_col="yellow", taper=10, lift=3, gable_w=14)
    # Wooden lotus/gourd finial at apex of pavilion roof
    cv.ellipse_fill(45, 3, 2.2, 2.0, c("yellow", 4))
    cv.px(45, 1, c("yellow", 5))

    # Giant Golden Bottle-Gourd Signboard (호리병 간판) hanging from carved bracket arm on right (x=78..94, y=28..56)
    cv.hline(74, 92, 29, c("darkwood", 3))
    cv.hline(74, 92, 30, c("cedar", 5))
    cv.vline(87, 30, 34, c("red", 4))
    # Upper bulb of gourd
    cv.ellipse_fill(87, 37, 3.4, 3.2, c("orange", 3))
    cv.ellipse_fill(86, 36, 2.0, 2.0, c("yellow", 5))
    # Waist tied with crimson silk cord
    cv.hline(84, 91, 40, c("red", 3))
    cv.px(91, 41, c("red", 4))
    cv.px(92, 42, c("red", 4))
    # Lower big bulb of gourd
    cv.ellipse_fill(87, 46, 5.2, 5.0, c("orange", 3))
    cv.ellipse_fill(86, 45, 3.6, 3.5, c("yellow", 4))
    cv.ellipse_fill(85, 44, 1.8, 1.8, c("yellow", 5))
    # Cork stopper & red tassel at bottom
    cv.rect(86, 33, 89, 35, c("aka", 3))
    cv.vline(87, 51, 55, c("red", 4))

    # Open Pavilion Interior & Back Apothecary Cabinet Wall (y=35..80)
    cv.rect(10, 35, 80, 80, c("darkwood", 1))
    # Floorwood pavilion deck
    cv.rect(10, 62, 80, 80, c("floorwood", 2))
    for fy in range(64, 80, 4):
        cv.hline(10, 80, fy, c("darkwood", 2))

    # Back Multi-Drawer Medicine Cabinet (백자약장, x=26..66, y=39..64)
    cv.outline_box(26, 39, 66, 64, fill=c("darkwood", 2), border=c("darkwood", 0))
    for dy in range(41, 62, 4):
        for dx in range(28, 64, 5):
            cv.rect(dx, dy, dx + 4, dy + 3, c("wood", 4))
            cv.px(dx + 1, dy + 1, c("cream", 5))  # tiny white herb label!
            cv.px(dx + 2, dy + 1, c("yellow", 4))  # brass pull

    # Left side of pavilion: Simmering Clay Herb Decoction Stove (약탕기 화로, x=14..25, y=49..65)
    cv.brick_course(14, 56, 24, 65, ramp="brick", base_i=3, mortar_i=1, hi_i=4, row_h=3, brick_w=5)
    cv.rect(17, 59, 21, 64, c("orange", 4))
    cv.px(19, 61, c("yellow", 5))
    # Clay medicine pot (약탕기)
    cv.ellipse_fill(19, 53, 3.5, 2.8, c("cha", 2))
    cv.px(18, 52, c("cha", 5))
    cv.hline(17, 22, 50, c("cream", 5))
    cv.px(19, 48, c("white", 5))

    # Hanging Drying Herb Bundles under front eave beam (처마 밑 건조 약초 다발)
    cv.hline(10, 80, 36, c("cedar", 4))
    herb_cols = [("foliage", 4), ("yellow", 4), ("moss", 4), ("red", 4), ("teal", 4), ("foliage", 5)]
    for i, hx in enumerate(range(17, 75, 9)):
        hr, hi = herb_cols[i % len(herb_cols)]
        cv.px(hx, 37, c("straw", 4))
        cv.vline(hx, 38, 43, c(hr, hi))
        cv.vline(hx - 1, 39, 42, c(hr, hi - 1))
        cv.vline(hx + 1, 39, 42, c(hr, hi - 2))

    # Pavilion Corner Timber Columns
    for px in (10, 77):
        draw_vermilion_pillar(cv, px, 35, 80, w=3, base=True)

    # --- Forecourt Bamboo Drying Racks with 6 Five-Color Herb Trays (채반 위 오색 약재, y=60..88) ---
    # Left & Right angled 3/4 trestle frames holding round woven bamboo winnowing trays (채반)
    trays = [
        # (cx, cy, herb_ramp, hi_idx, mid_idx)
        (21, 67, "red", 5, 3),       # 1. Crimson Goji / Cinnabar berries (구기자/주사)
        (37, 67, "yellow", 5, 3),    # 2. Golden Chrysanthemum / Turmeric (황금 국화)
        (53, 67, "foliage", 5, 3),   # 3. Emerald Jade-Mugwort leaves (청엽 약초)
        (21, 77, "cream", 6, 4),     # 4. Sliced White Ginseng / Poria (백삼/백복령)
        (37, 77, "pink", 5, 3),      # 5. Purple-Pink Ganoderma / Peony root (자색 영지/작약)
        (53, 77, "blue", 5, 3),      # 6. Indigo Snow-Lotus petals (청련화)
    ]
    # Bamboo trestle rails underneath trays
    cv.rect(13, 65, 62, 82, c("cedar", 2))
    cv.hline(13, 62, 65, c("straw", 4))
    cv.hline(13, 62, 74, c("straw", 4))
    cv.vline(14, 65, 85, c("cedar", 4))
    cv.vline(60, 65, 85, c("cedar", 4))

    for cx, cy, hr, hi_i, mid_i in trays:
        # Woven bamboo rim (채반 테두리)
        cv.ellipse_fill(cx, cy, 6.8, 4.4, c("straw", 1))
        cv.ellipse_fill(cx, cy, 5.8, 3.5, c("straw", 4))
        cv.ellipse_fill(cx, cy + 0.4, 4.8, 2.8, c("straw", 2))
        # Colorful heaped medicinal herbs inside tray!
        cv.ellipse_fill(cx, cy, 4.2, 2.4, c(hr, mid_i))
        for dx, dy in ((-2, -1), (0, -1), (2, 0), (-1, 1), (1, -1)):
            cv.px(cx + dx, cy + dy, c(hr, hi_i))
        cv.px(cx + 2, cy + 1, c(hr, max(1, mid_i - 1)))

    # Right Pavilion Deck: Stone Mortar & Pestle (돌 약절구 / 약연, x=66..75, y=69..78)
    cv.ellipse_fill(70, 75, 4.5, 3.2, c("stone", 2))
    cv.ellipse_fill(70, 73, 4.2, 2.5, c("stone", 4))
    cv.ellipse_fill(70, 73, 2.6, 1.4, c("foliage", 4))
    # Pestle stick angled up-right
    cv.px(71, 72, c("wood", 4))
    cv.px(72, 71, c("wood", 5))
    cv.px(73, 70, c("cedar", 5))

    return cv


# ---------------------------------------------------------------------------
# 6. mu-w12-river-ferry-dock (6x4 = 96x64)
#    강호 나루터 목조 선착장 & 삿갓 나룻배 계류대
# ---------------------------------------------------------------------------
def build_river_ferry_dock() -> Canvas:
    cv = Canvas(6, 4)  # 96 x 64

    # --- 1. Timber Jetty Pier (목조 선착장, x=4..54, y=8..54) ---
    # Heavy submerged/wet pilings with moss waterline + contact shadow
    for px in (7, 25, 47):
        cv.rect(px, 34, px + 5, 53, c("darkwood", 1))
        cv.vline(px + 1, 34, 48, c("wood", 3))
        # Damp moss band near waterline
        cv.rect(px, 47, px + 5, 50, c("moss", 2))
        cv.px(px + 1, 48, c("moss", 3))
        cv.hline(px, px + 5, 52, c("asphalt", 0))
    # Under-deck cross stringer beam
    cv.rect(6, 33, 52, 37, c("darkwood", 2))
    cv.hline(6, 52, 36, c("darkwood", 0))

    # 3/4 Top Plane of Transverse Wooden Pier Planks (x=5..53, y=14..34)
    cv.outline_box(5, 14, 53, 34, fill=c("cedar", 3), border=c("darkwood", 1))
    for bx in range(5, 53, 4):
        cv.vline(bx, 15, 33, c("darkwood", 2))
        shade = 4 if (bx // 4) % 2 == 0 else 3
        cv.rect(bx + 1, 15, min(52, bx + 4), 33, c("cedar", shade))
        cv.px(bx + 2, 16, c("cedar", 5))
        # Iron nail heads along top & bottom stringers
        cv.px(bx + 2, 17, c("darkwood", 1))
        cv.px(bx + 2, 31, c("darkwood", 1))
    # Front timber fascia thickness of deck
    cv.hline(5, 53, 33, c("wood", 2))
    cv.hline(5, 53, 34, c("darkwood", 0))

    # Mooring Bollard Posts (계류 말뚝) + Coiled Hemp Rope
    for bx in (8, 48):
        cv.rect(bx, 9, bx + 4, 18, c("wood", 3))
        cv.vline(bx + 1, 9, 18, c("cedar", 5))
        cv.hline(bx, bx + 4, 9, c("cedar", 6))
        cv.hline(bx - 1, bx + 5, 13, c("straw", 3))
        cv.hline(bx - 1, bx + 5, 14, c("straw", 2))

    # Tall Pier Lantern Post + Ferry Sign '渡' (나루터 등롱 기둥, x=15..24, y=2..26)
    cv.vline(17, 2, 24, c("darkwood", 2))
    cv.vline(18, 2, 24, c("cedar", 4))
    cv.hline(17, 25, 3, c("cedar", 5))
    draw_red_lantern(cv, 23, 4, size=2)
    # Small weathered wooden '渡' plaque on post
    cv.outline_box(13, 10, 20, 17, fill=c("wood", 4), border=c("darkwood", 1))
    cv.px(15, 12, c("ink", 0))
    cv.px(17, 12, c("ink", 0))
    cv.px(16, 13, c("ink", 0))
    cv.px(15, 14, c("ink", 0))
    cv.px(17, 14, c("ink", 0))

    # Cargo burlap sack & wooden water bucket on pier deck
    cv.ellipse_fill(34, 24, 4.2, 3.2, c("straw", 3))
    cv.ellipse_fill(33, 23, 2.5, 2.0, c("straw", 5))
    cv.hline(32, 36, 21, c("red", 3))
    # Bucket
    cv.ellipse_fill(41, 27, 2.8, 2.2, c("wood", 3))
    cv.ellipse_fill(41, 25, 2.5, 1.4, c("glass", 4))

    # --- 2. Moored Wuxia Bamboo-Canopy Sampan Skiff + Satgat Hat (삿갓 나룻배, x=42..93, y=22..58) ---
    # Mooring rope tying boat prow to right bollard
    for s in range(8):
        rx = 50 + s
        ry = 15 + (s * 14) // 8
        cv.px(rx, ry, c("straw", 4 if s % 2 == 0 else 2))

    # Curved 3/4 Wooden Sampan Hull (x=44..93, y=30..56)
    for y in range(32, 56):
        dy_mid = (y - 43) / 12.0
        half_w = int(round(24 * (1.0 - 0.38 * (dy_mid ** 2))))
        # Taper sharper toward upturned bow (left) and stern (right)
        skew = int(round((43 - y) * 0.25))
        cx_hull = 69 + skew
        lx = max(43, cx_hull - half_w)
        rx = min(93, cx_hull + half_w)
        for x in range(lx, rx):
            if y < 35 or x in (lx, lx + 1, rx - 1, rx - 2):
                # Gunwale rim
                cv.px(x, y, c("cedar", 5 if y < 34 else 3))
            elif y > 48:
                # Outer curved hull planks
                plank = (y % 3 == 0)
                cv.px(x, y, c("darkwood", 1) if plank else c("wood", 3 if x < 72 else 2))
            else:
                # Recessed interior boat floor & ribs
                rib = ((x - 46) % 7 == 0)
                cv.px(x, y, c("darkwood", 3) if rib else c("darkwood", 1))

    # Upturned prow tip (뱃머리, left x=41..47, y=28..36)
    for i in range(6):
        cv.rect(42 + i, 29 + i // 2, 45 + i, 33 + i // 2, c("cedar", 5 if i < 3 else 3))
        cv.px(42 + i, 33 + i // 2, c("darkwood", 1))

    # Woven Arched Bamboo Canopy (대나무 뜸/봉창, x=59..81, y=21..46)
    for y in range(21, 46):
        arch = abs(y - 33)
        inset = arch // 4
        lx, rx = 59 + inset, 81 - inset
        for x in range(lx, rx):
            weave = ((x + y) % 3 == 0)
            rib_x = ((x - 59) % 5 == 0)
            if x in (lx, rx - 1):
                col = c("cedar", 2)
            elif rib_x:
                col = c("cedar", 4)
            elif y < 29:
                col = c("straw", 5 if weave else 4)
            elif y < 38:
                col = c("straw", 4 if weave else 3)
            else:
                col = c("straw", 2 if weave else 1)
            cv.px(x, y, col)

    # Conical Woven Bamboo Rain Hat (삿갓, x=51, y=38) resting on bow bench!
    cv.rect(48, 37, 56, 43, c("wood", 4))  # bow thwart bench
    cv.ellipse_fill(52, 39, 5.2, 3.0, c("straw", 2))
    cv.ellipse_fill(52, 38, 4.2, 2.4, c("straw", 4))
    cv.ellipse_fill(52, 37, 2.4, 1.5, c("straw", 5))
    cv.px(52, 36, c("cedar", 3))  # pointed crown of satgat!

    # Long Wooden Sculling Oar (노) resting along stern gunwale (x=76..94, y=44..54)
    for s in range(17):
        ox = 77 + s
        oy = 42 + (s * 10) // 17
        cv.px(ox, oy, c("cedar", 5))
        cv.px(ox, oy + 1, c("wood", 2))
        if s >= 12:
            # Wide oar blade
            cv.px(ox + 1, oy, c("cedar", 4))
            cv.px(ox - 1, oy + 1, c("wood", 3))

    # Crisp opaque ground/water contact shadow under pier & boat
    cv.drop_shadow(7, 52, 52, 55)
    cv.drop_shadow(46, 55, 92, 58)

    return cv


# ---------------------------------------------------------------------------
# 7. mu-w12-spectator-stand-n (6x4 = 96x64)
#    비무대회 차양 귀빈 관람 단상(붉은 차양막·태사의·전투 북)
# ---------------------------------------------------------------------------
def build_spectator_stand_n() -> Canvas:
    cv = Canvas(6, 4)  # 96 x 64

    # Raised Stone & Timber Tournament Dais Platform (단상, x=6..90, y=42..59)
    draw_stone_plinth(cv, 6, 45, 90, 59, stair_x0=38, stair_x1=58)
    # Stage timber deck top plane (y=36..45)
    cv.outline_box(8, 36, 88, 46, fill=c("floorwood", 3), border=c("darkwood", 1))
    for fy in range(38, 45, 2):
        cv.hline(9, 87, fy, c("floorwood", 2))
    # Royal crimson brocade carpet runner down center & stairs
    cv.rect(40, 36, 56, 59, c("red", 2))
    cv.rect(42, 36, 54, 59, c("red", 3))
    cv.vline(41, 36, 59, c("yellow", 4))
    cv.vline(54, 36, 59, c("yellow", 4))

    # Front left & right carved dais balustrades
    draw_balustrade(cv, 8, 38, 39, 46, ramp="aka", rail_hi="yellow")
    draw_balustrade(cv, 58, 88, 39, 46, ramp="aka", rail_hi="yellow")

    # --- Grandmaster Taishi Armchair (태사의) & Judge's Table at Center (x=36..60, y=23..42) ---
    # Tall carved Taishi chair back with winged dragon scroll top
    cv.hline(42, 54, 23, c("darkwood", 3))
    cv.px(41, 22, c("yellow", 4))
    cv.px(54, 22, c("yellow", 4))
    cv.outline_box(43, 24, 53, 35, fill=c("darkwood", 2), border=c("darkwood", 0))
    # Golden tiger-brocade backrest cushion
    cv.rect(45, 26, 51, 33, c("yellow", 4))
    cv.px(47, 28, c("orange", 2))
    cv.px(49, 30, c("orange", 2))
    # Curved armrests
    cv.hline(41, 44, 31, c("wood", 4))
    cv.hline(52, 55, 31, c("wood", 4))

    # Long Carved Judge's Table in front of chair (x=35..61, y=33..42)
    cv.outline_box(35, 33, 61, 38, fill=c("aka", 3), border=c("darkwood", 0), hi=c("aka", 5))
    cv.vline(37, 38, 43, c("darkwood", 1))
    cv.vline(59, 38, 43, c("darkwood", 1))
    cv.hline(38, 59, 39, c("yellow", 4))  # embroidered table apron
    # Props on judge table: Jade teapot, golden champion command tally (맹주령), incense burner
    cv.rect(39, 31, 42, 34, c("teal", 4))
    cv.rect(47, 30, 50, 34, c("yellow", 5))  # bronze incense burner
    cv.px(48, 28, c("white", 5))
    cv.rect(54, 32, 58, 34, c("cream", 5))  # martial scroll

    # --- Left Flank: Massive Crimson Tournament War Drum (전투 북, x=13..30, y=25..43) ---
    # Carved cross-frame drum stand
    cv.vline(16, 36, 43, c("darkwood", 2))
    cv.vline(26, 36, 43, c("darkwood", 2))
    cv.hline(15, 28, 40, c("aka", 3))
    # Barrel drum body (red lacquer + brass tack studs)
    cv.ellipse_fill(21, 33, 6.5, 5.5, c("red", 2))
    cv.ellipse_fill(20, 32, 5.2, 4.5, c("red", 4))
    # Tilted 3/4 taut cream cowhide drumhead facing front-right + crimson swirl
    cv.ellipse_fill(23, 33, 4.5, 4.8, c("straw", 3))
    cv.ellipse_fill(23, 33, 3.6, 3.8, c("cream", 5))
    cv.px(23, 33, c("red", 3))
    cv.px(22, 32, c("red", 4))
    cv.px(24, 34, c("red", 4))
    # Brass rivets along rim + wooden drum mallet
    for ry in (30, 33, 36):
        cv.px(17, ry, c("yellow", 4))
    cv.hline(26, 31, 36, c("cedar", 5))
    cv.px(31, 36, c("white", 6))

    # --- Right Flank: Ceremonial Bronze Gong & Martial Weapon Banner Stand (x=66..83, y=24..43) ---
    cv.vline(68, 25, 43, c("darkwood", 2))
    cv.vline(79, 25, 43, c("darkwood", 2))
    cv.hline(67, 81, 25, c("aka", 4))
    # Gleaming Golden Bronze Gong (징)
    cv.ellipse_fill(74, 33, 4.5, 4.5, c("orange", 2))
    cv.ellipse_fill(74, 33, 3.5, 3.5, c("yellow", 4))
    cv.ellipse_fill(73, 32, 1.5, 1.5, c("yellow", 5))
    cv.px(74, 33, c("orange", 3))

    # --- Canopy Support Posts & Pitched Crimson-Gold Silk Canopy (붉은 차양막, y=3..24) ---
    for px in (10, 84):
        draw_vermilion_pillar(cv, px, 18, 40, w=2, base=False)
    for px in (16, 78):
        cv.vline(px, 16, 36, c("darkwood", 1))

    # Sloped 3/4 Pitched Crimson Cloth Canopy Roof (x=6..90, y=3..20)
    for y in range(4, 19):
        prog = (y - 4) / 14.0
        inset = int(round(8 * (1.0 - prog)))
        lx, rx = 6 + inset, 90 - inset
        for x in range(lx, rx):
            panel = ((x - lx) % 10)
            if y in (4, 5):
                col = c("yellow", 5 if y == 4 else 3)
            elif panel == 0:
                col = c("aka", 2)
            elif prog < 0.45:
                col = c("red", 4 if panel < 6 else 3)
            else:
                col = c("red", 3 if panel < 5 else 2)
            cv.px(x, y, col)
    # Gold ridge finials & corner martial pennants
    cv.px(48, 2, c("yellow", 5))
    cv.hline(46, 50, 3, c("yellow", 4))
    # Scalloped Crimson & Gold Valance with Tassels (금술 휘장, y=19..24)
    cv.hline(6, 90, 19, c("yellow", 4))
    for x in range(6, 90):
        scallop = 22 + (1 if ((x // 4) % 2 == 0) else 0)
        cv.vline(x, 20, scallop, c("red", 3 if (x % 4) else 1))
        if x % 4 == 2:
            cv.px(x, scallop, c("yellow", 5))
            cv.px(x, scallop + 1, c("yellow", 3))

    return cv


# ---------------------------------------------------------------------------
# 8. mu-w12-tea-stall-canopy (4x3 = 64x48)
#    강호 고갯길 차막 노점(갈대 차양·대나무 평상·주전자 화로)
# ---------------------------------------------------------------------------
def build_tea_stall_canopy() -> Canvas:
    cv = Canvas(4, 3)  # 64 x 48

    # Ground contact shadows first/last via drop_shadow at end
    # Bamboo corner poles supporting slanted reed awning
    for px in (6, 46):
        cv.vline(px, 14, 43, c("moss", 2))
        cv.vline(px + 1, 14, 43, c("straw", 4))
        for ky in range(18, 42, 6):
            cv.hline(px, px + 2, ky, c("moss", 1))

    # Rear Tea Counter & Water Jars (x=9..29, y=22..36)
    cv.outline_box(9, 24, 29, 36, fill=c("wood", 3), border=c("darkwood", 1), hi=c("cedar", 5))
    for bx in range(12, 28, 4):
        cv.vline(bx, 26, 35, c("darkwood", 2))
    # Stacked celadon bowls & bamboo tea caddy on counter
    cv.rect(12, 21, 16, 24, c("teal", 4))
    cv.hline(12, 16, 21, c("white", 6))
    cv.rect(18, 20, 22, 24, c("cedar", 4))
    cv.rect(24, 22, 27, 24, c("teal", 5))

    # Foreground Low Slatted Bamboo Platform Bench (대나무 평상, x=7..33, y=31..44)
    cv.outline_box(7, 31, 33, 40, fill=c("straw", 4), border=c("cedar", 1))
    for sx in range(9, 32, 3):
        cv.vline(sx, 32, 39, c("moss", 3))
        cv.px(sx + 1, 32, c("straw", 5))
    # Platform legs
    for lx in (8, 20, 30):
        cv.rect(lx, 40, lx + 2, 44, c("wood", 2))
    # Tea tray with teapot, 2 cups, & plate of steamed white mantou buns on bamboo bench!
    cv.rect(13, 33, 24, 38, c("darkwood", 2))
    cv.rect(14, 33, 17, 36, c("cha", 4))  # clay teapot
    cv.px(19, 35, c("teal", 5))
    cv.px(21, 35, c("teal", 5))
    # Plate of white mantou buns
    cv.ellipse_fill(28, 35, 2.8, 1.8, c("white", 4))
    cv.px(27, 34, c("white", 6))
    cv.px(29, 34, c("white", 6))

    # --- Right Side: Clay Charcoal Brazier & Boiling Kettle (주전자 화로, x=35..46, y=25..44) ---
    # Glowing terracotta stove
    cv.ellipse_fill(40, 39, 5.2, 4.2, c("brick", 2))
    cv.ellipse_fill(40, 37, 4.8, 3.5, c("brick", 4))
    cv.hline(36, 45, 35, c("stone", 3))
    # Glowing charcoal firebox opening
    cv.rect(38, 39, 43, 42, c("ink", 0))
    cv.rect(39, 40, 42, 42, c("orange", 4))
    cv.px(40, 40, c("yellow", 5))
    # Iron/bronze Kettle on top of brazier + steam wisps
    cv.ellipse_fill(40, 33, 3.6, 2.6, c("steel", 2))
    cv.ellipse_fill(39, 32, 2.2, 1.6, c("steel", 4))
    cv.hline(38, 43, 29, c("steel", 3))  # handle arch
    cv.vline(38, 29, 32, c("steel", 3))
    cv.vline(42, 29, 32, c("steel", 3))
    cv.px(44, 32, c("steel", 4))  # spout
    cv.px(45, 31, c("steel", 5))
    # Steam wisps
    cv.px(46, 29, c("white", 5))
    cv.px(47, 27, c("white", 6))

    # --- Slanted Woven Reed Thatch Canopy (갈대 차양, x=3..50, y=3..20) ---
    for y in range(3, 19):
        prog = (y - 3) / 15.0
        inset = int(round(5 * (1.0 - prog)))
        lx, rx = 3 + inset, 50 - inset
        for x in range(lx, rx):
            reed = (x - lx) % 3
            band = (y in (7, 13))
            if band:
                # Bamboo cross-pole lashed with cord
                col = c("moss", 3 if (x % 5) else 1)
            elif reed == 0:
                col = c("straw", 2)
            elif prog < 0.45:
                col = c("straw", 5 if reed == 1 else 4)
            else:
                col = c("straw", 4 if reed == 1 else 3)
            cv.px(x, y, col)
    # Ragged natural reed fringe along front eave (y=19..21)
    for x in range(3, 50):
        fh = 1 + ((x * 5) % 3)
        cv.vline(x, 19, 19 + fh, c("straw", 3 if x % 2 == 0 else 1))

    # Projecting Bamboo Pole & Fluttering '茶' Tea Pennant (차막 깃발, x=48..61, y=5..28)
    cv.hline(47, 61, 6, c("straw", 4))
    cv.vline(49, 6, 16, c("moss", 3))
    for by in range(7, 26):
        rx_b = 60 - (1 if by > 22 and (by % 2 == 0) else 0)
        for bx in range(51, rx_b):
            bdr = bx in (51, rx_b - 1) or by in (7, 25)
            cv.px(bx, by, c("teal", 2) if bdr else c("cream", 5))
    # Crisp pixel '茶' character on tea banner
    for dx, dy in [(-2, -4), (0, -4), (2, -4), (-3, -3), (-2, -3), (-1, -3), (0, -3), (1, -3), (2, -3),
                   (0, -1), (-1, 0), (1, 0), (-2, 1), (2, 1),
                   (0, 1), (-1, 2), (0, 2), (1, 2), (0, 3), (-2, 3), (2, 3)]:
        cv.px(55 + dx, 16 + dy, c("ink", 1))

    cv.drop_shadow(7, 43, 48, 46)
    return cv


# ---------------------------------------------------------------------------
# 9. mu-w12-diviner-stall (3x3 = 48x48)
#    강호 산명가 점술 좌판(팔괘 깃발·산통·서안)
# ---------------------------------------------------------------------------
def build_diviner_stall() -> Canvas:
    cv = Canvas(3, 3)  # 48 x 48

    # Scholar's folding stool behind desk (x=14..24, y=19..27)
    cv.rect(14, 19, 24, 22, c("straw", 4))
    cv.hline(14, 24, 19, c("cedar", 5))
    cv.vline(15, 22, 26, c("darkwood", 2))
    cv.vline(22, 22, 26, c("darkwood", 2))

    # --- Fortune-Teller's Desk (서안, x=3..35, y=24..43) ---
    # 3/4 Top Plane of Desk (y=24..33)
    cv.outline_box(3, 24, 35, 33, fill=c("wood", 3), border=c("darkwood", 0), hi=c("cedar", 5))
    # Front Carved Legs
    cv.rect(4, 33, 7, 43, c("darkwood", 1))
    cv.vline(5, 33, 43, c("wood", 3))
    cv.rect(31, 33, 34, 43, c("darkwood", 1))
    cv.vline(32, 33, 43, c("wood", 3))

    # Mystic Indigo & Gold Embroidered Front Table Cloth (점술보, x=8..30, y=31..42)
    cv.outline_box(8, 31, 30, 42, fill=c("navy", 2), border=c("yellow", 4))
    # Mini golden Yin-Yang / Trigram emblem on front cloth
    cv.ellipse_fill(19, 36, 3.2, 3.2, c("yellow", 4))
    cv.px(18, 35, c("white", 6))
    cv.px(19, 35, c("white", 6))
    cv.px(18, 36, c("white", 6))
    cv.px(19, 37, c("ink", 0))
    cv.px(20, 36, c("ink", 0))
    cv.px(20, 37, c("ink", 0))

    # --- Props on Desk Top Plane ---
    # 1. Bamboo Divination Cylinder bristling with red-tipped sticks (산통, x=6..12, y=18..29)
    for sx, sy in ((7, 18), (8, 17), (9, 18), (10, 17), (11, 19)):
        cv.vline(sx, sy, 23, c("straw", 5))
        cv.px(sx, sy, c("red", 4))
    cv.outline_box(6, 22, 12, 29, fill=c("cedar", 4), border=c("darkwood", 1))
    cv.vline(8, 23, 28, c("straw", 5))

    # 2. Brass Bagua Compass (나경) + 3 Copper Coins (엽전) in center
    cv.ellipse_fill(18, 28, 3.2, 2.2, c("yellow", 4))
    cv.px(18, 28, c("red", 3))
    cv.px(14, 30, c("yellow", 5))
    cv.px(22, 30, c("yellow", 5))
    cv.px(24, 29, c("yellow", 4))

    # 3. Thread-Bound Almanac Book (역서) & Inkstone/Brush on right of desk
    cv.outline_box(25, 25, 33, 30, fill=c("cream", 5), border=c("blue", 2))
    cv.vline(29, 25, 30, c("ink", 1))
    cv.px(27, 27, c("ink", 1))
    cv.px(31, 27, c("ink", 1))

    # --- Tall Bamboo Pole & Vertical Bagua Diviner Banner (팔괘 깃발, x=33..46, y=2..43) ---
    cv.vline(35, 2, 43, c("moss", 2))
    cv.vline(36, 2, 43, c("straw", 4))
    cv.hline(34, 46, 4, c("cedar", 5))
    cv.px(35, 1, c("yellow", 4))

    # Vertical cloth banner (x=37..46, y=5..36) + twin streamer tails (y=36..41)
    cv.outline_box(37, 5, 46, 36, fill=c("cream", 5), border=c("navy", 2))
    # Bagua Yin-Yang circle at top of banner (y=7..15)
    cv.ellipse_fill(41, 11, 3.2, 3.2, c("ink", 0))
    cv.px(40, 10, c("white", 6))
    cv.px(41, 10, c("white", 6))
    cv.px(40, 11, c("white", 6))
    cv.px(42, 12, c("yellow", 4))
    # 4 Crisp vertical calligraphy glyphs ('鐵口直斷' / '算命') down banner
    for gy in (17, 22, 27, 31):
        cv.hline(39, 44, gy, c("ink", 0))
        cv.vline(41, gy, gy + 3, c("ink", 0))
        cv.px(39, gy + 2, c("aka", 2))
        cv.px(43, gy + 2, c("ink", 1))
    # Twin fluttering tails
    cv.rect(37, 36, 40, 41, c("navy", 2))
    cv.rect(43, 36, 46, 41, c("navy", 2))

    cv.drop_shadow(5, 43, 39, 45)
    return cv


# ---------------------------------------------------------------------------
# 10. mu-w12-weapon-rack-outdoor (4x2 = 64x32)
#     연무장 야외 십팔반병기 거치대(언월도·장창·철퇴·보검)
# ---------------------------------------------------------------------------
def build_weapon_rack_outdoor() -> Canvas:
    cv = Canvas(4, 2)  # 64 x 32

    # Heavy Timber Rack Shoe-Feet & Uprights (거치대 다리와 기둥)
    for fx in (7, 51):
        # 3/4 flared timber foot block + carved stone weight
        cv.outline_box(fx, 24, fx + 7, 29, fill=c("wood", 3), border=c("darkwood", 0), hi=c("cedar", 5))
        # Upright post
        cv.rect(fx + 2, 10, fx + 5, 25, c("darkwood", 2))
        cv.vline(fx + 3, 10, 25, c("wood", 4))
        cv.hline(fx + 1, fx + 6, 10, c("cedar", 5))

    # Lower slotted weapon butt trough & upper notched crossbar (3/4 visible top edges!)
    cv.outline_box(8, 22, 57, 26, fill=c("wood", 3), border=c("darkwood", 0), hi=c("cedar", 5))
    cv.outline_box(8, 13, 57, 16, fill=c("wood", 4), border=c("darkwood", 1), hi=c("cedar", 6))

    # --- Iconic Eighteen Arms of Wuxia (십팔반병기) arrayed across the rack ---

    # 1. Green Dragon Crescent Blade (청룡언월도, x=14..19, y=1..27)
    cv.vline(16, 10, 27, c("aka", 3))
    cv.vline(17, 10, 27, c("aka", 5))
    cv.px(16, 27, c("yellow", 4))  # brass butt spike
    # Golden dragon-mouth blade collar
    cv.rect(15, 9, 19, 11, c("yellow", 4))
    cv.px(16, 9, c("yellow", 5))
    # Sweeping curved crescent steel blade (y=1..9)
    for by, bx0, bx1 in ((8, 15, 19), (7, 15, 20), (6, 15, 21), (5, 16, 21), (4, 16, 21), (3, 15, 20), (2, 14, 19), (1, 14, 17)):
        cv.hline(bx0, bx1, by, c("steel", 4))
        cv.px(bx1 - 1, by, c("steel", 6))  # razor edge gleam!
        cv.px(bx0, by, c("steel", 2))

    # 2. Red-Tasseled Long Spear (홍영장창, x=24..26, y=1..27)
    cv.vline(25, 8, 27, c("cedar", 5))
    cv.vline(26, 8, 27, c("wood", 2))
    # Bright crimson horsehair tassel
    cv.rect(24, 7, 28, 10, c("red", 4))
    cv.px(23, 9, c("red", 3))
    cv.px(28, 9, c("red", 5))
    # Diamond steel spearhead
    cv.vline(25, 1, 7, c("steel", 6))
    cv.vline(26, 2, 7, c("steel", 3))
    cv.px(24, 5, c("steel", 5))
    cv.px(27, 5, c("steel", 2))

    # 3. Spiked Wolf-Teeth Iron Mace / Club (철퇴·낭아봉, x=32..36, y=3..27)
    cv.vline(34, 12, 27, c("darkwood", 3))
    cv.vline(35, 12, 27, c("wood", 4))
    cv.hline(33, 37, 12, c("yellow", 4))
    # Heavy spiked iron head
    cv.rect(33, 4, 37, 12, c("steel", 2))
    cv.vline(34, 4, 12, c("steel", 4))
    for sy in (5, 7, 9, 11):
        cv.px(32, sy, c("steel", 5))
        cv.px(37, sy, c("steel", 3))
    cv.px(34, 3, c("steel", 6))

    # 4. Crescent-Moon Ji Halberd (방천화극, x=41..46, y=2..27)
    cv.vline(42, 9, 27, c("aka", 4))
    cv.vline(43, 9, 27, c("darkwood", 2))
    cv.vline(42, 2, 9, c("steel", 6))  # central spear tip
    # Side crescent moon blade + red ribbon
    cv.px(44, 5, c("steel", 5))
    cv.vline(45, 6, 10, c("steel", 6))
    cv.px(44, 10, c("steel", 4))
    cv.px(43, 7, c("yellow", 4))
    cv.px(41, 9, c("red", 4))

    # 5. Jade-Scabbard Treasured Jian Sword (보검, x=49..53, y=5..27)
    cv.vline(50, 11, 27, c("teal", 3))
    cv.vline(51, 11, 27, c("teal", 2))
    # Gold fittings along jade scabbard
    for gy in (12, 18, 25):
        cv.hline(50, 52, gy, c("yellow", 4))
    # Gold cross-guard, wrapped hilt, pommel & red sword tassel
    cv.hline(48, 54, 10, c("yellow", 5))
    cv.vline(50, 6, 10, c("aka", 4))
    cv.hline(49, 52, 5, c("yellow", 5))
    cv.vline(53, 6, 11, c("red", 4))

    cv.drop_shadow(8, 28, 59, 30)
    return cv


# ---------------------------------------------------------------------------
# 11. mu-w12-wine-jar-pyramid (3x2 = 48x32)
#     주루 앞 붉은 봉인 소흥주 술독 적재 더미
# ---------------------------------------------------------------------------
def build_wine_jar_pyramid() -> Canvas:
    cv = Canvas(3, 2)  # 48 x 32

    # Low Slotted Wooden Tavern Pallet / Skid Base (목재 깔판, x=4..44, y=24..29)
    cv.outline_box(4, 24, 44, 29, fill=c("wood", 3), border=c("darkwood", 1), hi=c("cedar", 5))
    for sx in range(8, 42, 5):
        cv.vline(sx, 25, 28, c("darkwood", 2))

    # Rear/Upper Stacked Tier First (for natural occlusion or bottom-up? Wait: in 3/4 view,
    # lower-y upper jars sit ON TOP of back shoulders, while front-bottom jars overlap in front!)
    # Back-row shoulder jar peeks
    draw_wine_jar(cv, 15, 18, r=6, label=False)
    draw_wine_jar(cv, 29, 18, r=6, label=False)

    # Bottom Front Row of 3 Plump Shaoxing Wine Jars (x=11, 23, 35, cy=21)
    draw_wine_jar(cv, 11, 21, r=6, label=True)
    draw_wine_jar(cv, 23, 22, r=6, label=True)
    draw_wine_jar(cv, 35, 21, r=6, label=True)

    # Upper Pyramid Tier: 2 Sealed Wine Jars nestled cleanly on top saddles (cy=11)
    draw_wine_jar(cv, 17, 11, r=5, label=True)
    draw_wine_jar(cv, 29, 11, r=5, label=True)

    # Small unsealed stoneware pouring jug & porcelain bowl at front-right corner (x=39..45, y=21..28)
    cv.ellipse_fill(42, 25, 3.0, 2.8, c("stone", 4))
    cv.ellipse_fill(41, 24, 1.6, 1.4, c("white", 5))
    cv.hline(40, 44, 22, c("blue", 3))

    cv.drop_shadow(5, 29, 46, 31)
    return cv


# ---------------------------------------------------------------------------
# 12. mu-w12-horse-tethering-post (4x2 = 64x32)
#     객잔 앞 협객 준마 마구 여물통과 말뚝
# ---------------------------------------------------------------------------
def build_horse_tethering_post() -> Canvas:
    cv = Canvas(4, 2)  # 64 x 32

    # --- 1. Background Wooden Hitching Rail (말 매는 가로대, x=6..45, y=5..25) ---
    for px in (7, 41):
        cv.rect(px, 6, px + 4, 25, c("darkwood", 2))
        cv.vline(px + 1, 6, 25, c("wood", 4))
        cv.hline(px, px + 4, 5, c("cedar", 5))
    # Sturdy horizontal hitching pole
    cv.rect(6, 9, 46, 12, c("cedar", 4))
    cv.hline(6, 46, 9, c("cedar", 6))
    cv.hline(6, 46, 11, c("wood", 2))

    # Wuxia Knight's Leather Saddle & Stirrup draped over hitching rail (협객 마구 안장, x=30..40, y=7..18)
    # Crimson saddle cloth underneath
    cv.rect(29, 8, 40, 16, c("red", 3))
    cv.hline(29, 40, 15, c("yellow", 4))
    # Sculpted leather saddle with pommel & cantle
    cv.rect(31, 7, 39, 14, c("cha", 3))
    cv.rect(30, 6, 33, 10, c("cha", 5))  # raised pommel
    cv.rect(37, 6, 40, 10, c("cha", 4))  # cantle
    # Hanging leather strap + iron stirrup (등자)
    cv.vline(35, 13, 18, c("darkwood", 1))
    cv.outline_box(34, 17, 37, 20, fill=c("ink", 0), border=c("steel", 5))

    # --- 2. Heavy Hollowed Timber Feed & Water Trough (여물통, x=5..36, y=15..28) ---
    # Trough cross-legs
    for lx in (7, 31):
        cv.rect(lx, 24, lx + 4, 29, c("darkwood", 1))
        cv.vline(lx + 1, 24, 28, c("wood", 3))
    # Outer 3/4 wooden trough box
    cv.outline_box(5, 15, 36, 25, fill=c("wood", 3), border=c("darkwood", 0), hi=c("cedar", 5))
    cv.hline(6, 35, 21, c("darkwood", 2))  # iron/wood band

    # Partitioned 3/4 Top Plane of Trough (y=16..20):
    # Left compartment (x=7..21): Golden chopped fodder hay & oats (여물 건초)!
    cv.rect(7, 16, 21, 20, c("straw", 3))
    for hx, hy, hi in ((8, 15, 5), (10, 16, 5), (12, 15, 4), (14, 17, 5), (16, 15, 5), (18, 16, 4), (11, 18, 2), (17, 18, 2)):
        cv.rect(hx, hy, hx + 2, hy + 2, c("straw", hi))
    # Divider plank
    cv.vline(21, 15, 21, c("cedar", 5))
    # Right compartment (x=22..34): Cool clear drinking water with sky reflection!
    cv.rect(22, 16, 34, 20, c("glass", 3))
    cv.hline(23, 33, 17, c("glass", 5))
    cv.hline(25, 30, 18, c("glass", 6))

    # --- 3. Carved Stone Lion-Cap Hitching Post & Coiled Rope (석조 계마주 말뚝, x=48..56, y=4..29) ---
    # Stone plinth base
    cv.outline_box(47, 25, 56, 29, fill=c("stone", 3), border=c("pavement", 0), hi=c("stone", 5))
    # Square carved granite post shaft
    cv.rect(49, 9, 54, 25, c("stone", 3))
    cv.vline(50, 9, 25, c("stone", 5))
    cv.vline(53, 9, 25, c("pavement", 1))
    # Sculpted guardian lion / lotus finial cap on top of hitching post (y=3..9)
    cv.hline(48, 55, 8, c("stone", 5))
    cv.ellipse_fill(51, 5, 2.6, 2.5, c("stone", 4))
    cv.px(50, 4, c("stone", 6))
    cv.px(52, 5, c("pavement", 1))
    # Iron tethering ring + coiled hemp lead rope (고삐 밧줄)
    cv.px(48, 13, c("steel", 5))
    cv.px(48, 14, c("steel", 3))
    for s in range(7):
        cv.px(44 + s // 2, 12 + s, c("straw", 4 if s % 2 == 0 else 2))
    # Coiled rope loop on post
    cv.hline(49, 54, 14, c("straw", 4))
    cv.hline(49, 54, 15, c("straw", 2))

    # Wooden Water Bucket beside hitching post (물양동이, x=56..62, y=21..28)
    cv.outline_box(56, 22, 62, 28, fill=c("wood", 3), border=c("darkwood", 1))
    cv.hline(56, 62, 25, c("steel", 3))
    cv.hline(57, 61, 22, c("glass", 5))
    cv.hline(57, 61, 20, c("steel", 4))  # bucket wire handle
    cv.px(56, 21, c("steel", 3))
    cv.px(61, 21, c("steel", 3))

    cv.drop_shadow(6, 28, 63, 30)
    return cv


# ---------------------------------------------------------------------------
# Entry Point & Verification
# ---------------------------------------------------------------------------

def build_all() -> list[dict]:
    return [
        {
            "id": "mu-w12-escort-bureau",
            "name": "용문표국 본채 대문",
            "type": "building",
            "w": 8,
            "h": 7,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "escort", "gatehouse", "building"],
            "description": "용문표국 본채 대문·망루·청기와 겹처마·표기 깃발·백회벽과 주칠 기둥",
            "canvas": build_escort_bureau(),
        },
        {
            "id": "mu-w12-grand-inn-2f",
            "name": "용문객잔 이층 대주루",
            "type": "building",
            "w": 8,
            "h": 8,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "inn", "tavern", "building"],
            "description": "용문객잔 이층 목조 대주루(2층 난간 홍등·청기와 용마루·1층 열린 주방/술독)",
            "canvas": build_grand_inn_2f(),
        },
        {
            "id": "mu-w12-courtesan-pavilion",
            "name": "취홍루 강남 화방 기루",
            "type": "building",
            "w": 7,
            "h": 7,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "pavilion", "jiangnan", "building"],
            "description": "취홍루 강남 수변 화방 기루(분홍 비단 휘장·조각 난간·유리기와)",
            "canvas": build_courtesan_pavilion(),
        },
        {
            "id": "mu-w12-black-market-den",
            "name": "귀시 암시장 비밀 전당포",
            "type": "building",
            "w": 6,
            "h": 6,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "black-market", "pawnshop", "building"],
            "description": "귀시 암시장 비밀 전당포(검푸른 기와·해골 등롱·철창 창구)",
            "canvas": build_black_market_den(),
        },
        {
            "id": "mu-w12-herb-drying-pavilion",
            "name": "약왕곡 약초 건조 정자 공방",
            "type": "building",
            "w": 6,
            "h": 6,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "apothecary", "herbs", "building"],
            "description": "약왕곡 약초 건조 정자 공방(채반 위 오색 약재·호리병 간판)",
            "canvas": build_herb_drying_pavilion(),
        },
        {
            "id": "mu-w12-river-ferry-dock",
            "name": "강호 나루터 목조 선착장",
            "type": "structure",
            "w": 6,
            "h": 4,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "dock", "ferry", "boat", "structure"],
            "description": "강호 나루터 목조 선착장 & 삿갓 나룻배 계류대",
            "canvas": build_river_ferry_dock(),
        },
        {
            "id": "mu-w12-spectator-stand-n",
            "name": "비무대회 귀빈 관람 단상",
            "type": "structure",
            "w": 6,
            "h": 4,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "tournament", "stand", "dais", "structure"],
            "description": "비무대회 차양 귀빈 관람 단상(붉은 차양막·태사의·전투 북)",
            "canvas": build_spectator_stand_n(),
        },
        {
            "id": "mu-w12-tea-stall-canopy",
            "name": "강호 고갯길 차막 노점",
            "type": "prop",
            "w": 4,
            "h": 3,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "tea-stall", "market", "prop"],
            "description": "강호 고갯길 차막 노점(갈대 차양·대나무 평상·주전자 화로)",
            "canvas": build_tea_stall_canopy(),
        },
        {
            "id": "mu-w12-diviner-stall",
            "name": "강호 산명가 점술 좌판",
            "type": "prop",
            "w": 3,
            "h": 3,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "diviner", "bagua", "stall", "prop"],
            "description": "강호 산명가 점술 좌판(팔괘 깃발·산통·서안)",
            "canvas": build_diviner_stall(),
        },
        {
            "id": "mu-w12-weapon-rack-outdoor",
            "name": "연무장 야외 십팔반병기 거치대",
            "type": "prop",
            "w": 4,
            "h": 2,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "weapons", "rack", "prop"],
            "description": "연무장 야외 십팔반병기 거치대(언월도·장창·철퇴·보검)",
            "canvas": build_weapon_rack_outdoor(),
        },
        {
            "id": "mu-w12-wine-jar-pyramid",
            "name": "소흥주 붉은 봉인 술독 더미",
            "type": "prop",
            "w": 3,
            "h": 2,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "wine", "jars", "tavern", "prop"],
            "description": "주루 앞 붉은 봉인 소흥주 술독 적재 더미",
            "canvas": build_wine_jar_pyramid(),
        },
        {
            "id": "mu-w12-horse-tethering-post",
            "name": "객잔 앞 여물통과 말뚝",
            "type": "prop",
            "w": 4,
            "h": 2,
            "passage": "blocked",
            "tags": ["murim", "wuxia", "horse", "trough", "post", "prop"],
            "description": "객잔 앞 협객 준마 마구 여물통과 말뚝",
            "canvas": build_horse_tethering_post(),
        },
    ]


def render_contact_sheet(items: list[dict], out_path: Path, scale: int = 3) -> None:
    """Render a clean 3x nearest-neighbor contact sheet for visual inspection."""
    from PIL import Image, ImageDraw

    pad = 16
    cols = 3
    cell_w = max(it["w"] * 16 * scale for it in items) + pad * 2
    rows_h = []
    for r in range(0, len(items), cols):
        row_items = items[r : r + cols]
        rows_h.append(max(it["h"] * 16 * scale for it in row_items) + 32)

    sheet = Image.new("RGBA", (cols * cell_w + pad, sum(rows_h) + pad), (34, 32, 46, 255))
    draw = ImageDraw.Draw(sheet)

    y_cur = pad // 2
    for r in range(0, len(items), cols):
        rh = rows_h[r // cols]
        for ci, it in enumerate(items[r : r + cols]):
            im = it["canvas"].im
            sw, sh = im.width * scale, im.height * scale
            scaled = im.resize((sw, sh), Image.Resampling.NEAREST)
            x0 = pad // 2 + ci * cell_w + (cell_w - sw) // 2
            y0 = y_cur + (rh - 20 - sh) // 2
            # Subtle checkerboard behind sprite to inspect silhouette & binary alpha
            for cy in range(0, sh, 8):
                for cx in range(0, sw, 8):
                    chk = (48, 46, 62, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (40, 38, 52, 255)
                    draw.rectangle([x0 + cx, y0 + cy, x0 + min(sw, cx + 8) - 1, y0 + min(sh, cy + 8) - 1], fill=chk)
            sheet.alpha_composite(scaled, (x0, y0))
            draw.text((pad // 2 + ci * cell_w + 8, y_cur + rh - 18), f"{it['id']} ({it['w']}x{it['h']})", fill=(230, 226, 210, 255))
        y_cur += rh

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"[w01] Saved 3x contact sheet -> {out_path}")


if __name__ == "__main__":
    built = build_all()
    verify_and_publish("w01", "murim-wuxia", built)
    render_contact_sheet(built, Path("/tmp/preview_w01.png"), scale=3)
