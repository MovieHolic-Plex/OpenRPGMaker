#!/usr/bin/env python3
"""Generator for Beodeul Great Forest variant micro-batch bd_eco_b109 (6 sprites).

Produces genuinely distinct 3/4 sibling individuals (-v2 and -v3) for:
  - bd-eco-stump-ancient       (32x32 px = 2x2 tiles, base: bd_eco_b00_harvested/pieces/bd-eco-stump-ancient.png)
  - bd-eco-stump-sprouting     (32x32 px = 2x2 tiles, base: bd_eco_b22/pieces/bd-eco-stump-sprouting.png)
  - bd-eco-stump-mushroom-ring (32x32 px = 2x2 tiles, base: bd_eco_b22/pieces/bd-eco-stump-mushroom-ring.png)

Craft invariants:
  - Strict 45-deg top-left sunlight (never horizontally mirrored).
  - Locked palette_beodeul_ecosystem_v2.json ramps via MaterialCanvas.
  - Zero blob()/ell() smooth domes, zero #000000, zero semi-transparent alpha, zero 1px noise.
  - Exact 16x16 cell-mask compliance with basePng (fitsWhereBaseFits).
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Sequence

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

ECO_ROOT = REPO_ROOT / "tiledata/beodeul-forest-ecosystem"
PALETTE_PATH = ECO_ROOT / "palette_beodeul_ecosystem_v2.json"
PIECES_DIR = ECO_ROOT / "bd_eco_b109/pieces"
TILE = 16


def enforce_base_cell_mask(im: Image.Image, base_rel: str) -> Image.Image:
    """Clear any 16x16 cell transparent in basePng and assert occupied cells stay occupied."""
    base_im = Image.open(ECO_ROOT / base_rel).convert("RGBA")
    if im.size != base_im.size:
        raise ValueError(f"Size mismatch vs {base_rel}: got {im.size}, expected {base_im.size}")
    w, h = im.size
    out = im.copy()
    b_alpha = base_im.getchannel("A")
    o_px = out.load()
    for ry in range(h // TILE):
        for rx in range(w // TILE):
            box = (rx * TILE, ry * TILE, (rx + 1) * TILE, (ry + 1) * TILE)
            b_ext = b_alpha.crop(box).getextrema()
            base_empty = (b_ext is None) or (b_ext[1] == 0)
            if base_empty:
                for py in range(box[1], box[3]):
                    for px in range(box[0], box[2]):
                        o_px[px, py] = (0, 0, 0, 0)
            else:
                o_ext = out.getchannel("A").crop(box).getextrema()
                if o_ext is None or o_ext[1] == 0:
                    raise RuntimeError(f"Occupied base cell ({rx},{ry}) of {base_rel} left empty in variant")
    return out


def pad(mc: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 15) -> None:
    """Chunky stepped pixel pad with optional corner notches."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            mc.P(x + dx, y + dy, mat, t)


def stepped_disc(mc: MaterialCanvas, x: int, y: int, w: int, insets: Sequence[int], mat: str, t: int) -> None:
    """Crisp pixel-stepped 3/4 elliptical plane (zero smooth radial rings)."""
    for dy, ins in enumerate(insets):
        span = w - 2 * ins
        if span > 0:
            mc.R(x + ins, y + dy, span, 1, mat, t)


def tuft_lobe(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    mat: str = "oak_foliage",
    cast: bool = True,
) -> None:
    """Crisp stepped Keyaki-style 2-5px foliage/moss lobe lit 45-deg top-left."""
    for dy in range(h):
        in_l = 1 if (dy in (0, h - 1) and w >= 5) else 0
        in_r = 1 if ((dy == 0 and w >= 4) or (dy == h - 1 and w >= 5)) else 0
        for dx in range(in_l, w - in_r):
            if dx + dy <= (w + h) // 4:
                t = 5
            elif dx < (w * 3) // 5 and dy < h - 1:
                t = 4
            elif dx < w - 2 and dy < h - 1:
                t = 3
            elif dx >= w - 1 - in_r and dy >= h - 2:
                t = 1
            else:
                t = 2 if dy < h - 1 else 1
            mc.P(x + dx, y + dy, mat, t)
    if w >= 5 and h >= 4:
        mc.R(x + 1, y, 2, 2, mat, 5)
        mc.R(x, y + 1, 2, 2, mat, 5)
    if cast:
        for dx in range(2, w):
            cur = mc.get(x + dx, y + h)
            if cur is not None:
                mc.P(x + dx, y + h, cur[0], 0 if cur[0] == "oak_bark" else 1)


