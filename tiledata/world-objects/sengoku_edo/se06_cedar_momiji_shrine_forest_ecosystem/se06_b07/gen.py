#!/usr/bin/env python3
"""SE06 se06_b07 generator — Sengoku Edo Cedar, Momiji & Shrine Forest Ecosystem (5 sprites).

Items:
  1. se-w06-fauna-hotaru-iris    (32x32, 2x2, A): 3/4 waterside iris blades with violet blooms & hovering golden fireflies.
  2. se-w06-craft-takibi-bonfire (32x32, 2x2, B): 3/4 stone-ringed mountain bonfire burning with warm flickering orange-gold flames.
  3. se-w06-rock-gorinto-pagoda  (32x48, 2x3, B): 3/4 stacked 5-element mossy granite memorial tower nestled among ferns.
  4. se-w06-log-bamboo-bundle    (48x32, 3x2, B): 3/4 neatly tied bundle of harvested green bamboo culms resting on mossy stones.
  5. se-w06-stump-moss-hollow    (32x32, 2x2, B): 3/4 hollow cedar stump carpeted inside and out with soft green moss.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky cluster pad (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def pebble_34(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str = "stone", *, lit_boost: int = 0) -> None:
    """Sculpt a chunky 3/4 river boulder/stone with ~45% horizontal top plane & shaded front."""
    n = c.ramp_len(mat) - 1
    top_h = max(2, h // 2)
    for dy in range(h):
        inset = 1 if (dy in (0, h - 1) and w >= 4) else 0
        rx0, rw = x + inset, max(2, w - inset * 2)
        if dy < top_h:
            c.HL(rx0, y + dy, rw, mat, min(n, (4 if dy == 0 else 5) + lit_boost))
            c.P(rx0 + rw - 1, y + dy, mat, max(1, 3 + lit_boost))
        elif dy == top_h:
            c.HL(rx0, y + dy, rw, mat, max(1, 3 + lit_boost))
            c.P(rx0 + rw - 1, y + dy, mat, 2)
        else:
            c.HL(rx0, y + dy, rw, mat, 2 if dy < h - 1 else 1)
            c.P(rx0 + rw - 1, y + dy, mat, 0 if dy == h - 1 else 1)


def moss_cushion(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "moss",
    sec_mat: str = "foliage",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt a velvety 3/4 moss dome out of stepped 2-4px tufts."""
    mask: set[tuple[int, int]] = set()
    for dy in range(-ry, ry + 1):
        ny = dy / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.85))))
        if span < 1:
            continue
        jl = h32(dy + ry, 1, seed) % 2
        jr = h32(dy + ry, 2, seed) % 2
        for x in range(cx - span + jl, cx + span - jr + 1):
            mask.add((x, cy + dy))
    for ox in range(-rx + 1, rx - 1, 3):
        for dx in range(2):
            mask.add((cx + ox + dx, cy + ry))

    nm, ns = c.ramp_len(main_mat) - 1, c.ramp_len(sec_mat) - 1
    for x, y in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = (x + seed) // 2, (y + seed) // 2
        use_sec = h32(bx, by, seed + 19) % 3 == 0
        mat = sec_mat if use_sec else main_mat
        rmax = ns if use_sec else nm
        lit = -0.55 * nx - 0.78 * ny + ((h32(bx, by, seed + 7) % 3) - 1) * 0.16
        if (x, y + 1) not in mask and ny > 0.25:
            t = min(rmax, shd_t)
        elif lit > 0.36:
            t = min(rmax, top_t)
        elif lit > 0.04:
            t = min(rmax, max(shd_t + 1, top_t - 1))
        elif lit > -0.32:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, shd_t)
        c.P(x, y, mat, max(0, t))


