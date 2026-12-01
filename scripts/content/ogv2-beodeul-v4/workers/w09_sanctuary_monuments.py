#!/usr/bin/env python3
"""Worker W09 — Pack G: 『천년 마법사 여정』 Monuments, Hero Statues, soul_sanctuary Arch & Elven Ruins.

Produces 5 museum-grade 3/4 pixel-art kits locked 100% to `fable-city.json`
(`pv=0`, `av=0`, `#000000=0px`):
  1. `bd-v4-statue-hero-sword`  (32x48, 12f, rep=2) — Weathered bronze & verdigris Hero statue + Blue Moonflowers
  2. `bd-v4-statue-party-trio`  (64x48, 12f, rep=2) — Town-square Hero Party trio monument (Dwarf, Hero, Elven Mage)
  3. `bd-v4-sword-in-stone`     (32x32, 12f, rep=2) — Sacred forest shrine boulder pierced by the Hero's Sword
  4. `bd-v4-sanctuary-arch`       (64x64, 12f, rep=2) — Walk-through soul_sanctuary white-marble sanctuary portal arch
  5. `bd-v4-elven-pillar-pair`  (32x48,  1f, rep=0) — Intact fluted Elven lotus column + fractured stump & fallen drum
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

WORKERS_DIR = Path(__file__).resolve().parent
if str(WORKERS_DIR) not in sys.path:
    sys.path.insert(0, str(WORKERS_DIR))

from ogv2_craft import (  # noqa: E402
    Canvas,
    draw_foliage_cluster,
    draw_ground_shadow,
    draw_sparkle,
    fill_ashlar,
    fill_stone_top,
    hash2d,
    rc,
    save_png_kit,
    scatter_moss,
)


# ==============================================================================
# Shared Pack-G Botanical, Patina & Classical Marble Helpers
# ==============================================================================


def draw_blue_moonflower(cv: Canvas, cx: int, cy: int, variant: int = 0) -> None:
    """Sculpt a luminous ancient_hero Blue Moonflower (`푸른 달맞이꽃`) blossom + dark leafy calyx."""
    cv.px(cx - 1, cy + 1, rc("foliage", 1))
    cv.px(cx, cy + 1, rc("foliage", 2))
    cv.px(cx + 1, cy + 1, rc("foliage", 0))
    if variant % 3 == 0:
        cv.px(cx, cy - 1, rc("glass", 6))
        cv.px(cx - 1, cy, rc("blue", 5))
        cv.px(cx + 1, cy, rc("blue", 4))
        cv.px(cx, cy + 1, rc("blue", 3))
        cv.px(cx, cy, rc("white", 6))
    elif variant % 3 == 1:
        cv.px(cx - 1, cy, rc("glass", 5))
        cv.px(cx, cy - 1, rc("glass", 6))
        cv.px(cx, cy, rc("blue", 4))
        cv.px(cx + 1, cy, rc("blue", 3))
    else:
        cv.px(cx, cy, rc("glass", 6))
        cv.px(cx - 1, cy, rc("blue", 4))
        cv.px(cx + 1, cy - 1, rc("glass", 5))
        cv.px(cx + 1, cy, rc("foliage", 3))


def draw_leafy_turf_cushion(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    seed: int = 19,
) -> None:
    """Clustered dark-to-sunlit foliage cushion at monument bases (zero smooth ellipse)."""
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / max(1.0, float(rx))
            ny = (y - cy) / max(1.0, float(ry))
            h = hash2d(x, y, seed)
            wobble = ((h % 7) - 3) * 0.09
            d = nx * nx + ny * ny + wobble
            if d > 1.0:
                continue
            if d > 0.74:
                cv.px(x, y, rc("foliage", 1 if (nx + ny < -0.15) else 0))
            else:
                light = -nx * 0.6 - ny * 0.8
                if light > 0.32:
                    cv.px(x, y, rc("foliage", 4 + (h % 2)))
                elif light > -0.15:
                    cv.px(x, y, rc("foliage", 2 + (h % 2)))
                else:
                    cv.px(x, y, rc("foliage", 1 + (1 if h % 4 == 0 else 0)))


def bronze_patina_px(
    cv: Canvas,
    x: int,
    y: int,
    tone: int,
    *,
    patina_bias: int = 0,
    seed: int = 31,
) -> None:
    """Place weathered antique bronze (`cha`) mixed organically with turquoise verdigris (`midori`/`teal`)."""
    if tone <= 0:
        cv.px(x, y, rc("midori", 0) if patina_bias >= 1 else rc("cha", 0))
        return
    h = hash2d(x, y, seed)
    use_verdigris = (
        (patina_bias >= 2)
        or (patina_bias == 1 and (h % 3 != 0))
        or (patina_bias == 0 and (h % 5 == 0))
    )
    if use_verdigris:
        if tone >= 5 and patina_bias >= 2:
            cv.px(x, y, rc("teal", min(5, tone - 1)))
        else:
            cv.px(x, y, rc("midori", min(6, tone)))
    else:
        cv.px(x, y, rc("cha", min(7, tone + 1)))


def draw_fluted_marble_shaft(
    cv: Canvas,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    *,
    drum_step: int = 9,
    seed: int = 53,
) -> None:
    """Sculpt a cylindrical 3/4 fluted white-marble column shaft with vertical shadow grooves & drum seams."""
    w = x1 - x0 + 1
    for y in range(y0, y1 + 1):
        is_seam = (
            drum_step > 0
            and ((y - y0) > 1)
            and ((y - y0) < (y1 - y0 - 1))
            and ((y - y0) % drum_step == 0)
        )
        for x in range(x0, x1 + 1):
            rx = x - x0
            if rx == 0 or rx == w - 1:
                c = rc("coolwhite", 0)
            else:
                t = (rx - 0.5) / max(1.0, w - 2.0)
                is_flute = (rx in (2, 4, 6, 8)) and (rx < w - 2)
                if t < 0.28:
                    c = rc("coolwhite", 3) if is_flute else rc("white", 5)
                elif t < 0.52:
                    c = rc("coolwhite", 3) if is_flute else rc("white", 6)
                elif t < 0.76:
                    c = rc("coolwhite", 2) if is_flute else rc("white", 4)
                else:
                    c = rc("coolwhite", 1) if is_flute else rc("coolwhite", 2)
                if is_seam and rx not in (0, w - 1):
                    h = hash2d(x, y, seed)
                    if h % 4 != 0:
                        c = rc("coolwhite", 2 if t < 0.55 else 1)
            cv.px(x, y, c)


def _sculpt_hero_head(cv: Canvas, cx: int, top_y: int) -> None:
    """Sculpt ancient_hero's layered shoulder-length windswept hair, circlet, and calm bronze face."""
    # Rounded crown (narrower at top, flaring outward toward shoulders!)
    cv.hline(cx - 2, cx + 1, top_y, rc("midori", 0))
    cv.px(cx - 3, top_y + 1, rc("midori", 0))
    cv.hline(cx - 2, cx + 1, top_y + 1, rc("teal", 5))
    cv.px(cx + 1, top_y + 1, rc("midori", 5))
    cv.px(cx + 2, top_y + 1, rc("midori", 0))

    # Upper hair dome & sunlit bangs (top_y + 2)
    cv.px(cx - 3, top_y + 2, rc("midori", 0))
    cv.px(cx - 2, top_y + 2, rc("teal", 5))
    cv.hline(cx - 1, cx + 1, top_y + 2, rc("midori", 5))
    cv.px(cx + 2, top_y + 2, rc("midori", 4))
    cv.px(cx + 3, top_y + 2, rc("cha", 0))

    # Heroic circlet band across brow + side bangs (top_y + 3)
    cv.px(cx - 4, top_y + 3, rc("midori", 0))
    cv.px(cx - 3, top_y + 3, rc("teal", 4))
    cv.px(cx - 2, top_y + 3, rc("cha", 6))
    cv.px(cx - 1, top_y + 3, rc("yellow", 4))
    cv.px(cx, top_y + 3, rc("cha", 5))
    cv.px(cx + 1, top_y + 3, rc("midori", 4))
    cv.px(cx + 2, top_y + 3, rc("midori", 4))
    cv.px(cx + 3, top_y + 3, rc("cha", 0))

    # Face cheeks framed by draping layered hair locks (top_y + 4)
    cv.px(cx - 4, top_y + 4, rc("midori", 0))
    cv.px(cx - 3, top_y + 4, rc("midori", 5))
    cv.px(cx - 2, top_y + 4, rc("cha", 5))
    cv.px(cx - 1, top_y + 4, rc("cha", 5))
    cv.px(cx, top_y + 4, rc("cha", 4))
    cv.px(cx + 1, top_y + 4, rc("cha", 3))
    cv.px(cx + 2, top_y + 4, rc("midori", 4))
    cv.px(cx + 3, top_y + 4, rc("midori", 3))
    cv.px(cx + 4, top_y + 4, rc("cha", 0))

    # Lower face + windswept side hair flaring out toward pauldrons (top_y + 5)
    cv.px(cx - 4, top_y + 5, rc("midori", 0))
    cv.px(cx - 3, top_y + 5, rc("midori", 4))
    cv.px(cx - 2, top_y + 5, rc("cha", 3))
    cv.px(cx - 1, top_y + 5, rc("cha", 5))
    cv.px(cx, top_y + 5, rc("cha", 4))
    cv.px(cx + 1, top_y + 5, rc("cha", 2))
    cv.px(cx + 2, top_y + 5, rc("midori", 3))
    cv.px(cx + 3, top_y + 5, rc("teal", 3))
    cv.px(cx + 4, top_y + 5, rc("cha", 0))

    # Tapered chin + fluttering shoulder-length hair tips (top_y + 6 .. top_y + 7)
    cv.px(cx - 4, top_y + 6, rc("midori", 0))
    cv.px(cx - 3, top_y + 6, rc("teal", 4))
    cv.px(cx - 2, top_y + 6, rc("cha", 1))
    cv.px(cx - 1, top_y + 6, rc("cha", 4))
    cv.px(cx, top_y + 6, rc("cha", 3))
    cv.px(cx + 1, top_y + 6, rc("cha", 1))
    cv.px(cx + 2, top_y + 6, rc("midori", 4))
    cv.px(cx + 3, top_y + 6, rc("midori", 3))
    cv.px(cx + 4, top_y + 6, rc("cha", 0))
    cv.hline(cx - 1, cx, top_y + 7, rc("cha", 2))


