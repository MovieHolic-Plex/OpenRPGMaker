#!/usr/bin/env python3
"""wf03_v01 generator: 12 palette-locked 3/4 sibling variant trees (-v2, -v3) for WF03.

Species covered (fable-city.json):
  1. wf-w03-tree-faron-kapok-v2 / -v3    (64x80, 4x5 tiles)
  2. wf-w03-tree-korok-willow-v2 / -v3   (64x64, 4x4 tiles)
  3. wf-w03-tree-cherry-satori-v2 / -v3  (64x64, 4x4 tiles)
  4. wf-w03-tree-akkala-crimson-v2 / -v3 (64x64, 4x4 tiles)
  5. wf-w03-tree-hyrule-beech-v2 / -v3   (48x64, 3x4 tiles)
  6. wf-w03-tree-twin-birch-v2 / -v3     (48x64, 3x4 tiles)

Craft rules enforced:
  - Sculpted from scratch with MaterialCanvas + PaletteRamps (zero horizontal flip/mirror).
  - Strict 45-deg top-left sunlight, Derek Yu v3.1 selective outlining (dk == 0.00),
    stepped 2-5px keyaki leaf tufts, zero #000000, binary alpha (av=0), pv=0.
  - fitsWhereBaseFits 16x16 cell-mask clearing against basePng + distinctness assertions.
"""
from __future__ import annotations

from collections import Counter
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
CAT_DIR = REPO_ROOT / "tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem"
OUT_DIR = Path(__file__).resolve().parent / "pieces"

ColorSpec = tuple[str, int]


# ── Shared Sculpting Primitives (Derek Yu v3.1 + OPRN v5) ────────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky leaf, moss, or bark cluster (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def paint_tuft_block(mc: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a chunky stepped pixel tuft (2-5px) with clipped diagonal corners when >=4x3."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            mc.P(x + dx, y + dy, mat, t)


