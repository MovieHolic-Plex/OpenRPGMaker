#!/usr/bin/env python3
"""GM05 gm05_v02 generator: 4 distinct non-mirrored 3/4 sibling variants (-v2/-v3) of b03..b04.

Sprites (4):
  1. gm-w05-rock-gargoyle-moss-v2        (48x48, 3x3, formClass=B) -> base gm05_b03/pieces/gm-w05-rock-gargoyle-moss.png
  2. gm-w05-rock-gargoyle-moss-v3        (48x48, 3x3, formClass=B) -> base gm05_b03/pieces/gm-w05-rock-gargoyle-moss.png
  3. gm-w05-flora-blood-rose-petal-mat-v2(32x32, 2x2, formClass=C, decal=True) -> base gm05_b04/pieces/gm-w05-flora-blood-rose-petal-mat.png
  4. gm-w05-flora-blood-rose-petal-mat-v3(32x32, 2x2, formClass=C, decal=True) -> base gm05_b04/pieces/gm-w05-flora-blood-rose-petal-mat.png
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/gothic-manor.json"
CAT_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared Craft Primitives ───────────────────────────────────────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chamfered cluster block."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def thick_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    mat_lit: str,
    mat_mid: str,
    mat_shd: str,
    *,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    horiz: bool = False,
) -> None:
    """Sculpt a curved 2-5px 3D stone molding, horn, or briar stem with 45-deg top-left lighting."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.2), 1)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            for o in range(-half, -half + w):
                px = int(round(cx)) + (0 if horiz else o)
                py = int(round(cy)) + (o if horiz else 0)
                frac = (o + half) / max(1, w - 1)
                if frac <= 0.34:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def sculpt_stone_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str = "stone",
    *,
    alt_mat: str = "flagstone",
    tt: int = 4,
    ft: int = 2,
    seed: int = 1,
) -> None:
    """Sculpt a chamfered 3/4 stone block with clear horizontal top plane, bevel, and textured front."""
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    dp = max(0, ft - 2)
    for dy in range(top_h):
        inset_l = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        inset_r = 2 if (dy == 0 and w >= 8) else (1 if (dy == 1 and w >= 10) else 0)
        for dx in range(inset_l, max(inset_l + 2, w - inset_r)):
            wx, wy = x + dx, y + dy
            m_cur = alt_mat if (h32(wx // 3, wy // 2, seed + 5) % 3 == 0) else mat
            tb = min(c.ramp_len(m_cur) - 2, tt + (1 if dx < w // 3 and dy < top_h // 2 else 0))
            _, t = tex_cluster(wx, wy, m_cur, tb, s=seed + 13, scale=2, amt=0.42)
            c.P(wx, wy, m_cur, max(1, min(c.ramp_len(m_cur) - 1, t)))
    if w >= 6 and top_h >= 3:
        stamp_pad(c, x + 2, y + 1, min(5, max(2, w // 3)), 2, mat, hi)
    for dx in range(1, max(3, w - 2)):
        c.P(x + dx, y + top_h - 1, mat, hi if ((dx + seed) // 3) % 3 != 2 else tt)
    for dy in range(front_h):
        inset_l = 1 if (dy == front_h - 1 and w >= 6) else 0
        inset_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        base_t = sh if dy >= front_h - 2 else ft
        for dx in range(inset_l, max(inset_l + 2, w - inset_r)):
            wx, wy = x + dx, y + top_h + dy
            rt_bias = -1 if dx >= (w * 2) // 3 else (1 if dx < w // 4 and dy > 0 else 0)
            m_cur = alt_mat if (h32(wx // 3, wy // 2, seed + 29) % 3 == 0) else mat
            tb = max(0, min(c.ramp_len(m_cur) - 2, base_t + rt_bias))
            _, t = tex_cluster(wx, wy, m_cur, tb, s=seed + 37, scale=2, amt=0.45)
            c.P(wx, wy, m_cur, max(0, min(c.ramp_len(m_cur) - 1, t)))
    if front_h >= 2:
        for dx in range(1, max(3, w - 2)):
            c.P(x + dx, y + top_h, alt_mat if dx % 4 == 0 else mat, dp if dx >= w // 2 else sh)


def paint_moss_blanket(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 1) -> None:
    """Paint a thick 3/4 velvet Gothic moss cushion."""
    for dy in range(h):
        inset = 1 if (dy in (0, h - 1) and w >= 5) else 0
        for dx in range(inset, max(inset + 2, w - inset)):
            wx, wy = x + dx, y + dy
            sel = h32(wx // 2, wy // 2, seed) % 4
            mat = "foliage" if sel == 0 else ("midori" if sel == 1 else "moss")
            base = 4 if (dy < h // 2 and dx < (w * 3) // 5) else (3 if dy < h - 1 else 1)
            _, t = tex_cluster(wx, wy, mat, base, s=seed + 11, scale=2, amt=0.40)
            c.P(wx, wy, mat, max(1, min(c.ramp_len(mat) - 1, t)))
    stamp_pad(c, x + 1, y, min(4, max(2, w // 3)), 2, "moss", 5)
    for dx in range(1, max(3, w - 1)):
        if c.on(x + dx, y + h):
            c.P(x + dx, y + h, "foliage", 0 if (dx // 2) % 2 == 0 else 1)


def paint_rose_bloom(c: MaterialCanvas, x: int, y: int, *, big: bool = False) -> None:
    """Paint a sculpted 3/4 crimson Gothic rose blossom."""
    if big:
        c.HL(x + 1, y, 3, "red", 4)
        c.P(x + 1, y, "pink", 4)
        c.HL(x, y + 1, 5, "red", 3)
        c.HL(x + 1, y + 1, 2, "red", 5)
        c.P(x + 3, y + 1, "maple", 2)
        c.HL(x, y + 2, 5, "maple", 3)
        c.HL(x + 1, y + 2, 2, "red", 4)
        c.P(x + 4, y + 2, "red", 1)
        c.HL(x + 1, y + 3, 3, "red", 1)
    else:
        c.HL(x + 1, y, 2, "red", 5)
        c.P(x, y + 1, "red", 4)
        c.P(x + 1, y + 1, "pink", 4)
        c.HL(x + 2, y + 1, 2, "red", 3)
        c.HL(x, y + 2, 2, "maple", 3)
        c.HL(x + 2, y + 2, 2, "red", 1)
        c.HL(x + 1, y + 3, 2, "maple", 1)


def paint_spans_clustered(
    c: MaterialCanvas,
    x_off: int,
    y_off: int,
    spans: list[tuple[int, int]],
    mat_a: str,
    mat_b: str,
    base_t: int,
    *,
    seed: int = 1,
) -> None:
    """Paint an organic walkable decal cushion with 2-3px cluster texture."""
    h = len(spans)
    for dy, (x0, x1) in enumerate(spans):
        for dx in range(x0, x1 + 1):
            wx, wy = x_off + dx, y_off + dy
            use_b = h32(wx // 2, wy // 2, seed) % 3 == 0
            mat = mat_b if use_b else mat_a
            n = c.ramp_len(mat)
            tb = base_t + (1 if (dy == 0 and dx < (x0 + x1) // 2) else (-1 if dy == h - 1 else 0))
            tb = max(1, min(n - 2, tb))
            _, t = tex_cluster(wx, wy, mat, tb, s=seed + 17, scale=2, amt=0.45)
            c.P(wx, wy, mat, max(0, min(n - 1, t)))


def clustered_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 1) -> None:
    """Paint a grounded 2px opaque contact shadow ONLY for non-decal props."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                band = ((dx + seed) // 3 + dy) % 3
                mat, tone = ("ink", 0) if band == 0 else (("kuro", 1) if band == 1 else ("asphalt", 0))
                c.P(px, py, mat, tone)


def break_large_flats(c: MaterialCanvas, *, max_run: int = 3, preserve: set[str] | None = None) -> None:
    """Keep largest single-color axis-aligned rectangle tiny (fl <= 0.04)."""
    keep = preserve or set()
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        run = 1
        for x in range(1, c.w):
            cur = snap[y][x]
            prev = snap[y][x - 1]
            if cur is not None and cur == prev and cur[0] not in keep:
                run += 1
                if run >= max_run and ((x // 2 + y) % 2 == 0):
                    mat, t = cur
                    n = c.ramp_len(mat)
                    nt = t - 1 if t > 1 else min(n - 1, t + 1)
                    c.P(x, y, mat, nt)
                    run = 0
            else:
                run = 1


def polish_prop(c: MaterialCanvas, *, preserve_mats: set[str] | None = None) -> None:
    """Clean 1px speckles and apply Derek Yu v3.1 45-deg top-left selective outline."""
    keep = (preserve_mats or set()) | {"ink", "red", "pink"}
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in keep:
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
    foliage_mats = {"foliage", "green", "moss", "midori"}
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] in keep:
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in foliage_mats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 1))
                elif up_e or lf_e:
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, 3)))
            else:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 1))


def polish_decal(c: MaterialCanvas, *, preserve_mats: set[str] | None = None) -> None:
    """Clean 1px isolated speckles on walkable decals without adding any foot_shadow."""
    keep = preserve_mats or set()
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in keep:
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])


# ── 1 & 2. gm-w05-rock-gargoyle-moss-v2 / -v3 (48x48, 3x3) ───────────────────


def build_rock_gargoyle_moss_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Left-cantilevered winged Gothic chimera block + fractured rose-tracery wedge & right boulder."""
    c = MaterialCanvas(48, 48, ramps)

    # Tall upper-left 3/4 Gothic winged-chimera pediment block (occupies top-left & mid-left cells)
    sculpt_stone_34(c, 3, 4, 21, 8, 15, "stone", alt_mat="concrete", tt=5, ft=3, seed=201)
    # Sweeping carved stone wing plume arching across top-center (occupies top-center cell)
    sculpt_stone_34(c, 20, 6, 14, 6, 10, "flagstone", alt_mat="stone", tt=5, ft=2, seed=207)
    c.R(22, 13, 3, 7, "concrete", 4)
    c.R(27, 13, 3, 7, "stone", 3)

    # Broad flat-topped Prussian slate boulder occupying upper-right & mid-right cells
    sculpt_stone_34(c, 27, 9, 18, 9, 13, "kawara", alt_mat="stone", tt=4, ft=2, seed=211)

    # Foreground-left carved lion-chimera grotesque muzzle & talon bracket (x=5..25, y=18..41)
    sculpt_stone_34(c, 5, 19, 21, 8, 13, "stone", alt_mat="flagstone", tt=5, ft=2, seed=217)
    c.R(9, 28, 4, 3, "kuro", 0)       # left chimera eye hollow
    c.R(17, 28, 4, 3, "kuro", 1)      # right chimera eye hollow
    stamp_pad(c, 12, 27, 6, 5, "concrete", 5)  # chiseled 3/4 lion bridge & nose
    c.R(10, 33, 10, 3, "kuro", 1)     # weathered roaring stone mouth
    c.R(11, 33, 2, 2, "concrete", 6)
    c.R(17, 33, 2, 2, "stone", 5)

    # Foreground-right fractured Gothic quatrefoil archivolted tracery stone wedge (x=24..44, y=24..41)
    sculpt_stone_34(c, 24, 24, 20, 7, 10, "flagstone", alt_mat="kawara", tt=4, ft=2, seed=223)
    # Recessed dark Gothic trefoil arch carved into the fallen tracery front
    c.R(29, 32, 9, 6, "kuro", 1)
    c.R(32, 31, 3, 2, "kuro", 0)
    c.HL(30, 38, 7, "stone", 4)

    # Thick velvet Gothic moss cushions blanketing the right boulder table & upper-left pediment
    paint_moss_blanket(c, 5, 4, 13, 5, seed=229)
    paint_moss_blanket(c, 29, 9, 14, 6, seed=233)
    paint_moss_blanket(c, 18, 19, 11, 5, seed=239)
    paint_moss_blanket(c, 26, 24, 10, 4, seed=241)

    # Coiling thorny dark-emerald briar vines & vivid crimson roses in asymmetric clusters
    thick_limb(c, [(4, 32, 2), (8, 38, 2), (16, 40, 2)], "green", "foliage", "foliage", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(26, 17, 2), (23, 25, 2), (26, 33, 2)], "foliage", "green", "foliage", lit_t=3, mid_t=2, shd_t=0)
    paint_rose_bloom(c, 19, 14, big=True)
    paint_rose_bloom(c, 23, 27, big=False)
    paint_rose_bloom(c, 4, 35, big=True)
    paint_rose_bloom(c, 39, 34, big=False)

    break_large_flats(c, max_run=4, preserve={"red", "pink", "maple"})
    polish_prop(c)
    clustered_foot_shadow(c, 4, 41, 40, h=2, seed=251)
    clustered_foot_shadow(c, 7, 43, 22, h=2, seed=257)
    return c


def build_rock_gargoyle_moss_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-stepped mossy slate outcrop + upper-left pinnacle shard & right horned grotesque corbel."""
    c = MaterialCanvas(48, 48, ramps)

    # Upper-left broken Gothic spire pinnacle & mossy slate shoulder (top-left cell)
    sculpt_stone_34(c, 3, 8, 16, 7, 13, "kawara", alt_mat="stone", tt=4, ft=2, seed=307)
    sculpt_stone_34(c, 7, 3, 9, 4, 7, "stone", alt_mat="concrete", tt=5, ft=3, seed=311)

    # Broad central-back 3/4 slate table boulder bridging top-center & top-right cells
    sculpt_stone_34(c, 17, 6, 26, 8, 12, "stone", alt_mat="flagstone", tt=5, ft=2, seed=313)

    # Lower-left stepped mossy rubble ledge (bottom-left cell)
    sculpt_stone_34(c, 3, 24, 17, 7, 10, "flagstone", alt_mat="kawara", tt=4, ft=2, seed=317)

    # Prominent lower-right 3/4 horned Gothic grotesque capital & scrolled volute block (x=18..44, y=16..41)
    sculpt_stone_34(c, 18, 16, 26, 9, 16, "stone", alt_mat="concrete", tt=5, ft=2, seed=331)
    # Coiled 3/4 ram-like stone horns curving back over left & right shoulders of the capital
    thick_limb(c, [(21, 18, 4), (17, 22, 4), (19, 27, 3)], "concrete", "stone", "kawara", lit_t=6, mid_t=4, shd_t=1)
    thick_limb(c, [(40, 18, 4), (44, 22, 4), (42, 27, 3)], "stone", "flagstone", "kawara", lit_t=4, mid_t=3, shd_t=1)

    # Chiseled grotesque visage & Gothic fluted corbel ribs on lower-right front face
    c.R(25, 27, 4, 3, "kuro", 0)      # left sunken eye socket
    c.R(34, 27, 4, 3, "kuro", 0)      # right sunken eye socket
    stamp_pad(c, 29, 26, 5, 6, "concrete", 5)  # 3/4 aquiline stone beak/snout
    c.R(26, 33, 11, 3, "kuro", 1)     # grimacing carved stone mouth slot
    c.VL(28, 33, 3, "stone", 4)
    c.VL(31, 33, 3, "concrete", 5)
    c.VL(34, 33, 3, "stone", 3)

    # Thick velvet moss saddle draped across the central boulder bridge & left ledges
    paint_moss_blanket(c, 18, 6, 16, 6, seed=337)
    paint_moss_blanket(c, 21, 16, 14, 5, seed=347)
    paint_moss_blanket(c, 4, 24, 12, 5, seed=349)
    paint_moss_blanket(c, 4, 9, 8, 4, seed=353)

    # Thorny rose briars climbing right flank & nestled in left boulder cleft
    thick_limb(c, [(11, 20, 2), (15, 28, 2), (14, 37, 2)], "green", "foliage", "foliage", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(37, 13, 2), (40, 21, 2), (39, 35, 2)], "foliage", "green", "foliage", lit_t=3, mid_t=1, shd_t=0)
    paint_rose_bloom(c, 12, 19, big=False)
    paint_rose_bloom(c, 11, 33, big=True)
    paint_rose_bloom(c, 36, 12, big=True)
    paint_rose_bloom(c, 38, 35, big=False)
    paint_rose_bloom(c, 21, 37, big=False)

    break_large_flats(c, max_run=4, preserve={"red", "pink", "maple"})
    polish_prop(c)
    clustered_foot_shadow(c, 4, 41, 15, h=2, seed=359)
    clustered_foot_shadow(c, 18, 42, 26, h=2, seed=367)
    return c


# ── 3 & 4. gm-w05-flora-blood-rose-petal-mat-v2 / -v3 (32x32, decal=True) ────


def build_flora_blood_rose_petal_mat_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2, decal=True): Sweeping diagonal S-drift of dark moss & crimson rose blossoms."""
    c = MaterialCanvas(32, 32, ramps)

    # 4 asymmetric wind-swept moss & dark-teal briar cushions across all 4 quadrants (~64% transparent, 0 foot_shadow)
    moss_pads = (
        (3, 4, [(3, 10), (1, 11), (0, 12), (0, 11), (2, 9)], 211),
        (16, 2, [(2, 10), (0, 12), (0, 13), (0, 12), (1, 10), (3, 8)], 223),
        (10, 12, [(2, 10), (0, 12), (0, 12), (1, 11), (3, 9)], 239),
        (2, 18, [(2, 11), (0, 13), (0, 13), (1, 12), (2, 10), (4, 8)], 251),
        (18, 19, [(2, 9), (0, 11), (0, 11), (1, 10), (3, 8)], 263),
    )
    for px, py, spans, s in moss_pads:
        paint_spans_clustered(c, px, py, spans, "moss", "foliage", 2, seed=s)

    # Two whole fallen crimson rose heads at upper-right & lower-left (distinct from base!)
    paint_rose_bloom(c, 21, 4, big=True)
    paint_rose_bloom(c, 6, 20, big=True)
    paint_rose_bloom(c, 14, 13, big=False)

    petal_clusters = (
        (5, 5, 4, 2, "red", 5),
        (9, 7, 3, 2, "maple", 4),
        (7, 8, 2, 2, "pink", 4),
        (17, 5, 3, 2, "red", 4),
        (19, 8, 3, 2, "maple", 3),
        (11, 14, 3, 2, "red", 5),
        (18, 15, 3, 2, "pink", 4),
        (12, 21, 4, 2, "red", 4),
        (4, 23, 3, 2, "maple", 3),
        (20, 20, 4, 2, "red", 5),
        (24, 22, 3, 2, "maple", 4),
        (21, 23, 2, 2, "pink", 4),
    )
    for rx, ry, rw, rh, rmat, rt in petal_clusters:
        stamp_pad(c, rx, ry, rw, rh, rmat, rt)

    break_large_flats(c, max_run=3, preserve={"pink"})
    polish_decal(c, preserve_mats={"red", "pink", "maple"})
    return c


def build_flora_blood_rose_petal_mat_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3, decal=True): Broken crescent wreath of dark moss, fallen thorny stem & scarlet petals."""
    c = MaterialCanvas(32, 32, ramps)

    # Crescent ring of 4 scalloped moss pads leaving an open central hollow across all 4 quadrants (~65% transparent)
    moss_pads = (
        (2, 2, [(2, 10), (0, 12), (0, 13), (1, 12), (2, 10), (4, 8)], 311),
        (17, 3, [(2, 9), (0, 11), (0, 12), (0, 11), (1, 10), (3, 8)], 331),
        (2, 17, [(2, 9), (0, 11), (0, 12), (0, 11), (1, 10), (3, 8)], 347),
        (15, 17, [(2, 11), (0, 13), (0, 14), (1, 13), (2, 11), (4, 9)], 359),
    )
    for px, py, spans, s in moss_pads:
        paint_spans_clustered(c, px, py, spans, "foliage", "midori", 2, seed=s)

    # Fallen thorny green briar stem lying diagonally across lower-left pad + 3 asymmetric rose blooms
    thick_limb(c, [(4, 22, 2), (9, 19, 2), (13, 21, 2)], "green", "foliage", "foliage", lit_t=4, mid_t=2, shd_t=1)
    paint_rose_bloom(c, 8, 3, big=True)
    paint_rose_bloom(c, 11, 19, big=False)
    paint_rose_bloom(c, 22, 19, big=True)

    petal_clusters = (
        (4, 4, 3, 2, "red", 4),
        (6, 6, 3, 2, "pink", 4),
        (13, 5, 3, 2, "maple", 4),
        (19, 5, 4, 2, "red", 5),
        (23, 6, 3, 2, "maple", 3),
        (21, 8, 3, 2, "red", 4),
        (5, 18, 3, 2, "red", 5),
        (7, 23, 3, 2, "maple", 3),
        (17, 19, 4, 2, "red", 5),
        (19, 22, 3, 2, "pink", 4),
        (25, 23, 3, 2, "maple", 2),
    )
    for rx, ry, rw, rh, rmat, rt in petal_clusters:
        stamp_pad(c, rx, ry, rw, rh, rmat, rt)

    break_large_flats(c, max_run=3, preserve={"pink"})
    polish_decal(c, preserve_mats={"red", "pink", "maple"})
    return c


BUILDERS = {
    "gm-w05-rock-gargoyle-moss-v2": build_rock_gargoyle_moss_v2,
    "gm-w05-rock-gargoyle-moss-v3": build_rock_gargoyle_moss_v3,
    "gm-w05-flora-blood-rose-petal-mat-v2": build_flora_blood_rose_petal_mat_v2,
    "gm-w05-flora-blood-rose-petal-mat-v3": build_flora_blood_rose_petal_mat_v3,
}


def apply_base_cell_mask(var_img: Image.Image, base_img: Image.Image, item_id: str) -> Image.Image:
    """Clear any 16x16 cell where basePng is empty and verify non-mirrored distinct geometry."""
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
    assert not np.array_equal(var_arr, np.flipud(base_arr)), f"{item_id} is vertically flipped basePng!"
    return Image.fromarray(var_arr, mode="RGBA")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    catalog = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = catalog["batches"]["gm05_v02"]["items"]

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
