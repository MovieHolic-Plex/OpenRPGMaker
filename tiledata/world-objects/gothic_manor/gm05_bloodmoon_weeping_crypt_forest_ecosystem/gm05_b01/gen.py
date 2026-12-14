#!/usr/bin/env python3
"""gm05_b01 generator: 8 palette-locked 3/4 pixel-art Gothic forest landmarks & trees (GM05).

Items (gothic-manor.json):
  1. gm-w05-elder-crypt-waterfall-yew (80x80, 5x5) — cascading blue waterfall (>=8px vertical run)
  2. gm-w05-elder-bloodmoon-oak       (80x80, 5x5) — flickering orange/yellow shrine candles
  3. gm-w05-grove-mist-cypress        (80x64, 5x4) — 4 spire-shaped dark-teal cemetery cypresses
  4. gm-w05-arch-crimson-rose-thorns  (80x64, 5x4) — clear 2-tile center walkway (x=24..55, y>=28)
  5. gm-w05-tree-cemetery-cypress     (32x64, 2x4) — columnar dark-emerald/teal cypress spire
  6. gm-w05-tree-crimson-blood-maple  (64x64, 4x4) — crimson-and-scarlet stepped leaf shelves
  7. gm-w05-tree-mourning-willow      (64x64, 4x4) — drooping muted-teal & moss willow curtains
  8. gm-w05-tree-twisted-manor-oak    (64x64, 4x4) — asymmetric dark Gothic oak gripping stone
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/gothic-manor.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared Sculpting Primitives (OPRN v5 + Derek Yu v3.1) ────────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky leaf, moss, or bark cluster (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def stamp_rose(c: MaterialCanvas, cx: int, cy: int, *, big: bool = False, lit_bias: int = 0) -> None:
    """Sculpt a 3x3 or 4x3 crimson Gothic rose blossom with moonlight pink/red petal swirl."""
    if big:
        c.R(cx - 1, cy - 1, 4, 3, "maple", max(1, min(5, 2 + lit_bias)))
        c.R(cx - 1, cy - 1, 3, 2, "red", max(2, min(5, 3 + lit_bias)))
        c.HL(cx - 1, cy - 1, 2, "pink", max(3, min(5, 4 + lit_bias)))
        c.P(cx + 1, cy, "red", max(2, min(5, 4 + lit_bias)))
        c.P(cx + 2, cy + 1, "maple", 1)
    else:
        c.R(cx - 1, cy - 1, 3, 3, "maple", max(1, min(5, 2 + lit_bias)))
        c.R(cx - 1, cy - 1, 2, 2, "red", max(2, min(5, 4 + lit_bias)))
        c.P(cx - 1, cy - 1, "pink", max(3, min(5, 4 + lit_bias)))
        c.P(cx + 1, cy + 1, "maple", 1)


def thick_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    mat_lit: str = "cedar",
    mat_mid: str = "wood",
    mat_shd: str = "darkwood",
    *,
    lit_t: int = 4,
    mid_t: int = 2,
    shd_t: int = 1,
    horiz: bool = False,
    seed: int = 7,
) -> None:
    """Sculpt a curved 3-7px 3D root or gnarled bough with 45-deg top-left moonlight & bark grain."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.1), 1)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            for o in range(-half, -half + w):
                px = int(round(cx)) + (0 if horiz else o)
                py = int(round(cy)) + (o if horiz else 0)
                frac = (o + half) / max(1, w - 1)
                grain = (h32(px // 2, py // 3, seed + idx) % 3) - 1
                if frac <= 0.28:
                    c.P(px, py, mat_lit, max(1, lit_t + (0 if grain >= 0 else -1)))
                elif frac <= 0.66:
                    c.P(px, py, mat_mid, max(1, mid_t + (1 if grain > 0 else 0)))
                else:
                    c.P(px, py, mat_shd, max(0, shd_t + (0 if grain >= 0 else -1)))


def paint_gnarled_trunk(
    c: MaterialCanvas,
    x_center: float,
    y_top: int,
    y_bot: int,
    hw_top: float,
    hw_bot: float,
    *,
    sway_amp: float = 1.6,
    sway_freq: float = 3.2,
    lit_mat: str = "cedar",
    mid_mat: str = "wood",
    shd_mat: str = "darkwood",
    lit_bias: float = 0.0,
    seed: int = 11,
) -> None:
    """Sculpt a fluted, gnarled Gothic tree trunk with vertical bark ridges and zero flat blocks."""
    span_y = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        ty = (y - y_top) / span_y
        flare = (ty ** 1.6) * 1.15
        hw = hw_top + (hw_bot - hw_top) * min(1.0, flare * 0.72 + ty * 0.35)
        sway = math.sin(ty * sway_freq + seed) * sway_amp
        xl = int(round(x_center + sway - hw))
        xr = int(round(x_center + sway + hw))
        w = max(4, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1) - lit_bias
            ridge = (x + int(round(sway))) // 2
            seam = ((x + int(round(sway))) % 4) == 3
            plate = h32(ridge, y // 4, seed) % 3
            if fx < 0.22:
                c.P(x, y, lit_mat if plate != 2 else mid_mat, 5 if (fx < 0.11 and plate == 0) else 4)
            elif fx < 0.52:
                c.P(x, y, mid_mat, (4 if plate == 0 else 3) if not seam else 2)
            elif fx < 0.78:
                c.P(x, y, mid_mat if not seam else shd_mat, 2 if plate != 2 else 1)
            else:
                c.P(x, y, shd_mat, 1 if (fx < 0.91 and plate != 0) else 0)


def sculpt_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "teal",
    accent_mat: str | None = "moss",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt one distinct 3D Keyaki leaf-tuft lobe with serrated 2-5px tabs & 45-deg top-left light."""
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

    n_tabs = max(7, (rx + ry) // 2 + 2)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.07
        tx = int(round(cx + math.cos(ang) * (rx - 0.4)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.4)))
        tw, th = 3 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                mask.add((tx - tw // 2 + dx, ty - th // 2 + dy))

    crease_mats = {"foliage", "green", "moss", "midori", "teal", "lawn", "maple", "red", "aka", "pink"}
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in crease_mats:
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.16
        lit = -0.54 * nx - 0.80 * ny + cj
        use_sec = (h32(bx, by, seed + 31) % 3) == 0
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.50 or lit < -0.44:
            t = min(rmax, shd_t)
        elif lit < -0.06:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        # Micro-tuft break so zero large flat rectangles form inside big lobes
        if (h32(x // 2, y // 2, seed + 59) % 4) == 0:
            t = max(0, min(rmax, t + (1 if lit > 0 else -1)))
        c.P(x, y, mat, max(0, t))

    fan_offsets = [
        (-rx // 2, -ry // 2, 4, 2, top_t, accent_mat or main_mat),
        (-2, -ry + 2, 4, 2, top_t, main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), accent_mat or main_mat),
        (-rx // 2 + 1, 0, 4, 3, min(n_main - 1, mid_t + 1), main_mat),
        (1, 1, 4, 2, mid_t, sec_mat),
        (-3, 2, 3, 2, max(shd_t, mid_t - 1), sec_mat),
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


def sculpt_cypress_spire(
    c: MaterialCanvas,
    cx_base: float,
    y_top: int,
    y_bot: int,
    max_hw: float,
    *,
    lean_top_dx: float = 0.0,
    main_mat: str = "foliage",
    sec_mat: str = "teal",
    crest_mat: str = "moss",
    tone_shift: int = 0,
    seed: int = 1,
) -> None:
    """Sculpt a flame/columnar 3/4 cemetery cypress spire from upward-tiered 2-4px scale tufts."""
    h_span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        v = (y - y_top) / h_span  # 0 at apex, 1 at base
        cx = cx_base + lean_top_dx * ((1.0 - v) ** 1.35)
        # Flame-columnar profile: narrow spire tip, swells at v=0.62, tapers slightly at skirt
        if v < 0.14:
            prof = 0.18 + (v / 0.14) * 0.34
        elif v < 0.78:
            prof = 0.52 + math.sin(((v - 0.14) / 0.64) * math.pi * 0.72) * 0.48
        else:
            prof = 1.0 - ((v - 0.78) / 0.22) * 0.22
        tier_id = (y - y_top) // 4
        tier_phase = (y - y_top) % 4
        # Serrated upward cypress flame notches on outer silhouette
        notch_l = 1 if (tier_phase == 0 and h32(tier_id, 1, seed) % 2 == 0) else 0
        notch_r = 1 if (tier_phase == 0 and h32(tier_id, 2, seed) % 2 == 0) else 0
        hw = max(1.0, max_hw * prof)
        xl = int(round(cx - hw)) + notch_l
        xr = int(round(cx + hw)) - notch_r
        if xr < xl:
            xr = xl
        w = max(1, xr - xl + 1)
        for x in range(xl, xr + 1):
            nx = (x - cx) / max(1.0, hw)
            tuft_col = (x + (tier_id % 2) * 2) // 3
            jitter = ((h32(tuft_col, tier_id, seed + 13) % 3) - 1) * 0.22
            lit = -0.68 * nx - 0.26 * (v - 0.45) + jitter
            if tier_phase == 3 and (x + tier_id) % 2 == 0:
                lit -= 0.35  # stepped inter-tier dark scale undercut
            use_sec = (h32(tuft_col, tier_id, seed + 29) % 3) == 0
            mat = sec_mat if use_sec else main_mat
            if lit > 0.52 and nx < -0.15:
                mat = crest_mat if (h32(tuft_col, tier_id, seed + 47) % 3 == 0) else main_mat
                t = 5 + tone_shift
            elif lit > 0.18:
                t = 4 + tone_shift
            elif lit > -0.18:
                t = 3 + tone_shift
            elif lit > -0.48:
                t = 2 + tone_shift
            else:
                t = 1 + tone_shift
            if v > 0.88 or (nx > 0.55 and tier_phase >= 2):
                t = min(t, 1 + max(0, tone_shift))
            rmax = c.ramp_len(mat) - 1
            c.P(x, y, mat, max(0, min(rmax, t)))


def paint_mossy_stone(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    mat: str = "stone",
    moss_mat: str = "moss",
    seed: int = 17,
) -> None:
    """Sculpt a 3/4 weathered Gothic block/headstone plinth (~40% top plane + mossy cap)."""
    c.box3(x, y, w, top_h, front_h, mat, tt=4, ft=2, seed=seed)
    if w >= 6:
        c.P(x, y, None)
        c.P(x + w - 1, y, None)
    mw = max(3, int(w * 0.62))
    stamp_pad(c, x + 1, y, mw, max(2, top_h - 1), moss_mat, 4)
    if mw >= 4:
        stamp_pad(c, x + 1, y, max(2, mw - 2), 2, moss_mat, 5)


def cleanup_confetti_and_selout(c: MaterialCanvas, *, preserve_bright: set[str] | None = None) -> None:
    """Remove isolated 1px single-tone confetti, then apply Derek Yu v3.1 selective outline."""
    keep_bright = {"orange", "yellow", "blue", "coolwhite", "white", "pink"} | (preserve_bright or set())
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in ("ink",) or cur[0] in keep_bright:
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
    foliage_mats = {"foliage", "green", "moss", "midori", "teal", "lawn", "maple", "red", "aka"}
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink" or cell[0] in keep_bright:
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
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.66 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, min(tone, 2))


# ── Item 1: gm-w05-elder-crypt-waterfall-yew (80x80) ─────────────────────────


def build_elder_crypt_waterfall_yew(ramps: PaletteRamps) -> MaterialCanvas:
    """Monumental 3/4 gnarled darkwood Gothic yew gripping carved stone ruins with cascading blue waterfall."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Rear shaded evergreen yew bough pockets
    sculpt_tuft_lobe(c, 18, 29, 12, 7, main_mat="foliage", sec_mat="teal", top_t=3, mid_t=2, shd_t=0, seed=101)
    sculpt_tuft_lobe(c, 62, 30, 12, 7, main_mat="foliage", sec_mat="midori", top_t=3, mid_t=1, shd_t=0, seed=102)

    # 2. Carved 3/4 Gothic Crypt Ruin Ledge & Basin (x=14..68, y=38..74)
    # Upper 3/4 stone ruin terrace (10px top plane y=38..47, 22px carved front wall y=48..69)
    c.box3(16, 38, 50, 10, 22, "flagstone", tt=4, ft=2, seed=33)
    c.R(16, 38, 2, 2, None)
    c.R(64, 38, 2, 2, None)
    c.F(18, 39, 46, 8, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "stone", 4 if lx < 30 else 3, s=41, scale=3, amt=0.35))
    c.HL(18, 47, 46, "stone", 5)
    c.HL(17, 48, 48, "kawara", 1)

    # Carved Gothic lancet blind-arcade niches on left & right stone ruin wings
    for nx in (21, 56):
        c.R(nx, 51, 7, 13, "kawara", 0)
        c.HL(nx + 1, 50, 5, "kawara", 0)
        c.HL(nx + 2, 49, 3, "kawara", 0)
        c.VL(nx, 51, 13, "stone", 3)
        c.HL(nx, 64, 7, "stone", 4)
    # Moss pads draping the 3/4 ruin top terrace
    stamp_pad(c, 17, 38, 11, 5, "moss", 4)
    stamp_pad(c, 18, 38, 7, 3, "moss", 5)
    stamp_pad(c, 53, 39, 11, 5, "moss", 3)
    stamp_pad(c, 55, 39, 6, 3, "teal", 4)

    # Lower 3/4 splash basin rim (x=28..58, y=65..75)
    c.box3(28, 65, 30, 5, 6, "stone", tt=4, ft=2, seed=55)

    # 3. Monumental Gnarled Gothic Yew Trunk & Strangler Roots clamping the crypt stone
    paint_gnarled_trunk(c, 31.0, 25, 52, 6.5, 8.5, lit_mat="cedar", mid_mat="wood", shd_mat="darkwood", seed=17)
    thick_limb(c, [(25, 35, 6), (15, 28, 5), (8, 25, 4)], horiz=True, lit_t=4, mid_t=3, shd_t=1, seed=21)
    thick_limb(c, [(37, 34, 6), (52, 28, 5), (66, 26, 4)], horiz=True, lit_t=4, mid_t=2, shd_t=1, seed=22)

    # Thick strangler roots clamping OVER the 3/4 crypt ledge and flanking the waterfall chute
    thick_limb(c, [(26, 40, 6), (20, 46, 5), (17, 58, 5), (13, 70, 5), (10, 75, 4)], lit_t=5, mid_t=3, shd_t=1, seed=31)
    thick_limb(c, [(31, 41, 5), (32, 49, 5), (31, 63, 4), (26, 74, 4)], lit_t=4, mid_t=3, shd_t=1, seed=32)
    thick_limb(c, [(37, 39, 5), (49, 43, 4), (53, 51, 4), (54, 64, 4), (60, 74, 4)], lit_t=4, mid_t=2, shd_t=1, seed=33)
    thick_limb(c, [(58, 44, 4), (65, 54, 4), (69, 68, 4), (71, 73, 3)], lit_t=3, mid_t=2, shd_t=0, seed=34)

    # 4. Multi-Lobed Dark Evergreen Gothic Yew Canopy + Crimson Aril Berries
    sculpt_tuft_lobe(c, 12, 24, 10, 6, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=201)
    sculpt_tuft_lobe(c, 67, 25, 10, 6, main_mat="foliage", sec_mat="midori", accent_mat="teal", top_t=4, mid_t=2, shd_t=0, seed=202)
    sculpt_tuft_lobe(c, 28, 25, 13, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=203)
    sculpt_tuft_lobe(c, 50, 25, 13, 7, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=204)

    sculpt_tuft_lobe(c, 20, 15, 12, 7, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=205)
    sculpt_tuft_lobe(c, 58, 16, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=206)
    sculpt_tuft_lobe(c, 39, 16, 13, 7, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=207)

    sculpt_tuft_lobe(c, 29, 8, 11, 5, main_mat="foliage", sec_mat="moss", accent_mat="teal", top_t=6, mid_t=4, shd_t=2, seed=208)
    sculpt_tuft_lobe(c, 47, 9, 11, 5, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=209)

    # Vivid crimson yew aril berry clusters (2x2 / 3x2 stepped clusters)
    for bx, by, lt in ((17, 13, 4), (27, 21, 5), (36, 12, 4), (48, 20, 4), (60, 22, 3), (12, 22, 4)):
        c.R(bx, by, 2, 2, "red", lt)
        c.P(bx - 1, by, "pink", min(5, lt + 1))
        c.P(bx + 1, by + 1, "maple", 2)

    cleanup_confetti_and_selout(c)

    # 5. HOOK: Cascading Moonlight-Blue Waterfall (x=38..46, y=42..71 -> 26px continuous vertical blue run!)
    # Recessed dark wet stone waterfall channel flanking the water column
    c.R(36, 43, 2, 25, "kawara", 1)
    c.R(47, 43, 2, 25, "kawara", 0)
    # Upper 3/4 spring channel feeding the lip (y=41..45, x=38..46)
    for y in range(41, 46):
        for x in range(38, 47):
            tone = 5 if (x in (39, 40, 43) and y == 45) else (4 if (x + y) % 3 == 0 else 3)
            c.P(x, y, "blue", tone)
    # Vertical plunging cascade (y=46..68 = 23px unbroken vertical blue run across 8px width -> 23 >= 8*0.65 & >=8px!)
    for y in range(46, 69):
        for x in range(38, 46):
            col_band = (x - 38)
            streak = (y // 3 + col_band) % 4
            if col_band in (0, 7):
                t = 2 if (y // 2) % 2 == 0 else 1
            elif col_band in (1, 2, 4):
                t = 5 if streak == 0 else (4 if streak in (1, 2) else 3)
            else:
                t = 4 if streak == 1 else (3 if streak == 2 else 2)
            c.P(x, y, "blue", t)
    # Rippling moonlight-blue lower splash pool inside stone basin (x=31..55, y=67..71)
    for y in range(67, 72):
        for x in range(31, 55):
            d_fall = abs(x - 42) + abs(y - 68) * 2
            if d_fall <= 4:
                c.P(x, y, "blue", 5)
            elif (x // 3 + y) % 3 == 0:
                c.P(x, y, "blue", 4)
            else:
                c.P(x, y, "blue", 3 if y < 70 else 2)
    # Crisp coolwhite splash mist clusters strictly flanking base (keeping x=39..45 pure unbroken blue!)
    stamp_pad(c, 35, 67, 3, 2, "coolwhite", 5)
    stamp_pad(c, 46, 67, 3, 2, "coolwhite", 4)

    # 6. Grounded 2px opaque foot_shadow
    c.foot_shadow(8, 75, 19, h=2, mat="ink", t=0)
    c.foot_shadow(28, 76, 30, h=2, mat="ink", t=0)
    c.foot_shadow(59, 74, 14, h=2, mat="ink", t=0)
    return c


# ── Item 2: gm-w05-elder-bloodmoon-oak (80x80) ───────────────────────────────


def _paint_shrine_candle(c: MaterialCanvas, x: int, y_base: int, h_wax: int = 4) -> None:
    """Paint a 3/4 tallow shrine candle with yellow/cream wax + flickering orange & yellow flame."""
    # Wax column (2px wide) + melted wax drip
    for dy in range(h_wax):
        c.P(x, y_base - dy, "yellow", 4 if dy == h_wax - 1 else 3)
        c.P(x + 1, y_base - dy, "cream", 3 if dy == h_wax - 1 else 2)
    # Bright flickering flame (3px tall x 2px wide using BOTH orange[3..5] and yellow[4..5]!)
    fy = y_base - h_wax - 1
    c.P(x, fy, "yellow", 5)
    c.P(x + 1, fy, "orange", 5)
    c.P(x, fy - 1, "orange", 5)
    c.P(x + 1, fy - 1, "orange", 4)
    c.P(x, fy - 2, "yellow", 4)
    # Warm amber halo glint beside flame
    c.P(x - 1, fy, "orange", 3)
    c.P(x + 2, fy, "orange", 3)


def build_elder_bloodmoon_oak(ramps: PaletteRamps) -> MaterialCanvas:
    """Massive 3/4 crimson-leafed Gothic oak cradling a stone shrine hollow lit by flickering orange-gold candles."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Rear deep plum-crimson canopy pockets
    sculpt_tuft_lobe(c, 16, 30, 12, 7, main_mat="maple", sec_mat="brick", top_t=3, mid_t=2, shd_t=0, seed=301)
    sculpt_tuft_lobe(c, 64, 31, 12, 7, main_mat="maple", sec_mat="aka", top_t=3, mid_t=1, shd_t=0, seed=302)

    # 2. Monumental Gnarled Bloodmoon Oak Trunk & Spreading Upper Boughs (x=18..62, y=32..73)
    thick_limb(c, [(28, 38, 7), (16, 30, 5), (7, 26, 4)], horiz=True, lit_t=4, mid_t=3, shd_t=1, seed=310)
    thick_limb(c, [(52, 38, 7), (64, 31, 5), (72, 27, 4)], horiz=True, lit_t=4, mid_t=2, shd_t=1, seed=311)
    paint_gnarled_trunk(c, 40.0, 33, 72, 14.5, 20.0, sway_amp=1.2, lit_mat="cedar", mid_mat="wood", shd_mat="darkwood", seed=315)

    # Sweeping 3/4 outer buttress roots & fallen scarlet leaf drifts
    thick_limb(c, [(24, 55, 6), (16, 65, 6), (10, 73, 5), (7, 75, 4)], lit_t=5, mid_t=3, shd_t=1, seed=321)
    thick_limb(c, [(56, 55, 6), (64, 65, 6), (70, 73, 5), (73, 75, 4)], lit_t=4, mid_t=2, shd_t=0, seed=322)
    stamp_pad(c, 11, 70, 6, 3, "maple", 3)
    stamp_pad(c, 12, 69, 4, 2, "red", 4)
    stamp_pad(c, 63, 71, 6, 3, "maple", 2)
    stamp_pad(c, 64, 70, 4, 2, "aka", 4)

    # 3. Carved Gothic Stone Shrine Hollow & Warm Candlelit Sanctuary (x=28..52, y=43..73)
    # Stone Gothic pointed-arch frame nestled inside the oak's hollow heart
    for y in range(44, 72):
        if y < 53:
            t_arch = (53 - y) / 9.0
            inset = int(round(10.0 * (t_arch ** 1.45)))
            lx, rx = 28 + inset, 52 - inset
        else:
            lx, rx = 28, 52
        for x in range(lx, rx + 1):
            on_arch_rim = (x - lx <= 2) or (rx - x <= 2) or (y < 47)
            if on_arch_rim:
                st = 4 if (x < 40 and y < 62) else (3 if x < 46 else 1)
                c.P(x, y, "stone" if (x + y) % 3 != 0 else "flagstone", st)
            else:
                # Warm candlelit inner crypt wall (cha / orange / brick / darkwood gradient)
                d_glow = min(abs(x - 35) + abs(y - 60), abs(x - 40) + abs(y - 58), abs(x - 45) + abs(y - 60))
                seam = ((x - 30) % 4 == 3) or ((y - 46) % 4 == 3)
                if d_glow <= 4:
                    c.P(x, y, "cha" if not seam else "orange", 5 if not seam else 3)
                elif d_glow <= 8:
                    c.P(x, y, "cha" if not seam else "brick", 3 if not seam else 2)
                else:
                    c.P(x, y, "darkwood" if seam else "wood", 2 if not seam else 1)

    # 3/4 Carved Stone Shrine Altar & Stepped Threshold Plinths (y=64..76)
    c.box3(32, 64, 17, 4, 5, "stone", tt=4, ft=2, seed=330)
    # Warm melted candlelight pool across altar top
    c.HL(34, 65, 13, "cha", 6)
    c.HL(35, 66, 11, "orange", 4)
    # Two stepped 3/4 mossy stone sanctuary threshold stairs at base
    paint_mossy_stone(c, 29, 70, 23, 3, 3, mat="flagstone", moss_mat="moss", seed=331)
    c.HL(34, 70, 13, "cha", 5)
    paint_mossy_stone(c, 26, 73, 28, 3, 2, mat="stone", moss_mat="moss", seed=332)

    # Knotted bark brow & framing strangler roots embracing the stone shrine arch
    thick_limb(c, [(25, 72, 4), (26, 56, 4), (32, 44, 5), (40, 41, 5), (48, 44, 5), (54, 56, 4), (55, 72, 4)], lit_t=4, mid_t=3, shd_t=1, seed=340)

    # 4. Multi-Lobed Crimson Bloodmoon Oak Canopy (9 rich stepped lobes in red/maple/aka/pink)
    sculpt_tuft_lobe(c, 11, 25, 10, 6, main_mat="maple", sec_mat="red", accent_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=351)
    sculpt_tuft_lobe(c, 69, 26, 10, 6, main_mat="maple", sec_mat="aka", accent_mat="red", top_t=4, mid_t=2, shd_t=0, seed=352)
    sculpt_tuft_lobe(c, 26, 27, 12, 7, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=353)
    sculpt_tuft_lobe(c, 54, 27, 12, 7, main_mat="maple", sec_mat="red", accent_mat="aka", top_t=4, mid_t=3, shd_t=1, seed=354)

    sculpt_tuft_lobe(c, 19, 16, 13, 7, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=5, mid_t=4, shd_t=1, seed=355)
    sculpt_tuft_lobe(c, 60, 17, 13, 7, main_mat="maple", sec_mat="aka", accent_mat="red", top_t=5, mid_t=3, shd_t=1, seed=356)
    sculpt_tuft_lobe(c, 40, 18, 14, 7, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=5, mid_t=4, shd_t=1, seed=357)

    sculpt_tuft_lobe(c, 29, 8, 12, 5, main_mat="red", sec_mat="pink", accent_mat="aka", top_t=5, mid_t=4, shd_t=2, seed=358)
    sculpt_tuft_lobe(c, 50, 9, 12, 5, main_mat="maple", sec_mat="red", accent_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=359)

    cleanup_confetti_and_selout(c)

    # 5. HOOK: Flickering Orange/Yellow Shrine Candles (painted after cleanup so every flame pixel stays crisp!)
    _paint_shrine_candle(c, 34, 64, h_wax=4)
    _paint_shrine_candle(c, 39, 64, h_wax=5)
    _paint_shrine_candle(c, 44, 64, h_wax=3)
    # Small votive offering candle on lower left root-step
    _paint_shrine_candle(c, 22, 71, h_wax=3)

    # 6. Grounded 2px opaque foot_shadow
    c.foot_shadow(6, 75, 19, h=2, mat="ink", t=0)
    c.foot_shadow(25, 77, 30, h=2, mat="ink", t=0)
    c.foot_shadow(56, 75, 19, h=2, mat="ink", t=0)
    return c


# ── Item 3: gm-w05-grove-mist-cypress (80x64) ────────────────────────────────


def build_grove_mist_cypress(ramps: PaletteRamps) -> MaterialCanvas:
    """Somber 3/4 stand of 4 tall spire-shaped dark-teal cemetery cypresses over mossy iron-railed stones."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Rear cemetery cypress pair (deeper Y ground plane: y_bot=49 and y_bot=47)
    paint_gnarled_trunk(c, 25.0, 41, 51, 2.0, 3.0, sway_amp=0.4, seed=401)
    sculpt_cypress_spire(c, 25.0, 7, 44, 7.5, lean_top_dx=-1.0, main_mat="foliage", sec_mat="teal", crest_mat="moss", tone_shift=-1, seed=401)

    paint_gnarled_trunk(c, 55.0, 40, 50, 2.0, 3.0, sway_amp=0.4, seed=402)
    sculpt_cypress_spire(c, 55.0, 9, 43, 7.2, lean_top_dx=1.0, main_mat="teal", sec_mat="foliage", crest_mat="lawn", tone_shift=-1, seed=402)

    # 2. Midground Gothic Cemetery Headstones & Wrought-Iron Railing Fence (y=43..57)
    # Left & center-right weathered 3/4 mossy grave monuments
    paint_mossy_stone(c, 31, 43, 9, 4, 10, mat="stone", moss_mat="moss", seed=410)
    c.R(34, 39, 3, 4, "stone", 4)  # stone cross finial
    c.HL(33, 40, 5, "stone", 4)
    paint_mossy_stone(c, 44, 46, 8, 3, 8, mat="flagstone", moss_mat="teal", seed=411)

    # Wrought-iron Gothic spear-picket railing spanning between stone piers
    c.tube(18, 63, 47, "steel", t=3, th=1)
    c.tube(18, 63, 53, "kuro", t=2, th=1)
    for px in range(20, 63, 4):
        c.VL(px, 44, 12, "steel" if px < 42 else "kuro", 4 if px < 36 else 2)
        c.P(px, 43, "coolwhite" if px < 38 else "steel", 4)  # moonlit spear tip

    # Drifting cool moonlight ground mist band weaving behind foreground trunks (y=48..54)
    for mx, my, mw in ((7, 50, 12), (24, 51, 15), (42, 50, 14), (60, 51, 13)):
        stamp_pad(c, mx, my, mw, 3, "tile", 4)
        stamp_pad(c, mx + 2, my, max(3, mw - 5), 2, "coolwhite", 4)

    # 3. Foreground cemetery cypress pair (taller/forward Y ground plane: y_bot=58 and y_bot=57)
    paint_gnarled_trunk(c, 13.0, 45, 58, 2.3, 3.6, sway_amp=0.5, seed=403)
    sculpt_cypress_spire(c, 13.0, 3, 49, 8.8, lean_top_dx=-1.2, main_mat="foliage", sec_mat="teal", crest_mat="moss", tone_shift=0, seed=403)

    paint_gnarled_trunk(c, 67.0, 46, 57, 2.2, 3.5, sway_amp=0.5, seed=404)
    sculpt_cypress_spire(c, 67.0, 5, 49, 8.4, lean_top_dx=0.8, main_mat="foliage", sec_mat="green", crest_mat="teal", tone_shift=0, seed=404)

    # Foreground mossy grave curb stones & damp cemetery fern tufts at base
    paint_mossy_stone(c, 5, 54, 10, 3, 5, mat="stone", moss_mat="moss", seed=420)
    paint_mossy_stone(c, 61, 54, 11, 3, 4, mat="flagstone", moss_mat="moss", seed=421)
    stamp_pad(c, 16, 55, 6, 4, "teal", 3)
    stamp_pad(c, 36, 54, 8, 4, "moss", 3)
    stamp_pad(c, 54, 55, 6, 3, "foliage", 2)
    stamp_rose(c, 33, 53, big=False, lit_bias=1)

    cleanup_confetti_and_selout(c)

    # 4. Grounded 2px opaque foot_shadow across staggered grove floor
    c.foot_shadow(5, 59, 20, h=2, mat="ink", t=0)
    c.foot_shadow(29, 57, 24, h=2, mat="ink", t=0)
    c.foot_shadow(58, 58, 17, h=2, mat="ink", t=0)
    return c


# ── Item 4: gm-w05-arch-crimson-rose-thorns (80x64) ──────────────────────────


def build_arch_crimson_rose_thorns(ramps: PaletteRamps) -> MaterialCanvas:
    """Walkable 3/4 Gothic archway of twisted black-barked briars and crimson roses with clear 2-tile center path (x=24..55, y>=28)."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Rear dark foliage & thorn-canopy pockets (strictly above y=27 in center!)
    sculpt_tuft_lobe(c, 14, 21, 10, 6, main_mat="foliage", sec_mat="green", top_t=3, mid_t=2, shd_t=0, seed=501)
    sculpt_tuft_lobe(c, 32, 16, 10, 5, main_mat="foliage", sec_mat="teal", top_t=3, mid_t=2, shd_t=0, seed=502)
    sculpt_tuft_lobe(c, 48, 16, 10, 5, main_mat="foliage", sec_mat="green", top_t=3, mid_t=1, shd_t=0, seed=503)
    sculpt_tuft_lobe(c, 66, 21, 10, 6, main_mat="foliage", sec_mat="midori", top_t=3, mid_t=1, shd_t=0, seed=504)

    # 2. Left & Right 3/4 Gothic Stone Arch Plinths (x=5..22 and x=57..74, well outside x=24..55!)
    paint_mossy_stone(c, 6, 49, 16, 5, 7, mat="stone", moss_mat="moss", seed=510)
    paint_mossy_stone(c, 58, 47, 16, 5, 7, mat="flagstone", moss_mat="moss", seed=511)

    # 3. Braided Black-Barked Briar Pier Trunks & Overhead Gothic Pointed Arch Ribs
    # Left briar pier braids (x=6..22, y=22..59)
    thick_limb(c, [(11, 56, 5), (9, 43, 5), (12, 30, 5), (18, 21, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0, seed=520)
    thick_limb(c, [(18, 57, 5), (17, 44, 5), (15, 32, 5), (22, 22, 5)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0, seed=521)
    # Right briar pier braids (x=57..73, y=22..57)
    thick_limb(c, [(61, 55, 5), (62, 43, 5), (64, 31, 5), (58, 22, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0, seed=522)
    thick_limb(c, [(69, 54, 5), (70, 42, 5), (67, 30, 5), (62, 21, 5)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=1, shd_t=0, seed=523)

    # Pointed Gothic overhead briar arch ribs spanning center at y=13..25 (keeps y>=28 100% open!)
    arch_rib_a = [(17, 24, 5), (26, 19, 5), (40, 14, 5), (54, 19, 5), (63, 24, 5)]
    arch_rib_b = [(20, 25, 4), (31, 21, 4), (40, 18, 4), (49, 21, 4), (60, 25, 4)]
    thick_limb(c, arch_rib_a, "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0, horiz=True, seed=524)
    thick_limb(c, arch_rib_b, "wood", "darkwood", "darkwood", lit_t=3, mid_t=1, shd_t=0, horiz=True, seed=525)

    # Sharp 2px moonlit Gothic briar thorns jutting off outer & inner piers (staying strictly outside x=24..55 when y>=28!)
    for tx, ty, dx in ((7, 38, -1), (8, 45, -1), (20, 34, 1), (20, 42, 1), (58, 35, -1), (58, 43, -1), (72, 39, 1)):
        c.P(tx, ty, "straw", 4)
        c.P(tx + dx, ty - 1, "coolwhite", 4)

    # 4. Lush Briar Foliage Lobes Along Piers & Gothic Arch Crown (all center lobes end <= y=26!)
    sculpt_tuft_lobe(c, 12, 33, 8, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=531)
    sculpt_tuft_lobe(c, 68, 33, 8, 6, main_mat="foliage", sec_mat="midori", accent_mat="teal", top_t=4, mid_t=2, shd_t=1, seed=532)
    sculpt_tuft_lobe(c, 13, 21, 10, 6, main_mat="foliage", sec_mat="moss", accent_mat="teal", top_t=5, mid_t=4, shd_t=1, seed=533)
    sculpt_tuft_lobe(c, 67, 21, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=4, mid_t=3, shd_t=1, seed=534)

    sculpt_tuft_lobe(c, 25, 16, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=535)
    sculpt_tuft_lobe(c, 55, 16, 10, 6, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=536)
    sculpt_tuft_lobe(c, 40, 12, 12, 6, main_mat="foliage", sec_mat="moss", accent_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=537)
    sculpt_tuft_lobe(c, 33, 8, 9, 4, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=538)
    sculpt_tuft_lobe(c, 47, 8, 9, 4, main_mat="foliage", sec_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=539)

    # Pier-base briar leaf skirts hugging the stone plinths
    stamp_pad(c, 5, 47, 7, 4, "foliage", 4)
    stamp_pad(c, 15, 53, 7, 4, "green", 3)
    stamp_pad(c, 58, 51, 7, 4, "foliage", 3)
    stamp_pad(c, 68, 46, 6, 4, "green", 2)

    # 5. Vivid Crimson & Pink-Crested Gothic Roses crowning the arch & climbing both piers
    roses = [
        (10, 31, True, 1), (15, 39, False, 1), (12, 47, True, 1), (17, 54, False, 0),
        (16, 19, True, 1), (25, 14, True, 1), (34, 10, True, 1), (40, 16, True, 1),
        (46, 11, True, 1), (54, 15, True, 0), (63, 19, True, 0),
        (65, 31, True, 0), (62, 40, False, 0), (68, 47, True, 0), (61, 52, False, 0),
    ]
    for rx, ry, big, lb in roses:
        stamp_rose(c, rx, ry, big=big, lit_bias=lb)

    # Strictly enforce open 2-tile center walkway (x=24..55, y>=28) BEFORE and AFTER selout!
    for y in range(28, 64):
        for x in range(24, 56):
            c.P(x, y, None)

    cleanup_confetti_and_selout(c)

    for y in range(28, 64):
        for x in range(24, 56):
            c.P(x, y, None)

    # 6. Grounded 2px opaque foot_shadow ONLY under left & right piers (x<=23 and x>=56)
    c.foot_shadow(5, 57, 18, h=2, mat="ink", t=0)
    c.foot_shadow(57, 55, 18, h=2, mat="ink", t=0)
    return c


# ── Item 5: gm-w05-tree-cemetery-cypress (32x64) ─────────────────────────────


def build_tree_cemetery_cypress(ramps: PaletteRamps) -> MaterialCanvas:
    """Slender columnar 3/4 dark-emerald and slate-teal cypress spire with mossy base stone (32x64)."""
    c = MaterialCanvas(32, 64, ramps)

    # Mossy 3/4 cemetery border stone tucked beside the fluted cypress trunk
    paint_mossy_stone(c, 5, 51, 10, 3, 5, mat="stone", moss_mat="moss", seed=601)
    paint_gnarled_trunk(c, 17.5, 45, 58, 2.2, 4.0, sway_amp=0.5, seed=602)
    thick_limb(c, [(16, 53, 3), (12, 58, 3)], lit_t=4, mid_t=3, shd_t=1, seed=603)
    thick_limb(c, [(19, 53, 3), (24, 58, 3)], lit_t=3, mid_t=2, shd_t=0, seed=604)

    # Slender tall columnar spire occupying both X tiles (x=6..26, y=3..49)
    sculpt_cypress_spire(
        c,
        16.5,
        3,
        49,
        9.6,
        lean_top_dx=-1.4,
        main_mat="foliage",
        sec_mat="teal",
        crest_mat="moss",
        tone_shift=0,
        seed=605,
    )
    # Extra sunlit emerald scale highlights on upper-left brow & root moss tufts
    stamp_pad(c, 9, 18, 4, 3, "moss", 5)
    stamp_pad(c, 8, 27, 4, 3, "foliage", 5)
    stamp_pad(c, 10, 36, 4, 3, "teal", 4)
    stamp_pad(c, 19, 55, 6, 3, "moss", 3)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(5, 59, 21, h=2, mat="ink", t=0)
    return c


# ── Item 6: gm-w05-tree-crimson-blood-maple (64x64) ──────────────────────────


def build_tree_crimson_blood_maple(ramps: PaletteRamps) -> MaterialCanvas:
    """Dramatic 3/4 darkwood trunk crowned with deep crimson-and-scarlet stepped leaf shelves (64x64)."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear shaded crimson shelf lobes
    sculpt_tuft_lobe(c, 16, 27, 10, 5, main_mat="maple", sec_mat="brick", top_t=3, mid_t=2, shd_t=0, seed=701)
    sculpt_tuft_lobe(c, 48, 28, 10, 5, main_mat="maple", sec_mat="aka", top_t=3, mid_t=1, shd_t=0, seed=702)

    # 2. Dramatic curved darkwood trunk & exposed horizontal maple boughs
    thick_limb(c, [(29, 36, 5), (18, 28, 4), (10, 25, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True, seed=705)
    thick_limb(c, [(34, 35, 5), (45, 29, 4), (54, 26, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0, horiz=True, seed=706)
    paint_gnarled_trunk(c, 31.5, 29, 56, 4.0, 7.0, sway_amp=1.8, lit_mat="cedar", mid_mat="wood", shd_mat="darkwood", seed=707)

    # Splayed 3D roots + fallen scarlet maple leaf clusters on mossy ground
    thick_limb(c, [(27, 48, 5), (20, 55, 4), (14, 58, 4)], lit_t=4, mid_t=3, shd_t=1, seed=708)
    thick_limb(c, [(32, 50, 4), (31, 59, 5)], lit_t=4, mid_t=2, shd_t=1, seed=709)
    thick_limb(c, [(36, 48, 5), (43, 55, 4), (49, 58, 4)], lit_t=3, mid_t=2, shd_t=0, seed=710)
    stamp_pad(c, 15, 55, 6, 3, "moss", 3)
    stamp_pad(c, 11, 57, 5, 2, "red", 4)
    stamp_pad(c, 42, 56, 6, 3, "maple", 3)
    stamp_pad(c, 46, 57, 4, 2, "aka", 4)

    # 3. Horizontal-stepped Bloodmoon Maple Leaf Shelves (wide, flat-ish rx > ry Japanese maple tiers!)
    sculpt_tuft_lobe(c, 13, 24, 10, 5, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=711)
    sculpt_tuft_lobe(c, 51, 25, 10, 5, main_mat="maple", sec_mat="aka", accent_mat="red", top_t=4, mid_t=2, shd_t=0, seed=712)
    sculpt_tuft_lobe(c, 31, 28, 12, 5, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=713)

    sculpt_tuft_lobe(c, 20, 16, 12, 5, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=5, mid_t=4, shd_t=1, seed=714)
    sculpt_tuft_lobe(c, 44, 17, 12, 5, main_mat="maple", sec_mat="red", accent_mat="aka", top_t=5, mid_t=3, shd_t=1, seed=715)
    sculpt_tuft_lobe(c, 32, 18, 11, 5, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=5, mid_t=4, shd_t=1, seed=716)

    sculpt_tuft_lobe(c, 25, 9, 11, 5, main_mat="red", sec_mat="pink", accent_mat="aka", top_t=5, mid_t=4, shd_t=2, seed=717)
    sculpt_tuft_lobe(c, 39, 10, 10, 5, main_mat="maple", sec_mat="red", accent_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=718)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(13, 59, 38, h=2, mat="ink", t=0)
    return c


# ── Item 7: gm-w05-tree-mourning-willow (64x64) ──────────────────────────────


def _paint_willow_curtain(
    c: MaterialCanvas,
    x_top: int,
    y_top: int,
    length: int,
    *,
    sway_dx: int = -1,
    mat_lit: str = "moss",
    mat_shd: str = "teal",
    top_t: int = 5,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Paint a chunky 2-3px stepped drooping willow frond curtain (never 1px spaghetti)."""
    for dy in range(length):
        u = dy / max(1, length - 1)
        sx = x_top + int(round(sway_dx * (u ** 1.3)))
        py = y_top + dy
        band = (dy + (h32(x_top, 1, seed) % 3)) // 3
        t_l = max(2, top_t - (1 if u > 0.45 else 0) - (1 if band % 2 == 1 else 0))
        t_r = max(0, shd_t + (1 if (u < 0.35 and band % 2 == 0) else 0))
        c.P(sx, py, mat_lit, min(c.ramp_len(mat_lit) - 1, t_l))
        c.P(sx + 1, py, mat_shd, min(c.ramp_len(mat_shd) - 1, t_r))
        if dy < length - 3 and (band % 2 == 0):
            c.P(sx + 2, py, "foliage", max(0, t_r - 1))


def build_tree_mourning_willow(ramps: PaletteRamps) -> MaterialCanvas:
    """Brooding 3/4 drooping muted-teal and moss-green willow curtains over gnarled roots (64x64)."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear dark willow curtain recesses (creates deep brooding interior behind hanging fronds)
    sculpt_tuft_lobe(c, 20, 26, 12, 8, main_mat="foliage", sec_mat="teal", top_t=2, mid_t=1, shd_t=0, seed=801)
    sculpt_tuft_lobe(c, 44, 27, 12, 8, main_mat="foliage", sec_mat="teal", top_t=2, mid_t=1, shd_t=0, seed=802)

    # 2. Gnarled leaning Gothic willow trunk & clawed damp roots
    thick_limb(c, [(31, 35, 6), (20, 25, 5), (12, 23, 4)], horiz=True, lit_t=4, mid_t=3, shd_t=1, seed=805)
    thick_limb(c, [(35, 35, 6), (45, 26, 5), (53, 24, 4)], horiz=True, lit_t=3, mid_t=2, shd_t=0, seed=806)
    paint_gnarled_trunk(c, 33.0, 28, 56, 4.5, 7.5, sway_amp=2.0, seed=807)

    thick_limb(c, [(28, 48, 5), (21, 55, 5), (15, 58, 4)], lit_t=4, mid_t=3, shd_t=1, seed=808)
    thick_limb(c, [(33, 50, 4), (32, 59, 5)], lit_t=4, mid_t=2, shd_t=1, seed=809)
    thick_limb(c, [(38, 48, 5), (45, 55, 4), (50, 58, 4)], lit_t=3, mid_t=2, shd_t=0, seed=810)
    stamp_pad(c, 16, 55, 7, 3, "moss", 3)
    stamp_pad(c, 41, 56, 7, 3, "teal", 2)

    # 3. Domed upper willow bough crown (y=4..25)
    sculpt_tuft_lobe(c, 14, 20, 10, 6, main_mat="teal", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=811)
    sculpt_tuft_lobe(c, 50, 21, 10, 6, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=4, mid_t=2, shd_t=1, seed=812)
    sculpt_tuft_lobe(c, 25, 14, 11, 6, main_mat="moss", sec_mat="teal", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, seed=813)
    sculpt_tuft_lobe(c, 41, 15, 11, 6, main_mat="teal", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=814)
    sculpt_tuft_lobe(c, 32, 9, 12, 5, main_mat="moss", sec_mat="teal", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, seed=815)

    # 4. Layered drooping willow curtains at staggered heights & depths (leaves trunk partially visible!)
    curtains = [
        (6, 21, 24, -1, "moss", "teal", 5, 1, 1),
        (10, 19, 28, -1, "teal", "foliage", 5, 1, 2),
        (15, 18, 27, -1, "moss", "teal", 5, 1, 3),
        (20, 19, 23, 0, "teal", "foliage", 4, 1, 4),
        (25, 20, 17, 0, "moss", "foliage", 4, 1, 5),
        (38, 20, 18, 0, "teal", "foliage", 4, 1, 6),
        (43, 19, 24, 1, "moss", "teal", 4, 1, 7),
        (48, 19, 28, 1, "teal", "foliage", 4, 1, 8),
        (53, 21, 25, 1, "foliage", "teal", 3, 0, 9),
        (57, 23, 20, 1, "teal", "foliage", 3, 0, 10),
    ]
    for cx0, cy0, clen, sw, ml, ms, tt, st, sd in curtains:
        _paint_willow_curtain(c, cx0, cy0, clen, sway_dx=sw, mat_lit=ml, mat_shd=ms, top_t=tt, shd_t=st, seed=820 + sd)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(14, 59, 37, h=2, mat="ink", t=0)
    return c


# ── Item 8: gm-w05-tree-twisted-manor-oak (64x64) ────────────────────────────


def build_tree_twisted_manor_oak(ramps: PaletteRamps) -> MaterialCanvas:
    """Heavy 3/4 asymmetric dark-foliage Gothic oak with exposed roots gripping a weathered stone (64x64)."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear dark canopy lobes
    sculpt_tuft_lobe(c, 16, 27, 10, 6, main_mat="foliage", sec_mat="midori", top_t=3, mid_t=2, shd_t=0, seed=901)
    sculpt_tuft_lobe(c, 48, 26, 10, 6, main_mat="foliage", sec_mat="green", top_t=3, mid_t=1, shd_t=0, seed=902)

    # 2. Weathered 3/4 Manor Garden Boundary Stone (x=34..52, y=45..58 -> 5px top, 8px front)
    paint_mossy_stone(c, 34, 45, 18, 5, 8, mat="stone", moss_mat="moss", seed=910)
    # Carved Gothic recess on front of stone
    c.R(39, 51, 8, 5, "kawara", 1)
    c.HL(40, 51, 6, "stone", 3)

    # 3. Heavy Asymmetric Wind-Twisted Manor Oak Trunk & Strangler Roots Gripping the Stone
    thick_limb(c, [(26, 35, 6), (15, 27, 5), (8, 24, 4)], horiz=True, lit_t=5, mid_t=3, shd_t=1, seed=915)
    thick_limb(c, [(32, 34, 6), (45, 26, 5), (55, 23, 4)], horiz=True, lit_t=4, mid_t=2, shd_t=1, seed=916)
    paint_gnarled_trunk(c, 27.0, 28, 56, 5.0, 7.5, sway_amp=2.2, seed=917)

    # Left ground roots + right strangler roots clamping OVER the 3/4 stone block
    thick_limb(c, [(22, 47, 5), (15, 54, 5), (10, 58, 4)], lit_t=5, mid_t=3, shd_t=1, seed=918)
    thick_limb(c, [(27, 49, 5), (25, 58, 5)], lit_t=4, mid_t=3, shd_t=1, seed=919)
    thick_limb(c, [(32, 44, 5), (38, 46, 4), (41, 51, 4), (42, 58, 4)], lit_t=4, mid_t=2, shd_t=1, seed=920)
    thick_limb(c, [(34, 43, 4), (46, 46, 4), (51, 52, 3), (53, 58, 3)], lit_t=3, mid_t=2, shd_t=0, seed=921)
    stamp_pad(c, 13, 55, 6, 3, "moss", 4)
    stamp_rose(c, 35, 55, big=False, lit_bias=1)

    # 4. Asymmetric Heavy Dark-Foliage Gothic Oak Crown (sweeping higher on left, brooding lower wing on right)
    sculpt_tuft_lobe(c, 11, 23, 9, 6, main_mat="foliage", sec_mat="midori", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=931)
    sculpt_tuft_lobe(c, 53, 24, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=4, mid_t=2, shd_t=0, seed=932)
    sculpt_tuft_lobe(c, 25, 25, 11, 6, main_mat="foliage", sec_mat="midori", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=933)
    sculpt_tuft_lobe(c, 42, 24, 11, 6, main_mat="foliage", sec_mat="teal", accent_mat="midori", top_t=4, mid_t=3, shd_t=1, seed=934)

    sculpt_tuft_lobe(c, 18, 14, 12, 6, main_mat="foliage", sec_mat="moss", accent_mat="midori", top_t=6, mid_t=4, shd_t=1, seed=935)
    sculpt_tuft_lobe(c, 45, 16, 11, 6, main_mat="foliage", sec_mat="midori", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=936)
    sculpt_tuft_lobe(c, 32, 16, 12, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=937)

    sculpt_tuft_lobe(c, 24, 7, 11, 5, main_mat="foliage", sec_mat="moss", accent_mat="coolwhite", top_t=6, mid_t=4, shd_t=2, seed=938)
    sculpt_tuft_lobe(c, 39, 9, 10, 5, main_mat="foliage", sec_mat="midori", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=939)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(9, 59, 46, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "gm-w05-elder-crypt-waterfall-yew": build_elder_crypt_waterfall_yew,
    "gm-w05-elder-bloodmoon-oak": build_elder_bloodmoon_oak,
    "gm-w05-grove-mist-cypress": build_grove_mist_cypress,
    "gm-w05-arch-crimson-rose-thorns": build_arch_crimson_rose_thorns,
    "gm-w05-tree-cemetery-cypress": build_tree_cemetery_cypress,
    "gm-w05-tree-crimson-blood-maple": build_tree_crimson_blood_maple,
    "gm-w05-tree-mourning-willow": build_tree_mourning_willow,
    "gm-w05-tree-twisted-manor-oak": build_tree_twisted_manor_oak,
}


def _assert_hooks(ramps: PaletteRamps) -> None:
    from PIL import Image

    # 1. Waterfall >= 8px vertical blue run
    wf = np.array(Image.open(OUT_DIR / "gm-w05-elder-crypt-waterfall-yew.png").convert("RGBA"))
    blue_set = set(ramps["blue"])
    max_run = 0
    for x in range(wf.shape[1]):
        run = 0
        for y in range(wf.shape[0]):
            if wf[y, x, 3] == 255 and (int(wf[y, x, 0]), int(wf[y, x, 1]), int(wf[y, x, 2])) in blue_set:
                run += 1
                max_run = max(max_run, run)
            else:
                run = 0
    assert max_run >= 8, f"Waterfall blue vertical run too short: {max_run}px < 8px"

    # 2. Bloodmoon oak flickering orange/yellow candles
    oak = np.array(Image.open(OUT_DIR / "gm-w05-elder-bloodmoon-oak.png").convert("RGBA"))
    ora_bright = set(ramps["orange"][3:])
    yel_bright = set(ramps["yellow"][3:])
    n_ora = sum(
        1
        for y in range(oak.shape[0])
        for x in range(oak.shape[1])
        if oak[y, x, 3] == 255 and (int(oak[y, x, 0]), int(oak[y, x, 1]), int(oak[y, x, 2])) in ora_bright
    )
    n_yel = sum(
        1
        for y in range(oak.shape[0])
        for x in range(oak.shape[1])
        if oak[y, x, 3] == 255 and (int(oak[y, x, 0]), int(oak[y, x, 1]), int(oak[y, x, 2])) in yel_bright
    )
    assert n_ora >= 12 and n_yel >= 6, f"Missing candle orange/yellow pixels: orange={n_ora}, yellow={n_yel}"

    # 3. Arch open 2-tile center walkway (x=24..55, y>=28)
    arch = np.array(Image.open(OUT_DIR / "gm-w05-arch-crimson-rose-thorns.png").convert("RGBA"))
    walkway_alpha = int(arch[28:, 24:56, 3].max())
    assert walkway_alpha == 0, f"Arch walkway (x=24..55, y>=28) not clear! max alpha={walkway_alpha}"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, fn in BUILDERS.items():
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")
    _assert_hooks(ramps)
    print("All gm05_b01 hook assertions PASSED.")


if __name__ == "__main__":
    main()
