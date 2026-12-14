#!/usr/bin/env python3
"""FM05 fm05_b08 generator: Walkable Orchard & Meadow Ground Decals (5 sprites, decal=True).

Sprites (5):
  - fm-w05-flora-clover-daisy-mat  (32x32, 2x2, formClass=C, decal=True)
  - fm-w05-flora-blossom-petal-mat (32x32, 2x2, formClass=C, decal=True)
  - fm-w05-flora-dandelion-mat     (32x32, 2x2, formClass=C, decal=True)
  - fm-w05-flora-autumn-leaf-mat   (32x32, 2x2, formClass=C, decal=True)
  - fm-w05-water-brook-puddle      (32x32, 2x2, formClass=C, decal=True) [blue water animation hook]
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def paint_spans_clustered(
    c: MaterialCanvas,
    x_off: int,
    y_off: int,
    spans: list[tuple[int, int]],
    mat_a: str,
    mat_b: str,
    base_t: int,
    *,
    seed: int = 1,
) -> None:
    """Paint an organic ground decal patch using 2-4px clusters (never flat solid bars)."""
    h = len(spans)
    for dy, (x0, x1) in enumerate(spans):
        for dx in range(x0, x1 + 1):
            wx, wy = x_off + dx, y_off + dy
            use_b = (h32(wx // 3, wy // 2, seed) % 3 == 0)
            mat = mat_b if use_b else mat_a
            n = c.ramp_len(mat)
            tb = base_t + (1 if dy == 0 else (-1 if dy == h - 1 else 0))
            tb = max(1, min(n - 2, tb))
            _, t = tex_cluster(wx, wy, mat, tb, s=seed + 13, scale=3, amt=0.38)
            c.P(wx, wy, mat, max(0, min(n - 1, t)))


def paint_clover_trefoil(c: MaterialCanvas, x: int, y: int, *, four_leaf: bool = False) -> None:
    """Paint a crisp 3/4 three-leaf or four-leaf clover cluster (~7x6 px)."""
    c.HL(x + 1, y, 2, "green", 5)
    c.HL(x, y + 1, 3, "green", 4)
    c.HL(x + 4, y, 2, "foliage", 6)
    c.HL(x + 4, y + 1, 3, "foliage", 4)
    c.HL(x + 2, y + 2, 3, "foliage", 2)
    if four_leaf:
        c.HL(x + 1, y + 3, 2, "green", 4)
        c.HL(x + 4, y + 3, 2, "moss", 4)
        c.HL(x + 1, y + 4, 2, "foliage", 2)
        c.HL(x + 4, y + 4, 2, "foliage", 1)
    else:
        c.HL(x + 2, y + 3, 3, "moss", 5)
        c.HL(x + 1, y + 4, 5, "foliage", 3)
        c.HL(x + 2, y + 5, 3, "foliage", 1)


def paint_daisy_34(c: MaterialCanvas, x: int, y: int) -> None:
    """Paint a 4x4 3/4 white-and-yellow meadow daisy."""
    c.HL(x + 1, y, 2, "white", 6)
    c.P(x, y + 1, "white", 6)
    c.HL(x + 1, y + 1, 2, "yellow", 5)
    c.P(x + 3, y + 1, "cream", 5)
    c.P(x, y + 2, "cream", 5)
    c.P(x + 1, y + 2, "orange", 4)
    c.HL(x + 2, y + 2, 2, "cream", 4)
    c.HL(x + 1, y + 3, 2, "cream", 3)


def polish_decal(c: MaterialCanvas, *, preserve_mats: tuple[str, ...] = ()) -> None:
    """Remove isolated 1px speckles while preserving soft walkable decal edges (no foot_shadow)."""
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in preserve_mats:
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])


def build_flora_clover_daisy_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-flora-clover-daisy-mat (32x32, decal=True): lush green clover patch with white-and-yellow daisies."""
    c = MaterialCanvas(32, 32, ramps)

    # 6 lush organic clover cushions across all 4 quadrants (~50% transparent meadow breathing room)
    patches = (
        (2, 3, [(2, 9), (1, 11), (0, 12), (0, 12), (0, 11), (1, 10), (3, 8)], 11),
        (16, 2, [(2, 9), (0, 11), (0, 12), (0, 12), (1, 10), (3, 8)], 23),
        (8, 9, [(2, 11), (0, 13), (0, 14), (0, 14), (1, 13), (2, 11)], 37),
        (2, 18, [(2, 10), (0, 12), (0, 13), (0, 12), (0, 11), (1, 10), (3, 8)], 49),
        (16, 17, [(2, 10), (1, 12), (0, 13), (0, 13), (0, 12), (1, 10), (3, 9)], 61),
    )
    for px, py, spans, s in patches:
        paint_spans_clustered(c, px, py, spans, "foliage", "lawn", 3, seed=s)

    # Sculpted 3-leaf & lucky 4-leaf clovers
    paint_clover_trefoil(c, 3, 3, four_leaf=True)
    paint_clover_trefoil(c, 8, 5, four_leaf=False)
    paint_clover_trefoil(c, 18, 2, four_leaf=False)
    paint_clover_trefoil(c, 12, 10, four_leaf=True)
    paint_clover_trefoil(c, 4, 19, four_leaf=False)
    paint_clover_trefoil(c, 9, 21, four_leaf=True)
    paint_clover_trefoil(c, 18, 18, four_leaf=False)
    paint_clover_trefoil(c, 22, 21, four_leaf=True)

    # 7 cheerful 3/4 white-and-yellow daisies across the 4 cells
    for dx, dy in ((7, 4), (23, 4), (10, 12), (18, 11), (6, 22), (19, 22), (24, 18)):
        paint_daisy_34(c, dx, dy)

    polish_decal(c)
    return c


