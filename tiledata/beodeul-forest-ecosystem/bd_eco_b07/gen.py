#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b07 (2 sprites).

Generates ONLY the 2 target grove sprites into pieces/ without touching unrelated PNGs:
  - bd-eco-grove-mixed-glade.png  (96x64, 6x4 tiles, 버들 혼효림 4주 군상)
  - bd-eco-grove-windbreak-ns.png (48x96, 3x6 tiles, 버들 세로 방풍 수림대)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def paint_tuft(c: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a chunky 3-6px stepped pixel tuft pad with notched corners (zero radial circles)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            c.P(x0 + dx, y0 + dy, mat, t)


def draw_limb(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "bark",
    lit_bias: int = 0,
    dark_right: bool = True,
) -> None:
    """Sculpt a chunky >=2-8px 3/4 trunk, branch, or root flare with lit left & furrowed right bark."""
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.4))
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            rad = r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.65)), int(math.ceil(cy + rad * 0.65))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx = (px - cx) / max(1.0, rad)
                    ny = (py - cy) / max(0.8, rad * 0.7)
                    if nx * nx + ny * ny > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py // 4) + (px // 2)) % 3
                    if rel < 0.30:
                        tone = 3 + lit_bias
                    elif rel < 0.62:
                        tone = (3 if (plate == 0 and rel < 0.46) else 2) + lit_bias
                    elif rel < 0.84:
                        tone = 1 + min(0, lit_bias)
                    else:
                        tone = 0 if dark_right else 1
                    c.P(px, py, mat, max(0, min(3, tone)))


