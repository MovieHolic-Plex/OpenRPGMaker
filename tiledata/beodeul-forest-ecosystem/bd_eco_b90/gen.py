#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b90 (4 fauna-trace sprites).

Craft mode: OPRN v5 + Derek Yu v3.1 (jagged stepped 2-5px tuft clusters, true 3/4
top planes, cylindrical 45-deg top-left bark, flat 2:1 foreshortened decals,
selective outlining with open sunlit top-left crowns, zero #000000, zero 1px noise).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b90/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px corner-notched stepped leaf/moss/chip cluster (zero smooth circles)."""
    x0 = cx - w // 2
    y0 = cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def draw_bark_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    lit_bias: int = 0,
    dark_right: bool = True,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk/bough/root segment."""
    max_t = mc.ramp_len(mat) - 1
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
        for s in range(steps + 1):
            u = s / steps
            cx = x0 + (x1 - x0) * u
            cy = y0 + (y1 - y0) * u
            rad = r0 + (r1 - r0) * u
            ix0 = int(math.floor(cx - rad))
            ix1 = int(math.ceil(cx + rad))
            iy0 = int(math.floor(cy - rad * 0.62))
            iy1 = int(math.ceil(cy + rad * 0.62))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx = (px - cx) / max(1.0, rad)
                    ny = (py - cy) / max(0.8, rad * 0.68)
                    if nx * nx + ny * ny > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py // 4) + (px // 2)) % 3
                    if rel < 0.26:
                        tone = max_t + lit_bias
                    elif rel < 0.56:
                        tone = (max_t - 1 if plate != 0 else max_t) + lit_bias
                    elif rel < 0.80:
                        tone = max(1, max_t - 2 + min(0, lit_bias))
                    else:
                        tone = 0 if dark_right else 1
                    mc.P(px, py, mat, max(0, min(max_t, tone)))


def sculpt_leaf_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str = "lush_green",
    seed: int = 1,
    tone_shift: int = 0,
    sun_crown: bool = True,
) -> None:
    """Sculpt a jagged stepped Keyaki/bramble foliage lobe (zero radial blob() domes)."""
    max_t = mc.ramp_len(mat) - 1
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 2),
        (-rx // 2 + 1, -ry // 2 + 1, rx + 1, ry),
        (rx // 2 - 1, -ry // 2 + 1, rx, ry),
        (-rx // 2 + 1, ry // 2, rx, ry),
        (rx // 2 - 1, ry // 2, rx, ry),
        (-rx + 2, 0, 5, max(3, ry)),
        (rx - 2, 1, 5, max(3, ry)),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 3) % 3) - 1 if idx >= 2 else 0
        bx = cx + ox + jx - bw // 2
        by = cy + oy - bh // 2
        for dy in range(max(3, bh)):
            for dx in range(max(3, bw)):
                if (dy == 0 or dy == bh - 1) and (dx == 0 or dx == bw - 1):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 1:
                    pts.add((px, py))

    for (px, py) in pts:
        qx = (px // 2) * 2 + 1
        qy = (py // 2) * 2 + 1
        nx = (qx - cx) / max(1.0, float(rx))
        ny = (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) + (py // 2)) % 3 - 1) * 0.16
        score = -0.58 * nx - 0.78 * ny + shelf
        if score > 0.52:
            t = max_t if sun_crown else max_t - 1
        elif score > 0.14:
            t = max_t - 1
        elif score > -0.24:
            t = max_t - 2
        elif score > -0.58:
            t = max(1, max_t - 3)
        else:
            t = 1
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 13, scale=3, amt=0.25)
        tone = max(1, min(max_t, ct))

        is_bot = (px, py + 1) not in pts
        is_rt = (px + 1, py) not in pts
        is_top = (px, py - 1) not in pts
        is_lf = (px - 1, py) not in pts
        if (is_bot and ny > 0.28) or (is_rt and nx > 0.35 and ny > -0.05):
            tone = 0 if (ny > 0.58 or nx > 0.62) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.22 and ny <= 0.22:
            tone = max(tone, (max_t - 1) if sun_crown else (max_t - 2))
        mc.P(px, py, mat, tone)


def clean_isolated_speckles(mc: MaterialCanvas) -> None:
    """Remove accidental 1px single-tone confetti while keeping >=2px clusters sharp."""
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                nbs: list[tuple[str, int]] = []
                same = 0
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    g = mc.get(x + ox, y + oy)
                    if g is not None:
                        nbs.append(g)
                        if g == cur:
                            same += 1
                if same == 0 and len(nbs) >= 3:
                    best = max(sorted(set(nbs)), key=nbs.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def build_bear_claw_honey(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fauna-bear-claw-honey (32x48, 2x3, formClass=A, decal=False)."""
    mc = MaterialCanvas(32, 48, ramps)

    # 1. Splayed 3D root buttresses & thick cylindrical ancient oak trunk (x=4..27, y=7..44)
    draw_bark_limb(mc, [(17, 38, 3.2), (22, 42, 2.5), (26, 43, 1.7)], lit_bias=-1)
    draw_bark_limb(mc, [(14, 43, 5.8), (14, 34, 5.4), (14, 24, 5.2), (14, 15, 5.0), (14, 9, 4.8)])
    draw_bark_limb(mc, [(11, 39, 3.5), (7, 43, 2.6), (4, 44, 1.8)])
    draw_bark_limb(mc, [(15, 40, 3.0), (16, 44, 2.3), (18, 45, 1.6)], lit_bias=-1)
    draw_bark_limb(mc, [(17, 15, 3.4), (22, 12, 2.9), (26, 11, 2.4)], lit_bias=0)

    for bx, by, bh, bt in [(10, 12, 7, 4), (10, 21, 6, 4), (11, 31, 7, 3), (15, 13, 5, 1), (17, 29, 8, 1), (18, 18, 18, 0)]:
        mc.R(bx, by, 2, bh, "oak_bark", bt)

    # 2. Unmistakable 3/4 elliptical broken snag top plane (cx=14, cy=7, rx=5, ry=3)
    for dy, (lx, rx) in enumerate([(11, 17), (10, 18), (9, 19), (9, 19), (10, 18), (11, 17)]):
        py = 5 + dy
        for px in range(lx, rx + 1):
            if px in (lx, rx) or dy in (0, 5):
                mc.P(px, py, "oak_bark", 3 if (px <= 14 and dy <= 2) else 2)
            elif 12 <= px <= 16 and 2 <= dy <= 3:
                mc.P(px, py, "oak_bark", 0 if px >= 14 else 1)
            else:
                mc.P(px, py, "birch_cream", 5 if (px <= 14 and dy <= 2) else 3)
    mc.R(25, 10, 3, 3, "birch_cream", 4)
    mc.HL(25, 9, 2, "oak_bark", 3)
    mc.HL(26, 13, 2, "oak_bark", 1)

    # 3. Sunlit sprouting oak leaf tufts & moss on upper-left crown and left root flare
    sculpt_leaf_lobe(mc, 8, 7, 5, 4, mat="oak_foliage", seed=17, sun_crown=True)
    for tx, ty, tw, th, mat, tt, sh in [
        (7, 5, 5, 2, "oak_foliage", 5, 1), (6, 7, 4, 2, "lush_green", 5, 2),
        (8, 41, 5, 3, "moss_olive", 4, 1), (7, 40, 4, 2, "moss_olive", 5, 2),
    ]:
        paint_tuft(mc, tx, ty, tw, th, mat, tt, shape=sh)

    # 4. Bulging tiered 3/4 wild golden honeycomb hanging under right bough + hollow (x=17..28, y=13..24)
    mc.R(16, 14, 3, 5, "oak_bark", 0)
    comb_rows = [
        (13, 19, 25), (14, 18, 27), (15, 17, 28), (16, 17, 28), (17, 17, 28),
        (18, 17, 28), (19, 18, 27), (20, 18, 27), (21, 19, 26), (22, 20, 25), (23, 21, 24),
    ]
    for py, lx, rx in comb_rows:
        for px in range(lx, rx + 1):
            rel_x = (px - lx) / max(1.0, float(rx - lx))
            rel_y = (py - 13) / 10.0
            if py <= 15 and rel_x < 0.62:
                mc.P(px, py, "ginkgo_gold", 5 if rel_x < 0.36 else 4)
            elif rel_x < 0.34 and rel_y < 0.72:
                mc.P(px, py, "ginkgo_gold", 4)
            elif rel_x < 0.68:
                mc.P(px, py, "autumn_amber", 4 if py % 3 != 0 else 3)
            else:
                mc.P(px, py, "autumn_amber", 2 if rel_y < 0.75 else 1)
    for cx, cy in [(20, 16), (24, 16), (22, 19), (25, 18)]:
        mc.R(cx, cy, 2, 2, "autumn_amber", 1)
    mc.R(18, 21, 2, 6, "ginkgo_gold", 4)
    mc.HL(18, 21, 2, "ginkgo_gold", 5)
    mc.R(18, 27, 2, 2, "ginkgo_gold", 5)
    mc.R(22, 22, 2, 3, "autumn_amber", 4)
    mc.HL(22, 25, 2, "ginkgo_gold", 5)
    mc.HL(20, 42, 4, "autumn_amber", 4)
    mc.HL(20, 41, 2, "ginkgo_gold", 5)

    # 5. Three crisp parallel diagonal bear-claw gouges scored across trunk (clean bark separation!)
    for sx, sy, length in [(10, 22, 6), (10, 27, 7), (11, 32, 6)]:
        for k in range(length):
            gx = sx + k
            gy = sy + (k * 3) // 4
            mc.P(gx, gy - 1, "oak_bark", 1)
            mc.HL(gx, gy, 2, "birch_cream", 5 if k < length - 1 else 4)
            if k in (1, 2, 3):
                mc.P(gx, gy + 1, "birch_cream", 3)

    clean_isolated_speckles(mc)
    mc.foot_shadow(4, 44, 23, h=2, mat="oak_foliage", t=0)
    return mc


def build_boar_mud_wallow(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fauna-boar-mud-wallow (48x32, 3x2, formClass=C, decal=True)."""
    mc = MaterialCanvas(48, 32, ramps)

    # 1. Flat 2:1 foreshortened mossy woodland turf rim (walkable decal, NO rectangular shadow box)
    for y in range(3, 29):
        dy = (y - 15.5) / 12.5
        if abs(dy) > 1.0:
            continue
        wobble = ((y * 5) % 3) - 1
        span = int(round(21.0 * math.sqrt(max(0.0, 1.0 - dy * dy)))) + wobble
        if span < 4:
            continue
        lx, rx = max(2, 24 - span), min(45, 24 + span)
        for x in range(lx, rx + 1):
            dx = (x - 24.0) / 21.5
            _, mt = tex_cluster(x, y, "moss_olive", 3, s=31, scale=3, amt=0.35)
            tone = 4 if (-dx * 0.5 - dy * 0.7) > 0.22 else (2 if (dy > 0.55 or dx > 0.65) else max(2, min(4, mt)))
            if y >= 26 and (x == lx or x == rx or y == 28):
                tone = 1  # thin 1px lower rim edge only
            mc.P(x, y, "moss_olive", tone)

    # Jagged stepped 2-5px turf & fern tufts breaking up outer perimeter silhouette
    turf_tufts = [
        (11, 5, 6, 3, "moss_olive", 5), (18, 4, 6, 3, "moss_olive", 4),
        (28, 4, 6, 3, "oak_foliage", 4), (36, 6, 5, 3, "moss_olive", 4),
        (5, 12, 5, 3, "moss_olive", 5), (4, 17, 5, 3, "oak_foliage", 4),
        (42, 13, 5, 3, "moss_olive", 3), (43, 18, 5, 3, "oak_foliage", 2),
        (10, 26, 6, 3, "moss_olive", 4), (23, 27, 7, 3, "moss_olive", 3),
        (35, 26, 6, 3, "oak_foliage", 3),
    ]
    for idx, (tx, ty, tw, th, mat, tt) in enumerate(turf_tufts):
        paint_tuft(mc, tx, ty, tw, th, mat, tt, shape=idx + 1)

    # 2. Recessed 3/4 sunken mud basin: visible back inner dirt wall (y=6..10) + flat wet mud floor (y=10..25)
    for y in range(6, 26):
        dy = (y - 16.0) / 9.8
        if abs(dy) > 1.0:
            continue
        span = int(round(17.5 * math.sqrt(max(0.0, 1.0 - dy * dy)))) + (((y + 2) % 3) - 1)
        if span < 4:
            continue
        lx, rx = 24 - span, 24 + span
        for x in range(lx, rx + 1):
            dx = (x - 24.0) / 18.0
            # Visible 3-4px vertical back inner earthen bank proving 3/4 recessed pit depth!
            back_wall_y = 9 + int(round(1.8 * (1.0 - dx * dx)))
            if y <= back_wall_y:
                wall_t = 0 if y == back_wall_y else (1 if dx > -0.2 else 2)
                mc.P(x, y, "oak_bark", wall_t)
            else:
                # Flat 2:1 foreshortened dark churned mud wallow floor
                _, ct = tex_cluster(x, y, "red_cedar", 2, s=47, scale=3, amt=0.36)
                mat = "oak_bark" if ((x // 4 + y // 2) % 3 == 0) else "red_cedar"
                if mat == "oak_bark":
                    t = 1 if (y <= back_wall_y + 2 or dx > 0.45) else 2
                else:
                    t = max(1, min(3, ct))
                mc.P(x, y, mat, t)

    # 3. Exposed gnarled woodland root clumps protruding from upper-left & upper-right bank rims
    draw_bark_limb(mc, [(8, 8, 1.8), (12, 9, 1.5), (16, 11, 1.2)], mat="oak_bark", lit_bias=0)
    draw_bark_limb(mc, [(11, 7, 1.5), (10, 11, 1.2)], mat="oak_bark", lit_bias=0)
    draw_bark_limb(mc, [(35, 7, 1.8), (38, 10, 1.5), (41, 12, 1.2)], mat="oak_bark", lit_bias=-1)
    mc.HL(10, 8, 4, "oak_bark", 4)
    mc.HL(35, 8, 3, "oak_bark", 3)

    # 4. Churned 2:1 horizontal mud ridges, boar hoof wallow tracks & pooled rainwater glints
    for rx, ry, rw, rt in [
        (12, 15, 6, 3), (13, 16, 5, 1),
        (27, 13, 7, 3), (28, 14, 6, 1),
        (16, 22, 8, 3), (17, 23, 7, 2),
        (29, 21, 7, 3), (30, 22, 6, 1),
    ]:
        mc.HL(rx, ry, rw, "oak_bark", rt)

    # Pooled muddy rainwater puddles in recessed wallow hollows with crisp 2-4px sky glints
    puddle_rows = [
        (15, 14, 24, 1), (16, 13, 26, 2), (17, 13, 27, 3), (18, 14, 26, 2), (19, 16, 24, 1),
        (16, 29, 36, 1), (17, 28, 37, 2), (18, 28, 37, 3), (19, 30, 35, 1),
    ]
    for py, lx, rx, wt in puddle_rows:
        mc.HL(lx, py, rx - lx + 1, "spring_water", wt)
    mc.HL(16, 16, 4, "spring_water", 5)
    mc.HL(17, 17, 3, "spring_water", 6)
    mc.HL(21, 18, 3, "spring_water", 5)
    mc.HL(31, 17, 4, "spring_water", 5)
    mc.HL(32, 18, 2, "spring_water", 6)

    # Chunky cloven boar track impressions pressed into front-left mud bank
    for hx, hy in [(10, 19), (13, 21), (36, 21)]:
        mc.R(hx, hy, 2, 2, "oak_bark", 0)
        mc.HL(hx, hy + 2, 2, "oak_bark", 3)

    clean_isolated_speckles(mc)
    return mc


def build_bush_egg_nest(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fauna-bush-egg-nest (32x32, 2x2, formClass=B, decal=False)."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Woody bramble stems anchoring base (y=24..29)
    mc.R(11, 25, 2, 4, "oak_bark", 2)
    mc.R(13, 26, 3, 3, "oak_bark", 1)
    mc.R(18, 25, 3, 4, "oak_bark", 0)
    mc.HL(11, 26, 2, "oak_bark", 3)

    # 2. Multi-lobed jagged stepped 3/4 berry shrub (parting around upper-center crown, zero interior gaps!)
    sculpt_leaf_lobe(mc, 16, 17, 9, 6, mat="oak_foliage", seed=11, tone_shift=-1, sun_crown=False)
    sculpt_leaf_lobe(mc, 10, 10, 7, 5, mat="lush_green", seed=7, sun_crown=True)
    sculpt_leaf_lobe(mc, 22, 10, 7, 5, mat="oak_foliage", seed=19, tone_shift=0, sun_crown=False)
    sculpt_leaf_lobe(mc, 7, 16, 6, 5, mat="lush_green", seed=29, sun_crown=True)
    sculpt_leaf_lobe(mc, 25, 17, 6, 5, mat="oak_foliage", seed=37, tone_shift=-1, sun_crown=False)
    sculpt_leaf_lobe(mc, 10, 22, 7, 5, mat="lush_green", seed=43, sun_crown=True)
    sculpt_leaf_lobe(mc, 22, 22, 7, 5, mat="oak_foliage", seed=53, tone_shift=-1, sun_crown=False)
    sculpt_leaf_lobe(mc, 16, 23, 7, 5, mat="lush_green", seed=61, tone_shift=-1, sun_crown=False)

    # Crisp stepped Keyaki leaf-tuft shelves (jagged outer notches + open sunlit top-left crown!)
    leaf_tufts = [
        (8, 6, 5, 3, "lush_green", 6), (5, 10, 5, 3, "lush_green", 6),
        (4, 15, 5, 3, "lush_green", 5), (5, 20, 5, 3, "lush_green", 5),
        (9, 19, 5, 3, "lush_green", 5), (23, 7, 5, 3, "oak_foliage", 5),
        (27, 13, 4, 3, "oak_foliage", 4), (27, 19, 4, 3, "oak_foliage", 2),
        (15, 20, 6, 3, "lush_green", 4), (20, 21, 5, 3, "oak_foliage", 3),
    ]
    for idx, (tx, ty, tw, th, mat, tt) in enumerate(leaf_tufts):
        paint_tuft(mc, tx, ty, tw, th, mat, tt, shape=idx + 2)

    # 3. Parted dark foliage cradle + 3/4 woven brown twig bowl nest (cx=16, cy=12, rx=7, ry=4.5)
    for dy, (lx, rx) in enumerate([(10, 22), (9, 23), (8, 24), (8, 24), (9, 23), (9, 23), (10, 22), (11, 21), (13, 19)]):
        py = 8 + dy
        for px in range(lx, rx + 1):
            if px == lx or px == rx or dy == 8:
                mc.P(px, py, "oak_foliage", 0 if (px >= 16 or dy >= 6) else 1)
                continue
            in_hollow = (1 <= dy <= 5) and (lx + 2 <= px <= rx - 2)
            if in_hollow:
                mc.P(px, py, "oak_bark", 0 if dy <= 3 else 1)
            else:
                weave = ((px // 2) + dy) % 3
                if dy <= 2 and px <= 17:
                    mc.P(px, py, "birch_cream" if weave == 0 else "oak_bark", 3 if weave == 0 else 4)
                elif px <= 15 and dy <= 6:
                    mc.P(px, py, "oak_bark", 4 if weave == 1 else 3)
                elif px <= 19:
                    mc.P(px, py, "oak_bark", 3 if weave == 0 else 2)
                else:
                    mc.P(px, py, "oak_bark", 1 if weave != 2 else 2)
    mc.HL(11, 14, 4, "birch_cream", 4)
    mc.HL(15, 15, 4, "oak_bark", 4)
    mc.HL(17, 14, 4, "oak_bark", 3)

    # 4. Three distinctly separated staggered pale-blue bird eggs inside concave twig bowl
    for ex, ey in [(11, 10), (18, 10), (15, 11)]:
        mc.R(ex, ey, 3, 3, "spring_water", 5)
        mc.HL(ex, ey, 2, "spring_water", 6)
        mc.HL(ex + 1, ey + 2, 2, "spring_water", 4)
        mc.P(ex + 2, ey + 1, "spring_water", 4)
    mc.VL(14, 10, 3, "oak_bark", 0)  # dark twig shadow separating left & center egg
    mc.VL(18, 11, 2, "oak_bark", 1)  # shadow separating center & right egg

    # 5. Chunky 2x2 / 3x2 ripe red wild berries tucked among bramble leaves
    berries = [(6, 16), (9, 22), (22, 17), (20, 23), (14, 25)]
    for bx, by in berries:
        mc.R(bx, by, 3, 2, "fungi_berry", 3)      # rich berry red (#b84434)
        mc.HL(bx, by, 2, "maple_crimson", 6)      # 2px warm sunlit berry sheen (#ee9a6a)
        mc.HL(bx + 1, by + 1, 2, "fungi_berry", 1)  # shaded underside (#8c2a24)

    clean_isolated_speckles(mc)
    mc.foot_shadow(6, 28, 20, h=2, mat="oak_foliage", t=0)
    return mc


def build_beaver_gnaw_stump(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fauna-beaver-gnaw-stump (32x32, 2x2, formClass=B, decal=False)."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Waterside shallow ripple crescent hugging front-right/back-right damp bank (y=24..29, x=17..30)
    for py, lx, rx, wt in [
        (24, 21, 28, 1), (25, 19, 30, 2), (26, 18, 30, 1),
        (27, 19, 29, 2), (28, 21, 27, 1),
    ]:
        mc.HL(lx, py, rx - lx + 1, "spring_water", wt)
    mc.HL(24, 25, 4, "spring_water", 5)
    mc.HL(22, 27, 3, "spring_water", 4)

    # 2. Lower cylindrical bark stump base & splayed waterside roots (y=20..28, x=6..25)
    draw_bark_limb(mc, [(18, 23, 2.8), (22, 26, 2.2), (25, 27, 1.5)], lit_bias=-1)
    draw_bark_limb(mc, [(15, 26, 5.6), (15, 21, 5.2)])
    draw_bark_limb(mc, [(12, 23, 3.0), (8, 26, 2.3), (5, 27, 1.6)])
    draw_bark_limb(mc, [(15, 24, 2.6), (16, 28, 2.0)], lit_bias=-1)
    paint_tuft(mc, 9, 25, 4, 2, "moss_olive", 4, shape=1)

    # 3. Carved hourglass beaver-gnawed notch waist (y=12..21: dramatic inward pinch x=12..18!)
    waist_spans = [(12, 10, 20), (13, 11, 19), (14, 12, 18), (15, 13, 17), (16, 13, 17), (17, 12, 18), (18, 11, 19), (19, 10, 20), (20, 9, 21)]
    for py, lx, rx in waist_spans:
        span = max(1.0, float(rx - lx))
        for px in range(lx, rx + 1):
            rel = (px - lx) / span
            facet = ((py - 12) // 2 + (px // 2)) % 3
            if py == 12:
                mc.P(px, py, "oak_bark", 2 if rel < 0.45 else 1)
            elif rel < 0.34:
                mc.P(px, py, "birch_cream", 6 if (py >= 16 and facet != 2) else 5)
            elif rel < 0.68:
                mc.P(px, py, "birch_cream", 4 if facet == 0 else 3)
            else:
                mc.P(px, py, "birch_cream" if py >= 18 else "oak_bark", 2 if py >= 18 else 3)
    for hx, hy, hw, mat, ht in [(13, 15, 3, "birch_cream", 5), (12, 18, 4, "birch_cream", 6), (11, 19, 5, "birch_cream", 5), (16, 17, 3, "oak_bark", 3)]:
        mc.HL(hx, hy, hw, mat, ht)

    # 4. Upper cylindrical bark collar (y=7..12, x=9..21) + unmistakable 3/4 elliptical cut top plane (y=3..8)
    for py in range(7, 13):
        lx, rx = (9, 21) if py < 12 else (10, 20)
        for px in range(lx, rx + 1):
            rel = (px - lx) / 12.0
            t = 4 if rel < 0.25 else ((3 if (px + py // 2) % 2 == 0 else 2) if rel < 0.55 else (1 if rel < 0.80 else 0))
            mc.P(px, py, "oak_bark", t)

    for dy, (lx, rx) in enumerate([(12, 18), (10, 20), (9, 21), (9, 21), (10, 20), (12, 18)]):
        py = 3 + dy
        for px in range(lx, rx + 1):
            if px in (lx, rx) or dy in (0, 5):
                mc.P(px, py, "oak_bark", 4 if (px <= 14 and dy <= 2) else (3 if dy <= 3 else 2))
            elif 13 <= px <= 17 and 2 <= dy <= 3:
                mc.P(px, py, "birch_cream", 3 if px >= 15 else 4)
            else:
                mc.P(px, py, "birch_cream", 6 if (px <= 15 and dy <= 2) else 5)
    mc.HL(12, 8, 5, "birch_cream", 6)

    # 5. Distinct staggered 3/4 mounds of chunky 2-4px bright pale-tan wood chips piled around base
    # Left wood-chip pile (x=4..11, y=25..29), front-center chip wedge (x=13..16, y=27..29), right pile (x=18..24, y=25..29)
    for cx, cy, cw, ch, ct in [
        (7, 27, 5, 2, 4), (6, 26, 4, 2, 6), (9, 28, 4, 2, 5),
        (14, 28, 4, 2, 5), (14, 27, 3, 1, 6),
        (20, 27, 5, 2, 4), (19, 26, 4, 2, 6), (22, 28, 3, 2, 5),
    ]:
        paint_tuft(mc, cx, cy, cw, ch, "birch_cream", ct, shape=cx)
    # Dark bark/soil crevices separating the three wood-chip piles so they don't fuse into a bar
    mc.R(11, 27, 2, 2, "oak_bark", 1)
    mc.R(16, 27, 2, 2, "oak_bark", 0)
    mc.HL(5, 29, 6, "oak_bark", 3)
    mc.HL(18, 29, 5, "oak_bark", 2)

    clean_isolated_speckles(mc)
    mc.foot_shadow(4, 29, 20, h=2, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-fauna-bear-claw-honey.png": build_bear_claw_honey,
        "bd-eco-fauna-boar-mud-wallow.png": build_boar_mud_wallow,
        "bd-eco-fauna-bush-egg-nest.png": build_bush_egg_nest,
        "bd-eco-fauna-beaver-gnaw-stump.png": build_beaver_gnaw_stump,
    }
    for filename, builder in targets.items():
        canvas = builder(ramps)
        out_path = canvas.save(OUT_DIR / filename)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
