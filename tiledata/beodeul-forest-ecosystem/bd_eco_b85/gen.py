#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b85 generator (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b85/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-5px stepped pixel leaf/moss/petal tuft (zero 1px noise, zero smooth circles)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def draw_cyl_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat: str,
    tones: tuple[int, int, int, int] = (4, 3, 2, 0),
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical root, stalk, or stem segment."""
    t_hi, t_mid, t_sh, t_rim = tones
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 3.0), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.65)), int(math.ceil(cy + rad * 0.65))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx = (px - cx) / max(0.85, rad)
                    ny = (py - cy) / max(0.75, rad * 0.7)
                    if nx * nx + ny * ny > 1.08:
                        continue
                    rel = (px - ix0) / span
                    grain = ((py // 3) + (px // 2)) % 3
                    tone = (
                        t_hi if rel < 0.30 else
                        (t_hi if (grain == 0 and rel < 0.45) else t_mid) if rel < 0.62 else
                        t_sh if rel < 0.85 else t_rim
                    )
                    mc.P(px, py, mat, tone)


def draw_spiky_leaf(
    mc: MaterialCanvas,
    rows: list[tuple[int, int, int]],
    *,
    lit_left: bool = True,
    bright_bias: int = 0,
) -> None:
    """Paint a stepped spiky thistle/woodland leaf from explicit `(y, x0, x1)` spans."""
    n_rows = len(rows)
    for idx, (py, x0, x1) in enumerate(rows):
        w = max(1, x1 - x0 + 1)
        vy = idx / max(1.0, float(n_rows - 1))
        for px in range(x0, x1 + 1):
            rel = (px - x0) / max(1.0, float(w - 1)) if w > 1 else 0.5
            if idx == n_rows - 1 and vy > 0.6:
                mc.P(px, py, "oak_foliage", 0 if rel > 0.35 else 1)
            elif idx == 0 and (rel <= 0.65 if lit_left else rel <= 0.45):
                mc.P(px, py, "lush_green", min(6, 5 + bright_bias))
            else:
                score = (1.0 - rel if lit_left else 0.75 - rel * 0.7) * 0.6 + (1.0 - vy) * 0.5
                if score > 0.78:
                    mc.P(px, py, "lush_green", min(6, 5 + bright_bias))
                elif score > 0.54:
                    mc.P(px, py, "lush_green", max(2, 4 + bright_bias))
                elif score > 0.32:
                    mc.P(px, py, "oak_foliage", max(1, 3 + min(0, bright_bias)))
                else:
                    mc.P(px, py, "oak_foliage", 1 if vy < 0.75 else 0)


def draw_thistle_pom(mc: MaterialCanvas, cx: int, cy: int, big: bool = True) -> None:
    """Sculpt a chunky 3/4 purple-pink thistle flower head + prickly green involucre cup."""
    if big:
        cup_rows = [(cy + 3, cx - 3, cx + 3), (cy + 4, cx - 2, cx + 2), (cy + 5, cx - 2, cx + 1)]
        floret_rows = [
            (cy - 3, [(cx - 2, cx - 1, "cherry_pink", 5), (cx + 1, cx + 2, "cherry_pink", 4)]),
            (cy - 2, [(cx - 3, cx - 1, "cherry_pink", 5), (cx, cx + 1, "cherry_pink", 4), (cx + 2, cx + 3, "cherry_pink", 3)]),
            (cy - 1, [(cx - 3, cx - 1, "cherry_pink", 4), (cx, cx + 1, "cherry_pink", 3), (cx + 2, cx + 3, "wisteria_violet", 3)]),
            (cy, [(cx - 2, cx - 1, "cherry_pink", 3), (cx, cx + 1, "wisteria_violet", 3), (cx + 2, cx + 2, "wisteria_violet", 2)]),
            (cy + 1, [(cx - 2, cx - 1, "cherry_pink", 2), (cx, cx + 2, "wisteria_violet", 2)]),
            (cy + 2, [(cx - 2, cx, "cherry_pink", 1), (cx + 1, cx + 2, "wisteria_violet", 1)]),
        ]
    else:
        cup_rows = [(cy + 2, cx - 2, cx + 2), (cy + 3, cx - 2, cx + 1), (cy + 4, cx - 1, cx + 1)]
        floret_rows = [
            (cy - 2, [(cx - 2, cx - 1, "cherry_pink", 5), (cx + 1, cx + 2, "cherry_pink", 4)]),
            (cy - 1, [(cx - 2, cx, "cherry_pink", 4), (cx + 1, cx + 2, "cherry_pink", 3)]),
            (cy, [(cx - 2, cx - 1, "cherry_pink", 3), (cx, cx + 2, "wisteria_violet", 3)]),
            (cy + 1, [(cx - 2, cx, "cherry_pink", 2), (cx + 1, cx + 2, "wisteria_violet", 1)]),
        ]
    for py, x0, x1 in cup_rows:
        span = max(1, x1 - x0)
        for px in range(x0, x1 + 1):
            rel = (px - x0) / float(span)
            if py == cup_rows[-1][0]:
                mc.P(px, py, "oak_foliage", 1 if rel < 0.5 else 0)
            elif rel < 0.34:
                mc.P(px, py, "lush_green", 4)
            else:
                mc.P(px, py, "oak_foliage", 3 if rel < 0.72 else 1)
    for py, spans in floret_rows:
        for x0, x1, mat, tone in spans:
            for px in range(x0, x1 + 1):
                mc.P(px, py, mat, tone)


def build_thistle_burdock(ramps: PaletteRamps) -> MaterialCanvas:
    """16x32 chunky 3/4 spiky green woodland thistle topped with two staggered purple-pink pom-poms."""
    mc = MaterialCanvas(16, 32, ramps)
    mc.R(6, 19, 4, 5, "oak_foliage", 1)
    draw_spiky_leaf(mc, [(19, 2, 5), (20, 1, 7), (21, 2, 8), (22, 3, 8), (23, 4, 8)], lit_left=True, bright_bias=1)
    draw_spiky_leaf(mc, [(20, 10, 13), (21, 8, 14), (22, 7, 13), (23, 7, 12)], lit_left=False, bright_bias=0)

    for py in range(10, 26):
        mc.P(5, py, "lush_green", 5 if py < 19 else 4)
        mc.P(6, py, "oak_foliage", 4 if py < 21 else 3)
        mc.P(7, py, "oak_foliage", 1 if py < 22 else 0)
    draw_cyl_limb(mc, [(7.0, 18.0, 1.3), (9.5, 15.5, 1.2), (11.5, 13.0, 1.1)], mat="oak_foliage", tones=(4, 3, 2, 1))

    draw_spiky_leaf(mc, [(13, 1, 3), (14, 2, 5), (15, 1, 6), (16, 3, 6)], lit_left=True, bright_bias=1)
    draw_spiky_leaf(mc, [(16, 11, 14), (17, 9, 13), (18, 8, 14), (19, 8, 12)], lit_left=False, bright_bias=0)
    draw_spiky_leaf(mc, [(23, 1, 5), (24, 0, 6), (25, 1, 6), (26, 0, 5), (27, 2, 6), (28, 3, 6)], lit_left=True, bright_bias=0)
    draw_spiky_leaf(mc, [(23, 9, 13), (24, 9, 15), (25, 9, 14), (26, 10, 15), (27, 9, 13), (28, 9, 12)], lit_left=False, bright_bias=-1)
    draw_spiky_leaf(mc, [(24, 5, 9), (25, 4, 10), (26, 5, 9), (27, 4, 10), (28, 5, 9), (29, 6, 8)], lit_left=True, bright_bias=0)

    mc.R(1, 20, 2, 1, "moss_olive", 5)
    mc.R(1, 24, 2, 1, "moss_olive", 5)
    mc.R(13, 24, 2, 1, "moss_olive", 4)
    draw_thistle_pom(mc, 6, 5, big=True)
    draw_thistle_pom(mc, 12, 10, big=False)
    mc.foot_shadow(3, 29, 10, h=2, mat="oak_foliage", t=0)
    return mc


def build_ginseng_berry(ramps: PaletteRamps) -> MaterialCanvas:
    """16x16 rare 3/4 five-leaf woodland mountain ginseng plant crowned with a bright crimson berry cluster."""
    mc = MaterialCanvas(16, 16, ramps)
    mc.R(5, 12, 6, 2, "oak_bark", 2)
    mc.R(5, 12, 2, 1, "moss_olive", 4)
    mc.R(9, 12, 2, 2, "oak_bark", 0)
    mc.R(5, 7, 6, 2, "oak_foliage", 1)
    for py in range(7, 13):
        mc.P(7, py, "moss_olive", 4)
        mc.P(8, py, "oak_foliage", 2)

    draw_spiky_leaf(mc, [(4, 3, 5), (5, 2, 6), (6, 3, 6)], lit_left=True, bright_bias=1)
    draw_spiky_leaf(mc, [(4, 10, 12), (5, 9, 13), (6, 9, 12)], lit_left=False, bright_bias=0)
    draw_spiky_leaf(mc, [(7, 1, 4), (8, 0, 5), (9, 1, 5), (10, 2, 4)], lit_left=True, bright_bias=1)
    draw_spiky_leaf(mc, [(7, 11, 14), (8, 10, 15), (9, 10, 14), (10, 11, 13)], lit_left=False, bright_bias=-1)
    draw_spiky_leaf(mc, [(8, 6, 9), (9, 5, 10), (10, 5, 10), (11, 6, 9), (12, 7, 8)], lit_left=True, bright_bias=0)

    for px, py in ((5, 7), (6, 7), (9, 7), (10, 7), (5, 9), (10, 9)):
        mc.P(px, py, "oak_foliage", 0)

    mc.P(7, 6, "lush_green", 4)
    mc.P(8, 6, "oak_foliage", 2)
    for px, py, mat, tone in (
        (6, 1, "maple_crimson", 6), (7, 1, "maple_crimson", 5), (8, 1, "maple_crimson", 4), (9, 1, "fungi_berry", 3),
        (5, 2, "maple_crimson", 6), (6, 2, "maple_crimson", 5), (7, 2, "fungi_berry", 3), (8, 2, "maple_crimson", 4),
        (9, 2, "fungi_berry", 1), (10, 2, "maple_crimson", 3),
        (5, 3, "maple_crimson", 4), (6, 3, "fungi_berry", 3), (7, 3, "maple_crimson", 3), (8, 3, "fungi_berry", 1),
        (9, 3, "maple_crimson", 3), (10, 3, "maple_crimson", 2),
        (5, 4, "maple_crimson", 3), (6, 4, "fungi_berry", 1), (7, 4, "maple_crimson", 3), (8, 4, "maple_crimson", 2),
        (9, 4, "fungi_berry", 0), (10, 4, "maple_crimson", 1),
        (6, 5, "maple_crimson", 2), (7, 5, "fungi_berry", 0), (8, 5, "maple_crimson", 1), (9, 5, "maple_crimson", 1),
    ):
        mc.P(px, py, mat, tone)

    mc.foot_shadow(4, 14, 8, h=2, mat="oak_foliage", t=0)
    return mc


def draw_sasa_blade(
    mc: MaterialCanvas,
    x0: int,
    y0: int,
    dx_step: float,
    dy_step: float,
    length: int,
    width: int,
    *,
    tier: str = "mid",
) -> None:
    """Sculpt a broad 3-4px lance-shaped Sasa-bamboo (`조릿대`) leaf blade with 3/4 top-plane sheen."""
    for i in range(length):
        u = i / max(1.0, float(length - 1))
        cx, cy = x0 + dx_step * i, y0 + dy_step * i + (u * u) * 2.0
        cur_w = max(2 if i < length - 1 else 1, round(width * (1.0 - 0.50 * abs(u - 0.35))))
        for off in range(cur_w):
            px = int(round(cx)) + (off if abs(dy_step) >= abs(dx_step) * 0.65 else 0)
            py = int(round(cy)) + (off if abs(dy_step) < abs(dx_step) * 0.65 else 0)
            if not (0 <= px < mc.w and 0 <= py < mc.h):
                continue
            if tier == "back":
                mat = "pine_teal" if off == cur_w - 1 else "oak_foliage"
                tone = 1 if off == cur_w - 1 else (4 if off == 0 and u < 0.6 else 3)
            elif tier == "sun":
                if off == 0 and u < 0.72:
                    mat, tone = "lush_green", (6 if u < 0.45 else 5)
                elif off < cur_w - 1:
                    mat, tone = "lush_green", (5 if u < 0.55 else 4)
                else:
                    mat, tone = "oak_foliage", 2
            else:
                mat, tone = ("lush_green", 5) if (off == 0 and u < 0.65) else (
                    ("lush_green", 4 if u < 0.5 else 3) if off < cur_w - 1 else ("oak_foliage", 1)
                )
            mc.P(px, py, mat, tone)


def draw_bamboo_shoot(mc: MaterialCanvas, cx: int, y_top: int, y_bot: int, half_w: float) -> None:
    """Sculpt a plump 3/4 conical tan-and-green bamboo shoot (`죽순`) with chunky 3px overlapping husks."""
    h = max(4, y_bot - y_top)
    for dy in range(h + 1):
        py = y_top + dy
        v = dy / float(h)
        profile = half_w * (0.20 + 0.84 * (v ** 0.72))
        x0, x1 = int(round(cx - profile)), int(round(cx + profile))
        span = max(1, x1 - x0)
        sheath_tier = (dy + (1 if cx % 2 else 0)) // 3
        is_sheath_seam = ((dy + 1) % 3 == 0) and v > 0.34
        for px in range(x0, x1 + 1):
            rel = (px - x0) / float(span)
            if v <= 0.32:
                if rel < 0.38:
                    mc.P(px, py, "lush_green" if v < 0.16 else "moss_olive", 5)
                elif rel < 0.76:
                    mc.P(px, py, "moss_olive", 4 if v < 0.20 else 3)
                else:
                    mc.P(px, py, "oak_foliage", 2 if v < 0.20 else 1)
            elif rel >= 0.84 or (py == y_bot and rel > 0.35):
                mc.P(px, py, "oak_bark", 0 if rel >= 0.90 else 1)
            elif is_sheath_seam:
                mc.P(px, py, "oak_bark", 1 if (px - x0) >= span // 2 else (3 if rel < 0.42 else 2))
            elif sheath_tier % 2 == 0:
                mc.P(px, py, "birch_cream" if rel < 0.66 else "oak_bark", 5 if rel < 0.34 else (4 if rel < 0.66 else 2))
            else:
                mc.P(px, py, "oak_bark", 4 if rel < 0.34 else (3 if rel < 0.66 else 1))
    mc.R(cx - max(1, int(half_w) - 1), y_top + max(3, int(h * 0.46)), 2, 2, "moss_olive", 4)


def build_bamboo_shoots(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 3/4 low mountain Sasa-bamboo grass clump with three plump tan-and-green bamboo shoots."""
    mc = MaterialCanvas(32, 32, ramps)
    for cx, cy, tw, th, mat, t in (
        (16, 13, 18, 8, "oak_foliage", 2), (9, 16, 12, 8, "oak_foliage", 2),
        (23, 16, 12, 8, "pine_teal", 2), (16, 20, 22, 8, "oak_foliage", 1),
        (11, 12, 7, 3, "lush_green", 4), (19, 12, 7, 3, "oak_foliage", 3),
    ):
        paint_tuft(mc, cx, cy, tw, th, mat, t, shape=cx + cy)

    for x0, y0, dxs, dys, ln, wd, tr in (
        (12, 12, -0.85, -0.82, 9, 3, "sun"), (15, 11, -0.30, -0.88, 8, 3, "sun"),
        (18, 11, 0.32, -0.85, 8, 3, "mid"), (21, 12, 0.85, -0.72, 9, 3, "back"),
        (8, 15, -0.92, -0.45, 8, 3, "sun"), (23, 15, 0.92, -0.35, 8, 3, "back"),
    ):
        draw_sasa_blade(mc, x0, y0, dxs, dys, ln, wd, tier=tr)

    draw_bamboo_shoot(mc, 22, 9, 22, half_w=2.6)
    for x0, y0, dxs, dys, ln, wd, tr in (
        (8, 18, -0.90, -0.05, 8, 3, "sun"), (14, 17, 0.25, -0.65, 7, 3, "sun"),
        (17, 19, -0.25, -0.55, 6, 3, "mid"), (24, 18, 0.88, 0.12, 7, 3, "mid"),
        (23, 21, 0.82, 0.35, 7, 3, "back"),
    ):
        draw_sasa_blade(mc, x0, y0, dxs, dys, ln, wd, tier=tr)

    draw_bamboo_shoot(mc, 10, 6, 24, half_w=3.2)
    for cx, cy, tw, th, mat, t, sh in (
        (10, 25, 9, 3, "oak_bark", 2, 1), (16, 26, 14, 3, "oak_bark", 1, 2),
        (8, 25, 5, 2, "moss_olive", 3, 0), (24, 24, 6, 3, "lush_green", 3, 3),
    ):
        paint_tuft(mc, cx, cy, tw, th, mat, t, shape=sh)

    draw_sasa_blade(mc, 7, 22, -0.80, 0.38, 7, 3, tier="sun")
    draw_sasa_blade(mc, 13, 22, -0.35, 0.55, 6, 3, tier="sun")
    draw_sasa_blade(mc, 22, 22, 0.82, 0.42, 7, 3, tier="mid")
    draw_bamboo_shoot(mc, 17, 15, 28, half_w=2.8)
    paint_tuft(mc, 13, 27, 5, 2, "lush_green", 4, shape=1)
    paint_tuft(mc, 22, 26, 5, 2, "oak_foliage", 2, shape=2)
    mc.foot_shadow(5, 28, 22, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(13, 29, 10, h=2, mat="oak_foliage", t=0)
    return mc


def draw_glow_mushroom(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    stem_pts: list[tuple[float, float, float]],
    *,
    seed: int,
) -> None:
    """Sculpt a crisp 3/4 fluted bioluminescent cyan-teal mushroom (scalloped cap + dark gill rim + slender glowing stem)."""
    y_min = min(p[1] for p in stem_pts)
    y_span = max(1.0, max(p[1] for p in stem_pts) - y_min)
    for idx in range(len(stem_pts) - 1):
        x0, y0, r0 = stem_pts[idx]
        x1, y1, r1 = stem_pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 3.0), 2)
        for s in range(steps + 1):
            u = s / steps
            sx, sy, sr = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            vy = (sy - y_min) / y_span
            ix0, ix1 = int(round(sx - sr)), int(round(sx + sr))
            span = max(1.0, float(ix1 - ix0))
            py = int(round(sy))
            for px in range(ix0, ix1 + 1):
                rel = (px - ix0) / span
                tone = (5 if rel < 0.55 else 3) if vy < 0.30 else ((4 if rel < 0.55 else 2) if vy < 0.70 else (3 if rel < 0.50 else 1))
                mc.P(px, py, "glow_cyan", tone)

    cap_pts: set[tuple[int, int]] = set()
    for ox, oy, bw, bh in (
        (0, 0, rx * 2, max(2, ry * 2 - 2)),
        (0, -1, max(4, rx * 2 - 2), max(2, ry * 2 - 1)),
        (-rx // 2, 1, max(3, rx), max(2, ry)),
        (rx // 2, 1, max(3, rx), max(2, ry)),
    ):
        bx, by = cx + ox - bw // 2, cy + oy - bh // 2
        for dy in range(bh):
            for dx in range(bw):
                if dy == 0 and (dx == 0 or dx == bw - 1 or (bw >= 8 and (dx == 1 or dx == bw - 2))):
                    continue
                px, py = bx + dx, by + dy
                if dy == bh - 1 and ((px + seed) // 2) % 2 == 1 and bh >= 4:
                    continue
                if 0 <= px < mc.w and 0 <= py < mc.h:
                    cap_pts.add((px, py))

    for px, py in cap_pts:
        for ox, oy in ((0, 1), (1, 0), (-1, 0)):
            if (px + ox, py + oy) not in cap_pts and mc.on(px + ox, py + oy):
                g = mc.get(px + ox, py + oy)
                if g and g[0] in ("glow_cyan", "spring_water"):
                    mc.P(px + ox, py + oy, "glow_cyan", 0 if oy == 1 else 1)

    for px, py in cap_pts:
        nx, ny = (px - cx) / max(1.0, float(rx)), (py - cy) / max(1.0, float(ry))
        score = -0.50 * nx - 0.84 * ny + ((((px + seed) // 2) % 2) * 0.16 if ny > -0.1 else 0.0)
        if (px, py + 1) not in cap_pts and ny >= 0.22:
            mc.P(px, py, "glow_cyan", 2 if (((px + seed) // 2) % 2 == 0 and nx < 0.35) else 0)
        elif (px + 1, py) not in cap_pts and nx > 0.45 and ny > -0.25:
            mc.P(px, py, "glow_cyan", 1)
        else:
            mc.P(px, py, "glow_cyan", 5 if score > 0.42 else (4 if score > 0.02 else (3 if score > -0.40 else 2)))

    if rx >= 4:
        mc.R(cx - rx // 2, cy - max(1, ry // 2), min(3, rx - 2), 1, "spring_water", 6)
        if ry >= 3:
            mc.R(cx - rx // 2, cy - max(1, ry // 2) + 1, 2, 1, "spring_water", 6)


def build_moonlight_fungi(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 five staggered 3/4 bioluminescent cyan-teal mushroom caps glowing over dark mossy roots."""
    mc = MaterialCanvas(32, 32, ramps)
    draw_cyl_limb(mc, [(2.0, 26.5, 2.3), (9.0, 22.0, 3.2), (17.0, 21.5, 3.3), (24.0, 24.5, 2.8), (29.5, 27.0, 1.9)], mat="oak_bark", tones=(2, 1, 0, 0))
    draw_cyl_limb(mc, [(10.0, 23.0, 2.5), (7.0, 27.0, 2.1), (4.0, 28.5, 1.5)], mat="red_cedar", tones=(2, 1, 0, 0))
    draw_cyl_limb(mc, [(15.5, 23.0, 2.4), (14.0, 27.5, 2.1), (12.0, 29.0, 1.5)], mat="oak_bark", tones=(2, 1, 0, 0))
    draw_cyl_limb(mc, [(21.0, 23.5, 2.4), (23.5, 27.5, 2.0), (26.0, 29.0, 1.5)], mat="red_cedar", tones=(2, 1, 0, 0))
    mc.R(9, 25, 4, 3, "red_cedar", 0)
    mc.R(17, 24, 5, 4, "red_cedar", 0)

    for cx, cy, tw, th, mat, t in (
        (10, 21, 7, 3, "oak_foliage", 2), (17, 21, 8, 3, "oak_foliage", 1),
        (24, 23, 6, 3, "oak_foliage", 2), (6, 26, 5, 2, "oak_foliage", 1),
        (11, 20, 4, 2, "pine_teal", 3), (18, 20, 4, 2, "glow_cyan", 2), (23, 22, 4, 2, "pine_teal", 3),
    ):
        paint_tuft(mc, cx, cy, tw, th, mat, t, shape=cx + cy)

    draw_glow_mushroom(mc, 19, 5, 5, 3, [(19.0, 7.0, 0.8), (18.5, 13.5, 0.8), (18.0, 20.5, 1.0)], seed=11)
    draw_glow_mushroom(mc, 9, 8, 6, 3, [(9.0, 10.5, 0.9), (9.5, 16.0, 0.9), (10.5, 21.0, 1.1)], seed=23)
    draw_glow_mushroom(mc, 26, 12, 4, 3, [(25.5, 14.0, 0.7), (24.5, 18.5, 0.8), (23.5, 23.0, 0.9)], seed=37)
    draw_glow_mushroom(mc, 16, 14, 5, 3, [(16.0, 16.0, 0.8), (16.0, 20.0, 0.9), (15.5, 24.0, 1.1)], seed=49)
    draw_glow_mushroom(mc, 6, 17, 4, 2, [(6.5, 18.5, 0.7), (7.0, 22.0, 0.8), (7.5, 25.0, 0.9)], seed=61)

    mc.R(9, 21, 3, 1, "glow_cyan", 3)
    mc.R(14, 24, 3, 1, "glow_cyan", 3)
    mc.R(6, 25, 3, 1, "glow_cyan", 2)
    mc.R(22, 23, 3, 1, "pine_teal", 4)
    mc.foot_shadow(3, 28, 25, h=2, mat="glow_cyan", t=0)
    mc.foot_shadow(8, 29, 18, h=2, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in {
        "bd-eco-flora-thistle-burdock": build_thistle_burdock,
        "bd-eco-flora-ginseng-berry": build_ginseng_berry,
        "bd-eco-flora-bamboo-shoots": build_bamboo_shoots,
        "bd-eco-fungi-moonlight-glow": build_moonlight_fungi,
    }.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        builder(ramps).save(out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
