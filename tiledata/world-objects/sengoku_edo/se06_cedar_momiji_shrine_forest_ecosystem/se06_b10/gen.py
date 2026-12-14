#!/usr/bin/env python3
"""SE06 se06_b10 generator — 8 Distinct Non-Mirrored Sibling Variants (`-v2`/`-v3`) with exact `basePng` 16x16 cell-mask clearing.

Items:
  1. se-w06-rock-koke-garden-v2    (48x48, 3x3, B) -> base: se06_b05/pieces/se-w06-rock-koke-garden.png
  2. se-w06-rock-koke-garden-v3    (48x48, 3x3, B) -> base: se06_b05/pieces/se-w06-rock-koke-garden.png
  3. se-w06-log-shiitake-oak-v2    (48x32, 3x2, B) -> base: se06_b05/pieces/se-w06-log-shiitake-oak.png
  4. se-w06-log-shiitake-oak-v3    (48x32, 3x2, B) -> base: se06_b05/pieces/se-w06-log-shiitake-oak.png
  5. se-w06-flora-momiji-carpet-v2 (32x32, 2x2, C, decal) -> base: se06_b08/pieces/se-w06-flora-momiji-carpet.png
  6. se-w06-flora-momiji-carpet-v3 (32x32, 2x2, C, decal) -> base: se06_b08/pieces/se-w06-flora-momiji-carpet.png
  7. se-w06-water-sakura-puddle-v2 (32x32, 2x2, C, decal) -> base: se06_b08/pieces/se-w06-water-sakura-puddle.png
  8. se-w06-water-sakura-puddle-v3 (32x32, 2x2, C, decal) -> base: se06_b08/pieces/se-w06-water-sakura-puddle.png
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

SE06_DIR = REPO_ROOT / "tiledata/world-objects/sengoku_edo/se06_cedar_momiji_shrine_forest_ecosystem"
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TILE = 16


def enforce_base_cell_mask(c: MaterialCanvas, base_png: Path) -> None:
    """Clear any 16x16 cell that is empty in `basePng` and assert occupied 16x16 cell masks match 100%."""
    if not base_png.is_file():
        raise FileNotFoundError(f"Missing basePng required for variant cell-mask enforcement: {base_png}")
    base_arr = np.asarray(Image.open(base_png).convert("RGBA"))
    bh, bw, _ = base_arr.shape
    if (bw, bh) != (c.w, c.h):
        raise ValueError(f"Dimension mismatch against {base_png.name}: variant={c.w}x{c.h} base={bw}x{bh}")

    th, tw = bh // TILE, bw // TILE
    for ry in range(th):
        for rx in range(tw):
            base_has_px = bool(base_arr[ry * TILE : (ry + 1) * TILE, rx * TILE : (rx + 1) * TILE, 3].max() > 0)
            if not base_has_px:
                c.R(rx * TILE, ry * TILE, TILE, TILE, None)
            else:
                var_has_px = any(
                    c.on(x, y)
                    for y in range(ry * TILE, (ry + 1) * TILE)
                    for x in range(rx * TILE, (rx + 1) * TILE)
                )
                if not var_has_px:
                    raise AssertionError(f"Variant left occupied base cell ({rx},{ry}) empty vs {base_png.name}")


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky cluster pad (zero 1px confetti)."""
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
    """Sculpt a chiseled 3/4 boulder block with clear horizontal top plateau, sunlit bevel, and striated cliff face."""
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
            strata = (h32((x + seed) // 3, py // 2, seed + 17) % 3) - 1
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
            _, ct = tex_cluster(x, y, top_mat, top_t, s=seed + 23, scale=2, amt=0.45)
            t = ct - (1 if nx > 0.72 else 0) + (1 if nx < 0.24 and y < col_bot[x] else 0)
        c.P(x, y, top_mat, max(1, min(nt, t)))


def rock_fissure(c: MaterialCanvas, pts: list[tuple[int, int]], mat: str = "kawara") -> None:
    """Carve a 2px dark rock cleft with 1px sunlit catch-edge."""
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
    """Sculpt a velvety 3/4 Kyoto moss cushion dome out of stepped 2-4px clusters."""
    mask: set[tuple[int, int]] = set()
    for dy in range(-ry, ry + 1):
        ny = dy / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.85))))
        if span >= 1:
            jl = h32(dy + ry, 1, seed) % 2
            jr = h32(dy + ry, 2, seed) % 2
            for x in range(cx - span + jl, cx + span - jr + 1):
                mask.add((x, cy + dy))
    for ox in range(-rx + 1, rx - 1, 3):
        for dx in range(2):
            mask.add((cx + ox + dx, cy + ry))

    nm, ns = c.ramp_len(main_mat) - 1, c.ramp_len(sec_mat) - 1
    for x, y in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = (x + seed) // 2, (y + seed) // 2
        use_sec = h32(bx, by, seed + 19) % 3 == 0
        mat = sec_mat if use_sec else main_mat
        rmax = ns if use_sec else nm
        lit = -0.55 * nx - 0.78 * ny + ((h32(bx, by, seed + 7) % 3) - 1) * 0.16
        if (x, y + 1) not in mask and ny > 0.25:
            t = min(rmax, shd_t)
        elif lit > 0.36:
            t = min(rmax, top_t)
        elif lit > 0.04:
            t = min(rmax, max(shd_t + 1, top_t - 1))
        elif lit > -0.32:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, shd_t)
        c.P(x, y, mat, max(0, t))


