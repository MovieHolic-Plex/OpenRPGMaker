#!/usr/bin/env python3
"""se06_b02 generator: Sengoku/Edo Momiji, Sakura, Akamatsu Pine & Moso Bamboo (5 sprites).

Sprites:
  - se-w06-tree-crimson-momiji (64x64, 4x4 tiles)
  - se-w06-tree-yama-zakura    (64x64, 4x4 tiles)
  - se-w06-tree-shidare-zakura (64x64, 4x4 tiles)
  - se-w06-tree-akamatsu-pine  (64x64, 4x4 tiles)
  - se-w06-tree-moso-bamboo    (48x64, 3x4 tiles)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "se-w06-tree-crimson-momiji",
    "se-w06-tree-yama-zakura",
    "se-w06-tree-shidare-zakura",
    "se-w06-tree-akamatsu-pine",
    "se-w06-tree-moso-bamboo",
)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky cluster (never 1px speckle)."""
    w, h = max(2, int(w)), max(2, int(h))
    tc = max(0, min(c.ramp_len(mat) - 1, int(t)))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, tc)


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
    cherry_bands: bool = False,
    pine_scales: bool = False,
) -> None:
    """Sculpt a curved 3-7px 3D trunk, root, or bough with optional cherry lenticels or Akamatsu scales."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.3), 1)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            for o in range(-half, -half + w):
                px = int(round(cx)) + (0 if horiz else o)
                py = int(round(cy)) + (o if horiz else 0)
                frac = (o + half) / max(1, w - 1)
                if cherry_bands and (py % 4 == 0) and 0.12 <= frac <= 0.72:
                    c.P(px, py, "cedar", 4 if frac < 0.45 else 3)
                    continue
                if pine_scales and ((px // 2 + py // 3) % 3 == 0) and frac < 0.72:
                    c.P(px, py, "aka", 6 if frac < 0.35 else 4)
                    continue
                if frac <= 0.30:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.66:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def rock_boulder(
    c: MaterialCanvas,
    top_pts: list[tuple[float, float]],
    front_h: int,
    *,
    mat: str = "stone",
    top_t: int = 4,
    front_t: int = 2,
    seed: int = 1,
) -> None:
    """Faceted 3/4 mossy garden stone with clear top plane & front face."""
    xs = [int(round(p[0])) for p in top_pts]
    x_min, x_max = min(xs), max(xs)
    w_span = max(1, x_max - x_min)
    tmp = MaterialCanvas(c.w, c.h, {"m": [(40, 40, 50), (80, 80, 90)]})
    tmp.poly(top_pts, lambda x, y: ("m", 1))
    mask: set[tuple[int, int]] = set()
    col_bot: dict[int, int] = {}
    for y in range(c.h):
        for x in range(c.w):
            if tmp.on(x, y):
                mask.add((x, y))
                col_bot[x] = max(y, col_bot.get(x, y))
    for x, yb in sorted(col_bot.items()):
        nx = (x - x_min) / float(w_span)
        fh = max(2, front_h + (((x // 3 + seed) % 2) - 1))
        ft = front_t + (1 if nx < 0.32 else 0 if nx < 0.72 else -1)
        for dy in range(1, fh + 1):
            c.P(x, yb + dy, mat, max(0, ft - (1 if dy in (1, fh) else 0)))
    rmax = c.ramp_len(mat) - 1
    for x, y in mask:
        nx = (x - x_min) / float(w_span)
        if y == col_bot[x] and nx < 0.80:
            t = min(rmax, top_t + 1)
        else:
            _, t = tex_cluster(x, y, mat, top_t, s=seed + 7, scale=3, amt=0.32)
        c.P(x, y, mat, max(1, min(rmax, t)))


def sculpt_foliage_shelf(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str,
    sec_mat: str,
    hi_mat: str,
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    flat_bottom: bool = True,
    seed: int = 1,
) -> None:
    """Sculpt a stepped 2-5px Japanese foliage cloud pad or blossom cluster (zero smooth ellipses)."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry, ry + 1):
        ny = row / max(1.0, float(ry))
        if flat_bottom and ny > 0.0:
            profile = math.sqrt(max(0.0, 1.0 - (ny * 0.76) ** 2))
        else:
            profile = math.sqrt(max(0.0, 1.0 - (ny * 0.98) ** 2))
        band = (row + ry) // 2
        jl = ((h32(band, 1, seed) % 3) - 1) * (1 if abs(ny) < 0.82 else 0)
        jr = ((h32(band, 2, seed) % 3) - 1) * (1 if abs(ny) < 0.82 else 0)
        span = int(round(rx * profile))
        if span < 2:
            continue
        for x in range(cx - span + jl, cx + span + jr + 1):
            if row == ry and ((x - cx + seed * 3) // 3) % 2 == 1:
                continue
            mask.add((x, cy + row))

    # Stepped 3-5px outer foliage/blossom tuft tabs
    tabs = [
        (-rx + 1, 0, 4, 2),
        (rx - 3, 1, 4, 2),
        (-rx // 2 - 1, -ry, 4, 2),
        (rx // 3, -ry + 1, 4, 2),
        (-rx // 3, ry, 4, 2),
        (rx // 3 - 1, ry, 3, 2),
    ]
    for ox, oy, tw, th in tabs:
        jx = (h32(ox, oy, seed + 9) % 3) - 1
        for dy in range(th):
            for dx in range(tw):
                mask.add((cx + ox + jx + dx, cy + oy + dy))

    canopy_set = {"foliage", "teal", "midori", "green", "moss", "maple", "aka", "red", "orange", "pink", "coolwhite"}
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in canopy_set:
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 23) % 3) - 1) * 0.15
        lit = -0.50 * nx - 0.82 * ny + cj
        use_sec = (h32(bx, by, seed + 41) % 3 == 0)
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.48 or lit < -0.42:
            t = min(rmax, shd_t)
        elif lit < -0.06:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    fans = [
        (-rx // 2, -ry // 2, 4, 2, top_t, hi_mat),
        (-2, -ry + 1, 5, 2, top_t, hi_mat if hi_mat == "coolwhite" else main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), main_mat),
        (-rx // 2 - 1, 0, 4, 2, max(mid_t, top_t - 1), main_mat),
        (1, 0, 4, 2, mid_t, sec_mat),
    ]
    for ox, oy, fw, fh, ft, fmat in fans:
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if (fx + dx, fy + dy) in mask:
                    c.P(fx + dx, fy + dy, fmat, tone)
        for dx in range(1, fw - 1):
            if (fx + dx, fy + fh) in mask:
                c.P(fx + dx, fy + fh, sec_mat, max(0, min(n_sec - 1, shd_t)))


def finalize_sprite(c: MaterialCanvas, shadow_y_start: int | None = None) -> None:
    """Eliminate 1px isolated speckles, then apply Derek Yu v3.1 45-deg top-left selective outline."""
    for _ in range(3):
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
                if len(orth) >= 2 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    canopy_mats = {"foliage", "teal", "midori", "green", "moss", "maple", "aka", "red", "orange", "pink", "coolwhite", "yellow"}
    y_lim = shadow_y_start if shadow_y_start is not None else c.h
    for y in range(min(c.h, y_lim)):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink":
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or (y + 1 < y_lim and snap[y + 1][x] is None)
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in canopy_mats:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 0 if rt_e else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 7 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))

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
            if len(orth) >= 3 and cur not in orth:
                best = max(set(orth), key=orth.count)
                c.P(x, y, best[0], best[1])


def build_tree_crimson_momiji(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-tree-crimson-momiji (64x64): Multi-tiered scarlet/vermilion Momiji over forked dark trunk."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear crimson canopy shelf behind forked trunk
    sculpt_foliage_shelf(c, 45, 29, 11, 5, main_mat="maple", sec_mat="red", hi_mat="aka", top_t=3, mid_t=2, shd_t=0, seed=11)

    # 2. Mossy forest floor mound + fallen scarlet Momiji leaf drift around roots
    stamp_pad(c, 12, 54, 15, 5, "moss", 4)
    stamp_pad(c, 26, 55, 16, 4, "moss", 3)
    stamp_pad(c, 40, 54, 12, 5, "foliage", 2)
    stamp_pad(c, 14, 56, 4, 2, "aka", 5)
    stamp_pad(c, 21, 57, 3, 2, "orange", 4)
    stamp_pad(c, 43, 56, 4, 2, "maple", 4)
    stamp_pad(c, 36, 57, 3, 2, "red", 4)

    # 3. Graceful forked dark Momiji trunk & sinuous horizontal branches (visible between tiers!)
    thick_limb(c, [(29, 53, 5), (21, 57, 4), (16, 59, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(34, 53, 5), (42, 57, 4), (47, 59, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    thick_limb(c, [(31, 56, 8), (30, 44, 7), (32, 36, 6)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    # Graceful wide fork at y=38
    thick_limb(c, [(30, 41, 5), (19, 34, 4), (11, 30, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(33, 40, 5), (45, 34, 4), (53, 31, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0, horiz=True)
    thick_limb(c, [(31, 36, 5), (24, 24, 4), (19, 16, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(33, 36, 5), (40, 23, 4), (45, 16, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 4. Sculpted Multi-Tiered Scarlet & Vermilion Japanese Maple Shelves (occupies 4x4 grid cleanly)
    # Lower floating lateral maple shelves (y=26..36, leaving center fork visible!)
    sculpt_foliage_shelf(c, 13, 30, 10, 4, main_mat="maple", sec_mat="aka", hi_mat="orange", top_t=5, mid_t=4, shd_t=1, seed=21)
    sculpt_foliage_shelf(c, 51, 31, 10, 4, main_mat="maple", sec_mat="red", hi_mat="aka", top_t=5, mid_t=3, shd_t=0, seed=22)

    # Mid-crown stepped scarlet & vermilion terraces (y=16..27)
    sculpt_foliage_shelf(c, 19, 21, 12, 5, main_mat="aka", sec_mat="maple", hi_mat="orange", top_t=6, mid_t=4, shd_t=1, seed=23)
    sculpt_foliage_shelf(c, 45, 22, 12, 5, main_mat="maple", sec_mat="aka", hi_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=24)
    sculpt_foliage_shelf(c, 32, 24, 11, 4, main_mat="maple", sec_mat="red", hi_mat="aka", top_t=5, mid_t=3, shd_t=1, seed=25)

    # Upper sunlit autumn-fire crown shelves (y=4..16, x=8..55)
    sculpt_foliage_shelf(c, 18, 11, 11, 4, main_mat="aka", sec_mat="orange", hi_mat="yellow", top_t=6, mid_t=5, shd_t=1, seed=26)
    sculpt_foliage_shelf(c, 45, 12, 11, 4, main_mat="aka", sec_mat="maple", hi_mat="orange", top_t=5, mid_t=4, shd_t=1, seed=27)
    sculpt_foliage_shelf(c, 31, 8, 12, 4, main_mat="aka", sec_mat="orange", hi_mat="yellow", top_t=6, mid_t=4, shd_t=2, seed=28)

    finalize_sprite(c, shadow_y_start=60)
    c.foot_shadow(13, 60, 38, h=2, mat="ink", t=0)
    return c


def build_tree_yama_zakura(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-tree-yama-zakura (64x64): Luminous pale-pink blossom crown + banded cherry bark + petal drift."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear blossom pockets behind upper limbs
    sculpt_foliage_shelf(c, 17, 29, 11, 5, main_mat="pink", sec_mat="red", hi_mat="pink", top_t=3, mid_t=2, shd_t=0, seed=31)
    sculpt_foliage_shelf(c, 47, 30, 11, 5, main_mat="pink", sec_mat="red", hi_mat="pink", top_t=3, mid_t=1, shd_t=0, seed=32)

    # 2. Mossy forest base & fallen pale-pink cherry petal drift around roots (y=52..59)
    stamp_pad(c, 11, 53, 16, 5, "moss", 4)
    stamp_pad(c, 26, 54, 15, 5, "green", 3)
    stamp_pad(c, 39, 53, 14, 5, "moss", 3)
    # Luminous fallen petal drift clusters
    for px, py, pw, ph, pmat, pt in (
        (12, 55, 5, 2, "pink", 5),
        (15, 56, 3, 2, "coolwhite", 5),
        (22, 57, 4, 2, "pink", 4),
        (37, 56, 5, 2, "pink", 5),
        (40, 55, 3, 2, "coolwhite", 4),
        (45, 57, 4, 2, "pink", 3),
    ):
        stamp_pad(c, px, py, pw, ph, pmat, pt)

    # 3. Dark horizontally-banded wild cherry trunk (cherry_bands=True) & spreading boughs
    thick_limb(c, [(28, 51, 5), (19, 57, 4), (15, 59, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, cherry_bands=True)
    thick_limb(c, [(35, 51, 5), (43, 57, 4), (48, 59, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0, cherry_bands=True)
    thick_limb(c, [(31, 56, 9), (31, 42, 8), (32, 33, 7)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0, cherry_bands=True)
    thick_limb(c, [(29, 38, 5), (19, 31, 4), (11, 27, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(34, 38, 5), (45, 32, 4), (53, 28, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0, horiz=True)

    # 4. Luminous Pale-Pink Yama-Zakura Blossom Crown (billowing 3/4 clouds + copper young leaf tufts)
    sculpt_foliage_shelf(c, 13, 26, 10, 6, main_mat="pink", sec_mat="pink", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, flat_bottom=False, seed=33)
    sculpt_foliage_shelf(c, 51, 27, 10, 6, main_mat="pink", sec_mat="red", hi_mat="pink", top_t=4, mid_t=3, shd_t=1, flat_bottom=False, seed=34)
    sculpt_foliage_shelf(c, 31, 28, 12, 6, main_mat="pink", sec_mat="pink", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, flat_bottom=False, seed=35)

    sculpt_foliage_shelf(c, 19, 17, 12, 6, main_mat="pink", sec_mat="coolwhite", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, flat_bottom=False, seed=36)
    sculpt_foliage_shelf(c, 45, 18, 12, 6, main_mat="pink", sec_mat="pink", hi_mat="coolwhite", top_t=5, mid_t=3, shd_t=1, flat_bottom=False, seed=37)
    sculpt_foliage_shelf(c, 32, 19, 12, 6, main_mat="pink", sec_mat="coolwhite", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, flat_bottom=False, seed=38)

    sculpt_foliage_shelf(c, 22, 10, 11, 5, main_mat="pink", sec_mat="coolwhite", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, flat_bottom=False, seed=39)
    sculpt_foliage_shelf(c, 42, 11, 11, 5, main_mat="pink", sec_mat="pink", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, flat_bottom=False, seed=40)
    sculpt_foliage_shelf(c, 31, 7, 11, 4, main_mat="pink", sec_mat="coolwhite", hi_mat="coolwhite", top_t=5, mid_t=5, shd_t=2, flat_bottom=False, seed=41)

    # Authentic Yama-zakura young copper-green spring leaf accents tucked between blossom billows
    for lx, ly, lmat, lt in ((15, 21, "aka", 5), (27, 13, "moss", 4), (40, 22, "aka", 4), (35, 11, "green", 4)):
        stamp_pad(c, lx, ly, 4, 2, lmat, lt)

    finalize_sprite(c, shadow_y_start=60)
    c.foot_shadow(11, 60, 42, h=2, mat="ink", t=0)
    return c


def build_tree_shidare_zakura(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-tree-shidare-zakura (64x64): Cascading weeping pink cherry blossom curtains over mossy stones."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear weeping blossom strands behind the gnarled cherry trunk
    for wx, wy0, wy1 in ((17, 25, 45), (23, 26, 44), (41, 26, 45), (47, 25, 46)):
        for y in range(wy0, wy1):
            sway = (y - wy0) // 7
            c.R(wx + sway, y, 3, 2, "pink", 2 if (y // 3) % 2 == 0 else 1)

    # 2. Mossy temple garden boulders & petal-strewn ground around base (y=48..59)
    rock_boulder(c, [(9, 50), (21, 49), (24, 54), (18, 57), (8, 55)], 4, mat="stone", top_t=4, front_t=2, seed=13)
    rock_boulder(c, [(41, 51), (53, 50), (56, 55), (49, 58), (40, 56)], 4, mat="stone", top_t=3, front_t=1, seed=19)
    stamp_pad(c, 10, 49, 8, 4, "moss", 4)
    stamp_pad(c, 43, 50, 8, 4, "moss", 3)
    stamp_pad(c, 23, 55, 18, 4, "moss", 3)
    stamp_pad(c, 13, 52, 4, 2, "pink", 5)
    stamp_pad(c, 46, 53, 4, 2, "pink", 4)
    stamp_pad(c, 26, 57, 5, 2, "coolwhite", 4)

    # 3. Gnarled dark weeping-cherry trunk & high umbrella-arching boughs
    thick_limb(c, [(29, 52, 5), (22, 58, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, cherry_bands=True)
    thick_limb(c, [(35, 52, 5), (41, 58, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0, cherry_bands=True)
    thick_limb(c, [(31, 56, 8), (30, 40, 7), (32, 26, 6)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0, cherry_bands=True)
    thick_limb(c, [(30, 29, 5), (18, 22, 4), (10, 24, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(34, 29, 5), (46, 23, 4), (54, 25, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0, horiz=True)

    # 4. Upper Umbrella Domed Pink Cherry Crown (y=4..25)
    sculpt_foliage_shelf(c, 15, 20, 11, 5, main_mat="pink", sec_mat="coolwhite", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, seed=51)
    sculpt_foliage_shelf(c, 49, 21, 11, 5, main_mat="pink", sec_mat="pink", hi_mat="coolwhite", top_t=5, mid_t=3, shd_t=1, seed=52)
    sculpt_foliage_shelf(c, 32, 19, 13, 5, main_mat="pink", sec_mat="coolwhite", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, seed=53)
    sculpt_foliage_shelf(c, 23, 11, 12, 5, main_mat="pink", sec_mat="coolwhite", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, seed=54)
    sculpt_foliage_shelf(c, 41, 12, 12, 5, main_mat="pink", sec_mat="pink", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, seed=55)
    sculpt_foliage_shelf(c, 32, 7, 11, 4, main_mat="pink", sec_mat="coolwhite", hi_mat="coolwhite", top_t=5, mid_t=5, shd_t=2, seed=56)

    # 5. Foreground Cascading Weeping Blossom Curtains (stepped 3-4px garlands swaying down to y=49!)
    curtains = [
        (6, 22, 46, True),
        (12, 23, 48, True),
        (19, 23, 43, True),
        (26, 24, 39, True),
        (37, 24, 40, False),
        (44, 24, 45, False),
        (51, 23, 48, False),
        (56, 23, 46, False),
    ]
    for cx0, y0, y1, sun_left in curtains:
        for y in range(y0, y1, 3):
            sway = 1 if ((y - y0) // 6) % 2 == 1 else 0
            px = cx0 + sway
            bead_idx = (y - y0) // 3
            if sun_left:
                mat = "coolwhite" if bead_idx == 0 else "pink"
                tone = 5 if bead_idx < 3 else (4 if bead_idx < 6 else 3)
            else:
                mat = "pink"
                tone = 4 if bead_idx < 2 else (3 if bead_idx < 5 else 2)
            stamp_pad(c, px, y, 3, 3, mat, tone)
            c.P(px + 2, y + 2, "red" if not sun_left else "pink", 2 if not sun_left else 3)

    finalize_sprite(c, shadow_y_start=60)
    c.foot_shadow(9, 60, 46, h=2, mat="ink", t=0)
    return c


def build_tree_akamatsu_pine(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-tree-akamatsu-pine (64x64): Expressive S-curved red-barked Japanese pine + flat needle clouds."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Mossy granite anchor boulder & pine-needle forest mound at base (x=10..51, y=48..59)
    rock_boulder(c, [(11, 50), (27, 49), (31, 54), (24, 58), (10, 55)], 5, mat="stone", top_t=4, front_t=2, seed=21)
    stamp_pad(c, 12, 49, 11, 4, "moss", 5)
    stamp_pad(c, 27, 54, 21, 5, "moss", 3)
    stamp_pad(c, 36, 55, 11, 4, "foliage", 2)

    # 2. Expressive S-Curved Terracotta-Red Akamatsu Trunk & Outstretched Niwaki Boughs (pine_scales=True!)
    # Root grip hugging the mossy granite rock
    thick_limb(c, [(25, 51, 5), (18, 56, 4), (14, 59, 3)], "aka", "cedar", "wood", lit_t=5, mid_t=4, shd_t=1, pine_scales=True)
    thick_limb(c, [(31, 51, 5), (40, 57, 4), (46, 59, 3)], "aka", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, pine_scales=True)
    # Dramatic S-bend red-barked main trunk: base (29,55) -> sweeps left (19,40) -> sweeps up-right (35,24) -> crown (31,12)
    thick_limb(
        c,
        [(29, 55, 8), (22, 46, 7), (19, 38, 7), (26, 29, 6), (35, 22, 5), (31, 13, 4)],
        "aka",
        "cedar",
        "wood",
        lit_t=5,
        mid_t=3,
        shd_t=1,
        pine_scales=True,
    )
    # Horizontal sculpted pine branches reaching out to hold separated emerald cloud pads
    thick_limb(c, [(20, 38, 5), (12, 34, 4)], "aka", "cedar", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(25, 33, 5), (41, 33, 4), (50, 34, 3)], "aka", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(30, 25, 4), (18, 22, 4)], "aka", "cedar", "wood", lit_t=5, mid_t=4, shd_t=1, horiz=True)
    thick_limb(c, [(35, 22, 4), (47, 20, 3)], "aka", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # 3. 5 Crisp Flat-Bottomed Sculpted Emerald Needle Clouds (separated so red S-trunk shines!)
    # Lower-left cloud pad (x=2..23, y=28..36)
    sculpt_foliage_shelf(c, 12, 32, 10, 4, main_mat="foliage", sec_mat="teal", hi_mat="green", top_t=5, mid_t=3, shd_t=1, flat_bottom=True, seed=61)
    # Lower-right sweeping welcoming bough cloud ("sashi-eda", x=37..61, y=29..37)
    sculpt_foliage_shelf(c, 49, 33, 12, 4, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=0, flat_bottom=True, seed=62)
    # Mid-left cloud pad (x=6..30, y=16..24)
    sculpt_foliage_shelf(c, 18, 20, 11, 4, main_mat="foliage", sec_mat="green", hi_mat="moss", top_t=6, mid_t=4, shd_t=1, flat_bottom=True, seed=63)
    # Mid-right cloud pad (x=37..59, y=15..23)
    sculpt_foliage_shelf(c, 48, 19, 10, 4, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, flat_bottom=True, seed=64)
    # Apex crown cloud pad (x=18..46, y=4..13)
    sculpt_foliage_shelf(c, 32, 9, 13, 4, main_mat="foliage", sec_mat="green", hi_mat="moss", top_t=6, mid_t=4, shd_t=1, flat_bottom=True, seed=65)

    finalize_sprite(c, shadow_y_start=60)
    c.foot_shadow(10, 60, 40, h=2, mat="ink", t=0)
    return c


def build_tree_moso_bamboo(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-tree-moso-bamboo (48x64): Cluster of 4 tall jade-green Moso bamboo culms + nodes + shoots."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Grounded 3/4 mossy rhizome mound, garden stone & low bamboo leaf litter (x=5..42, y=51..59)
    rock_boulder(c, [(6, 52), (16, 51), (18, 55), (13, 58), (5, 56)], 3, mat="stone", top_t=4, front_t=2, seed=31)
    stamp_pad(c, 7, 51, 8, 3, "moss", 4)
    stamp_pad(c, 15, 53, 18, 6, "moss", 3)
    stamp_pad(c, 30, 53, 12, 6, "foliage", 2)
    stamp_pad(c, 18, 56, 5, 2, "yellow", 3)  # fallen dry bamboo sheath litter

    # 2. Rear feathery bamboo leaf cushion behind upper culms (y=6..28)
    sculpt_foliage_shelf(c, 24, 17, 17, 8, main_mat="foliage", sec_mat="teal", hi_mat="green", top_t=4, mid_t=2, shd_t=0, seed=71)

    # 3. 4 Tall Jade-Green Moso Bamboo Culms with Crisp Horizontal Node Rings (staggered 3/4 Y-depth!)
    culm_specs = [
        # (pts, width, lit_mat, shd_mat, lit_t, mid_t, shd_t, node_offset)
        ([(19, 55), (18, 36), (16, 18), (14, 7)], 4, "green", "foliage", 4, 3, 1, 2),   # Back-left culm #2
        ([(30, 55), (31, 36), (33, 18), (35, 8)], 4, "foliage", "teal", 4, 3, 1, 5),    # Back-right culm #3
        ([(12, 58), (11, 38), (10, 20), (9, 9)], 4, "green", "foliage", 5, 4, 2, 0),    # Front-left sunlit culm #1
        ([(36, 58), (37, 39), (38, 21), (39, 10)], 4, "green", "foliage", 4, 3, 1, 3),  # Front-right culm #4
    ]
    for pts, w, lmat, smat, lt, mt, st, noff in culm_specs:
        for idx in range(len(pts) - 1):
            x0, y0 = pts[idx]
            x1, y1 = pts[idx + 1]
            dy_tot = max(1, abs(y1 - y0))
            for s in range(dy_tot + 1):
                u = s / float(dy_tot)
                cx = int(round(x0 + (x1 - x0) * u))
                cy = int(round(y0 + (y1 - y0) * u))
                c.P(cx - 1, cy, lmat, lt)
                c.P(cx, cy, lmat, mt)
                c.P(cx + 1, cy, smat, max(1, mt - 1))
                c.P(cx + 2, cy, smat, st)
                if (cy + noff) % 7 == 0 and y1 + 3 <= cy <= y0 - 2:
                    c.HL(cx - 1, cy, w, "moss", 5)
                    c.HL(cx - 1, cy + 1, w, smat, max(0, st - 1))

    # 2 Plump conical Takenoko bamboo shoots at base (x=22..26 and x=40..43)
    for sx, sy in ((23, 52), (40, 53)):
        c.R(sx, sy + 2, 4, 4, "wood", 3)
        c.R(sx, sy + 2, 2, 4, "yellow", 4)
        c.R(sx + 1, sy, 2, 2, "green", 4)
        c.HL(sx, sy + 4, 4, "cedar", 4)

    # 4. Crisp Feathery Stepped Jade Bamboo Leaf Sprays across upper canopy (y=3..29, x=2..45)
    spray_clusters = [
        # Sunlit top-left & apex sprays
        (7, 13, "green", 5), (12, 8, "midori", 6), (19, 5, "green", 5), (25, 4, "midori", 6),
        (4, 18, "green", 5), (10, 16, "foliage", 5), (16, 12, "green", 5), (23, 10, "green", 4),
        (5, 24, "foliage", 4), (13, 22, "green", 4), (21, 18, "foliage", 4),
        # Right & mid-right sprays
        (31, 6, "green", 4), (37, 10, "midori", 5), (41, 15, "green", 4),
        (28, 14, "foliage", 4), (35, 17, "foliage", 3), (41, 21, "teal", 3),
        (26, 22, "foliage", 3), (34, 24, "teal", 3), (40, 26, "foliage", 2),
        # Mid-stem side nodal twig sprays for natural Arashiyama rhythm
        (6, 33, "green", 5), (40, 35, "foliage", 3),
    ]
    for sx, sy, smat, st in spray_clusters:
        stamp_pad(c, sx, sy, 5, 2, smat, st)
        stamp_pad(c, sx + 1, sy + 1, 4, 2, "foliage" if smat != "teal" else "teal", max(1, st - 2))

    finalize_sprite(c, shadow_y_start=60)
    c.foot_shadow(6, 60, 37, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    allowed = load_palette(PALETTE_PATH)
    builders = {
        "se-w06-tree-crimson-momiji": build_tree_crimson_momiji,
        "se-w06-tree-yama-zakura": build_tree_yama_zakura,
        "se-w06-tree-shidare-zakura": build_tree_shidare_zakura,
        "se-w06-tree-akamatsu-pine": build_tree_akamatsu_pine,
        "se-w06-tree-moso-bamboo": build_tree_moso_bamboo,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True, check_craft=True)
        assert rep.ok, f"{sprite_id} verify failed: {rep.errors}"
        assert rep.dark_outline_ratio == 0.0, f"{sprite_id} dk={rep.dark_outline_ratio}"
        assert rep.flat_rect_ratio <= 0.05, f"{sprite_id} fl={rep.flat_rect_ratio}"
        assert rep.unique_colors >= 10, f"{sprite_id} colors={rep.unique_colors}"
        assert rep.oklab_dl_span >= 45.0, f"{sprite_id} dL={rep.oklab_dl_span}"
        print(
            f"Generated {out_path.name:36s} ({canvas.w}x{canvas.h}) "
            f"colors={rep.unique_colors} dL={rep.oklab_dl_span:.1f} dk={rep.dark_outline_ratio:.2f} fl={rep.flat_rect_ratio:.2f}"
        )


if __name__ == "__main__":
    main()
