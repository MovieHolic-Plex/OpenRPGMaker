#!/usr/bin/env python3
"""wf03_b08 — Hyrule Living Forest Ecosystem micro-batch (4 tree sprites).

OPRN v5 + Derek Yu v3.1 craft mode:
- Stepped 2-5px Keyaki leaf/frond/bark tuft clusters (zero smooth blob() balloons)
- Selective bottom-right outlining (zero dark rings on sunlit top-left crowns)
- Locked fable-city.json palette, zero #000000, zero 1px confetti, 2px foot_shadow
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem/wf03_b08/pieces"
)


def B(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    c.R(int(x), int(y), max(1, int(w)), max(1, int(h)), mat, int(t))


def paint_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat: str,
    tones: tuple[int, int, int, int],
) -> None:
    """Chunky 3/4 cylindrical limb/trunk along (x, y, radius) waypoints with 45-deg top-left light."""
    dk, sh, mid, hi = tones
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
        for s in range(steps + 1):
            u = s / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            rad = max(1.15, r0 + (r1 - r0) * u)
            ri = int(math.ceil(rad))
            for dy in range(-ri, ri + 1):
                for dx in range(-ri, ri + 1):
                    if dx * dx + dy * dy <= rad * rad + 0.22:
                        proj = (dx * 0.75 + dy * 0.65) / max(1.0, rad)
                        t = hi if proj < -0.34 else mid if proj < 0.20 else sh if proj < 0.66 else dk
                        c.P(int(round(cx + dx)), int(round(cy + dy)), mat, t)


def paint_keyaki_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    mat: str,
    tones: tuple[int, int, int, int, int],
    seed: int,
    crevice_below: bool = True,
) -> None:
    """Sculpt one gap-free 3D foliage lobe out of crisp 3-5px stepped Keyaki leaf tufts."""
    t0, t1, t2, t3, t4 = tones
    if crevice_below:
        for ox in range(-rx + 2, rx - 1, 2):
            arc = int(round(ry * math.sqrt(max(0.0, 1.0 - (ox / max(1.0, rx)) ** 2))))
            if c.on(cx + ox, cy + arc + 1):
                B(c, cx + ox, cy + arc - 1, 3, 2, mat, t0)

    # Solid core base first so overlapping shingle tufts never leave 1px transparent pinholes
    for dy in range(-ry + 2, ry - 1):
        ny = dy / max(1.0, float(ry))
        span = int(round((rx - 1) * math.sqrt(max(0.0, 1.0 - ny * ny))))
        if span >= 2:
            B(c, cx - span, cy + dy, span * 2, 2, mat, t2 if ny < 0 else t1)

    for row_i, dy in enumerate(range(ry - 1, -ry, -2)):
        ny = dy / max(1.0, float(ry))
        half = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.90))))
        if half < 2:
            continue
        dent_l = ((seed + row_i * 5) % 3) - 1
        dent_r = ((seed * 3 + row_i * 7) % 3) - 1
        x = cx - half + dent_l
        x_lim = cx + half - dent_r
        col_i = 0
        while x <= x_lim - 1:
            tw = 3 + ((seed + row_i + col_i * 3) % 3)  # 3..5px wide tuft
            th = 2 + ((seed + col_i) % 2)  # 2..3px tall tuft
            nx = ((x + tw * 0.5) - cx) / max(1.0, float(rx))
            lv = -nx * 0.62 - ny * 0.78 + (((seed + row_i * 3 + col_i * 5) % 3) - 1) * 0.11
            t = t4 if lv > 0.44 else t3 if lv > 0.12 else t2 if lv > -0.24 else t1 if lv > -0.56 else t0
            y_step = -1 if (col_i % 2 == 1 and ny < 0.25) else 0
            B(c, x, cy + dy + y_step, tw, th, mat, t)
            if t >= t3 and tw >= 3:
                B(c, x + 1, cy + dy + y_step - 1, tw - 1, 1, mat, t)
            x += tw - 1
            col_i += 1


def selective_outline(c: MaterialCanvas, keep_mats: set[str] = {"ink"}) -> None:
    """Drop ONLY shaded bottom-right silhouette edges to step 0/1; keep sunlit top-left crowns clean."""
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in keep_mats:
                continue
            mat, tone = cur
            up_empty = y == 0 or snap[y - 1][x] is None
            lf_empty = x == 0 or snap[y][x - 1] is None
            dn_empty = y == c.h - 1 or snap[y + 1][x] is None
            rt_empty = x == c.w - 1 or snap[y][x + 1] is None
            if dn_empty and not up_empty:
                c.P(x, y, mat, min(tone, 1))
            elif rt_empty and not up_empty and not lf_empty:
                c.P(x, y, mat, min(tone, 1 if c.ramp_len(mat) >= 6 else 0))


def despeckle(c: MaterialCanvas, passes: int = 2) -> None:
    """Eliminate isolated 1px color islands (zero 1px salt-and-pepper confetti)."""
    for _ in range(passes):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] == "ink":
                    continue
                nbrs = [
                    snap[y + oy][x + ox]
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + ox < c.w and 0 <= y + oy < c.h and snap[y + oy][x + ox] is not None
                ]
                if nbrs and cur not in nbrs:
                    best = max(set(nbrs), key=nbrs.count)
                    c.P(x, y, best[0], best[1])


# 1. wf-w03-tree-banana-palm (48x48) — Broad 3/4 paddle-leaved banana palm
def build_banana_palm(ramps: PaletteRamps) -> MaterialCanvas:
    c = MaterialCanvas(48, 48, ramps)

    def paddle(
        x0: float, y0: float, x1: float, y1: float, arch: float, hw: float,
        mat: str, tones: tuple[int, int, int, int], rmat: str, rt: int, splits: tuple[float, ...],
    ) -> None:
        dk, sh, mid, hi = tones
        steps = max(12, int(math.hypot(x1 - x0, y1 - y0) * 1.8))
        dx_t, dy_t = x1 - x0, y1 - y0
        ln = max(1.0, math.hypot(dx_t, dy_t))
        px_n, py_n = (-dy_t / ln, dx_t / ln) if dx_t >= 0 else (dy_t / ln, -dx_t / ln)
        rib: list[tuple[int, int]] = []
        for s in range(steps + 1):
            u = s / steps
            bx, by = x0 + dx_t * u, y0 + dy_t * u - math.sin(u * math.pi) * arch
            rib.append((int(round(bx)), int(round(by))))
            env = (math.sin(min(1.0, u * 0.92 + 0.08) * math.pi) ** 0.58) * (0.45 + u * 3.2 if u < 0.16 else 1.0)
            wu = hw * env * (0.42 if any(abs(u - sp) < 0.055 for sp in splits) else 1.0)
            wd = hw * env * (0.42 if any(abs(u - (sp + 0.14)) < 0.055 for sp in splits) else 1.0)
            for k in range(-int(math.ceil(wu)), int(math.ceil(wd)) + 1):
                lx, ly = int(round(bx + px_n * k)), int(round(by + py_n * k))
                t = (hi if u < 0.75 else mid) if k < -1 else mid if k <= 0 else (mid if dx_t < 0 and u < 0.45 else sh) if k < wd * 0.65 else dk
                B(c, lx, ly, 2, 1, mat, t)
        for rx, ry in rib[:-3]:
            B(c, rx, ry, 2, 1, rmat, rt)

    paddle(23, 21, 8, 5, 4.0, 3.8, "green", (0, 1, 2, 3), "foliage", 4, (0.45, 0.72))
    paddle(25, 21, 40, 6, 4.0, 3.8, "green", (0, 1, 2, 3), "foliage", 3, (0.48, 0.74))
    paddle(24, 19, 27, 2, 1.5, 3.3, "foliage", (1, 2, 3, 5), "foliage", 5, (0.55,))

    paint_limb(c, [(24, 44, 4.4), (24, 38, 3.6), (24, 29, 3.2), (24, 21, 3.5)], "moss", (0, 1, 3, 4))
    for sy in (26, 31, 36, 40):
        B(c, 21, sy, 3, 2, "moss", 4)
        B(c, 23, sy + 1, 3, 2, "straw", 2)
        B(c, 26, sy, 2, 3, "wood", 1)
    B(c, 19, 42, 4, 3, "moss", 3)
    B(c, 25, 42, 5, 3, "wood", 2)
    paddle(27, 42, 35, 36, 2.2, 2.1, "foliage", (1, 2, 4, 5), "foliage", 5, ())

    paddle(23, 20, 3, 15, 5.5, 4.4, "foliage", (1, 3, 5, 6), "foliage", 6, (0.38, 0.68))
    paddle(25, 20, 45, 16, 5.5, 4.3, "foliage", (1, 2, 4, 5), "foliage", 5, (0.42, 0.70))
    paddle(23, 19, 18, 3, 2.0, 2.8, "foliage", (2, 4, 5, 6), "moss", 5, ())
    B(c, 20, 21, 9, 4, "foliage", 0)
    paddle(22, 21, 5, 29, 4.2, 4.0, "foliage", (1, 2, 4, 5), "foliage", 6, (0.50,))
    paddle(26, 21, 42, 30, 4.2, 4.0, "foliage", (0, 2, 3, 4), "foliage", 5, (0.52,))

    paint_limb(c, [(22, 22, 1.3), (18, 23, 1.3), (17, 34, 1.1)], "maple", (1, 2, 3, 4))
    for hy, wx, hw in ((24, 15, 6), (27, 14, 6), (30, 15, 5)):
        B(c, wx, hy, hw, 3, "yellow", 3)
        B(c, wx, hy, hw - 2, 2, "yellow", 5)
        B(c, wx + 1, hy + 1, hw - 2, 2, "yellow", 4)
        B(c, wx + hw - 2, hy + 1, 2, 2, "orange", 2)
    B(c, 16, 34, 3, 3, "maple", 3)
    B(c, 16, 34, 2, 2, "pink", 3)
    B(c, 17, 36, 2, 2, "maple", 1)

    selective_outline(c)
    despeckle(c, passes=2)
    c.foot_shadow(18, 45, 13, h=2, mat="ink", t=0)
    return c


# 2. wf-w03-tree-gerudo-date (48x64) — Oasis date palm w/ diamond trunk & dates
def build_gerudo_date(ramps: PaletteRamps) -> MaterialCanvas:
    c = MaterialCanvas(48, 64, ramps)

    def frond(
        x0: float, y0: float, x1: float, y1: float, arch: float, plen_max: int,
        mat: str, tones: tuple[int, int, int, int], st: int,
    ) -> None:
        dk, sh, mid, hi = tones
        steps = max(10, int(math.hypot(x1 - x0, y1 - y0) * 1.45))
        dx_t = x1 - x0
        side = -1 if dx_t < 0 else 1
        spine: list[tuple[int, int]] = []
        for s in range(steps + 1):
            u = s / steps
            bx, by = int(round(x0 + dx_t * u)), int(round(y0 + (y1 - y0) * u - math.sin(u * math.pi) * arch))
            spine.append((bx, by))
            if s % 2 == 0 and 0.12 <= u <= 0.96:
                plen = max(2, int(round(plen_max * math.sin(min(1.0, u * 1.05 + 0.1) * math.pi))))
                for p in range(plen):
                    B(c, bx + side * (p // 2), by + p + 1, 2, 2, mat, hi if (p < 2 and u < 0.65) else mid if p < plen - 1 else sh)
                for p in range(max(2, plen // 2)):
                    B(c, bx - side * (p // 2), by - p, 2, 2, mat, hi if (side < 0 or u < 0.45) else mid)
                if plen >= 4:
                    B(c, bx + side * (plen // 2), by + plen, 2, 2, mat, dk)
        for bx, by in spine:
            B(c, bx, by, 2, 2, mat, st)

    frond(23, 20, 7, 6, 5.0, 4, "green", (0, 1, 2, 3), 3)
    frond(25, 20, 41, 7, 5.0, 4, "green", (0, 1, 2, 3), 2)
    frond(24, 19, 16, 3, 2.5, 4, "foliage", (1, 2, 3, 4), 4)
    frond(25, 19, 33, 4, 2.5, 4, "foliage", (0, 1, 2, 3), 3)

    for y in range(23, 60):
        cx = int(round(24.0 - 1.5 * math.sin((y - 24) / 35.0 * math.pi)))
        hw = 5 if (y > 55 or y < 27) else 4
        ry = y - 23
        for dx in range(-hw, hw + 1):
            crev = ((dx + ry + 12) % 4 == 0) or ((dx - ry + 24) % 4 == 0)
            if dx == -hw:
                c.P(cx + dx, y, "cedar", 2 if crev else 4)
            elif dx >= hw - 1:
                c.P(cx + dx, y, "darkwood", 1 if dx == hw else 2)
            elif crev:
                c.P(cx + dx, y, "wood", 1 if dx > 0 else 2)
            elif dx < 0:
                c.P(cx + dx, y, "cedar", 5 if ry % 4 == 1 else 4)
            elif dx <= 1:
                c.P(cx + dx, y, "cedar", 4 if ry % 4 == 1 else 3)
            else:
                c.P(cx + dx, y, "wood", 3)

    B(c, 18, 57, 4, 3, "cedar", 4)
    B(c, 22, 58, 5, 2, "cedar", 3)
    B(c, 27, 57, 4, 3, "wood", 2)
    B(c, 18, 21, 13, 4, "foliage", 0)

    paint_limb(c, [(21, 22, 1.2), (17, 24, 1.2), (16, 27, 1.1)], "yellow", (2, 3, 4, 5))
    B(c, 15, 25, 4, 3, "yellow", 4)
    B(c, 14, 27, 6, 4, "orange", 3)
    B(c, 14, 27, 3, 3, "orange", 5)
    B(c, 15, 30, 4, 3, "orange", 2)
    B(c, 18, 28, 2, 4, "brick", 2)

    paint_limb(c, [(27, 22, 1.2), (31, 24, 1.2), (32, 27, 1.1)], "yellow", (1, 2, 3, 4))
    B(c, 30, 26, 4, 3, "orange", 4)
    B(c, 29, 28, 6, 4, "orange", 2)
    B(c, 29, 27, 3, 3, "yellow", 4)
    B(c, 30, 31, 4, 2, "brick", 2)

    frond(23, 20, 3, 18, 6.5, 5, "foliage", (1, 3, 5, 6), 5)
    frond(25, 20, 45, 19, 6.2, 5, "foliage", (1, 2, 4, 5), 4)
    frond(22, 21, 7, 29, 4.5, 4, "foliage", (1, 2, 4, 6), 5)
    frond(26, 21, 41, 30, 4.5, 4, "green", (1, 2, 3, 5), 4)
    paint_keyaki_lobe(c, 24, 15, 7, 5, "foliage", (0, 2, 4, 5, 6), seed=19, crevice_below=True)

    selective_outline(c)
    despeckle(c, passes=1)
    c.foot_shadow(17, 60, 15, h=2, mat="ink", t=0)
    return c


# 3. wf-w03-tree-malice-snag (48x64) — Blackened snag w/ magenta malice veins
def build_malice_snag(ramps: PaletteRamps) -> MaterialCanvas:
    c = MaterialCanvas(48, 64, ramps)
    B(c, 13, 56, 22, 4, "kuro", 0)
    B(c, 11, 57, 10, 3, "maple", 1)
    B(c, 27, 57, 11, 3, "maple", 0)

    paint_limb(c, [(25, 57, 6.0), (21, 48, 5.2), (19, 38, 4.5), (23, 27, 3.9), (26, 18, 2.9)], "kuro", (0, 1, 2, 4))
    paint_limb(c, [(21, 52, 3.0), (14, 56, 2.3), (10, 59, 1.7)], "kuro", (0, 1, 2, 3))
    paint_limb(c, [(24, 53, 3.2), (22, 58, 2.3), (19, 60, 1.7)], "kuro", (0, 1, 2, 3))
    paint_limb(c, [(27, 52, 3.2), (34, 56, 2.3), (38, 59, 1.7)], "kuro", (0, 0, 1, 2))

    paint_limb(c, [(20, 34, 3.3), (12, 26, 2.6), (7, 16, 2.0), (10, 9, 1.5)], "kuro", (0, 1, 3, 4))
    paint_limb(c, [(12, 26, 2.2), (5, 23, 1.6)], "kuro", (0, 1, 2, 4))
    paint_limb(c, [(25, 20, 2.9), (22, 11, 2.3), (19, 5, 1.6)], "kuro", (0, 1, 3, 4))
    B(c, 18, 5, 3, 2, "ibushi", 5)
    paint_limb(c, [(23, 28, 3.1), (33, 21, 2.5), (41, 14, 1.8)], "kuro", (0, 1, 2, 3))
    paint_limb(c, [(33, 21, 2.1), (39, 25, 1.7), (42, 30, 1.4)], "kuro", (0, 0, 1, 2))
    paint_limb(c, [(19, 41, 2.5), (12, 38, 2.1)], "kuro", (0, 1, 2, 4))
    B(c, 11, 37, 3, 2, "ibushi", 4)

    for ry, rx in ((23, 22), (29, 19), (36, 17), (44, 18)):
        B(c, rx, ry, 2, 4, "ibushi", 3)
        B(c, rx + 3, ry + 1, 2, 4, "kuro", 0)
    B(c, 21, 33, 4, 5, "ink", 0)
    B(c, 20, 34, 2, 3, "kuro", 2)

    def vein(pts: list[tuple[int, int]], hot: bool = True) -> None:
        for pass_core in (False, True):
            for idx in range(len(pts) - 1):
                x0, y0 = pts[idx]
                x1, y1 = pts[idx + 1]
                steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 1.5))
                for s in range(steps + 1):
                    px, py = int(round(x0 + (x1 - x0) * s / steps)), int(round(y0 + (y1 - y0) * s / steps))
                    if not pass_core:
                        B(c, px - 1, py, 3, 2, "maple", 2)
                    else:
                        B(c, px, py, 2, 1, "pink", 4 if (hot and py > 48) else 3)

    vein([(11, 59), (15, 56), (19, 51), (18, 45), (20, 39)])
    vein([(21, 59), (24, 54), (24, 47), (23, 41), (24, 35)], hot=True)
    vein([(36, 59), (32, 56), (28, 51), (27, 45)], hot=False)
    B(c, 21, 46, 2, 6, "kuro", 0)
    B(c, 25, 48, 2, 6, "kuro", 1)

    B(c, 21, 54, 6, 4, "maple", 2)
    B(c, 22, 55, 4, 2, "pink", 4)
    B(c, 23, 55, 2, 2, "yellow", 5)

    selective_outline(c)
    despeckle(c, passes=1)
    c.foot_shadow(10, 60, 29, h=2, mat="ink", t=0)
    return c


# 4. wf-w03-tree-lightning-oak (48x64) — Split half-deadwood / half-lush oak
def build_lightning_oak(ramps: PaletteRamps) -> MaterialCanvas:
    c = MaterialCanvas(48, 64, ramps)

    paint_keyaki_lobe(c, 31, 20, 9, 7, "foliage", (0, 1, 2, 3, 4), seed=11, crevice_below=False)

    # Left weathered pale deadwood root & shattered lightning-struck boughs
    paint_limb(c, [(12, 59, 2.0), (17, 56, 3.0), (21, 48, 4.0), (17, 37, 3.6)], "stone", (1, 2, 4, 5))
    paint_limb(c, [(17, 37, 3.4), (11, 26, 2.8), (7, 15, 2.1), (5, 8, 1.5)], "cream", (2, 3, 5, 6))
    paint_limb(c, [(11, 26, 2.3), (4, 22, 1.7)], "cream", (2, 3, 5, 6))
    paint_limb(c, [(15, 31, 2.3), (14, 19, 1.9), (12, 11, 1.5)], "cream", (1, 3, 4, 6))
    B(c, 4, 7, 3, 2, "cream", 6)
    B(c, 11, 10, 3, 2, "cream", 6)
    B(c, 3, 21, 3, 2, "cream", 5)

    # Right living veteran oak roots & diverging trunk bough
    paint_limb(c, [(21, 59, 2.0), (24, 54, 3.2), (25, 47, 4.2)], "wood", (0, 1, 3, 4))
    paint_limb(c, [(37, 59, 2.0), (32, 56, 3.2), (28, 47, 4.4), (31, 34, 3.8)], "wood", (0, 2, 3, 5))
    paint_limb(c, [(31, 34, 3.5), (36, 25, 2.8)], "wood", (0, 1, 3, 4))

    # Jagged charred lightning cleft ripping down center (3/4 inner heartwood side-wall)
    for sy in range(39, 57):
        cx = 23 + (sy - 39) // 7
        B(c, cx - 1, sy, 2, 2, "cedar", 4)
        B(c, cx + 1, sy, 2, 2, "darkwood", 0)
    for sy in range(28, 40):
        B(c, 19 - (39 - sy) // 3, sy, 2, 2, "darkwood", 1)
        B(c, 27 + (39 - sy) // 4, sy, 2, 2, "darkwood", 0)

    B(c, 18, 46, 2, 5, "cream", 5)
    B(c, 16, 51, 2, 4, "cream", 4)
    B(c, 28, 43, 2, 5, "cedar", 4)
    B(c, 30, 49, 2, 5, "cedar", 3)
    B(c, 31, 55, 3, 2, "moss", 3)

    # Staggered 7-lobe stepped Keyaki canopy on living right half (organic scalloped silhouette)
    paint_keyaki_lobe(c, 38, 29, 7, 5, "foliage", (0, 1, 2, 4, 5), seed=23, crevice_below=True)
    paint_keyaki_lobe(c, 26, 30, 6, 5, "foliage", (0, 1, 3, 4, 5), seed=31, crevice_below=True)
    paint_keyaki_lobe(c, 40, 20, 7, 6, "foliage", (0, 1, 3, 4, 5), seed=41, crevice_below=True)
    paint_keyaki_lobe(c, 23, 21, 6, 5, "foliage", (1, 2, 3, 5, 6), seed=53, crevice_below=True)
    paint_keyaki_lobe(c, 32, 18, 8, 6, "foliage", (1, 2, 4, 5, 6), seed=61, crevice_below=True)
    paint_keyaki_lobe(c, 35, 10, 7, 5, "foliage", (1, 2, 4, 5, 6), seed=67, crevice_below=True)
    paint_keyaki_lobe(c, 26, 12, 6, 5, "foliage", (2, 3, 4, 5, 6), seed=83, crevice_below=True)

    selective_outline(c)
    despeckle(c, passes=2)
    c.foot_shadow(12, 60, 26, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "wf-w03-tree-banana-palm": build_banana_palm,
        "wf-w03-tree-gerudo-date": build_gerudo_date,
        "wf-w03-tree-malice-snag": build_malice_snag,
        "wf-w03-tree-lightning-oak": build_lightning_oak,
    }
    for sprite_id, builder in targets.items():
        canvas = builder(ramps)
        canvas.save(OUT_DIR / f"{sprite_id}.png")
        print(f"Generated {sprite_id}.png ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
