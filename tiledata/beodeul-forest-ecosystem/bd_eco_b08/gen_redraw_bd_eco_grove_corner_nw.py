#!/usr/bin/env python3
"""Blank-slate fresh redraw of bd-eco-grove-corner-nw (80x80 px = 5x5 tiles).

Sculpts an L-shaped 3/4 northwest forest corner grove framing an open southeast
glade pocket, locked 100% to palette_oak_ecosystem_24.json:
  - Grand anchor oak at top-left (x=04..50, y=03..54)
  - Medium broadleaf tree extending east along top-right (x=42..76, y=06..48)
  - Overlapping medium tree extending south along bottom-left (x=04..44, y=32..76)
  - Clean beveled 3/4 mossy slate boulder + lush radiating fern tuft at the inner L-elbow

Craft guarantees:
  - Zero radial distance fields, zero ellipses/blobs, zero gumdrop domes.
  - Every foliage lobe is built strictly from overlapping stepped 2-5px pixel
    leaf-tuft bitmaps across 4 crisp 45-deg top-left value planes with open
    top-left sel-out, staggered bough heights, and deep inter-lobe crevices.
  - Water-tight grounded mossy L-verge (zero internal transparent pinholes)
    with a crisp 2px dark base contact shadow.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parent
PALETTE_PATH = ROOT.parent / "palette_oak_ecosystem_24.json"
OUT_PATH = ROOT / "pieces" / "bd-eco-grove-corner-nw.png"

W, H = 80, 80

HEX = {
    # Foliage & moss ramp (dark -> sunlit)
    "F0": "#071d1b",
    "F1": "#133120",
    "F2": "#254d2c",
    "F3": "#366324",
    "F4": "#587937",
    "F5": "#94b353",
    # Bark & root ramp (dark -> sunlit)
    "B0": "#2e2016",
    "B1": "#4c3620",
    "B2": "#70502e",
    "B3": "#967042",
    # Slate boulder ramp (dark -> sunlit)
    "S0": "#2b3934",
    "S1": "#6f7c78",
    "S2": "#929491",
    "S3": "#b4c8b0",
    "S4": "#d9d2be",
}


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {k: hex_to_rgba(v) for k, v in HEX.items()}
TRANSPARENT = (0, 0, 0, 0)


# Hand-authored serrated 2-5px pixel leaf-tuft templates (zero ellipses, zero 1px dots).
TUFTS: dict[str, list[str]] = {
    # Generous sunlit Beodeul crown cap (11x6) with jagged stepped leaf notches
    "cap_xxl": [
        "...###.###.",
        ".##########",
        "###########",
        "##########.",
        ".#######...",
        "..####.....",
    ],
    # Bold sunlit Keyaki/Beodeul crown cap (9x5)
    "cap_xl": [
        "..###.##.",
        ".########",
        "#########",
        "#######..",
        ".####....",
    ],
    # Sunlit 45-deg NW cap (7x4)
    "cap_m": [
        "..###..",
        ".######",
        "#######",
        "####...",
    ],
    # Left-jutting serrated leaf cluster (6x4)
    "left_j": [
        ".###..",
        "#####.",
        "######",
        "..###.",
    ],
    # Right-jutting serrated leaf cluster (6x4)
    "right_j": [
        "..###.",
        ".#####",
        "######",
        ".###..",
    ],
    # Double-notched Keyaki leaf shingle (8x4)
    "notch_w": [
        ".###.##.",
        "########",
        ".#######",
        "..####..",
    ],
    # Compact stepped leaf shingle (5x3)
    "step_m": [
        ".###.",
        "#####",
        "###..",
    ],
    # Stepped right shingle (5x3)
    "step_r": [
        ".###.",
        "#####",
        "..###",
    ],
    # Broad mid-canopy core block with serrated flanks (9x5)
    "core_b": [
        "..#####..",
        ".########",
        "#########",
        ".########",
        "..###.##.",
    ],
    # Deep overhang skirt tuft (8x3)
    "skirt": [
        ".######.",
        "########",
        "..#####.",
    ],
    # Small 3-4px leaf step (4x2)
    "chip": [
        ".###",
        "###.",
    ],
    # Crisp 2-3px leaf-grain step notch (3x1)
    "grain": [
        "###",
    ],
}


class PixelGrid:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[str | None]] = [[None for _ in range(w)] for _ in range(h)]

    def set_px(self, x: int, y: int, key: str | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = key

    def get_px(self, x: int, y: int) -> str | None:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return None

    def stamp_bitmap(self, x0: int, y0: int, rows: list[str], mapping: dict[str, str]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in mapping:
                    self.set_px(x0 + dx, y0 + dy, mapping[ch])

    def stamp_tuft(self, x0: int, y0: int, kind: str, key: str) -> None:
        rows = TUFTS[kind]
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    self.set_px(x0 + dx, y0 + dy, key)


def sculpt_lobe(
    g: PixelGrid,
    ox: int,
    oy: int,
    stamps: list[tuple[int, int, str, str]],
) -> None:
    for dx, dy, kind, color_key in stamps:
        g.stamp_tuft(ox + dx, oy + dy, kind, color_key)


def make_grand_lobe(g: PixelGrid, ox: int, oy: int, mode: str = "apex") -> None:
    """~21x15 high-contrast Beodeul oak foliage lobe matching bd-eco-grove-duo-overlap (8.9)."""
    if mode == "apex":
        stamps = [
            # Bottom-right overhang & deep inter-lobe crease (ONLY bottom/right)
            (5, 11, "skirt", "F0"),
            (11, 10, "skirt", "F0"),
            (2, 10, "skirt", "F1"),
            (8, 9, "core_b", "F1"),
            (14, 6, "right_j", "F1"),
            # F2 shaded lower-right foliage clusters
            (1, 7, "left_j", "F2"),
            (5, 7, "core_b", "F2"),
            (12, 5, "right_j", "F2"),
            (14, 3, "step_r", "F2"),
            # F3 rich oak-green mid-plane tufts
            (0, 5, "left_j", "F3"),
            (4, 5, "core_b", "F3"),
            (11, 4, "notch_w", "F3"),
            (3, 8, "step_m", "F3"),
            # F4 warm moss-green upper-mid stepped tufts (open top-left sel-out)
            (0, 3, "left_j", "F4"),
            (3, 2, "core_b", "F4"),
            (10, 2, "notch_w", "F4"),
            (5, 6, "step_m", "F4"),
            (11, 4, "step_r", "F4"),
            # F5 bold sunlit 45-deg top-left cap + crisp 2-3px F4 leaf-grain steps
            (2, 0, "cap_xxl", "F5"),
            (1, 2, "cap_m", "F5"),
            (6, 2, "grain", "F4"),
            (10, 2, "grain", "F4"),
            (3, 5, "grain", "F4"),
        ]
    elif mode == "flank":
        stamps = [
            (4, 10, "skirt", "F0"),
            (10, 9, "skirt", "F0"),
            (2, 9, "skirt", "F1"),
            (7, 8, "core_b", "F1"),
            (13, 5, "right_j", "F1"),
            (0, 6, "left_j", "F2"),
            (5, 6, "core_b", "F2"),
            (11, 4, "right_j", "F2"),
            (0, 4, "left_j", "F3"),
            (4, 4, "core_b", "F3"),
            (10, 3, "right_j", "F3"),
            (1, 2, "left_j", "F4"),
            (4, 1, "notch_w", "F4"),
            (9, 2, "right_j", "F4"),
            (3, 4, "step_m", "F4"),
            # Chunky sunlit NW crest
            (2, 0, "cap_xl", "F5"),
            (1, 2, "step_m", "F5"),
            (6, 2, "grain", "F4"),
            (8, 4, "chip", "F4"),
        ]
    else:
        # "skirt": lower under-bough foliage mass (deeper F3/F2/F1 belly, crisp sunlit NW lip)
        stamps = [
            (4, 9, "skirt", "F0"),
            (9, 9, "skirt", "F0"),
            (1, 8, "skirt", "F1"),
            (7, 7, "core_b", "F1"),
            (12, 5, "right_j", "F1"),
            (0, 5, "left_j", "F2"),
            (4, 5, "core_b", "F2"),
            (10, 4, "right_j", "F2"),
            (0, 3, "left_j", "F3"),
            (4, 3, "notch_w", "F3"),
            (9, 3, "step_r", "F3"),
            (1, 1, "left_j", "F4"),
            (4, 1, "notch_w", "F4"),
            (1, 0, "cap_m", "F5"),
            (4, 2, "grain", "F4"),
        ]
    sculpt_lobe(g, ox, oy, stamps)


def make_med_lobe(g: PixelGrid, ox: int, oy: int, sunlit: bool = True) -> None:
    """~16x11 tightly-packed jagged broadleaf lobe (zero internal holes)."""
    stamps = [
        (3, 8, "skirt", "F0"),
        (7, 8, "skirt", "F0"),
        (1, 7, "skirt", "F1"),
        (6, 6, "notch_w", "F1"),
        (10, 4, "right_j", "F1"),
        (0, 5, "left_j", "F2"),
        (4, 5, "core_b", "F2"),
        (9, 3, "right_j", "F2"),
        (0, 3, "left_j", "F3"),
        (3, 3, "notch_w", "F3"),
        (8, 2, "right_j", "F3"),
        (1, 1, "left_j", "F4"),
        (4, 1, "notch_w", "F4"),
        (3, 3, "step_m", "F4"),
    ]
    if sunlit:
        stamps.extend([
            (1, 0, "cap_xl", "F5"),
            (5, 2, "grain", "F4"),
            (2, 4, "chip", "F4"),
        ])
    else:
        stamps.extend([
            (2, 0, "cap_m", "F5"),
            (4, 2, "grain", "F4"),
        ])
    sculpt_lobe(g, ox, oy, stamps)


def draw_mossy_l_floor(g: PixelGrid) -> None:
    """Water-tight L-shaped mossy forest-floor mound anchoring all three root flares,
    the mossy boulder, and the fern tuft, while keeping SE (x>=55, y>=52 & x>=47, y>=63)
    100% open transparent glade pocket!
    """
    pads = [
        # NE arm mossy base under Tree B (x=45..72, y=40..48)
        (48, 45, "skirt", "F0"),
        (55, 45, "skirt", "F0"),
        (62, 45, "skirt", "F0"),
        (46, 43, "core_b", "F1"),
        (54, 43, "core_b", "F1"),
        (62, 43, "right_j", "F1"),
        (45, 41, "core_b", "F2"),
        (53, 41, "core_b", "F2"),
        (61, 41, "notch_w", "F2"),
        (48, 40, "notch_w", "F3"),
        (58, 40, "notch_w", "F3"),
        (49, 40, "step_m", "F4"),
        (64, 41, "chip", "F4"),
        (50, 41, "chip", "F5"),

        # NW & Inner L-Elbow mossy ridge under Grand Oak A + Boulder/Fern (x=20..52, y=44..57)
        (23, 52, "skirt", "F0"),
        (30, 52, "skirt", "F0"),
        (37, 52, "skirt", "F0"),
        (21, 49, "core_b", "F1"),
        (28, 49, "core_b", "F1"),
        (36, 48, "core_b", "F1"),
        (42, 46, "core_b", "F1"),
        (44, 44, "core_b", "F2"),
        (20, 47, "left_j", "F2"),
        (26, 46, "core_b", "F2"),
        (34, 45, "core_b", "F2"),
        (41, 44, "core_b", "F2"),
        (22, 46, "notch_w", "F3"),
        (31, 45, "notch_w", "F3"),
        (39, 44, "notch_w", "F3"),
        (23, 46, "step_m", "F4"),
        (37, 45, "step_m", "F4"),
        (24, 47, "chip", "F5"),
        (38, 45, "chip", "F5"),

        # Western L-spine mossy bridge between Oak A roots and SW Tree C roots (x=18..36, y=53..68)
        (25, 61, "skirt", "F0"),
        (22, 58, "core_b", "F1"),
        (28, 57, "core_b", "F1"),
        (21, 54, "core_b", "F2"),
        (27, 53, "core_b", "F2"),
        (24, 54, "notch_w", "F3"),
        (25, 55, "chip", "F4"),

        # SW arm water-tight mossy base under Tree C (x=09..33, y=67..76)
        (10, 73, "skirt", "F0"),
        (15, 73, "skirt", "F0"),
        (21, 73, "skirt", "F0"),
        (12, 72, "core_b", "F0"),
        (19, 72, "core_b", "F0"),
        (10, 70, "core_b", "F1"),
        (17, 70, "core_b", "F1"),
        (23, 70, "skirt", "F1"),
        (9, 68, "left_j", "F2"),
        (14, 68, "core_b", "F2"),
        (22, 68, "notch_w", "F2"),
        (11, 67, "notch_w", "F3"),
        (19, 67, "notch_w", "F3"),
        (11, 67, "step_m", "F4"),
        (25, 68, "chip", "F4"),
        (12, 68, "chip", "F5"),
    ]
    for x, y, kind, col in pads:
        g.stamp_tuft(x, y, kind, col)


def draw_tree_b_trunk(g: PixelGrid) -> None:
    """Visible cylindrical 45-deg top-left trunk + forked boughs + splayed 3/4 roots
    for NE Medium Broadleaf Tree B (x=51..69, y=28..47).
    """
    rows = [
        # x=51..69 (19 cols), y=28..47 (20 rows)
        "..001100000000010..",  # 28 deep under-canopy pocket (zero see-through pinholes!)
        "...01210000001110..",  # 29
        "....022100001210...",  # 30 bough fork convergence
        ".....0222111210....",  # 31 canopy overhang shadow
        "......322211100....",  # 32 stout cylindrical trunk (B3 left ridge, B2 mid, B1/B0 right)
        "......332211100....",  # 33
        "......332121100....",  # 34 diagonal stepped bark furrow
        "......322221100....",  # 35
        "......332211100....",  # 36
        "......332212100....",  # 37
        ".....3332211100....",  # 38 root flare begins
        "....333222111100...",  # 39
        "...33221222111000..",  # 40 splayed 3/4 root buttresses
        "..33210M3321101100.",  # 41 3 distinct splayed 3/4 root toes + moss pockets
        ".33210NM32210NN1100",  # 42
        "33210..N22110..N110",  # 43
        "2210....2210.....10",  # 44
        "FFF.....210......FF",  # 45 2px dark base contact shadow
        "........FFF........",  # 46
    ]
    mapping = {"3": "B3", "2": "B2", "1": "B1", "0": "B0", "F": "F0", "M": "F3", "N": "F2"}
    g.stamp_bitmap(51, 28, rows, mapping)


def draw_tree_a_trunk(g: PixelGrid) -> None:
    """Monumental visible cylindrical 45-deg top-left trunk + forked boughs + interlocking
    3/4 root buttresses for NW Grand Anchor Oak A (x=20..46, y=29..54).
    """
    rows = [
        # x=20..46 (27 cols), y=29..53 (25 rows)
        "..0011000000000000000010...",  # 29 solid under-canopy bough shadow (no white holes!)
        "...012100000FFF000001110...",  # 30 deep canopy-crotch shadow pocket
        "....0221100FFFFF0001210....",  # 31
        ".....0322110FFF0012210.....",  # 32 sunlit left bough ridge (B3) + shaded fork
        "......332221000122110......",  # 33 boughs unite into stout oak trunk
        ".......33222111221100......",  # 34
        ".......33322211111100......",  # 35
        ".......33322122111000......",  # 36 stepped diagonal bark grain (zero square holes!)
        ".......33222212111000......",  # 37
        ".......33322211211000......",  # 38
        ".......33322122111000......",  # 39
        "......333222211111000......",  # 40 buttress flare begins
        ".....33322212221111000.....",  # 41
        "....3322122221221111000....",  # 42
        "...332210332210222111000...",  # 43 grand splayed 3/4 root toes gripping mossy floor
        "..332110M332210N222110110..",  # 44
        ".33210..N33210..N222110110.",  # 45 SE root extends toward mossy boulder & NE base
        "33210....32210....22110.100",  # 46
        "2210.....32110.....2110..FF",  # 47
        "FFF......2210.......210....",  # 48
        ".........210........FFF....",  # 49
        ".........FFF...............",  # 50 2px dark base contact shadow
        ".........FFF...............",  # 51
    ]
    mapping = {"3": "B3", "2": "B2", "1": "B1", "0": "B0", "F": "F0", "M": "F3", "N": "F2"}
    g.stamp_bitmap(20, 29, rows, mapping)


def draw_tree_c_trunk(g: PixelGrid) -> None:
    """Visible cylindrical 45-deg top-left trunk + splayed 3/4 roots
    for SW Overlapping Medium Tree C (x=10..30, y=55..76).
    """
    rows = [
        # x=10..30 (21 cols), y=55..75 (21 rows)
        "...00110000000010....",  # 55 solid under-canopy fork shadow
        "....0121000001110....",  # 56
        ".....02211001210.....",  # 57 under-canopy shadow
        "......3222111100.....",  # 58 cylindrical 45-deg top-left bark
        "......3322211100.....",  # 59
        "......3332121100.....",  # 60 diagonal bark furrow
        "......3322221100.....",  # 61
        "......3332211100.....",  # 62
        "......3322212100.....",  # 63
        ".....33322211100.....",  # 64 root flare start
        "....3332222111100....",  # 65
        "...332212221111000...",  # 66 splayed 3/4 root toes
        "..33210M3321101100...",  # 67 water-tight moss pockets between root toes
        ".33210MM32210NN1100..",  # 68
        "33210NNN32110NNN1100.",  # 69
        "2210KKKK2210KKKKK110.",  # 70
        "FFFKKKKK210KKKKKKK10.",  # 71
        "FFFFFFFFFFFFFFFFFFF..",  # 72 solid 2px dark base contact shadow (zero white pinholes!)
        ".FFFFFFFFFFFFFFFFF...",  # 73
    ]
    mapping = {
        "3": "B3",
        "2": "B2",
        "1": "B1",
        "0": "B0",
        "F": "F0",
        "M": "F4",
        "N": "F3",
        "K": "F1",
    }
    g.stamp_bitmap(10, 55, rows, mapping)


def draw_crowns(g: PixelGrid) -> None:
    """Sculpt 3 solid, voluminous, jagged Keyaki/Beodeul crowns with organically
    staggered bough heights (zero horizontal hedge lines, zero internal holes!).
    """
    # ==================================================================
    # 1. Tree B Crown (NE arm of L: x=42..76, y=06..33)
    # ==================================================================
    make_med_lobe(g, 60, 18, sunlit=False)      # staggered right bough (x=60..76, y=18..29)
    make_med_lobe(g, 43, 16, sunlit=True)       # mid-left bridge lobe (x=43..59, y=16..27)
    make_med_lobe(g, 50, 21, sunlit=False)      # lower-center overhanging bough (x=50..66, y=21..32)
    make_med_lobe(g, 52, 13, sunlit=True)       # dense interior bridge lobe
    make_med_lobe(g, 60, 10, sunlit=True)       # upper-right sunlit flank lobe (x=60..76, y=10..21)
    make_grand_lobe(g, 45, 6, mode="apex")      # bold sunlit NW crown crest of Tree B (x=45..66, y=06..20)

    # Warm 2x2 branch peek inside Tree B's deep interior fork
    g.stamp_bitmap(58, 22, ["21", "10"], {"2": "B2", "1": "B1", "0": "B0"})

    # ==================================================================
    # 2. Tree A Crown (NW Grand Anchor Oak: x=04..50, y=03..35)
    #    Staggered lower lobes (y=17 left, y=21 center, y=18 right) so the canopy
    #    steps organically in 3D instead of forming a flat horizontal line!
    # ==================================================================
    g.stamp_tuft(45, 13, "right_j", "F0")
    g.stamp_tuft(45, 20, "right_j", "F0")

    # Deep under-canopy bridge behind Tree C's top crest (eliminates any white slit at y=31..34!)
    g.stamp_tuft(8, 30, "core_b", "F0")
    g.stamp_tuft(12, 29, "core_b", "F0")
    g.stamp_tuft(16, 30, "core_b", "F0")

    make_grand_lobe(g, 30, 18, mode="skirt")    # right overhanging bough (x=30..50, y=18..30)
    make_grand_lobe(g, 4, 17, mode="flank")     # left outer bough (higher stagger: y=17..30)
    make_grand_lobe(g, 16, 21, mode="skirt")    # lower-center drooping bough (y=21..33)
    make_grand_lobe(g, 29, 9, mode="flank")     # mid-right sunlit shoulder (x=29..49, y=09..22)
    make_grand_lobe(g, 5, 9, mode="apex")       # mid-left sunlit billow (x=05..26, y=09..23)
    make_grand_lobe(g, 18, 12, mode="flank")    # dense core heart lobe (x=18..38, y=12..25)
    make_grand_lobe(g, 12, 3, mode="apex")      # towering NW apex crest (x=12..33, y=03..17)

    # Extra jagged top-left leaf-tuft teeth on Grand Oak apex
    g.stamp_tuft(9, 5, "left_j", "F4")
    g.stamp_tuft(11, 4, "cap_m", "F5")
    g.stamp_tuft(24, 4, "step_m", "F5")
    g.stamp_tuft(15, 5, "grain", "F4")

    # Signature 3x2 / 2x2 warm oak branch glimpses inside deep F1 canopy forks
    g.stamp_bitmap(26, 23, ["321", "110"], {"3": "B3", "2": "B2", "1": "B1", "0": "B0"})
    g.stamp_bitmap(36, 19, ["21", "10"], {"2": "B2", "1": "B1", "0": "B0"})

    # ==================================================================
    # 3. Tree C Crown (SW Overlapping Medium Tree: x=04..40, y=33..60)
    #    Staggered lower lobes (y=43 left, y=48 center, y=44 right) + bold sunlit
    #    apex crest popping sharply against Oak A's dark F0/F1 under-canopy!
    # ==================================================================
    make_med_lobe(g, 23, 44, sunlit=False)      # staggered right elbow lobe (x=23..39, y=44..55)
    make_med_lobe(g, 4, 43, sunlit=True)        # staggered left outer lobe (x=04..20, y=43..54)
    make_med_lobe(g, 12, 48, sunlit=False)      # lower-center overhanging bough (x=12..28, y=48..59)
    make_med_lobe(g, 14, 40, sunlit=True)       # solid interior core lobe
    make_med_lobe(g, 20, 36, sunlit=True)       # mid-right sunlit shoulder (x=20..36, y=36..47)
    make_grand_lobe(g, 5, 33, mode="apex")      # bold sunlit NW crest popping against Oak A!

    # Warm 2x2 branch peek inside Tree C's deep center fork
    g.stamp_bitmap(19, 49, ["21", "10"], {"2": "B2", "1": "B1", "0": "B0"})


def draw_elbow_boulder_and_fern(g: PixelGrid) -> None:
    """ONE clean chiseled 3/4 mossy slate boulder + ONE lush radiating fern tuft
    nestled on the mossy inner L-elbow floor (x=31..55, y=46..64), framing the open SE glade.
    """
    # 1. Clean planar beveled 3/4 mossy slate boulder (x=39..55, y=46..58 -> 17x13 px)
    #    Flat chiseled top table (S4 NW highlight + S3 top table) + crisp 1px S2 bevel lip
    #    + distinct front-left (S2/S1) & front-right (S1/S0) planar rock facets + NW moss cap!
    boulder_rows = [
        # x=39..55 (17 cols), y=46..58 (13 rows)
        "...55MM444433....",  # 46 sunlit NW moss crest + crisp chiseled top bevel (S4)
        "..55MMM4443333...",  # 47
        ".MMMMN443333332..",  # 48 broad flat 3/4 top slate table (S4 -> S3 -> S2)
        "KNNMM33333333220.",  # 49 draped moss cap on left + crisp angular right top edge
        "KNNN2222222322110",  # 50 crisp 1px S2 front bevel lip!
        "KKN22222211111110",  # 51 front-left vertical facet (S2) meets front-right facet (S1)
        ".K222221111110000",  # 52 chiseled planar step on shaded right face
        ".0222111111100000",  # 53
        ".011111111110000.",  # 54 angular slate base
        "..001111110000FF.",  # 55 rock base rim + 2px contact shadow start
        "...FFFFFFFFFFFF..",  # 56 opaque 2px grounded base contact shadow
        "....FFFFFFFFFF...",  # 57
    ]
    boulder_map = {
        "5": "F5",
        "M": "F4",
        "N": "F3",
        "K": "F2",
        "4": "S4",
        "3": "S3",
        "2": "S2",
        "1": "S1",
        "0": "S0",
        "F": "F0",
    }
    g.stamp_bitmap(39, 46, boulder_rows, boulder_map)

    # 2. ONE lush radiating 3/4 woodland fern rosette at the boulder's SW base (x=31..46, y=54..64)
    fern_rows = [
        # x=31..46 (16 cols), y=54..64 (11 rows)
        "..55...55...54..",  # 54 3 distinct arching upper frond tips
        ".5544..544.4433.",  # 55 stepped 2-4px frond blades
        "..4433.4332333..",  # 56 blades taper into dark rosette heart
        "554432211122344.",  # 57 wide sweeping lateral fronds + deep F1 center
        "4433221111123443",  # 58
        ".33234542234432.",  # 59 two distinct front-drooping sunlit fronds (left & right!)
        "..235542FF24542.",  # 60 crisp sunlit front frond tips
        "..FF432FFFF332FF",  # 61 frond tips + 2px base contact shadow
        "...FFFFFFFFFFFF.",  # 62 opaque 2px grounded contact shadow
        "....FFFFFFFFFF..",  # 63
    ]
    fern_map = {
        "5": "F5",
        "4": "F4",
        "3": "F3",
        "2": "F2",
        "1": "F1",
        "F": "F0",
    }
    g.stamp_bitmap(31, 54, fern_rows, fern_map)


def clean_open_selout_and_speckles(g: PixelGrid) -> None:
    """Enforce OPRN craft hygiene:
    1. Open top-left sel-out on exposed upper-left foliage edges.
    2. Merge any isolated 1px single-color dot (4-connected size == 1) into its
       dominant same-ramp neighbor so all pixel clusters are crisp 2-5px tufts.
    """
    for y in range(g.h):
        for x in range(g.w):
            c = g.get_px(x, y)
            if c not in ("F0", "F1"):
                continue
            above = g.get_px(x, y - 1)
            left = g.get_px(x - 1, y)
            below = g.get_px(x, y + 1)
            if above is None and left is None and below is not None and y < 56:
                g.set_px(x, y, "F3")

    ramp_of = {}
    for prefix in ("F", "B", "S"):
        for k in HEX:
            if k.startswith(prefix):
                ramp_of[k] = prefix

    for _ in range(3):
        changes: list[tuple[int, int, str]] = []
        for y in range(g.h):
            for x in range(g.w):
                c = g.get_px(x, y)
                if c is None:
                    continue
                nbs = [
                    g.get_px(x - 1, y),
                    g.get_px(x + 1, y),
                    g.get_px(x, y - 1),
                    g.get_px(x, y + 1),
                ]
                if any(nb == c for nb in nbs):
                    continue
                same_ramp = [nb for nb in nbs if nb is not None and ramp_of.get(nb) == ramp_of.get(c)]
                pool = same_ramp if same_ramp else [nb for nb in nbs if nb is not None]
                if pool:
                    best = max(set(pool), key=pool.count)
                    changes.append((x, y, best))
        if not changes:
            break
        for x, y, best in changes:
            g.set_px(x, y, best)


def build_sprite() -> Image.Image:
    pal_data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    allowed = {c.lower() for c in pal_data["colors"]}
    for k, hx in HEX.items():
        assert hx.lower() in allowed, f"Color {k}={hx} not in {PALETTE_PATH}"

    g = PixelGrid(W, H)

    # Layer 1: Water-tight L-shaped mossy forest-floor mound + 2px base contact shadow
    draw_mossy_l_floor(g)

    # Layer 2: Back-to-front cylindrical trunks & splayed 3/4 root flares (NE -> NW -> SW)
    draw_tree_b_trunk(g)
    draw_tree_a_trunk(g)
    draw_tree_c_trunk(g)

    # Layer 3: Inner L-elbow chiseled 3/4 mossy boulder + lush radiating fern tuft
    draw_elbow_boulder_and_fern(g)

    # Layer 4: Interlocking jagged stepped Keyaki/Beodeul leaf-tuft crowns
    draw_crowns(g)

    # Craft hygiene pass
    clean_open_selout_and_speckles(g)

    im = Image.new("RGBA", (W, H), TRANSPARENT)
    pix = im.load()
    for y in range(H):
        for x in range(W):
            key = g.get_px(x, y)
            if key is not None:
                pix[x, y] = C[key]
    return im


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    im = build_sprite()
    im.save(OUT_PATH, format="PNG")
    print(f"Wrote {OUT_PATH} ({im.size[0]}x{im.size[1]})")


if __name__ == "__main__":
    main()
