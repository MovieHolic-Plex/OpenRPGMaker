#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b54 (1 sprite).

Target:
  - bd-eco-elder-crimson-maple (96x80 px = 6x5 tiles, 버들 태고 진홍 단풍 대거목, formClass=A, decal=False):
    Vast 3/4 ancient scarlet-and-amber maple giant with twisted multi-stem base and mossy boulder roots.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b54/pieces"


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


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp centered 3-7px stepped leaf/moss tuft shelf."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            elif w >= 5 and h == 2 and ((dy == 0 and dx == w - 1) or (dy == 1 and dx == 0)) and shape % 2 == 0:
                continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def paint_serrated_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, mat: str, t: int, dir_x: int = -1) -> None:
    """Paint a crisp serrated 4-6px palmately notched maple leaf-shelf point jutting outward."""
    half = w // 2
    for dy in range(3):
        shift = dir_x * (1 - dy) if dy < 2 else 0
        span = w if dy == 1 else max(2, w - 1)
        tone = t if dy < 2 else max(1, t - 1)
        for dx in range(span):
            mc.P(cx - half + shift + dx, cy - 1 + dy, mat, tone)


def paint_fallen_leaf_drift(mc: MaterialCanvas, cx: int, cy: int, w: int, mat: str, t_top: int, t_rim: int) -> None:
    """Paint a flat 2:1 foreshortened fallen maple leaf drift on ground (sunlit top + 1px dark front rim)."""
    x0 = cx - w // 2
    mc.HL(x0 + 1, cy, max(2, w - 2), mat, t_top)
    mc.HL(x0, cy + 1, w, mat, max(1, t_top - 1))
    mc.HL(x0 + 1, cy + 2, max(2, w - 2), mat, t_rim)


