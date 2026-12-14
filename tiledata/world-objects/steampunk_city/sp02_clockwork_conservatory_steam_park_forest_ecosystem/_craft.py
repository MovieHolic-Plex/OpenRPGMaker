#!/usr/bin/env python3
"""Sculptural 3/4 OPRN v5 + Derek Yu v3.1 Pixel-Art Craft Toolkit for sp02.

Victorian Clockwork Conservatory & Steam Park Forest Ecosystem (`steampunk_city`):
  - Tapered normal-shaded 3D limbs, gnarled oak/elm trunks, palm/fern fronds & copper steam pipes
  - Multi-clump Keyaki 5-7 shade emerald/autumn/blossom canopies & sculpted rose clusters
  - Beveled 3/4 brass-banded planters, fluted brass/iron/oak-stave urns & circular cast-iron street grates
  - Foreshortened 3/4 brass cogwheels, helical copper warming coils, pressure gauges & glass cloches
  - Multi-tiered rippling 3/4 fountains, lily ponds, watering troughs & walkable park decals
  - Exact 16x16 occupied cell-mask enforcement & non-mirror sibling variant validation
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
    """Sculpt a 3/4 horizontal ellipse pad (stone plinth, grate rim, moss mound, lilypad, puddle)."""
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
        jit = ((h32(px // 3, py // 2, seed + 11) % 3) - 1) * 0.16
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
) -> dict[tuple[int, int], tuple[float, float]]:
    """Sculpt a tapered >=2.4-11px 3D cylindrical trunk, root, branch, or brass/copper pipe."""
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
    t0, t1, t2, t3 = (min(rmax, t) for t in tones)
    for (px, py), (nx, ny) in normals.items():
        lit = nx * (-0.68) + ny * (-0.52)
        furrow = (
            -0.16
            if ((px // 2 + py // 3 + bark_seed) % 4 == 0)
            else (0.10 if ((px // 2 + py // 4 + bark_seed) % 5 == 1) else 0.0)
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
    """Sculpt one multi-tufted 3D Keyaki canopy lobe with deep inter-lobe occlusion & top-left sunlight."""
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

    crevice_set = {
        "foliage", "green", "moss", "midori", "lawn", "teal",
        "pink", "maple", "yellow", "orange", "red", "aka",
        "cha", "brick", "floorwood", "coolwhite", "white", "blue", "cream",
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


def palm_frond(
    c: MaterialCanvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    arch: float = 5.0,
    leaflets: int = 5,
    mat: str = "foliage",
    hi_mat: str = "green",
    drop: int = 4,
    seed: int = 3,
) -> None:
    """Sculpt an arching 3/4 conservatory palm, cycad, or tree-fern frond with drooping 2-3px leaflet blades."""
    mx = (x0 + x1) * 0.5
    my = (y0 + y1) * 0.5 - arch
    rmax = c.ramp_len(mat) - 1
    hmax = c.ramp_len(hi_mat) - 1
    lit_left = x1 <= x0 + 2
    # Drooping pinnae / leaflet blades along parabolic rachis curve
    for i in range(1, leaflets + 1):
        t = i / (leaflets + 0.35)
        bx = (1 - t) * (1 - t) * x0 + 2 * (1 - t) * t * mx + t * t * x1
        by = (1 - t) * (1 - t) * y0 + 2 * (1 - t) * t * my + t * t * y1
        dlen = max(2, int(round(drop * (1.15 - 0.35 * abs(t - 0.55)))) + (h32(i, 1, seed) % 2))
        sway = -1 if x1 < x0 else 1
        for dy in range(dlen):
            px = int(round(bx)) + (sway if dy > dlen // 2 else 0)
            py = int(round(by)) + dy
            t_blade = min(rmax, (5 if lit_left else 4) - (1 if dy >= dlen - 1 else 0))
            c.P(px, py, mat, t_blade)
            c.P(px + 1, py, mat, max(1, t_blade - 2))
    # Bright sunlit rachis spine on top
    limb(
        c,
        [(x0, y0), (mx, my), (x1, y1)],
        2.8,
        2.0,
        hi_mat if lit_left else mat,
        (2, 3, min(hmax if lit_left else rmax, 4), min(hmax if lit_left else rmax, 5)),
        bark_seed=seed,
    )


def weeping_strands(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    drop_h: int,
    *,
    mat: str = "foliage",
    tip_mat: str = "green",
    count: int = 11,
    seed: int = 7,
) -> None:
    """Sculpt 2px chunky hanging Victorian park willow bough curtains."""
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
                c.P(px, py, tip_mat, min(tmax, 5))
                c.P(px + 1, py, tip_mat, max(2, tmax - 2))
            else:
                t_l = min(rmax, (4 if dy < slen // 2 else 3) + lit_bias)
                t_r = max(1, t_l - 2)
                c.P(px, py, mat, t_l)
                c.P(px + 1, py, mat, t_r)


def rose_clusters(
    c: MaterialCanvas,
    pts: Sequence[tuple[int, int]],
    *,
    main_mat: str = "red",
    hi_mat: str = "pink",
    seed: int = 23,
) -> None:
    """Stamp sculpted 3-4px Victorian crimson & tea-pink rose clusters with top-left petal catchlights."""
    rmax = c.ramp_len(main_mat) - 1
    hmax = c.ramp_len(hi_mat) - 1
    for idx, (rx, ry) in enumerate(pts):
        big = (h32(idx, 1, seed) % 2 == 0)
        w, h = (4, 3) if big else (3, 2)
        tuft(c, rx, ry, w, h, main_mat, min(rmax, 3))
        c.P(rx, ry, hi_mat, min(hmax, 5))
        c.P(rx + 1, ry, hi_mat, min(hmax, 4))
        c.P(rx + w - 1, ry + h - 1, main_mat, 1)


def victorian_planter(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    body_mat: str = "stone",
    band_mat: str = "yellow",
    pipe_mat: str | None = "orange",
    soil_mat: str = "soil",
    seed: int = 5,
) -> None:
    """Sculpt a beveled 3/4 Victorian conservatory planter box with brass strapwork, rivets & copper steam pipe."""
    top_h = max(4, top_h)
    c.box3(x, y, w, top_h, front_h, body_mat, tt=5, ft=3, seed=seed)
    bmax = c.ramp_len(band_mat) - 1
    # Brass rim lip & corner finials
    c.HL(x + 1, y, w - 2, band_mat, min(bmax, 4))
    c.HL(x, y + top_h - 1, w, band_mat, min(bmax, 5))
    # Recessed dark soil bed inside 3/4 top face
    if w >= 8 and top_h >= 4:
        c.F(
            x + 2,
            y + 1,
            w - 4,
            top_h - 2,
            lambda wx, wy, lx, ly: tex_cluster(wx, wy, soil_mat, 2, s=seed + 3, scale=2),
        )
    # Riveted brass strap & optional warm copper steam pipe across front face
    if front_h >= 4 and w >= 8:
        c.R(x + 1, y + top_h + 1, 2, 2, band_mat, min(bmax, 5))
        c.R(x + w - 3, y + top_h + 1, 2, 2, band_mat, min(bmax, 3))
        if pipe_mat is not None:
            pmax = c.ramp_len(pipe_mat) - 1
            py = y + top_h + front_h // 2
            c.HL(x + 2, py, w - 4, pipe_mat, min(pmax, 4))
            if front_h >= 6:
                c.HL(x + 2, py + 1, w - 4, pipe_mat, max(1, pmax - 3))
            for rx in range(x + 4, x + w - 4, 6):
                c.R(rx, py, 2, 2, band_mat, min(bmax, 5))


def brass_urn(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    body_h: int,
    *,
    body_mat: str = "yellow",
    band_mat: str = "orange",
    soil_mat: str = "soil",
    fluted: bool = True,
    seed: int = 9,
) -> None:
    """Sculpt a 3/4 cylindrical/fluted Victorian brass, oak-stave, or cast-iron urn with 4-8px visible top ellipse."""
    ry = max(2, ry)
    c.cyl3(cx, cy, rx, ry, body_h, body_mat, top_t=5, seed=seed)
    # Vertical fluting / stave ribs on front cylinder
    bmax = c.ramp_len(body_mat) - 1
    if fluted and body_h >= 5 and rx >= 6:
        for dx in range(-rx + 3, rx - 2, 3):
            tone = min(bmax, 5 if dx < 0 else (3 if dx < rx // 2 else 1))
            c.VL(cx + dx, cy + ry, max(2, body_h - 2), body_mat, tone)
    # Recessed soil ellipse on visible 3/4 top plane
    pad_ell(c, cx, cy, max(2.2, rx - 2.2), max(1.4, ry - 0.9), soil_mat, (1, 2, 3, 4), seed=seed + 5)
    # Riveted copper/brass hoop mid-cylinder
    rm_max = c.ramp_len(band_mat) - 1
    ry_mid = cy + body_h // 2 + 1
    for dx in range(-rx + 1, rx):
        nx = dx / max(1.0, float(rx))
        dy = int(round(ry * 0.65 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        t_hoop = min(rm_max, 5 if dx < -1 else (4 if dx < rx // 2 else 2))
        c.P(cx + dx, ry_mid + dy, band_mat, t_hoop)
        if abs(dx) < rx - 2:
            c.P(cx + dx, ry_mid + dy + 1, band_mat, max(1, t_hoop - 2))


def cast_iron_grate(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    iron_mat: str = "kuro",
    bolt_mat: str = "yellow",
    seed: int = 11,
) -> None:
    """Sculpt an ornate circular/octagonal 3/4 cast-iron street grate with slotted ribs & brass bolts."""
    pad_ell(c, cx, cy, rx + 1.5, ry + 1.0, "stone", (2, 3, 4, 5), seed=seed)
    pad_ell(c, cx, cy, rx, ry, iron_mat, (1, 2, 4, 5), seed=seed + 2)
    imax = c.ramp_len(iron_mat) - 1
    for gx in range(int(cx - rx + 3), int(cx + rx - 2), 3):
        c.VL(gx, int(cy - ry + 2), max(2, int(ry * 2 - 3)), iron_mat, min(imax, 5 if gx < cx else 3))
    c.HL(int(cx - rx + 2), int(cy), max(4, int(rx * 2 - 4)), iron_mat, min(imax, 5))
    pad_ell(c, cx, cy, max(3.5, rx * 0.38), max(2.0, ry * 0.38), "soil", (0, 1, 2, 3), seed=seed + 4)
    bmax = c.ramp_len(bolt_mat) - 1
    for bx, by in (
        (int(cx - rx * 0.72), int(cy - ry * 0.45)),
        (int(cx + rx * 0.62), int(cy - ry * 0.45)),
        (int(cx - rx * 0.72), int(cy + ry * 0.45)),
        (int(cx + rx * 0.62), int(cy + ry * 0.45)),
    ):
        c.R(bx, by, 2, 2, bolt_mat, min(bmax, 5 if bx < cx else 4))


def cogwheel(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    mat: str = "yellow",
    hub_mat: str = "orange",
    teeth: int = 8,
    seed: int = 15,
) -> None:
    """Sculpt a 3/4 foreshortened brass or iron clockwork cogwheel with chunky 2x2 teeth & riveted hub."""
    rmax = c.ramp_len(mat) - 1
    hmax = c.ramp_len(hub_mat) - 1
    for k in range(teeth):
        ang = (k / teeth) * math.tau + (seed % 5) * 0.12
        tx = int(round(cx + math.cos(ang) * (rx + 1.1)))
        ty = int(round(cy + math.sin(ang) * (ry + 0.9)))
        tone = min(rmax, 5 if (math.cos(ang) + math.sin(ang)) < 0 else 3)
        c.R(tx - 1, ty - 1, 2, 2, mat, tone)
    pad_ell(c, cx, cy, rx, ry, mat, (1, 2, 4, 5), seed=seed)
    if rx >= 5.0 and ry >= 3.5:
        pad_ell(c, cx, cy, rx * 0.56, ry * 0.56, mat, (0, 1, 2), seed=seed + 3)
    pad_ell(c, cx, cy, max(1.8, rx * 0.30), max(1.5, ry * 0.30), hub_mat, (2, 4, min(hmax, 5)), seed=seed + 7)


def copper_coil(
    c: MaterialCanvas,
    cx: int,
    y_top: int,
    y_bot: int,
    rx: int,
    *,
    turns: int = 4,
    pipe_mat: str = "orange",
) -> None:
    """Wrap front-crossing helical 3/4 copper warming-coil tubes across a topiary or condenser."""
    pmax = c.ramp_len(pipe_mat) - 1
    span = max(6, y_bot - y_top)
    for k in range(turns):
        y0 = y_top + int(round((k + 0.15) / turns * span))
        y1 = y_top + int(round((k + 0.72) / turns * span))
        for dx in range(-rx, rx + 1):
            frac = (dx + rx) / max(1.0, float(2 * rx))
            arc = int(round(2.0 * math.sin(frac * math.pi)))
            py = int(round(y0 + (y1 - y0) * frac)) + arc
            px = cx + dx
            tone = min(pmax, 5 if frac < 0.35 else (4 if frac < 0.72 else 2))
            c.P(px, py, pipe_mat, tone)
            c.P(px, py + 1, pipe_mat, max(1, tone - 2))


def pressure_gauge(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    *,
    rim_mat: str = "yellow",
    face_mat: str = "cream",
) -> None:
    """Stamp a crisp circular 5x5 Victorian brass pressure gauge (clipped corners) with cream dial & red needle."""
    rmax = c.ramp_len(rim_mat) - 1
    fmax = c.ramp_len(face_mat) - 1
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            tone = min(rmax, 5 if (dx + dy) < 0 else (4 if (dx + dy) == 0 else 2))
            c.P(cx + dx, cy + dy, rim_mat, tone)
    c.R(cx - 1, cy - 1, 3, 3, face_mat, min(fmax, 6))
    c.P(cx, cy, "red", 3)
    c.P(cx - 1, cy - 1, "red", 4)


def glass_cloche(
    c: MaterialCanvas,
    cx: int,
    cy_top: int,
    rx: int,
    ry: int,
    body_h: int,
    *,
    collar_mat: str = "yellow",
    steam: bool = True,
    seed: int = 19,
) -> None:
    """Sculpt a 3/4 Victorian glass cloche / bell-jar base+frame BEFORE or AROUND botanicals."""
    # Riveted brass base collar with 3/4 top ellipse
    cy_bot = cy_top + body_h
    brass_urn(c, cx, cy_bot, rx + 1, max(2, ry), 4, body_mat=collar_mat, band_mat="orange", soil_mat="moss", fluted=False, seed=seed)
    # Translucent-reading glass cylinder walls behind foliage
    c.cyl3(cx, cy_top, rx, max(2, ry), body_h, "glass", top_t=5, seed=seed + 2)
    # Brass top dome rim + finial knob
    pad_ell(c, cx, cy_top, max(2.5, rx * 0.55), max(1.6, ry * 0.6), collar_mat, (2, 3, 4, 5), seed=seed + 3)
    tuft(c, cx - 1, cy_top - 2, 3, 2, collar_mat, 5)
    if steam and body_h >= 8:
        tuft(c, cx - rx + 2, cy_bot - 4, 3, 2, "coolwhite", 5)
        tuft(c, cx + 2, cy_bot - 5, 3, 2, "coolwhite", 4)


def glass_cloche_glaze(c: MaterialCanvas, cx: int, cy_top: int, rx: int, body_h: int, *, collar_mat: str = "yellow") -> None:
    """Overlay crisp front glass specular highlights & brass mullion ribs OVER enclosed flora."""
    c.VL(cx - rx + 2, cy_top + 2, max(3, body_h - 3), "coolwhite", 5)
    c.VL(cx - rx + 3, cy_top + 3, max(2, body_h - 5), "glass", 6)
    c.VL(cx + rx - 2, cy_top + 2, max(3, body_h - 3), "glass", 3)
    c.VL(cx, cy_top + 2, max(3, body_h - 2), collar_mat, 4)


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
    """Fill a 3/4 water basin with top-wall drop shadow, rippling midtones, and sparkling wave crests."""
    wmax = c.ramp_len(water_mat) - 1
    hmax = c.ramp_len(hi_mat) - 1
    for py in range(max(0, int(cy - ry - 1)), min(c.h, int(cy + ry + 2))):
        for px in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
            dx = (px + 0.5 - cx) / max(0.5, rx)
            dy = (py + 0.5 - cy) / max(0.5, ry)
            d = dx * dx + dy * dy
            if d <= 1.0:
                if dy < -0.58:
                    c.P(px, py, water_mat, 1)
                elif ((px // 3 + py + seed) % 5 == 0) and d < 0.72:
                    c.P(px, py, hi_mat, hmax - 1)
                elif dy > 0.25:
                    c.P(px, py, water_mat, min(wmax, 4))
                else:
                    c.P(px, py, water_mat, 3 if (px // 2 + py) % 3 else 2)
    c.HL(int(cx - rx * 0.45), int(cy - ry * 0.15), 3, hi_mat, hmax)
    c.HL(int(cx + rx * 0.12), int(cy + ry * 0.25), 3, "coolwhite", 5)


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
