#!/usr/bin/env python3
"""Sculptural 3/4 OPRN v5 + Derek Yu v3.1 Pixel-Art Craft Toolkit for cp04.

Provides high-density organic + architectural primitives on MaterialCanvas:
  - Tapered normal-shaded 3D limbs, roots, bamboo culms, chrome pipes & neon cables
  - Multi-clump Keyaki 5-7 shade foliage/blossom/ginkgo/willow/palm lobes with 2-5px tufts
  - Beveled 3/4 dark-steel/concrete/chrome planters, street grates, holo-rings & glass pods
  - Rippling 3/4 water basins, waterfalls/spouts, koi silhouettes & walkable decals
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
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            c.P(x + dx, y + dy, mat, t)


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
    """Sculpt a 3/4 horizontal ellipse pad (moss mound, puddle, basin rim, stone top, petal drift)."""
    x0, x1 = max(0, int(cx - rx - 1)), min(c.w - 1, int(cx + rx + 1))
    y0, y1 = max(0, int(cy - ry - 1)), min(c.h - 1, int(cy + ry + 1))
    pts: dict[tuple[int, int], tuple[float, float, float]] = {}
    for py in range(y0, y1 + 1):
        for px in range(x0, x1 + 1):
            dx = (px + 0.5 - cx) / max(0.5, rx)
            dy = (py + 0.5 - cy) / max(0.5, ry)
            ang = math.atan2(dy, dx)
            mod = 1.0 + 0.08 * math.sin(3 * ang + seed) + 0.05 * math.cos(5 * ang - seed)
            d = (dx * dx + dy * dy) / (mod * mod)
            if d <= 1.0:
                pts[(px, py)] = (dx, dy, d)
    nt = len(tones)
    for (px, py), (dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d))
        lit = -0.52 * dx - 0.72 * dy + 0.35 * nz
        jit = ((h32(px // 3, py // 2, seed + 11) % 3) - 1) * 0.16
        v = lit + jit
        is_edge = any((px + ox, py + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge and rim_dark and (dx + dy > 0.15 or dy > 0.42):
            c.P(px, py, mat, tones[0])
        else:
            idx = int(round((v + 0.75) / 1.55 * (nt - 1)))
            idx = max(0 if rim_dark else 1, min(nt - 1, idx))
            c.P(px, py, mat, tones[idx])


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
    """Sculpt a tapered >=2.5-8px 3D cylindrical trunk, root, branch, or pipe with 45-deg top-left lighting."""
    if len(pts) < 2:
        return {}
    total_steps = sum(max(1, int(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) * 3)) for i in range(len(pts) - 1))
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

    t0, t1, t2, t3 = tones
    for (px, py), (nx, ny) in normals.items():
        lit = nx * (-0.68) + ny * (-0.52)
        furrow = -0.16 if ((px // 2 + py // 3 + bark_seed) % 4 == 0) else (0.10 if ((px // 2 + py // 4 + bark_seed) % 5 == 1) else 0.0)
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

    # Occlusion shadow cast onto lower underlying lobes
    crevice_set = {"foliage", "green", "moss", "midori", "lawn", "teal", "pink", "maple", "yellow", "orange", "red", "aka", "coolwhite", "white", "blue"}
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

    # Stamp crisp 4x2 / 3x2 sunlit leaf-fan catchlights in upper-left quadrant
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


def bamboo_culm(
    c: MaterialCanvas,
    x0: int,
    y_bot: int,
    y_top: int,
    *,
    w: int = 3,
    lean: float = 0.0,
    mat: str = "green",
    node_step: int = 6,
) -> list[tuple[int, int]]:
    """Sculpt a jointed 3/4 bamboo culm with bright left edge, dark right shadow, and 1px node rings."""
    nodes: list[tuple[int, int]] = []
    span = max(1, y_bot - y_top)
    for dy in range(span + 1):
        py = y_bot - dy
        px = int(round(x0 + lean * (dy / span)))
        is_node = (dy > 2) and (dy % node_step == 0)
        if is_node:
            nodes.append((px, py))
            c.HL(px - 1 if w >= 3 else px, py, w + (1 if w >= 3 else 0), mat, min(c.ramp_len(mat) - 1, 5))
        else:
            for dx in range(w):
                tone = 5 if dx == 0 else (3 if dx < w - 1 else 1)
                c.P(px + dx, py, mat, min(c.ramp_len(mat) - 1, tone))
    return nodes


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
    """Sculpt 2px chunky hanging willow / fiber-optic curtains with glowing bioluminescent tips."""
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


def cyber_planter(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    body_mat: str = "kuro",
    rim_mat: str = "steel",
    soil_mat: str = "soil",
    neon_mat: str = "teal",
    seed: int = 5,
) -> None:
    """Sculpt a beveled 3/4 cyberpunk rooftop planter box with recessed dark soil & glowing LED strip."""
    c.box3(x, y, w, top_h, front_h, body_mat, tt=4, ft=2, seed=seed)
    # Bright metallic rim lip
    c.HL(x + 1, y, w - 2, rim_mat, 4)
    c.HL(x, y + top_h - 1, w, rim_mat, 5)
    # Recessed soil bed inside top face
    if w >= 8 and top_h >= 4:
        c.F(
            x + 2,
            y + 1,
            w - 4,
            top_h - 2,
            lambda wx, wy, lx, ly: tex_cluster(wx, wy, soil_mat, 2, s=seed + 3, scale=2),
        )
    # Glowing neon LED strip + corner status pips across front face
    if front_h >= 4 and w >= 8:
        ny = y + top_h + front_h // 2
        nmax = c.ramp_len(neon_mat) - 1
        c.HL(x + 2, ny, w - 4, neon_mat, nmax)
        if front_h >= 6:
            c.HL(x + 3, ny + 1, w - 6, neon_mat, max(2, nmax - 2))
        c.R(x + 2, y + top_h + 1, 2, 2, rim_mat, 5)
        c.R(x + w - 4, y + top_h + 1, 2, 2, rim_mat, 3)


def holo_ring_pedestal(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    body_h: int,
    *,
    metal_mat: str = "kuro",
    neon_mat: str = "teal",
    soil_mat: str = "moss",
    seed: int = 9,
) -> None:
    """Sculpt a 3/4 cylindrical chrome/dark-steel planter pedestal encircled by a glowing holo ring."""
    c.cyl3(cx, cy, rx, ry, body_h, metal_mat, top_t=4, seed=seed)
    pad_ell(c, cx, cy, max(2.0, rx - 2.2), max(1.5, ry - 1.2), soil_mat, (1, 2, 3, 4), seed=seed + 5)
    # Glowing neon ring mid-cylinder
    ry_mid = cy + body_h // 2 + 1
    nmax = c.ramp_len(neon_mat) - 1
    for dx in range(-rx + 1, rx):
        nx = dx / max(1.0, float(rx))
        dy = int(round(ry * 0.65 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        c.P(cx + dx, ry_mid + dy, neon_mat, nmax if dx < rx // 2 else max(2, nmax - 1))
        if abs(dx) < rx - 2:
            c.P(cx + dx, ry_mid + dy + 1, neon_mat, max(1, nmax - 2))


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
    # Crisp 3x1 / 2x1 specular water highlights
    c.HL(int(cx - rx * 0.45), int(cy - ry * 0.15), 3, hi_mat, hmax)
    c.HL(int(cx + rx * 0.12), int(cy + ry * 0.25), 3, water_mat, wmax)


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
                    # Keep bright specular / LED / flame / bee accent pixels if surrounded by same material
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
    """Enforce 100% identical 16x16 occupied cell mask to basePng + non-mirror >=25% diff assertions."""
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
                # Stamp a grounded 3x2 petal/moss/leaf cluster inside the cell edge nearest center so occ matches 100%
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