def tuft_cluster(
    mc: MaterialCanvas,
    lobes: Sequence[tuple[int, int, int, int]],
    *,
    mat: str = "oak_foliage",
    cast: bool = True,
) -> None:
    """Multi-lobed overlapping 3D leaf/moss cushion with inter-lobe shadow pockets."""
    for idx, (lx, ly, lw, lh) in enumerate(lobes):
        tuft_lobe(mc, lx, ly, lw, lh, mat=mat, cast=cast)
        if idx > 0:
            for dx in range(1, max(2, lw - 1)):
                below = mc.get(lx + dx, ly + lh)
                if below is not None and below[0] == mat:
                    mc.P(lx + dx, ly + lh, mat, 1)


def root_buttress(mc: MaterialCanvas, rows: Sequence[tuple[int, int, int]], *, mat: str = "oak_bark") -> None:
    """Chunky 3-6px contiguous row-by-row 3/4 root flare (sunlit top-left ridge, shaded right/bottom)."""
    for idx, (rx, ry, rw) in enumerate(rows):
        for dx in range(rw):
            if dx == 0:
                t = 3 if idx < len(rows) - 1 else 2
            elif dx == 1 and rw >= 4:
                t = 3 if idx < len(rows) - 2 else 2
            elif dx < rw - 1:
                t = 2 if dx <= rw // 2 else 1
            else:
                t = 0
            mc.P(rx + dx, ry, mat, t)
        if idx == len(rows) - 1 and rw >= 3:
            mc.R(rx + 1, ry, rw - 1, 1, mat, 0)


