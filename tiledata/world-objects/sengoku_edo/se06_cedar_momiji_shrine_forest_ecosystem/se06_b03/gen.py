#!/usr/bin/env python3
"""se06_b03 generator: Sengoku/Edo Temple Ginkgo, Hinoki, Moss Deadwood, Sugi Sapling & Tsubaki (5 sprites).

Sprites:
  - se-w06-tree-temple-ginkgo   (48x64, 3x4 tiles)
  - se-w06-tree-hinoki-cypress  (48x64, 3x4 tiles)
  - se-w06-tree-moss-deadwood   (48x64, 3x4 tiles)
  - se-w06-tree-sugi-sapling    (32x48, 2x3 tiles)
  - se-w06-bush-tsubaki-camellia(32x32, 2x2 tiles)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "se-w06-tree-temple-ginkgo",
    "se-w06-tree-hinoki-cypress",
    "se-w06-tree-moss-deadwood",
    "se-w06-tree-sugi-sapling",
    "se-w06-bush-tsubaki-camellia",
)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky cluster (never 1px speckle)."""
    w, h = max(2, int(w)), max(2, int(h))
    tc = max(0, min(c.ramp_len(mat) - 1, int(t)))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, tc)


def textured_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, h: int = 2) -> None:
    """Grounded 2-tone ink contact shadow (core ink[0] + penumbra ink[1]) keeping flat_rect_ratio tiny."""
    for dy in range(h):
        for dx in range(w):
            px, py = x + dx, y + dy
            if not (0 <= px < c.w and 0 <= py < c.h):
                continue
            if dy == 0 and dx in (0, w - 1):
                continue
            edge_or_band = dx < 2 or dx >= w - 2 or ((dx // 4 + dy) % 3 == 1)
            c.P(px, py, "ink", 1 if edge_or_band else 0)


def thick_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    mat_lit: str,
    mat_mid: str,
    mat_shd: str,
    *,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    horiz: bool = False,
) -> None:
    """Sculpt a curved 3-7px 3D trunk, root, or deadwood snag with 45-deg top-left lighting."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.3), 1)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            for o in range(-half, -half + w):
                px = int(round(cx)) + (0 if horiz else o)
                py = int(round(cy)) + (o if horiz else 0)
                frac = (o + half) / max(1, w - 1)
                if frac <= 0.30:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.66:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def rock_boulder(
    c: MaterialCanvas,
    top_pts: list[tuple[float, float]],
    front_h: int,
    *,
    mat: str = "stone",
    top_t: int = 4,
    front_t: int = 2,
    seed: int = 1,
) -> None:
    """Faceted 3/4 mossy stone block with clear top plane & front face."""
    xs = [int(round(p[0])) for p in top_pts]
    x_min, x_max = min(xs), max(xs)
    w_span = max(1, x_max - x_min)
    tmp = MaterialCanvas(c.w, c.h, {"m": [(40, 40, 50), (80, 80, 90)]})
    tmp.poly(top_pts, lambda x, y: ("m", 1))
    mask: set[tuple[int, int]] = set()
    col_bot: dict[int, int] = {}
    for y in range(c.h):
        for x in range(c.w):
            if tmp.on(x, y):
                mask.add((x, y))
                col_bot[x] = max(y, col_bot.get(x, y))
    for x, yb in sorted(col_bot.items()):
        nx = (x - x_min) / float(w_span)
        fh = max(2, front_h + (((x // 3 + seed) % 2) - 1))
        ft = front_t + (1 if nx < 0.32 else 0 if nx < 0.72 else -1)
        for dy in range(1, fh + 1):
            c.P(x, yb + dy, mat, max(0, ft - (1 if dy in (1, fh) else 0)))
    rmax = c.ramp_len(mat) - 1
    for x, y in mask:
        nx = (x - x_min) / float(w_span)
        if y == col_bot[x] and nx < 0.80:
            t = min(rmax, top_t + 1)
        else:
            _, t = tex_cluster(x, y, mat, top_t, s=seed + 7, scale=3, amt=0.32)
        c.P(x, y, mat, max(1, min(rmax, t)))


def sculpt_lobe_pad(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str,
    sec_mat: str,
    hi_mat: str,
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    flat_bottom: bool = True,
    seed: int = 1,
) -> None:
    """Sculpt a stepped 2-5px foliage pad or shrub cushion with 45-deg top-left lighting."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry, ry + 1):
        ny = row / max(1.0, float(ry))
        if flat_bottom and ny > 0.0:
            profile = math.sqrt(max(0.0, 1.0 - (ny * 0.76) ** 2))
        else:
            profile = math.sqrt(max(0.0, 1.0 - (ny * 0.96) ** 2))
        band = (row + ry) // 2
        jl = ((h32(band, 1, seed) % 3) - 1) * (1 if abs(ny) < 0.82 else 0)
        jr = ((h32(band, 2, seed) % 3) - 1) * (1 if abs(ny) < 0.82 else 0)
        span = int(round(rx * profile))
        if span < 2:
            continue
        for x in range(cx - span + jl, cx + span + jr + 1):
            if row == ry and ((x - cx + seed * 3) // 3) % 2 == 1:
                continue
            mask.add((x, cy + row))

    tabs = [
        (-rx + 1, 0, 3, 2),
        (rx - 2, 1, 3, 2),
        (-rx // 2, -ry, 4, 2),
        (rx // 3, -ry + 1, 3, 2),
        (-rx // 3, ry, 3, 2),
    ]
    for ox, oy, tw, th in tabs:
        jx = (h32(ox, oy, seed + 9) % 3) - 1
        for dy in range(th):
            for dx in range(tw):
                mask.add((cx + ox + jx + dx, cy + oy + dy))

    canopy_set = {"foliage", "teal", "midori", "green", "moss", "yellow", "orange", "aka", "red"}
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in canopy_set:
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 2, y // 2
        cj = ((h32(bx, by, seed + 23) % 3) - 1) * 0.16
        lit = -0.50 * nx - 0.82 * ny + cj
        use_sec = (h32(bx, by, seed + 41) % 3 == 0)
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.48 or lit < -0.42:
            t = min(rmax, shd_t)
        elif lit < -0.06:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    fans = [
        (-rx // 2, -ry // 2, 3, 2, top_t, hi_mat),
        (-2, -ry + 1, 4, 2, top_t, main_mat),
        (1, -ry // 2 + 1, 3, 2, max(mid_t, top_t - 1), main_mat),
        (-rx // 2, 0, 4, 2, max(mid_t, top_t - 1), hi_mat),
        (1, 0, 3, 2, mid_t, sec_mat),
    ]
    for ox, oy, fw, fh, ft, fmat in fans:
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if (fx + dx, fy + dy) in mask:
                    c.P(fx + dx, fy + dy, fmat, tone)


def paint_shelf_fungus(c: MaterialCanvas, cx: int, cy: int, w: int = 6) -> None:
    """Paint a plump 3/4 terraced bracket shelf fungus (sarunokoshikake) on deadwood."""
    hw = max(2, w // 2)
    c.R(cx - hw, cy - 1, w, 2, "orange", 4)
    c.R(cx - hw + 1, cy - 1, max(2, w - 2), 1, "aka", 5)
    c.HL(cx - hw, cy, w, "yellow", 5)        # pale sunlit front pore margin
    c.HL(cx - hw + 1, cy + 1, max(2, w - 1), "red", 1)  # shaded gill underside


def paint_fern_rosette(c: MaterialCanvas, cx: int, cy: int, *, bright: bool = True) -> None:
    """Paint radiating chunky 2-3px emerald fern fronds (zero disconnected 1px pixels)."""
    hi, mid, lo = (5, 4, 2) if bright else (4, 3, 1)
    fronds = [(-5, -3, 4, 2, "green", hi), (2, -3, 4, 2, "green", mid), (-6, 0, 4, 2, "foliage", mid), (2, 0, 4, 2, "foliage", lo + 1)]
    for ox, oy, fw, fh, fmat, ft in fronds:
        stamp_pad(c, cx + ox, cy + oy, fw, fh, fmat, ft)
    stamp_pad(c, cx - 2, cy - 1, 4, 3, "foliage", lo)
    stamp_pad(c, cx - 1, cy - 2, 3, 2, "green", hi)


def finalize_sprite(c: MaterialCanvas, shadow_y_start: int | None = None) -> None:
    """Eliminate 1px isolated speckles, then apply Derek Yu v3.1 45-deg top-left selective outline."""
    for _ in range(3):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] == "ink":
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 2 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    canopy_mats = {"foliage", "teal", "midori", "green", "moss", "yellow", "orange", "aka", "red"}
    y_lim = shadow_y_start if shadow_y_start is not None else c.h
    for y in range(min(c.h, y_lim)):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink":
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or (y + 1 < y_lim and snap[y + 1][x] is None)
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in canopy_mats:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 0 if rt_e else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] == "ink":
                continue
            orth = [
                snap[y + dy][x + dx]
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
            ]
            if len(orth) >= 3 and cur not in orth:
                best = max(set(orth), key=orth.count)
                c.P(x, y, best[0], best[1])


def build_tree_temple_ginkgo(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-tree-temple-ginkgo (48x64): Bright golden-yellow ginkgo shedding fan leaves on mossy stone roots."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Mossy shrine stone curb & golden fallen ginkgo fan-leaf carpet around roots (y=49..59)
    rock_boulder(c, [(6, 51), (18, 50), (20, 54), (14, 58), (5, 55)], 4, mat="stone", top_t=4, front_t=2, seed=7)
    rock_boulder(c, [(29, 52), (41, 51), (43, 55), (37, 58), (28, 56)], 4, mat="stone", top_t=3, front_t=1, seed=13)
    stamp_pad(c, 7, 50, 9, 4, "moss", 4)
    stamp_pad(c, 18, 53, 13, 5, "moss", 3)
    stamp_pad(c, 31, 51, 9, 4, "moss", 3)

    # Shed golden-yellow & amber fan-leaf drifts on mossy stones
    for gx, gy, gw, gmat, gt in (
        (8, 54, 4, "yellow", 5),
        (13, 56, 4, "orange", 4),
        (20, 56, 5, "yellow", 4),
        (27, 57, 4, "orange", 5),
        (34, 54, 4, "yellow", 4),
        (38, 56, 4, "orange", 3),
    ):
        stamp_pad(c, gx, gy, gw, 2, gmat, gt)

    # 2. Furrowed upright Ginkgo trunk & ascending V-forked temple boughs
    thick_limb(c, [(21, 50, 5), (15, 56, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(26, 50, 5), (32, 57, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    thick_limb(c, [(23, 55, 8), (23, 41, 7), (24, 31, 6)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    c.R(23, 40, 2, 13, "wood", 1)
    thick_limb(c, [(22, 36, 5), (13, 27, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(25, 36, 5), (35, 28, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 3. Luminous Upright Flame-Tiered Golden-Yellow Ginkgo Fan Crown (y=3..35, x=3..44)
    sculpt_lobe_pad(c, 13, 28, 10, 5, main_mat="yellow", sec_mat="orange", hi_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=21)
    sculpt_lobe_pad(c, 35, 29, 10, 5, main_mat="orange", sec_mat="yellow", hi_mat="yellow", top_t=4, mid_t=3, shd_t=1, seed=22)
    sculpt_lobe_pad(c, 24, 30, 10, 5, main_mat="yellow", sec_mat="orange", hi_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=23)

    sculpt_lobe_pad(c, 15, 19, 10, 5, main_mat="yellow", sec_mat="orange", hi_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=24)
    sculpt_lobe_pad(c, 33, 20, 10, 5, main_mat="orange", sec_mat="yellow", hi_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=25)
    sculpt_lobe_pad(c, 24, 20, 11, 5, main_mat="yellow", sec_mat="orange", hi_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=26)

    sculpt_lobe_pad(c, 19, 11, 9, 4, main_mat="yellow", sec_mat="orange", hi_mat="yellow", top_t=5, mid_t=5, shd_t=2, seed=27)
    sculpt_lobe_pad(c, 29, 12, 9, 4, main_mat="yellow", sec_mat="orange", hi_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=28)
    sculpt_lobe_pad(c, 24, 6, 8, 3, main_mat="yellow", sec_mat="orange", hi_mat="yellow", top_t=5, mid_t=5, shd_t=3, seed=29)

    finalize_sprite(c, shadow_y_start=60)
    textured_foot_shadow(c, 6, 60, 36, h=2)
    return c


def build_tree_hinoki_cypress(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-tree-hinoki-cypress (48x64): Dense layered dark-jade cypress with warm fibrous bark."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Mossy forest floor & small woodland fern fronds around fibrous Hinoki roots (y=51..59)
    stamp_pad(c, 9, 53, 12, 5, "moss", 4)
    stamp_pad(c, 20, 54, 13, 5, "foliage", 2)
    stamp_pad(c, 29, 53, 10, 5, "moss", 3)
    paint_fern_rosette(c, 12, 55, bright=True)

    # 2. Warm fibrous reddish-tan Hinoki cypress trunk & flared roots (y=36..58)
    thick_limb(c, [(21, 51, 5), (15, 57, 4)], "cedar", "aka", "wood", lit_t=5, mid_t=4, shd_t=1)
    thick_limb(c, [(26, 51, 5), (32, 58, 4)], "aka", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    for y in range(36, 57):
        u = (y - 36) / 20.0
        w = int(round(7 + 3 * u))
        xl = 24 - w // 2
        for dx in range(w):
            fx = dx / max(1, w - 1)
            strip = (dx // 2 + y // 5) % 3
            if fx < 0.30:
                c.P(xl + dx, y, "cedar" if strip != 1 else "aka", 5 if fx < 0.16 else 4)
            elif fx < 0.65:
                c.P(xl + dx, y, "aka" if strip == 0 else "wood", 4 if strip == 0 else 3)
            else:
                c.P(xl + dx, y, "darkwood" if fx > 0.84 else "wood", 1)

    # 3. Dense Imbricated Dark-Jade Hinoki Cypress Tiers (5 closely stacked scale-fan tiers, y=3..44)
    # Tier 5 (broad dense lower skirt, y=34..44, x=4..43)
    sculpt_lobe_pad(c, 14, 38, 10, 5, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=0, seed=31)
    sculpt_lobe_pad(c, 34, 39, 10, 5, main_mat="teal", sec_mat="foliage", hi_mat="midori", top_t=4, mid_t=2, shd_t=0, seed=32)
    sculpt_lobe_pad(c, 24, 40, 11, 5, main_mat="foliage", sec_mat="teal", hi_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=33)

    # Tier 4 (y=26..36, x=6..41)
    sculpt_lobe_pad(c, 16, 30, 10, 5, main_mat="foliage", sec_mat="teal", hi_mat="green", top_t=5, mid_t=3, shd_t=1, seed=34)
    sculpt_lobe_pad(c, 32, 31, 10, 5, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=4, mid_t=2, shd_t=0, seed=35)
    sculpt_lobe_pad(c, 24, 31, 10, 5, main_mat="foliage", sec_mat="midori", hi_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=36)

    # Tier 3 (y=18..27, x=9..38)
    sculpt_lobe_pad(c, 18, 22, 9, 4, main_mat="foliage", sec_mat="midori", hi_mat="green", top_t=6, mid_t=4, shd_t=1, seed=37)
    sculpt_lobe_pad(c, 30, 23, 9, 4, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=38)

    # Tier 2 (y=11..19, x=12..35)
    sculpt_lobe_pad(c, 24, 15, 10, 4, main_mat="foliage", sec_mat="midori", hi_mat="green", top_t=6, mid_t=4, shd_t=1, seed=39)

    # Tier 1 (dense pointed dark-jade Hinoki spire, y=3..12)
    sculpt_lobe_pad(c, 24, 9, 7, 3, main_mat="foliage", sec_mat="green", hi_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=40)
    stamp_pad(c, 22, 4, 4, 3, "foliage", 6)
    stamp_pad(c, 24, 5, 3, 3, "teal", 3)

    finalize_sprite(c, shadow_y_start=60)
    textured_foot_shadow(c, 9, 60, 30, h=2)
    return c


def build_tree_moss_deadwood(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-tree-moss-deadwood (48x64): Gnarled mossy dead cedar trunk colonized by ferns & shelf fungi."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Mossy forest mound & decaying root bed (x=6..42, y=49..59)
    rock_boulder(c, [(30, 50), (41, 49), (43, 54), (37, 57), (29, 55)], 4, mat="stone", top_t=4, front_t=2, seed=19)
    stamp_pad(c, 7, 52, 14, 6, "moss", 4)
    stamp_pad(c, 19, 53, 14, 6, "foliage", 2)
    stamp_pad(c, 31, 50, 10, 4, "moss", 4)

    # 2. Gnarled Weathered Dead Cedar Trunk, Shattered Snag Spire & Crooked Dead Stub Limbs
    # Flared deadwood buttress roots
    thick_limb(c, [(19, 47, 6), (12, 54, 5), (8, 58, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(24, 49, 5), (22, 58, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(28, 47, 6), (35, 55, 5), (39, 58, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0)

    # Gnarled leaning main deadwood trunk column (y=12..53) with bleached silver-tan sapwood on sunlit left
    thick_limb(
        c,
        [(24, 52, 12), (22, 39, 11), (24, 25, 9), (21, 13, 6), (19, 7, 3)],
        "straw",
        "cedar",
        "wood",
        lit_t=5,
        mid_t=3,
        shd_t=1,
    )
    # Secondary jagged broken snag splinter on right of crown (y=10..24)
    thick_limb(c, [(26, 24, 5), (29, 15, 4), (31, 10, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)

    # Two crooked dead stub limbs jutting left & right
    thick_limb(c, [(20, 27, 5), (11, 22, 4), (6, 23, 3)], "straw", "cedar", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(27, 31, 5), (36, 27, 4), (42, 29, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0, horiz=True)

    # Deep dark hollow heartwood cavity & vertical weathered bark fissures
    c.R(22, 30, 5, 16, "darkwood", 0)
    c.R(21, 32, 2, 12, "wood", 1)
    c.R(27, 26, 2, 22, "darkwood", 1)

    # 3. Thick Velvety Moss Cushions colonizing crown, limb crotches, and root shoulders
    sculpt_lobe_pad(c, 14, 21, 6, 3, main_mat="moss", sec_mat="foliage", hi_mat="green", top_t=5, mid_t=4, shd_t=1, seed=51)
    sculpt_lobe_pad(c, 23, 18, 5, 3, main_mat="moss", sec_mat="foliage", hi_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=52)
    sculpt_lobe_pad(c, 34, 26, 6, 3, main_mat="moss", sec_mat="foliage", hi_mat="moss", top_t=4, mid_t=3, shd_t=1, seed=53)
    sculpt_lobe_pad(c, 15, 50, 7, 4, main_mat="moss", sec_mat="green", hi_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=54)

    # 4. Lush Mountain Fern Rosettes sprouting from trunk crotch & mossy root hollows
    paint_fern_rosette(c, 22, 28, bright=True)
    paint_fern_rosette(c, 12, 54, bright=True)
    paint_fern_rosette(c, 35, 54, bright=False)

    # 5. 4 Plump 3/4 Terraced Shelf Fungi (Sarunokoshikake) stair-stepping up the trunk
    paint_shelf_fungus(c, 17, 34, w=6)
    paint_shelf_fungus(c, 29, 38, w=7)
    paint_shelf_fungus(c, 18, 43, w=7)
    paint_shelf_fungus(c, 28, 46, w=6)

    finalize_sprite(c, shadow_y_start=60)
    textured_foot_shadow(c, 7, 60, 35, h=2)
    return c


def build_tree_sugi_sapling(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-tree-sugi-sapling (32x48): Compact 3/4 young cedar sapling nestled in low bamboo grass."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Rear low Sasa bamboo grass blades & small mossy forest stone (y=31..43, x=2..29)
    rock_boulder(c, [(20, 36), (28, 35), (29, 39), (24, 42), (19, 40)], 3, mat="stone", top_t=4, front_t=2, seed=23)
    sculpt_lobe_pad(c, 9, 37, 7, 4, main_mat="green", sec_mat="foliage", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=61)
    sculpt_lobe_pad(c, 22, 39, 7, 4, main_mat="foliage", sec_mat="green", hi_mat="moss", top_t=4, mid_t=3, shd_t=1, seed=62)

    # Broad-leaf Sasa bamboo grass blades radiating around the sapling base
    sasa_blades = [
        (3, 35, 5, 2, "midori", 6),
        (5, 38, 5, 2, "green", 5),
        (8, 40, 5, 2, "foliage", 4),
        (19, 40, 5, 2, "green", 4),
        (23, 37, 5, 2, "midori", 5),
        (13, 41, 6, 3, "moss", 3),
    ]
    for bx, by, bw, bh, bmat, bt in sasa_blades:
        stamp_pad(c, bx, by, bw, bh, bmat, bt)

    # 2. Slender reddish-cedar young Sugi stem (x=14..18, y=24..42)
    thick_limb(c, [(16, 42, 4), (16, 24, 3)], "cedar", "aka", "wood", lit_t=5, mid_t=4, shd_t=1)
    c.R(15, 40, 4, 3, "wood", 2)

    # 3. Compact 3-Tier Young Sugi Sapling Conical Needle Whorls (y=4..32, x=4..27)
    sculpt_lobe_pad(c, 16, 27, 10, 4, main_mat="foliage", sec_mat="teal", hi_mat="green", top_t=5, mid_t=3, shd_t=1, seed=63)
    sculpt_lobe_pad(c, 16, 19, 8, 4, main_mat="foliage", sec_mat="green", hi_mat="midori", top_t=6, mid_t=4, shd_t=1, seed=64)
    sculpt_lobe_pad(c, 16, 11, 6, 4, main_mat="foliage", sec_mat="green", hi_mat="midori", top_t=6, mid_t=4, shd_t=1, seed=65)
    stamp_pad(c, 14, 5, 4, 3, "green", 5)
    stamp_pad(c, 16, 6, 3, 3, "foliage", 3)

    finalize_sprite(c, shadow_y_start=44)
    textured_foot_shadow(c, 4, 44, 24, h=2)
    return c


def build_bush_tsubaki_camellia(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-bush-tsubaki-camellia (32x32): Glossy dark-green camellia bush + crimson blossoms & yellow stamens."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Woody base stems, mossy soil & 1 fallen whole crimson Tsubaki bloom at front-left base
    stamp_pad(c, 5, 24, 22, 4, "moss", 3)
    c.R(13, 23, 6, 4, "darkwood", 1)
    c.R(14, 23, 2, 4, "wood", 3)

    # 2. Plump Rounded-Tiered Glossy Dark-Green Camellia Leaf Cushion (x=2..29, y=4..25)
    sculpt_lobe_pad(c, 10, 17, 8, 6, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=0, flat_bottom=False, seed=71)
    sculpt_lobe_pad(c, 22, 18, 8, 6, main_mat="teal", sec_mat="foliage", hi_mat="midori", top_t=4, mid_t=2, shd_t=0, flat_bottom=False, seed=72)
    sculpt_lobe_pad(c, 16, 19, 9, 5, main_mat="foliage", sec_mat="teal", hi_mat="green", top_t=5, mid_t=3, shd_t=1, flat_bottom=False, seed=73)
    sculpt_lobe_pad(c, 12, 10, 8, 5, main_mat="foliage", sec_mat="green", hi_mat="midori", top_t=6, mid_t=4, shd_t=1, flat_bottom=False, seed=74)
    sculpt_lobe_pad(c, 20, 11, 8, 5, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, flat_bottom=False, seed=75)

    # Waxy broadleaf specular sheen accents
    for lx, ly, lt in ((6, 12, 6), (15, 6, 6), (13, 15, 5), (22, 13, 5)):
        stamp_pad(c, lx, ly, 3, 2, "midori", lt)

    # 3. 5 Plump Crimson-Red Tsubaki Rosette Blossoms on Bush + 1 Fallen Whole Blossom at Base
    # Each bloom has cupped crimson petals (red/maple) + crisp 2x2 golden-yellow stamen center!
    blooms = [
        (7, 8, True),
        (17, 7, True),
        (5, 16, True),
        (14, 15, True),
        (22, 16, False),
    ]
    for bx, by, bright in blooms:
        stamp_pad(c, bx, by, 5, 4, "red", 4 if bright else 3)
        c.R(bx, by, 3, 2, "red", 5 if bright else 4)
        c.R(bx + 2, by + 2, 3, 2, "maple", 2 if bright else 1)
        # Golden-yellow central Tsubaki stamen crown (2x2 so never 1px speckle!)
        c.R(bx + 1, by + 1, 2, 2, "yellow", 5 if bright else 4)
        c.P(bx + 2, by + 2, "orange", 4)

    # Fallen whole crimson camellia flower on mossy ground at front-left (x=5..9, y=25..27)
    stamp_pad(c, 5, 25, 4, 3, "red", 4)
    c.R(6, 25, 2, 2, "yellow", 4)

    finalize_sprite(c, shadow_y_start=28)
    textured_foot_shadow(c, 5, 28, 22, h=2)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    allowed = load_palette(PALETTE_PATH)
    builders = {
        "se-w06-tree-temple-ginkgo": build_tree_temple_ginkgo,
        "se-w06-tree-hinoki-cypress": build_tree_hinoki_cypress,
        "se-w06-tree-moss-deadwood": build_tree_moss_deadwood,
        "se-w06-tree-sugi-sapling": build_tree_sugi_sapling,
        "se-w06-bush-tsubaki-camellia": build_bush_tsubaki_camellia,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True, check_craft=True)
        assert rep.ok, f"{sprite_id} verify failed: {rep.errors}"
        assert rep.dark_outline_ratio == 0.0, f"{sprite_id} dk={rep.dark_outline_ratio}"
        assert rep.flat_rect_ratio <= 0.05, f"{sprite_id} fl={rep.flat_rect_ratio}"
        assert rep.unique_colors >= 10, f"{sprite_id} colors={rep.unique_colors}"
        assert rep.oklab_dl_span >= 45.0, f"{sprite_id} dL={rep.oklab_dl_span}"
        print(
            f"Generated {out_path.name:36s} ({canvas.w}x{canvas.h}) "
            f"colors={rep.unique_colors} dL={rep.oklab_dl_span:.1f} dk={rep.dark_outline_ratio:.2f} fl={rep.flat_rect_ratio:.2f}"
        )


if __name__ == "__main__":
    main()
