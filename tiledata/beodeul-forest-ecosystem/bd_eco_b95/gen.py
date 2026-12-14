#!/usr/bin/env python3
"""Beodeul Great Forest variant micro-batch bd_eco_b95 generator (6 woodland tree variants: v2 & v3).

Targets:
  - bd-eco-tree-sapling-bushy-v2,  bd-eco-tree-sapling-bushy-v3  (32x32, 2x2 cells; empty: none)
  - bd-eco-tree-forked-twin-v2,    bd-eco-tree-forked-twin-v3    (64x64, 4x4 cells; empty: (0,3),(3,3))
  - bd-eco-tree-weeping-willow-v2, bd-eco-tree-weeping-willow-v3 (64x64, 4x4 cells; empty: none)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

ECO_ROOT = REPO_ROOT / "tiledata/beodeul-forest-ecosystem"
PALETTE_PATH = ECO_ROOT / "palette_beodeul_ecosystem_v2.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Draw a chunky 2-6px stepped pixel tuft pad with optional corner notches."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if (notch & 1) and dx == 0 and dy == 0:
                    continue
                if (notch & 2) and dx == w - 1 and dy == 0:
                    continue
                if (notch & 4) and dx == 0 and dy == h - 1:
                    continue
                if (notch & 8) and dx == w - 1 and dy == h - 1:
                    continue
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h:
                c.P(px, py, mat, t)


def paint_tuft(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    mat: str,
    t: int,
    shape: int = 0,
) -> None:
    """Paint a crisp 2-6px stepped pixel leaf/moss cluster (no 1px speckles, no smooth circles)."""
    x0 = cx - w // 2
    y0 = cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            px, py = x0 + dx, y0 + dy
            if 0 <= px < mc.w and 0 <= py < mc.h:
                mc.P(px, py, mat, t)


def oak_lobe_compact(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    mat: str = "oak_foliage",
    bright_crown: bool = True,
    deep_base: bool = True,
    variant: int = 0,
) -> None:
    """Sculpt a compact 3/4 broadleaf sapling lobe from stepped 2-5px Keyaki tufts (45-deg top-left sun)."""
    if deep_base:
        pad(c, x + w // 4, y + h - 3, max(3, w - w // 4 - 1), 3, mat, 0, notch=12)
        pad(c, x + w - 4, y + h // 3, 4, max(3, h - h // 3 - 1), mat, 0, notch=10)
    pad(c, x + 2, y + h - 4, max(4, w - 4), 3, mat, 1, notch=12)
    pad(c, x + w - 5, y + 2, 4, max(3, h - 4), mat, 1, notch=10)

    pad(c, x + 1, y + h // 2, max(4, w - 3), max(3, h // 2 - 1), mat, 2, notch=15)
    pad(c, x + w // 2, y + 1, max(3, w // 2 - 1), max(3, h - 3), mat, 2, notch=11)

    pad(c, x + 1, y + 1, max(4, w - 3), max(3, h - 4), mat, 3, notch=15)
    pad(c, x, y + 2 + (variant % 2), 3, max(2, h // 2 - 1), mat, 3, notch=5)
    pad(c, x + w - 3, y + 2, 2, max(2, h // 3), mat, 2, notch=2)
    if w >= 10:
        pad(c, x + w // 2 + 1, y + h // 2, 3, 2, mat, 1, notch=0)
        pad(c, x + w // 3, y + h // 2 + 1, 3, 2, mat, 2, notch=0)

    tw = max(3, (w * 3) // 5)
    th = max(2, (h * 3) // 5)
    pad(c, x + 1, y, tw, max(2, th - 1), mat, 4, notch=3)
    pad(c, x, y + 1, max(3, tw - 1), max(2, th - 1), mat, 4, notch=5)
    if w >= 9:
        pad(c, x + tw, y + 2 + (variant % 2), max(2, w - tw - 3), 2, mat, 4, notch=0)

    if bright_crown:
        cw = max(2, min(5, w // 3 + 1))
        pad(c, x + 2, y, cw, 2, mat, 5, notch=1)
        if w >= 9 and h >= 7:
            pad(c, x + 1, y + 2, max(2, cw - 1), 2, mat, 5, notch=0)
        if w >= 12:
            pad(c, x + 2 + cw + 1, y + 1, 3, 2, mat, 5, notch=0)


def bark_stem_slices(
    c: MaterialCanvas,
    pts: list[tuple[int, int, int]],
    *,
    mat: str = "oak_bark",
    lit_left: bool = True,
) -> None:
    """Draw a crisp >=3px 3/4 sapling trunk/root from `(x_left, y, width)` slices."""
    for idx, (x, y, w) in enumerate(pts):
        for dx in range(w):
            if dx == 0:
                t = 3 if (lit_left and idx % 4 != 3) else 2
            elif dx == w - 1:
                t = 0
            elif dx == 1 and w >= 4:
                t = 2 if (idx % 3 != 0) else 3
            else:
                t = 1 if (dx >= w // 2) else 2
            c.P(x + dx, y, mat, t)


def draw_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    lit_bias: int = 0,
    dark_right: bool = True,
) -> None:
    """Sculpt a chunky 3/4 tapered trunk/bough/root segment (>=2-8px wide) with bark planes."""
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
        for s in range(steps + 1):
            u = s / steps
            cx = x0 + (x1 - x0) * u
            cy = y0 + (y1 - y0) * u
            rad = r0 + (r1 - r0) * u
            ix0 = int(math.floor(cx - rad))
            ix1 = int(math.ceil(cx + rad))
            iy0 = int(math.floor(cy - rad * 0.65))
            iy1 = int(math.ceil(cy + rad * 0.65))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                if not (0 <= py < mc.h):
                    continue
                for px in range(ix0, ix1 + 1):
                    if not (0 <= px < mc.w):
                        continue
                    nx = (px - cx) / max(1.0, rad)
                    ny = (py - cy) / max(0.8, rad * 0.7)
                    if nx * nx + ny * ny > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py // 4) + (px // 2)) % 3
                    if rel < 0.30:
                        tone = 3 + lit_bias
                    elif rel < 0.62:
                        tone = (3 if plate == 0 and rel < 0.46 else 2) + lit_bias
                    elif rel < 0.84:
                        tone = 1 + min(0, lit_bias)
                    else:
                        tone = 0 if dark_right else 1
                    mc.P(px, py, mat, max(0, min(3, tone)))


def sculpt_canopy_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    seed: int,
    tone_shift: int = 0,
    crevice_top: bool = False,
    sun_crown: bool = True,
    mat: str = "oak_foliage",
    clip_box: tuple[int, int, int, int] | None = None,
) -> None:
    """Sculpt a 3D stepped Keyaki/Oak foliage lobe from deeply-overlapped leaf-tuft masses."""
    x_min, y_min, x_max, y_max = clip_box if clip_box is not None else (1, 1, mc.w - 2, mc.h - 2)
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-2, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2 + 1, -ry // 2 + 2, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, rx - 1, ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, ry - 1),
        (rx // 2 - 1, ry // 2 - 1, rx, ry - 1),
        (-rx + 3, -1, 6, ry),
        (rx - 3, 1, 6, ry),
        (-2, -ry + 2, rx, 5),
        (1, ry - 2, rx, 5),
    ]
    lobe_pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 5) % 3) - 1 if idx >= 2 else 0
        bx = cx + ox + jx - bw // 2
        by = cy + oy - bh // 2
        eff_w = max(4, bw)
        eff_h = max(3, bh)
        for dy in range(eff_h):
            for dx in range(eff_w):
                if (dy == 0 or dy == eff_h - 1) and (dx == 0 or dx == eff_w - 1):
                    continue
                if eff_w >= 7 and (dy == 0 or dy == eff_h - 1) and (dx == 1 or dx == eff_w - 2):
                    continue
                px, py = bx + dx, by + dy
                if x_min <= px <= x_max and y_min <= py <= y_max:
                    lobe_pts.add((px, py))

    if not lobe_pts:
        return

    ordered_pts = sorted(lobe_pts)
    if crevice_top:
        for (px, py) in ordered_pts:
            if (px, py - 1) not in lobe_pts and mc.on(px, py - 1):
                g = mc.get(px, py - 1)
                if g and g[0] == mat:
                    drop = 1 if g[1] >= 4 else 2
                    mc.P(px, py - 1, mat, max(1, g[1] - drop))
            if (px - 1, py) not in lobe_pts and mc.on(px - 1, py) and py > cy - 1:
                g = mc.get(px - 1, py)
                if g and g[0] == mat:
                    mc.P(px - 1, py, mat, max(1, g[1] - 1))

    for (px, py) in ordered_pts:
        qx = (px // 3) * 3 + 1
        qy = (py // 2) * 2 + 1
        nx = (qx - cx) / max(1.0, float(rx))
        ny = (qy - cy) / max(1.0, float(ry))
        jag = (((px + seed) // 3) * 2 + (py // 3)) % 3
        shelf = (jag - 1) * 0.16
        score = -0.58 * nx - 0.80 * ny + shelf
        if score > 0.56:
            t = 5 if sun_crown else 4
        elif score > 0.16:
            t = 4
        elif score > -0.22:
            t = 3
        elif score > -0.58:
            t = 2
        else:
            t = 1
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 17, scale=3, amt=0.26)
        tone = max(1, min(5, ct))

        is_bot = (px, py + 1) not in lobe_pts
        is_rt = (px + 1, py) not in lobe_pts
        is_top = (px, py - 1) not in lobe_pts
        is_lf = (px - 1, py) not in lobe_pts
        if (is_bot and ny > 0.30) or (is_rt and nx > 0.38 and ny > -0.05):
            tone = 0 if (ny > 0.62 or (nx > 0.62 and ny > 0.25)) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.20 and ny <= 0.20:
            tone = max(tone, 4 if sun_crown else 3)
        mc.P(px, py, mat, tone)

    tuft_specs = [
        (-rx // 2 + 2, -ry // 2 + 1, 6, 3, min(5, 5 + tone_shift)),
        (-1, -ry // 2, 6, 3, min(5, 5 + tone_shift)),
        (-rx // 2, 0, 6, 3, max(3, min(5, 4 + tone_shift))),
        (2, -2, 6, 3, max(3, min(5, 4 + tone_shift))),
        (-2, 3, 6, 3, max(2, min(4, 3 + tone_shift))),
        (rx // 2 - 1, 2, 5, 3, max(1, min(3, 2 + tone_shift))),
        (1, ry // 2 + 1, 6, 3, max(1, min(2, 1 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tuft_specs):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in lobe_pts and x_min + 2 <= tx <= x_max - 2 and y_min + 1 <= ty <= y_max - 1:
            paint_tuft(mc, tx, ty, tw, th, mat, tt, shape=seed + idx)
            if 2 <= tt <= 4 and (tx + 1, ty + 2) in lobe_pts and ty + 2 <= y_max - 1:
                paint_tuft(mc, tx + 1, ty + 2, 4, 2, mat, max(1, tt - 1), shape=idx)


def draw_willow_drape(
    mc: MaterialCanvas,
    x_top: int,
    y_top: int,
    width: int,
    length: int,
    *,
    sway: float,
    top_tone: int,
    bot_tone: int,
    seed: int,
    crevice_left: bool = False,
    dark_right: bool = False,
    mat: str = "oak_foliage",
) -> None:
    """Sculpt a flowing 4-6px wide cascading willow frond curtain (vertical leaf ribbons, zero ladder rungs)."""
    for dy in range(length):
        v = dy / max(1.0, float(length))
        shift_x = int(round(sway * (v ** 1.4)))
        cur_w = width if dy < length - 5 else max(2, width - (dy - (length - 6)) // 2)
        x0 = x_top + shift_x
        py = y_top + dy
        if not (0 <= py < mc.h):
            continue
        grad_tone = round(top_tone + (bot_tone - top_tone) * v)
        for dx in range(cur_w):
            px = x0 + dx
            if not (0 <= px < mc.w):
                continue
            ribbon_phase = (dy + dx * 5 + seed * 3) % 11
            rib_dt = 1 if (ribbon_phase < 4 and dx < cur_w - 1 and v < 0.72) else (-1 if ribbon_phase in (7, 8) else 0)
            tone = grad_tone + rib_dt
            if dx == 0 and crevice_left and dy > 3:
                tone = min(tone, max(0 if bot_tone <= 1 else 1, grad_tone - 1))
            elif dx == 0 and top_tone >= 4 and v < 0.55:
                tone = min(5, tone + 1)
            if dx == cur_w - 1 and (dark_right or cur_w >= 4):
                tone = max(0 if (dark_right and v > 0.45) else 1, tone - 1)
            mc.P(px, py, mat, max(0, min(5, tone)))


def draw_mossy_stone(mc: MaterialCanvas, x: int, y: int, w: int = 5, h: int = 3) -> None:
    """Sculpt a 3/4 woodland slate stone with mossy cap nestled beside tree roots."""
    mc.R(x, y + 1, w, h - 1, "slate_stone", 1)
    mc.R(x, y, w - 1, h - 1, "slate_stone", 2)
    mc.R(x + 1, y, max(2, w - 3), 1, "slate_stone", 3)
    mc.R(x + w - 1, y + 1, 1, h - 1, "slate_stone", 0)
    mc.R(x, y, 2, 1, "oak_foliage", 4)


def fill_tiny_pinholes(mc: MaterialCanvas, max_y: int = 54) -> None:
    """Close accidental 1px interior transparent pinholes surrounded by opaque foliage/bark."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(mc.h - 1, max_y)):
            for x in range(1, mc.w - 1):
                if mc.on(x, y):
                    continue
                nbs = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [g for g in nbs if g is not None]
                if len(valid) >= 3:
                    best = max(sorted(set(valid)), key=valid.count)
                    fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            mc.P(x, y, mat, t)