def draw_tuft(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    mat: str,
    top_t: int,
    bot_t: int | None = None,
    *,
    crest_dx: int = 0,
) -> None:
    """Paint one chunky 3-5px stepped keyaki leaf/moss tuft (lit top crest + shaded belly)."""
    bt = max(0, top_t - 1) if bot_t is None else bot_t
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        trim_l = 1 if (dy in (0, h - 1) and w >= 4) else 0
        trim_r = 1 if (dy in (0, h - 1) and w >= 4) else 0
        if dy == 0 and crest_dx < 0 and w >= 5:
            trim_r = 2
        elif dy == 0 and crest_dx > 0 and w >= 5:
            trim_l = 2
        tone = top_t if dy < max(1, (h + 1) // 2) else bt
        for dx in range(trim_l, max(trim_l + 2, w - trim_r)):
            c.P(x0 + dx, y0 + dy, mat, tone)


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
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2), 1)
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
                elif frac <= 0.66:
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
        (-rx // 2, -ry // 2, 4, 2, top_t, main_mat),
        (-2, -ry + 2, 4, 2, top_t, main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), accent_mat or main_mat),
        (-rx // 2 + 1, 0, 4, 3, mid_t + (1 if top_t >= 5 else 0), main_mat),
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


def draw_curved_vine(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    width: int = 2,
    mat_l: str = "moss",
    mat_r: str = "foliage",
    lit_t: int = 4,
    shd_t: int = 1,
    tuft_at: tuple[int, int] | None = None,
) -> None:
    """Paint an organically swaying 2-3px moss liana vine."""
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        dy_tot = max(1, abs(y1 - y0))
        for s in range(dy_tot + 1):
            x = int(round(x0 + (x1 - x0) * s / dy_tot))
            y = int(round(y0 + (y1 - y0) * s / dy_tot))
            w = 2 if (width == 3 and idx == len(pts) - 2 and s > dy_tot - 3) else width
            c.P(x, y, mat_l, lit_t if idx == 0 else max(2, lit_t - 1))
            if w == 3:
                c.P(x + 1, y, mat_l, max(2, lit_t - 1))
            c.P(x + w - 1, y, mat_r, shd_t)
    if tuft_at is not None:
        stamp_pad(c, tuft_at[0] - 1, tuft_at[1], 4, 3, mat_l, lit_t)
        c.HL(tuft_at[0], tuft_at[1] + 2, 3, mat_r, shd_t)


def cleanup_confetti_and_selout(c: MaterialCanvas, foliage_mats: set[str] | None = None) -> None:
    """Remove isolated 1px confetti and apply Derek Yu v3.1 selective outline."""
    fmats = foliage_mats or {"foliage", "green", "moss", "midori"}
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
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink":
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in fmats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.44) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, min(tone, 2))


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
    """Sculpt a 3D stepped Keyaki foliage/blossom lobe out of chunky 3-5px tufts."""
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
            half_w = max(3, rx - 7)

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
                if diag <= -2.0:
                    mat, t = tones[4]
                elif diag <= -0.6:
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
        (-2, -ry + 1, 5, 2, tones[4]),
        (-rx + 2, -2, 4, 3, tones[3]),
        (1, -ry // 2 + 1, 5, 3, tones[3]),
        (-rx // 2, 1, 5, 3, tones[2]),
        (rx // 3 - 1, -2, 4, 3, tones[2]),
        (-3, ry // 2 - 1, 5, 2, tones[1]),
        (rx // 3 - 1, ry // 3, 4, 3, tones[1]),
    ]
    for ox, oy, tw, th, (tmat, tt) in tuft_specs:
        tx, ty = cx + ox, cy + oy
        if mc.on(tx + 1, ty + 1):
            paint_tuft_block(mc, tx, ty, tw, th, tmat, tt)


def paint_willow_limb(
    mc: MaterialCanvas,
    pts: list[tuple[int, int, int]],
    mat: str,
    *,
    lit_t: int,
    mid_t: int,
    shd_t: int,
    drk_t: int,
) -> None:
    """Paint a chunky 3-5px thick 3/4 branch or root with lit top-left & shaded bottom-right."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        horizontal = abs(x1 - x0) > abs(y1 - y0)
        for s in range(steps + 1):
            px = round(x0 + (x1 - x0) * s / steps)
            py = round(y0 + (y1 - y0) * s / steps)
            w = max(2, round(w0 + (w1 - w0) * s / steps))
            if horizontal:
                for k in range(w):
                    t = lit_t if k == 0 else mid_t if k < w - 1 else drk_t
                    mc.P(px, py + k, mat, t)
            else:
                for k in range(w):
                    t = lit_t if k == 0 else mid_t if k < w - 2 else shd_t if k == w - 2 else drk_t
                    mc.P(px + k, py, mat, t)


def draw_willow_curtain(
    mc: MaterialCanvas,
    x: int,
    y_top: int,
    width: int,
    length: int,
    tones: list[tuple[str, int]],
    *,
    sway_dir: int = 0,
) -> None:
    """Paint an organic stepped 2-4px drooping willow frond ribbon with gentle sway & leaf nodes."""
    for dy in range(length):
        shift = sway_dir if dy >= (length * 3) // 5 else 0
        w = width if dy < length - 4 else max(2, width - 1)
        bulge = 1 if (3 <= dy <= length - 6 and (dy % 6 in (0, 1))) else 0
        py = y_top + dy
        for dx in range(-bulge if sway_dir <= 0 else 0, w + (bulge if sway_dir > 0 else 0)):
            px = x + shift + dx
            is_left = dx <= (0 if bulge == 0 or sway_dir > 0 else -1)
            if dy < 3:
                mat, t = tones[3] if is_left else tones[2]
            elif dy < length - 4:
                mat, t = (
                    tones[3]
                    if (is_left and bulge)
                    else (tones[2] if is_left else (tones[1] if dx < w - 1 else tones[0]))
                )
            else:
                mat, t = tones[1] if is_left else tones[0]
            mc.P(px, py, mat, t)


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
    """Paint an organic 3/4 mounded petal/moss drift cushion (>=3px thick)."""
    mc.HL(x + 2, y, max(3, w - 4), crest_mat, crest_t)
    mc.HL(x + 1, y + 1, w - 2, mid_mat, mid_t)
    mc.HL(x + 1, y + 1, max(2, (w - 2) // 2), crest_mat, crest_t)
    mc.HL(x, y + 2, w, lip_mat, lip_t)
    mc.HL(x, y + 2, 2, mid_mat, mid_t)


# ── 1 & 2: wf-w03-tree-faron-kapok-v2 & -v3 (64x80) ──────────────────────────


def build_faron_kapok_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Right-rooted leaning Faron kapok with dramatic extended left moss-vine arm."""
    c = MaterialCanvas(64, 80, ramps)

    # Rear shaded rainforest pockets
    sculpt_tuft_lobe(c, 16, 33, 11, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=101)
    sculpt_tuft_lobe(c, 46, 36, 11, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=102)

    # Back asymmetric buttress root fins + fern clusters
    thick_limb(c, [(29, 53, 5), (19, 63, 5), (9, 71, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(40, 54, 5), (48, 64, 5), (55, 72, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    stamp_pad(c, 8, 66, 6, 3, "green", 3)
    stamp_pad(c, 7, 68, 4, 2, "foliage", 4)
    stamp_pad(c, 49, 67, 6, 3, "green", 2)
    stamp_pad(c, 51, 69, 4, 2, "foliage", 3)

    # Wide asymmetric upper kapok arms: sweeping high left arm + lower right limb
    thick_limb(c, [(28, 42, 6), (17, 32, 5), (8, 27, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(35, 45, 6), (45, 38, 5), (54, 33, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # Leaning trunk (base shifted right x=28..43, leaning up-left to x=23..36)
    for y in range(36, 76):
        lean = int(round((y - 36) * 0.14))
        tf = max(0.0, (y - 49) / 25.0)
        xl = int(round(23 + lean - 5 * tf))
        xr = int(round(36 + lean + 5 * tf))
        w = max(4, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = (y // 5 + x // 3) % 3
            if fx < 0.24:
                c.P(x, y, "cedar" if plate == 0 else "wood", 5 if fx < 0.14 else 4)
            elif fx < 0.52:
                c.P(x, y, "wood", 4 if plate == 1 else 3)
            elif fx < 0.78:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood" if fx > 0.88 else "wood", 1)

    c.R(31, 44, 2, 16, "wood", 1)
    c.R(36, 43, 2, 20, "darkwood", 1)
    c.R(22, 67, 8, 9, "darkwood", 0)
    c.R(39, 67, 7, 9, "darkwood", 0)

    # Front buttress root fins with distinct left sweeping anchor & mossy root-arch
    thick_limb(c, [(28, 54, 6), (21, 65, 6), (14, 73, 5), (12, 76, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(34, 56, 5), (33, 67, 5), (32, 76, 6)], "wood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(39, 55, 6), (44, 65, 5), (49, 74, 5), (51, 76, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)

    stamp_pad(c, 25, 45, 5, 4, "moss", 4)
    stamp_pad(c, 19, 72, 6, 4, "foliage", 3)
    stamp_pad(c, 20, 71, 4, 3, "moss", 4)
    stamp_pad(c, 39, 72, 6, 4, "green", 1)
    stamp_pad(c, 31, 63, 5, 3, "moss", 3)

    # Staggered hanging moss lianas (long twin curtain on extended left bough, single heavy vine on right)
    draw_curved_vine(c, [(6, 31), (7, 45), (6, 58)], width=3, mat_l="moss", mat_r="foliage", lit_t=5, tuft_at=(6, 45))
    draw_curved_vine(c, [(13, 33), (12, 43), (13, 53)], width=2, mat_l="foliage", mat_r="green", lit_t=4, tuft_at=(12, 43))
    draw_curved_vine(c, [(45, 38), (46, 48), (45, 56)], width=2, mat_l="moss", mat_r="foliage", lit_t=4, tuft_at=(45, 47))
    draw_curved_vine(c, [(53, 36), (54, 46), (53, 54)], width=3, mat_l="moss", mat_r="green", lit_t=3, tuft_at=(53, 45))

    # Asymmetric 4-tier emerald kapok crown peaking on upper-left-center
    sculpt_tuft_lobe(c, 10, 27, 9, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=111)
    sculpt_tuft_lobe(c, 53, 33, 10, 7, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=112)
    sculpt_tuft_lobe(c, 30, 34, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=113)

    sculpt_tuft_lobe(c, 15, 18, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=114)
    sculpt_tuft_lobe(c, 47, 23, 12, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=115)
    sculpt_tuft_lobe(c, 31, 23, 11, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=116)

    sculpt_tuft_lobe(c, 20, 10, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=117)
    sculpt_tuft_lobe(c, 42, 14, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=118)
    sculpt_tuft_lobe(c, 27, 6, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=119)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(8, 72, 8, h=2, mat="ink", t=0)
    c.foot_shadow(49, 73, 8, h=2, mat="ink", t=0)
    c.foot_shadow(12, 76, 41, h=2, mat="ink", t=0)
    return c


def build_faron_kapok_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-forked mega-limb Faron kapok with deep crown cleft & wide tripod buttresses."""
    c = MaterialCanvas(64, 80, ramps)

    # Rear shaded rainforest canopy pockets
    sculpt_tuft_lobe(c, 21, 35, 11, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=131)
    sculpt_tuft_lobe(c, 43, 34, 11, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=132)

    # Back wide buttress fins & jungle fern pockets
    thick_limb(c, [(24, 53, 5), (15, 63, 5), (8, 72, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 52, 5), (46, 62, 5), (54, 71, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    stamp_pad(c, 10, 67, 6, 3, "green", 3)
    stamp_pad(c, 8, 69, 4, 2, "foliage", 4)
    stamp_pad(c, 48, 66, 6, 3, "green", 2)
    stamp_pad(c, 51, 68, 4, 2, "foliage", 3)

    # Y-diverging twin primary trunk-boughs splitting at y=46!
    thick_limb(c, [(27, 48, 7), (20, 38, 6), (13, 28, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(33, 48, 7), (41, 38, 6), (50, 29, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # Sturdy lower trunk column (x=22..37, y=45..75)
    for y in range(44, 76):
        tf = max(0.0, (y - 50) / 24.0)
        xl, xr = int(round(23 - 5 * tf)), int(round(37 + 6 * tf))
        w = max(4, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = (y // 4 + x // 3) % 3
            if fx < 0.25:
                c.P(x, y, "cedar" if plate == 0 else "wood", 5 if fx < 0.14 else 4)
            elif fx < 0.54:
                c.P(x, y, "wood", 4 if plate == 1 else 3)
            elif fx < 0.80:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood" if fx > 0.88 else "wood", 1)

    c.R(29, 46, 3, 15, "darkwood", 1)
    c.R(18, 67, 7, 9, "darkwood", 0)
    c.R(35, 67, 8, 9, "darkwood", 0)

    # Sweeping tripod front buttress fins
    thick_limb(c, [(25, 55, 6), (19, 65, 6), (14, 74, 5), (13, 76, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(30, 56, 6), (28, 67, 5), (26, 76, 6)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 54, 6), (42, 65, 6), (48, 73, 5), (50, 76, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)

    # Velvety moss saddle in the Y-crotch & lush root ferns
    stamp_pad(c, 27, 44, 6, 4, "moss", 4)
    stamp_pad(c, 28, 43, 4, 2, "moss", 5)
    stamp_pad(c, 19, 72, 6, 4, "foliage", 3)
    stamp_pad(c, 34, 72, 7, 4, "moss", 3)
    stamp_pad(c, 35, 71, 4, 2, "foliage", 4)

    # 5 hanging moss lianas including a central vine dangling from the twin-crown bridge
    draw_curved_vine(c, [(8, 32), (7, 43), (8, 53)], width=2, mat_l="moss", mat_r="foliage", lit_t=5, tuft_at=(7, 42))
    draw_curved_vine(c, [(17, 35), (18, 45), (17, 54)], width=3, mat_l="foliage", mat_r="green", lit_t=4, tuft_at=(18, 44))
    draw_curved_vine(c, [(31, 31), (31, 40)], width=2, mat_l="moss", mat_r="foliage", lit_t=4)
    draw_curved_vine(c, [(44, 35), (43, 46), (44, 56)], width=3, mat_l="moss", mat_r="foliage", lit_t=4, tuft_at=(43, 45))
    draw_curved_vine(c, [(55, 32), (56, 43), (55, 52)], width=2, mat_l="moss", mat_r="green", lit_t=3, tuft_at=(56, 42))

    # Twin-crowned rainforest tiers with visible sky/shadow saddle notch at top center
    sculpt_tuft_lobe(c, 11, 28, 9, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=141)
    sculpt_tuft_lobe(c, 53, 29, 9, 7, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=142)
    sculpt_tuft_lobe(c, 25, 31, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=143)
    sculpt_tuft_lobe(c, 38, 31, 10, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=1, seed=144)

    sculpt_tuft_lobe(c, 16, 19, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=145)
    sculpt_tuft_lobe(c, 47, 20, 12, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=146)
    sculpt_tuft_lobe(c, 32, 22, 10, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=147)

    sculpt_tuft_lobe(c, 20, 9, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=148)
    sculpt_tuft_lobe(c, 43, 10, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=149)
    sculpt_tuft_lobe(c, 32, 13, 9, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=150)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(7, 73, 8, h=2, mat="ink", t=0)
    c.foot_shadow(50, 72, 8, h=2, mat="ink", t=0)
    c.foot_shadow(12, 76, 40, h=2, mat="ink", t=0)
    return c


# ── 3 & 4: wf-w03-tree-korok-willow-v2 & -v3 (64x64) ─────────────────────────


def build_korok_willow_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): S-leaning Korok willow with elevated left-bend lantern knot & long left cascade."""
    mc = MaterialCanvas(64, 64, ramps)

    back_tones = [("foliage", 1), ("midori", 1), ("midori", 2), ("midori", 3), ("midori", 4)]
    sage_tones = [("midori", 1), ("midori", 2), ("midori", 4), ("midori", 5), ("midori", 6)]
    emer_tones = [("foliage", 1), ("foliage", 2), ("midori", 3), ("foliage", 4), ("midori", 6)]

    # Deep background under-canopy & rear willow curtains
    mc.R(17, 18, 28, 13, "foliage", 1)
    for cx, y0, w, ln, sw in [
        (6, 22, 3, 26, -1),
        (10, 20, 4, 30, -1),
        (15, 22, 3, 27, -1),
        (20, 24, 3, 19, 0),
        (42, 25, 3, 18, 0),
        (47, 23, 4, 24, 1),
        (52, 22, 4, 25, 1),
        (56, 25, 3, 19, 1),
    ]:
        draw_willow_curtain(mc, cx, y0, w, ln, back_tones, sway_dir=sw)

    # Right-anchored root base & flaring buttresses
    mc.R(27, 53, 15, 5, "darkwood", 1)
    mc.R(29, 57, 11, 3, "ink", 0)
    paint_willow_limb(mc, [(29, 50, 4), (22, 55, 4), (14, 58, 3)], "wood", lit_t=5, mid_t=3, shd_t=2, drk_t=1)
    paint_willow_limb(mc, [(32, 52, 4), (27, 57, 4), (24, 60, 3)], "wood", lit_t=5, mid_t=4, shd_t=2, drk_t=1)
    paint_willow_limb(mc, [(36, 52, 4), (40, 57, 4), (43, 60, 3)], "wood", lit_t=4, mid_t=3, shd_t=2, drk_t=1)
    paint_willow_limb(mc, [(39, 50, 4), (45, 55, 4), (50, 58, 3)], "wood", lit_t=4, mid_t=2, shd_t=1, drk_t=0)

    paint_tuft_block(mc, 15, 56, 4, 2, "moss", 4)
    paint_tuft_block(mc, 23, 55, 4, 2, "teal", 3)
    paint_tuft_block(mc, 44, 54, 4, 2, "moss", 3)
    paint_tuft_block(mc, 46, 58, 5, 2, "teal", 3)

    # Leaning gnarled trunk (leaning up-left from x=28..41 at base to x=24..36 at top)
    for y in range(26, 55):
        lean = int(round((y - 26) * 0.16))
        flare = max(0, (y - 46) // 2)
        lx = 24 + lean - flare
        rx = 36 + lean + flare
        span = rx - lx + 1
        for i in range(span):
            px = lx + i
            ridge = ((px - 22) // 3) % 3
            if i <= 1:
                t = 5 if y < 44 else 4
            elif i < span // 2:
                t = 4 if ridge != 1 else 3
            elif i < span - 2:
                t = 3 if ridge == 0 else 2
            else:
                t = 1
            mc.P(px, y, "wood", t)

    mc.R(30, 28, 2, 7, "wood", 1)
    mc.R(35, 48, 2, 7, "wood", 1)
    paint_tuft_block(mc, 35, 34, 4, 4, "moss", 3)

    # Asymmetric boughs: high left arm + lower right gnarled elbow
    paint_willow_limb(mc, [(25, 29, 4), (18, 23, 4), (11, 20, 3)], "wood", lit_t=5, mid_t=3, shd_t=2, drk_t=1)
    paint_willow_limb(mc, [(34, 32, 4), (43, 27, 4), (50, 24, 3)], "wood", lit_t=4, mid_t=2, shd_t=1, drk_t=0)

    # Lantern-lit hollow knot shifted higher & left on the trunk bend (x=25..35, y=35..47)
    mc.HL(27, 35, 6, "wood", 4)
    mc.HL(26, 36, 8, "wood", 4)
    mc.R(25, 37, 10, 9, "wood", 2)
    mc.R(25, 37, 2, 8, "wood", 5)
    mc.R(34, 38, 2, 8, "wood", 1)
    mc.HL(28, 37, 4, "darkwood", 0)
    mc.R(27, 38, 7, 7, "darkwood", 1)
    mc.HL(27, 38, 6, "darkwood", 0)
    mc.R(32, 39, 2, 6, "cha", 4)
    mc.HL(27, 45, 7, "cha", 5)
    mc.HL(26, 46, 8, "cha", 3)
    mc.HL(27, 47, 6, "wood", 1)
    mc.R(29, 38, 2, 1, "kuro", 3)
    mc.R(28, 39, 4, 2, "kuro", 2)
    mc.R(28, 41, 4, 3, "orange", 4)
    mc.R(29, 41, 2, 2, "yellow", 5)
    mc.R(28, 44, 4, 1, "cha", 3)

    # Asymmetric 7-lobe stepped willow canopy (higher left-center peak)
    sculpt_stepped_lobe(mc, 16, 16, 11, 8, back_tones, crevice=("foliage", 0), jog_seed=2)
    sculpt_stepped_lobe(mc, 46, 19, 11, 8, back_tones, crevice=("foliage", 0), jog_seed=1)
    sculpt_stepped_lobe(mc, 11, 23, 9, 7, sage_tones, crevice=("midori", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(mc, 51, 27, 9, 7, emer_tones, crevice=("foliage", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(mc, 22, 18, 11, 8, sage_tones, crevice=("midori", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 41, 22, 11, 8, emer_tones, crevice=("foliage", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(mc, 28, 10, 13, 7, sage_tones, crevice=("midori", 1), jog_seed=2, undercut_top=True)

    paint_tuft_block(mc, 19, 4, 5, 2, "midori", 6)
    paint_tuft_block(mc, 24, 3, 6, 2, "moss", 5)
    paint_tuft_block(mc, 12, 10, 5, 3, "midori", 6)
    paint_tuft_block(mc, 14, 14, 5, 3, "moss", 5)

    # Front-draping curtains with longer weeping left cascade & shorter right opening
    for fx, fy, fw, fl, sw in [
        (4, 25, 3, 23, -1),
        (8, 26, 3, 26, -1),
        (13, 27, 3, 23, -1),
        (18, 26, 3, 18, 0),
        (22, 25, 3, 9, 0),
    ]:
        draw_willow_curtain(mc, fx, fy, fw, fl, sage_tones, sway_dir=sw)
    for fx, fy, fw, fl, sw in [
        (37, 27, 3, 10, 0),
        (41, 28, 3, 18, 0),
        (46, 29, 3, 20, 1),
        (51, 29, 3, 21, 1),
        (56, 28, 3, 16, 1),
    ]:
        draw_willow_curtain(mc, fx, fy, fw, fl, emer_tones, sway_dir=sw)

    mc.foot_shadow(13, 59, 38, h=2, mat="ink", t=0)
    mc.foot_shadow(20, 61, 26, h=1, mat="ink", t=1)
    return mc


def build_korok_willow_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Split-bough ancient Korok willow with low root-cavern lantern hollow."""
    mc = MaterialCanvas(64, 64, ramps)

    back_tones = [("foliage", 1), ("midori", 1), ("midori", 2), ("midori", 3), ("midori", 4)]
    sage_tones = [("midori", 1), ("midori", 2), ("midori", 4), ("midori", 5), ("midori", 6)]
    emer_tones = [("foliage", 1), ("foliage", 2), ("midori", 3), ("foliage", 4), ("midori", 6)]

    mc.R(18, 19, 28, 13, "foliage", 1)
    for cx, y0, w, ln, sw in [
        (7, 24, 3, 21, -1),
        (11, 22, 4, 26, 0),
        (16, 24, 3, 23, 0),
        (22, 25, 3, 15, 0),
        (40, 24, 3, 16, 0),
        (45, 22, 4, 27, 1),
        (50, 20, 4, 29, 1),
        (55, 23, 3, 24, 1),
    ]:
        draw_willow_curtain(mc, cx, y0, w, ln, back_tones, sway_dir=sw)

    # Wide root base & 5 gnarled spreading roots
    mc.R(23, 52, 17, 6, "darkwood", 1)
    mc.R(25, 57, 13, 3, "ink", 0)
    paint_willow_limb(mc, [(24, 49, 4), (18, 54, 4), (12, 58, 3)], "wood", lit_t=5, mid_t=3, shd_t=2, drk_t=1)
    paint_willow_limb(mc, [(27, 52, 4), (22, 57, 4), (19, 60, 3)], "wood", lit_t=5, mid_t=4, shd_t=2, drk_t=1)
    paint_willow_limb(mc, [(36, 52, 4), (41, 57, 4), (44, 60, 3)], "wood", lit_t=4, mid_t=3, shd_t=2, drk_t=1)
    paint_willow_limb(mc, [(38, 49, 4), (45, 54, 4), (50, 58, 3)], "wood", lit_t=4, mid_t=2, shd_t=1, drk_t=0)

    # Bowed trunk leaning left-to-right upward & bifurcating into 3 distinct upper boughs
    for y in range(30, 54):
        lean = int(round((54 - y) * 0.13))
        flare = max(0, (y - 45) // 2)
        lx = 24 + lean - flare
        rx = 37 + lean + flare
        span = rx - lx + 1
        for i in range(span):
            px = lx + i
            ridge = ((px - 23) // 3) % 3
            if i <= 1:
                t = 5 if y < 45 else 4
            elif i < span // 2:
                t = 4 if ridge != 1 else 3
            elif i < span - 2:
                t = 3 if ridge == 0 else 2
            else:
                t = 1
            mc.P(px, y, "wood", t)

    paint_willow_limb(mc, [(27, 33, 5), (19, 27, 4), (12, 23, 3)], "wood", lit_t=5, mid_t=3, shd_t=2, drk_t=1)
    paint_willow_limb(mc, [(32, 31, 4), (31, 24, 3)], "wood", lit_t=4, mid_t=3, shd_t=2, drk_t=1)
    paint_willow_limb(mc, [(36, 32, 5), (44, 26, 4), (51, 22, 3)], "wood", lit_t=4, mid_t=2, shd_t=1, drk_t=0)

    paint_tuft_block(mc, 25, 34, 4, 4, "moss", 4)
    paint_tuft_block(mc, 14, 56, 4, 2, "moss", 4)
    paint_tuft_block(mc, 17, 58, 4, 2, "teal", 3)
    paint_tuft_block(mc, 45, 56, 4, 2, "midori", 3)

    # Low root-crotch cavern hollow with warm lantern glow spilling onto ground sill (x=27..37, y=41..54)
    mc.HL(29, 41, 6, "wood", 4)
    mc.HL(28, 42, 8, "wood", 4)
    mc.R(27, 43, 10, 10, "wood", 2)
    mc.R(27, 43, 2, 9, "wood", 5)
    mc.R(36, 44, 2, 9, "wood", 1)
    mc.HL(30, 43, 4, "darkwood", 0)
    mc.R(29, 44, 7, 8, "darkwood", 1)
    mc.HL(29, 44, 6, "darkwood", 0)
    mc.R(34, 45, 2, 7, "cha", 4)
    mc.HL(28, 52, 8, "cha", 5)
    mc.HL(27, 53, 9, "cha", 3)
    mc.HL(28, 54, 7, "wood", 1)
    mc.R(31, 45, 2, 1, "kuro", 3)
    mc.R(30, 46, 4, 2, "kuro", 2)
    mc.R(30, 48, 4, 3, "orange", 4)
    mc.R(31, 48, 2, 2, "yellow", 5)
    mc.R(30, 51, 4, 1, "cha", 3)

    # Broad twin-crested 8-lobe willow canopy
    sculpt_stepped_lobe(mc, 17, 18, 11, 8, back_tones, crevice=("foliage", 0), jog_seed=0)
    sculpt_stepped_lobe(mc, 46, 17, 11, 8, back_tones, crevice=("foliage", 0), jog_seed=2)
    sculpt_stepped_lobe(mc, 12, 26, 9, 7, emer_tones, crevice=("foliage", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 51, 25, 9, 7, emer_tones, crevice=("foliage", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(mc, 23, 21, 10, 7, sage_tones, crevice=("midori", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(mc, 40, 20, 11, 8, sage_tones, crevice=("midori", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(mc, 22, 11, 11, 7, sage_tones, crevice=("midori", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 38, 11, 11, 7, emer_tones, crevice=("foliage", 1), jog_seed=0, undercut_top=True)

    paint_tuft_block(mc, 16, 5, 5, 2, "midori", 6)
    paint_tuft_block(mc, 21, 4, 5, 2, "moss", 5)
    paint_tuft_block(mc, 33, 5, 5, 2, "midori", 6)
    paint_tuft_block(mc, 11, 12, 4, 3, "moss", 5)

    for fx, fy, fw, fl, sw in [
        (5, 28, 3, 17, -1),
        (9, 29, 3, 20, -1),
        (14, 28, 3, 19, 0),
        (19, 27, 3, 15, 0),
        (24, 26, 3, 10, 0),
    ]:
        draw_willow_curtain(mc, fx, fy, fw, fl, sage_tones, sway_dir=sw)
    for fx, fy, fw, fl, sw in [
        (37, 26, 3, 11, 0),
        (42, 27, 3, 19, 0),
        (47, 27, 3, 23, 1),
        (52, 27, 3, 24, 1),
        (56, 26, 3, 19, 1),
    ]:
        draw_willow_curtain(mc, fx, fy, fw, fl, emer_tones, sway_dir=sw)

    mc.foot_shadow(12, 59, 40, h=2, mat="ink", t=0)
    mc.foot_shadow(18, 61, 28, h=1, mat="ink", t=1)
    return mc


# ── 5 & 6: wf-w03-tree-cherry-satori-v2 & -v3 (64x64) ─────────────────────────


def build_cherry_satori_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Bonsai-curved right-sweeping Satori cherry with cascading left blossom tier."""
    mc = MaterialCanvas(64, 64, ramps)

    back_blossom = [("brick", 1), ("pink", 1), ("pink", 2), ("pink", 3), ("pink", 4)]
    mid_blossom = [("pink", 1), ("pink", 2), ("pink", 3), ("pink", 4), ("pink", 5)]
    crown_blossom = [("pink", 1), ("pink", 2), ("pink", 4), ("pink", 5), ("kinari", 5)]

    mc.R(17, 17, 30, 14, "pink", 1)
    sculpt_stepped_lobe(mc, 14, 24, 10, 7, back_blossom, crevice=("brick", 1), jog_seed=2)
    sculpt_stepped_lobe(mc, 49, 21, 10, 7, back_blossom, crevice=("brick", 1), jog_seed=0)
    sculpt_stepped_lobe(mc, 34, 18, 13, 8, back_blossom, crevice=("brick", 1), jog_seed=1)

    # Left-of-center root collar & wide spreading cedar roots
    mc.R(23, 53, 12, 5, "wood", 1)
    mc.R(23, 57, 12, 3, "ink", 0)
    paint_willow_limb(mc, [(24, 50, 4), (17, 55, 4), (11, 58, 3)], "cedar", lit_t=5, mid_t=3, shd_t=2, drk_t=0)
    paint_willow_limb(mc, [(27, 52, 4), (23, 57, 4), (20, 60, 3)], "cedar", lit_t=5, mid_t=4, shd_t=2, drk_t=1)
    paint_willow_limb(mc, [(31, 52, 4), (36, 57, 4), (40, 60, 3)], "cedar", lit_t=4, mid_t=3, shd_t=1, drk_t=0)
    paint_willow_limb(mc, [(33, 49, 4), (41, 54, 4), (48, 57, 3)], "cedar", lit_t=4, mid_t=2, shd_t=1, drk_t=0)

    # Curved trunk sweeping gracefully right as it rises (y=31..54)
    for y in range(31, 55):
        curve = int(round((54 - y) * 0.22))
        flare = max(0, (y - 47) // 2)
        lx = 24 + curve - flare
        rx = 33 + curve + flare
        span = rx - lx + 1
        band_dark = y % 5 == 1
        for i in range(span):
            px = lx + i
            t = (
                5
                if i == 0
                else (4 if not band_dark else 3)
                if i < 3
                else (3 if not band_dark else 2)
                if i < span - 3
                else (2 if not band_dark else 1)
                if i < span - 1
                else 0
            )
            mc.P(px, y, "cedar", t)

    mc.R(28, 39, 3, 2, "cedar", 1)
    mc.R(27, 46, 3, 2, "cedar", 1)
    mc.R(25, 50, 3, 2, "cedar", 4)

    # Long lower-left cascading bough + high right-sweeping crown boughs
    paint_willow_limb(mc, [(28, 38, 5), (19, 33, 4), (11, 29, 3)], "cedar", lit_t=5, mid_t=3, shd_t=1, drk_t=0)
    paint_willow_limb(mc, [(33, 33, 4), (32, 25, 4)], "cedar", lit_t=4, mid_t=3, shd_t=1, drk_t=0)
    paint_willow_limb(mc, [(36, 34, 5), (44, 29, 4), (51, 24, 3)], "cedar", lit_t=4, mid_t=2, shd_t=1, drk_t=0)

    # Asymmetric 7-lobe pink-and-cream blossom clouds
    sculpt_stepped_lobe(mc, 10, 29, 9, 6, mid_blossom, crevice=("pink", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 52, 26, 9, 7, mid_blossom, crevice=("brick", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(mc, 18, 21, 11, 8, crown_blossom, crevice=("pink", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(mc, 45, 19, 11, 8, mid_blossom, crevice=("pink", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 31, 24, 10, 6, mid_blossom, crevice=("pink", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(mc, 25, 13, 11, 7, crown_blossom, crevice=("pink", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 36, 10, 12, 7, crown_blossom, crevice=("pink", 1), jog_seed=0, undercut_top=True)

    for tx, ty, tw, th, mat, tt in [
        (28, 4, 6, 2, "cream", 6),
        (33, 4, 5, 2, "kinari", 5),
        (17, 7, 5, 2, "cream", 6),
        (21, 8, 5, 3, "kinari", 5),
        (10, 15, 5, 3, "cream", 6),
        (13, 18, 5, 3, "pink", 5),
        (5, 25, 4, 3, "kinari", 5),
        (39, 13, 5, 3, "pink", 5),
    ]:
        paint_tuft_block(mc, tx, ty, tw, th, mat, tt)

    for tx, ty, tw, th, mat, tt in [
        (6, 33, 5, 2, "pink", 2),
        (15, 28, 4, 2, "pink", 3),
        (29, 29, 5, 2, "pink", 2),
        (43, 27, 5, 2, "pink", 2),
        (51, 32, 4, 2, "pink", 1),
    ]:
        paint_tuft_block(mc, tx, ty, tw, th, mat, tt)

    # Rearranged petal drifts & moss tufts
    paint_tuft_block(mc, 16, 55, 4, 2, "moss", 4)
    paint_tuft_block(mc, 39, 55, 5, 2, "moss", 3)
    paint_mounded_drift(mc, 8, 56, 8, crest_mat="cream", crest_t=6, mid_mat="pink", mid_t=4, lip_mat="pink", lip_t=2)
    paint_mounded_drift(mc, 22, 57, 9, crest_mat="kinari", crest_t=5, mid_mat="pink", mid_t=4, lip_mat="pink", lip_t=2)
    paint_mounded_drift(mc, 35, 58, 7, crest_mat="cream", crest_t=6, mid_mat="pink", mid_t=3, lip_mat="pink", lip_t=2)
    paint_mounded_drift(mc, 45, 56, 8, crest_mat="pink", crest_t=5, mid_mat="pink", mid_t=3, lip_mat="pink", lip_t=2)

    mc.foot_shadow(9, 59, 43, h=2, mat="ink", t=0)
    mc.foot_shadow(20, 61, 23, h=1, mat="ink", t=1)
    return mc


def build_cherry_satori_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Low twin-forked Satori cherry with wide split cedar trunks & twin-peaked blossom crown."""
    mc = MaterialCanvas(64, 64, ramps)

    back_blossom = [("brick", 1), ("pink", 1), ("pink", 2), ("pink", 3), ("pink", 4)]
    mid_blossom = [("pink", 1), ("pink", 2), ("pink", 3), ("pink", 4), ("pink", 5)]
    crown_blossom = [("pink", 1), ("pink", 2), ("pink", 4), ("pink", 5), ("kinari", 5)]

    mc.R(16, 17, 32, 13, "pink", 1)
    sculpt_stepped_lobe(mc, 16, 21, 11, 7, back_blossom, crevice=("brick", 1), jog_seed=0)
    sculpt_stepped_lobe(mc, 47, 22, 11, 7, back_blossom, crevice=("brick", 1), jog_seed=2)
    sculpt_stepped_lobe(mc, 32, 20, 11, 7, back_blossom, crevice=("brick", 1), jog_seed=1)

    # Broad sturdy base collar (x=25..39, y=42..55) bifurcating low at y=42!
    mc.R(25, 53, 14, 5, "wood", 1)
    mc.R(25, 57, 14, 3, "ink", 0)
    paint_willow_limb(mc, [(26, 50, 4), (19, 55, 4), (13, 58, 3)], "cedar", lit_t=5, mid_t=3, shd_t=2, drk_t=0)
    paint_willow_limb(mc, [(29, 52, 4), (25, 57, 4), (22, 60, 3)], "cedar", lit_t=5, mid_t=4, shd_t=2, drk_t=1)
    paint_willow_limb(mc, [(33, 53, 3), (33, 59, 3)], "cedar", lit_t=4, mid_t=3, shd_t=1, drk_t=0)
    paint_willow_limb(mc, [(36, 52, 4), (40, 57, 4), (43, 60, 3)], "cedar", lit_t=4, mid_t=3, shd_t=1, drk_t=0)
    paint_willow_limb(mc, [(38, 50, 4), (45, 55, 4), (51, 58, 3)], "cedar", lit_t=4, mid_t=2, shd_t=1, drk_t=0)

    for y in range(41, 55):
        flare = max(0, (y - 46) // 2)
        lx, rx = 26 - flare, 38 + flare
        span = rx - lx + 1
        band_dark = y % 4 == 0
        for i in range(span):
            t = 5 if i <= 1 else (4 if not band_dark else 3) if i < 5 else (3 if not band_dark else 2) if i < span - 3 else 1
            mc.P(lx + i, y, "cedar", t)

    # Twin diverging cedar trunks framing an open V-crotch under the central blossom apron
    paint_willow_limb(mc, [(27, 43, 6), (22, 35, 5), (17, 27, 4)], "cedar", lit_t=5, mid_t=4, shd_t=2, drk_t=0)
    paint_willow_limb(mc, [(21, 34, 4), (13, 28, 3)], "cedar", lit_t=5, mid_t=3, shd_t=1, drk_t=0)
    paint_willow_limb(mc, [(35, 43, 6), (40, 35, 5), (45, 28, 4)], "cedar", lit_t=4, mid_t=3, shd_t=1, drk_t=0)
    paint_willow_limb(mc, [(41, 35, 4), (49, 29, 3)], "cedar", lit_t=4, mid_t=2, shd_t=1, drk_t=0)
    mc.R(23, 35, 3, 2, "cedar", 1)
    mc.R(39, 36, 3, 2, "cedar", 1)
    mc.R(30, 45, 3, 2, "cedar", 1)

    # Twin-peaked 7-lobe pink-and-cream blossom canopy
    sculpt_stepped_lobe(mc, 11, 27, 9, 7, mid_blossom, crevice=("pink", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(mc, 52, 28, 9, 7, mid_blossom, crevice=("brick", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 32, 25, 10, 6, mid_blossom, crevice=("pink", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(mc, 19, 19, 11, 8, crown_blossom, crevice=("pink", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 44, 20, 11, 8, mid_blossom, crevice=("pink", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(mc, 22, 10, 11, 7, crown_blossom, crevice=("pink", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(mc, 40, 11, 11, 7, crown_blossom, crevice=("pink", 1), jog_seed=1, undercut_top=True)

    for tx, ty, tw, th, mat, tt in [
        (15, 4, 6, 2, "cream", 6),
        (20, 4, 5, 2, "kinari", 5),
        (33, 5, 6, 2, "cream", 6),
        (38, 5, 5, 2, "kinari", 5),
        (11, 12, 5, 3, "cream", 6),
        (14, 15, 5, 3, "pink", 5),
        (27, 17, 5, 3, "kinari", 5),
        (6, 22, 4, 3, "kinari", 5),
    ]:
        paint_tuft_block(mc, tx, ty, tw, th, mat, tt)

    paint_tuft_block(mc, 27, 54, 4, 2, "moss", 4)
    paint_tuft_block(mc, 36, 54, 4, 2, "moss", 3)
    paint_mounded_drift(mc, 12, 56, 9, crest_mat="kinari", crest_t=5, mid_mat="pink", mid_t=4, lip_mat="pink", lip_t=2)
    paint_mounded_drift(mc, 28, 58, 8, crest_mat="cream", crest_t=6, mid_mat="pink", mid_t=4, lip_mat="pink", lip_t=2)
    paint_mounded_drift(mc, 43, 57, 9, crest_mat="pink", crest_t=5, mid_mat="pink", mid_t=3, lip_mat="pink", lip_t=2)

    mc.foot_shadow(11, 59, 42, h=2, mat="ink", t=0)
    mc.foot_shadow(21, 61, 23, h=1, mat="ink", t=1)
    return mc


# ── 7 & 8: wf-w03-tree-akkala-crimson-v2 & -v3 (64x64) ────────────────────────


def _paint_span(mc: MaterialCanvas, x0: int, x1: int, y: int, col: ColorSpec) -> None:
    if x1 >= x0:
        mc.R(x0, y, x1 - x0 + 1, 1, col[0], col[1])


def _paint_maple_limb(
    mc: MaterialCanvas,
    pts: list[tuple[int, int, int]],
    lit: ColorSpec,
    mid: ColorSpec,
    shd: ColorSpec,
    deep: ColorSpec,
) -> None:
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            t = s / steps
            cx = int(round(x0 + (x1 - x0) * t))
            cy = int(round(y0 + (y1 - y0) * t))
            hw = max(1, int(round(w0 + (w1 - w0) * t)))
            for dy in range(-1, 2):
                for dx in range(-hw, hw + 1):
                    if abs(dx) == hw and abs(dy) == 1 and hw >= 2:
                        continue
                    if dy == -1 and dx <= 0:
                        c = lit
                    elif dx < 0 and dy <= 0:
                        c = lit
                    elif dx <= 0 and dy == 1:
                        c = mid
                    elif dx > 0 and dy <= 0:
                        c = mid if dx < hw else shd
                    else:
                        c = deep if dx >= hw - 1 else shd
                    mc.P(cx + dx, cy + dy, c[0], c[1])


def _sculpt_maple_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    tones: tuple[ColorSpec, ColorSpec, ColorSpec, ColorSpec],
    *,
    tuck_under: ColorSpec | None = None,
    seed: int = 0,
) -> None:
    hi, upper, mid, shd = tones
    for dy in range(-ry, ry + 1):
        py = cy + dy
        v = dy / max(1.0, float(ry))
        if dy == -ry:
            half_l, half_r = max(2, int(rx * 0.36)), max(2, int(rx * 0.28))
        elif dy == -ry + 1:
            half_l, half_r = max(4, int(rx * 0.64)), max(3, int(rx * 0.56))
        elif dy == ry:
            half_l, half_r = max(2, int(rx * 0.42)), max(3, int(rx * 0.46))
        elif dy == ry - 1:
            half_l, half_r = max(4, int(rx * 0.74)), max(4, int(rx * 0.78))
        else:
            band = (dy + ry) // 2
            jut_l = 2 if (band + seed) % 2 == 0 else 0
            jut_r = 2 if (band + seed + 1) % 2 == 0 else 0
            arch = 1.0 - 0.16 * (v * v)
            half_l = max(4, int(round(rx * arch)) + jut_l)
            half_r = max(4, int(round(rx * arch)) + jut_r)

        x0, x1 = cx - half_l, cx + half_r
        w = x1 - x0 + 1
        if tuck_under is not None and dy >= ry - 1:
            _paint_span(mc, x0 + 3, x1, py + 2, tuck_under)

        step_shift = ((dy + ry) // 2 % 2) * 2
        if v <= -0.45:
            s1 = x0 + max(2, int(w * 0.56) - step_shift)
            _paint_span(mc, x0, min(x1, s1), py, hi)
            if s1 + 1 <= x1:
                _paint_span(mc, s1 + 1, x1, py, upper)
        elif v <= 0.08:
            s1 = x0 + max(2, int(w * 0.34) - step_shift)
            s2 = x0 + max(4, int(w * 0.74) - step_shift // 2)
            _paint_span(mc, x0, min(x1, s1), py, hi)
            if s1 + 1 <= min(x1, s2):
                _paint_span(mc, s1 + 1, min(x1, s2), py, upper)
            if s2 + 1 <= x1:
                _paint_span(mc, s2 + 1, x1, py, mid)
        elif v <= 0.55:
            s1 = x0 + max(2, int(w * 0.30) + step_shift // 2)
            s2 = x0 + max(4, int(w * 0.68))
            _paint_span(mc, x0, min(x1, s1), py, upper)
            if s1 + 1 <= min(x1, s2):
                _paint_span(mc, s1 + 1, min(x1, s2), py, mid)
            if s2 + 1 <= x1:
                _paint_span(mc, s2 + 1, x1, py, shd)
        else:
            s1 = x0 + max(2, int(w * 0.38))
            _paint_span(mc, x0, min(x1, s1), py, mid)
            if s1 + 1 <= x1:
                _paint_span(mc, s1 + 1, x1, py, shd)

    tuft_y = cy - max(1, ry // 3)
    mc.R(cx - max(2, rx // 2), tuft_y, max(3, rx // 2), 2, hi[0], hi[1])
    mc.R(cx + 1, tuft_y + 2, max(3, rx // 2), 2, mid[0], mid[1])
    if ry >= 5:
        mc.R(cx - max(2, rx // 3), cy + 2, max(3, rx // 2), 2, upper[0], upper[1])
        mc.R(cx + 2, cy + max(2, ry // 2), max(3, rx // 2), 2, shd[0], shd[1])


def _cleanup_maple_noise(mc: MaterialCanvas, passes: int = 3) -> None:
    for _ in range(passes):
        for y in range(1, mc.h - 1):
            for x in range(1, mc.w - 1):
                if not mc.on(x, y):
                    up, dn, lf, rt = mc.get(x, y - 1), mc.get(x, y + 1), mc.get(x - 1, y), mc.get(x + 1, y)
                    opaque_nbrs = [n for n in (up, dn, lf, rt) if n is not None]
                    if len(opaque_nbrs) >= 3 and up is not None and dn is not None:
                        best = Counter(opaque_nbrs).most_common(1)[0][0]
                        mc.P(x, y, best[0], best[1])

        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                orth = [
                    mc.get(nx, ny)
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                    if 0 <= nx < mc.w and 0 <= ny < mc.h
                ]
                opaque_orth = [n for n in orth if n is not None]
                if not opaque_orth:
                    updates.append((x, y, "", -1))
                elif cur not in opaque_orth:
                    best = Counter(opaque_orth).most_common(1)[0][0]
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, tone in updates:
            mc.P(x, y, None if tone < 0 else mat, max(0, tone))


def build_akkala_crimson_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Right-sweeping highland Akkala crimson maple with low cascading left scarlet wing."""
    mc = MaterialCanvas(64, 64, ramps)
    M0, M1, M2, M3, M4 = ("maple", 0), ("maple", 1), ("maple", 2), ("maple", 3), ("maple", 4)
    R1, R2, R3, R4 = ("red", 1), ("red", 2), ("red", 3), ("red", 4)
    O3, O4 = ("orange", 3), ("orange", 4)
    DW0, DW1, DW2, DW3, DW4, DW5 = [("darkwood", i) for i in range(6)]
    W4 = ("wood", 4)
    F0, F1, F2 = ("foliage", 0), ("foliage", 1), ("foliage", 2)
    MS1, MS2 = ("moss", 1), ("moss", 2)
    INK0, INK1 = ("ink", 0), ("ink", 1)

    for ry, x0, x1, col in (
        (54, 17, 44, F1),
        (55, 13, 48, F0),
        (56, 11, 50, F0),
        (57, 10, 51, INK1),
        (58, 12, 50, INK0),
        (59, 14, 48, INK0),
        (60, 17, 44, INK0),
    ):
        _paint_span(mc, x0, x1, ry, col)

    for mx, my, mw, mh, mcol in (
        (12, 55, 4, 2, F2),
        (17, 54, 5, 2, MS2),
        (35, 55, 5, 2, F1),
        (43, 55, 4, 2, MS1),
        (24, 58, 4, 2, F1),
    ):
        mc.R(mx, my, mw, mh, mcol[0], mcol[1])

    # Sweeping boughs: dramatic low left bough + upward-right crown limbs
    _paint_maple_limb(mc, [(27, 43, 3), (19, 38, 2), (11, 34, 2)], DW5, DW3, DW2, DW1)
    _paint_maple_limb(mc, [(32, 39, 3), (33, 33, 3), (34, 27, 2)], DW4, DW3, DW1, DW0)
    _paint_maple_limb(mc, [(36, 40, 3), (44, 34, 2), (50, 30, 2)], DW3, DW2, DW1, DW0)

    # Trunk anchored left-center (x=22..36) curving up-right to (27..39)
    for ty in range(36, 55):
        curve = int(round((54 - ty) * 0.22))
        flare = max(0, (ty - 48))
        tx0 = 22 + curve - flare
        tx1 = 35 + curve + flare
        tw = tx1 - tx0 + 1
        for i in range(tw):
            u = i / max(1, tw - 1)
            if ty <= 40:
                col = DW2 if u < 0.28 else DW1 if u < 0.62 else DW0
            else:
                col = DW5 if u < 0.18 else DW4 if u < 0.38 else DW3 if u < 0.58 else DW2 if u < 0.78 else DW1 if u < 0.90 else DW0
            mc.P(tx0 + i, ty, col[0], col[1])

    mc.R(25, 44, 2, 7, W4[0], W4[1])
    mc.R(32, 42, 2, 10, DW1[0], DW1[1])
    mc.R(28, 45, 3, 3, DW0[0], DW0[1])

    _paint_maple_limb(mc, [(21, 51, 2), (16, 54, 2), (12, 56, 1)], DW5, DW4, DW2, DW1)
    _paint_maple_limb(mc, [(25, 52, 2), (21, 56, 2), (18, 58, 1)], W4, DW4, DW2, DW1)
    _paint_maple_limb(mc, [(29, 52, 2), (29, 56, 2), (29, 59, 2)], DW4, DW3, DW2, DW0)
    _paint_maple_limb(mc, [(34, 52, 2), (38, 56, 2), (42, 58, 1)], DW3, DW2, DW1, DW0)
    _paint_maple_limb(mc, [(37, 51, 2), (43, 54, 2), (48, 56, 1)], DW3, DW2, DW0, DW0)

    for lx, ly, lw, lh, lcol in (
        (13, 57, 3, 2, R4),
        (22, 58, 3, 2, R3),
        (34, 58, 3, 2, M4),
        (43, 57, 3, 2, R3),
        (10, 56, 2, 2, O3),
    ):
        mc.R(lx, ly, lw, lh, lcol[0], lcol[1])
    mc.foot_shadow(12, 58, 38, h=2, mat="ink", t=0)

    # Asymmetric 9-lobe crimson crown peaking upper-right-center (cx=35, cy=8)
    _sculpt_maple_lobe(mc, 32, 26, 17, 8, (M2, M1, M0, M0), seed=1)
    _sculpt_maple_lobe(mc, 46, 14, 10, 6, (R3, M3, M2, M1), tuck_under=M0, seed=2)
    _sculpt_maple_lobe(mc, 20, 15, 10, 6, (R4, R3, R2, M2), tuck_under=M1, seed=0)
    _sculpt_maple_lobe(mc, 11, 33, 10, 6, (R4, R3, M3, M1), tuck_under=M0, seed=1)
    _sculpt_maple_lobe(mc, 51, 29, 10, 6, (M4, M3, M2, M0), tuck_under=M0, seed=3)
    _sculpt_maple_lobe(mc, 16, 24, 11, 6, (O3, R4, R3, M2), tuck_under=M1, seed=2)
    _sculpt_maple_lobe(mc, 46, 21, 11, 6, (R3, M4, R2, M1), tuck_under=M0, seed=0)
    _sculpt_maple_lobe(mc, 29, 30, 9, 6, (R3, R2, M2, M0), tuck_under=M0, seed=1)
    _sculpt_maple_lobe(mc, 32, 19, 11, 6, (R4, R3, R2, M1), tuck_under=M1, seed=3)
    _sculpt_maple_lobe(mc, 34, 8, 12, 6, (O3, R4, R3, R1), tuck_under=M1, seed=2)

    for ax, ay, aw, ah, acol in [
        (26, 3, 5, 2, O4),
        (23, 5, 4, 2, O3),
        (30, 5, 5, 2, R4),
        (11, 12, 4, 2, R4),
        (5, 22, 4, 2, R4),
        (2, 31, 4, 2, R3),
        (24, 25, 4, 2, M1),
        (38, 25, 4, 2, M0),
        (27, 14, 4, 2, M1),
        (9, 38, 5, 2, M0),
    ]:
        mc.R(ax, ay, aw, ah, acol[0], acol[1])

    _cleanup_maple_noise(mc, passes=3)
    return mc


def build_akkala_crimson_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Multi-stemmed veteran Akkala crimson maple with twin-peaked autumn canopy."""
    mc = MaterialCanvas(64, 64, ramps)
    M0, M1, M2, M3, M4 = ("maple", 0), ("maple", 1), ("maple", 2), ("maple", 3), ("maple", 4)
    R1, R2, R3, R4 = ("red", 1), ("red", 2), ("red", 3), ("red", 4)
    O3, O4 = ("orange", 3), ("orange", 4)
    DW0, DW1, DW2, DW3, DW4, DW5 = [("darkwood", i) for i in range(6)]
    W4 = ("wood", 4)
    F0, F1, F2 = ("foliage", 0), ("foliage", 1), ("foliage", 2)
    MS1, MS2 = ("moss", 1), ("moss", 2)
    INK0, INK1 = ("ink", 0), ("ink", 1)

    for ry, x0, x1, col in (
        (54, 18, 46, F1),
        (55, 14, 50, F0),
        (56, 12, 52, F0),
        (57, 11, 53, INK1),
        (58, 13, 52, INK0),
        (59, 15, 50, INK0),
        (60, 19, 46, INK0),
    ):
        _paint_span(mc, x0, x1, ry, col)

    for mx, my, mw, mh, mcol in (
        (15, 55, 4, 2, MS2),
        (22, 54, 5, 2, F2),
        (38, 55, 5, 2, MS1),
        (46, 55, 4, 2, F1),
    ):
        mc.R(mx, my, mw, mh, mcol[0], mcol[1])

    # Three diverging crooked darkwood stems rising from a wide fused veteran base (y=43..54)
    _paint_maple_limb(mc, [(26, 45, 3), (20, 38, 3), (14, 31, 2)], DW5, DW4, DW2, DW1)
    _paint_maple_limb(mc, [(31, 44, 3), (29, 36, 3), (26, 28, 2)], DW4, DW3, DW2, DW0)
    _paint_maple_limb(mc, [(36, 45, 3), (42, 38, 3), (48, 31, 2)], DW3, DW2, DW1, DW0)

    for ty in range(43, 55):
        flare = max(0, (ty - 46))
        tx0, tx1 = 23 - flare, 39 + flare
        tw = tx1 - tx0 + 1
        for i in range(tw):
            u = i / max(1, tw - 1)
            col = DW5 if u < 0.18 else DW4 if u < 0.36 else DW3 if u < 0.56 else DW2 if u < 0.76 else DW1 if u < 0.90 else DW0
            mc.P(tx0 + i, ty, col[0], col[1])

    mc.R(25, 46, 2, 6, W4[0], W4[1])
    mc.R(34, 46, 3, 4, DW0[0], DW0[1])  # veteran burl hollow on right trunk side

    _paint_maple_limb(mc, [(22, 51, 2), (17, 55, 2), (13, 57, 1)], DW5, DW4, DW2, DW1)
    _paint_maple_limb(mc, [(27, 52, 2), (24, 56, 2), (22, 59, 1)], W4, DW4, DW2, DW1)
    _paint_maple_limb(mc, [(33, 52, 2), (34, 57, 2), (35, 59, 1)], DW4, DW3, DW1, DW0)
    _paint_maple_limb(mc, [(38, 51, 2), (44, 55, 2), (50, 57, 1)], DW3, DW2, DW0, DW0)

    for lx, ly, lw, lh, lcol in (
        (14, 57, 3, 2, O3),
        (26, 58, 3, 2, R4),
        (38, 58, 3, 2, R3),
        (46, 57, 3, 2, M4),
    ):
        mc.R(lx, ly, lw, lh, lcol[0], lcol[1])
    mc.foot_shadow(13, 58, 39, h=2, mat="ink", t=0)

    # Wide twin-domed 10-lobe crimson-scarlet canopy with central sky-saddle cleft
    _sculpt_maple_lobe(mc, 31, 26, 18, 7, (M2, M1, M0, M0), seed=2)
    _sculpt_maple_lobe(mc, 12, 30, 10, 6, (R4, R3, M3, M1), tuck_under=M0, seed=0)
    _sculpt_maple_lobe(mc, 51, 32, 10, 6, (M4, M3, M2, M0), tuck_under=M0, seed=1)
    _sculpt_maple_lobe(mc, 15, 20, 11, 6, (O3, R4, R3, M2), tuck_under=M1, seed=3)
    _sculpt_maple_lobe(mc, 47, 22, 11, 6, (R3, M4, R2, M1), tuck_under=M0, seed=2)
    _sculpt_maple_lobe(mc, 25, 29, 9, 5, (R3, R2, M2, M0), tuck_under=M0, seed=1)
    _sculpt_maple_lobe(mc, 38, 30, 9, 5, (M4, M3, M1, M0), tuck_under=M0, seed=0)
    _sculpt_maple_lobe(mc, 31, 19, 10, 6, (R4, R3, R2, M1), tuck_under=M1, seed=2)
    _sculpt_maple_lobe(mc, 20, 10, 11, 6, (O3, R4, R3, R1), tuck_under=M1, seed=0)
    _sculpt_maple_lobe(mc, 42, 11, 11, 6, (R4, R3, M3, M1), tuck_under=M0, seed=3)

    for ax, ay, aw, ah, acol in [
        (13, 4, 5, 2, O4),
        (18, 5, 5, 2, R4),
        (35, 5, 5, 2, O3),
        (39, 6, 5, 2, R4),
        (5, 18, 4, 2, R4),
        (29, 13, 5, 2, M1),
        (22, 25, 4, 2, M1),
        (37, 25, 4, 2, M0),
        (48, 37, 5, 2, M0),
    ]:
        mc.R(ax, ay, aw, ah, acol[0], acol[1])

    _cleanup_maple_noise(mc, passes=3)
    return mc


# ── 9 & 10: wf-w03-tree-hyrule-beech-v2 & -v3 (48x64) ─────────────────────────


def _apply_selective_foliage_edge(
    c: MaterialCanvas,
    foliage_mats: set[str],
    *,
    crown_cx: int,
    crown_cy: int,
) -> None:
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] not in foliage_mats:
                continue
            mat, tone = cell
            up = y == 0 or snap[y - 1][x] is None
            dn = y == c.h - 1 or snap[y + 1][x] is None
            lf = x == 0 or snap[y][x - 1] is None
            rt = x == c.w - 1 or snap[y][x + 1] is None
            if not (up or dn or lf or rt):
                continue
            sunlit_tl = (x <= crown_cx + 3 and y <= crown_cy + 1) and (up or lf) and not dn
            if sunlit_tl:
                if tone < 3:
                    c.P(x, y, mat, 3)
            elif dn and rt:
                c.P(x, y, mat, 0)
            elif dn or (rt and y >= crown_cy - 3):
                c.P(x, y, mat, min(tone, 1))
            elif rt:
                c.P(x, y, mat, min(tone, 2))


def _sculpt_beech_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat_main: str,
    mat_cool: str,
    tones: tuple[int, int, int, int, int],
    tufts: list[tuple[int, int, int, int]],
    cast_crease: bool = True,
) -> None:
    t0, t1, t2, t3, t4 = tones
    if cast_crease:
        for dx, dy, tw, th in tufts:
            if dy >= ry // 4:
                px0, py0 = cx + dx - tw // 2, cy + dy + th // 2
                for sy in range(2):
                    for sx in range(tw):
                        g = c.get(px0 + sx, py0 + sy)
                        if g is not None and g[0] in (mat_main, mat_cool, "moss"):
                            c.P(px0 + sx, py0 + sy, mat_cool, 0 if sy == 0 else min(g[1], 1))

    for gy in range(-ry + 2, ry - 1, 2):
        span = max(3, int(rx * (1.0 - 0.52 * (gy / max(1, ry)) ** 2)))
        for gx in range(-span + 2, span - 1, 3):
            ls = (-gx / max(1.0, rx)) * 0.55 + (-gy / max(1.0, ry)) * 0.75
            if ls > 0.32:
                draw_tuft(c, cx + gx, cy + gy, 4, 3, mat_main, t3, t2)
            elif ls > -0.18:
                draw_tuft(c, cx + gx, cy + gy, 4, 3, mat_main, t2, t1)
            else:
                ct = min(c.ramp_len(mat_cool) - 2, max(1, t1))
                draw_tuft(c, cx + gx, cy + gy, 4, 3, mat_cool, ct, max(0, t0))

    for dx, dy, tw, th in sorted(tufts, key=lambda item: (item[1], item[0])):
        ls = (-dx / max(1.0, rx)) * 0.58 + (-dy / max(1.0, ry)) * 0.78
        if ls >= 0.56:
            draw_tuft(c, cx + dx, cy + dy, tw, th, mat_main, t4, t3, crest_dx=-1)
        elif ls >= 0.16:
            draw_tuft(c, cx + dx, cy + dy, tw, th, mat_main, t3, t2, crest_dx=-1)
        elif ls >= -0.22:
            draw_tuft(c, cx + dx, cy + dy, tw, th, mat_main, t2, t1, crest_dx=0)
        elif ls >= -0.58:
            ct_hi = min(c.ramp_len(mat_cool) - 2, max(1, t1 + 1))
            draw_tuft(c, cx + dx, cy + dy, tw, th, mat_cool, ct_hi, max(1, t0 + 1), crest_dx=1)
        else:
            draw_tuft(c, cx + dx, cy + dy, tw, th, mat_cool, max(1, t0 + 1), t0, crest_dx=1)


def build_hyrule_beech_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Right-curving meadow beech with exposed lower-left lateral bough & high right-center crown."""
    c = MaterialCanvas(48, 64, ramps)
    for y in range(34, 58):
        curve = int(round((57 - y) * 0.22))
        fl = 0 if y < 50 else (y - 49) // 2
        x0, x1 = 18 + curve - fl, 25 + curve + fl + (1 if y >= 53 else 0)
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1.0, x1 - x0)
            if y <= 36:
                m, t = "cedar", 2 if rel < 0.45 else 1
            elif rel < 0.24:
                m, t = "cedar", 5
            elif rel < 0.52:
                m, t = "cedar", 4
            elif rel < 0.76:
                m, t = "stone", 3
            else:
                m, t = "cedar", 2 if rel < 0.90 else 1
            c.P(x, y, m, t)

    c.R(21, 44, 2, 3, "stone", 4)
    c.R(25, 48, 2, 4, "cedar", 2)
    # Exposed lower-left pale bough reaching to low left foliage pad
    thick_limb(c, [(21, 43, 3), (15, 39, 3), (11, 36, 2)], "cedar", "cedar", "cedar", lit_t=5, mid_t=3, shd_t=1, horiz=True)

    # Flared pale-wood roots & mossy meadow tufts (touching right cell col 2 via extended right root toe x=32)
    c.R(13, 56, 5, 2, "cedar", 5)
    c.R(12, 58, 5, 2, "cedar", 3)
    c.R(19, 56, 4, 4, "cedar", 4)
    c.VL(19, 56, 4, "cedar", 5)
    c.R(25, 56, 6, 2, "cedar", 3)
    c.R(28, 58, 6, 2, "cedar", 1)
    draw_tuft(c, 16, 59, 4, 2, "foliage", 4, 2)
    draw_tuft(c, 32, 58, 5, 2, "moss", 3, 2)
    c.foot_shadow(11, 59, 24, h=2, mat="ink", t=0)
    c.foot_shadow(14, 61, 19, h=1, mat="ink", t=0)

    ring9 = [(-6, -3, 4, 3), (-1, -4, 5, 3), (4, -3, 4, 3), (-7, 0, 4, 3), (-2, 0, 5, 4), (4, 0, 5, 3), (-5, 3, 4, 3), (0, 4, 5, 3), (5, 3, 4, 3)]
    _sculpt_beech_lobe(c, 11, 33, 8, 6, mat_main="foliage", mat_cool="green", tones=(0, 1, 3, 4, 5), tufts=ring9, cast_crease=False)
    _sculpt_beech_lobe(c, 36, 28, 9, 7, mat_main="foliage", mat_cool="green", tones=(0, 1, 2, 3, 4), tufts=ring9)
    draw_tuft(c, 26, 33, 9, 4, "green", 1, 0)
    _sculpt_beech_lobe(c, 35, 18, 10, 8, mat_main="foliage", mat_cool="green", tones=(0, 1, 3, 4, 5), tufts=ring9)
    _sculpt_beech_lobe(c, 14, 21, 10, 7, mat_main="foliage", mat_cool="green", tones=(1, 2, 3, 5, 6), tufts=ring9)
    _sculpt_beech_lobe(c, 18, 12, 9, 6, mat_main="foliage", mat_cool="green", tones=(1, 2, 4, 5, 6), tufts=ring9[:8])
    _sculpt_beech_lobe(c, 27, 9, 10, 6, mat_main="foliage", mat_cool="green", tones=(1, 2, 4, 5, 6), tufts=ring9[:8])
    _sculpt_beech_lobe(c, 26, 22, 9, 7, mat_main="foliage", mat_cool="green", tones=(0, 1, 3, 5, 6), tufts=ring9)
    _apply_selective_foliage_edge(c, {"foliage", "green"}, crown_cx=25, crown_cy=19)
    return c


def build_hyrule_beech_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Forked twin-bough meadow beech with visible Y-trunk split & dual-dome crown."""
    c = MaterialCanvas(48, 64, ramps)
    for y in range(40, 58):
        fl = 0 if y < 50 else (y - 49) // 2
        x0, x1 = 21 - fl, 28 + fl + (1 if y >= 53 else 0)
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1.0, x1 - x0)
            m, t = ("cedar", 5) if rel < 0.24 else ("cedar", 4) if rel < 0.52 else ("stone", 3) if rel < 0.75 else ("cedar", 2 if rel < 0.90 else 1)
            c.P(x, y, m, t)

    # Visible bifurcated Y-limbs rising into left and right canopy halves
    thick_limb(c, [(23, 42, 5), (18, 35, 4), (14, 29, 3)], "cedar", "stone", "cedar", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(27, 42, 5), (32, 35, 4), (36, 29, 3)], "cedar", "cedar", "cedar", lit_t=4, mid_t=2, shd_t=1)
    c.R(24, 46, 2, 4, "stone", 4)

    c.R(14, 56, 5, 2, "cedar", 5)
    c.R(13, 58, 5, 2, "cedar", 3)
    c.R(22, 56, 4, 4, "cedar", 4)
    c.R(28, 56, 5, 2, "cedar", 3)
    c.R(30, 58, 5, 2, "cedar", 1)
    draw_tuft(c, 15, 59, 4, 2, "moss", 4, 2)
    draw_tuft(c, 29, 59, 5, 2, "foliage", 4, 2)
    c.foot_shadow(12, 59, 24, h=2, mat="ink", t=0)
    c.foot_shadow(15, 61, 18, h=1, mat="ink", t=0)

    ring9 = [(-6, -3, 4, 3), (-1, -4, 5, 3), (4, -3, 4, 3), (-7, 0, 4, 3), (-2, 0, 5, 4), (4, 0, 5, 3), (-5, 3, 4, 3), (0, 4, 5, 3), (5, 3, 4, 3)]
    _sculpt_beech_lobe(c, 11, 28, 8, 6, mat_main="foliage", mat_cool="green", tones=(0, 1, 3, 4, 5), tufts=ring9, cast_crease=False)
    _sculpt_beech_lobe(c, 37, 29, 8, 6, mat_main="foliage", mat_cool="green", tones=(0, 1, 2, 3, 4), tufts=ring9)
    _sculpt_beech_lobe(c, 24, 28, 9, 6, mat_main="foliage", mat_cool="green", tones=(0, 1, 2, 4, 5), tufts=ring9)
    _sculpt_beech_lobe(c, 13, 18, 10, 7, mat_main="foliage", mat_cool="green", tones=(1, 2, 3, 5, 6), tufts=ring9)
    _sculpt_beech_lobe(c, 35, 19, 10, 7, mat_main="foliage", mat_cool="green", tones=(0, 1, 3, 4, 5), tufts=ring9)
    _sculpt_beech_lobe(c, 17, 9, 9, 6, mat_main="foliage", mat_cool="green", tones=(1, 2, 4, 5, 6), tufts=ring9[:8])
    _sculpt_beech_lobe(c, 31, 11, 9, 6, mat_main="foliage", mat_cool="green", tones=(1, 2, 3, 5, 6), tufts=ring9[:8])
    _sculpt_beech_lobe(c, 24, 19, 9, 6, mat_main="foliage", mat_cool="green", tones=(0, 1, 3, 5, 6), tufts=ring9)
    _apply_selective_foliage_edge(c, {"foliage", "green"}, crown_cx=23, crown_cy=19)
    return c


# ── 11 & 12: wf-w03-tree-twin-birch-v2 & -v3 (48x64) ──────────────────────────


def _draw_birch_trunk(
    c: MaterialCanvas,
    pts: list[tuple[int, int, int]],
    *,
    is_front: bool,
    notches: list[tuple[int, int, int]],
) -> None:
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(1, abs(y1 - y0))
        for s in range(steps + 1):
            t = s / steps
            yc = int(round(y0 + (y1 - y0) * t))
            xc = int(round(x0 + (x1 - x0) * t))
            wc = max(3, int(round(w0 + (w1 - w0) * t)))
            lx = xc - wc // 2
            for dx in range(wc):
                rel = dx / max(1.0, wc - 1)
                if yc <= 31:
                    m, tn = ("cream", 3) if rel < 0.45 else ("cream", 1)
                elif is_front:
                    m, tn = ("white", 6) if rel < 0.28 else (("cream", 5) if rel < 0.58 else (("cream", 3) if rel < 0.82 else ("cream", 1)))
                else:
                    m, tn = ("cream", 4) if rel < 0.32 else (("cream", 3) if rel < 0.68 else ("cream", 1))
                c.P(lx + dx, yc, m, tn)
    bx, by, bw = pts[-1]
    c.R(bx - bw // 2, by - 2, bw, 3, "darkwood", 2 if is_front else 1)
    c.R(bx - bw // 2 + 1, by - 3, max(2, bw - 2), 2, "wood", 2)
    for nx, ny, nw in notches:
        c.HL(nx, ny, nw, "darkwood", 1)
        c.HL(nx, ny + 1, max(2, nw - 1), "wood", 2)


def build_twin_birch_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Crossing/converging twin birches with right-rooted front stem & side offshoot."""
    c = MaterialCanvas(48, 64, ramps)
    # Back-left trunk rooted at X=18, Y=57 arching out-right to X=33, Y=26
    _draw_birch_trunk(
        c,
        [(33, 26, 3), (28, 36, 4), (22, 47, 4), (19, 54, 5), (18, 57, 6)],
        is_front=False,
        notches=[(28, 34, 2), (24, 41, 3), (20, 48, 3)],
    )
    # Slender offshoot limb branching left from back trunk
    _draw_birch_trunk(
        c,
        [(12, 27, 3), (16, 36, 3), (20, 44, 3)],
        is_front=False,
        notches=[(14, 33, 2)],
    )
    # Front-right main trunk rooted at X=28, Y=60 leaning gracefully up-left to X=19, Y=23
    _draw_birch_trunk(
        c,
        [(19, 23, 4), (21, 33, 5), (24, 44, 5), (27, 55, 6), (28, 60, 8)],
        is_front=True,
        notches=[(19, 31, 2), (21, 38, 3), (23, 45, 3), (25, 51, 3), (26, 55, 3)],
    )

    draw_tuft(c, 15, 57, 5, 2, "moss", 4, 3)
    draw_tuft(c, 23, 59, 5, 2, "foliage", 4, 2)
    draw_tuft(c, 32, 60, 5, 2, "moss", 3, 2)
    c.foot_shadow(13, 57, 11, h=2, mat="ink", t=0)
    c.foot_shadow(21, 60, 15, h=2, mat="ink", t=0)

    b_tufts = [
        (-5, -3, 4, 3), (0, -4, 5, 3), (4, -2, 4, 3),
        (-6, 0, 4, 3), (-1, 0, 5, 3), (4, 0, 4, 3),
        (-4, 3, 4, 3), (1, 3, 5, 3),
    ]
    _sculpt_beech_lobe(c, 23, 23, 7, 5, mat_main="foliage", mat_cool="green", tones=(0, 1, 2, 3, 4), tufts=b_tufts[:6], cast_crease=False)
    _sculpt_beech_lobe(c, 36, 27, 8, 6, mat_main="foliage", mat_cool="green", tones=(0, 1, 2, 4, 5), tufts=b_tufts)
    _sculpt_beech_lobe(c, 11, 25, 8, 6, mat_main="foliage", mat_cool="green", tones=(0, 1, 3, 5, 6), tufts=b_tufts)
    _sculpt_beech_lobe(c, 34, 15, 9, 6, mat_main="foliage", mat_cool="green", tones=(1, 2, 3, 5, 6), tufts=b_tufts)
    _sculpt_beech_lobe(c, 15, 15, 9, 6, mat_main="foliage", mat_cool="foliage", tones=(1, 2, 4, 5, 6), tufts=b_tufts)
    _sculpt_beech_lobe(c, 25, 15, 8, 6, mat_main="foliage", mat_cool="green", tones=(1, 2, 4, 5, 6), tufts=b_tufts)
    _sculpt_beech_lobe(c, 23, 7, 9, 5, mat_main="moss", mat_cool="foliage", tones=(2, 3, 4, 5, 5), tufts=b_tufts)
    draw_tuft(c, 19, 5, 4, 3, "foliage", 6, 5, crest_dx=-1)
    draw_tuft(c, 9, 13, 4, 3, "foliage", 6, 5, crest_dx=-1)

    _apply_selective_foliage_edge(c, {"foliage", "moss", "green"}, crown_cx=22, crown_cy=17)
    return c


def build_twin_birch_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Tall S-curved upper birch + low strongly right-leaning companion birch."""
    c = MaterialCanvas(48, 64, ramps)
    # Shorter right-leaning companion birch (rooted at X=26, Y=58 -> leaning far right to X=36, Y=30)
    _draw_birch_trunk(
        c,
        [(36, 30, 3), (33, 38, 4), (29, 48, 4), (26, 55, 5), (26, 58, 6)],
        is_front=False,
        notches=[(33, 36, 2), (30, 43, 3), (27, 50, 3)],
    )
    # Tall graceful S-curved front-left main birch (rooted at X=18, Y=60 -> rising high to X=20, Y=21)
    _draw_birch_trunk(
        c,
        [(20, 21, 4), (16, 31, 5), (15, 42, 5), (17, 53, 6), (18, 60, 8)],
        is_front=True,
        notches=[(17, 29, 2), (14, 36, 3), (14, 43, 3), (16, 50, 3), (16, 55, 3)],
    )

    draw_tuft(c, 31, 58, 5, 2, "moss", 3, 2)
    draw_tuft(c, 22, 59, 5, 2, "foliage", 4, 2)
    draw_tuft(c, 14, 60, 5, 2, "moss", 4, 3)
    c.foot_shadow(23, 58, 12, h=2, mat="ink", t=0)
    c.foot_shadow(12, 60, 14, h=2, mat="ink", t=0)

    b_tufts = [
        (-5, -3, 4, 3), (0, -4, 5, 3), (4, -2, 4, 3),
        (-6, 0, 4, 3), (-1, 0, 5, 3), (4, 0, 4, 3),
        (-4, 3, 4, 3), (1, 3, 5, 3),
    ]
    # Distinct lower-right companion crown tier (centered around X=36, Y=27)
    _sculpt_beech_lobe(c, 36, 28, 9, 6, mat_main="foliage", mat_cool="green", tones=(0, 1, 2, 4, 5), tufts=b_tufts)
    _sculpt_beech_lobe(c, 34, 21, 8, 5, mat_main="moss", mat_cool="foliage", tones=(1, 2, 3, 5, 5), tufts=b_tufts)
    # Tall upper-left main birch crown (separated from lower-right tier by clear diagonal step)
    _sculpt_beech_lobe(c, 23, 21, 8, 6, mat_main="foliage", mat_cool="green", tones=(0, 1, 2, 4, 5), tufts=b_tufts, cast_crease=False)
    _sculpt_beech_lobe(c, 12, 22, 8, 6, mat_main="foliage", mat_cool="green", tones=(0, 1, 3, 5, 6), tufts=b_tufts)
    _sculpt_beech_lobe(c, 28, 13, 8, 6, mat_main="foliage", mat_cool="green", tones=(1, 2, 3, 5, 6), tufts=b_tufts)
    _sculpt_beech_lobe(c, 14, 13, 9, 6, mat_main="foliage", mat_cool="foliage", tones=(1, 2, 4, 5, 6), tufts=b_tufts)
    _sculpt_beech_lobe(c, 20, 6, 8, 5, mat_main="moss", mat_cool="foliage", tones=(2, 3, 4, 5, 5), tufts=b_tufts)

    draw_tuft(c, 16, 4, 4, 3, "foliage", 6, 5, crest_dx=-1)
    draw_tuft(c, 9, 11, 4, 3, "foliage", 6, 5, crest_dx=-1)
    draw_tuft(c, 32, 18, 4, 2, "foliage", 6, 5, crest_dx=-1)

    _apply_selective_foliage_edge(c, {"foliage", "moss", "green"}, crown_cx=20, crown_cy=17)
    return c


# ── fitsWhereBaseFits Cell-Mask Enforcement & Validation ──────────────────────


BUILDERS = {
    "wf-w03-tree-faron-kapok-v2": build_faron_kapok_v2,
    "wf-w03-tree-faron-kapok-v3": build_faron_kapok_v3,
    "wf-w03-tree-korok-willow-v2": build_korok_willow_v2,
    "wf-w03-tree-korok-willow-v3": build_korok_willow_v3,
    "wf-w03-tree-cherry-satori-v2": build_cherry_satori_v2,
    "wf-w03-tree-cherry-satori-v3": build_cherry_satori_v3,
    "wf-w03-tree-akkala-crimson-v2": build_akkala_crimson_v2,
    "wf-w03-tree-akkala-crimson-v3": build_akkala_crimson_v3,
    "wf-w03-tree-hyrule-beech-v2": build_hyrule_beech_v2,
    "wf-w03-tree-hyrule-beech-v3": build_hyrule_beech_v3,
    "wf-w03-tree-twin-birch-v2": build_twin_birch_v2,
    "wf-w03-tree-twin-birch-v3": build_twin_birch_v3,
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
    return Image.fromarray(var_arr, mode="RGBA")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    catalog = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = catalog["batches"]["wf03_v01"]["items"]

    generated: dict[str, np.ndarray] = {}
    by_variant_of: dict[str, list[str]] = {}

    for item in items:
        item_id = item["id"]
        base_png_path = CAT_DIR / item["basePng"]
        base_img = Image.open(base_png_path).convert("RGBA")
        canvas = BUILDERS[item_id](ramps)
        raw_img = canvas.to_image() if hasattr(canvas, "to_image") else None
        if raw_img is None:
            out_path = OUT_DIR / f"{item_id}.png"
            canvas.save(out_path)
            raw_img = Image.open(out_path).convert("RGBA")
        masked_img = apply_base_cell_mask(raw_img, base_img, item_id)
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
