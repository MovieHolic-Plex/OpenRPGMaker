#!/usr/bin/env python3
"""Generator for Beodeul Great Forest variant micro-batch bd_eco_b108 (6 sprites).

Produces genuinely distinct 3/4 sibling individuals (-v2 and -v3) for:
  - bd-eco-rock-mossy-trio    (32x16 px = 2x1 tiles, base: bd_eco_b26/pieces/bd-eco-rock-mossy-trio.png)
  - bd-eco-log-fallen-moss    (48x32 px = 3x2 tiles, base: bd_eco_b00_harvested/pieces/bd-eco-log-fallen-moss.png)
  - bd-eco-log-mushroom-nurse (32x32 px = 2x2 tiles, base: bd_eco_b00_harvested/pieces/bd-eco-log-mushroom-nurse.png)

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

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

ECO_ROOT = REPO_ROOT / "tiledata/beodeul-forest-ecosystem"
PALETTE_PATH = ECO_ROOT / "palette_beodeul_ecosystem_v2.json"
PIECES_DIR = ECO_ROOT / "bd_eco_b108/pieces"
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
    """Chunky stepped pixel block with optional corner notches."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            mc.P(x + dx, y + dy, mat, t)


def stepped_disc(mc: MaterialCanvas, x: int, y: int, w: int, insets: Sequence[int], mat: str, t: int) -> None:
    """Crisp pixel-stepped 3/4 oval/cross-section (zero smooth ellipse rings)."""
    for dy, ins in enumerate(insets):
        span = w - 2 * ins
        if span > 0:
            mc.R(x + ins, y + dy, span, 1, mat, t)


