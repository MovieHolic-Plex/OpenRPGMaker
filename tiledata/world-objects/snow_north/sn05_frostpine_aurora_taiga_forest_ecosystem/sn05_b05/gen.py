#!/usr/bin/env python3
"""SN05 Batch sn05_b05 generator (5 Snow North Frostpine & Aurora Taiga base props).

Sprites:
  1. sn-w05-bush-thorny-snow        (48x32, 3x2, formClass=A)
  2. sn-w05-rock-snow-boulder       (48x48, 3x3, formClass=B)
  3. sn-w05-rock-ice-crystal-cluster(48x48, 3x3, formClass=B)
  4. sn-w05-rock-mossy-erratic      (48x32, 3x2, formClass=B)
  5. sn-w05-log-snow-hollow         (48x32, 3x2, formClass=B)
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
    """Paint a stepped >=2px rounded pixel cluster (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            c.P(x + dx, y + dy, mat, t)


def thick_cane(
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
    """Sculpt a curved 2-5px 3D thorny cane, branch, or root with 45-deg top-left light."""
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
    """Sculpt a faceted 3/4 boulder mass with clear horizontal top plane, bevel, and strata."""
    smat = sec_mat or mat
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    dp = max(0, ft - 2)

    # 1. Horizontal 3/4 top plane (chamfered polygon with 3x2 stepped cluster texture)
    for dy in range(top_h):
        inset = 3 if (dy == 0 and w >= 14) else (2 if (dy in (0, top_h - 1) and w >= 9) else (1 if dy in (0, top_h - 1) else 0))
        rw = max(2, w - inset * 2)
        for dx in range(rw):
            px, py = x + inset + dx, y + dy
            bx, by = (px + seed) // 3, (py + seed) // 2
            use_sec = (h32(bx, by, seed + 5) % 4 == 0)
            m_use = smat if use_sec else mat
            _, ct = tex_cluster(px, py, m_use, tt, s=seed + 11, scale=3, amt=0.36)
            if dx < rw * 0.35 and dy < top_h * 0.6:
                ct = min(c.ramp_len(m_use) - 1, ct + 1)
            elif dx > rw * 0.75:
                ct = max(1, ct - 1)
            c.P(px, py, m_use, ct)

    # Sunlit top-left bevel & front rim catchlight
    if w >= 6 and top_h >= 3:
        stamp_cluster(c, x + 2, y + 1, max(2, w // 3), 2, mat, hi)
    for dx in range(1, max(2, w - 2)):
        tone = hi if dx < (w * 2) // 3 else tt
        c.P(x + dx, y + top_h - 1, mat, tone)

    # 2. Shaded 3/4 vertical front & side rock planes
    for dy in range(front_h):
        inset_l = 2 if (dy == front_h - 1 and w >= 12) else (1 if (dy >= front_h - 2 and w >= 6) else 0)
        inset_r = 2 if (dy >= front_h - 1 and w >= 10) else (1 if (dy >= front_h - 3 and w >= 7) else 0)
        rw = max(2, w - inset_l - inset_r)
        for dx in range(rw):
            px, py = x + inset_l + dx, y + top_h + dy
            fx = dx / max(1.0, float(rw - 1))
            bx, by = px // 3, py // 2
            use_sec = (h32(bx, by, seed + 29) % 4 == 0)
            m_use = smat if use_sec else mat
            base_t = (ft + 1) if fx < 0.28 else (ft if fx < 0.65 else sh)
            if dy >= front_h - 2:
                base_t = max(0, base_t - 1)
            _, ct = tex_cluster(px, py, m_use, base_t, s=seed + 37, scale=3, amt=0.35)
            c.P(px, py, m_use, max(0, min(c.ramp_len(m_use) - 1, ct)))

    # Overhang lip shadow right below top bevel + right-side core shadow facet
    if front_h >= 2:
        for dx in range(1, max(2, w - 2)):
            c.P(x + dx, y + top_h, smat, sh if dx < w // 2 else dp)
        rw_sh = max(2, w // 4)
        for dy in range(1, max(2, front_h - 1)):
            for dx in range(rw_sh):
                px, py = x + w - rw_sh - 1 + dx, y + top_h + dy
                if c.on(px, py):
                    _, ct = tex_cluster(px, py, smat, dp, s=seed + 53, scale=2, amt=0.32)
                    c.P(px, py, smat, max(0, ct))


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
    """Sculpt a thick 3/4 sunlit snow drift with stepped coolwhite/white clusters & cast shadow."""
    for dy in range(top_h):
        inset = 3 if (dy == 0 and w >= 16) else (2 if (dy in (0, top_h - 1) and w >= 10) else (1 if dy in (0, top_h - 1) else 0))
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

    # Scalloped overhanging front snow cornices (chunky 2-4px lobes)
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
        # Cast shadow immediately beneath snow cornice onto underlying rock/wood
        for dx in range(lw):
            px, py = x + lx + dx, y + top_h - 1 + lh
            g = c.get(px, py)
            if g is not None and g[0] not in ("white", "coolwhite", "ink"):
                c.P(px, py, g[0], max(0, min(1, g[1] - 2)))

    # Crisp cool-blue underside rim along non-lobed sections of snow front edge
    for dx in range(1, max(2, w - 1)):
        px, py = x + dx, y + top_h
        g_below = c.get(px, py)
        g_cur = c.get(px, py - 1)
        if g_cur and g_cur[0] in ("white", "coolwhite") and g_below and g_below[0] not in ("white", "coolwhite"):
            c.P(px, py - 1, "coolwhite", 2)
            c.P(px, py, g_below[0], max(0, min(1, g_below[1] - 2)))


def paint_lichen_patch(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, mat: str = "midori", bright: bool = True, seed: int = 3) -> None:
    """Paint a stepped 2-4px cluster patch of boreal reindeer lichen / moss."""
    for dy in range(h):
        in_l = 1 if (dy in (0, h - 1) and w >= 5) else 0
        in_r = 1 if (dy == h - 1 and w >= 4) else 0
        for dx in range(in_l, max(in_l + 2, w - in_r)):
            px, py = x + dx, y + dy
            bx, by = (px + seed) // 2, (py + seed) // 2
            v = h32(bx, by, seed + 41) % 4
            if dy == h - 1:
                c.P(px, py, "moss", 1)
            elif bright and dx < w // 2 and dy <= h // 2:
                c.P(px, py, mat, 5 if v >= 2 else 4)
            else:
                c.P(px, py, "moss" if v == 0 else mat, 3 if v >= 1 else 2)


def paint_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 13) -> None:
    """Paint a grounded 2px opaque contact shadow with 4-6px core/penumbra ink clusters (fl <= 0.03)."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                edge_penumbra = dx < inset + 3 or dx >= w - inset - 3 or (dy == h - 1 and (dx // 5 + seed) % 2 == 0)
                tone = 1 if (edge_penumbra or ((dx + seed) // 6) % 3 == 0) else 0
                c.P(px, py, "ink", tone)


def polish_craft(c: MaterialCanvas, *, protect_mats: set[str] | None = None) -> None:
    """Eliminate 1px isolated confetti, apply 45-deg top-left sel-out, and cap flat_rect_ratio <= 0.04."""
    prot = protect_mats or set()
    # 1. Remove isolated 1px single-tone confetti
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

    # 2. Directional selective outlining (sunlit top-left stays open; bottom-right grounded)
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

    # 3. Break up any overly large solid single-color rectangle so fl <= 0.04
    for step_seed in range(6):
        opaque = sum(1 for y in range(c.h) for x in range(c.w) if c.on(x, y))
        if opaque == 0:
            break
        budget = max(6, int(opaque * 0.036))
        # Scan horizontal/vertical blocks of identical (mat, tone)
        changed = False
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(0, c.h - 1, 2):
            for x in range(0, c.w - 2, 3):
                g0 = snap[y][x]
                if g0 is None or g0[0] == "ink":
                    continue
                # Check if surrounding 6x4 region is heavily uniform
                same = 0
                for yy in range(max(0, y - 2), min(c.h, y + 4)):
                    for xx in range(max(0, x - 2), min(c.w, x + 5)):
                        if snap[yy][xx] == g0:
                            same += 1
                if same > budget:
                    mat, tone = g0
                    n = c.ramp_len(mat)
                    nt = tone - 1 if tone > 1 else min(n - 1, tone + 1)
                    if ((x // 3 + y // 2 + step_seed) % 2 == 0):
                        for dy in range(2):
                            for dx in range(2):
                                if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] == g0:
                                    c.P(x + dx, y + dy, mat, nt)
                                    changed = True
        if not changed:
            break


def build_bush_thorny_snow(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-bush-thorny-snow (48x32): 3/4 darkwood thorny bramble coil topped with sculpted snow drifts."""
    c = MaterialCanvas(48, 32, ramps)

    # Deep interior shaded bramble hollow & hardy dark boreal twig pockets
    stamp_cluster(c, 8, 12, 32, 13, "darkwood", 0)
    stamp_cluster(c, 5, 15, 15, 11, "darkwood", 1)
    stamp_cluster(c, 28, 15, 15, 11, "darkwood", 0)
    stamp_cluster(c, 12, 10, 24, 10, "foliage", 1)
    stamp_cluster(c, 10, 14, 12, 8, "foliage", 2)
    stamp_cluster(c, 26, 14, 11, 8, "foliage", 1)

    # Sweeping 3D intertwined thorny bramble coils (thick 2-4px arched canes)
    canes = [
        [(3, 25, 3), (8, 16, 4), (17, 11, 4), (27, 15, 3), (34, 25, 3)],
        [(11, 27, 4), (16, 18, 4), (26, 11, 4), (37, 14, 4), (44, 24, 3)],
        [(5, 21, 3), (14, 23, 3), (24, 19, 4), (35, 22, 3), (42, 27, 3)],
        [(8, 12, 3), (18, 8, 4), (30, 9, 4), (39, 17, 3)],
        [(14, 27, 3), (21, 16, 3), (30, 26, 3)],
    ]
    for idx, pts in enumerate(canes):
        thick_cane(
            c,
            pts,
            "cedar" if idx % 2 == 0 else "wood",
            "wood",
            "darkwood",
            lit_t=4 if idx < 3 else 3,
            mid_t=3 if idx < 2 else 2,
            shd_t=1,
        )

    # Chunky 2px thorn spurs & crimson winter rosehip clusters tucked among brambles
    thorns = [(4, 19), (7, 24), (13, 21), (20, 24), (28, 21), (36, 24), (43, 20), (41, 14)]
    for tx, ty in thorns:
        c.R(tx, ty, 2, 2, "cedar", 5 if tx < 25 else 3)
    hips = [(10, 19, 4), (19, 16, 5), (31, 18, 3), (25, 23, 4), (38, 21, 3)]
    for hx, hy, ht in hips:
        c.R(hx, hy, 3, 2, "red", ht)
        c.P(hx + 2, hy + 1, "maple", 1)

    # Hardy frosted spruce/pine sprig tufts at base corners
    stamp_cluster(c, 4, 23, 6, 4, "foliage", 3)
    c.R(5, 23, 3, 2, "foliage", 4)
    stamp_cluster(c, 37, 23, 6, 4, "foliage", 2)

    # Sculpted 3/4 snow drift pillows crowning the coiled bramble ridges
    paint_snow_cap(c, 12, 4, 22, 6, lobes=((2, 6, 3), (9, 6, 4), (16, 4, 2)), seed=11)
    paint_snow_cap(c, 4, 10, 13, 5, lobes=((1, 5, 3), (7, 4, 2)), seed=23)
    paint_snow_cap(c, 30, 9, 13, 5, lobes=((2, 5, 3), (8, 4, 2)), seed=37)
    # Small ground snow drift tucked at front-left root
    stamp_cluster(c, 7, 25, 7, 3, "coolwhite", 4)
    c.R(8, 25, 4, 2, "white", 5)

    polish_craft(c, protect_mats={"red"})
    paint_foot_shadow(c, 5, 28, 38, h=2, seed=11)
    return c


def build_rock_snow_boulder(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-rock-snow-boulder (48x48): Massive 3/4 faceted cold-slate boulder crowned with sunlit snow drift."""
    c = MaterialCanvas(48, 48, ramps)

    # Multi-mass 3/4 Nordic cold-slate & granite boulder filling all 9 16x16 cells cleanly
    # Rear-right & rear-left high shoulder crags
    sculpt_rock_lobe(c, 25, 7, 19, 8, 15, "ibushi", sec_mat="kuro", tt=5, ft=3, seed=13)
    sculpt_rock_lobe(c, 5, 6, 25, 9, 16, "stone", sec_mat="ibushi", tt=5, ft=3, seed=29)

    # Broad main central-left & right faceted boulder body
    sculpt_rock_lobe(c, 3, 16, 19, 8, 17, "stone", sec_mat="pavement", tt=5, ft=3, seed=41)
    sculpt_rock_lobe(c, 26, 17, 19, 7, 17, "kuro", sec_mat="ibushi", tt=4, ft=2, seed=53)
    sculpt_rock_lobe(c, 11, 18, 24, 8, 18, "ibushi", sec_mat="stone", tt=5, ft=3, seed=67)

    # Lower staggered toe boulders (left-front at y=42, right-front at y=41)
    sculpt_rock_lobe(c, 4, 31, 13, 5, 7, "pavement", sec_mat="stone", tt=4, ft=2, seed=79)
    sculpt_rock_lobe(c, 31, 30, 13, 5, 7, "kuro", sec_mat="pavement", tt=3, ft=1, seed=89)

    # Chiseled diagonal cold-slate fracture crevices & sunlit facet ridges (2-3px wide)
    c.R(21, 25, 2, 13, "kuro", 0)
    c.R(22, 33, 2, 9, "kuro", 0)
    c.R(18, 26, 3, 9, "stone", 4)
    c.R(13, 29, 2, 10, "kuro", 1)
    c.R(31, 24, 2, 11, "kuro", 0)

    # Thick sunlit 3/4 alpine snow crown + secondary shelf snow drifts
    paint_snow_cap(c, 6, 3, 34, 10, lobes=((2, 8, 4), (12, 9, 5), (23, 7, 3)), seed=17)
    paint_snow_cap(c, 3, 15, 15, 6, lobes=((2, 6, 3), (9, 5, 2)), seed=31)
    paint_snow_cap(c, 28, 16, 15, 5, lobes=((3, 6, 3), (10, 4, 2)), seed=47)

    # Hardy taiga moss/lichen patch in sheltered front-left rock pocket + base snow bank
    paint_lichen_patch(c, 7, 34, 8, 4, mat="moss", bright=True, seed=61)
    paint_snow_cap(c, 15, 39, 13, 4, lobes=((2, 6, 2),), seed=73)

    polish_craft(c)
    paint_foot_shadow(c, 5, 43, 38, h=2, seed=23)
    return c


def draw_ice_prism(
    c: MaterialCanvas,
    bx: int,
    by: int,
    w: int,
    h: int,
    tilt: int,
    *,
    bright: bool = True,
    seed: int = 1,
) -> None:
    """Sculpt a 3/4 hexagonal translucent cyan-blue glacial ice crystal prism."""
    top_h = max(3, w // 2)
    for dy in range(h):
        prog = dy / max(1.0, float(h - 1))
        shift = int(round(tilt * (1.0 - prog)))
        # Taper slightly near crystal apex
        taper = 2 if dy == 0 and w >= 7 else (1 if dy <= 1 and w >= 5 else 0)
        rw = max(3, w - taper * 2)
        x0 = bx + shift + taper
        py = by - h + 1 + dy
        for dx in range(rw):
            px = x0 + dx
            fx = dx / max(1.0, float(rw - 1))
            if dy < top_h:
                # 3/4 oblique crystal termination cap facet!
                if fx < 0.45:
                    c.P(px, py, "white" if bright else "coolwhite", 6 if bright else 5)
                elif fx < 0.78:
                    c.P(px, py, "glass", 6)
                else:
                    c.P(px, py, "teal", 4)
            else:
                # 3 distinct vertical prism faces: sunlit cyan-white left, mid teal-glass center, deep azure right
                bx_c, by_c = (px + seed) // 2, (py + seed) // 3
                glint = (h32(bx_c, by_c, seed + 13) % 5 == 0)
                if fx < 0.34:
                    c.P(px, py, "coolwhite" if glint else "glass", 5 if bright else 4)
                elif fx < 0.68:
                    c.P(px, py, "teal" if glint else "glass", 4 if dy < h * 0.65 else 3)
                else:
                    c.P(px, py, "blue", 3 if dy < h * 0.5 else (2 if fx < 0.88 else 1))
        # Crisp specular ridge line separating left & center crystal faces
        if rw >= 5 and dy >= top_h:
            c.P(x0 + rw // 3, py, "white" if (dy < h * 0.6 and bright) else "glass", 6)


def build_rock_ice_crystal_cluster(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-rock-ice-crystal-cluster (48x48): 3/4 dark granite outcrop sprouting cyan-blue glacial ice prisms."""
    c = MaterialCanvas(48, 48, ramps)

    # Craggy dark fjord granite cradle base (lower-mid 3/4 rock shelves)
    sculpt_rock_lobe(c, 5, 20, 17, 7, 14, "kuro", sec_mat="ibushi", tt=4, ft=2, seed=11)
    sculpt_rock_lobe(c, 26, 21, 18, 7, 14, "kuro", sec_mat="pavement", tt=4, ft=2, seed=23)
    sculpt_rock_lobe(c, 11, 24, 26, 7, 13, "ibushi", sec_mat="kuro", tt=4, ft=2, seed=37)

    # Rear & tall central translucent cyan-blue glacial ice crystal spires
    draw_ice_prism(c, 11, 25, 8, 19, tilt=-4, bright=True, seed=101)
    draw_ice_prism(c, 28, 26, 8, 18, tilt=4, bright=False, seed=102)
    draw_ice_prism(c, 19, 27, 10, 24, tilt=-1, bright=True, seed=103)
    # Flanking lower-angle crystal shards sprouting left & right
    draw_ice_prism(c, 5, 30, 7, 13, tilt=-4, bright=True, seed=104)
    draw_ice_prism(c, 35, 31, 7, 13, tilt=4, bright=False, seed=105)
    draw_ice_prism(c, 16, 33, 7, 11, tilt=-2, bright=True, seed=106)
    draw_ice_prism(c, 25, 33, 7, 10, tilt=2, bright=True, seed=107)

    # Foreground dark granite collar boulders clamping around crystal bases + snow cushions
    sculpt_rock_lobe(c, 4, 31, 14, 5, 7, "kuro", sec_mat="ibushi", tt=4, ft=2, seed=59)
    sculpt_rock_lobe(c, 30, 31, 14, 5, 7, "kuro", sec_mat="pavement", tt=3, ft=1, seed=71)
    sculpt_rock_lobe(c, 16, 34, 16, 4, 6, "ibushi", sec_mat="kuro", tt=4, ft=2, seed=83)

    # Frosted snow & rime-ice collars where prisms erupt from dark granite
    paint_snow_cap(c, 4, 30, 12, 4, lobes=((2, 5, 2),), seed=91)
    paint_snow_cap(c, 31, 30, 12, 4, lobes=((3, 5, 2),), seed=97)
    stamp_cluster(c, 18, 32, 12, 3, "glass", 5)
    c.R(19, 32, 6, 2, "coolwhite", 5)

    polish_craft(c)
    paint_foot_shadow(c, 5, 43, 38, h=2, seed=23)
    return c


def build_rock_mossy_erratic(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-rock-mossy-erratic (48x32): 3/4 rounded glacial boulder with olive reindeer lichen and snow cap."""
    c = MaterialCanvas(48, 32, ramps)

    # Rounded ice-age glacial erratic dome + companion cobble on right
    sculpt_rock_lobe(c, 4, 5, 31, 10, 13, "stone", sec_mat="concrete", tt=5, ft=3, seed=19)
    sculpt_rock_lobe(c, 29, 12, 15, 6, 10, "pavement", sec_mat="stone", tt=4, ft=2, seed=33)
    sculpt_rock_lobe(c, 10, 13, 23, 6, 9, "concrete", sec_mat="stone", tt=5, ft=3, seed=47)

    # Rounded glacial striation bands across boulder front
    c.R(10, 21, 11, 2, "pavement", 2)
    c.R(23, 22, 8, 2, "pavement", 1)
    c.R(29, 17, 2, 9, "kuro", 1)

    # Olive-sage & pale-mint reindeer lichen mats blanketing lower shoulders & crevices
    paint_lichen_patch(c, 21, 9, 12, 6, mat="midori", bright=True, seed=51)
    paint_lichen_patch(c, 6, 15, 11, 5, mat="midori", bright=True, seed=63)
    paint_lichen_patch(c, 31, 13, 10, 4, mat="moss", bright=False, seed=75)
    paint_lichen_patch(c, 16, 22, 11, 4, mat="midori", bright=True, seed=87)
    # Pale straw-mint Cladonia lichen tufts (>=2x2 clusters)
    c.R(23, 10, 4, 2, "straw", 4)
    c.R(8, 16, 4, 2, "midori", 6)

    # Sculpted sunlit snow cap crowning the upper-left erratic dome + right cobble cap
    paint_snow_cap(c, 6, 3, 21, 7, lobes=((2, 6, 3), (9, 6, 4), (16, 4, 2)), seed=27)
    paint_snow_cap(c, 31, 10, 10, 4, lobes=((2, 4, 2),), seed=39)

    polish_craft(c)
    paint_foot_shadow(c, 5, 28, 39, h=2, seed=37)
    return c


def build_log_snow_hollow(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-log-snow-hollow (48x32): Fallen 3/4 dark cedar log blanketed in snow with warm sheltered hollow end."""
    c = MaterialCanvas(48, 32, ramps)

    # Fallen 3/4 cedar trunk spanning x=3..44, y=7..27 (slight 3/4 diagonal from back-left to front-right hollow mouth)
    for col in range(3, 40):
        u = (col - 3) / 36.0
        yc = int(round(16 + u * 3.0))
        ry = 7
        for dy in range(-ry, ry + 1):
            py = yc + dy
            ny = dy / float(ry)
            bx, by = col // 4, (py + col // 5) // 2
            bark_var = (h32(bx, by, 71) % 3) - 1
            if ny < -0.35:
                # 3/4 horizontal upper bark back (mostly under snow, visible at crevices)
                c.P(col, py, "cedar", max(2, min(5, 4 + bark_var)))
            elif ny < 0.25:
                # Mid bark furrow strip
                c.P(col, py, "wood", max(1, min(5, 3 + bark_var)))
            elif ny < 0.72:
                # Lower shaded cylinder belly
                c.P(col, py, "darkwood", max(1, min(4, 2 + bark_var)))
            else:
                c.P(col, py, "darkwood", 0)

    # Broken cedar root/branch stub on upper-left end (occupying top-left cell cleanly!)
    thick_cane(c, [(8, 12, 5), (5, 7, 4), (4, 4, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_cane(c, [(6, 20, 4), (3, 24, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 3/4 oblique open hollow mouth on front-right end (cx=38, cy=19, rx=6, ry=7)
    for dy in range(-7, 8):
        for dx in range(-6, 7):
            nx, ny = dx / 6.0, dy / 7.0
            d2 = nx * nx + ny * ny
            px, py = 38 + dx, 19 + dy
            if d2 <= 1.05:
                if d2 >= 0.56:
                    # 2-3px thick warm cedar sapwood & bark ring bevel!
                    lit_rim = (-0.6 * nx - 0.7 * ny) > 0.0
                    c.P(px, py, "cha" if lit_rim else "floorwood", 6 if lit_rim else 3)
                else:
                    # Sheltered warm dark hollow interior receding inward-left
                    if ny > 0.25:
                        # Cozy dry straw & warm earth bedding inside hollow floor!
                        c.P(px, py, "straw" if dx > -1 else "earth", 4 if dy > 2 else 2)
                    elif nx < -0.15:
                        c.P(px, py, "wood", 1)
                    else:
                        c.P(px, py, "darkwood", 1 if dy < 0 else 2)

    # Outer bark collar wrapping left edge of the cut ring
    for dy in range(-6, 7):
        c.P(32, 19 + dy, "darkwood", 1)

    # Moss cushions along damp lower bark & thick sculpted snow blanket along log spine
    paint_lichen_patch(c, 13, 20, 9, 4, mat="moss", bright=True, seed=19)
    paint_lichen_patch(c, 25, 22, 7, 4, mat="midori", bright=False, seed=29)

    paint_snow_cap(c, 5, 6, 33, 8, lobes=((2, 7, 4), (11, 8, 4), (21, 7, 3), (28, 4, 2)), seed=43)
    # Snow tuft perched on upper-right hollow brow & front snow drift
    paint_snow_cap(c, 33, 9, 10, 4, lobes=((3, 5, 2),), seed=57)
    stamp_cluster(c, 7, 25, 9, 3, "coolwhite", 4)
    c.R(8, 25, 5, 2, "white", 5)

    polish_craft(c)
    paint_foot_shadow(c, 4, 27, 40, h=2, seed=53)
    return c


TARGETS = (
    ("sn-w05-bush-thorny-snow", build_bush_thorny_snow),
    ("sn-w05-rock-snow-boulder", build_rock_snow_boulder),
    ("sn-w05-rock-ice-crystal-cluster", build_rock_ice_crystal_cluster),
    ("sn-w05-rock-mossy-erratic", build_rock_mossy_erratic),
    ("sn-w05-log-snow-hollow", build_log_snow_hollow),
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
