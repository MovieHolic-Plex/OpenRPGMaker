#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b51 (2 sprites).

Generates ONLY the 2 target archway sprites into bd_eco_b51/pieces/<id>.png:
  - bd-eco-arch-autumn-maple.png (96x80, 6x5 tiles, 버들 진홍 단풍 터널문)
  - bd-eco-arch-root-cavern.png  (80x64, 5x4 tiles, 버들 거목 뿌리 동굴문)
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
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b51/pieces")


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-7px stepped pixel tuft/slab pad with optional corner notches."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def draw_cyl_limb(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    lit_bias: int = 0,
    seed: int = 0,
) -> None:
    """Sculpt a 3D 45-deg top-left lit tapered trunk, overhead arch bough, or colossal root."""
    hi = c.ramp_len(mat) - 1
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        dx_s, dy_s = x1 - x0, y1 - y0
        seg_len = max(1.0, math.hypot(dx_s, dy_s))
        nx_p, ny_p = -dy_s / seg_len, dx_s / seg_len
        if nx_p * (-0.62) + ny_p * (-0.78) < 0:
            nx_p, ny_p = -nx_p, -ny_p
        steps = max(2, int(seg_len * 2.6))
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy, rad = x0 + dx_s * u, y0 + dy_s * u, r0 + (r1 - r0) * u
            ry = max(1.1, rad * 0.78)
            for py in range(int(math.floor(cy - ry)), int(math.ceil(cy + ry)) + 1):
                for px in range(int(math.floor(cx - rad)), int(math.ceil(cx + rad)) + 1):
                    ox, oy = (px - cx) / max(1.0, rad), (py - cy) / max(0.9, ry)
                    if ox * ox + oy * oy > 1.05:
                        continue
                    cross = ox * nx_p + oy * ny_p
                    lit = 0.58 * cross + 0.42 * (-0.56 * ox - 0.82 * oy)
                    plate = ((px + seed) // 3 + (py + seed) // 3) % 3
                    v = lit + (0.12 if plate == 0 else (-0.10 if plate == 2 else 0.0))
                    if v > 0.36:
                        tone = (hi if (v > 0.66 and rad >= 3.0 and lit_bias >= 0) else hi - 1) + min(0, lit_bias)
                    elif v > -0.08:
                        tone = max(2, hi - 2) + lit_bias
                    elif v > -0.52:
                        tone = max(1, hi - 3) + min(0, lit_bias)
                    else:
                        tone = 0 if (hi <= 5 or v < -0.74) else 1
                    c.P(px, py, mat, max(0, min(hi, tone)))


def keyaki_lobe(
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
    """Sculpt a 3D jagged stepped Keyaki leaf-tuft lobe (overlapping tuft shelves, zero radial blobs)."""
    hi = c.ramp_len(mat) - 1
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-1, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2, -ry // 2 + 1, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, -1 + (seed % 2), 5, max(4, ry - 1)),
        (rx - 1, 1 - (seed % 2), 5, max(4, ry - 1)),
        (-3 + (seed % 3), -ry + 1, max(5, rx - 1), 4),
        (2 - (seed % 2), ry - 1, max(5, rx - 1), 4),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 7) % 3) - 1 if idx >= 2 else 0
        jy = ((seed + idx * 5) % 3) - 1 if idx >= 4 else 0
        wb, hb = max(4, bw), max(3, bh)
        bx, by = cx + ox + jx - wb // 2, cy + oy + jy - hb // 2
        for dy in range(hb):
            for dx in range(wb):
                if (dy in (0, hb - 1)) and (dx in (0, wb - 1)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < c.w - 1 and 1 <= py < c.h - 1:
                    pts.add((px, py))

    for (px, py) in pts:
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] not in ("oak_bark", "red_cedar", "slate_stone"):
                c.P(px, py - 1, g[0], max(1, g[1] - 1))

    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.19
        sc = -0.56 * nx - 0.80 * ny + shelf
        t = (hi if sun_crown else hi - 1) if sc > 0.52 else (hi - 1) if sc > 0.16 else max(2, hi - 2) if sc > -0.18 else max(1, hi - 3) if sc > -0.54 else max(1, hi - 4)
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 19, scale=3, amt=0.26)
        tone = max(1, min(hi, ct))
        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts
        if lower_skirt and is_bot and ny > 0.25:
            tone = 0 if ny > 0.52 else min(tone, 1)
        elif is_rt and nx > 0.46 and ny > 0.04:
            tone = 0 if (lower_skirt and ny > 0.32) else min(tone, 1)
        elif is_bot and ny > 0.40:
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.22) else 2)
        elif (is_top or is_lf) and nx <= 0.26 and ny <= 0.26:
            tone = max(tone, (hi - 1) if sun_crown else max(2, hi - 2))
        c.P(px, py, mat, tone)

    tufts = [
        (-rx // 2, -ry // 2, 5, 3, min(hi, hi + tone_shift)),
        (0, -ry // 2 - 1, 5, 3, min(hi, hi + tone_shift)),
        (-rx // 2 - 2, -1, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (1, -2, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (-3, 2, 5, 3, max(2, min(hi - 1, hi - 2 + tone_shift))),
        (rx // 2 - 2, 1, 5, 3, max(1, min(hi - 2, hi - 3 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, mat, tt, notch=(1 + (idx % 3)))
            if 2 <= tt <= hi - 1 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                pad(c, cx + ox + 1, cy + oy + 3, 3, 2, mat, max(1, tt - 2), notch=0)


def cast_overlap_crevice(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Darken background materials inside a 3/4 overlap pocket."""
    for py in range(max(0, cy - ry), min(c.h, cy + ry + 1)):
        for px in range(max(0, cx - rx), min(c.w, cx + rx + 1)):
            d = ((px - cx) / max(1.0, float(rx))) ** 2 + ((py - cy) / max(1.0, float(ry))) ** 2
            if d <= 1.0 and (g := c.get(px, py)) is not None:
                c.P(px, py, g[0], 0 if d < 0.58 else min(g[1], 1))


def draw_slate_boulder(
    c: MaterialCanvas, x: int, y: int, w: int, h: int, *, top_ratio: float = 0.42, moss: bool = True, seed: int = 0
) -> None:
    """Sculpt a multi-faceted 3/4 woodland slate boulder (35-45% sunlit top plane + beveled front cliffs)."""
    t1, t2 = max(4, int(round(h * top_ratio))), max(5, int(round(h * (top_ratio + 0.07))))
    mid_x = x + (w * 5) // 9
    c.poly(
        [
            (x + 4, y + 1), (mid_x, y), (x + w - 4, y + 2), (x + w - 1, y + 6),
            (x + w - 1, y + h - 3), (x + w - 4, y + h - 1), (x + 3, y + h - 1), (x, y + h - 4), (x + 1, y + 5),
        ],
        lambda px, py: ("slate_stone", (2 if px < mid_x else 1) + (1 if ((px + seed) // 4 + py // 3) % 4 == 0 and px < mid_x - 2 else 0)),
    )
    c.poly(
        [
            (x + 4, y + 1), (mid_x, y), (x + w - 4, y + 2), (x + w - 2, y + t1),
            (mid_x + 1, y + t2), (x + 3, y + t1 + 1), (x + 1, y + 5),
        ],
        lambda px, py: ("slate_stone", (5 if (px - x) + (py - y) < (w // 2 + 4) else 4) - (1 if ((px + seed) // 3 + py // 3) % 5 == 0 else 0)),
    )
    ls, rs = max(3, mid_x - x - 3), max(3, x + w - mid_x - 3)
    c.HL(x + 3, y + t1 + 1, ls, "slate_stone", 5)
    c.HL(mid_x, y + t2, rs, "slate_stone", 4)
    c.HL(x + 3, y + t1 + 2, ls, "slate_stone", 1)
    c.HL(mid_x, y + t2 + 1, rs, "slate_stone", 0)
    if h >= 12:
        pad(c, x + 2, y + t1 + 3, max(4, ls - 1), max(3, h - t1 - 6), "slate_stone", 3, notch=5)
        c.HL(x + 3, y + t1 + 3, max(3, ls // 2), "slate_stone", 4)
    c.line(mid_x - 1, y + t2, mid_x - 2, y + h - 2, "slate_stone", 0)
    pad(c, x + w - 5, y + t1 + 2, 4, max(3, h - t1 - 3), "slate_stone", 0, notch=2)
    c.HL(x + 3, y + h - 1, max(3, w - 6), "slate_stone", 0)
    if moss:
        mw = max(5, (w * 2) // 5)
        pad(c, x + 2, y + 1, mw, 4, "moss_olive", 3, notch=5)
        pad(c, x + 3, y, max(4, mw - 2), 3, "moss_olive", 4, notch=3)
        c.R(x + 4, y + 1, 3, 2, "moss_olive", 5)


def draw_flat_leaf_pad(c: MaterialCanvas, x: int, y: int, w: int, mat: str, hi_t: int) -> None:
    """Paint a flat 2:1 foreshortened fallen leaf mat (sunlit flat plane + 1px dark front rim)."""
    c.HL(x + 1, y, max(2, w - 2), mat, hi_t)
    c.HL(x, y + 1, w, mat, max(1, hi_t - 1))
    c.HL(x + 1, y + 2, max(2, w - 2), mat, max(0, hi_t - 3))


def polish_canvas(c: MaterialCanvas, *, portal_box: tuple[int, int, int, int]) -> None:
    """Close accidental 1px interior pinholes (outside portal) and remove 1px isolated speckles."""
    px0, py0, px1, py1 = portal_box
    for _ in range(2):
        fills = []
        for y in range(1, c.h - 4):
            for x in range(1, c.w - 1):
                if (px0 <= x <= px1 and py0 <= y <= py1) or c.on(x, y):
                    continue
                valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                if len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            c.P(x, y, mat, t)

    for _ in range(2):
        updates = []
        for y in range(c.h):
            for x in range(c.w):
                if (cur := c.get(x, y)) is None:
                    continue
                valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                if not valid:
                    updates.append((x, y, "", -1))
                    continue
                nbs = [g for ox in (-1, 0, 1) for oy in (-1, 0, 1) if (ox or oy) and (g := c.get(x + ox, y + oy)) is not None]
                if not any(g == cur for g in nbs) and len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, None if t < 0 else mat, max(0, t))


def build_arch_autumn_maple(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-arch-autumn-maple (96x80, 6x5): Walkable 3/4 scarlet maple & golden ginkgo overhead archway."""
    c = MaterialCanvas(96, 80, ramps)

    # 1. Y-Depth Staggered Pillar Ground Bases (Left maple closer y=69..77; Right ginkgo deeper y=65..75)
    pad(c, 7, 73, 23, 4, "moss_olive", 1, notch=15)
    pad(c, 9, 71, 19, 4, "moss_olive", 2, notch=15)
    draw_slate_boulder(c, 6, 67, 11, 9, moss=True, seed=5)

    pad(c, 66, 69, 23, 5, "moss_olive", 1, notch=15)
    pad(c, 68, 67, 19, 5, "moss_olive", 2, notch=15)
    pad(c, 70, 66, 12, 3, "moss_olive", 3, notch=3)

    # 2. Shaded Concave Under-Arch Vault Foliage Lobes (high enough to keep walkable portal organic & uncut!)
    keyaki_lobe(c, 26, 30, 10, 6, mat="maple_crimson", seed=11, tone_shift=-2, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 47, 23, 12, 6, mat="autumn_amber", seed=17, tone_shift=-2, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 68, 28, 10, 6, mat="ginkgo_gold", seed=23, tone_shift=-2, sun_crown=False, lower_skirt=True)

    # 3. Right Golden Ginkgo Trunk & Upper Crown Lobes (staggered deeper at x=76, y=71)
    draw_cyl_limb(
        c, [(76, 71, 4.8), (77, 60, 4.3), (76, 48, 3.9), (71, 37, 3.3), (61, 29, 2.7)], mat="oak_bark", seed=31
    )
    draw_cyl_limb(c, [(76, 46, 2.8), (83, 37, 2.3), (87, 29, 1.8)], mat="oak_bark", lit_bias=-1, seed=33)
    draw_cyl_limb(c, [(73, 68, 2.9), (67, 72, 2.2), (64, 73, 1.6)], mat="oak_bark", seed=35)
    draw_cyl_limb(c, [(78, 69, 2.8), (85, 73, 2.2), (89, 74, 1.6)], mat="oak_bark", lit_bias=-1, seed=37)
    draw_slate_boulder(c, 78, 66, 12, 9, moss=True, seed=41)

    keyaki_lobe(c, 83, 34, 10, 7, mat="ginkgo_gold", seed=61, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 73, 27, 10, 6, mat="ginkgo_gold", seed=67, lower_skirt=True)
    keyaki_lobe(c, 84, 23, 10, 7, mat="ginkgo_gold", seed=71, lower_skirt=False)
    keyaki_lobe(c, 61, 19, 11, 6, mat="autumn_amber", seed=73, lower_skirt=True)
    keyaki_lobe(c, 73, 15, 12, 7, mat="ginkgo_gold", seed=79, lower_skirt=False)
    keyaki_lobe(c, 58, 11, 11, 6, mat="ginkgo_gold", seed=83, lower_skirt=False)

    # 4. Left Scarlet Maple Trunk (staggered forward at x=19, y=75) & Visibly Interlocking Overhead Arch Boughs
    draw_cyl_limb(
        c, [(19, 75, 5.0), (18, 63, 4.5), (19, 50, 4.0), (25, 38, 3.4), (35, 30, 2.8)], mat="red_cedar", seed=43
    )
    draw_cyl_limb(c, [(19, 49, 3.0), (12, 39, 2.5), (8, 30, 1.9)], mat="red_cedar", seed=47)
    draw_cyl_limb(c, [(17, 71, 3.0), (12, 76, 2.3), (8, 77, 1.6)], mat="red_cedar", seed=53)
    draw_cyl_limb(c, [(21, 72, 3.1), (26, 76, 2.3), (30, 77, 1.6)], mat="red_cedar", lit_bias=-1, seed=57)

    # Interlocking overhead arch boughs visibly weaving across the tunnel vault (y=25..36)
    draw_cyl_limb(c, [(70, 38, 2.8), (60, 31, 2.4), (48, 27, 2.1), (37, 29, 1.8)], mat="oak_bark", lit_bias=-1, seed=58)
    draw_cyl_limb(c, [(25, 38, 3.0), (35, 31, 2.5), (47, 26, 2.2), (59, 28, 1.8)], mat="red_cedar", seed=59)

    c.R(19, 57, 2, 4, "red_cedar", 1)
    c.R(76, 55, 2, 4, "oak_bark", 0)
    pad(c, 14, 72, 6, 3, "moss_olive", 4, notch=3)
    c.R(15, 72, 3, 2, "moss_olive", 5)
    pad(c, 71, 69, 6, 3, "moss_olive", 4, notch=3)

    # Flat 2:1 foreshortened fallen crimson & golden ginkgo leaf pads around pillar bases
    draw_flat_leaf_pad(c, 23, 75, 6, "maple_crimson", 5)
    draw_flat_leaf_pad(c, 11, 76, 5, "autumn_amber", 4)
    draw_flat_leaf_pad(c, 64, 72, 6, "ginkgo_gold", 5)
    draw_flat_leaf_pad(c, 72, 73, 5, "maple_crimson", 5)

    # 5. Foreground Scarlet Maple & Fiery Amber Upper Arch Canopy (leaving under-arch crossing boughs visible!)
    cast_overlap_crevice(c, 51, 16, 9, 8)
    keyaki_lobe(c, 12, 36, 9, 7, mat="maple_crimson", seed=89, lower_skirt=True)
    keyaki_lobe(c, 21, 28, 9, 6, mat="maple_crimson", seed=97, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 11, 24, 10, 7, mat="maple_crimson", seed=101, lower_skirt=False)
    keyaki_lobe(c, 46, 18, 11, 5, mat="autumn_amber", seed=103, lower_skirt=True)
    keyaki_lobe(c, 33, 19, 11, 6, mat="maple_crimson", seed=107, lower_skirt=True)
    keyaki_lobe(c, 21, 15, 12, 7, mat="maple_crimson", seed=109, lower_skirt=False)
    keyaki_lobe(c, 46, 11, 12, 6, mat="autumn_amber", seed=113, lower_skirt=False)
    keyaki_lobe(c, 34, 9, 12, 6, mat="maple_crimson", seed=127, lower_skirt=False)

    # Crisp interlocking leaf tufts + sunlit upper-left crown highlights (zero dark outline on top-left!)
    for tx, ty, tw, th, mat, tt in (
        (51, 15, 6, 3, "maple_crimson", 5),
        (55, 18, 5, 3, "autumn_amber", 4),
        (40, 22, 5, 3, "maple_crimson", 3),
        (52, 22, 5, 3, "ginkgo_gold", 3),
        (28, 3, 6, 3, "maple_crimson", 6),
        (36, 4, 6, 3, "maple_crimson", 6),
        (15, 9, 6, 3, "maple_crimson", 6),
        (6, 18, 5, 3, "maple_crimson", 6),
        (44, 5, 6, 3, "autumn_amber", 5),
        (55, 5, 6, 3, "ginkgo_gold", 5),
        (68, 9, 6, 3, "ginkgo_gold", 5),
    ):
        pad(c, tx, ty, tw, th, mat, tt, notch=3)

    polish_canvas(c, portal_box=(29, 30, 66, 79))
    c.foot_shadow(6, 77, 25, h=2, mat="maple_crimson", t=0)
    c.foot_shadow(64, 74, 26, h=2, mat="oak_bark", t=0)
    return c


def build_arch_root_cavern(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-arch-root-cavern (80x64, 5x4): Walkable 3/4 natural tunnel of colossal arched roots & mossy boulders."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Recessed 3/4 Inner Tunnel Wall & Vault Soffit (organic stepped rock edges, zero straight razor wall!)
    for step_y, w_l, w_r in ((23, 8, 8), (30, 6, 6), (38, 7, 5), (46, 6, 6)):
        pad(c, 22, step_y, w_l, 9, "slate_stone", 1 if step_y < 42 else 0, notch=10)
        pad(c, 25, step_y, max(3, w_l - 3), 9, "slate_stone", 0, notch=10)
        pad(c, 51, step_y - 1, w_r, 9, "slate_stone", 0, notch=5)
    draw_cyl_limb(c, [(26, 31, 2.3), (34, 23, 2.2), (46, 22, 2.2), (53, 29, 2.3)], mat="oak_bark", lit_bias=-2, seed=7)

    # 2. Flanking Y-Staggered Mossy Slate Boulders with Broad 35-45% Sunlit 3/4 Top Planes
    draw_slate_boulder(c, 53, 17, 24, 23, top_ratio=0.44, moss=True, seed=11)
    cast_overlap_crevice(c, 65, 39, 12, 5)
    draw_slate_boulder(c, 55, 38, 22, 20, top_ratio=0.42, moss=True, seed=17)

    draw_slate_boulder(c, 3, 19, 23, 23, top_ratio=0.44, moss=True, seed=23)
    cast_overlap_crevice(c, 14, 40, 12, 5)
    draw_slate_boulder(c, 2, 39, 23, 21, top_ratio=0.44, moss=True, seed=29)

    # Central 3/4 slate lintel slab crowning the tunnel brow (clear sunlit horizontal top slab!)
    draw_slate_boulder(c, 24, 11, 32, 12, top_ratio=0.48, moss=False, seed=31)

    # 3. Colossal Overarching 3/4 Tree Roots Gripping Around the Slate Boulders (leaving boulder top planes visible!)
    pad(c, 20, 4, 27, 7, "oak_bark", 2, notch=15)
    pad(c, 22, 3, 23, 5, "moss_olive", 3, notch=15)
    pad(c, 24, 3, 14, 3, "moss_olive", 4, notch=3)

    # Main colossal root arch spanning high over the tunnel mouth and anchoring both boulder piers
    draw_cyl_limb(
        c,
        [(14, 59, 2.3), (16, 46, 2.9), (20, 30, 3.4), (27, 20, 3.8), (40, 17, 3.8), (52, 20, 3.5), (58, 33, 2.9), (57, 57, 2.1)],
        mat="oak_bark",
        seed=41,
    )
    # Upper braided root sweeping from crown over right boulder cleft (exposing right boulder's 3/4 top slabs!)
    draw_cyl_limb(
        c, [(19, 9, 3.6), (31, 12, 3.5), (45, 13, 3.3), (57, 17, 2.8), (67, 28, 2.4), (69, 45, 2.1), (70, 57, 1.7)],
        mat="oak_bark",
        seed=47,
    )
    # Left outer root talon & warm cedar inner root tendril
    draw_cyl_limb(c, [(21, 9, 3.1), (13, 17, 2.7), (7, 31, 2.3), (6, 59, 1.7)], mat="oak_bark", seed=53)
    draw_cyl_limb(c, [(19, 33, 2.2), (23, 46, 2.0), (24, 59, 1.6)], mat="red_cedar", lit_bias=-1, seed=59)

    # 4. Stepped Keyaki Woodland Moss/Fern Crown & Root-Nook Forest Toadstools
    keyaki_lobe(c, 19, 8, 10, 5, mat="oak_foliage", seed=71, lower_skirt=False)
    keyaki_lobe(c, 33, 7, 11, 5, mat="lush_green", seed=77, lower_skirt=False)
    keyaki_lobe(c, 49, 9, 9, 5, mat="moss_olive", seed=83, lower_skirt=False)
    for tx, ty, tw, th, mat, tt in (
        (14, 4, 6, 3, "lush_green", 6),
        (26, 2, 6, 3, "lush_green", 6),
        (35, 3, 5, 3, "moss_olive", 5),
        (7, 18, 6, 3, "moss_olive", 5),
        (60, 16, 6, 3, "moss_olive", 5),
        (61, 37, 6, 3, "moss_olive", 4),
    ):
        pad(c, tx, ty, tw, th, mat, tt, notch=3)

    # Chunky 3/4 mushroom duo nestled in the left root-boulder nook
    pad(c, 16, 54, 6, 3, "fungi_berry", 4, notch=3)
    c.HL(17, 54, 3, "fungi_berry", 5)
    c.HL(16, 56, 6, "fungi_berry", 2)
    c.R(18, 57, 2, 3, "fungi_berry", 5)
    pad(c, 21, 57, 4, 2, "fungi_berry", 3, notch=3)
    c.P(22, 57, "fungi_berry", 4)
    c.R(22, 59, 2, 2, "fungi_berry", 5)

    # Organic hanging moss tuft & root knee on upper cavern brow (walkable opening 27px wide x 39px tall)
    pad(c, 31, 22, 4, 3, "moss_olive", 2, notch=8)
    c.HL(31, 22, 2, "moss_olive", 4)

    polish_canvas(c, portal_box=(27, 24, 52, 63))
    c.foot_shadow(2, 60, 24, h=2, mat="slate_stone", t=0)
    c.foot_shadow(54, 58, 23, h=2, mat="slate_stone", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in (
        ("bd-eco-arch-autumn-maple", build_arch_autumn_maple),
        ("bd-eco-arch-root-cavern", build_arch_root_cavern),
    ):
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
