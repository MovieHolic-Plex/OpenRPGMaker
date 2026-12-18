#!/usr/bin/env python3
"""hg05_v01 generator: 12 palette-locked 3/4 sibling variant trees (-v2, -v3) for HG05.

Species covered (hunter-gate.json):
  1. hg-w05-tree-rift-oak-v2 / -v3      (64x64, 4x4 tiles)
  2. hg-w05-tree-prism-pine-v2 / -v3    (48x64, 3x4 tiles)
  3. hg-w05-tree-azure-willow-v2 / -v3  (64x64, 4x4 tiles)
  4. hg-w05-tree-crystal-maple-v2 / -v3 (48x48, 3x3 tiles)
  5. hg-w05-tree-bloom-cherry-v2 / -v3  (48x48, 3x3 tiles)
  6. hg-w05-tree-sapling-duo-v2 / -v3   (32x32, 2x2 tiles)

Craft rules enforced:
  - Sculpted from scratch with MaterialCanvas + PaletteRamps (zero horizontal flip/mirror).
  - Strict 45-deg top-left sunlight, Derek Yu v3.1 selective outlining (dk == 0.00),
    stepped 2-5px leaf tufts, zero #000000, binary alpha (av=0), pv=0.
  - fitsWhereBaseFits 16x16 cell-mask clearing against basePng + distinctness assertions.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, rnd, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
CAT_DIR = REPO_ROOT / "tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem"
OUT_DIR = Path(__file__).resolve().parent / "pieces"

MatTone = tuple[str, int]


# ── Shared Sculpting Helpers (MaterialCanvas + PaletteRamps) ──────────────────


def stamp_rows_mc(
    c: MaterialCanvas,
    ox: int,
    oy: int,
    rows: Sequence[str],
    cmap: dict[str, MatTone],
) -> None:
    """Stamp an explicit ASCII pixel cluster (2-5px tufts, crystals, boulders, bark plates)."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch not in (".", " "):
                mat, tone = cmap[ch]
                c.P(ox + dx, oy + dy, mat, tone)


def hspan_mc(c: MaterialCanvas, x0: int, x1: int, y: int, col: MatTone) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    c.R(x0, y, x1 - x0 + 1, 1, col[0], col[1])


OAK_TUFTS: dict[str, list[str]] = {
    "oak_5x3_a": [".HHM.", "HMMMS", ".MSS."],
    "oak_5x3_b": ["HHMM.", ".MMMS", ".SMSS"],
    "oak_5x4_crown": [".HHM.", "HHHMM", "MMMSS", ".SSS."],
    "oak_6x4_dome": [".HHHM.", "HHHHMM", ".MMMSS", "..SSS."],
    "oak_4x3_l": [".HHM", "HMMS", ".MSS"],
    "oak_4x3_r": ["HHM.", "MMMS", "SMS."],
    "oak_4x2_tip": [".HHM", "HMSS"],
    "oak_3x3_notch": [".HM", "HMS", ".SS"],
    "oak_3x2_sprig": ["HH.", ".MS"],
    "oak_3x2_r": [".HM", "MSS"],
}


def paint_oak_tuft(
    c: MaterialCanvas,
    x: int,
    y: int,
    kind: str,
    hi: MatTone,
    mid: MatTone,
    sh: MatTone,
) -> None:
    stamp_rows_mc(c, x, y, OAK_TUFTS[kind], {"H": hi, "M": mid, "S": sh})


def cleanup_confetti(mc: MaterialCanvas, passes: int = 2) -> None:
    """Merge any isolated 1px single-tone confetti into adjacent >=2px clusters."""
    for _ in range(passes):
        snap = [[mc.get(x, y) for x in range(mc.w)] for y in range(mc.h)]
        for y in range(mc.h):
            for x in range(mc.w):
                cur = snap[y][x]
                if cur is None:
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < mc.w and 0 <= y + dy < mc.h
                ]
                opaque_orth = [nb for nb in orth if nb is not None]
                if not opaque_orth:
                    mc.P(x, y, None)
                    continue
                if any(nb == cur for nb in opaque_orth):
                    continue
                best = max(set(opaque_orth), key=opaque_orth.count)
                mc.P(x, y, best[0], best[1])


# ── 1 & 2: hg-w05-tree-rift-oak-v2 & -v3 (64x64) ─────────────────────────────


def _rift_oak_maps() -> tuple[dict[str, MatTone], dict[str, MatTone], dict[str, MatTone]]:
    trunk_cmap: dict[str, MatTone] = {
        "0": ("darkwood", 1),
        "1": ("wood", 0),
        "2": ("wood", 1),
        "3": ("wood", 2),
        "4": ("wood", 3),
        "5": ("wood", 4),
        "6": ("wood", 5),
        "7": ("cedar", 4),
        "r": ("teal", 1),
        "R": ("teal", 3),
        "g": ("glass", 1),
        "G": ("glass", 2),
        "c": ("glass", 3),
        "C": ("glass", 4),
        "B": ("glass", 5),
        "W": ("glass", 6),
        "H": ("coolwhite", 5),
    }
    crys_map: dict[str, MatTone] = {
        "H": ("coolwhite", 5),
        "W": ("glass", 6),
        "B": ("glass", 5),
        "C": ("glass", 4),
        "c": ("glass", 3),
        "G": ("glass", 2),
        "g": ("glass", 1),
        "T": ("teal", 5),
        "t": ("teal", 4),
        "m": ("teal", 3),
        "d": ("teal", 1),
        "P": ("blue", 5),
        "p": ("blue", 3),
        "b": ("blue", 1),
    }
    stone_map: dict[str, MatTone] = {
        "L": ("moss", 5),
        "M": ("moss", 4),
        "m": ("moss", 2),
        "s": ("moss", 1),
        "T": ("stone", 5),
        "t": ("stone", 4),
        "F": ("stone", 3),
        "f": ("stone", 2),
        "D": ("stone", 1),
        "0": ("stone", 0),
    }
    return trunk_cmap, crys_map, stone_map


def _apply_rift_oak_selout(c: MaterialCanvas) -> None:
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(1, 37):
        for x in range(1, 63):
            cell = snap[y][x]
            if cell is None or cell[0] not in ("foliage", "green", "teal"):
                continue
            mat, tone = cell
            up_empty = snap[y - 1][x] is None
            left_empty = snap[y][x - 1] is None
            down_empty = snap[y + 1][x] is None
            right_empty = snap[y][x + 1] is None
            if down_empty and y >= 25 and not up_empty:
                if (mat == "foliage" and tone >= 3) or (mat == "green" and tone >= 4):
                    c.P(x, y, "foliage", 1)
            elif right_empty and x >= 50 and not left_empty:
                if mat == "foliage" and tone >= 3:
                    c.P(x, y, "foliage", 1)
            elif (up_empty or left_empty) and ((mat == "foliage" and tone == 6) or (mat == "green" and tone == 5)):
                c.P(x, y, "foliage", 4 if (up_empty and left_empty) else 5)