def draw_limb(
    mc: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "red_cedar",
    min_t: int = 0,
    max_t: int = 5,
    lit_bias: int = 0,
    top_lit: bool = False,
    seed: int = 0,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, twisting stem, bough, or root buttress."""
    hi_cap = min(mc.ramp_len(mat) - 1, max_t)
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.6))
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            rx, ry = rad, rad * (0.82 if top_lit else 0.68)
            ix0, ix1 = int(math.floor(cx - rx)), int(math.ceil(cx + rx))
            iy0, iy1 = int(math.floor(cy - ry)), int(math.ceil(cy + ry))
            span_x, span_y = max(1.0, float(ix1 - ix0)), max(1.0, float(iy1 - iy0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(0.85, rx)) ** 2 + ((py - cy) / max(0.75, ry)) ** 2 > 1.05:
                        continue
                    rel_x, rel_y = (px - ix0) / span_x, (py - iy0) / span_y
                    rel = (rel_x * 0.42 + rel_y * 0.58) if top_lit else (rel_x * 0.82 + rel_y * 0.18)
                    plate = ((py + seed) // 3 + (px + seed) // 3) % 3
                    hi = max(min_t + 2, min(hi_cap, hi_cap - 1 + lit_bias))
                    if rel < 0.25:
                        tone = min(hi_cap, hi + (1 if (plate != 2 and rad >= 2.2 and lit_bias >= 0) else 0))
                    elif rel < 0.55:
                        tone = hi if (plate == 0 and rel < 0.40) else max(min_t + 1, hi - 1)
                    elif rel < 0.80:
                        tone = max(min_t + 1, hi - 2 - (1 if (rad >= 3.8 and plate == 2 and 0.58 < rel < 0.72) else 0))
                    else:
                        tone = min_t
                    mc.P(px, py, mat, max(min_t, min(hi_cap, tone)))


def draw_mossy_boulder(mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 0) -> None:
    """Sculpt an ancient 3/4 slate forest boulder (~42% sunlit top plane + stepped front facets + moss cap)."""
    t1, t2 = max(4, int(round(h * 0.40))), max(5, int(round(h * 0.48)))
    mid_x = x + (w * 5) // 9
    mc.poly(
        [
            (x + 4, y + 1), (mid_x, y), (x + w - 4, y + 2), (x + w - 1, y + 6),
            (x + w - 1, y + h - 3), (x + w - 4, y + h - 1), (x + 3, y + h - 1),
            (x, y + h - 4), (x + 1, y + 5),
        ],
        lambda px, py: ("slate_stone", 2 if px < mid_x + 1 else 1),
    )
    mc.poly(
        [
            (x + 4, y + 1), (mid_x, y), (x + w - 4, y + 2), (x + w - 2, y + t1),
            (mid_x + 1, y + t2), (x + 3, y + t1 + 1), (x + 1, y + 5),
        ],
        lambda px, py: ("slate_stone", 5 if ((px - x) + (py - y) < (w // 3 + 3)) else 4 if (px < mid_x + 3) else 3),
    )
    mc.HL(x + 3, y + t1 + 1, max(3, mid_x - x - 3), "slate_stone", 5)
    mc.HL(mid_x, y + t2, max(3, x + w - mid_x - 3), "slate_stone", 4)
    mc.HL(x + 3, y + t1 + 2, max(3, mid_x - x - 3), "slate_stone", 2)
    mc.HL(mid_x, y + t2 + 1, max(3, x + w - mid_x - 3), "slate_stone", 1)

    pad(mc, x + 2, y + t1 + 3, max(4, mid_x - x - 3), max(3, h - t1 - 5), "slate_stone", 2, notch=5)
    mc.HL(x + 3, y + t1 + 3, max(3, (mid_x - x) // 2), "slate_stone", 3)
    mc.line(mid_x - 1, y + t2 + 1, mid_x - 2, y + h - 2, "slate_stone", 0)
    mc.line(mid_x, y + t2 + 1, mid_x - 1, y + h - 2, "slate_stone", 1)
    pad(mc, x + w - 6, y + t1 + 2, 5, max(3, h - t1 - 3), "slate_stone", 0, notch=2)
    mc.HL(x + 3, y + h - 1, max(4, w - 6), "slate_stone", 0)

    mw = max(6, (w * 3) // 5)
    pad(mc, x + 2, y + 1, mw, 4, "moss_olive", 2, notch=5)
    pad(mc, x + 3, y, mw - 2, 3, "moss_olive", 4, notch=3)
    mc.R(x + 4 + (seed % 2), y + 1, max(3, mw // 3), 2, "moss_olive", 5)
    pad(mc, mid_x - 2, y + t2 - 2, 6, 3, "moss_olive", 3, notch=3)
    mc.R(mid_x - 1, y + t2 - 2, 3, 2, "moss_olive", 4)


def cast_canopy_crevice(mc: MaterialCanvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Deepen background foliage/bark tones behind an overlapping foreground maple tier."""
    foliage_mats = {"maple_crimson", "autumn_amber", "terracotta"}
    for py in range(max(0, cy - ry), min(mc.h, cy + ry + 1)):
        for px in range(max(0, cx - rx), min(mc.w, cx + rx + 1)):
            d = ((px - cx) / max(1.0, float(rx))) ** 2 + ((py - cy) / max(1.0, float(ry))) ** 2
            if d <= 1.0:
                g = mc.get(px, py)
                if g and g[0] in foliage_mats:
                    mc.P(px, py, "maple_crimson", 0 if d < 0.58 else min(g[1], 1))
                elif g and g[0] in ("red_cedar", "oak_bark"):
                    mc.P(px, py, g[0], 0)


def sculpt_maple_shelf(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str,
    seed: int,
    tone_shift: int = 0,
    crevice_top: bool = True,
    sun_crown: bool = True,
    lower_belly: bool = True,
    accent_mat: str | None = None,
    accent_tone: int | None = None,
) -> None:
    """Sculpt a broad serrated 3/4 elder-maple bough shelf from jagged 2-5px leaf-tuft clusters."""
    hi = mc.ramp_len(mat) - 1
    blocks = [
        (0, 0, rx * 2 - 4, ry * 2 - 3),
        (-rx // 2 + 1, -ry // 2 + 2, rx, max(3, ry - 1)),
        (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), max(3, ry - 1)),
        (-rx // 2 + 1, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (rx // 2 - 1, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 2, 0, 6, max(3, ry - 1)),
        (rx - 2, 1, 6, max(3, ry - 1)),
        (-3, -ry + 1, max(5, rx - 2), 4),
        (3, -ry + 2, max(4, rx - 3), 3),
        (-rx // 3 - 1, ry - 1, 6, 3),
        (rx // 3 + 1, ry - 1, 6, 3),
        (-rx, 1, 5, 3),
        (rx, 1, 5, 3),
        (-rx // 2 - 3, -ry + 2, 5, 3),
        (rx // 2 + 2, ry - 1, 5, 3),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 5) % 3) - 1 if idx >= 1 else 0
        jy = ((seed + idx * 3) % 2) if idx >= 7 else 0
        wc, hc = max(3, bw), max(3, bh)
        bx, by = cx + ox + jx - wc // 2, cy + oy + jy - hc // 2
        for dy in range(hc):
            for dx in range(wc):
                if (dy in (0, hc - 1)) and (dx in (0, wc - 1)):
                    continue
                if wc >= 7 and (dy in (0, hc - 1)) and (dx in (1, wc - 2)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 2:
                    pts.add((px, py))
    if not pts:
        return

    if crevice_top:
        for px, py in pts:
            if (px, py - 1) not in pts and mc.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
                g = mc.get(px, py - 1)
                if g and g[0] not in ("red_cedar", "oak_bark", "slate_stone"):
                    mc.P(px, py - 1, g[0], max(1, g[1] - (1 if g[1] >= hi - 1 else 2)))

    for px, py in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        jag = (((px + seed) // 3) * 2 + (py // 2)) % 3
        score = -0.56 * nx - 0.82 * ny + (jag - 1) * 0.18
        if hi >= 6:
            t = (6 if sun_crown else 5) if score > 0.56 else (5 if sun_crown else 4) if score > 0.22 else 4 if score > -0.10 else 3 if score > -0.40 else 2 if score > -0.68 else 1
        else:
            t = (5 if sun_crown else 4) if score > 0.54 else 4 if score > 0.16 else 3 if score > -0.22 else 2 if score > -0.58 else 1
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 17, scale=3, amt=0.25)
        tone = max(1, min(hi, ct))

        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts
        if lower_belly and is_bot and ny > 0.28:
            tone = 0 if ny > 0.58 else min(tone, 1)
        elif is_rt and nx > 0.44 and ny > -0.04:
            tone = 0 if (lower_belly and ny > 0.32) else min(tone, 1)
        elif is_bot and ny > 0.38:
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.24) else 2)
        elif (is_top or is_lf) and nx <= 0.24 and ny <= 0.24:
            tone = max(tone, (hi - 1) if sun_crown else max(2, hi - 2))
        mc.P(px, py, mat, tone)

    top_hi = min(hi, hi + tone_shift) if sun_crown else max(2, hi - 1 + tone_shift)
    mid_hi = max(2, min(hi, hi - 1 + tone_shift))
    mid_core = max(2, min(hi - 1, hi - 2 + tone_shift))
    low_sh = max(1, min(hi - 2, 2 + tone_shift))
    for idx, (ox, oy, tw, th, tt, use_acc) in enumerate([
        (-rx // 2 + 2, -ry // 2 + 1, 6, 3, top_hi, True),
        (-1, -ry // 2, 6, 3, top_hi, False),
        (-rx // 2, 0, 5, 3, mid_hi, True),
        (3, -1, 6, 3, mid_hi, False),
        (-2, 2, 6, 3, mid_core, False),
        (rx // 2 - 1, 2, 5, 3, low_sh, False),
    ]):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in pts:
            m_use = accent_mat if (accent_mat and use_acc and sun_crown) else mat
            t_use = (accent_tone - (1 if idx >= 2 else 0)) if (m_use == accent_mat and accent_tone is not None) else tt
            paint_tuft(mc, tx, ty, tw, th, m_use, max(1, min(mc.ramp_len(m_use) - 1, t_use)), shape=seed + idx)
            if 2 <= tt <= hi - 1 and (tx + 1, ty + 2) in pts and idx % 2 == 0:
                paint_tuft(mc, tx + 1, ty + 2, 4, 2, mat, max(1, tt - 1), shape=idx)


def polish_canvas(mc: MaterialCanvas, max_pinhole_y: int = 52) -> None:
    """Close accidental 1-2px interior canopy pinholes and remove any 1px single-tone confetti."""
    for _ in range(3):
        fills = []
        for y in range(1, min(mc.h - 1, max_pinhole_y)):
            for x in range(1, mc.w - 1):
                if not mc.on(x, y):
                    valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
                    if len(valid) >= 3:
                        best = max(set(valid), key=valid.count)
                        fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            mc.P(x, y, mat, t)

    for _ in range(2):
        updates = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
                if not valid:
                    updates.append((x, y, "", -1))
                    continue
                nbs = [g for ox in (-1, 0, 1) for oy in (-1, 0, 1) if (ox or oy) and (g := mc.get(x + ox, y + oy)) is not None]
                if not any(g == cur for g in nbs) and len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, None if t < 0 else mat, max(0, t))


def build_elder_crimson_maple(ramps: PaletteRamps) -> MaterialCanvas:
    """96x80 (6x5 tiles) ancient scarlet-and-amber maple giant with twisted multi-stem base & mossy boulder roots."""
    mc = MaterialCanvas(96, 80, ramps)

    # 1. Mossy Woodland Sanctuary Hummock & Staggered Back Leaf Drifts (y=65..74)
    pad(mc, 18, 68, 60, 6, "moss_olive", 1, notch=15)
    pad(mc, 21, 66, 53, 5, "moss_olive", 2, notch=15)
    pad(mc, 25, 65, 22, 4, "moss_olive", 3, notch=3)
    for lx, ly, lw, lmat, tt, tr in (
        (15, 70, 7, "autumn_amber", 4, 1),
        (78, 69, 7, "maple_crimson", 3, 1),
        (48, 66, 8, "maple_crimson", 3, 0),
    ):
        paint_fallen_leaf_drift(mc, lx, ly, lw, lmat, tt, tr)

    # 2. Deep Shaded Interior Back-Canopy Masses (behind the 3 twisted trunks for true 3D depth)
    sculpt_maple_shelf(mc, 49, 28, 17, 8, mat="maple_crimson", seed=5, tone_shift=-2, crevice_top=False, sun_crown=False)
    sculpt_maple_shelf(mc, 31, 33, 14, 7, mat="maple_crimson", seed=9, tone_shift=-1, crevice_top=False, sun_crown=False)
    sculpt_maple_shelf(mc, 67, 34, 14, 7, mat="maple_crimson", seed=13, tone_shift=-2, crevice_top=False, sun_crown=False)

    # 3. Back-Right Elder Stem (recessed in 3/4 Y-depth, darker lit_bias=-1) + Far-Right Sweeping Bough
    draw_limb(mc, [(52, 63, 3.8), (56, 54, 3.4), (61, 45, 3.0), (66, 36, 2.5), (75, 31, 2.0)], lit_bias=-1, seed=11)
    draw_limb(mc, [(61, 45, 2.4), (56, 35, 2.0), (59, 24, 1.7)], lit_bias=-1, seed=15)
    draw_limb(mc, [(67, 37, 2.1), (79, 39, 1.7), (85, 41, 1.4)], lit_bias=-1, top_lit=True, seed=17)

    # 4. Two Asymmetric Staggered 3/4 Mossy Woodland Slate Boulders (straddled by ancient roots)
    draw_mossy_boulder(mc, 22, 58, 23, 15, seed=3)
    draw_mossy_boulder(mc, 54, 61, 19, 14, seed=8)

    # 5. Twisted Multi-Stem Collar & Sinuous Boulder-Clawing Roots (layered back-to-front in 3/4 Y-depth)
    draw_limb(mc, [(51, 62, 3.2), (58, 62, 2.6), (64, 66, 2.2), (69, 73, 1.7), (75, 74, 1.3)], lit_bias=-1, top_lit=True, seed=21)
    draw_limb(mc, [(49, 64, 2.9), (53, 69, 2.3), (56, 74, 1.7)], lit_bias=-1, seed=23)

    # Dominant central-left twisted mother trunk (massive gnarled S-curve rising into central crown)
    draw_limb(mc, [(46, 65, 5.2), (45, 57, 4.7), (42, 48, 4.2), (45, 38, 3.6), (47, 27, 2.9), (44, 17, 2.2)], seed=29)
    draw_limb(mc, [(45, 36, 2.7), (54, 27, 2.2), (63, 20, 1.8)], lit_bias=-1, seed=31)
    draw_limb(mc, [(43, 33, 2.8), (34, 23, 2.3), (26, 16, 1.9)], seed=33)

    # Organic shaded V-crook crease on left side of mother trunk before front-left companion stem overlaps
    mc.line(41, 59, 43, 52, "red_cedar", 0)
    mc.line(42, 59, 44, 53, "red_cedar", 1)

    # Twisted front-left companion stem (sweeping gracefully out to left low-hanging maple bough)
    draw_limb(mc, [(40, 61, 3.9), (35, 53, 3.4), (28, 45, 2.9), (19, 39, 2.4), (12, 37, 1.8)], seed=37)
    draw_limb(mc, [(31, 48, 2.3), (23, 33, 1.9), (17, 26, 1.6)], seed=39)

    # Sinuous roots gripping OVER the primary left mossy boulder & front root arch
    draw_limb(mc, [(40, 60, 3.2), (33, 59, 2.7), (26, 63, 2.3), (21, 70, 1.9), (17, 73, 1.5)], top_lit=True, seed=41)
    draw_limb(mc, [(42, 62, 3.0), (37, 65, 2.5), (35, 71, 2.1), (33, 74, 1.6)], seed=43)
    draw_limb(mc, [(46, 64, 3.1), (48, 70, 2.5), (50, 74, 1.9)], seed=47)

    # Velvet moss cushions & Y-staggered fallen scarlet/amber leaf drifts around boulder toes
    for mx, my, mw, mh, mt in (
        (29, 59, 6, 3, 4), (30, 58, 4, 2, 5), (42, 70, 7, 3, 3),
        (59, 61, 6, 3, 4), (60, 60, 4, 2, 5), (25, 72, 6, 2, 3),
    ):
        paint_tuft(mc, mx, my, mw, mh, "moss_olive", mt, shape=mx)

    for lx, ly, lw, lmat, tt, tr in (
        (19, 73, 7, "maple_crimson", 5, 2),
        (28, 74, 6, "autumn_amber", 5, 2),
        (43, 72, 6, "maple_crimson", 4, 1),
        (61, 74, 7, "maple_crimson", 4, 1),
        (73, 72, 6, "autumn_amber", 4, 1),
    ):
        paint_fallen_leaf_drift(mc, lx, ly, lw, lmat, tt, tr)

    # 6. Vast Tiered 3/4 Ancient Scarlet-and-Amber Maple Canopy (13 serrated Keyaki/Momiji bough shelves)
    # Tier A — Lower sweeping outer bough shelves framing the open multi-stem trunk complex
    sculpt_maple_shelf(mc, 79, 41, 13, 6, mat="maple_crimson", seed=51, tone_shift=-1, sun_crown=False, lower_belly=True)
    sculpt_maple_shelf(mc, 65, 39, 12, 6, mat="maple_crimson", seed=55, tone_shift=-1, sun_crown=False, lower_belly=True)
    sculpt_maple_shelf(
        mc, 16, 39, 12, 6, mat="maple_crimson", seed=59, sun_crown=True, lower_belly=True,
        accent_mat="autumn_amber", accent_tone=4,
    )
    sculpt_maple_shelf(mc, 30, 38, 11, 5, mat="maple_crimson", seed=63, sun_crown=False, lower_belly=True)

    cast_canopy_crevice(mc, 22, 33, 11, 4)
    cast_canopy_crevice(mc, 72, 34, 12, 4)

    # Tier B — Broad mid-canopy scarlet & sunset-vermilion shelves (x=5..89, y=18..36)
    sculpt_maple_shelf(mc, 75, 29, 14, 6, mat="maple_crimson", seed=67, sun_crown=False, lower_belly=True)
    sculpt_maple_shelf(mc, 57, 29, 14, 6, mat="maple_crimson", seed=71, sun_crown=True, lower_belly=True)
    sculpt_maple_shelf(
        mc, 39, 28, 14, 6, mat="maple_crimson", seed=75, sun_crown=True, lower_belly=True,
        accent_mat="autumn_amber", accent_tone=4,
    )
    sculpt_maple_shelf(
        mc, 19, 27, 14, 6, mat="maple_crimson", seed=79, sun_crown=True, lower_belly=False,
        accent_mat="autumn_amber", accent_tone=5,
    )

    cast_canopy_crevice(mc, 46, 22, 16, 4)

    # Tier C — Glowing upper-mid fiery scarlet & amber transition shelves (y=11..26)
    sculpt_maple_shelf(
        mc, 64, 19, 14, 6, mat="maple_crimson", seed=83, sun_crown=True, lower_belly=False,
        accent_mat="autumn_amber", accent_tone=4,
    )
    sculpt_maple_shelf(
        mc, 24, 18, 14, 6, mat="maple_crimson", seed=87, sun_crown=True, lower_belly=False,
        accent_mat="autumn_amber", accent_tone=5,
    )
    sculpt_maple_shelf(
        mc, 45, 19, 15, 6, mat="maple_crimson", seed=91, sun_crown=True, lower_belly=False,
        accent_mat="autumn_amber", accent_tone=5,
    )

    # Tier D — Towering 45-deg top-left sunlit fiery amber-into-scarlet crown apex (y=3..17, zero dark top ring!)
    sculpt_maple_shelf(
        mc, 52, 11, 14, 6, mat="maple_crimson", seed=95, sun_crown=True, lower_belly=False,
        accent_mat="autumn_amber", accent_tone=5,
    )
    sculpt_maple_shelf(
        mc, 35, 9, 15, 6, mat="autumn_amber", seed=99, sun_crown=True, lower_belly=False,
    )

    # Interlocking scarlet & fiery-amber leaf tufts melting amber crown ridge seamlessly into crimson shelves
    for idx, (tx, ty, tw, th, tm, tt) in enumerate([
        (30, 5, 6, 3, "autumn_amber", 5),
        (38, 5, 6, 3, "autumn_amber", 5),
        (24, 8, 6, 3, "autumn_amber", 5),
        (46, 8, 6, 3, "autumn_amber", 4),
        (16, 14, 6, 3, "autumn_amber", 5),
        (32, 13, 7, 3, "maple_crimson", 6),
        (41, 13, 7, 3, "maple_crimson", 5),
        (54, 13, 6, 3, "maple_crimson", 6),
        (22, 21, 7, 3, "maple_crimson", 6),
        (35, 22, 7, 3, "maple_crimson", 5),
        (49, 23, 6, 3, "maple_crimson", 5),
        (65, 22, 6, 3, "maple_crimson", 5),
        (12, 34, 6, 3, "autumn_amber", 4),
        (20, 35, 6, 3, "maple_crimson", 5),
        (59, 33, 6, 3, "maple_crimson", 4),
        (76, 36, 6, 3, "maple_crimson", 3),
    ]):
        paint_tuft(mc, tx, ty, tw, th, tm, tt, shape=idx + 3)

    # Crisp serrated maple wing tips along outer bough margins (palmate momiji silhouette)
    for sx, sy, smat, st, dx in (
        (24, 5, "autumn_amber", 5, -1),
        (13, 14, "autumn_amber", 5, -1),
        (7, 25, "maple_crimson", 6, -1),
        (5, 37, "maple_crimson", 5, -1),
        (13, 43, "maple_crimson", 3, -1),
        (60, 8, "maple_crimson", 6, 1),
        (75, 17, "maple_crimson", 5, 1),
        (86, 28, "maple_crimson", 3, 1),
        (90, 40, "maple_crimson", 2, 1),
    ):
        paint_serrated_tuft(mc, sx, sy, 5, smat, st, dir_x=dx)

    # Subtle connected under-bough bark fork glimpses tucked strictly inside deep lower canopy shadow pockets
    for bx, by in ((26, 32), (63, 33)):
        mc.R(bx, by, 3, 2, "red_cedar", 2)
        mc.R(bx + 1, by + 1, 2, 2, "red_cedar", 0)

    polish_canvas(mc, max_pinhole_y=52)
    mc.foot_shadow(17, 74, 60, h=2, mat="maple_crimson", t=0)
    mc.foot_shadow(22, 75, 51, h=2, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    out_path = OUT_DIR / "bd-eco-elder-crimson-maple.png"
    canvas = build_elder_crimson_maple(ramps)
    canvas.save(out_path)
    print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
