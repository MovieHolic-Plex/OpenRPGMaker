#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b29 (4 sprites).

Generates ONLY the 4 target sprites in pieces/:
  - bd-eco-flora-wood-sorrel.png   (32x32, 2x2, formClass=C, decal=True)
  - bd-eco-flora-moss-cushion.png  (32x16, 2x1, formClass=C, decal=True)
  - bd-eco-flora-wild-garlic.png   (32x16, 2x1, formClass=C, decal=True)
  - bd-eco-fungi-redcap-family.png (32x32, 2x2, formClass=B, decal=False)
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Sequence

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

REPO = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
PALETTE_PATH = REPO / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = REPO / "tiledata/beodeul-forest-ecosystem/bd_eco_b29/pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 15) -> None:
    """Chunky 2-7px stepped pixel pad with optional notched corners (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def tuft(c: MaterialCanvas, cx: int, cy: int, w: int, h: int, tone: int, *, mat: str = "foliage") -> None:
    """Crisp diamond-stepped 3-8px keyaki leaf/moss tuft cluster."""
    w, h = max(3, w), max(3, h)
    x0, y0 = cx - w // 2, cy - h // 2
    pad(c, x0, y0 + 1, w, max(2, h - 2), mat, tone, notch=15)
    pad(c, x0 + 1, y0, max(2, w - 2), h, mat, tone, notch=15)


def carve_crevice(
    c: MaterialCanvas, x: int, y: int, w: int, h: int, tone: int = 1, mats: Sequence[str] = ("foliage", "moss")
) -> None:
    """Darken an inter-lobe crease strictly on existing material pixels."""
    for dy in range(h):
        for dx in range(w):
            cur = c.get(x + dx, y + dy)
            if cur is not None and cur[0] in mats:
                c.P(x + dx, y + dy, cur[0], min(cur[1], tone))


def contact_lr(c: MaterialCanvas, x: int, y: int, w: int, h: int = 1, *, mat: str = "foliage", t: int = 0) -> None:
    """Subtle 1-2px lower-right contact shadow on transparent pixels for walkable decal=True mats."""
    for dy in range(h):
        for dx in range(w):
            if not c.on(x + dx, y + dy):
                c.P(x + dx, y + dy, mat, t)


# ── 1. bd-eco-flora-wood-sorrel (32x32, 2x2, formClass=C, decal=True) ──


def sorrel_trefoil(c: MaterialCanvas, cx: int, cy: int, *, bright: bool = True, var: int = 0) -> None:
    """Sculpt one 3/4 trifoliate heart-clover pad (3 chunky leaflets + center dimple + LR contact shadow)."""
    contact_lr(c, cx, cy + 3, 4, 1, mat="foliage", t=0)
    contact_lr(c, cx + 3, cy + 1, 2, 2, mat="foliage", t=0)

    # Upper-left sunlit heart leaflet (sel-out open to top-left)
    c.R(cx - 4, cy - 2, 3, 3, "foliage", 4 if bright else 3)
    c.R(cx - 3, cy - 3, 2, 2, "foliage", 5 if bright else 4)
    if bright and var % 2 == 0:
        c.R(cx - 4, cy - 2, 2, 2, "foliage", 5)

    # Upper-right clover leaflet
    c.R(cx + 1, cy - 2, 3, 3, "foliage", 3)
    c.R(cx + 1, cy - 3, 2, 2, "foliage", 4 if bright else 3)
    c.P(cx + 3, cy, "foliage", 2)

    # Foreshortened lower-front clover leaflet + dark trifoliate center dimple
    c.R(cx - 2, cy + 1, 4, 2, "foliage", 2)
    c.R(cx - 2, cy + 1, 2, 2, "foliage", 3)
    c.R(cx - 1, cy + 2, 3, 2, "foliage", 1 if not bright else 2)
    c.R(cx - 1, cy - 1, 2, 2, "foliage", 1)


def sorrel_cream_bloom(c: MaterialCanvas, x: int, y: int, *, large: bool = True) -> None:
    """Crisp 3/4 five-petal cream wood-sorrel blossom cup with warm amber throat (zero 1px speckles)."""
    carve_crevice(c, x + 1, y + 2, 3, 2, 1)
    if large:
        c.R(x + 1, y + 3, 2, 1, "foliage", 2)
        c.R(x, y, 3, 2, "bloom", 3)
        c.R(x + 1, y - 1, 2, 2, "bloom", 3)
        c.R(x + 1, y + 1, 3, 2, "stone", 4)
        c.R(x, y + 1, 2, 2, "bloom", 3)
        c.R(x + 1, y + 1, 2, 1, "fungi", 2)
    else:
        c.R(x, y, 3, 2, "bloom", 3)
        c.R(x + 1, y + 1, 2, 2, "stone", 4)
        c.P(x, y + 1, "bloom", 3)
        c.R(x + 1, y + 1, 2, 1, "fungi", 2)


def gen_flora_wood_sorrel() -> Path:
    """bd-eco-flora-wood-sorrel (32x32, 2x2, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 32, RAMPS)

    # Meandering asymmetric under-mat pockets with natural grass breathers around edges
    for mx, my, mw, mh, mt in (
        (9, 5, 9, 5, 2),
        (18, 7, 8, 5, 1),
        (4, 12, 11, 6, 2),
        (14, 13, 12, 6, 2),
        (7, 20, 10, 6, 2),
        (17, 21, 9, 5, 1),
    ):
        pad(c, mx, my, mw, mh, "foliage", mt, notch=15)

    # 12 staggered trifoliate clover pads forming an organic asymmetric forest carpet
    for cx, cy, br, var in (
        (11, 6, True, 0),
        (16, 8, False, 1),
        (22, 8, True, 2),
        (6, 13, True, 0),
        (12, 14, True, 2),
        (19, 14, True, 0),
        (25, 15, False, 1),
        (8, 20, True, 2),
        (14, 19, False, 1),
        (11, 24, True, 0),
        (19, 22, True, 2),
        (24, 24, False, 1),
    ):
        sorrel_trefoil(c, cx, cy, bright=br, var=var)

    # 7 cream wood-sorrel blossoms organically scattered across staggered Y-depths
    sorrel_cream_bloom(c, 12, 4, large=True)
    sorrel_cream_bloom(c, 22, 6, large=False)
    sorrel_cream_bloom(c, 5, 11, large=True)
    sorrel_cream_bloom(c, 15, 11, large=False)
    sorrel_cream_bloom(c, 21, 13, large=True)
    sorrel_cream_bloom(c, 9, 21, large=True)
    sorrel_cream_bloom(c, 19, 20, large=True)

    return c.save(OUT_DIR / "bd-eco-flora-wood-sorrel.png")


