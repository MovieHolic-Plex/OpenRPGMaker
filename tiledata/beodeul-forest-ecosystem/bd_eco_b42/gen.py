#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b42 (3 sprites).

Generates ONLY the 3 target woodland sprites into bd_eco_b42/pieces/<id>.png:
  - bd-eco-tree-magnolia-forest.png (48x64, 3x4 tiles, 버들 백목련 숲나무)
  - bd-eco-tree-acacia-bloom.png    (48x64, 3x4 tiles, 버들 흰꽃 산아카시아)
  - bd-eco-grove-birch-stand.png    (80x64, 5x4 tiles, 버들 하얀 은자작 4주 군상)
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
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b42/pieces")


def max_tone(c: MaterialCanvas, mat: str) -> int:
    return c.nt[c.mi[mat]] - 1


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-6px stepped pixel tuft pad with corner notches (zero radial rings)."""
    tone = max(0, min(max_tone(c, mat), t))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, tone)


def draw_wood_limb(
    c: MaterialCanvas, pts: Sequence[tuple[float, float, float]], *, mat: str = "oak_bark", top_t: int = 4, lit_bias: int = 0, seed: int = 0
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical bark trunk, forked limb, or splayed root."""
    cap = min(top_t, max_tone(c, mat))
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
                    rel, plate = (px - ix0) / span, ((py + seed) // 3 + px // 2) % 3
                    if rel < 0.25:
                        tone = cap + lit_bias
                    elif rel < 0.54:
                        tone = (cap if (plate == 0 and rel < 0.40) else cap - 1) + lit_bias
                    elif rel < 0.80:
                        furrow = rad >= 2.9 and plate == 2 and 0.56 < rel < 0.70
                        tone = (max(0, cap - 3) if furrow else max(1, cap - 2)) + min(0, lit_bias)
                    else:
                        tone = 0
                    c.P(px, py, mat, max(0, min(cap, tone)))


def draw_birch_limb(
    c: MaterialCanvas, pts: Sequence[tuple[float, float, float]], *, y_collar: int = -1, lit_bias: int = 0, seed: int = 0
) -> None:
    """Sculpt a 3D 45-deg top-left lit white silver-birch cylinder with dark basal bark & 2-3px lenticels."""
    row_spans: dict[int, tuple[int, int]] = {}
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.6))
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.60)), int(math.ceil(cy + rad * 0.60))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(1.0, rad)) ** 2 + ((py - cy) / max(0.8, rad * 0.65)) ** 2 > 1.05:
                        continue
                    rel = (px - ix0) / span
                    if y_collar > 0 and py >= y_collar - ((px + seed) % 2):
                        bt = 2 if rel < 0.28 else 1 if rel < 0.68 else 0
                        c.P(px, py, "red_cedar", max(0, bt + min(0, lit_bias)))
                    else:
                        if rel < 0.26:
                            mat, tone = ("roman_marble", 6) if lit_bias >= 0 else ("birch_cream", 5)
                        elif rel < 0.56:
                            mat, tone = "birch_cream", 5 if lit_bias >= 0 else 4
                        elif rel < 0.80:
                            mat, tone = "roman_marble", 3 if lit_bias >= 0 else 2
                        else:
                            mat, tone = "birch_cream", 0
                        c.P(px, py, mat, tone)
                        if rad >= 1.8:
                            prev = row_spans.get(py)
                            row_spans[py] = (px, px) if prev is None else (min(prev[0], px), max(prev[1], px))

    for py, (lx, rx) in sorted(row_spans.items()):
        w = rx - lx + 1
        if w >= 4 and not (y_collar > 0 and py >= y_collar - 2) and (py + seed * 3) % 5 == 0:
            side = ((py // 5) + seed) % 2
            dx0 = lx + (1 if side == 0 else max(1, w - 3))
            c.HL(dx0, py, min(2 if w <= 5 else 3, rx - dx0 + 1), "red_cedar", 1)
            if dx0 > lx:
                c.P(dx0 - 1, py, "roman_marble", 2)


def keyaki_lobe(
    c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *,
    mat: str = "lush_green", seed: int, tone_shift: int = 0, sun_crown: bool = True,
    lower_skirt: bool = False, accent_mat: str | None = None,
) -> None:
    """Sculpt one multi-tuft 3/4 Keyaki foliage lobe from jagged stepped 2-5px leaf shelves."""
    top_t = max_tone(c, mat)
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4), (-1, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2, -ry // 2 + 1, rx, ry), (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)), (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, -1 + (seed % 2), 5, max(3, ry - 1)), (rx - 1, 1 - (seed % 2), 5, max(3, ry - 1)),
        (-2 + (seed % 3), -ry + 1, max(5, rx - 1), 4), (2 - (seed % 2), ry - 1, max(5, rx - 1), 4),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 7) % 3) - 1 if idx >= 2 else 0
        w_b, h_b = max(4, bw), max(3, bh)
        bx, by = cx + ox + jx - w_b // 2, cy + oy - h_b // 2
        for dy in range(h_b):
            for dx in range(w_b):
                if not ((dy in (0, h_b - 1)) and (dx in (0, w_b - 1))):
                    px, py = bx + dx, by + dy
                    if 1 <= px < c.w - 1 and 1 <= py < c.h - 1:
                        pts.add((px, py))

    for (px, py) in pts:
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] in ("lush_green", "oak_foliage", "moss_olive"):
                c.P(px, py - 1, g[0], max(1, g[1] - 1))

    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        score = -0.56 * nx - 0.80 * ny + ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        t = (
            (top_t if sun_crown else top_t - 1) if score > 0.54
            else top_t - 1 if score > 0.18
            else max(2, top_t - 2) if score > -0.18
            else max(1, top_t - 3) if score > -0.56 else 1
        )
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 19, scale=3, amt=0.25)
        tone = max(1, min(top_t, ct))
        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts
        if lower_skirt and is_bot and ny > 0.28:
            tone = 0 if ny > 0.54 else min(tone, 1)
        elif is_rt and nx > 0.46 and ny > 0.04:
            tone = 0 if (lower_skirt and ny > 0.34) else min(tone, 1)
        elif is_bot and ny > 0.40:
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.24) else 2)
        elif (is_top or is_lf) and nx <= 0.25 and ny <= 0.25:
            tone = max(tone, (top_t - 1) if sun_crown else max(2, top_t - 2))
        c.P(px, py, mat, tone)

    tufts = [
        (-rx // 2, -ry // 2, 5, 3, min(top_t, top_t + tone_shift)),
        (0, -ry // 2 - 1, 5, 3, min(top_t, top_t + tone_shift)),
        (-rx // 2 - 2, -1, 5, 3, max(2, min(top_t, top_t - 1 + tone_shift))),
        (1, -2, 5, 3, max(2, min(top_t, top_t - 1 + tone_shift))),
        (-3, 2, 5, 3, max(2, min(top_t - 1, top_t - 2 + tone_shift))),
        (rx // 2 - 2, 1, 4, 3, max(1, min(top_t - 2, top_t - 3 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            use_mat = accent_mat if (accent_mat and idx == 0 and sun_crown) else mat
            pad(c, cx + ox, cy + oy, tw, th, use_mat, min(max_tone(c, use_mat), tt), notch=(1 + (idx % 3)))
            if 3 <= tt <= top_t - 1 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                pad(c, cx + ox + 1, cy + oy + 3, 3, 2, mat, max(1, tt - 2), notch=0)


def cast_overlap_crevice(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Darken background foliage/bark inside an overlapping foreground crown halo for deep 3/4 separation."""
    for py in range(max(0, cy - ry), min(c.h, cy + ry + 1)):
        for px in range(max(0, cx - rx), min(c.w, cx + rx + 1)):
            d = ((px - cx) / max(1.0, float(rx))) ** 2 + ((py - cy) / max(1.0, float(ry))) ** 2
            if d <= 1.0 and (g := c.get(px, py)) is not None:
                if g[0] in ("lush_green", "oak_foliage", "moss_olive"):
                    c.P(px, py, g[0], 0 if d < 0.62 else min(g[1], 1))
                elif g[0] in ("oak_bark", "red_cedar", "birch_cream", "roman_marble"):
                    c.P(px, py, g[0], 0 if d < 0.55 else min(g[1], 1))


def draw_moss_boulder(c: MaterialCanvas, x: int, y: int, w: int, h: int) -> None:
    """Sculpt an organic multi-faceted 3/4 slate boulder (~42% sunlit top plane + moss cushions)."""
    t1, t2, mid_x = max(3, int(round(h * 0.40))), max(4, int(round(h * 0.48))), x + (w * 5) // 9
    c.poly(
        [(x + 3, y + 1), (mid_x, y), (x + w - 3, y + 2), (x + w - 1, y + 5),
         (x + w - 1, y + h - 2), (x + w - 4, y + h - 1), (x + 2, y + h - 1), (x, y + h - 3), (x + 1, y + 4)],
        lambda px, _: ("slate_stone", 2 if px < mid_x + 1 else 1),
    )
    c.poly(
        [(x + 3, y + 1), (mid_x, y), (x + w - 3, y + 2), (x + w - 2, y + t1),
         (mid_x + 1, y + t2), (x + 2, y + t1), (x + 1, y + 4)],
        lambda px, py: ("slate_stone", 5 if (px - x) + (py - y) < (w // 2 + 2) else 4),
    )
    c.HL(x + 2, y + t1, max(3, mid_x - x - 2), "slate_stone", 4)
    c.HL(mid_x, y + t2, max(2, x + w - mid_x - 2), "slate_stone", 3)
    c.HL(x + 2, y + t1 + 1, max(3, mid_x - x - 2), "slate_stone", 1)
    c.HL(mid_x, y + t2 + 1, max(2, x + w - mid_x - 2), "slate_stone", 0)
    c.line(mid_x - 1, y + t2, mid_x - 2, y + h - 2, "slate_stone", 0)
    pad(c, x + w - 4, y + t1 + 1, 3, max(2, h - t1 - 2), "slate_stone", 0, notch=2)
    c.HL(x + 2, y + h - 1, max(3, w - 4), "slate_stone", 0)
    mw = max(4, (w * 2) // 5 + 1)
    pad(c, x + 1, y + 1, mw, 3, "moss_olive", 3, notch=3)
    pad(c, x + 2, y, max(3, mw - 1), 2, "moss_olive", 4, notch=1)
    c.HL(x + 3, y, max(2, mw - 3), "moss_olive", 5)


def draw_woodland_fern(c: MaterialCanvas, cx: int, cy: int, *, scale: int = 1) -> None:
    """Sculpt a 3/4 rosette of arching serrated woodland fern fronds (cohesive 2-4px stepped blades)."""
    c.R(cx - 2, cy - 1, 5, 2, "oak_foliage", 0)
    fronds = [
        (-2, -1, 2 + scale, "lush_green", 5), (-1, -2, 2 + scale, "lush_green", 6),
        (1, -2, 2 + scale, "lush_green", 4), (2, -1, 2 + scale, "lush_green", 3),
        (-2, 0, 2, "oak_foliage", 4), (2, 0, 2, "oak_foliage", 2),
    ]
    for sx, sy, steps, mat, bt in fronds:
        cap = max_tone(c, mat)
        for k in range(1, steps + 1):
            px, py = cx + sx * k, cy + (sy * k) // 2 + (1 if k == steps else 0)
            c.HL(px - (1 if sx < 0 else 0), py, 2, mat, min(cap, bt if k < steps else max(1, bt - 1)))
            if k == 2 and sy < 0:
                c.P(px, py - 1, mat, min(cap, bt))
    c.R(cx - 1, cy - 1, 2, 2, "oak_foliage", 1)


def draw_magnolia_chalice(c: MaterialCanvas, cx: int, y_base: int, *, kind: str = "large") -> None:
    """Sculpt an upright 3D cream-white magnolia goblet blossom perched atop a dark twig/calyx."""
    if kind == "bud":
        c.HL(cx - 1, y_base, 2, "red_cedar", 1)
        c.R(cx - 1, y_base - 3, 2, 3, "birch_cream", 5)
        c.VL(cx - 1, y_base - 4, 3, "roman_marble", 6)
        c.VL(cx + 1, y_base - 2, 2, "birch_cream", 3)
        return
    if kind == "med":
        c.HL(cx - 1, y_base, 3, "red_cedar", 1)
        c.P(cx - 2, y_base, "red_cedar", 2)
        c.R(cx - 2, y_base - 3, 2, 3, "birch_cream", 6)
        c.VL(cx - 2, y_base - 4, 3, "roman_marble", 6)
        c.R(cx, y_base - 4, 2, 4, "birch_cream", 5)
        c.P(cx, y_base - 2, "ginkgo_gold", 4)
        c.R(cx + 1, y_base - 3, 2, 3, "birch_cream", 3)
        c.P(cx + 2, y_base - 1, "birch_cream", 2)
        return
    c.HL(cx - 1, y_base, 4, "red_cedar", 1)
    c.P(cx - 2, y_base, "red_cedar", 2)
    c.R(cx - 1, y_base - 5, 3, 4, "birch_cream", 5)
    c.HL(cx - 1, y_base - 5, 2, "roman_marble", 6)
    c.HL(cx, y_base - 3, 2, "cherry_pink", 4)
    c.P(cx, y_base - 4, "ginkgo_gold", 5)
    c.R(cx - 3, y_base - 4, 2, 3, "roman_marble", 6)
    c.R(cx - 2, y_base - 2, 2, 2, "birch_cream", 6)
    c.R(cx + 1, y_base - 4, 2, 3, "birch_cream", 4)
    c.VL(cx + 3, y_base - 3, 2, "birch_cream", 2)
    c.HL(cx - 1, y_base - 1, 3, "birch_cream", 3)
    c.P(cx + 2, y_base - 1, "birch_cream", 2)


def draw_acacia_raceme(c: MaterialCanvas, cx: int, y_top: int, *, length: int = 7, sway: int = 0) -> None:
    """Sculpt a pendulous 3D cream-white acacia flower raceme hanging from a green leaflet bough."""
    c.HL(cx - 2, y_top, 5, "oak_foliage", 0)
    c.HL(cx - 1, y_top, 2, "moss_olive", 4)
    for dy in range(1, length + 1):
        u, sx = dy / float(length), cx + (sway if dy >= length // 2 + 1 else 0)
        if dy == 1:
            c.HL(sx - 2, y_top + dy, 2, "roman_marble", 6)
            c.HL(sx, y_top + dy, 2, "birch_cream", 4)
        elif u < 0.54:
            c.HL(sx - 2, y_top + dy, 2, "birch_cream", 6)
            c.HL(sx, y_top + dy, 2, "birch_cream", 5)
            c.P(sx + 2, y_top + dy, "birch_cream", 2)
        elif u < 0.84:
            c.HL(sx - 1, y_top + dy, 2, "birch_cream", 5)
            c.P(sx + 1, y_top + dy, "birch_cream", 2)
        else:
            c.P(sx - 1, y_top + dy, "birch_cream", 5)
            c.P(sx, y_top + dy, "birch_cream", 2)


def polish_canvas(c: MaterialCanvas, pinhole_max_y: int = 56) -> None:
    """Close accidental 1px interior pinholes and absorb any isolated 1px orphan pixels."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(c.h - 1, pinhole_max_y)):
            for x in range(1, c.w - 1):
                if not c.on(x, y):
                    valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                    if len(valid) >= 4:
                        best = max(set(valid), key=valid.count)
                        fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            c.P(x, y, mat, t)
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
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


def build_magnolia_forest(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-tree-magnolia-forest (48x64, 3x4): Spring woodland magnolia with upright white chalice blossoms."""
    c = MaterialCanvas(48, 64, ramps)
    pad(c, 11, 55, 26, 4, "moss_olive", 1, notch=15)
    pad(c, 13, 53, 22, 4, "moss_olive", 2, notch=15)
    pad(c, 14, 53, 9, 3, "moss_olive", 4, notch=3)
    c.HL(16, 53, 4, "moss_olive", 5)
    draw_moss_boulder(c, 27, 52, 9, 6)
    keyaki_lobe(c, 25, 23, 12, 8, mat="oak_foliage", seed=11, tone_shift=-1, sun_crown=False, lower_skirt=True)

    draw_wood_limb(c, [(23, 56, 4.1), (23, 49, 3.6), (23, 41, 3.2)], mat="red_cedar", top_t=4, seed=13)
    draw_wood_limb(c, [(21, 53, 2.5), (15, 57, 1.9), (12, 58, 1.4)], mat="red_cedar", top_t=4, seed=17)
    draw_wood_limb(c, [(24, 54, 2.3), (23, 58, 1.7)], mat="red_cedar", top_t=4, seed=19)
    draw_wood_limb(c, [(25, 53, 2.4), (30, 57, 1.8)], mat="red_cedar", top_t=4, lit_bias=-1, seed=23)
    draw_wood_limb(c, [(22, 42, 2.6), (15, 35, 2.1), (10, 27, 1.6)], mat="red_cedar", top_t=4, seed=29)
    draw_wood_limb(c, [(23, 41, 2.5), (23, 31, 2.0), (22, 20, 1.6)], mat="red_cedar", top_t=4, seed=31)
    draw_wood_limb(c, [(25, 42, 2.5), (32, 35, 2.0), (37, 27, 1.6)], mat="red_cedar", top_t=4, lit_bias=-1, seed=37)
    c.line(21, 38, 22, 41, "red_cedar", 1)
    c.line(25, 38, 24, 41, "red_cedar", 0)

    keyaki_lobe(c, 11, 29, 8, 6, mat="lush_green", seed=41, lower_skirt=True)
    keyaki_lobe(c, 36, 30, 8, 6, mat="oak_foliage", seed=43, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 24, 32, 9, 5, mat="oak_foliage", seed=47, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 13, 19, 9, 6, mat="lush_green", seed=53, accent_mat="moss_olive")
    keyaki_lobe(c, 34, 20, 9, 6, mat="lush_green", seed=59, sun_crown=False)
    keyaki_lobe(c, 23, 13, 10, 6, mat="lush_green", seed=61, accent_mat="moss_olive")

    for x0, y0, x1, y1 in ((15, 28, 13, 24), (24, 27, 24, 22), (32, 29, 34, 25), (19, 17, 18, 13), (28, 18, 30, 14)):
        c.line(x0, y0, x1, y1, "red_cedar", 2)
        c.line(x0 + 1, y0, x1 + 1, y1, "red_cedar", 0)
    for cx, yb, kind in (
        (22, 9, "large"), (15, 13, "med"), (31, 14, "med"), (9, 22, "large"), (23, 21, "large"),
        (36, 23, "med"), (14, 30, "med"), (29, 31, "large"), (39, 30, "bud"), (18, 25, "bud"),
    ):
        draw_magnolia_chalice(c, cx, yb, kind=kind)
    c.HL(16, 56, 3, "birch_cream", 5)
    c.HL(17, 57, 2, "birch_cream", 3)
    polish_canvas(c, pinhole_max_y=55)
    c.foot_shadow(11, 58, 26, h=2, mat="oak_foliage", t=0)
    return c


def build_acacia_bloom(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-tree-acacia-bloom (48x64, 3x4): Airy black-locust acacia with hanging white flower racemes."""
    c = MaterialCanvas(48, 64, ramps)
    pad(c, 11, 55, 25, 4, "moss_olive", 1, notch=15)
    pad(c, 13, 53, 20, 4, "moss_olive", 2, notch=15)
    draw_woodland_fern(c, 16, 56, scale=1)

    draw_wood_limb(c, [(23, 56, 3.8), (22, 48, 3.3), (24, 39, 2.9)], mat="oak_bark", top_t=4, seed=11)
    draw_wood_limb(c, [(21, 54, 2.4), (16, 58, 1.6)], mat="oak_bark", top_t=4, seed=13)
    draw_wood_limb(c, [(24, 54, 2.4), (29, 58, 1.7), (33, 58, 1.3)], mat="oak_bark", top_t=4, lit_bias=-1, seed=17)
    c.VL(23, 44, 10, "oak_bark", 0)
    draw_wood_limb(c, [(22, 41, 2.3), (14, 35, 1.9), (9, 31, 1.5)], mat="oak_bark", top_t=4, seed=23)
    draw_wood_limb(c, [(24, 39, 2.4), (20, 27, 2.0), (16, 17, 1.6)], mat="oak_bark", top_t=4, seed=29)
    draw_wood_limb(c, [(25, 39, 2.3), (32, 30, 1.9), (37, 23, 1.5)], mat="oak_bark", top_t=4, lit_bias=-1, seed=31)
    c.line(22, 38, 24, 41, "oak_bark", 0)

    keyaki_lobe(c, 35, 22, 9, 6, mat="oak_foliage", seed=37, lower_skirt=True)
    keyaki_lobe(c, 31, 18, 8, 5, mat="lush_green", seed=41, sun_crown=False)
    keyaki_lobe(c, 12, 30, 9, 5, mat="lush_green", seed=43, lower_skirt=True, accent_mat="moss_olive")
    keyaki_lobe(c, 24, 27, 8, 5, mat="oak_foliage", seed=47, lower_skirt=True)
    keyaki_lobe(c, 15, 15, 9, 5, mat="lush_green", seed=53, accent_mat="moss_olive")
    keyaki_lobe(c, 23, 11, 10, 5, mat="lush_green", seed=59, accent_mat="moss_olive")

    for px, py, pw, ph, pm, pt in (
        (4, 28, 4, 2, "lush_green", 5), (7, 13, 5, 2, "lush_green", 6),
        (16, 6, 6, 3, "lush_green", 6), (23, 6, 5, 2, "moss_olive", 5), (39, 20, 5, 2, "oak_foliage", 4),
    ):
        pad(c, px, py, pw, ph, pm, pt, notch=3)
    for cx, yt, ln, sw in (
        (12, 18, 7, -1), (19, 15, 7, 0), (26, 15, 6, 1), (33, 23, 7, 0), (39, 25, 6, 1),
        (8, 33, 7, -1), (15, 34, 7, 0), (24, 31, 8, 0), (29, 30, 6, 1),
    ):
        draw_acacia_raceme(c, cx, yt, length=ln, sway=sw)
    polish_canvas(c, pinhole_max_y=55)
    c.foot_shadow(11, 58, 25, h=2, mat="oak_foliage", t=0)
    return c


def build_birch_stand(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-birch-stand (80x64, 5x4): Four staggered 3/4 white silver birches, mossy rocks & ferns."""
    c = MaterialCanvas(80, 64, ramps)
    for x, y, w, h, t in (
        (24, 50, 38, 6, 1), (26, 49, 34, 5, 2), (7, 54, 27, 5, 1),
        (9, 53, 23, 4, 2), (52, 54, 21, 5, 1), (54, 53, 17, 4, 2),
    ):
        pad(c, x, y, w, h, "moss_olive", t, notch=15)

    # Birch 1 (Back-Left-Center Tallest Hero: base x=33, y=51 -> apex y=3)
    draw_birch_limb(c, [(33, 51, 3.3), (32, 41, 2.9), (31, 30, 2.5)], y_collar=48, seed=11)
    draw_birch_limb(c, [(31, 49, 2.0), (27, 52, 1.4)], y_collar=47, seed=13)
    draw_birch_limb(c, [(34, 49, 2.0), (38, 52, 1.4)], y_collar=47, lit_bias=-1, seed=15)
    draw_birch_limb(c, [(30, 31, 2.0), (25, 22, 1.6), (22, 15, 1.3)], seed=17)
    draw_birch_limb(c, [(32, 31, 1.9), (37, 22, 1.5)], lit_bias=-1, seed=19)
    keyaki_lobe(c, 24, 22, 9, 6, mat="lush_green", seed=21, lower_skirt=True)
    keyaki_lobe(c, 37, 22, 9, 6, mat="lush_green", seed=23, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 23, 13, 9, 6, mat="lush_green", seed=27, accent_mat="moss_olive")
    keyaki_lobe(c, 35, 14, 8, 6, mat="lush_green", seed=29)
    keyaki_lobe(c, 29, 8, 9, 5, mat="lush_green", seed=31, accent_mat="moss_olive")
    c.line(29, 21, 27, 17, "roman_marble", 6)
    c.line(30, 21, 28, 17, "roman_marble", 2)

    cast_overlap_crevice(c, 45, 22, 7, 10)

    # Birch 2 (Back-Right Secondary Tall: base x=53, y=53 -> apex y=8)
    draw_birch_limb(c, [(53, 53, 3.0), (54, 43, 2.6), (55, 33, 2.2)], y_collar=50, seed=37)
    draw_birch_limb(c, [(52, 51, 1.9), (48, 54, 1.4)], y_collar=49, seed=39)
    draw_birch_limb(c, [(55, 51, 1.9), (59, 54, 1.4)], y_collar=49, lit_bias=-1, seed=41)
    draw_birch_limb(c, [(54, 34, 1.8), (49, 25, 1.5)], seed=43)
    draw_birch_limb(c, [(56, 34, 1.8), (61, 25, 1.4)], lit_bias=-1, seed=45)
    keyaki_lobe(c, 48, 25, 8, 6, mat="lush_green", seed=47, lower_skirt=True)
    keyaki_lobe(c, 60, 25, 8, 6, mat="oak_foliage", seed=51, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 49, 16, 8, 5, mat="lush_green", seed=53, accent_mat="moss_olive")
    keyaki_lobe(c, 59, 17, 8, 5, mat="lush_green", seed=57, sun_crown=False)
    keyaki_lobe(c, 53, 12, 8, 5, mat="lush_green", seed=59, accent_mat="moss_olive")
    c.line(54, 24, 52, 20, "birch_cream", 5)
    c.line(55, 24, 53, 20, "roman_marble", 2)

    cast_overlap_crevice(c, 43, 52, 9, 5)
    draw_moss_boulder(c, 36, 48, 15, 10)
    draw_moss_boulder(c, 20, 52, 10, 7)
    cast_overlap_crevice(c, 19, 27, 8, 10)
    cast_overlap_crevice(c, 61, 31, 8, 9)

    # Birch 3 (Front-Left Leaning Silver Birch: base x=16, y=57 -> apex y=14)
    draw_birch_limb(c, [(16, 57, 3.0), (15, 47, 2.6), (13, 36, 2.2)], y_collar=54, seed=61)
    draw_birch_limb(c, [(14, 55, 2.0), (10, 58, 1.4)], y_collar=53, seed=63)
    draw_birch_limb(c, [(17, 55, 1.9), (21, 58, 1.4)], y_collar=53, lit_bias=-1, seed=67)
    draw_birch_limb(c, [(12, 37, 1.8), (8, 29, 1.4)], seed=71)
    draw_birch_limb(c, [(14, 37, 1.7), (19, 29, 1.4)], lit_bias=-1, seed=73)
    keyaki_lobe(c, 9, 30, 7, 5, mat="lush_green", seed=79, lower_skirt=True)
    keyaki_lobe(c, 19, 30, 8, 5, mat="lush_green", seed=83, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 10, 22, 8, 5, mat="lush_green", seed=89, accent_mat="moss_olive")
    keyaki_lobe(c, 18, 21, 8, 5, mat="lush_green", seed=97)

    # Birch 4 (Front-Right Young Silver Birch: base x=65, y=58 -> apex y=20)
    draw_birch_limb(c, [(65, 58, 2.7), (66, 49, 2.3), (66, 40, 2.0)], y_collar=55, seed=101)
    draw_birch_limb(c, [(64, 56, 1.8), (60, 59, 1.3)], y_collar=54, seed=103)
    draw_birch_limb(c, [(67, 56, 1.8), (71, 59, 1.3)], y_collar=54, lit_bias=-1, seed=107)
    draw_birch_limb(c, [(65, 41, 1.6), (61, 34, 1.3)], seed=109)
    draw_birch_limb(c, [(67, 41, 1.6), (71, 34, 1.3)], lit_bias=-1, seed=113)
    keyaki_lobe(c, 61, 35, 7, 5, mat="lush_green", seed=119, lower_skirt=True)
    keyaki_lobe(c, 70, 35, 7, 5, mat="oak_foliage", seed=127, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 65, 27, 8, 5, mat="lush_green", seed=131, accent_mat="moss_olive")

    for tx, ty, tw, th in ((24, 3, 6, 3), (48, 8, 5, 3), (7, 17, 5, 3), (61, 22, 5, 3)):
        pad(c, tx, ty, tw, th, "lush_green", 6, notch=3)
    for fx, fy, fs in ((12, 56, 1), (32, 56, 2), (56, 57, 2)):
        draw_woodland_fern(c, fx, fy, scale=fs)

    polish_canvas(c, pinhole_max_y=56)
    c.foot_shadow(7, 58, 26, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(31, 57, 23, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(53, 58, 20, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in (
        ("bd-eco-tree-magnolia-forest", build_magnolia_forest),
        ("bd-eco-tree-acacia-bloom", build_acacia_bloom),
        ("bd-eco-grove-birch-stand", build_birch_stand),
    ):
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
