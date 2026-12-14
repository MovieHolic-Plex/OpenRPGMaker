#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b06 (2 sprites).

Generates ONLY the 2 target grove sprites into bd_eco_b06/pieces/<id>.png:
  - bd-eco-grove-duo-overlap.png   (64x64, 4x4 tiles, 버들 대소 2주 중첩목)
  - bd-eco-grove-conifer-triad.png (80x64, 5x4 tiles, 버들 침엽 3주 숲군상)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9"
sys.path.insert(0, f"{REPO_ROOT}/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b06/pieces")


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-7px stepped pixel tuft pad with optional corner notches (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def draw_limb(
    c: MaterialCanvas, pts: Sequence[tuple[float, float, float]], *, mat: str = "bark", lit_bias: int = 0, seed: int = 0
) -> None:
    """Sculpt a chunky >=3-10px 3/4 tapered furrowed bark trunk, forked bough, or root flare."""
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.4))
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
                    if rel < 0.28:
                        tone = 3 + lit_bias
                    elif rel < 0.58:
                        tone = (3 if (plate == 0 and rel < 0.44) else 2) + lit_bias
                    elif rel < 0.82:
                        tone = (0 if (rad >= 3.2 and plate == 2 and 0.56 < rel < 0.70) else 1) + min(0, lit_bias)
                    else:
                        tone = 0
                    c.P(px, py, mat, max(0, min(3, tone)))


