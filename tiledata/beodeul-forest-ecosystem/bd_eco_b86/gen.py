#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b86 generator (<=520 lines)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b86/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px stepped pixel tuft/shelf (no smooth domes, no 1px noise)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            elif w >= 3 and h == 2 and dy == 0 and dx == w - 1 and shape % 2 == 1:
                continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def draw_cylinder_stalk(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat: str,
    *,
    tones: tuple[int, int, int, int],
    collar_rows: int = 2,
) -> None:
    """Sculpt a 3D 45-deg top-left lit bulbous fungal stalk or bark limb."""
    t_lit, t_mid, t_shd, t_edge = tones
    y_min = min(p[1] for p in pts)
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 3.0), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad + 0.25)), int(math.ceil(cx + rad - 0.25))
            span = max(1, ix1 - ix0)
            py = int(round(cy))
            for px in range(ix0, ix1 + 1):
                rel = (px - ix0) / float(span)
                if collar_rows > 0 and py <= int(round(y_min)) + collar_rows - 1:
                    tone = t_shd if rel < 0.65 else t_edge
                elif rel <= 0.32:
                    tone = t_lit
                elif rel <= 0.64:
                    tone = t_mid
                elif rel <= 0.86:
                    tone = t_shd
                else:
                    tone = t_edge
                mc.P(px, py, mat, tone)


