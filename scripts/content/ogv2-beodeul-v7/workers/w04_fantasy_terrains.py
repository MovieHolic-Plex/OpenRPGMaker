#!/usr/bin/env python3
"""Worker W04 — 18 Fantasy Terrain & Animated Liquid Autotile Master Pieces (`beodeul-ogv2-v7`).

Authors 14 static walkable land terrains (`1f`, `64x64`px toroidal seamless) and
4 animated fantasy liquids (`8f @ 8fps`, `64x64`px toroidal seamless per frame),
locked strictly to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, #000000=0`),
and compiles their 62-cell (`46` canonical blob edges `m000..m239` + `16` `4x4` interior `b00..b15`)
autotiles plus `288x240` showcase previews into `tiledata/beodeul-ogv2-v7/terrains/`.
"""
from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path
from typing import Callable

from PIL import Image

WORKERS_DIR = Path(__file__).resolve().parent
if str(WORKERS_DIR) not in sys.path:
    sys.path.insert(0, str(WORKERS_DIR))

from ogv2_craft_v7 import (  # noqa: E402
    BATCH_DIR,
    PALETTE_OBJ,
    ROOT,
    Canvas,
    Color,
    rc,
    save_v7_piece,
)

V2_SCRIPTS = ROOT / "scripts" / "content" / "ogv2-beodeul-v2"
if str(V2_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(V2_SCRIPTS))

import autotile_engine as AT  # noqa: E402
from objectgen_v2.palette import verify_sprite  # noqa: E402

V2_PIECES_DIR = ROOT / "tiledata" / "beodeul-ogv2-v2" / "pieces"
TER_DIR = BATCH_DIR / "terrains"
PIECES_DIR = TER_DIR / "pieces"
FRAMES_DIR = TER_DIR / "frames"
AUTOTILE_DIR = TER_DIR / "autotile"
ASSEMBLED_DIR = TER_DIR / "assembled"
MANIFEST_PATH = TER_DIR / "w04_terrains_manifest.json"

TAU = 2.0 * math.pi
LIQUID_FRAMES = 8
LIQUID_FPS = 8

CANON_EDGES: list[int] = [m for m in AT.CANON if m != 255]
if len(CANON_EDGES) != 46:
    raise RuntimeError(f"Expected 46 canonical edge masks (<255), got {len(CANON_EDGES)}")


# ==============================================================================
# Toroidal 64x64 Seamless Field & Stamp Helpers (Zero 16px Grid Harmonics)
# ==============================================================================


