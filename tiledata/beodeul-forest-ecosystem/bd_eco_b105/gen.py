#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 craft generator for Beodeul Great Forest variant batch bd_eco_b105 (6 sprites).

Generates genuinely distinct sibling individual variants (-v2 & -v3) for:
  1. bd-eco-bush-forsythia-gold (base: bd_eco_b80/pieces/bd-eco-bush-forsythia-gold.png)
  2. bd-eco-bush-autumn-sumac   (base: bd_eco_b81/pieces/bd-eco-bush-autumn-sumac.png)
  3. bd-eco-fern-giant-thicket  (base: bd_eco_b00_harvested/pieces/bd-eco-fern-giant-thicket.png)

Craft invariants:
  - 45-deg top-left sunlight preserved on every variant (ZERO horizontal mirroring!)
  - Multi-lobe jagged stepped 2-5px leaf-tuft silhouettes, chunky 3-5px flower clusters, arching fern fronds
  - ZERO smooth blob()/fillEllipse domes, ZERO #000000, ZERO semi-transparent alpha, ZERO 1px noise
  - Strict fitsWhereBaseFits 16x16 cell-mask enforcement against each basePng via PIL.Image
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

ECO_ROOT = REPO_ROOT / "tiledata/beodeul-forest-ecosystem"
PALETTE_PATH = ECO_ROOT / "palette_beodeul_ecosystem_v2.json"
OUT_DIR = ECO_ROOT / "bd_eco_b105/pieces"