def shelf_mushroom(mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, crimson: bool = False) -> None:
    """Chunky 3/4 bracket/shelf mushroom fan (stepped cap + shaded gill underside + bark cast shadow)."""
    w, h = max(5, w), max(3, h)
    top_h = max(2, (h * 2) // 3)
    for dx in range(1, w):
        cur = mc.get(x + dx, y + h)
        if cur is not None and cur[0] in ("oak_bark", "oak_foliage"):
            mc.P(x + dx, y + h, cur[0], 0)
    if not crimson:
        pad(mc, x, y, w, top_h, "fungi_berry", 4, notch=3)
        mc.R(x + 1, y, max(2, w // 2), max(1, top_h - 1), "fungi_berry", 5)
        mc.R(x, y + 1, 2, 1, "fungi_berry", 5)
        mc.R(x + 1, y + top_h, w - 2, h - top_h, "fungi_berry", 2)
        mc.R(x + w - 2, y + top_h, 2, h - top_h, "fungi_berry", 1)
    else:
        pad(mc, x, y, w, top_h, "fungi_berry", 1, notch=3)
        mc.R(x + 1, y, 2, 1, "fungi_berry", 4)
        mc.R(x + 2, y, max(2, w // 3), 1, "fungi_berry", 3)
        mc.R(x + w // 2 + 1, y, max(1, w - w // 2 - 2), top_h, "fungi_berry", 0)
        mc.R(x + 1, y + top_h, max(2, w - 2), h - top_h, "fungi_berry", 0)
        mc.R(x + 2, y + h - 1, max(2, w - 3), 1, "oak_bark", 0)


def paint_stemmed_mushroom(
    mc: MaterialCanvas,
    cx: int,
    cap_y: int,
    cap_w: int,
    cap_h: int,
    stalk_h: int,
    *,
    kind: str = "red",
) -> None:
    """Chunky 3/4 stemmed mushroom for hollow stump interiors and damp root pockets."""
    stalk_w = 3 if cap_w >= 6 else 2
    sx = cx - stalk_w // 2
    sy = cap_y + cap_h
    for dy in range(stalk_h):
        mc.P(sx, sy + dy, "fungi_berry", 4 if dy == 0 else 5)
        mc.P(sx + 1, sy + dy, "fungi_berry", 2 if dy == 0 else 4)
        if stalk_w == 3:
            mc.P(sx + 2, sy + dy, "oak_bark", 2)
    x0 = cx - cap_w // 2
    for dy in range(cap_h):
        in_l = 1 if (dy == 0 and cap_w >= 5) else 0
        in_r = 1 if (dy == 0 and cap_w >= 5) else 0
        for dx in range(in_l, cap_w - in_r):
            if kind == "red":
                t = 4 if (dx == in_l and dy == 0) else (3 if dx <= cap_w // 2 and dy <= 1 else 1)
            else:
                t = 5 if (dx <= cap_w // 3 and dy == 0) else (4 if dx < (cap_w * 3) // 4 and dy < cap_h - 1 else 2)
            mc.P(x0 + dx, cap_y + dy, "fungi_berry", t)


def paint_furrowed_cylinder(
    mc: MaterialCanvas,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    *,
    fissures: Sequence[tuple[int, int, int]] = (),
) -> None:
    """Furrowed 3/4 oak bark cylinder lit 45-deg top-left with explicit deep bark fissures."""
    span = max(1, x1 - x0 - 1)
    for y in range(y0, y1):
        for x in range(x0, x1):
            rel = (x - x0) / float(span)
            if rel < 0.27:
                t = 3 if y < y1 - 3 else 2
            elif rel < 0.58:
                t = 2 if ((y // 4 + x // 3) % 3 != 0) else 1
            elif rel < 0.82:
                t = 1
            else:
                t = 0
            mc.P(x, y, "oak_bark", t)
    for fx, fy0, fy1 in fissures:
        for fy in range(fy0, fy1):
            mc.R(fx, fy, 2, 1, "oak_bark", 0 if fx >= (x0 + x1) // 2 else 1)


# ─────────────────────────────────────────────────────────────────────────────
# 1 & 2. bd-eco-stump-ancient-v2 / -v3 (32x32 px = 2x2 tiles)
# ─────────────────────────────────────────────────────────────────────────────
def gen_stump_ancient_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Left-snagged ancient oak stump with right-flank moss cascade & 5 gnarled roots."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Furrowed ancient trunk cylinder (x=6..25, y=11..27)
    paint_furrowed_cylinder(mc, 6, 25, 11, 27, fissures=[(10, 15, 25), (16, 14, 26), (21, 13, 25)])
    mc.R(7, 25, 17, 3, "oak_bark", 0)

    # 2. Asymmetric 5-buttress gnarled root splay
    root_buttress(mc, [(5, 19, 4), (4, 20, 5), (3, 21, 5), (2, 22, 5), (2, 23, 4), (2, 24, 3)])
    root_buttress(mc, [(8, 22, 5), (7, 23, 5), (6, 24, 5), (5, 25, 5), (4, 26, 4), (4, 27, 3), (4, 28, 2)])
    root_buttress(mc, [(13, 23, 4), (13, 24, 5), (12, 25, 5), (12, 26, 4), (12, 27, 4), (11, 28, 3)])
    root_buttress(mc, [(18, 23, 5), (19, 24, 5), (20, 25, 5), (20, 26, 4), (21, 27, 4), (22, 28, 3)])
    root_buttress(mc, [(23, 20, 4), (24, 21, 5), (25, 22, 5), (26, 23, 5), (27, 24, 4), (28, 25, 3)])

    # 3. Weathered 3/4 elliptical heartwood top (x=6..24, y=7..15) + jagged back-left bark snag
    stepped_disc(mc, 6, 7, 19, (5, 3, 1, 0, 0, 0, 1, 3, 5), "oak_bark", 2)
    mc.R(10, 7, 7, 1, "oak_bark", 3)
    mc.R(8, 8, 6, 2, "oak_bark", 3)
    # Jagged back-left weathered snag tooth rising to y=5..8 in cell (0,0)
    mc.R(6, 6, 4, 3, "oak_bark", 3)
    mc.R(7, 5, 2, 2, "oak_bark", 3)
    mc.R(9, 6, 2, 3, "oak_bark", 2)
    # Concentric weathered dark-gold oak heartwood rings (matching basePng palette character)
    stepped_disc(mc, 8, 8, 15, (3, 2, 1, 0, 0, 1, 3), "oak_bark", 3)
    stepped_disc(mc, 10, 9, 11, (2, 1, 0, 1, 2), "oak_bark", 2)
    mc.R(13, 10, 5, 3, "oak_bark", 1)
    mc.R(15, 11, 2, 2, "oak_bark", 0)
    # Radial V-split notch on front-right rim
    mc.R(17, 12, 2, 3, "oak_bark", 0)

    # 4. Opposite moss cascade climbing the right shoulder & flank + front-left root pocket cushion
    tuft_cluster(
        mc,
        [
            (19, 8, 6, 4),
            (22, 11, 7, 5),
            (20, 15, 8, 5),
            (21, 19, 8, 5),
        ],
    )
    tuft_cluster(mc, [(4, 22, 6, 4), (7, 24, 5, 4)], cast=False)

    # 5. Grounded 2px opaque contact shadow
    mc.foot_shadow(2, 25, 4, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(4, 28, 22, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(25, 25, 5, h=2, mat="oak_foliage", t=0)
    return mc


def gen_stump_ancient_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Squat twin-hearted fused ancient patriarch stump with sunken hollow & front cleft arch."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Broad double-bole furrowed ancient trunk (x=5..27, y=11..27)
    paint_furrowed_cylinder(mc, 5, 27, 11, 27, fissures=[(9, 15, 25), (21, 14, 25)])
    mc.R(6, 25, 20, 3, "oak_bark", 0)
    # Deep central vertical hollow cleft archway at front base (x=14..17, y=17..27)
    mc.R(14, 17, 4, 10, "oak_bark", 0)
    mc.R(15, 20, 2, 7, "oak_foliage", 0)

    # 2. Broad splayed root buttresses framing the central cleft
    root_buttress(mc, [(4, 20, 4), (3, 21, 5), (2, 22, 5), (2, 23, 4)])
    root_buttress(mc, [(9, 21, 5), (8, 22, 5), (7, 23, 6), (6, 24, 6), (5, 25, 5), (5, 26, 4), (4, 27, 3)])
    root_buttress(mc, [(18, 21, 5), (19, 22, 5), (20, 23, 6), (21, 24, 6), (22, 25, 5), (23, 26, 4), (24, 27, 3)])
    root_buttress(mc, [(24, 20, 4), (25, 21, 5), (26, 22, 5), (27, 23, 4)])

    # 3. Figure-8 twin-bole 3/4 top cross-section (left bole x=5..18, right bole x=14..27, y=8..16)
    stepped_disc(mc, 5, 9, 14, (3, 1, 0, 0, 0, 1, 3), "oak_bark", 3)
    stepped_disc(mc, 14, 8, 13, (3, 1, 0, 0, 0, 1, 3), "oak_bark", 2)
    # Weathered back-right bark spire rising to y=5..9 in cell (1,0)
    pad(mc, 19, 6, 5, 3, "oak_bark", 2, notch=3)
    mc.R(20, 5, 2, 2, "oak_bark", 3)
    mc.R(19, 7, 2, 2, "oak_bark", 3)
    # Sunken lightning-rotted central heartwood basin (x=10..21, y=10..14)
    stepped_disc(mc, 9, 10, 14, (2, 0, 0, 1, 3), "oak_bark", 1)
    stepped_disc(mc, 11, 10, 10, (1, 0, 0, 1), "oak_bark", 0)
    mc.R(13, 11, 6, 2, "oak_foliage", 0)
    mc.R(8, 14, 7, 1, "oak_bark", 3)  # sunlit front-left rim bevel

    # 4. Multi-tiered stepped moss colonies (upper-left shoulder, hollow interior, cleft lip, right root)
    tuft_cluster(mc, [(3, 9, 6, 4), (6, 12, 6, 4)])
    tuft_lobe(mc, 10, 9, 5, 3, cast=False)
    tuft_cluster(mc, [(11, 23, 6, 4), (15, 24, 6, 4)], cast=False)
    tuft_lobe(mc, 23, 22, 6, 4, cast=False)

    # 5. Grounded 2px opaque contact shadow
    mc.foot_shadow(2, 24, 4, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(4, 27, 23, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(26, 24, 4, h=2, mat="oak_foliage", t=0)
    return mc


# ─────────────────────────────────────────────────────────────────────────────
# 3 & 4. bd-eco-stump-sprouting-v2 / -v3 (32x32 px = 2x2 tiles)
# ─────────────────────────────────────────────────────────────────────────────
def gen_stump_sprouting_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Tall back-right sapling leader + leaning back-left shoot + diagonal cut stump & left suckers."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Back-right tall vigorous sapling leader (occupies cell (1,0) cleanly)
    mc.R(21, 5, 2, 6, "oak_bark", 2)
    mc.P(21, 5, "oak_bark", 3)
    tuft_cluster(mc, [(17, 2, 6, 4), (21, 1, 7, 5), (23, 4, 6, 4)])

    # 2. Back-left leaning twin shoot behind cut rim (occupies cell (0,0))
    mc.R(7, 7, 2, 4, "oak_bark", 3)
    tuft_cluster(mc, [(2, 4, 6, 4), (6, 3, 6, 4)])

    # 3. Furrowed cylindrical stump body (x=5..24, y=12..27) + 3 bold root buttresses
    paint_furrowed_cylinder(mc, 5, 24, 12, 27, fissures=[(10, 16, 24), (16, 16, 25)])
    mc.R(6, 24, 17, 4, "oak_bark", 0)
    root_buttress(mc, [(4, 20, 4), (3, 21, 5), (2, 22, 5), (2, 23, 4), (2, 24, 4)])
    root_buttress(mc, [(11, 22, 5), (11, 23, 5), (10, 24, 6), (10, 25, 5), (9, 26, 5), (9, 27, 4)])
    root_buttress(mc, [(21, 20, 4), (22, 21, 5), (23, 22, 5), (24, 23, 5), (25, 24, 5), (26, 25, 4)])
    mc.foot_shadow(2, 25, 5, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(5, 28, 22, h=2, mat="oak_foliage", t=0)

    # 4. Slightly tilted 3/4 elliptical cut top (x=5..24, y=8..16) with bright sapwood & heartwood rings
    stepped_disc(mc, 5, 8, 19, (5, 3, 1, 0, 0, 0, 1, 3, 5), "oak_bark", 2)
    mc.R(9, 8, 7, 1, "oak_bark", 3)
    stepped_disc(mc, 6, 9, 17, (4, 2, 1, 0, 0, 1, 3), "fungi_berry", 4)
    mc.R(9, 9, 7, 1, "fungi_berry", 5)
    mc.R(7, 10, 5, 2, "fungi_berry", 5)
    mc.R(9, 15, 10, 1, "fungi_berry", 5)  # crisp front sapwood bevel highlight
    stepped_disc(mc, 9, 10, 11, (2, 1, 0, 1, 2), "oak_bark", 3)
    mc.R(12, 11, 5, 3, "oak_bark", 2)
    mc.R(14, 12, 2, 3, "oak_bark", 1)  # radial check crack
    mc.R(15, 14, 2, 2, "oak_bark", 0)

    # 5. Foreground-left root-sucker cluster & lower-right fresh cambium sprout
    mc.R(6, 20, 2, 4, "oak_bark", 3)
    tuft_cluster(mc, [(2, 17, 6, 4), (5, 19, 6, 4), (3, 21, 6, 4)])
    mc.R(22, 22, 2, 3, "oak_bark", 2)
    tuft_cluster(mc, [(20, 19, 6, 4), (24, 20, 5, 4)])
    tuft_lobe(mc, 14, 25, 5, 3, cast=False)
    return mc


def gen_stump_sprouting_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Broad coppiced twin-ring stump with center-left upright bough, right arch & front cleft shoot."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Center-left upright coppice bough behind back rim (occupies (0,0))
    mc.R(10, 6, 2, 5, "oak_bark", 3)
    tuft_cluster(mc, [(5, 2, 6, 4), (9, 1, 7, 5), (3, 5, 6, 4)])

    # 2. Arching upper-right lateral shoot (occupies (1,0))
    mc.R(23, 8, 3, 3, "oak_bark", 2)
    tuft_cluster(mc, [(21, 4, 6, 4), (25, 6, 5, 4)])

    # 3. Squat broad coppiced trunk cylinder (x=5..26, y=13..27) + wide splayed roots
    paint_furrowed_cylinder(mc, 5, 26, 13, 27, fissures=[(11, 17, 25), (15, 16, 25), (20, 17, 25)])
    mc.R(6, 24, 19, 4, "oak_bark", 0)
    root_buttress(mc, [(4, 21, 4), (3, 22, 5), (2, 23, 5), (2, 24, 4)])
    root_buttress(mc, [(8, 23, 5), (7, 24, 5), (6, 25, 5), (5, 26, 5), (5, 27, 4)])
    root_buttress(mc, [(19, 23, 5), (20, 24, 5), (21, 25, 5), (22, 26, 5), (23, 27, 4)])
    root_buttress(mc, [(24, 21, 4), (25, 22, 5), (26, 23, 5), (27, 24, 4)])
    mc.foot_shadow(2, 25, 4, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(5, 28, 22, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(26, 25, 4, h=2, mat="oak_foliage", t=0)

    # 4. Broad scalloped double-core cut top plane (x=5..26, y=9..17)
    stepped_disc(mc, 5, 9, 21, (5, 3, 1, 0, 0, 0, 1, 3, 5), "oak_bark", 2)
    mc.R(10, 9, 8, 1, "oak_bark", 3)
    stepped_disc(mc, 6, 10, 19, (4, 2, 1, 0, 0, 1, 3), "fungi_berry", 4)
    mc.R(10, 10, 8, 1, "fungi_berry", 5)
    mc.R(8, 11, 5, 2, "fungi_berry", 5)
    mc.R(10, 16, 11, 1, "fungi_berry", 5)
    # Twin growth-ring heartwood cores
    stepped_disc(mc, 8, 11, 8, (2, 0, 0, 1, 2), "oak_bark", 3)
    mc.R(11, 12, 3, 2, "oak_bark", 2)
    stepped_disc(mc, 16, 11, 7, (2, 0, 0, 1, 2), "oak_bark", 3)
    mc.R(18, 12, 3, 2, "oak_bark", 1)

    # 5. Vigorous front-center bark-cleft shoot + outer root moss cushions
    mc.R(14, 21, 2, 4, "oak_bark", 3)
    tuft_cluster(mc, [(10, 18, 6, 4), (14, 17, 6, 5), (13, 21, 6, 4)])
    tuft_lobe(mc, 3, 23, 5, 3, cast=False)
    tuft_lobe(mc, 24, 22, 5, 4, cast=False)
    return mc


# ─────────────────────────────────────────────────────────────────────────────
# 5 & 6. bd-eco-stump-mushroom-ring-v2 / -v3 (32x32 px = 2x2 tiles)
# ─────────────────────────────────────────────────────────────────────────────
def gen_stump_mushroom_ring_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: U-notched hollow stump with hollow-rim stemmed mushrooms & NW->SE bracket staircase."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Stemmed mushrooms rising from damp upper-left hollow + back-right moss shoulder
    paint_stemmed_mushroom(mc, cx=9, cap_y=5, cap_w=6, cap_h=3, stalk_h=4, kind="red")
    paint_stemmed_mushroom(mc, cx=14, cap_y=6, cap_w=5, cap_h=3, stalk_h=3, kind="amber")
    tuft_cluster(mc, [(18, 5, 6, 4), (22, 7, 5, 4)])

    # 2. Decaying furrowed cylinder (x=6..25, y=11..27) + splayed roots
    paint_furrowed_cylinder(mc, 6, 25, 11, 27, fissures=[(11, 15, 25), (18, 14, 26)])
    mc.R(7, 24, 17, 4, "oak_bark", 0)
    root_buttress(mc, [(5, 20, 4), (4, 21, 5), (3, 22, 5), (2, 23, 4), (2, 24, 4)])
    root_buttress(mc, [(10, 23, 5), (9, 24, 5), (8, 25, 5), (7, 26, 4), (7, 27, 3)])
    root_buttress(mc, [(17, 23, 5), (18, 24, 5), (19, 25, 5), (20, 26, 4), (20, 27, 3)])
    root_buttress(mc, [(22, 20, 4), (23, 21, 5), (24, 22, 5), (25, 23, 5), (26, 24, 4)])
    mc.foot_shadow(2, 25, 5, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(5, 28, 22, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(25, 25, 5, h=2, mat="oak_foliage", t=0)

    # 3. Decaying 3/4 hollow cut top (x=6..25, y=8..16) with front-left broken U-notch
    stepped_disc(mc, 6, 8, 19, (5, 3, 1, 0, 0, 0, 1, 3, 5), "oak_bark", 2)
    stepped_disc(mc, 7, 9, 17, (4, 2, 1, 0, 0, 1, 3), "fungi_berry", 4)
    stepped_disc(mc, 10, 10, 12, (2, 0, 0, 0, 2), "oak_bark", 0)
    mc.R(11, 10, 9, 3, "oak_foliage", 0)
    # Broken U-notch breach on front-left rim
    mc.R(9, 13, 4, 3, "oak_bark", 0)
    mc.R(14, 15, 6, 1, "fungi_berry", 5)

    # 4. Diagonal NW-to-SE cascading staircase of golden-amber & crimson shelf fungi
    shelf_mushroom(mc, 2, 11, 7, 4, crimson=False)
    shelf_mushroom(mc, 7, 15, 8, 4, crimson=True)
    shelf_mushroom(mc, 13, 18, 9, 4, crimson=False)
    shelf_mushroom(mc, 22, 12, 7, 3, crimson=True)
    shelf_mushroom(mc, 20, 21, 8, 4, crimson=True)
    shelf_mushroom(mc, 23, 16, 6, 3, crimson=False)

    # 5. Damp moss cushion on front-left splayed root
    tuft_cluster(mc, [(4, 21, 6, 4), (7, 23, 6, 4)], cast=False)
    return mc


def gen_stump_mushroom_ring_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Squat moss-rimmed crater stump with heavy left/right bracket wings & basal mushroom pair."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Squat wide decaying trunk cylinder (x=5..26, y=10..27) with deep exposed central furrow
    paint_furrowed_cylinder(mc, 5, 26, 10, 27, fissures=[(14, 15, 25), (16, 16, 26)])
    mc.R(6, 24, 19, 4, "oak_bark", 0)
    root_buttress(mc, [(4, 20, 4), (3, 21, 5), (2, 22, 5), (2, 23, 4)])
    root_buttress(mc, [(8, 22, 5), (7, 23, 5), (6, 24, 5), (5, 25, 5), (5, 26, 4)])
    root_buttress(mc, [(19, 22, 5), (20, 23, 5), (21, 24, 5), (22, 25, 5), (22, 26, 4)])
    root_buttress(mc, [(23, 20, 4), (24, 21, 5), (25, 22, 5), (26, 23, 4)])
    mc.foot_shadow(2, 24, 4, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(5, 27, 22, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(25, 24, 4, h=2, mat="oak_foliage", t=0)

    # 2. Moss-rimmed dark hollow crater top (x=5..26, y=7..15)
    stepped_disc(mc, 5, 7, 21, (5, 3, 1, 0, 0, 0, 1, 3, 5), "oak_bark", 2)
    stepped_disc(mc, 7, 8, 17, (4, 2, 1, 0, 0, 1, 3), "fungi_berry", 4)
    mc.R(9, 8, 6, 2, "fungi_berry", 5)
    stepped_disc(mc, 9, 9, 13, (2, 1, 0, 0, 2), "oak_bark", 0)
    mc.R(11, 10, 9, 3, "oak_foliage", 0)
    mc.R(11, 14, 8, 1, "fungi_berry", 5)

    # Lush moss mantle draping back-center & upper-right crater rim (occupies (0,0) & (1,0))
    tuft_cluster(mc, [(12, 5, 6, 4), (17, 5, 6, 4), (21, 6, 6, 4)])

    # 3. Heavy left-wing 3-tier bracket stack
    shelf_mushroom(mc, 3, 8, 7, 3, crimson=True)
    shelf_mushroom(mc, 1, 13, 9, 4, crimson=False)
    shelf_mushroom(mc, 3, 18, 7, 3, crimson=True)

    # 4. Heavy right-wing 3-tier bracket stack
    shelf_mushroom(mc, 22, 10, 8, 4, crimson=False)
    shelf_mushroom(mc, 20, 15, 9, 4, crimson=True)
    shelf_mushroom(mc, 21, 20, 8, 3, crimson=False)

    # 5. Damp basal moss pocket cradling two cute stemmed mushrooms at front root hollow
    tuft_cluster(mc, [(9, 24, 6, 4), (14, 24, 6, 4)], cast=False)
    paint_stemmed_mushroom(mc, cx=12, cap_y=21, cap_w=5, cap_h=3, stalk_h=3, kind="red")
    paint_stemmed_mushroom(mc, cx=17, cap_y=22, cap_w=5, cap_h=3, stalk_h=3, kind="amber")
    return mc


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    targets = [
        ("bd-eco-stump-ancient-v2", "bd_eco_b00_harvested/pieces/bd-eco-stump-ancient.png", gen_stump_ancient_v2),
        ("bd-eco-stump-ancient-v3", "bd_eco_b00_harvested/pieces/bd-eco-stump-ancient.png", gen_stump_ancient_v3),
        ("bd-eco-stump-sprouting-v2", "bd_eco_b22/pieces/bd-eco-stump-sprouting.png", gen_stump_sprouting_v2),
        ("bd-eco-stump-sprouting-v3", "bd_eco_b22/pieces/bd-eco-stump-sprouting.png", gen_stump_sprouting_v3),
        (
            "bd-eco-stump-mushroom-ring-v2",
            "bd_eco_b22/pieces/bd-eco-stump-mushroom-ring.png",
            gen_stump_mushroom_ring_v2,
        ),
        (
            "bd-eco-stump-mushroom-ring-v3",
            "bd_eco_b22/pieces/bd-eco-stump-mushroom-ring.png",
            gen_stump_mushroom_ring_v3,
        ),
    ]
    for slug, base_rel, builder in targets:
        mc = builder(ramps)
        masked = enforce_base_cell_mask(mc.to_image(), base_rel)
        out_path = PIECES_DIR / f"{slug}.png"
        masked.save(out_path)
        print(f"Wrote {out_path.name} ({masked.width}x{masked.height})")


if __name__ == "__main__":
    main()
