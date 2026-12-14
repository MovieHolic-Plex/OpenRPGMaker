#!/usr/bin/env python3
"""beodeul_city Beodeul Great Forest Master Ecosystem variant micro-batch bd_eco_b112 (6 walkable flora decals).

Targets (all 32x32, 2x2, formClass=C, decal=True):
  - bd-eco-flora-sunlit-buttercup-v2.png
  - bd-eco-flora-sunlit-buttercup-v3.png
  - bd-eco-flora-golden-ginkgo-mat-v2.png
  - bd-eco-flora-golden-ginkgo-mat-v3.png
  - bd-eco-flora-crimson-maple-mat-v2.png
  - bd-eco-flora-crimson-maple-mat-v3.png

Craft mode: OPRN v5 + Derek Yu v3.1
- Genuinely distinct sibling walkable floor decal individuals (-v2 & -v3), never mirrored
- Jagged stepped 2-5px leaf/petal/rosette tufts on flat 2:1 foreshortened horizontal planes
- Open sunlit top-left selective outlining + strict 1px dark front/lower-right contact meniscus
- Zero smooth blob()/ellipse domes, zero rectangular shadow boxes, zero #000000, zero 1px noise
- Enforces basePng 16x16 cell occupancy mask for kitLook.ts fitsWhereBaseFits
"""
from __future__ import annotations

from pathlib import Path
import sys
import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

ECO_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem"
PALETTE_PATH = ECO_DIR / "palette_beodeul_ecosystem_v2.json"
OUT_DIR = ECO_DIR / "bd_eco_b112/pieces"


def stamp_template(
    c: MaterialCanvas,
    x0: int,
    y0: int,
    rows: list[str],
    tones: dict[str, tuple[str, int]],
    *,
    crease: tuple[str, int] | None = None,
) -> None:
    """Stamp an explicit 2-5px chunky template and optionally cast a 1px lower-right overlap crease."""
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


def paint_spans(c: MaterialCanvas, y0: int, spans: list[tuple[int, int]], mat: str, base_t: int, seed: int) -> None:
    """Paint a flat stepped organic 2:1 decal base bed using 3px cluster shading."""
    n = len(spans)
    for dy, (x0, x1) in enumerate(spans):
        y = y0 + dy
        mid_x = (x0 + x1) // 2
        for x in range(x0, x1 + 1):
            _, ct = tex_cluster(x, y, mat, base_t, s=seed, scale=3, amt=0.34)
            if dy <= 1 and x < mid_x:
                t = base_t + 1
            elif dy >= n - 2 and x > mid_x:
                t = max(1, base_t - 1)
            else:
                t = ct
            c.P(x, y, mat, t)


def apply_decal_rim(c: MaterialCanvas, rim_mat: str, rim_tone: int, deep_tone: int, *, min_thickness: int = 3) -> None:
    """Apply strict 1px front/lower-right contact meniscus while keeping sunlit top-left open."""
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


def prune_isolated_speckles(arr: np.ndarray) -> None:
    """Remove any accidental 1px isolated alpha pixels after cell-mask clipping."""
    h, w, _ = arr.shape
    changed = True
    while changed:
        changed = False
        alpha = arr[:, :, 3] > 0
        for y in range(h):
            for x in range(w):
                if not alpha[y, x]:
                    continue
                has_nb = any(
                    0 <= x + dx < w and 0 <= y + dy < h and alpha[y + dy, x + dx]
                    for dy in (-1, 0, 1)
                    for dx in (-1, 0, 1)
                    if (dx or dy)
                )
                if not has_nb:
                    arr[y, x] = (0, 0, 0, 0)
                    changed = True