def keyaki_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    seed: int,
    tone_shift: int = 0,
    sun_crown: bool = True,
    lower_skirt: bool = False,
) -> None:
    """Sculpt one 3D multi-tuft Keyaki/Oak foliage lobe with serrated leaf projections.

    Avoids internal dark 'bun' outlines between stacked upper lobes: deepest tone 0 is placed
    strictly on true lower under-canopy bellies (`lower_skirt=True`), shaded right overhangs,
    and inter-tree overlap crevices, while top-left sunlit crowns stay open at tones 4..5.
    """
    # Overlapping irregular leaf-tuft sub-masses + lively serrated perimeter leaf tips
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
        w_b, h_b = max(4, bw), max(3, bh)
        bx, by = cx + ox + jx - w_b // 2, cy + oy - h_b // 2
        for dy in range(h_b):
            for dx in range(w_b):
                if (dy in (0, h_b - 1)) and (dx in (0, w_b - 1)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < c.w - 1 and 1 <= py < c.h - 1:
                    pts.add((px, py))

    # Soft 1-step leaf pocket shadow cast onto background foliage above/left (no harsh full-ring black line)
    for (px, py) in pts:
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] == "foliage":
                c.P(px, py - 1, "foliage", max(1, g[1] - 1))

    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        score = -0.56 * nx - 0.80 * ny + shelf
        t = (5 if sun_crown else 4) if score > 0.52 else 4 if score > 0.14 else 3 if score > -0.24 else 2 if score > -0.60 else 1
        _, ct = tex_cluster(px, py, "foliage", t + tone_shift, s=seed + 19, scale=3, amt=0.26)
        tone = max(1, min(5, ct))

        is_bot = (px, py + 1) not in pts
        is_rt = (px + 1, py) not in pts
        is_top = (px, py - 1) not in pts
        is_lf = (px - 1, py) not in pts
        if lower_skirt and is_bot and ny > 0.30:
            tone = 0 if ny > 0.56 else min(tone, 1)
        elif is_rt and nx > 0.48 and ny > 0.05:
            tone = 0 if (lower_skirt and ny > 0.35) else min(tone, 1)
        elif is_bot and ny > 0.42:
            # Upper/mid lobe lower edge: scalloped leaf-pocket shadow (alternating tone 2 and tone 1 tufts)
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.25) else 2)
        elif (is_top or is_lf) and nx <= 0.24 and ny <= 0.24:
            tone = max(tone, 4 if sun_crown else 3)
        c.P(px, py, "foliage", tone)

    # Crisp stepped 4-6px foreground Keyaki leaf tufts + localized 2x3 deep leaf-cleft pockets
    tufts = [
        (-rx // 2, -ry // 2, 5, 3, min(5, 5 + tone_shift)),
        (0, -ry // 2 - 1, 5, 3, min(5, 5 + tone_shift)),
        (-rx // 2 - 2, -1, 5, 3, max(3, min(5, 4 + tone_shift))),
        (1, -2, 5, 3, max(3, min(5, 4 + tone_shift))),
        (-3, 2, 5, 3, max(2, min(4, 3 + tone_shift))),
        (rx // 2 - 2, 1, 5, 3, max(1, min(3, 2 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, "foliage", tt, notch=(1 + (idx % 3)))
            if 3 <= tt <= 4 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                pad(c, cx + ox + 1, cy + oy + 3, 3, 2, "foliage", max(1, tt - 2), notch=0)


def spruce_whorl(
    c: MaterialCanvas, cx: int, y_top: int, top_hw: int, bot_hw: int, h: int, *, fingers: int, top_tier: bool, seed: int
) -> None:
    """Sculpt one 3/4 conical conifer bough whorl flaring diagonally into scalloped drooping needle plumes."""
    for dy in range(h - 1):
        hw = int(round(top_hw + (bot_hw - top_hw) * (dy / max(1.0, float(h - 2)))))
        for dx in range(-hw, hw + 1):
            px, py = cx + dx, y_top + dy
            rel = dx / max(1.0, float(hw))
            base = (4 if dy < h - 3 else 3) if rel < -0.36 else (3 if dy < h - 3 else 2) if rel < 0.16 else (2 if dy < h - 3 else 1) if rel < 0.60 else (1 if dy < h - 3 else 0)
            _, ct = tex_cluster(px, py, "foliage", base, s=seed + 13, scale=3, amt=0.22)
            c.P(px, py, "foliage", max(1 if (rel < 0.55 and dy < h - 2) else 0, min(5, ct)))

    total_w, x0 = bot_hw * 2, cx - bot_hw
    for k in range(fingers):
        fx0 = x0 + (k * total_w) // fingers
        fw = max(3, (x0 + ((k + 1) * total_w) // fingers) - fx0 + (1 if k < fingers - 1 else 0))
        rel = ((fx0 + fw * 0.5) - cx) / max(1.0, float(bot_hw))
        tip_y = y_top + h - 2 + int(round((1.0 - min(1.0, abs(rel) ** 1.3)) * 3.0))
        pad(c, fx0 + 1, tip_y, max(2, fw - 1), 2, "foliage", 0, notch=12)

        if rel < -0.28:
            pad(c, fx0, tip_y - 4, fw, 4, "foliage", 3, notch=5)
            pad(c, fx0, tip_y - 5, max(3, fw - 1), 4, "foliage", 4, notch=1)
            pad(c, fx0 + 1, tip_y - 5, max(2, fw - 2), 2, "foliage", 5, notch=0)
            c.HL(fx0 + 1, tip_y - 1, max(2, fw - 2), "foliage", 2)
        elif rel < 0.24:
            pad(c, fx0, tip_y - 4, fw, 4, "foliage", 2, notch=12)
            pad(c, fx0, tip_y - 5, max(3, fw - 1), 4, "foliage", 3, notch=3)
            pad(c, fx0 + 1, tip_y - 6, max(2, fw - 2), 3, "foliage", 4, notch=1)
            if top_tier or k == 1:
                c.R(fx0 + 1, tip_y - 6, 2, 2, "foliage", 5)
        else:
            pad(c, fx0, tip_y - 4, fw, 4, "foliage", 1, notch=10)
            pad(c, fx0, tip_y - 5, max(2, fw - 1), 3, "foliage", 2, notch=2)
            if rel < 0.65:
                pad(c, fx0, tip_y - 5, 2, 2, "foliage", 3, notch=0)

        if k < fingers - 1:
            c.R(fx0 + fw - 1, tip_y - 3, 1, 3, "foliage", 0)
            c.P(fx0 + fw - 2, tip_y - 2, "foliage", 1)


def draw_conifer_tree(c: MaterialCanvas, cx: int, y_apex: int, y_base: int, max_hw: int, tiers: int, *, seed: int) -> None:
    """Build a complete 3/4 tiered conical conifer (trunk + root flare + overlapping whorls + chunky spire)."""
    crown_bot = y_base - 8
    tw = 3 if max_hw >= 15 else 2
    draw_limb(c, [(cx, y_apex + 10, tw * 0.6), (cx, crown_bot, tw * 0.95), (cx, y_base - 2, tw * 1.2)], seed=seed)
    draw_limb(c, [(cx - 1, y_base - 4, tw * 0.8), (cx - max_hw // 2, y_base - 1, 1.5)], seed=seed + 3)
    draw_limb(c, [(cx + 1, y_base - 4, tw * 0.75), (cx + max_hw // 2, y_base - 1, 1.5)], lit_bias=-1, seed=seed + 5)
    c.R(cx - tw, crown_bot, tw * 2 + 1, 3, "bark", 0)

    span_y = max(14, crown_bot - (y_apex + 4))
    for i in range(tiers):
        f_bot, f_top = 1.0 - (i / float(tiers)), 1.0 - ((i + 1) / float(tiers))
        y_t = y_apex + 4 + int(round(span_y * f_top * 0.88))
        h_w = max(6, int(round(span_y / float(tiers) + 3.2)))
        b_hw = max(4, int(round(3 + (max_hw - 3) * (f_bot ** 0.88))))
        t_hw = max(2, int(round(1.5 + (max_hw - 3) * (f_top ** 0.92))))
        f_cnt = 6 if b_hw >= 15 else 5 if b_hw >= 11 else 4 if b_hw >= 8 else 3
        spruce_whorl(c, cx, y_t, t_hw, b_hw, h_w, fingers=f_cnt, top_tier=(i >= tiers - 2), seed=seed + i * 11)
        if i in (1, 3) and b_hw >= 10:
            c.R(cx - 1, y_t + h_w - 2, 2, 2, "bark", 1 if i == 1 else 2)

    pad(c, cx - 2, y_apex + 2, 5, 4, "foliage", 3, notch=3)
    c.R(cx - 1, y_apex, 2, 3, "foliage", 4)
    c.VL(cx - 2, y_apex + 2, 3, "foliage", 5)
    c.P(cx - 1, y_apex, "foliage", 5)
    c.VL(cx + 2, y_apex + 3, 3, "foliage", 1)


def cast_overlap_crevice(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Darken background foliage/bark inside an overlapping foreground crown halo for deep 3/4 separation."""
    for py in range(max(0, cy - ry), min(c.h, cy + ry + 1)):
        for px in range(max(0, cx - rx), min(c.w, cx + rx + 1)):
            d = ((px - cx) / max(1.0, float(rx))) ** 2 + ((py - cy) / max(1.0, float(ry))) ** 2
            if d <= 1.0:
                g = c.get(px, py)
                if g and g[0] in ("foliage", "moss"):
                    c.P(px, py, g[0], 0 if d < 0.62 else min(g[1], 1))
                elif g and g[0] == "bark":
                    c.P(px, py, "bark", 0)


def draw_natural_moss_boulder(c: MaterialCanvas, x: int, y: int, w: int, h: int) -> None:
    """Sculpt an organic multi-faceted 3/4 woodland slate boulder (~40% top plane, stepped rock shelves & moss)."""
    t1, t2 = max(4, int(round(h * 0.38))), max(5, int(round(h * 0.46)))
    mid_x = x + (w * 5) // 9
    # Irregular organic rock mass silhouette
    c.poly(
        [
            (x + 5, y + 1), (mid_x, y), (x + w - 4, y + 2), (x + w - 1, y + 6),
            (x + w - 1, y + h - 3), (x + w - 5, y + h - 1), (x + 3, y + h - 1),
            (x, y + h - 4), (x + 1, y + 5),
        ],
        lambda px, py: ("stone", 2 if px < mid_x + 1 else 1),
    )
    # Two-shelf stepped 3/4 sunlit top plane (left-upper dome + slightly stepped right-front shoulder)
    c.poly(
        [
            (x + 5, y + 1), (mid_x, y), (x + w - 4, y + 2), (x + w - 2, y + t1),
            (mid_x + 1, y + t2), (x + 3, y + t1 + 1), (x + 1, y + 5),
        ],
        lambda px, py: ("stone", 4 if (px - x) + (py - y) < (w // 2 + 4) else 3),
    )
    # Stepped natural front bevel (broken into 2 diagonal/offset rock ridges — zero straight brick bar)
    c.HL(x + 3, y + t1 + 1, max(3, mid_x - x - 3), "stone", 4)
    c.HL(mid_x, y + t2, max(3, x + w - mid_x - 3), "stone", 3)
    c.HL(x + 3, y + t1 + 2, max(3, mid_x - x - 3), "stone", 1)
    c.HL(mid_x, y + t2 + 1, max(3, x + w - mid_x - 3), "stone", 0)

    # Left stepped rock shelf + diagonal fracture cleft + shaded lower-right face
    pad(c, x + 2, y + t1 + 3, max(4, mid_x - x - 3), max(2, h - t1 - 5), "stone", 2, notch=5)
    c.HL(x + 3, y + t1 + 3, max(3, (mid_x - x) // 2), "stone", 3)
    c.line(mid_x - 1, y + t2, mid_x - 2, y + h - 2, "stone", 0)
    c.line(mid_x, y + t2 + 1, mid_x - 1, y + h - 2, "stone", 0)
    pad(c, x + w - 5, y + t1 + 2, 4, max(3, h - t1 - 3), "stone", 0, notch=2)
    c.HL(x + 3, y + h - 1, w - 6, "stone", 0)

    # Lush stepped moss cushions draping over the boulder's sunlit left shoulder & rock cleft
    pad(c, x + 2, y + 1, max(5, (w * 2) // 5), 4, "moss", 3, notch=5)
    pad(c, x + 3, y, max(4, (w * 2) // 5 - 2), 3, "moss", 4, notch=3)
    c.R(x + 4, y + 1, 3, 2, "moss", 5)
    pad(c, mid_x - 2, y + t2 - 2, 6, 3, "moss", 3, notch=3)
    c.R(mid_x - 1, y + t2 - 2, 3, 2, "moss", 4)


def polish_canvas(c: MaterialCanvas, pinhole_max_y: int = 56) -> None:
    """Close accidental 1-2px interior pinholes and eliminate any 1px single-tone confetti."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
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
        updates: list[tuple[int, int, str, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                cur = c.get(x, y)
                if cur is None:
                    continue
                valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                if not valid:
                    updates.append((x, y, "", -1))
                    continue
                nbs = [
                    g for ox in (-1, 0, 1) for oy in (-1, 0, 1)
                    if (ox or oy) and (g := c.get(x + ox, y + oy)) is not None
                ]
                if not any(g == cur for g in nbs) and len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, None if t < 0 else mat, max(0, t))


def build_grove_duo_overlap(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-duo-overlap (64x64, 4x4): Tall 3/4 mother tree + smaller side tree + shared mossy root base."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Shared 3/4 Mossy Woodland Root Mound (sunlit 3/4 top plane y=51..55 + shaded front skirt y=56..59)
    pad(c, 11, 55, 43, 4, "moss", 1, notch=15)
    pad(c, 13, 52, 38, 5, "moss", 2, notch=15)
    pad(c, 15, 51, 33, 4, "moss", 3, notch=15)
    pad(c, 16, 51, 13, 3, "moss", 4, notch=3)
    pad(c, 18, 51, 5, 2, "moss", 5, notch=1)
    pad(c, 33, 52, 10, 3, "moss", 4, notch=3)
    c.R(35, 52, 4, 2, "moss", 5)
    pad(c, 14, 57, 37, 2, "moss", 0, notch=12)
    draw_natural_moss_boulder(c, 30, 52, 11, 7)

    # 2. Shaded interior back-canopy volume behind mother tree's forked boughs
    keyaki_lobe(c, 33, 24, 11, 8, seed=7, tone_shift=-1, sun_crown=False, lower_skirt=True)

    # 3. Tall Mother Tree Trunk (x=20..29, rooted at y=55) + 3-way forked boughs + shared root bridge
    draw_limb(c, [(24, 55, 4.7), (24, 48, 4.1), (23, 41, 3.7)], seed=11)
    draw_limb(c, [(21, 52, 3.1), (15, 56, 2.4), (11, 58, 1.6)], seed=13)
    draw_limb(c, [(24, 53, 2.9), (23, 57, 2.2), (21, 59, 1.6)], seed=17)
    draw_limb(c, [(27, 52, 3.0), (34, 54, 2.3), (41, 56, 2.1)], lit_bias=-1, seed=19)
    # Visible Y-forked upper boughs supporting the tall mother tree's canopy (like oak-copse-triad)
    draw_limb(c, [(22, 41, 3.0), (16, 35, 2.4), (11, 29, 1.9)], seed=23)
    draw_limb(c, [(23, 40, 2.9), (23, 31, 2.4), (22, 23, 2.0)], seed=25)
    draw_limb(c, [(25, 41, 2.8), (32, 34, 2.3), (37, 27, 1.8)], lit_bias=-1, seed=29)
    c.R(22, 44, 3, 4, "bark", 0)
    c.R(15, 34, 4, 2, "bark", 0)
    c.R(22, 34, 4, 2, "bark", 0)

    pad(c, 15, 54, 6, 3, "moss", 4, notch=3)
    c.R(16, 54, 3, 2, "moss", 5)
    pad(c, 25, 55, 5, 2, "moss", 3, notch=0)

    # 4. Mother Tree Multi-Lobed 3/4 Crown (7 feathery stepped Keyaki tuft lobes, zero internal pancake rings!)
    keyaki_lobe(c, 12, 28, 9, 6, seed=31, lower_skirt=True)
    keyaki_lobe(c, 25, 29, 10, 6, seed=37, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 36, 19, 10, 7, seed=41, lower_skirt=False)
    keyaki_lobe(c, 12, 19, 10, 7, seed=47, lower_skirt=False)
    keyaki_lobe(c, 24, 20, 11, 7, seed=53, lower_skirt=False)
    keyaki_lobe(c, 18, 11, 10, 7, seed=59, lower_skirt=False)
    keyaki_lobe(c, 27, 10, 10, 7, seed=63, lower_skirt=False)

    # Peek-through bark branch glimpses inside deep canopy clefts
    for bx, by in ((18, 24), (28, 21), (22, 15)):
        c.R(bx, by, 2, 2, "bark", 2)
        c.P(bx + 1, by + 1, "bark", 0)

    # 5. Deep Inter-Tree Overlap Crevice Shadow cast onto mother tree behind the smaller companion tree
    cast_overlap_crevice(c, 39, 34, 10, 11)

    # 6. Smaller Side Companion Tree (staggered closer in 3/4 Y-depth at x=41..47, y=57, leaning gently right)
    draw_limb(c, [(42, 57, 3.2), (43, 51, 2.7), (45, 44, 2.3)], seed=67)
    draw_limb(c, [(41, 55, 2.2), (38, 58, 1.7)], seed=71)
    draw_limb(c, [(44, 55, 2.3), (49, 58, 1.8), (53, 59, 1.4)], lit_bias=-1, seed=73)
    draw_limb(c, [(44, 45, 2.1), (39, 40, 1.7)], seed=79)
    draw_limb(c, [(46, 45, 2.0), (52, 40, 1.6)], lit_bias=-1, seed=83)
    c.R(43, 44, 4, 2, "bark", 0)
    pad(c, 45, 56, 5, 2, "moss", 3, notch=2)

    # Smaller Side Tree 4-Lobe Stepped Keyaki Crown (x=32..60, y=24..45)
    keyaki_lobe(c, 51, 38, 9, 6, seed=89, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 40, 38, 8, 6, seed=97, lower_skirt=True)
    keyaki_lobe(c, 50, 31, 9, 6, seed=101, lower_skirt=False)
    keyaki_lobe(c, 42, 29, 9, 6, seed=107, lower_skirt=False)
    c.R(45, 36, 2, 2, "bark", 2)

    # Crisp sunlit top-left crown catchlight tufts on both trees (open to sky, zero dark top-left border)
    for tx, ty, tw, th in ((14, 5, 5, 3), (22, 4, 6, 3), (7, 14, 5, 3), (38, 24, 5, 3), (44, 25, 5, 2)):
        pad(c, tx, ty, tw, th, "foliage", 5, notch=3)

    polish_canvas(c, pinhole_max_y=55)
    c.foot_shadow(10, 58, 44, h=2, mat="foliage", t=0)
    c.foot_shadow(15, 59, 37, h=2, mat="foliage", t=0)
    return c


def build_grove_conifer_triad(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-conifer-triad (80x64, 5x4): Three staggered 3/4 conical conifers + deep crevices + mossy boulder."""
    c = MaterialCanvas(80, 64, ramps)

    # Continuous mossy woodland floor cushion tying all three conifer bases & boulder cleanly (zero holes)
    pad(c, 12, 54, 56, 5, "moss", 1, notch=15)
    pad(c, 15, 52, 50, 5, "moss", 2, notch=15)
    pad(c, 44, 49, 12, 6, "foliage", 0, notch=3)
    pad(c, 16, 53, 9, 2, "moss", 3, notch=3)

    # 1. TREE 1 (Back-Center Tallest Spire Conifer: cx=43, apex y=2, base y=56, 6 conical whorls)
    draw_conifer_tree(c, cx=43, y_apex=2, y_base=56, max_hw=17, tiers=6, seed=11)

    # Deep inter-tree cast shadow crevice on Tree 1's left flank before painting foreground-left Tree 2
    cast_overlap_crevice(c, 27, 34, 9, 17)

    # 2. TREE 2 (Mid-Left Medium Conifer: cx=20, apex y=10, base y=58, staggered forward-left in 3/4 depth)
    draw_conifer_tree(c, cx=20, y_apex=10, y_base=58, max_hw=15, tiers=5, seed=37)
    pad(c, 12, 56, 5, 2, "moss", 4, notch=1)
    c.R(13, 56, 3, 1, "moss", 5)

    # Deep cast shadow crevices behind foreground boulder & right-front Tree 3
    cast_overlap_crevice(c, 38, 51, 13, 6)
    cast_overlap_crevice(c, 55, 39, 9, 15)

    # 3. NATURAL MOSSY 3/4 SLATE BOULDER nestled in the foreground pocket (x=27..49, y=45..59)
    draw_natural_moss_boulder(c, 27, 45, 23, 14)

    # 4. TREE 3 (Front-Right Compact Young Conifer: cx=62, apex y=18, base y=59, closest right Y-depth)
    draw_conifer_tree(c, cx=62, y_apex=18, y_base=59, max_hw=13, tiers=4, seed=71)
    pad(c, 53, 57, 5, 2, "moss", 3, notch=1)
    c.R(54, 57, 3, 1, "moss", 4)

    polish_canvas(c, pinhole_max_y=56)
    c.foot_shadow(11, 57, 20, h=2, mat="foliage", t=0)
    c.foot_shadow(26, 58, 26, h=2, mat="foliage", t=0)
    c.foot_shadow(53, 58, 18, h=2, mat="foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in (
        ("bd-eco-grove-duo-overlap", build_grove_duo_overlap),
        ("bd-eco-grove-conifer-triad", build_grove_conifer_triad),
    ):
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
