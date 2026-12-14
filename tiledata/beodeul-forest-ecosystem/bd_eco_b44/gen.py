#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b44 (2 sprites).

Generates ONLY the 2 target PNGs into bd_eco_b44/pieces/<id>.png:
  - bd-eco-grove-cherry-glade.png (96x64, 6x4 tiles, 버들 산벚·참나무 봄숲 군상)
  - bd-eco-grove-redpine-crag.png (80x80, 5x5 tiles, 버들 암벽 금강적송 3주 군상)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9"
sys.path.insert(0, f"{REPO_ROOT}/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b44/pieces")


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-6px stepped pixel tuft pad with optional corner notches (zero radial domes)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def draw_cyl_limb(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str,
    shade_mat: str | None = None,
    lit_bias: int = 0,
    lenticels: bool = False,
    seed: int = 0,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, bough, or clinging root flare."""
    top_n = c.ramp_len(mat) - 1
    sh_m = shade_mat if shade_mat is not None else mat
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.65)), int(math.ceil(cy + rad * 0.65))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(1.0, rad)) ** 2 + ((py - cy) / max(0.8, rad * 0.7)) ** 2 > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py + seed) // 3 + px // 2) % 3
                    if rel < 0.27:
                        c.P(px, py, mat, max(1, min(top_n, top_n - 1 + lit_bias)))
                    elif rel < 0.58:
                        t_mid = (top_n - 1 if (plate == 0 and rel < 0.44) else top_n - 2) + lit_bias
                        c.P(px, py, mat, max(1, min(top_n, t_mid)))
                    elif rel < 0.82:
                        if shade_mat is not None:
                            c.P(px, py, sh_m, 2 if plate == 0 else 1)
                        else:
                            c.P(px, py, mat, max(0, min(top_n, 1 + min(0, lit_bias))))
                    else:
                        c.P(px, py, sh_m, 0)

    if lenticels and len(pts) >= 2:
        ymin, ymax = int(min(p[1] for p in pts)) + 2, int(max(p[1] for p in pts)) - 3
        for ry in range(ymin, ymax, 5):
            for px in range(1, c.w - 3):
                g0, g1 = c.get(px, ry), c.get(px + 1, ry)
                if g0 and g1 and g0[0] == mat and g1[0] == mat and 2 <= g0[1] <= top_n - 1:
                    if ((ry + seed) // 5 + px // 3) % 3 == 0:
                        c.HL(px, ry, 2, mat, min(top_n, g0[1] + 1))
                        break


def crown_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str,
    seed: int,
    tone_shift: int = 0,
    sun_crown: bool = True,
    lower_skirt: bool = False,
) -> None:
    """Sculpt one jagged stepped 2-5px Keyaki/Sakura/Oak tuft lobe (zero radial domes, open top-left)."""
    hi = c.ramp_len(mat) - 1
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-1, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2, -ry // 2 + 1, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, -1 + (seed % 2), 5, max(4, ry - 1)),
        (rx - 1, 1 - (seed % 2), 5, max(4, ry - 1)),
        (-3 + (seed % 3), -ry + 1, max(5, rx - 1), 4),
        (2 - (seed % 2), ry - 1, max(5, rx - 1), 4),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 7) % 3) - 1 if idx >= 2 else 0
        wb, hb = max(4, bw), max(3, bh)
        bx, by = cx + ox + jx - wb // 2, cy + oy - hb // 2
        for dy in range(hb):
            for dx in range(wb):
                if (dy in (0, hb - 1)) and (dx in (0, wb - 1)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < c.w - 1 and 1 <= py < c.h - 1:
                    pts.add((px, py))

    for (px, py) in pts:
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] == mat:
                c.P(px, py - 1, mat, max(1, g[1] - 1))

    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        score = -0.56 * nx - 0.80 * ny + shelf
        t = (hi if sun_crown else hi - 1) if score > 0.50 else (hi - 1) if score > 0.14 else max(2, hi - 2) if score > -0.24 else max(1, hi - 3) if score > -0.60 else 1
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 19, scale=3, amt=0.26)
        tone = max(1, min(hi, ct))

        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts
        if lower_skirt and is_bot and ny > 0.28:
            tone = 0 if ny > 0.55 else min(tone, 1)
        elif is_rt and nx > 0.48 and ny > 0.04:
            tone = 0 if (lower_skirt and ny > 0.34) else min(tone, 1)
        elif is_bot and ny > 0.42:
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.24) else 2)
        elif (is_top or is_lf) and nx <= 0.26 and ny <= 0.26:
            tone = max(tone, (hi - 1) if sun_crown else max(2, hi - 2))
        c.P(px, py, mat, tone)

    tufts = [
        (-rx // 2, -ry // 2, 5, 3, min(hi, hi + tone_shift)),
        (0, -ry // 2 - 1, 5, 3, min(hi, hi + tone_shift)),
        (-rx // 2 - 2, -1, 5, 3, max(3, min(hi, hi - 1 + tone_shift))),
        (1, -2, 5, 3, max(3, min(hi, hi - 1 + tone_shift))),
        (-3, 2, 5, 3, max(2, min(hi - 1, hi - 2 + tone_shift))),
        (rx // 2 - 2, 1, 5, 3, max(1, min(hi - 2, hi - 3 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, mat, tt, notch=(1 + (idx % 3)))
            if 3 <= tt <= hi - 1 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                pad(c, cx + ox + 1, cy + oy + 3, 3, 2, mat, max(1, tt - 2), notch=0)


def pine_bough_plate(
    c: MaterialCanvas, cx: int, cy: int, hw: int, hh: int, *, seed: int, sun_top: bool = True, mat: str = "pine_teal"
) -> None:
    """Sculpt a layered horizontal/sweeping 3/4 Geumgang Red-Pine needle cloud plate with serrated notches."""
    hi = c.ramp_len(mat) - 1
    fingers = max(4, (hw * 2) // 5)
    total_w, x0 = hw * 2, cx - hw

    for k in range(fingers):
        fx = x0 + (k * total_w) // fingers
        fw = max(3, (x0 + ((k + 1) * total_w) // fingers) - fx + 1)
        rel = ((fx + fw * 0.5) - cx) / max(1.0, float(hw))
        drop = int(round((1.0 - min(1.0, abs(rel) * 0.85)) * (hh * 0.45))) + (k % 2)
        pad(c, fx, cy + drop, fw, max(3, hh - 1), mat, 0 if rel > -0.15 else 1, notch=12)
        if k < fingers - 1:
            c.VL(fx + fw - 1, cy + drop + 1, 2, mat, 0)

    for k in range(fingers):
        fx = x0 + (k * total_w) // fingers
        fw = max(4, (x0 + ((k + 1) * total_w) // fingers) - fx + 1)
        rel = ((fx + fw * 0.5) - cx) / max(1.0, float(hw))
        y_off = int(round(abs(rel) * 1.6)) - ((k + seed) % 2)
        base_t = 4 if rel < -0.30 else 3 if rel < 0.22 else 2
        pad(c, fx, cy - hh // 2 + y_off, fw, hh, mat, base_t, notch=3 if k % 2 == 0 else 1)
        if rel < 0.35:
            pad(c, fx, cy - hh // 2 + y_off - 1, max(3, fw - 1), max(3, hh - 2), mat, base_t + 1, notch=3)

    top_pads = [
        (-hw + 2, -hh // 2 - 1, max(5, hw - 2), 3, hi if sun_top else hi - 1),
        (-hw // 2, -hh // 2 - 2, max(5, hw - 1), 3, hi if sun_top else hi - 1),
        (-2, -hh // 2 - 1, max(4, hw - 2), 3, hi - 1),
        (hw // 3, -hh // 2, max(4, hw // 2 + 1), 3, hi - 2),
    ]
    for idx, (ox, oy, pw, ph, pt) in enumerate(top_pads):
        pad(c, cx + ox, cy + oy, pw, ph, mat, pt, notch=1 + (idx % 3))
    pad(c, cx - hw - 1, cy - 1, 4, 2, mat, hi - 1 if sun_top else hi - 2, notch=1)
    pad(c, cx + hw - 2, cy + 1, 4, 2, mat, 1, notch=8)


def cast_overlap_crevice(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, mats: Sequence[str]) -> None:
    """Darken background foliage/bark behind an overlapping foreground tree crown for crisp 3/4 depth."""
    for py in range(max(0, cy - ry), min(c.h, cy + ry + 1)):
        for px in range(max(0, cx - rx), min(c.w, cx + rx + 1)):
            d = ((px - cx) / max(1.0, float(rx))) ** 2 + ((py - cy) / max(1.0, float(ry))) ** 2
            if d <= 1.0:
                g = c.get(px, py)
                if g and g[0] in mats:
                    c.P(px, py, g[0], 0 if d < 0.58 else min(g[1], 1))


def draw_granite_terrace(
    c: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, *, seed: int, moss_left: bool = True
) -> None:
    """Sculpt one stepped 3/4 granite cliff terrace (~40% visible sunlit top slab + beveled lip + fissured wall)."""
    mid_x, h = x + (w * 5) // 9, top_h + front_h
    c.poly(
        [
            (x + 4, y + 1), (mid_x, y), (x + w - 4, y + 2), (x + w - 1, y + 5),
            (x + w - 1, y + h - 3), (x + w - 4, y + h - 1), (x + 3, y + h - 1),
            (x, y + h - 4), (x + 1, y + 5),
        ],
        lambda px, py: tex_cluster(px, py, "slate_stone", 2 if px < mid_x + 2 else 1, s=seed + 5, scale=3, amt=0.25),
    )
    c.poly(
        [
            (x + 4, y + 1), (mid_x, y), (x + w - 4, y + 2), (x + w - 2, y + top_h - 1),
            (mid_x + 1, y + top_h + 1), (x + 2, y + top_h), (x + 1, y + 5),
        ],
        lambda px, py: ("slate_stone", 5 if ((px - x) + (py - y) < (w // 2 + 3)) else 4 if px < x + w - 6 else 3),
    )
    lw, rw = max(4, mid_x - x - 2), max(4, x + w - mid_x - 3)
    c.HL(x + 2, y + top_h, lw, "slate_stone", 5)
    c.HL(mid_x, y + top_h + 1, rw, "slate_stone", 4)
    c.HL(x + 2, y + top_h + 1, lw, "slate_stone", 1)
    c.HL(mid_x, y + top_h + 2, rw, "slate_stone", 0)

    if front_h >= 6:
        pad(c, x + 2, y + top_h + 2, max(5, lw - 2), max(3, front_h - 4), "slate_stone", 2, notch=5)
        c.HL(x + 3, y + top_h + 3, max(3, lw // 2), "slate_stone", 3)
        c.line(mid_x - 1, y + top_h + 1, mid_x - 3, y + h - 2, "slate_stone", 0)
        c.line(mid_x, y + top_h + 2, mid_x - 2, y + h - 2, "slate_stone", 1)
        pad(c, x + w - 6, y + top_h + 2, 5, max(3, front_h - 3), "slate_stone", 0, notch=2)
    c.HL(x + 3, y + h - 1, max(4, w - 6), "slate_stone", 0)

    mx, mw = (x + 2) if moss_left else (mid_x - 2), max(6, w // 3)
    pad(c, mx, y + 1, mw, 4, "moss_olive", 3, notch=5)
    pad(c, mx + 1, y, max(4, mw - 2), 3, "moss_olive", 4, notch=3)
    c.R(mx + 2, y + 1, 3, 2, "moss_olive", 5)


def polish_canvas(c: MaterialCanvas, pinhole_max_y: int) -> None:
    """Close accidental 1px interior pinholes and merge any isolated 1px single-tone pixel into >=2px clusters."""
    for _ in range(2):
        fills = []
        for y in range(1, min(c.h - 1, pinhole_max_y)):
            for x in range(1, c.w - 1):
                if not c.on(x, y):
                    valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                    if len(valid) >= 3:
                        best = max(set(valid), key=valid.count)
                        fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            c.P(x, y, mat, t)

    for _ in range(2):
        updates = []
        for y in range(c.h):
            for x in range(c.w):
                cur = c.get(x, y)
                if cur is None:
                    continue
                valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                if not valid:
                    updates.append((x, y, "", -1))
                    continue
                nbs = [g for ox in (-1, 0, 1) for oy in (-1, 0, 1) if (ox or oy) and (g := c.get(x + ox, y + oy)) is not None]
                if not any(g == cur for g in nbs) and len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, None if t < 0 else mat, max(0, t))


def build_cherry_glade(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-cherry-glade (96x64, 6x4): Two blooming mountain sakuras + deep-green back oak + petal drift."""
    c = MaterialCanvas(96, 64, ramps)

    # 1. Undulating Staggered 3/4 Spring Woodland Glade Mound (scalloped Y-depth pads, zero straight bar)
    pad(c, 36, 48, 30, 6, "moss_olive", 2, notch=15)
    pad(c, 39, 48, 22, 4, "moss_olive", 3, notch=15)
    pad(c, 42, 48, 11, 3, "moss_olive", 4, notch=3)
    pad(c, 10, 52, 34, 6, "lush_green", 2, notch=15)
    pad(c, 13, 51, 26, 5, "lush_green", 3, notch=15)
    pad(c, 15, 51, 12, 3, "lush_green", 4, notch=3)
    pad(c, 53, 53, 33, 6, "lush_green", 2, notch=15)
    pad(c, 56, 52, 26, 5, "lush_green", 3, notch=15)
    pad(c, 62, 52, 13, 3, "lush_green", 4, notch=3)
    pad(c, 12, 57, 72, 2, "lush_green", 1, notch=12)
    draw_granite_terrace(c, 41, 51, 13, 3, 4, seed=17, moss_left=True)

    # 2. BACK-CENTER DEEP-GREEN OAK (staggered highest in Y-depth: cx=53, trunk base y=51, crown y=3..33)
    crown_tuft_lobe(c, 62, 22, 10, 7, mat="oak_foliage", seed=11, tone_shift=-1, sun_crown=False, lower_skirt=True)
    draw_cyl_limb(c, [(53, 51, 4.4), (53, 43, 3.8), (52, 35, 3.3)], mat="oak_bark", seed=13)
    draw_cyl_limb(c, [(50, 48, 2.8), (45, 52, 2.0)], mat="oak_bark", seed=15)
    draw_cyl_limb(c, [(55, 48, 2.8), (61, 52, 2.0)], mat="oak_bark", lit_bias=-1, seed=17)
    draw_cyl_limb(c, [(51, 36, 2.7), (45, 28, 2.1)], mat="oak_bark", seed=19)
    draw_cyl_limb(c, [(53, 35, 2.6), (53, 25, 2.1)], mat="oak_bark", seed=21)
    draw_cyl_limb(c, [(54, 36, 2.5), (61, 28, 2.0)], mat="oak_bark", lit_bias=-1, seed=23)
    c.R(52, 40, 2, 3, "oak_bark", 0)

    crown_tuft_lobe(c, 44, 24, 9, 6, mat="oak_foliage", seed=29, lower_skirt=True)
    crown_tuft_lobe(c, 56, 25, 10, 6, mat="oak_foliage", seed=31, tone_shift=-1, sun_crown=False, lower_skirt=True)
    crown_tuft_lobe(c, 64, 16, 10, 7, mat="oak_foliage", seed=37, sun_crown=False, lower_skirt=False)
    crown_tuft_lobe(c, 44, 15, 10, 7, mat="oak_foliage", seed=41, lower_skirt=False)
    crown_tuft_lobe(c, 54, 16, 11, 7, mat="oak_foliage", seed=43, lower_skirt=False)
    crown_tuft_lobe(c, 51, 9, 11, 6, mat="oak_foliage", seed=47, lower_skirt=False)
    for tx, ty in ((45, 5), (52, 4), (38, 11)):
        pad(c, tx, ty, 5, 3, "oak_foliage", 5, notch=3)

    # 3. Cast deep 3/4 overlap shadow onto the Oak's left flank behind Mid-Left Blooming Mountain Sakura #1
    cast_overlap_crevice(c, 37, 25, 10, 14, mats=("oak_foliage", "oak_bark"))

    # 4. MID-LEFT TALL BLOOMING MOUNTAIN SAKURA #1 (staggered forward-left: cx=27, base y=56, crown y=7..38)
    crown_tuft_lobe(c, 35, 28, 9, 6, mat="cherry_pink", seed=53, tone_shift=-1, sun_crown=False, lower_skirt=True)
    draw_cyl_limb(c, [(27, 56, 4.1), (26, 48, 3.5), (25, 39, 3.0)], mat="red_cedar", lenticels=True, seed=59)
    draw_cyl_limb(c, [(24, 53, 2.7), (18, 57, 2.0), (13, 58, 1.5)], mat="red_cedar", seed=61)
    draw_cyl_limb(c, [(27, 54, 2.5), (26, 58, 1.8)], mat="red_cedar", seed=63)
    draw_cyl_limb(c, [(29, 53, 2.6), (36, 56, 1.9)], mat="red_cedar", lit_bias=-1, seed=67)
    draw_cyl_limb(c, [(24, 40, 2.5), (16, 33, 2.0), (11, 28, 1.6)], mat="red_cedar", seed=71)
    draw_cyl_limb(c, [(25, 39, 2.4), (24, 29, 1.9)], mat="red_cedar", seed=73)
    draw_cyl_limb(c, [(27, 40, 2.4), (35, 33, 1.9)], mat="red_cedar", lit_bias=-1, seed=79)

    crown_tuft_lobe(c, 13, 30, 9, 6, mat="cherry_pink", seed=83, lower_skirt=True)
    crown_tuft_lobe(c, 26, 31, 10, 6, mat="cherry_pink", seed=89, tone_shift=-1, sun_crown=False, lower_skirt=True)
    crown_tuft_lobe(c, 36, 22, 9, 6, mat="cherry_pink", seed=97, lower_skirt=False)
    crown_tuft_lobe(c, 13, 21, 9, 7, mat="cherry_pink", seed=101, lower_skirt=False)
    crown_tuft_lobe(c, 25, 22, 11, 7, mat="cherry_pink", seed=103, lower_skirt=False)
    crown_tuft_lobe(c, 19, 14, 10, 6, mat="cherry_pink", seed=107, lower_skirt=False)
    crown_tuft_lobe(c, 28, 14, 9, 6, mat="cherry_pink", seed=109, lower_skirt=False)
    c.R(21, 26, 2, 2, "red_cedar", 2)
    c.R(29, 24, 2, 2, "red_cedar", 1)
    for tx, ty, tw in ((15, 9, 6), (23, 8, 6), (7, 16, 5), (15, 16, 5)):
        pad(c, tx, ty, tw, 3, "cherry_pink", 5, notch=3)

    # 5. Cast deep 3/4 overlap shadow onto Oak's lower-right behind Foreground-Right Mountain Sakura #2
    cast_overlap_crevice(c, 64, 33, 10, 12, mats=("oak_foliage", "oak_bark"))

    # 6. FOREGROUND-RIGHT LEANING BLOOMING SAKURA #2 (closest Y-depth: cx=70, base y=58, crown y=20..44)
    draw_cyl_limb(c, [(69, 58, 3.4), (71, 51, 2.9), (73, 43, 2.5)], mat="red_cedar", lenticels=True, seed=113)
    draw_cyl_limb(c, [(67, 55, 2.2), (62, 58, 1.6)], mat="red_cedar", seed=127)
    draw_cyl_limb(c, [(71, 55, 2.3), (77, 58, 1.7), (82, 59, 1.4)], mat="red_cedar", lit_bias=-1, seed=131)
    draw_cyl_limb(c, [(72, 44, 2.1), (66, 38, 1.7)], mat="red_cedar", seed=137)
    draw_cyl_limb(c, [(74, 44, 2.0), (81, 38, 1.6)], mat="red_cedar", lit_bias=-1, seed=139)

    crown_tuft_lobe(c, 81, 37, 9, 6, mat="cherry_pink", seed=149, tone_shift=-1, sun_crown=False, lower_skirt=True)
    crown_tuft_lobe(c, 68, 37, 9, 6, mat="cherry_pink", seed=151, lower_skirt=True)
    crown_tuft_lobe(c, 80, 29, 9, 6, mat="cherry_pink", seed=157, lower_skirt=False)
    crown_tuft_lobe(c, 68, 28, 9, 6, mat="cherry_pink", seed=163, lower_skirt=False)
    crown_tuft_lobe(c, 74, 25, 9, 6, mat="cherry_pink", seed=167, lower_skirt=False)
    c.R(72, 36, 2, 2, "red_cedar", 2)
    for tx, ty in ((64, 23), (71, 20), (61, 32)):
        pad(c, tx, ty, 5, 3, "cherry_pink", 5, notch=3)

    # 7. Flat 2:1 Foreshortened Stepped Sakura Petal Drift Mats & Spring Grass Tufts on Glade Floor
    for gx, gy in ((19, 53), (33, 52), (58, 53), (74, 54)):
        pad(c, gx, gy, 4, 2, "lush_green", 5, notch=3)
    petal_drifts = [
        (15, 55, 4, 4, 5), (29, 56, 5, 3, 4), (35, 53, 4, 4, 5),
        (54, 54, 5, 4, 5), (61, 57, 4, 3, 4), (76, 56, 4, 3, 4),
    ]
    for px, py, pw, tb, th in petal_drifts:
        c.HL(px, py + 1, pw, "cherry_pink", tb)
        c.HL(px + 1, py, max(2, pw - 1), "cherry_pink", th)

    polish_canvas(c, pinhole_max_y=55)
    c.foot_shadow(11, 59, 31, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(41, 58, 18, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(60, 59, 25, h=2, mat="oak_foliage", t=0)
    return c


def draw_geumgang_redpine(
    c: MaterialCanvas,
    trunk_pts: Sequence[tuple[float, float, float]],
    roots: Sequence[Sequence[tuple[float, float, float]]],
    boughs: Sequence[Sequence[tuple[float, float, float]]],
    plates: Sequence[tuple[int, int, int, int, bool]],
    *,
    seed: int,
) -> None:
    """Sculpt one sinuous 3/4 Korean Geumgang Red-Bark Pine (terracotta/red_cedar bark + horizontal pine_teal plates)."""
    for r_idx, r_pts in enumerate(roots):
        draw_cyl_limb(c, r_pts, mat="terracotta", shade_mat="red_cedar", lit_bias=(-1 if r_idx % 2 else 0), seed=seed + r_idx * 5)
    draw_cyl_limb(c, trunk_pts, mat="terracotta", shade_mat="red_cedar", seed=seed + 11)
    for b_idx, b_pts in enumerate(boughs):
        draw_cyl_limb(c, b_pts, mat="terracotta", shade_mat="red_cedar", lit_bias=(-1 if b_idx == 1 else 0), seed=seed + 23 + b_idx * 7)
    for p_idx, (px, py, hw, hh, sun_top) in enumerate(plates):
        pine_bough_plate(c, px, py, hw, hh, seed=seed + 41 + p_idx * 13, sun_top=sun_top)


def build_redpine_crag(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-redpine-crag (80x80, 5x5): Three staggered 3/4 Geumgang red-bark pines on stepped mossy granite crag."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Stepped Multi-Terrace 3/4 Mossy Granite Cliff Boulder (3 distinct heights, each ~40% visible 3/4 top slab!)
    draw_granite_terrace(c, 21, 38, 37, 8, 12, seed=11, moss_left=True)
    draw_granite_terrace(c, 8, 49, 31, 9, 15, seed=29, moss_left=True)
    draw_granite_terrace(c, 37, 54, 35, 9, 12, seed=47, moss_left=False)
    draw_granite_terrace(c, 25, 61, 22, 6, 9, seed=61, moss_left=True)

    # 2. PINE #1 — Tallest Upper-Center Crag Patriarch Geumgang Red Pine (anchored on high terrace at y=43)
    draw_geumgang_redpine(
        c,
        trunk_pts=[(40, 43, 4.0), (38, 34, 3.5), (41, 25, 3.0), (39, 16, 2.4)],
        roots=[
            [(38, 42, 2.6), (31, 45, 2.0), (27, 48, 1.5)],
            [(42, 42, 2.5), (49, 45, 1.9), (53, 49, 1.4)],
        ],
        boughs=[
            [(39, 26, 2.3), (29, 20, 1.8)],
            [(41, 24, 2.2), (52, 20, 1.7)],
            [(39, 17, 2.0), (34, 11, 1.6)],
        ],
        plates=[
            (29, 19, 10, 5, True),
            (52, 19, 11, 5, False),
            (43, 13, 12, 5, True),
            (35, 8, 11, 5, True),
        ],
        seed=101,
    )
    c.R(38, 17, 3, 2, "terracotta", 4)
    c.P(40, 18, "red_cedar", 1)

    # 3. PINE #2 — Mid-Left Windswept Crag Red Pine (anchored at mid-left shelf y=54, roots gripping cliff bevel!)
    draw_geumgang_redpine(
        c,
        trunk_pts=[(22, 54, 3.3), (19, 46, 2.8), (16, 39, 2.4), (18, 33, 2.0)],
        roots=[
            [(20, 53, 2.2), (14, 57, 1.7), (12, 62, 1.4)],
            [(24, 53, 2.2), (29, 57, 1.7)],
        ],
        boughs=[
            [(17, 41, 1.9), (10, 37, 1.5)],
            [(18, 36, 1.8), (26, 33, 1.5)],
        ],
        plates=[
            (12, 37, 9, 5, True),
            (25, 33, 8, 4, False),
            (17, 29, 9, 4, True),
        ],
        seed=211,
    )
    c.R(17, 34, 2, 2, "terracotta", 4)

    # 4. PINE #3 — Lower-Right Bonsai-Sway Young Crag Red Pine (anchored lowest/closest at y=59, sweeping right)
    draw_geumgang_redpine(
        c,
        trunk_pts=[(56, 59, 3.1), (59, 52, 2.6), (62, 45, 2.2), (60, 39, 1.8)],
        roots=[
            [(54, 58, 2.1), (48, 62, 1.6), (46, 66, 1.3)],
            [(58, 58, 2.1), (65, 62, 1.6)],
        ],
        boughs=[
            [(61, 47, 1.8), (69, 44, 1.5)],
            [(60, 42, 1.7), (52, 39, 1.5)],
        ],
        plates=[
            (67, 44, 9, 4, False),
            (53, 40, 8, 4, True),
            (61, 35, 10, 5, True),
        ],
        seed=307,
    )
    c.R(60, 41, 2, 2, "terracotta", 4)

    for mx, my, mw in ((15, 54, 5), (34, 43, 6), (50, 59, 5), (30, 62, 6)):
        pad(c, mx, my, mw, 2, "moss_olive", 4, notch=1)
        c.HL(mx + 1, my, max(2, mw - 2), "moss_olive", 5)

    polish_canvas(c, pinhole_max_y=73)
    c.foot_shadow(9, 73, 18, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(25, 75, 23, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(46, 74, 24, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in (
        ("bd-eco-grove-cherry-glade", build_cherry_glade),
        ("bd-eco-grove-redpine-crag", build_redpine_crag),
    ):
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
