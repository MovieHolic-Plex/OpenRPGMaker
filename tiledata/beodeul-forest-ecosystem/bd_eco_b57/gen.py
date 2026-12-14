#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b57 (1 sprite).

Target:
  - bd-eco-elder-waterfall-root.png (96x96 px = 6x6 tiles, 버들 폭포 품은 절벽 대거목, formClass=A, decal=False)
    3/4 ancient oak perched on a 2-tier mossy cliff ledge where a crystal-blue spring
    cascade pours out between its giant roots.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9"
sys.path.insert(0, f"{REPO_ROOT}/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b57/pieces")


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a crisp 2-7px stepped pixel tuft pad with corner notches (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def draw_limb(
    c: MaterialCanvas, pts: Sequence[tuple[float, float, float]], *, mat: str = "oak_bark", lit_bias: int = 0, seed: int = 0
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, bough, or giant root arch."""
    max_t = c.ramp_len(mat) - 1
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.68)), int(math.ceil(cy + rad * 0.68))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(1.0, rad)) ** 2 + ((py - cy) / max(0.8, rad * 0.72)) ** 2 > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py + seed) // 3 + px // 2) % 3
                    if rel < 0.24:
                        tone = 4 + lit_bias
                    elif rel < 0.48:
                        tone = (4 if (plate == 0 and rel < 0.36) else 3) + lit_bias
                    elif rel < 0.72:
                        tone = (1 if (rad >= 3.6 and plate == 2 and 0.56 < rel < 0.68) else 2) + min(0, lit_bias)
                    elif rel < 0.88:
                        tone = 1 + min(0, lit_bias)
                    else:
                        tone = 0
                    c.P(px, py, mat, max(0, min(max_t, tone)))


def draw_cliff_mass(
    c: MaterialCanvas, x: int, y: int, w: int, top_h: int, wall_h: int, *, seed: int, shade_bias: int = 0, moss_cover: bool = True
) -> None:
    """Sculpt a faceted 3/4 slate cliff block (~38-44% visible top plane + vertical jointed wall)."""
    mid_x, h = x + (w * 5) // 9, top_h + wall_h
    c.poly(
        [
            (x + 4, y + 1), (mid_x, y), (x + w - 4, y + 1), (x + w - 1, y + 4),
            (x + w - 1, y + h - 3), (x + w - 4, y + h - 1), (x + 3, y + h - 1), (x, y + h - 3), (x + 1, y + 4),
        ],
        lambda px, py: (
            "slate_stone",
            max(0, min(5, tex_cluster(px, py, "slate_stone", (2 if px < mid_x else 1) + shade_bias, s=seed + 11, scale=3, amt=0.30)[1])),
        ),
    )
    t1, t2 = top_h - 1, top_h
    c.poly(
        [
            (x + 4, y + 1), (mid_x, y), (x + w - 4, y + 1), (x + w - 2, y + t1),
            (mid_x + 1, y + t2), (x + 2, y + t1), (x + 1, y + 4),
        ],
        lambda px, py: (
            "slate_stone",
            max(2, min(5, tex_cluster(px, py, "slate_stone", (4 if (px - x) < (w * 3) // 5 else 3) + shade_bias, s=seed + 23, scale=3, amt=0.28)[1])),
        ),
    )
    left_span, right_span = max(3, mid_x - x - 2), max(3, x + w - mid_x - 3)
    c.HL(x + 2, y + t1, left_span, "slate_stone", max(3, min(5, 5 + shade_bias)))
    c.HL(mid_x, y + t2, right_span, "slate_stone", max(2, min(5, 4 + shade_bias)))
    c.HL(x + 2, y + t1 + 1, left_span, "slate_stone", max(0, 1 + shade_bias))
    c.HL(mid_x, y + t2 + 1, right_span, "slate_stone", 0)

    pad(c, x + 2, y + t1 + 2, max(4, left_span - 2), max(3, wall_h - 4), "slate_stone", max(1, 3 + shade_bias), notch=5)
    c.HL(x + 3, y + t1 + 2, max(3, left_span // 2), "slate_stone", max(2, 4 + shade_bias))
    for cx_off in (w // 3, (w * 2) // 3):
        jx = x + cx_off
        c.line(jx, y + t1 + 1, jx - 1, y + h - 2, "slate_stone", 0)
        if jx + 1 < x + w - 2:
            c.VL(jx + 1, y + t1 + 2, max(2, wall_h - 4), "slate_stone", max(1, 2 + shade_bias))
    pad(c, x + w - 5, y + t1 + 1, 4, max(3, wall_h - 2), "slate_stone", 0, notch=2)
    c.HL(x + 3, y + h - 1, max(3, w - 6), "slate_stone", 0)

    if moss_cover and w >= 12:
        mw = max(6, (w * 3) // 5)
        pad(c, x + 3, y + 1, mw, max(3, top_h - 2), "moss_olive", max(1, 2 + shade_bias), notch=15)
        pad(c, x + 4, y + 1, mw - 2, max(3, top_h - 3), "moss_olive", max(2, 3 + shade_bias), notch=7)
        pad(c, x + 5, y + 1, max(4, mw // 2), max(2, top_h // 2), "moss_olive", max(3, 4 + shade_bias), notch=3)
        if shade_bias >= 0:
            c.R(x + 6, y + 2, 3, 2, "moss_olive", 5)
        pad(c, x + 5, y + t1 - 1, 5, 3, "moss_olive", max(2, 3 + shade_bias), notch=12)
        c.HL(x + 6, y + t1 - 1, 3, "moss_olive", max(3, 4 + shade_bias))


def keyaki_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    seed: int,
    mat: str = "oak_foliage",
    tone_shift: int = 0,
    sun_crown: bool = True,
    lower_skirt: bool = False,
) -> None:
    """Sculpt one 3D multi-tuft Keyaki/Oak foliage lobe with crisp 2-5px serrated leaf notches."""
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-1, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2, -ry // 2 + 1, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, -1 + (seed % 2), 6, max(4, ry - 1)),
        (rx - 1, 1 - (seed % 2), 6, max(4, ry - 1)),
        (-3 + (seed % 3), -ry + 1, max(6, rx - 1), 4),
        (2 - (seed % 2), ry - 1, max(6, rx - 1), 4),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 7) % 3) - 1 if idx >= 2 else 0
        w_b, h_b = max(4, bw), max(3, bh)
        bx, by = cx + ox + jx - w_b // 2, cy + oy - h_b // 2
        for dy in range(h_b):
            for dx in range(w_b):
                if (dy in (0, h_b - 1)) and (dx in (0, w_b - 1)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < c.w - 1 and 1 <= py < c.h - 1:
                    pts.add((px, py))

    for (px, py) in pts:
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] in ("oak_foliage", "lush_green"):
                c.P(px, py - 1, g[0], max(1, g[1] - 1))

    max_t = c.ramp_len(mat) - 1
    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        score = -0.56 * nx - 0.80 * ny + shelf
        t = (5 if sun_crown else 4) if score > 0.50 else 4 if score > 0.14 else 3 if score > -0.24 else 2 if score > -0.58 else 1
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 19, scale=3, amt=0.26)
        tone = max(1, min(max_t, ct))

        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts
        if lower_skirt and is_bot and ny > 0.28:
            tone = 0 if ny > 0.55 else min(tone, 1)
        elif is_rt and nx > 0.46 and ny > 0.04:
            tone = 0 if (lower_skirt and ny > 0.34) else min(tone, 1)
        elif is_bot and ny > 0.40:
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.24) else 2)
        elif (is_top or is_lf) and nx <= 0.25 and ny <= 0.25:
            tone = max(tone, 4 if sun_crown else 3)
        c.P(px, py, mat, tone)

    tufts = [
        (-rx // 2, -ry // 2, 6, 3, min(max_t, 5 + tone_shift)),
        (0, -ry // 2 - 1, 6, 3, min(max_t, 5 + tone_shift)),
        (-rx // 2 - 2, -1, 6, 3, max(3, min(max_t, 4 + tone_shift))),
        (2, -2, 6, 3, max(3, min(max_t, 4 + tone_shift))),
        (-3, 3, 6, 3, max(2, min(4, 3 + tone_shift))),
        (rx // 2 - 2, 2, 5, 3, max(1, min(3, 2 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, mat, tt, notch=(1 + (idx % 3)))
            if 3 <= tt <= 4 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                pad(c, cx + ox + 1, cy + oy + 3, 4, 2, mat, max(1, tt - 2), notch=0)


def draw_fern_clump(c: MaterialCanvas, cx: int, cy: int, *, flip: bool = False) -> None:
    """Paint a compact 2-4px frond waterside fern rosette seated cleanly on wet rock terraces."""
    d = -1 if flip else 1
    pad(c, cx - 3, cy - 1, 7, 3, "lush_green", 2, notch=15)
    for step, (ox, oy, w, t) in enumerate([(-3 * d, -2, 4, 5), (-2 * d, -3, 3, 6), (2 * d, -3, 4, 4), (3 * d, -1, 3, 3), (-1 * d, 0, 4, 4)]):
        pad(c, cx + ox - (w // 2), cy + oy, w, 2, "lush_green", t, notch=(step % 3))


def draw_grotto_waterfall(c: MaterialCanvas) -> None:
    """Sculpt the arched root-cavern spring grotto (cx=51), 2-tier crystal cascade, and 2:1 plunge pool."""
    # 1. Arched dark spring cavern recessed beneath the ancient oak's root bridge (x=44..59, y=54..61)
    pad(c, 43, 55, 17, 7, "slate_stone", 0, notch=3)
    pad(c, 45, 53, 13, 4, "oak_bark", 0, notch=3)
    pad(c, 45, 56, 13, 5, "spring_water", 0, notch=3)
    pad(c, 46, 58, 11, 3, "spring_water", 2, notch=3)
    c.R(47, 59, 8, 2, "spring_water", 4)
    c.HL(48, 60, 6, "spring_water", 5)

    # 2. Stage-1 Upper Waterfall Drop over Tier-1 Cliff Lip (x=46..56, y=61..71)
    for py in range(61, 72):
        w_off = 1 if py >= 67 else 0
        x0, x1 = 46 - w_off, 56 + w_off
        for px in range(x0, x1 + 1):
            rel = (px - x0) / max(1.0, float(x1 - x0))
            band = ((px - x0) // 2 + (py // 3)) % 4
            tone = 2 if (rel < 0.14 or rel > 0.88) else (5 if band in (0, 1) else 4) if rel < 0.44 else (4 if band != 2 else 3) if rel < 0.74 else (3 if band == 0 else 2)
            c.P(px, py, "spring_water", tone)

    for rx, ry, rw, rh, rt in ((47, 61, 4, 2, 6), (52, 61, 3, 2, 5), (47, 64, 2, 5, 6), (51, 63, 2, 6, 5), (49, 68, 3, 3, 6), (54, 65, 2, 5, 5)):
        c.R(rx, ry, rw, rh, "spring_water", rt)

    # 3. Mid-Cliff Tier-2 Splash Shelf & Dividing Wet Mossy Rock (x=41..61, y=70..75)
    pad(c, 41, 70, 20, 5, "spring_water", 2, notch=15)
    pad(c, 43, 71, 16, 4, "spring_water", 4, notch=15)
    pad(c, 45, 70, 11, 3, "spring_water", 5, notch=3)
    c.R(46, 71, 5, 2, "spring_water", 6)
    c.R(53, 71, 4, 2, "spring_water", 6)

    draw_cliff_mass(c, 53, 71, 8, 3, 4, seed=91, shade_bias=-1, moss_cover=False)
    pad(c, 54, 71, 5, 2, "moss_olive", 3, notch=1)

    # 4. Stage-2 Lower Cascade Drop into Plunge Pool (main chute x=43..52, side chute x=58..61, y=74..80)
    for py in range(74, 80):
        for px in range(43, 53):
            rel = (px - 43) / 9.0
            c.P(px, py, "spring_water", 5 if 0.15 <= rel <= 0.56 else (4 if rel <= 0.80 else 2))
        for px in range(58, 62):
            c.P(px, py, "spring_water", 4 if px <= 59 else 2)
    c.R(45, 74, 3, 5, "spring_water", 6)
    c.R(49, 75, 3, 4, "spring_water", 5)
    c.R(58, 75, 2, 4, "spring_water", 5)

    # 5. Flat 2:1 Foreshortened 3/4 Crystal Plunge Pool (cx=50.5, cy=83.5, rx=18.5, ry=5.8)
    c.ell(
        50.5, 83.5, 18.5, 5.8,
        lambda px, py, dx, dy, d: (
            "spring_water",
            1 if (dy < -0.52 or (dx > 0.55 and dy < 0.0)) else 2 if (dy < -0.15 or d > 0.76) else 4 if (dx < -0.10 and dy > 0.05) else 3,
        ),
    )
    pad(c, 42, 78, 12, 4, "spring_water", 5, notch=15)
    pad(c, 44, 79, 8, 3, "spring_water", 6, notch=15)
    pad(c, 57, 79, 5, 2, "spring_water", 5, notch=3)
    c.R(58, 79, 3, 2, "spring_water", 6)

    for rx0, ry0, rw, rt in ((37, 82, 6, 5), (38, 82, 3, 6), (52, 83, 8, 5), (54, 83, 4, 6), (42, 86, 11, 5), (45, 86, 5, 6), (57, 86, 6, 4)):
        c.HL(rx0, ry0, rw, "spring_water", rt)


def polish_canvas(c: MaterialCanvas, pinhole_max_y: int = 89) -> None:
    """Close accidental 1-2px interior pinholes and merge any 1px single-tone confetti."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(c.h - 1, pinhole_max_y)):
            for x in range(1, c.w - 1):
                if not c.on(x, y):
                    valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                    if len(valid) >= 3:
                        best = max(set(valid), key=valid.count)
                        fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            c.P(x, y, mat, t)

    for _ in range(2):
        updates: list[tuple[int, int, str | None, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                cur = c.get(x, y)
                if cur is None:
                    continue
                valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                if not valid:
                    updates.append((x, y, None, 0))
                    continue
                nbs = [g for ox in (-1, 0, 1) for oy in (-1, 0, 1) if (ox or oy) and (g := c.get(x + ox, y + oy)) is not None]
                if not any(g == cur for g in nbs) and len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, mat, t)


def build_elder_waterfall_root(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-elder-waterfall-root (96x96 = 6x6): Asymmetric 3/4 elder oak on 2-tier waterfall cliff."""
    c = MaterialCanvas(96, 96, ramps)

    # 1. Tier-2 (Lower) Asymmetric 3/4 Mossy Cliff Ledges & Basin Bedrock (y=66..90, x=9..87)
    draw_cliff_mass(c, 26, 68, 48, 8, 15, seed=13, shade_bias=-1, moss_cover=False)
    draw_cliff_mass(c, 9, 65, 29, 9, 16, seed=17, shade_bias=0, moss_cover=True)
    draw_cliff_mass(c, 61, 68, 26, 9, 14, seed=29, shade_bias=0, moss_cover=True)

    # 2. Tier-1 (Upper) Asymmetric 3/4 Mossy Cliff Ledge (left outcrop higher y=48, right shoulder y=51)
    draw_cliff_mass(c, 15, 48, 31, 9, 12, seed=41, shade_bias=0, moss_cover=True)
    draw_cliff_mass(c, 54, 51, 27, 8, 12, seed=53, shade_bias=0, moss_cover=True)
    pad(c, 34, 48, 27, 6, "moss_olive", 2, notch=15)
    pad(c, 35, 48, 22, 5, "moss_olive", 3, notch=15)
    pad(c, 36, 48, 11, 3, "moss_olive", 4, notch=3)

    # 3. Deep Shaded Back-Canopy Volume Behind the Mighty Forked Oak Boughs
    keyaki_lobe(c, 45, 24, 18, 9, seed=5, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 65, 27, 15, 9, seed=9, tone_shift=-1, sun_crown=False, lower_skirt=True)

    # 4. Crystal-Blue Spring Grotto, 2-Tier Cascade & Foreshortened Plunge Pool (cx=51)
    draw_grotto_waterfall(c)

    # Foreground mossy basin rim boulders & natural stone spillway lip (y=81..91)
    draw_cliff_mass(c, 21, 80, 16, 5, 6, seed=61, shade_bias=0, moss_cover=True)
    draw_cliff_mass(c, 63, 81, 16, 5, 6, seed=67, shade_bias=-1, moss_cover=True)
    draw_cliff_mass(c, 35, 86, 13, 3, 3, seed=71, shade_bias=0, moss_cover=False)
    draw_cliff_mass(c, 53, 86, 13, 3, 3, seed=73, shade_bias=-1, moss_cover=False)
    pad(c, 37, 86, 7, 2, "moss_olive", 4, notch=1)
    pad(c, 55, 86, 6, 2, "moss_olive", 3, notch=2)
    pad(c, 48, 87, 6, 4, "spring_water", 4, notch=3)
    c.R(49, 87, 3, 3, "spring_water", 6)
    c.HL(48, 91, 6, "spring_water", 2)

    # 5. Colossal Asymmetric Ancient Oak Trunk (cx=43, y=31..52) & Giant Arching Cliff Roots
    # Outer cliff-wrapping anchor roots descending from Tier 1 across Tier 2 rock shelves
    draw_limb(c, [(37, 49, 3.8), (27, 52, 3.2), (19, 59, 2.7), (15, 68, 2.2), (13, 77, 1.6)], seed=11)
    draw_limb(c, [(55, 51, 3.7), (67, 55, 3.1), (74, 63, 2.6), (78, 72, 2.1), (81, 80, 1.5)], lit_bias=-1, seed=15)

    # Massive gnarled elder trunk seated on the upper-left/center cliff saddle (17px tall exposed trunk + boughs!)
    draw_limb(c, [(44, 50, 7.6), (43, 43, 6.6), (42, 35, 5.8)], seed=19)
    # Connected 3-way forked upper boughs visibly supporting the vaulted oak canopy
    draw_limb(c, [(38, 36, 4.3), (28, 30, 3.5), (19, 24, 2.7)], seed=23)
    draw_limb(c, [(42, 34, 4.2), (41, 25, 3.4), (39, 17, 2.7)], seed=27)
    draw_limb(c, [(47, 36, 4.3), (58, 30, 3.5), (69, 26, 2.7)], lit_bias=-1, seed=31)

    # Giant arched left & right primary roots framing the crystal spring cavern mouth!
    draw_limb(c, [(40, 49, 4.9), (38, 56, 4.2), (36, 64, 3.5), (33, 72, 2.9), (28, 79, 2.2), (24, 84, 1.6)], seed=35)
    draw_limb(c, [(49, 49, 4.8), (57, 54, 4.2), (61, 62, 3.6), (64, 71, 3.0), (68, 79, 2.3), (72, 84, 1.6)], lit_bias=-1, seed=39)

    # Secondary gnarled root claws gripping the wet grotto walls & lower terrace boulders
    draw_limb(c, [(37, 60, 2.6), (41, 66, 2.0), (40, 72, 1.5)], seed=43)
    draw_limb(c, [(60, 59, 2.6), (58, 65, 2.0), (59, 71, 1.5)], lit_bias=-1, seed=47)
    draw_limb(c, [(33, 70, 2.4), (24, 73, 1.9), (19, 80, 1.5)], seed=51)

    # Sculpted vertical bark furrow & shaded bough-crotch crease (zero horizontal eye-slits)
    c.R(44, 39, 3, 7, "oak_bark", 1)
    c.VL(46, 38, 9, "oak_bark", 0)
    c.VL(40, 38, 8, "oak_bark", 3)
    c.VL(38, 39, 7, "oak_bark", 4)

    # Lush 3D moss cushions & bracket fungi on sunlit root knees & damp right grotto root
    for mx, my, mw, mh, mt in ((33, 50, 6, 3, 4), (34, 50, 3, 2, 5), (23, 51, 6, 3, 4), (31, 68, 5, 3, 4), (58, 53, 5, 3, 3), (63, 69, 5, 2, 3)):
        pad(c, mx, my, mw, mh, "moss_olive", mt, notch=3)

    c.HL(61, 62, 4, "fungi_berry", 4)
    c.HL(62, 62, 2, "fungi_berry", 5)
    c.HL(61, 63, 4, "fungi_berry", 2)
    c.HL(63, 65, 3, "fungi_berry", 4)
    c.HL(63, 66, 3, "fungi_berry", 1)

    # Compact waterside fern rosettes seated cleanly atop the wet Tier-1 & Tier-2 rock terraces
    draw_fern_clump(c, 22, 64, flip=False)
    draw_fern_clump(c, 28, 77, flip=False)
    draw_fern_clump(c, 70, 78, flip=True)

    # 6. Grand Asymmetric Vaulted 3/4 Ancient Oak Canopy (10 Stepped Keyaki Leaf-Tuft Lobes)
    # Vaulted arch over cx=42..46 leaves the colossal forked trunk & boughs unmistakably visible!
    keyaki_lobe(c, 16, 30, 11, 7, seed=61, lower_skirt=True)
    keyaki_lobe(c, 76, 33, 12, 7, seed=67, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 29, 28, 12, 7, seed=71, lower_skirt=True)
    keyaki_lobe(c, 61, 30, 13, 7, seed=77, tone_shift=-1, sun_crown=False, lower_skirt=True)

    keyaki_lobe(c, 17, 20, 12, 8, seed=83, lower_skirt=False)
    keyaki_lobe(c, 73, 23, 13, 8, seed=89, tone_shift=0, sun_crown=False, lower_skirt=False)
    keyaki_lobe(c, 57, 20, 14, 8, seed=97, lower_skirt=False)
    keyaki_lobe(c, 33, 19, 15, 8, seed=103, lower_skirt=False)

    keyaki_lobe(c, 51, 12, 14, 8, seed=109, lower_skirt=False)
    keyaki_lobe(c, 35, 10, 15, 8, seed=113, lower_skirt=False)

    # Crisp sunlit upper-left Keyaki leaf-tuft shelves (zero dark outline wrapping sunlit top-left!)
    for tx, ty, tw, th in ((27, 3, 7, 3), (35, 2, 7, 3), (46, 5, 6, 3), (19, 10, 6, 3), (9, 15, 6, 3), (25, 14, 6, 3), (8, 25, 5, 3)):
        pad(c, tx, ty, tw, th, "oak_foliage", 5, notch=3)
    for lx, ly in ((30, 4), (21, 11), (11, 16)):
        c.R(lx, ly, 3, 2, "lush_green", 5)

    polish_canvas(c, pinhole_max_y=89)

    c.foot_shadow(11, 89, 24, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(23, 91, 54, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(64, 90, 22, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    canvas = build_elder_waterfall_root(ramps)
    out_path = canvas.save(OUT_DIR / "bd-eco-elder-waterfall-root.png")
    print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
