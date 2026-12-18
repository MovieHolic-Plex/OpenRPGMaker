#!/usr/bin/env python3
"""w05_v01 generator: 12 palette-locked 3/4 non-mirrored sibling variants (-v2, -v3) for W05.

Species covered (fable-city.json):
  1. wz-w05-tree-ancient-rune-oak-v2 / -v3     (64x64, 4x4)
  2. wz-w05-tree-silver-unicorn-birch-v2 / -v3 (48x64, 3x4)
  3. wz-w05-tree-whomping-willow-v2 / -v3      (64x64, 4x4)
  4. wz-w05-tree-amethyst-maple-v2 / -v3       (64x64, 4x4)
  5. wz-w05-tree-starlight-spruce-v2 / -v3     (48x64, 3x4)
  6. wz-w05-bush-glow-toadstool-giant-v2 / -v3 (48x48, 3x3)

Craft rules enforced:
  - Distinct non-mirrored organic geometry sculpted from scratch with 45-deg top-left light.
  - Derek Yu v3.1 selective outlining (dk == 0.00), stepped 2-5px tufts & caps (fl <= 0.05).
  - Exact basePng empty 16x16 cell clearing + occupied 16x16 cell-mask parity assertions.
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

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
CAT_DIR = REPO_ROOT / "tiledata/world-objects/wizarding_world/w05_forbidden_rune_fungi_forest_ecosystem"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared Derek Yu v3.1 + OPRN v5 Sculpting Primitives ──────────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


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
    crevice_mats: tuple[str, ...] = ("foliage", "green", "moss", "midori", "teal", "pink", "maple", "red"),
) -> None:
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
                if g and g[0] in crevice_mats:
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.14
        lit = -0.52 * nx - 0.80 * ny + cj
        use_sec = (h32(bx, by, seed + 31) % 3 == 0)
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
        (-2, -ry + 2, 4, 2, top_t, accent_mat or main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), sec_mat),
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


def draw_mossy_boulder(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, moss_mat: str = "moss") -> None:
    top_h = max(3, int(round(h * 0.42)))
    for dy in range(top_h):
        ins = 2 if dy == 0 else (1 if dy == 1 else 0)
        for dx in range(ins, w - ins):
            t = 5 if (dx < w * 0.55 and dy > 0) else (3 if dx == w - ins - 1 else 4)
            c.P(x + dx, y + dy, "stone", t)
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), "stone", 5)
    for dy in range(top_h, h):
        ins = 1 if dy == h - 1 else 0
        for dx in range(ins, w - ins):
            t = 3 if (dx < w * 0.42 and dy < top_h + 2) else (2 if dx < w * 0.72 else 1)
            c.P(x + dx, y + dy, "stone", min(t, 1) if dy == h - 1 else t)
    draw_tuft(c, x + 3, y + 1, max(4, w // 2), 3, moss_mat, 4, 3, crest_dx=-1)


def draw_curved_vine(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    width: int = 2,
    mat_l: str = "moss",
    mat_r: str = "foliage",
    lit_t: int = 4,
    shd_t: int = 1,
) -> None:
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        dy_tot = max(1, abs(y1 - y0))
        for s in range(dy_tot + 1):
            x = int(round(x0 + (x1 - x0) * s / dy_tot))
            y = int(round(y0 + (y1 - y0) * s / dy_tot))
            c.P(x, y, mat_l, lit_t if idx == 0 else max(2, lit_t - 1))
            if width == 3:
                c.P(x + 1, y, mat_l, max(2, lit_t - 1))
            c.P(x + width - 1, y, mat_r, shd_t)


def draw_cyan_rune_glyph(c: MaterialCanvas, x: int, y: int, variant: int = 1) -> None:
    c.R(x - 1, y - 1, 8, 10, "darkwood", 0)
    c.R(x, y, 6, 8, "teal", 2)
    if variant == 1:
        c.R(x + 1, y, 4, 2, "teal", 5)
        c.R(x, y + 2, 2, 4, "teal", 5)
        c.R(x + 2, y + 3, 4, 2, "teal", 4)
        c.R(x + 1, y + 6, 4, 2, "blue", 4)
        c.R(x + 1, y + 2, 2, 2, "coolwhite", 5)
    else:
        c.R(x, y, 2, 3, "teal", 5)
        c.R(x + 4, y, 2, 3, "teal", 4)
        c.R(x + 1, y + 2, 4, 2, "teal", 5)
        c.R(x + 2, y + 4, 2, 4, "blue", 4)
        c.R(x + 2, y + 2, 2, 2, "coolwhite", 5)


def staggered_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int) -> None:
    for dy in range(2):
        inset = 1 if (dy == 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                tone = 1 if ((dx // 5 + dy) % 3 == 1) else 0
                c.P(px, py, "ink", tone)


def cleanup_confetti_and_selout(
    c: MaterialCanvas,
    *,
    foliage_mats: set[str] | None = None,
) -> None:
    f_mats = foliage_mats or {"foliage", "green", "moss", "midori", "teal"}
    prot = {
        "ink", "white", "coolwhite", "cream", "yellow", "orange",
        "teal", "blue", "glass", "pink", "red", "maple",
    }
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in prot:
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
            if mat in f_mats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            elif mat not in ("coolwhite", "yellow", "white", "cream", "glass"):
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 5 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, min(tone, 2))


# ── 1 & 2. wz-w05-tree-ancient-rune-oak-v2 / -v3 (64x64) ─────────────────────


def build_ancient_rune_oak_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Forked twin-trunk rune oak peaking upper-left with mossy boulder & crescent rune."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 16, 23, 11, 6, main_mat="green", sec_mat="teal", top_t=3, mid_t=2, shd_t=0, seed=1101)
    sculpt_tuft_lobe(c, 48, 27, 11, 6, main_mat="midori", sec_mat="teal", top_t=3, mid_t=1, shd_t=0, seed=1102)

    draw_mossy_boulder(c, 10, 50, 11, 8, moss_mat="moss")
    # Forked Y-shaped gnarled darkwood trunk
    thick_limb(c, [(31, 45, 7), (22, 33, 6), (13, 25, 5)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(34, 45, 7), (43, 35, 6), (52, 28, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    for y in range(42, 58):
        tf = max(0.0, (y - 46) / 11.0)
        xl, xr = int(round(25 - 6 * tf)), int(round(40 + 7 * tf))
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, xr - xl)
            c.P(x, y, "cedar" if fx < 0.25 else ("wood" if fx < 0.6 else "darkwood"), 5 if fx < 0.15 else (3 if fx < 0.6 else 1))
    thick_limb(c, [(25, 51, 5), (17, 56, 4), (11, 58, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(40, 51, 5), (48, 56, 5), (54, 58, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    draw_cyan_rune_glyph(c, 31, 44, variant=1)
    draw_curved_vine(c, [(8, 24), (9, 33), (8, 41)], width=2, mat_l="teal", mat_r="moss", lit_t=4, shd_t=2)
    draw_curved_vine(c, [(55, 29), (54, 36), (55, 43)], width=2, mat_l="moss", mat_r="green", lit_t=4, shd_t=1)
    stamp_pad(c, 22, 55, 7, 4, "teal", 3)
    stamp_pad(c, 43, 55, 7, 4, "moss", 3)

    # Asymmetric crown: tall upper-left spire + stepped right terrace
    sculpt_tuft_lobe(c, 11, 20, 10, 6, main_mat="foliage", sec_mat="teal", accent_mat="green", top_t=5, mid_t=3, shd_t=1, seed=1111)
    sculpt_tuft_lobe(c, 51, 25, 10, 6, main_mat="green", sec_mat="teal", top_t=4, mid_t=2, shd_t=1, seed=1112)
    sculpt_tuft_lobe(c, 26, 23, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=1113)
    sculpt_tuft_lobe(c, 40, 23, 10, 6, main_mat="green", sec_mat="teal", top_t=4, mid_t=3, shd_t=1, seed=1114)
    sculpt_tuft_lobe(c, 16, 13, 11, 6, main_mat="foliage", sec_mat="moss", accent_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=1115)
    sculpt_tuft_lobe(c, 33, 14, 11, 6, main_mat="foliage", sec_mat="teal", top_t=5, mid_t=4, shd_t=1, seed=1116)
    sculpt_tuft_lobe(c, 46, 17, 10, 6, main_mat="green", sec_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=1117)
    sculpt_tuft_lobe(c, 22, 7, 11, 5, main_mat="foliage", sec_mat="moss", accent_mat="teal", top_t=6, mid_t=4, shd_t=2, seed=1118)

    cleanup_confetti_and_selout(c)
    staggered_foot_shadow(c, 9, 59, 46)
    return c


def build_ancient_rune_oak_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Wide-buttressed patriarch rune oak with burl cavern, right-high crown & rune boulder."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 15, 26, 11, 6, main_mat="green", sec_mat="teal", top_t=3, mid_t=2, shd_t=0, seed=1201)
    sculpt_tuft_lobe(c, 49, 23, 11, 6, main_mat="midori", sec_mat="teal", top_t=3, mid_t=1, shd_t=0, seed=1202)

    draw_mossy_boulder(c, 43, 50, 11, 8, moss_mat="teal")
    thick_limb(c, [(25, 35, 6), (15, 29, 5), (9, 27, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(38, 33, 6), (48, 26, 5), (55, 23, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    for y in range(30, 58):
        tf = max(0.0, (y - 42) / 15.0)
        burl = 2 if 38 <= y <= 46 else 0
        xl, xr = int(round(22 - burl - 7 * tf)), int(round(40 + burl + 6 * tf))
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, xr - xl)
            plate = h32(x // 3, y // 4, 123) % 3
            if fx < 0.25:
                c.P(x, y, "cedar" if plate != 2 else "wood", 5 if fx < 0.14 else 4)
            elif fx < 0.56:
                c.P(x, y, "wood", 4 if plate == 0 else 3)
            elif fx < 0.80:
                c.P(x, y, "darkwood" if plate == 1 else "wood", 3 if plate == 1 else 2)
            else:
                c.P(x, y, "darkwood", 1 if plate != 2 else 2)

    c.R(28, 51, 7, 7, "darkwood", 0)
    draw_cyan_rune_glyph(c, 28, 39, variant=2)
    draw_curved_vine(c, [(11, 28), (12, 36), (11, 43)], width=2, mat_l="moss", mat_r="teal", lit_t=4, shd_t=2)
    draw_curved_vine(c, [(53, 25), (52, 34), (53, 41)], width=2, mat_l="teal", mat_r="green", lit_t=4, shd_t=1)
    stamp_pad(c, 10, 54, 8, 4, "moss", 4)
    stamp_pad(c, 36, 55, 7, 4, "moss", 3)

    # Asymmetric crown peaking upper-right-center with lower-left sweeping emerald wing
    sculpt_tuft_lobe(c, 12, 24, 10, 6, main_mat="foliage", sec_mat="teal", accent_mat="green", top_t=5, mid_t=3, shd_t=1, seed=1211)
    sculpt_tuft_lobe(c, 52, 20, 10, 6, main_mat="green", sec_mat="teal", top_t=4, mid_t=3, shd_t=1, seed=1212)
    sculpt_tuft_lobe(c, 25, 23, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=1213)
    sculpt_tuft_lobe(c, 39, 22, 11, 6, main_mat="foliage", sec_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=1214)
    sculpt_tuft_lobe(c, 19, 16, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=1215)
    sculpt_tuft_lobe(c, 33, 14, 11, 6, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=1216)
    sculpt_tuft_lobe(c, 46, 13, 10, 6, main_mat="green", sec_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=1217)
    sculpt_tuft_lobe(c, 37, 7, 11, 5, main_mat="foliage", sec_mat="moss", accent_mat="teal", top_t=6, mid_t=4, shd_t=2, seed=1218)

    cleanup_confetti_and_selout(c)
    staggered_foot_shadow(c, 9, 59, 46)
    return c


# ── 3 & 4. wz-w05-tree-silver-unicorn-birch-v2 / -v3 (48x64) ─────────────────
# Base empty cells: (0, 2) and (2, 2) -> keep y=32..47 cleanly inside x=16..31!


def paint_birch_shaft(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    *,
    notches: list[tuple[int, int, int]],
) -> None:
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
                px, py = int(round(cx)) + o, int(round(cy))
                frac = (o + half) / max(1, w - 1)
                if frac <= 0.34:
                    c.P(px, py, "white", 6)
                elif frac <= 0.66:
                    c.P(px, py, "white", 5)
                elif frac <= 0.86:
                    c.P(px, py, "coolwhite", 3)
                else:
                    c.P(px, py, "coolwhite", 1)
    for nx, ny, nw in notches:
        c.HL(nx, ny, nw, "kuro", 2)
        c.HL(nx, ny + 1, max(2, nw - 1), "coolwhite", 2)


def build_silver_unicorn_birch_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Twin-stemmed silver unicorn birch with tall left shaft & shorter right companion."""
    c = MaterialCanvas(48, 64, ramps)

    # Twin white birch stems rising cleanly within x=17..30 across y=32..47!
    paint_birch_shaft(
        c,
        [(18, 20, 3), (19, 32, 4), (20, 45, 5), (21, 56, 6)],
        notches=[(18, 34, 3), (19, 41, 3), (19, 49, 3)],
    )
    paint_birch_shaft(
        c,
        [(30, 24, 3), (28, 34, 4), (27, 46, 4), (26, 56, 5)],
        notches=[(27, 37, 2), (26, 44, 3), (26, 51, 3)],
    )
    thick_limb(c, [(19, 52, 4), (13, 56, 4), (9, 58, 3)], "white", "coolwhite", "coolwhite", lit_t=6, mid_t=4, shd_t=1)
    thick_limb(c, [(28, 52, 4), (34, 56, 4), (39, 58, 3)], "white", "coolwhite", "coolwhite", lit_t=5, mid_t=3, shd_t=1)

    stamp_pad(c, 9, 55, 6, 3, "teal", 4)
    stamp_pad(c, 20, 56, 8, 3, "midori", 5)
    stamp_pad(c, 33, 55, 6, 3, "teal", 3)
    c.R(11, 56, 2, 2, "coolwhite", 5)

    # Staggered twin-crown seafoam-and-mint shelves (outer lobes stay at y <= 30!)
    sculpt_tuft_lobe(c, 11, 21, 8, 5, main_mat="teal", sec_mat="midori", accent_mat="green", top_t=5, mid_t=4, shd_t=1, seed=1311)
    sculpt_tuft_lobe(c, 36, 23, 8, 5, main_mat="midori", sec_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=1312)
    sculpt_tuft_lobe(c, 24, 24, 8, 5, main_mat="teal", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=1313)
    sculpt_tuft_lobe(c, 14, 13, 9, 5, main_mat="teal", sec_mat="midori", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, seed=1314)
    sculpt_tuft_lobe(c, 33, 16, 9, 5, main_mat="green", sec_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=1315)
    sculpt_tuft_lobe(c, 19, 7, 9, 5, main_mat="midori", sec_mat="teal", accent_mat="coolwhite", top_t=6, mid_t=5, shd_t=2, seed=1316)
    draw_tuft(c, 15, 5, 4, 2, "coolwhite", 5, 4, crest_dx=-1)
    draw_tuft(c, 30, 13, 4, 2, "coolwhite", 5, 4, crest_dx=-1)

    cleanup_confetti_and_selout(c, foliage_mats={"teal", "midori", "green"})
    staggered_foot_shadow(c, 8, 59, 32)
    return c