# ── 2. bd-eco-flora-moss-cushion (32x16, 2x1, formClass=C, decal=True) ──


def moss_pillow(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, bright_crown: bool = True, seed: int = 1) -> None:
    """Sculpt one plump 3/4 Leucobryum moss pillow (broad sunlit top dome + stepped velvet belly + LR tuck)."""
    for dy in range(h):
        inset = 2 if dy in (0, h - 1) else (1 if dy in (1, h - 2) else 0)
        for dx in range(inset, w - inset):
            ny, nx = dy / max(1.0, h - 1), dx / max(1.0, w - 1)
            base_t = 4 if (ny < 0.48 and nx < 0.72) else (3 if ny < 0.72 and nx < 0.84 else (2 if ny < 0.88 else 1))
            _, tt = tex_cluster(x + dx, y + dy, "moss", base_t, s=seed, scale=3, amt=0.26)
            c.P(x + dx, y + dy, "moss", max(1, min(4, tt)))

    # Sunlit 45-deg top-left chartreuse velvet crown pad (sel-out directly open to sky)
    cw = max(3, (w - 4) // 2 + 1)
    pad(c, x + 2, y, cw, 2, "moss", 4, notch=0)
    if bright_crown:
        c.R(x + 2, y + 1, cw, 2, "moss", 5)
        c.R(x + 3, y, max(2, cw - 1), 1, "moss", 5)
    c.R(x + 1, y + 1, 2, max(2, h // 2 - 1), "moss", 4)

    # Shaded bottom-right tucked cushion belly & 1px lower-right contact shadow
    c.R(x + w // 2, y + h - 2, max(2, w // 2 - 1), 1, "moss", 1)
    c.R(x + 2, y + h - 1, max(2, w - 4), 1, "moss", 1)
    c.R(x + w - 2, y + 2, 1, max(2, h - 4), "moss", 1)
    contact_lr(c, x + 3, y + h, max(2, w - 5), 1, mat="moss", t=0)
    contact_lr(c, x + w - 1, y + 3, 1, max(2, h - 4), mat="moss", t=0)


def gen_flora_moss_cushion() -> Path:
    """bd-eco-flora-moss-cushion (32x16, 2x1, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 16, RAMPS)

    # 6 overlapping plump 3/4 moss pillows staggered back -> mid -> foreground across 32x16
    moss_pillow(c, 10, 1, 11, 7, bright_crown=True, seed=3)
    moss_pillow(c, 19, 2, 10, 7, bright_crown=False, seed=7)
    carve_crevice(c, 19, 3, 2, 5, 1)

    moss_pillow(c, 2, 4, 11, 8, bright_crown=True, seed=11)
    carve_crevice(c, 11, 5, 3, 4, 0)

    moss_pillow(c, 17, 6, 11, 8, bright_crown=True, seed=17)
    carve_crevice(c, 17, 6, 9, 1, 1)

    moss_pillow(c, 8, 7, 11, 7, bright_crown=True, seed=23)
    carve_crevice(c, 9, 7, 8, 1, 1)
    carve_crevice(c, 18, 8, 2, 5, 0)

    moss_pillow(c, 25, 8, 6, 6, bright_crown=False, seed=29)

    # Subtle dark woodland humus/bark crumbs tucked only under cushion base crevices
    c.R(5, 12, 3, 2, "bark", 1)
    c.R(5, 12, 2, 1, "bark", 2)
    c.R(22, 13, 2, 2, "bark", 0)
    c.P(22, 13, "bark", 1)

    return c.save(OUT_DIR / "bd-eco-flora-moss-cushion.png")


# ── 3. bd-eco-flora-wild-garlic (32x16, 2x1, formClass=C, decal=True) ──


def garlic_blade(
    c: MaterialCanvas, pts: Sequence[tuple[int, int]], *, w: int = 4, lit: bool = True, hi: bool = False
) -> None:
    """Broad 3-4px wide elliptical-lanceolate 3/4 wild-garlic (산마늘) leaf blade with folded midrib."""
    t_top, t_fold, t_low = (4, 3, 2) if lit else (3, 2, 1)
    total = max(1, len(pts) - 1)
    for idx, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(steps + 1):
            prog = (idx + k / steps) / total
            px = round(x0 + (x1 - x0) * k / steps)
            py = round(y0 + (y1 - y0) * k / steps)
            # Swell broad elliptical belly in mid-blade, taper smoothly to 2px tip
            bw = w if 0.22 <= prog <= 0.68 else max(2, w - 1)
            c.HL(px, py, bw, "foliage", 5 if (hi and 0.25 <= prog <= 0.62) else t_top)
            c.HL(px, py + 1, bw, "foliage", t_fold)
            if bw >= 3:
                c.P(px + bw - 1, py + 1, "foliage", t_low)
                c.HL(px + 1, py + 2, bw - 1, "foliage", t_low)


def garlic_rosette(c: MaterialCanvas, cx: int, cy: int, *, main: bool = True) -> None:
    """Broad-leaved 3/4 wild-garlic basal clump with sweeping broad blades & subtle LR contact shadow."""
    pad(c, cx - 3, cy - 1, 7, 4, "foliage", 1, notch=15)
    w_b = 4 if main else 3
    garlic_blade(c, [(cx - 1, cy), (cx - 4, cy - 3), (cx - 7, cy - 4)], w=w_b, lit=True, hi=main)
    garlic_blade(c, [(cx + 1, cy), (cx + 4, cy - 3), (cx + 6, cy - 4)], w=3, lit=False)
    garlic_blade(c, [(cx - 1, cy + 1), (cx - 5, cy + 1), (cx - 8, cy + 2)], w=w_b, lit=True, hi=True)
    garlic_blade(c, [(cx + 1, cy + 1), (cx + 5, cy + 2), (cx + 7, cy + 3)], w=3, lit=False)
    if main:
        garlic_blade(c, [(cx - 1, cy + 1), (cx, cy + 3), (cx + 2, cy + 4)], w=3, lit=True)

    c.R(cx - 1, cy, 3, 2, "foliage", 1)
    contact_lr(c, cx + 3, cy + 4, 5, 1, mat="foliage", t=0)
    contact_lr(c, cx - 5, cy + 4, 4, 1, mat="foliage", t=0)


def garlic_cream_bud(c: MaterialCanvas, sx: int, sy: int, bx: int, by: int, *, plump: bool = True) -> None:
    """2px green scape stalk + compact pointed 3/4 Allium cream bud in pale sage spathe."""
    steps = max(abs(bx - sx), abs(by - sy), 1)
    for k in range(steps + 1):
        px = round(sx + (bx - sx) * k / steps)
        py = round(sy + (by - sy) * k / steps)
        c.P(px, py, "foliage", 4)
        c.P(px + 1, py, "foliage", 2)

    if plump:
        c.R(bx, by, 3, 2, "bloom", 3)
        c.R(bx + 1, by - 1, 2, 1, "bloom", 3)
        c.R(bx + 1, by + 1, 2, 1, "stone", 4)
        c.R(bx, by + 2, 2, 1, "stone", 3)
    else:
        c.R(bx, by, 2, 2, "bloom", 3)
        c.P(bx + 1, by + 1, "stone", 4)
        c.R(bx, by + 2, 2, 1, "stone", 3)


def gen_flora_wild_garlic() -> Path:
    """bd-eco-flora-wild-garlic (32x16, 2x1, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 16, RAMPS)

    # 3 staggered 3/4 wild-garlic broad-leaf rosettes
    garlic_rosette(c, 16, 7, main=False)
    garlic_rosette(c, 9, 9, main=True)
    carve_crevice(c, 14, 7, 2, 5, 0)
    garlic_rosette(c, 23, 10, main=True)

    # 4 tiny cream Allium umbel buds staggered organically in height & Y-depth (not a flat line)
    garlic_cream_bud(c, 9, 8, 7, 2, plump=True)
    garlic_cream_bud(c, 17, 7, 18, 2, plump=False)
    garlic_cream_bud(c, 11, 10, 12, 6, plump=False)
    garlic_cream_bud(c, 23, 10, 25, 5, plump=True)

    return c.save(OUT_DIR / "bd-eco-flora-wild-garlic.png")


# ── 4. bd-eco-fungi-redcap-family (32x32, 2x2, formClass=B, decal=False) ──


def sculpt_moss_bed(c: MaterialCanvas) -> None:
    """Multi-lobed 3/4 mossy woodland cushion bed cradling the toadstool family (y=21..29)."""
    for cx, cy, w, h, t in ((10, 24, 9, 5, 3), (16, 23, 10, 5, 3), (22, 25, 9, 5, 2), (8, 26, 8, 4, 4), (15, 27, 11, 4, 2), (23, 27, 8, 4, 1)):
        tuft(c, cx, cy, w, h, t, mat="moss")
    c.R(5, 24, 4, 2, "moss", 5)
    c.R(9, 22, 4, 2, "moss", 4)
    c.R(7, 28, 8, 1, "moss", 1)
    c.R(15, 28, 11, 1, "moss", 0)


def paint_stalk(c: MaterialCanvas, x: int, y0: int, y1: int, w: int, *, ring: bool = False) -> None:
    """Chunky 3-6px cylindrical 3/4 cream toadstool stalk with under-cap cast shadow & bulbous base."""
    for py in range(y0, y1):
        bulb = 1 if (py >= y1 - 3 and w >= 4) else 0
        sx, sw = x - (bulb // 2), w + bulb
        for dx in range(sw):
            if py <= y0 + 1:
                mat, t = ("bark", 1) if dx >= sw - 2 else ("wood", 2 if dx == 0 else 1)
            elif dx == 0:
                mat, t = ("fungi", 3) if py < y1 - 1 else ("stone", 4)
            elif dx < sw - 2:
                mat, t = ("stone", 4)
            elif dx == sw - 2:
                mat, t = ("wood", 3)
            else:
                mat, t = ("wood", 2) if py < y1 - 2 else ("bark", 1)
            c.P(sx + dx, py, mat, t)

    if ring and (y1 - y0) >= 6:
        ry = y0 + 3
        c.R(x - 1, ry, w + 1, 1, "fungi", 3)
        c.R(x + w - 1, ry, 2, 1, "stone", 4)
        c.R(x, ry + 1, w, 1, "wood", 2)


def paint_redcap(c: MaterialCanvas, cx: int, cy: int, w: int, h: int, spots: Sequence[tuple[int, int, int, int, bool]]) -> None:
    """Sculpt a 3/4 domed crimson toadstool cap (40% top plane, sel-out top-left, chunky cream spots)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        if dy == 0:
            ins = 4 if w >= 12 else (3 if w >= 9 else 2)
        elif dy == 1:
            ins = 2 if w >= 10 else 1
        elif (dy == 2 and w >= 12) or dy == h - 1:
            ins = 1
        else:
            ins = 0

        ny = dy / max(1.0, h - 1)
        for dx in range(ins, w - ins):
            nx = dx / max(1.0, w - 1)
            # Rich crimson cap body (#8c2a24) + crisp top-left coral-russet rim + dark under-brim lip
            if dy == h - 1:
                mat, t = ("bark", 0 if nx > 0.45 else 1)
            elif (dy == h - 2 and nx > 0.65) or (nx > 0.86 and ny > 0.38):
                mat, t = ("bark", 1)
            elif ny < 0.24 and nx < 0.36:
                mat, t = ("fungi", 2)
            elif (ny < 0.38 and nx < 0.48) or (nx < 0.24 and ny < 0.62):
                mat, t = ("fungi", 1)
            else:
                mat, t = ("fungi", 0)
            c.P(x0 + dx, y0 + dy, mat, t)

    for sx, sy, sw, sh, lit_spot in spots:
        for dy in range(sh):
            for dx in range(sw):
                px, py = x0 + sx + dx, y0 + sy + dy
                if c.on(px, py):
                    use_cream = lit_spot and not (dx == sw - 1 and dy == sh - 1 and sw >= 3)
                    c.P(px, py, "fungi" if use_cream else "stone", 3 if use_cream else 4)


def gen_fungi_redcap_family() -> Path:
    """bd-eco-fungi-redcap-family (32x32, 2x2, formClass=B, decal=False)."""
    c = MaterialCanvas(32, 32, RAMPS)
    sculpt_moss_bed(c)

    # Medium back-right sibling (cx=22, cy=14, 11x7 cap)
    paint_stalk(c, 20, 17, 25, 4, ring=False)
    contact_lr(c, 20, 24, 5, 2, mat="moss", t=0)
    paint_redcap(c, 22, 14, 11, 7, spots=((2, 1, 3, 2, True), (7, 2, 2, 2, False), (4, 4, 2, 2, True)))

    # Tall hero mother toadstool (cx=11, cy=10, 15x9 cap, ringed bulbous stalk)
    paint_stalk(c, 9, 14, 25, 5, ring=True)
    carve_crevice(c, 17, 13, 2, 4, 0, mats=("fungi", "bark"))
    paint_redcap(
        c, 11, 10, 15, 9,
        spots=((4, 1, 3, 2, True), (9, 1, 2, 2, True), (2, 4, 3, 2, True), (7, 4, 3, 2, True), (11, 5, 2, 2, False)),
    )

    # Plump foreground baby button toadstool (cx=16, cy=20, 8x5 cap overlapping lower-front)
    paint_stalk(c, 15, 22, 27, 3, ring=False)
    c.R(14, 26, 5, 1, "moss", 1)
    c.R(17, 26, 3, 2, "moss", 0)
    paint_redcap(c, 16, 20, 8, 5, spots=((2, 1, 2, 2, True), (5, 2, 2, 2, False)))

    # Foreground moss tufts hugging stalks + grounded 2px opaque foot_shadow
    c.R(7, 24, 3, 2, "moss", 4)
    c.R(12, 25, 3, 2, "moss", 3)
    c.R(23, 24, 3, 2, "moss", 2)
    c.foot_shadow(5, 28, 22, h=2, mat="foliage", t=0)
    return c.save(OUT_DIR / "bd-eco-fungi-redcap-family.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for p in (
        gen_flora_wood_sorrel(),
        gen_flora_moss_cushion(),
        gen_flora_wild_garlic(),
        gen_fungi_redcap_family(),
    ):
        print(f"Generated {p.name}")


if __name__ == "__main__":
    main()
