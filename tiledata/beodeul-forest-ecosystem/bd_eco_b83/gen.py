#!/usr/bin/env python3
"""beodeul_city Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b83 (4 walkable flora decals).

Craft mode: OPRN v5 + Derek Yu v3.1 (jagged stepped 2-5px leaf/petal/burr clusters,
flat 2:1 foreshortened 3/4 decal planes, Y-depth staggering, open sunlit top-left
sel-out with 1px lower-right contact rim, zero smooth radial blob() domes,
zero 1px noise, zero #000000).
"""
from __future__ import annotations

from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b83/pieces"

# 2:1 foreshortened bilobed fan-shaped ginkgo leaves (2-3px cleft notch, zero 1px pinpoints)
GINKGO_FANS: dict[str, list[str]] = {
    "ul": [".HH.LL..", "HHHLLLL.", "HHLLVVMM", ".LLMVMSS", "..MMSSpp"],
    "ur": ["..HH.LL.", ".HHHLLLL", "HHHLVVMM", ".pMMVMSS", "pp.SSS.."],
    "dl": ["....pp..", "..HHMMM.", ".HHHLVVM", "HHHLLSSS", "HH.LLSS."],
    "dr": [".pp.....", ".HHLLL..", ".HHLLVVM", "..LLMVSS", "..MM.SS."],
    "sm_ul": [".HH.LL", "HHHLLL", ".LVVMS", "..MSpp"],
    "sm_ur": ["HH.LL.", "HHLLMM", ".VVMS.", "ppSS.."],
}

# 2:1 foreshortened 5-pointed star-lobed maple leaves
MAPLE_STARS: dict[str, list[str]] = {
    "star_a": [".HH..LL.", ".HHHLLLL", "HHHLVVMS", "..MMVSSS", ".MM.SSpp"],
    "star_b": ["..HH..LL", ".HHHLLLL", "pMMVVMLS", ".MMMVSS.", "..MM.SS."],
    "star_c": ["..HH....", "HHHH.LLL", ".HHHLVMS", "pMMVVSSS", "..MM..SS"],
    "star_sm": [".HH.LL.", "HHHLLMS", ".MMVVSS", "ppMM.S."],
}

# 2:1 foreshortened cleft sakura petal clusters & intact 5-petal mountain cherry blossoms
SAKURA_SHAPES: dict[str, list[str]] = {
    "tuft_l": [".HH.LL.", "HHHLLLM", ".LLMMS."],
    "tuft_r": [".HH.LLL", "HHLLLMM", "..MMSS."],
    "petal_a": [".HHLL.", "HHLLMS"],
    "petal_b": ["HHLLL.", ".LLMSS"],
    "blossom": ["..HH...", "HHH.LLL", ".HLCCLM", "HHCCMSS", ".MM.SS."],
}

# 2:1 foreshortened wavy-lobed fallen oak leaves
OAK_LEAVES: dict[str, list[str]] = {
    "oak_r": ["..HH.LL..", ".HHHHLLMM", "ppHLVVMMM", ".MMSSSS.."],
    "oak_l": ["..HH.LLL.", "HHHHLLMMM", ".LLMVVMpp", "..MMSSS.."],
    "oak_d": [".HH.LLL.", "HHHLLMMM", ".HLVVMSS", "..MMSSpp"],
}


