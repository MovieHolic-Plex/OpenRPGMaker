#!/usr/bin/env python3
"""WL06 Micro-Batch 10 generator (wasteland_ruins mutant overgrowth forest).

Generates 2 sprites in 1-shot OPRN v5 + Derek Yu v3.1 craft mode:
  - wl-w06-grove-oasis-copse (64x64, 4x4 tiles, formClass=A)
  - wl-w06-log-pipe-bridge   (80x32, 5x2 tiles, formClass=B)
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/wasteland-ruins.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/wasteland_ruins/wl06_mutant_overgrowth_forest/wl06_b10/pieces"
)


def paint_clay_mass(
    c: MaterialCanvas,
    lobes: list[tuple[float, float, float, float]],
    mat: str,
    *,
    tones: tuple[int, int, int, int, int] = (1, 2, 3, 4, 5),
    seed: int = 1,
    open_sunlit_rim: bool = True,
) -> None:
    """Sculpt overlapping multi-lobed 3D clay volumes with 3-4px leaf/moss clusters and sel-out."""
    pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    all_cx = sum(lb[0] for lb in lobes) / max(1, len(lobes))
    all_cy = sum(lb[1] for lb in lobes) / max(1, len(lobes))

    for k, (cx, cy, rx, ry) in enumerate(lobes):
        for y in range(max(0, int(cy - ry - 1)), min(c.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
                dx = (x + 0.5 - cx) / max(0.5, rx)
                dy = (y + 0.5 - cy) / max(0.5, ry)
                wob = ((h32(x // 3, y // 3, seed + k * 13) % 100) / 100.0 - 0.5) * 0.24
                d = dx * dx + dy * dy + wob
                if d <= 1.0:
                    pts[(x, y)] = (k, dx, dy, max(0.0, d))

    t_deep, t_shd, t_mid, t_lit, t_hi = tones
    for (x, y), (k, dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, d)))
        gx, gy = (x - all_cx) / 20.0, (y - all_cy) / 20.0
        lit = (-0.64 * dx - 0.77 * dy) * 0.64 + (-0.45 * gx - 0.55 * gy) * 0.36 + nz * 0.28
        # Contiguous 3x2 leaf-clump modulation for crisp multi-lobed foliage definition
        cl = ((h32(x // 3, y // 2, seed + 71 + k * 7) % 100) / 100.0 - 0.5) * 0.46
        v = lit + cl
        t = t_hi if v > 0.60 else (t_lit if v > 0.20 else (t_mid if v > -0.16 else (t_shd if v > -0.50 else t_deep)))
        c.P(x, y, mat, t)

    # Inter-lobe occlusion pockets under overlapping upper/front lobes
    for (x, y), (k, dx, dy, _d) in pts.items():
        for ox, oy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            nb = pts.get((x + ox, y + oy))
            if nb is not None and nb[0] < k and (dy > 0.15 or dx > 0.25):
                g = c.get(x + ox, y + oy)
                if g is not None and g[0] == mat:
                    c.P(x + ox, y + oy, mat, max(t_deep, g[1] - 2))

    # Selective outlining: shaded bottom/right overhangs get deep sel-out; sunlit top-left stays open
    for (x, y), (_k, _dx, _dy, _d) in pts.items():
        up_out, dn_out = (x, y - 1) not in pts, (x, y + 1) not in pts
        lf_out, rt_out = (x - 1, y) not in pts, (x + 1, y) not in pts
        if not (up_out or dn_out or lf_out or rt_out):
            continue
        sun_side = (x - all_cx) + (y - all_cy) < -1.0 and not dn_out
        if dn_out or (rt_out and not up_out):
            c.P(x, y, mat, t_deep if dn_out else t_shd)
        elif not open_sunlit_rim and (lf_out or up_out):
            c.P(x, y, mat, t_shd)
        elif sun_side:
            g = c.get(x, y)
            if g is not None:
                c.P(x, y, mat, max(t_mid, min(t_lit, g[1])))


def paint_thick_arc(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    width: float,
    mat: str,
    *,
    t_lit: int,
    t_mid: int,
    t_shd: int,
) -> None:
    """Paint a chunky (>=2-5px) curved limb/frond/root with 45-deg top-left lighting."""
    half = width * 0.5
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
        for s in range(steps + 1):
            u = s / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            r = max(1.15, half * (1.0 - 0.25 * (idx + u) / max(1, len(pts) - 1)))
            ir = int(math.ceil(r + 1))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    if dx * dx + dy * dy <= r * r:
                        bias = -0.65 * dx - 0.75 * dy
                        t = t_lit if bias > 0.32 else (t_mid if bias > -0.35 else t_shd)
                        c.P(int(round(cx + dx)), int(round(cy + dy)), mat, t)


def draw_rock_block_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str = "stone",
    *,
    seed: int = 1,
) -> None:
    """Sculpt an irregular 3/4 boulder slab with a clear 35-45% top plane, bevel, and fissure."""
    for j in range(top_h + front_h):
        in_top = j < top_h
        inset_l = 2 if j in (0, top_h + front_h - 1) else (1 if j in (1, top_h + front_h - 2) else 0)
        inset_r = 2 if j in (0, 1) else (1 if j in (2, top_h + front_h - 1) else 0)
        for i in range(inset_l, max(inset_l, w - inset_r)):
            px, py = x + i, y + j
            if in_top:
                _, t = tex_cluster(px, py, mat, 4, s=seed, scale=3, amt=0.36)
                if j == top_h - 1 and inset_l < i < w - inset_r - 1:
                    t = 5
                elif j == 0 and i > w // 2:
                    t = 3
            else:
                fj = j - top_h
                base_f = 2 if i < w * 0.6 else 1
                _, t = tex_cluster(px, py, mat, base_f, s=seed + 19, scale=3, amt=0.34)
                if fj == 0:
                    t = max(1, t - 1)
                if fj >= front_h - 2:
                    t = max(0, base_f - 1)
                if i == inset_l and fj < front_h - 1:
                    t = 3
                if i >= w - inset_r - 2:
                    t = max(0, t - 1)
            c.P(px, py, mat, max(0, min(c.ramp_len(mat) - 1, t)))
    fx = x + w // 2 + (1 if seed % 2 else -1)
    if front_h >= 4:
        c.R(fx, y + top_h + 1, 2, front_h - 2, mat, 0)
        c.VL(fx + 2, y + top_h + 1, front_h - 2, mat, 3)


def paint_palm_crown(
    c: MaterialCanvas,
    hx: int,
    hy: int,
    scale: float,
    *,
    mat_main: str = "midori",
    mat_accent: str = "green",
    seed: int = 10,
) -> None:
    """Paint a chunky 3/4 multi-lobed desert palm crown with dry skirt & date clusters."""
    for dx in (-4, -1, 2):
        c.R(hx + dx, hy + 1, 3, 4, "yellow", 3 if dx < 0 else 2)
        c.HL(hx + dx, hy + 4, 2, "yellow", 1)
    c.R(hx - 4, hy, 3, 3, "cha", 6)
    c.P(hx - 4, hy, "cha", 7)
    c.P(hx - 2, hy + 2, "cha", 3)
    c.R(hx + 2, hy + 1, 3, 3, "aka", 5)
    c.P(hx + 2, hy + 1, "aka", 6)

    for pts in (
        [(hx, hy - 1), (hx - 7 * scale, hy - 7 * scale), (hx - 13 * scale, hy - 5 * scale)],
        [(hx, hy - 1), (hx + 6 * scale, hy - 7 * scale), (hx + 12 * scale, hy - 4 * scale)],
        [(hx, hy - 2), (hx - 1 * scale, hy - 9 * scale), (hx + 3 * scale, hy - 11 * scale)],
    ):
        paint_thick_arc(c, pts, 4.2 * scale, mat_main, t_lit=5, t_mid=3, t_shd=1)

    paint_clay_mass(
        c,
        [
            (hx - 4 * scale, hy - 4 * scale, 7.5 * scale, 5.0 * scale),
            (hx + 4 * scale, hy - 3 * scale, 7.2 * scale, 5.0 * scale),
            (hx, hy - 6 * scale, 6.8 * scale, 4.8 * scale),
            (hx - 8 * scale, hy - 1 * scale, 6.0 * scale, 4.2 * scale),
            (hx + 8 * scale, hy, 6.0 * scale, 4.4 * scale),
        ],
        mat_main,
        tones=(1, 2, 4, 5, 6),
        seed=seed,
    )

    front_fronds = [
        ([(hx - 1, hy - 2), (hx - 9 * scale, hy - 4 * scale), (hx - 16 * scale, hy + 1 * scale)], True),
        ([(hx - 1, hy - 1), (hx - 7 * scale, hy + 1 * scale), (hx - 13 * scale, hy + 7 * scale)], True),
        ([(hx, hy - 3), (hx - 4 * scale, hy - 9 * scale), (hx - 9 * scale, hy - 8 * scale)], True),
        ([(hx, hy), (hx - 1 * scale, hy + 4 * scale), (hx - 3 * scale, hy + 8 * scale)], True),
        ([(hx + 1, hy - 2), (hx + 9 * scale, hy - 3 * scale), (hx + 15 * scale, hy + 3 * scale)], False),
        ([(hx + 1, hy), (hx + 7 * scale, hy + 3 * scale), (hx + 12 * scale, hy + 9 * scale)], False),
    ]
    for pts, sunlit in front_fronds:
        mx, my = int(round(pts[1][0])), int(round(pts[1][1]))
        if sunlit:
            paint_thick_arc(c, pts, 4.4 * scale, mat_main, t_lit=6, t_mid=5, t_shd=2)
            c.R(mx - 1, my - 1, 3, 2, mat_accent, 4)
            c.P(mx - 1, my - 1, mat_main, 7)
        else:
            paint_thick_arc(c, pts, 4.2 * scale, mat_main, t_lit=4, t_mid=3, t_shd=1)
            c.R(mx, my + 1, 3, 2, mat_main, 1)


def build_oasis_copse(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-grove-oasis-copse (64x64): hardy desert palms & olive shrubs around damp mossy rock."""
    c = MaterialCanvas(64, 64, ramps)

    # Background scrub olive foliage behind trunks
    paint_clay_mass(
        c,
        [(17, 37, 7.5, 5.8), (25, 35, 8.2, 6.0), (35, 36, 7.8, 5.6)],
        "moss",
        tones=(0, 1, 2, 3, 4),
        seed=21,
    )

    # Secondary leaning desert palm trunk (5px wide segmented bark)
    for step in range(7):
        ty, tx = 43 - step * 3, 39 + (step * 5) // 6
        c.R(tx, ty, 5, 3, "floorwood", 3)
        c.VL(tx, ty, 3, "cha", 5)
        c.VL(tx + 1, ty, 2, "floorwood", 4)
        c.VL(tx + 4, ty, 3, "wood", 1)
        c.HL(tx + 1, ty + 2, 4, "wood", 1)

    # Main tall desert palm trunk (5-6px wide segmented fibrous rings)
    for step in range(9):
        ty = 43 - step * 3
        tx = 25 - int(round(math.sin(step * 0.24) * 3.2))
        w = 6 if step < 3 else 5
        c.R(tx, ty, w, 3, "cha", 4)
        c.VL(tx, ty, 3, "cha", 6)
        c.VL(tx + 1, ty, 2, "cha", 5)
        c.VL(tx + w - 1, ty, 3, "cha", 1)
        if w >= 6:
            c.VL(tx + w - 2, ty, 3, "cha", 2)
        c.HL(tx + 1, ty + 2, w - 1, "cha", 2)

    # Damp 3/4 mossy boulder outcrop + recessed spring seep water pocket
    draw_rock_block_34(c, 16, 40, 20, top_h=6, front_h=9, mat="stone", seed=31)
    draw_rock_block_34(c, 33, 42, 19, top_h=6, front_h=10, mat="stone", seed=47)
    draw_rock_block_34(c, 12, 48, 15, top_h=5, front_h=7, mat="pavement", seed=53)
    draw_rock_block_34(c, 39, 49, 15, top_h=5, front_h=7, mat="pavement", seed=61)

    c.R(24, 50, 17, 2, "stone", 0)
    c.HL(25, 51, 15, "pavement", 1)
    for wy in range(52, 58):
        inset = 2 if wy in (52, 57) else 0
        for wx in range(24 + inset, 41 - inset):
            c.P(wx, wy, "teal", 2 if wy == 52 else (3 if (wx + wy) // 3 % 2 == 0 else 4))
    c.HL(27, 53, 5, "glass", 5)
    c.HL(33, 55, 4, "teal", 5)
    c.HL(25, 58, 15, "stone", 3)
    c.HL(25, 59, 15, "stone", 1)

    # Damp moss cushions draped atop boulder shelves
    paint_clay_mass(c, [(22, 41, 6.0, 2.8), (28, 42, 5.2, 2.5)], "lawn", tones=(1, 2, 3, 4, 5), seed=73)
    paint_clay_mass(c, [(39, 43, 5.5, 2.6), (45, 45, 4.8, 2.4)], "midori", tones=(2, 3, 4, 5, 6), seed=79)

    # Left & front-right multi-lobed silvery-olive shrubs with chunky 3px woody stems
    c.R(11, 52, 3, 6, "wood", 2)
    c.VL(11, 52, 6, "wood", 4)
    c.R(16, 53, 3, 5, "wood", 1)
    paint_clay_mass(
        c,
        [(9, 47, 5.8, 4.6), (15, 43, 6.2, 4.8), (19, 47, 5.5, 4.5), (12, 51, 6.4, 4.4), (18, 51, 5.2, 4.0)],
        "moss",
        tones=(0, 1, 2, 4, 5),
        seed=88,
    )

    c.R(49, 53, 3, 5, "wood", 2)
    c.VL(49, 53, 5, "wood", 4)
    paint_clay_mass(
        c,
        [(47, 45, 6.0, 4.6), (54, 47, 6.0, 4.6), (49, 51, 6.2, 4.4), (55, 51, 5.0, 4.0)],
        "midori",
        tones=(1, 2, 4, 5, 6),
        seed=97,
    )
    for bx, by in ((46, 46), (52, 49)):
        c.R(bx, by, 2, 2, "cha", 6)
        c.P(bx + 1, by + 1, "cha", 4)

    # Staggered 3/4 desert palm crowns
    paint_palm_crown(c, 46, 25, 0.78, mat_main="green", mat_accent="midori", seed=111)
    paint_palm_crown(c, 23, 17, 1.02, mat_main="midori", mat_accent="green", seed=131)

    # Grounded 2px contact shadow
    c.foot_shadow(7, 56, 15, h=2, mat="ink", t=0)
    c.foot_shadow(13, 58, 43, h=2, mat="ink", t=0)
    c.foot_shadow(44, 56, 15, h=2, mat="ink", t=0)
    return c


def build_log_pipe_bridge(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-log-pipe-bridge (80x32): fallen 3/4 tree trunk lashed parallel to rusted steel pipe + mossy planks."""
    c = MaterialCanvas(80, 32, ramps)

    # Stone bank abutment wedges under left & right ends
    draw_rock_block_34(c, 3, 20, 11, top_h=4, front_h=5, mat="stone", seed=14)
    draw_rock_block_34(c, 66, 20, 11, top_h=4, front_h=5, mat="stone", seed=28)

    # Back structural member: Rusted 3/4 horizontal industrial steel pipe (x=4..75, y=5..14)
    row_tones = [4, 6, 5, 4, 3, 3, 2, 1, 1, 0]
    for x in range(4, 76):
        py0 = 5 + (1 if 26 <= x <= 53 else 0)
        for dy, base_t in enumerate(row_tones):
            py = py0 + dy
            _, t = tex_cluster(x, py, "steel", base_t, s=41, scale=4, amt=0.25)
            if (h32(x // 5, dy // 3, 93) % 11) in (0, 1, 2):
                rt = 6 if dy in (1, 2) else (5 if dy <= 4 else (3 if dy <= 6 else 1))
                c.P(x, py, "aka", rt)
            else:
                c.P(x, py, "steel", max(0, min(6, t)))

    # Bolted steel coupling flanges (4px wide) & hollow pipe mouths
    for fx in (23, 54):
        fy = 4 + (1 if 26 <= fx <= 53 else 0)
        c.R(fx, fy, 4, 12, "steel", 3)
        c.HL(fx, fy, 4, "steel", 5)
        c.HL(fx, fy + 1, 4, "steel", 6)
        c.VL(fx, fy + 1, 9, "steel", 5)
        c.VL(fx + 3, fy + 1, 10, "steel", 1)
        c.HL(fx, fy + 10, 4, "steel", 1)
        c.HL(fx, fy + 11, 4, "steel", 0)
        c.R(fx + 1, fy + 4, 2, 2, "aka", 4)
        c.R(fx + 1, fy + 8, 2, 2, "steel", 1)

    c.R(2, 6, 3, 8, "steel", 4)
    c.R(2, 7, 2, 6, "ink", 0)
    c.VL(4, 6, 8, "steel", 5)
    c.R(74, 6, 4, 8, "steel", 3)
    c.VL(74, 6, 8, "steel", 5)
    c.R(75, 7, 2, 6, "ink", 0)
    c.R(6, 14, 68, 2, "darkwood", 0)

    # Front structural member: Massive fallen 3/4 tree trunk (5px top bark plane + bevel + front bark)
    for x in range(5, 74):
        y_top = 15 + (-1 if (14 <= x <= 24 or 52 <= x <= 63) else 0)
        for j in range(13):
            py = y_top + j
            if py >= 28:
                continue
            if j < 4:
                _, t = tex_cluster(x, py, "floorwood", 4, s=67, scale=4, amt=0.34)
                c.P(x, py, "floorwood", max(2, min(5, t - (1 if j == 0 else 0))))
            elif j == 4:
                c.P(x, py, "floorwood", 5 if (x // 4) % 3 != 0 else 4)
            else:
                base_w = 3 if j <= 7 else (2 if j <= 10 else 1)
                if (x // 6 + j // 3) % 4 == 0 and j in (7, 8, 10):
                    c.P(x, py, "darkwood", 1)
                else:
                    _, wt = tex_cluster(x, py, "wood", base_w, s=83, scale=4, amt=0.30)
                    c.P(x, py, "wood", max(0, min(5, wt)))

    # Gnarled left root-flare buttress, right sheared heartwood end, and front sawn branch knot
    paint_thick_arc(c, [(9, 16), (4, 14), (1, 15)], 4.0, "wood", t_lit=5, t_mid=3, t_shd=1)
    paint_thick_arc(c, [(10, 21), (5, 24), (2, 27)], 4.2, "wood", t_lit=4, t_mid=2, t_shd=0)
    paint_thick_arc(c, [(11, 24), (7, 27)], 3.4, "darkwood", t_lit=4, t_mid=2, t_shd=0)

    c.R(72, 15, 5, 11, "wood", 2)
    c.R(73, 16, 4, 9, "cha", 6)
    c.R(74, 18, 2, 5, "cha", 4)
    c.HL(73, 16, 3, "cha", 7)
    c.HL(72, 25, 5, "darkwood", 1)

    c.R(38, 21, 6, 6, "wood", 1)
    c.R(39, 22, 4, 4, "cha", 5)
    c.R(40, 23, 2, 2, "cha", 3)
    c.HL(39, 21, 4, "wood", 4)

    # Mossy salvaged 3/4 plank walk top spanning across pipe & log
    plank_specs = [
        (13, 6, 6, 13, "cha"),
        (20, 5, 6, 14, "floorwood"),
        (28, 6, 6, 13, "cha"),
        (35, 5, 6, 14, "floorwood"),
        (45, 6, 6, 13, "cha"),
        (53, 5, 6, 14, "floorwood"),
        (60, 6, 6, 13, "cha"),
    ]
    for px0, py0, pw, top_d, pmat in plank_specs:
        n_stops = c.ramp_len(pmat)
        top_base = n_stops - 3
        for dy in range(top_d):
            for dx in range(pw):
                wx, wy = px0 + dx, py0 + dy
                _, t = tex_cluster(wx, wy, pmat, top_base, s=px0 * 3 + 7, scale=3, amt=0.32)
                if dy == 0:
                    t = max(1, top_base - 1)
                elif dy == top_d - 1:
                    t = min(n_stops - 1, top_base + 1)
                elif dx == 0:
                    t = min(n_stops - 1, t + 1)
                elif dx == pw - 1:
                    t = max(1, t - 1)
                c.P(wx, wy, pmat, t)
        fy = py0 + top_d
        c.R(px0, fy, pw, 2, pmat, max(1, top_base - 2))
        c.P(px0, fy, pmat, top_base - 1)
        c.VL(px0 + pw - 1, fy, 2, pmat, max(0, top_base - 3))
        c.HL(px0, fy + 2, pw, "darkwood", 0)
        c.R(px0 + 2, py0 + 2, 2, 1, "steel", 1)
        c.R(px0 + 2, py0 + top_d - 3, 2, 1, "steel", 1)

    # Weathered 3px hemp lashing ropes binding log and pipe at both ends + mid-gap
    for rx in (9, 42, 67):
        for dy in range(17):
            py, sx = 6 + dy, rx + (dy // 6)
            c.P(sx, py, "yellow", 4 if dy < 11 else 3)
            c.P(sx + 1, py, "yellow", 3 if dy < 11 else 2)
            c.P(sx + 2, py, "yellow", 1 if dy < 11 else 0)
        c.R(rx - 1, 13, 5, 3, "yellow", 2)
        c.HL(rx - 1, 13, 4, "yellow", 4)
        c.HL(rx, 15, 4, "yellow", 0)

    # Damp wasteland moss pads & amber shelf fungi
    paint_clay_mass(c, [(14, 18, 4.2, 2.5), (18, 19, 3.6, 2.2)], "midori", tones=(1, 2, 4, 5, 6), seed=151)
    paint_clay_mass(c, [(30, 8, 4.0, 2.4), (34, 9, 3.4, 2.1)], "lawn", tones=(1, 2, 3, 4, 5), seed=163)
    paint_clay_mass(c, [(58, 18, 4.5, 2.6), (63, 17, 3.8, 2.3)], "midori", tones=(1, 2, 4, 5, 6), seed=179)

    c.R(50, 22, 5, 2, "aka", 6)
    c.HL(51, 22, 3, "aka", 7)
    c.HL(50, 24, 5, "aka", 3)
    c.R(54, 24, 4, 2, "aka", 5)
    c.HL(54, 26, 4, "aka", 2)

    # Grounded 2px contact shadow
    c.foot_shadow(2, 26, 75, h=2, mat="ink", t=0)
    c.foot_shadow(5, 28, 69, h=2, mat="ink", t=0)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for sprite_id, builder in (
        ("wl-w06-grove-oasis-copse", build_oasis_copse),
        ("wl-w06-log-pipe-bridge", build_log_pipe_bridge),
    ):
        canvas = builder(ramps)
        canvas.save(OUT_DIR / f"{sprite_id}.png")
        print(f"Generated {sprite_id}.png ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
