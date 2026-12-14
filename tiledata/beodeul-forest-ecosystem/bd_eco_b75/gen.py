#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b75 generator.

Produces 4 woodsman/forager camp props in 1-shot OPRN v5 + Derek Yu v3.1 craft mode:
  1. bd-eco-craft-forager-baskets (32x16, formClass=B, decal=False)
  2. bd-eco-craft-campfire-lit    (32x32, formClass=B, decal=False)
  3. bd-eco-craft-campfire-cold   (32x32, formClass=C, decal=True)
  4. bd-eco-craft-camp-log-seats  (48x32, formClass=B, decal=False)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b75/pieces"


def paint_tuft(
    mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0
) -> None:
    """Paint a crisp 2-5px notched leaf/moss/ash cluster (zero 1px noise, zero smooth ovals)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 3 and h >= 2:
                if dy == 0 and dx == 0 and shape % 2 == 0:
                    continue
                if dy == 0 and dx == w - 1 and shape % 3 != 0:
                    continue
                if dy == h - 1 and dx == w - 1 and shape % 2 == 1:
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def draw_stone_34(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    front_h: int,
    *,
    mat: str = "slate_stone",
    top_base: int = 3,
    fire_center: tuple[int, int] | None = None,
    seed: int = 1,
) -> None:
    """Sculpt a faceted 3/4 river stone with unmistakable 35-45% top plane + shaded front face."""
    pts: set[tuple[int, int]] = set()
    for dy in range(-ry, ry + front_h + 1):
        for dx in range(-rx, rx + 1):
            nx = dx / max(1.0, float(rx))
            jag = (((dx + seed) // 2) % 2) * 0.08
            if dy <= 0:
                ny = dy / max(1.0, float(ry))
                if abs(nx) + abs(ny) * 0.85 <= 1.20 + jag and (nx * nx + ny * ny <= 1.06 + jag):
                    pts.add((cx + dx, cy + dy))
            else:
                eff_dy = max(0.0, dy - front_h) / max(1.0, float(ry))
                if nx * nx + eff_dy * eff_dy <= 1.05 + jag * 0.5:
                    pts.add((cx + dx, cy + dy))

    for (px, py) in pts:
        dx, dy = px - cx, py - cy
        in_top = dy <= max(0, ry - 1) and (
            (dx / max(1.0, float(rx))) ** 2 + ((dy + 0.25) / max(1.0, float(ry))) ** 2 <= 0.95
        )
        _, ct = tex_cluster(px, py, mat, top_base, s=seed + 13, scale=2, amt=0.28)
        if in_top:
            t = ct + (1 if (dx <= 0 and dy <= 0) else 0)
            if dy == max(0, ry - 1) and dx <= 1:
                t = min(4, top_base + 1)
            mc.P(px, py, mat, max(2, min(4, t)))
        else:
            ft = max(1, top_base - 1) - (1 if dx > rx // 3 else 0)
            if (px, py + 1) not in pts or ((px + 1, py) not in pts and dx > 0):
                ft = 0 if dy > ry else max(0, ft - 1)
            mc.P(px, py, mat, max(0, min(3, ft)))

    # Subtle 1px warm firelight rim ONLY on the inner stone edge facing the campfire center
    if fire_center is not None:
        fx, fy = fire_center[0] - cx, fire_center[1] - cy
        flen = max(1.0, math.hypot(fx, fy))
        ux, uy = fx / flen, fy / flen
        for (px, py) in pts:
            nx, ny = px - cx, py - cy
            is_edge = any((px + ox, py + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_edge and (nx * ux + ny * uy) > 1.15:
                mc.P(px, py, "autumn_amber", 4 if py <= cy else 3)


def draw_wicker_basket(
    mc: MaterialCanvas,
    cx: int,
    top_y: int,
    rx: int,
    ry: int,
    wall_h: int,
    *,
    mat_body: str = "oak_bark",
    mat_rim: str = "birch_cream",
    seed: int = 3,
) -> None:
    """Sculpt a 3/4 woven wicker basket with open elliptical rim plane and braided body."""
    mc.foot_shadow(cx - rx + 2, top_y + ry + wall_h - 1, rx * 2 - 2, h=2, mat="oak_bark", t=0)
    for wy in range(wall_h + ry):
        py = top_y + ry - 1 + wy
        cur_rx = max(3.0, rx * (1.0 - max(0, wy - 1) * (0.18 / max(1, wall_h))))
        for dx in range(-rx, rx + 1):
            nx = dx / cur_rx
            if abs(nx) > 1.0:
                continue
            bot_curve = int(round((ry - 1) * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if wy > wall_h - 1 + bot_curve:
                continue
            rib_row = wy // 2
            rib_col = (dx + rx + (2 if rib_row % 2 else 0)) // 3
            weave = 1 if (rib_col % 2 == 0 and wy % 2 == 0) else 0
            base_t = (3 if nx < -0.42 else 2 if nx < 0.22 else 1 if nx < 0.68 else 0) + weave
            if wy == wall_h - 1 + bot_curve or dx == int(math.floor(cur_rx)):
                base_t = 0
            elif wy == 1:
                base_t = max(1, base_t - 1)
            mc.P(cx + dx, py, mat_body, max(0, min(4, base_t)))

    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d = (dx / max(1.0, float(rx))) ** 2 + (dy / max(1.0, float(ry))) ** 2
            if d <= 1.08:
                if d >= 0.56:
                    braid = ((dx + dy + seed) // 2) % 2
                    rt = (4 + braid) if ((dy >= 0 and dx <= rx - 2) or (dx < 0 and dy < 0)) else (2 if dx > rx // 2 else 3 + braid)
                    mc.P(cx + dx, top_y + dy, mat_rim, max(1, min(5, rt)))
                else:
                    mc.P(cx + dx, top_y + dy, mat_body, 0 if dy < 0 else 1)


def gen_forager_baskets(ramps: PaletteRamps) -> None:
    """bd-eco-craft-forager-baskets (32x16, formClass=B, decal=False)."""
    mc = MaterialCanvas(32, 16, ramps)

    # Back-left taller wicker basket (staggered higher in Y: y=1..13)
    draw_wicker_basket(mc, cx=9, top_y=5, rx=7, ry=3, wall_h=6, mat_body="oak_bark", mat_rim="birch_cream", seed=5)
    for hx, hy, hm, ht in (
        (4, 4, "birch_cream", 3), (4, 3, "birch_cream", 4), (5, 2, "birch_cream", 5),
        (6, 1, "birch_cream", 5), (7, 1, "birch_cream", 5), (8, 1, "birch_cream", 4),
        (9, 1, "birch_cream", 4), (10, 1, "birch_cream", 3), (11, 1, "oak_bark", 3),
        (12, 2, "oak_bark", 3), (13, 3, "oak_bark", 2), (14, 4, "oak_bark", 1),
        (5, 3, "oak_bark", 3), (6, 2, "oak_bark", 3), (11, 2, "oak_bark", 2), (12, 3, "oak_bark", 1),
    ):
        mc.P(hx, hy, hm, ht)

    # Stepped 2-5px forest herbs + golden chanterelles in back-left basket
    paint_tuft(mc, 6, 4, 4, 3, "lush_green", 4, shape=1)
    paint_tuft(mc, 5, 3, 3, 2, "lush_green", 6, shape=2)
    paint_tuft(mc, 8, 5, 4, 2, "lush_green", 3, shape=0)
    paint_tuft(mc, 7, 4, 3, 2, "lush_green", 5, shape=3)
    mc.P(9, 6, "oak_foliage", 1)
    for sx in (11, 12, 13):
        mc.P(sx, 6, "birch_cream", 4 if sx < 13 else 2)
    paint_tuft(mc, 11, 4, 4, 2, "ginkgo_gold", 4, shape=1)
    mc.HL(10, 3, 3, "ginkgo_gold", 5)
    mc.HL(11, 5, 3, "autumn_amber", 3)
    paint_tuft(mc, 14, 5, 3, 2, "ginkgo_gold", 3, shape=2)
    mc.HL(13, 4, 2, "ginkgo_gold", 5)

    # Foreground-right wider basket (staggered lower in Y: y=5..15, overlapping back basket)
    for sy in range(7, 13):
        if mc.on(14, sy):
            mc.P(14, sy, "oak_bark", 0)
    draw_wicker_basket(mc, cx=22, top_y=8, rx=7, ry=3, wall_h=5, mat_body="red_cedar", mat_rim="birch_cream", seed=11)
    for px, py, pt in ((14, 8, 4), (14, 9, 2), (29, 8, 2), (29, 9, 1)):
        mc.P(px, py, "birch_cream" if px < 20 else "red_cedar", pt)

    # Crisp 3x3 red apples + chanterelle + herb sprigs inside front basket
    for ax, ay, mid_t, hi_t in ((19, 7, 5, 6), (23, 6, 4, 5), (25, 8, 4, 5)):
        mc.R(ax - 1, ay - 1, 3, 3, "maple_crimson", mid_t)
        mc.P(ax - 1, ay - 1, "maple_crimson", hi_t)
        mc.P(ax, ay - 1, "fungi_berry", 5)
        mc.P(ax + 1, ay + 1, "maple_crimson", 2)
        mc.P(ax, ay + 1, "maple_crimson", 3)

    paint_tuft(mc, 17, 8, 3, 2, "lush_green", 5, shape=0)
    mc.P(18, 9, "lush_green", 2)
    paint_tuft(mc, 22, 8, 3, 2, "ginkgo_gold", 4, shape=1)
    mc.HL(21, 7, 2, "ginkgo_gold", 5)
    mc.P(22, 9, "autumn_amber", 3)
    paint_tuft(mc, 27, 7, 3, 2, "lush_green", 4, shape=2)

    # Restore front braided rim lip in front of produce so contents sit cleanly inside 3/4 rim
    for dx, rt in ((-4, 4), (-3, 5), (-2, 5), (-1, 4), (0, 4), (1, 4), (2, 3), (3, 3)):
        mc.P(22 + dx, 10, "birch_cream", rt)
        mc.P(22 + dx, 11, "red_cedar", 1)
    for dx, rt in ((-4, 4), (-3, 5), (-2, 4), (-1, 4), (0, 3), (1, 3)):
        mc.P(9 + dx, 7, "birch_cream", rt)

    mc.save(OUT_DIR / "bd-eco-craft-forager-baskets.png")


def draw_angled_log(
    mc: MaterialCanvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    rad_x: float,
    rad_y: float,
    *,
    bark_mat: str = "oak_bark",
    debarked_top: bool = False,
    charred_inner: bool = False,
    hot_underside: bool = False,
    end_cap_start: bool = True,
    end_cap_end: bool = False,
    seed: int = 1,
) -> None:
    """Sculpt a 3/4 cylindrical or debarked flat-seat log with 45-deg top-left lighting."""
    steps = max(int(math.hypot(x1 - x0, y1 - y0) * 3.0), 4)
    vx, vy = x1 - x0, y1 - y0
    length = max(0.01, math.hypot(vx, vy))
    # Screen-up perpendicular normal (always pointing up-left/up-right with py_up < 0!)
    px_up = (vy / length) if vx >= 0 else (-vy / length)
    py_up = -abs(vx) / length

    body_pts: dict[tuple[int, int], tuple[float, float, float]] = {}
    for s in range(steps + 1):
        u = s / steps
        cx, cy = x0 + vx * u, y0 + vy * u
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                if (dx / rad_x) ** 2 + (dy / rad_y) ** 2 <= 1.0:
                    px, py = int(round(cx + dx)), int(round(cy + dy))
                    if 0 <= px < mc.w and 0 <= py < mc.h:
                        upness = (dx / rad_x) * px_up + (dy / rad_y) * py_up
                        body_pts[(px, py)] = (u, upness, dy / rad_y)

    for (px, py), (u, upness, rel_y) in body_pts.items():
        is_bot = (px, py + 1) not in body_pts
        is_rt = (px + 1, py) not in body_pts
        if charred_inner and (0.28 <= u <= 0.72):
            if hot_underside and rel_y > 0.15:
                mc.P(px, py, "maple_crimson", 5 if rel_y < 0.55 else 3)
            else:
                mc.P(px, py, "red_cedar", 1 if upness > 0 else 0)
            continue

        if debarked_top and upness > -0.14 and not is_bot:
            base_t = 5 if upness > 0.30 else 4
            _, gt = tex_cluster(px, py, "birch_cream", base_t, s=seed + 19, scale=3, amt=0.28)
            if -0.14 < upness <= 0.08:
                gt = 5
            mc.P(px, py, "birch_cream", max(3, min(6, gt)))
        else:
            _, bt = tex_cluster(px, py, bark_mat, 2, s=seed + 7, scale=3, amt=0.30)
            t = min(4, bt + 1) if upness > 0.32 else (bt if upness > -0.25 else max(0, bt - 1))
            if is_bot or (is_rt and rel_y > 0):
                t = 0
            if hot_underside and rel_y > 0.25 and 0.18 <= u <= 0.82:
                mc.P(px, py, "autumn_amber" if rel_y < 0.6 else "maple_crimson", 4)
            else:
                mc.P(px, py, bark_mat, max(0, min(4, t)))

    # Clean 3/4 elliptical saw-cut end-grain disc (compact, no spiky cog rim)
    for show_cap, cx, cy in ((end_cap_start, x0, y0), (end_cap_end, x1, y1)):
        if not show_cap:
            continue
        irx, iry = max(2, int(rad_x)), max(2, int(rad_y))
        for dy in range(-iry, iry + 1):
            for dx in range(-irx, irx + 1):
                d = (dx / (irx + 0.35)) ** 2 + (dy / (iry + 0.35)) ** 2
                if d <= 0.92:
                    px, py = int(round(cx + dx)), int(round(cy + dy))
                    if d >= 0.58:
                        mc.P(px, py, bark_mat, 2 if (dx <= 0 and dy <= 0) else 0)
                    elif d <= 0.16:
                        mc.P(px, py, "oak_bark", 3)
                    else:
                        mc.P(px, py, "birch_cream", 5 if (dx <= 0 and dy <= 0) else 4)


def gen_campfire_lit(ramps: PaletteRamps) -> None:
    """bd-eco-craft-campfire-lit (32x32, formClass=B, decal=False)."""
    mc = MaterialCanvas(32, 32, ramps)
    cx, cy = 16, 21

    # 1. Back half of 3/4 mossy slate-stone fire-ring (y=12..19)
    for sx, sy, srx, sry, sfh, sd in (
        (11, 15, 3, 2, 2, 1), (16, 14, 4, 2, 2, 2), (21, 15, 3, 2, 2, 3),
        (7, 17, 3, 2, 2, 4), (25, 17, 3, 2, 2, 5),
    ):
        draw_stone_34(mc, sx, sy, srx, sry, sfh, mat="slate_stone", top_base=3, fire_center=(cx, cy), seed=sd)
    paint_tuft(mc, 8, 15, 3, 2, "moss_olive", 3, shape=1)
    paint_tuft(mc, 24, 15, 3, 2, "moss_olive", 2, shape=2)

    # 2. Glowing coal & charred hearth bed (2:1 foreshortened plane)
    for dy in range(-4, 5):
        for dx in range(-9, 10):
            d = (dx / 9.0) ** 2 + (dy / 4.2) ** 2
            if d <= 1.0:
                if d < 0.35:
                    mc.P(cx + dx, cy + dy, "autumn_amber", 5 if (dx + dy) % 3 != 0 else 4)
                elif d < 0.68:
                    mc.P(cx + dx, cy + dy, "maple_crimson", 4 if (dx // 2 + dy) % 2 == 0 else 3)
                else:
                    mc.P(cx + dx, cy + dy, "red_cedar", 1 if dy < 0 else 0)

    # 3. Crossed 3/4 firewood logs inside stone ring
    draw_angled_log(
        mc, 9, 23, 22, 17, 2.0, 1.6,
        bark_mat="oak_bark", charred_inner=True, hot_underside=True, end_cap_start=True, seed=3,
    )
    draw_angled_log(
        mc, 23, 23, 10, 17, 2.0, 1.6,
        bark_mat="red_cedar", charred_inner=True, hot_underside=True, end_cap_start=True, seed=8,
    )

    # 4. Jagged stepped 2-5px campfire flame tongues (zero smooth oval blob, zero dark outline)
    for fx, fy, fw, fh in (
        (15, 5, 2, 3), (14, 7, 4, 3), (13, 9, 6, 4), (12, 12, 8, 4), (11, 15, 10, 5),
        (10, 10, 2, 3), (9, 12, 4, 4), (10, 15, 4, 4),
        (20, 9, 2, 3), (19, 11, 4, 4), (18, 14, 4, 4),
    ):
        mc.R(fx, fy, fw, fh, "maple_crimson", 5)
    for nx, ny in ((15, 5), (10, 10), (21, 9), (9, 12), (22, 11), (11, 19), (20, 19)):
        mc.P(nx, ny, "autumn_amber", 3)
    mc.P(9, 15, None)
    mc.P(22, 14, None)

    for fx, fy, fw, fh in (
        (15, 7, 2, 3), (14, 9, 4, 4), (13, 12, 6, 5), (12, 16, 8, 4), (11, 12, 2, 4), (19, 11, 2, 4),
    ):
        mc.R(fx, fy, fw, fh, "autumn_amber", 4)
    mc.R(14, 10, 3, 3, "autumn_amber", 5)
    mc.R(13, 13, 6, 5, "autumn_amber", 5)
    mc.R(14, 12, 4, 6, "ginkgo_gold", 4)
    mc.R(15, 10, 2, 3, "ginkgo_gold", 4)
    mc.R(14, 14, 4, 4, "ginkgo_gold", 5)
    mc.R(15, 16, 3, 3, "fungi_berry", 5)
    mc.P(15, 15, "fungi_berry", 5)
    mc.R(13, 3, 2, 1, "autumn_amber", 5)
    mc.R(18, 4, 2, 1, "ginkgo_gold", 5)

    # 5. Foreground 3/4 slate river stones overlapping front of firebed (y=20..28)
    for sx, sy, srx, sry, sfh, sd in (
        (6, 21, 3, 2, 3, 6), (26, 21, 3, 2, 3, 7),
        (10, 24, 4, 2, 3, 8), (22, 24, 4, 2, 3, 9), (16, 25, 4, 2, 3, 10),
    ):
        draw_stone_34(mc, sx, sy, srx, sry, sfh, mat="slate_stone", top_base=3, fire_center=(cx, cy - 1), seed=sd)
        mc.foot_shadow(sx - srx + 1, sy + sry + sfh, srx * 2 - 1, h=2, mat="slate_stone", t=0)

    paint_tuft(mc, 5, 22, 3, 2, "moss_olive", 4, shape=0)
    paint_tuft(mc, 8, 26, 3, 2, "moss_olive", 3, shape=2)
    paint_tuft(mc, 24, 26, 3, 2, "moss_olive", 2, shape=1)

    mc.save(OUT_DIR / "bd-eco-craft-campfire-lit.png")


def gen_campfire_cold(ramps: PaletteRamps) -> None:
    """bd-eco-craft-campfire-cold (32x32, formClass=C, decal=True)."""
    mc = MaterialCanvas(32, 32, ramps)
    cx, cy = 16, 17

    # 1. Flat 2:1 foreshortened trampled earth apron (decal=True: zero heavy rectangular foot_shadow!)
    for dy in range(-8, 9):
        for dx in range(-14, 15):
            jag = (((dx + 5) // 3) % 2) * 0.08 + (((dy + 3) // 2) % 2) * 0.06
            d = (dx / 13.8) ** 2 + (dy / 7.6) ** 2
            if d <= 1.0 + jag:
                px, py = cx + dx, cy + dy
                if 0 <= px < 32 and 0 <= py < 32:
                    _, et = tex_cluster(px, py, "red_cedar", 3, s=41, scale=3, amt=0.35)
                    if d > 0.86 and dy > 2:
                        mc.P(px, py, "oak_bark", 1)
                    else:
                        mc.P(px, py, "red_cedar", max(2, min(4, et)))

    # 2. Flat 2:1 warm grey ash bed inside ring (roman_marble + slate_stone 3px clusters)
    for dy in range(-5, 6):
        for dx in range(-9, 10):
            d = (dx / 8.8) ** 2 + (dy / 4.5) ** 2
            if d <= 1.0:
                px, py = cx + dx, cy + dy
                if d < 0.48:
                    _, at = tex_cluster(px, py, "roman_marble", 4, s=23, scale=3, amt=0.32)
                    mc.P(px, py, "roman_marble", max(3, min(5, at)))
                else:
                    _, st = tex_cluster(px, py, "roman_marble", 2, s=31, scale=3, amt=0.30)
                    mc.P(px, py, "roman_marble", max(1, min(3, st)))

    # 3. Collapsed charred wood embers + pale ash drift
    for i in range(8):
        lx, ly = 10 + i, 18 - (i // 3)
        mc.P(lx, ly - 1, "roman_marble", 5 if i % 3 == 0 else 3)
        mc.P(lx, ly, "red_cedar", 1)
        mc.P(lx, ly + 1, "red_cedar", 0)
    for i in range(7):
        rx_p, ry_p = 22 - i, 19 - (i // 3)
        mc.P(rx_p, ry_p - 1, "roman_marble", 4 if i % 2 == 0 else 2)
        mc.P(rx_p, ry_p, "red_cedar", 1)
        mc.P(rx_p, ry_p + 1, "slate_stone", 0)
    mc.R(15, 16, 3, 2, "terracotta", 3)
    mc.R(16, 17, 2, 1, "maple_crimson", 4)
    paint_tuft(mc, 14, 15, 3, 2, "roman_marble", 5, shape=1)

    # 4. Low walkable 3/4 slate stone fire-ring (front_h=1, cool slate tones 2..4)
    for sx, sy, srx, sry, sfh, sd in (
        (11, 12, 3, 2, 1, 11), (16, 11, 3, 2, 1, 12), (21, 12, 3, 2, 1, 13),
        (7, 14, 3, 2, 1, 14), (25, 15, 3, 2, 1, 15),
        (7, 18, 3, 2, 1, 16), (25, 18, 3, 2, 1, 17),
        (11, 21, 3, 2, 1, 18), (21, 21, 3, 2, 1, 19), (16, 22, 3, 2, 1, 20),
    ):
        draw_stone_34(mc, sx, sy, srx, sry, sfh, mat="slate_stone", top_base=3, seed=sd)

    paint_tuft(mc, 9, 12, 3, 2, "moss_olive", 4, shape=0)
    paint_tuft(mc, 23, 13, 3, 2, "moss_olive", 3, shape=1)
    paint_tuft(mc, 6, 16, 3, 2, "moss_olive", 4, shape=2)
    paint_tuft(mc, 22, 22, 3, 2, "moss_olive", 3, shape=3)

    mc.save(OUT_DIR / "bd-eco-craft-campfire-cold.png")


def draw_stone_table_slab(mc: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int) -> None:
    """Sculpt a 3/4 flat rough-hewn stone camp table slab on two squat boulder pedestals."""
    draw_stone_34(mc, x + 4, y + top_h + front_h - 1, 3, 2, 2, mat="slate_stone", top_base=2, seed=31)
    draw_stone_34(mc, x + w - 5, y + top_h + front_h - 1, 3, 2, 2, mat="slate_stone", top_base=2, seed=32)
    mc.foot_shadow(x + 2, y + top_h + front_h + 2, w - 4, h=2, mat="slate_stone", t=0)

    for dy in range(top_h):
        inset = 2 if dy in (0, top_h - 1) else (1 if dy in (1, top_h - 2) else 0)
        for dx in range(inset, w - inset):
            px, py = x + dx, y + dy
            _, ct = tex_cluster(px, py, "slate_stone", 3, s=53, scale=3, amt=0.30)
            tone = ct + (1 if (dy <= 1 and dx < w - 5) else 0)
            if dy == top_h - 1:
                tone = 5
            elif dx == w - inset - 1:
                tone = 2
            mc.P(px, py, "slate_stone", max(2, min(5, tone)))

    paint_tuft(mc, x + 5, y + 2, 4, 2, "slate_stone", 4, shape=1)

    for dy in range(front_h):
        inset = 2 if dy == front_h - 1 else 1
        for dx in range(inset, w - inset):
            px, py = x + dx, y + top_h + dy
            _, ft = tex_cluster(px, py, "slate_stone", 2, s=61, scale=3, amt=0.25)
            tone = 1 if dy == 0 else (0 if (dy == front_h - 1 or dx >= w - inset - 2) else ft)
            mc.P(px, py, "slate_stone", max(0, min(3, tone)))

    # Small terracotta camp mug resting clearly on the flat stone tabletop
    mc.R(x + 10, y + 1, 3, 3, "terracotta", 4)
    mc.VL(x + 12, y + 1, 3, "terracotta", 2)
    mc.HL(x + 10, y + 1, 3, "birch_cream", 5)
    mc.P(x + 13, y + 2, "terracotta", 2)
    mc.HL(x + 10, y + 4, 3, "slate_stone", 2)


def gen_camp_log_seats(ramps: PaletteRamps) -> None:
    """bd-eco-craft-camp-log-seats (48x32, formClass=B, decal=False)."""
    mc = MaterialCanvas(48, 32, ramps)

    # 1. Back-left angled 3/4 debarked mossy log bench (staggered higher: x=3..21, y=3..15)
    mc.foot_shadow(4, 13, 8, h=2, mat="oak_bark", t=0)
    mc.foot_shadow(13, 9, 8, h=2, mat="oak_bark", t=0)
    mc.R(6, 12, 3, 2, "red_cedar", 1)
    mc.R(16, 8, 3, 2, "red_cedar", 1)
    draw_angled_log(
        mc, 5, 11, 19, 5, 2.5, 2.7,
        bark_mat="oak_bark", debarked_top=True, end_cap_start=True, seed=14,
    )
    paint_tuft(mc, 19, 5, 4, 3, "moss_olive", 4, shape=1)
    paint_tuft(mc, 20, 4, 3, 2, "moss_olive", 5, shape=2)
    paint_tuft(mc, 11, 11, 4, 2, "moss_olive", 3, shape=0)

    # 2. Central flat stone camp table slab (staggered mid Y: x=13..29, y=13..24, clear of both benches!)
    draw_stone_table_slab(mc, x=13, y=13, w=17, top_h=6, front_h=3)
    paint_tuft(mc, 14, 20, 3, 2, "moss_olive", 3, shape=2)

    # 3. Foreground-right angled 3/4 debarked mossy log bench (staggered lower: x=30..45, y=16..29)
    mc.foot_shadow(30, 22, 8, h=2, mat="oak_bark", t=0)
    mc.foot_shadow(37, 27, 8, h=2, mat="oak_bark", t=0)
    mc.R(32, 21, 3, 2, "oak_bark", 1)
    mc.R(39, 26, 3, 2, "oak_bark", 0)
    draw_angled_log(
        mc, 31, 18, 43, 24, 2.5, 2.7,
        bark_mat="red_cedar", debarked_top=True, end_cap_start=False, end_cap_end=True, seed=27,
    )
    paint_tuft(mc, 31, 17, 4, 3, "moss_olive", 4, shape=3)
    paint_tuft(mc, 30, 16, 3, 2, "moss_olive", 5, shape=1)
    paint_tuft(mc, 36, 23, 4, 2, "moss_olive", 3, shape=0)

    mc.save(OUT_DIR / "bd-eco-craft-camp-log-seats.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    gen_forager_baskets(ramps)
    gen_campfire_lit(ramps)
    gen_campfire_cold(ramps)
    gen_camp_log_seats(ramps)
    print(f"Generated 4 sprites into {OUT_DIR}")


if __name__ == "__main__":
    main()