# ==============================================================================
# 1. `bd-v4-statue-hero-sword` (32x48px, 12 frames, rep_frame=2)
# ==============================================================================


def _build_hero_statue_base() -> Canvas:
    cv = Canvas(32, 48)

    # Grounded 3/4 contact shadow
    draw_ground_shadow(cv, 16.2, 44.6, 13.5, 3.0)

    # --- Stepped 3/4 Coursed Limestone / Ashlar Plinth (y=30..45) ---
    fill_stone_top(cv, 4, 40, 27, 42, ramp="stone", base=5, slab_w=6, slab_h=3, seed=11)
    fill_ashlar(cv, 4, 42, 27, 45, ramp="stone", base=3, course_h=3, block_w=6, seed=17, contour=True)
    cv.hline(5, 21, 40, rc("white", 5))
    cv.vline(4, 40, 45, rc("stone", 1))
    cv.vline(27, 40, 45, rc("stone", 0))
    cv.hline(4, 27, 45, rc("stone", 0))

    # Upper pedestal body (x=7..24, y=33..40) + overhanging cornice top (x=6..25, y=30..33)
    fill_ashlar(cv, 7, 33, 24, 40, ramp="stone", base=4, course_h=3, block_w=6, seed=23, contour=True)
    fill_stone_top(cv, 6, 30, 25, 33, ramp="white", base=4, slab_w=5, slab_h=3, seed=29)
    cv.hline(7, 20, 30, rc("white", 6))
    cv.hline(7, 21, 33, rc("white", 5))
    cv.hline(22, 24, 33, rc("stone", 4))
    cv.hline(7, 24, 34, rc("stone", 1))
    cv.vline(6, 30, 33, rc("stone", 1))
    cv.vline(25, 30, 33, rc("stone", 0))

    # Commemorative antique bronze plaque on pedestal front (x=12..19, y=35..38)
    cv.rect(12, 35, 19, 38, rc("cha", 1))
    cv.rect(13, 36, 18, 37, rc("cha", 3))
    cv.px(13, 36, rc("midori", 3))
    cv.px(15, 36, rc("yellow", 4))
    cv.px(16, 36, rc("cha", 5))
    cv.px(18, 37, rc("midori", 2))

    scatter_moss(cv, 5, 38, 12, 45, density=4, seed=41)
    scatter_moss(cv, 20, 39, 26, 45, density=5, seed=43)

    # Cast bronze statue socle resting on top plane + cast shadow rightwards
    cv.hline(15, 23, 31, rc("stone", 2))
    cv.hline(16, 23, 32, rc("stone", 2))
    cv.rect(10, 29, 21, 31, rc("cha", 1))
    cv.hline(11, 20, 29, rc("midori", 4))
    cv.hline(11, 18, 30, rc("cha", 4))
    cv.hline(19, 20, 30, rc("cha", 2))
    cv.px(10, 29, rc("midori", 0))
    cv.px(21, 29, rc("cha", 0))

    # --- Heroic Bronze & Verdigris Statue of ancient_hero (y=3..29) ---
    # 1) Flowing asymmetric wind-swept Hero's Cloak flaring outward toward bottom-right
    cape_rows: list[tuple[int, int, int]] = [
        (12, 10, 21),
        (13, 10, 21),
        (14, 10, 22),
        (15, 9, 22),
        (16, 9, 22),
        (17, 9, 23),
        (18, 9, 23),
        (19, 8, 23),
        (20, 8, 24),
        (21, 8, 24),
        (22, 8, 25),
        (23, 8, 25),
        (24, 7, 25),
        (25, 7, 25),
        (26, 8, 25),
        (27, 9, 24),
        (28, 10, 23),
    ]
    for y, xa, xb in cape_rows:
        for x in range(xa, xb + 1):
            if x == xa:
                cv.px(x, y, rc("midori", 0))
            elif x == xb:
                cv.px(x, y, rc("cha", 0))
            elif x <= xa + 2:
                # Diagonal sunlit verdigris fold along left edge
                tone = 5 if x == xa + 1 and y < 23 else 4
                bronze_patina_px(cv, x, y, tone, patina_bias=2, seed=51)
            elif x >= xb - 3:
                # Billowing right cape drapery flute
                is_ridge = (x + (y // 2)) % 3 == 0
                bronze_patina_px(cv, x, y, 4 if is_ridge else 2, patina_bias=1 if is_ridge else 0, seed=53)
            else:
                cv.px(x, y, rc("cha", 1) if (x + y) % 3 else rc("midori", 1))
    cv.hline(7, 10, 26, rc("midori", 0))
    cv.hline(22, 24, 28, rc("cha", 0))
    cv.px(25, 27, rc("cha", 0))

    # 2) Armored Hero Boots & Greaves (left leg x=12..14, right leg x=17..19, y=22..29)
    for lx, patina_b in ((12, 1), (17, 0)):
        for y in range(22, 29):
            cv.px(lx, y, rc("midori", 4) if patina_b else rc("cha", 4))
            cv.px(lx + 1, y, rc("cha", 3))
            cv.px(lx + 2, y, rc("cha", 1))
        cv.px(lx, 23, rc("teal", 4) if patina_b else rc("midori", 4))
        cv.px(lx + 1, 23, rc("cha", 5))
        cv.px(lx, 28, rc("cha", 4))
        cv.px(lx + 1, 28, rc("cha", 2))

    # 3) Tunic Skirt, Cuirass & Broad Shoulder Pauldrons (y=11..22)
    for y in range(12, 22):
        for x in range(12, 20):
            if x == 12:
                cv.px(x, y, rc("midori", 4))
            elif x == 19:
                cv.px(x, y, rc("cha", 2))
            elif x < 16:
                bronze_patina_px(cv, x, y, 4 if y < 17 else 3, patina_bias=1, seed=61)
            else:
                bronze_patina_px(cv, x, y, 3 if y < 16 else 2, patina_bias=0, seed=63)

    # Sculpted Left & Right Pauldrons (y=10..14)
    cv.hline(10, 13, 10, rc("midori", 0))
    cv.hline(9, 13, 11, rc("teal", 5))
    cv.px(8, 11, rc("midori", 0))
    cv.hline(9, 13, 12, rc("teal", 4))
    cv.hline(10, 13, 13, rc("midori", 4))
    cv.px(8, 12, rc("midori", 0))

    cv.hline(18, 21, 10, rc("cha", 0))
    cv.hline(18, 22, 11, rc("midori", 4))
    cv.px(23, 11, rc("cha", 0))
    cv.hline(18, 22, 12, rc("cha", 4))
    cv.hline(18, 21, 13, rc("cha", 3))
    cv.px(23, 12, rc("cha", 0))

    # Heroic Cape Scarf & Medallion Clasp (y=11..13, x=13..18)
    cv.hline(13, 18, 11, rc("midori", 5))
    cv.hline(14, 17, 12, rc("cha", 5))
    cv.px(15, 12, rc("yellow", 4))
    cv.px(16, 12, rc("cha", 6))

    # 4) Windswept Hero Head & Hair (cx=16, top_y=3..10)
    _sculpt_hero_head(cv, 16, 3)

    # 5) Arms & Clasped Hands Resting on Planted Greatsword (y=14..29)
    cv.line(10, 13, 14, 15, rc("midori", 4))
    cv.line(10, 14, 14, 16, rc("cha", 3))
    cv.line(21, 13, 17, 15, rc("cha", 4))
    cv.line(21, 14, 17, 16, rc("cha", 2))

    # Pommel & Clasped Gauntlets (x=14..17, y=14..16)
    cv.hline(15, 16, 14, rc("yellow", 4))
    cv.hline(14, 17, 15, rc("cha", 5))
    cv.px(14, 15, rc("teal", 4))
    cv.hline(14, 17, 16, rc("cha", 4))
    cv.px(15, 16, rc("cha", 6))

    # Winged Bronze Crossguard (x=11..20, y=17..18)
    cv.px(11, 17, rc("teal", 5))
    cv.px(10, 17, rc("midori", 0))
    cv.hline(12, 19, 18, rc("cha", 5))
    cv.px(12, 18, rc("teal", 4))
    cv.px(13, 18, rc("teal", 5))
    cv.px(15, 18, rc("yellow", 4))
    cv.px(16, 18, rc("cha", 6))
    cv.px(19, 18, rc("cha", 3))
    cv.px(20, 17, rc("cha", 4))
    cv.px(21, 17, rc("cha", 0))

    # Vertical Planted Greatsword Blade (x=15..16, y=19..29)
    for y in range(19, 30):
        cv.px(14, y, rc("midori", 0) if y < 28 else rc("cha", 1))
        cv.px(15, y, rc("teal", 5) if y % 3 != 0 else rc("midori", 5))
        cv.px(16, y, rc("cha", 4) if y < 26 else rc("cha", 3))
        cv.px(17, y, rc("cha", 0) if y < 28 else rc("cha", 1))
    cv.px(15, 29, rc("teal", 5))
    cv.px(16, 29, rc("cha", 5))

    # --- ancient_hero's Blue Moonflowers (`푸른 달맞이꽃`) Blooming Around Plinth Base ---
    draw_leafy_turf_cushion(cv, 7, 44, 5, 2, seed=71)
    draw_leafy_turf_cushion(cv, 24, 44, 5, 2, seed=73)
    draw_leafy_turf_cushion(cv, 15, 45, 3, 1, seed=77)
    for fx, fy, fv in (
        (5, 43, 0),
        (8, 42, 1),
        (10, 44, 2),
        (14, 45, 1),
        (21, 44, 0),
        (24, 42, 2),
        (27, 44, 1),
    ):
        draw_blue_moonflower(cv, fx, fy, fv)
    cv.px(18, 45, rc("white", 6))
    cv.px(19, 45, rc("foliage", 3))

    return cv


def build_statue_hero_sword() -> None:
    base = _build_hero_statue_base()
    frames: list[Canvas] = []
    n_frames = 12

    glint_ys: list[int | None] = [18, 19, 21, 23, 25, 27, 28, 29, None, 15, None, None]

    for f in range(n_frames):
        cv = base.clone()
        gy = glint_ys[f]
        if gy is not None:
            if gy >= 18:
                cv.px(15, gy, rc("white", 6))
                cv.px(16, gy, rc("yellow", 5))
                if gy - 1 >= 18:
                    cv.px(15, gy - 1, rc("yellow", 5))
                if gy + 1 <= 29:
                    cv.px(15, gy + 1, rc("glass", 6))
                if f in (0, 2, 5):
                    draw_sparkle(
                        cv,
                        15,
                        gy,
                        2 if f == 2 else 1,
                        core=rc("white", 6),
                        arm=rc("yellow", 5),
                    )
            else:
                draw_sparkle(cv, 15, 6, 1, core=rc("white", 6), arm=rc("yellow", 4))
                cv.px(15, 14, rc("yellow", 5))

        for m_idx in range(2):
            prog = ((f / n_frames) + m_idx * 0.5) % 1.0
            px = int(round(6 + prog * 20 + math.sin(prog * math.tau + m_idx) * 1.5))
            py = int(round(12 + prog * 26 + math.cos(prog * math.tau * 2.0 + m_idx) * 1.2))
            if 2 <= px <= 29 and 4 <= py <= 41:
                cv.px(px, py, rc("glass", 6) if (f + m_idx) % 2 == 0 else rc("blue", 5))
                if prog < 0.75:
                    cv.px_if_empty(px - 1, py, rc("blue", 4))

        frames.append(cv)

    save_png_kit("bd-v4-statue-hero-sword", frames, rep_frame=2)


# ==============================================================================
# 2. `bd-v4-statue-party-trio` (64x48px, 12 frames, rep_frame=2)
# ==============================================================================


def _sculpt_dwarf_warrior_statue(cv: Canvas) -> None:
    """Left statue (`x=6..21, y=12..32`): Stout bearded Dwarf warrior (Eisen) with horned helm & battleaxe."""
    cv.rect(11, 30, 20, 32, rc("cha", 1))
    cv.hline(12, 19, 30, rc("midori", 4))
    cv.hline(12, 18, 31, rc("cha", 4))

    # Heavy dwarf cloak & stocky armored body (x=10..21, y=19..30)
    for y in range(19, 30):
        xa = 10 if y >= 21 else 11
        xb = 21 if y >= 22 else 20
        for x in range(xa, xb + 1):
            if x == xa:
                cv.px(x, y, rc("midori", 0))
            elif x == xb:
                cv.px(x, y, rc("cha", 0))
            elif x == xa + 1:
                bronze_patina_px(cv, x, y, 4, patina_bias=2, seed=101)
            elif x >= xb - 1:
                bronze_patina_px(cv, x, y, 2, patina_bias=0, seed=103)
            else:
                bronze_patina_px(cv, x, y, 3 if y < 25 else 2, patina_bias=1, seed=107)

    # Stout armored boots (y=28..30)
    cv.rect(12, 28, 14, 30, rc("cha", 3))
    cv.px(12, 28, rc("midori", 4))
    cv.rect(17, 28, 19, 30, rc("cha", 2))
    cv.px(17, 28, rc("cha", 4))

    # Broad dwarf pauldrons (x=10..13 and x=18..21, y=18..20)
    cv.hline(10, 13, 18, rc("teal", 4))
    cv.hline(10, 13, 19, rc("midori", 4))
    cv.hline(18, 20, 18, rc("midori", 3))
    cv.hline(18, 21, 19, rc("cha", 4))

    # Vertical braided dwarf beard (3 distinct vertical braids over chest, x=13..18, y=18..26)
    for y in range(18, 26):
        xa = 13 if y < 24 else 14
        xb = 18 if y < 24 else 17
        for x in range(xa, xb + 1):
            if x in (13, 15, 17):
                # Sunlit bronze braid ridges with horizontal tie bands at y=22, 24
                cv.px(x, y, rc("yellow", 4) if y == 23 and x == 15 else rc("cha", 5 if x <= 15 else 4))
            else:
                cv.px(x, y, rc("midori", 3) if y < 22 else rc("cha", 2))
    cv.hline(14, 17, 25, rc("cha", 4))
    cv.px(15, 26, rc("cha", 4))
    cv.px(16, 26, rc("cha", 2))

    # Horned Dwarf Greathelm (x=12..19, y=13..17 + curved bull horns x=9..11, 20..22)
    cv.hline(13, 18, 13, rc("midori", 0))
    cv.hline(13, 18, 14, rc("teal", 5))
    cv.px(17, 14, rc("midori", 4))
    cv.px(18, 14, rc("cha", 4))
    cv.hline(12, 19, 15, rc("midori", 5))
    cv.px(18, 15, rc("cha", 4))
    cv.px(19, 15, rc("cha", 0))
    cv.hline(12, 19, 16, rc("cha", 4))
    # T-visor slit + bronze noseguard
    cv.hline(13, 18, 17, rc("cha", 0))
    cv.px(15, 17, rc("cha", 5))
    cv.px(16, 17, rc("cha", 4))

    # Sweeping Curved Bull Horns (rising cleanly to y=12!)
    cv.px(11, 15, rc("cha", 6))
    cv.px(10, 14, rc("teal", 5))
    cv.px(9, 13, rc("teal", 5))
    cv.px(10, 12, rc("yellow", 4))
    cv.px(9, 12, rc("midori", 0))
    cv.px(20, 15, rc("cha", 5))
    cv.px(21, 14, rc("cha", 6))
    cv.px(21, 13, rc("cha", 5))
    cv.px(21, 12, rc("cha", 4))
    cv.px(22, 12, rc("cha", 0))

    # Double-Bitted Butterfly Battleaxe at x=6..12, y=12..31
    cv.vline(9, 12, 31, rc("cha", 3))
    cv.vline(10, 13, 30, rc("cha", 1))
    cv.px(9, 12, rc("yellow", 4))
    # Butterfly crescent blades: wide tips at x=6,12, notched waist near haft at y=14,20
    blade_rows = (
        (14, (6, 7, 11, 12)),
        (15, (6, 7, 8, 9, 10, 11, 12)),
        (16, (6, 7, 8, 9, 10, 11, 12)),
        (17, (7, 8, 9, 10, 11)),
        (18, (6, 7, 8, 9, 10, 11, 12)),
        (19, (6, 7, 8, 9, 10, 11, 12)),
        (20, (6, 7, 11, 12)),
    )
    for y, xs in blade_rows:
        for x in xs:
            if x == 9:
                cv.px(x, y, rc("cha", 6))
            elif x <= 7:
                cv.px(x, y, rc("teal", 5) if x == 6 else rc("midori", 4))
            elif x >= 11:
                cv.px(x, y, rc("cha", 5) if x == 12 else rc("cha", 4))
            else:
                cv.px(x, y, rc("midori", 3) if x < 9 else rc("cha", 3))
        cv.px_if_empty(min(xs) - 1, y, rc("midori", 0))
    cv.rect(9, 21, 11, 23, rc("cha", 5))


def _sculpt_center_hero_statue(cv: Canvas) -> None:
    """Center statue (`x=25..39, y=3..32`, tallest): Hero ancient_hero with windswept hair, cape & greatsword."""
    cv.rect(26, 29, 37, 32, rc("cha", 1))
    cv.hline(27, 36, 29, rc("teal", 4))
    cv.hline(27, 35, 30, rc("cha", 4))
    cv.hline(27, 36, 31, rc("cha", 2))

    # Sweeping asymmetric cloak (x=24..39, y=11..29)
    for y in range(11, 29):
        xa = 26 if y < 16 else (25 if y < 22 else 24)
        xb = 37 if y < 15 else (38 if y < 21 else 39)
        for x in range(xa, xb + 1):
            if x == xa:
                cv.px(x, y, rc("midori", 0))
            elif x == xb:
                cv.px(x, y, rc("cha", 0))
            elif x <= xa + 1:
                bronze_patina_px(cv, x, y, 4, patina_bias=2, seed=121)
            elif x >= xb - 2:
                is_fold = (x + (y // 2)) % 2 == 0
                bronze_patina_px(cv, x, y, 3 if is_fold else 2, patina_bias=1 if is_fold else 0, seed=123)
            else:
                cv.px(x, y, rc("cha", 1) if (x + y) % 2 else rc("midori", 1))

    # Heroic boots (x=28..30, x=33..35, y=23..29)
    for lx, pb in ((28, 1), (33, 0)):
        for y in range(23, 29):
            cv.px(lx, y, rc("midori", 4) if pb else rc("cha", 4))
            cv.px(lx + 1, y, rc("cha", 3))
        cv.px(lx, 24, rc("teal", 4) if pb else rc("cha", 5))

    # Torso & broad shoulder pauldrons (y=10..22)
    for y in range(11, 22):
        for x in range(28, 36):
            bronze_patina_px(cv, x, y, 4 if x < 32 else 3, patina_bias=1 if x < 32 else 0, seed=131)
    cv.hline(26, 29, 10, rc("midori", 0))
    cv.hline(26, 29, 11, rc("teal", 5))
    cv.hline(26, 29, 12, rc("midori", 4))
    cv.hline(34, 37, 10, rc("cha", 0))
    cv.hline(34, 37, 11, rc("midori", 4))
    cv.hline(34, 37, 12, rc("cha", 4))
    cv.px(31, 12, rc("yellow", 4))
    cv.px(32, 12, rc("cha", 6))

    # Windswept Hero Head & Hair (cx=32, top_y=3..10)
    _sculpt_hero_head(cv, 32, 3)

    # Clasped Hands + Vertical Planted Greatsword (x=27..36, y=14..29)
    cv.hline(31, 32, 14, rc("yellow", 4))
    cv.hline(30, 33, 15, rc("cha", 5))
    cv.hline(30, 33, 16, rc("cha", 4))
    cv.hline(28, 35, 17, rc("cha", 5))
    cv.px(27, 16, rc("teal", 5))
    cv.px(36, 16, rc("cha", 4))
    cv.px(31, 17, rc("yellow", 4))
    cv.px(32, 17, rc("cha", 6))
    for y in range(18, 30):
        cv.px(30, y, rc("midori", 0) if y < 28 else rc("cha", 1))
        cv.px(31, y, rc("teal", 5) if y % 2 == 0 else rc("midori", 5))
        cv.px(32, y, rc("cha", 4))
        cv.px(33, y, rc("cha", 0) if y < 28 else rc("cha", 1))


def _sculpt_elven_mage_statue(cv: Canvas) -> None:
    """Right statue (`x=40..57, y=8..32`): Slender twin-tailed Elven mage (elven_journey) with crescent staff."""
    cv.rect(43, 30, 52, 32, rc("cha", 1))
    cv.hline(44, 51, 30, rc("midori", 4))
    cv.hline(44, 50, 31, rc("cha", 4))

    # Iconic High-Arched Long Twin-Tails (flaring out from temples y=9..10 down to y=23 with clear gap!)
    left_tail = [
        (44, 9), (43, 9), (42, 10), (41, 11), (41, 12), (41, 13), (41, 14),
        (41, 15), (41, 16), (40, 17), (40, 18), (40, 19), (40, 20), (41, 21), (41, 22),
    ]
    right_tail = [
        (50, 9), (51, 9), (52, 10), (52, 11), (53, 12), (53, 13), (53, 14),
        (53, 15), (53, 16), (53, 17), (53, 18), (53, 19), (53, 20), (52, 21), (52, 22),
    ]
    for idx, (lx, ly) in enumerate(left_tail):
        cv.px(lx - 1, ly, rc("midori", 0))
        cv.px(lx, ly, rc("teal", 5) if idx < 8 else rc("midori", 5))
        cv.px(lx + 1, ly, rc("midori", 3) if idx < 11 else rc("midori", 0))
    for idx, (rx_t, ry_t) in enumerate(right_tail):
        cv.px(rx_t - 1, ry_t, rc("midori", 4) if idx < 7 else rc("cha", 3))
        cv.px(rx_t, ry_t, rc("cha", 4 if idx < 8 else 3))
        cv.px(rx_t + 1, ry_t, rc("cha", 0))

    # Slender Mage Robe / A-line Skirt & Boots (x=44..50, y=20..30)
    for y in range(20, 28):
        xa = 45 if y < 23 else 44
        xb = 49 if y < 23 else 50
        for x in range(xa, xb + 1):
            if x == xa:
                cv.px(x, y, rc("midori", 4))
            elif x == xb:
                cv.px(x, y, rc("cha", 2))
            else:
                bronze_patina_px(cv, x, y, 4 if x <= 47 else 3, patina_bias=1, seed=151)
        cv.px(xa - 1, y, rc("midori", 0))
        cv.px(xb + 1, y, rc("cha", 0))
    cv.hline(44, 50, 27, rc("cha", 5))
    cv.vline(46, 28, 30, rc("midori", 4))
    cv.vline(48, 28, 30, rc("cha", 4))
    cv.vline(49, 28, 30, rc("cha", 2))

    # elven_journey's Iconic Shoulder Capelet (x=44..50, y=15..19)
    for y in range(15, 20):
        for x in range(44, 51):
            if y == 19:
                cv.px(x, y, rc("cha", 5) if x < 49 else rc("cha", 4))
            else:
                cv.px(x, y, rc("teal", 4) if x <= 46 else rc("midori", 4 if x <= 48 else 3))
    cv.px(47, 15, rc("yellow", 4))

    # Elven Head, Soft Sculptural Face & Long Pointed Ears (x=43..51, y=8..14)
    cv.hline(45, 49, 8, rc("midori", 0))
    cv.hline(45, 49, 9, rc("teal", 5))
    cv.hline(45, 49, 10, rc("midori", 5))
    # Horizontal pointed Elven ears at y=11
    cv.px(43, 11, rc("teal", 5))
    cv.px(44, 11, rc("midori", 5))
    cv.px(50, 11, rc("cha", 5))
    cv.px(51, 11, rc("cha", 4))
    # Soft bronze facial planes (subtle `cha[3]` eye hollows so no harsh dark goggles!)
    cv.hline(45, 49, 11, rc("cha", 5))
    cv.px(45, 12, rc("midori", 4))
    cv.px(46, 12, rc("cha", 3))
    cv.px(47, 12, rc("cha", 5))
    cv.px(48, 12, rc("cha", 3))
    cv.px(49, 12, rc("cha", 4))
    cv.hline(46, 48, 13, rc("cha", 4))
    cv.hline(46, 48, 14, rc("cha", 2))

    # Crescent-Tipped Mage Staff at x=53..58, y=7..31
    cv.vline(55, 13, 31, rc("cha", 4))
    cv.vline(56, 13, 31, rc("cha", 1))
    cv.hline(50, 55, 17, rc("cha", 4))
    cv.hline(50, 55, 18, rc("cha", 2))
    # Golden-bronze crescent finial (x=53..58, y=7..12) + crimson gem core at (55..56, 9..10)
    cv.hline(54, 57, 7, rc("yellow", 4))
    cv.px(53, 8, rc("yellow", 4))
    cv.px(53, 9, rc("cha", 6))
    cv.px(53, 10, rc("cha", 5))
    cv.px(54, 11, rc("cha", 5))
    cv.px(57, 8, rc("cha", 5))
    cv.px(58, 9, rc("cha", 3))
    cv.px(57, 11, rc("cha", 4))
    cv.hline(54, 56, 12, rc("cha", 5))
    cv.px(55, 9, rc("aka", 6))
    cv.px(56, 9, rc("red", 4))
    cv.px(55, 10, rc("red", 4))
    cv.px(56, 10, rc("red", 2))


def _build_party_trio_base() -> Canvas:
    cv = Canvas(64, 48)

    draw_ground_shadow(cv, 32.0, 44.8, 29.5, 3.0)

    # --- Wide Monumental Town-Square Ashlar Dais (x=3..60, y=31..46) ---
    fill_stone_top(cv, 3, 41, 60, 43, ramp="stone", base=5, slab_w=8, slab_h=3, seed=201)
    fill_ashlar(cv, 3, 43, 60, 45, ramp="stone", base=3, course_h=3, block_w=8, seed=207, contour=True)
    cv.hline(4, 52, 41, rc("white", 5))
    cv.hline(3, 60, 45, rc("stone", 0))

    fill_ashlar(cv, 6, 34, 57, 41, ramp="stone", base=4, course_h=3, block_w=8, seed=211, contour=True)
    fill_stone_top(cv, 5, 31, 58, 34, ramp="white", base=4, slab_w=7, slab_h=3, seed=213)
    cv.hline(6, 50, 31, rc("white", 6))
    cv.hline(6, 52, 34, rc("white", 5))
    cv.hline(6, 57, 35, rc("stone", 1))

    for px_x in (22, 40):
        cv.vline(px_x, 34, 41, rc("white", 4))
        cv.vline(px_x + 1, 34, 41, rc("stone", 2))

    # Carved Relief Plaque in Center (x=26..37, y=36..40)
    cv.rect(26, 36, 37, 40, rc("cha", 1))
    cv.rect(27, 37, 36, 39, rc("cha", 3))
    cv.hline(28, 35, 37, rc("cha", 4))
    cv.px(31, 37, rc("yellow", 5))
    cv.px(32, 37, rc("yellow", 4))
    cv.px(30, 38, rc("yellow", 3))
    cv.px(31, 38, rc("yellow", 4))
    cv.px(32, 38, rc("yellow", 4))
    cv.px(33, 38, rc("yellow", 3))
    cv.px(27, 39, rc("midori", 3))
    cv.px(36, 39, rc("midori", 2))

    _sculpt_dwarf_warrior_statue(cv)
    _sculpt_center_hero_statue(cv)
    _sculpt_elven_mage_statue(cv)

    # --- Ceremonial Floral Wreath & Blue Moonflower Beds Along Front Step ---
    scatter_moss(cv, 4, 39, 20, 45, density=5, seed=223)
    scatter_moss(cv, 43, 39, 59, 45, density=5, seed=227)

    draw_leafy_turf_cushion(cv, 31, 43, 6, 2, seed=229)
    for wx, wy, wc in (
        (27, 43, rc("white", 6)),
        (29, 42, rc("yellow", 5)),
        (31, 42, rc("glass", 6)),
        (33, 42, rc("yellow", 5)),
        (35, 43, rc("pink", 5)),
        (30, 44, rc("blue", 5)),
        (33, 44, rc("white", 6)),
    ):
        cv.px(wx, wy, wc)

    draw_leafy_turf_cushion(cv, 11, 44, 7, 2, seed=233)
    draw_leafy_turf_cushion(cv, 52, 44, 7, 2, seed=239)
    for fx, fy, fv in (
        (6, 44, 0),
        (9, 43, 1),
        (12, 44, 2),
        (15, 43, 0),
        (18, 45, 1),
        (46, 45, 2),
        (49, 43, 0),
        (52, 44, 1),
        (55, 43, 2),
        (58, 44, 0),
    ):
        draw_blue_moonflower(cv, fx, fy, fv)

    return cv


def build_statue_party_trio() -> None:
    base = _build_party_trio_base()
    frames: list[Canvas] = []
    n_frames = 12

    for f in range(n_frames):
        cv = base.clone()

        if f in (0, 1, 2, 3):
            ay = 15 + f
            cv.px(6, ay, rc("white", 6))
            cv.px(7, ay, rc("yellow", 5))
            if f == 1:
                draw_sparkle(cv, 6, 16, 2, core=rc("white", 6), arm=rc("yellow", 5))

        if f in (1, 2, 3, 4, 5):
            sy = 18 + (f - 1) * 2
            cv.px(31, sy, rc("white", 6))
            cv.px(32, sy, rc("yellow", 5))
            if sy + 1 <= 29:
                cv.px(31, sy + 1, rc("glass", 6))
            if f == 2:
                draw_sparkle(cv, 31, 20, 2, core=rc("white", 6), arm=rc("yellow", 5))
                draw_sparkle(cv, 55, 9, 1, core=rc("yellow", 5), arm=rc("aka", 6))

        if f in (6, 7, 8, 9, 10):
            strength = 2 if f == 8 else 1
            draw_sparkle(cv, 55, 9, strength, core=rc("white", 6), arm=rc("yellow", 5))
            cv.px(54, 8, rc("yellow", 5))

        mote_anchors = ((14, 11), (32, 7), (49, 10))
        for m_i, (mx, my) in enumerate(mote_anchors):
            prog = ((f / n_frames) + m_i * 0.33) % 1.0
            dx = int(round(math.sin(prog * math.tau + m_i) * 2.5))
            dy = int(round(prog * 14))
            px, py = mx + dx, my + dy
            if 4 <= px <= 59 and 3 <= py <= 38:
                c = rc("white", 6) if (f + m_i) % 3 == 0 else rc("yellow", 5 if prog < 0.5 else 4)
                cv.px(px, py, c)

        frames.append(cv)

    save_png_kit("bd-v4-statue-party-trio", frames, rep_frame=2)


# ==============================================================================
# 3. `bd-v4-sword-in-stone` (32x32px, 12 frames, rep_frame=2)
# ==============================================================================


def _build_sword_in_stone_base() -> Canvas:
    cv = Canvas(32, 32)

    draw_ground_shadow(cv, 16.0, 28.4, 13.5, 3.0)
    draw_leafy_turf_cushion(cv, 15, 27, 13, 3, seed=307)

    # --- Sacred Forest Shrine Angular Faceted Boulder + Side Anchor Stones ---
    boulder_outer = [
        (7, 16),
        (13, 14),
        (20, 14),
        (26, 17),
        (28, 23),
        (26, 28),
        (19, 28),
        (9, 28),
        (4, 26),
        (3, 21),
    ]
    cv.poly(boulder_outer, rc("stone", 0))

    # Crisp 3/4 angular rock facets (top sunlit table, front-left bevel, front-right plane, dark right cliff)
    cv.poly([(8, 16), (13, 15), (19, 15), (18, 19), (10, 19), (6, 18)], rc("stone", 5))
    cv.poly([(9, 16), (13, 15), (15, 18), (9, 18)], rc("stone", 6))
    cv.poly([(4, 21), (10, 19), (15, 20), (14, 27), (8, 27), (5, 25)], rc("stone", 4))
    cv.poly([(5, 21), (9, 20), (11, 24), (6, 25)], rc("flagstone", 4))
    cv.poly([(15, 20), (21, 18), (22, 27), (14, 27)], rc("stone", 3))
    cv.poly([(20, 15), (25, 17), (27, 23), (25, 27), (22, 27), (21, 18)], rc("ibushi", 2))
    cv.poly([(22, 19), (26, 22), (25, 26), (22, 26)], rc("stone", 1))

    # Chiseled facet ridges & subtle sacred carved diamond mark on front stone face
    cv.line(6, 18, 14, 20, rc("stone", 6))
    cv.line(15, 20, 21, 18, rc("flagstone", 5))
    cv.px(15, 23, rc("stone", 2))
    cv.px(14, 24, rc("stone", 2))
    cv.px(16, 24, rc("stone", 2))
    cv.px(15, 25, rc("stone", 2))
    cv.px(15, 24, rc("glass", 4))
    cv.line(10, 22, 12, 26, rc("stone", 2))
    cv.line(20, 21, 22, 25, rc("stone", 1))

    # Shattered socket cleft at y=17..19 where blade pierces stone
    cv.hline(13, 18, 18, rc("stone", 0))
    cv.px(12, 17, rc("stone", 1))
    cv.px(19, 17, rc("stone", 1))
    cv.px(13, 19, rc("stone", 2))
    cv.px(18, 19, rc("stone", 1))

    # Creeping emerald moss cushions over boulder shoulders & base
    for mx, my in (
        (6, 17), (7, 17), (8, 18), (5, 25), (7, 26), (8, 26),
        (20, 26), (21, 26), (23, 25), (24, 26),
    ):
        cv.px(mx, my, rc("moss", 3 if mx < 16 else 2))
    for mx, my in ((7, 16), (8, 17), (6, 24), (7, 25), (22, 25)):
        cv.px(mx, my, rc("moss", 4))

    for fx, fy, fv in ((5, 27, 0), (9, 28, 1), (22, 28, 2), (26, 27, 0)):
        draw_blue_moonflower(cv, fx, fy, fv)
    cv.px(12, 28, rc("white", 6))
    cv.px(13, 28, rc("yellow", 5))
    cv.px(19, 28, rc("white", 6))

    # --- Ornate Hero's Sword Piercing the Shrine Boulder (y=1..18) ---
    for y in range(9, 19):
        cv.px(13, y, rc("steel", 0) if y < 17 else rc("stone", 0))
        cv.px(14, y, rc("white", 6) if y < 14 else rc("coolwhite", 5))
        cv.px(15, y, rc("glass", 4) if y % 2 == 0 else rc("steel", 3))
        cv.px(16, y, rc("steel", 5) if y < 15 else rc("steel", 4))
        cv.px(17, y, rc("steel", 1) if y < 17 else rc("stone", 0))

    # Winged Golden Crossguard (`yellow[1..5]` + central azure sapphire)
    cv.px(9, 6, rc("yellow", 5))
    cv.px(8, 6, rc("yellow", 0))
    cv.px(9, 7, rc("yellow", 3))
    cv.px(10, 6, rc("yellow", 5))
    cv.px(10, 7, rc("yellow", 4))
    cv.px(11, 7, rc("yellow", 5))
    cv.px(11, 8, rc("yellow", 2))

    cv.px(22, 6, rc("yellow", 4))
    cv.px(23, 6, rc("yellow", 0))
    cv.px(22, 7, rc("yellow", 2))
    cv.px(21, 6, rc("yellow", 4))
    cv.px(21, 7, rc("yellow", 3))
    cv.px(20, 7, rc("yellow", 4))
    cv.px(20, 8, rc("yellow", 1))

    cv.hline(12, 19, 7, rc("yellow", 5))
    cv.px(18, 7, rc("yellow", 4))
    cv.px(19, 7, rc("yellow", 3))
    cv.hline(12, 19, 8, rc("yellow", 3))
    cv.hline(14, 17, 9, rc("yellow", 2))
    cv.px(15, 7, rc("glass", 6))
    cv.px(16, 7, rc("blue", 4))
    cv.px(15, 8, rc("blue", 4))
    cv.px(16, 8, rc("blue", 2))
    cv.hline(10, 12, 8, rc("yellow", 0))
    cv.hline(19, 21, 8, rc("yellow", 0))

    # Royal-Blue Wrapped Grip (`blue[2..5]`, y=4..6)
    for y in range(4, 7):
        cv.px(14, y, rc("navy", 0))
        cv.px(15, y, rc("blue", 5) if y != 5 else rc("yellow", 4))
        cv.px(16, y, rc("blue", 3) if y != 5 else rc("yellow", 3))
        cv.px(17, y, rc("navy", 0))

    # Golden-Rimmed Sapphire Pommel (`y=1..3`)
    cv.hline(15, 16, 1, rc("yellow", 5))
    cv.px(14, 1, rc("yellow", 0))
    cv.px(17, 1, rc("yellow", 0))
    cv.px(13, 2, rc("yellow", 0))
    cv.px(14, 2, rc("yellow", 5))
    cv.px(15, 2, rc("glass", 6))
    cv.px(16, 2, rc("blue", 4))
    cv.px(17, 2, rc("yellow", 3))
    cv.px(18, 2, rc("yellow", 0))
    cv.hline(14, 17, 3, rc("yellow", 2))

    return cv


def build_sword_in_stone() -> None:
    base = _build_sword_in_stone_base()
    frames: list[Canvas] = []
    n_frames = 12

    sheen_ys: list[int | None] = [10, 11, 12, 14, 15, 16, 17, None, 7, None, 2, None]

    for f in range(n_frames):
        cv = base.clone()
        sy = sheen_ys[f]
        if sy is not None:
            if sy >= 10:
                cv.px(14, sy, rc("white", 6))
                cv.px(15, sy, rc("glass", 6))
                cv.px(16, sy, rc("white", 6))
                if f == 2:
                    draw_sparkle(cv, 14, 12, 2, core=rc("white", 6), arm=rc("yellow", 5))
                    cv.px(15, 17, rc("glass", 6))
            elif sy == 7:
                draw_sparkle(cv, 15, 7, 2, core=rc("white", 6), arm=rc("glass", 6))
            elif sy == 2:
                draw_sparkle(cv, 15, 2, 1, core=rc("white", 6), arm=rc("yellow", 5))

        mote_specs = ((9, 22, 0.0), (22, 21, 0.35), (11, 14, 0.68))
        for m_i, (bx, by, off) in enumerate(mote_specs):
            prog = ((f / n_frames) + off) % 1.0
            mx = bx + int(round(math.sin(prog * math.tau + m_i * 1.7) * 1.8))
            my = by - int(round(prog * 11))
            if 3 <= mx <= 28 and 2 <= my <= 26:
                if (f + m_i) % 4 == 0:
                    draw_sparkle(cv, mx, my, 1, core=rc("white", 6), arm=rc("yellow", 5))
                else:
                    cv.px(mx, my, rc("yellow", 5) if m_i != 1 else rc("glass", 6))

        frames.append(cv)

    save_png_kit("bd-v4-sword-in-stone", frames, rep_frame=2)


# ==============================================================================
# 4. `bd-v4-sanctuary-arch` (64x64px, 12 frames, rep_frame=2)
#    CRITICAL: Walk-through center aisle `(1,2),(2,2),(1,3),(2,3)` = `x=16..47, y=32..63`!
# ==============================================================================


def _draw_corinthian_column(cv: Canvas, x0: int, x1: int) -> None:
    """Sculpt a monumental white-marble column (`y=18..61`) strictly within `[x0..x1]`."""
    draw_ground_shadow(cv, (x0 + x1) * 0.5, 60.2, 7.6, 2.5)

    # 1) Stepped Attic Marble Plinth (y=55..61) + Gold Base Moldings (y=52..54)
    fill_stone_top(cv, x0, 55, x1, 57, ramp="white", base=5, slab_w=5, slab_h=2, seed=401)
    fill_ashlar(cv, x0, 57, x1, 61, ramp="coolwhite", base=3, course_h=3, block_w=6, seed=403, contour=False)
    cv.frame(x0, 56, x1, 61, rc("coolwhite", 0))
    cv.hline(x0 + 1, x1 - 2, 55, rc("white", 6))
    cv.hline(x0 + 1, x1 - 2, 57, rc("white", 5))

    cv.hline(x0 + 1, x1 - 1, 54, rc("yellow", 3))
    cv.hline(x0 + 2, x1 - 3, 54, rc("yellow", 5))
    cv.px(x0, 54, rc("coolwhite", 0))
    cv.px(x1, 54, rc("coolwhite", 0))
    cv.hline(x0 + 1, x1 - 1, 53, rc("white", 5))
    cv.px(x1 - 1, 53, rc("coolwhite", 2))
    cv.hline(x0 + 2, x1 - 2, 52, rc("yellow", 4))
    cv.px(x0 + 1, 52, rc("yellow", 1))
    cv.px(x1 - 1, 52, rc("yellow", 1))

    # 2) Fluted White-Marble Cylindrical Shaft (x0+2 .. x1-2, y=24..51)
    draw_fluted_marble_shaft(cv, x0 + 2, x1 - 2, 24, 51, drum_step=9, seed=409 + x0)

    # 3) Golden Corinthian Capital (y=18..23)
    cv.hline(x0, x1, 18, rc("coolwhite", 0))
    cv.hline(x0 + 1, x1 - 1, 18, rc("white", 6))
    cv.hline(x0, x1, 19, rc("coolwhite", 3))
    cv.hline(x0 + 1, x1 - 3, 19, rc("white", 5))
    cv.px(x0, 19, rc("coolwhite", 0))
    cv.px(x1, 19, rc("coolwhite", 0))

    cv.hline(x0 + 1, x1 - 1, 20, rc("yellow", 4))
    cv.px(x0 + 1, 20, rc("yellow", 5))
    cv.px(x1 - 1, 20, rc("yellow", 2))
    cv.px(x0, 20, rc("yellow", 0))
    cv.px(x1, 20, rc("yellow", 0))

    cv.hline(x0 + 1, x1 - 1, 21, rc("yellow", 3))
    for vx in (x0 + 2, x0 + 5, x0 + 8):
        if vx <= x1 - 2:
            cv.px(vx, 21, rc("yellow", 5))
    cv.px(x0 + 1, 21, rc("yellow", 0))
    cv.px(x1 - 1, 21, rc("yellow", 0))

    cv.hline(x0 + 2, x1 - 2, 22, rc("yellow", 4))
    cv.px(x0 + 3, 22, rc("yellow", 5))
    cv.px(x1 - 3, 22, rc("yellow", 2))
    cv.px(x0 + 1, 22, rc("yellow", 0))
    cv.px(x1 - 1, 22, rc("yellow", 0))

    cv.hline(x0 + 2, x1 - 2, 23, rc("yellow", 3))
    cv.hline(x0 + 3, x1 - 4, 23, rc("yellow", 5))
    cv.px(x0 + 2, 23, rc("yellow", 0))
    cv.px(x1 - 2, 23, rc("yellow", 0))


def _build_aureole_arch_base() -> Canvas:
    cv = Canvas(64, 64)

    # --- 1) Flat Walkable Threshold Stones (`x=15..48, y=54..61` in bottom non-star cells `(1,3),(2,3)`) ---
    fill_stone_top(cv, 15, 54, 48, 60, ramp="coolwhite", base=4, slab_w=8, slab_h=3, seed=419)
    cv.hline(16, 47, 54, rc("white", 5))
    cv.hline(16, 47, 60, rc("coolwhite", 2))
    cv.hline(16, 47, 61, rc("coolwhite", 1))
    cv.hline(18, 45, 57, rc("yellow", 3))
    cv.hline(29, 34, 57, rc("yellow", 4))
    cv.px(31, 56, rc("yellow", 4))
    cv.px(32, 56, rc("yellow", 4))
    cv.px(31, 58, rc("yellow", 3))
    cv.px(32, 58, rc("yellow", 3))

    # --- 2) Twin Fluted White-Marble Columns (`x=2..15` and `x=48..61` -> ZERO column wall in `x=16..47`!) ---
    _draw_corinthian_column(cv, 2, 15)
    _draw_corinthian_column(cv, 48, 61)

    # --- 3) Grand Classical Carved Arch & 3/4 Pediment Entablature (`x=2..61, y=2..30`) ---
    for y in range(2, 13):
        half_span = min(29, 4 + (y - 2) * 3)
        xa, xb = 32 - half_span, 31 + half_span
        for x in range(xa, xb + 1):
            if x == xa or x == xb:
                cv.px(x, y, rc("coolwhite", 0))
            else:
                slab_seam = ((x + (y // 2) * 4) % 8 == 0) or (y % 3 == 0 and (x + y) % 5 == 0)
                if x < 32:
                    cv.px(x, y, rc("coolwhite", 3) if slab_seam else rc("white", 6 if y < 8 else 5))
                else:
                    cv.px(x, y, rc("coolwhite", 2) if slab_seam else rc("white", 5 if x < 44 else 4))

    # Golden finial acroterion at pediment apex (x=30..33, y=1..4)
    cv.hline(31, 32, 1, rc("yellow", 5))
    cv.hline(30, 33, 2, rc("yellow", 4))
    cv.px(31, 2, rc("white", 6))

    # Pediment Raking Cornice & Recessed Azure-Slate Tympanum (`x=6..57, y=5..15`)
    for y in range(5, 16):
        half_t = min(25, (y - 4) * 2 + 2)
        xa, xb = 32 - half_t, 31 + half_t
        cv.px(xa - 1, y, rc("white", 6))
        cv.px(xa, y, rc("white", 5))
        cv.px(xb, y, rc("white", 4))
        cv.px(xb + 1, y, rc("coolwhite", 2))
        if y >= 7 and xb - xa >= 4:
            for x in range(xa + 1, xb):
                cv.px(x, y, rc("glass", 2) if (x + y) % 5 != 0 else rc("coolwhite", 1))

    # Golden Celestial Sunburst / 8-Point Star Relief in Tympanum (`cx=31..32, cy=11` — ZERO text!)
    cv.rect(30, 10, 33, 12, rc("yellow", 4))
    cv.rect(31, 10, 32, 12, rc("yellow", 5))
    cv.px(31, 11, rc("white", 6))
    cv.hline(25, 29, 11, rc("yellow", 4))
    cv.hline(34, 38, 11, rc("yellow", 4))
    cv.px(23, 11, rc("yellow", 3))
    cv.px(40, 11, rc("yellow", 3))
    cv.vline(31, 7, 9, rc("yellow", 5))
    cv.vline(32, 13, 14, rc("yellow", 3))
    for dx, dy in ((-3, -2), (4, -2), (-3, 2), (4, 2)):
        cv.px(31 + dx, 11 + dy, rc("yellow", 4))
    for sx, sy in ((20, 13), (43, 13)):
        cv.px(sx, sy, rc("yellow", 5))
        cv.px(sx - 1, sy, rc("yellow", 3))
        cv.px(sx + 1, sy, rc("yellow", 3))

    # Classical Entablature Frieze & Cornice (`x=2..61, y=15..18`)
    cv.hline(2, 61, 14, rc("coolwhite", 0))
    cv.hline(3, 58, 15, rc("white", 6))
    cv.hline(59, 60, 15, rc("white", 4))
    cv.px(2, 15, rc("coolwhite", 0))
    cv.px(61, 15, rc("coolwhite", 0))
    for x in range(3, 61):
        if (x - 3) % 6 in (0, 1):
            cv.px(x, 16, rc("white", 5))
            cv.px(x, 17, rc("coolwhite", 3))
        elif (x - 3) % 6 == 3:
            cv.px(x, 16, rc("yellow", 4))
            cv.px(x, 17, rc("yellow", 3))
        else:
            cv.px(x, 16, rc("coolwhite", 2))
            cv.px(x, 17, rc("coolwhite", 1))
    cv.px(2, 16, rc("coolwhite", 0))
    cv.px(61, 16, rc("coolwhite", 0))
    cv.px(2, 17, rc("coolwhite", 0))
    cv.px(61, 17, rc("coolwhite", 0))
    cv.hline(3, 60, 18, rc("coolwhite", 1))

    # Semicircular Carved Marble Portal Arch (`x=15..48, y=18..30` — strictly ABOVE `y=32`!)
    arch_cx = 31.5
    arch_cy = 30.5
    rx_in, ry_in = 15.6, 9.2
    rx_out, ry_out = 19.0, 12.2
    for y in range(18, 31):
        for x in range(14, 50):
            d_in = ((x - arch_cx) / rx_in) ** 2 + ((y - arch_cy) / ry_in) ** 2
            d_out = ((x - arch_cx) / rx_out) ** 2 + ((y - arch_cy) / ry_out) ** 2
            if d_in < 1.0:
                d_soffit = ((x - (arch_cx + 1.4)) / rx_in) ** 2 + ((y - (arch_cy + 1.2)) / ry_in) ** 2
                if d_soffit >= 1.0 and y <= 29:
                    cv.px(x, y, rc("coolwhite", 1))
                continue
            if d_out <= 1.0:
                ang = math.atan2(arch_cy - y, x - arch_cx)
                sector = int(ang / (math.pi / 9.0))
                if 30 <= x <= 33 and y <= 22:
                    cv.px(x, y, rc("yellow", 5 if x <= 31 else 3))
                elif abs(ang - sector * (math.pi / 9.0)) < 0.045:
                    cv.px(x, y, rc("coolwhite", 2))
                else:
                    cv.px(x, y, rc("white", 5 if x < 32 else 4))
            elif y <= 25 and 15 <= x <= 48:
                cv.px(x, y, rc("coolwhite", 3 if (x + y) % 4 else 2))
    for y in range(20, 31):
        for x in range(15, 49):
            if cv.get(x, y)[3] != 0:
                for dx, dy in ((0, 1), (-1, 0), (1, 0)):
                    if y + dy <= 31 and 16 <= x + dx <= 47 and cv.get(x + dx, y + dy)[3] == 0:
                        cv.px(x, y, rc("coolwhite", 0))
                        break

    # --- 4) Lush Creeping Sanctuary Ivy & Blue Moonflowers ---
    draw_foliage_cluster(cv, 10, 11, 5, ramp="foliage", seed=431)
    draw_foliage_cluster(cv, 16, 15, 4, ramp="foliage", seed=433)
    draw_foliage_cluster(cv, 49, 14, 4, ramp="foliage", seed=437)
    draw_foliage_cluster(cv, 54, 12, 4, ramp="foliage", seed=439)
    for vy in range(16, 35):
        vx = 6 + int(round(math.sin(vy * 0.45) * 1.3))
        cv.px(vx, vy, rc("foliage", 2 if vy % 2 else 4))
        if vy % 4 == 0:
            cv.px(vx + 1, vy, rc("foliage", 3))
    for vy in range(17, 32):
        vx = 56 + int(round(math.cos(vy * 0.5) * 1.2))
        cv.px(vx, vy, rc("foliage", 2 if vy % 2 else 3))

    draw_leafy_turf_cushion(cv, 8, 59, 6, 2, seed=443)
    draw_leafy_turf_cushion(cv, 55, 59, 6, 2, seed=449)
    for fx, fy, fv in (
        (4, 59, 0),
        (7, 58, 1),
        (11, 60, 2),
        (14, 59, 0),
        (49, 59, 1),
        (53, 60, 2),
        (57, 58, 0),
        (60, 59, 1),
        (12, 13, 0),
        (51, 14, 2),
    ):
        draw_blue_moonflower(cv, fx, fy, fv)

    return cv


def build_aureole_arch() -> None:
    base = _build_aureole_arch_base()
    frames: list[Canvas] = []
    n_frames = 12

    soul_tracks = (
        (22, 52, 20, "teal", 0.00),
        (27, 50, 22, "gold", 0.17),
        (32, 53, 24, "teal", 0.34),
        (36, 49, 21, "gold", 0.51),
        (41, 52, 22, "teal", 0.68),
        (29, 45, 18, "gold", 0.85),
    )

    for f in range(n_frames):
        cv = base.clone()

        if f in (1, 2, 3, 7, 8, 9):
            cv.px(31, 11, rc("white", 6))
            cv.px(32, 11, rc("yellow", 5))
            if f in (2, 8):
                draw_sparkle(cv, 31, 20, 1, core=rc("white", 6), arm=rc("yellow", 5))

        for s_i, (sx0, sy0, rise, kind, offset) in enumerate(soul_tracks):
            prog = ((f / n_frames) + offset) % 1.0
            sx = sx0 + int(round(math.sin(prog * math.tau + s_i * 1.3) * 2.0))
            sy = sy0 - int(round(prog * rise))
            if not (19 <= sx <= 44 and 23 <= sy <= 53):
                continue
            twinkle = (f + s_i * 2) % 6
            if kind == "teal":
                arm_c = rc("teal", 5 if prog < 0.65 else 4)
                tail_c = rc("teal", 3)
            else:
                arm_c = rc("yellow", 5 if prog < 0.65 else 4)
                tail_c = rc("teal", 4)

            if twinkle == 0:
                draw_sparkle(cv, sx, sy, 2, core=rc("white", 6), arm=arm_c)
            elif twinkle in (1, 3):
                draw_sparkle(cv, sx, sy, 1, core=rc("white", 6), arm=arm_c)
            else:
                cv.px(sx, sy, arm_c)
                if sy + 1 <= 53:
                    cv.px(sx, sy + 1, tail_c)

        frames.append(cv)

    save_png_kit("bd-v4-sanctuary-arch", frames, rep_frame=2)


# ==============================================================================
# 5. `bd-v4-elven-pillar-pair` (32x48px, 1 static frame, rep_frame=0)
# ==============================================================================


def build_elven_pillar_pair() -> None:
    cv = Canvas(32, 48)

    draw_ground_shadow(cv, 8.5, 44.2, 6.8, 2.4)
    draw_ground_shadow(cv, 23.2, 43.8, 8.2, 3.0)

    # --- LEFT (`x=2..14, y=4..45`): Intact Tall Fluted Elven Sanctuary Column ---
    fill_stone_top(cv, 3, 39, 14, 41, ramp="white", base=5, slab_w=4, slab_h=2, seed=501)
    fill_ashlar(cv, 3, 41, 14, 45, ramp="coolwhite", base=3, course_h=3, block_w=5, seed=503, contour=False)
    cv.frame(3, 40, 14, 45, rc("coolwhite", 0))
    cv.hline(4, 12, 39, rc("white", 6))
    cv.hline(4, 13, 38, rc("yellow", 4))
    cv.px(5, 38, rc("yellow", 5))
    cv.px(13, 38, rc("yellow", 2))

    # Tall Fluted White-Marble Shaft (`x=4..13, y=12..37`)
    draw_fluted_marble_shaft(cv, 4, 13, 12, 37, drum_step=9, seed=509)
    cv.hline(5, 12, 12, rc("yellow", 4))
    cv.px(6, 12, rc("yellow", 5))
    cv.px(11, 12, rc("yellow", 2))

    # Carved Elven Lotus Capital + Crisp 3/4 Square Abacus Top (`x=2..15, y=4..11`)
    fill_stone_top(cv, 2, 4, 15, 7, ramp="coolwhite", base=4, slab_w=5, slab_h=3, seed=511)
    cv.frame(2, 4, 15, 7, rc("coolwhite", 0))
    cv.hline(3, 12, 5, rc("white", 6))
    cv.hline(3, 11, 6, rc("white", 5))
    cv.hline(3, 12, 7, rc("white", 6))
    cv.hline(13, 14, 7, rc("coolwhite", 3))
    # Layered lotus-petal bell (y=8..11)
    for y, xa, xb in ((8, 3, 14), (9, 3, 14), (10, 4, 13), (11, 4, 13)):
        cv.px(xa, y, rc("coolwhite", 0))
        cv.px(xb, y, rc("coolwhite", 0))
        for x in range(xa + 1, xb):
            is_petal_tip = (y == 8) and (x in (5, 8, 11))
            if is_petal_tip:
                cv.px(x, y, rc("yellow", 5 if x < 10 else 3))
            elif x <= 8:
                cv.px(x, y, rc("white", 6 if (x + y) % 2 == 0 else 5))
            else:
                cv.px(x, y, rc("coolwhite", 3 if x <= 11 else 2))

    # Diagonal Creeping Forest Vine & Blue Moonflowers Wrapping Left Column
    vine_pts = [
        (5, 37), (6, 36), (7, 35), (8, 34), (9, 33), (10, 31), (11, 29),
        (11, 27), (10, 25), (8, 24), (7, 22), (6, 20), (5, 18), (6, 16), (8, 15),
    ]
    for vx, vy in vine_pts:
        cv.px(vx, vy, rc("foliage", 2))
        cv.px(vx - 1, vy, rc("foliage", 4 if vx <= 9 else 3))
        if vy % 3 == 0:
            cv.px(vx + 1, vy + 1, rc("foliage", 1))
    draw_blue_moonflower(cv, 8, 33, 0)
    draw_blue_moonflower(cv, 7, 21, 1)
    draw_blue_moonflower(cv, 6, 16, 2)

    # --- RIGHT (`x=16..30, y=22..46`): Fractured Column Stump + Fallen Drum ---
    fill_stone_top(cv, 16, 38, 27, 40, ramp="white", base=4, slab_w=4, slab_h=2, seed=521)
    fill_ashlar(cv, 16, 40, 27, 43, ramp="coolwhite", base=3, course_h=3, block_w=5, seed=523, contour=False)
    cv.frame(16, 39, 27, 43, rc("coolwhite", 0))
    cv.hline(17, 26, 37, rc("yellow", 3))
    draw_fluted_marble_shaft(cv, 17, 26, 25, 36, drum_step=0, seed=527)

    # Dramatic Diagonal Jagged Broken Marble Cross-Section (`x=17..26, y=23..28`)
    jagged_top = {17: 24, 18: 23, 19: 23, 20: 24, 21: 23, 22: 25, 23: 25, 24: 24, 25: 26, 26: 27}
    for x, top_y in jagged_top.items():
        for cy in range(22, top_y):
            cv.px(x, cy, (0, 0, 0, 0))
        cv.px(x, top_y, rc("coolwhite", 0))
        cv.px(x, top_y + 1, rc("white", 6 if x <= 21 else 5))
        cv.px(x, top_y + 2, rc("cream", 5) if x in (20, 21) else rc("coolwhite", 3 if x > 22 else 4))
        cv.px(x, top_y + 3, rc("white", 5 if x <= 21 else 3))
    cv.px(17, 25, rc("coolwhite", 0))
    cv.px(26, 28, rc("coolwhite", 0))
    # Trailing moss & ivy tendril down fractured stump left side
    for mx, my in ((18, 28), (19, 30), (19, 32), (18, 34), (22, 24), (23, 25)):
        cv.px(mx, my, rc("moss", 4 if mx <= 20 else 3))

    # Fallen Cylindrical Column Drum Lying Angled on Mossy Grass (`x=19..30, y=36..45`)
    draw_leafy_turf_cushion(cv, 24, 44, 6, 2, seed=541)
    drum_poly = [(21, 36), (29, 37), (30, 40), (29, 43), (21, 44), (19, 41)]
    cv.poly(drum_poly, rc("coolwhite", 0))
    for y in range(37, 43):
        for x in range(22, 30):
            if cv.get(x, y)[3] == 0:
                continue
            dy = y - 37
            if dy == 0:
                cv.px(x, y, rc("white", 6 if x < 27 else 5))
            elif dy == 1:
                cv.px(x, y, rc("coolwhite", 3) if x % 2 == 0 else rc("white", 5))
            elif dy == 2:
                cv.px(x, y, rc("white", 4))
            elif dy == 3:
                cv.px(x, y, rc("coolwhite", 2))
            else:
                cv.px(x, y, rc("coolwhite", 1))
    cv.vline(30, 38, 42, rc("coolwhite", 0))

    # Front-left exposed circular marble drum cross-section + dowel socket
    cv.ellipse(21.0, 40.2, 2.3, 3.0, rc("coolwhite", 0))
    cv.ellipse(21.0, 40.2, 1.7, 2.3, rc("white", 5))
    cv.px(20, 39, rc("white", 6))
    cv.px(21, 39, rc("white", 6))
    cv.px(21, 40, rc("coolwhite", 1))
    cv.px(21, 41, rc("coolwhite", 2))

    # Moss & Blue Moonflowers around both bases
    draw_leafy_turf_cushion(cv, 7, 45, 5, 1, seed=547)
    scatter_moss(cv, 4, 41, 13, 45, density=4, seed=551)
    scatter_moss(cv, 17, 39, 29, 45, density=4, seed=557)
    for fx, fy, fv in ((4, 44, 0), (12, 45, 1), (18, 44, 2), (28, 44, 0)):
        draw_blue_moonflower(cv, fx, fy, fv)

    save_png_kit("bd-v4-elven-pillar-pair", [cv], rep_frame=0)


# ==============================================================================
# Entrypoint
# ==============================================================================


def build_all() -> None:
    build_statue_hero_sword()
    build_statue_party_trio()
    build_sword_in_stone()
    build_aureole_arch()
    build_elven_pillar_pair()


if __name__ == "__main__":
    build_all()
