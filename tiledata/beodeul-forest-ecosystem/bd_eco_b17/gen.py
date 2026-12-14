#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b17 (1 sprite)."""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b17/pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 15) -> None:
    """Draw a stepped pixel pad with multi-pixel bevelled corners on larger blocks (zero boxy bricks)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if (notch & 1) and (dx + dy < (2 if (w >= 7 and h >= 5) else 1)):
                    continue
                if (notch & 2) and ((w - 1 - dx) + dy < (2 if (w >= 7 and h >= 5) else 1)):
                    continue
                if (notch & 4) and (dx + (h - 1 - dy) < (2 if (w >= 7 and h >= 5) else 1)):
                    continue
                if (notch & 8) and ((w - 1 - dx) + (h - 1 - dy) < (2 if (w >= 7 and h >= 5) else 1)):
                    continue
            c.P(x + dx, y + dy, mat, t)


def leaf_puff(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    *,
    mat: str = "foliage",
    top_t: int = 4,
    crown_hi: bool = False,
    deep_under: bool = True,
    serrate: int = 0,
) -> None:
    """Sculpt one compact 8-14px 3D keyaki leaf-tuft puff (45-deg top-left lit, open sel-out crown)."""
    x, y = cx - w // 2, cy - h // 2
    t_mid = max(1, top_t - 1)
    t_shd = max(1, top_t - 2)
    t_deep = max(0, top_t - 3)

    # 1. Shaded bottom-right belly & overhang cup (tones 0..1)
    if deep_under:
        pad(c, x + w // 4, y + h - 3, max(4, (w * 2) // 3), 3, mat, 0, notch=12)
        pad(c, x + w - 3, y + h // 3, 3, max(3, (h * 2) // 3 - 1), mat, 0, notch=10)
    pad(c, x + 1, y + h // 2, max(4, w - 2), max(3, (h + 1) // 2), mat, t_deep, notch=15)
    pad(c, x + w // 2, y + 1, max(3, (w + 1) // 2 - 1), max(3, h - 2), mat, t_deep, notch=15)

    # 2. Mid-shadow & rich green stepped leaf clusters (t_shd .. t_mid)
    pad(c, x + 1, y + 1, max(4, w - 2), max(3, h - 3), mat, t_shd, notch=15)
    pad(c, x + 1, y + 1, max(4, w - 3), max(3, h - 4), mat, t_mid, notch=15)
    # Asymmetric 2-4px serrated leaf-tip projections around the puff rim
    s_off = serrate % 2
    pad(c, x - 1, y + 2 + s_off, 3, max(2, h // 2 - 1), mat, t_mid, notch=5)
    pad(c, x + w - 2, y + 2 + (1 - s_off), 3, max(2, h // 2 - 1), mat, t_deep, notch=10)
    pad(c, x + 2 + s_off, y + h - 2, max(3, w // 2 - 1), 2, mat, max(0, t_deep - (1 if deep_under else 0)), notch=12)

    # 3. Sunlit 45-deg top-left olive/chartreuse stepped tuft cap (open edge, zero dark outline)
    tw, th = max(4, (w * 3) // 5), max(3, (h + 1) // 2)
    pad(c, x + 2, y, tw, th - 1, mat, top_t, notch=3)
    pad(c, x, y + 1, tw, th - 1, mat, top_t, notch=7)
    # Internal diagonal leaf-pocket notch breaking up the center
    if w >= 9 and h >= 7:
        c.R(cx + 1, cy + 1, 3, 2, mat, t_deep)
        c.R(cx - 1, cy + 2, 2, 2, mat, t_shd)

    # 4. Crisp 3-5px chartreuse crown catchlight tuft (tone 5)
    if crown_hi and top_t >= 4:
        hw = max(3, min(5, w // 3 + 1))
        pad(c, x + 2, y, hw, 2, mat, 5, notch=1)
        c.R(x + 1, y + 1, max(2, hw - 1), 2, mat, 5)


def keyaki_bough_crown(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    lit: int = 1,
    variant: int = 0,
) -> None:
    """Assemble an organic scalloped 3D bough dome from 6-7 overlapping stepped `leaf_puff` bouquets.

    Eliminates rectangular brick edges AND smooth radial rings — producing authentic keyaki cloud silhouettes.
    """
    pw, ph = max(8, rx + 1), max(7, ry + 1)
    v = (variant % 3) - 1

    # Deep underside & back-right shadow puffs first (depth back -> front, bottom -> top)
    leaf_puff(
        c, cx + rx // 2, cy + ry // 3 + 1, pw - 1, ph - 1,
        top_t=max(2, 2 + lit), crown_hi=False, deep_under=True, serrate=variant + 1,
    )
    leaf_puff(
        c, cx - rx // 3, cy + ry // 2, pw - 1, ph - 2,
        top_t=max(2, 3 + min(0, lit)), crown_hi=False, deep_under=True, serrate=variant + 2,
    )
    # Right-upper shoulder puff
    leaf_puff(
        c, cx + rx // 2 - 1, cy - ry // 4 + v, pw - 1, ph - 1,
        top_t=max(3, min(4, 3 + lit)), crown_hi=(lit >= 2), deep_under=True, serrate=variant,
    )
    # Left-lower protruding puff
    leaf_puff(
        c, cx - rx // 2, cy + ry // 6 - v, pw, ph - 1,
        top_t=max(3, min(4, 4 + min(0, lit))), crown_hi=(lit >= 1), deep_under=True, serrate=variant + 1,
    )
    # Center-front rounded boss puff
    leaf_puff(
        c, cx + v, cy + 1, pw, ph - 1,
        top_t=max(3, min(4, 3 + max(0, lit))), crown_hi=(lit >= 1), deep_under=True, serrate=variant + 2,
    )
    # Upper-left sunlit crest puff & apex dome puff (open 45-deg top-left crown!)
    leaf_puff(
        c, cx - rx // 3, cy - ry // 3, pw, ph,
        top_t=max(3, min(4, 4 + min(0, lit))), crown_hi=(lit >= 0), deep_under=False, serrate=variant,
    )
    leaf_puff(
        c, cx + 1, cy - ry // 2, pw - 1, ph - 1,
        top_t=max(3, min(4, 4 + min(0, lit))), crown_hi=(lit >= 1), deep_under=False, serrate=variant + 1,
    )


def wood_limb(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "bark",
    seed: int = 0,
    shade_bias: int = 0,
) -> None:
    """Sculpt a chunky >=3-28px 3D furrowed trunk, primary bough, or sweeping root buttress."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        dx_seg, dy_seg = x1 - x0, y1 - y0
        steps = max(1, int(math.ceil(max(abs(dx_seg), abs(dy_seg)) * 1.7)))
        horiz = abs(dx_seg) > abs(dy_seg) * 1.22

        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy = x0 + dx_seg * u, y0 + dy_seg * u
            w = max(3, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            if horiz:
                y_start, px = int(round(cy)) - half, int(round(cx))
                for k in range(w):
                    py = y_start + k
                    if k == 0:
                        t = 3 if (((px // 4 + seed) % 4) != 3) else 2
                    elif k == w - 1:
                        t = 0
                    elif k <= max(1, w // 3):
                        t = 2 if (((px + k + seed) // 3) % 3 != 0) else 3
                    elif k < w - 2:
                        t = 1
                    else:
                        t = 0
                    t = max(0, min(3, t + shade_bias))
                    c.P(px, py, mat, t)
                    c.P(px + 1, py, mat, t)
            else:
                x_start, py = int(round(cx)) - half, int(round(cy))
                for k in range(w):
                    px = x_start + k
                    rel = k / float(max(1, w - 1))
                    plate = ((py + k * 2 + seed) // 4) % 5
                    furrow = w >= 9 and k in (w // 3, (w * 2) // 3) and (((py + seed * 3) // 4) % 3 != 0)
                    if k == 0:
                        t = 3 if plate != 4 else 2
                    elif k == w - 1:
                        t = 0
                    elif furrow:
                        t = 1 if rel < 0.45 else 0
                    elif rel < 0.30:
                        t = 3 if plate in (0, 1, 2) else 2
                    elif rel < 0.58:
                        t = 2 if plate != 3 else 1
                    elif rel < 0.80:
                        t = 1 if plate in (0, 2) else 0
                    else:
                        t = 0
                    t = max(0, min(3, t + shade_bias))
                    c.P(px, py, mat, t)


def moss_curtain(
    c: MaterialCanvas,
    x: int,
    y_top: int,
    strands: Sequence[tuple[int, int, int]],
    *,
    lit_bias: int = 0,
) -> None:
    """Sculpt a chunky multi-strand hanging beard-moss drapery `(y_offset, width>=3, length)`.

    Staggered `y_offset` per strand avoids flat horizontal top bars so curtains emerge organically from boughs.
    """
    cur_x = x
    for idx, (y_off, sw, slen) in enumerate(strands):
        sw = max(3, sw)
        sy = y_top + y_off
        # Upper mossy tuft swell where strand grips the bough underside
        pad(c, cur_x, sy, sw + 1, 4, "moss", max(1, min(4, 3 + lit_bias)), notch=15)
        if lit_bias >= 0 and idx % 2 == 0:
            c.R(cur_x, sy + 1, 2, 2, "moss", min(5, 4 + lit_bias))

        for dy in range(2, slen):
            py = sy + dy
            sway = 1 if (dy >= 7 and ((dy + idx * 3) // 5) % 2 == 1) else 0
            taper = 1 if dy >= slen - 2 else 0
            eff_w = max(2, sw - taper)
            for dx in range(eff_w):
                px = cur_x + sway + dx
                if dx == 0:
                    base_t = 4 if (idx == 0 or (idx % 2 == 0 and dy < slen * 0.65)) else 3
                elif dx == eff_w - 1:
                    base_t = 1 if (dy > slen * 0.50 or idx == len(strands) - 1) else 2
                else:
                    base_t = 3 if dy < slen * 0.45 else 2
                if ((dy + idx * 2) // 4) % 3 == 0 and dx == 0 and dy < slen - 3 and lit_bias >= 0:
                    base_t = min(5, base_t + 1)
                elif ((dy + idx) // 5) % 2 == 1 and dx == eff_w - 1 and dy > 5:
                    base_t = max(0, base_t - 1)
                t = max(0, min(5, base_t + (0 if lit_bias >= 0 else lit_bias)))
                c.P(px, py, "moss", t)
        cur_x += sw - 1


def moss_cushion(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, bright: bool = True) -> None:
    """Sculpt a plush 3/4 moss mantle/hummock with ~45% sunlit top plane."""
    pad(c, x + 1, y + h - 2, max(3, w - 1), 2, "moss", 0, notch=12)
    pad(c, x, y + 1, w, max(2, h - 1), "moss", 1, notch=15)
    pad(c, x, y, max(3, w - 1), max(2, h - 1), "moss", 2, notch=15)
    pad(c, x, y, max(3, w - 2), max(2, h - 2), "moss", 3, notch=7)
    tw, th = max(3, (w * 3) // 5), max(2, (h + 1) // 2)
    pad(c, x + 1, y, tw, th, "moss", 4, notch=3)
    if bright and w >= 6:
        pad(c, x + 1, y, max(2, tw - 2), min(2, th), "moss", 5, notch=1)


def shelf_fungus(c: MaterialCanvas, x: int, y: int, w: int, h: int = 4) -> None:
    """Sculpt a semicircular 3/4 bracket fungus showing clear 40% sunlit top cap & rust pore underside."""
    w, h = max(5, w), max(3, h)
    c.R(x + 1, y + h, max(3, w - 2), 2, "bark", 0)
    pad(c, x, y + 1, w, h - 1, "fungi", 0, notch=15)
    pad(c, x, y + 1, w - 1, max(2, h - 2), "fungi", 1, notch=7)
    top_h = max(2, (h + 1) // 2)
    pad(c, x + 1, y, max(3, w - 2), top_h, "fungi", 2, notch=3)
    c.HL(x, y + 1, max(3, w - 2), "fungi", 2)
    c.R(x + 1, y, max(2, w // 2 - 1), 1, "fungi", 3)
    c.R(x + 1, y + 1, max(2, w // 3), 1, "fungi", 3)


def mossy_stone(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, lit_left: bool = True) -> None:
    """Sculpt a 3/4 slate root-boulder with crisp 40% sunlit top plane and shaded vertical facets."""
    top_h = max(3, (h * 2) // 5)
    pad(c, x + 1, y + 2, w - 1, h - 2, "stone", 0, notch=15)
    pad(c, x, y + 1, w - 1, h - 2, "stone", 1, notch=15)
    pad(c, x + 1, y + top_h, max(3, (w * 3) // 5), max(2, h - top_h - 2), "stone", 2, notch=12)
    pad(c, x + 1, y, w - 2, top_h, "stone", 3, notch=3)
    pad(c, x + 2, y, max(3, w // (2 if lit_left else 3)), max(2, top_h - 1), "stone", 4, notch=1)


def clean_single_speckles(c: MaterialCanvas) -> None:
    """Eliminate any accidental 1px isolated alpha pixel or 1px single-tone confetti island."""
    for y in range(c.h):
        for x in range(c.w):
            if c.on(x, y) and not any(c.on(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                c.P(x, y, None)

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            cur = snap[y][x]
            if cur is None:
                continue
            nbrs = [snap[y + oy][x + ox] for ox in (-1, 0, 1) for oy in (-1, 0, 1) if (ox or oy)]
            if any(n == cur for n in nbrs):
                continue
            orth = [
                snap[y + oy][x + ox]
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                if snap[y + oy][x + ox] is not None
            ]
            if len(orth) >= 3:
                best = max(set(orth), key=orth.count)
                c.P(x, y, best[0], best[1])


def build_elder_moss_patriarch() -> MaterialCanvas:
    """bd-eco-elder-moss-patriarch (96x96, 6x6): Vast 3/4 old-growth elder with hanging moss curtains, shelf fungi, and deep root buttresses."""
    c = MaterialCanvas(96, 96, RAMPS)

    # ── 1. Grounded Mossy Root-Stones & Back-Layer Root Turf (staggered 3/4 Y-depth) ──
    mossy_stone(c, 11, 79, 13, 8, lit_left=True)
    moss_cushion(c, 10, 77, 9, 5, bright=True)
    mossy_stone(c, 73, 79, 12, 8, lit_left=False)
    moss_cushion(c, 74, 77, 8, 4, bright=False)
    moss_cushion(c, 25, 83, 12, 6, bright=True)
    moss_cushion(c, 60, 83, 12, 6, bright=False)

    # ── 2. Deep Interior Back-Canopy Shadow Core (depth layer 0) ──
    keyaki_bough_crown(c, 48, 28, 22, 13, lit=-1, variant=1)
    keyaki_bough_crown(c, 28, 35, 14, 10, lit=-1, variant=2)
    keyaki_bough_crown(c, 68, 37, 14, 10, lit=-1, variant=0)

    # ── 3. Colossal Old-Growth Trunk, Primary Boughs & Sweeping 3/4 Root Buttresses ──
    wood_limb(c, [(41, 68, 9), (31, 74, 7), (21, 80, 5), (15, 84, 4)], seed=3)
    wood_limb(c, [(56, 68, 9), (67, 74, 7), (76, 80, 5), (81, 84, 4)], seed=5, shade_bias=-1)
    wood_limb(c, [(48, 79, 28), (48, 68, 25), (48, 56, 23), (47, 46, 22)], seed=11)

    # Four monumental spreading primary boughs
    wood_limb(c, [(41, 52, 10), (31, 49, 8), (20, 47, 6), (11, 46, 4)], seed=17)
    wood_limb(c, [(43, 47, 9), (35, 38, 7), (28, 29, 5)], seed=21)
    wood_limb(c, [(53, 47, 9), (61, 39, 7), (68, 30, 5)], seed=25, shade_bias=-1)
    wood_limb(c, [(55, 53, 10), (66, 50, 8), (76, 49, 6), (84, 48, 4)], seed=29, shade_bias=-1)

    # Deep shaded root-bay recesses between front buttresses
    pad(c, 28, 78, 10, 9, "bark", 0, notch=3)
    pad(c, 44, 76, 10, 13, "bark", 0, notch=3)
    pad(c, 58, 78, 10, 10, "bark", 0, notch=3)

    # Foreground sweeping 3/4 root buttresses (staggered lower Y=89..91)
    wood_limb(c, [(41, 67, 8), (34, 75, 7), (27, 83, 6), (21, 89, 4)], seed=33)
    wood_limb(c, [(45, 67, 8), (42, 77, 7), (39, 85, 6), (36, 91, 5)], seed=37)
    wood_limb(c, [(53, 67, 8), (55, 77, 7), (58, 85, 6), (60, 90, 5)], seed=41)
    wood_limb(c, [(56, 68, 8), (64, 76, 7), (70, 84, 6), (75, 89, 4)], seed=45, shade_bias=-1)

    # Staggered 3/4 Root Hollow Alcove at front center (x=44..52, y=75..88) with 2px lit inner left wall
    pad(c, 45, 75, 7, 13, "bark", 0, notch=3)
    c.R(44, 76, 2, 11, "bark", 2)
    c.VL(45, 77, 9, "bark", 1)
    c.R(52, 77, 2, 10, "bark", 1)
    moss_cushion(c, 43, 85, 11, 6, bright=True)
    c.R(47, 84, 2, 3, "fungi", 3)
    pad(c, 45, 82, 5, 2, "fungi", 1, notch=3)
    c.R(46, 82, 3, 1, "fungi", 2)
    c.R(46, 81, 2, 1, "fungi", 3)
    c.R(50, 85, 2, 2, "fungi", 2)
    c.R(49, 84, 3, 1, "fungi", 1)

    # Gnarled ancient burl on left-mid trunk + plush 3/4 moss mantles
    pad(c, 33, 60, 7, 7, "bark", 2, notch=15)
    pad(c, 33, 60, 5, 4, "bark", 3, notch=5)
    pad(c, 34, 65, 6, 2, "bark", 0, notch=12)
    moss_cushion(c, 32, 58, 8, 4, bright=True)
    moss_cushion(c, 28, 73, 8, 5, bright=True)
    moss_cushion(c, 62, 75, 7, 4, bright=False)

    # Under-canopy cast shadow across upper trunk fork
    pad(c, 36, 46, 26, 7, "bark", 0, notch=12)
    pad(c, 37, 52, 10, 3, "bark", 1, notch=12)
    c.R(36, 51, 3, 4, "bark", 2)

    # ── 4. Tiered 3/4 Shelf Fungi Colonies (40% cream/ochre top planes + rust undersides) ──
    shelf_fungus(c, 35, 67, 8, 4)
    shelf_fungus(c, 39, 71, 6, 3)
    shelf_fungus(c, 55, 57, 8, 4)
    shelf_fungus(c, 58, 62, 9, 4)
    shelf_fungus(c, 53, 66, 7, 3)

    # ── 5. Pre-Overhang Hanging Beard-Moss Curtains (emerge from beneath boughs & lower leaf skirts!) ──
    moss_curtain(c, 8, 44, [(1, 4, 18), (0, 3, 24), (2, 4, 19), (1, 3, 14)], lit_bias=1)
    moss_curtain(c, 22, 45, [(1, 3, 17), (0, 4, 23), (2, 3, 18)], lit_bias=0)
    moss_curtain(c, 65, 46, [(1, 3, 18), (0, 4, 23), (2, 3, 16)], lit_bias=-1)
    moss_curtain(c, 75, 46, [(0, 4, 21), (2, 4, 26), (1, 3, 19), (3, 3, 13)], lit_bias=-1)

    # ── 6. Vast Multi-Lobed 3D Keyaki Canopy (8 distinct scalloped tuft-bouquet domes) ──
    # Lobe 1 & 2: Sweeping lower-left & lower-right bough crowns (overlap top of outer moss curtains!)
    keyaki_bough_crown(c, 18, 38, 13, 9, lit=1, variant=0)
    keyaki_bough_crown(c, 78, 40, 13, 9, lit=-1, variant=2)

    # Lobe 3 & 4: Upper-left sunlit shoulder & upper-right mid-lit shoulder crowns
    keyaki_bough_crown(c, 24, 23, 14, 10, lit=2, variant=1)
    keyaki_bough_crown(c, 72, 26, 14, 10, lit=0, variant=0)

    # Deep diagonal inter-lobe canopy crevices with organic diagonal bark forks peeking through!
    pad(c, 26, 29, 13, 9, "foliage", 0, notch=15)
    wood_limb(c, [(35, 38, 5), (31, 34, 4), (27, 30, 3)], seed=51)
    pad(c, 58, 31, 13, 9, "foliage", 0, notch=15)
    wood_limb(c, [(61, 40, 5), (65, 35, 4), (69, 32, 3)], seed=55, shade_bias=-1)

    # Lobe 5: Towering Sovereign Apex Crown (asymmetric double-crested keyaki dome at y=3..26)
    keyaki_bough_crown(c, 52, 16, 15, 10, lit=1, variant=2)
    keyaki_bough_crown(c, 42, 13, 15, 10, lit=2, variant=0)

    # Deep mid-canopy shadow trough separating apex dome from foreground boss lobes
    pad(c, 33, 22, 30, 6, "foliage", 0, notch=15)

    # Lobe 6 & 7: Protruding center-left & center-right mid-canopy boss lobes
    keyaki_bough_crown(c, 37, 32, 12, 9, lit=1, variant=1)
    keyaki_bough_crown(c, 60, 34, 12, 9, lit=0, variant=2)

    # Foreground center moss swags hanging from under the front canopy valance over the dark trunk fork
    moss_curtain(c, 38, 43, [(1, 4, 12), (0, 3, 16), (2, 4, 13)], lit_bias=1)
    moss_curtain(c, 50, 44, [(0, 3, 14), (2, 4, 11)], lit_bias=0)

    # Lobe 8: Front-center lower canopy valance overlapping the top of center moss swags
    keyaki_bough_crown(c, 48, 39, 10, 7, lit=1, variant=0)

    # Mid-tier trailing beard-moss tassels dripping organically from upper shoulder lobes
    moss_curtain(c, 10, 30, [(0, 3, 10), (2, 3, 13)], lit_bias=1)
    leaf_puff(c, 13, 29, 9, 6, top_t=4, crown_hi=True, deep_under=True, serrate=1)
    moss_curtain(c, 80, 33, [(1, 3, 10), (0, 3, 13)], lit_bias=-1)
    leaf_puff(c, 81, 31, 9, 6, top_t=3, crown_hi=False, deep_under=True, serrate=0)

    # ── 7. Grounded 2px Opaque Contact Shadow (non-decal obstacle base) ──
    c.foot_shadow(11, 86, 15, h=2, mat="foliage", t=0)
    c.foot_shadow(72, 86, 14, h=2, mat="foliage", t=0)
    c.foot_shadow(19, 89, 59, h=2, mat="foliage", t=0)
    c.foot_shadow(33, 91, 31, h=2, mat="foliage", t=0)

    clean_single_speckles(c)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    target = OUT_DIR / "bd-eco-elder-moss-patriarch.png"
    build_elder_moss_patriarch().save(target)
    print(f"Generated {target}")


if __name__ == "__main__":
    main()
