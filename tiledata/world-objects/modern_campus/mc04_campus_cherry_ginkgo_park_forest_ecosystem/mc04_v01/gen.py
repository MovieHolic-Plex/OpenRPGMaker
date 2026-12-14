#!/usr/bin/env python3
"""mc04_v01 generator: 12 palette-locked 3/4 sibling variant trees & shrubs (-v2, -v3) for MC04.

Species covered (fable-city.json):
  1-2.   mc-w04-tree-quad-zelkova-v2 / -v3         (64x64, base: mc04_b01)
  3-4.   mc-w04-tree-campus-sakura-v2 / -v3        (64x64, base: mc04_b01)
  5-6.   mc-w04-tree-avenue-ginkgo-v2 / -v3        (48x64, base: mc04_b01)
  7-8.   mc-w04-tree-autumn-campus-maple-v2 / -v3  (64x64, base: mc04_b01)
  9-10.  mc-w04-tree-pond-weeping-willow-v2 / -v3  (64x64, base: mc04_b02)
  11-12. mc-w04-bush-azalea-border-v2 / -v3        (32x32, base: mc04_b02)

Craft rules enforced:
  - Sculpted from scratch with MaterialCanvas + PaletteRamps (zero horizontal flip/mirror).
  - Strict 45-deg top-left sunlight, Derek Yu v3.1 selective outlining (dk == 0.00),
    stepped 2-5px Keyaki leaf/blossom tufts (fl <= 0.05), zero #000000, av=0, pv=0.
  - Exact basePng empty 16x16 cell clearing + occupied cell preservation + non-mirror assertions.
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

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
CAT_DIR = REPO_ROOT / "tiledata/world-objects/modern_campus/mc04_campus_cherry_ginkgo_park_forest_ecosystem"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared Sculpting Primitives (OPRN v5 + Derek Yu v3.1) ────────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky leaf, moss, or stone cluster."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def paint_tuft_block(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a chunky stepped pixel tuft (2-5px) with clipped diagonal corners when >=4x3."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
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
    """Sculpt a curved 3-6px 3D root or bough with 45-deg top-left lighting."""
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
                if frac <= 0.30:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def sculpt_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    accent_mat: str | None = None,
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt one distinct 3D Keyaki leaf-tuft lobe with serrated 2-5px tufts & top-left light."""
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

    n_tabs = max(7, (rx + ry) // 2 + 1)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.07
        tx = int(round(cx + math.cos(ang) * (rx - 0.5)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.5)))
        tw, th = 3 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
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
                if g and g[0] in ("foliage", "green", "moss", "midori"):
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.14
        lit = -0.52 * nx - 0.80 * ny + cj
        use_sec = h32(bx, by, seed + 31) % 3 == 0
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.52 or lit < -0.45:
            t = min(rmax, shd_t)
        elif lit < -0.08:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    fan_offsets = [
        (-rx // 2, -ry // 2, 4, 2, top_t, accent_mat or main_mat),
        (-2, -ry + 2, 4, 2, top_t, main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), main_mat),
        (-rx // 2 + 1, 0, 4, 3, min(n_main - 1, mid_t + 1), main_mat),
        (1, 1, 4, 2, mid_t, sec_mat),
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
        for dx in range(1, fw - 1):
            if (fx + dx, fy + fh) in mask:
                c.P(fx + dx, fy + fh, sec_mat, max(0, min(n_sec - 1, shd_t)))


def sculpt_stepped_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    tones: list[tuple[str, int]],
    *,
    crevice: tuple[str, int],
    jog_seed: int = 0,
    undercut_top: bool = False,
) -> None:
    """Sculpt a 3D stepped Keyaki blossom/ginkgo/maple lobe out of chunky 2-5px tufts."""
    if undercut_top:
        for dx in range(-rx + 2, rx - 1):
            for uy in range(cy - ry - 1, cy - ry + 2):
                if mc.on(cx + dx, uy):
                    mc.P(cx + dx, uy, crevice[0], crevice[1])

    for band in range(-ry, ry + 1, 2):
        ny = band / float(max(1, ry))
        ay = abs(ny)
        if ay < 0.30:
            half_w = rx
        elif ay < 0.58:
            half_w = rx - 2
        elif ay < 0.82:
            half_w = max(4, rx - 4)
        else:
            half_w = max(3, rx - 6)

        b_idx = (band // 2) + jog_seed
        left_jog = 1 if (b_idx % 3 == 0 and ay < 0.75) else 0
        right_jog = 1 if ((b_idx + 1) % 3 == 0 and ay < 0.75) else 0
        x0 = cx - half_w + left_jog
        x1 = cx + half_w - right_jog
        if x1 - x0 < 3:
            continue

        for dy in (0, 1):
            py = cy + band + dy
            if py > cy + ry:
                continue
            span = x1 - x0 + 1
            for i in range(span):
                px = x0 + i
                bx = (px - cx) // 3
                by = (py - cy) // 2
                diag = bx * 0.55 + by * 0.85
                if diag <= -1.9:
                    mat, t = tones[4]
                elif diag <= -0.5:
                    mat, t = tones[3]
                elif diag <= 0.8:
                    mat, t = tones[2]
                elif diag <= 1.9:
                    mat, t = tones[1]
                else:
                    mat, t = tones[0]

                is_bot = py >= cy + ry - 1 or (dy == 1 and ay >= 0.74 and i > span // 3)
                is_rt = i >= span - 1 and ny > -0.10
                if is_bot and i > span // 4:
                    mat, t = tones[0]
                elif is_rt:
                    mat, t = tones[0] if ny > 0.25 else tones[1]
                mc.P(px, py, mat, t)

    tuft_specs = [
        (-rx // 2 - 1, -ry // 2 - 1, 5, 3, tones[4]),
        (-2, -ry + 1, 4, 2, tones[4]),
        (-rx + 2, -2, 4, 3, tones[3]),
        (1, -ry // 2 + 1, 5, 3, tones[3]),
        (-rx // 2, 1, 5, 3, tones[2]),
        (rx // 3 - 1, -2, 4, 3, tones[2]),
        (-3, ry // 2 - 1, 4, 2, tones[1]),
        (rx // 3 - 1, ry // 3, 4, 3, tones[1]),
    ]
    for ox, oy, tw, th, (tmat, tt) in tuft_specs:
        tx, ty = cx + ox, cy + oy
        if mc.on(tx + 1, ty + 1):
            paint_tuft_block(mc, tx, ty, tw, th, tmat, tt)


def sculpt_foliage_lobe_32(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    hi: tuple[str, int],
    mid_hi: tuple[str, int],
    mid: tuple[str, int],
    sh: tuple[str, int],
    deep: tuple[str, int],
    crown_lit: bool = True,
    crevice_top: bool = False,
) -> None:
    """Sculpt a compact stepped Keyaki 3/4 shrub foliage lobe for 32x32 garden bushes."""
    if crevice_top:
        paint_tuft_block(c, cx - rx + 1, cy - ry - 1, max(3, rx * 2 - 2), 2, deep[0], deep[1])

    tiers = [
        (-ry, -rx + 2, rx * 2 - 4, 2),
        (-ry + 1, -rx + 1, rx * 2 - 2, 3),
        (-2, -rx, rx * 2, max(2, ry)),
        (1, -rx + 1, rx * 2 - 1, max(2, ry - 1)),
        (ry - 2, -rx + 2, max(3, rx * 2 - 4), 2),
    ]
    for dy, ox, tw, th in tiers:
        if tw >= 2 and th >= 2:
            paint_tuft_block(c, cx + ox, cy + dy, tw, th, sh[0], sh[1])

    paint_tuft_block(c, cx - rx - 1, cy - 1, 3, 3, mid[0], mid[1] if crown_lit else sh[1])
    paint_tuft_block(c, cx + rx - 1, cy, 3, 2, sh[0], sh[1])
    paint_tuft_block(c, cx - 2, cy - ry - 1, 4, 2, mid_hi[0], mid_hi[1] if crown_lit else mid[1])
    paint_tuft_block(c, cx - rx + 2, cy + ry - 1, 3, 2, deep[0], deep[1])
    paint_tuft_block(c, cx + 1, cy + ry - 1, 3, 2, deep[0], deep[1])

    paint_tuft_block(c, cx - rx + 3, cy + ry - 2, max(3, rx * 2 - 4), 2, deep[0], deep[1])
    paint_tuft_block(c, cx + rx - 3, cy - 1, 3, max(2, ry), deep[0], deep[1])
    paint_tuft_block(c, cx - rx + 1, cy - ry + 1, max(3, rx * 2 - 3), max(2, ry), mid[0], mid[1])
    paint_tuft_block(c, cx - rx, cy - 2, max(3, rx + 2), max(2, ry - 1), mid[0], mid[1])

    if crown_lit:
        paint_tuft_block(c, cx - rx + 1, cy - ry, max(3, rx + 2), max(2, ry - 1), mid_hi[0], mid_hi[1])
        paint_tuft_block(c, cx - rx + 3, cy - ry + 2, max(2, rx), 2, mid_hi[0], mid_hi[1])
        paint_tuft_block(c, cx - rx + 2, cy - ry, max(2, rx - 1), max(2, ry // 2 + 1), hi[0], hi[1])
        paint_tuft_block(c, cx - 1, cy - ry + 1, 3, 2, hi[0], hi[1])
    else:
        paint_tuft_block(c, cx - rx + 1, cy - ry + 1, max(3, rx + 1), max(2, ry - 2), mid_hi[0], mid_hi[1])


def draw_willow_curtain(
    c: MaterialCanvas,
    x: int,
    y_top: int,
    width: int,
    length: int,
    tones: list[tuple[str, int]],
    *,
    sway_dir: int = 0,
) -> None:
    """Paint an organic stepped 2-4px drooping emerald willow frond curtain."""
    for dy in range(length):
        shift = sway_dir if dy >= (length * 3) // 5 else 0
        w = width if dy < length - 4 else max(2, width - 1)
        bulge = 1 if (3 <= dy <= length - 5 and (dy % 5 in (0, 1))) else 0
        py = y_top + dy
        for dx in range(-bulge if sway_dir <= 0 else 0, w + (bulge if sway_dir > 0 else 0)):
            px = x + shift + dx
            is_left = dx <= (0 if bulge == 0 or sway_dir > 0 else -1)
            if dy < 3:
                mat, t = tones[3] if is_left else tones[2]
            elif dy < length - 4:
                mat, t = tones[3] if (is_left and bulge) else (tones[2] if is_left else (tones[1] if dx < w - 1 else tones[0]))
            else:
                mat, t = tones[1] if is_left else tones[0]
            c.P(px, py, mat, t)


def paint_mounded_drift(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    *,
    crest_mat: str,
    crest_t: int,
    mid_mat: str,
    mid_t: int,
    lip_mat: str,
    lip_t: int,
) -> None:
    """Paint an organic 3/4 mounded petal/leaf drift cushion (>=3px thick)."""
    mc.HL(x + 2, y, max(3, w - 4), crest_mat, crest_t)
    mc.HL(x + 1, y + 1, w - 2, mid_mat, mid_t)
    mc.HL(x + 1, y + 1, max(2, (w - 2) // 2), crest_mat, crest_t)
    mc.HL(x, y + 2, w, lip_mat, lip_t)
    mc.HL(x, y + 2, 2, mid_mat, mid_t)


def paint_stone_boulder(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    moss_top: bool = True,
    seed: int = 17,
) -> None:
    """Paint a 3/4 landscaped granite stone boulder with sunlit top slab & front/right faces."""
    for dy in range(top_h):
        trim = 1 if dy in (0, top_h - 1) and w >= 6 else 0
        for dx in range(trim, w - trim):
            mat = "stone" if (h32(x + dx, y + dy, seed) % 3 != 0) else "flagstone"
            tone = 5 if (dx < w * 0.55 and dy < top_h - 1) else 4
            c.P(x + dx, y + dy, mat, min(c.ramp_len(mat) - 1, tone))
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), "stone", 6)
    for dy in range(front_h):
        py = y + top_h + dy
        trim = 1 if dy == front_h - 1 and w >= 6 else 0
        for dx in range(trim, w - trim):
            frac = dx / max(1, w - 1)
            if frac < 0.36:
                c.P(x + dx, py, "stone", 3 if dy < front_h - 1 else 2)
            elif frac < 0.72:
                c.P(x + dx, py, "flagstone", 2 if dy < front_h - 1 else 1)
            else:
                c.P(x + dx, py, "stone", 1 if dy < front_h - 1 else 0)
    if moss_top and w >= 6:
        stamp_pad(c, x + 1, y, max(3, w // 2 - 1), max(2, top_h - 1), "moss", 4)


def cleanup_confetti_and_selout(
    c: MaterialCanvas,
    *,
    skip_mats: set[str] | None = None,
) -> None:
    """Eliminate isolated 1px confetti and apply Derek Yu v3.1 material-tinted selective outline."""
    skips = skip_mats or {"ink", "blue", "coolwhite", "white"}
    crown_mats = {
        "foliage", "green", "moss", "midori",
        "pink", "kinari", "cream",
        "yellow", "orange", "straw",
        "red", "maple", "aka",
    }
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
            cell = snap[y][x]
            if cell is None or cell[0] in skips:
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in crown_mats:
                if dn_e or (rt_e and not up_e):
                    min_shd = 1 if mat in ("pink", "kinari", "cream", "yellow", "straw") else 0
                    c.P(x, y, mat, min(tone, min_shd if (dn_e and rt_e) else min_shd + 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 5 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, max(2, min(tone, 3)))


# ── 1 & 2. mc-w04-tree-quad-zelkova-v2 & -v3 (64x64) ──────────────────────────


def build_tree_quad_zelkova_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Right-anchored leaning Keyaki zelkova with wide extended left canopy arm & lawn stone."""
    c = MaterialCanvas(64, 64, ramps)

    sculpt_tuft_lobe(c, 13, 24, 10, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=201)
    sculpt_tuft_lobe(c, 50, 27, 10, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=202)

    thick_limb(c, [(28, 49, 4), (19, 54, 4), (10, 58, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(39, 50, 4), (47, 55, 4), (54, 58, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    paint_stone_boulder(c, 42, 52, 9, 3, 4, moss_top=True, seed=203)

    thick_limb(c, [(27, 36, 5), (16, 28, 5), (8, 23, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(34, 38, 5), (44, 31, 4), (53, 27, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # Leaning trunk (base x=28..40 leaning up-left to x=24..35)
    for y in range(34, 57):
        lean = int(round((y - 34) * 0.16))
        flare = max(0, (y - 47) // 2)
        xl, xr = 24 + lean - flare, 35 + lean + flare
        w = xr - xl + 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = (y // 4 + x // 3) % 3
            if fx < 0.24:
                c.P(x, y, "cedar" if plate != 1 else "stone", 5 if fx < 0.14 else 4)
            elif fx < 0.54:
                c.P(x, y, "wood", 4 if plate == 0 else 3)
            elif fx < 0.80:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood" if fx > 0.88 else "wood", 1)

    c.R(31, 53, 6, 5, "darkwood", 0)
    thick_limb(c, [(29, 50, 5), (23, 56, 4), (19, 59, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(37, 50, 5), (40, 56, 4), (41, 59, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    stamp_pad(c, 12, 55, 6, 3, "moss", 4)
    stamp_pad(c, 25, 56, 5, 3, "foliage", 4)

    # Asymmetric Keyaki crown peaking upper-left-center
    sculpt_tuft_lobe(c, 10, 26, 9, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=211)
    sculpt_tuft_lobe(c, 53, 28, 9, 7, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=212)
    sculpt_tuft_lobe(c, 24, 27, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=213)
    sculpt_tuft_lobe(c, 40, 27, 10, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=214)

    sculpt_tuft_lobe(c, 14, 15, 11, 6, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=215)
    sculpt_tuft_lobe(c, 49, 18, 11, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=216)
    sculpt_tuft_lobe(c, 31, 17, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=217)

    sculpt_tuft_lobe(c, 20, 8, 10, 5, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=5, shd_t=2, seed=218)
    sculpt_tuft_lobe(c, 42, 11, 10, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=219)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(10, 59, 45, h=2, mat="ink", t=0)
    return c


def build_tree_quad_zelkova_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Low twin-forked Y-stem Keyaki zelkova with moss saddle & dual-dome crown."""
    c = MaterialCanvas(64, 64, ramps)

    sculpt_tuft_lobe(c, 16, 25, 10, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=221)
    sculpt_tuft_lobe(c, 32, 27, 11, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=220)
    sculpt_tuft_lobe(c, 48, 25, 10, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=222)

    thick_limb(c, [(25, 50, 4), (17, 55, 4), (9, 58, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(38, 50, 4), (46, 55, 4), (54, 58, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Low Y-diverging twin primary stems splitting cleanly out of sturdy trunk collar
    for y in range(41, 57):
        flare = max(0, (y - 48) // 2)
        taper = max(0, 44 - y)
        xl, xr = 26 - flare + taper, 37 + flare - taper
        w = max(4, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            if fx < 0.25:
                c.P(x, y, "cedar", 5)
            elif fx < 0.55:
                c.P(x, y, "wood", 4 if (x + y) % 2 == 0 else 3)
            elif fx < 0.80:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood", 1)

    thick_limb(c, [(28, 44, 6), (20, 34, 5), (13, 25, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 44, 6), (43, 34, 5), (50, 26, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    c.R(30, 43, 4, 8, "darkwood", 1)
    stamp_pad(c, 29, 41, 5, 3, "moss", 4)
    c.R(29, 53, 6, 5, "darkwood", 0)
    thick_limb(c, [(27, 51, 4), (22, 57, 4), (20, 59, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(31, 52, 4), (31, 59, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 51, 4), (41, 57, 4), (43, 59, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    stamp_pad(c, 13, 55, 6, 3, "foliage", 4)
    stamp_pad(c, 45, 55, 6, 3, "moss", 3)

    # Twin-dome Keyaki crown with central notch saddle
    sculpt_tuft_lobe(c, 10, 27, 9, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=231)
    sculpt_tuft_lobe(c, 54, 27, 9, 7, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=232)
    sculpt_tuft_lobe(c, 22, 26, 9, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=233)
    sculpt_tuft_lobe(c, 42, 26, 9, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=234)

    sculpt_tuft_lobe(c, 15, 16, 11, 6, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=235)
    sculpt_tuft_lobe(c, 49, 17, 11, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=236)
    sculpt_tuft_lobe(c, 32, 19, 9, 5, main_mat="green", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=237)

    sculpt_tuft_lobe(c, 19, 8, 10, 5, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=238)
    sculpt_tuft_lobe(c, 45, 9, 10, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=4, shd_t=1, seed=239)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(9, 59, 46, h=2, mat="ink", t=0)
    return c


# ── 3 & 4. mc-w04-tree-campus-sakura-v2 & -v3 (64x64) ─────────────────────────


def build_tree_campus_sakura_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Left-rooted sweeping campus cherry arching into an extended right blossom cascade."""
    mc = MaterialCanvas(64, 64, ramps)

    back_blossom = [("brick", 1), ("pink", 1), ("pink", 2), ("pink", 3), ("pink", 4)]
    mid_blossom = [("pink", 1), ("pink", 2), ("pink", 3), ("pink", 4), ("pink", 5)]
    crown_blossom = [("pink", 1), ("pink", 2), ("pink", 4), ("pink", 5), ("kinari", 5)]
    hi_blossom = [("pink", 2), ("pink", 3), ("pink", 4), ("kinari", 5), ("cream", 6)]

    mc.R(16, 15, 32, 14, "pink", 1)
    sculpt_stepped_lobe(mc, 13, 21, 10, 7, back_blossom, crevice=("brick", 1), jog_seed=2)
    sculpt_stepped_lobe(mc, 51, 23, 10, 7, back_blossom, crevice=("brick", 1), jog_seed=0)

    # Left-shifted root base leaning gracefully right as it ascends
    mc.R(22, 52, 12, 5, "darkwood", 1)
    thick_limb(mc, [(23, 49, 4), (16, 54, 4), (9, 58, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(mc, [(26, 51, 4), (21, 57, 4), (18, 59, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(mc, [(31, 51, 4), (37, 56, 4), (44, 59, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    thick_limb(mc, [(33, 49, 4), (43, 54, 4), (52, 58, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    for y in range(30, 55):
        lean = int(round((54 - y) * 0.18))
        flare = max(0, (y - 46) // 2)
        lx, rx = 23 + lean - flare, 32 + lean + flare
        span = rx - lx + 1
        band = (y % 4 == 1)
        for i in range(span):
            px = lx + i
            rel = i / max(1, span - 1)
            if rel < 0.24:
                mc.P(px, y, "cedar" if not band else "wood", 4 if not band else 2)
            elif rel < 0.54:
                mc.P(px, y, "wood", 3 if not band else 1)
            else:
                mc.P(px, y, "darkwood", 2 if (rel < 0.80 and not band) else 1)

    for ly, lx0 in ((36, 27), (42, 26), (48, 25)):
        mc.HL(lx0, ly, 3, "cedar", 5)

    thick_limb(mc, [(27, 34, 4), (17, 28, 4), (10, 24, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(mc, [(34, 33, 5), (45, 29, 4), (54, 26, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)

    # Asymmetric sweeping blossom canopy (high sunlit left-center dome + cascading lower-right shelf)
    sculpt_stepped_lobe(mc, 10, 26, 9, 7, crown_blossom, crevice=("pink", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 53, 29, 9, 7, mid_blossom, crevice=("brick", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(mc, 17, 14, 11, 7, hi_blossom, crevice=("pink", 2), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(mc, 47, 18, 11, 7, crown_blossom, crevice=("pink", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 35, 24, 10, 6, mid_blossom, crevice=("pink", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(mc, 28, 9, 13, 6, hi_blossom, crevice=("pink", 2), jog_seed=0, undercut_top=True)

    for tx, ty, tw, th, mat, tt in [
        (19, 3, 6, 2, "cream", 6),
        (26, 4, 5, 2, "kinari", 5),
        (9, 10, 5, 3, "cream", 6),
        (46, 13, 5, 2, "kinari", 5),
    ]:
        paint_tuft_block(mc, tx, ty, tw, th, mat, tt)

    paint_tuft_block(mc, 15, 54, 4, 2, "moss", 4)
    paint_mounded_drift(mc, 8, 56, 9, crest_mat="cream", crest_t=6, mid_mat="pink", mid_t=4, lip_mat="pink", lip_t=2)
    paint_mounded_drift(mc, 24, 57, 11, crest_mat="kinari", crest_t=5, mid_mat="pink", mid_t=4, lip_mat="pink", lip_t=2)
    paint_mounded_drift(mc, 42, 56, 13, crest_mat="cream", crest_t=6, mid_mat="pink", mid_t=4, lip_mat="pink", lip_t=2)

    cleanup_confetti_and_selout(mc)
    mc.foot_shadow(9, 59, 46, h=2, mat="ink", t=0)
    return mc


def build_tree_campus_sakura_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-trunk bifurcated campus cherry with peeking spring green leaves & granite curb."""
    mc = MaterialCanvas(64, 64, ramps)

    back_blossom = [("brick", 1), ("pink", 1), ("pink", 2), ("pink", 3), ("pink", 4)]
    mid_blossom = [("pink", 1), ("pink", 2), ("pink", 3), ("pink", 4), ("pink", 5)]
    crown_blossom = [("pink", 1), ("pink", 2), ("pink", 4), ("pink", 5), ("kinari", 5)]
    hi_blossom = [("pink", 2), ("pink", 3), ("pink", 4), ("kinari", 5), ("cream", 6)]

    sculpt_stepped_lobe(mc, 14, 21, 10, 7, back_blossom, crevice=("brick", 1), jog_seed=0)
    sculpt_stepped_lobe(mc, 32, 24, 11, 7, back_blossom, crevice=("brick", 1), jog_seed=2)
    sculpt_stepped_lobe(mc, 50, 21, 10, 7, back_blossom, crevice=("brick", 1), jog_seed=1)

    # Low bifurcated dark-banded cherry trunks splitting at y=44 + small campus flowerbed curb stone
    paint_stone_boulder(mc, 11, 52, 9, 3, 4, moss_top=False, seed=241)
    mc.R(26, 51, 13, 6, "darkwood", 1)
    for y in range(43, 56):
        flare = max(0, (y - 48) // 2)
        taper = max(0, 46 - y)
        lx, rx = 27 - flare + taper, 37 + flare - taper
        span = max(4, rx - lx + 1)
        band = (y % 3 == 0)
        for i in range(span):
            rel = i / max(1, span - 1)
            mc.P(lx + i, y, "cedar" if rel < 0.25 else ("wood" if rel < 0.55 else "darkwood"), 4 if (rel < 0.25 and not band) else (2 if rel < 0.55 else 1))

    thick_limb(mc, [(28, 46, 5), (21, 36, 5), (14, 26, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(mc, [(35, 46, 5), (42, 36, 5), (49, 27, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    thick_limb(mc, [(26, 51, 4), (20, 57, 4), (17, 59, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(mc, [(37, 51, 4), (44, 56, 4), (52, 58, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Twin-crowned sakura blossom canopy with fresh young green cherry leaves peeking in center saddle!
    sculpt_stepped_lobe(mc, 10, 27, 9, 7, mid_blossom, crevice=("pink", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(mc, 54, 27, 9, 7, mid_blossom, crevice=("brick", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 22, 25, 9, 6, crown_blossom, crevice=("pink", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(mc, 42, 25, 9, 6, mid_blossom, crevice=("pink", 1), jog_seed=2, undercut_top=True)

    sculpt_stepped_lobe(mc, 16, 15, 11, 6, hi_blossom, crevice=("pink", 2), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 48, 16, 11, 6, crown_blossom, crevice=("pink", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(mc, 32, 18, 9, 5, crown_blossom, crevice=("pink", 1), jog_seed=2, undercut_top=True)

    sculpt_stepped_lobe(mc, 20, 8, 10, 5, hi_blossom, crevice=("pink", 2), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(mc, 44, 9, 10, 5, crown_blossom, crevice=("pink", 1), jog_seed=1, undercut_top=True)

    paint_tuft_block(mc, 30, 22, 5, 3, "foliage", 4)
    paint_tuft_block(mc, 15, 29, 4, 2, "foliage", 4)
    paint_tuft_block(mc, 15, 4, 5, 2, "cream", 6)
    paint_tuft_block(mc, 40, 5, 5, 2, "kinari", 5)

    paint_mounded_drift(mc, 21, 57, 11, crest_mat="cream", crest_t=6, mid_mat="pink", mid_t=4, lip_mat="pink", lip_t=2)
    paint_mounded_drift(mc, 41, 56, 12, crest_mat="kinari", crest_t=5, mid_mat="pink", mid_t=3, lip_mat="pink", lip_t=2)

    cleanup_confetti_and_selout(mc)
    mc.foot_shadow(10, 59, 44, h=2, mat="ink", t=0)
    return mc


# ── 5 & 6. mc-w04-tree-avenue-ginkgo-v2 & -v3 (48x64) ─────────────────────────


def build_tree_avenue_ginkgo_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): S-leaning campus ginkgo with prominent lower-left golden fan bough & high right-center spire."""
    c = MaterialCanvas(48, 64, ramps)

    back_gold = [("orange", 1), ("orange", 2), ("orange", 3), ("yellow", 3), ("yellow", 4)]
    sun_gold = [("orange", 2), ("orange", 3), ("yellow", 3), ("yellow", 4), ("yellow", 5)]
    hi_gold = [("orange", 2), ("yellow", 3), ("yellow", 4), ("yellow", 5), ("cream", 6)]

    sculpt_stepped_lobe(c, 13, 26, 9, 6, back_gold, crevice=("orange", 1), jog_seed=2)
    sculpt_stepped_lobe(c, 35, 25, 9, 6, back_gold, crevice=("maple", 1), jog_seed=0)

    thick_limb(c, [(19, 49, 4), (13, 54, 4), (7, 58, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(26, 49, 4), (33, 54, 4), (39, 58, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    thick_limb(c, [(20, 39, 4), (11, 33, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(26, 36, 4), (34, 29, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    for y in range(34, 56):
        lean = int(round((55 - y) * 0.14))
        flare = max(0, (y - 47) // 2)
        xl, xr = 18 + lean - flare, 25 + lean + flare
        span = xr - xl + 1
        for i in range(span):
            rel = i / max(1, span - 1)
            c.P(xl + i, y, "cedar" if rel < 0.26 else ("wood" if rel < 0.80 else "darkwood"), 5 if rel < 0.26 else (3 if rel < 0.56 else (2 if rel < 0.80 else 1)))

    c.R(20, 52, 4, 5, "darkwood", 0)
    thick_limb(c, [(19, 50, 4), (16, 57, 3)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(25, 50, 4), (29, 57, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # Asymmetric stepped golden fan-leaf crown: low extending left arm + high upper-right spire
    sculpt_stepped_lobe(c, 10, 32, 8, 6, hi_gold, crevice=("orange", 2), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(c, 36, 28, 8, 6, back_gold, crevice=("maple", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(c, 24, 30, 9, 6, sun_gold, crevice=("orange", 2), jog_seed=0, undercut_top=True)

    sculpt_stepped_lobe(c, 13, 21, 9, 6, hi_gold, crevice=("orange", 2), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(c, 35, 19, 9, 6, sun_gold, crevice=("orange", 2), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(c, 25, 19, 9, 6, sun_gold, crevice=("orange", 2), jog_seed=0, undercut_top=True)

    sculpt_stepped_lobe(c, 16, 12, 8, 5, hi_gold, crevice=("yellow", 3), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(c, 32, 11, 8, 5, sun_gold, crevice=("orange", 2), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(c, 27, 5, 7, 4, hi_gold, crevice=("yellow", 3), jog_seed=0, undercut_top=True)

    paint_tuft_block(c, 23, 2, 5, 2, "yellow", 5)
    paint_tuft_block(c, 5, 28, 4, 3, "yellow", 5)

    paint_mounded_drift(c, 5, 56, 13, crest_mat="yellow", crest_t=5, mid_mat="yellow", mid_t=4, lip_mat="orange", lip_t=3)
    paint_mounded_drift(c, 20, 57, 10, crest_mat="yellow", crest_t=5, mid_mat="orange", mid_t=4, lip_mat="orange", lip_t=2)
    paint_mounded_drift(c, 32, 56, 10, crest_mat="orange", crest_t=4, mid_mat="orange", mid_t=3, lip_mat="maple", lip_t=2)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(6, 59, 36, h=2, mat="ink", t=0)
    return c


def build_tree_avenue_ginkgo_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-leader forked campus ginkgo with dual golden-amber spires & stone curb."""
    c = MaterialCanvas(48, 64, ramps)

    back_gold = [("orange", 1), ("orange", 2), ("orange", 3), ("yellow", 3), ("yellow", 4)]
    sun_gold = [("orange", 2), ("orange", 3), ("yellow", 3), ("yellow", 4), ("yellow", 5)]
    hi_gold = [("orange", 2), ("yellow", 3), ("yellow", 4), ("yellow", 5), ("cream", 6)]

    sculpt_stepped_lobe(c, 13, 25, 8, 6, back_gold, crevice=("orange", 1), jog_seed=0)
    sculpt_stepped_lobe(c, 24, 21, 9, 7, back_gold, crevice=("orange", 1), jog_seed=2)
    sculpt_stepped_lobe(c, 35, 26, 8, 6, back_gold, crevice=("maple", 1), jog_seed=1)

    paint_stone_boulder(c, 31, 52, 9, 3, 4, moss_top=False, seed=261)
    thick_limb(c, [(20, 49, 4), (13, 54, 4), (8, 58, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    for y in range(41, 56):
        flare = max(0, (y - 48) // 2)
        taper = max(0, 43 - y)
        xl, xr = 20 - flare + taper, 28 + flare - taper
        span = max(4, xr - xl + 1)
        for i in range(span):
            rel = i / max(1, span - 1)
            c.P(xl + i, y, "cedar" if rel < 0.25 else ("wood" if rel < 0.78 else "darkwood"), 5 if rel < 0.25 else (3 if rel < 0.55 else (2 if rel < 0.78 else 1)))

    thick_limb(c, [(22, 43, 4), (16, 33, 4), (13, 26, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(26, 43, 4), (32, 34, 4), (35, 27, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    thick_limb(c, [(21, 51, 4), (18, 58, 3)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(27, 51, 4), (30, 58, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # Dual-leader golden-amber spires (tall left spire y=3..18 + lower right-shoulder spire y=7..22)
    sculpt_stepped_lobe(c, 11, 29, 8, 6, sun_gold, crevice=("orange", 2), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(c, 37, 30, 8, 6, back_gold, crevice=("maple", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(c, 24, 31, 8, 5, sun_gold, crevice=("orange", 2), jog_seed=0, undercut_top=True)

    sculpt_stepped_lobe(c, 14, 18, 9, 6, hi_gold, crevice=("orange", 2), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(c, 34, 20, 9, 6, sun_gold, crevice=("orange", 2), jog_seed=2, undercut_top=True)

    sculpt_stepped_lobe(c, 16, 9, 8, 5, hi_gold, crevice=("yellow", 3), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(c, 32, 11, 8, 5, sun_gold, crevice=("orange", 2), jog_seed=1, undercut_top=True)
    paint_tuft_block(c, 13, 3, 5, 2, "yellow", 5)
    paint_tuft_block(c, 29, 5, 5, 2, "yellow", 4)

    paint_tuft_block(c, 14, 54, 4, 2, "moss", 4)
    paint_mounded_drift(c, 6, 56, 12, crest_mat="yellow", crest_t=5, mid_mat="orange", mid_t=4, lip_mat="orange", lip_t=2)
    paint_mounded_drift(c, 19, 57, 12, crest_mat="yellow", crest_t=5, mid_mat="orange", mid_t=3, lip_mat="maple", lip_t=2)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(7, 59, 34, h=2, mat="ink", t=0)
    return c


# ── 7 & 8. mc-w04-tree-autumn-campus-maple-v2 & -v3 (64x64) ───────────────────


def build_tree_autumn_campus_maple_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Picturesque leaning library maple with low horizontal left shelf & granite rock."""
    c = MaterialCanvas(64, 64, ramps)

    deep_crimson = [("maple", 0), ("maple", 1), ("maple", 2), ("red", 2), ("red", 3)]
    scarlet_mid = [("maple", 1), ("maple", 2), ("red", 3), ("red", 4), ("orange", 4)]
    flame_crown = [("maple", 2), ("red", 3), ("red", 4), ("orange", 4), ("yellow", 4)]

    sculpt_stepped_lobe(c, 13, 25, 10, 6, deep_crimson, crevice=("maple", 0), jog_seed=2)
    sculpt_stepped_lobe(c, 50, 23, 10, 6, deep_crimson, crevice=("maple", 0), jog_seed=0)

    paint_stone_boulder(c, 11, 51, 10, 3, 5, moss_top=True, seed=271)
    thick_limb(c, [(29, 50, 4), (22, 55, 4), (18, 58, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(39, 50, 4), (47, 55, 4), (53, 58, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Right-rooted trunk leaning left-then-up-right with dramatic low left horizontal bough
    for y in range(36, 56):
        lean = int(round((y - 36) * 0.16))
        flare = max(0, (y - 47) // 2)
        xl, xr = 27 + lean - flare, 36 + lean + flare
        w = xr - xl + 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            c.P(x, y, "cedar" if fx < 0.25 else ("wood" if fx < 0.78 else "darkwood"), 4 if fx < 0.25 else (3 if fx < 0.55 else (2 if fx < 0.78 else 1)))

    thick_limb(c, [(28, 41, 5), (17, 35, 4), (8, 31, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(34, 37, 5), (44, 29, 4), (53, 24, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(36, 51, 4), (40, 57, 4), (42, 59, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    sculpt_stepped_lobe(c, 10, 30, 9, 6, flame_crown, crevice=("maple", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(c, 53, 27, 9, 7, deep_crimson, crevice=("maple", 0), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(c, 25, 27, 10, 6, scarlet_mid, crevice=("maple", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(c, 41, 25, 10, 6, scarlet_mid, crevice=("maple", 1), jog_seed=1, undercut_top=True)

    sculpt_stepped_lobe(c, 15, 18, 10, 6, flame_crown, crevice=("maple", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(c, 49, 15, 11, 6, scarlet_mid, crevice=("maple", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(c, 33, 16, 11, 6, flame_crown, crevice=("maple", 1), jog_seed=1, undercut_top=True)

    sculpt_stepped_lobe(c, 22, 10, 9, 5, flame_crown, crevice=("red", 2), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(c, 38, 8, 11, 5, flame_crown, crevice=("maple", 1), jog_seed=2, undercut_top=True)

    paint_tuft_block(c, 31, 3, 6, 2, "orange", 5)
    paint_tuft_block(c, 6, 26, 5, 2, "yellow", 4)

    paint_mounded_drift(c, 22, 57, 12, crest_mat="orange", crest_t=4, mid_mat="red", mid_t=3, lip_mat="maple", lip_t=2)
    paint_mounded_drift(c, 43, 56, 12, crest_mat="red", crest_t=4, mid_mat="maple", mid_t=2, lip_mat="maple", lip_t=1)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(9, 59, 46, h=2, mat="ink", t=0)
    return c


def build_tree_autumn_campus_maple_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Three-stem clump Japanese maple with fiery orange-gold to crimson tiered shelves."""
    c = MaterialCanvas(64, 64, ramps)

    deep_crimson = [("maple", 0), ("maple", 1), ("maple", 2), ("red", 2), ("red", 3)]
    scarlet_mid = [("maple", 1), ("maple", 2), ("red", 3), ("red", 4), ("orange", 4)]
    gold_flame = [("red", 2), ("red", 3), ("orange", 3), ("orange", 4), ("yellow", 5)]

    sculpt_stepped_lobe(c, 14, 24, 10, 6, deep_crimson, crevice=("maple", 0), jog_seed=0)
    sculpt_stepped_lobe(c, 50, 24, 10, 6, deep_crimson, crevice=("maple", 0), jog_seed=1)

    # Multi-stem 3-trunk clump rising from shared mossy root collar
    c.R(25, 52, 14, 5, "darkwood", 1)
    thick_limb(c, [(26, 52, 4), (20, 40, 4), (13, 28, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(31, 53, 5), (31, 39, 4), (30, 27, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(37, 52, 4), (43, 41, 4), (50, 29, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    thick_limb(c, [(25, 52, 4), (17, 56, 4), (10, 58, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(38, 52, 4), (46, 56, 4), (53, 58, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    sculpt_stepped_lobe(c, 10, 27, 9, 6, scarlet_mid, crevice=("maple", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(c, 54, 28, 9, 6, deep_crimson, crevice=("maple", 0), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(c, 24, 27, 9, 6, scarlet_mid, crevice=("maple", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(c, 40, 27, 9, 6, deep_crimson, crevice=("maple", 1), jog_seed=2, undercut_top=True)

    sculpt_stepped_lobe(c, 14, 15, 10, 6, gold_flame, crevice=("red", 2), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(c, 50, 17, 10, 6, scarlet_mid, crevice=("maple", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(c, 32, 17, 11, 6, scarlet_mid, crevice=("maple", 1), jog_seed=2, undercut_top=True)

    sculpt_stepped_lobe(c, 21, 8, 9, 5, gold_flame, crevice=("red", 2), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(c, 42, 9, 9, 5, scarlet_mid, crevice=("maple", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(c, 31, 6, 8, 4, gold_flame, crevice=("red", 2), jog_seed=2, undercut_top=True)

    stamp_pad(c, 28, 53, 6, 3, "moss", 4)
    paint_mounded_drift(c, 8, 56, 11, crest_mat="yellow", crest_t=4, mid_mat="orange", mid_t=3, lip_mat="red", lip_t=2)
    paint_mounded_drift(c, 26, 57, 12, crest_mat="orange", crest_t=4, mid_mat="red", mid_t=3, lip_mat="maple", lip_t=1)
    paint_mounded_drift(c, 44, 56, 11, crest_mat="red", crest_t=4, mid_mat="maple", mid_t=2, lip_mat="maple", lip_t=1)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(9, 59, 46, h=2, mat="ink", t=0)
    return c


# ── 9 & 10. mc-w04-tree-pond-weeping-willow-v2 & -v3 (64x64) ──────────────────


def build_tree_pond_weeping_willow_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Right-rooted S-leaning pond willow cascading over LEFT campus pond stones & water."""
    c = MaterialCanvas(64, 64, ramps)

    back_tones = [("foliage", 0), ("foliage", 1), ("green", 2), ("foliage", 3), ("foliage", 4)]
    emer_tones = [("foliage", 1), ("green", 2), ("foliage", 3), ("foliage", 4), ("foliage", 5)]
    sun_tones = [("foliage", 1), ("foliage", 3), ("foliage", 4), ("foliage", 5), ("moss", 5)]

    c.R(16, 17, 30, 12, "foliage", 1)
    for cx, y0, w, ln, sw in [
        (5, 21, 3, 26, -1),
        (10, 19, 4, 28, -1),
        (16, 22, 3, 25, -1),
        (22, 24, 3, 19, 0),
        (44, 23, 4, 22, 1),
        (50, 22, 4, 23, 1),
        (56, 24, 3, 19, 1),
    ]:
        draw_willow_curtain(c, cx, y0, w, ln, back_tones, sway_dir=sw)

    # Left-front campus pond granite boulders & blue water ripple edge (distinct layout, top-left 45-deg lit!)
    paint_stone_boulder(c, 7, 50, 11, 3, 5, moss_top=True, seed=281)
    paint_stone_boulder(c, 16, 48, 12, 4, 6, moss_top=True, seed=282)
    stamp_pad(c, 9, 56, 13, 3, "blue", 3)
    c.HL(10, 56, 8, "blue", 5)
    c.HL(12, 57, 6, "teal", 4)

    # Right-bank rooted gnarled willow trunk leaning left over the pond stones
    c.R(31, 52, 13, 5, "darkwood", 1)
    thick_limb(c, [(32, 50, 4), (27, 56, 4), (24, 58, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(37, 51, 4), (41, 57, 4), (44, 59, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(41, 49, 4), (48, 54, 4), (54, 58, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)

    for y in range(28, 54):
        lean = int(round((y - 28) * 0.16))
        flare = max(0, (y - 46) // 2)
        xl, xr = 28 + lean - flare, 38 + lean + flare
        w = xr - xl + 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            c.P(x, y, "cedar" if fx < 0.24 else ("wood" if fx < 0.80 else "darkwood"), 5 if fx < 0.24 else (3 if fx < 0.56 else (2 if fx < 0.80 else 1)))

    stamp_pad(c, 45, 55, 6, 3, "moss", 4)
    thick_limb(c, [(29, 31, 5), (19, 24, 4), (10, 20, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(36, 32, 5), (45, 26, 4), (52, 23, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    sculpt_tuft_lobe(c, 12, 19, 10, 6, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=283)
    sculpt_tuft_lobe(c, 51, 23, 10, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=284)
    sculpt_tuft_lobe(c, 21, 13, 11, 6, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=285)
    sculpt_tuft_lobe(c, 43, 17, 11, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=286)
    sculpt_tuft_lobe(c, 29, 9, 12, 6, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=287)

    for fx, fy, fw, fl, sw in [
        (4, 23, 3, 24, -1),
        (9, 24, 3, 25, -1),
        (15, 24, 3, 22, -1),
        (21, 24, 3, 18, 0),
        (26, 24, 3, 12, 0),
    ]:
        draw_willow_curtain(c, fx, fy, fw, fl, sun_tones, sway_dir=sw)

    for fx, fy, fw, fl, sw in [
        (40, 26, 3, 15, 0),
        (46, 27, 3, 20, 1),
        (52, 26, 3, 21, 1),
        (57, 26, 3, 16, 1),
    ]:
        draw_willow_curtain(c, fx, fy, fw, fl, emer_tones, sway_dir=sw)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(8, 59, 48, h=2, mat="ink", t=0)
    return c


def build_tree_pond_weeping_willow_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Split twin-bough pond willow flanked by mossy stepping boulders & broad twin crown."""
    c = MaterialCanvas(64, 64, ramps)

    back_tones = [("foliage", 0), ("foliage", 1), ("green", 2), ("foliage", 3), ("foliage", 4)]
    emer_tones = [("foliage", 1), ("green", 2), ("foliage", 3), ("foliage", 4), ("foliage", 5)]
    sun_tones = [("foliage", 1), ("foliage", 3), ("foliage", 4), ("foliage", 5), ("moss", 5)]

    c.R(15, 18, 34, 11, "foliage", 1)
    for cx, y0, w, ln, sw in [
        (6, 23, 3, 22, -1),
        (11, 21, 4, 26, 0),
        (17, 23, 3, 22, 0),
        (43, 23, 3, 22, 0),
        (49, 21, 4, 26, 1),
        (55, 23, 3, 22, 1),
    ]:
        draw_willow_curtain(c, cx, y0, w, ln, back_tones, sway_dir=sw)

    # Twin pond-edge granite boulders flanking front-left & front-right of the split willow roots
    paint_stone_boulder(c, 9, 51, 10, 3, 5, moss_top=True, seed=291)
    paint_stone_boulder(c, 44, 50, 11, 3, 6, moss_top=True, seed=292)
    stamp_pad(c, 35, 56, 11, 3, "blue", 3)
    c.HL(37, 56, 6, "blue", 5)

    c.R(25, 52, 13, 5, "darkwood", 1)
    for y in range(41, 55):
        flare = max(0, (y - 47) // 2)
        taper = max(0, 44 - y)
        xl, xr = 26 - flare + taper, 36 + flare - taper
        w = max(4, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            c.P(x, y, "cedar" if fx < 0.25 else ("wood" if fx < 0.80 else "darkwood"), 5 if fx < 0.25 else (3 if fx < 0.56 else (2 if fx < 0.80 else 1)))

    thick_limb(c, [(27, 43, 5), (19, 32, 4), (12, 23, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 43, 5), (43, 32, 4), (50, 24, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    thick_limb(c, [(26, 51, 4), (21, 57, 4), (18, 59, 3)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 51, 4), (41, 57, 4), (44, 59, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    stamp_pad(c, 29, 40, 5, 3, "moss", 4)

    # Twin-dome willow canopy with central hanging curtain veil
    sculpt_tuft_lobe(c, 11, 22, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=293)
    sculpt_tuft_lobe(c, 53, 22, 9, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=294)
    sculpt_tuft_lobe(c, 18, 13, 11, 6, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=295)
    sculpt_tuft_lobe(c, 46, 14, 11, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=296)
    sculpt_tuft_lobe(c, 32, 16, 10, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=297)
    sculpt_tuft_lobe(c, 21, 7, 9, 4, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=4, shd_t=2, seed=298)
    sculpt_tuft_lobe(c, 43, 8, 9, 4, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=299)

    for fx, fy, fw, fl, sw in [
        (4, 25, 3, 20, -1),
        (9, 25, 3, 23, -1),
        (15, 25, 3, 21, 0),
        (30, 21, 3, 16, 0),
    ]:
        draw_willow_curtain(c, fx, fy, fw, fl, sun_tones, sway_dir=sw)

    for fx, fy, fw, fl, sw in [
        (45, 25, 3, 21, 0),
        (51, 25, 3, 23, 1),
        (56, 25, 3, 19, 1),
    ]:
        draw_willow_curtain(c, fx, fy, fw, fl, emer_tones, sway_dir=sw)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(9, 59, 47, h=2, mat="ink", t=0)
    return c


# ── 11 & 12. mc-w04-bush-azalea-border-v2 & -v3 (32x32) ───────────────────────


def _paint_azalea_cluster(c: MaterialCanvas, x: int, y: int, *, bright: bool = True) -> None:
    """Paint a chunky 4x3 multi-petal pink azalea blossom cluster."""
    c.R(x, y, 4, 3, "pink", 4 if bright else 3)
    c.HL(x + 1, y, 3, "pink", 5 if bright else 4)
    if bright:
        c.R(x, y, 2, 2, "cream", 6)
        c.P(x + 2, y, "kinari", 5)
    else:
        c.R(x, y, 2, 2, "pink", 5)
    c.HL(x + 1, y + 2, 3, "pink", 2)
    c.P(x + 2, y + 1, "brick", 2)


def _paint_shrub_shadow_32(c: MaterialCanvas) -> None:
    """2-tone stepped contact shadow keeping fl <= 0.04 on 32x32 bushes."""
    c.HL(5, 28, 7, "ink", 1)
    c.HL(12, 28, 8, "ink", 0)
    c.HL(20, 28, 7, "ink", 1)
    c.HL(7, 29, 7, "ink", 1)
    c.HL(14, 29, 6, "ink", 0)
    c.HL(20, 29, 5, "ink", 1)


def build_bush_azalea_border_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Double-mounded asymmetric azalea shrub (taller left dome + lower right mound & curb stone)."""
    c = MaterialCanvas(32, 32, ramps)

    paint_stone_boulder(c, 4, 23, 7, 2, 3, moss_top=False, seed=301)
    c.R(13, 23, 7, 5, "wood", 2)
    c.R(13, 24, 2, 4, "cedar", 4)
    c.R(18, 24, 2, 4, "darkwood", 1)

    lobes = [
        (11, 10, 7, 6, True, False),
        (22, 15, 6, 5, True, False),
        (9, 19, 6, 5, True, True),
        (23, 21, 6, 5, False, True),
        (16, 21, 6, 5, False, True),
    ]
    for cx, cy, rx, ry, lit, cr in lobes:
        sculpt_foliage_lobe_32(
            c, cx, cy, rx, ry,
            hi=("foliage", 5), mid_hi=("foliage", 4), mid=("green", 3),
            sh=("foliage", 2), deep=("green", 0), crown_lit=lit, crevice_top=cr,
        )

    for ax, ay, br in [
        (8, 5, True),
        (14, 6, True),
        (5, 10, True),
        (11, 10, True),
        (16, 12, True),
        (21, 11, True),
        (5, 16, True),
        (11, 15, True),
        (16, 17, True),
        (22, 16, False),
        (9, 21, False),
        (15, 21, False),
        (22, 21, False),
    ]:
        _paint_azalea_cluster(c, ax, ay, bright=br)
    paint_tuft_block(c, 9, 13, 3, 2, "moss", 4)
    paint_tuft_block(c, 19, 14, 3, 2, "foliage", 4)
    paint_tuft_block(c, 12, 23, 3, 2, "foliage", 2)
    paint_tuft_block(c, 18, 24, 3, 2, "foliage", 1)
    paint_tuft_block(c, 22, 23, 3, 2, "foliage", 1)

    cleanup_confetti_and_selout(c)
    _paint_shrub_shadow_32(c)
    paint_tuft_block(c, 24, 27, 3, 2, "pink", 4)
    return c


def build_bush_azalea_border_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Three-lobed spreading campus azalea border shrub with right garden curb stone."""
    c = MaterialCanvas(32, 32, ramps)

    paint_stone_boulder(c, 21, 23, 7, 2, 3, moss_top=False, seed=302)
    c.R(11, 23, 8, 5, "wood", 2)
    c.R(11, 24, 2, 4, "cedar", 4)
    c.R(17, 24, 2, 4, "darkwood", 1)

    lobes = [
        (9, 14, 6, 5, True, False),
        (22, 11, 6, 5, True, False),
        (15, 9, 6, 5, True, False),
        (8, 21, 6, 5, True, True),
        (16, 20, 7, 5, False, True),
        (22, 19, 5, 4, False, True),
    ]
    for cx, cy, rx, ry, lit, cr in lobes:
        sculpt_foliage_lobe_32(
            c, cx, cy, rx, ry,
            hi=("foliage", 5), mid_hi=("moss", 4), mid=("green", 3),
            sh=("foliage", 2), deep=("green", 0), crown_lit=lit, crevice_top=cr,
        )

    for ax, ay, br in [
        (13, 5, True),
        (19, 7, True),
        (6, 11, True),
        (12, 10, True),
        (19, 12, True),
        (4, 17, True),
        (10, 16, True),
        (17, 16, False),
        (23, 15, False),
        (7, 21, False),
        (14, 21, False),
    ]:
        _paint_azalea_cluster(c, ax, ay, bright=br)

    cleanup_confetti_and_selout(c)
    _paint_shrub_shadow_32(c)
    paint_tuft_block(c, 4, 27, 3, 2, "pink", 4)
    return c


# ── Cell-Mask Enforcement & Sibling Distinctness Validation ───────────────────


BUILDERS = {
    "mc-w04-tree-quad-zelkova-v2": build_tree_quad_zelkova_v2,
    "mc-w04-tree-quad-zelkova-v3": build_tree_quad_zelkova_v3,
    "mc-w04-tree-campus-sakura-v2": build_tree_campus_sakura_v2,
    "mc-w04-tree-campus-sakura-v3": build_tree_campus_sakura_v3,
    "mc-w04-tree-avenue-ginkgo-v2": build_tree_avenue_ginkgo_v2,
    "mc-w04-tree-avenue-ginkgo-v3": build_tree_avenue_ginkgo_v3,
    "mc-w04-tree-autumn-campus-maple-v2": build_tree_autumn_campus_maple_v2,
    "mc-w04-tree-autumn-campus-maple-v3": build_tree_autumn_campus_maple_v3,
    "mc-w04-tree-pond-weeping-willow-v2": build_tree_pond_weeping_willow_v2,
    "mc-w04-tree-pond-weeping-willow-v3": build_tree_pond_weeping_willow_v3,
    "mc-w04-bush-azalea-border-v2": build_bush_azalea_border_v2,
    "mc-w04-bush-azalea-border-v3": build_bush_azalea_border_v3,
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
    # Also assert >= 25% pixel difference vs base & vs mirrored base so geometry is genuinely distinct!
    diff_ratio = float(np.any(var_arr != base_arr, axis=-1).sum()) / float((base_arr[:, :, 3] > 0).sum())
    flip_diff_ratio = float(np.any(var_arr != np.fliplr(base_arr), axis=-1).sum()) / float((base_arr[:, :, 3] > 0).sum())
    assert diff_ratio >= 0.25, f"{item_id}: insufficient geometric difference vs base ({diff_ratio:.2f})"
    assert flip_diff_ratio >= 0.25, f"{item_id}: insufficient geometric difference vs flipped base ({flip_diff_ratio:.2f})"
    return Image.fromarray(var_arr, mode="RGBA")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    catalog = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = catalog["batches"]["mc04_v01"]["items"]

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
        sib_diff = float(np.any(a != b, axis=-1).sum()) / float(max(1, (a[:, :, 3] > 0).sum()))
        assert sib_diff >= 0.25, f"{sibs[0]} vs {sibs[1]} insufficient geometric difference ({sib_diff:.2f})"
    print("Verified all 12 mc04_v01 sibling variants: exact basePng cell masks & distinct non-mirrored geometry.")


if __name__ == "__main__":
    main()
