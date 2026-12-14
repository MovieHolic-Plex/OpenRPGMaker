#!/usr/bin/env python3
"""fm05_b01 generator: Orchard & Brook Elders, Trio Grove, Blossom Trellis Arch, Red Apple Tree."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "fm-w05-elder-brook-oak",
    "fm-w05-elder-honey-apple",
    "fm-w05-grove-orchard-trio",
    "fm-w05-arch-blossom-trellis",
    "fm-w05-tree-red-apple",
)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-6px chunky leaf, petal, or stone cluster (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def thick_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    mat_lit: str = "cedar",
    mat_mid: str = "wood",
    mat_shd: str = "darkwood",
    *,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    horiz: bool = False,
) -> None:
    """Sculpt a curved 3-7px 3D trunk, root, or bough with 45-deg top-left lighting."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.2), 1)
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
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def sculpt_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    accent_mat: str | None = "lawn",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt one distinct 3D Keyaki leaf/blossom-tuft lobe with serrated shelves & 45-deg top-left light."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry + 1, ry):
        ny = row / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.90))))
        if span < 2:
            continue
        band = (row + ry) // 2
        jl = (h32(band, 1, seed) % 3) - 1
        jr = (h32(band, 2, seed) % 3) - 1
        for x in range(cx - span + jl, cx + span + jr + 1):
            mask.add((x, cy + row))

    n_tabs = max(7, (rx + ry) // 2 + 2)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.07
        tx = int(round(cx + math.cos(ang) * (rx - 0.4)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.4)))
        tw, th = 3 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                mask.add((tx - tw // 2 + dx, ty - th // 2 + dy))

    cast_mats = {"foliage", "green", "moss", "lawn", "teal", "pink", "cream"}
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in cast_mats:
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.14
        lit = -0.54 * nx - 0.80 * ny + cj
        use_sec = h32(bx, by, seed + 31) % 3 == 0
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.52 or lit < -0.44:
            t = min(rmax, shd_t)
        elif lit < -0.08:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    fan_offsets = [
        (-rx // 2, -ry // 2, 4, 2, top_t, main_mat),
        (-2, -ry + 2, 4, 2, top_t, sec_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), accent_mat or main_mat),
        (-rx // 2 + 1, 0, 4, 3, min(n_main - 1, mid_t + 1), main_mat),
        (1, 1, 4, 2, mid_t, sec_mat),
    ]
    for ox, oy, fw, fh, ft, fmat in fan_offsets:
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if (dx in (0, fw - 1) and dy == fh - 1) or (fx + dx, fy + dy) not in mask:
                    continue
                c.P(fx + dx, fy + dy, fmat, tone)
        for dx in range(1, fw - 1):
            if (fx + dx, fy + fh) in mask:
                c.P(fx + dx, fy + fh, sec_mat, max(0, min(n_sec - 1, shd_t)))


def paint_trunk_column(c: MaterialCanvas, x_center: int, y_top: int, y_bot: int, w_top: int, w_bot: int, seed: int = 7) -> None:
    """Sculpt a textured 3/4 bark trunk column with top-left cedar warmth and darkwood grooves."""
    span_y = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        u = (y - y_top) / span_y
        flare = u * u
        w = max(3, int(round(w_top + (w_bot - w_top) * flare)))
        xl = x_center - w // 2
        xr = xl + w - 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = h32(x // 2, y // 4, seed) % 3
            if fx < 0.26:
                c.P(x, y, "cedar" if plate != 2 else "wood", 5 if fx < 0.14 else 4)
            elif fx < 0.56:
                c.P(x, y, "wood", 4 if plate == 0 else 3)
            elif fx < 0.80:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood" if fx > 0.88 else "wood", 1)


def stamp_apple(c: MaterialCanvas, x: int, y: int, *, gold: bool = False) -> None:
    """Stamp a chunky 3x3 shaded glossy apple (zero 1px single-tone confetti)."""
    # Dark foliage socket behind top-right/bottom so fruit sits INSIDE the canopy
    c.R(x + 1, y + 3, 2, 1, "foliage", 0)
    if gold:
        c.R(x, y, 3, 3, "yellow", 3)
        c.R(x, y, 2, 1, "yellow", 5)
        c.R(x + 1, y + 2, 2, 1, "orange", 2)
    else:
        c.R(x, y, 3, 3, "red", 3)
        c.R(x, y, 2, 1, "red", 5)
        c.R(x + 1, y + 2, 2, 1, "red", 1)


def stamp_pear(c: MaterialCanvas, x: int, y: int) -> None:
    """Stamp a chunky 3x4 bell-shaped golden honey-pear cluster."""
    c.R(x + 1, y, 2, 1, "yellow", 4)
    c.R(x, y + 1, 3, 2, "yellow", 4)
    c.R(x, y + 1, 2, 1, "yellow", 5)
    c.R(x + 1, y + 2, 2, 2, "orange", 3)
    c.R(x, y + 3, 2, 1, "yellow", 3)


def stamp_blossom_cluster(c: MaterialCanvas, x: int, y: int, *, bright: bool = True) -> None:
    """Stamp a stepped 4x3 pink-and-cream orchard blossom tuft."""
    c.R(x, y + 1, 4, 2, "pink", 4 if bright else 3)
    c.R(x + 1, y, 2, 2, "cream", 6 if bright else 5)
    c.R(x + 2, y + 2, 2, 1, "pink", 2)


def stamp_stone_34(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, mossy: bool = True, seed: int = 3) -> None:
    """Sculpt a smooth 3/4 river cobble with sunlit top plane and shaded wet front."""
    top_h = max(2, (h * 3) // 5)
    for dy in range(h):
        for dx in range(w):
            if w >= 5 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            _, ct = tex_cluster(x + dx, y + dy, "stone", 4 if dy < top_h else 2, s=seed, scale=2, amt=0.30)
            if dy == top_h - 1 and 0 < dx < w - 1:
                ct = 5
            elif dy >= h - 1 or dx == w - 1:
                ct = 1
            c.P(x + dx, y + dy, "stone", max(0, min(6, ct)))
    if mossy and w >= 5:
        stamp_pad(c, x + 1, y, max(2, w // 2), 2, "moss", 4)


def cleanup_confetti_and_selout(c: MaterialCanvas) -> None:
    """Merge isolated 1px interior speckles, then apply 45-deg top-left Derek Yu v3.1 sel-out."""
    for _ in range(2):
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
                    best = max(sorted(set(orth)), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    foliage_mats = {"foliage", "green", "moss", "lawn", "pink", "cream"}
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink":
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in foliage_mats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, max(tone, 2))


def build_elder_brook_oak(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-elder-brook-oak (80x80): Grand 3/4 meadow oak overarching a bubbling blue farm brook."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Rear shaded bough lobes & wide spreading oak limbs
    sculpt_tuft_lobe(c, 18, 33, 13, 8, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=11)
    sculpt_tuft_lobe(c, 61, 34, 13, 8, main_mat="foliage", sec_mat="green", top_t=3, mid_t=1, shd_t=0, seed=12)
    thick_limb(c, [(34, 42, 7), (22, 34, 5), (12, 30, 4)], lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(43, 42, 7), (56, 35, 5), (67, 31, 4)], lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # 2. Bubbling 3/4 Blue Farm Brook Basin at root hollow (animation hook: rich blue water pixels!)
    # Organic curved mossy/grassy brook banks (no straight rectangular outer bank corners!)
    sculpt_tuft_lobe(c, 19, 66, 11, 7, main_mat="moss", sec_mat="green", top_t=4, mid_t=2, shd_t=1, seed=13)
    sculpt_tuft_lobe(c, 60, 66, 11, 7, main_mat="moss", sec_mat="foliage", top_t=3, mid_t=2, shd_t=1, seed=14)
    sculpt_tuft_lobe(c, 39, 67, 17, 8, main_mat="moss", sec_mat="green", top_t=3, mid_t=2, shd_t=1, seed=15)
    for y in range(60, 76):
        ny = (y - 67.5) / 8.5
        curve = int(round(4.0 * math.sqrt(max(0.0, 1.0 - ny * ny))))
        xl = 16 - curve + int(round(2 * math.sin((y - 60) * 0.35)))
        xr = 64 + curve - int(round(2 * math.cos((y - 60) * 0.32)))
        for x in range(xl, xr + 1):
            dist_edge = min(x - xl, xr - x, y - 60, 75 - y)
            wave = h32(x // 3, y // 2, 91) % 4
            if dist_edge <= 1:
                c.P(x, y, "teal" if (x + y) % 3 == 0 else "blue", 1 if y < 64 else 2)
            elif dist_edge <= 3:
                c.P(x, y, "blue", 3 if wave != 0 else 2)
            else:
                c.P(x, y, "blue", 4 if wave < 2 else 3)

    # Sparkling foam crests & bubbling brook ripples (chunky 2-4px horizontal water bars)
    for rx, ry, rw in ((23, 64, 5), (35, 67, 6), (48, 65, 5), (29, 71, 6), (44, 72, 5), (56, 69, 4)):
        c.R(rx, ry, rw, 2, "blue", 5)
        c.R(rx + 1, ry, max(2, rw - 2), 1, "coolwhite", 5)
    for tx, ty in ((18, 68), (39, 63), (53, 71)):
        c.R(tx, ty, 4, 2, "teal", 4)

    # Smooth mossy brook stones & bank pebbles framing the stream
    stamp_stone_34(c, 8, 61, 9, 6, mossy=True, seed=14)
    stamp_stone_34(c, 14, 70, 8, 6, mossy=True, seed=15)
    stamp_stone_34(c, 61, 60, 9, 6, mossy=True, seed=16)
    stamp_stone_34(c, 58, 70, 10, 6, mossy=True, seed=17)
    stamp_stone_34(c, 37, 72, 7, 5, mossy=False, seed=18)

    # 3. Massive ancient oak trunk & overarching root bridge spanning the bubbling brook!
    paint_trunk_column(c, 38, 37, 61, 14, 20, seed=23)
    c.R(36, 48, 3, 11, "darkwood", 1)
    c.R(42, 45, 2, 13, "darkwood", 0)
    c.R(32, 58, 13, 5, "darkwood", 0)  # Deep shaded root-arch cave right above brook water!

    # Sweeping 3D root buttresses stepping across & framing the blue stream
    thick_limb(c, [(31, 52, 6), (22, 59, 5), (15, 65, 5), (12, 69, 4)], lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 55, 5), (30, 63, 4), (27, 71, 4)], lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(43, 55, 5), (48, 63, 4), (51, 71, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(46, 52, 6), (55, 59, 5), (63, 65, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)

    # Lush moss cushions & bright meadow wildflowers (yellow buttercups & pink clover) on banks
    stamp_pad(c, 29, 49, 6, 4, "moss", 4)
    stamp_pad(c, 18, 56, 6, 3, "green", 4)
    stamp_pad(c, 54, 57, 6, 3, "green", 3)
    for fx, fy, fmat in ((11, 58, "yellow"), (20, 73, "pink"), (64, 58, "yellow"), (54, 73, "pink"), (25, 58, "cream")):
        c.R(fx, fy, 3, 2, fmat, 5)
        c.R(fx + 1, fy + 1, 2, 1, fmat, 3)

    # 4. Grand multi-tiered sunlit Keyaki oak canopy (10 distinct sculpted leaf shelves!)
    sculpt_tuft_lobe(c, 14, 28, 11, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=31)
    sculpt_tuft_lobe(c, 65, 29, 11, 7, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=0, seed=32)
    sculpt_tuft_lobe(c, 33, 33, 13, 7, main_mat="foliage", sec_mat="lawn", accent_mat="green", top_t=5, mid_t=3, shd_t=1, seed=33)
    sculpt_tuft_lobe(c, 48, 33, 12, 7, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=34)

    sculpt_tuft_lobe(c, 19, 19, 13, 8, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=35)
    sculpt_tuft_lobe(c, 60, 20, 13, 8, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=36)
    sculpt_tuft_lobe(c, 39, 21, 15, 8, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=37)

    sculpt_tuft_lobe(c, 26, 11, 12, 7, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=38)
    sculpt_tuft_lobe(c, 52, 12, 12, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=39)
    sculpt_tuft_lobe(c, 38, 8, 12, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=40)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(11, 76, 58, h=2, mat="ink", t=0)
    return c


def build_elder_honey_apple(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-elder-honey-apple (80x64): Massive heirloom apple tree + golden beehive + orbiting bees."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Rear shaded orchard canopy & sturdy right hive-bearing bough
    sculpt_tuft_lobe(c, 18, 25, 12, 7, main_mat="foliage", sec_mat="green", top_t=3, mid_t=2, shd_t=0, seed=51)
    sculpt_tuft_lobe(c, 60, 24, 12, 7, main_mat="foliage", sec_mat="green", top_t=3, mid_t=1, shd_t=0, seed=52)
    thick_limb(c, [(34, 34, 6), (20, 28, 5), (11, 26, 4)], lit_t=5, mid_t=3, shd_t=1, horiz=True)
    # Prominent exposed right bough holding the golden beehive!
    thick_limb(c, [(42, 34, 6), (54, 31, 5), (65, 31, 4)], lit_t=5, mid_t=3, shd_t=1, horiz=True)

    # 2. Sturdy heirloom apple trunk, root grass collar & fallen ripe apples
    paint_trunk_column(c, 37, 30, 56, 13, 18, seed=55)
    c.R(36, 40, 2, 13, "darkwood", 1)
    thick_limb(c, [(32, 47, 5), (24, 54, 5), (18, 58, 4)], lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(37, 49, 5), (36, 58, 5)], lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(42, 47, 5), (49, 54, 5), (54, 58, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    stamp_pad(c, 16, 56, 12, 4, "green", 3)
    stamp_pad(c, 45, 56, 13, 4, "foliage", 3)
    stamp_pad(c, 31, 44, 5, 3, "moss", 4)

    # 3. Multi-lobed heirloom emerald canopy (y=3..35)
    sculpt_tuft_lobe(c, 13, 22, 11, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=61)
    sculpt_tuft_lobe(c, 65, 21, 11, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=1, seed=62)
    sculpt_tuft_lobe(c, 29, 26, 12, 7, main_mat="foliage", sec_mat="lawn", accent_mat="green", top_t=5, mid_t=3, shd_t=1, seed=63)
    sculpt_tuft_lobe(c, 47, 25, 11, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=64)

    sculpt_tuft_lobe(c, 20, 14, 13, 7, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=65)
    sculpt_tuft_lobe(c, 56, 14, 12, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=66)
    sculpt_tuft_lobe(c, 38, 16, 14, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=67)

    sculpt_tuft_lobe(c, 28, 8, 11, 5, main_mat="green", sec_mat="foliage", top_t=5, mid_t=4, shd_t=2, seed=68)
    sculpt_tuft_lobe(c, 46, 8, 11, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=69)

    # 4. Hanging Ribbed Golden Beehive (x=54..66, y=33..49 — bright yellow animation hook!)
    c.R(59, 31, 3, 3, "straw", 3)  # Rope attachment around right bough
    hive_tiers = [
        (56, 34, 9, 3, 5, 4),
        (54, 37, 13, 3, 5, 3),
        (53, 40, 15, 4, 4, 3),
        (54, 44, 13, 3, 4, 2),
        (56, 47, 9, 3, 3, 2),
    ]
    for hx, hy, hw, hh, lit_y, mid_y in hive_tiers:
        c.R(hx, hy, hw, hh, "yellow", mid_y)
        c.R(hx, hy, max(3, hw // 2), max(1, hh - 1), "yellow", lit_y)
        c.R(hx + hw - 3, hy + 1, 3, max(1, hh - 1), "orange", 2)
        c.HL(hx + 1, hy + hh - 1, hw - 2, "orange", 1)  # Ribbed straw-comb shadow crease
    # Hive dark entrance hole + gleaming golden honey lip
    c.R(58, 41, 4, 3, "darkwood", 0)
    c.HL(58, 44, 4, "yellow", 5)

    cleanup_confetti_and_selout(c)

    # 5. Chunky 3x3 glossy red apples across canopy + fallen apples + 3 orbiting golden bees!
    apple_coords = [
        (9, 20), (16, 13), (22, 23), (26, 9), (33, 16), (30, 26),
        (40, 9), (44, 19), (39, 25), (51, 12), (55, 21), (63, 16),
        (69, 21), (15, 25), (49, 25),
    ]
    for idx, (ax, ay) in enumerate(apple_coords):
        stamp_apple(c, ax, ay, gold=(idx == 6))
    # Fallen apples on root grass
    stamp_apple(c, 21, 56)
    stamp_apple(c, 48, 56, gold=True)

    # Orbiting chunky bees (2x2 golden body + 2x1 coolwhite wing + 2x1 dark stripe — zero 1px noise!)
    for bx, by in ((48, 37), (69, 36), (68, 46)):
        c.R(bx, by + 1, 3, 2, "yellow", 5)
        c.R(bx + 1, by, 2, 1, "coolwhite", 5)
        c.R(bx + 2, by + 1, 2, 2, "darkwood", 1)

    c.foot_shadow(16, 59, 43, h=2, mat="ink", t=0)
    return c


def build_grove_orchard_trio(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-grove-orchard-trio (80x64): Overlapping trio of apple (left), golden pear (back), blossom peach (right)."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Back-center Golden Pear Tree (trunk grounded at y=53, taller spring-green crown y=3..33)
    paint_trunk_column(c, 39, 29, 53, 7, 10, seed=71)
    thick_limb(c, [(36, 48, 4), (31, 53, 3)], lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(41, 48, 4), (46, 53, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    sculpt_tuft_lobe(c, 31, 22, 10, 7, main_mat="green", sec_mat="moss", accent_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=72)
    sculpt_tuft_lobe(c, 47, 22, 10, 7, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=1, seed=73)
    sculpt_tuft_lobe(c, 39, 14, 12, 7, main_mat="green", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=74)
    sculpt_tuft_lobe(c, 39, 7, 9, 5, main_mat="green", sec_mat="moss", top_t=5, mid_t=4, shd_t=2, seed=75)

    # 2. Front-left Red Apple Tree (trunk grounded at y=58, deep emerald crown x=3..36, y=13..41)
    paint_trunk_column(c, 20, 36, 58, 8, 12, seed=81)
    thick_limb(c, [(17, 51, 4), (11, 58, 4)], lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(23, 51, 4), (29, 58, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    stamp_pad(c, 9, 56, 22, 4, "foliage", 3)
    sculpt_tuft_lobe(c, 11, 31, 9, 6, main_mat="foliage", sec_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=82)
    sculpt_tuft_lobe(c, 28, 32, 9, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=0, seed=83)
    sculpt_tuft_lobe(c, 15, 22, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=84)
    sculpt_tuft_lobe(c, 26, 23, 9, 6, main_mat="foliage", sec_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=85)
    sculpt_tuft_lobe(c, 20, 16, 9, 5, main_mat="foliage", sec_mat="green", top_t=6, mid_t=4, shd_t=2, seed=86)

    # 3. Front-right Blossom Peach Tree (warm cedar trunk at y=58, pink-and-cream crown x=43..76, y=12..40)
    paint_trunk_column(c, 59, 35, 58, 8, 12, seed=91)
    thick_limb(c, [(56, 51, 4), (50, 58, 4)], "cedar", "cedar", "wood", lit_t=5, mid_t=4, shd_t=2)
    thick_limb(c, [(62, 51, 4), (68, 58, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    stamp_pad(c, 49, 56, 21, 4, "green", 3)
    # Peeking spring-green leaves beneath pink blossoms
    sculpt_tuft_lobe(c, 51, 32, 8, 5, main_mat="green", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=92)
    sculpt_tuft_lobe(c, 68, 32, 8, 5, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=1, seed=93)
    sculpt_tuft_lobe(c, 50, 28, 9, 6, main_mat="pink", sec_mat="cream", accent_mat="pink", top_t=5, mid_t=4, shd_t=1, seed=94)
    sculpt_tuft_lobe(c, 68, 29, 9, 6, main_mat="pink", sec_mat="pink", accent_mat="cream", top_t=5, mid_t=3, shd_t=1, seed=95)
    sculpt_tuft_lobe(c, 54, 20, 10, 6, main_mat="pink", sec_mat="cream", top_t=5, mid_t=4, shd_t=2, seed=96)
    sculpt_tuft_lobe(c, 65, 21, 9, 6, main_mat="pink", sec_mat="cream", top_t=5, mid_t=3, shd_t=1, seed=97)
    sculpt_tuft_lobe(c, 59, 15, 9, 5, main_mat="cream", sec_mat="pink", top_t=6, mid_t=4, shd_t=2, seed=98)

    cleanup_confetti_and_selout(c)

    # Stamp species fruits & petals so all three trees read unmistakably at 1x!
    for px, py in ((35, 8), (42, 12), (32, 18), (45, 19), (38, 21)):
        stamp_pear(c, px, py)
    for ax, ay in ((8, 28), (14, 19), (22, 16), (20, 26), (29, 28), (13, 32)):
        stamp_apple(c, ax, ay)
    for bx, by in ((52, 17), (60, 13), (66, 20), (50, 26), (63, 27)):
        stamp_blossom_cluster(c, bx, by, bright=True)
    # Fallen apple & pink petals on meadow grass
    stamp_apple(c, 13, 56)
    c.R(52, 57, 4, 2, "pink", 4)
    c.R(64, 57, 4, 2, "cream", 5)

    c.foot_shadow(31, 54, 17, h=2, mat="ink", t=0)
    c.foot_shadow(9, 59, 23, h=2, mat="ink", t=0)
    c.foot_shadow(49, 59, 22, h=2, mat="ink", t=0)
    return c


def build_arch_blossom_trellis(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-arch-blossom-trellis (80x64): Walkable 3/4 timber & blossom archway with open 2-tile walkway."""
    c = MaterialCanvas(80, 64, ramps)

    # Keep center 2-tile walkway (x=24..55, y=26..63) 100% open & walkable!
    # 1. Left & Right Stone Plinth Footings + Double 3/4 Timber Trellis Pillars
    for side_x in (6, 58):
        # Mossy stone plinth blocks (front & rear post footings)
        c.box3(side_x + 1, 50, 14, 4, 6, "stone", tt=4, ft=2, seed=side_x)
        stamp_pad(c, side_x, 56, 16, 4, "green", 3)
        # Rear trellis post (y=22..51) + Front trellis post (y=24..54) + 3 horizontal lattice rungs
        c.box3(side_x + 2, 22, 4, 2, 29, "wood", tt=4, ft=2, grain=False)
        c.box3(side_x + 10, 24, 4, 2, 30, "cedar", tt=5, ft=3, grain=False)
        for ry in (30, 38, 46):
            c.R(side_x + 5, ry, 6, 3, "cedar", 4)
            c.HL(side_x + 5, ry + 2, 6, "wood", 1)

    # 2. Living gnarled apple-tree trunks & climbing vines twisting around both trellis pillars
    thick_limb(c, [(10, 56, 5), (13, 45, 4), (16, 34, 4), (20, 23, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(69, 56, 5), (66, 45, 4), (63, 34, 4), (59, 23, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    # Climbing leafy vine cushions on pillars (staying strictly outside x=24..55!)
    for vx, vy, vmat in ((8, 42, "foliage"), (14, 34, "green"), (62, 36, "foliage"), (66, 44, "green")):
        stamp_pad(c, vx, vy, 6, 4, vmat, 4)
        c.HL(vx + 1, vy + 3, 4, "foliage", 1)

    # 3. Overhead Arched 3/4 Timber Pergola Beam & Rafters (y=12..25 across full span)
    # Diagonal knee braces at upper corners (above y=26 or outside x=24..55)
    thick_limb(c, [(19, 28, 3), (24, 23, 3), (30, 20, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(60, 28, 3), (55, 23, 3), (49, 20, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    # Main arched 3/4 crossbeam & projecting rafter tails
    c.box3(4, 17, 72, 3, 4, "cedar", tt=5, ft=3, seed=105)
    for rx in range(10, 72, 10):
        c.box3(rx, 15, 4, 4, 4, "wood", tt=5, ft=2, grain=False)

    # 4. Lush Pink-and-White Apple Blossom & Emerald Leaf Canopy blanketing the overhead arch (y=3..24)
    for lx, ly, rx, ry, m1, m2, sd in (
        (13, 19, 9, 5, "foliage", "green", 111),
        (66, 19, 9, 5, "foliage", "green", 112),
        (28, 17, 10, 5, "green", "foliage", 113),
        (51, 17, 10, 5, "foliage", "green", 114),
        (16, 14, 10, 6, "pink", "cream", 115),
        (63, 15, 10, 6, "pink", "pink", 116),
        (29, 12, 11, 6, "pink", "cream", 117),
        (50, 12, 11, 6, "pink", "cream", 118),
        (40, 10, 12, 6, "cream", "pink", 119),
    ):
        sculpt_tuft_lobe(c, lx, ly, rx, ry, main_mat=m1, sec_mat=m2, top_t=5, mid_t=3, shd_t=1, seed=sd)

    # Ensure the central 2-tile walkway portal (x=24..55, y=25..63) is 100% open & crisp!
    c.R(24, 25, 32, 39, None)

    cleanup_confetti_and_selout(c)

    # Extra chunky blossom clusters & fallen petals around left/right pillar bases
    for bx, by in ((12, 11), (24, 9), (37, 7), (49, 9), (62, 12), (10, 38), (64, 39)):
        stamp_blossom_cluster(c, bx, by, bright=True)
    c.R(8, 57, 4, 2, "pink", 4)
    c.R(67, 57, 4, 2, "cream", 5)

    c.foot_shadow(6, 59, 17, h=2, mat="ink", t=0)
    c.foot_shadow(57, 59, 17, h=2, mat="ink", t=0)
    return c


def build_tree_red_apple(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-tree-red-apple (64x64): Rounded 3/4 emerald canopy dotted with chunky glossy red apples."""
    c = MaterialCanvas(64, 64, ramps)

    # Keep bottom-left (0..15, 48..63) & bottom-right (48..63, 48..63) cells clean for crisp 4x4 grid tiling!
    # 1. Rear shaded canopy lobes & upper boughs
    sculpt_tuft_lobe(c, 16, 26, 10, 6, main_mat="foliage", sec_mat="green", top_t=3, mid_t=2, shd_t=0, seed=121)
    sculpt_tuft_lobe(c, 47, 27, 10, 6, main_mat="foliage", sec_mat="green", top_t=3, mid_t=1, shd_t=0, seed=122)
    thick_limb(c, [(28, 36, 5), (19, 30, 4)], lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(35, 36, 5), (44, 31, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # 2. Warm wood trunk & flared roots inside center columns (x=18..45, y=35..59)
    paint_trunk_column(c, 31, 34, 57, 10, 14, seed=125)
    c.R(31, 43, 2, 11, "darkwood", 1)
    thick_limb(c, [(27, 50, 4), (21, 57, 4)], lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 50, 4), (41, 57, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    stamp_pad(c, 18, 56, 27, 4, "green", 3)
    stamp_pad(c, 27, 47, 5, 3, "moss", 4)

    # 3. Rounded 3/4 Keyaki-tufted emerald apple canopy (y=4..44, x=4..59; row y>=48 outside x=16..47 kept clear)
    sculpt_tuft_lobe(c, 14, 30, 10, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=131)
    sculpt_tuft_lobe(c, 49, 31, 10, 7, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=0, seed=132)
    sculpt_tuft_lobe(c, 31, 34, 13, 7, main_mat="foliage", sec_mat="lawn", accent_mat="green", top_t=5, mid_t=3, shd_t=1, seed=133)

    sculpt_tuft_lobe(c, 18, 20, 12, 7, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=134)
    sculpt_tuft_lobe(c, 45, 21, 12, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=135)
    sculpt_tuft_lobe(c, 31, 22, 13, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=136)

    sculpt_tuft_lobe(c, 24, 11, 10, 6, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=2, seed=137)
    sculpt_tuft_lobe(c, 39, 12, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=138)

    # Guarantee corner bottom cells (0,3) and (3,3) remain empty
    c.R(0, 48, 16, 16, None)
    c.R(48, 48, 16, 16, None)

    cleanup_confetti_and_selout(c)

    # 4. Chunky 3x3 glossy red apples across crown + 2 fallen apples at root grass
    for ax, ay in (
        (11, 27), (16, 17), (23, 10), (24, 23), (32, 15), (30, 31),
        (38, 10), (42, 21), (48, 28), (39, 30), (19, 32), (50, 18),
    ):
        stamp_apple(c, ax, ay)
    stamp_apple(c, 20, 56)
    stamp_apple(c, 40, 56)

    c.foot_shadow(18, 59, 27, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "fm-w05-elder-brook-oak": build_elder_brook_oak,
        "fm-w05-elder-honey-apple": build_elder_honey_apple,
        "fm-w05-grove-orchard-trio": build_grove_orchard_trio,
        "fm-w05-arch-blossom-trellis": build_arch_blossom_trellis,
        "fm-w05-tree-red-apple": build_tree_red_apple,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
