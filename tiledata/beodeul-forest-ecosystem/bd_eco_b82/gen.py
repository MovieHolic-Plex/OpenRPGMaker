#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b82 (4 sprites).

Generates ONLY the 4 target PNGs into pieces/:
  - bd-eco-flora-lily-valley.png      (32x32, 2x2, formClass=C, decal=True)
  - bd-eco-flora-spider-lily-red.png  (32x32, 2x2, formClass=C, decal=True)
  - bd-eco-flora-dandelion-clover.png (32x32, 2x2, formClass=C, decal=True)
  - bd-eco-flora-wild-orchid.png      (32x16, 2x1, formClass=B, decal=False)
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Sequence

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

REPO = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
PALETTE_PATH = REPO / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO / "tiledata/beodeul-forest-ecosystem/bd_eco_b82/pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 15) -> None:
    """Chunky 2-8px stepped pixel pad with optional notched corners (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def tuft(c: MaterialCanvas, cx: int, cy: int, w: int, h: int, tone: int, *, mat: str) -> None:
    """Crisp diamond-stepped 3-8px leaf/moss tuft cluster."""
    w, h = max(3, w), max(3, h)
    x0, y0 = cx - w // 2, cy - h // 2
    pad(c, x0, y0 + 1, w, max(2, h - 2), mat, tone, notch=15)
    pad(c, x0 + 1, y0, max(2, w - 2), h, mat, tone, notch=15)


def contact_lr(c: MaterialCanvas, x: int, y: int, w: int, h: int = 1, *, mat: str = "oak_foliage", t: int = 0) -> None:
    """Subtle 1px lower-right contact shadow on transparent pixels for walkable decal=True mats."""
    for dy in range(h):
        for dx in range(w):
            if not c.on(x + dx, y + dy):
                c.P(x + dx, y + dy, mat, t)


def carve_crevice(
    c: MaterialCanvas, x: int, y: int, w: int, h: int, tone: int = 1, mats: Sequence[str] | None = None
) -> None:
    """Darken an inter-lobe crease strictly on existing material pixels."""
    for dy in range(h):
        for dx in range(w):
            cur = c.get(x + dx, y + dy)
            if cur is not None and (mats is None or cur[0] in mats):
                c.P(x + dx, y + dy, cur[0], min(cur[1], tone))


def seal_pinholes(c: MaterialCanvas, fill_mat: str, fill_t: int) -> None:
    """Eliminate accidental 1-2px enclosed interior transparent pinholes while keeping outer notches crisp."""
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            if not c.on(x, y):
                nbrs = sum(1 for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if c.on(x + ox, y + oy))
                if nbrs >= 3:
                    c.P(x, y, fill_mat, fill_t)


# ── 1. bd-eco-flora-lily-valley (32x32, 2x2, formClass=C, decal=True) ──


def broad_dark_leaf(
    c: MaterialCanvas,
    pts: Sequence[tuple[int, int]],
    *,
    max_w: int = 4,
    lit_left: bool = True,
    bright_rib: bool = False,
) -> None:
    """Sculpt a broad, glossy dark-green elliptic-lanceolate Convallaria leaf blade in 3/4."""
    total = max(1, len(pts) - 1)
    for idx, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(steps + 1):
            prog = (idx + k / steps) / total
            px = round(x0 + (x1 - x0) * k / steps)
            py = round(y0 + (y1 - y0) * k / steps)
            bw = max_w if 0.18 <= prog <= 0.72 else max(2, max_w - 1)
            if prog > 0.88:
                bw = 2
            if lit_left:
                c.HL(px, py, bw, "lush_green", 4 if (bright_rib and 0.22 <= prog <= 0.65) else 3)
                c.HL(px, py + 1, bw, "oak_foliage", 3 if bright_rib else 2)
                if bw >= 3:
                    c.P(px + bw - 1, py + 1, "pine_teal", 1)
                    c.HL(px + 1, py + 2, bw - 1, "oak_foliage", 1)
            else:
                c.HL(px, py, bw, "oak_foliage", 3)
                c.HL(px, py + 1, bw, "pine_teal", 2)
                if bw >= 3:
                    c.P(px, py, "lush_green", 3)
                    c.HL(px + 1, py + 2, bw - 1, "oak_foliage", 1)


def white_bell_bloom(c: MaterialCanvas, x: int, y: int, *, large: bool = True) -> None:
    """Chunky 3x3 / 3x2 pendulous white Convallaria bell cup (open sunlit top-left, cool pearl skirt)."""
    if large:
        c.R(x, y, 2, 2, "birch_cream", 6)
        c.P(x + 2, y, "roman_marble", 6)
        c.R(x + 1, y + 1, 2, 1, "roman_marble", 5)
        c.P(x, y + 2, "roman_marble", 6)
        c.R(x + 1, y + 2, 2, 1, "slate_stone", 4)
    else:
        c.R(x, y, 2, 1, "birch_cream", 6)
        c.P(x, y + 1, "roman_marble", 6)
        c.R(x + 1, y + 1, 2, 1, "slate_stone", 4)


def lily_valley_rosette(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    *,
    arch_dx: int = 1,
    hero: bool = True,
) -> None:
    """One 3/4 broad-leaf Convallaria rosette + non-colliding arching stem of hanging white bells."""
    # Deep forest-green leaf cradle behind the bell arc so white bells contrast cleanly against dark leaves
    pad(c, cx - 5, cy - 5, 11, 8, "oak_foliage", 1, notch=15)
    w_leaf = 5 if hero else 4
    broad_dark_leaf(c, [(cx - 1, cy), (cx - 4, cy - 3), (cx - 7, cy - 6)], max_w=w_leaf, lit_left=True, bright_rib=hero)
    broad_dark_leaf(c, [(cx + 1, cy), (cx + 4, cy - 3), (cx + 6, cy - 5)], max_w=4, lit_left=False)
    broad_dark_leaf(c, [(cx - 2, cy + 1), (cx - 5, cy + 1), (cx - 7, cy + 2)], max_w=3, lit_left=True)
    if hero:
        broad_dark_leaf(c, [(cx + 1, cy + 1), (cx + 4, cy + 2), (cx + 6, cy + 3)], max_w=3, lit_left=False)
    c.R(cx - 1, cy, 3, 2, "oak_foliage", 0)
    contact_lr(c, cx - 3, cy + 3, 9, 1, mat="oak_foliage", t=0)

    # Graceful 1-direction arching flower scape + 3 separated drooping white bell cups
    s0 = (cx, cy - 1)
    s1 = (cx + arch_dx, cy - 5)
    s2 = (cx + arch_dx * 4, cy - 8)
    s3 = (cx + arch_dx * 7, cy - 8)
    for (x0, y0), (x1, y1) in ((s0, s1), (s1, s2), (s2, s3)):
        c.line(x0, y0, x1, y1, "lush_green", 5)
        c.line(x0, y0 + 1, x1, y1 + 1, "oak_foliage", 2)

    b_offs = ((1, -4, True), (4, -6, True), (7, -7, False)) if arch_dx > 0 else ((-3, -4, True), (-6, -6, True), (-9, -7, False))
    for ox, oy, lg in b_offs:
        bx, by = cx + ox, cy + oy
        c.P(bx + 1, by - 1, "lush_green", 4)
        white_bell_bloom(c, bx, by, large=lg)


def gen_flora_lily_valley() -> Path:
    """bd-eco-flora-lily-valley (32x32, 2x2, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 32, RAMPS)
    for mx, my, mw, mh, mat, t in (
        (5, 9, 12, 7, "oak_foliage", 1),
        (16, 12, 11, 7, "pine_teal", 1),
        (5, 19, 13, 8, "oak_foliage", 1),
        (16, 21, 11, 7, "pine_teal", 1),
    ):
        pad(c, mx, my, mw, mh, mat, t, notch=15)

    # 3 well-separated arching bell racemes + 1 leafy bud shoot (zero stem collisions!)
    lily_valley_rosette(c, 9, 11, arch_dx=1, hero=True)
    lily_valley_rosette(c, 21, 14, arch_dx=1, hero=False)
    carve_crevice(c, 15, 11, 3, 6, 1, mats=("lush_green", "pine_teal", "oak_foliage"))
    lily_valley_rosette(c, 9, 23, arch_dx=1, hero=True)
    carve_crevice(c, 15, 21, 3, 6, 0, mats=("lush_green", "pine_teal", "oak_foliage"))
    lily_valley_rosette(c, 23, 25, arch_dx=-1, hero=False)
    seal_pinholes(c, "oak_foliage", 1)
    return c.save(OUT_DIR / "bd-eco-flora-lily-valley.png")