def paint_spans(c: MaterialCanvas, y0: int, spans: list[tuple[int, int]], mat: str, base_t: int, seed: int) -> None:
    """Paint a stepped organic 2:1 decal base bed using 3px cluster shading."""
    n = len(spans)
    for dy, (x0, x1) in enumerate(spans):
        y = y0 + dy
        for x in range(x0, x1 + 1):
            _, ct = tex_cluster(x, y, mat, base_t, s=seed, scale=3, amt=0.34)
            t = (base_t + 1) if (dy <= 1 and x < (x0 + x1) // 2) else (max(1, base_t - 1) if (dy >= n - 2 and x > (x0 + x1) // 2) else ct)
            c.P(x, y, mat, t)


def stamp_template(
    c: MaterialCanvas,
    x0: int,
    y0: int,
    rows: list[str],
    tones: dict[str, tuple[str, int]],
    *,
    crease: tuple[str, int] | None = None,
) -> None:
    """Stamp a chunky leaf/petal template and cast a 1px lower-right overlap crease onto underlying pixels."""
    occupied = {
        (x0 + dx, y0 + dy)
        for dy, row in enumerate(rows)
        for dx, ch in enumerate(row)
        if ch != "." and ch in tones
    }
    if crease is not None:
        cm, ct = crease
        for px, py in occupied:
            for ox, oy in ((1, 1), (0, 1)):
                nx, ny = px + ox, py + oy
                if (nx, ny) not in occupied and c.on(nx, ny):
                    c.P(nx, ny, cm, ct)
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and ch in tones:
                mat, tone = tones[ch]
                c.P(x0 + dx, y0 + dy, mat, tone)


def apply_decal_rim(c: MaterialCanvas, rim_mat: str, rim_tone: int, deep_tone: int, *, min_thickness: int = 2) -> None:
    """Apply strict 1px lower-right contact rim on flat decal silhouettes while keeping top-left open."""
    w, h = c.w, c.h
    snap = [[c.on(x, y) for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            if not snap[y][x]:
                continue
            col_thick = sum(1 for k in range(1, min_thickness + 1) if y - k >= 0 and snap[y - k][x])
            if col_thick < min_thickness - 1:
                continue
            up_open = y == 0 or not snap[y - 1][x]
            lf_open = x == 0 or not snap[y][x - 1]
            dn_open = y == h - 1 or not snap[y + 1][x]
            rt_open = x == w - 1 or not snap[y][x + 1]
            if dn_open and not up_open and not lf_open:
                c.P(x, y, rim_mat, deep_tone if rt_open else rim_tone)
            elif rt_open and not lf_open and not up_open:
                g = c.get(x, y)
                if g is not None and g[1] > rim_tone + 1:
                    c.P(x, y, g[0], max(rim_tone, g[1] - 1))


def build_golden_ginkgo_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-flora-golden-ginkgo-mat (32x32, 2x2, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 32, ramps)
    paint_spans(
        c, 5,
        [
            (6, 15), (4, 18), (3, 21), (3, 24), (4, 26), (5, 27), (6, 28),
            (7, 28), (7, 27), (6, 26), (5, 25), (4, 25), (4, 26), (5, 27),
            (7, 28), (9, 28), (11, 27), (13, 26), (15, 24), (17, 22),
        ],
        "ginkgo_gold", 2, seed=17,
    )
    paint_spans(c, 19, [(4, 12), (3, 14), (3, 15), (4, 14), (6, 12)], "autumn_amber", 2, seed=31)

    bright_gold = {"H": ("ginkgo_gold", 5), "L": ("ginkgo_gold", 4), "M": ("ginkgo_gold", 3), "V": ("ginkgo_gold", 2), "S": ("ginkgo_gold", 2), "p": ("ginkgo_gold", 1)}
    mid_gold = {"H": ("ginkgo_gold", 4), "L": ("ginkgo_gold", 4), "M": ("ginkgo_gold", 3), "V": ("ginkgo_gold", 2), "S": ("ginkgo_gold", 2), "p": ("oak_bark", 1)}
    warm_amber = {"H": ("ginkgo_gold", 5), "L": ("autumn_amber", 4), "M": ("ginkgo_gold", 3), "V": ("autumn_amber", 3), "S": ("autumn_amber", 2), "p": ("autumn_amber", 1)}

    for fx, fy, key, pal, cr in [
        (5, 3, "ul", bright_gold, ("ginkgo_gold", 1)),
        (13, 4, "ur", mid_gold, ("ginkgo_gold", 1)),
        (21, 6, "sm_ur", warm_amber, ("autumn_amber", 2)),
        (2, 8, "dl", bright_gold, ("ginkgo_gold", 1)),
        (10, 8, "ul", warm_amber, ("autumn_amber", 2)),
        (18, 9, "dr", bright_gold, ("ginkgo_gold", 1)),
        (5, 12, "ur", mid_gold, ("ginkgo_gold", 1)),
        (14, 12, "ul", bright_gold, ("ginkgo_gold", 1)),
        (21, 13, "dl", warm_amber, ("autumn_amber", 2)),
        (8, 15, "dr", bright_gold, ("ginkgo_gold", 1)),
        (16, 16, "ur", mid_gold, ("ginkgo_gold", 1)),
        (2, 18, "ul", bright_gold, ("ginkgo_gold", 1)),
        (11, 19, "dl", warm_amber, ("autumn_amber", 2)),
        (19, 19, "ul", bright_gold, ("ginkgo_gold", 1)),
        (6, 22, "sm_ul", mid_gold, ("ginkgo_gold", 1)),
        (14, 22, "dr", bright_gold, ("ginkgo_gold", 1)),
        (20, 23, "ur", warm_amber, ("autumn_amber", 2)),
    ]:
        stamp_template(c, fx, fy, GINKGO_FANS[key], pal, crease=cr)

    stamp_template(c, 23, 2, GINKGO_FANS["sm_ul"], bright_gold)
    stamp_template(c, 2, 25, GINKGO_FANS["sm_ur"], warm_amber)
    apply_decal_rim(c, "ginkgo_gold", 1, 0, min_thickness=3)
    return c


def build_crimson_maple_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-flora-crimson-maple-mat (32x32, 2x2, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 32, ramps)
    paint_spans(
        c, 5,
        [
            (17, 25), (14, 27), (7, 28), (5, 27), (4, 26), (4, 24),
            (5, 23), (6, 24), (7, 26), (6, 27), (5, 27), (5, 26),
            (6, 25), (7, 24), (8, 22), (9, 20), (10, 18),
        ],
        "maple_crimson", 2, seed=23,
    )
    paint_spans(c, 19, [(12, 23), (10, 25), (9, 26), (10, 26), (12, 24), (15, 22)], "maple_crimson", 2, seed=41)

    scarlet_pal = {"H": ("maple_crimson", 5), "L": ("maple_crimson", 4), "M": ("maple_crimson", 3), "V": ("maple_crimson", 2), "S": ("maple_crimson", 2), "p": ("maple_crimson", 1)}
    crimson_pal = {"H": ("maple_crimson", 4), "L": ("maple_crimson", 3), "M": ("maple_crimson", 2), "V": ("maple_crimson", 1), "S": ("maple_crimson", 1), "p": ("maple_crimson", 1)}
    orange_pal = {"H": ("autumn_amber", 5), "L": ("autumn_amber", 4), "M": ("autumn_amber", 3), "V": ("maple_crimson", 3), "S": ("autumn_amber", 2), "p": ("maple_crimson", 2)}

    for mx, my, key, pal in [
        (17, 3, "star_a", scarlet_pal), (8, 5, "star_b", crimson_pal), (21, 6, "star_c", orange_pal),
        (3, 8, "star_a", scarlet_pal), (13, 8, "star_c", orange_pal), (19, 10, "star_b", crimson_pal),
        (5, 12, "star_c", scarlet_pal), (12, 12, "star_a", crimson_pal), (20, 14, "star_a", scarlet_pal),
        (7, 16, "star_b", orange_pal), (15, 16, "star_c", scarlet_pal), (10, 19, "star_a", crimson_pal),
        (19, 19, "star_b", orange_pal), (13, 22, "star_c", scarlet_pal), (18, 22, "star_sm", crimson_pal),
    ]:
        stamp_template(c, mx, my, MAPLE_STARS[key], pal, crease=("maple_crimson", 1))

    stamp_template(c, 2, 2, MAPLE_STARS["star_sm"], orange_pal)
    stamp_template(c, 2, 22, MAPLE_STARS["star_a"], scarlet_pal)
    stamp_template(c, 23, 24, MAPLE_STARS["star_sm"], scarlet_pal)
    apply_decal_rim(c, "maple_crimson", 1, 0, min_thickness=3)
    return c


def build_sakura_petal_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-flora-sakura-petal-mat (32x32, 2x2, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 32, ramps)
    paint_spans(c, 4, [(10, 20), (7, 24), (6, 26), (6, 26), (8, 25), (11, 23), (15, 21)], "cherry_pink", 4, seed=13)
    paint_spans(
        c, 14,
        [
            (5, 13), (3, 17), (3, 22), (4, 26), (5, 28), (6, 28),
            (8, 28), (10, 27), (11, 26), (13, 25), (15, 23), (17, 21),
        ],
        "cherry_pink", 4, seed=37,
    )

    cream_blush = {"H": ("birch_cream", 6), "L": ("cherry_pink", 5), "M": ("cherry_pink", 4), "S": ("cherry_pink", 3)}
    soft_rose = {"H": ("cherry_pink", 5), "L": ("cherry_pink", 4), "M": ("cherry_pink", 3), "S": ("cherry_pink", 2)}
    blossom_pal = {"H": ("birch_cream", 6), "L": ("cherry_pink", 5), "M": ("cherry_pink", 4), "S": ("cherry_pink", 3), "C": ("cherry_pink", 2)}

    for px, py, key, pal in [
        (8, 4, "tuft_l", cream_blush), (16, 4, "tuft_r", soft_rose), (11, 6, "tuft_r", cream_blush),
        (19, 7, "tuft_l", cream_blush), (4, 14, "tuft_l", cream_blush), (10, 15, "tuft_r", soft_rose),
        (6, 17, "tuft_r", cream_blush), (15, 17, "tuft_l", cream_blush), (21, 17, "tuft_r", soft_rose),
        (10, 20, "tuft_l", soft_rose), (18, 20, "tuft_r", cream_blush), (14, 23, "tuft_l", cream_blush),
    ]:
        stamp_template(c, px, py, SAKURA_SHAPES[key], pal, crease=("cherry_pink", 3))

    stamp_template(c, 18, 5, SAKURA_SHAPES["blossom"], blossom_pal, crease=("cherry_pink", 2))
    stamp_template(c, 11, 17, SAKURA_SHAPES["blossom"], blossom_pal, crease=("cherry_pink", 2))
    c.HL(19, 7, 2, "cherry_pink", 1)
    c.HL(12, 19, 2, "cherry_pink", 1)

    apply_decal_rim(c, "cherry_pink", 2, 1, min_thickness=4)

    # Detached airy 2-row notched petals stay soft blush-rose (never dark plum bars)
    stamp_template(c, 2, 8, SAKURA_SHAPES["petal_a"], cream_blush)
    stamp_template(c, 25, 11, SAKURA_SHAPES["petal_b"], soft_rose)
    stamp_template(c, 16, 11, SAKURA_SHAPES["petal_a"], cream_blush)
    stamp_template(c, 3, 23, SAKURA_SHAPES["tuft_l"], cream_blush)
    stamp_template(c, 23, 25, SAKURA_SHAPES["petal_b"], soft_rose)
    return c


def draw_acorn(c: MaterialCanvas, x0: int, y0: int, *, flip: bool = False) -> None:
    """Sculpt a plump 7x5 3/4 brown acorn (textured cupule cap + glossy amber-brown nut)."""
    rows = [
        "pCC.NN.",
        "CCCHHLN",
        "CCCLLNS",
        ".CMNNSS",
        "..SSSS.",
    ]
    pal = {
        "p": ("oak_bark", 2),
        "C": ("oak_bark", 2),
        "M": ("oak_bark", 1),
        "H": ("autumn_amber", 4),
        "L": ("oak_bark", 4),
        "N": ("oak_bark", 3),
        "S": ("oak_bark", 0),
    }
    for dy, row in enumerate(rows):
        line = row[::-1] if flip else row
        for dx, ch in enumerate(line):
            if ch != ".":
                c.P(x0 + dx, y0 + dy, pal[ch][0], pal[ch][1])
    c.HL(x0 + (4 if flip else 1), y0 + 1, 2, "oak_bark", 3)


def draw_split_chestnut_burr(c: MaterialCanvas, x0: int, y0: int) -> None:
    """Sculpt a 10x8 3/4 spiny tan chestnut burr split open with a solid glossy mahogany chestnut."""
    rows = [
        "..HH..LL..",
        ".HHHLLLLM.",
        "HHHGGGGMMS",
        ".HLNNNNMMS",
        "HHLNNNNMSS",
        ".LLBBBMSSS",
        "..LLMSSS..",
    ]
    pal = {
        "H": ("birch_cream", 4),
        "L": ("birch_cream", 3),
        "M": ("ginkgo_gold", 2),
        "S": ("oak_bark", 1),
        "G": ("maple_crimson", 3),
        "N": ("red_cedar", 2),
        "B": ("birch_cream", 4),
    }
    stamp_template(c, x0, y0, rows, pal, crease=("oak_bark", 0))
    c.HL(x0 + 3, y0 + 2, 2, "autumn_amber", 4)  # clean 2px top-left chestnut gleam


def build_acorn_chestnut_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-flora-acorn-chestnut-mat (32x16, 2x1, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 16, ramps)
    amber_oak = {"H": ("autumn_amber", 4), "L": ("autumn_amber", 3), "M": ("autumn_amber", 2), "V": ("oak_bark", 1), "S": ("oak_bark", 1), "p": ("oak_bark", 1)}
    gold_oak = {"H": ("ginkgo_gold", 4), "L": ("ginkgo_gold", 3), "M": ("ginkgo_gold", 2), "V": ("oak_bark", 2), "S": ("oak_bark", 1), "p": ("oak_bark", 1)}
    olive_oak = {"H": ("moss_olive", 4), "L": ("moss_olive", 3), "M": ("moss_olive", 2), "V": ("moss_olive", 1), "S": ("moss_olive", 1), "p": ("oak_bark", 1)}

    paint_spans(c, 4, [(4, 26), (3, 28), (3, 28), (4, 27), (5, 26), (6, 25), (8, 23)], "oak_bark", 2, seed=29)
    stamp_template(c, 2, 2, OAK_LEAVES["oak_l"], olive_oak, crease=("oak_bark", 1))
    stamp_template(c, 12, 2, OAK_LEAVES["oak_r"], gold_oak, crease=("oak_bark", 1))
    stamp_template(c, 21, 5, OAK_LEAVES["oak_l"], amber_oak, crease=("oak_bark", 1))
    stamp_template(c, 2, 9, OAK_LEAVES["oak_d"], amber_oak, crease=("oak_bark", 1))
    stamp_template(c, 13, 10, OAK_LEAVES["oak_r"], gold_oak, crease=("oak_bark", 1))
    apply_decal_rim(c, "oak_bark", 1, 0, min_thickness=3)

    # Staggered back-right closed spiny burr, mid-center split chestnut burr, and two foreground acorns
    closed_rows = [".HH.LL.", "HHHLLMS", ".HLLMSS", "HHMMSSS", ".MM.SS."]
    closed_pal = {"H": ("birch_cream", 4), "L": ("birch_cream", 3), "M": ("ginkgo_gold", 2), "S": ("oak_bark", 1)}
    stamp_template(c, 22, 1, closed_rows, closed_pal, crease=("oak_bark", 0))
    draw_split_chestnut_burr(c, 11, 4)
    draw_acorn(c, 3, 7, flip=False)
    draw_acorn(c, 21, 8, flip=True)
    return c


def _assert_zero_isolated_pixels(c: MaterialCanvas, name: str) -> None:
    for y in range(c.h):
        for x in range(c.w):
            if c.on(x, y) and not any(c.on(x + dx, y + dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dx or dy)):
                raise AssertionError(f"{name}: isolated 1px speckle at ({x}, {y})")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-flora-golden-ginkgo-mat.png": build_golden_ginkgo_mat,
        "bd-eco-flora-crimson-maple-mat.png": build_crimson_maple_mat,
        "bd-eco-flora-sakura-petal-mat.png": build_sakura_petal_mat,
        "bd-eco-flora-acorn-chestnut-mat.png": build_acorn_chestnut_mat,
    }
    for filename, builder in targets.items():
        canvas = builder(ramps)
        _assert_zero_isolated_pixels(canvas, filename)
        out_path = canvas.save(OUT_DIR / filename)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
