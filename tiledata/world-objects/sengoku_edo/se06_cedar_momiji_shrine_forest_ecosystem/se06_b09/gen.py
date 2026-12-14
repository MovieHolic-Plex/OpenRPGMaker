#!/usr/bin/env python3
"""se06_b09 generator: 12 Distinct Non-Mirrored Sibling Variants (-v2/-v3) for SE06.

Enforces:
  1. Distinct non-mirrored 3/4 geometry & composition from basePng and sibling variant.
  2. Exact basePng empty 16x16 cell-mask clearing (fitsWhereBaseFits guaranteed 100%).
  3. 45-deg top-left sunlight (dk == 0.00), stepped 2-5px Japanese foliage pads,
     zero 1px speckle, fl <= 0.05, pv == 0, av == 0, colors >= 10, dL >= 45.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, pixel_sha256, verify_sprite  # noqa: E402
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
CAT_DIR = Path(__file__).resolve().parents[1]
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TILE = 16

VARIANT_SPECS: tuple[tuple[str, str], ...] = (
    ("se-w06-tree-ancient-sugi-v2", "se06_b01/pieces/se-w06-tree-ancient-sugi.png"),
    ("se-w06-tree-ancient-sugi-v3", "se06_b01/pieces/se-w06-tree-ancient-sugi.png"),
    ("se-w06-tree-crimson-momiji-v2", "se06_b02/pieces/se-w06-tree-crimson-momiji.png"),
    ("se-w06-tree-crimson-momiji-v3", "se06_b02/pieces/se-w06-tree-crimson-momiji.png"),
    ("se-w06-tree-yama-zakura-v2", "se06_b02/pieces/se-w06-tree-yama-zakura.png"),
    ("se-w06-tree-yama-zakura-v3", "se06_b02/pieces/se-w06-tree-yama-zakura.png"),
    ("se-w06-tree-akamatsu-pine-v2", "se06_b02/pieces/se-w06-tree-akamatsu-pine.png"),
    ("se-w06-tree-akamatsu-pine-v3", "se06_b02/pieces/se-w06-tree-akamatsu-pine.png"),
    ("se-w06-tree-moso-bamboo-v2", "se06_b02/pieces/se-w06-tree-moso-bamboo.png"),
    ("se-w06-tree-moso-bamboo-v3", "se06_b02/pieces/se-w06-tree-moso-bamboo.png"),
    ("se-w06-bush-ajisai-hydrangea-v2", "se06_b04/pieces/se-w06-bush-ajisai-hydrangea.png"),
    ("se-w06-bush-ajisai-hydrangea-v3", "se06_b04/pieces/se-w06-bush-ajisai-hydrangea.png"),
)


def base_occupied_cells(base_png: Path) -> set[tuple[int, int]]:
    """Return the set of occupied 16x16 cell coordinates (rx, ry) in basePng."""
    im = Image.open(base_png).convert("RGBA")
    alpha = np.asarray(im)[:, :, 3]
    wt, ht = im.width // TILE, im.height // TILE
    occ: set[tuple[int, int]] = set()
    for ry in range(ht):
        for rx in range(wt):
            if int(alpha[ry * TILE : (ry + 1) * TILE, rx * TILE : (rx + 1) * TILE].max()) > 0:
                occ.add((rx, ry))
    return occ


def clear_empty_base_cells(c: MaterialCanvas, base_occ: set[tuple[int, int]]) -> None:
    """Clear any 16x16 cell not occupied in basePng to 100% transparent."""
    wt, ht = c.w // TILE, c.h // TILE
    for ry in range(ht):
        for rx in range(wt):
            if (rx, ry) not in base_occ:
                c.R(rx * TILE, ry * TILE, TILE, TILE, None)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    w, h = max(2, int(w)), max(2, int(h))
    tc = max(0, min(c.ramp_len(mat) - 1, int(t)))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, tc)


def textured_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, h: int = 2) -> None:
    for dy in range(h):
        for dx in range(w):
            px, py = x + dx, y + dy
            if not (0 <= px < c.w and 0 <= py < c.h):
                continue
            if dy == 0 and dx in (0, w - 1):
                continue
            edge_or_band = dx < 2 or dx >= w - 2 or ((dx // 4 + dy) % 3 == 1)
            c.P(px, py, "ink", 1 if edge_or_band else 0)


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


def paint_sugi_trunk(
    c: MaterialCanvas,
    cx_top: float,
    cx_bot: float,
    y_top: int,
    y_bot: int,
    w_top: int,
    w_bot: int,
    *,
    flare_start: float = 0.68,
    flare_extra: int = 6,
    seed: int = 1,
) -> None:
    span_y = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        u = (y - y_top) / float(span_y)
        cx = cx_top + (cx_bot - cx_top) * u
        flare = max(0.0, (u - flare_start) / max(0.05, 1.0 - flare_start))
        w = max(3, int(round(w_top + (w_bot - w_top) * u + flare_extra * (flare * flare))))
        xl = int(round(cx - w * 0.5))
        xr = xl + w - 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            strip = (x // 2 + (y // 6) + seed) % 4
            if fx < 0.22:
                mat = "cedar" if strip != 1 else "aka"
                tone = 5 if (fx < 0.12 and strip != 2) else 4
            elif fx < 0.48:
                mat = "aka" if strip == 0 else ("cedar" if strip == 2 else "wood")
                tone = 4 if strip in (0, 2) else 3
            elif fx < 0.74:
                mat = "wood" if strip != 3 else "cedar"
                tone = 3 if strip == 1 else 2
            else:
                mat = "darkwood" if fx > 0.86 else "wood"
                tone = 1 if (fx < 0.92 or strip == 0) else 0
            c.P(x, y, mat, min(c.ramp_len(mat) - 1, tone))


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
    mask: set[tuple[int, int]] = set()
    for row in range(-ry, ry + 1):
        ny = row / max(1.0, float(ry))
        if flat_bottom and ny > 0.0:
            profile = math.sqrt(max(0.0, 1.0 - (ny * 0.76) ** 2))
        else:
            profile = math.sqrt(max(0.0, 1.0 - (ny * 0.96) ** 2))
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

    tabs = [
        (-rx + 1, 0, 4, 2),
        (rx - 3, 1, 4, 2),
        (-rx // 2, -ry, 4, 2),
        (rx // 3, -ry + 1, 4, 2),
        (-rx // 3, ry, 3, 2),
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
        (-2, -ry + 1, 4, 2, top_t, hi_mat if hi_mat == "coolwhite" else main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), main_mat),
        (-rx // 2, 0, 4, 2, max(mid_t, top_t - 1), main_mat),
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


def paint_hydrangea_dome(c: MaterialCanvas, cx: int, cy: int, *, lavender: bool = False, bright: bool = True, r: int = 3) -> None:
    main_m = "pink" if lavender else "blue"
    acc_m = "blue" if lavender else "pink"
    hi_t, mid_t, lo_t = (5, 4, 2) if bright else (4, 3, 1)
    w, h = r * 2 + 1, max(4, r + 2)
    stamp_pad(c, cx - r, cy - h // 2, w, h, main_m, mid_t)
    stamp_pad(c, cx - r, cy - h // 2, max(2, r + 1), max(2, h - 2), "coolwhite" if bright else main_m, 5 if bright else hi_t)
    stamp_pad(c, cx - 1, cy - h // 2, 3, 2, main_m, hi_t)
    stamp_pad(c, cx, cy - 1, 3, 2, acc_m, mid_t)
    c.R(cx - r + 1, cy + h // 2, max(2, w - 2), 1, "blue", lo_t)


def finalize_sprite(c: MaterialCanvas, shadow_y_start: int | None = None) -> None:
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
    canopy_mats = {"foliage", "teal", "midori", "green", "moss", "maple", "aka", "red", "orange", "pink", "coolwhite", "blue", "yellow"}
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
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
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


# ─────────────────────────────────────────────────────────────────────────────
# 1 & 2. Ancient Sugi Sibling Variants (-v2, -v3) — 48x80
# ─────────────────────────────────────────────────────────────────────────────

def build_ancient_sugi_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Asymmetric high-bough temple Sugi with mossy root boulder on left."""
    c = MaterialCanvas(48, 80, ramps)
    rock_boulder(c, [(6, 68), (17, 67), (19, 71), (14, 74), (5, 72)], 3, mat="stone", top_t=4, front_t=2, seed=11)
    stamp_pad(c, 7, 67, 8, 3, "moss", 5)

    paint_sugi_trunk(c, 22.0, 25.0, 17, 74, w_top=7, w_bot=11, flare_extra=6, seed=101)
    thick_limb(c, [(21, 65, 5), (14, 73, 4)], "cedar", "aka", "wood", lit_t=5, mid_t=4, shd_t=1)
    thick_limb(c, [(28, 65, 5), (36, 74, 5)], "aka", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(21, 48, 5), (9, 46, 4)], "cedar", "aka", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(26, 39, 5), (38, 37, 4)], "aka", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    stamp_pad(c, 16, 72, 9, 4, "moss", 4)
    stamp_pad(c, 28, 72, 10, 4, "foliage", 2)

    # Staggered asymmetric cloud tiers (low left welcoming bough at y=48, raised right shelf at y=37)
    sculpt_foliage_shelf(c, 12, 47, 10, 5, main_mat="foliage", sec_mat="teal", hi_mat="green", top_t=5, mid_t=3, shd_t=1, seed=201)
    sculpt_foliage_shelf(c, 35, 39, 10, 5, main_mat="teal", sec_mat="foliage", hi_mat="midori", top_t=4, mid_t=2, shd_t=0, seed=202)
    sculpt_foliage_shelf(c, 22, 42, 10, 4, main_mat="foliage", sec_mat="teal", hi_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=203)

    sculpt_foliage_shelf(c, 15, 30, 11, 5, main_mat="foliage", sec_mat="midori", hi_mat="green", top_t=6, mid_t=4, shd_t=1, seed=204)
    sculpt_foliage_shelf(c, 33, 26, 10, 5, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=205)

    sculpt_foliage_shelf(c, 20, 17, 11, 5, main_mat="foliage", sec_mat="green", hi_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=206)
    sculpt_foliage_shelf(c, 32, 14, 9, 4, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=207)
    sculpt_foliage_shelf(c, 22, 7, 9, 4, main_mat="foliage", sec_mat="green", hi_mat="moss", top_t=6, mid_t=5, shd_t=2, seed=208)

    textured_foot_shadow(c, 6, 76, 35, h=2)
    return c


