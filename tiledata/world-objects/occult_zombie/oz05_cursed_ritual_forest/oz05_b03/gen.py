#!/usr/bin/env python3
"""Generate occult_zombie forest micro-batch oz05_b03 (4 sprites, 48x64 px)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/occult-zombie.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/occult_zombie/oz05_cursed_ritual_forest/oz05_b03/pieces"


def paint_ground_shadow(c: MaterialCanvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Grounded 3/4 elliptical contact shadow (smooth horizontal span, zero #000000)."""
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x + 0.5 - cx) / max(1.0, rx)
            dy = (y + 0.5 - cy) / max(1.0, ry)
            d = dx * dx + dy * dy
            if d <= 0.96 and not c.on(x, y):
                c.P(x, y, "ink", 0 if d < 0.66 else 1)


def paint_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat: str,
    tones: tuple[int, int, int, int] = (0, 1, 3, 4),
) -> None:
    """Chunky >=2-5px 3/4 branch/trunk segment chain with 45-deg top-left lighting."""
    rim_t, shd_t, mid_t, lit_t = tones
    samples: list[tuple[float, float, float]] = []
    for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
        for k in range(steps + 1):
            u = k / float(steps)
            samples.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u))

    painted: dict[tuple[int, int], tuple[float, float, float]] = {}
    for sx, sy, sr in samples:
        ir = int(math.ceil(sr)) + 1
        for py in range(int(sy) - ir, int(sy) + ir + 1):
            for px in range(int(sx) - ir, int(sx) + ir + 1):
                dx, dy = px + 0.5 - sx, py + 0.5 - sy
                d = math.hypot(dx, dy)
                if d <= sr:
                    prev = painted.get((px, py))
                    if prev is None or sr - d > prev[2]:
                        painted[(px, py)] = (dx / max(0.5, sr), dy / max(0.5, sr), sr - d)

    for (px, py), (nx, ny, _) in painted.items():
        dot = nx * (-0.72) + ny * (-0.68)
        t = lit_t if dot > 0.34 else mid_t if dot > -0.14 else shd_t if dot > -0.55 else rim_t
        c.P(px, py, mat, t)