def h32(x: int, y: int, s: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + s * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def _mode64(x: int, y: int, kx: int, ky: int, phase: float) -> float:
    if (kx != 0 and kx % 4 == 0) or (ky != 0 and ky % 4 == 0):
        raise ValueError(f"Forbidden 16px harmonic ({kx}, {ky})")
    return math.sin(TAU * (kx * x + ky * y) / 64.0 + phase)


def _brush_grain(w: int, h: int, seed: int, rx: int = 2, ry: int = 1) -> list[list[float]]:
    raw = [[(h32(x, y, seed) / 2147483647.5) - 1.0 for x in range(w)] for y in range(h)]
    horiz = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            acc = 0.0
            wsum = 0.0
            for dx in range(-rx, rx + 1):
                wt = float(rx + 1 - abs(dx))
                acc += wt * raw[y][(x + dx) % w]
                wsum += wt
            horiz[y][x] = acc / wsum
    out = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            acc = 0.0
            wsum = 0.0
            for dy in range(-ry, ry + 1):
                wt = float(ry + 1 - abs(dy))
                acc += wt * horiz[(y + dy) % h][x]
                wsum += wt
            out[y][x] = acc / wsum
    return out


def _px_wrap(cv: Canvas, x: int, y: int, col: Color) -> None:
    cv.buf[y % cv.h][x % cv.w] = col


def _stamp_wrap(cv: Canvas, cx: int, cy: int, pts: list[tuple[int, int, Color]]) -> None:
    w, h = cv.w, cv.h
    for dx, dy, col in pts:
        cv.buf[(cy + dy) % h][(cx + dx) % w] = col


def _line_wrap(cv: Canvas, x0: int, y0: int, x1: int, y1: int, col: Color, step: int = 1) -> None:
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    idx = 0
    while True:
        if idx % step == 0:
            _px_wrap(cv, x0, y0, col)
        idx += 1
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def _arc_wrap(
    cv: Canvas,
    cx: float,
    cy: float,
    r: float,
    a0: float,
    a1: float,
    col: Color,
    steps: int = 36,
    dotted: bool = False,
) -> None:
    for i in range(steps + 1):
        if dotted and (i % 2 == 1):
            continue
        ang = a0 + (a1 - a0) * (i / max(1, steps))
        px = int(round(cx + math.cos(ang) * r))
        py = int(round(cy + math.sin(ang) * r * 0.82))
        _px_wrap(cv, px, py, col)


def _stamp_ripple_ring(cv: Canvas, cx: int, cy: int, age: int, hi: Color, mid: Color) -> None:
    """8-frame expanding 3/4 elliptical ripple ring (age 0..4 active, 5..7 calm)."""
    if age == 0:
        _stamp_wrap(cv, cx, cy, [(0, 0, hi), (1, 0, mid)])
    elif age == 1:
        _stamp_wrap(cv, cx, cy, [(-1, 0, hi), (1, 0, hi), (0, -1, mid), (0, 1, mid)])
    elif age == 2:
        _stamp_wrap(
            cv,
            cx,
            cy,
            [
                (-2, 0, hi),
                (2, 0, hi),
                (-1, -1, mid),
                (0, -1, hi),
                (1, -1, mid),
                (-1, 1, mid),
                (0, 1, hi),
                (1, 1, mid),
            ],
        )
    elif age == 3:
        _stamp_wrap(
            cv,
            cx,
            cy,
            [
                (-3, 0, mid),
                (3, 0, mid),
                (-2, -1, mid),
                (2, -1, mid),
                (-1, -1, hi),
                (1, -1, hi),
                (-1, 1, hi),
                (1, 1, hi),
            ],
        )
    elif age == 4:
        _stamp_wrap(cv, cx, cy, [(-3, 0, mid), (3, 0, mid), (0, -2, mid), (0, 2, mid)])


# ==============================================================================
# PART A — 14 Static Walkable Land Terrains (1f, 64x64 seamless, low-contrast)
# ==============================================================================


def make_ter_starlight_plaza() -> list[Canvas]:
    """1. bd-v7-ter-starlight-plaza: Cream-alabaster academy flagstones with gold constellation inlays."""
    c_joint = rc("cream", 3)   # L=80.1 soft warm joint
    c_shade = rc("white", 3)   # L=85.1 cool stone shade
    c_body = rc("cream", 4)    # L=87.6 warm cream limestone
    c_ivory = rc("white", 4)   # L=91.0 alabaster stone
    c_bevel = rc("cream", 5)   # L=93.0 sunlit stone bevel
    c_gold = rc("yellow", 4)   # L=86.0 engraved gold trajectory
    c_star = rc("yellow", 5)   # L=93.5 gold star inlay
    c_gleam = rc("cream", 6)   # L=96.4 subtle starlight core

    grain = _brush_grain(64, 64, 7401, rx=3, ry=2)
    cv = Canvas(64, 64)
    for y in range(64):
        for x in range(64):
            sw = (
                0.50 * _mode64(x, y, 1, 2, 0.5)
                + 0.30 * _mode64(x, y, -2, 3, 1.8)
                + 0.20 * _mode64(x, y, 3, 1, 2.4)
            )
            v = 0.54 * sw + 0.46 * grain[y][x]
            if v < -0.34:
                cv.px(x, y, c_shade)
            elif v < 0.08:
                cv.px(x, y, c_body)
            elif v < 0.42:
                cv.px(x, y, c_ivory)
            else:
                cv.px(x, y, c_bevel)

    # Staggered non-16px stone slab courses (heights 11, 10, 11, 11, 10, 11 = 64)
    row_ys = [0, 11, 21, 32, 43, 53]
    for r_i, ry in enumerate(row_ys):
        for x in range(64):
            if (x + r_i * 5) % 11 != 0:
                _px_wrap(cv, x, ry, c_joint)
                _px_wrap(cv, x, ry + 1, c_bevel)
        next_y = row_ys[(r_i + 1) % len(row_ys)]
        h_span = (next_y - ry) % 64
        for j in range(5):
            jx = (j * 13 + r_i * 7 + 4) % 64
            for dy in range(1, h_span):
                if dy != h_span // 2:
                    _px_wrap(cv, jx, ry + dy, c_joint)
                    _px_wrap(cv, jx + 1, ry + dy, c_ivory)

    # Engraved golden astrolabe arcs & constellation lines wrapping smoothly
    _arc_wrap(cv, 32.0, 32.0, 22.0, -0.35, 2.55, c_gold, steps=38, dotted=True)
    _arc_wrap(cv, 32.0, 32.0, 13.5, 2.65, 5.75, c_gold, steps=28, dotted=True)
    constellation_edges = [
        (10, 15, 23, 9),
        (23, 9, 36, 17),
        (36, 17, 51, 13),
        (15, 46, 29, 39),
        (29, 39, 44, 48),
        (44, 48, 57, 41),
        (57, 41, 74, 46),  # wraps to x=10!
    ]
    for x0, y0, x1, y1 in constellation_edges:
        _line_wrap(cv, x0, y0, x1, y1, c_gold, step=2)

    star_nodes = [
        (10, 15),
        (23, 9),
        (36, 17),
        (51, 13),
        (15, 46),
        (29, 39),
        (44, 48),
        (57, 41),
        (32, 26),
    ]
    for sx, sy in star_nodes:
        _stamp_wrap(
            cv,
            sx,
            sy,
            [
                (0, 0, c_gleam),
                (-1, 0, c_star),
                (1, 0, c_star),
                (0, -1, c_star),
                (0, 1, c_gold),
            ],
        )
    return [cv]


def make_ter_archive_checker() -> list[Canvas]:
    """2. bd-v7-ter-archive-checker: Calm diagonal blue-grey & dove-silver marble checker floor."""
    d_joint = rc("kawara", 5)     # L=66.5 subtle blue-slate marble seam
    d_dark0 = rc("coolwhite", 1)  # L=62.9 cool blue-grey marble vein
    d_dark1 = rc("kawara", 5)     # L=66.5 blue-slate marble body
    d_dark2 = rc("tile", 5)       # L=72.0 soft blue-silver marble
    d_lite0 = rc("coolwhite", 2)  # L=74.4 pale silver-blue marble
    d_lite1 = rc("white", 2)      # L=76.5 dove-white marble body
    d_lite2 = rc("ibushi", 6)     # L=79.4 warm alabaster vein

    grain = _brush_grain(64, 64, 7402, rx=3, ry=2)
    cv = Canvas(64, 64)
    # Spacious 45-degree diamond slabs: u = x + y, v = x - y + 128, period = 16 per diamond side (divides 64 cleanly)
    for y in range(64):
        for x in range(64):
            u = (x + y + 5) % 128
            v = (x - y + 133) % 128
            du = u // 16
            dv = v // 16
            ru = u % 16
            rv = v % 16
            parity = (du + dv) & 1
            vein = 0.55 * _mode64(x, y, 2, 1, 0.9) + 0.45 * grain[y][x]

            if ru == 0 or rv == 0:
                cv.px(x, y, d_joint if parity == 0 else d_dark1)
            elif parity == 1:
                if ru == 1 and rv > 1:
                    cv.px(x, y, d_dark2)
                elif vein < -0.34:
                    cv.px(x, y, d_dark0)
                elif vein < 0.22:
                    cv.px(x, y, d_dark1)
                else:
                    cv.px(x, y, d_dark2)
            else:
                if ru == 1 and rv > 1:
                    cv.px(x, y, d_lite2)
                elif vein < -0.26:
                    cv.px(x, y, d_lite0)
                elif vein < 0.28:
                    cv.px(x, y, d_lite1)
                else:
                    cv.px(x, y, d_lite2)
    return [cv]


def make_ter_glowing_mycelium() -> list[Canvas]:
    """3. bd-v7-ter-glowing-mycelium: Subterranean moss-humus interwoven with teal & violet mycelium."""
    m_deep = rc("concrete", 1)  # L=43.6 dark violet-humus hollow
    m_moss0 = rc("moss", 2)     # L=47.9 damp forest moss
    m_mid0 = rc("midori", 3)    # L=48.7 emerald-slate moss
    m_soil = rc("soil", 3)      # L=50.4 loamy humus
    m_viol = rc("pink", 2)      # L=51.9 violet spore filament
    m_moss1 = rc("midori", 4)    # L=58.3 lush moss pad
    m_teal = rc("teal", 3)      # L=62.0 glowing cyan-teal mycelium

    grain = _brush_grain(64, 64, 7403, rx=2, ry=2)
    cv = Canvas(64, 64)
    for y in range(64):
        for x in range(64):
            sw = (
                0.46 * _mode64(x, y, 1, 2, 0.7)
                + 0.34 * _mode64(x, y, -2, 3, 1.9)
                + 0.20 * _mode64(x, y, 3, -1, 2.6)
            )
            v = 0.52 * sw + 0.48 * grain[y][x]
            if v < -0.32:
                cv.px(x, y, m_deep)
            elif v < -0.06:
                cv.px(x, y, m_soil)
            elif v < 0.20:
                cv.px(x, y, m_moss0)
            elif v < 0.44:
                cv.px(x, y, m_mid0)
            else:
                cv.px(x, y, m_moss1)

    # Organic branching teal & violet mycelial networks wrapping seamlessly across 64x64
    teal_branches = [
        (5, 8, 17, 13),
        (17, 13, 28, 10),
        (17, 13, 22, 21),
        (37, 6, 49, 12),
        (49, 12, 60, 9),
        (9, 34, 21, 30),
        (21, 30, 33, 36),
        (33, 36, 44, 32),
        (46, 47, 58, 52),
        (58, 52, 69, 49),
        (15, 55, 29, 59),
    ]
    violet_branches = [
        (12, 19, 25, 24),
        (25, 24, 35, 20),
        (42, 18, 54, 24),
        (54, 24, 66, 21),
        (6, 44, 18, 49),
        (28, 43, 40, 48),
        (35, 56, 48, 60),
    ]
    for x0, y0, x1, y1 in violet_branches:
        _line_wrap(cv, x0, y0, x1, y1, m_viol, step=1)
    for x0, y0, x1, y1 in teal_branches:
        _line_wrap(cv, x0, y0, x1, y1, m_teal, step=2)

    spore_clusters = [
        (17, 13, True),
        (49, 12, True),
        (25, 24, False),
        (54, 24, False),
        (21, 30, True),
        (33, 36, True),
        (18, 49, False),
        (58, 52, True),
        (40, 48, False),
        (29, 59, True),
    ]
    for sx, sy, is_teal in spore_clusters:
        hi = m_teal if is_teal else m_viol
        sub = m_moss1 if is_teal else m_deep
        _stamp_wrap(cv, sx, sy, [(0, 0, hi), (1, 0, hi), (0, 1, sub), (-1, 0, m_mid0)])
    return [cv]


def make_ter_labyrinth_moss_slab() -> list[Canvas]:
    """4. bd-v7-ter-labyrinth-moss-slab: Ancient weathered mid-tone slate slabs with cracks & moss."""
    s_joint = rc("flagstone", 2)  # L=48.2 weathered mortar & crack
    s_shade = rc("ibushi", 3)     # L=49.2 cool slate shadow
    s_stone = rc("stone", 2)      # L=50.9 aged dungeon stone
    s_body = rc("lane", 1)        # L=57.9 mid-tone dressed slate
    s_warm = rc("flagstone", 3)   # L=58.2 warm grey slab
    s_top = rc("lane", 3)         # L=63.5 worn stone top plane
    s_bevel = rc("lane", 4)       # L=66.3 top-left slab bevel
    s_moss0 = rc("midori", 4)     # L=58.3 dark joint moss
    s_moss1 = rc("moss", 3)       # L=59.2 olive labyrinth moss

    grain = _brush_grain(64, 64, 7404, rx=2, ry=2)
    cv = Canvas(64, 64)
    for y in range(64):
        for x in range(64):
            sw = (
                0.48 * _mode64(x, y, 1, 2, 1.1)
                + 0.32 * _mode64(x, y, 2, -3, 0.4)
                + 0.20 * _mode64(x, y, 3, 1, 2.2)
            )
            v = 0.50 * sw + 0.50 * grain[y][x]
            if v < -0.32:
                cv.px(x, y, s_stone)
            elif v < -0.02:
                cv.px(x, y, s_body)
            elif v < 0.28:
                cv.px(x, y, s_warm)
            else:
                cv.px(x, y, s_top)

    # Irregular non-16px labyrinth flagstone courses (heights 12, 13, 12, 14, 13 = 64)
    courses = [0, 12, 25, 37, 51]
    for r_i, ry in enumerate(courses):
        for x in range(64):
            _px_wrap(cv, x, ry, s_joint if (x + r_i) % 4 != 0 else s_shade)
            if (x + r_i * 3) % 5 != 0:
                _px_wrap(cv, x, ry + 1, s_bevel)
        next_y = courses[(r_i + 1) % len(courses)]
        h_span = (next_y - ry) % 64
        for b_i in range(4):
            jx = (b_i * 16 + r_i * 9 + 6) % 64
            for dy in range(1, h_span):
                _px_wrap(cv, jx, ry + dy, s_joint)
                if dy < h_span - 1:
                    _px_wrap(cv, jx + 1, ry + dy, s_bevel if dy < 4 else s_top)

    # Hairline age cracks inside slabs
    cracks = [(9, 5), (41, 16), (20, 29), (53, 42), (14, 56), (38, 57)]
    for cx, cy in cracks:
        _stamp_wrap(
            cv,
            cx,
            cy,
            [(0, 0, s_joint), (1, 1, s_joint), (2, 1, s_shade), (3, 2, s_joint), (1, 0, s_bevel)],
        )

    # Creeping moss cushions nestled along slab intersections
    moss_tufts = [
        (6, 0),
        (38, 0),
        (15, 12),
        (47, 12),
        (24, 25),
        (56, 25),
        (11, 37),
        (33, 37),
        (20, 51),
        (52, 51),
    ]
    for mx, my in moss_tufts:
        _stamp_wrap(
            cv,
            mx,
            my,
            [
                (-1, 0, s_moss0),
                (0, 0, s_moss1),
                (1, 0, s_moss1),
                (2, 0, s_moss0),
                (0, 1, s_moss1),
                (1, 1, s_moss0),
                (0, -1, s_moss0),
            ],
        )
    return [cv]


def make_ter_carnivore_vine_turf() -> list[Canvas]:
    """5. bd-v7-ter-carnivore-vine-turf: Dense botanical turf with gnarled roots & crimson buds."""
    v_deep = rc("midori", 2)   # L=39.5 deep vine canopy shade
    v_root0 = rc("wood", 3)    # L=40.5 dark creeping root bark
    v_bud0 = rc("red", 2)      # L=44.0 deep crimson calyx
    v_turf0 = rc("lawn", 1)    # L=47.1 lush botanical leaf base
    v_root1 = rc("cedar", 2)   # L=48.1 woody vine ridge
    v_turf1 = rc("lawn", 2)    # L=52.5 mid jungle leafage
    v_bud1 = rc("red", 3)      # L=54.4 scarlet carnivore flower bud
    v_turf2 = rc("lawn", 3)    # L=57.8 sunlit vine leaf tip

    grain = _brush_grain(64, 64, 7405, rx=2, ry=2)
    cv = Canvas(64, 64)
    for y in range(64):
        for x in range(64):
            sw = (
                0.46 * _mode64(x, y, 1, 2, 0.3)
                + 0.34 * _mode64(x, y, -2, 3, 1.7)
                + 0.20 * _mode64(x, y, 3, 2, 2.5)
            )
            v = 0.52 * sw + 0.48 * grain[y][x]
            if v < -0.32:
                cv.px(x, y, v_deep)
            elif v < -0.02:
                cv.px(x, y, v_turf0)
            elif v < 0.32:
                cv.px(x, y, v_turf1)
            else:
                cv.px(x, y, v_turf2)

    # Sinuous woody root-vines snaking seamlessly across 64x64
    for x in range(64):
        ry1 = int(round(14.0 + 4.5 * math.sin(TAU * x / 64.0 + 0.4) + 2.0 * math.sin(TAU * 3 * x / 64.0)))
        ry2 = int(round(45.0 + 5.0 * math.cos(TAU * x / 64.0 - 0.8) + 2.0 * math.sin(TAU * 2 * x / 64.0 + 1.1)))
        _px_wrap(cv, x, ry1, v_root1)
        _px_wrap(cv, x, ry1 + 1, v_root0)
        _px_wrap(cv, x, ry2, v_root1)
        _px_wrap(cv, x, ry2 + 1, v_root0)

    for y in range(64):
        rx1 = int(round(26.0 + 4.5 * math.sin(TAU * y / 64.0 + 1.2)))
        _px_wrap(cv, rx1, y, v_root1)
        _px_wrap(cv, rx1 + 1, y, v_root0)

    # Closed bulbous crimson carnivore flower buds with serrated green sepals
    buds = [
        (10, 12),
        (31, 17),
        (52, 11),
        (19, 29),
        (43, 27),
        (8, 43),
        (29, 48),
        (50, 42),
        (37, 59),
    ]
    for bx, by in buds:
        _stamp_wrap(
            cv,
            bx,
            by,
            [
                (-1, 1, v_deep),
                (0, 1, v_bud0),
                (1, 1, v_bud0),
                (2, 1, v_deep),
                (-1, 0, v_turf2),
                (0, 0, v_bud1),
                (1, 0, v_bud1),
                (2, 0, v_turf1),
                (0, -1, v_bud1),
                (1, -1, v_bud0),
            ],
        )
    return [cv]


def make_ter_abyss_basalt_ledge() -> list[Canvas]:
    """6. bd-v7-ter-abyss-basalt-ledge: Hexagonal columnar dark blue-grey basalt chasm floor."""
    b_joint = rc("kawara", 1)  # L=30.6 hexagonal cleft shadow
    b_cleft = rc("tile", 1)    # L=34.6 cool blue-slate seam
    b_dark = rc("tarmac", 1)   # L=34.9 dark basalt shadow
    b_mid0 = rc("kuro", 3)     # L=38.7 blue-charcoal basalt
    b_mid1 = rc("kawara", 2)   # L=38.8 abyssal blue-slate top
    b_mid2 = rc("steel", 2)    # L=41.3 basalt facet
    b_rim0 = rc("kawara", 3)   # L=47.2 sunlit north-west hex rim
    b_rim1 = rc("kuro", 4)     # L=47.2 weathered grey-blue rim

    # Exact toroidal hex-like Voronoi centers on 64x64 (8 cols x 8 rows = 64 columns, staggered!)
    centers: list[tuple[float, float, int]] = []
    for gy in range(8):
        for gx in range(8):
            stagger = 4.0 if (gy % 2 == 1) else 0.0
            jx = ((h32(gx, gy, 7406) % 3) - 1) * 0.65
            jy = ((h32(gx, gy, 7466) % 3) - 1) * 0.55
            cx = (gx * 8.0 + stagger + 4.0 + jx) % 64.0
            cy = (gy * 8.0 + 4.0 + jy) % 64.0
            centers.append((cx, cy, h32(gx, gy, 7499)))

    grain = _brush_grain(64, 64, 7406, rx=2, ry=1)
    cv = Canvas(64, 64)
    for y in range(64):
        for x in range(64):
            d1 = 1e9
            d2 = 1e9
            best_dx = 0.0
            best_dy = 0.0
            best_h = 0
            for cx, cy, ch in centers:
                dx = (x - cx + 32.0) % 64.0 - 32.0
                dy = ((y - cy + 32.0) % 64.0 - 32.0) * 1.18  # 3/4 foreshortened hexes!
                dist = math.hypot(dx, dy)
                if dist < d1:
                    d2 = d1
                    d1 = dist
                    best_dx = dx
                    best_dy = dy
                    best_h = ch
                elif dist < d2:
                    d2 = dist
            edge_gap = d2 - d1
            if edge_gap < 0.72:
                cv.px(x, y, b_joint if (best_dy > 0 or best_dx > 0) else b_cleft)
            elif edge_gap < 1.45 and best_dx < 0.4 and best_dy < 0.2:
                cv.px(x, y, b_rim0 if (best_h & 1) else b_rim1)
            else:
                tone = (best_h % 4) + grain[y][x] * 1.2
                if tone < 0.6:
                    cv.px(x, y, b_dark)
                elif tone < 1.7:
                    cv.px(x, y, b_mid0)
                elif tone < 2.7:
                    cv.px(x, y, b_mid1)
                else:
                    cv.px(x, y, b_mid2)
    return [cv]


def make_ter_abyss_flower_carpet() -> list[Canvas]:
    """7. bd-v7-ter-abyss-flower-carpet: Luminous silver-white & pale ice-blue eternal flowerbed."""
    f_jade = rc("teal", 4)       # L=73.6 bioluminescent jade-mint leaf bed
    f_cyan = rc("glass", 5)      # L=75.3 cool cyan-blue foliage shadow
    f_sage = rc("midori", 6)     # L=78.8 soft misty sage leaf
    f_blue = rc("blue", 5)       # L=79.5 pale sky-blue petal
    f_silv = rc("coolwhite", 3)  # L=83.8 silver-white blossom petal
    f_aqua = rc("glass", 6)      # L=88.7 luminous ice-aqua bloom
    f_glow = rc("coolwhite", 4)  # L=91.1 glowing eternal-flower center

    grain = _brush_grain(64, 64, 7407, rx=2, ry=2)
    cv = Canvas(64, 64)
    for y in range(64):
        for x in range(64):
            sw = (
                0.48 * _mode64(x, y, 1, 2, 0.9)
                + 0.32 * _mode64(x, y, -2, 3, 2.1)
                + 0.20 * _mode64(x, y, 3, 1, 0.4)
            )
            v = 0.52 * sw + 0.48 * grain[y][x]
            if v < -0.28:
                cv.px(x, y, f_jade)
            elif v < 0.04:
                cv.px(x, y, f_cyan)
            elif v < 0.34:
                cv.px(x, y, f_sage)
            else:
                cv.px(x, y, f_blue)

    # Dense, organic clusters of 4-petal & star-shaped silver-white eternal blooms
    for gy in range(7):
        for gx in range(7):
            hh = h32(gx, gy, 7477)
            bx = int(gx * 9.14 + (hh % 5)) % 64
            by = int(gy * 9.14 + ((hh >> 4) % 5)) % 64
            if (hh & 3) == 0:
                _stamp_wrap(
                    cv,
                    bx,
                    by,
                    [
                        (0, 0, f_glow),
                        (-1, 0, f_aqua),
                        (1, 0, f_silv),
                        (0, -1, f_glow),
                        (0, 1, f_blue),
                        (1, 1, f_jade),
                    ],
                )
            else:
                _stamp_wrap(
                    cv,
                    bx,
                    by,
                    [
                        (0, 0, f_aqua),
                        (-1, 0, f_silv),
                        (1, 0, f_blue),
                        (0, -1, f_silv),
                        (0, 1, f_cyan),
                    ],
                )
    return [cv]


def make_ter_trench_mud_track() -> list[Canvas]:
    """8. bd-v7-ter-trench-mud-track: Frontier battlefield mud with wagon ruts & timber duckboards."""
    m_rut = rc("soil", 1)        # L=31.3 deep wheel-rut shadow
    m_trough = rc("darkwood", 3) # L=31.9 wet mud trough
    m_puddle = rc("tarmac", 1)   # L=34.9 rainwater glint in rut
    m_dark = rc("darkwood", 4)   # L=38.6 churned mire
    m_body = rc("soil", 2)       # L=40.5 trodden mud body
    m_plank0 = rc("wood", 3)     # L=40.5 wet timber edge
    m_plank1 = rc("cedar", 2)    # L=48.1 weathered duckboard plank
    m_plank2 = rc("wood", 4)     # L=48.7 timber plank highlight
    m_ridge = rc("soil", 3)      # L=50.4 raised mud ridge

    grain = _brush_grain(64, 64, 7408, rx=2, ry=2)
    cv = Canvas(64, 64)
    for y in range(64):
        for x in range(64):
            sw = 0.50 * _mode64(x, y, 1, 2, 1.4) + 0.30 * _mode64(x, y, -3, 1, 0.7) + 0.20 * _mode64(x, y, 2, 3, 2.2)
            v = 0.50 * sw + 0.50 * grain[y][x]
            if v < -0.32:
                cv.px(x, y, m_trough)
            elif v < -0.02:
                cv.px(x, y, m_dark)
            elif v < 0.32:
                cv.px(x, y, m_body)
            else:
                cv.px(x, y, m_ridge)

    # Two parallel gently meandering wagon-wheel ruts running vertically (periodic over 64px)
    for y in range(64):
        sway = int(round(2.2 * math.sin(TAU * y / 64.0 + 0.6)))
        for rx_base in (18, 45):
            rx = (rx_base + sway) % 64
            _px_wrap(cv, rx - 1, y, m_ridge)
            _px_wrap(cv, rx, y, m_rut)
            _px_wrap(cv, rx + 1, y, m_puddle if (y % 7 in (1, 2, 3)) else m_trough)
            _px_wrap(cv, rx + 2, y, m_dark)

    # Weathered timber duckboard planks laid crosswise at uneven intervals
    plank_ys = [5, 14, 24, 34, 43, 54]
    for idx, py in enumerate(plank_ys):
        x_start = 13 + (idx % 3) * 2
        x_end = 50 - ((idx + 1) % 2) * 2
        for x in range(x_start, x_end + 1):
            if (x + idx * 7) % 19 == 0:
                continue  # slight broken gap in muddy battle plank
            _px_wrap(cv, x, py, m_plank2 if (x + idx) % 3 != 0 else m_plank1)
            _px_wrap(cv, x, py + 1, m_plank1)
            _px_wrap(cv, x, py + 2, m_plank0)
        # Iron nail / mud-splatter accents on plank ends
        _px_wrap(cv, x_start + 2, py + 1, m_rut)
        _px_wrap(cv, x_end - 2, py + 1, m_rut)
    return [cv]


def make_ter_citadel_ash_brick() -> list[Canvas]:
    """9. bd-v7-ter-citadel-ash-brick: Gothic citadel calm blue-grey herringbone stone brick."""
    c_mort = rc("kawara", 3)    # L=47.2 weathered blue-slate mortar joint
    c_shd1 = rc("ibushi", 3)    # L=49.2 ash-grey stone shade
    c_mid0 = rc("steel", 3)     # L=51.8 cool blue-grey brick
    c_mid1 = rc("lane", 0)      # L=53.5 ash-violet stone brick
    c_mid2 = rc("kawara", 4)    # L=56.4 blue-grey dressed brick
    c_lite0 = rc("lane", 1)     # L=57.9 mid grey citadel brick
    c_lite1 = rc("tile", 4)     # L=61.7 sunlit blue-ash bevel
    c_lite2 = rc("steel", 4)    # L=63.1 pale ash-brick highlight

    grain = _brush_grain(64, 64, 7409, rx=2, ry=2)
    cv = Canvas(64, 64)
    # Spacious interlocking herringbone stone bricks on 8px subgrid (16x8 & 8x16 bricks, shifted +5,+3)
    for y in range(64):
        for x in range(64):
            ux = (x + 5) % 64
            uy = (y + 3) % 64
            sx = ux // 8
            sy = uy // 8
            rx = ux % 8
            ry = uy % 8
            d = (sx - sy) % 4
            if d in (0, 1):
                brick_id = h32((sx - d) % 8, sy % 8, 7409)
                is_joint = (ry == 0) or (d == 0 and rx == 0)
                is_bevel = (ry == 1 and rx > 1) and not is_joint
            else:
                top_sy = (sy - (1 if d == 3 else 0)) % 8
                brick_id = h32(sx % 8, top_sy, 7491)
                is_joint = (rx == 0) or (d == 2 and ry == 0)
                is_bevel = (rx == 1 and ry > 1) and not is_joint

            if is_joint:
                cv.px(x, y, c_mort if ((x + y) % 3 != 0) else c_shd1)
            elif is_bevel:
                cv.px(x, y, c_lite1 if (brick_id % 3 == 0) else (c_lite2 if brick_id % 5 == 0 else c_lite0))
            else:
                v = (brick_id % 5) + grain[y][x] * 1.3
                if v < 0.7:
                    cv.px(x, y, c_shd1)
                elif v < 1.8:
                    cv.px(x, y, c_mid0)
                elif v < 2.8:
                    cv.px(x, y, c_mid1)
                elif v < 3.8:
                    cv.px(x, y, c_mid2)
                else:
                    cv.px(x, y, c_lite0)
    return [cv]


def make_ter_misty_moor_heather() -> list[Canvas]:
    """10. bd-v7-ter-misty-moor-heather: Misty moorland purple heather & wind-bent dry sedge."""
    h_peat = rc("moss", 2)     # L=47.9 damp olive-peat moor turf
    h_earth = rc("earth", 1)   # L=50.4 dry moorland soil
    h_purp0 = rc("pink", 2)    # L=51.9 muted purple-mauve heather shade
    h_sedge = rc("straw", 2)   # L=56.8 wind-bent dry sedge grass
    h_moss = rc("moss", 3)     # L=59.2 highland sage-moss
    h_mist = rc("kinari", 1)   # L=62.1 misty lavender-grey sprig
    h_purp1 = rc("pink", 3)    # L=64.5 blooming moorland heather
    h_plume = rc("earth", 4)   # L=64.9 pale dry reed plume

    grain = _brush_grain(64, 64, 7410, rx=3, ry=1)
    cv = Canvas(64, 64)
    for y in range(64):
        for x in range(64):
            sw = (
                0.48 * _mode64(x, y, 1, 2, 0.8)
                + 0.32 * _mode64(x, y, 2, -3, 2.0)
                + 0.20 * _mode64(x, y, 3, 1, 1.3)
            )
            v = 0.52 * sw + 0.48 * grain[y][x]
            if v < -0.30:
                cv.px(x, y, h_peat)
            elif v < -0.02:
                cv.px(x, y, h_earth)
            elif v < 0.28:
                cv.px(x, y, h_sedge)
            else:
                cv.px(x, y, h_moss)

    # Purple heather bushes & wind-swept dry reed plumes
    for gy in range(6):
        for gx in range(6):
            hh = h32(gx, gy, 7410)
            bx = int(gx * 10.66 + (hh % 6)) % 64
            by = int(gy * 10.66 + ((hh >> 4) % 6)) % 64
            if (hh % 3) != 0:
                # Purple heather cushion
                _stamp_wrap(
                    cv,
                    bx,
                    by,
                    [
                        (-1, 1, h_peat),
                        (0, 1, h_purp0),
                        (1, 1, h_purp0),
                        (-1, 0, h_purp0),
                        (0, 0, h_purp1),
                        (1, 0, h_mist),
                        (2, 0, h_purp0),
                        (0, -1, h_purp1),
                        (1, -1, h_purp1),
                    ],
                )
            else:
                # Wind-bent dry moor sedge & plume leaning east
                _stamp_wrap(
                    cv,
                    bx,
                    by,
                    [
                        (0, 1, h_peat),
                        (0, 0, h_sedge),
                        (1, 0, h_sedge),
                        (1, -1, h_plume),
                        (2, -1, h_plume),
                        (2, 0, h_earth),
                    ],
                )
    return [cv]


def make_ter_ancient_bronze_plate() -> list[Canvas]:
    """11. bd-v7-ter-ancient-bronze-plate: Tarnished clockwork-ruin bronze plates, rivets & verdigris."""
    b_groove = rc("straw", 1)  # L=44.3 recessed geometric conduit groove
    b_verd0 = rc("midori", 3)  # L=48.7 dark verdigris oxidation
    b_shade = rc("cha", 4)     # L=52.6 antique tarnished bronze shade
    b_body0 = rc("straw", 2)   # L=56.8 aged brass-bronze plate body
    b_body1 = rc("wood", 5)    # L=57.7 warm hammered bronze
    b_verd1 = rc("midori", 4)  # L=58.3 oxidized verdigris patina
    b_verd2 = rc("teal", 3)    # L=62.0 bright verdigris crust
    b_rivet = rc("yellow", 2)  # L=62.5 polished bronze bevel & rivet
    b_gleam = rc("cha", 5)     # L=62.9 warm burnished copper-bronze

    grain = _brush_grain(64, 64, 7411, rx=3, ry=1)
    cv = Canvas(64, 64)
    for y in range(64):
        for x in range(64):
            sw = 0.50 * _mode64(x, y, 1, 2, 0.4) + 0.30 * _mode64(x, y, -2, 1, 1.9) + 0.20 * _mode64(x, y, 3, 2, 1.2)
            v = 0.48 * sw + 0.52 * grain[y][x]
            if v < -0.32:
                cv.px(x, y, b_verd0)
            elif v < -0.06:
                cv.px(x, y, b_shade)
            elif v < 0.24:
                cv.px(x, y, b_body0)
            elif v < 0.46:
                cv.px(x, y, b_body1)
            else:
                cv.px(x, y, b_gleam)

    # Interlocking stepped ancient bronze plates (non-16px rows: 0, 21, 43)
    plate_ys = [0, 21, 43]
    plate_xs = [[5, 27, 48], [14, 36, 57], [9, 31, 52]]
    for r_i, py in enumerate(plate_ys):
        next_y = plate_ys[(r_i + 1) % 3]
        h_span = (next_y - py) % 64
        for x in range(64):
            _px_wrap(cv, x, py, b_groove)
            _px_wrap(cv, x, py + 1, b_rivet if x % 3 != 0 else b_gleam)
        for px0 in plate_xs[r_i]:
            for dy in range(1, h_span):
                _px_wrap(cv, px0, py + dy, b_groove)
                _px_wrap(cv, px0 + 1, py + dy, b_gleam)
            # Corner bronze rivets + verdigris halo
            for ry_off in (3, h_span - 3):
                _stamp_wrap(
                    cv,
                    px0 + 3,
                    py + ry_off,
                    [(0, 0, b_rivet), (1, 0, b_shade), (0, 1, b_verd1)],
                )
                _stamp_wrap(
                    cv,
                    px0 - 3,
                    py + ry_off,
                    [(0, 0, b_rivet), (1, 0, b_shade), (-1, 0, b_verd1)],
                )
            # Carved geometric conduit motif inside each bronze plate
            mid_y = py + h_span // 2
            for dx in range(5, 15):
                _px_wrap(cv, px0 + dx, mid_y, b_groove)
                if dx in (7, 12):
                    _px_wrap(cv, px0 + dx, mid_y - 1, b_groove)
                    _px_wrap(cv, px0 + dx, mid_y + 1, b_verd2)

    # Verdigris oxidation patches along ancient seams
    patina_pts = [(12, 1), (41, 21), (24, 43), (55, 22), (8, 44), (35, 1)]
    for vx, vy in patina_pts:
        _stamp_wrap(
            cv,
            vx,
            vy,
            [(0, 0, b_verd2), (1, 0, b_verd1), (2, 0, b_verd0), (0, 1, b_verd1), (-1, 0, b_verd0)],
        )
    return [cv]


def make_ter_golden_cobble_road() -> list[Canvas]:
    """12. bd-v7-ter-golden-cobble-road: Transmuted golden-city brass & burnished gold diamond cobbles."""
    g_joint = rc("straw", 3)   # L=69.0 antique brass cobble joint
    g_mort = rc("cream", 2)    # L=69.2 warm golden mortar
    g_edge = rc("cha", 6)      # L=73.8 burnished bronze-gold edge
    g_body = rc("yellow", 3)   # L=76.1 transmuted pure-gold cobble
    g_amber = rc("orange", 4)  # L=76.8 warm amber-gold facet
    g_pale = rc("straw", 4)    # L=79.6 brushed pale-gold stone
    g_cream = rc("cream", 3)   # L=80.1 warm ivory-gold bevel
    g_gleam = rc("yellow", 4)  # L=86.0 sunlit gold cobble crown

    grain = _brush_grain(64, 64, 7412, rx=3, ry=2)
    cv = Canvas(64, 64)
    for y in range(64):
        for x in range(64):
            sw = 0.50 * _mode64(x, y, 2, 1, 0.6) + 0.30 * _mode64(x, y, -1, 3, 1.7) + 0.20 * _mode64(x, y, 3, -2, 2.3)
            v = 0.52 * sw + 0.48 * grain[y][x]
            if v < -0.30:
                cv.px(x, y, g_edge)
            elif v < 0.08:
                cv.px(x, y, g_body)
            elif v < 0.36:
                cv.px(x, y, g_amber)
            else:
                cv.px(x, y, g_pale)

    # Spacious rounded golden sett cobblestones (7 courses x 6 cols, smooth 3/4 dome gradation)
    row_ys = [0, 9, 18, 27, 37, 46, 55]
    for r_i, ry in enumerate(row_ys):
        next_y = row_ys[(r_i + 1) % len(row_ys)]
        h_span = (next_y - ry) % 64
        stagger = 5 if (r_i % 2 == 1) else 0
        for c_i in range(6):
            cx = int(round(c_i * (64.0 / 6.0) + stagger + (h32(c_i, r_i, 7412) % 2))) % 64
            ch = h32(c_i, r_i, 7488)
            for dx in range(1, 10):
                arch = -1 if dx in (4, 5, 6) else 0
                _px_wrap(cv, cx + dx, ry + arch, g_joint if dx in (1, 9) else g_mort)
                _px_wrap(cv, cx + dx, ry + arch + 1, g_cream if dx in (3, 4, 5, 6) else g_pale)
                if dx in (3, 4, 5) and ch % 2 == 0:
                    _px_wrap(cv, cx + dx, ry + arch + 2, g_gleam)
                _px_wrap(cv, cx + dx, ry + h_span - 1, g_edge)
            for dy in range(1, h_span):
                _px_wrap(cv, cx, ry + dy, g_edge if dy in (1, h_span - 1) else g_joint)
    return [cv]


def make_ter_frost_tundra_scree() -> list[Canvas]:
    """13. bd-v7-ter-frost-tundra-scree: Far-northern glacial permafrost scree, ice shards & frost."""
    t_shd = rc("kawara", 5)      # L=66.5 frosted slate pebble shadow
    t_grav = rc("ibushi", 5)     # L=69.4 cold tundra gravel
    t_crust = rc("tile", 5)      # L=72.0 blue-grey permafrost
    t_frost = rc("coolwhite", 2) # L=74.4 packed frost drift
    t_ice0 = rc("glass", 5)      # L=75.3 glacier ice-crystal facet
    t_peb = rc("kawara", 6)      # L=76.4 frosted grey pebble top
    t_ice1 = rc("blue", 5)       # L=79.5 pale crystalline ice
    t_rime = rc("tile", 6)       # L=82.3 pale rime crust
    t_snow = rc("coolwhite", 3)  # L=83.8 wind-packed snow patch

    grain = _brush_grain(64, 64, 7413, rx=3, ry=1)
    cv = Canvas(64, 64)
    for y in range(64):
        for x in range(64):
            drift = (
                0.50 * _mode64(x, y, 1, 2, 0.4)
                + 0.30 * _mode64(x, y, 2, -1, 1.8)
                + 0.20 * _mode64(x, y, 3, 2, 2.6)
            )
            v = 0.54 * drift + 0.46 * grain[y][x]
            if v < -0.34:
                cv.px(x, y, t_grav)
            elif v < -0.08:
                cv.px(x, y, t_crust)
            elif v < 0.20:
                cv.px(x, y, t_frost)
            elif v < 0.46:
                cv.px(x, y, t_rime)
            else:
                cv.px(x, y, t_snow)

    # Tundra scree shingle pebbles & angular glacial ice crystals
    for gy in range(8):
        for gx in range(8):
            hh = h32(gx, gy, 7413)
            px0 = (gx * 8 + (gy * 3) % 8 + (hh % 3)) % 64
            py0 = (gy * 8 + ((hh >> 3) % 3)) % 64
            if (hh % 3) == 0:
                # Crystalline blue-ice shard
                _stamp_wrap(
                    cv,
                    px0,
                    py0,
                    [
                        (0, 0, t_snow),
                        (1, 0, t_ice1),
                        (0, -1, t_ice1),
                        (-1, 0, t_ice0),
                        (1, 1, t_shd),
                    ],
                )
            else:
                # Frosted tundra scree pebble
                _stamp_wrap(
                    cv,
                    px0,
                    py0,
                    [
                        (0, 0, t_peb),
                        (1, 0, t_peb),
                        (2, 0, t_grav),
                        (0, 1, t_shd),
                        (1, 1, t_shd),
                    ],
                )
    return [cv]


def make_ter_obsidian_altar_tile() -> list[Canvas]:
    """14. bd-v7-ter-obsidian-altar-tile: Dressed dark volcanic obsidian slabs with violet mana veins."""
    o_joint = rc("kuro", 1)     # L=24.6 deep obsidian joint
    o_shd = rc("ink", 1)        # L=27.2 dark violet-obsidian shadow
    o_body0 = rc("pavement", 0) # L=28.6 polished dark obsidian
    o_body1 = rc("kuro", 2)     # L=31.1 volcanic glass face
    o_plum = rc("ink", 2)       # L=33.7 deep plum obsidian sheen
    o_bevel = rc("pavement", 1) # L=36.7 dressed obsidian bevel
    o_slate = rc("stone", 1)    # L=37.5 muted plum-slate highlight
    o_mana = rc("pink", 1)      # L=39.8 subtle pulsing violet mana vein
    o_node = rc("concrete", 1)  # L=43.6 soft violet-grey specular glint

    grain = _brush_grain(64, 64, 7414, rx=3, ry=2)
    cv = Canvas(64, 64)
    for y in range(64):
        for x in range(64):
            sw = 0.50 * _mode64(x, y, 1, 2, 1.2) + 0.30 * _mode64(x, y, -2, 3, 0.5) + 0.20 * _mode64(x, y, 3, 1, 2.1)
            v = 0.52 * sw + 0.48 * grain[y][x]
            if v < -0.30:
                cv.px(x, y, o_shd)
            elif v < 0.04:
                cv.px(x, y, o_body0)
            elif v < 0.34:
                cv.px(x, y, o_body1)
            else:
                cv.px(x, y, o_plum)

    # Dressed sanctuary obsidian slabs (non-16px rows: 0, 16->avoid! use 3, 24, 45)
    slab_ys = [3, 24, 45]
    slab_xs = [[7, 29, 50], [17, 39, 60], [11, 33, 54]]
    for r_i, sy in enumerate(slab_ys):
        next_y = slab_ys[(r_i + 1) % 3]
        h_span = (next_y - sy) % 64
        for x in range(64):
            _px_wrap(cv, x, sy, o_joint)
            _px_wrap(cv, x, sy + 1, o_bevel if (x + r_i) % 4 != 0 else o_slate)
        for sx0 in slab_xs[r_i]:
            for dy in range(1, h_span):
                _px_wrap(cv, sx0, sy + dy, o_joint)
                _px_wrap(cv, sx0 + 1, sy + dy, o_bevel)
            # Chamfered ritual corner notches
            _stamp_wrap(cv, sx0, sy, [(-1, 1, o_joint), (1, 1, o_node), (1, -1, o_joint)])

    # Flowing violet-plum mana veins & ritual sigil nodes across the obsidian
    vein_paths = [
        (8, 11, 21, 16),
        (21, 16, 33, 13),
        (42, 10, 55, 17),
        (13, 33, 27, 38),
        (27, 38, 39, 34),
        (46, 32, 59, 37),
        (19, 53, 34, 58),
        (34, 58, 48, 54),
    ]
    for x0, y0, x1, y1 in vein_paths:
        _line_wrap(cv, x0, y0, x1, y1, o_mana, step=2)
    for nx, ny in [(21, 16), (55, 17), (27, 38), (59, 37), (34, 58)]:
        _stamp_wrap(cv, nx, ny, [(0, 0, o_node), (-1, 0, o_mana), (1, 0, o_mana), (0, 1, o_plum)])
    return [cv]


# ==============================================================================
# PART B — 4 Animated 8-Frame @ 8fps Fantasy Liquids (passable: false)
# ==============================================================================


def make_liquid_dungeon_canal() -> list[Canvas]:
    """15. bd-v7-liquid-dungeon-canal: 8f dark blue-teal labyrinth canal water with ripples."""
    w0 = rc("teal", 0)    # L=26.8 deep canal shadow
    w1 = rc("midori", 1)  # L=31.3 dark subterranean water
    w2 = rc("teal", 1)    # L=37.7 deep teal channel body
    w3 = rc("glass", 2)   # L=39.0 cool canal slate-blue
    w4 = rc("teal", 2)    # L=49.7 mid jade-teal ripple
    w5 = rc("glass", 4)   # L=62.2 pale aqua canal glint

    grain = _brush_grain(64, 64, 7415, rx=3, ry=1)
    rings = [
        (11, 10, 0),
        (38, 16, 4),
        (54, 9, 2),
        (22, 31, 5),
        (48, 35, 1),
        (9, 49, 3),
        (33, 54, 6),
        (57, 52, 7),
    ]
    streaks = [(6, 20), (29, 22), (49, 19), (15, 42), (41, 44), (24, 60)]

    frames: list[Canvas] = []
    for f in range(LIQUID_FRAMES):
        phi = TAU * (f / float(LIQUID_FRAMES))
        cv = Canvas(64, 64)
        for y in range(64):
            for x in range(64):
                sw1 = _mode64(x, y, 1, 2, 0.4 + phi)
                sw2 = _mode64(x, y, 2, -1, 1.7 - phi)
                sw3 = _mode64(x, y, 3, 2, 2.3 + phi)
                v = 0.46 * sw1 + 0.30 * sw2 + 0.14 * sw3 + 0.28 * grain[y][(x - f) % 64]
                if v < -0.36:
                    cv.px(x, y, w0)
                elif v < -0.10:
                    cv.px(x, y, w1)
                elif v < 0.18:
                    cv.px(x, y, w2)
                elif v < 0.40:
                    cv.px(x, y, w3)
                elif v < 0.62:
                    cv.px(x, y, w4)
                else:
                    cv.px(x, y, w5)
        for idx, (sx, sy) in enumerate(streaks):
            cx = (sx + f * 2) % 64
            cy = (sy + ((f + idx) % 2)) % 64
            _stamp_wrap(cv, cx, cy, [(0, 0, w4), (1, 0, w5), (2, 0, w4), (1, 1, w0)])
        for rx, ry, off in rings:
            _stamp_ripple_ring(cv, rx, ry, (f + off) % LIQUID_FRAMES, w5, w4)
        frames.append(cv)
    return frames


def make_liquid_acid_slime() -> list[Canvas]:
    """16. bd-v7-liquid-acid-slime: 8f bubbling chartreuse & yellow-green digestive acid slime."""
    a0 = rc("foliage", 2)  # L=37.6 deep acid pit
    a1 = rc("lawn", 1)     # L=47.1 dark slime body
    a2 = rc("foliage", 4)  # L=57.8 viscous green acid
    a3 = rc("moss", 4)     # L=70.2 olive-chartreuse swirl
    a4 = rc("foliage", 5)  # L=71.2 bright acid green
    a5 = rc("foliage", 6)  # L=81.3 chartreuse bubble rim
    a6 = rc("yellow", 5)   # L=93.5 popping acid bubble highlight

    grain = _brush_grain(64, 64, 7416, rx=2, ry=2)
    bubbles = [
        (10, 9, 0),
        (29, 13, 3),
        (50, 10, 6),
        (18, 26, 5),
        (41, 24, 1),
        (58, 29, 4),
        (8, 43, 2),
        (27, 46, 7),
        (47, 42, 0),
        (16, 58, 4),
        (37, 57, 2),
        (55, 59, 5),
    ]

    frames: list[Canvas] = []
    for f in range(LIQUID_FRAMES):
        phi = TAU * (f / float(LIQUID_FRAMES))
        cv = Canvas(64, 64)
        for y in range(64):
            for x in range(64):
                w1 = _mode64(x, y, 1, 2, 0.5 + phi)
                w2 = _mode64(x, y, -2, 3, 1.8 - phi)
                w3 = _mode64(x, y, 3, 1, 2.5 + phi)
                v = 0.46 * w1 + 0.32 * w2 + 0.22 * w3 + 0.26 * grain[y][x]
                if v < -0.36:
                    cv.px(x, y, a0)
                elif v < -0.08:
                    cv.px(x, y, a1)
                elif v < 0.22:
                    cv.px(x, y, a2)
                elif v < 0.46:
                    cv.px(x, y, a3)
                elif v < 0.66:
                    cv.px(x, y, a4)
                else:
                    cv.px(x, y, a5)
        # 8-frame swelling & popping acid bubbles
        for bx, by, off in bubbles:
            age = (f + off) % LIQUID_FRAMES
            if age == 0:
                _stamp_wrap(cv, bx, by, [(0, 0, a5), (1, 0, a4)])
            elif age == 1:
                _stamp_wrap(cv, bx, by, [(0, 0, a6), (1, 0, a5), (0, 1, a1), (1, 1, a5)])
            elif age == 2:
                _stamp_wrap(
                    cv,
                    bx,
                    by,
                    [
                        (0, -1, a5),
                        (1, -1, a5),
                        (-1, 0, a5),
                        (0, 0, a6),
                        (1, 0, a4),
                        (2, 0, a5),
                        (0, 1, a0),
                        (1, 1, a0),
                    ],
                )
            elif age == 3:
                _stamp_wrap(cv, bx, by, [(-2, 0, a5), (2, 0, a5), (0, -2, a5), (0, 2, a3)])
            elif age == 4:
                _stamp_wrap(cv, bx, by, [(-2, 0, a3), (2, 0, a3)])
        frames.append(cv)
    return frames


def make_liquid_moonlit_mirror() -> list[Canvas]:
    """17. bd-v7-liquid-moonlit-mirror: 8f indigo sanctuary mirror lake with silver moonlight glints."""
    m0 = rc("navy", 1)       # L=25.5 deep night-sky reflection
    m1 = rc("navy", 2)       # L=33.2 indigo mirror depth
    m2 = rc("navy", 3)       # L=42.2 calm sapphire-indigo body
    m3 = rc("navy", 4)       # L=53.5 moonlit periwinkle swell
    m4 = rc("navy", 5)       # L=66.5 silver-indigo shimmer
    m5 = rc("blue", 5)       # L=79.5 pale moonbeam crest
    m6 = rc("coolwhite", 4)  # L=91.1 silver-white starlight reflection

    grain = _brush_grain(64, 64, 7417, rx=4, ry=1)
    glints = [
        (12, 11, 0),
        (36, 9, 4),
        (54, 15, 2),
        (21, 27, 6),
        (46, 29, 1),
        (9, 44, 5),
        (31, 46, 3),
        (53, 49, 7),
        (19, 59, 2),
        (43, 60, 6),
    ]

    frames: list[Canvas] = []
    for f in range(LIQUID_FRAMES):
        phi = TAU * (f / float(LIQUID_FRAMES))
        cv = Canvas(64, 64)
        for y in range(64):
            for x in range(64):
                # Gentle horizontal mirror ripples
                sw1 = _mode64(x, y, 1, 2, 0.3 + phi)
                sw2 = _mode64(x, y, 2, -3, 1.5 - phi)
                v = 0.50 * sw1 + 0.30 * sw2 + 0.26 * grain[y][(x + f) % 64]
                if v < -0.36:
                    cv.px(x, y, m0)
                elif v < -0.08:
                    cv.px(x, y, m1)
                elif v < 0.22:
                    cv.px(x, y, m2)
                elif v < 0.46:
                    cv.px(x, y, m3)
                elif v < 0.66:
                    cv.px(x, y, m4)
                else:
                    cv.px(x, y, m5)

        # Breathing silver moonlight glints & delicate concentric mirror rings
        for gx, gy, off in glints:
            age = (f + off) % LIQUID_FRAMES
            if age in (0, 4):
                _stamp_wrap(cv, gx, gy, [(-1, 0, m4), (0, 0, m5), (1, 0, m4)])
            elif age == 1:
                _stamp_wrap(
                    cv,
                    gx,
                    gy,
                    [(-2, 0, m4), (-1, 0, m5), (0, 0, m6), (1, 0, m5), (2, 0, m4), (0, -1, m4), (0, 1, m4)],
                )
            elif age == 2:
                _stamp_ripple_ring(cv, gx, gy, 2, m5, m4)
            elif age == 3:
                _stamp_ripple_ring(cv, gx, gy, 3, m4, m3)
        frames.append(cv)
    return frames


def make_liquid_crimson_eclipse() -> list[Canvas]:
    """18. bd-v7-liquid-crimson-eclipse: 8f dark-claret & scarlet ritual eclipse abyssal water."""
    e0 = rc("maple", 0)  # L=22.5 abyssal claret trough
    e1 = rc("maple", 1)  # L=29.1 dark blood-crimson depth
    e2 = rc("maple", 2)  # L=36.9 deep ritual crimson body
    e3 = rc("maple", 3)  # L=45.3 eclipse carmine wave
    e4 = rc("red", 3)    # L=54.4 scarlet reflection crest
    e5 = rc("red", 4)    # L=64.8 bright crimson eclipse rim

    grain = _brush_grain(64, 64, 7418, rx=3, ry=1)
    eclipse_rings = [
        (14, 12, 0),
        (42, 14, 4),
        (26, 29, 2),
        (55, 31, 6),
        (11, 47, 5),
        (37, 49, 1),
        (52, 58, 3),
        (22, 60, 7),
    ]

    frames: list[Canvas] = []
    for f in range(LIQUID_FRAMES):
        phi = TAU * (f / float(LIQUID_FRAMES))
        cv = Canvas(64, 64)
        for y in range(64):
            for x in range(64):
                sw1 = _mode64(x, y, 1, 2, 0.8 + phi)
                sw2 = _mode64(x, y, -2, 3, 2.0 - phi)
                sw3 = _mode64(x, y, 3, -1, 1.1 + phi)
                v = 0.46 * sw1 + 0.32 * sw2 + 0.16 * sw3 + 0.28 * grain[y][(x - f) % 64]
                if v < -0.34:
                    cv.px(x, y, e0)
                elif v < -0.06:
                    cv.px(x, y, e1)
                elif v < 0.22:
                    cv.px(x, y, e2)
                elif v < 0.46:
                    cv.px(x, y, e3)
                elif v < 0.66:
                    cv.px(x, y, e4)
                else:
                    cv.px(x, y, e5)
        for rx, ry, off in eclipse_rings:
            _stamp_ripple_ring(cv, rx, ry, (f + off) % LIQUID_FRAMES, e5, e4)
        frames.append(cv)
    return frames


# ==============================================================================
# 62-Cell (`47-Blob + 4x4 Interior`) Autotile Synthesis & Showcase Assembly
# ==============================================================================


def _histogram_periodic_16(in_img: Image.Image, seed: int, rx: int = 2, ry: int = 1) -> Image.Image:
    flat = list(in_img.get_flattened_data() if hasattr(in_img, "get_flattened_data") else in_img.getdata())
    counts: dict[AT.Color, int] = {}
    for px in flat:
        counts[px] = counts.get(px, 0) + 1
    ordered = sorted(counts.items(), key=lambda kv: (AT._luma(kv[0]), kv[0][0], kv[0][1], kv[0][2]))
    total = sum(v for _, v in ordered)

    raw = [[(AT.h32(x, y, seed + 613) / 2147483647.5) - 1.0 for x in range(16)] for y in range(16)]
    horiz = [[0.0] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            acc = 0.0
            wsum = 0.0
            for dx in range(-rx, rx + 1):
                wt = float(rx + 1 - abs(dx))
                acc += wt * raw[y][(x + dx) % 16]
                wsum += wt
            horiz[y][x] = acc / wsum
    field: list[tuple[float, int]] = []
    for y in range(16):
        for x in range(16):
            acc = 0.0
            wsum = 0.0
            for dy in range(-ry, ry + 1):
                wt = float(ry + 1 - abs(dy))
                acc += wt * horiz[(y + dy) % 16][x]
                wsum += wt
            tiny = ((AT.h32(x, y, seed + 977) % 17) - 8) * 0.008
            field.append(((acc / wsum) + tiny, y * 16 + x))
    field.sort(key=lambda item: item[0])

    buf: list[AT.Color] = [ordered[0][0]] * 256
    cum = 0
    color_idx = 0
    cut = round(ordered[0][1] * 256 / total)
    for rank_i, (_val, pix_idx) in enumerate(field):
        while color_idx + 1 < len(ordered) and rank_i >= cut:
            cum += ordered[color_idx][1]
            color_idx += 1
            cut = round((cum + ordered[color_idx][1]) * 256 / total)
        buf[pix_idx] = ordered[color_idx][0]

    out = Image.new("RGBA", (16, 16))
    out.putdata(buf)
    return out


def _v7_inner_16(
    src_64: Image.Image,
    palette: list[AT.Color],
    ramps: dict[str, list[AT.Color]],
    mode: str = "calm",
    seed: int = 0,
) -> Image.Image:
    return _histogram_periodic_16(src_64, seed=seed, rx=2, ry=1)


AT._make_inner_16 = _v7_inner_16


def _water_inner_16(in_img: Image.Image, frame: int, n_frames: int, seed: int) -> Image.Image:
    flat = list(in_img.get_flattened_data() if hasattr(in_img, "get_flattened_data") else in_img.getdata())
    counts: dict[AT.Color, int] = {}
    for px in flat:
        counts[px] = counts.get(px, 0) + 1
    ordered = sorted(counts.items(), key=lambda kv: (AT._luma(kv[0]), kv[0][0], kv[0][1], kv[0][2]))
    total = sum(v for _, v in ordered)

    phi = TAU * (frame / float(n_frames))
    shift_x = frame % 16
    raw = [
        [(AT.h32((x - shift_x) % 16, y % 16, seed + 311) / 2147483647.5) - 1.0 for x in range(16)]
        for y in range(16)
    ]
    horiz_w = [[0.0] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            horiz_w[y][x] = (
                raw[y][(x - 2) % 16] * 1.0
                + raw[y][(x - 1) % 16] * 2.0
                + raw[y][x] * 3.0
                + raw[y][(x + 1) % 16] * 2.0
                + raw[y][(x + 2) % 16] * 1.0
            ) / 9.0
    field: list[tuple[float, int]] = []
    for y in range(16):
        for x in range(16):
            g_acc = (horiz_w[(y - 1) % 16][x] + 2.0 * horiz_w[y][x] + horiz_w[(y + 1) % 16][x]) / 4.0
            swell = 0.14 * math.sin(TAU * y / 16.0 + 0.5 * math.sin(TAU * x / 16.0 + phi) + phi) + 0.86 * g_acc
            field.append((swell, y * 16 + x))
    field.sort(key=lambda item: item[0])

    buf: list[AT.Color] = [ordered[0][0]] * 256
    cum = 0
    color_idx = 0
    cut = round(ordered[0][1] * 256 / total)
    for rank_i, (_val, pix_idx) in enumerate(field):
        while color_idx + 1 < len(ordered) and rank_i >= cut:
            cum += ordered[color_idx][1]
            color_idx += 1
            cut = round((cum + ordered[color_idx][1]) * 256 / total)
        buf[pix_idx] = ordered[color_idx][0]

    out = Image.new("RGBA", (16, 16))
    out.putdata(buf)
    return out


def _build_sample_sheet(
    gid: str,
    cells: dict[int, Image.Image],
    bodies_16: list[Image.Image],
    out_img: Image.Image,
    allowed_rgb: set[AT.RGB],
) -> Image.Image:
    out_cell = out_img.crop((0, 0, 16, 16))
    out_bodies_16 = [
        out_img.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
        for ty in range(4)
        for tx in range(4)
    ]
    sheet = Image.new("RGBA", (AT.SHEET_COLS * 16, AT.SHEET_ROWS * 16))
    g = AT.sample_mask()
    for y in range(AT.MASK_ROWS):
        for x in range(AT.SHEET_COLS):
            if g[y][x]:
                m = AT.mask_at(g, x, y)
                tile_im = bodies_16[(y % 4) * 4 + (x % 4)] if m == 255 else cells[m]
            else:
                tile_im = out_bodies_16[(y % 4) * 4 + (x % 4)]
            sheet.paste(tile_im, (x * 16, y * 16))

    placed_so_far = AT.cell_set(sheet.crop((0, 0, AT.SHEET_COLS * 16, AT.MASK_ROWS * 16)))
    explicit_queue: list[Image.Image] = []
    for m in AT.CANON:
        if cells[m].tobytes() not in placed_so_far:
            explicit_queue.append(cells[m])
    if cells[255].tobytes() not in {im.tobytes() for im in explicit_queue}:
        explicit_queue.append(cells[255])
    for bim in bodies_16:
        explicit_queue.append(bim)
    explicit_queue.append(out_cell)

    extra_slots = [(x, AT.MASK_ROWS + dy) for dy in range(AT.EXTRA_ROWS) for x in range(AT.SHEET_COLS)]
    for idx, (sx, sy) in enumerate(extra_slots):
        tile_im = explicit_queue[idx] if idx < len(explicit_queue) else bodies_16[(idx - len(explicit_queue)) % 16]
        sheet.paste(tile_im, (sx * 16, sy * 16))

    for m in AT.CANON:
        AT._validate_rgba_image(cells[m], f"{gid}:cells[{m}]", allowed_rgb, expected_size=(16, 16))
    for idx, bim in enumerate(bodies_16):
        AT._validate_rgba_image(bim, f"{gid}:bodies_16[{idx}]", allowed_rgb, expected_size=(16, 16))
    AT._validate_rgba_image(sheet, f"{gid}:sample_sheet", allowed_rgb, expected_size=(288, 240))
    return sheet


def _synthesize_feathered_turf(
    gid: str,
    in_path: Path,
    out_img: Image.Image,
    cfg: dict[str, object],
) -> tuple[dict[int, Image.Image], list[Image.Image], Image.Image]:
    allowed_rgb, ramps = AT._get_fable_palette()
    in_img = Image.open(in_path).convert("RGBA")
    AT._validate_rgba_image(in_img, f"{gid}:in_img", allowed_rgb, expected_size=(64, 64))
    inset = dict(cfg["inset"])  # type: ignore[arg-type]
    amp = int(cfg["amp"])  # type: ignore[arg-type]
    radius = float(cfg["R"])  # type: ignore[arg-type]
    seed = int(cfg["seed"])  # type: ignore[arg-type]
    tuft_shadow = AT._parse_color(cfg["tuft_shadow"], ramps)
    tuft_tip = AT._parse_color(cfg["tuft_tip"], ramps)

    in_base_16 = _histogram_periodic_16(in_img, seed=seed + 19, rx=2, ry=1)
    out_cell = out_img.crop((0, 0, 16, 16))
    out_px = out_cell.load()
    in_px = in_base_16.load()

    def paint_turf_px(m: int, x: int, y: int) -> AT.Color:
        if m == 255:
            return in_px[x, y]
        d, eff = AT._depth_and_side(m, x, y, inset, amp, radius, seed)
        base_in: AT.Color = in_px[x, y]
        base_out: AT.Color = out_px[x, y]
        if eff is None or d >= 1.8:
            return base_in
        edge_safe = 2 <= x <= 13 and 2 <= y <= 13
        jitter = ((AT.h32(x // 2, y // 2, seed + 97) % 5) - 2) * 0.55 if edge_safe else 0.0
        dj = d + jitter
        if dj >= 0.45:
            return base_in
        if dj >= -0.45:
            if eff in ("N", "W"):
                return tuft_tip if (x + y) % 2 == 0 else base_in
            return tuft_shadow if (x + y) % 3 == 0 else base_in
        if dj >= -1.25 and edge_safe and (AT.h32(x // 2, y, seed + 131) % 3 == 0):
            return tuft_tip if eff == "N" else base_in
        return base_out

    cells: dict[int, Image.Image] = {}
    for m in AT.CANON:
        if m == 255:
            cells[m] = in_base_16.copy()
        else:
            im = Image.new("RGBA", (16, 16))
            im.putdata([paint_turf_px(m, x, y) for y in range(16) for x in range(16)])
            cells[m] = im

    bodies_16 = [
        in_img.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
        for ty in range(4)
        for tx in range(4)
    ]
    sheet = _build_sample_sheet(gid, cells, bodies_16, out_img, allowed_rgb)
    return cells, bodies_16, sheet


def _synthesize_animated_liquid(
    gid: str,
    frame_paths: list[Path],
    out_img: Image.Image,
    cfg: dict[str, object],
) -> list[tuple[dict[int, Image.Image], list[Image.Image], Image.Image]]:
    allowed_rgb, ramps = AT._get_fable_palette()
    inset = dict(cfg["inset"])  # type: ignore[arg-type]
    amp = int(cfg["amp"])  # type: ignore[arg-type]
    radius = float(cfg["R"])  # type: ignore[arg-type]
    seed = int(cfg["seed"])  # type: ignore[arg-type]

    bank_top_col = AT._parse_color(cfg["bank_top_col"], ramps)
    bank_face_cols = [AT._parse_color(col, ramps) for col in cfg["bank_face_cols"]]  # type: ignore[union-attr]
    wet_rim_col = AT._parse_color(cfg["wet_rim_col"], ramps)
    shallow_col = AT._parse_color(cfg["shallow_col"], ramps)
    foam_col = AT._parse_color(cfg["foam_col"], ramps)

    out_cell = out_img.crop((0, 0, 16, 16))
    out_px = out_cell.load()
    n_frames = len(frame_paths)

    frames_out: list[tuple[dict[int, Image.Image], list[Image.Image], Image.Image]] = []
    for f, fp in enumerate(frame_paths):
        in_img = Image.open(fp).convert("RGBA")
        AT._validate_rgba_image(in_img, f"{gid}-f{f}:in_img", allowed_rgb, expected_size=(64, 64))
        in_base_16 = _water_inner_16(in_img, frame=f, n_frames=n_frames, seed=seed)
        in_px = in_base_16.load()

        def paint_liquid_px(m: int, x: int, y: int) -> AT.Color:
            if m == 255:
                return in_px[x, y]
            d, eff = AT._depth_and_side(m, x, y, inset, amp, radius, seed)
            base_in: AT.Color = in_px[x, y]
            base_out: AT.Color = out_px[x, y]
            if eff is None or d >= 2.2:
                return base_in
            if d >= 0.0:
                shimmer = (x + y + f + (AT.h32(x, y, seed + 71) % 4)) % n_frames in (0, 1)
                if eff == "N":
                    if d < 0.95:
                        return wet_rim_col
                    return foam_col if shimmer else shallow_col
                if d < 0.95:
                    return foam_col if shimmer else shallow_col
                return base_in

            e = -d
            if eff == "N":
                if e <= 1.0:
                    return bank_face_cols[min(len(bank_face_cols) - 1, 1)]
                if e <= 2.0:
                    return bank_face_cols[0]
                if e <= 3.0:
                    return bank_top_col
                return base_out
            if eff == "S":
                if e <= 1.0:
                    return wet_rim_col
                if e <= 2.0:
                    return bank_top_col
                return base_out
            if e <= 1.0:
                return bank_face_cols[0]
            if e <= 2.0:
                return bank_top_col
            return base_out

        cells: dict[int, Image.Image] = {}
        for m in AT.CANON:
            if m == 255:
                cells[m] = in_base_16.copy()
            else:
                im = Image.new("RGBA", (16, 16))
                im.putdata([paint_liquid_px(m, x, y) for y in range(16) for x in range(16)])
                cells[m] = im

        bodies_16 = [
            in_img.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
            for ty in range(4)
            for tx in range(4)
        ]
        sheet = _build_sample_sheet(f"{gid}-f{f}", cells, bodies_16, out_img, allowed_rgb)
        frames_out.append((cells, bodies_16, sheet))
    return frames_out


def _save_62_cells(cell_dir: Path, cells: dict[int, Image.Image], bodies_16: list[Image.Image]) -> None:
    """Save exact 62 autotile cells (`b00..b15` + 46 canonical edge masks `m000..m239`) & verify each."""
    cell_dir.mkdir(parents=True, exist_ok=True)
    written = 0
    for idx, bim in enumerate(bodies_16):
        out_p = cell_dir / f"b{idx:02d}.png"
        bim.save(out_p, optimize=True)
        rep = verify_sprite(out_p, PALETTE_OBJ, forbid_pure_black=True)
        if not rep.ok or rep.opaque_pixels != 256:
            raise RuntimeError(f"Autotile body cell failed verify: {out_p} -> {rep}")
        written += 1
    for m in CANON_EDGES:
        out_p = cell_dir / f"m{m:03d}.png"
        cells[m].save(out_p, optimize=True)
        rep = verify_sprite(out_p, PALETTE_OBJ, forbid_pure_black=True)
        if not rep.ok or rep.opaque_pixels != 256:
            raise RuntimeError(f"Autotile mask cell failed verify: {out_p} -> {rep}")
        written += 1
    if written != 62:
        raise RuntimeError(f"Expected exact 62 cells in {cell_dir}, wrote {written}")


# ==============================================================================
# Catalog of All 18 Terrains & Autotile Configurations (Zero IP Proper Nouns)
# ==============================================================================

TERRAIN_SPECS: list[dict[str, object]] = [
    # --- A. 14 Static Walkable Land Terrains ---
    {
        "slug": "ter-starlight-plaza",
        "id": "bd-v7-ter-starlight-plaza",
        "autotileId": "beodeul_ter_starlight_plaza",
        "groupId": "beodeul:ter_starlight_plaza",
        "ko": "버들항 별자리 백석 광장",
        "brushTitle": "별자리광장",
        "description": "은은한 금선 별자리 궤적과 성좌 매듭이 새겨진 밝은 크림·백석 아카데미 광장 판석 바닥(4×4 심리스 + 47-블롭 경계).",
        "isLiquid": False,
        "frames": 1,
        "edgeStyle": "ground",
        "maker": make_ter_starlight_plaza,
        "tags": ["ground", "바닥", "광장", "별자리", "백석", "아카데미", "판석", "대리석", "starlight", "plaza"],
        "cfg": {
            "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
            "amp": 1,
            "R": 3.2,
            "seed": 7401,
            "in_mode": "calm",
            "north_face_cols": [("cream", 3), ("white", 3)],
            "rim_light_col": ("cream", 5),
            "rim_dark_col": ("lawn", 2),
            "inner_shadow_col": ("cream", 3),
        },
    },
    {
        "slug": "ter-archive-checker",
        "id": "bd-v7-ter-archive-checker",
        "autotileId": "beodeul_ter_archive_checker",
        "groupId": "beodeul:ter_archive_checker",
        "ko": "버들항 마도서고 체커 대리석",
        "brushTitle": "체커대리석",
        "description": "차분한 회백·청회색 사선 다이아몬드 결이 맞물린 마도서고·회랑 체커 대리석 타일 바닥(4×4 심리스 + 47-블롭 경계).",
        "isLiquid": False,
        "frames": 1,
        "edgeStyle": "ground",
        "maker": make_ter_archive_checker,
        "tags": ["ground", "바닥", "마도서고", "체커", "대리석", "타일", "회랑", "실내외", "checker", "marble"],
        "cfg": {
            "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
            "amp": 1,
            "R": 3.0,
            "seed": 7402,
            "in_mode": "calm",
            "north_face_cols": [("tile", 4), ("kawara", 5)],
            "rim_light_col": ("coolwhite", 2),
            "rim_dark_col": ("tile", 3),
            "inner_shadow_col": ("tile", 4),
        },
    },
    {
        "slug": "ter-glowing-mycelium",
        "id": "bd-v7-ter-glowing-mycelium",
        "autotileId": "beodeul_ter_glowing_mycelium",
        "groupId": "beodeul:ter_glowing_mycelium",
        "ko": "버들항 발광 균사체 숲바닥",
        "brushTitle": "발광균사숲",
        "description": "청록·보랏빛 미세 포자 균사가 그물처럼 얽힌 지하 생태 미궁 이끼 흙바닥(4×4 심리스 + 47-블롭 전환).",
        "isLiquid": False,
        "frames": 1,
        "edgeStyle": "turf",
        "maker": make_ter_glowing_mycelium,
        "tags": ["ground", "grass", "바닥", "균사체", "발광숲", "포자", "미궁숲", "이끼흙", "mycelium", "spore"],
        "cfg": {
            "inset": {"N": 3, "E": 3, "S": 3, "W": 3},
            "amp": 2,
            "R": 4.4,
            "seed": 7403,
            "tuft_shadow": ("midori", 3),
            "tuft_tip": ("teal", 3),
        },
    },
    {
        "slug": "ter-labyrinth-moss-slab",
        "id": "bd-v7-ter-labyrinth-moss-slab",
        "autotileId": "beodeul_ter_labyrinth_moss_slab",
        "groupId": "beodeul:ter_labyrinth_moss_slab",
        "ko": "버들항 고대 미궁 이끼석판",
        "brushTitle": "미궁이끼돌",
        "description": "세월의 실금과 청록 이끼가 틈새마다 내려앉은 고대 지하 미궁 중명도 점판암 석판 바닥(4×4 심리스 + 47-블롭 경계).",
        "isLiquid": False,
        "frames": 1,
        "edgeStyle": "ground",
        "maker": make_ter_labyrinth_moss_slab,
        "tags": ["ground", "바닥", "미궁", "던전바닥", "이끼석판", "점판암", "유적돌", "labyrinth", "flagstone"],
        "cfg": {
            "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 3.8,
            "seed": 7404,
            "in_mode": "calm",
            "north_face_cols": [("flagstone", 2), ("ibushi", 3)],
            "rim_light_col": ("moss", 3),
            "rim_dark_col": ("lawn", 1),
            "inner_shadow_col": ("flagstone", 2),
        },
    },
    {
        "slug": "ter-carnivore-vine-turf",
        "id": "bd-v7-ter-carnivore-vine-turf",
        "autotileId": "beodeul_ter_carnivore_vine_turf",
        "groupId": "beodeul:ter_carnivore_vine_turf",
        "ko": "버들항 식충 덩굴 수풀바닥",
        "brushTitle": "식충덩굴밭",
        "description": "다물린 붉은 꽃봉오리와 굵은 나무뿌리 덩굴이 촘촘히 얽힌 미궁 식물층 수풀바닥(4×4 심리스 + 47-블롭 전환).",
        "isLiquid": False,
        "frames": 1,
        "edgeStyle": "turf",
        "maker": make_ter_carnivore_vine_turf,
        "tags": ["grass", "ground", "바닥", "식충식물", "덩굴", "수풀", "미궁식물", "뿌리", "vine", "jungle"],
        "cfg": {
            "inset": {"N": 3, "E": 3, "S": 3, "W": 3},
            "amp": 2,
            "R": 4.5,
            "seed": 7405,
            "tuft_shadow": ("wood", 3),
            "tuft_tip": ("lawn", 3),
        },
    },
    {
        "slug": "ter-abyss-basalt-ledge",
        "id": "bd-v7-ter-abyss-basalt-ledge",
        "autotileId": "beodeul_ter_abyss_basalt_ledge",
        "groupId": "beodeul:ter_abyss_basalt_ledge",
        "ko": "버들항 대공동 현무암 암반",
        "brushTitle": "대공동암반",
        "description": "수직 대공동 절벽과 심층 화산 지대에 펼쳐진 육각 주상절리 암청회색 현무암 암반 바닥(4×4 심리스 + 47-블롭 경계).",
        "isLiquid": False,
        "frames": 1,
        "edgeStyle": "ground",
        "maker": make_ter_abyss_basalt_ledge,
        "tags": ["ground", "바닥", "대공동", "현무암", "주상절리", "암반", "절벽바닥", "basalt", "abyss"],
        "cfg": {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.0,
            "seed": 7406,
            "in_mode": "calm",
            "north_face_cols": [("kawara", 1), ("kuro", 3)],
            "rim_light_col": ("kawara", 3),
            "rim_dark_col": ("kuro", 2),
            "inner_shadow_col": ("kawara", 1),
        },
    },
    {
        "slug": "ter-abyss-flower-carpet",
        "id": "bd-v7-ter-abyss-flower-carpet",
        "autotileId": "beodeul_ter_abyss_flower_carpet",
        "groupId": "beodeul:ter_abyss_flower_carpet",
        "ko": "버들항 심연 영원향 꽃융단",
        "brushTitle": "심연꽃융단",
        "description": "심층 대공동과 고요한 성역 바닥에 군생하는 은백·청백 발광 들꽃 융단(4×4 심리스 + 47-블롭 전환).",
        "isLiquid": False,
        "frames": 1,
        "edgeStyle": "turf",
        "maker": make_ter_abyss_flower_carpet,
        "tags": ["grass", "바닥", "꽃밭", "꽃융단", "은백꽃", "발광꽃", "대공동", "성소꽃밭", "flowerbed"],
        "cfg": {
            "inset": {"N": 3, "E": 3, "S": 3, "W": 3},
            "amp": 2,
            "R": 4.5,
            "seed": 7407,
            "tuft_shadow": ("teal", 4),
            "tuft_tip": ("coolwhite", 4),
        },
    },
    {
        "slug": "ter-trench-mud-track",
        "id": "bd-v7-ter-trench-mud-track",
        "autotileId": "beodeul_ter_trench_mud_track",
        "groupId": "beodeul:ter_trench_mud_track",
        "ko": "버들항 변경 전장 참호 진흙",
        "brushTitle": "전장진흙길",
        "description": "깊게 패인 수레 바큇자국과 빗물 웅덩이 위로 나무 판자 디딤목이 놓인 변경 용병 전장 진흙길(4×4 심리스 + 47-블롭 경계).",
        "isLiquid": False,
        "frames": 1,
        "edgeStyle": "ground",
        "maker": make_ter_trench_mud_track,
        "tags": ["ground", "바닥", "진흙길", "참호", "전장", "변경", "용병", "수레길", "mud", "trench"],
        "cfg": {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.2,
            "seed": 7408,
            "in_mode": "calm",
            "north_face_cols": [("soil", 1), ("darkwood", 4)],
            "rim_light_col": ("cedar", 2),
            "rim_dark_col": ("soil", 1),
            "inner_shadow_col": ("soil", 1),
        },
    },
    {
        "slug": "ter-citadel-ash-brick",
        "id": "bd-v7-ter-citadel-ash-brick",
        "autotileId": "beodeul_ter_citadel_ash_brick",
        "groupId": "beodeul:ter_citadel_ash_brick",
        "ko": "버들항 단죄 성채 잿빛벽돌",
        "brushTitle": "잿빛돌벽돌",
        "description": "고딕 대성당과 교단 성채 안뜰에 정교하게 물려 깔린 차분한 청회색 헤링본 돌벽돌 포장(4×4 심리스 + 47-블롭 경계).",
        "isLiquid": False,
        "frames": 1,
        "edgeStyle": "ground",
        "maker": make_ter_citadel_ash_brick,
        "tags": ["ground", "바닥", "성채", "대성당", "잿빛벽돌", "헤링본", "돌벽돌", "포장길", "herringbone", "brick"],
        "cfg": {
            "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
            "amp": 1,
            "R": 3.4,
            "seed": 7409,
            "in_mode": "calm",
            "north_face_cols": [("pavement", 2), ("kawara", 4)],
            "rim_light_col": ("steel", 4),
            "rim_dark_col": ("kawara", 3),
            "inner_shadow_col": ("pavement", 2),
        },
    },
    {
        "slug": "ter-misty-moor-heather",
        "id": "bd-v7-ter-misty-moor-heather",
        "autotileId": "beodeul_ter_misty_moor_heather",
        "groupId": "beodeul:ter_misty_moor_heather",
        "ko": "버들항 안개 황야 보라억새",
        "brushTitle": "보라억새밭",
        "description": "안개 낀 변방 황야의 이탄 풀밭 위로 차분한 보랏빛 헤더 꽃덤불과 마른 억새가 일렁이는 들판(4×4 심리스 + 47-블롭 전환).",
        "isLiquid": False,
        "frames": 1,
        "edgeStyle": "turf",
        "maker": make_ter_misty_moor_heather,
        "tags": ["grass", "바닥", "안개황야", "보라억새", "헤더", "억새밭", "황무지", "moor", "heather"],
        "cfg": {
            "inset": {"N": 3, "E": 3, "S": 3, "W": 3},
            "amp": 2,
            "R": 4.5,
            "seed": 7410,
            "tuft_shadow": ("moss", 2),
            "tuft_tip": ("pink", 3),
        },
    },
    {
        "slug": "ter-ancient-bronze-plate",
        "id": "bd-v7-ter-ancient-bronze-plate",
        "autotileId": "beodeul_ter_ancient_bronze_plate",
        "groupId": "beodeul:ter_ancient_bronze_plate",
        "ko": "버들항 태고 기계유적 동판",
        "brushTitle": "유적청동판",
        "description": "푸른 녹청이 낀 황동·청동 리벳과 기하학 도관 홈이 정밀하게 파인 태고 기계유적 동판 바닥(4×4 심리스 + 47-블롭 경계).",
        "isLiquid": False,
        "frames": 1,
        "edgeStyle": "ground",
        "maker": make_ter_ancient_bronze_plate,
        "tags": ["ground", "바닥", "기계유적", "태고유적", "청동판", "동판", "녹청", "리벳", "bronze", "clockwork"],
        "cfg": {
            "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
            "amp": 1,
            "R": 3.2,
            "seed": 7411,
            "in_mode": "calm",
            "north_face_cols": [("straw", 1), ("cha", 4)],
            "rim_light_col": ("yellow", 2),
            "rim_dark_col": ("midori", 3),
            "inner_shadow_col": ("straw", 1),
        },
    },
    {
        "slug": "ter-golden-cobble-road",
        "id": "bd-v7-ter-golden-cobble-road",
        "autotileId": "beodeul_ter_golden_cobble_road",
        "groupId": "beodeul:ter_golden_cobble_road",
        "ko": "버들항 황금향 금빛 포석길",
        "brushTitle": "황금포석길",
        "description": "성곽 도시 전체가 황금빛으로 변성된 듯 은은한 황동·순금 광택이 감도는 마름돌 포석 도로(4×4 심리스 + 47-블롭 경계).",
        "isLiquid": False,
        "frames": 1,
        "edgeStyle": "ground",
        "maker": make_ter_golden_cobble_road,
        "tags": ["ground", "바닥", "황금향", "금빛길", "황금포석", "황동돌길", "성곽도로", "golden", "cobble"],
        "cfg": {
            "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
            "amp": 1,
            "R": 3.5,
            "seed": 7412,
            "in_mode": "calm",
            "north_face_cols": [("straw", 3), ("yellow", 3)],
            "rim_light_col": ("yellow", 4),
            "rim_dark_col": ("straw", 2),
            "inner_shadow_col": ("straw", 3),
        },
    },
    {
        "slug": "ter-frost-tundra-scree",
        "id": "bd-v7-ter-frost-tundra-scree",
        "autotileId": "beodeul_ter_frost_tundra_scree",
        "groupId": "beodeul:ter_frost_tundra_scree",
        "ko": "버들항 북방 빙하 자갈설원",
        "brushTitle": "빙하자갈밭",
        "description": "창백한 빙하 얼음 결정과 서리 낀 잔자갈이 고원 눈결 속에 섞인 북방 동토층 바닥(4×4 심리스 + 47-블롭 경계).",
        "isLiquid": False,
        "frames": 1,
        "edgeStyle": "ground",
        "maker": make_ter_frost_tundra_scree,
        "tags": ["ground", "바닥", "설원", "빙하", "자갈설원", "동토", "북방고원", "얼음자갈", "tundra", "glacier"],
        "cfg": {
            "inset": {"N": 3, "E": 3, "S": 2, "W": 3},
            "amp": 2,
            "R": 4.2,
            "seed": 7413,
            "in_mode": "calm",
            "north_face_cols": [("kawara", 5), ("tile", 5)],
            "rim_light_col": ("coolwhite", 3),
            "rim_dark_col": ("kawara", 4),
            "inner_shadow_col": ("kawara", 5),
        },
    },
    {
        "slug": "ter-obsidian-altar-tile",
        "id": "bd-v7-ter-obsidian-altar-tile",
        "autotileId": "beodeul_ter_obsidian_altar_tile",
        "groupId": "beodeul:ter_obsidian_altar_tile",
        "ko": "버들항 심연 흑요석 제단바닥",
        "brushTitle": "흑요석제단",
        "description": "자주빛 미세 마력 결이 은은하게 맥동하는 다듬은 암흑 흑요암 의식 제단 판석 바닥(4×4 심리스 + 47-블롭 경계).",
        "isLiquid": False,
        "frames": 1,
        "edgeStyle": "ground",
        "maker": make_ter_obsidian_altar_tile,
        "tags": ["ground", "바닥", "흑요석", "제단바닥", "심연", "암흑신전", "마력결", "obsidian", "altar"],
        "cfg": {
            "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
            "amp": 1,
            "R": 3.4,
            "seed": 7414,
            "in_mode": "calm",
            "north_face_cols": [("kuro", 1), ("pavement", 1)],
            "rim_light_col": ("pink", 1),
            "rim_dark_col": ("ink", 0),
            "inner_shadow_col": ("kuro", 1),
        },
    },
    # --- B. 4 Animated 8-Frame @ 8fps Fantasy Liquids (`passable: false`) ---
    {
        "slug": "liquid-dungeon-canal",
        "id": "bd-v7-liquid-dungeon-canal",
        "autotileId": "beodeul_liquid_dungeon_canal",
        "groupId": "beodeul:liquid_dungeon_canal",
        "ko": "버들항 미궁 지하 수로물",
        "brushTitle": "미궁수로물",
        "description": "다듬은 석조 연석 아래로 어두운 청록 잔물결과 수면 파문이 8프레임으로 흐르는 지하 미궁 수로(지나갈 수 없음).",
        "isLiquid": True,
        "frames": LIQUID_FRAMES,
        "edgeStyle": "liquid",
        "maker": make_liquid_dungeon_canal,
        "tags": ["water", "물", "수로", "지하수로", "미궁물", "던전수로", "운하", "canal", "dungeon_water"],
        "cfg": {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 1,
            "R": 3.8,
            "seed": 7415,
            "bank_top_col": ("ibushi", 4),
            "bank_face_cols": [("ibushi", 2), ("kawara", 1)],
            "wet_rim_col": ("teal", 1),
            "shallow_col": ("teal", 2),
            "foam_col": ("glass", 4),
        },
    },
    {
        "slug": "liquid-acid-slime",
        "id": "bd-v7-liquid-acid-slime",
        "autotileId": "beodeul_liquid_acid_slime",
        "groupId": "beodeul:liquid_acid_slime",
        "ko": "버들항 산성 소화 점액",
        "brushTitle": "산성점액물",
        "description": "연두·황록 기포가 8프레임으로 부풀어 터지는 미궁 거대 생물 내벽·연금 실험실 산성 점액 웅덩이(지나갈 수 없음).",
        "isLiquid": True,
        "frames": LIQUID_FRAMES,
        "edgeStyle": "liquid",
        "maker": make_liquid_acid_slime,
        "tags": ["water", "물", "산성", "점액", "슬라임", "연금웅덩이", "독액", "던전액체", "acid", "slime"],
        "cfg": {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.3,
            "seed": 7416,
            "bank_top_col": ("moss", 3),
            "bank_face_cols": [("moss", 1), ("foliage", 1)],
            "wet_rim_col": ("foliage", 3),
            "shallow_col": ("foliage", 4),
            "foam_col": ("foliage", 6),
        },
    },
    {
        "slug": "liquid-moonlit-mirror",
        "id": "bd-v7-liquid-moonlit-mirror",
        "autotileId": "beodeul_liquid_moonlit_mirror",
        "groupId": "beodeul:liquid_moonlit_mirror",
        "ko": "버들항 은빛 달빛 거울호수",
        "brushTitle": "달빛거울물",
        "description": "고요한 남색 밤하늘 수면 위로 은백 달빛 윤슬이 8프레임으로 잔잔히 일렁이는 성소 거울호수(지나갈 수 없음).",
        "isLiquid": True,
        "frames": LIQUID_FRAMES,
        "edgeStyle": "liquid",
        "maker": make_liquid_moonlit_mirror,
        "tags": ["water", "물", "거울호수", "달빛물", "성소호수", "밤호수", "은빛수면", "moonlit", "mirror_lake"],
        "cfg": {
            "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
            "amp": 1,
            "R": 4.0,
            "seed": 7417,
            "bank_top_col": ("coolwhite", 3),
            "bank_face_cols": [("kawara", 4), ("navy", 2)],
            "wet_rim_col": ("navy", 2),
            "shallow_col": ("navy", 4),
            "foam_col": ("coolwhite", 4),
        },
    },
    {
        "slug": "liquid-crimson-eclipse",
        "id": "bd-v7-liquid-crimson-eclipse",
        "autotileId": "beodeul_liquid_crimson_eclipse",
        "groupId": "beodeul:liquid_crimson_eclipse",
        "ko": "버들항 붉은 일식 심연수",
        "brushTitle": "붉은일식수",
        "description": "검붉은 심연 파문과 심홍빛 일식 반사광이 8프레임으로 동심원을 그리며 번지는 다크판타지 의식 수면(지나갈 수 없음).",
        "isLiquid": True,
        "frames": LIQUID_FRAMES,
        "edgeStyle": "liquid",
        "maker": make_liquid_crimson_eclipse,
        "tags": ["water", "물", "일식", "붉은물", "심연수", "의식수면", "다크판타지", "crimson", "eclipse"],
        "cfg": {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.2,
            "seed": 7418,
            "bank_top_col": ("pavement", 1),
            "bank_face_cols": [("ink", 1), ("maple", 0)],
            "wet_rim_col": ("maple", 1),
            "shallow_col": ("maple", 3),
            "foam_col": ("red", 4),
        },
    },
]


def main() -> None:
    for d in (PIECES_DIR, FRAMES_DIR, AUTOTILE_DIR, ASSEMBLED_DIR):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)

    out_grass = Image.open(V2_PIECES_DIR / "bd-v2-ter-meadow-grass.png").convert("RGBA")
    manifest_entries: list[dict[str, object]] = []

    for spec in TERRAIN_SPECS:
        tid = str(spec["id"])
        slug = str(spec["slug"])
        ko = str(spec["ko"])
        brush_title = str(spec["brushTitle"])
        if len(brush_title) > 6:
            raise ValueError(f"{tid}: brushTitle {brush_title!r} exceeds 6 Korean chars")
        is_liquid = bool(spec["isLiquid"])
        n_frames = int(spec["frames"])  # type: ignore[arg-type]
        maker: Callable[[], list[Canvas]] = spec["maker"]  # type: ignore[assignment]
        cfg: dict[str, object] = spec["cfg"]  # type: ignore[assignment]
        edge_style = str(spec["edgeStyle"])

        frames_cv = maker()
        if len(frames_cv) != n_frames:
            raise RuntimeError(f"{tid}: expected {n_frames} frames, got {len(frames_cv)}")

        # 1) Save & strictly verify master 64x64 piece(s) via ogv2_craft_v7
        #    Static walkable terrains enforce strict terrain_mode (max_oklab_dl<=20.0, max_adj_dl<=3.2)
        save_v7_piece(
            tid,
            frames_cv,
            4,
            4,
            bucket="terrains",
            rep_frame=0,
            terrain_mode=not is_liquid,
        )
        rep_piece = verify_sprite(PIECES_DIR / f"{tid}.png", PALETTE_OBJ, forbid_pure_black=True)
        if not rep_piece.ok or rep_piece.opaque_pixels != 4096:
            raise RuntimeError(f"{tid}: canonical piece failed full-bleed check: {rep_piece}")

        # 2) Synthesize 62-cell (`b00..b15` + 46 edge masks) autotiles + 288x240 showcase sheet
        at_root = AUTOTILE_DIR / tid
        if not is_liquid:
            piece_p = PIECES_DIR / f"{tid}.png"
            if edge_style == "turf":
                cells, bodies_16, sheet = _synthesize_feathered_turf(tid, piece_p, out_grass, cfg)
            else:
                res = AT.synthesize_autotile_set(tid, piece_p, out_grass, cfg)
                cells, bodies_16, sheet = res.cells, res.bodies_16, res.sample_sheet
            _save_62_cells(at_root, cells, bodies_16)
            asm_path = ASSEMBLED_DIR / f"{tid}.png"
            sheet.save(asm_path, optimize=True)
        else:
            frame_paths = [FRAMES_DIR / f"{tid}-f{f}.png" for f in range(n_frames)]
            frames_res = _synthesize_animated_liquid(tid, frame_paths, out_grass, cfg)
            for f, (cells, bodies_16, sheet) in enumerate(frames_res):
                _save_62_cells(at_root / f"f{f}", cells, bodies_16)
                if f == 0:
                    asm_path = ASSEMBLED_DIR / f"{tid}.png"
                    sheet.save(asm_path, optimize=True)

        rep_asm = verify_sprite(ASSEMBLED_DIR / f"{tid}.png", PALETTE_OBJ, forbid_pure_black=True)
        if not rep_asm.ok or rep_asm.opaque_pixels != 288 * 240:
            raise RuntimeError(f"{tid}: assembled preview failed verify: {rep_asm}")

        print(
            f"  [autotile-ok] {tid:32s} brush={brush_title:6s} "
            f"dL={rep_piece.oklab_dl_span:5.2f} adj={rep_piece.adj_oklab_dl:4.2f} "
            f"cells={'8x62' if is_liquid else '62'}"
        )

        manifest_entries.append(
            {
                "id": tid,
                "slug": slug,
                "autotileId": spec["autotileId"],
                "groupId": spec["groupId"],
                "ko": ko,
                "brushTitle": brush_title,
                "description": spec["description"],
                "isLiquid": is_liquid,
                "passable": not is_liquid,
                "frames": n_frames,
                "fps": LIQUID_FPS if is_liquid else 0,
                "tags": spec["tags"],
            }
        )

    manifest_doc = {
        "version": 1,
        "worker": "W04",
        "count": len(manifest_entries),
        "terrains": manifest_entries,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nCompleted {len(manifest_entries)} W04 terrains -> {MANIFEST_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
