#!/usr/bin/env python3
"""Worker W06 — `beodeul_city` Capital Plaza Monuments, Fountains & Civic Landmarks (18 sprites).

Generates 18 crisp 3/4 top-down outdoor pixel-art sprites locked to `fable-city.json`
into `tiledata/fantasy-ogv2-280/track2-beodeul-outdoor/pieces/` and writes `meta_w06.json`.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from fantasy_craft import (  # noqa: E402
    TRANSPARENT,
    Canvas,
    Color,
    h2d,
    load_ramps,
    save_and_verify,
    validate_worker_meta,
)

ROOT = SCRIPT_DIR.parents[2]
OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-280" / "track2-beodeul-outdoor"
PIECES_DIR = OUT_DIR / "pieces"
META_PATH = OUT_DIR / "meta_w06.json"

FORBIDDEN_BEODEUL_EXTRA = (
    "물이 솟는 돌 샘",
    "봉인 제단",
    "쪽지",
    "기록부",
    "장부",
)


# ---------------------------------------------------------------------------
# Shared Craftsmanship Helpers (3/4 Stone Masonry, Water, Foliage, Lanterns)
# ---------------------------------------------------------------------------

def draw_ashlar_plinth(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    ramp: str = "stone",
    *,
    top_accent: str = "cream",
    seed: int = 11,
) -> None:
    """Carved 3/4 stone plinth with sunlit top bevel, mortar joints, and native dark contour."""
    cv.box34(x0, y0, w, top_h, front_h, ramp, seed=seed, grain="stone", bevel=True)
    # Warm sunlit top-left stone highlight
    if w >= 6 and top_h >= 2:
        cv.hline(x0 + 1, x0 + w // 2, y0 + 1, cv.c(top_accent, 5))
    # Crisp base moulding groove if tall enough
    bot_y = y0 + top_h + front_h - 1
    if front_h >= 5:
        cv.hline(x0 + 1, x0 + w - 2, bot_y - 1, cv.c(ramp, 2))
        cv.hline(x0 + 1, x0 + (w * 2) // 3, bot_y - 2, cv.c(ramp, 4))


def draw_leaf_tuft(
    cv: Canvas,
    cx: int,
    cy: int,
    r: int,
    ramp: str = "foliage",
    *,
    seed: int = 23,
    lit_shift: tuple[int, int] = (-1, -1),
) -> None:
    """Clustered 3/4 foliage tuft with ragged leaf silhouette, top-left sun & deep crevice shadow."""
    for dy in range(-r - 1, r + 2):
        for dx in range(-r - 1, r + 2):
            x, y = cx + dx, cy + dy
            dist2 = dx * dx + dy * dy
            jitter = (h2d(x, y, seed) % 5) - 2
            if dist2 > r * r + jitter:
                continue
            # Edge detection for crisp dark contour at bottom/right
            if dist2 >= (r - 0.6) ** 2 and (dx > 0 or dy > 0):
                idx = 0 if (dx > 0 and dy > 0) else 1
            else:
                # Directional light from top-left
                lx = dx - lit_shift[0]
                ly = dy - lit_shift[1]
                ld = lx + ly
                if ld <= -r:
                    idx = 6
                elif ld <= -1:
                    idx = 5
                elif ld <= 1:
                    idx = 4
                elif ld <= r - 1:
                    idx = 3
                else:
                    idx = 2
                if h2d(x, y, seed + 7) % 6 == 0:
                    idx = max(1, min(6, idx + (1 if ld < 0 else -1)))
            cv.set_px(x, y, cv.c(ramp, idx))


def draw_flower_dot(cv: Canvas, cx: int, cy: int, petal_ramp: str, center_col: Color | None = None) -> None:
    """Crisp 3x3 or 4px blossom cluster."""
    cv.set_px(cx, cy - 1, cv.c(petal_ramp, 5))
    cv.set_px(cx - 1, cy, cv.c(petal_ramp, 4))
    cv.set_px(cx + 1, cy, cv.c(petal_ramp, 2))
    cv.set_px(cx, cy + 1, cv.c(petal_ramp, 1))
    cv.set_px(cx, cy, center_col if center_col else cv.c(petal_ramp, 5))


def draw_amber_lantern(cv: Canvas, cx: int, y_top: int, *, small: bool = False) -> None:
    """Glowing warm amber glass globe/cage lantern with dark wrought-iron cap & finial."""
    dark = cv.c("kuro", 0)
    iron = cv.c("kuro", 3)
    if small:
        # 5x6 compact lantern
        cv.hline(cx - 1, cx + 1, y_top, dark)
        cv.hline(cx - 2, cx + 2, y_top + 1, iron)
        cv.set_px(cx - 2, y_top + 1, dark)
        cv.set_px(cx + 2, y_top + 1, dark)
        for dy, idx_l, idx_c, idx_r in ((2, 4, 5, 3), (3, 3, 5, 2), (4, 2, 4, 1)):
            cv.set_px(cx - 2, y_top + dy, dark)
            cv.set_px(cx - 1, y_top + dy, cv.c("orange", idx_l))
            cv.set_px(cx, y_top + dy, cv.c("yellow", idx_c))
            cv.set_px(cx + 1, y_top + dy, cv.c("orange", idx_r))
            cv.set_px(cx + 2, y_top + dy, dark)
        cv.hline(cx - 1, cx + 1, y_top + 5, dark)
    else:
        # 6x8 ornate boulevard globe lantern
        cv.set_px(cx, y_top, cv.c("yellow", 4))
        cv.hline(cx - 1, cx + 1, y_top + 1, dark)
        cv.hline(cx - 2, cx + 2, y_top + 2, iron)
        cv.set_px(cx - 2, y_top + 2, dark)
        cv.set_px(cx + 2, y_top + 2, dark)
        for dy in range(3, 7):
            cv.set_px(cx - 2, y_top + dy, dark)
            cv.set_px(cx + 2, y_top + dy, dark)
            cv.set_px(cx - 1, y_top + dy, cv.c("yellow" if dy <= 4 else "orange", 5 if dy == 3 else 4))
            cv.set_px(cx, y_top + dy, cv.c("yellow", 5 if dy <= 5 else 4))
            cv.set_px(cx + 1, y_top + dy, cv.c("orange", 4 if dy <= 4 else 2))
        cv.hline(cx - 1, cx + 1, y_top + 7, dark)
        cv.set_px(cx, y_top + 8, iron)


def oct_points(cx: float, cy: float, rx: float, ry: float) -> list[tuple[float, float]]:
    """8 vertices of a regular-proportioned 3/4 octagon."""
    k = 0.42
    return [
        (cx - rx * k, cy - ry),
        (cx + rx * k, cy - ry),
        (cx + rx, cy - ry * k),
        (cx + rx, cy + ry * k),
        (cx + rx * k, cy + ry),
        (cx - rx * k, cy + ry),
        (cx - rx, cy + ry * k),
        (cx - rx, cy - ry * k),
    ]


# ---------------------------------------------------------------------------
# 1. bd-v8-out-hero-griffin-fountain (4x4 = 64x64)
# ---------------------------------------------------------------------------

def make_hero_griffin_fountain(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(4, 4, ramps)
    cx = 31.5
    # Grounded 2-tone octagonal plaza contact shadow
    cv.fill_poly(oct_points(cx + 2.0, 47.5, 28.0, 14.5), cv.c("pavement", 1))
    cv.fill_poly(oct_points(cx + 1.0, 46.5, 26.5, 13.5), cv.c("pavement", 0))

    # Lower octagonal basin vertical masonry wall (extruded from cy=39 to cy=48, wall_h=10)
    top_cy = 38.0
    wall_h = 11
    rx_out, ry_out = 26.5, 12.5
    pts_top = oct_points(cx, top_cy, rx_out, ry_out)
    pts_bot = [(px, py + wall_h) for px, py in pts_top]

    # Front visible 4 faces of octagon: indices (7->6), (6->5), (5->4), (4->3), (3->2)
    face_tones = [
        (6, 5, 4),  # left-front angled (lit)
        (5, 4, 3),  # front flat (mid-lit)
        (4, 3, 2),  # right-front angled (shaded)
        (3, 2, 1),  # right side
    ]
    for f_idx, i0, base_t in ((0, 6, 4), (1, 5, 3), (2, 4, 2), (3, 3, 1)):
        i1 = i0 - 1
        quad = [pts_top[i0], pts_top[i1], pts_bot[i1], pts_bot[i0]]
        cv.fill_poly(quad, cv.c("stone", base_t))
        # Outline bottom & vertical corners
        cv.line(int(round(pts_bot[i0][0])), int(round(pts_bot[i0][1])),
                int(round(pts_bot[i1][0])), int(round(pts_bot[i1][1])), cv.c("stone", 0))
        cv.line(int(round(pts_top[i0][0])), int(round(pts_top[i0][1])),
                int(round(pts_bot[i0][0])), int(round(pts_bot[i0][1])), cv.c("stone", 0))
    cv.line(int(round(pts_top[2][0])), int(round(pts_top[2][1])),
            int(round(pts_bot[2][0])), int(round(pts_bot[2][1])), cv.c("stone", 0))

    # Carved ashlar relief panels & golden rosette on front wall
    for y in range(51, 60):
        for x in range(18, 46):
            cur = cv.get_px(x, y)
            if cur in (cv.c("stone", 3), cv.c("stone", 4)):
                if y in (52, 58) or x in (20, 43):
                    cv.set_px(x, y, cv.c("stone", 2))
                elif y == 53 and 21 <= x <= 38:
                    cv.set_px(x, y, cv.c("cream", 5))
    # Gilded lion-boss medallions on front basin wall
    for mx in (25, 38):
        cv.fill_rect(mx - 1, 54, 3, 3, cv.c("yellow", 3))
        cv.set_px(mx - 1, 54, cv.c("yellow", 5))
        cv.set_px(mx + 1, 56, cv.c("cha", 1))

    # Stepped moulded foot lip along front bottom
    for i0 in (6, 5, 4, 3):
        i1 = i0 - 1
        cv.line(int(round(pts_bot[i0][0])), int(round(pts_bot[i0][1]) - 1),
                int(round(pts_bot[i1][0])), int(round(pts_bot[i1][1]) - 1), cv.c("stone", 5 if i0 >= 5 else 2))

    # Broad 3/4 octagonal carved limestone coping rim
    cv.fill_poly(pts_top, cv.c("stone", 5))
    for i in range(8):
        p1, p2 = pts_top[i], pts_top[(i + 1) % 8]
        edge_col = cv.c("stone", 1) if i in (0, 7, 6) else cv.c("stone", 0)
        cv.line(int(round(p1[0])), int(round(p1[1])), int(round(p2[0])), int(round(p2[1])), edge_col)
    # Sunlit top-left coping highlight & stone joint lines
    inner_rim = oct_points(cx, top_cy, 22.0, 9.8)
    for y in range(26, 51):
        for x in range(5, 59):
            if cv.get_px(x, y) == cv.c("stone", 5):
                if x + y < 68:
                    cv.set_px(x, y, cv.c("cream", 6) if (x + y) % 5 != 0 else cv.c("white", 5))
                elif x + y > 78:
                    cv.set_px(x, y, cv.c("stone", 4))
                if (x - 31) == 0 or (y - 38) == 0:
                    cv.set_px(x, y, cv.c("stone", 3))

    # Inner recessed basin wall visible at back-top (3/4 inner depth) + sparkling azure water
    cv.fill_poly(inner_rim, cv.c("stone", 2))
    water_pts = oct_points(cx, top_cy + 1.2, 21.2, 8.8)
    cv.fill_poly(water_pts, cv.c("glass", 3))
    # Rich turquoise/azure water gradients, concentric ripples & white foam
    for y in range(29, 49):
        for x in range(10, 54):
            if cv.get_px(x, y) == cv.c("glass", 3):
                dx = (x - cx) / 20.5
                dy = (y - (top_cy + 1.2)) / 8.5
                r = math.sqrt(dx * dx + dy * dy)
                if r > 0.88 and dy < 0:
                    cv.set_px(x, y, cv.c("glass", 2))  # inner wall shadow under back coping
                elif 0.68 <= r <= 0.75:
                    cv.set_px(x, y, cv.c("glass", 5) if (x + y) % 2 == 0 else cv.c("teal", 4))
                elif 0.42 <= r <= 0.49:
                    cv.set_px(x, y, cv.c("white", 6) if (x + y) % 3 == 0 else cv.c("glass", 6))
                elif r < 0.30:
                    cv.set_px(x, y, cv.c("teal", 2))  # cast shadow of upper bowl
                elif dx < -0.15 and dy < 0.2:
                    cv.set_px(x, y, cv.c("teal", 4) if (x * 3 + y) % 4 == 0 else cv.c("glass", 4))
                elif (x * 5 + y * 3) % 11 == 0:
                    cv.set_px(x, y, cv.c("glass", 5))
    for i in range(8):
        p1, p2 = inner_rim[i], inner_rim[(i + 1) % 8]
        cv.line(int(round(p1[0])), int(round(p1[1])), int(round(p2[0])), int(round(p2[1])),
                cv.c("stone", 1 if i in (0, 1, 7) else 6))

    # Central fluted stone pedestal rising out of lower pool + foam collar
    cv.fill_ellipse(cx, 39.5, 6.5, 2.5, cv.c("glass", 6))
    cv.fill_ellipse(cx, 39.0, 5.2, 1.8, cv.c("white", 6))
    cv.cylinder34(31, 27, 4, 2, 12, "stone", rim_ramp="cream", seed=41)

    # Upper scalloped stone bowl (y=21..29) filled with bright turquoise water
    cv.fill_ellipse(cx, 25.5, 13.0, 5.2, cv.c("stone", 0))
    cv.fill_ellipse(cx, 26.2, 12.0, 4.8, cv.c("stone", 2))
    cv.fill_ellipse(cx - 1.5, 25.8, 10.5, 4.0, cv.c("stone", 4))
    cv.fill_ellipse(cx, 23.8, 13.0, 4.8, cv.c("stone", 0))
    cv.fill_ellipse(cx, 23.8, 12.0, 4.0, cv.c("cream", 5))
    cv.fill_ellipse(cx, 24.0, 10.2, 3.0, cv.c("glass", 4))
    cv.fill_ellipse(cx - 2.0, 23.7, 6.5, 2.0, cv.c("teal", 5))
    cv.fill_ellipse(cx, 24.0, 4.5, 1.6, cv.c("white", 6))

    # Cascading water sheets & droplets falling from upper bowl into lower basin
    for sx in (21, 25, 29, 34, 38, 42):
        length = 11 if 25 <= sx <= 38 else 9
        y_start = 26 if 25 <= sx <= 38 else 25
        for dy in range(length):
            wy = y_start + dy
            col = cv.c("white", 6) if dy % 3 == 0 else cv.c("glass", 6 if dy < 5 else 5)
            cv.set_px(sx, wy, col)
            if dy in (length - 1, length - 2):
                cv.set_px(sx - 1, wy, cv.c("glass", 5))
                cv.set_px(sx + 1, wy, cv.c("white", 6))

    # Central bronze-and-stone plinth inside upper bowl supporting the golden griffin
    cv.box34(28, 19, 8, 2, 4, "stone", grain="stone")

    # Rearing Golden Griffin Statue (y=3..20) — bronze contour + rich gold highlights + spread wings
    dark_gold = cv.c("cha", 0)
    sh_gold = cv.c("cha", 2)
    mid_gold = cv.c("yellow", 2)
    lit_gold = cv.c("yellow", 4)
    hi_gold = cv.c("yellow", 5)
    spec = cv.c("cream", 6)

    # Left wing (lit, sweeping up-left x=18..29, y=4..16)
    l_wing = [(29, 14), (25, 6), (19, 4), (18, 8), (21, 12), (25, 15)]
    cv.fill_poly(l_wing, lit_gold)
    cv.line(29, 14, 25, 6, dark_gold)
    cv.line(25, 6, 19, 4, dark_gold)
    cv.line(19, 4, 18, 8, dark_gold)
    cv.line(18, 8, 25, 15, sh_gold)
    # Feather tiers on left wing
    cv.line(20, 6, 26, 11, hi_gold)
    cv.line(20, 9, 26, 13, mid_gold)
    cv.set_px(21, 5, spec)
    cv.set_px(23, 6, hi_gold)

    # Right wing (shaded perspective, sweeping up-right x=34..45, y=4..16)
    r_wing = [(34, 14), (38, 6), (44, 5), (45, 9), (42, 13), (37, 15)]
    cv.fill_poly(r_wing, mid_gold)
    cv.line(34, 14, 38, 6, dark_gold)
    cv.line(38, 6, 44, 5, dark_gold)
    cv.line(44, 5, 45, 9, dark_gold)
    cv.line(45, 9, 37, 15, dark_gold)
    cv.line(43, 7, 36, 12, lit_gold)
    cv.line(42, 10, 36, 14, sh_gold)

    # Lion hindquarters, torso & proud eagle chest (x=28..35, y=9..19)
    cv.fill_ellipse(31.5, 16.5, 3.5, 3.2, mid_gold)
    cv.fill_ellipse(31.5, 12.5, 3.0, 3.5, lit_gold)
    for y in range(9, 20):
        for x in range(27, 37):
            c_cur = cv.get_px(x, y)
            if c_cur in (mid_gold, lit_gold):
                if x <= 28:
                    cv.set_px(x, y, dark_gold)
                elif x >= 35:
                    cv.set_px(x, y, dark_gold)
                elif x <= 30 and y <= 15:
                    cv.set_px(x, y, hi_gold)
                elif x >= 33 and y >= 14:
                    cv.set_px(x, y, sh_gold)
    # Lion tail curling left-down
    cv.line(27, 17, 25, 14, dark_gold)
    cv.set_px(25, 13, lit_gold)

    # Eagle head & hooked beak facing 3/4 front-right + crest (with crisp dark bronze contour)
    cv.fill_rect(28, 4, 7, 6, dark_gold)
    cv.fill_rect(29, 5, 5, 5, lit_gold)
    cv.set_px(29, 4, hi_gold)
    cv.set_px(30, 4, spec)
    cv.set_px(28, 3, dark_gold)
    cv.set_px(29, 3, dark_gold)
    cv.set_px(30, 3, dark_gold)
    cv.set_px(27, 5, dark_gold)
    cv.set_px(28, 5, hi_gold)  # ear tuft
    cv.set_px(34, 6, hi_gold)  # hooked eagle beak
    cv.set_px(35, 6, dark_gold)
    cv.set_px(35, 7, mid_gold)
    cv.set_px(36, 7, dark_gold)
    cv.set_px(35, 8, dark_gold)
    cv.set_px(32, 6, dark_gold)  # eye
    # Raised foretalons with bronze contour
    cv.line(34, 11, 37, 9, hi_gold)
    cv.line(34, 12, 38, 9, dark_gold)
    cv.line(29, 11, 26, 10, hi_gold)
    cv.line(29, 12, 26, 11, dark_gold)

    # High arching sparkling water jets spouting from griffin & side spouts into outer basin!
    for t in range(18):
        u = t / 17.0
        # Right jet from beak/talon to right outer pool
        jx_r = int(round(36 + u * 13))
        jy_r = int(round(8 - 4 * math.sin(math.pi * u) + u * 29))
        # Left jet symmetrical arc to left outer pool
        jx_l = int(round(27 - u * 13))
        jy_l = int(round(9 - 4 * math.sin(math.pi * u) + u * 28))
        wcol = cv.c("white", 6) if t % 3 == 0 else cv.c("glass", 6 if t < 10 else 5)
        cv.set_px(jx_r, jy_r, wcol)
        cv.set_px(jx_l, jy_l, wcol)
        if t in (16, 17):
            cv.fill_ellipse(jx_r, jy_r, 2.0, 1.0, cv.c("white", 6))
            cv.fill_ellipse(jx_l, jy_l, 2.0, 1.0, cv.c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 2. bd-v8-out-goddess-blessing-statue (2x3 = 32x48)
# ---------------------------------------------------------------------------

def make_goddess_blessing_statue(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 3, ramps)
    # Grounded contact shadow
    cv.rect_shadow(4, 38, 24, 8)

    # Stepped ashlar stone plinth in bottom tile (y=31..45)
    draw_ashlar_plinth(cv, 4, 39, 24, 2, 5, "stone", top_accent="cream", seed=13)
    draw_ashlar_plinth(cv, 7, 30, 18, 3, 7, "stone", top_accent="white", seed=29)
    # Recessed golden emblem boss on pedestal front
    cv.fill_rect(14, 35, 4, 3, cv.c("yellow", 3))
    cv.set_px(14, 35, cv.c("yellow", 5))
    cv.set_px(17, 37, cv.c("cha", 1))

    # Flower offerings clustered along front plinth step
    for fx, fy, r in ((8, 41, 2), (12, 42, 2), (20, 42, 2), (24, 41, 2)):
        draw_leaf_tuft(cv, fx, fy, r, "foliage", seed=fx * 7)
    draw_flower_dot(cv, 9, 41, "red", cv.c("yellow", 5))
    draw_flower_dot(cv, 13, 42, "white", cv.c("yellow", 4))
    draw_flower_dot(cv, 19, 42, "pink", cv.c("yellow", 5))
    draw_flower_dot(cv, 23, 41, "yellow", cv.c("orange", 4))

    # White-marble robed goddess statue (y=3..30)
    m_dark = cv.c("coolwhite", 0)
    m_sh = cv.c("coolwhite", 2)
    m_mid = cv.c("white", 4)
    m_lit = cv.c("white", 5)
    m_hi = cv.c("white", 6)

    # Marble foot base & pleated robe skirt (y=17..30, x=10..21)
    skirt = [(12, 16), (19, 16), (21, 30), (10, 30)]
    cv.fill_poly(skirt, m_mid)
    cv.line(12, 16, 10, 30, m_dark)
    cv.line(19, 16, 21, 30, m_dark)
    cv.hline(10, 21, 30, m_dark)
    # Pleated vertical marble folds catching top-left sun (keeping outer dark contour intact!)
    for x, col in ((12, m_hi), (13, m_lit), (14, m_sh), (15, m_lit), (17, m_sh), (18, m_mid), (19, m_sh)):
        cv.vline(x, 18, 29, col)
    cv.line(12, 16, 10, 30, m_dark)
    cv.line(19, 16, 21, 30, m_dark)
    # Diagonal sash fold across waist/hips
    cv.line(12, 18, 19, 22, m_hi)
    cv.line(12, 19, 19, 23, m_sh)

    # Torso & draped shoulders (y=11..17, x=11..20)
    cv.fill_rect(11, 11, 9, 6, m_lit)
    cv.vline(10, 12, 16, m_dark)
    cv.vline(20, 12, 16, m_dark)
    cv.vline(11, 11, 16, m_hi)
    cv.vline(19, 11, 16, m_sh)
    cv.set_px(15, 13, m_sh)

    # Subtle carved stone halo disk behind head + hooded marble head (y=3..11)
    cv.stroke_ellipse(15.5, 7.0, 5.5, 4.8, cv.c("cha", 1))
    cv.stroke_ellipse(15.5, 7.0, 4.8, 4.2, cv.c("yellow", 4))
    cv.set_px(13, 3, cv.c("yellow", 5))
    cv.fill_ellipse(15.5, 7.5, 3.2, 3.5, m_lit)
    cv.stroke_ellipse(15.5, 7.5, 3.5, 3.8, m_dark)
    cv.set_px(14, 6, m_hi)
    cv.set_px(15, 7, m_hi)
    cv.set_px(17, 8, m_sh)
    # Golden floral laurel wreath crown on brow (y=5..6)
    cv.hline(13, 18, 5, cv.c("yellow", 4))
    cv.set_px(14, 5, cv.c("yellow", 5))
    cv.set_px(16, 5, cv.c("foliage", 4))
    cv.set_px(18, 6, cv.c("yellow", 3))

    # Left arm cradling gleaming golden chalice (x=7..12, y=10..16) with bronze contour
    cv.fill_rect(9, 14, 3, 3, m_hi)
    cv.set_px(8, 15, m_dark)
    cv.fill_rect(7, 10, 6, 6, cv.c("cha", 1))
    cv.hline(8, 11, 11, cv.c("yellow", 5))
    cv.fill_rect(8, 12, 4, 2, cv.c("yellow", 4))
    cv.set_px(11, 12, cv.c("cha", 3))
    cv.set_px(9, 14, cv.c("yellow", 3))
    cv.hline(8, 11, 15, cv.c("yellow", 4))

    # Right arm extended holding blessing floral wreath (x=19..25, y=12..18)
    cv.line(20, 12, 23, 14, m_lit)
    cv.line(20, 13, 23, 15, m_dark)
    # Wreath ring of green leaves & gold berries
    cv.stroke_ellipse(23.0, 16.5, 2.2, 2.2, cv.c("foliage", 4))
    cv.set_px(22, 15, cv.c("foliage", 6))
    cv.set_px(24, 15, cv.c("yellow", 5))
    cv.set_px(23, 18, cv.c("foliage", 1))
    cv.set_px(21, 16, cv.c("red", 4))

    return cv


# ---------------------------------------------------------------------------
# 3. bd-v8-out-sundial-astrolabe-plinth (2x2 = 32x32)
# ---------------------------------------------------------------------------

def make_sundial_astrolabe_plinth(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cx = 15.5
    # Grounded octagonal shadow
    cv.fill_poly(oct_points(cx + 1.5, 25.5, 12.0, 5.2), cv.c("pavement", 1))
    cv.fill_poly(oct_points(cx + 0.5, 25.0, 10.5, 4.2), cv.c("pavement", 0))

    # Stepped octagonal base (y=22..29)
    draw_ashlar_plinth(cv, 4, 22, 24, 2, 6, "stone", top_accent="cream", seed=31)
    # Fluted octagonal waist shaft (x=8..23, y=15..23)
    cv.box34(8, 15, 16, 2, 8, "stone", grain="stone", seed=37)
    for fx in (10, 13, 16, 19, 21):
        cv.vline(fx, 17, 21, cv.c("stone", 1 if fx > 16 else 2))

    # Broad 3/4 octagonal carved stone capital table (cy=11.5, rx=11.5, ry=6.0)
    cap_top = oct_points(cx, 11.5, 11.5, 5.8)
    cap_bot = [(px, py + 3) for px, py in cap_top]
    for i0, tone in ((6, 4), (5, 3), (4, 2), (3, 1)):
        i1 = i0 - 1
        cv.fill_poly([cap_top[i0], cap_top[i1], cap_bot[i1], cap_bot[i0]], cv.c("stone", tone))
        cv.line(int(round(cap_bot[i0][0])), int(round(cap_bot[i0][1])),
                int(round(cap_bot[i1][0])), int(round(cap_bot[i1][1])), cv.c("stone", 0))
    cv.fill_poly(cap_top, cv.c("cream", 5))
    for i in range(8):
        p1, p2 = cap_top[i], cap_top[(i + 1) % 8]
        cv.line(int(round(p1[0])), int(round(p1[1])), int(round(p2[0])), int(round(p2[1])), cv.c("stone", 0))

    # Engraved horizontal brass sundial & astrolabe disk on top plane
    cv.fill_ellipse(cx, 11.2, 8.8, 4.3, cv.c("cha", 1))
    cv.fill_ellipse(cx, 11.2, 7.8, 3.6, cv.c("yellow", 3))
    cv.fill_ellipse(cx - 1.0, 10.9, 5.8, 2.5, cv.c("yellow", 4))
    cv.stroke_ellipse(cx, 11.2, 6.5, 2.9, cv.c("cha", 3))

    # Astrolabe meridian crosshairs & cardinal dot ticks (NO letters/digits!)
    cv.hline(9, 22, 11, cv.c("cha", 3))
    cv.vline(15, 8, 14, cv.c("cha", 3))
    for tx, ty in ((15, 8), (15, 14), (9, 11), (22, 11), (11, 9), (20, 9), (11, 13), (20, 13)):
        cv.set_px(tx, ty, cv.c("yellow", 5))

    # Dark cast gnomon shadow across right half of brass dial (sun from top-left)
    cv.fill_poly([(15, 11), (22, 11), (20, 13)], cv.c("cha", 1))

    # Triangular brass gnomon fin rising above dial (y=4..11) + pierced astrolabe ring
    gnomon = [(14, 4), (14, 11), (20, 11)]
    cv.fill_poly(gnomon, cv.c("yellow", 4))
    cv.line(14, 4, 20, 11, cv.c("yellow", 5))  # sunlit hypotenuse
    cv.vline(14, 4, 11, cv.c("cha", 0))
    cv.hline(14, 20, 11, cv.c("cha", 1))
    # Pierced astrolabe sighting hole inside gnomon + equatorial brass arc
    cv.set_px(16, 9, cv.c("cream", 5))
    cv.stroke_ellipse(15.5, 8.5, 4.0, 2.2, cv.c("yellow", 2))
    cv.set_px(12, 7, cv.c("yellow", 5))
    cv.set_px(14, 4, cv.c("cream", 6))

    return cv


# ---------------------------------------------------------------------------
# 4. bd-v8-out-town-clock-pillar-gold (2x4 = 32x64)
# ---------------------------------------------------------------------------

def make_town_clock_pillar_gold(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 4, ramps)
    # Grounded shadow
    cv.rect_shadow(6, 54, 20, 8)

    # Ashlar stone & wrought-iron base pedestal in bottom tile (y=48..61)
    draw_ashlar_plinth(cv, 6, 55, 20, 2, 5, "stone", top_accent="cream", seed=43)
    cv.box34(8, 46, 16, 2, 9, "kuro", grain="metal", seed=47)
    # Gilded brass panel frame on iron base
    cv.stroke_ellipse(15.5, 51.5, 4.0, 2.5, cv.c("yellow", 3))
    cv.set_px(14, 50, cv.c("yellow", 5))

    # Fluted dark wrought-iron column shaft (x=12..19, y=22..46)
    for y in range(22, 47):
        for x, idx in ((12, 0), (13, 4), (14, 5), (15, 3), (16, 2), (17, 3), (18, 1), (19, 0)):
            cv.set_px(x, y, cv.c("kuro", idx))
    # Ornate gilded brass collar rings along shaft
    for ry in (23, 33, 45):
        cv.hline(11, 20, ry, cv.c("yellow", 4))
        cv.set_px(11, ry, cv.c("cha", 1))
        cv.set_px(20, ry, cv.c("cha", 1))
        cv.set_px(13, ry, cv.c("yellow", 5))
        cv.hline(12, 19, ry + 1, cv.c("cha", 2))

    # Ornate scrollwork wrought-iron brackets branching left & right (y=23..30)
    dark_i = cv.c("kuro", 0)
    lit_i = cv.c("kuro", 4)
    # Left scroll arm
    cv.line(12, 25, 5, 25, dark_i)
    cv.hline(6, 11, 24, lit_i)
    cv.line(12, 29, 7, 26, dark_i)
    cv.set_px(8, 28, cv.c("yellow", 4))  # scroll curl
    # Right scroll arm
    cv.line(19, 25, 26, 25, dark_i)
    cv.hline(20, 25, 24, lit_i)
    cv.line(19, 29, 24, 26, dark_i)
    cv.set_px(23, 28, cv.c("yellow", 3))

    # Twin warm amber globe lanterns hanging from scroll arms
    draw_amber_lantern(cv, 5, 26, small=False)
    draw_amber_lantern(cv, 26, 26, small=False)

    # 4-sided gilded clock housing (x=8..23, y=8..22)
    # Side 3/4 perspective bevel on left (x=7..9) showing second clock face rim!
    cv.box34(8, 8, 16, 3, 12, "kuro", grain="dark", seed=51)
    # Gilded corner pilasters & cornice trim
    cv.hline(7, 24, 8, cv.c("yellow", 4))
    cv.hline(7, 24, 10, cv.c("yellow", 5))
    cv.hline(7, 24, 22, cv.c("yellow", 3))
    cv.vline(8, 10, 22, cv.c("yellow", 4))
    cv.vline(23, 10, 22, cv.c("cha", 2))

    # Round white/gold clock face (cx=16, cy=16, r=5) — ONLY dot ticks + hands, ZERO digits!
    cv.fill_ellipse(16.0, 16.0, 5.3, 5.3, cv.c("yellow", 3))
    cv.stroke_ellipse(16.0, 16.0, 5.5, 5.5, cv.c("cha", 1))
    cv.fill_ellipse(16.0, 16.0, 4.2, 4.2, cv.c("cream", 6))
    cv.fill_ellipse(15.5, 15.5, 3.2, 3.2, cv.c("white", 6))
    # 4 cardinal dot ticks (1px dots only, no numbers!)
    for tx, ty in ((16, 12), (16, 20), (12, 16), (20, 16)):
        cv.set_px(tx, ty, cv.c("kuro", 2))
    # Clock hands (pointing ~10:10 — upper-left & upper-right) + gold center pin
    cv.line(16, 16, 14, 14, cv.c("kuro", 0))
    cv.line(16, 16, 19, 14, cv.c("kuro", 0))
    cv.set_px(16, 16, cv.c("yellow", 4))

    # Domed verdigris-copper & gold cupola roof + finial spire (y=1..8)
    dome = [(9, 8), (12, 4), (19, 4), (22, 8)]
    cv.fill_poly(dome, cv.c("midori", 3))
    cv.fill_poly([(9, 8), (12, 4), (16, 4), (15, 8)], cv.c("midori", 5))
    cv.line(9, 8, 12, 4, cv.c("midori", 0))
    cv.line(22, 8, 19, 4, cv.c("midori", 0))
    cv.hline(12, 19, 4, cv.c("yellow", 4))
    # Spire finial
    cv.vline(15, 1, 4, cv.c("yellow", 5))
    cv.vline(16, 2, 4, cv.c("cha", 2))
    cv.set_px(15, 1, cv.c("cream", 6))

    return cv


# ---------------------------------------------------------------------------
# 5. bd-v8-out-royal-proclamation-board (3x2 = 48x32)
# ---------------------------------------------------------------------------

def make_royal_proclamation_board(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    # Grounded shadows under left & right post plinths + slight canopy shadow
    cv.rect_shadow(4, 24, 9, 6)
    cv.rect_shadow(35, 24, 9, 6)
    cv.hline(13, 35, 28, cv.c("pavement", 1))

    # Twin carved stone foot plinths (y=23..29)
    draw_ashlar_plinth(cv, 4, 23, 8, 2, 5, "stone", top_accent="cream", seed=53)
    draw_ashlar_plinth(cv, 36, 23, 8, 2, 5, "stone", top_accent="cream", seed=59)

    # Sturdy twin oak posts (x=6..9 and x=38..41, y=10..24)
    cv.box34(6, 10, 4, 1, 14, "wood", grain="wood", seed=61)
    cv.box34(38, 10, 4, 1, 14, "wood", grain="wood", seed=67)

    # Heavy framed proclamation cabinet between posts (x=9..38, y=11..24)
    cv.box34(9, 11, 30, 2, 13, "cedar", grain="wood", seed=71)
    # Recessed dark oak backing board
    cv.fill_rect(11, 13, 26, 10, cv.c("darkwood", 2))
    cv.hline(11, 36, 13, cv.c("darkwood", 0))
    cv.vline(11, 13, 22, cv.c("darkwood", 1))

    # Pinned parchment notices (strictly horizontal broken dots, ZERO Latin letters!)
    # 1) Left notice (kinari) with blue seal
    cv.fill_rect(12, 14, 6, 7, cv.c("kinari", 4))
    cv.hline(12, 17, 14, cv.c("kinari", 5))
    for py in (16, 18):
        cv.set_px(13, py, cv.c("wood", 2))
        cv.set_px(15, py, cv.c("wood", 2))
    cv.set_px(16, 20, cv.c("blue", 3))

    # 2) Large central royal proclamation parchment with gold header & crimson wax ribbon seal
    cv.fill_rect(20, 14, 9, 8, cv.c("cream", 5))
    cv.hline(20, 28, 14, cv.c("yellow", 4))
    cv.set_px(21, 14, cv.c("yellow", 5))
    for py in (16, 18, 20):
        cv.set_px(21, py, cv.c("stone", 1))
        cv.set_px(23, py, cv.c("stone", 2))
        cv.set_px(25, py, cv.c("stone", 1))
    # Wax seal + twin ribbon tails
    cv.fill_rect(26, 20, 2, 2, cv.c("red", 3))
    cv.set_px(26, 20, cv.c("red", 5))
    cv.set_px(26, 22, cv.c("red", 2))
    cv.set_px(28, 22, cv.c("red", 2))

    # 3) Right notice (cream) with brass tack
    cv.fill_rect(31, 15, 5, 7, cv.c("cream", 4))
    cv.set_px(33, 15, cv.c("yellow", 5))
    cv.set_px(32, 17, cv.c("wood", 2))
    cv.set_px(34, 17, cv.c("wood", 2))
    cv.set_px(32, 19, cv.c("wood", 2))

    # 3/4 Blue-tiled pitched roof canopy (x=2..45, y=2..12)
    # Visible lit front roof slope (y=3..10) + scalloped eaves (y=10..11) + ridge beam (y=2..3)
    roof_poly = [(6, 3), (41, 3), (45, 10), (2, 10)]
    cv.fill_poly(roof_poly, cv.c("tile", 3))
    # Ribbed vertical blue pantile columns & top-left sunlight gradient
    for y in range(3, 11):
        for x in range(2, 46):
            if cv.get_px(x, y) == cv.c("tile", 3):
                rib = (x % 4)
                if rib == 0:
                    idx = 1 if x > 30 else 2
                    cv.set_px(x, y, cv.c("blue", idx))
                elif rib == 1:
                    cv.set_px(x, y, cv.c("blue", 5 if (x < 24 and y <= 6) else 4))
                elif rib == 2:
                    cv.set_px(x, y, cv.c("tile", 5 if y <= 5 else 4))
                else:
                    cv.set_px(x, y, cv.c("blue", 3 if x < 28 else 2))
    # Roof outline, gilded ridge cap & scalloped eaves
    cv.hline(6, 41, 2, cv.c("tile", 0))
    cv.hline(7, 40, 3, cv.c("tile", 6))
    cv.set_px(6, 2, cv.c("yellow", 4))
    cv.set_px(41, 2, cv.c("yellow", 3))
    cv.line(6, 3, 2, 10, cv.c("tile", 0))
    cv.line(41, 3, 45, 10, cv.c("tile", 0))
    for x in range(2, 46):
        cv.set_px(x, 11, cv.c("tile", 0) if x % 2 == 0 else cv.c("blue", 4))
        if x % 2 == 1:
            cv.set_px(x, 12, cv.c("tile", 0))

    # Royal gilded & azure crest shield mounted centered under eaves (x=21..26, y=8..13)
    cv.fill_poly([(21, 8), (26, 8), (26, 11), (23.5, 13), (21, 11)], cv.c("blue", 3))
    cv.hline(21, 26, 8, cv.c("yellow", 5))
    cv.vline(21, 8, 11, cv.c("yellow", 4))
    cv.vline(26, 8, 11, cv.c("yellow", 2))
    cv.line(21, 11, 23, 13, cv.c("yellow", 4))
    cv.line(26, 11, 24, 13, cv.c("cha", 1))
    cv.set_px(23, 10, cv.c("yellow", 5))
    cv.set_px(24, 10, cv.c("yellow", 4))

    return cv


# ---------------------------------------------------------------------------
# 6. bd-v8-out-stone-arch-well-canopy (2x3 = 32x48)
# ---------------------------------------------------------------------------

def make_stone_arch_well_canopy(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cx = 15.5
    # Grounded circular shadow
    cv.ground_shadow(cx, 41.0, 12.5, 5.0)

    # Circular cobblestone well curb in bottom area (y_top=32, rx=11, ry=4, body_h=9)
    cv.cylinder34(15, 32, 11, 4, 9, "stone", rim_ramp="cream", liquid_ramp="glass", seed=73)
    # Cobble course mortar joints + mossy damp stones near base
    for y in range(34, 45):
        row = (y - 34) // 3
        for x in range(4, 27):
            cur = cv.get_px(x, y)
            if cur in (cv.c("stone", 1), cv.c("stone", 2), cv.c("stone", 3), cv.c("stone", 4), cv.c("stone", 5)):
                if (y - 34) % 3 == 0 or (x + row * 3) % 5 == 0:
                    cv.set_px(x, y, cv.c("flagstone", 1))
                elif y >= 40 and h2d(x, y, 79) % 4 == 0:
                    cv.set_px(x, y, cv.c("moss", 3 if x < 16 else 2))
    # Deep dark water shadow at back of well mouth + glint
    cv.fill_ellipse(15.5, 32.0, 8.2, 2.2, cv.c("glass", 1))
    cv.fill_ellipse(15.0, 32.5, 6.5, 1.5, cv.c("glass", 3))
    cv.hline(12, 15, 32, cv.c("glass", 5))

    # Twin timber A-frame posts rising from left & right of stone curb (y=13..33)
    for px0 in (5, 24):
        cv.box34(px0, 13, 3, 1, 20, "wood", grain="wood", seed=px0)
    # Iron windlass axle + crank handle on right + iron pulley wheel in center
    cv.hline(7, 24, 19, cv.c("steel", 2))
    cv.hline(7, 24, 18, cv.c("steel", 4))
    # Iron crank on right outside post
    cv.vline(27, 18, 22, cv.c("steel", 1))
    cv.hline(27, 29, 22, cv.c("wood", 4))
    # Pulley wheel hanging from ridge (x=14..17, y=13..18)
    cv.fill_ellipse(15.5, 16.0, 2.2, 2.2, cv.c("steel", 1))
    cv.stroke_ellipse(15.5, 16.0, 2.2, 2.2, cv.c("steel", 0))
    cv.set_px(15, 15, cv.c("steel", 5))

    # Wound hemp rope coil & rope down to oak water bucket (x=13..18, y=22..29)
    cv.fill_rect(12, 17, 3, 3, cv.c("straw", 3))
    cv.set_px(12, 17, cv.c("straw", 5))
    cv.vline(15, 18, 23, cv.c("straw", 4))
    # Oak bucket brimming with fresh water
    cv.cylinder34(15, 24, 3, 1, 5, "cedar", rim_ramp="cedar", liquid_ramp="glass", seed=83)
    cv.hline(12, 18, 26, cv.c("steel", 1))  # iron hoop
    cv.stroke_ellipse(15.0, 23.0, 2.5, 1.8, cv.c("steel", 2))  # bucket bail handle

    # 3/4 Terracotta A-frame pitched roof canopy (x=2..29, y=2..15)
    roof = [(6, 3), (25, 3), (29, 13), (2, 13)]
    cv.fill_poly(roof, cv.c("rooftile", 3))
    for y in range(3, 14):
        for x in range(2, 30):
            if cv.get_px(x, y) == cv.c("rooftile", 3):
                rib = x % 4
                if rib == 0:
                    cv.set_px(x, y, cv.c("brick", 2 if x < 20 else 1))
                elif rib == 1:
                    cv.set_px(x, y, cv.c("rooftile", 5 if (x < 18 and y <= 8) else 4))
                elif rib == 2:
                    cv.set_px(x, y, cv.c("brick", 5 if y <= 6 else 4))
                else:
                    cv.set_px(x, y, cv.c("rooftile", 2))
    # Ridge tiles, outline & scalloped eaves
    cv.hline(6, 25, 2, cv.c("rooftile", 0))
    cv.hline(6, 25, 3, cv.c("rooftile", 5))
    cv.line(6, 3, 2, 13, cv.c("rooftile", 0))
    cv.line(25, 3, 29, 13, cv.c("rooftile", 0))
    for x in range(2, 30):
        cv.set_px(x, 14, cv.c("rooftile", 0) if x % 2 == 0 else cv.c("brick", 4))
    # Timber gable crossbeam shadow under roof
    cv.hline(6, 25, 15, cv.c("wood", 1))

    return cv


# ---------------------------------------------------------------------------
# 7. bd-v8-out-wrought-gaslight-double (1x3 = 16x48)
# ---------------------------------------------------------------------------

def make_wrought_gaslight_double(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(1, 3, ramps)
    # Grounded elliptical shadow
    cv.ground_shadow(7.5, 43.5, 5.2, 2.2)

    # Stepped stone foot + molded octagonal dark cast-iron plinth (y=36..45)
    draw_ashlar_plinth(cv, 3, 41, 10, 1, 4, "stone", top_accent="cream", seed=89)
    cv.box34(4, 35, 8, 2, 6, "kuro", grain="metal", seed=97)
    cv.hline(5, 10, 35, cv.c("yellow", 3))  # brass collar ring

    # Slender dark wrought-iron column shaft (x=7..8, y=6..35)
    for y in range(6, 35):
        cv.set_px(6, y, cv.c("kuro", 0) if y > 28 else TRANSPARENT)
        cv.set_px(7, y, cv.c("kuro", 4 if y % 5 != 0 else 5))
        cv.set_px(8, y, cv.c("kuro", 1))
        if y > 28:
            cv.set_px(9, y, cv.c("kuro", 0))
    # Decorative brass mid-nodus & upper collar
    for ry in (22, 11):
        cv.hline(6, 9, ry, cv.c("yellow", 4))
        cv.set_px(7, ry, cv.c("yellow", 5))
    # Spear finial tip at top (y=2..6)
    cv.vline(7, 2, 5, cv.c("yellow", 5))
    cv.vline(8, 3, 5, cv.c("cha", 2))
    cv.set_px(7, 2, cv.c("cream", 6))

    # Ornate S-scrollwork wrought-iron cross-arms (x=1..14, y=8..14)
    dark = cv.c("kuro", 0)
    mid = cv.c("kuro", 3)
    # Left scroll arm
    cv.line(7, 10, 3, 9, dark)
    cv.set_px(4, 8, mid)
    cv.set_px(2, 10, dark)
    cv.line(7, 14, 4, 11, dark)
    cv.set_px(5, 13, cv.c("yellow", 4))
    # Right scroll arm
    cv.line(8, 10, 12, 9, dark)
    cv.set_px(11, 8, mid)
    cv.set_px(13, 10, dark)
    cv.line(8, 14, 11, 11, dark)
    cv.set_px(10, 13, cv.c("yellow", 3))

    # Two glowing warm amber glass lanterns hanging left (cx=3) & right (cx=12)
    draw_amber_lantern(cv, 3, 11, small=True)
    draw_amber_lantern(cv, 12, 11, small=True)

    return cv


# ---------------------------------------------------------------------------
# 8. bd-v8-out-marble-lion-guardian-pair (2x2 = 32x32)
# ---------------------------------------------------------------------------

def make_marble_lion_guardian_pair(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    # Grounded rectangular shadow
    cv.rect_shadow(4, 22, 24, 8)

    # Carved ashlar stone plinth in bottom half (x=4..27, y=20..29)
    draw_ashlar_plinth(cv, 4, 20, 24, 3, 6, "stone", top_accent="cream", seed=101)

    # Seated white-limestone guardian lion statue (x=8..25, y=3..21)
    s_dark = cv.c("stone", 0)
    s_sh = cv.c("stone", 2)
    w_sh = cv.c("white", 2)
    w_mid = cv.c("white", 4)
    w_lit = cv.c("white", 5)
    w_hi = cv.c("white", 6)
    crm = cv.c("cream", 5)

    # Muscular seated hindquarters & back on right-center (x=14..23, y=12..21)
    cv.fill_ellipse(19.0, 17.0, 4.8, 4.2, w_mid)
    for y in range(13, 22):
        for x in range(14, 25):
            if cv.get_px(x, y) == w_mid:
                if x >= 23 or y == 21:
                    cv.set_px(x, y, s_dark)
                elif x >= 21:
                    cv.set_px(x, y, w_sh)
                elif x <= 16 and y <= 17:
                    cv.set_px(x, y, w_lit)
    # Rear haunch paw & curled tufted tail wrapping right side
    cv.fill_rect(15, 19, 5, 2, crm)
    cv.hline(15, 19, 21, s_dark)
    cv.line(23, 19, 25, 15, s_sh)
    cv.set_px(25, 14, w_lit)
    cv.set_px(24, 14, crm)

    # Proud upright chest & planted right foreleg (x=12..18, y=11..21)
    cv.fill_rect(12, 11, 6, 10, w_lit)
    cv.vline(13, 13, 20, w_hi)
    cv.vline(14, 15, 21, s_sh)  # leg separation
    cv.fill_rect(12, 19, 3, 2, w_hi)  # planted stone paw
    cv.hline(12, 15, 21, s_dark)

    # Sculpted voluminous lion mane & noble head facing 3/4 front-left (x=10..21, y=3..13)
    cv.fill_ellipse(15.5, 8.2, 5.2, 4.8, crm)
    # Layered mane curls catching top-left sun (inside contour)
    for mx, my, col in (
        (12, 5, w_hi), (14, 4, w_hi), (16, 5, w_lit), (11, 6, w_hi),
        (18, 6, w_mid), (19, 8, w_sh), (18, 10, s_sh), (15, 11, w_mid), (13, 11, w_lit),
    ):
        cv.fill_rect(mx, my, 2, 2, col)
    # Lion face, brow, snout & jaw (x=11..16, y=6..10)
    cv.fill_rect(11, 6, 5, 4, w_hi)
    cv.set_px(10, 8, w_lit)  # snout bridge
    cv.set_px(10, 9, s_sh)   # muzzle shadow
    cv.set_px(12, 7, s_dark)  # sculpted eye recess
    cv.set_px(15, 7, s_sh)
    # Re-stroke outer lion head silhouette so zero white pixels bleed into transparent sky
    cv.stroke_ellipse(15.5, 8.2, 5.5, 5.0, s_dark)
    cv.set_px(9, 8, s_dark)

    # Upright gilded royal heater shield under raised left forepaw (x=6..13, y=12..21)
    shield_pts = [(7, 13), (13, 13), (13, 18), (10, 21), (7, 18)]
    cv.fill_poly(shield_pts, cv.c("blue", 3))
    # Quartered crimson & azure royal field
    cv.fill_rect(10, 14, 3, 3, cv.c("red", 3))
    cv.fill_rect(8, 17, 2, 2, cv.c("red", 4))
    # Gilded shield rim + dark outer contour on left/top
    cv.hline(7, 13, 13, cv.c("yellow", 5))
    cv.vline(6, 13, 18, cv.c("cha", 1))
    cv.vline(7, 13, 18, cv.c("yellow", 4))
    cv.vline(13, 13, 18, cv.c("cha", 1))
    cv.line(6, 18, 10, 21, cv.c("cha", 1))
    cv.line(7, 18, 10, 20, cv.c("yellow", 3))
    cv.line(13, 18, 10, 21, cv.c("cha", 0))
    cv.set_px(10, 16, cv.c("yellow", 5))

    # Lion's left forepaw resting firmly atop shield rim (x=9..12, y=11..13)
    cv.hline(9, 12, 11, s_dark)
    cv.fill_rect(9, 12, 3, 2, w_hi)
    cv.set_px(8, 12, s_dark)
    cv.set_px(12, 12, s_sh)

    return cv


# ---------------------------------------------------------------------------
# 9. bd-v8-out-floral-stone-planter-long (3x1 = 48x16)
# ---------------------------------------------------------------------------

def make_floral_stone_planter_long(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 1, ramps)
    # Grounded shadow along bottom-right
    cv.rect_shadow(2, 9, 44, 6)

    # Beveled rectangular limestone trough planter (x=2..45, y=6..14)
    draw_ashlar_plinth(cv, 2, 6, 44, 3, 6, "stone", top_accent="cream", seed=107)
    # Recessed dark soil strip inside stone rim (x=4..43, y=7..8)
    cv.fill_rect(4, 7, 40, 2, cv.c("soil", 1))
    cv.hline(5, 40, 7, cv.c("soil", 2))
    # Fluted front relief panels & corner pilasters on stone trough (y=10..13)
    for px0 in (6, 19, 32):
        cv.fill_rect(px0, 10, 10, 3, cv.c("stone", 2))
        cv.hline(px0, px0 + 9, 10, cv.c("stone", 1))
        cv.hline(px0 + 1, px0 + 8, 12, cv.c("stone", 4))

    # Brimming lush foliage clusters across the entire planter top (y=1..9)
    tufts = [
        (6, 5, 3), (11, 4, 3), (16, 5, 3), (21, 4, 4),
        (26, 4, 4), (31, 5, 3), (36, 4, 3), (41, 5, 3),
    ]
    for tx, ty, r in tufts:
        draw_leaf_tuft(cv, tx, ty, r, "foliage", seed=tx * 13)
    # Cascading leaf tendrils spilling slightly over front stone bevel
    for cx_v in (9, 23, 38):
        cv.set_px(cx_v, 9, cv.c("foliage", 4))
        cv.set_px(cx_v + 1, 9, cv.c("foliage", 2))
        cv.set_px(cx_v, 10, cv.c("foliage", 1))

    # Vibrant crimson geranium clusters & pure white trumpet lilies with golden stamens
    geraniums = [(7, 4), (15, 3), (24, 3), (30, 5), (40, 4)]
    for gx, gy in geraniums:
        draw_flower_dot(cv, gx, gy, "red", cv.c("aka", 5))
    lilies = [(11, 3), (20, 4), (27, 5), (35, 3)]
    for lx, ly in lilies:
        cv.set_px(lx - 1, ly, cv.c("white", 6))
        cv.set_px(lx + 1, ly, cv.c("white", 5))
        cv.set_px(lx, ly - 1, cv.c("white", 6))
        cv.set_px(lx, ly + 1, cv.c("coolwhite", 3))
        cv.set_px(lx, ly, cv.c("yellow", 5))

    return cv


# ---------------------------------------------------------------------------
# 10. bd-v8-out-plaza-curved-stone-bench (3x1 = 48x16)
# ---------------------------------------------------------------------------

def make_plaza_curved_stone_bench(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 1, ramps)
    # Grounded contact shadow under bench & legs
    cv.rect_shadow(4, 10, 40, 5)

    # Three carved white-stone lion-paw pedestal legs (left x=6..9, mid x=22..25, right x=38..41)
    for lx in (6, 22, 38):
        cv.fill_rect(lx, 10, 4, 4, cv.c("stone", 4))
        cv.vline(lx, 10, 14, cv.c("stone", 0))
        cv.vline(lx + 3, 10, 14, cv.c("stone", 0))
        cv.hline(lx, lx + 3, 14, cv.c("stone", 0))
        # Carved lion-paw toes protruding forward at y=13
        cv.set_px(lx + 1, 13, cv.c("cream", 6))
        cv.set_px(lx + 2, 13, cv.c("cream", 5))

    # Molded pale limestone backrest with gentle central crest (x=5..42, y=1..7)
    cv.box34(5, 2, 38, 2, 5, "stone", grain="stone", seed=113)
    # Gentle raised central crest on backrest (x=16..31, y=1..2)
    cv.hline(16, 31, 1, cv.c("stone", 0))
    cv.hline(17, 30, 2, cv.c("white", 6))
    # Carved recessed panel details on backrest
    for px0 in (9, 20, 31):
        cv.fill_rect(px0, 4, 8, 2, cv.c("stone", 3))
        cv.hline(px0, px0 + 7, 4, cv.c("stone", 2))
        cv.hline(px0, px0 + 7, 6, cv.c("cream", 5))

    # Broad 3/4 pale stone seat slab projecting forward (x=3..44, y=7..10)
    cv.box34(3, 7, 42, 2, 2, "cream", grain="stone", seed=127)
    cv.hline(4, 38, 7, cv.c("white", 6))
    cv.hline(4, 43, 10, cv.c("stone", 0))  # crisp bottom edge of seat slab

    # Ornate dark wrought-iron scroll armrests on left (x=3..7) & right (x=40..44)
    dark_i = cv.c("kuro", 0)
    lit_i = cv.c("kuro", 4)
    for ax, curl_dx in ((4, 2), (43, -2)):
        cv.vline(ax, 4, 8, dark_i)
        cv.hline(min(ax, ax + curl_dx), max(ax, ax + curl_dx), 4, lit_i)
        cv.set_px(ax + curl_dx, 5, dark_i)
        cv.set_px(ax + curl_dx // 2, 6, cv.c("yellow", 4))  # brass scroll rivet

    # Trailing emerald ivy vine draping over right backrest corner down right leg (x=35..44, y=2..13)
    draw_leaf_tuft(cv, 39, 4, 2, "foliage", seed=131)
    draw_leaf_tuft(cv, 41, 7, 2, "foliage", seed=137)
    for ix, iy, idx in ((36, 3, 5), (37, 4, 6), (42, 9, 4), (41, 10, 5), (42, 11, 3), (41, 12, 2), (42, 13, 1)):
        cv.set_px(ix, iy, cv.c("foliage", idx))
    cv.set_px(39, 5, cv.c("pink", 5))

    return cv


# ---------------------------------------------------------------------------
# 11. bd-v8-out-guild-milestone-obelisk (1x2 = 16x32)
# ---------------------------------------------------------------------------

def make_guild_milestone_obelisk(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(1, 2, ramps)
    # Grounded shadow
    cv.ground_shadow(7.5, 27.5, 6.0, 2.8)

    # Stepped granite plinth at base (x=2..13, y=23..29)
    draw_ashlar_plinth(cv, 2, 23, 12, 2, 5, "stone", top_accent="concrete", seed=139)

    # Tapered 3/4 faceted granite obelisk shaft (y=7..23) + pyramidion tip (y=2..7)
    # Left lit facet (x=4..5), front face (x=6..9), right shaded facet (x=10..11)
    for y in range(7, 24):
        t = (y - 7) / 16.0
        lx = 5 if t < 0.45 else 4
        rx = 10 if t < 0.45 else 11
        cv.set_px(lx, y, cv.c("stone", 0))
        cv.set_px(rx, y, cv.c("stone", 0))
        for x in range(lx + 1, rx):
            if x == lx + 1:
                col = cv.c("concrete", 6 if y < 14 else 5)
            elif x == rx - 1:
                col = cv.c("concrete", 2)
            else:
                col = cv.c("stone", 4 if (x + y) % 5 != 0 else 5)
            cv.set_px(x, y, col)
    cv.hline(4, 11, 23, cv.c("stone", 0))

    # 3/4 Pyramidion tip (y=2..7, apex at x=7..8, y=2)
    cv.fill_poly([(7, 2), (5, 7), (8, 7)], cv.c("white", 5))
    cv.fill_poly([(8, 2), (8, 7), (10, 7)], cv.c("concrete", 3))
    cv.line(7, 2, 5, 7, cv.c("stone", 0))
    cv.line(8, 2, 10, 7, cv.c("stone", 0))
    cv.hline(6, 9, 7, cv.c("concrete", 6))
    cv.set_px(7, 3, cv.c("white", 6))

    # Inlaid gleaming brass compass star medallion on upper shaft (cx=7.5, cy=12)
    cv.fill_rect(6, 11, 4, 4, cv.c("blue", 2))
    # 4-point golden compass star
    cv.vline(7, 10, 15, cv.c("yellow", 4))
    cv.hline(5, 10, 12, cv.c("yellow", 4))
    cv.set_px(7, 12, cv.c("yellow", 5))
    cv.set_px(8, 12, cv.c("cream", 6))
    cv.set_px(7, 10, cv.c("yellow", 5))
    cv.set_px(10, 12, cv.c("cha", 3))

    # Chiseled distance notch grooves (non-glyph horizontal bevels)
    cv.hline(6, 9, 18, cv.c("stone", 2))
    cv.hline(6, 8, 20, cv.c("stone", 2))

    # Lush moss cushions & tiny yellow wildflower at base corners (y=24..29)
    for mx, my, idx in (
        (2, 27, 3), (3, 26, 4), (3, 27, 5), (4, 27, 4), (4, 28, 2),
        (10, 27, 3), (11, 26, 4), (11, 27, 2), (12, 28, 1),
    ):
        cv.set_px(mx, my, cv.c("moss", idx))
    cv.set_px(3, 25, cv.c("yellow", 5))

    return cv


# ---------------------------------------------------------------------------
# 12. bd-v8-out-crossroad-wooden-signpost (2x2 = 32x32)
# ---------------------------------------------------------------------------

def make_crossroad_wooden_signpost(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    # Grounded shadow
    cv.ground_shadow(15.5, 27.5, 8.5, 3.0)

    # Cobblestone & grass collar around post base (x=9..22, y=24..29)
    cv.cylinder34(15, 25, 6, 2, 4, "stone", rim_ramp="stone", seed=149)
    for gx, gy, idx in ((9, 27, 4), (10, 26, 5), (11, 28, 3), (20, 27, 4), (21, 28, 2)):
        cv.set_px(gx, gy, cv.c("foliage", idx))

    # Diagonal oak knee braces at base + sturdy chamfered oak post (x=14..17, y=3..26)
    cv.line(11, 25, 14, 21, cv.c("wood", 2))
    cv.line(19, 25, 17, 21, cv.c("wood", 1))
    cv.box34(14, 3, 4, 1, 23, "wood", grain="wood", seed=151)
    # Brass/iron cap finial atop post (y=1..3)
    cv.hline(13, 18, 3, cv.c("kuro", 1))
    cv.fill_rect(15, 1, 2, 2, cv.c("yellow", 4))
    cv.set_px(15, 1, cv.c("yellow", 5))

    # 1) Back-right angled stub arrow (y=4..7, x=17..24) for 4-way crossroad depth
    cv.fill_poly([(17, 4), (22, 4), (24, 5.5), (22, 7), (17, 7)], cv.c("wood", 3))
    cv.hline(17, 22, 4, cv.c("wood", 5))
    cv.hline(17, 22, 7, cv.c("wood", 0))

    # 2) Left pointing plaque with painted silver SWORD icon (x=2..14, y=6..12)
    l_pts = [(5, 6), (14, 6), (14, 12), (5, 12), (2, 9)]
    cv.fill_poly(l_pts, cv.c("cedar", 4))
    cv.hline(5, 14, 6, cv.c("cedar", 0))
    cv.hline(5, 13, 7, cv.c("cedar", 6))
    cv.hline(5, 14, 12, cv.c("cedar", 0))
    cv.line(5, 6, 2, 9, cv.c("cedar", 0))
    cv.line(2, 9, 5, 12, cv.c("cedar", 0))
    # Tiny sword icon (horizontal blade + gold crossguard, zero text!)
    cv.hline(5, 10, 9, cv.c("steel", 6))
    cv.hline(6, 10, 10, cv.c("steel", 3))
    cv.vline(11, 8, 10, cv.c("yellow", 5))
    cv.set_px(12, 9, cv.c("wood", 1))

    # 3) Right pointing plaque with painted golden INN MUG icon (x=17..29, y=8..14)
    r_pts = [(17, 8), (26, 8), (29, 11), (26, 14), (17, 14)]
    cv.fill_poly(r_pts, cv.c("cedar", 3))
    cv.hline(17, 26, 8, cv.c("cedar", 0))
    cv.hline(18, 25, 9, cv.c("cedar", 5))
    cv.hline(17, 26, 14, cv.c("cedar", 0))
    cv.line(26, 8, 29, 11, cv.c("cedar", 0))
    cv.line(29, 11, 26, 14, cv.c("cedar", 0))
    # Tiny ale mug icon with white foam head (x=20..23, y=9..12)
    cv.hline(20, 22, 9, cv.c("white", 6))
    cv.fill_rect(20, 10, 3, 3, cv.c("yellow", 4))
    cv.set_px(20, 10, cv.c("yellow", 5))
    cv.vline(23, 10, 11, cv.c("cha", 2))  # mug handle

    # 4) Lower-left forward-angled direction pointer (x=6..14, y=14..18)
    cv.fill_poly([(8, 14), (14, 14), (14, 18), (8, 18), (6, 16)], cv.c("wood", 4))
    cv.hline(8, 13, 14, cv.c("wood", 0))
    cv.hline(8, 13, 15, cv.c("cedar", 5))
    cv.hline(8, 14, 18, cv.c("wood", 0))
    cv.line(8, 14, 6, 16, cv.c("wood", 0))
    cv.line(6, 16, 8, 18, cv.c("wood", 0))

    # Wrought-iron bracket + hanging warm oil lantern on lower-right (x=18..25, y=16..24)
    cv.hline(18, 23, 16, cv.c("kuro", 0))
    cv.line(18, 19, 21, 16, cv.c("kuro", 2))
    cv.set_px(23, 17, cv.c("kuro", 0))
    draw_amber_lantern(cv, 23, 18, small=True)

    return cv


# ---------------------------------------------------------------------------
# 13. bd-v8-out-festival-bunting-arch (4x3 = 64x48, mode="arch")
# ---------------------------------------------------------------------------

def make_festival_bunting_arch(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(4, 3, ramps)
    # Outer pillar contact shadows ONLY in left (x=3..13) & right (x=50..60) columns — center is walkable!
    cv.rect_shadow(3, 39, 10, 7)
    cv.rect_shadow(50, 39, 10, 7)

    # Left & right carved stone foot plinths (y=37..45)
    draw_ashlar_plinth(cv, 3, 37, 10, 2, 6, "stone", top_accent="cream", seed=157)
    draw_ashlar_plinth(cv, 50, 37, 10, 2, 6, "stone", top_accent="cream", seed=163)

    # Tall chamfered timber posts on left (x=6..9) & right (x=53..56), y=7..38
    cv.box34(6, 7, 4, 1, 31, "wood", grain="wood", seed=167)
    cv.box34(53, 7, 4, 1, 31, "wood", grain="wood", seed=173)

    # Flower-wrapped spiral garlands around both timber posts
    for py, side in ((16, 0), (23, 1), (30, 0)):
        for px0 in (6, 53):
            draw_leaf_tuft(cv, px0 + (1 if side == 0 else 2), py, 2, "foliage", seed=px0 + py)
            f_ramp = "pink" if (py + px0) % 2 == 0 else "yellow"
            cv.set_px(px0 + (2 if side == 0 else 1), py, cv.c(f_ramp, 5))

    # Overhead arched timber crossbeam & diagonal knee braces (x=3..60, y=3..15)
    # Diagonal braces tucked into outer upper corners (above y=21)
    for step in range(8):
        cv.fill_rect(10 + step, 18 - step, 2, 2, cv.c("wood", 3 if step < 4 else 4))
        cv.set_px(10 + step, 17 - step, cv.c("wood", 0))
        cv.fill_rect(51 - step, 18 - step, 2, 2, cv.c("wood", 2 if step < 4 else 3))
        cv.set_px(52 - step, 19 - step, cv.c("wood", 0))

    # Main 3/4 arched lintel beam spanning x=3..60, gently rising in the middle
    for x in range(3, 61):
        u = (x - 31.5) / 28.5
        arch_y = int(round(4.5 + 3.5 * (u * u)))
        cv.set_px(x, arch_y, cv.c("wood", 0))
        cv.set_px(x, arch_y + 1, cv.c("cedar", 6 if x < 36 else 5))
        cv.set_px(x, arch_y + 2, cv.c("cedar", 4))
        cv.set_px(x, arch_y + 3, cv.c("wood", 3))
        cv.set_px(x, arch_y + 4, cv.c("wood", 0))
    # Post cap finials on left & right
    for fx in (7, 54):
        cv.fill_rect(fx, 4, 2, 3, cv.c("yellow", 4))
        cv.set_px(fx, 4, cv.c("yellow", 5))

    # Lush greenery garland swags across the arch beam
    for gx in range(9, 55, 4):
        u = (gx - 31.5) / 26.0
        gy = int(round(8.0 + 2.8 * (u * u) + (1 if (gx // 4) % 2 == 0 else 0)))
        draw_leaf_tuft(cv, gx, gy, 2, "foliage", seed=gx * 5)

    # Central royal festival sun/crest medallion at arch apex (x=28..35, y=2..9)
    cv.fill_ellipse(31.5, 5.5, 4.2, 3.8, cv.c("red", 3))
    cv.stroke_ellipse(31.5, 5.5, 4.4, 4.0, cv.c("yellow", 4))
    cv.fill_ellipse(31.5, 5.5, 2.0, 2.0, cv.c("yellow", 5))
    cv.set_px(31, 5, cv.c("cream", 6))

    # Drooping cord with alternating red-blue-gold triangular festival pennants (all above y=22!)
    pennant_ramps = ["red", "yellow", "blue", "red", "yellow", "blue", "red", "yellow", "blue"]
    for idx_p, px_c in enumerate(range(12, 53, 5)):
        u = (px_c - 31.5) / 22.0
        cord_y = int(round(14.5 - 3.2 * (u * u)))
        # Cord segments
        cv.hline(px_c - 2, px_c + 2, cord_y, cv.c("straw", 4))
        pr = pennant_ramps[idx_p % len(pennant_ramps)]
        # Crisp 4px-wide x 5px-tall triangular pennant
        tri = [(px_c - 2, cord_y + 1), (px_c + 2, cord_y + 1), (px_c, cord_y + 5)]
        cv.fill_poly(tri, cv.c(pr, 4))
        cv.set_px(px_c - 1, cord_y + 1, cv.c(pr, 5))
        cv.line(px_c + 2, cord_y + 1, px_c, cord_y + 5, cv.c(pr, 1))

    # Four warm glowing festival lanterns hung symmetrically under the arch (y=12..21, well clear of head height)
    for lx, ly in ((14, 13), (25, 16), (38, 16), (49, 13)):
        cv.vline(lx, ly - 2, ly, cv.c("kuro", 1))
        draw_amber_lantern(cv, lx, ly, small=True)

    return cv


# ---------------------------------------------------------------------------
# 14. bd-v8-out-town-bell-belfry-stand (2x3 = 32x48)
# ---------------------------------------------------------------------------

def make_town_bell_belfry_stand(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 3, ramps)
    # Grounded shadow
    cv.rect_shadow(3, 37, 26, 9)

    # Heavy ashlar stone plinth base in bottom tile (x=3..28, y=34..45)
    draw_ashlar_plinth(cv, 3, 34, 26, 3, 8, "stone", top_accent="cream", seed=179)

    # Sturdy twin oak belfry uprights (x=6..9 and x=22..25, y=13..35) + diagonal braces
    cv.box34(6, 13, 4, 1, 22, "wood", grain="wood", seed=181)
    cv.box34(22, 13, 4, 1, 22, "wood", grain="wood", seed=191)
    # Knee braces top & bottom + iron gusset bolts
    cv.line(10, 18, 13, 14, cv.c("wood", 3))
    cv.line(21, 18, 18, 14, cv.c("wood", 2))
    cv.line(10, 31, 12, 34, cv.c("wood", 3))
    cv.line(21, 31, 19, 34, cv.c("wood", 2))
    for bx, by in ((7, 16), (23, 16), (7, 33), (23, 33)):
        cv.set_px(bx, by, cv.c("steel", 5))
        cv.set_px(bx + 1, by, cv.c("steel", 1))

    # Iron yoke bar + large cast-bronze town alarm bell (x=11..20, y=15..28)
    cv.hline(10, 21, 15, cv.c("kuro", 1))
    cv.fill_rect(14, 14, 4, 3, cv.c("kuro", 3))
    # Flared bronze bell profile: crown (y=17..19, w=6), waist (y=20..23, w=8), sound-bow lip (y=24..26, w=10)
    bell_rows = [
        (17, 13, 18),
        (18, 12, 19),
        (19, 12, 19),
        (20, 12, 19),
        (21, 12, 19),
        (22, 11, 20),
        (23, 11, 20),
        (24, 10, 21),
        (25, 10, 21),
    ]
    for by, xa, xb in bell_rows:
        for x in range(xa, xb + 1):
            u = (x - xa) / max(1, xb - xa)
            if x == xa or x == xb:
                col = cv.c("cha", 0)
            elif u < 0.28:
                col = cv.c("yellow", 5 if by >= 23 else 4)
            elif u < 0.52:
                col = cv.c("cha", 6 if by == 24 else 5)
            elif u < 0.78:
                col = cv.c("cha", 3)
            else:
                col = cv.c("midori", 2) if by == 24 else cv.c("cha", 1)
            cv.set_px(x, by, col)
    # Elliptical bottom rim + dark interior + bronze clapper ball
    cv.hline(10, 21, 26, cv.c("cha", 0))
    cv.hline(12, 19, 27, cv.c("cha", 1))
    cv.fill_rect(15, 27, 2, 2, cv.c("yellow", 3))
    cv.set_px(15, 28, cv.c("cha", 0))

    # Braided hemp pull rope hanging from yoke wheel down right side (x=20, y=16..37)
    for ry in range(16, 38):
        cv.set_px(20, ry, cv.c("straw", 5 if ry % 2 == 0 else 3))
    cv.stroke_ellipse(20.0, 38.0, 1.2, 1.5, cv.c("straw", 4))

    # 3/4 Shingled gable roof in dark slate kawara + cedar bargeboards (x=2..29, y=2..14)
    roof = [(5, 3), (26, 3), (29, 12), (2, 12)]
    cv.fill_poly(roof, cv.c("kawara", 3))
    for y in range(3, 13):
        row = (y - 3) // 2
        for x in range(2, 30):
            if cv.get_px(x, y) == cv.c("kawara", 3):
                if (y - 3) % 2 == 1:
                    cv.set_px(x, y, cv.c("kawara", 5 if x < 18 else 4))
                elif (x + row * 2) % 4 == 0:
                    cv.set_px(x, y, cv.c("kawara", 1))
                elif x < 14 and y <= 7:
                    cv.set_px(x, y, cv.c("kawara", 6))
    cv.hline(5, 26, 2, cv.c("kawara", 0))
    cv.hline(6, 25, 3, cv.c("kawara", 6))
    cv.line(5, 3, 2, 12, cv.c("wood", 0))
    cv.line(26, 3, 29, 12, cv.c("wood", 0))
    cv.hline(2, 29, 13, cv.c("cedar", 4))
    cv.hline(2, 29, 14, cv.c("wood", 0))
    # Copper roof finial at center ridge
    cv.vline(15, 1, 2, cv.c("midori", 5))
    cv.set_px(16, 2, cv.c("midori", 2))

    return cv


# ---------------------------------------------------------------------------
# 15. bd-v8-out-topiary-spiral-cypress (1x3 = 16x48)
# ---------------------------------------------------------------------------

def make_topiary_spiral_cypress(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(1, 3, ramps)
    # Grounded shadow
    cv.ground_shadow(7.5, 43.5, 5.8, 2.5)

    # Terracotta-and-stone royal garden urn in bottom tile (x=2..13, y=34..45)
    draw_ashlar_plinth(cv, 3, 42, 10, 1, 3, "stone", top_accent="cream", seed=193)
    # Sculpted warm terracotta urn belly (y=36..42) with gilded relief band
    cv.cylinder34(7, 35, 5, 2, 7, "rooftile", rim_ramp="cream", liquid_ramp="soil", seed=197)
    cv.hline(3, 11, 38, cv.c("yellow", 4))
    cv.set_px(5, 38, cv.c("yellow", 5))
    cv.set_px(10, 38, cv.c("cha", 2))

    # Short woody cypress stem rising from urn soil (x=7..8, y=30..35)
    cv.vline(7, 30, 35, cv.c("wood", 4))
    cv.vline(8, 30, 35, cv.c("wood", 1))

    # Spirally trimmed emerald cypress topiary (y=3..31) — clustered leaf tufts, NOT flat smooth cone!
    # 4 distinct diagonal spiral ribbon coils ascending around central axis
    spiral_coils = [
        # Bottom widest coil (y=24..31)
        [(5, 29, 3), (8, 28, 3), (10, 27, 3), (6, 26, 2)],
        # Second spiral coil (y=18..24)
        [(4, 22, 2), (7, 21, 3), (10, 20, 2), (8, 19, 2)],
        # Third spiral coil (y=11..17)
        [(5, 15, 2), (8, 14, 3), (10, 13, 2), (7, 12, 2)],
        # Top crown finial coil (y=4..10)
        [(6, 9, 2), (8, 8, 2), (7, 6, 2), (7, 4, 1)],
    ]
    for tier_idx, coil in enumerate(spiral_coils):
        # Deep interior woody/shadow core between coils so diagonal spiral cut is crisp!
        if tier_idx < 3:
            gy = 24 - tier_idx * 6
            cv.line(4 + tier_idx // 2, gy + 1, 11 - tier_idx // 2, gy - 1, cv.c("foliage", 0), thick=2)
        for tx, ty, r in coil:
            draw_leaf_tuft(cv, tx, ty, r, "foliage", seed=tx * 17 + ty * 3)

    # Extra crisp spiral groove shadow cuts & sunlit emerald leaf tips (`green` + `foliage[6]`)
    for gx0, gy0, gx1, gy1 in ((4, 25, 11, 23), (5, 18, 10, 16), (5, 11, 9, 10)):
        cv.line(gx0, gy0, gx1, gy1, cv.c("foliage", 0))
    for lx, ly in ((4, 28), (5, 21), (5, 14), (6, 8), (7, 3)):
        cv.set_px(lx, ly, cv.c("foliage", 6))
        cv.set_px(lx + 1, ly + 1, cv.c("green", 4))

    return cv


# ---------------------------------------------------------------------------
# 16. bd-v8-out-rose-trellis-pergola (3x3 = 48x48, mode="arch")
# ---------------------------------------------------------------------------

def make_rose_trellis_pergola(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 3, ramps)
    # Outer trellis pier shadows ONLY in left (x=3..12) & right (x=35..44) — center path (x=14..33) walkable!
    cv.rect_shadow(3, 40, 9, 6)
    cv.rect_shadow(35, 40, 9, 6)

    # Stone foot blocks on left & right (y=40..45)
    draw_ashlar_plinth(cv, 3, 40, 9, 1, 4, "stone", top_accent="cream", seed=199)
    draw_ashlar_plinth(cv, 35, 40, 9, 1, 4, "stone", top_accent="cream", seed=211)

    # Whitewashed cedar trellis piers on left (x=4..11) & right (x=36..43), y=12..40
    w_dark = cv.c("coolwhite", 0)
    w_sh = cv.c("cream", 2)
    w_mid = cv.c("white", 4)
    w_hi = cv.c("white", 6)

    for px0 in (4, 36):
        # Twin vertical corner stiles per side pier (3/4 depth with dark contour!)
        for sx in (px0, px0 + 6):
            cv.vline(sx, 12, 40, w_dark)
            cv.vline(sx + 1, 12, 40, w_hi if sx == px0 else w_mid)
            cv.vline(sx + 2, 12, 40, w_dark)
        # Criss-cross diamond lattice slats inside pier
        for ly in range(14, 39, 6):
            cv.line(px0 + 2, ly, px0 + 6, ly + 4, w_mid)
            cv.line(px0 + 6, ly, px0 + 2, ly + 4, w_sh)

    # Overhead arched 3/4 pergola rafters & purlins (x=1..46, y=3..15)
    # Projecting rafter tails on left & right + arched crossbeams (with crisp dark edge)
    for rx in range(4, 44, 5):
        cv.vline(rx - 1, 4, 14, w_dark)
        cv.vline(rx, 4, 13, w_hi)
        cv.vline(rx + 1, 4, 14, w_dark)
        cv.set_px(rx, 3, w_dark)
        cv.set_px(rx, 14, w_dark)  # rafter tail shadow
    # Front & back main pergola beams with gentle arch clearance (center bottom <= y=15)
    for x in range(1, 47):
        u = (x - 23.5) / 22.5
        by = int(round(6.0 + 3.0 * (u * u)))
        cv.set_px(x, by, w_dark)
        cv.set_px(x, by + 1, w_hi)
        cv.set_px(x, by + 2, w_mid)
        cv.set_px(x, by + 3, w_dark)

    # Lush green climbing foliage blanketing top arch & weaving down both side trellises
    top_tufts = [
        (6, 9, 3), (11, 7, 3), (16, 6, 4), (22, 6, 4), (27, 6, 4),
        (33, 7, 3), (38, 8, 3), (42, 10, 3),
    ]
    side_tufts = [
        (5, 16, 3), (9, 21, 3), (6, 27, 3), (9, 33, 2), (6, 37, 2),
        (41, 16, 3), (38, 22, 3), (41, 28, 3), (38, 34, 2), (41, 38, 2),
    ]
    for tx, ty, r in top_tufts + side_tufts:
        draw_leaf_tuft(cv, tx, ty, r, "foliage", seed=tx * 11 + ty * 7)

    # Blooming crimson & blush-pink climbing roses studded across foliage
    crimson_roses = [
        (8, 8), (14, 6), (20, 5), (25, 7), (31, 6), (37, 8),
        (6, 15), (9, 22), (6, 28), (8, 35),
        (41, 17), (38, 23), (41, 29), (39, 36),
    ]
    for rx, ry in crimson_roses:
        draw_flower_dot(cv, rx, ry, "red", cv.c("aka", 5))
    pink_buds = [(17, 8), (28, 5), (7, 19), (40, 20), (7, 32), (40, 33)]
    for bx, by in pink_buds:
        cv.set_px(bx, by, cv.c("pink", 5))
        cv.set_px(bx + 1, by, cv.c("pink", 3))

    return cv


# ---------------------------------------------------------------------------
# 17. bd-v8-out-pigeon-fountain-drinking (1x2 = 16x32)
# ---------------------------------------------------------------------------

def make_pigeon_fountain_drinking(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(1, 2, ramps)
    # Grounded shadow
    cv.ground_shadow(7.5, 27.5, 6.0, 2.6)

    # Stepped stone base & iron catch-drain grate at bottom (x=2..13, y=24..29)
    draw_ashlar_plinth(cv, 2, 24, 12, 2, 4, "stone", top_accent="cream", seed=223)
    cv.fill_rect(6, 25, 4, 1, cv.c("steel", 1))  # small floor drain grate

    # Fluted arched stone back-stele (x=4..11, y=7..24) with molded cornice cap
    cv.box34(4, 8, 8, 2, 16, "stone", grain="stone", seed=227)
    cv.hline(3, 12, 8, cv.c("stone", 0))
    cv.hline(4, 11, 9, cv.c("cream", 6))

    # Protruding 3/4 semicircular stone drinking bowl at waist height (cx=7.5, y=18..22)
    cv.fill_ellipse(7.5, 20.5, 5.2, 2.5, cv.c("stone", 0))
    cv.fill_ellipse(7.5, 20.0, 4.5, 2.0, cv.c("stone", 3))
    cv.fill_ellipse(7.5, 18.5, 5.2, 2.2, cv.c("cream", 5))
    cv.stroke_ellipse(7.5, 18.5, 5.3, 2.3, cv.c("stone", 0))
    # Sparkling blue water inside drinking bowl
    cv.fill_ellipse(7.5, 18.5, 3.8, 1.3, cv.c("glass", 4))
    cv.hline(6, 8, 18, cv.c("teal", 5))
    cv.set_px(7, 18, cv.c("white", 6))

    # Brass lion-head spout on stele (x=6..9, y=12..14) + glistening water stream into bowl
    cv.fill_rect(6, 12, 4, 3, cv.c("yellow", 4))
    cv.set_px(6, 12, cv.c("yellow", 5))
    cv.set_px(9, 14, cv.c("cha", 2))
    cv.set_px(7, 13, cv.c("cha", 1))
    # Arcing water stream (y=14..18)
    for wy in range(14, 19):
        cv.set_px(7, wy, cv.c("white", 6) if wy % 2 == 0 else cv.c("glass", 6))
        if wy >= 16:
            cv.set_px(8, wy, cv.c("glass", 5))

    # Crisp perched white dove/pigeon atop the stone cornice cap (x=4..12, y=2..8)
    # Soft slate-marble dark contour around the white plumage so it pops against any background!
    d_edge = cv.c("coolwhite", 0)
    cv.fill_poly([(6, 2), (8, 2), (11, 5), (12, 7), (6, 7), (5, 4)], d_edge)
    cv.set_px(7, 8, cv.c("orange", 4))
    cv.set_px(9, 8, cv.c("orange", 3))
    cv.fill_rect(7, 5, 3, 2, cv.c("white", 6))
    cv.set_px(6, 5, cv.c("white", 5))
    cv.set_px(9, 6, cv.c("coolwhite", 3))  # folded wing shade
    cv.set_px(10, 6, cv.c("coolwhite", 4))
    cv.set_px(11, 6, cv.c("white", 5))      # tail feather glint
    cv.fill_rect(6, 3, 2, 2, cv.c("white", 6))
    cv.set_px(4, 4, cv.c("orange", 4))      # tiny beak facing left
    cv.set_px(6, 3, cv.c("ink", 0))         # crisp dark eye dot

    return cv


# ---------------------------------------------------------------------------
# 18. bd-v8-out-herald-stage-podium (3x2 = 48x32)
# ---------------------------------------------------------------------------

def make_herald_stage_podium(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    # Grounded rectangular shadow
    cv.rect_shadow(2, 22, 44, 9)

    # Left 3-step stone & oak side stairs leading onto podium (x=2..10, y=16..28)
    draw_ashlar_plinth(cv, 2, 23, 8, 2, 4, "stone", top_accent="cream", seed=229)
    draw_ashlar_plinth(cv, 5, 19, 6, 2, 4, "stone", top_accent="cream", seed=233)
    cv.box34(8, 16, 4, 2, 3, "wood", grain="wood", seed=239)

    # Main raised town-crier stage: ashlar stone foundation + 3/4 oak plank deck (x=10..44, y=12..29)
    draw_ashlar_plinth(cv, 10, 19, 35, 1, 9, "stone", top_accent="cream", seed=241)
    cv.box34(10, 12, 35, 6, 3, "cedar", grain="wood", seed=251)
    # Crisp 3/4 deck plank seams & brass corner brackets
    for px in range(15, 43, 6):
        cv.vline(px, 13, 17, cv.c("wood", 3))
    for bx in (11, 43):
        cv.set_px(bx, 13, cv.c("yellow", 5))
        cv.set_px(bx, 17, cv.c("yellow", 4))

    # Rich crimson-and-gold scalloped royal bunting draped across stage front (x=12..42, y=18..27)
    for sw_x in (13, 23, 33):
        # Scalloped crimson swag (w=9, h=7)
        for dx in range(9):
            drop = int(round(5.5 * math.sin(math.pi * (dx + 0.5) / 9.0)))
            x = sw_x + dx
            for dy in range(drop + 1):
                y = 18 + dy
                if dy == drop:
                    col = cv.c("yellow", 4 if dx < 5 else 3)  # golden fringe border
                elif dy == 0:
                    col = cv.c("maple", 1)
                else:
                    col = cv.c("red", 4 if dx < 4 else (3 if dx < 7 else 2))
                cv.set_px(x, y, col)
        # Golden rosette & tassel between swags
        cv.fill_rect(sw_x - 1, 18, 2, 2, cv.c("yellow", 5))
        cv.vline(sw_x, 20, 23, cv.c("yellow", 3))
    cv.fill_rect(41, 18, 2, 2, cv.c("yellow", 4))
    cv.vline(42, 20, 23, cv.c("yellow", 3))

    # Centered angled oak lectern (x=23..30, y=5..16) with open proclamation parchment & red seal
    cv.box34(24, 9, 5, 1, 7, "darkwood", grain="wood", seed=257)
    # Slanted lectern desk top (x=22..30, y=5..9)
    cv.fill_poly([(23, 5), (30, 5), (31, 9), (22, 9)], cv.c("wood", 4))
    cv.hline(23, 30, 5, cv.c("wood", 0))
    cv.hline(22, 31, 9, cv.c("wood", 0))
    # Open cream parchment sheet with crimson wax seal (asymmetric scroll lines, zero text!)
    cv.fill_rect(24, 6, 5, 3, cv.c("cream", 6))
    cv.hline(25, 27, 6, cv.c("cream", 3))
    cv.hline(25, 26, 7, cv.c("cream", 2))
    cv.set_px(28, 8, cv.c("red", 4))

    # Right corner: tall brass herald trumpet-banner stand flying royal crimson-azure tabard (x=34..45, y=1..16)
    b_dark = cv.c("cha", 0)
    cv.vline(36, 2, 15, b_dark)
    cv.vline(37, 2, 15, cv.c("yellow", 5))
    cv.vline(38, 2, 15, cv.c("cha", 2))
    cv.set_px(37, 1, b_dark)
    # Horizontal brass herald horn extending right with dark bronze contour (x=34..45, y=2..6)
    cv.hline(34, 43, 3, b_dark)
    cv.hline(35, 43, 4, cv.c("yellow", 5))
    cv.hline(35, 37, 5, b_dark)
    cv.set_px(34, 4, b_dark)
    # Flared brass trumpet bell at x=43..45, y=2..6
    cv.fill_rect(43, 2, 3, 5, b_dark)
    cv.vline(43, 3, 5, cv.c("yellow", 4))
    cv.vline(44, 3, 5, cv.c("yellow", 5))
    cv.set_px(44, 5, cv.c("cha", 3))
    # Hanging royal heraldic tabard banner (x=38..43, y=5..13, swallowtail bottom)
    cv.fill_rect(38, 5, 5, 7, cv.c("red", 3))
    cv.fill_rect(40, 6, 2, 4, cv.c("blue", 3))
    cv.vline(38, 5, 12, cv.c("yellow", 4))
    cv.vline(42, 5, 12, cv.c("yellow", 3))
    cv.vline(43, 5, 12, b_dark)
    cv.set_px(38, 12, cv.c("red", 2))
    cv.set_px(39, 13, b_dark)
    cv.set_px(42, 12, cv.c("red", 2))
    cv.set_px(42, 13, b_dark)
    cv.set_px(40, 8, cv.c("yellow", 5))  # central gold star dot

    return cv


# ---------------------------------------------------------------------------
# Metadata & Execution Manifest
# ---------------------------------------------------------------------------

SPECS: list[tuple[dict, object]] = [
    (
        {
            "id": "bd-v8-out-hero-griffin-fountain",
            "name": "왕도 황금 그리핀 이단 대분수대",
            "desc": "맑은 청록빛 물이 흐르는 팔각 석조 수조 위에 황금 그리핀상이 솟은 이단 대분수대",
            "w": 4,
            "h": 4,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["분수대", "그리핀", "광장", "기념물", "왕도"],
        },
        make_hero_griffin_fountain,
    ),
    (
        {
            "id": "bd-v8-out-goddess-blessing-statue",
            "name": "화관과 성배 수호여신 대리석 기념상",
            "desc": "꽃 공물이 놓인 석조 기단 위에서 황금 성배와 화관을 든 백대리석 수호여신상",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["여신상", "동상", "대리석", "광장", "기념상"],
        },
        make_goddess_blessing_statue,
    ),
    (
        {
            "id": "bd-v8-out-sundial-astrolabe-plinth",
            "name": "황동 해시계와 방위각 팔각 석조 기단",
            "desc": "정교한 황동 해시계 원판과 삼각 그림자침을 얹은 팔각 조각 석조 기단",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["해시계", "석조기단", "황동", "광장", "천문"],
        },
        make_sundial_astrolabe_plinth,
    ),
    (
        {
            "id": "bd-v8-out-town-clock-pillar-gold",
            "name": "왕도 광장 황금 사면 시계기둥",
            "desc": "호박빛 쌍등과 황금 테두리 원형 시계판을 갖춘 왕도 광장 주철 시계기둥",
            "w": 2,
            "h": 4,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["시계탑", "시계기둥", "광장", "가로등", "왕도"],
        },
        make_town_clock_pillar_gold,
    ),
    (
        {
            "id": "bd-v8-out-royal-proclamation-board",
            "name": "청기와 처마 왕실 칙령 공고판",
            "desc": "푸른 기와 지붕과 왕실 문장 아래 밀랍 인장 칙령문을 붙인 참나무 공고판",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["공고판", "칙령", "왕실", "광장", "청기와"],
        },
        make_royal_proclamation_board,
    ),
    (
        {
            "id": "bd-v8-out-stone-arch-well-canopy",
            "name": "붉은 기와 도르래 마을 돌우물",
            "desc": "붉은 기와 맞배지붕과 무쇠 도르래 두레박이 달린 둥근 자갈돌 마을 우물",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["돌우물", "우물", "두레박", "마을", "기와"],
        },
        make_stone_arch_well_canopy,
    ),
    (
        {
            "id": "bd-v8-out-wrought-gaslight-double",
            "name": "호박빛 유리구 주철 쌍등 가로등",
            "desc": "덩굴무늬 주철 팔 양쪽에 따뜻한 호박빛 유리 등불 두 개를 매단 가로등",
            "w": 1,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["가로등", "쌍등", "주철", "등불", "광장"],
        },
        make_wrought_gaslight_double,
    ),
    (
        {
            "id": "bd-v8-out-marble-lion-guardian-pair",
            "name": "왕국 방패 짚은 백석 수호사자상",
            "desc": "다듬은 석조 기단 위에서 황금 왕국 방패에 앞발을 얹은 백석 수호사자상",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["사자상", "수호상", "백석", "왕국", "기념물"],
        },
        make_marble_lion_guardian_pair,
    ),
    (
        {
            "id": "bd-v8-out-floral-stone-planter-long",
            "name": "붉은 제라늄과 백합 석조 긴화분",
            "desc": "푸른 잎사귀와 진홍 제라늄, 순백 백합이 풍성하게 피어난 직사각 석조 화분",
            "w": 3,
            "h": 1,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "organic",
            "tags": ["화분", "제라늄", "백합", "꽃", "광장"],
        },
        make_floral_stone_planter_long,
    ),
    (
        {
            "id": "bd-v8-out-plaza-curved-stone-bench",
            "name": "담쟁이 넝쿨 주철 팔걸이 광장 돌벤치",
            "desc": "주철 소용돌이 팔걸이와 사자발 다리에 담쟁이 넝쿨이 드리운 광장 돌벤치",
            "w": 3,
            "h": 1,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["돌벤치", "벤치", "휴식", "담쟁이", "광장"],
        },
        make_plaza_curved_stone_bench,
    ),
    (
        {
            "id": "bd-v8-out-guild-milestone-obelisk",
            "name": "황금 나침반 별 왕도 가도 이정석",
            "desc": "이끼 낀 화강암 받침 위로 황금 나침반 별을 상감한 뾰족한 가도 이정석",
            "w": 1,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["이정석", "오벨리스크", "나침반", "가도", "왕도"],
        },
        make_guild_milestone_obelisk,
    ),
    (
        {
            "id": "bd-v8-out-crossroad-wooden-signpost",
            "name": "검과 여관 그림패 사거리 참나무 이정표",
            "desc": "검과 맥주잔 그림패가 네 방향을 가리키고 등불이 매달린 참나무 사거리 이정표",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["이정표", "사거리", "참나무", "등불", "길안내"],
        },
        make_crossroad_wooden_signpost,
    ),
    (
        {
            "id": "bd-v8-out-festival-bunting-arch",
            "name": "삼색 축제 깃발과 등불 마을 환영아치",
            "desc": "꽃넝쿨 기둥 사이에 삼색 깃발과 따뜻한 등불을 드리운 보행 가능 환영아치",
            "w": 4,
            "h": 3,
            "foot_h": 1,
            "mode": "arch",
            "gate_kind": "structure",
            "tags": ["환영아치", "축제", "깃발", "등불", "마을입구"],
        },
        make_festival_bunting_arch,
    ),
    (
        {
            "id": "bd-v8-out-town-bell-belfry-stand",
            "name": "경보 청동종 매달린 석조기단 종루",
            "desc": "석조 기단과 기와지붕 목조 틀 안에 밧줄 달린 청동 경보종을 매단 종루",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["종루", "청동종", "경보종", "광장", "마을"],
        },
        make_town_bell_belfry_stand,
    ),
    (
        {
            "id": "bd-v8-out-topiary-spiral-cypress",
            "name": "나선 조형 상록수 왕궁 정원 화분",
            "desc": "테라코타 석조 단지 위에 나선형 잎사귀 층으로 다듬어 심은 왕궁 상록수",
            "w": 1,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "organic",
            "tags": ["상록수", "조형수", "정원", "화분", "왕궁"],
        },
        make_topiary_spiral_cypress,
    ),
    (
        {
            "id": "bd-v8-out-rose-trellis-pergola",
            "name": "붉은 덩굴장미 아치 정원 퍼걸러",
            "desc": "하얀 격자 기둥과 지붕 위로 초록 덩굴과 진홍 장미가 만발한 정원 퍼걸러",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "arch",
            "gate_kind": "structure",
            "tags": ["퍼걸러", "덩굴장미", "정원아치", "장미", "산책로"],
        },
        make_rose_trellis_pergola,
    ),
    (
        {
            "id": "bd-v8-out-pigeon-fountain-drinking",
            "name": "사자머리 물줄기 광장 석조 식수대",
            "desc": "황동 사자머리 토수구에서 푸른 물이 흐르고 흰 비둘기가 앉은 석조 식수대",
            "w": 1,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["식수대", "비둘기", "사자머리", "광장", "석조"],
        },
        make_pigeon_fountain_drinking,
    ),
    (
        {
            "id": "bd-v8-out-herald-stage-podium",
            "name": "진홍 휘장과 나팔기 광장 포고 연단",
            "desc": "진홍 금빛 휘장을 두른 단상 위에 독서대와 황동 나팔기를 세운 포고 연단",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["연단", "단상", "포고", "휘장", "광장"],
        },
        make_herald_stage_podium,
    ),
]


def main() -> None:
    ramps, allowed_rgb, _ = load_ramps("fable-city.json")
    items: list[dict] = [meta for meta, _ in SPECS]

    # Validate metadata rules + explicit W06 beodeul_city checks
    validate_worker_meta(items, 18, "beodeul_city")
    seen_descs: set[str] = set()
    required_keys = {"id", "name", "desc", "w", "h", "foot_h", "mode", "gate_kind", "tags"}
    for it in items:
        if set(it.keys()) != required_keys:
            raise RuntimeError(f"Key mismatch on {it['id']}: {set(it.keys())}")
        if it["desc"] in seen_descs:
            raise RuntimeError(f"Duplicate desc on {it['id']}: {it['desc']}")
        seen_descs.add(it["desc"])
        hay = " ".join([it["name"], it["desc"], *it["tags"]])
        for fw in FORBIDDEN_BEODEUL_EXTRA:
            if fw in hay:
                raise RuntimeError(f"Forbidden beodeul_city word '{fw}' in {it['id']}")

    results: list[dict] = []
    for meta, fn in SPECS:
        cv: Canvas = fn(ramps)  # type: ignore[operator]
        if (cv.w, cv.h) != (meta["w"] * 16, meta["h"] * 16):
            raise RuntimeError(f"Dimension mismatch for {meta['id']}: {(cv.w, cv.h)}")
        rep = save_and_verify(cv, PIECES_DIR, meta["id"], allowed_rgb, min_colors=8)
        results.append(rep)
        print(
            f"[OK] {rep['id']:<38} {rep['width']:>2}x{rep['height']:<2} "
            f"colors={rep['colors']:>2} sha={rep['sha']}"
        )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n[W06 DONE] {len(results)}/18 sprites verified & saved; metadata -> {META_PATH}")


if __name__ == "__main__":
    main()
