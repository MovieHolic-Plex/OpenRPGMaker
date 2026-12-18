#!/usr/bin/env python3
"""beodeul_city Beodeul Great Forest Master Ecosystem variant micro-batch bd_eco_b113 (6 walkable decals).

Targets (all formClass=C, decal=True):
  - bd-eco-flora-sakura-petal-mat-v2.png (32x32, 2x2)
  - bd-eco-flora-sakura-petal-mat-v3.png (32x32, 2x2)
  - bd-eco-flora-moss-cushion-v2.png     (32x16, 2x1)
  - bd-eco-flora-moss-cushion-v3.png     (32x16, 2x1)
  - bd-eco-water-petal-puddle-v2.png     (32x32, 2x2)
  - bd-eco-water-petal-puddle-v3.png     (32x32, 2x2)

Craft mode: OPRN v5 + Derek Yu v3.1
- Genuinely distinct sibling walkable floor decal individuals (-v2 & -v3), never mirrored
- Flat 2:1 foreshortened horizontal scatter/drifts/moss-mats/puddle contours
- Open sunlit top-left selective outlining + strict 1px dark front/lower-right contact meniscus
- Zero smooth blob()/ellipse domes, zero thick spherical pillow domes, zero rectangular shadow boxes
- Zero #000000, zero semi-transparent alpha, zero 1px speckle noise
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
OUT_DIR = ECO_DIR / "bd_eco_b113/pieces"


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


# ── 1. bd-eco-flora-sakura-petal-mat (-v2 & -v3, 32x32) ─────────────────────

SAKURA_SHAPES: dict[str, list[str]] = {
    "tuft_l": [".HH.LL.", "HHHLLLM", ".LLMMS."],
    "tuft_r": [".HH.LLL", "HHLLLMM", "..MMSS."],
    "tuft_w": [".HH..LLL.", "HHHLLLLMM", "..LLMSSS."],
    "petal_a": [".HHLL.", "HHLLMS"],
    "petal_b": ["HHLLL.", ".LLMSS"],
    "blossom": ["..HH...", "HHH.LLL", ".HLCCLM", "HHCCMSS", ".MM.SS."],
}

SAKURA_CREAM: dict[str, tuple[str, int]] = {
    "H": ("birch_cream", 6),
    "L": ("cherry_pink", 5),
    "M": ("cherry_pink", 4),
    "S": ("cherry_pink", 3),
}
SAKURA_ROSE: dict[str, tuple[str, int]] = {
    "H": ("cherry_pink", 5),
    "L": ("cherry_pink", 4),
    "M": ("cherry_pink", 3),
    "S": ("cherry_pink", 2),
}
SAKURA_BLOSSOM_PAL: dict[str, tuple[str, int]] = {
    "H": ("birch_cream", 6),
    "L": ("cherry_pink", 5),
    "M": ("cherry_pink", 4),
    "S": ("cherry_pink", 3),
    "C": ("cherry_pink", 2),
}


def build_sakura_petal_mat_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): NW-to-SE diagonal breeze ribbon + offset lower-left eddy (opposite to base)."""
    c = MaterialCanvas(32, 32, ramps)

    # Upper-left sweeping down to mid-right petal ribbon
    paint_spans(
        c,
        3,
        [
            (5, 14), (3, 18), (3, 21), (4, 24), (6, 26),
            (8, 27), (11, 27), (14, 26), (17, 24),
        ],
        "cherry_pink",
        4,
        seed=23,
    )
    # Lower foreground drift anchored center-left to lower-right
    paint_spans(
        c,
        16,
        [
            (7, 17), (5, 21), (4, 24), (3, 26), (3, 27),
            (4, 27), (6, 26), (8, 24), (11, 22), (14, 19),
        ],
        "cherry_pink",
        4,
        seed=51,
    )

    for px, py, key, pal in [
        (4, 3, "tuft_l", SAKURA_CREAM),
        (12, 4, "tuft_w", SAKURA_ROSE),
        (7, 6, "tuft_r", SAKURA_CREAM),
        (16, 7, "tuft_l", SAKURA_CREAM),
        (21, 9, "tuft_r", SAKURA_ROSE),
        (8, 16, "tuft_w", SAKURA_CREAM),
        (4, 18, "tuft_l", SAKURA_ROSE),
        (14, 18, "tuft_r", SAKURA_CREAM),
        (20, 18, "tuft_l", SAKURA_ROSE),
        (6, 21, "tuft_r", SAKURA_CREAM),
        (13, 22, "tuft_l", SAKURA_CREAM),
        (18, 21, "tuft_r", SAKURA_ROSE),
    ]:
        stamp_template(c, px, py, SAKURA_SHAPES[key], pal, crease=("cherry_pink", 3))

    # Three intact fallen 5-petal mountain cherry blossoms at distinct asymmetric anchors
    for bx, by in [(10, 5), (19, 16), (9, 20)]:
        stamp_template(c, bx, by, SAKURA_SHAPES["blossom"], SAKURA_BLOSSOM_PAL, crease=("cherry_pink", 2))
        c.HL(bx + 1, by + 2, 2, "cherry_pink", 1)

    apply_decal_rim(c, "cherry_pink", 2, 1, min_thickness=4)

    # Airy detached 2-row cleft petals floating in the open breezes
    stamp_template(c, 22, 4, SAKURA_SHAPES["petal_a"], SAKURA_CREAM)
    stamp_template(c, 3, 12, SAKURA_SHAPES["petal_b"], SAKURA_ROSE)
    stamp_template(c, 12, 12, SAKURA_SHAPES["petal_a"], SAKURA_CREAM)
    stamp_template(c, 2, 24, SAKURA_SHAPES["petal_a"], SAKURA_CREAM)
    stamp_template(c, 23, 25, SAKURA_SHAPES["tuft_r"], SAKURA_ROSE)
    return c