# ── 2. bd-eco-flora-spider-lily-red (32x32, 2x2, formClass=C, decal=True) ──


def spider_moss_cushion(c: MaterialCanvas, x: int, y: int, w: int, h: int, seed: int) -> None:
    """Stepped 3/4 woodland moss turf cushion for walkable spider-lily base (no box shadow)."""
    for dy in range(h):
        ins = 2 if dy in (0, h - 1) else (1 if dy in (1, h - 2) else 0)
        for dx in range(ins, w - ins):
            ny, nx = dy / max(1.0, h - 1), dx / max(1.0, w - 1)
            bt = 4 if (ny < 0.45 and nx < 0.65) else (3 if ny < 0.72 and nx < 0.82 else 2)
            _, tt = tex_cluster(x + dx, y + dy, "moss_olive", bt, s=seed, scale=3, amt=0.28)
            c.P(x + dx, y + dy, "moss_olive", max(1, min(5, tt)))
    c.R(x + 2, y, max(2, w // 2 - 1), 2, "moss_olive", 4)
    c.R(x + 2, y + 1, max(2, w // 3), 1, "moss_olive", 5)
    c.R(x + 2, y + h - 1, max(2, w - 4), 1, "oak_foliage", 1)
    contact_lr(c, x + 3, y + h, max(2, w - 5), 1, mat="oak_foliage", t=0)


def spider_lily_umbel(c: MaterialCanvas, cx: int, cy: int, base_y: int, *, large: bool = True) -> None:
    """Leafless 2px jade scape + jagged 3/4 vivid crimson Lycoris radiata starburst umbel & stamens."""
    for py in range(cy + 2, base_y + 1):
        c.P(cx - 1, py, "pine_teal", 4 if py < base_y - 2 else 3)
        c.P(cx, py, "oak_foliage", 2 if py < base_y - 1 else 1)
    c.R(cx - 2, base_y, 4, 1, "oak_foliage", 1)

    # Vivid true-crimson jagged stepped starburst rays (fungi_berry #8c2a24/#b84434 + maple_crimson)
    if large:
        c.R(cx - 3, cy - 2, 6, 4, "fungi_berry", 1)
        for dx, dy, rw, rh, mat, t in (
            (-5, -2, 3, 2, "maple_crimson", 4),
            (-4, -3, 3, 2, "maple_crimson", 5),
            (-1, -4, 3, 2, "fungi_berry", 3),
            (2, -3, 3, 2, "maple_crimson", 4),
            (3, -1, 3, 2, "fungi_berry", 1),
            (-5, 0, 3, 2, "fungi_berry", 3),
            (-3, 2, 3, 2, "maple_crimson", 3),
            (0, 2, 3, 2, "maple_crimson", 2),
            (2, 1, 3, 2, "maple_crimson", 2),
        ):
            c.R(cx + dx, cy + dy, rw, rh, mat, t)
        c.R(cx - 1, cy - 1, 3, 2, "maple_crimson", 1)
        c.R(cx + 1, cy + 2, 3, 1, "maple_crimson", 1)
        # Sweeping 2px arched stamen tips + warm coral/amber anther highlights
        c.R(cx - 6, cy - 3, 2, 1, "maple_crimson", 6)
        c.R(cx - 2, cy - 5, 2, 1, "maple_crimson", 6)
        c.P(cx - 2, cy - 5, "autumn_amber", 5)
        c.R(cx + 4, cy - 4, 2, 1, "maple_crimson", 5)
        c.R(cx + 5, cy - 1, 2, 1, "maple_crimson", 4)
    else:
        c.R(cx - 2, cy - 2, 5, 3, "fungi_berry", 1)
        for dx, dy, rw, rh, mat, t in (
            (-4, -2, 3, 2, "maple_crimson", 5),
            (-1, -3, 3, 2, "fungi_berry", 3),
            (2, -2, 2, 2, "maple_crimson", 4),
            (-4, 0, 3, 2, "fungi_berry", 3),
            (-2, 1, 3, 2, "maple_crimson", 3),
            (1, 1, 3, 2, "maple_crimson", 2),
        ):
            c.R(cx + dx, cy + dy, rw, rh, mat, t)
        c.R(cx - 1, cy - 1, 2, 2, "maple_crimson", 1)
        c.R(cx - 5, cy - 2, 2, 1, "maple_crimson", 6)
        c.R(cx - 1, cy - 4, 2, 1, "maple_crimson", 6)
        c.R(cx + 3, cy - 3, 2, 1, "maple_crimson", 5)


def gen_flora_spider_lily_red() -> Path:
    """bd-eco-flora-spider-lily-red (32x32, 2x2, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 32, RAMPS)
    # Asymmetric diagonal mossy woodland turf cushions (y=14..29)
    spider_moss_cushion(c, 5, 14, 11, 6, seed=5)
    spider_moss_cushion(c, 16, 16, 11, 6, seed=11)
    carve_crevice(c, 15, 16, 2, 4, 1)
    spider_moss_cushion(c, 3, 20, 12, 7, seed=19)
    spider_moss_cushion(c, 13, 22, 13, 7, seed=27)
    carve_crevice(c, 13, 22, 2, 5, 1)
    c.R(10, 26, 3, 2, "oak_bark", 1)
    c.R(21, 27, 3, 2, "oak_bark", 0)

    # 5 Y-staggered vivid crimson spider-lily stalks & starburst crowns
    spider_lily_umbel(c, 10, 6, 16, large=True)
    spider_lily_umbel(c, 22, 8, 18, large=False)
    spider_lily_umbel(c, 7, 15, 23, large=False)
    spider_lily_umbel(c, 19, 15, 25, large=True)
    spider_lily_umbel(c, 13, 21, 27, large=False)
    return c.save(OUT_DIR / "bd-eco-flora-spider-lily-red.png")


# ── 3. bd-eco-flora-dandelion-clover (32x32, 2x2, formClass=C, decal=True) ──


def clover_trefoil(c: MaterialCanvas, cx: int, cy: int, *, sunny: bool = True, chevron: bool = False) -> None:
    """Chunky 3/4 trifoliate white-clover leaf pad (3 distinct stepped leaflets + dark center dimple)."""
    contact_lr(c, cx, cy + 3, 4, 1, mat="oak_foliage", t=0)
    c.R(cx - 4, cy - 2, 3, 3, "lush_green", 5 if sunny else 4)
    c.R(cx - 3, cy - 3, 2, 2, "lush_green", 6 if sunny else 5)
    c.R(cx + 1, cy - 2, 3, 3, "lush_green", 4 if sunny else 3)
    c.R(cx + 1, cy - 3, 2, 2, "lush_green", 5 if sunny else 4)
    c.R(cx - 2, cy + 1, 4, 2, "lush_green", 3)
    c.R(cx - 1, cy + 2, 3, 2, "oak_foliage", 2)
    c.R(cx - 1, cy - 1, 2, 2, "oak_foliage", 1)
    if chevron:
        c.HL(cx - 3, cy - 1, 2, "pine_teal", 6)
        c.HL(cx + 1, cy - 1, 2, "pine_teal", 5)


def dandelion_gold_head(c: MaterialCanvas, x: int, y: int, *, hero: bool = True) -> None:
    """3/4 foreshortened flat-topped golden dandelion ray blossom + jagged basal toothed leaves."""
    c.R(x - 3, y + 2, 3, 2, "oak_foliage", 5)
    c.R(x + 4, y + 2, 3, 2, "oak_foliage", 3)
    c.R(x, y + 3, 4, 2, "oak_foliage", 2)
    if hero:
        c.R(x, y, 5, 3, "ginkgo_gold", 4)
        c.R(x + 1, y - 1, 3, 1, "ginkgo_gold", 5)
        c.R(x - 1, y + 1, 2, 2, "ginkgo_gold", 5)
        c.R(x, y, 3, 2, "ginkgo_gold", 5)
        c.R(x + 2, y + 1, 2, 2, "ginkgo_gold", 3)
        c.R(x + 1, y + 2, 4, 2, "autumn_amber", 3)
        c.R(x + 3, y + 2, 2, 2, "ginkgo_gold", 2)
    else:
        c.R(x, y, 4, 3, "ginkgo_gold", 4)
        c.R(x, y, 2, 2, "ginkgo_gold", 5)
        c.R(x + 1, y - 1, 2, 1, "ginkgo_gold", 5)
        c.R(x + 1, y + 2, 3, 1, "autumn_amber", 3)
        c.R(x + 2, y + 1, 2, 2, "ginkgo_gold", 3)


def dandelion_puffball(c: MaterialCanvas, x: int, y: int) -> None:
    """Airy 3/4 stepped white dandelion seed globe (open snowy top-left, misty slate bottom-right)."""
    c.R(x + 2, y + 4, 2, 2, "moss_olive", 3)
    tuft(c, x + 2, y + 2, 5, 4, 5, mat="roman_marble")
    c.R(x + 1, y, 2, 2, "birch_cream", 6)
    c.R(x, y + 1, 2, 2, "roman_marble", 6)
    c.R(x + 2, y + 2, 2, 1, "oak_bark", 3)
    c.R(x + 2, y + 3, 3, 1, "slate_stone", 4)
    c.R(x + 3, y + 1, 2, 2, "slate_stone", 4)


def gen_flora_dandelion_clover() -> Path:
    """bd-eco-flora-dandelion-clover (32x32, 2x2, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 32, RAMPS)
    for mx, my, mw, mh, mat, mt in (
        (6, 5, 12, 7, "oak_foliage", 2),
        (16, 6, 11, 7, "oak_foliage", 1),
        (3, 12, 14, 8, "lush_green", 2),
        (15, 13, 13, 8, "oak_foliage", 2),
        (5, 19, 13, 7, "oak_foliage", 2),
        (16, 20, 11, 7, "oak_foliage", 1),
    ):
        pad(c, mx, my, mw, mh, mat, mt, notch=15)

    for cx, cy, sun, chev in (
        (9, 7, True, True),
        (16, 8, False, False),
        (23, 8, True, False),
        (6, 14, True, True),
        (13, 14, True, False),
        (20, 14, True, True),
        (26, 16, False, False),
        (8, 21, True, False),
        (15, 20, False, True),
        (11, 25, True, True),
        (21, 24, True, False),
    ):
        clover_trefoil(c, cx, cy, sunny=sun, chevron=chev)

    dandelion_gold_head(c, 8, 5, hero=True)
    dandelion_gold_head(c, 20, 5, hero=False)
    dandelion_puffball(c, 14, 8)
    dandelion_gold_head(c, 5, 16, hero=False)
    dandelion_gold_head(c, 16, 14, hero=True)
    dandelion_puffball(c, 24, 13)
    dandelion_puffball(c, 9, 21)
    dandelion_gold_head(c, 20, 22, hero=True)
    seal_pinholes(c, "oak_foliage", 1)
    return c.save(OUT_DIR / "bd-eco-flora-dandelion-clover.png")


# ── 4. bd-eco-flora-wild-orchid (32x16, 2x1, formClass=B, decal=False) ──


def orchid_blade(c: MaterialCanvas, rows: Sequence[tuple[int, int, int]], *, sunny: bool = True) -> None:
    """Graceful 2-3px wide arching monocot orchid blade (lit upper-left ridge, shaded underside)."""
    for idx, (x0, x1, y) in enumerate(rows):
        top_t = (6 if idx < len(rows) // 2 else 5) if sunny else 4
        c.P(x0, y, "lush_green", top_t)
        for xm in range(x0 + 1, x1):
            c.P(xm, y, "lush_green", 4 if sunny else 3)
        if x1 > x0:
            c.P(x1, y, "oak_foliage", 2 if idx < len(rows) - 2 else 1)


def orchid_floret(c: MaterialCanvas, x: int, y: int, *, pink_lead: bool = True) -> None:
    """Notched 4x3 winged butterfly-lip violet-pink orchid floret (zero boxy 4x3 fillRects)."""
    # Notched dorsal sepal + winged lateral petals (open sunlit top-left)
    c.R(x + 1, y, 2, 1, "cherry_pink" if pink_lead else "wisteria_violet", 5 if pink_lead else 6)
    c.R(x, y + 1, 2, 1, "cherry_pink", 5 if pink_lead else 4)
    c.R(x + 2, y + 1, 2, 1, "wisteria_violet", 5)
    # Tiny crisp cream-gold column eye + flared royal-violet labellum lip
    c.P(x + 1, y + 1, "birch_cream", 6)
    c.R(x + 1, y + 2, 2, 1, "wisteria_violet", 3)
    c.P(x, y + 2, "cherry_pink", 3)
    c.P(x + 3, y + 2, "wisteria_violet", 2)


def orchid_spike(
    c: MaterialCanvas,
    stem_pts: Sequence[tuple[int, int]],
    florets: Sequence[tuple[int, int, bool]],
    bud: tuple[int, int],
) -> None:
    """Graceful arching green orchid raceme stem adorned with staggered winged violet-pink florets."""
    for (x0, y0), (x1, y1) in zip(stem_pts, stem_pts[1:]):
        c.line(x0, y0, x1, y1, "lush_green", 4)
        c.line(x0 + 1, y0, x1 + 1, y1, "oak_foliage", 2)
    bx, by = bud
    c.R(bx, by, 2, 2, "cherry_pink", 5)
    c.P(bx + 1, by + 1, "wisteria_violet", 4)
    for fx, fy, pl in florets:
        orchid_floret(c, fx, fy, pink_lead=pl)


def gen_flora_wild_orchid() -> Path:
    """bd-eco-flora-wild-orchid (32x16, 2x1, formClass=B, decal=False)."""
    c = MaterialCanvas(32, 16, RAMPS)

    # 1) Two overlapping 3/4 mossy pseudobulb & humus tussocks (not a flat horizontal brown bar)
    tuft(c, 11, 12, 9, 4, 3, mat="moss_olive")
    tuft(c, 20, 13, 9, 3, 2, mat="moss_olive")
    c.R(8, 11, 3, 2, "moss_olive", 5)
    c.R(11, 13, 4, 2, "oak_bark", 2)
    c.R(20, 13, 4, 2, "oak_bark", 1)

    # 2) Tall sweeping 2-3px arching monocot orchid blades interweaving with spikes (y=4..13)
    orchid_blade(c, [(3, 4, 6), (4, 6, 7), (5, 8, 8), (6, 9, 9), (8, 10, 10), (9, 11, 11)], sunny=True)
    orchid_blade(c, [(1, 3, 11), (3, 5, 10), (5, 8, 10), (7, 10, 11), (8, 11, 12)], sunny=True)
    orchid_blade(c, [(15, 16, 5), (14, 16, 6), (13, 16, 7), (12, 15, 8), (11, 14, 9), (11, 13, 11)], sunny=True)
    orchid_blade(c, [(16, 18, 9), (17, 20, 10), (18, 21, 11), (18, 21, 12)], sunny=False)
    orchid_blade(c, [(27, 28, 6), (25, 27, 7), (24, 26, 8), (22, 25, 9), (21, 24, 10), (20, 23, 11)], sunny=False)
    orchid_blade(c, [(29, 30, 11), (27, 29, 10), (25, 28, 11), (23, 26, 12)], sunny=False)
    orchid_blade(c, [(12, 15, 11), (13, 16, 12), (14, 17, 13)], sunny=True)

    # 3) 3 asymmetrically staggered arching violet-pink wild orchid raceme spikes
    orchid_spike(c, [(10, 11), (9, 6), (8, 1)], [(6, 2, True), (8, 5, False), (6, 8, True)], bud=(7, 0))
    orchid_spike(c, [(19, 12), (19, 7), (18, 2)], [(17, 3, False), (16, 6, True), (18, 9, False)], bud=(17, 1))
    orchid_spike(c, [(22, 12), (24, 9), (26, 5)], [(24, 5, True), (23, 8, False)], bud=(26, 4))

    # 4) Grounded 2px opaque contact shadow under the two staggered tussocks
    c.foot_shadow(6, 14, 20, h=2, mat="oak_foliage", t=0)
    return c.save(OUT_DIR / "bd-eco-flora-wild-orchid.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for p in (
        gen_flora_lily_valley(),
        gen_flora_spider_lily_red(),
        gen_flora_dandelion_clover(),
        gen_flora_wild_orchid(),
    ):
        print(f"Generated {p.name}")


if __name__ == "__main__":
    main()