def paint_orchard_blossom(c: MaterialCanvas, x: int, y: int, *, white_tint: bool = False) -> None:
    """Paint a fallen 4x4 5-petal pink/white orchard blossom."""
    hi_m = "white" if white_tint else "pink"
    lo_m = "pink" if white_tint else "red"
    c.HL(x + 1, y, 2, hi_m, 6 if white_tint else 5)
    c.P(x, y + 1, hi_m, 5)
    c.HL(x + 1, y + 1, 2, "yellow", 5)
    c.P(x + 3, y + 1, "pink", 4)
    c.HL(x, y + 2, 2, "pink", 4)
    c.HL(x + 2, y + 2, 2, lo_m, 3)
    c.HL(x + 1, y + 3, 2, lo_m, 2)


def build_flora_blossom_petal_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-flora-blossom-petal-mat (32x32, decal=True): drift of pink-and-white orchard petals on meadow grass."""
    c = MaterialCanvas(32, 32, ramps)

    # Low tender meadow grass & petal-bed cushions beneath wind-drifted orchard petals (~52% transparent)
    grass_tufts = (
        (2, 3, [(2, 9), (0, 11), (0, 12), (0, 11), (1, 10), (3, 8)], 13),
        (17, 2, [(2, 9), (0, 11), (0, 11), (1, 10), (3, 8)], 29),
        (8, 10, [(2, 11), (0, 13), (0, 14), (0, 13), (1, 12), (3, 10)], 43),
        (2, 18, [(2, 10), (0, 12), (0, 12), (0, 11), (1, 10), (3, 8)], 57),
        (16, 18, [(2, 10), (0, 12), (0, 13), (0, 12), (1, 11), (3, 9)], 71),
    )
    for gx, gy, spans, s in grass_tufts:
        paint_spans_clustered(c, gx, gy, spans, "moss", "foliage", 2, seed=s)

    # Sweeping crescent drifts of pink, cream & white petals (>=2x2 stepped clusters)
    petal_drifts = (
        (4, 4, 4, 2, "pink", 5),
        (8, 6, 4, 2, "white", 6),
        (6, 7, 4, 2, "pink", 4),
        (19, 3, 4, 2, "pink", 4),
        (23, 5, 4, 2, "cream", 6),
        (10, 12, 5, 2, "pink", 5),
        (15, 13, 4, 2, "white", 6),
        (12, 14, 5, 2, "pink", 3),
        (17, 15, 4, 2, "cream", 5),
        (4, 20, 4, 2, "cream", 6),
        (8, 21, 4, 2, "pink", 4),
        (5, 22, 4, 2, "pink", 5),
        (18, 19, 5, 2, "pink", 5),
        (23, 20, 4, 2, "white", 6),
        (20, 22, 5, 2, "rooftile", 4),
    )
    for px, py, pw, ph, pmat, pt in petal_drifts:
        c.R(px, py, pw, ph, pmat, pt)

    # Whole fallen 3/4 orchard blossoms nestled in the petal drifts
    paint_orchard_blossom(c, 5, 4, white_tint=False)
    paint_orchard_blossom(c, 20, 3, white_tint=True)
    paint_orchard_blossom(c, 13, 11, white_tint=False)
    paint_orchard_blossom(c, 6, 19, white_tint=True)
    paint_orchard_blossom(c, 21, 19, white_tint=False)

    polish_decal(c)
    return c


def paint_dandelion_head(c: MaterialCanvas, x: int, y: int, *, puffball: bool = False) -> None:
    """Paint a plump 4x4 golden yellow dandelion flower head or airy coolwhite puffball."""
    if puffball:
        c.HL(x + 1, y, 2, "white", 6)
        c.HL(x, y + 1, 2, "white", 6)
        c.HL(x + 2, y + 1, 2, "coolwhite", 4)
        c.HL(x, y + 2, 2, "coolwhite", 4)
        c.HL(x + 2, y + 2, 2, "coolwhite", 3)
        c.HL(x + 1, y + 3, 2, "moss", 3)
    else:
        c.HL(x + 1, y, 2, "yellow", 5)
        c.HL(x, y + 1, 2, "yellow", 5)
        c.HL(x + 2, y + 1, 2, "yellow", 4)
        c.P(x, y + 2, "yellow", 4)
        c.HL(x + 1, y + 2, 2, "orange", 4)
        c.P(x + 3, y + 2, "cha", 5)
        c.HL(x + 1, y + 3, 2, "cha", 4)


def build_flora_dandelion_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-flora-dandelion-mat (32x32, decal=True): sunny yellow dandelion cluster ground decal."""
    c = MaterialCanvas(32, 32, ramps)

    # 5 jagged toothed dandelion leaf rosettes (~52% transparent)
    rosettes = (
        (2, 2, [(3, 9), (1, 11), (0, 12), (1, 11), (0, 12), (1, 10), (3, 8)], 17),
        (16, 2, [(2, 9), (0, 11), (1, 11), (0, 12), (1, 10), (3, 8)], 31),
        (8, 10, [(2, 10), (0, 12), (0, 12), (1, 11), (3, 9)], 47),
        (2, 18, [(2, 10), (0, 12), (1, 11), (0, 12), (1, 11), (2, 10), (4, 8)], 63),
        (16, 17, [(2, 10), (0, 12), (1, 11), (0, 13), (1, 12), (2, 10), (4, 8)], 79),
    )
    for rx, ry, spans, s in rosettes:
        paint_spans_clustered(c, rx, ry, spans, "foliage", "green", 3, seed=s)
        c.HL(rx + 2, ry + 1, 4, "green", 5)
        c.HL(rx + 6, ry + 3, 4, "moss", 4)

    # Plump sunny yellow dandelion blooms & 2 airy white seedhead puffballs
    paint_dandelion_head(c, 5, 3, puffball=False)
    paint_dandelion_head(c, 10, 6, puffball=False)
    paint_dandelion_head(c, 19, 3, puffball=True)
    paint_dandelion_head(c, 24, 6, puffball=False)
    paint_dandelion_head(c, 12, 11, puffball=False)
    paint_dandelion_head(c, 17, 13, puffball=False)
    paint_dandelion_head(c, 5, 19, puffball=False)
    paint_dandelion_head(c, 10, 22, puffball=True)
    paint_dandelion_head(c, 19, 18, puffball=False)
    paint_dandelion_head(c, 24, 21, puffball=False)

    polish_decal(c)
    return c


