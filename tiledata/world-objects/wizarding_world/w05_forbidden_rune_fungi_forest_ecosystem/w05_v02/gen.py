#!/usr/bin/env python3
"""w05_v02 generator: 4 palette-locked 3/4 sibling variants (-v2, -v3) of w05_b03..w05_b04.

Items:
  1. wz-w05-rock-floating-rune-stone-v2 (48x48, base: w05_b03/pieces/wz-w05-rock-floating-rune-stone.png)
  2. wz-w05-rock-floating-rune-stone-v3 (48x48, base: w05_b03/pieces/wz-w05-rock-floating-rune-stone.png)
  3. wz-w05-flora-starflower-mat-v2     (32x32, decal=True, base: w05_b04/pieces/wz-w05-flora-starflower-mat.png)
  4. wz-w05-flora-starflower-mat-v3     (32x32, decal=True, base: w05_b04/pieces/wz-w05-flora-starflower-mat.png)

Craft laws enforced:
  - Distinct non-mirrored 3/4 geometry sculpted from scratch with MaterialCanvas + PaletteRamps.
  - Strict 45-deg top-left light, selective outlining (dk == 0.00), stepped 2-5px clusters (fl <= 0.05).
  - Exact basePng empty 16x16 cell clearing + occupied cell-mask & non-mirror assertions.
  - Walkable decal variants >=35% transparent and zero foot_shadow.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
CAT_DIR = REPO_ROOT / "tiledata/world-objects/wizarding_world/w05_forbidden_rune_fungi_forest_ecosystem"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared 3/4 Sculpting Helpers ─────────────────────────────────────────────


def block_cluster(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped >=2px chamfered pixel cluster (zero 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            c.P(x + dx, y + dy, mat, t)


def paint_rows(c: MaterialCanvas, x0: int, y0: int, rows: list[str], legend: dict[str, tuple[str, int]]) -> None:
    """Stamp an explicit character->(material, tone) pixel cluster grid."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                mat, tone = legend[ch]
                c.P(x0 + dx, y0 + dy, mat, tone)


