#!/usr/bin/env python3
"""BD_ECO variant micro-batch bd_eco_b101 generator (OPRN v5 + Derek Yu v3.1 craft).

Generates distinct sibling individual variants (-v2 & -v3) for:
  - bd-eco-tree-cherry-wild    (48x64, 3x4, cells (0,2) & (2,2) transparent)
  - bd-eco-tree-wisteria-drape (64x64, 4x4, all 16 cells occupied)
  - bd-eco-tree-pine-layered   (48x64, 3x4, all 12 cells occupied)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

ECO_ROOT = REPO_ROOT / "tiledata/beodeul-forest-ecosystem"
PALETTE_PATH = ECO_ROOT / "palette_beodeul_ecosystem_v2.json"
OUT_DIR = ECO_ROOT / "bd_eco_b101/pieces"


def rmax(mc: MaterialCanvas, mat: str) -> int:
    return mc.ramp_len(mat) - 1


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px stepped pixel leaf/blossom/needle cluster (zero 1px confetti)."""
    tone = max(0, min(rmax(mc, mat), t))
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, tone)


def draw_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat: str = "red_cedar",
    lit_bias: int = 0,
    dark_right: bool = True,
    max_cap: int | None = None,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk/bough/root segment."""
    hi = min(rmax(mc, mat), max_cap) if max_cap is not None else rmax(mc, mat)
    top_lit, mid_lit, mid_shd = max(2, hi - 1), max(1, hi - 2), max(1, hi - 3)
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.68)), int(math.ceil(cy + rad * 0.68))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx, ny = (px - cx) / max(1.0, rad), (py - cy) / max(0.8, rad * 0.72)
                    if nx * nx + ny * ny > 1.06:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py // 4) + (px // 2)) % 3
                    if rel < 0.28:
                        tone = top_lit + lit_bias
                    elif rel < 0.60:
                        tone = (top_lit if plate == 0 and rel < 0.44 else mid_lit) + lit_bias
                    elif rel < 0.84:
                        tone = mid_shd + min(0, lit_bias)
                    else:
                        tone = 0 if dark_right else 1
                    mc.P(px, py, mat, max(0, min(hi, tone)))


def sculpt_canopy_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str,
    seed: int,
    tone_shift: int = 0,
    crevice_top: bool = False,
    sun_crown: bool = True,
    max_y_clip: int | None = None,
) -> None:
    """Sculpt a jagged stepped 3/4 Keyaki/blossom/leaf lobe from overlapping tuft blocks."""
    hi = rmax(mc, mat)
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 3),
        (-2, 0, rx * 2 - 4, ry * 2 - 1),
        (-rx // 2 + 1, -ry // 2 + 2, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, rx - 1, ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, ry - 1),
        (rx // 2 - 1, ry // 2 - 1, rx, ry - 1),
        (-rx + 2, -1, 5, max(3, ry - 1)),
        (rx - 2, 1, 5, max(3, ry - 1)),
        (-1, -ry + 2, max(4, rx), 4),
        (1, ry - 2, max(4, rx), 4),
    ]
    y_limit = mc.h - 2 if max_y_clip is None else min(mc.h - 2, max_y_clip)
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
                if 1 <= px < mc.w - 1 and 1 <= py <= y_limit:
                    lobe_pts.add((px, py))
    if not lobe_pts:
        return

    if crevice_top:
        for px, py in lobe_pts:
            if (px, py - 1) not in lobe_pts and mc.on(px, py - 1):
                g = mc.get(px, py - 1)
                if g and g[0] == mat:
                    mc.P(px, py - 1, mat, max(1, g[1] - (1 if g[1] >= hi - 1 else 2)))
            if (px - 1, py) not in lobe_pts and mc.on(px - 1, py) and py > cy - 1:
                g = mc.get(px - 1, py)
                if g and g[0] == mat:
                    mc.P(px - 1, py, mat, max(1, g[1] - 1))

    for px, py in lobe_pts:
        nx = ((px // 3) * 3 + 1 - cx) / max(1.0, float(rx))
        ny = ((py // 2) * 2 + 1 - cy) / max(1.0, float(ry))
        jag = (((px + seed) // 3) * 2 + (py // 2)) % 3
        score = -0.56 * nx - 0.82 * ny + (jag - 1) * 0.16
        if score > 0.54:
            t = hi if sun_crown else hi - 1
        elif score > 0.16:
            t = hi - 1
        elif score > -0.22:
            t = max(2, hi - 2)
        elif score > -0.58:
            t = max(1, hi - 3)
        else:
            t = 1
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 17, scale=3, amt=0.25)
        tone = max(1, min(hi, ct))
        is_bot, is_rt = (px, py + 1) not in lobe_pts, (px + 1, py) not in lobe_pts
        is_top, is_lf = (px, py - 1) not in lobe_pts, (px - 1, py) not in lobe_pts
        if (is_bot and ny > 0.30) or (is_rt and nx > 0.38 and ny > -0.05):
            tone = 0 if (ny > 0.62 or (nx > 0.62 and ny > 0.24)) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.22 and ny <= 0.22:
            tone = max(tone, (hi - 1) if sun_crown else max(2, hi - 2))
        mc.P(px, py, mat, tone)

    tuft_specs = [
        (-rx // 2 + 2, -ry // 2 + 1, 5, 3, min(hi, hi + tone_shift)),
        (-1, -ry // 2, 5, 3, min(hi, hi + tone_shift)),
        (-rx // 2 + 1, 0, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (2, -1, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (-1, 2, 5, 3, max(2, min(hi - 1, hi - 2 + tone_shift))),
        (rx // 2 - 1, 2, 4, 3, max(1, min(hi - 2, hi - 3 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tuft_specs):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in lobe_pts and (max_y_clip is None or ty + th // 2 <= max_y_clip):
            paint_tuft(mc, tx, ty, tw, th, mat, tt, shape=seed + idx)
            if 2 <= tt <= hi - 1 and (tx + 1, ty + 2) in lobe_pts and (max_y_clip is None or ty + 3 <= max_y_clip):
                paint_tuft(mc, tx + 1, ty + 2, 4, 2, mat, max(1, tt - 1), shape=idx)


def draw_wisteria_raceme(
    mc: MaterialCanvas,
    x_top: int,
    y_top: int,
    width: int,
    length: int,
    *,
    sway: float,
    top_tone: int,
    bot_tone: int,
    seed: int,
    crevice_left: bool = False,
    dark_right: bool = False,
) -> None:
    """Sculpt a pendulous 3-6px tapered wisteria flower raceme cluster (chunky 2-3px floret tiers)."""
    mat = "wisteria_violet"
    hi = rmax(mc, mat)
    for dy in range(length):
        v = dy / max(1.0, float(length - 1))
        shift_x = int(round(sway * (v ** 1.3)))
        cur_w = (
            2
            if dy > length - 4
            else (max(3, width - 2) if dy > length * 0.62 else (max(3, width - 1) if dy > length * 0.32 else width))
        )
        x0, py = x_top + shift_x + (width - cur_w) // 2, y_top + dy
        if not (1 <= py < mc.h - 2):
            continue
        tier = (dy // 3 + seed) % 3
        grad = round(top_tone + (bot_tone - top_tone) * v)
        for dx in range(cur_w):
            px = x0 + dx
            if not (1 <= px < mc.w - 1):
                continue
            tone = grad + (1 if (tier == 0 and dx < cur_w - 1 and v < 0.78) else (-1 if tier == 2 and dx > 0 else 0))
            if dx == 0 and crevice_left and dy > 2:
                tone = min(tone, max(1, grad - 1))
            elif dx == 0 and top_tone >= 5 and v < 0.55:
                tone = min(hi, tone + 1)
            if dx == cur_w - 1 and (dark_right or cur_w >= 4):
                tone = max(0 if (dark_right and v > 0.42) else 1, tone - 1)
            mc.P(px, py, mat, max(0, min(hi, tone)))


def draw_tuft_fan(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    top_t: int = 5,
    upper_t: int = 4,
    mid_t: int = 3,
    low_t: int = 2,
    shade_t: int = 1,
    deep_t: int = 0,
    mat: str = "oak_foliage",
    notch_seed: int = 0,
    sun_left: bool = True,
) -> None:
    """Sculpt a stepped horizontal pine-needle fan cluster matching bd-eco-tree-pine-layered."""
    w, h = max(6, int(w)), max(5, int(h))
    for dy in range(h):
        if dy == 0:
            inset_l, inset_r = max(2, w // 4), max(2, w // 4 + (notch_seed % 2))
        elif dy == 1:
            inset_l, inset_r = max(1, w // 7), max(1, w // 6)
        elif dy == h - 2:
            inset_l, inset_r = 1, 1
        elif dy == h - 1:
            inset_l, inset_r = max(2, w // 5), max(2, w // 6)
        else:
            band = (dy + notch_seed) // 2
            inset_l = 0 if (band % 2 == 0) else 1
            inset_r = 0 if ((band + 1) % 2 == 0) else 1

        x0, x1 = x + inset_l, x + w - inset_r
        span = x1 - x0
        if span < 2:
            continue

        rel_y = dy / float(max(1, h - 1))
        for dx in range(span):
            px, py = x0 + dx, y + dy
            rel_x = dx / float(max(1, span - 1))
            finger = ((dx + notch_seed * 2) // 3) % 3

            if dy == 0:
                t = top_t if (sun_left and 0.12 <= rel_x <= 0.58) else upper_t
                if rel_x > 0.78:
                    t = mid_t
            elif rel_y < 0.36:
                base = top_t if (sun_left and rel_x < 0.44 and finger != 2) else upper_t
                if rel_x > 0.72:
                    base = mid_t
                _, ct = tex_cluster(px, py, mat, base, s=17 + notch_seed, scale=3, amt=0.24)
                t = max(mid_t, min(top_t, ct))
            elif rel_y < 0.68:
                if sun_left and rel_x < 0.26 and finger == 0:
                    t = upper_t
                elif rel_x < 0.62:
                    t = mid_t if (finger != 2) else low_t
                else:
                    t = low_t if (rel_x < 0.84) else shade_t
            elif dy < h - 1:
                if sun_left and rel_x < 0.24:
                    t = low_t
                elif rel_x < 0.66:
                    t = shade_t if (finger != 0) else low_t
                else:
                    t = deep_t if (rel_x > 0.80) else shade_t
            else:
                seg = ((dx + notch_seed) // 3) % 4
                if seg == 3 and span >= 8 and 2 <= dx <= span - 3:
                    continue
                t = shade_t if (sun_left and rel_x < 0.30) else deep_t

            c.P(px, py, mat, t)


def draw_pine_tier(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    bright: int = 5,
    shade_shift: int = 0,
    seed: int = 0,
) -> None:
    """Build one multi-lobed 3/4 horizontal pine cloud-pad from 5 overlapping stepped tuft fans."""
    t_top = max(3, min(5, bright + shade_shift))
    t_up = max(3, min(4, 4 + shade_shift))
    t_mid = max(2, min(3, 3 + shade_shift))
    t_low = max(1, min(2, 2 + shade_shift))
    t_shd, t_deep = 1, 0
    w_main, h_main = rx * 2, max(6, ry * 2)

    draw_tuft_fan(
        c, cx - rx // 5, cy - ry + 1, max(7, int(w_main * 0.65)), max(5, int(h_main * 0.78)),
        top_t=t_up, upper_t=t_mid, mid_t=t_low, low_t=t_shd, shade_t=t_shd, deep_t=t_deep,
        notch_seed=seed + 1, sun_left=False,
    )
    draw_tuft_fan(
        c, cx - rx, cy - ry // 3, max(7, int(w_main * 0.62)), max(5, int(h_main * 0.78)),
        top_t=t_top, upper_t=t_up, mid_t=t_mid, low_t=t_low, shade_t=t_shd, deep_t=t_deep,
        notch_seed=seed + 2, sun_left=True,
    )
    draw_tuft_fan(
        c, cx - rx // 7, cy - ry // 4, max(7, int(w_main * 0.60)), max(5, int(h_main * 0.80)),
        top_t=t_up, upper_t=t_mid, mid_t=t_low, low_t=t_shd, shade_t=t_shd, deep_t=t_deep,
        notch_seed=seed + 3, sun_left=False,
    )
    c.R(cx - 1, cy + max(1, ry // 3), max(3, rx // 2), 2, "oak_foliage", t_shd)
    c.R(cx + 1, cy + max(1, ry // 3) + 1, max(2, rx // 3), 1, "oak_foliage", t_deep)
    draw_tuft_fan(
        c, cx - int(rx * 0.76), cy - ry, max(7, int(w_main * 0.72)), max(5, int(h_main * 0.78)),
        top_t=t_top, upper_t=t_up, mid_t=t_mid, low_t=t_low, shade_t=t_shd, deep_t=t_deep,
        notch_seed=seed + 4, sun_left=True,
    )
    crest_w = max(3, int(rx * 0.62))
    c.R(cx - int(rx * 0.52), cy - ry + 1, crest_w, 2, "oak_foliage", t_top)
    c.R(cx - int(rx * 0.36), cy - ry + 3, max(3, crest_w - 1), 1, "oak_foliage", t_up)


def draw_wood_limb(
    c: MaterialCanvas, pts: Sequence[tuple[float, float, float]], *, mat: str = "oak_bark", seed: int = 0
) -> None:
    """Draw a chunky >=2-9px 3D furrowed pine trunk, crooked bough, or gripping root (tones 0..3)."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        dx_seg, dy_seg = x1 - x0, y1 - y0
        steps = max(1, int(math.ceil(max(abs(dx_seg), abs(dy_seg)) * 1.6)))
        horiz = abs(dx_seg) > abs(dy_seg) * 1.15

        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy = x0 + dx_seg * u, y0 + dy_seg * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            if horiz:
                y_start, px = int(round(cy)) - half, int(round(cx))
                for k in range(w):
                    py = y_start + k
                    if k == 0:
                        t = 3 if (w >= 3 and ((px // 3 + seed) % 3 != 2)) else 2
                    elif k == w - 1:
                        t = 0
                    elif k == 1 and w >= 4:
                        t = 2
                    else:
                        t = 1
                    c.P(px, py, mat, t)
                    c.P(px + 1, py, mat, t)
            else:
                x_start, py = int(round(cx)) - half, int(round(cy))
                for k in range(w):
                    px = x_start + k
                    rel = k / float(max(1, w - 1))
                    plate = ((py + k * 2 + seed) // 3) % 4
                    if k == 0:
                        t = 3 if (w >= 4 and plate != 3) else 2
                    elif k == w - 1:
                        t = 0
                    elif rel < 0.42:
                        t = 3 if (w >= 6 and plate == 0) else 2
                    elif rel < 0.72:
                        t = 0 if (w >= 6 and k == (w // 2) and ((py + seed) // 3) % 2 == 0) else 1
                    else:
                        t = 1 if (plate == 1 and k < w - 2) else 0
                    c.P(px, py, mat, t)


def sculpt_root_stone(
    mc: MaterialCanvas, x0: int, y0: int, w: int, h: int, *, moss_mat: str = "moss_olive"
) -> None:
    """Sculpt a compact 3/4 beveled slate root stone (~42% sunlit top plane + shaded front + moss cap)."""
    top_h = max(2, int(round(h * 0.44)))
    for dy in range(h):
        for dx in range(w):
            if (dy == 0 or dy == h - 1) and (dx == 0 or dx == w - 1):
                continue
            if dy == 0 and w >= 7 and (dx == 1 or dx == w - 2):
                continue
            if dy < top_h:
                tone = 4 if dx < w * 0.62 else 3
            else:
                tone = 2 if dx < w * 0.48 else (1 if dx < w * 0.78 else 0)
            mc.P(x0 + dx, y0 + dy, "slate_stone", tone)
    paint_tuft(mc, x0 + max(2, w // 3), y0 + 1, min(5, max(3, w - 2)), 2, moss_mat, 4, shape=1)
    paint_tuft(mc, x0 + max(3, w // 2), y0 + 2, min(4, max(3, w - 3)), 2, moss_mat, 3, shape=2)


def scatter_petal_clusters(mc: MaterialCanvas, clusters: list[tuple[int, int, int, str, int]]) -> None:
    for x, y, w, mat, tone in clusters:
        mc.R(x, y, max(2, w), 1, mat, tone)
        if w >= 3:
            mc.R(x + 1, y + 1, w - 1, 1, mat, max(1, tone - 1))


def polish_canvas(mc: MaterialCanvas, max_pinhole_y: int) -> None:
    """Close enclosed 1px pinholes and eliminate accidental 1px single-tone confetti."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(max_pinhole_y, mc.h - 1)):
            for x in range(1, mc.w - 1):
                if not mc.on(x, y):
                    nbs = [
                        g
                        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                        if (g := mc.get(x + ox, y + oy)) is not None
                    ]
                    if len(nbs) >= 3:
                        b = max(set(nbs), key=nbs.count)
                        fills.append((x, y, b[0], b[1]))
        for x, y, mat, t in fills:
            mc.P(x, y, mat, t)
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                nbs = [
                    g
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if (g := mc.get(x + ox, y + oy)) is not None
                ]
                if not nbs:
                    mc.P(x, y, None)
                elif cur not in nbs and len(nbs) >= 3:
                    b = max(set(nbs), key=nbs.count)
                    updates.append((x, y, b[0], b[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def clean_single_speckles(c: MaterialCanvas) -> None:
    """Eliminate any accidental 1px isolated alpha pixel or 1px single-tone confetti island."""
    for y in range(c.h):
        for x in range(c.w):
            if c.on(x, y) and not any(c.on(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                c.P(x, y, None)

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            cur = snap[y][x]
            if cur is None:
                continue
            nbrs = [snap[y + oy][x + ox] for ox in (-1, 0, 1) for oy in (-1, 0, 1) if (ox or oy)]
            if any(n == cur for n in nbrs):
                continue
            orth = [
                snap[y + oy][x + ox]
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                if snap[y + oy][x + ox] is not None
            ]
            if len(orth) >= 3:
                best = max(set(orth), key=orth.count)
                c.P(x, y, best[0], best[1])


def save_with_base_cell_mask(mc: MaterialCanvas, base_rel_png: str, out_path: Path) -> None:
    """Enforce basePng 16x16 cell mask so kitLook.ts fitsWhereBaseFits passes 100%."""
    base_im = Image.open(ECO_ROOT / base_rel_png).convert("RGBA")
    base_arr = np.array(base_im)
    bw, bh = base_im.size
    assert (mc.w, mc.h) == (bw, bh), f"Size mismatch: {(mc.w, mc.h)} != {(bw, bh)}"
    cw, ch = bw // 16, bh // 16

    for ry in range(ch):
        for rx in range(cw):
            if base_arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, 3].max() == 0:
                for py in range(ry * 16, (ry + 1) * 16):
                    for px in range(rx * 16, (rx + 1) * 16):
                        mc.P(px, py, None)

    mc.save(out_path)

    out_im = Image.open(out_path).convert("RGBA")
    out_arr = np.array(out_im)
    for ry in range(ch):
        for rx in range(cw):
            base_has = base_arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, 3].max() > 0
            if not base_has:
                out_arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, :] = 0
            out_has = out_arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, 3].max() > 0
            assert out_has == base_has, f"{out_path.name} cell ({rx},{ry}) occupancy {out_has} != base {base_has}"
    Image.fromarray(out_arr, "RGBA").save(out_path)


def build_cherry_wild_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64 (3x4) sibling B: S-curved mountain sakura leaning to a high sunlit right-center blossom peak.

    Respects base cell mask [[1,1,1],[1,1,1],[0,1,0],[1,1,1]]: outer columns clear in y=32..47!
    """
    mc = MaterialCanvas(48, 64, ramps)
    sculpt_canopy_lobe(mc, 22, 22, 10, 6, mat="cherry_pink", seed=11, tone_shift=-1, sun_crown=False, max_y_clip=31)

    # S-curved trunk stays inside x=17..29 throughout y=32..47, flaring into roots in y>=49
    draw_limb(mc, [(26, 53, 2.5), (31, 57, 2.0), (35, 58, 1.5)], mat="red_cedar", lit_bias=-1, max_cap=5)
    draw_limb(mc, [(24, 58, 4.2), (22, 50, 3.7), (21, 42, 3.3), (24, 34, 3.0)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(21, 53, 2.7), (16, 58, 2.0), (12, 59, 1.5)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(24, 55, 2.3), (25, 59, 1.8)], mat="red_cedar", lit_bias=-1, max_cap=5)
    # Upper boughs spread above y=31
    draw_limb(mc, [(23, 33, 2.5), (15, 27, 2.0), (10, 23, 1.6)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(25, 33, 2.5), (27, 23, 2.0)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(26, 33, 2.4), (33, 27, 2.0), (38, 23, 1.6)], mat="red_cedar", lit_bias=-1, max_cap=5)
    mc.R(19, 46, 3, 1, "red_cedar", 5)
    mc.R(19, 40, 3, 1, "red_cedar", 5)
    mc.R(22, 36, 3, 1, "red_cedar", 4)
    paint_tuft(mc, 29, 57, 5, 2, "moss_olive", 3, shape=2)
    paint_tuft(mc, 19, 58, 4, 2, "moss_olive", 4, shape=1)

    for cx, cy, rx, ry, sd, ts, sun in (
        (36, 24, 9, 6, 17, -1, False),
        (12, 23, 9, 6, 23, 0, True),
        (14, 15, 9, 6, 31, 0, True),
        (35, 15, 9, 6, 39, 0, False),
        (28, 9, 11, 6, 47, 0, True),
        (23, 18, 10, 6, 55, 0, True),
        (24, 26, 8, 5, 63, -1, False),
    ):
        sculpt_canopy_lobe(
            mc, cx, cy, rx, ry, mat="cherry_pink", seed=sd, tone_shift=ts, crevice_top=True, sun_crown=sun, max_y_clip=31
        )

    paint_tuft(mc, 29, 27, 5, 3, "lush_green", 3, shape=1)
    paint_tuft(mc, 13, 19, 4, 2, "lush_green", 4, shape=2)
    for tx, ty, tw, th in ((23, 5, 5, 3), (29, 6, 5, 3), (10, 12, 5, 3), (19, 12, 5, 3), (7, 20, 5, 3)):
        paint_tuft(mc, tx, ty, tw, th, "cherry_pink", 5, shape=tx + ty)

    polish_canvas(mc, 54)
    mc.foot_shadow(13, 59, 23, h=2, mat="oak_foliage", t=0)
    scatter_petal_clusters(
        mc,
        [
            (6, 58, 4, "cherry_pink", 5),
            (12, 61, 3, "cherry_pink", 4),
            (30, 61, 4, "cherry_pink", 5),
            (37, 58, 4, "cherry_pink", 4),
        ],
    )
    return mc


def build_cherry_wild_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64 (3x4) sibling C: high Y-forked twin-cloud mountain sakura with mossy root stone.

    Respects base cell mask [[1,1,1],[1,1,1],[0,1,0],[1,1,1]]: outer columns clear in y=32..47!
    """
    mc = MaterialCanvas(48, 64, ramps)
    sculpt_canopy_lobe(mc, 25, 22, 10, 6, mat="cherry_pink", seed=15, tone_shift=-1, sun_crown=False, max_y_clip=31)

    sculpt_root_stone(mc, 11, 54, 7, 5, moss_mat="moss_olive")
    draw_limb(mc, [(26, 53, 2.4), (31, 57, 1.9), (35, 58, 1.5)], mat="red_cedar", lit_bias=-1, max_cap=5)
    draw_limb(mc, [(24, 58, 4.3), (24, 50, 3.8), (24, 43, 3.3)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(21, 53, 2.4), (17, 57, 1.8)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(24, 55, 2.3), (25, 59, 1.8)], mat="red_cedar", lit_bias=-1, max_cap=5)
    # Narrow V-fork in y=43..32 staying strictly inside x=17..30, spreading wide above y=31!
    draw_limb(mc, [(23, 43, 2.6), (20, 34, 2.2), (13, 25, 1.8)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(25, 43, 2.5), (28, 34, 2.1), (36, 25, 1.7)], mat="red_cedar", lit_bias=-1, max_cap=5)
    mc.R(22, 48, 3, 1, "red_cedar", 5)
    mc.R(19, 37, 2, 1, "red_cedar", 5)
    mc.R(27, 38, 2, 1, "red_cedar", 4)

    for cx, cy, rx, ry, sd, ts, sun in (
        (36, 23, 9, 6, 19, -1, False),
        (12, 23, 9, 6, 27, 0, True),
        (24, 25, 8, 5, 33, -1, False),
        (13, 17, 9, 5, 37, 0, True),
        (33, 14, 10, 6, 41, 0, False),
        (24, 16, 9, 6, 49, 0, True),
        (16, 10, 10, 6, 57, 0, True),
    ):
        sculpt_canopy_lobe(
            mc, cx, cy, rx, ry, mat="cherry_pink", seed=sd, tone_shift=ts, crevice_top=True, sun_crown=sun, max_y_clip=31
        )

    paint_tuft(mc, 22, 28, 5, 3, "lush_green", 3, shape=2)
    paint_tuft(mc, 12, 27, 4, 2, "lush_green", 4, shape=1)
    paint_tuft(mc, 34, 20, 4, 2, "lush_green", 2, shape=3)
    for tx, ty, tw, th in ((12, 6, 5, 3), (18, 6, 5, 3), (8, 15, 5, 3), (29, 10, 5, 3)):
        paint_tuft(mc, tx, ty, tw, th, "cherry_pink", 5, shape=tx + ty)

    polish_canvas(mc, 54)
    mc.foot_shadow(13, 59, 23, h=2, mat="oak_foliage", t=0)
    scatter_petal_clusters(
        mc,
        [
            (6, 59, 4, "cherry_pink", 5),
            (20, 61, 3, "cherry_pink", 4),
            (32, 61, 4, "cherry_pink", 5),
            (38, 58, 4, "cherry_pink", 4),
        ],
    )
    return mc


def build_wisteria_drape_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """64x64 (4x4) sibling B: opposite-twist trunk/liana & asymmetric left-cascade wisteria waterfall."""
    mc = MaterialCanvas(64, 64, ramps)
    for x0, y0, w, ln, sw, tt, bt, sd in (
        (13, 21, 5, 25, -0.7, 3, 1, 3),
        (19, 22, 5, 26, -0.4, 2, 0, 4),
        (37, 22, 5, 20, 0.3, 2, 0, 5),
        (44, 21, 5, 23, 0.6, 2, 0, 6),
        (49, 22, 4, 21, 0.8, 1, 0, 7),
    ):
        draw_wisteria_raceme(mc, x0, y0, w, ln, sway=sw, top_tone=tt, bot_tone=bt, seed=sd, dark_right=True)

    # Opposite S-twist trunk & coiling red_cedar liana vine
    draw_limb(mc, [(36, 53, 3.0), (42, 57, 2.3), (46, 58, 1.6)], mat="oak_bark", lit_bias=-1)
    draw_limb(mc, [(33, 58, 5.2), (30, 50, 4.6), (34, 41, 4.3), (29, 33, 3.9), (27, 24, 3.4)], mat="oak_bark")
    draw_limb(mc, [(29, 54, 3.3), (23, 58, 2.5), (17, 59, 1.7)], mat="oak_bark")
    draw_limb(mc, [(33, 55, 2.7), (34, 59, 2.0)], mat="oak_bark", lit_bias=-1)
    draw_limb(mc, [(36, 56, 1.8), (28, 48, 1.9), (35, 39, 1.8), (27, 31, 1.8), (31, 24, 1.7)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(27, 28, 2.9), (18, 22, 2.4), (10, 21, 1.9)], mat="oak_bark")
    draw_limb(mc, [(30, 28, 2.9), (41, 22, 2.4), (52, 20, 1.9)], mat="oak_bark", lit_bias=-1)
    paint_tuft(mc, 36, 57, 6, 2, "moss_olive", 4, shape=2)
    paint_tuft(mc, 34, 58, 5, 2, "moss_olive", 3, shape=1)

    for cx, cy, rx, ry, sd, ts, sun in (
        (45, 14, 11, 6, 17, -1, False),
        (35, 12, 11, 6, 23, 0, True),
        (22, 10, 12, 6, 31, 0, True),
        (29, 17, 11, 5, 37, 0, True),
        (11, 16, 8, 5, 43, 0, True),
        (52, 17, 8, 5, 49, -1, False),
    ):
        sculpt_canopy_lobe(
            mc, cx, cy, rx, ry, mat="lush_green", seed=sd, tone_shift=ts, crevice_top=(sd != 17), sun_crown=sun
        )

    # Asymmetric left-heavy cathedral drape with open high arch on mid-right
    for x0, y0, w, ln, sw, tt, bt, sd, cl, dr in (
        (6, 19, 5, 26, -0.8, 6, 3, 12, False, False),
        (11, 17, 6, 30, -0.5, 6, 3, 14, True, False),
        (17, 18, 5, 28, -0.3, 5, 2, 16, True, False),
        (22, 17, 5, 23, -0.1, 5, 2, 18, True, True),
        (28, 17, 5, 14, 0.0, 5, 3, 20, False, False),
        (33, 18, 5, 13, 0.2, 4, 2, 22, True, True),
        (38, 18, 5, 18, 0.4, 4, 2, 24, True, True),
        (43, 18, 6, 24, 0.6, 4, 1, 26, True, True),
        (49, 19, 5, 27, 0.8, 3, 1, 28, True, True),
        (54, 20, 5, 21, 1.0, 3, 1, 30, True, True),
    ):
        draw_wisteria_raceme(mc, x0, y0, w, ln, sway=sw, top_tone=tt, bot_tone=bt, seed=sd, crevice_left=cl, dark_right=dr)

    for tx, ty, tw, th, tt in (
        (9, 18, 5, 3, 4),
        (17, 17, 6, 3, 4),
        (25, 17, 6, 3, 3),
        (34, 17, 6, 3, 3),
        (44, 17, 6, 3, 2),
        (53, 19, 5, 2, 2),
    ):
        paint_tuft(mc, tx, ty, tw, th, "lush_green", tt, shape=tx + ty)

    for tx, ty, tw, th in ((18, 6, 6, 3), (25, 7, 5, 3), (10, 12, 5, 3), (33, 8, 5, 2)):
        paint_tuft(mc, tx, ty, tw, th, "lush_green", 6, shape=tx)
    for tx, ty in ((8, 20), (13, 20), (19, 20), (29, 19)):
        paint_tuft(mc, tx, ty, 3, 2, "wisteria_violet", 6, shape=tx + ty)

    polish_canvas(mc, 52)
    mc.foot_shadow(17, 59, 29, h=2, mat="oak_foliage", t=0)
    scatter_petal_clusters(
        mc,
        [
            (9, 58, 4, "wisteria_violet", 5),
            (21, 60, 3, "wisteria_violet", 5),
            (41, 60, 4, "wisteria_violet", 4),
            (49, 58, 4, "wisteria_violet", 4),
        ],
    )
    return mc


def build_wisteria_drape_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """64x64 (4x4) sibling C: twin-bough forked pergola wisteria with dual chandeliers & mossy root boulder."""
    mc = MaterialCanvas(64, 64, ramps)
    for x0, y0, w, ln, sw, tt, bt, sd in (
        (13, 22, 5, 22, -0.5, 3, 1, 2),
        (19, 22, 5, 24, -0.2, 2, 0, 4),
        (40, 22, 5, 24, 0.3, 2, 0, 6),
        (46, 22, 5, 22, 0.7, 1, 0, 8),
    ):
        draw_wisteria_raceme(mc, x0, y0, w, ln, sway=sw, top_tone=tt, bot_tone=bt, seed=sd, dark_right=True)

    sculpt_root_stone(mc, 13, 53, 9, 6, moss_mat="moss_olive")
    draw_limb(mc, [(35, 53, 3.0), (41, 57, 2.3), (46, 58, 1.6)], mat="oak_bark", lit_bias=-1)
    draw_limb(mc, [(31, 58, 5.4), (31, 49, 4.7), (31, 40, 4.2)], mat="oak_bark")
    draw_limb(mc, [(27, 54, 3.0), (21, 58, 2.2)], mat="oak_bark")
    draw_limb(mc, [(32, 55, 2.7), (34, 59, 2.0)], mat="oak_bark", lit_bias=-1)
    # Wide twin pergola fork at y=40 exposing central trunk hollow
    draw_limb(mc, [(29, 40, 3.3), (22, 31, 2.8), (13, 22, 2.1)], mat="oak_bark")
    draw_limb(mc, [(33, 40, 3.2), (41, 31, 2.7), (51, 22, 2.1)], mat="oak_bark", lit_bias=-1)
    draw_limb(mc, [(28, 55, 1.8), (33, 46, 1.8), (24, 34, 1.7), (17, 24, 1.6)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(32, 45, 1.7), (39, 34, 1.7), (46, 24, 1.6)], mat="red_cedar", lit_bias=-1, max_cap=5)

    for cx, cy, rx, ry, sd, ts, sun in (
        (43, 12, 11, 6, 15, 0, False),
        (20, 11, 11, 6, 21, 0, True),
        (31, 15, 10, 5, 27, 0, True),
        (11, 17, 8, 5, 35, 0, True),
        (52, 17, 8, 5, 41, -1, False),
    ):
        sculpt_canopy_lobe(
            mc, cx, cy, rx, ry, mat="lush_green", seed=sd, tone_shift=ts, crevice_top=(sd != 15), sun_crown=sun
        )

    # Dual flower chandeliers framing the central forked bark arch
    for x0, y0, w, ln, sw, tt, bt, sd, cl, dr in (
        (6, 20, 5, 22, -0.7, 6, 3, 11, False, False),
        (11, 18, 6, 27, -0.4, 6, 3, 13, True, False),
        (17, 17, 6, 29, -0.2, 5, 2, 15, True, False),
        (23, 18, 5, 21, 0.0, 5, 2, 17, True, True),
        (28, 18, 4, 12, 0.0, 5, 3, 19, False, False),
        (33, 18, 4, 12, 0.1, 4, 2, 21, True, True),
        (38, 18, 5, 22, 0.2, 4, 2, 23, True, True),
        (43, 17, 6, 29, 0.5, 4, 1, 25, True, True),
        (49, 18, 5, 26, 0.7, 3, 1, 27, True, True),
        (54, 20, 5, 21, 0.9, 3, 1, 29, True, True),
    ):
        draw_wisteria_raceme(mc, x0, y0, w, ln, sway=sw, top_tone=tt, bot_tone=bt, seed=sd, crevice_left=cl, dark_right=dr)

    for tx, ty, tw, th, tt in (
        (10, 18, 5, 3, 4),
        (18, 17, 6, 3, 4),
        (27, 17, 5, 3, 3),
        (35, 17, 5, 3, 3),
        (45, 17, 6, 3, 2),
        (53, 19, 5, 2, 2),
    ):
        paint_tuft(mc, tx, ty, tw, th, "lush_green", tt, shape=tx + ty)

    for tx, ty, tw, th in ((16, 7, 6, 3), (23, 7, 5, 3), (39, 8, 5, 3), (9, 14, 5, 2)):
        paint_tuft(mc, tx, ty, tw, th, "lush_green", 6, shape=tx)
    for tx, ty in ((8, 21), (14, 20), (19, 20), (41, 20)):
        paint_tuft(mc, tx, ty, 3, 2, "wisteria_violet", 6, shape=tx + ty)

    polish_canvas(mc, 52)
    mc.foot_shadow(15, 59, 31, h=2, mat="oak_foliage", t=0)
    scatter_petal_clusters(
        mc,
        [
            (8, 59, 4, "wisteria_violet", 5),
            (37, 60, 4, "wisteria_violet", 5),
            (49, 58, 4, "wisteria_violet", 4),
        ],
    )
    return mc


def build_pine_layered_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64 (3x4) sibling B: opposite right-bowing trunk, low sweeping left needle pad, left-crested crown."""
    c = MaterialCanvas(48, 64, ramps)

    # Back-layer needle pads
    draw_pine_tier(c, cx=16, cy=26, rx=10, ry=4, bright=4, shade_shift=-1, seed=13)
    draw_pine_tier(c, cx=31, cy=18, rx=9, ry=4, bright=4, shade_shift=-1, seed=25)

    # Grounded root collar + opposite right-curving S-trunk + splayed roots
    c.R(13, 57, 22, 2, "oak_foliage", 0)
    c.R(16, 56, 15, 3, "oak_bark", 0)
    draw_wood_limb(c, [(25, 53, 4), (32, 56, 3), (37, 58, 2)], seed=4)
    draw_wood_limb(c, [(20, 53, 4), (14, 56, 3), (10, 58, 2)], seed=6)
    draw_wood_limb(
        c,
        [(23, 56, 9), (24, 50, 7), (26, 43, 6), (27, 34, 6), (25, 26, 5), (22, 18, 4), (20, 11, 3)],
        seed=8,
    )
    draw_wood_limb(c, [(21, 54, 4), (18, 58, 3), (16, 60, 3)], seed=10)
    draw_wood_limb(c, [(25, 54, 4), (29, 58, 3), (31, 60, 3)], seed=14)

    # Moss tuft shifted to right-center root pocket
    c.R(23, 56, 5, 2, "oak_foliage", 3)
    c.R(24, 55, 3, 1, "oak_foliage", 4)
    c.R(22, 58, 6, 2, "oak_foliage", 1)

    # Opposite staggered lateral pine boughs
    draw_wood_limb(c, [(25, 45, 4), (17, 42, 3), (11, 40, 3)], seed=18)
    draw_wood_limb(c, [(27, 43, 4), (32, 38, 3), (37, 35, 2)], seed=20)
    draw_wood_limb(c, [(26, 30, 4), (17, 27, 3), (11, 25, 2)], seed=22)
    draw_wood_limb(c, [(26, 27, 3), (32, 23, 3), (37, 21, 2)], seed=26)
    draw_wood_limb(c, [(22, 17, 3), (16, 12, 3)], seed=28)
    draw_wood_limb(c, [(23, 17, 3), (30, 13, 3)], seed=30)
    c.R(24, 30, 5, 2, "oak_bark", 0)
    c.R(20, 15, 4, 2, "oak_bark", 0)

    # Staggered horizontal needle pads (lowest pad on LEFT, opposite of base!)
    draw_pine_tier(c, cx=11, cy=39, rx=9, ry=5, bright=5, shade_shift=0, seed=33)
    draw_pine_tier(c, cx=36, cy=34, rx=9, ry=4, bright=5, shade_shift=0, seed=39)
    draw_pine_tier(c, cx=12, cy=25, rx=10, ry=4, bright=5, shade_shift=0, seed=43)
    draw_pine_tier(c, cx=24, cy=28, rx=8, ry=4, bright=5, shade_shift=0, seed=49)
    draw_pine_tier(c, cx=36, cy=21, rx=10, ry=4, bright=5, shade_shift=0, seed=55)
    draw_pine_tier(c, cx=30, cy=12, rx=9, ry=4, bright=5, shade_shift=0, seed=59)
    draw_pine_tier(c, cx=18, cy=9, rx=10, ry=5, bright=5, shade_shift=0, seed=65)

    c.foot_shadow(10, 59, 28, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(15, 60, 19, h=2, mat="oak_foliage", t=0)
    clean_single_speckles(c)
    return c


def build_pine_layered_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64 (3x4) sibling C: twin-crowned forked mountain pine with central bark window & mossy root rock."""
    c = MaterialCanvas(48, 64, ramps)

    # Back-layer needle pad
    draw_pine_tier(c, cx=24, cy=21, rx=9, ry=4, bright=4, shade_shift=-1, seed=15)

    # Root collar + mossy slate stone wedged in left root + forked upper pine trunk
    c.R(14, 57, 21, 2, "oak_foliage", 0)
    c.R(18, 56, 14, 3, "oak_bark", 0)
    sculpt_root_stone(c, 12, 54, 7, 5, moss_mat="oak_foliage")
    draw_wood_limb(c, [(26, 53, 4), (32, 56, 3), (37, 58, 2)], seed=5)
    draw_wood_limb(c, [(22, 53, 4), (17, 57, 3)], seed=7)
    draw_wood_limb(c, [(24, 56, 9), (25, 49, 7), (24, 41, 6), (24, 31, 5)], seed=9)
    draw_wood_limb(c, [(26, 54, 4), (29, 58, 3), (31, 60, 3)], seed=13)
    draw_wood_limb(c, [(23, 55, 4), (21, 59, 3)], seed=11)

    # Lower horizontal boughs + prominent upper Y-fork at y=29 splitting into twin canopy table-crowns
    draw_wood_limb(c, [(23, 43, 4), (16, 39, 3), (10, 37, 3)], seed=17)
    draw_wood_limb(c, [(25, 44, 4), (31, 41, 3), (37, 39, 2)], seed=19)
    draw_wood_limb(c, [(23, 30, 4), (16, 24, 3), (13, 14, 3)], seed=23)
    draw_wood_limb(c, [(25, 30, 4), (32, 24, 3), (34, 15, 3)], seed=27)
    c.R(22, 31, 5, 2, "oak_bark", 0)

    # Multi-tiered horizontal needle cloud-pads with twin upper table crowns
    draw_pine_tier(c, cx=36, cy=39, rx=9, ry=4, bright=5, shade_shift=0, seed=31)
    draw_pine_tier(c, cx=11, cy=37, rx=9, ry=4, bright=5, shade_shift=0, seed=37)
    draw_pine_tier(c, cx=24, cy=34, rx=8, ry=4, bright=5, shade_shift=0, seed=41)
    draw_pine_tier(c, cx=36, cy=25, rx=9, ry=4, bright=5, shade_shift=0, seed=47)
    draw_pine_tier(c, cx=11, cy=24, rx=9, ry=4, bright=5, shade_shift=0, seed=53)
    draw_pine_tier(c, cx=34, cy=13, rx=9, ry=4, bright=5, shade_shift=0, seed=59)
    draw_pine_tier(c, cx=14, cy=12, rx=9, ry=5, bright=5, shade_shift=0, seed=63)
    draw_pine_tier(c, cx=24, cy=9, rx=8, ry=4, bright=5, shade_shift=0, seed=67)

    c.foot_shadow(11, 59, 27, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(16, 60, 18, h=2, mat="oak_foliage", t=0)
    clean_single_speckles(c)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    specs = (
        ("bd-eco-tree-cherry-wild-v2", "bd_eco_b37/pieces/bd-eco-tree-cherry-wild.png", build_cherry_wild_v2),
        ("bd-eco-tree-cherry-wild-v3", "bd_eco_b37/pieces/bd-eco-tree-cherry-wild.png", build_cherry_wild_v3),
        ("bd-eco-tree-wisteria-drape-v2", "bd_eco_b37/pieces/bd-eco-tree-wisteria-drape.png", build_wisteria_drape_v2),
        ("bd-eco-tree-wisteria-drape-v3", "bd_eco_b37/pieces/bd-eco-tree-wisteria-drape.png", build_wisteria_drape_v3),
        ("bd-eco-tree-pine-layered-v2", "bd_eco_b02/pieces/bd-eco-tree-pine-layered.png", build_pine_layered_v2),
        ("bd-eco-tree-pine-layered-v3", "bd_eco_b02/pieces/bd-eco-tree-pine-layered.png", build_pine_layered_v3),
    )
    for sprite_id, base_rel, builder in specs:
        out_path = OUT_DIR / f"{sprite_id}.png"
        mc = builder(ramps)
        save_with_base_cell_mask(mc, base_rel, out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
