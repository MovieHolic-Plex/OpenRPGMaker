#!/usr/bin/env python3
"""SN05 Batch sn05_b06 generator (5 Snow North stumps, hot-spring/brook water & aurora rune monolith).

Sprites:
  1. sn-w05-stump-snow-ring        (32x32, 2x2, formClass=B)
  2. sn-w05-stump-icicle-root      (32x32, 2x2, formClass=B)
  3. sn-w05-water-hotspring-pool   (64x48, 4x3, formClass=B) — blue/teal water animation hooks
  4. sn-w05-water-glacial-brook    (64x32, 4x2, formClass=B) — blue/teal water animation hooks
  5. sn-w05-ruin-aurora-rune-stone (32x48, 2x3, formClass=B) — bright teal/blue rune animation hooks
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/snow-north.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_cluster(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            c.P(x + dx, y + dy, mat, t)


def thick_root(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    mat_lit: str,
    mat_mid: str,
    mat_shd: str,
    *,
    lit_t: int = 4,
    mid_t: int = 2,
    shd_t: int = 0,
) -> None:
    for i in range(len(pts) - 1):
        x0, y0, w0 = pts[i]
        x1, y1, w1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
        for k in range(steps + 1):
            u = k / steps
            cx = x0 + (x1 - x0) * u
            cy = y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            r = w * 0.52
            ir = int(math.ceil(r))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    if dx * dx + dy * dy <= r * r + 0.15:
                        px, py = int(round(cx + dx)), int(round(cy + dy))
                        bias = -0.65 * dx - 0.75 * dy
                        if bias > 0.25:
                            c.P(px, py, mat_lit, lit_t)
                        elif bias > -0.35:
                            c.P(px, py, mat_mid, mid_t)
                        else:
                            c.P(px, py, mat_shd, shd_t)


def sculpt_rock_lobe(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str,
    *,
    sec_mat: str | None = None,
    tt: int = 5,
    ft: int = 3,
    seed: int = 1,
) -> None:
    smat = sec_mat or mat
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    dp = max(0, ft - 2)

    for dy in range(top_h):
        inset = 2 if (dy in (0, top_h - 1) and w >= 9) else (1 if dy in (0, top_h - 1) else 0)
        rw = max(2, w - inset * 2)
        for dx in range(rw):
            px, py = x + inset + dx, y + dy
            bx, by = (px + seed) // 3, (py + seed) // 2
            m_use = smat if (h32(bx, by, seed + 5) % 4 == 0) else mat
            _, ct = tex_cluster(px, py, m_use, tt, s=seed + 11, scale=3, amt=0.35)
            if dx < rw * 0.35 and dy < top_h * 0.6:
                ct = min(c.ramp_len(m_use) - 1, ct + 1)
            elif dx > rw * 0.75:
                ct = max(1, ct - 1)
            c.P(px, py, m_use, ct)

    if w >= 6 and top_h >= 3:
        stamp_cluster(c, x + 2, y + 1, max(2, w // 3), 2, mat, hi)
    for dx in range(1, max(2, w - 2)):
        c.P(x + dx, y + top_h - 1, mat, hi if dx < (w * 2) // 3 else tt)

    for dy in range(front_h):
        inset_l = 1 if (dy >= front_h - 1 and w >= 6) else 0
        inset_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        rw = max(2, w - inset_l - inset_r)
        for dx in range(rw):
            px, py = x + inset_l + dx, y + top_h + dy
            fx = dx / max(1.0, float(rw - 1))
            bx, by = px // 3, py // 2
            m_use = smat if (h32(bx, by, seed + 29) % 4 == 0) else mat
            base_t = (ft + 1) if fx < 0.28 else (ft if fx < 0.65 else sh)
            if dy >= front_h - 2:
                base_t = max(0, base_t - 1)
            _, ct = tex_cluster(px, py, m_use, base_t, s=seed + 37, scale=3, amt=0.35)
            c.P(px, py, m_use, max(0, min(c.ramp_len(m_use) - 1, ct)))

    if front_h >= 2:
        for dx in range(1, max(2, w - 2)):
            c.P(x + dx, y + top_h, smat, sh if dx < w // 2 else dp)


def paint_snow_cap(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    lobes: tuple[tuple[int, int, int], ...],
    *,
    seed: int = 7,
) -> None:
    for dy in range(top_h):
        inset = 2 if (dy in (0, top_h - 1) and w >= 10) else (1 if dy in (0, top_h - 1) else 0)
        rw = max(2, w - inset * 2)
        for dx in range(rw):
            px, py = x + inset + dx, y + dy
            fx = dx / max(1.0, float(rw - 1))
            fy = dy / max(1.0, float(top_h - 1))
            bx, by = (px + seed) // 3, (py + seed) // 2
            jitter = ((h32(bx, by, seed + 19) % 3) - 1) * 0.16
            lit = (1.0 - fx) * 0.58 + (1.0 - fy) * 0.42 + jitter
            if lit > 0.74:
                c.P(px, py, "white", 6)
            elif lit > 0.56:
                c.P(px, py, "coolwhite", 5)
            elif lit > 0.36:
                c.P(px, py, "white", 4)
            else:
                c.P(px, py, "coolwhite", 3)

    for lx, lw, lh in lobes:
        for dy in range(lh):
            in_x = 1 if (dy == lh - 1 and lw >= 4) else 0
            for dx in range(in_x, max(in_x + 2, lw - in_x)):
                px, py = x + lx + dx, y + top_h - 1 + dy
                if dy == 0:
                    c.P(px, py, "coolwhite", 5 if dx < lw // 2 else 4)
                elif dy == lh - 1:
                    c.P(px, py, "coolwhite", 2)
                else:
                    c.P(px, py, "coolwhite", 4 if dx < lw // 2 else 3)
        for dx in range(lw):
            px, py = x + lx + dx, y + top_h - 1 + lh
            g = c.get(px, py)
            if g is not None and g[0] not in ("white", "coolwhite", "ink", "teal", "blue"):
                c.P(px, py, g[0], max(0, min(1, g[1] - 2)))

    for dx in range(1, max(2, w - 1)):
        px, py = x + dx, y + top_h
        g_below = c.get(px, py)
        g_cur = c.get(px, py - 1)
        if g_cur and g_cur[0] in ("white", "coolwhite") and g_below and g_below[0] not in ("white", "coolwhite", "teal", "blue"):
            c.P(px, py - 1, "coolwhite", 2)
            c.P(px, py, g_below[0], max(0, min(1, g_below[1] - 2)))


def paint_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 13) -> None:
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                edge_penumbra = dx < inset + 3 or dx >= w - inset - 3 or (dy == h - 1 and (dx // 4 + seed) % 2 == 0)
                tone = 1 if (edge_penumbra or ((dx + seed) // 5) % 3 == 0) else 0
                c.P(px, py, "ink", tone)


def polish_craft(c: MaterialCanvas, *, protect_mats: set[str] | None = None) -> None:
    prot = protect_mats or set()
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in prot or cur[0] == "ink":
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
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] == "ink" or cur[0] in prot:
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if dn_e:
                c.P(x, y, mat, min(tone, 0 if y >= c.h - 5 else 1))
            elif rt_e and not up_e:
                c.P(x, y, mat, min(tone, 1))
            elif (up_e or lf_e) and mat in ("white", "coolwhite") and tone >= c.ramp_len(mat) - 1:
                if x > c.w * 0.62 or y > c.h * 0.55:
                    c.P(x, y, "coolwhite", 3)

    for step_seed in range(6):
        opaque = sum(1 for y in range(c.h) for x in range(c.w) if c.on(x, y))
        if opaque == 0:
            break
        budget = max(6, int(opaque * 0.036))
        changed = False
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(0, c.h - 1, 2):
            for x in range(0, c.w - 2, 3):
                g0 = snap[y][x]
                if g0 is None or g0[0] == "ink":
                    continue
                same = 0
                for yy in range(max(0, y - 2), min(c.h, y + 4)):
                    for xx in range(max(0, x - 2), min(c.w, x + 5)):
                        if snap[yy][xx] == g0:
                            same += 1
                if same > budget:
                    mat, tone = g0
                    n = c.ramp_len(mat)
                    nt = tone - 1 if tone > 1 else min(n - 1, tone + 1)
                    if (x // 3 + y // 2 + step_seed) % 2 == 0:
                        for dy in range(2):
                            for dx in range(2):
                                if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] == g0:
                                    c.P(x + dx, y + dy, mat, nt)
                                    changed = True
        if not changed:
            break


def build_stump_snow_ring(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-stump-snow-ring (32x32): 3/4 wide timber stump half-covered in snow cushion with amber shelf fungi."""
    c = MaterialCanvas(32, 32, ramps)

    # Flared 3/4 root toes spreading out from base
    thick_root(c, [(10, 19, 4), (6, 24, 4), (3, 27, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_root(c, [(21, 19, 4), (25, 24, 4), (28, 27, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    thick_root(c, [(14, 21, 4), (12, 27, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_root(c, [(18, 21, 4), (20, 27, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=1, shd_t=0)

    # Vertical 3/4 timber stump cylinder body (cx=16, cy=10, rx=9, ry=5, body_h=14)
    for y in range(10, 26):
        flare = 1 if y >= 21 else 0
        xl, xr = 7 - flare, 25 + flare
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1.0, float(xr - xl))
            furrow = (x // 3 + y // 5) % 3
            if fx < 0.25:
                c.P(x, y, "cedar" if furrow == 0 else "wood", 4 if fx < 0.14 else 3)
            elif fx < 0.58:
                c.P(x, y, "wood", 3 if furrow != 1 else 2)
            elif fx < 0.82:
                c.P(x, y, "darkwood", 3 if furrow == 0 else 2)
            else:
                c.P(x, y, "darkwood", 1 if y < 23 else 0)

    # Deep bark hollow groove between front roots
    c.R(15, 22, 2, 5, "darkwood", 0)

    # 3/4 elliptical horizontal cut heartwood top plane with concentric growth rings!
    for dy in range(-5, 6):
        for dx in range(-9, 10):
            r = math.hypot(dx / 9.0, dy / 5.0)
            if r <= 1.04:
                px, py = 16 + dx, 10 + dy
                if r >= 0.86:
                    c.P(px, py, "wood" if dy < 0 else "cedar", 2 if dx > 3 else 4)
                elif 0.45 <= r <= 0.62:
                    c.P(px, py, "floorwood", 3 if dx > 0 else 4)
                elif r < 0.22:
                    c.P(px, py, "soil", 2)
                else:
                    c.P(px, py, "cha", 6 if (dx + dy) < 1 else 5)

    # Soft plump 3/4 snow cushion blanketing the upper-left half of the stump top!
    paint_snow_cap(c, 6, 4, 14, 7, lobes=((1, 5, 3), (7, 5, 3)), seed=19)

    # Warm amber-orange shelf polypore fungi tiers sprouting on front-right & left bark
    fungi = [
        (21, 15, 6, 3, 5),
        (19, 19, 6, 3, 4),
        (5, 18, 5, 3, 5),
    ]
    for fx, fy, fw, fh, ft in fungi:
        stamp_cluster(c, fx, fy, fw, fh, "orange", ft - 1)
        c.R(fx + 1, fy, max(2, fw - 2), 2, "orange", ft)
        c.R(fx + 1, fy, 2, 2, "yellow", 4)
        c.HL(fx + 1, fy + fh - 1, max(2, fw - 2), "brick", 2)

    # Moss tuft & snow drift tucked between front roots
    stamp_cluster(c, 8, 24, 5, 3, "moss", 3)
    c.R(9, 24, 3, 2, "moss", 4)
    stamp_cluster(c, 19, 25, 6, 3, "coolwhite", 4)
    c.R(20, 25, 3, 2, "white", 5)

    polish_craft(c, protect_mats={"orange", "yellow"})
    paint_foot_shadow(c, 4, 27, 24, h=2, seed=17)
    return c


def build_stump_icicle_root(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-stump-icicle-root (32x32): 3/4 uprooted taiga stump dripping blue-white icicles."""
    c = MaterialCanvas(32, 32, ramps)

    # Dark frozen hollow soil cavity beneath the heaved root arch
    stamp_cluster(c, 8, 14, 16, 11, "darkwood", 0)
    stamp_cluster(c, 10, 15, 12, 8, "soil", 0)

    # Heaved 3/4 tilted timber stump crown & arched root plate (x=4..27, y=5..26)
    for y in range(7, 19):
        xl = 6 + max(0, (12 - y) // 2)
        xr = 24 - max(0, (y - 14) // 2)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1.0, float(xr - xl))
            bx = (x + y) // 3
            if fx < 0.32:
                c.P(x, y, "cedar" if bx % 2 == 0 else "wood", 4)
            elif fx < 0.68:
                c.P(x, y, "wood", 3 if bx % 2 == 0 else 2)
            else:
                c.P(x, y, "darkwood", 2 if y < 15 else 1)

    # Oblique 3/4 splintered wood cut face on upper-right shoulder
    for dy in range(-3, 4):
        for dx in range(-5, 6):
            if (dx / 5.0) ** 2 + (dy / 3.2) ** 2 <= 1.0:
                px, py = 20 + dx, 10 + dy
                c.P(px, py, "cha" if (dx + dy) < 1 else "floorwood", 5 if dx < 0 else 3)
    c.R(19, 9, 2, 2, "soil", 2)

    # Gnarled 3D overhanging root claws gripping the snowy earth
    thick_root(c, [(9, 13, 5), (5, 19, 4), (4, 26, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_root(c, [(14, 15, 4), (10, 22, 3), (8, 27, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    thick_root(c, [(22, 14, 5), (26, 20, 4), (27, 26, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    thick_root(c, [(19, 16, 4), (22, 23, 3), (23, 27, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=1, shd_t=0)

    # Thick 3/4 snow drift blanketing the upper root crown
    paint_snow_cap(c, 5, 3, 18, 6, lobes=((1, 5, 3), (7, 5, 3), (13, 4, 2)), seed=31)

    # Chunky 2-3px crystalline blue-white icicles dripping from root arch & snow cornice!
    icicles = [
        (7, 15, 3, 7),
        (12, 15, 3, 8),
        (16, 15, 2, 7),
        (20, 15, 3, 6),
        (25, 16, 2, 6),
    ]
    for ix, iy, iw, ih in icicles:
        for dy in range(ih):
            cur_w = 2 if (dy >= ih - 2 and iw >= 3) else iw
            for dx in range(cur_w):
                px, py = ix + dx, iy + dy
                if dy <= 1:
                    c.P(px, py, "white" if dx == 0 else "coolwhite", 6 if dx == 0 else 5)
                elif dy < ih - 2:
                    c.P(px, py, "glass" if dx == 0 else "blue", 5 if dx == 0 else 4)
                else:
                    c.P(px, py, "glass" if dx == 0 else "blue", 4 if dx == 0 else 3)

    polish_craft(c, protect_mats={"glass", "blue"})
    paint_foot_shadow(c, 3, 27, 26, h=2, seed=29)
    return c


def build_water_hotspring_pool(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-water-hotspring-pool (64x48): 3/4 snow-rimmed natural rock basin filled with steaming turquoise water."""
    c = MaterialCanvas(64, 48, ramps)

    # 1. Outer 3/4 rear & side natural rock rim boulders (with horizontal top planes + wet inner basin wall)
    sculpt_rock_lobe(c, 10, 4, 22, 7, 9, "stone", sec_mat="ibushi", tt=5, ft=2, seed=11)
    sculpt_rock_lobe(c, 30, 4, 24, 7, 9, "ibushi", sec_mat="kuro", tt=5, ft=2, seed=23)
    sculpt_rock_lobe(c, 3, 12, 13, 7, 15, "stone", sec_mat="pavement", tt=5, ft=3, seed=37)
    sculpt_rock_lobe(c, 48, 13, 13, 7, 15, "kuro", sec_mat="ibushi", tt=4, ft=2, seed=49)

    # Wet mineral-stained inner back rock wall visible above waterline (y=11..16) -> guarantees 3/4 sunken depth!
    for y in range(11, 17):
        for x in range(11, 53):
            bx = (x + y) // 3
            if y >= 15:
                # Warm sulfur/mineral sinter crust along waterline
                c.P(x, y, "straw" if bx % 2 == 0 else "stone", 4 if x < 34 else 2)
            else:
                c.P(x, y, "pavement" if bx % 2 == 0 else "kuro", 2 if x < 32 else 1)

    # 2. Steaming turquoise-blue mineral hot-spring water basin (x=10..53, y=15..36)
    # Rich stepped 3-5px clusters of teal & blue (animation hooks!)
    for y in range(15, 37):
        for x in range(10, 54):
            nx = (x - 31.5) / 22.5
            ny = (y - 25.5) / 11.0
            if nx * nx + ny * ny > 1.06:
                continue
            d = math.sqrt(nx * nx + ny * ny)
            bx, by = x // 4, y // 2
            wave = (h32(bx, by, 77) % 4)
            if d > 0.88:
                # Mineral foam & shallow turquoise shelf
                c.P(x, y, "coolwhite" if (wave == 0 and ny < 0) else "teal", 4 if wave < 2 else 5)
            elif d > 0.62:
                # Luminous shallow turquoise mineral ring
                c.P(x, y, "teal" if wave != 0 else "blue", 4 if (ny < 0.2 and wave >= 2) else 3)
            else:
                # Deep geothermal azure-turquoise center
                if wave == 0:
                    c.P(x, y, "teal", 5)
                elif wave == 1:
                    c.P(x, y, "teal", 3)
                elif wave == 2:
                    c.P(x, y, "blue", 4)
                else:
                    c.P(x, y, "blue", 3)

    # Crisp 3-5px horizontal water ripple highlight bars across the steaming surface
    ripples = [(18, 19, 6, "teal", 5), (29, 22, 7, "coolwhite", 5), (21, 27, 6, "teal", 5), (36, 26, 6, "blue", 5), (27, 31, 5, "teal", 4)]
    for rx, ry, rw, rmat, rt in ripples:
        c.R(rx, ry, rw, 2, rmat, rt)

    # 3. Front 3/4 overlapping rock rim boulders (y=31..43: clear horizontal snow-dusted top shelves + shaded outer front walls)
    sculpt_rock_lobe(c, 5, 27, 16, 6, 9, "stone", sec_mat="pavement", tt=5, ft=3, seed=61)
    sculpt_rock_lobe(c, 43, 27, 16, 6, 9, "ibushi", sec_mat="kuro", tt=4, ft=2, seed=73)
    sculpt_rock_lobe(c, 18, 32, 16, 5, 7, "stone", sec_mat="ibushi", tt=5, ft=3, seed=85)
    sculpt_rock_lobe(c, 31, 32, 15, 5, 7, "pavement", sec_mat="kuro", tt=4, ft=2, seed=97)

    # Thick sculpted snow cushions crowning the outer rim boulders (melted back slightly near warm water!)
    paint_snow_cap(c, 11, 3, 19, 6, lobes=((2, 6, 3), (10, 6, 3)), seed=15)
    paint_snow_cap(c, 32, 3, 20, 6, lobes=((3, 6, 3), (11, 6, 3)), seed=27)
    paint_snow_cap(c, 3, 11, 11, 5, lobes=((1, 5, 3),), seed=39)
    paint_snow_cap(c, 50, 12, 11, 5, lobes=((3, 5, 3),), seed=51)
    paint_snow_cap(c, 6, 27, 12, 4, lobes=((2, 5, 2),), seed=63)
    paint_snow_cap(c, 46, 27, 12, 4, lobes=((3, 5, 2),), seed=75)
    paint_snow_cap(c, 20, 33, 22, 4, lobes=((2, 6, 2), (12, 6, 2)), seed=87)

    # Gentle rising 2-3px warm mineral steam plumes curling upward from water surface
    steam_wisps = [
        [(23, 21), (22, 17), (24, 13), (23, 9)],
        [(37, 24), (38, 20), (36, 16), (37, 12)],
    ]
    for pts in steam_wisps:
        for idx, (sx, sy) in enumerate(pts):
            c.R(sx, sy, 3 if idx in (1, 2) else 2, 2, "white" if idx >= 2 else "coolwhite", 6 if idx >= 2 else 5)

    polish_craft(c, protect_mats={"teal", "blue"})
    paint_foot_shadow(c, 5, 43, 54, h=2, seed=41)
    return c


def build_water_glacial_brook(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-water-glacial-brook (64x32): 3/4 snow-banked rocky forest stream pool with rippling deep-azure water."""
    c = MaterialCanvas(64, 32, ramps)

    # Rear snow-capped rocky stream banks (y=2..14) with dark wet undercut bank wall
    sculpt_rock_lobe(c, 4, 3, 22, 5, 6, "stone", sec_mat="ibushi", tt=5, ft=2, seed=13)
    sculpt_rock_lobe(c, 24, 2, 20, 5, 6, "ibushi", sec_mat="kuro", tt=5, ft=2, seed=29)
    sculpt_rock_lobe(c, 42, 3, 18, 5, 6, "stone", sec_mat="kuro", tt=4, ft=2, seed=43)

    # Rime-ice shelf along upper water margin (y=9..12)
    for x in range(6, 58):
        y_ice = 9 + ((x // 5) % 2)
        c.R(x, y_ice, 1, 2, "glass", 5 if x < 36 else 4)
        c.P(x, y_ice + 2, "teal", 3)

    # Winding deep-azure & cyan glacial brook channel (x=4..59, y=10..24) — blue & teal animation hooks!
    for y in range(10, 25):
        bend = int(round(math.sin(y * 0.28) * 2.0))
        for x in range(4, 60):
            ny = (y - 17.0 - math.sin(x * 0.11) * 1.6) / 7.2
            nx = (x - 31.5) / 28.5
            if nx * nx * 0.7 + ny * ny > 1.0:
                continue
            bx, by = (x + bend) // 4, y // 2
            cur = h32(bx, by, 91) % 5
            if abs(ny) > 0.74:
                c.P(x, y, "teal" if cur % 2 == 0 else "glass", 4 if ny < 0 else 3)
            elif cur == 0:
                c.P(x, y, "blue", 5)
            elif cur == 1:
                c.P(x, y, "teal", 4)
            elif cur in (2, 3):
                c.P(x, y, "blue", 3 if y < 18 else 2)
            else:
                c.P(x, y, "blue", 1)

    # Crisp rippling current streaks & whitewater wakes (>=2px clusters)
    streaks = [(11, 14, 6, "coolwhite", 5), (26, 16, 7, "blue", 5), (41, 14, 6, "teal", 5), (18, 19, 6, "teal", 4), (35, 20, 7, "coolwhite", 5)]
    for sx, sy, sw, smat, st in streaks:
        c.R(sx, sy, sw, 2, smat, st)

    # Emergent 3/4 snow-topped river boulder mid-stream + flanking lower snow-banked rocks
    sculpt_rock_lobe(c, 22, 11, 10, 4, 4, "ibushi", sec_mat="kuro", tt=5, ft=2, seed=57)
    paint_snow_cap(c, 23, 10, 8, 3, lobes=((2, 4, 2),), seed=61)
    c.HL(21, 18, 11, "coolwhite", 5)

    sculpt_rock_lobe(c, 3, 19, 17, 4, 5, "stone", sec_mat="pavement", tt=5, ft=3, seed=71)
    sculpt_rock_lobe(c, 19, 21, 22, 4, 4, "ibushi", sec_mat="kuro", tt=4, ft=2, seed=83)
    sculpt_rock_lobe(c, 40, 19, 20, 4, 5, "pavement", sec_mat="kuro", tt=4, ft=2, seed=97)

    # Lush sculpted snow banks crowning upper and lower stream edges
    paint_snow_cap(c, 5, 2, 19, 5, lobes=((2, 6, 3), (11, 5, 2)), seed=19)
    paint_snow_cap(c, 25, 1, 18, 5, lobes=((2, 6, 3), (10, 5, 2)), seed=31)
    paint_snow_cap(c, 43, 2, 16, 5, lobes=((2, 5, 3), (9, 5, 2)), seed=47)
    paint_snow_cap(c, 4, 19, 15, 4, lobes=((2, 5, 2),), seed=67)
    paint_snow_cap(c, 21, 21, 18, 4, lobes=((3, 6, 2), (11, 5, 2)), seed=79)
    paint_snow_cap(c, 42, 19, 17, 4, lobes=((3, 6, 2),), seed=89)

    polish_craft(c, protect_mats={"blue", "teal"})
    paint_foot_shadow(c, 4, 28, 56, h=2, seed=59)
    return c


def build_ruin_aurora_rune_stone(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-ruin-aurora-rune-stone (32x48): 3/4 carved Nordic monolith with glowing cyan aurora runes and snow cap."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Stepped 3/4 Nordic stone plinth & flanking cairn boulders at base (y=32..43)
    sculpt_rock_lobe(c, 4, 33, 24, 5, 6, "pavement", sec_mat="kuro", tt=4, ft=2, seed=17)
    sculpt_rock_lobe(c, 3, 36, 9, 4, 4, "stone", sec_mat="ibushi", tt=4, ft=2, seed=29)
    sculpt_rock_lobe(c, 21, 36, 8, 4, 4, "kuro", sec_mat="ibushi", tt=3, ft=1, seed=41)

    # 2. Standing 3/4 chiseled monolith block (x=8..24, y=6..37)
    # Clear 3/4 horizontal top bevel slab (y=6..13) + broad carved front face (x=8..20, y=13..37) + shaded right side plane (x=21..24)
    sculpt_rock_lobe(c, 8, 6, 17, 7, 24, "ibushi", sec_mat="stone", tt=5, ft=3, seed=53)
    # Tapered chiseled obelisk shoulders & right 3D side wall thickness
    c.R(8, 6, 2, 2, None)
    c.R(23, 6, 2, 2, None)
    for y in range(13, 37):
        for x in range(21, 25):
            if y in (19, 27):
                c.P(x, y, "ibushi", 1 if x < 23 else 0)
            else:
                _, ct = tex_cluster(x, y, "kuro", 2 if x < 23 else 1, s=67, scale=2, amt=0.45)
                c.P(x, y, "kuro", max(0, ct))
        # Chiseled knotwork vertical border groove framing the front rune tablet
        c.P(9, y, "stone", 4 if (y // 4) % 2 == 0 else 3)
        c.P(10, y, "kuro" if (y // 5) % 2 == 0 else "pavement", 1)
        c.P(19, y, "kuro" if (y // 5) % 2 == 1 else "pavement", 1)

    # Recessed dark rune tablet field (x=11..18, y=15..34) so cyan aurora glyphs blaze with high contrast!
    for y in range(15, 35):
        for x in range(11, 19):
            _, ct = tex_cluster(x, y, "pavement", 2 if x < 15 else 1, s=79, scale=2, amt=0.36)
            c.P(x, y, "pavement", max(0, ct))

    # 3. Glowing Cyan Aurora Bind-Rune Glyphs (Algiz + Othala Nordic rune in >=2px teal/blue clusters!)
    # Outer cyan-blue aurora halo on stone bevels
    c.R(12, 16, 6, 17, "blue", 3)
    for y in range(17, 32):
        for x in range(13, 17):
            c.P(x, y, "pavement", 1 if (x + y) // 2 % 2 == 0 else 0)
    # Central vertical rune stave (2px wide, y=16..33) with stepped aurora cyan/azure energy nodes
    for y in range(16, 33):
        band = ((y - 16) // 4) % 3
        mat_s, t_s = ("teal", 5) if band == 0 else (("teal", 4) if band == 1 else ("blue", 5))
        c.R(14, y, 2, 1, mat_s, t_s)
    # Upper Algiz fork arms reaching up-left and up-right (2x2 stepped cyan clusters)
    c.R(11, 17, 2, 3, "teal", 5)
    c.R(12, 19, 2, 2, "teal", 4)
    c.R(17, 17, 2, 3, "teal", 4)
    c.R(16, 19, 2, 2, "blue", 5)
    # Mid diamond aurora crossbar arms
    c.R(11, 24, 3, 2, "teal", 5)
    c.R(16, 24, 3, 2, "blue", 5)
    c.R(12, 26, 2, 2, "blue", 4)
    c.R(16, 26, 2, 2, "teal", 4)
    # Lower rune chevron & glowing cyan light spill onto snow base
    c.R(12, 30, 6, 2, "teal", 4)
    c.R(13, 35, 5, 2, "teal", 3)

    # 4. Thick sunlit alpine snow cap crowning the monolith's 3/4 top plane + snow drifts at plinth base
    paint_snow_cap(c, 7, 4, 18, 7, lobes=((1, 5, 3), (7, 5, 4), (13, 4, 2)), seed=83)
    paint_snow_cap(c, 3, 34, 8, 4, lobes=((1, 4, 2),), seed=91)
    paint_snow_cap(c, 21, 35, 8, 3, lobes=((2, 4, 2),), seed=97)
    stamp_cluster(c, 9, 39, 7, 3, "moss", 3)
    c.R(10, 39, 4, 2, "moss", 4)

    polish_craft(c, protect_mats={"teal", "blue"})
    paint_foot_shadow(c, 4, 43, 24, h=2, seed=71)
    return c


TARGETS = (
    ("sn-w05-stump-snow-ring", build_stump_snow_ring),
    ("sn-w05-stump-icicle-root", build_stump_icicle_root),
    ("sn-w05-water-hotspring-pool", build_water_hotspring_pool),
    ("sn-w05-water-glacial-brook", build_water_glacial_brook),
    ("sn-w05-ruin-aurora-rune-stone", build_ruin_aurora_rune_stone),
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in TARGETS:
        canvas = builder(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
