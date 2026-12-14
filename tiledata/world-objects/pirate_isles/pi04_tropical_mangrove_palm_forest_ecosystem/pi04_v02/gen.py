#!/usr/bin/env python3
"""pi04_v02 generator — 4 palette-locked 3/4 sibling variants (-v2, -v3) for PI04.

Covers (pirate-isles.json):
  1. pi-w04-rock-basalt-moss-v2    (48x48, formClass=B, decal=False)
  2. pi-w04-rock-basalt-moss-v3    (48x48, formClass=B, decal=False)
  3. pi-w04-water-lagoon-puddle-v2 (32x32, formClass=C, decal=True)  — `blue` water, >=35% trans, 0 foot_shadow
  4. pi-w04-water-lagoon-puddle-v3 (32x32, formClass=C, decal=True)  — `blue` water, >=35% trans, 0 foot_shadow

Enforces exact `basePng` empty 16x16 cell clearing (`fitsWhereBaseFits`) and non-mirrored
distinct geometry assertions against `basePng` and sibling variants.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
CAT_DIR = REPO_ROOT / "tiledata/world-objects/pirate_isles/pi04_tropical_mangrove_palm_forest_ecosystem"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared Sculpting Helpers ─────────────────────────────────────────────────


def cluster_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped >=2px chamfered cluster block (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            c.P(x + dx, y + dy, mat, t)


def grounded_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 7) -> None:
    """Paint an opaque 2px grounded contact shadow in 3-4px ink[0..1] clusters (NEVER used on decals)."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                band = (dx // 4 + dy + seed) % 3
                c.P(px, py, "ink", 0 if (dy == 0 and band != 2) else 1)


