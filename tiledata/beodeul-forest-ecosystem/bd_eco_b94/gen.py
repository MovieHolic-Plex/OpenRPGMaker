#!/usr/bin/env python3
"""Beodeul Great Forest variant micro-batch bd_eco_b94 generator (6 oak variants: v2 & v3).

Targets:
  - bd-eco-tree-oak-round-a-v2, bd-eco-tree-oak-round-a-v3 (48x48, 3x3 cells; base empty cell: (2,0))
  - bd-eco-tree-oak-tall-a-v2,  bd-eco-tree-oak-tall-a-v3  (48x64, 3x4 cells; base empty cell: (0,3))
  - bd-eco-tree-oak-grand-a-v2, bd-eco-tree-oak-grand-a-v3 (64x80, 4x5 cells; base empty cells: (3,0),(0,4),(3,4))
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
    """Paint a crisp 2-6px stepped Keyaki leaf/moss cluster (zero radial circles, zero 1px confetti)."""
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


def draw_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    lit_bias: int = 0,
    dark_right: bool = True,
) -> None:
    """Sculpt a chunky 3/4 tapered trunk/bough/root segment with vertical bark furrow planes."""
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.6), 2)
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
                    if rel < 0.28:
                        tone = 3 + lit_bias
                    elif rel < 0.60:
                        tone = (3 if plate == 0 and rel < 0.45 else 2) + lit_bias
                    elif rel < 0.83:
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
    """Sculpt a ruffled 3D Keyaki/Beodeul oak foliage lobe from staggered 2-6px stepped tuft pads.

    Avoids both smooth radial `blob()` circles AND wide flat-topped brick rectangles by assembling
    an asymmetric multi-tuft silhouette whose crown, shoulders, and lower bough fringes step every 2-5px.
    """
    x_min, y_min, x_max, y_max = clip_box if clip_box is not None else (0, 0, mc.w - 1, mc.h - 1)
    s0 = (seed % 3) - 1
    s1 = ((seed // 3) % 3) - 1
    # Core interior + staggered 2-6px ruffled crest, shoulder, and fringe tufts (zero wide flat brick bars)
    blocks = [
        (0, 0, max(5, rx + 3), max(4, ry + 2)),
        (-rx // 3, 0, max(5, rx), max(4, ry + 1)),
        (rx // 3, 1, max(5, rx), max(4, ry)),
        # Ruffled upper crest tufts (2-5px wide steps, never a single long flat roof)
        (-2 + s0, -ry + 2, max(4, rx // 2 + 2), 4),
        (rx // 3 + s1, -ry + 3, max(4, rx // 2 + 1), 4),
        (-rx // 2 + 1, -ry // 2 + 1, max(4, rx // 2 + 3), max(3, ry - 2)),
        (rx // 2, -ry // 2 + 2, max(4, rx // 2 + 2), max(3, ry - 2)),
        # Jagged lateral leaf-shelf projections
        (-rx + 2, -1 + s0, max(4, rx // 2 + 2), max(3, ry - 2)),
        (-rx + 3, 2, max(4, rx // 2 + 1), max(3, ry // 2 + 1)),
        (rx - 2, 1 + s1, max(4, rx // 2 + 2), max(3, ry - 2)),
        # Lower stepped overhang tufts
        (-rx // 2 + 1, ry // 2, max(4, rx - 1), max(3, ry // 2 + 1)),
        (rx // 2 - 1, ry // 2 + (seed % 2), max(4, rx - 1), max(3, ry // 2 + 1)),
        (s1, ry - 2, max(4, rx // 2 + 3), 3),
    ]
    lobe_pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 7) % 3) - 1 if idx >= 3 else 0
        bx = cx + ox + jx - bw // 2
        by = cy + oy - bh // 2
        eff_w = max(4, bw)
        eff_h = max(3, bh)
        for dy in range(eff_h):
            for dx in range(eff_w):
                if (dy == 0 or dy == eff_h - 1) and (dx == 0 or dx == eff_w - 1):
                    continue
                if eff_w >= 7 and dy == 0 and (dx == 1 or dx == eff_w - 2):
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
        jag = (((px + seed) // 3) * 2 + ((py + seed // 2) // 2)) % 3
        shelf = (jag - 1) * 0.19
        score = -0.56 * nx - 0.80 * ny + shelf
        if score > 0.48:
            t = 5 if sun_crown else 4
        elif score > 0.10:
            t = 4
        elif score > -0.26:
            t = 3
        elif score > -0.60:
            t = 2
        else:
            t = 1
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 19, scale=3, amt=0.28)
        tone = max(1, min(5, ct))

        is_bot = (px, py + 1) not in lobe_pts
        is_rt = (px + 1, py) not in lobe_pts
        is_top = (px, py - 1) not in lobe_pts
        is_lf = (px - 1, py) not in lobe_pts
        if (is_bot and ny > 0.28) or (is_rt and nx > 0.36 and ny > -0.04):
            tone = 0 if (ny > 0.58 or (nx > 0.58 and ny > 0.20)) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.26 and ny <= 0.24:
            tone = max(tone, 4 if sun_crown else 3)
        mc.P(px, py, mat, tone)

    # Interior stepped Keyaki leaf-tuft shelves + dark leaf-pocket accents
    tuft_specs = [
        (-rx // 2 + 2, -ry // 2 + 1, 4, 3, min(5, 5 + tone_shift)),
        (1, -ry // 2 + 1, 4, 2, min(5, 5 + tone_shift)),
        (-rx // 2 + 1, 0, 5, 3, max(3, min(5, 4 + tone_shift))),
        (2, -1, 4, 3, max(3, min(5, 4 + tone_shift))),
        (-2, 2, 5, 3, max(2, min(4, 3 + tone_shift))),
        (rx // 3, 1, 3, 2, max(1, min(3, 1 + tone_shift))),
        (rx // 2 - 1, 2, 4, 3, max(1, min(3, 2 + tone_shift))),
        (0, ry // 2, 4, 2, max(1, min(2, 1 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tuft_specs):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in lobe_pts and x_min + 2 <= tx <= x_max - 2 and y_min + 1 <= ty <= y_max - 1:
            paint_tuft(mc, tx, ty, tw, th, mat, tt, shape=seed + idx)


def add_bough_peek(mc: MaterialCanvas, x: int, y: int) -> None:
    """Add an authentic Beodeul 3x3 interior bough-knuckle glimpse nestled under deep canopy shadow."""
    mc.R(x, y - 1, 3, 1, "oak_foliage", 0)
    mc.P(x, y, "oak_bark", 2)
    mc.P(x + 1, y, "oak_bark", 1)
    mc.P(x + 2, y, "oak_foliage", 0)
    mc.P(x, y + 1, "oak_foliage", 1)
    mc.P(x + 1, y + 1, "oak_bark", 0)


def draw_mossy_stone(mc: MaterialCanvas, x: int, y: int, w: int = 5, h: int = 3) -> None:
    """Sculpt a small 3/4 woodland slate stone with moss cap by root buttresses."""
    mc.R(x, y + 1, w, h - 1, "slate_stone", 1)
    mc.R(x, y, w - 1, h - 1, "slate_stone", 2)
    mc.R(x + 1, y, max(2, w - 3), 1, "slate_stone", 3)
    mc.R(x + w - 1, y + 1, 1, h - 1, "slate_stone", 0)
    mc.R(x, y, 2, 1, "oak_foliage", 4)


def fill_tiny_pinholes(mc: MaterialCanvas, max_y: int) -> None:
    """Close accidental 1px interior pinholes inside canopy masses."""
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
    """Remove accidental 1px isolated single-tone noise while preserving >=2px stepped tufts."""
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
# 1. bd-eco-tree-oak-round-a (48x48, 3x3 cells; cell (2,0) = x:32..47,y:0..15 empty)
# ─────────────────────────────────────────────────────────────────────────────


def build_oak_round_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (48x48): Single sturdy leaning main bole throwing a cantilevered low diagonal right bough."""
    mc = MaterialCanvas(48, 48, ramps)

    sculpt_canopy_lobe(mc, 23, 21, 8, 6, seed=11, tone_shift=-1, sun_crown=False, clip_box=(1, 3, 31, 40))

    # Single thick gnarled main bole (x=18..25) with wide buttress roots + sweeping cantilevered right bough
    draw_limb(mc, [(21, 45, 3.9), (20, 39, 3.5), (19, 32, 3.1), (18, 26, 2.6)])
    draw_limb(mc, [(18, 43, 2.5), (13, 46, 1.9), (9, 46, 1.3)])
    draw_limb(mc, [(24, 43, 2.6), (29, 46, 2.0), (34, 46, 1.4)], lit_bias=-1)
    # Natural ascending diagonal right bough (no artificial second vertical post!)
    draw_limb(mc, [(22, 37, 2.6), (29, 34, 2.2), (36, 30, 1.9)], lit_bias=-1)
    draw_limb(mc, [(18, 33, 2.3), (12, 28, 1.9)])

    draw_mossy_stone(mc, 32, 44, w=6, h=3)
    paint_tuft(mc, 15, 45, 4, 2, "oak_foliage", 3, shape=1)

    # Ruffled upper crown peaking around x=20 (strictly x<=31 for y<16)
    sculpt_canopy_lobe(mc, 20, 11, 10, 7, seed=17, sun_crown=True, clip_box=(2, 3, 31, 34))
    sculpt_canopy_lobe(mc, 10, 14, 9, 7, seed=23, crevice_top=True, sun_crown=True, clip_box=(2, 4, 31, 35))
    sculpt_canopy_lobe(mc, 9, 23, 8, 6, seed=29, crevice_top=True, sun_crown=True, clip_box=(1, 16, 31, 36))
    sculpt_canopy_lobe(mc, 21, 21, 10, 7, seed=37, crevice_top=True, sun_crown=True, clip_box=(2, 11, 31, 36))

    # Cantilevered lower-right sub-crown (strictly y>=17 in x>=32 so cell (2,0) stays 100% open sky)
    sculpt_canopy_lobe(mc, 35, 25, 9, 6, seed=43, crevice_top=True, sun_crown=True, clip_box=(24, 17, 46, 39))
    sculpt_canopy_lobe(mc, 39, 30, 8, 6, seed=49, tone_shift=-1, crevice_top=True, sun_crown=False, clip_box=(27, 19, 46, 39))

    for tx, ty, tw, th in ((16, 5, 4, 2), (22, 6, 4, 2), (7, 10, 4, 3), (6, 19, 4, 2), (33, 20, 4, 2)):
        paint_tuft(mc, tx, ty, tw, th, "oak_foliage", 5, shape=tx + ty)
    add_bough_peek(mc, 15, 17)
    add_bough_peek(mc, 24, 25)
    add_bough_peek(mc, 37, 30)

    fill_tiny_pinholes(mc, max_y=39)
    clean_isolated_speckles(mc)
    return mc