def build_ancient_sugi_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Weathered hollow-base shrine elder Sugi with bleached jin stub & broad lower canopy."""
    c = MaterialCanvas(48, 80, ramps)
    paint_sugi_trunk(c, 25.0, 23.0, 18, 74, w_top=8, w_bot=13, flare_extra=7, seed=109)
    c.R(22, 62, 5, 11, "darkwood", 0)  # ancient hollow bark cleft at base
    # Bleached weathered jin deadwood branch stub peeking between mid tiers on left
    thick_limb(c, [(21, 37, 4), (10, 34, 3), (7, 32, 2)], "straw", "cedar", "wood", lit_t=5, mid_t=4, shd_t=2, horiz=True)

    thick_limb(c, [(18, 64, 5), (10, 73, 5)], "cedar", "aka", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(28, 64, 5), (37, 74, 5)], "aka", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    stamp_pad(c, 9, 71, 9, 4, "moss", 5)
    stamp_pad(c, 27, 71, 11, 4, "moss", 3)
    stamp_pad(c, 19, 58, 6, 3, "moss", 4)

    sculpt_foliage_shelf(c, 14, 48, 11, 5, main_mat="foliage", sec_mat="teal", hi_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=211)
    sculpt_foliage_shelf(c, 34, 46, 11, 5, main_mat="teal", sec_mat="foliage", hi_mat="midori", top_t=4, mid_t=2, shd_t=0, seed=212)
    sculpt_foliage_shelf(c, 25, 49, 10, 4, main_mat="foliage", sec_mat="teal", hi_mat="green", top_t=5, mid_t=3, shd_t=1, seed=213)

    sculpt_foliage_shelf(c, 32, 33, 11, 5, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=214)
    sculpt_foliage_shelf(c, 18, 28, 11, 5, main_mat="foliage", sec_mat="midori", hi_mat="green", top_t=6, mid_t=4, shd_t=1, seed=215)

    sculpt_foliage_shelf(c, 15, 16, 10, 5, main_mat="foliage", sec_mat="green", hi_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=216)
    sculpt_foliage_shelf(c, 32, 18, 10, 5, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=217)
    sculpt_foliage_shelf(c, 25, 8, 10, 5, main_mat="foliage", sec_mat="green", hi_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=218)

    textured_foot_shadow(c, 8, 76, 33, h=2)
    return c


# ─────────────────────────────────────────────────────────────────────────────
# 3 & 4. Crimson Momiji Sibling Variants (-v2, -v3) — 64x64
# ─────────────────────────────────────────────────────────────────────────────

def build_crimson_momiji_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Leaning Kyoto cascade Momiji rooted right-of-center beside mossy boulder."""
    c = MaterialCanvas(64, 64, ramps)
    rock_boulder(c, [(11, 51), (24, 50), (26, 55), (20, 58), (10, 56)], 4, mat="stone", top_t=4, front_t=2, seed=31)
    stamp_pad(c, 12, 50, 9, 4, "moss", 5)
    stamp_pad(c, 25, 54, 15, 5, "moss", 3)
    stamp_pad(c, 39, 54, 12, 5, "foliage", 2)
    stamp_pad(c, 14, 56, 5, 2, "orange", 5)
    stamp_pad(c, 42, 56, 5, 2, "maple", 4)

    # Trunk rooted at x=36, sweeping dramatic crooked maple bough across to the left
    thick_limb(c, [(33, 52, 5), (27, 58, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(38, 52, 5), (46, 58, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    thick_limb(c, [(36, 56, 8), (34, 42, 7), (29, 31, 6)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(33, 40, 5), (20, 34, 4), (10, 32, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(35, 38, 5), (47, 30, 4), (54, 26, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0, horiz=True)

    sculpt_foliage_shelf(c, 12, 31, 10, 4, main_mat="aka", sec_mat="orange", hi_mat="yellow", top_t=6, mid_t=4, shd_t=1, seed=221)
    sculpt_foliage_shelf(c, 51, 26, 10, 5, main_mat="maple", sec_mat="red", hi_mat="aka", top_t=5, mid_t=3, shd_t=0, seed=222)
    sculpt_foliage_shelf(c, 23, 22, 12, 5, main_mat="aka", sec_mat="maple", hi_mat="orange", top_t=6, mid_t=4, shd_t=1, seed=223)
    sculpt_foliage_shelf(c, 42, 19, 11, 5, main_mat="maple", sec_mat="aka", hi_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=224)
    sculpt_foliage_shelf(c, 16, 12, 11, 4, main_mat="aka", sec_mat="orange", hi_mat="yellow", top_t=6, mid_t=5, shd_t=2, seed=225)
    sculpt_foliage_shelf(c, 46, 11, 11, 4, main_mat="maple", sec_mat="aka", hi_mat="orange", top_t=5, mid_t=4, shd_t=1, seed=226)
    sculpt_foliage_shelf(c, 31, 8, 12, 4, main_mat="aka", sec_mat="orange", hi_mat="yellow", top_t=6, mid_t=4, shd_t=1, seed=227)

    textured_foot_shadow(c, 10, 60, 42, h=2)
    return c


def build_crimson_momiji_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Multi-stem (kabudachi) 3-trunk temple Momiji clump with airy autumn-fire tiers."""
    c = MaterialCanvas(64, 64, ramps)
    stamp_pad(c, 11, 54, 15, 5, "moss", 4)
    stamp_pad(c, 25, 55, 15, 4, "moss", 3)
    stamp_pad(c, 39, 54, 14, 5, "foliage", 2)
    for lx, ly, lmat, lt in ((13, 56, "aka", 6), (20, 57, "maple", 4), (34, 57, "orange", 5), (44, 56, "red", 4)):
        stamp_pad(c, lx, ly, 4, 2, lmat, lt)

    # 3 graceful kabudachi dark trunks diverging from a shared root collar at cx=30
    thick_limb(c, [(28, 56, 6), (21, 41, 5), (15, 29, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(31, 56, 6), (31, 38, 5), (30, 22, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(34, 56, 6), (42, 42, 5), (49, 29, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    sculpt_foliage_shelf(c, 14, 28, 11, 4, main_mat="maple", sec_mat="aka", hi_mat="orange", top_t=5, mid_t=4, shd_t=1, seed=231)
    sculpt_foliage_shelf(c, 50, 29, 11, 4, main_mat="maple", sec_mat="red", hi_mat="aka", top_t=5, mid_t=3, shd_t=0, seed=232)
    sculpt_foliage_shelf(c, 31, 31, 10, 4, main_mat="maple", sec_mat="red", hi_mat="aka", top_t=5, mid_t=3, shd_t=1, seed=233)

    sculpt_foliage_shelf(c, 17, 18, 12, 5, main_mat="aka", sec_mat="orange", hi_mat="yellow", top_t=6, mid_t=4, shd_t=1, seed=234)
    sculpt_foliage_shelf(c, 47, 19, 12, 5, main_mat="maple", sec_mat="aka", hi_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=235)
    sculpt_foliage_shelf(c, 30, 18, 11, 4, main_mat="aka", sec_mat="maple", hi_mat="orange", top_t=6, mid_t=4, shd_t=1, seed=236)

    sculpt_foliage_shelf(c, 22, 9, 11, 4, main_mat="aka", sec_mat="orange", hi_mat="yellow", top_t=6, mid_t=5, shd_t=2, seed=237)
    sculpt_foliage_shelf(c, 41, 10, 11, 4, main_mat="aka", sec_mat="maple", hi_mat="orange", top_t=5, mid_t=4, shd_t=1, seed=238)

    textured_foot_shadow(c, 12, 60, 40, h=2)
    return c


# ─────────────────────────────────────────────────────────────────────────────
# 5 & 6. Yama-Zakura Sibling Variants (-v2, -v3) — 64x64
# ─────────────────────────────────────────────────────────────────────────────

def build_yama_zakura_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Asymmetric spreading mountain cherry with right root stone & airy fork window."""
    c = MaterialCanvas(64, 64, ramps)
    rock_boulder(c, [(39, 51), (52, 50), (54, 55), (47, 58), (38, 56)], 4, mat="stone", top_t=3, front_t=1, seed=41)
    stamp_pad(c, 11, 53, 15, 5, "moss", 4)
    stamp_pad(c, 25, 54, 15, 5, "green", 3)
    stamp_pad(c, 41, 50, 9, 3, "moss", 4)
    for px, py, pw, pmat, pt in ((12, 55, 6, "coolwhite", 5), (18, 57, 5, "pink", 5), (30, 56, 4, "pink", 4), (44, 54, 4, "pink", 4)):
        stamp_pad(c, px, py, pw, 2, pmat, pt)

    thick_limb(c, [(26, 51, 5), (18, 58, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, cherry_bands=True)
    thick_limb(c, [(32, 51, 5), (39, 58, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0, cherry_bands=True)
    thick_limb(c, [(29, 56, 9), (28, 41, 8), (30, 31, 7)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0, cherry_bands=True)
    thick_limb(c, [(27, 36, 5), (16, 28, 4), (10, 24, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(32, 35, 5), (45, 29, 4), (53, 26, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0, horiz=True)

    sculpt_foliage_shelf(c, 13, 24, 11, 6, main_mat="pink", sec_mat="coolwhite", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, flat_bottom=False, seed=241)
    sculpt_foliage_shelf(c, 50, 26, 11, 6, main_mat="pink", sec_mat="red", hi_mat="pink", top_t=4, mid_t=3, shd_t=1, flat_bottom=False, seed=242)
    sculpt_foliage_shelf(c, 18, 14, 12, 6, main_mat="pink", sec_mat="coolwhite", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, flat_bottom=False, seed=243)
    sculpt_foliage_shelf(c, 45, 16, 12, 6, main_mat="pink", sec_mat="pink", hi_mat="coolwhite", top_t=5, mid_t=3, shd_t=1, flat_bottom=False, seed=244)
    sculpt_foliage_shelf(c, 33, 21, 11, 5, main_mat="pink", sec_mat="coolwhite", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, flat_bottom=False, seed=245)
    sculpt_foliage_shelf(c, 27, 8, 12, 5, main_mat="pink", sec_mat="coolwhite", hi_mat="coolwhite", top_t=5, mid_t=5, shd_t=2, flat_bottom=False, seed=246)
    sculpt_foliage_shelf(c, 42, 9, 10, 4, main_mat="pink", sec_mat="pink", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, flat_bottom=False, seed=247)

    for lx, ly, lmat, lt in ((13, 18, "aka", 5), (36, 14, "moss", 4), (47, 21, "aka", 4)):
        stamp_pad(c, lx, ly, 4, 2, lmat, lt)

    textured_foot_shadow(c, 11, 60, 43, h=2)
    return c


def build_yama_zakura_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Twin-trunk (soukan) wild mountain cherry with double-dome pale-pink blossom crown."""
    c = MaterialCanvas(64, 64, ramps)
    stamp_pad(c, 11, 53, 15, 5, "moss", 4)
    stamp_pad(c, 25, 54, 15, 5, "moss", 3)
    stamp_pad(c, 39, 53, 14, 5, "foliage", 2)
    for px, py, pw, pmat, pt in ((13, 56, 5, "pink", 5), (23, 57, 5, "coolwhite", 5), (38, 56, 5, "pink", 4), (45, 55, 4, "coolwhite", 4)):
        stamp_pad(c, px, py, pw, 2, pmat, pt)

    # Main trunk (cx=35) + companion soukan sub-trunk (cx=22) rising from shared mossy root collar
    thick_limb(c, [(28, 55, 6), (22, 42, 5), (17, 29, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1, cherry_bands=True)
    thick_limb(c, [(34, 56, 8), (36, 40, 7), (38, 26, 6)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0, cherry_bands=True)
    thick_limb(c, [(24, 53, 5), (16, 58, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(38, 53, 5), (47, 58, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Lower companion dome on left + taller main dome on right
    sculpt_foliage_shelf(c, 14, 28, 11, 6, main_mat="pink", sec_mat="coolwhite", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, flat_bottom=False, seed=251)
    sculpt_foliage_shelf(c, 25, 25, 11, 5, main_mat="pink", sec_mat="pink", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, flat_bottom=False, seed=252)
    sculpt_foliage_shelf(c, 49, 25, 11, 6, main_mat="pink", sec_mat="red", hi_mat="pink", top_t=4, mid_t=3, shd_t=1, flat_bottom=False, seed=253)

    sculpt_foliage_shelf(c, 17, 17, 12, 5, main_mat="pink", sec_mat="coolwhite", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, flat_bottom=False, seed=254)
    sculpt_foliage_shelf(c, 42, 16, 13, 6, main_mat="pink", sec_mat="coolwhite", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, flat_bottom=False, seed=255)
    sculpt_foliage_shelf(c, 22, 9, 10, 4, main_mat="pink", sec_mat="coolwhite", hi_mat="coolwhite", top_t=5, mid_t=5, shd_t=2, flat_bottom=False, seed=256)
    sculpt_foliage_shelf(c, 39, 8, 12, 5, main_mat="pink", sec_mat="coolwhite", hi_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, flat_bottom=False, seed=257)

    for lx, ly, lmat, lt in ((19, 21, "green", 4), (31, 13, "aka", 5), (46, 20, "moss", 4)):
        stamp_pad(c, lx, ly, 4, 2, lmat, lt)

    textured_foot_shadow(c, 12, 60, 41, h=2)
    return c


# ─────────────────────────────────────────────────────────────────────────────
# 7 & 8. Akamatsu Pine Sibling Variants (-v2, -v3) — 64x64 (cell (0,0) empty!)
# ─────────────────────────────────────────────────────────────────────────────

def build_akamatsu_pine_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Right-anchored sweeping red pine (cell (0,0) kept naturally empty!)."""
    c = MaterialCanvas(64, 64, ramps)
    rock_boulder(c, [(34, 50), (49, 49), (52, 54), (45, 58), (33, 55)], 5, mat="stone", top_t=4, front_t=2, seed=51)
    stamp_pad(c, 35, 49, 11, 4, "moss", 4)
    stamp_pad(c, 14, 54, 20, 5, "moss", 4)
    stamp_pad(c, 24, 55, 13, 4, "foliage", 2)

    # Scaly red-pine trunk bows right (x=38, y=42) then sweeps diagonally up-left to (29, 15)
    thick_limb(c, [(32, 52, 5), (21, 57, 4), (16, 59, 3)], "aka", "cedar", "wood", lit_t=5, mid_t=4, shd_t=1, pine_scales=True)
    thick_limb(c, [(38, 52, 5), (46, 58, 4)], "aka", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, pine_scales=True)
    thick_limb(
        c,
        [(35, 55, 8), (39, 44, 7), (35, 33, 6), (29, 22, 5), (34, 12, 4)],
        "aka",
        "cedar",
        "wood",
        lit_t=5,
        mid_t=3,
        shd_t=1,
        pine_scales=True,
    )
    thick_limb(c, [(35, 37, 5), (21, 35, 4), (12, 36, 3)], "aka", "cedar", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(38, 32, 4), (49, 29, 3)], "aka", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(29, 23, 4), (17, 23, 3)], "aka", "cedar", "wood", lit_t=5, mid_t=4, shd_t=1, horiz=True)
    thick_limb(c, [(32, 19, 4), (48, 17, 3)], "aka", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # 5 Flat-bottomed needle clouds (all y<16 pixels stay at x>=19 so cell (0,0) is 100% empty!)
    sculpt_foliage_shelf(c, 13, 35, 10, 4, main_mat="foliage", sec_mat="teal", hi_mat="green", top_t=5, mid_t=3, shd_t=1, seed=261)
    sculpt_foliage_shelf(c, 50, 29, 11, 4, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=0, seed=262)
    sculpt_foliage_shelf(c, 17, 23, 10, 4, main_mat="foliage", sec_mat="green", hi_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=263)
    sculpt_foliage_shelf(c, 49, 17, 10, 4, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=264)
    sculpt_foliage_shelf(c, 34, 9, 12, 4, main_mat="foliage", sec_mat="green", hi_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=265)

    textured_foot_shadow(c, 13, 60, 40, h=2)
    return c


def build_akamatsu_pine_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Forked twin-bough coiled red pine (cell (0,0) kept naturally empty!)."""
    c = MaterialCanvas(64, 64, ramps)
    rock_boulder(c, [(21, 51), (35, 50), (38, 55), (31, 58), (20, 56)], 4, mat="stone", top_t=4, front_t=2, seed=59)
    stamp_pad(c, 12, 54, 14, 5, "moss", 4)
    stamp_pad(c, 23, 50, 10, 3, "moss", 5)
    stamp_pad(c, 36, 54, 15, 5, "foliage", 2)

    thick_limb(c, [(24, 52, 5), (15, 58, 4)], "aka", "cedar", "wood", lit_t=5, mid_t=4, shd_t=1, pine_scales=True)
    thick_limb(c, [(32, 52, 5), (43, 58, 4)], "aka", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, pine_scales=True)
    # Coiled trunk forking at y=36 into a low left arm and ascending right master trunk
    thick_limb(c, [(28, 54, 8), (26, 42, 7), (31, 33, 6), (39, 22, 5), (37, 12, 4)], "aka", "cedar", "wood", lit_t=5, mid_t=3, shd_t=1, pine_scales=True)
    thick_limb(c, [(26, 40, 5), (15, 31, 4), (11, 28, 3)], "aka", "cedar", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(33, 34, 5), (48, 35, 4)], "aka", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(36, 24, 4), (24, 21, 3)], "aka", "cedar", "wood", lit_t=5, mid_t=4, shd_t=1, horiz=True)
    thick_limb(c, [(40, 21, 4), (51, 21, 3)], "aka", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # 6 Sculpted flat-bottomed clouds (upper crown centered at x=38 so cell (0,0) is 100% empty!)
    sculpt_foliage_shelf(c, 12, 28, 10, 4, main_mat="foliage", sec_mat="green", hi_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=271)
    sculpt_foliage_shelf(c, 49, 35, 11, 4, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=0, seed=272)
    sculpt_foliage_shelf(c, 25, 21, 9, 4, main_mat="foliage", sec_mat="green", hi_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=273)
    sculpt_foliage_shelf(c, 51, 21, 10, 4, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=274)
    sculpt_foliage_shelf(c, 29, 12, 10, 3, main_mat="foliage", sec_mat="green", hi_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=275)
    sculpt_foliage_shelf(c, 44, 8, 11, 4, main_mat="foliage", sec_mat="teal", hi_mat="green", top_t=6, mid_t=4, shd_t=1, seed=276)

    textured_foot_shadow(c, 12, 60, 40, h=2)
    return c


# ─────────────────────────────────────────────────────────────────────────────
# 9 & 10. Moso Bamboo Sibling Variants (-v2, -v3) — 48x64
# ─────────────────────────────────────────────────────────────────────────────

def _paint_culms(c: MaterialCanvas, culm_specs: list[tuple[list[tuple[int, int]], int, str, str, int, int, int, int]]) -> None:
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
                if w >= 4:
                    c.P(cx + 1, cy, smat, max(1, mt - 1))
                    c.P(cx + 2, cy, smat, st)
                else:
                    c.P(cx + 1, cy, smat, st)
                if (cy + noff) % 7 == 0 and y1 + 3 <= cy <= y0 - 2:
                    c.HL(cx - 1, cy, w, "moss", 5)
                    c.HL(cx - 1, cy + 1, w, smat, max(0, st - 1))


def build_moso_bamboo_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: 5-culm asymmetric Arashiyama clump with right mossy boulder & 3 left bamboo shoots."""
    c = MaterialCanvas(48, 64, ramps)
    rock_boulder(c, [(29, 51), (41, 50), (43, 55), (37, 58), (28, 55)], 3, mat="stone", top_t=4, front_t=2, seed=67)
    stamp_pad(c, 6, 53, 15, 6, "moss", 4)
    stamp_pad(c, 19, 54, 13, 5, "foliage", 2)
    stamp_pad(c, 31, 50, 9, 3, "moss", 4)

    sculpt_foliage_shelf(c, 22, 16, 17, 8, main_mat="foliage", sec_mat="teal", hi_mat="green", top_t=4, mid_t=2, shd_t=0, seed=281)

    _paint_culms(
        c,
        [
            ([(17, 55), (16, 35), (15, 17), (14, 7)], 4, "green", "foliage", 4, 3, 1, 1),
            ([(25, 55), (25, 36), (26, 18), (27, 8)], 4, "foliage", "teal", 4, 3, 1, 4),
            ([(33, 52), (34, 35), (36, 19), (38, 10)], 3, "foliage", "teal", 4, 3, 1, 6),
            ([(10, 58), (9, 38), (8, 19), (7, 9)], 4, "green", "foliage", 5, 4, 2, 3),
            ([(39, 57), (40, 39), (41, 23)], 3, "green", "foliage", 4, 3, 1, 2),
        ],
    )

    for sx, sy in ((13, 52), (20, 53), (6, 54)):
        c.R(sx, sy + 2, 4, 4, "wood", 3)
        c.R(sx, sy + 2, 2, 4, "yellow", 4)
        c.R(sx + 1, sy, 2, 2, "green", 5)

    for sx, sy, smat, st in (
        (4, 12, "green", 5), (10, 6, "midori", 6), (17, 4, "green", 5), (24, 5, "midori", 6),
        (3, 19, "green", 5), (11, 15, "foliage", 5), (19, 11, "green", 5), (28, 9, "green", 4),
        (6, 26, "foliage", 4), (15, 22, "green", 4), (24, 17, "foliage", 4),
        (34, 8, "green", 4), (39, 13, "midori", 5), (32, 16, "foliage", 3), (39, 20, "teal", 3),
        (29, 24, "teal", 3), (37, 28, "foliage", 2), (4, 34, "green", 5),
    ):
        stamp_pad(c, sx, sy, 5, 2, smat, st)
        stamp_pad(c, sx + 1, sy + 1, 4, 2, "foliage", max(1, st - 2))

    textured_foot_shadow(c, 5, 60, 38, h=2)
    return c


def build_moso_bamboo_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Mature Moso bamboo stand featuring 1 golden-olive aged culm + 3 jade culms."""
    c = MaterialCanvas(48, 64, ramps)
    rock_boulder(c, [(17, 52), (30, 51), (32, 55), (26, 58), (16, 56)], 3, mat="stone", top_t=4, front_t=2, seed=73)
    stamp_pad(c, 6, 53, 13, 6, "moss", 4)
    stamp_pad(c, 19, 51, 9, 3, "moss", 5)
    stamp_pad(c, 30, 53, 13, 6, "foliage", 2)
    stamp_pad(c, 9, 56, 5, 2, "yellow", 4)

    sculpt_foliage_shelf(c, 25, 17, 17, 8, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=4, mid_t=2, shd_t=0, seed=285)

    _paint_culms(
        c,
        [
            ([(15, 55), (14, 36), (12, 18), (10, 8)], 4, "green", "foliage", 5, 4, 1, 0),
            # Mature golden-olive Moso culm (midori/yellow sunlit left + green/foliage shaded right!)
            ([(28, 54), (29, 35), (30, 17), (31, 7)], 4, "yellow", "green", 4, 3, 1, 3),
            ([(10, 58), (11, 39), (13, 22)], 3, "green", "foliage", 5, 4, 2, 5),
            ([(36, 58), (37, 38), (38, 19), (39, 9)], 4, "green", "teal", 4, 3, 1, 2),
        ],
    )

    c.R(33, 54, 4, 4, "wood", 3)
    c.R(33, 54, 2, 4, "yellow", 4)
    c.R(34, 52, 2, 2, "green", 4)

    for sx, sy, smat, st in (
        (5, 14, "green", 5), (11, 7, "midori", 6), (18, 5, "green", 5), (26, 4, "midori", 6),
        (3, 21, "green", 5), (12, 14, "green", 5), (20, 11, "midori", 5), (28, 10, "green", 4),
        (8, 25, "foliage", 4), (17, 20, "foliage", 4), (25, 17, "green", 4),
        (33, 6, "midori", 5), (39, 11, "green", 4), (34, 15, "foliage", 3), (40, 19, "teal", 3),
        (31, 23, "foliage", 3), (39, 26, "teal", 2), (39, 34, "foliage", 3),
    ):
        stamp_pad(c, sx, sy, 5, 2, smat, st)
        stamp_pad(c, sx + 1, sy + 1, 4, 2, "foliage", max(1, st - 2))

    textured_foot_shadow(c, 6, 60, 37, h=2)
    return c


# ─────────────────────────────────────────────────────────────────────────────
# 11 & 12. Ajisai Hydrangea Sibling Variants (-v2, -v3) — 32x32
# ─────────────────────────────────────────────────────────────────────────────

def build_ajisai_hydrangea_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Cobalt-azure dominant twin-mound hydrangea with right garden stone & 6 flower heads."""
    c = MaterialCanvas(32, 32, ramps)
    stamp_pad(c, 21, 22, 8, 5, "stone", 3)
    stamp_pad(c, 22, 21, 5, 2, "stone", 5)
    stamp_pad(c, 5, 24, 10, 3, "moss", 3)
    stamp_pad(c, 13, 24, 9, 3, "moss", 2)
    c.R(12, 23, 5, 4, "darkwood", 1)

    sculpt_foliage_shelf(c, 9, 18, 7, 5, main_mat="foliage", sec_mat="green", hi_mat="midori", top_t=5, mid_t=3, shd_t=0, flat_bottom=False, seed=291)
    sculpt_foliage_shelf(c, 21, 16, 8, 6, main_mat="teal", sec_mat="foliage", hi_mat="green", top_t=5, mid_t=3, shd_t=0, flat_bottom=False, seed=292)
    sculpt_foliage_shelf(c, 15, 12, 9, 5, main_mat="foliage", sec_mat="green", hi_mat="midori", top_t=6, mid_t=4, shd_t=1, flat_bottom=False, seed=293)

    paint_hydrangea_dome(c, 11, 8, lavender=False, bright=True, r=2)
    paint_hydrangea_dome(c, 19, 8, lavender=False, bright=True, r=3)
    paint_hydrangea_dome(c, 6, 15, lavender=False, bright=True, r=2)
    paint_hydrangea_dome(c, 14, 14, lavender=True, bright=True, r=2)
    paint_hydrangea_dome(c, 23, 14, lavender=False, bright=False, r=2)
    paint_hydrangea_dome(c, 12, 20, lavender=False, bright=True, r=2)

    textured_foot_shadow(c, 4, 28, 24, h=2)
    return c


def build_ajisai_hydrangea_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Lavender-rose dominant temple hydrangea with diagonal 4-dome cascade & fallen florets."""
    c = MaterialCanvas(32, 32, ramps)
    stamp_pad(c, 5, 24, 10, 3, "moss", 4)
    stamp_pad(c, 14, 24, 12, 3, "moss", 2)
    stamp_pad(c, 7, 25, 4, 2, "pink", 4)   # fallen lavender florets on moss
    stamp_pad(c, 21, 25, 4, 2, "blue", 4)
    c.R(14, 22, 5, 5, "darkwood", 1)

    sculpt_foliage_shelf(c, 10, 16, 8, 6, main_mat="foliage", sec_mat="green", hi_mat="midori", top_t=6, mid_t=4, shd_t=1, flat_bottom=False, seed=295)
    sculpt_foliage_shelf(c, 22, 18, 8, 6, main_mat="teal", sec_mat="foliage", hi_mat="green", top_t=4, mid_t=2, shd_t=0, flat_bottom=False, seed=296)
    sculpt_foliage_shelf(c, 16, 13, 9, 6, main_mat="foliage", sec_mat="green", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, flat_bottom=False, seed=297)

    for lx, ly, lmat, lt in ((4, 19, "green", 5), (15, 9, "midori", 6), (24, 12, "foliage", 4)):
        stamp_pad(c, lx, ly, 4, 2, lmat, lt)

    paint_hydrangea_dome(c, 9, 9, lavender=True, bright=True, r=3)
    paint_hydrangea_dome(c, 21, 10, lavender=False, bright=True, r=2)
    paint_hydrangea_dome(c, 15, 16, lavender=True, bright=True, r=3)
    paint_hydrangea_dome(c, 24, 18, lavender=True, bright=False, r=2)

    textured_foot_shadow(c, 4, 28, 24, h=2)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    allowed = load_palette(PALETTE_PATH)
    builders = {
        "se-w06-tree-ancient-sugi-v2": build_ancient_sugi_v2,
        "se-w06-tree-ancient-sugi-v3": build_ancient_sugi_v3,
        "se-w06-tree-crimson-momiji-v2": build_crimson_momiji_v2,
        "se-w06-tree-crimson-momiji-v3": build_crimson_momiji_v3,
        "se-w06-tree-yama-zakura-v2": build_yama_zakura_v2,
        "se-w06-tree-yama-zakura-v3": build_yama_zakura_v3,
        "se-w06-tree-akamatsu-pine-v2": build_akamatsu_pine_v2,
        "se-w06-tree-akamatsu-pine-v3": build_akamatsu_pine_v3,
        "se-w06-tree-moso-bamboo-v2": build_moso_bamboo_v2,
        "se-w06-tree-moso-bamboo-v3": build_moso_bamboo_v3,
        "se-w06-bush-ajisai-hydrangea-v2": build_ajisai_hydrangea_v2,
        "se-w06-bush-ajisai-hydrangea-v3": build_ajisai_hydrangea_v3,
    }

    seen_hashes: dict[str, str] = {}
    for sprite_id, base_rel in VARIANT_SPECS:
        base_png = CAT_DIR / base_rel
        assert base_png.is_file(), f"Missing basePng: {base_png}"
        base_occ = base_occupied_cells(base_png)

        canvas = builders[sprite_id](ramps)
        shadow_y = canvas.h - 4
        clear_empty_base_cells(canvas, base_occ)
        finalize_sprite(canvas, shadow_y_start=shadow_y)
        clear_empty_base_cells(canvas, base_occ)

        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)

        # Verify fitsWhereBaseFits + non-mirrored distinctness
        var_occ = base_occupied_cells(out_path)
        assert var_occ.issubset(base_occ), f"{sprite_id} occupied {var_occ - base_occ} outside basePng {base_occ}!"

        base_im = Image.open(base_png).convert("RGBA")
        var_im = Image.open(out_path).convert("RGBA")
        assert base_im.size == var_im.size, f"{sprite_id} size mismatch vs basePng"
        assert not np.array_equal(np.asarray(var_im), np.asarray(base_im)), f"{sprite_id} identical to basePng!"
        assert not np.array_equal(np.asarray(var_im), np.fliplr(np.asarray(base_im))), f"{sprite_id} is mirrored basePng!"

        rep = verify_sprite(out_path, allowed, forbid_pure_black=True, check_craft=True)
        assert rep.ok, f"{sprite_id} verify failed: {rep.errors}"
        assert rep.dark_outline_ratio == 0.0, f"{sprite_id} dk={rep.dark_outline_ratio}"
        assert rep.flat_rect_ratio <= 0.05, f"{sprite_id} fl={rep.flat_rect_ratio}"
        assert rep.unique_colors >= 10, f"{sprite_id} colors={rep.unique_colors}"
        assert rep.oklab_dl_span >= 45.0, f"{sprite_id} dL={rep.oklab_dl_span}"

        sha = pixel_sha256(out_path)
        assert sha not in seen_hashes, f"Duplicate variant hash with {seen_hashes[sha]}"
        seen_hashes[sha] = sprite_id
        print(
            f"Generated {out_path.name:36s} ({canvas.w}x{canvas.h}) "
            f"cells={len(var_occ)}/{len(base_occ)} colors={rep.unique_colors} "
            f"dL={rep.oklab_dl_span:.1f} dk={rep.dark_outline_ratio:.2f} fl={rep.flat_rect_ratio:.2f}"
        )


if __name__ == "__main__":
    main()
