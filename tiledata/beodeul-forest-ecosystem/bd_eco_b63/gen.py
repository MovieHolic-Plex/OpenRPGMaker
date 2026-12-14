#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b63 (2 sprites).

Generates ONLY these 2 target PNGs into bd_eco_b63/pieces/<id>.png:
  - bd-eco-elder-apiary-oak.png    (80x80, 5x5 tiles, 버들 황금 벌집 군락 당산목)
  - bd-eco-water-cliff-cascade.png (48x64, 3x4 tiles, 버들 2단 이끼암벽 작은폭포)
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
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b63/pieces")


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-8px corner-notched stepped pixel cluster (zero smooth radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def draw_oak_limb(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    lit_bias: int = 0,
    seed: int = 0,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, spreading limb, or root buttress."""
    max_t = c.ramp_len(mat) - 1
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + 1):
            u = s / float(steps)
            cx = x0 + (x1 - x0) * u
            cy = y0 + (y1 - y0) * u
            rad = r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.65)), int(math.ceil(cy + rad * 0.65))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(1.0, rad)) ** 2 + ((py - cy) / max(0.8, rad * 0.7)) ** 2 > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py + seed) // 4 + px // 2) % 3
                    if rel < 0.26:
                        tone = max_t + lit_bias
                    elif rel < 0.56:
                        tone = (max_t if (plate == 0 and rel < 0.42) else max_t - 1) + lit_bias
                    elif rel < 0.80:
                        tone = (max_t - 3 if (rad >= 3.8 and plate == 2 and 0.58 < rel < 0.72) else max_t - 2) + min(0, lit_bias)
                    else:
                        tone = 0 if rel > 0.88 else 1 + min(0, lit_bias)
                    c.P(px, py, mat, max(0, min(max_t, tone)))


def keyaki_oak_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    seed: int,
    tone_shift: int = 0,
    sun_crown: bool = True,
    lower_skirt: bool = False,
) -> None:
    """Sculpt a 3D multi-tuft Keyaki/Oak foliage lobe with jagged 2-5px leaf shelves & open sun crowns."""
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-1, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2, -ry // 2 + 1, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, -1 + (seed % 2), 6, max(4, ry - 1)),
        (rx - 1, 1 - (seed % 2), 6, max(4, ry - 1)),
        (-3 + (seed % 3), -ry + 1, max(5, rx - 1), 4),
        (2 - (seed % 2), ry - 1, max(5, rx - 1), 4),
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
                if 2 <= px < c.w - 2 and 2 <= py < c.h - 2:
                    pts.add((px, py))

    # Scalloped 1-step inter-lobe shadow pocket cast onto background foliage
    for (px, py) in pts:
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] in ("oak_foliage", "lush_green"):
                c.P(px, py - 1, g[0], max(1, g[1] - 1))

    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        score = -0.56 * nx - 0.80 * ny + shelf
        t = (5 if sun_crown else 4) if score > 0.52 else 4 if score > 0.14 else 3 if score > -0.24 else 2 if score > -0.60 else 1
        _, ct = tex_cluster(px, py, "oak_foliage", t + tone_shift, s=seed + 19, scale=3, amt=0.26)
        tone = max(1, min(5, ct))

        is_bot = (px, py + 1) not in pts
        is_rt = (px + 1, py) not in pts
        is_top = (px, py - 1) not in pts
        is_lf = (px - 1, py) not in pts
        if lower_skirt and is_bot and ny > 0.28:
            tone = 0 if ny > 0.54 else min(tone, 1)
        elif is_rt and nx > 0.46 and ny > 0.04:
            tone = 0 if (lower_skirt and ny > 0.32) else min(tone, 1)
        elif is_bot and ny > 0.42:
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.25) else 2)
        elif (is_top or is_lf) and nx <= 0.24 and ny <= 0.24:
            tone = max(tone, 4 if sun_crown else 3)
        c.P(px, py, "oak_foliage", tone)

    tufts = [
        (-rx // 2, -ry // 2, 6, 3, min(5, 5 + tone_shift)),
        (0, -ry // 2 - 1, 6, 3, min(5, 5 + tone_shift)),
        (-rx // 2 - 2, -1, 6, 3, max(3, min(5, 4 + tone_shift))),
        (1, -2, 6, 3, max(3, min(5, 4 + tone_shift))),
        (-3, 2, 5, 3, max(2, min(4, 3 + tone_shift))),
        (rx // 2 - 2, 1, 5, 3, max(1, min(3, 2 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, "oak_foliage", tt, notch=(1 + (idx % 3)))
            if 3 <= tt <= 4 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                pad(c, cx + ox + 1, cy + oy + 3, 4, 2, "oak_foliage", max(1, tt - 2), notch=0)


def draw_tiered_honeycomb(
    c: MaterialCanvas,
    cx: int,
    y_top: int,
    tiers: Sequence[tuple[int, int]],
    *,
    lit_boost: int = 0,
) -> None:
    """Sculpt a chunky 3/4 tiered wild golden honeycomb bell hung from an oak bough."""
    # Woody propolis collar gripping the oak bough
    w0 = max(4, tiers[0][0] - 2)
    c.R(cx - w0 // 2, y_top - 1, w0, 2, "oak_bark", 1)
    c.HL(cx - w0 // 2, y_top - 1, max(2, w0 // 2), "oak_bark", 3)

    cur_y = y_top + 1
    for t_idx, (tw, th) in enumerate(tiers):
        x0 = cx - tw // 2
        for dy in range(th):
            py = cur_y + dy
            is_crease = (dy == th - 1 and t_idx < len(tiers) - 1)
            for dx in range(tw):
                px = x0 + dx
                # Trim outer bottom corners of wide lower tiers for tapered organic comb silhouette
                if t_idx >= len(tiers) - 2 and dy == th - 1 and tw >= 6 and dx in (0, tw - 1):
                    continue
                rel = dx / max(1.0, float(tw - 1))
                if is_crease:
                    # Warm amber 3/4 horizontal tier step shadow
                    mat = "autumn_amber" if rel < 0.72 else "ginkgo_gold"
                    tone = (3 if rel < 0.30 else 2) if mat == "autumn_amber" else 1
                else:
                    mat = "ginkgo_gold"
                    if rel < 0.24:
                        tone = min(5, (5 if (dy == 0 and t_idx <= 2) else 4) + lit_boost)
                    elif rel < 0.56:
                        tone = min(5, (4 if dy == 0 else 3) + lit_boost)
                    elif rel < 0.80:
                        tone = 2
                    else:
                        tone = 1
                c.P(px, py, mat, max(0, tone))

        # Chunky 2x2 warm amber comb cell pockets on thicker middle tiers (zero 1px noise!)
        if tw >= 9 and th >= 3:
            c.R(x0 + 3, cur_y + 1, 2, 2, "autumn_amber", 3)
            if tw >= 11:
                c.R(x0 + 7, cur_y + 1, 2, 2, "autumn_amber", 2)
        cur_y += th

    # Glistening 2x2 golden honey drop at bottom tip
    c.R(cx - 1, cur_y, 2, 2, "autumn_amber", 4)
    c.P(cx - 1, cur_y, "ginkgo_gold", 5)


def draw_upright_log_hive(c: MaterialCanvas, x: int, y: int) -> None:
    """Sculpt a 3/4 upright mossy hollow-log beehive (x..x+13, y..y+15) with 40% visible slab lid."""
    # 1. Cylindrical carved hollow-log stave body (x+1..x+12, y+5..y+14)
    for dy in range(10):
        py = y + 5 + dy
        inset = 1 if dy == 9 else 0
        for dx in range(1 + inset, 13 - inset):
            px = x + dx
            rel = (dx - 1) / 11.0
            stave = (dx // 3) % 2
            if dy == 0:
                # 1px dark eaves overhang shadow directly under wooden slab cap
                c.P(px, py, "oak_bark", 1 if rel < 0.45 else 0)
            else:
                t = 4 if rel < 0.22 else (3 if (rel < 0.52 and stave == 0) else 2) if rel < 0.65 else 1 if rel < 0.84 else 0
                if dy == 9 and rel >= 0.45:
                    t = 0
                c.P(px, py, "oak_bark", t)

    # 2. Broad 3/4 cedar slab cap (6px tall top plane y..y+5 = 40% top surface!)
    cap_spans = [(3, 10), (1, 12), (0, 13), (0, 13), (1, 12), (2, 11)]
    for dy, (lx, rx) in enumerate(cap_spans):
        py = y + dy
        for dx in range(lx, rx + 1):
            rel = (dx - lx) / max(1.0, float(rx - lx))
            if dy == 5:
                # Chunky front wooden slab thickness bevel
                t = 4 if rel < 0.36 else 3 if rel < 0.72 else 1
            else:
                t = 6 if (rel < 0.34 and dy <= 2) else 5 if rel < 0.62 else 4 if rel < 0.84 else 2
            c.P(x + dx, py, "red_cedar", t)

    # Lush 3D moss cushion crowning upper-left of the hive's slab roof
    pad(c, x + 1, y, 7, 4, "moss_olive", 3, notch=5)
    pad(c, x + 2, y, 5, 3, "moss_olive", 4, notch=3)
    c.R(x + 2, y + 1, 3, 2, "moss_olive", 5)

    # 3. Arched dark bee flight portal + 3/4 projecting golden landing board
    c.R(x + 5, y + 9, 3, 3, "red_cedar", 0)
    c.HL(x + 4, y + 12, 5, "ginkgo_gold", 4)
    c.HL(x + 4, y + 13, 5, "autumn_amber", 2)
    c.R(x + 5, y + 11, 2, 1, "ginkgo_gold", 5)


def draw_horizontal_log_hive(c: MaterialCanvas, x: int, y: int) -> None:
    """Sculpt a 3/4 horizontal hollow-log beehive (장통벌통, x..x+18, y..y+12) showing hollow comb end."""
    # 1. Broad sunlit 3/4 cylindrical log top deck (y..y+5 = 45% visible top plane) + shaded front belly (y+6..y+11)
    for dy in range(12):
        py = y + dy
        lx = 3 if dy in (0, 11) else 2 if dy in (1, 10) else 1
        rx = 16 if dy in (0, 11) else 17 if dy in (1, 10) else 18
        for dx in range(lx, rx + 1):
            rel_x = (dx - lx) / max(1.0, float(rx - lx))
            grain = ((dx + dy // 2) // 4) % 2
            if dy <= 1:
                t = 4 if rel_x < 0.65 else 3
            elif dy <= 4:
                t = 4 if (rel_x < 0.45 and grain == 0) else 3 if rel_x < 0.82 else 2
            elif dy <= 7:
                t = 2 if rel_x < 0.68 else 1
            elif dy <= 9:
                t = 1 if rel_x < 0.55 else 0
            else:
                t = 0
            c.P(x + dx, py, "oak_bark", t)

    # 2. Foreshortened 3/4 left-front cut circular log end-face (x..x+6, y+2..y+10)
    end_spans = [(2, 4), (1, 5), (0, 6), (0, 6), (0, 6), (0, 6), (1, 5), (2, 4)]
    for dy, (lx, rx) in enumerate(end_spans):
        py = y + 2 + dy
        for dx in range(lx, rx + 1):
            is_rim = (dy in (0, 7)) or (dx in (lx, rx))
            if is_rim:
                c.P(x + dx, py, "birch_cream", 5 if (dx <= 3 and dy <= 3) else 3 if dy <= 5 else 1)
            else:
                c.P(x + dx, py, "red_cedar", 0)
    # Glowing golden wild comb shelves inside the hollow log mouth + landing lip
    c.R(x + 2, y + 4, 3, 2, "ginkgo_gold", 4)
    c.P(x + 2, y + 4, "ginkgo_gold", 5)
    c.HL(x + 2, y + 6, 3, "autumn_amber", 3)
    c.HL(x + 1, y + 9, 4, "red_cedar", 4)

    # 3. Thick mossy blanket draping the horizontal log hive's 3/4 top plane
    pad(c, x + 6, y, 10, 5, "moss_olive", 2, notch=15)
    pad(c, x + 7, y, 8, 4, "moss_olive", 4, notch=5)
    c.R(x + 8, y + 1, 4, 2, "moss_olive", 5)


def polish_canvas(c: MaterialCanvas, pinhole_max_y: int) -> None:
    """Close accidental 1px interior pinholes and absorb any isolated 1px single-tone speckles."""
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
        updates: list[tuple[int, int, str, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                cur = c.get(x, y)
                if cur is None:
                    continue
                valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                if not valid:
                    updates.append((x, y, "", -1))
                    continue
                nbs = [
                    g for ox in (-1, 0, 1) for oy in (-1, 0, 1)
                    if (ox or oy) and (g := c.get(x + ox, y + oy)) is not None
                ]
                if not any(g == cur for g in nbs) and len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, None if t < 0 else mat, max(0, t))


def build_elder_apiary_oak(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-elder-apiary-oak (80x80, 5x5): Ancient 3/4 spreading oak + 3 golden combs + 2 log hives."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Grounded 3/4 Mossy Root Mound (sunlit horizontal moss shelf y=65..70 + shaded front skirt y=71..75)
    pad(c, 9, 69, 62, 6, "oak_foliage", 1, notch=15)
    pad(c, 11, 66, 58, 6, "moss_olive", 2, notch=15)
    pad(c, 15, 65, 48, 5, "moss_olive", 3, notch=15)
    pad(c, 24, 65, 16, 3, "moss_olive", 4, notch=3)
    c.R(27, 65, 6, 2, "moss_olive", 5)
    pad(c, 43, 66, 12, 3, "moss_olive", 4, notch=3)
    pad(c, 12, 73, 56, 2, "oak_foliage", 0, notch=12)

    # 2. Deep Shaded Interior Back-Canopy Belly behind the spreading limbs
    keyaki_oak_lobe(c, 27, 29, 13, 8, seed=7, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_oak_lobe(c, 51, 30, 13, 8, seed=11, tone_shift=-1, sun_crown=False, lower_skirt=True)

    # 3. Massive Ancient Gnarled 3/4 Oak Trunk, Splayed Root Buttresses & Wide Spreading Boughs
    draw_oak_limb(c, [(43, 65, 3.8), (50, 70, 2.8), (56, 73, 1.9)], lit_bias=-1, seed=13)
    draw_oak_limb(c, [(39, 69, 6.4), (39, 58, 5.6), (39, 46, 5.1)], seed=17)
    draw_oak_limb(c, [(35, 65, 3.9), (28, 70, 2.9), (22, 73, 2.0)], seed=19)
    draw_oak_limb(c, [(38, 67, 3.3), (35, 73, 2.5), (33, 75, 1.7)], seed=23)
    draw_oak_limb(c, [(41, 67, 3.2), (45, 73, 2.4), (47, 75, 1.7)], lit_bias=-1, seed=29)

    # Wide left & right apiary boughs + central crown limbs
    draw_oak_limb(c, [(36, 46, 4.1), (26, 40, 3.3), (15, 37, 2.6)], seed=31)
    draw_oak_limb(c, [(27, 40, 2.6), (21, 33, 2.1)], seed=33)
    draw_oak_limb(c, [(38, 44, 3.8), (32, 34, 3.0), (28, 25, 2.3)], seed=37)
    draw_oak_limb(c, [(41, 44, 3.7), (47, 34, 2.9), (51, 25, 2.2)], lit_bias=-1, seed=41)
    draw_oak_limb(c, [(43, 46, 3.9), (54, 41, 3.2), (64, 39, 2.5)], lit_bias=-1, seed=43)

    # Ancient tree trunk hollow with warm inner golden honeycomb glimpse
    c.R(37, 53, 4, 6, "oak_bark", 0)
    c.VL(36, 53, 5, "oak_bark", 4)
    c.R(38, 54, 2, 2, "ginkgo_gold", 4)
    c.R(37, 45, 5, 3, "oak_bark", 0)

    # 4. Spreading Multi-Lobed 3/4 Ancient Oak Canopy (9 jagged stepped Keyaki leaf-tuft lobes)
    keyaki_oak_lobe(c, 14, 29, 10, 6, seed=47, lower_skirt=True)
    keyaki_oak_lobe(c, 65, 31, 10, 6, seed=53, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_oak_lobe(c, 40, 29, 13, 7, seed=59, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_oak_lobe(c, 15, 20, 11, 7, seed=61, lower_skirt=False)
    keyaki_oak_lobe(c, 63, 21, 11, 7, seed=67, tone_shift=-1, sun_crown=False, lower_skirt=False)
    keyaki_oak_lobe(c, 27, 19, 12, 8, seed=71, lower_skirt=False)
    keyaki_oak_lobe(c, 51, 20, 12, 8, seed=73, lower_skirt=False)
    keyaki_oak_lobe(c, 47, 12, 12, 7, seed=79, lower_skirt=False)
    keyaki_oak_lobe(c, 32, 11, 13, 7, seed=83, lower_skirt=False)
    keyaki_oak_lobe(c, 39, 18, 12, 7, seed=89, lower_skirt=False)

    # Peek-through oak bough accents + warm sun-kissed lush_green crown tufts (open top-left sky contour!)
    for bx, by in ((23, 25), (39, 24), (54, 26)):
        c.R(bx, by, 3, 2, "oak_bark", 2)
        c.P(bx + 2, by + 1, "oak_bark", 0)
    for tx, ty, tw, th, tone in (
        (25, 4, 6, 3, 6), (33, 4, 7, 3, 6), (19, 9, 6, 3, 5),
        (9, 15, 6, 3, 5), (30, 13, 6, 3, 5), (43, 7, 6, 3, 5),
    ):
        pad(c, tx, ty, tw, th, "lush_green", tone, notch=3)

    # 5. Three Staggered Tiered Golden Wild Honeycombs suspended from the spreading boughs
    draw_tiered_honeycomb(c, cx=17, y_top=38, tiers=[(8, 2), (12, 3), (12, 3), (10, 3), (6, 2)], lit_boost=1)
    draw_tiered_honeycomb(c, cx=29, y_top=35, tiers=[(6, 2), (10, 3), (10, 3), (6, 2)], lit_boost=0)
    draw_tiered_honeycomb(c, cx=59, y_top=40, tiers=[(8, 2), (11, 3), (11, 3), (9, 3), (5, 2)], lit_boost=0)

    # 6. Two Staggered 3/4 Mossy Hollow-Log Beehives + Woodland Root Fern Clumps
    draw_upright_log_hive(c, x=11, y=58)
    draw_horizontal_log_hive(c, x=49, y=61)
    # Chunky 2-4px woodland fern fronds framing the central root buttress
    pad(c, 26, 69, 6, 3, "lush_green", 4, notch=5)
    c.R(27, 69, 3, 2, "lush_green", 5)
    pad(c, 42, 70, 5, 3, "lush_green", 3, notch=6)

    polish_canvas(c, pinhole_max_y=72)
    c.foot_shadow(10, 74, 60, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(16, 75, 48, h=2, mat="oak_foliage", t=0)
    return c


def draw_cliff_shoulder(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    wall_h: int,
    *,
    lit_left: bool,
    seed: int,
) -> None:
    """Sculpt a faceted 3/4 mossy slate rock cliff shoulder (~40% visible top plane + fractured wall)."""
    # 1. Broad 3/4 sunlit horizontal slate top slab
    for dy in range(top_h):
        inset = 3 if dy == 0 else 1 if dy in (1, top_h - 1) else 0
        for dx in range(inset, w - inset):
            px, py = x + dx, y + dy
            rel_x = dx / max(1.0, float(w - 1))
            _, ct = tex_cluster(px, py, "slate_stone", 4 if lit_left else 3, s=seed, scale=3, amt=0.30)
            if dy == top_h - 1:
                t = (5 if rel_x < 0.48 else 4) if lit_left else (4 if rel_x < 0.55 else 3)
            elif rel_x < 0.42 and dy <= top_h - 2:
                t = 5 if lit_left else 4
            elif rel_x > 0.78:
                t = 3 if lit_left else 2
            else:
                t = max(3 if lit_left else 2, min(5, ct))
            c.P(px, py, "slate_stone", t)

    # 2. Faceted vertical slate cliff face with stepped rock planes & vertical fissure
    cleft_x = w // 2
    for dy in range(wall_h):
        inset = 1 if dy >= wall_h - 2 else 0
        for dx in range(inset, w - inset):
            px, py = x + dx, y + top_h + dy
            rel_x = dx / max(1.0, float(w - 1))
            if dx in (cleft_x, cleft_x + 1) and dy >= 1:
                t = 0
            elif dy == 0:
                t = 2 if (lit_left and rel_x < 0.45) else 1 if rel_x < 0.75 else 0
            elif rel_x < 0.38:
                t = (3 if dy < wall_h // 2 else 2) if lit_left else 2
            elif rel_x < 0.72:
                t = 2 if (lit_left and dy < wall_h - 3) else 1
            else:
                t = 1 if (lit_left and dy < 3) else 0
            if dy == wall_h - 1 and rel_x > 0.40:
                t = 0
            c.P(px, py, "slate_stone", t)


def draw_pool_boulder(c: MaterialCanvas, x: int, y: int, w: int, top_h: int, wall_h: int, *, mossy: bool, lit: bool) -> None:
    """Sculpt a grounded 3/4 waterside slate rim boulder (~45% sunlit top plane + dark wet front wall)."""
    for dy in range(top_h):
        in_x = 2 if dy == 0 else 1 if dy == top_h - 1 else 0
        for dx in range(in_x, w - in_x):
            rel = dx / max(1.0, float(w - 1))
            t = (5 if rel < 0.45 else 4 if rel < 0.78 else 3) if lit else (4 if rel < 0.48 else 3 if rel < 0.80 else 2)
            c.P(x + dx, y + dy, "slate_stone", t)
    for dy in range(wall_h):
        in_x = 1 if dy == wall_h - 1 else 0
        for dx in range(in_x, w - in_x):
            rel = dx / max(1.0, float(w - 1))
            t = 2 if (lit and rel < 0.34 and dy < wall_h - 1) else 1 if rel < 0.68 and dy < wall_h - 1 else 0
            c.P(x + dx, y + top_h + dy, "slate_stone", t)
    if mossy and w >= 7:
        pad(c, x + 1, y, max(4, w // 2), max(2, top_h - 1), "moss_olive", 4 if lit else 3, notch=3)
        if lit:
            c.R(x + 2, y, 2, 2, "moss_olive", 5)


def draw_waterfall_chute(c: MaterialCanvas, x0: int, y0: int, w: int, h: int, *, seed: int) -> None:
    """Sculpt a foaming cyan-blue vertical waterfall curtain from cohesive 2-4px vertical flow ribbons."""
    for dy in range(h):
        py = y0 + dy
        for dx in range(w):
            px = x0 + dx
            rel_x = dx / max(1.0, float(w - 1))
            band = ((dy + (dx // 2) * 3 + seed) // 4) % 3
            if dy <= 1:
                # Rolling spillway crest lip
                mat, t = ("spring_water", 6) if rel_x < 0.58 else ("glow_cyan", 4) if rel_x < 0.84 else ("spring_water", 4)
            elif rel_x < 0.28:
                mat, t = ("spring_water", 6) if band == 0 else ("glow_cyan", 5) if band == 1 else ("spring_water", 5)
            elif rel_x < 0.66:
                mat, t = ("glow_cyan", 4) if band == 0 else ("spring_water", 5) if band == 1 else ("glow_cyan", 3)
            else:
                mat, t = ("spring_water", 4) if band == 0 else ("glow_cyan", 3) if band == 1 else ("spring_water", 2)
            c.P(px, py, mat, t)


def build_water_cliff_cascade(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-cliff-cascade (48x64, 3x4): 3/4 two-tier mossy slate ledge + foaming cyan cascade + pool."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. TIER 1 (Upper Cliff Ledge Shoulders y=4..24 + Recessed 3/4 Headwater Spring Channel)
    draw_cliff_shoulder(c, x=5, y=4, w=15, top_h=8, wall_h=11, lit_left=True, seed=11)
    draw_cliff_shoulder(c, x=28, y=5, w=15, top_h=8, wall_h=11, lit_left=False, seed=23)
    # Recessed back stone rim + 7px deep 3/4 headwater spring surface (x=17..29, y=4..12)
    c.R(17, 4, 13, 3, "slate_stone", 2)
    c.HL(18, 4, 6, "slate_stone", 4)
    c.R(17, 12, 13, 13, "slate_stone", 0)  # wet dark cliff recess behind upper cascade
    for dy in range(6):
        py = 6 + dy
        for px in range(18, 29):
            t = 2 if dy == 0 else 3 if (dy <= 2 and px < 26) else 4 if dy <= 4 else 5
            mat = "glow_cyan" if (dy >= 3 and 20 <= px <= 25) else "spring_water"
            c.P(px, py, mat, min(c.ramp_len(mat) - 1, t))
    c.HL(20, 8, 5, "glow_cyan", 4)
    c.HL(19, 11, 6, "spring_water", 6)

    # Lush stepped moss cushions crowning upper slate ledges (open sunlit top-left!)
    pad(c, 6, 3, 10, 5, "moss_olive", 3, notch=5)
    pad(c, 7, 3, 7, 4, "moss_olive", 4, notch=3)
    c.R(8, 3, 4, 2, "moss_olive", 5)
    pad(c, 12, 6, 6, 3, "oak_foliage", 4, notch=3)
    pad(c, 31, 4, 10, 5, "oak_foliage", 2, notch=6)
    pad(c, 32, 4, 7, 3, "moss_olive", 3, notch=3)
    c.R(33, 4, 3, 2, "moss_olive", 4)

    # 2. UPPER CASCADE DROP #1 (x=19..27, y=12..26)
    draw_waterfall_chute(c, x0=19, y0=12, w=9, h=14, seed=7)

    # 3. TIER 2 (Middle Projecting 3/4 Slate Ledges y=21..44 + Intermediate Plunge Shelf Pool)
    draw_cliff_shoulder(c, x=3, y=21, w=16, top_h=9, wall_h=13, lit_left=True, seed=37)
    draw_cliff_shoulder(c, x=30, y=22, w=15, top_h=9, wall_h=13, lit_left=False, seed=49)
    c.R(16, 32, 16, 14, "slate_stone", 0)  # wet dark cliff recess behind lower cascade

    # Intermediate 3/4 horizontal plunge shelf pool (x=16..31, y=24..32, 8px deep!)
    for dy in range(8):
        py = 25 + dy
        lx = 17 if dy in (0, 7) else 16
        rx = 30 if dy in (0, 7) else 31
        for px in range(lx, rx + 1):
            mat = "glow_cyan" if (18 <= px <= 27 and dy >= 2) else "spring_water"
            t = 2 if px >= 29 else 4 if (px <= 24 and dy >= 3) else 3
            c.P(px, py, mat, t)
    # Chunky aerated plunge foam where Drop #1 hits Tier-2 shelf pool
    pad(c, 18, 24, 11, 4, "glow_cyan", 4, notch=15)
    pad(c, 19, 25, 8, 3, "spring_water", 6, notch=3)
    c.R(20, 28, 6, 2, "glow_cyan", 5)

    # Tier-2 lush moss cushions + wet jutting divider stone splitting Drop #2 lip
    pad(c, 4, 20, 10, 5, "moss_olive", 3, notch=5)
    pad(c, 5, 20, 7, 3, "moss_olive", 4, notch=3)
    c.R(6, 20, 4, 2, "moss_olive", 5)
    pad(c, 33, 21, 10, 5, "moss_olive", 2, notch=6)
    pad(c, 34, 21, 7, 3, "moss_olive", 3, notch=3)

    # 4. LOWER CASCADE DROP #2 (x=17..30, y=32..46) + jutting wet divider rock at lip
    draw_waterfall_chute(c, x0=17, y0=32, w=13, h=14, seed=19)
    draw_pool_boulder(c, x=22, y=30, w=4, top_h=2, wall_h=2, mossy=False, lit=True)
    c.VL(23, 34, 9, "spring_water", 3)

    # 5. BOTTOM 3/4 ROCKY SPLASH POOL (foreshortened 2:1 spring basin y=43..57 + rocky boulder collar)
    for py in range(43, 58):
        dy = (py - 50.0) / 7.5
        span = int(round(18.5 * max(0.0, 1.0 - dy * dy * 0.88) ** 0.5))
        for px in range(24 - span, 24 + span + 1):
            rel_x = (px - 6) / 36.0
            if py <= 45:
                mat, t = "spring_water", (1 if px >= 28 else 2)
            elif py <= 49:
                mat, t = ("glow_cyan", 3) if 14 <= px <= 31 else ("spring_water", 2 if rel_x > 0.72 else 3)
            else:
                mat, t = ("spring_water", 4) if (rel_x < 0.58 and py <= 54) else ("glow_cyan", 2) if rel_x < 0.75 else ("spring_water", 2)
            c.P(px, py, mat, t)

    # Billowy aerated waterfall impact foam collar + chunky 2px horizontal concentric spring ripples
    pad(c, 15, 44, 17, 5, "glow_cyan", 4, notch=15)
    pad(c, 16, 45, 14, 4, "glow_cyan", 5, notch=15)
    pad(c, 17, 45, 11, 3, "spring_water", 6, notch=3)
    c.R(13, 50, 7, 2, "glow_cyan", 4)
    c.HL(14, 50, 4, "spring_water", 6)
    c.R(26, 51, 7, 2, "glow_cyan", 4)
    c.R(18, 53, 9, 2, "spring_water", 5)
    c.HL(20, 53, 4, "spring_water", 6)

    # Waterside fern frond on left bank + staggered 3/4 wet mossy boulders ringing the splash pool
    pad(c, 3, 40, 8, 5, "lush_green", 3, notch=5)
    pad(c, 3, 39, 6, 3, "lush_green", 5, notch=3)
    c.R(4, 39, 3, 2, "lush_green", 6)
    draw_pool_boulder(c, x=3, y=44, w=8, top_h=5, wall_h=4, mossy=True, lit=True)
    draw_pool_boulder(c, x=37, y=44, w=8, top_h=5, wall_h=4, mossy=True, lit=False)
    draw_pool_boulder(c, x=5, y=51, w=12, top_h=5, wall_h=3, mossy=True, lit=True)
    draw_pool_boulder(c, x=31, y=51, w=12, top_h=5, wall_h=3, mossy=True, lit=False)
    draw_pool_boulder(c, x=15, y=54, w=10, top_h=4, wall_h=3, mossy=False, lit=True)
    draw_pool_boulder(c, x=24, y=54, w=9, top_h=4, wall_h=3, mossy=True, lit=False)

    polish_canvas(c, pinhole_max_y=58)
    c.foot_shadow(6, 59, 36, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(14, 60, 20, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = (
        ("bd-eco-elder-apiary-oak", build_elder_apiary_oak),
        ("bd-eco-water-cliff-cascade", build_water_cliff_cascade),
    )
    for sprite_id, builder in targets:
        canvas = builder(ramps)
        out_path = canvas.save(OUT_DIR / f"{sprite_id}.png")
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
