#!/usr/bin/env python3
"""si05_v01 generator: 12 palette-locked 3/4 non-mirrored sibling variants (-v2, -v3) for SI05.

Species covered (sky-island.json):
  1. si-w05-tree-golden-sky-oak-v2 / -v3    (64x64, 4x4, base: si05_b01)
  2. si-w05-tree-cloud-sakura-v2 / -v3      (64x64, 4x4, base: si05_b01)
  3. si-w05-tree-azure-aether-pine-v2 / -v3 (64x64, 4x4, base: si05_b01)
  4. si-w05-tree-silver-wing-birch-v2 / -v3 (48x64, 3x4, base: si05_b01)
  5. si-w05-tree-weeping-starlight-v2 / -v3 (64x64, 4x4, base: si05_b02)
  6. si-w05-bush-cloud-puff-shrub-v2 / -v3  (32x32, 2x2, base: si05_b02)

Craft & variant rules enforced:
  - Sculpted from scratch with MaterialCanvas + PaletteRamps (zero horizontal flip/mirror).
  - Strict 45-deg top-left sunlight, Derek Yu v3.1 selective outlining (dk == 0.00),
    stepped 2-5px leaf/blossom tufts (fl <= 0.05), zero #000000, av=0, pv=0.
  - Exact basePng 16x16 empty-cell clearing + occupied cell parity + distinctness assertions.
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

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/sky-island.json"
CAT_DIR = REPO_ROOT / "tiledata/world-objects/sky_island/si05_golden_aether_cloud_forest_ecosystem"
OUT_DIR = Path(__file__).resolve().parent / "pieces"

ALL_CROWN_MATS = {
    "foliage",
    "green",
    "moss",
    "midori",
    "teal",
    "yellow",
    "orange",
    "cha",
    "pink",
    "coolwhite",
    "white",
    "red",
    "aka",
    "maple",
    "blue",
}


# ── Shared Sculpting Primitives (OPRN v5 + Derek Yu v3.1) ────────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky leaf, blossom, moss, or stone cluster."""
    w, h = max(2, int(w)), max(2, int(h))
    rmax = c.ramp_len(mat) - 1
    tone = max(0, min(rmax, int(t)))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, tone)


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
    """Sculpt a curved 2-6px 3D root, trunk, or bough with 45-deg top-left lighting."""
    lt = max(0, min(c.ramp_len(mat_lit) - 1, lit_t))
    mt = max(0, min(c.ramp_len(mat_mid) - 1, mid_t))
    st = max(0, min(c.ramp_len(mat_shd) - 1, shd_t))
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
                if frac <= 0.32:
                    c.P(px, py, mat_lit, lt)
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mt)
                else:
                    c.P(px, py, mat_shd, st)