def enforce_base_cell_mask(img: Image.Image, base_png_path: Path) -> Image.Image:
    """Clear any 16x16 cell where basePng has alpha.max() == 0 so fitsWhereBaseFits passes 100%."""
    with Image.open(base_png_path) as base_raw:
        base = base_raw.convert("RGBA")
    if img.size != base.size:
        raise ValueError(f"Variant size {img.size} != basePng size {base.size} ({base_png_path})")
    out = img.convert("RGBA")
    bw, bh = base.size
    b_px = base.load()
    o_px = out.load()
    for ry in range(bh // 16):
        for rx in range(bw // 16):
            cell_has_opaque = False
            for dy in range(16):
                for dx in range(16):
                    if b_px[rx * 16 + dx, ry * 16 + dy][3] > 0:
                        cell_has_opaque = True
                        break
                if cell_has_opaque:
                    break
            if not cell_has_opaque:
                for dy in range(16):
                    for dx in range(16):
                        o_px[rx * 16 + dx, ry * 16 + dy] = (0, 0, 0, 0)
    return out


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a crisp 2-6px stepped leaf/petal tuft shelf with corner notches."""
    for dy in range(h):
        for dx in range(w):
            if w >= 3 and h >= 2:
                if (notch & 1) and dx == 0 and dy == 0:
                    continue
                if (notch & 2) and dx == w - 1 and dy == 0:
                    continue
                if h >= 3 and (notch & 4) and dx == 0 and dy == h - 1:
                    continue
                if h >= 3 and (notch & 8) and dx == w - 1 and dy == h - 1:
                    continue
            c.P(x + dx, y + dy, mat, t)


def paint_pad(
    mc: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int,
    *, notch: int = 15, seed: int = 0, cluster: bool = False,
) -> None:
    """Paint a stepped 2-6px chunky pixel shelf with notched corners."""
    hi = mc.ramp_len(mat) - 1
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            px, py = x + dx, y + dy
            tone = max(1, min(hi, tex_cluster(px, py, mat, t, s=seed + 13, scale=3, amt=0.24)[1])) if cluster else t
            mc.P(px, py, mat, tone)


def paint_tuft_diamond(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, tone: int, *, shape: int = 0) -> None:
    """Crisp diamond-stepped 3-7px Keyaki leaf-tuft cluster with organic leaf notches."""
    w, h = max(3, w), max(2, h)
    x0, y0 = cx - w // 2, cy - h // 2
    if h >= 3:
        paint_pad(mc, x0, y0 + 1, w, max(2, h - 2), mat, tone, notch=15)
        paint_pad(mc, x0 + 1, y0, max(2, w - 2), h, mat, tone, notch=5 if shape % 2 == 0 else 10)
    else:
        paint_pad(mc, x0, y0, w, h, mat, tone, notch=0)


def darken_pocket(mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, drop: int = 2, floor: int = 0) -> None:
    """Carve an inter-lobe 3/4 occlusion crease onto existing opaque foliage pixels."""
    for dy in range(h):
        for dx in range(w):
            cur = mc.get(x + dx, y + dy)
            if cur is not None:
                mc.P(x + dx, y + dy, cur[0], max(floor, cur[1] - drop))


def draw_cane(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    lit_bias: int = 0,
) -> None:
    """Sculpt a 2-3px 3/4 cylindrical woody shrub cane/twig (lit top-left ridge, shaded underside/right)."""
    max_t = c.ramp_len(mat) - 1
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.4))
        for s in range(steps + 1):
            u = s / float(steps)
            cx = x0 + (x1 - x0) * u
            cy = y0 + (y1 - y0) * u
            rad = r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.7)), int(math.ceil(cy + rad * 0.7))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(0.85, rad)) ** 2 + ((py - cy) / max(0.75, rad * 0.75)) ** 2 > 1.06:
                        continue
                    rel = (px - ix0) / span
                    if rel < 0.38:
                        tone = min(max_t, 3 + lit_bias)
                    elif rel < 0.72:
                        tone = max(1, 2 + lit_bias)
                    else:
                        tone = max(0, 1 + min(0, lit_bias))
                    c.P(px, py, mat, max(0, min(max_t, tone)))


def sculpt_foliage_mound(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str,
    seed: int,
    tone_shift: int = 0,
    max_cap: int | None = None,
    sun_crown: bool = True,
    lower_skirt: bool = False,
) -> None:
    """Sculpt a jagged stepped 3/4 woodland shrub lobe from overlapping 2-5px leaf-tuft shelves."""
    hi = (c.ramp_len(mat) - 1) if max_cap is None else min(c.ramp_len(mat) - 1, max_cap)
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 2),
        (-1, 0, rx * 2 - 4, ry * 2),
        (-rx // 2, -ry // 2 + 1, max(4, rx), max(3, ry)),
        (rx // 2 - 1, -ry // 2 + 1, max(4, rx - 1), max(3, ry)),
        (-rx // 2 + 1, ry // 2 - 1, max(4, rx), max(3, ry - 1)),
        (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, (seed % 2) - 1, 4, max(3, ry - 1)),
        (rx - 1, 1 - (seed % 2), 4, max(3, ry - 1)),
        (-2 + (seed % 3), -ry + 1, max(4, rx - 1), 3),
        (1 - (seed % 2), ry - 1, max(4, rx - 1), 3),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 5) % 3) - 1 if idx >= 2 else 0
        wb, hb = max(3, bw), max(3, bh)
        bx, by = cx + ox + jx - wb // 2, cy + oy - hb // 2
        for dy in range(hb):
            for dx in range(wb):
                if (dy in (0, hb - 1)) and (dx in (0, wb - 1)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < c.w - 1 and 1 <= py < c.h - 2:
                    pts.add((px, py))

    for px, py in pts:
        qx, qy = (px // 2) * 2 + 1, (py // 2) * 2 + 1
        nx = (qx - cx) / max(1.0, float(rx))
        ny = (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        score = -0.58 * nx - 0.80 * ny + shelf
        if score > 0.50:
            base = hi if sun_crown else max(1, hi - 1)
        elif score > 0.14:
            base = max(1, hi - 1)
        elif score > -0.24:
            base = max(1, hi - 2)
        elif score > -0.60:
            base = max(1, hi - 3)
        else:
            base = max(0, hi - 4)
        _, ct = tex_cluster(px, py, mat, base + tone_shift, s=seed + 17, scale=2, amt=0.25)
        tone = max(1, min(hi, ct))

        is_bot = (px, py + 1) not in pts
        is_rt = (px + 1, py) not in pts
        is_top = (px, py - 1) not in pts
        is_lf = (px - 1, py) not in pts
        if (is_top or is_lf) and nx <= 0.30 and ny <= 0.24:
            tone = max(tone, max(2, hi - 1) if sun_crown else max(1, hi - 2))
        elif lower_skirt and is_bot and ny > 0.25:
            tone = 0 if ny > 0.52 else min(tone, 1)
        elif is_rt and nx > 0.45 and ny > 0.0:
            tone = 0 if (lower_skirt and ny > 0.30) else min(tone, 1)
        elif is_bot and ny > 0.40:
            tone = min(tone, 1 if (((px + seed) // 3) % 2 == 0 or nx > 0.20) else 2)
        c.P(px, py, mat, tone)


def polish_canvas(c: MaterialCanvas, pinhole_max_y: int, *, fill_pinholes: bool = True) -> None:
    """Close accidental 1px interior pinholes (optional) and absorb isolated 1px single-tone confetti."""
    if fill_pinholes:
        for _ in range(2):
            fills: list[tuple[int, int, str, int]] = []
            for y in range(1, min(c.h - 1, pinhole_max_y)):
                for x in range(1, c.w - 1):
                    if not c.on(x, y):
                        valid = [
                            g
                            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                            if (g := c.get(x + ox, y + oy)) is not None
                        ]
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
                ortho = [
                    g
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if (g := c.get(x + ox, y + oy)) is not None
                ]
                if not ortho:
                    updates.append((x, y, "", -1))
                    continue
                nbs = [
                    g
                    for ox in (-1, 0, 1)
                    for oy in (-1, 0, 1)
                    if (ox or oy) and (g := c.get(x + ox, y + oy)) is not None
                ]
                if not any(g == cur for g in nbs) and len(ortho) >= 3:
                    best = max(set(ortho), key=ortho.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, None if t < 0 else mat, max(0, t))


# ═════════════════════════════════════════════════════════════════════════════
# 1. Golden Forsythia / Cornelian-Cherry Shrub Variants (-v2 & -v3)
# ═════════════════════════════════════════════════════════════════════════════
def paint_forsythia_spray(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    lit: int = 5,
    arch_dir: int = -1,
) -> None:
    """Sculpt an arching stepped golden-yellow forsythia blossom plume (top-left lit)."""
    pad(
        c,
        x + (1 if arch_dir < 0 else 0),
        y + 1,
        max(3, w - 1),
        max(2, h - 1),
        "autumn_amber",
        2 if lit <= 4 else 3,
        notch=12,
    )
    pad(c, x, y, w, max(2, h - 1), "ginkgo_gold", max(2, lit - 2), notch=3)
    ux = x if arch_dir <= 0 else x + 1
    pad(c, ux, y, max(2, w - 2), max(2, h - 2), "ginkgo_gold", max(3, lit - 1), notch=1)
    if lit >= 4:
        c.R(ux + (1 if w >= 5 else 0), y, min(3, max(2, w - 3)), 1, "ginkgo_gold", lit)
        if h >= 4:
            c.R(ux, y + 1, 2, 1, "ginkgo_gold", lit)


def build_forsythia_gold_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Wind-swept asymmetric golden fountain leaning from left root clump into long right cascade."""
    c = MaterialCanvas(32, 32, ramps)

    sculpt_foliage_mound(c, 14, 15, 7, 6, mat="oak_foliage", seed=19, max_cap=4, sun_crown=True)
    sculpt_foliage_mound(c, 17, 22, 9, 6, mat="oak_foliage", seed=31, max_cap=4, sun_crown=True, lower_skirt=True)

    # Shifted left-of-center root cane bundle arching asymmetrically right & upward
    draw_cane(c, [(11, 27, 1.3), (8, 19, 1.2), (5, 11, 1.0)])
    draw_cane(c, [(13, 27, 1.4), (12, 17, 1.2), (11, 7, 1.0)])
    draw_cane(c, [(15, 27, 1.4), (18, 17, 1.2), (22, 8, 1.0)], lit_bias=-1)
    draw_cane(c, [(16, 27, 1.3), (21, 20, 1.2), (27, 16, 1.0)], lit_bias=-1)

    pad(c, 5, 24, 6, 3, "oak_foliage", 3, notch=5)
    pad(c, 6, 23, 4, 2, "oak_foliage", 4, notch=1)
    pad(c, 18, 24, 8, 3, "oak_foliage", 2, notch=10)
    pad(c, 10, 26, 8, 2, "oak_foliage", 1, notch=12)
    c.R(11, 26, 2, 2, "oak_bark", 2)
    c.R(15, 26, 2, 2, "oak_bark", 1)

    # Asymmetric sweeping golden sprays: high left-center spire + sweeping cascading right plumes
    sprays = [
        (8, 3, 8, 4, 5, -1),   # high sunlit left-center crown peak
        (17, 5, 8, 4, 5, 1),   # stepped upper-right arch
        (12, 7, 7, 4, 5, -1),  # upper crown bridge
        (3, 8, 7, 4, 5, -1),   # high upper-left shoulder plume
        (22, 10, 7, 5, 4, 1),  # sweeping upper-right cascade
        (6, 13, 7, 4, 5, -1),  # mid-left sunlit shelf
        (15, 12, 7, 4, 5, 1),  # central golden fountain shelf
        (2, 17, 6, 4, 4, -1),  # lower-left tucked spray
        (11, 17, 7, 5, 5, -1), # front-center overhanging golden spray
        (22, 16, 8, 5, 3, 1),  # long drooping far-right golden cascade
        (6, 21, 6, 4, 4, -1),  # low-left skirt tip
        (17, 21, 7, 4, 3, 1),  # low-right trailing golden tip
    ]
    for sx, sy, sw, sh, lit, ad in sprays:
        paint_forsythia_spray(c, sx, sy, sw, sh, lit=lit, arch_dir=ad)

    for lx, ly, lw, lh, lt in ((14, 10, 3, 2, 4), (4, 13, 3, 2, 4), (19, 15, 3, 2, 3), (10, 15, 3, 2, 4), (14, 22, 3, 2, 3)):
        pad(c, lx, ly, lw, lh, "oak_foliage", lt, notch=1)

    polish_canvas(c, pinhole_max_y=26)
    c.foot_shadow(5, 28, 21, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(8, 29, 15, h=2, mat="oak_foliage", t=0)
    return c


def build_forsythia_gold_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Twin-clump mountain cornelian-cherry / forsythia with central spire & wide horizontal wings."""
    c = MaterialCanvas(32, 32, ramps)

    sculpt_foliage_mound(c, 15, 16, 8, 6, mat="oak_foliage", seed=23, max_cap=4, sun_crown=True)
    sculpt_foliage_mound(c, 11, 22, 7, 5, mat="oak_foliage", seed=37, max_cap=4, sun_crown=True, lower_skirt=True)
    sculpt_foliage_mound(c, 20, 22, 7, 5, mat="oak_foliage", seed=43, tone_shift=-1, max_cap=3, sun_crown=False, lower_skirt=True)

    # Twin separated root collars sending up central spire + wide spreading wing canes
    draw_cane(c, [(10, 27, 1.3), (8, 20, 1.1), (4, 13, 1.0)])
    draw_cane(c, [(12, 27, 1.4), (14, 17, 1.2), (14, 7, 1.0)])
    draw_cane(c, [(19, 27, 1.3), (18, 18, 1.2), (20, 9, 1.0)], lit_bias=-1)
    draw_cane(c, [(21, 27, 1.3), (23, 20, 1.1), (27, 13, 1.0)], lit_bias=-1)

    pad(c, 4, 24, 6, 3, "oak_foliage", 3, notch=5)
    pad(c, 20, 24, 7, 3, "oak_foliage", 2, notch=10)
    pad(c, 13, 25, 6, 3, "oak_foliage", 2, notch=12)
    c.R(10, 26, 2, 2, "oak_bark", 2)
    c.R(19, 26, 2, 2, "oak_bark", 1)

    # Dramatic central golden spire + wide horizontal spring wings + multi-tiered lower skirt blooms
    sprays = [
        (11, 3, 8, 4, 5, -1),  # central spire golden crown peak
        (5, 7, 7, 4, 5, -1),   # upper-left wing arch
        (18, 7, 7, 4, 5, 1),   # upper-right wing arch
        (12, 8, 7, 4, 5, 0),   # upper-heart golden mass
        (1, 12, 7, 4, 5, -1),  # wide far-left horizontal wing plume
        (22, 12, 8, 4, 4, 1),  # wide far-right horizontal wing plume
        (8, 13, 7, 4, 5, -1),  # mid-left shelf
        (16, 13, 7, 4, 4, 1),  # mid-right shelf
        (4, 18, 7, 4, 5, -1),  # lower-left cascading wing
        (12, 17, 7, 5, 5, -1), # center hero blossom cluster
        (20, 18, 7, 4, 3, 1),  # lower-right shaded wing
        (8, 22, 6, 3, 4, -1),  # left ground-skimming blossom tip
        (16, 22, 6, 3, 3, 1),  # right ground-skimming blossom tip
    ]
    for sx, sy, sw, sh, lit, ad in sprays:
        paint_forsythia_spray(c, sx, sy, sw, sh, lit=lit, arch_dir=ad)

    for lx, ly, lw, lh, lt in ((10, 7, 3, 2, 4), (7, 11, 3, 2, 4), (19, 11, 3, 2, 3), (10, 17, 3, 2, 4), (18, 17, 3, 2, 3)):
        pad(c, lx, ly, lw, lh, "oak_foliage", lt, notch=1)

    polish_canvas(c, pinhole_max_y=26)
    c.foot_shadow(5, 28, 22, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(9, 29, 14, h=2, mat="oak_foliage", t=0)
    return c


# ═════════════════════════════════════════════════════════════════════════════
# 2. Fiery Autumn Sumac Shrub Variants (-v2 & -v3)
# ═════════════════════════════════════════════════════════════════════════════
def draw_woody_stem(mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, mat: str = "red_cedar", lit: bool = True) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical woody stem at the shrub base."""
    for dy in range(h):
        for dx in range(w):
            t = (3 if lit else 2) if dx == 0 else ((2 if lit else 1) if dx < w - 1 else 0)
            mc.P(x + dx, y + dy, mat, t)


def sculpt_sumac_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    base_mat: str = "maple_crimson",
    sun_mat: str = "autumn_amber",
    shaded: bool = False,
    sun_crown: bool = True,
    seed: int = 0,
) -> None:
    """Sculpt one multi-shelf jagged 3/4 autumn sumac lobe from overlapping 3-6px leaf tufts."""
    nb, ns = mc.ramp_len(base_mat), mc.ramp_len(sun_mat)
    tw, th = max(4, int(round(rx * 0.85))), max(3, int(round(ry * 0.82)))

    paint_tuft_diamond(mc, cx + rx // 2, cy + ry - 1, tw, th, base_mat, 0, shape=seed + 1)
    paint_tuft_diamond(mc, cx + rx - 1, cy + ry // 3, tw - 1, th, base_mat, 1 if not shaded else 0, shape=seed + 2)
    paint_tuft_diamond(mc, cx - rx // 3, cy + ry - 1, tw, th - 1, base_mat, 1, shape=seed + 3)

    t_lo = max(1, nb - 5) if shaded else max(2, nb - 4)
    t_mid = max(2, nb - 4) if shaded else max(3, nb - 3)
    paint_tuft_diamond(mc, cx - rx + 2, cy + ry // 3, tw, th, base_mat, t_lo, shape=seed + 4)
    paint_tuft_diamond(mc, cx + rx // 3, cy, tw, th, base_mat, t_lo, shape=seed + 5)
    paint_pad(mc, cx - tw // 2, cy - th // 2, tw + 1, th, base_mat, t_mid, notch=15, seed=seed, cluster=True)
    paint_tuft_diamond(mc, cx - rx + 2, cy - ry // 4, tw, th - 1, base_mat, t_mid, shape=seed + 6)

    if not shaded:
        paint_tuft_diamond(mc, cx - rx // 2, cy - ry // 2, tw, th - 1, base_mat, nb - 2, shape=seed + 7)
        paint_pad(mc, cx - 2, cy - ry, max(3, tw - 1), 3, sun_mat, max(2, ns - 3), notch=10)
        if sun_crown:
            paint_pad(mc, cx - rx // 2 - 2, cy - ry + 1, 4, 2, sun_mat, ns - 2, notch=0)
            mc.R(cx - rx // 2 - 1, cy - ry, 3, 2, sun_mat, ns - 2)
            mc.R(cx - rx // 2 - 1, cy - ry, 2, 1, sun_mat, ns - 1)
    else:
        paint_tuft_diamond(mc, cx - rx // 3, cy - ry // 2, tw - 1, th - 1, base_mat, t_mid, shape=seed + 8)
    darken_pocket(mc, cx + 1, cy + 1, 3, 2, drop=1, floor=0 if shaded else 1)


def paint_sumac_cone(mc: MaterialCanvas, x: int, y: int, *, lit: bool = True) -> None:
    """Nestled 4x3 pyramidal crimson-burgundy sumac drupe cluster tucked into leaf shoulders."""
    darken_pocket(mc, x, y + 1, 4, 2, drop=1, floor=0)
    mc.R(x, y + 1, 4, 2, "maple_crimson", 1)
    mc.R(x + 1, y, 2, 2, "maple_crimson", 3 if lit else 2)
    mc.R(x, y + 1, 2, 1, "fungi_berry", 1 if lit else 0)
    mc.R(x + 2, y + 1, 2, 2, "maple_crimson", 0)


def build_autumn_sumac_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Opposite right-crowned fiery sumac leaning down into a broad sunlit left compound-leaf terrace."""
    mc = MaterialCanvas(32, 32, ramps)

    draw_woody_stem(mc, 9, 21, 3, 4, mat="red_cedar", lit=True)
    draw_woody_stem(mc, 19, 21, 3, 4, mat="red_cedar", lit=False)

    # Opposite crown peak: high upper-right lobe (cx=19, cy=9), lower sweeping left shelves
    sculpt_sumac_lobe(mc, 19, 9, 6, 5, shaded=False, sun_crown=True, seed=7)
    sculpt_sumac_lobe(mc, 11, 12, 6, 5, shaded=False, sun_crown=True, seed=13)
    sculpt_sumac_lobe(mc, 24, 15, 5, 5, sun_mat="maple_crimson", shaded=True, sun_crown=False, seed=19)
    sculpt_sumac_lobe(mc, 6, 17, 5, 5, shaded=False, sun_crown=True, seed=25)
    darken_pocket(mc, 13, 12, 8, 3, drop=2, floor=0)

    sculpt_sumac_lobe(mc, 16, 15, 6, 5, shaded=False, sun_crown=True, seed=31)
    darken_pocket(mc, 6, 19, 18, 2, drop=2, floor=0)

    sculpt_sumac_lobe(mc, 21, 20, 6, 5, sun_mat="maple_crimson", shaded=False, sun_crown=False, seed=37)
    sculpt_sumac_lobe(mc, 10, 21, 6, 5, shaded=False, sun_crown=True, seed=43)

    # Stepped pinnate leaflet notches + 4 upright burgundy sumac fruit cones at fresh coords
    paint_tuft_diamond(mc, 3, 17, 4, 3, "autumn_amber", 4, shape=1)
    paint_pad(mc, 14, 4, 4, 2, "autumn_amber", 4, notch=2)
    paint_pad(mc, 7, 8, 4, 2, "autumn_amber", 4, notch=2)
    paint_tuft_diamond(mc, 27, 17, 4, 3, "maple_crimson", 1, shape=2)
    paint_sumac_cone(mc, 18, 5, lit=True)
    paint_sumac_cone(mc, 9, 8, lit=True)
    paint_sumac_cone(mc, 23, 11, lit=False)
    paint_sumac_cone(mc, 14, 16, lit=True)

    paint_tuft_diamond(mc, 8, 24, 7, 3, "maple_crimson", 1, shape=1)
    paint_tuft_diamond(mc, 20, 24, 8, 3, "maple_crimson", 0, shape=2)
    draw_woody_stem(mc, 12, 24, 3, 2, mat="red_cedar", lit=True)
    mc.R(15, 25, 3, 1, "moss_olive", 3)

    polish_canvas(mc, 25)
    mc.foot_shadow(4, 25, 22, h=2, mat="maple_crimson", t=0)
    return mc


def build_autumn_sumac_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Gnarled multi-tiered sumac thicket with high central flame crown & wide twin horizontal tiers."""
    mc = MaterialCanvas(32, 32, ramps)

    draw_woody_stem(mc, 11, 21, 3, 4, mat="red_cedar", lit=True)
    draw_woody_stem(mc, 17, 21, 3, 4, mat="red_cedar", lit=False)

    # Central high flame crown + distinct twin wide mid-wings + low spreading twin skirts
    sculpt_sumac_lobe(mc, 15, 9, 6, 5, shaded=False, sun_crown=True, seed=5)
    sculpt_sumac_lobe(mc, 7, 14, 5, 5, shaded=False, sun_crown=True, seed=11)
    sculpt_sumac_lobe(mc, 23, 14, 5, 5, sun_mat="maple_crimson", shaded=True, sun_crown=False, seed=17)
    darken_pocket(mc, 10, 12, 11, 3, drop=2, floor=0)

    sculpt_sumac_lobe(mc, 14, 15, 6, 5, shaded=False, sun_crown=True, seed=23)
    darken_pocket(mc, 5, 18, 20, 2, drop=2, floor=0)

    sculpt_sumac_lobe(mc, 22, 20, 6, 5, sun_mat="maple_crimson", shaded=False, sun_crown=False, seed=29)
    sculpt_sumac_lobe(mc, 8, 20, 6, 5, shaded=False, sun_crown=True, seed=35)
    sculpt_sumac_lobe(mc, 15, 21, 6, 4, shaded=False, sun_crown=True, seed=41)

    paint_pad(mc, 11, 4, 4, 2, "autumn_amber", 5, notch=2)
    paint_tuft_diamond(mc, 4, 13, 4, 3, "autumn_amber", 4, shape=0)
    paint_tuft_diamond(mc, 26, 15, 4, 3, "maple_crimson", 1, shape=1)
    paint_sumac_cone(mc, 15, 5, lit=True)
    paint_sumac_cone(mc, 6, 10, lit=True)
    paint_sumac_cone(mc, 21, 10, lit=False)
    paint_sumac_cone(mc, 17, 16, lit=True)

    paint_tuft_diamond(mc, 8, 24, 7, 3, "maple_crimson", 1, shape=2)
    paint_tuft_diamond(mc, 21, 24, 8, 3, "maple_crimson", 0, shape=1)
    draw_woody_stem(mc, 15, 24, 3, 2, mat="red_cedar", lit=True)
    mc.R(8, 25, 3, 1, "moss_olive", 3)

    polish_canvas(mc, 25)
    mc.foot_shadow(4, 25, 23, h=2, mat="maple_crimson", t=0)
    return mc


# ═════════════════════════════════════════════════════════════════════════════
# 3. Giant Woodland Fern Thicket Variants (-v2 & -v3)
#    Matches exact oak_foliage 0..5 ramp & crisp connected pinnate frond craft of basePng
# ═════════════════════════════════════════════════════════════════════════════
def stamp_oak_frond(
    mc: MaterialCanvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    pinna_len: int = 3,
    arch_y: float = -1.5,
    sunlit: bool = True,
    shade_under: bool = True,
) -> None:
    """Sculpt a 100% connected, serrated 3/4 pinnate fern frond with bright rachis & stepped 2-4px pinnae."""
    steps = max(4, int(round(math.hypot(x1 - x0, y1 - y0))))
    spine_pts: list[tuple[int, int]] = []
    for s in range(steps + 1):
        u = s / float(steps)
        fx = x0 + (x1 - x0) * u
        fy = y0 + (y1 - y0) * u + arch_y * math.sin(math.pi * u)
        px, py = int(round(fx)), int(round(fy))
        if not spine_pts or spine_pts[-1] != (px, py):
            # Ensure 4-connected orthogonal continuity along the rachis so nothing ever detaches
            if spine_pts:
                lx, ly = spine_pts[-1]
                if px != lx and py != ly:
                    spine_pts.append((px, ly))
            spine_pts.append((px, py))

    dx_tot = x1 - x0
    dy_tot = y1 - y0
    verticalish = abs(dy_tot) >= abs(dx_tot) * 0.95
    n = len(spine_pts)

    # 1. Stepped serrated pinnae ribs alternating cleanly along the continuous rachis
    for idx, (sx, sy) in enumerate(spine_pts):
        u = idx / max(1, n - 1)
        span = max(1, int(round(pinna_len * (1.05 - 0.58 * u))))
        # Thick continuous inner blade web (1px around spine) + serrated outer pinnae teeth every 3 steps
        tooth = (idx % 3 in (0, 1)) and idx < n - 1
        cur_span = span if tooth else max(1, span - 1)
        if verticalish:
            for k in range(1, cur_span + 1):
                lt = (4 if sunlit else 3) if k < cur_span or k == 1 else 3
                rt = 3 if k == 1 else (1 if shade_under else 2)
                mc.P(sx - k, sy, "oak_foliage", lt)
                mc.P(sx + k, sy, "oak_foliage", rt)
                if shade_under and tooth and k == cur_span and cur_span >= 2:
                    mc.P(sx + k, sy + 1, "oak_foliage", 0)
        else:
            for k in range(1, cur_span + 1):
                ut = (4 if sunlit else 3) if k == 1 else 3
                dt = (2 if sunlit else 1) if k == 1 else (0 if shade_under else 1)
                mc.P(sx, sy - k, "oak_foliage", ut)
                mc.P(sx, sy + k, "oak_foliage", dt)
            if shade_under and cur_span >= 1 and idx > 1:
                mc.P(sx, sy + cur_span, "oak_foliage", 0 if u < 0.8 else 1)

    # 2. Continuous sunlit central rachis spine (tone 5 on lit fronds, 4 toward tip / shaded side)
    for idx, (sx, sy) in enumerate(spine_pts):
        u = idx / max(1, n - 1)
        rt = (5 if u < 0.82 else 4) if sunlit else (4 if u < 0.72 else 3)
        mc.P(sx, sy, "oak_foliage", rt)


def hug_fern_shadow(mc: MaterialCanvas, x0: int, x1: int, y_min: int) -> None:
    """Add grounded 1px dark tone-0 underside/foot shadow beneath low splayed foreground fronds."""
    drops: list[tuple[int, int]] = []
    for x in range(max(1, x0), min(mc.w - 1, x1 + 1)):
        bot = -1
        for y in range(y_min, mc.h - 2):
            if mc.on(x, y):
                bot = y
        if bot >= y_min:
            drops.append((x, bot))
    for x, bot in drops:
        if bot + 1 < mc.h - 1 and not mc.on(x, bot + 1):
            mc.P(x, bot + 1, "oak_foliage", 0)


def build_fern_giant_thicket_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Asymmetric left-crowned woodland fern rosette + secondary lower-right offshoot tuft."""
    mc = MaterialCanvas(32, 32, ramps)

    # Shaded 3/4 rosette vase core anchoring all radiating fronds (cx=13, cy=20 + offshoot cx=20, cy=22)
    paint_tuft_diamond(mc, 13, 20, 9, 6, "oak_foliage", 2, shape=0)
    paint_tuft_diamond(mc, 19, 22, 8, 5, "oak_foliage", 1, shape=1)
    mc.R(10, 23, 11, 3, "oak_foliage", 0)

    # Back & tall crown fronds (left-leaning dominant spire at x=11, y=3 + sweeping diagonal wings)
    stamp_oak_frond(mc, 13, 19, 11, 3, pinna_len=3, arch_y=0.0, sunlit=True, shade_under=True)
    stamp_oak_frond(mc, 12, 19, 5, 7, pinna_len=3, arch_y=-1.2, sunlit=True, shade_under=False)
    stamp_oak_frond(mc, 15, 19, 25, 6, pinna_len=3, arch_y=-1.4, sunlit=True, shade_under=True)

    # Broad horizontal lateral wing fronds
    stamp_oak_frond(mc, 12, 20, 2, 17, pinna_len=3, arch_y=-1.6, sunlit=True, shade_under=True)
    stamp_oak_frond(mc, 17, 21, 29, 17, pinna_len=3, arch_y=-1.6, sunlit=False, shade_under=True)
    stamp_oak_frond(mc, 18, 21, 23, 12, pinna_len=2, arch_y=-0.8, sunlit=False, shade_under=True)

    # Low splayed foreground skirt fronds hugging the forest floor (y=22..27)
    stamp_oak_frond(mc, 12, 22, 4, 27, pinna_len=2, arch_y=-1.0, sunlit=True, shade_under=True)
    stamp_oak_frond(mc, 14, 22, 11, 27, pinna_len=2, arch_y=-0.5, sunlit=True, shade_under=True)
    stamp_oak_frond(mc, 19, 23, 27, 27, pinna_len=2, arch_y=-1.0, sunlit=False, shade_under=True)

    # Curled bright emerging fiddlehead crozier in the sunlit heart + deep basal pocket
    mc.R(11, 24, 9, 2, "oak_foliage", 0)
    mc.R(14, 17, 2, 4, "oak_foliage", 5)
    mc.R(15, 16, 2, 2, "oak_foliage", 4)

    polish_canvas(mc, pinhole_max_y=26, fill_pinholes=False)
    hug_fern_shadow(mc, 3, 28, 22)
    return mc


def build_fern_giant_thicket_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Vigorous V-split twin-spire giant woodland fern fountain with 9 radiating arching fronds."""
    mc = MaterialCanvas(32, 32, ramps)

    # Grounded central funnel vase heart (cx=16, cy=20)
    paint_tuft_diamond(mc, 16, 20, 10, 6, "oak_foliage", 2, shape=1)
    paint_tuft_diamond(mc, 16, 23, 11, 5, "oak_foliage", 1, shape=0)
    mc.R(11, 24, 10, 2, "oak_foliage", 0)

    # V-split twin tall back spires (open V-notch in upper center x=14..17, distinct from base's single center spire!)
    stamp_oak_frond(mc, 14, 19, 9, 4, pinna_len=3, arch_y=-0.8, sunlit=True, shade_under=True)
    stamp_oak_frond(mc, 17, 19, 22, 3, pinna_len=3, arch_y=-0.8, sunlit=True, shade_under=True)

    # Upper-mid diagonal shoulder fronds
    stamp_oak_frond(mc, 13, 19, 3, 10, pinna_len=2, arch_y=-1.4, sunlit=True, shade_under=False)
    stamp_oak_frond(mc, 18, 19, 28, 11, pinna_len=2, arch_y=-1.4, sunlit=False, shade_under=True)

    # Wide arching horizontal lateral fronds
    stamp_oak_frond(mc, 13, 21, 2, 19, pinna_len=3, arch_y=-1.6, sunlit=True, shade_under=True)
    stamp_oak_frond(mc, 18, 21, 29, 19, pinna_len=3, arch_y=-1.6, sunlit=False, shade_under=True)

    # Three splayed foreground cascading fronds (front-left, front-center tongue, front-right)
    stamp_oak_frond(mc, 13, 22, 4, 27, pinna_len=2, arch_y=-1.0, sunlit=True, shade_under=True)
    stamp_oak_frond(mc, 16, 22, 15, 27, pinna_len=2, arch_y=0.0, sunlit=True, shade_under=True)
    stamp_oak_frond(mc, 19, 22, 27, 27, pinna_len=2, arch_y=-1.0, sunlit=False, shade_under=True)

    # Emerging curled fiddlehead shoot rising inside the central V-notch
    mc.R(12, 24, 8, 2, "oak_foliage", 0)
    mc.R(15, 15, 2, 5, "oak_foliage", 5)
    mc.R(14, 14, 2, 2, "oak_foliage", 4)

    polish_canvas(mc, pinhole_max_y=26, fill_pinholes=False)
    hug_fern_shadow(mc, 3, 28, 22)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = [
        ("bd-eco-bush-forsythia-gold-v2", build_forsythia_gold_v2, "bd_eco_b80/pieces/bd-eco-bush-forsythia-gold.png"),
        ("bd-eco-bush-forsythia-gold-v3", build_forsythia_gold_v3, "bd_eco_b80/pieces/bd-eco-bush-forsythia-gold.png"),
        ("bd-eco-bush-autumn-sumac-v2", build_autumn_sumac_v2, "bd_eco_b81/pieces/bd-eco-bush-autumn-sumac.png"),
        ("bd-eco-bush-autumn-sumac-v3", build_autumn_sumac_v3, "bd_eco_b81/pieces/bd-eco-bush-autumn-sumac.png"),
        ("bd-eco-fern-giant-thicket-v2", build_fern_giant_thicket_v2, "bd_eco_b00_harvested/pieces/bd-eco-fern-giant-thicket.png"),
        ("bd-eco-fern-giant-thicket-v3", build_fern_giant_thicket_v3, "bd_eco_b00_harvested/pieces/bd-eco-fern-giant-thicket.png"),
    ]
    for sprite_id, builder, base_rel in targets:
        canvas = builder(ramps)
        masked = enforce_base_cell_mask(canvas.to_image(), ECO_ROOT / base_rel)
        out_path = OUT_DIR / f"{sprite_id}.png"
        masked.save(out_path)
        print(f"Wrote {out_path} ({masked.width}x{masked.height})")


if __name__ == "__main__":
    main()