def paint_maple_leaf(c: MaterialCanvas, x: int, y: int, mat: str, *, hi: int = 5, lo: int = 2) -> None:
    """Paint a chunky 5x4 3/4 fallen autumn maple leaf."""
    c.HL(x + 1, y, 3, mat, hi)
    c.HL(x, y + 1, 3, mat, hi)
    c.HL(x + 3, y + 1, 2, mat, max(1, hi - 1))
    c.HL(x, y + 2, 2, mat, max(1, hi - 1))
    c.HL(x + 2, y + 2, 3, mat, lo + 1)
    c.HL(x + 1, y + 3, 3, mat, lo)


def paint_ginkgo_fan(c: MaterialCanvas, x: int, y: int) -> None:
    """Paint a chunky 4x4 bright golden fan-shaped ginkgo leaf."""
    c.HL(x, y, 4, "yellow", 5)
    c.HL(x, y + 1, 3, "yellow", 5)
    c.P(x + 3, y + 1, "yellow", 4)
    c.HL(x + 1, y + 2, 3, "yellow", 4)
    c.HL(x + 1, y + 3, 2, "cha", 5)


def build_flora_autumn_leaf_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-flora-autumn-leaf-mat (32x32, decal=True): warm orange, red, and gold fallen leaves decal."""
    c = MaterialCanvas(32, 32, ramps)

    # Shaded autumn leaf drift clusters across all 4 quadrants (~52% transparent)
    beds = (
        (2, 3, [(2, 10), (0, 12), (0, 12), (0, 11), (1, 10), (3, 8)], "maple", "cha", 2, 19),
        (17, 2, [(1, 9), (0, 11), (0, 11), (1, 10), (3, 8)], "aka", "orange", 3, 31),
        (8, 10, [(2, 11), (0, 13), (0, 13), (1, 12), (3, 10)], "cha", "maple", 3, 43),
        (2, 18, [(2, 10), (0, 12), (0, 12), (0, 11), (1, 10), (3, 8)], "aka", "maple", 2, 59),
        (16, 18, [(2, 10), (0, 12), (0, 13), (0, 12), (1, 11), (3, 9)], "maple", "cha", 2, 73),
    )
    for bx, by, spans, ma, mb, bt, s in beds:
        paint_spans_clustered(c, bx, by, spans, ma, mb, bt, seed=s)

    # Layered crimson maple, tangerine oak & golden ginkgo fan leaves
    paint_maple_leaf(c, 3, 4, "red", hi=4, lo=2)
    paint_ginkgo_fan(c, 9, 5)
    paint_maple_leaf(c, 18, 3, "orange", hi=5, lo=3)
    paint_ginkgo_fan(c, 23, 5)

    paint_ginkgo_fan(c, 10, 11)
    paint_maple_leaf(c, 15, 11, "maple", hi=5, lo=2)
    paint_maple_leaf(c, 13, 14, "orange", hi=5, lo=3)

    paint_ginkgo_fan(c, 3, 19)
    paint_maple_leaf(c, 8, 20, "red", hi=5, lo=2)
    paint_maple_leaf(c, 17, 19, "orange", hi=5, lo=3)
    paint_ginkgo_fan(c, 23, 20)
    paint_maple_leaf(c, 20, 21, "maple", hi=5, lo=2)

    # Small fallen twig & moss accent
    c.R(8, 15, 4, 2, "wood", 3)
    c.R(15, 22, 3, 2, "moss", 4)

    polish_decal(c)
    return c


def build_water_brook_puddle(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-water-brook-puddle (32x32, decal=True): clear blue puddle decal with floating white apple petals."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Organic multi-lobed 3/4 meadow puddle + splash puddles (~52% transparent!)
    rim_lobes = (
        (2, 4, [(3, 12), (1, 14), (0, 15), (0, 15), (0, 15), (0, 14), (1, 13), (3, 11)]),
        (17, 2, [(2, 9), (0, 11), (0, 12), (0, 11), (1, 10), (3, 8)]),
        (9, 12, [(3, 16), (1, 18), (0, 19), (0, 19), (0, 19), (0, 18), (1, 17), (2, 16), (4, 14), (6, 12)]),
        (2, 19, [(2, 9), (0, 11), (0, 12), (0, 11), (1, 10), (3, 8)]),
    )
    for rx, ry, spans in rim_lobes:
        paint_spans_clustered(c, rx, ry, spans, "moss", "teal", 2, seed=rx * 7 + ry)

    # 2. Clear BLUE water interior modulated in 3x2 clusters (fl <= 0.03, rich blue animation hook!)
    water_lobes = (
        (3, 5, [(3, 10), (1, 12), (0, 13), (0, 13), (0, 13), (2, 11)]),
        (18, 3, [(2, 7), (0, 9), (0, 9), (2, 7)]),
        (10, 13, [(3, 14), (1, 16), (0, 17), (0, 17), (0, 17), (0, 16), (1, 15), (3, 13)]),
        (3, 20, [(2, 7), (0, 9), (0, 9), (2, 7)]),
    )
    for wx0, wy0, spans in water_lobes:
        for dy, (x0, x1) in enumerate(spans):
            for dx in range(x0, x1 + 1):
                px, py = wx0 + dx, wy0 + dy
                band = ((px // 3) + (py // 2) + h32(px // 3, py // 2, 53)) % 4
                tone = 2 if dy == 0 else (5 if band == 0 else (4 if band == 1 else (3 if band == 2 else 2)))
                c.P(px, py, "blue", tone)

    # Sky reflection specular ribbons on puddle surface
    c.R(6, 7, 4, 2, "glass", 5)
    c.HL(7, 7, 3, "coolwhite", 5)
    c.R(20, 4, 3, 2, "coolwhite", 5)
    c.R(14, 15, 4, 2, "glass", 5)
    c.HL(15, 15, 3, "coolwhite", 5)
    c.R(21, 18, 4, 2, "glass", 4)
    c.R(5, 21, 3, 2, "glass", 5)

    # 3. Floating white & soft-pink orchard apple petals (>=2x2 clusters)
    for px, py, pink_accent in ((9, 8, True), (22, 5, False), (18, 16, True), (13, 18, False), (6, 22, True)):
        c.HL(px, py, 3, "white", 6)
        c.HL(px, py + 1, 2, "cream", 5)
        c.P(px + 2, py + 1, "pink" if pink_accent else "coolwhite", 5)

    polish_decal(c, preserve_mats=("white", "coolwhite", "pink"))
    return c


BUILDERS = (
    ("fm-w05-flora-clover-daisy-mat", build_flora_clover_daisy_mat),
    ("fm-w05-flora-blossom-petal-mat", build_flora_blossom_petal_mat),
    ("fm-w05-flora-dandelion-mat", build_flora_dandelion_mat),
    ("fm-w05-flora-autumn-leaf-mat", build_flora_autumn_leaf_mat),
    ("fm-w05-water-brook-puddle", build_water_brook_puddle),
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, fn in BUILDERS:
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
