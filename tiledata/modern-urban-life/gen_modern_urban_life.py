#!/usr/bin/env python3
"""Deterministic pixel-art & 4-frame animation generator for `modern_city`
Urban Greenery & Street-Life Pack (`tiledata/modern-urban-life/`).

Authors 36 sprites (20 base + 16 `-v2`/`-v3` `variantScope: "site"` variants)
locked 100% to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0,
#000000=0px`), with strict `fitsWhereBaseFits` cell-mask lock and compact
4-frame animations (`137` base cells + `81 * 3 = 243` tail cells = `380 <= 420`
tile slots = `+8` rows / `+128`px on 48-col `modern-city-chipset.png`).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.primitives import (  # noqa: E402
    MaterialCanvas,
    PaletteRamps,
    h32,
    rnd,
    tex_brick,
    tex_cluster,
    tex_plank,
)

T = 16
PAL_REL = "harness/object-gen-v2/palettes/fable-city.json"
PAL_PATH = ROOT / PAL_REL
RAMPS = PaletteRamps.from_json(PAL_PATH)
ALLOWED_RGB = load_palette(PAL_PATH)


def new_canvas(tw: int, th: int, seed: int = 0) -> MaterialCanvas:
    return MaterialCanvas(tw * T, th * T, RAMPS, ox=(seed * 37) % 97, oy=(seed * 53) % 89)


def filled_cells(im: Image.Image) -> set[tuple[int, int]]:
    arr = np.asarray(im)
    tw, th = im.width // T, im.height // T
    out: set[tuple[int, int]] = set()
    for ry in range(th):
        for rx in range(tw):
            if int(arr[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T, 3].max()) > 0:
                out.add((rx, ry))
    return out


def soft_outline(c: MaterialCanvas) -> None:
    """Apply material-tinted sel-out while keeping step >= 1 so OKLab L stays rich and non-black."""
    snap = [row[:] for row in c.m_grid]
    for y in range(c.h):
        for x in range(c.w):
            if snap[y][x] < 0:
                continue
            edge = (
                x == 0
                or y == 0
                or x == c.w - 1
                or y == c.h - 1
                or snap[y - 1][x] < 0
                or snap[y + 1][x] < 0
                or snap[y][x - 1] < 0
                or snap[y][x + 1] < 0
            )
            if edge:
                g = c.get(x, y)
                if g is not None:
                    mat, tone = g
                    n = c.ramp_len(mat)
                    floor_t = 1 if n >= 6 else 0
                    c.P(x, y, mat, min(tone, floor_t + (1 if y < c.h // 3 and x < c.w // 2 else 0)))


# ═══════════════════════════════════════════════════════════════════════════
# 1. STREET & PARK TREES (2x3 = 32x48px)
# ═══════════════════════════════════════════════════════════════════════════


def _draw_tree_pit(c: MaterialCanvas, style: str, leaf_mat: str, seed: int) -> None:
    # Grounded 3/4 sidewalk tree pit / planter collar at y=36..46 (occupies (0,2) and (1,2))
    if style == "grate":
        c.box3(4, 38, 24, 5, 3, "pavement", tt=4, ft=2, seed=seed)
        c.R(6, 39, 20, 3, "steel", 2)
        for gx in range(7, 25, 3):
            c.P(gx, 39, "kuro", 1)
            c.P(gx, 41, "kuro", 1)
        c.HL(6, 40, 20, "steel", 4)
    elif style == "brick_pit":
        c.box3(3, 37, 26, 5, 4, "brick", tt=5, ft=3, seed=seed + 5)
        c.F(6, 38, 20, 3, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "soil", 2, s=seed + 9, scale=2))
        for lx, ly, lt in ((7, 39, 4), (21, 38, 5), (23, 40, 3), (9, 40, 5)):
            c.P(lx, ly, leaf_mat, lt)
    elif style == "curb_stone":
        c.box3(4, 37, 24, 5, 4, "concrete", tt=5, ft=3, seed=seed + 11)
        c.F(6, 38, 20, 3, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "soil", 2, s=seed + 3, scale=2))
        c.R(7, 39, 4, 2, "lawn", 3)
        c.R(20, 38, 4, 2, "lawn", 4)
        c.P(10, 40, leaf_mat, 4)
        c.P(21, 40, leaf_mat, 5)
    elif style == "wood_collar":
        c.box3(3, 36, 26, 5, 5, "cedar", tt=5, ft=3, seed=seed + 17)
        c.F(4, 41, 24, 4, lambda wx, wy, lx, ly: tex_plank(wx, wy, "cedar", 3, pitch=2, s=seed))
        c.R(7, 37, 18, 3, "soil", 2)
        c.P(9, 38, "lawn", 4)
        c.P(21, 38, "lawn", 3)
    else:  # park_moss
        c.ell(16, 41, 13, 5, lambda x, y, dx, dy, d: tex_cluster(x, y, "lawn", 3 if dy < 0 else 2, s=seed, scale=2))
        c.box3(5, 39, 6, 3, 2, "stone", tt=4, ft=2, seed=seed + 2)
        c.box3(21, 39, 6, 3, 2, "stone", tt=4, ft=2, seed=seed + 4)
        c.P(9, 38, "yellow", 5)
        c.P(20, 37, "white", 5)


def _draw_trunk(c: MaterialCanvas, bark_mat: str, lean: int, seed: int) -> None:
    # Sculpted trunk from y=20..40 with root flare & lower branches
    for y in range(21, 41):
        t_prog = (y - 21) / 19.0
        cx = 15.5 + lean * (1.0 - t_prog) * 1.4
        hw = 2.0 + (1.6 if y >= 37 else 0.7 if y >= 33 else 0.0)
        x0 = int(round(cx - hw))
        x1 = int(round(cx + hw))
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            tone = 5 if rel < 0.32 else 4 if rel < 0.65 else 2
            if (y + x + seed) % 5 == 0 and 0.2 < rel < 0.8:
                tone = max(1, tone - 1)
            c.P(x, y, bark_mat, tone)
    # Left & right supporting boughs into canopy
    c.line(15 + lean, 25, 10, 19, bark_mat, 4)
    c.line(16 + lean, 25, 22, 19, bark_mat, 2)
    c.line(14 + lean, 26, 9, 20, bark_mat, 3)


def draw_tree_ginkgo(variant: int, frame: int) -> Image.Image:
    c = new_canvas(2, 3, seed=100 + variant * 13)
    styles = {1: "grate", 2: "brick_pit", 3: "curb_stone"}
    _draw_tree_pit(c, styles[variant], "yellow", 10 + variant)
    lean = 0 if variant == 1 else (-1 if variant == 2 else 1)
    _draw_trunk(c, "wood", lean, 20 + variant)

    # Breeze offset on top 3 canopy cells: (0,0), (1,0), (1,1) -> keep (0,1), (0,2), (1,2) rock-steady!
    # Wait: let's apply frame motion strictly inside changingCells {(0,0),(1,0),(1,1)} after base canopy!
    if variant == 1:
        clumps = [
            (16, 15, 11.5), (9, 17, 7.8), (23, 17, 7.8),
            (11, 9, 7.5), (21, 9, 7.5), (16, 7, 7.2),
            (8, 23, 6.2), (23, 23, 6.4), (16, 22, 7.5),
        ]
    elif variant == 2:
        clumps = [
            (14, 15, 11.0), (8, 15, 7.5), (23, 18, 7.8),
            (10, 8, 7.6), (20, 10, 7.4), (15, 7, 6.8),
            (8, 23, 6.5), (22, 24, 6.5), (15, 22, 7.2),
        ]
    else:
        clumps = [
            (16, 14, 11.8), (8, 18, 7.8), (24, 16, 7.6),
            (11, 8, 7.4), (21, 8, 7.6), (16, 6, 7.0),
            (9, 24, 6.5), (23, 23, 6.6), (16, 23, 7.6),
        ]
    c.blob(clumps, "yellow", base=3, s=31 + variant * 7, rim=1)

    # Layer warm amber/orange shaded lower leaf fans & bright golden-cream crown clusters
    for y in range(2, 30):
        for x in range(1, 31):
            g = c.get(x, y)
            if g is None or g[0] != "yellow":
                continue
            mat, tone = g
            # Textured 2-3px ginkgo fan-leaf clusters
            h = h32(x // 2, y // 2, 70 + variant)
            if y >= 21 and tone <= 3 and (h % 3 != 0):
                c.P(x, y, "orange", max(1, min(4, tone + (1 if variant == 3 else 0))))
            elif y <= 11 and x <= 20 and tone >= 4 and (h % 3 == 0):
                c.P(x, y, "yellow", 5)
            elif (x + y * 2 + variant) % 7 == 0 and 4 <= x <= 27 and 4 <= y <= 25 and tone >= 2:
                c.P(x, y, "orange" if y > 16 else "yellow", min(5, tone + 1))

    # Branch peek holes / dark inner bark glimpses under lower canopy
    c.P(14 + lean, 23, "wood", 2)
    c.P(17 + lean, 22, "wood", 1)
    soft_outline(c)

    if frame > 0:
        _animate_tree_canopy(c, frame, primary="yellow", accent="orange", sparkle="cream", variant=variant)
    return c.to_image()


def draw_tree_sakura(variant: int, frame: int) -> Image.Image:
    c = new_canvas(2, 3, seed=200 + variant * 17)
    styles = {1: "curb_stone", 2: "brick_pit", 3: "wood_collar"}
    _draw_tree_pit(c, styles[variant], "pink", 40 + variant)
    lean = 0 if variant == 1 else (1 if variant == 2 else -1)
    _draw_trunk(c, "cha", lean, 50 + variant)
    # Cherry bark horizontal lenticels
    for ly in (27, 31, 35):
        c.HL(14 + (lean if ly < 32 else 0), ly, 3, "kinari", 2)

    if variant == 1:
        clumps = [
            (16, 15, 11.6), (8, 17, 7.8), (24, 17, 7.8),
            (11, 9, 7.5), (21, 9, 7.5), (16, 7, 7.2),
            (8, 23, 6.2), (23, 23, 6.2), (16, 22, 7.2),
        ]
    elif variant == 2:
        clumps = [
            (17, 15, 11.4), (9, 18, 7.8), (24, 15, 7.8),
            (12, 9, 7.4), (22, 8, 7.6), (16, 7, 7.0),
            (8, 23, 6.4), (23, 23, 6.5), (16, 22, 7.4),
        ]
    else:
        clumps = [
            (15, 15, 11.5), (8, 16, 7.9), (23, 18, 7.7),
            (10, 8, 7.6), (20, 9, 7.4), (15, 6, 7.1),
            (9, 24, 6.4), (23, 23, 6.3), (15, 22, 7.5),
        ]
    c.blob(clumps, "pink", base=3, s=61 + variant * 9, rim=1)

    for y in range(2, 30):
        for x in range(1, 31):
            g = c.get(x, y)
            if g is None or g[0] != "pink":
                continue
            _, tone = g
            h = h32(x // 2, y // 2, 90 + variant)
            if y <= 12 and x <= 21 and tone >= 4 and (h % 2 == 0):
                c.P(x, y, "kinari", 5)
            elif tone == 5 and (x + y) % 3 == 0:
                c.P(x, y, "white", 5)
            elif y >= 22 and (h % 4 == 0) and variant == 3:
                # Fresh spring green leaf buds peeking at lower sakura boughs in v3
                c.P(x, y, "foliage", 4)

    c.P(15 + lean, 22, "cha", 2)
    c.P(18 + lean, 23, "cha", 1)
    soft_outline(c)

    if frame > 0:
        _animate_tree_canopy(c, frame, primary="pink", accent="kinari", sparkle="white", variant=variant + 3)
    return c.to_image()


def draw_tree_zelkova(variant: int, frame: int) -> Image.Image:
    c = new_canvas(2, 3, seed=300 + variant * 19)
    styles = {1: "curb_stone", 2: "park_moss", 3: "wood_collar"}
    _draw_tree_pit(c, styles[variant], "foliage", 80 + variant)
    lean = 0 if variant == 1 else (-1 if variant == 2 else 1)
    _draw_trunk(c, "wood", lean, 95 + variant)

    # Wide vase-shaped zelkova canopy
    if variant == 1:
        clumps = [
            (16, 14, 11.8), (7, 15, 7.8), (25, 15, 7.8),
            (10, 8, 7.8), (22, 8, 7.8), (16, 6, 7.2),
            (9, 22, 6.5), (23, 22, 6.5), (16, 21, 7.5),
        ]
    elif variant == 2:
        clumps = [
            (15, 14, 11.5), (7, 14, 7.9), (24, 16, 7.8),
            (10, 7, 7.7), (21, 9, 7.6), (15, 6, 7.0),
            (8, 22, 6.6), (23, 23, 6.4), (16, 21, 7.4),
        ]
    else:
        clumps = [
            (16, 14, 11.8), (8, 16, 7.8), (25, 14, 7.9),
            (11, 8, 7.5), (22, 7, 7.8), (16, 6, 7.3),
            (9, 23, 6.4), (23, 22, 6.6), (16, 22, 7.4),
        ]
    c.blob(clumps, "foliage", base=4, s=111 + variant * 11, rim=1)

    for y in range(2, 29):
        for x in range(1, 31):
            g = c.get(x, y)
            if g is None or g[0] != "foliage":
                continue
            _, tone = g
            h = h32(x // 2, y // 2, 130 + variant)
            if y >= 20 and tone <= 3 and (h % 2 == 0):
                c.P(x, y, "midori", max(1, min(5, tone)))
            elif y <= 11 and tone >= 5 and (h % 3 == 0):
                c.P(x, y, "green", 5 if variant != 2 else 4)
            elif variant == 3 and (h % 6 == 0) and 6 <= y <= 18:
                c.P(x, y, "moss", min(5, tone))

    c.P(14 + lean, 21, "wood", 2)
    c.P(18 + lean, 22, "wood", 1)
    soft_outline(c)

    if frame > 0:
        _animate_tree_canopy(c, frame, primary="foliage", accent="green", sparkle="moss", variant=variant + 6)
    return c.to_image()


def _animate_tree_canopy(
    c: MaterialCanvas,
    frame: int,
    *,
    primary: str,
    accent: str,
    sparkle: str,
    variant: int,
) -> None:
    """Deterministic 4-frame wind sway strictly inside cells (0,0), (1,0), and (1,1)!
    Leaves (0,1), (0,2), (1,2) untouched so changingCells == [[0,0],[1,0],[1,1]] (3 cells)!
    """
    # Phase shift dx in (-1, 0, +1) across frames 1, 2, 3 inside interior of top row y=2..14 & right-mid cell (16..29, 16..28)
    dx = 1 if frame in (1, 2) else 0
    dy_ripple = 0 if frame != 2 else 1
    snap_m = [row[:] for row in c.m_grid]
    snap_t = [row[:] for row in c.t_grid]

    def in_anim_zone(px: int, py: int) -> bool:
        return (0 <= py < 16 and 0 <= px < 32) or (16 <= py < 32 and 16 <= px < 32)

    # Shift internal leaf cluster highlights horizontally to simulate canopy breeze wave without breaking silhouette mask
    for y in range(2, 30):
        for x in range(2, 30):
            if not in_anim_zone(x, y) or snap_m[y][x] < 0:
                continue
            # Keep 1px outer silhouette stable so cell occupancy & crisp border never tear
            if any(snap_m[y + oy][x + ox] < 0 for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                continue
            sx = x - dx
            sy = y - (dy_ripple if (x + variant) % 4 == 0 else 0)
            if in_anim_zone(sx, sy) and snap_m[sy][sx] >= 0:
                c.m_grid[y][x] = snap_m[sy][sx]
                c.t_grid[y][x] = snap_t[sy][sx]

    # Add 3 deterministic fluttering leaf highlights per cell so every changing cell visibly shimmers every frame
    leaf_pts_00 = [((6, 7), (11, 11)), ((7, 7), (12, 10)), ((8, 8), (11, 10))][frame - 1]
    leaf_pts_10 = [((20, 7), (24, 12)), ((21, 7), (25, 11)), ((20, 8), (23, 12))][frame - 1]
    leaf_pts_11 = [((19, 19), (24, 23)), ((20, 19), (25, 22)), ((21, 20), (23, 23))][frame - 1]
    for (ax, ay), (bx, by) in (leaf_pts_00, leaf_pts_10, leaf_pts_11):
        if c.on(ax, ay):
            c.P(ax, ay, sparkle, min(c.ramp_len(sparkle) - 1, 5))
        if c.on(bx, by):
            c.P(bx, by, accent, min(c.ramp_len(accent) - 1, 4))


# ═══════════════════════════════════════════════════════════════════════════
# 2. URBAN PLANTERS & PARK BUSHES
# ═══════════════════════════════════════════════════════════════════════════


def draw_planter_azalea(variant: int, frame: int) -> Image.Image:
    # 2x2 = 32x32px, changingCells = [[0,0],[1,0]]
    c = new_canvas(2, 2, seed=400 + variant * 13)
    # Planter trough at y=18..30 (cells (0,1), (1,1))
    if variant == 1:
        c.box3(2, 18, 28, 4, 8, "concrete", tt=5, ft=3, seed=41)
        for fx in range(6, 27, 5):
            c.VL(fx, 23, 6, "concrete", 2)
    elif variant == 2:
        c.box3(2, 18, 28, 4, 8, "brick", tt=5, ft=3, seed=42)
        c.F(3, 22, 26, 7, lambda wx, wy, lx, ly: tex_brick(wx, wy, "brick", base=4, course=3, blen=6))
    else:
        c.box3(2, 18, 28, 4, 8, "cedar", tt=5, ft=3, seed=43)
        c.F(3, 22, 26, 7, lambda wx, wy, lx, ly: tex_plank(wx, wy, "cedar", 4, pitch=3))
        c.VL(3, 18, 12, "steel", 3)
        c.VL(28, 18, 12, "steel", 2)
    c.R(4, 19, 24, 2, "soil", 2)

    # Lush 3/4 bush mound occupying y=3..20
    clumps = [
        (16, 13, 8.2), (8, 14, 6.8), (24, 14, 6.8),
        (11, 9, 6.0), (21, 9, 6.0), (16, 8, 5.8),
    ]
    c.blob(clumps, "foliage", base=4, s=51 + variant * 5, rim=1)

    # Flower clusters by variant (1: pink/red azalea, 2: blue/teal hydrangea, 3: mixed pink/yellow/white spring)
    blooms_1 = [
        (7, 10, "pink", 5), (8, 11, "pink", 4), (12, 7, "red", 4), (13, 8, "pink", 5),
        (17, 9, "pink", 5), (18, 10, "red", 4), (22, 8, "pink", 5), (23, 9, "pink", 4),
        (10, 14, "pink", 4), (15, 13, "red", 5), (20, 14, "pink", 4), (25, 13, "pink", 3),
    ]
    blooms_2 = [
        (7, 10, "blue", 5), (8, 10, "coolwhite", 5), (8, 11, "blue", 4),
        (13, 8, "teal", 5), (14, 8, "blue", 5), (13, 9, "teal", 4),
        (19, 8, "blue", 5), (20, 9, "coolwhite", 5), (24, 11, "teal", 4),
        (11, 14, "blue", 4), (17, 13, "teal", 5), (22, 14, "blue", 4),
    ]
    blooms_3 = [
        (7, 11, "yellow", 5), (8, 10, "yellow", 4), (12, 8, "pink", 5), (13, 9, "white", 6),
        (17, 7, "yellow", 5), (18, 8, "orange", 4), (22, 9, "pink", 5), (23, 10, "white", 5),
        (10, 14, "pink", 4), (16, 13, "yellow", 5), (21, 14, "white", 5), (25, 12, "pink", 4),
    ]
    bloom_set = blooms_1 if variant == 1 else (blooms_2 if variant == 2 else blooms_3)
    dx = (1 if frame in (1, 2) else 0)
    for bx, by, bmat, bt in bloom_set:
        nx = bx + (dx if by < 15 else 0)
        if c.on(nx, by):
            c.P(nx, by, bmat, bt)

    # Small fluttering butterfly in top row (y < 15) across frames 0..3
    bf_pos_left = [(6, 5), (7, 4), (8, 5), (7, 6)][frame]
    bf_pos_right = [(23, 5), (22, 4), (21, 5), (22, 6)][frame]
    wing_mat = "yellow" if variant != 3 else "white"
    lx, ly = bf_pos_left
    rx, ry = bf_pos_right
    c.P(lx, ly, wing_mat, 5)
    c.P(lx + 1, ly + (frame % 2), "cream", 6)
    c.P(rx, ry, "white" if variant == 1 else "pink", 5)
    c.P(rx - 1, ry + ((frame + 1) % 2), wing_mat, 5)

    soft_outline(c)
    return c.to_image()


def draw_planter_boxwood(variant: int, frame: int) -> Image.Image:
    # 2x1 = 32x16px
    # changingCells: base -> [[0,0],[1,0]], v2 -> [[0,0]], v3 -> [[1,0]] (total 4 animated cells!)
    c = new_canvas(2, 1, seed=450 + variant * 11)
    trough_mat = "concrete" if variant == 1 else ("kuro" if variant == 2 else "stone")
    c.box3(2, 10, 28, 2, 3, trough_mat, tt=5, ft=3, seed=60 + variant)

    if variant == 2:
        # Twin sculpted boxwood domes
        c.blob([(10, 7, 5.4), (7, 8, 4.2), (13, 8, 4.2), (22, 7, 5.4), (19, 8, 4.2), (25, 8, 4.2)], "foliage", base=4, s=72, rim=1)
    else:
        # Crisp architectural clipped hedge block
        c.box3(3, 2, 26, 4, 5, "foliage", tt=5, ft=3, seed=70 + variant)
        c.F(4, 3, 24, 3, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "lawn", 4, s=75 + variant, scale=2))
        c.F(4, 6, 24, 4, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "foliage", 3, s=79 + variant, scale=2))
        if variant == 3:
            for wx in (6, 11, 17, 22, 26):
                c.P(wx, 4, "white", 5)

    if frame > 0:
        # Variant 1 animates both cells; Variant 2 animates left cell (0,0); Variant 3 animates right cell (1,0)
        if variant in (1, 2):
            sx = 5 + frame * 2
            c.P(sx, 3, "green", 5)
            c.P(sx + 1, 4, "foliage", 6)
        if variant in (1, 3):
            rx = 18 + frame * 2
            c.P(rx, 3, "white" if variant == 3 else "green", 5)
            c.P(rx + 1, 4, "foliage", 6)

    soft_outline(c)
    return c.to_image()


# ═══════════════════════════════════════════════════════════════════════════
# 3. ANIMATED PARK WATER & STREET-LIFE FOCAL PROPS
# ═══════════════════════════════════════════════════════════════════════════


def draw_water_fountain(frame: int) -> Image.Image:
    # 3x2 = 48x32px, all 6 cells animated!
    c = new_canvas(3, 2, seed=500)
    # Outer circular stone basin rim
    c.ell(24, 20, 21, 10, lambda x, y, dx, dy, d: ("stone", 5 if dy < -0.2 else 3 if dy < 0.5 else 2))
    c.ell(24, 18, 20, 9, lambda x, y, dx, dy, d: ("concrete", 6 if d > 0.72 and dy < 0 else 4))
    # Deep water surface inside basin
    def water_fn(x: int, y: int, dx: float, dy: float, d: float) -> tuple[str, int]:
        ring = math.sqrt(d) * 7.0 - frame * 0.85
        wave = math.sin(ring * 2.2)
        if wave > 0.68:
            return ("glass", 5)
        if wave < -0.55:
            return ("teal", 2)
        return ("glass", 3 if dy > 0 else 2)

    c.ell(24, 18, 17, 7, water_fn)

    # Central sculpted tier pedestal
    c.cyl3(24, 13, 5, 2, 5, "stone", top_t=5, seed=501)
    c.ell(24, 12, 4, 2, lambda x, y, dx, dy, d: ("glass", 4))

    # 4-Frame arcing fountain jets reaching into top row (0,0), (1,0), (2,0) & splashing into (0,1), (1,1), (2,1)
    top_y = [3, 2, 3, 4][frame]
    # Center vertical plume
    for py in range(top_y, 13):
        mat = "white" if (py + frame) % 2 == 0 else "glass"
        tone = 6 if mat == "white" else 5
        c.P(24, py, mat, tone)
        if py <= top_y + 3:
            c.P(23, py + 1, "glass", 5)
            c.P(25, py + 1, "glass", 5)

    # Left & right parabolic side jets spanning into cells (0,0) and (2,0)!
    for side in (-1, 1):
        for step in range(1, 13):
            t = step / 12.0
            jx = int(round(24 + side * (2 + 13.0 * t)))
            jy = int(round(12 - math.sin(t * math.pi) * (8.5 + (frame % 2) * 0.8) + t * 5.0))
            is_drop = (step + frame) % 3 == 0
            c.P(jx, jy, "white" if is_drop else "glass", 6 if is_drop else 5)
        # Splash droplets in outer cells (0,0),(2,0),(0,1),(2,1)
        sx = 24 + side * (12 + (frame % 3))
        sy_top = 9 + ((frame + (0 if side < 0 else 1)) % 4)
        sy_bot = 17 + ((frame + (1 if side < 0 else 0)) % 3)
        c.P(sx, sy_top, "coolwhite", 5)
        c.P(sx - side, sy_bot, "white", 6)
        c.P(sx, sy_bot + 1, "glass", 5)

    soft_outline(c)
    return c.to_image()


def draw_water_koi_pond(frame: int) -> Image.Image:
    # 3x2 = 48x32px, all 6 cells animated!
    c = new_canvas(3, 2, seed=520)
    # Natural park rockery & mossy bank filling all 6 cells cleanly
    c.ell(24, 17, 22, 13, lambda x, y, dx, dy, d: tex_cluster(x, y, "stone", 4 if dy < 0 else 2, s=521, scale=3))
    # Boulders & moss tufts around rim
    boulders = [
        (7, 8, 5.2, "stone"), (14, 5, 4.5, "flagstone"), (34, 6, 5.0, "stone"),
        (41, 10, 4.8, "flagstone"), (6, 23, 4.8, "stone"), (41, 23, 5.0, "stone"),
        (16, 27, 4.5, "flagstone"), (31, 27, 4.6, "stone"),
    ]
    for bx, by, br, bmat in boulders:
        c.blob([(bx, by, br)], bmat, base=4, s=int(bx * 7 + by), rim=1)
    c.blob([(9, 6, 3.4), (38, 7, 3.5), (8, 25, 3.2), (39, 25, 3.3)], "moss", base=4, s=525, rim=1)

    # Interior pond water with animated shimmer across all 6 cells
    def pond_fn(x: int, y: int, dx: float, dy: float, d: float) -> tuple[str, int]:
        rip = ((x + y * 2 + frame * 3) % 11)
        if rip == 0 and d < 0.78:
            return ("glass", 5)
        if rip == 5 and d < 0.85:
            return ("teal", 3)
        return ("teal", 2 if d < 0.6 else 1)

    c.ell(24, 17, 17, 9.5, pond_fn)

    # Bamboo / stone water spout at top-left cell (0,0) pouring water stream
    c.line(8, 6, 13, 10, "straw", 4)
    c.line(8, 7, 13, 11, "straw", 2)
    c.P(14, 11 + (frame % 2), "white", 6)
    c.P(14, 12, "glass", 5)
    c.P(13 + (frame % 2), 13, "glass", 5)

    # Floating lily pads in top-right (2,0) & bottom-left (0,1) with slight ripple glint
    pads = [(34, 12), (37, 15), (13, 21)]
    for px, py in pads:
        for oy in (-1, 0, 1):
            for ox in (-2, -1, 0, 1, 2):
                if abs(ox) + abs(oy) <= 2:
                    c.P(px + ox, py + oy, "lawn", 4 if oy <= 0 else 2)
    # Pink lotus flower on top-right lily pad
    c.P(34, 11, "pink", 5)
    c.P(35, 11, "kinari", 5 if frame % 2 == 0 else 4)
    c.P(11 + frame, 22, "glass", 5)  # glint in (0,1)
    c.P(36 - frame, 13, "glass", 5)  # glint in (2,0)

    # Two animated swimming koi fish: orange-white koi in middle/left + red-gold koi in middle/right
    koi1_x = [19, 20, 21, 20][frame]
    koi1_y = [15, 14, 15, 16][frame]
    c.HL(koi1_x, koi1_y, 4, "orange", 4)
    c.P(koi1_x + 1, koi1_y, "white", 6)
    c.P(koi1_x - 1, koi1_y + (1 if frame % 2 else 0), "orange", 5)  # tail swish

    koi2_x = [29, 28, 27, 28][frame]
    koi2_y = [20, 21, 20, 19][frame]
    c.HL(koi2_x - 3, koi2_y, 4, "red", 4)
    c.P(koi2_x - 2, koi2_y, "yellow", 5)
    c.P(koi2_x + 1, koi2_y - (1 if frame % 2 else 0), "white", 5)  # tail swish

    soft_outline(c)
    return c.to_image()


def draw_street_cafe_parasol(variant: int, frame: int) -> Image.Image:
    # 2x2 = 32x32px, changingCells = [[0,0],[1,0]] (top canopy row!)
    c = new_canvas(2, 2, seed=600 + variant * 7)
    c.foot_shadow(6, 28, 20, h=2, mat="pavement", t=1)

    # Left & right tucked bistro chairs (y=19..29)
    for cx, side in ((6, -1), (24, 1)):
        c.VL(cx, 19, 10, "kuro", 2)
        c.HL(cx, 24, 4 if side < 0 else 3, "cedar", 4)
        c.VL(cx + (3 if side < 0 else 2), 24, 5, "kuro", 2)

    # Round café table + central pole (y=16..30)
    c.VL(15, 13, 17, "steel", 3)
    c.VL(16, 13, 17, "steel", 1)
    c.HL(12, 29, 8, "kuro", 2)
    c.ell(16, 21, 7, 3.2, lambda x, y, dx, dy, d: ("cream" if variant != 3 else "cedar", 5 if dy < 0.3 else 3))
    # Coffee cup & saucer on table
    c.R(13, 19, 2, 2, "white", 6)
    c.P(18, 20, "orange", 4)

    # Octagonal 3/4 striped parasol canopy in top row y=2..14 (strictly <= 15 for animated flaps!)
    stripe_a, stripe_b = (
        ("green", "cream") if variant == 1 else (("red", "cream") if variant == 2 else ("blue", "white"))
    )
    sway = 1 if frame in (1, 2) else 0
    for y in range(3, 13):
        prog = (y - 3) / 9.0
        hw = int(round(4 + prog * 10.5))
        for x in range(16 - hw, 16 + hw + 1):
            sector = ((x - 16 + sway + 16) // 4) % 2
            mat = stripe_a if sector == 0 else stripe_b
            lit = 5 if (x < 16 and y < 9) else (4 if y < 11 else 3)
            c.P(x, y, mat, min(c.ramp_len(mat) - 1, lit))

    # Scalloped valance flaps at y=13..14 flexing with the breeze!
    flap_phase = frame % 2
    for x in range(3, 30):
        sector = ((x + sway) // 4) % 2
        mat = stripe_a if sector == 0 else stripe_b
        c.P(x, 13, mat, 3)
        if (x + flap_phase) % 3 != 0:
            c.P(x, 14, mat, 2)
    # Finial cap at crown
    c.R(15, 2, 2, 2, "steel", 5)

    soft_outline(c)
    return c.to_image()


def draw_street_led_vending(variant: int, frame: int) -> Image.Image:
    # 1x2 = 16x32px, changingCells = [[0,0]] — Class A >=5px sunlit 3/4 roof deck!
    c = new_canvas(1, 2, seed=630 + variant * 11)
    body_mat = "blue" if variant == 1 else ("red" if variant == 2 else "teal")
    c.foot_shadow(2, 30, 12, h=1, mat="pavement", t=1)
    c.box3(2, 1, 12, 5, 23, body_mat, tt=5, ft=3, seed=631 + variant)
    # Recessed roof vent seam on 3/4 top deck + crisp front bevel & eave shadow
    c.HL(4, 3, 8, body_mat, 4)
    c.HL(3, 5, 10, body_mat, 6 if c.ramp_len(body_mat) > 6 else 5)
    c.HL(3, 6, 10, body_mat, 1)

    # Top marquee LED bar (y=7..8) + backlit drink display window (y=9..15) inside cell (0,0)!
    c.R(3, 7, 10, 2, "kuro", 1)
    led_mat = "coolwhite" if variant == 1 else ("yellow" if variant == 2 else "green")
    for lx in range(4, 12):
        lit = ((lx + frame) % 3) != 0
        c.P(lx, 7, led_mat, 5 if lit else 2)

    c.R(3, 9, 10, 7, "glass", 5 if frame in (1, 2) else 4)
    # Two shelves of miniature colorful beverage cans inside (0,0)
    can_mats = ("red", "yellow", "green", "blue", "orange", "white")
    for sy, row_idx in ((10, 0), (13, 1)):
        c.HL(4, sy + 2, 8, "steel", 4)
        for idx, cx in enumerate(range(4, 12, 2)):
            cm = can_mats[(idx + row_idx * 2 + variant) % len(can_mats)]
            c.R(cx, sy, 1, 2, cm, 5 if ((idx + frame) % 4 == 0) else 4)
    # Animated diagonal LED scan highlight on glass
    scan_x = 4 + frame * 2
    c.P(scan_x, 10, "white", 6)
    c.P(scan_x + 1, 13, "white", 6)

    # Lower cell (0,1) y=16..30: static selection panel, payment reader & pickup slot
    c.R(3, 17, 6, 4, "kuro", 2)
    c.P(4, 18, "green", 5)
    c.P(6, 18, "orange", 5)
    c.R(10, 17, 3, 5, "coolwhite", 4)
    c.P(11, 18, "yellow", 5)
    c.R(4, 23, 8, 4, "kuro", 1)
    c.HL(4, 23, 8, "steel", 4)

    soft_outline(c)
    return c.to_image()


def draw_street_ac_fan(frame: int) -> Image.Image:
    # 1x2 = 16x32px, changingCells = [[0,0]] — Class A >=5px sunlit 3/4 roof deck!
    c = new_canvas(1, 2, seed=660)
    c.foot_shadow(2, 30, 12, h=1, mat="pavement", t=1)
    c.box3(2, 1, 12, 5, 22, "coolwhite", tt=5, ft=3, seed=661)
    # Stamped sheet-metal rib on 3/4 top plane + crisp front bevel & under-lip shadow
    c.HL(4, 3, 8, "steel", 4)
    c.HL(3, 5, 10, "white", 6)
    c.HL(3, 6, 10, "steel", 2)
    # Divider seam between upper fan chamber (0,0) and lower compressor/louver chamber (0,1)
    c.HL(3, 16, 10, "steel", 2)
    # Lower chamber louvers & copper pipe bracket (static!)
    for ly in range(18, 27, 2):
        c.HL(4, ly, 6, "steel", 2)
    c.VL(12, 18, 9, "orange", 3)
    c.R(3, 27, 2, 3, "kuro", 2)
    c.R(11, 27, 2, 3, "kuro", 2)

    # Upper circular fan housing in (0,0): center (7.5, 11.2), radius 3.9
    c.ell(7.5, 11.2, 4.0, 4.0, lambda x, y, dx, dy, d: ("kuro", 1))
    # 4-frame rotating fan impeller blades!
    angles = [0.0, 0.42, 0.84, 1.26]
    a0 = angles[frame]
    for b in range(3):
        ang = a0 + b * (2.0 * math.pi / 3.0)
        for r in (1.1, 2.0, 2.9):
            bx = int(round(7.5 + math.cos(ang) * r))
            by = int(round(11.2 + math.sin(ang) * r))
            c.P(bx, by, "steel", 5 if r < 2.4 else 4)
    c.R(7, 11, 2, 2, "steel", 6)
    # Subtle status LED
    c.P(12, 8, "green" if frame % 2 == 0 else "teal", 5)

    soft_outline(c)
    return c.to_image()


def draw_street_pojang_lantern(frame: int) -> Image.Image:
    # 2x2 = 32x32px, changingCells = [[0,0],[1,0]]
    c = new_canvas(2, 2, seed=680)
    # Left & right timber/steel posts + lower chalkboard & warm pojang crate (y=16..30 static!)
    c.foot_shadow(3, 29, 6, h=2, mat="pavement", t=1)
    c.foot_shadow(23, 29, 6, h=2, mat="pavement", t=1)
    c.post(4, 3, 30, "kuro", w=2, t=3)
    c.post(26, 3, 30, "kuro", w=2, t=3)
    c.box3(3, 26, 5, 2, 3, "concrete", tt=4, ft=2, seed=681)
    c.box3(24, 26, 5, 2, 3, "concrete", tt=4, ft=2, seed=682)
    # A-frame street menu board & stacked warm beverage crate in lower row
    c.box3(9, 19, 8, 2, 9, "cedar", tt=5, ft=3, seed=683)
    c.R(10, 22, 6, 5, "kuro", 2)
    c.HL(11, 23, 4, "cream", 5)
    c.HL(11, 25, 3, "orange", 4)
    c.box3(18, 22, 5, 3, 5, "orange", tt=4, ft=3, seed=684)

    # Overhead festoon wire & glowing paper lanterns in top row y=3..14
    for x in range(5, 27):
        sag = int(round(3.5 + 3.2 * math.sin((x - 5) / 21.0 * math.pi)))
        c.P(x, sag, "kuro", 2)

    lanterns = [
        (8, 7, "red"), (12, 9, "yellow"), (16, 10, "orange"), (20, 9, "red"), (24, 7, "yellow")
    ]
    for idx, (lx, ly, lmat) in enumerate(lanterns):
        bob = 1 if ((idx + frame) % 4 == 1) else 0
        bright = ((idx + frame) % 2) == 0
        yy = ly + bob
        c.HL(lx - 1, yy - 1, 3, "kuro", 2)
        c.R(lx - 1, yy, 3, 3, lmat, 5 if bright else 3)
        c.P(lx, yy + 1, "cream" if bright else lmat, 6 if bright else 4)
        c.P(lx, yy + 3, "yellow", 5 if bright else 3)

    soft_outline(c)
    return c.to_image()


def draw_street_banner_flag(variant: int, frame: int) -> Image.Image:
    # 1x3 = 16x48px, changingCells = [[0,0],[0,1]]
    c = new_canvas(1, 3, seed=700 + variant * 13)
    # Weighted base & lower mast in (0,2) y=32..46 (static!)
    c.foot_shadow(2, 45, 9, h=2, mat="pavement", t=1)
    c.box3(2, 41, 8, 2, 4, "concrete", tt=5, ft=3, seed=701 + variant)
    c.post(4, 3, 42, "steel", w=2, t=4)
    # Top cantilever crossbar
    c.HL(4, 3, 10, "steel", 5)
    c.P(4, 2, "steel", 6)

    main_mat, stripe_mat, emblem_mat = (
        ("teal", "yellow", "white")
        if variant == 1
        else (("pink", "white", "yellow") if variant == 2 else ("navy", "orange", "cream"))
    )
    # Vertical fluttering banner cloth at y=4..29 (strictly inside cells (0,0) and (0,1)!)
    for y in range(4, 30):
        wave = math.sin((y * 0.42) - frame * (math.pi / 2.0))
        dx = int(round(wave * 1.1))
        x0 = 6 + max(0, dx)
        w_cloth = 7 + (1 if wave > 0.35 else 0)
        for i in range(w_cloth):
            px = min(14, x0 + i)
            band = stripe_mat if (y in (6, 7, 25, 26)) else main_mat
            tone = 4 + (1 if wave > 0.25 and i < w_cloth - 1 else (-1 if wave < -0.35 else 0))
            c.P(px, y, band, max(1, min(c.ramp_len(band) - 1, tone)))
        # Festival emblem motif in middle of banner
        if 12 <= y <= 18:
            ex = min(13, x0 + 3)
            c.P(ex, y, emblem_mat, 5)
            if y in (14, 15, 16):
                c.P(max(6, ex - 1), y, emblem_mat, 5)
                c.P(min(14, ex + 1), y, emblem_mat, 4)

    soft_outline(c)
    return c.to_image()


def draw_street_steam_grate(frame: int) -> Image.Image:
    # 2x1 = 32x16px, decal=True ("lower" passable), changingCells = [[0,0],[1,0]]
    c = new_canvas(2, 1, seed=730)
    # Recessed 3/4 sidewalk subway ventilation grate
    c.R(2, 5, 28, 10, "pavement", 3)
    c.HL(2, 5, 28, "concrete", 5)
    c.R(4, 6, 24, 8, "kuro", 1)
    for gx in range(5, 27, 3):
        c.VL(gx, 6, 8, "steel", 3)
    c.HL(4, 10, 24, "steel", 4)

    # 4-frame rising & curling steam wisps across both cells (0,0) and (1,0)
    wisps_left = [
        [(8, 11), (9, 9), (8, 7), (10, 4), (12, 8), (13, 6)],
        [(8, 10), (7, 8), (9, 5), (10, 3), (12, 7), (14, 4)],
        [(9, 11), (8, 8), (7, 6), (9, 3), (13, 8), (12, 5)],
        [(7, 10), (9, 7), (10, 5), (8, 3), (12, 9), (13, 6)],
    ][frame]
    wisps_right = [
        [(19, 11), (20, 8), (19, 5), (23, 10), (24, 7), (23, 4)],
        [(19, 9), (18, 6), (20, 3), (23, 9), (25, 6), (24, 3)],
        [(20, 11), (19, 8), (18, 4), (24, 10), (23, 7), (25, 4)],
        [(18, 10), (20, 7), (19, 4), (22, 9), (24, 6), (23, 3)],
    ][frame]
    for idx, (wx, wy) in enumerate(wisps_left + wisps_right):
        mat = "white" if idx % 2 == 0 else "coolwhite"
        c.P(wx, wy, mat, 5 if wy > 5 else 4)
        if wy >= 5:
            c.P(wx + 1, wy, "coolwhite", 4)

    soft_outline(c)
    return c.to_image()


def draw_street_bus_stop_led(frame: int) -> Image.Image:
    # 1x2 = 16x32px, changingCells = [[0,0]]
    c = new_canvas(1, 2, seed=750)
    c.foot_shadow(3, 30, 10, h=1, mat="pavement", t=1)
    c.box3(3, 2, 10, 2, 26, "kuro", tt=4, ft=2, seed=751)
    # Transit blue header crown in (0,0)
    c.R(4, 4, 8, 3, "blue", 4)
    c.HL(5, 5, 3, "white", 6)
    c.P(10, 5, "yellow" if frame % 2 == 0 else "green", 5)

    # LED BIS Arrival Matrix Screen (y=8..14 in (0,0))
    c.R(4, 8, 8, 7, "ink", 0)
    ticker_x = 5 + (frame % 4)
    c.HL(5, 9, 3, "orange", 5)
    c.P(9 + (frame % 2), 9, "green", 5)
    c.HL(5, 11, 2, "teal", 5)
    c.P(ticker_x, 13, "yellow", 5)
    c.P(min(10, ticker_x + 1), 13, "yellow", 4)

    # Static route diagram & stainless plinth in (0,1) y=16..30
    c.R(4, 17, 8, 8, "coolwhite", 5)
    c.HL(5, 19, 6, "blue", 4)
    c.VL(6, 19, 5, "green", 4)
    c.P(9, 22, "red", 4)
    c.R(3, 27, 10, 3, "steel", 3)

    soft_outline(c)
    return c.to_image()


def draw_street_crosswalk_signal(frame: int) -> Image.Image:
    # 1x2 = 16x32px, changingCells = [[0,0]]
    c = new_canvas(1, 2, seed=770)
    c.foot_shadow(4, 30, 8, h=1, mat="pavement", t=1)
    # Steel pole & yellow pedestrian push-button box in (0,1) (static!)
    c.box3(5, 27, 6, 2, 3, "concrete", tt=4, ft=2, seed=771)
    c.post(7, 14, 28, "steel", w=2, t=4)
    c.R(6, 19, 4, 5, "yellow", 4)
    c.P(7, 21, "blue", 4)

    # Hooded pedestrian signal head in (0,0) y=2..14
    c.box3(4, 2, 8, 2, 11, "kuro", tt=4, ft=2, seed=772)
    # Upper red stop lamp (dim standby) & lower animated walking green figure + countdown bar
    c.R(6, 5, 4, 3, "red", 2)
    c.R(5, 9, 6, 4, "ink", 0)
    walk_x = 7 + (frame % 2)
    c.P(walk_x, 9, "green", 5)
    c.P(walk_x, 10, "green", 5)
    c.P(walk_x - 1, 11, "green", 4 if frame in (0, 2) else 5)
    c.P(walk_x + 1, 11, "lawn", 5 if frame in (1, 3) else 3)
    # Countdown LED ticks on right side of lens
    for ty in range(9, 13 - frame):
        c.P(10, ty, "teal", 5)

    soft_outline(c)
    return c.to_image()


def draw_park_drinking_fountain(frame: int) -> Image.Image:
    # 1x2 = 16x32px, changingCells = [[0,0]]
    c = new_canvas(1, 2, seed=790)
    c.foot_shadow(2, 30, 12, h=1, mat="pavement", t=1)
    # Static stone plinth, stainless column & dog water dish in (0,1)
    c.box3(3, 26, 10, 2, 4, "stone", tt=5, ft=3, seed=791)
    c.R(5, 16, 5, 11, "steel", 4)
    c.VL(5, 16, 11, "steel", 5)
    c.VL(9, 16, 11, "steel", 2)
    c.R(10, 27, 3, 2, "glass", 4)  # pet water bowl

    # Sculpted 3/4 circular basin & sparkling arcing water jet in (0,0) y=5..15
    c.cyl3(7, 10, 5, 2, 4, "steel", top_t=5, seed=792)
    c.ell(7, 10, 4, 1.5, lambda x, y, dx, dy, d: ("glass", 4))
    c.R(10, 8, 2, 2, "steel", 6)  # chrome bubbler nozzle
    # 4-frame parabolic drinking-water stream
    arc_pts = [(9, 6), (8, 6), (7, 7), (6, 8), (5, 10)]
    for idx, (ax, ay) in enumerate(arc_pts):
        sparkle = ((idx + frame) % 2) == 0
        c.P(ax, ay - (1 if (idx == 2 and frame in (1, 2)) else 0), "white" if sparkle else "glass", 6 if sparkle else 5)

    soft_outline(c)
    return c.to_image()


# ═══════════════════════════════════════════════════════════════════════════
# 4. PARK PIGEON BENCH & WALKABLE GROUND DECALS
# ═══════════════════════════════════════════════════════════════════════════


def draw_park_pigeon_bench(frame: int) -> Image.Image:
    # 2x1 = 32x16px, changingCells = [[0,0],[1,0]]
    c = new_canvas(2, 1, seed=810)
    c.foot_shadow(4, 14, 24, h=1, mat="pavement", t=1)
    # Cast-iron bench legs & armrests
    for lx in (5, 26):
        c.VL(lx, 3, 12, "kuro", 2)
        c.VL(lx + 1, 7, 8, "kuro", 3)
    # Warm cedar backrest slats (y=3..7) & seat slats (y=8..11)
    c.F(6, 3, 20, 4, lambda wx, wy, lx, ly: tex_plank(wx, wy, "cedar", 4, pitch=2))
    c.box3(5, 8, 22, 3, 2, "cedar", tt=5, ft=3, seed=811)

    # Scattered bread crumbs at front-left
    c.P(3, 13, "cream", 5)
    c.P(9, 14, "cream", 6)

    # Pigeon 1 (cell (0,0), ground at front-left pecking crumbs: head dips on frames 1 & 3!)
    peck1 = 1 if frame in (1, 3) else 0
    c.R(5, 12, 3, 2, "tile", 5)
    c.P(5, 13, "tile", 3)
    c.P(8, 11 + peck1, "teal", 4)  # iridescent neck
    c.P(9, 11 + peck1, "orange", 4)  # beak

    # Pigeon 2 (cell (1,0), perched on right backrest looking around / bobbing on frames 1 & 2!)
    bob2 = -1 if frame == 2 else 0
    face_dx = -1 if frame in (0, 1) else 1
    c.R(21, 2, 3, 2, "coolwhite", 4)
    c.P(22 + face_dx, 1 - bob2 if bob2 == 0 else 1, "navy", 4)
    c.P(22 + face_dx * 2, 2, "orange", 4)

    soft_outline(c)
    return c.to_image()


def draw_decal_ginkgo_carpet(frame: int) -> Image.Image:
    # 2x2 = 32x32px, decal=True, changingCells = [[0,0],[1,1]]
    c = new_canvas(2, 2, seed=830)
    # Organic drifting autumn ginkgo leaf carpet spanning all 4 cells with natural irregular open perimeter
    clumps = [
        (10, 10, 6.2), (21, 9, 5.6), (15, 15, 7.2),
        (9, 21, 5.8), (22, 21, 6.4), (16, 23, 5.4),
    ]
    c.blob(clumps, "yellow", base=4, s=831, rim=1)

    # Carve organic breezy perimeter & internal paver gaps so sidewalk shows around fallen leaves
    for y in range(32):
        for x in range(32):
            if not c.on(x, y):
                continue
            h = h32(x, y, 835)
            dist = math.hypot((x - 15.5) / 13.0, (y - 16.0) / 13.0)
            if dist > 0.88 and (h % 3 != 0):
                c.P(x, y, None)
                continue
            if (h % 7 == 0):
                c.P(x, y, "orange", 4 if (h % 2 == 0) else 3)
            elif (h % 9 == 0):
                c.P(x, y, "straw", 4)

    # Scattered individual fan-leaves near corners of all 4 cells
    singles = [(5, 5, "yellow"), (25, 6, "orange"), (6, 26, "orange"), (26, 25, "yellow")]
    for sx, sy, sm in singles:
        c.R(sx, sy, 2, 2, sm, 4)
        c.P(sx, sy, sm, 5)

    soft_outline(c)

    # 4-frame leaf rustle STRICTLY in (0,0) and (1,1) -> cells (1,0) and (0,1) remain 100% static!
    if frame > 0:
        p00 = [(8, 8), (10, 9), (9, 11)][frame - 1]
        p11 = [(22, 20), (20, 22), (23, 23)][frame - 1]
        c.P(p00[0], p00[1], "cream", 6)
        c.P(p00[0] + 1, p00[1], "orange", 4)
        c.P(p11[0], p11[1], "cream", 6)
        c.P(p11[0] - 1, p11[1], "orange", 4)

    return c.to_image()


def draw_decal_sakura_puddle(frame: int) -> Image.Image:
    # 2x2 = 32x32px, decal=True, changingCells = [[0,0],[1,0],[0,1],[1,1]] (all 4 cells!)
    c = new_canvas(2, 2, seed=850)
    # Organic rain puddle shape across all 4 cells
    puddle_lobes = [
        (15, 16, 10.5), (9, 11, 6.8), (22, 11, 6.6),
        (10, 22, 6.8), (22, 21, 7.0),
    ]
    c.blob(puddle_lobes, "tile", base=3, s=851, rim=1)

    for y in range(2, 30):
        for x in range(2, 30):
            if not c.on(x, y):
                continue
            # Keep 1px wet pavement rim
            if any(not c.on(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                c.P(x, y, "pavement", 2)
                continue
            # Sky reflection gradient + animated concentric raindrop rings in each quadrant
            d_ring1 = abs(math.hypot(x - 11, y - 12) - (2.0 + frame * 1.3))
            d_ring2 = abs(math.hypot(x - 21, y - 20) - (1.5 + ((frame + 2) % 4) * 1.3))
            if d_ring1 < 0.65 or d_ring2 < 0.65:
                c.P(x, y, "glass", 5)
            else:
                c.P(x, y, "glass", 4 if (x + y) < 31 else 3)

    # Drifting floating sakura petals in all 4 cells
    drift = 1 if frame in (1, 2) else 0
    petals = [(8 + drift, 9), (22, 9 + drift), (9, 22 - drift), (23 - drift, 23), (15 + drift, 15)]
    for px, py in petals:
        c.P(px, py, "pink", 5)
        c.P(px + 1, py, "kinari", 5)

    return c.to_image()


def draw_decal_clover_lawn(frame: int) -> Image.Image:
    # 2x1 = 32x16px, decal=True, changingCells = [[1,0]]
    c = new_canvas(2, 1, seed=870)
    clumps = [
        (9, 8, 5.8), (15, 8, 6.2), (22, 8, 5.8),
        (6, 9, 4.2), (26, 8, 4.2),
    ]
    c.blob(clumps, "lawn", base=3, s=871, rim=1)
    for y in range(1, 15):
        for x in range(2, 30):
            if not c.on(x, y):
                continue
            h = h32(x, y, 873)
            if (h % 5 == 0):
                c.P(x, y, "foliage", 5)
            elif (h % 7 == 0):
                c.P(x, y, "green", 4)

    # Tiny white clover blossoms (left cell static, right cell (1,0) sways across 4 frames!)
    for bx, by in ((7, 7), (12, 10)):
        c.P(bx, by, "white", 6)
        c.P(bx + 1, by, "cream", 5)

    sway = 1 if frame in (1, 2) else 0
    for bx, by in ((19 + sway, 6), (24 - sway, 10)):
        c.P(bx, by, "white", 6)
        c.P(bx, by + 1, "cream", 5)
    # Lucky 4-leaf clover highlight in (1,0)
    lx = 21 + (1 if frame == 2 else 0)
    c.P(lx, 8, "green", 5)
    c.P(lx + 1, 8, "lawn", 5)

    soft_outline(c)
    return c.to_image()


# ═══════════════════════════════════════════════════════════════════════════
# ROSTER DEFINITION (20 BASE + 16 `-v2`/`-v3` VARIANTS = 36 SPRITES)
# ═══════════════════════════════════════════════════════════════════════════

ROSTER: list[dict] = [
    # ── ul_b01 (7 Base Items: Street Trees, Planters & Park Water) ──
    {
        "batch": "ul_b01",
        "id": "mc-ul-tree-ginkgo-golden",
        "nameKo": "도심 황금 은행나무 가로수",
        "w": 2, "h": 3,
        "urbanClass": "tree-sidewalk",
        "brief": "Golden 3/4 autumn ginkgo sidewalk street tree in cast-iron tree grate with 4-frame canopy breeze.",
        "mode": "breeze", "fps": 3.0,
        "changingCells": [[0, 0], [1, 0], [1, 1]],
        "fn": lambda f: draw_tree_ginkgo(1, f),
    },
    {
        "batch": "ul_b01",
        "id": "mc-ul-tree-sakura-avenue",
        "nameKo": "도심 봄 벚꽃 가로수 화단",
        "w": 2, "h": 3,
        "urbanClass": "tree-sidewalk",
        "brief": "Spring 3/4 blooming sakura avenue tree in stone curb flowerbed with 4-frame petal breeze.",
        "mode": "breeze", "fps": 3.2,
        "changingCells": [[0, 0], [1, 0], [1, 1]],
        "fn": lambda f: draw_tree_sakura(1, f),
    },
    {
        "batch": "ul_b01",
        "id": "mc-ul-tree-zelkova-shade",
        "nameKo": "도심 느티나무 녹음 공원수",
        "w": 2, "h": 3,
        "urbanClass": "tree-sidewalk",
        "brief": "Lush 3/4 emerald zelkova shade tree in stone park collar with 4-frame canopy breeze.",
        "mode": "breeze", "fps": 2.8,
        "changingCells": [[0, 0], [1, 0], [1, 1]],
        "fn": lambda f: draw_tree_zelkova(1, f),
    },
    {
        "batch": "ul_b01",
        "id": "mc-ul-planter-azalea-bloom",
        "nameKo": "철쭉·수국 도심 화단 플랜터",
        "w": 2, "h": 2,
        "brief": "Fluted 3/4 concrete urban planter overflowing with pink azalea blooms and 4-frame butterfly breeze.",
        "mode": "breeze", "fps": 3.4,
        "changingCells": [[0, 0], [1, 0]],
        "fn": lambda f: draw_planter_azalea(1, f),
    },
    {
        "batch": "ul_b01",
        "id": "mc-ul-planter-boxwood-hedge",
        "nameKo": "정형 회양목 경계 화분",
        "w": 2, "h": 1,
        "brief": "Clipped 3/4 rectangular boxwood border hedge in concrete trough with subtle leaf-tip shimmer.",
        "mode": "breeze", "fps": 2.6,
        "changingCells": [[0, 0], [1, 0]],
        "fn": lambda f: draw_planter_boxwood(1, f),
    },
    {
        "batch": "ul_b01",
        "id": "mc-ul-water-plaza-fountain",
        "nameKo": "도심 광장 원형 분수대",
        "w": 3, "h": 2,
        "brief": "Sculpted 3/4 circular stone plaza fountain with 4-frame arcing water jets and basin ripples.",
        "mode": "water", "fps": 5.0,
        "changingCells": [[0, 0], [1, 0], [2, 0], [0, 1], [1, 1], [2, 1]],
        "fn": draw_water_fountain,
    },
    {
        "batch": "ul_b01",
        "id": "mc-ul-water-park-koi-pond",
        "nameKo": "도시공원 비단잉어 수경 연못",
        "w": 3, "h": 2,
        "brief": "Naturalistic 3/4 park stone-rimmed koi water pond with bamboo spout, lotus pad, and 4-frame swimming koi.",
        "mode": "water", "fps": 3.6,
        "changingCells": [[0, 0], [1, 0], [2, 0], [0, 1], [1, 1], [2, 1]],
        "fn": draw_water_koi_pond,
    },

    # ── ul_b02 (7 Base Items: Street-Life Focal Props) ──
    {
        "batch": "ul_b02",
        "id": "mc-ul-street-cafe-parasol",
        "nameKo": "노천카페 파라솔 테이블",
        "w": 2, "h": 2,
        "brief": "Sidewalk 3/4 emerald-and-cream striped café parasol table with bistro chairs and 4-frame valance breeze.",
        "mode": "breeze", "fps": 3.0,
        "changingCells": [[0, 0], [1, 0]],
        "fn": lambda f: draw_street_cafe_parasol(1, f),
    },
    {
        "batch": "ul_b02",
        "id": "mc-ul-street-led-vending",
        "nameKo": "네온 음료 자판기",
        "w": 1, "h": 2,
        "brief": "Blue 3/4 urban cold-drink vending machine with 4-frame neon LED marquee chase and lit can display.",
        "mode": "glow", "fps": 4.0,
        "changingCells": [[0, 0]],
        "fn": lambda f: draw_street_led_vending(1, f),
    },
    {
        "batch": "ul_b02",
        "id": "mc-ul-street-ac-fan-unit",
        "nameKo": "상가 외벽 실외기 환풍 유닛",
        "w": 1, "h": 2,
        "brief": "Stacked 3/4 shopfront outdoor HVAC condenser unit with 4-frame rotating fan impeller.",
        "mode": "spin", "fps": 6.0,
        "changingCells": [[0, 0]],
        "fn": draw_street_ac_fan,
    },
    {
        "batch": "ul_b02",
        "id": "mc-ul-street-pojang-lantern",
        "nameKo": "야시장 포장마차 스트링 전구대",
        "w": 2, "h": 2,
        "brief": "Night-market 3/4 festoon lantern frame & menu chalkboard with 4-frame warm string-bulb twinkle.",
        "mode": "glow", "fps": 3.5,
        "changingCells": [[0, 0], [1, 0]],
        "fn": draw_street_pojang_lantern,
    },
    {
        "batch": "ul_b02",
        "id": "mc-ul-street-banner-flag",
        "nameKo": "거리 문화제 배너 깃발",
        "w": 1, "h": 3,
        "brief": "Teal-and-gold 3/4 street cultural festival cantilever flag banner with 4-frame cloth wave.",
        "mode": "breeze", "fps": 4.2,
        "changingCells": [[0, 0], [0, 1]],
        "fn": lambda f: draw_street_banner_flag(1, f),
    },
    {
        "batch": "ul_b02",
        "id": "mc-ul-street-steam-grate",
        "nameKo": "지하철 환기구 수증기 그레이트",
        "w": 2, "h": 1,
        "decal": True,
        "brief": "Walkable 3/4 sidewalk subway ventilation grate decal with 4-frame rising steam wisps.",
        "mode": "steam", "fps": 3.8,
        "changingCells": [[0, 0], [1, 0]],
        "fn": draw_street_steam_grate,
    },
    {
        "batch": "ul_b02",
        "id": "mc-ul-street-bus-stop-led",
        "nameKo": "스마트 버스정류장 도착안내기",
        "w": 1, "h": 2,
        "brief": "Modern 3/4 smart-city bus arrival LED kiosk totem with 4-frame scrolling BIS ticker.",
        "mode": "glow", "fps": 3.5,
        "changingCells": [[0, 0]],
        "fn": draw_street_bus_stop_led,
    },

    # ── ul_b03 (6 Base Items: Street Signals, Park Props & Walkable Decals) ──
    {
        "batch": "ul_b03",
        "id": "mc-ul-street-crosswalk-signal",
        "nameKo": "보행자 횡단보도 LED 신호등",
        "w": 1, "h": 2,
        "brief": "Pedestrian 3/4 crosswalk signal post with tactile button box and 4-frame walking green-man LED.",
        "mode": "glow", "fps": 3.2,
        "changingCells": [[0, 0]],
        "fn": draw_street_crosswalk_signal,
    },
    {
        "batch": "ul_b03",
        "id": "mc-ul-park-drinking-fountain",
        "nameKo": "도시공원 음수대 수전",
        "w": 1, "h": 2,
        "brief": "Stainless 3/4 urban park drinking fountain pedestal with pet bowl and 4-frame sparkling water arc.",
        "mode": "water", "fps": 4.5,
        "changingCells": [[0, 0]],
        "fn": draw_park_drinking_fountain,
    },
    {
        "batch": "ul_b03",
        "id": "mc-ul-park-pigeon-bench",
        "nameKo": "공원 목재 벤치와 비둘기",
        "w": 2, "h": 1,
        "brief": "Warm cedar-slat 3/4 park bench with two animated city pigeons pecking crumbs across 4 frames.",
        "mode": "micro_life", "fps": 3.2,
        "changingCells": [[0, 0], [1, 0]],
        "fn": draw_park_pigeon_bench,
    },
    {
        "batch": "ul_b03",
        "id": "mc-ul-decal-ginkgo-carpet",
        "nameKo": "노란 은행잎 낙엽 카펫",
        "w": 2, "h": 2,
        "decal": True,
        "brief": "Walkable 3/4 golden ginkgo fallen-leaf carpet decal with 4-frame breeze leaf rustle.",
        "mode": "breeze", "fps": 2.8,
        "changingCells": [[0, 0], [1, 1]],
        "fn": draw_decal_ginkgo_carpet,
    },
    {
        "batch": "ul_b03",
        "id": "mc-ul-decal-sakura-puddle",
        "nameKo": "벚꽃잎 빗물 웅덩이",
        "w": 2, "h": 2,
        "decal": True,
        "brief": "Walkable 3/4 rain puddle decal reflecting sky glints and floating sakura petals across 4 frames.",
        "mode": "water", "fps": 3.6,
        "changingCells": [[0, 0], [1, 0], [0, 1], [1, 1]],
        "fn": draw_decal_sakura_puddle,
    },
    {
        "batch": "ul_b03",
        "id": "mc-ul-decal-clover-lawn",
        "nameKo": "네잎클로버 공원 잔디 패치",
        "w": 2, "h": 1,
        "decal": True,
        "brief": "Walkable 3/4 lush park clover lawn patch decal with white clover blooms swaying in 4 frames.",
        "mode": "breeze", "fps": 2.8,
        "changingCells": [[1, 0]],
        "fn": draw_decal_clover_lawn,
    },

    # ── ul_v01 (8 `-v2`/`-v3` Site Variants: Trees & Azalea Planters) ──
    {
        "batch": "ul_v01",
        "id": "mc-ul-tree-ginkgo-golden-v2",
        "variantOf": "mc-ul-tree-ginkgo-golden",
        "variantScope": "site",
        "nameKo": "도심 황금 은행나무 가로수 V2",
        "w": 2, "h": 3,
        "urbanClass": "tree-sidewalk",
        "brief": "Site variant V2 of golden ginkgo street tree in red-brick tree pit with wind-swept twin crown.",
        "mode": "breeze", "fps": 3.3,
        "changingCells": [[0, 0], [1, 0], [1, 1]],
        "fn": lambda f: draw_tree_ginkgo(2, f),
    },
    {
        "batch": "ul_v01",
        "id": "mc-ul-tree-ginkgo-golden-v3",
        "variantOf": "mc-ul-tree-ginkgo-golden",
        "variantScope": "site",
        "nameKo": "도심 황금 은행나무 가로수 V3",
        "w": 2, "h": 3,
        "urbanClass": "tree-sidewalk",
        "brief": "Site variant V3 of golden ginkgo street tree in stone curb pit with deep amber lower foliage.",
        "mode": "breeze", "fps": 2.7,
        "changingCells": [[0, 0], [1, 0], [1, 1]],
        "fn": lambda f: draw_tree_ginkgo(3, f),
    },
    {
        "batch": "ul_v01",
        "id": "mc-ul-tree-sakura-avenue-v2",
        "variantOf": "mc-ul-tree-sakura-avenue",
        "variantScope": "site",
        "nameKo": "도심 봄 벚꽃 가로수 화단 V2",
        "w": 2, "h": 3,
        "urbanClass": "tree-sidewalk",
        "brief": "Site variant V2 of sakura avenue tree in warm brick planter bed with asymmetric blossom boughs.",
        "mode": "breeze", "fps": 3.5,
        "changingCells": [[0, 0], [1, 0], [1, 1]],
        "fn": lambda f: draw_tree_sakura(2, f),
    },
    {
        "batch": "ul_v01",
        "id": "mc-ul-tree-sakura-avenue-v3",
        "variantOf": "mc-ul-tree-sakura-avenue",
        "variantScope": "site",
        "nameKo": "도심 봄 벚꽃 가로수 화단 V3",
        "w": 2, "h": 3,
        "urbanClass": "tree-sidewalk",
        "brief": "Site variant V3 of sakura avenue tree in cedar timber collar with late-spring leaf buds.",
        "mode": "breeze", "fps": 2.9,
        "changingCells": [[0, 0], [1, 0], [1, 1]],
        "fn": lambda f: draw_tree_sakura(3, f),
    },
    {
        "batch": "ul_v01",
        "id": "mc-ul-tree-zelkova-shade-v2",
        "variantOf": "mc-ul-tree-zelkova-shade",
        "variantScope": "site",
        "nameKo": "도심 느티나무 녹음 공원수 V2",
        "w": 2, "h": 3,
        "urbanClass": "tree-sidewalk",
        "brief": "Site variant V2 of zelkova park shade tree over mossy root mound with wildflowers.",
        "mode": "breeze", "fps": 3.1,
        "changingCells": [[0, 0], [1, 0], [1, 1]],
        "fn": lambda f: draw_tree_zelkova(2, f),
    },
    {
        "batch": "ul_v01",
        "id": "mc-ul-tree-zelkova-shade-v3",
        "variantOf": "mc-ul-tree-zelkova-shade",
        "variantScope": "site",
        "nameKo": "도심 느티나무 녹음 공원수 V3",
        "w": 2, "h": 3,
        "urbanClass": "tree-sidewalk",
        "brief": "Site variant V3 of zelkova park shade tree in cedar bench collar with sunlit moss-green crown.",
        "mode": "breeze", "fps": 2.6,
        "changingCells": [[0, 0], [1, 0], [1, 1]],
        "fn": lambda f: draw_tree_zelkova(3, f),
    },
    {
        "batch": "ul_v01",
        "id": "mc-ul-planter-azalea-bloom-v2",
        "variantOf": "mc-ul-planter-azalea-bloom",
        "variantScope": "site",
        "nameKo": "철쭉·수국 도심 화단 플랜터 V2",
        "w": 2, "h": 2,
        "brief": "Site variant V2 in red brick planter overflowing with blue and teal hydrangea flower globes.",
        "mode": "breeze", "fps": 3.1,
        "changingCells": [[0, 0], [1, 0]],
        "fn": lambda f: draw_planter_azalea(2, f),
    },
    {
        "batch": "ul_v01",
        "id": "mc-ul-planter-azalea-bloom-v3",
        "variantOf": "mc-ul-planter-azalea-bloom",
        "variantScope": "site",
        "nameKo": "철쭉·수국 도심 화단 플랜터 V3",
        "w": 2, "h": 2,
        "brief": "Site variant V3 in cedar-and-steel planter with mixed pink, yellow, and white spring blooms.",
        "mode": "breeze", "fps": 3.6,
        "changingCells": [[0, 0], [1, 0]],
        "fn": lambda f: draw_planter_azalea(3, f),
    },

    # ── ul_v02 (8 `-v2`/`-v3` Site Variants: Hedges, Parasols, Vending & Flags) ──
    {
        "batch": "ul_v02",
        "id": "mc-ul-planter-boxwood-hedge-v2",
        "variantOf": "mc-ul-planter-boxwood-hedge",
        "variantScope": "site",
        "nameKo": "정형 회양목 경계 화분 V2",
        "w": 2, "h": 1,
        "brief": "Site variant V2 twin-dome sculpted boxwood topiary in dark steel planter trough.",
        "mode": "breeze", "fps": 2.8,
        "changingCells": [[0, 0]],
        "fn": lambda f: draw_planter_boxwood(2, f),
    },
    {
        "batch": "ul_v02",
        "id": "mc-ul-planter-boxwood-hedge-v3",
        "variantOf": "mc-ul-planter-boxwood-hedge",
        "variantScope": "site",
        "nameKo": "정형 회양목 경계 화분 V3",
        "w": 2, "h": 1,
        "brief": "Site variant V3 clipped boxwood border hedge with tiny white blossom buds in stone trough.",
        "mode": "breeze", "fps": 2.9,
        "changingCells": [[1, 0]],
        "fn": lambda f: draw_planter_boxwood(3, f),
    },
    {
        "batch": "ul_v02",
        "id": "mc-ul-street-cafe-parasol-v2",
        "variantOf": "mc-ul-street-cafe-parasol",
        "variantScope": "site",
        "nameKo": "노천카페 파라솔 테이블 V2",
        "w": 2, "h": 2,
        "brief": "Site variant V2 terracotta-red and cream striped café parasol table with 4-frame breeze.",
        "mode": "breeze", "fps": 3.3,
        "changingCells": [[0, 0], [1, 0]],
        "fn": lambda f: draw_street_cafe_parasol(2, f),
    },
    {
        "batch": "ul_v02",
        "id": "mc-ul-street-cafe-parasol-v3",
        "variantOf": "mc-ul-street-cafe-parasol",
        "variantScope": "site",
        "nameKo": "노천카페 파라솔 테이블 V3",
        "w": 2, "h": 2,
        "brief": "Site variant V3 coastal blue-and-white striped café parasol table with cedar tabletop.",
        "mode": "breeze", "fps": 2.8,
        "changingCells": [[0, 0], [1, 0]],
        "fn": lambda f: draw_street_cafe_parasol(3, f),
    },
    {
        "batch": "ul_v02",
        "id": "mc-ul-street-led-vending-v2",
        "variantOf": "mc-ul-street-led-vending",
        "variantScope": "site",
        "nameKo": "네온 음료 자판기 V2",
        "w": 1, "h": 2,
        "brief": "Site variant V2 crimson hot-and-cold soda/coffee vending machine with warm gold LED chase.",
        "mode": "glow", "fps": 4.2,
        "changingCells": [[0, 0]],
        "fn": lambda f: draw_street_led_vending(2, f),
    },
    {
        "batch": "ul_v02",
        "id": "mc-ul-street-led-vending-v3",
        "variantOf": "mc-ul-street-led-vending",
        "variantScope": "site",
        "nameKo": "네온 음료 자판기 V3",
        "w": 1, "h": 2,
        "brief": "Site variant V3 teal green-tea & sparkling beverage vending machine with emerald LED chase.",
        "mode": "glow", "fps": 3.8,
        "changingCells": [[0, 0]],
        "fn": lambda f: draw_street_led_vending(3, f),
    },
    {
        "batch": "ul_v02",
        "id": "mc-ul-street-banner-flag-v2",
        "variantOf": "mc-ul-street-banner-flag",
        "variantScope": "site",
        "nameKo": "거리 문화제 배너 깃발 V2",
        "w": 1, "h": 3,
        "brief": "Site variant V2 sakura-pink spring festival street banner flag with 4-frame cloth wave.",
        "mode": "breeze", "fps": 4.0,
        "changingCells": [[0, 0], [0, 1]],
        "fn": lambda f: draw_street_banner_flag(2, f),
    },
    {
        "batch": "ul_v02",
        "id": "mc-ul-street-banner-flag-v3",
        "variantOf": "mc-ul-street-banner-flag",
        "variantScope": "site",
        "nameKo": "거리 문화제 배너 깃발 V3",
        "w": 1, "h": 3,
        "brief": "Site variant V3 navy-and-amber night festival street banner flag with 4-frame cloth wave.",
        "mode": "breeze", "fps": 4.4,
        "changingCells": [[0, 0], [0, 1]],
        "fn": lambda f: draw_street_banner_flag(3, f),
    },
]

BATCH_TITLES: dict[str, str] = {
    "ul_b01": "UL_B01 — 도심 가로수·화단 플랜터·공원 수경 본체 (7종)",
    "ul_b02": "UL_B02 — 노천카페·네온 자판기·거리 활력 기물 본체 (7종)",
    "ul_b03": "UL_B03 — 보행 신호·공원 벤치·계절 낙엽/웅덩이 데칼 본체 (6종)",
    "ul_v01": "UL_V01 — 도심 가로수 3수종·화단 플랜터 개체 변형 V2/V3 (8종)",
    "ul_v02": "UL_V02 — 회양목·파라솔·자판기·배너 개체 변형 V2/V3 (8종)",
}


def main() -> None:
    assert len(ROSTER) == 36, f"Expected 36 sprites, got {len(ROSTER)}"
    bases = [r for r in ROSTER if not r.get("variantOf")]
    variants = [r for r in ROSTER if r.get("variantOf")]
    assert len(bases) == 20 and len(variants) == 16, f"bases={len(bases)}, variants={len(variants)}"

    base_occ_by_id: dict[str, set[tuple[int, int]]] = {}
    batches_out: dict[str, dict] = {
        b: {"title": title, "items": []} for b, title in BATCH_TITLES.items()
    }
    anim_entries: dict[str, dict] = {}
    mode_counts: dict[str, int] = {}

    total_base_cells = 0
    total_anim_cells = 0

    for item in ROSTER:
        sid = item["id"]
        bname = item["batch"]
        tw, th = int(item["w"]), int(item["h"])
        pieces_dir = HERE / bname / "pieces"
        pieces_dir.mkdir(parents=True, exist_ok=True)

        frames = [item["fn"](f) for f in range(4)]
        f0 = frames[0]
        assert f0.size == (tw * T, th * T), f"{sid}: bad size {f0.size}"

        occ0 = filled_cells(f0)
        assert len(occ0) == tw * th, f"{sid}: expected full {tw}x{th} occupancy, got {sorted(occ0)}"
        vof = item.get("variantOf")
        if not vof:
            base_occ_by_id[sid] = occ0
        else:
            assert occ0 == base_occ_by_id[vof], f"{sid}: cell mask {occ0} != base {vof} {base_occ_by_id[vof]}"

        # Enforce strict changingCells lock: non-changing cells in f1..f3 match f0 byte-for-byte,
        # and every declared changing cell actually changes!
        changing = [tuple(rc) for rc in item["changingCells"]]
        changing_set = set(changing)
        arr0 = np.asarray(f0)
        fixed_tails: list[Image.Image] = []
        for fi in (1, 2, 3):
            arr_f = np.asarray(frames[fi]).copy()
            for ry in range(th):
                for rx in range(tw):
                    if (rx, ry) not in changing_set:
                        arr_f[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T, :] = arr0[
                            ry * T : (ry + 1) * T, rx * T : (rx + 1) * T, :
                        ]
            im_f = Image.fromarray(arr_f, "RGBA")
            assert filled_cells(im_f) == occ0, f"{sid} f{fi}: occupancy drift vs f0!"
            fixed_tails.append(im_f)

        for rx, ry in changing:
            c0 = arr0[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T]
            diffs = sum(
                1
                for im_f in fixed_tails
                if not np.array_equal(c0, np.asarray(im_f)[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T])
            )
            assert diffs >= 1, f"{sid}: declared changingCell ({rx},{ry}) did not change across f1..f3!"

        # Save base piece & verify craft + locked palette
        base_png = pieces_dir / f"{sid}.png"
        f0.save(base_png)
        rep0 = verify_sprite(base_png, ALLOWED_RGB, forbid_pure_black=True, check_craft=True, urban_class=item.get("urbanClass"))
        assert rep0.ok, f"{sid} verify FAIL: {rep0.errors}"

        # Save tail frames f1..f3 & verify craft + locked palette on every frame
        anim_dir = HERE / "animations" / sid
        anim_dir.mkdir(parents=True, exist_ok=True)
        rel_tails: list[str] = []
        for fi, im_f in enumerate(fixed_tails, start=1):
            fp = anim_dir / f"f{fi}.png"
            im_f.save(fp)
            rep_f = verify_sprite(fp, ALLOWED_RGB, forbid_pure_black=True, check_craft=True, urban_class=item.get("urbanClass"))
            assert rep_f.ok, f"{sid}#f{fi} verify FAIL: {rep_f.errors}"
            rel_tails.append(f"animations/{sid}/f{fi}.png")

        total_base_cells += len(occ0)
        total_anim_cells += len(changing)
        mode = item["mode"]
        mode_counts[mode] = mode_counts.get(mode, 0) + 1
        fps = float(item["fps"])

        anim_entries[sid] = {
            "modes": [mode],
            "fps": fps,
            "frames": 4,
            "tailFrames": rel_tails,
            "changingCells": [[rx, ry] for rx, ry in changing],
            "cellFps": {f"{rx},{ry}": fps for rx, ry in changing},
        }

        cat_entry: dict = {
            "id": sid,
            "nameKo": item["nameKo"],
            "w": tw,
            "h": th,
            "formClass": "C" if item.get("decal") else "A",
            "brief": item["brief"],
        }
        if item.get("decal"):
            cat_entry["decal"] = True
        if item.get("urbanClass"):
            cat_entry["urbanClass"] = item["urbanClass"]
        if vof:
            cat_entry["variantOf"] = vof
            cat_entry["variantScope"] = item.get("variantScope", "site")
        batches_out[bname]["items"].append(cat_entry)

    # Write batch brief.json files for documentation / provenance
    for bname, bobj in batches_out.items():
        brief_p = HERE / bname / "brief.json"
        brief_p.write_text(
            json.dumps(
                {
                    "schema": "oprn-object-gen-v5-batch/1",
                    "chipset": "modern_city",
                    "batch": bname,
                    "title": bobj["title"],
                    "palette": PAL_REL,
                    "items": bobj["items"],
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

    catalog = {
        "code": "MC_UL",
        "slug": "modern_urban_life",
        "nameKo": "현대 도시 녹지·거리 활력 변형 & 4프레임 모션 팩 (36종 — 본체 20종 + 개체 변형 16종)",
        "count": len(ROSTER),
        "baseCount": len(bases),
        "variantCount": len(variants),
        "palette": PAL_REL,
        "batches": batches_out,
    }
    (HERE / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    anim_manifest = {
        "schema": "oprn-modern-urban-life-animations/1",
        "animatedKits": len(anim_entries),
        "baseCells": total_base_cells,
        "changingCells": total_anim_cells,
        "tailTilesNeeded": total_anim_cells * 3,
        "totalNewTileSlots": total_base_cells + total_anim_cells * 3,
        "countsByArchetype": mode_counts,
        "entries": anim_entries,
    }
    (HERE / "animations" / "manifest.json").write_text(
        json.dumps(anim_manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    total_slots = total_base_cells + total_anim_cells * 3
    rows_48 = math.ceil(total_slots / 48)
    print(
        f"[GEN OK] {len(ROSTER)} sprites ({len(bases)} base + {len(variants)} site variants) | "
        f"base_cells={total_base_cells}, animated_cells={total_anim_cells}, tail_cells={total_anim_cells * 3}, "
        f"total_new_slots={total_slots}/420 ({rows_48} rows = +{rows_48 * 16}px)"
    )
    assert total_slots <= 420, f"Slot budget exceeded: {total_slots} > 420"


if __name__ == "__main__":
    main()