def moss_tuft(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    mat: str = "oak_foliage",
    cast_shadow: bool = True,
) -> None:
    """Crisp stepped Keyaki-style 2-5px moss lobe lit 45-deg top-left (open sunlit crown)."""
    for dy in range(h):
        in_l = 1 if (dy in (0, h - 1) and w >= 5) else 0
        in_r = 1 if ((dy == 0 and w >= 4) or (dy == h - 1 and w >= 5)) else 0
        for dx in range(in_l, w - in_r):
            if dx + dy <= max(1, (w + h) // 4):
                t = 5
            elif dx < (w * 3) // 5 and dy < max(1, h - 1):
                t = 4
            elif dx < w - 1 - in_r and dy < h - 1:
                t = 3
            elif dx == w - 1 - in_r and dy == h - 1 and w >= 5:
                t = 1
            else:
                t = 2
            mc.P(x + dx, y + dy, mat, t)

    if w >= 5 and h >= 3:
        mc.R(x + 1, y, 2, 2, mat, 5)
        mc.R(x + 3, y + 1, 2, 1, mat, 4)

    if cast_shadow:
        for dx in range(1, w):
            cur = mc.get(x + dx, y + h)
            if cur is not None:
                if cur[0] == "slate_stone":
                    mc.P(x + dx, y + h, "slate_stone", max(0, cur[1] - 2))
                elif cur[0] == "oak_bark":
                    mc.P(x + dx, y + h, "oak_bark", 0)
                elif cur[0] == mat and cur[1] >= 3:
                    mc.P(x + dx, y + h, mat, 1)


def moss_cluster(
    mc: MaterialCanvas,
    lobes: Sequence[tuple[int, int, int, int]],
    *,
    mat: str = "oak_foliage",
    cast_shadow: bool = True,
) -> None:
    """Multi-lobed overlapping stepped moss cushion with inter-lobe shadow pockets."""
    for idx, (lx, ly, lw, lh) in enumerate(lobes):
        moss_tuft(mc, lx, ly, lw, lh, mat=mat, cast_shadow=cast_shadow)
        if idx > 0 and lw >= 4:
            for dx in range(1, lw - 1):
                below = mc.get(lx + dx, ly + lh)
                if below is not None and below[0] == mat:
                    mc.P(lx + dx, ly + lh, mat, 1)


def sculpt_boulder(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    top_h: int,
    seed: int,
    shadow_base: bool = True,
) -> None:
    """Stepped 3/4 slate boulder mass using slate_stone stops (0,2,3,4,5) matching basePng."""
    # slate_stone: 0=#2b3934, 1=#464558, 2=#6f7c78, 3=#929491, 4=#b4c8b0, 5=#d9d2be
    for dy in range(top_h):
        in_l = 2 if (dy == 0 and w >= 10) else (1 if dy <= 1 and w >= 6 else 0)
        in_r = 2 if (dy == 0 and w >= 9) else (1 if dy == 1 and w >= 6 else 0)
        for dx in range(in_l, w - in_r):
            _, gt = tex_cluster(x + dx, y + dy, "slate_stone", 4, s=seed, scale=3, amt=0.34)
            if dx < (w * 2) // 5 and dy < max(2, top_h - 1):
                t = 5
            elif dx >= w - in_r - 2:
                t = 3
            else:
                t = max(4, min(5, gt))
            mc.P(x + dx, y + dy, "slate_stone", t)

    bevel_w = max(2, (w * 3) // 5)
    mc.R(x + 1, y + top_h - 1, bevel_w, 1, "slate_stone", 5)
    if w - bevel_w - 2 >= 2:
        mc.R(x + 1 + bevel_w, y + top_h - 1, w - bevel_w - 2, 1, "slate_stone", 4)

    front_h = h - top_h
    for fdy in range(front_h):
        py = y + top_h + fdy
        in_l = 1 if (fdy == front_h - 1 and w >= 7) else 0
        in_r = 1 if (fdy == front_h - 1 and w >= 6) else 0
        for dx in range(in_l, w - in_r):
            if dx < (w * 2) // 5:
                t = 3
            elif dx < (w * 3) // 4:
                t = 2
            else:
                t = 0
            if fdy == 0 and dx >= w // 2:
                t = min(t, 2)
            if shadow_base and fdy == front_h - 1 and dx >= w // 3:
                t = 0
            mc.P(x + dx, py, "slate_stone", t)

    if w >= 9 and front_h >= 4:
        mc.R(x + 2, y + top_h + 1, 3, 2, "slate_stone", 4)
        mc.R(x + w // 2 - 1, y + top_h + front_h // 2, 3, 2, "slate_stone", 0)


def root_buttress(mc: MaterialCanvas, rows: Sequence[tuple[int, int, int]], *, mat: str = "oak_bark") -> None:
    """Chunky 3-6px row-by-row 3/4 root flare (sunlit top-left ridge, shaded right/bottom)."""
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


def hug_foot_shadow(mc: MaterialCanvas, x0: int, x1: int, *, mat: str = "oak_foliage", t: int = 0) -> None:
    """Paint a contiguous 2px grounded contact shadow hugging the lowest opaque pixel per column."""
    for x in range(max(0, x0), min(mc.w, x1)):
        max_y = -1
        for y in range(mc.h):
            if mc.on(x, y):
                max_y = y
        if max_y >= 0:
            for dy in (1, 2):
                if dy == 2 and (x == x0 or x == x1 - 1):
                    continue
                if max_y + dy < mc.h and not mc.on(x, max_y + dy):
                    mc.P(x, max_y + dy, mat, t)


def log_end_cut(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    hollow: bool = True,
    bright_sap: bool = False,
) -> None:
    """Crisp pixel-stepped 3/4 oval trunk cross-section (lit top-left rim, rounded hollow/heartwood)."""
    insets: list[int] = []
    for dy in range(h):
        dist = min(dy, h - 1 - dy)
        if dist == 0:
            ins = max(2, w // 3)
        elif dist == 1:
            ins = max(1, w // 4)
        elif dist == 2 and h >= 9:
            ins = 1
        else:
            ins = 0
        insets.append(ins)
    stepped_disc(mc, x, y, w, insets, "oak_bark", 2)
    mc.R(x + insets[0], y, max(2, w - 2 * insets[0] - 1), 1, "oak_bark", 3)
    mc.R(x + insets[1], y + 1, max(2, w // 2), 2, "oak_bark", 3)
    for dy in range(h // 2, h):
        ins = insets[dy]
        mc.R(x + w - ins - max(1, w // 4), y + dy, max(1, w // 4), 1, "oak_bark", 0)

    if w >= 7 and h >= 8:
        in_sap = [max(0, ins - 1) for ins in insets[1:-1]]
        sap_mat = "fungi_berry" if bright_sap else "oak_bark"
        sap_t = 4 if bright_sap else 2
        stepped_disc(mc, x + 1, y + 1, w - 2, in_sap, sap_mat, sap_t)
        mc.R(x + 2, y + 1, max(2, (w - 3) // 2), 2, "fungi_berry" if bright_sap else "oak_bark", 5 if bright_sap else 3)
        if hollow:
            in_cav = [max(1 if d in (0, len(in_sap) - 3) else 0, ins - 1) for d, ins in enumerate(in_sap[1:-1])]
            stepped_disc(mc, x + 2, y + 2, w - 4, in_cav, "oak_bark", 0)
            if w >= 8 and h >= 10 and len(in_cav) >= 5:
                in_deep = [min((w - 6) // 2, ins + (1 if d in (0, len(in_cav) - 3) else 0)) for d, ins in enumerate(in_cav[1:-1])]
                stepped_disc(mc, x + 3, y + 3, w - 6, in_deep, "oak_foliage", 0)
        else:
            in_hw = [max(0, ins - 1) for ins in in_sap[1:-1]]
            stepped_disc(mc, x + 2, y + 2, w - 4, in_hw, "oak_bark", 1)
            mc.R(x + 3, y + h // 2 - 1, max(2, w - 6), 2, "oak_bark", 0)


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
    """Chunky 3/4 woodland mushroom (2-3px lit cream stalk + stepped 3D cap)."""
    # fungi_berry: 0=#641a30, 1=#8c2a24, 2=#a25a30, 3=#b84434, 4=#dc9f5c, 5=#fff0c0
    stalk_w = 3 if cap_w >= 6 else 2
    sx = cx - stalk_w // 2
    sy = cap_y + cap_h
    for dy in range(stalk_h):
        mc.P(sx, sy + dy, "fungi_berry", 4 if dy == 0 else 5)
        if stalk_w == 3:
            mc.P(sx + 1, sy + dy, "slate_stone", 4 if dy == 0 else 5)
            mc.P(sx + 2, sy + dy, "oak_bark", 1 if dy == 0 else 2)
        else:
            mc.P(sx + 1, sy + dy, "slate_stone", 3 if dy == 0 else 5)

    x0 = cx - cap_w // 2
    for dy in range(cap_h):
        in_l = 1 if (dy == 0 and cap_w >= 5) else 0
        in_r = 1 if (dy == 0 and cap_w >= 5) else 0
        for dx in range(in_l, cap_w - in_r):
            if kind == "red":
                if dx <= cap_w // 3 and dy <= 1:
                    t = 4 if (dx == in_l and dy == 0) else 3
                elif dx < (cap_w * 2) // 3 and dy < cap_h - 1:
                    t = 1
                else:
                    t = 0 if (dx >= cap_w - in_r - 1 and dy == cap_h - 1) else 1
            else:
                if dx <= cap_w // 3 and dy <= 1:
                    t = 5 if dy == 0 else 4
                elif dx < (cap_w * 3) // 4 and dy < cap_h - 1:
                    t = 4
                else:
                    t = 2
            mc.P(x0 + dx, cap_y + dy, "fungi_berry", t)

    if kind == "red" and cap_w >= 6 and cap_h >= 3:
        mc.R(x0 + 1, cap_y + 1, 2, 1, "fungi_berry", 5)
        if cap_w >= 7 and cap_h >= 4:
            mc.R(x0 + 4, cap_y + 2, 2, 1, "slate_stone", 5)


def shelf_fungus(mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, crimson: bool = False) -> None:
    """Chunky 3/4 bracket/shelf mushroom fan on shaded bark flank."""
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
        mc.R(x + w - 2, y + top_h, 2, h - top_h, "oak_bark", 1)
    else:
        pad(mc, x, y, w, top_h, "fungi_berry", 1, notch=3)
        mc.R(x + 1, y, 2, 1, "fungi_berry", 4)
        mc.R(x + 2, y, max(2, w // 3), 1, "fungi_berry", 3)
        mc.R(x + w // 2 + 1, y, max(1, w - w // 2 - 2), top_h, "fungi_berry", 0)
        mc.R(x + 1, y + top_h, max(2, w - 2), h - top_h, "fungi_berry", 0)


# ─────────────────────────────────────────────────────────────────────────────
# 1 & 2. bd-eco-rock-mossy-trio-v2 / -v3 (32x16 px = 2x1 tiles)
# ─────────────────────────────────────────────────────────────────────────────
def gen_rock_mossy_trio_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Left-dominant tall eldest boulder, wide back-right slab & front-center bridge cobble."""
    mc = MaterialCanvas(32, 16, ramps)

    # 1. Back-right broad flat-shouldered second stone (x=17..30, y=3..12)
    sculpt_boulder(mc, 17, 3, 13, 9, top_h=4, seed=113)

    # 2. Back-left tall eldest brother boulder (x=2..17, y=1..12) + vertical cleft seam
    mc.R(16, 4, 2, 8, "slate_stone", 0)
    sculpt_boulder(mc, 2, 1, 15, 11, top_h=5, seed=127)

    # 3. Foreground-center-right youngest brother cobble overlapping seam (x=11..22, y=6..14)
    mc.R(11, 6, 7, 2, "slate_stone", 0)
    sculpt_boulder(mc, 11, 6, 12, 8, top_h=4, seed=139)

    # 4. Redistributed stepped Keyaki moss cushions (top-left sunlit!)
    moss_cluster(
        mc,
        [
            (4, 1, 6, 3),
            (9, 2, 6, 4),
            (20, 3, 6, 3),
            (13, 6, 5, 3),
        ],
    )
    moss_tuft(mc, 3, 10, 6, 4, cast_shadow=False)
    moss_tuft(mc, 24, 9, 5, 4, cast_shadow=False)

    # 5. Grounded 2px opaque contact shadow
    mc.foot_shadow(3, 12, 9, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(11, 14, 11, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(22, 12, 7, h=2, mat="oak_foliage", t=0)
    return mc


def gen_rock_mossy_trio_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Right-peaked stepped ridge boulder + left angular stone + low front-right wedge."""
    mc = MaterialCanvas(32, 16, ramps)

    # 1. Back-right eldest ridge boulder with stepped upper crown (x=14..29, y=1..12)
    sculpt_boulder(mc, 14, 2, 16, 10, top_h=5, seed=151)
    sculpt_boulder(mc, 17, 1, 10, 6, top_h=3, seed=163, shadow_base=False)

    # 2. Mid-left angular brother stone (x=2..14, y=4..13)
    mc.R(13, 5, 2, 7, "slate_stone", 0)
    sculpt_boulder(mc, 2, 4, 12, 9, top_h=4, seed=179)

    # 3. Foreground-right low tiered brother stone (x=15..26, y=7..14)
    mc.R(15, 7, 8, 2, "slate_stone", 0)
    sculpt_boulder(mc, 15, 7, 11, 7, top_h=3, seed=191)

    # 4. Multi-tiered moss saddle bridging crown, central cleft & left toe
    moss_cluster(
        mc,
        [
            (16, 1, 6, 3),
            (21, 2, 6, 3),
            (10, 5, 6, 4),
            (3, 4, 5, 3),
        ],
    )
    moss_tuft(mc, 8, 10, 6, 4, cast_shadow=False)

    # 5. Grounded 2px opaque contact shadow
    mc.foot_shadow(3, 13, 12, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(15, 14, 11, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(25, 12, 4, h=2, mat="oak_foliage", t=0)
    return mc


# ─────────────────────────────────────────────────────────────────────────────
# 3 & 4. bd-eco-log-fallen-moss-v2 / -v3 (48x32 px = 3x2 tiles)
# ─────────────────────────────────────────────────────────────────────────────
def gen_log_fallen_moss_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Opposite 3/4 diagonal (NE upper-right root flare -> SW front-left hollow cut + dorsal stub)."""
    mc = MaterialCanvas(48, 32, ramps)

    # Diagonal 3/4 oak trunk barrel running from NE (x=41, yc=13) down-left to SW (x=8, yc=20)
    for x in range(7, 42):
        yc = int(round(20.0 - (x - 7) * 0.21))
        for dy in range(-5, 6):
            plate = ((x + dy * 2) // 4) % 4
            if dy <= -4:
                t = 3 if (x < 38 and plate != 3) else 2
            elif dy <= -1:
                t = 3 if plate < 2 else 2
            elif dy <= 1:
                t = 2 if plate != 2 else 1
            elif dy <= 3:
                t = 1 if (plate == 0 and x < 30) else 0
            else:
                t = 0
            mc.P(x, yc + dy, "oak_bark", t)
        if 15 <= x <= 21 or 29 <= x <= 35:
            mc.R(x, yc - 1, 1, 2, "oak_bark", 1)

    # NE upper-right uprooted root buttress flares (occupying cell (2,0) & (2,1))
    root_buttress(mc, [(38, 8, 5), (40, 7, 5), (42, 7, 4)])
    root_buttress(mc, [(39, 13, 5), (41, 14, 5), (43, 15, 4)])
    root_buttress(mc, [(36, 16, 5), (38, 17, 6), (40, 18, 5), (41, 19, 4)])

    # Broken dorsal branch stub jutting up-left in cell (1,0)
    root_buttress(mc, [(21, 8, 5), (22, 9, 5), (22, 10, 5), (23, 11, 5), (23, 12, 5)])
    mc.R(21, 7, 4, 2, "oak_bark", 3)
    mc.R(22, 8, 2, 1, "oak_bark", 1)

    # SW front-left 3/4 elliptical hollow trunk cut face (x=3..11, y=14..25)
    log_end_cut(mc, 3, 14, 9, 12, hollow=True, bright_sap=False)

    # Contiguous stepped Keyaki moss saddles seated directly onto dorsal bark (anchors (0,0), (1,0), (2,0))
    moss_cluster(
        mc,
        [
            (7, 11, 7, 4),
            (12, 10, 7, 5),
            (17, 12, 6, 4),
        ],
    )
    moss_cluster(
        mc,
        [
            (27, 7, 7, 4),
            (32, 8, 7, 5),
            (25, 10, 6, 4),
        ],
    )
    # Damp shaded moss cushions tucked along the SE underside (occupying (1,1) and (2,1))
    moss_cluster(mc, [(18, 20, 7, 5), (23, 21, 7, 5)], cast_shadow=False)
    moss_cluster(mc, [(32, 17, 7, 4), (36, 19, 6, 4)], cast_shadow=False)

    # Grounded 2px opaque contact shadow hugging diagonal trunk & moss base
    hug_foot_shadow(mc, 4, 43)
    return mc


def gen_log_fallen_moss_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Gnarled left root-wad fallen oak splitting into a Y-forked twin right bough."""
    mc = MaterialCanvas(48, 32, ramps)

    # 1. Upper back Y-fork limb sweeping right-upward into cell (2,0) (x=29..44, y=8..16)
    for x in range(29, 43):
        yc = int(round(14.0 - (x - 29) * 0.24))
        for dy in range(-3, 4):
            t = 3 if dy <= -2 else (2 if dy <= 0 else (1 if dy <= 2 else 0))
            mc.P(x, yc + dy, "oak_bark", t)
    log_end_cut(mc, 40, 8, 6, 7, hollow=False, bright_sap=False)

    # 2. Main bowed fallen trunk body from left root-wad (x=9, yc=16) to fork junction (x=33, yc=19)
    for x in range(9, 34):
        yc = 16 + (0 if x < 16 else (1 if x < 23 else (2 if x < 29 else 3)))
        for dy in range(-5, 6):
            plate = ((x * 2 + dy) // 5) % 4
            if dy <= -4:
                t = 3 if plate != 2 else 2
            elif dy <= -1:
                t = 3 if plate in (0, 3) else 2
            elif dy <= 1:
                t = 2 if plate != 1 else 1
            elif dy <= 3:
                t = 1
            else:
                t = 0
            mc.P(x, yc + dy, "oak_bark", t)

    # Weathered dark split bark cavity on mid-front belly (x=19..26, y=17..21)
    stepped_disc(mc, 19, 17, 8, (2, 1, 0, 1, 2), "oak_bark", 0)
    mc.R(21, 18, 4, 2, "oak_foliage", 0)

    # 3. Lower foreground Y-fork bough sweeping down-right into cell (2,1) (x=31..44, y=18..28)
    for x in range(31, 42):
        yc = int(round(20.0 + (x - 31) * 0.28))
        for dy in range(-4, 5):
            t = 3 if dy <= -3 else (2 if dy <= -1 else (1 if dy <= 2 else 0))
            mc.P(x, yc + dy, "oak_bark", t)
    log_end_cut(mc, 38, 19, 8, 9, hollow=True, bright_sap=False)

    # 4. Massive gnarled uprooted left root-wad flares (occupying (0,0) and (0,1))
    root_buttress(mc, [(5, 9, 5), (6, 10, 6), (7, 11, 6), (8, 12, 5)])
    root_buttress(mc, [(3, 15, 5), (4, 16, 6), (5, 17, 6), (7, 18, 5)])
    root_buttress(mc, [(9, 20, 5), (7, 21, 6), (6, 22, 6), (5, 23, 5), (4, 24, 4)])

    # 5. Multi-tiered stepped Keyaki moss colonies (crown saddle, fork crotch, front ground cushions)
    moss_cluster(
        mc,
        [
            (9, 7, 7, 5),
            (14, 8, 7, 5),
            (19, 10, 6, 4),
        ],
    )
    moss_cluster(mc, [(30, 10, 6, 4), (34, 9, 6, 4)])
    moss_cluster(mc, [(12, 21, 7, 5), (17, 22, 7, 5)], cast_shadow=False)
    moss_tuft(mc, 27, 22, 8, 5, cast_shadow=False)

    # 6. Grounded 2px opaque contact shadow hugging exact bottom contour
    hug_foot_shadow(mc, 4, 45)
    return mc


# ─────────────────────────────────────────────────────────────────────────────
# 5 & 6. bd-eco-log-mushroom-nurse-v2 / -v3 (32x32 px = 2x2 tiles)
# ─────────────────────────────────────────────────────────────────────────────
def gen_log_mushroom_nurse_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Back-left root buttress -> front-right hollow cut nurse log with left Amanita & twin boletes."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Back-top stemmed woodland mushrooms (occupying (0,0) and (1,0) behind dorsal moss)
    paint_stemmed_mushroom(mc, cx=10, cap_y=5, cap_w=7, cap_h=4, stalk_h=4, kind="red")
    paint_stemmed_mushroom(mc, cx=19, cap_y=6, cap_w=6, cap_h=3, stalk_h=4, kind="amber")
    paint_stemmed_mushroom(mc, cx=24, cap_y=8, cap_w=5, cap_h=3, stalk_h=4, kind="amber")

    # 2. Stout 3/4 nurse log running NW (x=4, yc=17) -> SE (x=24, yc=20)
    for x in range(4, 25):
        yc = 17 + (0 if x < 10 else (1 if x < 17 else 2))
        for dy in range(-5, 7):
            plate = ((x + dy * 2) // 4) % 4
            if dy <= -4:
                t = 3 if plate != 3 else 2
            elif dy <= -1:
                t = 3 if plate < 2 else 2
            elif dy <= 2:
                t = 2 if plate != 2 else 1
            elif dy <= 4:
                t = 1
            else:
                t = 0
            mc.P(x, yc + dy, "oak_bark", t)

    # Left weathered root spur buttresses
    root_buttress(mc, [(2, 14, 4), (3, 15, 5), (4, 16, 5)])
    root_buttress(mc, [(5, 21, 5), (4, 22, 5), (3, 23, 4)])

    # Front-right 3/4 elliptical hollow cross-section (x=20..29, y=14..26)
    log_end_cut(mc, 20, 14, 9, 13, hollow=True, bright_sap=True)

    # 3. Thick mossy nurse mantle across dorsal spine
    moss_cluster(
        mc,
        [
            (5, 10, 6, 4),
            (10, 11, 7, 4),
            (15, 11, 7, 5),
        ],
    )

    # 4. Tiered shelf fungi on front-left bark flank + basal moss & young red sprout
    shelf_fungus(mc, 7, 17, 6, 3, crimson=False)
    shelf_fungus(mc, 12, 19, 6, 3, crimson=True)
    moss_cluster(mc, [(6, 23, 6, 4), (11, 24, 7, 4)], cast_shadow=False)
    paint_stemmed_mushroom(mc, cx=5, cap_y=21, cap_w=4, cap_h=3, stalk_h=3, kind="red")

    # 5. Grounded 2px opaque contact shadow hugging exact bottom contour
    hug_foot_shadow(mc, 4, 28)
    return mc


def gen_log_mushroom_nurse_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Collapsed open-trough nurse log cradling tall bolete, leaning Amanita & triple right brackets."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Upright mushrooms rising out of sunken nurse trough (occupying (0,0) and (1,0))
    paint_stemmed_mushroom(mc, cx=19, cap_y=4, cap_w=7, cap_h=4, stalk_h=5, kind="amber")
    paint_stemmed_mushroom(mc, cx=12, cap_y=6, cap_w=6, cap_h=4, stalk_h=4, kind="red")
    paint_stemmed_mushroom(mc, cx=7, cap_y=9, cap_w=4, cap_h=3, stalk_h=3, kind="amber")

    # 2. Stout decaying 3/4 nurse trunk (x=4..28, y=13..26) with splintered left heartwood & right root toe
    for x in range(4, 28):
        yc = 19 - (1 if x >= 18 else 0)
        for dy in range(-6, 8):
            if yc + dy > 25:
                continue
            plate = ((x * 2 + dy) // 4) % 4
            if dy <= -4:
                t = 3 if plate < 3 else 2
            elif dy <= -1:
                t = 2 if plate != 1 else 3
            elif dy <= 2:
                t = 2 if (x < 12 and plate == 0) else 1
            else:
                t = 0
            mc.P(x, yc + dy, "oak_bark", t)

    # Splintered sapwood left end + right root flare
    mc.R(3, 15, 3, 7, "oak_bark", 2)
    mc.R(2, 17, 2, 4, "oak_bark", 3)
    mc.R(4, 16, 3, 5, "fungi_berry", 4)
    root_buttress(mc, [(24, 21, 5), (25, 22, 5), (26, 23, 4), (27, 24, 3)])

    # Sunken dark decaying dorsal nurse trough (x=9..23, y=12..16)
    stepped_disc(mc, 9, 12, 14, (3, 1, 0, 1, 2), "fungi_berry", 4)
    stepped_disc(mc, 10, 13, 12, (2, 0, 0, 1), "oak_bark", 0)
    mc.R(12, 13, 8, 2, "oak_foliage", 0)

    # 3. Moss cushions framing left rim, back-right shoulder & front base
    moss_cluster(mc, [(5, 11, 6, 4), (21, 10, 7, 4)])
    moss_cluster(mc, [(5, 22, 6, 4), (10, 23, 6, 4)], cast_shadow=False)

    # 4. Cascading 3-fan shelf fungus cluster on front-right bark wall
    shelf_fungus(mc, 19, 15, 7, 3, crimson=False)
    shelf_fungus(mc, 14, 18, 7, 3, crimson=True)
    shelf_fungus(mc, 20, 20, 7, 4, crimson=False)

    # 5. Grounded 2px opaque contact shadow hugging exact bottom contour
    hug_foot_shadow(mc, 4, 28)
    return mc


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    targets = [
        ("bd-eco-rock-mossy-trio-v2", "bd_eco_b26/pieces/bd-eco-rock-mossy-trio.png", gen_rock_mossy_trio_v2),
        ("bd-eco-rock-mossy-trio-v3", "bd_eco_b26/pieces/bd-eco-rock-mossy-trio.png", gen_rock_mossy_trio_v3),
        ("bd-eco-log-fallen-moss-v2", "bd_eco_b00_harvested/pieces/bd-eco-log-fallen-moss.png", gen_log_fallen_moss_v2),
        ("bd-eco-log-fallen-moss-v3", "bd_eco_b00_harvested/pieces/bd-eco-log-fallen-moss.png", gen_log_fallen_moss_v3),
        (
            "bd-eco-log-mushroom-nurse-v2",
            "bd_eco_b00_harvested/pieces/bd-eco-log-mushroom-nurse.png",
            gen_log_mushroom_nurse_v2,
        ),
        (
            "bd-eco-log-mushroom-nurse-v3",
            "bd_eco_b00_harvested/pieces/bd-eco-log-mushroom-nurse.png",
            gen_log_mushroom_nurse_v3,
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
