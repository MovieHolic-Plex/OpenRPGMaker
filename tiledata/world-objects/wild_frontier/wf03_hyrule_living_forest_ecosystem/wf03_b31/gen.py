#!/usr/bin/env python3
"""wild_frontier wf03_b31 forest ruin & wayside props generator (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem/wf03_b31/pieces"
)


def sel_outline(mc: MaterialCanvas, shadow_y_start: int) -> None:
    """Derek Yu v3.1 directional sel-out: keep sunlit top-left crowns open/bright;
    darken only bottom-right overhang edges and grounded lower side contours."""
    snap = [row[:] for row in mc.m_grid]
    updates: list[tuple[int, int, str, int]] = []
    for y in range(mc.h):
        if y >= shadow_y_start:
            continue
        for x in range(mc.w):
            mi = snap[y][x]
            if mi < 0:
                continue
            mat = mc.mats[mi]
            if mat == "ink":
                continue
            tone = mc.t_grid[y][x]
            up_empty = y == 0 or snap[y - 1][x] < 0
            dn_empty = y == mc.h - 1 or (y + 1 < shadow_y_start and snap[y + 1][x] < 0)
            lf_empty = x == 0 or snap[y][x - 1] < 0
            rt_empty = x == mc.w - 1 or snap[y][x + 1] < 0
            n = mc.ramp_len(mat)
            dark_t = 0 if n <= 5 else 1
            if dn_empty and not up_empty:
                updates.append((x, y, mat, min(tone, dark_t)))
            elif rt_empty and not up_empty and not lf_empty:
                updates.append((x, y, mat, min(tone, dark_t + 1)))
    for x, y, mat, t in updates:
        mc.P(x, y, mat, t)


def paint_tuft(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    mat: str,
    t_hi: int,
    t_mid: int,
    t_lo: int,
) -> None:
    """Crisp stepped 2-5px Keyaki-style leaf/moss cluster lit from 45-deg top-left."""
    for dy in range(h):
        for dx in range(w):
            # Clip corners on larger tufts for stepped organic pixel silhouette
            if w >= 4 and h >= 3:
                if (dx == 0 and dy == 0 and w > 4) or (dx == w - 1 and dy == 0):
                    continue
                if (dx == 0 and dy == h - 1) or (dx == w - 1 and dy == h - 1 and h > 3):
                    continue
            if dy == 0 or (dx <= w // 3 and dy <= h // 2):
                t = t_hi
            elif dy == h - 1 or dx >= w - 1:
                t = t_lo
            else:
                t = t_mid
            mc.P(x + dx, y + dy, mat, t)


def paint_fern_frond(
    mc: MaterialCanvas,
    bx: int,
    by: int,
    dx_dir: int,
    length: int,
    mat: str = "foliage",
    bright: bool = True,
) -> None:
    """Chunky 2-4px stepped forest fern frond radiating from (bx, by)."""
    hi, mid, lo = (5, 4, 2) if bright else (4, 3, 1)
    for step in range(length):
        px = bx + dx_dir * step
        py = by - (step * 2) // 3 + (1 if step >= length - 2 else 0)
        mc.R(px, py, 2, 2, mat, hi if step < length - 1 else mid)
        mc.P(px, py + 2, mat, lo)
        if step % 2 == 1:
            mc.R(px, py - 1, 2, 2, mat, hi)


def stone_block_34(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str = "stone",
    top_t: int = 5,
    front_t: int = 3,
    seed: int = 1,
) -> None:
    """3/4 weathered carved stone block with sunlit top plane, bevel, lip, and cluster grain."""
    mc.F(
        x,
        y,
        w,
        top_h,
        lambda wx, wy, lx, ly: tex_cluster(wx, wy, mat, top_t, s=seed + 3, scale=3, amt=0.32),
    )
    # Top-left sunlit corner boost, right edge step down, 1px bright front bevel
    mc.R(x, y, max(2, w // 2), max(1, top_h - 1), mat, min(mc.ramp_len(mat) - 1, top_t + 1))
    mc.VL(x + w - 1, y, top_h, mat, max(1, top_t - 1))
    mc.HL(x, y + top_h - 1, w, mat, min(mc.ramp_len(mat) - 1, top_t + 1))

    if front_h > 0:
        mc.F(
            x,
            y + top_h,
            w,
            front_h,
            lambda wx, wy, lx, ly: tex_cluster(
                wx, wy, mat, front_t if lx < (w * 2) // 3 else max(1, front_t - 1), s=seed + 19, scale=3, amt=0.35
            ),
        )
        mc.HL(x, y + top_h, w, mat, max(1, front_t - 1))  # 1px overhang lip
        mc.VL(x, y + top_h, front_h, mat, min(mc.ramp_len(mat) - 1, front_t + 1))
        mc.VL(x + w - 1, y + top_h, front_h, mat, max(0, front_t - 2))
        if front_h >= 3:
            mc.HL(x + 1, y + top_h + front_h - 1, w - 1, mat, max(0, front_t - 2))


def gen_zonai_owl(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-ruin-zonai-owl (32x48): Carved 3/4 mossy stone owl totem half-hidden in ferns."""
    mc = MaterialCanvas(32, 48, ramps)

    # Back-right & back-left deep forest fern fronds behind pedestal
    paint_fern_frond(mc, 22, 37, 1, 6, "foliage", bright=False)
    paint_fern_frond(mc, 8, 36, -1, 5, "foliage", bright=True)

    # 3/4 stepped Zonai stone plinth (y=33..44, x=6..25)
    stone_block_34(mc, 5, 35, 22, top_h=4, front_h=5, mat="flagstone", top_t=4, front_t=2, seed=11)
    stone_block_34(mc, 7, 32, 18, top_h=3, front_h=3, mat="stone", top_t=5, front_t=3, seed=17)
    # Carved Zonai spiral/stepped channel on plinth front
    mc.R(11, 40, 10, 2, "flagstone", 1)
    mc.R(12, 39, 3, 2, "midori", 3)
    mc.R(17, 39, 3, 2, "midori", 2)

    # Squat 3/4 carved owl torso & folded wings (y=17..33)
    stone_block_34(mc, 8, 18, 16, top_h=3, front_h=13, mat="stone", top_t=5, front_t=3, seed=23)
    # Left sunlit carved wing mass (3D overlapping clay volume)
    mc.R(6, 19, 5, 12, "stone", 5)
    mc.R(6, 20, 4, 8, "stone", 6)
    mc.R(7, 28, 4, 3, "stone", 4)
    mc.VL(10, 20, 11, "stone", 2)  # wing-to-breast crevice
    # Right shaded carved wing mass
    mc.R(21, 20, 5, 12, "flagstone", 3)
    mc.R(23, 21, 3, 11, "flagstone", 1)
    mc.R(21, 24, 3, 2, "flagstone", 2)
    mc.R(21, 28, 3, 2, "flagstone", 2)
    # Carved breast feather plates + ancient Zonai jade core emblem
    mc.R(12, 21, 8, 3, "midori", 4)
    mc.R(14, 22, 4, 3, "teal", 4)
    mc.R(13, 25, 6, 2, "stone", 2)
    mc.R(11, 27, 4, 3, "stone", 4)
    mc.R(16, 27, 4, 3, "stone", 3)
    mc.HL(11, 30, 9, "stone", 1)
    # Chunky carved owl talons gripping plinth ledge
    mc.R(10, 31, 4, 3, "stone", 4)
    mc.R(11, 32, 2, 2, "stone", 2)
    mc.R(18, 31, 4, 3, "stone", 3)
    mc.R(19, 32, 2, 2, "stone", 1)

    # Broad 3/4 carved owl head with clear 3/4 top skull plane (y=6..19, x=7..24)
    stone_block_34(mc, 7, 7, 18, top_h=5, front_h=7, mat="stone", top_t=5, front_t=3, seed=31)
    # Asymmetric Zonai ear-horn tufts (staggered 3/4 Y-depth)
    mc.R(6, 5, 5, 4, "stone", 6)
    mc.R(5, 4, 4, 3, "stone", 6)
    mc.R(7, 7, 3, 2, "stone", 4)
    mc.R(21, 6, 5, 4, "flagstone", 4)
    mc.R(23, 5, 4, 3, "flagstone", 3)
    mc.R(24, 7, 3, 3, "flagstone", 1)

    # Heavy carved Zonai brow ridge, sunken jade-ringed eyes, and 3D hooked beak
    mc.R(8, 11, 16, 2, "stone", 5)
    mc.R(8, 11, 8, 2, "stone", 6)
    mc.HL(8, 13, 16, "stone", 1)  # deep brow overhang shadow
    # Left & right carved eye sockets
    mc.R(9, 14, 4, 4, "stone", 1)
    mc.R(10, 14, 3, 3, "midori", 4)
    mc.R(10, 14, 2, 2, "teal", 5)
    mc.R(19, 14, 4, 4, "flagstone", 0)
    mc.R(19, 15, 3, 2, "midori", 3)
    # Protruding 3D hooked stone beak (x=14..17, y=13..18)
    mc.R(14, 13, 4, 2, "stone", 6)  # 3/4 top bridge of beak
    mc.R(14, 15, 3, 3, "stone", 4)
    mc.VL(17, 15, 3, "stone", 2)
    mc.R(15, 18, 2, 2, "stone", 1)  # beak underside shadow

    # Stepped moss cushions on 3/4 skull cap, shoulder & pedestal corner
    paint_tuft(mc, 9, 6, 6, 3, "moss", 5, 4, 2)
    paint_tuft(mc, 14, 7, 5, 3, "moss", 4, 3, 1)
    paint_tuft(mc, 6, 17, 5, 4, "moss", 5, 3, 2)
    paint_tuft(mc, 20, 18, 5, 4, "foliage", 4, 3, 1)
    paint_tuft(mc, 19, 31, 6, 3, "moss", 4, 3, 1)

    # Foreground lush forest ferns half-hiding lower owl totem & plinth
    paint_fern_frond(mc, 10, 42, -1, 7, "foliage", bright=True)
    paint_fern_frond(mc, 13, 43, -1, 5, "green", bright=True)
    paint_tuft(mc, 4, 40, 6, 4, "foliage", 5, 4, 2)
    paint_tuft(mc, 9, 41, 6, 4, "moss", 5, 4, 2)
    paint_fern_frond(mc, 20, 43, 1, 6, "foliage", bright=False)
    paint_tuft(mc, 21, 40, 6, 4, "foliage", 4, 3, 1)

    sel_outline(mc, shadow_y_start=44)
    mc.foot_shadow(5, 44, 23, h=2, mat="ink", t=0)
    return mc


