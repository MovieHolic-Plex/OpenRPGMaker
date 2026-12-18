#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b62 (1 sprite).

Generates ONLY:
  - bd-eco-elder-redpine-patriarch.png (96x96 px = 6x6 tiles, 버들 천년 학소나무 대적송)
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
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b62/pieces")


def tuft_pad(mc: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a crisp 2-7px stepped pixel cluster pad with corner notches (zero radial blobs)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 2:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if h >= 3 and (((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1)):
                    continue
            mc.P(x + dx, y + dy, mat, t)


def sculpt_granite_mass(
    mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, top_ratio: float = 0.40, seed: int = 11, shade_bias: int = 0
) -> None:
    """Sculpt an angular multi-faceted 3/4 granite crag block (~40% visible top plateau + cliff facets)."""
    top_h = max(6, int(round(h * top_ratio)))
    step_x1, step_x2 = x + (w * 3) // 8, x + (w * 6) // 9
    body_poly = [
        (x + 6, y + 2), (step_x1, y), (step_x2, y + 1), (x + w - 5, y + 3),
        (x + w - 1, y + 8), (x + w - 1, y + h - 4), (x + w - 6, y + h - 1), (step_x2 - 2, y + h),
        (step_x1 - 2, y + h - 1), (x + 4, y + h - 2), (x, y + h - 6), (x + 1, y + 6),
    ]

    def shade_front(px: int, py: int) -> tuple[str, int]:
        rx_f = (px - x) / max(1.0, float(w))
        ry_f = (py - (y + top_h)) / max(1.0, float(h - top_h))
        base = (3 if ry_f < 0.50 else 2) if rx_f < 0.38 else (2 if ry_f < 0.58 else 1) if rx_f < 0.72 else (1 if ry_f < 0.42 else 0)
        _, ct = tex_cluster(px, py, "slate_stone", base + shade_bias, s=seed + 23, scale=3, amt=0.28)
        return ("slate_stone", max(0, min(4, ct)))

    mc.poly(body_poly, shade_front)

    t_left, t_mid, t_right = y + top_h - 1, y + top_h + 1, y + top_h - 1
    top_poly = [
        (x + 6, y + 2), (step_x1, y), (step_x2, y + 1), (x + w - 5, y + 3),
        (x + w - 2, t_right), (step_x2, t_mid), (step_x1 - 1, t_mid), (x + 3, t_left), (x + 1, y + 6),
    ]

    def shade_top(px: int, py: int) -> tuple[str, int]:
        rx_f = (px - x) / max(1.0, float(w))
        ry_f = (py - y) / max(1.0, float(top_h))
        base = 5 if (rx_f * 0.65 + ry_f * 0.40 < 0.46) else (4 if rx_f < 0.80 else 3)
        _, ct = tex_cluster(px, py, "slate_stone", base + shade_bias, s=seed + 7, scale=4, amt=0.25)
        return ("slate_stone", max(2, min(5, ct)))

    mc.poly(top_poly, shade_top)

    w1, w2, w3 = max(3, step_x1 - x - 4), max(3, step_x2 - step_x1 + 1), max(3, (x + w - 3) - step_x2)
    mc.HL(x + 3, t_left, w1, "slate_stone", min(5, 5 + shade_bias))
    mc.HL(x + 3, t_left + 1, w1, "slate_stone", max(1, 2 + shade_bias))
    mc.HL(step_x1 - 1, t_mid, w2, "slate_stone", max(3, 4 + shade_bias))
    mc.HL(step_x1 - 1, t_mid + 1, w2, "slate_stone", max(0, 1 + shade_bias))
    mc.HL(step_x2, t_right, w3, "slate_stone", max(2, 3 + shade_bias))
    mc.HL(step_x2, t_right + 1, w3, "slate_stone", 0)

    for k, fx in enumerate((step_x1 - 1, step_x2)):
        y_start = t_mid + 1 if k == 0 else t_right + 1
        for dy in range(max(2, h - (y_start - y) - 2)):
            ox = -1 if (dy // 4) % 2 == 1 else 0
            mc.P(fx + ox, y_start + dy, "slate_stone", 0)
            mc.P(fx + ox + 1, y_start + dy, "slate_stone", 1 if k == 0 else 0)
            if k == 0 and dy % 5 in (1, 2):
                mc.P(fx + ox - 1, y_start + dy, "slate_stone", min(5, 4 + shade_bias))

    shelf_y = t_mid + max(4, (h - top_h) // 2)
    if shelf_y < y + h - 3:
        tuft_pad(mc, x + 5, shelf_y - 1, max(5, w1 - 1), 3, "slate_stone", max(2, 4 + shade_bias), notch=3)
        mc.HL(x + 5, shelf_y + 2, max(4, w1 - 2), "slate_stone", max(0, 1 + shade_bias))
        tuft_pad(mc, step_x1 + 1, shelf_y + 1, max(4, w2 - 3), 3, "slate_stone", max(1, 3 + shade_bias), notch=3)
    mc.HL(x + 4, y + h - 1, max(4, w - 9), "slate_stone", 0)


def draw_redpine_limb(
    mc: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    lit_bias: int = 0,
    seed: int = 5,
    root_mode: bool = False,
) -> None:
    """Sculpt a 3D 45-deg top-left lit red-pine trunk/bough/root cylinder with scaly bark plates."""
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.6))
        horiz = abs(x1 - x0) > abs(y1 - y0) * 1.15
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.68)), int(math.ceil(cy + rad * 0.68))
            span_x, span_y = max(1.0, float(ix1 - ix0)), max(1.0, float(iy1 - iy0))

            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(0.9, rad)) ** 2 + ((py - cy) / max(0.75, rad * 0.72)) ** 2 > 1.06:
                        continue
                    rel_x, rel_y = (px - ix0) / span_x, (py - iy0) / span_y
                    cyl = (rel_y * 0.66 + rel_x * 0.34) if horiz else (rel_x * 0.78 + rel_y * 0.22)
                    plate = ((py + seed) // 3) * 3 + ((px + (py // 3)) // 2)
                    fissure = (rad >= 2.6) and (plate % 5 == 0) and (0.30 < cyl < 0.80)
                    use_red = (not root_mode) and (py < 58 or (py < 63 and plate % 2 == 0))

                    if cyl < 0.26:
                        mat = "red_cedar" if (py >= 45 or root_mode) else "terracotta"
                        tone = 5 + lit_bias
                    elif cyl < 0.56:
                        mat = "terracotta" if use_red else "red_cedar"
                        base_t = (3 if fissure else 5) if use_red else (3 if fissure else 4)
                        tone = base_t + (min(0, lit_bias) if use_red else lit_bias)
                    elif cyl < 0.78:
                        if use_red and not fissure:
                            mat, tone = "terracotta", 3 + min(0, lit_bias)
                        else:
                            mat, tone = "red_cedar", (1 if fissure else 2) + min(0, lit_bias)
                    elif cyl < 0.91:
                        mat, tone = ("terracotta", 1) if use_red else ("red_cedar", 1)
                    else:
                        mat, tone = "red_cedar", 0
                    mc.P(px, py, mat, max(0, min(5 if mat == "terracotta" else 6, tone)))


def sculpt_pine_cloud_pad(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    seed: int,
    tone_shift: int = 0,
    sun_crest: bool = True,
    lower_tier: bool = False,
) -> None:
    """Sculpt a horizontal sweeping 3/4 Red-Pine needle cloud tier (`송엽 층운 패드`)."""
    fan_blocks = [
        (0, 1, rx * 2 - 6, ry * 2 - 3),
        (-rx // 2, 1, rx - 1, max(3, ry * 2 - 4)),
        (rx // 2, 2, rx - 1, max(3, ry * 2 - 4)),
        (-rx // 4 - 1, -ry + 2, max(6, (rx * 3) // 4), 4),
        (-2, -ry + 1, max(5, rx // 2 + 1), 3),
        (rx // 3, -ry + 3, max(5, (rx * 2) // 3), 4),
        (-rx // 2 - 2, -ry + 4, max(5, rx // 2), 3),
        (-rx + 2, 2, 7, max(3, ry - 1)),
        (rx - 2, 3, 7, max(3, ry - 1)),
        (-rx // 2 + 1, ry - 1, max(5, rx // 2 + 2), 3),
        (2, ry, max(5, rx // 2 + 2), 3),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(fan_blocks):
        jx = ((seed + idx * 5) % 3) - 1 if idx >= 1 else 0
        wb, hb = max(4, bw), max(3, bh)
        bx, by = cx + ox + jx - wb // 2, cy + oy - hb // 2
        for dy in range(hb):
            for dx in range(wb):
                if (dy in (0, hb - 1)) and (dx in (0, wb - 1)):
                    continue
                if wb >= 7 and dy == 0 and (dx in (1, wb - 2)):
                    continue
                px, py = bx + dx, by + dy
                if 2 <= px < mc.w - 2 and 2 <= py < mc.h - 2:
                    pts.add((px, py))

    wing_tufts = [
        (-rx - 1, 2, 5, 2), (-rx + 1, -1, 5, 2), (-rx + 3, 4, 5, 2),
        (rx - 3, 3, 5, 2), (rx - 4, 0, 5, 2), (rx - 2, 5, 4, 2),
        (-rx // 3 - 2, -ry, 5, 2), (2, -ry + 1, 5, 2),
    ]
    for idx, (ox, oy, tw, th) in enumerate(wing_tufts):
        tx = cx + ox + (((seed + idx) % 2) if ox < 0 else -((seed + idx) % 2))
        for dy in range(th):
            for dx in range(tw):
                if dy == 0 and ((ox < 0 and dx == 0) or (ox >= 0 and dx == tw - 1)):
                    continue
                px, py = tx + dx, cy + oy + dy
                if 2 <= px < mc.w - 2 and 2 <= py < mc.h - 2:
                    pts.add((px, py))

    notches: set[tuple[int, int]] = set()
    for px in range(cx - rx + 4, cx + rx - 3, 5):
        nx_slot = px + ((seed // 3) % 2)
        for py in range(cy + ry + 3, cy + 1, -1):
            if (nx_slot, py) in pts:
                notches.add((nx_slot, py))
                if (nx_slot + 1, py) in pts and (nx_slot + 1, py + 1) not in pts:
                    notches.add((nx_slot + 1, py))
                break
    pts.difference_update(notches)
    if not pts:
        return

    for (px, py) in pts:
        if (px, py - 1) not in pts and mc.on(px, py - 1):
            g = mc.get(px, py - 1)
            if g and g[0] == "pine_teal":
                mc.P(px, py - 1, "pine_teal", max(0, g[1] - 2))

    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        fan_rib = ((((px - cx) // 3) * 2 + ((py - cy) // 2) + seed) % 3 - 1) * 0.18
        sc = -0.48 * nx - 0.84 * ny + fan_rib
        base = (5 if sun_crest else 4) if sc > 0.72 else 4 if sc > 0.30 else 3 if sc > -0.10 else 2 if sc > -0.48 else 1
        _, ct = tex_cluster(px, py, "pine_teal", base + tone_shift, s=seed + 29, scale=3, amt=0.26)
        tone = max(1, min(5, ct))

        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts
        if is_bot and ny > 0.18:
            tone = 0 if (ny > 0.46 or lower_tier or nx > 0.30) else min(tone, 1)
        elif is_rt and nx > 0.48 and ny > -0.05:
            tone = 0 if ny > 0.28 else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.22 and ny <= 0.16:
            tone = max(tone, 5 if sun_crest else 4)
        mc.P(px, py, "pine_teal", tone)

    shelf_specs = [
        (-rx // 3 - 1, -ry // 2 - 1, 5, 2, 5 if sun_crest else 4),
        (1, -ry // 2, 5, 2, 5 if sun_crest else 4),
        (-rx + 4, 1, 5, 2, max(3, 4 + tone_shift)),
        (-rx // 2 + 2, 0, 6, 2, max(3, 4 + tone_shift)),
        (3, 0, 6, 2, max(2, 3 + tone_shift)),
        (rx // 2 - 2, 1, 5, 2, max(2, 2 + tone_shift)),
        (-rx // 3, 2, 5, 2, max(1, 2 + tone_shift)),
        (4, 3, 5, 2, 1),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(shelf_specs):
        tx, ty = cx + ox, cy + oy
        if (tx + 2, ty + 1) in pts:
            tuft_pad(mc, tx, ty, tw, th, "pine_teal", min(5, max(1, tt)), notch=(1 + (idx % 3)))
            if 3 <= tt <= 5 and (tx + 2, ty + 2) in pts:
                tuft_pad(mc, tx + 1, ty + 2, 4, 1, "pine_teal", max(1, tt - 2), notch=0)

    if sun_crest and tone_shift >= 0:
        for ox, oy, tw in ((-rx // 3, -ry + 1, 4), (-2, -ry, 4)):
            if (cx + ox + 1, cy + oy + 1) in pts:
                tuft_pad(mc, cx + ox, cy + oy, tw, 2, "pine_teal", 6, notch=3)


def cast_shadow_ellipse(
    mc: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, targets: Sequence[str], drop: int = 2
) -> None:
    """Cast a grounded 3/4 ambient shadow pocket onto underlying crag/foliage surfaces."""
    for py in range(max(0, cy - ry), min(mc.h, cy + ry + 1)):
        for px in range(max(0, cx - rx), min(mc.w, cx + rx + 1)):
            d = ((px - cx) / max(1.0, float(rx))) ** 2 + ((py - cy) / max(1.0, float(ry))) ** 2
            if d <= 1.0 and (g := mc.get(px, py)) and g[0] in targets:
                mc.P(px, py, g[0], max(0, g[1] - (drop if d < 0.60 else max(1, drop - 1))))


def polish_canvas(mc: MaterialCanvas, max_pinhole_y: int = 88) -> None:
    """Close accidental 1px interior pinholes and absorb isolated 1px single-tone confetti."""
    for _ in range(2):
        fills = [
            (x, y, max(set(nbs), key=nbs.count))
            for y in range(1, min(mc.h - 1, max_pinhole_y))
            for x in range(1, mc.w - 1)
            if not mc.on(x, y)
            and len(nbs := [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy))]) == 4
        ]
        for x, y, (mat, t) in fills:
            mc.P(x, y, mat, t)

    for _ in range(2):
        updates: list[tuple[int, int, str | None, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                if (cur := mc.get(x, y)) is None:
                    continue
                orth = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy))]
                if not orth:
                    updates.append((x, y, None, 0))
                    continue
                ring = [g for ox in (-1, 0, 1) for oy in (-1, 0, 1) if (ox or oy) and (g := mc.get(x + ox, y + oy))]
                if not any(g == cur for g in ring) and len(orth) >= 3:
                    best = max(set(orth), key=orth.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def build_elder_redpine_patriarch(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-elder-redpine-patriarch (96x96, 6x6): Thousand-year Red-Bark Pine over 3/4 Granite Crag."""
    mc = MaterialCanvas(96, 96, ramps)

    # 1. Stepped Multi-Terrace 3/4 Granite Crag Outcrop (y=59..91, ~42% visible top planes)
    sculpt_granite_mass(mc, x=21, y=59, w=50, h=30, top_ratio=0.42, seed=13, shade_bias=0)
    cast_shadow_ellipse(mc, cx=63, cy=77, rx=8, ry=10, targets=("slate_stone",), drop=2)
    sculpt_granite_mass(mc, x=58, y=69, w=28, h=22, top_ratio=0.41, seed=31, shade_bias=-1)
    sculpt_granite_mass(mc, x=13, y=76, w=20, h=14, top_ratio=0.43, seed=47, shade_bias=0)
    cast_shadow_ellipse(mc, cx=55, cy=66, rx=12, ry=4, targets=("slate_stone",), drop=2)
    cast_shadow_ellipse(mc, cx=73, cy=73, rx=9, ry=3, targets=("slate_stone",), drop=1)

    for mx, my, mw, mh, mt in (
        (25, 60, 10, 4, 3), (26, 59, 7, 3, 4), (27, 60, 4, 2, 5),
        (16, 77, 7, 3, 3), (17, 76, 4, 2, 4), (63, 70, 8, 3, 2), (64, 70, 5, 2, 3),
    ):
        tuft_pad(mc, mx, my, mw, mh, "moss_olive", mt, notch=3)
    tuft_pad(mc, 38, 65, 7, 3, "autumn_amber", 2, notch=3)
    tuft_pad(mc, 39, 65, 4, 2, "autumn_amber", 3, notch=1)

    # 2. Deep Shaded Back-Canopy Needle Cloud Tiers (behind the sinuous red-bark limbs)
    sculpt_pine_cloud_pad(mc, cx=49, cy=25, rx=14, ry=6, seed=7, tone_shift=-2, sun_crest=False, lower_tier=True)
    sculpt_pine_cloud_pad(mc, cx=28, cy=33, rx=12, ry=5, seed=11, tone_shift=-1, sun_crest=False, lower_tier=True)
    sculpt_pine_cloud_pad(mc, cx=65, cy=31, rx=12, ry=5, seed=17, tone_shift=-2, sun_crest=False, lower_tier=True)

    # 3. Thousand-Year Red-Bark Trunk, Crane-Neck S-Curve, Sweeping Limbs & Asymmetric Roots
    draw_redpine_limb(mc, [(52, 63, 3.0), (60, 66, 2.4), (66, 70, 1.8), (68, 75, 1.4)], lit_bias=-1, seed=19, root_mode=True)
    draw_redpine_limb(
        mc, [(45, 63, 3.8), (35, 66, 3.0), (29, 71, 2.4), (27, 79, 1.8), (26, 84, 1.4)], seed=23, root_mode=True
    )
    draw_redpine_limb(mc, [(48, 64, 3.6), (45, 69, 2.8), (44, 75, 2.1), (45, 79, 1.5)], seed=29, root_mode=True)
    draw_redpine_limb(mc, [(51, 64, 3.2), (55, 68, 2.4), (58, 72, 1.7)], lit_bias=-1, seed=31, root_mode=True)

    draw_redpine_limb(
        mc,
        [(49, 64, 6.4), (46, 57, 5.7), (43, 49, 5.1), (46, 40, 4.4), (48, 30, 3.8), (45, 20, 3.1), (43, 13, 2.3)],
        seed=37,
    )
    draw_redpine_limb(mc, [(43, 48, 3.7), (33, 44, 3.0), (23, 42, 2.5), (15, 42, 1.9)], seed=41)
    draw_redpine_limb(mc, [(46, 32, 3.0), (36, 25, 2.5), (26, 23, 1.9)], seed=43)
    draw_redpine_limb(mc, [(48, 29, 2.8), (59, 25, 2.3), (69, 24, 1.8)], lit_bias=-1, seed=47)
    draw_redpine_limb(mc, [(47, 43, 3.6), (57, 45, 2.9), (67, 48, 2.4), (77, 50, 1.9)], seed=53)

    mc.R(44, 51, 2, 3, "red_cedar", 1)
    mc.P(45, 52, "red_cedar", 0)
    mc.R(39, 47, 3, 2, "red_cedar", 0)
    mc.R(49, 45, 3, 2, "red_cedar", 0)

    tuft_pad(mc, 31, 66, 6, 3, "oak_foliage", 3, notch=3)
    tuft_pad(mc, 32, 65, 4, 2, "oak_foliage", 4, notch=1)
    mc.R(32, 65, 2, 1, "oak_foliage", 5)
    tuft_pad(mc, 57, 68, 5, 3, "oak_foliage", 2, notch=3)
    tuft_pad(mc, 58, 67, 3, 2, "oak_foliage", 3, notch=1)

    # 4. Seven Layered Horizontal Sweeping 3/4 Pine Needle Cloud Canopies (`송엽 층운 수관`)
    sculpt_pine_cloud_pad(mc, cx=76, cy=50, rx=15, ry=6, seed=61, tone_shift=-1, sun_crest=False, lower_tier=True)
    sculpt_pine_cloud_pad(mc, cx=64, cy=36, rx=12, ry=5, seed=67, tone_shift=0, sun_crest=False, lower_tier=False)
    sculpt_pine_cloud_pad(mc, cx=18, cy=41, rx=14, ry=6, seed=71, tone_shift=0, sun_crest=True, lower_tier=True)
    sculpt_pine_cloud_pad(mc, cx=69, cy=23, rx=15, ry=6, seed=79, tone_shift=0, sun_crest=True, lower_tier=False)
    sculpt_pine_cloud_pad(mc, cx=25, cy=23, rx=15, ry=6, seed=83, tone_shift=0, sun_crest=True, lower_tier=False)
    sculpt_pine_cloud_pad(mc, cx=43, cy=33, rx=11, ry=5, seed=89, tone_shift=0, sun_crest=True, lower_tier=True)
    sculpt_pine_cloud_pad(mc, cx=43, cy=12, rx=18, ry=7, seed=97, tone_shift=0, sun_crest=True, lower_tier=False)

    for cx_p, cy_p in ((14, 45), (37, 36), (62, 27), (74, 54)):
        mc.R(cx_p, cy_p, 2, 2, "red_cedar", 2)
        mc.P(cx_p + 1, cy_p + 1, "red_cedar", 0)

    polish_canvas(mc, max_pinhole_y=88)
    mc.foot_shadow(14, 89, 56, h=2, mat="pine_teal", t=0)
    mc.foot_shadow(22, 88, 49, h=2, mat="pine_teal", t=0)
    mc.foot_shadow(59, 90, 25, h=2, mat="pine_teal", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    out_path = OUT_DIR / "bd-eco-elder-redpine-patriarch.png"
    canvas = build_elder_redpine_patriarch(ramps)
    canvas.save(out_path)
    print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
