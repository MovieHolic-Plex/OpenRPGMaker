#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 sibling variant generator for occult_zombie oz05_v01 (12 sprites).

Generates 12 non-mirrored sibling variants (-v2, -v3) across 6 forest tree species:
  - oz-w05-tree-talisman-sacred-{v2,v3}  (64x64)
  - oz-w05-tree-weeping-pagoda-{v2,v3}   (64x64)
  - oz-w05-tree-twisted-blackpine-{v2,v3}(48x64)
  - oz-w05-tree-blood-maple-{v2,v3}      (48x64)
  - oz-w05-tree-dark-bamboo-{v2,v3}      (48x64)
  - oz-w05-tree-fog-birch-{v2,v3}        (32x64)

Enforces locked palette `occult-zombie.json` (pv=0, av=0, zero #000000, dk=0.00),
strict 45-deg top-left lighting, stepped 2-5px foliage clusters, clear 3/4 top planes,
and `fitsWhereBaseFits` 16x16 cell-mask preservation against each item's `basePng`.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, rnd, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/occult-zombie.json"
CATEGORY_DIR = REPO_ROOT / "tiledata/world-objects/occult_zombie/oz05_cursed_ritual_forest"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ═══════════════════════════════════════════════════════════════════════════
# Shared Sculpting Primitives (45-deg Top-Left Light, Stepped 2-5px Clusters)
# ═══════════════════════════════════════════════════════════════════════════


def paint_ground_shadow(c: MaterialCanvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Grounded 3/4 elliptical contact shadow (opaque ink, zero #000000)."""
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if not (0 <= x < c.w and 0 <= y < c.h):
                continue
            dx = (x + 0.5 - cx) / max(1.0, rx)
            dy = (y + 0.5 - cy) / max(1.0, ry)
            d = dx * dx + dy * dy
            if d <= 0.96 and not c.on(x, y):
                c.P(x, y, "ink", 0 if d < 0.66 else 1)


def sculpt_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    lit_mat: str = "wood",
    shd_mat: str = "darkwood",
    lit_tones: tuple[int, int, int] = (5, 4, 3),
    shd_tones: tuple[int, int] = (2, 1),
    max_y: int | None = None,
    seed: int = 19,
) -> dict[tuple[int, int], tuple[float, float]]:
    """Sculpt a chunky (>=2-5px) 3D cylindrical trunk, branch, or buttress root."""
    y_cap = (c.h - 1) if max_y is None else min(c.h - 1, max_y)
    dense: list[tuple[float, float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
        for k in range(steps + 1):
            t = k / steps
            dense.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))

    pixels: dict[tuple[int, int], tuple[float, float, float]] = {}
    for cx, cy, r in dense:
        ri = int(math.ceil(r)) + 1
        for py in range(int(cy) - ri, int(cy) + ri + 1):
            if not (0 <= py <= y_cap):
                continue
            for px in range(int(cx) - ri, int(cx) + ri + 1):
                if not (0 <= px < c.w):
                    continue
                dx = (px + 0.5 - cx) / max(r, 0.85)
                dy = (py + 0.5 - cy) / max(r, 0.85)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    prev = pixels.get((px, py))
                    if prev is None or d < prev[2]:
                        pixels[(px, py)] = (dx, dy, d)

    out_nrm: dict[tuple[int, int], tuple[float, float]] = {}
    for (px, py), (dx, dy, _d) in pixels.items():
        out_nrm[(px, py)] = (dx, dy)
        v = (-dx * 0.69 - dy * 0.72) + ((h32(px // 2, py // 3, seed) % 5) - 2) * 0.08
        on_edge = any((px + ox, py + oy) not in pixels for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if on_edge and (dx + dy > 0.22):
            c.P(px, py, shd_mat, 0 if dx + dy > 0.68 else shd_tones[1])
        elif v > 0.35:
            c.P(px, py, lit_mat, lit_tones[0])
        elif v > 0.06:
            c.P(px, py, lit_mat, lit_tones[1])
        elif v > -0.24:
            c.P(px, py, lit_mat, lit_tones[2])
        elif v > -0.52:
            c.P(px, py, shd_mat, shd_tones[0])
        else:
            c.P(px, py, shd_mat, shd_tones[1])
    return out_nrm


def sculpt_pagoda_canopy(
    c: MaterialCanvas,
    lobes: list[tuple[list[tuple[float, float, float]], float, int]],
    *,
    main_mat: str = "moss",
    hi_mat: str = "moss",
    shd_mat: str = "foliage",
    cx_glob: float = 30.0,
    cy_glob: float = 16.0,
) -> None:
    """Sculpt overlapping 3D clay canopy lobes with stepped 3x2 leaf clusters & open top-left sel-out."""
    canvas_pts: dict[tuple[int, int], tuple[int, float, float, float, float, float]] = {}

    for lobe_idx, (blobs, bias, seed) in enumerate(lobes):
        all_x = [b[0] for b in blobs]
        all_y = [b[1] for b in blobs]
        cx_mid = sum(all_x) / len(all_x)
        cy_mid = sum(all_y) / len(all_y)
        span_x = max(5.2, (max(b[0] + b[2] for b in blobs) - min(b[0] - b[2] for b in blobs)) * 0.5)
        span_y = max(4.2, (max(b[1] + b[2] for b in blobs) - min(b[1] - b[2] for b in blobs)) * 0.5)

        lobe_pts: dict[tuple[int, int], tuple[float, float, float]] = {}
        for bx, by, br in blobs:
            ri = int(math.ceil(br)) + 1
            for py in range(int(by) - ri, int(by) + ri + 1):
                for px in range(int(bx) - ri, int(bx) + ri + 1):
                    if not (0 <= px < c.w and 0 <= py < c.h):
                        continue
                    scallop = ((h32(px // 3, py // 2, seed + 13) % 5) - 2) * 0.06
                    eff_r = max(1.5, br * (1.0 + scallop))
                    dx = (px + 0.5 - bx) / eff_r
                    dy = (py + 0.5 - by) / eff_r
                    d = dx * dx + dy * dy
                    if d <= 1.0:
                        prev = lobe_pts.get((px, py))
                        if prev is None or d < prev[2]:
                            lobe_pts[(px, py)] = (dx, dy, d)

        for (px, py), (ldx, ldy, _ld) in lobe_pts.items():
            gx = (px + 0.5 - cx_mid) / span_x
            gy = (py + 0.5 - cy_mid) / span_y
            canvas_pts[(px, py)] = (lobe_idx, gx, gy, ldx, ldy, bias)

    hi_max = c.ramp_len(hi_mat) - 1
    main_max = c.ramp_len(main_mat) - 1
    for (px, py), (lobe_idx, gx, gy, ldx, ldy, bias) in canvas_pts.items():
        seed = lobes[lobe_idx][2]
        glob_x = (px - cx_glob) / 23.0
        glob_y = (py - cy_glob) / 13.0
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, (gx * gx + gy * gy) * 0.70)))

        glob_lit = (-glob_x * 0.44 - glob_y * 0.62) * 0.48
        lobe_lit = (-gx * 0.52 - gy * 0.72) * 0.44 + nz * 0.26
        sub_lit = (-ldx * 0.35 - ldy * 0.55) * 0.18
        cluster = ((h32(px // 3, py // 2, seed) % 5) - 2) * 0.11
        v = glob_lit + lobe_lit + sub_lit + cluster + bias

        if v > 0.72:
            c.P(px, py, hi_mat, min(hi_max, 5 if hi_mat == "moss" else 6))
        elif v > 0.38:
            c.P(px, py, main_mat, min(main_max, 4))
        elif v > 0.06:
            c.P(px, py, main_mat, min(main_max, 3))
        elif v > -0.24:
            c.P(px, py, main_mat, 2)
        elif v > -0.52:
            c.P(px, py, main_mat, 1)
        elif v > -0.78:
            c.P(px, py, shd_mat, 1)
        else:
            c.P(px, py, shd_mat, 0)

    # Notched inter-lobe overhang crevice pockets
    for (px, py), (lobe_idx, _gx, _gy, _ldx, _ldy, _bias) in canvas_pts.items():
        up = canvas_pts.get((px, py - 1))
        up2 = canvas_pts.get((px, py - 2))
        lf = canvas_pts.get((px - 1, py))
        if up is not None and up[0] > lobe_idx:
            notch = h32(px // 3, py // 2, 91) % 4
            if px < 20 and notch == 0:
                c.shift(px, py, -1)
            elif px < 22:
                c.P(px, py, main_mat, 1)
            else:
                c.P(px, py, main_mat if notch == 0 else shd_mat, 0 if px > 32 else 1)
        elif up2 is not None and up2[0] > lobe_idx and (h32(px // 2, py, 97) % 2 == 0):
            c.shift(px, py, -1)
        elif lf is not None and lf[0] > lobe_idx and px > 28:
            c.shift(px, py, -1)

    # Selective outer silhouette rim (open sunlit top-left crown!)
    for (px, py) in canvas_pts:
        up_out = (px, py - 1) not in canvas_pts
        dn_out = (px, py + 1) not in canvas_pts
        lf_out = (px - 1, py) not in canvas_pts
        rt_out = (px + 1, py) not in canvas_pts
        if not (up_out or dn_out or lf_out or rt_out):
            continue
        glob_x = (px - cx_glob) / 24.0
        glob_y = (py - cy_glob) / 12.0
        if dn_out:
            c.P(px, py, shd_mat, 0 if glob_x > -0.35 else 1)
        elif rt_out and glob_y > -0.25:
            c.P(px, py, shd_mat if glob_y > 0.15 else main_mat, 1)
        elif (up_out or lf_out) and (glob_x + glob_y < 0.16):
            cur = c.get(px, py)
            if cur is not None and cur[0] in (main_mat, hi_mat):
                c.P(px, py, cur[0], max(3, cur[1]))
        else:
            cur = c.get(px, py)
            if cur is not None:
                c.P(px, py, main_mat, min(cur[1], 2))


def paint_weeping_curtain(
    c: MaterialCanvas,
    x: int,
    y0: int,
    length: int,
    width: int,
    *,
    mat: str = "moss",
    shd_mat: str = "foliage",
    sway: int = 0,
    lit_boost: int = 0,
    seed: int = 1,
) -> None:
    """Chunky 2-4px pendulous weeping moss curtain with >=2px row overlap & 3D shading."""
    prev_x0 = x
    prev_w = width
    m_max = c.ramp_len(mat) - 1
    for dy in range(length):
        t = dy / max(1, length - 1)
        dx_shift = 1 if (sway > 0 and t > 0.55) else (-1 if (sway < 0 and t > 0.55) else 0)
        w = max(2, width - (1 if t > 0.62 and width >= 3 else 0) - (1 if t > 0.85 and width >= 4 else 0))
        if dy % 5 in (1, 2) and t < 0.72 and h32(x, dy // 3, seed) % 3 == 0:
            w = min(4, w + 1)
        px0 = x + dx_shift
        if dy > 0 and min(px0 + w, prev_x0 + prev_w) - max(px0, prev_x0) < 2:
            w = max(w, 3)
            if px0 > prev_x0:
                px0 = prev_x0
        prev_x0, prev_w = px0, w
        py = y0 + dy

        under_canopy = -1 if dy < 2 else 0
        tip_shade = -1 if dy >= length - 2 else 0
        for i in range(w):
            px = px0 + i
            if i == 0:
                tone = max(2, min(m_max, 3 + lit_boost + under_canopy + tip_shade))
                c.P(px, py, mat, tone)
            elif i == w - 1:
                if under_canopy < 0 or dy >= length - 2:
                    c.P(px, py, shd_mat, 0 if w >= 3 else 1)
                else:
                    c.P(px, py, mat, max(1, 1 + max(0, lit_boost - 1)))
            else:
                cl = 1 if (h32(px // 2, py // 3, seed + 5) % 3 == 0) else 0
                tone = max(1, min(m_max - 1, 2 + lit_boost + cl + under_canopy))
                c.P(px, py, mat, tone)


def paint_lobe(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str,
    *,
    tones: tuple[int, int, int, int],
    seed: int = 1,
    accent: tuple[str, int] | None = None,
) -> None:
    """Sculpted 3D foliage lobe with stepped 3px clusters & open top-left sel-out."""
    t_shd, t_dark, t_mid, t_lit = tones
    pts: dict[tuple[int, int], tuple[float, float, float]] = {}
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            if not (0 <= x < c.w and 0 <= y < c.h):
                continue
            dx = (x + 0.5 - cx) / max(1.0, rx)
            dy = (y + 0.5 - cy) / max(1.0, ry)
            ang = int((math.atan2(dy, dx) + math.pi) * 3.2) + seed * 3
            wob = 0.08 * math.sin(ang * 1.7 + seed) + 0.06 * math.cos((x // 3) * 1.3 - (y // 3) * 0.9 + seed)
            if dy > 0.25:
                wob += 0.10 if (((x + seed * 2) // 3) % 2 == 0) else -0.05
            d = dx * dx + dy * dy
            if d <= (1.0 + wob) ** 2:
                pts[(x, y)] = (dx, dy, min(1.0, d))

    # Drop 1px spurs
    for _ in range(2):
        spurs = [
            pt for pt in pts
            if sum((pt[0] + ox, pt[1] + oy) in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))) <= 1
        ]
        for pt in spurs:
            del pts[pt]

    for (x, y), (dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.05, 1.0 - d * 0.85))
        _, cl_shift = tex_cluster(x, y, mat, 2, s=seed + 13, scale=3, amt=0.34)
        lit = dx * (-0.65) + dy * (-0.76) + nz * 0.36 + (cl_shift - 2) * 0.19
        if lit > 0.52:
            if accent is not None and lit > 0.74:
                c.P(x, y, accent[0], accent[1])
            else:
                c.P(x, y, mat, t_lit)
        elif lit > 0.10:
            c.P(x, y, mat, t_mid)
        elif lit > -0.32:
            c.P(x, y, mat, t_dark)
        else:
            c.P(x, y, mat, t_shd)

    for (x, y), (dx, dy, _) in pts.items():
        if not any((x + ox, y + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            continue
        if dy > 0.38 or (dx > 0.45 and dy > -0.05):
            c.P(x, y, mat, t_shd)
        elif dy > 0.08 and dx > 0.15:
            g = c.get(x, y)
            if g:
                c.P(x, y, g[0], min(g[1], t_dark))


def paint_boulder_34(c: MaterialCanvas, x: int, y: int, w: int, h: int) -> None:
    """Chunky 3/4 mossy forest boulder with clear 40% horizontal top plane & shaded front."""
    top_h = max(3, int(round(h * 0.42)))
    for j in range(h):
        for i in range(w):
            if (i + j < 2) or ((w - 1 - i) + j < 2) or (j == h - 1 and i in (0, w - 1)):
                continue
            if j < top_h:
                t = 5 if (i < w * 0.55 and j > 0) else 4
            elif j == top_h:
                t = 5 if i < w * 0.65 else 3
            else:
                t = max(0, (3 if i < w * 0.35 else 2 if i < w * 0.75 else 1) - (1 if j == h - 1 else 0))
            c.P(x + i, y + j, "stone", t)
    c.R(x + 2, y + 1, max(3, w // 2 + 1), max(2, top_h - 1), "moss", 3)
    c.R(x + 2, y + 1, max(2, w // 3), 2, "moss", 4)
    if top_h < h - 1:
        c.R(x + 3, y + top_h, min(3, w - 4), 2, "moss", 2)


# ═══════════════════════════════════════════════════════════════════════════
# 1 & 2. oz-w05-tree-talisman-sacred (-v2, -v3) — 64x64
# ═══════════════════════════════════════════════════════════════════════════


def paint_talisman_strip(c: MaterialCanvas, x: int, y: int, w: int = 4, h: int = 7, *, sway: int = 0) -> None:
    """Weathered yellow paper talisman with red ritual seal glyphs."""
    for dy in range(h):
        sx = x + (sway if dy >= h // 2 else 0)
        for dx in range(w):
            tone = 5 if (dx == 0 and dy < h - 1) else (4 if dx < w - 1 else 2)
            if dy == h - 1:
                tone = max(2, tone - 1)
            c.P(sx + dx, y + dy, "yellow", tone)
    # Chunky 2px red brush glyph blocks
    gx0 = x + 1
    c.R(gx0, y + 1, 2, 2, "red", 3)
    c.P(gx0, y + 1, "red", 2)
    if h >= 6:
        gx1 = x + 1 + sway
        c.R(gx1, y + 4, 2, 2, "red", 3)
        c.P(gx1 + 1, y + 5, "red", 2)


def paint_shimenawa_belt(c: MaterialCanvas, x0: int, x1: int, y_base: int, *, sag: float = 1.6) -> None:
    """Braided straw shimenawa rope wrapping 3/4 around sacred trunk waist."""
    span = max(1, x1 - x0)
    for x in range(x0, x1 + 1):
        u = (x - x0) / span
        yy = y_base + int(round(math.sin(u * math.pi) * sag))
        braid = ((x // 2) % 2 == 0)
        lit_side = u < 0.62
        top_t = (5 if braid else 4) if lit_side else (3 if braid else 2)
        bot_t = (3 if braid else 2) if lit_side else (2 if braid else 1)
        c.P(x, yy, "straw", top_t)
        c.P(x, yy + 1, "straw", bot_t)
        if braid and lit_side and 0.12 < u < 0.55:
            c.P(x, yy, "cream", 5)
        c.P(x, yy + 2, "darkwood", 0 if u > 0.5 else 1)


def paint_red_mushroom(c: MaterialCanvas, cx: int, y_base: int, *, large: bool = True) -> None:
    """Chunky 3/4 crimson mushroom cap + pale yellow-bone stalk at root hollows."""
    if large:
        # Stalk (2x3)
        c.R(cx - 1, y_base - 2, 2, 3, "yellow", 4)
        c.VL(cx - 1, y_base - 2, 3, "yellow", 5)
        c.P(cx, y_base, "yellow", 2)
        # 3/4 crimson cap (6x3)
        c.R(cx - 2, y_base - 5, 5, 2, "red", 3)
        c.R(cx - 3, y_base - 4, 6, 2, "red", 2)
        c.R(cx - 2, y_base - 5, 3, 2, "red", 4)
        c.P(cx - 1, y_base - 5, "red", 5)
        c.HL(cx - 2, y_base - 3, 5, "red", 1)
    else:
        c.R(cx - 1, y_base - 1, 2, 2, "yellow", 4)
        c.P(cx - 1, y_base - 1, "yellow", 5)
        c.R(cx - 2, y_base - 3, 4, 2, "red", 3)
        c.HL(cx - 2, y_base - 3, 2, "red", 4)
        c.HL(cx - 1, y_base - 2, 3, "red", 1)


def paint_gravestone_34(c: MaterialCanvas, x: int, y: int, w: int = 8, h: int = 12, *, tilt: int = 0) -> None:
    """Weathered 3/4 village ritual gravestone with clear 3px horizontal top plane, moss cap & red seal."""
    # Base plinth (clear 3/4 horizontal top plane + front)
    c.R(x - 1, y + h - 3, w + 2, 2, "stone", 4)
    c.HL(x - 1, y + h - 3, w, "stone", 5)
    c.R(x - 1, y + h - 1, w + 2, 2, "stone", 1)
    # Stele shaft with 3px 3/4 top plane
    for dy in range(h - 2):
        sx = x + (tilt if dy < 4 else 0)
        for dx in range(w):
            if dy == 0 and dx in (0, w - 1):
                continue
            if dy < 3:
                t = 5 if dx < w - 2 else 4
            else:
                t = 4 if dx < 2 else (3 if dx < w - 2 else 1)
                if dx == w - 1:
                    t = 0
            c.P(sx + dx, y + dy, "stone", t)
    # Creeping moss cap on top-right or top-left shoulder
    mx = x + (w - 4 if tilt <= 0 else 0)
    c.R(mx, y, 4, 3, "moss", 3)
    c.R(mx, y, 2, 2, "moss", 4)
    c.R(mx + 1, y + 3, 3, 2, "moss", 2)
    # Faint red ritual inscription marks on front face
    c.R(x + w // 2, y + 4, 2, 2, "red", 3)
    c.R(x + w // 2, y + 7, 2, 2, "red", 2)


def build_talisman_sacred_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-talisman-sacred-v2 (64x64): Twin-forked right-leaning dangsan tree + right stele."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Deep under-canopy shadow vault
    c.blob([(20, 22, 8.5), (32, 20, 10.0), (44, 22, 8.2), (13, 24, 6.0)], "foliage", base=1, s=17, rim=0)

    # 2. Gnarled leaning sacred trunk, twin fork & 5 spreading buttress roots
    sculpt_limb(c, [(24, 48, 3.8), (16, 53, 3.1), (9, 57, 2.3), (6, 59, 1.7)], seed=21)
    sculpt_limb(c, [(37, 48, 3.6), (44, 53, 2.9), (49, 57, 2.1)], seed=23)
    sculpt_limb(
        c,
        [(28, 56, 7.6), (29, 49, 6.8), (32, 42, 6.2), (33, 35, 6.4), (32, 28, 5.8)],
        seed=29,
    )
    # Wide twin-forked upper boughs
    sculpt_limb(c, [(30, 34, 4.4), (21, 28, 3.6), (13, 24, 2.7)], seed=31)
    sculpt_limb(c, [(35, 33, 4.4), (44, 27, 3.6), (51, 24, 2.6)], seed=37)
    sculpt_limb(c, [(32, 29, 3.5), (30, 22, 2.8)], seed=41)

    # Foreground root claws framing lower spirit cavity
    sculpt_limb(c, [(26, 49, 3.7), (20, 55, 3.0), (15, 59, 2.2)], seed=43)
    sculpt_limb(c, [(31, 50, 3.6), (30, 56, 2.9), (28, 60, 2.1)], seed=47)
    sculpt_limb(c, [(35, 49, 3.6), (40, 56, 2.9), (44, 60, 2.0)], seed=53)

    # Spirit-sap hollow on lower-left trunk waist (leaking glowing teal/foliage sap!)
    c.R(26, 43, 5, 7, "darkwood", 0)
    c.R(27, 44, 3, 5, "ink", 0)
    c.R(27, 47, 2, 4, "teal", 3)
    c.R(28, 49, 2, 3, "foliage", 5)
    c.P(27, 48, "teal", 4)
    # Dark root arch pockets
    c.R(21, 56, 5, 4, "darkwood", 0)
    c.R(22, 57, 4, 3, "ink", 0)
    c.R(33, 55, 5, 5, "darkwood", 0)
    c.R(34, 57, 4, 3, "ink", 0)

    # 3. Braided straw shimenawa belt higher across the twin-fork waist + 3 paper talismans
    paint_shimenawa_belt(c, 24, 40, 36, sag=1.8)
    paint_talisman_strip(c, 22, 38, w=4, h=7, sway=-1)
    paint_talisman_strip(c, 30, 39, w=4, h=8, sway=0)
    paint_talisman_strip(c, 38, 38, w=4, h=7, sway=1)

    # 4. Weathered 3/4 mossy gravestone shifted to RIGHT root pocket (x=47..55, y=45..57)
    paint_gravestone_34(c, 47, 46, w=8, h=12, tilt=1)

    # 5. Back moss curtains + multi-lobed sage/jade sacred canopy (high right-center & broad left domes)
    paint_weeping_curtain(c, 18, 25, 11, 3, sway=-1, lit_boost=0, seed=61)
    paint_weeping_curtain(c, 43, 25, 12, 3, sway=1, lit_boost=-1, seed=67)

    sculpt_pagoda_canopy(
        c,
        [
            ([(49, 21, 7.2), (55, 23, 5.6), (44, 22, 6.4)], -0.16, 101),
            ([(12, 21, 7.4), (7, 23, 5.6), (18, 22, 6.6)], 0.08, 103),
            ([(42, 14, 8.0), (49, 16, 6.6), (36, 16, 7.0)], -0.02, 107),
            ([(18, 13, 8.4), (12, 15, 6.8), (24, 15, 7.2)], 0.16, 109),
            ([(28, 19, 7.0), (35, 20, 6.8), (22, 20, 6.0)], 0.04, 113),
            ([(21, 8, 7.4), (16, 10, 6.2), (26, 9, 6.6)], 0.20, 127),
            ([(34, 7, 8.2), (29, 8, 7.0), (40, 9, 6.6)], 0.18, 131),
        ],
        main_mat="midori",
        hi_mat="moss",
        shd_mat="foliage",
        cx_glob=31.0,
        cy_glob=15.0,
    )

    # Foreground hanging moss curtains + branch talisman on LEFT hanging eave
    paint_weeping_curtain(c, 7, 23, 13, 3, mat="moss", sway=-1, lit_boost=1, seed=141)
    paint_weeping_curtain(c, 13, 23, 16, 4, mat="moss", sway=-1, lit_boost=1, seed=143)
    paint_weeping_curtain(c, 20, 23, 9, 3, mat="midori", sway=0, lit_boost=1, seed=149)
    paint_weeping_curtain(c, 37, 23, 10, 3, mat="midori", sway=0, lit_boost=0, seed=151)
    paint_weeping_curtain(c, 46, 23, 15, 4, mat="midori", sway=1, lit_boost=0, seed=157)
    paint_weeping_curtain(c, 53, 24, 11, 3, mat="midori", sway=1, lit_boost=-1, seed=163)
    # Talisman tied under left hanging moss bough
    c.R(12, 33, 3, 2, "straw", 4)
    paint_talisman_strip(c, 11, 35, w=4, h=7, sway=-1)

    # 6. Red base mushrooms clustered at left & center-right root hollows
    paint_red_mushroom(c, 14, 59, large=True)
    paint_red_mushroom(c, 9, 60, large=False)
    paint_red_mushroom(c, 37, 59, large=True)
    paint_red_mushroom(c, 42, 60, large=False)

    # 7. Grounded 2px contact shadow
    c.foot_shadow(6, 60, 51, h=2, mat="ink", t=0)
    c.foot_shadow(11, 61, 43, h=1, mat="ink", t=0)
    return c


def build_talisman_sacred_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-talisman-sacred-v3 (64x64): Wide-buttressed left-leaning dangsan + altar stone & candle."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Deep under-canopy shadow pocket
    c.blob([(19, 23, 8.8), (31, 21, 9.8), (43, 23, 8.5), (51, 25, 6.2)], "foliage", base=1, s=31, rim=0)

    # 2. Squat, ancient split-bough trunk leaning leftward with broad arched root cage
    sculpt_limb(c, [(25, 47, 3.8), (18, 52, 3.1), (13, 56, 2.3)], seed=71)
    sculpt_limb(c, [(38, 47, 4.0), (46, 52, 3.3), (53, 57, 2.4), (56, 59, 1.8)], seed=73)
    sculpt_limb(
        c,
        [(33, 55, 8.0), (31, 48, 7.2), (28, 41, 6.5), (27, 34, 6.2), (26, 27, 5.5)],
        seed=79,
    )
    # Dramatic heavy right-reaching low bough & steep left crown bough
    sculpt_limb(c, [(26, 33, 4.3), (17, 27, 3.5), (10, 23, 2.6)], seed=83)
    sculpt_limb(c, [(31, 36, 4.6), (41, 30, 3.8), (49, 26, 3.0), (55, 25, 2.2)], seed=89)
    sculpt_limb(c, [(29, 29, 3.6), (34, 22, 2.8)], seed=97)

    # Foreground root buttresses
    sculpt_limb(c, [(27, 49, 3.8), (22, 55, 3.1), (19, 60, 2.2)], seed=101)
    sculpt_limb(c, [(33, 49, 3.8), (33, 56, 3.1), (32, 60, 2.2)], seed=103)
    sculpt_limb(c, [(37, 48, 3.7), (43, 55, 3.0), (48, 59, 2.2)], seed=107)

    # Right-center spirit hollow leaking cyan-jade ectoplasm sap
    c.R(31, 44, 5, 7, "darkwood", 0)
    c.R(32, 45, 3, 5, "ink", 0)
    c.R(32, 48, 2, 4, "teal", 4)
    c.R(33, 49, 2, 4, "foliage", 5)
    c.R(24, 55, 6, 5, "darkwood", 0)
    c.R(25, 57, 4, 3, "ink", 0)
    c.R(36, 55, 6, 5, "darkwood", 0)
    c.R(37, 57, 4, 3, "ink", 0)

    # 3. Diagonal low shimenawa rope across swollen trunk + 3 talismans & white hemp streamer
    paint_shimenawa_belt(c, 22, 39, 39, sag=2.0)
    paint_talisman_strip(c, 21, 41, w=4, h=7, sway=-1)
    paint_talisman_strip(c, 28, 42, w=4, h=7, sway=0)
    # White hemp cloth strip on right side of rope + talisman on right bough
    for dy in range(7):
        sx = 37 + (1 if dy >= 4 else 0)
        c.P(sx, 41 + dy, "cream", 5 if dy < 4 else 4)
        c.P(sx + 1, 41 + dy, "kinari", 2)
    c.R(45, 30, 3, 2, "straw", 4)
    paint_talisman_strip(c, 45, 32, w=4, h=7, sway=1)

    # 4. Left-front weathered gravestone + low 3/4 mossy stone offering table with candle stub
    paint_gravestone_34(c, 6, 44, w=7, h=12, tilt=-1)
    paint_boulder_34(c, 12, 53, 8, 6)
    # Melted white ritual candle stub on flat 3/4 stone top
    c.R(15, 50, 2, 4, "cream", 6)
    c.VL(16, 50, 4, "cream", 4)
    c.P(15, 49, "yellow", 5)

    # 5. Broad multi-tiered sage/moss canopy (towering left-upper dome + cascading right wing)
    sculpt_pagoda_canopy(
        c,
        [
            ([(50, 22, 7.4), (56, 24, 5.8), (44, 23, 6.6)], -0.18, 211),
            ([(11, 20, 7.6), (6, 22, 5.8), (17, 21, 6.8)], 0.10, 213),
            ([(43, 16, 8.0), (50, 18, 6.5), (37, 17, 7.0)], -0.05, 223),
            ([(31, 19, 7.5), (37, 20, 6.8), (25, 20, 6.6)], 0.04, 227),
            ([(17, 12, 8.5), (11, 14, 6.8), (23, 14, 7.4)], 0.18, 229),
            ([(35, 10, 7.6), (41, 12, 6.4), (30, 11, 6.8)], 0.10, 233),
            ([(22, 7, 8.4), (16, 9, 6.8), (28, 8, 7.2)], 0.24, 239),
        ],
        main_mat="moss",
        hi_mat="moss",
        shd_mat="foliage",
        cx_glob=28.0,
        cy_glob=15.0,
    )

    # Asymmetric hanging moss curtains
    paint_weeping_curtain(c, 6, 22, 12, 3, mat="moss", sway=-1, lit_boost=1, seed=241)
    paint_weeping_curtain(c, 12, 22, 17, 4, mat="moss", sway=0, lit_boost=1, seed=251)
    paint_weeping_curtain(c, 19, 22, 12, 3, mat="moss", sway=0, lit_boost=1, seed=257)
    paint_weeping_curtain(c, 34, 22, 9, 3, mat="midori", sway=0, lit_boost=0, seed=263)
    paint_weeping_curtain(c, 41, 23, 14, 3, mat="moss", sway=1, lit_boost=0, seed=269)
    paint_weeping_curtain(c, 50, 24, 18, 4, mat="midori", sway=1, lit_boost=-1, seed=271)
    paint_weeping_curtain(c, 56, 25, 12, 3, mat="midori", sway=1, lit_boost=-1, seed=277)

    # 6. Crimson mushroom clusters around center-left & right root flares
    paint_red_mushroom(c, 22, 60, large=True)
    paint_red_mushroom(c, 45, 59, large=True)
    paint_red_mushroom(c, 50, 60, large=False)
    paint_red_mushroom(c, 39, 60, large=False)

    # 7. Grounded 2px contact shadow
    c.foot_shadow(5, 59, 52, h=2, mat="ink", t=0)
    c.foot_shadow(16, 61, 36, h=1, mat="ink", t=0)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 3 & 4. oz-w05-tree-weeping-pagoda (-v2, -v3) — 64x64
# ═══════════════════════════════════════════════════════════════════════════


def build_weeping_pagoda_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-weeping-pagoda-v2 (64x64): Wide S-leaning trunk + right mossy boulder & long left cascade."""
    c = MaterialCanvas(64, 64, ramps)

    c.blob([(20, 22, 8.4), (33, 21, 9.5), (45, 23, 8.5), (12, 24, 6.2)], "foliage", base=1, s=19, rim=0)

    # Sweeping left-to-right S-curve darkwood trunk & wide root flare
    sculpt_limb(c, [(24, 48, 3.8), (17, 53, 3.1), (11, 57, 2.3), (7, 59, 1.7)], seed=31)
    sculpt_limb(c, [(35, 49, 3.8), (43, 54, 3.1), (49, 58, 2.3)], seed=37)
    sculpt_limb(
        c,
        [(28, 56, 7.2), (27, 49, 6.4), (30, 43, 5.6), (34, 37, 5.2), (35, 31, 5.5), (33, 25, 5.6)],
        seed=41,
    )
    # Visible forked scholar arms
    sculpt_limb(c, [(32, 33, 3.9), (22, 28, 3.2), (14, 24, 2.4)], seed=43)
    sculpt_limb(c, [(36, 31, 3.8), (45, 27, 3.1), (52, 25, 2.3)], seed=47)
    sculpt_limb(c, [(34, 27, 3.4), (37, 21, 2.7)], seed=53)

    # Mossy 3/4 boulder on RIGHT root pocket + smaller mossy stone on left
    paint_boulder_34(c, 44, 52, 11, 7)
    paint_boulder_34(c, 10, 54, 7, 5)
    sculpt_limb(c, [(26, 49, 3.6), (21, 55, 3.0), (17, 60, 2.1)], seed=59)
    sculpt_limb(c, [(30, 50, 3.5), (29, 56, 2.9), (28, 60, 2.1)], seed=61)
    sculpt_limb(c, [(33, 50, 3.6), (38, 56, 3.0), (42, 60, 2.1)], seed=67)

    # Cursed hollow knot on right-leaning waist
    c.R(31, 39, 3, 6, "darkwood", 0)
    c.R(32, 40, 2, 4, "ink", 0)
    c.R(31, 44, 2, 2, "moss", 4)
    c.R(32, 45, 2, 2, "teal", 3)
    c.R(22, 56, 5, 4, "darkwood", 0)
    c.R(23, 58, 4, 2, "ink", 0)
    c.R(32, 56, 5, 4, "darkwood", 0)

    # Back curtains
    paint_weeping_curtain(c, 18, 25, 15, 3, sway=-1, lit_boost=0, seed=71)
    paint_weeping_curtain(c, 25, 26, 12, 3, sway=0, lit_boost=-1, seed=73)
    paint_weeping_curtain(c, 41, 26, 13, 3, sway=1, lit_boost=-1, seed=79)

    # 7 pagoda canopy lobes (high right-center crown + wide cascading left wing)
    sculpt_pagoda_canopy(
        c,
        [
            ([(49, 22, 7.0), (55, 24, 5.6), (44, 23, 6.4)], -0.18, 83),
            ([(12, 21, 7.6), (7, 23, 5.8), (18, 22, 6.8)], 0.08, 89),
            ([(44, 15, 7.8), (50, 17, 6.4), (38, 16, 6.8)], -0.04, 97),
            ([(18, 14, 8.2), (12, 16, 6.8), (24, 15, 7.2)], 0.16, 101),
            ([(31, 19, 7.4), (37, 20, 6.6), (25, 20, 6.4)], 0.04, 103),
            ([(23, 9, 7.6), (18, 11, 6.4), (28, 10, 6.8)], 0.20, 107),
            ([(35, 7, 8.2), (30, 9, 7.0), (41, 9, 6.6)], 0.18, 109),
        ],
        cx_glob=31.0,
        cy_glob=16.0,
    )

    # Dramatic long left weeping curtains + staggered shorter right curtains
    paint_weeping_curtain(c, 5, 24, 18, 3, sway=-1, lit_boost=1, seed=113)
    paint_weeping_curtain(c, 10, 23, 22, 4, sway=-1, lit_boost=1, seed=127)
    paint_weeping_curtain(c, 16, 24, 16, 3, sway=0, lit_boost=1, seed=131)
    paint_weeping_curtain(c, 22, 23, 12, 3, sway=0, lit_boost=1, seed=137)
    paint_weeping_curtain(c, 29, 23, 8, 3, sway=0, lit_boost=0, seed=139)
    paint_weeping_curtain(c, 38, 23, 11, 3, sway=0, lit_boost=0, seed=149)
    paint_weeping_curtain(c, 44, 24, 15, 4, sway=1, lit_boost=0, seed=151)
    paint_weeping_curtain(c, 50, 25, 13, 3, sway=1, lit_boost=-1, seed=157)
    paint_weeping_curtain(c, 55, 26, 10, 3, sway=1, lit_boost=-1, seed=163)

    c.foot_shadow(7, 59, 49, h=2, mat="ink", t=0)
    c.foot_shadow(15, 61, 34, h=1, mat="ink", t=0)
    return c


def build_weeping_pagoda_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-weeping-pagoda-v3 (64x64): Twin-stemmed scholar trunk + central boulder & left apex."""
    c = MaterialCanvas(64, 64, ramps)

    c.blob([(19, 22, 8.6), (31, 21, 9.6), (44, 24, 8.6), (51, 26, 6.4)], "foliage", base=1, s=23, rim=0)

    # Twin-stemmed twisted darkwood trunk splitting at y=42 around a dark hollow window
    sculpt_limb(c, [(25, 48, 3.7), (17, 53, 3.0), (10, 57, 2.3), (7, 59, 1.7)], seed=173)
    sculpt_limb(c, [(38, 48, 3.8), (46, 53, 3.1), (53, 58, 2.3), (56, 59, 1.7)], seed=179)
    sculpt_limb(c, [(32, 55, 7.8), (32, 48, 7.0), (31, 43, 6.4)], seed=181)
    # Left & right diverging stems
    sculpt_limb(c, [(28, 44, 4.4), (24, 37, 4.0), (22, 30, 3.8), (15, 25, 2.8)], seed=191)
    sculpt_limb(c, [(35, 44, 4.4), (39, 37, 3.9), (41, 30, 3.6), (49, 26, 2.7)], seed=193)
    sculpt_limb(c, [(24, 31, 3.2), (29, 23, 2.6)], seed=197)

    # Foreground root claws + clear 3/4 mossy boulder nestled in right-center root pocket
    sculpt_limb(c, [(27, 49, 3.5), (19, 55, 2.9), (14, 60, 2.1)], seed=199)
    sculpt_limb(c, [(33, 50, 3.6), (31, 56, 3.0), (29, 60, 2.2)], seed=211)
    sculpt_limb(c, [(38, 49, 3.4), (46, 55, 2.8), (51, 60, 2.0)], seed=223)
    paint_boulder_34(c, 35, 54, 10, 6)

    # Twin bark knots & glowing teal lichen in fork crotch
    c.R(29, 44, 4, 5, "darkwood", 0)
    c.R(30, 45, 2, 3, "ink", 0)
    c.R(30, 47, 2, 2, "teal", 3)
    c.R(29, 46, 2, 2, "moss", 4)
    c.R(35, 56, 5, 4, "darkwood", 0)
    c.R(36, 58, 4, 2, "ink", 0)

    # Back curtains visible through twin-stem arch
    paint_weeping_curtain(c, 29, 25, 14, 4, sway=0, lit_boost=-1, seed=227)
    paint_weeping_curtain(c, 20, 26, 13, 3, sway=-1, lit_boost=0, seed=229)
    paint_weeping_curtain(c, 43, 27, 14, 3, sway=1, lit_boost=-1, seed=233)

    # High left-center pagoda crown + lower cascading right terrace
    sculpt_pagoda_canopy(
        c,
        [
            ([(50, 24, 7.2), (56, 26, 5.6), (44, 25, 6.4)], -0.20, 239),
            ([(11, 20, 7.4), (6, 22, 5.6), (17, 21, 6.6)], 0.10, 241),
            ([(43, 18, 8.0), (50, 20, 6.6), (37, 19, 6.8)], -0.06, 251),
            ([(30, 18, 7.4), (36, 19, 6.6), (24, 19, 6.6)], 0.04, 257),
            ([(17, 12, 8.4), (11, 14, 6.8), (23, 14, 7.2)], 0.18, 263),
            ([(35, 12, 7.4), (41, 14, 6.2), (30, 13, 6.6)], 0.08, 269),
            ([(22, 7, 8.2), (16, 9, 6.8), (28, 8, 7.2)], 0.24, 271),
        ],
        cx_glob=28.0,
        cy_glob=15.0,
    )

    # Asymmetric curtain cascade (heavy right & outer-left curtains, framing twin trunk arch)
    paint_weeping_curtain(c, 6, 23, 15, 3, sway=-1, lit_boost=1, seed=277)
    paint_weeping_curtain(c, 11, 22, 18, 4, sway=-1, lit_boost=1, seed=281)
    paint_weeping_curtain(c, 17, 23, 11, 3, sway=0, lit_boost=1, seed=283)
    paint_weeping_curtain(c, 24, 22, 8, 3, sway=0, lit_boost=1, seed=293)
    paint_weeping_curtain(c, 35, 22, 10, 3, sway=0, lit_boost=0, seed=307)
    paint_weeping_curtain(c, 41, 24, 17, 4, sway=1, lit_boost=0, seed=311)
    paint_weeping_curtain(c, 48, 25, 21, 4, sway=1, lit_boost=-1, seed=313)
    paint_weeping_curtain(c, 54, 27, 16, 3, sway=1, lit_boost=-1, seed=317)

    c.foot_shadow(7, 59, 49, h=2, mat="ink", t=0)
    c.foot_shadow(13, 61, 36, h=1, mat="ink", t=0)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 5 & 6. oz-w05-tree-twisted-blackpine (-v2, -v3) — 48x64
# ═══════════════════════════════════════════════════════════════════════════


def build_twisted_blackpine_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-twisted-blackpine-v2 (48x64): Right-bowing bonsai S-bend + left mossy boulder."""
    c = MaterialCanvas(48, 64, ramps)
    paint_ground_shadow(c, 24.0, 59.5, 15.5, 2.8)
    paint_boulder_34(c, 8, 52, 11, 7)

    # Crooked trunk bowing right first, then sweeping up-left
    sculpt_limb(c, [(16, 59, 1.8), (20, 56, 2.5), (24, 54, 3.6)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 3, 2), shd_tones=(1, 0), seed=11)
    sculpt_limb(c, [(35, 59, 1.8), (30, 56, 2.6), (26, 54, 3.5)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 2, 1), shd_tones=(1, 0), seed=13)
    sculpt_limb(
        c,
        [(25, 55, 3.8), (29, 46, 3.4), (30, 38, 3.1), (23, 30, 2.8), (22, 20, 2.3), (25, 12, 1.8)],
        lit_mat="darkwood",
        shd_mat="darkwood",
        lit_tones=(4, 3, 2),
        shd_tones=(1, 0),
        seed=17,
    )
    # Reaching horizontal pine boughs
    sculpt_limb(c, [(29, 39, 2.4), (37, 36, 2.0), (41, 35, 1.6)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 2, 1), shd_tones=(1, 0), seed=19)
    sculpt_limb(c, [(23, 31, 2.4), (14, 28, 2.0), (8, 29, 1.6)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 3, 2), shd_tones=(1, 0), seed=23)
    sculpt_limb(c, [(23, 21, 2.1), (34, 19, 1.7)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 2, 1), shd_tones=(1, 0), seed=29)
    sculpt_limb(c, [(22, 18, 2.0), (14, 16, 1.7)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 3, 2), shd_tones=(1, 0), seed=31)

    # Bark crevices + stepped pale lichen patches
    c.R(28, 43, 2, 6, "darkwood", 0)
    c.R(25, 50, 2, 5, "darkwood", 0)
    for lx, ly in ((27, 40), (24, 48), (21, 27)):
        c.R(lx, ly, 3, 2, "moss", 4)
        c.HL(lx, ly, 2, "moss", 5)
        c.HL(lx + 1, ly + 2, 2, "moss", 3)

    # 7 asymmetric dark-teal & foliage needle cloud pads
    paint_lobe(c, 23, 22, 12.5, 6.2, "teal", tones=(0, 0, 1, 2), seed=4)
    paint_lobe(c, 37, 34, 8.5, 5.0, "teal", tones=(0, 1, 2, 3), seed=7, accent=("foliage", 4))
    paint_lobe(c, 12, 28, 9.2, 5.2, "foliage", tones=(0, 1, 3, 4), seed=12, accent=("teal", 4))
    paint_lobe(c, 35, 20, 9.2, 5.2, "foliage", tones=(0, 1, 2, 4), seed=16, accent=("teal", 3))
    paint_lobe(c, 14, 17, 9.0, 5.2, "foliage", tones=(0, 1, 3, 4), seed=22, accent=("teal", 4))
    paint_lobe(c, 25, 24, 8.8, 4.8, "teal", tones=(0, 1, 2, 4), seed=27, accent=("foliage", 4))
    paint_lobe(c, 25, 10, 10.8, 5.6, "foliage", tones=(0, 1, 3, 4), seed=33, accent=("teal", 4))

    for hx, hy, hw in ((19, 6, 4), (24, 6, 4), (9, 14, 4), (7, 25, 4), (31, 17, 4), (21, 21, 4)):
        c.HL(hx, hy, hw, "foliage", 4)
        c.HL(hx + 1, hy + 1, max(2, hw - 1), "teal", 3)
    return c


def build_twisted_blackpine_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-twisted-blackpine-v3 (48x64): Twin-leader forked mountain black pine + stepped rocks."""
    c = MaterialCanvas(48, 64, ramps)
    paint_ground_shadow(c, 24.0, 59.5, 16.0, 2.8)
    paint_boulder_34(c, 29, 53, 10, 6)
    paint_boulder_34(c, 9, 54, 8, 5)

    # Sturdy lower trunk forking at y=38 into low-left crooked limb & tall right-center spire
    sculpt_limb(c, [(14, 59, 1.8), (19, 56, 2.6), (23, 53, 3.7)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 3, 2), shd_tones=(1, 0), seed=41)
    sculpt_limb(c, [(33, 59, 1.8), (28, 56, 2.6), (25, 53, 3.6)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 2, 1), shd_tones=(1, 0), seed=43)
    sculpt_limb(c, [(24, 55, 4.0), (23, 46, 3.6), (24, 38, 3.4)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 3, 2), shd_tones=(1, 0), seed=47)
    # Left crooked leader
    sculpt_limb(c, [(23, 39, 2.7), (15, 34, 2.3), (11, 26, 2.0), (13, 19, 1.7)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 3, 2), shd_tones=(1, 0), seed=53)
    # Right tall main leader
    sculpt_limb(c, [(25, 38, 2.9), (30, 30, 2.5), (28, 20, 2.2), (24, 11, 1.8)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 3, 2), shd_tones=(1, 0), seed=59)
    sculpt_limb(c, [(30, 30, 2.1), (38, 28, 1.7)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 2, 1), shd_tones=(1, 0), seed=61)

    c.R(23, 45, 2, 7, "darkwood", 0)
    for lx, ly in ((20, 43), (22, 50), (27, 32), (14, 31)):
        c.R(lx, ly, 3, 2, "moss", 4)
        c.HL(lx, ly, 2, "moss", 5)

    # 7 twin-crown pine needle tiers (open window revealing twin fork in center)
    paint_lobe(c, 26, 21, 11.5, 5.8, "teal", tones=(0, 0, 1, 2), seed=51)
    paint_lobe(c, 10, 34, 7.8, 4.8, "foliage", tones=(0, 1, 3, 4), seed=55, accent=("teal", 3))
    paint_lobe(c, 37, 27, 8.8, 5.0, "teal", tones=(0, 1, 2, 3), seed=58, accent=("foliage", 4))
    paint_lobe(c, 12, 22, 8.8, 5.4, "foliage", tones=(0, 1, 3, 4), seed=62, accent=("teal", 4))
    paint_lobe(c, 34, 17, 9.2, 5.0, "foliage", tones=(0, 1, 2, 4), seed=65, accent=("teal", 3))
    paint_lobe(c, 16, 13, 8.5, 5.0, "teal", tones=(0, 1, 2, 4), seed=69, accent=("foliage", 4))
    paint_lobe(c, 26, 9, 10.2, 5.5, "foliage", tones=(0, 1, 3, 4), seed=73, accent=("teal", 4))

    for hx, hy, hw in ((20, 5, 4), (25, 6, 3), (11, 10, 4), (7, 19, 4), (6, 31, 3), (30, 14, 4)):
        c.HL(hx, hy, hw, "foliage", 4)
        c.HL(hx + 1, hy + 1, max(2, hw - 1), "teal", 3)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 7 & 8. oz-w05-tree-blood-maple (-v2, -v3) — 48x64
# ═══════════════════════════════════════════════════════════════════════════


def build_blood_maple_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-blood-maple-v2 (48x64): Left-curving gnarled trunk + high right-center crimson crown."""
    c = MaterialCanvas(48, 64, ramps)
    paint_ground_shadow(c, 24.0, 59.5, 16.0, 2.8)
    paint_boulder_34(c, 9, 53, 8, 6)

    # Fallen crimson leaf mats around roots
    for lx, ly, lw, mt, tt in (
        (17, 60, 4, "maple", 4),
        (23, 59, 3, "red", 3),
        (29, 60, 4, "maple", 3),
        (35, 58, 4, "red", 2),
        (12, 59, 3, "maple", 3),
    ):
        c.R(lx, ly, lw, 2, mt, tt)
        c.P(lx, ly, mt, min(5, tt + 1))

    # Crooked trunk leaning left then throwing a long bough right
    sculpt_limb(c, [(15, 59, 1.9), (20, 55, 2.8), (24, 51, 4.0)], lit_mat="wood", shd_mat="darkwood", lit_tones=(4, 3, 2), shd_tones=(1, 0), seed=101)
    sculpt_limb(c, [(35, 59, 1.9), (29, 55, 2.8), (26, 51, 3.8)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 2, 1), shd_tones=(1, 0), seed=103)
    sculpt_limb(c, [(25, 54, 4.2), (21, 45, 3.8), (21, 36, 3.4), (24, 28, 2.8)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 2, 1), shd_tones=(1, 0), seed=107)
    c.R(18, 41, 2, 9, "wood", 4)
    c.R(21, 46, 3, 6, "darkwood", 0)
    c.R(22, 47, 2, 4, "ink", 0)

    sculpt_limb(c, [(20, 36, 2.5), (12, 32, 2.1), (8, 30, 1.7)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 2, 1), shd_tones=(1, 0), seed=109)
    sculpt_limb(c, [(23, 34, 2.6), (33, 29, 2.2), (39, 27, 1.7)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(3, 2, 1), shd_tones=(1, 0), seed=113)
    sculpt_limb(c, [(24, 28, 2.3), (29, 19, 1.9)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 2, 1), shd_tones=(1, 0), seed=127)

    # 8 overlapping crimson/maroon lobes (high right-center crown + low left cascade)
    paint_lobe(c, 24, 24, 13.8, 8.8, "maple", tones=(0, 0, 1, 2), seed=13)
    paint_lobe(c, 10, 32, 7.8, 5.8, "maple", tones=(0, 1, 3, 4), seed=17, accent=("red", 3))
    paint_lobe(c, 38, 28, 8.0, 6.0, "maple", tones=(0, 1, 2, 3), seed=21, accent=("red", 2))
    paint_lobe(c, 13, 21, 8.8, 6.6, "red", tones=(0, 1, 2, 3), seed=25, accent=("maple", 4))
    paint_lobe(c, 35, 18, 8.8, 6.5, "maple", tones=(0, 1, 2, 4), seed=29, accent=("red", 3))
    paint_lobe(c, 23, 30, 8.0, 5.4, "maple", tones=(0, 1, 2, 4), seed=33, accent=("red", 3))
    paint_lobe(c, 22, 19, 8.6, 6.4, "red", tones=(0, 1, 2, 3), seed=37, accent=("maple", 4))
    paint_lobe(c, 27, 10, 10.2, 6.6, "maple", tones=(0, 1, 3, 4), seed=41, accent=("maple", 5))

    for hx, hy, hw in ((20, 6, 5), (25, 5, 4), (8, 17, 4), (6, 28, 3), (18, 16, 4), (31, 14, 3)):
        c.R(hx, hy, hw, 2, "maple", 4)
        c.HL(hx, hy, max(2, hw - 1), "maple", 5)
    for cx0, cy0, cw in ((15, 25, 5), (27, 25, 5), (20, 15, 4), (31, 21, 4)):
        c.HL(cx0, cy0, cw, "maple", 0)
        c.HL(cx0 + 1, cy0 + 1, cw - 1, "red", 0)
    return c


def build_blood_maple_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-blood-maple-v3 (48x64): Low twin-forked ancient maple + soaring left-center crown."""
    c = MaterialCanvas(48, 64, ramps)
    paint_ground_shadow(c, 24.0, 59.5, 16.5, 2.8)

    for lx, ly, lw, mt, tt in (
        (9, 58, 4, "red", 3),
        (14, 60, 4, "maple", 4),
        (21, 60, 3, "maple", 3),
        (27, 59, 4, "red", 2),
        (33, 60, 4, "maple", 3),
        (37, 58, 3, "maple", 2),
    ):
        c.R(lx, ly, lw, 2, mt, tt)
        c.P(lx, ly, mt, min(5, tt + 1))

    # Wide root flare & twin trunks splitting low at y=42
    sculpt_limb(c, [(11, 59, 1.9), (17, 55, 2.8), (22, 51, 4.0)], lit_mat="wood", shd_mat="darkwood", lit_tones=(4, 3, 2), shd_tones=(1, 0), seed=151)
    sculpt_limb(c, [(36, 59, 1.9), (30, 55, 2.8), (26, 51, 3.8)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 2, 1), shd_tones=(1, 0), seed=157)
    sculpt_limb(c, [(24, 55, 4.5), (24, 43, 4.2)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(4, 3, 2), shd_tones=(1, 0), seed=163)
    # Left & right diverging trunks
    sculpt_limb(c, [(22, 44, 3.1), (17, 35, 2.7), (14, 26, 2.3)], lit_mat="wood", shd_mat="darkwood", lit_tones=(4, 3, 2), shd_tones=(1, 0), seed=167)
    sculpt_limb(c, [(26, 44, 3.0), (32, 35, 2.6), (36, 27, 2.1)], lit_mat="darkwood", shd_mat="darkwood", lit_tones=(3, 2, 1), shd_tones=(1, 0), seed=173)
    c.R(23, 44, 3, 7, "darkwood", 0)
    c.R(24, 46, 2, 5, "ink", 0)

    # 8 rich twin-crown crimson/maroon clusters
    paint_lobe(c, 24, 23, 14.2, 8.8, "maple", tones=(0, 0, 1, 2), seed=63)
    paint_lobe(c, 9, 28, 7.5, 5.8, "maple", tones=(0, 1, 3, 4), seed=67, accent=("red", 3))
    paint_lobe(c, 38, 31, 7.8, 5.8, "maple", tones=(0, 1, 2, 3), seed=71, accent=("red", 2))
    paint_lobe(c, 36, 21, 8.8, 6.4, "red", tones=(0, 1, 2, 3), seed=75, accent=("maple", 4))
    paint_lobe(c, 13, 18, 9.0, 6.8, "maple", tones=(0, 1, 3, 4), seed=79, accent=("maple", 5))
    paint_lobe(c, 25, 29, 7.8, 5.2, "red", tones=(0, 1, 2, 3), seed=83, accent=("maple", 4))
    paint_lobe(c, 28, 15, 8.8, 6.2, "maple", tones=(0, 1, 2, 4), seed=87, accent=("red", 3))
    paint_lobe(c, 18, 10, 10.2, 6.6, "maple", tones=(0, 1, 3, 4), seed=91, accent=("maple", 5))

    for hx, hy, hw in ((12, 6, 5), (17, 5, 4), (7, 15, 4), (6, 25, 3), (24, 11, 4), (32, 17, 3)):
        c.R(hx, hy, hw, 2, "maple", 4)
        c.HL(hx, hy, max(2, hw - 1), "maple", 5)
    for cx0, cy0, cw in ((15, 23, 5), (27, 24, 5), (19, 15, 4), (31, 25, 4)):
        c.HL(cx0, cy0, cw, "maple", 0)
        c.HL(cx0 + 1, cy0 + 1, cw - 1, "red", 0)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 9 & 10. oz-w05-tree-dark-bamboo (-v2, -v3) — 48x64
# ═══════════════════════════════════════════════════════════════════════════


def paint_bamboo_culm(
    c: MaterialCanvas,
    x0: int,
    y_top: int,
    y_bot: int,
    w: int,
    *,
    bend: int,
    tones: tuple[int, int, int],
    step: int = 7,
    off: int = 2,
) -> None:
    """Chunky 3-4px 3/4 dark-jade bamboo culm with lit left, shaded right & node rings."""
    t_shd, t_mid, t_lit = tones
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        u = (y - y_top) / float(span)
        bx = x0 + int(round(bend * (1.0 - u) * (1.0 - u)))
        is_node = ((y - off) % step) == 0 and y_top + 2 < y < y_bot - 1
        is_under = ((y - off) % step) == 1 and y_top + 2 < y < y_bot - 1
        for dx in range(w):
            if dx == 0:
                t = min(6, t_lit + (1 if is_node else 0))
            elif dx == w - 1:
                t = max(0, t_shd - (1 if is_under else 0))
            else:
                t = min(6, t_mid + 1) if is_node else max(0, t_mid - 1) if is_under else t_mid
            c.P(bx + dx, y, "foliage", t)
        if is_node:
            c.P(bx - 1, y, "midori", min(7, t_lit + 1))


def paint_bamboo_tuft(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    tones: tuple[int, int, int, int],
    seed: int,
) -> None:
    """Layered drooping bamboo leaf cluster with chunky 2px lance blades."""
    paint_lobe(c, cx, cy, rx, ry, "foliage", tones=tones, seed=seed, accent=("midori", tones[3] + 1))
    for bx, by, dx_step in ((-rx + 2, 1, -1), (-rx // 2, 2, -1), (0, 2, 0), (rx // 2, 2, 1), (rx - 2, 1, 1)):
        px, py = cx + bx, cy + int(ry * 0.65) + by
        tone = tones[2] if bx < 0 else tones[1]
        for k in range(3):
            c.R(px + dx_step * k, py + k, 2, 2, "foliage", tone if k < 2 else tones[0])


def build_dark_bamboo_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-dark-bamboo-v2 (48x64): Left-arching culms + right mossy boulder & twin cut left stubs."""
    c = MaterialCanvas(48, 64, ramps)
    paint_ground_shadow(c, 24.0, 59.5, 16.0, 2.8)

    for y in range(54, 60):
        half = 12 + (y - 54)
        for x in range(max(7, 24 - half), min(41, 24 + half)):
            c.P(x, y, "soil", 2 if x < 24 and y < 57 else 1 if y < 59 else 0)

    # Back culms
    paint_bamboo_culm(c, 18, 15, 56, 3, bend=-3, tones=(0, 1, 2), step=7, off=2)
    paint_bamboo_culm(c, 25, 12, 57, 3, bend=-1, tones=(0, 1, 2), step=8, off=4)
    paint_bamboo_culm(c, 33, 17, 56, 3, bend=2, tones=(0, 1, 2), step=7, off=1)
    paint_bamboo_tuft(c, 15, 19, 8, 5, (0, 0, 1, 2), seed=14)
    paint_bamboo_tuft(c, 34, 20, 8, 5, (0, 0, 1, 2), seed=19)

    # Twin hollow cut bamboo stubs on LEFT + main front culms
    paint_bamboo_culm(c, 9, 46, 58, 4, bend=0, tones=(1, 2, 4), step=6, off=1)
    c.R(9, 45, 4, 2, "straw", 4)
    c.R(10, 45, 2, 1, "ink", 0)
    paint_bamboo_culm(c, 14, 50, 58, 3, bend=0, tones=(0, 2, 3), step=5, off=2)
    c.R(14, 49, 3, 2, "straw", 3)
    c.P(15, 49, "ink", 0)

    paint_bamboo_culm(c, 16, 20, 58, 3, bend=-4, tones=(1, 2, 4), step=7, off=3)
    paint_bamboo_culm(c, 22, 10, 58, 4, bend=-2, tones=(1, 3, 4), step=7, off=5)
    paint_bamboo_culm(c, 28, 13, 58, 4, bend=1, tones=(0, 2, 4), step=8, off=2)
    paint_bamboo_culm(c, 35, 22, 55, 3, bend=3, tones=(0, 2, 3), step=7, off=0)

    # 3/4 mossy boulder shifted to RIGHT base
    paint_boulder_34(c, 28, 50, 11, 9)
    c.R(23, 55, 5, 3, "moss", 2)
    c.R(24, 55, 3, 2, "moss", 3)

    # Layered bamboo tufts (left-heavy arching crown)
    paint_bamboo_tuft(c, 10, 24, 7, 5, (0, 1, 3, 4), seed=42)
    paint_bamboo_tuft(c, 38, 25, 7, 5, (0, 1, 2, 3), seed=46)
    paint_bamboo_tuft(c, 14, 13, 8, 5, (0, 1, 3, 4), seed=52)
    paint_bamboo_tuft(c, 31, 14, 8, 5, (0, 1, 2, 4), seed=57)
    paint_bamboo_tuft(c, 21, 8, 9, 5, (0, 1, 3, 5), seed=63)

    for hx, hy, hw in ((15, 5, 4), (19, 4, 4), (9, 10, 4), (6, 21, 3), (27, 11, 3)):
        c.HL(hx, hy, hw, "foliage", 5)
        c.HL(hx + 1, hy + 1, max(2, hw - 1), "midori", 5)
    return c


def build_dark_bamboo_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-dark-bamboo-v3 (48x64): Split twin-clump bamboo stand + center stone & bamboo shoot."""
    c = MaterialCanvas(48, 64, ramps)
    paint_ground_shadow(c, 24.0, 59.5, 16.5, 2.8)

    for y in range(54, 60):
        half = 13 + (y - 54)
        for x in range(max(6, 24 - half), min(42, 24 + half)):
            c.P(x, y, "soil", 2 if x < 24 and y < 57 else 1 if y < 59 else 0)

    # Split twin-clump culms leaving a shadowy central gap between x=21..26
    paint_bamboo_culm(c, 14, 14, 57, 3, bend=-2, tones=(0, 1, 2), step=7, off=1)
    paint_bamboo_culm(c, 30, 14, 57, 3, bend=2, tones=(0, 1, 2), step=8, off=3)
    paint_bamboo_tuft(c, 24, 18, 9, 5, (0, 0, 1, 2), seed=74)

    # Left clump (3 culms)
    paint_bamboo_culm(c, 11, 22, 58, 3, bend=-3, tones=(1, 2, 4), step=7, off=2)
    paint_bamboo_culm(c, 17, 11, 58, 4, bend=-2, tones=(1, 3, 4), step=7, off=4)
    # Right clump (3 culms)
    paint_bamboo_culm(c, 27, 12, 58, 4, bend=2, tones=(0, 2, 4), step=8, off=2)
    paint_bamboo_culm(c, 33, 20, 58, 3, bend=3, tones=(0, 2, 3), step=7, off=5)

    # Center mossy stone bridging gap + chunky tapered bamboo shoot on right (죽순)
    paint_boulder_34(c, 18, 51, 10, 8)
    # Bamboo shoot (x=36..39, y=50..58)
    c.R(36, 54, 4, 4, "straw", 3)
    c.R(36, 51, 3, 3, "straw", 4)
    c.R(37, 49, 2, 2, "midori", 4)
    c.VL(36, 51, 7, "straw", 5)
    c.VL(39, 54, 4, "darkwood", 1)

    # Twin-crowned arching bamboo leaf canopy
    paint_bamboo_tuft(c, 9, 27, 7, 5, (0, 1, 3, 4), seed=82)
    paint_bamboo_tuft(c, 39, 26, 7, 5, (0, 1, 2, 3), seed=86)
    paint_bamboo_tuft(c, 14, 12, 8, 5, (0, 1, 3, 5), seed=92)
    paint_bamboo_tuft(c, 33, 12, 8, 5, (0, 1, 2, 4), seed=97)
    paint_bamboo_tuft(c, 24, 9, 9, 5, (0, 1, 3, 5), seed=103)

    for hx, hy, hw in ((10, 9, 4), (19, 5, 4), (24, 5, 3), (29, 9, 4), (5, 24, 3)):
        c.HL(hx, hy, hw, "foliage", 5)
        c.HL(hx + 1, hy + 1, max(2, hw - 1), "midori", 5)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 11 & 12. oz-w05-tree-fog-birch (-v2, -v3) — 32x64
# ═══════════════════════════════════════════════════════════════════════════


def sculpt_birch_lobe(
    c: MaterialCanvas,
    clumps: list[tuple[float, float, float]],
    *,
    cx0: float,
    cy0: float,
    rx0: float,
    ry0: float,
    base_tone: int,
    max_tone: int,
    seed: int,
    sunlit_crown: bool,
) -> None:
    """Multi-tuft 3D muted grey-green birch leaf lobe with notched crevices & open top-left sel-out."""
    mask: set[tuple[int, int]] = set()
    for bx, by, br in clumps:
        ri = int(math.ceil(br)) + 1
        for py in range(int(by) - ri, int(by) + ri + 1):
            for px in range(int(bx) - ri, int(bx) + ri + 1):
                if not (0 <= px < c.w and 0 <= py < c.h):
                    continue
                scallop = ((h32(px // 3, py // 2, seed + 19) % 5) - 2) * 0.05
                eff_r = max(1.3, br * (1.0 + scallop))
                if ((px + 0.5 - bx) / eff_r) ** 2 + ((py + 0.5 - by) / eff_r) ** 2 <= 1.0:
                    mask.add((px, py))

    for x, y in mask:
        if (y + 0.5 - cy0) / max(1.0, ry0) < 0.12:
            continue
        depth = 2 if ((x // 3 + seed) % 2 == 0) else 1
        for oy in range(1, depth + 1):
            ty = y + oy
            if (x, ty) not in mask and c.on(x, ty):
                prev = c.get(x, ty)
                if prev is not None and prev[0] in ("moss", "foliage"):
                    c.P(x, ty, "foliage", 0 if oy == 1 else min(prev[1], 1))
                elif prev is not None and oy == 1:
                    c.shift(x, ty, -2)

    for x, y in mask:
        nx = (x + 0.5 - cx0) / max(1.0, rx0)
        ny = (y + 0.5 - cy0) / max(1.0, ry0)
        nz = math.sqrt(max(0.0, 1.05 - min(1.05, nx * nx + ny * ny)))
        pad = (rnd((x + ((y // 2) % 2)) // 3, y // 2, seed) - 0.48) * 0.48
        lit = (-nx * 0.64 - ny * 0.77) * 0.80 + nz * 0.42 + pad
        dt = 2 if lit > 0.72 else 1 if lit > 0.34 else 0 if lit > -0.06 else -1 if lit > -0.44 else -2
        t = max(0, min(max_tone, base_tone + dt))
        c.P(x, y, "foliage" if t == 0 else "moss", 1 if t == 0 else t)

    if sunlit_crown:
        hx, hy = int(round(cx0 - rx0 * 0.28)), int(round(cy0 - ry0 * 0.32))
        for ox, oy, pw, ph, tn in ((-2, -1, 3, 2, 5), (1, -2, 3, 2, 4), (-3, 1, 2, 2, 4)):
            for dy in range(ph):
                for dx in range(pw):
                    if (hx + ox + dx, hy + oy + dy) in mask:
                        c.P(hx + ox + dx, hy + oy + dy, "moss", tn)

    for x, y in mask:
        up_out, dn_out = (x, y - 1) not in mask, (x, y + 1) not in mask
        lf_out, rt_out = (x - 1, y) not in mask, (x + 1, y) not in mask
        if not (up_out or dn_out or lf_out or rt_out):
            continue
        nx, ny = (x + 0.5 - cx0) / max(1.0, rx0), (y + 0.5 - cy0) / max(1.0, ry0)
        cur = c.get(x, y)
        if cur is None:
            continue
        if dn_out and ny > 0.20:
            c.P(x, y, "foliage", 0 if nx > -0.15 else 1)
        elif rt_out and nx > 0.24 and ny > -0.22:
            c.P(x, y, "foliage" if ny > 0.15 else "moss", 1)
        elif up_out and nx < 0.30:
            c.P(x, y, cur[0], max(3 if sunlit_crown else 2, cur[1]))
        elif lf_out and ny < 0.22:
            c.P(x, y, cur[0], max(2, cur[1]))
        else:
            c.P(x, y, "moss", min(cur[1], 2))


def draw_small_stone_34(c: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int) -> None:
    """Chunky 3/4 mossy base stone with clear top plane."""
    for dy in range(top_h):
        inset = 1 if (dy == 0 and w >= 5) else 0
        for dx in range(inset, w - inset):
            c.P(x + dx, y + dy, "stone", 3 if dy == 0 else (5 if dx < w * 0.6 else 4))
    c.R(x + 1, y + 1, max(2, w // 2), max(1, top_h - 1), "moss", 3)
    c.P(x + 1, y + 1, "moss", 4)
    for dy in range(front_h):
        for dx in range(w):
            t = 0 if (dy == front_h - 1 or dx == w - 1) else (2 if dx < w // 2 else 1)
            c.P(x + dx, y + top_h + dy, "stone", t)


def build_fog_birch_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-fog-birch-v2 (32x64): S-leaning pale birch trunk + lower-right branch & right base stone."""
    c = MaterialCanvas(32, 64, ramps)
    sculpt_birch_lobe(
        c, [(15, 18, 6.2), (11, 22, 5.4), (20, 22, 5.4), (16, 27, 5.0)],
        cx0=15.5, cy0=21.5, rx0=9.0, ry0=8.5, base_tone=1, max_tone=3, seed=19, sunlit_crown=False,
    )

    sculpt_limb(c, [(14, 53, 2.3), (9, 57, 1.9), (6, 59, 1.5)], lit_mat="cream", shd_mat="stone", lit_tones=(4, 3, 2), shd_tones=(1, 0), max_y=59, seed=111)
    sculpt_limb(c, [(19, 53, 2.3), (23, 57, 1.9), (25, 59, 1.5)], lit_mat="kinari", shd_mat="kuro", lit_tones=(3, 2, 1), shd_tones=(2, 1), max_y=59, seed=117)
    trunk_px = sculpt_limb(
        c, [(17.5, 58, 3.8), (15.0, 50, 3.4), (13.2, 42, 3.0), (14.8, 34, 2.7), (16.5, 27, 2.3)],
        lit_mat="cream", shd_mat="stone", lit_tones=(6, 5, 3), shd_tones=(2, 1), max_y=59, seed=121,
    )
    # Distinct lower-right secondary pale arm + upper-left fork
    sculpt_limb(c, [(14.5, 39, 1.9), (20.5, 35, 1.6), (24.0, 33, 1.3)], lit_mat="kinari", shd_mat="stone", lit_tones=(4, 3, 2), shd_tones=(2, 1), seed=123)
    sculpt_limb(c, [(15.2, 31, 1.9), (10.0, 26, 1.5), (7.5, 23, 1.3)], lit_mat="cream", shd_mat="stone", lit_tones=(4, 3, 2), shd_tones=(2, 1), seed=127)

    for (px, py), (dx, _dy) in trunk_px.items():
        if py <= 31:
            c.P(px, py, "stone", 1 if dx > 0 else 2)
        elif py >= 54 and (py + (0 if dx > 0 else 2)) >= 56:
            c.P(px, py, "kuro", 1 if dx > 0.1 else 2)

    # Almond eye-scars on S-curved stem
    for sx, sy, sw in ((12, 35, 4), (11, 43, 4), (14, 50, 5)):
        c.HL(sx, sy, sw, "kuro", 2)
        c.R(sx + 1, sy, max(2, sw - 2), 2, "kuro", 0)
        c.HL(sx + 1, sy - 1, max(2, sw - 2), "cream", 6)

    draw_small_stone_34(c, 20, 56, 6, 2, 2)
    sculpt_limb(c, [(16.5, 55, 2.1), (15.5, 59, 1.5)], lit_mat="kinari", shd_mat="kuro", lit_tones=(4, 3, 2), shd_tones=(2, 1), max_y=59, seed=133)

    for clumps, cx0, cy0, rx0, ry0, bt, mx, sd, cr in (
        ([(22, 32, 3.6), (26, 33, 3.2), (24, 35, 2.8)], 24.0, 33.2, 5.5, 4.4, 2, 4, 141, False),
        ([(6, 26, 3.8), (10, 25, 4.2), (8, 29, 3.2)], 8.2, 26.5, 6.0, 4.8, 3, 5, 147, True),
        ([(20, 21, 4.8), (25, 23, 4.2), (23, 18, 3.8)], 22.5, 21.0, 6.8, 5.5, 2, 4, 151, False),
        ([(7, 17, 4.8), (12, 16, 5.0), (9, 20, 4.0)], 9.5, 17.8, 7.0, 5.6, 3, 5, 157, True),
        ([(14, 23, 4.5), (18, 24, 4.2)], 16.0, 23.5, 6.2, 4.6, 3, 5, 163, False),
        ([(14, 10, 5.2), (19, 10, 5.0), (17, 6, 4.4), (11, 11, 3.8), (22, 12, 3.6)], 16.8, 9.8, 8.6, 6.2, 4, 5, 167, True),
    ):
        sculpt_birch_lobe(c, clumps, cx0=cx0, cy0=cy0, rx0=rx0, ry0=ry0, base_tone=bt, max_tone=mx, seed=sd, sunlit_crown=cr)

    c.foot_shadow(5, 60, 22, h=2, mat="ink", t=0)
    return c


def build_fog_birch_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-fog-birch-v3 (32x64): Twin-stemmed ghostly fog birch rising from shared dark collar."""
    c = MaterialCanvas(32, 64, ramps)
    sculpt_birch_lobe(
        c, [(16, 18, 6.4), (11, 22, 5.4), (21, 23, 5.4), (16, 26, 5.0)],
        cx0=16.0, cy0=21.5, rx0=9.4, ry0=8.5, base_tone=1, max_tone=3, seed=29, sunlit_crown=False,
    )

    # Shared dark fissured base splitting into two slender pale birch trunks
    sculpt_limb(c, [(13, 54, 2.3), (8, 58, 1.8), (6, 59, 1.4)], lit_mat="cream", shd_mat="stone", lit_tones=(4, 3, 2), shd_tones=(1, 0), max_y=59, seed=211)
    sculpt_limb(c, [(19, 54, 2.3), (24, 58, 1.8), (26, 59, 1.4)], lit_mat="kinari", shd_mat="kuro", lit_tones=(3, 2, 1), shd_tones=(2, 1), max_y=59, seed=213)
    # Right secondary birch stem (drawn first so slightly behind left primary stem at base)
    right_px = sculpt_limb(
        c, [(17.5, 57, 2.8), (19.5, 49, 2.4), (21.2, 40, 2.1), (22.0, 31, 1.8)],
        lit_mat="kinari", shd_mat="stone", lit_tones=(5, 4, 2), shd_tones=(2, 1), max_y=59, seed=223,
    )
    # Left primary birch stem
    left_px = sculpt_limb(
        c, [(14.8, 58, 3.3), (13.2, 49, 2.9), (11.8, 40, 2.6), (12.2, 30, 2.2)],
        lit_mat="cream", shd_mat="stone", lit_tones=(6, 5, 3), shd_tones=(2, 1), max_y=59, seed=227,
    )
    for px_map in (right_px, left_px):
        for (px, py), (dx, _dy) in px_map.items():
            if py <= 31:
                c.P(px, py, "stone", 1 if dx > 0 else 2)
            elif py >= 54:
                c.P(px, py, "kuro", 1 if dx > 0.05 else 2)

    # Eye-scars on both pale stems
    for sx, sy, sw in ((10, 37, 4), (11, 46, 4), (19, 39, 3), (18, 48, 3)):
        c.HL(sx, sy, sw, "kuro", 2)
        c.R(sx + 1, sy, max(2, sw - 2), 2, "kuro", 0)
        c.HL(sx + 1, sy - 1, max(2, sw - 2), "cream", 6)

    draw_small_stone_34(c, 5, 55, 6, 2, 3)

    # 6 airy leaf clusters bridging both stems
    for clumps, cx0, cy0, rx0, ry0, bt, mx, sd, cr in (
        ([(6, 28, 3.8), (10, 27, 4.2), (8, 31, 3.2)], 8.2, 28.5, 6.0, 4.8, 3, 5, 233, True),
        ([(21, 29, 4.2), (25, 30, 3.6), (23, 33, 3.0)], 23.0, 30.5, 6.0, 4.8, 2, 4, 239, False),
        ([(20, 19, 4.8), (25, 21, 4.2), (23, 16, 3.8)], 22.5, 19.0, 6.8, 5.6, 2, 4, 241, False),
        ([(14, 23, 4.6), (18, 24, 4.4)], 16.0, 23.5, 6.2, 4.6, 3, 5, 251, False),
        ([(7, 18, 4.8), (12, 16, 5.2), (9, 21, 4.0)], 9.5, 18.2, 7.0, 5.8, 3, 5, 257, True),
        ([(12, 9, 5.2), (17, 10, 5.0), (14, 6, 4.4), (9, 11, 3.8), (21, 11, 3.8)], 15.0, 9.5, 8.8, 6.2, 4, 5, 263, True),
    ):
        sculpt_birch_lobe(c, clumps, cx0=cx0, cy0=cy0, rx0=rx0, ry0=ry0, base_tone=bt, max_tone=mx, seed=sd, sunlit_crown=cr)

    c.foot_shadow(5, 60, 22, h=2, mat="ink", t=0)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# Registry & Mandatory `fitsWhereBaseFits` Cell-Mask Enforcement
# ═══════════════════════════════════════════════════════════════════════════


BUILDERS = {
    "oz-w05-tree-talisman-sacred-v2": build_talisman_sacred_v2,
    "oz-w05-tree-talisman-sacred-v3": build_talisman_sacred_v3,
    "oz-w05-tree-weeping-pagoda-v2": build_weeping_pagoda_v2,
    "oz-w05-tree-weeping-pagoda-v3": build_weeping_pagoda_v3,
    "oz-w05-tree-twisted-blackpine-v2": build_twisted_blackpine_v2,
    "oz-w05-tree-twisted-blackpine-v3": build_twisted_blackpine_v3,
    "oz-w05-tree-blood-maple-v2": build_blood_maple_v2,
    "oz-w05-tree-blood-maple-v3": build_blood_maple_v3,
    "oz-w05-tree-dark-bamboo-v2": build_dark_bamboo_v2,
    "oz-w05-tree-dark-bamboo-v3": build_dark_bamboo_v3,
    "oz-w05-tree-fog-birch-v2": build_fog_birch_v2,
    "oz-w05-tree-fog-birch-v3": build_fog_birch_v3,
}


def apply_base_cell_mask_and_save(
    canvas: MaterialCanvas,
    base_png: Path,
    out_png: Path,
    prev_sibling: np.ndarray | None,
) -> np.ndarray:
    """Clear any 16x16 cell where basePng has alpha.max() == 0, save, and assert distinctness."""
    base_arr = np.array(Image.open(base_png).convert("RGBA"))
    bh, bw, _ = base_arr.shape
    assert (bw, bh) == (canvas.w, canvas.h), f"Size mismatch: {(canvas.w, canvas.h)} vs {(bw, bh)}"

    for ry in range(bh // 16):
        for rx in range(bw // 16):
            cell_alpha = base_arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, 3]
            if int(cell_alpha.max()) == 0:
                for py in range(ry * 16, (ry + 1) * 16):
                    for px in range(rx * 16, (rx + 1) * 16):
                        canvas.P(px, py, None)

    canvas.save(out_png)
    var_arr = np.array(Image.open(out_png).convert("RGBA"))

    # Verify fitsWhereBaseFits cell mask & non-mirror / distinct sibling laws
    for ry in range(bh // 16):
        for rx in range(bw // 16):
            if int(base_arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, 3].max()) == 0:
                assert int(var_arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, 3].max()) == 0
    assert not np.array_equal(var_arr, base_arr), f"{out_png.name} equals basePng!"
    assert not np.array_equal(var_arr, base_arr[:, ::-1, :]), f"{out_png.name} is mirrored basePng!"
    if prev_sibling is not None:
        assert not np.array_equal(var_arr, prev_sibling), f"{out_png.name} equals sibling v2!"
        assert not np.array_equal(var_arr, prev_sibling[:, ::-1, :]), f"{out_png.name} is mirrored v2!"
    return var_arr


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    catalog = json.loads((CATEGORY_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = catalog["batches"]["oz05_v01"]["items"]

    by_base: dict[str, np.ndarray] = {}
    for item in items:
        sid = item["id"]
        base_rel = item["basePng"]
        base_png = CATEGORY_DIR / base_rel
        out_png = OUT_DIR / f"{sid}.png"
        canvas = BUILDERS[sid](ramps)
        var_arr = apply_base_cell_mask_and_save(canvas, base_png, out_png, by_base.get(base_rel))
        by_base[base_rel] = var_arr
        print(f"Wrote {out_png} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
