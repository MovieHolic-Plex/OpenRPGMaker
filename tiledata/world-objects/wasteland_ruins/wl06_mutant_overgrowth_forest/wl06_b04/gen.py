#!/usr/bin/env python3
"""Generator for wasteland_ruins forest micro-batch wl06_b04 (4 mutant trees)."""
from __future__ import annotations

import math
from pathlib import Path
import sys

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/wasteland-ruins.json"
)
OUT_DIR = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/tiledata/world-objects/wasteland_ruins/wl06_mutant_overgrowth_forest/wl06_b04/pieces"
)


def draw_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    r0: float,
    r1: float,
    mat: str,
    *,
    lit: int,
    mid: int,
    shd: int,
    drk: int,
    seed: int = 1,
) -> None:
    """Chunky 2-5px 3D cylindrical branch/root with 45-deg top-left lighting & bark clusters."""
    total = max(1, len(pts) - 1)
    painted: dict[tuple[int, int], tuple[float, float]] = {}
    for seg_i in range(total):
        x0, y0 = pts[seg_i]
        x1, y1 = pts[seg_i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
        for s in range(steps + 1):
            u = (seg_i + s / steps) / total
            cx = x0 + (x1 - x0) * (s / steps)
            cy = y0 + (y1 - y0) * (s / steps)
            rad = max(1.15, r0 + (r1 - r0) * u)
            ir = int(math.ceil(rad + 1))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    dist = math.hypot(dx, dy)
                    if dist <= rad:
                        px, py = int(round(cx + dx)), int(round(cy + dy))
                        if 0 <= px < c.w and 0 <= py < c.h:
                            n_lit = (-dx * 0.68 - dy * 0.73) / max(0.8, rad)
                            prev = painted.get((px, py))
                            if prev is None or dist < prev[0]:
                                painted[(px, py)] = (dist, n_lit)
    for (px, py), (_, n_lit) in painted.items():
        grain = ((h32(px // 2, py // 3, seed) % 5) - 2) * 0.14
        v = n_lit + grain
        t = lit if v > 0.36 else mid if v > -0.18 else shd if v > -0.58 else drk
        c.P(px, py, mat, t)


def sculpt_lobe(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str,
    *,
    base: int,
    seed: int,
    tuft: float = 0.16,
    flat_top: float = 0.0,
    hi_mat: str | None = None,
    hi_t: int = 4,
    cast_crease: bool = True,
) -> None:
    """Multi-clustered 3/4 foliage mass with chunky leaf tufts & directional sel-out."""
    n = c.ramp_len(mat)
    mask: dict[tuple[int, int], tuple[float, float, float]] = {}
    x_min = max(0, int(math.floor(cx - rx - 3)))
    x_max = min(c.w - 1, int(math.ceil(cx + rx + 3)))
    y_min = max(0, int(math.floor(cy - ry - 3)))
    y_max = min(c.h - 1, int(math.ceil(cy + ry + 3)))

    for py in range(y_min, y_max + 1):
        for px in range(x_min, x_max + 1):
            dx = (px + 0.5 - cx) / max(1.0, rx)
            dy = (py + 0.5 - cy) / max(1.0, ry)
            if flat_top > 0.0 and dy < 0.0:
                dy *= 1.0 + flat_top
            ang = math.atan2(dy, dx)
            sector = int(round((ang + math.pi) / (math.pi * 2.0) * 11.0)) % 11
            bump = ((h32(sector, seed, 19) % 7) - 3) / 3.0 * tuft
            cluster_bump = ((h32(px // 3, py // 2, seed + 5) % 5) - 2) * 0.04
            d = dx * dx + dy * dy
            if d <= (1.0 + bump + cluster_bump) ** 2:
                mask[(px, py)] = (dx, dy, min(1.0, d))

    # Drop any 1px detached or single-neighbor spur pixels on lobe silhouette
    for _ in range(2):
        spurs = [
            pt
            for pt in mask
            if sum((pt[0] + ox, pt[1] + oy) in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))) <= 1
        ]
        for pt in spurs:
            del mask[pt]

    # Cast 1-2px dark inter-lobe crevice onto already-drawn foliage underneath/behind
    if cast_crease:
        for (px, py), (dx, dy, d) in mask.items():
            if dy > 0.35:
                for cy_off in (1, 2):
                    ny = py + cy_off
                    if (px, ny) not in mask and c.on(px, ny):
                        under = c.get(px, ny)
                        if under and under[0] in ("midori", "moss", "foliage", "green", "lawn"):
                            c.P(px, ny, under[0], max(1 if cy_off == 2 else 0, under[1] - 2))

    # Interior 3-5px contiguous leaf-pad clusters (45-deg top-left lighting)
    for (px, py), (dx, dy, d) in mask.items():
        nz = math.sqrt(max(0.0, 1.0 - d * 0.85))
        cell_x = (px + (py // 2)) // 3
        cell_y = py // 2
        pad = ((h32(cell_x, cell_y, seed + 31) % 7) - 3) * 0.13
        lit = (-dx * 0.62 - dy * 0.76) * 0.78 + nz * 0.34 + pad
        if flat_top > 0.0 and dy < 0.15 and abs(dx) < 0.72:
            lit += 0.22  # emphasize 3/4 flat canopy top plane
        if lit > 0.66:
            dt = 2
        elif lit > 0.26:
            dt = 1
        elif lit > -0.16:
            dt = 0
        elif lit > -0.52:
            dt = -1
        else:
            dt = -2
        tone = max(1, min(n - 1, base + dt))
        if hi_mat is not None and dt >= 2 and (h32(cell_x, cell_y, seed + 71) % 3 == 0):
            c.P(px, py, hi_mat, hi_t)
        else:
            c.P(px, py, mat, tone)

    # Directional sel-out: NEVER wrap sunlit top-left crown in dark outline!
    for (px, py), (dx, dy, _) in mask.items():
        up_out = (px, py - 1) not in mask
        lf_out = (px - 1, py) not in mask
        rt_out = (px + 1, py) not in mask
        dn_out = (px, py + 1) not in mask
        if not (up_out or lf_out or rt_out or dn_out):
            continue
        cur = c.get(px, py)
        if not cur:
            continue
        cm, ct = cur
        if dn_out and dy > 0.22:
            # Shaded underside overhang gets crisp dark sel-out (0..1)
            c.P(px, py, mat, 0 if (dx > 0.15 and dy > 0.55) else 1)
        elif rt_out and dx > 0.35 and dy > -0.10:
            c.P(px, py, mat, max(1, min(ct, base - 2)))
        elif (up_out or lf_out) and (dx + dy < -0.15):
            # Sunlit top-left edge stays open & bright (step base..base+1)
            c.P(px, py, cm, max(ct, min(c.ramp_len(cm) - 2, base)))
        else:
            c.P(px, py, mat, max(2, min(ct, base - 1)))


def draw_slab_wedge(
    c: MaterialCanvas,
    top_pts: list[tuple[float, float]],
    thick: int,
    mat: str,
    *,
    top_t: int = 4,
    front_t: int = 2,
    seed: int = 7,
) -> None:
    """3/4 broken concrete slab wedge with clear 35-45% top plane, bevel, and front face."""
    # Front thickness extruded downward first
    for drop in range(thick, 0, -1):
        shifted = [(x, y + drop) for (x, y) in top_pts]
        t_val = max(0, front_t - 1) if drop == thick else front_t
        c.poly(shifted, lambda x, y, tv=t_val: tex_cluster(x, y, mat, tv, s=seed + 13, scale=3, amt=0.28))
    # Bright 3/4 top plane
    c.poly(top_pts, lambda x, y: tex_cluster(x, y, mat, top_t, s=seed, scale=3, amt=0.26))
    # 1px front-edge bevel highlight + dark bottom lip on slab
    for x in range(c.w):
        ys = [y for y in range(c.h) if c.get(x, y) is not None and c.get(x, y)[0] == mat]
        if not ys:
            continue
    # Trace lower edge of top polygon for crisp 1px front bevel & under-lip shadow
    n_pts = len(top_pts)
    for i in range(n_pts):
        x0, y0 = top_pts[i]
        x1, y1 = top_pts[(i + 1) % n_pts]
        if (y0 + y1) * 0.5 >= sum(p[1] for p in top_pts) / n_pts:
            c.line(int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1)), mat, min(c.ramp_len(mat) - 1, top_t + 1))
            if thick >= 2:
                c.line(int(round(x0)), int(round(y0)) + 1, int(round(x1)), int(round(y1)) + 1, mat, max(1, front_t - 1))


def gen_rebar_oak(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-rebar-oak (48x64): Oak bursting through cracked 3/4 concrete slab + bent rebar."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Broken 3/4 concrete slab plates pushed upward around the bursting trunk base
    left_slab = [(5, 51), (19, 47), (21, 55), (8, 58)]
    right_slab = [(27, 48), (42, 51), (40, 58), (25, 56)]
    back_rubble = [(15, 45), (33, 45), (35, 49), (13, 49)]
    draw_slab_wedge(c, back_rubble, 2, "pavement", top_t=3, front_t=1, seed=11)
    draw_slab_wedge(c, left_slab, 4, "concrete", top_t=4, front_t=2, seed=21)
    draw_slab_wedge(c, right_slab, 4, "concrete", top_t=3, front_t=1, seed=31)

    # Dark fissure crack & soil upheaval in center
    c.poly([(18, 48), (28, 48), (27, 59), (19, 59)], lambda x, y: ("soil", 1 if (x + y) % 3 else 2))

    # 2. Bent rusted rebar rods (2px chunky rods with lit orange-rust top & dark rust underside)
    draw_limb(c, [(9, 51), (5, 45), (7, 41)], 1.3, 1.15, "aka", lit=6, mid=4, shd=2, drk=1, seed=3)
    draw_limb(c, [(37, 51), (42, 46), (44, 43)], 1.3, 1.15, "cha", lit=6, mid=4, shd=2, drk=1, seed=5)
    draw_limb(c, [(16, 56), (12, 59)], 1.25, 1.15, "aka", lit=5, mid=3, shd=2, drk=1, seed=9)

    # 3. Muscular 3/4 oak roots & gnarled trunk bursting up through the fissure
    draw_limb(c, [(21, 47), (16, 53), (11, 58)], 2.5, 1.6, "wood", lit=5, mid=4, shd=2, drk=1, seed=14)
    draw_limb(c, [(25, 47), (30, 54), (35, 59)], 2.5, 1.5, "wood", lit=4, mid=3, shd=1, drk=0, seed=15)
    draw_limb(c, [(23, 55), (23, 59)], 2.3, 1.7, "wood", lit=4, mid=3, shd=2, drk=1, seed=16)

    # Main trunk & upper boughs
    draw_limb(c, [(23, 51), (22, 40), (23, 29)], 4.8, 3.8, "wood", lit=5, mid=3, shd=2, drk=1, seed=22)
    draw_limb(c, [(22, 32), (15, 25), (11, 20)], 3.0, 2.0, "wood", lit=5, mid=3, shd=2, drk=1, seed=23)
    draw_limb(c, [(24, 31), (32, 24), (36, 19)], 2.9, 1.9, "wood", lit=4, mid=3, shd=1, drk=0, seed=24)
    # Deep bark furrow cluster on trunk
    c.VL(23, 35, 9, "darkwood", 1)
    c.VL(24, 38, 8, "darkwood", 2)

    # 4. Multi-lobed 3D oak canopy (8 overlapping lobes, back-to-front, sunlit top-left)
    sculpt_lobe(c, 24, 15, 12, 8, "midori", base=3, seed=101, tuft=0.17, cast_crease=False)
    sculpt_lobe(c, 35, 24, 10, 7, "midori", base=3, seed=102, tuft=0.18)
    sculpt_lobe(c, 12, 24, 10, 7, "midori", base=4, seed=103, tuft=0.18)
    sculpt_lobe(c, 25, 26, 10, 6, "midori", base=3, seed=104, tuft=0.16)
    # Peeking interior branch crotch for depth
    draw_limb(c, [(22, 28), (19, 23)], 1.9, 1.4, "darkwood", lit=4, mid=3, shd=1, drk=0, seed=29)
    draw_limb(c, [(25, 28), (28, 23)], 1.8, 1.4, "darkwood", lit=3, mid=2, shd=1, drk=0, seed=30)
    sculpt_lobe(c, 32, 15, 10, 7, "midori", base=4, seed=105, tuft=0.18)
    sculpt_lobe(c, 15, 14, 10, 7, "midori", base=5, seed=106, tuft=0.18, hi_mat="moss", hi_t=5)
    sculpt_lobe(c, 23, 19, 9, 6, "midori", base=4, seed=107, tuft=0.16)
    sculpt_lobe(c, 22, 9, 9, 6, "midori", base=5, seed=108, tuft=0.19, hi_mat="midori", hi_t=6)

    # 5. Grounded 2px contact shadow under slab & roots
    c.foot_shadow(6, 59, 36, h=2, mat="ink", t=0)
    return c


def gen_scorched_pine(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-scorched-pine (48x64): Asymmetric blast-leaning pine + sage pads & charred ribs."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Scorched 3/4 ash-rock base & exposed roots (y=50..61)
    rock_top = [(14, 53), (27, 51), (31, 55), (16, 56)]
    draw_slab_wedge(c, rock_top, 4, "asphalt", top_t=4, front_t=2, seed=41)
    draw_slab_wedge(c, [(28, 54), (38, 55), (36, 58), (27, 58)], 3, "stone", top_t=3, front_t=1, seed=42)

    # Charred spreading anchor roots
    draw_limb(c, [(25, 52), (19, 57), (13, 59)], 2.4, 1.5, "wood", lit=4, mid=3, shd=2, drk=1, seed=43)
    draw_limb(c, [(28, 52), (34, 57), (39, 59)], 2.3, 1.4, "darkwood", lit=3, mid=2, shd=1, drk=0, seed=44)

    # 2. Blast-leaning pine trunk: sheltered left bark ('wood') + scorched right face ('darkwood')
    trunk_pts = [(26, 53), (28, 43), (26, 31), (23, 19), (21, 10)]
    draw_limb(c, trunk_pts, 4.0, 1.8, "darkwood", lit=4, mid=2, shd=1, drk=0, seed=45)
    # Sheltered surviving bark strip along top-left side of trunk
    sheltered = [(24, 52), (26, 43), (24, 31), (22, 20)]
    draw_limb(c, sheltered, 1.8, 1.2, "wood", lit=5, mid=4, shd=2, drk=1, seed=46)

    # 3. Charred darkwood skeletal blast ribs jutting out on the right & apex (2-3px thick!)
    draw_limb(c, [(27, 41), (35, 38), (41, 35)], 2.0, 1.15, "darkwood", lit=4, mid=2, shd=1, drk=0, seed=47)
    draw_limb(c, [(35, 38), (38, 41)], 1.35, 1.15, "darkwood", lit=3, mid=2, shd=1, drk=0, seed=48)
    draw_limb(c, [(26, 30), (34, 26), (41, 22)], 2.0, 1.15, "darkwood", lit=4, mid=2, shd=1, drk=0, seed=49)
    draw_limb(c, [(35, 26), (39, 28)], 1.35, 1.15, "darkwood", lit=3, mid=2, shd=1, drk=0, seed=50)
    draw_limb(c, [(24, 19), (31, 15), (36, 12)], 1.8, 1.15, "darkwood", lit=4, mid=2, shd=1, drk=0, seed=51)
    draw_limb(c, [(21, 11), (24, 6), (26, 4)], 1.6, 1.15, "darkwood", lit=5, mid=3, shd=1, drk=0, seed=52)
    # Ash-grey char highlights & faint warm scorched soot clusters on deadwood ribs
    for ax, ay in ((37, 36), (38, 36), (38, 24), (39, 23), (34, 14), (25, 6)):
        c.P(ax, ay, "stone", 4)
        c.P(ax, ay + 1, "cha", 3)

    # 4. Left-sweeping surviving limbs + 6 layered dusty sage-green pine needle pads
    draw_limb(c, [(27, 39), (17, 38), (10, 39)], 2.3, 1.4, "wood", lit=4, mid=3, shd=2, drk=1, seed=53)
    draw_limb(c, [(25, 28), (15, 27), (9, 28)], 2.2, 1.4, "wood", lit=5, mid=3, shd=2, drk=1, seed=54)

    # Lower tier pads (dusty sage-green: moss + midori)
    sculpt_lobe(c, 15, 39, 11, 4.8, "midori", base=3, seed=201, tuft=0.15, flat_top=0.35, cast_crease=False)
    sculpt_lobe(c, 22, 35, 8, 4.2, "moss", base=2, seed=202, tuft=0.14, flat_top=0.30)
    # Mid tier pads
    sculpt_lobe(c, 13, 28, 11, 5.0, "moss", base=3, seed=203, tuft=0.16, flat_top=0.35, hi_mat="moss", hi_t=4)
    sculpt_lobe(c, 22, 25, 9, 4.5, "midori", base=4, seed=204, tuft=0.15, flat_top=0.30)
    # Upper sunlit sage needle pads
    sculpt_lobe(c, 15, 18, 10, 4.8, "moss", base=4, seed=205, tuft=0.16, flat_top=0.35, hi_mat="moss", hi_t=5)
    sculpt_lobe(c, 18, 11, 8.5, 4.5, "moss", base=4, seed=206, tuft=0.17, flat_top=0.35, hi_mat="midori", hi_t=6)

    # 5. Grounded 2px base contact shadow
    c.foot_shadow(12, 59, 28, h=2, mat="ink", t=0)
    return c


def gen_spore_acacia(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-spore-acacia (64x48): Wide flat-crowned 3/4 thorny acacia + olive-moss plates."""
    c = MaterialCanvas(64, 48, ramps)

    # 1. Dryland cracked stone/soil root mound (y=37..44) with clear 3/4 top plane
    mound_top = [(20, 39), (41, 38), (44, 42), (18, 42)]
    draw_slab_wedge(c, mound_top, 3, "soil", top_t=4, front_t=2, seed=61)
    draw_slab_wedge(c, [(36, 40), (47, 41), (45, 44), (35, 43)], 2, "stone", top_t=4, front_t=2, seed=62)

    # Spreading dryland roots + mutant golden-ochre spore nodules at root knees
    draw_limb(c, [(29, 39), (22, 42), (15, 44)], 2.3, 1.4, "cedar", lit=5, mid=3, shd=2, drk=1, seed=63)
    draw_limb(c, [(33, 39), (40, 42), (48, 44)], 2.2, 1.4, "cedar", lit=4, mid=3, shd=1, drk=0, seed=64)
    for sx, sy in ((22, 40), (39, 40)):
        c.R(sx, sy, 3, 2, "yellow", 4)
        c.P(sx + 2, sy + 1, "orange", 2)

    # 2. Gnarled trunk & wide umbrella thorny boughs (3-4px thick)
    draw_limb(c, [(31, 40), (30, 33), (31, 26)], 4.2, 3.2, "cedar", lit=5, mid=3, shd=2, drk=1, seed=65)
    # Wide diagonal boughs supporting flat canopy plates
    draw_limb(c, [(30, 29), (20, 24), (11, 19)], 2.8, 1.7, "cedar", lit=5, mid=3, shd=2, drk=1, seed=66)
    draw_limb(c, [(30, 27), (24, 20), (19, 15)], 2.4, 1.6, "cedar", lit=4, mid=3, shd=1, drk=0, seed=67)
    draw_limb(c, [(32, 28), (43, 23), (53, 19)], 2.8, 1.7, "cedar", lit=4, mid=3, shd=1, drk=0, seed=68)
    draw_limb(c, [(32, 26), (39, 19), (44, 14)], 2.3, 1.5, "cedar", lit=4, mid=2, shd=1, drk=0, seed=69)

    # Chunky 2px pale dryland thorns jutting from boughs
    for tx, ty, dx in ((17, 24, -1), (23, 26, 1), (38, 23, -1), (46, 22, 1), (27, 32, -1), (34, 31, 1)):
        c.P(tx, ty, "yellow", 5)
        c.P(tx + dx, ty, "yellow", 4)
        c.P(tx, ty + 1, "cedar", 2)

    # 3. Flat-crowned 3/4 olive-moss canopy plates (7 wide terraced plates across 64px width)
    sculpt_lobe(c, 33, 14, 15, 5.2, "midori", base=3, seed=301, tuft=0.13, flat_top=0.55, cast_crease=False)
    sculpt_lobe(c, 50, 18, 11.5, 4.6, "midori", base=3, seed=302, tuft=0.14, flat_top=0.55)
    sculpt_lobe(c, 13, 18, 11.0, 4.6, "midori", base=4, seed=303, tuft=0.14, flat_top=0.55, hi_mat="moss", hi_t=4)
    sculpt_lobe(c, 39, 16, 12.5, 4.8, "midori", base=4, seed=304, tuft=0.13, flat_top=0.55)
    sculpt_lobe(c, 23, 15, 12.5, 4.8, "moss", base=3, seed=305, tuft=0.14, flat_top=0.55, hi_mat="midori", hi_t=5)
    # Upper tabletop crown plates (clear 35-45% 3/4 flat top plane + spore-olive highlights)
    sculpt_lobe(c, 42, 10, 11.5, 4.4, "midori", base=4, seed=306, tuft=0.13, flat_top=0.60, hi_mat="midori", hi_t=6)
    sculpt_lobe(c, 25, 9, 13.5, 4.6, "midori", base=5, seed=307, tuft=0.14, flat_top=0.60, hi_mat="yellow", hi_t=4)

    # 4. Grounded 2px contact shadow
    c.foot_shadow(15, 44, 34, h=2, mat="ink", t=0)
    return c


def draw_tilted_hazard_drum(c: MaterialCanvas) -> None:
    """3/4 rusted hazard drum with clear elliptical top plane, yellow hazard band & sludge leak."""
    cx, cy, rx, ry, bh = 27, 28, 8, 3, 13
    # Drum cylinder body with rusted steel + faded yellow middle hazard stripe
    for dy in range(bh + ry + 1):
        py = cy + dy
        for dx in range(-rx, rx + 1):
            px = cx + dx + (dy // 5)  # subtle 3/4 rightward tilt
            nx = dx / float(rx)
            bot_y = cy + bh + int(round(ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if py > bot_y:
                continue
            in_band = 5 <= dy <= 8
            is_rib = dy in (4, 9)
            mat = "yellow" if in_band else "steel" if is_rib else "cha"
            base = 3 if in_band else 3 if is_rib else 4
            if abs(dx) == rx or py == bot_y:
                c.P(px, py, mat, 1)
            else:
                sh = 1 if nx < -0.32 else 0 if nx < 0.28 else -1
                if h32(px // 3, py // 2, 77) % 4 == 0 and not is_rib:
                    mat, base = "aka", 3
                c.P(px, py, mat, max(1, base + sh))

    # Clear 35% 3/4 elliptical top plane of drum
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d = (dx / float(rx)) ** 2 + (dy / float(ry)) ** 2
            if d <= 1.08:
                px, py = cx + dx, cy + dy
                if d >= 0.74:
                    c.P(px, py, "steel", 5 if dy > 0 and dx < rx - 1 else 2)
                else:
                    is_rust = h32(px // 2, py // 2, 81) % 3 == 0
                    c.P(px, py, "cha" if is_rust else "steel", 5 if (dx < 1 and dy <= 0) else 4)
    # Dark bung hole & breached side seam on drum
    c.R(29, 27, 3, 2, "ink", 1)
    c.R(31, 35, 3, 2, "ink", 0)


def gen_barrel_fig(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-barrel-fig (48x48): Twisted fig wrapping tilted rusted hazard drum + green sludge."""
    c = MaterialCanvas(48, 48, ramps)

    # 1. Ground soil pad & glowing pale-green sludge puddle (3/4 flat puddle plane at base)
    draw_slab_wedge(c, [(8, 40), (35, 39), (38, 43), (7, 43)], 2, "soil", top_t=3, front_t=1, seed=71)
    c.poly(
        [(27, 40), (42, 39), (44, 43), (40, 45), (26, 44)],
        lambda x, y: ("green", 5 if (x - 34) ** 2 + (y - 42) ** 2 < 11 else 4 if y < 44 else 2),
    )
    c.R(33, 41, 4, 2, "foliage", 6)

    # 2. Tilted 3/4 rusted hazard drum + thick leaking sludge stream from breached seam
    draw_tilted_hazard_drum(c)
    c.poly([(31, 36), (35, 36), (37, 42), (32, 42)], lambda x, y: ("green", 5 if x <= 33 else 4))
    c.VL(32, 37, 5, "foliage", 6)

    # 3. Muscular 3/4 strangler-fig roots wrapping around drum while keeping drum's 3/4 top visible
    draw_limb(c, [(17, 23), (15, 30), (13, 37), (10, 43)], 2.8, 1.6, "cedar", lit=5, mid=4, shd=2, drk=1, seed=82)
    draw_limb(c, [(19, 24), (21, 31), (25, 36), (23, 43)], 2.3, 1.5, "cedar", lit=5, mid=3, shd=2, drk=1, seed=83)
    draw_limb(c, [(21, 24), (24, 26)], 2.0, 1.4, "wood", lit=5, mid=3, shd=2, drk=1, seed=84)
    draw_limb(c, [(35, 29), (38, 35), (39, 40)], 2.0, 1.4, "wood", lit=4, mid=3, shd=1, drk=0, seed=88)
    # Twisted upper fig trunk rising on the left-center of the drum
    draw_limb(c, [(18, 25), (17, 19), (21, 14)], 3.6, 2.7, "cedar", lit=5, mid=3, shd=2, drk=1, seed=85)
    draw_limb(c, [(18, 18), (12, 14)], 2.2, 1.5, "cedar", lit=5, mid=3, shd=2, drk=1, seed=86)
    draw_limb(c, [(22, 17), (31, 14)], 2.2, 1.5, "wood", lit=4, mid=3, shd=1, drk=0, seed=87)

    # 4. Mutant broad-leaf fig canopy (6 overlapping bulbous 3D lobes fed by radioactive sludge)
    sculpt_lobe(c, 24, 11, 11, 6.5, "midori", base=3, seed=401, tuft=0.17, cast_crease=False)
    sculpt_lobe(c, 34, 16, 9.0, 6.0, "midori", base=3, seed=402, tuft=0.18)
    sculpt_lobe(c, 12, 16, 9.0, 6.0, "midori", base=4, seed=403, tuft=0.18, hi_mat="green", hi_t=4)
    sculpt_lobe(c, 23, 17, 8.5, 5.2, "midori", base=4, seed=404, tuft=0.16)
    sculpt_lobe(c, 29, 10, 8.5, 5.5, "midori", base=4, seed=405, tuft=0.17, hi_mat="green", hi_t=4)
    sculpt_lobe(c, 18, 9, 9.5, 5.8, "midori", base=5, seed=406, tuft=0.18, hi_mat="green", hi_t=5)

    # 5. Grounded 2px contact shadow under roots, drum & puddle
    c.foot_shadow(10, 44, 31, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "wl-w06-tree-rebar-oak": gen_rebar_oak,
        "wl-w06-tree-scorched-pine": gen_scorched_pine,
        "wl-w06-tree-spore-acacia": gen_spore_acacia,
        "wl-w06-tree-barrel-fig": gen_barrel_fig,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
