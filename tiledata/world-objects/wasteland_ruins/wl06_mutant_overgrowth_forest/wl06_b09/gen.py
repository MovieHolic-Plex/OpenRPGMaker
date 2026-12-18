#!/usr/bin/env python3
"""WL06 Micro-Batch 09 generator (wasteland_ruins mutant overgrowth forest).

Generates ONLY the 2 target sprites in 1-shot OPRN v5 + Derek Yu v3.1 mode:
  - wl-w06-elder-crater-tree.png     (80x80, 5x5 tiles, formClass=A)
  - wl-w06-grove-thorn-windbreak.png (80x48, 5x3 tiles, formClass=A)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/wasteland-ruins.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/wasteland_ruins/wl06_mutant_overgrowth_forest/wl06_b09/pieces"


def paint_disc(c: MaterialCanvas, cx: float, cy: float, rx: float, ry: float, mat: str, t: int) -> None:
    """Paint a chunky oval cluster stamp (>=2-5px) clipped to canvas."""
    for y in range(int(math.floor(cy - ry)), int(math.ceil(cy + ry)) + 1):
        for x in range(int(math.floor(cx - rx)), int(math.ceil(cx + rx)) + 1):
            dx = (x + 0.5 - cx) / max(0.5, rx)
            dy = (y + 0.5 - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                c.P(x, y, mat, t)


def paint_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat: str,
    *,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    crevice_t: int = 0,
    seed: int = 7,
) -> None:
    """Sculpt a gnarled chunky 3D branch/root tube (>=2-6px thick) lit from 45-deg top-left."""
    samples: list[tuple[float, float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
        for k in range(steps + 1):
            u = k / steps
            wob = math.sin(u * math.pi) * (((h32(i, seed, 13) % 5) - 2) * 0.35)
            samples.append((x0 + (x1 - x0) * u + wob, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u))
    for sx, sy, sr in samples:
        paint_disc(c, sx + 0.4, sy + 0.5, sr, sr, mat, shd_t)
        if sr >= 2.2:
            paint_disc(c, sx + 0.7, sy + 0.8, sr * 0.75, sr * 0.75, mat, crevice_t)
    for sx, sy, sr in samples:
        paint_disc(c, sx, sy, max(1.0, sr - 0.55), max(1.0, sr - 0.55), mat, mid_t)
    for idx, (sx, sy, sr) in enumerate(samples):
        if idx % 7 in (4, 5) and sr >= 2.5:
            continue  # Gnarled bark furrow break along lit ridge
        lr = max(0.9, sr * 0.54)
        paint_disc(c, sx - sr * 0.28, sy - sr * 0.28, lr, lr, mat, lit_t)


def sculpt_foliage_lobe(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str,
    *,
    tones: tuple[int, int, int, int] = (1, 3, 5, 6),
    seed: int = 1,
    sunlit_crown: bool = True,
    cast_crease: bool = True,
) -> None:
    """Sculpt one multi-pad 3D clay foliage lobe with leaf-cluster texture & open sunlit rim."""
    t_shd, t_mid, t_lit, t_hi = tones
    pads: list[tuple[float, float, float, float]] = [(cx, cy, rx * 0.84, ry * 0.82)]
    ring_n = max(7, int((rx + ry) * 0.65))
    for i in range(ring_n):
        ang = (2.0 * math.pi * i) / ring_n + ((h32(i, seed, 17) % 100) / 100.0 - 0.5) * 0.35
        rad_jit = 0.64 + ((h32(i, seed, 31) % 100) / 100.0) * 0.22
        px = cx + math.cos(ang) * rx * rad_jit
        py = cy + math.sin(ang) * ry * rad_jit
        prx = max(2.4, rx * (0.30 + ((h32(i, seed, 47) % 100) / 100.0) * 0.12))
        pry = max(2.1, ry * (0.30 + ((h32(i, seed, 59) % 100) / 100.0) * 0.12))
        pads.append((px, py, prx, pry))

    mask: set[tuple[int, int]] = set()
    for y in range(max(0, int(cx * 0 + cy - ry - 4)), min(c.h, int(cy + ry + 5))):
        for x in range(max(0, int(cx - rx - 4)), min(c.w, int(cx + rx + 5))):
            if any(((x + 0.5 - px) / prx) ** 2 + ((y + 0.5 - py) / pry) ** 2 <= 1.0 for px, py, prx, pry in pads):
                mask.add((x, y))

    if cast_crease:
        for (x, y) in mask:
            for ox, oy in ((-1, -1), (0, -1), (-1, 0), (1, 1), (0, 1)):
                nx, ny = x + ox, y + oy
                if (nx, ny) not in mask and c.on(nx, ny):
                    g = c.get(nx, ny)
                    if g and g[0] in ("midori", "moss", "foliage", "green", "lawn"):
                        c.P(nx, ny, g[0], max(0, g[1] - 2))

    # 3D clay hemisphere + internal leaf-pocket sub-clusters (3x2 coherent blocks, zero 1px noise)
    for (x, y) in mask:
        nx = (x + 0.5 - cx) / max(1.0, rx)
        ny = (y + 0.5 - cy) / max(1.0, ry)
        nz = math.sqrt(max(0.0, 1.18 - min(1.15, nx * nx + ny * ny)))
        bx, by = (x + (y // 2)) // 3, y // 2
        clump_bias = ((h32(bx, by, seed + 101) % 100) / 100.0 - 0.5) * 0.52
        lit = (-0.60 * nx - 0.76 * ny) * 0.76 + nz * 0.36 + clump_bias
        if lit > 0.72 and sunlit_crown:
            t = t_hi
        elif lit > 0.22:
            t = t_lit
        elif lit > -0.22:
            t = t_mid
        else:
            t = t_shd
        c.P(x, y, mat, t)

    # Stamp crisp overlapping 3-4px leaf tufts across mid & crown zones
    if sunlit_crown:
        for k in range(3):
            ang = math.pi * (1.06 + 0.20 * k)
            hx = cx + math.cos(ang) * rx * 0.38
            hy = cy + math.sin(ang) * ry * 0.36
            paint_disc(c, hx + 0.8, hy + 1.1, max(1.8, rx * 0.16), max(1.4, ry * 0.15), mat, t_mid)
            paint_disc(c, hx, hy, max(2.0, rx * 0.17), max(1.5, ry * 0.16), mat, t_hi)

    # Selective outlining: ONLY shade bottom & bottom-right overhang rims, leave top-left open!
    for (x, y) in mask:
        nx = (x + 0.5 - cx) / max(1.0, rx)
        ny = (y + 0.5 - cy) / max(1.0, ry)
        is_bot, is_rt = (x, y + 1) not in mask, (x + 1, y) not in mask
        is_top, is_lf = (x, y - 1) not in mask, (x - 1, y) not in mask
        if is_bot and ny > 0.18:
            c.P(x, y, mat, max(0, t_shd - 1) if ny > 0.58 else t_shd)
        elif is_rt and nx > 0.28 and ny > -0.15:
            c.P(x, y, mat, t_shd)
        elif (is_top or is_lf) and sunlit_crown and (nx + ny < -0.15):
            g = c.get(x, y)
            if g:
                c.P(x, y, mat, max(t_mid, g[1]))


def sculpt_rock_slab(
    c: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, mat: str, *, seed: int = 1, tilt: int = 0
) -> None:
    """True 3/4 broken concrete/stone block with 35-45% lit top plane, bevel, and shaded front."""
    for j in range(top_h):
        sx = x + (tilt * (top_h - 1 - j)) // max(1, top_h)
        for i in range(w):
            if (i in (0, w - 1)) and (j in (0, top_h - 1)):
                continue
            _, tt = tex_cluster(sx + i, y + j, mat, 4, s=seed, scale=3, amt=0.32)
            c.P(sx + i, y + j, mat, 5 if j == top_h - 1 else (3 if (j == 0 and i > w // 2) else tt))
    for j in range(front_h):
        fy = y + top_h + j
        for i in range(w):
            if j == front_h - 1 and (i == 0 or i == w - 1):
                continue
            _, ft = tex_cluster(x + i, fy, mat, 2, s=seed + 19, scale=3, amt=0.30)
            c.P(x + i, fy, mat, 1 if (j == 0 or i >= w - 2 or j == front_h - 1) else (3 if i < 2 else ft))


def paint_shelf_fungus(c: MaterialCanvas, cx: int, cy: int, rx: int, mat: str = "cha") -> None:
    """Chunky 3/4 mutant amber bracket fungus with bright top cap and dark gill underside."""
    paint_disc(c, cx, cy + 1.3, rx, max(1.5, rx * 0.55), mat, 2)
    paint_disc(c, cx, cy, rx, max(1.5, rx * 0.52), mat, 5)
    paint_disc(c, cx - rx * 0.25, cy - 0.4, max(1.4, rx * 0.55), max(1.1, rx * 0.35), mat, 7)


def clean_isolated_1px(c: MaterialCanvas) -> None:
    """Merge any accidental isolated 1px singletons into dominant 4-neighbor cluster."""
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                cur = c.get(x, y)
                if cur is None:
                    continue
                opaque_nbrs = [n for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (n := c.get(x + dx, y + dy)) is not None]
                if len(opaque_nbrs) >= 3 and cur not in opaque_nbrs:
                    best = max(set(opaque_nbrs), key=opaque_nbrs.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, m, t in updates:
            c.P(x, y, m, t)


def build_elder_crater_tree(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-elder-crater-tree (80x80): Massive 3/4 hollow mutant elder tree + rad-sap pool."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Crater earth mound & shattered 3/4 concrete/stone crater slabs around root base
    for y in range(56, 75):
        for x in range(10, 70):
            if ((x - 40.0) / 29.0) ** 2 + ((y - 65.0) / 9.2) ** 2 <= 1.0:
                _, st = tex_cluster(x, y, "soil", 2 if y < 67 else 1, s=41, scale=4, amt=0.34)
                c.P(x, y, "soil", st)
    sculpt_rock_slab(c, 8, 63, 13, 5, 5, "concrete", seed=12, tilt=1)
    sculpt_rock_slab(c, 59, 62, 13, 5, 5, "stone", seed=27, tilt=-1)
    sculpt_rock_slab(c, 16, 69, 10, 4, 4, "stone", seed=33, tilt=1)
    sculpt_rock_slab(c, 53, 69, 11, 4, 4, "concrete", seed=49, tilt=-1)

    # 2. Rear canopy shadow mass behind upper boughs
    sculpt_foliage_lobe(c, 22, 27, 15, 11, "foliage", tones=(0, 1, 2, 3), seed=3, sunlit_crown=False, cast_crease=False)
    sculpt_foliage_lobe(c, 57, 28, 16, 11, "foliage", tones=(0, 1, 2, 3), seed=7, sunlit_crown=False, cast_crease=False)
    sculpt_foliage_lobe(c, 40, 25, 18, 12, "midori", tones=(1, 2, 3, 4), seed=9, sunlit_crown=False)

    # 3. Massive hollow elder trunk outer body & deep darkwood split cavern
    for y in range(30, 68):
        t_prog = (y - 30) / 38.0
        half_w = int(14 + t_prog * 11 + math.sin(y * 0.25) * 1.5)
        cx_t = 40 + int(math.sin(y * 0.14) * 1.2)
        for x in range(cx_t - half_w, cx_t + half_w + 1):
            nx = (x - cx_t) / max(1.0, half_w)
            ridge = ((x + (y // 4)) // 3) % 4
            base_t = 4 if nx < -0.32 else 3 if nx < 0.22 else 2 if nx < 0.65 else 1
            base_t = min(5, base_t + 1) if (ridge == 0 and nx < 0.45) else (max(1, base_t - 1) if ridge == 2 else base_t)
            c.P(x, y, "cedar" if (nx < -0.45 and y < 52) else "wood", base_t)

    for y in range(41, 69):
        ay = (y - 56.0) / 15.0
        arch_w = 12.5 * math.sqrt(max(0.0, 1.0 - min(1.0, max(-0.95, ay)) ** 2)) if y < 56 else 12.5 + (y - 56) * 0.22
        for x in range(int(40 - arch_w), int(40 + arch_w) + 1):
            dx = abs(x - 40.0) / max(1.0, arch_w)
            if dx > 0.80:
                c.P(x, y, "wood", 3 if x > 40 else 1)
            else:
                c.P(x, y, "darkwood", 0 if (y < 49 or x < 37) else 1)

    # 4. Glowing green rad-sap pool inside split cavern (true 3/4 horizontal liquid plane + back lip)
    for y in range(56, 72):
        for x in range(27, 54):
            dx, dy = (x - 40.0) / 12.8, (y - 64.0) / 6.8
            d = dx * dx + dy * dy
            if d <= 1.0:
                if y <= 57:
                    c.P(x, y, "foliage", 1)
                elif d > 0.74:
                    c.P(x, y, "foliage", 3)
                elif d > 0.36:
                    c.P(x, y, "green", 3 if dx > 0.2 else 4)
                else:
                    c.P(x, y, "lawn", 5)
    paint_disc(c, 37.5, 62.5, 4.2, 2.0, "green", 5)
    paint_disc(c, 43.0, 65.5, 2.8, 1.5, "green", 5)
    paint_limb(c, [(40, 69, 2.2), (39, 73, 2.4), (42, 75, 3.2)], "green", lit_t=5, mid_t=4, shd_t=2, crevice_t=1, seed=2)
    paint_disc(c, 41.0, 74.5, 4.5, 2.1, "green", 4)
    paint_disc(c, 40.0, 74.0, 2.4, 1.3, "green", 5)
    for y in range(52, 66):
        c.R(27, y, 2, 1, "midori", 3)
        c.R(51, y, 2, 1, "midori", 4)

    # 5. Gnarled flaring buttress roots & upper boughs (>=3-6px thick) + amber bracket fungi
    paint_limb(c, [(27, 46, 4.2), (19, 56, 3.8), (14, 66, 3.2), (6, 73, 2.4)], "wood", lit_t=6, mid_t=4, shd_t=2, crevice_t=0, seed=11)
    paint_limb(c, [(29, 53, 3.8), (24, 63, 3.5), (22, 74, 2.6)], "wood", lit_t=5, mid_t=3, shd_t=1, crevice_t=0, seed=17)
    paint_limb(c, [(53, 46, 4.2), (60, 56, 3.8), (66, 66, 3.1), (73, 73, 2.3)], "wood", lit_t=5, mid_t=3, shd_t=1, crevice_t=0, seed=23)
    paint_limb(c, [(51, 54, 3.6), (55, 65, 3.4), (57, 74, 2.5)], "wood", lit_t=5, mid_t=3, shd_t=1, crevice_t=0, seed=29)
    paint_limb(c, [(26, 41, 4.0), (35, 37, 3.6), (45, 37, 3.6), (54, 42, 4.0)], "wood", lit_t=5, mid_t=3, shd_t=1, crevice_t=0, seed=31)
    paint_limb(c, [(28, 35, 3.8), (17, 27, 3.0), (10, 22, 2.2)], "cedar", lit_t=6, mid_t=4, shd_t=2, crevice_t=1, seed=37)
    paint_limb(c, [(52, 35, 3.8), (63, 27, 3.0), (70, 23, 2.2)], "cedar", lit_t=5, mid_t=3, shd_t=1, crevice_t=0, seed=41)
    for fx, fy, fr in ((22, 52, 4), (25, 58, 3), (55, 50, 4), (58, 56, 3), (16, 64, 3)):
        paint_shelf_fungus(c, fx, fy, fr, "cha")

    # 6. Multi-lobed 3/4 mutant canopy (8 distinct overlapping 3D clay clusters)
    sculpt_foliage_lobe(c, 62, 30, 14, 11, "midori", tones=(1, 2, 4, 5), seed=14, sunlit_crown=False)
    sculpt_foliage_lobe(c, 16, 29, 13, 10, "midori", tones=(1, 3, 5, 6), seed=21, sunlit_crown=True)
    sculpt_foliage_lobe(c, 50, 26, 15, 11, "moss", tones=(1, 2, 4, 5), seed=35, sunlit_crown=True)
    sculpt_foliage_lobe(c, 29, 26, 15, 11, "midori", tones=(2, 3, 5, 6), seed=42, sunlit_crown=True)
    sculpt_foliage_lobe(c, 60, 19, 13, 10, "midori", tones=(2, 3, 5, 6), seed=53, sunlit_crown=True)
    sculpt_foliage_lobe(c, 20, 17, 14, 10, "moss", tones=(2, 3, 4, 5), seed=64, sunlit_crown=True)
    sculpt_foliage_lobe(c, 46, 15, 15, 11, "midori", tones=(2, 4, 5, 6), seed=77, sunlit_crown=True)
    sculpt_foliage_lobe(c, 33, 12, 14, 10, "midori", tones=(3, 4, 6, 7), seed=88, sunlit_crown=True)

    for vx, vy0, vh in ((14, 36, 7), (33, 34, 6), (48, 34, 7), (65, 37, 6)):
        c.R(vx, vy0, 2, vh, "midori", 2)
        c.VL(vx, vy0, vh - 1, "midori", 4)
        paint_disc(c, vx + 1.0, vy0 + vh, 2.0, 1.8, "green", 4)
        c.R(vx, vy0 + vh - 1, 2, 2, "lawn", 5)

    clean_isolated_1px(c)
    c.foot_shadow(6, 74, 68, h=2, mat="ink", t=0)
    c.foot_shadow(20, 76, 40, h=2, mat="ink", t=0)
    return c


def draw_rusted_fence_post(c: MaterialCanvas, x: int, y_top: int, y_bot: int, lean: int = 0, seed: int = 1) -> None:
    """Chunky 3-4px rusted steel fence post + 3/4 concrete footing block + angled top arm."""
    sculpt_rock_slab(c, x - 3, y_bot - 5, 9, 3, 3, "concrete", seed=seed + 5, tilt=0)
    h = max(4, y_bot - 4 - y_top)
    for dy in range(h):
        px, py = x + (lean * (h - dy)) // max(1, h), y_top + dy
        is_rust = ((dy + seed) // 4) % 2 == 0
        mat = "cha" if is_rust else "steel"
        c.P(px, py, mat, 5 if is_rust else 4)
        c.P(px + 1, py, mat, 3 if is_rust else 2)
        c.P(px + 2, py, mat, 1)
    top_x = x + lean
    c.R(top_x, y_top - 1, 3, 2, "steel", 5)
    paint_limb(
        c,
        [(top_x + 1, y_top, 1.5), (top_x - 2, y_top - 4, 1.4)],
        "cha" if seed % 2 else "steel",
        lit_t=5,
        mid_t=3,
        shd_t=1,
        crevice_t=0,
        seed=seed,
    )


def draw_wire_span(c: MaterialCanvas, x0: int, y0: int, x1: int, y1: int, sag: float = 2.4, seed: int = 1) -> None:
    """Chunky 2px rusted steel wire rail + 2x2 barb knots (zero 1px hairlines)."""
    steps = max(4, abs(x1 - x0))
    for i in range(steps + 1):
        u = i / steps
        wx = int(round(x0 + (x1 - x0) * u))
        wy = int(round(y0 + (y1 - y0) * u + math.sin(u * math.pi) * sag))
        rust = ((i + seed) // 4) % 2 == 0
        mat = "cha" if rust else "steel"
        c.P(wx, wy, mat, 5 if rust else 4)
        c.P(wx, wy + 1, mat, 2 if rust else 1)
        if i % 8 == 4:
            c.R(wx, wy - 1, 2, 3, "cha", 4)
            c.P(wx, wy - 1, "cha", 6)


def build_grove_thorn_windbreak(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-grove-thorn-windbreak (80x48): Row of 3/4 scrub trees, thorns & rusted fence posts."""
    c = MaterialCanvas(80, 48, ramps)

    # 1. Dry wasteland soil berm strip along windbreak base
    for y in range(36, 44):
        for x in range(4, 76):
            if ((x - 40.0) / 36.5) ** 2 + ((y - 40.0) / 4.5) ** 2 <= 1.0:
                _, st = tex_cluster(x, y, "soil", 3 if y < 40 else 1, s=61, scale=4, amt=0.35)
                c.P(x, y, "soil", st)

    # 2. Scrub tree trunks & thorny deadwood boughs (3 staggered scrub trees)
    paint_limb(c, [(24, 41, 3.6), (22, 27, 3.0), (18, 16, 2.4)], "wood", lit_t=5, mid_t=3, shd_t=1, crevice_t=0, seed=5)
    paint_limb(c, [(22, 27, 2.5), (29, 19, 2.1)], "cedar", lit_t=5, mid_t=3, shd_t=1, crevice_t=0, seed=9)
    paint_limb(c, [(50, 41, 3.6), (48, 27, 3.0), (53, 16, 2.4)], "wood", lit_t=5, mid_t=3, shd_t=1, crevice_t=0, seed=13)
    paint_limb(c, [(48, 27, 2.5), (41, 19, 2.1)], "cedar", lit_t=5, mid_t=3, shd_t=1, crevice_t=0, seed=17)
    paint_limb(c, [(67, 41, 2.9), (68, 28, 2.4), (74, 18, 1.9)], "cedar", lit_t=6, mid_t=4, shd_t=2, crevice_t=0, seed=21)

    # 3. Multi-lobed 3/4 scrub tree canopies (6 overlapping clay lobes leaving trunks & fence visible)
    sculpt_foliage_lobe(c, 30, 18, 10, 7, "foliage", tones=(1, 2, 3, 4), seed=12, sunlit_crown=False)
    sculpt_foliage_lobe(c, 60, 19, 10, 7, "midori", tones=(1, 2, 4, 5), seed=18, sunlit_crown=True)
    sculpt_foliage_lobe(c, 16, 15, 10, 7, "moss", tones=(1, 3, 4, 5), seed=25, sunlit_crown=True)
    sculpt_foliage_lobe(c, 25, 10, 11, 7, "midori", tones=(2, 4, 5, 6), seed=34, sunlit_crown=True)
    sculpt_foliage_lobe(c, 45, 15, 10, 7, "moss", tones=(2, 3, 4, 5), seed=43, sunlit_crown=True)
    sculpt_foliage_lobe(c, 53, 10, 11, 7, "midori", tones=(2, 4, 6, 7), seed=51, sunlit_crown=True)

    # 4. Rusted steel fence posts (4 posts across row) + upper barbed wire rail
    draw_rusted_fence_post(c, 8, 16, 43, lean=-1, seed=1)
    draw_rusted_fence_post(c, 34, 15, 42, lean=-1, seed=2)
    draw_rusted_fence_post(c, 56, 16, 43, lean=1, seed=3)
    draw_rusted_fence_post(c, 71, 17, 42, lean=1, seed=4)
    draw_wire_span(c, 9, 20, 34, 19, sag=2.2, seed=3)
    draw_wire_span(c, 35, 19, 56, 20, sag=2.4, seed=7)
    draw_wire_span(c, 57, 20, 72, 19, sag=1.8, seed=11)

    # 5. Thorny bramble bushes entangled OVER and BETWEEN the fence posts & lower wires
    sculpt_foliage_lobe(c, 17, 33, 10, 6, "midori", tones=(1, 2, 4, 5), seed=62, sunlit_crown=True)
    sculpt_foliage_lobe(c, 43, 34, 11, 6, "foliage", tones=(1, 2, 3, 4), seed=73, sunlit_crown=True)
    sculpt_foliage_lobe(c, 64, 34, 10, 6, "midori", tones=(1, 3, 4, 5), seed=84, sunlit_crown=True)

    # Foreground lower wire spans, coiled razor loops, and crisp 2px woody thorns
    draw_wire_span(c, 9, 30, 34, 29, sag=2.3, seed=15)
    draw_wire_span(c, 35, 29, 56, 30, sag=2.5, seed=19)
    draw_wire_span(c, 57, 30, 72, 29, sag=2.0, seed=23)

    for cx_r in (21, 45, 64):
        for ang_i in range(10):
            a = (2.0 * math.pi * ang_i) / 10.0
            rx_p, ry_p = int(round(cx_r + math.cos(a) * 3.2)), int(round(30 + math.sin(a) * 3.8))
            mat_r = "cha" if ang_i % 2 == 0 else "steel"
            c.R(rx_p, ry_p, 2, 2, mat_r, 5 if ang_i < 5 else 2)

    for tx, ty, dx in ((13, 28, -2), (26, 30, 2), (39, 28, -2), (50, 31, 2), (61, 28, -2), (73, 30, 2)):
        c.R(tx, ty, 2, 2, "cedar", 4)
        c.R(tx + (1 if dx > 0 else -1), ty - 1, 2, 2, "cedar", 6)

    clean_isolated_1px(c)
    c.foot_shadow(4, 44, 72, h=2, mat="ink", t=0)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for fname, builder in (
        ("wl-w06-elder-crater-tree.png", build_elder_crater_tree),
        ("wl-w06-grove-thorn-windbreak.png", build_grove_thorn_windbreak),
    ):
        canvas = builder(ramps)
        canvas.save(OUT_DIR / fname)
        print(f"Wrote {OUT_DIR / fname} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
