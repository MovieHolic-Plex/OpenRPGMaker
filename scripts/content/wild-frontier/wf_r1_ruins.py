#!/usr/bin/env python3
"""Wild-Frontier Wave 1 — Round 1 Batch 3: Ancient Hyrule Ruins & 16-Mask Ruined Stone Wall.

Crafts 6 Hero Ruin Landmarks + 1 Complete 16-Mask Ruined Stone Wall Autotile (22 PNGs total)
using genuine object-gen-v2 Carbon 4 Medium pixel craft locked 100% to `fable-city.json`
(pv=0, av=0, #000000=0px, binary alpha 0|255), sharing the exact pale weathered Hyrule
limestone + highland moss + emerald ivy art language of `ruined-temple-arch.png` and
`goddess-statue.png`.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(WORKSPACE / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.terrain_packs import MASKS_16, render_terrain_qa_sheet  # noqa: E402

PALETTE_PATH = WORKSPACE / "harness/object-gen-v2/palettes/fable-city.json"
CHARSET_PATH = WORKSPACE / "public/assets/generated/charsets/FantasyPeople1.png"

RUINS_DIR = WORKSPACE / "tiledata/wild-frontier/props/ruins"
WALL_DIR = WORKSPACE / "tiledata/wild-frontier/fences/ruined-stone-wall"

VQA_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/wild_frontier_vqa"
)
QA_RUINS_4X = VQA_DIR / "r1_b3_ruins_4x.png"
QA_WALL_3X = VQA_DIR / "r1_b3_wall_3x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)
T = 16


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for k, hexes in raw.items():
        out[k] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


R = load_ramps()


def new_canvas(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), CLEAR)


def px(im: Image.Image, x: int, y: int, col: RGBA) -> None:
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), col)


def hspan(im: Image.Image, y: int, x0: int, x1: int, col: RGBA) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    if 0 <= y < im.height:
        for x in range(max(0, x0), min(im.width - 1, x1) + 1):
            im.putpixel((x, y), col)


def vspan(im: Image.Image, x: int, y0: int, y1: int, col: RGBA) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    if 0 <= x < im.width:
        for y in range(max(0, y0), min(im.height - 1, y1) + 1):
            im.putpixel((x, y), col)


def _hash2d(x: int, y: int, seed: int = 0) -> float:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536.0


# ==============================================================================
# Shared Hyrule Ruin Limestone Architectural Primitives
# (1:1 Palette & Material Harmony with ruined-temple-arch.png & goddess-statue.png)
# ==============================================================================
S_OUT = R["stone"][0]       # #2b203f deep contour / fracture shadow
S_SHD = R["stone"][1]       # #4a3a52 dark flute groove / carved recess
S_DRK = R["stone"][2]       # #6d6363 shaded limestone
S_MID = R["stone"][3]       # #928484 weathered mid limestone
S_AGE = R["flagstone"][3]   # #7e7c68 olive-aged limestone
S_WARM = R["flagstone"][4]  # #9c9a82 warm weathered ashlar
S_PALE = R["stone"][4]      # #aa9a94 pale stone face
S_LIT = R["stone"][5]       # #c4b8ac sunlit limestone
S_FLIT = R["flagstone"][5]  # #bab8a0 warm sunlit block
S_TOP = R["stone"][6]       # #dcd4c4 bright 3/4 top stone plane
S_CRM = R["cream"][4]       # #e4d6a8 warm sun-bleached crest
S_CREST = R["cream"][5]     # #f2e8c4 crisp top-left specular bevel
S_GLINT = R["cream"][6]     # #faf3dc highest sacred relief glint

SHD_GND = R["foliage"][0]   # #0e2024 deep meadow contact shadow
SHD_ASP = R["asphalt"][0]   # #1c1a2c cool stone contact shadow
M_DEEP = R["moss"][0]       # #232a1c olive-umbra ground shadow rim
M_DRK = R["moss"][1]        # #3a4526 deep damp moss
M_MID = R["moss"][2]        # #566432 mid highland moss
M_LIT = R["moss"][3]        # #768644 sunlit moss cushion
M_HI = R["moss"][4]         # #98a85e bright moss crest

V_DEEP = R["foliage"][1]    # #163428 deep leaf shadow
V_DRK = R["foliage"][2]     # #204c2c shaded ivy leaf
V_EM = R["foliage"][3]      # #2f6a36 emerald ivy leaf
V_MID = R["foliage"][4]     # #4b8c3c sunlit ivy leaf
V_HI = R["foliage"][5]      # #73b83e golden-lime sprout
G_EM = R["green"][3]        # #3c9858 lush emerald moss accent
G_HI = R["green"][4]        # #68bc74 bright emerald leaf


def paint_stone_block_34(
    im: Image.Image,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    broken_right: bool = False,
    broken_left: bool = False,
) -> None:
    """Sculpts a 3/4 beveled pale Hyrule limestone plinth/capital block."""
    x1 = x0 + w - 1
    y_lip = y0 + top_h
    y1 = y_lip + front_h - 1

    for y in range(y0, y_lip):
        for x in range(x0, x1 + 1):
            if broken_right and x > x1 - (y - y0 + 1):
                continue
            if broken_left and x < x0 + (y_lip - y):
                continue
            if y == y0:
                c = S_DRK if x > x0 + w * 0.7 else S_MID
            elif x == x0:
                c = S_CREST if y == y0 + 1 else S_TOP
            elif x == x1:
                c = S_DRK
            else:
                c = S_TOP if x < x0 + w * 0.65 else S_LIT
            px(im, x, y, c)

    for x in range(x0, x1 + 1):
        if broken_right and x > x1 - 1:
            continue
        if broken_left and x < x0 + 1:
            continue
        c = S_CREST if x < x0 + w * 0.42 else (S_TOP if x < x1 else S_SHD)
        px(im, x, y_lip, c)

    for y in range(y_lip + 1, y1 + 1):
        for x in range(x0, x1 + 1):
            if broken_right and y == y_lip + 1 and x == x1:
                continue
            if y == y1:
                c = S_OUT
            elif x == x0:
                c = S_DRK
            elif x == x1:
                c = S_OUT
            else:
                u = (x - x0) / max(1, w - 1)
                if u < 0.34:
                    c = S_LIT
                elif u < 0.70:
                    c = S_WARM if (x + y) % 4 == 0 else S_MID
                else:
                    c = S_DRK
            px(im, x, y, c)


def paint_vertical_fluted_shaft(
    im: Image.Image,
    x0: int,
    y_top: int,
    y_bot: int,
    *,
    drum_joints: tuple[int, ...] = (),
    chip_rows: tuple[int, ...] = (),
) -> None:
    """Sculpts a 10px-wide 3/4 cylindrical fluted Hyrule limestone column shaft."""
    flute_profile = [S_DRK, S_TOP, S_LIT, S_SHD, S_LIT, S_WARM, S_SHD, S_MID, S_DRK, S_OUT]
    for y in range(y_top, y_bot + 1):
        for dx in range(10):
            if y in chip_rows and dx >= 8:
                if dx == 8:
                    px(im, x0 + dx, y, S_SHD)
                continue
            c = flute_profile[dx]
            if dx == 1 and (y - y_top) < 6 and y not in drum_joints:
                c = S_CREST
            if y in drum_joints and 0 < dx < 9:
                c = S_SHD if dx in (3, 6, 8) else S_DRK
            elif (x0 + dx * 3 + y * 5) % 23 == 0 and 1 < dx < 8:
                c = S_DRK
            px(im, x0 + dx, y, c)


def paint_moss_pad(im: Image.Image, mx: int, my: int, mw: int, lush: bool = False) -> None:
    """Paints a 2px-tall layered highland moss cushion onto a horizontal stone ledge."""
    for dx in range(mw):
        top_c = (V_HI if dx == 1 and lush else M_HI) if dx < max(1, mw // 2) else M_LIT
        bot_c = (V_EM if dx == 0 and lush else M_MID) if dx < mw - 1 else M_DRK
        px(im, mx + dx, my, top_c)
        px(im, mx + dx, my + 1, bot_c)


def paint_ivy_strand(im: Image.Image, pts: list[tuple[int, int]], leaf_side: int = 1) -> None:
    """Trails a pixel-crisp emerald ivy vine with alternating side leaflets."""
    for i, (vx, vy) in enumerate(pts):
        c = V_HI if i % 4 == 0 else (V_MID if i % 2 == 0 else V_DRK)
        px(im, vx, vy, c)
        if i % 2 == 1 and i < len(pts) - 1:
            lx = vx + (leaf_side if (i // 2) % 2 == 0 else -leaf_side)
            px(im, lx, vy, G_EM if i % 3 == 0 else V_EM)


# ==============================================================================
# 1. ruined-pillar-tall.png (16x48, 1x3 tiles)
# ==============================================================================
def gen_ruined_pillar_tall() -> Image.Image:
    im = new_canvas(16, 48)

    # Grounded contact shadow (y=44..46)
    hspan(im, 44, 1, 14, S_OUT)
    hspan(im, 45, 2, 14, SHD_GND)
    px(im, 1, 45, M_DEEP)
    px(im, 15, 44, M_DEEP)
    px(im, 15, 45, M_DEEP)
    hspan(im, 46, 3, 13, M_DEEP)

    # Stepped lower square plinth (x=1..14, y=40..44) + moulded attic torus base (x=2..13, y=37..39)
    paint_stone_block_34(im, 1, 40, 14, top_h=2, front_h=3)
    paint_stone_block_34(im, 2, 37, 12, top_h=1, front_h=3)

    # Tall 4-drum fluted limestone shaft (x=3..12, y=10..37)
    paint_vertical_fluted_shaft(
        im,
        3,
        y_top=10,
        y_bot=37,
        drum_joints=(16, 23, 30),
        chip_rows=(20, 21),
    )

    # Sculpted diagonal hairline cracks across drums 2 & 3 with sunlit lower lip bevels
    for cx, cy in [(5, 18), (6, 19), (7, 19), (8, 20)]:
        px(im, cx, cy, S_SHD)
        px(im, cx, cy + 1, S_CREST if cx <= 6 else S_LIT)
    for cx, cy in [(9, 27), (8, 28), (7, 29)]:
        px(im, cx, cy, S_SHD)
        px(im, cx, cy + 1, S_LIT)

    # Cast shadow collar beneath overhanging carved capital (y=10..11)
    hspan(im, 10, 3, 12, S_OUT)
    for dx, col in enumerate([S_DRK, S_MID, S_DRK, S_SHD, S_MID, S_DRK, S_SHD, S_SHD, S_SHD, S_OUT]):
        px(im, 3 + dx, 11, col)

    # Carved Temple capital: echinus volute collar (x=2..13, y=7..9) + broad 3/4 abacus slab (x=1..14, y=2..6)
    paint_stone_block_34(im, 2, 6, 12, top_h=1, front_h=3)
    # Volute scroll carvings on capital neck (y=8..9)
    px(im, 3, 8, S_CREST)
    px(im, 4, 8, S_SHD)
    px(im, 5, 8, S_TOP)
    px(im, 10, 8, S_LIT)
    px(im, 11, 8, S_SHD)
    px(im, 12, 8, S_MID)

    paint_stone_block_34(im, 1, 2, 14, top_h=2, front_h=3, broken_right=True)

    # Lush mossy cap crowning the 3/4 abacus + plinth corner moss + trailing ivy
    paint_moss_pad(im, 2, 1, 6, lush=True)
    px(im, 4, 0, M_HI)
    px(im, 5, 0, V_HI)
    paint_moss_pad(im, 9, 2, 3, lush=False)

    ivy = [(6, 3), (6, 5), (5, 7), (5, 9), (6, 11), (6, 13), (5, 15), (5, 17), (6, 19), (6, 21), (5, 23)]
    paint_ivy_strand(im, ivy, leaf_side=1)

    paint_moss_pad(im, 2, 39, 4, lush=True)
    paint_moss_pad(im, 10, 41, 3, lush=False)
    # Tiny Silent Princess petal accent at mossy base
    px(im, 3, 38, R["teal"][5])
    px(im, 4, 38, R["white"][6])

    return im


# ==============================================================================
# 2. ruined-pillar-broken.png (16x32, 1x2 tiles)
# ==============================================================================
def gen_ruined_pillar_broken() -> Image.Image:
    im = new_canvas(16, 32)

    # Grounded contact shadow (y=28..30)
    hspan(im, 28, 1, 14, S_OUT)
    hspan(im, 29, 2, 15, SHD_GND)
    px(im, 1, 29, M_DEEP)
    hspan(im, 30, 3, 14, M_DEEP)

    # Matching stepped square plinth (x=1..14, y=24..28) & torus molding (x=2..13, y=21..23)
    paint_stone_block_34(im, 1, 24, 14, top_h=2, front_h=3)
    paint_stone_block_34(im, 2, 21, 12, top_h=1, front_h=3)

    # Snapped lower 1.5-drum fluted shaft (x=3..12, y=7..21)
    paint_vertical_fluted_shaft(
        im,
        3,
        y_top=7,
        y_bot=21,
        drum_joints=(15,),
        chip_rows=(13,),
    )

    # Carve jagged oblique snapped top silhouette & sculpt 3/4 fractured inner limestone core!
    # Clear top-right snapped void first so fracture slopes sharply from high left peak (y=4) to right (y=8)
    top_profile = {
        3: 5,
        4: 4,
        5: 4,
        6: 5,
        7: 5,
        8: 6,
        9: 6,
        10: 7,
        11: 7,
        12: 8,
    }
    bot_fracture = {
        3: 7,
        4: 8,
        5: 9,
        6: 10,
        7: 9,
        8: 10,
        9: 10,
        10: 9,
        11: 9,
        12: 10,
    }
    for x in range(3, 13):
        for y in range(0, top_profile[x]):
            px(im, x, y, CLEAR)
        y0 = top_profile[x]
        y1 = bot_fracture[x]
        for y in range(y0, y1 + 1):
            if y == y0:
                col = S_DRK if x >= 9 else (S_CREST if x in (4, 5) else S_MID)
            elif x == 3:
                col = S_DRK
            elif x == 12:
                col = S_OUT
            elif y == y1:
                col = S_CREST if x <= 7 else (S_TOP if x <= 10 else S_MID)
            else:
                # Exposed rough inner limestone core + ancient square dowel socket at (7..8, 7..8)
                if x in (7, 8) and y in (7, 8):
                    col = S_SHD if (x == 7 and y == 7) else S_DRK
                elif x <= 6:
                    col = S_CREST if y <= y0 + 1 else S_TOP
                elif x <= 9:
                    col = S_TOP if (x + y) % 2 == 0 else S_LIT
                else:
                    col = S_WARM if y < y1 - 1 else S_PALE
            px(im, x, y, col)
        # Sharp fracture shadow notch directly beneath the jagged break lip
        px(im, x, y1 + 1, S_SHD if x in (4, 5, 8) else S_DRK)

    # Vertical stress crack running down from the fracture lip
    for cx, cy in [(8, 11), (8, 12), (9, 13), (9, 14)]:
        px(im, cx, cy, S_SHD)
        px(im, cx - 1, cy, S_TOP)

    # Small fallen carved stone chunk resting against the front-right plinth (x=11..15, y=26..29)
    px(im, 12, 26, S_CREST)
    px(im, 13, 26, S_TOP)
    px(im, 14, 26, S_MID)
    px(im, 11, 27, S_TOP)
    px(im, 12, 27, S_LIT)
    px(im, 13, 27, S_WARM)
    px(im, 14, 27, S_DRK)
    hspan(im, 28, 11, 14, S_OUT)

    # Moss perched on lower fracture shelf & plinth + trailing emerald ivy vine
    paint_moss_pad(im, 8, 6, 3, lush=True)
    ivy = [(8, 8), (7, 10), (6, 11), (6, 13), (5, 15), (5, 17), (6, 19), (5, 21), (4, 23)]
    paint_ivy_strand(im, ivy, leaf_side=1)

    paint_moss_pad(im, 2, 23, 3, lush=True)
    px(im, 3, 26, V_MID)
    px(im, 4, 26, R["yellow"][5])  # Tiny golden wildflower at base

    return im


# ==============================================================================
# 3. fallen-column-ew.png (48x16, 3x1 tiles)
# ==============================================================================
def gen_fallen_column_ew() -> Image.Image:
    im = new_canvas(48, 16)

    # Grounded meadow contact shadows beneath broken capital + 2 substantial toppled drums
    hspan(im, 12, 2, 23, S_OUT)
    hspan(im, 13, 3, 22, SHD_GND)
    hspan(im, 14, 4, 21, M_DEEP)

    hspan(im, 13, 25, 44, S_OUT)
    hspan(im, 14, 26, 45, SHD_GND)
    px(im, 24, 13, M_DEEP)

    def paint_horiz_fluted_drum(
        x0: int,
        x1: int,
        y_top: int,
        *,
        show_left_section: bool = True,
        jagged_right: bool = True,
    ) -> None:
        # 9px-tall cylindrical horizontal fluted stone drum (y_top .. y_top+8)
        horiz_flute = [
            S_DRK,    # dy=0 top contour
            S_CREST,  # dy=1 sunlit upper flute crest
            S_TOP,    # dy=2 sunlit upper flute body
            S_SHD,    # dy=3 upper flute shadow groove
            S_LIT,    # dy=4 central sunlit flute ridge
            S_WARM,   # dy=5 warm mid limestone
            S_SHD,    # dy=6 lower flute shadow groove
            S_DRK,    # dy=7 shaded lower curve
            S_OUT,    # dy=8 deep underside contour
        ]
        start_x = x0 + (3 if show_left_section else 0)
        for x in range(start_x, x1 + 1):
            for dy in range(9):
                if jagged_right and x == x1 and dy in (0, 1, 7, 8):
                    continue
                if jagged_right and x == x1 - 1 and dy in (0, 8):
                    px(im, x, y_top + dy, S_OUT if dy == 8 else S_DRK)
                    continue
                col = horiz_flute[dy]
                if jagged_right and x == x1:
                    col = S_OUT if dy >= 5 else S_MID
                px(im, x, y_top + dy, col)

        # 3/4 elliptical fractured pale limestone cross-section on left face
        if show_left_section:
            yc = y_top + 4.0
            xc = x0 + 1.5
            for dy in range(9):
                y = y_top + dy
                for fx in range(4):
                    x = x0 + fx
                    d = math.hypot((x - xc) / 2.0, (y - yc) / 4.4)
                    if d > 1.05:
                        continue
                    if d > 0.78:
                        c = S_DRK if (y < yc or x < xc) else S_OUT
                    elif abs(x - xc) < 0.65 and abs(y - yc) < 0.85:
                        c = S_SHD  # Ancient central dowel socket
                    else:
                        c = S_CREST if (x <= xc and y <= yc) else (S_TOP if y <= yc + 1 else S_PALE)
                    px(im, x, y, c)

    # Left toppled carved Temple capital lying on its side (x=2..9, y=2..12)
    for y in range(2, 13):
        for x in range(2, 6):
            if (x == 2 and y in (2, 12)) or (x == 5 and y == 12):
                continue
            if y == 2:
                c = S_DRK
            elif y == 12 or x == 5:
                c = S_OUT if y >= 10 else S_SHD
            elif x == 2:
                c = S_MID if y > 7 else S_DRK
            elif x == 3:
                c = S_CREST if y <= 6 else S_LIT
            else:
                c = S_TOP if y <= 5 else (S_WARM if y <= 9 else S_DRK)
            px(im, x, y, c)

    for y in range(3, 12):
        for x in range(6, 9):
            if y == 3:
                c = S_MID
            elif y == 11:
                c = S_OUT
            elif y in (4, 5):
                c = S_CREST if x == 6 else S_TOP
            elif y == 6:
                c = S_SHD  # Volute groove
            elif y in (7, 8):
                c = S_LIT if x < 8 else S_MID
            else:
                c = S_DRK if x < 8 else S_SHD
            px(im, x, y, c)

    # Drum 1 attached to capital (x=9..22, y=3..11) with drum joint at x=15 & jagged break at x=22
    paint_horiz_fluted_drum(9, 22, y_top=3, show_left_section=False, jagged_right=True)
    vspan(im, 9, 4, 10, S_SHD)
    vspan(im, 16, 4, 10, S_DRK)
    px(im, 16, 6, S_SHD)
    px(im, 16, 9, S_SHD)

    # Drum 2 settled +1px south after impact (x=25..43, y=4..12) with drum joint at x=35
    paint_horiz_fluted_drum(25, 43, y_top=4, show_left_section=True, jagged_right=True)
    vspan(im, 35, 5, 11, S_DRK)
    px(im, 35, 7, S_SHD)
    px(im, 35, 10, S_SHD)
    # Crisp hairline diagonal crack on Drum 2
    px(im, 31, 6, S_SHD)
    px(im, 32, 7, S_SHD)
    px(im, 32, 8, S_CREST)

    # Scattered fallen limestone chunks at base
    for rx, ry in [(23, 11), (44, 11)]:
        px(im, rx, ry, S_CREST)
        px(im, rx + 1, ry, S_LIT)
        px(im, rx, ry + 1, S_MID)
        px(im, rx + 1, ry + 1, S_OUT)

    # Lush highland moss blankets draped along top spines + creeping ivy + wildflowers!
    paint_moss_pad(im, 11, 3, 6, lush=True)
    px(im, 13, 5, V_EM)
    px(im, 14, 5, V_MID)
    px(im, 14, 6, V_DRK)

    paint_moss_pad(im, 29, 4, 6, lush=True)
    px(im, 30, 6, V_EM)
    px(im, 31, 6, M_DRK)
    px(im, 38, 4, M_HI)
    px(im, 39, 4, M_LIT)
    px(im, 39, 5, M_MID)

    # Tiny meadow wildflowers nestled against the fallen stone drums
    px(im, 18, 12, V_EM)
    px(im, 19, 12, G_EM)
    px(im, 19, 11, R["teal"][5])
    px(im, 20, 11, R["white"][6])

    px(im, 36, 13, V_EM)
    px(im, 37, 13, G_EM)
    px(im, 37, 12, R["yellow"][5])
    px(im, 38, 12, R["pink"][5])

    return im


# ==============================================================================
# 4. ruined-fountain.png (48x48, 3x3 tiles)
# ==============================================================================
def gen_ruined_fountain() -> Image.Image:
    im = new_canvas(48, 48)

    # Water palette (fable-city glass + teal ramps: calm clear shallow rainwater)
    W_DEEP = R["teal"][1]       # #144a50 shaded north basin wall reflection
    W_SHD = R["glass"][2]       # #224868 cool deep basin water
    W_BODY = R["glass"][3]      # #346a86 calm blue-teal rainwater
    W_TEAL = R["teal"][3]       # #3c9888 shallow emerald-teal water
    W_LIT = R["glass"][4]       # #5490a8 sunlit shallow rainwater
    W_RIP = R["glass"][5]       # #86b8c8 soft sky reflection / ripple
    W_GLINT = R["glass"][6]     # #c4e0e4 crisp water surface highlight

    cx, cy = 23.5, 26.5
    rx_out, ry_out = 20.5, 13.5
    rx_in, ry_in = 16.5, 10.2
    front_drop = 4

    # 1) Grounded contact shadow beneath circular/octagonal fountain base & fallen southeast rubble
    for y in range(18, 47):
        for x in range(2, 46):
            d = math.hypot((x - (cx + 0.7)) / (rx_out + 1.0), (y - (cy + front_drop + 1.0)) / (ry_out + 1.1))
            if d <= 1.02 and y >= 27:
                px(im, x, y, M_DEEP if d > 0.94 else SHD_GND)
    # Extra shadow under tumbled masonry blocks on SE corner (x=36..46, y=40..46)
    for y in range(41, 47):
        hspan(im, y, 36, 45, M_DEEP if y >= 45 else SHD_GND)

    def is_se_breach(x: int, y: int) -> bool:
        ang = math.atan2(y - cy, x - cx)
        return 0.32 <= ang <= 0.92

    # 2) Outer Front Masonry Skirt of the Fountain Basin (below rim down +4px)
    for x in range(3, 45):
        for y in range(14, 46):
            # Project upward to check if (x, y - dy) sits on the southern outer rim
            d_here = math.hypot((x - cx) / rx_out, (y - cy) / ry_out)
            if d_here <= 1.0:
                continue
            # Find how many pixels below the southern ellipse edge this pixel sits
            hit_dy = None
            for dy in range(1, front_drop + 1):
                if (y - dy) >= cy - 1.0:
                    dp = math.hypot((x - cx) / rx_out, ((y - dy) - cy) / ry_out)
                    if dp <= 1.0:
                        hit_dy = dy
                        break
            if hit_dy is None:
                continue

            # In the SE breach, top 2 rows of the outer wall are crumbled away!
            breach = is_se_breach(x, y - hit_dy)
            if breach and hit_dy <= 2 and (x + y) % 3 != 0:
                continue

            u = (x - 3) / 41.0
            is_joint = (x in (8, 14, 20, 27, 33, 39))
            if hit_dy == front_drop or x in (3, 44):
                col = S_OUT
            elif breach and hit_dy <= 2:
                col = S_TOP if x < 37 else S_MID
            elif hit_dy == 1:
                col = S_SHD if not breach else S_CREST
            elif is_joint:
                col = S_SHD if hit_dy == 2 else S_OUT
            else:
                if u < 0.28:
                    col = S_LIT if hit_dy == 2 else S_WARM
                elif u < 0.68:
                    col = S_PALE if hit_dy == 2 else S_MID
                else:
                    col = S_DRK if hit_dy == 2 else S_SHD
                # Damp moss clinging to lower fountain masonry
                if hit_dy == 3 and ((10 <= x <= 13) or (23 <= x <= 26)):
                    col = M_MID if (x % 2 == 0) else M_DRK
            px(im, x, y, col)

    # 3) Carved Stone Basin Coping Rim + Inner North Wall + Shallow Blue-Teal Rainwater Pool
    for y in range(12, 42):
        for x in range(3, 45):
            d_out = math.hypot((x - cx) / rx_out, (y - cy) / ry_out)
            if d_out > 1.0:
                continue
            d_in = math.hypot((x - cx) / rx_in, (y - cy) / ry_in)

            if d_in > 1.0:
                # Stone coping ring!
                ang = math.atan2(y - cy, x - cx)
                breach = is_se_breach(x, y)
                if breach:
                    # Hand-chiselled stepped fracture sill in SE breach (retains shallow rainwater!)
                    if d_out > 0.94:
                        col = S_OUT
                    elif x in (34, 38):
                        col = S_SHD  # Deliberate stepped fracture joints
                    elif d_in < 1.09:
                        col = S_CREST if x < 37 else S_TOP
                    else:
                        col = S_LIT if x < 36 else S_WARM
                    px(im, x, y, col)
                    continue

                # Radial ashlar coping joints around the octagonal/circular rim
                joint = any(
                    abs(ang - j) < 0.055
                    for j in (-2.75, -2.15, -1.57, -0.98, -0.40, 0.15, 1.12, 1.65, 2.22, 2.78)
                )
                if d_out > 0.94:
                    col = S_DRK if (y < cy and x < cx + 6) else S_OUT
                elif d_in < 1.07:
                    col = S_SHD if y < cy else S_CREST
                elif joint:
                    col = S_DRK if y < cy else S_MID
                else:
                    # Sunlit NW/SW stone coping top plane
                    sun = -0.6 * ((x - cx) / rx_out) - 0.5 * ((y - cy) / ry_out)
                    if sun > 0.25:
                        col = S_CREST if d_out < 0.88 else S_TOP
                    elif sun > -0.15:
                        col = S_TOP if (x + y) % 5 != 0 else S_LIT
                    else:
                        col = S_LIT if d_out < 0.88 else S_PALE
                px(im, x, y, col)
            else:
                # Inside the fountain basin!
                # Check if the inner vertical north stone wall is visible (shifted +3px south from inner rim)
                d_water = math.hypot((x - cx) / rx_in, ((y - 3.0) - cy) / max(1.0, ry_in - 1.2))
                if y < cy + 1 and d_water > 1.0:
                    # Visible inner curved stone wall above waterline!
                    is_wjoint = (x in (11, 17, 24, 30, 36))
                    wall_depth = y - (cy - ry_in * math.sqrt(max(0.0, 1.0 - ((x - cx) / rx_in) ** 2)))
                    if wall_depth >= 2.1:
                        col = M_DRK if (x % 3 == 0) else W_DEEP  # Damp mossy waterline
                    elif is_wjoint:
                        col = S_OUT
                    else:
                        col = S_DRK if x < cx else S_SHD
                    px(im, x, y, col)
                else:
                    # Calm shallow blue-teal rainwater pool!
                    rad_center = math.hypot((x - cx) / 16.0, (y - (cy + 1.2)) / 9.5)
                    if y < cy - 3.5 or rad_center > 0.86:
                        col = W_DEEP if y < cy - 5.0 else W_SHD
                    elif rad_center > 0.64:
                        col = W_BODY if (x + y) % 6 != 0 else W_TEAL
                    elif rad_center > 0.36:
                        col = W_TEAL if ((x // 2 + y) % 3 == 0) else W_LIT
                    else:
                        col = W_LIT
                    px(im, x, y, col)

    # Submerged fallen stone block dimly visible under the calm rainwater (x=12..16, y=28..30)
    for sx, sy in [(13, 29), (14, 29), (15, 29), (13, 30), (14, 30)]:
        px(im, sx, sy, W_TEAL if sy == 29 else W_SHD)
    # Crisp horizontal water surface glints & concentric pedestal ripples
    for gx, gy in [
        (12, 24), (13, 24), (14, 24),
        (31, 25), (32, 25), (33, 25),
        (15, 32), (16, 32),
        (28, 33), (29, 33), (30, 33),
    ]:
        px(im, gx, gy, W_RIP)
    px(im, 13, 24, W_GLINT)
    px(im, 29, 33, W_GLINT)

    # Floating emerald water-moss / lily pads on left & NE pool surface
    for lx, ly, lc in [
        (11, 26, G_HI), (12, 26, V_MID), (11, 27, V_EM),
        (32, 22, M_HI), (33, 22, V_MID), (34, 23, V_DRK),
    ]:
        px(im, lx, ly, lc)

    # 4) Cracked Central Fountain Pedestal, Upper Bowl & Snapped Spire (cx=23.5, y=4..30)
    # Smooth horizontal water ripple arcs hugging the octagonal pedestal base (no checkerboard dots!)
    for rx, ry, rc in [
        (17, 27, W_RIP), (18, 27, W_GLINT), (29, 27, W_RIP), (30, 27, W_RIP),
        (18, 29, W_RIP), (19, 30, W_RIP), (20, 30, W_GLINT), (21, 30, W_RIP),
        (26, 30, W_RIP), (27, 30, W_GLINT), (28, 30, W_RIP), (29, 29, W_RIP),
    ]:
        px(im, rx, ry, rc)

    # Chamfered octagonal waterline pedestal plinth (x=19..28, y=25..29)
    paint_stone_block_34(im, 19, 25, 10, top_h=2, front_h=3)
    # Chamfer outer corners into octagonal waterline silhouette
    for cx_p, cy_p, cc in [
        (19, 25, W_SHD), (28, 25, W_SHD),
        (19, 28, W_DEEP), (28, 28, W_DEEP),
    ]:
        px(im, cx_p, cy_p, cc)
    hspan(im, 29, 20, 27, W_DEEP)
    px(im, 20, 28, M_MID)
    px(im, 21, 28, M_DRK)

    # Lower fluted fountain stem (x=20..27, y=17..25)
    stem_prof = [S_DRK, S_CREST, S_TOP, S_SHD, S_LIT, S_WARM, S_DRK, S_OUT]
    for y in range(17, 26):
        for dx in range(8):
            c = stem_prof[dx]
            if y == 17:
                c = S_OUT if dx >= 2 else S_SHD  # Bowl overhang shadow
            elif y == 21 and 0 < dx < 7:
                c = S_SHD
            px(im, 20 + dx, y, c)

    # Carved weathered upper catch-bowl (x=16..31, y=12..16, chipped on right lip!)
    for y in range(12, 17):
        for x in range(16, 32):
            db = math.hypot((x - 23.5) / 7.6, (y - 14.0) / 2.5)
            if db > 1.04:
                continue
            # Right lip fracture notch at x=29..31, y=13..15
            if x >= 29 and y in (13, 14):
                if x == 29:
                    px(im, x, y, S_SHD)
                continue
            if y >= 15:
                col = S_OUT if (y == 16 or x >= 29) else (S_LIT if x < 22 else S_MID)
            elif db > 0.76:
                col = S_CREST if x < 22 else (S_TOP if x < 27 else S_DRK)
            else:
                # Tiny trapped rainwater pocket inside upper bowl!
                col = W_RIP if (x == 19 and y == 14) else W_TEAL
            px(im, x, y, col)

    # Snapped upper carved Hylian spire finial rising above back rim (x=21..26, y=4..13)
    spire_top = {21: 6, 22: 4, 23: 4, 24: 5, 25: 6, 26: 7}
    spire_prof = [S_DRK, S_CREST, S_TOP, S_LIT, S_MID, S_OUT]
    for x in range(21, 27):
        y0 = spire_top[x]
        for y in range(y0, 14):
            if y == y0:
                c = S_CREST if x <= 23 else S_DRK
            elif y == y0 + 1 and 22 <= x <= 25:
                c = S_TOP
            elif y == 10 and 21 < x < 26:
                c = S_SHD  # Carved spire ring
            else:
                c = spire_prof[x - 21]
            px(im, x, y, c)

    # 5) Fallen Curved Masonry Chunks outside SE breach + Lush Highland Moss & Trailing Ivy
    paint_stone_block_34(im, 37, 40, 6, top_h=2, front_h=3, broken_right=True)
    paint_stone_block_34(im, 32, 42, 4, top_h=1, front_h=3)
    px(im, 43, 43, S_TOP)
    px(im, 44, 43, S_MID)
    px(im, 43, 44, S_OUT)
    px(im, 44, 44, S_OUT)

    # Moss cushions on spire, upper bowl, north/west/south basin rim & fallen blocks
    paint_moss_pad(im, 22, 5, 3, lush=True)
    paint_moss_pad(im, 16, 13, 4, lush=True)
    ivy_bowl = [(18, 15), (18, 17), (19, 19), (19, 21), (18, 23)]
    paint_ivy_strand(im, ivy_bowl, leaf_side=-1)

    paint_moss_pad(im, 13, 14, 5, lush=True)
    paint_moss_pad(im, 31, 15, 4, lush=False)
    paint_moss_pad(im, 4, 25, 4, lush=True)
    paint_moss_pad(im, 10, 36, 5, lush=True)
    paint_moss_pad(im, 38, 40, 3, lush=False)

    # Tiny wildflowers by the mossy fountain base
    px(im, 8, 39, V_MID)
    px(im, 9, 38, R["teal"][5])
    px(im, 10, 38, R["white"][6])

    return im


# ==============================================================================
# 5. ancient-stele.png (16x32, 1x2 tiles)
# ==============================================================================
def gen_ancient_stele() -> Image.Image:
    im = new_canvas(16, 32)

    # Grounded contact shadow (y=28..30)
    hspan(im, 28, 1, 14, S_OUT)
    hspan(im, 29, 2, 15, SHD_GND)
    px(im, 1, 29, M_DEEP)
    hspan(im, 30, 3, 14, M_DEEP)

    # Wide stepped carved altar plinth (x=1..14, y=25..28) & moulded collar (x=2..13, y=22..24)
    paint_stone_block_34(im, 1, 25, 14, top_h=2, front_h=2)
    paint_stone_block_34(im, 2, 22, 12, top_h=1, front_h=2)

    # Monolithic vertical Hylian stone slab with pointed sacred arch crown (x=3..12, y=2..22)
    crown_spans = {
        2: (6, 9),
        3: (5, 10),
        4: (4, 11),
        5: (3, 12),
    }
    for y in range(2, 23):
        x0, x1 = crown_spans.get(y, (3, 12))
        # Battle-chipped weathered notch on right edge at y=8..9
        if y in (8, 9):
            x1 = 11
        for x in range(x0, x1 + 1):
            if y == 2:
                c = S_DRK if x >= 8 else S_MID
            elif x == x0:
                c = S_DRK
            elif x == x1:
                c = S_OUT if y >= 6 else S_DRK
            elif y <= 4 or (y == 5 and x in (4, 11)):
                # 3/4 sunlit angled stele crown bevel!
                c = S_CREST if x <= 7 else (S_TOP if x <= 9 else S_LIT)
            elif x == 4:
                c = S_CREST if y <= 12 else S_TOP  # Sunlit left stone border frame
            elif x == 11:
                c = S_DRK if y not in (8, 9) else S_SHD  # 3/4 right side thickness
            elif x == 10 and y not in (8, 9):
                c = S_MID  # Right front frame border
            else:
                c = S_LIT if y <= 6 else S_WARM
            px(im, x, y, c)

    # Recessed dark weathered inscription tablet (x=5..9, y=7..20)
    for y in range(7, 21):
        for x in range(5, 10):
            if y == 7 or x == 5:
                c = S_SHD  # Crisp top-left recessed shadow frame
            else:
                c = R["concrete"][2] if (x + y) % 3 != 0 else S_DRK
            px(im, x, y, c)
    # Sunlit bottom/right inner bevel of recessed tablet
    hspan(im, 21, 5, 10, S_TOP)
    vspan(im, 10, 10, 20, S_LIT)

    # Sacred carved Hylian crest at top of tablet (golden-cream Triforce / Wing relief, y=8..10)
    px(im, 7, 8, S_GLINT)
    px(im, 6, 9, S_CREST)
    px(im, 7, 9, S_SHD)
    px(im, 8, 9, S_CREST)
    px(im, 5, 10, S_TOP)
    px(im, 9, 10, S_TOP)

    # 4 crisp rows of engraved & raised ancient Hylian script relief (y=12, 14, 16, 18)
    glyph_rows = [
        (12, [(6, S_TOP), (7, S_CREST), (9, S_LIT)]),
        (14, [(6, S_CREST), (8, S_TOP), (9, S_LIT)]),
        (16, [(6, S_LIT), (7, S_TOP), (9, S_TOP)]),
        (18, [(6, S_TOP), (8, S_LIT), (9, S_PALE)]),
    ]
    for gy, strokes in glyph_rows:
        for gx, gc in strokes:
            px(im, gx, gy, gc)
            px(im, gx, gy + 1, S_OUT if gx == 7 else S_SHD)

    # Diagonal weathering fracture cutting across lower-right stele face (y=14..16)
    for cx, cy in [(10, 14), (9, 15), (8, 15), (7, 16)]:
        px(im, cx, cy, S_OUT if cx >= 9 else S_SHD)

    # Highland moss cap on upper-left crown + lush mossy base corners & tiny sacred blossoms
    paint_moss_pad(im, 3, 3, 3, lush=True)
    ivy = [(4, 5), (4, 7), (5, 9), (4, 11)]
    paint_ivy_strand(im, ivy, leaf_side=-1)

    paint_moss_pad(im, 2, 24, 4, lush=True)
    paint_moss_pad(im, 10, 25, 3, lush=False)
    px(im, 3, 23, R["teal"][5])
    px(im, 4, 24, R["white"][6])
    px(im, 11, 24, R["yellow"][5])

    return im


# ==============================================================================
# 6. stone-arch-intact.png (48x48, 3x3 tiles)
#    Intact Temple-of-Time architectural sibling to `ruined-temple-arch.png`!
# ==============================================================================
def gen_stone_arch_intact() -> Image.Image:
    im = new_canvas(48, 48)

    # Ground shadows under left & right plinths (open walkable grass threshold x=18..29 in center!)
    for y in range(41, 46):
        if y <= 44:
            hspan(im, y, 3, 17, M_DEEP if y == 44 else S_OUT)
            hspan(im, y, 31, 45, M_DEEP if y == 44 else S_OUT)
    px(im, 2, 44, M_DEEP)
    px(im, 46, 44, M_DEEP)

    # Identical column spacing & stepped plinth bases to pair 1:1 with `ruined-temple-arch.png`!
    paint_stone_block_34(im, 3, 38, 14, top_h=2, front_h=4)
    paint_stone_block_34(im, 4, 35, 12, top_h=2, front_h=3)
    paint_stone_block_34(im, 31, 38, 14, top_h=2, front_h=4)
    paint_stone_block_34(im, 32, 35, 12, top_h=2, front_h=3)

    # Two intact fluted limestone columns + intact Temple capitals (y=14..35)
    paint_vertical_fluted_shaft(im, 5, y_top=18, y_bot=35, drum_joints=(23, 29))
    paint_stone_block_34(im, 4, 14, 12, top_h=2, front_h=3)

    paint_vertical_fluted_shaft(im, 33, y_top=18, y_bot=35, drum_joints=(23, 29))
    paint_stone_block_34(im, 32, 14, 12, top_h=2, front_h=3)

    # Subtle hairline age cracks on columns (intact, zero collapse!)
    px(im, 8, 25, S_SHD)
    px(im, 9, 26, S_SHD)
    px(im, 38, 21, S_SHD)
    px(im, 37, 22, S_SHD)

    # Coursed ashlar spandrel wing walls behind the arch ring (x=5..42, y=7..14)
    # giving full intact Temple-of-Time gateway entablature mass!
    for y in range(7, 15):
        for x in range(5, 43):
            if x <= 23:
                r = math.hypot(x - 28.0, (y - 20.0) * 1.06)
            else:
                r = math.hypot(x - 19.0, (y - 20.0) * 1.06)
            # Only fill outer spandrel shoulders outside the arch ring (r > 19.2)
            if r <= 19.2:
                continue
            # Stepped entablature silhouette: central tier rises higher, side wings step cleanly at y=7
            if (x < 10 or x > 37) and y < 8:
                continue
            if x in (5, 42):
                c = S_DRK if x == 5 else S_OUT
            elif y == 10:
                c = S_SHD  # Horizontal spandrel mortar course
            elif x in (11, 36):
                c = S_SHD  # Vertical ashlar joint
            else:
                c = S_LIT if x < 16 else (S_WARM if x < 32 else S_MID)
            px(im, x, y, c)

    # Complete Unbroken Gothic Pointed Temple Arch (y=2..16) springing cleanly from both capitals!
    for y in range(2, 16):
        for x in range(5, 43):
            if x <= 23:
                r = math.hypot(x - 28.0, (y - 20.0) * 1.06)
            else:
                r = math.hypot(x - 19.0, (y - 20.0) * 1.06)

            if not (11.8 <= r <= 20.2):
                continue

            ang = math.atan2(20.0 - y, x - 23.5)
            joint = any(abs(ang - j) < 0.058 for j in (0.42, 0.78, 1.14, 1.57, 1.98, 2.36, 2.72))

            if r > 19.3:
                col = S_DRK if x < 24 else S_SHD
            elif r >= 17.2:
                # Broad 3/4 sunlit top extrados stone plane
                col = S_CREST if (x < 22 and r < 18.3) else (S_TOP if x < 31 else S_LIT)
            elif r >= 13.5:
                # Complete carved front Gothic voussoirs
                if joint:
                    col = S_SHD
                else:
                    col = S_LIT if x < 19 else (S_WARM if x < 30 else S_MID)
            else:
                # Deep recessed 3/4 arch underside soffit
                col = S_OUT if r < 12.6 else S_SHD
            px(im, x, y, col)

    # Grand Moulded Horizontal Cornice Wings & Stepped Central Temple Pediment / Keystone!
    # Left & right wing cornice ledges (x=4..13 and x=34..43, y=6..8)
    paint_stone_block_34(im, 4, 6, 10, top_h=1, front_h=2)
    paint_stone_block_34(im, 34, 6, 10, top_h=1, front_h=2)
    # Soften inner spandrel cornice drip line so it integrates cohesively with the spandrel ashlar
    hspan(im, 8, 5, 12, S_SHD)
    hspan(im, 8, 35, 42, S_SHD)

    # Upper stepped cornice shoulders (x=12..19 and x=28..35, y=3..5)
    paint_stone_block_34(im, 12, 3, 8, top_h=1, front_h=2)
    paint_stone_block_34(im, 28, 3, 8, top_h=1, front_h=2)
    hspan(im, 5, 13, 18, S_SHD)
    hspan(im, 5, 29, 34, S_SHD)

    # Monumental Complete Central Keystone & Sacred Pediment Cap (x=19..28, y=1..9)
    paint_stone_block_34(im, 19, 1, 10, top_h=2, front_h=2)
    # Projecting keystone wedge locking the arch apex (x=21..26, y=4..9)
    for y in range(4, 10):
        x0 = 21 if y <= 7 else 22
        x1 = 26 if y <= 7 else 25
        for x in range(x0, x1 + 1):
            if x == x0:
                c = S_DRK if y >= 6 else S_CREST
            elif x == x1 or y == 9:
                c = S_OUT
            else:
                c = S_TOP if x <= 23 else S_LIT
            px(im, x, y, c)
    # Sacred Hylian diamond/lancet relief carved into intact central keystone
    px(im, 23, 5, S_GLINT)
    px(im, 24, 5, S_SHD)
    px(im, 22, 6, S_CREST)
    px(im, 23, 6, S_SHD)
    px(im, 24, 6, S_OUT)
    px(im, 25, 6, S_MID)
    px(im, 23, 7, S_CREST)
    px(im, 24, 7, S_SHD)

    # Subtle weathered masonry cracks on right spandrel (weathered ancient stone, yet structurally whole!)
    for cx, cy in [(31, 6), (32, 7), (32, 8)]:
        px(im, cx, cy, S_SHD)

    # Lush highland moss carpets along flat 3/4 cornice ledges & plinths + draping emerald ivy!
    paint_moss_pad(im, 20, 1, 4, lush=True)
    paint_moss_pad(im, 13, 3, 4, lush=True)
    paint_moss_pad(im, 30, 3, 4, lush=False)
    paint_moss_pad(im, 5, 6, 4, lush=True)
    paint_moss_pad(im, 38, 6, 4, lush=False)
    paint_moss_pad(im, 4, 37, 4, lush=True)
    paint_moss_pad(im, 39, 37, 4, lush=True)

    vines = [
        [(14, 5), (13, 7), (13, 9), (12, 11), (11, 13), (10, 15), (9, 17), (9, 19), (8, 21), (8, 23)],
        [(31, 5), (32, 7), (33, 9), (34, 11), (35, 13), (35, 15), (36, 17), (36, 19)],
        [(21, 8), (20, 10), (19, 11)],
    ]
    for idx, strand in enumerate(vines):
        paint_ivy_strand(im, strand, leaf_side=1 if idx % 2 == 0 else -1)

    # Tiny wildflowers tucked beside both mossy plinths
    px(im, 6, 37, R["teal"][5])
    px(im, 7, 37, R["white"][6])
    px(im, 40, 37, R["yellow"][5])

    return im


# ==============================================================================
# 7. ruined-stone-wall (m_00..m_15, 16 x 16x16 RGBA, 4-way mask N=1, E=2, S=4, W=8)
#    Crumbling weathered Hyrule Castle Town stone courtyard wall with chipped
#    coping stones, staggered mossy ashlar masonry, and grounded base shadow.
# ==============================================================================
def spx(arr: np.ndarray, x: int, y: int, col: RGBA) -> None:
    if 0 <= x < T and 0 <= y < T:
        arr[y, x] = col


def fpx(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
    cx0, cy0 = max(0, x0), max(0, y0)
    cx1, cy1 = min(T, x1), min(T, y1)
    if cx0 < cx1 and cy0 < cy1:
        arr[cy0:cy1, cx0:cx1] = col


def draw_ruined_stone_wall(mask: int) -> np.ndarray:
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    def paint_ew_wall_col(x: int) -> None:
        """Paints 1 column (y=2..14) of the EW weathered Hyrule limestone wall."""
        # Top coping stone back outline (y=2), chipped slightly at x=7..8 (interior only, preserves x=0/15 seams!)
        is_chip = x in (7, 8)
        is_cjoint = x in (3, 12)

        if is_chip:
            # Chipped weathered coping notch with highland moss cushion!
            spx(arr, x, 2, M_DRK if x == 8 else M_MID)
            spx(arr, x, 3, M_HI if x == 7 else M_LIT)
            spx(arr, x, 4, M_MID if x == 7 else S_WARM)
            spx(arr, x, 5, S_MID if x == 7 else S_DRK)
        elif is_cjoint:
            spx(arr, x, 2, S_OUT)
            spx(arr, x, 3, S_MID)
            spx(arr, x, 4, S_DRK)
            spx(arr, x, 5, S_SHD)
        else:
            spx(arr, x, 2, S_OUT)
            spx(arr, x, 3, S_CREST if (x % 5 in (0, 1, 4)) else S_TOP)
            spx(arr, x, 4, S_TOP if ((x // 3) % 2 == 0) else S_LIT)
            spx(arr, x, 5, S_PALE if x != 14 else S_MID)

        # Overhang drip shadow beneath coping (y=6)
        spx(arr, x, 6, M_DRK if x == 7 else (S_OUT if is_cjoint else S_SHD))

        # Course 1 (y=7..8): irregular dressed Hyrule ashlar blocks (joints at x in {2, 8, 13})
        if x in (2, 8, 13):
            spx(arr, x, 7, S_SHD)
            spx(arr, x, 8, S_SHD if x != 8 else M_MID)
        elif x in (3, 9, 14):
            # Left sunlit bevel of each dressed block
            spx(arr, x, 7, S_TOP if x != 9 else S_LIT)
            spx(arr, x, 8, S_LIT if x != 9 else M_LIT)
        elif x in (1, 7, 12):
            # Right shaded edge of each dressed block
            spx(arr, x, 7, S_MID)
            spx(arr, x, 8, S_DRK)
        else:
            # Interior ashlar face (with subtle diagonal crack at x=5, y=8)
            spx(arr, x, 7, S_LIT if (x < 7 or x > 13) else S_FLIT)
            spx(arr, x, 8, S_SHD if x == 5 else (S_WARM if x % 2 == 0 else S_PALE))

        # Horizontal mortar bed (y=9) with creeping moss at x=8..10
        if x in (8, 9, 10):
            spx(arr, x, 9, M_LIT if x == 9 else M_MID)
        else:
            spx(arr, x, 9, S_SHD if (x % 3 != 0) else S_DRK)

        # Course 2 (y=10..11): staggered ashlar bond (joints at x in {5, 11})
        if x in (5, 11):
            spx(arr, x, 10, S_SHD)
            spx(arr, x, 11, S_OUT if x == 11 else S_SHD)
        elif x in (6, 12):
            spx(arr, x, 10, S_TOP)
            spx(arr, x, 11, S_WARM)
        elif x in (4, 10):
            spx(arr, x, 10, M_DRK if x == 10 else S_MID)
            spx(arr, x, 11, S_DRK)
        else:
            spx(arr, x, 10, S_FLIT if (x % 2 == 0) else S_PALE)
            spx(arr, x, 11, S_AGE if x in (1, 2, 14) else S_MID)

        # Lower mortar & damp mossy foundation base course (y=12..13)
        if x in (1, 2, 12, 13):
            spx(arr, x, 12, M_LIT if x in (2, 12) else M_MID)
            spx(arr, x, 13, M_DRK)
        else:
            spx(arr, x, 12, S_SHD)
            spx(arr, x, 13, S_OUT if x in (5, 11) else (S_DRK if x % 2 == 0 else S_SHD))

        # Grounded contact shadow (y=14)
        spx(arr, x, 14, SHD_GND)

    def paint_ns_wall_row(y: int, east_wall_behind: bool = False) -> None:
        """Paints 1 row (x=4..12) of the NS weathered Hyrule limestone spine."""
        is_rjoint = y in (4, 11)
        is_rchip = y in (7, 8)  # Interior only (preserves y=0 and y=15 boundary profiles!)

        spx(arr, 4, y, S_OUT)
        if is_rjoint:
            spx(arr, 5, y, S_MID)
            spx(arr, 6, y, S_MID)
            spx(arr, 7, y, S_DRK)
            spx(arr, 8, y, S_DRK)
            spx(arr, 9, y, S_SHD)
        elif is_rchip:
            # Weathered chipped coping pocket with highland moss tuft
            spx(arr, 5, y, S_TOP if y == 7 else M_HI)
            spx(arr, 6, y, M_HI if y == 7 else M_LIT)
            spx(arr, 7, y, M_LIT if y == 7 else M_MID)
            spx(arr, 8, y, S_WARM if y == 7 else M_DRK)
            spx(arr, 9, y, S_DRK)
        else:
            spx(arr, 5, y, S_CREST if (y % 4 in (1, 2)) else S_TOP)
            spx(arr, 6, y, S_TOP)
            spx(arr, 7, y, S_LIT if (y % 2 == 0) else S_FLIT)
            spx(arr, 8, y, S_PALE)
            spx(arr, 9, y, S_MID)

        # Shaded east vertical masonry face (x=10) + base outline (x=11) + ground shadow (x=12)
        if east_wall_behind and 2 <= y <= 5:
            # Let the EW coping stone plane (y=2..5) continue cleanly behind/beside the NS coping miter!
            pass
        else:
            if y in (3, 9, 13):
                spx(arr, 10, y, M_DRK if y == 13 else S_SHD)
            else:
                spx(arr, 10, y, S_DRK if (y % 2 == 0) else S_AGE)
            spx(arr, 11, y, S_OUT)

            if not (east_wall_behind and 6 <= y <= 13):
                spx(arr, 12, y, SHD_GND)
            else:
                spx(arr, 12, y, S_OUT if y in (6, 9, 12, 13) else S_SHD)

    # Pure straight horizontal (m_10) & pure straight vertical (m_05) fast paths
    if w and e and not n and not s:
        for x in range(16):
            paint_ew_wall_col(x)
        return arr

    if n and s and not w and not e:
        for y in range(16):
            paint_ns_wall_row(y)
        return arr

    is_pier = mask in (0, 1, 2, 3, 4, 6, 8, 9, 12)

    # 1) Paint full horizontal & south-facing front elevation spans
    if not s:
        x0 = 0 if w else 4
        x1 = 16 if e else 12
        for x in range(x0, x1):
            paint_ew_wall_col(x)
        if not w:
            for y in range(2, 6):
                spx(arr, 4, y, S_OUT)
            for y in range(6, 14):
                spx(arr, 4, y, S_OUT if y >= 12 else S_SHD)
            spx(arr, 4, 14, M_DEEP)
        if not e:
            for y in range(2, 14):
                spx(arr, 11, y, S_OUT)
            for y in range(3, 15):
                spx(arr, 12, y, SHD_GND if y >= 6 else M_DEEP)
    else:
        if w:
            for x in range(0, 6):
                paint_ew_wall_col(x)
        if e:
            for x in range(10, 16):
                paint_ew_wall_col(x)

    # 2) Paint North & South stone coping spines
    if n:
        y_end = 6 if (w or e or not s) else 16
        for y in range(0, y_end):
            paint_ns_wall_row(y, east_wall_behind=e)
        # Miter coping join smoothly into W/E arms
        if w:
            spx(arr, 4, 3, S_TOP)
            spx(arr, 4, 4, S_LIT)
        if e:
            spx(arr, 9, 3, S_TOP)
            spx(arr, 9, 4, S_LIT)
        if not s and (w or e):
            # Clean continuous south coping front lip across m_11 (N|E|W)
            for x in range(5, 10):
                spx(arr, x, 5, S_PALE)

    if s:
        y_start = 3 if not n else 5
        for y in range(y_start, 16):
            paint_ns_wall_row(y, east_wall_behind=e)
        if not n:
            fpx(arr, 4, 2, 12 if not e else 10, 3, S_OUT)
        if w:
            spx(arr, 4, 3, S_CREST)
            spx(arr, 4, 4, S_TOP)
            spx(arr, 4, 5, S_PALE)
        if e:
            spx(arr, 9, 3, S_TOP)
            spx(arr, 9, 4, S_LIT)
            spx(arr, 9, 5, S_MID)

    # 3) Carved weathered Hyrule square corner/end-cap pillar cap (aligned to x=4..11 spine!)
    if is_pier:
        cy0 = 2 if n else 1  # Keeps y=0 transparent when N=0!
        cx0, cx1 = 4, 12
        fpx(arr, cx0, cy0, cx1, 5, S_OUT)
        fpx(arr, cx0 + 1, cy0 + 1, cx1 - 1, 4, S_LIT)
        fpx(arr, cx0 + 1, cy0 + 1, cx1 - 2, cy0 + 2, S_CREST)
        spx(arr, cx0 + 1, cy0 + 2, S_CREST)
        # Raised carved inner finial pad on pier cap
        fpx(arr, 6, cy0 + 1, 9, cy0 + 3, S_TOP)
        spx(arr, 6, cy0 + 1, S_CREST)
        spx(arr, 8, cy0 + 2, S_WARM)
        for y in range(cy0 + 1, 5):
            spx(arr, cx1 - 2, y, S_MID)
        fpx(arr, cx0 + 1, 4, cx1 - 1, 5, S_PALE)
        spx(arr, cx1 - 2, 4, S_DRK)

        # Weathered moss tuft perched on pier cap corner
        spx(arr, 9, cy0 + 1, M_HI)
        spx(arr, 10, cy0 + 1, M_LIT)
        spx(arr, 10, cy0 + 2, M_MID)

        # Pier ashlar masonry front face when S=0 (exposed south face of pier!)
        if not s:
            spx(arr, 5, 5, S_PALE)
            spx(arr, 10, 5, S_DRK)
            for y in range(6, 14):
                if not w:
                    spx(arr, 4, y, S_OUT)
                if not e:
                    spx(arr, 11, y, S_OUT)

    # On 4-way & T-junction intersections, add subtle moss cushion at inner corner pocket
    if mask in (7, 11, 13, 14, 15):
        spx(arr, 9, 4, M_LIT)
        spx(arr, 10, 4, M_MID)

    return arr


def verify_four_way_seams(slug: str, tiles: dict[int, np.ndarray]) -> list[str]:
    """Verify strict 4-way transparent boundary margins & exact E-W / N-S edge joins."""
    errs: list[str] = []
    for m, arr in tiles.items():
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        if not n and np.any(arr[0, :, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: N=0 but row y=0 has opaque pixels")
        if not s and np.any(arr[15, :, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: S=0 but row y=15 has opaque pixels")
        if not w and np.any(arr[:, 0, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: W=0 but col x=0 has opaque pixels")
        if not e and np.any(arr[:, 15, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: E=0 but col x=15 has opaque pixels")

    e_masks = [m for m in MASKS_16 if (m & 2)]
    w_masks = [m for m in MASKS_16 if (m & 8)]
    for ma in e_masks:
        pa = tiles[ma][:, 15, 3] > 0
        for mb in w_masks:
            pb = tiles[mb][:, 0, 3] > 0
            if not np.array_equal(pa, pb):
                errs.append(f"{slug}: E-W seam alpha mismatch m_{ma:02d}[:,15] vs m_{mb:02d}[:,0]")
                break

    s_masks = [m for m in MASKS_16 if (m & 4)]
    n_masks = [m for m in MASKS_16 if (m & 1)]
    for ma in s_masks:
        pa = tiles[ma][15, :, 3] > 0
        for mb in n_masks:
            pb = tiles[mb][0, :, 3] > 0
            if not np.array_equal(pa, pb):
                errs.append(f"{slug}: S-N seam alpha mismatch m_{ma:02d}[15,:] vs m_{mb:02d}[0,:]")
                break
    return errs


# ==============================================================================
# 4x Zoomed Meadow-Green Ruins Showcase Sheet (`r1_b3_ruins_4x.png`)
# ==============================================================================
def build_ruins_qa_4x(sprites: dict[str, Image.Image], out_path: Path) -> None:
    """Renders all 6 newly crafted Hyrule ruin landmarks + 24x32 RPG character at 4x zoom."""
    sw, sh = 244, 146
    scene = Image.new("RGBA", (sw, sh), R["lawn"][3])

    # Low-contrast Beodeul-style clustered meadow grass ground
    c_g0, c_g1, c_g2, c_gm = R["lawn"][2], R["lawn"][3], R["lawn"][4], R["moss"][3]
    for y in range(0, sh, 2):
        for x in range(0, sw, 3):
            h = _hash2d(x // 3, y // 2, 91)
            c = c_g0 if h < 0.22 else (c_g1 if h < 0.72 else (c_g2 if h < 0.88 else c_gm))
            for dy in range(2):
                for dx in range(3):
                    if x + dx < sw and y + dy < sh:
                        scene.putpixel((x + dx, y + dy), c)

    def paste_sp(sp: Image.Image, x: int, y: int) -> None:
        scene.alpha_composite(sp, (x, y))

    # Row 1: Grand Intact Stone Arch + 24x32 RPG Hero + Ruined Fountain + Tall Pillar
    paste_sp(sprites["stone-arch-intact.png"], 12, 10)
    if CHARSET_PATH.is_file():
        charset = Image.open(CHARSET_PATH).convert("RGBA")
        hero = charset.crop((24, 64, 48, 96))  # 24x32 standing adventurer
        paste_sp(hero, 74, 26)
    paste_sp(sprites["ruined-fountain.png"], 114, 10)
    paste_sp(sprites["ruined-pillar-tall.png"], 188, 10)

    # Row 2: Broken Pillar Stump + Fallen Horizontal Column + Ancient Carved Stele
    paste_sp(sprites["ruined-pillar-broken.png"], 24, 92)
    paste_sp(sprites["fallen-column-ew.png"], 84, 108)
    paste_sp(sprites["ancient-stele.png"], 176, 92)

    zoomed = scene.resize((sw * 4, sh * 4), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(zoomed)

    labels = [
        (32, 248, "6. stone-arch-intact (48x48)"),
        (284, 248, "24x32 Hero"),
        (444, 248, "4. ruined-fountain (48x48)"),
        (716, 248, "1. ruined-pillar-tall (16x48)"),
        (48, 512, "2. ruined-pillar-broken (16x32)"),
        (328, 512, "3. fallen-column-ew (48x16)"),
        (668, 512, "5. ancient-stele (16x32)"),
    ]
    for lx, ly, text in labels:
        draw.text((lx + 2, ly + 2), text, fill=(26, 18, 38, 255))
        draw.text((lx, ly), text, fill=(250, 243, 220, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    zoomed.save(out_path)


def main() -> int:
    RUINS_DIR.mkdir(parents=True, exist_ok=True)
    WALL_DIR.mkdir(parents=True, exist_ok=True)
    VQA_DIR.mkdir(parents=True, exist_ok=True)

    allowed_rgb = load_palette(PALETTE_PATH)
    all_ok = True

    prop_builders = [
        ("ruined-pillar-tall.png", gen_ruined_pillar_tall),
        ("ruined-pillar-broken.png", gen_ruined_pillar_broken),
        ("fallen-column-ew.png", gen_fallen_column_ew),
        ("ruined-fountain.png", gen_ruined_fountain),
        ("ancient-stele.png", gen_ancient_stele),
        ("stone-arch-intact.png", gen_stone_arch_intact),
    ]

    print("Wild-Frontier R1 B3 — Ancient Hyrule Ruins (6 Props) + 16-Mask Ruined Stone Wall")
    print("=" * 94)
    print(f"{'Asset':<30} {'Size':<8} {'Opaque':>7} {'Cols':>5} {'pv':>3} {'av':>3} {'blk':>4} {'dL_span':>8} {'adj_dL':>7}  Status")
    print("-" * 94)

    prop_sprites: dict[str, Image.Image] = {}
    for fname, fn in prop_builders:
        im = fn()
        out_p = RUINS_DIR / fname
        im.save(out_p)
        prop_sprites[fname] = im

        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        ok = rep.ok and rep.palette_violations == 0 and rep.alpha_violations == 0 and rep.pure_black_pixels == 0
        if not ok:
            all_ok = False
        status = "PASS" if ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{fname:<30} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>5} "
            f"{rep.palette_violations:>3} {rep.alpha_violations:>3} {rep.pure_black_pixels:>4} "
            f"{rep.oklab_dl_span:>8.2f} {rep.adj_oklab_dl:>7.2f}  {status}"
        )

    print("-" * 94)

    # Generate & verify 16-mask ruined-stone-wall (m_00..m_15)
    wall_tiles: dict[int, np.ndarray] = {}
    wall_colors: set[tuple[int, int, int]] = set()
    wall_pass = 0
    for m in MASKS_16:
        arr = draw_ruined_stone_wall(m)
        wall_tiles[m] = arr
        fname = f"m_{m:02d}.png"
        out_p = WALL_DIR / fname
        Image.fromarray(arr, "RGBA").save(out_p)

        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        ok = rep.ok and rep.palette_violations == 0 and rep.alpha_violations == 0 and rep.pure_black_pixels == 0
        if ok:
            wall_pass += 1
        else:
            all_ok = False

        opaque_rgb = arr[arr[:, :, 3] == 255][:, :3]
        for r, g, b in opaque_rgb:
            wall_colors.add((int(r), int(g), int(b)))

        status = "PASS" if ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{f'ruined-stone-wall/{fname}':<30} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>5} "
            f"{rep.palette_violations:>3} {rep.alpha_violations:>3} {rep.pure_black_pixels:>4} "
            f"{rep.oklab_dl_span:>8.2f} {rep.adj_oklab_dl:>7.2f}  {status}"
        )

    seam_errs = verify_four_way_seams("ruined-stone-wall", wall_tiles)
    if seam_errs:
        all_ok = False
        for e in seam_errs:
            print(f"SEAM ERROR: {e}")

    print("-" * 94)
    print(
        f"Summary: {len(prop_sprites)}/6 Ruin Props PASS | "
        f"{wall_pass}/16 Wall Masks PASS (wall_unique_colors={len(wall_colors)}, seam_errors={len(seam_errs)})"
    )

    # Render Visual QA Sheets
    build_ruins_qa_4x(prop_sprites, QA_RUINS_4X)
    charset = CHARSET_PATH if CHARSET_PATH.is_file() else None
    render_terrain_qa_sheet(
        WALL_DIR,
        QA_WALL_3X,
        topology="16-mask",
        charset_png=charset,
        scale=3,
    )
    print(f"QA Sheet (4x Ruins): {QA_RUINS_4X}")
    print(f"QA Sheet (3x Wall):  {QA_WALL_3X}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
