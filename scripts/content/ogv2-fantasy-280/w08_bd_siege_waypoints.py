#!/usr/bin/env python3
"""Worker W08 — `fantasy-ogv2-280` Track 2 (`beodeul_city` Outdoor):
Castle Siege, Guard Outposts & Waypoint Shrines (18 sprites).

Generates:
  - tiledata/fantasy-ogv2-280/track2-beodeul-outdoor/pieces/bd-v8-out-*.png (18 files)
  - tiledata/fantasy-ogv2-280/track2-beodeul-outdoor/meta_w08.json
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
    h2d,
    load_ramps,
    save_and_verify,
    validate_worker_meta,
)

ROOT = SCRIPT_DIR.parents[2]
OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-280" / "track2-beodeul-outdoor"
PIECES_DIR = OUT_DIR / "pieces"
META_PATH = OUT_DIR / "meta_w08.json"

BEODEUL_RESERVED = (
    "물이 솟는 돌 샘",
    "봉인 제단",
    "쪽지",
    "기록부",
    "장부",
)


def draw_outlined_beam(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str,
    width: int = 3,
) -> None:
    """Draws an angled 3/4 wooden/metal beam with dark contour, lit upper edge, and shaded underside."""
    dx = x1 - x0
    dy = y1 - y0
    steps = max(abs(dx), abs(dy), 1) * 2
    length = math.hypot(dx, dy) or 1.0
    nx = -dy / length
    ny = dx / length
    if ny > 0 or (abs(ny) < 0.2 and nx > 0):
        nx, ny = -nx, -ny

    half = width / 2.0
    for i in range(steps + 1):
        t = i / steps
        bx = x0 + dx * t
        by = y0 + dy * t
        for s_idx in range(-int(width) - 2, int(width) + 3):
            off = s_idx * 0.5
            if abs(off) <= half + 0.85:
                cv.set_px(int(round(bx + nx * off)), int(round(by + ny * off)), cv.c(ramp, 0))

    for i in range(1, steps):
        t = i / steps
        bx = x0 + dx * t
        by = y0 + dy * t
        for s_idx in range(-int(width) - 1, int(width) + 2):
            off = s_idx * 0.5
            if abs(off) <= half - 0.15:
                if off < -0.25:
                    col = cv.c(ramp, 5)
                elif off <= 0.35:
                    col = cv.c(ramp, 4 if (i % 5 != 0) else 3)
                else:
                    col = cv.c(ramp, 2)
                cv.set_px(int(round(bx + nx * off)), int(round(by + ny * off)), col)


def add_moss_tuft(cv: Canvas, cx: int, cy: int, size: int = 2) -> None:
    """Adds crisp 3/4 moss cluster on stone."""
    cv.set_px(cx, cy, cv.c("moss", 2))
    cv.set_px(cx - 1, cy, cv.c("moss", 3))
    cv.set_px(cx, cy - 1, cv.c("moss", 4))
    if size >= 2:
        cv.set_px(cx + 1, cy, cv.c("moss", 1))
        cv.set_px(cx - 1, cy - 1, cv.c("moss", 5))
    if size >= 3:
        cv.set_px(cx + 1, cy - 1, cv.c("moss", 3))
        cv.set_px(cx - 2, cy, cv.c("moss", 2))


def add_flower(cv: Canvas, cx: int, cy: int, petal_ramp: str, center_ramp: str = "yellow") -> None:
    """Tiny 3/4 wildflower blossom with foliage leaves and crisp contour."""
    cv.set_px(cx - 1, cy + 1, cv.c("foliage", 2))
    cv.set_px(cx + 1, cy + 1, cv.c("foliage", 3))
    cv.set_px(cx, cy + 1, cv.c("foliage", 1))
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 0)):
        cv.set_px(cx + dx, cy + dy, cv.c(petal_ramp, 5 if dy <= 0 and dx <= 0 else 4))
    cv.set_px(cx, cy, cv.c(center_ramp, 4))


# ---------------------------------------------------------------------------
# 1. bd-v8-out-castle-heavy-ballista (3x3 = 48x48)
# ---------------------------------------------------------------------------
def make_castle_heavy_ballista(ramps: dict) -> Canvas:
    cv = Canvas(3, 3, ramps)
    cv.ground_shadow(24, 37, 19, 8)

    # Stepped circular stone swivel ring at bottom (cx=24, cy=36)
    cv.cylinder34(24, 32, 16, 6, 6, "stone", seed=11)
    for ax in (13, 19, 25, 31, 36):
        cv.vline(ax, 34, 39, cv.c("stone", 1))
    add_moss_tuft(cv, 11, 38, 2)
    add_moss_tuft(cv, 35, 39, 2)

    # Heavy oak cross-turntable mount on top of stone pad
    cv.box34(13, 28, 22, 4, 4, "darkwood", seed=5)
    cv.box34(18, 24, 12, 4, 6, "wood", seed=9)
    for rx in (15, 32):
        cv.set_px(rx, 30, cv.c("steel", 5))
        cv.set_px(rx, 33, cv.c("steel", 2))
    draw_outlined_beam(cv, 15, 30, 21, 18, "wood", 3)
    draw_outlined_beam(cv, 32, 30, 26, 18, "wood", 3)

    # Twin steel-framed torsion skein housings
    for sx in (13, 28):
        cv.box34(sx, 11, 7, 3, 11, "steel", grain="metal", seed=sx)
        for sy in range(15, 22):
            cv.set_px(sx + 2, sy, cv.c("straw", 4 if sy % 2 == 0 else 2))
            cv.set_px(sx + 3, sy, cv.c("straw", 5 if sy % 2 == 1 else 3))
            cv.set_px(sx + 4, sy, cv.c("straw", 2 if sy % 2 == 0 else 1))
        cv.fill_rect(sx + 2, 12, 3, 2, cv.c("straw", 4))
        cv.set_px(sx + 3, 12, cv.c("straw", 5))

    # Left steel bow limb
    arm_pts_l = [(13, 15), (9, 15), (5, 17), (3, 20), (4, 22), (8, 19), (13, 18)]
    cv.fill_poly(arm_pts_l, cv.c("steel", 4))
    cv.line(13, 15, 5, 17, cv.c("steel", 6))
    cv.line(13, 14, 4, 17, cv.c("steel", 0))
    cv.line(4, 17, 2, 20, cv.c("steel", 0))
    cv.line(2, 20, 4, 22, cv.c("steel", 0))
    cv.line(4, 22, 13, 18, cv.c("steel", 0))
    cv.set_px(6, 17, cv.c("yellow", 4))

    # Right steel bow limb
    arm_pts_r = [(34, 15), (38, 15), (42, 17), (44, 20), (43, 22), (39, 19), (34, 18)]
    cv.fill_poly(arm_pts_r, cv.c("steel", 3))
    cv.line(34, 15, 42, 17, cv.c("steel", 5))
    cv.line(34, 14, 43, 17, cv.c("steel", 0))
    cv.line(43, 17, 45, 20, cv.c("steel", 0))
    cv.line(45, 20, 43, 22, cv.c("steel", 0))
    cv.line(43, 22, 34, 18, cv.c("steel", 0))
    cv.set_px(41, 17, cv.c("yellow", 3))

    # Drawn taut bowstrings with crisp dark contour
    cv.line(4, 22, 22, 31, cv.c("wood", 0))
    cv.line(4, 21, 22, 30, cv.c("straw", 2))
    cv.line(4, 20, 22, 29, cv.c("straw", 5))
    cv.line(43, 22, 25, 31, cv.c("wood", 0))
    cv.line(43, 21, 25, 30, cv.c("straw", 2))
    cv.line(43, 20, 25, 29, cv.c("straw", 4))

    # Central heavy flight stock
    cv.box34(20, 9, 8, 26, 5, "wood", seed=21)
    for by in (12, 19, 26, 33):
        cv.hline(20, 27, by, cv.c("steel", 4))
        cv.set_px(20, by, cv.c("steel", 0))
        cv.set_px(27, by, cv.c("steel", 0))
    cv.vline(23, 9, 32, cv.c("darkwood", 1))
    cv.vline(24, 9, 32, cv.c("darkwood", 2))

    # Rear iron ratchet winch & twin wooden crank handles
    cv.box34(18, 32, 12, 3, 5, "steel", grain="metal", seed=33)
    cv.vline(17, 31, 37, cv.c("steel", 0))
    cv.vline(16, 32, 36, cv.c("steel", 4))
    cv.hline(13, 16, 34, cv.c("cedar", 4))
    cv.hline(13, 16, 35, cv.c("wood", 0))
    cv.vline(30, 31, 37, cv.c("steel", 0))
    cv.vline(31, 32, 36, cv.c("steel", 3))
    cv.hline(31, 34, 34, cv.c("cedar", 3))
    cv.hline(31, 34, 35, cv.c("wood", 0))

    # Loaded giant steel-tipped siege bolt
    cv.vline(23, 8, 29, cv.c("cedar", 5))
    cv.vline(24, 8, 29, cv.c("cedar", 3))
    cv.vline(22, 10, 28, cv.c("wood", 0))
    cv.vline(25, 10, 28, cv.c("wood", 0))
    tip_pts = [(23, 2), (24, 2), (28, 8), (25, 9), (22, 9), (19, 8)]
    cv.fill_poly(tip_pts, cv.c("steel", 5))
    cv.line(23, 2, 19, 8, cv.c("steel", 0))
    cv.line(24, 2, 28, 8, cv.c("steel", 0))
    cv.hline(19, 28, 9, cv.c("steel", 0))
    cv.vline(23, 3, 8, cv.c("coolwhite", 5))
    cv.vline(24, 3, 8, cv.c("steel", 3))
    for fy in range(25, 30):
        cv.set_px(21, fy, cv.c("red", 4 if fy % 2 == 0 else 3))
        cv.set_px(20, fy + 1, cv.c("red", 0))
        cv.set_px(26, fy, cv.c("red", 3 if fy % 2 == 0 else 2))
        cv.set_px(27, fy + 1, cv.c("red", 0))
    return cv


# ---------------------------------------------------------------------------
# 2. bd-v8-out-counterweight-trebuchet (3x4 = 48x64)
# ---------------------------------------------------------------------------
def make_counterweight_trebuchet(ramps: dict) -> Canvas:
    cv = Canvas(3, 4, ramps)
    cv.rect_shadow(5, 45, 38, 15)

    # Rear timber sill rail & stone-lined launch trough
    cv.box34(6, 44, 36, 3, 3, "darkwood", seed=12)
    cv.box34(14, 48, 26, 4, 4, "stone", grain="stone", seed=41)
    cv.box34(5, 53, 38, 3, 4, "wood", seed=18)
    cv.box34(5, 45, 5, 8, 4, "wood", seed=20)
    cv.box34(38, 45, 5, 8, 4, "wood", seed=22)
    for ix in (6, 40):
        cv.fill_rect(ix, 54, 2, 3, cv.c("steel", 4))
        cv.set_px(ix, 54, cv.c("steel", 6))

    # Rear A-frame oak trestle legs converging toward axle (23, 21)
    draw_outlined_beam(cv, 13, 45, 22, 20, "darkwood", 3)
    draw_outlined_beam(cv, 33, 45, 24, 20, "darkwood", 3)

    # Prominent hanging iron-strapped counterweight hopper box on left (x=5..17, y=30..44)
    cv.vline(8, 26, 31, cv.c("steel", 0))
    cv.vline(9, 26, 31, cv.c("steel", 5))
    cv.vline(13, 26, 31, cv.c("steel", 0))
    cv.vline(12, 26, 31, cv.c("steel", 3))
    cv.box34(5, 31, 13, 4, 9, "wood", seed=55)
    # Dressed grey counterweight stones visible in 3/4 hopper top!
    for sx, sy, si in ((6, 31, 5), (9, 30, 6), (12, 31, 4), (8, 32, 5), (11, 32, 3), (14, 32, 4)):
        cv.fill_rect(sx, sy, 3, 2, cv.c("stone", si))
        cv.set_px(sx, sy - 1, cv.c("stone", 0))
    # Heavy steel bands & rivets strapping counterweight hopper
    cv.hline(5, 17, 35, cv.c("steel", 4))
    cv.hline(5, 17, 39, cv.c("steel", 3))
    for rx in (6, 11, 16):
        cv.vline(rx, 34, 42, cv.c("steel", 2))
        cv.set_px(rx, 35, cv.c("steel", 6))
        cv.set_px(rx, 39, cv.c("steel", 5))
    cv.fill_poly([(6, 43), (16, 43), (14, 46), (8, 46)], cv.c("darkwood", 2))
    cv.hline(8, 14, 46, cv.c("darkwood", 0))

    # Long tapered oak throwing arm sweeping from (8, 28) through axle (23, 21) to tip (42, 5)!
    draw_outlined_beam(cv, 8, 28, 25, 20, "cedar", 5)
    draw_outlined_beam(cv, 24, 20, 42, 5, "cedar", 3)
    for bx, by in ((13, 26), (29, 16), (35, 11), (40, 6)):
        cv.fill_rect(bx - 1, by - 1, 3, 3, cv.c("steel", 4))
        cv.set_px(bx - 1, by - 1, cv.c("steel", 6))
        cv.set_px(bx + 1, by + 1, cv.c("steel", 0))
    cv.set_px(43, 4, cv.c("steel", 5))
    cv.set_px(44, 5, cv.c("steel", 0))

    # Taut hemp sling ropes with dark rope contour down to boulder pouch at (36, 49)
    cv.line(43, 6, 38, 48, cv.c("straw", 0))
    cv.line(42, 6, 37, 48, cv.c("straw", 5))
    cv.line(41, 6, 34, 48, cv.c("straw", 0))
    cv.line(41, 7, 35, 48, cv.c("straw", 4))

    # Round stone boulder cradled in leather sling pouch in trough
    cv.fill_ellipse(36, 49, 4.2, 3.8, cv.c("stone", 0))
    cv.fill_ellipse(36, 49, 3.2, 2.8, cv.c("stone", 4))
    cv.fill_ellipse(35, 48, 1.8, 1.4, cv.c("stone", 6))
    cv.hline(33, 39, 51, cv.c("cha", 3))
    cv.hline(34, 38, 52, cv.c("cha", 0))

    # Front A-frame oak trestle legs (shifted slightly right so counterweight hopper is fully visible!)
    draw_outlined_beam(cv, 13, 54, 22, 22, "wood", 4)
    draw_outlined_beam(cv, 33, 54, 24, 22, "wood", 4)
    draw_outlined_beam(cv, 16, 46, 22, 49, "wood", 2)
    draw_outlined_beam(cv, 30, 46, 24, 49, "wood", 2)
    cv.box34(17, 37, 13, 2, 3, "wood", seed=61)

    # Massive steel axle hub & bearing cap at apex
    cv.box34(20, 19, 7, 3, 4, "steel", grain="metal", seed=77)
    cv.set_px(23, 22, cv.c("yellow", 4))

    # Rear windlass winch at right end of sill
    cv.cylinder34(40, 46, 3, 2, 5, "cedar", rim_ramp="steel", seed=88)
    cv.line(42, 44, 45, 49, cv.c("steel", 5))
    cv.line(45, 44, 42, 49, cv.c("steel", 4))
    return cv


# ---------------------------------------------------------------------------
# 3. bd-v8-out-guard-sentry-watchbox (2x3 = 32x48)
# ---------------------------------------------------------------------------
def make_guard_sentry_watchbox(ramps: dict) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.rect_shadow(4, 37, 24, 9)

    # Stepped dressed stone plinth
    cv.box34(4, 36, 23, 4, 5, "stone", grain="stone", seed=14)
    add_moss_tuft(cv, 6, 43, 2)

    # Sentry booth walls painted in vertical royal blue & crisp white stripes
    cv.fill_rect(6, 14, 18, 24, cv.c("navy", 0))
    for y in range(15, 38):
        for x in range(7, 23):
            stripe = ((x - 7) // 3) % 2
            shade = 1 if x >= 19 else 0
            if stripe == 0:
                col = cv.c("blue", max(1, 4 - shade - (1 if y > 32 else 0)))
            else:
                col = cv.c("coolwhite", max(1, 5 - shade - (1 if y > 32 else 0)))
            cv.set_px(x, y, col)
    cv.vline(6, 14, 38, cv.c("navy", 0))
    cv.vline(23, 14, 38, cv.c("navy", 0))
    cv.hline(6, 23, 38, cv.c("wood", 0))
    cv.hline(7, 22, 37, cv.c("wood", 2))

    # Arched open sentry doorway niche
    for y in range(19, 38):
        for x in range(10, 20):
            if y == 19 and (x <= 11 or x >= 18):
                continue
            if y == 20 and (x == 10 or x == 19):
                continue
            if y >= 35:
                cv.set_px(x, y, cv.c("wood", 3 if x < 15 else 2))
            elif x <= 11:
                cv.set_px(x, y, cv.c("darkwood", 2))
            else:
                cv.set_px(x, y, cv.c("ink", 0))
    cv.vline(10, 21, 37, cv.c("wood", 4))
    cv.vline(19, 21, 37, cv.c("wood", 2))
    cv.hline(12, 17, 18, cv.c("wood", 5))
    cv.set_px(11, 19, cv.c("wood", 4))
    cv.set_px(18, 19, cv.c("wood", 3))

    # 3/4 Peaked striped pavilion roof (x=4..25, y=4..15)
    for ry in range(5, 15):
        half_w = 1 + ((ry - 5) * 10) // 9
        lx = 14 - half_w
        rx = 15 + half_w
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                cv.set_px(x, ry, cv.c("navy", 0))
            else:
                stripe = ((x - lx) // 3) % 2
                right_dim = 1 if x > 15 else 0
                if stripe == 0:
                    cv.set_px(x, ry, cv.c("blue", 5 - right_dim))
                else:
                    cv.set_px(x, ry, cv.c("white", 6 - right_dim))
    for x in range(4, 26):
        stripe = ((x - 4) // 3) % 2
        cv.set_px(x, 15, cv.c("blue" if stripe == 0 else "coolwhite", 3))
        cv.set_px(x, 16, cv.c("navy", 0))
    # Golden spire finial on roof peak
    cv.vline(14, 2, 5, cv.c("yellow", 5))
    cv.vline(15, 2, 5, cv.c("yellow", 3))
    cv.set_px(14, 1, cv.c("yellow", 0))

    # Warm hanging iron lantern on left eave bracket
    cv.hline(2, 6, 16, cv.c("kuro", 1))
    cv.set_px(3, 17, cv.c("kuro", 2))
    cv.fill_rect(1, 18, 5, 6, cv.c("kuro", 0))
    cv.fill_rect(2, 19, 3, 4, cv.c("orange", 4))
    cv.fill_rect(2, 20, 2, 2, cv.c("yellow", 5))
    cv.hline(1, 5, 18, cv.c("steel", 3))
    cv.set_px(3, 24, cv.c("kuro", 0))

    # Propped gleaming steel halberd cleanly framed inside x=24..30
    cv.vline(25, 12, 43, cv.c("cedar", 4))
    cv.vline(26, 12, 43, cv.c("wood", 0))
    # Top spear spike
    cv.vline(25, 4, 12, cv.c("coolwhite", 5))
    cv.vline(26, 5, 12, cv.c("steel", 1))
    cv.set_px(25, 3, cv.c("steel", 0))
    # Crescent halberd axe blade (x=26..30, y=8..16) with crisp steel[0] contour
    blade_pts = [(26, 8), (29, 7), (30, 11), (29, 15), (26, 14)]
    cv.fill_poly(blade_pts, cv.c("steel", 0))
    cv.fill_poly([(26, 9), (29, 8), (29, 14), (26, 13)], cv.c("steel", 5))
    cv.vline(29, 8, 13, cv.c("coolwhite", 5))
    cv.set_px(23, 11, cv.c("steel", 0))
    cv.set_px(24, 11, cv.c("steel", 5))
    # Crimson tassel below halberd head
    cv.fill_rect(24, 15, 2, 3, cv.c("red", 4))
    cv.set_px(23, 16, cv.c("red", 0))

    # Royal lion heater shield leaning against right post
    sh_pts = [(17, 28), (24, 28), (24, 35), (21, 40), (20, 40), (17, 35)]
    cv.fill_poly(sh_pts, cv.c("steel", 0))
    sh_in = [(18, 29), (23, 29), (23, 35), (21, 39), (20, 39), (18, 35)]
    cv.fill_poly(sh_in, cv.c("blue", 3))
    cv.hline(18, 23, 28, cv.c("steel", 5))
    cv.vline(17, 29, 34, cv.c("steel", 5))
    for gx, gy in ((20, 31), (21, 31), (19, 32), (20, 32), (21, 33), (20, 34), (22, 34), (20, 36)):
        cv.set_px(gx, gy, cv.c("yellow", 5 if gx <= 20 else 3))
    return cv


# ---------------------------------------------------------------------------
# 4. bd-v8-out-training-straw-dummy-pair (2x2 = 32x32)
# ---------------------------------------------------------------------------
def make_training_straw_dummy_pair(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16, 26, 13, 4.5)

    # Scuffed wooden plank cross-base & secondary dummy post pad
    cv.box34(4, 23, 16, 3, 3, "wood", seed=3)
    cv.box34(9, 21, 6, 5, 3, "darkwood", seed=7)
    cv.box34(19, 22, 10, 3, 3, "wood", seed=11)
    for sx, sy in ((6, 25), (7, 24), (17, 26), (21, 24), (26, 25)):
        cv.set_px(sx, sy, cv.c("straw", 4))

    # Secondary smaller straw strike post on right (cx=24, y=8..23)
    cv.vline(24, 8, 23, cv.c("darkwood", 3))
    cv.vline(25, 8, 23, cv.c("wood", 0))
    cv.cylinder34(24, 11, 3, 2, 8, "straw", seed=29)
    cv.hline(21, 27, 14, cv.c("red", 3))
    cv.hline(21, 27, 15, cv.c("red", 2))
    cv.set_px(21, 14, cv.c("straw", 0))
    cv.set_px(27, 14, cv.c("straw", 0))
    cv.hline(22, 26, 18, cv.c("cha", 2))

    # Primary dummy central timber post & horizontal cross-arms
    cv.fill_rect(11, 8, 3, 16, cv.c("wood", 3))
    cv.vline(11, 8, 23, cv.c("wood", 5))
    cv.vline(13, 8, 23, cv.c("wood", 0))
    cv.box34(4, 11, 17, 2, 2, "cedar", seed=15)

    # Bound straw torso cylinder
    cv.cylinder34(12, 10, 5, 2, 9, "straw", seed=43)
    cv.line(8, 12, 16, 17, cv.c("cha", 2))
    cv.line(16, 12, 8, 17, cv.c("cha", 2))
    cv.hline(8, 16, 16, cv.c("darkwood", 2))
    cv.set_px(12, 16, cv.c("yellow", 4))
    cv.set_px(17, 11, cv.c("straw", 5))
    cv.set_px(18, 10, cv.c("straw", 4))

    # Dented iron kettle helm on top of primary dummy
    cv.fill_ellipse(12, 8, 6, 2, cv.c("steel", 0))
    cv.fill_ellipse(12, 7.5, 5.2, 1.4, cv.c("steel", 4))
    cv.hline(8, 13, 7, cv.c("steel", 6))
    cv.fill_ellipse(12, 5, 4.2, 3.2, cv.c("steel", 0))
    cv.fill_ellipse(12, 5, 3.3, 2.4, cv.c("steel", 4))
    cv.set_px(10, 3, cv.c("coolwhite", 5))
    cv.set_px(11, 3, cv.c("steel", 6))
    cv.set_px(14, 4, cv.c("steel", 1))
    cv.set_px(13, 5, cv.c("steel", 2))

    # Round wooden buckler shield with crisp dark iron rim & gleaming steel boss
    cv.fill_ellipse(6, 15, 4.2, 4.6, cv.c("steel", 0))
    cv.fill_ellipse(6, 15, 3.3, 3.7, cv.c("steel", 4))
    cv.fill_ellipse(6, 15, 2.5, 2.9, cv.c("wood", 4))
    cv.set_px(4, 12, cv.c("steel", 6))
    cv.fill_rect(5, 14, 2, 2, cv.c("steel", 5))
    cv.set_px(5, 14, cv.c("coolwhite", 5))

    # Wooden practice sword propped on right arm
    cv.vline(19, 9, 19, cv.c("cedar", 5))
    cv.vline(20, 9, 19, cv.c("wood", 0))
    cv.hline(18, 21, 12, cv.c("darkwood", 3))
    return cv


# ---------------------------------------------------------------------------
# 5. bd-v8-out-archery-straw-target-stand (2x2 = 32x32)
# ---------------------------------------------------------------------------
def make_archery_straw_target_stand(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(15, 27, 13, 4)

    # Tripod legs
    draw_outlined_beam(cv, 14, 6, 18, 26, "darkwood", 2)
    draw_outlined_beam(cv, 13, 3, 5, 28, "wood", 3)
    draw_outlined_beam(cv, 13, 3, 21, 28, "wood", 3)
    cv.box34(6, 21, 15, 2, 2, "cedar", seed=23)

    # Thick 3/4 braided-straw target boss rim shifted up-left (cx=12, cy=13)
    cv.fill_ellipse(12, 13, 8.8, 8.8, cv.c("straw", 0))
    cv.fill_ellipse(12, 13, 7.8, 7.8, cv.c("straw", 4))
    for ang_deg in range(135, 315, 22):
        rad = math.radians(ang_deg)
        sx = int(round(12 + 7.2 * math.cos(rad)))
        sy = int(round(13 + 7.2 * math.sin(rad)))
        cv.set_px(sx, sy, cv.c("straw", 2))

    # Crisp concentric target face (white / blue / red / gold bullseye)
    cx, cy = 13.5, 14.0
    cv.fill_ellipse(cx, cy, 7.6, 7.6, cv.c("straw", 0))
    cv.fill_ellipse(cx, cy, 6.8, 6.8, cv.c("white", 6))
    cv.fill_ellipse(cx, cy, 5.3, 5.3, cv.c("blue", 4))
    cv.fill_ellipse(cx, cy, 3.7, 3.7, cv.c("red", 4))
    cv.fill_ellipse(cx, cy, 2.0, 2.0, cv.c("yellow", 4))
    cv.set_px(13, 14, cv.c("yellow", 5))
    cv.set_px(14, 14, cv.c("yellow", 5))

    # 3 Slender feathered arrows embedded cleanly in bullseye without obscuring rings!
    arrows = [
        (13, 14, 19, 10, "red"),
        (14, 15, 20, 13, "white"),
        (14, 13, 19, 8, "teal"),
    ]
    for tx, ty, fx, fy, framp in arrows:
        cv.set_px(tx, ty, cv.c("steel", 0))  # embedded arrowhead hole
        cv.line(tx + 1, ty, fx, fy, cv.c("cedar", 5))
        cv.set_px(fx, fy, cv.c(framp, 5))
        cv.set_px(fx + 1, fy, cv.c("wood", 0))
        cv.set_px(fx, fy - 1, cv.c(framp, 4))

    # Ground leather/wood arrow quiver beside right leg
    for ax, ay, fc in ((24, 11, "white"), (26, 10, "red"), (28, 12, "yellow"), (25, 12, "blue")):
        cv.vline(ax, ay, 18, cv.c("cedar", 4))
        cv.set_px(ax, ay, cv.c(fc, 5))
        cv.set_px(ax - 1, ay + 1, cv.c(fc, 3))
        cv.set_px(ax + 1, ay + 1, cv.c("wood", 0))
    cv.cylinder34(26, 17, 3, 2, 10, "cha", rim_ramp="yellow", seed=51)
    cv.hline(24, 28, 21, cv.c("yellow", 3))
    return cv


# ---------------------------------------------------------------------------
# 6. bd-v8-out-wooden-spike-barricade (3x2 = 48x32)
# ---------------------------------------------------------------------------
def make_wooden_spike_barricade(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(4, 21, 40, 8)

    # 5 Evenly spaced back-angled sharpened stakes (pointing up-right in 3/4)
    for bx in (9, 16, 23, 30, 37):
        draw_outlined_beam(cv, bx - 3, 25, bx + 4, 5, "darkwood", 3)
        cv.fill_poly([(bx + 2, 8), (bx + 5, 4), (bx + 5, 8)], cv.c("cream", 5))
        cv.line(bx + 2, 8, bx + 5, 4, cv.c("wood", 0))
        cv.line(bx + 5, 4, bx + 5, 8, cv.c("wood", 0))

    # Heavy horizontal central oak spine beam (x=5..42, y=14..19)
    cv.box34(5, 14, 38, 3, 3, "wood", seed=71)

    # 5 Evenly spaced front-angled sharpened stakes (pointing up-left in dramatic 3/4)
    for fx in (10, 17, 24, 31, 38):
        draw_outlined_beam(cv, fx + 4, 25, fx - 3, 4, "cedar", 3)
        cv.fill_poly([(fx - 4, 3), (fx - 1, 7), (fx - 4, 8)], cv.c("cream", 6))
        cv.line(fx - 4, 3, fx - 1, 7, cv.c("wood", 0))
        cv.line(fx - 4, 3, fx - 4, 8, cv.c("wood", 0))

    # Plump canvas sandbags stacked visibly along the front base anchoring the stakes!
    sandbags = [
        (7, 23, 9, 5, "cream"),
        (17, 23, 10, 5, "straw"),
        (28, 23, 10, 5, "cream"),
        (12, 20, 8, 4, "straw"),
        (23, 20, 8, 4, "cream"),
    ]
    for sx, sy, sw, sh, sr in sandbags:
        cv.fill_ellipse(sx + sw / 2, sy + sh / 2, sw / 2 + 0.6, sh / 2 + 0.6, cv.c(sr, 0))
        cv.fill_ellipse(sx + sw / 2, sy + sh / 2, sw / 2 - 0.3, sh / 2 - 0.3, cv.c(sr, 4))
        cv.hline(sx + 2, sx + sw - 3, sy + 1, cv.c(sr, 6 if sr == "cream" else 5))
        cv.hline(sx + 2, sx + sw - 2, sy + sh - 1, cv.c(sr, 2))
        cv.set_px(sx + sw // 2, sy + sh // 2, cv.c("cha", 2))

    # Heavy iron chains & steel collars binding the X-crossings
    for cx in (10, 17, 24, 31, 38):
        cv.fill_rect(cx - 1, 14, 3, 5, cv.c("steel", 0))
        cv.vline(cx, 14, 18, cv.c("steel", 5))
        cv.set_px(cx, 15, cv.c("coolwhite", 5))
    for seg_x in (10, 17, 24, 31):
        for dx in range(2, 6):
            cy = 16 + (1 if 2 < dx < 5 else 0)
            cv.set_px(seg_x + dx, cy, cv.c("steel", 5 if dx % 2 == 0 else 3))
            cv.set_px(seg_x + dx, cy + 1, cv.c("kuro", 0))
    return cv


# ---------------------------------------------------------------------------
# 7. bd-v8-out-portcullis-winch-frame (2x2 = 32x32)
# ---------------------------------------------------------------------------
def make_portcullis_winch_frame(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(2, 22, 25, 8)

    # Stone foundation pad with dark chain floor-slot in center
    cv.box34(2, 21, 23, 4, 4, "stone", grain="stone", seed=31)
    cv.fill_rect(10, 22, 6, 3, cv.c("kuro", 0))
    cv.set_px(4, 22, cv.c("steel", 5))
    cv.set_px(22, 22, cv.c("steel", 5))

    # Left oak A-cheek support upright (x=3..7, y=8..23)
    cv.box34(3, 8, 5, 3, 13, "wood", seed=17)
    cv.fill_rect(4, 11, 3, 2, cv.c("steel", 4))

    # Horizontal windlass barrel drum (x=8..18, y=9..18) tightly wound with steel chain
    cv.box34(8, 10, 11, 4, 5, "darkwood", seed=19)
    for cx in range(9, 18):
        link_hi = 6 if (cx % 2 == 0) else 4
        cv.vline(cx, 9, 18, cv.c("steel", 0))
        cv.vline(cx, 10, 17, cv.c("steel", link_hi if cx % 3 != 0 else 2))
        cv.set_px(cx, 11 + (cx % 2), cv.c("coolwhite", 5))
    # Vertical taut steel chain dropping into floor slot
    for cy in range(17, 25):
        cv.set_px(11, cy, cv.c("steel", 0))
        cv.set_px(14, cy, cv.c("steel", 0))
        cv.set_px(12, cy, cv.c("steel", 5 if cy % 2 == 0 else 2))
        cv.set_px(13, cy, cv.c("steel", 3 if cy % 2 == 0 else 5))

    # Right oak A-cheek upright (x=18..22, y=8..23)
    cv.box34(18, 8, 4, 3, 13, "wood", seed=23)

    # Cast-iron toothed ratchet gear & brass locking pawl (x=22..24, y=7..19)
    for gy in range(7, 20):
        tooth = (gy % 2 == 0)
        cv.set_px(22, gy, cv.c("steel", 5 if tooth else 2))
        cv.set_px(23, gy, cv.c("steel", 0 if not tooth else 3))
    cv.line(19, 7, 22, 9, cv.c("yellow", 4))
    cv.set_px(19, 7, cv.c("steel", 0))

    # Large spoked iron & cedar handwheel cleanly inside x=23..30 (cx=26, cy=13, rx=3, ry=6.5)
    cv.stroke_ellipse(26, 13, 3, 6.5, cv.c("steel", 0))
    cv.stroke_ellipse(25.5, 13, 2.2, 5.5, cv.c("steel", 5))
    cv.line(24, 9, 27, 17, cv.c("steel", 3))
    cv.line(24, 17, 27, 9, cv.c("steel", 3))
    cv.hline(23, 28, 13, cv.c("steel", 4))
    # Projecting wooden turn-handles with dark wood contours
    for hx, hy in ((26, 5), (29, 10), (29, 16), (26, 20)):
        cv.set_px(hx, hy, cv.c("cedar", 5))
        cv.set_px(hx + 1, hy, cv.c("wood", 0))
        cv.set_px(hx, hy + 1, cv.c("wood", 0))
    return cv


# ---------------------------------------------------------------------------
# 8. bd-v8-out-signal-beacon-brazier (2x3 = 32x48)
# ---------------------------------------------------------------------------
def make_signal_beacon_brazier(ramps: dict) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.rect_shadow(4, 38, 24, 8)

    # Stepped ashlar beacon tower plinth
    cv.box34(4, 38, 24, 3, 5, "stone", grain="stone", seed=81)
    add_moss_tuft(cv, 6, 44, 2)
    add_moss_tuft(cv, 25, 44, 2)
    cv.box34(6, 29, 20, 3, 7, "stone", grain="stone", seed=82)
    cv.box34(5, 26, 22, 3, 3, "concrete", grain="stone", seed=83)
    cv.hline(8, 23, 26, cv.c("cream", 5))

    # Wrought-iron flared cresset basket
    for lx in (9, 13, 18, 22):
        cv.vline(lx, 24, 27, cv.c("kuro", 1))
    for y in range(18, 25):
        shrink = (y - 18) // 3
        for x in range(8 + shrink, 24 - shrink):
            n = h2d(x, y, 91) % 5
            if n == 0:
                cv.set_px(x, y, cv.c("yellow", 4))
            elif n < 3:
                cv.set_px(x, y, cv.c("orange", 4 if y < 21 else 3))
            else:
                cv.set_px(x, y, cv.c("red", 3 if y < 22 else 2))

    # Stacked dark pitch-logs in basket mouth
    draw_outlined_beam(cv, 7, 19, 23, 16, "darkwood", 2)
    draw_outlined_beam(cv, 9, 16, 24, 19, "wood", 2)
    for gx, gy in ((12, 17), (15, 18), (18, 17), (20, 18)):
        cv.set_px(gx, gy, cv.c("orange", 5))

    # Wrought-iron vertical cage ribs & hoops
    cv.hline(6, 25, 18, cv.c("kuro", 1))
    cv.hline(6, 25, 19, cv.c("steel", 3))
    cv.hline(8, 23, 24, cv.c("kuro", 0))
    for rx in (7, 10, 13, 16, 19, 22, 24):
        bot_x = rx + (1 if rx < 15 else (-1 if rx > 16 else 0))
        cv.line(rx, 17, bot_x, 24, cv.c("kuro", 0))
        if rx in (7, 13, 19):
            cv.set_px(rx, 17, cv.c("orange", 4))

    # Tall roaring signal fire with cohesive warm crimson-amber outer contour!
    cv.fill_poly([(16, 2), (6, 16), (25, 16)], cv.c("red", 2))
    cv.fill_poly([(10, 5), (6, 16), (16, 16)], cv.c("red", 3))
    cv.fill_poly([(21, 6), (15, 16), (25, 16)], cv.c("red", 3))
    cv.fill_poly([(16, 3), (8, 16), (23, 16)], cv.c("orange", 4))
    cv.fill_poly([(11, 7), (8, 16), (15, 16)], cv.c("orange", 5))
    cv.fill_poly([(20, 8), (16, 16), (22, 16)], cv.c("orange", 5))
    cv.fill_poly([(16, 6), (11, 16), (20, 16)], cv.c("yellow", 4))
    cv.fill_poly([(15, 9), (12, 16), (19, 16)], cv.c("yellow", 5))
    # Crisp 2-pixel rising ember wisps close to the crown
    for sx, sy in ((12, 2), (20, 3)):
        cv.set_px(sx, sy, cv.c("orange", 5))
        cv.set_px(sx, sy + 1, cv.c("red", 3))
    return cv


# ---------------------------------------------------------------------------
# 9. bd-v8-out-cannon-iron-battery (2x2 = 32x32)
# ---------------------------------------------------------------------------
def make_cannon_iron_battery(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(15, 25, 13, 5)

    # Sponge/ramrod resting along carriage foot
    cv.line(5, 27, 24, 25, cv.c("cedar", 4))
    cv.line(5, 28, 24, 26, cv.c("wood", 0))
    cv.fill_rect(3, 26, 4, 3, cv.c("cream", 0))
    cv.fill_rect(4, 26, 3, 2, cv.c("cream", 5))

    # Back carriage wheels
    for wx in (9, 19):
        cv.fill_ellipse(wx, 21, 2.5, 2.5, cv.c("kuro", 0))
        cv.fill_ellipse(wx, 21, 1.6, 1.6, cv.c("darkwood", 3))

    # Sleek tapered cast-bronze bombard barrel (breech (23, 15) -> muzzle (4, 8))
    barrel_poly = [(4, 5), (23, 11), (24, 18), (4, 12)]
    cv.fill_poly(barrel_poly, cv.c("yellow", 3))
    # Specular lit upper bronze band & warm shaded lower belly
    cv.fill_poly([(5, 6), (23, 12), (23, 14), (5, 8)], cv.c("yellow", 5))
    cv.fill_poly([(5, 8), (23, 14), (23, 16), (5, 10)], cv.c("orange", 4))
    cv.fill_poly([(5, 10), (23, 16), (23, 18), (5, 12)], cv.c("yellow", 1))
    # Continuous crisp dark bronze contours & reinforcing astragal rings
    cv.line(4, 5, 23, 11, cv.c("wood", 0))
    cv.line(4, 12, 23, 18, cv.c("wood", 0))
    cv.line(23, 11, 24, 17, cv.c("wood", 0))
    for rx, ry0, ry1 in ((10, 7, 13), (17, 9, 15)):
        cv.line(rx, ry0, rx - 1, ry1, cv.c("yellow", 5))
        cv.line(rx + 1, ry0, rx, ry1, cv.c("yellow", 2))
    # Bronze cascabel knob at breech
    cv.fill_ellipse(25, 15.5, 2.0, 2.0, cv.c("wood", 0))
    cv.set_px(25, 15, cv.c("yellow", 5))
    cv.set_px(25, 16, cv.c("orange", 4))

    # Flared bronze muzzle & hollow dark bore at (4, 8.5)
    cv.fill_ellipse(4, 8.5, 2.4, 3.6, cv.c("wood", 0))
    cv.fill_ellipse(4, 8.5, 1.8, 2.8, cv.c("yellow", 4))
    cv.set_px(4, 6, cv.c("yellow", 5))
    cv.fill_ellipse(4, 8.5, 1.1, 2.0, cv.c("ink", 0))

    # Foreground stepped heavy oak naval garrison carriage
    cv.box34(7, 13, 7, 2, 9, "wood", seed=61)
    cv.box34(13, 15, 5, 2, 7, "wood", seed=62)
    cv.box34(17, 17, 6, 2, 5, "wood", seed=63)
    cv.fill_rect(10, 12, 3, 3, cv.c("steel", 4))
    cv.set_px(11, 12, cv.c("coolwhite", 5))
    for rx, ry in ((9, 16), (9, 20), (15, 19), (20, 20)):
        cv.set_px(rx, ry, cv.c("steel", 5))

    # Foreground carriage truck wheels
    for wx in (9, 19):
        cv.fill_ellipse(wx, 23, 3.0, 3.0, cv.c("kuro", 0))
        cv.fill_ellipse(wx, 23, 2.0, 2.0, cv.c("cedar", 4))
        cv.set_px(wx, 23, cv.c("steel", 5))

    # Pyramid of cast-iron cannonballs at bottom-right
    balls = [(23, 27), (26, 27), (29, 27), (24, 24), (27, 24), (26, 21)]
    for bx, by in balls:
        cv.fill_ellipse(bx, by, 2.2, 2.2, cv.c("kuro", 0))
        cv.fill_ellipse(bx, by, 1.4, 1.4, cv.c("steel", 2))
        cv.set_px(bx - 1, by - 1, cv.c("steel", 5))
    return cv


# ---------------------------------------------------------------------------
# 10. bd-v8-out-knight-tournament-lance-rack (3x2 = 48x32)
# ---------------------------------------------------------------------------
def make_knight_tournament_lance_rack(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(4, 23, 40, 7)

    # Timber tournament rack frame
    cv.vline(7, 13, 26, cv.c("darkwood", 2))
    cv.vline(32, 13, 26, cv.c("darkwood", 2))
    cv.box34(4, 23, 32, 3, 3, "wood", seed=91)
    cv.box34(5, 12, 3, 2, 13, "wood", seed=92)
    cv.box34(32, 12, 3, 2, 13, "wood", seed=93)
    cv.box34(5, 13, 30, 2, 2, "cedar", seed=94)
    for vx in range(8, 32):
        col = cv.c("red", 4) if ((vx // 2) % 2 == 0) else cv.c("yellow", 4)
        cv.set_px(vx, 16, col)
        if vx % 2 == 0:
            cv.set_px(vx, 17, cv.c("red", 2))

    # 4 Spiral-painted tournament jousting lances
    lances = [
        (11, "red", "white", "red"),
        (17, "blue", "yellow", "blue"),
        (23, "red", "white", "yellow"),
        (28, "blue", "yellow", "blue"),
    ]
    for lx, c_a, c_b, pen_c in lances:
        cv.set_px(lx, 1, cv.c("steel", 5))
        cv.hline(lx - 1, lx + 1, 2, cv.c("steel", 4))
        cv.set_px(lx - 1, 1, cv.c("steel", 0))
        cv.set_px(lx + 1, 1, cv.c("steel", 0))

        # Fluttering forked pennant with crisp dark outline
        for px_off in range(1, 5):
            py = 3 + (px_off // 2)
            cv.set_px(lx + px_off, py - 1, cv.c(pen_c, 0))
            cv.set_px(lx + px_off, py, cv.c(pen_c, 5 if px_off < 3 else 4))
            cv.set_px(lx + px_off, py + 1, cv.c(pen_c, 3 if px_off != 4 else 0))
        cv.set_px(lx + 4, 4, TRANSPARENT)

        for sy in range(3, 19):
            stripe_ramp = c_a if ((sy + lx) // 2) % 2 == 0 else c_b
            hi = 5 if c_b == "white" and stripe_ramp == "white" else 4
            cv.set_px(lx - 1, sy, cv.c("wood", 0))
            cv.set_px(lx, sy, cv.c(stripe_ramp, hi))
            if sy >= 10:
                cv.set_px(lx + 1, sy, cv.c(stripe_ramp, max(2, hi - 2)))
                cv.set_px(lx + 2, sy, cv.c("wood", 0))
            else:
                cv.set_px(lx + 1, sy, cv.c("wood", 0))

        cv.fill_poly([(lx, 17), (lx - 2, 20), (lx + 3, 20)], cv.c("steel" if lx % 2 == 1 else "yellow", 4))
        cv.hline(lx - 2, lx + 3, 21, cv.c("steel", 0))
        cv.set_px(lx - 1, 19, cv.c("coolwhite", 5))
        cv.vline(lx, 22, 24, cv.c("cedar", 4))
        cv.vline(lx + 1, 22, 24, cv.c("wood", 2))

    # Right tournament gear pedestal + shield + plumed tilting helm
    cv.box34(35, 19, 9, 3, 6, "wood", seed=99)
    cv.fill_ellipse(40, 24, 3.8, 4.2, cv.c("navy", 0))
    cv.fill_ellipse(40, 24, 2.8, 3.2, cv.c("blue", 4))
    cv.hline(38, 42, 24, cv.c("yellow", 4))
    cv.vline(40, 22, 26, cv.c("yellow", 5))

    # Gleaming steel tilting helm
    cv.fill_poly([(39, 10), (36, 14), (36, 19), (43, 19), (43, 14)], cv.c("steel", 0))
    cv.fill_poly([(39, 11), (37, 14), (37, 18), (42, 18), (42, 14)], cv.c("steel", 4))
    cv.hline(37, 41, 14, cv.c("ink", 0))
    cv.vline(38, 12, 17, cv.c("coolwhite", 5))
    cv.set_px(41, 16, cv.c("yellow", 4))

    # Outlined lush red & white feather plume cascading from helm crown
    cv.fill_ellipse(41, 8, 3.8, 2.8, cv.c("red", 0))
    cv.fill_ellipse(41, 8, 2.8, 1.9, cv.c("red", 4))
    cv.fill_ellipse(39, 6, 2.8, 2.0, cv.c("coolwhite", 0))
    cv.fill_ellipse(39, 6, 1.9, 1.2, cv.c("white", 6))
    cv.set_px(43, 9, cv.c("red", 3))
    cv.set_px(44, 10, cv.c("red", 0))
    return cv


# ---------------------------------------------------------------------------
# 11. bd-v8-out-waypoint-azure-runestone (2x3 = 32x48)
# ---------------------------------------------------------------------------
def make_waypoint_azure_runestone(ramps: dict) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(16, 40, 14, 6)

    # Stepped circular ancient stone waypoint pad
    cv.cylinder34(16, 37, 13, 5, 4, "flagstone", seed=101)
    cv.cylinder34(16, 34, 10, 4, 3, "stone", seed=102)
    cv.stroke_ellipse(16, 34, 8, 3, cv.c("glass", 4))
    for rx, ry in ((8, 34), (24, 34), (16, 31), (16, 37)):
        cv.set_px(rx, ry, cv.c("glass", 6))
    cv.line(6, 39, 4, 41, cv.c("flagstone", 0))
    cv.line(26, 39, 28, 41, cv.c("flagstone", 0))
    add_moss_tuft(cv, 6, 38, 3)
    add_moss_tuft(cv, 25, 39, 2)
    add_moss_tuft(cv, 11, 42, 2)

    # Tall smooth-contoured faceted ancient stone monolith
    mono_pts = [(15, 3), (18, 4), (22, 10), (22, 34), (10, 34), (10, 9)]
    cv.fill_poly(mono_pts, cv.c("stone", 0))
    cv.vline(10, 9, 34, cv.c("stone", 0))
    cv.vline(22, 10, 34, cv.c("stone", 0))
    cv.fill_poly([(15, 4), (17, 5), (15, 11), (11, 9)], cv.c("stone", 6))
    cv.fill_poly([(17, 5), (21, 10), (19, 12), (15, 11)], cv.c("stone", 4))
    for y in range(10, 34):
        for x in range(11, 20):
            base_idx = 4 if (y < 18 and x < 16) else (3 if y < 27 else 2)
            if (h2d(x, y, 105) % 9 == 0) and base_idx < 5:
                base_idx += 1
            cv.set_px(x, y, cv.c("stone", base_idx))
    for y in range(11, 34):
        cv.set_px(20, y, cv.c("stone", 2 if y <= 22 else 1))
        cv.set_px(21, y, cv.c("stone", 1))
    add_moss_tuft(cv, 11, 33, 3)
    add_moss_tuft(cv, 20, 33, 2)

    # Radiant cyan-blue geometric arcane waypoint sigil (ZERO letters!)
    sigil_halo = [
        (15, 11), (15, 12), (13, 14), (17, 14), (12, 16), (18, 16),
        (13, 18), (17, 18), (15, 20), (15, 21), (15, 22), (15, 23),
        (13, 24), (17, 24), (12, 26), (18, 26), (14, 28), (16, 28), (15, 30),
    ]
    for sx, sy in sigil_halo:
        cv.set_px(sx - 1, sy, cv.c("blue", 2))
        cv.set_px(sx + 1, sy, cv.c("blue", 2))
    cv.line(15, 12, 12, 16, cv.c("glass", 5))
    cv.line(15, 12, 18, 16, cv.c("glass", 5))
    cv.line(12, 16, 15, 20, cv.c("glass", 5))
    cv.line(18, 16, 15, 20, cv.c("glass", 5))
    cv.vline(15, 13, 29, cv.c("glass", 6))
    cv.set_px(15, 16, cv.c("coolwhite", 5))
    cv.set_px(14, 16, cv.c("glass", 6))
    cv.set_px(16, 16, cv.c("glass", 6))
    cv.line(15, 23, 12, 26, cv.c("glass", 5))
    cv.line(15, 23, 18, 26, cv.c("glass", 5))
    cv.line(13, 28, 15, 30, cv.c("teal", 4))
    cv.line(17, 28, 15, 30, cv.c("teal", 4))

    # 3 Outlined floating cyan mana motes
    for mx, my in ((6, 24), (25, 18), (7, 13)):
        cv.fill_rect(mx - 1, my, 3, 2, cv.c("blue", 1))
        cv.set_px(mx, my - 1, cv.c("blue", 2))
        cv.set_px(mx, my, cv.c("glass", 6))
        cv.set_px(mx, my + 1, cv.c("glass", 4))
    return cv


# ---------------------------------------------------------------------------
# 12. bd-v8-out-wayside-traveler-shrine (2x3 = 32x48)
# ---------------------------------------------------------------------------
def make_wayside_traveler_shrine(ramps: dict) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.rect_shadow(5, 38, 22, 8)

    # Moss-touched stepped rough stone base
    cv.box34(4, 39, 24, 3, 4, "flagstone", grain="stone", seed=111)
    cv.box34(6, 32, 20, 4, 6, "stone", grain="stone", seed=112)
    add_moss_tuft(cv, 6, 43, 2)
    add_moss_tuft(cv, 24, 38, 3)
    add_moss_tuft(cv, 8, 33, 2)

    # Stone shrine body & side pillars
    cv.box34(7, 14, 18, 3, 16, "stone", grain="stone", seed=113)

    # Deep arched shrine niche
    for y in range(17, 32):
        for x in range(10, 22):
            if y == 17 and (x <= 11 or x >= 20):
                continue
            if y == 18 and (x == 10 or x == 21):
                continue
            dist = math.hypot(x - 13, y - 26)
            if dist < 4.5:
                cv.set_px(x, y, cv.c("stone", 3))
            elif dist < 7.5:
                cv.set_px(x, y, cv.c("stone", 1))
            else:
                cv.set_px(x, y, cv.c("ink", 1))

    # Small golden guardian relief statue
    cv.fill_ellipse(17, 22, 2.2, 2.2, cv.c("yellow", 3))
    cv.set_px(17, 22, cv.c("yellow", 5))
    cv.fill_poly([(17, 23), (15, 29), (19, 29)], cv.c("yellow", 4))
    cv.vline(16, 24, 29, cv.c("yellow", 5))
    cv.vline(18, 25, 29, cv.c("yellow", 2))
    cv.hline(15, 19, 30, cv.c("yellow", 1))

    # Lit cream wax candle
    cv.fill_rect(12, 27, 2, 4, cv.c("cream", 5))
    cv.set_px(13, 29, cv.c("cream", 3))
    cv.set_px(12, 25, cv.c("orange", 4))
    cv.set_px(12, 26, cv.c("yellow", 5))
    cv.set_px(13, 26, cv.c("orange", 3))

    # Overhanging 3/4 gabled stone roof with solid eave contours
    roof_pts = [(15, 5), (16, 5), (27, 14), (27, 16), (4, 16), (4, 14)]
    cv.fill_poly(roof_pts, cv.c("flagstone", 0))
    for ry in range(6, 15):
        half_w = 2 + ((ry - 6) * 10) // 8
        lx, rx = 16 - half_w, 15 + half_w
        for x in range(lx + 1, rx):
            if x < 16:
                cv.set_px(x, ry, cv.c("stone", 5 if (ry % 3 != 0) else 4))
            else:
                cv.set_px(x, ry, cv.c("stone", 4 if (ry % 3 != 0) else 2))
    cv.line(15, 9, 5, 15, cv.c("stone", 6))
    cv.line(16, 9, 26, 15, cv.c("stone", 4))
    cv.line(15, 10, 6, 16, cv.c("stone", 0))
    cv.line(16, 10, 25, 16, cv.c("stone", 0))
    # Carved stone finial on ridge peak
    cv.fill_rect(15, 3, 2, 3, cv.c("stone", 5))
    cv.set_px(15, 2, cv.c("stone", 0))
    cv.set_px(16, 2, cv.c("stone", 0))
    add_moss_tuft(cv, 10, 11, 3)
    add_moss_tuft(cv, 21, 13, 2)

    # Wildflower offerings
    add_flower(cv, 9, 32, "pink")
    add_flower(cv, 21, 32, "blue")
    add_flower(cv, 23, 33, "white")
    return cv


# ---------------------------------------------------------------------------
# 13. bd-v8-out-ancient-elven-moon-arch (3x3 = 48x48, mode="arch")
# ---------------------------------------------------------------------------
def make_ancient_elven_moon_arch(ramps: dict) -> Canvas:
    cv = Canvas(3, 3, ramps)
    # Separate grounded shadows strictly under left & right pillar bases
    cv.rect_shadow(3, 40, 11, 6)
    cv.rect_shadow(34, 40, 11, 6)

    # Left & right sculpted pale silver-white stone plinths
    cv.box34(4, 38, 10, 3, 5, "coolwhite", grain="stone", seed=131)
    cv.box34(34, 38, 10, 3, 5, "coolwhite", grain="stone", seed=132)

    # Graceful fluted pale silver-white pillars (left x=6..12, right x=35..41)
    for px0 in (6, 35):
        for y in range(17, 39):
            cv.set_px(px0, y, cv.c("tile", 1))
            cv.set_px(px0 + 6, y, cv.c("tile", 1))
            cv.set_px(px0 + 1, y, cv.c("white", 6))
            cv.set_px(px0 + 2, y, cv.c("coolwhite", 4))
            cv.set_px(px0 + 3, y, cv.c("white", 5))
            cv.set_px(px0 + 4, y, cv.c("coolwhite", 3))
            cv.set_px(px0 + 5, y, cv.c("coolwhite", 2))
        cv.box34(px0 - 1, 15, 9, 2, 2, "coolwhite", grain="stone", seed=px0)
        cv.hline(px0, px0 + 6, 17, cv.c("yellow", 4))

    # Sweeping pointed elven silver-white stone arch (central passage x=13..34, y=18..47 open!)
    for x in range(5, 43):
        dx = abs(x - 23.5)
        y_top = int(round(5.0 + (dx / 18.5) ** 1.75 * 10.5))
        if dx <= 11.5:
            y_bot = int(round(12.0 + (dx / 11.5) ** 2.1 * 8.0))
        else:
            y_bot = 17
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                cv.set_px(x, y, cv.c("tile", 1))  # crisp dark silver-slate upper contour
            elif y <= y_top + 2:
                cv.set_px(x, y, cv.c("white", 6 if x < 26 else 5))
            elif y == y_top + 3:
                cv.set_px(x, y, cv.c("yellow", 4 if x < 28 else 3))
            elif y == y_bot:
                cv.set_px(x, y, cv.c("tile", 1))
            elif y == y_bot - 1:
                cv.set_px(x, y, cv.c("coolwhite", 2))
            else:
                cv.set_px(x, y, cv.c("coolwhite", 4 if x < 24 else 3))
    cv.vline(5, 15, 17, cv.c("tile", 1))
    cv.vline(42, 15, 17, cv.c("tile", 1))

    # Crown keystone cradle + deep navy gem socket + glowing cyan crescent moon gem!
    cv.fill_poly([(23, 1), (24, 1), (29, 7), (24, 13), (23, 13), (18, 7)], cv.c("tile", 1))
    cv.fill_poly([(23, 2), (24, 2), (28, 7), (24, 12), (23, 12), (19, 7)], cv.c("white", 5))
    # Deep dark sapphire-slate gem socket so the cyan crescent moon pops vividly!
    cv.fill_poly([(23, 3), (24, 3), (27, 7), (24, 11), (23, 11), (20, 7)], cv.c("glass", 1))
    crescent_px = [
        (24, 4, 6), (23, 4, 5),
        (22, 5, 6), (23, 5, 5),
        (21, 6, 6), (22, 6, 5),
        (21, 7, 6), (22, 7, 5),
        (21, 8, 6), (22, 8, 4),
        (22, 9, 5), (23, 9, 4),
        (23, 10, 5), (24, 10, 6), (25, 9, 5),
    ]
    for gx, gy, gi in crescent_px:
        cv.set_px(gx, gy, cv.c("glass", gi))
    cv.set_px(22, 6, cv.c("coolwhite", 5))

    # Cohesive clustered emerald ivy vines wrapping left pillar & right arch shoulder
    vine_pts_left = [
        (6, 41), (7, 39), (8, 37), (10, 35), (11, 33), (10, 30),
        (8, 28), (7, 25), (8, 22), (10, 19), (12, 16), (14, 13), (17, 11),
    ]
    for i in range(len(vine_pts_left) - 1):
        x0, y0 = vine_pts_left[i]
        x1, y1 = vine_pts_left[i + 1]
        cv.line(x0, y0, x1, y1, cv.c("foliage", 1))
        cv.set_px(x0, y0 - 1, cv.c("foliage", 5 if i % 2 == 0 else 4))
        cv.set_px(x0 + 1, y0, cv.c("foliage", 3))
    # Cohesive leaf clusters on right arch shoulder & upper right pillar (x=31..41, y=10..27)
    leaf_clusters = [(32, 11, 2), (35, 13, 3), (38, 15, 3), (39, 19, 2), (38, 23, 2)]
    for lcx, lcy, r in leaf_clusters:
        cv.fill_ellipse(lcx, lcy, r + 0.5, r, cv.c("foliage", 1))
        cv.fill_ellipse(lcx - 0.4, lcy - 0.4, max(1.0, r - 0.3), max(1.0, r - 0.5), cv.c("foliage", 4))
        cv.set_px(lcx - 1, lcy - 1, cv.c("foliage", 6))
    cv.set_px(9, 27, cv.c("pink", 5))
    cv.set_px(13, 14, cv.c("white", 6))
    cv.set_px(36, 14, cv.c("pink", 5))
    return cv


# ---------------------------------------------------------------------------
# 14. bd-v8-out-mossy-sword-memorial (2x2 = 32x32)
# ---------------------------------------------------------------------------
def make_mossy_sword_memorial(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16, 26, 13, 4.5)

    # Cairn of rounded river stones piled in 3/4 mound
    stones = [
        (8, 25, 4.0, 2.5, "flagstone"),
        (15, 26, 4.5, 2.6, "stone"),
        (23, 25, 4.0, 2.5, "flagstone"),
        (6, 23, 3.0, 2.0, "stone"),
        (26, 23, 2.8, 2.0, "stone"),
        (11, 22, 3.8, 2.4, "stone"),
        (19, 22, 4.0, 2.4, "concrete"),
        (15, 23, 3.5, 2.2, "flagstone"),
        (13, 19, 3.5, 2.2, "stone"),
        (18, 19, 3.2, 2.2, "flagstone"),
        (15, 17, 3.2, 2.0, "stone"),
    ]
    for sx, sy, rx, ry, sr in stones:
        cv.fill_ellipse(sx, sy, rx + 0.7, ry + 0.7, cv.c(sr, 0))
        cv.fill_ellipse(sx, sy, rx, ry, cv.c(sr, 3))
        cv.fill_ellipse(sx - 0.7, sy - 0.5, max(1.0, rx - 1.2), max(0.8, ry - 0.9), cv.c(sr, 5))

    add_moss_tuft(cv, 10, 21, 3)
    add_moss_tuft(cv, 14, 25, 2)
    add_moss_tuft(cv, 22, 24, 3)

    # Tattered royal crimson cape draped from crossguard down right side of cairn
    cape_pts = [(16, 8), (19, 8), (23, 15), (24, 21), (21, 23), (18, 20), (16, 14)]
    cv.fill_poly(cape_pts, cv.c("red", 0))
    cape_in = [(17, 9), (18, 9), (22, 15), (23, 20), (21, 22), (18, 19), (17, 13)]
    cv.fill_poly(cape_in, cv.c("red", 3))
    cv.line(17, 9, 21, 18, cv.c("red", 4))
    cv.line(18, 10, 22, 16, cv.c("red", 5))
    cv.set_px(22, 21, TRANSPARENT)

    # Weathered knight's broadsword driven into cairn crest
    cv.vline(13, 8, 17, cv.c("steel", 0))
    cv.vline(14, 8, 17, cv.c("coolwhite", 5))
    cv.vline(15, 8, 17, cv.c("steel", 3))
    cv.vline(16, 8, 17, cv.c("steel", 0))
    cv.set_px(13, 12, cv.c("steel", 3))  # battle nick on blade edge
    cv.hline(12, 17, 17, cv.c("stone", 0))
    # Cruciform crossguard
    cv.hline(9, 20, 6, cv.c("steel", 0))
    cv.hline(9, 20, 8, cv.c("steel", 0))
    cv.set_px(9, 7, cv.c("steel", 0))
    cv.set_px(20, 7, cv.c("steel", 0))
    cv.hline(10, 19, 7, cv.c("yellow", 4))
    cv.set_px(10, 7, cv.c("yellow", 5))
    # Grip & golden wheel pommel
    cv.fill_rect(14, 3, 2, 3, cv.c("darkwood", 3))
    cv.vline(13, 3, 5, cv.c("darkwood", 0))
    cv.vline(16, 3, 5, cv.c("darkwood", 0))
    cv.fill_rect(13, 1, 4, 2, cv.c("yellow", 0))
    cv.fill_rect(14, 1, 2, 2, cv.c("yellow", 5))

    # White mourning lilies at foot of cairn
    add_flower(cv, 7, 25, "white")
    add_flower(cv, 10, 27, "white")
    add_flower(cv, 24, 26, "white")
    return cv


# ---------------------------------------------------------------------------
# 15. bd-v8-out-stone-bridge-lantern-pillar (1x3 = 16x48)
# ---------------------------------------------------------------------------
def make_stone_bridge_lantern_pillar(ramps: dict) -> Canvas:
    cv = Canvas(1, 3, ramps)
    cv.rect_shadow(2, 41, 12, 5)

    # Molded square stone balustrade plinth at bottom
    cv.box34(2, 39, 12, 2, 4, "flagstone", grain="stone", seed=151)
    cv.box34(3, 34, 10, 2, 5, "stone", grain="stone", seed=152)
    add_moss_tuft(cv, 4, 43, 2)

    # Carved inverted-lotus base collar
    cv.hline(3, 12, 31, cv.c("stone", 5))
    for px in (4, 6, 9, 11):
        cv.set_px(px, 32, cv.c("stone", 6 if px < 8 else 4))
        cv.set_px(px, 33, cv.c("stone", 2))

    # Fluted stone pillar shaft
    cv.box34(4, 20, 8, 2, 10, "stone", grain="stone", seed=153)
    cv.vline(6, 22, 30, cv.c("stone", 5))
    cv.vline(8, 22, 30, cv.c("stone", 2))
    add_moss_tuft(cv, 10, 30, 1)

    # Upper sculpted lotus-petal table
    cv.fill_poly([(2, 17), (13, 17), (12, 20), (3, 20)], cv.c("stone", 0))
    cv.hline(3, 12, 17, cv.c("cream", 5))
    cv.hline(3, 12, 18, cv.c("stone", 5))
    for px in (4, 7, 10):
        cv.set_px(px, 19, cv.c("stone", 3))

    # Carved stone fire-chamber with glowing warm amber lattice window
    cv.fill_rect(3, 10, 10, 7, cv.c("stone", 0))
    cv.vline(4, 11, 16, cv.c("stone", 5))
    cv.vline(11, 11, 16, cv.c("stone", 3))
    cv.fill_rect(5, 11, 6, 6, cv.c("orange", 4))
    cv.fill_rect(6, 12, 4, 4, cv.c("yellow", 4))
    cv.fill_rect(7, 13, 2, 2, cv.c("yellow", 5))
    cv.vline(7, 11, 16, cv.c("stone", 2))
    cv.hline(5, 10, 14, cv.c("stone", 2))
    cv.set_px(7, 13, cv.c("yellow", 5))

    # Symmetrical curved lotus-petal pagoda stone cap (x=1..14, y=5..10)
    cap_pts = [(7, 5), (8, 5), (14, 9), (14, 10), (1, 10), (1, 9)]
    cv.fill_poly(cap_pts, cv.c("stone", 0))
    cv.fill_poly([(7, 6), (8, 6), (13, 9), (2, 9)], cv.c("stone", 5))
    cv.line(7, 6, 2, 9, cv.c("stone", 6))
    cv.line(8, 6, 13, 9, cv.c("stone", 3))
    # Symmetrical outlined upturned eave tips
    cv.set_px(1, 8, cv.c("stone", 0))
    cv.set_px(2, 8, cv.c("stone", 6))
    cv.set_px(14, 8, cv.c("stone", 0))
    cv.set_px(13, 8, cv.c("stone", 4))

    # Carved lotus-bud finial
    cv.fill_rect(6, 3, 4, 2, cv.c("stone", 0))
    cv.set_px(7, 2, cv.c("stone", 0))
    cv.set_px(8, 2, cv.c("stone", 0))
    cv.set_px(7, 3, cv.c("stone", 6))
    cv.set_px(8, 3, cv.c("stone", 4))
    cv.set_px(7, 4, cv.c("stone", 5))
    cv.set_px(8, 4, cv.c("stone", 3))
    return cv


# ---------------------------------------------------------------------------
# 16. bd-v8-out-royal-coat-arms-stele (2x3 = 32x48)
# ---------------------------------------------------------------------------
def make_royal_coat_arms_stele(ramps: dict) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.rect_shadow(4, 38, 24, 8)

    # Two-stepped dressed pale limestone monument plinth
    cv.box34(3, 40, 26, 2, 4, "stone", grain="stone", seed=161)
    cv.box34(5, 35, 22, 3, 5, "cream", grain="stone", seed=162)
    add_moss_tuft(cv, 5, 43, 2)
    add_moss_tuft(cv, 26, 43, 2)

    # Tall dressed pale limestone stele body with deep stone[0] outer contours
    cv.box34(6, 11, 20, 3, 22, "cream", grain="stone", seed=163)
    cv.vline(6, 11, 35, cv.c("stone", 0))
    cv.vline(25, 11, 35, cv.c("stone", 0))
    for y in range(13, 35):
        cv.set_px(7, y, cv.c("cream", 6))
        cv.set_px(8, y, cv.c("cream", 3))
        cv.set_px(23, y, cv.c("cream", 4))
        cv.set_px(24, y, cv.c("cream", 2))

    # Classical triangular pediment cap
    ped_pts = [(15, 3), (16, 3), (27, 10), (27, 12), (4, 12), (4, 10)]
    cv.fill_poly(ped_pts, cv.c("stone", 0))
    cv.fill_poly([(15, 4), (16, 4), (26, 10), (5, 10)], cv.c("cream", 5))
    cv.line(15, 4, 5, 10, cv.c("cream", 6))
    cv.fill_poly([(15, 6), (16, 6), (22, 10), (9, 10)], cv.c("cream", 3))
    cv.hline(5, 26, 11, cv.c("cream", 6))
    for ax, ay in ((4, 9), (27, 9), (15, 2), (16, 2)):
        cv.set_px(ax, ay, cv.c("yellow", 4))
        cv.set_px(ax, ay - 1, cv.c("stone", 0))

    # Recessed royal heraldic relief panel
    cv.fill_rect(9, 14, 14, 19, cv.c("navy", 1))
    cv.hline(9, 22, 14, cv.c("cream", 1))
    cv.vline(9, 14, 32, cv.c("cream", 1))
    cv.hline(9, 22, 32, cv.c("cream", 5))

    # Golden royal crown
    cv.hline(13, 18, 19, cv.c("yellow", 3))
    cv.hline(13, 18, 18, cv.c("yellow", 5))
    for cx in (13, 15, 16, 18):
        cv.set_px(cx, 16, cv.c("yellow", 5 if cx <= 16 else 4))
        cv.set_px(cx, 17, cv.c("yellow", 4))
    cv.set_px(15, 18, cv.c("red", 4))
    cv.set_px(16, 15, cv.c("yellow", 5))

    # Central miniature royal escutcheon shield
    cv.fill_rect(14, 21, 4, 5, cv.c("red", 4))
    cv.set_px(15, 26, cv.c("red", 3))
    cv.set_px(16, 26, cv.c("red", 3))
    cv.hline(14, 17, 21, cv.c("yellow", 5))
    cv.set_px(15, 23, cv.c("yellow", 5))
    cv.set_px(16, 23, cv.c("yellow", 4))

    # Twin golden rampant lions flanking the central shield
    lion_offsets = [
        (1, 0, 5), (2, 0, 4),
        (1, 1, 4), (2, 1, 5), (3, 1, 4),
        (1, 2, 5), (2, 2, 4),
        (1, 3, 4), (2, 3, 3), (3, 3, 4),
        (0, 2, 3), (0, 3, 4),
        (1, 4, 4), (2, 4, 3),
        (1, 5, 5), (2, 6, 4),
    ]
    for dx, dy, yi in lion_offsets:
        cv.set_px(10 + dx, 21 + dy, cv.c("yellow", yi))
        cv.set_px(21 - dx, 21 + dy, cv.c("yellow", max(2, yi - 1)))

    # Purely geometric carved border molding below (ZERO letters/numbers!)
    cv.hline(11, 20, 29, cv.c("yellow", 3))
    for dx in (11, 13, 15, 17, 19):
        cv.set_px(dx, 31, cv.c("cream", 4))
    return cv


# ---------------------------------------------------------------------------
# 17. bd-v8-out-quarry-stone-block-sled (2x2 = 32x32)
# ---------------------------------------------------------------------------
def make_quarry_stone_block_sled(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(4, 22, 25, 8)

    # Smooth twin heavy timber sled runners with curved front sled-noses on left
    cv.box34(6, 19, 22, 2, 2, "darkwood", seed=171)
    cv.fill_poly([(3, 17), (5, 17), (6, 20), (4, 21)], cv.c("darkwood", 3))
    cv.line(3, 17, 6, 20, cv.c("darkwood", 0))
    for px in (7, 12, 17, 22):
        cv.box34(px, 20, 4, 4, 2, "wood", seed=px)
    cv.box34(5, 24, 23, 2, 3, "wood", seed=172)
    cv.fill_poly([(2, 21), (4, 21), (6, 24), (5, 27), (2, 23)], cv.c("wood", 4))
    cv.line(2, 21, 2, 23, cv.c("wood", 0))
    cv.line(2, 23, 5, 27, cv.c("wood", 0))
    cv.line(2, 21, 4, 21, cv.c("cedar", 5))

    # Coiled hauling hemp rope at front sled nose
    cv.fill_ellipse(4, 27, 2.8, 1.8, cv.c("straw", 0))
    cv.fill_ellipse(4, 27, 1.9, 1.0, cv.c("straw", 5))
    cv.line(3, 23, 4, 26, cv.c("straw", 4))

    # Dressed pale limestone ashlar blocks stacked on sled in crisp 3/4
    cv.box34(6, 13, 12, 4, 7, "cream", grain="stone", seed=173)
    cv.box34(18, 14, 10, 4, 6, "stone", grain="stone", seed=174)
    cv.box34(8, 5, 12, 4, 6, "cream", grain="stone", seed=175)
    cv.hline(10, 17, 11, cv.c("cream", 5))
    cv.hline(10, 17, 12, cv.c("cream", 2))

    # Tight hemp lashing ropes tied across the stone blocks
    for rx in (11, 16):
        cv.vline(rx, 5, 15, cv.c("straw", 5))
        cv.vline(rx + 1, 5, 15, cv.c("straw", 1))
    cv.vline(10, 15, 25, cv.c("straw", 4))
    cv.vline(17, 15, 25, cv.c("straw", 3))
    cv.hline(8, 19, 10, cv.c("straw", 4))

    # Mason's wooden mallet & gleaming steel stone-chisels resting on right block
    cv.cylinder34(22, 10, 2, 1, 4, "cedar", seed=176)
    cv.line(24, 12, 28, 15, cv.c("wood", 5))
    cv.line(24, 13, 28, 16, cv.c("wood", 0))
    cv.line(19, 16, 24, 14, cv.c("steel", 6))
    cv.line(19, 17, 24, 15, cv.c("steel", 0))
    cv.line(21, 17, 26, 16, cv.c("coolwhite", 5))
    cv.line(21, 18, 26, 17, cv.c("steel", 0))
    return cv


# ---------------------------------------------------------------------------
# 18. bd-v8-out-harbor-capstan-anchor (2x2 = 32x32)
# ---------------------------------------------------------------------------
def make_harbor_capstan_anchor(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(15, 26, 13, 5)

    # Bolted iron dock baseplate under capstan
    cv.cylinder34(11, 22, 7, 3, 3, "steel", seed=181)
    for bx in (6, 11, 16):
        cv.set_px(bx, 23, cv.c("coolwhite", 5))

    # Hourglass wooden dock capstan barrel
    cv.cylinder34(11, 17, 5, 2, 5, "darkwood", seed=182)
    for ry in range(11, 18):
        cv.hline(7, 15, ry, cv.c("straw", 0))
        cv.hline(8, 14, ry, cv.c("straw", 5 if ry % 2 == 0 else 3))
        cv.set_px(9, ry, cv.c("cream", 6 if ry % 2 == 0 else 4))
        cv.set_px(14, ry, cv.c("straw", 2))

    # Thick Manila hawser connecting capstan waist (14, 16) to anchor ring (22, 9)
    cv.line(14, 17, 22, 10, cv.c("straw", 0))
    cv.line(14, 16, 22, 9, cv.c("straw", 5))
    cv.line(14, 15, 21, 9, cv.c("straw", 3))

    # Broad circular wooden capstan drumhead on top
    cv.cylinder34(11, 7, 6, 3, 3, "wood", seed=183)
    cv.fill_ellipse(11, 7, 2, 1, cv.c("steel", 5))

    # 4 Projecting capstan spoke bars radiating in 3/4 perspective
    bars = [(6, 7, 1, 5), (16, 7, 21, 5), (6, 9, 1, 12), (16, 9, 21, 12)]
    for x0, y0, x1, y1 in bars:
        cv.line(x0, y0, x1, y1, cv.c("cedar", 5))
        cv.line(x0, y0 + 1, x1, y1 + 1, cv.c("wood", 0))
        cv.set_px(x1, y1, cv.c("cream", 6))

    # Coiled Manila hemp hawser on dock ground
    cv.line(8, 17, 5, 25, cv.c("straw", 4))
    cv.line(9, 17, 6, 25, cv.c("straw", 0))
    cv.fill_ellipse(7, 27, 4.5, 2.5, cv.c("straw", 0))
    cv.fill_ellipse(7, 27, 3.5, 1.7, cv.c("straw", 4))
    cv.stroke_ellipse(7, 27, 2.2, 1.0, cv.c("straw", 2))
    cv.set_px(6, 26, cv.c("cream", 5))

    # Heavy wrought-iron admiralty ship anchor on right
    cv.stroke_ellipse(24, 9, 2.2, 2.0, cv.c("kuro", 0))
    cv.set_px(23, 8, cv.c("steel", 5))
    cv.set_px(24, 8, cv.c("coolwhite", 5))

    # Wooden anchor stock crossbar banded with iron
    draw_outlined_beam(cv, 18, 12, 29, 15, "wood", 3)
    cv.vline(21, 12, 14, cv.c("steel", 4))
    cv.vline(26, 13, 15, cv.c("steel", 4))

    # Thick forged wrought-iron shank
    draw_outlined_beam(cv, 24, 10, 23, 27, "steel", 3)

    # Curved wrought-iron anchor arms & sharp triangular flukes
    cv.line(23, 27, 18, 25, cv.c("kuro", 0), thick=3)
    cv.line(23, 26, 18, 24, cv.c("steel", 4))
    cv.fill_poly([(16, 20), (20, 23), (17, 26)], cv.c("kuro", 0))
    cv.fill_poly([(17, 21), (19, 23), (17, 25)], cv.c("steel", 5))
    cv.set_px(17, 21, cv.c("coolwhite", 5))

    cv.line(23, 27, 28, 25, cv.c("kuro", 0), thick=3)
    cv.line(23, 26, 28, 24, cv.c("steel", 3))
    cv.fill_poly([(30, 20), (26, 23), (29, 26)], cv.c("kuro", 0))
    cv.fill_poly([(29, 21), (27, 23), (29, 25)], cv.c("steel", 4))
    cv.set_px(23, 28, cv.c("kuro", 0))
    cv.set_px(23, 26, cv.c("coolwhite", 5))
    return cv


# ---------------------------------------------------------------------------
# Metadata & Batch Runner
# ---------------------------------------------------------------------------
SPECS = [
    (
        {
            "id": "bd-v8-out-castle-heavy-ballista",
            "name": "성벽 방어 강철활대 회전식 발리스타",
            "desc": "석조 회전판과 참나무 틀 위에 꼬임 밧줄 강철 활대와 대형 철촉 화살을 장전한 중형 노포",
            "w": 3,
            "h": 3,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["성벽", "방어", "발리스타", "노포", "공성무기", "초소"],
        },
        make_castle_heavy_ballista,
    ),
    (
        {
            "id": "bd-v8-out-counterweight-trebuchet",
            "name": "돌추 매단 참나무 공성 투석기",
            "desc": "참나무 삼각 골조에 무거운 철띠 석재 무게추 상자와 투석 밧줄 주머니를 단 대형 투석기",
            "w": 3,
            "h": 4,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["공성", "투석기", "성벽", "전장", "군사", "목재기계"],
        },
        make_counterweight_trebuchet,
    ),
    (
        {
            "id": "bd-v8-out-guard-sentry-watchbox",
            "name": "왕국 방패와 할버드 병사 경비초소",
            "desc": "청백 줄무늬 뾰족지붕 초소 옆에 사자 문장 방패와 미늘창, 등불을 갖춘 성문 보초대",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["경비초소", "보초", "성문", "방패", "할버드", "병영"],
        },
        make_guard_sentry_watchbox,
    ),
    (
        {
            "id": "bd-v8-out-training-straw-dummy-pair",
            "name": "투구와 방패 씌운 검술 훈련 허수아비",
            "desc": "찌그러진 강철 투구와 둥근 나무 방패를 걸친 짚단 몸통과 보조 기둥으로 이루어진 훈련대",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["훈련장", "허수아비", "검술", "병영", "투구", "방패"],
        },
        make_training_straw_dummy_pair,
    ),
    (
        {
            "id": "bd-v8-out-archery-straw-target-stand",
            "name": "화살 꽂힌 동심원 삼각대 궁술 과녁",
            "desc": "삼각 목재 받침대 위 청홍황 동심원 짚단 과녁에 화살 세 발이 꽂히고 화살통이 놓인 사대",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["궁술", "과녁", "화살", "훈련장", "병영", "사격"],
        },
        make_archery_straw_target_stand,
    ),
    (
        {
            "id": "bd-v8-out-wooden-spike-barricade",
            "name": "사선 통나무 말뚝 방어 바리케이드",
            "desc": "모래주머니와 쇠사슬로 단단히 묶어 뾰족하게 깎은 통나무 말뚝을 엇갈려 세운 방어벽",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["바리케이드", "목책", "방어선", "말뚝", "검문소", "전장"],
        },
        make_wooden_spike_barricade,
    ),
    (
        {
            "id": "bd-v8-out-portcullis-winch-frame",
            "name": "쇠사슬 감는 성문 톱니 권양기",
            "desc": "참나무 기둥과 주철 톱니바퀴 손잡이 바퀴로 굵은 성문 쇠사슬을 감아 올리는 권양 장치",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["성문", "권양기", "쇠사슬", "기계장치", "성벽", "도개교"],
        },
        make_portcullis_winch_frame,
    ),
    (
        {
            "id": "bd-v8-out-signal-beacon-brazier",
            "name": "석조 기단 치솟는 불꽃 성벽 봉수대",
            "desc": "계단식 다듬돌 기단 위 무쇠 화로 바구니에서 송진 장작과 붉은 신호 불길이 타오르는 봉수대",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["봉수대", "화톳불", "성벽", "신호", "화로", "초소"],
        },
        make_signal_beacon_brazier,
    ),
    (
        {
            "id": "bd-v8-out-cannon-iron-battery",
            "name": "포탄 피라미드 청동 성벽 화포대",
            "desc": "바퀴 달린 계단식 참나무 포가 위 청동 화포와 무쇠 포탄 더미, 장전봉을 갖춘 성벽 포대",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["화포", "대포", "성벽", "포탄", "방어", "요새"],
        },
        make_cannon_iron_battery,
    ),
    (
        {
            "id": "bd-v8-out-knight-tournament-lance-rack",
            "name": "적청 줄무늬 마상시합 랜스 거치대",
            "desc": "나선 줄무늬 마상창 네 자루와 깃발, 붉은 깃털 장식 투구와 방패를 세워 둔 시합장 거치대",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["마상시합", "기사", "랜스", "거치대", "연병장", "투구"],
        },
        make_knight_tournament_lance_rack,
    ),
    (
        {
            "id": "bd-v8-out-waypoint-azure-runestone",
            "name": "푸른 마력 문양 고대 웨이포인트 비석",
            "desc": "이끼 낀 원형 돌단 위 청록빛 고대 전이 문양이 밝게 빛나는 길잡이 마력 선돌",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["웨이포인트", "비석", "마력", "고대유적", "이정표", "순간이동"],
        },
        make_waypoint_azure_runestone,
    ),
    (
        {
            "id": "bd-v8-out-wayside-traveler-shrine",
            "name": "촛불과 들꽃 공물 길가 석조 소사당",
            "desc": "이끼 내려앉은 박공 돌지붕 감실 안에 황금 수호상과 촛불, 들꽃 공물을 모신 길가 사당",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["소사당", "길가", "이정표", "촛불", "들꽃", "성소"],
        },
        make_wayside_traveler_shrine,
    ),
    (
        {
            "id": "bd-v8-out-ancient-elven-moon-arch",
            "name": "초승달 보석 고대 엘프 백석 유적아치",
            "desc": "푸른 덩굴이 감긴 은백색 대리석 기둥 위로 청록빛 초승달 보석이 박힌 고대 엘프 아치문",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "arch",
            "gate_kind": "structure",
            "tags": ["엘프", "유적", "아치문", "초승달", "백석", "고대문"],
        },
        make_ancient_elven_moon_arch,
    ),
    (
        {
            "id": "bd-v8-out-mossy-sword-memorial",
            "name": "대검과 흰꽃 꽂힌 전사자 추모 돌무덤",
            "desc": "이끼 낀 강돌 무더기 정상에 낡은 대검과 붉은 망토를 걸치고 흰 백합을 바친 추모비",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["돌무덤", "추모비", "대검", "전사자", "성지", "백합"],
        },
        make_mossy_sword_memorial,
    ),
    (
        {
            "id": "bd-v8-out-stone-bridge-lantern-pillar",
            "name": "연꽃 조각 다리 어귀 석조 등불기둥",
            "desc": "연꽃잎 받침과 지붕을 조각한 돌기둥 화사창 안에서 따뜻한 호박색 불빛이 새어 나오는 석등",
            "w": 1,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["석등", "다리", "등불기둥", "연꽃조각", "가로등", "이정표"],
        },
        make_stone_bridge_lantern_pillar,
    ),
    (
        {
            "id": "bd-v8-out-royal-coat-arms-stele",
            "name": "쌍사자 부조 금관 왕도 경계 석비",
            "desc": "삼각 박공 석회암 비신 중앙에 황금 왕관과 마주 선 쌍사자 문장을 양각한 왕도 경계비",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["석비", "경계비", "왕도", "쌍사자", "금관", "이정표"],
        },
        make_royal_coat_arms_stele,
    ),
    (
        {
            "id": "bd-v8-out-quarry-stone-block-sled",
            "name": "다듬은 성벽 석재 블록과 운반 썰매",
            "desc": "튼튼한 통나무 썰매 위에 밧줄로 묶은 석회암 사각 벽돌과 석공 망치, 정을 실은 운반구",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "tags": ["석재", "운반썰매", "채석장", "성벽공사", "벽돌", "석공"],
        },
        make_quarry_stone_block_sled,
    ),
    (
        {
            "id": "bd-v8-out-harbor-capstan-anchor",
            "name": "마닐라 밧줄 감긴 부두 캡스턴과 쇠닻",
            "desc": "손잡이 막대가 꽂힌 목재 부두 물레에 굵은 삼밧줄을 감고 무쇠 선박 닻을 곁들인 계류구",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["부두", "항구", "캡스턴", "쇠닻", "밧줄", "선박"],
        },
        make_harbor_capstan_anchor,
    ),
]


def main() -> None:
    ramps, allowed_rgb, _ = load_ramps("fable-city.json")
    items = [meta for meta, _ in SPECS]

    validate_worker_meta(items, 18, "beodeul_city")
    seen_descs: set[str] = set()
    for it in items:
        if it["desc"] in seen_descs:
            raise RuntimeError(f"Duplicate desc on {it['id']}: {it['desc']}")
        seen_descs.add(it["desc"])
        for t in it["tags"]:
            if ASCII_WORD_RE.search(t):
                raise RuntimeError(f"ASCII tag '{t}' on {it['id']}")
        hay = " ".join([it["name"], it["desc"], *it["tags"]])
        for fw in BEODEUL_RESERVED:
            if fw in hay:
                raise RuntimeError(f"Reserved beodeul_city word '{fw}' in {it['id']}")

    results = []
    for meta, builder in SPECS:
        cv = builder(ramps)
        if cv.w != meta["w"] * 16 or cv.h != meta["h"] * 16:
            raise RuntimeError(
                f"Dimension mismatch on {meta['id']}: got {cv.w}x{cv.h}, expected {meta['w']*16}x{meta['h']*16}"
            )
        rep = save_and_verify(cv, PIECES_DIR, meta["id"], allowed_rgb, min_colors=8)
        results.append(rep)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"[W08 OK] Generated & verified {len(results)} sprites -> {PIECES_DIR}")
    for r in results:
        print(f"  - {r['id']}: {r['width']}x{r['height']}px | colors={r['colors']} | sha={r['sha']}")


if __name__ == "__main__":
    main()
