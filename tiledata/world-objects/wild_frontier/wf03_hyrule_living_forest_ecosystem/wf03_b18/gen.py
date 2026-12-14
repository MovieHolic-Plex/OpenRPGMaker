#!/usr/bin/env python3
"""wf03_b18 generator: Palm Oasis Grove & Wild Apple Orchard (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = ("wf-w03-grove-palm-oasis", "wf-w03-grove-apple-orchard")


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-6px chunky leaf, moss, fruit, or rock cluster (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def thick_limb(
    c: MaterialCanvas, pts: list[tuple[float, float, int]], mat_lit: str, mat_mid: str, mat_shd: str,
    *, lit_t: int = 5, mid_t: int = 3, shd_t: int = 1, horiz: bool = False, ringed: bool = False,
) -> None:
    """Sculpt a curved 3-7px 3D trunk, palm stem, root, or bough with 45-deg top-left light."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2), 1)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            iy = int(round(cy))
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            rd = -1 if (ringed and iy % 4 == 0) else 0
            rh = 1 if (ringed and iy % 4 == 1) else 0
            for o in range(-half, -half + w):
                px = int(round(cx)) + (0 if horiz else o)
                py = iy + (o if horiz else 0)
                frac = (o + half) / max(1, w - 1)
                if frac <= 0.32:
                    c.P(px, py, mat_lit, max(1, lit_t + rd + rh))
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, max(1, mid_t + rd))
                else:
                    c.P(px, py, mat_shd, max(0, shd_t + (0 if rd == 0 else -1)))


