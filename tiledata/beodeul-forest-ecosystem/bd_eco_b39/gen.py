#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 craft generator for beodeul_city micro-batch bd_eco_b39 (4 sprites)."""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9"
sys.path.insert(0, f"{REPO_ROOT}/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b39/pieces")


def pad(mc: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-6px stepped pixel tuft pad with corner notches (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            mc.P(x + dx, y + dy, mat, t)


def draw_limb(
    mc: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    min_t: int = 0,
    max_t: int = 4,
    lit_bias: int = 0,
    seed: int = 0,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, gnarled bough, or splayed root flare."""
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
                    if ((px - cx) / max(0.85, rad)) ** 2 + ((py - cy) / max(0.75, rad * 0.68)) ** 2 > 1.06:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py + seed) // 3 + px // 2) % 3
                    hi = min(max_t, min_t + 3 + lit_bias)
                    mid = max(min_t + 1, hi - 1)
                    shd = max(min_t, mid - 1)
                    if rel < 0.28:
                        tone = min(max_t, hi + (1 if (plate == 0 and rad >= 2.8 and lit_bias >= 0) else 0))
                    elif rel < 0.58:
                        tone = hi if (plate == 0 and rel < 0.44) else mid
                    elif rel < 0.82:
                        tone = shd - (1 if (rad >= 3.6 and plate == 2 and 0.60 < rel < 0.72 and shd > min_t) else 0)
                    else:
                        tone = min_t
                    mc.P(px, py, mat, max(min_t, min(max_t, tone)))


def sculpt_keyaki_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str,
    seed: int,
    max_tone: int | None = None,
    tone_shift: int = 0,
    sun_crown: bool = True,
    lower_skirt: bool = False,
    accent_mat: str | None = None,
    accent_tone: int | None = None,
) -> None:
    """Sculpt a 3D stepped Keyaki foliage lobe from jagged 2-5px leaf-tuft shelves."""
    top_idx = min(mc.ramp_len(mat) - 1, max_tone) if max_tone is not None else (mc.ramp_len(mat) - 1)
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-1, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2, -ry // 2 + 1, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, -1 + (seed % 2), 5, max(3, ry - 1)),
        (rx - 1, 1 - (seed % 2), 5, max(3, ry - 1)),
        (-2 + (seed % 3), -ry + 1, max(4, rx - 1), 4),
        (2 - (seed % 2), ry - 1, max(4, rx - 1), 4),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 7) % 3) - 1 if idx >= 2 else 0
        w_b, h_b = max(4, bw), max(3, bh)
        bx, by = cx + ox + jx - w_b // 2, cy + oy - h_b // 2
        for dy in range(h_b):
            for dx in range(w_b):
                if (dy in (0, h_b - 1)) and (dx in (0, w_b - 1)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 1:
                    pts.add((px, py))
    if not pts:
        return

    for px, py in pts:
        if (px, py - 1) not in pts and mc.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
            g = mc.get(px, py - 1)
            if g and g[0] in (mat, accent_mat):
                mc.P(px, py - 1, g[0], max(1, g[1] - 1))

    for px, py in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        score = -0.56 * nx - 0.80 * ny + shelf
        t = (
            (top_idx if sun_crown else top_idx - 1)
            if score > 0.52
            else top_idx - 1
            if score > 0.16
            else max(1, top_idx - 2)
            if score > -0.22
            else max(1, top_idx - 3)
            if score > -0.58
            else 1
        )
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 19, scale=3, amt=0.24)
        tone = max(1, min(top_idx, ct))
        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts
        if lower_skirt and is_bot and ny > 0.28:
            tone = 0 if ny > 0.54 else min(tone, 1)
        elif is_rt and nx > 0.46 and ny > 0.05:
            tone = 0 if (lower_skirt and ny > 0.34) else min(tone, 1)
        elif is_bot and ny > 0.40:
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.24) else 2)
        elif (is_top or is_lf) and nx <= 0.24 and ny <= 0.24:
            tone = max(tone, max(2, top_idx - 1) if sun_crown else max(1, top_idx - 2))
        mc.P(px, py, mat, tone)

    tufts = [
        (-rx // 2, -ry // 2, 5, 3, min(top_idx, top_idx + tone_shift), True),
        (0, -ry // 2 - 1, 5, 3, min(top_idx, top_idx + tone_shift), False),
        (-rx // 2 - 1, -1, 5, 3, max(2, min(top_idx, top_idx - 1 + tone_shift)), True),
        (1, -2, 5, 3, max(2, min(top_idx, top_idx - 1 + tone_shift)), False),
        (-2, 2, 5, 3, max(1, min(top_idx - 1, top_idx - 2 + tone_shift)), False),
        (rx // 2 - 2, 1, 4, 3, max(1, min(top_idx - 1, top_idx - 3 + tone_shift)), False),
    ]
    for idx, (ox, oy, tw, th, tt, use_acc) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            use_m = accent_mat if (accent_mat and use_acc and sun_crown) else mat
            t_val = (accent_tone - (1 if idx >= 2 else 0)) if (use_m == accent_mat and accent_tone is not None) else tt
            pad(mc, cx + ox, cy + oy, tw, th, use_m, max(1, min(mc.ramp_len(use_m) - 1, t_val)), notch=(1 + (idx % 3)))
            if 2 <= tt <= top_idx - 1 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                pad(mc, cx + ox + 1, cy + oy + 3, 3, 2, mat, max(1, tt - 2), notch=0)


def fill_pinholes_and_speckles(mc: MaterialCanvas, *, y_pinhole_max: int) -> None:
    """Close accidental 1px interior pinholes and remove 1px isolated speckles."""
    for y in range(1, min(mc.h - 1, y_pinhole_max)):
        for x in range(1, mc.w - 1):
            if not mc.on(x, y):
                valid = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                nbs = [g for g in valid if g is not None]
                if len(nbs) == 4:
                    best = max(set(nbs), key=nbs.count)
                    mc.P(x, y, best[0], best[1])
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                nbs_v = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
                if len(nbs_v) >= 3 and not any(g == cur for g in nbs_v):
                    best = max(set(nbs_v), key=nbs_v.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, m_name, t_val in updates:
            mc.P(x, y, m_name, t_val)


def draw_apple(mc: MaterialCanvas, x: int, y: int, *, shaded: bool = False) -> None:
    """Paint a plump 4x3 crimson apple cluster (cohesive >=2px tone blocks, zero 1px noise)."""
    hi, mid, shd = (4, 3, 1) if shaded else (5, 4, 2)
    mc.R(x + 1, y, 2, 1, "maple_crimson", hi)
    mc.R(x, y + 1, 2, 1, "maple_crimson", hi)
    mc.R(x + 2, y + 1, 2, 1, "maple_crimson", mid)
    mc.R(x, y + 2, 2, 1, "maple_crimson", mid)
    mc.R(x + 2, y + 2, 2, 1, "maple_crimson", shd)


def draw_persimmon(mc: MaterialCanvas, x: int, y: int, *, calyx: bool = True, shaded: bool = False) -> None:
    """Paint a glowing 4x3 orange-amber persimmon fruit with 2px dark calyx cap."""
    if calyx:
        mc.R(x + 1, y - 1, 2, 1, "moss_olive", 1)
    hi, mid, shd = (4, 3, 1) if shaded else (5, 4, 2)
    mc.R(x + 1, y, 2, 1, "autumn_amber", hi)
    mc.R(x, y + 1, 2, 1, "autumn_amber", mid)
    mc.R(x + 2, y + 1, 2, 1, "autumn_amber", mid - 1)
    mc.R(x + 1, y + 2, 2, 1, "autumn_amber", shd)


def draw_chestnut_burr(mc: MaterialCanvas, x: int, y: int, *, split: bool = False) -> None:
    """Paint a spiky 5x4 golden-tan chestnut burr cluster (with optional split brown nut heart)."""
    mc.R(x + 1, y, 2, 1, "ginkgo_gold", 5)
    mc.R(x, y + 1, 2, 2, "ginkgo_gold", 4)
    mc.R(x + 2, y + 1, 3, 1, "ginkgo_gold", 3)
    mc.R(x + 2, y + 2, 2, 1, "ginkgo_gold", 3)
    mc.R(x + 1, y + 3, 3, 1, "ginkgo_gold", 2)
    mc.R(x + 3, y + 2, 2, 1, "ginkgo_gold", 1)
    if split:
        mc.R(x + 2, y + 1, 2, 2, "oak_bark", 1)


def draw_camellia_bloom(mc: MaterialCanvas, x: int, y: int, *, large: bool = True) -> None:
    """Paint a vivid 4x4 or 3x3 crimson-pink camellia rosette bloom with golden stamen core."""
    if large:
        mc.R(x + 1, y, 2, 1, "cherry_pink", 4)
        mc.R(x, y + 1, 2, 2, "cherry_pink", 3)
        mc.R(x + 2, y + 1, 2, 2, "maple_crimson", 4)
        mc.R(x + 1, y + 3, 2, 1, "maple_crimson", 2)
        mc.R(x + 3, y + 2, 1, 2, "maple_crimson", 2)
        mc.R(x + 1, y + 1, 2, 1, "ginkgo_gold", 5)
    else:
        mc.R(x, y, 2, 1, "cherry_pink", 4)
        mc.R(x, y + 1, 2, 1, "maple_crimson", 4)
        mc.R(x + 1, y + 1, 2, 2, "maple_crimson", 3)


def build_apple_wild(ramps: PaletteRamps) -> MaterialCanvas:
    """48x48 3/4 orchard-wild apple tree with crisp green leaf lobes, plump red apples & 2 fallen apples."""
    mc = MaterialCanvas(48, 48, ramps)
    sculpt_keyaki_lobe(mc, 25, 19, 11, 7, mat="lush_green", seed=7, tone_shift=-1, sun_crown=False, lower_skirt=True)

    draw_limb(mc, [(25, 40, 2.3), (31, 43, 1.8), (35, 44, 1.4)], mat="oak_bark", lit_bias=-1, seed=3)
    draw_limb(mc, [(23, 43, 3.8), (24, 36, 3.3), (23, 29, 2.9)], mat="oak_bark", seed=5)
    draw_limb(mc, [(22, 40, 2.6), (17, 43, 2.0), (13, 44, 1.4)], mat="oak_bark", seed=9)
    draw_limb(mc, [(22, 31, 2.4), (15, 25, 2.0), (11, 21, 1.6)], mat="oak_bark", seed=11)
    draw_limb(mc, [(24, 30, 2.3), (32, 25, 1.9), (36, 22, 1.5)], mat="oak_bark", lit_bias=-1, seed=13)

    pad(mc, 9, 41, 7, 3, "lush_green", 3, notch=3)
    pad(mc, 10, 40, 5, 2, "lush_green", 5, notch=1)
    pad(mc, 15, 42, 6, 3, "oak_foliage", 3, notch=2)
    pad(mc, 28, 42, 8, 3, "oak_foliage", 2, notch=3)
    pad(mc, 31, 41, 6, 2, "lush_green", 4, notch=2)

    sculpt_keyaki_lobe(mc, 35, 21, 9, 7, mat="lush_green", seed=19, tone_shift=-1, sun_crown=False, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 13, 21, 9, 7, mat="lush_green", seed=23, sun_crown=True, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 25, 23, 10, 6, mat="lush_green", seed=29, tone_shift=-1, sun_crown=False, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 31, 13, 9, 7, mat="lush_green", seed=37, sun_crown=True)
    sculpt_keyaki_lobe(mc, 17, 13, 10, 7, mat="lush_green", seed=41, sun_crown=True)
    sculpt_keyaki_lobe(mc, 23, 9, 10, 6, mat="lush_green", seed=47, sun_crown=True)

    mc.R(19, 25, 2, 2, "oak_bark", 2)
    mc.R(29, 25, 2, 2, "oak_bark", 1)
    fill_pinholes_and_speckles(mc, y_pinhole_max=40)

    for ax, ay, sh in ((14, 10, False), (25, 8, False), (9, 18, False), (20, 16, False), (31, 14, False), (15, 24, True), (27, 22, True), (36, 21, True)):
        mc.R(ax + 1, ay - 1, 2, 1, "lush_green", 2 if sh else 3)
        draw_apple(mc, ax, ay, shaded=sh)

    draw_apple(mc, 10, 41, shaded=False)
    draw_apple(mc, 32, 42, shaded=True)
    mc.foot_shadow(9, 44, 29, h=2, mat="oak_foliage", t=0)
    return mc


def build_persimmon_wild(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64 gnarled 3/4 autumn persimmon tree with sparse russet leaves & hanging orange-amber persimmons."""
    mc = MaterialCanvas(48, 64, ramps)
    sculpt_keyaki_lobe(mc, 29, 20, 7, 5, mat="terracotta", seed=11, tone_shift=-1, sun_crown=False, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 17, 26, 7, 5, mat="terracotta", seed=15, tone_shift=-1, sun_crown=False, lower_skirt=True)

    draw_limb(mc, [(25, 56, 2.5), (31, 59, 1.9), (36, 60, 1.4)], mat="red_cedar", min_t=0, max_t=4, lit_bias=-1, seed=2)
    draw_limb(mc, [(23, 59, 4.1), (21, 50, 3.6), (24, 41, 3.2), (22, 32, 2.7), (23, 22, 2.2)], mat="red_cedar", min_t=0, max_t=4, seed=6)
    draw_limb(mc, [(21, 55, 2.8), (15, 59, 2.1), (11, 60, 1.5)], mat="red_cedar", min_t=0, max_t=4, seed=8)
    draw_limb(mc, [(22, 38, 2.3), (14, 33, 1.9), (8, 30, 1.4)], mat="red_cedar", min_t=0, max_t=4, seed=12)
    draw_limb(mc, [(13, 33, 1.6), (10, 26, 1.3)], mat="red_cedar", min_t=0, max_t=4, seed=14)
    draw_limb(mc, [(24, 35, 2.2), (33, 31, 1.8), (40, 33, 1.4)], mat="red_cedar", min_t=0, max_t=4, lit_bias=-1, seed=16)
    draw_limb(mc, [(22, 26, 2.1), (14, 18, 1.7), (9, 15, 1.3)], mat="red_cedar", min_t=0, max_t=4, seed=18)
    draw_limb(mc, [(23, 23, 2.0), (32, 17, 1.7), (39, 19, 1.3)], mat="red_cedar", min_t=0, max_t=4, lit_bias=-1, seed=20)
    draw_limb(mc, [(23, 21, 1.9), (20, 12, 1.5), (25, 8, 1.3)], mat="red_cedar", min_t=0, max_t=4, seed=22)

    pad(mc, 12, 58, 7, 3, "moss_olive", 3, notch=3)
    pad(mc, 27, 58, 8, 3, "moss_olive", 2, notch=3)
    pad(mc, 14, 59, 4, 2, "terracotta", 4, notch=0)
    pad(mc, 31, 59, 4, 2, "terracotta", 3, notch=0)

    sculpt_keyaki_lobe(mc, 21, 10, 7, 5, mat="terracotta", seed=31, sun_crown=True, accent_mat="maple_crimson", accent_tone=5)
    sculpt_keyaki_lobe(mc, 10, 17, 6, 5, mat="terracotta", seed=37, sun_crown=True, lower_skirt=True, accent_mat="maple_crimson", accent_tone=5)
    sculpt_keyaki_lobe(mc, 36, 17, 7, 5, mat="terracotta", seed=43, sun_crown=True, lower_skirt=True, accent_mat="maple_crimson", accent_tone=4)
    sculpt_keyaki_lobe(mc, 10, 31, 6, 4, mat="terracotta", seed=49, sun_crown=True, lower_skirt=True, accent_mat="maple_crimson", accent_tone=5)
    sculpt_keyaki_lobe(mc, 37, 31, 7, 5, mat="terracotta", seed=53, tone_shift=-1, sun_crown=False, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 24, 26, 6, 4, mat="maple_crimson", max_tone=5, seed=59, tone_shift=-1, sun_crown=True, lower_skirt=True)

    fill_pinholes_and_speckles(mc, y_pinhole_max=56)

    for fx, fy, sh in ((25, 9, False), (15, 13, False), (7, 20, False), (31, 19, False), (39, 21, True), (17, 23, False), (26, 28, False), (6, 33, False), (14, 35, True), (33, 33, True), (39, 35, True)):
        mc.R(fx + 1, fy - 2, 2, 1, "red_cedar", 1)
        draw_persimmon(mc, fx, fy, calyx=True, shaded=sh)

    draw_persimmon(mc, 28, 57, calyx=False, shaded=False)
    mc.foot_shadow(11, 60, 26, h=2, mat="moss_olive", t=0)
    return mc


def build_chestnut_burr(ramps: PaletteRamps) -> MaterialCanvas:
    """64x64 broad 3/4 woodland chestnut tree with golden-tan spiny burrs & split brown chestnuts at base."""
    mc = MaterialCanvas(64, 64, ramps)
    sculpt_keyaki_lobe(mc, 32, 24, 15, 9, mat="oak_foliage", seed=5, tone_shift=-1, sun_crown=False, lower_skirt=True)

    draw_limb(mc, [(34, 53, 3.0), (41, 57, 2.3), (47, 58, 1.6)], mat="oak_bark", lit_bias=-1, seed=4)
    draw_limb(mc, [(31, 58, 5.4), (31, 50, 4.8), (31, 42, 4.4)], mat="oak_bark", seed=8)
    draw_limb(mc, [(28, 54, 3.3), (21, 58, 2.5), (16, 59, 1.7)], mat="oak_bark", seed=12)
    draw_limb(mc, [(31, 55, 2.8), (33, 59, 2.1)], mat="oak_bark", lit_bias=-1, seed=14)
    draw_limb(mc, [(29, 43, 3.5), (21, 34, 2.8), (13, 28, 2.2)], mat="oak_bark", seed=16)
    draw_limb(mc, [(33, 43, 3.3), (42, 34, 2.7), (50, 29, 2.1)], mat="oak_bark", lit_bias=-1, seed=18)
    draw_limb(mc, [(31, 41, 2.9), (30, 30, 2.3)], mat="oak_bark", seed=20)

    pad(mc, 14, 57, 9, 3, "oak_foliage", 2, notch=3)
    pad(mc, 16, 56, 6, 2, "moss_olive", 4, notch=1)
    pad(mc, 25, 58, 7, 2, "oak_foliage", 2, notch=2)
    pad(mc, 38, 57, 10, 3, "oak_foliage", 2, notch=3)
    pad(mc, 40, 56, 6, 2, "moss_olive", 3, notch=2)

    sculpt_keyaki_lobe(mc, 49, 28, 10, 8, mat="oak_foliage", seed=25, tone_shift=-1, sun_crown=False, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 14, 27, 10, 8, mat="oak_foliage", seed=31, sun_crown=True, lower_skirt=True, accent_mat="moss_olive", accent_tone=5)
    sculpt_keyaki_lobe(mc, 32, 30, 13, 7, mat="oak_foliage", seed=37, tone_shift=-1, sun_crown=False, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 46, 19, 11, 8, mat="oak_foliage", seed=43, sun_crown=True, accent_mat="moss_olive", accent_tone=4)
    sculpt_keyaki_lobe(mc, 18, 18, 12, 8, mat="oak_foliage", seed=49, sun_crown=True, accent_mat="moss_olive", accent_tone=5)
    sculpt_keyaki_lobe(mc, 33, 20, 12, 8, mat="oak_foliage", seed=55, sun_crown=True, accent_mat="moss_olive", accent_tone=4)
    sculpt_keyaki_lobe(mc, 24, 11, 12, 7, mat="oak_foliage", seed=61, sun_crown=True, accent_mat="moss_olive", accent_tone=5)
    sculpt_keyaki_lobe(mc, 39, 12, 11, 7, mat="oak_foliage", seed=67, sun_crown=True, accent_mat="moss_olive", accent_tone=4)

    mc.R(22, 33, 2, 2, "oak_bark", 2)
    mc.R(41, 33, 2, 2, "oak_bark", 1)
    fill_pinholes_and_speckles(mc, y_pinhole_max=54)

    for bx, by, sp in ((19, 9, False), (34, 10, False), (10, 18, False), (25, 17, True), (42, 16, False), (14, 27, True), (30, 26, False), (47, 25, True), (37, 29, False)):
        draw_chestnut_burr(mc, bx, by, split=sp)

    draw_chestnut_burr(mc, 17, 56, split=True)
    mc.R(23, 58, 3, 2, "oak_bark", 1)
    mc.R(23, 57, 2, 1, "birch_cream", 4)
    draw_chestnut_burr(mc, 39, 56, split=True)
    mc.R(35, 58, 3, 2, "oak_bark", 1)
    mc.R(35, 57, 2, 1, "oak_bark", 3)
    mc.foot_shadow(14, 60, 35, h=2, mat="oak_foliage", t=0)
    return mc


def build_camellia_tall(ramps: PaletteRamps) -> MaterialCanvas:
    """48x48 glossy dark-emerald 3/4 camellia tree studded with crimson-pink blooms & fallen red petals."""
    mc = MaterialCanvas(48, 48, ramps)
    sculpt_keyaki_lobe(mc, 24, 23, 10, 8, mat="pine_teal", max_tone=3, seed=9, sun_crown=False, lower_skirt=True)

    draw_limb(mc, [(25, 40, 2.0), (30, 43, 1.5)], mat="birch_cream", min_t=0, max_t=3, lit_bias=-1, seed=3)
    draw_limb(mc, [(23, 43, 3.2), (23, 35, 2.8), (23, 28, 2.4)], mat="birch_cream", min_t=0, max_t=3, seed=7)
    draw_limb(mc, [(21, 40, 2.2), (16, 43, 1.6)], mat="birch_cream", min_t=0, max_t=3, seed=11)

    pad(mc, 11, 42, 8, 3, "pine_teal", 1, notch=3)
    pad(mc, 19, 42, 9, 3, "lush_green", 1, notch=2)
    pad(mc, 28, 42, 9, 3, "pine_teal", 1, notch=3)

    # Glossy dark-emerald evergreen crown (deep lush_green 0..4 + cool waxy pine_teal 4..5 sheen)
    sculpt_keyaki_lobe(mc, 32, 26, 9, 7, mat="lush_green", max_tone=3, seed=17, sun_crown=False, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 15, 25, 9, 7, mat="lush_green", max_tone=4, seed=23, sun_crown=True, lower_skirt=True, accent_mat="pine_teal", accent_tone=5)
    sculpt_keyaki_lobe(mc, 24, 27, 10, 6, mat="pine_teal", max_tone=3, seed=29, sun_crown=False, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 30, 17, 9, 7, mat="lush_green", max_tone=4, seed=35, sun_crown=True, accent_mat="pine_teal", accent_tone=4)
    sculpt_keyaki_lobe(mc, 17, 16, 9, 7, mat="lush_green", max_tone=4, seed=41, sun_crown=True, accent_mat="pine_teal", accent_tone=5)
    sculpt_keyaki_lobe(mc, 24, 18, 9, 7, mat="pine_teal", max_tone=4, seed=47, sun_crown=True)
    sculpt_keyaki_lobe(mc, 23, 9, 9, 6, mat="lush_green", max_tone=4, seed=53, sun_crown=True, accent_mat="pine_teal", accent_tone=5)

    for tx, ty in ((18, 5), (13, 12), (21, 12), (11, 21)):
        pad(mc, tx, ty, 4, 2, "pine_teal", 5, notch=1)

    fill_pinholes_and_speckles(mc, y_pinhole_max=40)

    for bx, by, lg in ((20, 6, True), (13, 13, True), (26, 12, True), (19, 19, True), (31, 19, False), (10, 23, True), (25, 25, True), (34, 25, False), (16, 27, False)):
        draw_camellia_bloom(mc, bx, by, large=lg)

    mc.R(12, 42, 3, 2, "maple_crimson", 4)
    mc.R(13, 41, 2, 1, "cherry_pink", 4)
    mc.R(18, 43, 2, 2, "maple_crimson", 3)
    draw_camellia_bloom(mc, 29, 41, large=False)
    mc.R(34, 43, 2, 2, "cherry_pink", 3)
    mc.foot_shadow(11, 44, 27, h=2, mat="pine_teal", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-tree-apple-wild": build_apple_wild,
        "bd-eco-tree-persimmon-wild": build_persimmon_wild,
        "bd-eco-tree-chestnut-burr": build_chestnut_burr,
        "bd-eco-tree-camellia-tall": build_camellia_tall,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        builder(ramps).save(out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