def fill_pinholes(mc: MaterialCanvas, y_limit: int) -> None:
    """Close accidental 1px interior transparent pinholes surrounded by >=3 opaque neighbors."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(mc.h - 1, y_limit)):
            for x in range(1, mc.w - 1):
                if mc.on(x, y):
                    continue
                valid = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                nbs = [g for g in valid if g is not None]
                if len(nbs) >= 3:
                    best = max(set(nbs), key=nbs.count)
                    fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            mc.P(x, y, mat, t)


def clean_isolated_speckles(mc: MaterialCanvas) -> None:
    """Merge accidental 1px isolated single-tone pixels into adjacent >=2px clusters."""
    updates: list[tuple[int, int, str, int]] = []
    for y in range(mc.h):
        for x in range(mc.w):
            cur = mc.get(x, y)
            if cur is None:
                continue
            nbs = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
            valid = [g for g in nbs if g is not None]
            if valid.count(cur) == 0 and len(valid) >= 3:
                best = max(set(valid), key=valid.count)
                updates.append((x, y, best[0], best[1]))
    for x, y, mat, t in updates:
        mc.P(x, y, mat, t)


def sculpt_mini_glow_shroom(mc: MaterialCanvas, cx: int, base_y: int, cap_mat: str, size: str = "md") -> None:
    """Sculpt a crisp 3/4 stepped glowing cyan or violet mushroom (zero dark top-left outline)."""
    hi = mc.ramp_len(cap_mat) - 1
    if size == "lg":
        for dy in range(4):
            py = base_y - dy
            mc.P(cx - 1, py, "birch_cream", 5 if dy < 2 else 3)
            mc.P(cx, py, cap_mat, hi - 2 if dy < 2 else 2)
            mc.P(cx + 1, py, cap_mat, 1)
        cy = base_y - 4
        rows = [
            (-3, -2, [hi, hi, hi - 1, hi - 2]),
            (-2, -3, [hi, hi, hi - 1, hi - 1, hi - 2, 2]),
            (-1, -3, [hi - 1, hi, hi - 1, hi - 2, hi - 2, 2, 1]),
            (0, -3, [hi - 2, hi - 2, 2, 2, 1, 1, 0]),
            (1, -2, [2, 1, 1, 0, 0]),
        ]
    elif size == "md":
        for dy in range(3):
            py = base_y - dy
            mc.P(cx - 1, py, "birch_cream", 5 if dy == 0 else 3)
            mc.P(cx, py, cap_mat, 2 if dy < 2 else 1)
        cy = base_y - 3
        rows = [
            (-2, -2, [hi, hi, hi - 1, hi - 2]),
            (-1, -3, [hi, hi - 1, hi - 1, hi - 2, 2, 1]),
            (0, -2, [hi - 2, 2, 2, 1, 0]),
        ]
    else:
        mc.P(cx, base_y, "birch_cream", 4)
        mc.P(cx + 1, base_y, cap_mat, 1)
        cy = base_y - 1
        rows = [(-2, -1, [hi, hi - 1, hi - 2]), (-1, -2, [hi, hi - 1, 2, 1]), (0, -1, [2, 1, 0])]
    for dy, dx0, tones in rows:
        for i, tone in enumerate(tones):
            mc.P(cx + dx0 + i, cy + dy, cap_mat, max(0, tone))


def build_glow_fairy_ring(ramps: PaletteRamps) -> MaterialCanvas:
    """48x48 walkable 3/4 elliptical ring of glowing cyan-and-violet mushrooms on dark moss."""
    mc = MaterialCanvas(48, 48, ramps)
    ring_tufts = [
        (24, 13, 9, 4, "oak_foliage", 2, 1),
        (17, 14, 8, 4, "pine_teal", 2, 2),
        (31, 14, 8, 4, "oak_foliage", 1, 0),
        (12, 16, 8, 4, "oak_foliage", 2, 1),
        (36, 16, 8, 4, "pine_teal", 1, 2),
        (8, 19, 7, 5, "oak_foliage", 2, 0),
        (40, 19, 7, 5, "oak_foliage", 1, 1),
        (6, 23, 7, 5, "pine_teal", 2, 2),
        (42, 23, 7, 5, "pine_teal", 1, 0),
        (6, 27, 7, 5, "oak_foliage", 2, 1),
        (41, 27, 7, 5, "oak_foliage", 1, 2),
        (9, 31, 8, 5, "pine_teal", 2, 0),
        (38, 31, 8, 5, "oak_foliage", 1, 1),
        (14, 35, 9, 4, "oak_foliage", 2, 2),
        (33, 35, 9, 4, "pine_teal", 1, 1),
        (20, 37, 9, 4, "oak_foliage", 2, 0),
        (28, 37, 9, 4, "oak_foliage", 1, 2),
        (24, 38, 8, 4, "pine_teal", 2, 1),
    ]
    for tx, ty, tw, th, mat, tone, sh in ring_tufts:
        paint_tuft(mc, tx, ty, tw, th, mat, tone, shape=sh)

    for y in range(10, 42):
        for x in range(2, 46):
            g = mc.get(x, y)
            if g is not None:
                _, ct = tex_cluster(x, y, g[0], g[1], s=31, scale=3, amt=0.34)
                mc.P(x, y, g[0], max(1, min(3, ct)))

    for tx, ty, tw, th, mat, t in (
        (15, 14, 4, 2, "moss_olive", 2),
        (22, 12, 5, 2, "oak_foliage", 3),
        (7, 21, 4, 2, "moss_olive", 2),
        (13, 34, 5, 2, "oak_foliage", 3),
        (21, 36, 5, 2, "moss_olive", 2),
    ):
        paint_tuft(mc, tx, ty, tw, th, mat, t, shape=tx)

    # 1px flat front rim on lower moss edge (decal=True: flat 2:1 plane, zero rectangular foot_shadow)
    snap = [[mc.on(x, y) for x in range(mc.w)] for y in range(mc.h)]
    for y in range(15, 42):
        for x in range(2, 46):
            if snap[y][x] and (y == mc.h - 1 or not snap[y + 1][x]) and y > 23:
                mc.P(x, y, "oak_foliage", 0)

    stations = [
        (23, 14, "glow_cyan", "md", (26, 14, "wisteria_violet", "sm")),
        (15, 16, "wisteria_violet", "md", (18, 15, "glow_cyan", "sm")),
        (32, 16, "glow_cyan", "md", (35, 17, "glow_cyan", "sm")),
        (9, 20, "glow_cyan", "lg", (12, 21, "wisteria_violet", "sm")),
        (39, 21, "wisteria_violet", "md", (37, 22, "glow_cyan", "sm")),
        (7, 27, "wisteria_violet", "lg", (10, 28, "glow_cyan", "sm")),
        (41, 28, "glow_cyan", "lg", (38, 29, "wisteria_violet", "sm")),
        (13, 35, "glow_cyan", "lg", (16, 36, "glow_cyan", "md")),
        (34, 35, "wisteria_violet", "lg", (31, 36, "glow_cyan", "sm")),
        (23, 38, "glow_cyan", "lg", (27, 38, "wisteria_violet", "md")),
    ]
    for sx, sy, m1, sz1, sub in stations:
        paint_tuft(mc, sx, sy + 1, 5, 2, m1, 2, shape=sx)
        first, second = ((sx, sy, m1, sz1), sub) if sx < 24 else (sub, (sx, sy, m1, sz1))
        sculpt_mini_glow_shroom(mc, first[0], first[1], first[2], size=first[3])
        sculpt_mini_glow_shroom(mc, second[0], second[1], second[2], size=second[3])
    return mc


def sculpt_redcap_toadstool(
    mc: MaterialCanvas,
    cx: int,
    cap_cy: int,
    rx: int,
    ry: int,
    stalk_pts: list[tuple[float, float, float]],
    warts: list[tuple[int, int, int, int, int]],
    seed: int,
) -> None:
    """Sculpt one plump 3/4 spotted crimson Amanita toadstool with stepped polygonal cap."""
    draw_cylinder_stalk(mc, stalk_pts, "birch_cream", tones=(6, 5, 2, 0), collar_rows=2)
    sx_top, sy_top, r_top = stalk_pts[0]
    rw = max(3, int(round(r_top * 2)) + 2)
    rx0, ring_y = int(round(sx_top)) - rw // 2, int(round(sy_top)) + 2
    mc.HL(rx0, ring_y, rw - 1, "birch_cream", 5)
    mc.P(rx0 + rw - 1, ring_y, "birch_cream", 1)

    blocks = [
        (0, 0, rx * 2, ry * 2 - 2),
        (0, 1, rx * 2 - 2, ry * 2 - 1),
        (-1, -ry + 2, rx + 2, 4),
        (-rx + 3, 1, 5, ry + 1),
        (rx - 3, 1, 5, ry + 1),
        (0, ry - 1, rx + 3, 3),
    ]
    cap_pts: set[tuple[int, int]] = set()
    for ox, oy, bw, bh in blocks:
        bx, by = cx + ox - bw // 2, cap_cy + oy - bh // 2
        for dy in range(max(2, bh)):
            for dx in range(max(3, bw)):
                if (dy == 0 or dy == bh - 1) and (dx == 0 or dx == bw - 1):
                    continue
                px, py = bx + dx, by + dy
                if 0 <= px < mc.w and 0 <= py < mc.h:
                    cap_pts.add((px, py))

    max_y = {px: max(y for x, y in cap_pts if x == px) for px, _ in cap_pts}
    for px, py in cap_pts:
        nx = (((px // 2) * 2) - cx) / max(1.0, float(rx))
        ny = (((py // 2) * 2) - cap_cy) / max(1.0, float(ry))
        jag = (((px + seed) // 3) - (py // 3)) % 3
        score = -0.58 * nx - 0.82 * ny + (jag - 1) * 0.14
        if score > 0.54:
            mat, t = "maple_crimson", 5
        elif score > 0.14:
            mat, t = "fungi_berry", 3
        elif score > -0.24:
            mat, t = "maple_crimson", 3
        elif score > -0.58:
            mat, t = "maple_crimson", 2
        else:
            mat, t = "maple_crimson", 1

        if py == max_y[px]:
            mat, t = ("birch_cream", 2 if px < cx else 0) if abs(px - cx) <= rx - 3 else ("maple_crimson", 0)
        elif (px + 1, py) not in cap_pts and nx > 0.35 and ny > -0.15:
            mat, t = "maple_crimson", 0 if ny > 0.25 else 1
        elif ((px, py - 1) not in cap_pts or (px - 1, py) not in cap_pts) and nx <= 0.25 and ny <= 0.20:
            mat, t = ("maple_crimson", 5) if (nx < -0.1 and ny < -0.1) else ("fungi_berry", 3)
        mc.P(px, py, mat, t)

    paint_tuft(mc, cx - rx // 3, cap_cy - ry // 2 + 1, max(3, rx - 3), 2, "maple_crimson", 5, shape=seed)
    for ox, oy, ww, wh, wt in warts:
        for dy in range(wh):
            for dx in range(ww):
                px, py = cx + ox + dx, cap_cy + oy + dy
                if (px, py) in cap_pts and py < max_y.get(px, 99):
                    mc.P(px, py, "birch_cream", wt)


def build_giant_redcap_trio(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 oversized 3/4 cluster of three Y-staggered plump crimson-and-cream toadstools."""
    mc = MaterialCanvas(32, 32, ramps)
    paint_tuft(mc, 16, 24, 13, 3, "oak_foliage", 2, shape=1)

    sculpt_redcap_toadstool(
        mc, 18, 7, 8, 5,
        [(18.0, 11.0, 2.3), (18.2, 17.0, 2.7), (18.5, 24.0, 3.3)],
        [(-5, -3, 3, 2, 6), (-1, -4, 2, 2, 6), (-3, 0, 3, 2, 6), (2, -2, 3, 2, 5), (4, 1, 2, 2, 4)],
        seed=7,
    )
    mc.R(15, 16, 2, 5, "birch_cream", 1)

    sculpt_redcap_toadstool(
        mc, 9, 14, 7, 4,
        [(9.0, 17.0, 2.0), (9.2, 22.0, 2.5), (9.5, 27.0, 3.0)],
        [(-4, -2, 3, 2, 6), (0, -3, 2, 2, 6), (-2, 1, 2, 2, 6), (2, 0, 2, 2, 4)],
        seed=13,
    )
    sculpt_redcap_toadstool(
        mc, 22, 19, 6, 4,
        [(21.8, 22.0, 1.8), (22.0, 26.0, 2.3), (22.0, 29.0, 2.7)],
        [(-3, -2, 2, 2, 6), (1, -2, 2, 2, 5), (-1, 0, 2, 2, 6), (2, 1, 2, 1, 4)],
        seed=21,
    )

    for tx, ty, tw, th, mat, t, sh in (
        (6, 27, 5, 3, "oak_foliage", 3, 0),
        (5, 26, 4, 2, "moss_olive", 4, 1),
        (14, 27, 6, 3, "oak_foliage", 2, 2),
        (15, 28, 5, 2, "lush_green", 3, 0),
        (13, 26, 4, 2, "moss_olive", 3, 1),
        (26, 28, 5, 3, "oak_foliage", 1, 2),
        (18, 29, 5, 2, "oak_foliage", 2, 1),
    ):
        paint_tuft(mc, tx, ty, tw, th, mat, t, shape=sh)

    clean_isolated_speckles(mc)
    mc.foot_shadow(5, 28, 10, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(15, 29, 13, h=2, mat="oak_foliage", t=0)
    return mc


def draw_coral_frond(
    mc: MaterialCanvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    mat_hi: str,
    mat_lo: str,
    tones: tuple[int, int, int],
    thick: int = 2,
) -> None:
    """Draw a chunky 2-3px bifurcated 3/4 coral branch with sunlit 3/4 blunt forked crown tips."""
    t_left, t_right, t_tip = tones
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for k in range(steps + 1):
        u = k / float(steps)
        px, py = int(round(x0 + (x1 - x0) * u)), int(round(y0 + (y1 - y0) * u))
        mc.P(px, py, mat_hi, t_left)
        mc.P(px + 1, py, mat_lo if thick == 2 else mat_hi, t_right if thick == 2 else max(1, t_left - 1))
        if thick >= 3:
            mc.P(px + 2, py, mat_lo, t_right)
    # Blunt 3/4 top-plane forked crown tips (brightest at top-left, shaded right underside)
    mc.P(x1 - 1, y1 - 1, mat_hi, t_tip)
    mc.P(x1, y1 - 1, mat_hi, t_tip)
    mc.P(x1 + 1, y1 - 1, mat_hi, max(1, t_tip - 1))
    mc.P(x1 - 1, y1, mat_hi, max(1, t_tip - 1))
    mc.P(x1 + 2, y1, mat_lo, t_right)


def build_coral_gold(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 branching 3/4 golden-amber clavaria coral fungus nestled in damp green moss."""
    mc = MaterialCanvas(32, 32, ramps)
    for tx, ty, tw, th, mat, t in (
        (11, 22, 8, 4, "oak_foliage", 2),
        (21, 21, 8, 4, "lush_green", 2),
        (7, 24, 7, 4, "lush_green", 3),
        (25, 23, 6, 4, "oak_foliage", 1),
    ):
        paint_tuft(mc, tx, ty, tw, th, mat, t, shape=tx)

    paint_tuft(mc, 16, 17, 14, 8, "autumn_amber", 0, shape=2)
    paint_tuft(mc, 16, 14, 15, 7, "autumn_amber", 1, shape=1)
    draw_cylinder_stalk(mc, [(15.5, 19.0, 4.2), (15.5, 24.0, 3.4)], "birch_cream", tones=(5, 4, 2, 1), collar_rows=0)

    for x0, y0, x1, y1 in ((13, 15, 9, 7), (15, 14, 14, 5), (17, 14, 19, 5), (19, 15, 23, 7), (11, 17, 6, 10), (21, 17, 25, 10)):
        draw_coral_frond(mc, x0, y0, x1, y1, mat_hi="ginkgo_gold", mat_lo="autumn_amber", tones=(3, 1, 4), thick=2)

    for cx_p, cy_p in ((12, 12), (16, 11), (20, 12), (9, 14), (22, 14)):
        mc.R(cx_p, cy_p, 2, 2, "autumn_amber", 0)

    for x0, y0, x1, y1, thk in (
        (13, 20, 8, 12, 2), (13, 16, 11, 8, 2), (15, 20, 15, 9, 3),
        (16, 14, 14, 7, 2), (17, 15, 18, 8, 2), (18, 20, 21, 10, 3), (20, 16, 24, 12, 2),
    ):
        draw_coral_frond(mc, x0, y0, x1, y1, mat_hi="ginkgo_gold", mat_lo="autumn_amber", tones=(4, 2, 5), thick=thk)

    for cx_p, cy_p in ((11, 18), (15, 17), (19, 18)):
        mc.R(cx_p, cy_p, 2, 2, "autumn_amber", 0)

    for x0, y0, x1, y1, thk in ((12, 23, 7, 16, 2), (14, 23, 11, 14, 2), (16, 24, 15, 15, 3), (17, 24, 19, 15, 2), (19, 23, 23, 16, 2)):
        draw_coral_frond(mc, x0, y0, x1, y1, mat_hi="ginkgo_gold", mat_lo="autumn_amber", tones=(4, 1, 5), thick=thk)

    fill_pinholes(mc, 24)
    for hx, hy in ((8, 6), (13, 4), (10, 7), (7, 11), (14, 8), (10, 13)):
        mc.R(hx, hy, 2, 1, "ginkgo_gold", 5)

    for tx, ty, tw, th, mat, t, sh in (
        (8, 25, 7, 4, "lush_green", 4, 1),
        (7, 24, 5, 2, "lush_green", 5, 2),
        (13, 27, 7, 4, "lush_green", 3, 0),
        (12, 25, 4, 2, "moss_olive", 4, 1),
        (19, 26, 7, 4, "oak_foliage", 3, 2),
        (24, 24, 6, 4, "oak_foliage", 2, 0),
        (16, 28, 7, 3, "oak_foliage", 2, 1),
    ):
        paint_tuft(mc, tx, ty, tw, th, mat, t, shape=sh)

    clean_isolated_speckles(mc)
    mc.foot_shadow(5, 27, 8, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(11, 29, 13, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(21, 26, 6, h=2, mat="oak_foliage", t=0)
    return mc


def build_amethyst_coral(ramps: PaletteRamps) -> MaterialCanvas:
    """32x16 chunky 3/4 branching violet-indigo coral fungus cluster on angled mossy bark log."""
    mc = MaterialCanvas(32, 16, ramps)

    # 1. Organic 3/4 angled gnarly fallen bark log (clear 3/4 top bark plane + continuous rough bark front face)
    for x in range(3, 29):
        y_top = 9 if x < 12 else (10 if x < 22 else 11)
        if x in (3, 28):
            y_top += 1
        y_bot = 13 if x < 14 else 14
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                tone = 4 if x < 14 else 3
            elif y == y_top + 1:
                tone = 3 if x < 18 else 2
            elif y == y_bot:
                tone = 0
            else:
                tone = 2 if ((x // 3) % 2 == 0 and x < 19) else 1
            mc.P(x, y, "oak_bark", tone)
    # Broken heartwood end-grain facet at lower-right log end
    mc.R(26, 11, 2, 3, "red_cedar", 3)
    mc.P(27, 13, "red_cedar", 1)

    # Asymmetric stepped damp moss cushions hugging top plane of bark (leaving rough bark front visible!)
    for tx, ty, tw, th, mat, t in (
        (8, 10, 6, 2, "lush_green", 4),
        (7, 9, 4, 2, "lush_green", 5),
        (15, 11, 7, 2, "oak_foliage", 3),
        (21, 11, 5, 2, "moss_olive", 3),
    ):
        paint_tuft(mc, tx, ty, tw, th, mat, t, shape=tx)

    # 2. Lower-core indigo base of amethyst coral mass (y=6..11 only, preserving open forked antler notches at y=1..5!)
    paint_tuft(mc, 13, 9, 9, 4, "wisteria_violet", 0, shape=1)
    paint_tuft(mc, 22, 10, 5, 3, "wisteria_violet", 0, shape=2)

    # Back-tier indigo-violet coral antlers with distinct forked notches
    for x0, y0, x1, y1 in ((10, 8, 7, 3), (13, 8, 12, 2), (16, 8, 17, 2), (17, 9, 20, 4)):
        draw_coral_frond(mc, x0, y0, x1, y1, mat_hi="wisteria_violet", mat_lo="wisteria_violet", tones=(2, 0, 5), thick=2)

    # Deep inter-antler indigo crevices
    for cx_p, cy_p in ((9, 5), (14, 5), (18, 6)):
        mc.R(cx_p, cy_p, 2, 3, "wisteria_violet", 0)

    # Foreground chunky bifurcated amethyst clubs (vivid #524cb1/#5a68a8 shafts -> bright #8690c4 3/4 tips)
    for x0, y0, x1, y1, thk in (
        (9, 10, 5, 5, 2),
        (11, 10, 10, 4, 2),
        (14, 11, 15, 4, 2),
        (16, 10, 19, 6, 2),
        (21, 11, 22, 6, 2),
        (23, 11, 25, 8, 2),
    ):
        draw_coral_frond(mc, x0, y0, x1, y1, mat_hi="wisteria_violet", mat_lo="wisteria_violet", tones=(3, 1, 6), thick=thk)

    mc.R(19, 8, 2, 3, "wisteria_violet", 0)
    fill_pinholes(mc, 11)
    # Re-carve crisp V-notches between forked coral tips so antlers read unmistakably at 1x
    for nx, ny in ((9, 1), (9, 2), (14, 1), (14, 2), (19, 2), (19, 3), (20, 4)):
        mc.P(nx, ny, None)

    # Foreground moss tufts tucking coral base into bark
    paint_tuft(mc, 11, 11, 4, 2, "lush_green", 4, shape=2)
    paint_tuft(mc, 17, 12, 4, 2, "oak_foliage", 2, shape=1)

    mc.foot_shadow(4, 14, 10, h=1, mat="oak_foliage", t=0)
    mc.foot_shadow(14, 15, 13, h=1, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-fungi-glow-fairy-ring": build_glow_fairy_ring,
        "bd-eco-fungi-giant-redcap-trio": build_giant_redcap_trio,
        "bd-eco-fungi-coral-gold": build_coral_gold,
        "bd-eco-fungi-amethyst-coral": build_amethyst_coral,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        builder(ramps).save(out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
