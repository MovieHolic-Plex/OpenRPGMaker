"""OPRN v5 + Derek Yu v3.1 generator for wild_frontier micro-batch wf03_b15."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/fable-city.json"
)
OUT_DIR = Path(__file__).resolve().parent / "pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def draw_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    tones: tuple[tuple[str, int], tuple[str, int], tuple[str, int], tuple[str, int]],
    seed: int = 0,
) -> None:
    """Sculpt a stepped 3/4 foliage lobe from 2-5px leaf tufts (zero radial blob(), strict sel-out)."""
    (m_hi, t_hi), (m_mid, t_mid), (m_sh, t_sh), (m_dk, t_dk) = tones
    notches = (
        (-2, 1, 2, 0, -1, 2, -2),
        (-1, 2, 0, -2, 2, 1, -1),
        (1, -1, 2, 1, -2, 0, 1),
    )[seed % 3]

    for dy in range(-ry, ry + 1):
        ny = dy / max(1.0, float(ry))
        if ny < -0.70:
            span_f = 0.45 + (ny + 1.0) * 1.40
        elif ny < 0.28:
            span_f = 0.88 + (0.12 - abs(ny + 0.16) * 0.26)
        else:
            span_f = max(0.34, 0.96 - (ny - 0.28) * 0.85)

        band = ((dy + ry) // 2) % len(notches)
        lj = notches[band] if -0.62 < ny < 0.78 else 0
        rj = notches[(band + 3) % len(notches)] if -0.62 < ny < 0.78 else 0
        x0 = cx - max(2, int(round(rx * span_f)) + lj)
        x1 = cx + max(2, int(round(rx * span_f)) + rj)
        py = cy + dy

        for px in range(x0, x1 + 1):
            nx = (px - cx) / max(1.0, float(rx))
            # 3x2 chunky stepped leaf-tuft plane cells (zero 1px noise)
            step_j = ((((px + seed * 3) // 3) * 5 + ((py + seed * 2) // 2) * 3 + seed) % 5) - 2
            lit = (-nx * 0.56 - ny * 0.74) + step_j * 0.12
            if dy >= ry - 1 or (dy >= ry - 2 and px > cx - 2) or (px >= x1 - 1 and dy >= 0):
                c.P(px, py, m_dk, t_dk)
            elif lit > 0.32:
                c.P(px, py, m_hi, t_hi)
            elif lit > -0.04:
                c.P(px, py, m_mid, t_mid)
            elif lit > -0.36:
                c.P(px, py, m_sh, t_sh)
            else:
                c.P(px, py, m_dk, min(c.ramp_len(m_dk) - 1, t_dk + 1))

    # Crisp horizontal 3-5px birch/keyaki leaf-shelf tufts on sunlit top-left
    for ox, oy, tw, th in ((-rx // 2, -ry // 2, 4, 2), (-2, -ry + 1, 4, 2), (-rx + 2, -1, 3, 2)):
        c.R(cx + ox, cy + oy, tw, th, m_hi, t_hi)
    c.R(cx - 1, cy, 4, 2, m_mid, t_mid)
    c.R(cx + max(1, rx // 3), cy + max(1, ry // 3), 3, 2, m_dk, t_dk)


def draw_turf_hummock(c: MaterialCanvas, cx: int, y_base: int, rx: int, h: int, seed: int) -> None:
    """Organic stepped 3/4 mossy turf hummock (tapered contour, no vertical box walls)."""
    for dy in range(h):
        py = y_base - dy
        t = dy / max(1.0, float(h - 1))
        hw = max(3, int(round(rx * (1.0 - 0.42 * (t * t)))))
        jit = ((dy + seed) % 3) - 1
        x0, x1 = cx - hw + jit, cx + hw + (seed % 2)
        for px in range(x0, x1 + 1):
            if dy == 0:
                c.P(px, py, "foliage", 1 if px > cx - 2 else 2)
            elif dy >= h - 2 and px < cx + hw // 2:
                c.P(px, py, "moss", 4 if px < cx else 3)
            else:
                m, tone = tex_cluster(px, py, "moss", 3, s=seed + 7, scale=3, amt=0.34)
                c.P(px, py, m, tone)


def draw_trail_boulder(c: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, mat: str) -> None:
    """Chiseled 3/4 trailside stone with clear lit top plane, bevel, and shaded front."""
    for dy in range(top_h):
        ins = 1 if (dy == 0 or dy == top_h - 1) else 0
        c.HL(x + ins, y + dy, max(2, w - ins * 2), mat, 5 if dy < top_h - 1 else 6)
    for dy in range(front_h):
        ins = 1 if dy == front_h - 1 else 0
        py = y + top_h + dy
        for dx in range(ins, max(ins + 2, w - ins)):
            c.P(x + dx, py, mat, 3 if dx < w // 2 and dy < front_h - 1 else (1 if dx >= w - 2 or dy == front_h - 1 else 2))


def draw_birch_trunk(
    c: MaterialCanvas,
    bx: int,
    by: int,
    top_y: int,
    *,
    width: int = 4,
    lean: int = 0,
    seed: int = 0,
) -> None:
    """Slender 3/4 white-barked birch trunk with mossy root flare, horizontal lenticels, and limbs."""
    h = max(4, by - top_y)
    for dy in range(h + 1):
        py = by - dy
        shift = int(round(lean * (dy / float(h))))
        fl = 2 if dy == 0 else (1 if dy <= 2 else 0)
        fr = 2 if dy == 0 else (1 if dy <= 3 else 0)
        x0 = bx + shift - width // 2 - fl
        wc = width + fl + fr
        for i in range(wc):
            px = x0 + i
            if dy <= 2:
                c.P(px, py, "stone" if i < wc - 1 else "wood", 4 if i == 0 else (2 if i < wc - 1 else 1))
            elif i == 0:
                c.P(px, py, "white", 6 if (dy + seed) % 6 != 0 else 5)
            elif i == 1:
                c.P(px, py, "cream", 5)
            elif i < wc - 1:
                c.P(px, py, "cream", 3)
            else:
                c.P(px, py, "stone", 1)

        if dy > 4 and (dy + seed * 2) % 5 == 0:
            c.HL(x0 + ((dy // 5 + seed) % 2), py, min(2 if wc <= 4 else 3, wc - 1), "wood", 1)
        elif dy > 6 and (dy + seed) % 8 == 0 and wc >= 4:
            c.HL(x0 + 1, py, 2, "stone", 0)
            c.HL(x0 + 2, py + 1, 2, "wood", 1)

    # Chunky 2px lit/shaded upper birch limbs peeking into foliage gaps
    tx = bx + lean
    for dx, dy_off in ((-5, 0), (5, -1)):
        c.line(tx, top_y + 5, tx + dx, top_y + dy_off, "cream", 5)
        c.line(tx, top_y + 6, tx + dx, top_y + dy_off + 1, "stone", 2)


def draw_wildflower(c: MaterialCanvas, x: int, y: int, mat: str, hi: int, lo: int) -> None:
    """Chunky 4x3 wildflower bloom cluster nested in a 2px dark-rimmed leaf tuft."""
    c.R(x - 1, y + 1, 5, 2, "foliage", 3)
    c.HL(x - 1, y + 1, 3, "foliage", 4)
    c.HL(x, y + 3, 4, "foliage", 1)
    c.R(x, y - 1, 2, 2, mat, hi)
    c.R(x + 2, y, 2, 2, mat, lo)


def build_birch_copse() -> MaterialCanvas:
    """wf-w03-grove-birch-copse (80x64 = 5x4 tiles): Four asymmetric 3/4 white birches & wildflowers."""
    c = MaterialCanvas(80, 64, RAMPS)

    # 1. Staggered organic mossy turf hummocks across the highland trail verge
    for cx, yb, rx, hh, sd in ((20, 58, 15, 6, 1), (36, 53, 13, 5, 4), (50, 59, 14, 6, 7), (65, 55, 12, 5, 2)):
        draw_turf_hummock(c, cx, yb, rx, hh, sd)

    # Trailside mossy 3/4 stones with bright 3/4 top planes
    draw_trail_boulder(c, 34, 54, 7, 3, 3, "stone")
    c.HL(35, 54, 3, "moss", 4)
    draw_trail_boulder(c, 58, 56, 6, 2, 3, "flagstone")

    olive_back = (("moss", 5), ("moss", 4), ("foliage", 3), ("foliage", 1))
    olive_front = (("foliage", 6), ("foliage", 5), ("moss", 3), ("foliage", 1))
    olive_warm = (("moss", 5), ("foliage", 5), ("moss", 2), ("moss", 0))

    # 2. Back-row birches (asymmetric positions & heights: x=33 y=52, x=66 y=54)
    draw_birch_trunk(c, 33, 52, 16, width=4, lean=-2, seed=1)
    draw_birch_trunk(c, 66, 54, 21, width=4, lean=2, seed=4)

    for lx, ly, rx, ry, tones, sd in (
        (25, 18, 8, 5, olive_back, 1),
        (38, 17, 9, 6, olive_back, 2),
        (31, 10, 9, 5, olive_warm, 0),
        (60, 22, 8, 5, olive_back, 2),
        (71, 23, 7, 5, olive_back, 1),
        (67, 16, 8, 5, olive_warm, 0),
    ):
        draw_tuft_lobe(c, lx, ly, rx, ry, tones=tones, seed=sd)

    c.R(30, 22, 4, 3, "stone", 1)
    c.R(65, 27, 4, 2, "stone", 1)

    # 3. Front-row birches staggered forward in Y (x=15 y=57, x=49 y=58 — zero symmetrical arch!)
    draw_birch_trunk(c, 15, 57, 24, width=4, lean=-2, seed=2)
    draw_birch_trunk(c, 49, 58, 22, width=5, lean=1, seed=5)

    for lx, ly, rx, ry, tones, sd in (
        (9, 26, 7, 5, olive_front, 1),
        (20, 25, 8, 5, olive_warm, 2),
        (14, 19, 8, 5, olive_front, 0),
        (42, 23, 8, 5, olive_front, 2),
        (55, 24, 9, 5, olive_warm, 1),
        (49, 16, 9, 6, olive_front, 0),
    ):
        draw_tuft_lobe(c, lx, ly, rx, ry, tones=tones, seed=sd + 1)
        c.R(lx - rx // 2, ly - ry + 1, 4, 2, "moss", 5)

    c.R(12, 30, 4, 2, "stone", 1)
    c.R(48, 28, 5, 2, "stone", 1)

    # 4. Highland wildflower clusters & lush grass tufts at base
    for fx, fy, fm, fh, fl in (
        (7, 56, "yellow", 5, 4),
        (23, 56, "cream", 6, 4),
        (28, 51, "blue", 5, 3),
        (42, 57, "pink", 5, 3),
        (54, 57, "yellow", 5, 4),
        (71, 53, "cream", 6, 4),
    ):
        draw_wildflower(c, fx, fy, fm, fh, fl)

    # 5. Grounded 2px opaque foot shadows under every base contact span
    c.foot_shadow(5, 59, 36, h=2, mat="ink", t=0)
    c.foot_shadow(37, 60, 28, h=2, mat="ink", t=0)
    c.foot_shadow(55, 56, 22, h=2, mat="ink", t=0)
    return c


def draw_crag_outcrop(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    mat_top: str = "stone",
    mat_front: str = "stone",
    seed: int = 0,
) -> None:
    """Sculpt an irregular chiseled 3/4 crag outcrop (>=38% lit top plane, stepped jagged skirt)."""
    # Tapered polygonal 3/4 top terrace
    for dy in range(top_h):
        ins_l = 3 if dy == 0 else (1 if dy in (1, top_h - 1) else 0)
        ins_r = 2 if dy == 0 else (1 if dy == top_h - 1 else 0)
        for dx in range(ins_l, max(ins_l + 2, w - ins_r)):
            m, t = tex_cluster(x + dx, y + dy, mat_top, 5 if dx < w * 0.6 else 4, s=seed + 5, scale=3, amt=0.32)
            c.P(x + dx, y + dy, m, t)
    # 1px bright 3/4 front bevel lip (broken into 2 stepped segments for natural crag cleavage)
    mid = w // 2 + ((seed % 3) - 1)
    c.HL(x + 1, y + top_h - 1, max(3, mid - 1), "stone", 6)
    c.HL(x + mid, y + top_h, max(3, w - mid - 2), "stone", 5)

    # Mossy highland turf cap on left-back terrace
    if w >= 12:
        mw = w // 2 - 1
        c.R(x + 3, y + 1, mw, max(2, top_h - 3), "moss", 3)
        c.HL(x + 3, y + 1, mw - 2, "moss", 4)

    # Rugged stepped vertical cliff face with uneven crag bottom contour
    for dx in range(w):
        px = x + dx
        drop = 0 if 2 <= dx <= w - 3 else (-2 if dx in (0, w - 1) else -1)
        step_jag = 1 if ((dx // 4 + seed) % 3 == 0 and 3 < dx < w - 3) else 0
        col_h = max(3, front_h + drop + step_jag)
        bevel_y = y + top_h + (1 if dx >= mid else 0)
        for dy in range(col_h):
            py = bevel_y + dy
            bt = 3 if dx < w * 0.36 else (2 if dx < w * 0.74 else 1)
            if dy == 0:
                bt = max(1, bt - 1)
            elif dy >= col_h - 2 or dx >= w - 2:
                bt = max(0, bt - 1)
            else:
                _, bt = tex_cluster(px, py, mat_front, bt, s=seed + 17, scale=3, amt=0.30)
            c.P(px, py, mat_front, max(0, bt))

    # Diagonal 2px crag fissure cleavage + catchlight edge
    if w >= 14 and front_h >= 6:
        fx = x + w // 2 - 1
        for dy in range(1, front_h - 1):
            s_off = dy // 3
            c.HL(fx + s_off, y + top_h + dy, 2, "stone", 0)
            c.P(fx + s_off + 2, y + top_h + dy, mat_front, 3)


def draw_pine_roots(c: MaterialCanvas, cx: int, base_y: int, variant: int) -> None:
    """Organic asymmetric 2-3px gnarled pine roots gripping across 3/4 rock top and over the cliff lip."""
    if variant % 2 == 0:
        # Sweeping left surface root + forked right cliff-hooking root
        c.R(cx - 7, base_y - 1, 6, 2, "cedar", 4)
        c.HL(cx - 7, base_y + 1, 5, "wood", 1)
        c.R(cx - 8, base_y, 3, 3, "wood", 3)
        c.VL(cx - 6, base_y + 1, 3, "wood", 0)
        c.R(cx + 1, base_y, 5, 2, "cedar", 3)
        c.R(cx + 4, base_y + 1, 3, 4, "wood", 2)
        c.VL(cx + 6, base_y + 1, 4, "wood", 0)
    else:
        # Diagonal left crag-hook root + broad right surface flare
        c.R(cx - 5, base_y, 4, 2, "cedar", 4)
        c.R(cx - 6, base_y + 1, 3, 4, "wood", 3)
        c.VL(cx - 4, base_y + 2, 3, "wood", 1)
        c.R(cx + 1, base_y - 1, 6, 2, "cedar", 3)
        c.HL(cx + 2, base_y + 1, 5, "wood", 1)
        c.R(cx + 6, base_y, 2, 3, "wood", 2)


def draw_pine_tree(
    c: MaterialCanvas,
    cx: int,
    base_y: int,
    apex_y: int,
    half_w: int,
    *,
    tiers: int = 4,
    lean: int = 0,
    seed: int = 0,
) -> None:
    """Rugged 3/4 highland pine with fissured cedar/wood trunk, gnarled roots, and stepped boughs."""
    trunk_top = apex_y + max(6, (base_y - apex_y) // 3)
    for py in range(trunk_top, base_y + 1):
        dy = base_y - py
        wc = 5 if dy <= 4 else 4
        x0 = cx - wc // 2
        for i in range(wc):
            c.P(x0 + i, py, "cedar" if i <= 1 else "wood", 5 if i == 0 else (4 if i == 1 else (2 if i < wc - 1 else 1)))
        if (dy + seed) % 4 == 1:
            c.HL(x0 + 1, py, 2, "wood", 1)

    draw_pine_roots(c, cx, base_y, seed)

    crown_bot = base_y - 5
    span_y = max(12, crown_bot - apex_y)
    for t_idx in range(tiers - 1, -1, -1):
        ty0 = apex_y + int(round(span_y * ((t_idx / float(tiers)) ** 0.92) * 0.78))
        ty1 = min(crown_bot, apex_y + int(round(span_y * min(1.0, ((t_idx + 1.18) / float(tiers)) ** 0.92))))
        th = max(5, ty1 - ty0 + 1)
        tcx = cx + int(round(lean * (1.0 - t_idx / max(1.0, float(tiers)))))
        w_top = max(2, int(round(half_w * (0.20 + 0.42 * (t_idx / float(tiers))))))
        w_bot = max(4, int(round(half_w * (0.48 + 0.54 * ((t_idx + 1) / float(tiers))))))

        for row in range(th):
            py = ty0 + row
            rf = row / max(1.0, float(th - 1))
            hw = int(round(w_top + (w_bot - w_top) * rf))
            jl = 2 if (row % 3 == 2 and rf > 0.35) else (1 if row % 2 == 1 else 0)
            jr = 2 if ((row + 1) % 3 == 2 and rf > 0.35) else (1 if row % 2 == 0 else 0)
            x0, x1 = tcx - hw - jl, tcx + hw + jr

            for px in range(x0, x1 + 1):
                dx = px - tcx
                tcol = ((px + seed + t_idx * 2) // 3) % 3
                if row == th - 1 and tcol == 1 and abs(dx) > 2:
                    continue
                nx = dx / max(1.0, float(hw + 1))
                cstep = (((px // 3) * 3 + (py // 2) * 5 + seed + t_idx) % 5) - 2
                lit = (-nx * 0.62 - (rf - 0.35) * 0.65) + cstep * 0.10

                if row >= th - 2 and (tcol != 1 or row == th - 1) and nx > -0.35:
                    c.P(px, py, "foliage", 0 if nx > 0.25 else 1)
                elif px >= x1 - 1 and rf > 0.25:
                    c.P(px, py, "midori", 1)
                elif lit > 0.36:
                    c.P(px, py, "foliage", 4)
                elif lit > 0.05:
                    c.P(px, py, "green", 2)
                elif lit > -0.28:
                    c.P(px, py, "foliage", 2)
                else:
                    c.P(px, py, "foliage", 1)

        c.R(tcx - max(2, w_bot // 2), ty0 + 1, 3, 2, "green", 3)
        if w_bot >= 7:
            c.R(tcx - w_bot + 1, ty0 + th // 2, 3, 2, "foliage", 4)
        if t_idx > 0 and ty1 + 2 <= crown_bot:
            c.R(tcx - w_bot // 3, ty1, max(4, w_bot), 2, "foliage", 0)

    ax = cx + lean
    c.R(ax - 1, apex_y - 1, 2, 3, "foliage", 4)
    c.VL(ax + 1, apex_y, 2, "foliage", 2)


def build_pine_ridge() -> MaterialCanvas:
    """wf-w03-grove-pine-ridge (96x64 = 6x4 tiles): Windbreak of pines gripping a 3/4 rocky ledge."""
    c = MaterialCanvas(96, 64, RAMPS)

    # 1. Back-tier stepped 3/4 highland crag outcrops
    draw_crag_outcrop(c, 4, 44, 23, 6, 9, mat_top="stone", mat_front="pavement", seed=2)
    draw_crag_outcrop(c, 22, 40, 27, 6, 10, mat_top="stone", mat_front="stone", seed=5)
    draw_crag_outcrop(c, 53, 41, 26, 6, 10, mat_top="flagstone", mat_front="stone", seed=8)
    draw_crag_outcrop(c, 74, 44, 18, 6, 9, mat_top="stone", mat_front="pavement", seed=11)

    # 2. Back-row tall windswept highland pines gripping upper ridge terraces
    draw_pine_tree(c, 29, 43, 5, 11, tiers=4, lean=2, seed=1)
    draw_pine_tree(c, 64, 44, 6, 11, tiers=4, lean=2, seed=4)

    # 3. Continuous overlapping front-tier 3/4 rocky ledge & talus boulders (rich 3/4 top planes)
    draw_crag_outcrop(c, 8, 47, 22, 6, 8, mat_top="flagstone", mat_front="stone", seed=14)
    draw_crag_outcrop(c, 26, 49, 17, 5, 7, mat_top="stone", mat_front="pavement", seed=19)
    draw_crag_outcrop(c, 39, 46, 24, 6, 9, mat_top="stone", mat_front="stone", seed=17)
    draw_crag_outcrop(c, 59, 49, 16, 5, 7, mat_top="flagstone", mat_front="pavement", seed=23)
    draw_crag_outcrop(c, 71, 47, 21, 6, 8, mat_top="stone", mat_front="stone", seed=21)

    draw_trail_boulder(c, 21, 55, 8, 2, 4, "stone")
    draw_trail_boulder(c, 63, 55, 9, 3, 3, "flagstone")

    # 4. Front-row windbreak pines gripping the forward rocky ledges (varied heights & leans)
    draw_pine_tree(c, 14, 49, 15, 9, tiers=3, lean=1, seed=2)
    draw_pine_tree(c, 47, 48, 10, 11, tiers=4, lean=2, seed=3)
    draw_pine_tree(c, 81, 49, 14, 9, tiers=3, lean=2, seed=5)

    # Snapped deadwood snag stub & mossy rock-crevice cushions
    c.R(54, 40, 4, 2, "cedar", 4)
    c.HL(54, 42, 4, "wood", 1)
    c.R(31, 48, 6, 3, "moss", 3)
    c.HL(31, 48, 4, "moss", 4)
    c.R(63, 48, 6, 3, "moss", 2)
    c.HL(63, 48, 4, "moss", 4)

    # 5. Continuous grounded 2px opaque foot shadow beneath jagged crag base
    for y_sh in range(56, 62):
        c.foot_shadow(5, y_sh, 86, h=1, mat="ink", t=0)
    # Trim foot shadow to strictly 2px beneath actual rock bottom in each X column
    for x in range(96):
        rock_bot = -1
        for y in range(63, -1, -1):
            g = c.get(x, y)
            if g is not None and g[0] != "ink":
                rock_bot = y
                break
        for y in range(55, 64):
            g = c.get(x, y)
            if g is not None and g[0] == "ink" and (rock_bot < 0 or y > rock_bot + 2):
                c.P(x, y, None)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "wf-w03-grove-birch-copse.png": build_birch_copse,
        "wf-w03-grove-pine-ridge.png": build_pine_ridge,
    }
    for filename, builder in targets.items():
        if filename not in targets:
            continue
        canvas = builder()
        out_path = OUT_DIR / filename
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
