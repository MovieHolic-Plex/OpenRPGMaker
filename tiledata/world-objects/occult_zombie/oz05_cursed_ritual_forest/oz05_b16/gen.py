#!/usr/bin/env python3
"""OZ05 Micro-Batch 16 generator (1-shot v5 + Derek Yu v3.1 mode, <= 480 lines).

Target sprites:
  - oz-w05-fungi-red-single (16x16 px = 1x1, formClass=B, decal=False)
  - oz-w05-rock-talisman-boulder (48x48 px = 3x3, formClass=A, decal=False)
  - oz-w05-water-dark-spring (48x48 px = 3x3, formClass=B, decal=False)
  - oz-w05-rock-root-ledge (48x32 px = 3x2, formClass=B, decal=False)
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/occult-zombie.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def paint_clay_lobe(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str,
    tones: tuple[int, int, int, int],
    *,
    shade_se: bool = True,
) -> None:
    """Sculpt a 3D clay lobe lit from 45-deg top-left with open NW sel-out."""
    t_sh, t_mid, t_lit, t_hi = tones
    inside: set[tuple[int, int]] = set()
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            dx, dy = (x + 0.5 - cx) / max(0.5, rx), (y + 0.5 - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                inside.add((x, y))
    for (x, y) in inside:
        dx, dy = (x + 0.5 - cx) / max(0.5, rx), (y + 0.5 - cy) / max(0.5, ry)
        illum = (-0.68 * dx) + (-0.73 * dy)
        t = t_hi if illum > 0.42 else t_lit if illum > 0.02 else t_mid if illum > -0.36 else t_sh
        c.P(x, y, mat, t)
    if shade_se:
        for (x, y) in inside:
            dx, dy = (x + 0.5 - cx) / max(0.5, rx), (y + 0.5 - cy) / max(0.5, ry)
            if ((x + 1, y) not in inside or (x, y + 1) not in inside) and (dx + dy > 0.18):
                c.P(x, y, mat, max(0, t_sh - 1))


def paint_rock_mass(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    mat_top: str = "stone",
    mat_front: str = "ibushi",
    top_h: int = 6,
    tones_top: tuple[int, int, int] = (4, 5, 6),
    tones_front: tuple[int, int, int, int] = (1, 2, 3, 4),
    seed: int = 3,
) -> None:
    """Sculpt an irregular 3/4 faceted granite mass with 35-45% top plane & sel-out."""
    pts: set[tuple[int, int]] = set()
    c_nw, c_ne, c_se = (3, 4, 3) if w >= 12 else (2, 2, 2)
    for dy in range(h):
        for dx in range(w):
            if (dx + dy < c_nw) or ((w - 1 - dx) + dy < c_ne):
                continue
            if (dx + (h - 1 - dy) < 2) or ((w - 1 - dx) + (h - 1 - dy) < c_se):
                continue
            pts.add((x + dx, y + dy))

    ridge_x = x + int(w * 0.56)
    for (px, py) in pts:
        lx, ly = px - x, py - y
        bevel_y = top_h - 1 + (1 if (w >= 10 and w * 0.25 <= lx <= w * 0.65) else 0)
        if ly <= bevel_y:
            base_t = tones_top[1] if lx < w * 0.62 else tones_top[0]
            _, ct = tex_cluster(px, py, mat_top, base_t, s=seed, scale=3, amt=0.30)
            if ly == bevel_y and 1 <= lx <= w - 3:
                ct = tones_top[2] if lx < w * 0.55 else tones_top[1]
            elif ly == 0:
                ct = tones_top[1] if lx < w * 0.5 else tones_top[0]
            c.P(px, py, mat_top, ct)
        else:
            fy = ly - bevel_y
            bt = (tones_front[3] if fy <= 3 else tones_front[2]) if px < ridge_x else (tones_front[2] if fy <= 2 else tones_front[1])
            _, ct = tex_cluster(px, py, mat_front, bt, s=seed + 13, scale=3, amt=0.32)
            if fy == 1:
                ct = max(tones_front[0], bt - 1)
            c.P(px, py, mat_front, ct)

    for (px, py) in pts:
        if (px, py + 1) not in pts or ((px + 1, py) not in pts and (py - y) > top_h):
            c.P(px, py, "kuro", 1 if px < ridge_x else 0)


def paint_root_path(c: MaterialCanvas, waypoints: list[tuple[float, float, float]]) -> None:
    """Paint a chunky 3-5px gnarled 3/4 tree root with NW lit ridge & SE dark crevice."""
    pts: dict[tuple[int, int], tuple[float, float]] = {}
    for i in range(len(waypoints) - 1):
        x0, y0, r0 = waypoints[i]
        x1, y1, r1 = waypoints[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
        for k in range(steps + 1):
            u = k / steps
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ir = int(math.ceil(rad + 1))
            for py in range(int(cy) - ir, int(cy) + ir + 1):
                for px in range(int(cx) - ir, int(cx) + ir + 1):
                    dx, dy = px + 0.5 - cx, py + 0.5 - cy
                    d2 = (dx * dx + dy * dy) / max(0.35, rad * rad)
                    if d2 <= 1.0:
                        illum = (-0.70 * dx - 0.71 * dy) / max(0.6, rad)
                        prev = pts.get((px, py))
                        if prev is None or d2 < prev[0]:
                            pts[(px, py)] = (d2, illum)

    for (px, py) in pts:
        if (px, py + 1) not in pts and c.on(px, py + 1):
            c.P(px, py + 1, "kuro", 1)
    for (px, py), (_, illum) in pts.items():
        mat_t = ("cedar", 4) if illum > 0.35 else ("wood", 4) if illum > -0.08 else ("wood", 2) if illum > -0.45 else ("darkwood", 1)
        c.P(px, py, mat_t[0], mat_t[1])
    for (px, py) in pts:
        if ((px, py + 1) not in pts or (px + 1, py) not in pts) and (px - 1, py) in pts:
            c.P(px, py, "darkwood", 0)


def paint_talisman(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, slant: int = 0) -> None:
    """Paint a chunky weathered paper talisman (부적) with cinnabar seal glyphs."""
    for dy in range(h):
        ox = slant if dy >= h // 2 else 0
        for dx in range(w):
            px, py = x + ox + dx, y + dy
            t = 2 if (dx == w - 1 or dy == h - 1) else 5 if (dx == 0 or dy == 0) else (4 if dx + dy < (w + h) // 2 else 3)
            c.P(px, py, "yellow", t)
        if c.on(x + ox + w, y + dy):
            c.P(x + ox + w, y + dy, "kuro", 1)
    for dx in range(1, w + 1):
        if c.on(x + slant + dx, y + h):
            c.P(x + slant + dx, y + h, "kuro", 1)
    gx = x + max(1, (w - 2) // 2)
    c.R(gx, y + 1, 2, 2, "red", 3)
    c.R(max(x + 1, gx - 1), y + 4, min(3, w - 2), 2, "maple", 4)
    if h >= 10:
        c.R(gx + slant, y + 7, 2, 2, "red", 2)


def paint_contour_shadow(c: MaterialCanvas, x0: int, x1: int, y_max: int, y_min: int) -> None:
    """Paint a grounded 2px opaque foot_shadow following the bottom sprite contour."""
    for x in range(x0, x1 + 1):
        for y in range(y_max, y_min - 1, -1):
            if c.on(x, y):
                c.foot_shadow(x, y + 1, 1, h=(1 if x in (x0, x1) else 2), mat="ink", t=0)
                break


def build_fungi_red_single(ramps: PaletteRamps) -> MaterialCanvas:
    """16x16 chunky 3/4 crimson fly-agaric mushroom cap with pale warts."""
    c = MaterialCanvas(16, 16, ramps)
    paint_clay_lobe(c, 4.8, 12.2, 3.0, 1.7, "moss", (1, 2, 3, 4))
    paint_clay_lobe(c, 10.8, 12.3, 3.0, 1.7, "midori", (1, 2, 3, 4))

    # Chunky 5-6px bulbous pale stalk (lit NW left, shaded SE right, under-cap shadow)
    for y in range(8, 14):
        sx, w_row = (5, 6) if y >= 11 else (6, 5)
        for dx in range(w_row):
            px = sx + dx
            if y == 8:
                c.P(px, y, "soil", 1 if dx < w_row - 1 else 0)
            elif dx == 0:
                c.P(px, y, "cream", 5)
            elif dx <= w_row - 3:
                c.P(px, y, "yellow", 4 if dx == 1 else 3)
            elif dx == w_row - 2:
                c.P(px, y, "yellow", 2)
            else:
                c.P(px, y, "soil", 1)

    # Multi-lobed 3/4 crimson cap dome (overlapping clay masses, open sunlit NW rim)
    paint_clay_lobe(c, 7.8, 5.2, 5.8, 4.0, "maple", (1, 2, 3, 4), shade_se=True)
    paint_clay_lobe(c, 6.8, 4.4, 4.8, 3.3, "red", (2, 3, 4, 5), shade_se=False)
    paint_clay_lobe(c, 9.8, 5.8, 3.8, 2.7, "maple", (1, 2, 3, 4), shade_se=True)
    c.R(5, 2, 4, 2, "red", 5)
    c.R(3, 4, 3, 2, "red", 4)
    for x, mt in ((3, ("red", 2)), (4, ("maple", 2)), (5, ("maple", 1)), (6, ("maple", 2)),
                  (7, ("maple", 2)), (8, ("maple", 1)), (9, ("maple", 1)), (10, ("maple", 1)),
                  (11, ("maple", 0)), (12, ("maple", 0))):
        c.P(x, 8, mt[0], mt[1])

    # Three chunky 2x2 pale warts embedded inside the 3/4 cap dome
    for wx, wy, hi_t, lo_t in ((4, 3, 6, 4), (8, 3, 5, 3), (6, 6, 5, 3), (10, 5, 4, 2)):
        c.R(wx, wy, 2, 2, "cream" if hi_t >= 5 else "yellow", hi_t)
        c.P(wx + 1, wy + 1, "yellow", lo_t)

    paint_contour_shadow(c, 3, 13, 13, 10)
    return c


def build_rock_talisman_boulder(ramps: PaletteRamps) -> MaterialCanvas:
    """48x48 massive 3/4 mossy granite boulder bound with straw rope & paper talismans."""
    c = MaterialCanvas(48, 48, ramps)
    paint_rock_mass(c, 11, 4, 24, 18, top_h=8, seed=5)
    paint_rock_mass(c, 4, 15, 16, 26, top_h=7, seed=11)
    paint_rock_mass(c, 28, 14, 16, 27, mat_top="flagstone", mat_front="kuro", top_h=7,
                    tones_top=(3, 4, 5), tones_front=(1, 2, 3, 4), seed=17)
    paint_rock_mass(c, 9, 8, 28, 34, top_h=12, seed=23)
    paint_rock_mass(c, 6, 30, 14, 13, top_h=4, tones_top=(3, 4, 5), seed=31)
    paint_rock_mass(c, 27, 31, 15, 12, mat_top="flagstone", mat_front="kuro", top_h=4,
                    tones_top=(2, 3, 4), tones_front=(0, 1, 2, 3), seed=37)

    for dy in range(10):
        cx = 22 + (dy // 4)
        c.R(cx, 21 + dy, 2, 1, "kuro", 1)
        c.P(cx + 2, 21 + dy, "stone", 4)
    for dy in range(8):
        c.R(13 - (dy // 4), 25 + dy, 2, 1, "kuro", 1)

    for cx, cy, rx, ry, mat, tones in (
        (15.5, 9.5, 6.2, 3.8, "midori", (2, 4, 5, 6)),
        (21.5, 11.2, 5.2, 3.4, "moss", (1, 3, 4, 5)),
        (10.0, 17.5, 4.5, 3.0, "midori", (2, 3, 5, 6)),
        (33.5, 16.0, 4.8, 3.0, "moss", (1, 2, 4, 5)),
        (11.5, 39.5, 5.0, 2.6, "moss", (1, 2, 3, 4)),
        (34.0, 40.0, 5.2, 2.5, "midori", (1, 2, 3, 4)),
    ):
        paint_clay_lobe(c, cx, cy, rx, ry, mat, tones)

    # Thick 3px braided straw rope belt (금줄) + central knot
    for x in range(5, 43):
        norm = (x - 23.5) / 18.5
        ry = int(round(24.5 - 3.2 * (norm * norm)))
        twist = ((x + ry) // 3) % 2
        if c.on(x, ry + 3):
            c.P(x, ry + 3, "kuro", 0)
        c.P(x, ry, "straw", 5 if (x < 28 and twist == 0) else 4)
        c.P(x, ry + 1, "yellow", 4 if twist == 0 else 3)
        c.P(x, ry + 2, "straw", 2 if x < 30 else 1)

    c.R(20, 23, 5, 4, "straw", 4)
    c.R(20, 23, 3, 2, "straw", 5)
    c.R(23, 25, 2, 2, "straw", 2)
    c.R(21, 27, 3, 3, "yellow", 3)

    paint_talisman(c, 12, 25, 6, 11, slant=1)
    paint_talisman(c, 27, 25, 6, 10, slant=0)
    paint_talisman(c, 32, 11, 5, 8, slant=0)
    paint_contour_shadow(c, 5, 42, 43, 32)
    return c


def build_water_dark_spring(ramps: PaletteRamps) -> MaterialCanvas:
    """48x48 3/4 mossy stone basin holding dark-slate mirror water & wooden gourd dipper."""
    c = MaterialCanvas(48, 48, ramps)
    paint_rock_mass(c, 9, 4, 15, 14, top_h=6, seed=7)
    paint_rock_mass(c, 24, 5, 15, 13, mat_top="flagstone", top_h=5, tones_top=(3, 4, 5), seed=19)

    cx_b, cy_b, rx_out, ry_out, rx_in, ry_in = 23.5, 25.5, 19.5, 10.8, 13.5, 6.6
    for x in range(4, 44):
        nx = (x + 0.5 - cx_b) / rx_out
        if abs(nx) > 1.0:
            continue
        rim_bot = int(round(cy_b + ry_out * math.sqrt(max(0.0, 1.0 - nx * nx))))
        wall_bot = rim_bot + int(round(10 * (0.72 + 0.28 * math.sqrt(max(0.0, 1.0 - nx * nx)))))
        joint = x in (12, 21, 31, 38)
        for y in range(int(cy_b), min(43, wall_bot + 1)):
            fy = y - rim_bot
            if y >= wall_bot:
                c.P(x, y, "kuro", 0)
            elif joint and fy >= 1:
                c.P(x, y, "kuro", 1)
            else:
                bt = max(1, (3 if nx < -0.15 else 2 if nx < 0.38 else 1) - (1 if fy <= 1 else 0))
                _, ct = tex_cluster(x, y, "ibushi", bt, s=41, scale=3, amt=0.30)
                c.P(x, y, "ibushi", ct)

    for y in range(13, 38):
        for x in range(4, 44):
            dx_o, dy_o = (x + 0.5 - cx_b) / rx_out, (y + 0.5 - cy_b) / ry_out
            dx_i, dy_i = (x + 0.5 - cx_b) / rx_in, (y + 0.5 - cy_b) / ry_in
            d_out, d_in = dx_o * dx_o + dy_o * dy_o, dx_i * dx_i + dy_i * dy_i
            if d_out <= 1.0 and d_in > 1.0:
                ang = math.atan2(dy_o, dx_o) + math.pi
                if abs((ang % (math.pi / 4.0)) - 0.04) < 0.07:
                    c.P(x, y, "ibushi", 2)
                elif d_out > 0.86 and dy_o > 0.15:
                    c.P(x, y, "stone", 6 if dx_o < 0.25 else 5)
                elif d_in < 1.24 and dy_i < 0:
                    c.P(x, y, "ibushi", 2)
                else:
                    bt = max(3, (5 if dx_o + dy_o < 0.15 else 4) - (int(ang / (math.pi / 4.0)) % 2))
                    _, ct = tex_cluster(x, y, "stone", bt, s=53, scale=3, amt=0.26)
                    c.P(x, y, "stone", ct)

    for y in range(18, 33):
        for x in range(10, 38):
            dx_i, dy_i = (x + 0.5 - cx_b) / rx_in, (y + 0.5 - cy_b) / ry_in
            d_in = dx_i * dx_i + dy_i * dy_i
            if d_in <= 1.0:
                dy_w = (y - 2.6 + 0.5 - cy_b) / ry_in
                if dx_i * dx_i + dy_w * dy_w > 1.0:
                    c.P(x, y, "ibushi", 1 if dx_i > 0 else 2)
                elif d_in > 0.78:
                    c.P(x, y, "glass", 0)
                elif dx_i < -0.1 and dy_i > 0.05:
                    c.P(x, y, "tile", 2)
                else:
                    c.P(x, y, "glass" if dx_i + dy_i < 0.2 else "tile", 1)

    c.R(21, 11, 5, 8, "ibushi", 2)
    c.VL(21, 11, 8, "stone", 4)
    c.VL(25, 11, 8, "kuro", 1)
    c.R(22, 12, 3, 9, "glass", 4)
    c.VL(22, 13, 8, "glass", 6)
    c.R(22, 21, 3, 2, "coolwhite", 4)
    c.HL(19, 22, 3, "glass", 4)
    c.HL(25, 22, 3, "glass", 4)
    c.HL(17, 25, 5, "tile", 4)
    c.HL(24, 26, 5, "glass", 3)
    c.HL(14, 28, 4, "coolwhite", 4)

    for cx, cy, rx, ry, mat, tones in (
        (13.0, 12.0, 5.0, 3.2, "midori", (2, 4, 5, 6)),
        (32.5, 12.5, 4.6, 2.8, "moss", (1, 3, 4, 5)),
        (7.5, 23.0, 3.8, 2.6, "midori", (2, 3, 5, 6)),
        (11.0, 38.0, 4.8, 2.8, "moss", (1, 2, 4, 5)),
        (39.0, 35.5, 4.0, 2.6, "midori", (1, 2, 3, 4)),
    ):
        paint_clay_lobe(c, cx, cy, rx, ry, mat, tones)
    c.R(6, 36, 3, 2, "red", 4)
    c.P(6, 36, "red", 5)
    c.R(7, 38, 2, 2, "cream", 4)

    # Wooden gourd dipper resting on front-right stone rim
    c.R(29, 32, 9, 2, "kuro", 1)
    paint_clay_lobe(c, 32.5, 29.5, 4.6, 3.2, "cha", (3, 4, 6, 7))
    c.R(30, 28, 5, 3, "cha", 2)
    c.HL(30, 28, 5, "cha", 1)
    c.HL(29, 27, 6, "cha", 7)
    c.HL(30, 31, 5, "cha", 6)
    for step in range(6):
        hx, hy = 36 + step, 29 + (step // 2)
        c.P(hx, hy, "cha", 6)
        c.P(hx, hy + 1, "cha", 5)
        c.P(hx, hy + 2, "cha", 2)
        if c.on(hx, hy + 3):
            c.P(hx, hy + 3, "kuro", 1)

    paint_contour_shadow(c, 5, 42, 43, 30)
    return c


def build_rock_root_ledge(ramps: PaletteRamps) -> MaterialCanvas:
    """48x32 stepped 3/4 damp grey mountain rock wrapped by gnarled dark tree roots."""
    c = MaterialCanvas(48, 32, ramps)
    paint_rock_mass(c, 2, 8, 15, 19, mat_top="flagstone", top_h=6, tones_top=(3, 4, 5), seed=9)
    paint_rock_mass(c, 32, 7, 14, 20, mat_top="flagstone", mat_front="kuro", top_h=6, tones_top=(3, 4, 5), seed=15)
    paint_rock_mass(c, 7, 3, 29, 17, top_h=7, seed=21)
    paint_rock_mass(c, 5, 15, 16, 13, top_h=5, seed=27)
    paint_rock_mass(c, 18, 13, 25, 15, top_h=6, seed=33)

    c.HL(10, 12, 12, "kuro", 1)
    c.HL(22, 22, 14, "kuro", 1)
    c.HL(23, 23, 12, "stone", 4)

    for cx, cy, rx, ry, mat, tones in (
        (19.5, 4.5, 7.5, 2.5, "soil", (1, 2, 3, 4)),
        (12.0, 5.5, 4.5, 2.5, "midori", (2, 4, 5, 6)),
        (30.5, 5.5, 4.5, 2.4, "moss", (1, 3, 4, 5)),
        (17.5, 15.0, 4.2, 2.3, "moss", (1, 3, 4, 5)),
        (38.5, 17.5, 3.8, 2.3, "midori", (1, 2, 3, 4)),
    ):
        paint_clay_lobe(c, cx, cy, rx, ry, mat, tones)

    # Unified gnarled root collar splitting into 4 chunky 3-5px roots over rock bevels
    paint_root_path(c, [(15.0, 3.5, 2.0), (20.0, 3.0, 2.3), (25.5, 3.5, 2.0)])
    paint_root_path(c, [(19.0, 3.0, 2.3), (19.0, 7.5, 2.2), (18.0, 13.0, 2.1), (13.5, 20.0, 1.8), (11.5, 27.0, 1.5)])
    paint_root_path(c, [(18.5, 12.0, 2.0), (23.5, 16.5, 1.9), (24.5, 22.5, 1.7), (26.5, 27.5, 1.5)])
    paint_root_path(c, [(15.0, 3.5, 1.9), (8.5, 8.5, 1.7), (7.0, 15.5, 1.6), (5.5, 25.5, 1.4)])
    paint_root_path(c, [(25.5, 3.5, 1.9), (31.0, 8.5, 1.8), (33.5, 14.5, 1.8), (36.5, 21.0, 1.6), (35.0, 27.0, 1.4)])

    paint_contour_shadow(c, 3, 44, 28, 20)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "oz-w05-fungi-red-single": build_fungi_red_single,
        "oz-w05-rock-talisman-boulder": build_rock_talisman_boulder,
        "oz-w05-water-dark-spring": build_water_dark_spring,
        "oz-w05-rock-root-ledge": build_rock_root_ledge,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