def build_sakura_petal_mat_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Three-wave swirling forest-breeze petal eddy across staggered Y-tiers."""
    c = MaterialCanvas(32, 32, ramps)

    # Tier 1: Upper-right drift (y=3..9)
    paint_spans(
        c,
        3,
        [(14, 23), (11, 26), (10, 28), (11, 28), (13, 27), (16, 25), (19, 23)],
        "cherry_pink",
        4,
        seed=61,
    )
    # Tier 2: Mid-left swirling drift (y=9..17)
    paint_spans(
        c,
        9,
        [(5, 14), (3, 17), (2, 19), (3, 20), (4, 19), (5, 18), (7, 16), (9, 14)],
        "cherry_pink",
        4,
        seed=73,
    )
    # Tier 3: Foreground sweeping crescent drift (y=18..27)
    paint_spans(
        c,
        18,
        [
            (10, 22), (8, 25), (6, 27), (5, 28), (5, 28),
            (6, 27), (8, 26), (11, 24), (14, 21),
        ],
        "cherry_pink",
        4,
        seed=89,
    )

    for px, py, key, pal in [
        (13, 3, "tuft_l", SAKURA_CREAM),
        (20, 4, "tuft_r", SAKURA_ROSE),
        (16, 6, "tuft_w", SAKURA_CREAM),
        (4, 9, "tuft_l", SAKURA_CREAM),
        (10, 10, "tuft_r", SAKURA_ROSE),
        (3, 12, "tuft_w", SAKURA_CREAM),
        (11, 13, "tuft_l", SAKURA_ROSE),
        (11, 18, "tuft_l", SAKURA_CREAM),
        (19, 18, "tuft_r", SAKURA_ROSE),
        (6, 20, "tuft_w", SAKURA_CREAM),
        (15, 21, "tuft_l", SAKURA_ROSE),
        (10, 23, "tuft_r", SAKURA_CREAM),
    ]:
        stamp_template(c, px, py, SAKURA_SHAPES[key], pal, crease=("cherry_pink", 3))

    for bx, by in [(21, 5), (7, 11), (18, 20)]:
        stamp_template(c, bx, by, SAKURA_SHAPES["blossom"], SAKURA_BLOSSOM_PAL, crease=("cherry_pink", 2))
        c.HL(bx + 1, by + 2, 2, "cherry_pink", 1)

    apply_decal_rim(c, "cherry_pink", 2, 1, min_thickness=4)

    # Stray notched petals anchoring cell (0,0) upper-left and cell (0,1) lower-left
    stamp_template(c, 4, 4, SAKURA_SHAPES["tuft_r"], SAKURA_CREAM)
    stamp_template(c, 22, 13, SAKURA_SHAPES["petal_b"], SAKURA_ROSE)
    stamp_template(c, 2, 21, SAKURA_SHAPES["petal_a"], SAKURA_CREAM)
    stamp_template(c, 23, 25, SAKURA_SHAPES["petal_b"], SAKURA_ROSE)
    return c


# ── 2. bd-eco-flora-moss-cushion (-v2 & -v3, 32x16, 2x1 decal) ──────────────


def paint_moss_lobe(
    c: MaterialCanvas,
    x0: int,
    y0: int,
    spans: list[tuple[int, int]],
    *,
    lit: bool = True,
    olive_tint: bool = False,
    seed: int = 7,
) -> None:
    """Sculpt a flat 2:1 foreshortened stepped velvet moss lobe (open sunlit top-left, 1px dark front meniscus)."""
    h = len(spans)
    pts = {(x0 + x, y0 + dy) for dy, (lx, rx) in enumerate(spans) for x in range(lx, rx + 1)}
    for dy, (lx, rx) in enumerate(spans):
        y = y0 + dy
        w = max(1, rx - lx)
        for lx_i in range(lx, rx + 1):
            x = x0 + lx_i
            fx = (lx_i - lx) / float(w)
            fy = dy / float(max(1, h - 1))
            up_open = (x, y - 1) not in pts
            lf_open = (x - 1, y) not in pts
            dn_open = (x, y + 1) not in pts
            rt_open = (x + 1, y) not in pts

            _, ct = tex_cluster(x, y, "oak_foliage", 3, s=seed, scale=3, amt=0.30)
            if dn_open and not up_open and not lf_open:
                c.P(x, y, "oak_foliage", 0 if fx > 0.35 else 1)
            elif rt_open and not up_open and fy > 0.35:
                c.P(x, y, "oak_foliage", 1)
            elif (up_open and fx < 0.68) or (fy < 0.38 and fx < 0.52):
                mat = "moss_olive" if (olive_tint and (x + dy) % 3 == 0) else "oak_foliage"
                c.P(x, y, mat, 5 if lit else 4)
            elif fy < 0.68 and fx < 0.78:
                mat = "moss_olive" if (olive_tint and (x // 2 + dy) % 4 == 0) else "oak_foliage"
                c.P(x, y, mat, max(3, min(4, ct + (1 if lit else 0))))
            else:
                c.P(x, y, "oak_foliage", 2 if fy < 0.84 else 1)


def carve_moss_crease(c: MaterialCanvas, pts: list[tuple[int, int, int]]) -> None:
    """Carve crisp 1px inter-lobe velvet crevices on existing moss pixels."""
    for x, y, tone in pts:
        cur = c.get(x, y)
        if cur is not None:
            c.P(x, y, "oak_foliage", min(cur[1], tone))


def build_moss_cushion_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Opposite upper-right-crowned creeping 2:1 velvet moss mat (32x16)."""
    c = MaterialCanvas(32, 16, ramps)

    # Back-right crown lobe + back-left lower shelf (opposite lean to base's left-center peak)
    paint_moss_lobe(c, 15, 1, [(3, 10), (1, 12), (0, 13), (0, 13), (1, 12), (2, 10)], lit=True, olive_tint=True, seed=11)
    paint_moss_lobe(c, 6, 3, [(2, 9), (0, 11), (0, 12), (0, 12), (1, 11)], lit=False, seed=17)
    carve_moss_crease(c, [(16, 4, 1), (16, 5, 1), (17, 6, 1), (18, 6, 1)])

    # Mid-left sprawling flat 2:1 velvet lobe + mid-right stepped tuft (zero central pinhole)
    paint_moss_lobe(c, 1, 5, [(3, 10), (1, 13), (0, 14), (0, 14), (1, 13), (3, 10)], lit=True, olive_tint=True, seed=23)
    paint_moss_lobe(c, 17, 6, [(2, 11), (0, 12), (0, 13), (1, 12), (2, 11)], lit=True, seed=29)
    carve_moss_crease(c, [(14, 7, 1), (15, 7, 1), (15, 8, 0), (19, 7, 1), (20, 7, 1), (21, 7, 1)])

    # Foreground broad low 2:1 lobe uniting center-left + trailing lower-right tuft
    paint_moss_lobe(c, 7, 8, [(2, 12), (0, 14), (0, 14), (0, 14), (1, 13), (3, 11)], lit=True, olive_tint=True, seed=37)
    carve_moss_crease(c, [(9, 8, 1), (10, 8, 1), (11, 8, 1), (21, 9, 1), (21, 10, 0)])
    paint_moss_lobe(c, 22, 9, [(1, 6), (0, 7), (0, 7), (1, 6)], lit=False, seed=43)

    # Flat horizontal woodland bark/humus crumbs tucked flush along front pockets (zero shadow box)
    for px, py, t in [(4, 11, 2), (5, 11, 1), (6, 11, 1), (19, 13, 2), (20, 13, 1), (21, 13, 0)]:
        c.P(px, py, "oak_bark", t)

    apply_decal_rim(c, "oak_foliage", 0, 0, min_thickness=3)
    return c