def shiitake_cap_34(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, show_stem: bool = True) -> None:
    """Sculpt a plump 3/4 brown-capped Shiitake mushroom with cream *donko* cracks & pale gill rim."""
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
    if rx >= 3:
        c.HL(cx - 1, cy - 1, 2, "cream", 5)
        c.P(cx + 1, cy, "cha", 6)


def draw_star_momiji(c: MaterialCanvas, cx: int, cy: int, *, hue: str = "red", hi_hue: str = "orange", shd_hue: str = "maple") -> None:
    """Sculpt a 3/4 star-lobed Japanese momiji maple leaf (~7x5 px, stepped 2-3px clusters)."""
    c.R(cx - 2, cy - 2, 2, 2, hi_hue, 5)
    c.R(cx + 1, cy - 2, 2, 2, hue, 4)
    c.R(cx - 3, cy - 1, 3, 2, hi_hue, 4)
    c.R(cx, cy - 1, 3, 2, hue, 4)
    c.R(cx + 2, cy, 2, 2, hue, 3)
    c.R(cx - 2, cy + 1, 4, 2, hue, 3)
    c.HL(cx - 1, cy + 2, 4, shd_hue, 1)


def draw_sakura_petal_raft(c: MaterialCanvas, x: int, y: int, *, large: bool = True) -> None:
    """Paint a 3/4 floating cluster of pale-pink & white cherry petals (*hanaikada*)."""
    if large:
        stamp_pad(c, x, y, 5, 3, "pink", 4)
        c.R(x, y, 2, 2, "pink", 5)
        c.R(x + 2, y, 2, 2, "white", 6)
        c.HL(x + 1, y + 2, 3, "pink", 3)
    else:
        c.R(x, y, 3, 2, "pink", 5)
        c.P(x, y, "white", 6)
        c.P(x + 2, y + 1, "pink", 3)


