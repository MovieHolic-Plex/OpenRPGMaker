#!/usr/bin/env python3
"""Worker W17 — `fantasy-ogv2-280` Track 6 (`sky_island`):
Sky Island, Cloud Sanctuary & Aether Airship Dock (20 sprites).

Palette lock: `sky-island.json` via `load_ramps("sky-island.json")`.
All 20 sprites strictly pass `save_and_verify(..., min_colors=10)` (`pv=0`, `av=0`,
`#000000=0px`, binary alpha 0/255, material-native dark contours, zero Latin text/numbers)
and `validate_worker_meta(items, 20, "sky_island")`.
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

OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-280" / "track6-sky"
PIECES_DIR = OUT_DIR / "pieces"
META_PATH = OUT_DIR / "meta_w17.json"


# ---------------------------------------------------------------------------
# Shared Sky Island, Cloud Marble, Gilded Brass & Cyan-Aether Craft Helpers
# ---------------------------------------------------------------------------
def marble_plinth(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    seed: int = 11,
    gold_trim: bool = True,
    azure_inlay: bool = False,
) -> None:
    """Sunlit 3/4 white cloud-marble plinth with cool blue veining, stone contour, and gilt molding."""
    cv.box34(x0, y0, w, top_h, front_h, "white", seed=seed, grain="stone")
    y_lip = y0 + top_h
    y_bot = y0 + top_h + front_h - 1

    # Crisp dark stone outer contour so pure white marble reads sharply on bright cloud tiles
    cv.hline(x0, x0 + w - 1, y0, cv.c("stone", 1))
    cv.hline(x0, x0 + w - 1, y_bot, cv.c("stone", 0))
    cv.vline(x0, y0, y_bot, cv.c("stone", 0))
    cv.vline(x0 + w - 1, y0, y_bot, cv.c("stone", 0))

    # Top plane cool-marble veining & specular highlights
    for y in range(y0 + 1, y_lip):
        for x in range(x0 + 1, x0 + w - 1):
            hv = h2d(x, y, seed + 3)
            if y == y_lip - 1:
                cv.set_px(x, y, cv.c("white", 6))
            elif (x + y * 2 + seed) % 9 == 0:
                cv.set_px(x, y, cv.c("coolwhite", 3))
            elif hv % 7 == 0:
                cv.set_px(x, y, cv.c("white", 6))
            else:
                cv.set_px(x, y, cv.c("white", 5 if x < x0 + (w * 2) // 3 else 4))

    # Front face marble ashlar blocks, subtle cool shadows & optional gold molding
    for y in range(y_lip, y_bot):
        ry = y - y_lip
        for x in range(x0 + 1, x0 + w - 1):
            hv = h2d(x, y, seed + 19)
            right_sh = 1 if x >= x0 + (w * 3) // 4 else 0
            bot_sh = 1 if ry >= max(1, (front_h * 2) // 3) else 0
            idx = max(1, 4 - right_sh - bot_sh)
            if (x - x0 + (ry // 3) * 4) % 7 == 0:
                cv.set_px(x, y, cv.c("coolwhite", max(1, idx - 1)))
            elif hv % 11 == 0:
                cv.set_px(x, y, cv.c("cream", min(5, idx + 1)))
            else:
                cv.set_px(x, y, cv.c("white", idx))

    if gold_trim and w >= 6 and front_h >= 3:
        for x in range(x0 + 1, x0 + w - 1):
            g_idx = 5 if x < x0 + w // 2 else (4 if x < x0 + (w * 3) // 4 else 3)
            cv.set_px(x, y_lip, cv.c("orange", g_idx))
            if front_h >= 5:
                cv.set_px(x, y_bot - 1, cv.c("cha", g_idx))
        cv.set_px(x0 + 2, y_lip, cv.c("yellow", 5))

    if azure_inlay and w >= 10 and front_h >= 5:
        ym = y_lip + front_h // 2
        for x in range(x0 + 3, x0 + w - 3):
            cv.set_px(x, ym, cv.c("glass", 5 if (x % 3 == 0) else 3))


def oct_marble_base(
    cv: Canvas,
    cx: int,
    y0: int,
    rx: int,
    top_h: int,
    front_h: int,
    *,
    gold_rim: bool = True,
    seed: int = 29,
) -> None:
    """3/4 octagonal white-marble dais/plinth with bevelled corners & golden rim."""
    cut = max(2, rx // 3)
    top_pts = [
        (cx - rx + cut, y0),
        (cx + rx - cut, y0),
        (cx + rx, y0 + top_h // 2),
        (cx + rx - cut, y0 + top_h),
        (cx - rx + cut, y0 + top_h),
        (cx - rx, y0 + top_h // 2),
    ]
    # Vertical front skirt
    for dy in range(front_h, 0, -1):
        pts_d = [(px, py + dy) for (px, py) in top_pts]
        cv.fill_poly(pts_d, cv.c("stone", 0 if dy == front_h else 2))

    for y in range(y0 + top_h // 2 + 1, y0 + top_h + front_h - 1):
        for x in range(cx - rx + 1, cx + rx):
            if cv.get_px(x, y)[3] == 0:
                continue
            u = (x - cx) / max(1.0, float(rx))
            if u < -0.35:
                col = cv.c("white", 4)
            elif u < 0.35:
                col = cv.c("white", 3)
            else:
                col = cv.c("coolwhite", 2)
            if (x + y + seed) % 8 == 0:
                col = cv.c("coolwhite", 1 if u > 0.2 else 3)
            cv.set_px(x, y, col)

    # Re-outline bottom oct edges cleanly
    bot_pts = [(int(px), int(py + front_h)) for (px, py) in top_pts[2:]]
    for i in range(len(bot_pts) - 1):
        cv.line(bot_pts[i][0], bot_pts[i][1], bot_pts[i + 1][0], bot_pts[i + 1][1], cv.c("stone", 0))
    cv.vline(cx - rx, y0 + top_h // 2, y0 + top_h // 2 + front_h, cv.c("stone", 0))
    cv.vline(cx + rx, y0 + top_h // 2, y0 + top_h // 2 + front_h, cv.c("stone", 0))

    # Top plane
    cv.fill_poly(top_pts, cv.c("white", 5))
    inner_pts = [
        (cx - rx + cut + 1, y0 + 1),
        (cx + rx - cut - 1, y0 + 1),
        (cx + rx - 2, y0 + top_h // 2),
        (cx + rx - cut - 1, y0 + top_h - 1),
        (cx - rx + cut + 1, y0 + top_h - 1),
        (cx - rx + 2, y0 + top_h // 2),
    ]
    cv.fill_poly(inner_pts, cv.c("white", 6))
    for y in range(y0 + 1, y0 + top_h):
        for x in range(cx - rx + 2, cx + rx - 1):
            if cv.get_px(x, y) == cv.c("white", 6) and h2d(x, y, seed) % 6 == 0:
                cv.set_px(x, y, cv.c("coolwhite", 4))

    for i in range(len(top_pts)):
        x1, y1 = int(top_pts[i][0]), int(top_pts[i][1])
        x2, y2 = int(top_pts[(i + 1) % len(top_pts)][0]), int(top_pts[(i + 1) % len(top_pts)][1])
        if y1 >= y0 + top_h // 2 and y2 >= y0 + top_h // 2 and gold_rim:
            cv.line(x1, y1, x2, y2, cv.c("orange", 4 if x1 <= cx else 3))
        else:
            cv.line(x1, y1, x2, y2, cv.c("stone", 1))


def fluted_marble_shaft(cv: Canvas, cx: int, y_top: int, y_bot: int, half_w: int, *, gold_bands: bool = True) -> None:
    """Fluted classical sky-marble column shaft with left sunlight & right cool shadow."""
    for y in range(y_top, y_bot + 1):
        for dx in range(-half_w, half_w + 1):
            x = cx + dx
            if abs(dx) == half_w:
                cv.set_px(x, y, cv.c("stone", 0))
            else:
                u = dx / max(1.0, float(half_w))
                flute = (dx + half_w) % 2 == 0
                if u < -0.25:
                    col = cv.c("white", 6 if flute else 4)
                elif u < 0.3:
                    col = cv.c("white", 5 if flute else 3)
                else:
                    col = cv.c("coolwhite", 3 if flute else 1)
                cv.set_px(x, y, col)
    if gold_bands:
        for by in (y_top, y_bot):
            for dx in range(-half_w, half_w + 1):
                x = cx + dx
                if abs(dx) == half_w:
                    cv.set_px(x, by, cv.c("cha", 1))
                else:
                    cv.set_px(x, by, cv.c("orange", 5 if dx <= 0 else 3))


def gold_ring_ellipse(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    tilt_deg: float = 0.0,
    steps: int = 72,
    bright: bool = True,
) -> None:
    """Tilted 3/4 golden/brass orbital ring with directional specular highlight & dark under-contour."""
    rad = math.radians(tilt_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    # Under-shadow pass
    for i in range(steps):
        t = 2.0 * math.pi * i / steps
        lx, ly = rx * math.cos(t), ry * math.sin(t)
        px = int(round(cx + lx * ca - ly * sa))
        py = int(round(cy + lx * sa + ly * ca)) + 1
        cv.set_px(px, py, cv.c("cha", 1))
    # Metallic gold pass
    for i in range(steps):
        t = 2.0 * math.pi * i / steps
        lx, ly = rx * math.cos(t), ry * math.sin(t)
        px = int(round(cx + lx * ca - ly * sa))
        py = int(round(cy + lx * sa + ly * ca))
        lit = -math.cos(t) - math.sin(t)
        if lit > 0.7 and bright:
            col = cv.c("yellow", 5)
        elif lit > 0.15:
            col = cv.c("orange", 5)
        elif lit > -0.4:
            col = cv.c("orange", 4)
        else:
            col = cv.c("cha", 4)
        cv.set_px(px, py, col)


def aether_gem(cv: Canvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Luminous faceted sky-azure / cyan aether crystal core."""
    cv.fill_ellipse(cx, cy, rx + 0.6, ry + 0.6, cv.c("glass", 0))
    cv.fill_ellipse(cx, cy, rx, ry, cv.c("blue", 3))
    cv.fill_ellipse(cx - 0.4, cy - 0.4, max(1.0, rx - 0.8), max(1.0, ry - 0.8), cv.c("glass", 5))
    cv.fill_ellipse(cx - 0.8, cy - 0.8, max(0.8, rx * 0.5), max(0.8, ry * 0.5), cv.c("glass", 6))
    cv.set_px(cx - max(1, rx // 3), cy - max(1, ry // 3), cv.c("white", 6))
    cv.set_px(cx + max(1, rx // 2), cy + max(1, ry // 3), cv.c("teal", 4))


def feathered_wing(
    cv: Canvas,
    x_root: int,
    y_root: int,
    side: int,
    span_w: int,
    span_h: int,
    *,
    gold: bool = False,
) -> None:
    """Sculpted feathered wing (`side = -1` left, `+1` right) in white marble or gilded bronze."""
    main_r = "orange" if gold else "white"
    sub_r = "cha" if gold else "coolwhite"
    dark_c = cv.c("cha", 1) if gold else cv.c("stone", 1)
    tip_x = x_root + side * span_w
    tip_y = y_root - span_h
    mid_x = x_root + side * max(2, (span_w * 3) // 4)
    mid_y = y_root + max(2, span_h // 3)
    pts = [
        (x_root, y_root - 2),
        (x_root + side * max(1, span_w // 2), tip_y),
        (tip_x, tip_y + max(1, span_h // 3)),
        (mid_x, mid_y),
        (x_root, y_root + 3),
    ]
    cv.fill_poly(pts, cv.c(main_r, 4 if side < 0 else 3))
    # Full crisp outer silhouette contour so white marble wings pop on bright cloud tiles
    for i in range(len(pts)):
        p1, p2 = pts[i], pts[(i + 1) % len(pts)]
        cv.line(int(p1[0]), int(p1[1]), int(p2[0]), int(p2[1]), dark_c)
    cv.line(
        x_root + side,
        y_root - 1,
        x_root + side * max(1, span_w // 2),
        tip_y + 1,
        cv.c("yellow" if gold else "white", 5 if gold else 6),
    )
    for k in range(1, 4):
        fx = x_root + side * min(span_w - 1, k * max(2, span_w // 3))
        fy = tip_y + k * max(2, span_h // 3)
        cv.line(x_root + side, y_root + (k - 1), fx, fy, cv.c(sub_r, 2 if side > 0 else 3))
        cv.set_px(fx, fy, dark_c)


def cloud_puff(cv: Canvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Billowy opaque pixel-art cloud-mist puff with crisp cool contour, sunlit top & azure underside."""
    cv.fill_ellipse(cx, cy + 0.5, rx + 0.6, ry + 0.6, cv.c("coolwhite", 0))
    cv.fill_ellipse(cx, cy + 1, rx, ry, cv.c("coolwhite", 1))
    cv.fill_ellipse(cx, cy, rx, ry, cv.c("coolwhite", 3))
    cv.fill_ellipse(cx - 0.5, cy - 0.6, max(1.2, rx - 0.8), max(1.0, ry - 0.7), cv.c("white", 5))
    cv.fill_ellipse(cx - 1.0, cy - 1.0, max(1.0, rx * 0.55), max(0.8, ry * 0.5), cv.c("white", 6))


# ---------------------------------------------------------------------------
# 20 Bespoke 3/4 Sky Island, Sanctuary & Airship Dock Draw Functions
# ---------------------------------------------------------------------------
def draw_01_aether_compass_pedestal(ramps: dict) -> Canvas:
    """1. si-ogv2-aether-compass-pedestal (2x2): 천공 에테르 나침반 팔각 석대."""
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16, 28, 11, 3.5)

    # Stepped octagonal marble pedestal
    oct_marble_base(cv, 16, 20, 10, 4, 5, gold_rim=True, seed=11)
    fluted_marble_shaft(cv, 16, 13, 21, 5, gold_bands=True)
    oct_marble_base(cv, 16, 9, 8, 5, 3, gold_rim=True, seed=17)

    # Azure compass face inlaid on top plane + golden cardinal points
    cv.fill_ellipse(16, 11, 5.5, 2.5, cv.c("navy", 2))
    cv.stroke_ellipse(16, 11, 6.2, 2.8, cv.c("orange", 4))
    for dx, dy in ((-6, 0), (6, 0), (0, -3), (0, 3)):
        cv.set_px(16 + dx, 11 + dy, cv.c("yellow", 5))

    # Tilted golden gimbal ring + levitating sky-azure mana crystal core
    gold_ring_ellipse(cv, 16, 8, 7.5, 4.2, tilt_deg=-18)
    gold_ring_ellipse(cv, 16, 8, 4.8, 5.5, tilt_deg=28)
    cv.crystal_spire(16, 11, 3, 8, "glass")
    cv.set_px(16, 4, cv.c("white", 6))
    cv.set_px(15, 6, cv.c("teal", 5))
    # Floating mana motes
    for mx, my in ((7, 6), (25, 5), (9, 14), (24, 14)):
        cv.set_px(mx, my, cv.c("glass", 6))
    return cv


def draw_02_skyship_brass_mooring_post(ramps: dict) -> Canvas:
    """2. si-ogv2-skyship-brass-mooring-post (2x2): 비공정 황동 고리 계류 기둥."""
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16, 28, 11.5, 3.5)

    # Gold-trimmed white stone plinth with brass corner brackets
    marble_plinth(cv, 5, 20, 22, 4, 6, seed=21, gold_trim=True)
    for bx in (6, 24):
        cv.fill_rect(bx, 23, 2, 5, cv.c("cha", 4))
        cv.set_px(bx, 23, cv.c("yellow", 5))

    # Heavy cylindrical stone-and-brass mooring bollard
    cv.cylinder34(15, 7, 6, 3, 14, "coolwhite", rim_ramp="orange", seed=25)
    # Polished brass cap dome & cross-pin horns
    cv.fill_ellipse(15, 6.5, 6.2, 3.0, cv.c("cha", 1))
    cv.fill_ellipse(15, 6.0, 5.5, 2.5, cv.c("orange", 4))
    cv.fill_ellipse(14, 5.5, 3.5, 1.5, cv.c("yellow", 5))
    # Brass mooring horns sticking out left/right
    cv.fill_rect(6, 9, 4, 3, cv.c("cha", 3))
    cv.hline(6, 9, 9, cv.c("orange", 5))
    cv.hline(6, 9, 11, cv.c("cha", 0))
    cv.fill_rect(21, 9, 4, 3, cv.c("cha", 3))
    cv.hline(21, 24, 9, cv.c("orange", 4))
    cv.hline(21, 24, 11, cv.c("cha", 0))

    # Thick enchanted hawser rope wrapped 3 turns around post + glowing mana filament
    for ry in (12, 15, 18):
        for dx in range(-6, 7):
            x = 15 + dx
            drop = 1 if abs(dx) < 4 else 0
            col = cv.c("straw", 5 if dx < -1 else (4 if dx < 3 else 2))
            if (dx + ry) % 4 == 0:
                col = cv.c("glass", 5)  # enchanted sky-mana thread woven in rope
            cv.set_px(x, ry + drop, col)
            cv.set_px(x, ry + drop + 1, cv.c("yellow", 2 if dx < 2 else 1))

    # Heavy brass mooring ring on front-left & coiled rope tail on deck
    gold_ring_ellipse(cv, 9, 16, 2.8, 3.2, steps=32)
    cv.fill_ellipse(23, 25, 4.5, 2.2, cv.c("yellow", 1))
    cv.fill_ellipse(23, 24.5, 3.6, 1.6, cv.c("straw", 4))
    cv.set_px(22, 24, cv.c("glass", 5))
    return cv


def draw_03_winged_valkyrie_marble_statue(ramps: dict) -> Canvas:
    """3. si-ogv2-winged-valkyrie-marble-statue (2x3): 날개 수호여신 백대리석 조각상."""
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(16, 44, 11, 3.5)

    # Stepped marble floral pedestal
    marble_plinth(cv, 5, 36, 22, 4, 6, seed=31, gold_trim=True, azure_inlay=True)
    marble_plinth(cv, 8, 31, 16, 3, 5, seed=33, gold_trim=False)

    # Flower & emerald garland around plinth lip
    for fx in range(6, 26, 2):
        cv.set_px(fx, 36, cv.c("foliage", 4 if fx % 4 == 0 else 2))
        cv.set_px(fx, 37, cv.c("foliage", 1))
    for fx, fc in ((8, "pink"), (12, "glass"), (16, "white"), (20, "pink"), (23, "glass")):
        cv.set_px(fx, 35, cv.c(fc, 5))
        cv.set_px(fx + 1, 36, cv.c("yellow", 5))

    # Grand spread marble wings behind Valkyrie shoulders
    feathered_wing(cv, 13, 18, -1, 10, 10, gold=False)
    feathered_wing(cv, 18, 18, +1, 9, 10, gold=False)

    # Flowing marble peplos skirt & torso
    skirt_pts = [(12, 20), (19, 20), (21, 31), (10, 31)]
    cv.fill_poly(skirt_pts, cv.c("white", 4))
    for y in range(21, 31):
        cv.set_px(10 + (31 - y) // 6, y, cv.c("stone", 0))
        cv.set_px(21 - (31 - y) // 6, y, cv.c("stone", 0))
        for x in range(12, 20):
            if (x + y // 3) % 3 == 0:
                cv.set_px(x, y, cv.c("coolwhite", 2 if x > 16 else 3))
            elif x <= 14:
                cv.set_px(x, y, cv.c("white", 6))
    # Golden belt & cuirass trim
    cv.hline(12, 19, 20, cv.c("orange", 5))
    cv.fill_rect(12, 14, 8, 6, cv.c("white", 5))
    cv.vline(11, 14, 20, cv.c("stone", 0))
    cv.vline(20, 14, 20, cv.c("stone", 0))
    cv.set_px(15, 16, cv.c("glass", 5))  # chest aether jewel

    # Sculpted marble head + golden winged Valkyrie helm & halo
    cv.fill_ellipse(15.5, 10.5, 3.0, 3.2, cv.c("stone", 0))
    cv.fill_ellipse(15.5, 10.5, 2.2, 2.4, cv.c("white", 5))
    cv.set_px(14, 10, cv.c("white", 6))
    # Golden winged crown
    cv.hline(13, 18, 8, cv.c("orange", 5))
    cv.set_px(12, 7, cv.c("yellow", 5))
    cv.set_px(19, 7, cv.c("orange", 4))
    cv.set_px(15, 7, cv.c("yellow", 5))

    # Left-side round marble & sapphire shield
    cv.fill_ellipse(10, 19, 3.5, 4.5, cv.c("stone", 0))
    cv.fill_ellipse(10, 19, 2.7, 3.7, cv.c("coolwhite", 4))
    cv.fill_ellipse(10, 19, 1.6, 2.2, cv.c("blue", 4))
    cv.set_px(10, 19, cv.c("yellow", 5))

    # Tall gleaming golden spear held upright on right
    cv.vline(24, 7, 33, cv.c("cha", 2))
    cv.vline(23, 8, 33, cv.c("orange", 5))
    # Spearhead
    cv.fill_poly([(23.5, 2), (21, 7), (26, 7)], cv.c("yellow", 5))
    cv.line(23, 2, 21, 7, cv.c("cha", 1))
    cv.line(24, 2, 26, 7, cv.c("cha", 1))
    cv.set_px(23, 4, cv.c("white", 6))
    return cv


def draw_04_celestial_armillary_orrery(ramps: dict) -> Canvas:
    """4. si-ogv2-celestial-armillary-orrery (3x3): 백대리석 원형 단상 황동 천구의."""
    cv = Canvas(3, 3, ramps)
    cv.ground_shadow(24, 43, 19, 5)

    # Wide circular 3/4 stepped white-marble dais with sapphire & gold inlay
    cv.cylinder34(24, 35, 19, 6, 6, "white", rim_ramp="white", seed=41)
    cv.stroke_ellipse(24, 35, 19, 6, cv.c("stone", 1))
    cv.fill_ellipse(24, 35, 15, 4.5, cv.c("blue", 2))
    cv.stroke_ellipse(24, 35, 15.5, 4.8, cv.c("orange", 4))
    cv.cylinder34(24, 31, 11, 3.8, 5, "coolwhite", rim_ramp="orange", seed=43)

    # Ornate brass cradle yoke supporting the sphere
    for dx in range(-12, 13):
        dy = int(round(8.0 * math.sqrt(max(0.0, 1.0 - (dx / 13.0) ** 2))))
        y = 22 + dy
        cv.set_px(24 + dx, y, cv.c("cha", 4))
        cv.set_px(24 + dx, y + 1, cv.c("cha", 1))
    cv.fill_rect(22, 28, 4, 4, cv.c("orange", 4))
    cv.vline(21, 28, 31, cv.c("cha", 0))
    cv.vline(26, 28, 31, cv.c("cha", 0))

    # Three intersecting 3/4 brass orbital rings
    gold_ring_ellipse(cv, 24, 17, 15.5, 6.0, tilt_deg=0, steps=84)      # horizon ecliptic
    gold_ring_ellipse(cv, 24, 17, 14.5, 9.5, tilt_deg=-32, steps=84)    # tilted zodiac band
    gold_ring_ellipse(cv, 24, 17, 11.5, 12.5, tilt_deg=55, steps=84)    # meridian colure

    # Central luminous sky-azure aether globe
    aether_gem(cv, 24, 17, 5, 5)
    # Equatorial golden band around the aether globe
    for dx in range(-5, 6):
        cv.set_px(24 + dx, 17 + (1 if abs(dx) < 4 else 0), cv.c("yellow", 5 if dx < 0 else 3))

    # Orbiting miniature celestial moons (gold sunlet, jade moonlet, sapphire comet)
    cv.fill_ellipse(10, 14, 2.0, 2.0, cv.c("cha", 1))
    cv.fill_ellipse(10, 14, 1.4, 1.4, cv.c("yellow", 5))
    cv.fill_ellipse(37, 19, 2.2, 2.2, cv.c("teal", 0))
    cv.fill_ellipse(37, 19, 1.5, 1.5, cv.c("teal", 5))
    cv.fill_ellipse(29, 7, 1.8, 1.8, cv.c("blue", 0))
    cv.fill_ellipse(29, 7, 1.2, 1.2, cv.c("glass", 6))

    # Finial spire at celestial north pole
    cv.line(20, 4, 22, 7, cv.c("yellow", 5))
    cv.set_px(20, 3, cv.c("white", 6))
    return cv


def draw_05_wind_chime_golden_harp(ramps: dict) -> Canvas:
    """5. si-ogv2-wind-chime-golden-harp (2x3): 날개 조각 백석 바람 공명 하프."""
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(16, 44, 11.5, 3.5)

    # 3/4 white-marble soundbox plinth with golden sound-rosette
    marble_plinth(cv, 5, 34, 22, 4, 8, seed=51, gold_trim=True)
    cv.fill_ellipse(16, 39, 2.5, 2.0, cv.c("cha", 1))
    cv.stroke_ellipse(16, 39, 2.8, 2.2, cv.c("yellow", 5))
    cv.set_px(16, 39, cv.c("glass", 5))

    # Left sculpted wing-forepillar in white marble
    feathered_wing(cv, 9, 21, -1, 6, 12, gold=False)
    for y in range(8, 35):
        cv.set_px(8, y, cv.c("stone", 0))
        cv.set_px(9, y, cv.c("white", 6))
        cv.set_px(10, y, cv.c("white", 4))
        cv.set_px(11, y, cv.c("coolwhite", 2))

    # Right curved marble-and-gold neck post
    for y in range(14, 35):
        rx = 23 - (y - 14) // 7
        cv.set_px(rx - 1, y, cv.c("white", 5))
        cv.set_px(rx, y, cv.c("coolwhite", 3))
        cv.set_px(rx + 1, y, cv.c("stone", 0))

    # Sweeping harmonic arch across top (3/4 visible top ridge + gilt trim)
    for x in range(8, 26):
        t = (x - 8) / 17.0
        ay = int(round(7 + 6 * math.sin(t * math.pi * 0.85) - 3 * math.sin(t * math.pi)))
        cv.set_px(x, ay - 1, cv.c("stone", 1))
        cv.set_px(x, ay, cv.c("white", 6))
        cv.set_px(x, ay + 1, cv.c("white", 4))
        cv.set_px(x, ay + 2, cv.c("orange", 5 if x < 18 else 4))
        cv.set_px(x, ay + 3, cv.c("cha", 1))
    # Scroll finial on right tip
    cv.fill_ellipse(25, 12, 2.5, 2.5, cv.c("cha", 1))
    cv.fill_ellipse(25, 12, 1.8, 1.8, cv.c("yellow", 5))

    # Taut golden resonance strings + hanging wind-chime crystal tubes
    for sx in range(12, 22, 2):
        y_top_s = 10 + (sx - 12) // 4
        for y in range(y_top_s, 34):
            col = cv.c("yellow", 5) if (y + sx) % 5 == 0 else cv.c("orange", 4)
            cv.set_px(sx, y, col)
        # Hanging chime tube near top
        cv.vline(sx + 1, y_top_s + 1, y_top_s + 4, cv.c("glass", 6 if sx % 4 == 0 else 4))
    # Shimmering cyan wind-resonance notes
    for wx, wy in ((14, 19), (18, 23), (16, 28), (20, 17)):
        cv.set_px(wx, wy, cv.c("glass", 6))
        cv.set_px(wx - 1, wy, cv.c("teal", 4))
    return cv


def draw_06_levitating_mana_crystal_spire(ramps: dict) -> Canvas:
    """6. si-ogv2-levitating-mana-crystal-spire (2x3): 금테 대리석 받침 부유 마석 기둥."""
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(16, 44, 11.5, 3.5)

    # Gold-rimmed octagonal marble energy well base
    oct_marble_base(cv, 16, 33, 11, 6, 6, gold_rim=True, seed=61)
    # Glowing sky-azure mana pool inside top plane of basin (clearly shows air gap above!)
    cv.fill_ellipse(16, 36, 7.0, 2.5, cv.c("blue", 2))
    cv.fill_ellipse(16, 36, 5.0, 1.7, cv.c("glass", 5))
    cv.fill_ellipse(16, 36, 2.8, 1.0, cv.c("white", 6))

    # Clear levitation air gap at y=29..33 with golden containment halo ring at y=27
    gold_ring_ellipse(cv, 16, 27, 8.5, 2.8, tilt_deg=8, steps=56)

    # Majestic levitating multi-faceted cyan-azure crystal obelisk (y=3..28)
    # Double-terminated spire: upper point y=3, waist y=17, lower inverted point y=28
    left_upper = [(16, 3), (10, 15), (16, 19)]
    right_upper = [(16, 3), (22, 15), (16, 19)]
    left_lower = [(10, 15), (16, 28), (16, 19)]
    right_lower = [(22, 15), (16, 28), (16, 19)]
    cv.fill_poly(left_upper, cv.c("glass", 5))
    cv.fill_poly(right_upper, cv.c("blue", 3))
    cv.fill_poly(left_lower, cv.c("teal", 4))
    cv.fill_poly(right_lower, cv.c("blue", 2))

    # Luminous inner prism facet & crisp dark sapphire edges
    cv.fill_poly([(16, 5), (13, 15), (16, 24), (18, 15)], cv.c("glass", 6))
    cv.vline(15, 6, 20, cv.c("white", 6))
    for p1, p2 in (((16, 3), (10, 15)), ((16, 3), (22, 15)), ((10, 15), (16, 28)), ((22, 15), (16, 28))):
        cv.line(p1[0], p1[1], p2[0], p2[1], cv.c("blue", 0))
    cv.line(10, 15, 16, 19, cv.c("glass", 6))
    cv.line(16, 19, 22, 15, cv.c("blue", 1))

    # Two smaller floating satellite shards + rising mana sparks
    cv.crystal_spire(6, 22, 2, 7, "glass", tilt=-1)
    cv.crystal_spire(26, 20, 2, 7, "teal", tilt=1)
    for mx, my in ((12, 31), (19, 30), (8, 11), (24, 9), (16, 31)):
        cv.set_px(mx, my, cv.c("glass", 6))
    return cv


def draw_07_cloud_cascade_marble_basin(ramps: dict) -> Canvas:
    """7. si-ogv2-cloud-cascade-marble-basin (3x3): 백대리석 이단 구름 안개 분수."""
    cv = Canvas(3, 3, ramps)
    cv.ground_shadow(24, 43, 20, 5.5)

    # Tier 1: Wide 3/4 white-marble lower basin filled with sky-azure water
    cv.cylinder34(24, 30, 19, 7, 10, "white", rim_ramp="white", liquid_ramp="glass", seed=71)
    cv.stroke_ellipse(24, 30, 19, 7, cv.c("stone", 1))
    # Gold band & fluted vertical stone carving on lower basin wall
    for dx in range(-18, 19, 3):
        drop = int(round(7 * math.sqrt(max(0.0, 1.0 - (dx / 19.0) ** 2))))
        cv.vline(24 + dx, 31 + drop, 38 + drop, cv.c("coolwhite", 2 if dx > 0 else 3))
    gold_ring_ellipse(cv, 24, 30, 19, 7, steps=88)

    # Shimmering azure water ripples in lower basin
    cv.fill_ellipse(24, 30, 16.5, 5.5, cv.c("blue", 3))
    cv.fill_ellipse(23, 29.5, 13.0, 4.2, cv.c("glass", 5))
    for rx_w in (6, 11):
        cv.stroke_ellipse(24, 30, rx_w, rx_w * 0.32, cv.c("glass", 6))

    # Fluted central marble pedestal rising from pool
    fluted_marble_shaft(cv, 24, 19, 30, 4, gold_bands=True)

    # Tier 2: Upper scalloped marble bowl with azure pool
    cv.cylinder34(24, 15, 11, 4, 5, "white", rim_ramp="white", liquid_ramp="glass", seed=73)
    gold_ring_ellipse(cv, 24, 15, 11, 4, steps=64)

    # Golden lotus spout finial & arching sky-water crown jet at top
    cv.fill_rect(22, 9, 4, 6, cv.c("orange", 4))
    cv.set_px(23, 8, cv.c("yellow", 5))
    cv.set_px(24, 8, cv.c("yellow", 5))
    for side in (-1, 1):
        for t in range(8):
            jx = 24 + side * (1 + t)
            jy = 5 + (t - 2) ** 2 // 3
            cv.set_px(jx, jy, cv.c("glass", 6 if t < 4 else 5))
            cv.set_px(jx, jy + 1, cv.c("blue", 4))
    cv.vline(24, 4, 8, cv.c("white", 6))

    # Cascading waterfalls pouring from upper rim into lower pool
    for wx in (16, 20, 24, 28, 32):
        for wy in range(18, 31):
            col = cv.c("white", 6) if (wy + wx) % 4 == 0 else cv.c("glass", 5 if wx <= 24 else 4)
            cv.set_px(wx, wy, col)
            if wx in (20, 28):
                cv.set_px(wx + 1, wy, cv.c("teal", 4))

    # Billowy cloud-mist puffs drifting around waterfall splash & base
    cloud_puff(cv, 15, 31, 4, 2)
    cloud_puff(cv, 33, 31, 4, 2)
    cloud_puff(cv, 24, 32, 5, 2)
    cloud_puff(cv, 9, 40, 5, 2)
    cloud_puff(cv, 39, 40, 5, 2)
    return cv


def draw_08_airship_propeller_engine_rig(ramps: dict) -> Canvas:
    """8. si-ogv2-airship-propeller-engine-rig (3x2): 황동 프로펠러 비공정 정비 엔진."""
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(6, 24, 36, 6)

    # Sturdy 3/4 timber trestle stand under engine
    cv.box34(7, 22, 28, 3, 5, "wood", seed=81, grain="wood")
    # Vertical & diagonal timber cradle struts
    for sx in (10, 29):
        cv.fill_rect(sx, 16, 4, 8, cv.c("cedar", 3))
        cv.vline(sx, 16, 24, cv.c("wood", 0))
        cv.vline(sx + 3, 16, 24, cv.c("wood", 0))
    cv.line(13, 23, 20, 17, cv.c("floorwood", 3))
    cv.line(29, 23, 22, 17, cv.c("floorwood", 2))
    # Small red-lacquered mechanic's toolbox on trestle shelf
    cv.box34(16, 23, 8, 2, 3, "brick", seed=83, grain="metal")
    cv.set_px(19, 25, cv.c("yellow", 5))

    # Horizontal 3/4 brass-and-steel engine nacelle with glowing cyan aether cylinder
    # Rear steel manifold (x=8..16)
    cv.box34(8, 10, 9, 4, 7, "steel", seed=85, grain="metal")
    # Central transparent cyan aether combustion core (x=16..27)
    cv.box34(16, 10, 12, 4, 7, "glass", seed=87, grain="metal")
    cv.hline(17, 26, 12, cv.c("white", 6))
    cv.hline(17, 26, 14, cv.c("teal", 5))
    # Brass ribs over the aether cylinder
    for rx in (16, 21, 27):
        cv.vline(rx, 10, 17, cv.c("cha", 1))
        cv.vline(rx + 1, 10, 16, cv.c("orange", 5))
    # Front polished brass nose gearbox (x=28..35)
    cv.box34(28, 10, 7, 4, 7, "orange", seed=89, grain="metal")

    # Twin copper exhaust stacks & round pressure gauge on top
    for ex in (10, 13):
        cv.fill_rect(ex, 5, 2, 6, cv.c("cha", 4))
        cv.set_px(ex, 5, cv.c("yellow", 5))
        cv.vline(ex - 1, 5, 10, cv.c("cha", 0))
    cv.fill_ellipse(24, 7, 2.5, 2.5, cv.c("cha", 0))
    cv.fill_ellipse(24, 7, 1.7, 1.7, cv.c("white", 6))
    cv.set_px(24, 7, cv.c("red", 3))

    # Large 4-bladed polished brass airship propeller on right nose (cx=38, cy=14)
    blades = [
        [(38, 13), (35, 3), (39, 2), (40, 12)],     # top blade
        [(38, 15), (36, 26), (40, 27), (40, 16)],   # bottom blade
        [(39, 13), (45, 7), (46, 10), (40, 15)],    # upper-right blade
        [(37, 14), (32, 19), (34, 22), (38, 16)],   # lower-left blade
    ]
    for b_idx, pts in enumerate(blades):
        cv.fill_poly(pts, cv.c("yellow" if b_idx in (0, 2) else "orange", 5 if b_idx == 0 else 4))
        for i in range(len(pts)):
            p1, p2 = pts[i], pts[(i + 1) % len(pts)]
            cv.line(p1[0], p1[1], p2[0], p2[1], cv.c("cha", 1))
    # Brass spinner cone
    cv.fill_ellipse(38, 14, 3.0, 3.0, cv.c("cha", 0))
    cv.fill_ellipse(38, 14, 2.2, 2.2, cv.c("orange", 5))
    cv.set_px(37, 13, cv.c("yellow", 5))
    return cv


def draw_09_sunlit_marble_colonnette_bench(ramps: dict) -> Canvas:
    """9. si-ogv2-sunlit-marble-colonnette-bench (3x2): 금빛 덩굴 백대리석 정원 벤치."""
    cv = Canvas(3, 2, ramps)
    cv.ground_shadow(24, 27, 15, 3.5)
    cv.ground_shadow(6, 27, 5, 2.2)
    cv.ground_shadow(41, 27, 5, 2.2)

    # Semi-circular 3/4 white-marble garden bench in center (x=12..35)
    # Colonnette legs under seat
    for lx in (14, 20, 27, 33):
        fluted_marble_shaft(cv, lx, 20, 26, 1, gold_bands=True)

    # Curved 3/4 backrest with carved golden vine frieze (y=8..16)
    for x in range(12, 36):
        u = (x - 23.5) / 12.0
        arch_dip = int(round(2.5 * (u ** 2)))
        yt = 8 + arch_dip
        yb = 16 + arch_dip // 2
        cv.vline(x, yt, yb, cv.c("white", 5 if u < 0.2 else 4))
        cv.set_px(x, yt, cv.c("stone", 1))
        cv.set_px(x, yt + 1, cv.c("white", 6))
        # Golden vine relief scrolling along backrest
        vy = yt + 3 + int(round(math.sin((x - 12) * 0.65)))
        cv.set_px(x, vy, cv.c("orange", 5 if u < 0.3 else 4))
        if x % 4 == 0:
            cv.set_px(x, vy - 1, cv.c("yellow", 5))
    cv.vline(12, 10, 22, cv.c("stone", 0))
    cv.vline(35, 10, 22, cv.c("stone", 0))

    # Wide 3/4 sunlit marble seat slab (y=15..21) + azure silk seat cushion
    marble_plinth(cv, 12, 16, 24, 4, 3, seed=91, gold_trim=True)
    cv.box34(16, 15, 16, 3, 2, "blue", seed=93, grain="stone")
    cv.hline(17, 30, 16, cv.c("glass", 5))
    cv.set_px(16, 16, cv.c("yellow", 5))
    cv.set_px(31, 16, cv.c("yellow", 5))

    # Pair of matching marble urn planters on left (cx=6) and right (cx=41)
    for px_c in (6, 41):
        marble_plinth(cv, px_c - 3, 23, 7, 2, 4, seed=95 + px_c, gold_trim=False)
        cv.cylinder34(px_c, 16, 4, 2, 7, "white", rim_ramp="orange", seed=97 + px_c)
        # Lush emerald sky-garden bush + blossoms
        cv.fill_ellipse(px_c, 13, 4.2, 3.5, cv.c("foliage", 1))
        cv.fill_ellipse(px_c - 0.5, 12.5, 3.5, 2.8, cv.c("foliage", 4))
        cv.fill_ellipse(px_c - 1.0, 11.8, 2.0, 1.6, cv.c("foliage", 6))
        cv.set_px(px_c - 2, 12, cv.c("pink", 5))
        cv.set_px(px_c + 1, 11, cv.c("glass", 6))
        cv.set_px(px_c + 2, 13, cv.c("yellow", 5))
    return cv


def draw_10_skyfarer_cargo_parachute_crates(ramps: dict) -> Canvas:
    """10. si-ogv2-skyfarer-cargo-parachute-crates (3x2): 흰 낙하산과 에테르 보급 화물 더미."""
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(4, 24, 40, 6)

    # Wooden cargo pallet sled at bottom
    cv.box34(4, 24, 39, 2, 4, "wood", seed=101, grain="wood")

    # Left: Heavy brass-cornered supply crate (x=5..24, y=10..25)
    cv.box34(5, 10, 19, 5, 10, "cedar", seed=103, grain="wood")
    # Brass corner brackets & heavy brass padlock on front
    for bx in (5, 22):
        for by in (10, 14, 22):
            cv.fill_rect(bx, by, 2, 2, cv.c("orange", 4))
    cv.fill_rect(13, 16, 3, 4, cv.c("orange", 5))
    cv.set_px(14, 15, cv.c("yellow", 5))
    cv.set_px(14, 18, cv.c("cha", 1))

    # Folded pleated white silk parachute bundle strapped atop left crate (x=6..23, y=4..12)
    cv.fill_ellipse(14.5, 8.5, 8.5, 4.2, cv.c("stone", 1))
    cv.fill_ellipse(14.5, 8.0, 7.8, 3.6, cv.c("white", 5))
    cv.fill_ellipse(13.5, 7.2, 5.8, 2.4, cv.c("white", 6))
    # Pleat folds & leather harness straps with brass buckles
    for fy in (7, 9):
        cv.hline(8, 20, fy, cv.c("coolwhite", 3))
    for sx in (10, 18):
        cv.vline(sx, 5, 12, cv.c("cha", 2))
        cv.vline(sx + 1, 5, 12, cv.c("brick", 4))
        cv.set_px(sx, 8, cv.c("yellow", 5))

    # Right: Upright brass-hooped cyan aether fuel cask/drum (cx=34, y=9..24)
    cv.cylinder34(34, 9, 7, 3, 13, "steel", rim_ramp="orange", seed=107)
    # Brass hoops top, mid, bottom
    for hy in (12, 18, 22):
        for dx in range(-6, 7):
            cv.set_px(34 + dx, hy + (1 if abs(dx) < 4 else 0), cv.c("orange", 5 if dx < 0 else 3))
    # Glowing cyan aether sight-window on front of drum
    cv.fill_rect(32, 14, 4, 4, cv.c("glass", 0))
    cv.fill_rect(33, 14, 2, 4, cv.c("glass", 6))
    cv.set_px(32, 15, cv.c("teal", 5))

    # Front-center small parcel crate & coiled parachute shroud rope
    cv.box34(20, 17, 10, 3, 6, "floorwood", seed=109, grain="wood")
    cv.vline(24, 17, 25, cv.c("straw", 4))
    cv.hline(20, 29, 18, cv.c("straw", 5))
    return cv


def draw_11_astral_sundial_mosaic_plinth(ramps: dict) -> Canvas:
    """11. si-ogv2-astral-sundial-mosaic-plinth (2x2): 별자리 원판 천공 해시계 석대."""
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16, 28, 11, 3.5)

    # Mosaic-inlaid square marble plinth + fluted shaft
    marble_plinth(cv, 6, 21, 20, 3, 6, seed=111, gold_trim=True, azure_inlay=True)
    fluted_marble_shaft(cv, 16, 14, 21, 4, gold_bands=True)

    # Wide 3/4 elliptical astral sundial plate (cx=16, cy=11, rx=11.5, ry=5.5)
    cv.fill_ellipse(16, 12.2, 11.5, 5.5, cv.c("stone", 0))
    cv.fill_ellipse(16, 11.5, 11.5, 5.5, cv.c("orange", 4))
    cv.fill_ellipse(16, 11.0, 10.5, 4.7, cv.c("yellow", 5))
    # Deep starlight-sapphire mosaic dial face
    cv.fill_ellipse(16, 11.0, 9.2, 4.0, cv.c("navy", 1))
    cv.fill_ellipse(16, 11.0, 7.2, 3.0, cv.c("blue", 2))
    cv.stroke_ellipse(16, 11.0, 6.8, 2.8, cv.c("glass", 4))

    # Constellation star-dot markers around perimeter (zero numerals!)
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        sx = int(round(16 + 8.0 * math.cos(ang)))
        sy = int(round(11.0 + 3.4 * math.sin(ang)))
        cv.set_px(sx, sy, cv.c("yellow", 5) if i % 3 == 0 else cv.c("glass", 6))

    # Crisp cast shadow across right side of dial from top-left sunlight
    cv.line(16, 11, 23, 12, cv.c("navy", 0))
    cv.line(16, 11, 22, 13, cv.c("navy", 0))

    # Tall triangular golden gnomon fin rising from center
    gnomon_pts = [(15, 11), (16, 3), (20, 11)]
    cv.fill_poly(gnomon_pts, cv.c("orange", 5))
    cv.line(15, 11, 16, 3, cv.c("yellow", 5))
    cv.line(16, 3, 20, 11, cv.c("cha", 1))
    cv.set_px(17, 8, cv.c("glass", 6))  # starlight pinhole oculus
    return cv


def draw_12_feather_crest_wayfinder_post(ramps: dict) -> Canvas:
    """12. si-ogv2-feather-crest-wayfinder-post (2x3): 흰 날개 장식 항로 이정표 기둥."""
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(15, 44, 9.5, 3.0)

    # Stepped white-marble & gold base + sky-blossom tuft
    marble_plinth(cv, 8, 37, 14, 3, 6, seed=121, gold_trim=True)
    cv.set_px(9, 37, cv.c("foliage", 4))
    cv.set_px(10, 36, cv.c("glass", 6))
    cv.set_px(20, 37, cv.c("foliage", 3))
    cv.set_px(20, 36, cv.c("pink", 5))

    # Tall fluted white-marble wayfinder post
    fluted_marble_shaft(cv, 15, 9, 37, 2, gold_bands=True)
    # Mid golden collar
    cv.fill_rect(12, 22, 7, 2, cv.c("orange", 4))
    cv.set_px(13, 22, cv.c("yellow", 5))

    # Sculpted white feather-wing crest crowning the post apex
    feathered_wing(cv, 14, 9, -1, 7, 6, gold=False)
    feathered_wing(cv, 16, 9, +1, 7, 6, gold=False)
    aether_gem(cv, 15, 7, 2, 2)

    # 3/4 bevelled marble & brass wayfinder arm pointing right (zero text — inlaid chevron!)
    arm_pts = [(15, 12), (27, 12), (30, 15), (27, 18), (15, 18)]
    cv.fill_poly(arm_pts, cv.c("white", 5))
    cv.hline(15, 27, 12, cv.c("orange", 5))
    cv.hline(15, 27, 13, cv.c("white", 6))
    cv.hline(15, 27, 18, cv.c("stone", 0))
    cv.line(27, 12, 30, 15, cv.c("orange", 4))
    cv.line(27, 18, 30, 15, cv.c("stone", 0))
    # Azure directional chevrons inlaid on board
    for cx_v in (19, 23):
        cv.line(cx_v, 14, cx_v + 2, 15, cv.c("blue", 4))
        cv.line(cx_v, 16, cx_v + 2, 15, cv.c("glass", 5))

    # Hanging brass-caged sky-crystal lantern suspended beneath the arm
    cv.vline(24, 18, 21, cv.c("cha", 2))
    # Lantern cap
    cv.fill_poly([(24, 20), (20, 23), (28, 23)], cv.c("orange", 4))
    cv.hline(20, 28, 23, cv.c("cha", 1))
    # Glowing cyan crystal chamber
    cv.fill_rect(21, 24, 7, 6, cv.c("glass", 5))
    cv.fill_rect(23, 25, 3, 4, cv.c("white", 6))
    cv.vline(21, 24, 29, cv.c("cha", 1))
    cv.vline(27, 24, 29, cv.c("cha", 1))
    cv.hline(21, 27, 30, cv.c("orange", 4))
    cv.set_px(24, 31, cv.c("yellow", 5))
    return cv


def draw_13_golden_archway_cloud_trellis(ramps: dict) -> Canvas:
    """13. si-ogv2-golden-archway-cloud-trellis (3x3, mode='arch'): 하늘꽃 덩굴 금장 천공 회랑 아치문."""
    cv = Canvas(3, 3, ramps)
    # Foot shadows ONLY under left (rx=0) and right (rx=2) column bases — center portal stays clear!
    cv.ground_shadow(8, 44, 6.5, 2.5)
    cv.ground_shadow(39, 44, 6.5, 2.5)

    # Left & Right Corinthian white-marble pedestals and fluted columns
    marble_plinth(cv, 2, 37, 12, 3, 6, seed=131, gold_trim=True)
    marble_plinth(cv, 34, 37, 12, 3, 6, seed=133, gold_trim=True)
    fluted_marble_shaft(cv, 8, 16, 37, 4, gold_bands=True)
    fluted_marble_shaft(cv, 40, 16, 37, 4, gold_bands=True)

    # Ornate gilded Corinthian acanthus capitals (y=12..16)
    for cx_p in (8, 40):
        cv.box34(cx_p - 6, 12, 12, 2, 3, "orange", seed=135 + cx_p, grain="metal")
        cv.set_px(cx_p - 5, 13, cv.c("yellow", 5))
        cv.set_px(cx_p + 4, 13, cv.c("yellow", 5))
        cv.set_px(cx_p, 14, cv.c("yellow", 5))

    # Overhead 3/4 white-marble & golden trellis entablature + curved arch (center y>=17 stays open!)
    # Visible 3/4 top cornice & open golden pergola lattice (y=2..9)
    marble_plinth(cv, 1, 2, 46, 6, 4, seed=137, gold_trim=True)
    # Golden trellis slats across the 3/4 top plane so top plane reads unmistakably!
    for tx in range(5, 44, 4):
        cv.line(tx, 3, tx - 1, 7, cv.c("orange", 5 if tx < 26 else 4))
        cv.set_px(tx, 3, cv.c("yellow", 5))
    cv.hline(4, 43, 5, cv.c("yellow", 4))

    # Curved marble arch soffit spanning between columns (y=11..17, open underneath y>=17)
    for x in range(12, 36):
        u = (x - 23.5) / 12.5
        arch_y = int(round(11 + 5.5 * (u ** 2)))
        for y in range(11, arch_y + 1):
            cv.set_px(x, y, cv.c("white", 4 if u < 0 else 3))
        cv.set_px(x, arch_y, cv.c("orange", 5 if u < 0 else 3))
        cv.set_px(x, arch_y + 1, cv.c("stone", 0))

    # Central winged cyan keystone crest (x=21..26, y=8..14)
    feathered_wing(cv, 22, 11, -1, 5, 4, gold=True)
    feathered_wing(cv, 25, 11, +1, 5, 4, gold=True)
    aether_gem(cv, 24, 11, 2, 3)

    # Lush emerald cloud-vines & sky-azure blossoms trailing over trellis & upper columns
    vine_nodes = [
        (6, 7), (9, 9), (13, 6), (16, 11), (19, 5), (29, 5),
        (32, 11), (35, 6), (39, 9), (42, 7), (7, 19), (41, 20), (8, 24), (40, 25),
    ]
    for vx, vy in vine_nodes:
        cv.fill_ellipse(vx, vy, 2.2, 1.8, cv.c("foliage", 2))
        cv.fill_ellipse(vx - 0.4, vy - 0.4, 1.5, 1.2, cv.c("foliage", 5))
    for bx, by, br in (
        (10, 8, "glass"), (15, 10, "blue"), (18, 5, "pink"),
        (30, 5, "glass"), (33, 10, "pink"), (38, 8, "glass"),
        (7, 21, "glass"), (41, 22, "blue"),
    ):
        cv.set_px(bx, by, cv.c(br, 5))
        cv.set_px(bx + 1, by, cv.c("white", 6))
    return cv


def draw_14_aether_lantern_brazier_pair(ramps: dict) -> Canvas:
    """14. si-ogv2-aether-lantern-brazier-pair (2x2): 백대리석 성화 에테르 불꽃 화로."""
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16, 28, 12, 3.5)

    # Shared stepped white-marble sanctuary base supporting twin staggered chalice braziers
    marble_plinth(cv, 4, 23, 24, 3, 5, seed=141, gold_trim=True)

    # Rear-left taller chalice brazier (cx=11, bowl y=13) & front-right lower chalice brazier (cx=21, bowl y=16)
    for cx_b, y_bowl, rx_b in ((11, 13, 6), (21, 16, 6)):
        # Fluted marble chalice stem + gilded wing struts
        fluted_marble_shaft(cv, cx_b, y_bowl + 3, 24, 2, gold_bands=True)
        cv.line(cx_b - 4, y_bowl + 2, cx_b - 2, 23, cv.c("orange", 4))
        cv.line(cx_b + 4, y_bowl + 2, cx_b + 2, 23, cv.c("cha", 3))
        # Wide 3/4 marble & gold fire chalice bowl
        cv.cylinder34(cx_b, y_bowl, rx_b, 2, 4, "white", rim_ramp="orange", liquid_ramp="blue", seed=143 + cx_b)
        gold_ring_ellipse(cv, cx_b, y_bowl, rx_b, 2.2, steps=40)

        # Roaring blue-white aether sanctuary flame with crisp deep-azure outer aura
        fh = 10 if cx_b == 11 else 9
        yb = y_bowl
        cv.fill_poly([(cx_b - 1, yb - fh - 1), (cx_b - 5, yb - 2), (cx_b + 5, yb - 2)], cv.c("blue", 1))
        cv.fill_ellipse(cx_b, yb - fh // 3, 4.0, fh * 0.45, cv.c("blue", 3))
        cv.fill_poly([(cx_b - 1, yb - fh), (cx_b - 4, yb - 2), (cx_b + 4, yb - 2)], cv.c("glass", 5))
        cv.fill_poly([(cx_b + 2, yb - fh + 2), (cx_b - 2, yb - 2), (cx_b + 4, yb - 2)], cv.c("teal", 4))
        cv.fill_ellipse(cx_b, yb - fh // 3, 2.2, fh * 0.28, cv.c("glass", 6))
        cv.fill_poly([(cx_b, yb - fh + 3), (cx_b - 1, yb - 2), (cx_b + 1, yb - 2)], cv.c("white", 6))

    # Floating blue-white sparks above both flames
    for sx, sy in ((9, 2), (13, 4), (19, 5), (23, 6), (16, 9)):
        cv.set_px(sx, sy, cv.c("glass", 6) if sy % 2 == 0 else cv.c("white", 6))
    return cv


def draw_15_starlight_mosaic_round_seal(ramps: dict) -> Canvas:
    """15. si-ogv2-starlight-mosaic-round-seal (3x3, mode='decal', foot_h=0): 황금 팔각 별 청옥 광장 바닥 문장."""
    cv = Canvas(3, 3, ramps)
    cx, cy = 23.5, 23.5

    # Circular sky-plaza floor medallion (subtle 3/4 foreshortening rx=21.5, ry=20.5)
    rx_out, ry_out = 21.5, 20.5
    for y in range(48):
        for x in range(48):
            dx = (x - cx) / rx_out
            dy = (y - cy) / ry_out
            r = math.sqrt(dx * dx + dy * dy)
            if r > 1.0:
                continue
            ang = math.atan2(y - cy, x - cx)
            if r >= 0.93:
                # Outer dark stone kerb contour
                col = cv.c("stone", 0 if (dx + dy) > 0 else 1)
            elif r >= 0.76:
                # White-marble radial keystone paver ring
                sector = int(round((ang + math.pi) / (math.pi / 8)))
                seam = abs(((ang + math.pi) % (math.pi / 8)) - (math.pi / 16)) > (math.pi / 16 - 0.09)
                if seam:
                    col = cv.c("coolwhite", 2)
                else:
                    col = cv.c("white", 6 if (sector % 2 == 0 and dx + dy < 0.2) else 5)
            elif r >= 0.70:
                # Golden inlaid ring border
                col = cv.c("yellow", 5) if (dx + dy) < -0.2 else cv.c("orange", 4)
            else:
                # Inner teal-jade & starlight-sapphire mosaic field
                checker = (int(x // 3) + int(y // 3)) % 2 == 0
                if r < 0.42:
                    col = cv.c("navy", 2 if checker else 3)
                else:
                    col = cv.c("teal", 3 if checker else 2) if (int(round(ang * 4)) % 2 == 0) else cv.c("glass", 3 if checker else 4)
            cv.set_px(x, y, col)

    # Crisp 8-pointed golden star compass rose spanning the medallion
    pts_major = 8
    for i in range(pts_major):
        ang = i * (math.pi / 4.0)
        is_cardinal = (i % 2 == 0)
        tip_r = 16.5 if is_cardinal else 13.0
        tx = cx + tip_r * math.cos(ang)
        ty = cy + (tip_r * 0.95) * math.sin(ang)
        la = ang - 0.26
        ra = ang + 0.26
        bx_l, by_l = cx + 5.0 * math.cos(la), cy + 4.8 * math.sin(la)
        bx_r, by_r = cx + 5.0 * math.cos(ra), cy + 4.8 * math.sin(ra)
        cv.fill_poly([(cx, cy), (tx, ty), (bx_l, by_l)], cv.c("yellow" if is_cardinal else "orange", 5))
        cv.fill_poly([(cx, cy), (tx, ty), (bx_r, by_r)], cv.c("orange" if is_cardinal else "cha", 4))
        cv.line(int(round(tx)), int(round(ty)), int(round(bx_r)), int(round(by_r)), cv.c("cha", 1))

    # Inner octagonal golden bezel & luminous cyan starlight cabochon
    gold_ring_ellipse(cv, cx, cy, 5.5, 5.2, steps=48)
    aether_gem(cv, 24, 24, 3, 3)
    return cv


def draw_16_griffin_roost_perch_stand(ramps: dict) -> Canvas:
    """16. si-ogv2-griffin-roost-perch-stand (2x3): 황금 횃대와 안장 그리핀 계류대."""
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(16, 44, 12, 4.0)

    # Circular stone & woven golden-straw griffin nest base (cx=16, y=33..44)
    cv.cylinder34(16, 35, 12, 4, 6, "white", rim_ramp="orange", seed=161)
    # Woven straw nest ring & soft feather lining inside top plane
    cv.fill_ellipse(16, 34.5, 10.5, 3.6, cv.c("straw", 2))
    cv.fill_ellipse(16, 34.2, 8.8, 2.8, cv.c("straw", 4))
    for dx in range(-9, 10, 2):
        cv.set_px(16 + dx, 35 + (1 if abs(dx) < 5 else 0), cv.c("yellow", 4))
    # Fallen white-and-gold griffin feathers on nest
    cv.line(9, 34, 12, 33, cv.c("white", 6))
    cv.line(20, 35, 23, 34, cv.c("white", 6))
    cv.set_px(12, 33, cv.c("orange", 5))

    # Tall carved marble & timber roost pillar rising at x=13
    fluted_marble_shaft(cv, 13, 12, 35, 2, gold_bands=True)

    # Side wooden saddle-rack arm at y=22..30 holding a sky-rider leather saddle
    cv.box34(15, 22, 12, 3, 3, "wood", seed=163, grain="wood")
    # Azure & gold quilted saddlecloth
    cv.fill_poly([(16, 20), (26, 20), (27, 29), (15, 29)], cv.c("blue", 3))
    cv.hline(15, 27, 29, cv.c("yellow", 5))
    # Rich russet-leather griffin saddle with pommel, cantle & brass stirrup
    cv.fill_poly([(17, 18), (25, 18), (25, 26), (17, 26)], cv.c("brick", 4))
    cv.hline(17, 25, 18, cv.c("aka", 6))
    cv.vline(17, 18, 26, cv.c("cha", 1))
    cv.vline(25, 18, 26, cv.c("cha", 1))
    # Hanging brass stirrup with crisp dark contour
    cv.vline(21, 25, 30, cv.c("cha", 1))
    cv.fill_ellipse(21, 31, 2.1, 2.1, cv.c("cha", 0))
    cv.stroke_ellipse(21, 31, 1.5, 1.5, cv.c("yellow", 5))
    cv.set_px(21, 31, cv.c("cha", 2))

    # Heavy T-shaped golden perch bar across top (x=4..27, y=7..12) with leather talon-wrap
    cv.box34(4, 8, 24, 2, 3, "orange", seed=165, grain="metal")
    # Talon-grip corded leather wrap in middle of perch
    for wx in range(9, 20):
        cv.vline(wx, 8, 10, cv.c("cha", 4 if wx % 2 == 0 else 2))
    # Sculpted golden eagle/griffin finials on perch ends
    feathered_wing(cv, 5, 9, -1, 3, 4, gold=True)
    feathered_wing(cv, 26, 9, +1, 3, 4, gold=True)
    return cv


def draw_17_cloudberry_nectar_market_cart(ramps: dict) -> Canvas:
    """17. si-ogv2-cloudberry-nectar-market-cart (3x2): 하늘빛 차양 구름열매 다과 수레."""
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(6, 25, 36, 5)

    # White-marble-lacquered & cedar 3/4 market cart body (x=7..38, y=14..24)
    cv.box34(7, 14, 31, 4, 8, "white", seed=171, grain="wood")
    cv.hline(8, 37, 18, cv.c("orange", 5))
    cv.hline(8, 37, 23, cv.c("cedar", 3))
    # Wooden push-handles extending on right (x=38..45)
    cv.line(38, 16, 45, 15, cv.c("wood", 2))
    cv.line(38, 17, 45, 16, cv.c("cedar", 5))
    cv.set_px(45, 15, cv.c("orange", 5))

    # Slim brass canopy poles at 4 corners
    for px_p in (8, 36):
        cv.vline(px_p, 9, 15, cv.c("cha", 2))
        cv.vline(px_p + 1, 9, 15, cv.c("orange", 5))

    # Goods arranged on cart counter top plane (y=11..16):
    # 1) Left wicker basket brimming with pink cloudberries
    cv.cylinder34(14, 13, 4, 2, 3, "straw", rim_ramp="straw", seed=173)
    for bx, by in ((12, 12), (14, 11), (16, 12), (13, 13), (15, 13)):
        cv.fill_ellipse(bx, by, 1.3, 1.2, cv.c("pink", 4))
        cv.set_px(bx, by - 1, cv.c("pink", 5))
    # 2) Middle wicker basket brimming with luminous sky-azure cloudberries
    cv.cylinder34(23, 13, 4, 2, 3, "straw", rim_ramp="straw", seed=175)
    for bx, by in ((21, 12), (23, 11), (25, 12), (22, 13), (24, 13)):
        cv.fill_ellipse(bx, by, 1.3, 1.2, cv.c("blue", 4))
        cv.set_px(bx, by - 1, cv.c("glass", 6))
    # 3) Right gleaming golden nectar ewer + two tiny goblets
    cv.fill_ellipse(31, 13, 2.5, 2.8, cv.c("cha", 1))
    cv.fill_ellipse(31, 13, 1.8, 2.2, cv.c("orange", 5))
    cv.vline(31, 10, 11, cv.c("yellow", 5))
    cv.line(31, 11, 34, 10, cv.c("yellow", 5))  # spout
    cv.set_px(29, 11, cv.c("orange", 4))       # handle
    cv.fill_rect(34, 13, 2, 2, cv.c("yellow", 5))

    # Striped sky-azure & cloud-white 3/4 canopy awning (x=5..39, y=2..10)
    for y in range(2, 9):
        inset = (8 - y) // 2
        for x in range(5 + inset, 40 - inset):
            stripe = ((x - 5) // 4) % 2 == 0
            if y == 2:
                col = cv.c("blue", 1)
            elif stripe:
                col = cv.c("glass", 6 if y < 5 else 5)
            else:
                col = cv.c("white", 6 if y < 5 else 5)
            cv.set_px(x, y, col)
    # Scalloped awning front valance + golden tassels (y=9..10)
    for x in range(5, 40):
        stripe = ((x - 5) // 4) % 2 == 0
        cv.set_px(x, 9, cv.c("blue" if stripe else "coolwhite", 4))
        if x % 2 == 0:
            cv.set_px(x, 10, cv.c("yellow", 5) if x % 4 == 0 else cv.c("blue", 2))

    # Two spoked brass-rimmed wheels in front of cart skirt
    for wx in (15, 31):
        cv.fill_ellipse(wx, 25, 4.5, 4.5, cv.c("wood", 0))
        cv.stroke_ellipse(wx, 25, 4.2, 4.2, cv.c("orange", 4))
        cv.fill_ellipse(wx, 25, 3.0, 3.0, cv.c("cedar", 2))
        cv.hline(wx - 3, wx + 3, 25, cv.c("orange", 4))
        cv.vline(wx, 22, 28, cv.c("orange", 4))
        cv.set_px(wx, 25, cv.c("yellow", 5))
    return cv


def draw_18_ancient_sky_tablet_lectern(ramps: dict) -> Canvas:
    """18. si-ogv2-ancient-sky-tablet-lectern (2x2): 날개 부조 대리석 석판 기록대."""
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16, 28, 11, 3.5)

    # Stepped white-marble base & column with spread wing relief on front
    marble_plinth(cv, 7, 23, 18, 3, 5, seed=181, gold_trim=True)
    fluted_marble_shaft(cv, 16, 14, 23, 4, gold_bands=True)
    feathered_wing(cv, 14, 18, -1, 6, 4, gold=True)
    feathered_wing(cv, 17, 18, +1, 6, 4, gold=True)
    aether_gem(cv, 16, 18, 2, 2)

    # Angled 3/4 slanted marble lectern desk (x=4..27, y=5..15)
    desk_pts = [(6, 5), (25, 5), (28, 13), (3, 13)]
    cv.fill_poly(desk_pts, cv.c("white", 5))
    # Front lip ledge supporting the tablets (y=13..15)
    cv.fill_rect(3, 13, 26, 3, cv.c("orange", 4))
    cv.hline(3, 28, 13, cv.c("yellow", 5))
    cv.hline(3, 28, 15, cv.c("cha", 1))
    cv.line(6, 5, 3, 13, cv.c("stone", 0))
    cv.line(25, 5, 28, 13, cv.c("stone", 0))
    cv.hline(6, 25, 5, cv.c("stone", 1))

    # Open twin ancient sky-stone tablets resting on lectern (left x=6..15, right x=16..25, y=6..12)
    for tx0 in (6, 16):
        tab_pts = [(tx0 + 1, 6), (tx0 + 9, 6), (tx0 + 9, 12), (tx0, 12)]
        cv.fill_poly(tab_pts, cv.c("rooftile", 2 if tx0 == 16 else 3))
        cv.hline(tx0 + 1, tx0 + 8, 6, cv.c("coolwhite", 4))
        # Geometric golden star-glyph bands (zero Latin text!)
        for gy in (8, 10):
            for gx in range(tx0 + 2, tx0 + 8, 2):
                cv.set_px(gx, gy, cv.c("yellow", 5) if (gx + gy) % 4 == 0 else cv.c("orange", 4))
    # Central golden spine clasp + hanging cyan crystal bookmark tassel
    cv.vline(15, 6, 13, cv.c("yellow", 5))
    cv.vline(16, 13, 17, cv.c("glass", 6))
    cv.set_px(16, 17, cv.c("teal", 5))
    return cv


def draw_19_gilded_wing_treasure_coffer(ramps: dict) -> Canvas:
    """19. si-ogv2-gilded-wing-treasure-coffer (2x2): 황금 날개 청옥 자물쇠 천공 보물함."""
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(5, 24, 22, 5)

    # Four gilded claw feet under coffer corners
    for fx in (6, 24):
        cv.fill_rect(fx, 25, 3, 3, cv.c("orange", 4))
        cv.set_px(fx, 25, cv.c("yellow", 5))
        cv.hline(fx, fx + 2, 27, cv.c("cha", 1))

    # Silver-white marble & mithril-steel lower chest body (x=5..26, y=15..25)
    cv.box34(5, 15, 22, 3, 8, "coolwhite", seed=191, grain="metal")
    cv.hline(5, 26, 25, cv.c("steel", 0))

    # Vaulted 3/4 domed lid (x=5..26, y=8..16) with broad sunlit silver-white top plane
    for y in range(8, 16):
        inset = max(0, (11 - y))
        for x in range(5 + inset, 27 - inset):
            if x in (5 + inset, 26 - inset) or y == 8:
                col = cv.c("steel", 1)
            elif y <= 11:
                col = cv.c("white", 6 if x < 18 else 5)
            elif y <= 13:
                col = cv.c("coolwhite", 5 if x < 18 else 4)
            else:
                col = cv.c("steel", 5 if x < 18 else 4)
            cv.set_px(x, y, col)

    # Three heavy golden reinforcing straps over lid & front face
    for sx in (8, 15, 22):
        for y in range(9, 25):
            if cv.get_px(sx, y)[3] > 0:
                cv.set_px(sx, y, cv.c("yellow", 5) if y < 14 else cv.c("orange", 4))
                cv.set_px(sx + 1, y, cv.c("orange", 5) if y < 14 else cv.c("cha", 4))

    # Sculpted golden wings flaring out from upper-left & upper-right corners
    feathered_wing(cv, 6, 15, -1, 4, 6, gold=True)
    feathered_wing(cv, 25, 15, +1, 4, 6, gold=True)

    # Golden rim band + central faceted teal-jade / sapphire lock escutcheon
    cv.hline(5, 26, 15, cv.c("orange", 5))
    cv.hline(5, 26, 16, cv.c("cha", 2))
    cv.fill_rect(13, 15, 6, 6, cv.c("orange", 5))
    cv.stroke_ellipse(15.5, 18, 3.2, 3.2, cv.c("cha", 1))
    # Jade-teal lock gem
    cv.fill_ellipse(15.5, 18, 2.0, 2.2, cv.c("teal", 1))
    cv.fill_ellipse(15.5, 18, 1.4, 1.6, cv.c("teal", 5))
    cv.set_px(15, 17, cv.c("glass", 6))
    return cv


def draw_20_wind_vane_anemometer_tower(ramps: dict) -> Canvas:
    """20. si-ogv2-wind-vane-anemometer-tower (2x3): 황동 풍배 대리석 기상 풍속 관측탑."""
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(16, 44, 11.5, 3.5)

    # Octagonal white-marble instrument plinth with recessed brass barometer & cyan gauge
    oct_marble_base(cv, 16, 35, 10, 4, 6, gold_rim=True, seed=201)
    cv.fill_rect(14, 39, 4, 4, cv.c("cha", 1))
    cv.fill_rect(15, 40, 2, 2, cv.c("glass", 6))

    # Tapered fluted marble & brass-ribbed observation tower shaft (y=19..35)
    fluted_marble_shaft(cv, 16, 19, 35, 4, gold_bands=True)
    cv.hline(12, 20, 27, cv.c("orange", 4))
    # Vertical cyan barometer tube inset into shaft front
    cv.vline(16, 22, 32, cv.c("glass", 5))
    cv.set_px(16, 23, cv.c("white", 6))

    # 3/4 circular marble & brass collar gallery at y=18
    cv.cylinder34(16, 17, 8, 3, 2, "white", rim_ramp="orange", seed=203)
    gold_ring_ellipse(cv, 16, 17, 8, 3, steps=48)

    # Central vertical brass rotor mast (y=3..17)
    cv.vline(15, 3, 17, cv.c("orange", 5))
    cv.vline(16, 3, 17, cv.c("cha", 2))

    # 4-cup spinning brass anemometer rotor (y=11..15)
    cv.hline(6, 25, 13, cv.c("cha", 3))
    cv.line(10, 11, 21, 15, cv.c("orange", 4))
    # Hemispherical brass wind cups (left, right, back-left, front-right)
    for cx_c, cy_c, open_dark in ((6, 13, True), (25, 13, False), (10, 11, False), (21, 15, True)):
        cv.fill_ellipse(cx_c, cy_c, 2.2, 1.8, cv.c("cha", 1))
        cv.fill_ellipse(cx_c, cy_c, 1.6, 1.3, cv.c("cha", 2) if open_dark else cv.c("yellow", 5))
        if not open_dark:
            cv.set_px(cx_c - 1, cy_c - 1, cv.c("white", 6))

    # Upper gilded feathered directional wind-vane arrow (x=6..26, y=5..9)
    cv.hline(7, 25, 7, cv.c("orange", 5))
    cv.hline(7, 25, 8, cv.c("cha", 2))
    # Arrowhead on right
    cv.fill_poly([(26, 7), (22, 5), (22, 9)], cv.c("yellow", 5))
    # Feathered tailfin on left
    cv.fill_poly([(6, 5), (11, 7), (10, 9), (5, 9)], cv.c("orange", 5))
    cv.line(6, 5, 11, 7, cv.c("yellow", 5))

    # Glowing cyan aether lightning finial orb at apex
    aether_gem(cv, 16, 3, 2, 2)
    return cv


# ---------------------------------------------------------------------------
# Strict 20-Item Manifest (`sky_island`)
# ---------------------------------------------------------------------------
SPECS: list[tuple[dict, object]] = [
    (
        {
            "id": "si-ogv2-aether-compass-pedestal",
            "name": "천공 에테르 나침반 팔각 석대",
            "desc": "백대리석 팔각 석대 위에 황금 링과 하늘빛 마석이 회전하는 천공 나침반",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["하늘섬", "천공성소", "나침반", "에테르마석", "백대리석석대"],
        },
        draw_01_aether_compass_pedestal,
    ),
    (
        {
            "id": "si-ogv2-skyship-brass-mooring-post",
            "name": "비공정 황동 고리 계류 기둥",
            "desc": "금장 백석 기단 위에 굵은 마법 밧줄과 고리를 감은 비공정 계류 기둥",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["하늘섬", "비공정선착장", "계류기둥", "황동고리", "마법밧줄"],
        },
        draw_02_skyship_brass_mooring_post,
    ),
    (
        {
            "id": "si-ogv2-winged-valkyrie-marble-statue",
            "name": "날개 수호여신 백대리석 조각상",
            "desc": "금빛 창을 든 날개 달린 천공 수호여신 백대리석 조각상과 꽃 기단",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["하늘섬", "천공성소", "수호여신상", "백대리석", "황금창"],
        },
        draw_03_winged_valkyrie_marble_statue,
    ),
    (
        {
            "id": "si-ogv2-celestial-armillary-orrery",
            "name": "백대리석 원형 단상 황동 천구의",
            "desc": "대리석 원형 단상 위 세 겹의 황동 궤도 고리와 푸른 에테르 구체 천구의",
            "w": 3,
            "h": 3,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["하늘섬", "천문관측", "천구의", "황동궤도", "에테르구체"],
        },
        draw_04_celestial_armillary_orrery,
    ),
    (
        {
            "id": "si-ogv2-wind-chime-golden-harp",
            "name": "날개 조각 백석 바람 공명 하프",
            "desc": "날개 조각 백석 프레임에 황금 현이 달린 바람의 공명 하프",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["하늘섬", "천공성소", "공명하프", "황금현", "바람종"],
        },
        draw_05_wind_chime_golden_harp,
    ),
    (
        {
            "id": "si-ogv2-levitating-mana-crystal-spire",
            "name": "금테 대리석 받침 부유 마석 기둥",
            "desc": "금테 대리석 받침 위로 공중에 떠서 하늘빛 광채를 뿜는 부유 마석 기둥",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["하늘섬", "부유마석", "결계석", "하늘빛수정", "대리석받침"],
        },
        draw_06_levitating_mana_crystal_spire,
    ),
    (
        {
            "id": "si-ogv2-cloud-cascade-marble-basin",
            "name": "백대리석 이단 구름 안개 분수",
            "desc": "하얀 백대리석 이단 수반에서 맑은 하늘빛 물줄기와 구름 안개가 흐르는 분수",
            "w": 3,
            "h": 3,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["하늘섬", "천공분수", "백대리석수반", "구름안개", "하늘빛물결"],
        },
        draw_07_cloud_cascade_marble_basin,
    ),
    (
        {
            "id": "si-ogv2-airship-propeller-engine-rig",
            "name": "황동 프로펠러 비공정 정비 엔진",
            "desc": "나무 거치대 위에 황동 날개 프로펠러와 에테르 실린더를 얹은 정비 엔진",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["하늘섬", "비공정정비", "프로펠러", "에테르엔진", "목재거치대"],
        },
        draw_08_airship_propeller_engine_rig,
    ),
    (
        {
            "id": "si-ogv2-sunlit-marble-colonnette-bench",
            "name": "금빛 덩굴 백대리석 정원 벤치",
            "desc": "금빛 덩굴 부조를 새긴 반원형 백대리석 정원 벤치와 화분 쌍",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["하늘섬", "천공정원", "대리석벤치", "금빛덩굴", "화분쌍"],
        },
        draw_09_sunlit_marble_colonnette_bench,
    ),
    (
        {
            "id": "si-ogv2-skyfarer-cargo-parachute-crates",
            "name": "흰 낙하산과 에테르 보급 화물 더미",
            "desc": "접힌 흰 낙하산 천과 황동 자물쇠 보급 상자 에테르 통을 묶은 화물 더미",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "tags": ["하늘섬", "비공정화물", "낙하산보급품", "보급상자", "에테르통"],
        },
        draw_10_skyfarer_cargo_parachute_crates,
    ),
    (
        {
            "id": "si-ogv2-astral-sundial-mosaic-plinth",
            "name": "별자리 원판 천공 해시계 석대",
            "desc": "황금 바늘과 푸른 별자리 눈금 원판을 올린 천공 해시계 석대",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["하늘섬", "천문관측", "해시계", "별자리원판", "백대리석석대"],
        },
        draw_11_astral_sundial_mosaic_plinth,
    ),
    (
        {
            "id": "si-ogv2-feather-crest-wayfinder-post",
            "name": "흰 날개 장식 항로 이정표 기둥",
            "desc": "흰 날개 장식과 하늘빛 수정 등불이 매달린 백대리석 항로 이정표",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["하늘섬", "항로이정표", "날개장식", "수정등불", "백대리석기둥"],
        },
        draw_12_feather_crest_wayfinder_post,
    ),
    (
        {
            "id": "si-ogv2-golden-archway-cloud-trellis",
            "name": "하늘꽃 덩굴 금장 천공 회랑 아치문",
            "desc": "금장 코린트식 쌍기둥과 푸른 하늘꽃 덩굴이 얽힌 천공 회랑 아치문",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "arch",
            "gate_kind": "structure",
            "tags": ["하늘섬", "천공회랑", "아치문", "코린트기둥", "하늘꽃덩굴"],
        },
        draw_13_golden_archway_cloud_trellis,
    ),
    (
        {
            "id": "si-ogv2-aether-lantern-brazier-pair",
            "name": "백대리석 성화 에테르 불꽃 화로",
            "desc": "백대리석 잔 받침 위에서 청백색 에테르 불꽃이 타오르는 성화 화로",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["하늘섬", "천공성소", "성화화로", "에테르불꽃", "백대리석받침"],
        },
        draw_14_aether_lantern_brazier_pair,
    ),
    (
        {
            "id": "si-ogv2-starlight-mosaic-round-seal",
            "name": "황금 팔각 별 청옥 광장 바닥 문장",
            "desc": "백대리석과 황금 팔각 별 문양 청옥 타일을 정교하게 맞춘 천공 광장 바닥 문장",
            "w": 3,
            "h": 3,
            "foot_h": 0,
            "mode": "decal",
            "gate_kind": "other",
            "tags": ["하늘섬", "천공광장", "바닥문장", "별빛모자이크", "청옥타일"],
        },
        draw_15_starlight_mosaic_round_seal,
    ),
    (
        {
            "id": "si-ogv2-griffin-roost-perch-stand",
            "name": "황금 횃대와 안장 그리핀 계류대",
            "desc": "황금 횃대와 가죽 안장 깃털 둥지를 갖춘 하늘섬 그리핀 계류대",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["하늘섬", "그리핀계류대", "황금횃대", "가죽안장", "깃털둥지"],
        },
        draw_16_griffin_roost_perch_stand,
    ),
    (
        {
            "id": "si-ogv2-cloudberry-nectar-market-cart",
            "name": "하늘빛 차양 구름열매 다과 수레",
            "desc": "하늘빛 차양 수레 위에 구름열매 바구니와 황금 주전자를 진열한 다과 수레",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["하늘섬", "천공시장", "다과수레", "구름열매", "황금주전자"],
        },
        draw_17_cloudberry_nectar_market_cart,
    ),
    (
        {
            "id": "si-ogv2-ancient-sky-tablet-lectern",
            "name": "날개 부조 대리석 석판 기록대",
            "desc": "날개 부조 대리석 독서대 위에 황금 문양 석판을 펼쳐 둔 천공 기록대",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["하늘섬", "천공성소", "석판기록대", "날개부조", "대리석독서대"],
        },
        draw_18_ancient_sky_tablet_lectern,
    ),
    (
        {
            "id": "si-ogv2-gilded-wing-treasure-coffer",
            "name": "황금 날개 청옥 자물쇠 천공 보물함",
            "desc": "백은색 몸체에 황금 날개 장식과 청옥 자물쇠를 단 천공 보물함",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "tags": ["하늘섬", "천공보물함", "황금날개", "청옥자물쇠", "백은색상자"],
        },
        draw_19_gilded_wing_treasure_coffer,
    ),
    (
        {
            "id": "si-ogv2-wind-vane-anemometer-tower",
            "name": "황동 풍배 대리석 기상 풍속 관측탑",
            "desc": "황동 풍배와 방향 날개가 회전하는 대리석 기상 풍속 관측탑",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["하늘섬", "기상관측탑", "풍속계", "황동풍배", "백대리석탑"],
        },
        draw_20_wind_vane_anemometer_tower,
    ),
]


def main() -> None:
    ramps, allowed_rgb, pal_path = load_ramps("sky-island.json")
    items = [meta for meta, _ in SPECS]

    # Strict extra checks: exact keys, pure Korean (zero [A-Za-z]), len(desc) <= 56, unique desc, forbidden words
    expected_keys = {"id", "name", "desc", "w", "h", "foot_h", "mode", "gate_kind", "tags"}
    descs: set[str] = set()
    ascii_any = re.compile(r"[A-Za-z]")
    forbidden = ("봉인 제단", "봉인", "제단")
    for it in items:
        if set(it.keys()) != expected_keys:
            raise RuntimeError(f"Exact key mismatch on {it.get('id')}: {set(it.keys())}")
        if len(it["desc"]) > 56:
            raise RuntimeError(f"desc exceeds 56 chars ({len(it['desc'])}) on {it['id']}: {it['desc']}")
        if it["desc"] in descs:
            raise RuntimeError(f"Duplicate desc: {it['desc']}")
        descs.add(it["desc"])
        for field_val in (it["name"], it["desc"], *it["tags"]):
            if ascii_any.search(field_val):
                raise RuntimeError(f"ASCII letter in Korean field '{field_val}' ({it['id']})")
            for fw in forbidden:
                if fw in field_val:
                    raise RuntimeError(f"Forbidden word '{fw}' in '{field_val}' ({it['id']})")

    validate_worker_meta(items, 20, "sky_island")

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
