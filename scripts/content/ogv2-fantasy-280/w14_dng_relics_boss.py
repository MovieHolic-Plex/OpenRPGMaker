#!/usr/bin/env python3
"""Worker W14 — `fantasy-ogv2-280` Track 4A (`beodeul_city` Dungeon Relics, Boss Seals,
Magic Circles, Legendary Pedestals & Treasure Hoards — 20 sprites).

Generates:
  - `tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-*.png` (20 sprites)
  - `tiledata/fantasy-ogv2-280/track4-dungeon/meta_w14.json`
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
OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-280" / "track4-dungeon"
PIECES_DIR = OUT_DIR / "pieces"
META_PATH = OUT_DIR / "meta_w14.json"

BEODEUL_RESERVED_WORDS = (
    "물이 솟는 돌 샘",
    "봉인 제단",
    "쪽지",
    "기록부",
    "장부",
    "기록장",
)


# ---------------------------------------------------------------------------
# Shared pixel-art helper primitives
# ---------------------------------------------------------------------------

def ring_ellipse(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    thick: float,
    col: Color,
) -> None:
    x0 = max(0, int(math.floor(cx - rx - thick - 1)))
    x1 = min(cv.w - 1, int(math.ceil(cx + rx + thick + 1)))
    y0 = max(0, int(math.floor(cy - ry - thick - 1)))
    y1 = min(cv.h - 1, int(math.ceil(cy + ry + thick + 1)))
    rxi = max(0.5, rx - thick)
    ryi = max(0.5, ry - thick)
    rxo = rx + thick * 0.35
    ryo = ry + thick * 0.35
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            do = ((x - cx) / rxo) ** 2 + ((y - cy) / ryo) ** 2
            di = ((x - cx) / rxi) ** 2 + ((y - cy) / ryi) ** 2
            if do <= 1.0 <= di:
                cv.set_px(x, y, col)


def add_outer_contour(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    dark_col: Color,
) -> None:
    """Place a 1px material-native dark contour on transparent neighbors around drawn shapes."""
    pts: list[tuple[int, int]] = []
    for y in range(max(0, y0), min(cv.h, y1 + 1)):
        for x in range(max(0, x0), min(cv.w, x1 + 1)):
            if cv.get_px(x, y)[3] != 0:
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < cv.w and 0 <= ny < cv.h and cv.get_px(nx, ny)[3] == 255:
                    pts.append((x, y))
                    break
    for x, y in pts:
        cv.set_px(x, y, dark_col)


def scatter_moss(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    seed: int = 41,
    mod: int = 7,
) -> None:
    for y in range(max(0, y0), min(cv.h, y1 + 1)):
        for x in range(max(0, x0), min(cv.w, x1 + 1)):
            cur = cv.get_px(x, y)
            if cur[3] == 0:
                continue
            h = h2d(x, y, seed)
            if h % mod == 0:
                idx = 4 if (x + y) % 3 == 0 else (3 if h % 2 == 0 else 2)
                cv.set_px(x, y, cv.c("moss", idx))
                if x + 1 <= x1 and cv.get_px(x + 1, y)[3] == 255 and (h // 7) % 2 == 0:
                    cv.set_px(x + 1, y, cv.c("foliage", 3))


def draw_sparkle(cv: Canvas, cx: int, cy: int, core: Color, arm: Color, r: int = 2) -> None:
    for d in range(-r, r + 1):
        if d != 0:
            cv.set_px(cx + d, cy, arm)
            cv.set_px(cx, cy + d, arm)
    cv.set_px(cx, cy, core)


def draw_orb(cv: Canvas, cx: float, cy: float, r: float, ramp: str, dark_ramp: str | None = None) -> None:
    dr = dark_ramp or ramp
    ri = int(math.ceil(r + 1))
    icx, icy = int(round(cx)), int(round(cy))
    for y in range(icy - ri, icy + ri + 1):
        for x in range(icx - ri, icx + ri + 1):
            d2 = ((x - cx) / r) ** 2 + ((y - cy) / r) ** 2
            if d2 <= 1.0:
                if d2 > 0.72:
                    col = cv.c(dr, 0)
                else:
                    lx = (x - (cx - r * 0.35)) / r
                    ly = (y - (cy - r * 0.35)) / r
                    ld = math.hypot(lx, ly)
                    if ld < 0.38:
                        col = cv.c("white", 6)
                    elif ld < 0.78:
                        col = cv.c(ramp, 5)
                    elif ld < 1.18:
                        col = cv.c(ramp, 4)
                    else:
                        col = cv.c(ramp, 2)
                cv.set_px(x, y, col)


def draw_stepped_plinth(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    ramp: str = "stone",
    seed: int = 13,
) -> None:
    cv.box34(x0, y0, w, top_h, front_h, ramp, seed=seed, grain="stone", bevel=True)


def draw_skull_mini(cv: Canvas, cx: int, cy: int, ramp: str = "cream", eye_col: Color | None = None) -> None:
    """Crisp 5x5 miniature skull motif."""
    ec = eye_col or cv.c("ink", 0)
    cv.fill_rect(cx - 2, cy - 2, 5, 3, cv.c(ramp, 5))
    cv.hline(cx - 1, cx + 1, cy - 2, cv.c("white", 6))
    cv.fill_rect(cx - 1, cy + 1, 3, 2, cv.c(ramp, 3))
    cv.set_px(cx - 1, cy - 1, ec)
    cv.set_px(cx + 1, cy - 1, ec)
    cv.set_px(cx, cy + 1, cv.c(ramp, 1))


# ---------------------------------------------------------------------------
# 20 Iconic Dungeon Sprites
# ---------------------------------------------------------------------------

def build_01_arcane_teleport_circle_cyan(ramps: dict[str, list[Color]]) -> Canvas:
    """1. `bd-v8-dng-arcane-teleport-circle-cyan` (3x3 = 48x48, decal)."""
    cv = Canvas(3, 3, ramps)
    cx, cy = 23.5, 24.0
    rx, ry = 21.0, 19.0

    # Recessed dark arcane floor channel under outer & inner rings (100% opaque, crisp edge)
    ring_ellipse(cv, cx, cy, rx, ry, 4.2, cv.c("navy", 0))
    ring_ellipse(cv, cx, cy, rx - 0.8, ry - 0.7, 2.8, cv.c("tile", 1))
    ring_ellipse(cv, cx, cy, 12.2, 11.0, 2.4, cv.c("navy", 1))
    cv.fill_ellipse(cx, cy, 6.8, 6.2, cv.c("teal", 1))

    # Outer golden-bronze & luminous cyan double ring
    ring_ellipse(cv, cx, cy, rx - 0.5, ry - 0.5, 1.1, cv.c("yellow", 3))
    ring_ellipse(cv, cx, cy, rx - 1.3, ry - 1.2, 1.0, cv.c("glass", 5))
    ring_ellipse(cv, cx, cy, 15.8, 14.3, 1.1, cv.c("teal", 4))
    ring_ellipse(cv, cx, cy, 11.5, 10.4, 1.1, cv.c("yellow", 4))

    # 8-pointed geometric star (two 4-point polygons inscribed inside the mid ring)
    for rot_deg, col_line, col_hi in ((0.0, cv.c("teal", 4), cv.c("glass", 6)), (45.0, cv.c("yellow", 4), cv.c("yellow", 5))):
        pts: list[tuple[int, int]] = []
        for k in range(4):
            ang = math.radians(rot_deg + k * 90.0)
            px = int(round(cx + 15.0 * math.cos(ang)))
            py = int(round(cy + 13.5 * math.sin(ang)))
            pts.append((px, py))
        for k in range(4):
            x0, y0 = pts[k]
            x1, y1 = pts[(k + 1) % 4]
            cv.line(x0, y0, x1, y1, cv.c("navy", 0), thick=2)
        for k in range(4):
            x0, y0 = pts[k]
            x1, y1 = pts[(k + 1) % 4]
            cv.line(x0, y0, x1, y1, col_line)
        for px, py in pts:
            cv.fill_rect(px - 1, py - 1, 2, 2, col_hi)

    # 12 non-Latin pixel rune glyphs along the outer arcane band (pure dot/tick geometry)
    for i in range(12):
        ang = math.radians(i * 30.0 + 15.0)
        gx = int(round(cx + 18.0 * math.cos(ang)))
        gy = int(round(cy + 16.3 * math.sin(ang)))
        cv.set_px(gx, gy, cv.c("glass", 6))
        cv.set_px(gx + (1 if i % 2 == 0 else -1), gy, cv.c("teal", 5))
        cv.set_px(gx, gy + (1 if i % 3 == 0 else -1), cv.c("blue", 5))

    # 4 cardinal golden keystone medallions (N, S, E, W)
    for kx, ky in ((23, 5), (23, 42), (3, 24), (43, 24)):
        cv.fill_rect(kx - 1, ky - 1, 3, 3, cv.c("yellow", 1))
        cv.fill_rect(kx - 1, ky - 1, 2, 2, cv.c("yellow", 5))
        cv.set_px(kx, ky, cv.c("glass", 6))

    # Radiant cyan-white teleportation core
    cv.fill_ellipse(cx, cy, 5.4, 4.8, cv.c("teal", 3))
    cv.fill_ellipse(cx, cy, 3.8, 3.4, cv.c("glass", 5))
    cv.fill_ellipse(cx, cy, 2.2, 2.0, cv.c("glass", 6))
    draw_sparkle(cv, 24, 24, cv.c("white", 6), cv.c("yellow", 5), r=3)
    return cv


def build_02_crimson_summon_pentagram(ramps: dict[str, list[Color]]) -> Canvas:
    """2. `bd-v8-dng-crimson-summon-pentagram` (3x3 = 48x48, decal)."""
    cv = Canvas(3, 3, ramps)
    cx, cy = 23.5, 25.0
    rx, ry = 19.5, 16.5

    # Scorched dark-iron & obsidian inscribed floor plate rim
    ring_ellipse(cv, cx, cy, rx + 0.8, ry + 0.8, 4.0, cv.c("kuro", 0))
    ring_ellipse(cv, cx, cy, rx, ry, 2.8, cv.c("maple", 1))
    ring_ellipse(cv, cx, cy, 11.2, 9.5, 2.0, cv.c("kuro", 1))
    cv.fill_ellipse(cx, cy, 6.2, 5.2, cv.c("maple", 0))

    # Glowing crimson-orange double ritual circle
    ring_ellipse(cv, cx, cy, rx - 0.3, ry - 0.3, 1.0, cv.c("red", 4))
    ring_ellipse(cv, cx, cy, rx - 2.2, ry - 1.9, 1.0, cv.c("orange", 4))
    ring_ellipse(cv, cx, cy, 10.6, 9.0, 1.0, cv.c("red", 3))

    # 6-pointed ritual star (two interlocking triangles in 3/4 projection)
    for base_deg, line_c in ((-90.0, cv.c("red", 4)), (90.0, cv.c("orange", 4))):
        tri = [
            (
                int(round(cx + 15.8 * math.cos(math.radians(base_deg + k * 120.0)))),
                int(round(cy + 13.4 * math.sin(math.radians(base_deg + k * 120.0)))),
            )
            for k in range(3)
        ]
        for k in range(3):
            cv.line(tri[k][0], tri[k][1], tri[(k + 1) % 3][0], tri[(k + 1) % 3][1], cv.c("maple", 0), thick=2)
        for k in range(3):
            cv.line(tri[k][0], tri[k][1], tri[(k + 1) % 3][0], tri[(k + 1) % 3][1], line_c)
        for px, py in tri:
            cv.set_px(px, py, cv.c("yellow", 5))

    # Crimson-gold non-Latin ritual rune dots along ring
    for i in range(12):
        ang = math.radians(i * 30.0)
        gx = int(round(cx + 17.5 * math.cos(ang)))
        gy = int(round(cy + 14.8 * math.sin(ang)))
        cv.set_px(gx, gy, cv.c("yellow", 5) if i % 2 == 0 else cv.c("orange", 5))
        cv.set_px(gx, gy + 1, cv.c("red", 3))

    # Abyssal flame sigil at center
    cv.fill_ellipse(cx, cy, 4.6, 3.8, cv.c("red", 2))
    cv.fill_ellipse(cx, cy, 3.0, 2.5, cv.c("orange", 4))
    draw_sparkle(cv, 24, 25, cv.c("yellow", 5), cv.c("red", 5), r=2)

    # Four corner dark-iron ritual braziers/candles in crisp 3/4 view
    for bx, by in ((7, 13), (40, 13), (6, 39), (41, 39)):
        # Iron tripod/bowl
        cv.fill_ellipse(bx, by + 1, 3.4, 2.0, cv.c("kuro", 0))
        cv.fill_rect(bx - 3, by - 2, 7, 3, cv.c("kuro", 2))
        cv.hline(bx - 2, bx + 2, by - 2, cv.c("steel", 4))
        cv.fill_rect(bx - 3, by - 3, 1, 4, cv.c("kuro", 0))
        cv.fill_rect(bx + 3, by - 3, 1, 4, cv.c("kuro", 0))
        # Wax & crimson-amber ritual flame
        cv.fill_rect(bx - 1, by - 4, 3, 2, cv.c("cream", 4))
        cv.flame(bx, by - 4, 6, outer_ramp="red", core_ramp="yellow")
        cv.set_px(bx, by - 6, cv.c("orange", 5))
    return cv


def build_03_sword_in_stone_excalibur(ramps: dict[str, list[Color]]) -> Canvas:
    """3. `bd-v8-dng-sword-in-stone-excalibur` (2x3 = 32x48, prop)."""
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(15.5, 42.0, 13.0, 4.2)

    # Stepped sanctuary stone plinth (x=3..28, y=32..44)
    draw_stepped_plinth(cv, 3, 33, 26, 6, 6, ramp="stone", seed=21)
    draw_stepped_plinth(cv, 6, 29, 20, 5, 5, ramp="concrete", seed=33)
    # Sacred teal rune dots on front plinth face
    for rx in (9, 15, 22):
        cv.set_px(rx, 41, cv.c("teal", 4))
        cv.set_px(rx + 1, 41, cv.c("glass", 6))

    # Sculpted 3/4 cleft mossy sanctuary boulder (x=6..25, y=19..33)
    for y in range(19, 34):
        ry_u = (y - 26.5) / 7.8
        hw = 9.8 * math.sqrt(max(0.08, 1.0 - ry_u * ry_u * 0.82))
        for x in range(int(15.5 - hw), int(15.5 + hw) + 1):
            edge = x <= int(15.5 - hw) or x >= int(15.5 + hw) or y == 19 or y == 33
            if edge:
                col = cv.c("stone", 0)
            elif y < 25:
                # Lit 3/4 top facets of boulder
                col = cv.c("stone", 6 if x < 15 else 5)
            elif x < 12:
                col = cv.c("stone", 4)
            elif x > 19 or y > 30:
                col = cv.c("stone", 2)
            else:
                col = cv.c("stone", 3)
            cv.set_px(x, y, col)

    # Lush ancient moss patches & tiny white sanctuary blossoms on boulder & steps
    scatter_moss(cv, 4, 21, 14, 38, seed=71, mod=4)
    scatter_moss(cv, 18, 28, 27, 42, seed=89, mod=5)
    cv.set_px(8, 35, cv.c("white", 6))
    cv.set_px(9, 35, cv.c("yellow", 4))
    cv.set_px(23, 36, cv.c("white", 6))

    # Glowing golden-cyan cleft fissure where the holy blade enters the rock (y=22..26)
    cv.hline(11, 20, 24, cv.c("ink", 0))
    cv.hline(12, 19, 23, cv.c("yellow", 4))
    cv.set_px(13, 24, cv.c("glass", 6))
    cv.set_px(18, 24, cv.c("glass", 6))

    # Excalibur blade plunged vertically into cleft (x=13..18, y=12..24)
    cv.vline(13, 12, 23, cv.c("steel", 0))
    cv.vline(14, 12, 24, cv.c("white", 6))
    cv.vline(15, 12, 24, cv.c("glass", 5))
    cv.vline(16, 12, 24, cv.c("coolwhite", 5))
    cv.vline(17, 12, 24, cv.c("coolwhite", 3))
    cv.vline(18, 12, 23, cv.c("steel", 0))

    # Sweeping winged golden crossguard (x=8..23, y=9..13)
    cv.fill_rect(8, 10, 16, 3, cv.c("yellow", 0))
    cv.hline(9, 22, 10, cv.c("yellow", 5))
    cv.hline(10, 21, 11, cv.c("yellow", 4))
    cv.hline(11, 20, 12, cv.c("orange", 3))
    # Upturned wing tips
    cv.set_px(8, 9, cv.c("yellow", 5))
    cv.set_px(9, 9, cv.c("cream", 6))
    cv.set_px(23, 9, cv.c("yellow", 4))
    cv.set_px(22, 9, cv.c("yellow", 5))
    # Crossguard central sapphire/cyan jewel
    cv.fill_rect(15, 10, 2, 2, cv.c("glass", 6))
    cv.set_px(15, 11, cv.c("blue", 4))

    # Royal blue grip & jeweled golden pommel (x=14..17, y=2..9)
    cv.fill_rect(14, 5, 4, 5, cv.c("navy", 0))
    cv.fill_rect(15, 5, 2, 5, cv.c("blue", 4))
    cv.set_px(15, 7, cv.c("yellow", 5))
    # Ornate round golden pommel
    cv.fill_rect(14, 2, 4, 3, cv.c("yellow", 0))
    cv.fill_rect(14, 2, 3, 2, cv.c("yellow", 5))
    cv.set_px(15, 2, cv.c("white", 6))
    cv.set_px(16, 3, cv.c("blue", 4))

    # Holy light motes gleaming around hilt & fissure
    draw_sparkle(cv, 10, 16, cv.c("white", 6), cv.c("yellow", 5), r=1)
    draw_sparkle(cv, 21, 18, cv.c("white", 6), cv.c("glass", 6), r=1)
    return cv


def build_04_boss_chained_seal_monolith(ramps: dict[str, list[Color]]) -> Canvas:
    """4. `bd-v8-dng-boss-chained-seal-monolith` (3x3 = 48x48, foot_h=2, prop)."""
    cv = Canvas(3, 3, ramps)
    cv.ground_shadow(23.5, 41.0, 20.5, 5.5)

    # Dark obsidian ritual dais (x=4..43, y=25..45)
    cv.box34(4, 26, 40, 13, 6, "pavement", seed=44, grain="stone", bevel=True)
    # Recessed dark crimson-veined seal floor inside dais top
    cv.fill_rect(8, 28, 32, 9, cv.c("kuro", 1))
    cv.hline(8, 39, 28, cv.c("kuro", 0))
    cv.line(10, 30, 37, 35, cv.c("maple", 2))
    cv.line(37, 30, 10, 35, cv.c("maple", 2))

    # Back two corner iron anchor bollards (drawn before monolith)
    for ax, ay in ((8, 25), (39, 25)):
        cv.fill_rect(ax - 2, ay - 3, 5, 6, cv.c("kuro", 0))
        cv.fill_rect(ax - 1, ay - 2, 3, 4, cv.c("steel", 3))
        cv.hline(ax - 1, ax + 1, ay - 2, cv.c("steel", 5))

    # Back 2 taut iron chains from back bollards up to monolith waist
    for (x0, y0, x1, y1) in ((9, 24, 17, 16), (38, 24, 30, 16)):
        cv.line(x0, y0, x1, y1, cv.c("kuro", 0), thick=2)
        steps = 9
        for i in range(steps + 1):
            px = int(round(x0 + (x1 - x0) * i / steps))
            py = int(round(y0 + (y1 - y0) * i / steps))
            cv.set_px(px, py, cv.c("steel", 5 if i % 2 == 0 else 2))

    # Towering tapered cracked obsidian monolith (x=15..32, y=3..35)
    # 3/4 pointed/beveled obsidian crown (y=3..10)
    crown_top = [(20, 3), (27, 3), (31, 8), (16, 8)]
    cv.fill_poly(crown_top, cv.c("kuro", 5))
    cv.hline(20, 27, 3, cv.c("kuro", 0))
    cv.line(16, 8, 20, 3, cv.c("kuro", 0))
    cv.line(31, 8, 27, 3, cv.c("kuro", 0))
    cv.hline(17, 30, 8, cv.c("kuro", 6))

    # Monolith body (x=15..32, y=9..35) with left lit plane & front/right shaded planes
    for y in range(9, 36):
        for x in range(15, 33):
            if x in (15, 32) or y == 35:
                col = cv.c("kuro", 0)
            elif x <= 18:
                col = cv.c("kuro", 4)
            elif x >= 29:
                col = cv.c("ink", 0)
            else:
                col = cv.c("kuro", 2 if (x + y) % 5 else 1)
            cv.set_px(x, y, col)

    # Pulsing crimson-violet demon seal core & jagged fissure cracks inside monolith
    cv.line(23, 10, 20, 18, cv.c("red", 4))
    cv.line(20, 18, 26, 25, cv.c("pink", 4))
    cv.line(26, 25, 22, 33, cv.c("red", 4))
    cv.line(27, 13, 23, 19, cv.c("pink", 3))
    # Central pulsing abyssal eye-core (cx=23.5, cy=19)
    cv.fill_ellipse(23.5, 19.0, 4.2, 5.2, cv.c("maple", 2))
    cv.fill_ellipse(23.5, 19.0, 2.8, 3.6, cv.c("red", 4))
    cv.fill_ellipse(23.5, 19.0, 1.5, 2.2, cv.c("pink", 5))
    cv.vline(23, 18, 20, cv.c("yellow", 5))
    cv.set_px(23, 19, cv.c("white", 6))

    # Heavy X-crossed iron chains binding monolith torso (y=13..29)
    for (x0, y0, x1, y1) in ((15, 14, 32, 26), (32, 14, 15, 26), (15, 21, 32, 21)):
        cv.line(x0, y0, x1, y1, cv.c("kuro", 0), thick=2)
        steps = 14
        for i in range(steps + 1):
            px = int(round(x0 + (x1 - x0) * i / steps))
            py = int(round(y0 + (y1 - y0) * i / steps))
            cv.set_px(px, py, cv.c("steel", 6 if i % 2 == 0 else 3))

    # Golden seal padlock medallion clasping the chain intersection at center-front
    cv.fill_rect(21, 19, 5, 5, cv.c("yellow", 0))
    cv.fill_rect(22, 20, 3, 3, cv.c("yellow", 5))
    cv.set_px(23, 21, cv.c("red", 4))

    # Front two taut chains stretching from monolith down to front corner bollards
    for (x0, y0, x1, y1) in ((16, 25, 8, 37), (31, 25, 39, 37)):
        cv.line(x0, y0, x1, y1, cv.c("kuro", 0), thick=2)
        steps = 11
        for i in range(steps + 1):
            px = int(round(x0 + (x1 - x0) * i / steps))
            py = int(round(y0 + (y1 - y0) * i / steps))
            cv.set_px(px, py, cv.c("steel", 5 if i % 2 == 0 else 2))

    # Front two corner iron anchor bollards (x=7, 40, y=34..42)
    for ax, ay in ((7, 38), (40, 38)):
        cv.fill_rect(ax - 2, ay - 4, 5, 7, cv.c("kuro", 0))
        cv.fill_rect(ax - 1, ay - 3, 3, 5, cv.c("steel", 4))
        cv.hline(ax - 1, ax + 1, ay - 3, cv.c("steel", 6))
        cv.set_px(ax, ay - 1, cv.c("red", 4))
    return cv


def build_05_dragon_treasure_gold_hoard(ramps: dict[str, list[Color]]) -> Canvas:
    """5. `bd-v8-dng-dragon-treasure-gold-hoard` (3x2 = 48x32, prop)."""
    cv = Canvas(3, 2, ramps)
    cv.ground_shadow(24.0, 25.5, 21.0, 5.0)

    # Sculpted 3-lobe 3/4 gold coin mountain (left lobe, tall center peak, right lobe)
    lobes = [
        (14.0, 21.5, 11.5, 7.2),
        (33.5, 22.0, 11.0, 6.8),
        (23.5, 19.5, 14.5, 9.5),
    ]
    for lcx, lcy, lrx, lry in lobes:
        for y in range(max(0, int(lcy - lry - 1)), min(cv.h, int(lcy + lry + 2))):
            for x in range(max(0, int(lcx - lrx - 1)), min(cv.w, int(lcx + lrx + 2))):
                d = ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2
                if d <= 1.0:
                    # Directional 3/4 coin texture
                    h = h2d(x, y, 55)
                    coin_edge = (y % 2 == 1 and (x + y) % 3 == 0)
                    if d > 0.85 and y >= lcy:
                        col = cv.c("yellow", 0)
                    elif (x - lcx) < -lrx * 0.15 and (y - lcy) < lry * 0.15:
                        col = cv.c("cream", 6) if h % 5 == 0 else cv.c("yellow", 5 if not coin_edge else 4)
                    elif (x - lcx) > lrx * 0.35 or (y - lcy) > lry * 0.45:
                        col = cv.c("orange", 2 if coin_edge else 3)
                    else:
                        col = cv.c("yellow", 4 if not coin_edge else 3)
                    cv.set_px(x, y, col)

    add_outer_contour(cv, 1, 8, 46, 30, cv.c("wood", 0))

    # Ornate magical sword plunged diagonally into peak of hoard (x=21..28, y=2..16)
    cv.line(26, 3, 22, 15, cv.c("steel", 0), thick=2)
    cv.line(25, 3, 21, 15, cv.c("white", 6))
    cv.line(26, 4, 22, 15, cv.c("glass", 5))
    # Sword golden crossguard & ruby pommel at top
    cv.line(22, 5, 29, 8, cv.c("yellow", 0), thick=2)
    cv.line(22, 5, 29, 8, cv.c("yellow", 5))
    cv.fill_rect(26, 1, 3, 3, cv.c("yellow", 0))
    cv.set_px(27, 2, cv.c("red", 5))

    # Tilted royal golden crown nestled on left slope (x=8..16, y=13..20)
    cv.fill_rect(8, 16, 8, 4, cv.c("yellow", 0))
    cv.fill_rect(9, 16, 6, 3, cv.c("yellow", 5))
    for px in (9, 12, 14):
        cv.set_px(px, 14, cv.c("yellow", 5))
        cv.set_px(px, 15, cv.c("yellow", 4))
    cv.set_px(10, 17, cv.c("red", 4))
    cv.set_px(13, 17, cv.c("blue", 4))

    # Golden chalice / holy grail standing on right slope (x=32..38, y=12..22)
    cv.fill_rect(33, 13, 5, 4, cv.c("yellow", 0))
    cv.fill_rect(34, 13, 3, 3, cv.c("yellow", 5))
    cv.hline(34, 36, 13, cv.c("red", 4))  # Ruby wine / gem inside rim
    cv.vline(35, 17, 20, cv.c("yellow", 4))
    cv.hline(33, 37, 21, cv.c("yellow", 5))
    cv.hline(33, 37, 22, cv.c("yellow", 0))

    # Scattered cut gems & pearl strand across hoard
    gems = [
        (17, 22, "red"),
        (25, 24, "blue"),
        (29, 19, "green"),
        (12, 24, "teal"),
        (39, 24, "red"),
    ]
    for gx, gy, gr in gems:
        cv.fill_rect(gx, gy, 3, 2, cv.c(gr, 0))
        cv.set_px(gx, gy, cv.c(gr, 5))
        cv.set_px(gx + 1, gy, cv.c("white", 6))
        cv.set_px(gx + 1, gy + 1, cv.c(gr, 3))

    # Pearl strand draping front
    for px, py in ((19, 25), (20, 26), (22, 27), (24, 27)):
        cv.set_px(px, py, cv.c("white", 6))

    draw_sparkle(cv, 20, 12, cv.c("white", 6), cv.c("yellow", 5), r=1)
    draw_sparkle(cv, 35, 9, cv.c("white", 6), cv.c("yellow", 5), r=1)
    return cv


def build_06_royal_vault_coin_chest_pile(ramps: dict[str, list[Color]]) -> Canvas:
    """6. `bd-v8-dng-royal-vault-coin-chest-pile` (2x2 = 32x32, prop)."""
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16.0, 25.5, 13.0, 4.5)

    # Thrown-back open arched lid at back (x=4..23, y=4..13)
    cv.fill_rect(4, 5, 20, 8, cv.c("steel", 0))
    cv.fill_rect(5, 6, 18, 6, cv.c("blue", 3))
    cv.hline(5, 22, 5, cv.c("coolwhite", 5))  # Mithril upper arch rim
    # Mithril vertical straps on lid
    for sx in (5, 13, 22):
        cv.vline(sx, 5, 12, cv.c("coolwhite", 5))
    # Dark crimson velvet lining inside open lid underside (y=10..13)
    cv.fill_rect(6, 10, 16, 3, cv.c("maple", 1))
    cv.hline(6, 21, 10, cv.c("coolwhite", 4))

    # Overflowing gold coins & gems inside open chest (x=5..22, y=11..17)
    for y in range(11, 17):
        for x in range(6, 22):
            h = h2d(x, y, 66)
            col = cv.c("white", 6) if h % 7 == 0 else cv.c("yellow", 5 if (x + y) % 2 == 0 else 4)
            cv.set_px(x, y, col)
    cv.fill_rect(10, 12, 2, 2, cv.c("green", 5))
    cv.fill_rect(17, 13, 2, 2, cv.c("red", 5))

    # Chest lower box in 3/4 view (x=4..23, y=15..26)
    cv.fill_rect(4, 15, 20, 11, cv.c("steel", 0))
    cv.hline(5, 22, 15, cv.c("coolwhite", 6))  # Bright mithril front lip
    cv.fill_rect(5, 16, 18, 9, cv.c("navy", 3))
    cv.fill_rect(6, 17, 16, 7, cv.c("blue", 3))
    # Mithril corner straps & bands on front face
    for sx in (5, 6, 21, 22):
        cv.vline(sx, 16, 24, cv.c("coolwhite", 5 if sx < 15 else 3))
    cv.hline(5, 22, 24, cv.c("coolwhite", 4))
    # Ornate mithril-and-gold lock plate at center (x=12..15, y=16..20)
    cv.fill_rect(12, 16, 4, 5, cv.c("steel", 0))
    cv.fill_rect(12, 16, 3, 4, cv.c("coolwhite", 5))
    cv.set_px(13, 18, cv.c("ink", 0))

    # Spilling gold coin & emerald cascade on floor at front-right (x=11..29, y=22..29)
    cv.fill_ellipse(21.0, 26.0, 7.8, 3.4, cv.c("yellow", 0))
    for y in range(23, 29):
        for x in range(13, 29):
            if ((x - 21.0) / 7.2) ** 2 + ((y - 26.0) / 2.8) ** 2 <= 1.0:
                h = h2d(x, y, 91)
                cv.set_px(x, y, cv.c("cream", 6) if h % 6 == 0 else cv.c("yellow", 5 if (x + y) % 2 == 0 else 3))
    cv.fill_rect(23, 25, 2, 2, cv.c("green", 4))
    cv.set_px(23, 25, cv.c("green", 5))
    cv.set_px(18, 26, cv.c("glass", 6))
    draw_sparkle(cv, 15, 9, cv.c("white", 6), cv.c("yellow", 5), r=1)
    return cv


def build_07_mimic_toothed_chest_open(ramps: dict[str, list[Color]]) -> Canvas:
    """7. `bd-v8-dng-mimic-toothed-chest-open` (2x2 = 32x32, prop)."""
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16.0, 26.0, 12.5, 4.2)

    # Dark abyssal gullet connecting upper lid maw and lower box (x=6..24, y=10..20)
    cv.fill_rect(6, 10, 19, 11, cv.c("ink", 0))
    cv.fill_rect(8, 12, 15, 7, cv.c("maple", 1))

    # Menacing glowing yellow predator eyes peering inside dark gullet (y=12..14)
    for ex in (10, 19):
        cv.fill_rect(ex, 12, 3, 2, cv.c("orange", 4))
        cv.set_px(ex + 1, 12, cv.c("yellow", 5))
        cv.set_px(ex + 1, 13, cv.c("red", 3))

    # Gaping tilted oak & iron upper lid (x=4..25, y=3..12)
    lid_poly = [(5, 4), (24, 3), (26, 10), (4, 11)]
    cv.fill_poly(lid_poly, cv.c("wood", 4))
    cv.line(5, 4, 24, 3, cv.c("wood", 6))
    cv.line(4, 11, 26, 10, cv.c("steel", 4))
    # Iron ribs on lid
    for lx in (6, 15, 23):
        cv.line(lx, 4, lx, 10, cv.c("steel", 3))
    add_outer_contour(cv, 3, 2, 27, 12, cv.c("wood", 0))

    # Upper row of jagged downward-pointing ivory fangs (y=10..14)
    for fx in (7, 11, 15, 19, 23):
        flen = 3 if fx in (7, 23) else 2
        cv.vline(fx, 11, 11 + flen, cv.c("white", 6))
        cv.vline(fx + 1, 11, 10 + flen, cv.c("cream", 4))

    # Lower oak & iron chest body (x=5..25, y=18..27)
    cv.box34(5, 18, 21, 2, 8, "wood", seed=77, grain="wood", bevel=True)
    for sx in (6, 23):
        cv.vline(sx, 18, 26, cv.c("steel", 3))
    cv.fill_rect(14, 20, 3, 4, cv.c("steel", 4))  # Broken lock clasp

    # Lower row of jagged upward-pointing ivory fangs along rim (y=15..18)
    for fx in (8, 12, 17, 21):
        cv.vline(fx, 16, 18, cv.c("white", 6))
        cv.set_px(fx + 1, 17, cv.c("cream", 3))

    # Curling purple-pink monster tongue lashing out to front-right (x=13..29, y=15..29)
    tongue_pts = [(13, 16), (17, 16), (22, 19), (26, 23), (28, 26), (25, 28), (21, 25), (16, 20)]
    cv.fill_poly(tongue_pts, cv.c("pink", 3))
    cv.line(15, 17, 22, 21, cv.c("pink", 5))
    cv.line(22, 21, 26, 25, cv.c("pink", 4))
    cv.set_px(24, 24, cv.c("white", 6))  # Wet specular sheen
    add_outer_contour(cv, 13, 16, 30, 30, cv.c("maple", 0))
    # Saliva droplet
    cv.set_px(28, 29, cv.c("glass", 6))
    return cv


def build_08_ornate_boss_key_chest(ramps: dict[str, list[Color]]) -> Canvas:
    """8. `bd-v8-dng-ornate-boss-key-chest` (2x2 = 32x32, prop)."""
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(15.5, 26.0, 13.5, 4.5)

    # Domed crimson-and-gold boss chest (x=3..28, y=5..27)
    # Domed barrel lid (y=5..15)
    for y in range(5, 16):
        inset = 2 if y == 5 else (1 if y in (6, 7) else 0)
        xa, xb = 3 + inset, 28 - inset
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 5:
                col = cv.c("maple", 0)
            elif y <= 8:
                col = cv.c("red", 5 if x < 18 else 4)
            elif y <= 12:
                col = cv.c("red", 4 if x < 20 else 3)
            else:
                col = cv.c("maple", 3)
            cv.set_px(x, y, col)

    # Gold & dark-steel reinforcement straps over domed lid
    for sx in (5, 6, 15, 16, 25, 26):
        y_start = 6 if sx in (5, 26) else 5
        cv.vline(sx, y_start, 15, cv.c("yellow", 5 if sx % 2 == 1 else 3))
    cv.hline(3, 28, 15, cv.c("yellow", 5))

    # Lower chest box (x=3..28, y=16..27)
    cv.fill_rect(3, 16, 26, 11, cv.c("maple", 0))
    cv.fill_rect(4, 16, 24, 10, cv.c("maple", 2))
    cv.fill_rect(7, 17, 18, 8, cv.c("red", 3))
    # Heavy golden corner molding & bottom trim
    for sx in (4, 5, 26, 27):
        cv.vline(sx, 16, 25, cv.c("yellow", 4 if sx < 16 else 2))
    cv.hline(4, 27, 25, cv.c("yellow", 3))
    # Clawed dark-iron corner feet
    cv.fill_rect(3, 26, 4, 2, cv.c("kuro", 1))
    cv.fill_rect(25, 26, 4, 2, cv.c("kuro", 1))

    # Oversized horned golden skull padlock at center (x=9..22, y=12..23)
    # Curved dark-steel & gold horns sweeping left & right
    cv.line(12, 15, 8, 12, cv.c("kuro", 0), thick=2)
    cv.line(12, 15, 8, 12, cv.c("yellow", 4))
    cv.line(19, 15, 23, 12, cv.c("kuro", 0), thick=2)
    cv.line(19, 15, 23, 12, cv.c("yellow", 3))
    # Golden skull escutcheon
    cv.fill_rect(12, 13, 8, 9, cv.c("yellow", 0))
    cv.fill_rect(13, 14, 6, 5, cv.c("yellow", 5))
    cv.hline(13, 18, 14, cv.c("cream", 6))
    cv.fill_rect(14, 19, 4, 3, cv.c("yellow", 4))
    # Glowing ruby eyes & dark keyhole
    cv.set_px(14, 16, cv.c("red", 5))
    cv.set_px(17, 16, cv.c("red", 5))
    cv.vline(15, 19, 21, cv.c("ink", 0))
    cv.vline(16, 19, 21, cv.c("ink", 0))
    return cv


def build_09_ancient_dragon_skull_fossil(ramps: dict[str, list[Color]]) -> Canvas:
    """9. `bd-v8-dng-ancient-dragon-skull-fossil` (4x3 = 64x48, foot_h=2, prop)."""
    cv = Canvas(4, 3, ramps)
    cv.ground_shadow(32.0, 38.0, 26.0, 6.5)

    # Half-buried dark cavern stone & ash rubble bed (x=6..58, y=31..44)
    for y in range(32, 45):
        for x in range(7, 57):
            if ((x - 32.0) / 25.5) ** 2 + ((y - 38.5) / 6.2) ** 2 <= 1.0:
                h = h2d(x, y, 109)
                cv.set_px(x, y, cv.c("kuro", 2 if h % 3 else 3))
    add_outer_contour(cv, 6, 31, 58, 45, cv.c("kuro", 0))

    # Two massive sweeping ridged fossil horns curving back-left and back-right
    # Back-right horn (x=34..58, y=4..19)
    horn_r = [(33, 13), (44, 7), (56, 4), (58, 6), (47, 13), (36, 19)]
    cv.fill_poly(horn_r, cv.c("cream", 3))
    cv.line(33, 13, 56, 4, cv.c("cream", 5))
    for rx in range(38, 54, 4):
        ry_h = int(round(13 - (rx - 33) * 7 / 23))
        cv.vline(rx, ry_h, ry_h + 3, cv.c("stone", 2))
    add_outer_contour(cv, 32, 3, 60, 20, cv.c("stone", 0))

    # Back-left horn (x=5..24, y=4..22)
    horn_l = [(22, 14), (12, 8), (5, 4), (4, 7), (11, 15), (20, 21)]
    cv.fill_poly(horn_l, cv.c("cream", 4))
    cv.line(22, 14, 5, 4, cv.c("white", 6))
    for lx in range(8, 20, 4):
        ly_h = int(round(6 + (lx - 5) * 8 / 17))
        cv.vline(lx, ly_h, ly_h + 4, cv.c("stone", 3))
    add_outer_contour(cv, 3, 3, 24, 23, cv.c("stone", 0))

    # Massive 3/4 bleached dragon cranium & elongated snout jutting to front-right (x=15..53, y=11..40)
    skull_poly = [
        (18, 13), (33, 11), (42, 17), (52, 27), (53, 33),
        (45, 37), (31, 37), (20, 32), (15, 23),
    ]
    cv.fill_poly(skull_poly, cv.c("cream", 4))

    # Sunlit 3/4 cranium dome & nasal bridge ridge
    dome_poly = [(19, 14), (32, 12), (40, 18), (49, 27), (43, 29), (29, 23), (18, 19)]
    cv.fill_poly(dome_poly, cv.c("cream", 5))
    cv.line(21, 14, 47, 27, cv.c("white", 6))
    # Fossil suture crack across cranium
    cv.line(25, 14, 22, 20, cv.c("stone", 2))
    cv.line(22, 20, 26, 22, cv.c("stone", 2))

    # Shaded lower cheekbone & maxilla underside
    jaw_shade = [(20, 29), (32, 32), (51, 32), (46, 36), (30, 36), (18, 31)]
    cv.fill_poly(jaw_shade, cv.c("stone", 4))
    add_outer_contour(cv, 14, 10, 55, 39, cv.c("stone", 0))

    # Deep recessed left eye socket with glowing ancient ember/soul flame (x=24..33, y=20..28)
    cv.fill_ellipse(28.5, 24.0, 4.8, 3.6, cv.c("ink", 0))
    cv.hline(24, 33, 20, cv.c("white", 6))  # Prominent supraorbital brow ridge
    cv.fill_ellipse(29.0, 24.5, 2.2, 1.8, cv.c("red", 3))
    cv.fill_ellipse(29.0, 24.5, 1.3, 1.1, cv.c("orange", 5))
    cv.set_px(29, 24, cv.c("yellow", 5))

    # Nostril cavity near snout tip (x=46..49, y=28..30)
    cv.fill_rect(46, 28, 3, 2, cv.c("ink", 0))

    # Jagged row of giant curved ivory dragon fangs along upper jaw (x=26..51, y=34..42)
    fangs = [(27, 4), (32, 5), (37, 6), (42, 5), (47, 6), (50, 4)]
    for fx, fh in fangs:
        cv.vline(fx - 1, 35, 35 + fh - 1, cv.c("stone", 0))
        cv.vline(fx, 35, 35 + fh, cv.c("white", 6))
        cv.vline(fx + 1, 35, 35 + fh - 1, cv.c("cream", 4))
        cv.vline(fx + 2, 35, 35 + fh - 2, cv.c("stone", 0))
        cv.set_px(fx, 35 + fh + 1, cv.c("stone", 0))

    scatter_moss(cv, 15, 15, 28, 34, seed=99, mod=6)
    return cv


def build_10_dragon_ribcage_spine_arch(ramps: dict[str, list[Color]]) -> Canvas:
    """10. `bd-v8-dng-dragon-ribcage-spine-arch` (4x3 = 64x48, foot_h=1, arch — walkable center)."""
    cv = Canvas(4, 3, ramps)

    # Ground shadows ONLY under left & right rock anchors (center x=18..45 stays open & walkable!)
    cv.ground_shadow(10.0, 42.0, 8.5, 4.0)
    cv.ground_shadow(53.0, 42.0, 8.5, 4.0)

    def draw_rib_pair(y_spine: int, rx_span: float, y_foot: int, thick: int, bright: bool) -> None:
        c_hi = cv.c("white", 6) if bright else cv.c("cream", 4)
        c_mid = cv.c("cream", 5) if bright else cv.c("stone", 4)
        c_sh = cv.c("stone", 3) if bright else cv.c("stone", 2)
        steps = 44
        for i in range(steps + 1):
            ang = math.pi * i / steps  # 0 (right foot) .. pi (left foot)
            px = 31.5 + rx_span * math.cos(ang)
            py = y_foot - (y_foot - y_spine) * math.sin(ang) ** 0.82
            ix, iy = int(round(px)), int(round(py))
            for dy in range(-thick, thick + 1):
                for dx in range(-thick, thick + 1):
                    if dx * dx + dy * dy <= thick * thick + 1:
                        col = c_hi if (dy < 0 or (dx < 0 and px < 31.5)) else (c_sh if dy > 0 else c_mid)
                        cv.set_px(ix + dx, iy + dy, col)

    # 3 layered pairs of towering curved dragon ribs (back -> mid -> front) for deep 3/4 arch volume
    draw_rib_pair(y_spine=8, rx_span=21.0, y_foot=37, thick=1, bright=False)
    draw_rib_pair(y_spine=11, rx_span=23.5, y_foot=40, thick=2, bright=True)
    draw_rib_pair(y_spine=14, rx_span=25.5, y_foot=43, thick=2, bright=True)
    add_outer_contour(cv, 2, 4, 61, 45, cv.c("stone", 0))

    # Articulated dorsal spine vertebrae & neural spikes crowning the arch center (x=22..41, y=2..16)
    for vy in (6, 10, 14):
        cv.fill_rect(27, vy, 9, 4, cv.c("stone", 0))
        cv.fill_rect(28, vy + 1, 7, 2, cv.c("cream", 5))
        cv.hline(28, 34, vy, cv.c("white", 6))
        # Dorsal bone spike jutting upward
        cv.fill_poly([(31, vy - 4), (29, vy), (33, vy)], cv.c("cream", 5))
        cv.vline(31, vy - 4, vy, cv.c("white", 6))
    add_outer_contour(cv, 25, 1, 38, 17, cv.c("stone", 0))

    # Left & right jagged dark cavern rock anchors embedding rib bases (x=2..16 and x=47..61, y=33..45)
    for rx0, rx1 in ((3, 16), (47, 60)):
        rcx = (rx0 + rx1) / 2.0
        for y in range(34, 46):
            for x in range(rx0, rx1 + 1):
                if ((x - rcx) / 7.2) ** 2 + ((y - 40.5) / 6.2) ** 2 <= 1.0:
                    col = cv.c("kuro", 4 if y < 38 else (2 if x > rcx else 3))
                    cv.set_px(x, y, col)
        add_outer_contour(cv, rx0 - 1, 33, rx1 + 1, 46, cv.c("kuro", 0))
        scatter_moss(cv, rx0, 35, rx1, 44, seed=rx0 * 3, mod=5)
    return cv


def build_11_mana_crystal_geode_blue(ramps: dict[str, list[Color]]) -> Canvas:
    """11. `bd-v8-dng-mana-crystal-geode-blue` (2x3 = 32x48, prop)."""
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(16.0, 42.0, 13.0, 4.5)

    # Fractured dark cavern geode rock matrix at base (x=3..28, y=31..45)
    for y in range(32, 45):
        for x in range(4, 28):
            if ((x - 15.5) / 12.2) ** 2 + ((y - 38.5) / 6.8) ** 2 <= 1.0:
                col = cv.c("kuro", 3 if y < 37 else 2)
                if y <= 35 and 8 <= x <= 23:
                    col = cv.c("tile", 3)  # Geode crystalline inner rim
                cv.set_px(x, y, col)
    add_outer_contour(cv, 3, 31, 29, 46, cv.c("kuro", 0))

    def hex_spire(cx: int, y_top: int, y_bot: int, hw: int, tilt: int) -> None:
        tx = cx + tilt
        mid_y = y_top + max(3, (y_bot - y_top) // 4)
        # Left sunlit facet
        cv.fill_poly([(tx, y_top), (cx - hw, mid_y), (cx - hw + 1, y_bot), (cx, y_bot), (tx, mid_y + 1)], cv.c("glass", 5))
        # Right deep sapphire facet
        cv.fill_poly([(tx, y_top), (cx + hw, mid_y), (cx + hw - 1, y_bot), (cx, y_bot), (tx, mid_y + 1)], cv.c("blue", 3))
        # Center bright specular ridge & top facet highlight
        cv.line(tx, y_top, cx, y_bot, cv.c("glass", 6))
        cv.line(tx, y_top, cx - hw + 1, mid_y, cv.c("white", 6))
        # Crisp sapphire-navy contour
        cv.line(tx, y_top, cx - hw, mid_y, cv.c("blue", 0))
        cv.line(cx - hw, mid_y, cx - hw + 1, y_bot, cv.c("blue", 0))
        cv.line(tx, y_top, cx + hw, mid_y, cv.c("blue", 0))
        cv.line(cx + hw, mid_y, cx + hw - 1, y_bot, cv.c("blue", 0))

    # Back flanking spires -> tall central hexagonal mana crystal -> foreground shards
    hex_spire(cx=9, y_top=13, y_bot=36, hw=4, tilt=-3)
    hex_spire(cx=22, y_top=11, y_bot=36, hw=4, tilt=3)
    hex_spire(cx=15, y_top=3, y_bot=37, hw=5, tilt=0)
    hex_spire(cx=11, y_top=24, y_bot=40, hw=3, tilt=-1)
    hex_spire(cx=20, y_top=25, y_bot=40, hw=3, tilt=2)

    # Crystalline base rim & mana glints
    cv.hline(10, 21, 39, cv.c("teal", 4))
    draw_sparkle(cv, 15, 8, cv.c("white", 6), cv.c("glass", 6), r=1)
    draw_sparkle(cv, 6, 10, cv.c("white", 6), cv.c("teal", 5), r=1)
    cv.set_px(25, 8, cv.c("glass", 6))
    return cv


def build_12_blood_ruby_crystal_cluster(ramps: dict[str, list[Color]]) -> Canvas:
    """12. `bd-v8-dng-blood-ruby-crystal-cluster` (2x2 = 32x32, prop)."""
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16.0, 26.5, 13.0, 4.2)

    # Craggy volcanic basalt base threaded with glowing magma veins (x=3..28, y=20..30)
    for y in range(21, 30):
        for x in range(4, 28):
            if ((x - 15.5) / 12.2) ** 2 + ((y - 25.5) / 4.8) ** 2 <= 1.0:
                vein = (x + y * 2) % 9 == 0
                col = cv.c("orange", 4) if vein else cv.c("kuro", 3 if y < 25 else 1)
                cv.set_px(x, y, col)
    add_outer_contour(cv, 3, 20, 29, 30, cv.c("kuro", 0))

    def ruby_prism(cx: int, y_top: int, y_bot: int, hw: int, tilt: int) -> None:
        tx = cx + tilt
        mid_y = y_top + max(2, (y_bot - y_top) // 4)
        cv.fill_poly([(tx, y_top), (cx - hw, mid_y), (cx - hw + 1, y_bot), (cx, y_bot)], cv.c("red", 4))
        cv.fill_poly([(tx, y_top), (cx + hw, mid_y), (cx + hw - 1, y_bot), (cx, y_bot)], cv.c("maple", 2))
        cv.line(tx, y_top, cx, y_bot, cv.c("orange", 5))
        cv.line(tx, y_top, cx - hw + 1, mid_y, cv.c("pink", 5))
        cv.line(tx, y_top, cx - hw, mid_y, cv.c("maple", 0))
        cv.line(cx - hw, mid_y, cx - hw + 1, y_bot, cv.c("maple", 0))
        cv.line(tx, y_top, cx + hw, mid_y, cv.c("maple", 0))
        cv.line(cx + hw, mid_y, cx + hw - 1, y_bot, cv.c("maple", 0))

    ruby_prism(cx=9, y_top=8, y_bot=24, hw=4, tilt=-3)
    ruby_prism(cx=22, y_top=7, y_bot=24, hw=4, tilt=3)
    ruby_prism(cx=16, y_top=2, y_bot=25, hw=5, tilt=0)
    ruby_prism(cx=11, y_top=15, y_bot=26, hw=3, tilt=-1)
    ruby_prism(cx=21, y_top=16, y_bot=26, hw=3, tilt=2)

    draw_sparkle(cv, 16, 6, cv.c("white", 6), cv.c("yellow", 5), r=1)
    cv.set_px(7, 11, cv.c("yellow", 5))
    cv.set_px(25, 10, cv.c("orange", 5))
    return cv


def build_13_emerald_leyline_pylon(ramps: dict[str, list[Color]]) -> Canvas:
    """13. `bd-v8-dng-emerald-leyline-pylon` (2x3 = 32x48, prop)."""
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(15.5, 42.0, 12.5, 4.2)

    # Stepped ancient stone & bronze pylon pedestal (x=4..27, y=31..44)
    draw_stepped_plinth(cv, 4, 35, 24, 5, 5, ramp="stone", seed=51)
    draw_stepped_plinth(cv, 7, 30, 18, 4, 5, ramp="concrete", seed=61)
    # Glowing emerald leyline basin in center of upper pedestal
    cv.fill_ellipse(15.5, 31.5, 4.5, 1.8, cv.c("green", 1))
    cv.fill_ellipse(15.5, 31.5, 3.0, 1.1, cv.c("green", 5))
    scatter_moss(cv, 5, 36, 12, 43, seed=19, mod=4)

    # Twin curved stone-and-bronze prongs cradling open air (left x=6..11, right x=20..25, y=7..32)
    left_prong = [(8, 31), (6, 18), (9, 7), (12, 9), (10, 19), (11, 31)]
    right_prong = [(23, 31), (25, 18), (22, 7), (19, 9), (21, 19), (20, 31)]
    cv.fill_poly(left_prong, cv.c("stone", 5))
    cv.fill_poly(right_prong, cv.c("stone", 4))
    # Bronze resonance bands on prongs
    for by in (13, 21, 27):
        cv.hline(6, 10, by, cv.c("yellow", 4))
        cv.hline(21, 25, by, cv.c("yellow", 3))
    add_outer_contour(cv, 5, 6, 13, 32, cv.c("stone", 0))
    add_outer_contour(cv, 18, 6, 26, 32, cv.c("stone", 0))

    # Golden orbital resonance ring behind/around core
    ring_ellipse(cv, 15.5, 18.5, 7.2, 2.8, 1.0, cv.c("yellow", 4))

    # Vertical leyline energy beam ticks from socket to floating emerald core
    for vy in range(25, 31, 2):
        cv.set_px(15, vy, cv.c("teal", 5))
        cv.set_px(16, vy + 1, cv.c("green", 5))

    # Levitating faceted octahedral emerald mana core (cx=15.5, cy=18, y=10..26)
    cv.fill_poly([(15, 10), (11, 18), (15, 25)], cv.c("green", 4))
    cv.fill_poly([(16, 10), (20, 18), (16, 25)], cv.c("green", 2))
    cv.line(15, 10, 15, 25, cv.c("teal", 5))
    cv.line(15, 10, 11, 18, cv.c("foliage", 6))
    cv.hline(12, 19, 18, cv.c("green", 5))
    add_outer_contour(cv, 10, 9, 21, 26, cv.c("green", 0))
    draw_sparkle(cv, 15, 16, cv.c("white", 6), cv.c("teal", 5), r=1)
    return cv


def build_14_save_goddess_crystal_fount(ramps: dict[str, list[Color]]) -> Canvas:
    """14. `bd-v8-dng-save-goddess-crystal-fount` (2x3 = 32x48, prop)."""
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(15.5, 42.0, 12.5, 4.2)

    # White marble stepped base with golden trim (x=4..27, y=35..44)
    cv.box34(4, 36, 24, 4, 5, "white", seed=14, grain="stone", bevel=True)
    cv.hline(5, 26, 40, cv.c("yellow", 4))

    # Fluted white marble pedestal column & sacred golden chalice basin (y=23..37)
    cv.cylinder34(16, 24, 4, 2, 13, "white", rim_ramp="yellow", seed=24)
    # Wide golden-rimmed marble chalice bowl at top of column (cx=16, cy=23, rx=7, ry=3)
    cv.fill_ellipse(16.0, 23.5, 7.5, 3.4, cv.c("yellow", 1))
    cv.fill_ellipse(16.0, 23.0, 6.8, 2.8, cv.c("yellow", 5))
    cv.fill_ellipse(16.0, 23.0, 5.2, 1.9, cv.c("glass", 5))
    cv.fill_ellipse(15.5, 22.8, 3.2, 1.1, cv.c("white", 6))

    # Sculpted marble & gold sanctuary wings unfurling on left & right (y=9..23)
    wing_l = [(12, 20), (4, 15), (3, 9), (8, 10), (13, 15)]
    wing_r = [(20, 20), (28, 15), (29, 9), (24, 10), (19, 15)]
    cv.fill_poly(wing_l, cv.c("white", 5))
    cv.fill_poly(wing_r, cv.c("coolwhite", 4))
    cv.line(12, 15, 3, 9, cv.c("white", 6))
    cv.line(20, 15, 29, 9, cv.c("white", 5))
    # Golden wing-feather tips
    cv.set_px(3, 9, cv.c("yellow", 5))
    cv.set_px(29, 9, cv.c("yellow", 4))
    add_outer_contour(cv, 2, 8, 30, 22, cv.c("stone", 0))

    # Subtle golden light-pillar rays behind floating crystal (x=13..19, y=3..21)
    for lx in (13, 19):
        for ly in range(5, 20, 2):
            cv.set_px(lx, ly, cv.c("yellow", 5))

    # Floating golden-framed cyan memory crystal prism (cx=16, y=4..19)
    ring_ellipse(cv, 16.0, 11.5, 5.5, 5.5, 0.9, cv.c("yellow", 4))
    cv.fill_poly([(16, 4), (12, 11), (16, 18)], cv.c("glass", 5))
    cv.fill_poly([(16, 4), (20, 11), (16, 18)], cv.c("teal", 4))
    cv.line(16, 4, 16, 18, cv.c("white", 6))
    add_outer_contour(cv, 11, 3, 21, 19, cv.c("teal", 0))
    draw_sparkle(cv, 16, 9, cv.c("white", 6), cv.c("glass", 6), r=1)
    return cv


def build_15_ancient_prophecy_stele(ramps: dict[str, list[Color]]) -> Canvas:
    """15. `bd-v8-dng-ancient-prophecy-stele` (2x3 = 32x48, prop)."""
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(16.0, 42.0, 13.0, 4.2)

    # Weathered sandstone/granite plinth & fallen corner chunk (x=3..28, y=34..44)
    draw_stepped_plinth(cv, 3, 35, 25, 5, 5, ramp="stone", seed=73)
    # Fallen fractured top-right tablet fragment resting at bottom-right (x=23..29, y=38..44)
    cv.fill_rect(23, 39, 6, 5, cv.c("stone", 0))
    cv.fill_rect(24, 40, 4, 3, cv.c("stone", 4))
    cv.set_px(25, 41, cv.c("glass", 6))

    # Tall weathered prophecy stele with 3/4 top depth & cracked upper-right corner (x=6..24, y=4..36)
    for y in range(4, 37):
        for x in range(6, 25):
            # Missing fractured upper-right corner notch
            if x >= 18 and (x - 18) + (11 - y) >= 5:
                continue
            if x == 6 or x == 24 or y == 4 or y == 36 or (x >= 18 and (x - 18) + (11 - y) == 4):
                col = cv.c("stone", 0)
            elif y <= 7:
                # 3/4 lit top thickness of stele
                col = cv.c("stone", 6)
            elif x <= 8:
                # 3/4 sunlit left thickness bevel
                col = cv.c("stone", 5)
            else:
                col = cv.c("stone", 4 if (x + y) % 7 else 3)
            cv.set_px(x, y, col)

    # Recessed dark slate inscription panel on front face (x=9..22, y=10..34)
    cv.fill_rect(9, 10, 14, 24, cv.c("tile", 1))
    cv.hline(9, 22, 10, cv.c("stone", 1))
    # Diagonal weathering crack across tablet face
    cv.line(18, 9, 13, 19, cv.c("stone", 0))

    # Embossed golden sun relief medallion at upper panel (cx=15.5, cy=15)
    cv.fill_ellipse(15.5, 15.0, 3.5, 3.0, cv.c("yellow", 4))
    cv.fill_ellipse(15.5, 15.0, 2.0, 1.8, cv.c("yellow", 5))
    cv.set_px(15, 15, cv.c("glass", 6))
    for rx, ry in ((11, 15), (20, 15), (15, 11), (15, 19)):
        cv.set_px(rx, ry, cv.c("orange", 4))

    # 5 rows of glowing cyan dot-and-bar ancient glyphs (NO Latin letters/numbers!)
    glyph_rows = [
        (21, (10, 12, 13, 15, 17, 18, 20)),
        (24, (10, 11, 14, 16, 17, 20, 21)),
        (27, (11, 13, 14, 16, 19, 21)),
        (30, (10, 12, 15, 16, 18, 20, 21)),
        (32, (11, 12, 14, 17, 19)),
    ]
    for gy, xs in glyph_rows:
        for i, gx in enumerate(xs):
            cv.set_px(gx, gy, cv.c("glass", 6) if i % 2 == 0 else cv.c("teal", 5))

    scatter_moss(cv, 4, 33, 12, 42, seed=57, mod=4)
    scatter_moss(cv, 6, 5, 13, 11, seed=63, mod=5)
    return cv


def build_16_demon_horned_bone_throne(ramps: dict[str, list[Color]]) -> Canvas:
    """16. `bd-v8-dng-demon-horned-bone-throne` (3x3 = 48x48, foot_h=2, prop)."""
    cv = Canvas(3, 3, ramps)
    cv.ground_shadow(23.5, 42.0, 20.5, 5.0)

    # 2-step dark obsidian boss dais with royal crimson runner carpet (x=4..43, y=31..45)
    cv.box34(4, 36, 40, 5, 5, "kuro", seed=16, grain="stone", bevel=True)
    cv.box34(8, 31, 32, 5, 5, "kuro", seed=26, grain="stone", bevel=True)
    # Royal crimson runner carpet with golden trim flowing down center steps (x=18..29, y=31..45)
    cv.fill_rect(18, 31, 12, 15, cv.c("maple", 0))
    cv.fill_rect(19, 31, 10, 14, cv.c("red", 3))
    cv.vline(19, 31, 44, cv.c("yellow", 4))
    cv.vline(28, 31, 44, cv.c("yellow", 4))
    cv.hline(19, 28, 35, cv.c("red", 5))
    cv.hline(19, 28, 40, cv.c("red", 5))

    # Giant curved obsidian & bone demon horns sweeping out from backrest (y=3..19)
    horn_l = [(15, 16), (8, 13), (4, 6), (6, 3), (11, 8), (17, 12)]
    horn_r = [(32, 16), (39, 13), (43, 6), (41, 3), (36, 8), (30, 12)]
    cv.fill_poly(horn_l, cv.c("kuro", 4))
    cv.fill_poly(horn_r, cv.c("kuro", 3))
    cv.line(15, 12, 6, 3, cv.c("kuro", 6))
    cv.line(32, 12, 41, 3, cv.c("kuro", 5))
    # Glowing crimson magma veins along horns
    cv.line(13, 13, 8, 8, cv.c("red", 4))
    cv.line(34, 13, 39, 8, cv.c("red", 4))
    add_outer_contour(cv, 3, 2, 44, 18, cv.c("kuro", 0))

    # Towering jagged obsidian throne backrest (x=13..34, y=4..28)
    back_poly = [(14, 10), (19, 6), (24, 3), (29, 6), (33, 10), (33, 28), (14, 28)]
    cv.fill_poly(back_poly, cv.c("kuro", 2))
    cv.line(14, 10, 24, 3, cv.c("kuro", 5))
    cv.line(24, 3, 33, 10, cv.c("kuro", 4))
    add_outer_contour(cv, 13, 2, 35, 29, cv.c("kuro", 0))

    # Crimson quilted backrest upholstery & gold studs (x=17..30, y=12..26)
    cv.fill_rect(17, 12, 14, 14, cv.c("maple", 2))
    cv.fill_rect(18, 13, 12, 12, cv.c("red", 3))
    for sy in (15, 19, 23):
        for sx in (20, 24, 27):
            cv.set_px(sx, sy, cv.c("yellow", 4))

    # Bleached horned demon skull crowning top of backrest (cx=24, cy=8)
    draw_skull_mini(cv, 24, 8, ramp="cream", eye_col=cv.c("red", 5))

    # Broad 3/4 crimson cushioned throne seat (x=14..33, y=25..31)
    cv.fill_rect(14, 25, 20, 6, cv.c("maple", 0))
    cv.fill_rect(15, 25, 18, 4, cv.c("red", 4))
    cv.hline(15, 32, 25, cv.c("red", 5))

    # Heavy obsidian armrests capped with bleached bone skulls at front (left x=11..16, right x=31..36, y=21..35)
    for ax in (11, 31):
        cv.box34(ax, 21, 6, 4, 10, "kuro", seed=ax, grain="stone", bevel=True)
        draw_skull_mini(cv, ax + 3, 28, ramp="cream", eye_col=cv.c("orange", 5))
    return cv


def build_17_void_portal_obsidian_gate(ramps: dict[str, list[Color]]) -> Canvas:
    """17. `bd-v8-dng-void-portal-obsidian-gate` (4x4 = 64x64, foot_h=1, arch — walkable center)."""
    cv = Canvas(4, 4, ramps)

    # Contact shadows under left & right pillars + flush low threshold sill
    cv.ground_shadow(11.5, 58.0, 9.0, 4.0)
    cv.ground_shadow(51.5, 58.0, 9.0, 4.0)
    cv.fill_rect(19, 55, 26, 5, cv.c("kuro", 0))
    cv.fill_rect(20, 56, 24, 3, cv.c("kuro", 3))
    for rx in range(22, 43, 4):
        cv.set_px(rx, 57, cv.c("teal", 5))

    # Swirling indigo-cyan-pink dimensional vortex filling the portal aperture (cx=31.5, cy=31.5, rx=18.5, ry=20.0)
    pcx, pcy = 31.5, 31.5
    prx, pry = 18.5, 20.0
    for y in range(11, 53):
        for x in range(13, 51):
            nx = (x - pcx) / prx
            ny = (y - pcy) / pry
            r = math.hypot(nx, ny)
            if r <= 1.0:
                ang = math.atan2(ny, nx)
                swirl = (ang + r * 7.5) % (2.0 * math.pi)
                if r < 0.14:
                    col = cv.c("white", 6)
                elif r < 0.28:
                    col = cv.c("glass", 6) if swirl < 3.2 else cv.c("pink", 5)
                elif swirl < 1.3:
                    col = cv.c("glass", 5 if r < 0.65 else 4)
                elif swirl < 2.6:
                    col = cv.c("teal", 4 if r < 0.7 else 2)
                elif swirl < 4.1:
                    col = cv.c("pink", 4 if r < 0.6 else 2)
                elif swirl < 5.2:
                    col = cv.c("blue", 4 if r < 0.65 else 2)
                else:
                    col = cv.c("navy", 2 if r < 0.8 else 0)
                cv.set_px(x, y, col)

    # Carved dark-stone / obsidian stargate ring archway (outer rx=25.5, ry=26.5, inner rx=17.5, ry=19.0)
    for y in range(3, 57):
        for x in range(5, 59):
            do = ((x - pcx) / 25.5) ** 2 + ((y - pcy) / 26.5) ** 2
            di = ((x - pcx) / 17.5) ** 2 + ((y - pcy) / 19.0) ** 2
            if do <= 1.0 <= di:
                # Leave bottom center slightly open above walkable sill (y >= 49 and 22 <= x <= 41)
                if y >= 50 and 22 <= x <= 41:
                    continue
                if do > 0.88 or di < 1.14:
                    col = cv.c("kuro", 0)
                elif (x - pcx) + (y - pcy) < -10:
                    col = cv.c("kuro", 5)
                elif (x - pcx) > 10 or (y - pcy) > 12:
                    col = cv.c("kuro", 2)
                else:
                    col = cv.c("kuro", 3)
                cv.set_px(x, y, col)

    # 7 glowing cyan & gold chevron clamps mounted around the obsidian ring
    for deg in (-150, -120, -90, -60, -30, 175, 5):
        rad = math.radians(deg)
        kx = int(round(pcx + 21.5 * math.cos(rad)))
        ky = int(round(pcy + 22.5 * math.sin(rad)))
        cv.fill_rect(kx - 2, ky - 2, 5, 5, cv.c("kuro", 0))
        cv.fill_rect(kx - 1, ky - 1, 3, 3, cv.c("yellow", 4))
        cv.set_px(kx, ky, cv.c("glass", 6))

    # Left & right heavy stepped obsidian anchor pedestals (x=4..19 and x=44..59, y=46..61)
    for px0 in (4, 44):
        cv.box34(px0, 46, 16, 6, 9, "kuro", seed=px0, grain="stone", bevel=True)
        # Glowing cyan rune vertical conduit on front of each pedestal
        cv.vline(px0 + 7, 53, 58, cv.c("teal", 4))
        cv.vline(px0 + 8, 53, 58, cv.c("glass", 6))
        cv.hline(px0 + 5, px0 + 10, 48, cv.c("yellow", 4))
    return cv


def build_18_sun_mirror_reflector_pillar(ramps: dict[str, list[Color]]) -> Canvas:
    """18. `bd-v8-dng-sun-mirror-reflector-pillar` (2x3 = 32x48, prop)."""
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(16.0, 42.0, 12.5, 4.2)

    # Sandstone puzzle plinth (x=5..26, y=36..44)
    cv.box34(5, 36, 22, 4, 5, "cream", seed=18, grain="stone", bevel=True)

    # Geared brass turntable collar & iron push-handles sticking out left/right (y=32..37)
    cv.hline(2, 6, 35, cv.c("kuro", 0))
    cv.hline(2, 6, 34, cv.c("steel", 5))
    cv.hline(25, 29, 35, cv.c("kuro", 0))
    cv.hline(25, 29, 34, cv.c("steel", 4))
    cv.cylinder34(16, 32, 7, 2, 4, "yellow", rim_ramp="orange", seed=81)

    # Fluted sandstone & bronze column shaft (y=21..33)
    cv.cylinder34(16, 21, 4, 2, 12, "cream", rim_ramp="yellow", seed=82)
    cv.hline(12, 20, 26, cv.c("teal", 4))  # Temple hieroglyphic inlay band

    # Twin curved brass yoke arms cradling mirror dish (x=6..25, y=10..22)
    cv.line(12, 21, 6, 14, cv.c("yellow", 0), thick=2)
    cv.line(12, 21, 6, 14, cv.c("yellow", 4))
    cv.line(20, 21, 25, 14, cv.c("yellow", 0), thick=2)
    cv.line(20, 21, 25, 14, cv.c("orange", 3))

    # Sunburst rays around golden mirror rim
    mcx, mcy = 15.5, 12.5
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        rx1 = int(round(mcx + 9.5 * math.cos(rad)))
        ry1 = int(round(mcy + 8.5 * math.sin(rad)))
        cv.fill_rect(rx1 - 1, ry1 - 1, 2, 2, cv.c("yellow", 5 if ry1 < mcy else 3))

    # Angled polished golden sun-mirror dish catching bright diagonal solar reflection (rx=8.2, ry=7.2)
    for y in range(5, 21):
        for x in range(7, 25):
            d = ((x - mcx) / 8.2) ** 2 + ((y - mcy) / 7.2) ** 2
            if d <= 1.0:
                if d > 0.80:
                    col = cv.c("yellow", 0)
                elif d > 0.60:
                    col = cv.c("yellow", 5 if (x + y) < 28 else 3)
                else:
                    # Brilliant polished mirror surface with diagonal solar gleam
                    band = (x - 9) + (y - 6)
                    if band in (6, 7, 8):
                        col = cv.c("white", 6)
                    elif band in (4, 5, 9):
                        col = cv.c("cream", 6)
                    elif band in (11, 12):
                        col = cv.c("glass", 6)
                    else:
                        col = cv.c("yellow", 4 if x < 16 else 5)
                cv.set_px(x, y, col)

    draw_sparkle(cv, 13, 10, cv.c("white", 6), cv.c("yellow", 5), r=2)
    return cv


def build_19_elemental_pedestal_quartet(ramps: dict[str, list[Color]]) -> Canvas:
    """19. `bd-v8-dng-elemental-pedestal-quartet` (2x2 = 32x32, prop)."""
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(15.5, 26.5, 13.5, 4.2)

    # Square carved stone offering pedestal with generous 3/4 top slab (x=3..28, y=7..28)
    cv.box34(3, 7, 26, 13, 9, "stone", seed=19, grain="stone", bevel=True)
    # Golden architectural frieze & elemental relief dots on front face (y=21..26)
    cv.hline(5, 26, 21, cv.c("yellow", 4))
    for idx_e, (fx, fr) in enumerate(((8, "red"), (13, "blue"), (18, "green"), (23, "yellow"))):
        cv.fill_rect(fx, 23, 2, 2, cv.c(fr, 4))

    # Golden cross-conduit engraved on 3/4 top surface connecting the 4 sockets
    cv.hline(9, 22, 13, cv.c("yellow", 4))
    cv.vline(15, 9, 17, cv.c("yellow", 4))
    cv.vline(16, 9, 17, cv.c("yellow", 4))
    cv.fill_rect(15, 12, 2, 3, cv.c("glass", 6))

    # Four recessed socket rings & glowing elemental orbs (Fire, Water, Wind/Earth, Light/Gold)
    sockets = [
        (9.5, 10.0, "red", "maple"),
        (21.5, 10.0, "blue", "navy"),
        (9.5, 15.5, "green", "foliage"),
        (21.5, 15.5, "yellow", "orange"),
    ]
    for scx, scy, ramp, dramp in sockets:
        cv.fill_ellipse(scx, scy + 1.2, 3.8, 2.0, cv.c("stone", 1))
        draw_orb(cv, scx, scy, 3.1, ramp, dark_ramp=dramp)
    return cv


def build_20_fallen_colossus_stone_hand(ramps: dict[str, list[Color]]) -> Canvas:
    """20. `bd-v8-dng-fallen-colossus-stone-hand` (3x2 = 48x32, prop)."""
    cv = Canvas(3, 2, ramps)
    cv.ground_shadow(24.0, 26.0, 20.5, 4.8)

    # Ruined mossy earth & buried ancient stone wrist mound (x=4..43, y=20..29)
    for y in range(21, 30):
        for x in range(5, 43):
            if ((x - 24.0) / 19.0) ** 2 + ((y - 25.5) / 4.8) ** 2 <= 1.0:
                col = cv.c("soil", 3 if (x + y) % 2 == 0 else 2)
                cv.set_px(x, y, col)
    add_outer_contour(cv, 4, 20, 44, 30, cv.c("soil", 0))

    # Half-buried carved stone wrist gauntlet cuff with bronze & cyan runes (x=12..35, y=20..28)
    cv.box34(12, 20, 24, 4, 5, "stone", seed=20, grain="stone", bevel=True)
    cv.hline(14, 33, 25, cv.c("yellow", 4))
    for rx in (17, 23, 29):
        cv.set_px(rx, 26, cv.c("glass", 6))
        cv.set_px(rx + 1, 26, cv.c("teal", 4))

    # Four segmented ancient golem stone fingers curling upward across back & sides
    # Each finger: (x0, w, y_top, y_bot)
    fingers = [
        (8, 6, 7, 22),    # Index/outer-left
        (15, 6, 3, 21),   # Tall middle-left
        (22, 6, 3, 21),   # Tall middle-right
        (29, 6, 6, 22),   # Ring/outer-right
    ]
    for fx, fw, fy0, fy1 in fingers:
        cv.box34(fx, fy0, fw, 4, fy1 - fy0 - 4, "stone", seed=fx * 3, grain="stone", bevel=True)
        # Carved golem knuckle joint grooves
        cv.hline(fx + 1, fx + fw - 2, fy0 + 7, cv.c("stone", 1))
        cv.hline(fx + 1, fx + fw - 2, fy0 + 8, cv.c("stone", 5))
        cv.hline(fx + 1, fx + fw - 2, fy0 + 12, cv.c("stone", 1))

    # Recessed stone palm hollow in front of fingers (x=13..33, y=15..22)
    cv.fill_ellipse(23.0, 18.5, 9.5, 3.6, cv.c("stone", 2))
    cv.fill_ellipse(23.0, 18.5, 6.8, 2.4, cv.c("teal", 2))  # Cyan rim glow on inner palm

    # Glowing ancient cyan-gold golem core floating inside open palm (cx=23, cy=15)
    ring_ellipse(cv, 23.0, 15.0, 5.2, 2.2, 0.9, cv.c("yellow", 4))
    draw_orb(cv, 23.0, 14.5, 3.6, "teal", dark_ramp="navy")
    draw_sparkle(cv, 22, 13, cv.c("white", 6), cv.c("glass", 6), r=1)

    # Opposing sculpted stone thumb curving inward at front-right (x=34..41, y=12..24)
    cv.box34(34, 12, 7, 4, 9, "concrete", seed=95, grain="stone", bevel=True)
    cv.hline(35, 39, 18, cv.c("concrete", 1))

    # Lush ancient moss creeping over knuckles & buried wrist rubble
    scatter_moss(cv, 6, 4, 41, 28, seed=123, mod=6)
    return cv


# ---------------------------------------------------------------------------
# Strict Worker Metadata & Build Entrypoint
# ---------------------------------------------------------------------------

SPECS: list[tuple[dict, object]] = [
    (
        {
            "id": "bd-v8-dng-arcane-teleport-circle-cyan",
            "name": "이중 룬 고리 고대 청색 전이 마법진",
            "desc": "팔각 별과 발광 청색 고대 문양이 동심원으로 새겨진 바닥 전이 마법진.",
            "w": 3,
            "h": 3,
            "foot_h": 0,
            "mode": "decal",
            "gate_kind": "other",
            "dungeon_themes": ["tower", "temple", "labyrinth"],
            "tags": ["마법진", "전이", "청색", "룬", "던전바닥"],
        },
        build_01_arcane_teleport_circle_cyan,
    ),
    (
        {
            "id": "bd-v8-dng-crimson-summon-pentagram",
            "name": "심연 불꽃 문양 보스방 진홍 마법진",
            "desc": "네 모서리 강철 화로와 육각 진홍 화염 고리가 타오르는 심연 소환 마법진.",
            "w": 3,
            "h": 3,
            "foot_h": 0,
            "mode": "decal",
            "gate_kind": "other",
            "dungeon_themes": ["otherworld", "catacomb", "castle"],
            "tags": ["마법진", "진홍", "소환진", "보스방", "불꽃"],
        },
        build_02_crimson_summon_pentagram,
    ),
    (
        {
            "id": "bd-v8-dng-sword-in-stone-excalibur",
            "name": "이끼 바위 성소에 꽂힌 황금 성검 단상",
            "desc": "이끼 낀 성소 갈라진 바위 한가운데 찬란한 황금 자루 성검이 꽂힌 단상.",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "dungeon_themes": ["forest", "temple", "castle"],
            "tags": ["성검", "바위단상", "유물", "이끼성소", "전설검"],
        },
        build_03_sword_in_stone_excalibur,
    ),
    (
        {
            "id": "bd-v8-dng-boss-chained-seal-monolith",
            "name": "마력 사슬 네 줄 결박된 마왕 구속비석",
            "desc": "진홍 마력이 맥동하는 균열 흑요석 기둥을 굵은 쇠사슬 네 줄로 묶은 봉인 비석.",
            "w": 3,
            "h": 3,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "structure",
            "dungeon_themes": ["otherworld", "temple", "catacomb"],
            "tags": ["구속비석", "봉인비석", "쇠사슬", "보스봉인", "흑요석"],
        },
        build_04_boss_chained_seal_monolith,
    ),
    (
        {
            "id": "bd-v8-dng-dragon-treasure-gold-hoard",
            "name": "성배와 마법검 파묻힌 황금 보물산",
            "desc": "왕관과 황금 성배 및 마법검이 루비·사파이어와 함께 파묻힌 금화 보물산.",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "dungeon_themes": ["volcano", "cave", "castle", "pyramid"],
            "tags": ["보물산", "황금더미", "금화", "성배", "드래곤보물"],
        },
        build_05_dragon_treasure_gold_hoard,
    ),
    (
        {
            "id": "bd-v8-dng-royal-vault-coin-chest-pile",
            "name": "열린 미스릴 상자와 쏟아진 금화 더미",
            "desc": "은청색 미스릴 테두리 보물상자가 활짝 열려 금화와 에메랄드가 쏟아진 더미.",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "dungeon_themes": ["castle", "tower", "temple"],
            "tags": ["미스릴상자", "보물상자", "금화더미", "왕실금고", "보석"],
        },
        build_06_royal_vault_coin_chest_pile,
    ),
    (
        {
            "id": "bd-v8-dng-mimic-toothed-chest-open",
            "name": "송곳니와 보랏빛 혀 드러낸 미믹 상자",
            "desc": "벌어진 참나무 상자 아가리 사이로 날카로운 송곳니와 보랏빛 혀가 뻗어 나온 미믹.",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "dungeon_themes": ["labyrinth", "catacomb", "castle", "tower"],
            "tags": ["미믹", "함정상자", "송곳니", "몬스터상자", "미궁"],
        },
        build_07_mimic_toothed_chest_open,
    ),
    (
        {
            "id": "bd-v8-dng-ornate-boss-key-chest",
            "name": "해골 황금 자물쇠 대형 보스 보물상자",
            "desc": "붉은 루비 눈의 뿔 달린 황금 해골 자물쇠로 잠긴 진홍·강철 대형 보스 상자.",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "dungeon_themes": ["castle", "catacomb", "pyramid", "otherworld"],
            "tags": ["보스상자", "황금자물쇠", "해골장식", "보물상자", "유물함"],
        },
        build_08_ornate_boss_key_chest,
    ),
    (
        {
            "id": "bd-v8-dng-ancient-dragon-skull-fossil",
            "name": "거대 뿔과 송곳니 태고 고룡 두개골",
            "desc": "휘어진 거대 뿔과 송곳니가 남고 안와 속 잔불이 일렁이는 태고 고룡 화석 두개골.",
            "w": 4,
            "h": 3,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "organic",
            "dungeon_themes": ["cave", "volcano", "otherworld", "pyramid"],
            "tags": ["고룡두개골", "용화석", "거대뼈", "태고유골", "던전상징"],
        },
        build_09_ancient_dragon_skull_fossil,
    ),
    (
        {
            "id": "bd-v8-dng-dragon-ribcage-spine-arch",
            "name": "거룡 갈비뼈가 이룬 유골 통로 관문",
            "desc": "암반에 박힌 거대한 백골 갈비뼈와 척추 마디가 아치를 이룬 통과형 유골 관문.",
            "w": 4,
            "h": 3,
            "foot_h": 1,
            "mode": "arch",
            "gate_kind": "structure",
            "dungeon_themes": ["cave", "volcano", "otherworld", "catacomb"],
            "tags": ["갈비뼈관문", "유골아치", "용뼈통로", "보스입구", "뼈아치"],
        },
        build_10_dragon_ribcage_spine_arch,
    ),
    (
        {
            "id": "bd-v8-dng-mana-crystal-geode-blue",
            "name": "암벽 뚫고 솟은 육각 청색 마정석 광맥",
            "desc": "어두운 정동 암반을 뚫고 투명한 사파이어빛 육각 결정 기둥이 솟아난 마정석 광맥.",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "organic",
            "dungeon_themes": ["cave", "mine", "ice", "tower"],
            "tags": ["마정석", "청색수정", "광맥", "정동결정", "마력광석"],
        },
        build_11_mana_crystal_geode_blue,
    ),
    (
        {
            "id": "bd-v8-dng-blood-ruby-crystal-cluster",
            "name": "화산암 위 자라난 화염 루비 결정군",
            "desc": "용암 맥이 흐르는 현무암 위로 날카로운 진홍빛 화염 루비 각기둥이 돋아난 결정군.",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "organic",
            "dungeon_themes": ["volcano", "mine", "otherworld"],
            "tags": ["루비결정", "화염광석", "화산암", "붉은수정", "광물"],
        },
        build_12_blood_ruby_crystal_cluster,
    ),
    (
        {
            "id": "bd-v8-dng-emerald-leyline-pylon",
            "name": "공중 부유 에메랄드 코어 지맥 공명탑",
            "desc": "청동 테두리 쌍갈래 석조 기둥 사이에 팔면체 에메랄드 코어가 떠 있는 지맥 공명탑.",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "dungeon_themes": ["forest", "temple", "tower", "labyrinth"],
            "tags": ["지맥공명탑", "에메랄드코어", "부유수정", "마력기둥", "유적탑"],
        },
        build_13_emerald_leyline_pylon,
    ),
    (
        {
            "id": "bd-v8-dng-save-goddess-crystal-fount",
            "name": "황금 빛기둥 성배와 수정 기억의 성소",
            "desc": "날개 돋친 백대리석 성배 기둥 위로 황금 고리와 청빛 수정이 빛나는 기억의 성소.",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "dungeon_themes": ["temple", "castle", "tower", "labyrinth"],
            "tags": ["기억의성소", "회복성소", "대리석성배", "날개기둥", "빛기둥"],
        },
        build_14_save_goddess_crystal_fount,
    ),
    (
        {
            "id": "bd-v8-dng-ancient-prophecy-stele",
            "name": "푸른 발광 고대문자 반파된 예언 석판",
            "desc": "모서리가 깨진 풍화 석판에 황금 태양 부조와 푸른 고대 점자 문양이 빛나는 예언비.",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "dungeon_themes": ["temple", "pyramid", "labyrinth"],
            "tags": ["예언석판", "고대비석", "발광문양", "태양부조", "유적석판"],
        },
        build_15_ancient_prophecy_stele,
    ),
    (
        {
            "id": "bd-v8-dng-demon-horned-bone-throne",
            "name": "백골과 흑요석 뿔 마계 군주 대옥좌",
            "desc": "진홍 융단 단상 위에 거대한 마족 뿔과 백골 해골 팔걸이로 장식한 흑요석 대옥좌.",
            "w": 3,
            "h": 3,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "dungeon_themes": ["otherworld", "catacomb", "volcano"],
            "tags": ["마계옥좌", "보스왕좌", "흑요석뿔", "백골장식", "마왕성"],
        },
        build_16_demon_horned_bone_throne,
    ),
    (
        {
            "id": "bd-v8-dng-void-portal-obsidian-gate",
            "name": "차원 소용돌이 흑요석 고대 포탈 관문",
            "desc": "청색 룬이 박힌 거대 흑요석 고리 아치 한가운데 남보랏빛 차원 소용돌이가 도는 관문.",
            "w": 4,
            "h": 4,
            "foot_h": 1,
            "mode": "arch",
            "gate_kind": "structure",
            "dungeon_themes": ["otherworld", "tower", "temple"],
            "tags": ["차원관문", "포탈아치", "흑요석문", "소용돌이", "이계입구"],
        },
        build_17_void_portal_obsidian_gate,
    ),
    (
        {
            "id": "bd-v8-dng-sun-mirror-reflector-pillar",
            "name": "회전식 황금 태양 반사경 퍼즐 기둥",
            "desc": "손잡이 달린 황동 회전판 사암 기둥 위에 빛을 반사하는 황금 태양 거울을 얹은 장치.",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "dungeon_themes": ["pyramid", "temple", "tower"],
            "tags": ["반사경기둥", "빛퍼즐", "태양거울", "회전장치", "유적기믹"],
        },
        build_18_sun_mirror_reflector_pillar,
    ),
    (
        {
            "id": "bd-v8-dng-elemental-pedestal-quartet",
            "name": "사원소 보주 올리는 고대 공물 받침대",
            "desc": "사각형 석조 상판 네 홈에 불·물·바람·빛 사원소 보주가 안치된 고대 공물 받침대.",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "dungeon_themes": ["temple", "tower", "labyrinth"],
            "tags": ["사원소보주", "공물받침대", "퍼즐석대", "원소구슬", "신전유물"],
        },
        build_19_elemental_pedestal_quartet,
    ),
    (
        {
            "id": "bd-v8-dng-fallen-colossus-stone-hand",
            "name": "이끼 유적 위로 솟은 고대 거신병 석조손",
            "desc": "흙과 이끼 유적 위로 솟아오른 거대 석조 손바닥 안에 청빛 고대 코어가 떠 있는 유물.",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "organic",
            "dungeon_themes": ["temple", "forest", "labyrinth", "cave"],
            "tags": ["거신병손", "석조유물", "고대골렘", "이끼유적", "마력코어"],
        },
        build_20_fallen_colossus_stone_hand,
    ),
]

REQUIRED_KEYS = {
    "id",
    "name",
    "desc",
    "w",
    "h",
    "foot_h",
    "mode",
    "gate_kind",
    "dungeon_themes",
    "tags",
}


def main() -> None:
    ramps, allowed_rgb, _ = load_ramps("fable-city.json")
    items: list[dict] = []
    seen_descs: set[str] = set()
    reports: list[dict] = []

    for meta, builder in SPECS:
        if set(meta.keys()) != REQUIRED_KEYS:
            raise RuntimeError(f"Invalid keys on {meta.get('id')}: {set(meta.keys())} != {REQUIRED_KEYS}")
        if meta["desc"] in seen_descs:
            raise RuntimeError(f"Duplicate desc on {meta['id']}: {meta['desc']}")
        seen_descs.add(meta["desc"])

        for tag in meta["tags"]:
            if ASCII_WORD_RE.search(tag):
                raise RuntimeError(f"ASCII word in tag '{tag}' on {meta['id']}")

        hay = " ".join([meta["name"], meta["desc"], *meta["tags"]])
        for rw in BEODEUL_RESERVED_WORDS:
            if rw in hay:
                raise RuntimeError(f"Reserved beodeul_city word '{rw}' in {meta['id']}: {hay}")

        cv = builder(ramps)
        if cv.w != meta["w"] * 16 or cv.h != meta["h"] * 16:
            raise RuntimeError(f"Dimension mismatch on {meta['id']}: ({cv.w}, {cv.h})")

        rep = save_and_verify(cv, PIECES_DIR, meta["id"], allowed_rgb, min_colors=8)
        reports.append(rep)
        items.append(meta)

    validate_worker_meta(items, 20, "beodeul_city")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"[w14] Successfully generated & verified {len(reports)}/20 sprites -> {PIECES_DIR}")
    for r in reports:
        print(f"  - {r['id']} ({r['width']}x{r['height']}px, {r['colors']} colors, sha={r['sha']})")
    print(f"[w14] Wrote metadata -> {META_PATH}")


if __name__ == "__main__":
    main()