def clean_isolated_speckles(mc: MaterialCanvas) -> None:
    """Eliminate accidental 1px single-tone confetti while preserving >=2px crisp clusters."""
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                nbs: list[tuple[str, int]] = []
                same = 0
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    g = mc.get(x + ox, y + oy)
                    if g is not None:
                        nbs.append(g)
                        if g == cur:
                            same += 1
                if same == 0 and len(nbs) >= 3:
                    best = max(sorted(set(nbs)), key=nbs.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def save_with_base_cell_mask(mc: MaterialCanvas, base_png: Path, out_png: Path) -> None:
    """Enforce `fitsWhereBaseFits`: clear every 16x16 cell that is 100% transparent in `basePng`."""
    base_im = Image.open(base_png).convert("RGBA")
    im = mc.to_image()
    if im.size != base_im.size:
        raise ValueError(f"Size mismatch for {out_png.name}: got {im.size}, expected {base_im.size}")
    w, h = im.size
    base_px = base_im.load()
    out_px = im.load()

    for cy in range(h // 16):
        for cx in range(w // 16):
            base_has_alpha = False
            for dy in range(16):
                for dx in range(16):
                    if base_px[cx * 16 + dx, cy * 16 + dy][3] > 0:
                        base_has_alpha = True
                        break
                if base_has_alpha:
                    break
            if not base_has_alpha:
                for dy in range(16):
                    for dx in range(16):
                        out_px[cx * 16 + dx, cy * 16 + dy] = (0, 0, 0, 0)
            else:
                out_has_alpha = any(
                    out_px[cx * 16 + dx, cy * 16 + dy][3] > 0
                    for dy in range(16)
                    for dx in range(16)
                )
                if not out_has_alpha:
                    raise RuntimeError(
                        f"{out_png.name}: occupied base cell ({cx},{cy}) became empty in variant"
                    )

    out_png.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_png)


# ─────────────────────────────────────────────────────────────────────────────
# 1. bd-eco-tree-sapling-bushy (32x32, 2x2 cells; all 4 cells occupied)
# ─────────────────────────────────────────────────────────────────────────────


def build_sapling_bushy_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (32x32): Opposite lean — right-rooted stem leaning left with low left twig & taller right-center crown."""
    c = MaterialCanvas(32, 32, ramps)

    # Ground root-shadow + right-side moss & small stone (opposite of basePng's left moss pad)
    pad(c, 9, 28, 16, 2, "oak_foliage", 0, notch=15)
    pad(c, 19, 26, 7, 3, "oak_foliage", 2, notch=3)
    pad(c, 20, 26, 4, 2, "oak_foliage", 4, notch=1)
    draw_mossy_stone(c, 8, 27, w=4, h=2)

    # Stem rooted slightly right (x=15..20) leaning left up into crown, with low left branch fork (opposite of basePng!)
    stem_slices = [
        (13, 18, 4),
        (14, 19, 4),
        (14, 20, 5),
        (15, 21, 5),
        (15, 22, 5),
        (15, 23, 5),
        (14, 24, 6),
        (13, 25, 8),
        (12, 26, 10),
        (11, 27, 11),
        (14, 28, 5),
    ]
    bark_stem_slices(c, stem_slices)
    # Visible low left branch fork reaching toward the low left foliage lobe
    bark_stem_slices(c, [(9, 19, 3), (10, 20, 3), (12, 21, 3)], lit_left=True)

    # Back-right shaded leaf cluster + taller upper-center/right crown + low bushy left lobe
    oak_lobe_compact(c, 16, 9, 13, 10, bright_crown=False, deep_base=True, variant=1)
    oak_lobe_compact(c, 9, 2, 16, 12, bright_crown=True, deep_base=True, variant=0)
    oak_lobe_compact(c, 3, 10, 13, 10, bright_crown=True, deep_base=True, variant=1)

    # Crisp 45-deg top-left crown highlight tufts (zero dark border on top-left!)
    pad(c, 11, 2, 5, 2, "oak_foliage", 5, notch=1)
    pad(c, 5, 10, 4, 2, "oak_foliage", 5, notch=1)

    fill_tiny_pinholes(c, max_y=22)
    clean_isolated_speckles(c)
    return c


def build_sapling_bushy_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (32x32): Vigorous Y-forked tri-lobed young woodland sapling with mossy collar."""
    c = MaterialCanvas(32, 32, ramps)

    # Compact mossy root mound at base
    pad(c, 7, 28, 17, 2, "oak_foliage", 0, notch=15)
    pad(c, 6, 26, 6, 3, "oak_foliage", 3, notch=3)
    pad(c, 7, 26, 4, 2, "oak_foliage", 4, notch=1)
    pad(c, 19, 27, 5, 2, "oak_foliage", 2, notch=2)

    # Short sturdy trunk splitting into a clear Y-fork at y=18..21
    bark_stem_slices(
        c,
        [
            (13, 21, 5),
            (13, 22, 5),
            (13, 23, 5),
            (12, 24, 7),
            (11, 25, 9),
            (10, 26, 11),
            (12, 27, 7),
        ],
    )
    # Left & right Y-forked young limbs
    bark_stem_slices(c, [(10, 18, 3), (11, 19, 3), (12, 20, 3)], lit_left=True)
    bark_stem_slices(c, [(18, 18, 3), (17, 19, 3), (16, 20, 3)], lit_left=False)

    # Shaded rear filler lobe + three distinct overlapping stepped tuft lobes (zero central pinhole!)
    oak_lobe_compact(c, 10, 8, 12, 9, bright_crown=False, deep_base=True, variant=1)
    oak_lobe_compact(c, 16, 7, 13, 11, bright_crown=True, deep_base=True, variant=0)
    oak_lobe_compact(c, 3, 9, 12, 10, bright_crown=True, deep_base=True, variant=1)
    oak_lobe_compact(c, 8, 2, 13, 10, bright_crown=True, deep_base=False, variant=0)
    # Under-canopy crevice shadow above the Y-fork
    pad(c, 12, 16, 7, 2, "oak_foliage", 0, notch=0)

    pad(c, 10, 2, 5, 2, "oak_foliage", 5, notch=1)
    pad(c, 5, 9, 4, 2, "oak_foliage", 5, notch=1)
    pad(c, 18, 7, 4, 2, "oak_foliage", 5, notch=1)

    fill_tiny_pinholes(c, max_y=22)
    clean_isolated_speckles(c)
    return c


# ─────────────────────────────────────────────────────────────────────────────
# 2. bd-eco-tree-forked-twin (64x64, 4x4 cells; empty: (0,3) & (3,3))
#    -> y=48..63 strictly inside 16<=x<=47
# ─────────────────────────────────────────────────────────────────────────────


def build_forked_twin_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (64x64): Reversed twin hierarchy — taller dominant right-center sunlit crown & wide low-angled left trunk."""
    mc = MaterialCanvas(64, 64, ramps)

    # Shaded rear canopy lobe bridging behind the fork
    sculpt_canopy_lobe(mc, 29, 22, 10, 7, seed=15, tone_shift=-1, sun_crown=False, clip_box=(3, 5, 60, 45))

    # Gnarled base collar & roots strictly inside 17<=x<=46 for y>=48
    draw_limb(mc, [(31, 58, 5.1), (31, 51, 4.9)])
    draw_limb(mc, [(28, 55, 3.2), (22, 59, 2.4), (18, 60, 1.6)])
    draw_limb(mc, [(34, 55, 3.2), (40, 59, 2.4), (45, 60, 1.6)], lit_bias=-1)

    # Low wide-angled LEFT trunk supporting a lower left canopy shelf
    draw_limb(
        mc,
        [
            (28, 50, 3.8),
            (22, 43, 3.4),
            (16, 37, 3.0),
            (13, 31, 2.6),
        ],
    )
    draw_limb(mc, [(18, 38, 2.3), (23, 31, 1.9)])
    draw_limb(mc, [(15, 35, 2.3), (9, 30, 1.9)])

    # Dominant taller RIGHT trunk ascending steeply to the high right-center sunlit dome
    draw_limb(
        mc,
        [
            (33, 50, 4.3),
            (37, 41, 3.8),
            (40, 32, 3.4),
            (42, 23, 3.0),
        ],
        lit_bias=0,
    )
    draw_limb(mc, [(39, 32, 2.5), (33, 24, 2.1)])
    draw_limb(mc, [(42, 27, 2.5), (49, 22, 2.0)], lit_bias=-1)

    # Inner V-saddle shadow + mossy stone at right root (opposite of basePng's left moss pad)
    mc.R(30, 47, 3, 4, "oak_bark", 0)
    draw_mossy_stone(mc, 37, 57, w=6, h=3)
    paint_tuft(mc, 34, 58, 5, 2, "oak_foliage", 3, shape=1)

    # Lower, wide-spreading left dome (peaking at y=13..15 in cell (0,0) while 8px lower than right crown; y<=43 so (0,3) is untouched)
    sculpt_canopy_lobe(mc, 14, 20, 10, 7, seed=53, crevice_top=True, sun_crown=True, clip_box=(3, 12, 32, 43))
    sculpt_canopy_lobe(mc, 10, 29, 8, 6, seed=59, crevice_top=True, sun_crown=True, clip_box=(3, 18, 28, 43))
    sculpt_canopy_lobe(mc, 20, 29, 8, 6, seed=65, tone_shift=-1, crevice_top=True, sun_crown=False, clip_box=(8, 18, 32, 43))

    # Taller primary right-center dome (still strictly lit from 45-deg top-left! y<=43 so cell (3,3) is untouched)
    sculpt_canopy_lobe(mc, 40, 12, 12, 7, seed=71, crevice_top=True, sun_crown=True, clip_box=(24, 5, 58, 38))
    sculpt_canopy_lobe(mc, 32, 18, 9, 7, seed=77, crevice_top=True, sun_crown=True, clip_box=(20, 7, 56, 38))
    sculpt_canopy_lobe(mc, 49, 19, 10, 7, seed=83, crevice_top=True, sun_crown=True, clip_box=(32, 8, 60, 40))
    sculpt_canopy_lobe(mc, 41, 22, 10, 7, seed=89, crevice_top=True, sun_crown=True, clip_box=(26, 10, 58, 40))
    sculpt_canopy_lobe(mc, 51, 27, 9, 6, seed=95, tone_shift=-1, crevice_top=True, sun_crown=False, clip_box=(36, 16, 60, 42))

    # Interior bark bough glimpses
    mc.R(15, 30, 2, 2, "oak_bark", 2)
    mc.R(16, 31, 2, 2, "oak_bark", 0)
    mc.R(41, 22, 2, 2, "oak_bark", 2)
    mc.R(42, 23, 2, 2, "oak_bark", 0)

    for tx, ty, tw, th in ((36, 8, 6, 3), (43, 9, 5, 3), (29, 14, 6, 3), (11, 15, 6, 3), (7, 25, 5, 3)):
        paint_tuft(mc, tx, ty, tw, th, "oak_foliage", 5, shape=tx + ty)

    fill_tiny_pinholes(mc, max_y=45)
    clean_isolated_speckles(mc)
    mc.foot_shadow(18, 60, 27, h=2, mat="oak_foliage", t=0)
    return mc


def build_forked_twin_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (64x64): Wide U/lyre-curved twin trunks framing a central sky window under a 3-dome crown."""
    mc = MaterialCanvas(64, 64, ramps)

    # Low wide U-shaped twin bifurcation inside 17<=x<=46 for y>=48
    draw_limb(mc, [(31, 58, 5.4), (31, 53, 5.2)])
    draw_limb(mc, [(27, 56, 3.2), (21, 59, 2.4), (18, 60, 1.6)])
    draw_limb(mc, [(35, 56, 3.2), (41, 59, 2.4), (45, 60, 1.6)], lit_bias=-1)

    # Left lyre arm curving outward then upward
    draw_limb(
        mc,
        [
            (27, 53, 3.9),
            (20, 46, 3.5),
            (18, 37, 3.2),
            (20, 28, 2.8),
        ],
    )
    draw_limb(mc, [(18, 36, 2.4), (12, 29, 2.0)])
    # Right lyre arm curving wide right then upward (framing open sky window x=24..39, y=31..49)
    draw_limb(
        mc,
        [
            (35, 53, 3.9),
            (42, 46, 3.5),
            (45, 37, 3.1),
            (44, 28, 2.8),
        ],
        lit_bias=-1,
    )
    draw_limb(mc, [(45, 36, 2.4), (51, 30, 2.0)], lit_bias=-1)

    mc.R(29, 51, 4, 3, "oak_bark", 0)
    paint_tuft(mc, 29, 58, 7, 3, "oak_foliage", 3, shape=2)
    paint_tuft(mc, 28, 57, 5, 2, "oak_foliage", 4, shape=1)

    # Shaded rear bridge cushions + three distinct overlapping canopy domes
    sculpt_canopy_lobe(mc, 23, 17, 9, 6, seed=99, tone_shift=-1, sun_crown=False, clip_box=(10, 7, 38, 30))
    sculpt_canopy_lobe(mc, 39, 18, 9, 6, seed=101, tone_shift=-1, sun_crown=False, clip_box=(26, 8, 52, 31))
    sculpt_canopy_lobe(mc, 31, 12, 11, 7, seed=103, crevice_top=True, sun_crown=True, clip_box=(14, 5, 50, 28))
    sculpt_canopy_lobe(mc, 16, 18, 11, 7, seed=109, crevice_top=True, sun_crown=True, clip_box=(3, 8, 30, 42))
    sculpt_canopy_lobe(mc, 12, 26, 9, 6, seed=115, tone_shift=-1, crevice_top=True, sun_crown=False, clip_box=(3, 16, 26, 43))
    sculpt_canopy_lobe(mc, 47, 20, 11, 7, seed=121, crevice_top=True, sun_crown=True, clip_box=(34, 10, 60, 43))
    sculpt_canopy_lobe(mc, 50, 29, 9, 7, seed=127, tone_shift=-1, crevice_top=True, sun_crown=False, clip_box=(37, 18, 60, 44))
    sculpt_canopy_lobe(mc, 42, 26, 8, 6, seed=133, crevice_top=True, sun_crown=True, clip_box=(33, 16, 58, 42))

    mc.R(18, 27, 2, 2, "oak_bark", 2)
    mc.R(45, 28, 2, 2, "oak_bark", 1)

    for tx, ty, tw, th in ((27, 8, 6, 3), (34, 9, 5, 3), (12, 14, 6, 3), (19, 15, 5, 3), (44, 16, 6, 3)):
        paint_tuft(mc, tx, ty, tw, th, "oak_foliage", 5, shape=tx)

    fill_tiny_pinholes(mc, max_y=45)
    clean_isolated_speckles(mc)
    mc.foot_shadow(18, 60, 27, h=2, mat="oak_foliage", t=0)
    return mc


# ─────────────────────────────────────────────────────────────────────────────
# 3. bd-eco-tree-weeping-willow (64x64, 4x4 cells; all 16 cells occupied)
# ─────────────────────────────────────────────────────────────────────────────


def build_weeping_willow_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (64x64): Leaning waterside willow with wind-swept rightward drapes & waterside mossy boulder."""
    mc = MaterialCanvas(64, 64, ramps)

    # 1. Deep shaded interior back-curtain drapes behind leaning trunk
    back_drapes = [
        (10, 22, 6, 27, 0.4, 2, 1, 3),
        (16, 23, 6, 26, 0.7, 2, 0, 5),
        (22, 24, 6, 22, 1.0, 1, 0, 7),
        (35, 23, 6, 25, 1.4, 1, 0, 9),
        (41, 22, 6, 28, 1.8, 1, 0, 11),
        (47, 22, 6, 28, 2.2, 1, 0, 13),
    ]
    for x0, y0, w, ln, sw, tt, bt, sd in back_drapes:
        draw_willow_drape(mc, x0, y0, w, ln, sway=sw, top_tone=tt, bot_tone=bt, seed=sd, dark_right=True)

    # 2. Left-rooted gnarled trunk leaning rightward before throwing asymmetric arched boughs
    draw_limb(mc, [(24, 55, 3.2), (18, 59, 2.4), (14, 60, 1.6)])
    draw_limb(mc, [(29, 55, 3.0), (35, 58, 2.4), (41, 59, 1.6)], lit_bias=-1)
    draw_limb(
        mc,
        [
            (26, 58, 5.1),
            (27, 50, 4.6),
            (30, 42, 4.3),
            (32, 34, 3.9),
            (31, 26, 3.4),
        ],
    )
    draw_limb(mc, [(30, 35, 3.1), (22, 27, 2.5), (15, 21, 2.0)])
    draw_limb(mc, [(32, 31, 2.9), (28, 20, 2.4), (25, 14, 1.9)])
    draw_limb(mc, [(33, 33, 3.1), (42, 26, 2.6), (49, 21, 2.0)], lit_bias=-1)

    mc.R(29, 43, 3, 4, "oak_bark", 0)
    draw_mossy_stone(mc, 36, 56, w=7, h=3)
    paint_tuft(mc, 20, 58, 5, 2, "oak_foliage", 4, shape=1)

    # 3. Asymmetric upper crown (higher left-center dome peaking at y=5, sweeping right shoulder into cell (3,0))
    sculpt_canopy_lobe(mc, 24, 11, 13, 7, seed=17, sun_crown=True)
    sculpt_canopy_lobe(mc, 14, 16, 10, 7, seed=23, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 38, 14, 12, 7, seed=29, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 48, 19, 10, 7, seed=37, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_canopy_lobe(mc, 31, 18, 11, 6, seed=41, crevice_top=True, sun_crown=True)

    # 4. Gently rightward-sweeping foreground curtain bundles (occupying (0,3) & (3,3) naturally)
    front_drapes = [
        (4, 18, 5, 32, 0.5, 5, 3, 12, False, False),
        (9, 17, 5, 34, 0.8, 5, 2, 14, True, False),
        (14, 18, 6, 31, 1.0, 4, 2, 16, True, False),
        (20, 19, 5, 24, 1.1, 4, 1, 18, True, True),
        # Open arched central valance revealing the rightward-leaning trunk & fork
        (25, 18, 5, 14, 0.8, 4, 2, 20, True, False),
        (30, 18, 5, 12, 0.9, 4, 3, 22, False, False),
        (35, 19, 5, 16, 1.2, 3, 2, 24, True, True),
        # Long trailing right-bank curtains cascading down to y=53..55
        (40, 19, 6, 30, 1.5, 3, 1, 26, True, True),
        (45, 19, 6, 34, 1.8, 3, 1, 28, True, True),
        (50, 20, 5, 34, 2.0, 2, 0, 30, True, True),
        (54, 22, 5, 28, 2.2, 2, 0, 32, True, True),
    ]
    for x0, y0, w, ln, sw, tt, bt, sd, cl, dr in front_drapes:
        draw_willow_drape(
            mc,
            x0,
            y0,
            w,
            ln,
            sway=sw,
            top_tone=tt,
            bot_tone=bt,
            seed=sd,
            crevice_left=cl,
            dark_right=dr,
        )

    for tx, ty, tw, th in ((18, 7, 6, 3), (25, 6, 6, 3), (10, 12, 5, 3), (6, 16, 5, 3), (35, 10, 5, 3)):
        paint_tuft(mc, tx, ty, tw, th, "oak_foliage", 5, shape=tx)

    fill_tiny_pinholes(mc, max_y=54)
    clean_isolated_speckles(mc)
    mc.foot_shadow(15, 59, 28, h=2, mat="oak_foliage", t=0)
    return mc


def build_weeping_willow_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (64x64): Ancient twin-bell split willow with low Y-forked bole & double-tier waterfall curtains."""
    mc = MaterialCanvas(64, 64, ramps)

    # 1. Shaded interior back drapes (seamless hollow willow bell behind Y-fork)
    back_drapes = [
        (10, 23, 7, 27, -1.0, 2, 1, 2),
        (17, 24, 6, 25, -0.5, 2, 0, 4),
        (27, 25, 7, 22, 0.0, 1, 0, 6),
        (34, 24, 7, 22, 0.3, 1, 0, 7),
        (40, 24, 6, 26, 0.8, 1, 0, 8),
        (46, 23, 6, 28, 1.3, 1, 0, 10),
    ]
    for x0, y0, w, ln, sw, tt, bt, sd in back_drapes:
        draw_willow_drape(mc, x0, y0, w, ln, sway=sw, top_tone=tt, bot_tone=bt, seed=sd, dark_right=True)

    # 2. Squat ancient trunk splitting low into two visible Y-forked willow boles
    draw_limb(mc, [(32, 58, 5.5), (32, 50, 5.1), (32, 43, 4.8)])
    draw_limb(mc, [(28, 55, 3.4), (21, 59, 2.5), (16, 60, 1.6)])
    draw_limb(mc, [(36, 55, 3.4), (43, 59, 2.5), (48, 60, 1.6)], lit_bias=-1)
    # Left & right heavy Y-fork limbs
    draw_limb(mc, [(29, 43, 3.5), (23, 33, 3.0), (17, 23, 2.4)])
    draw_limb(mc, [(35, 43, 3.5), (41, 33, 3.0), (47, 23, 2.4)], lit_bias=-1)

    mc.R(31, 47, 3, 5, "oak_bark", 0)
    paint_tuft(mc, 22, 57, 6, 3, "oak_foliage", 3, shape=1)
    paint_tuft(mc, 21, 56, 4, 2, "oak_foliage", 4, shape=2)
    paint_tuft(mc, 41, 58, 5, 2, "oak_foliage", 2, shape=0)

    # 3. Twin-bell upper willow crown (distinct central saddle dip at x=31 between left & right bells)
    sculpt_canopy_lobe(mc, 19, 12, 12, 7, seed=51, sun_crown=True)
    sculpt_canopy_lobe(mc, 12, 18, 9, 6, seed=57, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 44, 13, 12, 7, seed=63, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 51, 19, 9, 6, seed=69, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_canopy_lobe(mc, 32, 16, 10, 6, seed=75, crevice_top=True, sun_crown=True)

    # 4. Double-tier waterfall curtains: long outer bells + shorter central bridge exposing the Y-fork cavern
    front_drapes = [
        (4, 19, 6, 31, -1.1, 5, 3, 31, False, False),
        (9, 17, 6, 35, -0.9, 5, 2, 33, True, False),
        (15, 18, 5, 32, -0.5, 4, 2, 35, True, False),
        (20, 19, 5, 21, -0.2, 4, 1, 37, True, True),
        # Central short upper valance over the Y-fork cavern
        (25, 19, 5, 12, 0.0, 4, 2, 39, True, False),
        (30, 20, 5, 14, 0.0, 3, 2, 41, True, True),
        (35, 19, 5, 12, 0.2, 3, 2, 43, True, True),
        # Right willow bell waterfall curtains
        (40, 19, 5, 22, 0.5, 4, 1, 45, False, True),
        (45, 18, 6, 33, 0.9, 3, 1, 47, True, True),
        (50, 18, 5, 35, 1.3, 2, 0, 49, True, True),
        (54, 20, 5, 30, 1.5, 2, 0, 51, True, True),
    ]
    for x0, y0, w, ln, sw, tt, bt, sd, cl, dr in front_drapes:
        draw_willow_drape(
            mc,
            x0,
            y0,
            w,
            ln,
            sway=sw,
            top_tone=tt,
            bot_tone=bt,
            seed=sd,
            crevice_left=cl,
            dark_right=dr,
        )

    # Upper tier bright overlapping shoulder tufts creating distinct 2-tier waterfall step
    for tx, ty, tw, th in (
        (15, 7, 6, 3),
        (22, 8, 5, 3),
        (8, 14, 5, 3),
        (40, 9, 6, 3),
        (46, 10, 5, 3),
        (12, 26, 5, 3),
    ):
        paint_tuft(mc, tx, ty, tw, th, "oak_foliage", 5, shape=tx + ty)
    paint_tuft(mc, 47, 27, 5, 3, "oak_foliage", 4, shape=3)

    fill_tiny_pinholes(mc, max_y=54)
    clean_isolated_speckles(mc)
    mc.foot_shadow(17, 60, 31, h=2, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    specs = [
        (
            "bd-eco-tree-sapling-bushy-v2",
            "bd_eco_b01/pieces/bd-eco-tree-sapling-bushy.png",
            build_sapling_bushy_v2,
        ),
        (
            "bd-eco-tree-sapling-bushy-v3",
            "bd_eco_b01/pieces/bd-eco-tree-sapling-bushy.png",
            build_sapling_bushy_v3,
        ),
        (
            "bd-eco-tree-forked-twin-v2",
            "bd_eco_b03/pieces/bd-eco-tree-forked-twin.png",
            build_forked_twin_v2,
        ),
        (
            "bd-eco-tree-forked-twin-v3",
            "bd_eco_b03/pieces/bd-eco-tree-forked-twin.png",
            build_forked_twin_v3,
        ),
        (
            "bd-eco-tree-weeping-willow-v2",
            "bd_eco_b03/pieces/bd-eco-tree-weeping-willow.png",
            build_weeping_willow_v2,
        ),
        (
            "bd-eco-tree-weeping-willow-v3",
            "bd_eco_b03/pieces/bd-eco-tree-weeping-willow.png",
            build_weeping_willow_v3,
        ),
    ]
    for sprite_id, base_rel, builder in specs:
        mc = builder(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        save_with_base_cell_mask(mc, ECO_ROOT / base_rel, out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
