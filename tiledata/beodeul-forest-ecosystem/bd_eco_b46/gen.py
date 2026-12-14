#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b46 (2 sprites).

Generates ONLY the 2 target grove sprites into bd_eco_b46/pieces/<id>.png:
  - bd-eco-grove-fruit-clearing.png (80x64, 5x4 tiles, 버들 야생 사과·밤나무 과수군상)
  - bd-eco-grove-wisteria-copse.png (80x80, 5x5 tiles, 버들 등나무·자작 보라숲 군상)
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
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b46/pieces")


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-7px stepped pixel tuft pad with corner notches (zero radial lollipops)."""
    tc = max(0, min(c.ramp_len(mat) - 1, t))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, tc)


def draw_limb(
    c: MaterialCanvas, pts: Sequence[tuple[float, float, float]], *, mat: str = "oak_bark", lit_bias: int = 0, seed: int = 0
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, twisting vine, forked bough, or root flare."""
    hi = c.ramp_len(mat) - 1
    t_lit, t_mid, t_shd = max(2, hi - 1), max(1, hi // 2), max(1, hi // 3)
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.4))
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
                    rel, plate = (px - ix0) / span, ((py + seed) // 3 + px // 2) % 3
                    if rel < 0.27:
                        tone = (hi if (plate == 0 and rad >= 2.2) else t_lit) + lit_bias
                    elif rel < 0.58:
                        tone = (t_lit if (plate == 0 and rel < 0.43) else t_mid) + lit_bias
                    elif rel < 0.82:
                        tone = (0 if (rad >= 3.2 and plate == 2 and 0.56 < rel < 0.70) else t_shd) + min(0, lit_bias)
                    else:
                        tone = 0
                    c.P(px, py, mat, max(0, min(hi, tone)))


def draw_birch_limb(c: MaterialCanvas, pts: Sequence[tuple[float, float, float]], *, y_collar: int, seed: int = 0) -> None:
    """Sculpt a 3D 45-deg top-left lit white silver-birch cylinder with crisp 2px horizontal lenticel dashes."""
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.6)), int(math.ceil(cy + rad * 0.6))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(0.9, rad)) ** 2 + ((py - cy) / max(0.8, rad * 0.68)) ** 2 > 1.06:
                        continue
                    rel = (px - ix0) / span
                    if py >= y_collar + ((px + seed) % 2):
                        tone = 2 if rel < 0.34 else 1 if rel < 0.72 else 0
                    elif rel < 0.32:
                        tone = 6
                    elif rel < 0.62:
                        tone = 5
                    elif rel < 0.82:
                        tone = 3
                    else:
                        tone = 1
                    c.P(px, py, "birch_cream", tone)

    y_top = int(min(p[1] for p in pts)) + 3
    for ly in range(y_top, y_collar - 2, 6):
        xs = [x for x in range(c.w) if (g := c.get(x, ly)) is not None and g[0] == "birch_cream"]
        if len(xs) >= 4:
            x_min, x_max = min(xs), max(xs)
            dx0 = x_min + 1 if ((ly + seed) // 6) % 2 == 0 else max(x_min + 1, x_max - 2)
            c.HL(dx0, ly, 2, "birch_cream", 0 if dx0 > x_min + 1 else 1)


def keyaki_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str = "oak_foliage",
    seed: int,
    tone_shift: int = 0,
    sun_crown: bool = True,
    lower_skirt: bool = False,
) -> None:
    """Sculpt one jagged 3D multi-tuft foliage/blossom lobe with stepped 2-5px leaf projections."""
    hi = c.ramp_len(mat) - 1
    blocks = (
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
    )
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

    foliage_mats = {"oak_foliage", "lush_green", "wisteria_violet", "moss_olive"}
    for (px, py) in pts:
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] in foliage_mats:
                c.P(px, py - 1, g[0], max(1, g[1] - 1))

    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        score = -0.56 * nx - 0.80 * ny + ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        t = (hi if sun_crown else hi - 1) if score > 0.52 else (hi - 1) if score > 0.16 else max(2, hi - 2) if score > -0.20 else max(1, hi - 3) if score > -0.56 else 1
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 19, scale=3, amt=0.25)
        tone = max(1, min(hi, ct))

        is_bot, is_rt, is_top, is_lf = (px, py + 1) not in pts, (px + 1, py) not in pts, (px, py - 1) not in pts, (px - 1, py) not in pts
        if lower_skirt and is_bot and ny > 0.28:
            tone = 0 if ny > 0.54 else min(tone, 1)
        elif is_rt and nx > 0.46 and ny > 0.05:
            tone = 0 if (lower_skirt and ny > 0.34) else min(tone, 1)
        elif is_bot and ny > 0.42:
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.25) else 2)
        elif (is_top or is_lf) and nx <= 0.24 and ny <= 0.24:
            tone = max(tone, (hi - 1) if sun_crown else max(2, hi - 2))
        c.P(px, py, mat, tone)

    tufts = (
        (-rx // 2, -ry // 2, 5, 3, min(hi, hi + tone_shift)),
        (0, -ry // 2 - 1, 5, 3, min(hi, hi + tone_shift)),
        (-rx // 2 - 2, -1, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (1, -2, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (-3, 2, 5, 3, max(2, min(hi - 1, hi - 2 + tone_shift))),
        (rx // 2 - 2, 1, 5, 3, max(1, min(hi - 2, hi - 3 + tone_shift))),
    )
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, mat, tt, notch=(1 + (idx % 3)))
            if 3 <= tt <= hi - 1 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                pad(c, cx + ox + 1, cy + oy + 3, 3, 2, mat, max(1, tt - 2), notch=0)


def cast_overlap_crevice(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Darken background foliage/bark inside an overlapping foreground crown halo for crisp 3/4 depth."""
    for py in range(max(0, cy - ry), min(c.h, cy + ry + 1)):
        for px in range(max(0, cx - rx), min(c.w, cx + rx + 1)):
            d = ((px - cx) / max(1.0, float(rx))) ** 2 + ((py - cy) / max(1.0, float(ry))) ** 2
            if d <= 1.0 and (g := c.get(px, py)) is not None:
                if g[0] in ("oak_foliage", "lush_green", "moss_olive", "wisteria_violet"):
                    c.P(px, py, g[0], 0 if d < 0.64 else min(g[1], 1))
                elif g[0] in ("oak_bark", "red_cedar", "birch_cream"):
                    c.P(px, py, g[0], 0)


def draw_natural_moss_boulder(c: MaterialCanvas, x: int, y: int, w: int, h: int) -> None:
    """Sculpt an organic multi-faceted 3/4 woodland slate boulder (~40% sunlit top plane + moss cap)."""
    t1, t2, mid_x = max(3, int(round(h * 0.38))), max(4, int(round(h * 0.46))), x + (w * 5) // 9
    c.poly(
        [(x + 3, y + 1), (mid_x, y), (x + w - 3, y + 2), (x + w - 1, y + 4), (x + w - 1, y + h - 2), (x + w - 4, y + h - 1), (x + 2, y + h - 1), (x, y + h - 3), (x + 1, y + 3)],
        lambda px, py: ("slate_stone", 2 if px < mid_x + 1 else 1),
    )
    c.poly(
        [(x + 3, y + 1), (mid_x, y), (x + w - 3, y + 2), (x + w - 2, y + t1), (mid_x + 1, y + t2), (x + 2, y + t1 + 1), (x + 1, y + 3)],
        lambda px, py: ("slate_stone", 5 if (px - x) + (py - y) < (w // 2 + 2) else 4),
    )
    c.HL(x + 2, y + t1 + 1, max(3, mid_x - x - 2), "slate_stone", 5)
    c.HL(mid_x, y + t2, max(2, x + w - mid_x - 2), "slate_stone", 4)
    c.HL(x + 2, y + t1 + 2, max(3, mid_x - x - 2), "slate_stone", 2)
    c.HL(mid_x, y + t2 + 1, max(2, x + w - mid_x - 2), "slate_stone", 0)
    c.line(mid_x - 1, y + t2, mid_x - 2, y + h - 2, "slate_stone", 0)
    pad(c, x + w - 4, y + t1 + 2, 3, max(2, h - t1 - 3), "slate_stone", 0, notch=2)
    c.HL(x + 2, y + h - 1, max(3, w - 4), "slate_stone", 0)
    pad(c, x + 1, y, max(4, (w * 2) // 5), 3, "moss_olive", 4, notch=3)
    c.R(x + 2, y, 2, 2, "moss_olive", 5)


def draw_wild_apple(c: MaterialCanvas, x: int, y: int, *, ripe_pair: bool = False) -> None:
    """Paint a crisp chunky 3x3 (or 5x3 paired) ruby-red wild apple cluster."""
    c.R(x, y, 3, 3, "maple_crimson", 4)
    c.R(x, y, 2, 2, "maple_crimson", 5)
    c.P(x, y, "maple_crimson", 6)
    c.P(x + 2, y + 2, "maple_crimson", 1)
    c.P(x + 1, y + 2, "maple_crimson", 2)
    if ripe_pair:
        c.R(x + 2, y + 1, 3, 3, "maple_crimson", 3)
        c.R(x + 2, y + 1, 2, 2, "maple_crimson", 5)
        c.P(x + 4, y + 3, "maple_crimson", 1)


def draw_chestnut_burr(c: MaterialCanvas, x: int, y: int, *, split_open: bool = True) -> None:
    """Paint a chunky 5x3 spiny golden-olive chestnut burr with glossy amber nut core."""
    pad(c, x, y, 5, 3, "moss_olive", 4, notch=3)
    c.R(x + 1, y, 3, 2, "moss_olive", 5)
    c.R(x, y, 2, 1, "ginkgo_gold", 4)
    c.HL(x + 1, y + 2, 4, "moss_olive", 2)
    if split_open:
        c.R(x + 1, y + 1, 2, 2, "autumn_amber", 2)
        c.P(x + 1, y + 1, "autumn_amber", 4)
        c.P(x + 3, y + 1, "autumn_amber", 1)


def draw_berry_cluster(c: MaterialCanvas, x: int, y: int) -> None:
    """Paint a chunky 3x3 bramble berry cluster (claret-ruby drupelets, zero 1px scatter)."""
    c.R(x, y, 3, 3, "fungi_berry", 0)
    c.R(x, y, 2, 2, "fungi_berry", 3)
    c.P(x, y, "cherry_pink", 4)
    c.P(x + 2, y, "fungi_berry", 1)
    c.P(x + 1, y + 2, "fungi_berry", 1)


def draw_wisteria_raceme(c: MaterialCanvas, cx: int, y_top: int, length: int, *, sun_bias: int = 0) -> None:
    """Sculpt an organic tapered 3D hanging wisteria blossom raceme (stepped petal clusters -> pointed V-tip)."""
    tiers = max(3, length // 3)
    for k in range(tiers):
        ty = y_top + k * 3
        frac = k / max(1.0, float(tiers))
        tw = 5 if frac < 0.34 else 4 if frac < 0.67 else 3
        tx = cx - tw // 2 + ((k + cx) % 2 if tw == 4 else 0)
        t_hi = max(3, min(6, 6 - (k // 2) + sun_bias))
        t_mid = max(2, t_hi - 1)
        t_shd = max(1, t_hi - 3)
        # Tapered shadow backing hugging ONLY the right/under flank (no rectangular block around tip!)
        c.R(tx + 1, ty, tw, 3, "wisteria_violet", 0 if k < tiers - 1 else 1)
        pad(c, tx, ty, tw, 3, "wisteria_violet", t_mid, notch=3)
        c.R(tx, ty, max(2, tw - 1), 2, "wisteria_violet", t_hi)
        c.VL(tx + tw - 1, ty + 1, 2, "wisteria_violet", t_shd)
    tip_y = y_top + tiers * 3
    c.R(cx - 1, tip_y - 1, 2, 2, "wisteria_violet", max(2, 4 + sun_bias))
    c.P(cx, tip_y, "wisteria_violet", 1)


def draw_bellflower_clump(c: MaterialCanvas, x: int, y: int) -> None:
    """Sculpt a lush woodland bellflower clump (stepped green leaf rosette + chunky violet bell cups)."""
    pad(c, x, y + 3, 7, 3, "lush_green", 2, notch=12)
    pad(c, x + 1, y + 2, 5, 2, "lush_green", 4, notch=3)
    c.R(x + 1, y + 2, 2, 1, "lush_green", 5)
    c.R(x + 1, y, 3, 2, "wisteria_violet", 5)
    c.P(x + 1, y, "wisteria_violet", 6)
    c.P(x + 2, y, "birch_cream", 6)
    c.P(x + 3, y + 1, "wisteria_violet", 3)
    c.R(x + 4, y + 1, 3, 2, "wisteria_violet", 4)
    c.R(x + 4, y + 1, 2, 1, "wisteria_violet", 6)
    c.P(x + 6, y + 2, "wisteria_violet", 2)


def polish_canvas(c: MaterialCanvas, pinhole_max_y: int) -> None:
    """Close accidental 1px interior pinholes and eliminate isolated 1px single-tone confetti."""
    for _ in range(2):
        fills = [
            (x, y, max(set(v), key=v.count))
            for y in range(1, min(c.h - 1, pinhole_max_y))
            for x in range(1, c.w - 1)
            if not c.on(x, y) and len(v := [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]) >= 3
        ]
        for x, y, (mat, t) in fills:
            c.P(x, y, mat, t)

    protected = {"maple_crimson", "autumn_amber", "ginkgo_gold", "fungi_berry", "cherry_pink", "birch_cream"}
    for _ in range(2):
        updates: list[tuple[int, int, str | None, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                if (cur := c.get(x, y)) is None:
                    continue
                valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                if not valid:
                    updates.append((x, y, None, 0))
                    continue
                if cur[0] in protected:
                    continue
                nbs = [g for ox in (-1, 0, 1) for oy in (-1, 0, 1) if (ox or oy) and (g := c.get(x + ox, y + oy)) is not None]
                if not any(g == cur for g in nbs) and len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, mat, t)


def build_grove_fruit_clearing(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-fruit-clearing (80x64, 5x4): Wild apple tree + spiny chestnut tree + berry brambles."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Staggered 3/4 Woodland Foraging Mound (organic stepped base contour, zero straight ruler bar)
    pad(c, 9, 54, 28, 5, "moss_olive", 1, notch=15)
    pad(c, 33, 52, 39, 6, "moss_olive", 1, notch=15)
    pad(c, 11, 52, 57, 5, "moss_olive", 2, notch=15)
    pad(c, 14, 50, 49, 4, "moss_olive", 3, notch=15)
    pad(c, 15, 50, 16, 3, "moss_olive", 4, notch=3)
    pad(c, 18, 50, 6, 2, "moss_olive", 5, notch=1)
    pad(c, 37, 50, 16, 3, "moss_olive", 4, notch=3)

    # 2. BACK-RIGHT TALL SPINY CHESTNUT TREE (staggered deeper in 3/4 Y-depth at cx=51, y_base=52)
    keyaki_lobe(c, 42, 22, 11, 7, mat="oak_foliage", seed=5, tone_shift=-1, sun_crown=False, lower_skirt=True)
    draw_limb(c, [(50, 52, 4.6), (50, 45, 4.0), (51, 37, 3.6)], mat="oak_bark", seed=11)
    draw_limb(c, [(47, 50, 3.0), (41, 53, 2.3), (36, 55, 1.6)], mat="oak_bark", seed=13)
    draw_limb(c, [(50, 51, 2.8), (49, 55, 2.2)], mat="oak_bark", seed=15)
    draw_limb(c, [(53, 50, 3.0), (59, 53, 2.3), (64, 55, 1.6)], mat="oak_bark", lit_bias=-1, seed=17)
    draw_limb(c, [(49, 37, 2.9), (42, 30, 2.3), (36, 23, 1.8)], mat="oak_bark", seed=19)
    draw_limb(c, [(51, 36, 2.8), (51, 26, 2.3), (50, 17, 1.8)], mat="oak_bark", seed=23)
    draw_limb(c, [(53, 37, 2.7), (61, 30, 2.2), (67, 24, 1.7)], mat="oak_bark", lit_bias=-1, seed=29)
    c.R(49, 40, 4, 4, "oak_bark", 0)

    for lx, ly, lrx, lry, lseed, tsh, sun, sk in (
        (39, 25, 10, 6, 31, 0, True, True),
        (53, 27, 11, 6, 37, -1, False, True),
        (66, 25, 10, 6, 41, -1, False, True),
        (38, 16, 10, 7, 43, 0, True, False),
        (52, 18, 11, 7, 47, 0, True, False),
        (64, 16, 10, 7, 53, 0, True, False),
        (47, 10, 11, 7, 59, 0, True, False),
        (58, 10, 10, 6, 61, 0, True, False),
    ):
        keyaki_lobe(c, lx, ly, lrx, lry, mat="oak_foliage", seed=lseed, tone_shift=tsh, sun_crown=sun, lower_skirt=sk)
    for tx, ty in ((41, 4), (50, 4), (32, 11)):
        pad(c, tx, ty, 5, 3, "oak_foliage", 5, notch=3)
    for bx, by in ((46, 22), (57, 21)):
        c.R(bx, by, 2, 2, "oak_bark", 2)
    for cx_b, cy_b, split_b in ((43, 12, True), (55, 14, True), (64, 19, False), (48, 22, True), (37, 18, False), (60, 24, True)):
        draw_chestnut_burr(c, cx_b, cy_b, split_open=split_b)

    # 3. Deep 3/4 Inter-Tree Cast Shadow Crevice behind foreground-left Wild Apple Tree
    cast_overlap_crevice(c, 33, 29, 10, 13)

    # 4. MID-LEFT GNARLED WILD APPLE TREE (staggered forward-left in 3/4 Y-depth at cx=21, y_base=56)
    draw_limb(c, [(21, 56, 3.8), (20, 49, 3.3), (21, 41, 2.9)], mat="red_cedar", seed=67)
    draw_limb(c, [(19, 53, 2.5), (13, 57, 1.9), (9, 58, 1.4)], mat="red_cedar", seed=71)
    draw_limb(c, [(21, 54, 2.4), (21, 59, 1.8)], mat="red_cedar", seed=73)
    draw_limb(c, [(23, 53, 2.5), (29, 56, 1.9)], mat="red_cedar", lit_bias=-1, seed=79)
    draw_limb(c, [(20, 42, 2.4), (13, 36, 1.9), (9, 31, 1.5)], mat="red_cedar", seed=83)
    draw_limb(c, [(21, 41, 2.3), (22, 33, 1.9)], mat="red_cedar", seed=89)
    draw_limb(c, [(23, 42, 2.3), (30, 36, 1.8), (34, 32, 1.5)], mat="red_cedar", lit_bias=-1, seed=97)
    c.R(20, 42, 3, 3, "red_cedar", 0)

    for lx, ly, lrx, lry, lseed, tsh, sun, sk in (
        (12, 33, 9, 6, 101, 0, True, True),
        (24, 34, 9, 6, 103, -1, False, True),
        (32, 31, 8, 6, 107, -1, False, True),
        (13, 24, 9, 6, 109, 0, True, False),
        (26, 24, 9, 6, 113, 0, True, False),
        (19, 18, 10, 6, 127, 0, True, False),
    ):
        keyaki_lobe(c, lx, ly, lrx, lry, mat="lush_green", seed=lseed, tone_shift=tsh, sun_crown=sun, lower_skirt=sk)
    for tx, ty in ((14, 13), (21, 13), (7, 20)):
        pad(c, tx, ty, 5, 3, "lush_green", 6, notch=3)
    c.R(19, 29, 2, 2, "red_cedar", 3)
    for ax, ay, paired in ((10, 24, False), (17, 19, True), (26, 21, False), (8, 31, False), (16, 29, False), (24, 30, True), (32, 27, False)):
        draw_wild_apple(c, ax, ay, ripe_pair=paired)

    # 5. FOREGROUND BOULDER + FALLEN FORAGE + THORNY BERRY BRAMBLE THICKET (closest 3/4 Y-depth)
    cast_overlap_crevice(c, 36, 53, 8, 5)
    draw_natural_moss_boulder(c, 29, 50, 14, 9)
    draw_wild_apple(c, 24, 55, ripe_pair=False)
    draw_wild_apple(c, 15, 56, ripe_pair=False)
    draw_chestnut_burr(c, 43, 55, split_open=True)

    cast_overlap_crevice(c, 58, 49, 13, 7)
    draw_limb(c, [(49, 57, 1.6), (54, 48, 1.3), (61, 44, 1.1)], mat="red_cedar", seed=131)
    draw_limb(c, [(69, 57, 1.6), (64, 49, 1.3), (58, 46, 1.1)], mat="red_cedar", lit_bias=-1, seed=137)
    keyaki_lobe(c, 54, 51, 8, 5, mat="lush_green", seed=139, lower_skirt=True)
    keyaki_lobe(c, 67, 52, 8, 5, mat="oak_foliage", seed=149, lower_skirt=True)
    keyaki_lobe(c, 61, 47, 8, 5, mat="lush_green", seed=151, lower_skirt=False)
    pad(c, 56, 42, 5, 3, "lush_green", 6, notch=3)
    for bx, by in ((51, 49), (57, 45), (63, 47), (69, 50), (56, 53), (64, 53)):
        draw_berry_cluster(c, bx, by)

    polish_canvas(c, pinhole_max_y=56)
    c.foot_shadow(9, 58, 21, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(28, 59, 19, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(48, 57, 25, h=2, mat="oak_foliage", t=0)
    return c


def build_grove_wisteria_copse(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-wisteria-copse (80x80, 5x5): Violet-draped wisteria elder + twin silver birches + bellflowers."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Staggered 3/4 Romantic Woodland Glade Mound (sunlit 3/4 mossy floor + fallen violet petal mats)
    pad(c, 9, 68, 30, 5, "moss_olive", 1, notch=15)
    pad(c, 36, 69, 36, 5, "moss_olive", 1, notch=15)
    pad(c, 11, 66, 59, 5, "moss_olive", 2, notch=15)
    pad(c, 14, 64, 51, 5, "moss_olive", 3, notch=15)
    pad(c, 16, 64, 18, 3, "moss_olive", 4, notch=3)
    pad(c, 18, 64, 7, 2, "moss_olive", 5, notch=1)
    pad(c, 46, 65, 15, 3, "moss_olive", 4, notch=3)
    for px_m, py_m in ((21, 70), (31, 67)):
        c.R(px_m, py_m, 4, 2, "wisteria_violet", 5)
        c.HL(px_m + 1, py_m, 2, "wisteria_violet", 6)
        c.HL(px_m, py_m + 1, 4, "wisteria_violet", 3)

    # 2. BACK-LEFT ANCIENT WISTERIA ELDER TREE (staggered deeper in 3/4 Y-depth at cx=27, y_base=66)
    keyaki_lobe(c, 33, 25, 13, 8, mat="wisteria_violet", seed=7, tone_shift=-2, sun_crown=False, lower_skirt=True)
    draw_limb(c, [(27, 66, 4.8), (27, 56, 4.2), (26, 44, 3.8)], mat="oak_bark", seed=11)
    draw_limb(c, [(24, 63, 3.1), (17, 67, 2.4), (12, 69, 1.7)], mat="oak_bark", seed=13)
    draw_limb(c, [(27, 64, 2.9), (26, 69, 2.2)], mat="oak_bark", seed=17)
    draw_limb(c, [(30, 63, 3.0), (37, 66, 2.3), (43, 68, 1.8)], mat="oak_bark", lit_bias=-1, seed=19)
    draw_limb(c, [(25, 44, 3.2), (17, 35, 2.6), (11, 27, 2.0)], mat="oak_bark", seed=23)
    draw_limb(c, [(26, 43, 3.0), (26, 31, 2.5), (25, 21, 2.0)], mat="oak_bark", seed=29)
    draw_limb(c, [(28, 44, 3.0), (37, 35, 2.4), (46, 28, 1.9)], mat="oak_bark", lit_bias=-1, seed=31)
    c.R(25, 46, 4, 5, "oak_bark", 0)
    # Coiling reddish-brown wisteria vine liana spiraling up around the elder trunk
    draw_limb(c, [(22, 67, 2.0), (29, 60, 1.9), (24, 52, 1.8), (29, 45, 1.7), (22, 37, 1.5)], mat="red_cedar", lit_bias=1, seed=37)

    # Upper green pinnate wisteria leaf tufts + cascading violet wisteria blossom lobes
    keyaki_lobe(c, 18, 13, 10, 6, mat="oak_foliage", seed=41, lower_skirt=False)
    keyaki_lobe(c, 30, 11, 11, 6, mat="lush_green", seed=43, lower_skirt=False)
    keyaki_lobe(c, 13, 23, 10, 7, mat="wisteria_violet", seed=47, lower_skirt=True)
    keyaki_lobe(c, 27, 22, 11, 7, mat="wisteria_violet", seed=53, lower_skirt=True)
    keyaki_lobe(c, 41, 22, 11, 7, mat="wisteria_violet", seed=59, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 20, 17, 10, 6, mat="wisteria_violet", seed=61, lower_skirt=False)
    keyaki_lobe(c, 34, 17, 10, 6, mat="wisteria_violet", seed=67, lower_skirt=False)
    for tx, ty, tm, tt in ((13, 7, "lush_green", 6), (23, 5, "lush_green", 6), (32, 6, "oak_foliage", 5), (7, 17, "wisteria_violet", 6), (17, 12, "wisteria_violet", 6), (27, 12, "wisteria_violet", 6)):
        pad(c, tx, ty, 5, 3, tm, tt, notch=3)

    # Tapered 3D Hanging Wisteria Blossom Racemes (organic pointed panicles with varied lengths)
    for rx_c, ry_t, r_len, r_bias in ((7, 26, 11, 0), (13, 27, 15, 0), (19, 26, 12, 0), (24, 27, 9, -1), (31, 26, 14, 0), (37, 26, 16, -1), (43, 25, 12, -1), (48, 25, 9, -1)):
        draw_wisteria_raceme(c, rx_c, ry_t, r_len, sun_bias=r_bias)

    # 3. Deep 3/4 Inter-Tree Overlap Shadow cast onto Wisteria Elder's right flank behind Silver Birches
    cast_overlap_crevice(c, 49, 36, 10, 15)

    # 4. MID-RIGHT / FOREGROUND-RIGHT PAIRED WHITE SILVER BIRCHES (staggered forward-right at y=70 & y=73)
    draw_birch_limb(c, [(55, 70, 3.0), (55, 58, 2.6), (54, 45, 2.3), (53, 35, 2.0)], y_collar=66, seed=71)
    draw_birch_limb(c, [(53, 45, 1.9), (47, 37, 1.6)], y_collar=66, seed=73)
    draw_birch_limb(c, [(55, 44, 1.8), (60, 36, 1.5)], y_collar=66, seed=79)
    draw_birch_limb(c, [(63, 73, 2.4), (65, 61, 2.1), (67, 49, 1.8)], y_collar=69, seed=83)
    draw_limb(c, [(53, 68, 2.1), (49, 71, 1.5)], mat="birch_cream", lit_bias=-2, seed=89)
    draw_limb(c, [(65, 71, 2.0), (70, 74, 1.4)], mat="birch_cream", lit_bias=-3, seed=97)

    for lx, ly, lrx, lry, lmat, lseed, tsh, sun, sk in (
        (49, 34, 8, 6, "lush_green", 101, 0, True, True),
        (60, 35, 9, 6, "lush_green", 103, -1, False, True),
        (69, 44, 8, 6, "lush_green", 107, 0, True, True),
        (65, 38, 8, 5, "moss_olive", 109, 0, True, False),
        (50, 25, 9, 6, "lush_green", 113, 0, True, False),
        (60, 26, 9, 6, "lush_green", 127, 0, True, False),
        (55, 20, 9, 6, "moss_olive", 131, 0, True, False),
    ):
        keyaki_lobe(c, lx, ly, lrx, lry, mat=lmat, seed=lseed, tone_shift=tsh, sun_crown=sun, lower_skirt=sk)
    c.R(53, 31, 2, 3, "birch_cream", 5)
    c.R(65, 42, 2, 2, "birch_cream", 5)
    for tx, ty, tm, tt in ((49, 15, "lush_green", 6), (56, 15, "moss_olive", 5), (43, 22, "lush_green", 6), (63, 33, "lush_green", 6)):
        pad(c, tx, ty, 5, 3, tm, tt, notch=3)

    # 5. FOREGROUND MOSSY GLADE BOULDER & WOODLAND BELLFLOWER DRIFTS (closest 3/4 Y-depth)
    cast_overlap_crevice(c, 42, 67, 8, 5)
    draw_natural_moss_boulder(c, 35, 64, 14, 9)
    for bx, by in ((11, 66), (27, 68), (48, 68), (66, 68)):
        draw_bellflower_clump(c, bx, by)

    polish_canvas(c, pinhole_max_y=70)
    c.foot_shadow(9, 71, 26, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(34, 73, 22, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(58, 74, 15, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in (
        ("bd-eco-grove-fruit-clearing", build_grove_fruit_clearing),
        ("bd-eco-grove-wisteria-copse", build_grove_wisteria_copse),
    ):
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
