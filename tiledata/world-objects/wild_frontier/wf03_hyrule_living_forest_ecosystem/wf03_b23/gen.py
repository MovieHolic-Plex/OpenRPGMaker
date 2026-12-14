#!/usr/bin/env python3
"""1-shot v5 + Derek Yu v3.1 generator for wild_frontier wf03_b23 (4 forest stump/log sprites)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "fable-city.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata"
    / "world-objects"
    / "wild_frontier"
    / "wf03_hyrule_living_forest_ecosystem"
    / "wf03_b23"
    / "pieces"
)


def paint_rows(mc: MaterialCanvas, x0: int, y0: int, rows: list[str], legend: dict[str, tuple[str, int]]) -> None:
    """Paint an explicit pixel-cluster stamp using a character->(material, tone) map."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                mat, tone = legend[ch]
                mc.P(x0 + dx, y0 + dy, mat, tone)


def paint_tuft(mc: MaterialCanvas, x: int, y: int, mat: str = "foliage", bright: bool = True) -> None:
    """Crisp 4x3 stepped foliage/moss tuft lit from 45-deg top-left (no 1px speckles)."""
    hi = 6 if bright and mc.ramp_len(mat) >= 7 else min(mc.ramp_len(mat) - 1, 5)
    mid = max(2, hi - 1)
    lo = max(1, hi - 3)
    sh = max(0, hi - 4)
    mc.R(x + 1, y, 2, 1, mat, hi)
    mc.R(x, y + 1, 2, 1, mat, hi)
    mc.R(x + 2, y + 1, 2, 1, mat, mid)
    mc.R(x, y + 2, 2, 1, mat, lo)
    mc.R(x + 2, y + 2, 2, 1, mat, sh)