def build_oak_round_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (48x48): Compact double-peaked left crown + angled sister shoot rising from shared root bank."""
    mc = MaterialCanvas(48, 48, ramps)

    sculpt_canopy_lobe(mc, 22, 22, 8, 6, seed=53, tone_shift=-1, sun_crown=False, clip_box=(2, 10, 31, 38))

    # Leftward sturdy main bole + outward-leaning sister sapling stem on right
    draw_limb(mc, [(15, 45, 3.5), (14, 38, 3.1), (15, 31, 2.8), (15, 26, 2.4)])
    draw_limb(mc, [(13, 44, 2.3), (9, 46, 1.7), (7, 46, 1.3)])
    draw_limb(mc, [(17, 44, 2.4), (21, 46, 1.8)])
    draw_limb(mc, [(16, 34, 2.3), (22, 29, 1.9), (26, 25, 1.7)], lit_bias=-1)
    draw_limb(mc, [(29, 46, 2.5), (32, 40, 2.1), (35, 34, 1.9), (37, 29, 1.7)], lit_bias=-1)
    draw_limb(mc, [(31, 45, 1.8), (36, 46, 1.5)], lit_bias=-1)

    paint_tuft(mc, 22, 45, 5, 2, "oak_foliage", 3, shape=2)
    paint_tuft(mc, 21, 44, 4, 2, "oak_foliage", 4, shape=1)

    # Double-peaked gnarled left-center crown (inside x<=31 for y<16)
    sculpt_canopy_lobe(mc, 10, 11, 8, 6, seed=61, sun_crown=True, clip_box=(2, 3, 31, 34))
    sculpt_canopy_lobe(mc, 23, 12, 8, 6, seed=67, crevice_top=True, sun_crown=True, clip_box=(8, 4, 31, 34))
    sculpt_canopy_lobe(mc, 16, 19, 10, 7, seed=71, crevice_top=True, sun_crown=True, clip_box=(2, 8, 31, 35))
    sculpt_canopy_lobe(mc, 8, 25, 8, 6, seed=77, tone_shift=-1, crevice_top=True, sun_crown=False, clip_box=(1, 16, 31, 36))
    sculpt_canopy_lobe(mc, 24, 25, 8, 6, seed=83, crevice_top=True, sun_crown=True, clip_box=(10, 16, 35, 37))

    # Terraced multi-tier right sub-crown (strictly y>=18 in x>=32)
    sculpt_canopy_lobe(mc, 35, 24, 8, 6, seed=89, crevice_top=True, sun_crown=True, clip_box=(26, 18, 45, 38))
    sculpt_canopy_lobe(mc, 40, 29, 7, 6, seed=97, tone_shift=-1, crevice_top=True, sun_crown=False, clip_box=(30, 20, 46, 39))

    for tx, ty, tw, th in ((8, 6, 4, 2), (21, 7, 4, 2), (13, 14, 5, 2), (33, 20, 4, 2)):
        paint_tuft(mc, tx, ty, tw, th, "oak_foliage", 5, shape=tx)
    add_bough_peek(mc, 12, 20)
    add_bough_peek(mc, 22, 26)
    add_bough_peek(mc, 37, 30)

    fill_tiny_pinholes(mc, max_y=39)
    clean_isolated_speckles(mc)
    return mc


# ─────────────────────────────────────────────────────────────────────────────
# 2. bd-eco-tree-oak-tall-a (48x64, 3x4 cells; cell (0,3) = x:0..15,y:48..63 empty)
# ─────────────────────────────────────────────────────────────────────────────


def build_oak_tall_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (48x64): Reversed peak asymmetry — tall upper-left spire + broad lower-right terraced bough."""
    mc = MaterialCanvas(48, 64, ramps)

    sculpt_canopy_lobe(mc, 28, 25, 11, 8, seed=101, tone_shift=-1, sun_crown=False, clip_box=(2, 3, 46, 47))

    # S-curved trunk rooted in cells (1,3) & (2,3) (strictly x>=17 for y>=48)
    draw_limb(
        mc,
        [
            (29, 61, 4.2),
            (28, 54, 3.8),
            (26, 47, 3.5),
            (24, 39, 3.1),
        ],
    )
    draw_limb(mc, [(26, 59, 2.6), (21, 62, 2.0), (18, 62, 1.4)])
    draw_limb(mc, [(31, 59, 2.6), (36, 62, 2.0), (39, 62, 1.4)], lit_bias=-1)
    draw_limb(mc, [(28, 49, 2.6), (34, 45, 2.2), (39, 40, 1.9)], lit_bias=-1)
    draw_limb(mc, [(25, 45, 2.3), (19, 41, 2.0), (14, 38, 1.7)])

    mc.R(27, 52, 2, 3, "oak_bark", 0)
    paint_tuft(mc, 22, 60, 5, 2, "oak_foliage", 3, shape=1)
    paint_tuft(mc, 21, 59, 4, 2, "oak_foliage", 4, shape=2)

    # Tall upper-left/center sunlit crown spire (opposite peak side from basePng's upper-right peak)
    sculpt_canopy_lobe(mc, 18, 10, 10, 7, seed=107, sun_crown=True, clip_box=(2, 2, 45, 46))
    sculpt_canopy_lobe(mc, 11, 18, 9, 7, seed=113, crevice_top=True, sun_crown=True, clip_box=(1, 4, 45, 46))
    sculpt_canopy_lobe(mc, 29, 16, 10, 7, seed=119, crevice_top=True, sun_crown=True, clip_box=(4, 4, 46, 46))
    sculpt_canopy_lobe(mc, 20, 24, 11, 8, seed=127, crevice_top=True, sun_crown=True, clip_box=(1, 8, 46, 46))

    # Tucked mid-left bough (y<=44 so cell (0,3) is untouched) + sweeping lower-right terrace
    sculpt_canopy_lobe(mc, 10, 32, 9, 7, seed=131, crevice_top=True, sun_crown=True, clip_box=(1, 18, 26, 44))
    sculpt_canopy_lobe(mc, 36, 26, 10, 7, seed=137, crevice_top=True, sun_crown=True, clip_box=(18, 14, 46, 46))
    sculpt_canopy_lobe(mc, 36, 36, 10, 7, seed=143, tone_shift=-1, crevice_top=True, sun_crown=False, clip_box=(20, 22, 47, 47))
    sculpt_canopy_lobe(mc, 24, 35, 10, 7, seed=149, crevice_top=True, sun_crown=True, clip_box=(14, 22, 44, 46))

    for tx, ty, tw, th in ((15, 4, 4, 2), (21, 6, 4, 2), (7, 13, 4, 3), (15, 19, 5, 2), (6, 27, 4, 2), (33, 21, 4, 2)):
        paint_tuft(mc, tx, ty, tw, th, "oak_foliage", 5, shape=tx + ty)
    add_bough_peek(mc, 21, 16)
    add_bough_peek(mc, 13, 34)
    add_bough_peek(mc, 34, 34)

    fill_tiny_pinholes(mc, max_y=47)
    clean_isolated_speckles(mc)
    return mc


