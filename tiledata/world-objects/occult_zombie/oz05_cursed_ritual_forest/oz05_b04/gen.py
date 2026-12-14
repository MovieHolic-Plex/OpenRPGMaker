#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for occult_zombie oz05_b04 (4 sprites).

Generates ONLY the 4 target PNGs into `pieces/` without overwriting any other
pre-existing verified files:
  - oz-w05-tree-fog-birch (32x64)
  - oz-w05-tree-bell-persimmon (48x48)
  - oz-w05-tree-grave-juniper (32x48)
  - oz-w05-tree-sapling-shroud (32x32)
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, rnd, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/occult-zombie.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def sculpt_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    lit_mat: str = "wood",
    shd_mat: str = "darkwood",
    lit_tones: tuple[int, int, int] = (5, 4, 2),
    shd_tones: tuple[int, int] = (2, 1),
    max_y: int | None = None,
    seed: int = 17,
) -> dict[tuple[int, int], tuple[float, float]]:
    """Sculpt a chunky (>=2-5px) 3D cylindrical trunk, bough, or root flare."""
    y_cap = (c.h - 1) if max_y is None else min(c.h - 1, max_y)
    dense: list[tuple[float, float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
        for k in range(steps + 1):
            t = k / steps
            dense.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))

    pixels: dict[tuple[int, int], tuple[float, float, float]] = {}
    for cx, cy, r in dense:
        ri = int(math.ceil(r)) + 1
        for py in range(int(cy) - ri, int(cy) + ri + 1):
            if not (0 <= py <= y_cap):
                continue
            for px in range(int(cx) - ri, int(cx) + ri + 1):
                if not (0 <= px < c.w):
                    continue
                dx = (px + 0.5 - cx) / max(r, 0.85)
                dy = (py + 0.5 - cy) / max(r, 0.85)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    prev = pixels.get((px, py))
                    if prev is None or d < prev[2]:
                        pixels[(px, py)] = (dx, dy, d)

    out_nrm: dict[tuple[int, int], tuple[float, float]] = {}
    for (px, py), (dx, dy, _d) in pixels.items():
        out_nrm[(px, py)] = (dx, dy)
        v = (-dx * 0.70 - dy * 0.71) + ((h32(px // 2, py // 3, seed) % 5) - 2) * 0.08
        on_edge = any((px + ox, py + oy) not in pixels for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if on_edge and (dx + dy > 0.24):
            c.P(px, py, shd_mat, 0 if dx + dy > 0.72 else shd_tones[1])
        elif v > 0.34:
            c.P(px, py, lit_mat, lit_tones[0])
        elif v > 0.04:
            c.P(px, py, lit_mat, lit_tones[1])
        elif v > -0.26:
            c.P(px, py, lit_mat, lit_tones[2])
        elif v > -0.52:
            c.P(px, py, shd_mat, shd_tones[0])
        else:
            c.P(px, py, shd_mat, shd_tones[1])
    return out_nrm


def sculpt_canopy_lobe(
    c: MaterialCanvas,
    clumps: list[tuple[float, float, float]],
    *,
    cx0: float,
    cy0: float,
    rx0: float,
    ry0: float,
    mat: str,
    crevice_mat: str = "foliage",
    base_tone: int = 3,
    max_tone: int = 5,
    seed: int = 11,
    sunlit_crown: bool = False,
    crown_mat: str | None = None,
    crown_tone: int = 5,
) -> set[tuple[int, int]]:
    """Sculpt one multi-tuft 3D clay foliage lobe with notched inter-lobe crevices & sel-out."""
    mask: set[tuple[int, int]] = set()
    for bx, by, br in clumps:
        ri = int(math.ceil(br)) + 1
        for py in range(int(by) - ri, int(by) + ri + 1):
            for px in range(int(bx) - ri, int(bx) + ri + 1):
                if not (0 <= px < c.w and 0 <= py < c.h):
                    continue
                scallop = ((h32(px // 3, py // 2, seed + 19) % 5) - 2) * 0.05
                eff_r = max(1.3, br * (1.0 + scallop))
                if ((px + 0.5 - bx) / eff_r) ** 2 + ((py + 0.5 - by) / eff_r) ** 2 <= 1.0:
                    mask.add((px, py))

    # Notched 1-2px overhang crevice shadow cast onto lower foliage & upper trunk collars
    foliage_mats = {mat, crevice_mat, crown_mat or mat, "foliage", "moss", "midori", "green"}
    for x, y in mask:
        if (y + 0.5 - cy0) / max(1.0, ry0) < 0.12:
            continue
        depth = 2 if ((x // 3 + seed) % 2 == 0) else 1
        for oy in range(1, depth + 1):
            ty = y + oy
            if (x, ty) not in mask and c.on(x, ty):
                prev = c.get(x, ty)
                if prev is not None and prev[0] in foliage_mats:
                    c.P(x, ty, crevice_mat, 0 if oy == 1 else min(prev[1], 1))
                elif prev is not None and oy == 1:
                    c.shift(x, ty, -2)

    # 45-deg top-left directional 3D volume + 3x2px leaf-pad clusters (zero 1px noise)
    for x, y in mask:
        nx = (x + 0.5 - cx0) / max(1.0, rx0)
        ny = (y + 0.5 - cy0) / max(1.0, ry0)
        nz = math.sqrt(max(0.0, 1.05 - min(1.05, nx * nx + ny * ny)))
        pad = (rnd((x + ((y // 2) % 2)) // 3, y // 2, seed) - 0.48) * 0.48
        lit = (-nx * 0.64 - ny * 0.77) * 0.80 + nz * 0.42 + pad
        dt = 2 if lit > 0.72 else 1 if lit > 0.34 else 0 if lit > -0.06 else -1 if lit > -0.44 else -2
        t = max(0, min(max_tone, base_tone + dt))
        c.P(x, y, crevice_mat if (t == 0 and mat != crevice_mat) else mat, 1 if (t == 0 and mat != crevice_mat) else t)

    if sunlit_crown:
        cmat = crown_mat or mat
        hx, hy = int(round(cx0 - rx0 * 0.28)), int(round(cy0 - ry0 * 0.32))
        for ox, oy, pw, ph, tn in ((-2, -1, 3, 2, crown_tone), (1, -2, 3, 2, max(2, crown_tone - 1)), (-3, 1, 2, 2, max(2, crown_tone - 1))):
            for dy in range(ph):
                for dx in range(pw):
                    if (hx + ox + dx, hy + oy + dy) in mask:
                        c.P(hx + ox + dx, hy + oy + dy, cmat, tn)

    # Selective outlining: open sunlit top-left crown, dark shaded bottom-right overhangs
    for x, y in mask:
        up_out, dn_out = (x, y - 1) not in mask, (x, y + 1) not in mask
        lf_out, rt_out = (x - 1, y) not in mask, (x + 1, y) not in mask
        if not (up_out or dn_out or lf_out or rt_out):
            continue
        nx, ny = (x + 0.5 - cx0) / max(1.0, rx0), (y + 0.5 - cy0) / max(1.0, ry0)
        cur = c.get(x, y)
        if cur is None:
            continue
        if dn_out and ny > 0.20:
            c.P(x, y, crevice_mat, 0 if nx > -0.15 else 1)
        elif rt_out and nx > 0.24 and ny > -0.22:
            c.P(x, y, crevice_mat if ny > 0.15 else mat, 1)
        elif up_out and nx < 0.30:
            c.P(x, y, cur[0], max(3 if sunlit_crown else 2, cur[1]))
        elif lf_out and ny < 0.22:
            c.P(x, y, cur[0], max(2, cur[1]))
        else:
            c.P(x, y, mat, min(cur[1], 2))
    return mask


def draw_stone_34(c: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, *, mossy: bool = True) -> None:
    """Chunky 3/4 field stone / plinth with clear 35-45% top plane and shaded front."""
    for dy in range(top_h):
        inset = 1 if (dy == 0 and w >= 5) else 0
        for dx in range(inset, w - inset):
            m, t = tex_cluster(x + dx, y + dy, "stone", 5 if dx < w * 0.6 else 4, s=23, scale=2)
            c.P(x + dx, y + dy, m, 3 if dy == 0 else t)
    if mossy and w >= 5 and top_h >= 2:
        c.R(x + 1, y + 1, max(2, w // 2), max(1, top_h - 1), "moss", 3)
        c.R(x + 1, y + 1, 2, 1, "moss", 4)
    for dy in range(front_h):
        inset = 1 if (dy == front_h - 1 and w >= 6) else 0
        for dx in range(inset, w - inset):
            t = 0 if (dy == front_h - 1 or dx == w - inset - 1) else (2 if dx < w // 2 else 1)
            c.P(x + dx, y + top_h + dy, "stone", t)


def build_fog_birch(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-fog-birch (32x64): 새벽안개 창백 자작나무."""
    c = MaterialCanvas(32, 64, ramps)
    sculpt_canopy_lobe(
        c, [(16, 18, 6.2), (12, 22, 5.4), (20, 23, 5.4), (16, 27, 5.2)],
        cx0=16.0, cy0=21.5, rx0=9.0, ry0=8.5, mat="moss", crevice_mat="foliage", base_tone=1, max_tone=3, seed=13,
    )

    # Ghostly pale peeling-bark birch trunk, upper forks & dark fissured base flare
    sculpt_limb(c, [(13, 53, 2.3), (9, 57, 1.9), (7, 59, 1.5)], lit_mat="cream", shd_mat="stone", lit_tones=(4, 3, 2), shd_tones=(1, 0), max_y=59, seed=31)
    sculpt_limb(c, [(18, 53, 2.3), (22, 57, 1.9), (24, 59, 1.5)], lit_mat="kinari", shd_mat="kuro", lit_tones=(3, 2, 1), shd_tones=(2, 1), max_y=59, seed=37)
    trunk_px = sculpt_limb(
        c, [(16, 58, 3.8), (15.5, 51, 3.4), (15.0, 43, 3.0), (15.6, 35, 2.8), (16.2, 28, 2.3)],
        lit_mat="cream", shd_mat="stone", lit_tones=(6, 5, 3), shd_tones=(2, 1), max_y=59, seed=41,
    )
    sculpt_limb(c, [(15.5, 33, 2.0), (10.5, 28, 1.6), (7.5, 25, 1.3)], lit_mat="cream", shd_mat="stone", lit_tones=(4, 3, 2), shd_tones=(2, 1), seed=43)
    sculpt_limb(c, [(16.5, 31, 2.0), (21.5, 26, 1.6), (24.0, 23, 1.3)], lit_mat="kinari", shd_mat="stone", lit_tones=(3, 2, 1), shd_tones=(2, 1), seed=47)

    for (px, py), (dx, _dy) in trunk_px.items():
        if py <= 32:
            c.P(px, py, "stone", 1 if dx > 0 else 2)  # under-canopy cast shadow collar
        elif py >= 54 and (py + (0 if dx > 0 else 2)) >= 56:
            c.P(px, py, "kuro", 1 if dx > 0.1 else 2)

    # Tapered almond eye-scars (옹이 눈자국) + curling pale bark lips on trunk
    for sx, sy, sw in ((13, 37, 4), (15, 43, 4), (13, 49, 5)):
        c.HL(sx, sy, sw, "kuro", 2)
        c.R(sx + 1, sy, max(2, sw - 2), 2, "kuro", 0)
        c.HL(sx + 1, sy - 1, max(2, sw - 2), "cream", 6)

    draw_stone_34(c, 5, 56, 6, 2, 2, mossy=True)
    sculpt_limb(c, [(15.5, 55, 2.1), (14.0, 59, 1.5)], lit_mat="kinari", shd_mat="kuro", lit_tones=(4, 3, 2), shd_tones=(2, 1), max_y=59, seed=53)

    # 6 overlapping multi-lobed 3D muted grey-green birch leaf clusters
    for clumps, cx0, cy0, rx0, ry0, bt, mx, sd, cr in (
        ([(6, 29, 3.6), (10, 28, 4.2), (8, 32, 3.2)], 8.5, 29.5, 6.2, 5.0, 3, 5, 61, True),
        ([(22, 30, 4.0), (26, 31, 3.4), (24, 34, 3.0)], 23.5, 31.5, 6.0, 5.0, 2, 4, 67, False),
        ([(20, 20, 4.8), (25, 22, 4.2), (23, 17, 3.8)], 22.5, 20.0, 6.8, 5.6, 2, 4, 71, False),
        ([(7, 19, 4.6), (11, 17, 5.2), (10, 22, 4.2), (5, 21, 3.2)], 9.5, 19.2, 7.2, 5.8, 3, 5, 73, True),
        ([(14, 24, 4.6), (18, 25, 4.4), (16, 22, 4.2)], 16.0, 24.0, 6.5, 4.8, 3, 5, 79, False),
        ([(13, 10, 5.2), (18, 11, 5.0), (15, 7, 4.4), (10, 12, 3.8), (21, 13, 3.6)], 15.5, 10.5, 8.5, 6.2, 4, 5, 83, True),
    ):
        sculpt_canopy_lobe(c, clumps, cx0=cx0, cy0=cy0, rx0=rx0, ry0=ry0, mat="moss", crevice_mat="foliage", base_tone=bt, max_tone=mx, seed=sd, sunlit_crown=cr)

    c.foot_shadow(5, 60, 21, h=2, mat="ink", t=0)
    return c


def _draw_persimmon_fruit(c: MaterialCanvas, x: int, y: int) -> None:
    """Chunky 3x3 ripe orange persimmon (까치밥 감) with 3D spherical lighting & dark calyx."""
    c.R(x, y, 3, 3, "aka", 5)
    c.P(x, y, "aka", 7)
    c.P(x + 1, y, "aka", 6)
    c.P(x, y + 1, "aka", 6)
    c.P(x + 2, y + 1, "aka", 4)
    c.P(x + 1, y + 2, "aka", 4)
    c.P(x + 2, y + 2, "aka", 3)
    c.HL(x, y - 1, 2, "foliage", 1)


def build_bell_persimmon(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-bell-persimmon (48x48): 무당 방울 달린 늙은 감나무."""
    c = MaterialCanvas(48, 48, ramps)

    # Gnarled crooked autumn persimmon trunk, flaring roots & exposed crooked bare limbs
    sculpt_limb(c, [(19, 38, 2.6), (13, 42, 2.0), (10, 43, 1.4)], max_y=43, seed=101)
    sculpt_limb(c, [(25, 38, 2.7), (31, 42, 2.1), (35, 43, 1.4)], max_y=43, seed=103)
    sculpt_limb(c, [(22, 41, 4.4), (21, 36, 4.0), (20, 30, 3.5), (22, 24, 3.2)], max_y=43, seed=107)
    sculpt_limb(c, [(22, 39, 2.4), (21, 42, 1.8)], max_y=43, seed=109)

    sculpt_limb(c, [(20, 27, 2.7), (14, 23, 2.2), (9, 19, 1.7), (6, 17, 1.4)], seed=113)
    sculpt_limb(c, [(13, 23, 1.8), (10, 26, 1.4)], seed=127)
    sculpt_limb(c, [(22, 24, 2.6), (20, 17, 2.1), (23, 12, 1.7)], seed=131)
    sculpt_limb(c, [(23, 25, 2.8), (30, 22, 2.3), (36, 23, 1.9), (41, 21, 1.5)], seed=137)
    sculpt_limb(c, [(29, 22, 2.0), (32, 16, 1.6)], seed=139)

    c.R(20, 32, 3, 4, "darkwood", 0)
    c.VL(19, 32, 4, "wood", 4)

    # 6 sparse dark-autumn overlapping leaf clusters (leaving gnarled bare boughs clearly visible)
    for clumps, cx0, cy0, rx0, ry0, bt, mx, sd, cr in (
        ([(6, 16, 3.8), (10, 15, 4.4), (13, 17, 3.6)], 9.8, 16.0, 6.8, 4.8, 3, 5, 149, True),
        ([(7, 24, 3.2), (10, 25, 3.4)], 8.8, 24.5, 4.8, 3.8, 2, 4, 151, False),
        ([(37, 18, 4.2), (41, 19, 3.8), (39, 22, 3.2)], 39.0, 19.5, 6.0, 4.8, 2, 4, 157, False),
        ([(28, 13, 4.6), (33, 14, 4.4), (31, 17, 3.8)], 31.0, 14.5, 6.6, 5.0, 3, 5, 163, False),
        ([(16, 19, 4.2), (20, 20, 4.0)], 18.0, 19.5, 5.5, 4.2, 2, 4, 167, False),
        ([(17, 9, 4.8), (22, 8, 5.2), (26, 10, 4.4), (14, 11, 3.8)], 20.5, 9.5, 8.5, 5.6, 3, 6, 173, True),
    ):
        sculpt_canopy_lobe(c, clumps, cx0=cx0, cy0=cy0, rx0=rx0, ry0=ry0, mat="midori", crevice_mat="foliage", base_tone=bt, max_tone=mx, seed=sd, sunlit_crown=cr)

    for fx, fy in ((5, 19), (14, 12), (24, 13), (30, 18), (38, 14), (42, 22), (14, 40)):
        _draw_persimmon_fruit(c, fx, fy)

    # Shaman brass ritual bell ribbon (무당 방울 + 붉은/소색 무속 천) tied to right bough
    c.R(32, 22, 4, 3, "red", 4)
    c.HL(32, 22, 3, "red", 5)
    c.P(35, 24, "red", 2)
    for dy in range(12):
        rx = 31 - (1 if dy >= 7 else 0)
        c.P(rx, 25 + dy, "red", 4 if dy < 7 else 3)
        c.P(rx + 1, 25 + dy, "red", 2 if dy < 9 else 1)
    for dy in range(10):
        wx = 36 + (1 if dy >= 5 else 0)
        c.P(wx, 25 + dy, "cream", 5 if dy < 6 else 4)
        c.P(wx + 1, 25 + dy, "kinari", 2)
    c.R(33, 25, 2, 3, "straw", 3)
    c.R(32, 28, 4, 4, "cha", 5)
    c.R(32, 28, 2, 2, "cha", 7)
    c.P(32, 28, "yellow", 5)
    c.VL(35, 29, 3, "cha", 3)
    c.HL(33, 31, 2, "darkwood", 0)
    c.R(35, 31, 3, 3, "cha", 5)
    c.P(35, 31, "cha", 7)
    c.P(37, 33, "cha", 3)
    c.P(36, 33, "darkwood", 0)

    c.foot_shadow(9, 44, 28, h=2, mat="ink", t=0)
    return c


def build_grave_juniper(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-grave-juniper (32x48): 봉분 곁 굽은 향나무."""
    c = MaterialCanvas(32, 48, ramps)

    sculpt_limb(c, [(11, 39, 2.3), (7, 42, 1.6)], lit_mat="cedar", shd_mat="darkwood", lit_tones=(4, 3, 2), shd_tones=(2, 1), max_y=42, seed=211)
    sculpt_limb(c, [(15, 39, 2.3), (18, 42, 1.6)], lit_mat="cedar", shd_mat="darkwood", lit_tones=(3, 2, 1), shd_tones=(2, 1), max_y=42, seed=213)
    sculpt_limb(
        c, [(13.5, 41, 3.3), (12.0, 36, 3.1), (9.8, 30, 2.7), (11.2, 24, 2.4), (12.5, 17, 2.0)],
        lit_mat="cedar", shd_mat="darkwood", lit_tones=(5, 4, 2), shd_tones=(2, 1), max_y=42, seed=223,
    )
    c.line(10, 34, 14, 37, "darkwood", 1)
    c.line(10, 38, 15, 41, "darkwood", 1)

    for clumps, cx0, cy0, rx0, ry0, bt, mx, sd, cr in (
        ([(13, 30, 4.2), (17, 31, 3.8), (15, 27, 3.8)], 15.0, 29.8, 5.8, 4.6, 2, 4, 227, False),
        ([(6, 28, 3.8), (9, 27, 4.4), (7, 31, 3.2)], 7.8, 28.5, 5.4, 4.8, 3, 5, 229, True),
        ([(13, 22, 4.6), (17, 23, 4.0), (15, 19, 3.8)], 15.0, 21.8, 6.0, 5.0, 2, 4, 233, False),
        ([(6, 20, 4.2), (10, 19, 4.8), (8, 16, 3.8)], 8.5, 18.8, 5.8, 5.2, 3, 5, 239, True),
        ([(9, 13, 4.5), (13, 14, 4.4), (11, 10, 4.0), (15, 12, 3.4)], 11.8, 12.5, 6.2, 4.8, 3, 5, 241, True),
        ([(11, 7, 3.6), (13, 5, 2.8), (12, 9, 3.8)], 12.0, 6.8, 4.6, 4.6, 4, 5, 251, True),
    ):
        sculpt_canopy_lobe(
            c, clumps, cx0=cx0, cy0=cy0, rx0=rx0, ry0=ry0,
            mat="foliage", crevice_mat="foliage", base_tone=bt, max_tone=mx, seed=sd,
            sunlit_crown=cr, crown_mat="green", crown_tone=4,
        )

    # Weathered 3/4 mossy grave stone marker (비석) with plinth & 3px 3/4 top cap
    draw_stone_34(c, 18, 39, 12, 2, 2, mossy=True)
    c.box3(20, 27, 8, 3, 10, "stone", tt=5, ft=3, seed=257)
    c.R(26, 28, 2, 12, "stone", 1)
    c.VL(27, 29, 11, "stone", 0)
    c.R(23, 32, 2, 6, "stone", 1)
    c.VL(22, 32, 6, "stone", 4)
    c.R(20, 27, 4, 3, "moss", 3)
    c.R(20, 27, 2, 2, "moss", 4)
    c.R(21, 30, 2, 2, "moss", 2)
    c.R(24, 38, 4, 2, "moss", 3)

    c.foot_shadow(6, 43, 24, h=2, mat="ink", t=0)
    return c


def build_sapling_shroud(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-sapling-shroud (32x32): 베천 묶인 어린 당산나무."""
    c = MaterialCanvas(32, 32, ramps)

    draw_stone_34(c, 6, 24, 6, 2, 2, mossy=True)
    sculpt_limb(c, [(14, 25, 1.9), (11, 27, 1.4)], max_y=27, seed=307)
    sculpt_limb(c, [(17, 25, 1.9), (20, 27, 1.4)], max_y=27, seed=311)
    sculpt_limb(c, [(15.5, 26, 2.4), (15.2, 21, 2.1), (15.5, 15, 1.8)], max_y=27, seed=313)
    sculpt_limb(c, [(15.0, 18, 1.5), (11.5, 16, 1.2)], seed=317)

    for clumps, cx0, cy0, rx0, ry0, bt, mx, sd, cr, ct in (
        ([(9, 16, 2.4), (11, 17, 2.2)], 10.0, 16.5, 3.6, 2.8, 3, 5, 331, False, 5),
        ([(19, 12, 3.8), (23, 13, 3.4), (21, 15, 2.8)], 20.8, 13.2, 5.4, 4.2, 2, 4, 337, False, 5),
        ([(8, 11, 3.8), (12, 12, 4.0), (10, 14, 3.0)], 10.2, 12.0, 5.5, 4.2, 3, 5, 347, True, 5),
        ([(14, 13, 3.8), (17, 13, 3.8)], 15.5, 13.0, 4.8, 3.6, 2, 4, 349, False, 5),
        ([(13, 7, 4.2), (17, 7, 4.2), (15, 5, 3.4), (11, 8, 3.2), (19, 8, 3.2)], 15.2, 7.2, 6.8, 4.6, 3, 5, 353, True, 6),
    ):
        sculpt_canopy_lobe(
            c, clumps, cx0=cx0, cy0=cy0, rx0=rx0, ry0=ry0,
            mat="foliage", crevice_mat="foliage", base_tone=bt, max_tone=mx, seed=sd,
            sunlit_crown=cr, crown_mat="midori", crown_tone=ct,
        )

    # White hemp ritual strip (소색 베천) tied around stem with chunky knot & 2 solid tails
    for x in range(13, 19):
        c.P(x, 19, "cream", 6 if x < 16 else 4)
        c.P(x, 20, "cream", 5 if x < 16 else 3)
        c.P(x, 21, "kinari", 3 if x < 16 else 1)
    c.R(18, 19, 4, 3, "cream", 5)
    c.HL(18, 19, 3, "cream", 6)
    c.VL(21, 19, 3, "kinari", 1)
    c.HL(18, 21, 4, "kinari", 2)
    for dy in range(6):
        c.P(18, 22 + dy, "cream", 5 if dy < 4 else 4)
        c.P(19, 22 + dy, "kinari", 2 if dy < 4 else 1)
    for dy in range(5):
        tx = 20 + (1 if dy >= 2 else 0)
        if dy == 2:
            c.P(20, 22 + dy, "kinari", 2)
        c.P(tx, 22 + dy, "cream", 4 if dy < 3 else 3)
        c.P(tx + 1, 22 + dy, "kinari", 1)

    c.foot_shadow(6, 28, 17, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for fname, builder in (
        ("oz-w05-tree-fog-birch.png", build_fog_birch),
        ("oz-w05-tree-bell-persimmon.png", build_bell_persimmon),
        ("oz-w05-tree-grave-juniper.png", build_grave_juniper),
        ("oz-w05-tree-sapling-shroud.png", build_sapling_shroud),
    ):
        out_path = OUT_DIR / fname
        builder(ramps).save(out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
