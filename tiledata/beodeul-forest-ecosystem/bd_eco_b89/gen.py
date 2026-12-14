#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for Beodeul Great Forest micro-batch bd_eco_b89 (4 sprites)."""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9"
sys.path.insert(0, f"{REPO_ROOT}/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b89/pieces")


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-7px stepped pixel tuft/plate with corner notches (zero smooth radial domes)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 3 and h >= 2:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if h >= 3 and (((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1)):
                    continue
            c.P(x + dx, y + dy, mat, t)


def draw_cyl_limb(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    lit_bias: int = 0,
    seed: int = 0,
    shadow_mat: str | None = None,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk/root with optional 1px underside contact shadow."""
    hi = c.ramp_len(mat) - 1
    if shadow_mat is not None:
        for idx in range(len(pts) - 1):
            x0, y0, r0 = pts[idx]
            x1, y1, r1 = pts[idx + 1]
            steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
            for s in range(steps + 1):
                u = s / float(steps)
                cx, cy, rad = x0 + (x1 - x0) * u + 1.0, y0 + (y1 - y0) * u + 1.0, r0 + (r1 - r0) * u
                for py in range(int(cy - rad * 0.7), int(cy + rad * 0.8) + 1):
                    for px in range(int(cx - rad), int(cx + rad) + 1):
                        if c.on(px, py) and ((px - cx) / max(1.0, rad)) ** 2 + ((py - cy) / max(0.8, rad * 0.75)) ** 2 <= 1.05:
                            c.P(px, py, shadow_mat, 0)
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.68)), int(math.ceil(cy + rad * 0.68))
            span, yspan = max(1.0, float(ix1 - ix0)), max(1.0, float(iy1 - iy0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(0.9, rad)) ** 2 + ((py - cy) / max(0.75, rad * 0.72)) ** 2 > 1.06:
                        continue
                    lp = ((px - ix0) / span) * 0.68 + ((py - iy0) / yspan) * 0.32
                    plate = ((py + seed) // 3 + px // 2) % 3
                    if lp < 0.30:
                        tone = hi + lit_bias
                    elif lp < 0.58:
                        tone = (hi - (0 if plate == 0 and lp < 0.42 else 1)) + lit_bias
                    elif lp < 0.80:
                        tone = max(1, hi - 2) + min(0, lit_bias)
                    else:
                        tone = 0 if (lp > 0.88 or lit_bias < 0) else 1
                    c.P(px, py, mat, max(0, min(hi, tone)))


def draw_fern_frond(c: MaterialCanvas, x0: int, y0: int, dx: int, dy: int, *, mat: str = "oak_foliage", bright: bool = True) -> None:
    """Paint a contiguous serrated 3-step woodland fern frond (zero detached floating pixel islands)."""
    hi = c.ramp_len(mat) - 1
    tt = hi if bright else hi - 1
    c.R(x0 - 1, y0 - 1, 3, 3, mat, max(1, tt - 2))
    c.R(x0 + dx - 1, y0 + dy - 1, 3, 2, mat, max(2, tt - 1))
    c.R(x0 + dx * 2 - 1, y0 + dy - 1, 3, 2, mat, max(2, tt - 1))
    c.R(x0 + dx * 3 - (1 if dx > 0 else 1), y0 + dy * 2 - 1, 2, 2, mat, tt)
    c.R(x0 + dx, y0 + dy - 2, 2, 1, mat, tt if dy <= 0 else max(2, tt - 1))
    c.R(x0 + dx * 2, y0 + dy + 1, 2, 1, mat, max(0, tt - 3))


def cast_crevice_halo(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Darken background materials inside an overlap halo for deep 3/4 Y-depth separation."""
    for py in range(max(0, cy - ry), min(c.h, cy + ry + 1)):
        for px in range(max(0, cx - rx), min(c.w, cx + rx + 1)):
            d = ((px - cx) / max(1.0, float(rx))) ** 2 + ((py - cy) / max(1.0, float(ry))) ** 2
            if d <= 1.0 and (g := c.get(px, py)) is not None:
                c.P(px, py, g[0], 0 if d < 0.58 else max(0, g[1] - 2))


def clean_confetti(c: MaterialCanvas) -> None:
    """Eliminate isolated 1px single-tone confetti or accidental detached 1px pixels."""
    for _ in range(2):
        updates: list[tuple[int, int, str | None, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                if (cur := c.get(x, y)) is None:
                    continue
                ortho = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                if not ortho:
                    updates.append((x, y, None, 0))
                    continue
                ring = [g for ox in (-1, 0, 1) for oy in (-1, 0, 1) if (ox or oy) and (g := c.get(x + ox, y + oy)) is not None]
                if not any(g == cur for g in ring) and len(ortho) >= 3:
                    best = max(set(ortho), key=ortho.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, mat, t)


def draw_reishi_shelf(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, stem_side: str = "left") -> None:
    """Sculpt a 3/4 kidney-shaped glossy crimson-mahogany reishi shelf with continuous outer cream rim."""
    # Under-shelf dark mahogany cast shadow + shaded pore underside lip
    pad(c, x + 1, y + 2, w - 2, h - 1, "maple_crimson", 0, notch=15)
    pad(c, x + 2, y + h - 1, w - 4, 1, "birch_cream", 1, notch=0)
    pts: set[tuple[int, int]] = set()
    for bx, by, bw, bh in ((x + 1, y + 1, w - 2, h - 2), (x + 2, y, w - 4, h - 2), (x, y + 2, w, max(2, h - 4))):
        for dy in range(max(2, bh)):
            for dx in range(max(3, bw)):
                if not ((dy in (0, bh - 1)) and (dx in (0, bw - 1))):
                    pts.add((bx + dx, by + dy))
    hy = y + h // 2
    hx = (x + 1) if stem_side == "left" else (x + w - 2)
    # Kidney hilum indent at stem attachment
    for ny in (y, y + 1, hy):
        pts.discard((x if stem_side == "left" else x + w - 1, ny))
    max_r = max(3.0, float(w - 2))
    for (px, py) in sorted(pts):
        on_edge = any((px + ox, py + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        near_stem = (px <= x + 2) if stem_side == "left" else (px >= x + w - 3)
        dist = math.hypot((px - hx) * 0.9, (py - hy) * 1.45) / max_r
        if on_edge and not near_stem:
            c.P(px, py, "birch_cream", 6 if (py <= hy and px - x < (w * 3) // 4) else 5)
        elif dist > 0.72 and not near_stem:
            c.P(px, py, "fungi_berry", 4 if py <= hy else 3)
        elif dist > 0.44:
            c.P(px, py, "maple_crimson", 4 if py <= hy else 3)
        elif dist > 0.22:
            c.P(px, py, "maple_crimson", 3 if py < hy else 2)
        else:
            c.P(px, py, "maple_crimson", 1)
    gx = (x + 3) if stem_side == "left" else (x + w - 6)
    c.R(gx, y + 1, min(3, max(2, w // 4)), 2, "maple_crimson", 6)
    c.P(gx + 1, y + 2, "fungi_berry", 4)


def build_reishi_lacquer(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fungi-reishi-lacquer (32x32): 3/4 gnarled root stump with glossy crimson reishi & cream rims."""
    c = MaterialCanvas(32, 32, ramps)
    draw_fern_frond(c, 7, 22, -1, -1, mat="oak_foliage", bright=True)
    draw_fern_frond(c, 24, 22, 1, -1, mat="oak_foliage", bright=False)
    pad(c, 6, 24, 20, 4, "moss_olive", 1, notch=15)

    # Gnarled 3D cylindrical oak/cedar stump + 3 splayed roots
    draw_cyl_limb(c, [(20, 21, 2.5), (25, 25, 2.0), (28, 27, 1.5)], mat="oak_bark", lit_bias=-1, seed=3)
    draw_cyl_limb(c, [(15, 9, 5.8), (15, 16, 5.6), (16, 23, 6.2)], mat="oak_bark", seed=7)
    draw_cyl_limb(c, [(11, 21, 2.9), (7, 25, 2.2), (4, 27, 1.5)], mat="oak_bark", seed=11)
    draw_cyl_limb(c, [(15, 23, 2.6), (14, 27, 2.0), (13, 28, 1.5)], mat="oak_bark", seed=15)
    c.R(14, 12, 3, 7, "oak_bark", 0)
    c.R(12, 13, 2, 5, "oak_bark", 2)
    c.R(18, 11, 3, 9, "red_cedar", 1)

    # Organic ~35% 3/4 irregular gnarled heartwood top plane (y=4..10, jagged broken bark rim)
    c.poly([(11, 4), (17, 4), (21, 6), (20, 10), (14, 11), (9, 9), (9, 6)], lambda px, py: ("oak_bark", 2 if px < 15 else 1))
    c.poly([(11, 5), (17, 5), (19, 7), (18, 9), (13, 10), (10, 8)], lambda px, py: ("birch_cream", 5 if px + py < 24 else 4))
    c.R(13, 7, 4, 2, "oak_bark", 3)
    c.R(17, 6, 2, 2, "oak_bark", 0)  # weathered split notch on back-right cut face
    c.HL(11, 10, 7, "oak_bark", 4)

    pad(c, 7, 24, 5, 3, "moss_olive", 3, notch=3)
    c.R(8, 24, 3, 2, "moss_olive", 5)
    pad(c, 20, 25, 5, 3, "moss_olive", 2, notch=2)

    # 3 Y-depth-staggered kidney-fan Reishi brackets (back-left -> hero mid-right -> lower-left foreground)
    cast_crevice_halo(c, 9, 14, 5, 3)
    draw_reishi_shelf(c, 2, 10, 11, 6, stem_side="right")
    cast_crevice_halo(c, 20, 19, 6, 4)
    c.R(16, 17, 3, 3, "maple_crimson", 1)
    draw_reishi_shelf(c, 16, 14, 14, 8, stem_side="left")
    cast_crevice_halo(c, 11, 22, 5, 3)
    draw_reishi_shelf(c, 6, 19, 10, 6, stem_side="right")

    clean_confetti(c)
    c.foot_shadow(5, 28, 22, h=2, mat="oak_foliage", t=0)
    return c


def draw_puffball_boulder(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int, hero: bool = False) -> None:
    """Sculpt a plump 3/4 boulder-sized cream-white giant puffball from multi-faceted stepped pads."""
    top_h, mid_x = max(4, int(round(h * 0.44))), x + (w * 5) // 9
    c.poly(
        [(x + 3, y + 1), (mid_x - 1, y), (x + w - 4, y + 1), (x + w - 1, y + 4),
         (x + w - 1, y + h - 4), (x + w - 3, y + h - 1), (x + 3, y + h - 1), (x, y + h - 4), (x, y + 4)],
        lambda px, py: ("birch_cream", 4) if px < mid_x else ("roman_marble", 3 if py < y + h - 3 else 2),
    )
    c.poly(
        [(x + 3, y + 1), (mid_x - 1, y), (x + w - 4, y + 1), (x + w - 2, y + top_h - 1),
         (mid_x, y + top_h), (x + 2, y + top_h), (x + 1, y + 4)],
        lambda px, py: ("birch_cream", 6 if (px - x) + (py - y) < (w // 2 + 2) else 5),
    )
    pad(c, x + 2, y, max(4, w // 2 - 1), max(3, top_h - 2), "birch_cream", 6, notch=1)
    c.R(x + 3, y + 1, max(2, w // 3), 2, "roman_marble", 6)
    pad(c, x + 1, y + top_h, max(4, mid_x - x), max(3, h - top_h - 2), "birch_cream", 4, notch=5)
    pad(c, mid_x, y + top_h, max(3, x + w - mid_x - 1), max(3, h - top_h - 2), "roman_marble", 2, notch=8)
    pad(c, x + w - 3, y + 4, 3, max(3, h - 6), "roman_marble", 1, notch=10)
    c.HL(x + 3, y + h - 2, max(3, w - 6), "roman_marble", 1)
    c.HL(x + 4, y + h - 1, max(3, w - 8), "birch_cream", 0)
    if hero:
        c.R(mid_x - 1, y + 2, 3, 2, "birch_cream", 4)
        c.R(mid_x + 1, y + 3, 2, 2, "birch_cream", 3)
        c.R(x + 4, y + top_h + 2, 3, 2, "birch_cream", 3)
    else:
        c.R(mid_x - 1 + (seed % 2), y + 2, 2, 2, "birch_cream", 4)
        c.R(mid_x - 1, y + top_h + 1, 2, 2, "birch_cream", 3)


def build_puffball_giant(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fungi-puffball-giant (32x32): Three Y-staggered boulder-sized cream puffballs in dark fern moss."""
    c = MaterialCanvas(32, 32, ramps)
    draw_fern_frond(c, 6, 13, -1, -1, mat="oak_foliage", bright=True)
    draw_fern_frond(c, 6, 19, -1, 0, mat="lush_green", bright=False)
    draw_fern_frond(c, 25, 13, 1, -1, mat="oak_foliage", bright=False)
    draw_fern_frond(c, 26, 19, 1, 0, mat="oak_foliage", bright=False)
    pad(c, 3, 14, 26, 13, "oak_foliage", 0, notch=15)
    pad(c, 4, 16, 24, 11, "oak_foliage", 1, notch=15)
    pad(c, 5, 18, 9, 6, "moss_olive", 2, notch=3)

    draw_puffball_boulder(c, 5, 4, 16, 16, seed=11, hero=True)
    cast_crevice_halo(c, 20, 17, 6, 6)
    draw_puffball_boulder(c, 17, 11, 13, 14, seed=23, hero=False)
    cast_crevice_halo(c, 13, 21, 7, 5)
    draw_puffball_boulder(c, 8, 16, 12, 12, seed=37, hero=False)

    draw_fern_frond(c, 6, 25, -1, 1, mat="lush_green", bright=True)
    draw_fern_frond(c, 24, 25, 1, 1, mat="oak_foliage", bright=True)
    pad(c, 4, 23, 6, 4, "moss_olive", 3, notch=5)
    c.R(5, 23, 3, 2, "moss_olive", 4)
    pad(c, 19, 24, 7, 4, "oak_foliage", 2, notch=10)
    pad(c, 20, 24, 4, 2, "moss_olive", 3, notch=2)
    c.R(16, 25, 3, 3, "oak_foliage", 0)

    clean_confetti(c)
    c.foot_shadow(5, 27, 22, h=2, mat="oak_foliage", t=0)
    return c


def build_fox_root_den(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fauna-fox-root-den (48x32): 3/4 mossy earth mound gripped by oak roots over fox burrow + bones/berries."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Dark Shaded Earthen Mound Bank (red_cedar 1..2 loam so sunlit oak_bark 0..4 roots pop in 3D relief!)
    c.poly(
        [(9, 7), (22, 5), (36, 7), (43, 13), (44, 23), (40, 27), (7, 27), (3, 23), (4, 13)],
        lambda px, py: tex_cluster(px, py, "red_cedar", 2 if px < 24 else 1, s=31, scale=3, amt=0.26),
    )

    # Stepped ~44% 3/4 Mossy Woodland Top Plane & Side Turf Shelves (notched Keyaki pads, zero dome rings!)
    for sx, sy, sw, sh, smat, st, sn in (
        (5, 8, 37, 9, "oak_foliage", 1, 15),
        (6, 7, 34, 8, "oak_foliage", 2, 15),
        (8, 5, 29, 8, "moss_olive", 2, 15),
        (6, 10, 12, 7, "moss_olive", 3, 5),
        (10, 5, 22, 6, "moss_olive", 3, 15),
        (10, 5, 13, 5, "moss_olive", 4, 3),
        (12, 4, 8, 3, "moss_olive", 5, 3),
        (33, 11, 9, 6, "oak_foliage", 2, 10),
    ):
        pad(c, sx, sy, sw, sh, smat, st, notch=sn)
    pad(c, 8, 4, 8, 4, "oak_foliage", 4, notch=3)
    c.R(9, 3, 4, 2, "oak_foliage", 5)
    draw_fern_frond(c, 6, 16, -1, 0, mat="oak_foliage", bright=True)
    draw_fern_frond(c, 41, 16, 1, 0, mat="oak_foliage", bright=False)

    # 2. Recessed Dark 3/4 Fox Burrow Entrance + Trodden Sandy-Earth Threshold Apron (x=16..32, y=14..28)
    pad(c, 16, 13, 17, 13, "red_cedar", 0, notch=15)
    pad(c, 18, 15, 13, 9, "oak_foliage", 0, notch=3)
    pad(c, 17, 23, 15, 5, "oak_bark", 2, notch=15)
    pad(c, 19, 22, 11, 2, "red_cedar", 1, notch=3)
    pad(c, 18, 25, 12, 3, "oak_bark", 3, notch=12)
    pad(c, 20, 25, 7, 2, "birch_cream", 2, notch=0)

    # 3. Gripping Gnarled 3D Cylindrical Oak Root Crown & 4 Muscular Roots (with dark contact crevices!)
    draw_cyl_limb(c, [(18, 7, 3.0), (23, 7, 3.3), (28, 8, 2.8)], mat="oak_bark", seed=5, shadow_mat="oak_foliage")
    draw_cyl_limb(c, [(18, 8, 2.4), (11, 13, 2.2), (6, 20, 1.9), (4, 25, 1.5)], mat="oak_bark", seed=9, shadow_mat="oak_foliage")
    draw_cyl_limb(c, [(20, 8, 2.6), (17, 14, 2.4), (15, 21, 2.2), (14, 26, 1.6)], mat="oak_bark", seed=13, shadow_mat="red_cedar")
    draw_cyl_limb(c, [(22, 11, 2.3), (27, 12, 2.4), (31, 15, 2.4), (33, 22, 2.1), (35, 26, 1.6)], mat="oak_bark", seed=17, shadow_mat="red_cedar")
    draw_cyl_limb(c, [(27, 8, 2.2), (35, 13, 2.0), (40, 19, 1.8), (43, 25, 1.4)], mat="oak_bark", lit_bias=-1, seed=21, shadow_mat="oak_foliage")
    pad(c, 19, 4, 8, 4, "moss_olive", 4, notch=3)
    c.R(20, 4, 4, 2, "moss_olive", 5)

    pad(c, 7, 21, 6, 4, "moss_olive", 3, notch=5)
    c.R(8, 21, 3, 2, "moss_olive", 4)

    # 4. Fallen Prey Bones & Woodland Berry Clusters (chunky >=2-5px readability, ZERO 1px noise)
    c.R(9, 27, 7, 2, "red_cedar", 0)
    c.R(10, 26, 5, 2, "birch_cream", 5)
    c.R(9, 25, 2, 2, "birch_cream", 6)
    c.R(14, 26, 2, 2, "birch_cream", 6)
    c.HL(10, 27, 5, "birch_cream", 3)
    c.R(28, 26, 4, 2, "birch_cream", 5)
    c.HL(28, 27, 4, "birch_cream", 2)

    pad(c, 35, 20, 7, 6, "oak_foliage", 2, notch=15)
    pad(c, 36, 20, 5, 3, "lush_green", 4, notch=3)
    c.R(36, 22, 3, 2, "maple_crimson", 4)
    c.R(36, 22, 2, 1, "fungi_berry", 4)
    c.R(39, 23, 2, 2, "fungi_berry", 1)
    c.R(39, 23, 2, 1, "fungi_berry", 3)
    c.R(24, 26, 2, 2, "maple_crimson", 4)
    c.R(24, 26, 2, 1, "fungi_berry", 4)

    clean_confetti(c)
    c.foot_shadow(5, 27, 38, h=2, mat="oak_foliage", t=0)
    return c


def draw_antler(
    c: MaterialCanvas,
    beam_pts: Sequence[tuple[int, int]],
    tines: Sequence[tuple[int, int, int, int]],
    burr: tuple[int, int],
) -> None:
    """Sculpt a chunky 2-3px curved pale cream-ivory shed deer antler with upward tines & rock cast shadow."""
    for idx in range(len(beam_pts) - 1):
        x0, y0 = beam_pts[idx]
        x1, y1 = beam_pts[idx + 1]
        steps = max(1, max(abs(x1 - x0), abs(y1 - y0)))
        for s in range(steps + 1):
            px, py = round(x0 + (x1 - x0) * s / steps), round(y0 + (y1 - y0) * s / steps) + 2
            if (g := c.get(px, py)) is not None and g[0] in ("slate_stone", "moss_olive", "oak_foliage"):
                c.P(px, py, g[0], 0)
    for tx0, ty0, tx1, ty1 in tines:
        steps = max(1, max(abs(tx1 - tx0), abs(ty1 - ty0)))
        for s in range(steps + 1):
            u = s / float(steps)
            px, py = round(tx0 + (tx1 - tx0) * u), round(ty0 + (ty1 - ty0) * u)
            c.R(px, py, 2, 2 if u < 0.65 else 1, "birch_cream", 5 if u < 0.65 else 6)
            c.P(px + 1, py + (1 if u < 0.65 else 0), "birch_cream", 3)
            c.P(px, py, "birch_cream", 6)
    for idx in range(len(beam_pts) - 1):
        x0, y0 = beam_pts[idx]
        x1, y1 = beam_pts[idx + 1]
        steps = max(1, max(abs(x1 - x0), abs(y1 - y0)))
        for s in range(steps + 1):
            px, py = round(x0 + (x1 - x0) * s / steps), round(y0 + (y1 - y0) * s / steps)
            c.R(px, py + 1, 2, 1, "birch_cream", 2)
            c.R(px, py, 2, 1, "birch_cream", 5)
            c.P(px, py, "birch_cream", 6)
    c.R(burr[0], burr[1], 3, 2, "oak_bark", 3)
    c.R(burr[0], burr[1], 2, 1, "birch_cream", 4)


def build_shed_antler_rock(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fauna-shed-antler-rock (32x32): 3/4 beveled mossy slate rock cradling paired shed deer antlers."""
    c = MaterialCanvas(32, 32, ramps)

    # Dark woodland fern sprays behind the boulder crest so pale ivory antler tines pop with high contrast!
    draw_fern_frond(c, 8, 9, -1, -1, mat="oak_foliage", bright=True)
    draw_fern_frond(c, 6, 16, -1, 0, mat="lush_green", bright=False)
    draw_fern_frond(c, 23, 10, 1, -1, mat="oak_foliage", bright=False)
    pad(c, 8, 5, 15, 6, "oak_foliage", 1, notch=15)

    # Multi-faceted 3/4 beveled slate boulder (x=4..27, y=7..27, ~42% beveled top plane y=7..15)
    x, y, w, h, mid_x = 4, 7, 24, 20, 17
    c.poly(
        [(x + 4, y + 1), (mid_x, y), (x + w - 4, y + 2), (x + w - 1, y + 6),
         (x + w - 1, y + h - 3), (x + w - 4, y + h - 1), (x + 3, y + h - 1), (x, y + h - 4), (x + 1, y + 5)],
        lambda px, py: ("slate_stone", 2 if px < mid_x else 1),
    )
    c.poly(
        [(x + 4, y + 1), (mid_x, y), (x + w - 4, y + 2), (x + w - 2, y + 8),
         (mid_x + 1, y + 9), (x + 3, y + 9), (x + 1, y + 5)],
        lambda px, py: ("slate_stone", 4 if (px - x) + (py - y) < 12 else 3 if px < mid_x + 3 else 2),
    )
    c.HL(x + 3, y + 9, 9, "slate_stone", 5)
    c.HL(mid_x, y + 9, 8, "slate_stone", 3)
    c.HL(x + 3, y + 10, 9, "slate_stone", 1)
    c.HL(mid_x, y + 10, 8, "slate_stone", 0)
    pad(c, x + 2, y + 11, 9, 6, "slate_stone", 3, notch=5)
    c.line(mid_x - 1, y + 10, mid_x - 3, y + h - 2, "slate_stone", 0)
    c.line(mid_x, y + 10, mid_x - 2, y + h - 2, "slate_stone", 0)
    pad(c, x + w - 5, y + 10, 4, 8, "slate_stone", 0, notch=2)
    c.HL(x + 3, y + h - 1, w - 6, "slate_stone", 0)

    # Lush stepped moss cushions across the upper-left brow & mid-right cradle pocket
    pad(c, 6, 7, 11, 6, "moss_olive", 2, notch=5)
    pad(c, 7, 6, 8, 5, "moss_olive", 3, notch=3)
    c.R(8, 7, 4, 2, "moss_olive", 5)
    pad(c, 15, 12, 8, 4, "moss_olive", 2, notch=3)

    # Y-staggered pair of pale cream-ivory shed deer antlers cleanly separated across the rock saddle
    draw_antler(
        c,
        beam_pts=[(18, 10), (13, 10), (9, 8), (6, 6)],
        tines=[(16, 9, 17, 5), (12, 9, 12, 4), (8, 7, 9, 4)],
        burr=(18, 10),
    )
    draw_antler(
        c,
        beam_pts=[(12, 16), (17, 17), (22, 16), (26, 13)],
        tines=[(15, 16, 15, 12), (20, 16, 20, 11), (24, 14, 25, 10)],
        burr=(11, 16),
    )

    draw_fern_frond(c, 6, 24, -1, 1, mat="lush_green", bright=True)
    draw_fern_frond(c, 25, 24, 1, 1, mat="oak_foliage", bright=True)
    pad(c, 5, 24, 5, 3, "moss_olive", 3, notch=4)

    clean_confetti(c)
    c.foot_shadow(5, 27, 22, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in (
        ("bd-eco-fungi-reishi-lacquer", build_reishi_lacquer),
        ("bd-eco-fungi-puffball-giant", build_puffball_giant),
        ("bd-eco-fauna-fox-root-den", build_fox_root_den),
        ("bd-eco-fauna-shed-antler-rock", build_shed_antler_rock),
    ):
        canvas = builder(ramps)
        out_path = canvas.save(OUT_DIR / f"{sprite_id}.png")
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