def build_moss_cushion_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-colony creeping 2:1 velvet moss mat bridged around a flat slate chip (32x16)."""
    c = MaterialCanvas(32, 16, ramps)

    # Left colony: tiered double-lobe velvet mat (x=1..15, y=2..14)
    paint_moss_lobe(c, 3, 2, [(2, 8), (1, 10), (0, 11), (0, 11), (1, 10)], lit=True, olive_tint=True, seed=53)
    paint_moss_lobe(c, 1, 6, [(2, 10), (0, 12), (0, 13), (0, 13), (1, 12), (3, 10)], lit=True, seed=61)
    carve_moss_crease(c, [(4, 6, 1), (5, 6, 1), (6, 6, 1), (7, 6, 1)])

    # Central low creeping moss bridge & nestled flat 3/4 slate stone chip
    paint_moss_lobe(c, 12, 5, [(2, 6), (0, 7), (0, 8), (1, 7), (2, 6)], lit=False, seed=67)
    stamp_template(
        c,
        13,
        9,
        [".HHLL.", "HLLMSD", ".SDDD."],
        {
            "H": ("slate_stone", 4),
            "L": ("slate_stone", 3),
            "M": ("slate_stone", 2),
            "S": ("slate_stone", 1),
            "D": ("oak_foliage", 0),
        },
    )

    # Right colony: wide multi-stepped velvet moss cluster (x=18..30, y=3..14)
    paint_moss_lobe(c, 19, 3, [(2, 8), (0, 10), (0, 10), (1, 9), (2, 8)], lit=True, olive_tint=True, seed=71)
    paint_moss_lobe(c, 17, 7, [(3, 10), (1, 12), (0, 13), (0, 13), (1, 12), (3, 10)], lit=True, olive_tint=True, seed=79)
    carve_moss_crease(c, [(19, 7, 1), (20, 7, 1), (21, 7, 1), (22, 7, 1), (17, 9, 1), (17, 10, 0)])

    # Flat horizontal humus/bark slivers tucked flush along front crevices
    for px, py, t in [(7, 12, 2), (8, 12, 1), (9, 12, 0), (24, 13, 2), (25, 13, 1), (26, 13, 0)]:
        c.P(px, py, "oak_bark", t)

    apply_decal_rim(c, "oak_foliage", 0, 0, min_thickness=3)
    return c


# ── 3. bd-eco-water-petal-puddle (-v2 & -v3, 32x32, 2x2 decal) ──────────────


def paint_puddle_contour(c: MaterialCanvas, y0: int, spans: list[tuple[int, int]], *, seed: int) -> None:
    """Sculpt a flat 2:1 foreshortened shallow woodland rain puddle with 1px dark shore/front meniscus."""
    pts = {(x, y0 + dy) for dy, (lx, rx) in enumerate(spans) for x in range(lx, rx + 1)}
    h = len(spans)
    for (x, y) in sorted(pts):
        up_out = (x, y - 1) not in pts
        dn_out = (x, y + 1) not in pts
        lf_out = (x - 1, y) not in pts
        rt_out = (x + 1, y) not in pts
        fy = (y - y0) / float(max(1, h - 1))
        _, ct = tex_cluster(x, y, "spring_water", 4, s=seed, scale=4, amt=0.36)

        if up_out and fy < 0.55:
            # Recessed dark earth-water back rim
            c.P(x, y, "spring_water", 1 if x < 18 else 2)
        elif dn_out:
            # 1px dark front contact meniscus grounding the shallow puddle
            c.P(x, y, "spring_water", 1 if rt_out else 2)
        elif rt_out:
            c.P(x, y, "spring_water", 2)
        elif lf_out:
            c.P(x, y, "spring_water", 2 if fy < 0.45 else 3)
        else:
            diag = x * 0.45 + y * 0.85
            if fy < 0.22 and x < 17:
                t = 3
            elif 17.0 <= diag <= 22.5 or 26.0 <= diag <= 29.5:
                t = 5
            else:
                t = max(3, min(5, ct))
            c.P(x, y, "spring_water", t)


def stamp_floating_blossom(c: MaterialCanvas, x0: int, y0: int) -> None:
    """Stamp a crisp 3/4 floating 5-petal pink sakura flower + golden stamen center + water ripple glint."""
    rows = [
        ".HH.LL",
        "HHGGLL",
        "LLMMSS",
        ".MM.DD",
    ]
    pal = {
        "H": ("birch_cream", 6),
        "L": ("cherry_pink", 5),
        "M": ("cherry_pink", 4),
        "S": ("cherry_pink", 3),
        "D": ("cherry_pink", 2),
        "G": ("ginkgo_gold", 4),
    }
    stamp_template(c, x0, y0, rows, pal)
    c.HL(x0 - 1, y0 + 3, 2, "spring_water", 6)


def stamp_floating_petal(c: MaterialCanvas, x0: int, y0: int, *, flip: bool = False, glint: bool = False) -> None:
    """Stamp a 2:1 foreshortened drifting pink sakura petal on the water surface."""
    rows = ["HHLL", ".LMS"] if not flip else [".HHL", "LLMS"]
    pal = {
        "H": ("birch_cream", 6),
        "L": ("cherry_pink", 5),
        "M": ("cherry_pink", 4),
        "S": ("cherry_pink", 3),
    }
    stamp_template(c, x0, y0, rows, pal)
    if glint:
        c.HL(x0 - 1, y0 + 1, 2, "spring_water", 6)


def build_petal_puddle_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): NE-to-SW crescent rain puddle with sheltered coves (opposite to base contour)."""
    c = MaterialCanvas(32, 32, ramps)

    # Asymmetric kidney/crescent contour: upper-right lobe curving through center into broad lower-left bay
    paint_puddle_contour(
        c,
        5,
        [
            (15, 23), (12, 26), (9, 28), (6, 29), (5, 29),
            (4, 29), (4, 28), (5, 27), (6, 26), (5, 25),
            (4, 25), (3, 26), (3, 26), (3, 25), (4, 24),
            (4, 23), (5, 21), (7, 19), (9, 17), (11, 15),
        ],
        seed=29,
    )

    # Horizontal sky-blue reflection glints across flat water surface
    for x, y, w, t in [
        (15, 8, 7, 5), (17, 8, 3, 6),
        (9, 11, 8, 5), (11, 11, 4, 6),
        (18, 13, 7, 5),
        (7, 16, 8, 5), (9, 16, 3, 6),
        (14, 19, 7, 5), (16, 19, 3, 6),
        (7, 21, 6, 5),
    ]:
        c.HL(x, y, w, "spring_water", t)

    # Wet flat 3/4 slate pebbles on upper-left rim & lower-right cove notch
    stamp_template(
        c,
        6,
        7,
        [".HHH.", "HLLMS", ".SDD."],
        {"H": ("slate_stone", 4), "L": ("slate_stone", 3), "M": ("slate_stone", 2), "S": ("slate_stone", 1), "D": ("spring_water", 1)},
    )
    stamp_template(
        c,
        22,
        19,
        [".HHL.", "HLMSD"],
        {"H": ("slate_stone", 4), "L": ("slate_stone", 3), "M": ("slate_stone", 2), "S": ("slate_stone", 1), "D": ("spring_water", 1)},
    )

    # Hero floating 5-petal sakura blossom on upper-right-center + 5 drifting cleft petals
    stamp_floating_blossom(c, 18, 10)
    stamp_floating_petal(c, 12, 8, flip=False, glint=False)
    stamp_floating_petal(c, 7, 13, flip=True, glint=True)
    stamp_floating_petal(c, 23, 14, flip=False, glint=False)
    stamp_floating_petal(c, 13, 17, flip=True, glint=True)
    stamp_floating_petal(c, 7, 19, flip=False, glint=False)
    return c


