#!/usr/bin/env python3
"""Worker W03 — 32 Modular Building Facade Stamps & 24 Fantasy Indoor Props (`beodeul-ogv2-v7`).

Authoring contract:
1. Part 1 (`bucket="modular"`): All 32 stamps in `scripts/content/ogv2-beodeul-v7/modular_contract.json`
   saved as `bd-v7-stamp-<id>` with transparent outer regions (`alpha=0`) so they stamp cleanly onto
   any of the 10 modular walls/roofs in `upperTiles`, and `base.clone()` across animated frames.
2. Part 2 (`bucket="interiors"`): All 24 high-density 3/4 fantasy indoor props (`bd-v7-in-<id>`)
   plus `tiledata/beodeul-ogv2-v7/interiors/w03_interiors_manifest.json`.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from ogv2_craft_v7 import (
    BATCH_DIR,
    ROOT,
    TRANSPARENT,
    Canvas,
    Color,
    contour_opaque,
    draw_flame,
    draw_foliage_cluster,
    draw_ground_shadow,
    draw_sparkle,
    fill_ashlar,
    fill_stone_top,
    fill_wood_planks,
    hash2d,
    rc,
    save_v7_piece,
)

CONTRACT_PATH = ROOT / "scripts" / "content" / "ogv2-beodeul-v7" / "modular_contract.json"
MANIFEST_OUT = BATCH_DIR / "interiors" / "w03_interiors_manifest.json"


# ==============================================================================
# Shared Architectural & Furniture Pixel-Sculpting Helpers
# ==============================================================================


def draw_threshold_step(
    cv: Canvas,
    x0: int,
    x1: int,
    y0: int = 29,
    *,
    ramp: str = "stone",
    trim_ramp: str | None = None,
) -> None:
    """Grounded 3/4 stone/marble threshold step spanning `[x0..x1]` across `y0..y0+2`."""
    w = max(1, x1 - x0)
    tr = trim_ramp or ramp
    cv.px(x0, y0, rc(ramp, 1))
    cv.px(x1, y0, rc(ramp, 0))
    for x in range(x0 + 1, x1):
        u = (x - x0) / w
        idx = 6 if u < 0.42 else (5 if u < 0.80 else 4)
        cv.px(x, y0, rc(tr if (x % 5 == 0 and trim_ramp) else ramp, idx))
    cv.px(x0, y0 + 1, rc(ramp, 0))
    cv.px(x1, y0 + 1, rc(ramp, 0))
    for x in range(x0 + 1, x1):
        u = (x - x0) / w
        idx = 4 if u < 0.50 else (3 if u < 0.82 else 2)
        if (x - x0) in (max(2, w // 3), max(4, (2 * w) // 3)):
            idx = max(1, idx - 2)
        cv.px(x, y0 + 1, rc(ramp, idx))
    for x in range(x0, x1 + 1):
        cv.px(x, y0 + 2, rc("ink", 0) if x in (x0, x1) else rc(ramp, 0))


def draw_sill(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    *,
    ramp: str = "stone",
    shadow: bool = True,
) -> None:
    """Projecting 2px 3/4 window sill with top catchlight and 1px wall drop shadow below."""
    w = max(1, x1 - x0)
    cv.px(x0, y_top, rc(ramp, 1))
    cv.px(x1, y_top, rc(ramp, 0))
    for x in range(x0 + 1, x1):
        idx = 6 if (x - x0) < w * 0.55 else 5
        cv.px(x, y_top, rc(ramp, idx))
    cv.px(x0, y_top + 1, rc(ramp, 0))
    cv.px(x1, y_top + 1, rc(ramp, 0))
    for x in range(x0 + 1, x1):
        idx = 3 if (x - x0) < w * 0.6 else 2
        cv.px(x, y_top + 1, rc(ramp, idx))
    if shadow and y_top + 2 < cv.h:
        for x in range(x0 + 1, min(cv.w, x1 + 2)):
            cv.px_if_empty(x, y_top + 2, rc("ink", 0))


def fill_glass_pane(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    ramp: str = "glass",
    seed: int = 11,
) -> None:
    """Shaded glass window pane with deep top-under-lintel shadow & diagonal specular streak."""
    xa, xb = min(x0, x1), max(x0, x1)
    ya, yb = min(y0, y1), max(y0, y1)
    for y in range(ya, yb + 1):
        for x in range(xa, xb + 1):
            d_diag = (x - xa) + (y - ya)
            if y == ya:
                idx = 1
            elif d_diag in (2, 3):
                idx = 6
            elif d_diag in (4, 7, 8):
                idx = 5
            elif x > (xa + xb) // 2 and y > (ya + yb) // 2:
                idx = 2
            else:
                idx = 3 + (hash2d(x, y, seed) % 2)
            cv.px(x, y, rc(ramp, idx))


def draw_book_row(
    cv: Canvas,
    x0: int,
    x1: int,
    y_shelf: int,
    max_h: int,
    *,
    seed: int = 1,
) -> None:
    """Pack upright colorful leather-bound tomes with gold spine bands onto `[x0..x1]` above `y_shelf`."""
    book_ramps = ("red", "navy", "green", "maple", "teal", "cha", "blue", "pink")
    x = x0
    idx_b = 0
    while x <= x1:
        h_val = hash2d(x, y_shelf, seed + idx_b)
        bw = 2 if (h_val % 3 != 0 or x + 2 > x1) else 3
        if x + bw - 1 > x1:
            bw = x1 - x + 1
        bh = max(4, max_h - (h_val % 3))
        rmp = book_ramps[(idx_b + (h_val % 5)) % len(book_ramps)]
        top_y = y_shelf - bh + 1
        for by in range(top_y, y_shelf + 1):
            for bx in range(x, x + bw):
                if by == top_y:
                    # Visible cream/gold page top edge in 3/4 view
                    cv.px(bx, by, rc("cream", 5 if bx == x else 4))
                elif by in (top_y + 2, y_shelf - 1) and bx == x:
                    cv.px(bx, by, rc("yellow", 4))
                else:
                    tone = 4 if bx == x else (2 if bx == x + bw - 1 else 3)
                    cv.px(bx, by, rc(rmp, tone))
        x += bw
        idx_b += 1


def draw_table_box_34(
    cv: Canvas,
    x0: int,
    y_top: int,
    x1: int,
    y_split: int,
    y_bot: int,
    *,
    top_ramp: str = "cedar",
    front_ramp: str = "wood",
    seed: int = 31,
) -> None:
    """Sculpt a crisp 3/4 wooden table/cabinet volume: bright top plane `[y_top..y_split]` + front/legs."""
    draw_ground_shadow(
        cv,
        (x0 + x1) * 0.5,
        y_bot,
        (x1 - x0) * 0.52,
        2.4,
    )
    fill_wood_planks(cv, x0, y_top, x1, y_split, ramp=top_ramp, base=5, plank_size=3, seed=seed)
    cv.hline(x0 + 1, x1 - 1, y_top + 1, rc(top_ramp, 6))
    cv.hline(x0 + 1, x1 - 1, y_split, rc(top_ramp, 3))
    # Front apron
    apron_b = min(y_bot - 3, y_split + 4)
    fill_wood_planks(cv, x0 + 1, y_split + 1, x1 - 1, apron_b, ramp=front_ramp, base=3, plank_size=4, seed=seed + 7)
    cv.hline(x0 + 1, x1 - 1, y_split + 1, rc(front_ramp, 1))
    # Four 3/4 legs (front left/right + slightly higher rear hints)
    for lx in (x0 + 1, x1 - 2):
        cv.rect(lx, apron_b + 1, lx + 1, y_bot, rc(front_ramp, 3))
        cv.vline(lx, apron_b + 1, y_bot, rc(front_ramp, 4))
        cv.vline(lx + 1, apron_b + 1, y_bot, rc(front_ramp, 1))
        cv.px(lx, y_bot, rc(front_ramp, 0))
        cv.px(lx + 1, y_bot, rc(front_ramp, 0))
    for rx in (x0 + 4, x1 - 5):
        if rx > x0 + 2 and rx < x1 - 3:
            cv.vline(rx, apron_b + 1, y_bot - 2, rc(front_ramp, 1))
            cv.px(rx, y_bot - 2, rc(front_ramp, 0))


# ==============================================================================
# PART 1: 32 Modular Building Facade Stamps (`bd-v7-stamp-<id>`)
# ==============================================================================


def stamp_door_cottage_oak() -> list[Canvas]:
    cv = Canvas(16, 32)
    # Timber frame & chamfered lintel (y=5..28, x=2..13), transparent y=0..4 & sides
    cv.hline(3, 12, 5, rc("wood", 0))
    cv.hline(2, 13, 6, rc("wood", 5))
    cv.hline(2, 13, 7, rc("wood", 2))
    for y in range(7, 29):
        cv.px(2, y, rc("wood", 0))
        cv.px(3, y, rc("wood", 4 if y < 22 else 3))
        cv.px(12, y, rc("wood", 2))
        cv.px(13, y, rc("wood", 0))
    # Recessed oak vertical planks (x=4..11, y=8..28)
    fill_wood_planks(cv, 4, 8, 11, 28, ramp="cedar", base=3, plank_size=2, vertical=True, seed=12, contour=False)
    cv.hline(4, 11, 8, rc("darkwood", 1))
    # Wrought-iron strap hinges
    for hy in (11, 23):
        cv.hline(4, 9, hy, rc("steel", 2))
        cv.px(4, hy, rc("steel", 4))
        cv.px(6, hy, rc("steel", 5))
        cv.px(9, hy, rc("steel", 1))
    # Small diamond peep window
    cv.px(7, 13, rc("wood", 0))
    cv.px(8, 13, rc("wood", 0))
    cv.px(7, 14, rc("orange", 4))
    cv.px(8, 14, rc("yellow", 5))
    cv.px(7, 15, rc("wood", 1))
    cv.px(8, 15, rc("wood", 1))
    # Brass ring handle on right
    cv.px(10, 18, rc("yellow", 5))
    cv.px(10, 19, rc("yellow", 3))
    cv.px(9, 19, rc("darkwood", 0))
    draw_threshold_step(cv, 1, 14, 29, ramp="stone")
    return [cv]


def stamp_door_inn_arched() -> list[Canvas]:
    cv = Canvas(16, 32)
    # Semicircular stone voussoir arch (y=4..28)
    arch_w = {4: (5, 10), 5: (4, 11), 6: (3, 12), 7: (2, 13), 8: (2, 13)}
    for y in range(9, 29):
        arch_w[y] = (2, 13)
    for y, (xa, xb) in arch_w.items():
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 4:
                cv.px(x, y, rc("stone", 0))
            elif y <= 8:
                cv.px(x, y, rc("cream", 5 if x < 8 else 3))
            else:
                cv.px(x, y, rc("stone", 5 if x == xa + 1 else (2 if x == xb - 1 else 4)))
    # Keystone
    cv.rect(7, 4, 8, 6, rc("cream", 6))
    cv.px(7, 4, rc("stone", 1))
    cv.px(8, 4, rc("stone", 1))
    # Arched warm floorwood door interior
    door_w = {7: (6, 9), 8: (5, 10), 9: (4, 11)}
    for y in range(10, 29):
        door_w[y] = (4, 11)
    for y, (xa, xb) in door_w.items():
        for x in range(xa, xb + 1):
            plank = (x - xa) % 3
            tone = 4 if plank == 1 else (2 if plank == 0 else 3)
            cv.px(x, y, rc("floorwood", tone))
    # Warm arched lantern fanlight (y=8..12, x=5..10)
    for y in range(8, 13):
        for x in range(5, 11):
            if (x in (5, 10) and y == 8):
                continue
            if y == 12 or x in (7, 8) and y == 8:
                cv.px(x, y, rc("darkwood", 1))
            elif x == 7:
                cv.px(x, y, rc("darkwood", 2))
            else:
                d = abs(x - 7.5) + abs(y - 10)
                cv.px(x, y, rc("yellow", 5 if d < 2.2 else 4) if d < 3.2 else rc("orange", 4))
    # Brass knocker & lockplate
    cv.rect(9, 18, 10, 20, rc("darkwood", 1))
    cv.px(10, 19, rc("yellow", 5))
    draw_threshold_step(cv, 1, 14, 29, ramp="stone", trim_ramp="cream")
    return [cv]


def stamp_door_shop_glazed() -> list[Canvas]:
    cv = Canvas(16, 32)
    # Molded shopfront cornice hood (y=4..6, x=1..14)
    cv.hline(2, 13, 4, rc("midori", 0))
    cv.hline(1, 14, 5, rc("midori", 6))
    cv.hline(1, 14, 6, rc("midori", 2))
    cv.px(1, 5, rc("midori", 0))
    cv.px(14, 5, rc("midori", 0))
    # Painted midori door casing (x=2..13, y=7..28)
    cv.rect(2, 7, 13, 28, rc("midori", 3))
    cv.vline(2, 7, 28, rc("midori", 0))
    cv.vline(13, 7, 28, rc("midori", 0))
    cv.vline(3, 7, 28, rc("midori", 5))
    # Inner cedar door stiles (x=4..11, y=8..28)
    cv.rect(4, 8, 11, 28, rc("cedar", 3))
    cv.frame(4, 8, 11, 28, rc("wood", 1))
    # Upper glazed glass panel (x=5..10, y=9..19)
    fill_glass_pane(cv, 5, 9, 10, 19, ramp="glass", seed=23)
    # Mullion crossbars & warm interior bottom gleam
    cv.hline(5, 10, 18, rc("orange", 4))
    cv.hline(5, 10, 19, rc("yellow", 4))
    cv.vline(7, 9, 19, rc("cedar", 2))
    cv.hline(5, 10, 14, rc("cedar", 2))
    # Lower carved wainscot panel (y=21..27)
    cv.frame(5, 21, 10, 27, rc("wood", 1))
    cv.rect(6, 22, 9, 26, rc("cedar", 4))
    cv.hline(6, 9, 22, rc("cedar", 5))
    # Brass pull bar
    cv.vline(10, 17, 20, rc("yellow", 5))
    draw_threshold_step(cv, 1, 14, 29, ramp="pavement")
    return [cv]


def stamp_door_fortress_iron() -> list[Canvas]:
    cv = Canvas(32, 32)
    # Heavy rusticated stone archway (x=2..29, y=3..28)
    for y in range(3, 29):
        inset = max(0, 7 - (y - 3)) if y < 10 else 0
        xa, xb = 2 + inset, 29 - inset
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 3:
                cv.px(x, y, rc("kuro", 0))
            else:
                bh = hash2d(x // 4, y // 4, 41)
                tone = 4 + (bh % 2) if x < 16 else 2 + (bh % 2)
                if y % 4 == 0:
                    tone = 1
                cv.px(x, y, rc("ibushi", tone))
    # Keystone
    cv.rect(14, 3, 17, 7, rc("ibushi", 6))
    cv.frame(14, 3, 17, 7, rc("kuro", 0))
    # Double iron-studded darkwood doors (x=6..25, y=8..28)
    for y in range(8, 29):
        inset = max(0, 4 - (y - 8)) if y < 12 else 0
        xa, xb = 6 + inset, 25 - inset
        for x in range(xa, xb + 1):
            if x in (15, 16):
                cv.px(x, y, rc("darkwood", 0 if x == 15 else 2))
            else:
                tone = 3 if (x % 3 != 0) else 2
                if x < 15 and x % 3 == 1:
                    tone = 4
                cv.px(x, y, rc("darkwood", tone))
    # Horizontal iron bands & steel rivets
    for by in (12, 18, 24):
        cv.hline(6, 25, by, rc("steel", 2))
        cv.hline(6, 25, by + 1, rc("steel", 1))
        for rx in (8, 12, 19, 23):
            cv.px(rx, by, rc("steel", 5))
    # Twin iron ring knockers
    for kx in (12, 19):
        cv.frame(kx - 1, 15, kx + 1, 17, rc("steel", 4))
        cv.px(kx, 15, rc("steel", 6))
    draw_threshold_step(cv, 1, 30, 29, ramp="ibushi")
    return [cv]


def stamp_door_cathedral_gothic() -> list[Canvas]:
    cv = Canvas(32, 32)
    # Pointed Gothic stone portal with finial (y=1..28, x=2..29)
    cv.vline(15, 1, 3, rc("stone", 5))
    cv.vline(16, 1, 3, rc("stone", 2))
    cv.hline(14, 17, 2, rc("stone", 6))
    for y in range(3, 29):
        if y < 15:
            half = min(14, 2 + (y - 3))
            xa, xb = 16 - half, 15 + half
        else:
            xa, xb = 2, 29
        for x in range(xa, xb + 1):
            dist_edge = min(x - xa, xb - x)
            if dist_edge == 0:
                cv.px(x, y, rc("stone", 0))
            elif dist_edge == 1:
                cv.px(x, y, rc("stone", 6 if x < 16 else 3))
            elif dist_edge == 2:
                cv.px(x, y, rc("stone", 2))
            elif dist_edge == 3:
                cv.px(x, y, rc("stone", 5 if x < 16 else 3))
            elif y < 14:
                # Stained-glass & gold trefoil tympanum
                d_c = math.hypot(x - 15.5, y - 10.5)
                if d_c < 2.3:
                    cv.px(x, y, rc("yellow", 5))
                elif d_c < 4.5:
                    cv.px(x, y, rc("blue" if (x + y) % 2 == 0 else "red", 4))
                else:
                    cv.px(x, y, rc("stone", 1))
            else:
                # Tall Gothic double doors (x=6..25, y=14..28)
                if y == 14:
                    cv.px(x, y, rc("stone", 1))
                elif x in (15, 16):
                    cv.px(x, y, rc("wood", 0 if x == 15 else 2))
                else:
                    lancet = (x - 6) % 4
                    cv.px(x, y, rc("wood", 4 if lancet in (1, 2) and x < 16 else (2 if lancet == 0 else 3)))
    # Ornate golden gothic hinge scrollwork & handles
    for hy in (17, 24):
        cv.hline(7, 13, hy, rc("yellow", 4))
        cv.hline(18, 24, hy, rc("yellow", 3))
        cv.px(13, hy - 1, rc("yellow", 5))
        cv.px(18, hy - 1, rc("yellow", 4))
    cv.px(14, 20, rc("yellow", 5))
    cv.px(17, 20, rc("yellow", 5))
    draw_threshold_step(cv, 1, 30, 29, ramp="stone", trim_ramp="cream")
    return [cv]


def stamp_door_golden_ornate() -> list[Canvas]:
    cv = Canvas(32, 32)
    # Classical white marble & solid gold pediment portal (y=2..28, x=2..29)
    for y in range(2, 8):
        half = min(14, 5 + (y - 2) * 2)
        xa, xb = 16 - half, 15 + half
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 2:
                cv.px(x, y, rc("yellow", 1))
            elif y == 7:
                cv.px(x, y, rc("yellow", 4))
            else:
                cv.px(x, y, rc("white", 6 if x < 16 else 4))
    # Pediment lapis & gold emblem
    cv.rect(14, 4, 17, 6, rc("blue", 4))
    cv.px(15, 4, rc("yellow", 5))
    cv.px(16, 5, rc("glass", 6))
    # Fluted marble pilasters (x=2..5 & x=26..29, y=8..28)
    for px0, light_bias in ((2, 1), (26, 0)):
        cv.rect(px0, 8, px0 + 3, 28, rc("white", 4 + light_bias))
        cv.vline(px0, 8, 28, rc("stone", 1))
        cv.vline(px0 + 3, 8, 28, rc("stone", 1))
        cv.vline(px0 + 1, 9, 27, rc("white", 6 if light_bias else 5))
        cv.hline(px0, px0 + 3, 8, rc("yellow", 4))
        cv.hline(px0, px0 + 3, 27, rc("yellow", 3))
    # Ornate gilded double doors (x=6..25, y=8..28)
    cv.rect(6, 8, 25, 28, rc("cream", 5))
    cv.hline(6, 25, 8, rc("yellow", 2))
    cv.vline(15, 8, 28, rc("yellow", 1))
    cv.vline(16, 8, 28, rc("yellow", 4))
    for dx0 in (7, 17):
        cv.frame(dx0, 10, dx0 + 6, 17, rc("yellow", 3))
        cv.rect(dx0 + 1, 11, dx0 + 5, 16, rc("yellow", 5 if dx0 == 7 else 4))
        cv.rect(dx0 + 2, 12, dx0 + 4, 15, rc("blue", 4))
        cv.px(dx0 + 2, 12, rc("glass", 6))
        cv.frame(dx0, 19, dx0 + 6, 26, rc("yellow", 3))
        cv.rect(dx0 + 1, 20, dx0 + 5, 25, rc("cream", 6 if dx0 == 7 else 4))
        cv.frame(dx0 + 2, 21, dx0 + 4, 24, rc("yellow", 4))
    draw_threshold_step(cv, 1, 30, 29, ramp="white", trim_ramp="yellow")
    return [cv]


def stamp_door_arcane_seal() -> list[Canvas]:
    base = Canvas(32, 32)
    # Ancient violet-slate archway (x=2..29, y=2..28)
    for y in range(2, 29):
        inset = max(0, 8 - (y - 2)) if y < 10 else 0
        xa, xb = 2 + inset, 29 - inset
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 2:
                base.px(x, y, rc("kuro", 0))
            elif x in (xa + 1, xb - 1):
                base.px(x, y, rc("kawara", 6 if x < 16 else 3))
            else:
                bh = hash2d(x // 3, y // 4, 88)
                base.px(x, y, rc("kawara", 4 - (0 if x < 16 else 1) + (bh % 2)))
    # Carved obsidian double doors (x=6..25, y=8..28)
    for y in range(8, 29):
        inset = max(0, 4 - (y - 8)) if y < 12 else 0
        xa, xb = 6 + inset, 25 - inset
        for x in range(xa, xb + 1):
            if x == 15:
                base.px(x, y, rc("kuro", 0))
            elif x == 16:
                base.px(x, y, rc("kuro", 2))
            else:
                base.px(x, y, rc("kuro", 2 if (x + y) % 5 == 0 else 1))
    # Recessed ward ring groove
    base.ring_ellipse(15.5, 18.5, 7.5, 7.5, 1.3, rc("navy", 2))
    draw_threshold_step(base, 1, 30, 29, ramp="kawara")

    frames: list[Canvas] = []
    for f in range(8):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / 8.0)
        pulse = 0.5 + 0.5 * math.sin(phase)
        c_ring = rc("glass", 6 if pulse > 0.65 else 5)
        c_sub = rc("teal", 4 if pulse > 0.4 else 3)
        c_gold = rc("yellow", 5 if pulse > 0.5 else 4)
        # Glowing ward circle on doors
        cv.ring_ellipse(15.5, 18.5, 7.2, 7.2, 1.1, c_sub)
        # 4 rotating cyan/gold ward nodes around the seal
        for k in range(4):
            ang = phase + k * (math.pi * 0.5)
            nx = int(round(15.5 + math.cos(ang) * 7.0))
            ny = int(round(18.5 + math.sin(ang) * 7.0))
            cv.px(nx, ny, rc("white", 6) if k % 2 == 0 else c_gold)
            # Inner geometric diamond chords
            ix = int(round(15.5 + math.cos(ang + 0.4) * 3.6))
            iy = int(round(18.5 + math.sin(ang + 0.4) * 3.6))
            cv.px(ix, iy, c_ring)
        # Central seal eye & arch keystone rune
        cv.disc(15.5, 18.5, 1.6, c_gold if f % 2 == 0 else c_ring)
        cv.px(15, 18, rc("white", 6))
        cv.rect(15, 4, 16, 6, c_ring if pulse > 0.5 else rc("glass", 4))
        frames.append(cv)
    return frames


def stamp_door_portcullis_gate() -> list[Canvas]:
    cv = Canvas(32, 32)
    # Wide fortified gateway arch (x=1..30, y=2..28)
    for y in range(2, 29):
        inset = max(0, 7 - (y - 2)) if y < 9 else 0
        xa, xb = 1 + inset, 30 - inset
        for x in range(xa, xb + 1):
            dist = min(x - xa, xb - x)
            if dist == 0 or y == 2:
                cv.px(x, y, rc("stone", 0))
            elif dist <= 3 or y <= 6:
                tone = 5 if (x < 16 and y % 4 != 0) else (2 if y % 4 == 0 else 3)
                cv.px(x, y, rc("stone", tone))
            else:
                # Deep recessed passage shadow
                cv.px(x, y, rc("ink", 0 if y < 18 else 1))
    # Raised iron portcullis grille hanging in upper half (y=6..18, x=5..26)
    for x in (7, 11, 15, 16, 20, 24):
        cv.vline(x, 6, 17, rc("steel", 4 if x <= 15 else 3))
        cv.px(x, 18, rc("steel", 6))  # Bright iron spike tip
    for y in (9, 13, 16):
        cv.hline(5, 26, y, rc("steel", 2))
        for x in (7, 11, 15, 20, 24):
            cv.px(x, y, rc("steel", 5))
    # Wheel-rutted passage stone threshold
    draw_threshold_step(cv, 1, 30, 29, ramp="pavement")
    return [cv]


def stamp_win_wood_shutter() -> list[Canvas]:
    cv = Canvas(16, 16)
    # Timber lintel (y=2, x=3..12)
    cv.hline(3, 12, 2, rc("wood", 5))
    cv.px(3, 2, rc("wood", 0))
    cv.px(12, 2, rc("wood", 0))
    # Center casement frame & glass (x=5..10, y=3..11)
    cv.frame(4, 3, 11, 11, rc("wood", 1))
    fill_glass_pane(cv, 5, 4, 10, 10, ramp="glass", seed=5)
    cv.vline(7, 4, 10, rc("wood", 2))
    cv.hline(5, 10, 7, rc("wood", 2))
    # Left & right open louvered wooden shutters (x=1..3 & x=12..14, y=3..11)
    for sx0, bright in ((1, True), (12, False)):
        cv.frame(sx0, 3, sx0 + 2, 11, rc("wood", 0))
        for y in range(4, 11):
            cv.px(sx0 + 1, y, rc("cedar", (5 if y % 2 == 0 else 3) if bright else (4 if y % 2 == 0 else 2)))
        cv.px(sx0 + (2 if bright else 0), 5, rc("steel", 3))
        cv.px(sx0 + (2 if bright else 0), 9, rc("steel", 3))
    draw_sill(cv, 3, 12, 12, ramp="cedar", shadow=True)
    return [cv]


def stamp_win_warm_lantern() -> list[Canvas]:
    base = Canvas(16, 16)
    # Timber & stone cottage frame (x=2..13, y=2..11)
    base.hline(2, 13, 2, rc("wood", 0))
    base.hline(2, 13, 3, rc("wood", 4))
    base.px(2, 3, rc("wood", 0))
    base.px(13, 3, rc("wood", 0))
    for y in range(4, 12):
        base.px(2, y, rc("wood", 0))
        base.px(3, y, rc("wood", 3))
        base.px(12, y, rc("wood", 1))
        base.px(13, y, rc("wood", 0))
    draw_sill(base, 1, 14, 12, ramp="stone", shadow=True)

    frames: list[Canvas] = []
    for f in range(8):
        cv = base.clone()
        ang = 2.0 * math.pi * (f / 8.0)
        lx = 7.5 + math.sin(ang) * 0.9
        ly = 8.2 + math.cos(ang * 2.0) * 0.5
        for y in range(4, 12):
            for x in range(4, 12):
                d = math.hypot(x - lx, y - ly)
                if d < 1.6:
                    c = rc("yellow", 5)
                elif d < 2.9:
                    c = rc("yellow", 4)
                elif d < 4.2:
                    c = rc("orange", 4)
                else:
                    c = rc("red", 3) if y > 5 else rc("maple", 2)
                cv.px(x, y, c)
        # Stationary darkwood mullion lattice re-stamped identically
        cv.vline(7, 4, 11, rc("darkwood", 1))
        cv.vline(8, 4, 11, rc("darkwood", 2))
        cv.hline(4, 11, 7, rc("darkwood", 1))
        # Subtle warm bounce on top center of stone sill
        cv.hline(5, 10, 12, rc("cream", 6 if f in (1, 2, 5, 6) else 5))
        frames.append(cv)
    return frames


def stamp_win_stone_lancet() -> list[Canvas]:
    cv = Canvas(16, 32)
    # Pointed Gothic lancet window (y=4..24, x=3..12) + sill at y=25..26
    bounds = {4: (7, 8), 5: (6, 9), 6: (5, 10), 7: (4, 11), 8: (3, 12)}
    for y in range(9, 25):
        bounds[y] = (3, 12)
    for y, (xa, xb) in bounds.items():
        for x in range(xa, xb + 1):
            d = min(x - xa, xb - x)
            if d == 0 or y == 4:
                cv.px(x, y, rc("stone", 0))
            elif d == 1 or y <= 6:
                cv.px(x, y, rc("stone", 5 if x < 8 else 3))
            else:
                # Deep leaded diamond stained glass
                if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                    cv.px(x, y, rc("kuro", 2))
                elif y < 11:
                    cv.px(x, y, rc("yellow", 4) if x in (7, 8) else rc("blue", 4))
                else:
                    cv.px(x, y, rc("glass", 5 if (x + y) < 22 else 3))
    draw_sill(cv, 2, 13, 25, ramp="stone", shadow=True)
    return [cv]


def stamp_win_gothic_rose() -> list[Canvas]:
    cv = Canvas(32, 32)
    cx, cy = 15.5, 15.5
    petals = ("red", "orange", "yellow", "teal", "blue", "pink", "green", "red")
    for y in range(1, 31):
        for x in range(1, 31):
            dx, dy = x - cx, y - cy
            r = math.hypot(dx, dy)
            if r > 13.6:
                continue
            if r > 12.4:
                cv.px(x, y, rc("stone", 0))
            elif r > 10.6:
                cv.px(x, y, rc("stone", 6 if (dx + dy) < 0 else 3))
            elif r > 9.5:
                cv.px(x, y, rc("stone", 1))
            elif r < 2.3:
                cv.px(x, y, rc("yellow", 5 if r < 1.3 else 3))
            else:
                ang = (math.atan2(dy, dx) + math.pi) / (2.0 * math.pi)
                sec = int(ang * 8.0) % 8
                frac = abs((ang * 8.0) - round(ang * 8.0))
                if frac < 0.09 or abs(r - 6.2) < 0.65:
                    cv.px(x, y, rc("stone", 2))
                else:
                    rmp = petals[sec]
                    cv.px(x, y, rc(rmp, 5 if (dx + dy) < -2 else 4))
    # Subtle lower arc shadow
    for x in range(9, 23):
        cv.px_if_empty(x, 30, rc("ink", 0))
    return [cv]


def stamp_win_atelier_round() -> list[Canvas]:
    cv = Canvas(32, 32)
    cx, cy = 15.5, 15.5
    # 4 brass compass lugs at N/S/E/W
    cv.rect(14, 1, 17, 3, rc("yellow", 4))
    cv.rect(14, 28, 17, 30, rc("yellow", 2))
    cv.rect(1, 14, 3, 17, rc("yellow", 4))
    cv.rect(28, 14, 30, 17, rc("yellow", 2))
    for y in range(2, 30):
        for x in range(2, 30):
            dx, dy = x - cx, y - cy
            r = math.hypot(dx, dy)
            if r > 13.2:
                continue
            if r > 12.1:
                cv.px(x, y, rc("cha", 0))
            elif r > 10.4:
                cv.px(x, y, rc("yellow", 5 if (dx + dy) < 0 else 3))
            elif r > 9.5:
                cv.px(x, y, rc("cha", 1))
            else:
                # Deep midnight & cyan crystal glass with brass astrolabe arcs
                on_arc1 = abs(math.hypot(dx - 2.5, dy + 2.0) - 6.8) < 0.55
                on_arc2 = abs(math.hypot(dx + 3.0, dy - 2.5) - 7.2) < 0.55
                if on_arc1 or on_arc2:
                    cv.px(x, y, rc("yellow", 4))
                elif (dx + dy) < -4.5:
                    cv.px(x, y, rc("glass", 6 if (dx + dy) < -8.0 else 5))
                elif r < 5.0:
                    cv.px(x, y, rc("blue", 4))
                else:
                    cv.px(x, y, rc("navy", 2 if (dx + dy) > 3 else 3))
    # Star constellation nodes inside glass
    for sx, sy in ((12, 11), (19, 10), (15, 15), (11, 19), (20, 18)):
        cv.px(sx, sy, rc("white", 6))
    return [cv]


def stamp_win_balcony_iron() -> list[Canvas]:
    cv = Canvas(32, 32)
    # French double casement window (x=5..26, y=2..21)
    cv.hline(6, 25, 2, rc("stone", 0))
    cv.hline(5, 26, 3, rc("stone", 6))
    cv.hline(5, 26, 4, rc("stone", 3))
    cv.rect(5, 5, 26, 21, rc("stone", 4))
    cv.vline(5, 3, 21, rc("stone", 0))
    cv.vline(26, 3, 21, rc("stone", 0))
    # Double glass doors (x=7..24, y=5..21)
    fill_glass_pane(cv, 7, 5, 14, 20, ramp="glass", seed=61)
    fill_glass_pane(cv, 17, 5, 24, 20, ramp="glass", seed=62)
    # Warm crimson interior curtain edges
    cv.vline(7, 5, 19, rc("red", 3))
    cv.vline(24, 5, 19, rc("red", 2))
    cv.rect(15, 5, 16, 20, rc("cream", 5))
    for gy in (9, 14):
        cv.hline(7, 24, gy, rc("cream", 4))
    # Projecting 3/4 stone balcony slab (x=2..29, y=21..25)
    fill_stone_top(cv, 2, 21, 29, 23, ramp="stone", base=5)
    cv.hline(2, 29, 24, rc("stone", 3))
    cv.hline(2, 29, 25, rc("stone", 0))
    # Carved stone corbel brackets underneath (y=26..29)
    for cx0 in (4, 14, 24):
        cv.rect(cx0, 26, cx0 + 3, 28, rc("stone", 3))
        cv.vline(cx0, 26, 28, rc("stone", 0))
        cv.vline(cx0 + 3, 26, 28, rc("stone", 0))
        cv.hline(cx0 + 1, cx0 + 2, 29, rc("ink", 0))
    # Ornate wrought-iron balustrade (x=2..29, y=15..22)
    cv.hline(2, 29, 15, rc("kuro", 2))
    cv.px(2, 14, rc("yellow", 5))
    cv.px(29, 14, rc("yellow", 4))
    for bx in range(3, 29, 3):
        cv.vline(bx, 16, 21, rc("kuro", 1))
        if bx + 1 < 29:
            cv.px(bx + 1, 18, rc("steel", 3))
    # Small flower-box accent on left rail
    cv.rect(5, 14, 10, 16, rc("cedar", 3))
    for fx, fc in ((6, "foliage"), (7, "red"), (8, "foliage"), (9, "yellow")):
        cv.px(fx, 13, rc(fc, 5))
    return [cv]


def _draw_shop_bay_shell(
    cv: Canvas,
    *,
    roof_ramp: str,
    wood_ramp: str,
) -> None:
    """Shared projecting 3/4 32x32 shop bay window shell (`y=2..30`, interior glass `[5..26, 9..22]`)."""
    # Slanted 3/4 pent roof (y=2..7)
    for y in range(2, 8):
        inset = max(0, 5 - (y - 2))
        xa, xb = 1 + inset, 30 - inset
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 2:
                cv.px(x, y, rc(roof_ramp, 0))
            elif y == 7:
                cv.px(x, y, rc(roof_ramp, 2))
            else:
                rib = (x % 4 == 0)
                tone = (3 if rib else 5) if x < 18 else (2 if rib else 4)
                cv.px(x, y, rc(roof_ramp, tone))
    # Window casing (x=2..29, y=8..23)
    cv.rect(2, 8, 29, 23, rc(wood_ramp, 3))
    cv.vline(2, 8, 23, rc(wood_ramp, 0))
    cv.vline(29, 8, 23, rc(wood_ramp, 0))
    cv.hline(3, 28, 8, rc(wood_ramp, 1))
    # Dark interior backdrop
    cv.rect(4, 9, 27, 22, rc("navy", 1))
    # Lower carved wainscot apron & corbels (y=24..29)
    cv.hline(1, 30, 23, rc(wood_ramp, 5))
    cv.px(1, 23, rc(wood_ramp, 0))
    cv.px(30, 23, rc(wood_ramp, 0))
    fill_wood_planks(cv, 3, 24, 28, 28, ramp=wood_ramp, base=3, plank_size=4, seed=55)
    for bx in (4, 25):
        cv.rect(bx, 28, bx + 2, 29, rc(wood_ramp, 1))
        cv.px(bx + 1, 30, rc("ink", 0))
    cv.hline(5, 27, 29, rc("ink", 0))


def _finish_shop_bay_mullions(cv: Canvas, wood_ramp: str) -> None:
    """Overlay crisp bay mullions & diagonal glass reflections on `[4..27, 9..22]`."""
    for mx in (4, 10, 21, 27):
        cv.vline(mx, 9, 22, rc(wood_ramp, 2 if mx > 15 else 4))
    cv.hline(4, 27, 13, rc(wood_ramp, 2))
    # Subtle glass highlights in upper lights
    for gx, gy in ((6, 10), (7, 11), (13, 10), (14, 11), (23, 10)):
        cv.px(gx, gy, rc("glass", 6))


def stamp_bay_grimoire_shop() -> list[Canvas]:
    cv = Canvas(32, 32)
    _draw_shop_bay_shell(cv, roof_ramp="midori", wood_ramp="wood")
    # Display shelf inside bay
    cv.hline(5, 26, 21, rc("cedar", 4))
    # Center open illuminated spellbook on brass lectern + glowing orb
    cv.poly([(12, 20), (15, 16), (19, 16), (20, 20)], rc("cream", 6))
    cv.vline(16, 16, 20, rc("red", 3))
    cv.px(14, 18, rc("blue", 4))
    cv.px(18, 18, rc("yellow", 4))
    # Flanking upright grimoires & crystal orb
    draw_book_row(cv, 5, 9, 20, 6, seed=7)
    cv.disc(24, 18, 2.0, rc("glass", 5))
    cv.px(23, 17, rc("white", 6))
    cv.rect(23, 20, 25, 20, rc("yellow", 4))
    _finish_shop_bay_mullions(cv, "wood")
    return [cv]


def stamp_bay_alchemy_herbs() -> list[Canvas]:
    cv = Canvas(32, 32)
    _draw_shop_bay_shell(cv, roof_ramp="cedar", wood_ramp="darkwood")
    cv.hline(5, 26, 21, rc("cedar", 4))
    # Hanging herb bundles from top of glass (y=9..15)
    for hx, h_ramp in ((7, "foliage"), (13, "moss"), (18, "pink"), (24, "foliage")):
        cv.px(hx, 9, rc("straw", 4))
        cv.vline(hx, 10, 14, rc(h_ramp, 4))
        cv.px(hx - 1, 12, rc(h_ramp, 5))
        cv.px(hx + 1, 13, rc(h_ramp, 3))
    # Glowing potion flasks on display shelf (y=16..20)
    for px0, p_ramp in ((6, "red"), (12, "green"), (16, "teal"), (23, "yellow")):
        cv.px(px0 + 1, 16, rc("cedar", 5))
        cv.rect(px0, 18, px0 + 2, 20, rc(p_ramp, 4))
        cv.px(px0, 18, rc("white", 6))
    _finish_shop_bay_mullions(cv, "darkwood")
    return [cv]


def stamp_bay_bakery_bread() -> list[Canvas]:
    cv = Canvas(32, 32)
    _draw_shop_bay_shell(cv, roof_ramp="rooftile", wood_ramp="cedar")
    # Warm golden interior bakery glow
    cv.rect(5, 9, 26, 21, rc("maple", 2))
    cv.hline(5, 26, 21, rc("cream", 5))
    # Crusty golden boules, braided loaves & berry tart
    cv.ellipse(7.5, 19.0, 2.2, 1.6, rc("orange", 4))
    cv.px(7, 18, rc("yellow", 5))
    cv.ellipse(13.5, 19.0, 2.6, 1.7, rc("orange", 5))
    cv.hline(12, 15, 18, rc("yellow", 5))
    # Berry tart
    cv.rect(17, 19, 19, 20, rc("cream", 5))
    cv.hline(17, 19, 18, rc("red", 4))
    # Upright baguettes in wicker basket on right
    cv.rect(22, 18, 25, 20, rc("straw", 3))
    cv.line(22, 18, 23, 14, rc("yellow", 5))
    cv.line(24, 18, 25, 15, rc("orange", 4))
    _finish_shop_bay_mullions(cv, "cedar")
    return [cv]


def stamp_bay_armory_blades() -> list[Canvas]:
    cv = Canvas(32, 32)
    _draw_shop_bay_shell(cv, roof_ramp="ibushi", wood_ramp="kuro")
    cv.rect(5, 9, 26, 21, rc("ink", 1))
    cv.hline(5, 26, 21, rc("stone", 3))
    # Center heraldic shield (x=13..18, y=14..20)
    cv.poly([(13, 14), (18, 14), (18, 18), (15.5, 20), (13, 18)], rc("blue", 4))
    cv.hline(13, 18, 14, rc("yellow", 5))
    cv.vline(15, 15, 19, rc("yellow", 4))
    # Upright steel broadsword on left & knight helm on right
    cv.vline(7, 11, 18, rc("steel", 6))
    cv.hline(6, 8, 18, rc("yellow", 4))
    cv.vline(7, 19, 20, rc("wood", 3))
    cv.ellipse(24.0, 18.0, 2.0, 2.3, rc("steel", 5))
    cv.hline(23, 25, 18, rc("kuro", 0))
    cv.px(23, 16, rc("white", 6))
    _finish_shop_bay_mullions(cv, "kuro")
    return [cv]


def _draw_dormer(cv: Canvas, roof_ramp: str, wall_ramp: str) -> None:
    """Shared 16x32 3/4 pitched roof dormer (`y=4..30`)."""
    # Triangular pitched gable roof (y=4..14)
    for y in range(4, 15):
        half = min(7, 1 + (y - 4) * 6 // 9)
        xa, xb = 8 - half, 7 + half
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 4:
                cv.px(x, y, rc(roof_ramp, 0))
            elif x in (xa + 1, xb - 1):
                # Cream/timber bargeboard trim
                cv.px(x, y, rc("cream", 5 if x < 8 else 3))
            else:
                cv.px(x, y, rc(roof_ramp, 5 if x < 8 else 3))
    # Cheek walls & window casing (x=2..13, y=14..28)
    for y in range(14, 29):
        flare = 1 if y >= 25 else 0
        xa, xb = 2 - flare, 13 + flare
        for x in range(xa, xb + 1):
            if x in (xa, xb):
                cv.px(x, y, rc(roof_ramp, 0))
            elif x <= 3 or x >= 12:
                cv.px(x, y, rc(roof_ramp, 4 if x < 8 else 2))
            else:
                cv.px(x, y, rc(wall_ramp, 5 if x < 8 else 4))
    # Casement window (x=5..10, y=15..24)
    cv.frame(4, 14, 11, 25, rc("wood", 1))
    fill_glass_pane(cv, 5, 15, 10, 24, ramp="glass", seed=99)
    cv.vline(7, 15, 24, rc("cream", 5))
    cv.hline(5, 10, 19, rc("cream", 5))
    draw_sill(cv, 3, 12, 25, ramp="stone", shadow=False)
    cv.hline(2, 13, 29, rc(roof_ramp, 1))
    cv.hline(2, 14, 30, rc("ink", 0))


def stamp_roof_dormer_slate() -> list[Canvas]:
    cv = Canvas(16, 32)
    _draw_dormer(cv, roof_ramp="kawara", wall_ramp="stone")
    return [cv]


def stamp_roof_dormer_terracotta() -> list[Canvas]:
    cv = Canvas(16, 32)
    _draw_dormer(cv, roof_ramp="rooftile", wall_ramp="cream")
    return [cv]


def _draw_smoke_puff(cv: Canvas, cx: float, cy: float, r: float, age: float) -> None:
    """Crisp binary-alpha shaded 3/4 pixel smoke puff (`y=0..15` mostly)."""
    if r < 0.6:
        return
    r2 = r * r
    for y in range(max(0, int(math.floor(cy - r - 1))), min(16, int(math.ceil(cy + r + 1)) + 1)):
        for x in range(max(0, int(math.floor(cx - r - 1))), min(cv.w - 1, int(math.ceil(cx + r + 1)) + 1)):
            dx, dy = x - cx, y - cy
            if dx * dx + dy * dy > r2:
                continue
            if age < 0.38:
                c = rc("white", 6 if (dx + dy) < -0.3 else 4) if (dx + dy) < 0.9 else rc("coolwhite", 3)
            elif age < 0.72:
                c = rc("coolwhite", 5 if (dx + dy) < 0 else 3) if (dx + dy) < 1.0 else rc("stone", 4)
            else:
                c = rc("coolwhite", 4) if (dx + dy) < 0 else rc("pavement", 4)
            cv.px(x, y, c)


def stamp_chimney_stone_smoke() -> list[Canvas]:
    base = Canvas(16, 32)
    # Lower tile (y=16..31): solid coursed stone chimney stack
    fill_ashlar(base, 3, 18, 12, 29, ramp="stone", base=4, course_h=4, block_w=5, seed=31)
    # Flared stone corbel crown (y=16..18, x=2..13)
    fill_stone_top(base, 2, 16, 13, 18, ramp="stone", base=5)
    # Clay flue pot (x=5..10, y=14..16) — stationary rim
    base.rect(5, 14, 10, 16, rc("brick", 4))
    base.vline(5, 14, 16, rc("brick", 1))
    base.vline(10, 14, 16, rc("brick", 0))
    base.hline(6, 9, 14, rc("ink", 0))
    # Roof lead flashing & shadow (y=29..31)
    base.hline(2, 13, 29, rc("ibushi", 3))
    base.hline(2, 13, 30, rc("stone", 0))
    base.hline(3, 14, 31, rc("ink", 0))

    frames: list[Canvas] = []
    for f in range(8):
        cv = base.clone()
        t0 = f / 8.0
        for p_i in range(3):
            age = (t0 + p_i / 3.0) % 1.0
            py = 13.0 - age * 12.2
            px = 7.5 + math.sin(age * 4.5 + f * 0.2) * 1.6 + age * 2.2
            pr = 1.4 + age * 2.1 if age < 0.75 else max(0.8, 3.2 - (age - 0.75) * 7.0)
            _draw_smoke_puff(cv, px, py, pr, age)
        frames.append(cv)
    return frames


def stamp_chimney_brick_twin() -> list[Canvas]:
    base = Canvas(16, 32)
    # Red brick stack (x=2..13, y=18..29)
    fill_ashlar(base, 2, 18, 13, 29, ramp="brick", base=4, course_h=3, block_w=5, seed=44)
    # Limestone cap cornice (x=1..14, y=16..17)
    fill_stone_top(base, 1, 16, 14, 17, ramp="cream", base=5)
    # Twin terracotta pots (x=3..6 and x=9..12, y=14..16)
    for px0 in (3, 9):
        base.rect(px0, 14, px0 + 3, 16, rc("rooftile", 4))
        base.vline(px0, 14, 16, rc("rooftile", 1))
        base.vline(px0 + 3, 14, 16, rc("rooftile", 0))
        base.hline(px0 + 1, px0 + 2, 14, rc("ink", 0))
    base.hline(2, 13, 30, rc("brick", 0))
    base.hline(2, 14, 31, rc("ink", 0))

    frames: list[Canvas] = []
    for f in range(8):
        cv = base.clone()
        sway_phase = 2.0 * math.pi * (f / 8.0)
        for pot_cx, offset in ((4.5, 0.0), (10.5, 0.375)):
            for p_i in range(2):
                age = ((f / 8.0) + offset + p_i * 0.5) % 1.0
                py = 13.0 - age * 11.8
                px = pot_cx + math.sin(sway_phase + age * 3.5 + pot_cx) * 1.2 + age * 1.8
                pr = 1.2 + age * 1.8 if age < 0.78 else max(0.7, 2.6 - (age - 0.78) * 6.5)
                _draw_smoke_puff(cv, px, py, pr, age)
        frames.append(cv)
    return frames


def stamp_addon_abyss_windmill() -> list[Canvas]:
    base = Canvas(48, 48)
    # Compact explorer timber & iron roof-ridge nacelle housing (x=19..28, y=20..33)
    fill_wood_planks(base, 19, 21, 28, 31, ramp="wood", base=4, plank_size=3, seed=73)
    fill_stone_top(base, 18, 19, 29, 21, ramp="ibushi", base=4)
    # Roof saddle diagonal struts
    base.line(19, 31, 16, 35, rc("darkwood", 1))
    base.line(20, 31, 17, 35, rc("wood", 4))
    base.line(28, 31, 31, 35, rc("darkwood", 0))
    base.line(27, 31, 30, 35, rc("wood", 2))
    base.hline(17, 30, 32, rc("ink", 0))

    frames: list[Canvas] = []
    cx, cy = 23.5, 23.5
    for f in range(12):
        cv = base.clone()
        base_ang = f * (math.pi / 6.0)  # 30 deg * 12 frames = full 360 deg smooth loop!
        for arm_i in range(4):
            ang = base_ang + arm_i * (math.pi * 0.5)
            ux, uy = math.cos(ang), math.sin(ang)
            # Trailing perpendicular vector for canvas sail
            px_v, py_v = -uy, ux
            # Sailcloth polygon from r=5.5..20.2, width=0.8..5.0
            p1 = (cx + ux * 5.5 + px_v * 0.8, cy + uy * 5.5 + py_v * 0.8)
            p2 = (cx + ux * 20.2 + px_v * 0.8, cy + uy * 20.2 + py_v * 0.8)
            p3 = (cx + ux * 19.6 + px_v * 5.0, cy + uy * 19.6 + py_v * 5.0)
            p4 = (cx + ux * 6.0 + px_v * 4.2, cy + uy * 6.0 + py_v * 4.2)
            sunlit = (ux + uy) < 0.2
            cv.poly([p1, p2, p3, p4], rc("cream", 5 if sunlit else 4))
            # Lead blade has gold+crimson explorer band; opposite has teal patch; others red tip
            tip_ramp = "yellow" if arm_i == 0 else ("teal" if arm_i == 2 else "red")
            s1 = (cx + ux * 16.5 + px_v * 1.0, cy + uy * 16.5 + py_v * 1.0)
            s2 = (cx + ux * 18.8 + px_v * 1.0, cy + uy * 18.8 + py_v * 1.0)
            s3 = (cx + ux * 18.4 + px_v * 4.6, cy + uy * 18.4 + py_v * 4.6)
            s4 = (cx + ux * 16.2 + px_v * 4.4, cy + uy * 16.2 + py_v * 4.4)
            cv.poly([s1, s2, s3, s4], rc(tip_ramp, 4 if sunlit else 3))
            # Wooden lattice outer edge & cross-ribs
            cv.line(int(round(p4[0])), int(round(p4[1])), int(round(p3[0])), int(round(p3[1])), rc("cedar", 2))
            for r_rib in (8.5, 13.0, 17.5):
                rx0 = int(round(cx + ux * r_rib))
                ry0 = int(round(cy + uy * r_rib))
                rx1 = int(round(cx + ux * r_rib + px_v * 4.6))
                ry1 = int(round(cy + uy * r_rib + py_v * 4.6))
                cv.line(rx0, ry0, rx1, ry1, rc("wood", 2))
            # Heavy oak main spar from hub to r=21.2
            sx1 = int(round(cx + ux * 21.2))
            sy1 = int(round(cy + uy * 21.2))
            cv.line(int(round(cx)), int(round(cy)), sx1, sy1, rc("darkwood", 1))
            cv.line(int(round(cx + ux * 2)), int(round(cy + uy * 2)) - 1, sx1, sy1 - 1 if sy1 > 2 else sy1, rc("cedar", 4))
        # Re-stamp central iron & brass axle hub boss identically on top
        cv.disc(cx, cy, 3.3, rc("steel", 1))
        cv.disc(cx, cy, 2.3, rc("steel", 4))
        cv.rect(23, 23, 24, 24, rc("yellow", 5))
        cv.px(23, 23, rc("white", 6))
        frames.append(cv)
    return frames


def stamp_addon_gargoyle_eave() -> list[Canvas]:
    cv = Canvas(16, 16)
    # Stone corbel pedestal (x=4..11, y=10..14)
    fill_stone_top(cv, 4, 10, 11, 12, ramp="ibushi", base=4)
    cv.hline(5, 10, 13, rc("ibushi", 2))
    cv.hline(5, 10, 14, rc("kuro", 0))
    # Folded stone bat-wings (left x=2..5, right x=10..13, y=3..9)
    cv.poly([(2, 4), (6, 6), (5, 10), (2, 8)], rc("ibushi", 5))
    cv.poly([(13, 4), (9, 6), (10, 10), (13, 8)], rc("ibushi", 3))
    # Sculpted gargoyle torso, horned head & open spout snout
    cv.rect(5, 6, 10, 10, rc("ibushi", 4))
    cv.rect(6, 4, 9, 7, rc("ibushi", 5))
    cv.px(5, 3, rc("ibushi", 6))  # Left horn
    cv.px(10, 3, rc("ibushi", 4))  # Right horn
    cv.px(6, 5, rc("yellow", 3))  # Glinting stone eye
    cv.px(9, 5, rc("kuro", 1))
    cv.rect(6, 7, 9, 8, rc("kuro", 0))  # Open spout mouth
    cv.px(7, 6, rc("ibushi", 6))
    contour_opaque(cv, 1, 2, 14, 14, rc("kuro", 0))
    return [cv]


def _draw_hanging_sign_bracket(cv: Canvas, plaque_ramp: str = "wood", border_ramp: str = "yellow") -> None:
    """Wrought-iron scroll bracket (`y=1..4`) + hanging plaque (`x=2..13, y=5..14`) inside 16x16."""
    # Wall mount plate on left & top horizontal wrought-iron bar
    cv.vline(1, 1, 6, rc("kuro", 0))
    cv.hline(1, 14, 2, rc("kuro", 1))
    cv.hline(2, 13, 1, rc("steel", 4))
    cv.px(14, 1, rc("yellow", 4))  # Iron spear finial
    # Scroll brace & two hanging chain links
    cv.px(2, 3, rc("steel", 3))
    cv.px(3, 4, rc("steel", 2))
    cv.vline(4, 3, 4, rc("steel", 4))
    cv.vline(11, 3, 4, rc("steel", 3))
    # Shaped wooden/metal plaque (x=2..13, y=5..14 with notched corners)
    for y in range(5, 15):
        xa = 3 if y in (5, 14) else 2
        xb = 12 if y in (5, 14) else 13
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y in (5, 14):
                cv.px(x, y, rc(plaque_ramp, 0))
            elif x in (xa + 1, xb - 1) or y in (6, 13):
                cv.px(x, y, rc(border_ramp, 4 if (x + y) < 18 else 2))
            else:
                cv.px(x, y, rc(plaque_ramp, 2 if x > 8 else 3))


def stamp_sign_inn_mug() -> list[Canvas]:
    cv = Canvas(16, 16)
    _draw_hanging_sign_bracket(cv, plaque_ramp="darkwood", border_ramp="cedar")
    # Frothy golden ale mug (x=5..9, y=7..12 + handle x=10..11)
    cv.rect(5, 9, 9, 12, rc("yellow", 4))
    cv.vline(5, 9, 12, rc("yellow", 5))
    cv.vline(9, 9, 12, rc("orange", 3))
    # Mug handle
    cv.px(10, 9, rc("yellow", 4))
    cv.px(11, 10, rc("yellow", 3))
    cv.px(10, 11, rc("yellow", 3))
    # White foam head
    cv.hline(5, 9, 7, rc("white", 6))
    cv.hline(4, 9, 8, rc("white", 5))
    cv.px(6, 6, rc("white", 6))
    return [cv]


def stamp_sign_guild_swords() -> list[Canvas]:
    cv = Canvas(16, 16)
    _draw_hanging_sign_bracket(cv, plaque_ramp="maple", border_ramp="yellow")
    # Crossed silver broadswords
    cv.line(5, 7, 10, 12, rc("steel", 6))
    cv.line(10, 7, 5, 12, rc("white", 6))
    # Golden crossguards & pommels
    cv.px(5, 12, rc("yellow", 5))
    cv.px(10, 12, rc("yellow", 5))
    cv.px(6, 11, rc("yellow", 4))
    cv.px(9, 11, rc("yellow", 4))
    return [cv]


def stamp_sign_magic_quill() -> list[Canvas]:
    cv = Canvas(16, 16)
    _draw_hanging_sign_bracket(cv, plaque_ramp="navy", border_ramp="yellow")
    # Diagonal luminous feather quill & golden star
    cv.line(5, 12, 10, 7, rc("white", 6))
    cv.line(7, 9, 10, 6, rc("glass", 6))
    cv.line(8, 10, 11, 8, rc("glass", 5))
    cv.px(5, 12, rc("yellow", 5))
    cv.px(5, 7, rc("yellow", 5))
    return [cv]


def stamp_sign_potion_flask() -> list[Canvas]:
    cv = Canvas(16, 16)
    _draw_hanging_sign_bracket(cv, plaque_ramp="kuro", border_ramp="teal")
    # Corked round potion flask with glowing emerald liquid
    cv.rect(7, 6, 8, 7, rc("cedar", 5))
    cv.rect(7, 8, 8, 8, rc("glass", 5))
    cv.rect(5, 9, 10, 12, rc("green", 4))
    cv.hline(6, 9, 9, rc("glass", 5))
    cv.px(6, 10, rc("white", 6))
    cv.px(9, 11, rc("green", 5))
    return [cv]


def stamp_sign_smith_anvil() -> list[Canvas]:
    cv = Canvas(16, 16)
    _draw_hanging_sign_bracket(cv, plaque_ramp="cha", border_ramp="orange")
    # Forged steel horned anvil silhouette
    cv.hline(4, 11, 8, rc("steel", 6))
    cv.hline(5, 11, 9, rc("steel", 4))
    cv.rect(6, 10, 9, 11, rc("steel", 3))
    cv.hline(5, 10, 12, rc("steel", 5))
    cv.px(9, 7, rc("yellow", 5))  # Forge spark
    return [cv]


def stamp_sign_bistro_pot() -> list[Canvas]:
    cv = Canvas(16, 16)
    _draw_hanging_sign_bracket(cv, plaque_ramp="wood", border_ramp="orange")
    # Two-handled stew cauldron & rising white steam
    cv.rect(5, 9, 10, 12, rc("kuro", 3))
    cv.hline(5, 10, 9, rc("yellow", 4))
    cv.px(4, 10, rc("kuro", 4))
    cv.px(11, 10, rc("kuro", 2))
    cv.px(6, 7, rc("white", 6))
    cv.px(9, 7, rc("white", 5))
    return [cv]


def _draw_striped_awning(cv: Canvas, stripe_ramp: str) -> None:
    """Sloped 3/4 striped shop awning (`32x16`, `x=1..30, y=1..14`)."""
    # Wall iron mounting bar (y=1)
    cv.hline(2, 29, 1, rc("steel", 2))
    cv.px(2, 1, rc("yellow", 4))
    cv.px(29, 1, rc("yellow", 4))
    # Sloped canvas top plane (y=2..10, slight perspective flare from x=2..29 to x=1..30)
    for y in range(2, 11):
        xa = 2 if y < 6 else 1
        xb = 29 if y < 6 else 30
        for x in range(xa, xb + 1):
            if x in (xa, xb):
                cv.px(x, y, rc(stripe_ramp, 0))
                continue
            stripe = ((x - 1) // 3) % 2
            rmp = stripe_ramp if stripe == 0 else "cream"
            tone = 5 if y < 5 else (4 if y < 9 else 3)
            if rmp == "cream":
                tone = min(6, tone + 1)
            if x > 22:
                tone = max(2, tone - 1)
            cv.px(x, y, rc(rmp, tone))
    # Fold crease highlight at y=10
    for x in range(2, 30):
        stripe = ((x - 1) // 3) % 2
        cv.px(x, 10, rc(stripe_ramp if stripe == 0 else "cream", 5 if stripe == 0 else 6))
    # Scalloped front valance (y=11..13) + wall/window cast shadow (y=14)
    for x in range(1, 31):
        stripe = ((x - 1) // 3) % 2
        in_tab = ((x - 1) % 3) in (0, 1)
        rmp = stripe_ramp if stripe == 0 else "cream"
        cv.px(x, 11, rc(rmp, 3 if stripe == 0 else 4))
        cv.px(x, 12, rc(rmp, 2 if stripe == 0 else 3))
        if in_tab and x not in (1, 30):
            cv.px(x, 13, rc(rmp, 0 if stripe == 0 else 1))
            cv.px(x, 14, rc("ink", 0))
        else:
            cv.px(x, 13, rc("ink", 0))


def stamp_awning_stripe_red() -> list[Canvas]:
    cv = Canvas(32, 16)
    _draw_striped_awning(cv, "red")
    return [cv]


def stamp_awning_stripe_green() -> list[Canvas]:
    cv = Canvas(32, 16)
    _draw_striped_awning(cv, "green")
    return [cv]


STAMP_BUILDERS = {
    "door-cottage-oak": stamp_door_cottage_oak,
    "door-inn-arched": stamp_door_inn_arched,
    "door-shop-glazed": stamp_door_shop_glazed,
    "door-fortress-iron": stamp_door_fortress_iron,
    "door-cathedral-gothic": stamp_door_cathedral_gothic,
    "door-golden-ornate": stamp_door_golden_ornate,
    "door-arcane-seal": stamp_door_arcane_seal,
    "door-portcullis-gate": stamp_door_portcullis_gate,
    "win-wood-shutter": stamp_win_wood_shutter,
    "win-warm-lantern": stamp_win_warm_lantern,
    "win-stone-lancet": stamp_win_stone_lancet,
    "win-gothic-rose": stamp_win_gothic_rose,
    "win-atelier-round": stamp_win_atelier_round,
    "win-balcony-iron": stamp_win_balcony_iron,
    "bay-grimoire-shop": stamp_bay_grimoire_shop,
    "bay-alchemy-herbs": stamp_bay_alchemy_herbs,
    "bay-bakery-bread": stamp_bay_bakery_bread,
    "bay-armory-blades": stamp_bay_armory_blades,
    "roof-dormer-slate": stamp_roof_dormer_slate,
    "roof-dormer-terracotta": stamp_roof_dormer_terracotta,
    "chimney-stone-smoke": stamp_chimney_stone_smoke,
    "chimney-brick-twin": stamp_chimney_brick_twin,
    "addon-abyss-windmill": stamp_addon_abyss_windmill,
    "addon-gargoyle-eave": stamp_addon_gargoyle_eave,
    "sign-inn-mug": stamp_sign_inn_mug,
    "sign-guild-swords": stamp_sign_guild_swords,
    "sign-magic-quill": stamp_sign_magic_quill,
    "sign-potion-flask": stamp_sign_potion_flask,
    "sign-smith-anvil": stamp_sign_smith_anvil,
    "sign-bistro-pot": stamp_sign_bistro_pot,
    "awning-stripe-red": stamp_awning_stripe_red,
    "awning-stripe-green": stamp_awning_stripe_green,
}


# ==============================================================================
# PART 2: 24 High-Density 3/4 Fantasy Indoor Furniture & Room Props
# ==============================================================================


def in_floating_candelabra() -> list[Canvas]:
    """1. bd-v7-in-floating-candelabra (1x2, 8f) — 부유 마법 황금 촛대."""
    base = Canvas(16, 32)
    # Grounded arcane pedestal seal & contact shadow (y=25..30)
    draw_ground_shadow(base, 7.5, 28.5, 5.5, 2.2)
    base.ellipse(7.5, 27.5, 4.8, 2.0, rc("stone", 2))
    base.ring_ellipse(7.5, 27.5, 4.5, 1.8, 1.0, rc("yellow", 3))

    frames: list[Canvas] = []
    for f in range(8):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / 8.0)
        bob = int(round(math.sin(phase) * 1.0))
        # Floor rune pulse
        cv.ellipse(7.5, 27.5, 2.6, 1.0, rc("glass", 5 if f % 2 == 0 else 4))
        # Hovering 3-branched gilded candelabra body
        cy_stem = 17 + bob
        cv.vline(7, cy_stem - 4, cy_stem + 5, rc("yellow", 5))
        cv.vline(8, cy_stem - 4, cy_stem + 5, rc("yellow", 3))
        # Finial drop at bottom of hovering stem
        cv.rect(6, cy_stem + 4, 9, cy_stem + 5, rc("yellow", 4))
        cv.px(7, cy_stem + 6, rc("glass", 6))
        # Curved 3-arm golden branch & 3/4 drip pans
        cv.hline(3, 12, cy_stem - 1, rc("yellow", 4))
        cv.hline(2, 13, cy_stem - 2, rc("yellow", 5))
        for cx_arm in (3, 7, 12):
            cup_y = cy_stem - 3 if cx_arm != 7 else cy_stem - 5
            cv.hline(cx_arm - 1, cx_arm + 1, cup_y, rc("yellow", 5))
            cv.hline(cx_arm - 1, cx_arm + 1, cup_y + 1, rc("orange", 2))
            # Cream wax candle
            cv.vline(cx_arm, cup_y - 3, cup_y - 1, rc("cream", 6))
            draw_flame(cv, cx_arm, cup_y - 4, 3, 5, (f + cx_arm) % 8, 8, style="fire", seed=cx_arm * 7)
        # Orbiting cyan magic mote
        mx = int(round(7.5 + math.cos(phase) * 5.0))
        my = int(round(21.0 + math.sin(phase) * 1.5))
        cv.px(mx, my, rc("glass", 6))
        frames.append(cv)
    return frames


def in_quill_drafting_desk() -> list[Canvas]:
    """2. bd-v7-in-quill-drafting-desk (2x2, 8f) — 깃펜 마법진 제도 책상."""
    base = Canvas(32, 32)
    draw_table_box_34(base, 2, 8, 29, 19, 29, top_ramp="cedar", front_ramp="wood", seed=102)
    # Front drawer faces & brass pulls (y=20..23)
    for dx0 in (5, 17):
        base.frame(dx0, 20, dx0 + 9, 23, rc("darkwood", 1))
        base.rect(dx0 + 1, 21, dx0 + 8, 22, rc("wood", 4))
        base.hline(dx0 + 4, dx0 + 5, 21, rc("yellow", 5))
    # Unrolled parchment scroll across 3/4 tabletop (x=8..23, y=9..18)
    base.rect(8, 10, 22, 17, rc("cream", 5))
    base.hline(8, 22, 9, rc("cream", 6))
    base.hline(8, 22, 18, rc("cream", 3))
    base.vline(8, 9, 18, rc("cream", 4))
    base.vline(22, 9, 18, rc("cream", 3))
    # Stacked reference books on left & brass inkpot + rolled scroll on right
    draw_book_row(base, 4, 7, 14, 5, seed=19)
    base.rect(24, 10, 26, 12, rc("yellow", 4))
    base.px(25, 10, rc("navy", 1))
    base.rect(24, 15, 27, 17, rc("cream", 4))
    base.px(24, 16, rc("red", 4))

    frames: list[Canvas] = []
    for f in range(8):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / 8.0)
        # Pulsing cyan/gold magic diagram on parchment
        c_diag = rc("glass", 5 if f % 2 == 0 else 4)
        cv.ring_ellipse(15.0, 13.8, 4.2, 2.6, 1.0, c_diag)
        cv.px(15, 14, rc("yellow", 5 if f in (0, 1, 4, 5) else 3))
        # Self-writing enchanted feather quill tracing figure-8 over diagram
        qx = int(round(15.0 + math.cos(phase) * 2.5))
        qy = int(round(13.5 + math.sin(phase * 2.0) * 1.2))
        cv.px(qx, qy, rc("yellow", 4))  # Gold nib
        cv.line(qx + 1, qy - 1, qx + 4, qy - 6, rc("white", 6))
        cv.line(qx + 2, qy - 3, qx + 5, qy - 5, rc("glass", 6))
        cv.line(qx + 1, qy - 2, qx + 3, qy - 6, rc("cream", 6))
        frames.append(cv)
    return frames


def in_tall_grimoire_shelf() -> list[Canvas]:
    """3. bd-v7-in-tall-grimoire-shelf (2x3, 1f) — 천장 높이 고대 마도서 서가."""
    cv = Canvas(32, 48)
    draw_ground_shadow(cv, 15.5, 45.0, 14.0, 2.4)
    # Visible 3/4 top cornice deck (x=2..29, y=2..9)
    fill_wood_planks(cv, 2, 2, 29, 9, ramp="cedar", base=5, plank_size=3, seed=203)
    cv.hline(3, 28, 3, rc("cedar", 6))
    # Scroll tubes & brass astrolabe stored on top of bookcase!
    cv.rect(6, 4, 11, 6, rc("cream", 5))
    cv.px(8, 5, rc("red", 4))
    cv.disc(22, 5, 2.2, rc("yellow", 4))
    cv.px(21, 4, rc("white", 6))
    # Bookcase carcass (x=3..28, y=10..44)
    fill_wood_planks(cv, 3, 10, 28, 44, ramp="wood", base=3, plank_size=4, vertical=True, seed=204)
    cv.hline(2, 29, 10, rc("wood", 5))
    cv.hline(2, 29, 11, rc("darkwood", 1))
    # 4 recessed darkwood book bays packed with colorful grimoires
    for sy in (19, 27, 35, 42):
        cv.rect(5, sy - 6, 26, sy, rc("darkwood", 0))
        draw_book_row(cv, 5, 14, sy, 6, seed=sy * 3)
        draw_book_row(cv, 17, 26, sy, 6, seed=sy * 5 + 1)
        # Center vertical divider post
        cv.vline(15, sy - 6, sy, rc("wood", 4))
        cv.vline(16, sy - 6, sy, rc("wood", 2))
        # Shelf plank lip
        cv.hline(4, 27, sy + 1, rc("cedar", 4))
    # Brass library rail (y=12) & angled wooden ladder on right (x=21..26, y=12..45)
    cv.hline(4, 27, 12, rc("yellow", 4))
    cv.line(21, 12, 19, 45, rc("cedar", 5))
    cv.line(25, 12, 23, 45, rc("cedar", 4))
    for ry in range(16, 44, 5):
        shift = (ry - 12) * 2 // 33
        cv.hline(21 - shift, 25 - shift, ry, rc("cedar", 5))
    cv.hline(3, 28, 44, rc("darkwood", 0))
    return [cv]


def in_crystal_orrery_globe() -> list[Canvas]:
    """4. bd-v7-in-crystal-orrery-globe (2x2, 8f) — 회전하는 수정 성좌본의."""
    base = Canvas(32, 32)
    draw_ground_shadow(base, 15.5, 29.0, 10.5, 2.3)
    # Octagonal 3/4 mahogany & stone pedestal (x=6..25, y=19..29)
    fill_stone_top(base, 6, 19, 25, 23, ramp="wood", base=5)
    base.ring_ellipse(15.5, 21.0, 7.5, 1.8, 1.0, rc("yellow", 4))
    fill_wood_planks(base, 7, 24, 24, 28, ramp="darkwood", base=3, plank_size=3, seed=33)
    base.frame(9, 25, 22, 27, rc("yellow", 3))
    base.hline(6, 25, 29, rc("darkwood", 0))
    # Outer stationary brass meridian cradle & cradle pillar
    base.rect(14, 18, 17, 21, rc("yellow", 4))
    base.ring_ellipse(15.5, 11.5, 9.2, 8.8, 1.2, rc("yellow", 4))
    base.px(15, 2, rc("yellow", 5))
    base.px(16, 2, rc("yellow", 3))

    frames: list[Canvas] = []
    cx, cy = 15.5, 11.5
    for f in range(8):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / 8.0)
        # Translucent starlight crystal sphere (r=6.8)
        for y in range(4, 20):
            for x in range(8, 24):
                dx, dy = x - cx, y - cy
                r = math.hypot(dx, dy)
                if r <= 6.6:
                    if (dx + dy) < -4.2:
                        c = rc("glass", 6)
                    elif r < 2.2:
                        c = rc("yellow", 5 if f % 2 == 0 else 4)  # Glowing sun core
                    elif (dx + dy) > 3.5:
                        c = rc("navy", 2)
                    else:
                        c = rc("blue", 4 if (dx < 0) else 3)
                    cv.px(x, y, c)
        # Rotating golden ecliptic ring & orbiting planets
        tilt = math.sin(phase) * 2.8
        for step in range(24):
            a = 2.0 * math.pi * (step / 24.0)
            rx = int(round(cx + math.cos(a) * 7.8))
            ry = int(round(cy + math.sin(a) * tilt))
            if math.sin(a) >= 0 or math.hypot(rx - cx, ry - cy) > 6.5:
                cv.px(rx, ry, rc("yellow", 5 if step < 12 else 3))
        # Two orbiting moons/planets
        p1x = int(round(cx + math.cos(phase) * 5.2))
        p1y = int(round(cy + math.sin(phase) * 2.4))
        p2x = int(round(cx + math.cos(-phase + 2.1) * 4.2))
        p2y = int(round(cy + math.sin(-phase + 2.1) * 3.8))
        cv.disc(p1x, p1y, 1.1, rc("glass", 6))
        cv.px(p2x, p2y, rc("pink", 5))
        cv.px(12, 8, rc("white", 6))
        frames.append(cv)
    return frames


def in_alchemy_retort_rack() -> list[Canvas]:
    """5. bd-v7-in-alchemy-retort-rack (2x2, 8f) — 끓어오르는 연금 증류기 선반."""
    base = Canvas(32, 32)
    # 3/4 slate-topped oak alchemy bench (top y=13..20, front/legs y=21..29)
    draw_table_box_34(base, 2, 13, 29, 20, 29, top_ramp="ibushi", front_ramp="wood", seed=501)
    # Lower wooden reagent shelf between legs (y=25..27)
    base.hline(4, 27, 25, rc("cedar", 4))
    base.hline(4, 27, 26, rc("wood", 2))
    for jx, j_c in ((7, "red"), (11, "blue"), (19, "yellow"), (23, "pink")):
        base.rect(jx, 22, jx + 1, 24, rc(j_c, 4))
    # Brass retort stand on left (x=6..13) & condenser coil to receiving flask on right (x=21..26)
    base.vline(6, 5, 17, rc("yellow", 4))
    base.hline(5, 11, 17, rc("yellow", 3))
    base.hline(6, 10, 10, rc("yellow", 4))
    # Round boiling retort glass bulb (x=8..13, y=6..11)
    base.ellipse(10.5, 8.8, 3.0, 2.8, rc("glass", 4))
    # Curved glass condenser tube (x=13..23, y=6..12)
    base.line(12, 6, 17, 5, rc("glass", 5))
    base.line(17, 5, 23, 11, rc("glass", 5))
    base.line(17, 6, 23, 12, rc("glass", 3))
    # Receiving Erlenmeyer flask on right (x=21..26, y=11..17)
    base.poly([(22, 11), (25, 11), (26, 17), (21, 17)], rc("glass", 4))
    base.rect(22, 15, 25, 17, rc("teal", 4))

    frames: list[Canvas] = []
    for f in range(8):
        cv = base.clone()
        # Spirit burner azure flame under retort (cx=10, base_y=16)
        draw_flame(cv, 10, 16, 3, 4, f, 8, style="azure", seed=51)
        # Bubbling emerald reagent inside retort bulb
        cv.rect(9, 9, 12, 11, rc("green", 4))
        bx = 9 + (f % 3)
        by = 9 - (f % 2)
        cv.px(bx, by, rc("foliage", 6))
        cv.px(9, 7, rc("white", 6))
        # Glowing emerald droplet traveling down condenser tube into flask!
        prog = f / 8.0
        if prog < 0.65:
            t_c = prog / 0.65
            dx = int(round(14 + t_c * 9))
            dy = int(round(5 + t_c * 6))
            cv.px(dx, dy, rc("foliage", 6))
        else:
            # Drip falling inside receiving flask + splash glint
            dy = 12 + int((prog - 0.65) * 10)
            cv.px(23, min(15, dy), rc("white", 6))
            cv.hline(22, 25, 15, rc("teal", 5))
        cv.px(22, 13, rc("white", 6))
        frames.append(cv)
    return frames


def in_herb_drying_beam() -> list[Canvas]:
    """6. bd-v7-in-herb-drying-beam (2x2, 1f) — 천장 약초·영약병 건조 걸이대."""
    cv = Canvas(32, 32)
    # Grounded 3/4 apothecary sorting bench + overhead timber drying beam rack!
    draw_table_box_34(cv, 3, 20, 28, 25, 29, top_ramp="cedar", front_ramp="wood", seed=601)
    # Mortar, pestle & woven herb basket on lower sorting bench top (y=20..24)
    cv.rect(7, 20, 11, 23, rc("stone", 5))
    cv.hline(8, 10, 20, rc("foliage", 4))
    cv.ellipse(21.0, 21.5, 3.5, 1.8, rc("straw", 4))
    cv.ellipse(21.0, 21.2, 2.5, 1.2, rc("moss", 4))
    # Side timber uprights (x=4..5 and x=26..27, y=3..21)
    for px0 in (4, 26):
        cv.rect(px0, 4, px0 + 1, 21, rc("wood", 3))
        cv.vline(px0, 4, 21, rc("cedar", 5))
    # Overhead 3/4 horizontal timber drying beam (x=2..29, y=2..6)
    fill_wood_planks(cv, 2, 2, 29, 6, ramp="cedar", base=5, plank_size=3, seed=602)
    cv.hline(3, 28, 3, rc("cedar", 6))
    # Hanging dried herb bouquets & elixir vials along the beam (y=7..18)
    bundles = (
        (8, "foliage", 5),
        (12, "pink", 4),
        (16, "glass", 0),  # Elixir bottle
        (20, "moss", 5),
        (23, "yellow", 4),
    )
    for bx, rmp, h_len in bundles:
        cv.vline(bx, 7, 8, rc("straw", 4))
        if rmp == "glass":
            cv.rect(bx - 1, 9, bx + 1, 13, rc("teal", 4))
            cv.px(bx - 1, 9, rc("white", 6))
            cv.px(bx, 8, rc("cedar", 5))
        else:
            for dy in range(h_len):
                spread = 1 if dy >= 2 else 0
                cv.hline(bx - spread, bx + spread, 9 + dy, rc(rmp, 5 - (dy % 2)))
            cv.px(bx, 9 + h_len, rc(rmp, 3))
    return [cv]


def in_mutagen_specimen_jar() -> list[Canvas]:
    """7. bd-v7-in-mutagen-specimen-jar (1x2, 8f) — 발광 변이 표본 유리관."""
    base = Canvas(16, 32)
    draw_ground_shadow(base, 7.5, 29.0, 6.0, 2.2)
    # Heavy riveted brass & iron cylinder base (x=2..13, y=23..29)
    fill_stone_top(base, 2, 23, 13, 25, ramp="yellow", base=4)
    base.rect(2, 25, 13, 28, rc("cha", 3))
    base.hline(2, 13, 28, rc("kuro", 0))
    for rx in (4, 7, 11):
        base.px(rx, 26, rc("yellow", 5))
    # Thick glass cylinder walls (x=3..12, y=8..23)
    base.rect(3, 8, 12, 23, rc("teal", 2))
    base.vline(3, 8, 23, rc("teal", 0))
    base.vline(12, 8, 23, rc("teal", 0))
    base.rect(5, 8, 10, 22, rc("teal", 4))
    # 3/4 brass dome cap & pressure gauge on top (x=2..13, y=3..8)
    base.ellipse(7.5, 6.0, 5.5, 2.5, rc("yellow", 4))
    base.ellipse(7.5, 5.2, 4.2, 1.6, rc("yellow", 5))
    base.rect(7, 2, 8, 4, rc("steel", 5))
    base.px(7, 2, rc("white", 6))

    frames: list[Canvas] = []
    for f in range(8):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / 8.0)
        sy = 15 + int(round(math.sin(phase) * 1.2))
        # Bioluminescent core glow
        cv.rect(6, 9, 9, 21, rc("green", 4 if f % 2 == 0 else 5))
        # Curled pale-pink arcane homunculus/eye specimen bobbing in fluid
        cv.rect(6, sy - 2, 9, sy + 1, rc("pink", 4))
        cv.px(6, sy - 2, rc("pink", 5))
        cv.px(7, sy - 1, rc("yellow", 5))  # Glowing eye
        cv.px(8, sy + 2, rc("pink", 3))
        cv.px(7, sy + 3, rc("pink", 2))
        # Rising tiny bubbles
        for b_i in range(2):
            by = 21 - ((f * 2 + b_i * 6) % 12)
            bx = 5 if b_i == 0 else 10
            cv.px(bx, by, rc("white", 6))
        # Crisp vertical glass reflection streak on front-left
        cv.vline(4, 9, 21, rc("glass", 6))
        frames.append(cv)
    return frames


def in_mercenary_tactics_map() -> list[Canvas]:
    """8. bd-v7-in-mercenary-tactics-map (3x2, 1f) — 단검 꽂힌 변경 작전 지도 탁자."""
    cv = Canvas(48, 32)
    draw_table_box_34(cv, 2, 6, 45, 19, 29, top_ramp="wood", front_ramp="darkwood", seed=801)
    # Iron corner reinforcements on war table
    for cx0 in (2, 43):
        cv.rect(cx0, 6, cx0 + 2, 8, rc("steel", 4))
        cv.rect(cx0, 17, cx0 + 2, 19, rc("steel", 3))
    # Large unrolled frontier map across tabletop (x=7..40, y=7..18)
    cv.rect(7, 7, 40, 17, rc("cream", 5))
    cv.hline(7, 40, 7, rc("cream", 6))
    cv.hline(7, 40, 18, rc("cream", 3))
    # Map terrain features: winding blue river, inked mountains, red battle markers
    cv.line(12, 8, 20, 13, rc("blue", 4))
    cv.line(20, 13, 28, 16, rc("blue", 3))
    for mx, my in ((15, 10), (17, 9), (25, 10), (27, 11)):
        cv.px(mx, my, rc("soil", 2))
        cv.px(mx + 1, my + 1, rc("soil", 3))
    # Red siege arrows & wooden/gold unit tokens
    cv.line(13, 14, 21, 12, rc("red", 4))
    cv.disc(22, 12, 1.2, rc("red", 4))
    cv.disc(14, 15, 1.2, rc("blue", 4))
    cv.disc(31, 14, 1.2, rc("yellow", 5))
    # Upright steel dagger slammed into right corner of map (x=34..36, y=2..11)
    cv.vline(35, 6, 11, rc("steel", 6))
    cv.vline(36, 7, 10, rc("steel", 3))
    cv.hline(33, 37, 5, rc("yellow", 5))
    cv.vline(35, 2, 4, rc("maple", 3))
    cv.px(35, 2, rc("yellow", 5))
    # Brass compass & wax-sealed scroll on left edge
    cv.disc(5, 14, 1.4, rc("yellow", 4))
    return [cv]


def in_weapon_rack_greatswords() -> list[Canvas]:
    """9. bd-v7-in-weapon-rack-greatswords (2x2, 1f) — 대검·석궁 거치 무기고 선반."""
    cv = Canvas(32, 32)
    draw_ground_shadow(cv, 15.5, 29.0, 13.5, 2.3)
    # Sturdy 3/4 lower oak weapon chest/plinth (x=2..29, y=20..29)
    fill_wood_planks(cv, 2, 20, 29, 24, ramp="cedar", base=5, plank_size=3, seed=901)
    fill_wood_planks(cv, 3, 25, 28, 29, ramp="wood", base=3, plank_size=3, seed=902)
    # Upright A-frame posts & notched top crossbar (y=4..21)
    cv.rect(4, 5, 5, 21, rc("wood", 4))
    cv.rect(26, 5, 27, 21, rc("wood", 3))
    fill_wood_planks(cv, 3, 4, 28, 7, ramp="cedar", base=5, plank_size=3, seed=903)
    # Two gleaming steel greatswords/claymores on left & center (x=9, x=15)
    for sx in (9, 15):
        cv.vline(sx, 8, 22, rc("steel", 6))
        cv.vline(sx + 1, 8, 22, rc("steel", 4))
        cv.hline(sx - 2, sx + 3, 9, rc("yellow", 5))  # Wide crossguard
        cv.vline(sx, 5, 8, rc("maple", 3))
        cv.px(sx, 4, rc("yellow", 5))  # Pommel
    # Mounted heavy crossbow / arbalest on right (x=20..26, y=9..21)
    cv.vline(22, 9, 20, rc("cedar", 4))
    cv.vline(23, 9, 20, rc("wood", 2))
    cv.line(19, 13, 22, 11, rc("steel", 5))
    cv.line(26, 13, 23, 11, rc("steel", 4))
    cv.hline(19, 26, 13, rc("cream", 4))  # Bowstring
    return [cv]


def in_bounty_ledger_counter() -> list[Canvas]:
    """10. bd-v7-in-bounty-ledger-counter (3x2, 1f) — 용병 길드 의뢰 접수 카운터."""
    cv = Canvas(48, 32)
    draw_ground_shadow(cv, 23.5, 29.0, 21.5, 2.4)
    # Wide 3/4 polished oak reception counter top (x=2..45, y=8..17)
    fill_wood_planks(cv, 2, 8, 45, 17, ramp="cedar", base=5, plank_size=3, seed=1001)
    cv.hline(3, 44, 9, rc("cedar", 6))
    # Paneled wood & stone counter front with guild emblem (x=3..44, y=18..29)
    fill_wood_planks(cv, 3, 18, 44, 28, ramp="wood", base=3, plank_size=4, seed=1002)
    for px0 in (6, 19, 32):
        cv.frame(px0, 20, px0 + 9, 26, rc("darkwood", 1))
        cv.rect(px0 + 1, 21, px0 + 8, 25, rc("cedar", 3))
    # Guild golden shield crest on center front panel
    cv.rect(22, 21, 25, 24, rc("yellow", 4))
    cv.px(23, 22, rc("red", 4))
    cv.hline(2, 45, 29, rc("darkwood", 0))
    # Open bounty ledger on countertop (x=14..25, y=10..15)
    cv.rect(14, 10, 25, 15, rc("maple", 2))
    cv.rect(15, 10, 19, 14, rc("cream", 6))
    cv.rect(20, 10, 24, 14, rc("cream", 5))
    cv.hline(16, 18, 12, rc("soil", 3))
    cv.hline(21, 23, 12, rc("red", 4))
    # Brass service bell & gold coin stack on left; tabletop bounty notice board on right
    cv.disc(8, 13, 1.5, rc("yellow", 5))
    cv.vline(11, 12, 14, rc("yellow", 4))
    # Mini notice stand (x=34..42, y=3..14)
    cv.frame(34, 3, 42, 11, rc("wood", 1))
    cv.rect(35, 4, 41, 10, rc("wood", 3))
    cv.rect(36, 5, 38, 8, rc("cream", 6))
    cv.rect(39, 6, 40, 9, rc("cream", 5))
    cv.px(37, 5, rc("red", 4))
    cv.vline(35, 11, 14, rc("wood", 2))
    cv.vline(41, 11, 14, rc("wood", 2))
    return [cv]


def in_witch_hearth_fireplace() -> list[Canvas]:
    """11. bd-v7-in-witch-hearth-fireplace (3x3, 8f) — 마녀의 약탕 가마솥 벽난로."""
    base = Canvas(48, 48)
    draw_ground_shadow(base, 23.5, 45.0, 20.5, 2.5)
    # Upper stone chimney breast (x=11..36, y=2..14)
    fill_ashlar(base, 11, 2, 36, 14, ramp="stone", base=4, course_h=4, block_w=7, seed=1101)
    fill_stone_top(base, 10, 2, 37, 5, ramp="stone", base=5)
    # Prominent 3/4 timber mantelpiece shelf (x=4..43, y=14..20)
    fill_wood_planks(base, 4, 14, 43, 19, ramp="cedar", base=5, plank_size=3, seed=1102)
    base.hline(4, 43, 20, rc("darkwood", 1))
    # Mantel clutter: potion bottles, grimoire &melted candle
    base.rect(8, 10, 10, 14, rc("pink", 4))
    base.px(8, 10, rc("white", 6))
    base.rect(12, 11, 14, 14, rc("teal", 4))
    base.rect(34, 11, 39, 14, rc("maple", 3))
    base.hline(35, 38, 12, rc("cream", 5))
    # Stone fireplace body (x=6..41, y=21..38) + 3/4 flagstone hearth apron (x=4..43, y=37..44)
    fill_ashlar(base, 6, 21, 41, 38, ramp="stone", base=4, course_h=4, block_w=6, seed=1103)
    fill_stone_top(base, 4, 37, 43, 43, ramp="flagstone", base=4)
    base.hline(4, 43, 44, rc("flagstone", 0))
    # Dark arched firebox opening (x=14..33, y=24..38)
    for y in range(24, 39):
        inset = max(0, 4 - (y - 24)) if y < 28 else 0
        base.hline(14 + inset, 33 - inset, y, rc("ink", 0))
    # Iron crane & hanging round witch cauldron (cx=23.5, cy=32)
    base.vline(23, 24, 28, rc("steel", 3))
    base.ellipse(23.5, 32.5, 6.2, 4.5, rc("kuro", 2))
    base.ellipse(23.5, 32.0, 5.2, 3.6, rc("kuro", 3))
    base.ring_ellipse(23.5, 29.0, 5.5, 1.8, 1.0, rc("steel", 4))

    frames: list[Canvas] = []
    for f in range(8):
        cv = base.clone()
        # Roaring hearth flames licking underneath the cauldron (y=36..38)
        for fx, sd in ((19, 11), (23, 23), (28, 37)):
            draw_flame(cv, fx, 38, 4, 5, (f + sd) % 8, 8, style="fire", seed=sd)
        # Re-stamp lower cauldron belly above fire tips
        cv.ellipse(23.5, 33.0, 5.4, 3.2, rc("kuro", 2))
        cv.hline(20, 27, 35, rc("orange", 3 if f % 2 == 0 else 4))  # Warm firelight rim on pot bottom!
        # Bubbling luminous emerald witch brew in cauldron mouth (y=28..30)
        cv.ellipse(23.5, 29.0, 4.4, 1.3, rc("green", 4))
        bx1 = 21 + (f % 5)
        bx2 = 25 - (f % 4)
        cv.px(bx1, 28, rc("foliage", 6))
        cv.px(bx2, 29, rc("yellow", 5))
        # Rising magic violet/emerald steam spark
        sy = 27 - (f % 3)
        cv.px(22 + (f % 3), sy, rc("pink", 4) if f % 2 == 0 else rc("foliage", 6))
        frames.append(cv)
    return frames


def in_velvet_canopy_bed() -> list[Canvas]:
    """12. bd-v7-in-velvet-canopy-bed (2x3, 1f) — 귀족 저택 진홍 캐노피 침대."""
    cv = Canvas(32, 48)
    draw_ground_shadow(cv, 15.5, 45.0, 14.0, 2.6)
    # Lower bed frame & 3/4 quilted crimson-and-gold mattress (x=4..27, y=17..42)
    fill_wood_planks(cv, 4, 38, 27, 43, ramp="wood", base=3, plank_size=3, seed=1201)
    cv.rect(5, 18, 26, 38, rc("red", 3))
    # Plump cream silk pillows & folded white sheet top (y=17..23)
    cv.rect(6, 18, 14, 22, rc("cream", 6))
    cv.rect(17, 18, 25, 22, rc("cream", 6))
    cv.hline(5, 26, 23, rc("cream", 5))
    # Quilted diamond gold brocade pattern on crimson bedspread (y=24..37)
    for y in range(24, 38):
        for x in range(6, 26):
            if (x + y) % 5 == 0:
                cv.px(x, y, rc("yellow", 4))
            elif x < 16:
                cv.px(x, y, rc("red", 4))
    cv.frame(5, 24, 26, 37, rc("yellow", 4))
    # Four carved mahogany canopy posts (x=3..4 & x=27..28)
    for px0 in (3, 27):
        cv.rect(px0, 4, px0 + 1, 44, rc("darkwood", 2))
        cv.vline(px0, 4, 44, rc("wood", 4))
        cv.px(px0, 3, rc("yellow", 5))
    # Tied-back crimson velvet drapes on front & rear posts
    for dx0 in (5, 25):
        cv.rect(dx0, 13, dx0 + 1, 35, rc("maple", 3))
        cv.px(dx0, 25, rc("yellow", 5))
    # Overhead 3/4 tester canopy top plane (x=3..28, y=2..12) + scalloped gold-fringed valance
    cv.rect(3, 2, 28, 10, rc("maple", 3))
    cv.rect(5, 3, 26, 9, rc("red", 4))
    cv.frame(4, 2, 27, 10, rc("yellow", 4))
    cv.disc(15.5, 6.0, 2.0, rc("yellow", 5))  # Noble crest on canopy roof
    for x in range(3, 29):
        cv.px(x, 11, rc("red", 2))
        if x % 2 == 0:
            cv.px(x, 12, rc("yellow", 4))
    return [cv]


def in_grand_chandelier_gold() -> list[Canvas]:
    """13. bd-v7-in-grand-chandelier-gold (3x2, 8f) — 대무도회장 황금 촛불 샹들리에."""
    base = Canvas(48, 32)
    # Subtle warm floor projection / reference shadow ring at very bottom (y=29..30)
    draw_ground_shadow(base, 23.5, 29.5, 10.0, 1.5)
    # Gilded ceiling medallion & central suspension chain (x=21..26, y=1..16)
    base.ellipse(23.5, 2.0, 3.5, 1.2, rc("yellow", 5))
    base.vline(23, 3, 18, rc("yellow", 5))
    base.vline(24, 3, 18, rc("yellow", 3))
    # Upper 3/4 golden tier ring (cx=23.5, cy=11.0, rx=10.5, ry=3.2)
    base.ring_ellipse(23.5, 11.0, 10.5, 3.2, 1.3, rc("yellow", 4))
    # Wide lower 3/4 golden wheel ring (cx=23.5, cy=18.5, rx=18.0, ry=5.2)
    base.ring_ellipse(23.5, 18.5, 18.0, 5.2, 1.6, rc("yellow", 4))
    base.ring_ellipse(23.5, 18.0, 17.6, 4.8, 1.0, rc("yellow", 5))
    # Radial brass spokes & central crystal finial drop (y=19..25)
    base.line(8, 18, 39, 18, rc("yellow", 3))
    base.line(15, 14, 32, 22, rc("yellow", 3))
    base.poly([(22, 20), (25, 20), (23.5, 26)], rc("glass", 5))
    base.px(23, 22, rc("white", 6))
    # Hanging crystal prism festoons around lower wheel
    for cx_p in (8, 13, 18, 29, 34, 39):
        base.vline(cx_p, 21, 23, rc("glass", 5))
        base.px(cx_p, 24, rc("white", 6))

    candle_pts = ((6, 17), (12, 21), (19, 23), (28, 23), (35, 21), (41, 17), (14, 10), (33, 10))
    frames: list[Canvas] = []
    for f in range(8):
        cv = base.clone()
        for idx_c, (cx_c, cy_c) in enumerate(candle_pts):
            cv.hline(cx_c - 1, cx_c + 1, cy_c, rc("yellow", 5))
            cv.vline(cx_c, cy_c - 2, cy_c - 1, rc("cream", 6))
            draw_flame(cv, cx_c, cy_c - 3, 2, 4, (f + idx_c) % 8, 8, style="fire", seed=idx_c * 13)
        # Twinkling crystal prism sparkles rotating around chandelier
        sp_x, sp_y = ((13, 24), (34, 24), (23, 25), (8, 23))[f % 4]
        draw_sparkle(cv, sp_x, sp_y, 2 if f % 2 == 0 else 1, core=rc("white", 6), arm=rc("glass", 6))
        frames.append(cv)
    return frames


def in_banquet_long_table() -> list[Canvas]:
    """14. bd-v7-in-banquet-long-table (4x2, 1f) — 만찬 로스트·와인 장식 긴 식탁."""
    cv = Canvas(64, 32)
    draw_table_box_34(cv, 2, 6, 61, 19, 29, top_ramp="wood", front_ramp="darkwood", seed=1401)
    # Extra center trestle leg for 4-tile span
    cv.rect(31, 24, 32, 29, rc("darkwood", 3))
    # Embroidered white & crimson table runner across entire 3/4 tabletop (x=4..59, y=10..15)
    cv.rect(4, 10, 59, 15, rc("white", 6))
    cv.hline(4, 59, 10, rc("red", 4))
    cv.hline(4, 59, 15, rc("red", 4))
    # Hanging runner ends on left & right drops
    cv.rect(2, 11, 3, 22, rc("red", 3))
    cv.rect(60, 11, 61, 22, rc("red", 2))
    # Centerpiece: golden glazed roast on silver platter (x=26..37, y=9..15)
    cv.ellipse(31.5, 12.5, 5.5, 2.5, rc("steel", 5))
    cv.ellipse(31.5, 11.8, 4.0, 2.0, rc("orange", 4))
    cv.ellipse(31.0, 11.2, 2.5, 1.2, rc("yellow", 5))
    cv.px(35, 11, rc("white", 6))  # Paper frill on roast bone
    # Left & right place settings (silver plates, golden goblets, ruby wine carafes, fruit & bread)
    for px in (9, 18, 44, 53):
        cv.ellipse(px, 16.5, 2.0, 1.1, rc("white", 5))
        cv.ellipse(px, 8.2, 2.0, 1.1, rc("white", 5))
        cv.vline(px + 3, 13, 15, rc("yellow", 5))
        cv.px(px + 3, 13, rc("red", 4))
    # Ruby wine decanter (x=14, y=9..13) & fruit bowl (x=48, y=10..14)
    cv.rect(13, 11, 15, 13, rc("red", 4))
    cv.px(14, 9, rc("glass", 6))
    cv.px(14, 10, rc("red", 3))
    cv.ellipse(48.5, 12.5, 2.8, 1.6, rc("yellow", 4))
    cv.px(47, 11, rc("red", 4))
    cv.px(49, 11, rc("foliage", 5))
    cv.px(48, 12, rc("pink", 3))
    return [cv]


def in_stained_altar_lectern() -> list[Canvas]:
    """15. bd-v7-in-stained-altar-lectern (2x2, 8f) — 성당 성서 강단과 성화 촛대."""
    base = Canvas(32, 32)
    draw_ground_shadow(base, 15.5, 29.2, 14.0, 2.2)
    # Stepped white marble sanctuary dais (x=2..29, y=24..29)
    fill_stone_top(base, 2, 24, 29, 27, ramp="white", base=5)
    base.hline(2, 29, 28, rc("stone", 3))
    base.hline(2, 29, 29, rc("stone", 0))
    # Central marble & gilded lectern pedestal (x=10..21, y=8..26)
    fill_stone_top(base, 9, 8, 22, 15, ramp="yellow", base=4)
    base.rect(11, 16, 20, 25, rc("white", 5))
    # Royal blue & gold sacred antependium cloth hanging down front
    base.rect(12, 15, 19, 24, rc("blue", 4))
    base.frame(12, 15, 19, 24, rc("yellow", 4))
    base.vline(15, 17, 22, rc("yellow", 5))
    base.hline(14, 17, 19, rc("yellow", 5))
    # Open illuminated scripture tome on slanted lectern top (x=10..21, y=9..14)
    base.rect(10, 9, 15, 14, rc("cream", 6))
    base.rect(16, 9, 21, 14, rc("cream", 5))
    base.px(12, 11, rc("red", 4))
    base.px(18, 11, rc("blue", 4))
    base.vline(15, 14, 17, rc("red", 4))  # Ribbon bookmark
    # Twin tall golden altar candlesticks (x=5 & x=26, y=11..25)
    for cx_s in (5, 26):
        base.rect(cx_s - 1, 24, cx_s + 1, 25, rc("yellow", 4))
        base.vline(cx_s, 14, 24, rc("yellow", 5))
        base.hline(cx_s - 1, cx_s + 1, 14, rc("yellow", 5))
        base.vline(cx_s, 11, 13, rc("cream", 6))

    frames: list[Canvas] = []
    for f in range(8):
        cv = base.clone()
        draw_flame(cv, 5, 10, 3, 5, f, 8, style="fire", seed=151)
        draw_flame(cv, 26, 10, 3, 5, (f + 4) % 8, 8, style="fire", seed=152)
        # Soft sacred golden glint on illuminated scripture
        if f in (1, 2, 5, 6):
            draw_sparkle(cv, 13 if f < 4 else 18, 10, 1, core=rc("white", 6), arm=rc("yellow", 5))
        frames.append(cv)
    return frames


def in_pipe_organ_console() -> list[Canvas]:
    """16. bd-v7-in-pipe-organ-console (3x3, 1f) — 고딕 대성당 황동 파이프 오르간."""
    cv = Canvas(48, 48)
    draw_ground_shadow(cv, 23.5, 45.2, 21.0, 2.5)
    # Carved Gothic walnut case body (x=3..44, y=18..43) + 3/4 case top shelf (y=18..24)
    fill_wood_planks(cv, 3, 18, 44, 24, ramp="cedar", base=5, plank_size=3, seed=1601)
    fill_wood_planks(cv, 4, 25, 43, 42, ramp="darkwood", base=3, plank_size=4, seed=1602)
    # Soaring symmetrical brass & silver organ pipe towers (y=2..21)
    pipe_heights = (
        (6, 10), (8, 7), (10, 5), (12, 8), (14, 11),
        (17, 7), (19, 4), (21, 2), (23, 1), (25, 2), (27, 4), (29, 7),
        (32, 11), (34, 8), (36, 5), (38, 7), (40, 10),
    )
    for px0, top_y in pipe_heights:
        is_silver = px0 in (19, 21, 23, 25, 27)
        rmp = "steel" if is_silver else "yellow"
        cv.vline(px0, top_y, 21, rc(rmp, 6 if is_silver else 5))
        cv.vline(px0 + 1, top_y, 21, rc(rmp, 4 if is_silver else 3))
        cv.hline(px0, px0 + 1, 18, rc("kuro", 0))  # Organ pipe mouth slot
        cv.hline(px0, px0 + 1, top_y, rc(rmp, 2))
    # Carved wood Gothic pipe-shade rail across y=13
    cv.hline(5, 42, 13, rc("wood", 4))
    # 3/4 double-manual ivory & ebony keyboard manuals (x=12..35, y=28..34) + sheet music stand
    cv.rect(19, 24, 28, 28, rc("cream", 6))
    cv.vline(23, 24, 28, rc("soil", 3))
    for my in (29, 32):
        cv.rect(12, my, 35, my + 2, rc("white", 6))
        for bx in range(13, 35, 2):
            cv.px(bx, my, rc("kuro", 0))
    # Stop draw-knobs flanking keyboards
    for sy in (29, 31, 33):
        cv.px(10, sy, rc("cream", 6))
        cv.px(37, sy, rc("cream", 6))
    # Organist wooden bench in front (x=14..33, y=38..45)
    fill_wood_planks(cv, 14, 38, 33, 41, ramp="cedar", base=5, plank_size=2, seed=1603)
    cv.rect(15, 42, 16, 45, rc("wood", 3))
    cv.rect(31, 42, 32, 45, rc("wood", 2))
    return [cv]


def in_dungeon_camp_bedrolls() -> list[Canvas]:
    """17. bd-v7-in-dungeon-camp-bedrolls (3x2, 1f) — 미궁 야영 모피 침낭 3인 세트."""
    cv = Canvas(48, 32)
    # 3 angled/side-by-side 3/4 dungeon bedrolls + rucksack & warm camp lantern
    rolls = (
        (4, 15, "midori", "moss"),    # Ranger canvas roll
        (18, 29, "soil", "cedar"),    # Heavy beast-fur pelt roll
        (32, 43, "navy", "maple"),    # Mage quilted roll
    )
    for x0, x1, r_body, r_trim in rolls:
        draw_ground_shadow(cv, (x0 + x1) * 0.5, 27.5, 6.5, 2.2)
        # Rolled fur/wool pillow at top (y=7..11)
        cv.rect(x0 + 1, 7, x1 - 1, 11, rc("cream", 5))
        cv.hline(x0 + 1, x1 - 1, 7, rc("cream", 6))
        # Broad 3/4 sleeping bag top surface (y=11..26) + side thickness
        cv.rect(x0, 11, x1, 26, rc(r_body, 4))
        cv.frame(x0, 11, x1, 26, rc(r_body, 1))
        cv.hline(x0 + 1, x1 - 1, 12, rc(r_trim, 5))
        for y in range(14, 25, 3):
            cv.hline(x0 + 1, x1 - 1, y, rc(r_body, 3))
        cv.vline(x0 + 1, 12, 25, rc(r_body, 5))
        cv.hline(x0, x1, 27, rc(r_body, 0))
    # Explorer rucksack & glowing brass camp lantern between rolls (x=15..17, y=3..8)
    cv.rect(15, 4, 17, 7, rc("yellow", 5))
    cv.px(16, 5, rc("white", 6))
    cv.hline(15, 17, 3, rc("steel", 3))
    cv.ellipse(30.5, 6.0, 2.2, 1.8, rc("cha", 4))
    return [cv]


def in_butcher_prep_block() -> list[Canvas]:
    """18. bd-v7-in-butcher-prep-block (2x2, 1f) — 미궁 식재료 손질 도마·향신료 선반."""
    cv = Canvas(32, 32)
    # Thick end-grain butcher block table (x=2..29, top y=12..20, front/legs y=21..29)
    draw_table_box_34(cv, 2, 12, 29, 20, 29, top_ramp="floorwood", front_ramp="wood", seed=1801)
    # End-grain checkerboard dither on top surface
    for y in range(13, 20):
        for x in range(4, 28):
            if (x // 2 + y // 2) % 2 == 0:
                cv.px(x, y, rc("cedar", 5))
    # Marbled monster-cut prime roast (x=6..14, y=14..18) + steel meat cleaver + chopped greens
    cv.ellipse(10.0, 16.0, 4.0, 2.0, rc("red", 4))
    cv.hline(8, 12, 15, rc("pink", 5))
    cv.px(7, 16, rc("white", 6))  # Marrow bone
    # Embedded steel cleaver (x=16..20, y=11..16)
    cv.rect(16, 12, 19, 15, rc("steel", 6))
    cv.hline(19, 21, 12, rc("wood", 3))
    # Chopped dungeon herbs & garlic on right
    for gx, gy in ((23, 15), (24, 16), (25, 15)):
        cv.px(gx, gy, rc("foliage", 5))
    cv.px(22, 17, rc("white", 6))
    # Rear elevated wooden spice rack (x=4..27, y=3..12)
    cv.vline(5, 4, 12, rc("wood", 3))
    cv.vline(26, 4, 12, rc("wood", 2))
    fill_wood_planks(cv, 4, 3, 27, 6, ramp="cedar", base=5, plank_size=2, seed=1802)
    cv.hline(5, 26, 9, rc("cedar", 4))
    for sx, s_c in ((7, "orange"), (11, "red"), (15, "yellow"), (19, "moss"), (23, "cream")):
        cv.rect(sx, 6, sx + 2, 8, rc(s_c, 4))
        cv.px(sx + 1, 5, rc("wood", 4))
    return [cv]


def in_relic_appraisal_glass() -> list[Canvas]:
    """19. bd-v7-in-relic-appraisal-glass (2x2, 8f) — 대공동 유물 확대경 감정대."""
    base = Canvas(32, 32)
    draw_table_box_34(base, 2, 10, 29, 20, 29, top_ramp="wood", front_ramp="darkwood", seed=1901)
    # Green velvet appraisal mat inlaid into 3/4 tabletop (x=5..26, y=11..19)
    base.rect(5, 11, 26, 19, rc("midori", 3))
    base.frame(5, 11, 26, 19, rc("yellow", 3))
    # Precision brass balance scale on right (x=22..25, y=8..14)
    base.vline(24, 8, 14, rc("yellow", 5))
    base.hline(22, 26, 9, rc("yellow", 4))
    base.px(22, 11, rc("yellow", 5))
    base.px(26, 11, rc("yellow", 5))
    # Articulated brass magnifying arm mounted on left (x=7..18, y=4..13)
    base.rect(6, 11, 8, 13, rc("yellow", 4))
    base.line(7, 11, 10, 5, rc("yellow", 5))
    base.line(10, 5, 14, 7, rc("yellow", 4))
    # Ancient star-compass relic resting on mat at (15, 15)
    base.ellipse(15.0, 15.2, 2.8, 1.8, rc("cha", 4))
    # Brass-rimmed magnifying lens hovering at (15.0, 9.5)
    base.ellipse(15.0, 9.5, 4.2, 3.0, rc("glass", 4))
    base.ring_ellipse(15.0, 9.5, 4.4, 3.2, 1.1, rc("yellow", 5))

    frames: list[Canvas] = []
    for f in range(8):
        cv = base.clone()
        # Ancient relic pulsing with golden/cyan abyssal energy underneath lens
        pulse_hi = f in (1, 2, 3, 5)
        cv.disc(15.0, 15.0, 1.4, rc("glass", 6 if pulse_hi else 4))
        cv.px(15, 15, rc("white", 6) if f % 2 == 0 else rc("yellow", 5))
        # Magnified bright core & sweeping specular glint across lens
        cv.ellipse(15.0, 9.5, 2.8, 1.8, rc("glass", 5 if pulse_hi else 4))
        gx = 13 + (f % 5)
        gy = 8 + ((f // 2) % 3)
        cv.px(gx, gy, rc("white", 6))
        if f in (2, 6):
            draw_sparkle(cv, 13, 8, 2, core=rc("white", 6), arm=rc("glass", 6))
        frames.append(cv)
    return frames


def in_explorer_gear_locker() -> list[Canvas]:
    """20. bd-v7-in-explorer-gear-locker (2x2, 1f) — 곡괭이·로프·방독면 탐굴 장비함."""
    cv = Canvas(32, 32)
    draw_ground_shadow(cv, 15.5, 29.0, 14.0, 2.4)
    # Iron-bound timber expedition trunk & rear gear board (x=2..29, y=5..29)
    fill_wood_planks(cv, 3, 5, 28, 14, ramp="wood", base=4, plank_size=3, seed=2001)
    # Open 3/4 expedition locker compartment (x=2..29, y=14..22 top, y=23..29 front)
    fill_wood_planks(cv, 2, 14, 29, 21, ramp="cedar", base=5, plank_size=3, seed=2002)
    cv.rect(4, 15, 27, 20, rc("darkwood", 1))
    fill_wood_planks(cv, 2, 22, 29, 28, ramp="wood", base=3, plank_size=3, seed=2003)
    for sx in (3, 15, 27):
        cv.vline(sx, 22, 28, rc("steel", 3))
    cv.rect(14, 23, 17, 25, rc("yellow", 5))  # Brass trunk lock
    cv.hline(2, 29, 29, rc("darkwood", 0))
    # Packed delve gear: coiled hemp rope (left), steel pickaxe (center), brass gas-mask respirator (right)
    cv.ellipse(8.5, 17.5, 3.2, 2.2, rc("straw", 4))
    cv.ring_ellipse(8.5, 17.5, 3.0, 2.0, 1.1, rc("straw", 5))
    # Pickaxe leaning across rack
    cv.line(14, 19, 18, 7, rc("cedar", 5))
    cv.line(14, 7, 21, 9, rc("steel", 6))
    cv.px(13, 8, rc("steel", 5))
    # Leather & brass delve respirator mask with glowing cyan lenses (x=21..26, y=14..19)
    cv.ellipse(23.5, 16.8, 2.8, 2.2, rc("cha", 4))
    cv.px(22, 16, rc("glass", 6))
    cv.px(25, 16, rc("glass", 6))
    cv.rect(23, 18, 24, 19, rc("yellow", 4))  # Brass filter canister
    return [cv]


def in_arcane_mirror_wardrobe() -> list[Canvas]:
    """21. bd-v7-in-arcane-mirror-wardrobe (2x3, 8f) — 은빛 수면 거울 옷장."""
    base = Canvas(32, 48)
    draw_ground_shadow(base, 15.5, 45.2, 13.5, 2.4)
    # 3/4 stepped carved walnut armoire crown top plane (x=3..28, y=2..10)
    fill_wood_planks(base, 3, 2, 28, 9, ramp="cedar", base=5, plank_size=3, seed=2101)
    base.hline(4, 27, 3, rc("cedar", 6))
    base.disc(15.5, 5.5, 2.0, rc("glass", 5))  # Silver crest cabochon
    # Main wardrobe body (x=3..28, y=10..44)
    fill_wood_planks(base, 3, 10, 28, 44, ramp="wood", base=3, plank_size=4, vertical=True, seed=2102)
    # Left carved wood door (x=5..12, y=12..38)
    base.frame(5, 12, 12, 38, rc("darkwood", 1))
    base.rect(6, 13, 11, 24, rc("cedar", 4))
    base.rect(6, 26, 11, 37, rc("cedar", 3))
    base.px(11, 25, rc("yellow", 5))
    # Right silver-framed full-length mirror bezel (x=14..26, y=12..38)
    base.frame(13, 11, 26, 38, rc("coolwhite", 4))
    # Lower drawer (x=5..26, y=40..43)
    base.frame(5, 40, 26, 43, rc("darkwood", 1))
    base.px(10, 41, rc("yellow", 5))
    base.px(21, 41, rc("yellow", 5))

    frames: list[Canvas] = []
    mcx, mcy = 19.5, 24.5
    for f in range(8):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / 8.0)
        for y in range(12, 38):
            for x in range(14, 26):
                r = math.hypot(x - mcx, (y - mcy) * 0.65)
                wave = math.sin(r * 1.45 - phase)
                if wave > 0.68:
                    c = rc("white", 6)
                elif wave > 0.15:
                    c = rc("glass", 6)
                elif wave > -0.40:
                    c = rc("glass", 5)
                else:
                    c = rc("coolwhite", 3)
                cv.px(x, y, c)
        frames.append(cv)
    return frames


def in_tavern_barrel_tap() -> list[Canvas]:
    """22. bd-v7-in-tavern-barrel-tap (2x2, 1f) — 참나무 대형 맥주통 생맥주 서버."""
    cv = Canvas(32, 32)
    draw_ground_shadow(cv, 15.5, 29.0, 13.5, 2.4)
    # Heavy timber saddle trestle legs (x=5..26, y=19..28)
    for lx0 in (5, 24):
        cv.rect(lx0, 19, lx0 + 2, 28, rc("darkwood", 3))
        cv.vline(lx0, 19, 28, rc("wood", 4))
    cv.hline(5, 26, 24, rc("wood", 3))
    # Massive 3/4 horizontal coopered oak cask (x=3..28, y=5..22)
    for y in range(5, 23):
        dy = (y - 13.5) / 8.8
        inset = int(round((dy * dy) * 2.5))
        xa, xb = 3 + inset, 28 - inset
        # Top half (y=5..13) is bright sunlit upper stave plane!
        if y == 5 or y == 22:
            tone = 0
        elif y < 10:
            tone = 6 if y in (7, 8) else 5
        elif y < 15:
            tone = 4
        elif y < 19:
            tone = 3
        else:
            tone = 2
        for x in range(xa, xb + 1):
            if x in (xa, xb):
                cv.px(x, y, rc("wood", 0))
            elif x in (7, 12, 19, 24):
                # Riveted iron barrel hoops
                h_tone = 5 if y < 11 else (3 if y < 18 else 1)
                cv.px(x, y, rc("steel", h_tone))
            else:
                stave_seam = (y in (9, 13, 17))
                cv.px(x, y, rc("cedar" if y < 14 else "wood", max(1, tone - (1 if stave_seam else 0))))
    # Top cork bung & front brass spigot tap + frothy ale tankard on drip tray!
    cv.rect(15, 6, 16, 7, rc("wood", 2))
    cv.rect(15, 16, 16, 19, rc("yellow", 5))
    cv.hline(14, 17, 16, rc("yellow", 4))
    # Drip tray & frothy mug below spigot (x=12..19, y=23..29)
    cv.rect(11, 26, 20, 28, rc("wood", 2))
    cv.rect(14, 24, 17, 27, rc("yellow", 4))
    cv.hline(14, 17, 23, rc("white", 6))
    return [cv]


def in_iron_torture_cage() -> list[Canvas]:
    """23. bd-v7-in-iron-torture-cage (1x2, 1f) — 지하 감옥 매달린 철창 우리."""
    cv = Canvas(16, 32)
    # Grounded dungeon floor shadow directly beneath hanging gibbet
    draw_ground_shadow(cv, 7.5, 29.0, 5.5, 2.0)
    # Heavy ceiling suspension chain (x=7..8, y=1..6)
    for y in range(1, 7):
        cv.px(7, y, rc("steel", 5 if y % 2 == 0 else 2))
        cv.px(8, y, rc("kuro", 1 if y % 2 == 0 else 3))
    # 3/4 octagonal wrought-iron top hoop & crossbar crown (x=2..13, y=6..10)
    cv.ellipse(7.5, 8.0, 5.5, 2.2, rc("kuro", 2))
    cv.ring_ellipse(7.5, 8.0, 5.5, 2.2, 1.2, rc("steel", 5))
    # Dark interior & bleached skull/bone remnant on iron pan (y=9..24)
    cv.rect(3, 9, 12, 23, rc("ink", 0))
    cv.rect(6, 19, 9, 21, rc("cream", 5))
    cv.px(6, 20, rc("ink", 0))
    cv.px(8, 20, rc("ink", 0))
    # Iron floor pan (x=2..13, y=22..24)
    cv.ellipse(7.5, 23.2, 5.5, 1.8, rc("steel", 3))
    cv.ring_ellipse(7.5, 23.2, 5.5, 1.8, 1.0, rc("kuro", 0))
    # Vertical & horizontal riveted iron bars in front
    for bx in (2, 5, 8, 10, 13):
        cv.vline(bx, 8, 23, rc("steel", 4 if bx < 9 else 2))
    for by in (13, 18):
        cv.hline(2, 13, by, rc("steel", 3))
        for bx in (2, 5, 8, 10, 13):
            cv.px(bx, by, rc("steel", 6))
    cv.vline(7, 25, 26, rc("steel", 3))  # Bottom iron spike/hook
    return [cv]


def in_magic_circle_rug() -> list[Canvas]:
    """24. bd-v7-in-magic-circle-rug (3x3, 1f) — 서재 바닥 별자리 원형 양탄자 (passable: true)."""
    cv = Canvas(48, 48)
    cx, cy = 23.5, 24.0
    rx, ry = 21.5, 19.5
    # Golden fringe tassels around 3/4 foreshortened perimeter
    for deg in range(0, 360, 8):
        rad = math.radians(deg)
        tx = int(round(cx + math.cos(rad) * (rx + 1.0)))
        ty = int(round(cy + math.sin(rad) * (ry + 1.0)))
        cv.px(tx, ty, rc("yellow", 4 if (deg < 180) else 2))
    # Woven midnight-indigo & crimson wool carpet field with textile grain
    for y in range(2, 46):
        for x in range(1, 47):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d = math.hypot(nx, ny)
            if d > 1.0:
                continue
            weave = hash2d(x, y, 2401) % 3
            if d > 0.93:
                c = rc("navy", 0)
            elif d > 0.84:
                c = rc("maple", 3 + (1 if weave == 0 else 0))
            elif abs(d - 0.82) < 0.035 or abs(d - 0.56) < 0.035 or abs(d - 0.24) < 0.04:
                c = rc("yellow", 5 if (nx + ny) < 0 else 4)
            else:
                c = rc("navy", 2 + (1 if weave == 0 else 0))
            cv.px(x, y, c)
    # Intricate inlaid golden & cyan astrolabe hexagram chords across carpet
    pts_a = []
    pts_b = []
    for k in range(3):
        a1 = math.radians(-90 + k * 120)
        a2 = math.radians(90 + k * 120)
        pts_a.append((int(round(cx + math.cos(a1) * rx * 0.78)), int(round(cy + math.sin(a1) * ry * 0.78))))
        pts_b.append((int(round(cx + math.cos(a2) * rx * 0.78)), int(round(cy + math.sin(a2) * ry * 0.78))))
    for tri in (pts_a, pts_b):
        for i in range(3):
            x0, y0 = tri[i]
            x1, y1 = tri[(i + 1) % 3]
            cv.line(x0, y0, x1, y1, rc("yellow", 4))
    # Cardinal celestial star nodes & center crescent/sunburst
    for kx, ky in ((23, 8), (23, 39), (7, 24), (40, 24)):
        cv.disc(kx, ky, 1.5, rc("glass", 5))
        cv.px(kx, ky, rc("white", 6))
    cv.disc(cx, cy, 2.4, rc("yellow", 5))
    cv.px(23, 24, rc("white", 6))
    return [cv]


INTERIOR_SPECS = [
    {
        "id": "bd-v7-in-floating-candelabra",
        "name": "부유 마법 황금 촛대",
        "description": "바닥의 청록 마법진 위에서 세 갈래 황금 촛대가 공중에 떠올라 흔들리며 따뜻한 촛불을 밝히는 마법사 아틀리에 조명 기물.",
        "width": 1,
        "height": 2,
        "frames": 8,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "atelier", "magic", "candelabra", "candle", "light", "실내", "마법공방", "촛대", "조명"],
        "fn": in_floating_candelabra,
    },
    {
        "id": "bd-v7-in-quill-drafting-desk",
        "name": "깃펜 마법진 제도 책상",
        "description": "펼쳐진 양피지 위에서 마력 깃펜이 스스로 움직이며 발광하는 기하학 마법진 도면을 그리는 학자용 원목 제도 책상.",
        "width": 2,
        "height": 2,
        "frames": 8,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "atelier", "desk", "quill", "spellbook", "study", "실내", "책상", "깃펜", "마법진", "서재"],
        "fn": in_quill_drafting_desk,
    },
    {
        "id": "bd-v7-in-tall-grimoire-shelf",
        "name": "천장 높이 고대 마도서 서가",
        "description": "황동 이동식 사다리와 가죽 장정 마도서·두루마리 보관함이 4단으로 빽빽하게 들어찬 대형 목재 서가.",
        "width": 2,
        "height": 3,
        "frames": 1,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "library", "bookshelf", "grimoire", "atelier", "실내", "서가", "책장", "마도서", "도서관"],
        "fn": in_tall_grimoire_shelf,
    },
    {
        "id": "bd-v7-in-crystal-orrery-globe",
        "name": "회전하는 수정 성좌본의",
        "description": "팔각 원목 좌대 위의 황동 자오선 고리 안에서 푸른 수정 천구와 황금 황도 고리·위성이 공전하는 천문 성좌본의.",
        "width": 2,
        "height": 2,
        "frames": 8,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "observatory", "orrery", "globe", "crystal", "astronomy", "실내", "천문대", "성좌본의", "지구본"],
        "fn": in_crystal_orrery_globe,
    },
    {
        "id": "bd-v7-in-alchemy-retort-rack",
        "name": "끓어오르는 연금 증류기 선반",
        "description": "푸른 알코올 램프 위에서 녹색 시약이 끓어 유리 냉각관을 따라 방울져 모이는 점판암 상판 연금술 증류 실험대.",
        "width": 2,
        "height": 2,
        "frames": 8,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "alchemy", "laboratory", "retort", "potion", "workbench", "실내", "연금술", "실험대", "증류기"],
        "fn": in_alchemy_retort_rack,
    },
    {
        "id": "bd-v7-in-herb-drying-beam",
        "name": "천장 약초·영약병 건조 걸이대",
        "description": "상단 목재 들보에 거꾸로 매단 약초 다발과 영약 유리병 아래 약절구·분류 바구니가 놓인 약방 건조 작업대.",
        "width": 2,
        "height": 2,
        "frames": 1,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "alchemy", "apothecary", "herbs", "rack", "실내", "약초", "약방", "건조대", "연금공방"],
        "fn": in_herb_drying_beam,
    },
    {
        "id": "bd-v7-in-mutagen-specimen-jar",
        "name": "발광 변이 표본 유리관",
        "description": "황동 압력 뚜껑이 달린 두꺼운 유리 원통 속에서 청록 형광 보존액과 기포 사이로 변이 표본이 부유하는 연금 표본관.",
        "width": 1,
        "height": 2,
        "frames": 8,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "alchemy", "specimen", "jar", "laboratory", "bioluminescent", "실내", "표본관", "유리관", "실험실"],
        "fn": in_mutagen_specimen_jar,
    },
    {
        "id": "bd-v7-in-mercenary-tactics-map",
        "name": "단검 꽂힌 변경 작전 지도 탁자",
        "description": "철제 모서리 보강 참나무 탁자 위에 강줄기·산맥·진격 화살표가 그려진 변경 작전 지도가 펼쳐지고 강철 단검이 꽂힌 전술 탁자.",
        "width": 3,
        "height": 2,
        "frames": 1,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "guild", "mercenary", "map", "table", "tactics", "실내", "용병길드", "작전지도", "전술탁자"],
        "fn": in_mercenary_tactics_map,
    },
    {
        "id": "bd-v7-in-weapon-rack-greatswords",
        "name": "대검·석궁 거치 무기고 선반",
        "description": "단단한 원목 받침대 위에 광택 나는 강철 대검 두 자루와 중형 철제 석궁이 정갈하게 거치된 무기고 선반.",
        "width": 2,
        "height": 2,
        "frames": 1,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "armory", "weapon", "rack", "greatsword", "crossbow", "guild", "실내", "무기고", "무기거치대", "대검"],
        "fn": in_weapon_rack_greatswords,
    },
    {
        "id": "bd-v7-in-bounty-ledger-counter",
        "name": "용병 길드 의뢰 접수 카운터",
        "description": "펼쳐진 토벌 의뢰 장부·호출 종·금화 주머니·소형 수배 게시판이 올라간 문장 장식 용병 길드 접수 카운터.",
        "width": 3,
        "height": 2,
        "frames": 1,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "guild", "counter", "reception", "bounty", "ledger", "실내", "용병길드", "카운터", "접수대"],
        "fn": in_bounty_ledger_counter,
    },
    {
        "id": "bd-v7-in-witch-hearth-fireplace",
        "name": "마녀의 약탕 가마솥 벽난로",
        "description": "시약병이 놓인 목재 선반 아래 석조 화구 안에서 장작불이 타오르고 무쇠 가마솥의 초록 약탕이 보글거리는 벽난로.",
        "width": 3,
        "height": 3,
        "frames": 8,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "fireplace", "hearth", "cauldron", "witch", "cottage", "실내", "벽난로", "가마솥", "약탕"],
        "fn": in_witch_hearth_fireplace,
    },
    {
        "id": "bd-v7-in-velvet-canopy-bed",
        "name": "귀족 저택 진홍 캐노피 침대",
        "description": "금박 술 장식 천개와 네 기둥 벨벳 커튼·실크 베개·금사 누빔 침구가 어우러진 귀족 침실용 대형 캐노피 침대.",
        "width": 2,
        "height": 3,
        "frames": 1,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "bedroom", "noble", "canopy", "bed", "velvet", "mansion", "실내", "침대", "캐노피침대", "귀족저택"],
        "fn": in_velvet_canopy_bed,
    },
    {
        "id": "bd-v7-in-grand-chandelier-gold",
        "name": "대무도회장 황금 촛불 샹들리에",
        "description": "이중 황금 림과 커팅 수정 드롭 장식 위로 여덟 개의 밀랍 촛불이 일렁이며 반짝이는 대무도회장 샹들리에.",
        "width": 3,
        "height": 2,
        "frames": 8,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "ballroom", "chandelier", "gold", "crystal", "light", "noble", "실내", "샹들리에", "무도회장", "조명"],
        "fn": in_grand_chandelier_gold,
    },
    {
        "id": "bd-v7-in-banquet-long-table",
        "name": "만찬 로스트·와인 장식 긴 식탁",
        "description": "진홍 자수 테이블 러너 위로 은쟁반 통구이 요리·루비 와인 디캔터·황금 성배·과일 바구니가 차려진 4칸 만찬 식탁.",
        "width": 4,
        "height": 2,
        "frames": 1,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "banquet", "dining", "table", "feast", "ballroom", "noble", "실내", "만찬식탁", "연회장", "식탁"],
        "fn": in_banquet_long_table,
    },
    {
        "id": "bd-v7-in-stained-altar-lectern",
        "name": "성당 성서 강단과 성화 촛대",
        "description": "백대리석 단상 중앙의 채식 성서 강단과 양옆에서 성스러운 촛불이 타오르는 황금 제단 촛대 세트.",
        "width": 2,
        "height": 2,
        "frames": 8,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "cathedral", "sanctuary", "altar", "lectern", "candle", "실내", "성당", "강단", "제단", "성서"],
        "fn": in_stained_altar_lectern,
    },
    {
        "id": "bd-v7-in-pipe-organ-console",
        "name": "고딕 대성당 황동 파이프 오르간",
        "description": "하늘로 솟은 대칭형 황동·은빛 파이프 열과 2단 건반·스톱 노브·연주자 벤치를 갖춘 대성당 파이프 오르간.",
        "width": 3,
        "height": 3,
        "frames": 1,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "cathedral", "organ", "instrument", "gothic", "brass", "실내", "대성당", "파이프오르간", "악기"],
        "fn": in_pipe_organ_console,
    },
    {
        "id": "bd-v7-in-dungeon-camp-bedrolls",
        "name": "미궁 야영 모피 침낭 3인 세트",
        "description": "방수 캔버스·두꺼운 짐승 모피·누빔 모포로 구성된 3인 파티용 야영 침낭과 배낭·야영 등불 세트.",
        "width": 3,
        "height": 2,
        "frames": 1,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "dungeon", "camp", "bedroll", "tent", "sleeping", "실내", "미궁", "야영", "침낭", "캠프"],
        "fn": in_dungeon_camp_bedrolls,
    },
    {
        "id": "bd-v7-in-butcher-prep-block",
        "name": "미궁 식재료 손질 도마·향신료 선반",
        "description": "두툼한 목재 도마 탁자 위에 손질 중인 고기와 식칼·채소가 놓이고 상단 선반에 향신료 유리병이 정렬된 조리 준비대.",
        "width": 2,
        "height": 2,
        "frames": 1,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "kitchen", "cooking", "butcher", "dungeon", "spice", "bistro", "실내", "주방", "도마", "조리대"],
        "fn": in_butcher_prep_block,
    },
    {
        "id": "bd-v7-in-relic-appraisal-glass",
        "name": "대공동 유물 확대경 감정대",
        "description": "초록 벨벳 감정 매트 위 관절형 황동 확대경 아래에서 고대 유물 핵이 맥동하며 빛을 뿜는 탐굴 길드 감정 책상.",
        "width": 2,
        "height": 2,
        "frames": 8,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "explorer", "relic", "appraisal", "magnifier", "desk", "abyss", "실내", "유물감정대", "탐굴", "확대경"],
        "fn": in_relic_appraisal_glass,
    },
    {
        "id": "bd-v7-in-explorer-gear-locker",
        "name": "곡괭이·로프·방독면 탐굴 장비함",
        "description": "철제 보강 원목 궤짝 안에 등반용 삼줄 로프·강철 곡괭이·황동 정화통 방독면이 수납된 심층 탐굴 장비 보관함.",
        "width": 2,
        "height": 2,
        "frames": 1,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "explorer", "locker", "chest", "pickaxe", "rope", "gear", "실내", "탐굴장비", "보관함", "궤짝"],
        "fn": in_explorer_gear_locker,
    },
    {
        "id": "bd-v7-in-arcane-mirror-wardrobe",
        "name": "은빛 수면 거울 옷장",
        "description": "조각 호두나무 옷장 오른편 전신 거울 표면 위로 달빛 은색 수면 파문이 고요히 번져 나가는 마법 거울 옷장.",
        "width": 2,
        "height": 3,
        "frames": 8,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "wardrobe", "mirror", "arcane", "bedroom", "atelier", "실내", "옷장", "전신거울", "마법거울"],
        "fn": in_arcane_mirror_wardrobe,
    },
    {
        "id": "bd-v7-in-tavern-barrel-tap",
        "name": "참나무 대형 맥주통 생맥주 서버",
        "description": "철제 테를 두른 대형 참나무 오크통 받침대와 황동 꼭지 아래 거품 가득한 맥주잔이 놓인 여관 생맥주 서버.",
        "width": 2,
        "height": 2,
        "frames": 1,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "tavern", "inn", "barrel", "cask", "ale", "pub", "실내", "여관", "주점", "맥주통", "오크통"],
        "fn": in_tavern_barrel_tap,
    },
    {
        "id": "bd-v7-in-iron-torture-cage",
        "name": "지하 감옥 매달린 철창 우리",
        "description": "굵은 천장 쇠사슬에 매달린 팔각 연철 창살 우리 안에 백골 흔적이 남아 있는 음산한 지하 감옥 철창.",
        "width": 1,
        "height": 2,
        "frames": 1,
        "fps": 8,
        "passable": False,
        "tags": ["interior", "dungeon", "prison", "cage", "iron", "chains", "실내", "지하감옥", "철창", "감옥"],
        "fn": in_iron_torture_cage,
    },
    {
        "id": "bd-v7-in-magic-circle-rug",
        "name": "서재 바닥 별자리 원형 양탄자",
        "description": "남색과 진홍 양모 직조 위로 황금 술 장식과 육망성·별자리 궤도 문양이 수놓아진 원형 서재 양탄자.",
        "width": 3,
        "height": 3,
        "frames": 1,
        "fps": 8,
        "passable": True,
        "tags": ["interior", "rug", "carpet", "magic", "constellation", "atelier", "floor", "실내", "양탄자", "카펫", "마법진", "서재"],
        "fn": in_magic_circle_rug,
    },
]


def main() -> None:
    contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
    stamps = contract["stamps"]
    if len(stamps) != 32:
        raise AssertionError(f"Expected 32 stamps in modular_contract.json, got {len(stamps)}")

    print("=== Generating 32 Modular Building Facade Stamps ===")
    for s in stamps:
        sid = s["id"]
        if sid not in STAMP_BUILDERS:
            raise KeyError(f"Missing builder for modular stamp: {sid}")
        frames = STAMP_BUILDERS[sid]()
        if len(frames) != s["frames"]:
            raise AssertionError(f"Stamp {sid}: expected {s['frames']} frames, got {len(frames)}")
        # Verify outer corner transparency so stamp layers cleanly on walls/roofs
        if frames[0].get(0, 0)[3] != 0 or frames[0].get(frames[0].w - 1, 0)[3] != 0:
            raise AssertionError(f"Stamp {sid}: top outer corners must be transparent (alpha=0)")
        save_v7_piece(f"bd-v7-stamp-{sid}", frames, s["w"], s["h"], bucket="modular")

    print("\n=== Generating 24 Fantasy Indoor Furniture & Room Props ===")
    if len(INTERIOR_SPECS) != 24:
        raise AssertionError(f"Expected 24 interior specs, got {len(INTERIOR_SPECS)}")

    manifest_items = []
    for spec in INTERIOR_SPECS:
        frames = spec["fn"]()
        if len(frames) != spec["frames"]:
            raise AssertionError(f"Interior {spec['id']}: expected {spec['frames']} frames, got {len(frames)}")
        save_v7_piece(spec["id"], frames, spec["width"], spec["height"], bucket="interiors")
        manifest_items.append(
            {
                "id": spec["id"],
                "name": spec["name"],
                "description": spec["description"],
                "width": spec["width"],
                "height": spec["height"],
                "frames": spec["frames"],
                "fps": spec["fps"],
                "passable": spec["passable"],
                "tags": spec["tags"],
            }
        )

    MANIFEST_OUT.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_OUT.write_text(
        json.dumps({"items": manifest_items}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"\n[w03-done] Saved 32 modular stamps + 24 interiors (56 total) and {MANIFEST_OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
