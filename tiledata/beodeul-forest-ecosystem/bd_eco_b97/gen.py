#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 sibling-variant generator for Beodeul Great Forest bd_eco_b97 (6 sprites).

Authors genuinely distinct -v2 and -v3 individual variants for:
  - bd-eco-tree-chestnut-burr (-v2, -v3) [64x64, 4x4]
  - bd-eco-tree-magnolia-forest (-v2, -v3) [48x64, 3x4]
  - bd-eco-tree-acacia-bloom (-v2, -v3) [48x64, 3x4]
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

ECO_ROOT = REPO_ROOT / "tiledata/beodeul-forest-ecosystem"
PALETTE_PATH = ECO_ROOT / "palette_beodeul_ecosystem_v2.json"
OUT_DIR = ECO_ROOT / "bd_eco_b97/pieces"


def max_tone(c: MaterialCanvas, mat: str) -> int:
    return c.ramp_len(mat) - 1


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
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    top_t: int = 4,
    lit_bias: int = 0,
    seed: int = 0,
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
                    if ((px - cx) / max(0.85, rad)) ** 2 + ((py - cy) / max(0.75, rad * 0.68)) ** 2 > 1.06:
                        continue
                    rel, plate = (px - ix0) / span, ((py + seed) // 3 + px // 2) % 3
                    if rel < 0.26:
                        tone = cap + lit_bias
                    elif rel < 0.56:
                        tone = (cap if (plate == 0 and rel < 0.42) else cap - 1) + lit_bias
                    elif rel < 0.81:
                        furrow = rad >= 3.0 and plate == 2 and 0.56 < rel < 0.72
                        tone = (max(0, cap - 3) if furrow else max(1, cap - 2)) + min(0, lit_bias)
                    else:
                        tone = 0
                    c.P(px, py, mat, max(0, min(cap, tone)))


def keyaki_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str = "lush_green",
    seed: int,
    tone_shift: int = 0,
    sun_crown: bool = True,
    lower_skirt: bool = False,
    accent_mat: str | None = None,
    accent_tone: int | None = None,
) -> None:
    """Sculpt one multi-tuft 3/4 Keyaki foliage lobe from jagged stepped 2-5px leaf shelves."""
    top_t = max_tone(c, mat)
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-1, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2, -ry // 2 + 1, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, -1 + (seed % 2), 5, max(3, ry - 1)),
        (rx - 1, 1 - (seed % 2), 5, max(3, ry - 1)),
        (-2 + (seed % 3), -ry + 1, max(5, rx - 1), 4),
        (2 - (seed % 2), ry - 1, max(5, rx - 1), 4),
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
    if not pts:
        return

    for px, py in pts:
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] in ("lush_green", "oak_foliage", "moss_olive"):
                c.P(px, py - 1, g[0], max(1, g[1] - 1))

    for px, py in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        score = -0.56 * nx - 0.80 * ny + ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        t = (
            (top_t if sun_crown else top_t - 1)
            if score > 0.54
            else top_t - 1
            if score > 0.18
            else max(2, top_t - 2)
            if score > -0.18
            else max(1, top_t - 3)
            if score > -0.56
            else 1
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
            # Zero dark outline on sunlit top-left crowns!
            tone = max(tone, (top_t - 1) if sun_crown else max(2, top_t - 2))
        c.P(px, py, mat, tone)

    tufts = [
        (-rx // 2, -ry // 2, 5, 3, min(top_t, top_t + tone_shift), True),
        (0, -ry // 2 - 1, 5, 3, min(top_t, top_t + tone_shift), False),
        (-rx // 2 - 2, -1, 5, 3, max(2, min(top_t, top_t - 1 + tone_shift)), True),
        (1, -2, 5, 3, max(2, min(top_t, top_t - 1 + tone_shift)), False),
        (-3, 2, 5, 3, max(2, min(top_t - 1, top_t - 2 + tone_shift)), False),
        (rx // 2 - 2, 1, 4, 3, max(1, min(top_t - 2, top_t - 3 + tone_shift)), False),
    ]
    for idx, (ox, oy, tw, th, tt, use_acc) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            use_mat = accent_mat if (accent_mat and use_acc and sun_crown) else mat
            t_val = (accent_tone - (1 if idx >= 2 else 0)) if (use_mat == accent_mat and accent_tone is not None) else tt
            pad(c, cx + ox, cy + oy, tw, th, use_mat, max(1, min(max_tone(c, use_mat), t_val)), notch=(1 + (idx % 3)))
            if 3 <= tt <= top_t - 1 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                pad(c, cx + ox + 1, cy + oy + 3, 3, 2, mat, max(1, tt - 2), notch=0)


def draw_chestnut_burr(c: MaterialCanvas, x: int, y: int, *, split: bool = False) -> None:
    """Paint a spiky 5x4 golden-tan chestnut burr cluster (with optional split brown nut heart)."""
    c.R(x + 1, y, 2, 1, "ginkgo_gold", 5)
    c.R(x, y + 1, 2, 2, "ginkgo_gold", 4)
    c.R(x + 2, y + 1, 3, 1, "ginkgo_gold", 3)
    c.R(x + 2, y + 2, 2, 1, "ginkgo_gold", 3)
    c.R(x + 1, y + 3, 3, 1, "ginkgo_gold", 2)
    c.R(x + 3, y + 2, 2, 1, "ginkgo_gold", 1)
    if split:
        c.R(x + 2, y + 1, 2, 2, "oak_bark", 1)


def draw_moss_boulder(c: MaterialCanvas, x: int, y: int, w: int, h: int) -> None:
    """Sculpt an organic multi-faceted 3/4 slate boulder (~42% sunlit top plane + moss cushions)."""
    t1, t2, mid_x = max(2, int(round(h * 0.40))), max(3, int(round(h * 0.48))), x + (w * 5) // 9
    c.poly(
        [
            (x + 2, y + 1), (mid_x, y), (x + w - 2, y + 1), (x + w - 1, y + 3),
            (x + w - 1, y + h - 2), (x + w - 3, y + h - 1), (x + 2, y + h - 1), (x, y + h - 2), (x + 1, y + 3),
        ],
        lambda px, _: ("slate_stone", 2 if px < mid_x + 1 else 1),
    )
    c.poly(
        [
            (x + 2, y + 1), (mid_x, y), (x + w - 2, y + 1), (x + w - 2, y + t1),
            (mid_x + 1, y + t2), (x + 2, y + t1), (x + 1, y + 3),
        ],
        lambda px, py: ("slate_stone", 5 if (px - x) + (py - y) < (w // 2 + 2) else 4),
    )
    c.HL(x + 2, y + t1, max(2, mid_x - x - 2), "slate_stone", 4)
    c.HL(mid_x, y + t2, max(2, x + w - mid_x - 2), "slate_stone", 3)
    c.HL(x + 2, y + h - 1, max(3, w - 4), "slate_stone", 0)
    mw = max(4, (w * 2) // 5 + 1)
    pad(c, x + 1, y + 1, mw, 2, "moss_olive", 4, notch=1)
    c.HL(x + 2, y, max(2, mw - 2), "moss_olive", 5)


def draw_woodland_fern(c: MaterialCanvas, cx: int, cy: int, *, scale: int = 1) -> None:
    """Sculpt a 3/4 rosette of arching serrated woodland fern fronds (cohesive 2-4px stepped blades)."""
    c.R(cx - 2, cy - 1, 5, 2, "oak_foliage", 0)
    fronds = [
        (-2, -1, 2 + scale, "lush_green", 5),
        (-1, -2, 2 + scale, "lush_green", 6),
        (1, -2, 2 + scale, "lush_green", 4),
        (2, -1, 2 + scale, "lush_green", 3),
        (-2, 0, 2, "oak_foliage", 4),
        (2, 0, 2, "oak_foliage", 2),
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


def save_variant_with_cell_mask(mc: MaterialCanvas, base_rel: str, out_path: Path) -> None:
    """Enforce `fitsWhereBaseFits` 16x16 cell mask against `basePng` and verify exact cell parity."""
    base_im = Image.open(ECO_ROOT / base_rel).convert("RGBA")
    if (mc.w, mc.h) != base_im.size:
        raise ValueError(f"Dimension mismatch for {out_path.name}: {(mc.w, mc.h)} != {base_im.size}")
    cw, ch = mc.w // 16, mc.h // 16
    base_alpha = base_im.getchannel("A")
    for ry in range(ch):
        for rx in range(cw):
            cell_box = (rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16)
            base_has_px = base_alpha.crop(cell_box).getextrema()[1] > 0
            if not base_has_px:
                mc.R(rx * 16, ry * 16, 16, 16, None, 0)
            else:
                var_has_px = any(
                    mc.on(px, py)
                    for py in range(ry * 16, (ry + 1) * 16)
                    for px in range(rx * 16, (rx + 1) * 16)
                )
                if not var_has_px:
                    raise RuntimeError(f"{out_path.name} left occupied base cell ({rx},{ry}) empty!")
    mc.save(out_path)


# ═══════════════════════════════════════════════════════════════════════════
# 1. bd-eco-tree-chestnut-burr (-v2, -v3) — 64x64 (4x4)
# ═══════════════════════════════════════════════════════════════════════════


def build_chestnut_burr_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Asymmetric left-leaning veteran chestnut with high sunlit left crown & low sweeping right terrace."""
    mc = MaterialCanvas(64, 64, ramps)
    keyaki_lobe(mc, 32, 23, 15, 9, mat="oak_foliage", seed=7, tone_shift=-1, sun_crown=False, lower_skirt=True)

    # Thick furrowed trunk rooted right-of-center curving gracefully left into 3 asymmetric limbs
    draw_wood_limb(mc, [(36, 53, 3.0), (43, 57, 2.3), (49, 59, 1.6)], mat="oak_bark", lit_bias=-1, seed=5)
    draw_wood_limb(mc, [(34, 58, 5.4), (32, 49, 4.8), (30, 41, 4.3)], mat="oak_bark", seed=9)
    draw_wood_limb(mc, [(30, 54, 3.3), (22, 58, 2.5), (15, 59, 1.7)], mat="oak_bark", seed=13)
    draw_wood_limb(mc, [(33, 55, 2.7), (36, 59, 2.0)], mat="oak_bark", lit_bias=-1, seed=15)

    draw_wood_limb(mc, [(28, 42, 3.5), (19, 34, 2.8), (11, 28, 2.2)], mat="oak_bark", seed=17)
    draw_wood_limb(mc, [(30, 40, 3.0), (24, 29, 2.4)], mat="oak_bark", seed=21)
    draw_wood_limb(mc, [(33, 42, 3.3), (43, 35, 2.7), (51, 29, 2.1)], mat="oak_bark", lit_bias=-1, seed=23)

    pad(mc, 13, 57, 10, 3, "oak_foliage", 2, notch=3)
    pad(mc, 15, 56, 6, 2, "moss_olive", 4, notch=1)
    pad(mc, 27, 58, 7, 2, "oak_foliage", 2, notch=2)
    pad(mc, 40, 57, 11, 3, "oak_foliage", 2, notch=3)
    pad(mc, 43, 56, 6, 2, "moss_olive", 3, notch=2)

    # Asymmetric multi-lobed crown: towering upper-left dome + lower stepped right shoulder
    keyaki_lobe(mc, 50, 28, 10, 8, mat="oak_foliage", seed=27, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(mc, 13, 28, 10, 8, mat="oak_foliage", seed=33, sun_crown=True, lower_skirt=True, accent_mat="moss_olive", accent_tone=5)
    keyaki_lobe(mc, 31, 30, 13, 7, mat="oak_foliage", seed=39, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(mc, 45, 17, 11, 8, mat="oak_foliage", seed=45, sun_crown=True, accent_mat="moss_olive", accent_tone=4)
    keyaki_lobe(mc, 32, 20, 12, 8, mat="oak_foliage", seed=51, sun_crown=True, accent_mat="moss_olive", accent_tone=4)
    keyaki_lobe(mc, 16, 17, 12, 8, mat="oak_foliage", seed=57, sun_crown=True, accent_mat="moss_olive", accent_tone=5)
    keyaki_lobe(mc, 38, 13, 11, 7, mat="oak_foliage", seed=63, sun_crown=True, accent_mat="moss_olive", accent_tone=4)
    keyaki_lobe(mc, 22, 10, 12, 7, mat="oak_foliage", seed=71, sun_crown=True, accent_mat="moss_olive", accent_tone=5)

    mc.R(20, 33, 2, 2, "oak_bark", 2)
    mc.R(42, 34, 2, 2, "oak_bark", 1)
    polish_canvas(mc, pinhole_max_y=54)

    burrs = (
        (17, 8, False), (29, 10, False), (42, 14, False),
        (9, 17, False), (22, 17, True), (35, 20, False),
        (13, 27, True), (27, 27, False), (47, 25, True), (39, 28, False),
    )
    for bx, by, sp in burrs:
        draw_chestnut_burr(mc, bx, by, split=sp)

    draw_chestnut_burr(mc, 14, 56, split=True)
    mc.R(21, 58, 3, 2, "oak_bark", 1)
    mc.R(21, 57, 2, 1, "birch_cream", 4)
    draw_chestnut_burr(mc, 43, 56, split=True)
    mc.R(38, 58, 3, 2, "oak_bark", 1)
    mc.R(38, 57, 2, 1, "oak_bark", 3)
    mc.foot_shadow(13, 60, 38, h=2, mat="oak_foliage", t=0)
    return mc


def build_chestnut_burr_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Low-forked twin-bole spreading woodland chestnut with elevated right-center summit & rocky base."""
    mc = MaterialCanvas(64, 64, ramps)
    keyaki_lobe(mc, 31, 24, 15, 9, mat="oak_foliage", seed=11, tone_shift=-1, sun_crown=False, lower_skirt=True)

    # Squat broad trunk splitting low at y=47 into two thick diverging twin trunks
    draw_wood_limb(mc, [(35, 53, 3.1), (43, 57, 2.3), (49, 59, 1.6)], mat="oak_bark", lit_bias=-1, seed=6)
    draw_wood_limb(mc, [(31, 58, 5.7), (31, 49, 5.1)], mat="oak_bark", seed=10)
    draw_wood_limb(mc, [(27, 54, 3.4), (20, 58, 2.5), (14, 59, 1.7)], mat="oak_bark", seed=14)
    draw_wood_limb(mc, [(28, 49, 3.8), (21, 39, 3.1), (13, 28, 2.3)], mat="oak_bark", seed=18)
    draw_wood_limb(mc, [(34, 49, 3.7), (41, 39, 3.0), (49, 28, 2.2)], mat="oak_bark", lit_bias=-1, seed=22)
    draw_wood_limb(mc, [(32, 47, 2.8), (34, 34, 2.2)], mat="oak_bark", seed=26)

    pad(mc, 13, 57, 10, 3, "oak_foliage", 2, notch=3)
    pad(mc, 14, 56, 6, 2, "moss_olive", 4, notch=1)
    draw_moss_boulder(mc, 25, 54, 9, 6)
    pad(mc, 39, 57, 11, 3, "oak_foliage", 2, notch=3)
    pad(mc, 42, 56, 6, 2, "moss_olive", 3, notch=2)

    # Twin-winged spreading crown with right-center apex & sunlit tiered left cloud
    keyaki_lobe(mc, 50, 28, 10, 8, mat="oak_foliage", seed=29, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(mc, 13, 27, 10, 8, mat="oak_foliage", seed=35, sun_crown=True, lower_skirt=True, accent_mat="moss_olive", accent_tone=5)
    keyaki_lobe(mc, 32, 31, 12, 6, mat="oak_foliage", seed=41, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(mc, 17, 16, 12, 8, mat="oak_foliage", seed=47, sun_crown=True, accent_mat="moss_olive", accent_tone=5)
    keyaki_lobe(mc, 46, 17, 11, 8, mat="oak_foliage", seed=53, sun_crown=True, accent_mat="moss_olive", accent_tone=4)
    keyaki_lobe(mc, 31, 20, 12, 8, mat="oak_foliage", seed=59, sun_crown=True, accent_mat="moss_olive", accent_tone=4)
    keyaki_lobe(mc, 23, 13, 11, 7, mat="oak_foliage", seed=65, sun_crown=True, accent_mat="moss_olive", accent_tone=5)
    keyaki_lobe(mc, 38, 10, 12, 7, mat="oak_foliage", seed=73, sun_crown=True, accent_mat="moss_olive", accent_tone=5)

    polish_canvas(mc, pinhole_max_y=53)

    burrs = (
        (34, 8, False), (20, 11, False), (45, 15, False),
        (11, 17, True), (27, 19, False), (39, 19, True),
        (14, 27, False), (31, 28, True), (48, 26, False),
    )
    for bx, by, sp in burrs:
        draw_chestnut_burr(mc, bx, by, split=sp)

    draw_chestnut_burr(mc, 15, 56, split=True)
    draw_chestnut_burr(mc, 44, 56, split=True)
    mc.R(40, 58, 3, 2, "oak_bark", 1)
    mc.R(40, 57, 2, 1, "birch_cream", 4)
    mc.foot_shadow(13, 60, 38, h=2, mat="oak_foliage", t=0)
    return mc


# ═══════════════════════════════════════════════════════════════════════════
# 2. bd-eco-tree-magnolia-forest (-v2, -v3) — 48x64 (3x4)
# ═══════════════════════════════════════════════════════════════════════════


def build_magnolia_forest_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: S-curving woodland magnolia leaning left over a left-side mossy boulder with asymmetric blossoms."""
    c = MaterialCanvas(48, 64, ramps)
    pad(c, 10, 55, 27, 4, "moss_olive", 1, notch=15)
    pad(c, 12, 53, 23, 4, "moss_olive", 2, notch=15)
    pad(c, 26, 53, 9, 3, "moss_olive", 4, notch=3)
    c.HL(28, 53, 4, "moss_olive", 5)
    draw_moss_boulder(c, 12, 52, 9, 6)

    keyaki_lobe(c, 24, 23, 12, 8, mat="oak_foliage", seed=15, tone_shift=-1, sun_crown=False, lower_skirt=True)

    # S-curving dark red-cedar trunk rooted right-of-center sweeping left then forking asymmetrically
    draw_wood_limb(c, [(25, 56, 4.1), (23, 48, 3.6), (21, 40, 3.2)], mat="red_cedar", top_t=4, seed=17)
    draw_wood_limb(c, [(22, 53, 2.4), (17, 57, 1.8)], mat="red_cedar", top_t=4, seed=19)
    draw_wood_limb(c, [(25, 54, 2.3), (25, 58, 1.7)], mat="red_cedar", top_t=4, seed=21)
    draw_wood_limb(c, [(27, 53, 2.5), (33, 57, 1.9), (36, 58, 1.4)], mat="red_cedar", top_t=4, lit_bias=-1, seed=25)

    draw_wood_limb(c, [(20, 41, 2.6), (13, 35, 2.1), (9, 28, 1.6)], mat="red_cedar", top_t=4, seed=29)
    draw_wood_limb(c, [(21, 40, 2.5), (19, 29, 2.0), (18, 18, 1.6)], mat="red_cedar", top_t=4, seed=33)
    draw_wood_limb(c, [(23, 41, 2.5), (31, 34, 2.0), (37, 26, 1.6)], mat="red_cedar", top_t=4, lit_bias=-1, seed=37)
    c.line(19, 37, 20, 40, "red_cedar", 1)
    c.line(23, 37, 22, 40, "red_cedar", 0)

    # Left-crowned stepped leaf tiers + sweeping right blossom bough
    keyaki_lobe(c, 11, 30, 8, 6, mat="lush_green", seed=43, lower_skirt=True)
    keyaki_lobe(c, 36, 29, 8, 6, mat="oak_foliage", seed=47, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 23, 31, 9, 5, mat="oak_foliage", seed=51, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 34, 18, 9, 6, mat="lush_green", seed=57, sun_crown=False)
    keyaki_lobe(c, 13, 18, 9, 6, mat="lush_green", seed=61, accent_mat="moss_olive")
    keyaki_lobe(c, 20, 12, 10, 6, mat="lush_green", seed=67, accent_mat="moss_olive")

    for x0, y0, x1, y1 in ((13, 28, 11, 24), (22, 26, 21, 21), (33, 27, 35, 23), (17, 16, 16, 12), (29, 17, 31, 13)):
        c.line(x0, y0, x1, y1, "red_cedar", 2)
        c.line(x0 + 1, y0, x1 + 1, y1, "red_cedar", 0)

    blossoms = (
        (19, 8, "large"), (12, 14, "med"), (27, 13, "large"), (35, 15, "bud"),
        (9, 23, "large"), (21, 20, "med"), (33, 22, "large"),
        (13, 31, "med"), (25, 30, "large"), (38, 29, "med"), (16, 25, "bud"),
    )
    for cx, yb, kind in blossoms:
        draw_magnolia_chalice(c, cx, yb, kind=kind)

    # Fallen cream magnolia petals on right moss cushion
    c.HL(29, 56, 3, "birch_cream", 5)
    c.HL(30, 57, 2, "birch_cream", 3)
    c.HL(22, 57, 2, "birch_cream", 5)
    polish_canvas(c, pinhole_max_y=55)
    c.foot_shadow(10, 58, 28, h=2, mat="oak_foliage", t=0)
    return c


def build_magnolia_forest_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Low-forked twin-stemmed candelabra woodland magnolia with woodland fern & high right-center spire."""
    c = MaterialCanvas(48, 64, ramps)
    pad(c, 11, 55, 26, 4, "moss_olive", 1, notch=15)
    pad(c, 13, 53, 22, 4, "moss_olive", 2, notch=15)
    draw_woodland_fern(c, 15, 56, scale=1)
    draw_moss_boulder(c, 28, 53, 8, 5)

    keyaki_lobe(c, 24, 24, 11, 7, mat="oak_foliage", seed=19, tone_shift=-1, sun_crown=False, lower_skirt=True)

    # Low bifurcated candelabra base dividing into twin spreading red-cedar stems
    draw_wood_limb(c, [(23, 56, 4.3), (23, 48, 3.8)], mat="red_cedar", top_t=4, seed=11)
    draw_wood_limb(c, [(21, 54, 2.4), (15, 57, 1.8), (12, 58, 1.4)], mat="red_cedar", top_t=4, seed=15)
    draw_wood_limb(c, [(25, 54, 2.4), (31, 57, 1.8)], mat="red_cedar", top_t=4, lit_bias=-1, seed=21)

    draw_wood_limb(c, [(21, 48, 2.9), (17, 38, 2.4), (11, 28, 1.8)], mat="red_cedar", top_t=4, seed=27)
    draw_wood_limb(c, [(25, 48, 2.9), (29, 38, 2.4), (36, 27, 1.8)], mat="red_cedar", top_t=4, lit_bias=-1, seed=31)
    draw_wood_limb(c, [(24, 46, 2.4), (25, 32, 2.0), (26, 19, 1.6)], mat="red_cedar", top_t=4, seed=35)

    # Tiered candelabra crown peaking right-of-center
    keyaki_lobe(c, 11, 30, 8, 6, mat="lush_green", seed=45, lower_skirt=True)
    keyaki_lobe(c, 36, 30, 8, 6, mat="oak_foliage", seed=49, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 24, 32, 8, 5, mat="oak_foliage", seed=55, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 13, 20, 9, 6, mat="lush_green", seed=63, accent_mat="moss_olive")
    keyaki_lobe(c, 34, 19, 9, 6, mat="lush_green", seed=69, sun_crown=False)
    keyaki_lobe(c, 26, 12, 10, 6, mat="lush_green", seed=73, accent_mat="moss_olive")

    for x0, y0, x1, y1 in ((14, 28, 12, 24), (25, 28, 25, 23), (33, 28, 35, 24), (18, 18, 17, 14), (29, 17, 31, 13)):
        c.line(x0, y0, x1, y1, "red_cedar", 2)
        c.line(x0 + 1, y0, x1 + 1, y1, "red_cedar", 0)

    blossoms = (
        (26, 8, "large"), (17, 13, "large"), (34, 14, "med"),
        (10, 21, "med"), (24, 21, "large"), (37, 22, "large"),
        (12, 31, "large"), (22, 31, "bud"), (31, 31, "med"), (39, 30, "bud"),
    )
    for cx, yb, kind in blossoms:
        draw_magnolia_chalice(c, cx, yb, kind=kind)

    c.HL(20, 56, 3, "birch_cream", 5)
    c.HL(21, 57, 2, "birch_cream", 3)
    polish_canvas(c, pinhole_max_y=55)
    c.foot_shadow(11, 58, 26, h=2, mat="oak_foliage", t=0)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 3. bd-eco-tree-acacia-bloom (-v2, -v3) — 48x64 (3x4)
# ═══════════════════════════════════════════════════════════════════════════


def build_acacia_bloom_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Wind-arched airy black-locust acacia leaning right with swaying flower racemes & mossy base stone."""
    c = MaterialCanvas(48, 64, ramps)
    pad(c, 11, 55, 26, 4, "moss_olive", 1, notch=15)
    pad(c, 13, 53, 21, 4, "moss_olive", 2, notch=15)
    draw_moss_boulder(c, 12, 53, 8, 5)
    draw_woodland_fern(c, 31, 56, scale=1)

    # Furrowed oak_bark trunk leaning right from x=21 -> x=25 with airy forked boughs
    draw_wood_limb(c, [(21, 56, 3.8), (23, 47, 3.3), (25, 38, 2.9)], mat="oak_bark", top_t=4, seed=13)
    draw_wood_limb(c, [(19, 54, 2.3), (14, 58, 1.6)], mat="oak_bark", top_t=4, seed=15)
    draw_wood_limb(c, [(23, 54, 2.4), (29, 58, 1.7), (34, 58, 1.3)], mat="oak_bark", top_t=4, lit_bias=-1, seed=19)
    c.VL(23, 44, 10, "oak_bark", 0)

    draw_wood_limb(c, [(23, 40, 2.3), (15, 34, 1.9), (9, 29, 1.5)], mat="oak_bark", top_t=4, seed=23)
    draw_wood_limb(c, [(25, 38, 2.4), (22, 26, 2.0), (18, 16, 1.6)], mat="oak_bark", top_t=4, seed=29)
    draw_wood_limb(c, [(26, 38, 2.3), (33, 30, 1.9), (38, 24, 1.5)], mat="oak_bark", top_t=4, lit_bias=-1, seed=33)
    c.line(23, 37, 25, 40, "oak_bark", 0)

    # Tiered airy leaflet clouds peaking right-of-center with overhanging right & left flower shelves
    keyaki_lobe(c, 36, 26, 9, 6, mat="oak_foliage", seed=39, lower_skirt=True)
    keyaki_lobe(c, 11, 28, 9, 5, mat="lush_green", seed=43, lower_skirt=True, accent_mat="moss_olive")
    keyaki_lobe(c, 24, 25, 8, 5, mat="oak_foliage", seed=49, lower_skirt=True)
    keyaki_lobe(c, 33, 16, 9, 5, mat="lush_green", seed=53, sun_crown=False)
    keyaki_lobe(c, 14, 15, 9, 5, mat="lush_green", seed=59, accent_mat="moss_olive")
    keyaki_lobe(c, 26, 11, 10, 5, mat="lush_green", seed=67, accent_mat="moss_olive")

    for px, py, pw, ph, pm, pt in (
        (4, 26, 4, 2, "lush_green", 5),
        (8, 12, 5, 2, "lush_green", 6),
        (20, 6, 6, 3, "lush_green", 6),
        (27, 6, 5, 2, "moss_olive", 5),
        (39, 23, 5, 2, "oak_foliage", 4),
    ):
        pad(c, px, py, pw, ph, pm, pt, notch=3)

    racemes = (
        (11, 17, 7, 1), (19, 15, 7, 1), (28, 14, 7, 1), (35, 19, 6, 1),
        (8, 31, 7, 0), (15, 31, 7, 1), (23, 29, 8, 1), (31, 29, 7, 1), (38, 29, 7, 1),
    )
    for cx, yt, ln, sw in racemes:
        draw_acacia_raceme(c, cx, yt, length=ln, sway=sw)

    polish_canvas(c, pinhole_max_y=55)
    c.foot_shadow(11, 58, 26, h=2, mat="oak_foliage", t=0)
    return c


def build_acacia_bloom_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Low-forked twin-stem woodland acacia with 3 open airy cloud tiers & staggered raceme curtains."""
    c = MaterialCanvas(48, 64, ramps)
    pad(c, 11, 55, 26, 4, "moss_olive", 1, notch=15)
    pad(c, 13, 53, 22, 4, "moss_olive", 2, notch=15)
    draw_woodland_fern(c, 14, 56, scale=1)
    draw_woodland_fern(c, 32, 56, scale=1)

    # Low-forked twin-trunk silhouette opening an airy window through the middle crown
    draw_wood_limb(c, [(24, 56, 4.0), (23, 46, 3.5)], mat="oak_bark", top_t=4, seed=11)
    draw_wood_limb(c, [(21, 54, 2.4), (15, 58, 1.6), (12, 58, 1.3)], mat="oak_bark", top_t=4, seed=17)
    draw_wood_limb(c, [(26, 54, 2.4), (31, 58, 1.7), (35, 58, 1.3)], mat="oak_bark", top_t=4, lit_bias=-1, seed=21)
    c.VL(24, 46, 9, "oak_bark", 0)

    draw_wood_limb(c, [(22, 46, 2.7), (16, 36, 2.2), (11, 27, 1.7)], mat="oak_bark", top_t=4, seed=25)
    draw_wood_limb(c, [(16, 35, 2.0), (15, 21, 1.6)], mat="oak_bark", top_t=4, seed=27)
    draw_wood_limb(c, [(25, 46, 2.7), (31, 36, 2.2), (37, 26, 1.7)], mat="oak_bark", top_t=4, lit_bias=-1, seed=31)
    draw_wood_limb(c, [(30, 35, 2.0), (28, 20, 1.6)], mat="oak_bark", top_t=4, lit_bias=-1, seed=35)

    # Three open cloud tiers with twin upper peaks
    keyaki_lobe(c, 35, 27, 9, 6, mat="oak_foliage", seed=41, lower_skirt=True)
    keyaki_lobe(c, 12, 28, 9, 6, mat="lush_green", seed=45, lower_skirt=True, accent_mat="moss_olive")
    keyaki_lobe(c, 24, 23, 8, 5, mat="oak_foliage", seed=51, lower_skirt=True)
    keyaki_lobe(c, 31, 14, 9, 5, mat="lush_green", seed=57, accent_mat="moss_olive")
    keyaki_lobe(c, 16, 12, 10, 5, mat="lush_green", seed=63, accent_mat="moss_olive")
    keyaki_lobe(c, 25, 10, 9, 5, mat="lush_green", seed=71, accent_mat="moss_olive")

    for px, py, pw, ph, pm, pt in (
        (11, 7, 5, 2, "lush_green", 6),
        (20, 5, 6, 3, "lush_green", 6),
        (33, 10, 5, 2, "moss_olive", 5),
        (5, 25, 4, 2, "lush_green", 5),
        (39, 24, 5, 2, "oak_foliage", 4),
    ):
        pad(c, px, py, pw, ph, pm, pt, notch=3)

    racemes = (
        (13, 15, 7, -1), (21, 14, 7, 0), (29, 16, 7, 0), (36, 17, 6, 1),
        (7, 31, 7, -1), (15, 32, 7, 0), (24, 27, 8, 0), (33, 30, 7, 0), (39, 30, 6, 1),
    )
    for cx, yt, ln, sw in racemes:
        draw_acacia_raceme(c, cx, yt, length=ln, sway=sw)

    polish_canvas(c, pinhole_max_y=55)
    c.foot_shadow(11, 58, 26, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = [
        ("bd-eco-tree-chestnut-burr-v2", "bd_eco_b39/pieces/bd-eco-tree-chestnut-burr.png", build_chestnut_burr_v2),
        ("bd-eco-tree-chestnut-burr-v3", "bd_eco_b39/pieces/bd-eco-tree-chestnut-burr.png", build_chestnut_burr_v3),
        ("bd-eco-tree-magnolia-forest-v2", "bd_eco_b42/pieces/bd-eco-tree-magnolia-forest.png", build_magnolia_forest_v2),
        ("bd-eco-tree-magnolia-forest-v3", "bd_eco_b42/pieces/bd-eco-tree-magnolia-forest.png", build_magnolia_forest_v3),
        ("bd-eco-tree-acacia-bloom-v2", "bd_eco_b42/pieces/bd-eco-tree-acacia-bloom.png", build_acacia_bloom_v2),
        ("bd-eco-tree-acacia-bloom-v3", "bd_eco_b42/pieces/bd-eco-tree-acacia-bloom.png", build_acacia_bloom_v3),
    ]
    for sprite_id, base_rel, builder in targets:
        out_path = OUT_DIR / f"{sprite_id}.png"
        mc = builder(ramps)
        save_variant_with_cell_mask(mc, base_rel, out_path)
        print(f"Wrote {out_path} ({mc.w}x{mc.h})")


if __name__ == "__main__":
    main()
