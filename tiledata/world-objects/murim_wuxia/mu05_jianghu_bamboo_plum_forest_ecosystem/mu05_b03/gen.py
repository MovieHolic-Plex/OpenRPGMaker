#!/usr/bin/env python3
"""MU05 mu05_b03 generator — Murim Wuxia Autumn, Scholar, Snag & Sapling Trees (5 items).

Items (5):
  1. mu-w05-tree-golden-ginkgo  (48x64) — Tiered golden fan-leaf ginkgo + warm bark + fallen gold leaves
  2. mu-w05-tree-autumn-maple   (48x64) — Multi-lobed scarlet-and-orange maple + darkwood trunk + mossy rock
  3. mu-w05-tree-scholar-pagoda (64x64) — Broad deep-emerald tiered scholar tree + hanging red silk ribbon
  4. mu-w05-tree-lightning-snag (48x64) — Split pale-grey deadwood + scorched cleft + 1 surviving jade bough
  5. mu-w05-tree-sapling-bamboo (32x48) — Compact 2-stalk young jade bamboo sapling + chunky bamboo shoots
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/murim-wuxia.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-6px chunky leaf, blossom, moss, or bark cluster (zero 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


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
    """Sculpt a curved 2-7px 3D trunk, root, or bough lit from 45-deg top-left."""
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
                elif frac <= 0.66:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def rock_mass(
    c: MaterialCanvas,
    top_pts: list[tuple[float, float]],
    front_h: int,
    *,
    mat: str = "stone",
    top_t: int = 5,
    front_t: int = 3,
    seed: int = 1,
) -> None:
    """Faceted 3/4 granite block with 35-45% top plane, sunlit bevel, & striated cliff face."""
    xs = [int(round(p[0])) for p in top_pts]
    x_min, x_max = min(xs), max(xs)
    w_span = max(1, x_max - x_min)

    tmp = MaterialCanvas(c.w, c.h, {"m": [(40, 45, 55), (90, 98, 110)]})
    tmp.poly(top_pts, lambda x, y: ("m", 1))
    mask: set[tuple[int, int]] = set()
    col_top: dict[int, int] = {}
    col_bot: dict[int, int] = {}
    for y in range(c.h):
        for x in range(c.w):
            if tmp.on(x, y):
                mask.add((x, y))
                col_top[x] = min(y, col_top.get(x, y))
                col_bot[x] = max(y, col_bot.get(x, y))

    for x, yb in sorted(col_bot.items()):
        nx = (x - x_min) / float(w_span)
        rag = ((x // 4 + seed) % 3) - 1
        fh = max(3, front_h + rag - (2 if nx > 0.80 else 0))
        base_ft = front_t + (1 if nx < 0.28 else 0 if nx < 0.68 else -1)
        for dy in range(1, fh + 1):
            py = yb + dy
            if dy == 1 or dy >= fh - 1:
                t = max(1, base_ft - 1)
            else:
                band = ((x + seed * 3) // 5 + (py // 3)) % 4
                dt = 1 if (band == 0 and nx < 0.62) else (-1 if band == 2 else 0)
                t = max(1, min(top_t, base_ft + dt))
            c.P(x, py, mat, t)

    hi_max = c.ramp_len(mat) - 1
    for x, y in mask:
        nx = (x - x_min) / float(w_span)
        if y == col_bot[x] and nx < 0.84:
            t = min(hi_max, top_t + 1)
        elif y == col_top[x] and nx > 0.35:
            t = max(2, top_t - 1)
        else:
            _, ct = tex_cluster(x, y, mat, top_t, s=seed + 11, scale=4, amt=0.30)
            t = ct - (1 if nx > 0.75 else 0)
        c.P(x, y, mat, max(2, min(hi_max, t)))


def sculpt_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    accent_mat: str | None = None,
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    crease_t: int = 0,
    seed: int = 1,
) -> None:
    """Sculpt a stepped 3D Keyaki leaf-tuft shelf (never smooth ovals)."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry + 1, ry):
        ny = row / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.88))))
        if span < 2:
            continue
        band = (row + ry) // 2
        jl = (h32(band, 1, seed) % 3) - 1
        jr = (h32(band, 2, seed) % 3) - 1
        for x in range(cx - span + jl, cx + span + jr + 1):
            if 0 <= x < c.w and 0 <= cy + row < c.h:
                mask.add((x, cy + row))

    n_tabs = max(7, (rx + ry) // 2 + 2)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.06
        tx = int(round(cx + math.cos(ang) * (rx - 0.4)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.4)))
        tw, th = 3 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                px, py = tx - tw // 2 + dx, ty - th // 2 + dy
                if 0 <= px < c.w and 0 <= py < c.h:
                    mask.add((px, py))

    canopy_mats = {
        "foliage", "green", "moss", "midori", "teal", "lawn",
        "orange", "cha", "aka", "brick", "maple", "red", "yellow",
    }
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in canopy_mats:
                    c.P(qx, qy, g[0], min(g[1], max(0, crease_t)))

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
        if ny > 0.52 or lit < -0.45:
            t = min(rmax, shd_t)
        elif lit < -0.08:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    acc = accent_mat or main_mat
    fan_offsets = [
        (-rx // 2, -ry // 2, 4, 2, top_t, main_mat),
        (-2, -ry + 2, 5, 2, top_t, main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), acc),
        (-rx // 2 + 1, 0, 4, 3, min(n_main - 1, mid_t + 1), main_mat),
        (1, 1, 4, 2, mid_t, sec_mat),
        (-3, 2, 3, 2, max(shd_t + 1, mid_t), acc),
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


def cleanup_confetti_and_selout(c: MaterialCanvas) -> None:
    """Seal 1px pinholes, merge isolated 1px confetti, and apply Derek Yu v3.1 directional sel-out."""
    snap0 = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            if snap0[y][x] is None:
                orth = [snap0[y + dy][x + dx] for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [nb for nb in orth if nb is not None]
                if len(valid) == 4:
                    best = max(set(valid), key=valid.count)
                    c.P(x, y, best[0], best[1])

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
    crown_mats = {
        "foliage", "green", "moss", "midori", "teal", "lawn",
        "orange", "cha", "aka", "brick", "maple", "red", "yellow", "kinari", "cream",
    }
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
            if mat in crown_mats:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 0 if rt_e else 1))
                elif rt_e and not up_e and y > c.h * 0.28:
                    c.P(x, y, mat, min(tone, 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.68 and y < c.h * 0.48) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 7 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e and y > c.h * 0.55:
                    c.P(x, y, mat, min(tone, 2))


def build_tree_golden_ginkgo(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-tree-golden-ginkgo (48x64): Tiered golden-yellow fan-leaf ginkgo tree + fallen golden leaves."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Rear warm amber-ochre ginkgo foliage pockets
    sculpt_tuft_lobe(c, 15, 29, 8, 5, main_mat="orange", sec_mat="cha", top_t=3, mid_t=2, shd_t=0, seed=11)
    sculpt_tuft_lobe(c, 33, 29, 8, 5, main_mat="orange", sec_mat="cha", top_t=3, mid_t=1, shd_t=0, seed=12)

    # 2. Temple courtyard moss & golden ginkgo fan-leaf carpet around flared roots
    stamp_pad(c, 10, 54, 28, 5, "moss", 3)

    # 3. Tall Furrowed Warm Temple Ginkgo Trunk (x=20..28, y=32..57) + upward spire limbs
    thick_limb(c, [(22, 37, 4), (14, 29, 3)], "floorwood", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(26, 37, 4), (34, 30, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    for y in range(32, 57):
        u = (y - 32) / 24.0
        flare = max(0.0, (u - 0.52) / 0.48) ** 1.3 * 3.0
        xl = int(round(20 - flare))
        xr = int(round(27 + flare))
        w = max(4, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            groove = (x + y // 4) % 3 == 0
            if fx < 0.30:
                c.P(x, y, "floorwood" if not groove else "cedar", 5 if fx < 0.16 else 4)
            elif fx < 0.64:
                c.P(x, y, "floorwood", 3 if not groove else 2)
            else:
                c.P(x, y, "wood", 1 if fx < 0.86 else 0)

    thick_limb(c, [(20, 51, 4), (15, 57, 4), (12, 58, 3)], "floorwood", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(24, 52, 4), (24, 58, 4)], "floorwood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(27, 51, 4), (32, 57, 4), (35, 58, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 4. Tiered Golden-Amber Fan-Leaf Ginkgo Pagoda Crown (`orange` + `cha` + `aka` bright gold!)
    # Tier 3 (lower widest golden fan boughs, y=24..36)
    sculpt_tuft_lobe(c, 12, 29, 9, 5, main_mat="orange", sec_mat="cha", accent_mat="aka", top_t=5, mid_t=4, shd_t=1, seed=21)
    sculpt_tuft_lobe(c, 36, 30, 9, 5, main_mat="orange", sec_mat="cha", accent_mat="aka", top_t=5, mid_t=3, shd_t=1, seed=22)
    sculpt_tuft_lobe(c, 24, 30, 10, 5, main_mat="orange", sec_mat="cha", accent_mat="aka", top_t=5, mid_t=4, shd_t=1, seed=23)

    # Tier 2 (stepped-in mid temple ginkgo tier, y=14..26)
    sculpt_tuft_lobe(c, 15, 19, 9, 5, main_mat="orange", sec_mat="cha", accent_mat="aka", top_t=5, mid_t=4, shd_t=2, seed=24)
    sculpt_tuft_lobe(c, 33, 20, 9, 5, main_mat="orange", sec_mat="cha", accent_mat="aka", top_t=5, mid_t=4, shd_t=1, seed=25)
    sculpt_tuft_lobe(c, 24, 19, 9, 5, main_mat="orange", sec_mat="cha", accent_mat="aka", top_t=5, mid_t=4, shd_t=2, seed=26)

    # Tier 1 (sunlit golden spire crown, y=3..15)
    sculpt_tuft_lobe(c, 20, 10, 8, 5, main_mat="orange", sec_mat="cha", accent_mat="aka", top_t=5, mid_t=5, shd_t=2, seed=27)
    sculpt_tuft_lobe(c, 28, 11, 8, 5, main_mat="orange", sec_mat="cha", accent_mat="aka", top_t=5, mid_t=4, shd_t=2, seed=28)
    sculpt_tuft_lobe(c, 24, 6, 7, 4, main_mat="orange", sec_mat="cha", accent_mat="yellow", top_t=5, mid_t=5, shd_t=3, seed=29)

    # Luminous sunlit gold fan-leaf highlights & fallen golden leaves at roots
    for gx, gy in ((19, 4), (11, 16), (8, 26), (22, 16)):
        stamp_pad(c, gx, gy, 4, 2, "orange", 5)
        c.HL(gx + 1, gy, 2, "cha", 7)
    for fx, fy, ft in ((8, 56, 5), (15, 58, 5), (27, 58, 4), (34, 56, 5)):
        stamp_pad(c, fx, fy, 4, 2, "orange", ft)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(9, 59, 30, h=2, mat="ink", t=0)
    return c


def build_tree_autumn_maple(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-tree-autumn-maple (48x64): Multi-lobed scarlet-and-orange autumn maple + mossy root rock."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Rear deep crimson maple pockets
    sculpt_tuft_lobe(c, 15, 26, 9, 5, main_mat="maple", sec_mat="brick", top_t=3, mid_t=2, shd_t=0, seed=101)
    sculpt_tuft_lobe(c, 33, 27, 9, 5, main_mat="maple", sec_mat="brick", top_t=3, mid_t=1, shd_t=0, seed=102)

    # 2. Sculpted 3/4 Mossy Root Boulder on right-front base (x=24..41, y=47..58)
    rock_mass(c, [(25, 47), (37, 46), (41, 51), (36, 55), (24, 54)], 4, mat="stone", top_t=5, front_t=3, seed=103)
    stamp_pad(c, 26, 46, 8, 3, "moss", 5)
    stamp_pad(c, 9, 54, 20, 5, "moss", 3)

    # 3. Crooked Forked Darkwood Maple Trunk Clamping Root Rock
    thick_limb(
        c,
        [(20, 57, 6), (21, 47, 6), (23, 37, 5), (16, 26, 4)],
        "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0,
    )
    thick_limb(c, [(23, 38, 5), (32, 28, 4), (37, 23, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(19, 52, 4), (13, 58, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(22, 51, 4), (28, 55, 3), (31, 58, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # 4. Fiery Multi-Lobed Scarlet, Vermilion & Amber-Orange Autumn Maple Crown
    sculpt_tuft_lobe(c, 11, 27, 9, 6, main_mat="brick", sec_mat="orange", accent_mat="maple", top_t=5, mid_t=4, shd_t=1, seed=111)
    sculpt_tuft_lobe(c, 37, 28, 9, 6, main_mat="brick", sec_mat="maple", accent_mat="aka", top_t=5, mid_t=3, shd_t=1, seed=112)
    sculpt_tuft_lobe(c, 24, 29, 10, 5, main_mat="brick", sec_mat="red", accent_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=113)

    sculpt_tuft_lobe(c, 15, 17, 10, 6, main_mat="aka", sec_mat="orange", accent_mat="brick", top_t=6, mid_t=4, shd_t=2, seed=114)
    sculpt_tuft_lobe(c, 33, 18, 10, 6, main_mat="brick", sec_mat="aka", accent_mat="maple", top_t=5, mid_t=4, shd_t=1, seed=115)
    sculpt_tuft_lobe(c, 23, 9, 11, 6, main_mat="orange", sec_mat="aka", accent_mat="brick", top_t=5, mid_t=4, shd_t=2, seed=116)

    # Fallen scarlet & orange maple leaf tufts on moss and rock
    stamp_pad(c, 8, 56, 4, 2, "brick", 5)
    stamp_pad(c, 22, 57, 4, 2, "orange", 4)
    stamp_pad(c, 34, 56, 4, 2, "red", 4)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(9, 59, 31, h=2, mat="ink", t=0)
    return c


def build_tree_scholar_pagoda(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-tree-scholar-pagoda (64x64): Broad deep-emerald tiered scholar tree + hanging red silk ribbon."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear deep emerald bough shadow pockets
    sculpt_tuft_lobe(c, 17, 26, 11, 6, main_mat="foliage", sec_mat="midori", top_t=3, mid_t=2, shd_t=0, seed=201)
    sculpt_tuft_lobe(c, 47, 27, 11, 6, main_mat="foliage", sec_mat="midori", top_t=3, mid_t=1, shd_t=0, seed=202)

    # 2. Mossy Sect Courtyard Earth & Exposed Gnarly Roots (y=46..59)
    stamp_pad(c, 12, 54, 40, 5, "moss", 3)
    stamp_pad(c, 15, 53, 14, 3, "moss", 4)

    # Broad horizontal scholar limbs (`문파 회화나무`)
    thick_limb(c, [(28, 37, 6), (17, 30, 5), (9, 28, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(36, 37, 6), (47, 30, 5), (55, 29, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # Ancient sturdy scholar trunk column (x=26..38, y=34..56) with bark plates & root hollow
    for y in range(34, 57):
        u = (y - 34) / 22.0
        flare = max(0.0, (u - 0.45) / 0.55) ** 1.35 * 5.0
        xl = int(round(27 - flare))
        xr = int(round(37 + flare))
        w = max(6, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = h32(x // 2, y // 4, 205) % 3
            if fx < 0.25:
                c.P(x, y, "cedar" if plate == 0 else "wood", 5 if fx < 0.14 else 4)
            elif fx < 0.56:
                c.P(x, y, "wood", 3 if plate != 2 else 2)
            elif fx < 0.82:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood", 1)

    c.R(29, 52, 6, 5, "darkwood", 0)
    thick_limb(c, [(26, 49, 5), (19, 55, 4), (13, 58, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(32, 50, 5), (32, 58, 5)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(38, 49, 5), (45, 55, 4), (50, 58, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 3. Broad Multi-Tiered Deep-Emerald Scholar Pagoda Canopy (y=3..31)
    sculpt_tuft_lobe(c, 11, 25, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=211)
    sculpt_tuft_lobe(c, 53, 26, 10, 6, main_mat="foliage", sec_mat="midori", accent_mat="green", top_t=4, mid_t=3, shd_t=1, seed=212)
    sculpt_tuft_lobe(c, 32, 27, 12, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=213)

    sculpt_tuft_lobe(c, 18, 16, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=214)
    sculpt_tuft_lobe(c, 46, 17, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=215)
    sculpt_tuft_lobe(c, 32, 16, 12, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=216)

    sculpt_tuft_lobe(c, 25, 9, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=217)
    sculpt_tuft_lobe(c, 39, 9, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=4, shd_t=1, seed=218)

    # 4. Auspicious Hanging Crimson Silk Sect Ribbon (`붉은 비단띠`) tied to left bough (x=15..19, y=30..47)
    c.R(16, 30, 3, 2, "orange", 5)  # golden silk knot clasp on bough
    for dy in range(15):
        py = 32 + dy
        sway = -1 if dy >= 10 else (0 if dy >= 4 else 0)
        px = 16 + sway
        c.P(px, py, "red", 5 if dy < 11 else 4)
        c.P(px + 1, py, "red", 3)
        if dy < 12:
            c.P(px + 2, py, "maple", 2)
    # Twin swallowtail ribbon tails at bottom
    c.R(14, 47, 2, 2, "red", 4)
    c.R(17, 47, 2, 3, "red", 3)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(12, 59, 40, h=2, mat="ink", t=0)
    return c


def build_tree_lightning_snag(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-tree-lightning-snag (48x64): Split pale-grey deadwood + scorched cleft + 1 surviving jade bough."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Sculpted Blue-Grey Cliff Rock Base (x=8..40, y=45..59)
    rock_mass(c, [(9, 46), (25, 45), (39, 47), (37, 53), (18, 54), (8, 51)], 6, mat="stone", top_t=5, front_t=3, seed=301)
    stamp_pad(c, 11, 45, 9, 3, "moss", 4)
    stamp_pad(c, 30, 54, 8, 4, "moss", 3)

    # 2. Weathered Pale Silver-Grey Deadwood Trunk Split into Twin Jagged Spires (`뇌검 고사목`)
    # Lower fused bleached deadwood trunk (x=17..31, y=35..54)
    for y in range(35, 55):
        u = (y - 35) / 19.0
        flare = max(0.0, (u - 0.45) / 0.55) ** 1.3 * 4.0
        xl = int(round(18 - flare))
        xr = int(round(30 + flare))
        w = max(6, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            grain = (x + y // 3) % 3
            if fx < 0.28:
                c.P(x, y, "cream", 5 if grain != 2 else 4)
            elif fx < 0.62:
                c.P(x, y, "kinari", 4 if grain == 0 else 3)
            else:
                c.P(x, y, "stone", 3 if fx < 0.84 else 1)

    # Bleached deadwood surface roots gripping cliff rock
    thick_limb(c, [(17, 49, 4), (12, 56, 3)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=2)
    thick_limb(c, [(30, 49, 4), (35, 56, 3)], "kinari", "stone", "stone", lit_t=4, mid_t=2, shd_t=1)

    # Left taller jagged split deadwood spire sweeping up-left to y=6!
    thick_limb(
        c,
        [(20, 36, 6), (17, 26, 5), (14, 16, 4), (16, 8, 3), (15, 5, 2)],
        "cream", "kinari", "stone", lit_t=5, mid_t=4, shd_t=2,
    )
    # Bare dead snag branch stub on upper left
    thick_limb(c, [(15, 19, 3), (8, 14, 2)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=2)

    # Right shorter cloven deadwood horn leaning right (y=15..37) + bare snag limb
    thick_limb(
        c,
        [(28, 36, 5), (31, 27, 4), (34, 19, 3), (36, 15, 2)],
        "kinari", "stone", "kuro", lit_t=4, mid_t=3, shd_t=1,
    )

    # 3. Scorched Sword-Lightning Cleft slashing diagonally down the heartwood! (x=21..27, y=24..48)
    for dy in range(23):
        py = 26 + dy
        cx = 23 + (dy // 7) - 1
        w = 4 if dy < 12 else (3 if dy < 18 else 2)
        for dx in range(w):
            c.P(cx + dx, py, "kuro" if dx == 0 else "darkwood", 1 if dx > 0 else 2)
        # Charred ember-ash rim along cleft walls
        c.P(cx - 1, py, "kuro", 3)
        c.P(cx + w, py, "kuro", 1)

    # 4. One Defiant Surviving Emerald-Jade Pine Bough Sprouting from Right Shoulder! (x=26..45, y=22..36)
    thick_limb(c, [(29, 31, 4), (37, 29, 3), (42, 28, 2)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    sculpt_tuft_lobe(c, 37, 26, 8, 5, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=311)
    sculpt_tuft_lobe(c, 30, 23, 6, 4, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=312)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(9, 59, 30, h=2, mat="ink", t=0)
    return c


def build_tree_sapling_bamboo(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-tree-sapling-bamboo (32x48): Compact 2-stalk young bamboo sapling + chunky bamboo shoots."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Damp Mossy Forest Earth Mound at Base (x=5..27, y=37..43)
    stamp_pad(c, 6, 38, 20, 5, "moss", 3)
    stamp_pad(c, 8, 37, 11, 3, "moss", 5)
    stamp_pad(c, 17, 39, 9, 4, "earth", 3)

    # 2. Two Jointed Young Jade Bamboo Stalks (left taller hero stalk + right angled companion stalk)
    # Right companion stalk (x~19..21, y=15..41)
    for y in range(15, 42):
        px = 19 + ((41 - y) // 9)
        c.P(px, y, "green", 4)
        c.P(px + 1, y, "foliage", 3)
        c.P(px + 2, y, "foliage", 1)
        if (y - 17) % 6 == 0:
            c.HL(px, y, 2, "green", 5)
            c.HL(px, y + 1, 3, "foliage", 1)

    # Left main young stalk (x~12..15, y=9..42)
    for y in range(9, 43):
        px = 13 - ((42 - y) // 12)
        c.P(px, y, "green", 5)
        c.P(px + 1, y, "green", 4)
        c.P(px + 2, y, "foliage", 3)
        c.P(px + 3, y, "foliage", 1)
        if (y - 12) % 6 == 0:
            c.HL(px, y, 3, "teal", 5)
            c.HL(px, y + 1, 4, "foliage", 1)

    # 3. Two Chunky Brown-Sheathed Bamboo Shoots (`죽순`) at Base (front-left & front-right)
    # Shoot A (front-left, x=7..11, y=33..42, 10px tall!)
    for dy in range(10):
        py = 42 - dy
        w = 2 if dy >= 7 else (4 if dy >= 3 else 5)
        xl = 9 - w // 2
        for dx in range(w):
            if dy >= 7:
                c.P(xl + dx, py, "cream", 6 if dx == 0 else 4)
            else:
                band = (dy // 2 + dx) % 2
                if dx == 0:
                    c.P(xl + dx, py, "cha", 6)
                elif dx < w - 1:
                    c.P(xl + dx, py, "cha" if band == 0 else "soil", 4)
                else:
                    c.P(xl + dx, py, "soil", 2)

    # Shoot B (front-right, x=21..25, y=35..42, 8px tall)
    for dy in range(8):
        py = 42 - dy
        w = 2 if dy >= 6 else (3 if dy >= 3 else 4)
        xl = 23 - w // 2
        for dx in range(w):
            if dy >= 6:
                c.P(xl + dx, py, "cream", 5 if dx == 0 else 3)
            else:
                band = (dy // 2 + dx) % 2
                c.P(xl + dx, py, "cha" if dx == 0 else ("cha" if band == 0 else "soil"), 5 if dx == 0 else (3 if dx < w - 1 else 1))

    # 4. Lively Stepped Young Jade Leaf Fans (y=3..23)
    sculpt_tuft_lobe(c, 9, 17, 6, 4, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=411)
    sculpt_tuft_lobe(c, 23, 17, 6, 4, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=412)
    sculpt_tuft_lobe(c, 15, 9, 8, 5, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=413)
    stamp_pad(c, 3, 18, 3, 2, "green", 5)
    stamp_pad(c, 25, 18, 3, 2, "foliage", 4)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(6, 43, 21, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "mu-w05-tree-golden-ginkgo": build_tree_golden_ginkgo,
        "mu-w05-tree-autumn-maple": build_tree_autumn_maple,
        "mu-w05-tree-scholar-pagoda": build_tree_scholar_pagoda,
        "mu-w05-tree-lightning-snag": build_tree_lightning_snag,
        "mu-w05-tree-sapling-bamboo": build_tree_sapling_bamboo,
    }
    for sprite_id, fn in builders.items():
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
