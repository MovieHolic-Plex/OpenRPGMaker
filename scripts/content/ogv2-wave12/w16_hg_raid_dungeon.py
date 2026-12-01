#!/usr/bin/env python3
"""Worker W16 — `hunter-gate` Raid Boss Dungeon & Mana Mine structures/props (12 pieces).

Strict 3/4 top-down perspective, locked to `fable-city.json` (`pv=0`, `av=0`, `pure_black=0`).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import TRANSPARENT, Canvas, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Pixel-Art Geometry & Material Helpers
# ---------------------------------------------------------------------------


def draw_line(cv: Canvas, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    """Crisp integer Bresenham line."""
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        cv.px(x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_poly(cv: Canvas, pts: list[tuple[float, float]], col: tuple[int, int, int, int]) -> None:
    """Scanline polygon fill with strict binary-alpha pixel placement."""
    if len(pts) < 3:
        return
    ys = [p[1] for p in pts]
    y_min = max(0, int(math.floor(min(ys))))
    y_max = min(cv.h - 1, int(math.ceil(max(ys))))
    n = len(pts)
    for y in range(y_min, y_max + 1):
        py = y + 0.5
        xs: list[float] = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= py < y2) or (y2 <= py < y1):
                t = (py - y1) / (y2 - y1)
                xs.append(x1 + t * (x2 - x1))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            xa = max(0, int(math.ceil(xs[k] - 0.5)))
            xb = min(cv.w - 1, int(math.floor(xs[k + 1] + 0.5)))
            for x in range(xa, xb + 1):
                cv.px(x, y, col)


def chamfer_slab(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    cut: int,
    riser_h: int,
    ramp: str = "kuro",
    top_i: int = 3,
    hi_i: int = 5,
    front_i: int = 1,
    border_i: int = 0,
) -> None:
    """3/4 octagonal/chamfered stone slab with top plane, bevel highlight, and front step riser."""
    # Front vertical riser (extruded down by riser_h)
    for dy in range(1, riser_h + 1):
        for y in range(y0, y1):
            ry_top = y - y0
            ry_bot = (y1 - 1) - y
            inset = max(0, cut - ry_top, cut - ry_bot)
            xa, xb = x0 + inset, x1 - inset
            col = c(ramp, border_i if dy == riser_h else front_i)
            for x in range(xa, xb):
                if x == xa or x == xb - 1:
                    cv.px(x, y + dy, c(ramp, border_i))
                elif x > (x0 + x1) // 2 + 4 and dy < riser_h:
                    cv.px(x, y + dy, c(ramp, max(border_i, front_i - 1)))
                else:
                    cv.px(x, y + dy, col)

    # Top plane
    for y in range(y0, y1):
        ry_top = y - y0
        ry_bot = (y1 - 1) - y
        inset = max(0, cut - ry_top, cut - ry_bot)
        xa, xb = x0 + inset, x1 - inset
        for x in range(xa, xb):
            is_edge = (
                y == y0
                or y == y1 - 1
                or x == xa
                or x == xb - 1
            )
            if is_edge:
                if y == y1 - 1:
                    cv.px(x, y, c(ramp, max(border_i, top_i - 1)))
                else:
                    cv.px(x, y, c(ramp, border_i))
            elif y == y0 + 1 or (x == xa + 1 and y < (y0 + y1) // 2 + 2):
                cv.px(x, y, c(ramp, hi_i))
            else:
                # Subtle stone joint modulation
                joint = ((x + (y // 5) * 4) % 9 == 0) or (y % 5 == 0 and (x % 7 != 2))
                shade = top_i - 1 if joint else top_i
                if x > (x0 + x1) // 2 + 10 and not joint:
                    shade = max(front_i, top_i - 1)
                cv.px(x, y, c(ramp, shade))


def draw_crystal_prism(
    cv: Canvas,
    bx: float,
    by: float,
    tx: float,
    ty: float,
    half_w: float,
    outline: tuple[int, int, int, int],
    lit_hi: tuple[int, int, int, int],
    lit_mid: tuple[int, int, int, int],
    sh_mid: tuple[int, int, int, int],
    sh_deep: tuple[int, int, int, int],
    glint: tuple[int, int, int, int],
) -> None:
    """Draw a 3D hexagonal faceted crystal prism from base `(bx, by)` to tip `(tx, ty)`."""
    dx = tx - bx
    dy = ty - by
    length = max(1.0, math.hypot(dx, dy))
    nx = -dy / length
    ny = dx / length
    # Ensure normal points left-upward for consistent top-left sunlight
    if nx > 0:
        nx, ny = -nx, -ny

    # Shoulder point ~72% up the shaft
    sx = bx + dx * 0.72
    sy = by + dy * 0.72

    l_base = (bx + nx * half_w, by + ny * half_w)
    r_base = (bx - nx * half_w, by - ny * half_w)
    l_sh = (sx + nx * (half_w * 0.85), sy + ny * (half_w * 0.85))
    r_sh = (sx - nx * (half_w * 0.85), sy - ny * (half_w * 0.85))
    c_sh = (sx + nx * (half_w * 0.12), sy + ny * (half_w * 0.12))
    c_base = (bx + nx * (half_w * 0.10), by + ny * (half_w * 0.10) + 1.5)
    tip = (tx, ty)

    # Outer dark silhouette halo (1px expand via polygon lines after fill)
    # Left sunlit shaft facet
    fill_poly(cv, [l_base, l_sh, c_sh, c_base], lit_mid)
    # Right refractive shadow shaft facet
    fill_poly(cv, [c_base, c_sh, r_sh, r_base], sh_mid)
    # Deep right-bottom edge strip
    r_inner = (bx - nx * (half_w * 0.45), by - ny * (half_w * 0.45))
    rs_inner = (sx - nx * (half_w * 0.42), sy - ny * (half_w * 0.42))
    fill_poly(cv, [r_inner, rs_inner, r_sh, r_base], sh_deep)
    # Top-left bright crown facet
    fill_poly(cv, [l_sh, tip, c_sh], lit_hi)
    # Top-right mid crown facet
    fill_poly(cv, [c_sh, tip, r_sh], lit_mid)

    # Crisp contour lines
    pts_outer = [l_base, l_sh, tip, r_sh, r_base, c_base]
    for i in range(len(pts_outer)):
        p1 = pts_outer[i]
        p2 = pts_outer[(i + 1) % len(pts_outer)]
        draw_line(cv, int(round(p1[0])), int(round(p1[1])), int(round(p2[0])), int(round(p2[1])), outline)

    # Central specular ridge & star glint
    draw_line(cv, int(round(c_base[0])), int(round(c_base[1] - 1)), int(round(c_sh[0])), int(round(c_sh[1])), lit_hi)
    draw_line(cv, int(round(c_sh[0])), int(round(c_sh[1])), int(round(tip[0])), int(round(tip[1] + 1)), glint)
    cv.px(int(round(c_sh[0])), int(round(c_sh[1])), glint)
    cv.px(int(round((l_sh[0] + c_sh[0]) * 0.5)), int(round((l_sh[1] + c_sh[1]) * 0.5)), glint)


def draw_blue_flame(cv: Canvas, cx: int, base_y: int, w_half: int, height: int) -> None:
    """Multi-layered flickering blue-cyan mana flame with white-hot core."""
    for dy in range(height):
        t = dy / max(1, height - 1)  # 0 at bottom, 1 at top tip
        y = base_y - dy
        sway = int(round(math.sin(dy * 0.65) * (1.2 * t)))
        hw = max(0, int(round(w_half * (1.0 - t ** 1.25))))
        for dx in range(-hw - 1, hw + 2):
            x = cx + sway + dx
            dist = abs(dx) / max(1.0, hw + 0.8)
            # Side tongues on lower half
            if 0.2 < t < 0.68 and abs(dx) == hw + 1 and (dy % 3 == 0):
                cv.px(x, y, c("blue", 3))
                continue
            if abs(dx) > hw:
                continue
            if dist > 0.78 or t > 0.86:
                col = c("blue", 3) if t < 0.92 else c("navy", 3)
            elif dist > 0.52 or t > 0.68:
                col = c("glass", 4) if (dx + dy) % 2 == 0 else c("teal", 4)
            elif dist > 0.26 or t > 0.42:
                col = c("glass", 6)
            else:
                col = c("white", 6)
            cv.px(x, y, col)
    # Floating mana sparks
    cv.px(cx - max(2, w_half // 2), base_y - height - 1, c("glass", 5))
    cv.px(cx + max(1, w_half // 2), base_y - height + 1, c("teal", 5))


def draw_rune_glyph(cv: Canvas, cx: int, cy: int, variant: int = 0, bright: bool = True) -> None:
    """Compact glowing ancient rune glyph with soft mana halo."""
    halo = c("blue", 3)
    mid = c("glass", 5)
    core = c("glass", 6) if bright else c("teal", 4)
    patterns = [
        [(0, -2), (-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1), (0, 2)],
        [(-1, -2), (0, -2), (1, -1), (0, 0), (-1, 1), (0, 2), (1, 2)],
        [(0, -2), (0, -1), (-1, 0), (0, 0), (1, 0), (0, 1), (-1, 2)],
        [(-1, -2), (1, -2), (0, -1), (0, 0), (-1, 1), (1, 1), (0, 2)],
    ]
    pts = patterns[variant % len(patterns)]
    for dx, dy in pts:
        for hx, hy in ((dx - 1, dy), (dx + 1, dy), (dx, dy - 1), (dx, dy + 1)):
            cur = cv.get(cx + hx, cy + hy)
            if cur[3] == 255 and cur not in (core, mid):
                # Subtle dark-blue glow tint only inside stone channel
                if abs(hx) <= 2 and abs(hy) <= 3:
                    cv.px(cx + hx, cy + hy, halo)
    for i, (dx, dy) in enumerate(pts):
        cv.px(cx + dx, cy + dy, core if i % 2 == 0 else mid)


def draw_craggy_rock_base(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    ramp: str = "kuro",
    vein_col: tuple[int, int, int, int] | None = None,
) -> None:
    """Chunky 3/4 cavern rock outcrop with stepped stone ledges, vertical cliff facets & mana veins."""
    # Ground contact shadow
    cv.ellipse_fill(cx + 1, cy + 4, rx + 1, ry - 1, c("asphalt", 0))

    # Stepped angular boulder blocks forming a 3/4 rock outcrop (y = cy-ry .. cy+ry+2)
    boulders = [
        # Rear-left upper rock shoulder
        [(cx - rx + 4, cy - 1), (cx - rx // 2, cy - ry - 2), (cx + 2, cy - ry - 1), (cx - 2, cy + 4), (cx - rx + 3, cy + 4)],
        # Rear-right upper rock shoulder
        [(cx - 1, cy - ry - 1), (cx + rx - 5, cy - ry), (cx + rx - 1, cy + 1), (cx + rx - 3, cy + 5), (cx + 1, cy + 4)],
        # Front-left jagged cliff face
        [(cx - rx + 1, cy + 1), (cx - rx // 2 + 2, cy - 2), (cx - 2, cy + 1), (cx - 3, cy + ry + 1), (cx - rx + 4, cy + ry)],
        # Front-center stepped ledge
        [(cx - 6, cy + 1), (cx + 8, cy + 1), (cx + 10, cy + ry + 2), (cx - 8, cy + ry + 2)],
        # Front-right jagged cliff face
        [(cx + 4, cy), (cx + rx - 2, cy - 1), (cx + rx, cy + 4), (cx + rx - 5, cy + ry + 1), (cx + 5, cy + ry + 1)],
    ]
    shades = [2, 1, 2, 2, 1]
    for poly, sh_i in zip(boulders, shades):
        fill_poly(cv, poly, c(ramp, sh_i))
        for i in range(len(poly)):
            p1, p2 = poly[i], poly[(i + 1) % len(poly)]
            draw_line(cv, p1[0], p1[1], p2[0], p2[1], c(ramp, 0))

    # Top-left sunlit rock shelf planes (3/4 top surfaces on boulders)
    top_planes = [
        [(cx - rx + 3, cy + 1), (cx - rx // 2 + 2, cy - 1), (cx - 3, cy + 1), (cx - rx + 6, cy + 3)],
        [(cx - 5, cy + 2), (cx + 7, cy + 2), (cx + 5, cy + 5), (cx - 6, cy + 5)],
        [(cx + 6, cy + 1), (cx + rx - 3, cy), (cx + rx - 4, cy + 3), (cx + 7, cy + 3)],
    ]
    for tp in top_planes:
        fill_poly(cv, tp, c("brick" if ramp == "ink" else ramp, 2 if ramp == "ink" else 3))
        draw_line(cv, tp[0][0], tp[0][1], tp[1][0], tp[1][1], c("aka" if ramp == "ink" else ramp, 3 if ramp == "ink" else 4))

    if vein_col is not None:
        draw_line(cv, cx - rx // 2, cy + 3, cx - 4, cy + 7, vein_col)
        draw_line(cv, cx + 2, cy + 4, cx + 6, cy + 9, vein_col)
        draw_line(cv, cx + 9, cy + 2, cx + rx - 6, cy + 6, vein_col)


# ---------------------------------------------------------------------------
# 1. hg-dng-boss-throne-altar (structure, 6x6 = 96x96)
# ---------------------------------------------------------------------------


def make_boss_throne_altar() -> Canvas:
    cv = Canvas(6, 6)  # 96x96

    # Ground contact shadow around multi-tier altar
    cv.ellipse_fill(48, 66, 44, 27, c("asphalt", 0))
    cv.rect(31, 86, 66, 95, c("asphalt", 0))

    # Tier 1: Outer chamfered dark obsidian platform (x=4..92, y=36..87, riser=5)
    chamfer_slab(cv, 4, 36, 92, 87, cut=12, riser_h=5, ramp="kuro", top_i=2, hi_i=4, front_i=1, border_i=0)
    # Tier 2: Mid sanctum dais (x=13..83, y=27..76, riser=5)
    chamfer_slab(cv, 13, 27, 83, 76, cut=10, riser_h=5, ramp="kuro", top_i=3, hi_i=4, front_i=1, border_i=0)
    # Tier 3: Upper throne dais (x=23..73, y=19..58, riser=4)
    chamfer_slab(cv, 23, 19, 73, 58, cut=7, riser_h=4, ramp="pavement", top_i=2, hi_i=4, front_i=1, border_i=0)

    # Glowing Blue Magic Circle on Sanctum Floor (centered at 48, 49)
    mcx, mcy = 48, 49
    for deg in range(0, 360, 2):
        rad = math.radians(deg)
        # Outer arcane ring (rx=24, ry=11)
        ox = int(round(mcx + math.cos(rad) * 24))
        oy = int(round(mcy + math.sin(rad) * 11))
        cv.px(ox, oy, c("blue", 4) if deg % 12 else c("glass", 6))
        # Inner arcane ring (rx=16, ry=7)
        ix = int(round(mcx + math.cos(rad) * 16))
        iy = int(round(mcy + math.sin(rad) * 7))
        cv.px(ix, iy, c("glass", 5) if deg % 20 else c("white", 6))
    # Hexagram rune lines across magic circle
    hex_pts = [
        (int(round(mcx + math.cos(math.radians(a)) * 16)), int(round(mcy + math.sin(math.radians(a)) * 7)))
        for a in (0, 60, 120, 180, 240, 300)
    ]
    for i in (0, 2, 4):
        p1, p2 = hex_pts[i], hex_pts[(i + 2) % 6]
        draw_line(cv, p1[0], p1[1], p2[0], p2[1], c("blue", 3))
    for i in (1, 3, 5):
        p1, p2 = hex_pts[i], hex_pts[(i + 2) % 6]
        draw_line(cv, p1[0], p1[1], p2[0], p2[1], c("teal", 3))
    cv.ellipse_fill(mcx, mcy, 4, 2, c("glass", 5))
    cv.px(mcx, mcy, c("white", 6))

    # Central Grand Staircase with Glowing Blue Mana Circuit Runner (x=33..63, y=57..93)
    cv.rect(32, 57, 64, 94, c("kuro", 0))
    for step in range(6):
        sy = 57 + step * 6
        # Step stone balustrades on left & right
        cv.rect(32, sy, 36, sy + 6, c("kuro", 2))
        cv.px(33, sy, c("kuro", 4))
        cv.rect(60, sy, 64, sy + 6, c("kuro", 1))
        cv.px(61, sy, c("kuro", 3))
        # Step tread (top plane 3px) + riser (front 3px)
        cv.rect(36, sy, 60, sy + 3, c("pavement", 3))
        cv.hline(36, 60, sy, c("pavement", 4))
        cv.rect(36, sy + 3, 60, sy + 6, c("kuro", 1))
        cv.hline(36, 60, sy + 5, c("kuro", 0))
        # Glowing blue magic carpet/circuit inlaid in stairs
        cv.rect(41, sy, 55, sy + 3, c("navy", 2))
        cv.rect(41, sy + 3, 55, sy + 5, c("navy", 1))
        cv.hline(42, 54, sy + 1, c("glass", 5))
        cv.vline(43, sy, sy + 5, c("blue", 4))
        cv.vline(52, sy, sy + 5, c("blue", 4))
        cv.px(47, sy + 1, c("white", 6))
        cv.px(48, sy + 1, c("glass", 6))

    # Abyss Monarch Obsidian Throne (top center x=31..65, y=2..43)
    # Jagged spiked backrest silhouette
    spires = [
        # Outer left blade spire
        [(33, 32), (31, 13), (35, 8), (39, 16), (39, 32)],
        # Inner left horn spire
        [(38, 30), (39, 9), (43, 4), (45, 13), (45, 30)],
        # Central tall monarch crown spire
        [(44, 30), (45, 6), (48, 2), (51, 6), (52, 30)],
        # Inner right horn spire
        [(51, 30), (51, 13), (53, 4), (57, 9), (58, 30)],
        # Outer right blade spire
        [(57, 32), (57, 16), (61, 8), (65, 13), (63, 32)],
    ]
    for idx, poly in enumerate(spires):
        fill_poly(cv, poly, c("kuro", 2 if idx <= 2 else 1))
        for i in range(len(poly)):
            p1, p2 = poly[i], poly[(i + 1) % len(poly)]
            draw_line(cv, p1[0], p1[1], p2[0], p2[1], c("kuro", 0))
        # Bevel highlight on left edge of each obsidian spire
        draw_line(cv, poly[0][0] + 1, poly[0][1] - 2, poly[1][0] + 1, poly[1][1] + 1, c("kuro", 5))
        draw_line(cv, poly[1][0] + 1, poly[1][1] + 1, poly[2][0], poly[2][1] + 1, c("steel", 4))

    # Backrest central obsidian slab & glowing Abyss Core Gem
    cv.outline_box(39, 13, 57, 32, c("ink", 1), c("kuro", 0), hi=c("kuro", 4))
    # Glowing core diamond on backrest
    fill_poly(cv, [(48, 15), (52, 20), (48, 25), (44, 20)], c("blue", 4))
    fill_poly(cv, [(48, 17), (50, 20), (48, 23), (46, 20)], c("glass", 6))
    cv.px(48, 19, c("white", 6))
    cv.px(48, 20, c("white", 6))
    # Glowing blue rune veins radiating on throne back
    draw_line(cv, 41, 15, 44, 19, c("glass", 5))
    draw_line(cv, 54, 15, 51, 19, c("teal", 4))

    # Throne 3/4 Seat & Clawed Armrests (y=28..43)
    # Seat top cushion (royal abyssal navy)
    cv.outline_box(38, 29, 58, 36, c("navy", 2), c("kuro", 0), hi=c("navy", 4), sh=c("navy", 1))
    # Seat front apron
    cv.outline_box(38, 35, 58, 43, c("kuro", 1), c("kuro", 0), hi=c("kuro", 3))
    cv.rect(45, 36, 51, 42, c("navy", 2))
    cv.vline(47, 36, 41, c("glass", 5))
    # Left & Right clawed obsidian armrests (3/4 top + front skull/claw knuckle)
    for ax in (33, 57):
        cv.outline_box(ax, 26, ax + 6, 34, c("kuro", 3), c("kuro", 0), hi=c("kuro", 5))
        cv.outline_box(ax, 33, ax + 6, 44, c("kuro", 1), c("kuro", 0), hi=c("kuro", 3))
        cv.px(ax + 2, 30, c("glass", 5))
        cv.px(ax + 3, 30, c("glass", 6))
        cv.px(ax + 1, 43, c("steel", 4))
        cv.px(ax + 4, 43, c("steel", 4))

    # 4 Rune Steles / Obelisks (룬 비석 4기: 2 rear flanking + 2 foreground flanking)
    def draw_rune_stele(sx: int, sy: int, sh: int) -> None:
        # Plinth
        cv.outline_box(sx - 1, sy + sh - 6, sx + 10, sy + sh, c("kuro", 2), c("kuro", 0), hi=c("kuro", 4))
        # Tapered jagged obsidian monolith with 3/4 top bevel
        pts = [(sx, sy + sh - 6), (sx + 1, sy + 4), (sx + 4, sy), (sx + 8, sy + 3), (sx + 8, sy + sh - 6)]
        fill_poly(cv, pts, c("kuro", 2))
        # Right shadow facet
        fill_poly(cv, [(sx + 5, sy + 2), (sx + 8, sy + 3), (sx + 8, sy + sh - 6), (sx + 5, sy + sh - 6)], c("kuro", 1))
        # Top-left sunlit bevel
        draw_line(cv, sx + 1, sy + 4, sx + 4, sy + 1, c("kuro", 5))
        draw_line(cv, sx + 1, sy + 5, sx + 1, sy + sh - 7, c("kuro", 4))
        # Outline
        for i in range(len(pts)):
            p1, p2 = pts[i], pts[(i + 1) % len(pts)]
            draw_line(cv, p1[0], p1[1], p2[0], p2[1], c("kuro", 0))
        # Glowing vertical rune glyphs
        draw_rune_glyph(cv, sx + 4, sy + 9, variant=sx % 4, bright=True)
        draw_rune_glyph(cv, sx + 4, sy + 17, variant=(sx + 2) % 4, bright=True)

    draw_rune_stele(15, 8, 33)   # Rear-left stele
    draw_rune_stele(72, 8, 33)   # Rear-right stele
    draw_rune_stele(8, 43, 33)   # Front-left stele
    draw_rune_stele(79, 43, 33)  # Front-right stele

    # 2 Burning Blue-Flame Braziers flanking the staircase (cx=26, cy=66 and cx=70, cy=66)
    for bcx in (25, 71):
        bcy = 67
        # Pedestal & dark iron bowl
        cv.outline_box(bcx - 4, bcy + 3, bcx + 5, bcy + 10, c("kuro", 1), c("kuro", 0), hi=c("kuro", 3))
        cv.ellipse_fill(bcx, bcy + 1, 6, 3, c("kuro", 0))
        cv.ellipse_fill(bcx, bcy, 5, 2, c("steel", 2))
        cv.ellipse_fill(bcx, bcy - 1, 4, 2, c("glass", 5))
        draw_blue_flame(cv, bcx, bcy - 1, w_half=4, height=12)

    return cv


# ---------------------------------------------------------------------------
# 2. hg-dng-ancient-statue-knight (structure, 4x5 = 64x80)
# ---------------------------------------------------------------------------


def make_ancient_statue_knight() -> Canvas:
    cv = Canvas(4, 5)  # 64x80

    # Ground contact shadow
    cv.ellipse_fill(33, 74, 27, 5, c("asphalt", 0))

    # Heavy 3/4 Temple Pedestal Plinth (x=7..57, y=54..77)
    chamfer_slab(cv, 6, 67, 58, 73, cut=4, riser_h=4, ramp="stone", top_i=3, hi_i=5, front_i=1, border_i=0)
    chamfer_slab(cv, 10, 54, 54, 64, cut=4, riser_h=6, ramp="stone", top_i=4, hi_i=6, front_i=2, border_i=0)
    # Recessed front frieze panel on pedestal with ancient cracks & faint runes
    cv.outline_box(16, 63, 48, 69, c("stone", 1), c("stone", 0), hi=c("stone", 2))
    for rx in (22, 32, 42):
        cv.px(rx, 65, c("glass", 4))
        cv.px(rx, 66, c("teal", 3))
    # Pedestal battle crack
    draw_line(cv, 42, 56, 46, 62, c("stone", 1))
    draw_line(cv, 46, 62, 44, 68, c("stone", 0))

    # Stone Cloak / Mantle behind knight (x=14..50, y=18..57)
    fill_poly(cv, [(18, 18), (46, 18), (51, 56), (13, 56)], c("pavement", 1))
    draw_line(cv, 18, 18, 13, 56, c("stone", 0))
    draw_line(cv, 46, 18, 51, 56, c("stone", 0))
    # Cloak folds
    cv.vline(17, 26, 55, c("pavement", 2))
    cv.vline(46, 26, 55, c("pavement", 0))

    # Armored Greaves / Legs planted on pedestal (left x=19..27, right x=37..45, y=41..58)
    for lx, lit_bias in ((19, 1), (37, 0)):
        cv.outline_box(lx, 41, lx + 8, 58, c("stone", 3 + lit_bias), c("stone", 0), hi=c("stone", 5))
        cv.vline(lx + 2, 43, 56, c("stone", 5 + lit_bias))
        cv.vline(lx + 6, 43, 56, c("stone", 2))
        # Knee poleyn plate
        cv.outline_box(lx - 1, 43, lx + 9, 48, c("concrete", 4), c("stone", 0), hi=c("concrete", 6))
        # Sabaton foot (3/4 forward projection)
        cv.outline_box(lx - 1, 54, lx + 9, 59, c("stone", 4), c("stone", 0), hi=c("stone", 6))

    # Sculpted Marble Torso & Tassets (x=20..44, y=19..44)
    cv.outline_box(20, 19, 44, 38, c("stone", 4), c("stone", 0), hi=c("stone", 6))
    # Right side torso shadow for 3D cylindrical volume
    cv.rect(34, 20, 43, 37, c("stone", 3))
    cv.rect(39, 20, 43, 37, c("stone", 2))
    # Plackart & central chest ridge
    cv.vline(32, 20, 36, c("stone", 6))
    # Tassets / armored fauld skirt
    cv.outline_box(19, 36, 29, 44, c("stone", 4), c("stone", 0), hi=c("stone", 5))
    cv.outline_box(35, 36, 45, 44, c("stone", 3), c("stone", 0), hi=c("stone", 4))
    # Deep diagonal battle crack across marble breastplate!
    draw_line(cv, 23, 22, 29, 28, c("stone", 0))
    draw_line(cv, 24, 22, 30, 28, c("stone", 2))
    draw_line(cv, 36, 24, 41, 31, c("stone", 0))

    # Massive 3/4 Layered Pauldrons (Shoulders: left x=9..23, right x=41..55, y=15..31)
    # Left sunlit pauldron (with chipped notch)
    fill_poly(cv, [(11, 19), (17, 14), (24, 16), (23, 29), (9, 27)], c("stone", 5))
    fill_poly(cv, [(10, 23), (22, 23), (22, 30), (10, 29)], c("stone", 4))
    draw_line(cv, 11, 19, 17, 14, c("stone", 0))
    draw_line(cv, 17, 14, 24, 16, c("stone", 0))
    draw_line(cv, 12, 19, 18, 15, c("stone", 6))
    draw_line(cv, 9, 27, 22, 30, c("stone", 0))
    cv.vline(9, 20, 28, c("stone", 0))
    # Crack on left pauldron
    draw_line(cv, 13, 18, 16, 24, c("stone", 1))

    # Right shaded pauldron
    fill_poly(cv, [(40, 16), (47, 14), (53, 19), (55, 27), (41, 29)], c("stone", 3))
    fill_poly(cv, [(42, 23), (54, 23), (54, 29), (42, 30)], c("stone", 2))
    draw_line(cv, 40, 16, 47, 14, c("stone", 0))
    draw_line(cv, 47, 14, 54, 20, c("stone", 0))
    draw_line(cv, 42, 17, 47, 15, c("stone", 5))
    draw_line(cv, 42, 30, 55, 27, c("stone", 0))
    cv.vline(54, 20, 28, c("stone", 0))

    # Winged / Horned Great Helm (x=23..41, y=3..20)
    # Side marble helm wings
    fill_poly(cv, [(20, 6), (24, 10), (24, 17), (19, 13)], c("stone", 5))
    draw_line(cv, 20, 6, 19, 13, c("stone", 0))
    draw_line(cv, 20, 6, 24, 10, c("stone", 0))
    fill_poly(cv, [(44, 6), (40, 10), (40, 17), (45, 13)], c("stone", 3))
    draw_line(cv, 44, 6, 45, 13, c("stone", 0))
    draw_line(cv, 44, 6, 40, 10, c("stone", 0))

    # Helm dome (3/4 top crown + faceplates)
    fill_poly(cv, [(24, 9), (28, 4), (36, 4), (40, 9), (40, 19), (32, 21), (24, 19)], c("stone", 4))
    # Top crown highlight
    fill_poly(cv, [(25, 9), (28, 5), (35, 5), (33, 9)], c("stone", 6))
    # Right helm shadow
    cv.rect(34, 9, 40, 19, c("stone", 2))
    # Helm outline
    helm_pts = [(24, 9), (28, 4), (36, 4), (40, 9), (40, 19), (32, 21), (24, 19)]
    for i in range(len(helm_pts)):
        p1, p2 = helm_pts[i], helm_pts[(i + 1) % len(helm_pts)]
        draw_line(cv, p1[0], p1[1], p2[0], p2[1], c("stone", 0))
    # Dark T-visor slit + GLOWING BLUE EYES inside helmet!
    cv.rect(26, 11, 38, 14, c("ink", 0))
    cv.rect(31, 13, 33, 19, c("ink", 0))
    # Left glowing eye
    cv.px(28, 12, c("glass", 5))
    cv.px(29, 12, c("white", 6))
    cv.px(29, 13, c("glass", 4))
    # Right glowing eye
    cv.px(35, 12, c("white", 6))
    cv.px(36, 12, c("glass", 5))
    cv.px(35, 13, c("glass", 4))

    # Vambraces / Arms converging on Greatsword Pommel with dark under-pauldron shadow creases
    fill_poly(cv, [(14, 27), (20, 25), (28, 30), (26, 35)], c("stone", 4))
    draw_line(cv, 14, 27, 26, 35, c("stone", 0))
    draw_line(cv, 15, 26, 22, 27, c("stone", 1))
    fill_poly(cv, [(50, 27), (44, 25), (36, 30), (38, 35)], c("stone", 3))
    draw_line(cv, 50, 27, 38, 35, c("stone", 0))
    draw_line(cv, 49, 26, 42, 27, c("stone", 1))

    # Colossal Greatsword planted point-down into Pedestal (cx=32, y=26..61)
    # Faceted stone pommel + separated Left/Right gauntleted hands clasping grip
    cv.outline_box(29, 25, 35, 29, c("concrete", 5), c("stone", 0), hi=c("white", 5))
    cv.outline_box(27, 29, 32, 35, c("stone", 5), c("stone", 0), hi=c("stone", 6))
    cv.outline_box(32, 30, 37, 35, c("stone", 4), c("stone", 0), hi=c("stone", 5))
    cv.hline(28, 32, 32, c("stone", 2))
    cv.hline(33, 36, 32, c("stone", 2))
    # Broad winged crossguard (x=19..45, y=34..39)
    fill_poly(cv, [(19, 33), (32, 35), (45, 33), (44, 38), (32, 39), (20, 38)], c("concrete", 4))
    draw_line(cv, 19, 33, 32, 35, c("stone", 0))
    draw_line(cv, 32, 35, 45, 33, c("stone", 0))
    draw_line(cv, 20, 34, 31, 36, c("white", 5))
    draw_line(cv, 20, 38, 32, 39, c("stone", 0))
    draw_line(cv, 32, 39, 44, 38, c("stone", 0))
    cv.px(32, 37, c("glass", 6))  # Rune gem in crossguard

    # Massive stone greatsword blade (x=29..35, y=39..61)
    cv.rect(29, 39, 35, 58, c("concrete", 3))
    cv.vline(29, 39, 58, c("stone", 0))
    cv.vline(34, 39, 58, c("stone", 0))
    cv.vline(30, 39, 57, c("concrete", 5))  # Sunlit left blade bevel
    cv.vline(33, 39, 57, c("concrete", 2))  # Shaded right blade bevel
    # Glowing cyan fuller runes down blade center
    for ry in range(41, 56, 3):
        cv.px(31, ry, c("glass", 5))
        cv.px(32, ry + 1, c("teal", 4))
    # Sword tip embedded into stone pedestal with radial cracks
    fill_poly(cv, [(29, 57), (34, 57), (32, 61)], c("concrete", 4))
    draw_line(cv, 29, 57, 31, 61, c("stone", 0))
    draw_line(cv, 34, 57, 32, 61, c("stone", 0))
    draw_line(cv, 28, 60, 25, 62, c("stone", 1))
    draw_line(cv, 35, 60, 38, 62, c("stone", 1))

    return cv


# ---------------------------------------------------------------------------
# 3. hg-dng-mana-vein-blue (prop, 3x3 = 48x48)
# ---------------------------------------------------------------------------


def make_mana_vein_blue() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Craggy dark cavern slate outcrop base
    draw_craggy_rock_base(cv, cx=24, cy=36, rx=20, ry=9, ramp="kuro", vein_col=c("teal", 4))

    # Back/side smaller crystals first (painter's order back -> front)
    prisms = [
        # Far-left angled prism
        (13, 33, 4, 17, 4.0),
        # Far-right angled prism
        (34, 33, 44, 16, 4.2),
        # Upper-right secondary tall prism
        (29, 31, 35, 7, 5.2),
        # Dominant central-left primary crystal spire
        (22, 33, 18, 3, 6.4),
        # Mid-front right crystal
        (28, 37, 36, 22, 4.2),
        # Mid-front left stub crystal
        (16, 38, 10, 26, 3.6),
        # Foreground central short prism
        (23, 39, 25, 21, 4.5),
    ]
    for bx, by, tx, ty, hw in prisms:
        draw_crystal_prism(
            cv,
            bx=bx,
            by=by,
            tx=tx,
            ty=ty,
            half_w=hw,
            outline=c("glass", 0),
            lit_hi=c("glass", 6),
            lit_mid=c("glass", 4),
            sh_mid=c("teal", 2),
            sh_deep=c("glass", 1),
            glint=c("white", 6),
        )

    # Extra rock collar overlaps around crystal roots so crystals erupt out of stone naturally
    for rx, ry, rw in ((13, 35, 4), (21, 38, 5), (30, 37, 4)):
        cv.ellipse_fill(rx, ry, rw, 2, c("kuro", 2))
        cv.hline(rx - rw + 1, rx + rw, ry - 1, c("kuro", 4))
        cv.hline(rx - rw + 1, rx + rw, ry + 2, c("kuro", 0))

    # Sparkling blue-teal mana motes & small ground shards
    for sx, sy in ((8, 41), (39, 40), (12, 10), (39, 10)):
        cv.px(sx, sy, c("glass", 6))
        cv.px(sx + 1, sy, c("teal", 4))

    return cv


# ---------------------------------------------------------------------------
# 4. hg-dng-mana-vein-crimson (prop, 3x3 = 48x48)
# ---------------------------------------------------------------------------


def make_mana_vein_crimson() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Scorched dark blood-basalt Red Gate rock base with crimson lava-mana fissures
    draw_craggy_rock_base(cv, cx=24, cy=36, rx=20, ry=9, ramp="ink", vein_col=c("red", 4))
    # Extra dark-brick scorched ledges
    fill_poly(cv, [(8, 36), (17, 33), (22, 37), (12, 40)], c("brick", 1))
    fill_poly(cv, [(27, 34), (39, 35), (37, 40), (28, 39)], c("brick", 1))

    # Aggressive spiky S-Rank Red Gate blood-mana crystal cluster (distinct silhouette from blue)
    prisms = [
        # Left sweeping blood thorn
        (14, 33, 3, 14, 4.0),
        # Right sweeping blood thorn
        (34, 33, 45, 13, 4.0),
        # Left-center tall spire leaning slightly right
        (19, 32, 15, 6, 5.2),
        # Dominant right-center blood-monarch spire reaching y=2
        (27, 33, 30, 3, 6.2),
        # Front-left jagged shard
        (16, 38, 8, 25, 3.8),
        # Front-right jagged shard
        (32, 38, 41, 24, 3.8),
        # Central foreground fang crystal
        (24, 40, 23, 20, 4.6),
    ]
    for bx, by, tx, ty, hw in prisms:
        draw_crystal_prism(
            cv,
            bx=bx,
            by=by,
            tx=tx,
            ty=ty,
            half_w=hw,
            outline=c("maple", 0),
            lit_hi=c("pink", 4),
            lit_mid=c("red", 3),
            sh_mid=c("aka", 2),
            sh_deep=c("red", 0),
            glint=c("pink", 5),
        )

    # Scorched basalt collars gripping the crystal roots
    for rx, ry, rw in ((14, 36, 4), (24, 39, 5), (33, 37, 4)):
        cv.ellipse_fill(rx, ry, rw, 2, c("brick", 0))
        cv.hline(rx - rw + 1, rx + rw, ry - 1, c("aka", 2))

    # Floating crimson-pink S-rank mana sparks
    for sx, sy in ((9, 8), (38, 8), (7, 40), (41, 41)):
        cv.px(sx, sy, c("pink", 5))
        cv.px(sx + 1, sy, c("red", 4))

    return cv


# ---------------------------------------------------------------------------
# 5. hg-dng-mining-ore-cart (prop, 3x2 = 48x32)
# ---------------------------------------------------------------------------


def make_mining_ore_cart() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Ground shadow & short mine track section underneath (x=2..41, y=24..30)
    cv.ellipse_fill(22, 27, 20, 4, c("asphalt", 0))
    # Wooden sleepers (ties)
    for tx in range(4, 39, 7):
        cv.outline_box(tx, 25, tx + 4, 30, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 3))
    # Back & front steel rails
    cv.hline(2, 40, 25, c("steel", 3))
    cv.hline(2, 40, 26, c("steel", 1))
    cv.hline(2, 41, 28, c("steel", 5))
    cv.hline(2, 41, 29, c("steel", 1))

    # 3/4 Open Top Interior of Steel Cart + Dense Glowing Mana Ore Heap (x=5..36, y=3..15)
    fill_poly(cv, [(5, 13), (9, 8), (36, 8), (34, 15)], c("kuro", 1))
    draw_line(cv, 5, 13, 9, 8, c("steel", 4))
    cv.hline(9, 36, 8, c("steel", 4))
    # Dense base bed of crushed blue mana ore so zero dark gaps show between prisms
    cv.ellipse_fill(21, 11, 13, 4, c("teal", 3))
    cv.ellipse_fill(20, 10, 10, 3, c("glass", 4))

    # Heaped Glowing Blue Mana Ore Crystals brimming out of the cart (y=3..15)
    ore_chunks = [
        (12, 14, 9, 5, 3.6),
        (19, 14, 17, 2, 4.4),
        (25, 14, 27, 3, 4.2),
        (31, 14, 34, 6, 3.5),
        (16, 15, 14, 7, 3.4),
        (23, 15, 22, 6, 3.8),
        (28, 15, 30, 8, 3.2),
    ]
    for bx, by, tx, ty, hw in ore_chunks:
        draw_crystal_prism(
            cv,
            bx=bx,
            by=by,
            tx=tx,
            ty=ty,
            half_w=hw,
            outline=c("glass", 1),
            lit_hi=c("glass", 6),
            lit_mid=c("glass", 4),
            sh_mid=c("teal", 3),
            sh_deep=c("glass", 2),
            glint=c("white", 6),
        )

    # Heavy Riveted Trapezoidal Steel Cart Body (front & left side in 3/4 view)
    # Left angled end-wall (x=5..9, y=13..24)
    fill_poly(cv, [(5, 13), (9, 15), (10, 24), (7, 22)], c("steel", 3))
    draw_line(cv, 5, 13, 7, 22, c("steel", 0))
    # Front main steel wall (x=9..35, y=14..24)
    fill_poly(cv, [(8, 14), (35, 14), (33, 24), (9, 24)], c("steel", 2))
    # Rolled steel top lip along front rim (hides bottom of crystals cleanly!)
    cv.outline_box(5, 13, 36, 16, c("steel", 4), c("steel", 0), hi=c("steel", 6))
    # Vertical steel reinforcement ribs & rivets on cart front
    for rx in (10, 18, 25, 32):
        cv.vline(rx, 15, 24, c("steel", 4))
        cv.vline(rx + 1, 15, 24, c("steel", 1))
        cv.px(rx, 17, c("steel", 6))
        cv.px(rx, 22, c("steel", 5))
    cv.hline(9, 34, 24, c("steel", 0))
    # Undercarriage chassis beam & coupler
    cv.rect(8, 23, 34, 25, c("kuro", 1))
    cv.rect(3, 21, 7, 23, c("steel", 2))

    # Two Flanged Cast-Iron Mine Wheels (cx=13, cy=25 and cx=28, cy=25)
    for wx in (13, 28):
        cv.ellipse_fill(wx, 26, 4, 4, c("steel", 0))
        cv.ellipse_fill(wx, 26, 3, 3, c("steel", 3))
        cv.ellipse_fill(wx, 26, 1, 1, c("steel", 1))
        cv.px(wx - 1, 24, c("steel", 5))
        cv.px(wx, 26, c("steel", 6))

    # Miner's Steel Pickaxe leaning against right side of cart + scattered mana shard (x=33..46, y=8..29)
    # Curved forged-steel double pickaxe head across (32, 14) -> (39, 9) -> (46, 14)
    fill_poly(cv, [(32, 14), (38, 8), (41, 8), (46, 13), (45, 15), (39, 11), (33, 16)], c("steel", 4))
    draw_line(cv, 32, 14, 38, 8, c("steel", 6))
    draw_line(cv, 41, 8, 46, 13, c("steel", 5))
    draw_line(cv, 33, 16, 39, 11, c("steel", 0))
    draw_line(cv, 39, 11, 45, 15, c("steel", 0))
    cv.px(32, 15, c("glass", 6))  # Mana glint on left pick point
    cv.px(46, 14, c("steel", 6))  # Sharp glint on right pick point
    # Wooden handle leaning from socket (39, 9) down-right to (44, 29)
    draw_line(cv, 38, 10, 43, 29, c("wood", 0))
    draw_line(cv, 39, 10, 44, 29, c("cedar", 5))
    draw_line(cv, 40, 10, 45, 29, c("wood", 3))
    cv.outline_box(38, 8, 41, 12, c("steel", 3), c("steel", 0), hi=c("steel", 6))

    # Dropped glowing mana crystal chunk on ground beside pickaxe
    fill_poly(cv, [(35, 29), (38, 24), (41, 28), (39, 30)], c("glass", 5))
    draw_line(cv, 35, 29, 38, 24, c("glass", 6))
    cv.px(38, 25, c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 6. hg-dng-rune-pillar-pair (structure, 4x4 = 64x64)
# ---------------------------------------------------------------------------


def make_rune_pillar_pair() -> Canvas:
    cv = Canvas(4, 4)  # 64x64

    def draw_pillar(x0: int, weathered_right: bool) -> None:
        # x0..x0+20 (width 20px, height y=3..60)
        # Contact shadow
        cv.drop_shadow(x0 + 1, 57, x0 + 22, 62, c("asphalt", 0))

        # 1. Stepped Base Plinth (y=48..60)
        chamfer_slab(cv, x0, 52, x0 + 20, 57, cut=2, riser_h=3, ramp="pavement", top_i=3, hi_i=5, front_i=1, border_i=0)
        cv.outline_box(x0 + 2, 48, x0 + 18, 54, c("pavement", 2), c("kuro", 0), hi=c("pavement", 4))

        # 2. Fluted Temple Stone Shaft (x0+3 .. x0+17, y=14..49)
        cv.rect(x0 + 3, 14, x0 + 17, 49, c("pavement", 2))
        cv.vline(x0 + 3, 14, 49, c("kuro", 0))
        cv.vline(x0 + 16, 14, 49, c("kuro", 0))
        # Cylindrical/octagonal stone shading across shaft
        cv.rect(x0 + 4, 14, x0 + 6, 49, c("pavement", 4))   # Sunlit left flute
        cv.vline(x0 + 6, 14, 49, c("pavement", 1))          # Flute groove
        cv.rect(x0 + 7, 14, x0 + 13, 49, c("kuro", 1))      # Recessed dark rune channel
        cv.vline(x0 + 13, 14, 49, c("pavement", 3))         # Right-mid highlight edge
        cv.rect(x0 + 14, 14, x0 + 16, 49, c("pavement", 1)) # Right shadow flute

        # Horizontal stone drum joints across shaft
        for jy in (23, 32, 41):
            cv.hline(x0 + 4, x0 + 7, jy, c("pavement", 1))
            cv.hline(x0 + 13, x0 + 16, jy, c("kuro", 0))

        # Glowing Ancient Cyan-Blue Runes carved vertically in center channel!
        for idx, ry in enumerate((19, 27, 35, 43)):
            draw_rune_glyph(cv, x0 + 10, ry, variant=(idx + (2 if weathered_right else 0)) % 4, bright=True)

        # 3. Carved Capital & 3/4 Abacus Top Slab (y=3..15)
        cv.outline_box(x0 + 1, 10, x0 + 19, 15, c("pavement", 2), c("kuro", 0), hi=c("pavement", 4))
        # Decorative corbel teeth
        for tx in range(x0 + 3, x0 + 17, 4):
            cv.rect(tx, 13, tx + 2, 16, c("pavement", 3))
        # Clear 3/4 Top Plane of Abacus Slab (y=3..11)
        chamfer_slab(cv, x0, 3, x0 + 20, 10, cut=2, riser_h=2, ramp="pavement", top_i=4, hi_i=5, front_i=2, border_i=0)
        # Carved top concentric square on pillar crown
        cv.outline_box(x0 + 4, 4, x0 + 16, 8, c("pavement", 3), c("pavement", 2), hi=c("pavement", 5))

        # Ancient dungeon battle cracks / chipped edge
        if weathered_right:
            cv.rect(x0 + 17, 3, x0 + 20, 6, TRANSPARENT)
            draw_line(cv, x0 + 16, 3, x0 + 19, 6, c("kuro", 0))
            draw_line(cv, x0 + 13, 28, x0 + 16, 31, c("kuro", 0))
        else:
            draw_line(cv, x0 + 4, 36, x0 + 6, 39, c("kuro", 0))

    # Left & Right corridor pillars framing a clear central passage (x=24..40 open)
    draw_pillar(3, weathered_right=False)
    draw_pillar(41, weathered_right=True)

    return cv


# ---------------------------------------------------------------------------
# 7. hg-dng-boss-chest-mythic (container, 3x2 = 48x32)
# ---------------------------------------------------------------------------


def make_boss_chest_mythic() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Ground contact shadow under chest & skill-rune tablet
    cv.ellipse_fill(20, 27, 17, 4, c("asphalt", 0))
    cv.ellipse_fill(39, 27, 7, 3, c("asphalt", 0))

    # Ornate Mythic Boss Chest (x=4..33, y=4..28)
    # 1. Lower Chest Box (x=5..32, y=15..27) — Royal Obsidian-Amethyst body + Gold Straps
    cv.outline_box(5, 15, 32, 27, c("ink", 1), c("ink", 0), hi=c("pink", 1))
    # Left 3/4 side bevel panel (x=5..9) vs Front face (x=9..32)
    cv.rect(6, 16, 9, 26, c("pink", 1))
    cv.vline(9, 15, 27, c("yellow", 2))
    # Heavy gilded gold corner brackets & straps
    for gx in (5, 10, 26, 30):
        cv.rect(gx, 15, gx + 2, 27, c("yellow", 3))
        cv.vline(gx, 15, 26, c("yellow", 4))
    cv.hline(5, 32, 25, c("yellow", 2))
    cv.hline(5, 32, 26, c("ink", 0))
    # Clawed golden feet
    for fx in (5, 10, 29):
        cv.rect(fx, 26, fx + 3, 28, c("yellow", 3))
        cv.px(fx, 26, c("yellow", 5))

    # Glowing mythic runes inlaid on front dark-amethyst panels
    cv.px(13, 20, c("pink", 4))
    cv.px(14, 21, c("glass", 5))
    cv.px(23, 20, c("pink", 4))
    cv.px(24, 21, c("glass", 5))

    # 2. Vaulted 3/4 Domed Lid (x=4..33, y=4..16)
    fill_poly(cv, [(4, 14), (7, 6), (11, 4), (29, 4), (32, 8), (32, 15), (4, 15)], c("ink", 2))
    # Sunlit top-left amethyst lid plane
    fill_poly(cv, [(7, 7), (11, 5), (29, 5), (31, 9), (10, 9)], c("pink", 2))
    # Lid outline
    lid_pts = [(4, 14), (7, 6), (11, 4), (29, 4), (32, 8), (32, 15)]
    for i in range(len(lid_pts) - 1):
        draw_line(cv, lid_pts[i][0], lid_pts[i][1], lid_pts[i + 1][0], lid_pts[i + 1][1], c("ink", 0))
    # Gold arch bands over the vaulted lid
    for gx in (9, 18, 27):
        draw_line(cv, gx, 15, gx + 1, 5, c("yellow", 4))
        draw_line(cv, gx + 1, 15, gx + 2, 5, c("yellow", 2))
        cv.px(gx + 1, 6, c("yellow", 5))
    # Gold lid rim + horned mythic corner crests
    cv.hline(4, 33, 14, c("yellow", 4))
    cv.hline(4, 33, 15, c("orange", 2))
    cv.px(4, 12, c("yellow", 5))
    cv.px(3, 11, c("yellow", 4))
    cv.px(32, 12, c("yellow", 4))
    cv.px(33, 11, c("yellow", 3))
    # Glowing cyan/violet rune crest on top of lid
    cv.hline(13, 17, 7, c("glass", 5))
    cv.hline(21, 25, 7, c("glass", 5))

    # 3. Winged Gold Boss Lockplate & Faceted Amethyst Core Gem (cx=20, y=12..21)
    cv.outline_box(17, 12, 24, 21, c("yellow", 4), c("orange", 1), hi=c("yellow", 5))
    cv.rect(19, 14, 22, 19, c("pink", 3))
    cv.px(20, 15, c("pink", 5))
    cv.px(19, 15, c("white", 6))

    # Scattered Gold Coins between chest & rune tablet
    for cx_coin, cy_coin in ((31, 27), (33, 28), (34, 26), (27, 28)):
        cv.rect(cx_coin, cy_coin, cx_coin + 2, cy_coin + 2, c("yellow", 4))
        cv.px(cx_coin, cy_coin, c("yellow", 5))

    # 4. Leaning Ancient Skill-Rune Stone Tablet (x=34..46, y=9..28)
    # 3D stone thickness edge on left + main carved slate front
    fill_poly(cv, [(34, 26), (35, 10), (37, 9), (45, 10), (46, 27), (35, 27)], c("kuro", 2))
    fill_poly(cv, [(34, 26), (35, 10), (37, 9), (36, 27)], c("kuro", 4))
    tab_pts = [(34, 26), (35, 10), (37, 9), (45, 10), (46, 27), (35, 27)]
    for i in range(len(tab_pts)):
        p1, p2 = tab_pts[i], tab_pts[(i + 1) % len(tab_pts)]
        draw_line(cv, p1[0], p1[1], p2[0], p2[1], c("kuro", 0))
    draw_line(cv, 37, 10, 44, 11, c("kuro", 5))
    # Chipped upper-right corner
    cv.px(45, 10, TRANSPARENT)
    cv.px(44, 10, c("kuro", 0))
    # Glowing Skill-Rune Emblem carved into tablet face!
    cv.outline_box(37, 13, 44, 24, c("navy", 2), c("kuro", 1))
    draw_line(cv, 39, 15, 42, 18, c("glass", 6))
    draw_line(cv, 42, 18, 39, 22, c("glass", 5))
    cv.px(40, 18, c("white", 6))
    cv.px(38, 17, c("pink", 4))
    cv.px(42, 21, c("teal", 5))

    return cv


# ---------------------------------------------------------------------------
# 8. hg-dng-return-waystone (structure, 3x3 = 48x48)
# ---------------------------------------------------------------------------


def make_return_waystone() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Contact shadow
    cv.ellipse_fill(24, 38, 21, 9, c("asphalt", 0))

    # Circular/Octagonal Stone Portal Dais (cx=24, cy=35, rx=20, ry=9)
    # Front stone step riser
    cv.ellipse_fill(24, 38, 20, 8, c("kuro", 0))
    cv.ellipse_fill(24, 37, 19, 7, c("pavement", 1))
    # Top dais stone surface
    cv.ellipse_fill(24, 35, 20, 8, c("kuro", 0))
    cv.ellipse_fill(24, 35, 19, 7, c("pavement", 3))
    cv.ellipse_fill(24, 35, 16, 6, c("kuro", 2))

    # Glowing Return Portal Magic Circle on the dais!
    for deg in range(0, 360, 4):
        rad = math.radians(deg)
        px_x = int(round(24 + math.cos(rad) * 16))
        px_y = int(round(35 + math.sin(rad) * 6))
        cv.px(px_x, px_y, c("glass", 6) if deg % 24 == 0 else c("glass", 4))
        ix_x = int(round(24 + math.cos(rad) * 10))
        ix_y = int(round(35 + math.sin(rad) * 4))
        cv.px(ix_x, ix_y, c("teal", 5))

    # 4 Cardinal glowing stone anchor nodes around the dais rim
    for nx, ny in ((6, 35), (42, 35), (24, 42), (24, 28)):
        cv.outline_box(nx - 2, ny - 2, nx + 2, ny + 2, c("pavement", 4), c("kuro", 0))
        cv.px(nx - 1, ny - 1, c("glass", 6))

    # Split Portal Monolith / Waystone Arch rising from center (x=13..35, y=3..35)
    # Left curved obsidian-granite horn pillar
    left_horn = [(15, 34), (13, 18), (16, 7), (22, 3), (22, 9), (18, 17), (19, 34)]
    fill_poly(cv, left_horn, c("pavement", 3))
    draw_line(cv, 14, 18, 17, 8, c("pavement", 5))
    draw_line(cv, 17, 8, 22, 4, c("stone", 5))
    for i in range(len(left_horn)):
        p1, p2 = left_horn[i], left_horn[(i + 1) % len(left_horn)]
        draw_line(cv, p1[0], p1[1], p2[0], p2[1], c("kuro", 0))

    # Right curved obsidian-granite horn pillar
    right_horn = [(29, 34), (30, 17), (26, 9), (26, 3), (32, 7), (35, 18), (33, 34)]
    fill_poly(cv, right_horn, c("pavement", 2))
    draw_line(cv, 27, 4, 31, 8, c("pavement", 4))
    for i in range(len(right_horn)):
        p1, p2 = right_horn[i], right_horn[(i + 1) % len(right_horn)]
        draw_line(cv, p1[0], p1[1], p2[0], p2[1], c("kuro", 0))

    # Pedestal collar joining the two horns at base
    chamfer_slab(cv, 14, 31, 34, 35, cut=2, riser_h=2, ramp="pavement", top_i=4, hi_i=5, front_i=1, border_i=0)

    # Swirling Blue-White Return Dimensional Vortex & Floating Diamond Mana Core inside arch (x=19..29, y=10..30)
    cv.ellipse_fill(24, 20, 5, 10, c("navy", 2))
    cv.ellipse_fill(24, 20, 4, 8, c("blue", 4))
    cv.ellipse_fill(24, 20, 3, 6, c("glass", 5))
    fill_poly(cv, [(24, 14), (27, 20), (24, 26), (21, 20)], c("glass", 6))
    cv.rect(23, 18, 25, 22, c("white", 6))

    # Runes along stone horns + anti-gravity floating stone shards beside stele
    for ry in (15, 22, 27):
        cv.px(16, ry, c("glass", 6))
        cv.px(32, ry, c("glass", 5))
    # Floating shards
    cv.outline_box(8, 14, 11, 18, c("pavement", 4), c("kuro", 0))
    cv.px(9, 15, c("glass", 5))
    cv.outline_box(37, 12, 40, 16, c("pavement", 3), c("kuro", 0))
    cv.px(38, 13, c("glass", 5))

    return cv


# ---------------------------------------------------------------------------
# 9. hg-dng-iron-portcullis (structure, 4x4 = 64x64)
# ---------------------------------------------------------------------------


def make_iron_portcullis() -> Canvas:
    cv = Canvas(4, 4)  # 64x64

    # Ground shadow & stone threshold sill across gateway
    cv.drop_shadow(4, 57, 62, 62, c("asphalt", 0))
    cv.outline_box(14, 55, 50, 60, c("pavement", 2), c("kuro", 0), hi=c("pavement", 3))

    # Dark Abyssal Boss Room Entrance Recess behind portcullis (x=15..49, y=16..56)
    cv.rect(15, 16, 49, 56, c("ink", 0))
    cv.rect(16, 48, 48, 55, c("kuro", 1))  # Faint recessed floor depth

    # Forged Spiked Iron Portcullis Grate (강철 창살 성문) inside arch (x=16..48, y=18..55)
    # Horizontal riveted iron crossbars
    for hy in (24, 34, 44):
        cv.rect(16, hy, 48, hy + 3, c("steel", 2))
        cv.hline(16, 48, hy, c("steel", 4))
        cv.hline(16, 48, hy + 2, c("steel", 0))
    # 5 Vertical forged-iron bars ending in glinting spikes above threshold
    for bx in (19, 25, 32, 39, 45):
        cv.rect(bx - 1, 18, bx + 2, 51, c("steel", 2))
        cv.vline(bx - 1, 18, 51, c("steel", 5))
        cv.vline(bx + 1, 18, 51, c("steel", 0))
        # Rivets at crossbar intersections
        for hy in (25, 35, 45):
            cv.px(bx, hy, c("steel", 6))
        # Sharp iron spike point (y=51..54)
        cv.rect(bx - 1, 51, bx + 1, 53, c("steel", 4))
        cv.px(bx, 53, c("steel", 6))
        cv.px(bx, 54, c("steel", 5))

    # Heavy Flanking Stone Jamb Towers (left x=3..16, right x=48..61, y=9..60)
    for jx in (3, 48):
        cv.brick_course(jx, 10, jx + 13, 55, ramp="pavement", base_i=2, mortar_i=0, hi_i=4, row_h=5, brick_w=7)
        cv.vline(jx, 10, 55, c("kuro", 0))
        cv.vline(jx + 12, 10, 55, c("kuro", 0))
        cv.vline(jx + 1, 11, 54, c("pavement", 4))
        # Stepped pier plinth base
        chamfer_slab(cv, jx - 1, 53, jx + 14, 58, cut=1, riser_h=3, ramp="pavement", top_i=3, hi_i=5, front_i=1, border_i=0)
        # Glowing blue wall torch/rune sconce on each tower pier
        scx = jx + 6
        cv.outline_box(scx - 2, 32, scx + 3, 38, c("kuro", 1), c("kuro", 0))
        draw_blue_flame(cv, scx, 32, w_half=2, height=6)

    # Massive Stone Arch Voussoirs spanning x=14..50, y=10..26
    for y in range(10, 27):
        for x in range(14, 50):
            dx = (x - 31.5) / 17.5
            dy = (y - 26.0) / 14.0
            r2 = dx * dx + dy * dy
            if y < 26 and r2 >= 0.85:
                # Stone spandrel & arch voussoirs
                if r2 <= 1.38:
                    ang = int(round(math.degrees(math.atan2(y - 26, x - 31.5))))
                    col = c("kuro", 0) if ang % 18 == 0 else c("pavement", 3 if x < 32 else 2)
                    if r2 < 0.94:
                        col = c("kuro", 0)
                    cv.px(x, y, col)
                else:
                    joint = (y % 5 == 0) or ((x + (y // 5) * 3) % 8 == 0)
                    cv.px(x, y, c("pavement", 1 if joint else 2))

    # 3/4 Top Lintel Battlement Walkway Slab (x=2..62, y=2..11) + Winch Chain Housings
    chamfer_slab(cv, 2, 2, 62, 10, cut=2, riser_h=2, ramp="pavement", top_i=4, hi_i=5, front_i=2, border_i=0)
    # Crenellation merlons & iron portcullis winch gears on top plane
    for mx in (4, 20, 40, 54):
        cv.outline_box(mx, 1, mx + 6, 5, c("pavement", 4), c("kuro", 0), hi=c("pavement", 5))
    for wx in (13, 47):
        cv.outline_box(wx, 3, wx + 5, 10, c("steel", 2), c("steel", 0), hi=c("steel", 5))
        cv.vline(wx + 2, 4, 12, c("steel", 5))  # Heavy hoist chain

    # Sculpted Horned Boss Skull Relief on Keystone (해골 부조, cx=32, y=7..21)
    # Sweeping curved ram/demon horns flanking skull
    draw_line(cv, 25, 12, 21, 8, c("stone", 4))
    draw_line(cv, 25, 13, 20, 9, c("stone", 2))
    draw_line(cv, 38, 12, 42, 8, c("stone", 3))
    draw_line(cv, 38, 13, 43, 9, c("stone", 1))
    # Skull cranium & cheekbones
    fill_poly(cv, [(27, 9), (36, 9), (38, 14), (35, 20), (28, 20), (25, 14)], c("stone", 5))
    fill_poly(cv, [(32, 9), (36, 9), (38, 14), (35, 20), (32, 20)], c("stone", 4))
    skull_pts = [(27, 9), (36, 9), (38, 14), (35, 20), (28, 20), (25, 14)]
    for i in range(len(skull_pts)):
        p1, p2 = skull_pts[i], skull_pts[(i + 1) % len(skull_pts)]
        draw_line(cv, p1[0], p1[1], p2[0], p2[1], c("stone", 0))
    # Cranium highlight
    cv.hline(28, 34, 10, c("stone", 6))
    # Glowing crimson eye sockets & nasal cavity + carved teeth
    cv.rect(27, 13, 30, 16, c("ink", 0))
    cv.px(28, 14, c("red", 5))
    cv.px(29, 14, c("red", 4))
    cv.rect(34, 13, 37, 16, c("ink", 0))
    cv.px(35, 14, c("red", 5))
    cv.px(34, 14, c("red", 4))
    # Nasal cavity & teeth
    cv.rect(31, 15, 33, 17, c("ink", 0))
    for tx in (29, 31, 33, 35):
        cv.vline(tx, 18, 20, c("stone", 1))

    return cv


# ---------------------------------------------------------------------------
# 10. hg-dng-blue-flame-brazier (prop, 2x3 = 32x48)
# ---------------------------------------------------------------------------


def make_blue_flame_brazier() -> Canvas:
    cv = Canvas(2, 3)  # 32x48

    # Ground contact shadow + subtle blue floor glow reflection
    cv.ellipse_fill(16, 44, 11, 3, c("asphalt", 0))
    cv.ellipse_fill(16, 44, 5, 2, c("navy", 1))

    # Black-Iron Tripod Stand (흑철 삼각 화로, y=27..45)
    # Stretcher iron ring bracing the 3 legs at y=36..38
    cv.ellipse_fill(16, 37, 8, 2, c("kuro", 0))
    cv.ellipse_fill(16, 37, 7, 1, c("steel", 2))
    # Left splayed iron leg (x=11->6, y=28->44)
    fill_poly(cv, [(10, 28), (13, 28), (8, 44), (5, 44)], c("kuro", 2))
    draw_line(cv, 10, 28, 5, 44, c("kuro", 0))
    draw_line(cv, 11, 29, 6, 43, c("steel", 4))
    cv.rect(4, 43, 8, 45, c("kuro", 1))
    # Right splayed iron leg (x=19->26, y=28->44)
    fill_poly(cv, [(19, 28), (22, 28), (27, 44), (24, 44)], c("kuro", 1))
    draw_line(cv, 22, 28, 27, 44, c("kuro", 0))
    draw_line(cv, 20, 29, 25, 43, c("steel", 3))
    cv.rect(24, 43, 28, 45, c("kuro", 0))
    # Center-front clawed iron leg (x=14..18, y=28..46)
    cv.outline_box(14, 28, 18, 46, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
    cv.vline(15, 29, 45, c("steel", 4))
    cv.rect(13, 44, 19, 46, c("kuro", 1))
    cv.px(14, 45, c("steel", 5))

    # Wide 3/4 Fluted Black-Iron Fire Bowl (x=5..27, y=18..29)
    # Side iron drop rings
    cv.outline_box(3, 21, 6, 26, c("steel", 2), c("kuro", 0))
    cv.outline_box(26, 21, 29, 26, c("steel", 1), c("kuro", 0))
    # Lower bowl belly
    fill_poly(cv, [(5, 21), (27, 21), (23, 29), (9, 29)], c("kuro", 2))
    fill_poly(cv, [(16, 21), (27, 21), (23, 29), (16, 29)], c("kuro", 1))
    draw_line(cv, 5, 21, 9, 29, c("kuro", 0))
    draw_line(cv, 27, 21, 23, 29, c("kuro", 0))
    cv.hline(9, 24, 29, c("kuro", 0))
    # Glowing blue fire vents punched into iron bowl
    for vx in (10, 15, 20):
        cv.rect(vx, 24, vx + 2, 26, c("glass", 5))
        cv.px(vx, 24, c("white", 6))

    # 3/4 Elliptical Iron Rim & Glowing Mana Coal Bed (y=18..23)
    cv.ellipse_fill(16, 20, 11, 3, c("kuro", 0))
    cv.ellipse_fill(16, 20, 10, 2, c("steel", 3))
    cv.hline(8, 24, 18, c("steel", 5))
    cv.ellipse_fill(16, 20, 8, 2, c("blue", 4))
    cv.ellipse_fill(16, 20, 6, 1, c("glass", 6))

    # Tall Roaring Blue Mana Flame (y=2..20)
    draw_blue_flame(cv, cx=16, base_y=20, w_half=7, height=18)
    # Secondary dancing flame tongues left & right
    draw_blue_flame(cv, cx=11, base_y=19, w_half=3, height=10)
    draw_blue_flame(cv, cx=21, base_y=19, w_half=3, height=9)

    return cv


# ---------------------------------------------------------------------------
# 11. hg-dng-fallen-hunter-gear (prop, 3x2 = 48x32)
# ---------------------------------------------------------------------------


def make_fallen_hunter_gear() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Subtle ground shadows under the 3 fallen gear clusters
    cv.ellipse_fill(13, 22, 10, 5, c("asphalt", 0))
    cv.ellipse_fill(27, 22, 10, 5, c("asphalt", 0))
    cv.ellipse_fill(39, 25, 7, 3, c("asphalt", 0))

    # 1. Slumped Hunter Expedition Rucksack / Backpack (x=4..20, y=6..24)
    # Bedroll strapped on top of pack (3/4 cylinder)
    cv.outline_box(6, 6, 18, 11, c("cedar", 4), c("wood", 0), hi=c("cedar", 5))
    cv.vline(9, 6, 11, c("wood", 1))
    cv.vline(14, 6, 11, c("wood", 1))
    # Main olive-tactical canvas rucksack body
    fill_poly(cv, [(4, 11), (19, 10), (20, 22), (5, 23)], c("moss", 2))
    fill_poly(cv, [(13, 10), (19, 10), (20, 22), (14, 22)], c("moss", 1))
    # Top flap & leather straps
    fill_poly(cv, [(5, 10), (18, 10), (17, 16), (6, 16)], c("moss", 3))
    cv.hline(6, 17, 11, c("moss", 4))
    for sx in (8, 14):
        cv.vline(sx, 10, 21, c("wood", 2))
        cv.px(sx, 16, c("yellow", 4))  # Brass buckle
    # Rucksack contour
    pack_pts = [(4, 11), (6, 6), (18, 6), (19, 10), (20, 22), (5, 23)]
    for i in range(len(pack_pts)):
        p1, p2 = pack_pts[i], pack_pts[(i + 1) % len(pack_pts)]
        draw_line(cv, p1[0], p1[1], p2[0], p2[1], c("moss", 0))
    # Torn shoulder strap & spilled Mana Potion Vial on ground (x=15..22, y=23..28)
    draw_line(cv, 6, 23, 11, 26, c("wood", 1))
    cv.outline_box(16, 23, 22, 27, c("glass", 5), c("glass", 0), hi=c("white", 6))
    cv.rect(15, 24, 17, 26, c("wood", 3))  # Cork stopper
    cv.px(22, 26, c("glass", 4))            # Spilled mana drop
    cv.px(24, 27, c("teal", 4))

    # 2. Shattered Hunter Guild Tactical/Kite Shield (깨진 방패, x=19..36, y=10..25)
    # Angled 3/4 shield lying face-up with a jagged monster-claw fracture splitting the lower-right corner
    sh_pts = [(19, 13), (26, 10), (35, 12), (33, 21), (26, 25), (20, 21)]
    fill_poly(cv, sh_pts, c("navy", 3))
    fill_poly(cv, [(26, 10), (35, 12), (33, 21), (26, 25)], c("navy", 2))
    # Steel shield rim & guild emblem
    for i in range(len(sh_pts)):
        p1, p2 = sh_pts[i], sh_pts[(i + 1) % len(sh_pts)]
        draw_line(cv, p1[0], p1[1], p2[0], p2[1], c("steel", 0))
    draw_line(cv, 20, 13, 26, 11, c("steel", 5))
    draw_line(cv, 26, 11, 34, 13, c("steel", 4))
    # Golden hunter wing emblem in shield center
    cv.rect(25, 15, 29, 18, c("yellow", 4))
    cv.px(26, 15, c("yellow", 5))
    # Jagged diagonal monster claw cleave & broken notch!
    draw_line(cv, 23, 12, 31, 22, c("ink", 0))
    draw_line(cv, 24, 12, 32, 22, c("steel", 5))
    cv.rect(31, 18, 35, 22, TRANSPARENT)
    draw_line(cv, 30, 18, 33, 21, c("steel", 0))

    # 3. Snapped Hunter Sword (부러진 검 — Hilt+Upper Blade stuck diagonally + Broken Tip Shard)
    # Leather grip & pommel (top-right leaning at x=39..45, y=4..10)
    cv.outline_box(43, 4, 46, 7, c("yellow", 4), c("wood", 0), hi=c("yellow", 5))
    draw_line(cv, 39, 10, 44, 5, c("wood", 1))
    draw_line(cv, 40, 10, 44, 6, c("wood", 4))
    # Steel/gold crossguard
    draw_line(cv, 36, 8, 42, 13, c("yellow", 4))
    draw_line(cv, 36, 9, 41, 13, c("orange", 2))
    # Snapped upper blade pointing down-left to jagged break at (31, 18)
    blade_pts = [(38, 10), (40, 12), (34, 19), (31, 17)]
    fill_poly(cv, blade_pts, c("steel", 4))
    draw_line(cv, 38, 10, 31, 17, c("steel", 6))
    draw_line(cv, 40, 12, 34, 19, c("steel", 0))
    draw_line(cv, 31, 17, 34, 19, c("steel", 1))  # Jagged fracture edge

    # Snapped-off Sword Tip Shard lying on the ground (x=34..46, y=22..28)
    tip_pts = [(34, 24), (42, 22), (46, 24), (41, 27), (35, 26)]
    fill_poly(cv, tip_pts, c("steel", 3))
    draw_line(cv, 34, 24, 42, 22, c("steel", 6))
    draw_line(cv, 42, 22, 46, 24, c("steel", 5))
    draw_line(cv, 35, 26, 41, 27, c("steel", 0))
    draw_line(cv, 41, 27, 46, 24, c("steel", 0))

    return cv


# ---------------------------------------------------------------------------
# 12. hg-dng-abyss-bridge-h (structure, 5x3 = 80x48)
# ---------------------------------------------------------------------------


def make_abyss_bridge_h() -> Canvas:
    cv = Canvas(5, 3)  # 80x48

    # 1. Abyssal Chasm Shadow & Rising Blue Mana Mist beneath the arch (x=10..70, y=34..47)
    for y in range(34, 48):
        for x in range(10, 70):
            dx = (x - 39.5) / 31.0
            dy = (y - 47.0) / 12.0
            if dx * dx + dy * dy <= 1.0:
                if y >= 44 and (x + y) % 5 == 0:
                    cv.px(x, y, c("glass", 2))
                elif y >= 41:
                    cv.px(x, y, c("navy", 0))
                else:
                    cv.px(x, y, c("ink", 0))

    # 2. Sweeping 3/4 Stone Bridge Spandrel Wall & Arch Voussoirs (x=0..80, y=31..47)
    for y in range(31, 48):
        for x in range(0, 80):
            # Left & right solid bridgehead abutments (x=0..12, x=68..80)
            in_arch_opening = False
            if 12 <= x < 68 and y >= 37:
                dx = (x - 39.5) / 28.0
                dy = (y - 48.0) / 11.0
                if dx * dx + dy * dy < 0.92:
                    in_arch_opening = True
            if in_arch_opening:
                continue

            # Arch ring voussoir stones
            dx = (x - 39.5) / 28.0
            dy = (y - 48.0) / 11.0
            r2 = dx * dx + dy * dy
            if 10 <= x < 70 and y >= 34 and 0.92 <= r2 <= 1.32:
                ang = int(round(math.degrees(math.atan2(y - 48, x - 39.5))))
                if r2 < 1.00 or ang % 15 == 0:
                    cv.px(x, y, c("kuro", 0))
                else:
                    cv.px(x, y, c("pavement", 3 if x < 40 else 2))
            else:
                # Coursed dark stone masonry spandrel & bridgehead piers
                joint = (y % 4 == 0) or ((x + (y // 4) * 4) % 8 == 0)
                if y == 47 and (x < 13 or x >= 67):
                    cv.px(x, y, c("kuro", 0))
                elif joint:
                    cv.px(x, y, c("kuro", 1))
                else:
                    cv.px(x, y, c("pavement", 2 if x < 12 or x >= 68 else 1))

    # Glowing Keystone Rune on front arch center (cx=40, y=33..37)
    cv.outline_box(37, 32, 43, 38, c("pavement", 3), c("kuro", 0), hi=c("pavement", 4))
    cv.px(39, 34, c("glass", 6))
    cv.px(40, 35, c("teal", 4))

    # 3. Walkable 3/4 Ancient Flagstone Deck (x=0..80, y=11..30 — wide 19px top surface!)
    for y in range(11, 30):
        row = (y - 11) // 5
        ry = (y - 11) % 5
        off = 5 if (row % 2 == 1) else 0
        for x in range(0, 80):
            if ry == 0 or ((x + off) % 10 == 0):
                col = c("tarmac", 1)
            elif ry == 1 and ((x + row * 3) % 4 != 0):
                col = c("tarmac", 4)
            else:
                col = c("tarmac", 3 if (x // 10 + row) % 3 else 2)
            cv.px(x, y, col)

    # Glowing Ancient Cyan Leyline / Rune Channel along center of deck (y=19..22)
    cv.rect(0, 19, 80, 22, c("navy", 1))
    for x in range(0, 80):
        if x % 8 in (2, 3, 4, 5):
            cv.px(x, 20, c("glass", 5) if x % 2 == 0 else c("teal", 4))
            cv.px(x, 21, c("blue", 3))
        elif x % 8 == 0:
            cv.px(x, 20, c("white", 6))

    # Ancient battle crack across middle flagstones
    draw_line(cv, 46, 13, 50, 18, c("kuro", 0))
    draw_line(cv, 50, 22, 53, 27, c("kuro", 0))

    # 4. North (Back) Stone Parapet & 4 Rune Bollards (y=2..12)
    # Continuous low stone parapet (with ancient weathered gap around x=44..51)
    cv.outline_box(0, 5, 44, 10, c("pavement", 4), c("kuro", 0), hi=c("pavement", 5))
    cv.outline_box(0, 9, 44, 12, c("pavement", 2), c("kuro", 0))
    cv.outline_box(51, 5, 80, 10, c("pavement", 4), c("kuro", 0), hi=c("pavement", 5))
    cv.outline_box(51, 9, 80, 12, c("pavement", 2), c("kuro", 0))
    # Chipped crumble stones at gap edges
    cv.outline_box(44, 7, 47, 12, c("pavement", 3), c("kuro", 0))
    cv.outline_box(49, 8, 52, 12, c("pavement", 2), c("kuro", 0))

    # 4 Carved Rune Bollards along North Parapet
    for px_x in (2, 24, 54, 72):
        cv.outline_box(px_x, 2, px_x + 6, 6, c("pavement", 5), c("kuro", 0), hi=c("stone", 6))
        cv.outline_box(px_x, 5, px_x + 6, 12, c("pavement", 2), c("kuro", 0), hi=c("pavement", 3))
        cv.px(px_x + 2, 8, c("glass", 6))
        cv.px(px_x + 3, 8, c("teal", 4))

    # 5. South (Front) Stone Curb & Matching 4 Rune Bollards (y=27..35)
    cv.outline_box(0, 28, 80, 32, c("pavement", 4), c("kuro", 0), hi=c("pavement", 5))
    cv.outline_box(0, 31, 80, 34, c("pavement", 2), c("kuro", 0))
    for px_x in (2, 24, 54, 72):
        cv.outline_box(px_x, 25, px_x + 6, 29, c("pavement", 5), c("kuro", 0), hi=c("stone", 6))
        cv.outline_box(px_x, 28, px_x + 6, 35, c("pavement", 2), c("kuro", 0), hi=c("pavement", 3))
        cv.px(px_x + 2, 31, c("glass", 6))
        cv.px(px_x + 3, 31, c("teal", 4))

    return cv


# ---------------------------------------------------------------------------
# Build, Verify & Render 3x Preview Sheet
# ---------------------------------------------------------------------------


def build_preview_3x(items: list[dict], out_path: Path, scale: int = 3) -> None:
    """Render all 12 sprites at exact 3x NEAREST onto `/tmp/preview_w16.png` for visual QA."""
    cols = 4
    rows = (len(items) + cols - 1) // cols
    cell_w = 104 * scale
    cell_h = 108 * scale
    pad = 8 * scale
    sheet = Image.new("RGBA", (cols * cell_w + pad * 2, rows * cell_h + pad * 2), (24, 22, 34, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, it in enumerate(items):
        gx = idx % cols
        gy = idx // cols
        ox = pad + gx * cell_w
        oy = pad + gy * cell_h
        draw.rectangle([ox + 4, oy + 4, ox + cell_w - 5, oy + cell_h - 5], fill=(36, 34, 48, 255), outline=(68, 66, 88, 255))

        im: Image.Image = it["canvas"].im
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        sx = ox + (cell_w - up.width) // 2
        sy = oy + (cell_h - 24 - up.height) // 2 + 4
        # Subtle tile-grid checkerboard behind sprite
        for ty in range(0, up.height, 16 * scale):
            for tx in range(0, up.width, 16 * scale):
                chk = (44, 42, 58, 255) if ((tx // (16 * scale) + ty // (16 * scale)) % 2 == 0) else (39, 37, 52, 255)
                draw.rectangle([sx + tx, sy + ty, sx + tx + 16 * scale - 1, sy + ty + 16 * scale - 1], fill=chk)
        sheet.alpha_composite(up, (sx, sy))
        label = f"{it['id']} ({it['w']}x{it['h']})"
        draw.text((ox + 10, oy + cell_h - 18), label, fill=(210, 220, 235, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"[w16] Wrote 3x inspection preview -> {out_path} ({sheet.width}x{sheet.height})")


def main() -> None:
    items = [
        {
            "id": "hg-dng-boss-throne-altar",
            "name": "심연 군주 흑요석 왕좌 제단",
            "type": "structure",
            "w": 6,
            "h": 6,
            "tags": ["hunter-gate", "dungeon", "boss", "throne", "altar", "obsidian", "rune"],
            "description": "보스룸 심연 군주 흑요석 왕좌 제단(푸른 마법진 계단·룬 비석 4기·타오르는 청염 화로)",
            "canvas": make_boss_throne_altar(),
        },
        {
            "id": "hg-dng-ancient-statue-knight",
            "name": "고대 신전 수호 기사 석상",
            "type": "structure",
            "w": 4,
            "h": 5,
            "tags": ["hunter-gate", "dungeon", "statue", "knight", "guardian", "temple"],
            "description": "대검을 짚고 선 거대 신전 수호 석상(투구 안 발광 눈·균열된 대리석 갑주)",
            "canvas": make_ancient_statue_knight(),
        },
        {
            "id": "hg-dng-mana-vein-blue",
            "name": "고순도 청색 마정석 광맥",
            "type": "prop",
            "w": 3,
            "h": 3,
            "tags": ["hunter-gate", "mine", "mana-stone", "crystal", "blue", "ore"],
            "description": "암벽 위로 솟아오른 고순도 청색 마정석 거대 결정 광맥(glass/teal 다면체 반사광)",
            "canvas": make_mana_vein_blue(),
        },
        {
            "id": "hg-dng-mana-vein-crimson",
            "name": "레드 게이트 혈마석 광맥",
            "type": "prop",
            "w": 3,
            "h": 3,
            "tags": ["hunter-gate", "red-gate", "mana-stone", "crystal", "crimson", "ore"],
            "description": "S급 레드 게이트 혈마석 적색 결정 광맥(red/aka/pink 다면체)",
            "canvas": make_mana_vein_crimson(),
        },
        {
            "id": "hg-dng-mining-ore-cart",
            "name": "마정석 채굴 광차와 곡괭이",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": ["hunter-gate", "mine", "cart", "mana-stone", "pickaxe"],
            "description": "채굴된 푸른 마정석이 수북이 담긴 강철 광차와 곡괭이",
            "canvas": make_mining_ore_cart(),
        },
        {
            "id": "hg-dng-rune-pillar-pair",
            "name": "고대 발광 룬 회랑 석기둥 한 쌍",
            "type": "structure",
            "w": 4,
            "h": 4,
            "tags": ["hunter-gate", "dungeon", "pillar", "column", "rune", "corridor"],
            "description": "발광 고대 룬 문자가 새겨진 던전 회랑 석기둥 한 쌍",
            "canvas": make_rune_pillar_pair(),
        },
        {
            "id": "hg-dng-boss-chest-mythic",
            "name": "보스 신화 룬 보물상자와 스킬룬 석판",
            "type": "container",
            "w": 3,
            "h": 2,
            "tags": ["hunter-gate", "dungeon", "boss", "chest", "loot", "skill-rune"],
            "description": "보스 클리어 보상 황금·자수정 룬 보물상자와 스킬룬 석판",
            "canvas": make_boss_chest_mythic(),
        },
        {
            "id": "hg-dng-return-waystone",
            "name": "던전 귀환 포털 마법진 비석",
            "type": "structure",
            "w": 3,
            "h": 3,
            "tags": ["hunter-gate", "dungeon", "portal", "waystone", "return", "rune"],
            "description": "던전 클리어 귀환 포털 마법진 비석",
            "canvas": make_return_waystone(),
        },
        {
            "id": "hg-dng-iron-portcullis",
            "name": "보스방 해골 아치 강철 창살 성문",
            "type": "structure",
            "w": 4,
            "h": 4,
            "tags": ["hunter-gate", "dungeon", "boss", "gate", "portcullis", "skull"],
            "description": "보스방 입구 해골 부조 석조 아치와 강철 창살 성문",
            "canvas": make_iron_portcullis(),
        },
        {
            "id": "hg-dng-blue-flame-brazier",
            "name": "청염 흑철 삼각 화로",
            "type": "prop",
            "w": 2,
            "h": 3,
            "tags": ["hunter-gate", "dungeon", "brazier", "flame", "mana", "torch"],
            "description": "푸른 마나 불꽃이 타오르는 흑철 삼각 화로",
            "canvas": make_blue_flame_brazier(),
        },
        {
            "id": "hg-dng-fallen-hunter-gear",
            "name": "선발대 파손 장비 흔적",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": ["hunter-gate", "dungeon", "gear", "sword", "shield", "backpack"],
            "description": "부러진 검·깨진 방패·배낭이 흩어진 선발대 흔적",
            "canvas": make_fallen_hunter_gear(),
        },
        {
            "id": "hg-dng-abyss-bridge-h",
            "name": "심연 균열 고대 룬 석조 다리",
            "type": "structure",
            "w": 5,
            "h": 3,
            "tags": ["hunter-gate", "dungeon", "bridge", "abyss", "rune", "stone"],
            "description": "심연 균열 위를 가로지르는 고대 룬 석조 다리",
            "canvas": make_abyss_bridge_h(),
        },
    ]

    verify_and_publish("w16", "hunter-gate", items)
    build_preview_3x(items, Path("/tmp/preview_w16.png"), scale=3)


if __name__ == "__main__":
    main()
