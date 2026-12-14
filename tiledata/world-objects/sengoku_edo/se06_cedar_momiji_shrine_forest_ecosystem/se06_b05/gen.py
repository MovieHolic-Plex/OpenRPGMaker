#!/usr/bin/env python3
"""SE06 se06_b05 generator — Sengoku Edo Cedar, Momiji & Shrine Forest Ecosystem (5 sprites).

Items:
  1. se-w06-rock-koke-garden    (48x48, 3x3, B): 3/4 dark-grey mountain boulder draped in thick velvety emerald moss cushions.
  2. se-w06-rock-valley-crag    (48x32, 3x2, B): 3/4 layered slate rock dusted with scarlet autumn maple leaves.
  3. se-w06-log-shiitake-oak    (48x32, 3x2, B): 3/4 mossy fallen log sprouting plump brown-capped Shiitake mushrooms.
  4. se-w06-stump-ancient-sugi  (48x32, 3x2, B): Wide 3/4 flared red-cedar stump with lush moss rim and young cedar sprout.
  5. se-w06-water-shishiodoshi  (48x48, 3x3, B): 3/4 carved stone water basin fed by a bamboo spout spilling clear rippling mountain water.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky moss, leaf, or rock cluster (zero 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def rock_block_34(
    c: MaterialCanvas,
    top_pts: list[tuple[float, float]],
    front_h: int,
    *,
    top_mat: str = "stone",
    front_mat: str = "ibushi",
    top_t: int = 4,
    front_t: int = 2,
    seed: int = 1,
) -> None:
    """Sculpt a chiseled 3/4 boulder block with 35-45% horizontal top plateau, 1px sunlit bevel, and striated cliff face."""
    xs = [int(round(p[0])) for p in top_pts]
    x_min, x_max = min(xs), max(xs)
    w_span = max(1, x_max - x_min)

    tmp = MaterialCanvas(c.w, c.h, {"m": [(40, 40, 50), (90, 90, 100)]})
    tmp.poly(top_pts, lambda _x, _y: ("m", 1))
    mask: set[tuple[int, int]] = set()
    col_top: dict[int, int] = {}
    col_bot: dict[int, int] = {}
    for y in range(c.h):
        for x in range(c.w):
            if tmp.on(x, y):
                mask.add((x, y))
                col_top[x] = min(y, col_top.get(x, y))
                col_bot[x] = max(y, col_bot.get(x, y))

    nf = c.ramp_len(front_mat) - 1
    for x, yb in sorted(col_bot.items()):
        nx = (x - x_min) / float(w_span)
        rag = ((x // 3 + seed) % 3) - 1
        fh = max(3, front_h + rag - (2 if nx > 0.80 else 0))
        base_ft = front_t + (1 if nx < 0.30 else 0 if nx < 0.68 else -1)
        for dy in range(1, fh + 1):
            py = yb + dy
            bx, by = (x + seed) // 3, py // 2
            strata = (h32(bx, by, seed + 17) % 3) - 1
            if dy == 1:
                t = max(1, base_ft - 1)
            elif dy >= fh - 1:
                t = max(0, base_ft - 2 if nx > 0.55 else base_ft - 1)
            else:
                t = base_ft + (1 if strata == 1 and nx < 0.65 else -1 if strata == -1 else 0)
            c.P(x, py, front_mat, max(0, min(nf, t)))

    nt = c.ramp_len(top_mat) - 1
    for x, y in mask:
        nx = (x - x_min) / float(w_span)
        if y == col_bot[x] and nx < 0.82:
            t = min(nt, top_t + 1)
        elif y == col_top[x] and nx > 0.40:
            t = max(1, top_t - 1)
        else:
            _, ct = tex_cluster(x, y, top_mat, top_t, s=seed + 23, scale=2, amt=0.42)
            t = ct - (1 if nx > 0.72 else 0) + (1 if nx < 0.24 and y < col_bot[x] else 0)
        c.P(x, y, top_mat, max(1, min(nt, t)))


def rock_fissure(c: MaterialCanvas, pts: list[tuple[int, int]], mat: str = "kawara") -> None:
    """Carve a 2px dark rock cleft with a 1px sunlit catch-edge."""
    n = c.ramp_len(mat) - 1
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            px = round(x0 + (x1 - x0) * i / steps)
            py = round(y0 + (y1 - y0) * i / steps)
            if c.on(px, py):
                c.P(px, py, mat, 0)
            if c.on(px + 1, py):
                c.P(px + 1, py, mat, 1)
            if c.on(px - 1, py):
                g = c.get(px - 1, py)
                if g and g[1] >= 2:
                    c.P(px - 1, py, mat, min(n, g[1] + 1))


def moss_cushion(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "moss",
    sec_mat: str = "foliage",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt a velvety 3/4 Kyoto moss cushion dome out of stepped 2-4px tufts with hanging fringe."""
    mask: set[tuple[int, int]] = set()
    for dy in range(-ry, ry + 1):
        ny = dy / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.85))))
        if span < 1:
            continue
        jl = (h32(dy + ry, 1, seed) % 2)
        jr = (h32(dy + ry, 2, seed) % 2)
        for x in range(cx - span + jl, cx + span - jr + 1):
            mask.add((x, cy + dy))

    # Hanging 2-3px velvet moss fringe tabs along front-bottom lip
    for ox in range(-rx + 1, rx - 1, 3):
        tw = 2 + (h32(ox + 20, 3, seed) % 2)
        for dx in range(tw):
            mask.add((cx + ox + dx, cy + ry))
            if (ox + seed) % 2 == 0:
                mask.add((cx + ox + dx, cy + ry + 1))

    nm, ns = c.ramp_len(main_mat) - 1, c.ramp_len(sec_mat) - 1
    for x, y in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = (x + seed) // 2, (y + seed) // 2
        use_sec = (h32(bx, by, seed + 19) % 3 == 0)
        mat = sec_mat if use_sec else main_mat
        rmax = ns if use_sec else nm
        cj = ((h32(bx, by, seed + 7) % 3) - 1) * 0.16
        lit = -0.55 * nx - 0.78 * ny + cj
        if (x, y + 1) not in mask and ny > 0.25:
            t = min(rmax, max(0, shd_t - (1 if nx > 0.2 else 0)))
        elif lit > 0.36:
            t = min(rmax, top_t)
        elif lit > 0.04:
            t = min(rmax, max(shd_t + 1, top_t - 1))
        elif lit > -0.32:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, shd_t)
        c.P(x, y, mat, max(0, t))