def paint_lobe(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str,
    *,
    tones: tuple[int, int, int, int],
    seed: int = 1,
    accent: tuple[str, int] | None = None,
) -> None:
    """Sculpted 3D clay foliage lobe with 3-6px clusters & Derek Yu sel-out (open top-left)."""
    t_shd, t_dark, t_mid, t_lit = tones
    pts: dict[tuple[int, int], tuple[float, float, float]] = {}
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            dx = (x + 0.5 - cx) / max(1.0, rx)
            dy = (y + 0.5 - cy) / max(1.0, ry)
            ang = int((math.atan2(dy, dx) + math.pi) * 3.2) + seed * 3
            wob = 0.08 * math.sin(ang * 1.7 + seed) + 0.06 * math.cos((x // 3) * 1.3 - (y // 3) * 0.9 + seed)
            if dy > 0.25:
                wob += 0.10 if (((x + seed * 2) // 3) % 2 == 0) else -0.05
            d = dx * dx + dy * dy
            if d <= (1.0 + wob) ** 2:
                pts[(x, y)] = (dx, dy, min(1.0, d))

    for (x, y), (dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.05, 1.0 - d * 0.85))
        _, cl_shift = tex_cluster(x, y, mat, 2, s=seed + 13, scale=3, amt=0.34)
        lit = dx * (-0.65) + dy * (-0.76) + nz * 0.36 + (cl_shift - 2) * 0.19
        if lit > 0.52:
            if accent is not None and lit > 0.74:
                c.P(x, y, accent[0], accent[1])
            else:
                c.P(x, y, mat, t_lit)
        elif lit > 0.10:
            c.P(x, y, mat, t_mid)
        elif lit > -0.32:
            c.P(x, y, mat, t_dark)
        else:
            c.P(x, y, mat, t_shd)

    for (x, y), (dx, dy, _) in pts.items():
        if not any((x + ox, y + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            continue
        if dy > 0.38 or (dx > 0.45 and dy > -0.05):
            c.P(x, y, mat, t_shd)
        elif dy > 0.08 and dx > 0.15:
            g = c.get(x, y)
            if g:
                c.P(x, y, g[0], min(g[1], t_dark))


def paint_boulder_34(c: MaterialCanvas, x: int, y: int, w: int, h: int) -> None:
    """Chunky 3/4 mossy forest boulder with clear 40% top plane, bevel, and shaded front."""
    top_h = max(3, int(round(h * 0.40)))
    for j in range(h):
        for i in range(w):
            if (i + j < 2) or ((w - 1 - i) + j < 2) or (j == h - 1 and i in (0, w - 1)):
                continue
            if j < top_h:
                t = 5 if (i < w * 0.55 and j > 0) else 4
            elif j == top_h:
                t = 5 if i < w * 0.65 else 3
            else:
                t = max(0, (3 if i < w * 0.35 else 2 if i < w * 0.75 else 1) - (1 if j == h - 1 else 0))
            c.P(x + i, y + j, "stone", t)
    c.R(x + 2, y + 1, max(4, w // 2 + 1), max(2, top_h - 1), "moss", 3)
    c.R(x + 3, y + 1, max(3, w // 3), 2, "moss", 4)
    c.R(x + 4, y + top_h, 3, 2, "moss", 2)


def build_twisted_blackpine(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-twisted-blackpine (48x64): crooked 3/4 Korean mountain black pine."""
    c = MaterialCanvas(48, 64, ramps)
    paint_ground_shadow(c, 24.0, 59.5, 15.0, 2.8)
    paint_boulder_34(c, 27, 52, 10, 7)

    # Gnarled roots, crooked S-curve dark bark trunk, and horizontal pine boughs
    paint_limb(c, [(13, 59, 1.8), (18, 56, 2.5), (23, 54, 3.6)], "darkwood", (0, 1, 3, 4))
    paint_limb(c, [(32, 59, 1.8), (27, 56, 2.6), (24, 54, 3.4)], "darkwood", (0, 1, 2, 4))
    paint_limb(c, [(23, 58, 2.0), (23, 54, 3.6)], "darkwood", (0, 1, 3, 4))
    paint_limb(c, [(23, 55, 3.8), (19, 46, 3.4), (18, 38, 3.1), (24, 30, 2.8), (23, 20, 2.3), (21, 13, 1.8)], "darkwood")
    paint_limb(c, [(18, 39, 2.4), (11, 36, 2.0), (7, 35, 1.6)], "darkwood", (0, 1, 2, 4))
    paint_limb(c, [(24, 31, 2.4), (33, 29, 2.0), (39, 30, 1.6)], "darkwood", (0, 1, 2, 4))
    paint_limb(c, [(22, 22, 2.1), (13, 20, 1.8)], "darkwood", (0, 1, 2, 4))
    paint_limb(c, [(23, 19, 2.0), (32, 18, 1.7)], "darkwood", (0, 1, 2, 4))

    # Bark crevices + organic stepped pale lichen patches (3-5px contiguous)
    c.R(20, 44, 2, 5, "darkwood", 0)
    c.R(23, 50, 2, 6, "darkwood", 0)
    c.R(22, 33, 2, 4, "kuro", 1)
    for lx, ly in ((17, 41), (21, 48), (22, 28)):
        c.R(lx, ly, 3, 2, "moss", 4)
        c.HL(lx, ly, 2, "moss", 5)
        c.HL(lx + 1, ly + 2, 2, "moss", 3)

    # 7 overlapping dark-teal pine needle cloud tiers
    paint_lobe(c, 25, 23, 13.0, 6.5, "teal", tones=(0, 0, 1, 2), seed=2)
    paint_lobe(c, 11, 33, 8.5, 5.2, "foliage", tones=(0, 1, 2, 4), seed=5, accent=("teal", 3))
    paint_lobe(c, 36, 29, 9.0, 5.2, "teal", tones=(0, 1, 2, 3), seed=8, accent=("foliage", 4))
    paint_lobe(c, 13, 20, 9.5, 5.5, "foliage", tones=(0, 1, 3, 4), seed=11, accent=("teal", 4))
    paint_lobe(c, 33, 18, 9.5, 5.2, "foliage", tones=(0, 1, 2, 4), seed=14, accent=("teal", 3))
    paint_lobe(c, 23, 25, 9.0, 5.0, "teal", tones=(0, 1, 2, 4), seed=17, accent=("foliage", 4))
    paint_lobe(c, 21, 10, 10.5, 5.8, "foliage", tones=(0, 1, 3, 4), seed=21, accent=("teal", 4))

    for hx, hy, hw in ((15, 7, 4), (19, 6, 4), (8, 17, 4), (12, 16, 3), (6, 30, 4), (29, 15, 4), (19, 22, 4)):
        c.HL(hx, hy, hw, "foliage", 4)
        c.HL(hx + 1, hy + 1, max(2, hw - 1), "teal", 3)
    c.R(13, 35, 3, 2, "moss", 4)
    return c


def build_blood_maple(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-blood-maple (48x64): 3/4 dark trunk + crimson/maroon canopy + fallen leaves."""
    c = MaterialCanvas(48, 64, ramps)
    paint_ground_shadow(c, 24.0, 59.5, 16.0, 2.8)

    # Contiguous 3-4px fallen crimson leaves around root flare
    for lx, ly, lw, mt, tt in (
        (10, 58, 3, "maple", 3),
        (14, 60, 4, "red", 2),
        (19, 60, 3, "maple", 4),
        (29, 59, 4, "maple", 3),
        (34, 57, 3, "red", 3),
        (25, 60, 3, "maple", 2),
    ):
        c.R(lx, ly, lw, 2, mt, tt)
        c.P(lx, ly, mt, min(5, tt + 1))

    # Gnarled trunk, root flare, hollow scar, and scaffold limbs
    paint_limb(c, [(13, 59, 1.9), (19, 55, 2.8), (23, 51, 4.0)], "wood", (0, 1, 2, 4))
    paint_limb(c, [(34, 59, 1.9), (28, 55, 2.8), (25, 51, 3.8)], "darkwood", (0, 1, 2, 4))
    paint_limb(c, [(21, 59, 1.8), (23, 54, 3.4)], "wood")
    paint_limb(c, [(24, 54, 4.3), (23, 45, 3.9), (24, 36, 3.5), (24, 28, 2.8)], "darkwood", (0, 1, 2, 4))
    c.R(20, 40, 2, 11, "wood", 4)
    c.R(23, 46, 3, 6, "darkwood", 0)
    c.R(24, 47, 2, 4, "ink", 0)

    paint_limb(c, [(22, 36, 2.5), (14, 31, 2.1), (9, 28, 1.7)], "darkwood", (0, 1, 2, 4))
    paint_limb(c, [(25, 35, 2.5), (34, 30, 2.1), (39, 28, 1.7)], "darkwood", (0, 1, 2, 3))
    paint_limb(c, [(23, 29, 2.3), (17, 20, 1.9)], "darkwood", (0, 1, 2, 4))
    paint_limb(c, [(25, 29, 2.3), (31, 20, 1.9)], "darkwood", (0, 1, 2, 3))

    # 8 overlapping crimson-and-maroon autumn leaf clusters
    paint_lobe(c, 25, 24, 14.0, 9.0, "maple", tones=(0, 0, 1, 2), seed=3)
    paint_lobe(c, 10, 30, 7.8, 6.2, "maple", tones=(0, 1, 3, 4), seed=7, accent=("red", 3))
    paint_lobe(c, 38, 30, 7.8, 6.0, "maple", tones=(0, 1, 2, 3), seed=11, accent=("red", 2))
    paint_lobe(c, 13, 19, 8.8, 6.8, "red", tones=(0, 1, 2, 3), seed=15, accent=("maple", 4))
    paint_lobe(c, 35, 19, 8.5, 6.5, "maple", tones=(0, 1, 2, 4), seed=19, accent=("red", 3))
    paint_lobe(c, 24, 31, 8.2, 5.5, "maple", tones=(0, 1, 2, 4), seed=23, accent=("red", 3))
    paint_lobe(c, 26, 21, 8.5, 6.5, "red", tones=(0, 1, 2, 3), seed=29, accent=("maple", 4))
    paint_lobe(c, 21, 11, 10.0, 6.8, "maple", tones=(0, 1, 3, 4), seed=31, accent=("maple", 5))

    for hx, hy, hw in ((15, 7, 4), (19, 6, 4), (8, 15, 4), (7, 26, 3), (21, 17, 4), (31, 15, 3)):
        c.R(hx, hy, hw, 2, "maple", 4)
        c.HL(hx, hy, max(2, hw - 1), "maple", 5)
    for cx0, cy0, cw in ((16, 24, 5), (27, 26, 5), (18, 16, 4), (29, 17, 4)):
        c.HL(cx0, cy0, cw, "maple", 0)
        c.HL(cx0 + 1, cy0 + 1, cw - 1, "red", 0)
    return c


def build_dead_crow_snag(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-dead-crow-snag (48x64): ash-grey dead snag, chunky limbs, crow nest & talisman."""
    c = MaterialCanvas(48, 64, ramps)
    paint_ground_shadow(c, 24.0, 59.5, 14.0, 2.8)

    # Bleached skeletal roots, trunk, bark cracks, and chunky >=3px bare limbs
    paint_limb(c, [(12, 59, 1.8), (18, 56, 2.5), (22, 52, 3.6)], "stone", (0, 1, 3, 5))
    paint_limb(c, [(35, 59, 1.8), (29, 56, 2.5), (25, 52, 3.5)], "pavement", (0, 1, 2, 4))
    paint_limb(c, [(21, 59, 1.8), (23, 55, 3.0)], "stone", (0, 1, 3, 5))
    paint_limb(c, [(23, 54, 4.2), (22, 44, 3.8), (23, 35, 3.5), (24, 27, 3.2)], "stone", (0, 1, 3, 5))
    c.R(19, 36, 2, 14, "kinari", 4)
    c.R(20, 29, 2, 7, "stone", 6)
    c.R(23, 47, 2, 8, "stone", 0)
    c.R(24, 50, 2, 5, "ink", 0)
    c.R(23, 33, 2, 5, "pavement", 0)

    paint_limb(c, [(23, 28, 2.7), (16, 22, 2.3), (12, 14, 1.9), (9, 8, 1.5)], "stone", (0, 1, 3, 5))
    paint_limb(c, [(21, 34, 2.3), (13, 31, 1.9), (6, 33, 1.5)], "stone", (0, 1, 3, 5))
    paint_limb(c, [(13, 31, 1.8), (10, 25, 1.5)], "stone", (0, 1, 3, 5))
    paint_limb(c, [(24, 27, 2.5), (22, 17, 2.0), (24, 9, 1.6)], "stone", (0, 1, 3, 6))
    paint_limb(c, [(25, 28, 2.7), (32, 24, 2.3), (38, 17, 1.9), (42, 11, 1.5)], "stone", (0, 1, 3, 5))
    paint_limb(c, [(33, 24, 2.0), (40, 26, 1.6)], "pavement", (0, 1, 2, 4))
    paint_limb(c, [(16, 22, 1.9), (18, 14, 1.5)], "stone", (0, 1, 3, 5))

    # 3/4 dark twig crow nest in fork + perched dark crow
    for ny in range(20, 28):
        for nx in range(22, 36):
            if ((nx - 28.5) / 6.8) ** 2 + ((ny - 23.5) / 3.8) ** 2 <= 1.0:
                mat = "wood" if ny <= 22 else "darkwood"
                t = (3 if nx < 29 else 2) if ny <= 22 else ((2 if nx < 28 else 1) if ny <= 25 else 0)
                c.P(nx, ny, mat, t)
    c.R(24, 21, 9, 3, "darkwood", 0)
    c.R(25, 22, 7, 2, "ink", 0)
    c.HL(23, 20, 6, "wood", 4)
    c.HL(24, 24, 5, "cha", 3)
    c.HL(29, 25, 5, "darkwood", 2)
    c.R(27, 17, 5, 5, "kuro", 1)
    c.R(26, 16, 4, 3, "kuro", 2)
    c.R(27, 16, 2, 2, "kuro", 3)
    c.R(24, 17, 2, 2, "stone", 4)
    c.R(31, 19, 3, 2, "kuro", 0)

    # Straw binding rope + chunky paper talisman strips with red glyphs
    c.R(20, 38, 7, 2, "straw", 3)
    c.HL(20, 38, 5, "straw", 4)
    c.P(26, 39, "straw", 1)
    c.R(21, 40, 4, 8, "cream", 5)
    c.VL(21, 40, 8, "cream", 6)
    c.VL(24, 40, 8, "cream", 3)
    c.R(22, 41, 2, 2, "red", 2)
    c.R(22, 44, 2, 3, "red", 3)
    c.R(12, 32, 3, 7, "yellow", 4)
    c.VL(12, 32, 7, "yellow", 5)
    c.R(13, 33, 2, 2, "red", 2)
    c.R(13, 36, 2, 2, "red", 3)
    return c


def paint_bamboo_culm(
    c: MaterialCanvas,
    x0: int,
    y_top: int,
    y_bot: int,
    w: int,
    *,
    bend: int,
    tones: tuple[int, int, int],
    step: int = 7,
    off: int = 2,
) -> None:
    """Chunky 3-4px 3/4 dark-jade bamboo culm with lit left, shaded right, and node rings."""
    t_shd, t_mid, t_lit = tones
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        u = (y - y_top) / float(span)
        bx = x0 + int(round(bend * (1.0 - u) * (1.0 - u)))
        is_node = ((y - off) % step) == 0 and y_top + 2 < y < y_bot - 1
        is_under = ((y - off) % step) == 1 and y_top + 2 < y < y_bot - 1
        for dx in range(w):
            if dx == 0:
                t = min(6, t_lit + (1 if is_node else 0))
            elif dx == w - 1:
                t = max(0, t_shd - (1 if is_under else 0))
            else:
                t = min(6, t_mid + 1) if is_node else max(0, t_mid - 1) if is_under else t_mid
            c.P(bx + dx, y, "foliage", t)
        if is_node:
            c.P(bx - 1, y, "midori", min(7, t_lit + 1))


def paint_bamboo_tuft(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, tones: tuple[int, int, int, int], seed: int) -> None:
    """Layered drooping bamboo leaf cluster with chunky 2-3px pointed lance blades."""
    paint_lobe(c, cx, cy, rx, ry, "foliage", tones=tones, seed=seed, accent=("midori", tones[3] + 1))
    for bx, by, dx_step in ((-rx + 2, 1, -1), (-rx // 2, 2, -1), (0, 2, 0), (rx // 2, 2, 1), (rx - 2, 1, 1)):
        px, py = cx + bx, cy + int(ry * 0.65) + by
        tone = tones[2] if bx < 0 else tones[1]
        for k in range(3):
            c.R(px + dx_step * k, py + k, 2, 2, "foliage", tone if k < 2 else tones[0])


def build_dark_bamboo(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-tree-dark-bamboo (48x64): chunky 3-4px dark-jade bamboo culms, nodes, leaf tufts & mossy stone."""
    c = MaterialCanvas(48, 64, ramps)
    paint_ground_shadow(c, 24.0, 59.5, 16.0, 2.8)

    for y in range(54, 60):
        half = 12 + (y - 54)
        for x in range(max(7, 25 - half), min(41, 25 + half)):
            c.P(x, y, "soil", 2 if x < 24 and y < 57 else 1 if y < 59 else 0)

    # Back-row & front-row 3-4px bamboo culms + hollow cut stub
    paint_bamboo_culm(c, 16, 15, 56, 3, bend=-2, tones=(0, 1, 2), step=7, off=1)
    paint_bamboo_culm(c, 23, 12, 57, 3, bend=0, tones=(0, 1, 2), step=8, off=3)
    paint_bamboo_culm(c, 31, 16, 57, 3, bend=3, tones=(0, 1, 2), step=7, off=4)
    paint_bamboo_tuft(c, 14, 18, 8, 5, (0, 0, 1, 2), seed=4)
    paint_bamboo_tuft(c, 34, 19, 8, 5, (0, 0, 1, 2), seed=9)

    paint_bamboo_culm(c, 13, 21, 57, 3, bend=-3, tones=(1, 2, 4), step=7, off=2)
    paint_bamboo_culm(c, 20, 11, 58, 4, bend=-1, tones=(1, 3, 4), step=7, off=5)
    paint_bamboo_culm(c, 27, 13, 58, 4, bend=2, tones=(0, 2, 4), step=8, off=2)
    paint_bamboo_culm(c, 34, 24, 58, 3, bend=3, tones=(0, 2, 3), step=7, off=0)
    paint_bamboo_culm(c, 37, 48, 58, 4, bend=0, tones=(0, 2, 3), step=6, off=1)
    c.R(37, 47, 4, 2, "straw", 4)
    c.R(38, 47, 2, 1, "ink", 0)

    paint_boulder_34(c, 9, 50, 12, 9)
    c.R(19, 55, 5, 3, "moss", 2)
    c.R(20, 55, 3, 2, "moss", 3)

    # Layered overlapping bamboo leaf tufts
    paint_bamboo_tuft(c, 10, 26, 7, 5, (0, 1, 3, 4), seed=12)
    paint_bamboo_tuft(c, 38, 27, 7, 5, (0, 1, 2, 3), seed=16)
    paint_bamboo_tuft(c, 16, 12, 8, 5, (0, 1, 3, 4), seed=22)
    paint_bamboo_tuft(c, 31, 13, 8, 5, (0, 1, 2, 4), seed=27)
    paint_bamboo_tuft(c, 23, 8, 9, 5, (0, 1, 3, 5), seed=33)

    for hx, hy, hw in ((17, 5, 4), (21, 4, 4), (10, 10, 4), (6, 23, 3), (27, 10, 3)):
        c.HL(hx, hy, hw, "foliage", 5)
        c.HL(hx + 1, hy + 1, max(2, hw - 1), "midori", 5)
    return c


TARGETS = {
    "oz-w05-tree-twisted-blackpine": build_twisted_blackpine,
    "oz-w05-tree-blood-maple": build_blood_maple,
    "oz-w05-tree-dead-crow-snag": build_dead_crow_snag,
    "oz-w05-tree-dark-bamboo": build_dark_bamboo,
}


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for sprite_id, builder in TARGETS.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        builder(ramps).save(out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
