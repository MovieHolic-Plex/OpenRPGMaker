#!/usr/bin/env python3
"""mu05_b08 generator — Murim Wuxia Walkable Ground Decals (5 sprites, decal=True, OPRN v5 + Derek Yu v3.1).

Targets (all 32x32 = 2x2 tiles, formClass=C, decal=True, >=35% transparent pixels, zero foot_shadow):
  - mu-w05-flora-plum-petal-mat: Walkable 3/4 ground decal drift of crimson and pale-pink plum petals on forest grass
  - mu-w05-flora-bamboo-leaf-mat: Walkable 3/4 scattered dry ochre and jade bamboo leaf carpet decal
  - mu-w05-water-petal-puddle: Walkable 3/4 shallow blue rain puddle decal with floating pink peach petals
  - mu-w05-flora-moss-stepstones: Walkable 3/4 flat blue-grey stone stepping slabs rimmed with lush moss
  - mu-w05-flora-ginkgo-gold-mat: Walkable 3/4 bright yellow ginkgo fan-leaf drift ground decal
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/murim-wuxia.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "mu-w05-flora-plum-petal-mat",
    "mu-w05-flora-bamboo-leaf-mat",
    "mu-w05-water-petal-puddle",
    "mu-w05-flora-moss-stepstones",
    "mu-w05-flora-ginkgo-gold-mat",
)


def paint_tuft_cluster(
    c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, hi: int, mid: int, sh: int, *, seed: int = 1
) -> None:
    """Paint a stepped 3-5px organic moss/grass/leaf cluster (never boxy, zero 1px dots)."""
    w, h = max(2, w), max(2, h)
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            if dy == 0 and dx < max(2, w - 1):
                t = hi
            elif dy == h - 1 and dx >= 1:
                t = sh
            elif dx == w - 1:
                t = sh
            else:
                _, ct = tex_cluster(x + dx, y + dy, mat, mid, s=seed, scale=2, amt=0.32)
                t = max(sh, min(hi, ct))
            c.P(x + dx, y + dy, mat, t)


def paint_plum_blossom_drift(
    c: MaterialCanvas, cx: int, cy: int, *, crimson: bool = True, whole_flower: bool = False
) -> None:
    """Stamp a chunky 3-5px fallen plum-petal cluster or fallen 5-petal whole blossom."""
    if whole_flower:
        pmat = "red" if crimson else "pink"
        c.R(cx - 1, cy - 2, 2, 2, pmat, 5)
        c.R(cx - 2, cy - 1, 2, 2, "pink", 5)
        c.R(cx + 1, cy - 1, 2, 2, pmat, 4)
        c.R(cx - 1, cy + 1, 3, 2, pmat, 3)
        c.R(cx - 1, cy, 2, 2, "cream", 6)
        c.P(cx, cy, "orange", 4)
        return
    if crimson:
        c.R(cx, cy, 3, 2, "red", 4)
        c.R(cx, cy, 2, 1, "pink", 5)
        c.R(cx + 2, cy + 1, 2, 2, "maple", 2)
    else:
        c.R(cx, cy, 3, 2, "pink", 5)
        c.P(cx + 1, cy, "cream", 6)
        c.R(cx + 1, cy + 1, 3, 2, "pink", 3)


def build_plum_petal_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-flora-plum-petal-mat (32x32, decal=True): Walkable 3/4 drift of crimson & pale-pink plum petals on grass."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Scattered low forest moss & jade grass cushions anchoring a sweeping S-curve wind drift (~50% transparent!)
    grass_pads = [
        (3, 4, 8, 5, "moss", 4, 3, 1),
        (10, 7, 8, 5, "foliage", 4, 3, 0),
        (17, 5, 8, 5, "moss", 4, 3, 1),
        (21, 10, 8, 5, "foliage", 3, 2, 0),
        (12, 13, 9, 5, "moss", 4, 3, 1),
        (4, 15, 8, 5, "foliage", 4, 2, 0),
        (17, 17, 8, 5, "foliage", 4, 3, 1),
        (7, 21, 9, 5, "moss", 4, 3, 1),
        (16, 23, 8, 5, "moss", 3, 2, 1),
        (23, 20, 6, 5, "foliage", 3, 2, 0),
    ]
    for gx, gy, gw, gh, gmat, ghi, gmid, gsh in grass_pads:
        paint_tuft_cluster(c, gx, gy, gw, gh, gmat, ghi, gmid, gsh, seed=gx * 3 + gy)

    # 2. Wind-blown crimson & blossom-pink plum petal clusters + 3 whole fallen blossoms along the drift
    petals = [
        (5, 4, False, False),
        (9, 7, True, True),
        (15, 7, False, False),
        (21, 6, True, False),
        (24, 11, False, False),
        (16, 13, True, False),
        (11, 15, False, True),
        (5, 18, True, False),
        (20, 17, False, False),
        (23, 20, True, True),
        (9, 23, False, False),
        (14, 22, True, False),
        (19, 25, False, False),
    ]
    for px, py, crim, whole in petals:
        paint_plum_blossom_drift(c, px, py, crimson=crim, whole_flower=whole)

    return c


def stamp_bamboo_leaf(
    c: MaterialCanvas, x: int, y: int, *, dx_dir: int = 1, dry: bool = True, length: int = 6
) -> None:
    """Paint a chunky 2-3px wide lance-shaped fallen bamboo leaf (dry golden-ochre or fresh jade)."""
    for k in range(length):
        px = x + k * dx_dir
        py = y + (k // 2)
        if dry:
            hi_m, hi_t = ("cha", 7 if k < 3 else 6)
            sh_m, sh_t = ("cha" if k < 4 else "soil", 4 if k < 3 else 2)
        else:
            hi_m, hi_t = ("green", 5 if k < 3 else 4)
            sh_m, sh_t = ("foliage", 3 if k < 4 else 1)
        c.P(px, py, hi_m, hi_t)
        c.P(px, py + 1, sh_m, sh_t)
        if 1 <= k <= length - 2:
            c.P(px + dx_dir, py, hi_m, max(2, hi_t - 1))


def build_bamboo_leaf_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-flora-bamboo-leaf-mat (32x32, decal=True): Walkable 3/4 scattered dry ochre & jade bamboo leaf carpet."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Scattered damp forest earth & moss pockets under leaf litter (~48% transparent ground!)
    pockets = [
        (4, 5, 9, 5, "soil", 3, 2, 0),
        (16, 4, 9, 5, "moss", 4, 3, 1),
        (9, 11, 10, 6, "soil", 3, 2, 1),
        (19, 13, 9, 5, "foliage", 3, 2, 0),
        (4, 18, 9, 5, "moss", 4, 2, 1),
        (14, 20, 11, 6, "soil", 3, 2, 0),
    ]
    for px, py, pw, ph, pmat, phi, pmid, psh in pockets:
        paint_tuft_cluster(c, px, py, pw, ph, pmat, phi, pmid, psh, seed=px + py * 5)

    # Small fallen jointed dry bamboo twig segment crossing center-left (x=7..16, y=15..18)
    for k in range(9):
        tx, ty = 7 + k, 15 + (k // 3)
        is_node = k in (3, 7)
        c.P(tx, ty, "cream" if is_node else "cha", 5 if is_node else 6)
        c.P(tx, ty + 1, "wood", 2 if is_node else 3)

    # 2. Overlapping lance-shaped dry ochre & fresh jade bamboo leaves fanned in natural forest drifts
    leaves = [
        (4, 4, 1, True, 6),
        (9, 6, 1, False, 5),
        (18, 4, 1, True, 6),
        (26, 6, -1, False, 5),
        (8, 11, 1, True, 6),
        (16, 11, -1, True, 6),
        (21, 12, 1, False, 6),
        (27, 16, -1, True, 5),
        (5, 18, 1, False, 6),
        (13, 18, 1, True, 6),
        (10, 23, -1, True, 5),
        (17, 21, 1, False, 6),
        (25, 22, -1, True, 6),
        (19, 25, 1, True, 5),
    ]
    for lx, ly, ldir, ldry, llen in leaves:
        stamp_bamboo_leaf(c, lx, ly, dx_dir=ldir, dry=ldry, length=llen)

    # Warm sunlit ochre leaf highlights (`orange` 5) on top-most dry leaves
    c.R(6, 5, 3, 1, "orange", 5)
    c.R(19, 5, 3, 1, "orange", 5)
    c.R(14, 19, 3, 1, "orange", 5)

    return c


def build_petal_puddle(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-water-petal-puddle (32x32, decal=True): Walkable 3/4 shallow blue rain puddle w/ floating pink peach petals."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Main organic kidney-shaped 3/4 rain puddle (x=3..25, y=6..23) + smaller companion puddle (x=18..29, y=20..28)
    # Damp mud/moss shoreline collar (1-2px stepped rim, ~46% transparent ground outside!)
    main_rim = [(6, 6), (17, 5), (24, 8), (25, 15), (20, 21), (10, 22), (4, 18), (3, 11)]
    c.poly(main_rim, lambda x, y: ("soil" if (x + y) % 3 else "stone", 2 if y < 13 else 3))

    sub_rim = [(19, 20), (27, 19), (29, 23), (26, 28), (19, 27), (17, 24)]
    c.poly(sub_rim, lambda x, y: ("soil", 2 if y < 23 else 3))

    # Shallow azure rain water interior (`blue` ramp tones 1..5 + `glass` sky glint for water animation hook!)
    main_water = [(7, 8), (17, 7), (22, 10), (23, 15), (19, 19), (10, 20), (5, 16), (5, 11)]

    def shade_puddle(x: int, y: int) -> tuple[str, int]:
        cl = ((x // 3) + (y // 2)) % 3
        if y <= 9:
            return ("blue", 1 if cl == 0 else 2)
        if 9 <= x <= 18 and 11 <= y <= 16:
            return ("blue", 5 if cl == 0 else 4)
        return ("blue", 3 if cl != 2 else 4)

    c.poly(main_water, shade_puddle)
    c.poly(
        [(20, 21), (26, 21), (27, 24), (25, 26), (20, 26), (19, 23)],
        lambda x, y: ("blue", 2 if y <= 22 else (4 if x <= 24 else 3)),
    )

    # Crisp sky reflection streaks on water (`glass` 5..6 + `coolwhite` 5)
    c.R(10, 11, 5, 2, "glass", 6)
    c.HL(11, 11, 3, "coolwhite", 5)
    c.HL(14, 17, 5, "blue", 5)
    c.R(21, 23, 3, 2, "glass", 5)

    # Lush damp moss tufts & small grey trail pebble hugging puddle edges
    paint_tuft_cluster(c, 4, 6, 5, 3, "moss", 4, 3, 1, seed=11)
    paint_tuft_cluster(c, 20, 7, 5, 3, "foliage", 4, 2, 1, seed=17)
    paint_tuft_cluster(c, 5, 19, 6, 4, "moss", 4, 3, 1, seed=23)
    paint_tuft_cluster(c, 16, 19, 4, 3, "stone", 5, 4, 2, seed=29)

    # 2. Floating soft-pink & cream peach blossom petals (도화 꽃잎) drifting on water surface
    for px, py in ((8, 14), (16, 10), (17, 15), (23, 23)):
        c.R(px, py, 3, 2, "pink", 5)
        c.P(px + 1, py, "cream", 6)
        c.P(px + 2, py + 1, "pink", 3)
        c.HL(px, py + 2, 3, "blue", 2)  # subtle water surface tension shadow under petal

    return c


def paint_flat_stepstone(
    c: MaterialCanvas, x: int, y: int, w: int, top_h: int, *, mat: str = "stone", seed: int = 1
) -> None:
    """Sculpt a low walkable 3/4 blue-grey bluestone stepping slab (wide flat top + 1px bevel + 2px low front lip)."""
    for dy in range(top_h):
        in_x = 2 if (dy == 0 and w >= 9) else (1 if dy in (0, top_h - 1) else 0)
        rw = max(3, w - in_x * 2)
        for dx in range(rw):
            px, py = x + in_x + dx, y + dy
            if dy == top_h - 1 and dx < rw - 1:
                c.P(px, py, mat, 6)  # bright 1px sunlit front bevel
            else:
                _, ct = tex_cluster(px, py, mat, 4 if dx > rw * 0.65 else 5, s=seed, scale=3, amt=0.30)
                c.P(px, py, mat, ct)
    # Low 2px 3/4 stone thickness lip so character walks cleanly across it
    in_b = 1 if w >= 6 else 0
    rw_b = max(3, w - in_b * 2)
    for dx in range(rw_b):
        fx = dx / max(1, rw_b - 1)
        c.P(x + in_b + dx, y + top_h, "kawara", 3 if fx < 0.45 else 2)
        if 0 < dx < rw_b - 1:
            c.P(x + in_b + dx, y + top_h + 1, "rooftile", 1)


def build_moss_stepstones(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-flora-moss-stepstones (32x32, decal=True): Walkable 3/4 flat blue-grey stone stepping slabs rimmed w/ moss."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Four staggered walkable 3/4 blue-grey bluestone stepping slabscurving across all 4 quadrants (~47% transparent!)
    # Upper-left slab (x=4..14, y=4..10)
    paint_flat_stepstone(c, 4, 4, 11, 5, mat="stone", seed=31)
    # Upper-right companion slab (x=18..27, y=6..12)
    paint_flat_stepstone(c, 18, 6, 10, 4, mat="kawara", seed=43)
    # Center-right broad stepping slab (x=14..26, y=14..21)
    paint_flat_stepstone(c, 14, 14, 13, 5, mat="stone", seed=57)
    # Lower-left foreground stepping slab (x=4..16, y=20..27)
    paint_flat_stepstone(c, 4, 20, 12, 5, mat="kawara", seed=71)

    # 2. Lush velvet emerald moss cushions & tiny fern sprigs hugging the bluestone rims
    moss_rims = [
        (3, 4, 5, 3, "moss", 5, 4, 2),
        (12, 8, 5, 3, "foliage", 4, 3, 1),
        (24, 6, 5, 3, "moss", 4, 3, 1),
        (13, 14, 5, 3, "moss", 5, 4, 2),
        (23, 18, 5, 3, "foliage", 4, 2, 1),
        (3, 20, 5, 4, "moss", 5, 4, 2),
        (13, 24, 6, 3, "foliage", 4, 3, 1),
        (20, 24, 5, 3, "moss", 4, 3, 1),
    ]
    for mx, my, mw, mh, mmat, mhi, mmid, msh in moss_rims:
        paint_tuft_cluster(c, mx, my, mw, mh, mmat, mhi, mmid, msh, seed=mx * 5 + my)

    # Subtle fallen pink plum petal resting on the center-right stepping stone
    c.R(19, 16, 3, 2, "pink", 5)
    c.P(21, 17, "red", 3)

    return c


def stamp_ginkgo_fan(c: MaterialCanvas, cx: int, cy: int, *, orient: int = 0, bright: bool = True) -> None:
    """Paint a 3/4 fan-shaped golden-yellow ginkgo leaf (은행잎, 5x4 notched fan + tiny stem)."""
    # In murim-wuxia palette: orange 4..5 (#e8a448, #f6cc7c), cha 6..7 (#d0a068, #e8c890), aka 7 (#f0cc9c) = vibrant temple gold!
    if orient == 0:
        # Fan opening upward-left with signature central V-cleft notch
        c.R(cx - 2, cy - 1, 2, 2, "orange", 5 if bright else 4)
        c.R(cx + 1, cy - 1, 2, 2, "cha", 7 if bright else 6)
        c.R(cx - 1, cy, 4, 2, "orange", 4 if bright else 3)
        c.P(cx - 1, cy, "aka", 7)
        c.R(cx, cy + 2, 2, 1, "cha", 4)  # petiole stem + shaded underside
    else:
        # Fan opening rightward/down-right
        c.R(cx, cy - 1, 3, 2, "orange", 5 if bright else 4)
        c.R(cx - 1, cy, 3, 2, "cha", 7 if bright else 6)
        c.R(cx + 1, cy + 1, 3, 2, "orange", 3)
        c.P(cx + 1, cy - 1, "cream", 5)
        c.R(cx - 2, cy + 1, 2, 1, "cha", 3)


def build_ginkgo_gold_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-flora-ginkgo-gold-mat (32x32, decal=True): Walkable 3/4 bright yellow ginkgo fan-leaf drift decal."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Damp temple-forest moss tufts & shaded leaf-underlay pockets (~48% transparent ground!)
    under_pads = [
        (4, 4, 9, 5, "cha", 4, 2, 0),
        (16, 5, 9, 5, "moss", 4, 3, 1),
        (8, 11, 11, 6, "cha", 3, 2, 0),
        (19, 12, 9, 6, "foliage", 3, 2, 0),
        (4, 18, 9, 5, "moss", 4, 2, 1),
        (13, 20, 11, 6, "cha", 4, 2, 1),
    ]
    for ux, uy, uw, uh, umat, uhi, umid, ush in under_pads:
        paint_tuft_cluster(c, ux, uy, uw, uh, umat, uhi, umid, ush, seed=ux * 7 + uy)

    # 2. Overlapping golden-yellow ginkgo fan leaves swirling across all 4 quadrants
    fans = [
        (7, 5, 0, True),
        (12, 8, 1, True),
        (20, 6, 0, True),
        (25, 9, 1, False),
        (7, 13, 1, True),
        (13, 13, 0, True),
        (18, 14, 1, True),
        (24, 16, 0, False),
        (7, 20, 0, True),
        (13, 19, 1, True),
        (16, 23, 0, True),
        (22, 22, 1, True),
        (10, 25, 0, False),
    ]
    for fx, fy, forient, fbr in fans:
        stamp_ginkgo_fan(c, fx, fy, orient=forient, bright=fbr)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "mu-w05-flora-plum-petal-mat": build_plum_petal_mat,
        "mu-w05-flora-bamboo-leaf-mat": build_bamboo_leaf_mat,
        "mu-w05-water-petal-puddle": build_petal_puddle,
        "mu-w05-flora-moss-stepstones": build_moss_stepstones,
        "mu-w05-flora-ginkgo-gold-mat": build_ginkgo_gold_mat,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        opaque = sum(1 for y in range(canvas.h) for x in range(canvas.w) if canvas.on(x, y))
        trans_pct = 100.0 * (1.0 - opaque / (canvas.w * canvas.h))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h}, transparent={trans_pct:.1f}%)")


if __name__ == "__main__":
    main()