def build_rift_oak_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Right-rooted leaning rift oak with left-bursting crystal prism & base spore caps."""
    c = MaterialCanvas(64, 64, ramps)
    trunk_cmap, crys_map, stone_map = _rift_oak_maps()

    # Grounded shadow & under-root recess
    for y, x0, x1 in ((53, 19, 47), (54, 17, 49), (55, 14, 51), (56, 12, 52)):
        hspan_mc(c, x0, x1, y, ("darkwood", 0))
    hspan_mc(c, 11, 53, 57, ("ink", 0))
    for y, x0, x1 in ((58, 10, 54), (59, 12, 53), (60, 16, 51)):
        hspan_mc(c, x0, x1, y, ("ink", 0))
        c.P(x0 - 1, y, "ink", 1)
        c.P(x1 + 1, y, "ink", 1)
    hspan_mc(c, 22, 46, 61, ("ink", 0))

    # Back roots & mossy boulder on back-right
    stamp_rows_mc(
        c, 16, 50,
        ["...TTMM..", ".TTMMMMS.", "TMMMSSSDD", ".MSSSDDD."],
        {"T": ("wood", 5), "M": ("wood", 4), "S": ("wood", 2), "D": ("darkwood", 1)},
    )
    stamp_rows_mc(
        c, 45, 52,
        ["..LMMtt..", ".MmmTTTTD", "smmFFFffD", ".DffffD00", "..00000.."],
        stone_map,
    )

    # Leaning gnarled trunk (leaning up-left from x=24..46 base to x=19..39 top) with Y-forked cyan mana fissure
    trunk_rows = [
        ".11122111111111221111.....",
        ".12233221gG11122332210....",
        "..123432rCBg1112343210....",
        "..234543RCBGr122344210....",
        "..246542rBWHc12344320.....",
        "...356643RBHWGr354320.....",
        "...35654rCWHBg2454320.....",
        "..gC6531cWHBR3454320......",
        ".gBC5642rBWHc3554320......",
        ".gCW6765RGWBR4554320......",
        "..rB77643rBWHc355420......",
        "...24665421cHWBr45420.....",
        "...2356653rCWBGr465320....",
        "...2456753RBHWc24665320...",
        "..23567652rCWBg135765320..",
        "..246776431gWHBr35776430..",
        ".246765432rCBWG1357654320.",
        ".2457765320RGWc1246764320.",
        ".24665432101gCg1135765420.",
        "..24543210011110024665320.",
    ]
    stamp_rows_mc(c, 20, 32, trunk_rows, trunk_cmap)

    # Front-left & front-right buttress root claws
    stamp_rows_mc(
        c, 16, 52,
        ["...6776532.", "..677654320", ".567654320.", "..46654320.", "..3454320..", "...23320..."],
        trunk_cmap,
    )
    stamp_rows_mc(
        c, 37, 52,
        [".357764320..", "..357765320.", "..2467764320", "...246765430", "....24665430", ".....123320."],
        trunk_cmap,
    )

    # Left-bursting hexagonal 3/4 cyan crystal shard cluster (anchored solidly into left trunk socket x=21..25!)
    stamp_rows_mc(
        c, 11, 38,
        [
            ".HHWW.........",
            "HWWWWBc.......",
            "HWBBBCccG.....",
            ".WBBBCcccGg...",
            "..BBBCcccGGg..",
            "...BBCcccGGgg.",
            ".....ccccGGgg.",
        ],
        crys_map,
    )
    stamp_rows_mc(
        c, 14, 45,
        [
            ".HHWW.....",
            "HWWWWBcG..",
            ".WBBBCcGGg",
            "..BBCccGGg",
            "...cccGGg.",
        ],
        crys_map,
    )

    # Front-center mossy stone + glowing blue-cyan spore caps at root flare
    stamp_rows_mc(
        c, 26, 53,
        ["..LMMtt..", ".MmmTTTTD", "smmFFFFfD", ".DffffD00", "..00000.."],
        stone_map,
    )
    # Glowing spore caps (domed 3/4 blue-cyan mushroom caps with pale stems)
    stamp_rows_mc(
        c, 38, 49,
        [
            "..HWB...",
            ".HWWPPp.",
            "BPPPPppb",
            "..WCc...",
            "..WCc..HWW.",
            "..cc..BPPPp",
            ".......WCb.",
        ],
        crys_map,
    )
    # Right-base mana crystal prism
    stamp_rows_mc(
        c, 13, 51,
        [".HTTW..", "HTTTTd.", ".ttmmdd", "..mmdd."],
        crys_map,
    )

    # Asymmetric 5-dome stepped oak canopy (tall upper-left-center crown dome y=2..14, wide right wing)
    fl = [("foliage", i) for i in range(7)]
    gr5 = ("green", 5)
    tl = [("teal", i) for i in range(6)]
    core_spans = [
        (17, 31, 3, fl[3]),
        (14, 35, 4, fl[2]),
        (13, 37, 5, fl[2]),
        (12, 38, 6, fl[2]),
        (11, 40, 7, fl[1]),
        (8, 49, 8, fl[2]),
        (6, 53, 9, fl[2]),
        (5, 55, 10, fl[1]),
        (5, 57, 11, fl[1]),
        (4, 58, 12, fl[1]),
        (5, 58, 13, fl[1]),
        (6, 57, 14, fl[1]),
        (6, 56, 15, fl[1]),
        (8, 54, 16, fl[0]),
        (9, 53, 17, fl[0]),
        (5, 57, 18, fl[1]),
        (4, 59, 19, fl[1]),
        (3, 60, 20, fl[1]),
        (3, 60, 21, fl[1]),
        (4, 60, 22, fl[1]),
        (4, 59, 23, fl[1]),
        (5, 59, 24, fl[1]),
        (6, 58, 25, fl[0]),
        (6, 57, 26, fl[0]),
        (7, 56, 27, fl[0]),
        (8, 55, 28, fl[0]),
        (9, 54, 29, fl[0]),
        (10, 53, 30, fl[0]),
        (11, 52, 31, fl[0]),
        (12, 20, 32, fl[0]), (21, 42, 32, fl[0]), (43, 51, 32, fl[0]),
        (13, 18, 33, fl[0]), (22, 40, 33, fl[0]), (44, 49, 33, fl[0]),
        (24, 38, 34, fl[0]),
    ]
    for x0, x1, y, col in core_spans:
        hspan_mc(c, x0, x1, y, col)
    hspan_mc(c, 20, 42, 32, fl[0])
    hspan_mc(c, 21, 41, 33, fl[0])

    tufts = [
        # Upper-right broad shoulder
        (38, 8, "oak_5x3_a", fl[5], fl[4], fl[2]),
        (43, 8, "oak_5x3_b", fl[5], fl[4], fl[2]),
        (48, 9, "oak_5x3_b", fl[4], fl[3], fl[2]),
        (52, 11, "oak_4x3_r", fl[3], fl[2], fl[1]),
        (39, 11, "oak_5x4_crown", fl[5], fl[4], fl[2]),
        (45, 12, "oak_5x3_a", fl[4], fl[3], fl[1]),
        (51, 13, "oak_5x3_b", fl[3], fl[2], fl[1]),
        # Lower-right wide overhanging bough
        (42, 18, "oak_6x4_dome", fl[5], fl[4], fl[2]),
        (48, 19, "oak_5x3_a", fl[4], fl[3], fl[2]),
        (53, 20, "oak_5x3_b", fl[3], fl[2], fl[1]),
        (56, 21, "oak_4x3_r", fl[3], fl[2], fl[0]),
        (41, 23, "oak_5x3_a", fl[4], fl[3], fl[1]),
        (47, 23, "oak_5x3_b", fl[3], fl[2], fl[1]),
        (53, 24, "oak_5x3_b", fl[2], fl[1], fl[0]),
        (42, 27, "oak_5x3_b", fl[3], fl[2], fl[1]),
        (48, 28, "oak_5x3_a", fl[2], fl[1], fl[0]),
        (44, 31, "oak_4x2_tip", fl[2], fl[1], fl[0]),
        # Tall upper-left-center crown dome
        (17, 2, "oak_5x3_a", fl[6], fl[5], fl[4]),
        (22, 2, "oak_5x3_b", fl[6], fl[5], fl[4]),
        (27, 3, "oak_5x3_b", fl[5], fl[4], fl[3]),
        (14, 4, "oak_5x3_a", fl[6], fl[5], fl[4]),
        (19, 4, "oak_6x4_dome", fl[6], fl[5], fl[4]),
        (25, 5, "oak_5x4_crown", fl[5], fl[4], fl[3]),
        (31, 6, "oak_5x3_b", fl[5], fl[4], fl[2]),
        (14, 8, "oak_5x3_a", fl[5], fl[4], fl[3]),
        (20, 8, "oak_5x3_b", fl[5], fl[4], fl[3]),
        (26, 9, "oak_5x3_a", fl[4], fl[3], fl[2]),
        (32, 10, "oak_5x3_b", fl[4], fl[3], fl[1]),
        # Upper-left sunlit shoulder
        (7, 8, "oak_5x3_a", fl[6], fl[5], fl[4]),
        (5, 11, "oak_6x4_dome", fl[6], fl[5], fl[3]),
        (11, 11, "oak_5x3_a", fl[5], fl[4], fl[3]),
        (6, 14, "oak_5x3_b", fl[5], fl[4], fl[2]),
        (12, 14, "oak_5x3_b", fl[4], fl[3], fl[1]),
        # Lower-left bough with glowing cyan uplight above left crystal cluster!
        (4, 18, "oak_5x3_a", fl[6], fl[5], fl[3]),
        (9, 18, "oak_6x4_dome", fl[6], fl[5], fl[3]),
        (15, 19, "oak_5x3_a", fl[5], fl[4], fl[2]),
        (3, 21, "oak_5x3_a", fl[5], fl[4], fl[2]),
        (9, 22, "oak_5x3_b", fl[5], fl[4], fl[2]),
        (14, 23, "oak_5x3_b", fl[4], fl[3], fl[1]),
        (6, 26, "oak_5x3_a", fl[4], fl[3], fl[1]),
        (11, 28, "oak_5x3_a", tl[4], tl[3], fl[1]),
        (15, 30, "oak_4x2_tip", tl[4], tl[2], fl[0]),
        # Center-front oak heart bough
        (21, 15, "oak_6x4_dome", fl[6], fl[5], fl[3]),
        (27, 15, "oak_5x3_a", fl[5], fl[4], fl[3]),
        (33, 16, "oak_5x3_b", fl[4], fl[3], fl[2]),
        (20, 19, "oak_5x3_a", fl[5], fl[4], fl[3]),
        (25, 19, "oak_6x4_dome", fl[5], fl[4], fl[2]),
        (31, 20, "oak_5x3_b", fl[4], fl[3], fl[2]),
        (36, 21, "oak_4x3_r", fl[3], fl[2], fl[1]),
        (21, 24, "oak_5x3_b", fl[4], fl[3], fl[2]),
        (27, 24, "oak_5x3_a", fl[4], fl[3], fl[1]),
        (33, 25, "oak_5x3_b", fl[3], fl[2], fl[0]),
        (23, 28, "oak_5x3_a", fl[3], fl[2], fl[1]),
        (27, 30, "oak_5x3_a", tl[4], tl[3], fl[1]),
        (32, 31, "oak_4x2_tip", tl[3], tl[2], fl[0]),
        # Sunlit warm crown sprigs
        (18, 4, "oak_3x2_sprig", gr5, fl[6], fl[5]),
        (8, 10, "oak_3x2_sprig", gr5, fl[6], fl[5]),
        (22, 16, "oak_3x2_sprig", gr5, fl[6], fl[5]),
        (7, 19, "oak_3x2_sprig", gr5, fl[6], fl[4]),
    ]
    for x, y, kind, hi, mid, sh in tufts:
        paint_oak_tuft(c, x, y, kind, hi, mid, sh)

    stamp_rows_mc(c, 39, 16, [".dd.mDDm.dd..", "DDdd.mDDddDD."], {"D": fl[0], "d": fl[1], "m": fl[2]})
    stamp_rows_mc(c, 16, 13, [".dd..DD...dd..DD.", "..DDdd.DD..ddDD.."], {"D": fl[0], "d": fl[1]})
    _apply_rift_oak_selout(c)
    return c


def build_rift_oak_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-forked rift oak cradling a central surging mana crystal & twin-crested canopy."""
    c = MaterialCanvas(64, 64, ramps)
    trunk_cmap, crys_map, stone_map = _rift_oak_maps()

    for y, x0, x1 in ((53, 17, 46), (54, 15, 48), (55, 13, 50), (56, 11, 52)):
        hspan_mc(c, x0, x1, y, ("darkwood", 0))
    hspan_mc(c, 10, 52, 57, ("ink", 0))
    for y, x0, x1 in ((58, 9, 53), (59, 11, 52), (60, 15, 50)):
        hspan_mc(c, x0, x1, y, ("ink", 0))
        c.P(x0 - 1, y, "ink", 1)
        c.P(x1 + 1, y, "ink", 1)
    hspan_mc(c, 18, 45, 61, ("ink", 0))

    # Back roots & mossy slab
    stamp_rows_mc(
        c, 13, 50,
        ["...TTMM..", ".TTMMMMS.", "TMMMSSSDD", ".MSSSDDD."],
        {"T": ("wood", 5), "M": ("wood", 4), "S": ("wood", 2), "D": ("darkwood", 1)},
    )
    stamp_rows_mc(
        c, 42, 50,
        ["..TTMM...", ".TMMMMSD.", "MMSSSSDDD", ".SSDDDDD."],
        {"T": ("wood", 4), "M": ("wood", 3), "S": ("wood", 2), "D": ("darkwood", 1)},
    )

    # Broad bifurcated gnarled trunk splitting around a wide glowing central mana rift pool
    trunk_rows = [
        "11223211.........112232110.",
        "123453210.......1123443210.",
        ".23565321gG...Gg123454320..",
        ".2466542rCBg.gBCr2355430...",
        "..356653RBHWGWHBR3455320...",
        "..357654rCWHHHWCr3565320...",
        "...256653cBWHWBc2466430....",
        "...2467652RBHWBR3566420....",
        "..23567753rCWHCr3576420....",
        "..246776542RGWGR4676530....",
        "..246765432rCBBr35765320...",
        ".23567654311cWBc246764320..",
        ".2467765320rCWBg135775420..",
        "24577654210RGWc1246765320..",
        "246654321011gCg1135765320..",
        ".245432100011110024654320..",
    ]
    stamp_rows_mc(c, 18, 35, trunk_rows, trunk_cmap)

    # Front-left & front-right buttress root claws
    stamp_rows_mc(
        c, 16, 51,
        ["...6776532.", "..677654320", ".677654320.", ".567654320.", "..46654320.", "...234320.."],
        trunk_cmap,
    )
    stamp_rows_mc(
        c, 36, 51,
        [".357764320..", "..357765320.", "..2467764320", "...246765430", "....24665430", ".....123320."],
        trunk_cmap,
    )

    # Central surging hexagonal crystal prism erupting out of the lower rift root-crotch!
    stamp_rows_mc(
        c, 27, 46,
        [
            "...HHWW...",
            "..HWWWWc..",
            ".HWBBBCcG.",
            ".WBBBCcGGg",
            ".BBBCccGGg",
            "..BCccGGg.",
            "..cccGGgg.",
            "...ccGGg..",
        ],
        crys_map,
    )
    # Right-side diagonal crystal shard anchored solidly into right root/trunk socket (x=40..51, y=46..53)
    stamp_rows_mc(
        c, 40, 46,
        [
            ".......HHWW.",
            ".....HHWWBcG",
            "...HTWWBCcGg",
            ".HTttBBCcGGg",
            "ttmmBCccGGg.",
            "mmddcccGGg..",
            ".dd..cGGg...",
        ],
        crys_map,
    )
    stamp_rows_mc(
        c, 44, 53,
        ["..LMMt..", ".MMmTTFD", ".smFFffD", "..DfffD0", "...0000."],
        stone_map,
    )
    stamp_rows_mc(
        c, 10, 52,
        ["..LMMtt..", ".MmmTTTTD", "smmFFFFfD", ".DffffD00", "..00000.."],
        stone_map,
    )
    stamp_rows_mc(
        c, 19, 51,
        [
            ".HWB...",
            "HWWPPp.",
            "BPPPppb",
            "..WCc..HW.",
            "..WCc.BPPp",
            "..cc...Wb.",
        ],
        crys_map,
    )

    # Twin-crested 6-bough stepped oak canopy with central mana-lit arch over split trunk
    fl = [("foliage", i) for i in range(7)]
    gr5 = ("green", 5)
    tl = [("teal", i) for i in range(6)]
    core_spans = [
        (15, 27, 3, fl[3]), (36, 47, 3, fl[2]),
        (13, 29, 4, fl[2]), (34, 49, 4, fl[2]),
        (11, 51, 5, fl[2]),
        (9, 53, 6, fl[2]),
        (8, 55, 7, fl[1]),
        (6, 56, 8, fl[1]),
        (5, 57, 9, fl[1]),
        (5, 58, 10, fl[1]),
        (5, 58, 11, fl[1]),
        (5, 58, 12, fl[1]),
        (6, 57, 13, fl[1]),
        (6, 57, 14, fl[1]),
        (7, 56, 15, fl[1]),
        (9, 54, 16, fl[0]),
        (8, 55, 17, fl[0]),
        (5, 57, 18, fl[1]),
        (4, 59, 19, fl[1]),
        (3, 60, 20, fl[1]),
        (3, 60, 21, fl[1]),
        (3, 60, 22, fl[1]),
        (4, 59, 23, fl[1]),
        (4, 59, 24, fl[1]),
        (5, 58, 25, fl[1]),
        (6, 57, 26, fl[0]),
        (6, 57, 27, fl[0]),
        (7, 56, 28, fl[0]),
        (8, 55, 29, fl[0]),
        (9, 54, 30, fl[0]),
        (10, 53, 31, fl[0]),
        (11, 52, 32, fl[0]),
        (12, 26, 33, fl[0]), (27, 37, 33, fl[0]), (38, 51, 33, fl[0]),
        (15, 25, 34, fl[0]), (39, 48, 34, fl[0]),
        (18, 24, 35, fl[0]), (40, 46, 35, fl[0]),
    ]
    for x0, x1, y, col in core_spans:
        hspan_mc(c, x0, x1, y, col)

    tufts = [
        # Twin upper domes (left-upper crown x=12..29, right-upper crown x=34..52)
        (15, 2, "oak_5x3_a", fl[6], fl[5], fl[4]),
        (20, 2, "oak_5x3_b", fl[6], fl[5], fl[3]),
        (12, 4, "oak_6x4_dome", fl[6], fl[5], fl[4]),
        (18, 5, "oak_5x4_crown", fl[5], fl[4], fl[3]),
        (24, 6, "oak_5x3_b", fl[5], fl[4], fl[2]),
        (36, 3, "oak_5x3_a", fl[5], fl[4], fl[3]),
        (41, 3, "oak_5x3_b", fl[5], fl[4], fl[2]),
        (34, 5, "oak_6x4_dome", fl[5], fl[4], fl[2]),
        (40, 6, "oak_5x3_a", fl[5], fl[4], fl[2]),
        (46, 7, "oak_5x3_b", fl[4], fl[3], fl[2]),
        # Mid-left & mid-right shoulders
        (6, 8, "oak_5x3_a", fl[6], fl[5], fl[4]),
        (9, 10, "oak_6x4_dome", fl[6], fl[5], fl[3]),
        (15, 10, "oak_5x3_a", fl[5], fl[4], fl[3]),
        (22, 10, "oak_5x3_b", fl[4], fl[3], fl[2]),
        (28, 9, "oak_5x3_a", fl[4], fl[3], fl[1]),
        (35, 10, "oak_5x3_b", fl[4], fl[3], fl[2]),
        (42, 10, "oak_5x3_a", fl[4], fl[3], fl[1]),
        (48, 10, "oak_5x3_b", fl[3], fl[2], fl[1]),
        (53, 11, "oak_4x3_r", fl[3], fl[2], fl[0]),
        # Lower-left bough
        (4, 18, "oak_5x3_a", fl[6], fl[5], fl[3]),
        (9, 19, "oak_6x4_dome", fl[6], fl[5], fl[3]),
        (15, 19, "oak_5x3_b", fl[5], fl[4], fl[2]),
        (3, 22, "oak_5x3_a", fl[5], fl[4], fl[2]),
        (9, 23, "oak_5x3_b", fl[4], fl[3], fl[2]),
        (15, 24, "oak_5x3_a", fl[4], fl[3], fl[1]),
        (7, 27, "oak_5x3_b", fl[3], fl[2], fl[1]),
        (13, 29, "oak_5x3_b", fl[3], fl[2], fl[0]),
        (17, 32, "oak_4x2_tip", fl[3], fl[2], fl[0]),
        # Lower-right bough
        (42, 19, "oak_6x4_dome", fl[5], fl[4], fl[2]),
        (48, 19, "oak_5x3_a", fl[4], fl[3], fl[2]),
        (54, 20, "oak_5x3_b", fl[3], fl[2], fl[1]),
        (41, 24, "oak_5x3_a", fl[4], fl[3], fl[1]),
        (47, 24, "oak_5x3_b", fl[3], fl[2], fl[1]),
        (53, 25, "oak_4x3_r", fl[2], fl[1], fl[0]),
        (40, 28, "oak_5x3_b", fl[3], fl[2], fl[1]),
        (46, 29, "oak_5x3_b", tl[3], fl[2], fl[0]),
        (41, 32, "oak_4x2_tip", tl[3], tl[2], fl[0]),
        # Center bridge bough with strong cyan rift uplight underneath!
        (21, 16, "oak_6x4_dome", fl[6], fl[5], fl[3]),
        (27, 16, "oak_5x4_crown", fl[5], fl[4], fl[2]),
        (33, 17, "oak_5x3_b", fl[4], fl[3], fl[2]),
        (22, 21, "oak_5x3_a", fl[5], fl[4], fl[2]),
        (28, 21, "oak_5x3_b", fl[4], fl[3], fl[2]),
        (34, 22, "oak_5x3_b", fl[4], fl[3], fl[1]),
        (23, 26, "oak_5x3_b", fl[4], fl[3], fl[1]),
        (28, 27, "oak_5x3_a", tl[4], tl[3], fl[1]),
        (33, 27, "oak_5x3_b", tl[3], tl[2], fl[1]),
        (27, 30, "oak_5x3_a", tl[5], tl[3], fl[1]),
        (31, 31, "oak_4x2_tip", tl[4], tl[2], fl[0]),
        # Warm sun glints
        (14, 4, "oak_3x2_sprig", gr5, fl[6], fl[5]),
        (36, 5, "oak_3x2_sprig", gr5, fl[5], fl[4]),
        (10, 10, "oak_3x2_sprig", gr5, fl[6], fl[5]),
        (23, 17, "oak_3x2_sprig", gr5, fl[6], fl[4]),
    ]
    for x, y, kind, hi, mid, sh in tufts:
        paint_oak_tuft(c, x, y, kind, hi, mid, sh)

    stamp_rows_mc(c, 8, 15, [".dd.mDDm.dd.", "DDdd.mDDddD."], {"D": fl[0], "d": fl[1], "m": fl[2]})
    stamp_rows_mc(c, 40, 15, [".dd.mDDm.dd..", "DDdd.mDDddDD."], {"D": fl[0], "d": fl[1], "m": fl[2]})
    _apply_rift_oak_selout(c)
    return c


