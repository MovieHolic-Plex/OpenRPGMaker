#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b14 (2 sprites).

Generates ONLY the 2 target sprites without overwriting any unrelated PNGs:
  - bd-eco-arch-briar-gate.png   (64x64, 4x4 tiles, 버들 가시덩굴 작은 숲문)
  - bd-eco-grove-ridge-pines.png (96x64, 6x4 tiles, 버들 산등성이 솔숲군상)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b14/pieces"


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Draw a chunky 2-6px stepped pixel tuft pad with optional corner notches (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def draw_tuft_fan(
    c: MaterialCanvas, x: int, y: int, w: int, h: int, *,
    top_t: int = 5, upper_t: int = 4, mid_t: int = 3, low_t: int = 2,
    shade_t: int = 1, deep_t: int = 0, mat: str = "foliage",
    notch_seed: int = 0, sun_left: bool = True,
) -> None:
    """Sculpt a serrated stepped leaf/needle fan cluster (zero radial rings, zero top-left dark outline)."""
    w, h = max(6, int(w)), max(5, int(h))
    for dy in range(h):
        if dy == 0:
            il, ir = max(2, w // 4), max(2, w // 4 + (notch_seed % 2))
        elif dy == 1:
            il, ir = max(1, w // 6), max(1, w // 5)
        elif dy == h - 2:
            il, ir = 1, 1
        elif dy == h - 1:
            il, ir = max(2, w // 5), max(2, w // 5)
        else:
            band = (dy + notch_seed) // 2
            il = 0 if (band % 2 == 0) else 1
            ir = 0 if ((band + 1) % 2 == 0) else 1

        x0, x1 = x + il, x + w - ir
        span = x1 - x0
        if span < 2:
            continue
        rel_y = dy / float(max(1, h - 1))
        for dx in range(span):
            px, py = x0 + dx, y + dy
            rel_x = dx / float(max(1, span - 1))
            finger = ((dx + notch_seed * 2) // 3) % 3
            if dy == 0:
                t = top_t if (sun_left and 0.10 <= rel_x <= 0.58) else (mid_t if rel_x > 0.78 else upper_t)
            elif rel_y < 0.36:
                base = top_t if (sun_left and rel_x < 0.45 and finger != 2) else (mid_t if rel_x > 0.72 else upper_t)
                _, ct = tex_cluster(px, py, mat, base, s=23 + notch_seed, scale=3, amt=0.24)
                t = max(mid_t, min(top_t, ct))
            elif rel_y < 0.68:
                if sun_left and rel_x < 0.26 and finger == 0:
                    t = upper_t
                elif rel_x < 0.62:
                    t = mid_t if (finger != 2) else low_t
                else:
                    t = low_t if (rel_x < 0.84) else shade_t
            elif dy < h - 1:
                if sun_left and rel_x < 0.24:
                    t = low_t
                elif rel_x < 0.66:
                    t = shade_t if (finger != 0) else low_t
                else:
                    t = deep_t if (rel_x > 0.80) else shade_t
            else:
                if ((dx + notch_seed) // 3) % 4 == 3 and span >= 8 and 2 <= dx <= span - 3:
                    continue
                t = shade_t if (sun_left and rel_x < 0.30) else deep_t
            c.P(px, py, mat, t)


def draw_foliage_clump(
    c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *,
    mat: str = "foliage", bright: int = 5, shade_shift: int = 0, seed: int = 0,
) -> None:
    """Build a multi-lobed 3/4 foliage or pine cloud-pad from 4 overlapping serrated tuft fans."""
    t_top = max(3, min(5, bright + shade_shift))
    t_up = max(3, min(4, 4 + shade_shift))
    t_mid = max(2, min(3, 3 + shade_shift))
    t_low = max(1, min(2, 2 + shade_shift))
    wm, hm = rx * 2, max(6, ry * 2)

    draw_tuft_fan(
        c, cx - rx // 5, cy - ry + 1, max(7, int(wm * 0.66)), max(5, int(hm * 0.78)),
        top_t=t_up, upper_t=t_mid, mid_t=t_low, low_t=1, shade_t=1, deep_t=0,
        mat=mat, notch_seed=seed + 1, sun_left=False,
    )
    draw_tuft_fan(
        c, cx - rx, cy - ry // 3, max(7, int(wm * 0.62)), max(5, int(hm * 0.78)),
        top_t=t_top, upper_t=t_up, mid_t=t_mid, low_t=t_low, shade_t=1, deep_t=0,
        mat=mat, notch_seed=seed + 2, sun_left=True,
    )
    draw_tuft_fan(
        c, cx - rx // 7, cy - ry // 4, max(7, int(wm * 0.60)), max(5, int(hm * 0.80)),
        top_t=t_up, upper_t=t_mid, mid_t=t_low, low_t=1, shade_t=1, deep_t=0,
        mat=mat, notch_seed=seed + 3, sun_left=False,
    )
    c.R(cx - 1, cy + max(1, ry // 3), max(3, rx // 2), 2, mat, 1)
    c.R(cx + 1, cy + max(1, ry // 3) + 1, max(2, rx // 3), 1, mat, 0)
    draw_tuft_fan(
        c, cx - int(rx * 0.76), cy - ry, max(7, int(wm * 0.72)), max(5, int(hm * 0.78)),
        top_t=t_top, upper_t=t_up, mid_t=t_mid, low_t=t_low, shade_t=1, deep_t=0,
        mat=mat, notch_seed=seed + 4, sun_left=True,
    )
    cw = max(3, int(rx * 0.58))
    c.R(cx - int(rx * 0.50), cy - ry + 1, cw, 2, mat, t_top)
    c.R(cx - int(rx * 0.34), cy - ry + 3, max(2, cw - 1), 1, mat, t_up)


def draw_wood_limb(
    c: MaterialCanvas, pts: Sequence[tuple[float, float, float]], *,
    mat: str = "bark", tone_bias: int = 0, seed: int = 0,
) -> None:
    """Draw a chunky >=2-8px 3D furrowed trunk, bent sapling arch, briar cane, or gripping root."""
    n = c.ramp_len(mat)
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        dxs, dys = x1 - x0, y1 - y0
        steps = max(1, int(math.ceil(max(abs(dxs), abs(dys)) * 1.6)))
        horiz = abs(dxs) > abs(dys) * 1.15
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy = x0 + dxs * u, y0 + dys * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            if horiz:
                ys, px = int(round(cy)) - half, int(round(cx))
                for k in range(w):
                    t = (3 if (w >= 3 and ((px // 3 + seed) % 3 != 2)) else 2) if k == 0 else (
                        0 if k == w - 1 else (2 if (k == 1 and w >= 4) else 1)
                    )
                    t = max(0, min(n - 1, t + tone_bias))
                    c.P(px, ys + k, mat, t)
                    c.P(px + 1, ys + k, mat, t)
            else:
                xs, py = int(round(cx)) - half, int(round(cy))
                for k in range(w):
                    px = xs + k
                    rel = k / float(max(1, w - 1))
                    plate = ((py + k * 2 + seed) // 3) % 4
                    if k == 0:
                        t = 3 if (w >= 4 and plate != 3) else 2
                    elif k == w - 1:
                        t = 0
                    elif rel < 0.42:
                        t = 3 if (w >= 6 and plate == 0) else 2
                    elif rel < 0.72:
                        t = 0 if (w >= 6 and k == (w // 2) and ((py + seed) // 3) % 2 == 0) else 1
                    else:
                        t = 1 if (plate == 1 and k < w - 2) else 0
                    c.P(px, py, mat, max(0, min(n - 1, t + tone_bias)))


def slate_mass(
    c: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, *,
    moss_cap: bool = True, bright_top: bool = True, seed: int = 0,
) -> None:
    """Sculpt an organic stepped 3/4 mossy slate crag (~38-44% sunlit top plane + cleaved strata)."""
    for dy in range(front_h):
        il = 2 if dy == front_h - 1 else (1 if dy >= front_h - 3 else 0)
        ir = 2 if dy == front_h - 1 else (1 if dy == 0 else 0)
        for dx in range(1 + il, max(3, w - 1 - ir)):
            base = 2 if dx < (w * 2) // 5 else (1 if dx < (w * 3) // 4 else 0)
            if dy >= front_h - 2:
                base = max(0, base - 1)
            _, ct = tex_cluster(x + dx, y + top_h + dy, "stone", base, s=31 + seed, scale=3, amt=0.28)
            c.P(x + dx, y + top_h + dy, "stone", max(0, min(2, ct)))

    for dy in range(top_h):
        il = max(2, w // 7) if dy == 0 else (1 if dy == 1 else 0)
        ir = max(2, w // 6) if dy == 0 else (1 if dy in (1, top_h - 1) else 0)
        for dx in range(1 + il, max(3, w - 1 - ir)):
            base = 4 if (bright_top and dx < (w * 3) // 5 and dy < top_h - 1) else (2 if dx > (w * 4) // 5 else 3)
            _, ct = tex_cluster(x + dx, y + dy, "stone", base, s=47 + seed, scale=3, amt=0.22)
            c.P(x + dx, y + dy, "stone", max(2, min(4, ct)))

    c.HL(x + 2, y + top_h - 1, max(3, (w * 3) // 5 - 1), "stone", 4 if bright_top else 3)
    c.HL(x + 2, y + top_h, max(3, w - 5), "stone", 0 if front_h >= 5 else 1)
    if w >= 14 and front_h >= 6:
        cx1, cx2 = x + w // 3, x + (w * 2) // 3
        c.line(cx1, y + top_h + 1, cx1 - 1, y + top_h + front_h - 2, "stone", 0)
        c.line(cx1 + 1, y + top_h + 1, cx1, y + top_h + front_h - 3, "stone", 1)
        c.line(cx2, y + top_h, cx2 + 1, y + top_h + front_h - 2, "stone", 0)

    if moss_cap and w >= 8:
        mw = max(4, w // 2 - 1)
        pad(c, x + 2, y + 1, mw, max(2, top_h // 2 + 1), "moss", 3, notch=5)
        pad(c, x + 3, y, max(3, mw - 2), 2, "moss", 4, notch=1)
        c.R(x + 4, y, max(2, mw // 3), 2, "moss", 5)
        c.HL(x + 3, y + max(2, top_h // 2 + 1) + 1, max(2, mw - 2), "moss", 1)


def bloom_cluster(c: MaterialCanvas, x: int, y: int, *, large: bool = False, rosehip: bool = False) -> None:
    """Paint a contiguous 2x2 or 3x3 wild forest blossom or rosehip berry cluster (zero 1px confetti)."""
    if rosehip:
        c.R(x, y, 3, 2, "fungi", 1)
        c.R(x, y, 2, 1, "fungi", 2)
        c.P(x + 2, y + 1, "fungi", 0)
    elif large:
        pad(c, x, y, 3, 3, "bloom", 2, notch=10)
        c.R(x, y, 2, 2, "bloom", 2)
        c.P(x, y, "bloom", 3)
        c.P(x + 1, y + 1, "bloom", 3)
        c.R(x + 1, y + 2, 2, 1, "bloom", 1)
    else:
        c.R(x, y, 2, 2, "bloom", 2)
        c.P(x, y, "bloom", 3)
        c.P(x + 1, y + 1, "bloom", 1)


def fern_rosette(c: MaterialCanvas, cx: int, cy: int) -> None:
    """Paint a compact chunky 3/4 woodland fern rosette (2-3px wide arched blades)."""
    pad(c, cx - 2, cy - 1, 5, 3, "moss", 0, notch=12)
    pad(c, cx - 5, cy - 3, 4, 2, "moss", 4, notch=1)
    c.R(cx - 4, cy - 4, 3, 2, "moss", 5)
    pad(c, cx + 2, cy - 3, 4, 2, "moss", 3, notch=2)
    c.R(cx + 2, cy - 1, 3, 1, "moss", 1)
    c.R(cx - 4, cy, 3, 2, "moss", 4)
    c.R(cx + 1, cy, 3, 2, "moss", 2)
    c.R(cx - 1, cy - 2, 2, 2, "moss", 5)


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
            orth = [snap[y + oy][x + ox] for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if snap[y + oy][x + ox]]
            if len(orth) >= 3:
                best = max(set(orth), key=orth.count)
                c.P(x, y, best[0], best[1])


def build_arch_briar_gate(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-arch-briar-gate (64x64, 4x4 tiles): Walkable 3/4 wild briar & bent-sapling archway with blooms."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Back/Inner Arch Soffit Foliage & Inner Bent-Sapling Vault Rib (+3px X, -4px Y 3/4 tunnel thickness)
    draw_foliage_clump(c, cx=22, cy=22, rx=8, ry=5, bright=3, shade_shift=-1, seed=3)
    draw_foliage_clump(c, cx=42, cy=21, rx=8, ry=5, bright=3, shade_shift=-1, seed=7)
    draw_wood_limb(
        c,
        [(18, 54, 4), (17, 43, 4), (19, 32, 4), (25, 24, 3), (33, 21, 3), (41, 23, 3), (46, 30, 4), (47, 41, 4), (46, 51, 4)],
        mat="bark", tone_bias=-1, seed=5,
    )

    # 2. Staggered 3/4 Mossy Slate Threshold Stones (Left forward y=51..59, Right receded y=47..55)
    slate_mass(c, 5, 51, 11, 3, 5, moss_cap=True, bright_top=True, seed=3)
    slate_mass(c, 49, 47, 11, 3, 5, moss_cap=True, bright_top=True, seed=9)

    # 3. Organic Bowed Bent-Sapling Pillars & Thorny Briar Cane Runners (Staggered Y-Depth: y=59 vs y=56)
    draw_wood_limb(c, [(9, 59, 3), (13, 56, 4), (18, 59, 3)], seed=11)
    draw_wood_limb(
        c, [(14, 59, 6), (11, 49, 5), (12, 38, 5), (16, 28, 4), (23, 20, 4), (32, 17, 3), (40, 19, 3)],
        seed=13,
    )
    draw_wood_limb(c, [(45, 56, 3), (49, 53, 4), (54, 56, 3)], seed=15)
    draw_wood_limb(
        c, [(49, 56, 5), (51, 46, 5), (50, 36, 4), (46, 27, 4), (39, 19, 3), (29, 16, 3), (21, 18, 3)],
        seed=17,
    )
    # Intertwined 2-3px thorny briar cane runners & forked woody spurs
    draw_wood_limb(c, [(10, 52, 2), (15, 43, 3), (11, 34, 2), (18, 24, 2), (28, 19, 2)], mat="wood", seed=21)
    draw_wood_limb(c, [(53, 48, 2), (47, 40, 2), (51, 31, 2), (43, 22, 2), (34, 18, 2)], mat="wood", seed=23)
    draw_wood_limb(c, [(12, 37, 3), (8, 33, 2)], seed=25)
    draw_wood_limb(c, [(50, 35, 3), (55, 31, 2)], seed=27)

    # 4. Multi-Lobed 3D Serrated Briar & Leaf Canopy Clusters (8 overlapping serrated clumps)
    draw_foliage_clump(c, cx=53, cy=32, rx=8, ry=5, bright=4, shade_shift=0, seed=31)
    draw_foliage_clump(c, cx=10, cy=34, rx=8, ry=5, bright=5, shade_shift=0, seed=37)
    draw_foliage_clump(c, cx=47, cy=21, rx=9, ry=6, bright=5, shade_shift=0, seed=41)
    draw_foliage_clump(c, cx=15, cy=21, rx=10, ry=6, bright=5, shade_shift=0, seed=47)
    draw_foliage_clump(c, cx=38, cy=13, rx=9, ry=6, bright=5, shade_shift=0, seed=53)
    draw_foliage_clump(c, cx=25, cy=11, rx=10, ry=6, bright=5, shade_shift=0, seed=59)

    # Peek-through interwoven arch bark & asymmetric 2-3px hanging briar vine sprigs (keeping 25x35 path clear!)
    c.R(28, 17, 4, 2, "bark", 2)
    c.HL(28, 19, 4, "bark", 0)
    pad(c, 22, 22, 3, 4, "foliage", 2, notch=8)
    c.R(22, 22, 2, 2, "foliage", 3)
    pad(c, 39, 21, 3, 4, "foliage", 1, notch=4)
    c.R(39, 21, 2, 2, "foliage", 2)

    # Grounded left & right briar cushion skirts + woodland fern rosettes
    draw_foliage_clump(c, cx=9, cy=52, rx=7, ry=5, mat="moss", bright=5, shade_shift=0, seed=67)
    draw_foliage_clump(c, cx=55, cy=49, rx=7, ry=5, mat="foliage", bright=5, shade_shift=0, seed=71)
    fern_rosette(c, 16, 57)
    fern_rosette(c, 48, 54)

    # 5. Wild Briar Blossoms & Rosehip Berry Clusters (Contiguous 2x2..3x3 Clusters)
    for bx, by, lg in ((21, 8, True), (35, 10, False), (11, 18, True), (46, 18, False),
                       (7, 32, False), (53, 30, True), (6, 50, True), (54, 47, False)):
        bloom_cluster(c, bx, by, large=lg)
    for rx_p, ry_p in ((29, 12), (16, 22), (43, 22)):
        bloom_cluster(c, rx_p, ry_p, rosehip=True)

    # 6. Grounded 2px Opaque Contact Shadows ONLY Under Pillars (Walkable Center Stays Transparent!)
    c.foot_shadow(3, 59, 17, h=2, mat="foliage", t=0)
    c.foot_shadow(44, 56, 17, h=2, mat="foliage", t=0)
    clean_single_speckles(c)
    return c


def build_grove_ridge_pines(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-ridge-pines (96x64, 6x4 tiles): Rugged 3/4 stand of wind-sculpted pines on a slate ridge."""
    c = MaterialCanvas(96, 64, ramps)

    # 1. Multi-Tiered 3/4 Mossy Slate Ridge Spine (~38-42% Sunlit Top Planes + Cleaved Strata)
    slate_mass(c, 55, 37, 30, 7, 11, moss_cap=True, bright_top=True, seed=11)
    slate_mass(c, 23, 34, 38, 8, 14, moss_cap=True, bright_top=True, seed=17)
    c.R(58, 40, 3, 13, "stone", 0)
    c.VL(57, 41, 11, "stone", 1)
    slate_mass(c, 5, 41, 23, 7, 11, moss_cap=True, bright_top=True, seed=23)
    slate_mass(c, 33, 47, 22, 5, 8, moss_cap=True, bright_top=True, seed=29)
    slate_mass(c, 70, 44, 22, 5, 9, moss_cap=True, bright_top=False, seed=37)

    # 2. Back-Right Wind-Leaning Ridge Pine (Rooted on Upper-Right Terrace x=65, y=40)
    draw_foliage_clump(c, cx=60, cy=18, rx=9, ry=4, bright=4, shade_shift=-1, seed=11)
    draw_wood_limb(c, [(64, 39, 4), (60, 43, 3), (59, 49, 3)], seed=3)
    draw_wood_limb(c, [(67, 39, 4), (72, 43, 3), (74, 48, 2)], seed=5)
    draw_wood_limb(c, [(65, 40, 6), (63, 33, 5), (65, 25, 4), (68, 17, 4), (66, 12, 3)], seed=7)
    draw_wood_limb(c, [(65, 26, 3), (73, 24, 3), (79, 25, 2)], seed=9)
    c.R(63, 19, 4, 2, "bark", 0)
    draw_foliage_clump(c, cx=77, cy=25, rx=9, ry=4, bright=5, shade_shift=0, seed=13)
    draw_foliage_clump(c, cx=63, cy=23, rx=8, ry=4, bright=5, shade_shift=0, seed=17)
    draw_foliage_clump(c, cx=68, cy=12, rx=10, ry=4, bright=5, shade_shift=0, seed=19)

    # 3. Dominant Center-Left Wind-Sculpted Patriarch Pine (Anchored at x=38, y=38)
    draw_foliage_clump(c, cx=46, cy=14, rx=10, ry=4, bright=4, shade_shift=-1, seed=23)
    draw_foliage_clump(c, cx=27, cy=15, rx=9, ry=4, bright=4, shade_shift=-1, seed=29)
    draw_wood_limb(c, [(35, 37, 4), (29, 40, 4), (26, 46, 3), (25, 52, 3)], seed=31)
    draw_wood_limb(c, [(38, 38, 4), (37, 44, 4), (35, 50, 3), (34, 55, 3)], seed=33)
    draw_wood_limb(c, [(41, 37, 4), (47, 40, 3), (49, 46, 3), (48, 52, 2)], seed=35)
    draw_wood_limb(c, [(38, 38, 8), (36, 31, 7), (33, 23, 6), (35, 15, 5), (39, 9, 4), (37, 6, 3)], seed=37)
    draw_wood_limb(c, [(33, 25, 4), (25, 22, 3), (19, 21, 3)], seed=41)
    draw_wood_limb(c, [(36, 23, 4), (46, 21, 3), (54, 22, 3)], seed=43)
    draw_wood_limb(c, [(35, 14, 4), (28, 11, 3)], seed=45)
    draw_wood_limb(c, [(38, 13, 3), (46, 11, 3)], seed=47)
    c.R(33, 15, 5, 2, "bark", 0)
    c.R(35, 24, 5, 2, "bark", 0)
    for pcx, pcy, prx, ps in ((52, 22, 10, 51), (21, 21, 9, 53), (38, 25, 9, 57),
                              (28, 11, 9, 59), (45, 10, 10, 61), (36, 6, 11, 67)):
        draw_foliage_clump(c, cx=pcx, cy=pcy, rx=prx, ry=4, bright=5, shade_shift=0, seed=ps)

    # 4. Foreground-Left Cliff-Edge Pine (x=15, y=44) & Right Krummholz Dwarf Pine (x=79, y=46)
    draw_wood_limb(c, [(14, 43, 3), (10, 47, 3), (9, 52, 2)], seed=71)
    draw_wood_limb(c, [(17, 43, 3), (20, 48, 3), (20, 53, 2)], seed=73)
    draw_wood_limb(c, [(15, 44, 5), (12, 37, 5), (14, 30, 4), (17, 24, 3)], seed=75)
    draw_wood_limb(c, [(12, 36, 3), (7, 33, 3)], seed=77)
    for pcx, pcy, prx, ps in ((9, 33, 7, 79), (21, 31, 7, 83), (15, 23, 9, 89)):
        draw_foliage_clump(c, cx=pcx, cy=pcy, rx=prx, ry=4, bright=5, shade_shift=0, seed=ps)

    draw_wood_limb(c, [(77, 46, 3), (74, 50, 3)], seed=91)
    draw_wood_limb(c, [(79, 46, 4), (82, 40, 4), (86, 36, 3)], seed=93)
    draw_foliage_clump(c, cx=86, cy=36, rx=7, ry=4, bright=5, shade_shift=0, seed=97)
    draw_foliage_clump(c, cx=79, cy=32, rx=8, ry=4, bright=5, shade_shift=0, seed=101)

    # 5. Sheltered Ridge Crevice Ferns, Warm Bracket Fungi & Irregular 2px Contact Shadow
    fern_rosette(c, 29, 55)
    fern_rosette(c, 63, 53)
    c.R(40, 38, 4, 2, "fungi", 2)
    c.R(40, 38, 2, 1, "fungi", 3)
    c.R(41, 40, 3, 1, "fungi", 1)

    c.foot_shadow(7, 58, 23, h=2, mat="foliage", t=0)
    c.foot_shadow(31, 59, 25, h=2, mat="foliage", t=0)
    c.foot_shadow(56, 55, 15, h=2, mat="foliage", t=0)
    c.foot_shadow(71, 57, 19, h=2, mat="foliage", t=0)
    clean_single_speckles(c)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in (
        ("bd-eco-arch-briar-gate", build_arch_briar_gate),
        ("bd-eco-grove-ridge-pines", build_grove_ridge_pines),
    ):
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
