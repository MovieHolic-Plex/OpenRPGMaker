"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b11 (1 sprite)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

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
      - Serrated stepped mid-tone leaf clusters (tones 2..3)
      - Darkest shades (0..1) strictly on bottom-right overhangs & deep inter-lobe crevices
    """
    v = variant % 3
    # 1. Shaded bottom-right overhang & scalloped under-bough cups (tones 0..1)
    if deep_base:
        pad(c, x + 3, y + h - 3, max(4, w - 5), 3, mat, 0, notch=12)
        pad(c, x + w - 4, y + 3, 4, max(3, h - 5), mat, 0, notch=10)
        pad(c, x + w // 2, y + h - 2, max(3, w // 3), 2, mat, 0, notch=0)
    pad(c, x + 2, y + h - 4, max(4, w - 4), 3, mat, 1, notch=12)
    pad(c, x + w - 5, y + 2, 4, max(3, h - 4), mat, 1, notch=10)

    # 2. Cool shadow-green stepped leaf mass (tone 2)
    pad(c, x + 1, y + h // 2 - 1, max(4, w - 3), max(3, h - h // 2), mat, 2, notch=15)
    pad(c, x + w // 2 - 1, y + 2, max(3, w - w // 2), max(3, h - 4), mat, 2, notch=11)

    # 3. Mid-forest serrated keyaki tuft pads (tone 3) + outer leaf ears
    pad(c, x + 1, y + 1, max(4, w - 4), max(3, h - 4), mat, 3, notch=15)
    pad(c, x, y + 3 + (v % 2), 4, max(2, h // 2 - 1), mat, 3, notch=5)
    pad(c, x + w - 3, y + 3, 3, max(2, h // 3), mat, 2, notch=2)
    # Stepped diagonal leaf-cluster pockets breaking any rectangular blockiness
    if w >= 11 and h >= 9:
        pad(c, x + w // 2 + 1, y + h // 2 + 1, 4, 2, mat, 1, notch=0)
        pad(c, x + w // 3 - 1, y + h // 2 + 2, 4, 2, mat, 2, notch=0)
        pad(c, x + w // 2 - 1, y + h // 3, 3, 2, mat, 3, notch=0)
        pad(c, x + 2, y + h - 4, 3, 2, mat, 2, notch=0)

    # 4. Sunlit 45-deg top-left olive-green stepped tuft clusters (tone 4, open silhouette edge)
    tw = max(4, (w * 3) // 5)
    th = max(3, (h * 3) // 5)
    pad(c, x + 2, y, max(3, tw - 1), max(2, th - 2), mat, 4, notch=3)
    pad(c, x, y + 1 + (v == 2), max(3, tw - 2), max(2, th - 2), mat, 4, notch=5)
    pad(c, x + 3, y + th - 2, max(3, tw // 2 + 1), 2, mat, 4, notch=0)
    if w >= 11:
        pad(c, x + tw, y + 2 + (v % 2), 3, 2, mat, 4, notch=0)

    # 5. Bright chartreuse crown tuft tips (tone 5, contiguous 2-5px clusters, zero 1px confetti)
    if bright_crown:
        cw = max(2, min(5, w // 3))
        pad(c, x + 2 + (v == 1), y, cw, 2, mat, 5, notch=1)
        if w >= 10 and h >= 8:
            pad(c, x + 1, y + 2, max(2, cw - 1), 2, mat, 5, notch=0)
        if w >= 13:
            pad(c, x + 3 + cw, y + 1, 3, 2, mat, 5, notch=0)


def bark_stem(c: MaterialCanvas, pts: list[tuple[int, int, int]], *, lit_left: bool = True) -> None:
    """Draw a chunky >=3px 3/4 trunk/branch/root from `(x_left, y, width)` slices."""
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


def slate_boulder(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    moss_cap: bool = True,
    bright_top: bool = True,
) -> None:
    """Sculpt a 3/4 mossy slate boulder/ledge with clear 35-45% top plane & faceted front wall."""
    pad(c, x + 1, y + top_h, max(3, w - 2), front_h, "stone", 1, notch=12)
    pad(c, x + w // 2, y + top_h, max(2, w - w // 2 - 1), front_h, "stone", 0, notch=8)
    pad(c, x + 1, y + top_h + max(1, front_h - 2), max(3, w - 2), min(2, front_h), "stone", 0, notch=12)
    pad(c, x, y + top_h - 1, max(3, w // 2), max(2, front_h - 1), "stone", 2, notch=4)

    pad(c, x + 1, y, max(3, w - 2), top_h, "stone", 3, notch=3)
    if bright_top:
        pad(c, x + 1, y, max(2, (w * 3) // 5), max(2, top_h - 1), "stone", 4, notch=1)
    c.HL(x + 2, y + top_h - 1, max(2, w // 2), "stone", 4 if bright_top else 3)
    if front_h >= 3:
        c.HL(x + w // 3, y + top_h, max(2, w // 2), "stone", 0)

    if moss_cap and w >= 7:
        mw = max(3, w // 2)
        pad(c, x + 1, y, mw, max(2, top_h // 2 + 1), "moss", 3, notch=1)
        pad(c, x + 2, y, max(2, mw - 2), 2, "moss", 4, notch=0)
        if mw >= 5:
            c.HL(x + 2, y, 2, "moss", 5)


def fern_clump(c: MaterialCanvas, cx: int, cy: int, *, large: bool = False) -> None:
    """Sculpt a 3/4 radiating woodland fern thicket with distinct arched 2-3px serrated blades."""
    reach = 7 if large else 5
    # Deep grounded rosette core shadow
    pad(c, cx - 3, cy - 1, 7, 3, "moss", 0, notch=12)

    # Distinct radiating arched fern fronds with open silhouette tips
    blades = [
        # (dx_list, dy_list, sun_lit)
        ([-1, -2, -4, -5, -7][:reach], [-1, -2, -4, -5, -5][:reach], True),   # upper-left arch
        ([1, 2, 4, 5, 6][:reach], [-1, -2, -4, -5, -4][:reach], False),        # upper-right arch
        ([-2, -4, -6, -8, -9][:reach], [0, -1, -1, 0, 1][:reach], True),       # mid-left sweep
        ([2, 4, 6, 8, 9][:reach], [0, -1, -1, 0, 1][:reach], False),           # mid-right sweep
        ([-1, -3, -5, -6][: reach - 1], [1, 2, 3, 4][: reach - 1], True),      # front-left droop
        ([1, 3, 5, 6][: reach - 1], [1, 2, 3, 4][: reach - 1], False),         # front-right droop
        ([0, 0, -1, -1][: reach - 1], [-2, -4, -6, -7][: reach - 1], True),    # back upright frond
    ]
    for dxs, dys, sun in blades:
        for idx, (dx, dy) in enumerate(zip(dxs, dys)):
            px, py = cx + dx, cy + dy
            # Shaded underside pinnae (2px)
            c.R(px, py + 1, 2, 1, "moss", 1 if sun else 0)
            # Serrated leaf pinnae & bright rachis ridge (2-3px wide)
            w = 3 if idx < len(dxs) - 1 else 2
            tone = (5 if idx < 2 else 4) if sun else (4 if idx == 0 else 3 if idx < 3 else 2)
            c.R(px - (1 if dx < 0 else 0), py, w, 2 if idx < 2 else 1, "moss", tone)
            if idx % 2 == 1 and idx < len(dxs) - 1:
                c.R(px, py - 1, 2, 1, "moss", max(2, tone - 1))
    # Bright central fiddlehead crown
    c.R(cx - 1, cy - 1, 3, 2, "moss", 5)


def oak_tree(
    c: MaterialCanvas,
    tx: int,
    ty_root: int,
    ty_canopy_join: int,
    trunk_w: int,
    lobes: list[tuple[int, int, int, int, bool, bool, int]],
    *,
    fork_left: bool = True,
    fork_right: bool = True,
) -> None:
    """Render one sturdy 3/4 broadleaf oak whose trunk & forks tuck cleanly UP inside its canopy."""
    trunk_h = max(6, ty_root - ty_canopy_join)
    slices: list[tuple[int, int, int]] = []
    for dy in range(trunk_h):
        y = ty_canopy_join + dy
        flare = max(0, dy - (trunk_h - 5))
        slices.append((tx - flare // 2, y, trunk_w + flare))
    bark_stem(c, slices)

    # Distinct 3/4 root toes & dark root clefts
    pad(c, tx - 3, ty_root - 2, 3, 2, "bark", 3, notch=1)
    pad(c, tx + trunk_w // 2 - 1, ty_root - 2, 3, 3, "bark", 2, notch=0)
    c.VL(tx + trunk_w // 2 - 2, ty_root - 2, 2, "bark", 0)
    pad(c, tx + trunk_w, ty_root - 2, 3, 2, "bark", 0, notch=2)

    # Chunky 3px forked upper boughs tucking directly up into the lower canopy
    fy = ty_canopy_join + 4
    if fork_left:
        bark_stem(c, [(tx - 5, fy - 2, 3), (tx - 4, fy - 1, 3), (tx - 3, fy, 3), (tx - 2, fy + 1, 3)])
    if fork_right:
        bark_stem(
            c,
            [
                (tx + trunk_w + 2, fy - 2, 3),
                (tx + trunk_w + 1, fy - 1, 3),
                (tx + trunk_w, fy, 3),
                (tx + trunk_w - 1, fy + 1, 3),
            ],
            lit_left=False,
        )

    # Render canopy lobes over upper trunk join + cast deep under-canopy shadow on trunk neck
    for lx, ly, lw, lh, bc, db, var in lobes:
        oak_lobe(c, lx, ly, lw, lh, bright_crown=bc, deep_base=db, variant=var)

    # Ensure 2px under-canopy cast shadow right below the lowest canopy pixels over the trunk
    for y in range(ty_canopy_join, ty_root - 3):
        for x in range(tx - 2, tx + trunk_w + 2):
            g = c.get(x, y)
            up = c.get(x, y - 1)
            if g and g[0] == "bark" and up and up[0] == "foliage":
                c.P(x, y, "bark", 0)
                if c.get(x, y + 1) and c.get(x, y + 1)[0] == "bark":
                    c.P(x, y + 1, "bark", 0 if x >= tx + trunk_w // 2 else 1)


def draw_grove_spring_glade() -> None:
    """bd-eco-grove-spring-glade (96x80, 6x5): Semicircular 3/4 grove of trees & ferns sheltering a blue spring pool."""
    c = MaterialCanvas(96, 80, RAMPS)

    # ── 1. Back Woodland Mossy Floor & Understory Bushes behind Trunks (y=35..52) ──
    pad(c, 16, 44, 64, 8, "moss", 1, notch=15)
    pad(c, 20, 42, 56, 5, "moss", 2, notch=15)
    pad(c, 23, 41, 14, 3, "moss", 3, notch=3)
    # Low shaded understory bushes tucked behind the back oak trunks
    oak_lobe(c, 24, 35, 13, 10, bright_crown=False, deep_base=True, variant=1)
    oak_lobe(c, 44, 35, 14, 10, bright_crown=True, deep_base=True, variant=2)
    oak_lobe(c, 64, 36, 13, 10, bright_crown=False, deep_base=True, variant=0)

    # ── 2. Semicircular Back & Mid Grove Arc (Painter's Order Back -> Front, Asymmetric Y-Depth) ──
    # Tree A: Back-Right Twin-Bough Oak (staggered slightly behind/right, rooted y=48, canopy y=5..34)
    oak_tree(
        c,
        tx=58,
        ty_root=48,
        ty_canopy_join=28,
        trunk_w=5,
        lobes=[
            (59, 17, 16, 14, False, True, 2),
            (46, 15, 15, 14, False, True, 1),
            (52, 20, 17, 13, True, True, 0),
            (56, 8, 16, 12, True, False, 2),
            (48, 5, 15, 12, True, False, 0),
        ],
    )

    # Tree B: Back-Center-Left Patriarch Oak (tallest dominant crown y=2..33, rooted y=47, overlaps Tree A's left flank!)
    oak_tree(
        c,
        tx=35,
        ty_root=47,
        ty_canopy_join=26,
        trunk_w=6,
        lobes=[
            (37, 14, 16, 14, False, True, 1),
            (22, 13, 16, 14, True, True, 0),
            (29, 18, 18, 13, True, True, 2),
            (34, 5, 16, 12, True, False, 1),
            (25, 2, 16, 12, True, False, 0),
        ],
    )
    # Peek-through upper fork bark glimpse inside patriarch crown
    c.R(36, 18, 2, 3, "bark", 2)
    c.VL(38, 18, 3, "bark", 0)

    # Tree C: Mid-Right Wing Oak (stepping forward along right crescent, rooted y=55, canopy y=13..42)
    oak_tree(
        c,
        tx=75,
        ty_root=55,
        ty_canopy_join=35,
        trunk_w=5,
        lobes=[
            (76, 23, 16, 14, False, True, 0),
            (65, 21, 15, 14, True, True, 1),
            (69, 27, 17, 13, True, True, 2),
            (68, 13, 16, 12, True, False, 0),
        ],
    )

    # Tree D: Mid-Left Wing Oak (stepping forward along left crescent, rooted y=57, canopy y=15..44)
    oak_tree(
        c,
        tx=16,
        ty_root=57,
        ty_canopy_join=37,
        trunk_w=5,
        lobes=[
            (15, 24, 16, 14, False, True, 1),
            (4, 22, 15, 14, True, True, 0),
            (9, 28, 17, 13, True, True, 2),
            (7, 15, 16, 12, True, False, 1),
        ],
    )

    # ── 3. Stepped 3/4 Mossy Slate Spring Headwall & Draped Roots (x=21..75, y=45..57) ──
    slate_boulder(c, 26, 46, 19, 5, 7, moss_cap=True, bright_top=True)
    slate_boulder(c, 50, 46, 19, 5, 7, moss_cap=True, bright_top=True)
    slate_boulder(c, 21, 51, 10, 4, 6, moss_cap=True, bright_top=True)
    slate_boulder(c, 65, 50, 11, 4, 6, moss_cap=True, bright_top=False)

    # Chunky 3px oak roots draping from the back oaks over the mossy slate ledges
    bark_stem(c, [(34, 46, 3), (33, 47, 3), (33, 48, 3), (32, 49, 3), (32, 50, 3), (31, 51, 3)])
    bark_stem(c, [(59, 47, 3), (60, 48, 3), (60, 49, 3), (61, 50, 3), (61, 51, 3)], lit_left=False)

    # Dark spring source grotto cleft between the two headwall boulders (x=44..50, y=46..55)
    pad(c, 44, 46, 7, 10, "stone", 0, notch=3)
    pad(c, 43, 45, 3, 3, "stone", 2, notch=1)

    # ── 4. Sheltered 3/4 Blue Forest Spring Pool & Mini Cascade (x=25..70, y=47..73) ──
    pad(c, 27, 54, 41, 17, "water", 0, notch=15)
    pad(c, 25, 58, 45, 10, "water", 0, notch=15)

    # Azure 3/4 shallow spring shelf (water tone 1: #5088c4)
    pad(c, 28, 56, 39, 14, "water", 1, notch=15)
    pad(c, 26, 59, 43, 8, "water", 1, notch=15)
    pad(c, 32, 68, 31, 3, "water", 1, notch=12)

    # Sunlit sky-blue shallow rim & cascade splash apron (water tone 2: #80b0dc)
    pad(c, 29, 56, 15, 4, "water", 2, notch=5)
    pad(c, 41, 55, 13, 5, "water", 2, notch=3)
    pad(c, 27, 60, 6, 6, "water", 2, notch=5)
    pad(c, 33, 68, 26, 2, "water", 2, notch=0)

    # Deep emerald-teal center spring heart (water tone 0: #1c4a44)
    pad(c, 35, 59, 25, 9, "water", 0, notch=15)
    pad(c, 38, 58, 19, 10, "water", 0, notch=15)

    # Vertical 5px spring cascade tumbling down the grotto cleft in 2 stepped shelves
    c.R(45, 47, 5, 9, "water", 1)
    c.R(45, 47, 3, 9, "water", 2)
    c.R(45, 47, 3, 2, "water", 3)
    c.R(46, 51, 3, 2, "water", 3)
    c.R(44, 55, 6, 2, "water", 2)
    c.R(45, 55, 4, 2, "water", 3)

    # Crisp horizontal 3-5px water surface ripples across the deep pool
    c.R(38, 61, 5, 1, "water", 2)
    c.R(39, 61, 2, 1, "water", 3)
    c.R(51, 60, 5, 1, "water", 2)
    c.R(52, 60, 2, 1, "water", 3)
    c.R(44, 64, 6, 1, "water", 2)
    c.R(46, 64, 2, 1, "water", 3)
    c.R(36, 65, 4, 1, "water", 1)

    # ── 5. Foreground Crescent Wings: Guardian Saplings, Rim Stones, Ferns & Blooms ──
    # Low 3/4 shoreline coping stones & mossy stepping slabs framing the pool
    slate_boulder(c, 22, 64, 11, 4, 4, moss_cap=True, bright_top=True)
    slate_boulder(c, 32, 69, 10, 3, 4, moss_cap=False, bright_top=True)
    slate_boulder(c, 55, 69, 11, 3, 4, moss_cap=True, bright_top=True)
    slate_boulder(c, 65, 63, 11, 4, 5, moss_cap=True, bright_top=False)
    slate_boulder(c, 44, 71, 8, 3, 2, moss_cap=False, bright_top=True)

    # Tree E: Front-Left Guardian Sapling & Mossy Shrub (trunk tucks cleanly inside canopy at y=49!)
    oak_tree(
        c,
        tx=9,
        ty_root=66,
        ty_canopy_join=48,
        trunk_w=4,
        lobes=[
            (8, 42, 14, 12, False, True, 1),
            (2, 40, 12, 12, True, True, 0),
            (4, 34, 14, 11, True, False, 2),
        ],
        fork_right=True,
    )
    oak_lobe(c, 3, 60, 12, 9, mat="moss", bright_crown=True, deep_base=True, variant=0)

    # Tree F: Front-Right Guardian Sapling & Boulder (staggered 2px lower at y=68, trunk joins canopy at y=50!)
    oak_tree(
        c,
        tx=83,
        ty_root=68,
        ty_canopy_join=50,
        trunk_w=4,
        lobes=[
            (80, 44, 14, 12, False, True, 2),
            (73, 42, 13, 12, True, True, 1),
            (75, 36, 15, 11, True, False, 0),
        ],
        fork_left=True,
    )
    slate_boulder(c, 74, 65, 13, 5, 5, moss_cap=True, bright_top=True)
    oak_lobe(c, 82, 62, 12, 9, mat="moss", bright_crown=True, deep_base=True, variant=1)

    # Four lush 3/4 Radiating Fern Thickets sheltering the spring banks
    fern_clump(c, 26, 57, large=False)
    fern_clump(c, 19, 66, large=True)
    fern_clump(c, 70, 58, large=False)
    fern_clump(c, 75, 68, large=True)

    # Contiguous 2-3px woodland violet-blue blooms & amber chanterelle fungi accents
    c.R(30, 67, 3, 2, "bloom", 1)
    c.R(30, 66, 2, 2, "bloom", 2)
    c.R(31, 67, 2, 1, "bloom", 3)

    c.R(62, 68, 3, 2, "bloom", 1)
    c.R(62, 67, 2, 2, "bloom", 2)
    c.R(63, 68, 2, 1, "bloom", 3)

    c.R(34, 51, 4, 2, "fungi", 2)
    c.R(34, 51, 2, 1, "fungi", 3)
    c.R(35, 53, 2, 2, "fungi", 3)
    c.R(37, 52, 2, 2, "fungi", 1)

    # ── 6. Grounded 2px Opaque Contact Shadows along Crescent Wings & Pool Base ──
    c.foot_shadow(3, 68, 21, h=2, mat="foliage", t=0)
    c.foot_shadow(22, 71, 11, h=2, mat="stone", t=0)
    c.foot_shadow(32, 75, 34, h=2, mat="stone", t=0)
    c.foot_shadow(65, 71, 11, h=2, mat="stone", t=0)
    c.foot_shadow(74, 73, 20, h=2, mat="foliage", t=0)

    c.save(OUT_DIR / "bd-eco-grove-spring-glade.png")


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_grove_spring_glade()