def sculpt_basalt_lobe(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str = "kuro",
    *,
    alt_mat: str = "pavement",
    tt: int = 4,
    ft: int = 2,
    seed: int = 1,
) -> None:
    """Sculpt an angular 3/4 volcanic basalt lobe with ~40% flat horizontal top plateau & columnar front."""
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    dp = max(0, ft - 2)

    for dy in range(top_h):
        in_l = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        in_r = 2 if (dy == 0 and w >= 10) else (1 if (dy in (0, top_h - 1) and w >= 6) else 0)
        rw = max(2, w - in_l - in_r)
        for dx in range(rw):
            px, py = x + in_l + dx, y + dy
            bx, by = px // 3, py // 2
            m_use = alt_mat if (h32(bx, by, seed + 5) % 4 == 0) else mat
            base_t = tt + (1 if (dx < rw * 0.42 and dy < top_h - 1) else 0)
            if dx > rw * 0.76:
                base_t = max(1, tt - 1)
            _, ct = tex_cluster(px, py, m_use, min(c.ramp_len(m_use) - 2, base_t), s=seed + 11, scale=3, amt=0.34)
            c.P(px, py, m_use, ct)

    if w >= 5 and top_h >= 2:
        c.HL(x + 1, y + top_h - 1, max(2, (w * 3) // 5), mat, hi)
        if w >= 8:
            c.HL(x + 1 + (w * 3) // 5, y + top_h - 1, max(2, w // 4), alt_mat, min(c.ramp_len(alt_mat) - 1, tt))

    for dy in range(front_h):
        in_l = 1 if (dy >= front_h - 1 and w >= 6) else 0
        in_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        rw = max(2, w - in_l - in_r)
        for dx in range(rw):
            px, py = x + in_l + dx, y + top_h + dy
            col_idx = dx // 4
            frac = dx / max(1, rw - 1)
            m_use = alt_mat if (h32(col_idx, dy // 3, seed + 23) % 3 == 0) else mat
            if dy == 0:
                t = sh
            elif frac < 0.28:
                t = ft + (1 if col_idx % 2 == 0 and dy < front_h - 2 else 0)
            elif frac < 0.68:
                t = ft if (dy + col_idx) % 3 != 0 else sh
            else:
                t = dp if (dy >= front_h // 2 or frac > 0.82) else sh
            if dy == front_h - 1:
                t = min(t, sh if frac < 0.45 else dp)
            c.P(px, py, m_use, max(0, min(c.ramp_len(m_use) - 1, t)))


def paint_jungle_moss(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    bright: bool = True,
    seed: int = 1,
) -> None:
    """Paint a lush multi-toned 3/4 emerald moss cushion with overhanging lip shadow."""
    for dy in range(h):
        in_l = 1 if (dy in (0, h - 1) and w >= 4) else 0
        in_r = 1 if (dy in (0, h - 1) and w >= 5) else 0
        rw = max(2, w - in_l - in_r)
        for dx in range(rw):
            px, py = x + in_l + dx, y + dy
            bx, by = px // 3, py // 2
            m = ("foliage", "green", "moss")[h32(bx, by, seed) % 3]
            if dy == 0 and dx < rw * 0.65:
                t = (5 if m != "foliage" else 6) if bright else 4
            elif dy < h - 1 and dx < rw * 0.55:
                t = 4 if bright else 3
            elif dy == h - 1 or dx >= rw - 1:
                t = 2 if dx < rw // 2 else 1
            else:
                t = 3
            c.P(px, py, m, min(c.ramp_len(m) - 1, t))
    for dx in range(1, max(2, w - 1)):
        qx, qy = x + dx, y + h
        if c.on(qx, qy):
            g = c.get(qx, qy)
            if g and g[0] not in ("foliage", "green", "moss", "pink", "red", "yellow"):
                c.P(qx, qy, g[0], max(0, min(g[1], 1)))


def paint_orchid(c: MaterialCanvas, x: int, y: int, *, magenta: bool = True) -> None:
    """Stamp a chunky 4x4 3/4 tropical island orchid bloom with golden throat."""
    pmat = "pink" if magenta else "red"
    c.HL(x + 1, y, 2, pmat, 5)
    c.P(x, y + 1, pmat, 5)
    c.HL(x + 1, y + 1, 2, "yellow", 5)
    c.P(x + 3, y + 1, pmat, 4)
    c.HL(x, y + 2, 2, pmat, 4)
    c.HL(x + 2, y + 2, 2, pmat, 3)
    c.HL(x + 1, y + 3, 2, "foliage", 2)


def clean_and_selout(c: MaterialCanvas, *, is_decal: bool = False, skip_mats: set[str] | None = None) -> None:
    """Clean isolated 1px noise and apply Derek Yu v3.1 directional sel-out."""
    skips = skip_mats or {"ink", "yellow", "pink", "red", "white", "coolwhite"}
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in skips:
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
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in skips:
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if is_decal:
                if mat in ("blue", "teal", "glass", "white", "coolwhite", "pink"):
                    continue
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 1))
            else:
                if dn_e or (rt_e and not up_e and y > c.h * 0.45):
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 5 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, max(1, tone - 1)))
                elif up_e or lf_e:
                    if x < c.w * 0.65 and y < c.h * 0.55:
                        c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, 3)))


# ── 1. pi-w04-rock-basalt-moss-v2 (48x48, Variant B) ─────────────────────────