def build_oak_tall_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (48x64): Gnarled multi-lobed cathedral oak with twin central crown & low right overhang."""
    mc = MaterialCanvas(48, 64, ramps)

    sculpt_canopy_lobe(mc, 24, 23, 12, 9, seed=151, tone_shift=-1, sun_crown=False, clip_box=(2, 3, 46, 47))

    draw_limb(
        mc,
        [
            (25, 61, 4.3),
            (24, 54, 3.9),
            (25, 47, 3.5),
            (26, 39, 3.1),
        ],
    )
    draw_limb(mc, [(22, 59, 2.5), (19, 62, 1.9)])
    draw_limb(mc, [(28, 58, 2.7), (33, 61, 2.1), (37, 62, 1.5)], lit_bias=-1)
    draw_limb(mc, [(24, 46, 2.4), (18, 42, 2.0), (12, 38, 1.7)])
    draw_limb(mc, [(28, 47, 2.5), (35, 44, 2.1), (40, 42, 1.7)], lit_bias=-1)

    draw_mossy_stone(mc, 33, 59, w=6, h=3)
    mc.R(24, 50, 2, 4, "oak_bark", 0)

    # Deeply fused overlapping multi-lobed canopy (no pancake horizontal gaps!)
    sculpt_canopy_lobe(mc, 20, 11, 10, 7, seed=157, sun_crown=True, clip_box=(3, 2, 45, 46))
    sculpt_canopy_lobe(mc, 32, 12, 9, 7, seed=163, crevice_top=True, sun_crown=True, clip_box=(10, 3, 46, 46))
    sculpt_canopy_lobe(mc, 12, 21, 10, 8, seed=167, crevice_top=True, sun_crown=True, clip_box=(1, 9, 45, 45))
    sculpt_canopy_lobe(mc, 36, 22, 10, 8, seed=173, crevice_top=True, sun_crown=True, clip_box=(14, 10, 47, 46))
    sculpt_canopy_lobe(mc, 24, 21, 11, 8, seed=179, crevice_top=True, sun_crown=True, clip_box=(4, 9, 45, 46))

    # Asymmetric lower wings: high tucked left bough (y<=44) + drooping right bough dipping to y=49 in cell (2,3)
    sculpt_canopy_lobe(mc, 12, 33, 10, 7, seed=181, crevice_top=True, sun_crown=True, clip_box=(1, 20, 29, 44))
    sculpt_canopy_lobe(mc, 25, 32, 10, 8, seed=197, crevice_top=True, sun_crown=True, clip_box=(12, 18, 44, 46))
    sculpt_canopy_lobe(mc, 37, 36, 10, 8, seed=191, tone_shift=-1, crevice_top=True, sun_crown=False, clip_box=(22, 22, 47, 49))

    for tx, ty, tw, th in ((17, 5, 4, 2), (29, 6, 4, 2), (8, 16, 5, 2), (20, 16, 5, 2), (8, 28, 4, 2)):
        paint_tuft(mc, tx, ty, tw, th, "oak_foliage", 5, shape=tx)
    add_bough_peek(mc, 26, 15)
    add_bough_peek(mc, 15, 32)
    add_bough_peek(mc, 36, 35)

    fill_tiny_pinholes(mc, max_y=49)
    clean_isolated_speckles(mc)
    return mc


# ─────────────────────────────────────────────────────────────────────────────
# 3. bd-eco-tree-oak-grand-a (64x80, 4x5 cells; empty: (3,0), (0,4), (3,4))
#    -> y=0..15 strictly x<=47; y=64..79 strictly 16<=x<=47
# ─────────────────────────────────────────────────────────────────────────────


def build_oak_grand_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (64x80): Leaning patriarch trunk + cantilevered giant right limb & shifted sky-arch window."""
    mc = MaterialCanvas(64, 80, ramps)

    sculpt_canopy_lobe(mc, 36, 25, 11, 8, seed=211, tone_shift=-1, sun_crown=False, clip_box=(2, 16, 62, 62))

    # Massive leaning primary bole rooted inside x=18..45 at y=64..78
    draw_limb(
        mc,
        [
            (33, 76, 5.2),
            (31, 68, 4.8),
            (27, 59, 4.4),
            (23, 50, 3.9),
            (19, 40, 3.4),
        ],
    )
    draw_limb(mc, [(29, 73, 3.2), (23, 77, 2.4), (19, 78, 1.6)])
    draw_limb(mc, [(36, 73, 3.2), (41, 77, 2.4), (45, 78, 1.6)], lit_bias=-1)
    draw_limb(mc, [(32, 75, 2.8), (33, 78, 2.2)], lit_bias=-1)

    # Giant cantilevered right patriarch bough arcing out & up around open sky-arch window (x=29..40, y=45..58)
    draw_limb(
        mc,
        [
            (32, 65, 3.8),
            (39, 58, 3.4),
            (46, 51, 3.0),
            (50, 42, 2.6),
        ],
        lit_bias=-1,
    )
    draw_limb(mc, [(44, 52, 2.4), (39, 42, 2.0)], lit_bias=-1)
    draw_limb(mc, [(24, 52, 2.8), (28, 41, 2.3)])
    draw_limb(mc, [(20, 44, 2.6), (13, 36, 2.1)])

    mc.R(30, 66, 3, 5, "oak_bark", 0)
    draw_mossy_stone(mc, 21, 75, w=6, h=3)
    paint_tuft(mc, 27, 76, 5, 2, "oak_foliage", 3, shape=1)

    # Upper sunlit patriarch crown (strictly x<=47 for y<16 so cell (3,0) is empty)
    sculpt_canopy_lobe(mc, 26, 11, 13, 8, seed=223, sun_crown=True, clip_box=(2, 2, 47, 60))
    sculpt_canopy_lobe(mc, 14, 15, 11, 8, seed=227, crevice_top=True, sun_crown=True, clip_box=(1, 4, 47, 60))
    sculpt_canopy_lobe(mc, 37, 16, 10, 7, seed=233, crevice_top=True, sun_crown=True, clip_box=(16, 6, 47, 60))

    # Left cascading canopy tiers (fused smoothly, dipping cleanly into cell (0,3) y=48..54, y<=56)
    sculpt_canopy_lobe(mc, 11, 26, 11, 8, seed=239, crevice_top=True, sun_crown=True, clip_box=(1, 14, 46, 60))
    sculpt_canopy_lobe(mc, 24, 25, 11, 8, seed=241, crevice_top=True, sun_crown=True, clip_box=(4, 14, 47, 60))
    sculpt_canopy_lobe(mc, 11, 35, 11, 8, seed=247, crevice_top=True, sun_crown=True, clip_box=(1, 22, 32, 55))
    sculpt_canopy_lobe(mc, 13, 44, 11, 7, seed=251, tone_shift=-1, crevice_top=True, sun_crown=False, clip_box=(1, 30, 30, 56))
    sculpt_canopy_lobe(mc, 24, 37, 10, 7, seed=257, crevice_top=True, sun_crown=True, clip_box=(10, 24, 36, 48))

    # Grand multi-stepped lower-right patriarch canopy (strictly y>=17 in x>=48, y<=61)
    sculpt_canopy_lobe(mc, 49, 25, 11, 8, seed=263, crevice_top=True, sun_crown=True, clip_box=(32, 17, 62, 60))
    sculpt_canopy_lobe(mc, 52, 36, 11, 8, seed=269, crevice_top=True, sun_crown=False, clip_box=(36, 22, 63, 61))
    sculpt_canopy_lobe(mc, 42, 35, 10, 7, seed=271, crevice_top=True, sun_crown=True, clip_box=(30, 22, 60, 58))
    sculpt_canopy_lobe(mc, 50, 46, 11, 7, seed=277, tone_shift=-1, crevice_top=True, sun_crown=False, clip_box=(36, 34, 62, 61))

    paint_tuft(mc, 19, 43, 5, 3, "oak_foliage", 0, shape=2)
    paint_tuft(mc, 40, 45, 5, 3, "oak_foliage", 0, shape=3)

    for tx, ty, tw, th in (
        (22, 5, 5, 2),
        (29, 6, 5, 2),
        (10, 10, 5, 3),
        (7, 21, 5, 2),
        (20, 19, 5, 2),
        (46, 20, 5, 2),
        (39, 30, 4, 2),
    ):
        paint_tuft(mc, tx, ty, tw, th, "oak_foliage", 5, shape=tx + ty)
    add_bough_peek(mc, 17, 18)
    add_bough_peek(mc, 15, 35)
    add_bough_peek(mc, 45, 32)
    add_bough_peek(mc, 51, 44)

    fill_tiny_pinholes(mc, max_y=61)
    clean_isolated_speckles(mc)
    return mc


