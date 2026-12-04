#!/usr/bin/env python3
"""Worker W15 — `fantasy-ogv2-280` Track 4B (`beodeul_city` Dungeon Gimmicks, Traps,
Vault Doors, Switches & Environmental Props — 20 sprites).

Generates:
  - `tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-*.png` (20 files)
  - `tiledata/fantasy-ogv2-280/track4-dungeon/meta_w15.json`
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

OUT_BASE = ROOT / "tiledata" / "fantasy-ogv2-280" / "track4-dungeon"
PIECES_DIR = OUT_BASE / "pieces"
META_PATH = OUT_BASE / "meta_w15.json"

EXTRA_FORBIDDEN = (
    "물이 솟는 돌 샘",
    "봉인 제단",
    "쪽지",
    "기록부",
    "장부",
    "일지",
    "기록장",
)


def draw_cog(cv: Canvas, cx: int, cy: int, r: int, ramp: str = "yellow") -> None:
    """Small pixel-art toothed brass/steel cogwheel."""
    cv.fill_ellipse(cx, cy, r, r, cv.c(ramp, 1))
    for dx, dy in ((-r - 1, 0), (r + 1, 0), (0, -r - 1), (0, r + 1), (-r, -r), (r, -r), (-r, r), (r, r)):
        if abs(dx) + abs(dy) <= 2 * r:
            cv.set_px(cx + dx, cy + dy, cv.c(ramp, 3 if dy <= 0 else 1))
    cv.fill_ellipse(cx, cy, max(1, r - 1), max(1, r - 1), cv.c(ramp, 4))
    if r >= 3:
        cv.set_px(cx - 1, cy - 1, cv.c(ramp, 5))
    cv.set_px(cx, cy, cv.c("kuro", 0))


# ---------------------------------------------------------------------------
# 1. bd-v8-dng-floor-pressure-plate-rune (2x2 decal, 32x32)
# ---------------------------------------------------------------------------
def make_floor_pressure_plate_rune(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    # Recessed outer beveled stone housing (x=2..29, y=3..28)
    for y in range(3, 29):
        for x in range(2, 30):
            # Chamfer outer corners
            if (x in (2, 29) and y in (3, 4, 27, 28)) or (x in (3, 28) and y in (3, 28)):
                continue
            on_outer = (
                x in (2, 29)
                or y in (3, 28)
                or (x in (3, 28) and y in (4, 27))
            )
            if on_outer:
                cv.set_px(x, y, cv.c("stone", 0))
            else:
                # Outer stone curb bevel (lit top-left outer, recessed inner lip)
                if y <= 5 or x <= 4:
                    col = cv.c("flagstone", 4 if (x + y) % 5 != 0 else 3)
                elif y >= 26 or x >= 27:
                    col = cv.c("flagstone", 2 if y == 27 or x == 28 else 3)
                else:
                    col = cv.c("flagstone", 3)
                cv.set_px(x, y, col)

    # Miter seam lines on outer stone curb
    cv.line(3, 4, 7, 8, cv.c("stone", 1))
    cv.line(28, 4, 24, 8, cv.c("stone", 1))
    cv.line(3, 27, 7, 23, cv.c("stone", 1))
    cv.line(28, 27, 24, 23, cv.c("stone", 1))

    # Recessed dark mechanical pit channel (x=6..25, y=6..25)
    cv.fill_rect(6, 6, 20, 20, cv.c("kuro", 0))
    cv.hline(6, 25, 25, cv.c("stone", 4))  # lit south inner wall of pit
    cv.vline(25, 7, 25, cv.c("stone", 3))

    # 4 corner brass cog-bolts inside corner pockets
    for bx, by in ((7, 7), (24, 7), (7, 24), (24, 24)):
        cv.fill_rect(bx - 1, by - 1, 3, 3, cv.c("yellow", 1))
        cv.set_px(bx - 1, by, cv.c("yellow", 4))
        cv.set_px(bx, by - 1, cv.c("yellow", 5))
        cv.set_px(bx + 1, by, cv.c("orange", 3))
        cv.set_px(bx, by + 1, cv.c("orange", 2))
        cv.set_px(bx, by, cv.c("kuro", 1))

    # Central raised 3/4 stone pressure plate (top y=7..21, front lip y=22..23)
    px0, py0, pw, pth = 8, 7, 16, 15
    for y in range(py0, py0 + pth):
        for x in range(px0, px0 + pw):
            if x in (px0, px0 + pw - 1) or y == py0:
                cv.set_px(x, y, cv.c("stone", 1 if y == py0 else 0))
            else:
                idx = 5 if (x < px0 + 6 and y < py0 + 5) else 4
                if (h2d(x, y, 11) % 9) == 0:
                    idx = 3
                cv.set_px(x, y, cv.c("stone", idx))
    # Bevel lip & 2px vertical plate thickness
    cv.hline(px0 + 1, px0 + pw - 2, py0 + pth - 1, cv.c("stone", 6))
    cv.hline(px0, px0 + pw - 1, py0 + pth, cv.c("stone", 2))
    cv.set_px(px0, py0 + pth, cv.c("stone", 0))
    cv.set_px(px0 + pw - 1, py0 + pth, cv.c("stone", 0))
    cv.hline(px0, px0 + pw - 1, py0 + pth + 1, cv.c("kuro", 0))

    # Glowing amber-gold geometric rune square + inner diamond (pure geometric, no letters)
    cv.hline(11, 20, 9, cv.c("orange", 2))
    cv.hline(11, 20, 19, cv.c("orange", 2))
    cv.vline(10, 10, 18, cv.c("orange", 2))
    cv.vline(21, 10, 18, cv.c("orange", 2))

    # Glowing rune channels
    for x in range(12, 20):
        cv.set_px(x, 10, cv.c("orange", 4))
        cv.set_px(x, 18, cv.c("orange", 4))
    for y in range(11, 18):
        cv.set_px(11, y, cv.c("orange", 4))
        cv.set_px(20, y, cv.c("orange", 4))

    # Inner diamond sigil
    cx, cy = 15, 14
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            d = abs(dx) + abs(dy)
            if d == 3:
                cv.set_px(cx + dx, cy + dy, cv.c("orange", 3))
            elif d == 2:
                cv.set_px(cx + dx, cy + dy, cv.c("yellow", 4))
            elif d == 1:
                cv.set_px(cx + dx, cy + dy, cv.c("yellow", 5))
            elif d == 0:
                cv.set_px(cx, cy, cv.c("cream", 6))
    # Cardinal rune ticks
    for tx, ty in ((15, 9), (16, 9), (15, 19), (16, 19), (10, 14), (21, 14)):
        cv.set_px(tx, ty, cv.c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 2. bd-v8-dng-retracted-floor-spike-trap (2x2 decal, 32x32)
# ---------------------------------------------------------------------------
def make_retracted_floor_spike_trap(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    # Riveted dark-steel floor grate frame (x=2..29, y=5..29)
    for y in range(5, 30):
        for x in range(2, 30):
            if (x in (2, 29) and y in (5, 29)):
                continue
            if x in (2, 29) or y in (5, 29):
                cv.set_px(x, y, cv.c("kuro", 0))
            elif x in (3, 4, 27, 28) or y in (6, 7, 27, 28):
                lit = (y == 6 and 4 <= x <= 26) or (x == 3 and 6 <= y <= 26)
                shade = (y == 28 or x == 28)
                cv.set_px(x, y, cv.c("steel", 4 if lit else (1 if shade else 2)))
            else:
                cv.set_px(x, y, cv.c("ink", 0))

    # Corner & mid-frame rivets
    for rx, ry in ((4, 6), (15, 6), (27, 6), (4, 17), (27, 17), (4, 27), (16, 27), (27, 27)):
        cv.set_px(rx, ry, cv.c("steel", 5))
        cv.set_px(rx + 1, ry + 1, cv.c("kuro", 0))

    # Interior grid bars dividing 3x3 dark sockets (x=5..26, y=8..26)
    for gx in (11, 12, 19, 20):
        for y in range(8, 27):
            cv.set_px(gx, y, cv.c("steel", 3 if gx in (11, 19) else 1))
    for gy in (13, 14, 20, 21):
        for x in range(5, 27):
            cv.set_px(x, gy, cv.c("steel", 4 if gy in (13, 20) else 1))

    # 9 gleaming steel spikes jutting upward from the 3x3 sockets
    cols_x = (8, 15, 23)
    rows_y = (11, 18, 25)
    for r_idx, sy in enumerate(rows_y):
        for c_idx, sx in enumerate(cols_x):
            # Dark socket ring at base
            cv.fill_ellipse(sx, sy, 2.6, 1.6, cv.c("kuro", 0))
            cv.hline(sx - 1, sx + 1, sy + 1, cv.c("steel", 1))
            # Spike height 8px jutting upward (tips can overlap upper grate bars in 3/4!)
            sh = 8 if (r_idx + c_idx) % 2 == 0 else 7
            for dy in range(sh):
                yy = sy - dy
                hw = 2 if dy <= 2 else (1 if dy <= sh - 3 else 0)
                if hw == 0:
                    cv.set_px(sx - 1, yy, cv.c("steel", 0))
                    cv.set_px(sx + 1, yy, cv.c("steel", 0))
                    cv.set_px(sx, yy, cv.c("white", 6) if dy == sh - 1 else cv.c("steel", 6))
                    if dy == sh - 1:
                        cv.set_px(sx, yy - 1, cv.c("steel", 0))
                elif hw == 1:
                    cv.set_px(sx - 1, yy, cv.c("steel", 0))
                    cv.set_px(sx, yy, cv.c("steel", 6 if dy >= 4 else 5))
                    cv.set_px(sx + 1, yy, cv.c("steel", 2))
                    cv.set_px(sx + 2, yy, cv.c("steel", 0))
                else:
                    cv.set_px(sx - 2, yy, cv.c("steel", 0))
                    cv.set_px(sx - 1, yy, cv.c("steel", 5))
                    cv.set_px(sx, yy, cv.c("steel", 4))
                    cv.set_px(sx + 1, yy, cv.c("steel", 2))
                    cv.set_px(sx + 2, yy, cv.c("steel", 0))
            # Subtle dried crimson rust trace on two spikes
            if (r_idx, c_idx) in ((0, 1), (2, 2)):
                cv.set_px(sx, sy - 3, cv.c("brick", 3))
                cv.set_px(sx + 1, sy - 2, cv.c("red", 2))
    return cv


# ---------------------------------------------------------------------------
# 3. bd-v8-dng-gear-lever-mechanism-box (2x2 prop, 32x32)
# ---------------------------------------------------------------------------
def make_gear_lever_mechanism_box(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(4, 23, 24, 6)

    # Heavy beveled stone base plinth (x=3..27, y=19..28)
    cv.box34(3, 19, 25, 4, 6, "stone", seed=21, grain="stone")
    # Corner iron anchor bolts on stone plinth
    for bx in (5, 25):
        cv.set_px(bx, 20, cv.c("steel", 5))
        cv.set_px(bx, 21, cv.c("kuro", 0))

    # Cast-iron gearbox casing (x=6..23, y=9..21)
    cv.box34(6, 9, 18, 5, 8, "kuro", seed=33, grain="metal")
    # Brass corner trim & frame around recessed front gear window
    cv.fill_rect(8, 14, 14, 6, cv.c("ink", 0))
    cv.hline(8, 21, 14, cv.c("steel", 1))
    cv.hline(8, 21, 20, cv.c("steel", 4))

    # Two interlocking exposed brass cogwheels inside & protruding slightly right
    draw_cog(cv, 12, 17, 3, "yellow")
    draw_cog(cv, 19, 16, 3, "orange")
    # Extra exposed large brass cog on right side of housing
    draw_cog(cv, 24, 16, 3, "yellow")

    # Arched ratcheted steel quadrant slot on top plane (x=11..19, y=8..12)
    cv.fill_ellipse(15, 11, 4.2, 2.2, cv.c("steel", 1))
    cv.stroke_ellipse(15, 10, 4.2, 2.0, cv.c("steel", 5))
    cv.hline(12, 18, 11, cv.c("ink", 0))

    # Heavy angled iron lever shaft emerging from slot up-right (15,11 -> 24,4)
    cv.line(15, 11, 23, 4, cv.c("kuro", 0), thick=2)
    cv.line(15, 10, 23, 3, cv.c("steel", 5), thick=1)
    cv.line(16, 11, 23, 5, cv.c("steel", 2), thick=1)

    # Glossy spherical crimson-knobbed throw handle at (24, 4)
    cv.fill_ellipse(24, 4, 3.2, 3.0, cv.c("red", 0))
    cv.fill_ellipse(24, 4, 2.3, 2.2, cv.c("red", 3))
    cv.fill_ellipse(23.3, 3.3, 1.4, 1.3, cv.c("red", 4))
    cv.set_px(23, 3, cv.c("pink", 5))
    # Brass collar under knob
    cv.set_px(21, 6, cv.c("yellow", 4))
    cv.set_px(22, 6, cv.c("yellow", 3))
    return cv


# ---------------------------------------------------------------------------
# 4. bd-v8-dng-gargoyle-flame-thrower-head (1x2 prop, 16x32)
# ---------------------------------------------------------------------------
def make_gargoyle_flame_thrower_head(ramps: dict) -> Canvas:
    cv = Canvas(1, 2, ramps)
    cv.ground_shadow(8, 28, 6.2, 2.4)

    # Stepped turret pedestal base (x=2..13, y=20..29)
    cv.box34(2, 21, 12, 3, 6, "flagstone", seed=14, grain="stone")
    # Soot darkening below nozzle
    for y in range(21, 27):
        for x in range(5, 11):
            if (x + y) % 2 == 0:
                cv.set_px(x, y, cv.c("kuro", 1 if y < 24 else 2))

    # Gargoyle carved stone pillar head block (x=2..13, y=4..22)
    # Clear 3/4 lit top cap plane (y=4..8)
    cv.box34(2, 4, 12, 5, 14, "stone", seed=41, grain="stone")

    # Swept-back stone horns jutting from upper temples (left x=0..3, right x=12..15)
    for side, sx, dx in ((-1, 2, -1), (1, 13, 1)):
        cv.set_px(sx + dx, 5, cv.c("stone", 0))
        cv.set_px(sx + dx, 6, cv.c("stone", 5 if side < 0 else 3))
        cv.set_px(sx + dx, 7, cv.c("stone", 3 if side < 0 else 1))
        cv.set_px(sx + dx, 8, cv.c("stone", 0))
        cv.set_px(sx + 2 * dx, 4, cv.c("stone", 0))
        cv.set_px(sx + 2 * dx, 5, cv.c("stone", 4 if side < 0 else 2))
        cv.set_px(sx + 2 * dx, 6, cv.c("stone", 0))

    # Furrowed demonic brow & glowing eyes (y=9..12)
    cv.hline(3, 12, 9, cv.c("stone", 1))
    cv.set_px(7, 10, cv.c("stone", 0))
    cv.set_px(8, 10, cv.c("stone", 0))
    # Glowing eyes
    cv.set_px(4, 10, cv.c("red", 3))
    cv.set_px(5, 10, cv.c("orange", 5))
    cv.set_px(10, 10, cv.c("orange", 5))
    cv.set_px(11, 10, cv.c("red", 3))
    # Snout bridge & cheekbones
    cv.hline(6, 9, 11, cv.c("stone", 5))
    cv.hline(5, 10, 12, cv.c("stone", 4))
    cv.set_px(3, 12, cv.c("stone", 5))
    cv.set_px(12, 12, cv.c("stone", 2))

    # Wide open stone jaws (x=4..11, y=13..20)
    cv.fill_rect(4, 13, 8, 7, cv.c("ink", 0))
    cv.vline(3, 13, 19, cv.c("stone", 3))
    cv.vline(12, 13, 19, cv.c("stone", 1))
    cv.hline(4, 11, 20, cv.c("stone", 3))
    # Stone fangs top & bottom
    for fx in (5, 10):
        cv.set_px(fx, 13, cv.c("cream", 5))
        cv.set_px(fx, 14, cv.c("stone", 4))
        cv.set_px(fx, 19, cv.c("stone", 4))

    # Blazing fire roaring inside open mouth & licking outward!
    cv.fill_rect(5, 15, 6, 4, cv.c("red", 3))
    cv.fill_rect(6, 14, 4, 5, cv.c("orange", 4))
    cv.fill_rect(7, 15, 2, 3, cv.c("yellow", 5))
    cv.set_px(7, 16, cv.c("cream", 6))
    cv.set_px(8, 17, cv.c("yellow", 4))
    # Flame tongue licking over lower jaw
    cv.set_px(7, 20, cv.c("orange", 5))
    cv.set_px(8, 20, cv.c("orange", 4))
    cv.set_px(7, 21, cv.c("red", 4))
    return cv


# ---------------------------------------------------------------------------
# 5. bd-v8-dng-heavy-boss-skull-door (3x3 prop, 48x48)
# ---------------------------------------------------------------------------
def make_heavy_boss_skull_door(ramps: dict) -> Canvas:
    cv = Canvas(3, 3, ramps)
    cv.rect_shadow(4, 40, 40, 6)

    # Massive stone threshold step (x=2..45, y=39..45)
    cv.box34(2, 39, 44, 3, 4, "flagstone", seed=9, grain="stone")

    # Massive 3/4 fortress stone portal block (x=3..44, y=3..40)
    # Deep 8px lit horizontal top lintel plane (y=3..10) so 3/4 top surface is unmistakable!
    cv.box34(3, 3, 42, 8, 30, "stone", seed=51, grain="stone")
    # Decorative battlements / stepped cornice along top front edge
    for cx in range(5, 42, 6):
        cv.fill_rect(cx, 9, 4, 2, cv.c("stone", 6))
        cv.hline(cx, cx + 3, 11, cv.c("stone", 1))

    # Recessed arched iron-plated double boss doors (x=11..36, y=13..40)
    for y in range(13, 41):
        dy_arch = max(0, 19 - y)
        inset = int(round(dy_arch * dy_arch * 0.16))
        xa, xb = 11 + inset, 36 - inset
        # Voussoir arch stone trim around door
        cv.set_px(xa - 2, y, cv.c("stone", 0))
        cv.set_px(xa - 1, y, cv.c("stone", 4 if y % 3 else 2))
        cv.set_px(xb + 1, y, cv.c("stone", 2 if y % 3 else 1))
        cv.set_px(xb + 2, y, cv.c("stone", 0))
        for x in range(xa, xb + 1):
            if y == 13 + int(inset > 2) or x in (xa, xb):
                cv.set_px(x, y, cv.c("kuro", 0))
            elif x in (23, 24):
                # Center door seam
                cv.set_px(x, y, cv.c("ink", 0) if x == 24 else cv.c("kuro", 1))
            else:
                # Heavy iron-clad darkwood planks with metallic sheen
                plank = (x - 11) % 4 == 0
                band = y in (19, 20, 29, 30, 37, 38)
                if band:
                    cv.set_px(x, y, cv.c("steel", 3 if y % 2 == 1 else 2))
                elif plank:
                    cv.set_px(x, y, cv.c("darkwood", 1))
                else:
                    cv.set_px(x, y, cv.c("kuro", 2 if x < 24 else 1))

    # Iron studs along horizontal bands & arch
    for sy in (19, 29, 37):
        for sx in (13, 17, 21, 26, 30, 34):
            cv.set_px(sx, sy, cv.c("steel", 5))

    # Heavy crossed iron chains ('X') across the double doors
    for t in range(24):
        x1 = 12 + t
        y1 = 17 + int(t * 0.88)
        x2 = 35 - t
        y2 = 17 + int(t * 0.88)
        for cx_p, cy_p in ((x1, y1), (x2, y2)):
            cv.fill_rect(cx_p - 1, cy_p - 1, 3, 3, cv.c("kuro", 0))
            link_lit = (t % 3 != 0)
            cv.set_px(cx_p, cy_p, cv.c("steel", 5 if link_lit else 3))
            cv.set_px(cx_p - 1, cy_p, cv.c("steel", 3 if link_lit else 2))

    # Sculpted golden horned demon-skull knocker at center (cx=23..24, cy=25..29)
    # Curved golden horns
    for side, sgn in ((23, -1), (24, 1)):
        for step, (ox, oy) in enumerate(((4, 0), (6, -1), (7, -3), (6, -5), (4, -5))):
            hx, hy = side + sgn * ox, 25 + oy
            cv.fill_rect(hx - 1, hy - 1, 2, 2, cv.c("yellow", 1))
            cv.set_px(hx, hy, cv.c("yellow", 5 if step >= 2 else 4))
    # Brass knocker ring hanging below jaws (y=29..34)
    cv.stroke_ellipse(23.5, 31.5, 3.5, 3.0, cv.c("yellow", 1))
    cv.stroke_ellipse(23.5, 31.0, 3.0, 2.5, cv.c("yellow", 5))
    # Golden skull cranium & cheekbones
    cv.fill_ellipse(23.5, 25.0, 4.5, 4.0, cv.c("yellow", 1))
    cv.fill_ellipse(23.5, 24.5, 3.6, 3.2, cv.c("yellow", 4))
    cv.fill_ellipse(23.0, 23.5, 2.5, 2.0, cv.c("cream", 5))
    # Jaw & teeth
    cv.fill_rect(21, 27, 6, 3, cv.c("orange", 3))
    for tx in (21, 23, 25):
        cv.set_px(tx, 28, cv.c("cream", 6))
    # Glowing crimson eye sockets & nasal cavity
    for ex in (21, 25):
        cv.fill_rect(ex, 24, 2, 2, cv.c("red", 0))
        cv.set_px(ex, 24, cv.c("red", 4))
        cv.set_px(ex + 1, 25, cv.c("orange", 4))
    cv.set_px(23, 26, cv.c("kuro", 0))
    cv.set_px(24, 26, cv.c("kuro", 0))

    # Iron wall brackets on side stone piers
    for px in (6, 40):
        cv.fill_rect(px, 20, 2, 5, cv.c("kuro", 1))
        cv.set_px(px, 19, cv.c("orange", 4))
        cv.set_px(px, 18, cv.c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 6. bd-v8-dng-dwarven-mithril-gear-vault (3x3 prop, 48x48)
# ---------------------------------------------------------------------------
def make_dwarven_mithril_gear_vault(ramps: dict) -> Canvas:
    cv = Canvas(3, 3, ramps)
    cv.rect_shadow(4, 40, 40, 6)

    # Stepped dwarven threshold deck (x=2..45, y=39..45)
    cv.box34(2, 39, 44, 3, 4, "concrete", seed=62, grain="stone")
    # Brass & cyan threshold inlay strip
    cv.hline(10, 37, 40, cv.c("yellow", 3))
    cv.hline(16, 31, 40, cv.c("glass", 5))

    # Thick ashlar & mithril-steel vault frame (x=3..44, y=3..40)
    # 9px deep 3/4 horizontal top lintel deck (y=3..11)
    cv.box34(3, 3, 42, 9, 29, "concrete", seed=77, grain="stone")
    # Mithril-steel armored top plate & side pilaster strips
    cv.box34(7, 4, 34, 6, 3, "tile", seed=12, grain="metal")
    for px in (5, 39):
        cv.fill_rect(px, 12, 4, 27, cv.c("tile", 2))
        cv.vline(px, 12, 38, cv.c("tile", 5))
        cv.vline(px + 3, 12, 38, cv.c("tile", 0))
        # Glowing cyan geometric dwarven inlays (diamonds/bars, zero letters!)
        for ry in (15, 21, 27, 33):
            cv.fill_rect(px + 1, ry, 2, 3, cv.c("glass", 4))
            cv.set_px(px + 1, ry + 1, cv.c("glass", 6))

    # Recessed dark circular vault socket (cx=23.5, cy=26, r=13)
    cx, cy = 23.5, 26.0
    cv.fill_ellipse(cx, cy, 13.5, 13.0, cv.c("kuro", 0))
    cv.fill_ellipse(cx, cy, 12.2, 11.8, cv.c("tile", 1))

    # 4 heavy steel radial locking piston bolts (N, S, E, W)
    cv.fill_rect(22, 12, 4, 4, cv.c("steel", 4))
    cv.fill_rect(22, 36, 4, 4, cv.c("steel", 3))
    cv.fill_rect(10, 24, 5, 4, cv.c("steel", 4))
    cv.fill_rect(33, 24, 5, 4, cv.c("steel", 2))

    # Round mithril-steel vault door disc
    for y in range(14, 39):
        for x in range(11, 37):
            d = math.hypot(x - cx, y - cy)
            if d <= 10.8:
                if d >= 9.6:
                    cv.set_px(x, y, cv.c("tile", 0 if x > cx and y > cy else 4))
                else:
                    sheen = ((x - 11) + (y - 14)) % 8
                    idx = 5 if sheen in (2, 3) else (4 if x < cx else 3)
                    cv.set_px(x, y, cv.c("tile", idx))

    # Concentric toothed brass gear lock ring (r ~ 7.5)
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        tx = int(round(cx + 8.0 * math.cos(ang)))
        ty = int(round(cy + 8.0 * math.sin(ang)))
        cv.fill_rect(tx - 1, ty - 1, 2, 2, cv.c("yellow", 4 if ty <= cy else 2))
    cv.stroke_ellipse(cx, cy, 6.8, 6.8, cv.c("orange", 2))
    cv.stroke_ellipse(cx, cy, 5.8, 5.8, cv.c("yellow", 5))

    # 4 glowing cyan rune diamonds inside the mithril disc
    for ox, oy in ((0, -4), (0, 4), (-4, 0), (4, 0)):
        rx, ry = int(round(cx + ox)), int(round(cy + oy))
        cv.set_px(rx, ry, cv.c("glass", 6))
        cv.set_px(rx - 1, ry, cv.c("glass", 4))
        cv.set_px(rx + 1, ry, cv.c("teal", 4))

    # Central steel-and-brass 4-spoke turn wheel
    cv.fill_ellipse(cx, cy, 3.2, 3.2, cv.c("steel", 1))
    cv.line(20, 23, 27, 29, cv.c("steel", 5))
    cv.line(27, 23, 20, 29, cv.c("steel", 5))
    cv.fill_ellipse(cx, cy, 1.8, 1.8, cv.c("yellow", 5))
    cv.set_px(23, 25, cv.c("cream", 6))
    return cv


# ---------------------------------------------------------------------------
# 7. bd-v8-dng-minecart-gold-ore-full (2x2 prop, 32x32)
# ---------------------------------------------------------------------------
def make_minecart_gold_ore_full(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(4, 24, 24, 6)

    # Iron chassis beam under tub (x=5..26, y=23..25)
    cv.fill_rect(5, 23, 22, 3, cv.c("kuro", 1))
    cv.hline(5, 26, 25, cv.c("kuro", 0))
    # Coupling ring on right
    cv.fill_rect(27, 22, 3, 3, cv.c("steel", 3))
    cv.set_px(28, 23, cv.c("kuro", 0))

    # 2 heavy flanged steel wheels (front-left x=9, front-right x=22, y=26)
    for wx in (9, 22):
        cv.fill_ellipse(wx, 26, 3.5, 3.2, cv.c("kuro", 0))
        cv.fill_ellipse(wx, 26, 2.5, 2.3, cv.c("steel", 3))
        cv.set_px(wx - 1, 25, cv.c("steel", 5))
        cv.set_px(wx, 26, cv.c("kuro", 1))

    # Trapezoidal 3/4 riveted iron ore tub front & sides (top rim y=10..15, front wall y=15..23)
    for y in range(14, 24):
        t = (y - 14) / 9.0
        xa = int(round(3 + t * 2.0))
        xb = int(round(28 - t * 2.0))
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 23:
                cv.set_px(x, y, cv.c("kuro", 0))
            elif (x - xa) in (0, 1) or x in (11, 20):
                # Vertical angle-iron reinforcement ribs
                cv.set_px(x, y, cv.c("steel", 4 if y < 19 else 3))
            else:
                d = (x + y) % 7
                idx = 4 if d == 2 else (3 if x < 16 else 2)
                cv.set_px(x, y, cv.c("kuro", idx))
    # Rivets along ribs & bottom lip
    for rx in (5, 11, 20, 26):
        cv.set_px(rx, 16, cv.c("steel", 5))
        cv.set_px(rx, 21, cv.c("steel", 4))

    # 3/4 open tub rim collar (x=3..28, y=8..15)
    cv.fill_rect(3, 8, 26, 7, cv.c("kuro", 0))
    cv.fill_rect(4, 9, 24, 5, cv.c("soil", 2))

    # Heaped mound of matrix rock, golden ore nuggets & quartz crystals (y=3..14)
    for y in range(4, 15):
        half = int(round(11.5 * math.sqrt(max(0.0, 1.0 - ((y - 12.0) / 8.5) ** 2)))) if y < 12 else 11
        for x in range(16 - half, 16 + half):
            if 4 <= x <= 27:
                n = h2d(x, y, 88) % 13
                if n < 3:
                    col = cv.c("stone", 1 if y > 11 else 3)
                elif n < 6:
                    col = cv.c("soil", 3)
                elif n < 10:
                    col = cv.c("yellow", 4 if y < 10 else 3)
                else:
                    col = cv.c("orange", 4)
                cv.set_px(x, y, col)

    # Distinct chunky sparkling gold nuggets & white quartz crystal clusters
    nuggets = ((9, 10, 2), (13, 7, 2), (17, 6, 3), (21, 9, 2), (14, 11, 2), (19, 12, 2), (8, 12, 1))
    for nx, ny, nr in nuggets:
        cv.fill_ellipse(nx, ny, nr + 0.5, nr, cv.c("orange", 2))
        cv.fill_ellipse(nx, ny, nr - 0.2, max(1.0, nr - 0.5), cv.c("yellow", 4))
        cv.set_px(nx - 1, ny - 1 if nr >= 2 else ny, cv.c("yellow", 5))
        cv.set_px(nx, ny - 1 if nr >= 2 else ny, cv.c("cream", 6))

    # Quartz crystal tips peeking out
    cv.crystal_spire(11, 10, 2, 5, "coolwhite", tilt=-1)
    cv.crystal_spire(22, 11, 2, 5, "white", tilt=1)

    # Front lip of iron cart rim overlapping bottom of ore mound (3/4 depth cue!)
    cv.hline(3, 28, 14, cv.c("steel", 5))
    cv.hline(3, 28, 15, cv.c("kuro", 1))
    cv.set_px(3, 14, cv.c("kuro", 0))
    cv.set_px(28, 14, cv.c("kuro", 0))
    return cv


# ---------------------------------------------------------------------------
# 8. bd-v8-dng-minecart-explosive-barrels (2x2 prop, 32x32)
# ---------------------------------------------------------------------------
def make_minecart_explosive_barrels(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(4, 24, 24, 6)

    # Iron push-handle bracket on left (x=1..5, y=11..16)
    cv.line(2, 11, 5, 14, cv.c("steel", 4))
    cv.vline(2, 11, 15, cv.c("kuro", 0))
    cv.set_px(2, 12, cv.c("steel", 5))

    # Chassis & 2 flanged steel wheels
    cv.fill_rect(5, 23, 22, 3, cv.c("kuro", 1))
    cv.hline(5, 26, 25, cv.c("kuro", 0))
    for wx in (10, 22):
        cv.fill_ellipse(wx, 26, 3.5, 3.2, cv.c("kuro", 0))
        cv.fill_ellipse(wx, 26, 2.5, 2.3, cv.c("steel", 3))
        cv.set_px(wx - 1, 25, cv.c("steel", 5))
        cv.set_px(wx, 26, cv.c("kuro", 1))

    # Back rim of iron cart
    cv.hline(4, 27, 10, cv.c("kuro", 0))
    cv.fill_rect(5, 11, 22, 5, cv.c("kuro", 1))

    # Two crimson-painted 3/4 gunpowder kegs inside the cart (NO letters!)
    # Left keg (upright, cx=11, y_top=5)
    cv.cylinder34(11, 5, 4, 2, 10, "red", rim_ramp="cedar", seed=31)
    cv.hline(7, 15, 8, cv.c("steel", 3))
    cv.hline(7, 15, 12, cv.c("steel", 2))
    cv.set_px(9, 8, cv.c("steel", 5))
    # Right-center keg (slightly taller/offset, cx=19, y_top=4)
    cv.cylinder34(19, 4, 4, 2, 11, "red", rim_ramp="cedar", seed=47)
    cv.hline(15, 23, 7, cv.c("steel", 3))
    cv.hline(15, 23, 11, cv.c("steel", 2))
    cv.set_px(17, 7, cv.c("steel", 5))
    # Geometric warning hazard band (yellow/orange stripes on kegs, no text)
    cv.hline(9, 13, 10, cv.c("yellow", 4))
    cv.hline(17, 21, 9, cv.c("yellow", 4))

    # Small wooden blasting plunger box tucked on right side of cart (x=22..26, y=9..15)
    cv.box34(22, 10, 5, 2, 5, "wood", seed=5, grain="wood")
    # Brass T-plunger handle above box
    cv.vline(24, 6, 10, cv.c("steel", 4))
    cv.hline(22, 26, 6, cv.c("yellow", 4))
    cv.set_px(23, 6, cv.c("yellow", 5))

    # Trapezoidal iron cart front body overlapping lower kegs (y=14..23)
    for y in range(14, 24):
        t = (y - 14) / 9.0
        xa = int(round(4 + t * 2.0))
        xb = int(round(28 - t * 2.0))
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 23:
                cv.set_px(x, y, cv.c("kuro", 0))
            elif x in (11, 20):
                cv.set_px(x, y, cv.c("steel", 4 if y < 19 else 2))
            else:
                cv.set_px(x, y, cv.c("kuro", 3 if x < 16 else 2))
    cv.hline(4, 28, 14, cv.c("steel", 5))

    # Coiled fuse cord snaking over front rim with burning spark!
    fuse_pts = ((18, 5), (16, 7), (15, 9), (14, 12), (14, 15), (15, 17), (16, 18), (15, 19))
    for fx, fy in fuse_pts:
        cv.set_px(fx, fy, cv.c("cream", 4))
    # Sparkling fuse tip at (15, 20)
    cv.set_px(15, 20, cv.c("yellow", 5))
    cv.set_px(14, 20, cv.c("orange", 5))
    cv.set_px(16, 20, cv.c("orange", 4))
    cv.set_px(15, 21, cv.c("red", 4))
    return cv


# ---------------------------------------------------------------------------
# 9. bd-v8-dng-chained-skeleton-pillar (1x3 prop, 16x48)
# ---------------------------------------------------------------------------
def make_chained_skeleton_pillar(ramps: dict) -> Canvas:
    cv = Canvas(1, 3, ramps)
    cv.ground_shadow(8, 44, 6.4, 2.5)

    # Stepped dungeon column base plinth (x=2..13, y=37..44)
    cv.box34(2, 37, 12, 3, 5, "flagstone", seed=29, grain="stone")

    # Main cracked stone column shaft (x=3..12, y=8..38)
    for y in range(8, 38):
        for x in range(3, 13):
            if x in (3, 12):
                cv.set_px(x, y, cv.c("stone", 0))
            else:
                # Cylindrical-ashlar shading
                idx = 5 if x in (4, 5) else (4 if x in (6, 7, 8) else (3 if x in (9, 10) else 2))
                if y % 6 == 0:
                    idx = max(1, idx - 1)
                if y > 30 and (h2d(x, y, 71) % 5 == 0):
                    cv.set_px(x, y, cv.c("moss", 2))
                else:
                    cv.set_px(x, y, cv.c("stone", idx))

    # Diagonal crack in upper shaft
    for cx, cy in ((5, 11), (6, 12), (7, 13), (7, 14), (8, 15)):
        cv.set_px(cx, cy, cv.c("stone", 0))
        cv.set_px(cx, cy + 1, cv.c("stone", 5))

    # 3/4 square abacus capital at top (x=2..13, y=2..9) — bright lit top plane!
    cv.box34(2, 2, 12, 4, 4, "stone", seed=17, grain="stone")

    # Heavy rusted iron chains wrapped twice around column (y=17..26)
    for cy_base in (18, 23):
        for x in range(2, 14):
            yy = cy_base + (1 if 5 <= x <= 10 else 0)
            cv.set_px(x, yy - 1, cv.c("kuro", 0))
            rust = (x % 3 == 0)
            cv.set_px(x, yy, cv.c("cha", 4) if rust else cv.c("steel", 4 if x < 9 else 2))
            cv.set_px(x, yy + 1, cv.c("kuro", 0))
    # Hanging chain links down toward skeleton wrists
    for hy in range(25, 34):
        cv.set_px(4, hy, cv.c("steel", 3 if hy % 2 == 0 else 1))
        cv.set_px(11, hy, cv.c("cha", 3 if hy % 2 == 0 else 1))

    # Slumped pale skeletal remains at pillar base (x=3..13, y=28..45)
    # Tilted skull (x=5..10, y=28..33)
    cv.fill_ellipse(7.5, 30.5, 3.0, 2.8, cv.c("stone", 0))
    cv.fill_ellipse(7.5, 30.2, 2.2, 2.1, cv.c("cream", 5))
    cv.set_px(6, 29, cv.c("cream", 6))
    # Eye hollows & jaw
    cv.set_px(6, 31, cv.c("stone", 0))
    cv.set_px(9, 31, cv.c("stone", 0))
    cv.hline(6, 9, 33, cv.c("cream", 3))

    # Ribcage & spine (y=34..39)
    cv.vline(8, 34, 39, cv.c("cream", 4))
    for ry in (35, 37, 39):
        cv.hline(6, 10, ry, cv.c("cream", 5 if ry == 35 else 4))
        cv.hline(6, 10, ry + 1, cv.c("stone", 0))

    # Bony arms bound to side chains & splayed leg bones on floor (y=40..45)
    cv.line(5, 34, 4, 38, cv.c("cream", 4))
    cv.line(10, 34, 11, 38, cv.c("cream", 3))
    cv.line(6, 40, 3, 44, cv.c("cream", 5))
    cv.line(9, 40, 12, 44, cv.c("cream", 4))
    # Iron ankle cuffs
    cv.fill_rect(3, 43, 2, 2, cv.c("steel", 3))
    cv.fill_rect(11, 43, 2, 2, cv.c("steel", 2))
    return cv


# ---------------------------------------------------------------------------
# 10. bd-v8-dng-iron-brazier-soul-blue (1x2 prop, 16x32)
# ---------------------------------------------------------------------------
def make_iron_brazier_soul_blue(ramps: dict) -> Canvas:
    cv = Canvas(1, 2, ramps)
    cv.ground_shadow(8, 28, 5.8, 2.3)

    # Subtle blue spectral reflection on ground shadow
    cv.hline(6, 9, 28, cv.c("navy", 2))

    # Spiked wrought-iron tripod legs (y=20..29)
    cv.line(5, 20, 2, 28, cv.c("kuro", 0), thick=2)
    cv.line(5, 20, 3, 28, cv.c("steel", 3))
    cv.line(10, 20, 13, 28, cv.c("kuro", 0), thick=2)
    cv.line(10, 20, 12, 28, cv.c("steel", 2))
    cv.vline(7, 20, 29, cv.c("kuro", 0))
    cv.vline(8, 20, 29, cv.c("steel", 4))
    # Iron stretcher ring at y=24
    cv.hline(4, 11, 24, cv.c("steel", 2))
    cv.hline(4, 11, 25, cv.c("kuro", 0))

    # Wrought-iron cage basket (x=2..13, y=13..21)
    cv.cylinder34(8, 14, 5, 2, 6, "kuro", rim_ramp="steel", liquid_ramp="blue", seed=23)
    # Glowing cyan coals visible between vertical iron cage bars
    for y in range(16, 20):
        for x in (5, 7, 9, 11):
            cv.set_px(x, y, cv.c("glass", 5 if y == 17 else 4))
    # Upward gothic iron spikes around rim
    for sx in (2, 5, 8, 11, 13):
        cv.vline(sx, 11, 14, cv.c("kuro", 0))
        cv.set_px(sx, 11, cv.c("steel", 4))

    # Eerie cyan-blue spectral soul fire (y=2..15)
    # Outer deep blue silhouette
    cv.fill_ellipse(8, 11, 4.5, 4.2, cv.c("navy", 2))
    cv.fill_poly([(8, 2), (3, 12), (12, 12)], cv.c("blue", 3))
    cv.fill_poly([(5, 5), (3, 13), (8, 13)], cv.c("blue", 4))
    cv.fill_poly([(11, 6), (7, 13), (12, 13)], cv.c("teal", 3))
    # Cyan-teal inner tongues
    cv.fill_poly([(8, 4), (5, 13), (11, 13)], cv.c("glass", 4))
    cv.fill_ellipse(8, 11, 2.6, 3.0, cv.c("glass", 5))
    # Incandescent icy-white soul core
    cv.fill_ellipse(8, 12, 1.5, 2.2, cv.c("glass", 6))
    cv.set_px(8, 11, cv.c("white", 6))
    cv.set_px(7, 12, cv.c("white", 6))
    # Floating spectral wisps
    cv.set_px(4, 3, cv.c("glass", 5))
    cv.set_px(11, 4, cv.c("teal", 4))
    cv.set_px(8, 1, cv.c("blue", 4))
    return cv


# ---------------------------------------------------------------------------
# 11. bd-v8-dng-iron-brazier-hellfire-red (1x2 prop, 16x32)
# ---------------------------------------------------------------------------
def make_iron_brazier_hellfire_red(ramps: dict) -> Canvas:
    cv = Canvas(1, 2, ramps)
    cv.ground_shadow(8, 28, 6.0, 2.4)

    # Heavy octagonal iron-and-basalt pedestal foot (x=3..12, y=22..29)
    cv.box34(3, 23, 10, 2, 5, "kuro", seed=61, grain="metal")
    cv.hline(5, 10, 22, cv.c("steel", 3))
    cv.fill_rect(6, 20, 4, 3, cv.c("kuro", 1))
    cv.vline(7, 20, 22, cv.c("steel", 4))

    # Heavy cast-iron horned cauldron bowl (x=2..13, y=13..20)
    cv.cylinder34(8, 14, 5, 2, 6, "kuro", rim_ramp="steel", liquid_ramp="red", seed=39)
    # Brass rivets along bowl belly
    for rx in (4, 7, 10, 12):
        cv.set_px(rx, 17, cv.c("yellow", 4))

    # Outward-curving demon horns on left (x=0..2) & right (x=13..15)
    for sgn, bx in ((-1, 2), (1, 13)):
        cv.set_px(bx + sgn, 15, cv.c("cha", 4))
        cv.set_px(bx + sgn, 16, cv.c("cha", 1))
        cv.set_px(bx + 2 * sgn, 13, cv.c("cream", 5))
        cv.set_px(bx + 2 * sgn, 14, cv.c("cha", 5))
        cv.set_px(bx + 2 * sgn, 15, cv.c("kuro", 0))
        cv.set_px(bx + 2 * sgn, 12, cv.c("kuro", 0))

    # Blazing crimson-orange-yellow hellfire (y=1..15)
    cv.fill_ellipse(8, 11, 4.8, 4.2, cv.c("maple", 2))
    cv.fill_poly([(8, 1), (3, 12), (13, 12)], cv.c("red", 3))
    cv.fill_poly([(5, 4), (2, 13), (8, 13)], cv.c("red", 4))
    cv.fill_poly([(11, 5), (8, 13), (13, 13)], cv.c("orange", 3))
    cv.fill_poly([(8, 3), (5, 13), (11, 13)], cv.c("orange", 4))
    cv.fill_ellipse(8, 11, 2.8, 3.0, cv.c("orange", 5))
    cv.fill_ellipse(8, 12, 1.8, 2.2, cv.c("yellow", 5))
    cv.set_px(8, 11, cv.c("cream", 6))
    cv.set_px(7, 12, cv.c("cream", 6))
    # Rising hellfire embers
    cv.set_px(4, 2, cv.c("orange", 4))
    cv.set_px(12, 3, cv.c("red", 4))
    cv.set_px(9, 1, cv.c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 12. bd-v8-dng-cracked-pillar-ruin-pair (2x3 prop, 32x48)
# ---------------------------------------------------------------------------
def make_cracked_pillar_ruin_pair(ramps: dict) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.rect_shadow(2, 39, 28, 7)

    # Shared cracked limestone stylobate slab (x=2..29, y=38..45)
    cv.box34(2, 38, 27, 3, 4, "stone", seed=84, grain="stone")

    # LEFT COLUMN: Tall fluted limestone pillar (x=3..14, y=3..40)
    # Column base
    cv.box34(3, 35, 12, 2, 3, "cream", seed=11, grain="stone")
    # Fluted shaft (x=4..13, y=9..35)
    for y in range(9, 36):
        for x in range(4, 14):
            if x in (4, 13):
                cv.set_px(x, y, cv.c("stone", 0))
            else:
                flute = (x - 4) % 2 == 0
                base_idx = 5 if x <= 7 else (4 if x <= 10 else 2)
                if flute:
                    base_idx = max(1, base_idx - 1)
                cv.set_px(x, y, cv.c("cream", base_idx))
    # Crack across mid-shaft
    for cx, cy in ((5, 20), (6, 21), (7, 21), (8, 22), (9, 22)):
        cv.set_px(cx, cy, cv.c("stone", 0))
    # 3/4 Classical capital at top (x=2..15, y=3..9) — wide lit top plane!
    cv.box34(2, 3, 14, 4, 3, "cream", seed=15, grain="stone")
    # Volute scrolls under capital
    cv.fill_rect(3, 7, 2, 2, cv.c("cream", 5))
    cv.fill_rect(13, 7, 2, 2, cv.c("cream", 3))

    # Creeping green temple ivy spiraling up the left column
    vine_pts = (
        (5, 35), (6, 33), (7, 31), (9, 29), (11, 27), (12, 25),
        (11, 23), (9, 20), (7, 18), (6, 15), (7, 13), (9, 11), (10, 9), (8, 5),
    )
    for vx, vy in vine_pts:
        cv.fill_rect(vx - 1, vy - 1, 3, 3, cv.c("foliage", 1))
        cv.set_px(vx, vy, cv.c("foliage", 4))
        cv.set_px(vx - 1, vy, cv.c("foliage", 5))
        cv.set_px(vx + 1, vy + 1, cv.c("moss", 3))

    # RIGHT COLUMN: Shattered half-column (x=17..27, y=22..40)
    cv.box34(16, 35, 12, 2, 3, "cream", seed=22, grain="stone")
    for y in range(23, 36):
        # Jagged fracture line at top of stump
        jagged_top = 23 + ((x_off := abs((y * 3) % 4)) * 0)
        for x in range(17, 27):
            top_lim = 22 + ((x - 17) // 2) + (1 if x % 2 else 0)
            if y < top_lim:
                continue
            if x in (17, 26) or y == top_lim:
                cv.set_px(x, y, cv.c("stone", 0))
            elif y <= top_lim + 2:
                # Exposed angled 3/4 broken stone top cross-section!
                cv.set_px(x, y, cv.c("cream", 5 if x < 22 else 4))
            else:
                flute = (x - 17) % 2 == 0
                idx = 4 if x <= 21 else 2
                if flute:
                    idx = max(1, idx - 1)
                cv.set_px(x, y, cv.c("cream", idx))

    # Fallen cylindrical column drum resting on ground in front-right (x=18..30, y=35..45)
    cv.ground_shadow(24, 44, 6.2, 2.2)
    for y in range(36, 45):
        for x in range(18, 30):
            if ((x - 24) / 6.2) ** 2 + ((y - 40.5) / 4.2) ** 2 <= 1.0:
                if x in (18, 29) or y in (36, 44):
                    cv.set_px(x, y, cv.c("stone", 0))
                elif x <= 21:
                    # Lit circular cross-section face of fallen drum
                    cv.set_px(x, y, cv.c("cream", 5 if y < 41 else 4))
                else:
                    cv.set_px(x, y, cv.c("stone", 4 if y < 40 else 2))
    # Moss patches on fallen drum & right stump
    for mx, my in ((22, 37), (23, 37), (24, 38), (19, 25), (20, 26), (14, 39), (15, 40)):
        cv.set_px(mx, my, cv.c("foliage", 4))
        cv.set_px(mx, my + 1, cv.c("moss", 2))
    return cv


# ---------------------------------------------------------------------------
# 13. bd-v8-dng-frozen-crystal-hero-statue (2x3 prop, 32x48)
# ---------------------------------------------------------------------------
def make_frozen_crystal_hero_statue(ramps: dict) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(16, 44, 11.5, 3.2, ramp="tile")

    # Frosted stone & ice base plinth (x=4..27, y=38..45)
    cv.box34(4, 38, 24, 3, 4, "tile", seed=35, grain="stone")

    # Main towering faceted 3/4 glacial ice prism (x=6..25, y=3..40)
    top_poly = [(15, 3), (24, 7), (16, 12), (7, 8)]
    left_face = [(7, 8), (16, 12), (16, 40), (6, 37)]
    right_face = [(16, 12), (24, 7), (25, 37), (16, 40)]

    cv.fill_poly(left_face, cv.c("glass", 4))
    cv.fill_poly(right_face, cv.c("glass", 3))
    cv.fill_poly(top_poly, cv.c("coolwhite", 5))

    # Subtle internal ice depth shading before drawing encased warrior
    for y in range(11, 39):
        for x in range(7, 25):
            if cv.get_px(x, y) != TRANSPARENT:
                if x < 16:
                    cv.set_px(x, y, cv.c("glass", 5 if (x + y) % 7 == 0 else 4))
                else:
                    cv.set_px(x, y, cv.c("glass", 3 if y < 30 else 2))

    # Encased silhouette of ancient sword-bearing warrior seen THROUGH the ice!
    # Rendered in cool muted deep-blue / slate / steel tones so he looks frozen deep inside
    # Horned/crested helm (x=13..18, y=12..17)
    cv.fill_ellipse(15.5, 14.5, 2.5, 2.5, cv.c("navy", 2))
    cv.set_px(12, 13, cv.c("tile", 3))
    cv.set_px(19, 13, cv.c("tile", 2))
    cv.hline(14, 17, 15, cv.c("glass", 6))  # icy visor glint
    # Broad armored pauldrons, cuirass & frozen cloak (y=17..30)
    cv.fill_rect(11, 17, 10, 4, cv.c("navy", 2))
    cv.fill_rect(12, 18, 4, 3, cv.c("tile", 3))
    cv.fill_rect(12, 21, 8, 7, cv.c("navy", 1))
    cv.fill_rect(13, 21, 5, 6, cv.c("tile", 2))
    # Armored legs (y=28..35)
    cv.fill_rect(13, 28, 2, 7, cv.c("navy", 1))
    cv.fill_rect(17, 28, 2, 7, cv.c("navy", 1))
    # Vertical greatsword held point-down at center (x=15..16, y=19..36)
    cv.hline(13, 18, 22, cv.c("coolwhite", 3))  # crossguard
    cv.vline(15, 20, 35, cv.c("coolwhite", 4))
    cv.vline(16, 20, 35, cv.c("tile", 2))

    # Re-apply translucent diagonal ice refraction streaks & facet edges OVER the warrior!
    cv.line(9, 14, 21, 26, cv.c("glass", 6))
    cv.line(10, 14, 21, 25, cv.c("white", 6))
    cv.line(8, 24, 18, 34, cv.c("glass", 5))
    # Crisp prism outer & ridge contours
    cv.line(15, 3, 7, 8, cv.c("glass", 0))
    cv.line(15, 3, 24, 7, cv.c("glass", 0))
    cv.line(7, 8, 6, 37, cv.c("glass", 0))
    cv.line(24, 7, 25, 37, cv.c("glass", 0))
    cv.line(6, 37, 16, 40, cv.c("glass", 0))
    cv.line(25, 37, 16, 40, cv.c("glass", 0))
    # Bright central 3/4 crystal front ridge & top facets
    cv.line(7, 8, 16, 12, cv.c("white", 6))
    cv.line(16, 12, 24, 7, cv.c("coolwhite", 4))
    cv.vline(16, 12, 39, cv.c("glass", 6))

    # Secondary smaller jutting ice crystal spires around the base
    cv.crystal_spire(6, 41, 3, 11, "glass", tilt=-2)
    cv.crystal_spire(25, 41, 3, 12, "coolwhite", tilt=2)
    cv.crystal_spire(11, 43, 2, 7, "glass", tilt=-1)
    cv.crystal_spire(21, 43, 2, 8, "glass", tilt=1)
    return cv


# ---------------------------------------------------------------------------
# 14. bd-v8-dng-sand-hourglass-switch-pillar (1x3 prop, 16x48)
# ---------------------------------------------------------------------------
def make_sand_hourglass_switch_pillar(ramps: dict) -> Canvas:
    cv = Canvas(1, 3, ramps)
    cv.ground_shadow(8, 44, 6.0, 2.4)

    # Stepped sandstone & lapis base pedestal (x=2..13, y=33..44)
    cv.box34(2, 34, 12, 3, 8, "cream", seed=55, grain="stone")
    # Lapis-blue & brass puzzle switch band on pedestal
    cv.hline(4, 11, 39, cv.c("blue", 3))
    cv.fill_rect(6, 40, 4, 2, cv.c("yellow", 4))
    # Brass collar plate under hourglass
    cv.box34(3, 31, 10, 2, 3, "yellow", seed=12, grain="metal")

    # Twin turned brass vertical side rods (x=2..3 and x=12..13, y=9..31)
    for rx, lit_i in ((2, 5), (12, 3)):
        cv.vline(rx, 9, 31, cv.c("yellow", 1))
        cv.vline(rx + 1, 9, 31, cv.c("yellow", lit_i))
        for ring_y in (14, 21, 27):
            cv.hline(rx, rx + 1, ring_y, cv.c("orange", 3))

    # Large blown-glass hourglass (x=4..11, y=9..31, waist at y=20)
    for y in range(10, 31):
        dist = abs(y - 20)
        hw = 1 if dist <= 1 else (2 if dist <= 3 else (3 if dist <= 6 else 4))
        xa, xb = 8 - hw, 7 + hw
        for x in range(xa, xb + 1):
            if x in (xa, xb):
                cv.set_px(x, y, cv.c("glass", 1))
            else:
                # Determine if filled with golden sand or empty glass
                in_upper_sand = (14 <= y <= 19)
                in_lower_mound = (y >= 26 and abs(x - 7.5) <= (y - 25))
                if in_upper_sand or in_lower_mound:
                    cv.set_px(x, y, cv.c("yellow", 5 if x <= 7 else 4))
                    if y == 14:
                        cv.set_px(x, y, cv.c("cream", 5))
                else:
                    cv.set_px(x, y, cv.c("glass", 4 if x <= 7 else 2))

    # Thin stream of golden sand trickling down from waist (y=20..26)
    for sy in range(20, 27):
        cv.set_px(8 if sy % 2 else 7, sy, cv.c("yellow", 5))
    # Crisp white specular glints on upper & lower glass bulbs
    cv.vline(5, 11, 15, cv.c("white", 6))
    cv.vline(5, 24, 28, cv.c("white", 6))
    # Brass waist clasp
    cv.hline(6, 9, 20, cv.c("orange", 3))

    # 3/4 Sandstone & brass puzzle crown at top (x=2..13, y=3..10) — clear lit top plane!
    cv.box34(2, 4, 12, 4, 3, "cream", seed=63, grain="stone")
    cv.hline(3, 12, 9, cv.c("yellow", 4))
    # Brass finial on top plane
    cv.fill_rect(6, 2, 4, 3, cv.c("yellow", 1))
    cv.fill_rect(7, 2, 2, 2, cv.c("yellow", 5))
    cv.set_px(7, 5, cv.c("blue", 4))
    cv.set_px(8, 5, cv.c("blue", 3))
    return cv


# ---------------------------------------------------------------------------
# 15. bd-v8-dng-poison-spore-pod-nest (2x2 prop, 32x32)
# ---------------------------------------------------------------------------
def make_poison_spore_pod_nest(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16, 26, 12.5, 4.0)

    # Fleshy mossy root-mat base (x=3..28, y=20..29)
    cv.fill_ellipse(15.5, 25.0, 12.5, 4.2, cv.c("foliage", 0))
    cv.fill_ellipse(15.5, 24.5, 11.2, 3.4, cv.c("foliage", 2))
    cv.fill_ellipse(14.5, 24.0, 8.5, 2.5, cv.c("moss", 3))

    # Helper to draw a bloated 3/4 pink-violet spore sac with puckered top orifice
    def draw_pod(cx: int, cy: int, rx: float, ry: float) -> None:
        cv.fill_ellipse(cx, cy, rx + 1.0, ry + 1.0, cv.c("maple", 0))
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    u = (x - cx) / rx + (y - cy) / ry
                    if u < -0.5:
                        col = cv.c("pink", 4)
                    elif u < 0.15:
                        col = cv.c("pink", 3)
                    elif u < 0.65:
                        col = cv.c("pink", 2)
                    else:
                        col = cv.c("maple", 2)
                    # Organic mottled veins
                    if (h2d(x, y, 93) % 8) == 0:
                        col = cv.c("pink", 1)
                    cv.set_px(x, y, col)
        # 3/4 puckered top orifice rim
        oy = int(cy - ry + 2)
        cv.fill_ellipse(cx, oy, max(2.0, rx * 0.55), 1.8, cv.c("pink", 4))
        cv.fill_ellipse(cx, oy, max(1.2, rx * 0.35), 1.0, cv.c("ink", 0))
        cv.set_px(cx, oy, cv.c("yellow", 4))

    # Back-left pod, back-right pod, and large central-front pod
    draw_pod(10, 16, 5.2, 5.5)
    draw_pod(22, 17, 4.8, 5.0)
    draw_pod(16, 19, 6.2, 6.2)

    # Gnarled thorny green roots cradling the pods in front & sides
    root_arcs = (
        [(4, 24), (6, 20), (8, 17), (9, 14)],
        [(27, 25), (25, 21), (23, 18), (22, 15)],
        [(9, 27), (12, 24), (15, 23), (18, 25), (21, 27)],
    )
    for arc in root_arcs:
        for i in range(len(arc) - 1):
            x0, y0 = arc[i]
            x1, y1 = arc[i + 1]
            cv.line(x0, y0, x1, y1, cv.c("foliage", 0), thick=2)
            cv.line(x0, y0, x1, y1, cv.c("foliage", 4))
    # Pale sharp thorns along roots
    for tx, ty in ((5, 19), (8, 15), (26, 20), (23, 16), (13, 23), (19, 24)):
        cv.set_px(tx, ty, cv.c("cream", 5))

    # Oozing toxic teal-green vapor puffs & spore motes above the orifices (y=2..11)
    puffs = ((9, 8, 2.2), (15, 6, 2.8), (17, 9, 2.0), (22, 9, 2.0), (13, 3, 1.6))
    for px, py, pr in puffs:
        cv.fill_ellipse(px, py, pr, pr * 0.8, cv.c("teal", 2))
        cv.fill_ellipse(px - 0.4, py - 0.3, pr * 0.65, pr * 0.55, cv.c("teal", 4))
        cv.set_px(int(px), int(py), cv.c("teal", 5))
    for sx, sy in ((6, 5), (19, 4), (25, 6), (12, 10)):
        cv.set_px(sx, sy, cv.c("foliage", 6))
    return cv


# ---------------------------------------------------------------------------
# 16. bd-v8-dng-spider-cocoon-web-cluster (2x2 prop, 32x32)
# ---------------------------------------------------------------------------
def make_spider_cocoon_web_cluster(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16, 26, 12.5, 4.0)

    # Craggy cave stalagmite/boulder cluster at left-back & right-back
    # Left rock pillar (x=2..12, y=5..27)
    cv.fill_poly([(3, 26), (3, 11), (7, 5), (12, 9), (13, 26)], cv.c("stone", 0))
    cv.fill_poly([(4, 25), (4, 11), (7, 6), (10, 10), (10, 25)], cv.c("stone", 4))
    cv.fill_poly([(7, 6), (11, 10), (12, 25), (9, 25)], cv.c("stone", 2))
    # Right rock spur (x=21..29, y=9..27)
    cv.fill_poly([(20, 26), (22, 12), (26, 9), (29, 14), (29, 26)], cv.c("stone", 0))
    cv.fill_poly([(21, 25), (23, 12), (26, 10), (26, 25)], cv.c("stone", 4))
    cv.fill_poly([(26, 10), (28, 14), (28, 25), (26, 25)], cv.c("stone", 2))

    # Thick white silk webbing strands & sheets stretched between rock spurs
    web_lines = (
        (7, 6, 26, 10),
        (5, 13, 27, 15),
        (6, 20, 26, 22),
        (7, 6, 16, 26),
        (26, 10, 14, 26),
        (4, 16, 16, 12),
        (28, 18, 16, 12),
        (9, 9, 22, 23),
        (24, 12, 9, 24),
    )
    for x0, y0, x1, y1 in web_lines:
        cv.line(x0, y0, x1, y1, cv.c("coolwhite", 2))
    # Brighter inner silk web rings & sticky junctions
    cv.stroke_ellipse(16, 15, 6.5, 5.5, cv.c("white", 5))
    cv.stroke_ellipse(16, 15, 4.0, 3.5, cv.c("white", 6))

    # Suspended wrapped silk cocoon at center (cx=15, cy=14, rx=4, ry=7.5)
    cv.fill_ellipse(15, 14, 4.6, 8.0, cv.c("white", 0))
    for y in range(7, 22):
        ry_u = (y - 14.0) / 7.5
        hw = int(round(3.8 * math.sqrt(max(0.0, 1.0 - ry_u * ry_u))))
        for x in range(15 - hw, 15 + hw + 1):
            band = (y + (x // 2)) % 3 == 0
            idx = 6 if (x < 15 and not band) else (5 if x <= 15 else (3 if band else 4))
            cv.set_px(x, y, cv.c("white", idx))
    # Silk suspension cord at top with crisp dark-silk contour
    cv.vline(14, 4, 7, cv.c("white", 0))
    cv.vline(15, 4, 7, cv.c("white", 5))
    cv.vline(16, 4, 7, cv.c("white", 0))
    cv.set_px(15, 3, cv.c("white", 0))

    # Bleached skull & femur bones at front-left base (x=5..12, y=22..28)
    cv.fill_ellipse(8, 25, 2.8, 2.4, cv.c("stone", 0))
    cv.fill_ellipse(8, 24.8, 2.0, 1.8, cv.c("cream", 5))
    cv.set_px(7, 25, cv.c("stone", 0))
    cv.set_px(9, 25, cv.c("stone", 0))
    cv.line(10, 27, 14, 28, cv.c("cream", 4))

    # Dented round iron-and-wood shield ensnared in silk at front-right (cx=22, cy=24)
    cv.fill_ellipse(22, 24, 4.8, 3.8, cv.c("kuro", 0))
    cv.fill_ellipse(22, 24, 3.8, 2.8, cv.c("steel", 4))
    cv.fill_ellipse(22, 24, 2.8, 2.0, cv.c("red", 2))
    cv.fill_ellipse(22, 23.8, 1.3, 1.0, cv.c("steel", 5))  # shield boss
    # Crack/dent & silk strand across shield
    cv.line(23, 21, 24, 24, cv.c("kuro", 0))
    cv.line(18, 22, 26, 26, cv.c("white", 5))
    return cv


# ---------------------------------------------------------------------------
# 17. bd-v8-dng-stone-sarcophagus-king-gold (3x2 prop, 48x32)
# ---------------------------------------------------------------------------
def make_stone_sarcophagus_king_gold(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(3, 22, 42, 7)

    # Stepped royal sandstone plinth base (x=2..45, y=20..28)
    cv.box34(2, 20, 44, 3, 5, "stone", seed=91, grain="stone")

    # Main 3/4 royal sandstone & lapis sarcophagus chest + heavy lid (x=4..43, y=4..25)
    # Deep 12px 3/4 top lid plane (y=4..15) + 9px carved front side wall (y=16..24)
    cv.box34(4, 4, 40, 12, 9, "cream", seed=105, grain="stone")

    # Lapis-blue striped nemes/royal inlay border around top lid
    cv.hline(6, 41, 5, cv.c("blue", 3))
    cv.hline(6, 41, 14, cv.c("blue", 2))
    for lx in range(6, 19, 2):
        cv.vline(lx, 5, 14, cv.c("blue", 3))
        cv.vline(lx + 1, 5, 14, cv.c("yellow", 4))

    # Sculpted golden King Mask at head end of lid (x=8..17, y=6..13)
    cv.fill_ellipse(12.5, 9.5, 4.2, 3.6, cv.c("orange", 2))
    cv.fill_ellipse(12.5, 9.5, 3.2, 2.8, cv.c("yellow", 4))
    cv.fill_ellipse(12.0, 9.0, 2.0, 1.8, cv.c("yellow", 5))
    # Royal brow, closed eyes & ceremonial beard extending right (x=16..19)
    cv.set_px(11, 8, cv.c("orange", 2))
    cv.set_px(11, 11, cv.c("orange", 2))
    cv.hline(13, 14, 9, cv.c("cream", 6))
    cv.hline(16, 19, 9, cv.c("blue", 3))
    cv.hline(16, 19, 10, cv.c("yellow", 4))

    # High-relief sacred golden sword & crossed scepters along torso/foot of lid (x=20..40)
    # Sacred sword blade & golden crossguard pointing toward foot (x=20..39, y=9..10)
    cv.vline(21, 7, 12, cv.c("yellow", 5))
    cv.vline(22, 7, 12, cv.c("orange", 3))
    cv.hline(19, 21, 9, cv.c("yellow", 4))
    cv.set_px(19, 9, cv.c("blue", 4))  # pommel gem
    cv.hline(23, 38, 9, cv.c("steel", 6))
    cv.hline(23, 38, 10, cv.c("yellow", 4))
    cv.set_px(39, 9, cv.c("white", 6))
    # Crossed golden crook/flail diagonal relief accents
    cv.line(25, 6, 33, 13, cv.c("yellow", 4))
    cv.line(33, 6, 25, 13, cv.c("orange", 3))

    # Ornate front side wall (y=16..24): recessed lapis/gold panels with geometric glyphs (no letters!)
    for px in (7, 19, 31):
        cv.fill_rect(px, 17, 10, 6, cv.c("cream", 2))
        cv.hline(px + 1, px + 8, 18, cv.c("blue", 3))
        # Tiny geometric diamond/dot relief motifs
        for gx in (px + 2, px + 5, px + 7):
            cv.set_px(gx, 20, cv.c("yellow", 4))
            cv.set_px(gx, 21, cv.c("orange", 3))
    return cv


# ---------------------------------------------------------------------------
# 18. bd-v8-dng-alchemy-abandoned-camp (3x2 prop, 48x32)
# ---------------------------------------------------------------------------
def make_alchemy_abandoned_camp(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(4, 17, 39, 12)

    # Tattered explorer canvas tarp / ground mat tying the camp remnant together (x=4..42, y=15..28)
    for y in range(15, 29):
        for x in range(4, 43):
            # Irregular frayed tarp edges
            edge_cut = h2d(x, y, 44) % 5 == 0 and (x in (4, 42) or y in (15, 28))
            if edge_cut:
                continue
            if x in (4, 42) or y in (15, 28):
                cv.set_px(x, y, cv.c("soil", 0))
            else:
                idx = 3 if (x + y) % 6 != 0 else 2
                if x < 18 and y < 22:
                    idx = 4
                cv.set_px(x, y, cv.c("moss", idx) if (x // 4 + y // 4) % 3 else cv.c("soil", idx))

    # 1) LEFT: Cracked wooden alchemy crate with glowing blue potion flasks (x=5..17, y=7..23)
    cv.box34(5, 8, 13, 6, 9, "wood", seed=19, grain="wood")
    # Open dark interior & straw packing inside broken crate top
    cv.fill_rect(7, 9, 9, 4, cv.c("darkwood", 1))
    for sx, sy in ((7, 11), (8, 12), (14, 11), (15, 12), (11, 12)):
        cv.set_px(sx, sy, cv.c("straw", 4))
    # Crack on crate front planks
    cv.line(10, 14, 12, 20, cv.c("wood", 0))
    # Two glowing blue potion flasks sitting inside & beside crate!
    for fx, fy in ((9, 6), (13, 7)):
        cv.fill_ellipse(fx, fy + 3, 2.2, 2.2, cv.c("blue", 1))
        cv.fill_ellipse(fx, fy + 3, 1.5, 1.5, cv.c("glass", 5))
        cv.set_px(fx - 1, fy + 2, cv.c("white", 6))
        cv.set_px(fx, fy + 1, cv.c("glass", 6))
        cv.set_px(fx, fy, cv.c("cedar", 4))  # cork

    # 2) BACK-CENTER: Plump leather explorer backpack with rolled crimson blanket (x=19..31, y=4..20)
    # Rolled blanket strapped on top (x=20..30, y=4..8)
    cv.box34(20, 4, 11, 3, 3, "red", seed=27, grain="wood")
    cv.vline(23, 4, 8, cv.c("cha", 2))
    cv.vline(27, 4, 8, cv.c("cha", 2))
    # Leather pack body (x=19..31, y=8..20)
    cv.box34(19, 8, 13, 4, 8, "cha", seed=38, grain="wood")
    # Leather flap & brass buckles
    cv.hline(20, 30, 14, cv.c("cha", 1))
    for bx in (22, 28):
        cv.vline(bx, 9, 17, cv.c("wood", 2))
        cv.fill_rect(bx, 14, 2, 2, cv.c("yellow", 5))

    # 3) FRONT-CENTER: Open arcane grimoire on the tarp (x=17..29, y=20..28) — ZERO letters!
    # Maroon leather book cover
    cv.fill_rect(17, 20, 13, 8, cv.c("maple", 0))
    cv.fill_rect(18, 21, 11, 6, cv.c("maple", 3))
    # Left & right open cream parchment pages
    cv.fill_rect(18, 20, 5, 6, cv.c("cream", 5))
    cv.fill_rect(24, 20, 5, 6, cv.c("cream", 4))
    cv.vline(23, 20, 26, cv.c("cream", 2))  # spine crease
    cv.hline(18, 28, 26, cv.c("cream", 2))  # page thickness
    # Glowing cyan geometric magic circle on left page & gold dots on right page
    cv.stroke_ellipse(20, 23, 1.6, 1.6, cv.c("glass", 4))
    cv.set_px(20, 23, cv.c("blue", 4))
    cv.set_px(26, 22, cv.c("orange", 4))
    cv.set_px(25, 24, cv.c("steel", 3))
    cv.set_px(27, 24, cv.c("steel", 3))
    # Red ribbon bookmark
    cv.vline(23, 26, 28, cv.c("red", 4))

    # 4) RIGHT: Tipped/extinguished brass cage lantern & coiled rope (x=32..42, y=12..26)
    # Coiled hemp rope at back-right (x=33..41, y=11..17)
    cv.fill_ellipse(37, 14, 4.2, 2.6, cv.c("straw", 0))
    cv.stroke_ellipse(37, 14, 3.2, 1.8, cv.c("straw", 4))
    cv.stroke_ellipse(37, 14, 1.8, 1.0, cv.c("straw", 5))
    # Extinguished brass-and-iron lantern standing slightly tilted at front-right (x=33..40, y=16..27)
    cv.fill_rect(34, 24, 6, 3, cv.c("yellow", 2))
    cv.fill_rect(34, 19, 6, 5, cv.c("glass", 1))  # dark smoky unlit glass!
    cv.vline(34, 19, 24, cv.c("yellow", 4))
    cv.vline(39, 19, 24, cv.c("yellow", 1))
    cv.vline(36, 19, 24, cv.c("steel", 4))  # soot-darkened wick inside
    cv.set_px(37, 21, cv.c("glass", 3))
    # Brass lantern cap & bail ring
    cv.fill_rect(34, 17, 6, 2, cv.c("yellow", 4))
    cv.set_px(36, 16, cv.c("yellow", 5))
    cv.set_px(37, 16, cv.c("yellow", 3))
    return cv


# ---------------------------------------------------------------------------
# 19. bd-v8-dng-obsidian-lava-anvil-forge (3x2 prop, 48x32)
# ---------------------------------------------------------------------------
def make_obsidian_lava_anvil_forge(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(2, 19, 44, 11)

    # Cracked dark basalt forge platform (x=2..45, y=12..29)
    # Wide 11px 3/4 top plane (y=12..22) + 7px vertical front wall (y=23..29)
    cv.box34(2, 12, 44, 11, 7, "asphalt", seed=73, grain="stone")

    # Glowing molten magma channels & left lava pool recessed into the basalt platform!
    # Recessed lava trough on left (x=5..15, y=15..20)
    cv.fill_ellipse(10, 17.5, 5.2, 2.8, cv.c("red", 1))
    cv.fill_ellipse(10, 17.5, 4.2, 2.0, cv.c("red", 3))
    cv.fill_ellipse(10, 17.5, 3.0, 1.4, cv.c("orange", 5))
    cv.hline(9, 11, 17, cv.c("yellow", 5))

    # Branching magma channels feeding from pool under the anvil & down front basalt crack
    lava_pts = (
        (14, 17), (15, 17), (16, 18), (17, 18), (18, 19), (19, 19),
        (16, 20), (16, 21), (16, 22), (16, 23), (17, 24), (17, 25), (17, 26),
        (33, 19), (34, 19), (35, 18), (36, 18), (37, 17),
    )
    for lx, ly in lava_pts:
        cv.set_px(lx - 1, ly, cv.c("red", 2))
        cv.set_px(lx + 1, ly, cv.c("red", 2))
        cv.set_px(lx, ly, cv.c("yellow", 5) if (lx + ly) % 3 == 0 else cv.c("orange", 4))

    # Massive ancient rune-etched 3/4 obsidian anvil (x=12..36, y=3..22)
    # Anvil splayed base feet (x=17..33, y=16..21)
    cv.box34(17, 16, 17, 3, 4, "kuro", seed=14, grain="metal")
    # Anvil waist block (x=19..31, y=11..17)
    cv.box34(19, 11, 13, 2, 5, "kuro", seed=18, grain="metal")
    # Glowing molten orange geometric runes etched into obsidian waist (no letters!)
    for rx in (21, 25, 29):
        cv.set_px(rx, 13, cv.c("orange", 5))
        cv.set_px(rx, 14, cv.c("yellow", 5))
        cv.set_px(rx + 1, 14, cv.c("red", 4))
        cv.set_px(rx, 15, cv.c("orange", 4))

    # Broad 3/4 obsidian anvil top face (x=18..35, y=3..11) + pointed horn on left (x=11..18, y=5..10)
    cv.box34(18, 3, 18, 5, 4, "kuro", seed=25, grain="metal")
    # Obsidian glossy purple-blue volcanic sheen & sharp specular facets on top face
    for y in range(4, 7):
        for x in range(19, 35):
            cv.set_px(x, y, cv.c("kuro", 6 if y == 4 and x < 28 else (5 if (x + y) % 5 == 0 else 4)))
    cv.hline(19, 34, 7, cv.c("coolwhite", 4))  # crisp obsidian front bevel glint
    # Hardy & pritchel holes on right end of anvil face
    cv.fill_rect(31, 5, 2, 2, cv.c("ink", 0))
    cv.set_px(34, 5, cv.c("ink", 0))

    # Pointed conical obsidian horn jutting left (x=11..18, y=5..10)
    for x in range(11, 19):
        t = (x - 11) / 7.0
        ya = int(round(7 - 2.5 * t))
        yb = int(round(7 + 3.0 * t))
        for y in range(ya, yb + 1):
            if y in (ya, yb) or x == 11:
                cv.set_px(x, y, cv.c("ink", 0))
            elif y == ya + 1:
                cv.set_px(x, y, cv.c("kuro", 6))
            else:
                cv.set_px(x, y, cv.c("kuro", 3 if y < 8 else 1))

    # Heavy blacksmith hammer resting propped on right of platform (x=36..43, y=10..22)
    cv.line(37, 11, 42, 21, cv.c("wood", 0), thick=2)
    cv.line(37, 11, 42, 21, cv.c("cedar", 4))
    # Steel hammerhead at (35..40, 9..13)
    cv.box34(35, 9, 6, 2, 3, "steel", seed=8, grain="metal")
    return cv


# ---------------------------------------------------------------------------
# 20. bd-v8-dng-spiral-abyss-stair-well (3x3 prop, 48x48)
# ---------------------------------------------------------------------------
def make_spiral_abyss_stair_well(ramps: dict) -> Canvas:
    cv = Canvas(3, 3, ramps)
    cx, cy = 24.5, 23.0
    cv.ground_shadow(cx, 28.5, 20.5, 16.0)

    # Outer 3/4 cylindrical ashlar parapet wall (rx=20, ry=14.5 top, 9px vertical wall height)
    rx_out, ry_out = 19.8, 14.5
    rx_in, ry_in = 14.8, 10.8
    wall_h = 9

    # 1) Draw vertical outer masonry wall at front/sides
    for x in range(4, 46):
        dx = x - cx
        if abs(dx) > rx_out:
            continue
        y_rim_f = cy + ry_out * math.sqrt(max(0.0, 1.0 - (dx / rx_out) ** 2))
        y_start = int(math.floor(y_rim_f))
        y_end = int(math.floor(y_rim_f + wall_h))
        for y in range(y_start, y_end + 1):
            ry_w = y - y_start
            if abs(dx) >= rx_out - 1.1 or y == y_end:
                cv.set_px(x, y, cv.c("stone", 0))
            else:
                mortar = (ry_w % 3 == 0) or ((x + (ry_w // 3) * 4) % 6 == 0)
                u = dx / rx_out
                idx = 4 if u < -0.2 else (3 if u < 0.35 else 2)
                if mortar:
                    idx = max(1, idx - 1)
                cv.set_px(x, y, cv.c("stone", idx))

    # 2) Fill interior stairwell pit & top parapet coping ring (with entry opening at upper-left!)
    for y in range(6, 40):
        for x in range(4, 46):
            d_out = ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
            if d_out > 1.0:
                continue
            d_in = ((x - cx) / rx_in) ** 2 + ((y - cy) / ry_in) ** 2
            ang = math.degrees(math.atan2(y - cy, x - cx))  # -180..180; -155..-115 is top-left entry!
            in_entry_gap = (-158.0 <= ang <= -116.0)

            if d_in >= 1.0:
                if d_out >= 0.88:
                    cv.set_px(x, y, cv.c("stone", 0))
                elif in_entry_gap:
                    # Paved stone entry landing threshold stepping into stairwell!
                    if abs(ang + 158.0) < 4.5 or abs(ang + 116.0) < 4.5:
                        cv.set_px(x, y, cv.c("stone", 1))
                    else:
                        cv.set_px(x, y, cv.c("stone", 5 if (x + y) % 4 else 4))
                elif d_in <= 1.14:
                    cv.set_px(x, y, cv.c("stone", 0))
                else:
                    # Lit 3/4 stone parapet top coping ring!
                    joint = int((ang + 180.0) // 22.5) != int((ang + 182.0) // 22.5)
                    idx = 6 if (y < cy and x < cx) else (5 if y < cy + 6 else 4)
                    if joint:
                        idx = 2
                    cv.set_px(x, y, cv.c("stone", idx))
            else:
                # Inside the stairwell shaft!
                # Central stone newel column (r_newel ~ 3.5)
                d_newel = math.hypot((x - cx), (y - (cy + 1.0)) * 1.25)
                if d_newel <= 3.8:
                    continue  # drawn cleanly on top after steps!

                # Clockwise spiral steps starting at ang = -155° -> -90° -> 0° -> +90° -> +165° (abyss!)
                rel = (ang + 155.0) % 360.0
                # Also account for inner vertical wall drop on north side of pit
                # Check if north inner wall is visible above recessed steps
                step_idx = int(rel // 28.0)  # 0..12
                if step_idx >= 8:
                    # Deep pitch-dark abyss!
                    cv.set_px(x, y, cv.c("ink", 0) if step_idx >= 9 else cv.c("kuro", 0))
                else:
                    # Curved stone steps descending clockwise into darkness
                    riser = (rel % 28.0) < 4.5
                    shade_map = (
                        ("stone", 5),
                        ("stone", 5),
                        ("stone", 4),
                        ("stone", 3),
                        ("flagstone", 2),
                        ("pavement", 2),
                        ("pavement", 1),
                        ("kuro", 1),
                    )
                    rmp, r_i = shade_map[step_idx]
                    if riser:
                        cv.set_px(x, y, cv.c("kuro", 0 if step_idx >= 4 else 1))
                    else:
                        cv.set_px(x, y, cv.c(rmp, r_i))

    # 3) Central cylindrical stone newel post rising up center of stairwell (cx=24, y_top=16)
    cv.cylinder34(24, 16, 4, 2, 13, "stone", seed=49)

    # 4) Wrought-iron dungeon torch post mounted on front-left parapet pier (x=9..12, y=7..28)
    # Iron base plate on parapet
    cv.fill_ellipse(10, 27, 2.5, 1.5, cv.c("kuro", 0))
    cv.vline(10, 14, 27, cv.c("kuro", 0))
    cv.vline(11, 14, 27, cv.c("steel", 4))
    # Torch basket at y=11..15
    cv.fill_rect(9, 12, 4, 3, cv.c("kuro", 1))
    cv.hline(8, 13, 12, cv.c("steel", 4))
    # Bright flickering orange-yellow torch flame (y=5..12)
    cv.flame(10, 12, 7, "orange", "yellow")
    cv.set_px(10, 9, cv.c("cream", 6))
    # Warm torchlight cast onto adjacent parapet & top steps
    for lx, ly in ((13, 17), (14, 16), (15, 16), (9, 28), (11, 28)):
        cv.set_px(lx, ly, cv.c("cream", 5))
    return cv


# ---------------------------------------------------------------------------
# Metadata & Execution
# ---------------------------------------------------------------------------
ITEMS_SPEC: list[tuple[dict, object]] = [
    (
        {
            "id": "bd-v8-dng-floor-pressure-plate-rune",
            "name": "황동 톱니와 룬 문양 석조 압력발판",
            "desc": "네 모서리 황동 톱니 볼트와 호박빛 기하 룬이 새겨진 함몰식 석조 바닥 스위치 발판",
            "w": 2,
            "h": 2,
            "foot_h": 0,
            "mode": "decal",
            "gate_kind": "other",
            "dungeon_themes": ["labyrinth", "temple", "pyramid", "castle"],
            "tags": ["압력발판", "바닥스위치", "룬발판", "던전기믹", "석조장치"],
        },
        make_floor_pressure_plate_rune,
    ),
    (
        {
            "id": "bd-v8-dng-retracted-floor-spike-trap",
            "name": "강철 격자 위로 돋아난 창날 바닥함정",
            "desc": "리벳 박힌 흑철 바닥 격자 아홉 구멍에서 예리한 강철 창날이 솟구친 관통 함정",
            "w": 2,
            "h": 2,
            "foot_h": 0,
            "mode": "decal",
            "gate_kind": "other",
            "dungeon_themes": ["castle", "catacomb", "labyrinth", "sewer"],
            "tags": ["가시함정", "바닥함정", "강철격자", "창날트랩", "지하미궁"],
        },
        make_retracted_floor_spike_trap,
    ),
    (
        {
            "id": "bd-v8-dng-gear-lever-mechanism-box",
            "name": "황동 톱니바퀴와 붉은 손잡이 기관레버",
            "desc": "석조 받침 위 주철 기어함 사이로 황동 톱니가 맞물린 붉은 구형 손잡이 작동기",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "dungeon_themes": ["mine", "castle", "sewer", "tower"],
            "tags": ["기관장치", "톱니바퀴", "작동손잡이", "기계함", "던전퍼즐"],
        },
        make_gear_lever_mechanism_box,
    ),
    (
        {
            "id": "bd-v8-dng-gargoyle-flame-thrower-head",
            "name": "불씨 머금은 화염함정 석조 가고일주",
            "desc": "벌어진 악마 조각상 아가리 속에서 주홍빛 화염 불씨가 이글거리는 화염 방사 석주",
            "w": 1,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "dungeon_themes": ["volcano", "castle", "pyramid", "catacomb"],
            "tags": ["가고일상", "화염함정", "불꽃석주", "방어기믹", "악마부조"],
        },
        make_gargoyle_flame_thrower_head,
    ),
    (
        {
            "id": "bd-v8-dng-heavy-boss-skull-door",
            "name": "황금 뿔해골 부조 사슬 보스방 대철문",
            "desc": "두꺼운 석조 아치 아래 쇠사슬이 교차하고 황금 뿔해골 문고리가 달린 보스방 철문",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "dungeon_themes": ["castle", "catacomb", "otherworld", "volcano"],
            "tags": ["보스방문", "대철문", "해골부조", "사슬문", "성채관문"],
        },
        make_heavy_boss_skull_door,
    ),
    (
        {
            "id": "bd-v8-dng-dwarven-mithril-gear-vault",
            "name": "원형 톱니 자물쇠 드워프 미스릴 금고문",
            "desc": "청록 기하 문양이 빛나는 절석 문틀에 황동 동심원 톱니 바퀴를 맞춘 미스릴 금고문",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "dungeon_themes": ["mine", "tower", "castle"],
            "tags": ["금고문", "미스릴문", "드워프금고", "톱니자물쇠", "보물고"],
        },
        make_dwarven_mithril_gear_vault,
    ),
    (
        {
            "id": "bd-v8-dng-minecart-gold-ore-full",
            "name": "금광석 원석 가득 실은 무쇠 광산수레",
            "desc": "강철 바퀴 달린 리벳 무쇠 광차 안에 반짝이는 황금 광맥 원석과 수정이 수북한 수레",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "dungeon_themes": ["mine", "cave", "volcano"],
            "tags": ["광산수레", "금광석", "무쇠광차", "황금원석", "갱도소품"],
        },
        make_minecart_gold_ore_full,
    ),
    (
        {
            "id": "bd-v8-dng-minecart-explosive-barrels",
            "name": "도화선 달린 붉은 화약통 갱도 폭파광차",
            "desc": "붉게 칠한 화약 나무통 두 개와 발파기 및 불꽃 튀는 도화선을 실은 무쇠 폭파광차",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "dungeon_themes": ["mine", "cave"],
            "tags": ["폭파광차", "화약수레", "도화선", "갱도폭약", "광산기믹"],
        },
        make_minecart_explosive_barrels,
    ),
    (
        {
            "id": "bd-v8-dng-chained-skeleton-pillar",
            "name": "녹슨 쇠사슬 감긴 지하감옥 유골 석주",
            "desc": "균열 간 지하 석주 둘레에 붉게 녹슨 쇠사슬이 감기고 기둥 밑에 백골이 기댄 기둥",
            "w": 1,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "dungeon_themes": ["catacomb", "castle", "sewer"],
            "tags": ["유골석주", "지하묘지기둥", "쇠사슬기둥", "백골유해", "감옥기둥"],
        },
        make_chained_skeleton_pillar,
    ),
    (
        {
            "id": "bd-v8-dng-iron-brazier-soul-blue",
            "name": "푸른 영혼불꽃 타오르는 지하묘지 화로",
            "desc": "가시 돋친 연철 삼각 화로 바구니 위로 서늘한 청록빛 영혼 불꽃이 일렁이는 화로",
            "w": 1,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "dungeon_themes": ["catacomb", "ice", "tower", "otherworld"],
            "tags": ["영혼화로", "푸른불꽃", "지하묘지조명", "연철화로", "마법불빛"],
        },
        make_iron_brazier_soul_blue,
    ),
    (
        {
            "id": "bd-v8-dng-iron-brazier-hellfire-red",
            "name": "주홍 업화 타오르는 뿔장식 성채 화로",
            "desc": "양옆에 뿔 장식이 달린 묵직한 무쇠 화로에서 맹렬한 주홍빛 업화가 솟구치는 화로",
            "w": 1,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "dungeon_themes": ["volcano", "castle", "otherworld"],
            "tags": ["성채화로", "업화불꽃", "뿔장식화로", "화산조명", "무쇠화로"],
        },
        make_iron_brazier_hellfire_red,
    ),
    (
        {
            "id": "bd-v8-dng-cracked-pillar-ruin-pair",
            "name": "상단 부러지고 넝쿨 감긴 신전 열주쌍",
            "desc": "푸른 덩굴이 감긴 온전한 석회암 기둥과 허리가 꺾여 원통 석재가 굴러떨어진 열주쌍",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "dungeon_themes": ["temple", "labyrinth", "forest", "swamp"],
            "tags": ["신전열주", "부러진기둥", "폐허석주", "덩굴기둥", "고대유적"],
        },
        make_cracked_pillar_ruin_pair,
    ),
    (
        {
            "id": "bd-v8-dng-frozen-crystal-hero-statue",
            "name": "투명한 빙하 얼음 속에 갇힌 고대전사상",
            "desc": "각진 청백색 만년빙 수정 기둥 내부에 대검을 짚고 선 고대 무사의 형상이 비치는 얼음상",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "dungeon_themes": ["ice", "cave"],
            "tags": ["얼음석상", "빙하수정", "고대전사상", "설원던전", "결빙기둥"],
        },
        make_frozen_crystal_hero_statue,
    ),
    (
        {
            "id": "bd-v8-dng-sand-hourglass-switch-pillar",
            "name": "황금 모래 흐르는 시간제한 모래시계주",
            "desc": "사암과 황동 기둥 틀 사이의 대형 유리관 속으로 황금빛 모래가 가늘게 흐르는 퍼즐 기둥",
            "w": 1,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "dungeon_themes": ["pyramid", "tower", "temple"],
            "tags": ["모래시계", "시간제한기믹", "사암기둥", "황동퍼즐", "고대신전"],
        },
        make_sand_hourglass_switch_pillar,
    ),
    (
        {
            "id": "bd-v8-dng-poison-spore-pod-nest",
            "name": "보랏빛 독안개 포자주머니 미궁 식충둥지",
            "desc": "가시 돋친 녹색 뿌리 덩굴에 감싸인 채 청록 독안개를 뿜어내는 자줏빛 포자주머니 군락",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "organic",
            "dungeon_themes": ["swamp", "forest", "cave", "sewer"],
            "tags": ["독포자", "식충둥지", "독안개", "늪지함정", "기생식물"],
        },
        make_poison_spore_pod_nest,
    ),
    (
        {
            "id": "bd-v8-dng-spider-cocoon-web-cluster",
            "name": "거미줄 고치와 부러진 방패 동굴 군락",
            "desc": "바위 사이에 얽힌 하얀 거미줄에 매달린 고치와 백골 및 찌그러진 철방패가 엉킨 군락",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "organic",
            "dungeon_themes": ["cave", "forest", "catacomb"],
            "tags": ["거미줄군락", "거미고치", "부러진방패", "동굴위험물", "생태흔적"],
        },
        make_spider_cocoon_web_cluster,
    ),
    (
        {
            "id": "bd-v8-dng-stone-sarcophagus-king-gold",
            "name": "황금 가면과 성검 부조 지하왕릉 석관",
            "desc": "청금석 띠를 두른 사암 덮개 위에 황금 왕 가면과 성검 부조를 새긴 지하왕릉 석관",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "dungeon_themes": ["pyramid", "catacomb", "temple"],
            "tags": ["왕릉석관", "황금가면", "사암관", "고대무덤", "지하묘지"],
        },
        make_stone_sarcophagus_king_gold,
    ),
    (
        {
            "id": "bd-v8-dng-alchemy-abandoned-camp",
            "name": "부서진 약상자와 마도서 선행탐색대 흔적",
            "desc": "해진 천막 위에 푸른 물약병 든 부서진 상자와 배낭 및 불 꺼진 등불과 마도서가 남은 흔적",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "dungeon_themes": ["cave", "mine", "labyrinth", "sewer"],
            "tags": ["탐색대흔적", "마도서", "연금약상자", "야영잔해", "모험배낭"],
        },
        make_alchemy_abandoned_camp,
    ),
    (
        {
            "id": "bd-v8-dng-obsidian-lava-anvil-forge",
            "name": "마그마 열기 품은 화산 심층 흑요석 모루",
            "desc": "용암 줄기가 흐르는 현무암 연단 위에서 화염 기하 문양이 빛나는 칠흑빛 흑요석 모루",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "dungeon_themes": ["volcano", "otherworld", "mine"],
            "tags": ["흑요석모루", "용암대장간", "화산모루", "마그마연단", "고대단조대"],
        },
        make_obsidian_lava_anvil_forge,
    ),
    (
        {
            "id": "bd-v8-dng-spiral-abyss-stair-well",
            "name": "심층 계층으로 감겨 내려가는 나선 계단구",
            "desc": "횃불 기둥이 선 원형 돌난간 안쪽으로 돌계단이 칠흑 같은 심연을 향해 감겨 내려가는 입구",
            "w": 3,
            "h": 3,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "structure",
            "dungeon_themes": ["labyrinth", "catacomb", "tower", "castle"],
            "tags": ["나선계단구", "심연계단", "지하통로", "원형석난간", "심층진입구"],
        },
        make_spiral_abyss_stair_well,
    ),
]


def main() -> None:
    ramps, allowed_rgb, _ = load_ramps("fable-city.json")
    meta_items: list[dict] = []
    reports: list[dict] = []

    req_keys = {"id", "name", "desc", "w", "h", "foot_h", "mode", "gate_kind", "dungeon_themes", "tags"}
    seen_descs: set[str] = set()
    latin_any = re.compile(r"[A-Za-z]")

    for meta, builder in ITEMS_SPEC:
        if set(meta.keys()) != req_keys:
            raise RuntimeError(f"Key mismatch on {meta.get('id')}: {set(meta.keys())}")
        if meta["mode"] == "decal" and meta["foot_h"] != 0:
            raise RuntimeError(f"Decal must have foot_h=0: {meta['id']}")
        if meta["desc"] in seen_descs:
            raise RuntimeError(f"Duplicate desc on {meta['id']}")
        seen_descs.add(meta["desc"])
        for t in meta["tags"]:
            if latin_any.search(t):
                raise RuntimeError(f"ASCII letter in tag '{t}' on {meta['id']}")
        hay = " ".join([meta["name"], meta["desc"], *meta["tags"]])
        for fw in EXTRA_FORBIDDEN:
            if fw in hay:
                raise RuntimeError(f"Extra forbidden word '{fw}' in {meta['id']}: {hay}")

        cv: Canvas = builder(ramps)
        if (cv.w, cv.h) != (meta["w"] * 16, meta["h"] * 16):
            raise RuntimeError(f"Size mismatch on {meta['id']}: {(cv.w, cv.h)}")
        rep = save_and_verify(cv, PIECES_DIR, meta["id"], allowed_rgb, min_colors=8)
        reports.append(rep)
        meta_items.append(meta)

    validate_worker_meta(meta_items, 20, "beodeul_city")
    OUT_BASE.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps(meta_items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"[W15 OK] Generated {len(reports)} verified sprites -> {PIECES_DIR}")
    for r in reports:
        print(f"  - {r['id']} ({r['width']}x{r['height']}, {r['colors']} colors, sha={r['sha']})")
    print(f"[W15 META OK] {META_PATH}")


if __name__ == "__main__":
    main()
