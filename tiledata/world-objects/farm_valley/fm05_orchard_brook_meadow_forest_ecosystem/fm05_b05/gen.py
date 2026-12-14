#!/usr/bin/env python3
"""FM05 fm05_b05 generator: Orchard & Pasture Briar, Boulders, Mushroom Log & Chopping Stump.

Sprites (5):
  - fm-w05-bush-wild-rose       (48x32, 3x2, formClass=A)
  - fm-w05-rock-pasture-boulder (48x32, 3x2, formClass=B)
  - fm-w05-rock-brook-ledge     (48x32, 3x2, formClass=B)
  - fm-w05-log-oyster-mushroom  (48x32, 3x2, formClass=B)
  - fm-w05-stump-woodcutter     (32x32, 2x2, formClass=B)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped >=2x2 chamfered cluster block (never 1px confetti)."""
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
    """Sculpt a curved 2-5px 3D cane, root, or frond rib with 45-deg top-left lighting."""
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
                if frac <= 0.34:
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
    accent_mat: str | None = None,
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt a multi-tufted 3D foliage lobe with serrated tufts & 45-deg top-left light."""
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
            mask.add((x, cy + row))

    n_tabs = max(6, (rx + ry) // 2 + 1)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.08
        tx = int(round(cx + math.cos(ang) * (rx - 0.4)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.4)))
        tw, th = 3 + (h32(k, 4, seed) % 2), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                mask.add((tx - tw // 2 + dx, ty - th // 2 + dy))

    for (x, y) in mask:
        for ox, oy in ((0, 1), (1, 1), (0, 2)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in ("foliage", "green", "moss", "lawn", "midori"):
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.16
        lit = -0.55 * nx - 0.78 * ny + cj
        use_sec = (h32(bx, by, seed + 31) % 3 == 0)
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.50 or lit < -0.42:
            t = min(rmax, shd_t)
        elif lit < -0.06:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    for ox, oy, fw, fh, ft, fmat in (
        (-rx // 2, -ry // 2, 3, 2, top_t, main_mat),
        (-1, -ry + 1, 4, 2, top_t, accent_mat or main_mat),
        (2, -ry // 2 + 1, 3, 2, max(mid_t, top_t - 1), sec_mat),
        (-rx // 2 + 1, 0, 4, 2, mid_t + 1, main_mat),
    ):
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if (fx + dx, fy + dy) in mask:
                    c.P(fx + dx, fy + dy, fmat, tone)


def sculpt_rock_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str,
    *,
    warm_mat: str | None = None,
    tt: int = 5,
    ft: int = 2,
    seed: int = 1,
) -> None:
    """Sculpt a faceted 3/4 boulder lobe with clear horizontal top plane, bevel, and strata."""
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    dp = max(0, ft - 2)

    for dy in range(top_h):
        inset_l = 2 if (dy == 0 and w >= 8) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        inset_r = 2 if (dy == 0 and w >= 7) else (1 if (dy == 1 and w >= 9) else 0)
        for dx in range(inset_l, max(inset_l + 2, w - inset_r)):
            wx, wy = x + dx, y + dy
            use_warm = warm_mat is not None and (h32(wx // 4, wy // 2, seed + 5) % 4 == 0)
            m_cur = warm_mat if use_warm else mat
            t_base = min(c.ramp_len(m_cur) - 2, tt)
            _, t = tex_cluster(wx, wy, m_cur, t_base, s=seed + 13, scale=3, amt=0.32)
            c.P(wx, wy, m_cur, max(1, min(c.ramp_len(m_cur) - 1, t)))

    if w >= 6 and top_h >= 3:
        stamp_pad(c, x + 2, y + 1, max(3, (w * 2) // 5), max(2, top_h // 2), mat, hi)
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), mat, hi)

    for dy in range(front_h):
        inset_l = 1 if (dy == front_h - 1 and w >= 6) else 0
        inset_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        base_t = sh if dy >= front_h - 2 else ft
        for dx in range(inset_l, max(inset_l + 2, w - inset_r)):
            wx, wy = x + dx, y + top_h + dy
            rt_bias = -1 if dx >= (w * 2) // 3 else 0
            use_warm = warm_mat is not None and (h32(wx // 4, wy // 3, seed + 29) % 4 == 0)
            m_cur = warm_mat if use_warm else mat
            tb = max(1, min(c.ramp_len(m_cur) - 2, base_t + rt_bias))
            _, t = tex_cluster(wx, wy, m_cur, tb, s=seed + 37, scale=3, amt=0.34)
            c.P(wx, wy, m_cur, max(0, min(c.ramp_len(m_cur) - 1, t)))

    if front_h >= 2:
        c.HL(x + 1, y + top_h, max(2, w - 2), mat, sh)
        rw = max(2, w // 4)
        for dy in range(1, max(2, front_h - 1)):
            for dx in range(rw):
                px, py = x + w - rw - 1 + dx, y + top_h + dy
                if c.on(px, py):
                    c.P(px, py, mat, dp if (dx + dy) % 3 != 0 else sh)


def paint_moss_blanket(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 1) -> None:
    """Paint a thick 3/4 velvet moss cushion with multi-tone 3px clusters and overhang shadow."""
    for dy in range(h):
        inset = 1 if (dy in (0, h - 1) and w >= 5) else 0
        for dx in range(inset, max(inset + 2, w - inset)):
            wx, wy = x + dx, y + dy
            use_fol = (h32(wx // 3, wy // 2, seed) % 3 == 0)
            mat = "foliage" if use_fol else "moss"
            base = 4 if (dy < h // 2 and dx < (w * 3) // 5) else (3 if dy < h - 1 else 2)
            _, t = tex_cluster(wx, wy, mat, base, s=seed + 11, scale=3, amt=0.30)
            c.P(wx, wy, mat, max(1, min(c.ramp_len(mat) - 1, t)))
    stamp_pad(c, x + 1, y, max(2, w // 3), 2, "moss", 5)
    for dx in range(1, max(3, w - 1)):
        if c.on(x + dx, y + h):
            c.P(x + dx, y + h, "foliage", 1 if (dx // 3) % 2 == 0 else 2)


def paint_wild_rose_bloom(c: MaterialCanvas, x: int, y: int, *, large: bool = True) -> None:
    """Paint a chunky 3/4 pink-red wild rose blossom with golden center (zero 1px noise)."""
    if large:
        c.HL(x + 1, y, 3, "pink", 5)
        c.HL(x, y + 1, 2, "pink", 5)
        c.HL(x + 2, y + 1, 2, "yellow", 5)
        c.P(x + 4, y + 1, "pink", 4)
        c.P(x, y + 2, "pink", 4)
        c.HL(x + 1, y + 2, 2, "yellow", 4)
        c.HL(x + 3, y + 2, 2, "red", 4)
        c.HL(x + 1, y + 3, 2, "pink", 3)
        c.HL(x + 3, y + 3, 2, "red", 3)
        c.HL(x + 1, y + 4, 3, "red", 2)
    else:
        c.HL(x + 1, y, 2, "pink", 5)
        c.P(x, y + 1, "pink", 4)
        c.HL(x + 1, y + 1, 2, "yellow", 5)
        c.P(x + 3, y + 1, "red", 4)
        c.HL(x, y + 2, 2, "pink", 3)
        c.HL(x + 2, y + 2, 2, "red", 3)
        c.HL(x + 1, y + 3, 2, "red", 2)


def paint_daisy(c: MaterialCanvas, x: int, y: int) -> None:
    """Paint a crisp 4x4 3/4 white-and-yellow meadow daisy."""
    c.HL(x + 1, y, 2, "white", 6)
    c.P(x, y + 1, "white", 6)
    c.HL(x + 1, y + 1, 2, "yellow", 5)
    c.P(x + 3, y + 1, "cream", 5)
    c.P(x, y + 2, "cream", 5)
    c.P(x + 1, y + 2, "yellow", 4)
    c.HL(x + 2, y + 2, 2, "cream", 4)
    c.HL(x + 1, y + 3, 2, "cream", 3)


def paint_oyster_cluster(c: MaterialCanvas, x: int, y: int, w: int, *, tan_tint: bool = False) -> None:
    """Paint a tiered 3/4 fan-shaped oyster mushroom shelf cluster (cream/kinari/straw/cedar)."""
    cap_mat = "straw" if tan_tint else "cream"
    mid_mat = "kinari"
    top_t = 5 if tan_tint else 6
    c.HL(x + 1, y, max(2, w - 2), cap_mat, top_t)
    c.HL(x, y + 1, max(3, w - 1), cap_mat, top_t - 1)
    c.P(x + w - 1, y + 1, mid_mat, 4)
    c.HL(x, y + 2, max(2, w // 2), mid_mat, 4)
    c.HL(x + w // 2, y + 2, max(2, w - w // 2), "cedar", 5)
    c.HL(x + 1, y + 3, max(2, w - 2), "cedar", 3)
    if c.on(x + 1, y + 4):
        c.HL(x + 1, y + 4, max(2, w - 2), "wood", 1)


def clustered_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 1) -> None:
    """Paint a grounded 2px opaque shadow modulated across ink/stone tones so no oversized flat rect forms."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                band = ((dx + seed) // 4 + dy) % 3
                mat, tone = ("ink", 0) if band == 0 else (("ink", 1) if band == 1 else ("pavement", 0))
                c.P(px, py, mat, tone)