def maple_leaf_cluster(c: MaterialCanvas, x: int, y: int, *, variant: int = 0) -> None:
    """Paint a crisp 4x3 or 5x3 3/4 autumn momiji leaf cluster (scarlet, vermilion & orange)."""
    if variant % 3 == 0:
        stamp_pad(c, x, y, 4, 3, "maple", 4)
        c.HL(x, y, 2, "red", 4)
        c.P(x + 1, y, "orange", 4)
        c.HL(x + 1, y + 2, 3, "maple", 2)
    elif variant % 3 == 1:
        stamp_pad(c, x, y, 5, 3, "aka", 4)
        c.HL(x + 1, y, 2, "orange", 5)
        c.HL(x, y + 1, 2, "red", 4)
        c.HL(x + 2, y + 2, 3, "maple", 2)
    else:
        stamp_pad(c, x, y, 3, 2, "orange", 4)
        c.P(x, y, "yellow", 4)
        c.HL(x + 1, y + 1, 2, "maple", 3)


def shiitake_cap_34(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, show_stem: bool = True) -> None:
    """Sculpt a plump 3/4 brown-capped Shiitake mushroom with cream cracked *donko* fissures & pale gill rim."""
    if show_stem:
        c.R(cx - 1, cy + ry, 2, 2, "cream", 5)
        c.P(cx + 1, cy + ry, "kinari", 3)
        c.P(cx, cy + ry + 1, "cream", 3)

    for dy in range(-ry, ry + 1):
        py = cy + dy
        span = max(1, int(round(rx * math.sqrt(max(0.0, 1.0 - (dy / max(1.0, ry + 0.3)) ** 2)))))
        for dx in range(-span, span + 1):
            px = cx + dx
            nx = dx / max(1.0, float(rx))
            ny = dy / max(1.0, float(ry))
            if dy == ry:
                c.P(px, py, "cream" if abs(dx) < span else "wood", 4 if abs(dx) < span else 1)
            elif nx < -0.25 and ny <= 0.0:
                c.P(px, py, "cha", 5)
            elif nx + ny < 0.25:
                c.P(px, py, "cha", 4)
            elif nx < 0.45:
                c.P(px, py, "wood", 3)
            else:
                c.P(px, py, "darkwood", 2)
    # Iconic pale cream *hana-donko* star crack across top-left cap dome
    if rx >= 3:
        c.HL(cx - 1, cy - 1, 2, "cream", 5)
        c.P(cx + 1, cy, "cha", 6)