def build_petal_puddle_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-lobed figure-8 woodland rain pool pinched around mossy shore pebbles."""
    c = MaterialCanvas(32, 32, ramps)

    # Upper-left pool lobe necking at y=14..15 into broader lower-right pool lobe
    paint_puddle_contour(
        c,
        5,
        [
            (7, 16), (5, 19), (4, 21), (3, 22), (3, 23),
            (3, 22), (4, 21), (5, 20), (7, 19), (9, 21),
            (10, 25), (9, 27), (8, 28), (7, 29), (7, 29),
            (8, 29), (9, 28), (10, 27), (12, 26), (14, 24), (17, 22),
        ],
        seed=47,
    )

    # Sky reflection glints in both upper-left and lower-right pool basins
    for x, y, w, t in [
        (7, 8, 7, 5), (9, 8, 3, 6),
        (12, 11, 7, 5), (14, 11, 3, 6),
        (6, 12, 5, 5),
        (13, 17, 8, 5), (15, 17, 4, 6),
        (10, 20, 7, 5),
        (17, 22, 7, 5), (19, 22, 3, 6),
    ]:
        c.HL(x, y, w, "spring_water", t)

    # Moss-kissed flat shore stone nestled in the right waist pinch + small wet pebble lower-left
    stamp_template(
        c,
        21,
        11,
        [".MMHH.", "MHHLLS", ".SSDD."],
        {
            "M": ("moss_olive", 4),
            "H": ("slate_stone", 4),
            "L": ("slate_stone", 3),
            "S": ("slate_stone", 2),
            "D": ("spring_water", 1),
        },
    )
    stamp_template(
        c,
        6,
        16,
        [".HHL.", "HLMSD"],
        {"H": ("slate_stone", 4), "L": ("slate_stone", 3), "M": ("slate_stone", 2), "S": ("slate_stone", 1), "D": ("spring_water", 1)},
    )

    # Hero floating sakura blossom in lower-right basin + drifting petals across upper-left & neck
    stamp_floating_blossom(c, 18, 18)
    stamp_floating_petal(c, 6, 9, flip=False, glint=True)
    stamp_floating_petal(c, 15, 8, flip=True, glint=False)
    stamp_floating_petal(c, 11, 13, flip=False, glint=False)
    stamp_floating_petal(c, 23, 17, flip=True, glint=True)
    stamp_floating_petal(c, 11, 21, flip=False, glint=False)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)

    specs = [
        (
            "bd-eco-flora-sakura-petal-mat-v2.png",
            build_sakura_petal_mat_v2,
            "bd_eco_b83/pieces/bd-eco-flora-sakura-petal-mat.png",
        ),
        (
            "bd-eco-flora-sakura-petal-mat-v3.png",
            build_sakura_petal_mat_v3,
            "bd_eco_b83/pieces/bd-eco-flora-sakura-petal-mat.png",
        ),
        (
            "bd-eco-flora-moss-cushion-v2.png",
            build_moss_cushion_v2,
            "bd_eco_b29/pieces/bd-eco-flora-moss-cushion.png",
        ),
        (
            "bd-eco-flora-moss-cushion-v3.png",
            build_moss_cushion_v3,
            "bd_eco_b29/pieces/bd-eco-flora-moss-cushion.png",
        ),
        (
            "bd-eco-water-petal-puddle-v2.png",
            build_petal_puddle_v2,
            "bd_eco_b66/pieces/bd-eco-water-petal-puddle.png",
        ),
        (
            "bd-eco-water-petal-puddle-v3.png",
            build_petal_puddle_v3,
            "bd_eco_b66/pieces/bd-eco-water-petal-puddle.png",
        ),
    ]

    saved_arrays: dict[str, np.ndarray] = {}
    for filename, builder, base_rel in specs:
        canvas = builder(ramps)
        out_path = save_with_base_cell_mask(canvas, OUT_DIR / filename, base_rel)
        saved_arrays[filename] = np.array(Image.open(out_path).convert("RGBA"))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    for stem in (
        "bd-eco-flora-sakura-petal-mat",
        "bd-eco-flora-moss-cushion",
        "bd-eco-water-petal-puddle",
    ):
        a2 = saved_arrays[f"{stem}-v2.png"]
        a3 = saved_arrays[f"{stem}-v3.png"]
        assert not np.array_equal(a2, a3), f"{stem}: v2 == v3"
        assert not np.array_equal(a2, a3[:, ::-1, :]), f"{stem}: v2 is mirror of v3"


if __name__ == "__main__":
    main()
