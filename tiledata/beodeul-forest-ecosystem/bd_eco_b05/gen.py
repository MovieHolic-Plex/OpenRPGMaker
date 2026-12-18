"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b05 (3 sprites)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402,F401

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Draw a chunky 2-6px stepped pixel tuft pad with optional corner notches (zero radial rings)."""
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
    """Sculpt one 3D clay broadleaf lobe from overlapping stepped 2-5px keyaki leaf tufts.

    Lit from 45-deg top-left with strict selective outlining:
      - Open sunlit top-left edges (tones 4..5, zero dark outline ring)
      - Stepped mid-tone leaf clusters (tones 2..3)
      - Darkest shades (0..1) reserved strictly for bottom-right overhangs & deep crevices
    """
    if deep_base:
        pad(c, x + w // 4, y + h - 3, max(3, w - w // 4 - 1), 3, mat, 0, notch=12)
        pad(c, x + w - 4, y + h // 3, 4, max(3, h - h // 3 - 1), mat, 0, notch=10)
    pad(c, x + 2, y + h - 4, max(4, w - 4), 3, mat, 1, notch=12)
    pad(c, x + w - 5, y + 2, 4, max(3, h - 4), mat, 1, notch=10)

    pad(c, x + 1, y + h // 2, max(4, w - 3), max(3, h // 2 - 1), mat, 2, notch=15)
    pad(c, x + w // 2, y + 1, max(3, w // 2 - 1), max(3, h - 3), mat, 2, notch=11)

    pad(c, x + 1, y + 1, max(4, w - 3), max(3, h - 4), mat, 3, notch=15)
    pad(c, x, y + 2 + (variant % 2), 3, max(2, h // 2 - 1), mat, 3, notch=5)
    pad(c, x + w - 3, y + 2, 2, max(2, h // 3), mat, 2, notch=2)
    # Scalloped 3-4px lower leaf-tuft step to break horizontal bottom edges organically
    pad(c, x + 3 + (variant % 3), y + h - 2, max(3, w // 3), 3, mat, 1 if deep_base else 2, notch=12)
    if deep_base:
        c.HL(x + 4 + (variant % 3), y + h, max(2, w // 3 - 2), mat, 0)
    if w >= 10:
        pad(c, x + w // 2 + 1, y + h // 2 - 1, 4, 2, mat, 2, notch=0)
        pad(c, x + w // 2 + 2, y + h // 2 + 1, 3, 2, mat, 1, notch=0)
        pad(c, x + 3, y + h // 2, 4, 2, mat, 4, notch=1)

    tw = max(3, (w * 3) // 5)
    th = max(2, (h * 3) // 5)
    pad(c, x + 1, y, tw, max(2, th - 1), mat, 4, notch=3)
    pad(c, x, y + 2, max(3, tw - 1), max(2, th - 2), mat, 4, notch=5)
    if w >= 11:
        pad(c, x + tw - 1, y - 1 + (variant % 2), 4, 2, mat, 4, notch=3)
        pad(c, x + tw, y + 2 + (variant % 2), max(2, w - tw - 3), 2, mat, 4, notch=0)

    if bright_crown:
        cw = max(2, min(5, w // 3 + 1))
        pad(c, x + 2, y, cw, 2, mat, 5, notch=1)
        if w >= 9 and h >= 7:
            pad(c, x + 1, y + 2, max(2, cw - 1), 2, mat, 5, notch=0)
        if w >= 12:
            pad(c, x + 2 + cw + 1, y + 1, 3, 2, mat, 5, notch=0)


def bark_stem(c: MaterialCanvas, pts: list[tuple[int, int, int]], *, lit_left: bool = True) -> None:
    """Draw a chunky >=3px 3/4 trunk/branch from `(x_left, y, width)` slices with bark furrow shading."""
    for idx, (x, y, w) in enumerate(pts):
        for dx in range(w):
            if dx == 0:
                t = 3 if (lit_left and idx % 4 != 3) else 2
            elif dx == w - 1:
                t = 0
            elif dx == 1 and w >= 5:
                t = 3 if (lit_left and idx % 3 == 0) else 2
            elif dx == w - 2 and w >= 6:
                t = 1 if (idx % 3 != 1) else 0
            else:
                t = 1 if (dx >= w // 2 + (idx % 2)) else 2
            c.P(x + dx, y, "bark", t)


def bark_bough_h(c: MaterialCanvas, cols: list[tuple[int, int, int]]) -> None:
    """Draw a chunky >=3px horizontal/diagonal bough from `(x, y_top, height)` columns (top lit, bottom shaded)."""
    for idx, (x, y, h) in enumerate(cols):
        for dy in range(h):
            if dy == 0:
                t = 3 if (idx % 4 != 3) else 2
            elif dy == h - 1:
                t = 0
            elif dy == 1 and h >= 4:
                t = 2
            else:
                t = 1
            c.P(x, y + dy, "bark", t)


def blossom_panicle(c: MaterialCanvas, x: int, y: int, *, variant: int = 0) -> None:
    """Sculpt a chunky 3/4 cream-and-lavender forest blossom bouquet (5x4..7x5, zero 1px confetti)."""
    if variant == 0:
        # Lush crown panicle: teal calyx cup + violet/periwinkle lower bells + bright cream upper corollas
        pad(c, x + 2, y + 3, 5, 2, "bloom", 0, notch=8)
        pad(c, x + 3, y + 2, 4, 2, "bloom", 1, notch=2)
        pad(c, x + 1, y + 1, 5, 3, "bloom", 2, notch=10)
        pad(c, x, y, 4, 2, "bloom", 3, notch=1)
        c.R(x + 3, y + 1, 2, 2, "bloom", 3)
        c.R(x + 2, y + 2, 2, 1, "fungi", 2)  # warm golden nectar throat
    elif variant == 1:
        # Compact side bouquet: cream upper-left petals stepping into lavender-violet bells
        pad(c, x + 1, y + 3, 4, 2, "bloom", 0, notch=12)
        pad(c, x + 2, y + 1, 4, 3, "bloom", 1, notch=10)
        pad(c, x + 1, y + 1, 3, 2, "bloom", 2, notch=0)
        pad(c, x, y, 3, 2, "bloom", 3, notch=1)
        c.R(x + 2, y + 2, 2, 1, "fungi", 2)
    else:
        # Wide double-floret panicle on mid-front bough
        pad(c, x + 1, y + 3, 6, 2, "bloom", 0, notch=12)
        pad(c, x + 3, y + 2, 4, 2, "bloom", 1, notch=8)
        pad(c, x + 1, y + 1, 5, 2, "bloom", 2, notch=0)
        c.R(x, y + 1, 3, 2, "bloom", 3)
        c.R(x + 4, y, 3, 2, "bloom", 3)
        c.R(x + 2, y + 2, 2, 1, "fungi", 2)


def rowan_corymb(c: MaterialCanvas, x: int, y: int, *, large: bool = True) -> None:
    """Sculpt a chunky drooping 3/4 crimson rowan berry cluster (5x4..7x5, zero 1px dots)."""
    c.R(x + 2, y - 1, 2, 1, "foliage", 4)
    if large:
        pad(c, x + 1, y + 2, 6, 3, "foliage", 0, notch=12)
        pad(c, x, y, 7, 4, "fungi", 0, notch=15)
        c.R(x + 2, y + 3, 2, 2, "fungi", 0)
        c.R(x + 5, y + 2, 2, 2, "fungi", 0)
        c.R(x + 1, y, 3, 2, "fungi", 1)
        c.R(x + 1, y, 2, 1, "fungi", 2)
    else:
        pad(c, x + 1, y + 2, 5, 2, "foliage", 0, notch=8)
        pad(c, x, y, 5, 3, "fungi", 0, notch=11)
        c.R(x + 2, y + 2, 2, 2, "fungi", 0)
        c.R(x + 1, y, 2, 2, "fungi", 1)
        c.R(x, y, 2, 1, "fungi", 2)


def draw_bloom_canopy() -> None:
    """bd-eco-tree-bloom-canopy (48x48, 3x3): 3/4 woodland crown accented with cream-and-lavender forest blossoms."""
    c = MaterialCanvas(48, 48, RAMPS)

    # 1. Sturdy root-flared woodland trunk + diverging 3/4 left & right boughs (y=25..44)
    trunk_slices = [(20, y, 7) for y in range(27, 38)] + [
        (19, 38, 9),
        (18, 39, 11),
        (17, 40, 13),
        (15, 41, 16),
        (14, 42, 18),
        (13, 43, 20),
    ]
    bark_stem(c, trunk_slices)
    # Sculpted 3/4 buttress root toes & deep root cleft shadows
    pad(c, 13, 41, 5, 3, "bark", 3, notch=1)
    pad(c, 15, 42, 4, 2, "bark", 2, notch=0)
    pad(c, 21, 40, 4, 4, "bark", 2, notch=0)
    c.VL(19, 41, 3, "bark", 0)
    c.VL(25, 40, 4, "bark", 0)
    pad(c, 27, 41, 5, 3, "bark", 1, notch=2)
    pad(c, 29, 42, 4, 2, "bark", 0, notch=2)
    # Left & right supporting boughs reaching up into outer crown lobes
    bark_stem(c, [(14, 26, 4), (15, 27, 4), (16, 28, 4), (17, 29, 4), (18, 30, 4)])
    bark_stem(c, [(28, 27, 4), (27, 28, 4), (26, 29, 4), (25, 30, 4)], lit_left=False)
    # Under-canopy cast shadow collar on upper trunk
    pad(c, 19, 28, 8, 3, "bark", 0, notch=0)
    c.R(20, 30, 3, 2, "bark", 1)

    # Mossy root-collar tufts + fallen 2-3px blossom petal clusters on ground hummock
    pad(c, 10, 42, 4, 2, "moss", 3, notch=1)
    c.R(11, 42, 2, 1, "moss", 4)
    c.R(9, 43, 2, 1, "bloom", 3)
    c.R(11, 43, 2, 1, "bloom", 2)
    pad(c, 32, 42, 4, 2, "moss", 1, notch=2)
    c.R(33, 43, 2, 1, "bloom", 2)

    # 2. Seven overlapping 3D stepped broadleaf lobes (y=3..31, x=3..44)
    oak_lobe(c, 15, 11, 18, 15, bright_crown=False, deep_base=True, variant=1)
    oak_lobe(c, 25, 7, 17, 14, bright_crown=False, deep_base=True, variant=0)
    oak_lobe(c, 28, 16, 17, 14, bright_crown=False, deep_base=True, variant=2)

    # Deep inter-lobe crevices & peek-through bark forks
    pad(c, 23, 15, 7, 7, "foliage", 0, notch=3)
    c.R(26, 18, 2, 3, "bark", 1)
    c.VL(27, 18, 3, "bark", 0)

    oak_lobe(c, 3, 15, 16, 14, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 6, 6, 16, 13, bright_crown=True, deep_base=True, variant=2)
    pad(c, 15, 14, 6, 6, "foliage", 0, notch=3)
    c.R(17, 16, 2, 3, "bark", 2)

    oak_lobe(c, 15, 3, 17, 12, bright_crown=True, deep_base=False, variant=1)
    oak_lobe(c, 15, 16, 16, 13, bright_crown=True, deep_base=True, variant=0)
    # Crisp shaded overhang lips along lower skirt
    pad(c, 6, 27, 11, 2, "foliage", 0, notch=4)
    pad(c, 18, 27, 11, 2, "foliage", 0, notch=12)

    # 3. Six sculpted cream-and-lavender forest blossom panicles staggered in 3/4 depth
    blossom_panicle(c, 18, 5, variant=0)
    blossom_panicle(c, 8, 9, variant=1)
    blossom_panicle(c, 6, 18, variant=2)
    blossom_panicle(c, 19, 19, variant=0)
    blossom_panicle(c, 29, 10, variant=1)
    blossom_panicle(c, 33, 20, variant=1)

    c.foot_shadow(10, 44, 27, h=2, mat="foliage", t=0)
    c.save(OUT_DIR / "bd-eco-tree-bloom-canopy.png")


def draw_berry_rowan() -> None:
    """bd-eco-tree-berry-rowan (48x48, 3x3): 3/4 sculpted green crown dotted with chunky crimson rowan berry clusters."""
    c = MaterialCanvas(48, 48, RAMPS)

    # 1. Mossy forest slate rock tucked beside rowan root base (clear 3/4 top plane: stone 3..4, shaded front: stone 1..0)
    pad(c, 10, 40, 8, 4, "stone", 1, notch=15)
    pad(c, 11, 39, 6, 2, "stone", 3, notch=3)
    c.R(12, 39, 3, 1, "stone", 4)
    c.HL(11, 43, 6, "stone", 0)
    pad(c, 9, 41, 3, 3, "moss", 3, notch=1)
    c.R(10, 41, 2, 1, "moss", 4)

    # 2. Graceful forked 3/4 rowan trunk (staggered back-left & front-right limbs, y=21..43)
    base_slices = [
        (20, 32, 6),
        (20, 33, 6),
        (20, 34, 6),
        (20, 35, 6),
        (20, 36, 6),
        (19, 37, 7),
        (19, 38, 8),
        (18, 39, 9),
        (17, 40, 11),
        (16, 41, 13),
        (15, 42, 15),
        (15, 43, 16),
    ]
    bark_stem(c, base_slices)
    # Taller back-left limb rising into upper crown
    bark_stem(c, [(16, 22, 4), (16, 23, 4), (17, 24, 4), (17, 25, 4), (18, 26, 4), (18, 27, 4), (19, 28, 4), (19, 29, 4), (20, 30, 4), (20, 31, 5)])
    # Staggered front-right limb sweeping out to drooping right berry bough
    bark_stem(c, [(31, 26, 3), (30, 27, 4), (28, 28, 4), (27, 29, 4), (25, 30, 4), (24, 31, 4), (23, 32, 4)])
    # Root toes & fork shadow pocket
    pad(c, 15, 41, 4, 3, "bark", 3, notch=1)
    pad(c, 22, 40, 3, 4, "bark", 2, notch=0)
    c.VL(20, 40, 4, "bark", 0)
    pad(c, 26, 41, 5, 3, "bark", 0, notch=2)
    c.R(22, 29, 3, 3, "bark", 0)
    pad(c, 16, 24, 5, 2, "bark", 0, notch=0)
    pad(c, 29, 27, 4, 2, "bark", 0, notch=0)

    # 3. Seven airy scalloped 3/4 pinnate-tuft rowan lobes with deep woodland pockets (y=2..29, x=3..44)
    oak_lobe(c, 15, 11, 15, 13, bright_crown=False, deep_base=True, variant=2)
    oak_lobe(c, 24, 7, 16, 13, bright_crown=False, deep_base=True, variant=1)
    oak_lobe(c, 29, 16, 16, 13, bright_crown=False, deep_base=True, variant=0)

    # Open branch fork pocket & deep inter-lobe shadow
    pad(c, 21, 16, 7, 7, "foliage", 0, notch=3)
    c.R(22, 19, 2, 4, "bark", 2)
    c.VL(24, 19, 4, "bark", 0)

    oak_lobe(c, 3, 11, 15, 12, bright_crown=True, deep_base=True, variant=1)
    oak_lobe(c, 5, 18, 14, 11, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 11, 2, 16, 12, bright_crown=True, deep_base=False, variant=2)
    oak_lobe(c, 16, 16, 14, 12, bright_crown=True, deep_base=True, variant=1)

    # 4. Six chunky drooping 3/4 crimson rowan berry corymbs (fungi 0..2 over dark leaf-cup shadow)
    rowan_corymb(c, 14, 9, large=False)
    rowan_corymb(c, 6, 21, large=True)
    rowan_corymb(c, 16, 16, large=False)
    rowan_corymb(c, 20, 23, large=True)
    rowan_corymb(c, 29, 13, large=False)
    rowan_corymb(c, 34, 22, large=True)

    c.foot_shadow(10, 44, 24, h=2, mat="foliage", t=0)
    c.save(OUT_DIR / "bd-eco-tree-berry-rowan.png")


def draw_nest_bough() -> None:
    """bd-eco-tree-nest-bough (48x64, 3x4): 3/4 broadleaf tree with cozy twig nest & pale eggs in open lower fork."""
    c = MaterialCanvas(48, 64, RAMPS)

    # 1. Sturdy left-of-center ancient oak trunk + wide 3/4 buttress root flare (x=8..27, y=29..59)
    trunk_slices = [(14, y, 8) for y in range(29, 50)] + [
        (13, 50, 9),
        (13, 51, 10),
        (12, 52, 11),
        (12, 53, 12),
        (11, 54, 14),
        (10, 55, 16),
        (9, 56, 18),
        (8, 57, 19),
        (8, 58, 20),
        (8, 59, 20),
    ]
    bark_stem(c, trunk_slices)
    # Sculpted 3/4 root ridges, bark furrows & mossy root pockets
    pad(c, 8, 56, 5, 4, "bark", 3, notch=1)
    pad(c, 10, 57, 4, 3, "bark", 2, notch=0)
    pad(c, 16, 53, 4, 7, "bark", 2, notch=0)
    c.VL(14, 53, 7, "bark", 0)
    c.VL(20, 52, 8, "bark", 0)
    c.VL(17, 36, 12, "bark", 1)
    c.VL(19, 38, 10, "bark", 0)
    pad(c, 22, 56, 6, 4, "bark", 1, notch=2)
    pad(c, 24, 57, 4, 3, "bark", 0, notch=2)
    pad(c, 6, 57, 4, 3, "moss", 3, notch=1)
    c.R(7, 57, 2, 2, "moss", 4)
    pad(c, 25, 58, 4, 2, "moss", 2, notch=2)

    # Left counterbalancing branch (3-4px thick) into lower-left bough
    bark_stem(c, [(10, 29, 4), (11, 30, 4), (12, 31, 4), (13, 32, 4), (13, 33, 4)])
    # Cast shadow collar under main crown
    pad(c, 14, 30, 8, 4, "bark", 0, notch=0)
    c.R(15, 33, 3, 2, "bark", 1)

    # 2. Open Lower-Right Branch Fork (staggered 3/4 Y-depth cradling the nest in clear air!)
    # Main horizontal collar sweeping out from trunk (x=20..28, y=38..43, 4-5px thick)
    bark_bough_h(
        c,
        [
            (20, 39, 5),
            (21, 39, 5),
            (22, 38, 5),
            (23, 38, 5),
            (24, 38, 4),
            (25, 38, 4),
            (26, 37, 4),
            (27, 37, 4),
        ],
    )
    # Back fork limb rising behind the nest toward far-right terminal leaf tuft (y=32..37)
    bark_bough_h(
        c,
        [
            (28, 36, 3),
            (29, 35, 3),
            (30, 35, 3),
            (31, 34, 3),
            (32, 34, 3),
            (33, 33, 3),
            (34, 33, 3),
            (35, 33, 3),
            (36, 32, 3),
            (37, 32, 3),
            (38, 31, 3),
            (39, 31, 3),
            (40, 30, 3),
        ],
    )
    # Small far-right terminal leaf tuft at tip of back fork limb (x=38..46, y=24..34)
    oak_lobe(c, 38, 24, 9, 10, bright_crown=True, deep_base=True, variant=1)

    # 3. Cozy 3/4 Woven Twig Nest + 3 Pale Eggs nestled inside the open branch fork (x=25..39, y=30..40)
    # Outer woven twig bowl base & protruding woven twig ends (13x8 elliptical 3/4 bowl)
    pad(c, 26, 33, 13, 6, "bark", 1, notch=15)
    pad(c, 27, 37, 11, 3, "bark", 0, notch=12)
    # Interlocking 2-4px woven twig courses (warm oak twigs + golden dry grass strands)
    c.HL(25, 35, 3, "bark", 2)      # protruding left woven twig tail
    c.HL(37, 35, 3, "bark", 1)      # protruding right woven twig tail
    c.HL(38, 36, 2, "bark", 0)
    c.HL(26, 34, 4, "bark", 3)
    c.HL(27, 36, 4, "fungi", 1)
    c.HL(31, 36, 4, "bark", 2)
    c.HL(29, 37, 4, "bark", 1)
    c.HL(33, 37, 4, "bark", 0)
    # Sunlit 3/4 back-left woven rim (clear elliptical top plane!)
    pad(c, 26, 31, 12, 3, "bark", 2, notch=3)
    c.HL(27, 31, 5, "bark", 3)
    c.HL(32, 31, 4, "fungi", 2)
    c.R(26, 32, 2, 2, "fungi", 2)

    # Recessed dark concave nest cup interior (8x4 hollow so pale eggs pop unmistakably)
    pad(c, 28, 32, 9, 4, "bark", 0, notch=3)
    c.HL(28, 32, 4, "bark", 1)

    # Three plump pale woodland songbird eggs staggered in 3/4 depth inside the dark cup
    # Egg 1 (back-left, 3x3 oval: cream highlight #fff0c0 -> warm pale shell #d9d2be -> celadon base #b4c8b0)
    c.R(29, 31, 2, 2, "bloom", 3)
    c.R(29, 32, 3, 2, "stone", 4)
    c.P(29, 31, "bloom", 3)
    c.P(30, 31, "bloom", 3)
    c.R(30, 33, 2, 1, "stone", 3)
    # Egg 2 (right-back, 3x3 oval)
    c.R(34, 31, 2, 2, "bloom", 3)
    c.R(33, 32, 3, 2, "stone", 4)
    c.P(34, 31, "bloom", 3)
    c.R(34, 33, 2, 1, "stone", 3)
    # Egg 3 (front-center, overlapping 1px lower in cup for 3/4 depth)
    c.R(31, 33, 3, 2, "stone", 4)
    c.R(31, 32, 2, 2, "bloom", 3)
    c.R(32, 34, 2, 1, "stone", 3)

    # Front woven nest lip overlapping lower edge of eggs + front fork prong cradling the bowl!
    c.HL(27, 35, 4, "fungi", 2)
    c.HL(31, 35, 4, "bark", 3)
    c.HL(35, 35, 3, "bark", 2)
    c.HL(28, 36, 4, "bark", 2)
    c.HL(32, 36, 4, "fungi", 1)
    # Front fork branch prong sweeping across lower front of nest cradle (staggered lower at y=38..41)
    bark_bough_h(
        c,
        [
            (27, 38, 3),
            (28, 38, 3),
            (29, 39, 3),
            (30, 39, 3),
            (31, 39, 3),
            (32, 39, 3),
            (33, 39, 3),
            (34, 38, 3),
            (35, 38, 3),
            (36, 38, 3),
            (37, 37, 3),
        ],
    )

    # 4. Eight lush overlapping 3D broadleaf crown lobes framing (never hiding!) the open nest alcove
    oak_lobe(c, 13, 12, 17, 15, bright_crown=False, deep_base=True, variant=1)
    oak_lobe(c, 24, 9, 17, 14, bright_crown=False, deep_base=True, variant=0)
    oak_lobe(c, 28, 13, 16, 12, bright_crown=False, deep_base=True, variant=2)

    # Deep inter-lobe shadow pocket + inner upper bark limb glimpse
    pad(c, 21, 16, 7, 7, "foliage", 0, notch=3)
    c.R(23, 19, 2, 3, "bark", 2)
    c.VL(25, 19, 3, "bark", 0)

    oak_lobe(c, 2, 19, 15, 13, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 4, 9, 16, 13, bright_crown=True, deep_base=True, variant=2)
    oak_lobe(c, 11, 2, 17, 12, bright_crown=True, deep_base=False, variant=1)
    oak_lobe(c, 20, 4, 15, 11, bright_crown=True, deep_base=False, variant=0)
    oak_lobe(c, 12, 18, 15, 13, bright_crown=True, deep_base=True, variant=2)

    # Crisp shaded overhang skirts under main canopy (stopping cleanly above y=25 on right so nest has open headroom!)
    pad(c, 5, 30, 10, 2, "foliage", 0, notch=4)
    pad(c, 14, 29, 11, 2, "foliage", 0, notch=12)

    c.foot_shadow(7, 60, 23, h=2, mat="foliage", t=0)
    c.save(OUT_DIR / "bd-eco-tree-nest-bough.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_bloom_canopy()
    draw_berry_rowan()
    draw_nest_bough()


if __name__ == "__main__":
    main()