# ── 3 & 4: hg-w05-tree-prism-pine-v2 & -v3 (48x64) ────────────────────────────


def _paint_clay_lobe(
    c: MaterialCanvas,
    ellipses: list[tuple[float, float, float, float]],
    tones: list[tuple[str, int]],
    *,
    light: tuple[float, float] = (-0.62, -0.78),
    crevice_under: bool = True,
    frost_crest: bool = False,
    seed: int = 0,
) -> set[tuple[int, int]]:
    pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    for idx, (cx, cy, rx, ry) in enumerate(ellipses):
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(c.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(c.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x + 0.5 - cx) / max(rx, 0.5)
                dy = (y + 0.5 - cy) / max(ry, 0.5)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    prev = pts.get((x, y))
                    if prev is None or d < prev[3] * 0.92 or idx > prev[0]:
                        pts[(x, y)] = (idx, dx, dy, d)

    lx, ly = light
    filled = set(pts.keys())
    for (x, y), (idx, dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d))
        macro = ((h32(x // 3, y // 3, seed + idx * 17) % 100) / 100.0 - 0.5) * 0.28
        lit = (dx * lx + dy * ly) * 0.82 + nz * 0.36 + macro
        if frost_crest and lit > 0.74 and dy < -0.15:
            c.P(x, y, "glass", 6 if dx < -0.1 else 5)
            continue
        if frost_crest and lit > 0.56 and dy < 0.05:
            c.P(x, y, "glass", 5 if dx < 0.0 else 4)
            continue
        ti = 4 if lit > 0.66 else 3 if lit > 0.30 else 2 if lit > -0.08 else 1 if lit > -0.44 else 0
        mat, step = tones[ti]
        c.P(x, y, mat, step)

    for (x, y), (_idx, dx, dy, _d) in pts.items():
        dn_out = (x, y + 1) not in filled
        rt_out = (x + 1, y) not in filled
        up_out = (x, y - 1) not in filled
        lf_out = (x - 1, y) not in filled
        if dn_out and dy > 0.15:
            c.P(x, y, tones[0][0], tones[0][1])
        elif rt_out and dx > 0.25 and not up_out:
            mat, step = tones[0 if dy > 0.1 else 1]
            c.P(x, y, mat, step)
        elif (up_out or lf_out) and (dx * lx + dy * ly) > 0.25:
            g = c.get(x, y)
            if g is not None and g[0] == "glass":
                c.P(x, y, "glass", 6 if up_out and dx < 0.1 else 5)
            else:
                c.P(x, y, tones[3][0], tones[3][1])

    if crevice_under:
        for (x, y), (_idx, _dx, dy, _d) in pts.items():
            if dy > 0.25 and (x, y + 1) not in filled:
                for sy in (y + 1, y + 2):
                    if (x, sy) not in filled and c.on(x, sy):
                        g = c.get(x, sy)
                        if g and g[0] in ("foliage", "teal", "green", "lawn", "midori", "glass"):
                            c.P(x, sy, tones[0][0], tones[0][1])
    return filled


def _paint_thick_segment(
    c: MaterialCanvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    r0: float,
    r1: float,
    mat: str,
    tones: tuple[int, int, int, int],
) -> None:
    t_dark, t_shd, t_mid, t_lit = tones
    steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 4)
    pts: dict[tuple[int, int], float] = {}
    vx, vy = x1 - x0, y1 - y0
    for s in range(steps + 1):
        u = s / steps
        cx, cy = x0 + vx * u, y0 + vy * u
        r = r0 + (r1 - r0) * u
        ir = int(math.ceil(r + 1))
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                px, py = int(round(cx)) + dx, int(round(cy)) + dy
                if not (0 <= px < c.w and 0 <= py < c.h):
                    continue
                ddx = (px + 0.5 - cx) / max(r, 0.5)
                ddy = (py + 0.5 - cy) / max(r, 0.5)
                if ddx * ddx + ddy * ddy <= 1.0:
                    proj = ddx * (-0.707) + ddy * (-0.707)
                    prev = pts.get((px, py))
                    if prev is None or proj > prev:
                        pts[(px, py)] = proj
    for (px, py), proj in pts.items():
        t = t_lit if proj > 0.36 else t_mid if proj > -0.12 else t_shd if proj > -0.52 else t_dark
        c.P(px, py, mat, t)


def _paint_prism_shard(c: MaterialCanvas, bx: int, by: int, tx: int, ty: int, half_w: int) -> None:
    h = max(2, by - ty)
    for step in range(h + 1):
        u = step / max(1, h)
        cy = by - step
        cx = round(bx + (tx - bx) * u)
        hw = max(1, round(half_w * (1.0 - 0.50 * (u**1.4))))
        for dx in range(-hw, hw + 1):
            px = cx + dx
            if u > 0.80:
                c.P(px, cy, "glass", 6 if dx <= 0 else 5)
            elif dx < 0:
                c.P(px, cy, "glass", 6 if (dx == -hw or u > 0.5) else 5)
            elif dx == 0:
                c.P(px, cy, "glass", 6 if u > 0.35 else 4)
            else:
                c.P(px, cy, "glass", 2 if (dx == hw and u < 0.72) else 3)


def build_prism_pine_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Curving wind-swept prism pine (left-rooted curving to right spire) + right crystal cluster."""
    c = MaterialCanvas(48, 64, ramps)

    # Left-shifted cool-slate root flare curving up-right toward x=26
    _paint_thick_segment(c, 18.5, 54.0, 10.5, 59.0, 2.6, 1.7, "kuro", (1, 2, 4, 5))
    _paint_thick_segment(c, 23.5, 54.0, 33.5, 59.0, 2.6, 1.7, "kuro", (0, 1, 3, 4))
    _paint_thick_segment(c, 20.5, 54.5, 19.5, 60.0, 2.6, 1.8, "kuro", (1, 2, 3, 5))
    _paint_thick_segment(c, 21.0, 56.0, 22.5, 36.0, 4.4, 3.4, "kuro", (0, 1, 3, 5))
    _paint_thick_segment(c, 22.5, 36.0, 26.5, 12.0, 3.4, 2.1, "kuro", (0, 1, 3, 5))
    _paint_thick_segment(c, 23.0, 41.0, 26.0, 13.0, 11.0, 4.5, "foliage", (0, 0, 1, 1))

    c.R(17, 46, 2, 9, "kuro", 5)
    c.R(19, 46, 2, 10, "kuro", 3)
    c.R(21, 47, 2, 9, "kuro", 1)
    c.R(23, 46, 2, 10, "kuro", 0)

    # Prominent right-side prism crystal cluster + smaller left spur
    _paint_prism_shard(c, 12, 58, 9, 52, 2)
    _paint_prism_shard(c, 29, 59, 34, 50, 2)
    _paint_prism_shard(c, 33, 59, 38, 52, 2)
    _paint_prism_shard(c, 26, 59, 28, 53, 2)

    pine_low = [("foliage", 0), ("foliage", 1), ("teal", 1), ("teal", 2), ("teal", 3)]
    pine_mid = [("foliage", 0), ("foliage", 1), ("foliage", 2), ("teal", 2), ("teal", 4)]
    pine_top = [("foliage", 1), ("teal", 1), ("teal", 2), ("teal", 3), ("teal", 4)]

    # Asymmetric wind-swept bough whorls (sweeping lower-left wings, stepped right tiers)
    _paint_clay_lobe(c, [(8.5, 41.5, 6.8, 4.8), (5.5, 43.5, 4.5, 3.4)], pine_low, frost_crest=True, crevice_under=False, seed=211)
    _paint_clay_lobe(c, [(37.5, 39.5, 6.2, 4.6), (40.5, 41.5, 4.4, 3.2)], pine_low, crevice_under=False, seed=213)
    _paint_clay_lobe(c, [(15.5, 43.2, 6.8, 5.0), (11.8, 45.2, 4.6, 3.3)], pine_low, frost_crest=True, crevice_under=False, seed=217)
    _paint_clay_lobe(c, [(31.0, 42.0, 6.6, 4.8), (34.8, 44.0, 4.5, 3.3)], pine_low, crevice_under=False, seed=219)
    _paint_clay_lobe(c, [(23.0, 44.0, 7.2, 5.0)], pine_low, frost_crest=True, crevice_under=False, seed=223)

    _paint_clay_lobe(c, [(11.0, 32.0, 6.4, 4.8), (8.0, 34.0, 4.4, 3.3)], pine_mid, frost_crest=True, seed=231)
    _paint_clay_lobe(c, [(36.5, 30.2, 6.0, 4.6), (39.5, 32.2, 4.2, 3.2)], pine_mid, seed=237)
    _paint_clay_lobe(c, [(18.0, 33.6, 6.4, 4.8), (30.5, 32.6, 6.4, 4.8)], pine_mid, frost_crest=True, seed=241)
    _paint_clay_lobe(c, [(24.5, 34.0, 6.8, 4.9)], pine_mid, frost_crest=True, seed=247)

    _paint_clay_lobe(c, [(15.5, 22.2, 6.0, 4.6), (12.5, 24.0, 4.2, 3.2)], pine_top, frost_crest=True, seed=253)
    _paint_clay_lobe(c, [(34.2, 21.0, 5.6, 4.5), (36.8, 22.8, 4.0, 3.1)], pine_mid, seed=259)
    _paint_clay_lobe(c, [(25.5, 23.2, 6.6, 4.8)], pine_top, frost_crest=True, seed=267)

    _paint_clay_lobe(c, [(21.0, 13.8, 5.2, 4.2), (18.2, 15.4, 3.8, 3.0)], pine_top, frost_crest=True, seed=271)
    _paint_clay_lobe(c, [(31.0, 13.5, 5.0, 4.2), (33.5, 15.0, 3.8, 3.0)], pine_mid, seed=273)
    _paint_clay_lobe(c, [(26.8, 11.2, 5.4, 4.5), (27.2, 8.2, 3.8, 3.3)], pine_top, frost_crest=True, seed=279)

    _paint_prism_shard(c, 27, 7, 28, 3, 1)
    for bx, by in [(6, 42), (39, 40), (9, 32), (38, 30), (13, 22), (35, 21), (19, 12), (32, 12)]:
        sun = bx < 25
        c.R(bx, by, 3, 2, "glass", 6 if sun else 5)
        c.R(bx + (0 if sun else 1), by + 2, 2, 1, "glass", 4 if sun else 3)

    c.foot_shadow(8, 59, 31, h=2, mat="ink", t=0)
    c.foot_shadow(12, 60, 24, h=2, mat="ink", t=0)
    return c


def build_prism_pine_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-spire forked prism pine (main left-center frost spire + secondary right frost crown)."""
    c = MaterialCanvas(48, 64, ramps)

    _paint_thick_segment(c, 22.5, 54.0, 13.0, 59.0, 2.7, 1.8, "kuro", (1, 2, 4, 5))
    _paint_thick_segment(c, 27.5, 54.0, 36.0, 59.0, 2.6, 1.7, "kuro", (0, 1, 3, 4))
    _paint_thick_segment(c, 25.0, 54.5, 25.0, 60.0, 2.6, 1.8, "kuro", (1, 2, 3, 5))
    _paint_thick_segment(c, 25.0, 56.0, 21.0, 11.0, 4.5, 2.1, "kuro", (0, 1, 3, 5))
    _paint_thick_segment(c, 25.5, 36.0, 34.0, 17.0, 3.2, 1.8, "kuro", (0, 1, 3, 4))
    _paint_thick_segment(c, 23.0, 42.0, 21.0, 13.0, 11.0, 4.5, "foliage", (0, 0, 1, 1))
    _paint_thick_segment(c, 31.0, 36.0, 34.0, 18.0, 6.5, 3.5, "foliage", (0, 0, 1, 1))

    c.R(21, 46, 2, 9, "kuro", 5)
    c.R(23, 46, 2, 10, "kuro", 3)
    c.R(25, 47, 2, 9, "kuro", 1)
    c.R(27, 46, 2, 10, "kuro", 0)

    # Basal prism crystals wedged on front-left & center-front root crotch
    _paint_prism_shard(c, 14, 58, 9, 49, 2)
    _paint_prism_shard(c, 22, 59, 20, 52, 2)
    _paint_prism_shard(c, 34, 59, 38, 53, 2)

    pine_low = [("foliage", 0), ("foliage", 1), ("teal", 1), ("teal", 2), ("teal", 3)]
    pine_mid = [("foliage", 0), ("foliage", 1), ("foliage", 2), ("teal", 2), ("teal", 4)]
    pine_top = [("foliage", 1), ("teal", 1), ("teal", 2), ("teal", 3), ("teal", 4)]

    # Broad lower skirt
    _paint_clay_lobe(c, [(10.0, 41.0, 6.5, 4.8), (6.5, 43.0, 4.5, 3.3)], pine_low, frost_crest=True, crevice_under=False, seed=311)
    _paint_clay_lobe(c, [(38.2, 41.2, 6.3, 4.8), (41.2, 43.2, 4.4, 3.3)], pine_low, crevice_under=False, seed=313)
    _paint_clay_lobe(c, [(17.0, 43.2, 6.8, 5.0), (31.5, 43.2, 6.8, 5.0)], pine_low, frost_crest=True, crevice_under=False, seed=317)
    _paint_clay_lobe(c, [(24.5, 44.2, 7.2, 5.0)], pine_low, frost_crest=True, crevice_under=False, seed=323)

    # Mid whorl splitting toward left & right spires
    _paint_clay_lobe(c, [(11.5, 31.5, 6.2, 4.8), (8.5, 33.5, 4.4, 3.2)], pine_mid, frost_crest=True, seed=331)
    _paint_clay_lobe(c, [(36.5, 31.0, 6.4, 4.8), (39.5, 33.0, 4.5, 3.3)], pine_mid, frost_crest=True, seed=337)
    _paint_clay_lobe(c, [(20.0, 33.5, 6.6, 4.8), (29.5, 33.5, 6.4, 4.8)], pine_mid, frost_crest=True, seed=341)

    # Secondary right spire crown (peaking at x=34, y=14)
    _paint_clay_lobe(c, [(34.5, 22.0, 6.0, 4.6), (37.8, 23.8, 4.2, 3.2)], pine_top, frost_crest=True, seed=353)
    _paint_clay_lobe(c, [(34.2, 17.5, 4.6, 3.8)], pine_top, frost_crest=True, seed=359)
    _paint_prism_shard(c, 34, 16, 35, 12, 1)

    # Tall primary left-center spire crown (peaking at x=20, y=3)
    _paint_clay_lobe(c, [(14.0, 21.5, 5.8, 4.6), (11.2, 23.2, 4.0, 3.2)], pine_top, frost_crest=True, seed=361)
    _paint_clay_lobe(c, [(21.5, 22.5, 6.2, 4.6)], pine_top, frost_crest=True, seed=367)
    _paint_clay_lobe(c, [(16.8, 13.5, 5.2, 4.2), (24.5, 14.2, 4.8, 4.0)], pine_top, frost_crest=True, seed=371)
    _paint_clay_lobe(c, [(20.5, 11.2, 5.2, 4.4), (20.2, 8.2, 3.8, 3.3)], pine_top, frost_crest=True, seed=379)
    _paint_prism_shard(c, 20, 7, 20, 3, 1)

    for bx, by in [(7, 41), (39, 41), (9, 31), (38, 31), (12, 21), (36, 21), (15, 12)]:
        sun = bx < 24
        c.R(bx, by, 3, 2, "glass", 6 if sun else 5)
        c.R(bx + (0 if sun else 1), by + 2, 2, 1, "glass", 4 if sun else 3)

    c.foot_shadow(9, 59, 30, h=2, mat="ink", t=0)
    c.foot_shadow(13, 60, 23, h=2, mat="ink", t=0)
    return c


# ── 5 & 6: hg-w05-tree-azure-willow-v2 & -v3 (64x64) ──────────────────────────


def _bezier(p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float], t: float) -> tuple[float, float]:
    u = 1.0 - t
    return (
        u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0],
        u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1],
    )


