#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 craft generator for beodeul_city micro-batch bd_eco_b80 (4 sprites).

Generates ONLY the 4 flowering woodland shrub sprites into bd_eco_b80/pieces/<id>.png:
  - bd-eco-bush-azalea-hedge.png   (48x32, 3x2 tiles, 버들 만개 산철쭉 큰수풀)
  - bd-eco-bush-hydrangea-blue.png (32x32, 2x2 tiles, 버들 푸른 산수국 꽃관목)
  - bd-eco-bush-camellia-red.png   (32x32, 2x2 tiles, 버들 붉은 동백꽃 짙은수풀)
  - bd-eco-bush-forsythia-gold.png (32x32, 2x2 tiles, 버들 노란 산수유·개나리 관목)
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
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b80/pieces")


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a crisp 2-6px stepped leaf/petal tuft shelf with corner notches (zero radial rings)."""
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
    """Sculpt a jagged stepped 3/4 Keyaki/woodland shrub lobe from overlapping 2-5px leaf-tuft shelves."""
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

    # Inter-mound crevice shadow cast onto background foliage above/left
    for px, py in pts:
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 2) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] in ("oak_foliage", "lush_green", "pine_teal", "moss_olive"):
                c.P(px, py - 1, g[0], max(0, g[1] - 1))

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
            # Open sunlit upper-left crown: NEVER wrap top-left foliage rim in dark outline!
            tone = max(tone, max(2, hi - 1) if sun_crown else max(1, hi - 2))
        elif lower_skirt and is_bot and ny > 0.25:
            tone = 0 if ny > 0.52 else min(tone, 1)
        elif is_rt and nx > 0.45 and ny > 0.0:
            tone = 0 if (lower_skirt and ny > 0.30) else min(tone, 1)
        elif is_bot and ny > 0.40:
            tone = min(tone, 1 if (((px + seed) // 3) % 2 == 0 or nx > 0.20) else 2)
        c.P(px, py, mat, tone)

    # Stepped foreground leaf-tuft shelves for crisp 1x notched readability
    tufts = [
        (-rx // 2, -ry // 2, 4, 2, min(hi, hi + tone_shift) if sun_crown else max(2, hi - 1 + tone_shift)),
        (0, -ry // 2, 4, 2, max(2, hi - 1 + tone_shift)),
        (-rx // 2 - 1, 0, 4, 2, max(2, hi - 1 + tone_shift)),
        (1, -1, 4, 2, max(1, hi - 2 + tone_shift)),
        (rx // 2 - 2, 1, 4, 2, max(1, hi - 3 + tone_shift)),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 1, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, mat, tt, notch=(1 + (idx % 3)))


def paint_azalea_cluster(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    lit: int = 5,
    shade: int = 1,
    seed: int = 0,
) -> None:
    """Sculpt a stepped 3/4 rose-pink wild azalea bloom cluster (zero dark ring on sunlit top-left petals)."""
    pad(c, x + 1, y + h - 1, max(2, w - 1), 2, "oak_foliage", 1, notch=12)
    pad(c, x + 1, y + 1, max(3, w - 1), max(2, h - 1), "cherry_pink", max(1, shade), notch=6)
    pad(c, x, y, max(3, w - 1), max(2, h - 1), "cherry_pink", min(5, max(2, lit - 2)), notch=3)
    pad(c, x, y, max(2, w - 2), max(2, h - 2), "cherry_pink", min(5, max(3, lit - 1)), notch=1)
    if lit >= 4:
        cw = 3 if (w >= 6 and seed % 2 == 0) else 2
        c.R(x + (1 if w >= 5 else 0), y, cw, 1, "cherry_pink", lit)
        if h >= 4:
            c.P(x, y + 1, "cherry_pink", lit)
    if w >= 5 and h >= 3:
        c.R(x + w - 3, y + h - 2, 2, 1, "cherry_pink", max(1, shade))


def paint_hydrangea_head(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    *,
    blue_bias: bool = True,
    sun: bool = True,
) -> None:
    """Sculpt a 3/4 domed wild hydrangea flower head from stepped 2-4px blue & violet floret tufts."""
    x0, y0 = cx - w // 2, cy - h // 2
    pad(c, x0 + 1, y0 + h - 1, max(3, w - 1), 2, "lush_green", 0 if cy > 16 else 1, notch=12)
    pad(c, x0 + 1, y0 + 1, w - 1, h - 1, "wisteria_violet", 1 if not sun else 2, notch=15)
    pad(c, x0, y0 + 1, w - 1, max(2, h - 2), "wisteria_violet", 3 if not sun else 4, notch=3)
    if blue_bias:
        pad(c, x0 + 1, y0, max(3, w - 2), max(2, h - 2), "spring_water", 4 if sun else 3, notch=3)
        if sun:
            c.R(x0 + 1, y0, max(2, w // 2), 2, "spring_water", 5)
            c.R(x0 + 1, y0, 2, 1, "spring_water", 6)
            c.R(x0 + w // 2, y0 + 1, 2, 2, "wisteria_violet", 5)
        else:
            c.R(x0 + 1, y0, 2, 2, "spring_water", 4)
            c.R(x0 + 3, y0 + 1, 2, 2, "wisteria_violet", 4)
    else:
        pad(c, x0 + 1, y0, max(3, w - 2), max(2, h - 2), "wisteria_violet", 5 if sun else 3, notch=3)
        if sun:
            c.R(x0 + 1, y0, max(2, w // 2), 2, "wisteria_violet", 6)
            c.R(x0, y0 + 1, 2, 2, "spring_water", 5)
        else:
            c.R(x0 + 1, y0 + 1, 2, 2, "wisteria_violet", 4)
    c.R(x0 + w - 3, y0 + h - 2, 2, 1, "wisteria_violet", 1)


def paint_camellia_rosette(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    open_stamen: bool = True,
    sun: bool = True,
) -> None:
    """Sculpt a bold crimson 3/4 camellia flower rosette with layered petals & golden stamen core."""
    pad(c, x + 1, y + h - 1, max(2, w - 1), 2, "oak_foliage", 0, notch=12)
    pad(c, x + 1, y + 1, max(3, w - 1), max(3, h - 1), "maple_crimson", 1 if not sun else 2, notch=10)
    pad(c, x, y, max(3, w - 1), max(3, h - 1), "maple_crimson", 3 if sun else 2, notch=3)
    pad(c, x, y, max(2, w - 2), max(2, h - 2), "maple_crimson", 4 if sun else 3, notch=1)
    if sun:
        c.R(x + 1, y, 2, 1, "maple_crimson", 5)
        c.P(x, y + 1, "maple_crimson", 5)
    if open_stamen and w >= 5 and h >= 4:
        c.R(x + 2, y + 2, 2, 1, "ginkgo_gold", 5 if sun else 4)
        c.R(x + 2, y + 3, 2, 1, "maple_crimson", 2)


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
    """Sculpt an arching stepped golden-yellow forsythia/cornelian-cherry blossom plume."""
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


def polish_canvas(c: MaterialCanvas, pinhole_max_y: int) -> None:
    """Close accidental 1px interior pinholes and absorb isolated 1px single-tone confetti."""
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


def build_azalea_hedge(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-bush-azalea-hedge (48x32, 3x2): Grounded 3/4 overlapping woodland hedge of green tufts & rose-pink azaleas."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Ground-hugging multi-mound 3/4 hedge (foliage cushions reach the forest floor y=27..28, NOT tree trunks on stilts!)
    sculpt_foliage_mound(c, 33, 14, 9, 6, mat="oak_foliage", seed=11, tone_shift=-1, sun_crown=False)
    sculpt_foliage_mound(c, 18, 12, 10, 6, mat="oak_foliage", seed=17, sun_crown=True)
    sculpt_foliage_mound(c, 10, 20, 9, 7, mat="oak_foliage", seed=23, sun_crown=True, lower_skirt=True)
    sculpt_foliage_mound(c, 37, 21, 9, 7, mat="oak_foliage", seed=29, tone_shift=-1, sun_crown=False, lower_skirt=True)
    sculpt_foliage_mound(c, 23, 21, 10, 7, mat="oak_foliage", seed=37, sun_crown=True, lower_skirt=True)

    # Low scalloped basal leaf cushions & subtle 2px woody shrub twig glimpses at the ground collar
    pad(c, 5, 25, 9, 3, "oak_foliage", 2, notch=5)
    pad(c, 6, 27, 8, 2, "oak_foliage", 0, notch=12)
    pad(c, 19, 26, 10, 3, "oak_foliage", 1, notch=12)
    pad(c, 32, 26, 11, 3, "oak_foliage", 0, notch=12)
    c.R(14, 26, 2, 2, "oak_bark", 2)
    c.R(16, 26, 2, 2, "oak_bark", 0)
    c.R(29, 26, 2, 2, "oak_bark", 1)
    c.R(31, 26, 1, 2, "oak_bark", 0)

    # Fresh sunlit leaf tufts interlocking between flower shelves
    for lx, ly, lw, lh, lt in ((12, 7, 5, 2, 5), (4, 15, 4, 2, 5), (16, 16, 5, 2, 4), (27, 16, 5, 2, 3), (11, 23, 5, 2, 3)):
        pad(c, lx, ly, lw, lh, "oak_foliage", lt, notch=3)

    # 2. Vivid rose-pink wild azalea bloom shelves cascading across the 3/4 top & front planes
    blooms = [
        (14, 5, 6, 4, 5, 2, 1),   # high back-left sunlit crown cluster
        (22, 7, 6, 4, 5, 2, 2),   # upper-center crown cluster
        (30, 9, 6, 4, 4, 1, 3),   # upper-right mid-lit cluster
        (5, 12, 6, 4, 5, 2, 4),   # left shoulder sunlit cluster
        (11, 15, 6, 4, 5, 2, 5),  # front-left lush bloom cluster
        (20, 14, 7, 4, 5, 2, 6),  # center 3/4 hero bloom shelf
        (28, 13, 5, 3, 4, 1, 7),  # mid-right bridge cluster
        (35, 15, 6, 4, 4, 1, 8),  # right flank bloom cluster
        (7, 21, 5, 3, 4, 1, 9),   # lower-left skirt bloom accent
        (18, 21, 6, 4, 4, 1, 10), # lower-center overhanging bloom cluster
        (32, 21, 6, 4, 3, 1, 11), # lower-right shaded rose cluster
    ]
    for bx, by, bw, bh, lit, sh, sd in blooms:
        paint_azalea_cluster(c, bx, by, bw, bh, lit=lit, shade=sh, seed=sd)

    polish_canvas(c, pinhole_max_y=27)
    c.foot_shadow(5, 28, 38, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(9, 29, 30, h=2, mat="oak_foliage", t=0)
    return c


def build_hydrangea_blue(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-bush-hydrangea-blue (32x32, 2x2): Grounded 3/4 woodland shrub crowned with blue-violet hydrangea heads."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Grounded broad-leaf woodland hydrangea shrub mounds hugging the forest floor (y=6..28)
    sculpt_foliage_mound(c, 21, 14, 7, 6, mat="lush_green", seed=13, tone_shift=-1, max_cap=4, sun_crown=False)
    sculpt_foliage_mound(c, 11, 13, 7, 6, mat="lush_green", seed=19, max_cap=5, sun_crown=True)
    sculpt_foliage_mound(c, 9, 21, 8, 7, mat="lush_green", seed=29, max_cap=5, sun_crown=True, lower_skirt=True)
    sculpt_foliage_mound(c, 22, 21, 8, 7, mat="lush_green", seed=37, tone_shift=-1, max_cap=4, sun_crown=False, lower_skirt=True)
    sculpt_foliage_mound(c, 16, 22, 8, 6, mat="lush_green", seed=43, max_cap=4, sun_crown=True, lower_skirt=True)

    # Broad serrated hydrangea leaf fans draping down to the ground skirt + subtle woody base stem glimpse
    pad(c, 3, 19, 5, 3, "lush_green", 4, notch=5)
    pad(c, 5, 25, 6, 3, "lush_green", 2, notch=5)
    pad(c, 11, 25, 6, 3, "lush_green", 2, notch=12)
    pad(c, 19, 25, 7, 3, "lush_green", 1, notch=10)
    c.R(16, 26, 2, 2, "oak_bark", 2)
    c.R(18, 26, 1, 2, "oak_bark", 0)

    # 2. Y-staggered 3/4 round-domed blue & violet hydrangea flower heads (stepped 2-4px florets)
    paint_hydrangea_head(c, 11, 9, 7, 5, blue_bias=True, sun=True)     # top-left sunlit sky-blue panicle
    paint_hydrangea_head(c, 20, 10, 7, 5, blue_bias=False, sun=True)   # top-right periwinkle-violet panicle
    paint_hydrangea_head(c, 8, 16, 7, 5, blue_bias=True, sun=True)     # mid-left vivid blue panicle
    paint_hydrangea_head(c, 24, 16, 6, 5, blue_bias=False, sun=False)  # mid-right shaded deep violet panicle
    paint_hydrangea_head(c, 16, 17, 8, 5, blue_bias=True, sun=True)    # center-front 3/4 hero blue-violet panicle
    paint_hydrangea_head(c, 12, 23, 6, 4, blue_bias=False, sun=False)  # lower-front nestled violet cluster

    polish_canvas(c, pinhole_max_y=27)
    c.foot_shadow(5, 28, 22, h=2, mat="lush_green", t=0)
    c.foot_shadow(8, 29, 16, h=2, mat="lush_green", t=0)
    return c


def build_camellia_red(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-bush-camellia-red (32x32, 2x2): Dense dark glossy-green 3/4 evergreen bush with crimson camellia blooms."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Dense, grounded dark glossy evergreen camellia shrub mounding cleanly to y=28
    sculpt_foliage_mound(c, 15, 10, 8, 5, mat="lush_green", seed=7, max_cap=4, sun_crown=True)
    sculpt_foliage_mound(c, 21, 15, 7, 6, mat="oak_foliage", seed=15, tone_shift=-1, max_cap=3, sun_crown=False)
    sculpt_foliage_mound(c, 10, 15, 7, 6, mat="lush_green", seed=23, max_cap=4, sun_crown=True)
    sculpt_foliage_mound(c, 9, 22, 7, 6, mat="oak_foliage", seed=31, max_cap=4, sun_crown=True, lower_skirt=True)
    sculpt_foliage_mound(c, 22, 22, 7, 6, mat="oak_foliage", seed=41, tone_shift=-1, max_cap=3, sun_crown=False, lower_skirt=True)
    sculpt_foliage_mound(c, 16, 21, 8, 7, mat="lush_green", seed=49, tone_shift=-1, max_cap=4, sun_crown=True, lower_skirt=True)

    # Subtle dark camellia woody base stem peek & low evergreen leaf skirt
    pad(c, 6, 25, 7, 3, "oak_foliage", 1, notch=5)
    pad(c, 18, 25, 8, 3, "oak_foliage", 0, notch=10)
    c.R(14, 26, 2, 2, "red_cedar", 3)
    c.R(16, 26, 2, 2, "red_cedar", 1)

    # Crisp glossy evergreen specular highlights on sunlit upper-left leaf plates (clear of flower coords!)
    for gx, gy, gw, gh in ((13, 5, 4, 2), (5, 10, 3, 2), (12, 12, 3, 2), (5, 20, 3, 2)):
        pad(c, gx, gy, gw, gh, "lush_green", 5, notch=1)

    # 2. Six bold crimson camellia rosettes + warm 2px golden stamen hearts (unobstructed!)
    paint_camellia_rosette(c, 7, 6, 5, 4, open_stamen=True, sun=True)     # upper-left sunlit crown blossom
    paint_camellia_rosette(c, 18, 8, 5, 4, open_stamen=False, sun=True)   # upper-right half-open crimson bloom
    paint_camellia_rosette(c, 4, 13, 6, 5, open_stamen=True, sun=True)    # mid-left prominent open rosette
    paint_camellia_rosette(c, 14, 15, 6, 5, open_stamen=True, sun=True)   # center-front 3/4 hero camellia
    paint_camellia_rosette(c, 22, 16, 5, 4, open_stamen=False, sun=False) # right shaded deep-crimson bloom
    paint_camellia_rosette(c, 9, 21, 5, 4, open_stamen=False, sun=True)   # lower-left crimson bloom

    polish_canvas(c, pinhole_max_y=27)
    c.foot_shadow(5, 28, 22, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(8, 29, 16, h=2, mat="oak_foliage", t=0)
    return c


def build_forsythia_gold(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-bush-forsythia-gold (32x32, 2x2): 3/4 arching spring shrub bursting with golden-yellow blossom clusters."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Spring-green inner shrub foliage mass & low mossy root-collar tufts (grounded multi-cane shrub, NO boxy tree trunk!)
    sculpt_foliage_mound(c, 16, 15, 8, 6, mat="oak_foliage", seed=17, max_cap=4, sun_crown=True)
    sculpt_foliage_mound(c, 16, 22, 9, 6, mat="oak_foliage", seed=27, max_cap=4, sun_crown=True, lower_skirt=True)

    # Slender splayed arching canes fanning out from the low shrub base collar
    draw_cane(c, [(13, 27, 1.3), (11, 20, 1.2), (7, 13, 1.0)])
    draw_cane(c, [(15, 27, 1.4), (14, 18, 1.2), (12, 9, 1.0)])
    draw_cane(c, [(17, 27, 1.3), (19, 18, 1.2), (22, 9, 1.0)], lit_bias=-1)
    draw_cane(c, [(19, 27, 1.3), (22, 21, 1.1), (26, 15, 1.0)], lit_bias=-1)

    # Fresh spring leaf-sprout tufts around the base skirt
    pad(c, 6, 24, 6, 3, "oak_foliage", 3, notch=5)
    pad(c, 7, 23, 4, 2, "oak_foliage", 4, notch=1)
    pad(c, 19, 24, 7, 3, "oak_foliage", 2, notch=10)
    pad(c, 12, 26, 8, 2, "oak_foliage", 1, notch=12)
    c.R(13, 26, 2, 2, "oak_bark", 2)
    c.R(17, 26, 2, 2, "oak_bark", 1)

    # 2. Bursting 3/4 arching golden-yellow blossom plumes fanning upward and cascading outward
    sprays = [
        (7, 4, 8, 4, 5, -1),   # high upper-left sunlit golden arch
        (16, 4, 8, 4, 5, 1),   # tall upper-right crown arch
        (12, 7, 7, 4, 5, -1),  # upper-center golden crown bridge (closes sky gap cleanly)
        (2, 9, 7, 5, 5, -1),   # left outward-arching sunlit cascade
        (22, 9, 7, 5, 4, 1),   # right outward-arching golden cascade
        (9, 12, 7, 4, 5, -1),  # mid-left sunlit golden shelf
        (17, 12, 7, 4, 4, 1),  # mid-right golden shelf
        (2, 15, 6, 4, 5, -1),  # far-left drooping blossom tip
        (11, 16, 8, 5, 5, -1), # center-front 3/4 overhanging hero golden cluster
        (23, 15, 7, 5, 3, 1),  # far-right shaded golden cascade
        (6, 20, 6, 4, 4, -1),  # lower-left golden skirt spray
        (15, 21, 6, 4, 4, 0),  # lower-center overhanging golden tip
        (21, 20, 5, 4, 3, 1),  # lower-right shaded golden tip
    ]
    for sx, sy, sw, sh, lit, ad in sprays:
        paint_forsythia_spray(c, sx, sy, sw, sh, lit=lit, arch_dir=ad)

    # Tender spring-green leaf sprout tufts peeking organically between the golden arching sprays
    for lx, ly, lw, lh, lt in ((9, 9, 3, 2, 4), (16, 10, 3, 2, 3), (8, 16, 3, 2, 4), (19, 17, 3, 2, 3), (12, 23, 3, 2, 3)):
        pad(c, lx, ly, lw, lh, "oak_foliage", lt, notch=1)

    polish_canvas(c, pinhole_max_y=26)
    c.foot_shadow(6, 28, 20, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(9, 29, 14, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = (
        ("bd-eco-bush-azalea-hedge", build_azalea_hedge),
        ("bd-eco-bush-hydrangea-blue", build_hydrangea_blue),
        ("bd-eco-bush-camellia-red", build_camellia_red),
        ("bd-eco-bush-forsythia-gold", build_forsythia_gold),
    )
    for sprite_id, builder in targets:
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