def iris_blade(c: MaterialCanvas, pts: list[tuple[int, int, int]], mat: str, lit_t: int, mid_t: int, shd_t: int) -> None:
    """Paint a chunky 2-4px sword-like curving iris leaf blade [(y, x, width), ...]."""
    for idx, (py, px, bw) in enumerate(pts):
        if bw <= 2:
            c.P(px, py, mat, lit_t)
            c.P(px + 1, py, mat, shd_t if idx > len(pts) // 2 else mid_t)
        elif bw == 3:
            c.P(px, py, mat, lit_t)
            c.P(px + 1, py, mat, mid_t)
            c.P(px + 2, py, mat, shd_t)
        else:
            c.HL(px, py, 2, mat, lit_t)
            c.P(px + 2, py, mat, mid_t)
            c.HL(px + 3, py, bw - 3, mat, shd_t)


def stepped_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int) -> None:
    """Grounded 2px opaque contact shadow broken into 2-3px ink clusters so sprites keep fl <= 0.04."""
    c.foot_shadow(x, y, w, h=2, mat="ink", t=0)
    for py in (y, y + 1):
        for px in range(x, x + w):
            if c.get(px, py) == ("ink", 0):
                band = (px - x) // 4
                if (px - x) < 4 or (px - x) >= w - 4 or band % 3 == 1:
                    c.P(px, py, "ink", 1)


def polish_clusters_and_selout(c: MaterialCanvas, *, preserve_mats: set[str] | None = None) -> None:
    """Absorb isolated 1px speckles into >=2px clusters and apply directional 45-deg top-left sel-out."""
    keep = preserve_mats or set()
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in ("ink", *keep):
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    ys = [y for y in range(c.h) for x in range(c.w) if snap[y][x] is not None]
    if not ys:
        return
    y_mid = (min(ys) + max(ys)) * 0.50
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] in ("ink", *keep):
                continue
            mat, tone = cell
            up = y == 0 or snap[y - 1][x] is None
            dn = y == c.h - 1 or snap[y + 1][x] is None
            lf = x == 0 or snap[y][x - 1] is None
            rt = x == c.w - 1 or snap[y][x + 1] is None
            if not (up or dn or lf or rt):
                continue
            rmax = c.ramp_len(mat) - 1
            if dn and not up:
                c.P(x, y, mat, min(tone, 0 if y >= max(ys) - 3 else 1))
            elif rt and not up and y > y_mid:
                c.P(x, y, mat, min(tone, 1))
            elif (up or lf) and y < y_mid and x < c.w * 0.68:
                c.P(x, y, mat, max(tone, min(rmax - 1, 3)))


def draw_iris_bloom_34(c: MaterialCanvas, cx: int, cy: int) -> None:
    """Sculpt a 3/4 three-petal Japanese Hanashobu violet-lavender iris flower (7x5 px)."""
    # Drooping outer violet-indigo fall petals + lavender-pink upper standards + golden nectar signal
    c.HL(cx - 2, cy + 1, 2, "navy", 5)
    c.HL(cx - 3, cy + 2, 3, "navy", 4)
    c.HL(cx + 1, cy + 1, 2, "navy", 4)
    c.HL(cx + 1, cy + 2, 3, "navy", 3)
    c.HL(cx - 1, cy + 3, 3, "navy", 2)
    # Upright lavender-pink inner standard petals catching top-left sun
    c.HL(cx - 1, cy - 1, 2, "pink", 4)
    c.HL(cx - 1, cy, 3, "pink", 3)
    # Golden nectar throat streak
    c.HL(cx - 1, cy + 1, 2, "yellow", 4)


def draw_firefly_mote(c: MaterialCanvas, x: int, y: int) -> None:
    """Paint a chunky 3x2 / 2x2 hovering golden firefly (*hotaru*) with bright `yellow` 5 core."""
    c.R(x, y, 2, 2, "yellow", 5)
    c.P(x + 2, y, "yellow", 4)
    c.P(x + 2, y + 1, "orange", 4)