def build_rock_basalt_moss_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Tall left-back columnar basalt spire + broad lower-right mossy terrace shelf."""
    c = MaterialCanvas(48, 48, ramps)

    # Back-right low volcanic shoulder (occupies upper-right cell rx=2, ry=0 cleanly)
    sculpt_basalt_lobe(c, 27, 8, 17, 6, 11, "asphalt", alt_mat="kuro", tt=4, ft=2, seed=201)
    # Tall prominent left-center columnar basalt pinnacle (peaks higher on left x=4..26, y=3..27)
    sculpt_basalt_lobe(c, 4, 3, 22, 9, 17, "kuro", alt_mat="ibushi", tt=5, ft=3, seed=213)

    # Stepped mid-left buttress column & wide horizontal mid-right terrace slab
    sculpt_basalt_lobe(c, 3, 20, 16, 6, 14, "pavement", alt_mat="kuro", tt=5, ft=2, seed=227)
    sculpt_basalt_lobe(c, 22, 16, 23, 8, 15, "kuro", alt_mat="pavement", tt=4, ft=2, seed=239)

    # Asymmetric foreground stepped basalt plinths (deepest front slab shifted left-center)
    sculpt_basalt_lobe(c, 8, 28, 19, 6, 8, "kuro", alt_mat="ibushi", tt=5, ft=2, seed=251)
    sculpt_basalt_lobe(c, 26, 30, 17, 5, 7, "asphalt", alt_mat="kuro", tt=3, ft=1, seed=263)

    # Distinct vertical basalt prism fractures
    c.R(14, 13, 2, 13, "asphalt", 0)
    c.R(16, 14, 3, 10, "ibushi", 4)
    c.R(33, 24, 2, 11, "kuro", 0)

    # Draped jungle moss blankets on tall left crown, wide right terrace & base ledges
    paint_jungle_moss(c, 6, 3, 16, 6, bright=True, seed=271)
    paint_jungle_moss(c, 30, 8, 11, 4, bright=False, seed=277)
    paint_jungle_moss(c, 24, 16, 17, 6, bright=True, seed=281)
    paint_jungle_moss(c, 10, 28, 13, 5, bright=True, seed=283)

    # Long hanging 2-3px moss liana vines cascading down left spire face + fern clusters
    c.R(9, 9, 3, 8, "foliage", 4)
    c.R(10, 16, 2, 5, "green", 3)
    c.R(28, 22, 3, 6, "moss", 4)
    cluster_pad(c, 3, 37, 6, 3, "green", 4)
    cluster_pad(c, 37, 38, 6, 3, "foliage", 2)

    # Distinct orchid placement: twin spray on right terrace + scarlet bloom on front-left plinth
    paint_orchid(c, 9, 4, magenta=False)
    paint_orchid(c, 27, 17, magenta=True)
    paint_orchid(c, 33, 18, magenta=True)
    paint_orchid(c, 13, 28, magenta=False)

    clean_and_selout(c, is_decal=False)
    grounded_shadow(c, 3, 40, 10, h=2, seed=4)
    grounded_shadow(c, 9, 42, 19, h=2, seed=9)
    grounded_shadow(c, 27, 42, 16, h=2, seed=13)
    return c


# ── 2. pi-w04-rock-basalt-moss-v3 (48x48, Variant C) ─────────────────────────


def build_rock_basalt_moss_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Split-cleft twin volcanic table boulder with elevated right crag & mossy ravine."""
    c = MaterialCanvas(48, 48, ramps)

    # Elevated back-right volcanic crag peak + lower back-left shelf (opposite mass balance from -v2, non-mirrored!)
    sculpt_basalt_lobe(c, 5, 7, 18, 6, 12, "pavement", alt_mat="kuro", tt=5, ft=2, seed=307)
    sculpt_basalt_lobe(c, 22, 3, 22, 9, 16, "kuro", alt_mat="asphalt", tt=4, ft=2, seed=317)

    # Broad sunlit front-left basalt table slab & right-flank stepped boulder separated by diagonal cleft!
    sculpt_basalt_lobe(c, 3, 17, 21, 9, 15, "kuro", alt_mat="ibushi", tt=5, ft=3, seed=331)
    sculpt_basalt_lobe(c, 26, 18, 19, 8, 15, "pavement", alt_mat="kuro", tt=4, ft=2, seed=347)

    # Deep diagonal volcanic ravine cleft cutting between left table & right crag (x=21..27, y=15..39)
    for step in range(8):
        cx = 21 + (step // 2)
        cy = 16 + step * 3
        c.R(cx, cy, 4, 3, "asphalt", 0)
        c.VL(cx + 4, cy, 3, "stone", 3)

    # Low front-center & flanking volcanic toe stones bridging base
    sculpt_basalt_lobe(c, 5, 31, 15, 5, 6, "ibushi", alt_mat="pavement", tt=4, ft=2, seed=359)
    sculpt_basalt_lobe(c, 19, 32, 13, 5, 6, "kuro", alt_mat="pavement", tt=4, ft=2, seed=367)
    sculpt_basalt_lobe(c, 31, 31, 13, 5, 6, "asphalt", alt_mat="kuro", tt=3, ft=1, seed=379)

    # Lush emerald moss river filling the diagonal ravine saddle & blanketing table tops
    paint_jungle_moss(c, 24, 3, 17, 6, bright=True, seed=383)
    paint_jungle_moss(c, 6, 7, 13, 5, bright=True, seed=389)
    paint_jungle_moss(c, 5, 17, 15, 6, bright=True, seed=397)
    paint_jungle_moss(c, 19, 15, 9, 8, bright=True, seed=401)
    paint_jungle_moss(c, 28, 19, 13, 5, bright=False, seed=409)
    paint_jungle_moss(c, 20, 31, 10, 5, bright=True, seed=419)

    # Jungle fern fronds sprouting out of the central mossy cleft
    cluster_pad(c, 19, 12, 7, 4, "green", 5)
    cluster_pad(c, 22, 23, 6, 4, "foliage", 4)

    # Tropical orchid clusters crowning upper-right crag, central moss saddle & front-left table
    paint_orchid(c, 29, 4, magenta=True)
    paint_orchid(c, 8, 18, magenta=True)
    paint_orchid(c, 21, 17, magenta=False)
    paint_orchid(c, 33, 20, magenta=False)

    clean_and_selout(c, is_decal=False)
    grounded_shadow(c, 5, 41, 15, h=2, seed=6)
    grounded_shadow(c, 19, 43, 14, h=2, seed=10)
    grounded_shadow(c, 31, 41, 13, h=2, seed=14)
    return c


# ── 3. pi-w04-water-lagoon-puddle-v2 (32x32, Variant B, decal=True) ──────────


def build_water_lagoon_puddle_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Diagonal S-kidney turquoise lagoon puddle from upper-left to lower-right (`blue` hook)."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Damp coral-sand & stone rim sculpting an S-curved twin-basin puddle across all 4 quadrants
    rim_rows = [
        (5, 4, 18), (6, 3, 20), (7, 3, 22), (8, 3, 23), (9, 3, 23),
        (10, 4, 22), (11, 5, 22), (12, 6, 23), (13, 8, 25), (14, 9, 27),
        (15, 8, 28), (16, 7, 28), (17, 6, 28), (18, 6, 28), (19, 7, 27),
        (20, 9, 27), (21, 11, 26), (22, 13, 25), (23, 15, 23),
    ]
    for py, x0, x1 in rim_rows:
        for px in range(x0, x1 + 1):
            bx, by = px // 3, py // 2
            m = "straw" if (h32(bx, by, 211) % 2 == 0) else "stone"
            t = 4 if (py < 13 and px < 17) else (3 if py < 20 else 2)
            c.P(px, py, m, t)

    # 2. Horizontal 3/4 Turquoise-Blue Water Interior (`blue` + `teal` hook!)
    water_rows = [
        (7, 5, 19), (8, 5, 21), (9, 5, 21), (10, 6, 20), (11, 7, 20),
        (12, 9, 21), (13, 10, 23), (14, 11, 25), (15, 10, 26), (16, 9, 26),
        (17, 8, 26), (18, 8, 26), (19, 10, 25), (20, 12, 24), (21, 14, 23),
    ]
    for idx, (py, x0, x1) in enumerate(water_rows):
        for px in range(x0, x1 + 1):
            bx, by = px // 3, py // 2
            v = h32(bx, by, 229) % 5
            if idx == 0:
                mat, t = ("blue", 2) if v < 3 else ("teal", 2)
            elif v in (0, 1):
                mat, t = "blue", (4 if idx < 11 else 3)
            elif v == 2:
                mat, t = "blue", 5
            else:
                mat, t = "teal", (4 if v == 3 else 5)
            c.P(px, py, mat, t)

    # Crisp sky reflection streaks in upper-left & lower-right lobes
    c.R(7, 9, 6, 2, "blue", 5)
    c.HL(8, 9, 4, "glass", 6)
    c.HL(9, 10, 3, "coolwhite", 5)
    c.R(16, 16, 7, 2, "teal", 5)
    c.HL(17, 16, 5, "glass", 6)
    c.HL(18, 17, 3, "coolwhite", 5)

    # 3. Sea-moss tufts, white conch shell (upper-right) & pink coral starfish/shell (lower-left)
    cluster_pad(c, 19, 5, 5, 3, "moss", 4)
    c.R(21, 8, 4, 2, "white", 6)
    c.HL(21, 10, 3, "cream", 4)

    cluster_pad(c, 4, 17, 5, 4, "foliage", 4)
    c.HL(5, 17, 3, "green", 5)
    # Chunky coral-pink starfish/shell cluster on lower-left wet sandbar
    c.R(7, 20, 4, 2, "pink", 5)
    c.R(8, 19, 2, 4, "pink", 4)
    c.P(8, 20, "cream", 6)

    clean_and_selout(c, is_decal=True)
    return c


# ── 4. pi-w04-water-lagoon-puddle-v3 (32x32, Variant C, decal=True) ──────────


def build_water_lagoon_puddle_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Three-lobed tidal splash puddle wider at upper-right & lower-left (`blue` hook)."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Damp coral-limestone & sand rim connecting upper-right basin & wider lower-left pool
    rim_rows = [
        (5, 14, 25), (6, 11, 27), (7, 9, 28), (8, 7, 28), (9, 6, 28),
        (10, 6, 27), (11, 7, 26), (12, 8, 24), (13, 6, 23), (14, 5, 24),
        (15, 4, 25), (16, 3, 26), (17, 3, 26), (18, 3, 25), (19, 4, 24),
        (20, 4, 22), (21, 5, 20), (22, 7, 18), (23, 9, 16),
    ]
    for py, x0, x1 in rim_rows:
        for px in range(x0, x1 + 1):
            bx, by = px // 3, py // 2
            m = "stone" if (h32(bx, by, 313) % 2 == 0) else "straw"
            t = 4 if (py < 13 and px < 20) else (3 if py < 20 else 2)
            c.P(px, py, m, t)

    # 2. Horizontal 3/4 Turquoise-Blue Water Interior (`blue` + `teal` hook!)
    water_rows = [
        (7, 12, 26), (8, 9, 26), (9, 8, 26), (10, 8, 25), (11, 9, 24),
        (12, 10, 22), (13, 8, 21), (14, 7, 22), (15, 6, 23), (16, 5, 24),
        (17, 5, 24), (18, 5, 23), (19, 6, 22), (20, 6, 19), (21, 8, 17),
    ]
    for idx, (py, x0, x1) in enumerate(water_rows):
        for px in range(x0, x1 + 1):
            bx, by = px // 3, py // 2
            v = h32(bx, by, 337) % 5
            if idx == 0:
                mat, t = ("blue", 2) if v < 3 else ("teal", 2)
            elif v in (0, 1):
                mat, t = "blue", (4 if idx < 11 else 3)
            elif v == 2:
                mat, t = "blue", 5
            else:
                mat, t = "teal", (4 if v == 3 else 5)
            c.P(px, py, mat, t)

    # Crisp sky reflection streaks in upper-right & lower-left pools
    c.R(15, 9, 7, 2, "blue", 5)
    c.HL(16, 9, 5, "glass", 6)
    c.HL(17, 10, 3, "coolwhite", 5)
    c.R(8, 16, 7, 2, "teal", 5)
    c.HL(9, 16, 5, "glass", 6)
    c.HL(10, 17, 3, "coolwhite", 5)

    # 3. Damp reef pebble, sea-moss tufts & white/pink scallop shells along rim
    cluster_pad(c, 5, 7, 5, 3, "moss", 4)
    c.HL(6, 7, 3, "foliage", 5)
    cluster_pad(c, 22, 18, 5, 4, "pavement", 3)
    c.HL(23, 18, 3, "stone", 5)
    cluster_pad(c, 19, 20, 5, 3, "moss", 3)

    # White & pink coral shells on upper-left & lower-right rims
    c.R(9, 6, 4, 2, "white", 6)
    c.P(12, 7, "pink", 4)
    c.R(16, 21, 4, 2, "white", 6)
    c.HL(16, 23, 3, "cream", 4)
    c.R(13, 22, 3, 2, "pink", 5)

    clean_and_selout(c, is_decal=True)
    return c


# ── `fitsWhereBaseFits` Cell-Mask Clearing & Non-Mirror Validation ───────────


BUILDERS = {
    "pi-w04-rock-basalt-moss-v2": build_rock_basalt_moss_v2,
    "pi-w04-rock-basalt-moss-v3": build_rock_basalt_moss_v3,
    "pi-w04-water-lagoon-puddle-v2": build_water_lagoon_puddle_v2,
    "pi-w04-water-lagoon-puddle-v3": build_water_lagoon_puddle_v3,
}


def apply_base_cell_mask(var_img: Image.Image, base_img: Image.Image, item_id: str) -> Image.Image:
    """Clear any 16x16 cell where basePng has alpha.max()==0 and assert non-mirrored distinctness."""
    base_arr = np.array(base_img.convert("RGBA"), dtype=np.uint8)
    var_arr = np.array(var_img.convert("RGBA"), dtype=np.uint8)
    assert var_arr.shape == base_arr.shape, f"{item_id}: shape mismatch {var_arr.shape} != {base_arr.shape}"
    h, w, _ = base_arr.shape
    for ry in range(h // 16):
        for rx in range(w // 16):
            y0, y1 = ry * 16, (ry + 1) * 16
            x0, x1 = rx * 16, (rx + 1) * 16
            if base_arr[y0:y1, x0:x1, 3].max() == 0:
                var_arr[y0:y1, x0:x1, :] = 0
            else:
                assert var_arr[y0:y1, x0:x1, 3].max() > 0, f"{item_id}: lost occupied 16x16 cell ({rx},{ry})"

    assert not np.array_equal(var_arr, base_arr), f"{item_id} identical to basePng!"
    assert not np.array_equal(var_arr, np.fliplr(base_arr)), f"{item_id} is horizontally mirrored basePng!"
    return Image.fromarray(var_arr, mode="RGBA")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    catalog = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = catalog["batches"]["pi04_v02"]["items"]

    generated: dict[str, np.ndarray] = {}
    by_variant_of: dict[str, list[str]] = {}

    for item in items:
        item_id = item["id"]
        base_png_path = CAT_DIR / item["basePng"]
        base_img = Image.open(base_png_path).convert("RGBA")
        canvas = BUILDERS[item_id](ramps)
        masked_img = apply_base_cell_mask(canvas.to_image(), base_img, item_id)
        out_path = OUT_DIR / f"{item_id}.png"
        masked_img.save(out_path)
        generated[item_id] = np.array(masked_img, dtype=np.uint8)
        by_variant_of.setdefault(item["variantOf"], []).append(item_id)
        print(f"Generated {out_path.name} ({masked_img.width}x{masked_img.height})")

    for base_id, sibs in by_variant_of.items():
        assert len(sibs) == 2, f"Expected 2 siblings for {base_id}, got {sibs}"
        a, b = generated[sibs[0]], generated[sibs[1]]
        assert not np.array_equal(a, b), f"{sibs[0]} == {sibs[1]}"
        assert not np.array_equal(a, np.fliplr(b)), f"{sibs[0]} is mirrored {sibs[1]}"


if __name__ == "__main__":
    main()
