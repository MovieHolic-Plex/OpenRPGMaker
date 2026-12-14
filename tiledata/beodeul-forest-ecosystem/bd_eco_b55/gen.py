#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b55 (1 sprite).

Generates ONLY:
  - bd-eco-elder-wisteria-falls.png (96x96 px = 6x6 tiles, 버들 보라 등나무 폭포 대거목)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b55/pieces"


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a crisp 2-7px stepped pixel tuft pad with corner notches (zero radial circles, zero 1px noise)."""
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
    """Sculpt a 3D 45-deg top-left lit cylindrical gnarled trunk, sweeping bough, liana, or root buttress."""
    max_t = c.ramp_len(mat) - 1
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.65)), int(math.ceil(cy + rad * 0.65))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(1.0, rad)) ** 2 + ((py - cy) / max(0.8, rad * 0.7)) ** 2 > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py + seed) // 4 + px // 2) % 3
                    if rel < 0.24:
                        tone = 4 + lit_bias
                    elif rel < 0.50:
                        tone = (4 if (plate == 0 and rel < 0.38) else 3) + lit_bias
                    elif rel < 0.76:
                        tone = (1 if (rad >= 3.6 and plate == 2 and 0.56 < rel < 0.68) else 2) + min(0, lit_bias)
                    elif rel < 0.90:
                        tone = 1 + min(0, lit_bias)
                    else:
                        tone = 0
                    c.P(px, py, mat, max(0, min(max_t, tone)))


def sculpt_keyaki_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str,
    seed: int,
    tone_shift: int = 0,
    sun_crown: bool = True,
    lower_skirt: bool = False,
) -> None:
    """Sculpt an asymmetric jagged stepped 2-5px Keyaki foliage/blossom tuft lobe (zero smooth radial domes)."""
    max_t = c.ramp_len(mat) - 1
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-1, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2, -ry // 2 + 1, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, -1 + (seed % 2), 5, max(4, ry - 1)),
        (rx - 1, 1 - (seed % 2), 5, max(4, ry - 1)),
        (-2 + (seed % 3), -ry + 1, max(5, rx - 1), 4),
        (2 - (seed % 2), ry - 1, max(5, rx - 1), 4),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 7) % 3) - 1 if idx >= 2 else 0
        wb, hb = max(4, bw), max(3, bh)
        bx, by = cx + ox + jx - wb // 2, cy + oy - hb // 2
        for dy in range(hb):
            for dx in range(wb):
                if (dy in (0, hb - 1)) and (dx in (0, wb - 1)):
                    continue
                px, py = bx + dx, by + dy
                if 2 <= px < c.w - 2 and 2 <= py < c.h - 2:
                    pts.add((px, py))

    for (px, py) in pts:
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] in ("lush_green", "oak_foliage", "wisteria_violet"):
                c.P(px, py - 1, g[0], max(1, g[1] - 1))

    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.19
        score = -0.58 * nx - 0.80 * ny + shelf
        hi = max_t if sun_crown else max_t - 1
        t = (
            hi if score > 0.48 else (max_t - 1) if score > 0.12
            else (3 if mat == "wisteria_violet" else max_t - 2) if score > -0.24
            else max(1, max_t - 4) if score > -0.58 else max(1, max_t - 5)
        )
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 19, scale=3, amt=0.26)
        tone = max(1, min(max_t, ct))

        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts
        if lower_skirt and is_bot and ny > 0.30:
            tone = 0 if ny > 0.56 else min(tone, 1)
        elif is_rt and nx > 0.46 and ny > 0.04:
            tone = 0 if (lower_skirt and ny > 0.34) else min(tone, 1)
        elif is_bot and ny > 0.40:
            dn = c.get(px, py + 1)
            if dn is not None and dn[0] == "wisteria_violet" and mat in ("lush_green", "oak_foliage"):
                tone = min(tone, 2 if (((px + seed) // 4) % 2 == 0 or nx > 0.25) else 3)
            else:
                tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.22) else 2)
        elif (is_top or is_lf) and nx <= 0.25 and ny <= 0.25:
            tone = max(tone, max_t - 1 if sun_crown else max_t - 2)
        c.P(px, py, mat, tone)

    tufts = [
        (-rx // 2, -ry // 2, 5, 3, min(max_t, max_t + tone_shift)),
        (0, -ry // 2 - 1, 6, 3, min(max_t, max_t + tone_shift)),
        (-rx // 2 - 2, -1, 5, 3, max(2, min(max_t, max_t - 1 + tone_shift))),
        (1, -2, 5, 3, max(2, min(max_t, (3 if mat == "wisteria_violet" else max_t - 1) + tone_shift))),
        (-3, 2, 5, 3, max(1, min(max_t - 1, (3 if mat == "wisteria_violet" else max_t - 2) + tone_shift))),
        (rx // 2 - 2, 1, 5, 3, max(1, min(max_t - 2, max_t - 3 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, mat, tt, notch=1 + (idx % 3))


def draw_wisteria_raceme(
    c: MaterialCanvas,
    cx_top: int,
    y_top: int,
    width: int,
    length: int,
    *,
    top_tone: int,
    bot_tone: int,
    seed: int,
    crevice_left: bool = False,
    shade_right: bool = True,
    blush_crest: bool = False,
) -> None:
    """Sculpt one pendulous tapered 3/4 wisteria blossom raceme from stacked 3px floret bell clusters."""
    for dy in range(length):
        py = y_top + dy
        if not (2 <= py < c.h - 3):
            continue
        v = dy / max(1.0, float(length - 1))
        tier, tier_row = (dy + (seed % 3)) // 3, (dy + (seed % 3)) % 3
        bulge = 1 if (tier_row == 1 and dy < length - 5 and (tier + seed) % 2 == 0) else 0
        cur_w = (
            2 if dy >= length - 2 else max(2, width - 2) if dy >= length - 6
            else (max(3, width - 1) + bulge) if dy >= length - 11 else (width + bulge)
        )
        x0 = cx_top - cur_w // 2 + (-1 if (tier % 4 == 1 and dy < length - 4 and width >= 4) else 0)
        base_idx = round(top_tone + (bot_tone - top_tone) * (v ** 0.90))

        for dx in range(cur_w):
            px = x0 + dx
            if not (2 <= px < c.w - 2):
                continue
            idx = base_idx
            if tier_row == 0 and dx <= max(1, cur_w // 2) and v < 0.80:
                idx += 1
            elif tier_row == 2 and dx >= cur_w // 2:
                idx -= 1
            if idx == 4 and (tier + dx) % 2 == 1:
                idx = 3
            if dx == 0 and crevice_left and dy > 2:
                idx = min(idx, max(0 if bot_tone == 0 else 1, base_idx - 1))
            elif dx == 0 and top_tone >= 5 and v < 0.58 and tier_row <= 1:
                idx = min(6, idx + 1)
            if dx == cur_w - 1 and shade_right and cur_w >= 3:
                idx = max(0 if (bot_tone <= 1 and v > 0.42) else 1, idx - 1)
            c.P(px, py, "wisteria_violet", max(0, min(6, idx)))

    if blush_crest and top_tone >= 5:
        pad(c, cx_top - width // 2, y_top, 4, 3, "wisteria_violet", 6, notch=2)


def draw_mossy_stone_basin(c: MaterialCanvas) -> None:
    """Sculpt a 3/4 carved octagonal slate-stone spring basin (x=39..75, y=71..89) with ~55% visible top plane."""
    bx, by, bw = 39, 71, 36
    c.poly(
        [
            (bx + 6, by), (bx + bw - 6, by), (bx + bw - 1, by + 4), (bx + bw - 1, by + 8),
            (bx + bw - 6, by + 11), (bx + 6, by + 11), (bx + 1, by + 8), (bx + 1, by + 4),
        ],
        lambda px, py: ("slate_stone", 5 if (px < bx + 16 and py <= by + 4) else (4 if px < bx + 26 else 3)),
    )
    c.poly(
        [
            (bx + 8, by + 2), (bx + bw - 8, by + 2), (bx + bw - 4, by + 5), (bx + bw - 4, by + 8),
            (bx + bw - 8, by + 9), (bx + 8, by + 9), (bx + 4, by + 8), (bx + 4, by + 5),
        ],
        lambda px, py: ("slate_stone", 0 if py <= by + 3 else (1 if px > bx + 18 else 2)),
    )
    c.poly(
        [
            (bx + 8, by + 4), (bx + bw - 8, by + 4), (bx + bw - 4, by + 6), (bx + bw - 5, by + 8),
            (bx + bw - 9, by + 9), (bx + 9, by + 9), (bx + 5, by + 8), (bx + 4, by + 6),
        ],
        lambda px, py: (
            "spring_water",
            1 if py == by + 4 else (2 if (py == by + 5 and px > bx + 18) else (4 if px < bx + 22 else 3)),
        ),
    )
    c.HL(bx + 10, by + 6, 5, "spring_water", 5)
    c.HL(bx + 11, by + 6, 2, "spring_water", 6)
    c.HL(bx + 19, by + 8, 6, "spring_water", 5)
    c.HL(bx + 21, by + 5, 4, "spring_water", 4)
    c.R(bx + 15, by + 7, 3, 1, "cherry_pink", 5)
    c.R(bx + 25, by + 6, 2, 1, "wisteria_violet", 6)

    c.HL(bx + 6, by + 11, bw - 12, "slate_stone", 5)
    c.HL(bx + 20, by + 11, bw - 26, "slate_stone", 4)
    for dy in range(7):
        py = by + 12 + dy
        inset = 2 if dy < 5 else (4 if dy == 5 else 7)
        for px in range(bx + inset, bx + bw - inset):
            rel = (px - bx) / float(bw)
            t = (
                (1 if rel < 0.62 else 0) if dy == 0 else 0 if dy == 6
                else (3 if rel < 0.30 else 2 if rel < 0.64 else 1 if rel < 0.84 else 0)
            )
            c.P(px, py, "slate_stone", t)
    c.HL(bx + 5, by + 13, 9, "slate_stone", 4)
    for jx in (bx + 11, bx + 20, bx + 28):
        c.VL(jx, by + 13, 5, "slate_stone", 0 if jx >= bx + 20 else 1)

    pad(c, bx + 1, by - 3, 8, 5, "slate_stone", 3, notch=3)
    pad(c, bx + 2, by - 3, 6, 3, "slate_stone", 4, notch=1)
    c.R(bx + 4, by - 1, 3, 6, "spring_water", 4)
    c.VL(bx + 4, by - 1, 6, "spring_water", 6)
    c.HL(bx + 3, by + 5, 6, "spring_water", 6)
    c.HL(bx + 5, by + 7, 4, "spring_water", 5)

    pad(c, bx, by - 4, 7, 3, "moss_olive", 4, notch=3)
    c.R(bx + 1, by - 4, 3, 2, "moss_olive", 5)
    pad(c, bx + 1, by + 7, 7, 4, "moss_olive", 3, notch=5)
    pad(c, bx + 2, by + 7, 5, 2, "moss_olive", 4, notch=1)
    pad(c, bx + bw - 10, by + 9, 7, 4, "moss_olive", 2, notch=6)
    pad(c, bx + bw - 9, by + 9, 4, 2, "moss_olive", 3, notch=2)
    pad(c, bx + 8, by + 16, 8, 3, "moss_olive", 2, notch=3)
    c.R(bx + 9, by + 16, 4, 2, "moss_olive", 3)


def polish_canvas(c: MaterialCanvas, pinhole_max_y: int = 86) -> None:
    """Close accidental 1px upper-crown pinholes & eliminate isolated 1px single-tone confetti."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(2, min(c.h - 2, pinhole_max_y)):
            for x in range(2, c.w - 2):
                if not c.on(x, y) and y < 32:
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
                if cur is None or cur[0] in ("spring_water", "cherry_pink") or (cur[0] == "wisteria_violet" and y >= 74):
                    continue
                valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                if not valid:
                    updates.append((x, y, None, 0))
                    continue
                nbs = [
                    g for ox in (-1, 0, 1) for oy in (-1, 0, 1)
                    if (ox or oy) and (g := c.get(x + ox, y + oy)) is not None
                ]
                if not any(g == cur for g in nbs) and len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, mat, t)