def sculpt_oak_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    seed: int = 0,
    tone_shift: int = 0,
    crevice_top: bool = False,
    sun_crown: bool = True,
) -> None:
    """Sculpt one 3D stepped Keyaki/Oak broadleaf lobe with crisp leaf-tuft clusters & strict sel-out."""
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-1, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2 + 1, -ry // 2 + 2, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (rx // 2 - 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (-rx + 3, -1, 5, max(3, ry - 1)),
        (rx - 3, 1, 5, max(3, ry - 1)),
        (-2, -ry + 2, max(4, rx - 1), 4),
        (1, ry - 2, max(4, rx - 1), 4),
    ]
    lobe_pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 5) % 3) - 1 if idx >= 2 else 0
        bx, by = cx + ox + jx - bw // 2, cy + oy - bh // 2
        for dy in range(max(3, bh)):
            for dx in range(max(4, bw)):
                if (dy == 0 or dy == bh - 1) and (dx == 0 or dx == bw - 1):
                    continue
                if bw >= 7 and (dy == 0 or dy == bh - 1) and (dx == 1 or dx == bw - 2):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < c.w - 1 and 1 <= py < c.h - 2:
                    lobe_pts.add((px, py))
    if not lobe_pts:
        return

    # Soft stepped inter-lobe pocket darkening (1-2 steps, never a harsh black slash across sunlit crowns)
    if crevice_top:
        for (px, py) in lobe_pts:
            if (px, py - 1) not in lobe_pts and c.on(px, py - 1):
                g = c.get(px, py - 1)
                if g and g[0] == "foliage":
                    drop = 1 if g[1] >= 4 else 2
                    c.P(px, py - 1, "foliage", max(1, g[1] - drop))

    for (px, py) in lobe_pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx = (qx - cx) / max(1.0, float(rx))
        ny = (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        score = -0.58 * nx - 0.78 * ny + shelf
        if score > 0.68:
            t = 5 if sun_crown else 4
        elif score > 0.24:
            t = 4
        elif score > -0.18:
            t = 3
        elif score > -0.56:
            t = 2
        else:
            t = 1
        _, ct = tex_cluster(px, py, "foliage", t + tone_shift, s=seed + 19, scale=3, amt=0.28)
        tone = max(1, min(5, ct))

        is_bot = (px, py + 1) not in lobe_pts
        is_rt = (px + 1, py) not in lobe_pts
        is_top = (px, py - 1) not in lobe_pts
        is_lf = (px - 1, py) not in lobe_pts
        if (is_bot and ny > 0.30) or (is_rt and nx > 0.38 and ny > -0.04):
            tone = 0 if (ny > 0.60 or (nx > 0.60 and ny > 0.22)) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.18 and ny <= 0.18:
            tone = max(tone, 4 if sun_crown else 3)
        c.P(px, py, "foliage", tone)

    # Crisp discrete Keyaki leaf-tuft highlights & midtone shelves (breaks up any broad cap fill)
    tufts = [
        (-rx // 2 + 2, -ry // 2 + 1, 4, 2, min(5, (5 if sun_crown else 4) + tone_shift)),
        (0, -ry // 2 + 1, 4, 2, max(3, min(5, 4 + tone_shift))),
        (-rx // 3, -1, 5, 2, min(5, (5 if sun_crown else 4) + tone_shift)),
        (2, 0, 5, 3, max(2, min(4, 3 + tone_shift))),
        (-2, 3, 5, 2, max(2, min(4, 3 + tone_shift))),
        (rx // 2 - 1, 2, 4, 3, max(1, min(3, 2 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in lobe_pts:
            paint_tuft(c, tx, ty, tw, th, "foliage", max(1, tt), shape=seed + idx)
            if 3 <= tt <= 4 and (tx + 1, ty + 2) in lobe_pts:
                paint_tuft(c, tx + 1, ty + 2, 3, 2, "foliage", tt - 1, shape=idx)


def draw_conifer_tier(
    c: MaterialCanvas,
    cx: int,
    y_top: int,
    half_w: int,
    h: int,
    *,
    seed: int = 0,
    bright: int = 5,
    shade_shift: int = 0,
) -> None:
    """Sculpt one 3/4 arched evergreen bough fan with drooping scalloped needle clusters (no flat bars)."""
    t_hi = max(3, min(5, bright + shade_shift))
    t_up = max(2, min(4, 4 + shade_shift))
    t_mid = max(2, min(3, 3 + shade_shift))
    t_low = max(1, min(2, 2 + shade_shift))
    for dy in range(h):
        v = dy / float(max(1, h - 1))
        spread = int(round(2 + (half_w - 2) * min(1.0, v * 1.28)))
        for dx in range(-spread, spread + 1):
            px = cx + dx
            # Gentle 3/4 forward arch + 3-4px scalloped bough tufts along lower skirt
            arch_drop = int(round(1.6 * (1.0 - (abs(dx) / float(max(1, half_w))) ** 1.6)))
            lobe_mod = ((dx + half_w + seed) // 4) % 3
            py = y_top + dy + (1 if (v > 0.55 and lobe_mod == 1) else 0) + (arch_drop // 2 if v > 0.45 else 0)
            if not (1 <= px < c.w - 1 and 1 <= py < c.h - 2):
                continue
            if dy == h - 1 and lobe_mod == 2 and abs(dx) < spread - 1:
                continue
            rel_x = (dx + spread) / float(max(1, 2 * spread))
            if dy <= 1:
                tone = t_hi if rel_x < 0.48 else (t_up if rel_x < 0.78 else t_mid)
            elif v < 0.46:
                base = t_hi if (rel_x < 0.34 and lobe_mod != 2) else (t_up if rel_x < 0.68 else t_mid)
                _, ct = tex_cluster(px, py, "foliage", base, s=seed + 13, scale=3, amt=0.24)
                tone = max(t_mid, min(t_hi, ct))
            elif v < 0.76:
                tone = t_up if (rel_x < 0.24 and lobe_mod == 0) else (t_mid if rel_x < 0.62 else (t_low if rel_x < 0.84 else 1))
            else:
                tone = t_low if rel_x < 0.22 else (1 if rel_x < 0.62 else 0)
            c.P(px, py, "foliage", tone)

    if half_w >= 6:
        paint_tuft(c, cx - half_w // 3, y_top + max(1, h // 3), 4, 2, "foliage", t_hi, shape=seed)
        paint_tuft(c, cx + 1, y_top + max(2, h // 2), 4, 2, "foliage", t_mid, shape=seed + 1)


def draw_fern_rosette(c: MaterialCanvas, cx: int, cy: int, *, scale: int = 1, seed: int = 0) -> None:
    """Sculpt a 3/4 woodland fern rosette out of 2-3px thick arching fronds (zero 1px speckles)."""
    paint_tuft(c, cx, cy, 5 + scale, 3, "foliage", 0, shape=seed)
    paint_tuft(c, cx, cy - 1, 4 + scale, 2, "foliage", 1, shape=seed + 1)
    fronds = [
        (-5 - scale, -3 - scale, 4, 3),
        (-2, -4 - scale, 5, 4),
        (5 + scale, -3 - scale, 4, 2),
        (-6 - scale, -1, 4, 3),
        (6 + scale, -1, 3, 1),
        (-4 - scale, 2, 3, 2),
        (4 + scale, 2, 2, 1),
    ]
    for ox, oy, tip_t, mid_t in fronds:
        steps = max(3, int(math.hypot(ox, oy)))
        for s in range(1, steps + 1):
            u = s / float(steps)
            fx = int(round(cx + ox * u))
            fy = int(round(cy + oy * u - math.sin(u * math.pi) * (1.4 + 0.25 * scale)))
            tone = tip_t if u > 0.52 else (mid_t if u > 0.22 else 1)
            c.R(fx - 1, fy, 2 + (1 if u < 0.68 else 0), 2, "foliage", tone)
            if u > 0.45 and tip_t >= 4:
                c.P(fx, fy + 1, "foliage", max(1, tone - 2))


def draw_mossy_boulder_small(c: MaterialCanvas, x: int, y: int) -> None:
    """Sculpt a small 11x7 3/4 mossy woodland slate rock with ~40% sunlit top plane."""
    c.R(x + 1, y + 2, 9, 5, "stone", 1)
    c.R(x, y + 3, 10, 4, "stone", 2)
    c.R(x + 2, y, 6, 3, "stone", 3)
    c.R(x + 2, y, 4, 2, "stone", 4)
    c.HL(x + 2, y + 2, 5, "stone", 4)
    c.HL(x + 2, y + 3, 6, "stone", 1)
    c.R(x + 7, y + 4, 3, 3, "stone", 0)
    c.HL(x + 2, y + 6, 7, "stone", 0)
    c.R(x + 1, y + 1, 3, 2, "moss", 4)
    c.R(x + 1, y, 2, 1, "moss", 5)


def post_clean_craft(c: MaterialCanvas, max_pinhole_y: int) -> None:
    """Close accidental 1px interior pinholes and absorb isolated 1px single-tone confetti."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(c.h - 1, max_pinhole_y)):
            for x in range(1, c.w - 1):
                if c.on(x, y):
                    continue
                valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                if len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            c.P(x, y, mat, t)

    for y in range(c.h):
        for x in range(c.w):
            if c.on(x, y) and not any(c.on(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                c.P(x, y, None)

    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                cur = c.get(x, y)
                if cur is None:
                    continue
                nbs = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                if len(nbs) >= 3 and not any(g == cur for g in nbs):
                    best = max(set(nbs), key=nbs.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, mat, t)


def build_mixed_glade(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-mixed-glade (96x64, 6x4): Four-tree 3/4 mixed broadleaf & conifer copse + ferns."""
    c = MaterialCanvas(96, 64, ramps)

    # ── TREE 1 (Back-Left-Center Tall Woodland Conifer, base x=38, y=52, spire y=2..38) ──
    draw_limb(c, [(38, 52, 3.6), (38, 44, 3.0), (38, 32, 2.4), (38, 18, 1.9), (38, 7, 1.3)], lit_bias=-1)
    draw_limb(c, [(36, 50, 2.2), (32, 53, 1.6)], lit_bias=-1)
    draw_limb(c, [(40, 50, 2.2), (44, 53, 1.6)], lit_bias=-1)
    for tcx, ty, hw, th, br, sh, sd in [
        (38, 28, 15, 10, 4, -1, 11),
        (38, 21, 13, 9, 5, 0, 17),
        (38, 14, 10, 8, 5, 0, 23),
        (38, 8, 8, 7, 5, 0, 29),
        (38, 3, 5, 6, 5, 0, 31),
    ]:
        draw_conifer_tier(c, tcx, ty, hw, th, seed=sd, bright=br, shade_shift=sh)
    c.R(37, 2, 3, 2, "foliage", 5)

    # ── TREE 2 (Back-Right Broadleaf Oak, base x=63, y=54, crown x=46..82, y=7..40) ──
    draw_limb(c, [(63, 54, 4.0), (63, 46, 3.4), (62, 37, 3.0)])
    draw_limb(c, [(61, 51, 2.4), (56, 55, 1.8)])
    draw_limb(c, [(65, 51, 2.4), (70, 55, 1.7)], lit_bias=-1)
    draw_limb(c, [(61, 38, 2.3), (55, 32, 1.8)])
    draw_limb(c, [(64, 38, 2.2), (71, 33, 1.8)], lit_bias=-1)
    c.R(59, 39, 8, 2, "bark", 0)
    paint_tuft(c, 49, 26, 7, 12, "foliage", 0, shape=2)
    sculpt_oak_lobe(c, 71, 27, 10, 9, seed=41, tone_shift=-1, sun_crown=False)
    sculpt_oak_lobe(c, 55, 26, 10, 9, seed=43, crevice_top=True)
    sculpt_oak_lobe(c, 64, 29, 10, 8, seed=47, tone_shift=-1, sun_crown=False)
    sculpt_oak_lobe(c, 69, 18, 10, 8, seed=53, crevice_top=True)
    sculpt_oak_lobe(c, 56, 17, 9, 8, seed=59, crevice_top=True)
    sculpt_oak_lobe(c, 63, 13, 10, 7, seed=61, crevice_top=True)

    # Mid-glade mossy slate rock, fungi accent & undergrowth ferns
    draw_mossy_boulder_small(c, 45, 50)
    draw_fern_rosette(c, 36, 54, scale=1, seed=3)
    draw_fern_rosette(c, 55, 56, scale=2, seed=7)
    c.R(44, 55, 2, 2, "fungi", 3)
    c.R(43, 53, 4, 2, "fungi", 2)
    c.P(46, 54, "fungi", 1)

    # ── TREE 3 (Front-Left Spreading Broadleaf Oak, base x=20, y=58, crown x=3..37, y=15..46) ──
    draw_limb(c, [(20, 58, 4.2), (20, 50, 3.6), (19, 41, 3.1)])
    draw_limb(c, [(17, 54, 2.6), (12, 58, 1.9)])
    draw_limb(c, [(22, 55, 2.5), (27, 59, 1.8)], lit_bias=-1)
    draw_limb(c, [(18, 43, 2.4), (11, 37, 1.9)])
    draw_limb(c, [(21, 43, 2.3), (28, 38, 1.8)], lit_bias=-1)
    c.R(16, 44, 8, 2, "bark", 0)
    paint_tuft(c, 31, 33, 8, 11, "foliage", 0, shape=5)
    sculpt_oak_lobe(c, 28, 35, 9, 8, seed=67, tone_shift=-1, sun_crown=False)
    sculpt_oak_lobe(c, 12, 35, 9, 8, seed=71, crevice_top=True)
    sculpt_oak_lobe(c, 20, 37, 9, 8, seed=73, crevice_top=True)
    sculpt_oak_lobe(c, 26, 26, 9, 8, seed=79, crevice_top=True)
    sculpt_oak_lobe(c, 11, 26, 9, 8, seed=83, crevice_top=True)
    sculpt_oak_lobe(c, 19, 21, 10, 7, seed=89, crevice_top=True)

    # ── TREE 4 (Front-Right Young Conifer, base x=79, y=59, spire y=20..50) ──
    paint_tuft(c, 73, 36, 7, 11, "foliage", 0, shape=6)
    draw_limb(c, [(79, 59, 3.2), (79, 51, 2.7), (79, 40, 2.2), (79, 26, 1.4)])
    draw_limb(c, [(77, 56, 2.1), (73, 59, 1.6)])
    draw_limb(c, [(81, 56, 2.1), (85, 59, 1.6)], lit_bias=-1)
    for tcx, ty, hw, th, br, sh, sd in [
        (79, 40, 13, 9, 5, 0, 91),
        (79, 33, 11, 8, 5, 0, 97),
        (79, 27, 8, 7, 5, 0, 101),
        (79, 22, 5, 6, 5, 0, 103),
    ]:
        draw_conifer_tier(c, tcx, ty, hw, th, seed=sd, bright=br, shade_shift=sh)
    c.R(78, 20, 3, 2, "foliage", 5)

    # Foreground fern rosettes & mossy root collars + grounded 2px contact shadows
    draw_fern_rosette(c, 29, 58, scale=1, seed=11)
    draw_fern_rosette(c, 69, 58, scale=1, seed=15)
    paint_tuft(c, 15, 58, 5, 3, "moss", 3, shape=1)
    c.R(14, 57, 3, 2, "moss", 4)
    paint_tuft(c, 83, 59, 5, 2, "moss", 2, shape=2)

    c.foot_shadow(31, 53, 17, h=2, mat="foliage", t=0)
    c.foot_shadow(54, 55, 19, h=2, mat="foliage", t=0)
    c.foot_shadow(43, 56, 22, h=2, mat="foliage", t=0)
    c.foot_shadow(10, 59, 26, h=2, mat="foliage", t=0)
    c.foot_shadow(64, 60, 23, h=2, mat="foliage", t=0)

    post_clean_craft(c, max_pinhole_y=57)
    return c


def build_windbreak_ns(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-windbreak-ns (48x96, 3x6): N-S 3/4 staggered row of 3 overlapping woodland trees."""
    c = MaterialCanvas(48, 96, ramps)

    # ── TREE N (North / Back-Right Oak — cx=29, trunk x=28..35 visible on right down to y=42) ──
    draw_limb(c, [(31, 42, 3.6), (31, 34, 3.1), (30, 25, 2.7)])
    draw_limb(c, [(33, 39, 2.3), (38, 42, 1.7)], lit_bias=-1)
    draw_limb(c, [(29, 39, 2.1), (25, 42, 1.6)])
    draw_limb(c, [(29, 26, 2.1), (23, 21, 1.7)])
    draw_limb(c, [(32, 26, 2.1), (37, 21, 1.7)], lit_bias=-1)
    c.R(28, 26, 7, 2, "bark", 0)
    sculpt_oak_lobe(c, 37, 19, 8, 7, seed=11, tone_shift=-1, sun_crown=False)
    sculpt_oak_lobe(c, 22, 18, 8, 7, seed=13, crevice_top=True)
    sculpt_oak_lobe(c, 30, 20, 8, 7, seed=17, tone_shift=-1, sun_crown=False)
    sculpt_oak_lobe(c, 35, 11, 8, 7, seed=19, crevice_top=True)
    sculpt_oak_lobe(c, 22, 11, 8, 7, seed=23, crevice_top=True)
    sculpt_oak_lobe(c, 28, 8, 9, 6, seed=29, crevice_top=True)
    draw_fern_rosette(c, 38, 42, scale=1, seed=4)
    c.foot_shadow(28, 43, 16, h=2, mat="foliage", t=0)

    # ── TREE M (Middle / Mid-Left Oak — cx=15, trunk x=9..16 clearly visible on left down to y=66) ──
    paint_tuft(c, 24, 26, 11, 7, "foliage", 0, shape=3)
    draw_limb(c, [(13, 66, 3.7), (13, 57, 3.2), (14, 48, 2.8)])
    draw_limb(c, [(11, 62, 2.3), (7, 66, 1.8)])
    draw_limb(c, [(15, 63, 2.2), (19, 66, 1.7)], lit_bias=-1)
    draw_limb(c, [(12, 49, 2.1), (8, 44, 1.7)])
    draw_limb(c, [(16, 49, 2.1), (22, 44, 1.7)], lit_bias=-1)
    c.R(10, 49, 7, 2, "bark", 0)
    sculpt_oak_lobe(c, 23, 42, 8, 7, seed=31, tone_shift=-1, sun_crown=False)
    sculpt_oak_lobe(c, 9, 42, 8, 7, seed=37, crevice_top=True)
    sculpt_oak_lobe(c, 16, 44, 8, 7, seed=41, crevice_top=True)
    sculpt_oak_lobe(c, 22, 34, 8, 7, seed=43, crevice_top=True)
    sculpt_oak_lobe(c, 9, 34, 8, 7, seed=47, crevice_top=True)
    sculpt_oak_lobe(c, 16, 30, 9, 6, seed=53, crevice_top=True)
    draw_fern_rosette(c, 8, 66, scale=1, seed=8)
    paint_tuft(c, 12, 66, 4, 2, "moss", 3, shape=2)
    c.foot_shadow(2, 67, 17, h=2, mat="foliage", t=0)

    # ── TREE S (South / Front-Right Spreading Oak — cx=29, trunk x=25..34 down to y=90) ──
    paint_tuft(c, 23, 50, 11, 7, "foliage", 0, shape=5)
    draw_limb(c, [(28, 90, 4.2), (28, 82, 3.6), (27, 73, 3.1)])
    draw_limb(c, [(25, 86, 2.6), (19, 90, 1.9)])
    draw_limb(c, [(31, 86, 2.5), (37, 90, 1.8)], lit_bias=-1)
    draw_limb(c, [(28, 87, 2.1), (29, 91, 1.6)], lit_bias=-1)
    draw_limb(c, [(25, 75, 2.3), (19, 69, 1.8)])
    draw_limb(c, [(30, 75, 2.3), (37, 70, 1.8)], lit_bias=-1)
    c.R(24, 76, 8, 2, "bark", 0)
    sculpt_oak_lobe(c, 37, 67, 9, 8, seed=59, tone_shift=-1, sun_crown=False)
    sculpt_oak_lobe(c, 21, 68, 8, 7, seed=61, crevice_top=True)
    sculpt_oak_lobe(c, 29, 69, 9, 7, seed=67, crevice_top=True)
    sculpt_oak_lobe(c, 36, 58, 9, 7, seed=71, crevice_top=True)
    sculpt_oak_lobe(c, 22, 58, 8, 7, seed=73, crevice_top=True)
    sculpt_oak_lobe(c, 28, 53, 9, 7, seed=79, crevice_top=True)

    # Southern foreground ferns, mossy root toes & grounded 2px contact shadow
    draw_fern_rosette(c, 15, 89, scale=1, seed=12)
    draw_fern_rosette(c, 37, 89, scale=1, seed=16)
    paint_tuft(c, 22, 90, 5, 2, "moss", 4, shape=1)
    paint_tuft(c, 32, 90, 5, 2, "moss", 2, shape=3)
    c.foot_shadow(8, 91, 35, h=2, mat="foliage", t=0)
    c.foot_shadow(16, 92, 22, h=2, mat="foliage", t=0)

    post_clean_craft(c, max_pinhole_y=88)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for fname, builder in (
        ("bd-eco-grove-mixed-glade.png", build_mixed_glade),
        ("bd-eco-grove-windbreak-ns.png", build_windbreak_ns),
    ):
        canvas = builder(ramps)
        out_path = OUT_DIR / fname
        canvas.save(out_path)
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