def polish_canvas(c: MaterialCanvas, *, soft_decal: bool = False) -> None:
    """Eliminate 1px isolated speckles and apply directional bottom-right sel-out."""
    for _ in range(3):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None:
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
    cx_mid, cy_mid = c.w * 0.50, c.h * 0.52
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] == "ink":
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if dn_e or (rt_e and not up_e and y >= cy_mid - 1):
                floor_t = 1 if (soft_decal or (x // 3) % 2 == 0) else 0
                c.P(x, y, mat, min(tone, floor_t))
            elif rt_e and not up_e:
                c.P(x, y, mat, min(tone, max(1, tone - 1)))
            elif (up_e or lf_e) and tone >= c.ramp_len(mat) - 1 and (x > cx_mid + 3 or y > cy_mid):
                c.P(x, y, mat, max(2, tone - 1))

    # Final pass: remove any 1px singletons introduced on edges
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None:
                continue
            orth = [
                snap[y + dy][x + dx]
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
            ]
            if len(orth) >= 3 and cur not in orth:
                best = max(set(orth), key=orth.count)
                c.P(x, y, best[0], best[1])


def build_bush_wild_rose(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-bush-wild-rose (48x32): 3/4 arching green briar bush with pink-red wild roses."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Rear shaded briar foliage & arching thorny canes reaching across all 3x2 cells
    sculpt_tuft_lobe(c, 13, 14, 9, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=1, seed=11)
    sculpt_tuft_lobe(c, 35, 15, 9, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=12)
    thick_limb(c, [(17, 25, 3), (9, 19, 3), (3, 14, 2)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(31, 25, 3), (39, 19, 3), (45, 15, 2)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(21, 27, 4), (20, 20, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(27, 27, 4), (29, 20, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Outer arching briar leaf sprays at cane tips
    stamp_pad(c, 2, 12, 5, 3, "foliage", 5)
    stamp_pad(c, 3, 14, 4, 2, "green", 3)
    stamp_pad(c, 41, 13, 5, 3, "foliage", 4)
    stamp_pad(c, 42, 15, 4, 2, "green", 2)

    # 2. Multi-lobed 3/4 briar shrub volume (sunlit top-left to shaded lower-right)
    sculpt_tuft_lobe(c, 10, 21, 8, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=21)
    sculpt_tuft_lobe(c, 38, 22, 8, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=22)
    sculpt_tuft_lobe(c, 24, 22, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=23)

    sculpt_tuft_lobe(c, 16, 11, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=24)
    sculpt_tuft_lobe(c, 32, 12, 9, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=25)
    sculpt_tuft_lobe(c, 24, 9, 9, 5, main_mat="foliage", sec_mat="moss", accent_mat="green", top_t=6, mid_t=4, shd_t=2, seed=26)

    # Visible thorny stem notches & fallen petals at base
    c.R(18, 26, 3, 3, "wood", 2)
    c.VL(18, 26, 3, "cedar", 4)
    c.R(28, 26, 3, 3, "darkwood", 2)

    # 3. Pink-red 3/4 wild rose blooms & rosebuds distributed organically across the arching dome
    paint_wild_rose_bloom(c, 11, 8, large=True)
    paint_wild_rose_bloom(c, 22, 6, large=True)
    paint_wild_rose_bloom(c, 32, 10, large=True)
    paint_wild_rose_bloom(c, 7, 17, large=True)
    paint_wild_rose_bloom(c, 19, 17, large=True)
    paint_wild_rose_bloom(c, 36, 18, large=False)
    paint_wild_rose_bloom(c, 28, 20, large=False)
    # Tight rosebuds on outer canes
    for bx, by in ((4, 11), (41, 12), (14, 23)):
        c.HL(bx, by, 2, "pink", 5)
        c.HL(bx, by + 1, 2, "red", 4)
        c.HL(bx, by + 2, 2, "foliage", 3)

    polish_canvas(c)
    clustered_foot_shadow(c, 5, 27, 12, h=2, seed=3)
    clustered_foot_shadow(c, 15, 28, 19, h=2, seed=7)
    clustered_foot_shadow(c, 32, 27, 11, h=2, seed=11)
    return c


def build_rock_pasture_boulder(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-rock-pasture-boulder (48x32): 3/4 warm grey-brown fieldstone boulder with moss & daisies."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Rear & right shoulder warm grey-brown fieldstone boulders (clear 3/4 top planes)
    sculpt_rock_34(c, 26, 5, 18, 6, 10, "flagstone", warm_mat="earth", tt=4, ft=2, seed=17)
    sculpt_rock_34(c, 4, 11, 14, 5, 10, "stone", warm_mat="soil", tt=5, ft=3, seed=29)

    # 2. Dominant central-left pasture fieldstone slab (8px horizontal 3/4 top plane + 12px front face)
    sculpt_rock_34(c, 10, 4, 23, 8, 13, "stone", warm_mat="earth", tt=5, ft=3, seed=41)
    # Diagonal strata split & stepped front cobbles
    c.R(22, 13, 2, 9, "flagstone", 0)
    c.VL(24, 13, 8, "stone", 4)
    sculpt_rock_34(c, 30, 15, 15, 5, 8, "stone", warm_mat="soil", tt=4, ft=2, seed=53)
    sculpt_rock_34(c, 14, 19, 15, 4, 6, "flagstone", warm_mat="soil", tt=4, ft=2, seed=67)

    # 3. Velvet green moss cushions blanketing the 3/4 boulder top shelf & right saddle
    paint_moss_blanket(c, 12, 3, 17, 6, seed=71)
    paint_moss_blanket(c, 28, 6, 11, 5, seed=83)
    paint_moss_blanket(c, 5, 11, 8, 4, seed=97)
    # Grass tufts hugging base crevices
    stamp_pad(c, 9, 24, 6, 4, "foliage", 3)
    stamp_pad(c, 10, 23, 4, 2, "green", 4)
    stamp_pad(c, 29, 25, 6, 3, "foliage", 2)
    stamp_pad(c, 30, 24, 4, 2, "green", 4)

    # 4. Crisp 3/4 white-and-yellow meadow daisies blooming atop moss cushions
    paint_daisy(c, 14, 3)
    paint_daisy(c, 21, 5)
    paint_daisy(c, 32, 6)
    paint_daisy(c, 11, 22)

    polish_canvas(c)
    clustered_foot_shadow(c, 4, 26, 13, h=2, seed=5)
    clustered_foot_shadow(c, 14, 28, 18, h=2, seed=9)
    clustered_foot_shadow(c, 30, 27, 15, h=2, seed=13)
    return c


def paint_fern_frond(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    mat_hi: str = "green",
    mat_lo: str = "foliage",
    bright: bool = True,
) -> None:
    """Paint a crisp 3/4 arching pasture/streamside fern frond with paired 2px pinnae."""
    t_hi = 5 if bright else 4
    t_mid = 4 if bright else 3
    t_shd = 2 if bright else 1
    for i, (px, py) in enumerate(pts):
        c.HL(px, py, 2, mat_hi if i < len(pts) - 1 else mat_lo, t_hi if i <= 2 else t_mid)
        if i % 2 == 1 and i < len(pts) - 1:
            c.HL(px - 1, py + 1, 2, mat_hi, t_mid)
            c.HL(px + 1, py + 1, 2, mat_lo, t_shd)
        else:
            c.HL(px, py + 1, 2, mat_lo, t_shd)


def build_rock_brook_ledge(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-rock-brook-ledge (48x32): 3/4 smooth rounded river stones nestled with ferns."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Rear fern sprays arching behind smooth cool river boulders
    paint_fern_frond(c, [(17, 7), (14, 5), (11, 4), (8, 4), (5, 5)], bright=True)
    paint_fern_frond(c, [(25, 7), (28, 5), (31, 4), (35, 4), (38, 6)], bright=False)

    # 2. Smooth rounded 3/4 river boulders & water-worn cobbles (ibushi, kawara, stone, concrete)
    sculpt_rock_34(c, 4, 8, 18, 7, 9, "ibushi", warm_mat="stone", tt=5, ft=3, seed=19)
    sculpt_rock_34(c, 26, 7, 18, 6, 9, "kawara", warm_mat="ibushi", tt=5, ft=3, seed=31)
    # Wet river-polished specular glints on 3/4 horizontal stone tops
    stamp_pad(c, 7, 9, 6, 3, "ibushi", 7)
    stamp_pad(c, 29, 8, 6, 2, "kawara", 7)

    # Damp dark crevice pocket between upper stones + arching mid-ground fern rosette
    c.R(19, 12, 9, 8, "kawara", 1)
    paint_moss_blanket(c, 16, 11, 13, 4, seed=43)
    paint_fern_frond(c, [(21, 13), (17, 11), (13, 11), (9, 12), (6, 14)], bright=True)
    paint_fern_frond(c, [(23, 13), (27, 11), (31, 11), (35, 12), (39, 14)], bright=True)
    paint_fern_frond(c, [(22, 14), (21, 11), (21, 8), (22, 5)], bright=True)

    # 3. Foreground staggered smooth rounded river cobbles + damp water-moss pads
    sculpt_rock_34(c, 3, 18, 14, 4, 6, "concrete", warm_mat="stone", tt=5, ft=3, seed=59)
    sculpt_rock_34(c, 15, 17, 16, 5, 7, "stone", warm_mat="ibushi", tt=5, ft=3, seed=71)
    sculpt_rock_34(c, 30, 17, 15, 5, 6, "ibushi", warm_mat="kawara", tt=5, ft=2, seed=83)
    stamp_pad(c, 18, 18, 5, 2, "coolwhite", 5)
    stamp_pad(c, 6, 19, 4, 2, "white", 5)

    # Low front fern fronds & water-moss cushions tucked between cobbles
    paint_moss_blanket(c, 12, 22, 6, 4, seed=89)
    paint_moss_blanket(c, 29, 21, 6, 4, seed=97)
    paint_fern_frond(c, [(14, 22), (10, 21), (7, 22), (4, 24)], mat_hi="foliage", mat_lo="teal", bright=True)
    paint_fern_frond(c, [(32, 22), (36, 21), (39, 22), (42, 24)], mat_hi="green", mat_lo="foliage", bright=False)

    polish_canvas(c)
    clustered_foot_shadow(c, 3, 27, 13, h=2, seed=2)
    clustered_foot_shadow(c, 15, 28, 17, h=2, seed=6)
    clustered_foot_shadow(c, 31, 27, 14, h=2, seed=10)
    return c


def build_log_oyster_mushroom(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-log-oyster-mushroom (48x32): 3/4 mossy fallen oak log cultivating cream-and-tan mushrooms."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Back fern & grass cushion + upper-left root-stub flare occupying cell (0,0)
    stamp_pad(c, 5, 6, 7, 4, "foliage", 3)
    stamp_pad(c, 6, 5, 4, 2, "green", 4)
    thick_limb(c, [(11, 13, 5), (6, 9, 4), (3, 7, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(10, 21, 5), (5, 24, 4), (2, 26, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # 2. Main 3/4 fallen oak log cylinder (x=6..42): 6px horizontal top bark plane + bevel + 10px front bark
    for x in range(6, 42):
        y0 = 10 + (x - 6) // 14  # subtle natural 3/4 seating angle
        # Top 3/4 bark surface (rows 0..5)
        for dy in range(6):
            py = y0 + dy
            mat = "cedar" if ((x // 5 + dy // 2) % 3 != 0) else "floorwood"
            base = 4 if dy == 0 else (5 if dy == 5 else 4 + (1 if dy <= 2 else 0))
            _, t = tex_cluster(x, py, mat, base, s=23, scale=4, amt=0.30)
            c.P(x, py, mat, max(2, min(c.ramp_len(mat) - 1, t)))
        # Shaded 3/4 front bark cylinder (rows 6..15) with deep oak bark furrows
        for dy in range(6, 16):
            py = y0 + dy
            furrow = ((x + dy // 2) // 4) % 4 == 0 and dy in (8, 9, 12, 13)
            if furrow:
                c.P(x, py, "darkwood", 1 if dy < 13 else 0)
            else:
                base_w = 3 if dy <= 8 else (2 if dy <= 12 else 1)
                _, t = tex_cluster(x, py, "wood", base_w, s=41, scale=4, amt=0.32)
                c.P(x, py, "wood", max(0, min(5, t)))

    # Snapped upper branch stub in cell (2,0) so upper-right cell has rich silhouette
    thick_limb(c, [(31, 11, 5), (34, 7, 4), (37, 5, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    c.R(36, 4, 3, 2, "straw", 4)

    # 3. Oval 3/4 sawn heartwood cross-section on right end (x=38..45, y=12..27) with concentric rings
    for y in range(12, 28):
        for x in range(38, 46):
            dx = (x - 41.5) / 3.8
            dy = (y - 19.5) / 7.8
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d >= 0.76:
                    c.P(x, y, "wood", 2 if dx < 0 else 1)
                elif 0.34 <= d <= 0.54:
                    c.P(x, y, "cha", 5 if dy < 0 else 4)
                elif d < 0.14:
                    c.P(x, y, "wood", 2)
                else:
                    c.P(x, y, "straw", 5 if (dx < 0 and dy < 0) else 4)

    # 4. Lush velvet moss blankets across the 3/4 top bark plane
    paint_moss_blanket(c, 9, 9, 13, 5, seed=57)
    paint_moss_blanket(c, 26, 11, 10, 4, seed=69)
    stamp_pad(c, 15, 25, 7, 3, "foliage", 3)
    stamp_pad(c, 16, 25, 4, 2, "moss", 4)

    # 5. Tiered fan-shaped cream-and-tan oyster mushroom clusters cultivating along the log
    paint_oyster_cluster(c, 18, 8, 7, tan_tint=False)
    paint_oyster_cluster(c, 22, 11, 6, tan_tint=True)
    paint_oyster_cluster(c, 11, 16, 7, tan_tint=False)
    paint_oyster_cluster(c, 15, 19, 6, tan_tint=True)
    paint_oyster_cluster(c, 27, 16, 7, tan_tint=False)
    paint_oyster_cluster(c, 31, 19, 6, tan_tint=True)
    paint_oyster_cluster(c, 24, 21, 5, tan_tint=False)

    polish_canvas(c)
    clustered_foot_shadow(c, 3, 26, 12, h=2, seed=4)
    clustered_foot_shadow(c, 13, 27, 29, h=2, seed=8)
    clustered_foot_shadow(c, 38, 28, 7, h=2, seed=12)
    return c


def build_stump_woodcutter(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-stump-woodcutter (32x32): 3/4 wide farm chopping stump with steel axe in bright heartwood."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Back root toes & grass cushions
    stamp_pad(c, 3, 19, 5, 3, "foliage", 3)
    stamp_pad(c, 24, 19, 5, 3, "green", 2)

    # 2. Wide 3/4 chopping stump bark cylinder & spreading root flares (x=5..26, y=12..28)
    for y in range(13, 28):
        flare = max(0, (y - 21)) // 2
        xl, xr = 6 - flare, 25 + flare
        w = xr - xl + 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            furrow = ((x // 3 + y // 4) % 4 == 0) and 0.18 < fx < 0.85
            if furrow:
                c.P(x, y, "darkwood", 1 if fx < 0.6 else 0)
            elif fx < 0.25:
                c.P(x, y, "cedar" if y < 22 else "wood", 4)
            elif fx < 0.58:
                c.P(x, y, "wood", 3 if (x + y) // 3 % 2 == 0 else 2)
            elif fx < 0.82:
                c.P(x, y, "wood", 1)
            else:
                c.P(x, y, "darkwood", 1 if y < 24 else 0)

    # Root arch notches at bottom
    c.R(10, 26, 3, 2, "darkwood", 0)
    c.R(19, 26, 3, 2, "darkwood", 0)
    thick_limb(c, [(8, 22, 4), (5, 27, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(15, 22, 4), (15, 28, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(23, 22, 4), (26, 27, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 3. Prominent 3/4 horizontal cut heartwood top plane (center=(15.5, 13.5), rx=10, ry=4.5 -> 9px tall!)
    for y in range(9, 19):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.2
            dy = (y - 13.5) / 4.6
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d >= 0.82:
                    # Bark collar + sunlit front heartwood bevel
                    if dy > 0.35 and dx < 0.55:
                        c.P(x, y, "yellow", 5)
                    else:
                        c.P(x, y, "wood", 3 if dx < 0 else 1)
                elif 0.36 <= d <= 0.56:
                    c.P(x, y, "cha", 6 if (dx < 0.2 and dy < 0.2) else 5)
                elif d <= 0.12:
                    c.P(x, y, "cha", 4)
                else:
                    mat = "yellow" if (dx + dy < -0.25) else "straw"
                    c.P(x, y, mat, 5 if dy < 0.2 else 4)

    # Chopping split line in the heartwood top plane
    c.HL(11, 13, 9, "darkwood", 1)
    c.HL(12, 14, 6, "wood", 2)

    # 4. Gleaming 3/4 steel axe head wedged into heartwood + angled ash wood handle
    # Steel axe blade (x=12..19, y=7..14)
    c.R(12, 9, 7, 5, "steel", 4)
    c.R(12, 8, 5, 2, "steel", 5)
    c.HL(12, 12, 5, "coolwhite", 5)  # keen beveled bit buried in wood
    c.VL(12, 8, 5, "steel", 6)       # sunlit left bevel
    c.R(17, 7, 3, 5, "steel", 2)     # heavy axe poll/eye
    c.HL(17, 7, 3, "steel", 5)
    # Ash axe handle rising diagonally to upper-right (x=17..28, y=2..9)
    thick_limb(c, [(17, 9, 3), (22, 6, 3), (27, 3, 3)], "cha", "cedar", "wood", lit_t=7, mid_t=5, shd_t=2, horiz=True)
    c.R(26, 2, 3, 2, "cha", 6)

    # 5. Freshly split firewood quarter-billet leaning at front-left base
    c.R(2, 23, 6, 4, "wood", 2)
    c.R(3, 23, 5, 2, "straw", 5)
    c.HL(3, 25, 4, "cha", 5)
    # Woodchips on ground (>=2x2px clusters)
    c.R(24, 26, 3, 2, "straw", 4)
    c.R(9, 27, 3, 2, "yellow", 4)

    polish_canvas(c)
    clustered_foot_shadow(c, 2, 27, 8, h=2, seed=3)
    clustered_foot_shadow(c, 8, 28, 17, h=2, seed=7)
    clustered_foot_shadow(c, 23, 27, 7, h=2, seed=11)
    return c


BUILDERS = (
    ("fm-w05-bush-wild-rose", build_bush_wild_rose),
    ("fm-w05-rock-pasture-boulder", build_rock_pasture_boulder),
    ("fm-w05-rock-brook-ledge", build_rock_brook_ledge),
    ("fm-w05-log-oyster-mushroom", build_log_oyster_mushroom),
    ("fm-w05-stump-woodcutter", build_stump_woodcutter),
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, fn in BUILDERS:
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
