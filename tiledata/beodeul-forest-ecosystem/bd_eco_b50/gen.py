#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b50 (2 sprites).

Generates ONLY the 2 target 80x64 (5x4 tiles) walkable 3/4 forest archways:
  - bd-eco-arch-sakura-gate.png (80x64, 버들 산벚꽃 아치 숲문)
  - bd-eco-arch-birch-bough.png (80x64, 버들 은자작 휘어진 수관문)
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
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b50/pieces")


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-7px stepped pixel tuft pad with corner notches (zero radial circles)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def draw_cylinder_limb(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str,
    lit_bias: int = 0,
    seed: int = 0,
    lenticels: bool = False,
    birch_mode: bool = False,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, arched bough, or splayed root."""
    hi = c.ramp_len(mat) - 1
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.68)), int(math.ceil(cy + rad * 0.68))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(1.0, rad)) ** 2 + ((py - cy) / max(0.8, rad * 0.72)) ** 2 > 1.05:
                        continue
                    rel = (px - ix0) / span
                    ny_rel = (py - cy) / max(0.8, rad * 0.72)
                    plate = ((py + seed) // 3 + px // 2) % 3
                    if birch_mode:
                        if rel < 0.24 and ny_rel < 0.35:
                            tone = 6 + lit_bias
                        elif rel < 0.50:
                            tone = (5 if plate != 2 else 4) + lit_bias
                        elif rel < 0.74:
                            tone = 3 + lit_bias
                        elif rel < 0.90:
                            tone = 2 + min(0, lit_bias)
                        else:
                            tone = 1 if lit_bias >= 0 else 0
                    else:
                        top_t = min(hi, 5 if hi >= 6 else 4)
                        mid_t, shd_t = max(2, top_t - 1), max(1, top_t - 3)
                        if rel < 0.26 and ny_rel < 0.38:
                            tone = top_t + lit_bias
                        elif rel < 0.56:
                            tone = (top_t if (plate == 0 and rel < 0.42) else mid_t) + lit_bias
                        elif rel < 0.82:
                            tone = shd_t + min(0, lit_bias)
                        else:
                            tone = 1 if (hi >= 6 and rel < 0.93) else 0
                    if lenticels and rad >= 2.6 and (py + seed) % 6 == 0 and 0.22 <= rel <= 0.68:
                        tone = max(1, tone - 2)
                    c.P(px, py, mat, max(0, min(hi, tone)))


def paint_birch_lenticels(c: MaterialCanvas, x0: int, x1: int, y0: int, y1: int, seed: int = 0) -> None:
    """Add crisp 2-3px horizontal birch lenticel dashes & chevron branch-scar knots (zero 1px noise)."""
    for row, y in enumerate(range(y0, y1, 4), start=1):
        xs = [x for x in range(x0, x1 + 1) if (g := c.get(x, y)) is not None and g[0] == "birch_cream"]
        if len(xs) < 4:
            continue
        bx0, bx1 = xs[0], xs[-1]
        if row % 2 == 1:
            lx = bx0 + max(1, (row * 3 + seed) % max(2, (bx1 - bx0 + 1) - 3))
            lw = min(3, bx1 - lx)
            for dx in range(lw if lw >= 2 else 0):
                cur = c.get(lx + dx, y)
                if cur and cur[0] == "birch_cream":
                    c.P(lx + dx, y, "birch_cream", 1 if dx == 0 and cur[1] >= 5 else 0)
        else:
            kx = max(bx0 + 1, bx1 - 3)
            if kx + 2 <= bx1 and c.get(kx, y + 1):
                c.HL(kx, y, 3, "birch_cream", 0)
                c.HL(kx + 1, y + 1, 2, "birch_cream", 1)


def sculpt_tuft_lobe(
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
    lower_vault: bool = False,
) -> None:
    """Sculpt a 3D stepped Keyaki/Sakura leaf or blossom lobe from 10 jagged rectangular sub-tufts."""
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
        w_b, h_b = max(4, bw), max(3, bh)
        bx, by = cx + ox + jx - w_b // 2, cy + oy - h_b // 2
        for dy in range(h_b):
            for dx in range(w_b):
                if (dy in (0, h_b - 1)) and (dx in (0, w_b - 1)):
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
        t = (hi if sun_crown else hi - 1) if score > 0.52 else (hi - 1) if score > 0.14 else max(2, hi - 2) if score > -0.24 else max(1, hi - 3) if score > -0.60 else 1
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 19, scale=3, amt=0.25)
        tone = max(1, min(hi, ct))

        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts
        if lower_vault and is_bot and ny > 0.25:
            tone = 0 if ny > 0.54 else min(tone, 1)
        elif is_rt and nx > 0.48 and ny > 0.05:
            tone = 0 if (lower_vault and ny > 0.34) else min(tone, 1)
        elif is_bot and ny > 0.42:
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.25) else 2)
        elif (is_top or is_lf) and nx <= 0.24 and ny <= 0.24:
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


def draw_mossy_stone(c: MaterialCanvas, x: int, y: int, w: int, h: int) -> None:
    """Sculpt a 3/4 slate threshold stone showing ~42% sunlit top plane + shaded front face."""
    top_h, mid_x = max(3, int(round(h * 0.44))), x + (w * 5) // 9
    c.poly(
        [
            (x + 2, y + 1), (mid_x, y), (x + w - 2, y + 1), (x + w - 1, y + 3),
            (x + w - 1, y + h - 2), (x + w - 3, y + h - 1), (x + 2, y + h - 1), (x, y + h - 3), (x, y + 3),
        ],
        lambda px, py: ("slate_stone", 2 if px < mid_x else 1),
    )
    c.poly(
        [(x + 2, y + 1), (mid_x, y), (x + w - 2, y + 1), (x + w - 2, y + top_h), (mid_x, y + top_h + 1), (x + 1, y + top_h)],
        lambda px, py: ("slate_stone", 4 if (px - x) + (py - y) < (w // 2 + 2) else 3),
    )
    c.HL(x + 2, y + top_h, max(2, mid_x - x - 2), "slate_stone", 5)
    c.HL(x + 2, y + top_h + 1, max(2, w - 4), "slate_stone", 0)
    c.HL(x + 2, y + h - 1, max(2, w - 4), "slate_stone", 0)
    pad(c, x + 1, y, max(4, w // 2), 3, "moss_olive", 4, notch=3)
    c.R(x + 2, y, 2, 2, "moss_olive", 5)


def paint_pillar_blossom_cluster(c: MaterialCanvas, cx: int, cy: int, *, sunlit: bool = True) -> None:
    """Paint a chunky 2-5px stepped sakura petal cluster + green calyx tuft on an outer trunk pillar."""
    pad(c, cx - 3, cy, 5, 2, "lush_green", 3 if sunlit else 2, notch=0)
    pad(c, cx - 2, cy - 2, 6, 4, "cherry_pink", 3 if sunlit else 2, notch=15)
    pad(c, cx - 3, cy - 3, 5, 3, "cherry_pink", 4 if sunlit else 3, notch=3)
    c.R(cx - 2, cy - 3, 3, 2, "cherry_pink", 5 if sunlit else 4)
    c.HL(cx - 1, cy + 1, 4, "cherry_pink", 1)


def draw_hanging_moss(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, lit: bool = True, sway: int = 0) -> None:
    """Sculpt a 2-4px chunky tapered beard-moss curtain hanging organically from birch boughs."""
    for dy in range(h):
        v = dy / max(1.0, float(h - 1))
        cw = w if dy < h - 3 else max(2, w - (dy - (h - 4)))
        ox = (1 if (dy >= h - 2 and w >= 3) else 0) + (sway if dy > h // 2 else 0)
        base_t = round((4 if lit else 3) - v * 2.3)
        for dx in range(cw):
            tone = base_t + (1 if (dx == 0 and lit and v < 0.45) else -1 if dx == cw - 1 else 0)
            c.P(x + ox + dx, y + dy, "moss_olive", max(0, min(5, tone)))


def carve_arched_portal(c: MaterialCanvas, apex_y: int, half_w: int, spring_y: int) -> None:
    """Carve a true parabolic 3/4 arched walkable portal opening centered at x=40."""
    for py in range(apex_y, c.h):
        if py >= spring_y:
            hw = half_w
        else:
            t = (py - apex_y) / max(1.0, float(spring_y - apex_y))
            hw = int(round(6 + (half_w - 6) * math.sqrt(max(0.0, t))))
        for px in range(40 - hw, 40 + hw + 1):
            c.P(px, py, None)


def polish_arch_canvas(c: MaterialCanvas, portal_box: tuple[int, int, int, int]) -> None:
    """Close accidental 1px interior pinholes outside the walkable portal and remove 1px tone confetti."""
    px0, py0, px1, py1 = portal_box
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, c.h - 3):
            for x in range(1, c.w - 1):
                if px0 <= x <= px1 and py0 <= y <= py1:
                    continue
                if not c.on(x, y):
                    valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                    if len(valid) >= 3:
                        best = max(set(valid), key=valid.count)
                        fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            c.P(x, y, mat, t)

    for _ in range(2):
        updates: list[tuple[int, int, str | None, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                cur = c.get(x, y)
                if cur is None:
                    continue
                orth = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                if not orth:
                    updates.append((x, y, None, 0))
                    continue
                nbs = [g for ox in (-1, 0, 1) for oy in (-1, 0, 1) if (ox or oy) and (g := c.get(x + ox, y + oy)) is not None]
                if not any(g == cur for g in nbs) and len(orth) >= 2:
                    best = max(set(orth), key=orth.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, mat, t)


def build_arch_sakura_gate(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-arch-sakura-gate (80x64, 5x4): Walkable 3/4 twin-sakura blossom vault archway."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Y-staggered 3/4 outer mossy root cushions (Front-Left lower y=55..60; Back-Right higher y=50..56)
    pad(c, 55, 51, 19, 4, "moss_olive", 1, notch=15)
    pad(c, 56, 49, 16, 4, "moss_olive", 3, notch=15)
    pad(c, 5, 56, 20, 4, "moss_olive", 1, notch=15)
    pad(c, 7, 54, 17, 4, "moss_olive", 3, notch=15)

    # 2. Deep shaded interior back-vault blossom lobes
    for cx, cy, rx, sd in ((27, 21, 10, 5), (41, 18, 12, 11), (54, 21, 10, 17)):
        sculpt_tuft_lobe(c, cx, cy, rx, 6, mat="cherry_pink", seed=sd, tone_shift=-1, sun_crown=False, lower_vault=True)

    # 3. Twin Gnarled Mountain-Sakura Trunks (red_cedar 45-deg cylindrical bark + horizontal lenticels)
    draw_cylinder_limb(
        c, [(64, 54, 4.4), (63, 45, 3.9), (60, 35, 3.5), (54, 24, 3.0), (43, 18, 2.4)],
        mat="red_cedar", lit_bias=-1, seed=21, lenticels=True,
    )
    draw_cylinder_limb(c, [(61, 51, 2.7), (56, 54, 2.0)], mat="red_cedar", lit_bias=-1, seed=23)
    draw_cylinder_limb(c, [(66, 51, 2.8), (72, 54, 2.1), (75, 55, 1.5)], mat="red_cedar", lit_bias=-1, seed=27)
    draw_cylinder_limb(c, [(62, 34, 2.5), (68, 26, 2.0)], mat="red_cedar", lit_bias=-1, seed=29)

    draw_cylinder_limb(
        c, [(15, 58, 4.7), (15, 48, 4.2), (18, 37, 3.7), (25, 25, 3.1), (38, 18, 2.5)],
        mat="red_cedar", lit_bias=0, seed=31, lenticels=True,
    )
    draw_cylinder_limb(c, [(12, 55, 3.0), (7, 58, 2.2), (4, 59, 1.6)], mat="red_cedar", seed=35)
    draw_cylinder_limb(c, [(17, 55, 2.8), (22, 58, 2.1)], mat="red_cedar", lit_bias=-1, seed=37)
    draw_cylinder_limb(c, [(15, 36, 2.7), (10, 27, 2.2)], mat="red_cedar", seed=41)
    c.R(16, 42, 3, 4, "red_cedar", 0)
    c.R(62, 39, 3, 4, "red_cedar", 0)

    # Foreground 3/4 threshold stones & flat 2:1 fallen petal mats nestled cleanly beside root flares
    draw_mossy_stone(c, 19, 54, 7, 6)
    draw_mossy_stone(c, 53, 50, 7, 6)
    pad(c, 8, 55, 5, 2, "cherry_pink", 4, notch=0)
    c.R(9, 55, 3, 1, "cherry_pink", 5)
    pad(c, 67, 52, 5, 2, "cherry_pink", 3, notch=0)
    c.R(68, 52, 3, 1, "cherry_pink", 4)

    # 4. Volumetric 3/4 Pink Sakura Blossom Vault (7 foreground jagged stepped Keyaki blossom lobes)
    sculpt_tuft_lobe(c, 12, 24, 9, 7, mat="cherry_pink", seed=43, lower_vault=True)
    sculpt_tuft_lobe(c, 67, 23, 9, 7, mat="cherry_pink", seed=47, tone_shift=-1, sun_crown=False, lower_vault=True)
    sculpt_tuft_lobe(c, 22, 16, 11, 7, mat="cherry_pink", seed=53, lower_vault=False)
    sculpt_tuft_lobe(c, 57, 16, 11, 7, mat="cherry_pink", seed=59, sun_crown=False, lower_vault=False)
    sculpt_tuft_lobe(c, 32, 13, 11, 7, mat="cherry_pink", seed=61, lower_vault=False)
    sculpt_tuft_lobe(c, 48, 13, 11, 7, mat="cherry_pink", seed=67, lower_vault=False)
    sculpt_tuft_lobe(c, 40, 10, 12, 7, mat="cherry_pink", seed=71, lower_vault=False)

    # Carve graceful parabolic arched portal (apex y=21, widening to 30px clear width at y=31..63)
    carve_arched_portal(c, apex_y=21, half_w=15, spring_y=32)

    # Scalloped under-arch sakura petal clusters & peek-through boughs curving along the arched soffit
    for bx, by in ((25, 24), (39, 19), (53, 23)):
        c.R(bx, by, 3, 2, "red_cedar", 2)
        c.HL(bx, by + 1, 3, "red_cedar", 0)
    for sx, sy, st in ((22, 25, 2), (27, 22, 2), (33, 20, 2), (43, 20, 1), (49, 22, 1), (54, 24, 1)):
        pad(c, sx, sy, 5, 3, "cherry_pink", st, notch=12)
        c.HL(sx + 1, sy + 2, 3, "cherry_pink", 0)

    # Fresh spring leaf sprouts tucked into mountain-cherry blossom notches (emerald vs sakura contrast)
    for lx, ly, lt in ((7, 29, 4), (16, 10, 5), (28, 7, 5), (53, 8, 4), (66, 15, 3)):
        pad(c, lx, ly, 4, 2, "lush_green", lt, notch=0)
        c.R(lx + 1, ly, 2, 1, "lush_green", min(6, lt + 1))

    # Crisp sunlit upper-left sakura petal shelf catchlights (open to sky — zero dark top-left outline!)
    for tx, ty, tw, th in ((31, 4, 6, 3), (39, 3, 6, 3), (20, 9, 6, 3), (11, 16, 5, 3), (47, 6, 5, 3)):
        pad(c, tx, ty, tw, th, "cherry_pink", 5, notch=3)

    # 5. Epicormic Sakura Petal Clusters blooming directly on the outer trunk pillars
    paint_pillar_blossom_cluster(c, 12, 39, sunlit=True)
    paint_pillar_blossom_cluster(c, 18, 47, sunlit=True)
    paint_pillar_blossom_cluster(c, 67, 36, sunlit=False)
    paint_pillar_blossom_cluster(c, 61, 44, sunlit=False)

    polish_arch_canvas(c, portal_box=(26, 28, 54, 63))
    c.foot_shadow(4, 59, 23, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(53, 55, 23, h=2, mat="oak_foliage", t=0)
    return c


def build_arch_birch_bough(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-arch-birch-bough (80x64, 5x4): Walkable 3/4 leaning white-birch archway with ivy & hanging moss."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Y-staggered 3/4 Woodland Bases (Back-Left birch higher y=50..55; Front-Right closer y=55..60)
    pad(c, 5, 51, 20, 4, "moss_olive", 1, notch=15)
    pad(c, 7, 49, 16, 4, "moss_olive", 3, notch=15)
    pad(c, 55, 56, 21, 4, "moss_olive", 1, notch=15)
    pad(c, 56, 54, 18, 4, "moss_olive", 2, notch=15)

    # 2. Shaded interior back-canopy birch foliage lobes
    for cx, cy, rx, sd in ((28, 20, 10, 9), (42, 18, 12, 15), (53, 21, 10, 21)):
        sculpt_tuft_lobe(c, cx, cy, rx, 6, mat="oak_foliage", seed=sd, tone_shift=-1, sun_crown=False, lower_vault=True)

    # 3. Two Leaning Silver-White Birches (dark fissured basal root flare transitioning into white bark)
    # Back-left birch dark fissured basal trunk + splayed roots (y=49..55), then white upper cylinder
    draw_cylinder_limb(c, [(14, 53, 4.3), (14, 49, 4.0)], mat="oak_bark", seed=29)
    draw_cylinder_limb(c, [(12, 51, 2.8), (7, 54, 2.0), (5, 55, 1.5)], mat="oak_bark", seed=35)
    draw_cylinder_limb(c, [(16, 51, 2.6), (20, 54, 1.9)], mat="oak_bark", lit_bias=-1, seed=37)
    draw_cylinder_limb(
        c, [(14, 49, 4.0), (15, 42, 3.7), (19, 33, 3.3), (27, 24, 2.8), (40, 19, 2.2)],
        mat="birch_cream", lit_bias=0, seed=31, birch_mode=True,
    )
    draw_cylinder_limb(
        c, [(12, 46, 2.4), (10, 37, 2.1), (12, 27, 1.8)],
        mat="birch_cream", lit_bias=0, seed=33, birch_mode=True,
    )

    # Front-right birch dark fissured basal trunk + splayed roots (y=54..60), then white upper cylinder
    draw_cylinder_limb(c, [(65, 58, 4.5), (65, 54, 4.1)], mat="oak_bark", lit_bias=-1, seed=39)
    draw_cylinder_limb(c, [(63, 56, 2.7), (58, 59, 2.0)], mat="oak_bark", lit_bias=-1, seed=45)
    draw_cylinder_limb(c, [(67, 56, 2.9), (73, 59, 2.1), (75, 60, 1.5)], mat="oak_bark", lit_bias=-1, seed=47)
    draw_cylinder_limb(
        c, [(65, 54, 4.1), (64, 47, 3.8), (60, 37, 3.5), (52, 26, 2.9), (40, 20, 2.3)],
        mat="birch_cream", lit_bias=0, seed=41, birch_mode=True,
    )
    draw_cylinder_limb(
        c, [(66, 45, 2.3), (70, 35, 2.0), (68, 25, 1.8)],
        mat="birch_cream", lit_bias=-1, seed=43, birch_mode=True,
    )

    # Irregular dark fissured transition chevrons where white birch bark meets rough dark root flare
    c.HL(11, 49, 6, "birch_cream", 0)
    c.HL(13, 48, 4, "birch_cream", 1)
    c.HL(62, 54, 6, "birch_cream", 0)
    c.HL(63, 53, 4, "birch_cream", 1)
    draw_mossy_stone(c, 19, 50, 7, 6)
    draw_mossy_stone(c, 53, 55, 7, 6)

    # Crisp 2-3px horizontal birch lenticel dashes & dark branch-scar knots
    paint_birch_lenticels(c, 8, 26, 26, 48, seed=3)
    paint_birch_lenticels(c, 54, 72, 27, 53, seed=7)

    # 4. Stepped Keyaki/Birch Leaf Canopy Vault (7 jagged stepped lush_green lobes)
    sculpt_tuft_lobe(c, 12, 22, 9, 6, mat="lush_green", seed=51, lower_vault=True)
    sculpt_tuft_lobe(c, 67, 23, 9, 6, mat="lush_green", seed=57, tone_shift=-1, sun_crown=False, lower_vault=True)
    sculpt_tuft_lobe(c, 22, 15, 10, 6, mat="lush_green", seed=61, lower_vault=False)
    sculpt_tuft_lobe(c, 57, 16, 10, 6, mat="lush_green", seed=67, tone_shift=-1, sun_crown=False, lower_vault=False)
    sculpt_tuft_lobe(c, 33, 12, 11, 6, mat="lush_green", seed=71, lower_vault=False)
    sculpt_tuft_lobe(c, 47, 12, 11, 6, mat="lush_green", seed=77, lower_vault=False)
    sculpt_tuft_lobe(c, 40, 9, 11, 6, mat="lush_green", seed=83, lower_vault=False)

    carve_arched_portal(c, apex_y=21, half_w=15, spring_y=32)

    # Canopy-shaded braided white-bark birch arch boughs weaving in & out of under-vault leaf clusters
    draw_cylinder_limb(
        c, [(23, 27, 2.1), (31, 22, 1.9), (40, 20, 1.8), (49, 22, 1.9), (57, 27, 2.1)],
        mat="birch_cream", lit_bias=-2, seed=89, birch_mode=True,
    )
    c.HL(29, 22, 4, "birch_cream", 0)
    c.HL(46, 22, 4, "birch_cream", 0)
    # Overlapping birch leaf tufts partially draping over the braided arch bough so it integrates naturally
    for fx, fy, ft in ((26, 22, 2), (35, 19, 2), (44, 19, 1), (51, 22, 1)):
        pad(c, fx, fy, 5, 3, "oak_foliage", ft, notch=12)

    # 5. Laced Climbing Ivy Vines (continuous dark vine stem + 2-5px stepped leaf pads spiraling up trunks)
    c.line(13, 49, 16, 41, "oak_foliage", 1)
    c.line(16, 41, 14, 34, "oak_foliage", 1)
    c.line(14, 34, 21, 26, "oak_foliage", 1)
    for ix, iy, iw, ih, it in ((11, 47, 5, 3, 4), (14, 42, 6, 3, 4), (12, 36, 5, 3, 5), (17, 31, 6, 3, 4), (21, 26, 5, 3, 4)):
        pad(c, ix, iy, iw, ih, "oak_foliage", max(1, it - 1), notch=12)
        pad(c, ix, iy - 1, max(3, iw - 1), 2, "lush_green", it, notch=3)

    c.line(65, 53, 62, 45, "oak_foliage", 0)
    c.line(62, 45, 63, 38, "oak_foliage", 0)
    c.line(63, 38, 55, 29, "oak_foliage", 0)
    for ix, iy, iw, ih, it in ((63, 51, 5, 3, 3), (60, 45, 6, 3, 3), (62, 39, 5, 3, 4), (58, 34, 6, 3, 3), (54, 28, 5, 3, 3)):
        pad(c, ix, iy, iw, ih, "oak_foliage", max(1, it - 1), notch=10)
        pad(c, ix, iy - 1, max(3, iw - 1), 2, "lush_green", it, notch=2)

    # 6. Varied Hanging Beard-Moss Curtains draping organically from arched birch boughs & outer shoulders
    for mx, my, mw, mh, mlit, sw in (
        (8, 25, 3, 9, True, 0),
        (24, 25, 3, 8, True, 0),
        (32, 22, 3, 6, True, 0),
        (40, 21, 2, 5, True, 0),
        (47, 22, 3, 7, False, 0),
        (54, 25, 3, 9, False, 0),
        (69, 26, 3, 8, False, 0),
    ):
        draw_hanging_moss(c, mx, my, mw, mh, lit=mlit, sway=sw)

    # Crisp sunlit upper-left birch crown catchlights (zero dark outline on sunlit top-left!)
    for tx, ty, tw, th in ((31, 4, 6, 3), (38, 3, 6, 3), (20, 9, 6, 3), (11, 16, 5, 3), (46, 6, 5, 3)):
        pad(c, tx, ty, tw, th, "lush_green", 6, notch=3)

    for py in range(34, 64):
        for px in range(27, 54):
            c.P(px, py, None)

    polish_arch_canvas(c, portal_box=(27, 34, 53, 63))
    c.foot_shadow(4, 55, 22, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(53, 60, 23, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in (
        ("bd-eco-arch-sakura-gate", build_arch_sakura_gate),
        ("bd-eco-arch-birch-bough", build_arch_birch_bough),
    ):
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