def build_fauna_hotaru_iris(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-fauna-hotaru-iris (32x32): 3/4 waterside iris blades with violet blooms & golden fireflies."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Rear cool-emerald sweetflag & iris blades
    for bl in (
        [(8, 6, 2), (9, 6, 2), (10, 7, 3), (11, 7, 3), (12, 8, 3), (13, 8, 3), (14, 9, 3), (15, 9, 3), (16, 10, 3), (17, 10, 3), (18, 11, 3), (19, 11, 3), (20, 11, 3), (21, 11, 3)],
        [(6, 16, 2), (7, 16, 2), (8, 16, 3), (9, 15, 3), (10, 15, 3), (11, 15, 3), (12, 15, 3), (13, 15, 3), (14, 15, 3), (15, 15, 3), (16, 15, 3), (17, 15, 3), (18, 15, 3), (19, 15, 3), (20, 15, 3)],
        [(9, 25, 2), (10, 24, 3), (11, 24, 3), (12, 23, 3), (13, 22, 3), (14, 22, 3), (15, 21, 3), (16, 21, 3), (17, 20, 3), (18, 20, 3), (19, 20, 3), (20, 20, 3)],
    ):
        iris_blade(c, bl, "midori", 4, 3, 1)

    # 2. Wet waterside pebbles, tiny blue water pocket & damp mossy bank base (y=20..28)
    c.R(10, 24, 12, 4, "blue", 3)
    c.HL(12, 25, 7, "blue", 4)
    pebble_34(c, 4, 21, 6, 5, "ibushi")
    pebble_34(c, 21, 22, 7, 5, "stone")

    # 3. Foreground arching emerald sword-like iris leaves (chunky 2-4px blades)
    for bl in (
        [(13, 3, 2), (14, 4, 3), (15, 5, 3), (16, 6, 3), (17, 7, 4), (18, 8, 4), (19, 9, 3), (20, 9, 3), (21, 10, 3), (22, 10, 3)],
        [(4, 10, 2), (5, 10, 2), (6, 10, 3), (7, 11, 3), (8, 11, 3), (9, 11, 3), (10, 11, 4), (11, 12, 4), (12, 12, 4), (13, 12, 3), (14, 12, 3), (15, 12, 3), (16, 13, 3), (17, 13, 3), (18, 13, 3), (19, 13, 3), (20, 13, 3), (21, 13, 3)],
        [(5, 20, 2), (6, 20, 3), (7, 19, 3), (8, 19, 3), (9, 19, 3), (10, 18, 4), (11, 18, 4), (12, 18, 4), (13, 18, 3), (14, 17, 3), (15, 17, 3), (16, 17, 3), (17, 17, 3), (18, 17, 3), (19, 17, 3), (20, 17, 3), (21, 17, 3)],
        [(13, 28, 2), (14, 27, 3), (15, 26, 3), (16, 25, 3), (17, 24, 4), (18, 23, 4), (19, 22, 3), (20, 22, 3), (21, 21, 3)],
    ):
        iris_blade(c, bl, "foliage", 5, 4, 2)

    # 4. Three sculpted 3/4 violet-lavender Hanashobu iris blossoms
    draw_iris_bloom_34(c, 10, 7)
    draw_iris_bloom_34(c, 19, 5)
    draw_iris_bloom_34(c, 23, 12)

    # 5. Foreground mossy bank cushions & river pebbles
    moss_cushion(c, 9, 23, 4, 2, top_t=5, seed=11)
    moss_cushion(c, 19, 23, 4, 2, top_t=4, seed=12)
    pebble_34(c, 6, 24, 7, 4, "stone")
    pebble_34(c, 17, 25, 7, 4, "kawara")

    polish_clusters_and_selout(c, preserve_mats={"yellow", "orange", "pink", "navy", "blue"})

    # 6. Four hovering golden fireflies (`yellow` 4..5 animation hooks — stamped cleanly after sel-out!)
    for fx, fy in ((4, 6), (14, 2), (25, 6), (6, 16)):
        draw_firefly_mote(c, fx, fy)

    stepped_foot_shadow(c, 5, 28, 21)
    return c


def build_craft_takibi_bonfire(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-craft-takibi-bonfire (32x32): 3/4 stone-ringed mountain bonfire with orange-gold flames."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Scorched ash & glowing crimson-amber charcoal bed + scattered fallen autumn maple leaves (y=15..27)
    c.poly([(6, 19), (16, 16), (26, 19), (27, 24), (16, 27), (5, 24)], lambda x, y: ("darkwood", 1 if (x + y) % 2 else 2))
    # Scattered dry scarlet/orange maple leaves piled around fire ring
    for lx, ly, lmat in ((3, 18, "maple"), (25, 17, "aka"), (3, 23, "red"), (25, 24, "orange"), (13, 26, "maple")):
        stamp_pad(c, lx, ly, 4, 2, lmat, 4)
        c.P(lx, ly, "orange", 4)

    # 2. Rear ring of 3/4 river boulders (with warm inner firelight reflection!)
    pebble_34(c, 7, 14, 6, 4, "stone")
    pebble_34(c, 13, 13, 6, 4, "ibushi")
    pebble_34(c, 19, 14, 6, 4, "stone")
    c.HL(10, 17, 12, "cha", 5)

    # 3. Crisscrossed 3/4 split cedar firewood logs & glowing red-orange ember bed
    # Left-to-right log & right-to-left log
    for k in range(13):
        c.R(8 + k, 18 + k // 3, 3, 2, "wood" if k < 9 else "darkwood", 4 if k < 5 else 2)
        c.R(21 - k, 18 + k // 3, 3, 2, "cedar" if k < 8 else "wood", 4 if k > 7 else 3)
    # Glowing hot charcoal embers at heart of log teepee (`red` + `maple` + `orange`)
    stamp_pad(c, 11, 18, 10, 5, "maple", 3)
    stamp_pad(c, 12, 19, 8, 4, "red", 4)
    stamp_pad(c, 13, 19, 6, 3, "orange", 3)

    # 4. Multi-tongued flickering mountain bonfire flame (`orange` 3..5 + `yellow` 4..5 + `white` 6 hooks!)
    # Outer crimson-orange flame envelope (chunky 2-4px tongues, y=3..20)
    flame_rows = [
        (3, 15, 16, "orange", 4),
        (4, 14, 17, "orange", 4),
        (5, 14, 18, "orange", 4),
        (6, 11, 18, "orange", 4),
        (7, 10, 20, "orange", 4),
        (8, 10, 21, "orange", 3),
        (9, 9, 21, "orange", 4),
        (10, 9, 22, "orange", 3),
        (11, 8, 22, "orange", 4),
        (12, 8, 23, "orange", 3),
        (13, 8, 23, "orange", 3),
        (14, 9, 22, "orange", 3),
        (15, 9, 22, "orange", 3),
        (16, 10, 21, "orange", 2),
        (17, 11, 20, "orange", 2),
    ]
    for fy, x0, x1, fm, ft in flame_rows:
        for fx in range(x0, x1 + 1):
            c.P(fx, fy, fm, ft + (1 if fx < 14 and ft < 4 else (0 if (fx // 3 + fy // 2) % 2 == 0 else -1)))
    # Side flickering flame licks (left & right secondary tongues, >=2px wide!)
    c.R(9, 7, 2, 3, "orange", 4)
    c.R(21, 8, 2, 3, "orange", 4)
    # Bright golden-orange & yellow inner flame tongues (stepped 2-3px tongues, zero flat block!)
    for fy, x0, x1 in ((6, 14, 16), (7, 13, 17), (8, 12, 18), (9, 11, 19), (10, 11, 19), (11, 10, 20), (12, 10, 20), (13, 11, 19), (14, 11, 19), (15, 12, 18)):
        for fx in range(x0, x1 + 1):
            c.P(fx, fy, "orange", 5 if ((fx + fy) // 2) % 2 == 0 else 4)
    for fy, x0, x1 in ((8, 14, 16), (9, 13, 17), (10, 13, 17), (11, 12, 18), (12, 12, 18), (13, 12, 18), (14, 13, 17), (15, 13, 17)):
        for fx in range(x0, x1 + 1):
            c.P(fx, fy, "yellow", 5 if fx <= 15 else 4)
    # Blazing white-hot core at base of flame
    c.R(14, 12, 3, 2, "white", 6)
    c.R(15, 14, 2, 2, "yellow", 5)
    # Rising 2x2 warm ember spark cluster above right tongue (never 1px speckle!)
    c.R(20, 4, 2, 2, "yellow", 4)

    # 5. Foreground 3/4 stone fire-ring boulders (partially overlapping ember bed base!)
    pebble_34(c, 4, 20, 6, 5, "stone")
    pebble_34(c, 9, 23, 6, 5, "ibushi")
    pebble_34(c, 16, 23, 7, 5, "stone")
    pebble_34(c, 22, 20, 6, 5, "flagstone")
    # Warm upward firelight catchlights on top-inner rims of foreground stones
    c.HL(10, 23, 5, "cha", 6)
    c.HL(17, 23, 5, "cha", 6)

    polish_clusters_and_selout(c, preserve_mats={"orange", "yellow", "white", "red"})
    stepped_foot_shadow(c, 5, 28, 22)
    return c


def build_rock_gorinto_pagoda(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-rock-gorinto-pagoda (32x48): 3/4 stacked 5-element mossy granite memorial tower among ferns."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Rear woodland fern fronds framing the stone pagoda
    for pts in (
        [(10, 36), (6, 31), (3, 29)],
        [(22, 36), (26, 31), (29, 30)],
        [(11, 38), (5, 36), (2, 38)],
        [(21, 38), (27, 36), (29, 39)],
    ):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            c.line(x0, y0, x1, y1, "green", 5 if x1 < 16 else 4)
            c.line(x0, y0 + 1, x1, y1 + 1, "foliage", 3 if x1 < 16 else 2)

    # 2. Foundation granite plinth slab (x=6..25, y=37..43)
    c.box3(6, 37, 20, 3, 4, "flagstone", tt=4, ft=2, seed=601)

    # 3. Element 1 — CHI (Earth): Sturdy 3/4 cubic granite block (x=8..23, y=28..38, clear 3px top ledge!)
    c.box3(8, 28, 16, 3, 7, "stone", tt=5, ft=3, seed=602)
    c.R(20, 31, 4, 7, "ibushi", 2)
    # Carved Sanskrit seed-syllable depression on front granite face
    c.R(15, 32, 2, 4, "ibushi", 1)
    c.HL(14, 33, 4, "ibushi", 1)

    # 4. Element 2 — SUI (Water): Plump 3/4 spherical granite drum (cx=16, cy=24, rx=7, ry=5)
    for y in range(19, 29):
        for x in range(9, 24):
            dx = (x - 15.8) / 7.2
            dy = (y - 23.8) / 4.8
            if dx * dx + dy * dy <= 1.02:
                lit = -0.58 * dx - 0.72 * dy
                _, ct = tex_cluster(x, y, "stone", 4, s=605, scale=2, amt=0.35)
                if lit > 0.35:
                    c.P(x, y, "stone", 5)
                elif lit > -0.05:
                    c.P(x, y, "stone", min(5, max(3, ct)))
                elif lit > -0.45:
                    c.P(x, y, "ibushi", 3)
                else:
                    c.P(x, y, "ibushi", 1)
    c.HL(11, 28, 10, "kawara", 1)  # contact shadow crease onto Chi cube

    # 5. Element 3 — KA (Fire): 3/4 four-sloped pyramidal granite roof cap (x=5..26, y=12..20 — wide 3/4 slopes!)
    for ry in range(12, 20):
        u = (ry - 12) / 7.0
        hw = int(round(4 + u * 6.5))
        x0, x1 = 16 - hw, 15 + hw
        for x in range(x0, x1 + 1):
            if ry == 19:
                c.P(x, ry, "kawara", 1 if x >= 16 else 2)
            elif ry == 18:
                c.P(x, ry, "stone" if x < 18 else "ibushi", 6 if x < 16 else 4)
            elif x < 16:
                _, ct = tex_cluster(x, ry, "stone", 5, s=607, scale=2, amt=0.32)
                c.P(x, ry, "stone", ct)
            elif x == 16:
                c.P(x, ry, "stone", 6)
            else:
                _, ct = tex_cluster(x, ry, "ibushi", 3, s=608, scale=2, amt=0.32)
                c.P(x, ry, "ibushi", ct)
    # Upturned eave tips
    c.R(5, 17, 2, 2, "stone", 6)
    c.R(25, 17, 2, 2, "ibushi", 4)

    # 6. Element 4 — FU (Wind): Upturned 3/4 crescent hemisphere bowl (x=11..20, y=8..13)
    c.HL(11, 8, 10, "stone", 5)
    c.HL(12, 8, 6, "stone", 6)
    for ry, x0, x1 in ((9, 11, 20), (10, 11, 20), (11, 12, 19), (12, 13, 18)):
        for x in range(x0, x1 + 1):
            c.P(x, ry, "stone" if x < 16 else "ibushi", 4 if x < 14 else (3 if x < 17 else 2))

    # 7. Element 5 — KU (Void): Pointed sacred *Hoju* jewel finial (x=13..18, y=2..8)
    for ry, x0, x1 in ((2, 15, 16), (3, 14, 17), (4, 13, 18), (5, 13, 18), (6, 13, 18), (7, 14, 17)):
        for x in range(x0, x1 + 1):
            c.P(x, ry, "stone" if x <= 16 else "ibushi", 6 if (x <= 15 and ry <= 5) else (4 if x <= 16 else 2))

    # 8. Asymmetric emerald moss cushions blanketing Ka roof, Chi shoulder & plinth + foreground fern shoots
    moss_cushion(c, 12, 16, 4, 2, top_t=5, seed=611)
    moss_cushion(c, 11, 29, 4, 2, top_t=5, seed=612)
    moss_cushion(c, 21, 38, 4, 2, top_t=4, seed=613)
    moss_cushion(c, 8, 40, 4, 2, top_t=5, seed=614)

    polish_clusters_and_selout(c)
    stepped_foot_shadow(c, 5, 43, 22)
    return c


def draw_bamboo_culm_34(
    c: MaterialCanvas,
    x0: int,
    y0: int,
    length: int,
    *,
    lit_mat: str = "green",
    shd_mat: str = "foliage",
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Paint one horizontal/slightly-angled 4px-thick 3/4 green bamboo culm with hollow cut end & node rings."""
    for k in range(2, length):
        px = x0 + k
        py = y0 - k // 11
        is_node = (k + seed * 3) % 8 == 0
        c.P(px, py, lit_mat, min(c.ramp_len(lit_mat) - 1, lit_t + (1 if is_node else 0)))
        c.P(px, py + 1, lit_mat, mid_t + (1 if not is_node else -1))
        c.P(px, py + 2, shd_mat, mid_t if not is_node else max(0, shd_t))
        c.P(px, py + 3, shd_mat, shd_t)

    # Crisp 3/4 cut hollow bamboo ring cross-section at front-left end (x0..x0+2, y0..y0+3)
    c.R(x0, y0, 3, 4, "yellow", 4)
    c.P(x0, y0, "yellow", 5)
    c.R(x0 + 1, y0 + 1, 1, 2, "darkwood", 1)  # hollow bamboo bore interior
    c.P(x0 + 2, y0 + 3, "cha", 3)


def build_log_bamboo_bundle(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-log-bamboo-bundle (48x32): 3/4 neatly tied bundle of harvested green bamboo culms on mossy stones."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Two 3/4 mossy mountain support stones cradling the harvested bamboo bundle off the wet ground
    pebble_34(c, 10, 21, 9, 6, "stone")
    pebble_34(c, 29, 20, 10, 6, "ibushi")
    moss_cushion(c, 12, 25, 4, 2, top_t=5, seed=701)
    moss_cushion(c, 35, 24, 5, 2, top_t=4, seed=702)

    # 2. Bottom row of 3 harvested jade-green Moso bamboo culms (back-to-front layered 3/4 stack!)
    draw_bamboo_culm_34(c, 7, 15, 35, lit_mat="midori", shd_mat="foliage", lit_t=4, mid_t=3, shd_t=1, seed=1)
    draw_bamboo_culm_34(c, 5, 18, 36, lit_mat="green", shd_mat="foliage", lit_t=4, mid_t=3, shd_t=1, seed=2)
    draw_bamboo_culm_34(c, 8, 20, 35, lit_mat="midori", shd_mat="foliage", lit_t=3, mid_t=2, shd_t=0, seed=3)

    # 3. Upper pyramid tier of 3 sunlit green bamboo culms (forming clear 3/4 horizontal top deck!)
    draw_bamboo_culm_34(c, 8, 11, 34, lit_mat="green", shd_mat="foliage", lit_t=5, mid_t=3, shd_t=1, seed=4)
    draw_bamboo_culm_34(c, 6, 13, 35, lit_mat="green", shd_mat="foliage", lit_t=5, mid_t=4, shd_t=2, seed=5)
    draw_bamboo_culm_34(c, 10, 10, 33, lit_mat="foliage", shd_mat="green", lit_t=6, mid_t=4, shd_t=2, seed=6)

    # 4. Two sturdy braided straw/hemp binding ropes (*wara-nawa*) cinching the bundle tightly!
    for rx in (16, 32):
        ry_top = 10 - (rx - 8) // 11
        for dy in range(13):
            py = ry_top + dy
            c.P(rx, py, "yellow" if dy < 5 else "cha", 5 if dy < 3 else (4 if dy < 9 else 2))
            c.P(rx + 1, py, "cha", 5 if dy < 4 else (3 if dy < 9 else 1))
            c.P(rx + 2, py, "wood", 3 if dy < 5 else 1)
        # Tied square knot on top-front of each rope band
        c.R(rx, ry_top + 2, 3, 2, "yellow", 5)

    # 5. Fresh feathery bamboo leaf sprig left attached near upper-right culm tip
    stamp_pad(c, 39, 6, 5, 2, "green", 5)
    stamp_pad(c, 41, 8, 5, 2, "foliage", 5)
    stamp_pad(c, 38, 9, 4, 2, "green", 4)

    polish_clusters_and_selout(c)
    stepped_foot_shadow(c, 7, 27, 35)
    return c


def build_stump_moss_hollow(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-stump-moss-hollow (32x32): 3/4 hollow cedar stump carpeted inside & out with soft green moss."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Rear higher bark wall & shaded hollow wooden interior cavity (staggered Y-depth 3/4 view INTO stump!)
    # Outer stump cylinder & flared red-cedar buttress roots (x=4..27, y=6..27)
    for y in range(7, 28):
        tf = max(0.0, (y - 9) / 17.0)
        xl = int(round(8 - 4 * tf))
        xr = int(round(23 + 4 * tf))
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1.0, float(xr - xl))
            rib = (x // 2 + y // 3) % 3
            if rib == 1 and y >= 19 and 0.25 < fx < 0.75:
                c.P(x, y, "darkwood", 0 if y % 3 else 1)
            elif fx < 0.26:
                c.P(x, y, "brick" if rib == 0 else "cedar", 4 if rib != 2 else 3)
            elif fx < 0.62:
                c.P(x, y, "wood", 3 if rib != 2 else 2)
            else:
                c.P(x, y, "darkwood", 1 if (fx < 0.86 and rib != 0) else 0)

    # 2. 3/4 Elliptical Rim & Deep Hollow Interior Bowl (cx=15.5, cy=11.0, rx=8.0, ry=4.8)
    for y in range(5, 17):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.0
            dy = (y - 11.0) / 4.8
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d >= 0.66:
                    # Cut sapwood & bark rim thickness
                    c.P(x, y, "floorwood" if dy > 0 else "cedar", 5 if dx + dy < 0.1 else 3)
                else:
                    # Shaded inner wooden cavity back wall (upper half, ribbed) + lush mossy hollow floor (lower half)!
                    if dy < -0.05:
                        c.P(x, y, "darkwood" if (x // 2) % 2 == 0 else "wood", 0 if dx < 0.1 else 1)
                    else:
                        c.P(x, y, "moss" if (x // 2 + y // 2) % 2 == 0 else "foliage", 4 if dx < 0 else 2)

    # Front V-notch break in stump wall (x=14..18, y=14..19) revealing the soft emerald moss bed inside!
    c.R(14, 14, 4, 4, "moss", 4)
    c.R(15, 13, 3, 2, "green", 5)
    c.VL(13, 14, 5, "floorwood", 5)  # sunlit broken wood cheek on left of notch
    c.VL(18, 14, 5, "darkwood", 1)   # shaded broken wood cheek on right of notch

    # Two tiny cream woodland pin-mushrooms nestled inside the mossy hollow
    c.R(14, 11, 2, 2, "cream", 6)
    c.P(15, 13, "cream", 4)
    c.R(17, 12, 2, 2, "cha", 6)

    # 3. Thick velvety moss cushions draped over the upper-left rim, right shoulder & root toes
    moss_cushion(c, 10, 8, 4, 3, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=4, shd_t=1, seed=801)
    moss_cushion(c, 21, 9, 4, 2, main_mat="foliage", sec_mat="moss", top_t=4, mid_t=3, shd_t=1, seed=802)
    moss_cushion(c, 8, 25, 4, 2, main_mat="moss", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=803)
    moss_cushion(c, 22, 25, 4, 2, main_mat="foliage", sec_mat="moss", top_t=4, mid_t=2, shd_t=1, seed=804)

    polish_clusters_and_selout(c, preserve_mats={"cream"})
    stepped_foot_shadow(c, 5, 28, 22)
    return c


BUILDERS = {
    "se-w06-fauna-hotaru-iris": build_fauna_hotaru_iris,
    "se-w06-craft-takibi-bonfire": build_craft_takibi_bonfire,
    "se-w06-rock-gorinto-pagoda": build_rock_gorinto_pagoda,
    "se-w06-log-bamboo-bundle": build_log_bamboo_bundle,
    "se-w06-stump-moss-hollow": build_stump_moss_hollow,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, fn in BUILDERS.items():
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