def save_with_base_cell_mask(c: MaterialCanvas, out_path: Path, base_rel: str) -> Path:
    """Enforce basePng 16x16 cell mask (fitsWhereBaseFits) and anti-mirror/speckle invariants."""
    base_img = Image.open(ECO_DIR / base_rel).convert("RGBA")
    base_arr = np.array(base_img)
    assert (c.w, c.h) == base_img.size, f"{out_path.name}: size {(c.w, c.h)} != {base_img.size}"

    tmp_path = c.save(out_path)
    out_img = Image.open(tmp_path).convert("RGBA")
    out_arr = np.array(out_img)

    for ry in range(c.h // 16):
        for rx in range(c.w // 16):
            y0, y1 = ry * 16, (ry + 1) * 16
            x0, x1 = rx * 16, (rx + 1) * 16
            base_cell_alpha = base_arr[y0:y1, x0:x1, 3]
            if int(base_cell_alpha.max()) == 0:
                out_arr[y0:y1, x0:x1] = 0

    prune_isolated_speckles(out_arr)

    # Verify exact 16x16 cell occupancy equivalence & non-mirror distinctness
    for ry in range(c.h // 16):
        for rx in range(c.w // 16):
            y0, y1 = ry * 16, (ry + 1) * 16
            x0, x1 = rx * 16, (rx + 1) * 16
            b_occ = int(base_arr[y0:y1, x0:x1, 3].max()) > 0
            o_occ = int(out_arr[y0:y1, x0:x1, 3].max()) > 0
            assert b_occ == o_occ, f"{out_path.name}: cell ({rx},{ry}) occupied={o_occ} != base {b_occ}"

    assert not np.array_equal(out_arr, base_arr), f"{out_path.name}: identical to basePng"
    assert not np.array_equal(out_arr, base_arr[:, ::-1, :]), f"{out_path.name}: horizontal mirror of basePng"

    Image.fromarray(out_arr, mode="RGBA").save(out_path)
    return out_path


# ── 1. bd-eco-flora-sunlit-buttercup (-v2 & -v3) ────────────────────────────

BUTTERCUP_ROSETTES: dict[str, list[str]] = {
    "wide_l": [
        ".BH...OM...",
        "BHHM.OGGMS.",
        ".HMKSGMKSDD",
        "..KDD.SDD..",
    ],
    "wide_r": [
        "...BH..HOM.",
        ".OBHHMMGGMS",
        "OGMKSGGMKSD",
        ".SDDD..KDD.",
    ],
    "compact": [
        ".BH..OM..",
        "BHMMOGGMS",
        ".MKSGMKSD",
        "..DD.SDD.",
    ],
    "fork": [
        "..BH...HO..",
        ".BHMM.OGMS.",
        "BHMKSKGMKSD",
        ".MKDD..SDD.",
    ],
}

BUTTERCUP_ROSETTE_PAL: dict[str, tuple[str, int]] = {
    "B": ("lush_green", 5),
    "H": ("lush_green", 4),
    "M": ("lush_green", 3),
    "O": ("oak_foliage", 4),
    "G": ("oak_foliage", 3),
    "S": ("oak_foliage", 2),
    "K": ("lush_green", 1),
    "D": ("oak_foliage", 0),
}

BUTTERCUP_BLOOM_PAL: dict[str, tuple[str, int]] = {
    "W": ("ginkgo_gold", 5),
    "Y": ("ginkgo_gold", 4),
    "G": ("ginkgo_gold", 3),
    "D": ("ginkgo_gold", 2),
    "C": ("autumn_amber", 4),
    "A": ("autumn_amber", 2),
    "L": ("lush_green", 2),
}

BUTTERCUP_BLOOMS: dict[str, list[str]] = {
    "lg_a": [
        ".WW.YY",
        "WWYCAG",
        ".YGGLD",
        "..LDL.",
    ],
    "lg_b": [
        "..WWY.",
        "WWYCAG",
        "YYGGLD",
        ".LLD..",
    ],
    "md": [
        ".WWY.",
        "WYCAG",
        ".GDLD",
    ],
    "bud": [
        "WY",
        "GL",
    ],
}


def build_sunlit_buttercup_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): NE-to-SW sweeping crescent clearing drift with opposite fork asymmetry."""
    c = MaterialCanvas(32, 32, ramps)

    # Staggered basal palmate leaf rosettes sweeping from upper-right across center to lower-left
    for x0, y0, key in [
        (17, 6, "wide_r"),
        (8, 8, "compact"),
        (18, 12, "fork"),
        (4, 13, "wide_l"),
        (12, 16, "wide_r"),
        (4, 21, "fork"),
        (14, 23, "wide_l"),
        (20, 21, "compact"),
    ]:
        stamp_template(c, x0, y0, BUTTERCUP_ROSETTES[key], BUTTERCUP_ROSETTE_PAL)

    # Shaded inter-rosette leaf bridges uniting central diagonal mat + 1px front meniscus
    bridges = [
        (14, 9, "oak_foliage", [(0, 0, 4), (1, 0, 3), (2, 0, 3), (1, 1, 2), (2, 1, 1), (3, 1, 1)]),
        (11, 13, "oak_foliage", [(0, 0, 3), (1, 0, 4), (2, 0, 2), (0, 1, 2), (1, 1, 1), (2, 1, 1)]),
        (9, 19, "lush_green", [(0, 0, 4), (1, 0, 3), (2, 0, 2), (1, 1, 1), (2, 1, 0), (3, 1, 0)]),
        (17, 20, "oak_foliage", [(0, 0, 3), (1, 0, 3), (2, 0, 2), (1, 1, 1), (2, 1, 0)]),
    ]
    for bx, by, mat, pts in bridges:
        for dx, dy, t in pts:
            c.P(bx + dx, by + dy, mat, t)

    # Short angled green flower stalks
    for sx0, sy0, sx1, sy1 in [
        (22, 7, 23, 4),
        (17, 8, 16, 5),
        (10, 9, 9, 6),
        (8, 14, 7, 11),
        (16, 15, 16, 12),
        (24, 14, 25, 11),
        (13, 19, 12, 16),
        (7, 22, 6, 19),
        (17, 24, 18, 21),
        (24, 23, 25, 20),
    ]:
        c.line(sx0, sy0, sx1, sy1, "lush_green", 3)
        c.P(sx0, sy0, "oak_foliage", 1)

    # Back-to-front golden buttercup blossoms & buds (sunlit top-left petals completely open)
    stamp_template(c, 21, 3, BUTTERCUP_BLOOMS["lg_b"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 14, 4, BUTTERCUP_BLOOMS["md"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 7, 5, BUTTERCUP_BLOOMS["bud"], BUTTERCUP_BLOOM_PAL)

    stamp_template(c, 5, 10, BUTTERCUP_BLOOMS["lg_a"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 14, 10, BUTTERCUP_BLOOMS["lg_b"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 24, 10, BUTTERCUP_BLOOMS["md"], BUTTERCUP_BLOOM_PAL)

    stamp_template(c, 10, 15, BUTTERCUP_BLOOMS["md"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 26, 12, BUTTERCUP_BLOOMS["bud"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 4, 18, BUTTERCUP_BLOOMS["lg_a"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 16, 19, BUTTERCUP_BLOOMS["lg_b"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 23, 19, BUTTERCUP_BLOOMS["md"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 13, 22, BUTTERCUP_BLOOMS["bud"], BUTTERCUP_BLOOM_PAL)
    return c


def build_sunlit_buttercup_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-tussock woodland glade with high central crown & small mossy pebble."""
    c = MaterialCanvas(32, 32, ramps)

    # Low flat woodland slate pebble nestled at upper-right clearing margin
    stamp_template(
        c,
        22,
        7,
        [".HHLL.", "HLLMSD", ".SDDD."],
        {
            "H": ("slate_stone", 4),
            "L": ("slate_stone", 3),
            "M": ("slate_stone", 2),
            "S": ("slate_stone", 1),
            "D": ("oak_foliage", 0),
        },
    )

    # Upper-left/center tussock + creeping runner rosette + broad multi-lobed foreground tussock
    for x0, y0, key in [
        (9, 6, "wide_l"),
        (14, 8, "compact"),
        (4, 11, "compact"),
        (18, 12, "wide_r"),
        (10, 15, "fork"),
        (5, 19, "wide_l"),
        (15, 20, "wide_r"),
        (11, 24, "compact"),
        (19, 24, "fork"),
    ]:
        stamp_template(c, x0, y0, BUTTERCUP_ROSETTES[key], BUTTERCUP_ROSETTE_PAL)

    for bx, by, mat, pts in [
        (12, 11, "oak_foliage", [(0, 0, 3), (1, 0, 4), (2, 0, 3), (1, 1, 2), (2, 1, 1)]),
        (14, 18, "lush_green", [(0, 0, 4), (1, 0, 3), (2, 0, 3), (0, 1, 2), (1, 1, 1), (2, 1, 1)]),
        (17, 23, "oak_foliage", [(0, 0, 3), (1, 0, 2), (2, 0, 2), (1, 1, 1), (2, 1, 0)]),
    ]:
        for dx, dy, t in pts:
            c.P(bx + dx, by + dy, mat, t)

    for sx0, sy0, sx1, sy1 in [
        (13, 7, 13, 4),
        (9, 8, 8, 5),
        (18, 9, 19, 6),
        (6, 13, 5, 10),
        (22, 13, 23, 10),
        (14, 16, 14, 13),
        (8, 20, 8, 17),
        (19, 21, 20, 17),
        (13, 25, 12, 22),
        (24, 25, 25, 22),
    ]:
        c.line(sx0, sy0, sx1, sy1, "lush_green", 3)
        c.P(sx0, sy0, "oak_foliage", 1)

    # Distinct central-high crown bloom + clustered twin tussock blooms
    stamp_template(c, 11, 2, BUTTERCUP_BLOOMS["lg_a"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 6, 4, BUTTERCUP_BLOOMS["md"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 18, 5, BUTTERCUP_BLOOMS["md"], BUTTERCUP_BLOOM_PAL)

    stamp_template(c, 3, 9, BUTTERCUP_BLOOMS["md"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 12, 11, BUTTERCUP_BLOOMS["lg_b"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 21, 9, BUTTERCUP_BLOOMS["lg_a"], BUTTERCUP_BLOOM_PAL)

    stamp_template(c, 16, 15, BUTTERCUP_BLOOMS["bud"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 6, 16, BUTTERCUP_BLOOMS["lg_b"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 18, 16, BUTTERCUP_BLOOMS["lg_a"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 4, 20, BUTTERCUP_BLOOMS["bud"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 10, 21, BUTTERCUP_BLOOMS["md"], BUTTERCUP_BLOOM_PAL)
    stamp_template(c, 23, 21, BUTTERCUP_BLOOMS["lg_b"], BUTTERCUP_BLOOM_PAL)
    return c


# ── 2. bd-eco-flora-golden-ginkgo-mat (-v2 & -v3) ───────────────────────────

GINKGO_FANS: dict[str, list[str]] = {
    "ul": [".HH.LL..", "HHHLLLL.", "HHLLVVMM", ".LLMVMSS", "..MMSSpp"],
    "ur": ["..HH.LL.", ".HHHLLLL", "HHHLVVMM", ".pMMVMSS", "pp.SSS.."],
    "dl": ["....pp..", "..HHMMM.", ".HHHLVVM", "HHHLLSSS", "HH.LLSS."],
    "dr": [".pp.....", ".HHLLL..", ".HHLLVVM", "..LLMVSS", "..MM.SS."],
    "wide": [".HH..LLL.", "HHHHLLLLM", ".HLLVVMMS", "..MMSSSpp"],
    "sm_ul": [".HH.LL", "HHHLLL", ".LVVMS", "..MSpp"],
    "sm_ur": ["HH.LL.", "HHLLMM", ".VVMS.", "ppSS.."],
}

GINKGO_BRIGHT: dict[str, tuple[str, int]] = {
    "H": ("ginkgo_gold", 5),
    "L": ("ginkgo_gold", 4),
    "M": ("ginkgo_gold", 3),
    "V": ("ginkgo_gold", 2),
    "S": ("ginkgo_gold", 2),
    "p": ("ginkgo_gold", 1),
}
GINKGO_MID: dict[str, tuple[str, int]] = {
    "H": ("ginkgo_gold", 4),
    "L": ("ginkgo_gold", 4),
    "M": ("ginkgo_gold", 3),
    "V": ("ginkgo_gold", 2),
    "S": ("ginkgo_gold", 2),
    "p": ("oak_bark", 1),
}
GINKGO_AMBER: dict[str, tuple[str, int]] = {
    "H": ("ginkgo_gold", 5),
    "L": ("autumn_amber", 4),
    "M": ("ginkgo_gold", 3),
    "V": ("autumn_amber", 3),
    "S": ("autumn_amber", 2),
    "p": ("autumn_amber", 1),
}


def build_golden_ginkgo_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): NW-to-SE wind-swept crescent drift with lower-left sheltered bay."""
    c = MaterialCanvas(32, 32, ramps)

    # Diagonal NW -> center -> SE leaf-bed spans (distinct from base's broad rectangular-oval drift)
    paint_spans(
        c,
        4,
        [
            (4, 13), (3, 17), (3, 20), (4, 23), (5, 25), (6, 26),
            (7, 27), (8, 28), (10, 28), (11, 28), (12, 27), (13, 27),
            (13, 28), (12, 28), (11, 28), (11, 27), (12, 26), (14, 25),
            (16, 24), (18, 22),
        ],
        "ginkgo_gold",
        2,
        seed=43,
    )
    # Detached lower-left satellite drift pocket anchoring cell (0,1)
    paint_spans(c, 19, [(3, 9), (2, 11), (3, 12), (4, 11), (5, 9)], "autumn_amber", 2, seed=59)

    for fx, fy, key, pal, cr in [
        (3, 3, "ul", GINKGO_BRIGHT, ("ginkgo_gold", 1)),
        (11, 4, "wide", GINKGO_MID, ("ginkgo_gold", 1)),
        (4, 7, "dr", GINKGO_AMBER, ("autumn_amber", 2)),
        (13, 7, "ur", GINKGO_BRIGHT, ("ginkgo_gold", 1)),
        (20, 8, "sm_ul", GINKGO_AMBER, ("autumn_amber", 2)),
        (7, 10, "ul", GINKGO_BRIGHT, ("ginkgo_gold", 1)),
        (16, 11, "dl", GINKGO_MID, ("ginkgo_gold", 1)),
        (22, 11, "sm_ur", GINKGO_BRIGHT, ("ginkgo_gold", 1)),
        (10, 13, "wide", GINKGO_AMBER, ("autumn_amber", 2)),
        (19, 14, "ul", GINKGO_BRIGHT, ("ginkgo_gold", 1)),
        (12, 17, "dr", GINKGO_MID, ("ginkgo_gold", 1)),
        (20, 17, "ur", GINKGO_AMBER, ("autumn_amber", 2)),
        (2, 18, "ul", GINKGO_BRIGHT, ("ginkgo_gold", 1)),
        (6, 21, "sm_ur", GINKGO_AMBER, ("autumn_amber", 2)),
        (14, 20, "dl", GINKGO_BRIGHT, ("ginkgo_gold", 1)),
        (21, 21, "dr", GINKGO_MID, ("ginkgo_gold", 1)),
        (16, 23, "sm_ul", GINKGO_AMBER, ("autumn_amber", 2)),
    ]:
        stamp_template(c, fx, fy, GINKGO_FANS[key], pal, crease=cr)

    # Small fallen ginkgo twig accent + stray upper-right bilobed fan in cell (1,0)
    for px, py, t in [(19, 6, 3), (20, 6, 3), (21, 7, 2), (22, 7, 1)]:
        c.P(px, py, "oak_bark", t)
    stamp_template(c, 22, 3, GINKGO_FANS["sm_ur"], GINKGO_BRIGHT)
    stamp_template(c, 23, 24, GINKGO_FANS["sm_ul"], GINKGO_BRIGHT)

    apply_decal_rim(c, "ginkgo_gold", 1, 0, min_thickness=3)
    return c


def build_golden_ginkgo_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Multi-tiered twin windrow drifts separated by jagged diagonal forest gap."""
    c = MaterialCanvas(32, 32, ramps)

    # Upper windrow (tilted upper-center to mid-right)
    paint_spans(
        c,
        3,
        [
            (11, 21), (8, 25), (6, 27), (5, 28), (5, 28),
            (7, 27), (9, 26), (13, 24), (17, 22),
        ],
        "ginkgo_gold",
        2,
        seed=71,
    )
    # Lower foreground windrow (broad lower-left across foreground-center-right)
    paint_spans(
        c,
        15,
        [
            (4, 15), (3, 19), (2, 23), (2, 26), (3, 28), (4, 28),
            (5, 28), (6, 27), (8, 26), (10, 25), (12, 23), (15, 20),
        ],
        "ginkgo_gold",
        2,
        seed=83,
    )

    for fx, fy, key, pal, cr in [
        # Upper windrow fans
        (9, 2, "wide", GINKGO_BRIGHT, ("ginkgo_gold", 1)),
        (18, 3, "ur", GINKGO_AMBER, ("autumn_amber", 2)),
        (5, 5, "ul", GINKGO_MID, ("ginkgo_gold", 1)),
        (13, 6, "dl", GINKGO_BRIGHT, ("ginkgo_gold", 1)),
        (21, 6, "dr", GINKGO_MID, ("ginkgo_gold", 1)),
        (17, 9, "sm_ul", GINKGO_AMBER, ("autumn_amber", 2)),
        # Bridge fan at center-right
        (13, 12, "sm_ur", GINKGO_BRIGHT, ("ginkgo_gold", 1)),
        # Lower windrow fans
        (3, 14, "ul", GINKGO_BRIGHT, ("ginkgo_gold", 1)),
        (10, 15, "wide", GINKGO_AMBER, ("autumn_amber", 2)),
        (19, 16, "ur", GINKGO_BRIGHT, ("ginkgo_gold", 1)),
        (2, 18, "dl", GINKGO_MID, ("ginkgo_gold", 1)),
        (9, 19, "ul", GINKGO_BRIGHT, ("ginkgo_gold", 1)),
        (17, 19, "dr", GINKGO_AMBER, ("autumn_amber", 2)),
        (22, 20, "sm_ul", GINKGO_MID, ("ginkgo_gold", 1)),
        (6, 22, "wide", GINKGO_AMBER, ("autumn_amber", 2)),
        (14, 23, "ur", GINKGO_BRIGHT, ("ginkgo_gold", 1)),
    ]:
        stamp_template(c, fx, fy, GINKGO_FANS[key], pal, crease=cr)

    # Exposed dark twig fragment tucked in the mid-left gap + stray fans
    for px, py, t in [(6, 12, 3), (7, 12, 2), (8, 13, 2), (9, 13, 1)]:
        c.P(px, py, "oak_bark", t)
    stamp_template(c, 2, 10, GINKGO_FANS["sm_ul"], GINKGO_BRIGHT)
    stamp_template(c, 22, 25, GINKGO_FANS["sm_ur"], GINKGO_AMBER)

    apply_decal_rim(c, "ginkgo_gold", 1, 0, min_thickness=3)
    return c


# ── 3. bd-eco-flora-crimson-maple-mat (-v2 & -v3) ───────────────────────────

MAPLE_STARS: dict[str, list[str]] = {
    "star_a": [".HH..LL.", ".HHHLLLL", "HHHLVVMS", "..MMVSSS", ".MM.SSpp"],
    "star_b": ["..HH..LL", ".HHHLLLL", "pMMVVMLS", ".MMMVSS.", "..MM.SS."],
    "star_c": ["..HH....", "HHHH.LLL", ".HHHLVMS", "pMMVVSSS", "..MM..SS"],
    "star_d": [".HH.LLL.", "HHHHLLMS", ".MMVVMSS", "ppMM.SS."],
    "star_sm": [".HH.LL.", "HHHLLMS", ".MMVVSS", "ppMM.S."],
}

MAPLE_SCARLET: dict[str, tuple[str, int]] = {
    "H": ("maple_crimson", 5),
    "L": ("maple_crimson", 4),
    "M": ("maple_crimson", 3),
    "V": ("maple_crimson", 2),
    "S": ("maple_crimson", 2),
    "p": ("maple_crimson", 1),
}
MAPLE_CRIMSON: dict[str, tuple[str, int]] = {
    "H": ("maple_crimson", 4),
    "L": ("maple_crimson", 3),
    "M": ("maple_crimson", 2),
    "V": ("maple_crimson", 1),
    "S": ("maple_crimson", 1),
    "p": ("maple_crimson", 1),
}
MAPLE_ORANGE: dict[str, tuple[str, int]] = {
    "H": ("autumn_amber", 5),
    "L": ("autumn_amber", 4),
    "M": ("autumn_amber", 3),
    "V": ("maple_crimson", 3),
    "S": ("autumn_amber", 2),
    "p": ("maple_crimson", 2),
}


def build_crimson_maple_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Opposite upper-left-to-lower-right sweeping drift (vs base's upper-right crown)."""
    c = MaterialCanvas(32, 32, ramps)

    # Upper-left crown sweeping diagonally across center into lower-right eddy
    paint_spans(
        c,
        4,
        [
            (5, 14), (3, 18), (3, 20), (4, 22), (4, 24), (5, 25),
            (6, 26), (8, 27), (9, 28), (10, 28), (11, 28), (10, 28),
            (9, 28), (9, 27), (10, 27), (11, 26), (13, 25), (15, 24),
            (17, 22),
        ],
        "maple_crimson",
        2,
        seed=53,
    )
    # Lower-left secondary drift lobe
    paint_spans(c, 18, [(3, 10), (2, 12), (3, 13), (4, 12), (6, 10)], "maple_crimson", 2, seed=67)

    for mx, my, key, pal in [
        (4, 3, "star_a", MAPLE_SCARLET),
        (11, 4, "star_d", MAPLE_ORANGE),
        (3, 7, "star_c", MAPLE_CRIMSON),
        (10, 7, "star_b", MAPLE_SCARLET),
        (17, 8, "star_a", MAPLE_CRIMSON),
        (6, 11, "star_d", MAPLE_ORANGE),
        (14, 11, "star_c", MAPLE_SCARLET),
        (20, 12, "star_b", MAPLE_CRIMSON),
        (9, 14, "star_a", MAPLE_CRIMSON),
        (17, 15, "star_d", MAPLE_ORANGE),
        (2, 17, "star_c", MAPLE_SCARLET),
        (12, 18, "star_b", MAPLE_SCARLET),
        (20, 18, "star_a", MAPLE_CRIMSON),
        (5, 20, "star_sm", MAPLE_ORANGE),
        (15, 21, "star_c", MAPLE_SCARLET),
        (21, 21, "star_sm", MAPLE_ORANGE),
    ]:
        stamp_template(c, mx, my, MAPLE_STARS[key], pal, crease=("maple_crimson", 1))

    # Detached stray star leaves in upper-right cell (1,0) and lower-center-right
    stamp_template(c, 22, 3, MAPLE_STARS["star_sm"], MAPLE_ORANGE)
    stamp_template(c, 18, 5, MAPLE_STARS["star_sm"], MAPLE_SCARLET)
    stamp_template(c, 10, 24, MAPLE_STARS["star_sm"], MAPLE_CRIMSON)

    apply_decal_rim(c, "maple_crimson", 1, 0, min_thickness=3)
    return c


def build_crimson_maple_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Forked double-eddy autumn drift cradling a small exposed root sliver."""
    c = MaterialCanvas(32, 32, ramps)

    # Exposed woodland root/bark sliver in central hollow
    for px, py, t in [
        (13, 13, 4), (14, 13, 3), (15, 13, 3), (16, 14, 2), (17, 14, 2),
        (13, 14, 2), (14, 14, 1), (15, 14, 1), (16, 15, 0), (17, 15, 0),
    ]:
        c.P(px, py, "oak_bark", t)

    # Upper-center horseshoe drift + broad scalloped foreground drift
    paint_spans(
        c,
        3,
        [
            (10, 20), (7, 24), (5, 26), (4, 27), (4, 27),
            (5, 13), (20, 28),
        ],
        "maple_crimson",
        2,
        seed=79,
    )
    paint_spans(
        c,
        15,
        [
            (3, 12), (3, 27), (4, 28), (4, 28), (5, 28),
            (6, 27), (7, 26), (9, 25), (11, 23), (14, 21),
        ],
        "maple_crimson",
        2,
        seed=97,
    )

    for mx, my, key, pal in [
        (9, 2, "star_d", MAPLE_SCARLET),
        (16, 3, "star_a", MAPLE_ORANGE),
        (4, 5, "star_c", MAPLE_SCARLET),
        (12, 6, "star_b", MAPLE_CRIMSON),
        (20, 6, "star_d", MAPLE_SCARLET),
        (3, 9, "star_sm", MAPLE_ORANGE),
        (21, 10, "star_c", MAPLE_CRIMSON),
        (3, 14, "star_a", MAPLE_SCARLET),
        (18, 14, "star_d", MAPLE_ORANGE),
        (9, 16, "star_c", MAPLE_SCARLET),
        (21, 17, "star_b", MAPLE_CRIMSON),
        (4, 18, "star_d", MAPLE_CRIMSON),
        (13, 19, "star_a", MAPLE_ORANGE),
        (8, 21, "star_b", MAPLE_SCARLET),
        (17, 21, "star_c", MAPLE_SCARLET),
        (12, 23, "star_sm", MAPLE_CRIMSON),
    ]:
        stamp_template(c, mx, my, MAPLE_STARS[key], pal, crease=("maple_crimson", 1))

    # Detached corner accents keeping silhouette lively & airy
    stamp_template(c, 23, 2, MAPLE_STARS["star_sm"], MAPLE_SCARLET)
    stamp_template(c, 2, 24, MAPLE_STARS["star_sm"], MAPLE_ORANGE)
    stamp_template(c, 23, 24, MAPLE_STARS["star_sm"], MAPLE_CRIMSON)

    apply_decal_rim(c, "maple_crimson", 1, 0, min_thickness=3)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)

    specs = [
        (
            "bd-eco-flora-sunlit-buttercup-v2.png",
            build_sunlit_buttercup_v2,
            "bd_eco_b84/pieces/bd-eco-flora-sunlit-buttercup.png",
        ),
        (
            "bd-eco-flora-sunlit-buttercup-v3.png",
            build_sunlit_buttercup_v3,
            "bd_eco_b84/pieces/bd-eco-flora-sunlit-buttercup.png",
        ),
        (
            "bd-eco-flora-golden-ginkgo-mat-v2.png",
            build_golden_ginkgo_v2,
            "bd_eco_b83/pieces/bd-eco-flora-golden-ginkgo-mat.png",
        ),
        (
            "bd-eco-flora-golden-ginkgo-mat-v3.png",
            build_golden_ginkgo_v3,
            "bd_eco_b83/pieces/bd-eco-flora-golden-ginkgo-mat.png",
        ),
        (
            "bd-eco-flora-crimson-maple-mat-v2.png",
            build_crimson_maple_v2,
            "bd_eco_b83/pieces/bd-eco-flora-crimson-maple-mat.png",
        ),
        (
            "bd-eco-flora-crimson-maple-mat-v3.png",
            build_crimson_maple_v3,
            "bd_eco_b83/pieces/bd-eco-flora-crimson-maple-mat.png",
        ),
    ]

    saved_arrays: dict[str, np.ndarray] = {}
    for filename, builder, base_rel in specs:
        canvas = builder(ramps)
        out_path = save_with_base_cell_mask(canvas, OUT_DIR / filename, base_rel)
        saved_arrays[filename] = np.array(Image.open(out_path).convert("RGBA"))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    # Assert -v2 and -v3 are distinct from each other and not horizontal mirrors of each other
    for stem in (
        "bd-eco-flora-sunlit-buttercup",
        "bd-eco-flora-golden-ginkgo-mat",
        "bd-eco-flora-crimson-maple-mat",
    ):
        a2 = saved_arrays[f"{stem}-v2.png"]
        a3 = saved_arrays[f"{stem}-v3.png"]
        assert not np.array_equal(a2, a3), f"{stem}: v2 == v3"
        assert not np.array_equal(a2, a3[:, ::-1, :]), f"{stem}: v2 is mirror of v3"


if __name__ == "__main__":
    main()
