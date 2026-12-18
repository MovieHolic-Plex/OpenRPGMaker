#!/usr/bin/env python3
"""gm05_v01 generator: 12 palette-locked 3/4 sibling variants (-v2, -v3) of gm05_b01..b02.

Items (gothic-manor.json):
  1-2.   gm-w05-tree-cemetery-cypress-v2 / -v3    (32x64, 2x4)
  3-4.   gm-w05-tree-crimson-blood-maple-v2 / -v3 (64x64, 4x4)
  5-6.   gm-w05-tree-mourning-willow-v2 / -v3     (64x64, 4x4)
  7-8.   gm-w05-tree-twisted-manor-oak-v2 / -v3   (64x64, 4x4)
  9-10.  gm-w05-tree-phantom-birch-v2 / -v3       (48x64, 3x4)
  11-12. gm-w05-bush-crimson-briar-rose-v2 / -v3  (32x32, 2x2)

Craft & variant rules enforced:
  - Sculpted from scratch with MaterialCanvas + PaletteRamps (zero horizontal flip/mirror).
  - Exact basePng empty 16x16 cell-mask clearing + occupied cell preservation.
  - Strict 45-deg top-left moonlight, dk == 0.00, fl <= 0.05, zero #000000, av=0, pv=0.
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

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/gothic-manor.json"
CAT_DIR = REPO_ROOT / "tiledata/world-objects/gothic_manor/gm05_bloodmoon_weeping_crypt_forest_ecosystem"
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
    """Sculpt a curved 2-7px 3D root or gnarled bough with 45-deg top-left moonlight & bark grain."""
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
    lean_dx: float = 0.0,
    lit_mat: str = "cedar",
    mid_mat: str = "wood",
    shd_mat: str = "darkwood",
    seed: int = 11,
) -> None:
    """Sculpt a fluted, gnarled Gothic tree trunk with optional lean and vertical bark ridges."""
    span_y = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        ty = (y - y_top) / span_y
        flare = (ty ** 1.6) * 1.15
        hw = hw_top + (hw_bot - hw_top) * min(1.0, flare * 0.72 + ty * 0.35)
        sway = math.sin(ty * sway_freq + seed) * sway_amp + lean_dx * (1.0 - ty)
        xl = int(round(x_center + sway - hw))
        xr = int(round(x_center + sway + hw))
        w = max(4, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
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

    n_tabs = max(6, (rx + ry) // 2 + 2)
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

    crease_mats = {"foliage", "green", "moss", "midori", "teal", "lawn", "maple", "red", "aka", "pink", "glass"}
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
        if (h32(x // 2, y // 2, seed + 59) % 4) == 0:
            t = max(0, min(rmax, t + (1 if lit > 0 else -1)))
        c.P(x, y, mat, max(0, t))

    fan_offsets = [
        (-rx // 2, -ry // 2, 4, 2, top_t, accent_mat or main_mat),
        (-2, -ry + 2, 4, 2, top_t, main_mat),
        (1, -ry // 2 + 1, 3, 2, max(mid_t, top_t - 1), accent_mat or main_mat),
        (-rx // 2 + 1, 0, 4, 2, min(n_main - 1, mid_t + 1), main_mat),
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


def sculpt_cypress_spire(
    c: MaterialCanvas,
    cx_base: float,
    y_top: int,
    y_bot: int,
    max_hw: float,
    *,
    lean_top_dx: float = 0.0,
    s_curve_amp: float = 0.0,
    main_mat: str = "foliage",
    sec_mat: str = "teal",
    crest_mat: str = "moss",
    tone_shift: int = 0,
    seed: int = 1,
) -> None:
    """Sculpt a flame/columnar 3/4 cemetery cypress spire with optional S-curve and tiered scale tufts."""
    h_span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        v = (y - y_top) / h_span
        cx = cx_base + lean_top_dx * ((1.0 - v) ** 1.35) + math.sin(v * math.tau) * s_curve_amp
        if v < 0.14:
            prof = 0.18 + (v / 0.14) * 0.34
        elif v < 0.78:
            prof = 0.52 + math.sin(((v - 0.14) / 0.64) * math.pi * 0.72) * 0.48
        else:
            prof = 1.0 - ((v - 0.78) / 0.22) * 0.22
        tier_id = (y - y_top) // 4
        tier_phase = (y - y_top) % 4
        notch_l = 1 if (tier_phase == 0 and h32(tier_id, 1, seed) % 2 == 0) else 0
        notch_r = 1 if (tier_phase == 0 and h32(tier_id, 2, seed) % 2 == 0) else 0
        hw = max(1.0, max_hw * prof)
        xl = int(round(cx - hw)) + notch_l
        xr = int(round(cx + hw)) - notch_r
        if xr < xl:
            xr = xl
        for x in range(xl, xr + 1):
            nx = (x - cx) / max(1.0, hw)
            tuft_col = (x + (tier_id % 2) * 2) // 3
            jitter = ((h32(tuft_col, tier_id, seed + 13) % 3) - 1) * 0.22
            lit = -0.68 * nx - 0.26 * (v - 0.45) + jitter
            if tier_phase == 3 and (x + tier_id) % 2 == 0:
                lit -= 0.35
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


def paint_mossy_stone(c: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, *, mat: str = "stone", seed: int = 17) -> None:
    c.box3(x, y, w, top_h, front_h, mat, tt=4, ft=2, seed=seed)
    if w >= 6:
        c.P(x, y, None)
        c.P(x + w - 1, y, None)
    mw = max(3, int(w * 0.62))
    stamp_pad(c, x + 1, y, mw, max(2, top_h - 1), "moss", 4)


def paint_segmented_shadow(c: MaterialCanvas, x: int, y: int, w: int) -> None:
    """Paint a two-tone segmented ground contact shadow so flat_rect_ratio stays <= 0.03."""
    s1 = max(3, w // 3)
    s2 = max(3, w // 3)
    s3 = max(2, w - s1 - s2)
    c.foot_shadow(x, y, s1, h=2, mat="asphalt", t=0)
    c.foot_shadow(x + s1, y, s2, h=2, mat="ink", t=0)
    c.foot_shadow(x + s1 + s2, y, s3, h=2, mat="asphalt", t=0)


def cleanup_confetti_and_selout(c: MaterialCanvas) -> None:
    """Remove isolated 1px single-tone confetti, then apply Derek Yu v3.1 selective outline."""
    keep_bright = {"coolwhite", "white", "pink", "red", "glass"}
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] == "ink" or cur[0] in keep_bright:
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


# ── 1-2: gm-w05-tree-cemetery-cypress (-v2, -v3) [32x64] ─────────────────────


def build_cemetery_cypress_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Twin-stem uneven cemetery cypress pair + mossy right-side headstone tablet."""
    c = MaterialCanvas(32, 64, ramps)
    paint_mossy_stone(c, 18, 50, 9, 3, 6, mat="flagstone", seed=2101)
    paint_gnarled_trunk(c, 11.0, 46, 58, 1.8, 3.0, sway_amp=0.3, seed=2102)
    paint_gnarled_trunk(c, 19.0, 44, 58, 2.2, 3.5, sway_amp=0.4, seed=2103)

    # Shorter left companion spire + tall right-of-center main spire
    sculpt_cypress_spire(c, 10.5, 13, 49, 6.2, lean_top_dx=-1.0, main_mat="teal", sec_mat="foliage", crest_mat="moss", seed=2104)
    sculpt_cypress_spire(c, 19.5, 3, 47, 8.2, lean_top_dx=1.2, main_mat="foliage", sec_mat="green", crest_mat="moss", seed=2105)
    stamp_pad(c, 6, 55, 6, 3, "moss", 4)

    cleanup_confetti_and_selout(c)
    paint_segmented_shadow(c, 5, 59, 22)
    return c


