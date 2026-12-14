#!/usr/bin/env python3
"""Sculptural 3/4 OPRN v5 + Derek Yu v3.1 Pixel-Art Craft Toolkit for sf05.

Adapted cleanly to `hunter-gate.json` material ramps for `sf_station`
`sf05_orbital_biodome_xeno_hydro_forest_ecosystem`:
  - White-titanium & brushed-platinum 3/4 orbital aero-pod rings and beveled planters
  - Pressurized 3/4 cylindrical glass bio-columns with elliptical caps & side struts
  - Faceted 3/4 sapphire/cyan/amethyst xeno-crystal spires with lit left/top planes
  - Tapered normal-shaded silver-birch, dark-xeno, and spiral-ribbed trunks & conduits
  - Multi-clump Keyaki 5-7 shade oxygen foliage, xeno-coral, palm fronds & spore pods
  - Exact 16x16 occupied cell-mask enforcement & non-mirror sibling variant checks
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster


def tuft(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Stamp a stepped 2-5px pixel cluster with clipped corners on >=4x3 blocks."""
    w, h = max(2, int(w)), max(2, int(h))
    rmax = c.ramp_len(mat) - 1
    tone = max(0, min(rmax, int(t)))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            c.P(x + dx, y + dy, mat, tone)


def pad_ell(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str,
    tones: Sequence[int],
    *,
    seed: int = 1,
    rim_dark: bool = True,
) -> None:
    """Sculpt a 3/4 horizontal ellipse pad (turf mound, regolith tray, puddle, basin rim, petal drift)."""
    x0, x1 = max(0, int(cx - rx - 1)), min(c.w - 1, int(cx + rx + 1))
    y0, y1 = max(0, int(cy - ry - 1)), min(c.h - 1, int(cy + ry + 1))
    pts: dict[tuple[int, int], tuple[float, float, float]] = {}
    for py in range(y0, y1 + 1):
        for px in range(x0, x1 + 1):
            dx = (px + 0.5 - cx) / max(0.5, rx)
            dy = (py + 0.5 - cy) / max(0.5, ry)
            ang = math.atan2(dy, dx)
            mod = 1.0 + 0.07 * math.sin(3 * ang + seed) + 0.04 * math.cos(5 * ang - seed)
            d = (dx * dx + dy * dy) / (mod * mod)
            if d <= 1.0:
                pts[(px, py)] = (dx, dy, d)
    nt = len(tones)
    rmax = c.ramp_len(mat) - 1
    for (px, py), (dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d))
        lit = -0.52 * dx - 0.72 * dy + 0.35 * nz
        jit = ((h32(px // 3, py // 2, seed + 11) % 3) - 1) * 0.15
        v = lit + jit
        is_edge = any((px + ox, py + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge and rim_dark and (dx + dy > 0.15 or dy > 0.42):
            c.P(px, py, mat, min(rmax, tones[0]))
        else:
            idx = int(round((v + 0.75) / 1.55 * (nt - 1)))
            idx = max(0 if rim_dark else 1, min(nt - 1, idx))
            c.P(px, py, mat, min(rmax, tones[idx]))


def limb(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float]],
    w0: float,
    w1: float,
    mat: str,
    tones: tuple[int, int, int, int] = (1, 2, 4, 5),
    *,
    bark_seed: int = 3,
    spiral: bool = False,
    lenticels: bool = False,
) -> dict[tuple[int, int], tuple[float, float]]:
    """Sculpt a tapered 3D cylindrical trunk, silver birch stem, spiral palm trunk, root, or conduit."""
    if len(pts) < 2:
        return {}
    total_steps = sum(
        max(1, int(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) * 3))
        for i in range(len(pts) - 1)
    )
    step_idx = 0
    stamped: dict[tuple[int, int], float] = {}
    normals: dict[tuple[int, int], tuple[float, float]] = {}
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        seg_n = max(1, int(math.hypot(x1 - x0, y1 - y0) * 3))
        for k in range(seg_n + 1):
            t_seg = k / seg_n
            t_all = min(1.0, (step_idx + k) / max(1, total_steps))
            cx = x0 + (x1 - x0) * t_seg
            cy = y0 + (y1 - y0) * t_seg
            rad = max(1.1, (w0 + (w1 - w0) * t_all) * 0.5)
            rc = int(math.ceil(rad + 0.6))
            for py in range(int(cy) - rc, int(cy) + rc + 1):
                for px in range(int(cx) - rc, int(cx) + rc + 1):
                    if not (0 <= px < c.w and 0 <= py < c.h):
                        continue
                    dx = px + 0.5 - cx
                    dy = py + 0.5 - cy
                    dist = math.hypot(dx, dy)
                    if dist <= rad and dist < stamped.get((px, py), 999.0):
                        stamped[(px, py)] = dist
                        normals[(px, py)] = (dx / max(0.5, rad), dy / max(0.5, rad))
        step_idx += seg_n

    rmax = c.ramp_len(mat) - 1
    t0, t1, t2, t3 = [min(rmax, t) for t in tones]
    for (px, py), (nx, ny) in normals.items():
        lit = nx * (-0.68) + ny * (-0.52)
        if spiral:
            rib = ((px + py * 2 + bark_seed) % 5)
            furrow = -0.32 if rib == 0 else (0.18 if rib == 2 else 0.0)
        elif lenticels:
            # Horizontal dark birch bark lenticel notches (2px wide)
            furrow = -0.45 if ((py + bark_seed) % 5 == 0 and (px // 2 + py) % 2 == 0) else 0.08
        else:
            furrow = -0.16 if ((px // 2 + py // 3 + bark_seed) % 4 == 0) else (
                0.10 if ((px // 2 + py // 4 + bark_seed) % 5 == 1) else 0.0
            )
        v = lit + furrow
        is_rim = any((px + ox, py + oy) not in normals for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_rim and (nx + ny > 0.24):
            c.P(px, py, mat, t0)
        elif v > 0.34:
            c.P(px, py, mat, t3)
        elif v > -0.06:
            c.P(px, py, mat, t2)
        elif v > -0.42:
            c.P(px, py, mat, t1)
        else:
            c.P(px, py, mat, t0)
    return normals


def canopy_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str | None = None,
    hi_mat: str | None = None,
    tones: tuple[int, int, int, int, int] = (1, 2, 3, 5, 6),
    hi_tone: int = 6,
    seed: int = 1,
) -> set[tuple[int, int]]:
    """Sculpt one multi-tufted 3D Keyaki canopy lobe with deep inter-lobe occlusion & top-left light."""
    s_mat = sec_mat or main_mat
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
            if 0 <= x < c.w and 0 <= cy + row < c.h:
                mask.add((x, cy + row))

    n_tabs = max(6, (rx + ry) // 2 + 1)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.08
        tx = int(round(cx + math.cos(ang) * (rx - 0.4)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.4)))
        tw, th = 3 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                px, py = tx - tw // 2 + dx, ty - th // 2 + dy
                if 0 <= px < c.w and 0 <= py < c.h:
                    mask.add((px, py))

    # Occlusion shadow cast onto lower underlying foliage/coral/crystal lobes
    crevice_set = {
        "foliage", "green", "moss", "midori", "lawn", "teal", "pink",
        "maple", "orange", "red", "aka", "brick", "coolwhite", "white", "blue", "navy", "glass",
    }
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in crevice_set:
                    c.P(qx, qy, g[0], min(g[1], tones[0]))

    t0, t1, t2, t3, t4 = tones
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.15
        lit = -0.54 * nx - 0.78 * ny + cj
        use_sec = (s_mat != main_mat) and (h32(bx, by, seed + 31) % 4 == 0)
        mat = s_mat if use_sec else main_mat
        rmax = c.ramp_len(mat) - 1
        is_edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge and (nx + ny >= 0.25 or ny >= 0.48):
            c.P(x, y, mat, min(rmax, t0))
        elif lit < -0.40 or ny > 0.56:
            c.P(x, y, mat, min(rmax, t1))
        elif lit < -0.05:
            c.P(x, y, mat, min(rmax, t2))
        elif lit < 0.36:
            c.P(x, y, mat, min(rmax, t3))
        else:
            if hi_mat is not None and lit > 0.58 and not is_edge:
                c.P(x, y, hi_mat, min(c.ramp_len(hi_mat) - 1, hi_tone))
            else:
                c.P(x, y, mat, min(rmax, t4))

    # Crisp 4x2 / 3x2 sunlit leaf-fan catchlights in upper-left quadrant
    for ox, oy, fw, fh, fmat, ft in (
        (-rx // 2, -ry // 2, 4, 2, hi_mat or main_mat, hi_tone if hi_mat else t4),
        (-2, -ry + 2, 3, 2, main_mat, t4),
        (2, -ry // 3, 3, 2, main_mat, t3),
    ):
        fx, fy = cx + ox, cy + oy
        rmax = c.ramp_len(fmat) - 1
        for dy in range(fh):
            for dx in range(fw):
                if (fx + dx, fy + dy) in mask and not (dx == fw - 1 and dy == fh - 1):
                    c.P(fx + dx, fy + dy, fmat, min(rmax, ft))
    return mask


def palm_frond_plate(
    c: MaterialCanvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    arch_dy: float,
    half_w: float,
    *,
    mat: str = "teal",
    hi_mat: str = "green",
    seed: int = 5,
) -> None:
    """Sculpt a broad 3/4 arching alien palm or xeno-fern frond plate (>=3-6px chunky width)."""
    rmax = c.ramp_len(mat) - 1
    hmax = c.ramp_len(hi_mat) - 1
    steps = max(8, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
    pts: dict[tuple[int, int], tuple[float, float]] = {}
    for k in range(steps + 1):
        t = k / steps
        # Quadratic bezier arch
        mx = (x0 + x1) * 0.5
        my = (y0 + y1) * 0.5 - arch_dy
        cx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t ** 2 * x1
        cy = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t ** 2 * y1
        # Width swells in middle, tapers cleanly to >=1.2px at tip
        rad = max(1.15, half_w * math.sin(max(0.18, min(0.92, t)) * math.pi))
        rc = int(math.ceil(rad + 0.5))
        for py in range(int(cy) - rc, int(cy) + rc + 1):
            for px in range(int(cx) - rc, int(cx) + rc + 1):
                if 0 <= px < c.w and 0 <= py < c.h:
                    d = math.hypot(px + 0.5 - cx, py + 0.5 - cy)
                    if d <= rad:
                        prev = pts.get((px, py))
                        if prev is None or d < prev[0]:
                            pts[(px, py)] = (d / max(0.5, rad), t)
    for (px, py), (nd, t) in pts.items():
        is_edge = any((px + ox, py + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if nd < 0.34 and t < 0.85:
            # Bright central midrib
            c.P(px, py, hi_mat, min(hmax, hmax - (1 if t > 0.6 else 0)))
        elif is_edge and (py > y0 + 1 or px > (x0 + x1) * 0.55):
            c.P(px, py, mat, min(rmax, 1))
        else:
            lit = 4 if (px + py + seed) % 3 != 0 else 3
            if py < min(y0, y1) + 2:
                lit = min(rmax, 5)
            c.P(px, py, mat, min(rmax, lit))


def crystal_spire(
    c: MaterialCanvas,
    bx: float,
    by: float,
    tx: float,
    ty: float,
    half_w: float,
    *,
    mat: str = "blue",
    hi_mat: str = "glass",
    core_mat: str = "teal",
) -> None:
    """Sculpt a faceted 3/4 prismatic crystal spire with bright left facet, dark right facet & 3/4 bevel tip."""
    rmax = c.ramp_len(mat) - 1
    hmax = c.ramp_len(hi_mat) - 1
    cmax = c.ramp_len(core_mat) - 1
    dx_axis = tx - bx
    dy_axis = ty - by
    length = max(2.0, math.hypot(dx_axis, dy_axis))
    ux, uy = dx_axis / length, dy_axis / length
    # Perpendicular normal (pointing right-down for left/right facet split)
    px_n, py_n = -uy, ux
    if px_n < 0:
        px_n, py_n = -px_n, -py_n

    x_min = max(0, int(min(bx, tx) - half_w - 2))
    x_max = min(c.w - 1, int(max(bx, tx) + half_w + 2))
    y_min = max(0, int(min(by, ty) - half_w - 2))
    y_max = min(c.h - 1, int(max(by, ty) + half_w + 2))

    pts: dict[tuple[int, int], tuple[float, float]] = {}
    for py in range(y_min, y_max + 1):
        for px in range(x_min, x_max + 1):
            vx, vy = px + 0.5 - bx, py + 0.5 - by
            along = vx * ux + vy * uy
            across = vx * px_n + vy * py_n
            if -1.2 <= along <= length + 0.5:
                t = max(0.0, min(1.0, along / length))
                # Prismatic shaft up to t=0.76, then chunky 3/4 beveled pyramidal tip (>=1.6px half-width near apex)
                w_here = half_w * (1.0 - 0.12 * (t / 0.76)) if t <= 0.76 else max(1.35, half_w * 0.88 * (1.0 - (t - 0.76) / 0.28))
                if abs(across) <= w_here:
                    pts[(px, py)] = (t, across / max(0.6, w_here))

    for (px, py), (t, side) in pts.items():
        is_edge = any((px + ox, py + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge and side > 0.25:
            c.P(px, py, mat, 0 if rmax <= 5 else 1)
        elif t > 0.74 and side <= 0.15:
            # 3/4 top bevel cap facet catching direct overhead light
            c.P(px, py, hi_mat, hmax)
        elif side < -0.22:
            # Sunlit left crystal facet
            c.P(px, py, hi_mat if side < -0.55 and not is_edge else mat, (hmax - 1) if side < -0.55 and not is_edge else min(rmax, rmax))
        elif abs(side) <= 0.22:
            # Translucent glowing inner crystal core plane
            c.P(px, py, core_mat if 0.18 < t < 0.68 else mat, min(cmax, cmax - 1) if 0.18 < t < 0.68 else min(rmax, rmax - 1))
        else:
            # Shaded right crystal facet
            c.P(px, py, mat, max(1, rmax - 3))


def weeping_strands(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    drop_h: int,
    *,
    mat: str = "teal",
    tip_mat: str = "glass",
    count: int = 11,
    seed: int = 7,
) -> None:
    """Sculpt 2px chunky hanging bioluminescent xeno-willow curtains with glowing tips."""
    rmax = c.ramp_len(mat) - 1
    tmax = c.ramp_len(tip_mat) - 1
    for i in range(count):
        frac = i / max(1, count - 1)
        sx = int(round(cx - rx + frac * (2 * rx)))
        arch_y = cy + int(round(abs(frac - 0.5) * 5))
        slen = drop_h - int(abs(frac - 0.45) * 6) + (h32(i, 2, seed) % 5 - 2)
        lit_bias = 1 if frac < 0.48 else 0
        for dy in range(max(5, slen)):
            py = arch_y + dy
            sway = 1 if (dy > slen // 2 and (i + seed) % 2 == 0) else 0
            px = sx + sway
            if dy >= slen - 3:
                c.P(px, py, tip_mat, tmax)
                c.P(px + 1, py, tip_mat, max(2, tmax - 1))
            else:
                t_l = min(rmax, (4 if dy < slen // 2 else 3) + lit_bias)
                t_r = max(1, t_l - 2)
                c.P(px, py, mat, t_l)
                c.P(px + 1, py, mat, t_r)


def orbital_rect_planter(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    body_mat: str = "white",
    rim_mat: str = "coolwhite",
    trim_mat: str = "steel",
    soil_mat: str = "moss",
    led_mat: str = "teal",
    seed: int = 5,
) -> None:
    """Sculpt a beveled 3/4 white-titanium orbital bio-planter with visible top deck & cyan LED strip."""
    top_h = max(4, top_h)
    bmax = c.ramp_len(body_mat) - 1
    rmax = c.ramp_len(rim_mat) - 1
    tmax = c.ramp_len(trim_mat) - 1
    c.box3(x, y, w, top_h, front_h, body_mat, tt=min(bmax - 1, 5), ft=max(2, bmax - 3), seed=seed)
    # Crisp 3/4 top bevel & dark inner coaming seam
    c.HL(x + 1, y, w - 2, trim_mat, min(tmax, 3))
    c.HL(x, y + top_h - 1, w, rim_mat, rmax)
    if w >= 8 and top_h >= 4:
        c.F(
            x + 2,
            y + 1,
            w - 4,
            top_h - 2,
            lambda wx, wy, lx, ly: tex_cluster(wx, wy, soil_mat, 2, s=seed + 3, scale=2),
        )
    # Recessed brushed-steel trim band + glowing cyan/amber telemetry LED strip
    if front_h >= 4 and w >= 8:
        ny = y + top_h + front_h // 2
        lmax = c.ramp_len(led_mat) - 1
        c.HL(x + 1, y + top_h + front_h - 1, w - 2, trim_mat, 2)
        c.HL(x + 2, ny, w - 4, led_mat, lmax)
        if front_h >= 6:
            c.HL(x + 3, ny + 1, w - 6, led_mat, max(2, lmax - 2))
        c.R(x + 2, y + top_h + 1, 2, 2, trim_mat, min(tmax, 4))
        c.R(x + w - 4, y + top_h + 1, 2, 2, trim_mat, min(tmax, 2))


def orbital_pod_ring(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    body_h: int,
    *,
    body_mat: str = "white",
    trim_mat: str = "steel",
    led_mat: str = "teal",
    soil_mat: str = "moss",
    seed: int = 9,
) -> None:
    """Sculpt a 3/4 circular white-titanium aero-pod planter ring with >=6px visible top ellipse & LED collar."""
    ry = max(3, ry)
    bmax = c.ramp_len(body_mat) - 1
    c.cyl3(cx, cy, rx, ry, body_h, body_mat, top_t=min(bmax - 1, 5), seed=seed)
    # Dark steel inner collar rim + hydro-moss/regolith bed on visible 3/4 top ellipse
    if rx >= 5 and ry >= 3:
        pad_ell(c, cx, cy, max(2.2, rx - 2.0), max(1.6, ry - 1.0), trim_mat, (1, 2, 3), seed=seed + 2)
        pad_ell(c, cx, cy, max(1.8, rx - 3.0), max(1.3, ry - 1.5), soil_mat, (1, 2, 3, 4), seed=seed + 5)
    # Glowing LED telemetry ring mid-cylinder
    ry_mid = cy + max(2, body_h // 2)
    lmax = c.ramp_len(led_mat) - 1
    for dx in range(-rx + 1, rx):
        nx = dx / max(1.0, float(rx))
        dy = int(round(ry * 0.65 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        c.P(cx + dx, ry_mid + dy, led_mat, lmax if dx < rx // 2 else max(2, lmax - 1))
        if abs(dx) < rx - 2 and body_h >= 5:
            c.P(cx + dx, ry_mid + dy + 1, led_mat, max(1, lmax - 2))


def bio_glass_column(
    c: MaterialCanvas,
    cx: int,
    cy_top: int,
    rx: int,
    ry: int,
    body_h: int,
    *,
    glass_mat: str = "glass",
    cap_mat: str = "white",
    trim_mat: str = "steel",
    core_mat: str = "teal",
    seed: int = 15,
) -> None:
    """Sculpt a pressurized 3/4 cylindrical glass bio-column with internal glowing culture & titanium struts."""
    ry = max(3, ry)
    gmax = c.ramp_len(glass_mat) - 1
    cmax = c.ramp_len(core_mat) - 1
    # Outer pressurized glass cylinder
    c.cyl3(cx, cy_top, rx, ry, body_h, glass_mat, top_t=min(gmax, 5), seed=seed)
    # Internal bioluminescent algae/kelp core column visible through glass
    in_rx = max(2, rx - 3)
    for py in range(cy_top + ry + 1, cy_top + body_h + 1):
        wave = int(round(math.sin((py + seed) * 0.35) * 1.2))
        for dx in range(-in_rx, in_rx + 1):
            px = cx + dx + (wave if abs(dx) < in_rx else 0)
            if abs(px - cx) < rx - 1:
                tone = min(cmax, 4 if dx <= 0 else 2)
                if (py + dx) % 5 == 0 and dx <= 0:
                    tone = cmax
                c.P(px, py, core_mat, tone)
    # Crisp vertical 2px glass specular highlight streak on left front + titanium side struts
    c.VL(cx - rx + 2, cy_top + ry + 1, max(2, body_h - 1), glass_mat, gmax)
    if rx >= 6:
        c.VL(cx - rx + 3, cy_top + ry + 2, max(2, body_h - 3), glass_mat, max(3, gmax - 1))
    c.post(cx - rx, cy_top + 1, cy_top + body_h + 1, trim_mat, w=2, t=4)
    c.post(cx + rx - 1, cy_top + 1, cy_top + body_h + 1, trim_mat, w=2, t=3)
    # 3/4 white-titanium top pressure cap ellipse
    pad_ell(c, float(cx), float(cy_top), float(rx + 0.5), float(ry), cap_mat, (2, 4, 5, 6), seed=seed + 4)


def water_fill_ell(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    water_mat: str = "blue",
    hi_mat: str = "teal",
    seed: int = 13,
) -> None:
    """Fill a 3/4 water basin with deep top-wall shadow, rippling midtones, and sparkling wave crests."""
    wmax = c.ramp_len(water_mat) - 1
    hmax = c.ramp_len(hi_mat) - 1
    for py in range(max(0, int(cy - ry - 1)), min(c.h, int(cy + ry + 2))):
        for px in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
            dx = (px + 0.5 - cx) / max(0.5, rx)
            dy = (py + 0.5 - cy) / max(0.5, ry)
            d = dx * dx + dy * dy
            if d <= 1.0:
                if dy < -0.58:
                    c.P(px, py, water_mat, 1)  # inner rim drop-shadow
                elif ((px // 3 + py + seed) % 5 == 0) and d < 0.72:
                    c.P(px, py, hi_mat, hmax - 1)
                elif dy > 0.25:
                    c.P(px, py, water_mat, min(wmax, 4))
                else:
                    c.P(px, py, water_mat, 3 if (px // 2 + py) % 3 else 2)
    # Crisp 3x1 specular water highlights
    c.HL(int(cx - rx * 0.45), int(cy - ry * 0.15), 3, hi_mat, hmax)
    c.HL(int(cx + rx * 0.12), int(cy + ry * 0.25), 3, "glass", c.ramp_len("glass") - 1)


def cleanup_confetti(mc: MaterialCanvas, passes: int = 1) -> None:
    """Eliminate isolated 1px orphan noise while preserving >=2px clusters & crisp details."""
    for _ in range(passes):
        snap = [[mc.get(x, y) for x in range(mc.w)] for y in range(mc.h)]
        for y in range(mc.h):
            for x in range(mc.w):
                cur = snap[y][x]
                if cur is None:
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < mc.w and 0 <= y + dy < mc.h
                ]
                opaque_orth = [nb for nb in orth if nb is not None]
                if not opaque_orth:
                    mc.P(x, y, None)
                elif not any(nb == cur for nb in opaque_orth):
                    if cur[1] >= mc.ramp_len(cur[0]) - 1 and any(nb[0] == cur[0] for nb in opaque_orth):
                        continue
                    best = max(set(opaque_orth), key=opaque_orth.count)
                    mc.P(x, y, best[0], best[1])


def occ_mask_from_arr(arr: np.ndarray) -> np.ndarray:
    h, w, _ = arr.shape
    occ = np.zeros((h // 16, w // 16), dtype=bool)
    for ry in range(h // 16):
        for rx in range(w // 16):
            if arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, 3].max() > 0:
                occ[ry, rx] = True
    return occ


def enforce_exact_base_mask(
    var_canvas: MaterialCanvas,
    base_png_path: Path,
    item_id: str,
    *,
    fill_mat: str = "moss",
    fill_tone: int = 2,
) -> Image.Image:
    """Enforce 100% identical 16x16 occupied cell mask to basePng + non-mirror >=22% diff assertions."""
    base_arr = np.array(Image.open(base_png_path).convert("RGBA"), dtype=np.uint8)
    var_im = var_canvas.to_image()
    var_arr = np.array(var_im, dtype=np.uint8)
    assert var_arr.shape == base_arr.shape, f"{item_id}: size {var_arr.shape} != {base_arr.shape}"
    h, w, _ = base_arr.shape
    for ry in range(h // 16):
        for rx in range(w // 16):
            y0, y1 = ry * 16, (ry + 1) * 16
            x0, x1 = rx * 16, (rx + 1) * 16
            b_occ = base_arr[y0:y1, x0:x1, 3].max() > 0
            v_occ = var_arr[y0:y1, x0:x1, 3].max() > 0
            if not b_occ and v_occ:
                var_arr[y0:y1, x0:x1, :] = 0
            elif b_occ and not v_occ:
                px = x0 + (12 if rx * 16 < w // 2 else 2)
                py = y0 + (12 if ry * 16 < h // 2 else 2)
                tuft(var_canvas, px, py, 3, 2, fill_mat, fill_tone)
                var_arr = np.array(var_canvas.to_image(), dtype=np.uint8)
                for r2 in range(h // 16):
                    for c2 in range(w // 16):
                        if base_arr[r2 * 16 : (r2 + 1) * 16, c2 * 16 : (c2 + 1) * 16, 3].max() == 0:
                            var_arr[r2 * 16 : (r2 + 1) * 16, c2 * 16 : (c2 + 1) * 16, :] = 0

    assert np.array_equal(occ_mask_from_arr(var_arr), occ_mask_from_arr(base_arr)), f"{item_id}: cell mask mismatch!"
    assert not np.array_equal(var_arr, base_arr), f"{item_id}: identical to base!"
    assert not np.array_equal(var_arr, np.fliplr(base_arr)), f"{item_id}: mirrored base!"
    denom = float(max(1, (base_arr[:, :, 3] > 0).sum()))
    diff_r = float(np.any(var_arr != base_arr, axis=-1).sum()) / denom
    flip_r = float(np.any(var_arr != np.fliplr(base_arr), axis=-1).sum()) / denom
    assert diff_r >= 0.22, f"{item_id}: diff_ratio {diff_r:.2f} too small"
    assert flip_r >= 0.22, f"{item_id}: flip_diff_ratio {flip_r:.2f} too small"
    return Image.fromarray(var_arr, mode="RGBA")