def _paint_willow_bough(
    mc: MaterialCanvas,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    *,
    hw_top: float,
    hw_bot: float,
    tone_bias: int = 0,
    seed: int = 1,
    sunlit_left: bool = True,
) -> None:
    pts: dict[tuple[int, int], tuple[float, float, int]] = {}
    n_tufts = 8
    for k in range(n_tufts):
        t0 = k / float(n_tufts - 1)
        cx, cy = _bezier(p0, p1, p2, t0)
        cx += (0.7 if k % 2 == 0 else -0.6) * (0.3 + 0.5 * t0)
        rx = max(1.45, hw_top * (1.0 - t0 * 0.72) + hw_bot * (t0 * 0.28))
        ry = max(2.2, rx * 1.25)
        for py in range(int(cy - ry - 1), int(cy + ry + 2)):
            for px in range(int(cx - rx - 1), int(cx + rx + 2)):
                if not (0 <= px < mc.w and 0 <= py < mc.h):
                    continue
                dx = (px + 0.5 - cx) / rx
                dy = (py + 0.5 - cy) / ry
                taper = 1.0 + 0.22 * max(0.0, dy) if k == n_tufts - 1 else (1.06 - 0.10 * dy)
                adj_x = dx * taper
                if adj_x * adj_x + dy * dy <= 1.0:
                    pts[(px, py)] = (dx, t0 + dy * 0.08, k)

    for (px, py), (dx, t, k) in pts.items():
        cl = rnd((px + seed) // 2, (py + k) // 3, seed + 19)
        lit = (-dx * 0.66) + (0.20 if (py % 4 in (0, 1)) else -0.16) + (cl - 0.48) * 0.45
        if not sunlit_left:
            lit -= 0.28
        is_mana_tip = t > 0.84 or (t > 0.74 and cl > 0.62)
        if is_mana_tip:
            mat = "teal" if lit > 0.05 else "glass"
            n = mc.ramp_len(mat)
            tone = (n - 1) if lit > 0.22 else (n - 2) if lit > -0.20 else max(3, n - 3)
        else:
            mat = "foliage" if (sunlit_left and lit > 0.34 and t < 0.55) else "teal"
            n = mc.ramp_len(mat)
            base = (4 if mat == "foliage" else 3) + tone_bias
            dt = 2 if lit > 0.52 else 1 if lit > 0.16 else 0 if lit > -0.22 else -1 if lit > -0.56 else -2
            tone = max(0, min(n - 1, base + dt))
        mc.P(px, py, mat, tone)

    for (px, py), (dx, t, _k) in pts.items():
        rt_out = (px + 1, py) not in pts
        dn_out = (px, py + 1) not in pts
        lf_out = (px - 1, py) not in pts
        g = mc.get(px, py)
        if g is None:
            continue
        if (rt_out and dx > 0.32 and t < 0.80) or (dn_out and t < 0.72 and dx > -0.15):
            mc.P(px, py, "teal", 0 if not sunlit_left else 1)
        elif lf_out and sunlit_left and t < 0.78 and g[1] < 2:
            mc.P(px, py, g[0], 2)


def _paint_crown_cluster(
    mc: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    tone_bias: int = 0,
    seed: int = 1,
    open_top_left: bool = True,
    cast_crease: bool = True,
) -> None:
    puffs = [
        (cx, cy, rx * 0.88, ry * 0.88),
        (cx - rx * 0.44, cy + ry * 0.10, rx * 0.58, ry * 0.64),
        (cx + rx * 0.44, cy + ry * 0.16, rx * 0.56, ry * 0.62),
        (cx - rx * 0.18, cy - ry * 0.36, rx * 0.56, ry * 0.56),
        (cx + rx * 0.22, cy - ry * 0.28, rx * 0.50, ry * 0.52),
        (cx - rx * 0.08, cy + ry * 0.36, rx * 0.60, ry * 0.52),
    ]
    pts: set[tuple[int, int]] = set()
    for pcx, pcy, prx, pry in puffs:
        for py in range(int(pcy - pry - 1), int(pcy + pry + 2)):
            for px in range(int(pcx - prx - 1), int(pcx + prx + 2)):
                if not (0 <= px < mc.w and 0 <= py < mc.h):
                    continue
                dx = (px + 0.5 - pcx) / max(1.0, prx)
                dy = (py + 0.5 - pcy) / max(1.0, pry)
                if dx * dx + dy * dy <= 1.0:
                    pts.add((px, py))

    if cast_crease:
        for px, py in pts:
            if (px, py + 1) not in pts:
                for dy_c in (1, 2):
                    g = mc.get(px, py + dy_c)
                    if g is not None and g[0] in ("foliage", "teal", "glass"):
                        mc.P(px, py + dy_c, "teal", 0 if dy_c == 1 else min(g[1], 1))

    for px, py in pts:
        nx = (px + 0.5 - cx) / max(1.0, rx)
        ny = (py + 0.5 - cy) / max(1.0, ry)
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny) * 0.85))
        sub_a = rnd((px + seed) // 2, (py + (px // 3)) // 2, seed + 31)
        sub_b = rnd((px + 2) // 3, (py + seed) // 3, seed + 53)
        lit = (-nx * 0.55 - ny * 0.62) + nz * 0.32 + (sub_a - 0.5) * 0.48 + (sub_b - 0.5) * 0.32
        if lit > 0.58 and sub_a > 0.52 and open_top_left:
            mat, tone = ("foliage", 6) if sub_b > 0.48 else ("teal", 5)
        else:
            mat = "foliage" if (lit > 0.12 and sub_b > 0.35) else "teal"
            n = mc.ramp_len(mat)
            base = (4 if mat == "foliage" else 3) + tone_bias
            dt = 2 if lit > 0.62 else 1 if lit > 0.24 else 0 if lit > -0.12 else -1 if lit > -0.46 else -2
            floor_t = 2 if (open_top_left and nx + ny < -0.15) else 0
            tone = max(floor_t, min(n - 1, base + dt))
        mc.P(px, py, mat, tone)

    for px, py in pts:
        if not any((px + ox, py + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            continue
        nx = (px + 0.5 - cx) / max(1.0, rx)
        ny = (py + 0.5 - cy) / max(1.0, ry)
        g = mc.get(px, py)
        if g is None:
            continue
        if ny > 0.34 or (nx > 0.42 and ny > -0.12):
            mc.P(px, py, "teal", 0 if ny > 0.62 else 1)
        elif open_top_left and (nx < 0.22 and ny < 0.10):
            mc.P(px, py, g[0], max(2, min(4, g[1])))
        else:
            mc.P(px, py, "teal", min(g[1], 2))


def _paint_rift_trunk_custom(
    mc: MaterialCanvas,
    trunk_segs: list[tuple[tuple[float, float], tuple[float, float], tuple[float, float], float, float]],
    roots: list[tuple[tuple[float, float], tuple[float, float], tuple[float, float], float, float]],
    fissures: list[tuple[tuple[float, float], tuple[float, float], tuple[float, float]]],
    root_tips: list[tuple[int, int, int]],
    base_cx: float,
) -> None:
    mc.ell(
        base_cx, 56.2, 18.0, 3.4,
        lambda x, y, dx, dy, _d: (
            ("kawara", 0 if dy > 0.35 else 1)
            if (dy > 0.22 or dx > 0.35)
            else ("moss", 2 if h32(x // 3, y // 2, 7) % 3 != 0 else 1)
        ),
    )

    trunk_pts: dict[tuple[int, int], float] = {}
    for p0, p1, p2, r0, r1 in trunk_segs:
        for i in range(29):
            t = i / 28.0
            cx, cy = _bezier(p0, p1, p2, t)
            rad = r0 * (1.0 - t) + r1 * t
            for py in range(int(cy - rad - 1), int(cy + rad + 2)):
                for px in range(int(cx - rad - 1), int(cx + rad + 2)):
                    if 0 <= px < mc.w and 0 <= py < mc.h:
                        dx = (px + 0.5 - cx) / max(1.0, rad)
                        dy = (py + 0.5 - cy) / max(1.0, rad * 0.85)
                        if dx * dx + dy * dy <= 1.0:
                            prev = trunk_pts.get((px, py))
                            if prev is None or dx < prev:
                                trunk_pts[(px, py)] = dx

    for (px, py), dx in trunk_pts.items():
        grain = h32((px + py // 2) // 2, py // 4, 53) % 5
        if dx > 0.60:
            mc.P(px, py, "darkwood", 1)
        elif dx > 0.22 or grain == 0:
            mc.P(px, py, "kawara", 0 if dx > 0.45 else 1)
        elif dx > -0.25:
            mc.P(px, py, "wood" if grain in (1, 2) else "kawara", 2)
        else:
            mc.P(px, py, "kawara" if grain != 4 else "wood", 3)

    for p0, p1, p2, r0, r1 in roots:
        for i in range(21):
            t = i / 20.0
            cx, cy = _bezier(p0, p1, p2, t)
            rad = r0 * (1.0 - t) + r1 * t
            for py in range(int(cy - rad - 1), int(cy + rad + 2)):
                for px in range(int(cx - rad - 1), int(cx + rad + 2)):
                    if 0 <= px < mc.w and 0 <= py < mc.h:
                        dx = (px + 0.5 - cx) / max(1.0, rad)
                        dy = (py + 0.5 - cy) / max(1.0, rad * 0.78)
                        if dx * dx + dy * dy <= 1.0:
                            if dy > 0.45 or dx > 0.65:
                                mc.P(px, py, "darkwood", 1)
                            elif dy < -0.18 and dx < 0.25:
                                mc.P(px, py, "kawara", 3)
                            elif dx < -0.15:
                                mc.P(px, py, "wood", 3)
                            else:
                                mc.P(px, py, "kawara", 1)

    for py in range(22, 31):
        for px in range(14, 50):
            g = mc.get(px, py)
            if g is not None and g[0] in ("kawara", "wood"):
                mc.P(px, py, g[0], max(0, g[1] - (2 if py < 28 else 1)))

    for fp0, fp1, fp2 in fissures:
        for i in range(25):
            t = i / 24.0
            fx, fy = _bezier(fp0, fp1, fp2, t)
            ix, iy = int(round(fx)), int(round(fy))
            for ox in (-2, -1, 0, 1):
                if mc.on(ix + ox, iy):
                    mc.P(ix + ox, iy, "navy", 1 if ox < 0 else 0)
            mc.P(ix - 1, iy, "glass", 5 if 0.18 < t < 0.85 else 4)
            mc.P(ix, iy, "glass", 6 if 0.28 < t < 0.76 else 5)

    for gx, gy, gw in root_tips:
        mc.R(gx, gy, gw, 1, "glass", 6)
        mc.P(gx + gw - 1, gy, "teal", 5)
        mc.R(gx, gy + 1, gw, 1, "glass", 5)
        mc.P(gx + gw - 1, gy + 1, "blue", 4)
        mc.R(gx, gy + 2, gw, 1, "blue", 2)
        mc.P(gx, gy + 2, "glass", 4)
        mc.R(gx + gw if gx < 31 else gx - 2, gy, 2, 2, "blue", 3)


def build_azure_willow_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Wind-swept right-rooted leaning azure willow with long left seafoam cascade."""
    mc = MaterialCanvas(64, 64, ramps)

    _paint_crown_cluster(mc, 30.0, 21.0, 19.5, 9.5, tone_bias=-2, seed=411, open_top_left=False, cast_crease=False)
    for p0, p1, p2, bias, sd, lit_l in (
        ((13.5, 19.5), (9.5, 34.0), (8.5, 49.0), -1, 421, True),
        ((21.5, 22.0), (19.5, 33.0), (18.8, 43.0), -2, 423, False),
        ((41.5, 23.0), (43.5, 33.5), (44.0, 43.0), -2, 427, False),
        ((49.5, 22.0), (53.0, 34.5), (53.5, 46.5), -1, 429, False),
    ):
        _paint_willow_bough(mc, p0, p1, p2, hw_top=4.2, hw_bot=2.4, tone_bias=bias, seed=sd, sunlit_left=lit_l)

    _paint_rift_trunk_custom(
        mc,
        trunk_segs=[
            ((35.5, 53.0), (31.0, 41.5), (27.5, 28.5), 6.2, 4.8),
            ((33.5, 43.0), (37.5, 39.5), (35.5, 35.5), 2.8, 2.2),
            ((27.0, 30.5), (20.5, 25.5), (15.5, 21.0), 3.9, 2.4),
            ((29.5, 31.5), (38.0, 27.5), (45.0, 24.0), 3.6, 2.3),
        ],
        roots=[
            ((30.5, 50.0), (22.0, 53.0), (13.5, 55.8), 3.3, 2.0),
            ((33.0, 51.5), (27.5, 55.2), (23.0, 57.5), 3.4, 2.1),
            ((36.8, 51.2), (40.5, 55.0), (43.5, 57.5), 3.4, 2.1),
            ((38.5, 49.5), (45.0, 52.2), (50.0, 54.8), 3.1, 1.9),
        ],
        fissures=[((28.0, 29.5), (31.5, 40.5), (35.2, 51.5))],
        root_tips=[(11, 54, 4), (21, 56, 4), (42, 56, 5), (48, 53, 4)],
        base_cx=33.0,
    )
    # Faceted right-shoulder crystal cluster
    mc.R(45, 48, 3, 2, "glass", 6)
    mc.R(44, 50, 4, 3, "glass", 4)
    mc.VL(47, 49, 4, "blue", 2)
    mc.foot_shadow(11, 57, 8, h=2, mat="ink", t=0)
    mc.foot_shadow(20, 59, 28, h=2, mat="ink", t=0)
    mc.foot_shadow(46, 56, 7, h=2, mat="ink", t=0)

    for p0, p1, p2, hwt, hwb, bias, sd, lit_l in (
        ((10.5, 16.5), (5.8, 32.0), (5.2, 51.0), 4.4, 1.6, 1, 431, True),
        ((17.2, 17.5), (13.2, 31.0), (12.5, 46.5), 4.1, 1.5, 1, 437, True),
        ((23.8, 17.0), (21.5, 26.0), (20.8, 36.5), 3.5, 1.4, 1, 441, True),
        ((38.8, 19.0), (40.5, 27.5), (41.2, 36.5), 3.4, 1.4, 0, 443, False),
        ((45.5, 19.5), (48.8, 32.0), (49.5, 44.5), 4.0, 1.5, 0, 447, False),
        ((51.8, 20.5), (56.8, 33.5), (57.5, 48.5), 4.0, 1.5, -1, 453, False),
    ):
        _paint_willow_bough(mc, p0, p1, p2, hw_top=hwt, hw_bot=hwb, tone_bias=bias, seed=sd, sunlit_left=lit_l)

    for cx, cy, rx, ry, bias, sd, open_tl in (
        (47.0, 17.0, 9.2, 7.0, -1, 461, False),
        (14.8, 14.5, 9.6, 7.2, 1, 467, True),
        (38.0, 13.0, 9.2, 6.8, 0, 471, True),
        (39.5, 19.2, 8.8, 6.4, 0, 473, False),
        (22.0, 17.2, 9.2, 6.6, 1, 479, True),
        (22.5, 9.8, 9.8, 7.0, 1, 483, True),
        (30.0, 8.5, 9.2, 6.5, 1, 489, True),
    ):
        _paint_crown_cluster(mc, cx, cy, rx, ry, tone_bias=bias, seed=sd, open_top_left=open_tl, cast_crease=True)

    cleanup_confetti(mc, passes=2)
    return mc


def build_azure_willow_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Low-bifurcated twin-bough azure willow framing a central glowing rift fork."""
    mc = MaterialCanvas(64, 64, ramps)

    _paint_crown_cluster(mc, 32.0, 21.5, 20.0, 9.2, tone_bias=-2, seed=511, open_top_left=False, cast_crease=False)
    for p0, p1, p2, bias, sd, lit_l in (
        ((14.5, 21.0), (11.0, 34.0), (10.5, 47.5), -1, 521, True),
        ((24.0, 23.0), (22.8, 32.0), (22.5, 40.0), -2, 523, False),
        ((39.5, 23.0), (41.0, 32.5), (41.5, 41.0), -2, 527, False),
        ((49.0, 20.5), (52.5, 34.0), (53.0, 48.0), -1, 529, False),
    ):
        _paint_willow_bough(mc, p0, p1, p2, hw_top=4.2, hw_bot=2.4, tone_bias=bias, seed=sd, sunlit_left=lit_l)

    _paint_rift_trunk_custom(
        mc,
        trunk_segs=[
            ((31.0, 53.0), (30.0, 46.5), (30.5, 40.5), 6.6, 5.8),
            ((29.0, 41.5), (22.5, 33.0), (17.0, 23.5), 4.6, 2.8),
            ((32.5, 41.5), (39.5, 33.5), (45.5, 23.5), 4.5, 2.7),
        ],
        roots=[
            ((26.5, 50.0), (19.5, 53.0), (13.5, 55.8), 3.3, 2.0),
            ((29.0, 51.8), (24.5, 55.5), (21.0, 57.8), 3.4, 2.1),
            ((33.0, 51.8), (37.5, 55.5), (41.0, 57.8), 3.4, 2.1),
            ((35.5, 50.0), (42.8, 52.5), (49.0, 55.2), 3.2, 2.0),
        ],
        fissures=[
            ((21.5, 29.0), (27.5, 39.5), (30.8, 51.5)),
            ((40.0, 29.5), (34.0, 39.5), (31.2, 46.5)),
        ],
        root_tips=[(11, 54, 4), (19, 56, 4), (40, 56, 5), (47, 53, 4)],
        base_cx=31.2,
    )
    # Glowing cyan crystal node right in the bifurcated fork crotch (x=29..33, y=36..41)
    mc.R(29, 36, 4, 2, "glass", 6)
    mc.R(29, 38, 4, 3, "glass", 5)
    mc.R(31, 38, 2, 3, "teal", 4)
    mc.R(16, 50, 3, 3, "glass", 5)
    mc.foot_shadow(11, 57, 7, h=2, mat="ink", t=0)
    mc.foot_shadow(18, 59, 28, h=2, mat="ink", t=0)
    mc.foot_shadow(45, 56, 7, h=2, mat="ink", t=0)

    for p0, p1, p2, hwt, hwb, bias, sd, lit_l in (
        ((11.5, 18.0), (6.5, 32.0), (6.0, 49.5), 4.3, 1.5, 1, 531, True),
        ((17.5, 19.0), (14.5, 31.0), (14.0, 45.0), 4.0, 1.5, 1, 537, True),
        ((31.2, 19.5), (31.0, 26.5), (30.8, 33.5), 3.3, 1.4, 1, 541, True),
        ((45.5, 18.5), (48.5, 31.5), (49.2, 45.5), 4.1, 1.5, 0, 547, False),
        ((51.5, 19.0), (56.8, 33.0), (57.5, 50.0), 4.2, 1.5, -1, 553, False),
    ):
        _paint_willow_bough(mc, p0, p1, p2, hw_top=hwt, hw_bot=hwb, tone_bias=bias, seed=sd, sunlit_left=lit_l)

    for cx, cy, rx, ry, bias, sd, open_tl in (
        (47.0, 15.8, 9.5, 7.2, -1, 561, False),
        (16.0, 15.5, 9.5, 7.2, 1, 567, True),
        (40.0, 10.5, 9.4, 6.8, 0, 571, True),
        (39.5, 18.5, 8.6, 6.2, 0, 573, False),
        (23.0, 18.2, 8.8, 6.4, 1, 579, True),
        (22.5, 10.2, 9.6, 6.8, 1, 583, True),
        (31.5, 11.5, 8.8, 6.2, 1, 589, True),
    ):
        _paint_crown_cluster(mc, cx, cy, rx, ry, tone_bias=bias, seed=sd, open_top_left=open_tl, cast_crease=True)

    cleanup_confetti(mc, passes=2)
    return mc


# ── 7 & 8: hg-w05-tree-crystal-maple-v2 & -v3 (48x48) ─────────────────────────


def _draw_maple_slate_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat_lit: str,
    mat_shd: str,
    *,
    t_hi: int = 5,
    t_mid: int = 3,
    t_lo: int = 1,
    max_y: int = 44,
) -> None:
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy, r = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ir = int(math.ceil(r)) + 1
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    dist = math.hypot(dx, dy)
                    px, py = int(round(cx + dx)), int(round(cy + dy))
                    if dist > r or py > max_y:
                        continue
                    n_lit = (-dx * 0.72 - dy * 0.68) / max(r, 0.8)
                    grain = ((px // 2) + (py // 4) + 7) % 5
                    if dist > r - 0.85 and (dx + dy) > 0.35:
                        c.P(px, py, mat_shd, max(0, t_lo - 1))
                    elif n_lit > 0.34:
                        c.P(px, py, mat_lit, t_hi if grain != 0 else t_hi - 1)
                    elif n_lit > -0.15:
                        c.P(px, py, mat_lit, t_mid if grain != 2 else t_mid + 1)
                    else:
                        c.P(px, py, mat_shd, t_lo + (1 if grain == 4 else 0))


def _draw_crystal_prism(
    c: MaterialCanvas,
    bx: int,
    by: int,
    tx: int,
    ty: int,
    half_w: float,
    mat: str,
    *,
    hi_mat: str | None = None,
    socket_mat: str | None = None,
) -> None:
    n = c.ramp_len(mat)
    hmat = hi_mat or mat
    hn = c.ramp_len(hmat)
    vx, vy = tx - bx, ty - by
    ln = max(math.hypot(vx, vy), 1.0)
    nx, ny = -vy / ln, vx / ln
    if nx + ny > 0:
        nx, ny = -nx, -ny
    steps = max(abs(vx), abs(vy), 2) * 2
    for s in range(steps + 1):
        u = s / steps
        w = half_w * (1.0 if u < 0.66 else max(0.30, (1.0 - u) / 0.34))
        cx, cy = bx + vx * u, by + vy * u
        span = int(math.ceil(w)) + 1
        for k in range(-span, span + 1):
            off = k * 0.5
            if abs(off) > w:
                continue
            px, py = int(round(cx + nx * off)), int(round(cy + ny * off))
            if u < 0.16 and socket_mat is not None:
                c.P(px, py, socket_mat, 1 if off > 0 else 0)
            elif u > 0.74 and off >= -0.25:
                c.P(px, py, hmat, hn - 1)
            elif abs(off) <= 0.45:
                c.P(px, py, hmat, hn - (1 if u > 0.35 else 2))
            elif off > 0:
                c.P(px, py, mat, min(n - 1, n - 2))
            else:
                c.P(px, py, mat, max(1, n - 5 if abs(off) > w - 0.65 else n - 4))


def _sculpt_foliage_lobes(
    c: MaterialCanvas,
    lobes: list[tuple[float, float, float, float, int]],
    ramp_stops: list[tuple[str, int]],
    *,
    seed: int = 11,
) -> None:
    lobe_owner: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    for idx, (cx, cy, rx, ry, bias) in enumerate(lobes):
        for y in range(max(0, int(cy - ry - 2)), min(c.h, int(cy + ry + 3))):
            for x in range(max(0, int(cx - rx - 2)), min(c.w, int(cx + rx + 3))):
                dx = (x + 0.5 - cx) / max(rx, 0.5)
                dy = (y + 0.5 - cy) / max(ry, 0.5)
                ang = int((math.atan2(dy, dx) + math.pi) * 3.4)
                scallop = 0.09 * (((h32(ang, idx, seed) % 5) - 2) / 2.0)
                d = dx * dx + dy * dy
                if d > 1.0 + scallop:
                    continue
                nz = math.sqrt(max(0.0, 1.08 - min(1.08, d)))
                pad = ((h32(x // 3, y // 3, seed + idx * 13) % 5) - 2) * 0.08
                lit = (-dx * 0.58 - dy * 0.68) * 0.78 + nz * 0.36 + bias * 0.13 + pad
                st = 5 if lit > 0.68 else 4 if lit > 0.36 else 3 if lit > 0.04 else 2 if lit > -0.28 else 1
                mat, tone = ramp_stops[st]
                c.P(x, y, mat, tone)
                lobe_owner[(x, y)] = (idx, dx, dy, d)

    for (x, y), (idx, _dx, dy, d) in list(lobe_owner.items()):
        if d > 0.60 and dy > 0.16:
            for oy, st in ((1, 0), (2, 1)):
                below = lobe_owner.get((x, y + oy))
                if below is not None and below[0] < idx:
                    c.P(x, y + oy, ramp_stops[st][0], ramp_stops[st][1])

    snap = set(lobe_owner.keys())
    for (x, y), (_idx, _dx, dy, _d) in lobe_owner.items():
        dn_out = (x, y + 1) not in snap
        rt_out = (x + 1, y) not in snap
        lf_out = (x - 1, y) not in snap
        if dn_out or (rt_out and dy > -0.05):
            st = 0 if (dn_out and dy > 0.25) else 1
            c.P(x, y, ramp_stops[st][0], ramp_stops[st][1])
        elif rt_out or (lf_out and dy > 0.35):
            c.P(x, y, ramp_stops[2][0], ramp_stops[2][1])


def build_crystal_maple_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Right-rooted sweeping slate crystal maple with extended left bough & right crystal cluster."""
    c = MaterialCanvas(48, 48, ramps)

    _draw_maple_slate_limb(c, [(26.5, 40, 4.4), (24.5, 34, 4.0), (22.5, 27, 3.5)], "ibushi", "kuro")
    _draw_maple_slate_limb(c, [(22, 30, 2.6), (13, 25, 2.1), (8, 21, 1.6)], "ibushi", "kuro")
    _draw_maple_slate_limb(c, [(24, 28, 2.5), (34, 22, 2.0), (39, 18, 1.6)], "ibushi", "kuro", t_hi=4)
    _draw_maple_slate_limb(c, [(23, 38, 2.5), (17, 42, 2.0), (12, 43, 1.5)], "ibushi", "kuro")
    _draw_maple_slate_limb(c, [(29, 38, 2.5), (34, 42, 2.0), (37, 43, 1.5)], "ibushi", "kuro", t_hi=4, t_mid=2)
    _draw_maple_slate_limb(c, [(26, 39, 2.2), (25, 43, 1.8)], "ibushi", "kuro", t_hi=4)

    maple_stops = [("maple", 0), ("maple", 1), ("maple", 3), ("red", 3), ("aka", 5), ("red", 5)]
    maple_lobes = [
        (37.0, 20.5, 8.6, 6.2, -2),
        (10.5, 23.5, 8.8, 6.2, 1),
        (32.5, 24.5, 8.0, 5.4, -1),
        (16.5, 25.5, 7.8, 5.2, 0),
        (34.5, 13.5, 8.8, 6.5, 0),
        (15.0, 14.5, 8.8, 6.5, 2),
        (26.5, 10.0, 9.8, 6.8, 1),
        (24.0, 18.5, 8.8, 5.8, 1),
    ]
    _sculpt_foliage_lobes(c, maple_lobes, maple_stops, seed=641)

    # Prominent right-base cyan mana crystal cluster + small left spur
    _draw_crystal_prism(c, 15, 43, 11, 39, 1.6, "teal", hi_mat="glass")
    _draw_crystal_prism(c, 31, 43, 37, 35, 2.0, "glass", hi_mat="glass", socket_mat="kuro")
    _draw_crystal_prism(c, 34, 43, 39, 38, 1.7, "teal", hi_mat="glass")
    _draw_crystal_prism(c, 28, 43, 30, 38, 1.5, "glass", hi_mat="glass")

    c.R(9, 43, 4, 2, "red", 3)
    c.R(19, 43, 3, 2, "maple", 3)
    c.foot_shadow(9, 45, 30, h=2, mat="ink", t=0)
    return c


def build_crystal_maple_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Low-forked twin-stem slate crystal maple with central crotch crystal & twin domes."""
    c = MaterialCanvas(48, 48, ramps)

    _draw_maple_slate_limb(c, [(22.5, 41, 4.8), (22.5, 35, 4.4)], "ibushi", "kuro")
    _draw_maple_slate_limb(c, [(21, 36, 3.2), (16, 29, 2.6), (12, 21, 2.0)], "ibushi", "kuro")
    _draw_maple_slate_limb(c, [(24, 36, 3.2), (31, 29, 2.6), (36, 21, 2.0)], "ibushi", "kuro", t_hi=4)
    _draw_maple_slate_limb(c, [(19, 39, 2.5), (14, 42, 2.0), (11, 43, 1.5)], "ibushi", "kuro")
    _draw_maple_slate_limb(c, [(26, 39, 2.5), (32, 42, 2.0), (36, 43, 1.5)], "ibushi", "kuro", t_hi=4, t_mid=2)

    maple_stops = [("maple", 0), ("maple", 1), ("maple", 3), ("red", 3), ("aka", 5), ("red", 5)]
    maple_lobes = [
        (37.0, 22.5, 8.5, 6.0, -2),
        (11.0, 22.0, 8.5, 6.0, 1),
        (31.0, 25.2, 7.8, 5.2, -1),
        (17.5, 25.0, 7.8, 5.2, 0),
        (24.5, 19.5, 8.5, 5.6, 0),
        (33.0, 12.2, 9.0, 6.5, 0),
        (16.0, 11.2, 9.2, 6.6, 2),
        (24.5, 13.8, 7.8, 5.5, 1),
    ]
    _sculpt_foliage_lobes(c, maple_lobes, maple_stops, seed=677)

    # Central root-crotch crystal + left root flare crystal cluster
    _draw_crystal_prism(c, 23, 43, 24, 35, 1.9, "glass", hi_mat="glass", socket_mat="kuro")
    _draw_crystal_prism(c, 15, 43, 10, 36, 1.9, "glass", hi_mat="glass", socket_mat="kuro")
    _draw_crystal_prism(c, 17, 43, 14, 39, 1.5, "teal", hi_mat="glass")
    _draw_crystal_prism(c, 33, 43, 37, 39, 1.6, "teal", hi_mat="glass")

    c.R(35, 43, 4, 2, "red", 3)
    c.R(27, 43, 3, 2, "maple", 3)
    c.foot_shadow(10, 45, 29, h=2, mat="ink", t=0)
    return c


# ── 9 & 10: hg-w05-tree-bloom-cherry-v2 & -v3 (48x48) ──────────────────────────


def _paint_cherry_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    w0: float,
    w1: float,
    mat: str,
    tones: tuple[int, int, int, int] = (0, 1, 3, 5),
) -> None:
    total_steps = sum(max(1, int(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) * 3)) for i in range(len(pts) - 1))
    step_idx = 0
    stamped: dict[tuple[int, int], float] = {}
    centers: dict[tuple[int, int], tuple[float, float]] = {}
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        seg_n = max(1, int(math.hypot(x1 - x0, y1 - y0) * 3))
        for k in range(seg_n + 1):
            t_seg = k / seg_n
            t_all = min(1.0, (step_idx + k) / max(1, total_steps))
            cx = x0 + (x1 - x0) * t_seg
            cy = y0 + (y1 - y0) * t_seg
            rad = max(1.05, (w0 + (w1 - w0) * t_all) * 0.5)
            r_ceil = int(math.ceil(rad + 0.6))
            for py in range(int(cy) - r_ceil, int(cy) + r_ceil + 1):
                for px in range(int(cx) - r_ceil, int(cx) + r_ceil + 1):
                    if not (0 <= px < c.w and 0 <= py < c.h):
                        continue
                    dx, dy = px + 0.5 - cx, py + 0.5 - cy
                    dist = math.hypot(dx, dy)
                    if dist <= rad and dist < stamped.get((px, py), 999.0):
                        stamped[(px, py)] = dist
                        centers[(px, py)] = (dx / max(rad, 0.5), dy / max(rad, 0.5))
        step_idx += seg_n

    t_deep, t_shd, t_mid, t_lit = tones
    for (px, py), (nx, ny) in centers.items():
        lit = nx * (-0.68) + ny * (-0.55)
        bark_mod = -0.14 if ((px // 2 + py // 3) % 4 == 0) else 0.08 if ((px // 2 + py // 4) % 5 == 1) else 0.0
        val = lit + bark_mod
        is_rim = any((px + ox, py + oy) not in centers for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_rim and (nx + ny > 0.25):
            c.P(px, py, mat, t_deep)
        elif val > 0.36:
            c.P(px, py, mat, t_lit)
        elif val > -0.06:
            c.P(px, py, mat, t_mid)
        elif val > -0.42:
            c.P(px, py, mat, t_shd)
        else:
            c.P(px, py, mat, t_deep)


def _paint_cherry_lobe(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str,
    tones: tuple[int, int, int, int],
    *,
    phase: float = 0.0,
    hi_mat: str | None = None,
    hi_t: int = 5,
    scallop: float = 0.11,
) -> None:
    pts: dict[tuple[int, int], tuple[float, float, float]] = {}
    x0, x1 = max(0, int(cx - rx * 1.25) - 1), min(c.w - 1, int(cx + rx * 1.25) + 1)
    y0, y1 = max(0, int(cy - ry * 1.25) - 1), min(c.h - 1, int(cy + ry * 1.25) + 1)
    for py in range(y0, y1 + 1):
        for px in range(x0, x1 + 1):
            dx = (px + 0.5 - cx) / max(rx, 0.5)
            dy = (py + 0.5 - cy) / max(ry, 0.5)
            ang = math.atan2(dy, dx)
            rad_mod = 1.0 + scallop * math.sin(3.0 * ang + phase) + (scallop * 0.65) * math.cos(5.0 * ang - phase * 1.3)
            d = (dx * dx + dy * dy) / (rad_mod * rad_mod)
            if d <= 1.0:
                pts[(px, py)] = (dx / rad_mod, dy / rad_mod, d)

    t_deep, t_shd, t_mid, t_lit = tones
    ip = int(round(phase * 3.0))
    for (px, py), (nx, ny, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d))
        lit = nx * (-0.58) + ny * (-0.76) + nz * 0.36
        pad_id = ((px + ip) // 3) * 7 + ((py + ip) // 2) * 13
        pad = 0.12 if (pad_id % 5 in (0, 3)) else (-0.11 if (pad_id % 5 == 2) else 0.0)
        v = lit + pad
        is_edge = any((px + ox, py + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            diag = nx + ny
            if diag >= 0.22 or ny >= 0.48:
                c.P(px, py, mat, t_deep)
            elif diag >= -0.22:
                c.P(px, py, mat, t_shd)
            else:
                c.P(px, py, mat, t_lit if v > 0.52 else t_mid)
        else:
            if v > 0.54:
                c.P(px, py, hi_mat or mat, hi_t if hi_mat else t_lit)
            elif v > 0.12:
                c.P(px, py, mat, t_mid)
            elif v > -0.28:
                c.P(px, py, mat, t_shd)
            else:
                c.P(px, py, mat, t_deep)


def build_bloom_cherry_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Left-rooted bonsai-curved dark kuro cherry with cascading right lavender-pink bough."""
    c = MaterialCanvas(48, 48, ramps)

    # Fallen petal drifts
    _paint_cherry_lobe(c, 10.5, 43.0, 4.4, 2.0, "pink", (1, 3, 4, 5), phase=0.8, hi_mat="coolwhite", hi_t=5)
    _paint_cherry_lobe(c, 26.0, 43.8, 4.2, 1.9, "pink", (2, 3, 4, 5), phase=1.9)
    _paint_cherry_lobe(c, 37.0, 42.8, 5.2, 2.2, "kawara", (2, 4, 5, 6), phase=2.5, hi_mat="pink", hi_t=4)

    # Left-shifted trunk curving gracefully right + extended weeping right limb
    _paint_cherry_limb(c, [(19.5, 43.5), (21.0, 34.5), (24.5, 25.0)], 6.4, 4.8, "kuro", (0, 1, 3, 5))
    _paint_cherry_limb(c, [(18.0, 41.0), (12.5, 44.0)], 3.5, 2.5, "kuro", (0, 1, 3, 4))
    _paint_cherry_limb(c, [(21.5, 41.0), (28.5, 44.0)], 3.5, 2.5, "kuro", (0, 1, 2, 4))
    for ly, lx in ((32, 20), (36, 19), (40, 18)):
        c.HL(lx, ly, 2, "kuro", 5)
        c.HL(lx + 2, ly + 1, 2, "kuro", 1)

    _paint_cherry_limb(c, [(22.0, 29.5), (13.5, 22.0)], 3.6, 2.6, "kuro", (0, 1, 3, 4))
    _paint_cherry_limb(c, [(24.5, 30.5), (35.5, 25.5)], 3.8, 2.7, "kuro", (0, 1, 2, 4))

    # Asymmetric blossom clusters (high sunlit left-center dome, cascading lower-right lavender-pink wing)
    _paint_cherry_lobe(c, 37.0, 24.5, 8.2, 6.0, "kawara", (1, 3, 5, 6), phase=1.5)
    _paint_cherry_lobe(c, 11.5, 20.5, 7.8, 5.8, "kawara", (2, 4, 5, 7), phase=2.2, hi_mat="pink", hi_t=4)
    _paint_cherry_lobe(c, 26.5, 24.8, 8.6, 5.4, "navy", (1, 3, 4, 5), phase=0.7, hi_mat="kawara", hi_t=6)

    _paint_cherry_lobe(c, 12.0, 14.0, 8.4, 6.2, "pink", (1, 3, 4, 5), phase=1.1, hi_mat="coolwhite", hi_t=5)
    _paint_cherry_lobe(c, 35.5, 17.5, 8.2, 6.0, "pink", (0, 2, 3, 5), phase=2.4)
    _paint_cherry_lobe(c, 25.0, 17.8, 8.8, 6.0, "pink", (1, 2, 4, 5), phase=1.8, hi_mat="coolwhite", hi_t=5)
    _paint_cherry_lobe(c, 29.5, 11.2, 7.8, 5.5, "kawara", (2, 4, 6, 7), phase=0.5, hi_mat="coolwhite", hi_t=5)
    _paint_cherry_lobe(c, 19.0, 8.8, 8.8, 5.8, "pink", (2, 3, 4, 5), phase=1.6, hi_mat="white", hi_t=6)

    c.foot_shadow(12, 45, 22, h=2, mat="ink", t=0)
    return c


def build_bloom_cherry_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Low twin-forked dark kuro cherry with dual-peaked pale-pink & cool-lavender crown."""
    c = MaterialCanvas(48, 48, ramps)

    _paint_cherry_lobe(c, 11.5, 42.8, 4.8, 2.1, "kawara", (2, 4, 5, 6), phase=1.2, hi_mat="pink", hi_t=4)
    _paint_cherry_lobe(c, 23.5, 44.0, 4.0, 1.8, "pink", (2, 3, 4, 5), phase=0.4, hi_mat="coolwhite", hi_t=5)
    _paint_cherry_lobe(c, 36.5, 43.0, 4.8, 2.1, "pink", (1, 3, 4, 5), phase=2.1)

    # Low bifurcated kuro base splitting at y=35 into wide left and right limbs
    _paint_cherry_limb(c, [(24.5, 43.5), (24.5, 35.5)], 7.0, 6.0, "kuro", (0, 1, 3, 5))
    _paint_cherry_limb(c, [(22.0, 41.0), (15.5, 44.0)], 3.6, 2.5, "kuro", (0, 1, 3, 4))
    _paint_cherry_limb(c, [(27.0, 41.0), (33.0, 44.0)], 3.6, 2.5, "kuro", (0, 1, 2, 4))
    _paint_cherry_limb(c, [(23.0, 36.5), (15.5, 28.0), (12.5, 22.0)], 4.4, 2.8, "kuro", (0, 1, 3, 5))
    _paint_cherry_limb(c, [(26.0, 36.5), (33.5, 28.5), (36.5, 22.5)], 4.2, 2.8, "kuro", (0, 1, 2, 4))
    c.HL(22, 39, 3, "kuro", 5)
    c.HL(17, 31, 2, "kuro", 5)
    c.HL(31, 32, 2, "kuro", 4)

    # Dual-peaked blossom canopy with central twilight saddle cleft
    _paint_cherry_lobe(c, 11.0, 22.5, 7.8, 5.8, "kawara", (2, 4, 5, 7), phase=0.8, hi_mat="pink", hi_t=4)
    _paint_cherry_lobe(c, 37.0, 23.0, 8.0, 5.8, "kawara", (1, 3, 5, 6), phase=1.9)
    _paint_cherry_lobe(c, 24.0, 24.0, 8.0, 5.2, "navy", (1, 3, 4, 5), phase=1.1, hi_mat="kawara", hi_t=6)

    _paint_cherry_lobe(c, 12.5, 15.5, 8.2, 6.0, "pink", (1, 3, 4, 5), phase=1.7, hi_mat="coolwhite", hi_t=5)
    _paint_cherry_lobe(c, 35.5, 16.2, 8.2, 6.0, "pink", (0, 2, 3, 5), phase=0.6)
    _paint_cherry_lobe(c, 24.0, 17.5, 8.2, 5.6, "pink", (1, 2, 4, 5), phase=2.3, hi_mat="coolwhite", hi_t=5)
    _paint_cherry_lobe(c, 16.0, 9.5, 8.4, 5.6, "pink", (2, 3, 4, 5), phase=0.9, hi_mat="white", hi_t=6)
    _paint_cherry_lobe(c, 32.0, 10.5, 8.2, 5.6, "kawara", (2, 4, 6, 7), phase=2.0, hi_mat="coolwhite", hi_t=5)

    c.foot_shadow(14, 45, 21, h=2, mat="ink", t=0)
    return c


# ── 11 & 12: hg-w05-tree-sapling-duo-v2 & -v3 (32x32) ──────────────────────────


def _sculpt_sapling_limb(mc: MaterialCanvas, pts: Sequence[tuple[float, float, float]], *, mat: str = "wood") -> None:
    samples: list[tuple[float, float, float, float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        dist = max(1.0, math.hypot(x1 - x0, y1 - y0))
        tx, ty = (x1 - x0) / dist, (y1 - y0) / dist
        steps = int(math.ceil(dist * 2.5))
        for s in range(steps + 1):
            u = s / float(steps)
            samples.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u, tx, ty))

    best: dict[tuple[int, int], tuple[float, float]] = {}
    for cx, cy, rad, tx, ty in samples:
        nx, ny = -ty, tx
        if nx * 0.72 + ny * 0.69 < 0:
            nx, ny = -nx, -ny
        ir = int(math.ceil(rad + 1.0))
        for py in range(int(cy) - ir, int(cy) + ir + 1):
            for px in range(int(cx) - ir, int(cx) + ir + 1):
                if not (0 <= px < mc.w and 0 <= py < mc.h):
                    continue
                dx, dy = (px + 0.5) - cx, (py + 0.5) - cy
                if dx * dx + dy * dy <= rad * rad:
                    across = (dx * nx + dy * ny) / max(0.75, rad)
                    along = cx * 0.25 + cy * 0.35
                    prev = best.get((px, py))
                    if prev is None or across < prev[0]:
                        best[(px, py)] = (across, along)

    for (px, py), (across, along) in best.items():
        band = int(math.floor(along / 2.3)) % 3
        if across < -0.44:
            tone = 5 if band == 0 else 4
        elif across < 0.08:
            tone = 4 if band == 1 else 3
        elif across < 0.54:
            tone = 3 if band == 0 else 1
        else:
            tone = 0 if band == 2 else 1
        mc.P(px, py, mat, tone)


def _sculpt_sapling_lobe(
    mc: MaterialCanvas,
    puffs: Sequence[tuple[float, float, float, float]],
    *,
    mat: str = "teal",
    mix_mat: str | None = "foliage",
    tone_shift: int = 0,
) -> None:
    min_x = min(cx - rx for cx, cy, rx, ry in puffs)
    max_x = max(cx + rx for cx, cy, rx, ry in puffs)
    min_y = min(cy - ry for cx, cy, rx, ry in puffs)
    max_y = max(cy + ry for cx, cy, rx, ry in puffs)
    gcx, gcy = 0.5 * (min_x + max_x), 0.5 * (min_y + max_y)
    grx, gry = max(2.0, 0.5 * (max_x - min_x)), max(2.0, 0.5 * (max_y - min_y))

    mask: dict[tuple[int, int], tuple[float, float, float, int]] = {}
    for idx, (cx, cy, rx, ry) in enumerate(puffs):
        for py in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 2))):
            for px in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 2))):
                if not (0 <= px < mc.w and 0 <= py < mc.h):
                    continue
                sdx, sdy = (px + 0.5 - cx) / max(0.8, rx), (py + 0.5 - cy) / max(0.8, ry)
                d2 = sdx * sdx + sdy * sdy
                if d2 <= 1.0:
                    lz = math.sqrt(max(0.0, 1.0 - d2))
                    local_lit = -0.45 * sdx - 0.58 * sdy + 0.42 * lz
                    prev = mask.get((px, py))
                    if prev is None or local_lit > prev[2]:
                        mask[(px, py)] = (sdx, sdy, local_lit, idx)

    for (px, py) in mask:
        for ox, oy in ((0, 1), (1, 1)):
            nx, ny = px + ox, py + oy
            if (nx, ny) not in mask:
                existing = mc.get(nx, ny)
                if existing and existing[0] in ("teal", "foliage", "green", "moss"):
                    mc.P(nx, ny, existing[0], max(0, min(existing[1], 1)))

    for (px, py), (_sdx, _sdy, local_lit, idx) in mask.items():
        gx, gy = (px + 0.5 - gcx) / grx, (py + 0.5 - gcy) / gry
        gz = math.sqrt(max(0.0, 1.0 - min(1.0, 0.7 * gx * gx + 0.8 * gy * gy)))
        score = 0.62 * (-0.58 * gx - 0.78 * gy + 0.34 * gz) + 0.38 * local_lit
        use_mat = mix_mat if (mix_mat and idx % 2 == 1 and score < 0.42) else mat
        n_len = mc.ramp_len(use_mat)
        hi = min(n_len - 1, (n_len - 1) + tone_shift)
        lit, mid, shd, deep = max(2, hi - 1), max(2, hi - 2), max(1, hi - 3), max(0, hi - 4)
        t = hi if score > 0.78 else lit if score > 0.32 else mid if score > -0.14 else shd if score > -0.50 else deep

        up_out = (px, py - 1) not in mask
        dn_out = (px, py + 1) not in mask
        lf_out = (px - 1, py) not in mask
        rt_out = (px + 1, py) not in mask
        if dn_out and gy > 0.08:
            t = deep if (gx > -0.10 or gy > 0.48) else min(t, shd)
        elif rt_out and gx > 0.25 and gy > -0.22:
            t = min(t, shd if gy < 0.25 else deep)
        elif (up_out or lf_out) and (gx + gy < 0.22):
            t = max(t, mid if (gx + gy > -0.28) else lit)
            if t == hi and (up_out and lf_out):
                t = lit
        mc.P(px, py, use_mat, max(0, min(n_len - 1, t)))


def _sculpt_slate_block(mc: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, *, seed: int = 1) -> None:
    for ly in range(top_h):
        inset_l = 2 if ly == 0 else (1 if ly == 1 else 0)
        inset_r = 2 if ly == 0 else (1 if ly in (1, top_h - 1) else 0)
        for lx in range(inset_l, w - inset_r):
            px, py = x + lx, y + ly
            _, t = tex_cluster(px, py, "stone", 4, s=seed, scale=3, amt=0.34)
            if ly == top_h - 1 and lx < w - inset_r - 2:
                t = 5 if lx > inset_l + 2 else 6
            elif ly == 0 and lx > w // 2:
                t = 3
            mc.P(px, py, "stone", max(2, min(6, t)))
    for fy in range(front_h):
        py = y + top_h + fy
        inset_l = 1 if fy == front_h - 1 else 0
        inset_r = 1 if fy >= front_h - 2 else 0
        for lx in range(inset_l, w - inset_r):
            px = x + lx
            nx = lx / float(max(1, w - 1))
            base_t = 3 if nx < 0.34 else (2 if nx < 0.70 else 1)
            _, t = tex_cluster(px, py, "stone", base_t, s=seed + 19, scale=3, amt=0.28)
            if fy == 0:
                t = 1 if nx < 0.65 else 0
            elif fy == front_h - 1:
                t = 0 if nx > 0.30 else 1
            mc.P(px, py, "stone", max(0, min(5, t)))


def _sculpt_mana_shard_pebble(mc: MaterialCanvas, x: int, y: int) -> None:
    rows: list[tuple[int, Sequence[tuple[str, int]]]] = [
        (1, [("glass", 5), ("glass", 6), ("glass", 5)]),
        (0, [("glass", 5), ("glass", 6), ("glass", 6), ("blue", 4), ("blue", 3)]),
        (0, [("glass", 4), ("glass", 5), ("blue", 4), ("blue", 3), ("blue", 2), ("blue", 1)]),
        (0, [("blue", 4), ("blue", 4), ("blue", 3), ("blue", 2), ("blue", 1), ("blue", 1)]),
        (0, [("blue", 3), ("blue", 3), ("blue", 2), ("blue", 2), ("blue", 1), ("blue", 0)]),
        (1, [("blue", 1), ("blue", 1), ("blue", 0), ("blue", 0)]),
    ]
    for dy, (dx0, pixels) in enumerate(rows):
        for i, (m, t) in enumerate(pixels):
            mc.P(x + dx0 + i, y + dy, m, t)


def build_sapling_duo_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Shorter left sapling + taller right-center sapling + front-right blue mana shard pebble."""
    mc = MaterialCanvas(32, 32, ramps)

    _sculpt_slate_block(mc, 5, 24, 19, top_h=3, front_h=2, seed=71)
    for py in range(23, 27):
        for px in range(7, 22):
            if (px - 14) ** 2 / 54.0 + (py - 24.8) ** 2 / 4.2 <= 1.0:
                _, mt = tex_cluster(px, py, "moss", 3 if py <= 24 else 2, s=73, scale=3, amt=0.35)
                mc.P(px, py, "moss", 4 if (py == 23 and px < 16) else max(1, min(4, mt)))

    # Shorter leaning left sapling
    _sculpt_sapling_limb(mc, [(11.0, 26.5, 1.5), (9.2, 22.0, 1.4), (7.8, 17.0, 1.2)], mat="wood")
    _sculpt_sapling_limb(mc, [(7.5, 26.8, 1.2), (9.6, 25.0, 1.3)], mat="wood")

    # Taller right-center sapling + forked bough + glowing teal sap vein
    _sculpt_sapling_limb(mc, [(16.5, 27.0, 1.4), (19.0, 25.0, 1.9), (19.2, 18.5, 1.7), (20.2, 11.5, 1.5)], mat="wood")
    _sculpt_sapling_limb(mc, [(21.5, 26.8, 1.3), (19.4, 24.8, 1.6)], mat="wood")
    _sculpt_sapling_limb(mc, [(19.0, 18.2, 1.3), (15.0, 14.5, 1.2)], mat="wood")
    for vx, vy, vt in ((18, 20, 5), (18, 21, 4), (19, 21, 5), (19, 22, 3)):
        mc.P(vx, vy, "teal", vt)

    # Faceted blue mana shard pebble on the front-right!
    _sculpt_mana_shard_pebble(mc, 22, 21)

    # Shorter left sapling crown lobes
    _sculpt_sapling_lobe(mc, [(10.5, 17.0, 3.3, 2.7), (12.2, 17.8, 2.5, 2.2)], mat="foliage", mix_mat="teal", tone_shift=-1)
    _sculpt_sapling_lobe(mc, [(5.2, 16.5, 3.5, 2.8), (7.5, 17.2, 3.1, 2.5)], mat="teal", mix_mat="foliage")
    _sculpt_sapling_lobe(mc, [(7.6, 13.2, 3.8, 2.9), (10.2, 14.0, 3.0, 2.5)], mat="teal", mix_mat="foliage")

    # Taller right-center sapling crown lobes
    _sculpt_sapling_lobe(mc, [(23.5, 12.2, 4.2, 3.3), (25.8, 13.2, 3.0, 2.5)], mat="foliage", mix_mat="teal", tone_shift=-1)
    _sculpt_sapling_lobe(mc, [(14.5, 12.5, 4.0, 3.1), (17.2, 13.5, 3.4, 2.7)], mat="teal", mix_mat="foliage")
    _sculpt_sapling_lobe(mc, [(19.8, 10.8, 4.5, 3.4), (22.5, 11.5, 3.2, 2.7)], mat="teal", mix_mat="foliage")
    _sculpt_sapling_lobe(mc, [(18.2, 6.4, 4.4, 3.3), (21.2, 7.0, 3.6, 2.8), (15.8, 7.8, 3.0, 2.5)], mat="teal", mix_mat="foliage")

    mc.foot_shadow(5, 28, 23, h=2, mat="ink", t=0)
    mc.foot_shadow(8, 29, 18, h=1, mat="ink", t=0)
    return mc


def build_sapling_duo_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): V-diverging twin saplings cradling a central faceted blue mana shard pebble."""
    mc = MaterialCanvas(32, 32, ramps)

    _sculpt_slate_block(mc, 6, 24, 20, top_h=3, front_h=2, seed=89)
    for py in range(23, 27):
        for px in range(8, 24):
            if (px - 16) ** 2 / 60.0 + (py - 24.8) ** 2 / 4.2 <= 1.0:
                _, mt = tex_cluster(px, py, "moss", 3 if py <= 24 else 2, s=97, scale=3, amt=0.35)
                mc.P(px, py, "moss", 4 if (py == 23 and px < 17) else max(1, min(4, mt)))

    # V-diverging left & right saplings arching outward from shared mossy stone bed
    _sculpt_sapling_limb(mc, [(13.0, 26.8, 1.5), (11.5, 23.0, 1.8), (9.8, 17.5, 1.6), (8.5, 11.8, 1.4)], mat="wood")
    _sculpt_sapling_limb(mc, [(8.5, 26.8, 1.3), (11.2, 24.8, 1.5)], mat="wood")
    for vx, vy, vt in ((10, 19, 5), (10, 20, 4), (11, 20, 4)):
        mc.P(vx, vy, "teal", vt)

    _sculpt_sapling_limb(mc, [(19.5, 26.8, 1.4), (21.2, 23.0, 1.6), (23.0, 18.0, 1.4), (24.2, 13.8, 1.2)], mat="wood")
    _sculpt_sapling_limb(mc, [(23.8, 26.8, 1.2), (21.4, 25.0, 1.3)], mat="wood")

    # Central foreground blue mana crystal pebble wedged between the V-diverging trunks!
    _sculpt_mana_shard_pebble(mc, 13, 21)

    # Left arching sapling crown
    _sculpt_sapling_lobe(mc, [(12.8, 12.2, 4.0, 3.2), (15.0, 13.2, 3.0, 2.5)], mat="foliage", mix_mat="teal", tone_shift=-1)
    _sculpt_sapling_lobe(mc, [(4.8, 12.5, 3.8, 3.0), (7.5, 13.5, 3.4, 2.7)], mat="teal", mix_mat="foliage")
    _sculpt_sapling_lobe(mc, [(8.8, 7.2, 4.4, 3.3), (11.8, 7.8, 3.5, 2.8), (6.2, 8.4, 3.0, 2.5)], mat="teal", mix_mat="foliage")

    # Right arching sapling crown
    _sculpt_sapling_lobe(mc, [(26.2, 15.8, 3.5, 2.8), (27.8, 16.8, 2.5, 2.2)], mat="foliage", mix_mat="teal", tone_shift=-1)
    _sculpt_sapling_lobe(mc, [(19.8, 15.2, 3.6, 2.8), (22.2, 16.0, 3.2, 2.6)], mat="teal", mix_mat="foliage")
    _sculpt_sapling_lobe(mc, [(22.8, 11.2, 4.0, 3.1), (25.5, 12.0, 3.2, 2.6)], mat="teal", mix_mat="foliage")

    mc.foot_shadow(6, 28, 20, h=2, mat="ink", t=0)
    mc.foot_shadow(9, 29, 15, h=1, mat="ink", t=0)
    return mc


# ── fitsWhereBaseFits Cell-Mask Enforcement & Validation ──────────────────────


BUILDERS = {
    "hg-w05-tree-rift-oak-v2": build_rift_oak_v2,
    "hg-w05-tree-rift-oak-v3": build_rift_oak_v3,
    "hg-w05-tree-prism-pine-v2": build_prism_pine_v2,
    "hg-w05-tree-prism-pine-v3": build_prism_pine_v3,
    "hg-w05-tree-azure-willow-v2": build_azure_willow_v2,
    "hg-w05-tree-azure-willow-v3": build_azure_willow_v3,
    "hg-w05-tree-crystal-maple-v2": build_crystal_maple_v2,
    "hg-w05-tree-crystal-maple-v3": build_crystal_maple_v3,
    "hg-w05-tree-bloom-cherry-v2": build_bloom_cherry_v2,
    "hg-w05-tree-bloom-cherry-v3": build_bloom_cherry_v3,
    "hg-w05-tree-sapling-duo-v2": build_sapling_duo_v2,
    "hg-w05-tree-sapling-duo-v3": build_sapling_duo_v3,
}


def apply_base_cell_mask(var_img: Image.Image, base_img: Image.Image, item_id: str) -> Image.Image:
    """Clear any 16x16 cell (rx, ry) where basePng has alpha.max() == 0 and verify non-mirror distinctness."""
    base_arr = np.array(base_img.convert("RGBA"), dtype=np.uint8)
    var_arr = np.array(var_img.convert("RGBA"), dtype=np.uint8)
    assert var_arr.shape == base_arr.shape, f"{item_id}: shape mismatch {var_arr.shape} != {base_arr.shape}"
    h, w, _ = base_arr.shape
    for ry in range(h // 16):
        for rx in range(w // 16):
            y0, y1 = ry * 16, (ry + 1) * 16
            x0, x1 = rx * 16, (rx + 1) * 16
            if base_arr[y0:y1, x0:x1, 3].max() == 0:
                var_arr[y0:y1, x0:x1, :] = 0
            else:
                assert var_arr[y0:y1, x0:x1, 3].max() > 0, f"{item_id}: lost occupied 16x16 cell ({rx},{ry})"

    assert not np.array_equal(var_arr, base_arr), f"{item_id} identical to basePng!"
    assert not np.array_equal(var_arr, np.fliplr(base_arr)), f"{item_id} is horizontally mirrored basePng!"
    return Image.fromarray(var_arr, mode="RGBA")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    catalog = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = catalog["batches"]["hg05_v01"]["items"]

    generated: dict[str, np.ndarray] = {}
    by_variant_of: dict[str, list[str]] = {}

    for item in items:
        item_id = item["id"]
        base_png_path = CAT_DIR / item["basePng"]
        base_img = Image.open(base_png_path).convert("RGBA")
        canvas = BUILDERS[item_id](ramps)
        raw_img = canvas.to_image() if hasattr(canvas, "to_image") else None
        if raw_img is None:
            out_path = OUT_DIR / f"{item_id}.png"
            canvas.save(out_path)
            raw_img = Image.open(out_path).convert("RGBA")
        masked_img = apply_base_cell_mask(raw_img, base_img, item_id)
        out_path = OUT_DIR / f"{item_id}.png"
        masked_img.save(out_path)
        generated[item_id] = np.array(masked_img, dtype=np.uint8)
        by_variant_of.setdefault(item["variantOf"], []).append(item_id)
        print(f"Generated {out_path.name} ({masked_img.width}x{masked_img.height})")

    for base_id, sibs in by_variant_of.items():
        assert len(sibs) == 2, f"Expected 2 siblings for {base_id}, got {sibs}"
        a, b = generated[sibs[0]], generated[sibs[1]]
        assert not np.array_equal(a, b), f"{sibs[0]} == {sibs[1]}"
        assert not np.array_equal(a, np.fliplr(b)), f"{sibs[0]} is mirrored {sibs[1]}"


if __name__ == "__main__":
    main()