def build_oak_grand_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (64x80): Ancient twisting 3-limb trident patriarch oak with broad twin-plateau summit."""
    mc = MaterialCanvas(64, 80, ramps)

    sculpt_canopy_lobe(mc, 31, 27, 12, 9, seed=281, tone_shift=-1, sun_crown=False, clip_box=(2, 16, 61, 61))

    # Squat knotted ancient central trunk splitting into THREE heavy trident limbs that embed cleanly into canopy!
    draw_limb(mc, [(31, 76, 5.6), (31, 68, 5.2), (31, 61, 4.8)])
    draw_limb(mc, [(27, 73, 3.3), (21, 77, 2.5), (18, 78, 1.6)])
    draw_limb(mc, [(35, 73, 3.3), (41, 77, 2.5), (45, 78, 1.6)], lit_bias=-1)
    draw_limb(mc, [(28, 61, 3.7), (21, 52, 3.2), (15, 42, 2.8)])
    draw_limb(mc, [(31, 60, 3.5), (30, 48, 3.1), (29, 34, 2.7)])
    draw_limb(mc, [(34, 62, 3.6), (42, 55, 3.1), (49, 45, 2.7)], lit_bias=-1)

    mc.R(30, 66, 3, 6, "oak_bark", 0)
    mc.R(28, 65, 2, 4, "oak_bark", 3)
    paint_tuft(mc, 38, 75, 6, 3, "oak_foliage", 3, shape=1)
    paint_tuft(mc, 37, 74, 5, 2, "oak_foliage", 4, shape=2)

    # Broad double-crested upper plateau across cells (0,0), (1,0), (2,0) (strictly x<=47 for y<16)
    sculpt_canopy_lobe(mc, 14, 12, 12, 8, seed=283, sun_crown=True, clip_box=(2, 3, 47, 60))
    sculpt_canopy_lobe(mc, 35, 13, 11, 8, seed=293, crevice_top=True, sun_crown=True, clip_box=(16, 4, 47, 60))
    sculpt_canopy_lobe(mc, 25, 16, 12, 8, seed=307, crevice_top=True, sun_crown=True, clip_box=(4, 5, 47, 60))

    # Fused left & central canopy tiers (zero horizontal gap above left lower wing or central trident limb!)
    sculpt_canopy_lobe(mc, 11, 26, 11, 8, seed=311, crevice_top=True, sun_crown=True, clip_box=(1, 14, 45, 60))
    sculpt_canopy_lobe(mc, 11, 35, 11, 8, seed=312, crevice_top=True, sun_crown=True, clip_box=(1, 22, 28, 56))
    sculpt_canopy_lobe(mc, 13, 44, 11, 7, seed=313, tone_shift=-1, crevice_top=True, sun_crown=False, clip_box=(1, 30, 27, 57))
    sculpt_canopy_lobe(mc, 29, 30, 11, 9, seed=317, crevice_top=True, sun_crown=True, clip_box=(12, 16, 48, 48))

    # Right multi-tiered patriarch wing (strictly y>=17 in x>=48, y<=61)
    sculpt_canopy_lobe(mc, 49, 26, 12, 8, seed=331, crevice_top=True, sun_crown=True, clip_box=(34, 17, 62, 60))
    sculpt_canopy_lobe(mc, 45, 37, 11, 8, seed=337, crevice_top=True, sun_crown=True, clip_box=(32, 24, 62, 60))
    sculpt_canopy_lobe(mc, 52, 46, 11, 8, seed=347, tone_shift=-1, crevice_top=True, sun_crown=False, clip_box=(38, 32, 63, 61))

    # Shaded foliage collars clasping all 3 trident limbs into the canopy underside
    paint_tuft(mc, 16, 46, 5, 3, "oak_foliage", 0, shape=1)
    paint_tuft(mc, 29, 38, 6, 3, "oak_foliage", 0, shape=2)
    paint_tuft(mc, 48, 49, 5, 3, "oak_foliage", 0, shape=3)

    for tx, ty, tw, th in (
        (11, 6, 5, 2),
        (32, 7, 5, 2),
        (22, 10, 5, 2),
        (7, 21, 5, 2),
        (25, 24, 5, 2),
        (46, 21, 5, 2),
    ):
        paint_tuft(mc, tx, ty, tw, th, "oak_foliage", 5, shape=tx)
    add_bough_peek(mc, 16, 22)
    add_bough_peek(mc, 28, 31)
    add_bough_peek(mc, 47, 34)
    add_bough_peek(mc, 53, 46)

    fill_tiny_pinholes(mc, max_y=61)
    clean_isolated_speckles(mc)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    specs = [
        (
            "bd-eco-tree-oak-round-a-v2",
            "bd_eco_b00_harvested/pieces/bd-eco-tree-oak-round-a.png",
            build_oak_round_v2,
        ),
        (
            "bd-eco-tree-oak-round-a-v3",
            "bd_eco_b00_harvested/pieces/bd-eco-tree-oak-round-a.png",
            build_oak_round_v3,
        ),
        (
            "bd-eco-tree-oak-tall-a-v2",
            "bd_eco_b00_harvested/pieces/bd-eco-tree-oak-tall-a.png",
            build_oak_tall_v2,
        ),
        (
            "bd-eco-tree-oak-tall-a-v3",
            "bd_eco_b00_harvested/pieces/bd-eco-tree-oak-tall-a.png",
            build_oak_tall_v3,
        ),
        (
            "bd-eco-tree-oak-grand-a-v2",
            "bd_eco_b00_harvested/pieces/bd-eco-tree-oak-grand-a.png",
            build_oak_grand_v2,
        ),
        (
            "bd-eco-tree-oak-grand-a-v3",
            "bd_eco_b00_harvested/pieces/bd-eco-tree-oak-grand-a.png",
            build_oak_grand_v3,
        ),
    ]
    for sprite_id, base_rel, builder in specs:
        mc = builder(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        save_with_base_cell_mask(mc, ECO_ROOT / base_rel, out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