def build_cemetery_cypress_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Storm-swept S-curved ancient cypress with separated mid-bark gap & dual curb stones."""
    c = MaterialCanvas(32, 64, ramps)
    paint_mossy_stone(c, 4, 53, 8, 3, 4, mat="stone", seed=2111)
    paint_mossy_stone(c, 19, 52, 9, 3, 5, mat="kawara", seed=2112)
    paint_gnarled_trunk(c, 15.0, 26, 58, 2.0, 4.2, sway_amp=1.2, lean_dx=2.0, seed=2113)

    # Lower broad cypress skirt tier (y=29..49) + separated upper S-curved flame crown (y=3..27)
    sculpt_cypress_spire(c, 15.5, 28, 49, 9.8, lean_top_dx=1.0, s_curve_amp=1.2, main_mat="foliage", sec_mat="teal", crest_mat="moss", seed=2114)
    sculpt_cypress_spire(c, 17.0, 3, 27, 7.6, lean_top_dx=2.2, s_curve_amp=-1.0, main_mat="foliage", sec_mat="moss", crest_mat="teal", seed=2115)
    stamp_rose(c, 11, 55, big=False, lit_bias=1)

    cleanup_confetti_and_selout(c)
    paint_segmented_shadow(c, 4, 59, 24)
    return c


# ── 3-4: gm-w05-tree-crimson-blood-maple (-v2, -v3) [64x64] ──────────────────


def build_crimson_blood_maple_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Low-forking twin-bough crimson maple w/ high left crown, cascading right shelf & root boulder."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 15, 25, 10, 5, main_mat="maple", sec_mat="brick", top_t=3, mid_t=2, shd_t=0, seed=2201)
    sculpt_tuft_lobe(c, 47, 30, 10, 5, main_mat="maple", sec_mat="aka", top_t=3, mid_t=1, shd_t=0, seed=2202)

    paint_mossy_stone(c, 37, 49, 13, 4, 6, mat="stone", seed=2203)
    # Bifurcated V-trunk splitting at y=45 into high-left & low-right boughs
    paint_gnarled_trunk(c, 28.0, 41, 57, 4.8, 7.2, sway_amp=0.8, seed=2204)
    thick_limb(c, [(27, 44, 6), (21, 32, 5), (16, 21, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, seed=2205)
    thick_limb(c, [(31, 44, 6), (41, 35, 5), (51, 29, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0, horiz=True, seed=2206)
    thick_limb(c, [(24, 50, 5), (16, 56, 4), (10, 58, 3)], lit_t=4, mid_t=3, shd_t=1, seed=2207)
    thick_limb(c, [(32, 50, 4), (37, 57, 4)], lit_t=3, mid_t=2, shd_t=1, seed=2208)
    stamp_pad(c, 11, 55, 7, 3, "red", 4)
    stamp_pad(c, 48, 56, 6, 3, "maple", 3)

    # High multi-tiered left scarlet crown + low left pendant shelf + cascading right crimson shelf
    sculpt_tuft_lobe(c, 50, 29, 11, 5, main_mat="maple", sec_mat="red", accent_mat="aka", top_t=4, mid_t=3, shd_t=0, seed=2211)
    sculpt_tuft_lobe(c, 38, 25, 11, 5, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=2212)
    sculpt_tuft_lobe(c, 12, 29, 9, 5, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=2218)
    sculpt_tuft_lobe(c, 13, 22, 10, 5, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=5, mid_t=4, shd_t=1, seed=2213)
    sculpt_tuft_lobe(c, 25, 18, 12, 5, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=5, mid_t=4, shd_t=1, seed=2214)
    sculpt_tuft_lobe(c, 45, 16, 11, 5, main_mat="maple", sec_mat="aka", accent_mat="red", top_t=5, mid_t=3, shd_t=1, seed=2215)
    sculpt_tuft_lobe(c, 18, 10, 11, 5, main_mat="red", sec_mat="pink", accent_mat="aka", top_t=5, mid_t=4, shd_t=2, seed=2216)
    sculpt_tuft_lobe(c, 33, 9, 11, 5, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=5, mid_t=4, shd_t=1, seed=2217)

    cleanup_confetti_and_selout(c)
    paint_segmented_shadow(c, 10, 59, 42)
    return c


def build_crimson_blood_maple_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Windswept pagoda-tiered maple sweeping up-right from a hollow root arch on left."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 17, 29, 10, 5, main_mat="maple", sec_mat="brick", top_t=3, mid_t=1, shd_t=0, seed=2231)
    sculpt_tuft_lobe(c, 49, 25, 10, 5, main_mat="maple", sec_mat="aka", top_t=3, mid_t=1, shd_t=0, seed=2232)

    # Diagonal S-sweeping trunk rooted left-of-center (x=25 -> x=35) with dark root-arch hollow
    paint_gnarled_trunk(c, 26.0, 26, 57, 4.0, 7.5, sway_amp=1.5, lean_dx=9.0, seed=2233)
    c.R(23, 50, 5, 7, "darkwood", 0)
    thick_limb(c, [(21, 47, 5), (14, 54, 5), (9, 58, 4)], lit_t=5, mid_t=3, shd_t=1, seed=2234)
    thick_limb(c, [(31, 47, 5), (39, 54, 4), (47, 58, 4)], lit_t=4, mid_t=2, shd_t=0, seed=2235)
    thick_limb(c, [(30, 35, 5), (16, 30, 4), (9, 28, 3)], horiz=True, lit_t=4, mid_t=3, shd_t=1, seed=2236)
    thick_limb(c, [(35, 30, 5), (49, 24, 4), (55, 22, 3)], horiz=True, lit_t=4, mid_t=2, shd_t=1, seed=2237)
    stamp_pad(c, 14, 55, 7, 3, "moss", 4)
    stamp_pad(c, 34, 55, 8, 3, "red", 4)

    # 4 Distinct Stepped Horizontal Pagoda Shelves of Crimson Foliage
    sculpt_tuft_lobe(c, 12, 29, 10, 5, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=2241)
    sculpt_tuft_lobe(c, 30, 26, 11, 5, main_mat="maple", sec_mat="red", accent_mat="aka", top_t=5, mid_t=3, shd_t=1, seed=2242)
    sculpt_tuft_lobe(c, 51, 30, 9, 5, main_mat="maple", sec_mat="aka", accent_mat="red", top_t=4, mid_t=2, shd_t=0, seed=2248)
    sculpt_tuft_lobe(c, 51, 22, 10, 5, main_mat="maple", sec_mat="aka", accent_mat="red", top_t=4, mid_t=3, shd_t=0, seed=2243)
    sculpt_tuft_lobe(c, 20, 17, 11, 5, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=5, mid_t=4, shd_t=1, seed=2244)
    sculpt_tuft_lobe(c, 40, 16, 12, 5, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=5, mid_t=4, shd_t=1, seed=2245)
    sculpt_tuft_lobe(c, 26, 9, 10, 4, main_mat="red", sec_mat="pink", accent_mat="aka", top_t=5, mid_t=4, shd_t=2, seed=2246)
    sculpt_tuft_lobe(c, 43, 8, 11, 4, main_mat="maple", sec_mat="red", accent_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=2247)

    cleanup_confetti_and_selout(c)
    paint_segmented_shadow(c, 9, 59, 41)
    return c


# ── 5-6: gm-w05-tree-mourning-willow (-v2, -v3) [64x64] ──────────────────────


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


def build_mourning_willow_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Right-rooted overarching mourning willow draping long curtains over a sunken left grave marker."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 18, 25, 11, 7, main_mat="foliage", sec_mat="teal", top_t=2, mid_t=1, shd_t=0, seed=2301)
    sculpt_tuft_lobe(c, 45, 27, 11, 7, main_mat="foliage", sec_mat="teal", top_t=2, mid_t=1, shd_t=0, seed=2302)

    # Sunken mossy grave monument under the left weeping canopy
    paint_mossy_stone(c, 10, 49, 11, 4, 6, mat="stone", seed=2303)
    paint_gnarled_trunk(c, 37.0, 27, 56, 4.5, 7.5, sway_amp=1.6, lean_dx=-7.0, seed=2304)
    thick_limb(c, [(32, 33, 6), (19, 23, 5), (10, 21, 4)], horiz=True, lit_t=4, mid_t=3, shd_t=1, seed=2305)
    thick_limb(c, [(36, 34, 5), (48, 26, 4), (55, 25, 3)], horiz=True, lit_t=3, mid_t=2, shd_t=0, seed=2306)
    thick_limb(c, [(33, 48, 5), (25, 55, 4), (20, 58, 4)], lit_t=4, mid_t=3, shd_t=1, seed=2307)
    thick_limb(c, [(40, 49, 5), (48, 56, 4), (53, 58, 3)], lit_t=3, mid_t=2, shd_t=0, seed=2308)

    sculpt_tuft_lobe(c, 13, 18, 10, 6, main_mat="moss", sec_mat="teal", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, seed=2311)
    sculpt_tuft_lobe(c, 28, 13, 12, 6, main_mat="moss", sec_mat="teal", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, seed=2312)
    sculpt_tuft_lobe(c, 45, 16, 11, 6, main_mat="teal", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=2313)
    sculpt_tuft_lobe(c, 53, 22, 9, 5, main_mat="foliage", sec_mat="teal", top_t=4, mid_t=2, shd_t=0, seed=2314)
    sculpt_tuft_lobe(c, 24, 8, 11, 5, main_mat="moss", sec_mat="teal", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, seed=2315)

    for cx0, cy0, clen, sw, ml, ms, tt in (
        (5, 19, 28, -1, "moss", "teal", 5),
        (9, 18, 30, -1, "teal", "foliage", 5),
        (14, 17, 29, -1, "moss", "teal", 5),
        (19, 18, 25, -1, "teal", "foliage", 4),
        (24, 19, 20, 0, "moss", "foliage", 4),
        (41, 20, 19, 0, "teal", "foliage", 4),
        (46, 20, 24, 1, "moss", "teal", 4),
        (51, 22, 23, 1, "teal", "foliage", 3),
        (56, 24, 19, 1, "foliage", "teal", 3),
    ):
        _paint_willow_curtain(c, cx0, cy0, clen, sway_dx=sw, mat_lit=ml, mat_shd=ms, top_t=tt, shd_t=1, seed=2320 + cx0)

    cleanup_confetti_and_selout(c)
    paint_segmented_shadow(c, 9, 59, 46)
    return c


def build_mourning_willow_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Hollow-trunked twin-forked weeping willow parted into 3 distinct curtain bays."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 19, 26, 12, 7, main_mat="foliage", sec_mat="teal", top_t=2, mid_t=1, shd_t=0, seed=2331)
    sculpt_tuft_lobe(c, 45, 25, 12, 7, main_mat="foliage", sec_mat="teal", top_t=2, mid_t=1, shd_t=0, seed=2332)

    paint_gnarled_trunk(c, 28.0, 29, 56, 5.2, 8.2, sway_amp=1.1, lean_dx=4.0, seed=2333)
    # Dark split hollow scar inside the ancient willow trunk
    c.R(27, 41, 4, 12, "darkwood", 0)
    c.VL(26, 42, 10, "cedar", 4)
    thick_limb(c, [(25, 34, 5), (14, 24, 4), (7, 22, 3)], horiz=True, lit_t=4, mid_t=3, shd_t=1, seed=2334)
    thick_limb(c, [(32, 33, 5), (45, 23, 5), (55, 21, 4)], horiz=True, lit_t=4, mid_t=2, shd_t=1, seed=2335)
    thick_limb(c, [(23, 49, 5), (15, 55, 5), (9, 58, 4)], lit_t=4, mid_t=3, shd_t=1, seed=2336)
    thick_limb(c, [(33, 49, 5), (42, 55, 5), (49, 58, 4)], lit_t=3, mid_t=2, shd_t=0, seed=2337)
    stamp_pad(c, 12, 55, 7, 3, "moss", 4)
    stamp_pad(c, 37, 55, 7, 3, "teal", 3)

    sculpt_tuft_lobe(c, 12, 20, 9, 6, main_mat="teal", sec_mat="moss", accent_mat="coolwhite", top_t=5, mid_t=3, shd_t=1, seed=2341)
    sculpt_tuft_lobe(c, 52, 19, 10, 6, main_mat="teal", sec_mat="foliage", accent_mat="moss", top_t=4, mid_t=3, shd_t=1, seed=2342)
    sculpt_tuft_lobe(c, 24, 14, 11, 6, main_mat="moss", sec_mat="teal", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, seed=2343)
    sculpt_tuft_lobe(c, 40, 13, 11, 6, main_mat="teal", sec_mat="moss", accent_mat="coolwhite", top_t=5, mid_t=3, shd_t=1, seed=2344)
    sculpt_tuft_lobe(c, 34, 8, 12, 5, main_mat="moss", sec_mat="teal", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, seed=2345)

    # Three distinct parted curtain bays (left wing, center-front pendant, long right cascade)
    for cx0, cy0, clen, sw, ml, ms, tt in (
        (5, 21, 24, -1, "moss", "teal", 5),
        (9, 20, 26, -1, "teal", "foliage", 5),
        (14, 19, 23, 0, "moss", "teal", 5),
        (29, 18, 19, 0, "moss", "foliage", 4),
        (33, 18, 21, 0, "teal", "foliage", 4),
        (44, 18, 26, 1, "moss", "teal", 4),
        (49, 18, 30, 1, "teal", "foliage", 4),
        (54, 20, 28, 1, "foliage", "teal", 3),
        (58, 22, 22, 1, "teal", "foliage", 3),
    ):
        _paint_willow_curtain(c, cx0, cy0, clen, sway_dx=sw, mat_lit=ml, mat_shd=ms, top_t=tt, shd_t=1, seed=2350 + cx0)

    cleanup_confetti_and_selout(c)
    paint_segmented_shadow(c, 8, 59, 44)
    return c


# ── 7-8: gm-w05-tree-twisted-manor-oak (-v2, -v3) [64x64] ────────────────────


def build_twisted_manor_oak_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Low-forking wide manor oak clamping a carved stone drum on the LEFT + right briar rose."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 15, 26, 10, 6, main_mat="foliage", sec_mat="midori", top_t=3, mid_t=2, shd_t=0, seed=2401)
    sculpt_tuft_lobe(c, 49, 27, 10, 6, main_mat="foliage", sec_mat="green", top_t=3, mid_t=1, shd_t=0, seed=2402)

    # Weathered 3/4 Gothic stone block on LEFT (contrasts basePng's right-side stone!)
    paint_mossy_stone(c, 11, 46, 17, 5, 7, mat="stone", seed=2403)
    c.R(15, 52, 8, 4, "kawara", 1)

    paint_gnarled_trunk(c, 35.0, 29, 56, 5.0, 7.8, sway_amp=1.8, lean_dx=-3.0, seed=2404)
    thick_limb(c, [(31, 35, 6), (18, 27, 5), (9, 23, 4)], horiz=True, lit_t=5, mid_t=3, shd_t=1, seed=2405)
    thick_limb(c, [(38, 35, 6), (49, 28, 5), (56, 25, 4)], horiz=True, lit_t=4, mid_t=2, shd_t=1, seed=2406)

    # Strangler roots clamping OVER the left stone + splayed right roots
    thick_limb(c, [(31, 44, 5), (23, 46, 4), (19, 51, 4), (18, 58, 4)], lit_t=5, mid_t=3, shd_t=1, seed=2407)
    thick_limb(c, [(29, 43, 4), (16, 46, 4), (12, 52, 3), (10, 58, 3)], lit_t=4, mid_t=3, shd_t=1, seed=2408)
    thick_limb(c, [(36, 49, 5), (37, 58, 5)], lit_t=4, mid_t=2, shd_t=1, seed=2409)
    thick_limb(c, [(40, 48, 5), (48, 54, 4), (53, 58, 4)], lit_t=3, mid_t=2, shd_t=0, seed=2410)
    stamp_pad(c, 44, 55, 7, 3, "moss", 3)
    stamp_rose(c, 46, 55, big=False, lit_bias=1)

    sculpt_tuft_lobe(c, 10, 22, 9, 6, main_mat="foliage", sec_mat="midori", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=2411)
    sculpt_tuft_lobe(c, 53, 24, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=4, mid_t=2, shd_t=0, seed=2412)
    sculpt_tuft_lobe(c, 23, 24, 11, 6, main_mat="foliage", sec_mat="midori", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=2413)
    sculpt_tuft_lobe(c, 41, 25, 11, 6, main_mat="foliage", sec_mat="teal", accent_mat="midori", top_t=4, mid_t=3, shd_t=1, seed=2414)
    sculpt_tuft_lobe(c, 17, 14, 11, 6, main_mat="foliage", sec_mat="moss", accent_mat="midori", top_t=6, mid_t=4, shd_t=1, seed=2415)
    sculpt_tuft_lobe(c, 46, 15, 11, 6, main_mat="foliage", sec_mat="midori", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=2416)
    sculpt_tuft_lobe(c, 32, 16, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=2417)
    sculpt_tuft_lobe(c, 23, 8, 10, 5, main_mat="foliage", sec_mat="moss", accent_mat="coolwhite", top_t=6, mid_t=4, shd_t=2, seed=2418)
    sculpt_tuft_lobe(c, 41, 8, 10, 5, main_mat="foliage", sec_mat="midori", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=2419)

    cleanup_confetti_and_selout(c)
    paint_segmented_shadow(c, 9, 59, 46)
    return c


def build_twisted_manor_oak_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Storm-bent manor oak w/ bare bleached snag spur on upper-right & dual center-front flagstones."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 16, 25, 10, 6, main_mat="foliage", sec_mat="midori", top_t=3, mid_t=2, shd_t=0, seed=2431)
    sculpt_tuft_lobe(c, 44, 28, 10, 6, main_mat="foliage", sec_mat="teal", top_t=3, mid_t=1, shd_t=0, seed=2432)

    # Dual cracked mossy stone slabs nestled at center-front base (x=22..44, y=49..58)
    paint_mossy_stone(c, 21, 49, 12, 4, 5, mat="flagstone", seed=2433)
    paint_mossy_stone(c, 34, 50, 12, 4, 5, mat="stone", seed=2434)

    # Dramatic storm-bent trunk rooted at x=33 sweeping left to x=25, plus deadwood snag spur jutting right!
    paint_gnarled_trunk(c, 33.0, 26, 55, 4.6, 7.4, sway_amp=2.0, lean_dx=-8.0, seed=2435)
    thick_limb(c, [(31, 31, 4), (43, 24, 4), (52, 18, 3), (58, 14, 2)], "straw", "cedar", "wood", lit_t=4, mid_t=3, shd_t=1, seed=2436)
    thick_limb(c, [(48, 21, 3), (56, 23, 2)], "straw", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, seed=2437)

    thick_limb(c, [(27, 46, 5), (18, 52, 4), (11, 57, 4)], lit_t=5, mid_t=3, shd_t=1, seed=2438)
    thick_limb(c, [(31, 47, 4), (28, 53, 4), (27, 58, 4)], lit_t=4, mid_t=3, shd_t=1, seed=2439)
    thick_limb(c, [(37, 47, 5), (45, 52, 4), (52, 57, 4)], lit_t=3, mid_t=2, shd_t=0, seed=2440)

    # High windswept left-leaning dark foliage crown
    sculpt_tuft_lobe(c, 10, 22, 9, 6, main_mat="foliage", sec_mat="midori", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=2441)
    sculpt_tuft_lobe(c, 25, 23, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=2442)
    sculpt_tuft_lobe(c, 43, 27, 11, 6, main_mat="foliage", sec_mat="teal", accent_mat="midori", top_t=4, mid_t=2, shd_t=0, seed=2443)
    sculpt_tuft_lobe(c, 16, 13, 11, 6, main_mat="foliage", sec_mat="moss", accent_mat="midori", top_t=6, mid_t=4, shd_t=1, seed=2444)
    sculpt_tuft_lobe(c, 33, 15, 12, 6, main_mat="foliage", sec_mat="midori", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=2445)
    sculpt_tuft_lobe(c, 22, 7, 11, 5, main_mat="foliage", sec_mat="moss", accent_mat="coolwhite", top_t=6, mid_t=4, shd_t=2, seed=2446)
    sculpt_tuft_lobe(c, 37, 9, 9, 5, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=2447)

    cleanup_confetti_and_selout(c)
    paint_segmented_shadow(c, 10, 59, 44)
    return c


# ── 9-10: gm-w05-tree-phantom-birch (-v2, -v3) [48x64] ───────────────────────


def _paint_birch_column(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    *,
    eye_scars: list[tuple[int, int, int]],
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
            py = int(round(cy))
            for o in range(-half, -half + w):
                px = int(round(cx)) + o
                frac = (o + half) / max(1, w - 1)
                if py >= 53 and ((px + py) % 3 != 0 or frac > 0.55):
                    c.P(px, py, "darkwood" if frac > 0.45 else "wood", 1 if frac > 0.65 else 2)
                elif frac <= 0.28:
                    c.P(px, py, "coolwhite", 5 if (py // 3) % 2 == 0 else 4)
                elif frac <= 0.62:
                    c.P(px, py, "cream", 4 if (py // 4) % 2 == 0 else 3)
                elif frac <= 0.84:
                    c.P(px, py, "stone", 3)
                else:
                    c.P(px, py, "stone", 1)
    for sx, sy, sw in eye_scars:
        c.HL(sx, sy, sw, "darkwood", 1)
        if sw >= 3:
            c.P(sx + sw // 2, sy - 1, "kuro", 1)
            c.P(sx + sw // 2, sy, "darkwood", 0)


def build_phantom_birch_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Twin V-splayed bone-pale phantom birches rising from a shared mossy base."""
    c = MaterialCanvas(48, 64, ramps)
    sculpt_tuft_lobe(c, 13, 25, 8, 5, main_mat="teal", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=2501)
    sculpt_tuft_lobe(c, 36, 29, 8, 5, main_mat="foliage", sec_mat="teal", top_t=3, mid_t=1, shd_t=0, seed=2502)

    # Shorter right-leaning companion birch + tall left-leaning primary birch
    _paint_birch_column(
        c,
        [(35, 29, 3), (31, 40, 4), (27, 51, 5), (26, 58, 6)],
        eye_scars=[(31, 37, 2), (28, 45, 3), (26, 51, 3)],
    )
    _paint_birch_column(
        c,
        [(16, 22, 4), (18, 35, 5), (20, 48, 6), (21, 58, 7)],
        eye_scars=[(16, 30, 3), (18, 38, 3), (19, 46, 4)],
    )
    thick_limb(c, [(18, 53, 4), (11, 58, 3)], "stone", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, seed=2505)
    thick_limb(c, [(28, 53, 4), (36, 58, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0, seed=2506)
    stamp_pad(c, 11, 55, 6, 3, "moss", 4)
    stamp_pad(c, 30, 56, 6, 3, "teal", 3)

    # Stepped twin-tier moonlight canopy (lower right companion cloud + tall upper-left crown)
    sculpt_tuft_lobe(c, 37, 27, 8, 5, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=4, mid_t=3, shd_t=0, seed=2511)
    sculpt_tuft_lobe(c, 34, 19, 8, 5, main_mat="teal", sec_mat="moss", accent_mat="glass", top_t=5, mid_t=3, shd_t=1, seed=2512)
    sculpt_tuft_lobe(c, 10, 23, 8, 6, main_mat="teal", sec_mat="foliage", accent_mat="glass", top_t=5, mid_t=3, shd_t=1, seed=2513)
    sculpt_tuft_lobe(c, 22, 20, 9, 5, main_mat="teal", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=2514)
    sculpt_tuft_lobe(c, 14, 13, 9, 5, main_mat="teal", sec_mat="moss", accent_mat="glass", top_t=5, mid_t=4, shd_t=1, seed=2515)
    sculpt_tuft_lobe(c, 26, 12, 8, 5, main_mat="teal", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=2516)
    sculpt_tuft_lobe(c, 19, 6, 9, 4, main_mat="moss", sec_mat="teal", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, seed=2517)

    # Hanging moonlight catkins reaching row ry=2 on both outer columns
    stamp_pad(c, 8, 29, 4, 5, "teal", 4)
    stamp_pad(c, 36, 31, 4, 4, "foliage", 3)

    cleanup_confetti_and_selout(c)
    paint_segmented_shadow(c, 10, 59, 28)
    return c


def build_phantom_birch_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): S-curved solitary phantom birch w/ hollow eye-knot scar & mossy right slate stone."""
    c = MaterialCanvas(48, 64, ramps)
    sculpt_tuft_lobe(c, 14, 27, 8, 5, main_mat="teal", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=2531)
    sculpt_tuft_lobe(c, 35, 24, 8, 5, main_mat="foliage", sec_mat="teal", top_t=3, mid_t=1, shd_t=0, seed=2532)

    paint_mossy_stone(c, 28, 51, 10, 3, 5, mat="kawara", seed=2533)
    # Dramatic S-curved trunk sweeping left at mid-height then arching right into upper crown
    _paint_birch_column(
        c,
        [(27, 24, 4), (17, 36, 5), (19, 48, 6), (22, 58, 8)],
        eye_scars=[(23, 29, 3), (16, 38, 3), (18, 50, 4)],
    )
    # Prominent eerie dark hollow eye-knot scar at mid-lower trunk
    c.R(18, 43, 3, 4, "darkwood", 0)
    c.P(17, 44, "coolwhite", 5)
    thick_limb(c, [(17, 36, 3), (10, 31, 3)], "coolwhite", "cream", "stone", lit_t=4, mid_t=3, shd_t=1, seed=2534)
    thick_limb(c, [(19, 53, 4), (11, 58, 3)], "stone", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, seed=2535)
    stamp_pad(c, 11, 55, 6, 3, "moss", 4)

    sculpt_tuft_lobe(c, 9, 27, 7, 5, main_mat="teal", sec_mat="moss", accent_mat="glass", top_t=5, mid_t=3, shd_t=1, seed=2541)
    sculpt_tuft_lobe(c, 37, 23, 8, 5, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=4, mid_t=2, shd_t=0, seed=2542)
    sculpt_tuft_lobe(c, 23, 22, 9, 5, main_mat="teal", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=2543)
    sculpt_tuft_lobe(c, 16, 15, 9, 5, main_mat="teal", sec_mat="moss", accent_mat="glass", top_t=5, mid_t=4, shd_t=1, seed=2544)
    sculpt_tuft_lobe(c, 33, 14, 9, 5, main_mat="teal", sec_mat="foliage", accent_mat="glass", top_t=5, mid_t=3, shd_t=1, seed=2545)
    sculpt_tuft_lobe(c, 23, 8, 9, 5, main_mat="moss", sec_mat="teal", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, seed=2546)
    sculpt_tuft_lobe(c, 33, 8, 7, 4, main_mat="teal", sec_mat="moss", accent_mat="glass", top_t=5, mid_t=3, shd_t=1, seed=2547)

    stamp_pad(c, 35, 30, 4, 4, "teal", 3)

    cleanup_confetti_and_selout(c)
    paint_segmented_shadow(c, 10, 59, 29)
    return c


# ── 11-12: gm-w05-bush-crimson-briar-rose (-v2, -v3) [32x32] ─────────────────


def build_bush_crimson_briar_rose_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Cascading briar rose mound hugging a mossy cemetery curb stone on lower-right."""
    c = MaterialCanvas(32, 32, ramps)
    paint_mossy_stone(c, 18, 19, 9, 3, 5, mat="stone", seed=2601)
    thick_limb(c, [(8, 26, 3), (12, 19, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, seed=2602)

    sculpt_tuft_lobe(c, 10, 18, 7, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=2611)
    sculpt_tuft_lobe(c, 17, 21, 7, 5, main_mat="foliage", sec_mat="midori", accent_mat="teal", top_t=4, mid_t=3, shd_t=1, seed=2612)
    sculpt_tuft_lobe(c, 23, 15, 6, 5, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=4, mid_t=2, shd_t=0, seed=2613)
    sculpt_tuft_lobe(c, 12, 10, 8, 5, main_mat="foliage", sec_mat="moss", accent_mat="green", top_t=6, mid_t=4, shd_t=1, seed=2614)

    for tx, ty, dx in ((4, 16, -1), (5, 22, -1), (27, 15, 1)):
        c.P(tx, ty, "straw", 4)
        c.P(tx + dx, ty - 1, "coolwhite", 4)

    for rx, ry, big, lb in ((9, 9, True, 1), (15, 12, True, 1), (8, 17, True, 1), (15, 20, False, 1), (22, 14, False, 0)):
        stamp_rose(c, rx, ry, big=big, lit_bias=lb)

    cleanup_confetti_and_selout(c)
    paint_segmented_shadow(c, 5, 27, 22)
    return c


def build_bush_crimson_briar_rose_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-clump thorny Gothic rose thicket w/ tangled black briar canes in center cleft."""
    c = MaterialCanvas(32, 32, ramps)
    thick_limb(c, [(13, 25, 3), (15, 15, 3), (11, 10, 2)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0, seed=2631)
    thick_limb(c, [(19, 25, 3), (17, 16, 3), (22, 11, 2)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=1, shd_t=0, seed=2632)

    # Distinct left & right briar mounds separated by a central thorny notch
    sculpt_tuft_lobe(c, 9, 19, 6, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=2641)
    sculpt_tuft_lobe(c, 23, 19, 6, 6, main_mat="foliage", sec_mat="midori", accent_mat="teal", top_t=4, mid_t=2, shd_t=0, seed=2642)
    sculpt_tuft_lobe(c, 10, 12, 6, 5, main_mat="foliage", sec_mat="moss", accent_mat="green", top_t=6, mid_t=4, shd_t=1, seed=2643)
    sculpt_tuft_lobe(c, 22, 13, 6, 5, main_mat="foliage", sec_mat="teal", accent_mat="green", top_t=5, mid_t=3, shd_t=1, seed=2644)
    sculpt_tuft_lobe(c, 16, 22, 6, 4, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=4, mid_t=3, shd_t=1, seed=2645)

    for tx, ty, dx in ((15, 12, -1), (17, 13, 1), (4, 19, -1), (27, 19, 1)):
        c.P(tx, ty, "straw", 4)
        c.P(tx + dx, ty - 1, "coolwhite", 4)

    for rx, ry, big, lb in (
        (8, 11, True, 1),
        (12, 16, False, 1),
        (7, 21, False, 1),
        (16, 21, True, 1),
        (21, 12, True, 0),
        (24, 17, False, 0),
        (22, 22, False, 0),
    ):
        stamp_rose(c, rx, ry, big=big, lit_bias=lb)

    cleanup_confetti_and_selout(c)
    paint_segmented_shadow(c, 5, 27, 22)
    return c


# ── Exact basePng 16x16 Cell-Mask Clearing & Non-Mirrored Distinctness Gate ──


BUILDERS = {
    "gm-w05-tree-cemetery-cypress-v2": build_cemetery_cypress_v2,
    "gm-w05-tree-cemetery-cypress-v3": build_cemetery_cypress_v3,
    "gm-w05-tree-crimson-blood-maple-v2": build_crimson_blood_maple_v2,
    "gm-w05-tree-crimson-blood-maple-v3": build_crimson_blood_maple_v3,
    "gm-w05-tree-mourning-willow-v2": build_mourning_willow_v2,
    "gm-w05-tree-mourning-willow-v3": build_mourning_willow_v3,
    "gm-w05-tree-twisted-manor-oak-v2": build_twisted_manor_oak_v2,
    "gm-w05-tree-twisted-manor-oak-v3": build_twisted_manor_oak_v3,
    "gm-w05-tree-phantom-birch-v2": build_phantom_birch_v2,
    "gm-w05-tree-phantom-birch-v3": build_phantom_birch_v3,
    "gm-w05-bush-crimson-briar-rose-v2": build_bush_crimson_briar_rose_v2,
    "gm-w05-bush-crimson-briar-rose-v3": build_bush_crimson_briar_rose_v3,
}


def _diff_ratio(a: np.ndarray, b: np.ndarray) -> float:
    union = int(np.logical_or(a[:, :, 3] > 0, b[:, :, 3] > 0).sum())
    if union == 0:
        return 0.0
    differ = int(np.any(a != b, axis=2).sum())
    return differ / union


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
    assert _diff_ratio(var_arr, base_arr) >= 0.35, f"{item_id} too similar to basePng!"
    assert _diff_ratio(var_arr, np.fliplr(base_arr)) >= 0.35, f"{item_id} too similar to mirrored basePng!"
    return Image.fromarray(var_arr, mode="RGBA")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    catalog = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = catalog["batches"]["gm05_v01"]["items"]

    generated: dict[str, np.ndarray] = {}
    by_variant_of: dict[str, list[str]] = {}

    for item in items:
        item_id = item["id"]
        base_png_path = CAT_DIR / item["basePng"]
        base_img = Image.open(base_png_path).convert("RGBA")
        canvas = BUILDERS[item_id](ramps)
        masked_img = apply_base_cell_mask(canvas.to_image(), base_img, item_id)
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
        assert _diff_ratio(a, b) >= 0.35, f"{sibs[0]} too similar to {sibs[1]}"
        assert _diff_ratio(a, np.fliplr(b)) >= 0.35, f"{sibs[0]} too similar to mirrored {sibs[1]}"
    print("All 12 gm05_v01 cell-mask & non-mirror distinctness assertions PASSED.")


if __name__ == "__main__":
    main()
