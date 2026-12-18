#!/usr/bin/env python3
"""WL06 Micro-Batch 06 generator (2 sprites) — Derek Yu v3.1 + OPRN v5 craft."""
from __future__ import annotations

import math
from pathlib import Path
import sys

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/wasteland-ruins.json"
)
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_limb(
    cv: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat: str,
    *,
    lit_t: int,
    mid_t: int,
    shd_t: int,
    rim_t: int = 1,
    top_rim_t: int | None = None,
    bark_mat: str | None = None,
) -> None:
    """Sculpt a chunky (>=2-5px) 3D tapered trunk/branch/root with 45-deg top-left lighting."""
    samples: list[tuple[float, float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.4))
        for s in range(steps + 1):
            u = s / steps
            samples.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u))

    body: dict[tuple[int, int], tuple[float, float, float]] = {}
    for cx, cy, rad in samples:
        ir = int(math.ceil(rad)) + 1
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                px, py = int(round(cx)) + dx, int(round(cy)) + dy
                if 0 <= px < cv.w and 0 <= py < cv.h:
                    dd = math.hypot(px + 0.5 - cx, py + 0.5 - cy)
                    if dd <= rad:
                        prev = body.get((px, py))
                        if prev is None or rad > prev[2]:
                            body[(px, py)] = ((px + 0.5 - cx) / max(0.8, rad), (py + 0.5 - cy) / max(0.8, rad), rad)

    for (px, py), (nx, ny, rad) in body.items():
        dot = nx * (-0.68) + ny * (-0.73)
        g = (h32(px // 2, py // 4, 19) % 5) - 2
        m_use = bark_mat if (bark_mat and dot < -0.20 and (py // 3 + px // 3) % 3 == 0) else mat
        t = lit_t if dot > 0.24 else (mid_t + (1 if g == 2 and rad >= 2.3 else 0)) if dot > -0.20 else shd_t
        cv.P(px, py, m_use, t)

    for (px, py) in body:
        dn_open = (px, py + 1) not in body
        rt_open = (px + 1, py) not in body
        up_open = (px, py - 1) not in body
        lf_open = (px - 1, py) not in body
        cur = cv.get(px, py)
        m_edge = cur[0] if cur else mat
        if dn_open or (rt_open and not up_open):
            cv.P(px, py, m_edge, rim_t)
        elif (up_open or lf_open) and not dn_open:
            if top_rim_t is not None:
                cv.P(px, py, mat, top_rim_t)
            elif cur and cur[1] < mid_t:
                cv.P(px, py, m_edge, mid_t)


def sculpt_canopy_lobe(
    cv: MaterialCanvas,
    disks: list[tuple[float, float, float]],
    mat: str,
    *,
    tones: tuple[int, int, int, int],
    crevice_t: int = 1,
    seed: int = 7,
    accent_mat: str | None = None,
    accent_t: int = 5,
) -> None:
    """Sculpt a 3D clay foliage mass from overlapping sub-spheres with open sunlit top-left crown."""
    t_deep, t_shd, t_mid, t_lit = tones
    pts: dict[tuple[int, int], tuple[float, float, float, int]] = {}
    all_cx = sum(d[0] for d in disks) / len(disks)
    all_cy = sum(d[1] for d in disks) / len(disks)
    span_x = max(abs(d[0] - all_cx) + d[2] for d in disks)
    span_y = max(abs(d[1] - all_cy) + d[2] for d in disks)

    for idx, (cx, cy, r) in enumerate(disks):
        ir = int(math.ceil(r)) + 1
        for y in range(int(cy) - ir, int(cy) + ir + 1):
            for x in range(int(cx) - ir, int(cx) + ir + 1):
                if 0 <= x < cv.w and 0 <= y < cv.h:
                    dx, dy = (x + 0.5 - cx) / max(1.0, r), (y + 0.5 - cy) / max(1.0, r)
                    d2 = dx * dx + dy * dy
                    if d2 <= 1.0 and (pts.get((x, y)) is None or d2 < pts[(x, y)][2]):
                        pts[(x, y)] = (dx, dy, d2, idx)

    painted = set(pts.keys())
    for x, y in painted:
        if (x, y + 1) not in painted:
            for sy in (y + 1, y + 2):
                g = cv.get(x, sy)
                if g and g[0] != "ink":
                    cv.P(x, sy, g[0], max(0, min(g[1], crevice_t)))

    for (x, y), (ldx, ldy, d2, idx) in pts.items():
        gx, gy = (x + 0.5 - all_cx) / max(1.0, span_x), (y + 0.5 - all_cy) / max(1.0, span_y)
        nz = math.sqrt(max(0.0, 1.0 - d2 * 0.78))
        macro_lit = gx * (-0.58) + gy * (-0.72) + nz * 0.34
        local_lit = ldx * (-0.45) + ldy * (-0.55)
        pad = ((h32(x // 3, y // 3, seed + idx * 5) % 5) - 2) * 0.11
        score = macro_lit * 0.64 + local_lit * 0.36 + pad
        if score > 0.30:
            use_m = accent_mat if (accent_mat and score > 0.54 and (x // 4 + y // 3 + seed) % 3 == 0) else mat
            cv.P(x, y, use_m, accent_t if use_m == accent_mat else t_lit)
        elif score > -0.05:
            cv.P(x, y, mat, t_mid)
        elif score > -0.38:
            cv.P(x, y, mat, t_shd)
        else:
            cv.P(x, y, mat, t_deep)

    for x, y in painted:
        up_out, lf_out = (x, y - 1) not in painted, (x - 1, y) not in painted
        dn_out, rt_out = (x, y + 1) not in painted, (x + 1, y) not in painted
        gx, gy = (x + 0.5 - all_cx) / max(1.0, span_x), (y + 0.5 - all_cy) / max(1.0, span_y)
        if dn_out and gy > 0.02:
            cv.P(x, y, mat, crevice_t)
        elif rt_out and not up_out and (gx + gy) > 0.08:
            cv.P(x, y, mat, t_deep)
        elif (up_out or lf_out) and not dn_out and (gx + gy) < 0.15:
            g = cv.get(x, y)
            if g:
                cv.P(x, y, g[0], max(g[1], t_mid))


def draw_concrete_ruin_block(
    cv: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, *, mat: str = "concrete", seed: int = 3
) -> None:
    """Sculpt a broken 3/4 concrete block with clear 40% top plane, bevel, lip & diagonal crack."""
    cv.box3(x, y, w, top_h, front_h, mat, tt=5, ft=3, grain=True, seed=seed)
    cv.P(x, y, None)
    cv.P(x + w - 1, y, None)
    cx = x + w // 2 - 1
    for ty in range(top_h):
        px = cx + (ty // 2)
        if x + 1 <= px < x + w - 2:
            cv.P(px, y + ty, mat, 2)
            cv.P(px + 1, y + ty, mat, 6 if ty == top_h - 1 else 4)
    for fy in range(front_h):
        px = cx + (top_h // 2) - (fy // 3)
        if x + 1 <= px < x + w - 2:
            cv.P(px, y + top_h + fy, mat, 1)
            cv.P(px + 1, y + top_h + fy, mat, 3)
    cv.HL(x + 1, y + top_h + front_h - 1, max(1, w - 2), mat, 1)


def draw_fungus_shelf(cv: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, mat: str = "cha") -> None:
    """Glowing amber 3/4 bracket fungus shelf (bright top plane + warm rim + dark gill underside)."""
    for dy in range(-ry, ry + 2):
        for dx in range(-rx, rx + 1):
            nx, ny = dx / max(1.0, float(rx)), dy / max(1.0, float(ry))
            if nx * nx + ny * ny <= 1.05:
                if dy == ry + 1 or (dy == ry and abs(dx) >= rx - 1):
                    cv.P(cx + dx, cy + dy, mat, 2)
                elif dy >= ry - 1:
                    cv.P(cx + dx, cy + dy, mat, 4 if dx < 0 else 3)
                else:
                    cv.P(cx + dx, cy + dy, mat, 7 if (dx <= 0 and dy <= 0) else (6 if dy <= 0 else 5))


def build_banyan_thicket(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-grove-banyan-thicket (96x64 = 6x4 tiles): mutant banyan & scrub-oak copse over concrete."""
    cv = MaterialCanvas(96, 64, ramps)

    # 1. Multi-lobed wasteland soil/moss ground + deep under-canopy occlusion core (zero pinhole leaks)
    for cx, cy, rx, ry, mat, bt in (
        (22, 55, 15, 5, "soil", 3),
        (48, 56, 24, 5, "soil", 3),
        (74, 55, 16, 5, "soil", 2),
        (35, 54, 15, 4, "moss", 2),
        (62, 55, 15, 4, "midori", 2),
    ):
        cv.ell(
            cx,
            cy,
            rx,
            ry,
            lambda x, y, dx, dy, _d, m=mat, b=bt: tex_cluster(
                x, y, m, b + (1 if (dx + dy) < -0.35 else -1 if dy > 0.45 else 0), s=31, scale=3, amt=0.32
            ),
        )
    sculpt_canopy_lobe(
        cv,
        [(26, 39, 10.5), (41, 38, 12.0), (56, 38, 12.0), (70, 40, 10.0), (48, 45, 12.0)],
        "midori",
        tones=(0, 1, 1, 2),
        crevice_t=0,
        seed=5,
    )

    # 2. Broken 3/4 concrete ruin blocks with clear lit 3/4 top planes + bent 2px rusted rebar
    draw_concrete_ruin_block(cv, 12, 45, 20, 6, 7, mat="concrete", seed=11)
    draw_concrete_ruin_block(cv, 44, 44, 24, 6, 8, mat="concrete", seed=23)
    draw_concrete_ruin_block(cv, 71, 47, 16, 5, 6, mat="pavement", seed=37)
    draw_limb(cv, [(13, 45, 1.15), (9, 40, 1.05)], "cha", lit_t=5, mid_t=4, shd_t=2, rim_t=1)
    draw_limb(cv, [(65, 44, 1.15), (70, 39, 1.05)], "cha", lit_t=5, mid_t=4, shd_t=2, rim_t=1)

    # 3. Three staggered mutant banyan & scrub-oak trunks + muscular root cages gripping concrete blocks
    # Left scrub-oak trunk & root claws over left concrete block
    draw_limb(cv, [(19, 28, 3.5), (18, 39, 3.8), (16, 46, 2.8)], "wood", lit_t=5, mid_t=3, shd_t=2, rim_t=1, bark_mat="darkwood")
    draw_limb(cv, [(17, 42, 2.3), (23, 47, 2.0), (24, 57, 1.7)], "wood", lit_t=5, mid_t=3, shd_t=1, rim_t=0)
    draw_limb(cv, [(15, 43, 2.1), (13, 49, 1.8), (12, 56, 1.5)], "wood", lit_t=4, mid_t=3, shd_t=1, rim_t=0)

    # Center-left hero mutant banyan trunk & deep strangler root cage swallowing blocks 1 & 2
    draw_limb(cv, [(36, 19, 5.2), (37, 32, 5.8), (36, 44, 4.8)], "cedar", lit_t=5, mid_t=3, shd_t=2, rim_t=1, bark_mat="wood")
    draw_limb(cv, [(33, 35, 2.8), (27, 44, 2.5), (26, 51, 2.1), (25, 58, 1.8)], "cedar", lit_t=5, mid_t=4, shd_t=2, rim_t=1)
    draw_limb(cv, [(36, 39, 3.0), (34, 49, 2.6), (32, 58, 2.0)], "wood", lit_t=5, mid_t=3, shd_t=1, rim_t=0)
    draw_limb(cv, [(40, 36, 2.9), (47, 44, 2.5), (49, 51, 2.2), (48, 58, 1.8)], "cedar", lit_t=5, mid_t=3, shd_t=2, rim_t=1)
    draw_limb(cv, [(42, 33, 2.2), (44, 43, 1.9), (43, 55, 1.6)], "wood", lit_t=4, mid_t=3, shd_t=1, rim_t=0)

    # Right mutant banyan trunk & aerial roots wrapping over center-right & far-right concrete blocks
    draw_limb(cv, [(63, 21, 4.6), (64, 34, 5.0), (65, 45, 4.2)], "wood", lit_t=5, mid_t=3, shd_t=1, rim_t=0, bark_mat="darkwood")
    draw_limb(cv, [(61, 36, 2.7), (57, 44, 2.4), (57, 52, 2.1), (56, 58, 1.7)], "cedar", lit_t=5, mid_t=3, shd_t=2, rim_t=1)
    draw_limb(cv, [(66, 38, 2.6), (73, 47, 2.2), (75, 56, 1.8)], "wood", lit_t=5, mid_t=3, shd_t=1, rim_t=0)
    draw_limb(cv, [(53, 28, 1.6), (53, 45, 1.5)], "wood", lit_t=4, mid_t=3, shd_t=1, rim_t=0)
    draw_limb(cv, [(74, 29, 1.6), (74, 48, 1.5)], "wood", lit_t=4, mid_t=3, shd_t=1, rim_t=0)

    draw_fungus_shelf(cv, 35, 41, 4, 2, mat="cha")
    draw_fungus_shelf(cv, 39, 44, 3, 2, mat="aka")
    draw_fungus_shelf(cv, 64, 39, 4, 2, mat="cha")

    # 4. Overlapping 3D multi-lobed canopies (8 sculptural masses, open sunlit top-left sel-out)
    sculpt_canopy_lobe(
        cv, [(74, 22, 9.5), (82, 26, 8.5), (86, 32, 7.0), (77, 31, 8.0)], "midori", tones=(1, 2, 4, 5), crevice_t=0, seed=51
    )
    sculpt_canopy_lobe(
        cv, [(13, 25, 8.5), (20, 21, 9.0), (9, 32, 7.0), (18, 31, 8.0)], "moss", tones=(1, 2, 3, 5), crevice_t=0, seed=57
    )
    sculpt_canopy_lobe(
        cv,
        [(58, 16, 10.0), (67, 18, 9.5), (63, 26, 9.5), (71, 26, 8.0)],
        "midori",
        tones=(1, 3, 5, 6),
        crevice_t=1,
        seed=63,
        accent_mat="green",
        accent_t=4,
    )
    sculpt_canopy_lobe(cv, [(8, 49, 5.2), (13, 52, 4.6), (6, 53, 4.0)], "midori", tones=(1, 2, 4, 5), crevice_t=1, seed=71)
    sculpt_canopy_lobe(cv, [(84, 48, 5.5), (88, 52, 4.8), (80, 53, 4.2)], "moss", tones=(1, 2, 3, 5), crevice_t=1, seed=77)
    sculpt_canopy_lobe(cv, [(37, 51, 5.2), (41, 53, 4.5)], "midori", tones=(1, 2, 4, 5), crevice_t=0, seed=79)
    sculpt_canopy_lobe(
        cv,
        [(26, 15, 9.5), (36, 12, 11.0), (45, 15, 9.5), (31, 23, 9.5), (41, 23, 9.0)],
        "midori",
        tones=(2, 3, 5, 7),
        crevice_t=1,
        seed=83,
        accent_mat="green",
        accent_t=5,
    )
    sculpt_canopy_lobe(cv, [(46, 25, 8.0), (54, 26, 7.8), (50, 31, 6.8)], "midori", tones=(1, 3, 4, 6), crevice_t=0, seed=91)
    sculpt_canopy_lobe(cv, [(17, 26, 7.2), (24, 27, 7.0), (20, 32, 6.0)], "moss", tones=(1, 2, 4, 5), crevice_t=1, seed=97)

    # Chunky 2px hanging mutant aerial vine tendrils
    for vx, vy0, vh in ((25, 34, 6), (51, 35, 7), (71, 33, 7)):
        for dy in range(vh):
            cv.P(vx, vy0 + dy, "midori", 5 if dy < 3 else 4)
            cv.P(vx + 1, vy0 + dy, "midori", 2 if dy < 4 else 1)

    cv.foot_shadow(7, 58, 82, h=2, mat="ink", t=0)
    cv.foot_shadow(16, 60, 62, h=2, mat="ink", t=1)
    return cv


def build_deadwood_stand(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-grove-deadwood-stand (80x64 = 5x4 tiles): bleached deadwood snags, thorny scrub & amber fungi."""
    cv = MaterialCanvas(80, 64, ramps)

    # 1. Grounded wasteland rocky earth & ash bed + 3/4 fractured stone slab
    for cx, cy, rx, ry, mat, bt in (
        (20, 54, 15, 5, "soil", 3),
        (42, 55, 19, 5, "soil", 2),
        (62, 54, 15, 5, "earth", 2),
    ):
        cv.ell(
            cx,
            cy,
            rx,
            ry,
            lambda x, y, dx, dy, _d, m=mat, b=bt: tex_cluster(
                x, y, m, b + (1 if (dx + dy) < -0.3 else -1 if dy > 0.4 else 0), s=17, scale=3, amt=0.30
            ),
        )
    draw_concrete_ruin_block(cv, 52, 47, 16, 4, 5, mat="stone", seed=29)

    # 2. Midground thorny scrub bushes behind trunks
    sculpt_canopy_lobe(cv, [(27, 45, 6.2), (33, 44, 6.5), (30, 49, 5.5)], "moss", tones=(1, 2, 3, 4), crevice_t=0, seed=103)
    sculpt_canopy_lobe(cv, [(48, 44, 6.5), (54, 45, 6.0), (51, 49, 5.5)], "midori", tones=(1, 2, 3, 5), crevice_t=1, seed=109)

    # 3. Staggered bleached bone-ivory deadwood snags (`yellow` driftwood-bone ramp -> `wood`/`darkwood` peeling base)
    # --- Snag B (Right midground forked deadwood, x=52..74) ---
    draw_limb(
        cv, [(60, 24, 3.3), (59, 37, 3.8), (58, 49, 3.5)], "yellow", lit_t=4, mid_t=3, shd_t=1, rim_t=0, top_rim_t=2, bark_mat="wood"
    )
    draw_limb(cv, [(58, 45, 3.0), (53, 52, 2.2), (50, 57, 1.7)], "wood", lit_t=4, mid_t=3, shd_t=1, rim_t=0)
    draw_limb(cv, [(60, 46, 2.8), (66, 52, 2.1), (70, 56, 1.6)], "wood", lit_t=4, mid_t=2, shd_t=1, rim_t=0)
    draw_limb(cv, [(60, 26, 2.9), (67, 18, 2.2), (73, 14, 1.6)], "yellow", lit_t=5, mid_t=3, shd_t=1, rim_t=0, top_rim_t=2)
    draw_limb(cv, [(59, 25, 2.4), (54, 17, 1.9), (51, 12, 1.5)], "yellow", lit_t=5, mid_t=3, shd_t=1, rim_t=0, top_rim_t=2)
    draw_limb(cv, [(66, 20, 1.9), (72, 22, 1.5)], "yellow", lit_t=4, mid_t=3, shd_t=1, rim_t=0, top_rim_t=2)

    # --- Snag A (Center hero gnarled deadwood snag, x=19..56, y=7..58) ---
    draw_limb(cv, [(39, 34, 4.8), (40, 46, 5.2), (39, 53, 4.6)], "wood", lit_t=5, mid_t=3, shd_t=1, rim_t=0, bark_mat="darkwood")
    draw_limb(cv, [(36, 47, 3.0), (29, 53, 2.3), (25, 58, 1.7)], "wood", lit_t=5, mid_t=3, shd_t=1, rim_t=0)
    draw_limb(cv, [(40, 49, 3.0), (41, 56, 2.4), (43, 59, 1.8)], "darkwood", lit_t=5, mid_t=3, shd_t=1, rim_t=0)
    draw_limb(cv, [(43, 47, 2.8), (50, 54, 2.2), (54, 58, 1.7)], "wood", lit_t=4, mid_t=3, shd_t=1, rim_t=0)
    draw_limb(
        cv, [(38, 15, 3.8), (39, 26, 4.4), (39, 36, 4.6)], "yellow", lit_t=5, mid_t=3, shd_t=1, rim_t=0, top_rim_t=2, bark_mat="cedar"
    )
    cv.cyl3(38, 14, 4, 2, 2, "yellow", top_t=4, seed=13)
    cv.P(38, 14, "wood", 3)
    draw_limb(cv, [(37, 22, 3.0), (28, 14, 2.4), (20, 9, 1.7)], "yellow", lit_t=5, mid_t=3, shd_t=1, rim_t=0, top_rim_t=2)
    draw_limb(cv, [(27, 14, 2.0), (22, 18, 1.6)], "yellow", lit_t=4, mid_t=3, shd_t=1, rim_t=0, top_rim_t=2)
    draw_limb(cv, [(31, 17, 2.0), (32, 9, 1.6)], "yellow", lit_t=5, mid_t=3, shd_t=1, rim_t=0, top_rim_t=2)
    draw_limb(cv, [(41, 23, 2.9), (48, 17, 2.2), (55, 19, 1.6)], "yellow", lit_t=4, mid_t=3, shd_t=1, rim_t=0, top_rim_t=2)
    draw_limb(cv, [(36, 30, 2.4), (28, 27, 1.9), (24, 24, 1.5)], "yellow", lit_t=4, mid_t=3, shd_t=1, rim_t=0, top_rim_t=2)
    cv.R(39, 32, 2, 11, "darkwood", 1)
    cv.VL(38, 33, 9, "yellow", 4)

    # --- Snag C (Left foreground shattered hollow stump-snag with clear 3/4 cross-section top plane) ---
    draw_limb(
        cv, [(17, 31, 4.2), (18, 43, 4.6), (17, 53, 4.2)], "yellow", lit_t=4, mid_t=3, shd_t=1, rim_t=0, top_rim_t=2, bark_mat="wood"
    )
    cv.cyl3(17, 30, 4, 2, 3, "yellow", top_t=4, seed=19)
    cv.R(16, 30, 2, 1, "wood", 2)
    draw_limb(cv, [(15, 36, 2.4), (9, 31, 1.9), (6, 28, 1.5)], "yellow", lit_t=5, mid_t=3, shd_t=1, rim_t=0, top_rim_t=2)
    draw_limb(cv, [(15, 48, 2.6), (10, 55, 2.0)], "wood", lit_t=5, mid_t=3, shd_t=1, rim_t=0)
    draw_limb(cv, [(20, 49, 2.5), (24, 56, 1.9)], "wood", lit_t=4, mid_t=3, shd_t=1, rim_t=0)

    # 4. Foreground thorny scrub bushes + crooked 2px thorny boughs
    sculpt_canopy_lobe(cv, [(9, 49, 5.2), (14, 52, 4.8), (7, 53, 4.0)], "midori", tones=(1, 2, 4, 5), crevice_t=1, seed=121)
    sculpt_canopy_lobe(cv, [(43, 52, 5.6), (49, 53, 5.0), (38, 54, 4.4)], "midori", tones=(1, 2, 4, 5), crevice_t=0, seed=127)
    sculpt_canopy_lobe(cv, [(64, 48, 5.8), (70, 51, 5.2), (61, 52, 4.5)], "moss", tones=(1, 2, 3, 5), crevice_t=1, seed=131)
    for pts in (
        [(10, 49, 1.2), (6, 46, 1.1), (4, 45, 0.9)],
        [(47, 51, 1.2), (51, 48, 1.1), (53, 47, 0.9)],
        [(68, 49, 1.2), (72, 46, 1.1), (75, 45, 0.9)],
        [(29, 45, 1.2), (26, 41, 1.0)],
    ):
        draw_limb(cv, pts, "wood", lit_t=4, mid_t=3, shd_t=1, rim_t=0)

    # 5. Tiered glowing amber fungus shelves (`cha` & `aka`) clinging to deadwood bark
    for fx, fy, rx, ry, fm in (
        (36, 36, 5, 2, "cha"),
        (42, 40, 4, 2, "aka"),
        (37, 44, 4, 2, "cha"),
        (19, 40, 4, 2, "cha"),
        (16, 44, 3, 2, "aka"),
        (59, 36, 4, 2, "cha"),
        (62, 40, 3, 2, "aka"),
    ):
        draw_fungus_shelf(cv, fx, fy, rx, ry, mat=fm)

    cv.foot_shadow(6, 57, 68, h=2, mat="ink", t=0)
    cv.foot_shadow(18, 59, 44, h=2, mat="ink", t=1)
    return cv


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for slug, fn in (
        ("wl-w06-grove-banyan-thicket", build_banyan_thicket),
        ("wl-w06-grove-deadwood-stand", build_deadwood_stand),
    ):
        cv = fn(ramps)
        out_path = OUT_DIR / f"{slug}.png"
        cv.save(out_path)
        print(f"Wrote {out_path} ({cv.w}x{cv.h})")


if __name__ == "__main__":
    main()