def make_stump_korok_leaf(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-stump-korok-leaf (32x32): 3/4 flat-topped stump with bright carved Korok leaf emblem."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Grounded contact shadow under root flares (2px opaque foot shadow, bottom-right weighted)
    mc.R(5, 28, 23, 2, "ink", 0)
    mc.R(3, 27, 4, 2, "ink", 0)
    mc.R(25, 27, 4, 2, "ink", 0)
    mc.R(8, 30, 17, 1, "ink", 1)

    # 2. Chunky overlapping 3D root buttresses (5 distinct lobes, 3-5px thick, top-left lit)
    # Back-left root flare
    mc.R(3, 22, 4, 3, "wood", 4)
    mc.R(2, 24, 4, 3, "wood", 5)
    mc.R(2, 26, 4, 2, "wood", 3)
    # Back-right shaded root flare
    mc.R(25, 22, 4, 3, "wood", 2)
    mc.R(26, 24, 4, 3, "wood", 1)
    mc.R(26, 26, 3, 2, "darkwood", 1)

    # Cylindrical bark trunk core (x=6..25, y=12..26) sculpted in 3-4px vertical bark plates
    mc.R(6, 12, 20, 15, "wood", 3)
    # Left sunlit bark plates
    mc.R(6, 13, 3, 12, "wood", 5)
    mc.R(9, 14, 4, 12, "wood", 4)
    mc.R(11, 15, 2, 8, "wood", 5)
    # Center-left bark groove & midtone plate
    mc.R(13, 15, 2, 11, "wood", 2)
    mc.R(15, 14, 4, 12, "wood", 3)
    mc.R(15, 16, 2, 7, "wood", 4)
    # Right shaded bark plates & deep bark crevices
    mc.R(19, 15, 2, 11, "wood", 1)
    mc.R(21, 14, 3, 12, "wood", 2)
    mc.R(24, 13, 2, 12, "wood", 1)
    mc.R(25, 15, 1, 10, "darkwood", 1)

    # Front overlapping root toes (3 front lobes staggered in Y)
    # Front-left root lobe
    mc.R(4, 24, 5, 3, "wood", 5)
    mc.R(3, 26, 5, 2, "wood", 4)
    mc.R(8, 25, 2, 3, "wood", 2)
    # Front-center root lobe (deepest Y)
    mc.R(12, 24, 5, 3, "wood", 4)
    mc.R(12, 26, 4, 3, "wood", 3)
    mc.R(11, 27, 4, 2, "wood", 4)
    mc.R(16, 25, 2, 4, "wood", 1)
    # Front-right shaded root lobe
    mc.R(20, 24, 5, 3, "wood", 2)
    mc.R(22, 26, 5, 2, "wood", 1)
    mc.R(24, 27, 4, 2, "darkwood", 1)

    # Under-lip bark overhang shadow right below the cut top plane
    mc.R(7, 15, 18, 1, "wood", 1)
    mc.R(9, 16, 15, 1, "wood", 1)
    mc.R(6, 14, 3, 1, "wood", 2)

    # 3. Broad 3/4 flat-topped cut wood plane (y=4..15, ~40% of sprite height, irregular scalloped oval)
    top_rows = [
        "......bbbbbbbbbbbb......",  # y=4  sunlit back-top bark rim (NO dark outline!)
        "....bbWWWWWWWWWWWWcc....",  # y=5
        "..bbWWWWWWWWWWWWWWLLcc..",  # y=6
        ".bWWWWWWWWMMMMMMLLLLLLd.",  # y=7
        ".bWWWWWWMMMMMMMMMMLLLLd.",  # y=8
        "bWWWWWWMMMMMMMMMMMMLLLLd",  # y=9
        "bWWWWWWMMMMMMMMMMMMLLLLd",  # y=10
        ".cWWWWWWMMMMMMMMMMLLLLd.",  # y=11
        ".cLLLLLLLLMMMMMMLLLLLLd.",  # y=12
        "..ccLLLLLLLLLLLLLLLLdd..",  # y=13
        "....ccBBBBBBBBBBBBdd....",  # y=14 1px bright front wood bevel!
        "......dddddddddddd......",  # y=15 front bark lip edge
    ]
    top_legend = {
        "b": ("wood", 5),     # sunlit top-left bark rim (sel-out bright!)
        "c": ("wood", 4),     # mid bark rim
        "d": ("wood", 2),     # shaded right/front bark rim
        "W": ("cedar", 6),    # sunlit top-left cut sapwood
        "L": ("cedar", 5),    # warm mid-bright cut sapwood
        "M": ("cedar", 4),    # warm inner heartwood bed
        "B": ("cream", 5),    # crisp 1px front bevel highlight
    }
    paint_rows(mc, 4, 4, top_rows, top_legend)

    # Subtle 2-3px stepped heartwood grain clusters (non-concentric!)
    mc.R(8, 7, 3, 2, "cream", 5)
    mc.R(20, 10, 3, 2, "cedar", 3)

    # 4. Carved bright Korok leaf emblem inlaid on the warm wood top plane (x=9..22, y=6..13)
    # Recessed carved groove on top-left edge (cedar[2..3]) + lush bright leaf fill + bright stem/veins
    leaf_rows = [
        "...gg....gg...",  # y=6  notched heart-leaf lobes
        "..gGGggggGGg..",  # y=7
        ".gGGGGGGGGFFg.",  # y=8
        ".gGGGVVVVFFFd.",  # y=9  central vein + carved right groove
        "..gGGFFVFFFFd.",  # y=10
        "...gGFFFFFdd..",  # y=11
        "....ddFFddVV..",  # y=12 petiole stem extending bottom-right
    ]
    leaf_legend = {
        "g": ("cedar", 2),    # carved wood recess shadow along top-left groove
        "d": ("cedar", 3),    # lower groove edge
        "G": ("foliage", 6),  # bright sunlit leaf emblem green (#a4d468)
        "F": ("foliage", 5),  # rich vibrant leaf emblem green (#73b83e)
        "V": ("cream", 6),    # crisp bright carved central vein & stem
    }
    paint_rows(mc, 9, 6, leaf_rows, leaf_legend)

    # 5. Stepped moss cushions & tiny twin-leaf woodland sprout on left root
    paint_tuft(mc, 5, 20, "moss", bright=True)
    paint_tuft(mc, 7, 22, "foliage", bright=False)
    # Little 2-leaf sprout on top-left root
    mc.R(2, 20, 2, 2, "foliage", 6)
    mc.R(4, 21, 2, 2, "foliage", 5)
    mc.R(3, 22, 2, 2, "foliage", 3)
    # Right base moss tuck
    mc.R(22, 23, 3, 2, "moss", 3)
    mc.R(23, 24, 3, 2, "moss", 2)

    return mc


def make_log_birch_fallen(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-log-birch-fallen (48x16): 3/4 fallen white-bark birch log nestled in green grass tufts."""
    mc = MaterialCanvas(48, 16, ramps)

    # 1. Back grass tufts behind the fallen log (staggered Y depth, stepped 2-4px clusters)
    paint_tuft(mc, 8, 1, "foliage", bright=True)
    paint_tuft(mc, 12, 2, "foliage", bright=False)
    paint_tuft(mc, 29, 1, "foliage", bright=True)
    paint_tuft(mc, 33, 2, "moss", bright=True)

    # 2. Grounded 2px contact shadow beneath the log cylinder (y=13..14)
    mc.R(5, 13, 38, 2, "ink", 0)
    mc.R(8, 14, 33, 1, "ink", 1)

    # 3. Main 3/4 birch log cylinder (x=5..42, gently angled in 3/4 depth: left y=4..12 -> right y=3..11)
    for x in range(6, 43):
        y_shift = 0 if x < 26 else -1
        yt = 4 + y_shift
        # Sunlit top bark plane (4px broad 3/4 top surface! No dark top outline)
        mc.P(x, yt, "white", 4)          # soft back-top edge (sel-out light!)
        mc.P(x, yt + 1, "white", 6)      # bright sunlit birch crown
        mc.P(x, yt + 2, "white", 6)      # broad sunlit top plane
        mc.P(x, yt + 3, "cream", 6)      # 1px warm specular cylinder ridge
        # Curved front bark face (5px tall rolling into shadow)
        mc.P(x, yt + 4, "white", 4)
        mc.P(x, yt + 5, "white", 3)
        mc.P(x, yt + 6, "stone", 3)
        mc.P(x, yt + 7, "stone", 2)
        mc.P(x, yt + 8, "stone", 1)      # shaded underside rim

    # Tapered broken splinters on right end (x=41..44, y=3..10) showing warm inner wood
    mc.R(41, 4, 3, 2, "cedar", 5)
    mc.R(42, 6, 3, 2, "cedar", 4)
    mc.R(41, 8, 2, 2, "wood", 2)
    mc.R(43, 5, 2, 1, "cream", 5)

    # 4. Prominent 3/4 elliptical cut/hollow cross-section on left end (x=3..9, y=4..12)
    end_rows = [
        "..wwww..",  # y=4  white bark upper rim
        ".wWWWWc.",  # y=5  warm sapwood top
        "wWWCCCLs",  # y=6  sapwood + heartwood center
        "wWCCCCLs",  # y=7
        "wWCCCCLs",  # y=8
        "wWLLLLss",  # y=9
        ".sLLLLs.",  # y=10
        "..ssss..",  # y=11 shaded bottom bark rim
    ]
    end_legend = {
        "w": ("white", 5),
        "c": ("stone", 3),
        "s": ("stone", 2),
        "W": ("cream", 5),
        "L": ("cedar", 5),
        "C": ("cedar", 3),  # darker heartwood core
    }
    paint_rows(mc, 3, 4, end_rows, end_legend)

    # 5. Chunky 3/4 broken branch stub jutting up from mid-log (x=21..25, y=1..6) with flat 3/4 cut cap
    mc.R(21, 1, 4, 2, "cedar", 5)   # 3/4 top cut face of stub
    mc.R(21, 1, 2, 1, "cream", 5)
    mc.R(21, 3, 2, 3, "white", 6)   # sunlit left bark of stub
    mc.R(23, 3, 2, 3, "stone", 3)   # shaded right bark of stub
    mc.R(25, 4, 1, 3, "stone", 1)   # stub cast crease onto log top

    # 6. Signature horizontal dark birch lenticel bark notches (2-4px chunky bands, never 1px noise!)
    # Top-plane foreshortened notches
    mc.R(12, 5, 3, 1, "stone", 2)
    mc.R(18, 6, 2, 1, "darkwood", 3)
    mc.R(28, 4, 3, 1, "stone", 2)
    mc.R(36, 5, 3, 1, "darkwood", 3)
    # Front-plane curving birch bark scars
    mc.R(10, 8, 3, 2, "darkwood", 2)
    mc.R(15, 10, 4, 1, "darkwood", 2)
    mc.R(23, 9, 3, 2, "darkwood", 2)
    mc.R(31, 7, 4, 2, "darkwood", 3)
    mc.R(37, 9, 3, 2, "darkwood", 2)

    # 7. Velvet green moss saddle draping over top-back bark (x=15..20, y=3..6)
    mc.R(15, 3, 4, 2, "moss", 5)
    mc.R(14, 4, 6, 2, "moss", 4)
    mc.R(16, 6, 4, 1, "foliage", 3)

    # 8. Foreground green grass tufts overlapping the log base (3 asymmetric clumps)
    # Left grass clump
    mc.R(3, 11, 2, 3, "foliage", 5)
    mc.R(5, 10, 2, 4, "foliage", 6)
    mc.R(7, 11, 3, 3, "foliage", 4)
    mc.R(6, 13, 4, 2, "foliage", 2)
    # Mid grass clump
    mc.R(18, 10, 2, 4, "foliage", 6)
    mc.R(20, 9, 2, 5, "foliage", 5)
    mc.R(22, 11, 3, 3, "foliage", 3)
    mc.R(19, 13, 5, 2, "foliage", 2)
    # Right grass clump
    mc.R(34, 10, 2, 4, "foliage", 6)
    mc.R(36, 9, 3, 4, "foliage", 5)
    mc.R(39, 10, 3, 3, "foliage", 4)
    mc.R(35, 12, 6, 2, "foliage", 2)

    return mc


def make_stump_hollow_pool(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-stump-hollow-pool (32x32): 3/4 rotted hollow stump with clear blue rainwater mirror."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Grounded 2px contact shadow under ancient spreading roots
    mc.R(4, 28, 24, 2, "ink", 0)
    mc.R(2, 27, 4, 2, "ink", 0)
    mc.R(26, 27, 4, 2, "ink", 0)
    mc.R(7, 30, 18, 1, "ink", 1)

    # 2. Ancient rotted oak trunk & 5 gnarly root buttresses (x=2..29, y=11..28)
    mc.R(5, 11, 22, 16, "wood", 2)
    # Left sunlit bark plates
    mc.R(5, 11, 3, 14, "wood", 4)
    mc.R(8, 13, 3, 13, "wood", 3)
    mc.R(6, 14, 2, 9, "wood", 5)
    # Deep rotted bark clefts in front
    mc.R(11, 15, 2, 12, "darkwood", 2)
    mc.R(13, 16, 4, 11, "wood", 3)
    mc.R(17, 16, 2, 11, "darkwood", 1)
    mc.R(19, 15, 4, 12, "wood", 2)
    mc.R(23, 12, 4, 14, "darkwood", 2)
    mc.R(25, 14, 2, 12, "darkwood", 1)

    # Spreading root lobes
    # Left flaring root
    mc.R(3, 22, 4, 4, "wood", 4)
    mc.R(2, 25, 4, 3, "wood", 5)
    mc.R(5, 26, 3, 2, "wood", 3)
    # Front-left root toe
    mc.R(8, 24, 4, 4, "wood", 4)
    mc.R(7, 27, 4, 2, "wood", 3)
    # Front-center dark cleft + root toe
    mc.R(14, 25, 4, 4, "wood", 3)
    mc.R(14, 27, 3, 2, "wood", 2)
    # Front-right & far-right shaded roots
    mc.R(20, 25, 5, 3, "wood", 2)
    mc.R(21, 27, 5, 2, "darkwood", 2)
    mc.R(25, 23, 4, 4, "darkwood", 2)
    mc.R(26, 26, 4, 2, "darkwood", 1)

    # 3. Staggered 3/4 rotted hollow crown + inner back wooden wall thickness + clear blue water pool!
    # Notice: back rim sits higher (y=3..6) with jagged rotted wood teeth;
    # inner back wood wall (y=6..9) is clearly visible ABOVE the water surface (y=9..15);
    # front rim dips lower on front-right (y=15..17) with 1px bright bevel & rotted notch!
    crown_rows = [
        ".....bbb...bbbbbbb......",  # y=3  jagged sunlit back wood splinters (no dark top ring!)
        "...bbWWWbbbWWWWWWWcc....",  # y=4  2-3px thick rotted top wood wall
        "..bWWWWWWWWWWWWWWLLLcc..",  # y=5
        ".bWWWsssssssssssssLLLLd.",  # y=6  inner rim edge casting shadow onto inner wall
        "bWWWssiiiiiiiiiiiisLLLd.",  # y=7  3px tall inner back wood wall (soffit/wall thickness!)
        "bWWssiiiiiiIIIIiiiisLLdd",  # y=8  inner wall: shaded left, slightly lit inner-right!
        "bWWsddddBBBBBBBBBBBILLdd",  # y=9  waterline under inner wall overhang!
        "bWWsdDBBBBBBBBBBBSSILLdd",  # y=10 deep blue water + crisp sky specular reflection
        "bLLsdDBBBBBBBBSSSSBBLLdd",  # y=11 clear blue rainwater mirror
        ".cLLdDBBBBBBBSSBBBBGLdd.",  # y=12 tiny floating green leaf 'G' on right water edge
        ".cLLLddBBBBBBBBBBBBGGd..",  # y=13
        "..cLLLLddddBBBBBBdddd...",  # y=14 front inner lip meeting water
        "...ccLLLLLLLLLLnnLLdd...",  # y=15 front rotted rim with asymmetric weathered notch 'nn'
        ".....ccHHHHHHHH..dd.....",  # y=16 1px bright wood bevel 'H' on front-left rim
    ]
    crown_legend = {
        "b": ("wood", 5),     # sunlit top-left outer bark edge
        "c": ("wood", 4),     # mid outer bark edge
        "d": ("wood", 2),     # shaded outer/inner rim edge
        "W": ("cedar", 5),    # sunlit rotted sapwood rim top
        "L": ("cedar", 4),    # mid rotted wood rim top
        "H": ("cedar", 6),    # crisp 1px front rim wood bevel highlight
        "n": ("wood", 3),     # weathered dip on front-right rim
        "s": ("darkwood", 2), # deep overhang shadow inside hollow back wall
        "i": ("wood", 2),     # inner back wood wall (shaded)
        "I": ("wood", 4),     # inner right wood wall catching 45-deg top-left light!
        "D": ("glass", 2),    # deep shaded rainwater under left inner wall
        "B": ("blue", 4),     # clear sky-reflecting rainwater blue (#4470b0)
        "S": ("glass", 6),    # bright sky mirror glint (#c4e0e4)
        "G": ("foliage", 5),  # tiny 2x2 floating forest leaf on pool
    }
    paint_rows(mc, 4, 3, crown_rows, crown_legend)

    # Crisp diagonal rainwater mirror mid-highlights (2-4px clusters, glass[5] & blue[5])
    mc.R(12, 10, 5, 3, "blue", 5)
    mc.R(15, 11, 4, 2, "glass", 5)
    mc.R(11, 13, 6, 1, "blue", 3)
    # Rotted breach groove on front-right exterior bark (x=20..21, y=17..19)
    mc.R(20, 17, 2, 3, "darkwood", 2)

    # 4. Lush moss cushion on top-left rim & root + 2 chunky 3/4 bracket mushrooms on right bark
    paint_tuft(mc, 4, 12, "moss", bright=True)
    paint_tuft(mc, 4, 20, "foliage", bright=True)
    # Bracket shelf fungi on shaded right trunk (3-4px wide 3/4 caps!)
    mc.R(25, 17, 4, 1, "cream", 5)   # upper shelf fungus top plane
    mc.R(25, 18, 4, 1, "orange", 4)  # shelf rim
    mc.R(26, 19, 3, 1, "brick", 2)   # underside gill shadow
    mc.R(23, 20, 4, 1, "cream", 5)   # lower staggered shelf fungus
    mc.R(23, 21, 4, 1, "orange", 3)

    return mc


def make_stump_axe_wood(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-stump-axe-wood (16x16): Compact 3/4 mossy oak stump (woodcutter's old stump)."""
    mc = MaterialCanvas(16, 16, ramps)

    # 1. Grounded 2px opaque foot shadow (y=13..14)
    mc.R(3, 13, 11, 2, "ink", 0)
    mc.R(5, 14, 8, 1, "ink", 1)

    # 2. Compact 16x16 mossy oak stump with 40% visible 3/4 cut wood top plane & old axe chop notch
    rows = [
        "....bbbbbb......",  # y=2  sunlit top-left bark rim (zero dark outline!)
        "..bbWWWWWWcc....",  # y=3  warm cut oak top plane
        ".bWWWWMMLLLLc...",  # y=4  heartwood center 'M'
        ".bWWWMMMMLLnn...",  # y=5  'nn' = old woodcutter axe V-notch cut on right rim!
        "..cLLLLLLLLnd...",  # y=6
        "...cBBBBBBdd....",  # y=7  1px bright front bevel 'B'
        "..bWWssssLLdd...",  # y=8  1px under-lip bark shadow + left lit bark
        "..MMMWllLLddd...",  # y=9  mossy cushion 'M' on left + vertical oak bark plates
        ".mMMMMllLLdddd..",  # y=10
        ".mmMMWllLLddDD..",  # y=11 flaring 3 root toes
        ".RRmmWllLddDDD..",  # y=12
        "..RR..ll..DDD...",  # y=13 root tips touching ground
    ]
    legend = {
        "b": ("wood", 5),     # sunlit top-left bark rim
        "c": ("wood", 4),     # mid bark rim
        "d": ("wood", 2),     # shaded right bark plate
        "D": ("darkwood", 2), # deep shaded right root toe
        "s": ("wood", 1),     # 1px under-lip overhang crease
        "W": ("cedar", 6),    # sunlit sapwood top / sunlit bark highlight
        "L": ("cedar", 5),    # warm mid sapwood top / mid-left bark
        "l": ("wood", 3),     # center oak bark plate
        "n": ("cedar", 3),    # carved woodcutter axe wedge notch
        "B": ("cream", 5),    # crisp 1px front top-plane bevel
        "M": ("foliage", 5),  # sunlit lush moss tuft
        "m": ("foliage", 3),  # shaded moss base
        "R": ("wood", 4),     # sunlit front-left root toe
    }
    paint_rows(mc, 0, 2, rows, legend)

    # Distinguish heartwood center on y=4..5 with warm cedar[4] so top plane reads pure wood
    mc.R(6, 4, 2, 1, "cedar", 4)
    mc.R(5, 5, 4, 1, "cedar", 4)
    # Fix sunlit left bark strip on y=8,11,12 to wood[5]
    mc.R(3, 8, 2, 1, "wood", 5)
    mc.P(5, 11, "wood", 4)
    mc.P(5, 12, "wood", 4)

    return mc


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    builders = {
        "wf-w03-stump-korok-leaf": make_stump_korok_leaf,
        "wf-w03-log-birch-fallen": make_log_birch_fallen,
        "wf-w03-stump-hollow-pool": make_stump_hollow_pool,
        "wf-w03-stump-axe-wood": make_stump_axe_wood,
    }

    for sprite_id, fn in builders.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        mc = fn(ramps)
        mc.save(out_path)
        print(f"Generated {out_path.name} ({mc.w}x{mc.h})")


if __name__ == "__main__":
    main()