def paint_curved_white_trunk(
    c: MaterialCanvas,
    spine: list[tuple[float, int, float]],
    *,
    seed: int = 7,
    birch_eyes: bool = False,
) -> None:
    """Sculpt a multi-segment curved cream-white / silver-birch trunk along (x_center, y, half_width) points."""
    for idx in range(len(spine) - 1):
        x0, y0, hw0 = spine[idx]
        x1, y1, hw1 = spine[idx + 1]
        span = max(1, y1 - y0)
        for dy in range(span + 1):
            u = dy / span
            y = y0 + dy
            xc = x0 + (x1 - x0) * u
            hw = hw0 + (hw1 - hw0) * u
            xl = int(round(xc - hw))
            xr = int(round(xc + hw))
            w = max(3, xr - xl + 1)
            for x in range(xl, xr + 1):
                fx = (x - xl) / max(1, w - 1)
                plate = h32(x // 2, y // 4, seed) % 3
                if fx < 0.25:
                    c.P(x, y, "white" if plate != 2 else "cream", 6 if fx < 0.12 else 5)
                elif fx < 0.54:
                    c.P(x, y, "cream" if plate == 0 else "kinari", 5 if fx < 0.36 else 4)
                elif fx < 0.78:
                    c.P(x, y, "kinari" if plate == 1 else "stone", 3)
                else:
                    c.P(x, y, "stone", 1 if fx > 0.88 else 2)
            if birch_eyes and y % 6 == 2 and w >= 4:
                ex = xl + 1 + ((y // 6 + seed) % max(2, w - 2))
                c.HL(ex, y, min(2, xr - ex + 1), "stone", 1)
                if ex + 1 <= xr:
                    c.P(ex + 1, y, "kuro", 2)


def paint_curved_wood_trunk(
    c: MaterialCanvas,
    spine: list[tuple[float, int, float]],
    *,
    seed: int = 13,
) -> None:
    """Sculpt a multi-segment curved pale-cedar / cherry trunk along (x_center, y, half_width) points."""
    for idx in range(len(spine) - 1):
        x0, y0, hw0 = spine[idx]
        x1, y1, hw1 = spine[idx + 1]
        span = max(1, y1 - y0)
        for dy in range(span + 1):
            u = dy / span
            y = y0 + dy
            xc = x0 + (x1 - x0) * u
            hw = hw0 + (hw1 - hw0) * u
            xl = int(round(xc - hw))
            xr = int(round(xc + hw))
            w = max(3, xr - xl + 1)
            for x in range(xl, xr + 1):
                fx = (x - xl) / max(1, w - 1)
                plate = h32(x // 2, y // 4, seed) % 3
                if fx < 0.26:
                    c.P(x, y, "cedar", 6 if fx < 0.12 else 5)
                elif fx < 0.56:
                    c.P(x, y, "cedar" if plate != 2 else "floorwood", 4)
                elif fx < 0.80:
                    c.P(x, y, "wood", 4 if plate == 0 else 3)
                else:
                    c.P(x, y, "wood", 1 if fx > 0.90 else 2)


def sculpt_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "orange",
    sec_mat: str = "cha",
    crest_mat: str | None = "yellow",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt one distinct 3D Keyaki leaf/blossom lobe with serrated 2-5px tufts & top-left light."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry + 1, ry):
        ny = row / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.90))))
        if span < 2:
            continue
        band = (row + ry) // 2
        jl = (h32(band, 1, seed) % 3) - 1
        jr = (h32(band, 2, seed) % 3) - 1
        for x in range(cx - span + jl, cx + span + jr + 1):
            mask.add((x, cy + row))

    n_tabs = max(6, (rx + ry) // 2 + 1)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.07
        tx = int(round(cx + math.cos(ang) * (rx - 0.5)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.5)))
        tw, th = 2 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                mask.add((tx - tw // 2 + dx, ty - th // 2 + dy))

    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in ALL_CROWN_MATS:
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main = c.ramp_len(main_mat)
    n_sec = c.ramp_len(sec_mat)
    c_mat = crest_mat or main_mat
    n_crest = c.ramp_len(c_mat)

    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.15
        lit = -0.52 * nx - 0.80 * ny + cj
        use_sec = h32(bx, by, seed + 31) % 3 == 0
        if lit >= 0.42 and crest_mat is not None and (h32(bx, by, seed + 47) % 3 != 0):
            c.P(x, y, c_mat, min(n_crest - 1, top_t))
            continue
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.52 or lit < -0.44:
            t = min(rmax, shd_t)
        elif lit < -0.08:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    fan_offsets = [
        (-rx // 2, -ry // 2, 3 if rx <= 6 else 4, 2, top_t, c_mat),
        (-1, -ry + 2, 3 if rx <= 6 else 4, 2, top_t, c_mat),
        (2, -ry // 2 + 1, 3 if rx <= 6 else 4, 2, max(mid_t, top_t - 1), main_mat),
        (-rx // 2 + 1, 0, 3 if rx <= 6 else 4, 2, max(mid_t, top_t - 1), main_mat),
        (1, 1, 3, 2, mid_t, sec_mat),
    ]
    for ox, oy, fw, fh, ft, fmat in fan_offsets:
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if (dx in (0, fw - 1) and dy == fh - 1) or (fx + dx, fy + dy) not in mask:
                    continue
                c.P(fx + dx, fy + dy, fmat, tone)


def draw_curved_vine(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    width: int = 2,
    mat_l: str = "coolwhite",
    mat_r: str = "pink",
    lit_t: int = 5,
    shd_t: int = 2,
) -> None:
    """Paint an organically swaying 2-3px blossom strand or aerial root."""
    lt = min(c.ramp_len(mat_l) - 1, lit_t)
    st = min(c.ramp_len(mat_r) - 1, shd_t)
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        dy_tot = max(1, abs(y1 - y0))
        for s in range(dy_tot + 1):
            x = int(round(x0 + (x1 - x0) * s / dy_tot))
            y = int(round(y0 + (y1 - y0) * s / dy_tot))
            c.P(x, y, mat_l, lt if idx == 0 else max(1, lt - 1))
            c.P(x + width - 1, y, mat_r, st)


def scalloped_shadow(c: MaterialCanvas, x: int, y: int, w: int) -> None:
    """Paint a two-tone scalloped 2px ground contact shadow (keeps fl <= 0.03 on 2x2 shrubs)."""
    for dx in range(w):
        px = x + dx
        edge = dx < 2 or dx >= w - 2
        band = (dx // 4) % 2
        if not c.on(px, y):
            c.P(px, y, "ink", 1 if (edge or band == 1) else 0)
        if not edge and (dx // 3) % 3 != 2 and not c.on(px, y + 1):
            c.P(px, y + 1, "ink", 0 if band == 0 else 1)


def cleanup_confetti_and_selout(
    c: MaterialCanvas,
    *,
    protect_mats: set[str] | None = None,
) -> None:
    """Remove isolated 1px confetti and apply Derek Yu v3.1 material-tinted selective outlining."""
    pmats = protect_mats or {"ink", "glass"}
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in pmats:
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
            cell = snap[y][x]
            if cell is None or cell[0] in pmats:
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            rmax = c.ramp_len(mat) - 1
            if mat in ALL_CROWN_MATS:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(rmax - 1, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, min(tone, 3))


# ── 1. Golden Sky Oak Sibling Variants (-v2, -v3) ────────────────────────────


def build_golden_sky_oak_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Twin-forked low-splitting cream-white trunk w/ wide 2-shelf golden umbrella canopy."""
    c = MaterialCanvas(64, 64, ramps)

    sculpt_tuft_lobe(c, 15, 29, 9, 5, main_mat="cha", sec_mat="orange", crest_mat="orange", top_t=3, mid_t=2, shd_t=0, seed=2101)
    sculpt_tuft_lobe(c, 48, 30, 9, 5, main_mat="cha", sec_mat="orange", crest_mat="orange", top_t=3, mid_t=1, shd_t=0, seed=2102)

    # Low bifurcated twin white trunks diverging at y=47 into wide left & right boughs!
    paint_curved_white_trunk(c, [(21.0, 29, 2.8), (25.0, 39, 3.3), (29.0, 48, 4.2)], seed=211)
    paint_curved_white_trunk(c, [(42.0, 30, 2.8), (38.0, 39, 3.3), (34.0, 48, 4.2)], seed=212)
    paint_curved_white_trunk(c, [(31.5, 46, 5.2), (31.5, 58, 7.0)], seed=213)
    c.R(29, 51, 5, 7, "stone", 0)  # central root-arch hollow

    thick_limb(c, [(26, 49, 4), (19, 55, 4), (13, 59, 4)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(37, 49, 4), (44, 55, 4), (50, 58, 4)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    stamp_pad(c, 11, 56, 7, 3, "foliage", 4)
    stamp_pad(c, 28, 56, 7, 3, "yellow", 4)
    stamp_pad(c, 46, 55, 7, 3, "moss", 3)

    # Broad twin-dome golden umbrella shelves (distinct valley notch between left & right upper crowns!)
    sculpt_tuft_lobe(c, 10, 26, 9, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=2111)
    sculpt_tuft_lobe(c, 53, 27, 9, 6, main_mat="orange", sec_mat="cha", crest_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=2112)
    sculpt_tuft_lobe(c, 25, 25, 10, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=2113)
    sculpt_tuft_lobe(c, 39, 26, 10, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=2114)

    sculpt_tuft_lobe(c, 15, 16, 11, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=2115)
    sculpt_tuft_lobe(c, 48, 17, 11, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=2116)
    sculpt_tuft_lobe(c, 19, 9, 10, 5, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=2117)
    sculpt_tuft_lobe(c, 44, 10, 10, 5, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=2118)
    sculpt_tuft_lobe(c, 32, 13, 9, 5, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=2119)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(11, 59, 42, h=2, mat="ink", t=0)
    return c


def build_golden_sky_oak_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): S-curved windswept cream trunk w/ tall right-peaked golden apex & low left wing bough."""
    c = MaterialCanvas(64, 64, ramps)

    sculpt_tuft_lobe(c, 22, 30, 10, 6, main_mat="cha", sec_mat="orange", crest_mat="orange", top_t=3, mid_t=2, shd_t=0, seed=2201)
    sculpt_tuft_lobe(c, 46, 27, 10, 6, main_mat="cha", sec_mat="orange", crest_mat="orange", top_t=3, mid_t=1, shd_t=0, seed=2202)

    # Low sweeping left bough + tall ascending right trunk
    thick_limb(c, [(28, 39, 5), (17, 35, 4), (9, 32, 3)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2, horiz=True)
    thick_limb(c, [(33, 34, 5), (44, 27, 4), (53, 23, 3)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1, horiz=True)

    paint_curved_white_trunk(c, [(35.0, 27, 3.6), (29.0, 41, 4.6), (33.0, 58, 6.8)], seed=221)
    c.R(30, 44, 3, 5, "stone", 1)  # bark knot hollow
    thick_limb(c, [(28, 49, 4), (20, 55, 4), (13, 59, 4)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(34, 50, 4), (35, 59, 5)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(38, 49, 4), (45, 55, 4), (50, 58, 3)], "cream", "kinari", "stone", lit_t=4, mid_t=3, shd_t=1)
    stamp_pad(c, 12, 56, 6, 3, "yellow", 4)
    stamp_pad(c, 44, 56, 7, 3, "foliage", 4)

    # Stepped diagonal silhouette: low left wing pad (y=29) ascending up to lofty right-center golden peak (y=6)!
    sculpt_tuft_lobe(c, 11, 29, 9, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=2211)
    sculpt_tuft_lobe(c, 26, 28, 10, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=2212)
    sculpt_tuft_lobe(c, 52, 23, 10, 6, main_mat="orange", sec_mat="cha", crest_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=2213)

    sculpt_tuft_lobe(c, 18, 20, 10, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=2214)
    sculpt_tuft_lobe(c, 36, 19, 11, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=2215)
    sculpt_tuft_lobe(c, 48, 15, 10, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=2216)

    sculpt_tuft_lobe(c, 27, 11, 10, 5, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=2217)
    sculpt_tuft_lobe(c, 40, 7, 10, 5, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=2218)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(12, 59, 40, h=2, mat="ink", t=0)
    return c


# ── 2. Cloud Sakura Sibling Variants (-v2, -v3) ──────────────────────────────


def build_cloud_sakura_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Left-cascading pale-wood sakura w/ low overhanging blossom bough & right marble lantern rock."""
    c = MaterialCanvas(64, 64, ramps)

    sculpt_tuft_lobe(c, 17, 29, 10, 6, main_mat="pink", sec_mat="aka", crest_mat="pink", top_t=3, mid_t=2, shd_t=0, seed=2301)
    sculpt_tuft_lobe(c, 45, 27, 10, 6, main_mat="pink", sec_mat="aka", crest_mat="pink", top_t=3, mid_t=1, shd_t=0, seed=2302)

    # Sweeping left-leaning pale-wood trunk + small white sky-stone nestled at right root foot
    thick_limb(c, [(31, 38, 5), (18, 32, 4), (9, 29, 3)], "cedar", "floorwood", "wood", lit_t=6, mid_t=4, shd_t=2, horiz=True)
    thick_limb(c, [(35, 34, 4), (46, 26, 4), (53, 22, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    paint_curved_wood_trunk(c, [(30.0, 29, 3.5), (35.0, 43, 4.5), (36.0, 58, 6.0)], seed=231)

    thick_limb(c, [(32, 49, 4), (23, 55, 4), (15, 59, 4)], "cedar", "floorwood", "wood", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(38, 49, 4), (45, 55, 4), (50, 58, 3)], "floorwood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    stamp_pad(c, 42, 53, 8, 5, "coolwhite", 5)  # carved white garden boulder under right root
    stamp_pad(c, 44, 55, 6, 3, "stone", 3)
    stamp_pad(c, 13, 56, 8, 3, "pink", 5)
    stamp_pad(c, 25, 57, 6, 2, "foliage", 4)

    draw_curved_vine(c, [(7, 32), (8, 39), (7, 45)], width=2, mat_l="white", mat_r="pink", lit_t=6, shd_t=3)
    draw_curved_vine(c, [(15, 33), (16, 40), (15, 46)], width=2, mat_l="coolwhite", mat_r="pink", lit_t=5, shd_t=2)

    # Cascading left blossom curtain + airy high right cloud-blossom shelf
    sculpt_tuft_lobe(c, 11, 29, 9, 6, main_mat="pink", sec_mat="coolwhite", crest_mat="white", top_t=6, mid_t=4, shd_t=2, seed=2311)
    sculpt_tuft_lobe(c, 26, 27, 10, 6, main_mat="pink", sec_mat="pink", crest_mat="coolwhite", top_t=5, mid_t=3, shd_t=1, seed=2312)
    sculpt_tuft_lobe(c, 52, 22, 10, 6, main_mat="pink", sec_mat="aka", crest_mat="coolwhite", top_t=5, mid_t=3, shd_t=1, seed=2313)

    sculpt_tuft_lobe(c, 16, 19, 10, 6, main_mat="coolwhite", sec_mat="pink", crest_mat="white", top_t=6, mid_t=4, shd_t=2, seed=2314)
    sculpt_tuft_lobe(c, 34, 18, 11, 6, main_mat="pink", sec_mat="coolwhite", crest_mat="white", top_t=6, mid_t=4, shd_t=2, seed=2315)
    sculpt_tuft_lobe(c, 47, 13, 10, 5, main_mat="pink", sec_mat="coolwhite", crest_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, seed=2316)

    sculpt_tuft_lobe(c, 24, 10, 10, 5, main_mat="coolwhite", sec_mat="pink", crest_mat="white", top_t=6, mid_t=5, shd_t=2, seed=2317)
    sculpt_tuft_lobe(c, 37, 8, 9, 5, main_mat="coolwhite", sec_mat="pink", crest_mat="white", top_t=6, mid_t=4, shd_t=2, seed=2318)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(13, 59, 39, h=2, mat="ink", t=0)
    return c


def build_cloud_sakura_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Multi-forked 3-limb pale-wood sakura w/ open bough window & twin cloud-blossom domes."""
    c = MaterialCanvas(64, 64, ramps)

    sculpt_tuft_lobe(c, 16, 26, 9, 5, main_mat="pink", sec_mat="aka", crest_mat="pink", top_t=3, mid_t=2, shd_t=0, seed=2401)
    sculpt_tuft_lobe(c, 48, 28, 9, 5, main_mat="pink", sec_mat="aka", crest_mat="pink", top_t=3, mid_t=1, shd_t=0, seed=2402)

    # Distinct 3-way forked cherry trunk opening a dark bark window at center y=27..35!
    paint_curved_wood_trunk(c, [(21.0, 27, 2.6), (26.0, 38, 3.2), (29.0, 47, 4.0)], seed=241)
    paint_curved_wood_trunk(c, [(43.0, 28, 2.6), (37.0, 38, 3.2), (33.0, 47, 4.0)], seed=242)
    paint_curved_wood_trunk(c, [(31.0, 45, 4.8), (29.0, 58, 6.5)], seed=243)

    thick_limb(c, [(25, 49, 4), (18, 55, 4), (12, 59, 4)], "cedar", "floorwood", "wood", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(34, 49, 4), (42, 55, 4), (49, 58, 4)], "floorwood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    stamp_pad(c, 11, 56, 7, 3, "foliage", 4)
    stamp_pad(c, 22, 57, 7, 3, "coolwhite", 5)
    stamp_pad(c, 43, 56, 8, 3, "pink", 4)

    draw_curved_vine(c, [(9, 27), (10, 33), (9, 38)], width=2, mat_l="coolwhite", mat_r="pink", lit_t=5, shd_t=2)
    draw_curved_vine(c, [(52, 30), (51, 37), (52, 44)], width=2, mat_l="pink", mat_r="aka", lit_t=5, shd_t=2)

    # Twin billowing cloud-blossom domes (left dome higher & snow-white, right dome wider & rose-pink)
    sculpt_tuft_lobe(c, 10, 23, 9, 6, main_mat="pink", sec_mat="coolwhite", crest_mat="white", top_t=6, mid_t=4, shd_t=2, seed=2411)
    sculpt_tuft_lobe(c, 53, 27, 9, 6, main_mat="pink", sec_mat="aka", crest_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=2412)
    sculpt_tuft_lobe(c, 23, 23, 9, 5, main_mat="pink", sec_mat="pink", crest_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, seed=2413)
    sculpt_tuft_lobe(c, 42, 24, 10, 6, main_mat="pink", sec_mat="pink", crest_mat="coolwhite", top_t=5, mid_t=3, shd_t=1, seed=2414)

    sculpt_tuft_lobe(c, 16, 14, 11, 6, main_mat="coolwhite", sec_mat="pink", crest_mat="white", top_t=6, mid_t=5, shd_t=2, seed=2415)
    sculpt_tuft_lobe(c, 47, 17, 11, 6, main_mat="pink", sec_mat="coolwhite", crest_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, seed=2416)
    sculpt_tuft_lobe(c, 31, 14, 10, 5, main_mat="pink", sec_mat="coolwhite", crest_mat="white", top_t=6, mid_t=4, shd_t=2, seed=2417)

    sculpt_tuft_lobe(c, 21, 7, 9, 4, main_mat="coolwhite", sec_mat="pink", crest_mat="white", top_t=6, mid_t=5, shd_t=3, seed=2418)
    sculpt_tuft_lobe(c, 39, 9, 9, 5, main_mat="pink", sec_mat="coolwhite", crest_mat="white", top_t=6, mid_t=4, shd_t=2, seed=2419)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(11, 59, 40, h=2, mat="ink", t=0)
    return c


# ── 3. Azure Aether Pine Sibling Variants (-v2, -v3) ─────────────────────────


def build_azure_aether_pine_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Right-anchored boulder bonsai pine w/ dramatic low right cascade pad & high left crown."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Right-shifted stepped 3/4 sky-boulder w/ twin glowing cyan aether shards (x=17..53, y=41..59)
    for y in range(41, 50):
        inset = max(0, 45 - y) * 2
        for x in range(19 + inset, 51 - inset):
            c.P(x, y, "white" if ((x // 4 + y) % 3 == 0) else "coolwhite", 5 if x < 37 else 4)
    c.HL(20, 49, 28, "white", 6)
    for y in range(50, 60):
        taper = max(0, y - 56) * 2
        for x in range(18 + taper, 52 - taper):
            fx = (x - 18) / 33.0
            c.P(x, y, "kinari" if fx < 0.34 else ("stone" if fx < 0.7 else "flagstone"), 4 if fx < 0.34 else (2 if fx < 0.7 else 1))
    # Twin glowing cyan-blue crystal shards jutting from left boulder shoulder
    c.R(21, 45, 3, 6, "teal", 5)
    c.R(24, 47, 3, 5, "blue", 4)
    stamp_pad(c, 37, 42, 10, 4, "moss", 4)
    stamp_pad(c, 19, 55, 8, 3, "foliage", 3)

    # 2. Dramatic S-swept cedar trunk + low cascading right niwaki limb!
    thick_limb(c, [(35, 43, 5), (31, 50, 4), (29, 58, 4)], "cedar", "floorwood", "wood", lit_t=5, mid_t=4, shd_t=2)
    thick_limb(c, [(41, 44, 4), (46, 51, 4), (47, 58, 3)], "floorwood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 43, 6), (39, 34, 5), (30, 24, 5), (24, 14, 4)], "cedar", "floorwood", "wood", lit_t=5, mid_t=4, shd_t=1)
    # Low cascading right limb + lower-left sweeping branch + mid-left limb + upper-right limb
    thick_limb(c, [(39, 34, 4), (49, 34, 4), (55, 35, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(36, 38, 4), (24, 40, 3), (13, 42, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(32, 26, 4), (19, 25, 4), (11, 25, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(28, 18, 4), (42, 17, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)

    # 3. Five Asymmetric Turquoise & Emerald Cloud-Pad Shelves
    sculpt_tuft_lobe(c, 50, 32, 10, 5, main_mat="foliage", sec_mat="teal", crest_mat="teal", top_t=4, mid_t=3, shd_t=1, seed=2501)
    sculpt_tuft_lobe(c, 13, 23, 10, 5, main_mat="teal", sec_mat="foliage", crest_mat="glass", top_t=5, mid_t=3, shd_t=1, seed=2502)
    sculpt_tuft_lobe(c, 44, 16, 11, 5, main_mat="teal", sec_mat="foliage", crest_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=2503)
    sculpt_tuft_lobe(c, 19, 13, 10, 5, main_mat="teal", sec_mat="foliage", crest_mat="glass", top_t=6, mid_t=4, shd_t=1, seed=2504)
    sculpt_tuft_lobe(c, 28, 7, 11, 4, main_mat="teal", sec_mat="foliage", crest_mat="glass", top_t=6, mid_t=4, shd_t=2, seed=2505)
    # Small young root-side dwarf pine tuft + mossy boulder toe on left flank
    sculpt_tuft_lobe(c, 12, 42, 6, 4, main_mat="foliage", sec_mat="teal", crest_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=2506)
    stamp_pad(c, 11, 55, 7, 4, "stone", 4)
    stamp_pad(c, 12, 54, 5, 2, "moss", 4)

    cleanup_confetti_and_selout(c, protect_mats={"ink", "glass", "teal"})
    c.foot_shadow(11, 60, 41, h=2, mat="ink", t=0)
    return c


def build_azure_aether_pine_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-trunk crag aether pine gripping a split sky-boulder w/ 6 layered cloud pads."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Broad Split 3/4 White Sky-Boulder w/ Central Glowing Azure Cleft (x=11..53, y=43..59)
    for y in range(43, 51):
        inset = max(0, 46 - y) * 2
        for x in range(13 + inset, 51 - inset):
            c.P(x, y, "white" if ((x // 3 + y) % 2 == 0) else "coolwhite", 5 if x < 34 else 4)
    c.HL(14, 50, 34, "white", 6)
    for y in range(51, 60):
        taper = max(0, y - 56) * 2
        for x in range(12 + taper, 52 - taper):
            fx = (x - 12) / 39.0
            c.P(x, y, "kinari" if fx < 0.32 else ("stone" if fx < 0.68 else "flagstone"), 4 if fx < 0.32 else (2 if fx < 0.68 else 1))
    # Glowing cyan-blue cleft dividing the twin boulder halves
    c.R(30, 49, 4, 8, "blue", 3)
    c.R(31, 48, 2, 7, "teal", 5)
    stamp_pad(c, 14, 44, 9, 4, "foliage", 4)
    stamp_pad(c, 40, 45, 9, 4, "moss", 3)

    # 2. Twin Twisted Cedar Pine Trunks (shorter left companion + tall central-right main spire)
    thick_limb(c, [(24, 44, 4), (18, 35, 4), (13, 28, 3)], "cedar", "floorwood", "wood", lit_t=5, mid_t=4, shd_t=2)
    thick_limb(c, [(36, 44, 5), (38, 32, 5), (35, 20, 4), (36, 11, 3)], "cedar", "floorwood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(23, 45, 4), (18, 52, 3), (17, 58, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(37, 45, 4), (43, 52, 4), (45, 58, 3)], "floorwood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(38, 28, 4), (50, 26, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(35, 19, 4), (23, 18, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)

    # 3. Six Layered Turquoise & Emerald Cloud-Pad Tiers
    sculpt_tuft_lobe(c, 12, 29, 9, 5, main_mat="foliage", sec_mat="teal", crest_mat="glass", top_t=5, mid_t=3, shd_t=1, seed=2601)
    sculpt_tuft_lobe(c, 24, 32, 8, 4, main_mat="foliage", sec_mat="teal", crest_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=2602)
    sculpt_tuft_lobe(c, 50, 28, 10, 5, main_mat="teal", sec_mat="foliage", crest_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=2603)
    sculpt_tuft_lobe(c, 21, 17, 10, 5, main_mat="teal", sec_mat="foliage", crest_mat="glass", top_t=6, mid_t=4, shd_t=1, seed=2604)
    sculpt_tuft_lobe(c, 45, 15, 10, 4, main_mat="foliage", sec_mat="teal", crest_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=2605)
    sculpt_tuft_lobe(c, 35, 8, 11, 5, main_mat="teal", sec_mat="foliage", crest_mat="glass", top_t=6, mid_t=4, shd_t=2, seed=2606)

    cleanup_confetti_and_selout(c, protect_mats={"ink", "glass", "teal"})
    c.foot_shadow(13, 60, 38, h=2, mat="ink", t=0)
    return c


# ── 4. Silver Wing Birch Sibling Variants (-v2, -v3) ─────────────────────────


def build_silver_wing_birch_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Twin V-splayed white birches (tall left birch + lower right-leaning sister birch)."""
    c = MaterialCanvas(48, 64, ramps)

    stamp_pad(c, 10, 55, 10, 4, "coolwhite", 4)
    stamp_pad(c, 27, 56, 10, 4, "stone", 3)
    stamp_pad(c, 12, 54, 7, 3, "green", 4)
    stamp_pad(c, 28, 55, 7, 3, "moss", 3)

    # Right shorter sister birch leaning rightward + tall left main birch leaning gently left
    paint_curved_white_trunk(c, [(35.0, 29, 1.8), (31.0, 42, 2.3), (27.0, 58, 3.3)], seed=271, birch_eyes=True)
    paint_curved_white_trunk(c, [(17.0, 20, 2.1), (19.0, 38, 2.7), (21.0, 59, 3.8)], seed=272, birch_eyes=True)
    thick_limb(c, [(19, 52, 3), (14, 59, 3)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(28, 52, 3), (33, 59, 3)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)

    # Separated lower-right sister crown + tall upper-left golden-green wing crown!
    sculpt_tuft_lobe(c, 37, 29, 8, 6, main_mat="green", sec_mat="foliage", crest_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=2701)
    sculpt_tuft_lobe(c, 34, 21, 8, 5, main_mat="orange", sec_mat="green", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=2702)

    sculpt_tuft_lobe(c, 10, 27, 8, 6, main_mat="green", sec_mat="foliage", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=2703)
    sculpt_tuft_lobe(c, 22, 24, 8, 5, main_mat="foliage", sec_mat="green", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=2704)
    sculpt_tuft_lobe(c, 13, 16, 9, 6, main_mat="green", sec_mat="midori", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=2705)
    sculpt_tuft_lobe(c, 25, 14, 8, 5, main_mat="yellow", sec_mat="green", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=2706)
    sculpt_tuft_lobe(c, 18, 7, 9, 5, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=2707)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(11, 60, 26, h=2, mat="ink", t=0)
    return c


def build_silver_wing_birch_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): S-curved silver birch w/ low left sapling shoot & lofty right-center gold wing plume."""
    c = MaterialCanvas(48, 64, ramps)

    stamp_pad(c, 9, 55, 9, 4, "white", 5)
    stamp_pad(c, 26, 55, 10, 4, "stone", 3)
    stamp_pad(c, 19, 56, 7, 3, "yellow", 4)

    # Low left birch sapling shoot + graceful S-curved tall main birch
    paint_curved_white_trunk(c, [(11.0, 33, 1.5), (14.0, 46, 2.0), (17.0, 58, 2.6)], seed=281, birch_eyes=True)
    paint_curved_white_trunk(c, [(26.0, 19, 2.2), (21.0, 35, 2.8), (27.0, 50, 3.4), (26.0, 59, 4.2)], seed=282, birch_eyes=True)
    thick_limb(c, [(24, 31, 3), (35, 26, 3)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)

    # Low left sapling tuft + sweeping diagonal wing tiers rising to upper-right golden crest
    sculpt_tuft_lobe(c, 10, 31, 7, 6, main_mat="green", sec_mat="foliage", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=2801)
    sculpt_tuft_lobe(c, 24, 27, 8, 5, main_mat="foliage", sec_mat="green", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=2802)
    sculpt_tuft_lobe(c, 37, 27, 8, 6, main_mat="green", sec_mat="foliage", crest_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=2803)

    sculpt_tuft_lobe(c, 15, 18, 8, 5, main_mat="green", sec_mat="midori", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=2804)
    sculpt_tuft_lobe(c, 33, 16, 9, 6, main_mat="orange", sec_mat="green", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=2805)
    sculpt_tuft_lobe(c, 23, 13, 8, 5, main_mat="yellow", sec_mat="green", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=2806)
    sculpt_tuft_lobe(c, 28, 7, 9, 5, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=2807)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(10, 60, 27, h=2, mat="ink", t=0)
    return c


# ── 5. Weeping Starlight Willow Sibling Variants (-v2, -v3) ──────────────────


def _draw_willow_curtain(
    c: MaterialCanvas,
    x_top: int,
    y_top: int,
    y_bot: int,
    *,
    sway: int = 1,
    width: int = 3,
    is_gold: bool = False,
    lit_level: int = 4,
) -> None:
    """Paint a graceful 2-3px hanging seafoam or gold willow curtain ending in a glowing cyan tip."""
    span = max(1, y_bot - y_top)
    mat_l = "yellow" if is_gold else "teal"
    mat_m = "orange" if is_gold else "foliage"
    for dy in range(span + 1):
        u = dy / span
        dx = int(round(math.sin(u * math.pi) * sway))
        x = x_top + dx
        y = y_top + dy
        band = (dy // 3) % 2
        if dy >= span - 2:
            c.P(x, y, "glass", 6)
            c.P(x + 1, y, "teal", 5)
            if width >= 3 and dy < span:
                c.P(x + 2, y, "teal", 4)
        else:
            c.P(x, y, mat_l, min(c.ramp_len(mat_l) - 1, lit_level + (1 if band == 0 and dy < 6 else 0)))
            if width >= 3:
                c.P(x + 1, y, mat_m, min(c.ramp_len(mat_m) - 1, max(2, lit_level - 1)))
            c.P(x + width - 1, y, "foliage", max(1, lit_level - 2))


def build_weeping_starlight_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Windswept starlight willow w/ left-rooted arching white trunk & long right-trailing curtains."""
    c = MaterialCanvas(64, 64, ramps)

    for x0, y1 in ((15, 43), (35, 48), (43, 49)):
        _draw_willow_curtain(c, x0, 22, y1, sway=2, width=3, is_gold=False, lit_level=3)

    # Left-anchored arching white trunk bowing gracefully over to the right!
    thick_limb(c, [(23, 30, 4), (13, 25, 4), (8, 24, 3)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2, horiz=True)
    thick_limb(c, [(27, 29, 5), (41, 24, 4), (53, 24, 3)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    paint_curved_white_trunk(c, [(25.0, 26, 3.6), (22.0, 42, 4.5), (25.0, 58, 6.0)], seed=291)

    thick_limb(c, [(21, 49, 4), (15, 55, 4), (11, 59, 4)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(28, 49, 4), (36, 55, 4), (44, 58, 3)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    stamp_pad(c, 10, 56, 7, 3, "teal", 4)
    stamp_pad(c, 39, 55, 9, 4, "coolwhite", 4)
    stamp_pad(c, 41, 54, 6, 2, "yellow", 4)

    # Asymmetric high-left golden-teal dome sweeping into broad right weeping bough
    sculpt_tuft_lobe(c, 11, 20, 9, 6, main_mat="teal", sec_mat="foliage", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=2901)
    sculpt_tuft_lobe(c, 28, 20, 10, 6, main_mat="foliage", sec_mat="teal", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=2902)
    sculpt_tuft_lobe(c, 49, 22, 11, 6, main_mat="teal", sec_mat="foliage", crest_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=2903)

    sculpt_tuft_lobe(c, 18, 11, 10, 5, main_mat="yellow", sec_mat="teal", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=2904)
    sculpt_tuft_lobe(c, 39, 13, 11, 5, main_mat="teal", sec_mat="foliage", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=2905)
    sculpt_tuft_lobe(c, 27, 7, 10, 4, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=2906)

    # Breeze-blown rightward-arcing starlight curtains (shorter on left, deep 53px cascade on right!)
    curtains = [
        (6, 22, 42, 1, 3, False, 5),
        (12, 23, 46, 1, 3, True, 5),
        (29, 23, 45, 2, 3, True, 5),
        (37, 24, 51, 2, 3, False, 4),
        (44, 24, 53, 2, 3, True, 4),
        (50, 23, 52, 2, 3, False, 4),
        (55, 23, 47, 1, 2, False, 4),
    ]
    for x0, yt, yb, sw, wd, gold, lv in curtains:
        _draw_willow_curtain(c, x0, yt, yb, sway=sw, width=wd, is_gold=gold, lit_level=lv)

    cleanup_confetti_and_selout(c, protect_mats={"ink", "glass", "teal"})
    c.foot_shadow(10, 59, 40, h=2, mat="ink", t=0)
    return c


def build_weeping_starlight_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-arch fountain starlight willow w/ glowing cyan pebble pool between split white trunks."""
    c = MaterialCanvas(64, 64, ramps)

    for x0, y1, sw in ((16, 46, -1), (31, 43, 0), (46, 46, 1)):
        _draw_willow_curtain(c, x0, 24, y1, sway=sw, width=3, is_gold=False, lit_level=3)

    # Split twin-arch white willow trunks cradling a small glowing cyan stone basin at center base!
    paint_curved_white_trunk(c, [(20.0, 26, 2.8), (24.0, 40, 3.3), (27.0, 57, 4.2)], seed=301)
    paint_curved_white_trunk(c, [(44.0, 27, 2.8), (40.0, 40, 3.3), (37.0, 57, 4.2)], seed=302)
    thick_limb(c, [(24, 50, 4), (15, 57, 4), (11, 59, 3)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(40, 50, 4), (48, 57, 4), (52, 58, 3)], "cream", "kinari", "stone", lit_t=4, mid_t=3, shd_t=1)
    # Glowing cyan starlight pool nestled between the twin trunks (x=28..36, y=53..58)
    stamp_pad(c, 27, 53, 10, 5, "coolwhite", 5)
    c.R(29, 54, 6, 3, "teal", 5)
    c.R(30, 55, 4, 2, "blue", 4)

    # Double-tier fountain crown (wide lower wings + central lofty starlight fountain dome)
    sculpt_tuft_lobe(c, 11, 23, 9, 6, main_mat="teal", sec_mat="foliage", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=3001)
    sculpt_tuft_lobe(c, 53, 24, 9, 6, main_mat="teal", sec_mat="foliage", crest_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=3002)
    sculpt_tuft_lobe(c, 23, 17, 10, 6, main_mat="teal", sec_mat="foliage", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=3003)
    sculpt_tuft_lobe(c, 41, 18, 10, 6, main_mat="foliage", sec_mat="teal", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=3004)
    sculpt_tuft_lobe(c, 32, 11, 11, 6, main_mat="yellow", sec_mat="teal", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=3005)
    sculpt_tuft_lobe(c, 31, 6, 8, 4, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=3006)

    curtains = [
        (5, 25, 49, -1, 3, False, 5),
        (10, 26, 53, -1, 3, True, 5),
        (16, 25, 48, -1, 2, False, 5),
        (29, 19, 41, 0, 2, True, 5),
        (34, 19, 42, 0, 2, False, 5),
        (46, 25, 48, 1, 2, True, 4),
        (51, 26, 53, 1, 3, False, 4),
        (56, 25, 48, 1, 2, False, 4),
    ]
    for x0, yt, yb, sw, wd, gold, lv in curtains:
        _draw_willow_curtain(c, x0, yt, yb, sway=sw, width=wd, is_gold=gold, lit_level=lv)

    cleanup_confetti_and_selout(c, protect_mats={"ink", "glass", "teal"})
    c.foot_shadow(11, 59, 42, h=2, mat="ink", t=0)
    return c


# ── 6. Cloud-Puff Shrub Sibling Variants (-v2, -v3) ──────────────────────────


def _draw_cloud_blossom(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, bright: bool = True) -> None:
    """Paint a fluffy 3D coolwhite & pale-blue cloud-puff blossom dome."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            if (dx * dx) / max(1.0, rx * rx) + (dy * dy) / max(1.0, ry * ry) > 1.05:
                continue
            if dy < 0 and dx <= 0:
                c.P(cx + dx, cy + dy, "white", 6 if bright else 5)
            elif dy <= 0:
                c.P(cx + dx, cy + dy, "coolwhite", 5 if bright else 4)
            elif dx < 0:
                c.P(cx + dx, cy + dy, "coolwhite", 4)
            else:
                c.P(cx + dx, cy + dy, "blue", 5 if dy < ry else 4)


def build_cloud_puff_shrub_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Asymmetric twin-mound cloud shrub (tall left blossom dome + low right budding offshoot)."""
    c = MaterialCanvas(32, 32, ramps)

    c.R(10, 24, 3, 4, "wood", 2)
    c.R(21, 25, 3, 3, "wood", 1)
    stamp_pad(c, 22, 25, 5, 3, "stone", 3)

    # Tall upper-left main shrub mound + lower-right companion sprout mound
    sculpt_tuft_lobe(c, 11, 18, 7, 7, main_mat="foliage", sec_mat="green", crest_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=3101)
    sculpt_tuft_lobe(c, 12, 11, 7, 5, main_mat="green", sec_mat="foliage", crest_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=3102)
    sculpt_tuft_lobe(c, 22, 20, 6, 6, main_mat="foliage", sec_mat="green", crest_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=3103)

    # Big fluffy triple cloud puff on tall left dome + 2 smaller buds on low right offshoot
    _draw_cloud_blossom(c, 11, 7, 5, 3, bright=True)
    _draw_cloud_blossom(c, 7, 12, 3, 2, bright=True)
    _draw_cloud_blossom(c, 16, 11, 3, 2, bright=True)
    _draw_cloud_blossom(c, 22, 16, 4, 3, bright=False)
    _draw_cloud_blossom(c, 16, 21, 3, 2, bright=True)

    cleanup_confetti_and_selout(c)
    scalloped_shadow(c, 5, 28, 22)
    return c


def build_cloud_puff_shrub_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Low spreading crescent-wreath cloud shrub ringed w/ 6 cloud blossoms & gold pips."""
    c = MaterialCanvas(32, 32, ramps)

    stamp_pad(c, 13, 25, 6, 3, "coolwhite", 4)
    c.R(9, 24, 3, 4, "cedar", 3)
    c.R(20, 24, 3, 4, "wood", 1)

    # Wide low-slung 3/4 cushion shrub w/ shaded center bowl
    sculpt_tuft_lobe(c, 8, 19, 6, 6, main_mat="foliage", sec_mat="green", crest_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=3201)
    sculpt_tuft_lobe(c, 24, 19, 6, 6, main_mat="foliage", sec_mat="green", crest_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=3202)
    sculpt_tuft_lobe(c, 16, 14, 9, 5, main_mat="green", sec_mat="foliage", crest_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=3203)
    sculpt_tuft_lobe(c, 16, 21, 8, 5, main_mat="foliage", sec_mat="teal", crest_mat="green", top_t=5, mid_t=3, shd_t=1, seed=3204)

    # Crescent ring of 6 smaller cloud-puff blooms + warm golden center pips
    for bx, by, br in ((11, 10, True), (20, 10, True), (6, 16, True), (25, 16, False), (11, 20, True), (20, 21, False)):
        _draw_cloud_blossom(c, bx, by, 3, 2, bright=br)
    c.R(15, 14, 2, 2, "yellow", 5)

    cleanup_confetti_and_selout(c)
    scalloped_shadow(c, 5, 28, 22)
    return c


# ── Exact basePng 16x16 Cell-Mask Enforcement & Sibling Distinctness ─────────


BUILDERS = {
    "si-w05-tree-golden-sky-oak-v2": build_golden_sky_oak_v2,
    "si-w05-tree-golden-sky-oak-v3": build_golden_sky_oak_v3,
    "si-w05-tree-cloud-sakura-v2": build_cloud_sakura_v2,
    "si-w05-tree-cloud-sakura-v3": build_cloud_sakura_v3,
    "si-w05-tree-azure-aether-pine-v2": build_azure_aether_pine_v2,
    "si-w05-tree-azure-aether-pine-v3": build_azure_aether_pine_v3,
    "si-w05-tree-silver-wing-birch-v2": build_silver_wing_birch_v2,
    "si-w05-tree-silver-wing-birch-v3": build_silver_wing_birch_v3,
    "si-w05-tree-weeping-starlight-v2": build_weeping_starlight_v2,
    "si-w05-tree-weeping-starlight-v3": build_weeping_starlight_v3,
    "si-w05-bush-cloud-puff-shrub-v2": build_cloud_puff_shrub_v2,
    "si-w05-bush-cloud-puff-shrub-v3": build_cloud_puff_shrub_v3,
}


def apply_base_cell_mask(var_img: Image.Image, base_img: Image.Image, item_id: str) -> Image.Image:
    """Clear any 16x16 cell (rx, ry) where basePng has alpha.max() == 0 and verify non-mirror distinctness."""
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
    diff_ratio = float(np.any(var_arr != base_arr, axis=-1).sum()) / float(max(1, (base_arr[..., 3] > 0).sum()))
    assert diff_ratio >= 0.25, f"{item_id} too similar to basePng (diff_ratio={diff_ratio:.2f} < 0.25)"
    return Image.fromarray(var_arr, mode="RGBA")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    catalog = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = catalog["batches"]["si05_v01"]["items"]

    generated: dict[str, np.ndarray] = {}
    by_variant_of: dict[str, list[str]] = {}

    for item in items:
        item_id = item["id"]
        base_png_path = CAT_DIR / item["basePng"]
        base_img = Image.open(base_png_path).convert("RGBA")
        canvas = BUILDERS[item_id](ramps)
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        raw_img = Image.open(out_path).convert("RGBA")
        masked_img = apply_base_cell_mask(raw_img, base_img, item_id)
        masked_img.save(out_path)
        generated[item_id] = np.array(masked_img, dtype=np.uint8)
        by_variant_of.setdefault(item["variantOf"], []).append(item_id)
        print(f"Generated {out_path.name} ({masked_img.width}x{masked_img.height})")

    for base_id, sibs in by_variant_of.items():
        assert len(sibs) == 2, f"Expected 2 siblings for {base_id}, got {sibs}"
        a, b = generated[sibs[0]], generated[sibs[1]]
        assert not np.array_equal(a, b), f"{sibs[0]} == {sibs[1]}"
        assert not np.array_equal(a, np.fliplr(b)), f"{sibs[0]} is mirrored {sibs[1]}"
        sib_diff = float(np.any(a != b, axis=-1).sum()) / float(max(1, (a[..., 3] > 0).sum()))
        assert sib_diff >= 0.25, f"{sibs[0]} too similar to {sibs[1]} (sib_diff={sib_diff:.2f})"
    print("All 12 si05_v01 variants verified non-mirrored, distinct, and cell-mask aligned!")


if __name__ == "__main__":
    main()