def build_silver_unicorn_birch_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Graceful S-curved silver birch leaning right-crown high with mossy stone at roots."""
    c = MaterialCanvas(48, 64, ramps)

    draw_mossy_boulder(c, 9, 51, 9, 7, moss_mat="teal")
    # S-curved trunk staying cleanly inside x=17..30 across y=32..47!
    paint_birch_shaft(
        c,
        [(28, 22, 4), (26, 32, 5), (20, 42, 5), (23, 52, 6), (24, 57, 7)],
        notches=[(25, 34, 3), (19, 40, 3), (21, 47, 3), (22, 53, 4)],
    )
    paint_birch_shaft(c, [(15, 24, 3), (24, 30, 3)], notches=[(19, 27, 2)])
    thick_limb(c, [(26, 52, 4), (33, 56, 4), (39, 58, 3)], "white", "coolwhite", "coolwhite", lit_t=5, mid_t=3, shd_t=1)

    stamp_pad(c, 19, 56, 8, 3, "midori", 5)
    stamp_pad(c, 32, 55, 7, 3, "teal", 4)
    c.R(35, 55, 2, 2, "coolwhite", 5)

    # Crown sweeping higher on upper-right (outer lobes cleanly at y <= 30!)
    sculpt_tuft_lobe(c, 11, 22, 8, 5, main_mat="teal", sec_mat="midori", top_t=5, mid_t=4, shd_t=1, seed=1411)
    sculpt_tuft_lobe(c, 37, 21, 8, 5, main_mat="midori", sec_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=1412)
    sculpt_tuft_lobe(c, 24, 23, 8, 5, main_mat="teal", sec_mat="green", top_t=5, mid_t=4, shd_t=1, seed=1413)
    sculpt_tuft_lobe(c, 16, 15, 9, 5, main_mat="teal", sec_mat="midori", top_t=5, mid_t=4, shd_t=1, seed=1414)
    sculpt_tuft_lobe(c, 33, 13, 9, 5, main_mat="green", sec_mat="teal", top_t=5, mid_t=4, shd_t=1, seed=1415)
    sculpt_tuft_lobe(c, 28, 7, 10, 5, main_mat="midori", sec_mat="teal", accent_mat="coolwhite", top_t=6, mid_t=5, shd_t=2, seed=1416)
    draw_tuft(c, 24, 5, 4, 2, "coolwhite", 5, 4, crest_dx=-1)
    draw_tuft(c, 12, 13, 4, 2, "coolwhite", 5, 4, crest_dx=-1)

    cleanup_confetti_and_selout(c, foliage_mats={"teal", "midori", "green"})
    staggered_foot_shadow(c, 8, 59, 32)
    return c


# ── 5 & 6. wz-w05-tree-whomping-willow-v2 / -v3 (64x64) ──────────────────────


def draw_willow_curtain(
    c: MaterialCanvas,
    x: int,
    y_top: int,
    width: int,
    length: int,
    *,
    lit_mat: str = "moss",
    mid_mat: str = "foliage",
    shd_mat: str = "green",
    sway_dir: int = 0,
) -> None:
    for dy in range(length):
        shift = sway_dir if dy >= (length * 3) // 5 else 0
        w = width if dy < length - 4 else max(2, width - 1)
        bulge = 1 if (3 <= dy <= length - 5 and (dy % 5 in (0, 1))) else 0
        py = y_top + dy
        for dx in range(-bulge if sway_dir <= 0 else 0, w + (bulge if sway_dir > 0 else 0)):
            px = x + shift + dx
            is_left = dx <= 0
            if dy < 3:
                c.P(px, py, lit_mat if is_left else mid_mat, 5 if is_left else 4)
            elif dy < length - 4:
                if is_left and bulge:
                    c.P(px, py, lit_mat, 5)
                elif is_left:
                    c.P(px, py, mid_mat, 4)
                elif dx < w - 1:
                    c.P(px, py, mid_mat, 2)
                else:
                    c.P(px, py, shd_mat, 1)
            else:
                c.P(px, py, mid_mat if is_left else shd_mat, 2 if is_left else 1)


def build_whomping_willow_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Left-lunging muscular brawler trunk with sweeping high-right flail bough."""
    c = MaterialCanvas(64, 64, ramps)
    for rx, ry, rl in [(8, 21, 27), (15, 20, 26), (47, 23, 27), (54, 24, 25)]:
        draw_willow_curtain(c, rx, ry, 3, rl, lit_mat="foliage", mid_mat="green", shd_mat="green", sway_dir=-1 if rx < 32 else 1)

    thick_limb(c, [(24, 29, 6), (13, 21, 6), (7, 19, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(32, 31, 7), (45, 22, 6), (56, 20, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)

    # Left-bowed muscular trunk returning to wide root stance
    for y in range(25, 58):
        bow = -3 if 31 <= y <= 43 else (-1 if 27 <= y <= 47 else 0)
        tf = max(0.0, (y - 44) / 13.0)
        xl, xr = int(round(23 + bow - 7 * tf)), int(round(39 + bow + 8 * tf))
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, xr - xl)
            c.P(x, y, "cedar" if fx < 0.28 else ("wood" if fx < 0.68 else "darkwood"), 5 if fx < 0.14 else (3 if fx < 0.68 else 1))

    stamp_pad(c, 17, 33, 6, 5, "cedar", 5)
    stamp_pad(c, 34, 38, 6, 5, "wood", 3)
    thick_limb(c, [(22, 50, 5), (14, 56, 5), (9, 58, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(39, 50, 5), (48, 55, 5), (54, 58, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    c.R(25, 49, 8, 9, "darkwood", 0)
    stamp_pad(c, 42, 54, 8, 4, "moss", 3)
    stamp_pad(c, 11, 55, 6, 3, "moss", 4)

    sculpt_tuft_lobe(c, 13, 16, 10, 6, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=1511)
    sculpt_tuft_lobe(c, 50, 17, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=1512)
    sculpt_tuft_lobe(c, 29, 17, 12, 6, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=1513)
    sculpt_tuft_lobe(c, 20, 8, 11, 5, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=4, shd_t=2, seed=1514)
    sculpt_tuft_lobe(c, 42, 11, 10, 5, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=1515)

    for cx, cy, cw, cl, sw in [
        (5, 18, 3, 29, -1), (11, 19, 4, 31, -1), (18, 20, 3, 14, -1),
        (29, 21, 3, 12, 0), (41, 20, 3, 21, 1), (48, 19, 4, 32, 1), (56, 19, 3, 28, 1),
    ]:
        draw_willow_curtain(c, cx, cy, cw, cl, lit_mat="moss", mid_mat="foliage", shd_mat="green", sway_dir=sw)

    cleanup_confetti_and_selout(c)
    staggered_foot_shadow(c, 8, 59, 48)
    return c


def build_whomping_willow_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Squat triple-clubbed guardian willow with mossy boulder & right-shifted root cavern."""
    c = MaterialCanvas(64, 64, ramps)
    for rx, ry, rl in [(9, 23, 25), (17, 22, 24), (46, 21, 27), (53, 22, 26)]:
        draw_willow_curtain(c, rx, ry, 3, rl, lit_mat="foliage", mid_mat="green", shd_mat="green", sway_dir=-1 if rx < 32 else 1)

    draw_mossy_boulder(c, 9, 51, 10, 8, moss_mat="moss")
    thick_limb(c, [(25, 32, 6), (15, 25, 6), (8, 22, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(39, 31, 6), (49, 23, 6), (56, 20, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)

    for y in range(27, 58):
        knot = 3 if 36 <= y <= 44 else 0
        tf = max(0.0, (y - 45) / 12.0)
        xl, xr = int(round(22 - knot - 5 * tf)), int(round(42 + knot + 7 * tf))
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, xr - xl)
            plate = h32(x // 3, y // 3, 167) % 3
            if fx < 0.26:
                c.P(x, y, "cedar", 5 if fx < 0.14 else 4)
            elif fx < 0.56:
                c.P(x, y, "wood", 4 if plate == 0 else 3)
            elif fx < 0.80:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood", 1 if plate != 2 else 2)

    stamp_pad(c, 39, 35, 7, 5, "wood", 4)
    c.R(30, 49, 9, 9, "darkwood", 0)
    thick_limb(c, [(42, 49, 5), (50, 55, 5), (55, 58, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    stamp_pad(c, 20, 55, 7, 3, "moss", 4)
    stamp_pad(c, 45, 55, 7, 3, "moss", 3)

    sculpt_tuft_lobe(c, 13, 19, 10, 6, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=1611)
    sculpt_tuft_lobe(c, 51, 16, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=1612)
    sculpt_tuft_lobe(c, 32, 18, 13, 6, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=1613)
    sculpt_tuft_lobe(c, 23, 11, 10, 5, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=4, shd_t=2, seed=1614)
    sculpt_tuft_lobe(c, 39, 8, 11, 5, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=4, shd_t=1, seed=1615)

    for cx, cy, cw, cl, sw in [
        (5, 21, 3, 27, -1), (12, 21, 4, 28, -1), (20, 22, 3, 16, -1),
        (32, 22, 3, 11, 0), (43, 20, 3, 18, 1), (50, 19, 4, 31, 1), (57, 19, 3, 27, 1),
    ]:
        draw_willow_curtain(c, cx, cy, cw, cl, lit_mat="moss", mid_mat="foliage", shd_mat="green", sway_dir=sw)

    cleanup_confetti_and_selout(c)
    staggered_foot_shadow(c, 8, 59, 48)
    return c


# ── 7 & 8. wz-w05-tree-amethyst-maple-v2 / -v3 (64x64) ───────────────────────


def paint_petal_drift(c: MaterialCanvas, x: int, y: int, w: int, *, bright: bool = True) -> None:
    c.HL(x + 2, y, max(3, w - 4), "pink", 5 if bright else 4)
    c.HL(x + 1, y + 1, max(3, w - 2), "pink", 4 if bright else 3)
    c.HL(x + 1, y + 1, max(2, (w - 2) // 2), "cream", 5)
    c.HL(x, y + 2, w, "maple", 3 if bright else 2)


def build_amethyst_maple_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Forked twin-stem wind-swept amethyst maple with cascading left blossom shelf."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 14, 27, 10, 6, main_mat="maple", sec_mat="pink", top_t=3, mid_t=2, shd_t=0, seed=1701)
    sculpt_tuft_lobe(c, 49, 23, 10, 6, main_mat="maple", sec_mat="rooftile", top_t=3, mid_t=1, shd_t=0, seed=1702)

    # Forked twin plum-brown trunks
    thick_limb(c, [(31, 47, 6), (22, 35, 5), (12, 27, 4)], "cha", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 47, 6), (43, 33, 5), (52, 24, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    for y in range(44, 58):
        tf = max(0.0, (y - 46) / 11.0)
        xl, xr = int(round(27 - 7 * tf)), int(round(39 + 7 * tf))
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, xr - xl)
            c.P(x, y, "cha" if fx < 0.28 else ("wood" if fx < 0.6 else "darkwood"), 5 if fx < 0.16 else (3 if fx < 0.6 else 1))
    thick_limb(c, [(27, 51, 5), (17, 56, 4), (10, 58, 4)], "cha", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(39, 51, 5), (48, 56, 4), (54, 58, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    sculpt_tuft_lobe(c, 11, 24, 10, 6, main_mat="pink", sec_mat="maple", accent_mat="red", top_t=5, mid_t=3, shd_t=1, seed=1711)
    sculpt_tuft_lobe(c, 52, 20, 10, 6, main_mat="maple", sec_mat="pink", top_t=4, mid_t=2, shd_t=1, seed=1712)
    sculpt_tuft_lobe(c, 25, 23, 10, 6, main_mat="pink", sec_mat="red", top_t=5, mid_t=3, shd_t=1, seed=1713)
    sculpt_tuft_lobe(c, 40, 21, 10, 6, main_mat="maple", sec_mat="pink", top_t=4, mid_t=3, shd_t=1, seed=1714)
    sculpt_tuft_lobe(c, 19, 15, 10, 6, main_mat="pink", sec_mat="red", accent_mat="cream", top_t=5, mid_t=4, shd_t=1, seed=1715)
    sculpt_tuft_lobe(c, 34, 14, 11, 6, main_mat="pink", sec_mat="maple", top_t=5, mid_t=4, shd_t=1, seed=1716)
    sculpt_tuft_lobe(c, 46, 13, 10, 5, main_mat="red", sec_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=1717)
    sculpt_tuft_lobe(c, 37, 7, 10, 5, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=2, seed=1718)

    for px, py, pmat, pt in [(9, 37, "pink", 5), (15, 43, "cream", 6), (49, 36, "pink", 4), (54, 42, "red", 4)]:
        c.R(px, py, 2, 2, pmat, pt)
    draw_mossy_boulder(c, 28, 52, 10, 7, moss_mat="moss")
    paint_petal_drift(c, 8, 56, 12, bright=True)
    paint_petal_drift(c, 43, 56, 12, bright=False)

    cleanup_confetti_and_selout(c, foliage_mats={"pink", "maple", "red", "moss"})
    staggered_foot_shadow(c, 8, 59, 48)
    return c


def build_amethyst_maple_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Tall left-spired amethyst maple with braided root arch & rich glowing petal drifts."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 15, 23, 10, 6, main_mat="maple", sec_mat="pink", top_t=3, mid_t=2, shd_t=0, seed=1801)
    sculpt_tuft_lobe(c, 49, 27, 10, 6, main_mat="maple", sec_mat="rooftile", top_t=3, mid_t=1, shd_t=0, seed=1802)

    thick_limb(c, [(26, 33, 5), (16, 25, 5), (9, 22, 4)], "cha", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(35, 35, 5), (46, 29, 5), (54, 27, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    # Braided root-arch trunk
    thick_limb(c, [(28, 32, 6), (25, 44, 6), (18, 54, 5), (10, 58, 4)], "cha", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(34, 33, 6), (37, 45, 6), (45, 54, 5), (53, 58, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    c.R(28, 48, 7, 6, "darkwood", 1)

    sculpt_tuft_lobe(c, 12, 19, 10, 6, main_mat="pink", sec_mat="red", accent_mat="cream", top_t=5, mid_t=4, shd_t=1, seed=1811)
    sculpt_tuft_lobe(c, 51, 24, 10, 6, main_mat="maple", sec_mat="pink", top_t=4, mid_t=2, shd_t=1, seed=1812)
    sculpt_tuft_lobe(c, 26, 22, 11, 6, main_mat="pink", sec_mat="maple", top_t=5, mid_t=3, shd_t=1, seed=1813)
    sculpt_tuft_lobe(c, 40, 23, 10, 6, main_mat="red", sec_mat="maple", top_t=4, mid_t=3, shd_t=1, seed=1814)
    sculpt_tuft_lobe(c, 18, 12, 11, 6, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=1, seed=1815)
    sculpt_tuft_lobe(c, 34, 14, 11, 6, main_mat="pink", sec_mat="red", top_t=5, mid_t=4, shd_t=1, seed=1816)
    sculpt_tuft_lobe(c, 46, 17, 10, 5, main_mat="maple", sec_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=1817)
    sculpt_tuft_lobe(c, 23, 6, 10, 5, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=2, seed=1818)

    for px, py, pmat, pt in [(8, 35, "cream", 6), (13, 41, "pink", 5), (50, 38, "pink", 4), (55, 44, "red", 4)]:
        c.R(px, py, 2, 2, pmat, pt)
    stamp_pad(c, 26, 54, 11, 4, "moss", 3)
    paint_petal_drift(c, 9, 56, 11, bright=True)
    paint_petal_drift(c, 27, 56, 10, bright=True)
    paint_petal_drift(c, 44, 56, 11, bright=False)

    cleanup_confetti_and_selout(c, foliage_mats={"pink", "maple", "red", "moss"})
    staggered_foot_shadow(c, 8, 59, 48)
    return c


# ── 9 & 10. wz-w05-tree-starlight-spruce-v2 / -v3 (48x64) ────────────────────
# Base empty cells: (0, 0) and (2, 0) -> keep y=0..15 strictly inside x=16..31!


def paint_spruce_spire(
    c: MaterialCanvas,
     tiers: list[tuple[int, int, int, int, int]],
) -> None:
    for idx, (cx, y_top, y_bot, hw, nb) in enumerate(tiers):
        th = y_bot - y_top
        if idx > 0:
            for sx in range(cx - hw + 1, cx + hw):
                dn = (sx - cx) / max(1.0, hw)
                drop = int(round(2.0 * (1.0 - dn * dn)))
                for sy in range(y_bot - 1 + drop, y_bot + 1 + drop):
                    g = c.get(sx, sy)
                    if g and g[0] in ("midori", "teal", "blue"):
                        c.P(sx, sy, "teal", 0 if sy == y_bot - 1 + drop else 1)

        for y in range(y_top, y_bot):
            tp = (y - y_top) / max(1.0, th - 1)
            chw = max(2, int(round(2 + (hw - 2) * (tp ** 0.85))))
            for x in range(cx - chw, cx + chw + 1):
                nx = (x - cx) / max(1.0, chw)
                py = y + int(round(1.9 * (1.0 - nx * nx) * tp))
                lit = -nx * 0.68 + (0.38 - tp * 0.50)
                if lit > 0.40:
                    c.P(x, py, "teal", 4)
                elif lit > 0.12:
                    c.P(x, py, "teal" if (x + idx) % 2 == 0 else "midori", 3 if (x + idx) % 2 == 0 else 4)
                elif lit > -0.20:
                    c.P(x, py, "midori" if (x // 3 + idx) % 2 == 0 else "teal", 3 if (x // 3 + idx) % 2 == 0 else 2)
                elif lit > -0.48:
                    c.P(x, py, "teal", 1)
                else:
                    c.P(x, py, "blue" if (y + idx) % 2 == 0 else "teal", 0)

        for b in range(nb):
            u = -1.0 + 2.0 * b / max(1, nb - 1) if nb > 1 else 0.0
            bx = cx + int(round(u * (hw - 2.5)))
            by = y_bot - 2 + int(round(2.0 * (1.0 - u * u)))
            fw = 4 if hw >= 10 else 3
            if u < -0.22:
                draw_tuft(c, bx, by - 2, fw, 3, "teal", 4, 3, crest_dx=-1)
            elif u < 0.25:
                draw_tuft(c, bx, by - 2, fw + 1, 3, "midori", 4, 2)
            else:
                draw_tuft(c, bx, by - 2, fw, 3, "teal", 2, 1, crest_dx=1)


def build_starlight_spruce_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Tall main starlight spruce + snug companion young sapling spruce on front-left."""
    c = MaterialCanvas(48, 64, ramps)
    draw_mossy_boulder(c, 29, 51, 11, 8, moss_mat="teal")

    # Main trunk (right-of-center cx=26) + sapling trunk (cx=13)
    for y in range(44, 59):
        for x in range(23, 30):
            c.P(x, y, "wood" if x < 27 else "darkwood", 4 if x == 23 else (3 if x < 27 else 1))
    for y in range(49, 59):
        for x in range(11, 16):
            c.P(x, y, "wood" if x < 14 else "darkwood", 4 if x == 11 else 2)

    # Tall main spire (top tiers at y < 16 strictly inside x=16..31!)
    paint_spruce_spire(
        c,
        [
            (26, 36, 50, 15, 6),
            (26, 28, 42, 13, 5),
            (26, 20, 33, 11, 5),
            (25, 13, 25, 7, 4),
            (25, 7, 17, 5, 3),
            (25, 3, 11, 4, 3),
        ],
    )
    c.R(24, 2, 2, 3, "teal", 5)

    # Companion young front-left sapling spruce (y=25..53, x=4..22 -> strictly y >= 16!)
    paint_spruce_spire(
        c,
        [
            (13, 41, 53, 9, 4),
            (13, 33, 45, 7, 4),
            (13, 25, 36, 5, 3),
        ],
    )
    c.R(12, 24, 2, 3, "teal", 5)

    # Ensure (0,0) and (2,0) stay clear before selout so no amputated edges appear
    c.R(0, 0, 16, 16, None)
    c.R(32, 0, 16, 16, None)

    for gx, gy in [(24, 4), (21, 15), (29, 21), (12, 27), (25, 32), (16, 43), (33, 42)]:
        c.R(gx, gy, 2, 2, "yellow", 5)
        c.P(gx + 1, gy + 1, "orange", 4)
    for cx_m, cy_m in [(26, 10), (22, 22), (31, 29), (9, 37), (22, 41), (11, 48), (36, 46)]:
        c.R(cx_m, cy_m, 2, 2, "teal", 5)
        c.P(cx_m, cy_m, "coolwhite", 5)

    cleanup_confetti_and_selout(c, foliage_mats={"teal", "midori"})
    staggered_foot_shadow(c, 6, 59, 35)
    return c


def build_starlight_spruce_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Wind-curved ancient alpine starlight spruce with exposed gnarled trunk & left rune rock."""
    c = MaterialCanvas(48, 64, ramps)
    draw_mossy_boulder(c, 7, 50, 12, 8, moss_mat="moss")
    c.R(11, 53, 2, 3, "teal", 5)  # Tiny glowing rune glint on boulder

    # Wind-curved gnarled trunk exposed higher up (y=40..58) with flared right roots
    thick_limb(c, [(22, 39, 6), (25, 48, 7), (26, 56, 8)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(28, 51, 4), (35, 56, 4), (40, 58, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    stamp_pad(c, 31, 55, 7, 3, "teal", 3)

    # Gently wind-swept conical tiers curving from cx=22 at top to cx=25 at broad lower skirt
    paint_spruce_spire(
        c,
        [
            (25, 34, 48, 17, 7),
            (24, 27, 40, 15, 6),
            (23, 19, 32, 12, 5),
            (23, 13, 24, 7, 4),
            (23, 7, 17, 5, 3),
            (22, 3, 11, 4, 3),
        ],
    )
    c.R(21, 2, 2, 3, "teal", 5)
    c.R(0, 0, 16, 16, None)
    c.R(32, 0, 16, 16, None)

    for gx, gy in [(21, 5), (25, 14), (17, 21), (29, 26), (14, 34), (32, 37), (21, 43)]:
        c.R(gx, gy, 2, 2, "yellow", 5)
        c.P(gx + 1, gy + 1, "orange", 4)
    for cx_m, cy_m in [(23, 10), (19, 17), (26, 22), (12, 28), (23, 35), (36, 42), (15, 42)]:
        c.R(cx_m, cy_m, 2, 2, "teal", 5)
        c.P(cx_m, cy_m, "coolwhite", 5)

    cleanup_confetti_and_selout(c, foliage_mats={"teal", "midori"})
    staggered_foot_shadow(c, 7, 59, 34)
    return c


# ── 11 & 12. wz-w05-bush-glow-toadstool-giant-v2 / -v3 (48x48) ───────────────


def paint_stalk(
    c: MaterialCanvas,
    x_top: int,
    y_top: int,
    x_bot: int,
    y_bot: int,
    w_top: int,
    w_bot: int,
) -> None:
    steps = max(1, y_bot - y_top)
    for k in range(steps + 1):
        f = k / steps
        y = y_top + k
        xc = round(x_top + (x_bot - x_top) * f)
        w = max(2, round(w_top + (w_bot - w_top) * f))
        x0 = xc - w // 2
        for i in range(w):
            if k <= 1:
                c.P(x0 + i, y, "teal" if i < w // 2 else "blue", 2 if i < w // 2 else 1)
            elif i == 0:
                c.P(x0 + i, y, "white", 6 if (k // 4) % 2 == 0 else 5)
            elif i < max(2, w // 2):
                c.P(x0 + i, y, "cream" if ((k // 4 + i // 2) % 3 != 0) else "white", 5)
            elif i < w - 1:
                c.P(x0 + i, y, "coolwhite", 3 if (k // 4) % 2 == 0 else 4)
            else:
                c.P(x0 + i, y, "coolwhite", 1)


def paint_glow_mushroom_cap(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rows: list[tuple[int, int, int]],
    mat: str,
    *,
    accent_mat: str = "teal",
    spots: list[tuple[int, int, int, int]] | None = None,
    spot_mat: str = "coolwhite",
) -> None:
    nr = len(rows)
    for idx, (dy, dx0, w) in enumerate(rows):
        y = cy + dy
        x0 = cx + dx0
        fy = idx / max(1, nr - 1)
        for i in range(w):
            x = x0 + i
            fx = i / max(1, w - 1)
            if idx == nr - 1:
                c.P(x, y, mat, 3 if fx < 0.28 else 1)
            elif fy <= 0.34 and fx <= 0.48:
                c.P(x, y, accent_mat if (fx <= 0.26 and fy <= 0.22) else mat, 5 if ((x // 3 + y // 2) % 3 != 0) else 4)
            elif fy <= 0.62 and fx <= 0.72:
                _, ct = tex_cluster(x, y, mat, 4, s=cx + cy, scale=3, amt=0.32)
                c.P(x, y, mat, max(3, min(5, ct)))
            elif fx > 0.82 or fy > 0.78:
                c.P(x, y, mat, 1 if (fx > 0.85 and fy > 0.55) else 2)
            else:
                c.P(x, y, mat, 3 if fx < 0.62 else 2)

    if spots:
        for sx, sy, sw, sh in spots:
            for j in range(sh):
                for i in range(sw):
                    px, py = cx + sx + i, cy + sy + j
                    if c.on(px, py):
                        c.P(px, py, spot_mat if (i + j <= (sw + sh) // 2) else accent_mat, 5)

    last_dy, last_dx0, last_w = rows[-1]
    gy = cy + last_dy + 1
    gx0 = cx + last_dx0 + 2
    gw = max(2, last_w - 4)
    for i in range(gw):
        c.P(gx0 + i, gy, "glass" if i >= gw // 2 else "coolwhite", 6 if i < gw // 2 else 4)


def build_bush_glow_toadstool_giant_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Twin outward-arching cyan & blue giant toadstools over a mossy nurse root-log."""
    c = MaterialCanvas(48, 48, ramps)

    # Mossy fallen nurse log & root base across x=4..43, y=32..42
    c.box3(6, 34, 36, 4, 5, "wood", tt=4, ft=2, seed=61)
    stamp_pad(c, 5, 33, 10, 4, "moss", 4)
    stamp_pad(c, 20, 37, 11, 5, "foliage", 3)
    stamp_pad(c, 33, 33, 10, 5, "moss", 3)

    # Left-arching tall royal-BLUE dome (cx=14, cy=11)
    cap_left_blue = [
        (-5, -4, 9), (-4, -7, 14), (-3, -9, 18), (-2, -10, 20),
        (-1, -10, 20), (0, -9, 18), (1, -8, 16),
    ]
    paint_stalk(c, 14, 14, 18, 36, 5, 7)
    paint_glow_mushroom_cap(
        c, 14, 11, cap_left_blue, "blue", accent_mat="teal",
        spots=[(-6, -3, 3, 2), (0, -4, 3, 2), (3, -1, 2, 2)],
    )

    # Right-arching broad glowing CYAN-TEAL hero dome (cx=33, cy=16)
    cap_right_teal = [
        (-6, -5, 10), (-5, -8, 16), (-4, -10, 20), (-3, -11, 22),
        (-2, -11, 22), (-1, -11, 22), (0, -10, 20), (1, -8, 16),
    ]
    paint_stalk(c, 33, 19, 29, 38, 6, 7)
    paint_glow_mushroom_cap(
        c, 33, 16, cap_right_teal, "teal", accent_mat="teal",
        spots=[(-7, -3, 3, 2), (-1, -5, 3, 2), (4, -2, 3, 2)],
    )
    c.R(29, 12, 2, 2, "yellow", 5)

    # Center-front medium royal-BLUE cap + left-front sprouting cyan cap
    cap_mid = [(-4, -3, 7), (-3, -5, 11), (-2, -7, 14), (-1, -7, 14), (0, -6, 12)]
    paint_stalk(c, 23, 30, 23, 40, 4, 5)
    paint_glow_mushroom_cap(c, 23, 28, cap_mid, "blue", accent_mat="teal", spots=[(-3, -2, 2, 2), (2, -2, 2, 2)])

    cap_sm = [(-3, -2, 5), (-2, -4, 8), (-1, -4, 9), (0, -3, 7)]
    paint_stalk(c, 9, 35, 10, 40, 3, 3)
    paint_glow_mushroom_cap(c, 9, 34, cap_sm, "teal", accent_mat="teal", spots=[(-2, -2, 2, 2)])

    cleanup_confetti_and_selout(c, foliage_mats={"moss", "foliage"})
    staggered_foot_shadow(c, 5, 42, 38)
    return c


def build_bush_glow_toadstool_giant_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Five-cap tiered cyan-and-blue wizard toadstool pagoda cluster over mossy boulder & roots."""
    c = MaterialCanvas(48, 48, ramps)

    draw_mossy_boulder(c, 18, 33, 14, 9, moss_mat="moss")
    thick_limb(c, [(19, 35, 4), (10, 39, 4), (5, 41, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(31, 35, 4), (38, 39, 4), (43, 41, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    stamp_pad(c, 6, 37, 9, 4, "foliage", 3)
    stamp_pad(c, 34, 37, 9, 4, "moss", 3)

    # Central towering monarch CYAN-TEAL dome (cx=24, cy=11 -> spans top-left, top-mid, top-right!)
    cap_monarch = [
        (-6, -6, 12), (-5, -9, 18), (-4, -11, 22), (-3, -12, 24),
        (-2, -13, 26), (-1, -13, 26), (0, -12, 24), (1, -10, 20),
    ]
    paint_stalk(c, 24, 14, 24, 35, 6, 8)
    paint_glow_mushroom_cap(
        c, 24, 11, cap_monarch, "teal", accent_mat="teal",
        spots=[(-8, -3, 3, 2), (-2, -5, 3, 2), (4, -3, 3, 2), (0, -1, 2, 2)],
    )
    c.R(19, 7, 2, 2, "yellow", 5)

    # Mid-left royal-BLUE cap (cx=11, cy=23) & mid-right bright TEAL-BLUE cap (cx=37, cy=22)
    cap_side = [(-4, -4, 8), (-3, -6, 12), (-2, -8, 16), (-1, -8, 16), (0, -7, 14)]
    paint_stalk(c, 11, 25, 13, 39, 4, 5)
    paint_glow_mushroom_cap(c, 11, 23, cap_side, "blue", accent_mat="teal", spots=[(-4, -2, 3, 2), (2, -2, 2, 2)])

    paint_stalk(c, 37, 24, 35, 39, 4, 5)
    paint_glow_mushroom_cap(c, 37, 22, cap_side, "blue", accent_mat="teal", spots=[(-4, -3, 2, 2), (1, -2, 3, 2)])

    # Two small foreground glowing caps (front-left teal, front-right blue)
    cap_sm = [(-3, -2, 5), (-2, -4, 8), (-1, -5, 10), (0, -4, 8)]
    paint_stalk(c, 15, 35, 15, 41, 3, 4)
    paint_glow_mushroom_cap(c, 15, 34, cap_sm, "teal", accent_mat="teal", spots=[(-2, -2, 2, 2)])

    paint_stalk(c, 33, 35, 33, 41, 3, 4)
    paint_glow_mushroom_cap(c, 33, 34, cap_sm, "blue", accent_mat="teal", spots=[(-1, -2, 2, 2)])

    cleanup_confetti_and_selout(c, foliage_mats={"moss", "foliage"})
    staggered_foot_shadow(c, 5, 42, 39)
    return c


BUILDERS = {
    "wz-w05-tree-ancient-rune-oak-v2": build_ancient_rune_oak_v2,
    "wz-w05-tree-ancient-rune-oak-v3": build_ancient_rune_oak_v3,
    "wz-w05-tree-silver-unicorn-birch-v2": build_silver_unicorn_birch_v2,
    "wz-w05-tree-silver-unicorn-birch-v3": build_silver_unicorn_birch_v3,
    "wz-w05-tree-whomping-willow-v2": build_whomping_willow_v2,
    "wz-w05-tree-whomping-willow-v3": build_whomping_willow_v3,
    "wz-w05-tree-amethyst-maple-v2": build_amethyst_maple_v2,
    "wz-w05-tree-amethyst-maple-v3": build_amethyst_maple_v3,
    "wz-w05-tree-starlight-spruce-v2": build_starlight_spruce_v2,
    "wz-w05-tree-starlight-spruce-v3": build_starlight_spruce_v3,
    "wz-w05-bush-glow-toadstool-giant-v2": build_bush_glow_toadstool_giant_v2,
    "wz-w05-bush-glow-toadstool-giant-v3": build_bush_glow_toadstool_giant_v3,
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
    items = catalog["batches"]["w05_v01"]["items"]

    generated: dict[str, np.ndarray] = {}
    by_variant_of: dict[str, list[str]] = {}

    for item in items:
        item_id = item["id"]
        base_png_path = CAT_DIR / item["basePng"]
        base_img = Image.open(base_png_path).convert("RGBA")
        canvas = BUILDERS[item_id](ramps)
        raw_img = canvas.to_image()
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