def sculpt_tuft_lobe(
    c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *,
    main_mat: str = "foliage", sec_mat: str = "green", accent_mat: str | None = None,
    top_t: int = 5, mid_t: int = 3, shd_t: int = 1, seed: int = 1,
) -> None:
    """Sculpt one distinct 3D Keyaki leaf-tuft lobe with serrated tufts & 45-deg top-left light."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry + 1, ry):
        ny = row / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.90))))
        if span < 2:
            continue
        band = (row + ry) // 2
        jl, jr = (h32(band, 1, seed) % 3) - 1, (h32(band, 2, seed) % 3) - 1
        for x in range(cx - span + jl, cx + span + jr + 1):
            mask.add((x, cy + row))

    n_tabs = max(7, (rx + ry) // 2 + 1)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.07
        tx = int(round(cx + math.cos(ang) * (rx - 0.5)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.5)))
        tw, th = 3 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                mask.add((tx - tw // 2 + dx, ty - th // 2 + dy))

    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in ("foliage", "green", "moss", "midori", "lawn"):
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx, ny = (x - cx) / max(1.0, float(rx)), (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        lit = -0.52 * nx - 0.80 * ny + ((h32(bx, by, seed + 17) % 3) - 1) * 0.14
        use_sec = h32(bx, by, seed + 31) % 3 == 0
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.52 or lit < -0.45:
            t = min(rmax, shd_t)
        elif lit < -0.08:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    fans = [
        (-rx // 2, -ry // 2, 4, 2, top_t, main_mat),
        (-2, -ry + 2, 4, 2, top_t, main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), accent_mat or main_mat),
        (-rx // 2 + 1, 0, 4, 3, mid_t + (1 if top_t >= 5 else 0), main_mat),
        (1, 1, 4, 2, mid_t, sec_mat),
    ]
    for ox, oy, fw, fh, ft, fmat in fans:
        tone = max(1, min(c.ramp_len(fmat) - 1, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if not (dx in (0, fw - 1) and dy == fh - 1) and (fx + dx, fy + dy) in mask:
                    c.P(fx + dx, fy + dy, fmat, tone)
        for dx in range(1, fw - 1):
            if (fx + dx, fy + fh) in mask:
                c.P(fx + dx, fy + fh, sec_mat, max(0, min(n_sec - 1, shd_t)))


def sculpt_sand_boulder(
    c: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, *,
    top_mat: str = "cream", front_mat: str = "earth", top_t: int = 4, front_t: int = 2,
    moss_w: int = 0, moss_x: int = 2, seed: int = 7,
) -> None:
    """Sculpt an asymmetric 3/4 sandstone or fieldstone boulder (>=40% 3/4 top plane)."""
    tot_h = top_h + front_h
    for dy in range(tot_h):
        in_l = (2 if dy == 0 else 1 if dy in (1, tot_h - 1) else 0) + (1 if (seed % 2 == 0 and dy == 0) else 0)
        in_r = 2 if dy in (0, tot_h - 1) else (1 if dy in (1, tot_h - 2) else 0)
        x0, rw = x + in_l, max(3, w - in_l - in_r)
        for dx in range(rw):
            wx, wy = x0 + dx, y + dy
            if dy < top_h:
                _, t = tex_cluster(wx, wy, top_mat, top_t, s=seed, scale=3, amt=0.28)
                if dy == top_h - 1 and dx < rw - 2:
                    t = min(c.ramp_len(top_mat) - 1, top_t + 1)
                elif dx >= rw - 2:
                    t = max(1, top_t - 1)
                c.P(wx, wy, top_mat, t)
            else:
                fdy, fx = dy - top_h, dx / max(1, rw - 1)
                _, t = tex_cluster(wx, wy, front_mat, front_t, s=seed + 19, scale=3, amt=0.30)
                if fdy == 0:
                    t = max(0, front_t - 1)
                elif fx > 0.72 or fdy == front_h - 1:
                    t = max(0, front_t - 2)
                elif fx < 0.28:
                    t = min(c.ramp_len(front_mat) - 2, front_t + 1)
                c.P(wx, wy, front_mat, t)
    if moss_w >= 3:
        mw = min(w - moss_x - 1, moss_w)
        stamp_pad(c, x + moss_x, y, mw, max(2, top_h - 1), "moss", 4)
        stamp_pad(c, x + moss_x + 1, y, max(2, mw - 2), 2, "moss", 5)
        c.HL(x + moss_x, y + max(2, top_h - 1), mw - 1, "foliage", 2)


def sculpt_palm_frond(
    c: MaterialCanvas, x0: int, y0: int, xm: int, ym: int, x1: int, y1: int, *,
    mat_top: str = "foliage", mat_sub: str = "green", top_t: int = 5, mid_t: int = 4, shd_t: int = 1, thick: int = 4,
) -> None:
    """Sculpt a chunky 4-6px arched 3/4 palm frond with sunlit upper blade & serrated pinnae."""
    steps = max(int(math.hypot(xm - x0, ym - y0) + math.hypot(x1 - xm, y1 - ym)) * 2, 8)
    spine: list[tuple[int, int, float]] = []
    for k in range(steps + 1):
        u, inv = k / steps, 1.0 - k / steps
        px = int(round(inv * inv * x0 + 2 * inv * u * xm + u * u * x1))
        py = int(round(inv * inv * y0 + 2 * inv * u * ym + u * u * y1))
        if not spine or (px, py) != (spine[-1][0], spine[-1][1]):
            spine.append((px, py, u))

    for px, py, u in spine:
        th = max(2, int(round(thick * (1.05 - 0.38 * abs(u - 0.35)))))
        for dy in range(1, th + 2):
            g = c.get(px, py + dy)
            if g and g[0] in ("foliage", "green", "moss", "midori"):
                c.P(px, py + dy, g[0], min(g[1], max(0, shd_t)))

    for idx, (px, py, u) in enumerate(spine):
        th = max(2, int(round(thick * (1.08 - 0.42 * abs(u - 0.32)))))
        droop = 2 if (0.18 <= u <= 0.86 and (idx // 2) % 2 == 0) else 0
        sun_left = px <= x0 + 6 or ym <= y0
        for dy in range(th + droop):
            for dx in (-1, 0, 1):
                if abs(dx) == 1 and dy >= th:
                    continue
                if dy == 0:
                    tone = top_t if (u < 0.72 and sun_left) else max(2, top_t - 1)
                    c.P(px + dx, py + dy, mat_top, min(c.ramp_len(mat_top) - 1, tone))
                elif dy < th - 1:
                    c.P(px + dx, py + dy, mat_top, max(1, mid_t - (1 if u > 0.78 else 0)))
                else:
                    c.P(px + dx, py + dy, mat_sub, max(0, shd_t + (1 if dy == th - 1 and droop > 0 else 0)))


def build_palm_crown(c: MaterialCanvas, hx: int, hy: int, *, scale: float = 1.0, bright: int = 0, lean: int = 0) -> None:
    """Assemble an arching 7-frond 3/4 coconut palm crown + plump coconut cluster at (hx, hy)."""
    def pt(dx: float, dy: float) -> tuple[int, int]:
        return (int(round(hx + dx * scale + lean)), int(round(hy + dy * scale)))

    # 1. Rear arching fronds (asymmetric dome arch, zero flat top plateau)
    sculpt_palm_frond(c, hx, hy - 1, *pt(-4, -9), *pt(-12, -2), mat_top="foliage", mat_sub="green", top_t=5 + bright, mid_t=4, shd_t=1, thick=4)
    sculpt_palm_frond(c, hx, hy - 1, *pt(5, -7), *pt(13, -1), mat_top="foliage", mat_sub="green", top_t=4 + bright, mid_t=3, shd_t=1, thick=4)
    sculpt_palm_frond(c, hx, hy, *pt(-9, -4), *pt(-17, 3), mat_top="green", mat_sub="foliage", top_t=4 + bright, mid_t=3, shd_t=1, thick=4)
    sculpt_palm_frond(c, hx, hy, *pt(9, -4), *pt(17, 4), mat_top="green", mat_sub="foliage", top_t=3 + bright, mid_t=2, shd_t=0, thick=4)

    # 2. Sweeping lateral & front-drooping 3/4 fronds framing the coconut heart
    sculpt_palm_frond(c, hx - 1, hy, *pt(-10, -1), *pt(-18, 9), mat_top="foliage", mat_sub="green", top_t=5 + bright, mid_t=4, shd_t=1, thick=5)
    sculpt_palm_frond(c, hx + 1, hy, *pt(10, 0), *pt(17, 10), mat_top="foliage", mat_sub="green", top_t=4 + bright, mid_t=3, shd_t=1, thick=5)
    sculpt_palm_frond(c, hx - 2, hy + 1, *pt(-6, 3), *pt(-10, 11), mat_top="foliage", mat_sub="green", top_t=5 + bright, mid_t=4, shd_t=1, thick=4)
    sculpt_palm_frond(c, hx + 2, hy + 1, *pt(6, 3), *pt(10, 11), mat_top="foliage", mat_sub="green", top_t=4, mid_t=3, shd_t=1, thick=4)

    # 3. Plump golden-brown coconuts tucked directly beneath the sunlit rosette heart
    stamp_pad(c, hx - 4, hy + 2, 4, 3, "wood", 3)
    c.R(hx - 4, hy + 2, 2, 2, "orange", 4)
    stamp_pad(c, hx, hy + 2, 4, 3, "wood", 2)
    c.R(hx, hy + 2, 2, 2, "cedar", 5)
    stamp_pad(c, hx - 3, hy - 3, 6, 3, "foliage", min(6, 5 + bright))
    c.R(hx - 2, hy - 3, 3, 2, "moss", 5)


def stamp_apple(c: MaterialCanvas, x: int, y: int, *, shaded: bool = False) -> None:
    """Paint a chunky 4x3 3D red apple nestled in a dark foliage pocket (zero 1px confetti)."""
    c.R(x - 1, y - 1, 5, 2, "foliage", 1)
    c.R(x, y, 4, 3, "red", 2 if shaded else 3)
    c.R(x, y, 2, 2, "red", 4 if shaded else 5)
    c.R(x + 2, y + 1, 2, 2, "red", 1)


def cleanup_confetti_and_selout(c: MaterialCanvas) -> None:
    """Merge isolated 1px orphan tones, then apply Derek Yu v3.1 45-deg selective outline."""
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
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    foliage_mats = {"foliage", "green", "moss", "midori", "lawn"}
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
                    floor_t = 3 if (x < c.w * 0.75 and y < c.h * 0.50) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, min(tone, 2))


def build_palm_oasis(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-grove-palm-oasis (80x64): Three 3/4 leaning palms with lush underbrush & mossy sand rocks."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Rear oasis underbrush & back sandstone shelf (staggered higher Y-depth)
    sculpt_tuft_lobe(c, 36, 47, 10, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=1, seed=101)
    sculpt_tuft_lobe(c, 50, 48, 9, 5, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=102)
    sculpt_sand_boulder(c, 36, 48, 14, 4, 5, top_mat="straw", front_mat="earth", top_t=4, front_t=2, moss_w=7, seed=11)

    # 2. Three curved, ringed 3/4 coconut palm trunks at staggered Y-depths
    thick_limb(c, [(43, 52, 6), (42, 42, 5), (43, 29, 5), (44, 15, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, ringed=True)
    thick_limb(c, [(28, 57, 6), (25, 46, 5), (22, 34, 5), (20, 20, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, ringed=True)
    thick_limb(c, [(54, 58, 6), (57, 48, 5), (60, 37, 4), (62, 26, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, ringed=True)
    stamp_pad(c, 24, 55, 8, 3, "wood", 3)
    c.R(24, 55, 4, 2, "cedar", 5)
    stamp_pad(c, 51, 56, 8, 3, "wood", 2)
    c.R(51, 56, 4, 2, "cedar", 4)

    # 3. Foreground lush tropical underbrush & varied mossy sand rocks (>=42% 3/4 top planes!)
    sculpt_tuft_lobe(c, 25, 51, 9, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=103)
    sculpt_tuft_lobe(c, 45, 53, 9, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=104)
    sculpt_tuft_lobe(c, 59, 52, 8, 5, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=105)

    sculpt_sand_boulder(c, 9, 49, 16, 4, 6, top_mat="cream", front_mat="earth", top_t=4, front_t=2, moss_w=9, moss_x=2, seed=22)
    sculpt_sand_boulder(c, 31, 54, 11, 3, 4, top_mat="cream", front_mat="soil", top_t=5, front_t=3, moss_w=5, moss_x=3, seed=29)
    sculpt_sand_boulder(c, 58, 52, 13, 4, 4, top_mat="straw", front_mat="earth", top_t=4, front_t=2, moss_w=6, moss_x=2, seed=37)

    # Overlapping fern fronds & coastal golden blossoms bridging boulders and brush
    stamp_pad(c, 21, 51, 6, 3, "foliage", 4)
    stamp_pad(c, 41, 54, 6, 3, "green", 3)
    c.R(27, 50, 2, 2, "yellow", 4)
    c.R(47, 52, 2, 2, "yellow", 4)

    # 4. Three overlapping 3/4 palm frond crowns (back -> right -> front-left)
    build_palm_crown(c, 44, 14, scale=1.02, bright=1, lean=0)
    build_palm_crown(c, 62, 25, scale=0.86, bright=0, lean=1)
    build_palm_crown(c, 20, 19, scale=0.98, bright=1, lean=-1)

    cleanup_confetti_and_selout(c)

    c.foot_shadow(10, 59, 15, h=2, mat="ink", t=0)
    c.foot_shadow(24, 58, 35, h=2, mat="ink", t=0)
    c.foot_shadow(31, 61, 10, h=1, mat="ink", t=0)
    c.foot_shadow(58, 60, 12, h=2, mat="ink", t=0)
    return c


def build_apple_orchard(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-grove-apple-orchard (80x64): Pair of 3/4 round fruit trees with red apples & fallen fruit basket bush."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Rear shaded bough pockets & deep fork under-canopy shadows (zero sky holes in branch V-forks!)
    sculpt_tuft_lobe(c, 15, 27, 10, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=201)
    sculpt_tuft_lobe(c, 35, 28, 10, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=202)
    sculpt_tuft_lobe(c, 50, 29, 9, 6, main_mat="midori", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=203)
    sculpt_tuft_lobe(c, 67, 30, 9, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=204)
    c.R(19, 29, 12, 7, "foliage", 1)
    c.R(52, 31, 11, 6, "foliage", 1)

    # 2. Right Companion Apple Tree Trunk & Roots (staggered deeper at y=55)
    thick_limb(c, [(55, 47, 5), (50, 54, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(59, 47, 5), (65, 55, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    thick_limb(c, [(57, 55, 7), (58, 44, 6), (57, 34, 6)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(56, 37, 5), (49, 30, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(59, 37, 5), (66, 31, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)
    stamp_pad(c, 53, 52, 5, 3, "moss", 3)

    # 3. Left Grand Apple Tree Trunk, Gnarled Roots & Mossy Orchard Fieldstone (y=58)
    thick_limb(c, [(22, 48, 5), (15, 56, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(28, 49, 5), (33, 57, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    for y in range(33, 58):
        flare = max(0.0, (y - 46) / 11.0)
        xl, xr = int(round(21 - 3 * flare)), int(round(28 + 3 * flare))
        w = max(5, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx, grain = (x - xl) / max(1, w - 1), (y // 4 + x // 3) % 3
            if fx < 0.28:
                c.P(x, y, "cedar" if grain == 0 else "wood", 5 if fx < 0.16 else 4)
            elif fx < 0.64:
                c.P(x, y, "wood", 3 if grain != 2 else 4)
            else:
                c.P(x, y, "darkwood" if fx > 0.84 else "wood", 1)
    c.R(24, 41, 2, 11, "wood", 1)
    c.R(22, 53, 4, 5, "darkwood", 0)
    thick_limb(c, [(23, 37, 5), (15, 29, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(27, 37, 5), (35, 30, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    sculpt_sand_boulder(c, 8, 52, 10, 3, 3, top_mat="stone", front_mat="flagstone", top_t=5, front_t=2, moss_w=5, seed=51)

    # 4. Right & Left Multi-Lobed Keyaki Canopies (14 overlapping stepped 3D lobes total)
    sculpt_tuft_lobe(c, 48, 25, 9, 6, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=211)
    sculpt_tuft_lobe(c, 69, 26, 8, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=212)
    sculpt_tuft_lobe(c, 59, 28, 10, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=213)
    sculpt_tuft_lobe(c, 51, 18, 9, 6, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=214)
    sculpt_tuft_lobe(c, 66, 19, 9, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=215)
    sculpt_tuft_lobe(c, 58, 13, 10, 6, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=216)

    sculpt_tuft_lobe(c, 12, 23, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=221)
    sculpt_tuft_lobe(c, 38, 24, 9, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=222)
    sculpt_tuft_lobe(c, 25, 26, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=223)
    sculpt_tuft_lobe(c, 15, 15, 10, 6, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=224)
    sculpt_tuft_lobe(c, 34, 16, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=225)
    sculpt_tuft_lobe(c, 25, 17, 10, 6, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=226)
    sculpt_tuft_lobe(c, 20, 9, 9, 5, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=227)
    sculpt_tuft_lobe(c, 29, 10, 9, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=4, shd_t=1, seed=228)

    # 5. Bright Red 3D Apples Dotted Across Both Canopies (chunky 4x3 volumes)
    for ax, ay, shd in (
        (11, 19, False), (19, 11, False), (28, 14, False), (21, 22, False),
        (35, 21, True), (15, 27, True), (29, 27, True), (51, 16, False),
        (61, 14, False), (48, 24, False), (58, 23, False), (67, 24, True),
    ):
        stamp_apple(c, ax, ay, shaded=shd)

    # 6. Lush Orchard Bush + Overflowing Round 3/4 Wicker Fruit Basket & Fallen Apples
    sculpt_tuft_lobe(c, 37, 51, 8, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=231)
    sculpt_tuft_lobe(c, 48, 51, 7, 5, main_mat="green", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=232)

    # Elliptical 3/4 wicker basket open mouth (4px top plane) packed with mounded red/golden apples
    c.R(40, 50, 11, 4, "wood", 2)
    c.HL(41, 50, 9, "straw", 5)
    c.R(44, 48, 4, 3, "red", 3)
    c.R(44, 48, 2, 2, "red", 5)
    c.R(41, 50, 4, 3, "red", 3)
    c.R(41, 50, 2, 2, "red", 5)
    c.R(45, 50, 3, 3, "orange", 4)
    c.R(47, 50, 4, 3, "red", 3)
    c.R(47, 50, 2, 2, "red", 4)
    c.HL(40, 53, 11, "straw", 5)  # 1px sunlit front wicker rim
    for by in range(54, 59):
        ins = 1 if by == 58 else 0
        for bx in range(39 + ins, 52 - ins):
            wv = ((bx // 2) + (by - 54)) % 2
            if by == 54:
                c.P(bx, by, "cedar", 2)
            elif bx >= 49:
                c.P(bx, by, "wood", 1)
            elif bx <= 41:
                c.P(bx, by, "straw", 4 if wv == 0 else 3)
            else:
                c.P(bx, by, "cedar", 4 if wv == 0 else 3)

    for fx, fy, hi in ((34, 55, 5), (52, 55, 4)):
        c.R(fx, fy, 4, 3, "red", 3)
        c.R(fx, fy, 2, 2, "red", hi)
        c.R(fx + 2, fy + 1, 2, 2, "red", 1)

    cleanup_confetti_and_selout(c)

    c.foot_shadow(9, 58, 25, h=2, mat="ink", t=0)
    c.foot_shadow(32, 58, 24, h=2, mat="ink", t=0)
    c.foot_shadow(40, 59, 11, h=2, mat="ink", t=0)
    c.foot_shadow(50, 55, 16, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "wf-w03-grove-palm-oasis": build_palm_oasis,
        "wf-w03-grove-apple-orchard": build_apple_orchard,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
