"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b10 (1 sprite)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Draw a chunky 2-6px stepped pixel pad with corner notches (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if (notch & 1) and dx == 0 and dy == 0:
                    continue
                if (notch & 2) and dx == w - 1 and dy == 0:
                    continue
                if (notch & 4) and dx == 0 and dy == h - 1:
                    continue
                if (notch & 8) and dx == w - 1 and dy == h - 1:
                    continue
            c.P(x + dx, y + dy, mat, t)


def oak_lobe(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    mat: str = "foliage",
    bright_crown: bool = True,
    deep_base: bool = True,
    variant: int = 0,
) -> None:
    """Sculpt one 3D broadleaf canopy lobe from stepped 2-5px keyaki leaf tufts.

    Lit from 45-deg top-left with strict selective outlining:
      - Open sunlit top-left edges (tones 4..5, zero dark outline ring)
      - Stepped mid-tone leaf clusters (tones 2..3) with serrated leaf-tip silhouette
      - Darkest shades (0..1) strictly on scalloped bottom-right overhangs & crevices
    """
    if deep_base:
        pad(c, x + w // 4, y + h - 3, max(3, w - w // 4 - 2), 3, mat, 0, notch=15)
        pad(c, x + w - 4, y + h // 3 + 1, 4, max(3, h - h // 3 - 2), mat, 0, notch=11)
    pad(c, x + 2, y + h - 4, max(4, w - 4), 3, mat, 1, notch=15)
    pad(c, x + w - 5, y + 2, 4, max(3, h - 4), mat, 1, notch=11)

    # Cool lower-left & mid-right leaf tufts (tone 2)
    pad(c, x + 1, y + h // 2, max(4, w - 3), max(3, h // 2 - 1), mat, 2, notch=15)
    pad(c, x + w // 2, y + 1, max(3, w // 2 - 1), max(3, h - 3), mat, 2, notch=11)

    # Mid-green leaf tuft blocks + serrated leaf-tip projections (tone 3)
    pad(c, x + 1, y + 1, max(4, w - 3), max(3, h - 4), mat, 3, notch=15)
    pad(c, x, y + 2 + (variant % 2), 3, max(2, h // 2 - 1), mat, 3, notch=5)
    pad(c, x + 3, y + h - 2, max(3, w // 3), 2, mat, 1, notch=12)  # scalloped lower leaf tuft
    pad(c, x + w - 3, y + 2, 2, max(2, h // 3), mat, 2, notch=2)
    if w >= 10:
        pad(c, x + w // 2 + 1, y + h // 2, 3, 2, mat, 1, notch=0)
        pad(c, x + w // 3, y + h // 2 + 1, 3, 2, mat, 2, notch=0)

    # Sunlit 45-deg top-left olive tufts (tone 4, open top-left silhouette)
    tw = max(3, (w * 3) // 5)
    th = max(2, (h * 3) // 5)
    pad(c, x + 1, y, tw, max(2, th - 1), mat, 4, notch=3)
    pad(c, x, y + 1, max(3, tw - 1), max(2, th - 1), mat, 4, notch=5)
    if w >= 9:
        pad(c, x + tw, y + 2 + (variant % 2), max(2, w - tw - 3), 2, mat, 4, notch=0)

    # Bright chartreuse crown tuft tips (tone 5, contiguous 2-5px clusters)
    if bright_crown:
        cw = max(2, min(5, w // 3 + 1))
        pad(c, x + 2, y, cw, 2, mat, 5, notch=1)
        if w >= 9 and h >= 7:
            pad(c, x + 1, y + 2, max(2, cw - 1), 2, mat, 5, notch=0)
        if w >= 12:
            pad(c, x + 2 + cw + 1, y + 1, 3, 2, mat, 5, notch=0)


def bark_stem(
    c: MaterialCanvas,
    pts: list[tuple[int, int, int]],
    *,
    lit_left: bool = True,
) -> None:
    """Draw a chunky >=3px 3/4 trunk, bough, or gnarled root from `(x_left, y, width)` slices."""
    for idx, (x, y, w) in enumerate(pts):
        for dx in range(w):
            if dx == 0:
                t = 3 if (lit_left and idx % 4 != 3) else 2
            elif dx == w - 1:
                t = 0
            elif dx == 1 and w >= 4:
                t = 2 if (idx % 3 != 0) else 3
            else:
                t = 1 if (dx >= w // 2) else 2
            c.P(x + dx, y, "bark", t)


def slate_ledge(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    seed: int = 0,
    bright_top: bool = True,
) -> None:
    """Sculpt a stepped 3/4 slate rock block with 35-45% top plane, front bevel, & vertical strata."""
    base_top = 4 if bright_top else 3
    for dy in range(top_h):
        inset_l = 3 if dy == 0 else (1 if dy == 1 else 0)
        inset_r = 3 if dy == 0 else (2 if dy == 1 else (1 if dy == top_h - 1 else 0))
        for dx in range(inset_l, max(inset_l + 2, w - inset_r)):
            _, t = tex_cluster(x + dx, y + dy, "stone", base_top, s=seed + 5, scale=4, amt=0.28)
            if dx >= (w * 2) // 3:
                t = min(t, 3)
            c.P(x + dx, y + dy, "stone", max(2, min(4, t)))
    # Crisp sunlit front-top bevel lip before vertical cliff drop
    pad(c, x + 1, y + top_h - 1, max(3, (w * 3) // 5), 1, "stone", 4, notch=0)
    pad(c, x + (w * 3) // 5, y + top_h - 1, max(2, w - (w * 3) // 5 - 1), 1, "stone", 3, notch=0)

    # Shaded vertical front/right cliff facets (tones 0..2 with stepped rock base)
    for dy in range(front_h):
        py = y + top_h + dy
        inset_l = 2 if dy == front_h - 1 else (1 if dy == front_h - 2 else 0)
        inset_r = 2 if dy == front_h - 1 else (1 if dy == front_h - 2 else 0)
        for dx in range(inset_l, max(inset_l + 2, w - inset_r)):
            if dy == 0:
                t = 1 if dx < w // 2 else 0
            elif dy >= front_h - 2:
                t = 0 if dx >= w // 3 else 1
            elif dx >= (w * 3) // 4:
                t = 0 if dx >= w - 2 else 1
            elif dx <= 2:
                t = 3 if dy < front_h // 2 else 2
            else:
                _, ct = tex_cluster(x + dx, py, "stone", 2, s=seed + 19, scale=3, amt=0.30)
                t = max(1, min(2, ct))
            c.P(x + dx, py, "stone", t)

    # Vertical slate cleavage crack (2px stepped seam)
    cx = x + w // 2 + (1 if seed % 2 else -1)
    if w >= 12 and front_h >= 5:
        c.VL(cx, y + top_h, front_h - 1, "stone", 0)
        c.VL(cx + 1, y + top_h + 1, max(2, front_h - 3), "stone", 1)
        c.VL(cx - 1, y + top_h + 1, max(2, front_h - 3), "stone", 3)


def moss_cushion(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, bright: bool = True) -> None:
    """Drape a chunky 3/4 moss pad over a slate ledge edge (draping lip + sunlit top tufts)."""
    pad(c, x + 1, y + h - 2, max(3, w - 2), 2, "moss", 0, notch=12)
    pad(c, x, y + 1, w, max(2, h - 2), "moss", 2, notch=15)
    pad(c, x + 1, y, max(3, w - 2), max(2, h - 2), "moss", 3, notch=3)
    pad(c, x + 1, y, max(2, (w * 3) // 5), max(2, h // 2), "moss", 4, notch=1)
    if bright and w >= 6:
        pad(c, x + 2, y, max(2, w // 3), 2, "moss", 5, notch=0)


def draw_grove_boulder_copse() -> None:
    """bd-eco-grove-boulder-copse (80x64, 5x4): Three 3/4 woodland trees around & atop a stepped mossy slate outcrop."""
    c = MaterialCanvas(80, 64, RAMPS)

    # ── 1. STEPPED MOSSY SLATE OUTCROP (bold 3/4 rock tiers, ~40% lit top planes + cleaved cliff faces) ──
    # Upper-center master slate table (Tree 1 perches directly atop this plateau)
    slate_ledge(c, 26, 35, 27, top_h=5, front_h=9, seed=3, bright_top=True)
    # Mid-left stepped slate boulder (Tree 2 curves around its left flank)
    slate_ledge(c, 16, 42, 16, top_h=5, front_h=9, seed=7, bright_top=True)
    # Mid-right stepped slate shoulder (bridging toward Tree 3)
    slate_ledge(c, 47, 41, 15, top_h=5, front_h=9, seed=11, bright_top=False)
    # Chunky lower-front slate ledges (substantial 6-7px cliff faces grounding the outcrop)
    slate_ledge(c, 33, 46, 17, top_h=5, front_h=8, seed=17, bright_top=True)
    slate_ledge(c, 20, 48, 13, top_h=4, front_h=7, seed=29, bright_top=True)
    slate_ledge(c, 48, 48, 13, top_h=4, front_h=7, seed=23, bright_top=False)

    # Deep sheltered rock cleft between left & central lower slate blocks
    pad(c, 31, 45, 4, 11, "stone", 0, notch=0)
    c.VL(35, 47, 8, "stone", 1)

    # Lush moss cushions draping naturally across stepped slate rims
    moss_cushion(c, 27, 34, 10, 4, bright=True)
    moss_cushion(c, 45, 35, 8, 4, bright=False)
    moss_cushion(c, 17, 41, 8, 4, bright=True)
    moss_cushion(c, 49, 40, 9, 4, bright=False)
    moss_cushion(c, 38, 45, 9, 4, bright=True)
    moss_cushion(c, 22, 53, 7, 4, bright=True)

    # ── 2. TREE 1 (TALL CENTRAL ELDER OAK ATOP THE UPPER SLATE PLATEAU + CASCADING ROOTS) ──
    t1_trunk = [
        (38, 22, 6), (38, 23, 6), (37, 24, 7), (37, 25, 7), (37, 26, 7),
        (37, 27, 7), (36, 28, 8), (36, 29, 8), (36, 30, 8), (36, 31, 9),
        (35, 32, 10), (35, 33, 11), (34, 34, 13), (33, 35, 15),
    ]
    bark_stem(c, t1_trunk)
    # Visible spreading elder Y-fork boughs reaching up-left and up-right into Tree 1's canopy
    bark_stem(c, [(31, 19, 4), (32, 20, 4), (33, 21, 4), (34, 22, 4), (35, 23, 4), (36, 24, 4)])
    bark_stem(c, [(46, 20, 4), (45, 21, 4), (44, 22, 4), (43, 23, 4), (42, 24, 4), (42, 25, 4)], lit_left=False)
    pad(c, 36, 23, 8, 2, "bark", 0, notch=0)

    # Three chunky 3-4px gnarled roots gripping over the stepped slate ledges
    # Root 1A: Gripping down-left over upper table & lower-left boulder face to y=55
    bark_stem(
        c,
        [
            (33, 35, 4), (32, 36, 4), (31, 37, 4), (30, 38, 4), (29, 39, 4),
            (29, 40, 4), (28, 41, 4), (28, 42, 4), (28, 43, 4), (27, 44, 4),
            (27, 45, 4), (27, 46, 3), (26, 47, 3), (26, 48, 4), (26, 49, 4),
            (26, 50, 3), (25, 51, 3), (25, 52, 3), (25, 53, 3), (24, 54, 4),
        ],
    )
    # Root 1B: Central anchor root plunging down the central slate cliff to forest floor (y=57)
    bark_stem(
        c,
        [
            (38, 35, 4), (38, 36, 4), (39, 37, 4), (39, 38, 4), (39, 39, 4),
            (38, 40, 4), (38, 41, 4), (37, 42, 4), (37, 43, 4), (37, 44, 4),
            (37, 45, 4), (38, 46, 4), (38, 47, 4), (39, 48, 4), (39, 49, 4),
            (39, 50, 3), (38, 51, 3), (38, 52, 4), (38, 53, 4), (37, 54, 4),
            (37, 55, 4), (36, 56, 5),
        ],
    )
    # Root 1C: Right root hugging down across the mid-right & lower-right slate steps
    bark_stem(
        c,
        [
            (44, 35, 4), (45, 36, 4), (46, 37, 4), (47, 38, 4), (47, 39, 4),
            (48, 40, 4), (48, 41, 4), (49, 42, 3), (49, 43, 3), (50, 44, 3),
            (50, 45, 3), (51, 46, 3), (51, 47, 3), (51, 48, 4), (52, 49, 3),
            (52, 50, 3), (52, 51, 3),
        ],
    )

    # Warm honey mushroom pair tucked inside the dark rock cleft (x=31..36, y=51..56)
    pad(c, 31, 52, 5, 2, "fungi", 2, notch=3)
    c.HL(32, 52, 2, "fungi", 3)
    c.P(35, 53, "fungi", 1)
    c.R(32, 54, 2, 2, "fungi", 3)
    c.R(35, 54, 3, 2, "fungi", 1)
    c.P(35, 54, "fungi", 2)
    c.P(36, 56, "fungi", 3)

    # ── 3. TREE 2 (MEDIUM LEFT OAK LEANING OUTWARD AROUND THE LEFT OUTCROP FLANK) ──
    # Natural S-curved woodland trunk curving from x=14..18 at crown down to x=11..20 root flare
    t2_trunk = [
        (13, 31, 4), (13, 32, 5), (14, 33, 5), (14, 34, 5), (15, 35, 5),
        (15, 36, 5), (15, 37, 5), (16, 38, 5), (16, 39, 5), (16, 40, 5),
        (16, 41, 5), (15, 42, 5), (15, 43, 5), (15, 44, 5), (14, 45, 6),
        (14, 46, 6), (14, 47, 6), (13, 48, 6), (13, 49, 6), (13, 50, 6),
        (13, 51, 6), (12, 52, 6), (12, 53, 7), (11, 54, 7), (10, 55, 8),
        (9, 56, 9), (8, 57, 10),
    ]
    bark_stem(c, t2_trunk)
    # Visible forked branches spreading into Tree 2's lower scalloped canopy
    bark_stem(c, [(8, 28, 3), (9, 29, 3), (10, 30, 4), (11, 31, 4), (12, 32, 4)])
    bark_stem(c, [(20, 29, 3), (19, 30, 3), (18, 31, 3), (17, 32, 3)], lit_left=False)
    # Gnarled lateral root gripping onto and down the left face of the lower-left slate block
    bark_stem(
        c,
        [
            (18, 48, 3), (19, 49, 3), (20, 50, 3), (20, 51, 3),
            (20, 52, 3), (20, 53, 3), (19, 54, 3), (19, 55, 3),
        ],
    )
    pad(c, 7, 57, 4, 2, "bark", 3, notch=1)
    c.VL(14, 55, 3, "bark", 0)
    pad(c, 13, 32, 5, 2, "bark", 0, notch=0)
    moss_cushion(c, 13, 55, 7, 4, bright=True)

    # ── 4. TREE 3 (FRONT-RIGHT YOUNG OAK GROWING AROUND THE RIGHT OUTCROP POCKET) ──
    # Staggered forward/lower on the right (x=59..66, y=40..59) with organic lean & rock-hugging root
    t3_trunk = [
        (61, 40, 4), (61, 41, 4), (61, 42, 4), (60, 43, 5), (60, 44, 5),
        (60, 45, 5), (60, 46, 5), (60, 47, 5), (60, 48, 5), (60, 49, 5),
        (60, 50, 5), (59, 51, 6), (59, 52, 6), (59, 53, 6), (59, 54, 6),
        (59, 55, 7), (58, 56, 8), (58, 57, 9), (57, 58, 11),
    ]
    bark_stem(c, t3_trunk)
    # Visible fork branches reaching into Tree 3's crown
    bark_stem(c, [(57, 38, 3), (58, 39, 3), (59, 40, 3), (60, 41, 3)])
    bark_stem(c, [(66, 39, 3), (65, 40, 3), (64, 41, 3)], lit_left=False)
    # Left anchor root wrapping over the lower-right slate block lip and down its front cliff
    bark_stem(
        c,
        [
            (58, 50, 3), (56, 50, 3), (55, 51, 3), (55, 52, 3),
            (55, 53, 3), (54, 54, 3), (54, 55, 4),
        ],
    )
    pad(c, 65, 57, 4, 2, "bark", 1, notch=2)
    pad(c, 66, 58, 4, 2, "bark", 0, notch=0)
    c.VL(62, 56, 3, "bark", 0)
    pad(c, 60, 41, 5, 2, "bark", 0, notch=0)

    # Lush foreground mossy shrub/fern hummock anchoring the front-center rock base (x=41..52, y=52..58)
    oak_lobe(c, 41, 52, 11, 7, mat="moss", bright_crown=True, deep_base=True, variant=1)

    # ── 5. MULTI-LOBED 3/4 CANOPIES (SCALLOPED BOTTOMS, ZERO FLAT RULER LINES, BACK-TO-FRONT) ──

    # [A] TREE 1 ELDER CROWN (8 overlapping 3D lobes with organically scalloped lower boughs)
    oak_lobe(c, 46, 11, 15, 14, bright_crown=False, deep_base=True, variant=1)
    oak_lobe(c, 25, 10, 14, 14, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 34, 14, 15, 11, bright_crown=False, deep_base=True, variant=2)
    oak_lobe(c, 42, 6, 15, 12, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 28, 5, 15, 12, bright_crown=True, deep_base=False, variant=1)
    oak_lobe(c, 34, 2, 15, 11, bright_crown=True, deep_base=False, variant=2)
    oak_lobe(c, 35, 10, 14, 12, bright_crown=True, deep_base=True, variant=0)
    #Peek-through elder bough pocket inside Tree 1 crown
    pad(c, 41, 13, 4, 3, "foliage", 0, notch=0)
    c.R(42, 14, 2, 2, "bark", 2)
    c.P(43, 14, "bark", 0)

    # Deep inter-tree cast shadow pockets on Tree 1 where Trees 2 & 3 sit in front
    pad(c, 25, 16, 8, 9, "foliage", 0, notch=15)
    pad(c, 49, 19, 10, 7, "foliage", 0, notch=15)

    # [B] TREE 2 LEFT WOODLAND CROWN (5 overlapping stepped lobes with staggered lower bough heights)
    oak_lobe(c, 17, 18, 14, 14, bright_crown=False, deep_base=True, variant=1)
    oak_lobe(c, 3, 20, 13, 13, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 14, 14, 14, 11, bright_crown=True, deep_base=True, variant=2)
    oak_lobe(c, 6, 13, 14, 11, bright_crown=True, deep_base=False, variant=1)
    oak_lobe(c, 9, 19, 13, 12, bright_crown=True, deep_base=True, variant=0)
    # Peek-through bark fork inside Tree 2 crown
    pad(c, 15, 22, 4, 3, "foliage", 0, notch=0)
    c.R(16, 23, 2, 2, "bark", 2)
    c.P(17, 23, "bark", 0)

    # [C] TREE 3 FRONT-RIGHT YOUNG CROWN (5 overlapping stepped lobes, solid core + scalloped skirt)
    oak_lobe(c, 56, 29, 13, 12, bright_crown=False, deep_base=True, variant=0)
    oak_lobe(c, 64, 29, 13, 13, bright_crown=False, deep_base=True, variant=1)
    oak_lobe(c, 50, 27, 14, 13, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 60, 24, 14, 12, bright_crown=True, deep_base=True, variant=2)
    oak_lobe(c, 53, 22, 14, 11, bright_crown=True, deep_base=False, variant=1)
    # Peek-through twig pocket inside Tree 3 crown
    pad(c, 62, 32, 3, 3, "foliage", 0, notch=0)
    c.R(62, 33, 2, 2, "bark", 2)

    # ── 6. GROUNDED 2px OPAQUE CONTACT SHADOWS (staggered along organic outcrop & root bases) ──
    c.foot_shadow(7, 58, 15, h=2, mat="foliage", t=0)
    c.foot_shadow(20, 55, 39, h=2, mat="stone", t=0)
    c.foot_shadow(35, 57, 17, h=2, mat="foliage", t=0)
    c.foot_shadow(56, 59, 15, h=2, mat="foliage", t=0)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    c.save(OUT_DIR / "bd-eco-grove-boulder-copse.png")


def main() -> None:
    draw_grove_boulder_copse()


if __name__ == "__main__":
    main()
