#!/usr/bin/env python3
"""beodeul_city Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b84 (4 sprites).

Craft mode: OPRN v5 + Derek Yu v3.1
- Jagged stepped 2-5px foliage tufts & whorled flower spikes (zero smooth blob() domes)
- True 3/4 foreshortened 2:1 horizontal decals & Y-depth staggering (zero rectangular foot_shadow)
- Material-tinted selective outlining with open sunlit top-left crowns/petals
- Zero #000000 pure black, zero 1px salt-and-pepper noise
"""
from __future__ import annotations

from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b84/pieces"


def stamp_template(
    c: MaterialCanvas, x0: int, y0: int, rows: list[str], legend: dict[str, tuple[str, int]]
) -> None:
    """Stamp an explicit 2-5px chunky pixel template onto MaterialCanvas."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and ch in legend:
                mat, tone = legend[ch]
                c.P(x0 + dx, y0 + dy, mat, tone)


def paint_needle_sheaf(
    c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, mat: str = "pine_teal", dry_mat: str = "moss_olive", seed: int = 1
) -> None:
    """Paint a flat 2:1 foreshortened conifer needle bed with jagged serrated tips."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            nx = dx / max(1.0, float(rx))
            ny = dy / max(1.0, float(ry))
            # Jagged notched boundary (stepped 2-3px needle tufts, never smooth ellipse)
            notch = 0.16 if ((dx + seed) // 2 + dy) % 2 == 0 else -0.10
            if nx * nx + ny * ny > 1.0 + notch:
                continue
            px, py = cx + dx, cy + dy
            _, ct = tex_cluster(px, py, mat, 3, s=seed, scale=2, amt=0.45)
            # Flat 3/4 horizontal lighting + 1px dark front/lower-right rim
            if dy == ry or (dy == ry - 1 and dx >= 2 and nx * nx + ny * ny > 0.72):
                c.P(px, py, mat, 0)
            elif dy <= -ry + 1 and dx <= 1:
                c.P(px, py, mat, 4 if dx < -1 else 3)
            else:
                use_dry = ((dx // 2 + dy + seed) % 5 == 0)
                if use_dry:
                    c.P(px, py, dry_mat, 3 if dy <= 0 else 2)
                else:
                    c.P(px, py, mat, max(1, min(4, ct)))


def gen_pine_cone_mat(ramps: PaletteRamps) -> None:
    """bd-eco-flora-pine-cone-mat (32x16, 2x1 decal): pinecones & conifer needle scatter."""
    c = MaterialCanvas(32, 16, ramps)

    # 1. Three Y-staggered flat 2:1 conifer needle beds (back-left, back-right, front-center)
    paint_needle_sheaf(c, 10, 6, 7, 3, mat="pine_teal", dry_mat="moss_olive", seed=3)
    paint_needle_sheaf(c, 22, 6, 7, 3, mat="pine_teal", dry_mat="moss_olive", seed=9)
    paint_needle_sheaf(c, 15, 11, 9, 3, mat="pine_teal", dry_mat="moss_olive", seed=17)

    # 2. Chunky 2-4px fallen dry russet pine needle fans & small woody twig
    dry_fans = [
        # Back-left amber needle fan
        (3, 5, "autumn_amber", [(0, 0, 3), (1, 0, 3), (1, 1, 2), (2, 1, 2), (3, 1, 1)]),
        # Center-top olive/amber fallen needles
        (13, 3, "moss_olive", [(0, 1, 4), (1, 0, 4), (2, 0, 3), (2, 1, 2), (3, 1, 2)]),
        # Front-left dry needle tuft
        (5, 11, "autumn_amber", [(0, 1, 3), (1, 1, 3), (2, 0, 2), (2, 1, 1), (3, 0, 2)]),
        # Front-right olive needle spray
        (24, 11, "pine_teal", [(0, 0, 4), (1, 0, 4), (2, 1, 3), (3, 1, 2), (1, 1, 1)]),
        (26, 9, "moss_olive", [(0, 0, 4), (1, 0, 3), (2, 1, 2), (1, 1, 1)]),
    ]
    for fx, fy, mat, pts in dry_fans:
        for dx, dy, t in pts:
            c.P(fx + dx, fy + dy, mat, t)

    # Short fallen conifer twig connecting mid-right to front
    for px, py, t in [(13, 8, 3), (14, 8, 3), (15, 9, 2), (16, 9, 1), (17, 10, 1)]:
        c.P(px, py, "oak_bark", t)

    # Bright 2-3px green needle tufts overlapping twig edge
    for px, py, t in [(11, 8, 4), (12, 8, 5), (12, 9, 3), (20, 8, 4), (21, 8, 3)]:
        c.P(px, py, "pine_teal", t)

    # 3. Three chunky 3/4 pinecones with stepped overlapping scale plates (open sunlit top-left!)
    cone_legend = {
        "H": ("red_cedar", 5),   # sunlit upper-left scale tip
        "L": ("oak_bark", 4),    # lit brown scale plate
        "M": ("oak_bark", 3),    # mid warm brown scale
        "R": ("red_cedar", 3),   # russet cedar mid-scale
        "S": ("oak_bark", 2),    # shaded right/lower scale
        "C": ("oak_bark", 1),    # inter-scale crevice notch
        "D": ("oak_bark", 0),    # 1px bottom contact rim
    }

    # Back-right upright-tilted pinecone (x=20..25, y=2..8) — visible 3/4 top scale crown
    stamp_template(c, 20, 2, [".HL...", "HLMC..", "LCHMS.", "MLCRSD", ".MCSCD", "..SDD."], cone_legend)
    # Foreground-left chunky resting pinecone on side (x=6..13, y=6..12)
    stamp_template(
        c, 6, 6, ["..HHLL..", ".HLCLMS.", "HLMCMLSD", "LMCRMSCD", ".SCMSDD.", "..DDDD.."], cone_legend
    )
    # Foreground-right smaller angled pinecone (x=17..22, y=9..14)
    stamp_template(c, 17, 9, [".HLL..", "HLCMS.", "LMCRSD", ".MSCDD", "..DDD."], cone_legend)

    c.save(OUT_DIR / "bd-eco-flora-pine-cone-mat.png")


def stamp_ivy_leaf(
    c: MaterialCanvas, x0: int, y0: int, *, mat: str = "oak_foliage", bright: bool = False, flip: bool = False
) -> None:
    """Stamp a flat 2:1 foreshortened 3-lobed ivy leaf plate (open sunlit top-left, 1px dark front rim)."""
    hi = 5 if bright else 4
    mid = 4 if bright else 3
    lo = 3 if bright else 2
    vein = ("pine_teal", 5) if mat == "oak_foliage" else ("lush_green", 6)
    legend = {
        "H": (mat, hi),
        "M": (mat, mid),
        "V": vein,
        "L": (mat, lo),
        "S": (mat, 1),
        "D": (mat, 0),
    }
    rows = [
        ".HH.M.",
        "HHVML.",
        ".MVLSD",
        "..SDD.",
    ]
    if flip:
        rows = [
            ".HH.M.",
            ".HMVML",
            "HMLSD.",
            ".DD...",
        ]
    stamp_template(c, x0, y0, rows, legend)


def gen_ivy_ground_runner(ramps: PaletteRamps) -> None:
    """bd-eco-flora-ivy-ground-runner (32x32, 2x2 decal): branching woodland ivy vine mat."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Flat 2:1 damp woodland moss/soil pockets strictly under central runner forks
    damp_patches = [
        (11, 10, 6, 2),
        (14, 15, 7, 3),
        (9, 19, 6, 3),
        (18, 21, 6, 2),
    ]
    for cx, cy, rx, ry in damp_patches:
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if (dx * dx) / max(1.0, rx * rx) + (dy * dy) / max(1.0, ry * ry) <= 1.0:
                    px, py = cx + dx, cy + dy
                    _, t = tex_cluster(px, py, "oak_foliage", 1, s=11, scale=2, amt=0.5)
                    mat = "oak_bark" if (px // 2 + py) % 3 == 0 else "oak_foliage"
                    c.P(px, py, mat, max(0, min(2, t)))

    # 2. Branching woody ivy runner stems & creeping tendrils (oak_bark 1..3)
    runners = [
        # Main diagonal runner from upper-left to lower-right
        [(5, 5), (7, 7), (10, 9), (13, 12), (16, 15), (19, 19), (23, 23), (27, 26)],
        # Upper-right creeping branch
        [(11, 9), (15, 8), (19, 6), (24, 5), (27, 6)],
        # Mid-right tendril fork
        [(16, 15), (21, 14), (25, 13), (28, 15)],
        # Lower-left sprawling runner
        [(13, 13), (10, 17), (7, 21), (4, 24), (6, 27)],
        # Front-center short runner
        [(15, 18), (14, 23), (15, 27), (18, 28)],
    ]
    for path in runners:
        for (x0, y0), (x1, y1) in zip(path, path[1:]):
            c.line(x0, y0, x1, y1, "oak_bark", 2)
            c.line(x0, y0 + 1, x1, y1 + 1, "oak_bark", 0)
        # Lit top-left stem ridge on main nodes
        for nx, ny in path[:-1]:
            c.P(nx, ny, "oak_bark", 3)

    # Delicate green shoot tips at the outer ends of runners
    shoot_tips = [
        (3, 4, "lush_green", [(0, 0, 4), (1, 0, 3), (1, 1, 2)]),
        (27, 5, "lush_green", [(0, 0, 4), (1, 1, 3), (2, 1, 2)]),
        (28, 15, "lush_green", [(0, 0, 4), (1, 0, 3), (1, 1, 1)]),
        (3, 24, "lush_green", [(0, 0, 4), (0, 1, 3), (1, 1, 1)]),
        (27, 26, "lush_green", [(0, 0, 4), (1, 0, 3), (1, 1, 1)]),
        (17, 28, "lush_green", [(0, 0, 4), (1, 0, 3), (2, 1, 1)]),
    ]
    for sx, sy, mat, pts in shoot_tips:
        for dx, dy, t in pts:
            c.P(sx + dx, sy + dy, mat, t)

    # 3. Y-depth ordered (back y -> front y) jagged 3-lobed ivy leaf plates
    leaves = [
        (4, 3, "oak_foliage", True, False),
        (19, 4, "lush_green", False, True),
        (13, 6, "pine_teal", False, False),
        (22, 6, "oak_foliage", True, False),
        (7, 7, "oak_foliage", False, True),
        (10, 9, "lush_green", True, False),
        (16, 10, "oak_foliage", False, False),
        (23, 11, "lush_green", False, True),
        (5, 13, "pine_teal", False, False),
        (13, 13, "oak_foliage", True, True),
        (19, 14, "pine_teal", False, False),
        (9, 16, "oak_foliage", False, False),
        (15, 17, "lush_green", True, False),
        (22, 18, "oak_foliage", False, True),
        (5, 20, "lush_green", False, True),
        (11, 21, "pine_teal", True, False),
        (18, 21, "oak_foliage", True, False),
        (7, 24, "oak_foliage", True, False),
        (13, 24, "lush_green", False, True),
        (22, 23, "lush_green", True, False),
    ]
    for lx, ly, mat, bright, flip in leaves:
        stamp_ivy_leaf(c, lx, ly, mat=mat, bright=bright, flip=flip)

    c.save(OUT_DIR / "bd-eco-flora-ivy-ground-runner.png")


def stamp_buttercup_rosette(c: MaterialCanvas, cx: int, cy: int, *, seed: int = 0) -> None:
    """Paint a jagged palmately-lobed 2:1 foreshortened buttercup basal leaf rosette."""
    legend = {
        "B": ("lush_green", 5),
        "H": ("lush_green", 4),
        "M": ("lush_green", 3),
        "O": ("oak_foliage", 4),
        "G": ("oak_foliage", 3),
        "S": ("oak_foliage", 2),
        "K": ("lush_green", 1),
        "D": ("oak_foliage", 0),
    }
    rows_a = [
        "..BH..OM...",
        ".BHMMOGGM..",
        "BHMKSGGMSD.",
        ".MKD.SDDD..",
        "..DD.......",
    ]
    rows_b = [
        "...BH..HO..",
        ".OBHMMGGMS.",
        "OGMKSGMKSD.",
        ".SDDD.KDD..",
    ]
    rows = rows_a if seed % 2 == 0 else rows_b
    stamp_template(c, cx - 5, cy - 2, rows, legend)


def stamp_buttercup_flower(c: MaterialCanvas, x0: int, y0: int, *, large: bool = True) -> None:
    """Stamp a chunky 3/4 golden buttercup cup blossom (zero dark outline on sunlit top-left!)."""
    legend = {
        "W": ("ginkgo_gold", 5),   # sunlit pale butter-gold upper-left petal
        "Y": ("ginkgo_gold", 4),   # bright yellow petal
        "G": ("ginkgo_gold", 3),   # rich golden lower/right petal
        "D": ("ginkgo_gold", 2),   # shaded underside gold
        "C": ("autumn_amber", 4),  # warm golden-amber stamen ring
        "A": ("autumn_amber", 2),  # deep amber cup center
        "L": ("lush_green", 2),    # green sepal support underneath
    }
    if large:
        rows = [
            ".WW.YY",
            "WWYCAG",
            ".YGGLD",
            "..LDL.",
        ]
    else:
        rows = [
            ".WWY.",
            "WYCAG",
            ".GDLD",
        ]
    stamp_template(c, x0, y0, rows, legend)


def gen_sunlit_buttercup(ramps: PaletteRamps) -> None:
    """bd-eco-flora-sunlit-buttercup (32x32, 2x2 decal): golden buttercup clearing patch."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Interlocking Y-depth staggered jagged palmately-lobed foliage bed (back -> front)
    rosettes = [
        (10, 9, 0),
        (21, 10, 1),
        (15, 14, 1),
        (9, 19, 0),
        (21, 19, 1),
        (14, 23, 0),
        (22, 24, 0),
    ]
    for rx, ry, s in rosettes:
        stamp_buttercup_rosette(c, rx, ry, seed=s)

    # Shaded inter-clump foliage pockets uniting central clearing bed (zero isolated holes)
    bridge_lobes = [
        (13, 10, "oak_foliage", [(0, 0, 3), (1, 0, 4), (2, 0, 3), (1, 1, 2), (2, 1, 1), (3, 1, 2)]),
        (11, 15, "oak_foliage", [(0, 0, 3), (1, 0, 2), (2, 0, 2), (0, 1, 1), (1, 1, 1)]),
        (13, 16, "oak_foliage", [(0, 0, 2), (1, 0, 3), (2, 0, 2), (1, 1, 1), (2, 1, 1), (3, 1, 2)]),
        (17, 16, "lush_green", [(0, 0, 4), (1, 0, 3), (2, 0, 2), (1, 1, 1), (2, 1, 1)]),
        (7, 23, "lush_green", [(0, 0, 5), (1, 0, 4), (2, 0, 3), (1, 1, 2), (2, 1, 0), (3, 1, 0)]),
    ]
    for bx, by, mat, pts in bridge_lobes:
        for dx, dy, t in pts:
            c.P(bx + dx, by + dy, mat, t)

    # 2. Short angled flower stalks rising cleanly from leaf rosettes to blossoms
    stalks = [
        (9, 9, 8, 6),
        (14, 10, 14, 7),
        (21, 10, 21, 7),
        (24, 11, 25, 9),
        (14, 14, 13, 11),
        (19, 15, 20, 13),
        (8, 19, 7, 17),
        (13, 22, 13, 19),
        (20, 22, 20, 18),
        (24, 24, 25, 21),
    ]
    for x0, y0, x1, y1 in stalks:
        c.line(x0, y0, x1, y1, "lush_green", 3)
        c.P(x0, y0, "oak_foliage", 1)

    # 3. Back-to-front Y-staggered golden buttercup blossoms & 2x2 golden buds
    stamp_buttercup_flower(c, 6, 4, large=False)
    stamp_buttercup_flower(c, 19, 5, large=True)
    for bx, by in [(13, 6), (25, 8), (4, 19)]:
        c.P(bx, by, "ginkgo_gold", 5)
        c.P(bx + 1, by, "ginkgo_gold", 3)
        c.P(bx, by + 1, "ginkgo_gold", 3)
        c.P(bx + 1, by + 1, "lush_green", 2)

    stamp_buttercup_flower(c, 11, 10, large=True)
    stamp_buttercup_flower(c, 19, 11, large=False)

    stamp_buttercup_flower(c, 5, 15, large=True)
    stamp_buttercup_flower(c, 11, 18, large=False)
    stamp_buttercup_flower(c, 18, 16, large=True)
    stamp_buttercup_flower(c, 23, 20, large=False)

    c.save(OUT_DIR / "bd-eco-flora-sunlit-buttercup.png")


def stamp_sage_leaf_base(c: MaterialCanvas, cx: int, cy: int, *, variant: int = 0) -> None:
    """Paint a 2:1 foreshortened jagged mint/sage leaf rosette in silvery pine_teal & moss_olive."""
    legend = {
        "P": ("pine_teal", 5),
        "T": ("pine_teal", 4),
        "M": ("pine_teal", 3),
        "S": ("pine_teal", 2),
        "K": ("pine_teal", 1),
        "D": ("pine_teal", 0),
        "O": ("moss_olive", 4),
        "G": ("lush_green", 3),
    }
    rows = (
        [
            "..PT...OM..",
            ".PTMMSOGMS.",
            "PTMKSKGMKSD",
            ".SKDD.KDDD.",
        ]
        if variant == 0
        else [
            ".PT..OG....",
            "PTMMOGMMS..",
            ".MKSKGMKSD.",
            "..DDD.KDD..",
        ]
    )
    stamp_template(c, cx - 5, cy - 2, rows, legend)


def stamp_sage_spike(
    c: MaterialCanvas,
    cx: int,
    y_top: int,
    *,
    whorls: int = 3,
    pink_tip: bool = False,
    lean: int = 0,
) -> None:
    """Sculpt an upright/gently-fanning 3/4 tiered whorled violet-blue wild sage/mint spike."""
    tx = cx + lean
    tip_mat, tip_t = ("cherry_pink", 4) if pink_tip else ("wisteria_violet", 6)
    c.P(tx, y_top, tip_mat, tip_t)
    c.P(tx + 1, y_top, "wisteria_violet", 4)
    c.P(tx - 1, y_top + 1, "wisteria_violet", 6)
    c.P(tx, y_top + 1, "wisteria_violet", 4)
    c.P(tx + 1, y_top + 1, "wisteria_violet", 2)

    y = y_top + 2
    for w_idx in range(whorls):
        wx = cx + (lean if w_idx == 0 else 0)
        c.P(wx - 2, y, "wisteria_violet", 6)
        c.P(wx - 1, y, "wisteria_violet", 5)
        c.P(wx, y, "wisteria_violet", 4)
        c.P(wx + 1, y, "wisteria_violet", 3)
        if w_idx >= 1:
            c.P(wx + 2, y, "wisteria_violet", 1)

        c.P(wx - 2, y + 1, "wisteria_violet", 4)
        c.P(wx - 1, y + 1, "wisteria_violet", 3)
        c.P(wx, y + 1, "wisteria_violet", 2)
        c.P(wx + 1, y + 1, "wisteria_violet", 1)
        if w_idx >= 1:
            c.P(wx + 2, y + 1, "wisteria_violet", 0)

        if w_idx < whorls - 1:
            c.P(wx - 1, y + 2, "pine_teal", 4)
            c.P(wx, y + 2, "pine_teal", 2)
            c.P(wx + 1, y + 2, "pine_teal", 1)
            y += 3
        else:
            c.P(cx - 1, y + 2, "pine_teal", 3)
            c.P(cx, y + 2, "lush_green", 2)
            c.P(cx + 1, y + 2, "pine_teal", 1)
            c.P(cx, y + 3, "pine_teal", 1)


def gen_lavender_sage(ramps: PaletteRamps) -> None:
    """bd-eco-flora-lavender-sage (32x32, 2x2 decal): upright violet-blue wild mint/sage spikes."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Back basal foliage cushions (higher Y)
    stamp_sage_leaf_base(c, 11, 15, variant=0)
    stamp_sage_leaf_base(c, 20, 16, variant=1)

    # 2. Back row flower spikes (higher Y, tucked behind mid/front spikes)
    stamp_sage_spike(c, 11, 3, whorls=3, pink_tip=False, lean=-1)
    stamp_sage_spike(c, 17, 4, whorls=3, pink_tip=True, lean=0)
    stamp_sage_spike(c, 23, 6, whorls=2, pink_tip=False, lean=1)

    # 3. Cohesive mid basal sage leaf rosettes overlapping bases of back spikes (no hollow gap!)
    stamp_sage_leaf_base(c, 15, 19, variant=0)
    stamp_sage_leaf_base(c, 8, 21, variant=1)
    stamp_sage_leaf_base(c, 15, 22, variant=0)
    stamp_sage_leaf_base(c, 23, 22, variant=1)

    # 4. Mid row flower spikes (staggered X & Y with gentle outward fan!)
    stamp_sage_spike(c, 7, 8, whorls=3, pink_tip=False, lean=-1)
    stamp_sage_spike(c, 14, 8, whorls=3, pink_tip=False, lean=0)
    stamp_sage_spike(c, 24, 10, whorls=3, pink_tip=True, lean=1)

    # 5. Foreground basal mint/sage leaf rosettes & Hero foreground spikes
    stamp_sage_leaf_base(c, 11, 26, variant=0)
    stamp_sage_leaf_base(c, 16, 25, variant=1)
    stamp_sage_leaf_base(c, 21, 27, variant=1)

    stamp_sage_spike(c, 11, 13, whorls=3, pink_tip=True, lean=-1)
    stamp_sage_spike(c, 19, 12, whorls=4, pink_tip=False, lean=0)

    # Crisp opposite-paired pointed sage leaves clasping lower foreground stems
    clasping_leaves = [
        (8, 24, "pine_teal", [(0, 0, 5), (1, 0, 4), (2, 1, 2), (1, 1, 1)]),
        (13, 23, "lush_green", [(0, 0, 4), (1, 0, 3), (2, 1, 2), (1, 1, 1)]),
        (16, 24, "pine_teal", [(0, 0, 5), (1, 0, 4), (1, 1, 2), (2, 1, 1)]),
        (21, 25, "moss_olive", [(0, 1, 3), (1, 0, 4), (2, 0, 3), (2, 1, 1)]),
    ]
    for lx, ly, mat, pts in clasping_leaves:
        for dx, dy, t in pts:
            c.P(lx + dx, ly + dy, mat, t)

    c.save(OUT_DIR / "bd-eco-flora-lavender-sage.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    gen_pine_cone_mat(ramps)
    gen_ivy_ground_runner(ramps)
    gen_sunlit_buttercup(ramps)
    gen_lavender_sage(ramps)
    print(f"Generated 4 bd_eco_b84 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
