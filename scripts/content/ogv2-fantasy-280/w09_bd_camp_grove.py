#!/usr/bin/env python3
"""Worker W09 — `beodeul_city` Adventurer Field Camp, Sacred Grove & Pastoral Fantasy (16 outdoor sprites).

Generates:
  - `tiledata/fantasy-ogv2-280/track2-beodeul-outdoor/pieces/bd-v8-out-*.png` (16 sprites)
  - `tiledata/fantasy-ogv2-280/track2-beodeul-outdoor/meta_w09.json`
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
    ASCII_WORD_RE,
    TRANSPARENT,
    Canvas,
    Color,
    h2d,
    load_ramps,
    save_and_verify,
    validate_worker_meta,
)

ROOT = SCRIPT_DIR.parents[2]
OUT_BASE = ROOT / "tiledata" / "fantasy-ogv2-280" / "track2-beodeul-outdoor"
PIECES_DIR = OUT_BASE / "pieces"
META_PATH = OUT_BASE / "meta_w09.json"

BEODEUL_FORBIDDEN = (
    "물이 솟는 돌 샘",
    "봉인 제단",
    "쪽지",
    "기록부",
    "장부",
)


# ---------------------------------------------------------------------------
# Organic & Material Craftsmanship Helpers (Keyaki multi-tuft & 3/4 rocks)
# ---------------------------------------------------------------------------

def leaf_tuft(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    ramp: str = "foliage",
    *,
    seed: int = 13,
    gold_mix: float = 0.0,
    dark_skirt: bool = True,
) -> None:
    """Multi-lobed serrated leaf cluster (keyaki-style, NEVER a smooth circle)."""
    p1 = (seed * 0.73) % (2 * math.pi)
    p2 = (seed * 1.37) % (2 * math.pi)
    p3 = (seed * 2.11) % (2 * math.pi)
    x0 = max(0, int(math.floor(cx - rx - 3)))
    x1 = min(cv.w - 1, int(math.ceil(cx + rx + 3)))
    y0 = max(0, int(math.floor(cy - ry - 3)))
    y1 = min(cv.h - 1, int(math.ceil(cy + ry + 3)))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            ang = math.atan2(dy, dx)
            # Multi-frequency organic lobes + pixel leaf notches
            lobe = (
                1.0
                + 0.16 * math.sin(5.0 * ang + p1)
                + 0.12 * math.cos(7.0 * ang + p2)
                + 0.08 * math.sin(11.0 * ang + p3)
            )
            notch = ((h2d(x, y, seed) % 7) - 3) * 0.035
            dist = math.sqrt(dx * dx + dy * dy) / max(0.55, lobe + notch)
            if dist > 1.0:
                continue

            # Directional top-left sunlight + internal leaf sub-clumps
            lit = (-0.62 * dx - 0.78 * dy)
            clump = ((h2d(x // 2, y // 2, seed + 29) % 9) - 4) * 0.09
            detail = ((h2d(x, y, seed + 71) % 5) - 2) * 0.06
            val = lit + clump + detail

            if dist > 0.86:
                if dy > 0.08 or dx > 0.22:
                    col = cv.c(ramp, 0)
                elif val > 0.35:
                    col = cv.c("yellow" if gold_mix > 0.45 else ramp, 4 if gold_mix > 0.45 else 4)
                else:
                    col = cv.c(ramp, 1)
            else:
                if dark_skirt and dy > 0.48 and dist > 0.62:
                    col = cv.c(ramp, 0 if dy > 0.68 else 1)
                elif val > 0.52:
                    if gold_mix > 0.15 and (h2d(x // 2, y // 2, seed + 101) % 100) < int(gold_mix * 100):
                        col = cv.c("yellow", 5 if val > 0.78 else 4)
                    else:
                        col = cv.c(ramp, 6 if len(cv.R[ramp]) > 6 and val > 0.78 else 5)
                elif val > 0.18:
                    if gold_mix > 0.25 and (h2d(x // 2, y // 2, seed + 131) % 100) < int(gold_mix * 85):
                        col = cv.c("straw", 4 if val > 0.34 else 3)
                    else:
                        col = cv.c(ramp, 4)
                elif val > -0.18:
                    col = cv.c(ramp, 3)
                elif val > -0.48:
                    col = cv.c(ramp, 2)
                else:
                    col = cv.c(ramp, 1)
            cv.set_px(x, y, col)


def rock_mass(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    ramp: str = "stone",
    *,
    seed: int = 23,
    moss_top: float = 0.0,
) -> None:
    """Chiseled 3/4 boulder / crag block with lit top plane, angular facets & dark contour."""
    p1 = (seed * 0.91) % (2 * math.pi)
    p2 = (seed * 1.63) % (2 * math.pi)
    x0 = max(0, int(math.floor(cx - rx - 2)))
    x1 = min(cv.w - 1, int(math.ceil(cx + rx + 2)))
    y0 = max(0, int(math.floor(cy - ry - 2)))
    y1 = min(cv.h - 1, int(math.ceil(cy + ry + 2)))
    rmax = len(cv.R[ramp]) - 1

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            ang = math.atan2(dy, dx)
            shape = 1.0 + 0.13 * math.cos(3.0 * ang + p1) + 0.09 * math.sin(5.0 * ang + p2)
            # Flatten bottom slightly for grounded feel
            if dy > 0.35:
                shape *= 0.94
            dist = math.sqrt(dx * dx + dy * dy) / max(0.6, shape)
            if dist > 1.0:
                continue

            if dist > 0.85:
                col = cv.c(ramp, 0 if (dy > -0.25 or dx > 0.15) else 1)
            else:
                # Top plane vs front-left vs front-right facet
                if dy < -0.22 - 0.12 * dx:
                    idx = min(rmax, 5 if dx < 0.15 else 4)
                    if h2d(x, y, seed + 5) % 9 == 0:
                        idx = min(rmax, idx + 1)
                elif dx < -0.1 + 0.15 * dy:
                    idx = 3 if dy < 0.35 else 2
                    if (x + y * 2) % 9 == 0:
                        idx = max(1, idx - 1)
                else:
                    idx = 2 if dy < 0.25 else 1
                    if h2d(x, y, seed + 17) % 11 == 0:
                        idx = min(rmax, idx + 1)

                # Moss cap on top-left shoulder
                if moss_top > 0.0 and dy < -0.05 + 0.25 * math.sin(x * 0.8 + seed) and dx < 0.45:
                    if (h2d(x // 2, y // 2, seed + 41) % 100) < int(moss_top * 100):
                        m_idx = 4 if (dy < -0.38 and dx < 0.0) else (3 if dy < -0.2 else 2)
                        col = cv.c("moss", m_idx)
                        cv.set_px(x, y, col)
                        continue

                col = cv.c(ramp, idx)
            cv.set_px(x, y, col)


def wooden_peg(cv: Canvas, x: int, y: int) -> None:
    """Tiny 3/4 angled wooden tent stake driven into ground."""
    cv.set_px(x, y + 1, cv.c("pavement", 0))
    cv.set_px(x + 1, y + 1, cv.c("pavement", 1))
    cv.set_px(x, y, cv.c("wood", 0))
    cv.set_px(x, y - 1, cv.c("cedar", 4))
    cv.set_px(x + 1, y - 1, cv.c("wood", 1))
    cv.set_px(x, y - 2, cv.c("cedar", 6))


# ---------------------------------------------------------------------------
# 1. bd-v8-out-adventurer-ridge-tent-tan (3x2 = 48x32)
# ---------------------------------------------------------------------------
def draw_adventurer_ridge_tent(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    # Ground contact shadow beneath tent footprint
    cv.fill_poly([(7, 21), (25, 29), (43, 25), (30, 17)], cv.c("pavement", 1))
    cv.fill_poly([(8, 21), (25, 28), (41, 24), (29, 18)], cv.c("pavement", 0))

    # Rear-left guy rope (behind roof)
    cv.line(13, 5, 3, 20, cv.c("straw", 3))
    wooden_peg(cv, 3, 20)

    # Shaded right roof slope (glimpsed on far side of front gable)
    right_roof = [(32, 7), (43, 22), (38, 23), (28, 8)]
    cv.fill_poly(right_roof, cv.c("cream", 2))
    cv.line(32, 7, 43, 22, cv.c("wood", 0))

    # Front gable dark cozy interior
    gable_pts = [(32, 7), (42, 23), (24, 27)]
    cv.fill_poly(gable_pts, cv.c("ink", 0))
    # Interior rolled crimson/ochre bedroll & pack glimpse on tent floor
    cv.fill_ellipse(31, 22, 5, 2.5, cv.c("straw", 2))
    cv.fill_ellipse(30, 21, 3.5, 1.8, cv.c("red", 3))
    cv.set_px(29, 21, cv.c("red", 4))
    # Warm lantern light cast on interior floor
    cv.fill_ellipse(34, 22, 3, 1.5, cv.c("straw", 3))

    # Rolled-back front entrance canvas flaps (left & right of opening)
    left_flap = [(32, 7), (28, 26), (24, 27)]
    right_flap = [(32, 7), (42, 23), (38, 24)]
    cv.fill_poly(left_flap, cv.c("cream", 3))
    cv.fill_poly(right_flap, cv.c("cream", 2))
    # Rolled vertical bundle along flap edges + crimson tie-backs
    cv.line(32, 8, 28, 26, cv.c("cream", 5))
    cv.line(32, 8, 38, 24, cv.c("cream", 4))
    cv.set_px(29, 17, cv.c("red", 3))
    cv.set_px(30, 17, cv.c("red", 4))
    cv.set_px(36, 16, cv.c("red", 3))

    # Broad 3/4 sunlit tan canvas main slope: ridge (13,4)->(32,7) down to eave (6,20)->(24,27)
    roof_pts = [(13, 4), (32, 7), (24, 27), (6, 20)]
    cv.fill_poly(roof_pts, cv.c("cream", 4))
    for y in range(4, 28):
        for x in range(6, 33):
            if cv.get_px(x, y) != cv.c("cream", 4):
                continue
            # Coordinate along ridge u (0..1) and down slope v (0..1)
            u = (x - 10 + (y - 12) * 0.35) / 22.0
            v = (y - (4 + u * 3.0)) / 20.0
            idx = 5 if v < 0.38 else (4 if v < 0.75 else 3)
            if u < 0.35 and v < 0.55:
                idx = min(6, idx + 1)
            # Subtle taut canvas rib creases (3 diagonal ribs)
            rib1 = abs((x - 13) + (y - 4) * 0.38 - 5.5)
            rib2 = abs((x - 13) + (y - 4) * 0.38 - 11.5)
            rib3 = abs((x - 13) + (y - 4) * 0.38 - 17.2)
            if min(rib1, rib2, rib3) < 0.58:
                idx = max(2, idx - 1)
            elif (h2d(x, y, 31) % 13) == 0 and idx < 6:
                idx += 1
            cv.set_px(x, y, cv.c("cream", idx))

    # Stitched canvas reinforcement patch on slope
    cv.fill_rect(15, 11, 5, 4, cv.c("straw", 4))
    cv.hline(15, 19, 11, cv.c("straw", 5))
    cv.hline(15, 19, 14, cv.c("straw", 2))
    cv.set_px(15, 12, cv.c("cha", 3))
    cv.set_px(19, 13, cv.c("cha", 3))

    # Canvas roof contours & wooden ridgepole
    cv.line(13, 4, 6, 20, cv.c("cha", 0))
    cv.line(6, 20, 24, 27, cv.c("cha", 0))
    cv.line(24, 27, 32, 7, cv.c("cha", 0))
    cv.line(32, 7, 42, 23, cv.c("cha", 0))
    cv.line(12, 4, 34, 7, cv.c("wood", 0))
    cv.line(13, 5, 33, 8, cv.c("cedar", 5))

    # Sturdy wooden front ridge pole
    cv.vline(32, 7, 26, cv.c("wood", 0))
    cv.vline(33, 7, 26, cv.c("wood", 4))
    cv.set_px(32, 26, cv.c("pavement", 0))

    # Guy-ropes & wooden pegs around front/sides
    cv.line(15, 23, 10, 28, cv.c("straw", 4))
    wooden_peg(cv, 10, 28)
    cv.line(24, 26, 20, 30, cv.c("straw", 4))
    wooden_peg(cv, 20, 30)
    cv.line(41, 22, 45, 26, cv.c("straw", 3))
    wooden_peg(cv, 45, 26)
    cv.line(34, 7, 44, 19, cv.c("straw", 4))
    wooden_peg(cv, 44, 19)

    # Warm brass lantern hanging from front ridgepole tip (35, 8..16)
    cv.vline(35, 8, 9, cv.c("kuro", 1))
    cv.hline(34, 36, 10, cv.c("yellow", 2))
    cv.set_px(35, 10, cv.c("yellow", 4))
    # Glowing lantern glass & warm golden aura pixels on tent flap behind it
    for gx, gy in ((33, 12), (37, 12), (34, 15), (36, 15)):
        if cv.get_px(gx, gy) != TRANSPARENT:
            cv.set_px(gx, gy, cv.c("orange", 4))
    cv.fill_rect(34, 11, 3, 3, cv.c("orange", 4))
    cv.fill_rect(34, 11, 2, 2, cv.c("yellow", 5))
    cv.set_px(35, 12, cv.c("white", 6))
    cv.hline(34, 36, 14, cv.c("yellow", 2))
    cv.set_px(35, 14, cv.c("yellow", 4))
    cv.vline(33, 11, 13, cv.c("kuro", 1))
    cv.vline(37, 11, 13, cv.c("kuro", 1))

    return cv


# ---------------------------------------------------------------------------
# 2. bd-v8-out-commander-pavilion-tent (4x3 = 64x48)
# ---------------------------------------------------------------------------
def draw_commander_pavilion(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(4, 3, ramps)
    # Ground shadow
    cv.ground_shadow(31, 40, 26, 6)

    # Rear/side taut guy ropes & pegs
    cv.line(9, 21, 3, 37, cv.c("straw", 4))
    wooden_peg(cv, 3, 37)
    cv.line(53, 21, 59, 37, cv.c("straw", 3))
    wooden_peg(cv, 59, 37)

    # Hexagonal lower walls: left panel (11..21), center panel (21..41), right panel (41..51)
    for y in range(23, 42):
        # Left angled wall bottom slopes from (11,37) to (21,41)
        for x in range(11, 52):
            if x < 21:
                y_bot = 37 + int(round((x - 11) * 4.0 / 10.0))
                panel = 0
            elif x <= 41:
                y_bot = 41
                panel = 1
            else:
                y_bot = 41 - int(round((x - 41) * 4.0 / 10.0))
                panel = 2
            if y > y_bot:
                continue
            if x in (11, 51) or y == y_bot:
                cv.set_px(x, y, cv.c("maple", 0))
                continue
            stripe = ((x - 11) // 4) % 2
            shade = 1 if panel == 0 else (0 if panel == 1 else -1)
            if y <= 25:
                shade -= 1  # under-valance shadow
            if stripe == 0:
                col = cv.c("red", max(1, min(5, 3 + shade)))
            else:
                col = cv.c("cream", max(1, min(6, 4 + shade)))
            cv.set_px(x, y, col)

    # Grand parted entrance in center panel (x=24..38, y=24..41)
    cv.fill_rect(25, 25, 13, 16, cv.c("ink", 0))
    # Royal crimson carpet runner & command table glimpse inside
    cv.fill_poly([(28, 34), (34, 34), (36, 41), (26, 41)], cv.c("red", 2))
    cv.hline(29, 33, 33, cv.c("yellow", 3))
    cv.fill_rect(29, 30, 5, 3, cv.c("wood", 3))
    cv.hline(29, 33, 30, cv.c("cream", 5))

    # Swept-back crimson entrance curtains with gold tie-cords
    for dy in range(17):
        y = 25 + dy
        lw = max(2, 6 - dy // 3)
        for dx in range(lw):
            cv.set_px(24 + dx, y, cv.c("red", 4 if dx < lw - 1 else 1))
            cv.set_px(38 - dx, y, cv.c("red", 3 if dx < lw - 1 else 1))
    # Gold curtain tie-backs & tassels
    cv.hline(23, 26, 33, cv.c("yellow", 4))
    cv.set_px(25, 34, cv.c("yellow", 5))
    cv.hline(36, 39, 33, cv.c("yellow", 4))
    cv.set_px(37, 34, cv.c("yellow", 5))

    # Conical hexagonal striped roof canopy: apex (31, 7) to hexagonal eaves
    apex_x, apex_y = 31, 7
    eave_pts = [(8, 20), (19, 23), (43, 23), (54, 20)]
    roof_poly = [(apex_x, apex_y), (8, 20), (19, 23), (43, 23), (54, 20)]
    cv.fill_poly(roof_poly, cv.c("red", 3))
    for y in range(apex_y, 24):
        for x in range(8, 55):
            if cv.get_px(x, y) != cv.c("red", 3):
                continue
            ang = math.atan2(y - apex_y + 0.5, (x - apex_x) * 0.68)
            sector = int(math.floor((ang + math.pi) / (math.pi / 9.0)))
            is_red = (sector % 2 == 0)
            # Directional top-left light across conical canopy
            u = (x - apex_x) / 23.0
            if u < -0.35:
                lit = 2
            elif u < 0.05:
                lit = 1
            elif u < 0.42:
                lit = 0
            else:
                lit = -1
            if is_red:
                col = cv.c("red", max(1, min(5, 3 + lit)))
            else:
                col = cv.c("cream", max(2, min(6, 4 + lit)))
            cv.set_px(x, y, col)

    # Roof silhouette contour
    cv.line(apex_x, apex_y, 8, 20, cv.c("maple", 0))
    cv.line(apex_x, apex_y, 54, 20, cv.c("maple", 0))

    # Scalloped dagged valance with golden border trim along eaves
    for x in range(8, 55):
        if x < 19:
            ey = 20 + int(round((x - 8) * 3.0 / 11.0))
        elif x <= 43:
            ey = 23
        else:
            ey = 23 - int(round((x - 43) * 3.0 / 11.0))
        tab = ((x - 8) // 4) % 2
        in_pos = (x - 8) % 4
        drop = 3 if in_pos in (1, 2) else 2
        is_lit = 1 if x < 28 else (0 if x < 42 else -1)
        c_body = cv.c("red", max(1, 3 + is_lit)) if tab == 0 else cv.c("cream", max(2, 4 + is_lit))
        cv.set_px(x, ey - 1, cv.c("yellow", 4 if x < 36 else 3))
        for dy in range(drop):
            cv.set_px(x, ey + dy, c_body)
        cv.set_px(x, ey + drop, cv.c("yellow", 4 if x < 34 else 2))
        cv.set_px(x, ey + drop + 1, cv.c("maple", 0))

    # Golden finial spire & fluttering crimson-gold pennant at apex (y=1..7)
    cv.vline(apex_x, 1, 7, cv.c("yellow", 2))
    cv.fill_ellipse(apex_x, 5, 2.0, 1.6, cv.c("yellow", 4))
    cv.set_px(apex_x - 1, 5, cv.c("yellow", 5))
    cv.set_px(apex_x, 2, cv.c("yellow", 5))
    # Forked pennant streaming right (x=32..46, y=2..6)
    pennant = [(32, 2), (45, 3), (42, 4), (46, 6), (32, 5)]
    cv.fill_poly(pennant, cv.c("red", 4))
    cv.hline(32, 43, 2, cv.c("yellow", 4))
    cv.hline(32, 41, 5, cv.c("red", 2))
    cv.hline(33, 39, 3, cv.c("yellow", 5))

    # Upright knight spear & royal heater shield leaning at right of entrance (x=40..48, y=17..42)
    cv.vline(45, 20, 42, cv.c("wood", 0))
    cv.vline(44, 20, 42, cv.c("cedar", 4))
    # Steel spearhead
    cv.fill_poly([(44, 15), (43, 20), (46, 20)], cv.c("steel", 5))
    cv.vline(45, 16, 20, cv.c("steel", 2))
    cv.set_px(44, 16, cv.c("white", 6))

    # Heater shield (x=39..46, y=31..41)
    for dy in range(11):
        y = 31 + dy
        hw = 4 if dy < 5 else max(1, 4 - (dy - 4) // 2)
        for dx in range(-hw, hw + 1):
            x = 42 + dx
            if abs(dx) == hw or dy == 0 or (dy >= 9 and abs(dx) >= hw - 1):
                col = cv.c("yellow", 2 if dx > 0 else 4)
            elif dx == 0 or dy == 4:
                col = cv.c("yellow", 5 if dx <= 0 and dy <= 4 else 3)
            else:
                col = cv.c("blue", 4 if dx < 0 else 2)
            cv.set_px(x, y, col)
    cv.set_px(42, 42, cv.c("kuro", 0))

    # Front corner guy ropes & pegs
    cv.line(19, 23, 14, 42, cv.c("straw", 4))
    wooden_peg(cv, 14, 42)
    cv.line(43, 23, 49, 42, cv.c("straw", 3))
    wooden_peg(cv, 49, 42)

    return cv


# ---------------------------------------------------------------------------
# 3. bd-v8-out-campfire-tripod-stewpot (2x2 = 32x32)
# ---------------------------------------------------------------------------
def draw_campfire_tripod_stewpot(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16, 25, 12.5, 5.0)

    # Dark ash & glowing ember bed
    cv.fill_ellipse(16, 24, 9.0, 4.0, cv.c("asphalt", 0))
    cv.fill_ellipse(16, 24, 7.0, 3.0, cv.c("brick", 1))

    # Back half of stone fire-ring
    back_stones = [(8, 22), (12, 20), (16, 20), (20, 20), (24, 22)]
    for i, (sx, sy) in enumerate(back_stones):
        rock_mass(cv, sx, sy, 2.6, 2.0, "stone", seed=30 + i * 7)

    # Rear iron tripod leg (behind pot & fire)
    cv.line(16, 4, 15, 20, cv.c("kuro", 1))
    cv.line(15, 5, 14, 20, cv.c("kuro", 3))

    # Crossed charred oak logs
    cv.line(10, 25, 22, 22, cv.c("darkwood", 1), thick=2)
    cv.line(10, 22, 22, 25, cv.c("wood", 2), thick=2)
    cv.line(11, 22, 20, 24, cv.c("wood", 4))
    # Glowing orange-red coals on logs
    for ex, ey in ((13, 24), (16, 23), (18, 24), (15, 25), (19, 23)):
        cv.set_px(ex, ey, cv.c("orange", 4))
    cv.set_px(16, 24, cv.c("yellow", 5))

    # Blazing campfire tongues licking up beneath cauldron
    cv.flame(13, 24, 6, "red", "orange")
    cv.flame(19, 24, 6, "red", "orange")
    cv.flame(16, 25, 8, "orange", "yellow")
    cv.set_px(15, 20, cv.c("white", 6))
    cv.set_px(17, 21, cv.c("yellow", 5))

    # Front half of stone ring with warm orange inner firelight bounce
    front_stones = [(6, 24), (9, 27), (14, 28), (18, 28), (23, 27), (26, 24)]
    for i, (sx, sy) in enumerate(front_stones):
        rock_mass(cv, sx, sy, 2.7, 2.1, "stone", seed=80 + i * 9)
        # Warm inner firelight glint on top edge of front stones
        cv.set_px(sx, sy - 1, cv.c("orange", 3 if i in (0, 5) else 4))

    # Suspension chain & wire bail handle
    cv.vline(16, 5, 10, cv.c("steel", 3))
    cv.set_px(16, 7, cv.c("kuro", 0))
    cv.stroke_ellipse(16, 11, 5.5, 3.0, cv.c("kuro", 1))

    # Round-bellied cast-iron stew cauldron (cx=16, y=11..19)
    cv.fill_ellipse(16, 16, 6.2, 4.4, cv.c("kuro", 0))
    for y in range(12, 20):
        for x in range(10, 23):
            dx = (x - 16) / 6.0
            dy = (y - 15.5) / 4.2
            d = dx * dx + dy * dy
            if d > 1.0:
                continue
            if d > 0.78:
                col = cv.c("kuro", 0)
            elif dx < -0.35 and dy < 0.3:
                col = cv.c("steel", 4 if dx > -0.6 else 3)
            elif dx < 0.15:
                col = cv.c("kuro", 3 if dy < 0.2 else 2)
            else:
                col = cv.c("kuro", 1)
            cv.set_px(x, y, col)
    # Warm firelight under-glow on belly of cauldron
    cv.hline(14, 18, 19, cv.c("orange", 3))
    cv.set_px(16, 19, cv.c("orange", 4))

    # Cauldron lip & bubbling rich golden-orange stew
    cv.fill_ellipse(16, 12, 5.8, 2.6, cv.c("kuro", 0))
    cv.fill_ellipse(16, 12, 5.0, 2.0, cv.c("steel", 3))
    cv.fill_ellipse(16, 12, 4.2, 1.5, cv.c("orange", 3))
    cv.fill_ellipse(15, 12, 3.0, 1.1, cv.c("orange", 4))
    # Stew bubbles & green herb bits
    cv.set_px(14, 12, cv.c("yellow", 5))
    cv.set_px(17, 12, cv.c("yellow", 4))
    cv.set_px(15, 11, cv.c("yellow", 5))
    cv.set_px(16, 12, cv.c("foliage", 4))
    cv.set_px(13, 12, cv.c("foliage", 3))

    # Wooden stew spoon resting diagonally out of cauldron rim
    cv.line(17, 12, 22, 8, cv.c("wood", 0))
    cv.line(17, 11, 22, 7, cv.c("cedar", 5))
    cv.set_px(22, 7, cv.c("cedar", 6))

    # Left & right iron tripod legs straddling fire & stones
    cv.line(16, 4, 3, 27, cv.c("kuro", 0))
    cv.line(15, 5, 4, 27, cv.c("steel", 3))
    cv.line(16, 4, 29, 27, cv.c("kuro", 0))
    cv.line(17, 5, 28, 27, cv.c("kuro", 2))
    # Top iron tripod apex ring
    cv.fill_rect(15, 3, 3, 3, cv.c("kuro", 1))
    cv.set_px(15, 3, cv.c("steel", 5))
    cv.set_px(16, 4, cv.c("steel", 4))

    # Rising aromatic steam wisps
    for sx, sy, cidx in ((13, 8, 5), (12, 6, 4), (15, 7, 6), (18, 6, 4)):
        cv.set_px(sx, sy, cv.c("white", cidx))

    return cv


# ---------------------------------------------------------------------------
# 4. bd-v8-out-camp-log-seat-bedroll (3x2 = 48x32)
# ---------------------------------------------------------------------------
def draw_camp_log_bedroll(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    # Contact shadows for log, rucksack, canteen, and bedroll
    cv.rect_shadow(5, 11, 30, 6)
    cv.ground_shadow(9, 23, 5.5, 3.0)
    cv.ground_shadow(40, 16, 4.0, 2.2)
    cv.rect_shadow(15, 21, 28, 8)

    # --- Mossy felled oak log bench (x=5..35, y=5..15) ---
    for y in range(5, 16):
        dy = y - 10.0
        if abs(dy) > 5.2:
            continue
        for x in range(5, 34):
            if x == 5 or y in (5, 15):
                col = cv.c("wood", 0)
            else:
                if dy < -2.2:
                    idx = 5 if (h2d(x, y, 11) % 5 != 0) else 6
                elif dy < 0.5:
                    idx = 4 if (x + y) % 6 != 0 else 3
                elif dy < 2.8:
                    idx = 2 if (x % 7 != 0) else 1
                else:
                    idx = 1
                # Bark longitudinal ridges
                if y in (8, 12) and (x % 5 in (1, 2)):
                    idx = max(1, idx - 1)
                col = cv.c("wood", idx)
            cv.set_px(x, y, col)

    # Left rounded bark end + stub branch
    cv.fill_ellipse(6, 10, 2.2, 4.8, cv.c("wood", 0))
    cv.fill_ellipse(6, 10, 1.4, 3.8, cv.c("wood", 3))
    # Right cut circular end-grain with concentric heartwood rings
    cv.fill_ellipse(33, 10, 3.0, 5.0, cv.c("wood", 0))
    cv.fill_ellipse(33, 10, 2.2, 4.0, cv.c("cedar", 5))
    cv.stroke_ellipse(33, 10, 1.4, 2.6, cv.c("wood", 3))
    cv.set_px(33, 10, cv.c("wood", 2))
    cv.set_px(32, 8, cv.c("cream", 5))

    # Velvety green moss patches growing across log bark
    leaf_tuft(cv, 12, 7, 4.2, 2.6, "moss", seed=41, dark_skirt=False)
    leaf_tuft(cv, 25, 8, 3.6, 2.3, "moss", seed=53, dark_skirt=False)

    # --- Metal & teal-cloth strapped canteen (x=37..43, y=10..17) ---
    cv.fill_ellipse(40, 14, 3.2, 3.2, cv.c("steel", 0))
    cv.fill_ellipse(40, 14, 2.4, 2.4, cv.c("steel", 4))
    cv.hline(38, 42, 14, cv.c("teal", 3))
    cv.set_px(39, 13, cv.c("steel", 6))
    cv.set_px(40, 10, cv.c("cedar", 4))
    cv.set_px(40, 11, cv.c("kuro", 1))

    # --- Leather adventurer rucksack (x=4..13, y=13..24) ---
    cv.fill_ellipse(8.5, 19, 4.8, 5.2, cv.c("cha", 0))
    cv.fill_ellipse(8.5, 19, 3.9, 4.2, cv.c("cha", 3))
    # Top flap in lighter sunlit leather
    cv.fill_ellipse(8.5, 16.5, 3.8, 2.6, cv.c("cha", 5))
    cv.hline(6, 11, 18, cv.c("cha", 1))
    # Rolled red blanket tied atop pack
    cv.fill_rect(6, 13, 6, 2, cv.c("red", 3))
    cv.hline(6, 11, 13, cv.c("red", 4))
    # Twin vertical leather straps & brass buckles
    for sx in (7, 10):
        cv.vline(sx, 14, 22, cv.c("straw", 3))
        cv.set_px(sx, 19, cv.c("yellow", 5))

    # --- Unrolled green wool bedroll with cream sheepskin pillow (x=15..43, y=18..28) ---
    cv.box34(15, 18, 27, 7, 3, "green", seed=61, grain="dark", bevel=True)
    # Quilted sleeping bag seams across top plane
    for qx in (23, 28, 33, 38):
        cv.vline(qx, 19, 24, cv.c("green", 2))
        cv.vline(qx + 1, 19, 23, cv.c("green", 5))
    # Folded cream wool / sheepskin pillow & turn-down collar at head end (x=16..22)
    cv.fill_rect(21, 19, 2, 6, cv.c("cream", 4))
    cv.fill_rect(16, 18, 5, 7, cv.c("cream", 0))
    cv.fill_rect(17, 19, 4, 5, cv.c("cream", 5))
    cv.fill_rect(17, 19, 3, 3, cv.c("cream", 6))
    # Rolled foot-end cylinder with leather strap at right (x=39..43)
    cv.fill_ellipse(41, 22.5, 2.4, 4.6, cv.c("green", 0))
    cv.fill_ellipse(41, 22.5, 1.6, 3.6, cv.c("midori", 4))
    cv.set_px(41, 22, cv.c("green", 1))
    cv.vline(39, 18, 27, cv.c("cha", 3))
    cv.set_px(39, 21, cv.c("yellow", 4))

    return cv


# ---------------------------------------------------------------------------
# 5. bd-v8-out-field-map-folding-table (2x2 = 32x32)
# ---------------------------------------------------------------------------
def draw_field_map_folding_table(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(4, 22, 24, 6)

    # Crossed X-legs at left & right + stretcher bar underneath tabletop
    cv.hline(7, 24, 21, cv.c("darkwood", 2))
    # Left X-trestle
    cv.line(5, 16, 11, 27, cv.c("wood", 0))
    cv.line(6, 16, 12, 27, cv.c("wood", 3))
    cv.line(11, 16, 5, 27, cv.c("wood", 0))
    cv.line(10, 16, 4, 27, cv.c("cedar", 4))
    cv.set_px(8, 21, cv.c("steel", 5))
    # Right X-trestle
    cv.line(20, 16, 26, 27, cv.c("wood", 0))
    cv.line(21, 16, 27, 27, cv.c("wood", 2))
    cv.line(26, 16, 20, 27, cv.c("wood", 0))
    cv.line(25, 16, 19, 27, cv.c("wood", 4))
    cv.set_px(23, 21, cv.c("steel", 4))

    # 3/4 slatted cedar folding tabletop (x=3..28, y=7..18)
    cv.box34(3, 7, 26, 9, 3, "cedar", seed=29, grain="wood", bevel=True)
    # Subtle plank slat lines on tabletop
    cv.hline(4, 27, 10, cv.c("cedar", 3))
    cv.hline(4, 27, 13, cv.c("cedar", 3))
    # Brass corner brackets on camp table
    for bx, by in ((4, 8), (27, 8), (4, 15), (27, 15)):
        cv.set_px(bx, by, cv.c("yellow", 4))

    # Unrolled cream parchment terrain map (x=7..20, y=8..15)
    cv.fill_rect(7, 8, 14, 7, cv.c("cream", 2))
    cv.fill_rect(8, 8, 12, 6, cv.c("cream", 5))
    cv.hline(8, 19, 8, cv.c("cream", 6))
    # Curled scroll edges on left & right of map
    cv.vline(7, 8, 14, cv.c("cream", 6))
    cv.vline(20, 8, 14, cv.c("cream", 3))
    # Purely graphical terrain features: blue winding river, green forest dots, red route marks
    cv.line(9, 13, 13, 10, cv.c("blue", 4))
    cv.line(13, 10, 17, 12, cv.c("blue", 3))
    for fx, fy in ((10, 9), (11, 10), (15, 9), (16, 10)):
        cv.set_px(fx, fy, cv.c("foliage", 3))
    cv.set_px(14, 12, cv.c("red", 3))
    cv.set_px(18, 11, cv.c("red", 4))

    # Upright steel dagger pinning top-right corner of parchment map (x=19, y=2..10)
    cv.vline(19, 6, 10, cv.c("steel", 5))
    cv.vline(20, 7, 10, cv.c("steel", 1))
    cv.set_px(19, 7, cv.c("white", 6))
    cv.hline(17, 21, 5, cv.c("yellow", 4))
    cv.set_px(18, 5, cv.c("yellow", 5))
    cv.vline(19, 2, 4, cv.c("cha", 3))
    cv.set_px(19, 2, cv.c("yellow", 5))

    # Round brass compass at front-left of tabletop (x=5..8, y=12..15)
    cv.fill_rect(5, 12, 4, 3, cv.c("yellow", 2))
    cv.set_px(6, 12, cv.c("yellow", 5))
    cv.set_px(6, 13, cv.c("glass", 6))
    cv.set_px(7, 13, cv.c("red", 4))

    # Brass & leather spyglass lying diagonally on right side of table (21,14) -> (26,9)
    cv.line(21, 14, 26, 9, cv.c("cha", 1), thick=2)
    cv.line(21, 14, 23, 12, cv.c("yellow", 4))
    cv.line(23, 12, 25, 10, cv.c("cha", 4))
    cv.set_px(26, 9, cv.c("yellow", 5))
    cv.set_px(26, 10, cv.c("glass", 5))
    cv.set_px(21, 14, cv.c("glass", 6))

    return cv


# ---------------------------------------------------------------------------
# 6. bd-v8-out-hunter-pelt-drying-frame (2x2 = 32x32)
# ---------------------------------------------------------------------------
def draw_hunter_pelt_drying_frame(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(3, 24, 25, 5)

    # Rear diagonal 3/4 support struts braced into ground behind frame
    cv.line(6, 7, 10, 25, cv.c("wood", 1))
    cv.line(7, 7, 11, 25, cv.c("cedar", 3))
    cv.line(21, 7, 25, 25, cv.c("wood", 1))
    cv.set_px(10, 25, cv.c("pavement", 0))
    cv.set_px(25, 25, cv.c("pavement", 0))

    # Rawhide tension cords lacing hide to the 4 birch poles (drawn before poles & hide)
    laces = [
        (9, 9, 5, 6), (13, 9, 13, 6), (18, 9, 21, 6),
        (8, 12, 5, 11), (8, 16, 5, 17), (9, 20, 5, 22),
        (19, 12, 21, 11), (19, 16, 21, 17), (18, 20, 21, 22),
        (10, 21, 9, 24), (14, 20, 14, 24), (17, 21, 18, 24),
    ]
    for x0, y0, x1, y1 in laces:
        cv.line(x0, y0, x1, y1, cv.c("straw", 4))

    # Stretched brown animal fur hide inside frame (x=7..19, y=8..21)
    hide_pts = [
        (12, 8), (15, 8), (19, 9), (17, 13), (17, 16), (19, 21),
        (15, 19), (12, 19), (8, 21), (10, 16), (10, 13), (8, 9),
    ]
    temp_marker = cv.c("pink", 0)
    cv.fill_poly(hide_pts, temp_marker)
    hide_mask: set[tuple[int, int]] = set()
    for y in range(8, 22):
        for x in range(7, 20):
            if cv.get_px(x, y) == temp_marker:
                hide_mask.add((x, y))

    for x, y in hide_mask:
        edge = any((x + dx, y + dy) not in hide_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            col = cv.c("wood", 0) if (x > 15 or y > 18) else cv.c("cream", 4)
        else:
            dist_c = abs(x - 13.5)
            fur_n = h2d(x, y, 67) % 5
            if dist_c < 1.1:
                col = cv.c("wood", 1 if fur_n < 2 else 2)
            elif x < 13.5:
                col = cv.c("cha", 5 if fur_n < 3 else 4)
            else:
                col = cv.c("cha", 3 if fur_n < 3 else 2)
        cv.set_px(x, y, col)

    # Lashed pale birch pole frame: uprights x=4..5 & x=21..22, crossbars y=5..6 & y=23..24
    for px in (4, 21):
        for y in range(3, 28):
            cv.set_px(px, y, cv.c("kinari", 4 if y % 4 != 1 else 1))
            cv.set_px(px + 1, y, cv.c("kinari", 1 if y % 5 == 2 else 2))
            cv.set_px(px - 1 if px == 4 else px + 2, y, cv.c("wood", 0) if y in (3, 27) else cv.get_px(px - 1 if px == 4 else px + 2, y))
        cv.hline(px, px + 1, 3, cv.c("wood", 0))
        cv.hline(px, px + 1, 27, cv.c("wood", 0))

    for py in (5, 23):
        for x in range(2, 25):
            cv.set_px(x, py, cv.c("kinari", 5 if x % 5 != 2 else 2))
            cv.set_px(x, py + 1, cv.c("kinari", 2))
        cv.set_px(2, py, cv.c("wood", 0))
        cv.set_px(24, py + 1, cv.c("wood", 0))

    # Criss-cross cordage lashings at all 4 birch intersections
    for lx, ly in ((4, 5), (21, 5), (4, 23), (21, 23)):
        cv.fill_rect(lx, ly, 2, 2, cv.c("straw", 3))
        cv.set_px(lx, ly, cv.c("straw", 5))
        cv.set_px(lx + 1, ly + 1, cv.c("wood", 1))

    # --- Hunter recurve bow & arrow quiver leaning at right side (x=23..30, y=8..28) ---
    # Leather quiver (x=24..27, y=16..27)
    for dy in range(12):
        y = 16 + dy
        ox = dy // 5
        cv.set_px(23 + ox, y, cv.c("brick", 0))
        cv.set_px(24 + ox, y, cv.c("brick", 4 if dy > 1 else 5))
        cv.set_px(25 + ox, y, cv.c("brick", 2))
        cv.set_px(26 + ox, y, cv.c("brick", 0))
    cv.hline(23, 26, 16, cv.c("yellow", 4))
    # Arrows with crimson & white fletching poking out of quiver
    for ax, ay in ((23, 12), (25, 11), (27, 13)):
        cv.line(ax, ay, 24 + (ax - 23) // 2, 15, cv.c("cedar", 5))
        cv.set_px(ax, ay, cv.c("white", 6))
        cv.set_px(ax + 1, ay + 1, cv.c("red", 4))

    # Taut bowstring (vertical-diagonal) + recurve wooden bow limbs
    cv.line(25, 9, 28, 27, cv.c("white", 4))
    bow_pts = [(25, 8), (28, 10), (29, 14), (27, 18), (30, 22), (29, 26), (27, 28)]
    for i in range(len(bow_pts) - 1):
        x0, y0 = bow_pts[i]
        x1, y1 = bow_pts[i + 1]
        cv.line(x0, y0, x1, y1, cv.c("floorwood", 4))
        cv.set_px(x0 + 1 if x0 < 30 else x0, y0, cv.c("wood", 0))
    cv.set_px(27, 18, cv.c("cream", 5))  # leather bow grip

    return cv


# ---------------------------------------------------------------------------
# 7. bd-v8-out-sacred-worldtree-sapling (3x4 = 48x64)
# ---------------------------------------------------------------------------
def draw_sacred_worldtree_sapling(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 4, ramps)
    # Grounded mossy root sanctuary base
    cv.ground_shadow(24, 58, 16.5, 4.5)
    leaf_tuft(cv, 16, 56, 7.0, 3.2, "moss", seed=12, dark_skirt=True)
    leaf_tuft(cv, 31, 56, 7.0, 3.2, "moss", seed=24, dark_skirt=True)
    leaf_tuft(cv, 24, 57, 8.5, 3.4, "foliage", seed=36, dark_skirt=True)
    rock_mass(cv, 12, 57, 3.2, 2.2, "stone", seed=77, moss_top=0.6)
    rock_mass(cv, 36, 57, 3.0, 2.0, "stone", seed=89, moss_top=0.5)

    # Back-layer deep forest foliage clusters (creates rich keyaki depth!)
    leaf_tuft(cv, 14, 28, 8.5, 7.5, "foliage", seed=101, gold_mix=0.05)
    leaf_tuft(cv, 34, 29, 8.5, 7.5, "foliage", seed=107, gold_mix=0.05)
    leaf_tuft(cv, 24, 20, 11.0, 9.5, "foliage", seed=113, gold_mix=0.10)

    # Twisting pale silver-cream World Tree trunk & flared roots (y=26..59)
    for y in range(28, 57):
        sway = math.sin((y - 28) * 0.19) * 1.8
        cx = 24.0 + sway
        hw = 2.6 if y < 44 else 2.6 + (y - 44) * 0.42
        for x in range(int(cx - hw - 1), int(cx + hw + 2)):
            dx = (x - cx) / max(1.0, hw)
            if abs(dx) > 1.0:
                continue
            if abs(dx) > 0.76:
                col = cv.c("kinari", 0)
            elif dx < -0.25:
                col = cv.c("cream", 6 if y > 35 else 5)
            elif dx < 0.25:
                col = cv.c("kinari", 4 if (x + y) % 5 != 0 else 3)
            else:
                col = cv.c("kinari", 2 if dx < 0.55 else 1)
            cv.set_px(x, y, col)

    # Gnarled pale surface roots gripping mossy earth
    roots = [
        [(22, 51), (17, 55), (12, 58)],
        [(24, 53), (21, 57), (19, 60)],
        [(26, 52), (30, 56), (35, 58)],
        [(25, 54), (27, 58), (28, 60)],
    ]
    for rpts in roots:
        for i in range(len(rpts) - 1):
            x0, y0 = rpts[i]
            x1, y1 = rpts[i + 1]
            cv.line(x0, y0, x1, y1, cv.c("kinari", 0), thick=2)
            cv.line(x0, y0, x1, y1, cv.c("cream", 5))

    # Pale boughs visible in dark canopy hollows
    cv.line(23, 33, 14, 25, cv.c("kinari", 0), thick=2)
    cv.line(23, 32, 15, 25, cv.c("cream", 5))
    cv.line(25, 33, 34, 26, cv.c("kinari", 0), thick=2)
    cv.line(25, 32, 33, 26, cv.c("kinari", 4))
    cv.line(24, 30, 24, 21, cv.c("cream", 5))

    # Multi-cluster keyaki-style emerald & golden foliage tufts (layered back-to-front, bottom-to-top)
    leaf_tuft(cv, 11, 32, 7.5, 6.2, "foliage", seed=131, gold_mix=0.18)
    leaf_tuft(cv, 37, 33, 7.5, 6.0, "foliage", seed=139, gold_mix=0.15)
    leaf_tuft(cv, 23, 34, 7.8, 5.8, "foliage", seed=149, gold_mix=0.22)

    leaf_tuft(cv, 11, 21, 8.2, 7.0, "foliage", seed=157, gold_mix=0.38)
    leaf_tuft(cv, 36, 21, 8.2, 7.0, "foliage", seed=163, gold_mix=0.30)
    leaf_tuft(cv, 24, 24, 8.6, 7.0, "foliage", seed=173, gold_mix=0.35)

    leaf_tuft(cv, 17, 13, 7.8, 6.4, "foliage", seed=181, gold_mix=0.58)
    leaf_tuft(cv, 31, 14, 7.4, 6.0, "foliage", seed=191, gold_mix=0.50)
    leaf_tuft(cv, 24, 9, 8.2, 6.2, "foliage", seed=199, gold_mix=0.68)

    # Tiny golden blossom/leaf glints on sunlit upper tufts
    for gx, gy in ((19, 6), (23, 5), (13, 10), (8, 17), (28, 9)):
        cv.set_px(gx, gy, cv.c("yellow", 5))

    # Glowing cyan spirit motes / fireflies around canopy & roots
    motes = [
        (5, 14, True), (42, 16, True), (8, 39, True), (40, 41, True),
        (18, 45, False), (31, 47, True), (15, 29, False), (34, 5, False),
    ]
    for mx, my, halo in motes:
        if halo:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                cv.set_px(mx + dx, my + dy, cv.c("teal", 4))
            cv.set_px(mx, my, cv.c("white", 6))
        else:
            cv.set_px(mx, my, cv.c("glass", 6))
            cv.set_px(mx + 1, my, cv.c("teal", 5))

    return cv


# ---------------------------------------------------------------------------
# 8. bd-v8-out-fairy-glowing-mushroom-cluster (2x2 = 32x32)
# ---------------------------------------------------------------------------
def draw_fairy_mushroom_cluster(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16, 26, 12.5, 4.2)

    # Mossy woodland bed & splayed fern fronds
    leaf_tuft(cv, 16, 26, 10.5, 3.2, "moss", seed=21, dark_skirt=True)
    ferns = [
        (11, 25, 3, 19), (10, 26, 2, 23),
        (21, 25, 29, 19), (22, 26, 30, 23),
        (14, 24, 7, 15), (19, 24, 26, 14),
    ]
    for x0, y0, x1, y1 in ferns:
        cv.line(x0, y0, x1, y1, cv.c("foliage", 2))
        steps = 4
        for s in range(1, steps + 1):
            fx = x0 + (x1 - x0) * s // steps
            fy = y0 + (y1 - y0) * s // steps
            cv.set_px(fx, fy - 1, cv.c("foliage", 5 if s >= 3 else 4))
            cv.set_px(fx, fy + 1, cv.c("foliage", 1))

    def draw_toadstool(
        sx0: int, sy0: int, sx1: int, sy1: int, sw: int,
        cx: float, cy: float, rx: float, ry: float,
        cap_ramp: str, gill_ramp: str, spots: list[tuple[int, int]],
    ) -> None:
        # Curved pale stalk
        steps = max(4, abs(sy1 - sy0))
        for i in range(steps + 1):
            t = i / steps
            px = int(round(sx0 + (sx1 - sx0) * t + math.sin(t * math.pi) * 0.8))
            py = int(round(sy0 + (sy1 - sy0) * t))
            for dx in range(-sw, sw + 1):
                if abs(dx) == sw:
                    sc = cv.c("kinari", 0)
                elif dx < 0:
                    sc = cv.c("cream", 5)
                else:
                    sc = cv.c("kinari", 3 if dx == 0 else 2)
                cv.set_px(px + dx, py, sc)
        # Glowing gill underside rim beneath cap
        cv.fill_ellipse(cx, cy + ry * 0.55, rx * 0.86, ry * 0.52, cv.c(gill_ramp, 1))
        cv.fill_ellipse(cx, cy + ry * 0.50, rx * 0.76, ry * 0.38, cv.c(gill_ramp, 5))
        # Domed 3/4 toadstool cap
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(cv.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(cv.h - 1, int(math.ceil(cy + ry * 0.55 + 1)))
        rmax = len(cv.R[cap_ramp]) - 1
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dy > 0.45 + 0.15 * (1.0 - dx * dx):
                    continue
                d = dx * dx + (dy * 1.05) ** 2
                if d > 1.0:
                    continue
                if d > 0.80 or dy > 0.34 + 0.12 * (1.0 - dx * dx):
                    col = cv.c(cap_ramp, 0 if dy > -0.1 else 1)
                else:
                    lit = -0.55 * dx - 0.75 * dy
                    if lit > 0.42:
                        idx = min(rmax, 5)
                    elif lit > 0.10:
                        idx = min(rmax, 4)
                    elif lit > -0.22:
                        idx = 3
                    else:
                        idx = 2
                    col = cv.c(cap_ramp, idx)
                cv.set_px(x, y, col)
        for spx, spy in spots:
            cv.set_px(spx, spy, cv.c("white", 6))
            cv.set_px(spx + 1, spy, cv.c("cream", 5))

    # 1. Back-right azure mushroom
    draw_toadstool(18, 9, 17, 22, 1, 18.0, 8.0, 4.8, 3.6, "blue", "glass", [(16, 6), (19, 7)])
    # 2. Hero tall teal-cyan mushroom (center-left)
    draw_toadstool(11, 12, 12, 26, 2, 11.0, 9.5, 7.6, 5.2, "teal", "glass", [(8, 7), (12, 6), (6, 10), (14, 9)])
    # 3. Medium crimson-pink toadstool (right)
    draw_toadstool(21, 16, 20, 26, 1, 21.5, 14.5, 5.8, 4.2, "pink", "yellow", [(19, 13), (23, 13), (21, 15)])
    # 4. Small foreground teal mushroom (front-left)
    draw_toadstool(7, 21, 8, 27, 1, 6.8, 20.0, 3.8, 2.8, "teal", "glass", [(5, 19), (8, 20)])
    # 5. Tiny pink sprout bud (front-center)
    cv.vline(15, 24, 27, cv.c("cream", 4))
    cv.fill_ellipse(15, 23, 2.2, 1.8, cv.c("red", 3))
    cv.set_px(14, 22, cv.c("pink", 5))

    # Glowing cyan & golden spore motes floating in air
    for mx, my, ramp, idx in (
        (4, 13, "glass", 6), (5, 13, "teal", 4),
        (15, 3, "white", 6), (15, 4, "teal", 5),
        (26, 8, "glass", 6), (27, 8, "teal", 4),
        (28, 17, "yellow", 5), (10, 16, "teal", 5),
    ):
        cv.set_px(mx, my, cv.c(ramp, idx))

    return cv


# ---------------------------------------------------------------------------
# 9. bd-v8-out-druid-standing-stone-ring (3x3 = 48x48)
# ---------------------------------------------------------------------------
def draw_druid_standing_stone_ring(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 3, ramps)
    # Contact shadows for center slab & three monoliths
    cv.ground_shadow(24, 34, 15.0, 7.5)
    cv.ground_shadow(24, 23, 7.5, 3.2)
    cv.ground_shadow(9, 36, 6.5, 3.0)
    cv.ground_shadow(39, 37, 6.5, 3.0)

    # Mossy turf ring around stone slab
    leaf_tuft(cv, 16, 39, 6.0, 2.8, "moss", seed=61, dark_skirt=True)
    leaf_tuft(cv, 32, 39, 6.0, 2.8, "moss", seed=67, dark_skirt=True)

    # Flat octagonal carved spiral earth-rune ground slab (cx=24, cy=33, rx=13, ry=6.5)
    cv.fill_ellipse(24, 34, 13.0, 6.5, cv.c("flagstone", 0))
    cv.fill_ellipse(24, 33, 12.6, 6.0, cv.c("flagstone", 2))
    cv.fill_ellipse(24, 32.5, 11.4, 5.2, cv.c("stone", 4))
    cv.fill_ellipse(23, 32.0, 9.2, 4.0, cv.c("stone", 5))
    # Chiseled geometric spiral groove inlaid with glowing teal-emerald earth energy (NO letters!)
    for step in range(46):
        t = step / 45.0
        ang = t * 3.6 * math.pi
        sr = 1.2 + t * 7.8
        sx = int(round(24.0 + sr * math.cos(ang)))
        sy = int(round(32.5 + sr * 0.44 * math.sin(ang)))
        cv.set_px(sx, sy + 1, cv.c("stone", 1))
        cv.set_px(sx, sy, cv.c("teal", 5 if t < 0.45 else 4))
    cv.set_px(24, 32, cv.c("glass", 6))

    def draw_menhir(
        x0: int, y_top: int, w: int, h: int, ramp: str, *, lean: float = 0.0, seed: int = 11
    ) -> None:
        rmax = len(cv.R[ramp]) - 1
        top_h = max(4, h // 5)
        for dy in range(h):
            y = y_top + dy
            shift = int(round(lean * (1.0 - dy / max(1, h))))
            taper = 1 if dy < 3 else (0 if dy < h - 3 else 0)
            lx = x0 + shift + taper
            rx = x0 + w - 1 + shift - taper
            for x in range(lx, rx + 1):
                u = (x - lx) / max(1.0, float(rx - lx))
                if x in (lx, rx) or dy in (0, h - 1):
                    col = cv.c(ramp, 0 if (x == rx or dy == h - 1) else 1)
                elif dy < top_h:
                    # Slanted 3/4 lit top facet
                    col = cv.c(ramp, min(rmax, 6 if u < 0.55 else 5))
                elif dy == top_h:
                    col = cv.c(ramp, min(rmax, 6 if u < 0.65 else 4))
                else:
                    # Front-left sunlit facet vs front-right shaded facet
                    if u < 0.52:
                        idx = 4 if dy < (h * 2) // 3 else 3
                    else:
                        idx = 2 if dy < (h * 2) // 3 else 1
                    # Weathered fracture cracks
                    if (dy in (top_h + 5, top_h + 12) and 0.25 < u < 0.7) or h2d(x, y, seed) % 17 == 0:
                        idx = max(1, idx - 1)
                    col = cv.c(ramp, idx)
                cv.set_px(x, y, col)

    # 1. Rear-center tall standing stone (x=19..29, y=4..25)
    draw_menhir(19, 4, 11, 22, "stone", lean=0.0, seed=101)
    # Carved vertical line & spiral dot on center monolith
    cv.vline(24, 11, 20, cv.c("stone", 1))
    cv.vline(23, 12, 19, cv.c("teal", 4))
    cv.set_px(23, 14, cv.c("glass", 5))
    leaf_tuft(cv, 22, 6, 4.5, 2.8, "moss", seed=201, dark_skirt=False)
    cv.vline(21, 8, 14, cv.c("moss", 3))
    cv.set_px(21, 15, cv.c("moss", 4))

    # 2. Left standing stone (x=5..14, y=14..37)
    draw_menhir(5, 14, 10, 24, "flagstone", lean=1.2, seed=103)
    leaf_tuft(cv, 9, 16, 4.0, 2.5, "moss", seed=203, dark_skirt=False)
    leaf_tuft(cv, 8, 36, 4.5, 2.4, "foliage", seed=205, dark_skirt=True)
    cv.set_px(7, 35, cv.c("yellow", 5))

    # 3. Right standing stone (x=34..43, y=15..38)
    draw_menhir(34, 15, 10, 24, "stone", lean=-1.2, seed=107)
    leaf_tuft(cv, 38, 17, 3.8, 2.4, "moss", seed=207, dark_skirt=False)
    leaf_tuft(cv, 39, 37, 4.5, 2.4, "foliage", seed=209, dark_skirt=True)
    cv.set_px(40, 36, cv.c("pink", 4))
    cv.set_px(41, 36, cv.c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 10. bd-v8-out-forest-honey-beehive-pair (2x2 = 32x32)
# ---------------------------------------------------------------------------
def draw_forest_honey_beehive_pair(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(15, 25, 13.0, 4.5)

    # Blooming clover & lush pasture turf around stand
    leaf_tuft(cv, 8, 25, 6.5, 2.8, "foliage", seed=17, dark_skirt=True)
    leaf_tuft(cv, 19, 26, 7.5, 2.8, "moss", seed=29, dark_skirt=True)
    for cx, cy, col in (
        (4, 25, cv.c("white", 6)), (6, 26, cv.c("pink", 4)),
        (13, 27, cv.c("white", 6)), (16, 26, cv.c("yellow", 5)),
        (19, 28, cv.c("pink", 5)),
    ):
        cv.set_px(cx, cy, col)
        cv.set_px(cx, cy + 1, cv.c("foliage", 2))

    # Sturdy wooden beehive stand (x=3..27, y=18..25)
    for lx in (5, 23):
        cv.fill_rect(lx, 21, 3, 4, cv.c("wood", 0))
        cv.vline(lx + 1, 21, 24, cv.c("wood", 3))
    cv.box34(3, 17, 24, 4, 2, "cedar", seed=43, grain="wood", bevel=True)

    def draw_skep(cx: float, y_base: int, rx: float, h: int, hole_dx: int) -> None:
        # Plump parabolic coiled straw skep dome with horizontal woven coil rings
        for dy_up in range(h + 1):
            py = y_base - dy_up
            t = dy_up / max(1.0, float(h))
            crx = max(1.6, rx * math.sqrt(max(0.08, 1.0 - (t ** 1.75))))
            coil_seam = (dy_up % 2 == 0)
            for x in range(int(math.floor(cx - crx - 1)), int(math.ceil(cx + crx + 1)) + 1):
                dx = (x - cx) / crx
                if abs(dx) > 1.0:
                    continue
                if abs(dx) > 0.80 or dy_up == 0 or dy_up == h:
                    col = cv.c("straw", 0)
                elif coil_seam:
                    col = cv.c("straw", 2 if dx < 0.15 else 1)
                else:
                    if dx < -0.25:
                        col = cv.c("straw", 5) if t > 0.3 else cv.c("yellow", 4)
                    elif dx < 0.28:
                        col = cv.c("straw", 4)
                    else:
                        col = cv.c("straw", 2)
                cv.set_px(x, py, col)
        # Woven top straw handle knob
        icx = int(round(cx))
        cv.fill_rect(icx - 1, y_base - h - 2, 3, 2, cv.c("straw", 0))
        cv.set_px(icx, y_base - h - 2, cv.c("straw", 5))
        # Dark arched bee entrance hole + tiny landing ledge
        hx = icx + hole_dx
        cv.fill_rect(hx - 1, y_base - 3, 3, 2, cv.c("darkwood", 0))
        cv.hline(hx - 1, hx + 1, y_base - 1, cv.c("cedar", 5))

    # Left taller skep & right plump skep
    draw_skep(9.5, 18, 5.6, 11, 0)
    draw_skep(20.5, 18, 5.2, 9, 0)

    # Sealed ceramic honey pot in front-right foreground (x=21..29, y=19..29)
    cv.ground_shadow(25, 28, 4.5, 2.0)
    cv.fill_ellipse(25, 25, 4.0, 3.6, cv.c("cha", 0))
    cv.fill_ellipse(25, 25, 3.2, 2.8, cv.c("cha", 4))
    cv.fill_ellipse(24, 24, 1.8, 1.6, cv.c("cha", 6))
    # Golden honey drip under cloth seal
    cv.hline(23, 27, 22, cv.c("yellow", 4))
    cv.set_px(24, 23, cv.c("yellow", 5))
    cv.set_px(26, 23, cv.c("orange", 4))
    # Parchment cloth cover & crimson twine around neck
    cv.fill_ellipse(25, 20.5, 3.4, 1.8, cv.c("kinari", 0))
    cv.fill_ellipse(25, 20.2, 2.6, 1.2, cv.c("cream", 5))
    cv.hline(23, 27, 21, cv.c("red", 3))

    # Tiny hovering honeybees (2px striped bee + 1px wing glint)
    for bx, by in ((3, 8), (15, 5), (27, 10)):
        cv.set_px(bx, by, cv.c("yellow", 5))
        cv.set_px(bx + 1, by, cv.c("darkwood", 0))
        cv.set_px(bx, by - 1, cv.c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 11. bd-v8-out-watermill-wooden-wheel (2x3 = 32x48)
# ---------------------------------------------------------------------------
def draw_watermill_wooden_wheel(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 3, ramps)
    # Stone tailrace basin at bottom (x=2..29, y=37..46)
    cv.rect_shadow(3, 40, 26, 6)
    cv.box34(3, 37, 26, 4, 5, "stone", seed=71, grain="stone", bevel=True)
    # Foaming cyan-blue millstream inside tailrace trough
    cv.fill_rect(5, 38, 22, 3, cv.c("blue", 3))
    cv.hline(6, 25, 38, cv.c("glass", 4))
    cv.hline(14, 25, 39, cv.c("glass", 6))

    # Mossy stone support pier on left supporting elevated sluice flume (x=2..9, y=8..38)
    cv.box34(2, 8, 8, 4, 29, "flagstone", seed=73, grain="stone", bevel=True)
    leaf_tuft(cv, 5, 10, 3.6, 2.2, "moss", seed=79, dark_skirt=False)
    leaf_tuft(cv, 5, 36, 3.8, 2.0, "moss", seed=83, dark_skirt=True)

    # --- 3/4 Dark-Oak Spoked Waterwheel: back drum (cx=14, cy=25) + front rim (cx=18, cy=26) ---
    bcx, bcy = 14, 25
    fcx, fcy = 18, 26
    rx, ry = 9.0, 11.5

    # Back rim & rear spokes
    for i in range(8):
        ang = i * math.pi / 4.0
        cv.line(bcx, bcy, int(round(bcx + rx * math.cos(ang))), int(round(bcy + ry * math.sin(ang))), cv.c("darkwood", 2))
    cv.stroke_ellipse(bcx, bcy, rx, ry, cv.c("darkwood", 0))
    cv.stroke_ellipse(bcx, bcy, rx - 1.0, ry - 1.0, cv.c("wood", 2))

    # 12 wooden bucket paddles connecting back rim & front rim around wheel drum
    for i in range(12):
        ang = i * 2.0 * math.pi / 12.0 - 0.2
        bx = int(round(bcx + rx * math.cos(ang)))
        by = int(round(bcy + ry * math.sin(ang)))
        fx = int(round(fcx + rx * math.cos(ang)))
        fy = int(round(fcy + ry * math.sin(ang)))
        is_top_left = math.sin(ang) < 0.0 and math.cos(ang) < 0.5
        pcol = cv.c("cedar", 4) if is_top_left else cv.c("wood", 3 if math.sin(ang) < 0.3 else 1)
        cv.line(bx, by, fx, fy, cv.c("darkwood", 0), thick=2)
        cv.line(bx, by, fx, fy, pcol)

    # Front spoked dark-oak wheel rim
    for i in range(8):
        ang = i * math.pi / 4.0 + 0.15
        sx = int(round(fcx + (rx - 1.0) * math.cos(ang)))
        sy = int(round(fcy + (ry - 1.0) * math.sin(ang)))
        cv.line(fcx, fcy, sx, sy, cv.c("darkwood", 0))
        cv.line(fcx, fcy - 1, sx, sy - 1, cv.c("wood", 4 if sy < fcy else 2))

    for step in range(96):
        ang = 2.0 * math.pi * step / 96.0
        for dr, col_hi, col_lo in (
            (0.0, cv.c("darkwood", 0), cv.c("darkwood", 0)),
            (-0.9, cv.c("wood", 5), cv.c("wood", 2)),
            (-1.8, cv.c("darkwood", 1), cv.c("darkwood", 0)),
        ):
            px = int(round(fcx + (rx + dr) * math.cos(ang)))
            py = int(round(fcy + (ry + dr) * math.sin(ang)))
            cv.set_px(px, py, col_hi if (math.cos(ang) + math.sin(ang) < 0.2) else col_lo)

    # Iron center axle hub & front timber A-frame bearing post (x=16..21, y=25..41)
    cv.line(18, 26, 15, 41, cv.c("wood", 0))
    cv.line(19, 26, 16, 41, cv.c("wood", 4))
    cv.line(18, 26, 22, 41, cv.c("wood", 0))
    cv.line(19, 27, 21, 41, cv.c("wood", 2))
    cv.fill_ellipse(fcx, fcy, 2.5, 2.5, cv.c("steel", 0))
    cv.fill_ellipse(fcx, fcy, 1.6, 1.6, cv.c("steel", 4))
    cv.set_px(fcx - 1, fcy - 1, cv.c("white", 6))

    # Elevated wooden sluice trough at top-left (x=1..18, y=2..10)
    cv.box34(1, 3, 17, 4, 4, "wood", seed=91, grain="wood", bevel=True)
    # Rushing cyan water channel inside sluice trough
    cv.fill_rect(2, 4, 16, 2, cv.c("glass", 4))
    cv.hline(3, 17, 4, cv.c("glass", 6))
    cv.set_px(9, 4, cv.c("white", 6))
    cv.set_px(15, 4, cv.c("white", 6))

    # Cascading cyan-white waterfall & paddle spray down right side of wheel!
    water_arc = [
        (17, 5, 3), (19, 6, 3), (21, 8, 3), (23, 11, 3),
        (25, 14, 3), (26, 18, 3), (27, 22, 3), (27, 26, 3),
        (26, 30, 3), (25, 34, 3), (24, 38, 4),
    ]
    for wx, wy, ww in water_arc:
        for dx in range(ww):
            c = cv.c("white", 6) if (dx == 0 and wy % 3 != 0) else (
                cv.c("glass", 6) if dx == 1 else cv.c("glass", 4)
            )
            cv.set_px(wx + dx, wy, c)
            if wy < 38:
                cv.set_px(wx + dx, wy + 1, cv.c("glass", 5 if dx == 0 else 3))

    # Splash foam droplets around paddles & tailrace impact
    for sx, sy, col in (
        (22, 6, cv.c("white", 6)), (28, 15, cv.c("glass", 6)),
        (29, 20, cv.c("white", 6)), (30, 25, cv.c("glass", 5)),
        (29, 31, cv.c("white", 6)), (21, 39, cv.c("white", 6)),
        (23, 40, cv.c("white", 6)), (26, 39, cv.c("white", 6)),
        (19, 37, cv.c("glass", 6)),
    ):
        cv.set_px(sx, sy, col)

    return cv


# ---------------------------------------------------------------------------
# 12. bd-v8-out-herb-garden-raised-bed (3x2 = 48x32)
# ---------------------------------------------------------------------------
def draw_herb_garden_raised_bed(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(3, 22, 41, 6)

    # Outer 3/4 dry-stone masonry raised bed enclosure (x=3..41, y=8..27)
    cv.box34(3, 8, 39, 13, 6, "stone", seed=55, grain="stone", bevel=True)
    # Mossy crevices on front dry-stone wall
    for mx, my in ((9, 23), (10, 24), (22, 25), (23, 25), (34, 23)):
        cv.set_px(mx, my, cv.c("moss", 3))
        cv.set_px(mx, my - 1, cv.c("moss", 4))

    # Rich dark furrowed garden soil inside stone border (x=6..38, y=10..19)
    cv.fill_rect(6, 10, 33, 10, cv.c("soil", 0))
    for y in range(11, 20):
        for x in range(7, 38):
            idx = 2 if (y % 3 == 0) else 1
            if h2d(x, y, 63) % 7 == 0:
                idx += 1
            cv.set_px(x, y, cv.c("soil", idx))

    # Row 1 (Left, x=8..17): Luminous Blue Star-Herbs
    for hx, hy, s in ((10, 12, 11), (15, 11, 17), (9, 16, 23), (14, 16, 29)):
        leaf_tuft(cv, hx, hy + 1, 3.2, 2.2, "teal", seed=s, dark_skirt=True)
        # 5-pixel azure/cyan star blossom
        cv.set_px(hx, hy - 1, cv.c("blue", 4))
        cv.set_px(hx - 1, hy, cv.c("blue", 5))
        cv.set_px(hx + 1, hy, cv.c("blue", 3))
        cv.set_px(hx, hy + 1, cv.c("blue", 3))
        cv.set_px(hx, hy, cv.c("glass", 6))

    # Row 2 (Center, x=19..27): Lush Emerald Medicinal Sage & Mint
    leaf_tuft(cv, 21, 11, 3.6, 2.8, "foliage", seed=31, gold_mix=0.15)
    leaf_tuft(cv, 26, 12, 3.4, 2.6, "green", seed=37)
    leaf_tuft(cv, 20, 16, 3.5, 2.6, "green", seed=41)
    leaf_tuft(cv, 25, 16, 3.8, 2.7, "foliage", seed=47, gold_mix=0.20)

    # Row 3 (Right, x=29..37): Dark-leaved Crimson Berry-Herbs
    for bx, by, s in ((31, 11, 51), (36, 12, 57), (31, 16, 61), (36, 16, 67)):
        leaf_tuft(cv, bx, by, 3.3, 2.4, "foliage", seed=s, dark_skirt=True)
        cv.set_px(bx - 1, by - 1, cv.c("red", 4))
        cv.set_px(bx, by, cv.c("red", 3))
        cv.set_px(bx + 1, by - 1, cv.c("pink", 5))
        cv.set_px(bx + 1, by, cv.c("red", 2))

    # Small terracotta herb pot sitting at front-right outside corner (x=40..45, y=20..28)
    cv.ground_shadow(43, 27, 3.2, 1.6)
    cv.cylinder34(43, 22, 2, 1, 5, "brick", rim_ramp="rooftile", liquid_ramp="soil", seed=77)
    cv.set_px(43, 20, cv.c("foliage", 5))
    cv.set_px(42, 21, cv.c("foliage", 4))
    cv.set_px(44, 21, cv.c("foliage", 3))

    # Steel hand trowel resting diagonally across front-right stone border (x=32..38, y=19..24)
    cv.line(32, 23, 35, 21, cv.c("steel", 1), thick=2)
    cv.line(32, 23, 35, 21, cv.c("steel", 5))
    cv.set_px(32, 23, cv.c("white", 6))
    cv.line(36, 20, 38, 18, cv.c("wood", 0), thick=2)
    cv.line(36, 20, 38, 18, cv.c("cedar", 5))

    return cv


# ---------------------------------------------------------------------------
# 13. bd-v8-out-scarecrow-wizard-hat (1x2 = 16x32)
# ---------------------------------------------------------------------------
def draw_scarecrow_wizard_hat(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(1, 2, ramps)
    cv.ground_shadow(8, 29, 5.2, 2.0)

    # Golden wheat & grass tuft around stake base
    for sx, sy, c in (
        (5, 29, cv.c("straw", 3)), (6, 28, cv.c("straw", 5)),
        (10, 29, cv.c("straw", 4)), (11, 28, cv.c("foliage", 3)),
        (4, 28, cv.c("foliage", 4)),
    ):
        cv.set_px(sx, sy, c)

    # Upright wooden center stake (x=7..8, y=14..30)
    cv.vline(7, 14, 30, cv.c("wood", 4))
    cv.vline(8, 14, 30, cv.c("wood", 0))

    # Horizontal cross-stick arm bar (x=1..14, y=15..16)
    cv.hline(1, 14, 15, cv.c("cedar", 4))
    cv.hline(1, 14, 16, cv.c("wood", 0))

    # Spiky golden straw wisps poking out from cuffs & tunic hem
    for sx, sy in ((1, 14), (2, 17), (13, 14), (14, 17), (5, 24), (7, 24), (9, 24)):
        cv.set_px(sx, sy, cv.c("straw", 5 if sx < 9 else 4))
    cv.set_px(0, 15, cv.c("straw", 4))
    cv.set_px(15, 15, cv.c("straw", 3))

    # Patched burlap tunic & sleeves (x=3..12, y=14..23)
    cv.fill_rect(3, 14, 10, 3, cv.c("cha", 0))
    cv.fill_rect(4, 14, 8, 2, cv.c("cha", 4))
    cv.fill_rect(5, 14, 6, 9, cv.c("cha", 0))
    for y in range(14, 23):
        for x in range(5, 11):
            if x in (5, 10) and y == 22:
                continue
            if x == 10:
                col = cv.c("cha", 1)
            elif x == 5:
                col = cv.c("cha", 2)
            else:
                col = cv.c("cha", 4 if x <= 7 else 3)
            cv.set_px(x, y, col)
    # Stitched green cloth patch on tunic + crimson rope belt
    cv.fill_rect(6, 16, 2, 2, cv.c("moss", 4))
    cv.hline(5, 10, 19, cv.c("red", 3))
    cv.set_px(7, 19, cv.c("red", 5))
    cv.set_px(8, 20, cv.c("red", 2))

    # Stuffed burlap sack head (x=5..10, y=9..13)
    cv.fill_ellipse(7.5, 11.2, 3.0, 2.6, cv.c("straw", 0))
    cv.fill_ellipse(7.5, 11.2, 2.2, 1.9, cv.c("cream", 4))
    cv.set_px(6, 11, cv.c("darkwood", 0))
    cv.set_px(9, 11, cv.c("darkwood", 0))
    cv.hline(7, 8, 12, cv.c("cha", 2))

    # Patched indigo pointed wizard hat (brim y=8..9, crooked cone y=1..8)
    cv.hline(2, 13, 9, cv.c("navy", 0))
    cv.hline(3, 12, 8, cv.c("navy", 3))
    cv.hline(4, 9, 8, cv.c("blue", 4))
    # Cone bending playfully right at tip
    cone_rows = [
        (7, 5, 10),
        (6, 5, 10),
        (5, 6, 10),
        (4, 6, 10),
        (3, 7, 11),
        (2, 8, 11),
        (1, 10, 12),
    ]
    for cy, xa, xb in cone_rows:
        for x in range(xa, xb + 1):
            if x == xb or cy == 1:
                col = cv.c("navy", 0 if x == xb else 2)
            elif x == xa:
                col = cv.c("blue", 4)
            else:
                col = cv.c("navy", 3 if x < (xa + xb) / 2 else 2)
            cv.set_px(x, cy, col)
    # Brown hatband + yellow stitched patch on wizard hat
    cv.hline(5, 10, 7, cv.c("cha", 3))
    cv.set_px(7, 7, cv.c("yellow", 5))
    cv.fill_rect(7, 4, 2, 2, cv.c("yellow", 4))
    cv.set_px(7, 4, cv.c("yellow", 5))

    # Tiny perched bird on left outstretched arm (x=1..4, y=11..14)
    cv.set_px(2, 13, cv.c("teal", 3))
    cv.set_px(3, 13, cv.c("orange", 4))
    cv.set_px(3, 12, cv.c("teal", 4))
    cv.set_px(4, 12, cv.c("yellow", 5))  # beak
    cv.set_px(1, 12, cv.c("teal", 2))    # tail

    return cv


# ---------------------------------------------------------------------------
# 14. bd-v8-out-stone-cairn-trail-marker (1x2 = 16x32)
# ---------------------------------------------------------------------------
def draw_stone_cairn_trail_marker(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(1, 2, ramps)
    cv.ground_shadow(8, 29, 5.8, 2.2)

    # Mossy mountain turf & tiny golden flower at base
    leaf_tuft(cv, 5, 28, 3.2, 1.8, "moss", seed=15, dark_skirt=True)
    leaf_tuft(cv, 11, 28, 3.2, 1.8, "foliage", seed=25, dark_skirt=True)
    cv.set_px(3, 27, cv.c("yellow", 5))

    # Balanced stack of 6 flat weathered mountain stones (bottom to top)
    stones = [
        # (cx, cy, rx, ry, ramp, moss)
        (7.5, 25.5, 5.6, 3.0, "flagstone", 0.55),
        (7.5, 21.0, 4.8, 2.7, "stone", 0.30),
        (8.0, 17.0, 4.2, 2.4, "concrete", 0.0),
        (7.2, 13.2, 3.6, 2.2, "stone", 0.0),
        (7.5, 9.6, 3.0, 1.9, "flagstone", 0.25),
        (7.5, 6.5, 2.2, 1.6, "stone", 0.0),
    ]
    for i, (scx, scy, srx, sry, sramp, smoss) in enumerate(stones):
        rock_mass(cv, scx, scy, srx, sry, sramp, seed=300 + i * 13, moss_top=smoss)
        # Accentuate crisp 3/4 sunlit flat stone top on each balanced slab
        cv.hline(int(scx - srx + 2), int(scx + srx - 2), int(scy - sry + 1), cv.c(sramp, len(cv.R[sramp]) - 1))

    # Fluttering azure cloth ribbon tied around neck stone (y=13..15) with streaming tails
    cv.hline(4, 10, 13, cv.c("blue", 4))
    cv.hline(4, 10, 14, cv.c("blue", 2))
    cv.set_px(5, 13, cv.c("glass", 5))
    # Knot at right side (10, 13..14)
    cv.fill_rect(10, 13, 2, 2, cv.c("blue", 1))
    cv.set_px(10, 13, cv.c("blue", 5))
    # Two fluttering azure ribbon tails streaming right in wind (x=11..15)
    cv.line(11, 13, 15, 11, cv.c("blue", 4))
    cv.line(12, 13, 15, 12, cv.c("blue", 1))
    cv.set_px(13, 12, cv.c("glass", 5))
    cv.line(11, 14, 14, 17, cv.c("blue", 3))
    cv.line(11, 15, 13, 17, cv.c("blue", 0))

    return cv


# ---------------------------------------------------------------------------
# 15. bd-v8-out-hot-spring-bamboo-spout (2x2 = 32x32)
# ---------------------------------------------------------------------------
def draw_hot_spring_bamboo_spout(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16, 26, 13.5, 4.5)

    # Steaming turquoise mineral rock pool interior (cx=14, cy=21, rx=9.5, ry=4.8)
    cv.fill_ellipse(14, 21.5, 10.5, 5.5, cv.c("flagstone", 0))
    cv.fill_ellipse(14, 21.5, 9.2, 4.5, cv.c("teal", 2))
    cv.fill_ellipse(13.5, 21.0, 7.6, 3.6, cv.c("teal", 4))
    cv.fill_ellipse(13.5, 20.8, 5.2, 2.4, cv.c("glass", 5))

    # Mossy back & rim boulders framing the hot spring pool (watertight rocky basin)
    boulders = [
        (7, 13, 5.2, 4.4, "flagstone", 0.70),
        (12, 14, 4.8, 4.0, "stone", 0.60),
        (17, 12, 5.6, 4.4, "stone", 0.65),
        (23, 15, 4.8, 3.8, "flagstone", 0.50),
        (5, 20, 4.0, 3.2, "stone", 0.45),
        (8, 25, 4.4, 2.6, "flagstone", 0.35),
        (15, 26, 4.6, 2.4, "stone", 0.25),
        (21, 25, 4.0, 2.4, "flagstone", 0.20),
    ]
    for i, (bx, by, brx, bry, bramp, bmoss) in enumerate(boulders):
        rock_mass(cv, bx, by, brx, bry, bramp, seed=400 + i * 11, moss_top=bmoss)

    # Upright wooden/bamboo support post lashed with dark hemp cord (x=6..8, y=5..15)
    cv.vline(6, 5, 15, cv.c("wood", 0))
    cv.vline(7, 5, 15, cv.c("moss", 4))
    cv.vline(8, 5, 15, cv.c("moss", 2))
    cv.fill_rect(6, 8, 3, 2, cv.c("darkwood", 0))
    cv.set_px(7, 8, cv.c("straw", 4))

    # Angled bamboo/cedar water spout pouring right-downward (x=3..14, y=7..13)
    for step in range(12):
        sx = 3 + step
        sy = 7 + step // 2
        cv.set_px(sx, sy - 1, cv.c("moss", 0))
        cv.set_px(sx, sy, cv.c("cedar", 5) if step in (4, 9) else cv.c("moss", 5))
        cv.set_px(sx, sy + 1, cv.c("moss", 3))
        cv.set_px(sx, sy + 2, cv.c("moss", 0))
    # Open hollow spout mouth with cyan water lip at (14, 13)
    cv.set_px(14, 13, cv.c("glass", 6))

    # Pouring stream of turquoise mineral water & concentric splash ripples in pool
    cv.vline(14, 13, 20, cv.c("glass", 6))
    cv.vline(15, 14, 20, cv.c("teal", 4))
    cv.set_px(14, 16, cv.c("white", 6))
    cv.set_px(14, 19, cv.c("white", 6))
    cv.stroke_ellipse(14, 20.5, 3.2, 1.4, cv.c("white", 6))
    cv.set_px(10, 21, cv.c("glass", 6))
    cv.set_px(18, 21, cv.c("glass", 6))

    # Small cedar bath bucket with iron hoops & folded white towel at front-right (x=22..29, y=18..27)
    cv.ground_shadow(26, 26, 3.8, 1.8)
    cv.cylinder34(26, 21, 3, 1, 5, "cedar", rim_ramp="cedar", liquid_ramp="glass", seed=99)
    cv.hline(23, 29, 23, cv.c("kuro", 1))
    cv.hline(23, 29, 25, cv.c("kuro", 1))
    # Folded white bath towel perched on rim
    cv.fill_rect(24, 19, 4, 2, cv.c("white", 5))
    cv.hline(24, 27, 19, cv.c("white", 6))
    cv.set_px(27, 20, cv.c("white", 3))

    # Cohesive warm steam wisps curling above hot water against dark mossy boulders
    steam_wisps = [
        (11, 17, "white", 6), (10, 16, "coolwhite", 5), (10, 15, "coolwhite", 3), (11, 14, "coolwhite", 4),
        (18, 17, "white", 6), (19, 16, "coolwhite", 5), (19, 15, "coolwhite", 4), (18, 14, "coolwhite", 3),
        (16, 10, "coolwhite", 5), (16, 9, "coolwhite", 4),
    ]
    for wx, wy, sramp, cidx in steam_wisps:
        cv.set_px(wx, wy, cv.c(sramp, cidx))

    return cv


# ---------------------------------------------------------------------------
# 16. bd-v8-out-griffin-roost-nest-crag (3x3 = 48x48)
# ---------------------------------------------------------------------------
def draw_griffin_roost_nest_crag(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 3, ramps)
    cv.ground_shadow(24, 41, 19.5, 5.2)

    # Craggy tiered limestone outcrop base (y=20..44, x=5..43)
    crags = [
        (13, 35, 8.5, 6.5, "stone", 0.35),
        (35, 35, 8.5, 6.5, "concrete", 0.30),
        (24, 36, 11.5, 7.5, "stone", 0.20),
        (15, 27, 8.5, 6.0, "concrete", 0.25),
        (33, 27, 8.5, 6.0, "stone", 0.25),
        (24, 26, 12.0, 6.5, "stone", 0.15),
    ]
    for i, (rx0, ry0, rrx, rry, rramp, rmoss) in enumerate(crags):
        rock_mass(cv, rx0, ry0, rrx, rry, rramp, seed=500 + i * 17, moss_top=rmoss)

    # Warm cream limestone sunlit ledge highlights & vertical cliff fissures
    for lx, ly, lw in ((9, 31, 6), (20, 32, 8), (33, 31, 6)):
        cv.hline(lx, lx + lw, ly, cv.c("cream", 4))
    for fx, fy0, fy1 in ((16, 31, 41), (24, 33, 42), (31, 30, 40)):
        cv.vline(fx, fy0, fy1, cv.c("stone", 0))

    # Hardy alpine moss tufts on rocky crag ledges
    leaf_tuft(cv, 9, 39, 4.2, 2.2, "moss", seed=511, dark_skirt=True)
    leaf_tuft(cv, 39, 39, 4.2, 2.2, "moss", seed=517, dark_skirt=True)

    # --- Huge woven branch & straw nest crowning the crag (cx=24, cy=18, rx=15.5, ry=8.5) ---
    ncx, ncy = 24.0, 18.0
    nrx, nry = 15.5, 8.5

    # Protruding gnarled twigs around outer silhouette (organic aerie outline!)
    twigs = [
        (9, 17, 5, 15), (10, 20, 6, 22), (14, 24, 11, 27),
        (38, 16, 42, 14), (39, 19, 43, 21), (34, 24, 37, 27),
        (16, 10, 13, 8), (31, 10, 35, 8), (24, 26, 24, 29),
    ]
    for x0, y0, x1, y1 in twigs:
        cv.line(x0, y0, x1, y1, cv.c("wood", 0), thick=2)
        cv.line(x0, y0, x1, y1, cv.c("wood", 4 if y1 < y0 else 3))

    # Woven stick outer ring of nest
    for y in range(9, 28):
        for x in range(8, 41):
            dx = (x - ncx) / nrx
            dy = (y - ncy) / nry
            ang = math.atan2(dy, dx)
            mod = 1.0 + 0.08 * math.sin(9.0 * ang + 1.1)
            d = math.sqrt(dx * dx + dy * dy) / mod
            if d > 1.0:
                continue
            if d > 0.87:
                col = cv.c("wood", 0)
            else:
                # Criss-cross woven branch texture
                weave = ((x * 2 + y * 3) % 7)
                lit = -0.5 * dx - 0.7 * dy
                if weave in (0, 1):
                    idx = 1 if lit < 0 else 2
                elif lit > 0.25:
                    idx = 5 if weave == 3 else 4
                elif lit > -0.2:
                    idx = 3
                else:
                    idx = 2
                col = cv.c("wood" if weave != 4 else "cha", idx)
            cv.set_px(x, y, col)

    # Golden straw concave inner nest bowl (cx=24, cy=17, rx=10.8, ry=5.2)
    for y in range(11, 23):
        for x in range(13, 36):
            dx = (x - 24.0) / 10.8
            dy = (y - 17.0) / 5.2
            d = dx * dx + dy * dy
            if d > 1.0:
                continue
            # Concave bowl shading: back inner wall shaded, front/bottom bowl sunlit golden straw
            if dy < -0.45:
                col = cv.c("straw", 1 if dy < -0.7 else 2)
            elif (x + y * 2) % 5 == 0:
                col = cv.c("straw", 3)
            else:
                col = cv.c("straw", 5 if dx < 0.2 else 4)
            cv.set_px(x, y, col)

    # Three large speckled cream-and-gold griffin eggs nestled in bowl
    def draw_egg(ecx: float, ecy: float, erx: float, ery: float, speckles: list[tuple[int, int]]) -> None:
        for y in range(int(ecy - ery - 1), int(ecy + ery + 2)):
            for x in range(int(ecx - erx - 1), int(ecx + erx + 2)):
                dx = (x - ecx) / erx
                dy = (y - ecy) / ery
                # Egg taper: narrower at top
                taper = 0.84 if dy < 0 else 1.04
                d = (dx / taper) ** 2 + dy * dy
                if d > 1.0:
                    continue
                if d > 0.76:
                    col = cv.c("straw", 0 if dy > 0 else 1)
                elif dx < -0.2 and dy < -0.15:
                    col = cv.c("cream", 6)
                elif dx < 0.25 and dy < 0.35:
                    col = cv.c("cream", 5)
                else:
                    col = cv.c("straw", 4 if dy < 0.4 else 3)
                cv.set_px(x, y, col)
        for sx, sy in speckles:
            cv.set_px(sx, sy, cv.c("yellow", 4))
        cv.set_px(int(ecx - 1), int(ecy - 2), cv.c("white", 6))

    draw_egg(24.5, 14.2, 3.0, 3.6, [(25, 14), (24, 16)])
    draw_egg(19.5, 16.0, 3.1, 3.7, [(19, 16), (21, 17), (18, 15)])
    draw_egg(27.5, 16.5, 3.1, 3.7, [(27, 16), (29, 17), (26, 18)])

    # Overlapping golden straw wisps tucking bottom of eggs into nest
    for sx, sy in ((18, 19), (19, 19), (21, 19), (25, 19), (27, 20), (29, 19)):
        cv.set_px(sx, sy, cv.c("straw", 4))

    # Shed snowy-white & gold-tipped griffin wing feathers on nest rim & crag ledge
    feathers = [
        (14, 19, 10, 23),
        (33, 19, 38, 22),
        (21, 24, 18, 29),
        (16, 13, 12, 11),
    ]
    for x0, y0, x1, y1 in feathers:
        cv.line(x0, y0, x1, y1, cv.c("white", 3), thick=2)
        cv.line(x0, y0, x1, y1, cv.c("white", 6))
        cv.set_px(x0, y0, cv.c("yellow", 4))  # golden quill shaft
        cv.set_px(x1, y1, cv.c("yellow", 5))  # golden feather tip

    return cv


# ---------------------------------------------------------------------------
# Metadata & Batch Execution
# ---------------------------------------------------------------------------
SPRITE_SPECS = [
    (
        {
            "id": "bd-v8-out-adventurer-ridge-tent-tan",
            "name": "랜턴 걸린 황갈색 모험가 야영텐트",
            "desc": "버팀줄과 나무 말뚝으로 팽팽히 친 황갈색 천막 입구에 황동 등불이 걸린 야영지",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["야영", "텐트", "천막", "모험가", "랜턴"],
        },
        draw_adventurer_ridge_tent,
    ),
    (
        {
            "id": "bd-v8-out-commander-pavilion-tent",
            "name": "금빛 깃봉 진홍 줄무늬 원정 지휘천막",
            "desc": "금빛 깃발이 나부끼고 입구에 기사 방패를 세운 진홍과 미색 줄무늬 육각 지휘막사",
            "w": 4,
            "h": 3,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["지휘천막", "막사", "기사단", "원정대", "야영"],
        },
        draw_commander_pavilion,
    ),
    (
        {
            "id": "bd-v8-out-campfire-tripod-stewpot",
            "name": "모닥불 삼각대 무쇠 야영 스튜솥",
            "desc": "돌로 두른 장작 모닥불 위 무쇠 삼각대에 걸려 보글보글 끓는 야영 스튜 가마솥",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["모닥불", "삼각대", "스튜솥", "요리", "야영"],
        },
        draw_campfire_tripod_stewpot,
    ),
    (
        {
            "id": "bd-v8-out-camp-log-seat-bedroll",
            "name": "통나무 의자와 양털침낭 야영 쉼터",
            "desc": "이끼 낀 참나무 통나무 걸상 옆에 초록 양털 침낭과 가죽 배낭, 수통을 둔 쉼터",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["통나무", "침낭", "배낭", "야영", "쉼터"],
        },
        draw_camp_log_bedroll,
    ),
    (
        {
            "id": "bd-v8-out-field-map-folding-table",
            "name": "양피지 지도와 망원경 야전 작전탁",
            "desc": "단검으로 고정한 양피지 지형도와 황동 나침반, 망원경을 펼친 접이식 야전 탁자",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["작전탁", "지도", "망원경", "나침반", "야영"],
        },
        draw_field_map_folding_table,
    ),
    (
        {
            "id": "bd-v8-out-hunter-pelt-drying-frame",
            "name": "짐승 모피 건조틀과 사냥활 거치대",
            "desc": "자작나무 장대에 갈색 짐승 가죽을 끈으로 팽팽히 펴고 사냥활과 화살통을 기댄 틀",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["모피", "건조틀", "사냥꾼", "사냥활", "화살통"],
        },
        draw_hunter_pelt_drying_frame,
    ),
    (
        {
            "id": "bd-v8-out-sacred-worldtree-sapling",
            "name": "금빛 잎과 반딧불 성스러운 세계수 묘목",
            "desc": "흰 나무껍질 줄기 위로 초록과 황금 잎사귀 다발이 겹치고 청록 정령빛이 감도는 묘목",
            "w": 3,
            "h": 4,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "organic",
            "tags": ["세계수", "신목", "묘목", "반딧불", "성소"],
        },
        draw_sacred_worldtree_sapling,
    ),
    (
        {
            "id": "bd-v8-out-fairy-glowing-mushroom-cluster",
            "name": "청록 포자 빛나는 요정 거대버섯 군락",
            "desc": "양치식물 사이로 청록과 분홍 점박이 거대 버섯들이 은은한 포자빛을 뿜는 숲 군락",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "organic",
            "tags": ["요정버섯", "발광버섯", "포자", "숲", "신비"],
        },
        draw_fairy_mushroom_cluster,
    ),
    (
        {
            "id": "bd-v8-out-druid-standing-stone-ring",
            "name": "이끼 선돌 세 기둥 드루이드 환상열석",
            "desc": "나선 대지 문양을 새긴 원형 바닥돌 둘레에 이끼 낀 거석 기둥 셋이 선 고대 열석",
            "w": 3,
            "h": 3,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["선돌", "환상열석", "드루이드", "거석", "고대유적"],
        },
        draw_druid_standing_stone_ring,
    ),
    (
        {
            "id": "bd-v8-out-forest-honey-beehive-pair",
            "name": "밀짚 돔 벌집 쌍과 야생화 꿀단지",
            "desc": "나무 받침대 위 황금빛 밀짚 벌집 두 채와 토끼풀, 밀봉한 도자기 꿀단지가 놓인 양봉대",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["벌집", "꿀단지", "양봉", "밀짚", "목가"],
        },
        draw_forest_honey_beehive_pair,
    ),
    (
        {
            "id": "bd-v8-out-watermill-wooden-wheel",
            "name": "물방울 튀는 참나무 수차 물레방아",
            "desc": "돌 수로를 타고 흐르는 맑은 물줄기가 짙은 참나무 바퀴 날개에 하얀 물보라를 튀기는 수차",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["물레방아", "수차", "수로", "참나무", "시골"],
        },
        draw_watermill_wooden_wheel,
    ),
    (
        {
            "id": "bd-v8-out-herb-garden-raised-bed",
            "name": "돌담 틀 푸른 마법초와 약초 텃밭",
            "desc": "낮은 돌담 틀의 기름진 흙이랑에 푸른 별약초와 붉은 열매풀, 모종삽이 놓인 약초밭",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "organic",
            "tags": ["약초밭", "텃밭", "마법초", "돌담", "원예"],
        },
        draw_herb_garden_raised_bed,
    ),
    (
        {
            "id": "bd-v8-out-scarecrow-wizard-hat",
            "name": "뾰족 마법모자 쓴 밀밭 허수아비",
            "desc": "기운 남색 뾰족모자와 삼베 옷을 입고 팔 끝에 작은 새가 내려앉은 밀짚 허수아비",
            "w": 1,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["허수아비", "마법모자", "밀밭", "농장", "목가"],
        },
        draw_scarecrow_wizard_hat,
    ),
    (
        {
            "id": "bd-v8-out-stone-cairn-trail-marker",
            "name": "푸른 리본 묶은 산길 돌탑 이정표",
            "desc": "이끼 낀 받침 위로 납작한 산돌을 차곡차곡 쌓고 푸른 천 리본을 매단 길잡이 돌탑",
            "w": 1,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["돌탑", "이정표", "산길", "리본", "여정"],
        },
        draw_stone_cairn_trail_marker,
    ),
    (
        {
            "id": "bd-v8-out-hot-spring-bamboo-spout",
            "name": "이끼 바위 김나는 온천 나무홈통",
            "desc": "이끼 바위 틈 나무 홈통에서 김이 피어오르는 옥빛 온천수가 고이고 나무통을 둔 탕",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["온천", "나무홈통", "이끼바위", "온천수", "휴식"],
        },
        draw_hot_spring_bamboo_spout,
    ),
    (
        {
            "id": "bd-v8-out-griffin-roost-nest-crag",
            "name": "깃털과 알 놓인 그리핀 바위둥지",
            "desc": "험준한 석회암 절벽 꼭대기에 나뭇가지로 엮어 황금 점박이 알과 흰 날개깃을 품은 둥지",
            "w": 3,
            "h": 3,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "organic",
            "tags": ["그리핀", "바위둥지", "절벽", "깃털", "알"],
        },
        draw_griffin_roost_nest_crag,
    ),
]


def main() -> None:
    ramps, allowed_rgb, _ = load_ramps("fable-city.json")
    items: list[dict] = []
    seen_descs: set[str] = set()

    for meta, fn in SPRITE_SPECS:
        cv = fn(ramps)
        if cv.w != meta["w"] * 16 or cv.h != meta["h"] * 16:
            raise RuntimeError(f"Dimension mismatch on {meta['id']}: {cv.w}x{cv.h}")
        rep = save_and_verify(cv, PIECES_DIR, meta["id"], allowed_rgb, min_colors=8)
        if meta["desc"] in seen_descs:
            raise RuntimeError(f"Duplicate desc on {meta['id']}")
        seen_descs.add(meta["desc"])
        for tag in meta["tags"]:
            if ASCII_WORD_RE.search(tag):
                raise RuntimeError(f"ASCII tag '{tag}' on {meta['id']}")
        hay = " ".join([meta["name"], meta["desc"], *meta["tags"]])
        for fw in BEODEUL_FORBIDDEN:
            if fw in hay:
                raise RuntimeError(f"Forbidden word '{fw}' in {meta['id']}")
        items.append(meta)
        print(
            f"[OK] {rep['id']:42s} {rep['width']:2d}x{rep['height']:2d} "
            f"colors={rep['colors']:2d} sha={rep['sha']}"
        )

    validate_worker_meta(items, 16, "beodeul_city")
    OUT_BASE.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[DONE] W09 verified 16 sprites and wrote {META_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