def paint_tuft(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    mat: str,
    t_hi: int,
    t_mid: int,
    t_lo: int,
) -> None:
    """Crisp stepped 2-5px Keyaki-style leaf/moss cluster lit from 45-deg top-left."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if (dx == 0 and dy == 0 and w > 4) or (dx == w - 1 and dy == 0):
                    continue
                if (dx == 0 and dy == h - 1) or (dx == w - 1 and dy == h - 1 and h > 3):
                    continue
            if dy == 0 or (dx <= w // 3 and dy <= h // 2):
                t = t_hi
            elif dy == h - 1 or dx >= w - 1:
                t = t_lo
            else:
                t = t_mid
            c.P(x + dx, y + dy, mat, t)


def sculpt_rock_mass(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str = "stone",
    *,
    tt: int = 4,
    ft: int = 2,
    seed: int = 1,
) -> None:
    """Sculpt a stepped 3/4 faceted boulder mass with clear horizontal top plane, bevel, and strata."""
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    dp = max(0, ft - 2)

    for dy in range(top_h):
        inset = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        rw = max(2, w - inset * 2)
        c.F(
            x + inset,
            y + dy,
            rw,
            1,
            lambda wx, wy, lx, ly: tex_cluster(wx, wy, mat, tt, s=seed + 13, scale=3, amt=0.34),
        )

    if w >= 5 and top_h >= 2:
        block_cluster(c, x + 1, y + 1, max(2, (w * 3) // 5), max(2, top_h // 2), mat, hi)
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), mat, hi)

    for dy in range(front_h):
        inset_l = 1 if (dy == front_h - 1 and w >= 6) else 0
        inset_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        rw = max(2, w - inset_l - inset_r)
        base_t = sh if dy >= front_h - 2 else ft
        c.F(
            x + inset_l,
            y + top_h + dy,
            rw,
            1,
            lambda wx, wy, lx, ly, bt=base_t: tex_cluster(
                wx, wy, mat, bt if lx < (rw * 2) // 3 else max(0, bt - 1), s=seed + 31, scale=3, amt=0.36
            ),
        )

    if front_h >= 2:
        c.HL(x + 1, y + top_h, max(2, w - 2), mat, sh)
        r_w = max(2, w // 4)
        c.R(x + w - r_w - 1, y + top_h + 1, r_w, max(2, front_h - 2), mat, dp)


def paint_moss_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, bright: bool = True) -> None:
    """Paint a stepped multi-lobed 3/4 velvet moss cushion with overhanging lip shadow."""
    lw = max(2, (w * 3) // 5)
    rw = max(2, w - lw // 2)
    block_cluster(c, x, y, lw, h, "moss", 2)
    block_cluster(c, x + w - rw, y + (1 if h >= 3 else 0), rw, max(2, h - (1 if h >= 4 else 0)), "foliage", 2)
    if w >= 4 and h >= 2:
        block_cluster(c, x + 1, y, max(2, lw - 1), max(2, h - 1), "moss", 3)
        block_cluster(c, x + w - rw, y + (1 if h >= 3 else 0), max(2, rw - 1), max(2, h - 1), "foliage", 3)
    if bright:
        block_cluster(c, x + 1, y, max(2, lw - 2), max(2, h // 2 + 1), "moss", 4)
        c.R(x + 1, y, max(2, w // 3), 2, "moss", 5)
    c.HL(x + 1, y + h, max(2, lw - 1), "foliage", 1)


def paint_starflower(c: MaterialCanvas, cx: int, cy: int, large: bool = False) -> None:
    """Paint a crisp 3/4 star-shaped cyan-and-white woodland blossom with golden stamen."""
    if large:
        c.R(cx, cy - 2, 2, 1, "white", 6)
        c.R(cx - 2, cy, 2, 1, "white", 6)
        c.R(cx + 2, cy, 2, 1, "coolwhite", 5)
        c.R(cx - 1, cy + 2, 2, 1, "coolwhite", 5)
        c.P(cx + 1, cy + 2, "teal", 4)
        c.R(cx - 1, cy - 1, 3, 3, "glass", 6)
        c.P(cx - 1, cy - 1, "white", 6)
        c.P(cx + 1, cy + 1, "teal", 5)
        c.P(cx, cy, "yellow", 5)
    else:
        c.P(cx, cy - 1, "white", 6)
        c.P(cx - 1, cy, "white", 6)
        c.P(cx + 2, cy, "coolwhite", 5)
        c.P(cx + 1, cy + 2, "coolwhite", 4)
        c.R(cx, cy, 2, 2, "teal", 5)
        c.P(cx, cy, "glass", 6)
        c.P(cx + 1, cy + 1, "yellow", 5)


def cleanup_and_selout(
    c: MaterialCanvas,
    *,
    soft_decal: bool = False,
    skip_mats: tuple[str, ...] = ("ink", "yellow", "orange", "teal", "glass", "white"),
    shadow_y_start: int | None = None,
) -> None:
    """Remove 1px confetti and apply Derek Yu v3.1 top-left-open selective outlining."""
    sh_y = c.h if shadow_y_start is None else shadow_y_start
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] == "ink":
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) == 4 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    cy_mid = c.h * 0.52
    for y in range(min(c.h, sh_y)):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in skip_mats:
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or (y + 1 < sh_y and snap[y + 1][x] is None)
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if soft_decal:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif rt_e and not up_e and y >= cy_mid:
                    c.P(x, y, mat, min(tone, max(1, tone - 1)))
            else:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 0 if y >= sh_y - 3 else 1))
                elif rt_e and not up_e and y >= cy_mid - 2:
                    c.P(x, y, mat, min(tone, 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, max(1, tone - 1)))


# ── 1. wz-w05-rock-floating-rune-stone-v2 (48x48) ───────────────────────────


def build_rock_floating_rune_stone_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Tall right-back granite peak & low stepped front-left shelf split by a Y-forking cyan crystal fissure."""
    c = MaterialCanvas(48, 48, ramps)

    # Cohesive grounded granite base uniting the boulder mass across the bottom front
    sculpt_rock_mass(c, 7, 27, 34, 6, 10, "pavement", tt=4, ft=2, seed=91)

    # Tall right-back stepped granite monolith + lower left-back granite shoulder
    sculpt_rock_mass(c, 22, 6, 21, 8, 18, "stone", tt=5, ft=3, seed=101)
    sculpt_rock_mass(c, 5, 11, 18, 7, 15, "pavement", tt=4, ft=2, seed=113)

    # Low wide stepped front-left & front-right granite slabs
    sculpt_rock_mass(c, 3, 21, 18, 6, 15, "stone", tt=5, ft=3, seed=127)
    sculpt_rock_mass(c, 27, 20, 17, 6, 16, "flagstone", tt=4, ft=2, seed=139)

    for px, py in ((41, 6), (42, 6), (42, 7), (5, 11), (6, 11), (3, 21), (43, 20)):
        c.P(px, py, None)

    # Y-branching glowing cyan crystal fissure: upper-left arm (15,11)->(22,22) + upper-right arm (30,10)->(22,22) -> oblique lower crack (19,38)
    for step in range(12):
        lx, ly = 15 + (step * 7) // 11, 11 + step
        c.R(lx - 1, ly, 3, 1, "blue", 4)
        c.R(lx, ly, 2, 1, "teal", 5)
        c.P(lx, ly, "glass", 6)

        rx, ry = 30 - (step * 8) // 11, 10 + step
        c.R(rx - 1, ry, 3, 1, "blue", 3)
        c.R(rx - 1, ry, 2, 1, "teal", 5)
        c.P(rx, ry, "glass", 6)

    for y in range(22, 39):
        cx = 22 - ((y - 22) // 5)
        c.P(cx - 2, y, "blue", 2)
        c.R(cx - 1, y, 4, 1, "blue", 4)
        c.R(cx, y, 2, 1, "teal", 5)
        c.P(cx, y, "glass", 6)
        c.P(cx + 3, y, "pavement", 1)

    # Faceted crystal spires jutting out at the Y-nexus and lower cleft
    for kx, ky, kw, kh in ((20, 15, 5, 8), (17, 25, 4, 7)):
        block_cluster(c, kx, ky, kw, kh, "teal", 4)
        c.R(kx, ky, 2, kh - 2, "glass", 6)
        c.VL(kx + kw - 1, ky + 2, kh - 2, "blue", 3)

    # Tilted levitating rune capstone hovering above upper-left cleft + center/right motes (occupying top row cells 0,1,2)
    c.R(11, 3, 6, 2, "stone", 6)
    c.R(10, 5, 7, 2, "stone", 4)
    c.HL(11, 7, 5, "teal", 5)
    c.R(21, 2, 4, 2, "teal", 5)
    c.P(21, 2, "glass", 6)
    c.R(34, 3, 4, 2, "stone", 5)
    c.HL(34, 5, 3, "teal", 5)

    # Carved glowing diamond-eye arcane rune on right boulder face (x=31..38, y=24..29) & small rune on left shelf
    rune_r = [
        "..gTT...",
        ".gT..Tb.",
        "gT.GG.Tb",
        ".bT..Tb.",
        "..bTTb..",
    ]
    paint_rows(c, 31, 24, rune_r, {"g": ("glass", 6), "G": ("white", 6), "T": ("teal", 5), "b": ("blue", 3)})
    c.R(8, 27, 4, 2, "teal", 5)
    c.R(9, 26, 2, 4, "glass", 6)

    # Asymmetric Forbidden Forest moss cushions
    paint_moss_pad(c, 25, 6, 12, 5, bright=True)
    paint_moss_pad(c, 6, 10, 10, 4, bright=True)
    paint_moss_pad(c, 4, 20, 10, 4, bright=True)
    paint_moss_pad(c, 34, 20, 10, 4, bright=False)
    paint_moss_pad(c, 5, 36, 10, 5, bright=True)
    paint_moss_pad(c, 33, 36, 10, 5, bright=False)

    cleanup_and_selout(c, shadow_y_start=41)
    c.foot_shadow(5, 41, 38, h=2, mat="ink", t=0)
    c.HL(11, 43, 26, "ink", 1)
    return c


# ── 2. wz-w05-rock-floating-rune-stone-v3 (48x48) ───────────────────────────


def build_rock_floating_rune_stone_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Tri-split crater boulder ring cradling a sunken central cyan-blue crystal cluster & 3 floating rune shards."""
    c = MaterialCanvas(48, 48, ramps)

    # Cohesive grounded front-bottom stone sill cradling the crater (so it reads as a 3/4 hollowed boulder basin, not a waterfall!)
    sculpt_rock_mass(c, 8, 28, 32, 5, 9, "stone", tt=4, ft=2, seed=205)

    # Three massive 3/4 granite boulder wedges framing the sunken arcane crystal crater
    sculpt_rock_mass(c, 13, 6, 22, 7, 11, "pavement", tt=4, ft=2, seed=211)
    sculpt_rock_mass(c, 3, 13, 15, 7, 17, "stone", tt=5, ft=3, seed=223)
    sculpt_rock_mass(c, 30, 13, 15, 7, 17, "flagstone", tt=4, ft=2, seed=239)

    for px, py in ((3, 13), (44, 13), (13, 6), (34, 6)):
        c.P(px, py, None)

    # Sunken central horizontal 3/4 arcane crystal geode pocket (x=15..32, y=16..30)
    for y in range(16, 31):
        for x in range(15, 33):
            nx = (x - 23.5) / 8.5
            ny = (y - 23.0) / 7.0
            d = nx * nx + ny * ny
            if d <= 1.0:
                if y <= 18:
                    c.P(x, y, "pavement", 1)  # visible inner stone crater back-wall!
                elif d < 0.30:
                    c.P(x, y, "glass", 6)
                elif d < 0.62:
                    c.P(x, y, "teal", 5 if nx < 0.2 else 4)
                else:
                    c.P(x, y, "blue", 4 if (x + y) % 2 == 0 else 3)

    # Three radial glowing fissures notched across the left, right, and front granite rims
    for k in range(6):
        c.R(14 - k // 2, 15 + k, 3, 1, "teal", 5)
        c.R(31 + k // 2, 15 + k, 3, 1, "blue", 4)
    for y in range(29, 38):
        c.R(22, y, 4, 1, "blue", 3)
        c.R(23, y, 2, 1, "teal", 5)

    # Diagonal cluster of 3 faceted glowing cyan crystal prisms rising out of the geode pocket
    for kx, ky, kw, kh, hi_m in ((21, 11, 5, 12, "glass"), (17, 15, 4, 9, "teal"), (26, 14, 4, 10, "glass")):
        block_cluster(c, kx, ky, kw, kh, "teal", 5)
        c.R(kx, ky, 2, kh - 2, hi_m, 6 if hi_m == "glass" else 5)
        c.VL(kx + kw - 1, ky + 2, kh - 2, "blue", 3)

    # 3 Orbiting levitating rune stone shards across the top row (occupying all 3 top 16x16 cells!)
    for sx, sy, sw in ((8, 4, 6), (21, 2, 6), (34, 4, 6)):
        c.R(sx, sy, sw, 2, "stone", 5)
        c.R(sx, sy, sw // 2, 1, "stone", 6)
        c.R(sx + 1, sy + 2, sw - 2, 2, "teal", 5)
        c.P(sx + 2, sy + 2, "glass", 6)

    # Twin carved glowing runes on front-left & front-right threshold stones
    c.R(11, 33, 4, 2, "teal", 5)
    c.R(12, 32, 2, 4, "glass", 6)
    c.R(32, 33, 4, 2, "teal", 4)
    c.R(33, 32, 2, 4, "teal", 5)

    # Lush velvet moss cushions on outer boulder shoulders & base
    paint_moss_pad(c, 15, 6, 10, 4, bright=True)
    paint_moss_pad(c, 4, 13, 10, 5, bright=True)
    paint_moss_pad(c, 33, 13, 10, 5, bright=False)
    paint_moss_pad(c, 8, 28, 9, 4, bright=True)
    paint_moss_pad(c, 31, 28, 9, 4, bright=False)
    paint_moss_pad(c, 5, 37, 10, 5, bright=True)
    paint_moss_pad(c, 33, 37, 10, 5, bright=False)

    cleanup_and_selout(c, shadow_y_start=41)
    c.foot_shadow(5, 41, 38, h=2, mat="ink", t=0)
    c.HL(11, 43, 26, "ink", 1)
    return c


# ── 3. wz-w05-flora-starflower-mat-v2 (32x32, decal=True) ───────────────────


def build_flora_starflower_mat_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Sweeping crescent-arc emerald moss drift from upper-right to lower-left (~55% transparent, 0 foot_shadow)."""
    c = MaterialCanvas(32, 32, ramps)

    # Sweeping crescent-S emerald moss lobes touching all 4 16x16 quadrants with wide airy forest-floor notches
    lobes = [
        (16, 4, 11, 8, "moss", 5, 4, 2),     # upper-right quadrant head
        (7, 7, 10, 7, "foliage", 5, 3, 1),   # upper-left shoulder lobe
        (11, 11, 12, 8, "green", 4, 3, 1),   # central curving bridge
        (4, 16, 12, 9, "moss", 5, 3, 2),     # sweeping lower-left moss pad
        (15, 19, 11, 8, "foliage", 4, 3, 1), # lower-right trailing moss tail
    ]
    for lx, ly, lw, lh, mat, hi, mid, lo in lobes:
        paint_tuft(c, lx, ly, lw, lh, mat, hi, mid, lo)

    # Organic 2-3px moss grain + soft cyan arcane glow pools
    c.F(
        4,
        4,
        24,
        24,
        lambda wx, wy, lx, ly: (
            tex_cluster(wx, wy, "moss" if (lx // 2 + ly) % 2 == 0 else "foliage", 3, s=107, scale=2, amt=0.45)
            if c.on(wx, wy)
            else None
        ),
    )
    block_cluster(c, 18, 7, 5, 3, "teal", 3)
    block_cluster(c, 12, 14, 5, 3, "teal", 3)
    block_cluster(c, 7, 19, 5, 3, "teal", 3)

    # Crescent garland of 5 starflowers (distinct constellation from basePng!) + 2 glowing azure buds
    paint_starflower(c, 21, 8, large=True)
    paint_starflower(c, 11, 10, large=False)
    paint_starflower(c, 15, 15, large=False)
    paint_starflower(c, 9, 20, large=True)
    paint_starflower(c, 20, 22, large=False)

    c.R(24, 12, 3, 2, "glass", 6)
    c.R(24, 13, 3, 2, "teal", 4)
    c.R(5, 15, 3, 2, "glass", 6)

    cleanup_and_selout(c, soft_decal=True)
    return c


# ── 4. wz-w05-flora-starflower-mat-v3 (32x32, decal=True) ───────────────────


def build_flora_starflower_mat_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-cushion forest glade moss ring with radiant central queen starflower (~54% transparent, 0 foot_shadow)."""
    c = MaterialCanvas(32, 32, ramps)

    # Twin-island bridged moss glade touching all 4 16x16 quadrants with deep upper-right & lower-left scalloped bays
    lobes = [
        (4, 4, 12, 9, "moss", 5, 4, 2),      # broad upper-left velvet pad
        (17, 7, 9, 7, "foliage", 4, 3, 1),   # compact upper-right fern-moss tuft
        (10, 11, 12, 9, "green", 4, 3, 1),   # central starflower sanctuary bed
        (6, 18, 9, 7, "foliage", 5, 3, 1),   # lower-left moss spur
        (15, 16, 13, 10, "moss", 4, 3, 2),   # broad lower-right clover-moss cushion
    ]
    for lx, ly, lw, lh, mat, hi, mid, lo in lobes:
        paint_tuft(c, lx, ly, lw, lh, mat, hi, mid, lo)

    c.F(
        4,
        4,
        24,
        24,
        lambda wx, wy, lx, ly: (
            tex_cluster(wx, wy, "green" if (lx + ly // 2) % 2 == 0 else "moss", 3, s=211, scale=2, amt=0.45)
            if c.on(wx, wy)
            else None
        ),
    )
    block_cluster(c, 13, 13, 6, 4, "teal", 4)
    block_cluster(c, 7, 7, 5, 3, "teal", 3)
    block_cluster(c, 20, 20, 5, 3, "teal", 3)

    # Radiant central queen starflower flanked by 4 satellite blooms across the 4 quadrants
    paint_starflower(c, 15, 15, large=True)
    paint_starflower(c, 8, 8, large=True)
    paint_starflower(c, 21, 10, large=False)
    paint_starflower(c, 9, 21, large=False)
    paint_starflower(c, 22, 21, large=True)

    # Tiny golden-cyan spore glints on moss
    c.R(12, 8, 2, 2, "glass", 6)
    c.R(18, 17, 2, 2, "glass", 5)

    cleanup_and_selout(c, soft_decal=True)
    return c


# ── Exact basePng 16x16 Cell-Mask Enforcement & Sibling Distinctness ────────


BUILDERS = {
    "wz-w05-rock-floating-rune-stone-v2": build_rock_floating_rune_stone_v2,
    "wz-w05-rock-floating-rune-stone-v3": build_rock_floating_rune_stone_v3,
    "wz-w05-flora-starflower-mat-v2": build_flora_starflower_mat_v2,
    "wz-w05-flora-starflower-mat-v3": build_flora_starflower_mat_v3,
}


def apply_base_cell_mask(var_img: Image.Image, base_img: Image.Image, item_id: str, is_decal: bool) -> Image.Image:
    """Clear any 16x16 cell where basePng has alpha.max() == 0, verify occupied cells, decal transparency, and non-mirroring."""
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

    if is_decal:
        trans_ratio = float(np.sum(var_arr[:, :, 3] == 0)) / float(w * h)
        assert trans_ratio >= 0.35, f"{item_id}: decal transparent ratio {trans_ratio:.3f} < 0.35!"

    return Image.fromarray(var_arr, mode="RGBA")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    catalog = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = catalog["batches"]["w05_v02"]["items"]

    generated: dict[str, np.ndarray] = {}
    by_variant_of: dict[str, list[str]] = {}

    for item in items:
        item_id = item["id"]
        base_png_path = CAT_DIR / item["basePng"]
        base_img = Image.open(base_png_path).convert("RGBA")
        canvas = BUILDERS[item_id](ramps)
        raw_img = canvas.to_image()
        masked_img = apply_base_cell_mask(raw_img, base_img, item_id, bool(item.get("decal", False)))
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