def gen_goddess_wayside(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-ruin-goddess-wayside (32x32): Miniature 3/4 mossy winged goddess statue + apples."""
    mc = MaterialCanvas(32, 32, ramps)

    # Background fern leaves framing shrine base
    paint_tuft(mc, 2, 21, 5, 4, "foliage", 5, 4, 2)
    paint_tuft(mc, 25, 22, 5, 4, "foliage", 4, 3, 1)

    # Wide 3/4 mossy stone offering altar slab (y=20..28, x=4..27)
    stone_block_34(mc, 4, 21, 24, top_h=4, front_h=4, mat="stone", top_t=5, front_t=3, seed=41)
    # Recessed carved front apron on altar
    mc.R(8, 26, 16, 2, "stone", 2)
    mc.HL(8, 26, 16, "stone", 1)

    # Left sunlit carved stone wing (x=4..11, y=8..20) — 3 stepped feather tiers
    mc.R(5, 8, 6, 4, "cream", 5)
    mc.R(4, 9, 4, 3, "cream", 6)
    mc.R(5, 12, 6, 4, "stone", 5)
    mc.HL(5, 12, 5, "stone", 3)
    mc.R(6, 16, 5, 4, "stone", 4)
    mc.HL(6, 16, 5, "stone", 2)

    # Right shaded carved stone wing (x=21..27, y=9..20)
    mc.R(21, 9, 6, 4, "stone", 4)
    mc.R(24, 9, 4, 3, "stone", 3)
    mc.R(21, 13, 6, 4, "stone", 3)
    mc.HL(22, 13, 5, "stone", 1)
    mc.R(21, 17, 5, 3, "flagstone", 2)
    mc.VL(26, 10, 9, "flagstone", 1)

    # Miniature goddess robed torso & praying hands (x=11..20, y=10..22)
    stone_block_34(mc, 11, 11, 10, top_h=2, front_h=10, mat="stone", top_t=5, front_t=4, seed=47)
    mc.R(11, 12, 4, 9, "cream", 5)  # sunlit left robe fold
    mc.R(18, 12, 3, 9, "stone", 2)  # shaded right robe fold
    # Clasped praying hands & central robe crease
    mc.R(13, 13, 5, 4, "cream", 6)
    mc.R(14, 16, 4, 2, "stone", 2)
    mc.VL(15, 17, 5, "stone", 2)

    # Hooded head with clear 3/4 top crown (x=12..19, y=3..11)
    stone_block_34(mc, 12, 4, 8, top_h=3, front_h=4, mat="cream", top_t=5, front_t=4, seed=53)
    mc.R(13, 3, 6, 2, "cream", 6)  # rounded 3/4 hood crown
    mc.R(14, 7, 4, 3, "stone", 3)  # serene carved face recess
    mc.HL(14, 7, 4, "stone", 2)  # hood brow shadow
    mc.VL(19, 5, 6, "stone", 2)

    # Stepped moss cushions on hood crown, wing shoulder, and altar right edge
    paint_tuft(mc, 11, 3, 5, 3, "moss", 5, 4, 2)
    paint_tuft(mc, 6, 7, 5, 3, "moss", 5, 4, 2)
    paint_tuft(mc, 21, 20, 6, 3, "moss", 4, 3, 1)
    paint_tuft(mc, 4, 25, 5, 4, "foliage", 5, 3, 2)

    # Two chunky 3/4 offering apples resting on front altar top plane
    # Apple 1 (front-left, x=7..10, y=19..23)
    mc.R(7, 20, 4, 3, "red", 3)
    mc.R(7, 20, 2, 2, "red", 5)
    mc.P(9, 22, "red", 1)
    mc.R(8, 19, 2, 1, "foliage", 4)
    mc.HL(7, 23, 4, "stone", 2)  # contact shadow on slab
    # Apple 2 (center-right, x=17..20, y=20..24)
    mc.R(17, 21, 4, 3, "red", 3)
    mc.R(17, 21, 2, 2, "red", 5)
    mc.P(20, 23, "red", 1)
    mc.R(18, 20, 2, 1, "moss", 4)
    mc.HL(17, 24, 4, "stone", 2)

    sel_outline(mc, shadow_y_start=29)
    mc.foot_shadow(5, 29, 22, h=2, mat="ink", t=0)
    return mc


def gen_moss_pillar(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-ruin-moss-pillar (32x48): Broken 3/4 fluted limestone column with clear top ellipse & ivy."""
    mc = MaterialCanvas(32, 48, ramps)

    # Grounded 3/4 square limestone plinth & molded torus base (y=33..43, x=4..24)
    stone_block_34(mc, 4, 36, 20, top_h=4, front_h=4, mat="stone", top_t=5, front_t=3, seed=61)
    stone_block_34(mc, 6, 33, 16, top_h=3, front_h=3, mat="cream", top_t=4, front_t=3, seed=67)

    # Fluted 3/4 limestone column shaft (x=7..21, y=11..34, width=15px)
    # Curved 3/4 lighting left->right across 5 chunky 3px flutes
    flute_specs = [
        (7, 3, "cream", 5, 6),   # sunlit outer-left rim & flute
        (10, 3, "cream", 4, 5),  # lit front-left flute
        (13, 3, "cream", 3, 4),  # midtone center flute
        (16, 3, "stone", 3, 2),  # shaded front-right flute
        (19, 3, "stone", 2, 1),  # deep shaded outer-right rim
    ]
    for fx, fw, fmat, t_main, t_edge in flute_specs:
        mc.F(
            fx,
            12,
            fw,
            22,
            lambda wx, wy, lx, ly, m=fmat, tm=t_main: tex_cluster(wx, wy, m, tm, s=71, scale=4, amt=0.22),
        )
        mc.VL(fx, 12, 22, fmat, t_edge)
    # Crisp vertical flute shadow grooves (2px/1px stepped) + weathered crack
    for gx, gt in ((9, 3), (12, 2), (15, 2), (18, 1)):
        mc.VL(gx, 13, 20, "stone", gt)
    mc.R(12, 23, 3, 2, "stone", 1)  # weathered stone chip

    # Unmistakable 3/4 elliptical broken top fracture plane (y=5..13, x=7..21, 8px deep!)
    # Upper back broken rim (staggered fracture step: left higher, right broken lower)
    mc.R(9, 5, 9, 2, "cream", 5)
    mc.R(8, 6, 12, 3, "cream", 5)
    mc.R(7, 8, 15, 4, "cream", 4)
    mc.R(9, 11, 11, 2, "cream", 5)
    # Stepped inner limestone fracture shelf inside the 3/4 top ellipse
    mc.R(9, 6, 7, 3, "cream", 6)   # bright sunlit upper-left fracture table
    mc.R(14, 8, 6, 3, "stone", 4)  # lower stepped fracture pocket on right
    mc.HL(13, 8, 6, "stone", 2)    # internal fracture step riser shadow
    # Bright 1px front-left bevel of the 3/4 top ellipse + 1px dark overhang lip below
    mc.HL(8, 11, 7, "cream", 6)
    mc.HL(9, 12, 11, "cream", 6)
    mc.HL(8, 13, 13, "stone", 2)

    # Fallen 3/4 broken column drum fragment beside base on right (x=20..29, y=36..44)
    stone_block_34(mc, 20, 36, 9, top_h=4, front_h=4, mat="cream", top_t=4, front_t=2, seed=79)
    mc.R(21, 36, 5, 3, "cream", 5)

    # Thick 2-4px woody vine + cascading stepped Keyaki ivy leaf tufts
    # Vine stem wrapping from top-right fracture diagonally across shaft to base
    vine_pts = [(17, 10), (16, 13), (14, 16), (11, 19), (10, 22), (12, 25), (15, 28), (18, 31), (20, 34)]
    for vx, vy in vine_pts:
        mc.R(vx, vy, 3, 3, "wood", 4)
        mc.P(vx + 2, vy + 2, "wood", 2)
    # Stepped overlapping ivy & moss tuft clusters (3-6px chunks, 45-deg top-left lit)
    paint_tuft(mc, 15, 7, 7, 4, "moss", 5, 4, 2)
    paint_tuft(mc, 17, 10, 6, 5, "foliage", 5, 4, 2)
    paint_tuft(mc, 12, 14, 6, 4, "foliage", 6, 4, 2)
    paint_tuft(mc, 8, 17, 6, 5, "foliage", 6, 5, 3)
    paint_tuft(mc, 9, 21, 6, 4, "green", 5, 4, 2)
    paint_tuft(mc, 13, 25, 6, 4, "foliage", 5, 4, 2)
    paint_tuft(mc, 16, 29, 7, 5, "foliage", 4, 3, 1)
    paint_tuft(mc, 5, 34, 6, 4, "moss", 5, 4, 2)
    paint_tuft(mc, 19, 34, 7, 4, "moss", 4, 3, 1)
    paint_tuft(mc, 2, 39, 6, 4, "foliage", 5, 4, 2)

    sel_outline(mc, shadow_y_start=44)
    mc.foot_shadow(4, 44, 25, h=2, mat="ink", t=0)
    return mc


def gen_wood_signpost(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-ruin-wood-signpost (32x32): Rustic 3/4 timber signpost with mossy cap & wildflowers."""
    mc = MaterialCanvas(32, 32, ramps)

    # Back grass tufts behind post base
    paint_tuft(mc, 5, 22, 6, 4, "foliage", 5, 4, 2)
    paint_tuft(mc, 21, 22, 6, 4, "foliage", 4, 3, 1)

    # Chunky 3/4 hewn timber vertical post (x=13..18, y=4..27, width=6px)
    mc.R(13, 4, 6, 3, "cedar", 5)  # 3/4 top end-grain cap plane
    mc.R(13, 4, 3, 2, "cedar", 6)
    mc.F(
        13,
        7,
        6,
        20,
        lambda wx, wy, lx, ly: (
            "cedar" if lx < 3 else "wood",
            (5 if (wy // 3 + lx) % 3 == 0 else 4) if lx < 3 else (3 if lx < 5 else 1),
        ),
    )
    mc.VL(15, 7, 20, "wood", 2)  # hewn timber corner seam

    # Lower directional signboard pointing right (x=15..29, y=14..19)
    # 2px 3/4 top plank thickness + 4px front plank face + tapered arrow point
    mc.R(15, 14, 12, 2, "cedar", 5)
    mc.HL(15, 15, 12, "cedar", 6)  # bright top-front bevel
    mc.R(15, 16, 12, 4, "wood", 4)
    mc.HL(15, 16, 12, "wood", 2)   # 1px under-bevel lip
    # Tapered 3/4 right arrow point (x=27..29)
    mc.R(27, 15, 2, 4, "wood", 3)
    mc.HL(27, 15, 2, "cedar", 5)
    mc.R(29, 16, 1, 2, "wood", 2)
    # Chunky carved trail notch/markings on lower board
    mc.R(19, 17, 3, 2, "wood", 1)
    mc.R(23, 17, 2, 2, "wood", 1)

    # Upper directional signboard pointing left (x=3..17, y=8..13), mounted in front of post
    mc.R(5, 8, 12, 2, "cedar", 5)
    mc.R(5, 8, 6, 1, "cedar", 6)
    mc.HL(5, 9, 12, "cedar", 6)    # 1px bright bevel
    mc.R(5, 10, 12, 4, "cedar", 4)
    mc.HL(5, 10, 12, "wood", 3)    # 1px lip
    # Tapered 3/4 left arrow point (x=2..4)
    mc.R(3, 9, 2, 4, "cedar", 4)
    mc.HL(3, 9, 2, "cedar", 6)
    mc.R(2, 10, 1, 2, "cedar", 5)
    # Carved rune/letter grooves + 2px rope lashing around post joint
    mc.R(6, 11, 3, 2, "wood", 2)
    mc.R(10, 11, 2, 2, "wood", 2)
    mc.R(13, 10, 5, 2, "straw", 4)
    mc.R(13, 10, 3, 1, "straw", 5)
    mc.HL(13, 14, 4, "wood", 1)    # cast shadow of upper board onto post

    # Mossy cushion cap crowning post top & left board edge
    paint_tuft(mc, 11, 2, 8, 4, "moss", 5, 4, 2)
    paint_tuft(mc, 8, 6, 6, 3, "moss", 5, 4, 2)

    # Bracing cobble stones + lush wildflower & grass cluster base (y=22..29)
    stone_block_34(mc, 9, 23, 5, top_h=2, front_h=3, mat="stone", top_t=5, front_t=3, seed=83)
    stone_block_34(mc, 17, 24, 6, top_h=2, front_h=3, mat="flagstone", top_t=4, front_t=2, seed=89)
    paint_tuft(mc, 4, 24, 7, 5, "foliage", 5, 4, 2)
    paint_tuft(mc, 11, 25, 7, 4, "lawn", 5, 3, 1)
    paint_tuft(mc, 19, 25, 8, 4, "foliage", 4, 3, 1)

    # Chunky 2x2 / 3x2 wildflowers (zero 1px salt-and-pepper confetti!)
    mc.R(6, 24, 3, 2, "yellow", 5)
    mc.P(7, 25, "orange", 4)
    mc.R(12, 26, 2, 2, "pink", 5)
    mc.R(22, 24, 3, 2, "yellow", 4)
    mc.P(23, 25, "orange", 3)
    mc.R(25, 26, 2, 2, "pink", 4)

    sel_outline(mc, shadow_y_start=29)
    mc.foot_shadow(5, 29, 22, h=2, mat="ink", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "wf-w03-ruin-zonai-owl": gen_zonai_owl,
        "wf-w03-ruin-goddess-wayside": gen_goddess_wayside,
        "wf-w03-ruin-moss-pillar": gen_moss_pillar,
        "wf-w03-ruin-wood-signpost": gen_wood_signpost,
    }
    for piece_id, builder in targets.items():
        out_path = OUT_DIR / f"{piece_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
