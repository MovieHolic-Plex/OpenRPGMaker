#!/usr/bin/env python3
"""Blank-slate fresh redraw of hg-w05-tree-rift-oak (64x64 px = 4x4 tiles).

Craft rules enforced:
- 100% locked to harness/object-gen-v2/palettes/hunter-gate.json (pv=0, av=0, #000000=0).
- ZERO smooth concentric ellipses / radial distance blobs / cartoon balloon lobes.
- ZERO thick continuous dark dividing lines across the canopy.
- ZERO transparent sky pinholes inside the canopy, trunk junction, or root base.
- 5-bough 3/4 oak silhouette modeled after mc-c-city-tree-keyaki.png & hg-w05-tree-crystal-maple.png
  (distinct top crown dome, upper-left & upper-right shoulder boughs, lower-left, center-overhang,
  and lower-right boughs with serrated outer leaf tips) sculpted 100% from overlapping irregular
  2-5px stepped leaf-tuft pixel stamps and open top-left sel-out.
- Gnarled 3/4 split oak trunk with diagonal glowing cyan mana rift, staggered back vs front
  buttress roots with visible 3/4 top bevel planes, 3/4 mossy base stones, crisp 3-plane
  hexagonal 3/4 cyan mana crystal prisms, and 2px opaque grounded base shadow.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image


ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_PATH = (
    ROOT
    / "tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b01/pieces/hg-w05-tree-rift-oak.png"
)


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int, int]] = set()
    for name, cols in data["ramps"].items():
        rgba_list = [hex_to_rgba(c) for c in cols]
        ramps[name] = rgba_list
        allowed.update(rgba_list)
    return ramps, allowed


class SteppedPixelCanvas:
    """Pure discrete pixel/cluster canvas without any smooth ellipse or radial blob helpers."""

    def __init__(self, w: int, h: int, allowed: set[tuple[int, int, int, int]]) -> None:
        self.w = w
        self.h = h
        self.allowed = allowed
        self.px: list[list[tuple[int, int, int, int]]] = [
            [(0, 0, 0, 0) for _ in range(w)] for _ in range(h)
        ]

    def put(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c[3] != 0 and c not in self.allowed:
                raise ValueError(f"Palette violation color: {c}")
            self.px[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def hspan(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, c)

    def stamp_rows(self, ox: int, oy: int, rows: list[str], cmap: dict[str, tuple[int, int, int, int]]) -> None:
        """Stamp an explicit ASCII pixel cluster (2-5px tufts, prisms, stones, bark plates)."""
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch not in (".", " "):
                    self.put(ox + dx, oy + dy, cmap[ch])

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        flat: list[tuple[int, int, int, int]] = []
        for row in self.px:
            flat.extend(row)
        img.putdata(flat)
        return img


# Irregular 2-5px stepped oak leaf-tuft stamps (serrated notched corners, zero smooth arcs)
TUFT_TEMPLATES: dict[str, list[str]] = {
    "oak_5x3_a": [
        ".HHM.",
        "HMMMS",
        ".MSS.",
    ],
    "oak_5x3_b": [
        "HHMM.",
        ".MMMS",
        ".SMSS",
    ],
    "oak_5x4_crown": [
        ".HHM.",
        "HHHMM",
        "MMMSS",
        ".SSS.",
    ],
    "oak_6x4_dome": [
        ".HHHM.",
        "HHHHMM",
        ".MMMSS",
        "..SSS.",
    ],
    "oak_4x3_l": [
        ".HHM",
        "HMMS",
        ".MSS",
    ],
    "oak_4x3_r": [
        "HHM.",
        "MMMS",
        "SMS.",
    ],
    "oak_4x2_tip": [
        ".HHM",
        "HMSS",
    ],
    "oak_3x3_notch": [
        ".HM",
        "HMS",
        ".SS",
    ],
    "oak_3x2_sprig": [
        "HH.",
        ".MS",
    ],
    "oak_3x2_r": [
        ".HM",
        "MSS",
    ],
}


def paint_tuft(
    cv: SteppedPixelCanvas,
    x: int,
    y: int,
    kind: str,
    hi: tuple[int, int, int, int],
    mid: tuple[int, int, int, int],
    sh: tuple[int, int, int, int],
) -> None:
    cv.stamp_rows(x, y, TUFT_TEMPLATES[kind], {"H": hi, "M": mid, "S": sh})


def draw_grounded_shadow(cv: SteppedPixelCanvas, R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """Opaque 2px stepped contact shadow + solid dark under-root hollow fill (zero sky pinholes!)."""
    s0 = R["ink"][0]       # #0e1724 core contact shadow
    s1 = R["ink"][1]       # #1e2736 outer 1px shadow rim
    hollow = R["darkwood"][0]  # #120d14 recessed dark root-cavern shadow behind roots/stones

    # Solid dark under-root recess behind stones/roots (y=52..58, x=15..48) so zero sky gaps poke through
    cv.hspan(18, 45, 53, hollow)
    cv.hspan(16, 47, 54, hollow)
    cv.hspan(14, 49, 55, hollow)
    cv.hspan(12, 50, 56, hollow)
    cv.hspan(11, 51, 57, s0)

    # 2px grounded contact shadow across the staggered 3/4 base (y=58..61)
    cv.hspan(10, 53, 58, s0)
    cv.put(9, 58, s1)
    cv.put(54, 58, s1)

    cv.hspan(11, 53, 59, s0)
    cv.put(10, 59, s1)
    cv.put(54, 59, s1)

    cv.hspan(15, 51, 60, s0)
    cv.put(14, 60, s1)
    cv.put(52, 60, s1)

    # Staggered front shadow lobes under front root claws & center rift stone (y=61)
    cv.hspan(19, 35, 61, s0)
    cv.put(18, 61, s1)
    cv.put(36, 61, s1)
    cv.hspan(39, 47, 61, s0)
    cv.put(38, 61, s1)
    cv.put(48, 61, s1)


def draw_back_roots_and_stones(cv: SteppedPixelCanvas, R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """Back-plane 3/4 roots and mossy slab stones (y=49..58) set higher than front roots."""
    w = R["wood"]
    dw = R["darkwood"]
    st = R["stone"]
    ms = R["moss"]

    # Back-left buttress root receding up-left (y=49..55)
    cv.stamp_rows(
        15,
        49,
        [
            "....TTMM..",
            "..TTMMMMS.",
            ".TMMMMSSSD",
            "TMMMSSSDDD",
            "MMSSSDDDD.",
            ".SSDDDD...",
        ],
        {"T": w[5], "M": w[4], "S": w[2], "D": dw[1]},
    )

    # Back-right gnarled root flare (y=50..55)
    cv.stamp_rows(
        40,
        50,
        [
            "..TTMM....",
            ".TMMMMS...",
            "MMMMSSSSD.",
            "MMSSSSSDDD",
            ".SSDDDDDD.",
        ],
        {"T": w[4], "M": w[3], "S": w[2], "D": dw[1]},
    )

    # Back-left mossy 3/4 stone boulder (x=9..17, y=53..58) with clear flat top plane + moss cap
    cv.stamp_rows(
        9,
        53,
        [
            "..LLhh...",
            ".LhhTTt..",
            "MmTTTTFFD",
            "smFFFfffD",
            ".DfffffD0",
            "..000000.",
        ],
        {
            "L": ms[5],
            "h": ms[4],
            "M": ms[3],
            "m": ms[2],
            "s": ms[1],
            "T": st[5],
            "t": st[4],
            "F": st[3],
            "f": st[2],
            "D": st[1],
            "0": st[0],
        },
    )


def draw_trunk_and_mana_rift(cv: SteppedPixelCanvas, R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """Asymmetrical gnarled 3/4 oak trunk split by a diagonal glowing cyan mana rift + staggered front roots."""
    w = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    gl = R["glass"]
    tl = R["teal"]
    cw = R["coolwhite"]
    ms = R["moss"]

    trunk_cmap = {
        "0": dw[1],  # #1e161e deep bark crevice / shaded right sel-out
        "1": w[0],   # #1b1520 under-canopy shadow & rift inner wall
        "2": w[1],   # #2e222d dark bark
        "3": w[2],   # #413138 mid-dark bark furrow
        "4": w[3],   # #564346 mid bark plate
        "5": w[4],   # #6e5a58 lit bark ridge
        "6": w[5],   # #89746f 3/4 top-left sunlit bark bevel
        "7": cd[4],  # #a4938c bright 3/4 root top plane
        "r": tl[1],  # #144a50 dark teal bark rim
        "R": tl[3],  # #3c9888 bright teal-cyan rim glow on bark
        "g": gl[1],  # #162a4a deep rift recess
        "G": gl[2],  # #224868 rift outer cyan
        "c": gl[3],  # #346a86 rift mid cyan
        "C": gl[4],  # #5490a8 rift bright cyan
        "B": gl[5],  # #86b8c8 rift plasma glow
        "W": gl[6],  # #c4e0e4 rift core
        "H": cw[5],  # #eaf2fb rift hot spark
    }

    trunk_rows = [
        # y=31..36: wide upper bough crotch solidly seated into under-canopy shadow
        ".11122111111111221111.....",  # 31
        ".122332211111122332210....",  # 32
        "..123432111gG112333210....",  # 33
        "..23454311rCBg12343210....",  # 34
        "...2455321RCBGr2344210....",  # 35
        "...246542rBWHc1344320.....",  # 36
        # y=37..46: gnarled twisted bark plates + diagonal mana rift + socket for right crystal at y=43..45
        "...356643RBHWGr354320.....",  # 37
        "...35654rCWHBg245430......",  # 38
        "...246531cWHBR345420......",  # 39
        "..2456642rBWHc354320......",  # 40
        "..3567653RGWBR454320......",  # 41
        "..3577643rBWHc345420......",  # 42
        "..24665421cHWBr453rCg.....",  # 43 <- crystal socket flush with right crystal base!
        "..2356653rCWBGr453CBg.....",  # 44
        "..2456753RBHWc2454cGg.....",  # 45
        ".23567652rCWBg13565320....",  # 46
        # y=47..52: broad flaring 3/4 root collar & rift splitting down into base stones
        ".246776431gWHBr3566430....",  # 47
        ".24676542rCBWG135765320...",  # 48
        "2457765320RGWc1246764320..",  # 49
        "24676543101gCg1135775420..",  # 50
        "246654321011g110246764320.",  # 51
        ".24543210011110024665320..",  # 52
    ]
    cv.stamp_rows(19, 31, trunk_rows, trunk_cmap)

    # Front-left 3/4 buttress root claw (x=18..28, y=52..59) — clear sunlit 3/4 top bevel ('7'/'6')
    cv.stamp_rows(
        18,
        52,
        [
            "...6776532.",
            "..677654320",
            ".677654320.",
            ".567654320.",
            "..46654320.",
            "..3454320..",
            "...23320...",
        ],
        trunk_cmap,
    )

    # Front-right 3/4 buttress root claw (x=35..46, y=52..59) — staggered forward-right with top bevel
    cv.stamp_rows(
        35,
        52,
        [
            ".357764320..",
            "..357765320.",
            "..2467764320",
            "...246765430",
            "....24665430",
            "....13554320",
            ".....123320.",
        ],
        trunk_cmap,
    )

    # Stepped 2-4px moss cushions sitting on top bevels of the root collar
    cv.stamp_rows(
        21,
        49,
        [
            ".LHM.",
            "HMSS.",
        ],
        {"L": ms[5], "H": ms[4], "M": ms[2], "S": ms[1]},
    )
    cv.stamp_rows(
        38,
        50,
        [
            "HHM..",
            ".MSSS",
        ],
        {"H": ms[4], "M": ms[3], "S": ms[1]},
    )


def draw_stones_and_crystals(cv: SteppedPixelCanvas, R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """3/4 mossy boulders & crisp 3-plane hexagonal mana crystal prisms (top cap + lit left + dark right)."""
    st = R["stone"]
    ms = R["moss"]
    gl = R["glass"]
    tl = R["teal"]
    cw = R["coolwhite"]

    crys_map = {
        "H": cw[5],  # #eaf2fb bright 3/4 top termination rim
        "W": gl[6],  # #c4e0e4 3/4 top bevel plane
        "B": gl[5],  # #86b8c8 lit upper-left prism facet
        "C": gl[4],  # #5490a8 mid cyan facet ridge
        "c": gl[3],  # #346a86 shaded lower-right prism facet
        "G": gl[2],  # #224868 deep underside facet
        "g": gl[1],  # #162a4a dark glass sel-out (bottom/right only)
        "T": tl[5],  # #a4dcc0 secondary teal crystal 3/4 top plane
        "t": tl[4],  # #6cbca0 teal lit left facet
        "m": tl[3],  # #3c9888 teal mid facet
        "d": tl[1],  # #144a50 teal dark right/base sel-out
    }

    # 1. Mid-right 3/4 hexagonal mana crystal bursting diagonally out of the right bark socket (x=38..52, y=39..46)
    cv.stamp_rows(
        38,
        39,
        [
            ".........HHWW.",
            ".......HHWWWBc",
            ".....HHWWBBCcG",
            "...HHWWBBCccGg",
            ".HHWBBBCcccGg.",
            "WWBBBCcccGGg..",
            "BBBCcccGGgg...",
            ".ccccGGgg.....",
        ],
        crys_map,
    )

    # Secondary smaller lower-right crystal spur (x=42..51, y=46..50)
    cv.stamp_rows(
        42,
        46,
        [
            "....HHWW.",
            "..HHWWBcG",
            ".WBBBCcGg",
            "BBCccGGg.",
        ],
        crys_map,
    )

    # 2. Left base 3/4 crystal cluster (x=13..22, y=44..57) — tilted hexagonal prism with clear 3/4 top cap
    cv.stamp_rows(
        13,
        44,
        [
            ".HHWW....",
            "HWWWWc...",
            "HWBBCcc..",
            ".BBBCccG.",
            ".WBBCccG.",
            "..BBCccGg",
            "..BCccGGg",
            "...ccGGg.",
        ],
        crys_map,
    )
    # Front-left smaller emerald-teal mana prism overlapping in front (x=15..22, y=50..58)
    cv.stamp_rows(
        15,
        50,
        [
            ".HTTW..",
            "HTTTTd.",
            "Httmmd.",
            ".ttmmdd",
            ".ttmmdd",
            "..tmmdd",
            "..mmdd.",
            "...dd..",
        ],
        crys_map,
    )

    # 3. Center-front 3/4 mossy boulder wedged in the glowing rift root hollow (x=26..36, y=52..59)
    stone_map = {
        "L": ms[5],
        "M": ms[4],
        "m": ms[2],
        "s": ms[1],
        "T": st[5],
        "t": st[4],
        "F": st[3],
        "f": st[2],
        "D": st[1],
        "0": st[0],
    }
    cv.stamp_rows(
        26,
        52,
        [
            "...LMMtt..",
            "..LMMmTTt.",
            ".MmmTTTTFD",
            "smmFFFFFFD",
            ".sfFFFFfD0",
            "..DffffD00",
            "...00000..",
        ],
        stone_map,
    )

    # 4. Right base 3/4 crystal prism + mossy anchor stone (x=43..54, y=49..59)
    cv.stamp_rows(
        43,
        49,
        [
            ".....HHWW..",
            "....HWWWWc.",
            "..HTTWBBCcG",
            ".HTttBBCcGg",
            ".ttmmBCcGGg",
            ".tmmddccGg.",
            "..mdd..gg..",
        ],
        crys_map,
    )
    cv.stamp_rows(
        46,
        54,
        [
            "..LMMt..",
            ".MMmTTFD",
            ".smFFffD",
            "..DfffD0",
            "...0000.",
        ],
        stone_map,
    )


def draw_oak_canopy(cv: SteppedPixelCanvas, R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """5-Dome Keyaki/Oak 3/4 Canopy with 100% solid interior & crisp 2-5px stepped leaf-tuft stamps.

    Combines:
    - True multi-dome outer oak silhouette (like mc-c-city-tree-keyaki.png): distinct top central
      crown dome (y=2..9), bold outer step down to upper-left (y=8..18) and upper-right (y=8..18)
      boughs, crisp side indentations at y=18..19, and 3 scalloped lower overhanging boughs
      (left y=19..34, center-front y=17..35, right y=19..35) solidly overlapping the trunk collar!
    - 100% solid dark under-canopy core (zero interior sky holes!).
    - Dense overlapping 2-5px stepped leaf-tuft pixel stamps (TUFT_TEMPLATES) with cohesive lit
      top-left crowns, serrated leaf teeth, broken dark under-bough crevices, subtle cyan mana
      bounce light directly above the trunk rift & right crystal, and open top-left sel-out.
    """
    fl = R["foliage"]
    gr = R["green"]
    tl = R["teal"]

    # -------------------------------------------------------------------------
    # STEP A: 100% Solid 5-Dome Stepped Silhouette Core (zero math circles, zero interior holes!)
    # Notice the distinct outer steps between the top dome (x=19..41 at y=3..7) and the
    # flanking left/right shoulder boughs (flaring out at y=8..16), then indenting at y=17..18
    # before flaring out into the broad lower oak boughs (y=19..35)!
    # -------------------------------------------------------------------------
    core_spans: list[tuple[int, int, int, tuple[int, int, int, int]]] = [
        # Top central crown dome (y=3..7) — rises distinctly above the side shoulders!
        (23, 36, 3, fl[3]),
        (20, 39, 4, fl[2]),
        (19, 40, 5, fl[2]),
        (18, 41, 6, fl[2]),
        (17, 42, 7, fl[1]),
        # Upper-left & upper-right shoulder boughs flare outward (y=8..16)
        (11, 50, 8, fl[2]),
        (9, 53, 9, fl[2]),
        (7, 55, 10, fl[2]),
        (6, 56, 11, fl[1]),
        (6, 57, 12, fl[1]),
        (5, 57, 13, fl[1]),
        (6, 57, 14, fl[1]),
        (6, 56, 15, fl[1]),
        (7, 55, 16, fl[1]),
        # Bold outer bough waist clefts on left & right (y=17..18) — interior stays 100% solid!
        (9, 53, 17, fl[0]),
        (8, 54, 18, fl[0]),
        # Lower-left, center-heart & lower-right boughs flare out wide (y=19..30)
        (5, 57, 19, fl[1]),
        (4, 59, 20, fl[1]),
        (3, 59, 21, fl[1]),
        (3, 60, 22, fl[1]),
        (3, 60, 23, fl[1]),
        (4, 59, 24, fl[1]),
        (4, 59, 25, fl[1]),
        (5, 58, 26, fl[1]),
        (5, 58, 27, fl[0]),
        (6, 57, 28, fl[0]),
        (7, 56, 29, fl[0]),
        (8, 55, 30, fl[0]),
        # Scalloped 3-lobe lower overhang (y=31..35) solidly covering trunk top y=31..35!
        # Left overhang (x=9..21), Center overhang (x=21..40), Right overhang (x=40..54)
        (9, 53, 31, fl[0]),
        (10, 20, 32, fl[0]), (22, 39, 32, fl[0]), (41, 52, 32, fl[0]),
        (12, 18, 33, fl[0]), (23, 38, 33, fl[0]), (42, 50, 33, fl[0]),
        (24, 36, 34, fl[0]), (43, 48, 34, fl[0]),
    ]
    for x0, x1, y, col in core_spans:
        cv.hspan(x0, x1, y, col)

    # Ensure zero sky pinholes at canopy-to-trunk transition (x=21..41, y=32..34)
    cv.hspan(20, 41, 32, fl[0])
    cv.hspan(21, 40, 33, fl[0])

    # -------------------------------------------------------------------------
    # STEP B: Sculpt each of the 5 3/4 oak boughs back-to-front using cohesive overlapping
    # 2-5px stepped leaf-tuft stamps (rich connected sun crowns -> stepped midtones -> deep crevices)
    # -------------------------------------------------------------------------

    # 1. Upper-right shoulder bough (x=38..58, y=7..17)
    ur_tufts = [
        (41, 7, "oak_5x3_a", fl[5], fl[4], fl[2]),
        (46, 7, "oak_5x3_b", fl[5], fl[4], fl[2]),
        (50, 9, "oak_4x3_r", fl[4], fl[3], fl[2]),
        (39, 9, "oak_5x4_crown", fl[5], fl[4], fl[2]),
        (44, 10, "oak_5x3_a", fl[5], fl[4], fl[2]),
        (49, 11, "oak_5x3_b", fl[4], fl[3], fl[1]),
        (53, 11, "oak_4x3_r", fl[3], fl[2], fl[1]),
        (41, 13, "oak_5x3_b", fl[4], fl[3], fl[1]),
        (46, 13, "oak_5x3_b", fl[3], fl[2], fl[1]),
        (52, 14, "oak_4x3_r", fl[3], fl[2], fl[0]),
    ]
    for x, y, kind, hi, mid, sh in ur_tufts:
        paint_tuft(cv, x, y, kind, hi, mid, sh)

    # 2. Lower-right overhanging bough (x=39..60, y=18..34) — shaded side + cyan crystal uplight at bottom
    lr_tufts = [
        (43, 18, "oak_5x3_a", fl[5], fl[4], fl[2]),
        (48, 18, "oak_5x3_b", fl[4], fl[3], fl[2]),
        (53, 19, "oak_4x3_r", fl[4], fl[3], fl[1]),
        (41, 20, "oak_6x4_dome", fl[5], fl[4], fl[2]),
        (47, 21, "oak_5x3_a", fl[4], fl[3], fl[2]),
        (52, 21, "oak_5x3_b", fl[3], fl[2], fl[1]),
        (56, 21, "oak_4x3_r", fl[3], fl[2], fl[0]),
        (40, 24, "oak_5x3_a", fl[4], fl[3], fl[1]),
        (45, 24, "oak_5x3_b", fl[4], fl[3], fl[1]),
        (50, 24, "oak_5x3_b", fl[3], fl[2], fl[1]),
        (55, 24, "oak_4x3_r", fl[2], fl[1], fl[0]),
        (41, 27, "oak_5x3_b", fl[3], fl[2], fl[1]),
        (46, 27, "oak_5x3_a", fl[3], fl[2], fl[0]),
        (51, 27, "oak_4x3_r", fl[2], fl[1], fl[0]),
        # Subtle cyan-mana uplight on the lowest right tufts overhanging the glowing rift crystal!
        (41, 30, "oak_5x3_a", tl[3], tl[2], fl[0]),
        (46, 30, "oak_5x3_b", tl[2], fl[2], fl[0]),
        (43, 32, "oak_4x2_tip", tl[3], tl[2], fl[0]),
    ]
    for x, y, kind, hi, mid, sh in lr_tufts:
        paint_tuft(cv, x, y, kind, hi, mid, sh)

    # Deep broken under-bough shadow teeth separating upper-right from lower-right bough
    cv.stamp_rows(
        41,
        16,
        [
            ".dd.mDDm.dd..",
            "DDdd.mDDddDD.",
        ],
        {"D": fl[0], "d": fl[1], "m": fl[2]},
    )

    # 3. Top central crown dome (x=17..42, y=2..15) — tallest sunlit oak crown!
    uc_tufts = [
        (23, 2, "oak_5x3_a", fl[6], fl[5], fl[4]),
        (28, 2, "oak_5x3_b", fl[6], fl[5], fl[3]),
        (33, 3, "oak_4x3_r", fl[5], fl[4], fl[3]),
        (19, 4, "oak_5x3_a", fl[6], fl[5], fl[4]),
        (24, 4, "oak_6x4_dome", fl[6], fl[5], fl[4]),
        (30, 5, "oak_5x4_crown", fl[5], fl[4], fl[3]),
        (35, 6, "oak_5x3_b", fl[5], fl[4], fl[2]),
        (18, 7, "oak_5x3_a", fl[5], fl[4], fl[3]),
        (23, 8, "oak_5x3_b", fl[5], fl[4], fl[3]),
        (28, 8, "oak_5x3_a", fl[5], fl[4], fl[2]),
        (34, 9, "oak_5x3_b", fl[4], fl[3], fl[2]),
        (21, 10, "oak_5x3_b", fl[4], fl[3], fl[2]),
        (27, 11, "oak_5x3_b", fl[4], fl[3], fl[1]),
        (33, 11, "oak_4x3_r", fl[3], fl[2], fl[1]),
    ]
    for x, y, kind, hi, mid, sh in uc_tufts:
        paint_tuft(cv, x, y, kind, hi, mid, sh)

    # Broken deep-crevice shadow pockets under the top crown dome (y=13..15)
    cv.stamp_rows(
        20,
        13,
        [
            ".dd..DD...dd..DD.",
            "..DDdd.DD..ddDD..",
        ],
        {"D": fl[0], "d": fl[1]},
    )

    # 4. Upper-left sun-drenched shoulder bough (x=5..22, y=7..17)
    ml_tufts = [
        (11, 7, "oak_5x3_a", fl[6], fl[5], fl[4]),
        (8, 9, "oak_5x3_a", fl[6], fl[5], fl[4]),
        (13, 9, "oak_5x4_crown", fl[6], fl[5], fl[3]),
        (5, 11, "oak_4x3_l", fl[6], fl[5], fl[3]),
        (9, 11, "oak_6x4_dome", fl[6], fl[5], fl[3]),
        (15, 11, "oak_5x3_b", fl[5], fl[4], fl[2]),
        (6, 14, "oak_5x3_a", fl[5], fl[4], fl[2]),
        (12, 14, "oak_5x3_b", fl[4], fl[3], fl[2]),
        (17, 14, "oak_4x3_r", fl[4], fl[3], fl[1]),
    ]
    for x, y, kind, hi, mid, sh in ml_tufts:
        paint_tuft(cv, x, y, kind, hi, mid, sh)

    # Broken under-bough shadow pocket under upper-left shoulder (y=16..18)
    cv.stamp_rows(
        8,
        16,
        [
            ".dd.mDDm.dd.",
            "DDdd.mDDddD.",
        ],
        {"D": fl[0], "d": fl[1], "m": fl[2]},
    )

    # 5. Lower-left overhanging sun-lit bough (x=2..22, y=18..33)
    ll_tufts = [
        (5, 18, "oak_5x3_a", fl[6], fl[5], fl[3]),
        (10, 18, "oak_5x3_b", fl[6], fl[5], fl[3]),
        (15, 19, "oak_5x3_b", fl[5], fl[4], fl[2]),
        (3, 20, "oak_4x3_l", fl[6], fl[5], fl[3]),
        (7, 20, "oak_6x4_dome", fl[6], fl[5], fl[3]),
        (13, 21, "oak_5x3_a", fl[5], fl[4], fl[2]),
        (3, 23, "oak_5x3_a", fl[5], fl[4], fl[2]),
        (8, 24, "oak_5x3_b", fl[5], fl[4], fl[2]),
        (14, 24, "oak_5x3_b", fl[4], fl[3], fl[1]),
        (5, 26, "oak_5x3_a", fl[4], fl[3], fl[2]),
        (10, 27, "oak_5x3_b", fl[4], fl[3], fl[1]),
        (15, 27, "oak_4x3_r", fl[3], fl[2], fl[1]),
        (8, 29, "oak_5x3_b", fl[3], fl[2], fl[1]),
        (13, 30, "oak_5x3_b", fl[3], fl[2], fl[0]),
        (11, 32, "oak_4x2_tip", fl[3], fl[2], fl[0]),
    ]
    for x, y, kind, hi, mid, sh in ll_tufts:
        paint_tuft(cv, x, y, kind, hi, mid, sh)

    # 6. Center-front massive oak heart bough (x=19..41, y=15..34) overhanging the split rift trunk!
    cf_tufts = [
        (22, 15, "oak_5x3_a", fl[6], fl[5], fl[3]),
        (27, 15, "oak_5x3_b", fl[5], fl[4], fl[3]),
        (33, 15, "oak_5x3_b", fl[5], fl[4], fl[2]),
        (20, 17, "oak_5x3_a", fl[6], fl[5], fl[3]),
        (24, 17, "oak_6x4_dome", fl[6], fl[5], fl[3]),
        (30, 18, "oak_5x3_a", fl[5], fl[4], fl[2]),
        (35, 18, "oak_5x3_b", fl[4], fl[3], fl[1]),
        (19, 20, "oak_4x3_l", fl[5], fl[4], fl[3]),
        (23, 21, "oak_5x3_a", fl[5], fl[4], fl[3]),
        (28, 21, "oak_5x3_b", fl[5], fl[4], fl[2]),
        (33, 21, "oak_5x3_b", fl[4], fl[3], fl[2]),
        (37, 22, "oak_4x3_r", fl[3], fl[2], fl[1]),
        (21, 24, "oak_5x3_b", fl[5], fl[4], fl[2]),
        (26, 24, "oak_5x3_a", fl[4], fl[3], fl[2]),
        (31, 24, "oak_5x3_b", fl[4], fl[3], fl[1]),
        (36, 25, "oak_4x3_r", fl[3], fl[2], fl[0]),
        (22, 27, "oak_5x3_a", fl[4], fl[3], fl[1]),
        (27, 27, "oak_5x3_b", fl[4], fl[3], fl[1]),
        (32, 27, "oak_5x3_b", fl[3], fl[2], fl[0]),
        (23, 30, "oak_5x3_b", fl[3], fl[2], fl[0]),
        # Glowing cyan mana bounce light kissing the under-leaves right above the split trunk rift!
        (28, 30, "oak_5x3_a", tl[4], tl[3], fl[1]),
        (33, 30, "oak_4x3_r", tl[2], fl[2], fl[0]),
        (27, 32, "oak_4x2_tip", tl[4], tl[2], fl[0]),
    ]
    for x, y, kind, hi, mid, sh in cf_tufts:
        paint_tuft(cv, x, y, kind, hi, mid, sh)

    # -------------------------------------------------------------------------
    # STEP C: Crisp protruding 2-3px outer oak-leaf sprigs & warm crown glints
    # -------------------------------------------------------------------------
    sprigs = [
        # Top crown serrated oak tips
        (22, 2, "oak_3x2_sprig", fl[5], fl[6], fl[4]),
        (31, 2, "oak_3x2_r", fl[5], fl[5], fl[3]),
        # Left shoulder & lower-left serrated tips
        (10, 7, "oak_3x2_sprig", fl[5], fl[5], fl[3]),
        (5, 10, "oak_3x2_sprig", fl[5], fl[5], fl[3]),
        (2, 21, "oak_3x3_notch", fl[5], fl[5], fl[3]),
        (4, 26, "oak_3x2_r", fl[4], fl[3], fl[1]),
        # Right shoulder & lower-right serrated tips
        (49, 7, "oak_3x2_r", fl[4], fl[4], fl[2]),
        (56, 11, "oak_3x3_notch", fl[3], fl[2], fl[1]),
        (59, 20, "oak_3x3_notch", fl[3], fl[2], fl[0]),
        (58, 25, "oak_3x2_r", fl[2], fl[1], fl[0]),
        # Warm sun glints (2-3px cohesive highlights on top-left of main domes)
        (25, 4, "oak_3x2_sprig", gr[5], fl[6], fl[5]),
        (11, 10, "oak_3x2_sprig", gr[5], fl[6], fl[5]),
        (25, 17, "oak_3x2_sprig", gr[5], fl[6], fl[5]),
        (8, 20, "oak_3x2_sprig", gr[5], fl[6], fl[4]),
    ]
    for x, y, kind, hi, mid, sh in sprigs:
        paint_tuft(cv, x, y, kind, hi, mid, sh)

    # -------------------------------------------------------------------------
    # STEP D: Open Top-Left Sel-Out + Grounded Bottom-Right Canopy Sel-Out
    # -------------------------------------------------------------------------
    canopy_set = set(fl) | set(gr) | {tl[2], tl[3], tl[4], tl[5]}
    snap = [row[:] for row in cv.px]
    for y in range(1, 36):
        for x in range(1, 62):
            c = snap[y][x]
            if c[3] == 0 or c not in canopy_set:
                continue
            up_empty = snap[y - 1][x][3] == 0
            left_empty = snap[y][x - 1][3] == 0
            down_empty = snap[y + 1][x][3] == 0
            right_empty = snap[y][x + 1][3] == 0

            if down_empty and y >= 25 and not up_empty:
                if c in (fl[3], fl[4], fl[5], fl[6], gr[4], gr[5]):
                    cv.put(x, y, fl[1])
            elif right_empty and x >= 50 and not left_empty:
                if c in (fl[3], fl[4], fl[5], fl[6]):
                    cv.put(x, y, fl[1])
            elif (up_empty or left_empty) and c in (fl[6], gr[5]):
                # Open top-left sel-out: crisp mid-emerald contour (fl[4]/fl[5]), never black!
                cv.put(x, y, fl[4] if (up_empty and left_empty) else fl[5])


def build_sprite() -> Image.Image:
    ramps, allowed = load_ramps()
    cv = SteppedPixelCanvas(64, 64, allowed)

    draw_grounded_shadow(cv, ramps)
    draw_back_roots_and_stones(cv, ramps)
    draw_trunk_and_mana_rift(cv, ramps)
    draw_stones_and_crystals(cv, ramps)
    draw_oak_canopy(cv, ramps)

    return cv.to_image()


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img = build_sprite()
    img.save(OUT_PATH, format="PNG")
    print(f"Saved {OUT_PATH} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