def polish_clusters_and_selout(c: MaterialCanvas, *, preserve_mats: set[str] | None = None) -> None:
    """Absorb isolated 1px speckles into 2-4px clusters and apply 45-deg top-left selective outline."""
    keep = preserve_mats or set()
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in ("ink", *keep):
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    ys = [y for y in range(c.h) for x in range(c.w) if snap[y][x] is not None]
    if not ys:
        return
    y_mid = (min(ys) + max(ys)) * 0.50
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] in ("ink", *keep):
                continue
            mat, tone = cell
            up = y == 0 or snap[y - 1][x] is None
            dn = y == c.h - 1 or snap[y + 1][x] is None
            lf = x == 0 or snap[y][x - 1] is None
            rt = x == c.w - 1 or snap[y][x + 1] is None
            if not (up or dn or lf or rt):
                continue
            rmax = c.ramp_len(mat) - 1
            if dn and not up:
                c.P(x, y, mat, min(tone, 0 if y >= max(ys) - 3 else 1))
            elif rt and not up and y > y_mid:
                c.P(x, y, mat, min(tone, 1))
            elif (up or lf) and y < y_mid and x < c.w * 0.68:
                c.P(x, y, mat, max(tone, min(rmax - 1, 3)))


def build_rock_koke_garden(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-rock-koke-garden (48x48): 3/4 dark-grey Kyoto keiseki garden boulder draped in emerald moss."""
    c = MaterialCanvas(48, 48, ramps)

    # 1. Rear-right secondary granite shoulder block
    rock_block_34(
        c,
        [(23, 9), (37, 10), (43, 16), (40, 22), (25, 22), (20, 15)],
        17,
        top_mat="ibushi",
        front_mat="kawara",
        top_t=4,
        front_t=2,
        seed=11,
    )
    # 2. Primary monumental Kyoto mountain boulder (clear 3/4 slanted horizontal plateau y=6..21, cliff y=22..42)
    rock_block_34(
        c,
        [(7, 11), (16, 6), (28, 7), (34, 13), (31, 21), (16, 23), (5, 18)],
        20,
        top_mat="stone",
        front_mat="ibushi",
        top_t=4,
        front_t=2,
        seed=23,
    )
    # 3. Stepped front-left & front-right lower garden knee stones
    rock_block_34(
        c,
        [(3, 25), (14, 24), (18, 28), (14, 32), (4, 30)],
        11,
        top_mat="stone",
        front_mat="ibushi",
        top_t=5,
        front_t=3,
        seed=37,
    )
    rock_block_34(
        c,
        [(28, 25), (40, 24), (44, 28), (39, 32), (27, 31)],
        11,
        top_mat="flagstone",
        front_mat="kawara",
        top_t=3,
        front_t=1,
        seed=49,
    )

    # Chiseled granite fissures & quartz veins across front cliff faces
    rock_fissure(c, [(19, 17), (18, 26), (20, 35), (19, 42)], "kawara")
    rock_fissure(c, [(30, 20), (31, 30), (29, 40)], "kawara")
    c.HL(10, 21, 8, "stone", 6)
    c.HL(6, 29, 7, "stone", 5)

    # 4. Velvety interlocking Kyoto emerald moss cushions blanketing 3/4 top plateaus & ledges
    moss_cushion(c, 16, 10, 8, 4, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=5)
    moss_cushion(c, 25, 11, 7, 4, main_mat="foliage", sec_mat="green", top_t=6, mid_t=4, shd_t=1, seed=9)
    moss_cushion(c, 12, 15, 7, 4, main_mat="moss", sec_mat="midori", top_t=5, mid_t=4, shd_t=2, seed=14)
    moss_cushion(c, 22, 16, 7, 4, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=18)
    moss_cushion(c, 34, 14, 6, 3, main_mat="moss", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=21)
    moss_cushion(c, 10, 26, 5, 3, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=27)
    moss_cushion(c, 34, 26, 5, 3, main_mat="moss", sec_mat="midori", top_t=4, mid_t=2, shd_t=1, seed=33)
    moss_cushion(c, 22, 40, 6, 2, main_mat="moss", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=41)

    # Small tucked valley fern & single fallen momiji leaf accent on left moss shoulder
    for dx, dy, t in ((-3, -1, 5), (-2, -2, 5), (2, -1, 4), (3, 0, 3), (0, -2, 6)):
        c.R(38 + dx, 39 + dy, 2, 2, "green", t)
    maple_leaf_cluster(c, 15, 21, variant=1)

    polish_clusters_and_selout(c)
    c.foot_shadow(4, 43, 39, h=2, mat="ink", t=0)
    return c


def build_rock_valley_crag(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-rock-valley-crag (48x32): 3/4 layered slate rock dusted with scarlet autumn maple leaves."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Broad lower 3/4 horizontal slate shelf (y=13..20 top plane, y=21..28 front slate strata)
    rock_block_34(
        c,
        [(3, 16), (16, 13), (35, 14), (45, 17), (41, 21), (22, 22), (5, 20)],
        7,
        top_mat="ibushi",
        front_mat="kawara",
        top_t=5,
        front_t=2,
        seed=61,
    )
    # 2. Upper stepped slate crag terrace on back-left to center (y=3..11 top plane, y=12..18 front step)
    rock_block_34(
        c,
        [(6, 6), (17, 3), (30, 4), (34, 8), (27, 11), (12, 11), (5, 9)],
        7,
        top_mat="stone",
        front_mat="ibushi",
        top_t=5,
        front_t=3,
        seed=73,
    )
    # Step cast shadow crease where upper terrace meets lower shelf
    c.R(8, 17, 24, 2, "kuro", 1)
    c.HL(10, 10, 14, "stone", 6)
    c.HL(18, 21, 15, "ibushi", 6)

    # Slate vertical cleavage cracks
    rock_fissure(c, [(15, 11), (14, 18)], "kuro")
    rock_fissure(c, [(25, 11), (26, 18)], "kawara")
    rock_fissure(c, [(13, 21), (12, 28)], "kuro")
    rock_fissure(c, [(32, 21), (33, 28)], "kawara")

    # Damp emerald moss tucked into slate step corners
    moss_cushion(c, 9, 8, 4, 2, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=81)
    moss_cushion(c, 37, 17, 5, 2, main_mat="moss", sec_mat="midori", top_t=4, mid_t=3, shd_t=1, seed=82)
    moss_cushion(c, 8, 26, 4, 2, main_mat="foliage", sec_mat="moss", top_t=4, mid_t=2, shd_t=1, seed=83)

    # Vivid scarlet, crimson & amber momiji maple leaf drifts dusted across both 3/4 horizontal slate ledges
    for idx, (lx, ly) in enumerate(
        [(15, 5), (21, 6), (26, 8), (7, 16), (14, 18), (24, 16), (30, 18), (38, 20), (20, 26)]
    ):
        maple_leaf_cluster(c, lx, ly, variant=idx)

    polish_clusters_and_selout(c)
    c.foot_shadow(4, 29, 40, h=2, mat="ink", t=0)
    return c


def build_log_shiitake_oak(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-log-shiitake-oak (48x32): 3/4 mossy fallen oak log sprouting plump brown-capped Shiitake mushrooms."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Rear broken branch stub & mossy earth bed anchors
    stamp_pad(c, 32, 6, 5, 5, "wood", 3)
    c.HL(33, 6, 3, "floorwood", 5)
    c.VL(36, 7, 4, "darkwood", 1)

    # 2. Main 3/4 cylindrical fallen oak trunk (slight diagonal 3/4 sweep from left-front (5,19) to right-rear (43,15))
    for x in range(7, 44):
        u = (x - 7) / 36.0
        cy = int(round(19.5 - 3.5 * u))
        r_top = cy - 6
        r_bot = cy + 7
        for y in range(r_top, r_bot + 1):
            ny = (y - cy) / 7.0
            bx, by = x // 3, y // 2
            grain = (h32(bx, by, 107) % 3) - 1
            if ny < -0.45:
                # 3/4 horizontal upper bark plane catching 45-deg top-left sun
                t = 5 if (u < 0.55 and grain >= 0) else 4
                c.P(x, y, "cedar" if grain == 1 else "wood", t)
            elif ny < 0.05:
                t = 4 + (1 if grain == 1 and u < 0.4 else 0)
                c.P(x, y, "wood", max(2, min(6, t)))
            elif ny < 0.52:
                t = 2 + (1 if grain == 1 else 0)
                c.P(x, y, "wood", t)
            else:
                c.P(x, y, "darkwood", 1 if ny < 0.82 else 0)

    # Deep longitudinal oak bark furrows (2-4px stepped ridges)
    for fx, fy, fw in ((14, 17, 6), (23, 16, 7), (33, 15, 6), (18, 21, 8), (30, 19, 8)):
        c.HL(fx, fy, fw, "darkwood", 1)
        c.HL(fx, fy - 1, fw - 1, "cedar", 4)

    # 3. Exposed 3/4 elliptical cut/split heartwood end-face on left-front (x=3..11, y=13..26)
    for y in range(13, 27):
        for x in range(3, 12):
            dx = (x - 7.0) / 4.2
            dy = (y - 19.5) / 6.6
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d > 0.76:
                    c.P(x, y, "darkwood" if dy > 0.2 else "wood", 1 if dy > 0.2 else 3)
                elif 0.34 <= d <= 0.54:
                    c.P(x, y, "cha", 5)
                elif d < 0.14:
                    c.P(x, y, "wood", 2)
                else:
                    c.P(x, y, "floorwood", 5 if dx + dy < 0 else 4)
    c.HL(6, 15, 3, "cream", 5)

    # Tapered weathered broken tail on far right (x=41..45)
    stamp_pad(c, 41, 11, 4, 6, "wood", 2)
    stamp_pad(c, 42, 13, 3, 5, "darkwood", 1)

    # 4. Lush emerald moss blankets draped over the log's 3/4 top spine & damp base
    moss_cushion(c, 16, 13, 5, 3, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=91)
    moss_cushion(c, 29, 11, 6, 3, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=92)
    moss_cushion(c, 22, 25, 5, 2, main_mat="moss", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=93)
    moss_cushion(c, 37, 23, 5, 2, main_mat="moss", sec_mat="foliage", top_t=4, mid_t=2, shd_t=1, seed=94)

    # 5. Plump 3/4 brown-capped Shiitake mushrooms (*donko*) sprouting in staggered tiers along log
    for mx, my, rx, ry, stem in (
        (13, 11, 4, 2, True),
        (21, 13, 4, 2, True),
        (26, 16, 3, 2, True),
        (35, 10, 4, 2, True),
        (39, 14, 3, 2, True),
        (18, 20, 3, 2, False),
    ):
        shiitake_cap_34(c, mx, my, rx, ry, show_stem=stem)

    polish_clusters_and_selout(c)
    c.foot_shadow(4, 27, 24, h=2, mat="ink", t=0)
    c.foot_shadow(26, 25, 18, h=2, mat="ink", t=0)
    return c


def build_stump_ancient_sugi(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-stump-ancient-sugi (48x32): Wide 3/4 flared red-cedar stump with moss rim & young cedar sprout."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Rear root toes & flared red-cedar buttress trunk skirt (warm reddish bark: brick + wood + cedar)
    for y in range(11, 27):
        tf = max(0.0, (y - 11) / 15.0)
        xl = int(round(12 - 7 * (tf ** 1.15)))
        xr = int(round(35 + 7 * (tf ** 1.15)))
        w = max(4, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / float(w - 1)
            rib = ((x + int(round((fx - 0.5) * tf * 6))) // 3) % 4
            if rib == 1 and y >= 15:
                # Deep vertical buttress root hollow
                c.P(x, y, "darkwood", 0 if fx > 0.55 else 1)
            elif fx < 0.24:
                c.P(x, y, "brick" if rib == 0 else "cedar", 5 if fx < 0.12 else 4)
            elif fx < 0.52:
                c.P(x, y, "brick" if rib == 2 else "wood", 4 if rib != 3 else 3)
            elif fx < 0.78:
                c.P(x, y, "wood", 2 if rib != 0 else 3)
            else:
                c.P(x, y, "darkwood", 1 if fx < 0.90 else 0)

    # Distinct 3D front root claws extending onto forest ground (asymmetric Y-depth!)
    for rx0, ry0, rw, mat_hi in ((5, 25, 6, "cedar"), (15, 26, 6, "brick"), (27, 26, 6, "wood"), (37, 24, 6, "wood")):
        stamp_pad(c, rx0, ry0, rw, 3, mat_hi, 4 if rx0 < 24 else 2)
        c.HL(rx0 + 1, ry0 + 2, rw - 2, "darkwood", 1)

    # 2. Broad 3/4 horizontal elliptical cut Sugi top ring-plane (cx=23.5, cy=10.5, rx=12.5, ry=5.5 -> ~38% top!)
    for y in range(4, 17):
        for x in range(10, 38):
            dx = (x - 23.5) / 12.6
            dy = (y - 10.5) / 5.5
            d = dx * dx + dy * dy
            if d <= 1.04:
                if d >= 0.84:
                    # Reddish fibrous cedar outer bark collar
                    c.P(x, y, "brick" if dy < 0.2 else "wood", 4 if dx + dy < 0 else 2)
                elif 0.58 <= d < 0.70 or 0.26 <= d < 0.38:
                    # Warm concentric growth rings
                    c.P(x, y, "cha", 5 if dx < 0.2 else 4)
                elif d < 0.10:
                    # Aged dark heartwood pith & radial check crack
                    c.P(x, y, "wood", 2)
                else:
                    _, ct = tex_cluster(x, y, "floorwood", 5 if dx + dy < 0.1 else 4, s=131, scale=2, amt=0.35)
                    c.P(x, y, "cream" if (ct >= 5 and dx < -0.2 and dy < 0) else "floorwood", min(5, ct))
    # Radial aged heartwood crack on top plane
    c.HL(23, 10, 5, "wood", 2)
    c.HL(14, 15, 16, "cedar", 6)  # crisp 1px sunlit front bevel of cut top plane

    # 3. Velvety moss cushions blanketing rear-left rim & root pockets
    moss_cushion(c, 12, 9, 4, 3, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=141)
    moss_cushion(c, 34, 12, 4, 2, main_mat="moss", sec_mat="midori", top_t=4, mid_t=3, shd_t=1, seed=142)
    moss_cushion(c, 22, 26, 5, 2, main_mat="moss", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=143)

    # 4. Vigorous young Sugi cedar sapling shoot sprouting from right-rear rim (x=31..43, y=1..14)
    c.R(36, 7, 2, 7, "brick", 4)
    c.VL(37, 7, 7, "wood", 2)
    # Tiered emerald & pine-teal young cedar needle pads
    stamp_pad(c, 32, 7, 10, 3, "foliage", 3)
    stamp_pad(c, 33, 6, 7, 2, "green", 4)
    stamp_pad(c, 33, 4, 8, 3, "foliage", 4)
    stamp_pad(c, 34, 3, 5, 2, "green", 5)
    stamp_pad(c, 35, 1, 4, 3, "foliage", 5)
    c.R(35, 1, 2, 2, "green", 5)

    polish_clusters_and_selout(c)
    c.foot_shadow(5, 28, 38, h=2, mat="ink", t=0)
    return c


def build_water_shishiodoshi(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-water-shishiodoshi (48x48): 3/4 stone tsukubai water basin + bamboo spout & shishiodoshi rocker."""
    c = MaterialCanvas(48, 48, ramps)

    # 1. Sunken river-pebble drainage bed (*umi*) & flanking garden companion stones (y=24..43)
    c.poly([(8, 28), (24, 25), (41, 28), (43, 38), (33, 43), (13, 43), (6, 37)], lambda x, y: ("kawara", 1 if (x + y) % 3 else 2))
    for px, py, pw, ph, pm in (
        (8, 33, 6, 4, "ibushi"),
        (35, 34, 7, 5, "stone"),
        (13, 39, 7, 4, "stone"),
        (29, 39, 6, 4, "flagstone"),
    ):
        stamp_pad(c, px, py, pw, ph, pm, 4)
        c.HL(px + 1, py, pw - 2, pm, 5)
        c.HL(px + 1, py + ph - 1, pw - 2, pm, 1)

    # 2. Carved granite Tsukubai water basin boulder (center-right x=15..37, y=18..39 -> clear 3/4 stone rim + front cliff!)
    rock_block_34(
        c,
        [(16, 22), (23, 18), (33, 19), (37, 24), (34, 29), (22, 30), (15, 26)],
        10,
        top_mat="stone",
        front_mat="ibushi",
        top_t=5,
        front_t=2,
        seed=151,
    )
    # Recessed chiseled inner stone basin wall + deep crystal-blue rippling mountain water (`blue` hook!)
    c.poly([(19, 21), (32, 21), (34, 25), (31, 28), (20, 28), (18, 24)], lambda _x, y: ("kawara", 1 if y < 23 else 2))
    c.poly(
        [(19, 22), (32, 22), (33, 25), (30, 28), (21, 28), (18, 25)],
        lambda x, y: ("blue", 2 if y <= 23 else (4 if (x + y) % 4 < 2 else 3)),
    )
    # Concentric blue/glass water ripples around splash zone
    c.HL(21, 24, 9, "blue", 5)
    c.HL(22, 26, 7, "blue", 4)
    c.HL(23, 25, 4, "glass", 6)
    c.R(21, 23, 3, 2, "blue", 5)

    # 3. Tall rear-left Moso bamboo upright water conduit (*kakei*) + horizontal bamboo spout
    # Vertical green bamboo post (x=10..13, y=4..31)
    for y in range(5, 31):
        is_node = y in (10, 17, 24)
        c.P(10, y, "green", 5 if not is_node else 3)
        c.P(11, y, "green", 4 if not is_node else 5)
        c.P(12, y, "foliage", 3 if not is_node else 2)
        c.P(13, y, "foliage", 1)
    c.HL(10, 4, 4, "yellow", 4)  # cut seasoned bamboo top ring
    c.HL(11, 5, 2, "cha", 3)

    # Diagonal/horizontal bamboo spout jutting right from post (x=12..22, y=10..14)
    for dx in range(11):
        sx = 12 + dx
        sy = 10 + dx // 4
        c.P(sx, sy, "green", 5)
        c.P(sx, sy + 1, "green", 3)
        c.P(sx, sy + 2, "foliage", 1)
    # Black palm-twine (*shuro-nawa*) cross-lashing where spout joins upright post
    c.R(11, 10, 3, 3, "kuro", 1)
    c.P(11, 10, "kuro", 3)
    c.R(22, 12, 2, 2, "yellow", 4)  # beveled spout mouth

    # 4. Vertical falling `blue` water stream (y=14..25, >=11px contiguous vertical blue column for water animation!)
    for wy in range(14, 26):
        c.P(22, wy, "blue", 5 if wy % 3 != 0 else 4)
        c.P(23, wy, "blue", 3 if wy % 2 == 0 else 4)
    c.P(22, 15, "glass", 6)
    c.P(22, 20, "glass", 6)
    c.R(21, 24, 4, 2, "white", 6)  # splash foam where water enters shishiodoshi/basin

    # 5. Pivoted green bamboo *Shishiodoshi* rocker tube + twin short bamboo pivot posts (x=15..29, y=16..27)
    # Pivot A-frame upright support (x=16..18, y=17..29)
    c.R(16, 17, 2, 12, "midori", 4)
    c.VL(18, 17, 12, "foliage", 2)
    # Tilted bamboo rocker tube catching water at upper-right open bevel (x=14..23, y=16..22)
    for k in range(10):
        rx = 14 + k
        ry = 20 - k // 3
        c.P(rx, ry, "green", 5)
        c.P(rx, ry + 1, "midori", 4)
        c.P(rx, ry + 2, "foliage", 2)
    c.R(22, 17, 2, 2, "yellow", 5)  # cut bamboo scoop mouth under falling stream
    c.R(16, 19, 3, 2, "kuro", 1)    # pivot axle lashing

    # 6. Velvety garden moss cushions & crimson momiji accent leaf around basin base
    moss_cushion(c, 9, 29, 5, 3, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=161)
    moss_cushion(c, 39, 29, 5, 3, main_mat="foliage", sec_mat="moss", top_t=4, mid_t=3, shd_t=1, seed=162)
    moss_cushion(c, 22, 40, 6, 3, main_mat="moss", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=163)
    maple_leaf_cluster(c, 31, 20, variant=0)

    polish_clusters_and_selout(c, preserve_mats={"blue", "glass", "white"})
    c.foot_shadow(7, 43, 34, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "se-w06-rock-koke-garden": build_rock_koke_garden,
    "se-w06-rock-valley-crag": build_rock_valley_crag,
    "se-w06-log-shiitake-oak": build_log_shiitake_oak,
    "se-w06-stump-ancient-sugi": build_stump_ancient_sugi,
    "se-w06-water-shishiodoshi": build_water_shishiodoshi,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, fn in BUILDERS.items():
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