def build_elder_wisteria_falls(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-elder-wisteria-falls (96x96, 6x6): Ancient 3/4 wisteria tree + cascading blossom falls + mossy basin."""
    c = MaterialCanvas(96, 96, ramps)

    # 1. Grounded 3/4 Woodland Mossy Root Terrace & flat 2:1 fallen petal mats
    pad(c, 13, 81, 69, 7, "oak_foliage", 1, notch=15)
    pad(c, 15, 77, 63, 7, "oak_foliage", 2, notch=15)
    pad(c, 17, 75, 34, 6, "moss_olive", 2, notch=15)
    pad(c, 18, 74, 22, 5, "moss_olive", 3, notch=3)
    pad(c, 20, 74, 11, 3, "moss_olive", 4, notch=3)
    c.R(22, 74, 5, 2, "moss_olive", 5)
    for fx, fy, fw, mat, ft in (
        (17, 84, 4, "wisteria_violet", 5),
        (25, 86, 5, "wisteria_violet", 3),
        (30, 83, 3, "cherry_pink", 5),
        (76, 86, 4, "wisteria_violet", 4),
    ):
        c.R(fx, fy, fw, 2 if fw >= 5 else 1, mat, ft)

    # 2. Arched Deep Background Wisteria Alcove Curtains (continuous behind trunk fork, arched above basin)
    back_curtains = [
        (15, 27, 5, 36, 2, 1, 1), (20, 27, 5, 38, 2, 0, 2), (25, 28, 5, 31, 2, 0, 3),
        (31, 27, 6, 22, 2, 1, 10), (37, 27, 6, 20, 2, 0, 11), (43, 28, 6, 23, 2, 0, 4),
        (49, 29, 5, 21, 1, 0, 5), (54, 29, 5, 20, 1, 0, 6), (59, 29, 5, 23, 2, 0, 7),
        (65, 28, 5, 29, 2, 0, 8), (71, 27, 5, 36, 1, 0, 9),
    ]
    for cx0, y0, w, ln, tt, bt, sd in back_curtains:
        draw_wisteria_raceme(c, cx0, y0, w, ln, top_tone=tt, bot_tone=bt, seed=sd, crevice_left=True, shade_right=True)

    # 3. Ancient Gnarled Braided Wisteria Trunk, Buttress Roots & Sweeping 3/4 Pergola Boughs
    draw_limb(c, [(40, 74, 4.2), (51, 73, 3.2), (64, 72, 2.5), (76, 76, 2.0)], lit_bias=-1, seed=11)
    draw_limb(c, [(74, 75, 2.2), (80, 82, 1.8), (83, 86, 1.4)], lit_bias=-1, seed=13)
    draw_limb(c, [(35, 81, 7.2), (34, 71, 6.4), (33, 60, 5.8), (35, 49, 5.4), (37, 40, 5.0)], seed=17)
    draw_limb(c, [(31, 76, 4.2), (23, 81, 3.2), (15, 85, 2.1)], seed=19)
    draw_limb(c, [(34, 78, 3.8), (30, 84, 2.9), (26, 88, 1.9)], seed=23)
    draw_limb(c, [(38, 77, 3.5), (37, 84, 2.6), (35, 88, 1.8)], lit_bias=-1, seed=29)
    draw_limb(c, [(27, 83, 2.5), (32, 73, 2.6), (38, 63, 2.5), (33, 52, 2.5), (39, 42, 2.4)], lit_bias=1, seed=31)
    c.R(34, 57, 3, 5, "oak_bark", 0)
    c.R(32, 56, 2, 4, "oak_bark", 3)
    c.R(35, 67, 3, 3, "oak_bark", 0)

    draw_limb(c, [(34, 44, 4.3), (23, 37, 3.5), (13, 31, 2.6)], seed=37)
    draw_limb(c, [(36, 41, 4.0), (29, 29, 3.2), (24, 20, 2.4)], seed=41)
    draw_limb(c, [(38, 40, 4.0), (47, 30, 3.2), (56, 22, 2.4)], seed=43)
    draw_limb(c, [(40, 44, 4.4), (52, 40, 3.6), (65, 37, 2.9), (77, 35, 2.2)], lit_bias=-1, seed=47)
    pad(c, 22, 79, 7, 3, "moss_olive", 4, notch=3)
    c.R(23, 79, 4, 2, "moss_olive", 5)

    # 4. Carved 3/4 Mossy Stone Spring Basin nestled in the root cradle
    draw_mossy_stone_basin(c)

    # 5. Asymmetric Multi-Dome Wisteria Blossom Mantle
    for bx, by, rx, ry, sd, ts, sun, sk in (
        (78, 28, 11, 7, 101, -1, False, True),
        (65, 24, 12, 7, 107, 0, True, False),
        (48, 20, 12, 7, 113, 0, True, False),
        (15, 23, 11, 7, 127, 0, True, False),
        (31, 16, 13, 8, 119, 0, True, False),
        (39, 22, 11, 6, 131, 0, True, False),
    ):
        sculpt_keyaki_lobe(c, bx, by, rx, ry, mat="wisteria_violet", seed=sd, tone_shift=ts, sun_crown=sun, lower_skirt=sk)

    # 6. Dozens of Tiered Cascading Wisteria Blossom Waterfall Racemes (mid + foreground upper tiers)
    mid_racemes = [
        (7, 24, 4, 37, 5, 3, 201, False, False, True),
        (12, 22, 5, 45, 6, 3, 203, True, True, True),
        (17, 23, 5, 50, 5, 2, 205, True, True, True),
        (22, 23, 5, 42, 5, 2, 207, True, True, False),
        (27, 24, 4, 25, 5, 3, 209, True, True, False),
        (33, 24, 5, 13, 5, 3, 211, True, True, False),
        (39, 24, 5, 12, 5, 3, 213, False, True, False),
        (45, 24, 5, 14, 5, 3, 215, True, True, False),
        (51, 24, 5, 17, 4, 2, 217, True, True, False),
        (57, 25, 5, 21, 4, 2, 219, True, True, False),
        (63, 25, 5, 26, 4, 2, 221, True, True, False),
        (69, 26, 5, 33, 4, 1, 223, True, True, False),
        (75, 26, 5, 43, 4, 1, 227, True, True, False),
        (80, 27, 5, 47, 3, 1, 229, True, True, False),
        (85, 28, 5, 42, 3, 0, 231, True, True, False),
        (89, 30, 4, 32, 2, 0, 233, True, True, False),
    ]
    upper_plumes = [
        (10, 19, 4, 23, 6, 3, 301, False, True, True),
        (16, 17, 5, 27, 6, 3, 303, True, True, True),
        (22, 15, 5, 25, 6, 3, 305, True, True, True),
        (28, 13, 5, 21, 6, 4, 307, True, True, True),
        (34, 14, 5, 18, 6, 4, 309, True, True, True),
        (41, 15, 5, 17, 6, 3, 311, True, True, True),
        (48, 16, 5, 19, 5, 3, 313, True, True, True),
        (55, 18, 5, 21, 5, 3, 315, True, True, False),
        (62, 20, 5, 22, 5, 2, 317, True, True, False),
        (70, 22, 5, 24, 4, 2, 319, True, True, False),
        (78, 24, 5, 24, 3, 1, 321, True, True, False),
    ]
    for cx0, y0, w, ln, tt, bt, sd, cl, sr, bc in (*mid_racemes, *upper_plumes):
        draw_wisteria_raceme(
            c, cx0, y0, w, ln, top_tone=tt, bot_tone=bt, seed=sd, crevice_left=cl, shade_right=sr, blush_crest=bc
        )

    # 7. Asymmetric Stepped Keyaki Green Vine-Leaf Crown Dome (zero dark top-left outline!)
    for lx, ly, rx, ry, mat, sd, ts, sun in (
        (71, 18, 11, 6, "oak_foliage", 51, -1, False),
        (58, 14, 11, 6, "lush_green", 57, 0, True),
        (16, 14, 10, 6, "lush_green", 69, 0, True),
        (39, 10, 11, 6, "lush_green", 61, 0, True),
        (27, 9, 12, 6, "lush_green", 63, 0, True),
    ):
        sculpt_keyaki_lobe(c, lx, ly, rx, ry, mat=mat, seed=sd, tone_shift=ts, sun_crown=sun)

    for tx, ty, tw, th, tt in (
        (21, 4, 6, 3, 6), (29, 3, 6, 3, 6), (38, 5, 6, 3, 6),
        (11, 10, 6, 3, 6), (18, 9, 6, 3, 5), (53, 9, 6, 3, 6), (60, 10, 5, 3, 5),
    ):
        pad(c, tx, ty, tw, th, "lush_green", tt, notch=3)

    polish_canvas(c, pinhole_max_y=86)
    c.foot_shadow(13, 88, 28, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(42, 89, 31, h=2, mat="slate_stone", t=0)
    c.foot_shadow(73, 87, 11, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    out_path = OUT_DIR / "bd-eco-elder-wisteria-falls.png"
    canvas = build_elder_wisteria_falls(ramps)
    canvas.save(out_path)
    print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