def stepped_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int) -> None:
    """Grounded 2px opaque contact shadow broken into 2 ink tones so fl stays <= 0.03."""
    c.foot_shadow(x, y, w, h=2, mat="ink", t=0)
    for py in (y, y + 1):
        for px in range(x, x + w):
            if c.get(px, py) == ("ink", 0) and ((px - x) < 5 or (px - x) >= w - 5 or ((px - x) // 5) % 3 == 1):
                c.P(px, py, "ink", 1)


def polish_clusters(c: MaterialCanvas, *, decal: bool = False, preserve_mats: set[str] | None = None) -> None:
    """Absorb isolated 1px speckles and apply directional top-left sel-out on non-decal props."""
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

    if decal:
        return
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


# ---------------------------------------------------------------------------
# 1 & 2: se-w06-rock-koke-garden-v2 / -v3 (48x48)
# ---------------------------------------------------------------------------
def build_rock_koke_garden_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Twin-peaked Kyoto garden boulder with elevated right-center crag & broad left mossy terrace."""
    c = MaterialCanvas(48, 48, ramps)

    # Tall right-center crag peak + lower broad sunlit left-front terrace (distinct silhouette from base!)
    rock_block_34(
        c,
        [(18, 8), (29, 5), (41, 9), (43, 17), (33, 21), (19, 19)],
        22,
        top_mat="stone",
        front_mat="ibushi",
        top_t=4,
        front_t=2,
        seed=211,
    )
    rock_block_34(
        c,
        [(4, 15), (14, 12), (26, 14), (27, 22), (17, 25), (4, 22)],
        18,
        top_mat="stone",
        front_mat="ibushi",
        top_t=5,
        front_t=3,
        seed=223,
    )
    rock_block_34(
        c,
        [(14, 28), (28, 27), (38, 29), (36, 34), (20, 35), (12, 32)],
        8,
        top_mat="flagstone",
        front_mat="kawara",
        top_t=4,
        front_t=2,
        seed=237,
    )

    rock_fissure(c, [(25, 18), (24, 27), (26, 40)], "kawara")
    rock_fissure(c, [(13, 23), (12, 34), (14, 41)], "kawara")
    c.HL(8, 23, 9, "stone", 6)

    # Cascading moss mantle flowing from upper-right peak down onto left terrace
    moss_cushion(c, 27, 9, 7, 4, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=241)
    moss_cushion(c, 35, 13, 6, 3, main_mat="foliage", sec_mat="moss", top_t=4, mid_t=3, shd_t=1, seed=242)
    moss_cushion(c, 15, 15, 8, 4, main_mat="foliage", sec_mat="green", top_t=6, mid_t=4, shd_t=1, seed=243)
    moss_cushion(c, 9, 19, 6, 3, main_mat="moss", sec_mat="midori", top_t=5, mid_t=4, shd_t=2, seed=244)
    moss_cushion(c, 22, 30, 7, 3, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=245)
    moss_cushion(c, 38, 38, 5, 2, main_mat="foliage", sec_mat="moss", top_t=4, mid_t=2, shd_t=1, seed=246)

    # Small sasa bamboo-grass tuft at front-left toe
    for ox, oy, gt in ((0, 0, 5), (-2, 1, 5), (2, 1, 4), (0, 2, 3)):
        c.R(8 + ox, 38 + oy, 3, 2, "green", gt)

    polish_clusters(c)
    stepped_foot_shadow(c, 4, 43, 39)
    return c


def build_rock_koke_garden_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Broad low-slung tiered tortoise-stone (*kame-ishi*) garden boulder with 3 terraced aprons."""
    c = MaterialCanvas(48, 48, ramps)

    # Wide flat-topped tortoise carapace boulder + 3 staggered lower garden stone aprons
    rock_block_34(
        c,
        [(8, 9), (22, 6), (37, 8), (42, 15), (36, 21), (18, 22), (6, 16)],
        17,
        top_mat="stone",
        front_mat="ibushi",
        top_t=5,
        front_t=2,
        seed=311,
    )
    rock_block_34(
        c,
        [(3, 22), (12, 20), (16, 25), (12, 29), (3, 27)],
        13,
        top_mat="stone",
        front_mat="ibushi",
        top_t=5,
        front_t=3,
        seed=322,
    )
    rock_block_34(
        c,
        [(15, 26), (31, 25), (34, 30), (28, 34), (14, 32)],
        10,
        top_mat="stone",
        front_mat="kawara",
        top_t=4,
        front_t=2,
        seed=333,
    )
    rock_block_34(
        c,
        [(32, 22), (43, 21), (45, 26), (40, 30), (31, 28)],
        12,
        top_mat="ibushi",
        front_mat="kawara",
        top_t=4,
        front_t=1,
        seed=344,
    )

    rock_fissure(c, [(16, 20), (15, 31), (17, 41)], "kawara")
    rock_fissure(c, [(31, 19), (32, 30), (30, 41)], "kawara")
    c.HL(18, 20, 12, "stone", 6)

    # Thick jade-emerald moss dome blanket across central table & flanking ledges + 2 scarlet momiji accents
    moss_cushion(c, 16, 11, 8, 4, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=351)
    moss_cushion(c, 27, 12, 8, 4, main_mat="moss", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=352)
    moss_cushion(c, 22, 16, 7, 3, main_mat="moss", sec_mat="midori", top_t=5, mid_t=4, shd_t=2, seed=353)
    moss_cushion(c, 8, 23, 5, 3, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=354)
    moss_cushion(c, 24, 28, 6, 3, main_mat="moss", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=355)
    moss_cushion(c, 38, 24, 5, 2, main_mat="moss", sec_mat="foliage", top_t=4, mid_t=2, shd_t=1, seed=356)

    stamp_pad(c, 11, 15, 4, 2, "red", 4)
    c.P(11, 15, "orange", 5)
    stamp_pad(c, 30, 39, 4, 2, "maple", 4)
    c.P(30, 39, "orange", 4)

    polish_clusters(c)
    stepped_foot_shadow(c, 4, 43, 40)
    return c


# ---------------------------------------------------------------------------
# 3 & 4: se-w06-log-shiitake-oak-v2 / -v3 (48x32)
# ---------------------------------------------------------------------------
def build_log_shiitake_oak_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Angled fallen oak log sloping down toward right-front cut ring-face + upward left limb stub."""
    c = MaterialCanvas(48, 32, ramps)

    # Upward forked limb stub on left-rear (x=9..15, y=4..14)
    for y in range(5, 14):
        c.P(10, y, "cedar", 5)
        c.P(11, y, "wood", 4)
        c.P(12, y, "wood", 3)
        c.P(13, y, "darkwood", 1)
    c.HL(10, 4, 4, "floorwood", 5)

    # Main 3/4 cylindrical oak log sloping from left-rear (5,15) down to right-front (40,19) — non-mirrored top-left lit!
    for x in range(5, 41):
        u = (x - 5) / 35.0
        cy = int(round(15.5 + 3.8 * u))
        for y in range(cy - 6, cy + 7):
            ny = (y - cy) / 6.5
            grain = (h32(x // 3, y // 2, 407) % 3) - 1
            if ny < -0.42:
                c.P(x, y, "cedar" if grain == 1 else "wood", 5 if (u < 0.65 and grain >= 0) else 4)
            elif ny < 0.08:
                c.P(x, y, "wood", max(2, min(5, 4 + grain)))
            elif ny < 0.54:
                c.P(x, y, "wood", 2 + (1 if grain == 1 else 0))
            else:
                c.P(x, y, "darkwood", 1 if ny < 0.84 else 0)

    for fx, fy, fw in ((9, 14, 7), (19, 16, 7), (29, 18, 7), (15, 19, 8)):
        c.HL(fx, fy, fw, "darkwood", 1)
        c.HL(fx, fy - 1, fw - 1, "cedar", 4)

    # Weathered root/butt flare on far left (x=3..7, y=10..21)
    stamp_pad(c, 3, 10, 4, 11, "wood", 4)
    c.VL(3, 11, 8, "cedar", 5)

    # Exposed 3/4 elliptical heartwood cut end-face on right-front (x=37..44, y=13..25)
    for y in range(13, 26):
        for x in range(37, 45):
            dx = (x - 40.5) / 3.8
            dy = (y - 19.2) / 6.2
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d > 0.76:
                    c.P(x, y, "darkwood", 1 if dy > 0 else 2)
                elif 0.34 <= d <= 0.54:
                    c.P(x, y, "cha", 4)
                else:
                    c.P(x, y, "floorwood", 5 if dx + dy < 0 else 3)
    c.HL(39, 15, 3, "cream", 5)

    # Lush emerald moss saddle & base tufts
    moss_cushion(c, 22, 12, 7, 3, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=4, shd_t=1, seed=411)
    moss_cushion(c, 8, 21, 5, 2, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=412)
    moss_cushion(c, 32, 24, 5, 2, main_mat="moss", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=413)

    # 7 plump *donko* Shiitake mushrooms clustered asymmetrically
    for mx, my, rx, ry, st in (
        (15, 10, 4, 2, True),
        (19, 14, 3, 2, True),
        (28, 12, 4, 2, True),
        (33, 14, 4, 2, True),
        (25, 18, 3, 2, False),
        (35, 19, 3, 2, False),
    ):
        shiitake_cap_34(c, mx, my, rx, ry, show_stem=st)

    polish_clusters(c)
    stepped_foot_shadow(c, 4, 23, 18)
    stepped_foot_shadow(c, 20, 26, 24)
    return c


def build_log_shiitake_oak_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Forked Y-branched mossy oak nurse-log with split bark trough & two dense Shiitake bouquets."""
    c = MaterialCanvas(48, 32, ramps)

    # Rear-right secondary Y-fork branch angling toward (43,9)
    for k in range(16):
        bx = 27 + k
        by = 14 - k // 3
        c.P(bx, by - 2, "cedar", 4)
        c.R(bx, by - 1, 1, 3, "wood", 3)
        c.P(bx, by + 2, "darkwood", 1)
    c.R(42, 8, 3, 4, "floorwood", 4)

    # Primary heavy horizontal nurse-log trunk across y=13..25 with central mossy split trough
    for x in range(6, 42):
        cy = 19 - (1 if 16 <= x <= 28 else 0)
        for y in range(cy - 6, cy + 7):
            ny = (y - cy) / 6.5
            grain = (h32(x // 2, y // 2, 509) % 3) - 1
            if -0.20 <= ny <= 0.12 and 16 <= x <= 29:
                # Recessed split bark trough cradling damp moss & mushrooms
                c.P(x, y, "darkwood" if (x // 3) % 2 == 0 else "wood", 1)
            elif ny < -0.40:
                c.P(x, y, "cedar" if grain >= 0 else "wood", 5 if x < 26 else 4)
            elif ny < 0.15:
                c.P(x, y, "wood", max(2, 3 + grain))
            elif ny < 0.55:
                c.P(x, y, "wood" if grain >= 0 else "darkwood", 2 if grain <= 0 else 3)
            else:
                c.P(x, y, "darkwood", 1 if grain >= 0 else 0)

    # Left-front weathered split heartwood ring face + short forward root spur at (28,25)
    for y in range(13, 26):
        for x in range(3, 10):
            dx = (x - 6.2) / 3.4
            dy = (y - 19.2) / 6.0
            d = dx * dx + dy * dy
            if d <= 1.05:
                c.P(x, y, "wood" if d > 0.76 else ("cha" if 0.35 <= d <= 0.55 else "floorwood"), 2 if d > 0.76 else 5)
    c.HL(5, 15, 2, "cream", 5)

    stamp_pad(c, 25, 23, 7, 4, "wood", 3)
    c.HL(26, 23, 5, "cedar", 4)

    # Thick moss cushions inside split trough, left shoulder & right fork crotch
    moss_cushion(c, 22, 16, 6, 3, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=4, shd_t=1, seed=511)
    moss_cushion(c, 12, 13, 5, 3, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=512)
    moss_cushion(c, 34, 13, 5, 3, main_mat="moss", sec_mat="midori", top_t=4, mid_t=3, shd_t=1, seed=513)
    moss_cushion(c, 15, 25, 5, 2, main_mat="moss", sec_mat="foliage", top_t=4, mid_t=2, shd_t=1, seed=514)

    # Two lush bouquets of plump brown-capped Shiitake mushrooms
    for mx, my, rx, ry, st in (
        (10, 11, 4, 2, True),
        (15, 15, 4, 2, True),
        (13, 19, 3, 2, False),
        (27, 11, 4, 2, True),
        (32, 15, 4, 2, True),
        (37, 17, 3, 2, True),
    ):
        shiitake_cap_34(c, mx, my, rx, ry, show_stem=st)

    polish_clusters(c)
    stepped_foot_shadow(c, 4, 26, 39)
    return c


# ---------------------------------------------------------------------------
# 5 & 6: se-w06-flora-momiji-carpet-v2 / -v3 (32x32, decal=True)
# ---------------------------------------------------------------------------
def build_flora_momiji_carpet_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Diagonal S-curve wind-eddied autumn maple leaf drift + corner clusters (decal=True)."""
    c = MaterialCanvas(32, 32, ramps)

    for bx, by, bw, bh, bmat, bt in (
        (18, 4, 10, 7, "moss", 2),
        (11, 10, 12, 8, "maple", 1),
        (4, 18, 12, 9, "maple", 1),
        (4, 5, 8, 6, "maple", 1),
        (19, 21, 9, 6, "moss", 2),
    ):
        for dy in range(bh):
            for dx in range(bw):
                if bw >= 4 and bh >= 3 and dy in (0, bh - 1) and dx in (0, bw - 1):
                    continue
                _, ct = tex_cluster(bx + dx, by + dy, bmat, bt, s=601, scale=2, amt=0.45)
                c.P(bx + dx, by + dy, bmat, max(1, ct))

    stamp_pad(c, 21, 5, 4, 3, "moss", 4)
    c.R(22, 5, 2, 2, "foliage", 5)
    stamp_pad(c, 5, 23, 4, 3, "foliage", 4)
    stamp_pad(c, 22, 23, 4, 3, "moss", 4)

    for lx, ly, hm, him, sm in (
        (7, 7, "orange", "yellow", "maple"),
        (23, 7, "red", "orange", "maple"),
        (18, 11, "maple", "red", "maple"),
        (13, 14, "red", "aka", "maple"),
        (22, 15, "orange", "yellow", "red"),
        (9, 19, "aka", "orange", "maple"),
        (14, 21, "red", "orange", "maple"),
        (7, 24, "maple", "red", "maple"),
        (23, 24, "red", "orange", "maple"),
    ):
        draw_star_momiji(c, lx, ly, hue=hm, hi_hue=him, shd_hue=sm)

    c.R(6, 6, 2, 2, "yellow", 5)
    c.R(21, 14, 2, 2, "yellow", 5)
    c.R(13, 20, 2, 2, "orange", 5)

    polish_clusters(c, decal=True, preserve_mats={"yellow"})
    return c


def build_flora_momiji_carpet_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Crescent woodland hollow ring of scarlet, vermilion & golden momiji leaves (decal=True)."""
    c = MaterialCanvas(32, 32, ramps)

    for bx, by, bw, bh, bmat, bt in (
        (6, 4, 12, 7, "maple", 1),
        (18, 6, 10, 8, "moss", 2),
        (3, 13, 9, 9, "moss", 2),
        (19, 17, 10, 9, "maple", 1),
        (8, 22, 12, 7, "maple", 1),
    ):
        for dy in range(bh):
            for dx in range(bw):
                if bw >= 4 and bh >= 3 and dy in (0, bh - 1) and dx in (0, bw - 1):
                    continue
                _, ct = tex_cluster(bx + dx, by + dy, bmat, bt, s=619, scale=2, amt=0.45)
                c.P(bx + dx, by + dy, bmat, max(1, ct))

    stamp_pad(c, 4, 15, 4, 3, "moss", 5)
    c.R(5, 15, 2, 2, "green", 5)
    stamp_pad(c, 21, 8, 4, 3, "foliage", 4)

    for lx, ly, hm, him, sm in (
        (10, 6, "red", "orange", "maple"),
        (16, 7, "aka", "yellow", "maple"),
        (23, 11, "maple", "red", "maple"),
        (7, 12, "orange", "yellow", "red"),
        (7, 19, "red", "orange", "maple"),
        (24, 19, "aka", "orange", "maple"),
        (11, 24, "maple", "red", "maple"),
        (17, 24, "orange", "yellow", "maple"),
        (22, 23, "red", "aka", "maple"),
    ):
        draw_star_momiji(c, lx, ly, hue=hm, hi_hue=him, shd_hue=sm)

    c.R(15, 6, 2, 2, "yellow", 5)
    c.R(16, 23, 2, 2, "yellow", 5)

    polish_clusters(c, decal=True, preserve_mats={"yellow"})
    return c


# ---------------------------------------------------------------------------
# 7 & 8: se-w06-water-sakura-puddle-v2 / -v3 (32x32, decal=True)
# ---------------------------------------------------------------------------
def build_water_sakura_puddle_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Twin connected figure-8 blue rain puddles with drifting pink sakura petal rafts (decal=True)."""
    c = MaterialCanvas(32, 32, ramps)

    # Upper-right puddle lobe connected by narrow water neck to lower-left puddle lobe + corner puddles
    lobe_a = [(13, 5), (22, 3), (28, 7), (27, 13), (20, 16), (13, 13)]
    lobe_b = [(4, 16), (12, 13), (19, 17), (18, 24), (11, 28), (4, 24)]
    for pts in (lobe_a, lobe_b):
        c.poly(pts, lambda _x, y: ("ibushi", 1 if y % 4 == 0 else 2))

    c.poly(
        [(14, 6), (22, 4), (27, 7), (26, 12), (20, 15), (14, 12)],
        lambda x, y: ("blue", 2 if y <= 6 else (4 if (x // 3 + y // 2) % 2 == 0 else 3)),
    )
    c.poly(
        [(5, 17), (12, 14), (18, 17), (17, 23), (11, 27), (5, 23)],
        lambda x, y: ("blue", 2 if y <= 16 else (4 if (x // 2 + y // 3) % 2 == 0 else 3)),
    )
    # Sky reflection glints (`blue` 5 + `glass` 6)
    stamp_pad(c, 17, 8, 6, 3, "blue", 5)
    c.HL(18, 9, 3, "glass", 6)
    stamp_pad(c, 8, 19, 6, 3, "blue", 5)
    c.HL(9, 20, 4, "glass", 6)

    # Small upper-left & lower-right moss + splash droplets so all 4 quadrants stay occupied cleanly
    stamp_pad(c, 5, 7, 5, 4, "moss", 4)
    c.R(6, 7, 2, 2, "foliage", 5)
    draw_sakura_petal_raft(c, 7, 9, large=False)

    c.poly([(21, 22), (27, 21), (29, 25), (25, 28), (20, 26)], lambda _x, _y: ("ibushi", 2))
    c.poly([(22, 22), (26, 22), (28, 25), (25, 27), (21, 25)], lambda x, _y: ("blue", 4 if x < 25 else 3))
    draw_sakura_petal_raft(c, 23, 24, large=False)

    # Floating *hanaikada* cherry petal rafts across both figure-8 pools
    draw_sakura_petal_raft(c, 19, 5, large=True)
    draw_sakura_petal_raft(c, 22, 11, large=False)
    draw_sakura_petal_raft(c, 13, 14, large=True)
    draw_sakura_petal_raft(c, 6, 17, large=False)
    draw_sakura_petal_raft(c, 10, 22, large=True)

    polish_clusters(c, decal=True, preserve_mats={"white", "pink", "blue", "glass"})
    return c


def build_water_sakura_puddle_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Crescent kidney-shaped blue rain puddle curving upper-left to lower-right + sakura swirl (decal=True)."""
    c = MaterialCanvas(32, 32, ramps)

    # Sweeping crescent rain puddle curving from upper-left (4,6) through center-right (26,16) to lower-right (22,27)
    outer_cres = [(4, 8), (11, 4), (21, 6), (28, 13), (28, 22), (22, 28), (15, 26), (16, 18), (11, 14), (4, 13)]
    inner_cres = [(5, 9), (11, 5), (20, 7), (27, 13), (27, 21), (22, 27), (16, 25), (17, 18), (11, 13), (5, 12)]
    c.poly(outer_cres, lambda _x, y: ("ibushi", 1 if y < 10 else 2))
    c.poly(
        inner_cres,
        lambda x, y: (
            "blue",
            1 if y <= 6 else (2 if x >= 25 else (4 if ((x // 3 + y // 2) % 2 == 0) else 3)),
        ),
    )
    stamp_pad(c, 9, 8, 6, 3, "blue", 5)
    c.HL(10, 9, 4, "glass", 6)
    stamp_pad(c, 19, 16, 6, 4, "blue", 5)
    c.HL(20, 18, 4, "teal", 4)
    c.HL(21, 17, 3, "glass", 6)

    # Companion puddle & mossy stone pocket tucked inside the lower-left crescent bay
    c.poly([(4, 20), (11, 19), (13, 23), (10, 27), (4, 25)], lambda _x, _y: ("ibushi", 2))
    c.poly([(5, 21), (10, 20), (12, 23), (10, 26), (5, 24)], lambda x, _y: ("blue", 4 if x < 9 else 3))
    c.HL(6, 22, 3, "blue", 5)
    stamp_pad(c, 11, 16, 5, 3, "moss", 4)
    c.R(12, 16, 2, 2, "foliage", 5)
    stamp_pad(c, 23, 5, 4, 3, "moss", 3)

    # Pink & white cherry blossom petal rafts following the crescent current
    draw_sakura_petal_raft(c, 7, 7, large=False)
    draw_sakura_petal_raft(c, 15, 7, large=True)
    draw_sakura_petal_raft(c, 21, 12, large=True)
    draw_sakura_petal_raft(c, 20, 21, large=True)
    draw_sakura_petal_raft(c, 7, 23, large=False)

    polish_clusters(c, decal=True, preserve_mats={"white", "pink", "blue", "glass"})
    return c


VARIANTS: list[tuple[str, str, object]] = [
    ("se-w06-rock-koke-garden-v2", "se06_b05/pieces/se-w06-rock-koke-garden.png", build_rock_koke_garden_v2),
    ("se-w06-rock-koke-garden-v3", "se06_b05/pieces/se-w06-rock-koke-garden.png", build_rock_koke_garden_v3),
    ("se-w06-log-shiitake-oak-v2", "se06_b05/pieces/se-w06-log-shiitake-oak.png", build_log_shiitake_oak_v2),
    ("se-w06-log-shiitake-oak-v3", "se06_b05/pieces/se-w06-log-shiitake-oak.png", build_log_shiitake_oak_v3),
    ("se-w06-flora-momiji-carpet-v2", "se06_b08/pieces/se-w06-flora-momiji-carpet.png", build_flora_momiji_carpet_v2),
    ("se-w06-flora-momiji-carpet-v3", "se06_b08/pieces/se-w06-flora-momiji-carpet.png", build_flora_momiji_carpet_v3),
    ("se-w06-water-sakura-puddle-v2", "se06_b08/pieces/se-w06-water-sakura-puddle.png", build_water_sakura_puddle_v2),
    ("se-w06-water-sakura-puddle-v3", "se06_b08/pieces/se-w06-water-sakura-puddle.png", build_water_sakura_puddle_v3),
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, base_rel, fn in VARIANTS:
        canvas = fn(ramps)
        enforce_base_cell_mask(canvas, SE06_DIR / base_rel)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h}) [mask={base_rel}]")


if __name__ == "__main__":
    main()
