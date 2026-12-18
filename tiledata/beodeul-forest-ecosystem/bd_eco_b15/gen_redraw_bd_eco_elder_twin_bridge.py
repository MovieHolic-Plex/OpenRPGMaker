#!/usr/bin/env python3
"""Blank-slate fresh 3/4 pixel-art redraw for bd-eco-elder-twin-bridge (96x80, 6x5 tiles).

Sculpts a monumental 'Yeonriji' joined-twin ancient oak tree in true 3/4 RPG depth:
- Y-staggered cylindrical gnarled trunks (left patriarch y=35..72, right twin y=39..76)
  with splayed 3/4 root buttresses, mossy forest slate boulders, and 2px contact shadows.
- Thick 10-11px diagonal 3/4 living wood bridge limb joining the trunks, displaying a broad
  sunlit top-left bark plane, lush 3/4 moss cushions perched on top, continuous grafted wood
  grain into both trunks, and a dark shaded underside soffit arching over an open forest gap.
- Sweeping unified cathedral canopy (y=03..46) built strictly from overlapping jagged
  stepped 2-5px Keyaki/Oak leaf-tuft clusters and explicit ASCII pixel-art tuft stamps
  (zero smooth ellipses/blobs/radial gradients, zero 2x2 square bark holes, zero 1px noise).
- 100% locked to palette_oak_ecosystem_24.json with binary alpha (0 | 255) and zero #000000.
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image

W, H = 96, 80

# Locked 24-color palette: tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json
TRANSPARENT = (0, 0, 0, 0)

# Foliage & Moss ramp (darkest -> brightest)
F0 = (0x07, 0x1D, 0x1B, 255)  # #071d1b deepest ink shadow & 2px grounded contact shadow
F1 = (0x13, 0x31, 0x20, 255)  # #133120 dark pine under-shelf crevice
F2 = (0x25, 0x4D, 0x2C, 255)  # #254d2c cool shaded forest green
F3 = (0x36, 0x63, 0x24, 255)  # #366324 rich oak core green
F4 = (0x58, 0x79, 0x37, 255)  # #587937 warm olive mid-light & open top-left sel-out
F5 = (0x94, 0xB3, 0x53, 255)  # #94b353 bright sunlit chartreuse leaf-shelf tops

# Bark & Wood ramp (darkest -> brightest)
B0 = (0x2E, 0x20, 0x16, 255)  # #2e2016 deepest bark shadow & bridge soffit
B1 = (0x4C, 0x36, 0x20, 255)  # #4c3620 dark umber shaded right bark & deep furrows
B2 = (0x70, 0x50, 0x2E, 255)  # #70502e warm medium oak brown core
B3 = (0x96, 0x70, 0x42, 255)  # #967042 sunlit left bark ridge & broad 3/4 top planes

# Mossy Slate Stone ramp (darkest -> brightest)
S0 = (0x2B, 0x39, 0x34, 255)  # #2b3934 dark slate shadow lip
S1 = (0x6F, 0x7C, 0x78, 255)  # #6f7c78 shaded slate front face
S2 = (0x92, 0x94, 0x91, 255)  # #929491 mid slate bevel
S3 = (0xB4, 0xC8, 0xB0, 255)  # #b4c8b0 pale mossy stone top bevel
S4 = (0xD9, 0xD2, 0xBE, 255)  # #d9d2be warm sunlit stone top plane

# Polypore shelf fungi & subtle forest bloom accents
M0 = (0x8C, 0x2A, 0x24, 255)  # #8c2a24 deep rust underside
M1 = (0xA2, 0x5A, 0x30, 255)  # #a25a30 warm russet pore lip
M2 = (0xDC, 0x9F, 0x5C, 255)  # #dc9f5c amber shelf rim
M3 = (0xFF, 0xF0, 0xC0, 255)  # #fff0c0 cream sunlit cap top
BL1 = (0x52, 0x4C, 0xB1, 255)  # #524cb1 deep violet-blue bloom petal
BL2 = (0x7A, 0x92, 0xC0, 255)  # #7a92c0 soft periwinkle bloom top

CHAR_MAP: dict[str, tuple[int, int, int, int]] = {
    "0": F0,
    "1": F1,
    "2": F2,
    "3": F3,
    "4": F4,
    "5": F5,
    "d": B0,
    "c": B1,
    "b": B2,
    "a": B3,
    "s": S0,
    "t": S1,
    "u": S2,
    "v": S3,
    "w": S4,
    "r": M0,
    "o": M1,
    "m": M2,
    "y": M3,
    "p": BL1,
    "q": BL2,
}


class PixelCanvas:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.grid: list[list[tuple[int, int, int, int]]] = [
            [TRANSPARENT for _ in range(width)] for _ in range(height)
        ]

    def put(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.grid[y][x] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.grid[y][x]
        return TRANSPARENT

    def hspan(self, y: int, x0: int, x1: int, col: tuple[int, int, int, int]) -> None:
        if y < 0 or y >= self.h:
            return
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for x in range(xa, xb + 1):
            self.grid[y][x] = col

    def stamp_ascii(self, x0: int, y0: int, rows: list[str]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in CHAR_MAP:
                    self.put(x0 + dx, y0 + dy, CHAR_MAP[ch])

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.grid for px in row]
        im.putdata(flat)
        return im


def paint_trunk_row(
    cv: PixelCanvas,
    y: int,
    xl: int,
    xr: int,
    *,
    lit_shift: int = 0,
    under_canopy_shadow: int = 0,
    gnarl_phase: int = 0,
) -> None:
    """Paint one horizontal slice of a cylindrical 3/4 oak trunk with 2-5px diagonal bark plates."""
    w = xr - xl + 1
    if w <= 0:
        return
    if under_canopy_shadow >= 2:
        for dx in range(w):
            x = xl + dx
            if dx <= 1:
                cv.put(x, y, B1)
            elif dx <= max(2, w // 2 - 1):
                cv.put(x, y, B1 if ((y + gnarl_phase) // 2 + dx // 3) % 2 == 0 else B0)
            else:
                cv.put(x, y, B0)
        return

    if under_canopy_shadow == 1:
        for dx in range(w):
            x = xl + dx
            if dx == 0:
                cv.put(x, y, B1)
            elif dx <= max(3, w // 3):
                cv.put(x, y, B2)
            elif dx <= max(5, (2 * w) // 3):
                cv.put(x, y, B1)
            else:
                cv.put(x, y, B0)
        return

    diag = (y + gnarl_phase) // 3
    lit_end = max(3, min(w - 5, (w * 36) // 100 + lit_shift))
    mid_end = max(lit_end + 3, min(w - 3, (w * 68) // 100 + lit_shift))

    for dx in range(w):
        x = xl + dx
        if dx == 0:
            cv.put(x, y, B2 if (y // 4) % 3 != 0 else B1)
        elif dx <= lit_end:
            fissure_x = 2 + ((diag * 2) % max(2, lit_end - 1))
            if lit_end >= 5 and fissure_x <= dx <= fissure_x + 1:
                cv.put(x, y, B2)
            else:
                cv.put(x, y, B3)
        elif dx <= mid_end:
            crev_x = lit_end + 2 + ((diag * 2 + 1) % max(2, mid_end - lit_end - 1))
            if (mid_end - lit_end) >= 4 and crev_x <= dx <= crev_x + 1:
                cv.put(x, y, B1)
            else:
                cv.put(x, y, B2)
        elif dx < w - 2:
            cv.put(x, y, B1)
        else:
            cv.put(x, y, B0)


def draw_splayed_roots_and_trunks(cv: PixelCanvas) -> None:
    """Sculpt staggered 3/4 twin patriarch trunks, splayed 3/4 root buttresses, and 2px shadows."""

    # ------------------------------------------------------------------
    # 1. LEFT PATRIARCH TRUNK (deeper in 3/4 Y-space: y = 34..72)
    # ------------------------------------------------------------------
    # Solid dark under-canopy bark core at fork junction so zero gaps appear under leaves
    for y in range(34, 42):
        cv.hspan(y, 17, 38, B0)

    left_fork_l = [
        (34, 13, 21, 2),
        (35, 14, 22, 2),
        (36, 14, 23, 2),
        (37, 15, 24, 2),
        (38, 16, 25, 1),
        (39, 17, 26, 1),
        (40, 18, 27, 0),
        (41, 19, 27, 0),
    ]
    for y, xl, xr, sh in left_fork_l:
        paint_trunk_row(cv, y, xl, xr, under_canopy_shadow=sh, gnarl_phase=1)

    left_fork_r = [
        (34, 31, 40, 2),
        (35, 30, 40, 2),
        (36, 29, 39, 2),
        (37, 29, 39, 2),
        (38, 28, 38, 2),
        (39, 28, 37, 1),
        (40, 27, 37, 1),
        (41, 27, 36, 0),
    ]
    for y, xl, xr, sh in left_fork_r:
        paint_trunk_row(cv, y, xl, xr, lit_shift=-1, under_canopy_shadow=sh, gnarl_phase=4)

    left_trunk_spans = [
        (42, 19, 36, 0),
        (43, 20, 36, 0),
        (44, 20, 35, 0),
        (45, 20, 35, 0),
        (46, 20, 36, 0),
        (47, 19, 36, 1),
        (48, 19, 36, 1),
        (49, 19, 36, 1),
        (50, 19, 36, 1),
        (51, 20, 36, 0),
        (52, 20, 36, 0),
        (53, 20, 35, 0),
        (54, 19, 35, 0),
        (55, 19, 35, 0),
        (56, 19, 36, 0),
        (57, 18, 36, 0),
        (58, 18, 36, 1),
        (59, 17, 37, 1),
        (60, 16, 37, 1),
        (61, 15, 38, 1),
    ]
    for y, xl, xr, lsh in left_trunk_spans:
        paint_trunk_row(cv, y, xl, xr, lit_shift=lsh, under_canopy_shadow=0, gnarl_phase=2)

    cv.hspan(39, 26, 28, B0)
    cv.hspan(40, 26, 28, B0)
    cv.hspan(41, 27, 28, B1)
    cv.hspan(42, 27, 28, B1)

    # Left Trunk 3/4 Splayed Root Buttresses + 2px Grounded Shadows (y = 61..73)
    cv.stamp_ascii(
        7,
        61,
        [
            ".......baaaaabbbbbccccbbbbbccdd...",  # 61
            ".....bbaaaaabbbbbbccccbbbbcccdd...",  # 62
            "....baaaaaabbbccccbbbbbbbbbccddd..",  # 63
            "...baaaaabbbbccddbaaaabbbbbcccdd..",  # 64
            "..baaaabbbbccdd.baaaaabbbbbbccddd.",  # 65
            ".baaaabbbccdd..baaaaaabbbcdbbccdd.",  # 66
            ".baaabbbccdd...baaaaabbbccddbbccdd",  # 67
            "baaabbbccd.....baaaabbbccdd..bccdd",  # 68
            "bbbbbccdd.....baaabbbbccdd...bbccd",  # 69
            "00000000......bbbbbbcccdd....00000",  # 70
            ".000000.......0000000000......0000",  # 71
            "...............000000000..........",  # 72
        ],
    )

    # Lush 3/4 moss pad nestled in left root crotch (x = 12..20, y = 65..69)
    cv.stamp_ascii(
        12,
        65,
        [
            "..45554..",
            ".4555543.",
            "455443321",
            "34332211.",
            ".000000..",
        ],
    )

    # ------------------------------------------------------------------
    # 2. RIGHT TWIN TRUNK (staggered +4px forward/lower in Y: y = 38..76)
    # ------------------------------------------------------------------
    # Solid dark under-canopy bark junction so zero pinhole shows between upper forks
    for y in range(38, 46):
        cv.hspan(y, 58, 77, B0)

    right_fork_l = [
        (38, 54, 62, 2),
        (39, 55, 63, 2),
        (40, 56, 64, 2),
        (41, 56, 65, 2),
        (42, 57, 66, 2),
        (43, 58, 66, 1),
        (44, 58, 67, 1),
        (45, 59, 67, 0),
    ]
    for y, xl, xr, sh in right_fork_l:
        paint_trunk_row(cv, y, xl, xr, under_canopy_shadow=sh, gnarl_phase=5)

    right_fork_r = [
        (39, 70, 80, 2),
        (40, 69, 80, 2),
        (41, 69, 79, 2),
        (42, 68, 78, 2),
        (43, 68, 77, 2),
        (44, 67, 76, 1),
        (45, 67, 76, 1),
    ]
    for y, xl, xr, sh in right_fork_r:
        paint_trunk_row(cv, y, xl, xr, lit_shift=-1, under_canopy_shadow=sh, gnarl_phase=3)

    right_trunk_spans = [
        (46, 59, 75, 0),
        (47, 59, 75, 0),
        (48, 59, 74, 0),
        (49, 60, 74, 0),
        (50, 60, 74, 0),
        (51, 59, 74, 1),
        (52, 59, 74, 1),
        (53, 59, 74, 1),
        (54, 59, 74, 1),
        (55, 59, 74, 0),
        (56, 60, 74, 0),
        (57, 60, 75, 0),
        (58, 60, 75, 0),
        (59, 59, 75, 0),
        (60, 59, 75, 0),
        (61, 59, 75, 1),
        (62, 58, 76, 1),
        (63, 58, 76, 1),
        (64, 57, 77, 1),
        (65, 56, 78, 1),
    ]
    for y, xl, xr, lsh in right_trunk_spans:
        paint_trunk_row(cv, y, xl, xr, lit_shift=lsh, under_canopy_shadow=0, gnarl_phase=7)

    cv.hspan(43, 66, 68, B0)
    cv.hspan(44, 66, 68, B0)
    cv.hspan(45, 66, 67, B1)
    cv.hspan(46, 66, 67, B1)

    # Right Trunk 3/4 Splayed Root Buttresses + Tapered Grounded Right Toe + 2px Contact Shadows
    cv.stamp_ascii(
        51,
        65,
        [
            # x = 51..88 (38px wide splayed 3/4 root flare), y = 65..77
            ".....baaaaabbbbbccccbbbbbccdd.........",  # 65
            "....baaaaaabbbbbccccbbbbbbbaabbb......",  # 66
            "...baaaaaabbbbccdbbaaaabbbbbaaaabbb...",  # 67
            "..baaaaaabbbccddbaaaaaabbbbbccbaaaabb.",  # 68
            ".baaaaabbbccdd.baaaaaaabbbcccddbaaaabb",  # 69
            ".baaaabbbccdd..baaaaaabbbccccdd.bbbbcd",  # 70
            "baaaabbbccdd..baaaaaabbbbcccdd...00000",  # 71: smooth tapered right root grounded!
            "baaabbbccdd...baaaaabbbccccdd.....0000",  # 72
            "bbbbbbccdd....baaaabbbbcccdd..........",  # 73
            "000000000.....bbbbbbbbcccdd...........",  # 74: inner-left root 2px contact shadow
            ".0000000......000000000000............",  # 75: center-front root 2px contact shadow
            "...............0000000000.............",  # 76
        ],
    )

    # Lush 3/4 moss pad nestled on Right Trunk's root shoulder (x = 71..79, y = 66..70)
    cv.stamp_ascii(
        71,
        66,
        [
            "..45554..",
            ".4555432.",
            "34433221.",
            ".110000..",
        ],
    )

    # Crisp 3/4 bracket polypore shelf mushroom pair on shaded right bark (x = 73..78, y = 57..62)
    cv.stamp_ascii(
        73,
        57,
        [
            ".yyy..",
            ".mmmo.",
            "yyyy..",
            "mmmmo.",
            ".oorr.",
        ],
    )


def draw_diagonal_living_bridge_and_stones(cv: PixelCanvas) -> None:
    """Sculpt the 11px-thick 3/4 diagonal Yeonriji living wood bridge, top moss pads, and flanking boulders."""

    # ------------------------------------------------------------------
    # 1. 3/4 DIAGONAL LIVING WOOD BRIDGE ('Yeonriji' Grafted Limb)
    # Organically grafts out of Left Patriarch Trunk (x=28..36, y=46..56) and flows
    # diagonally forward-right to fuse seamlessly into Right Twin Trunk's sunlit left-front
    # cylinder (x=59..68, y=50..62) — zero boxy vertical dark cut at the right joint!
    # ------------------------------------------------------------------
    cv.stamp_ascii(
        28,
        46,
        [
            # x = 28..68 (41px span including seamless left & right callus grafts), y = 46..62
            "..baaaaaab...............................",  # 46: left callus swell top
            ".baaaaaaaaaaaabbb........................",  # 47: broad sunlit 3/4 top plane emerges
            "baaaaaaaaaaaaaaaaabbbbb..................",  # 48: diagonal sunlit top plane steps right
            "baaaaaabbbbaaaaaaaaaaaaabbbbbb...........",  # 49: 3-4px wide sunlit top across arch
            "bbbbbbbbbbbaaaaaaaaaaaaaaaaaaaabbbbaa....",  # 50: flares smoothly up into right trunk's lit ridge!
            ".bbccccbbbbbbbbbaaaaaaaaaaaaaaaaaaaaaab..",  # 51: continuous sunlit 3/4 graft plane into right trunk!
            "..bccccccbbbbbbbbbbbbaaaaaaaaaaaaaaaaabb.",  # 52: seamless wood grain flow into right trunk core
            "...ccddccccccbbbbbbbbbbbbbbbaaaaaabbbbbbc",  # 53: front bevel & diagonal callus grain
            "....ddddcccccccccbbbbbbbbbbbbbbbbbbbbbbcc",  # 54: warm mid-brown grain wraps around right cylinder
            ".....ddddddccccccccccbbbbbbbbbbbbbbbbbccc",  # 55: left soffit begins; right graft curves down
            ".......ddddddddccccccccccbbbbbbbbbbbbcccc",  # 56: 2px dark #2e2016 soffit arches over open gap
            "..........dddddddddccccccccccbbbbbbbcccc.",  # 57: deep shaded soffit underside
            "..............dddddddddccccccccbbbbcccc..",  # 58: soffit approaches right trunk shoulder
            "..................ddddddddddcccccccbccc..",  # 59: shaded lower belly curves into right bark
            ".......................ddddddddddccccc...",  # 60: clean under-arch crease pocket at right trunk edge
            "............................dddddddcc....",  # 61: subtle 2px soffit tuck into trunk left silhouette
        ],
    )

    # 3/4 Living Moss Cushions perched directly on top of the broad sunlit bridge surface!
    cv.stamp_ascii(
        38,
        46,
        [
            "..455554.............",  # 46: open olive/chartreuse moss crest rising 1-2px above bridge rim
            ".455555544...4554....",  # 47: broad sunlit 3/4 moss cushion top + asymmetric second tuft crest
            "45554455543.4555544..",  # 48: stepped moss top + trailing moss pad following diagonal slope
            "34433344322.34454432.",  # 49: serrated moss front bevel resting on bridge top plane
            ".221123211...2332211.",  # 50: lower moss fringe casting subtle lip onto front bark
        ],
    )

    # ------------------------------------------------------------------
    # 2. FLANKING 3/4 MOSSY FOREST SLATE STONES (leaving x = 43..49 open under bridge!)
    # ------------------------------------------------------------------
    # Left inner mossy boulder tucked against Left Trunk's inner root (x = 33..42, y = 67..74)
    cv.stamp_ascii(
        33,
        67,
        [
            "..4554vvww",  # 67
            ".45543vwww",  # 68
            "45432uvvvut",  # 69
            "3321ttuutt",  # 70
            ".11stttsss",  # 71
            "..00000000",  # 72
            "...0000000",  # 73
        ],
    )

    # Right inner mossy boulder staggered +2px forward against Right Trunk's inner root (x = 49..58, y = 69..76)
    cv.stamp_ascii(
        49,
        69,
        [
            ".vwwww4554",  # 69
            "uvwwwv4543",  # 70
            "tuuuut3321",  # 71
            "ttttttss1.",  # 72
            "ssstssss..",  # 73
            "00000000..",  # 74
            ".0000000..",  # 75
        ],
    )

    # Subtle wild forest violet-blue bloom cluster nestled by left mossy boulder (x = 31..34, y = 69..71)
    cv.stamp_ascii(
        31,
        69,
        [
            ".qq.",
            "pp43",
            ".221",
        ],
    )


def paint_jagged_leaf_shelf(
    cv: PixelCanvas,
    y_top: int,
    spans: list[tuple[int, int]],
    *,
    sun_bias: int = 0,
    deep_bottom_overhang: bool = True,
    seed: int = 0,
) -> None:
    """Sculpt a 3/4 layered oak/keyaki bough shelf from explicit jagged row spans (zero ellipses/blobs)."""
    h = len(spans)
    if h == 0:
        return

    for ry, (xl, xr) in enumerate(spans):
        y = y_top + ry
        w = xr - xl + 1
        if w <= 1:
            continue

        tooth_band = (ry + seed) // 2
        for dx in range(w):
            x = xl + dx
            cell = (dx + (tooth_band % 2) * 2) // 3
            jag = ((cell * 3 + seed) % 3) - 1

            eff_ry = ry + jag - sun_bias
            right_frac = (dx * 100) // max(1, w - 1)

            # 1) Open top-left silhouette rule (zero dark border on top / upper-left)
            if ry == 0:
                if right_frac < 72:
                    col = F4 if (dx < 2 or (cell % 3 == 2)) else F5
                elif right_frac < 88:
                    col = F3
                else:
                    col = F2
                cv.put(x, y, col)
                continue

            if dx == 0 and ry <= max(3, (h * 55) // 100):
                cv.put(x, y, F4 if ry <= 2 else F3)
                continue

            # 2) Deep bottom overhang & bottom-right under-turn
            if deep_bottom_overhang and ry == h - 1:
                cv.put(x, y, F1 if right_frac < 24 else F0)
                continue
            if deep_bottom_overhang and ry == h - 2:
                if right_frac < 28:
                    col = F2
                elif right_frac < 65:
                    col = F1
                else:
                    col = F0
                cv.put(x, y, col)
                continue

            if dx >= w - 2 and ry >= h // 3:
                if ry >= (h * 2) // 3:
                    cv.put(x, y, F0 if dx == w - 1 else F1)
                else:
                    cv.put(x, y, F1 if dx == w - 1 else F2)
                continue

            # 3) Interior 45-deg top-left stepped leaf-shelf planes
            slant = (eff_ry * 100) // max(1, h - 1) + (right_frac * 44) // 100

            if slant < 39:
                if ry >= 2 and (ry % 3 == 2) and (cell % 4 == 2):
                    col = F4
                else:
                    col = F5
            elif slant < 59:
                col = F4
            elif slant < 79:
                col = F3
            elif slant < 95:
                col = F2
            else:
                col = F1

            cv.put(x, y, col)


# Hand-pixeled jagged Keyaki/Oak sub-tuft stamps:
# Notice internal leaf sub-tufts step cleanly into F3/F2 oak leaf teeth WITHOUT artificial
# horizontal dark bars, reserving F1/F0 strictly for true deep bough-separation crevices!
TUFT_SUN_CROWN = [
    "...45554..4554...",
    ".45555554555554..",
    "4555545555544553.",
    "45544455544334432",
    ".3443344333223322",
    "..332233222..221.",
]

TUFT_SUN_CLUSTER = [
    "..45554.454..",
    ".45555545554.",
    "4554455554432",
    "3443344433322",
    ".33223322221.",
]

TUFT_LEFT_BOUGH = [
    "...455544...",
    ".455555543..",
    "45554455432.",
    ".4433343322.",
    "45432232221.",
    ".332212211..",
]

TUFT_RIGHT_TURN = [
    "..4554433...",
    ".455543332..",
    "45443332221.",
    "333222211110",
    ".2211111000.",
]

# Diagonal 3/4 bough-crevice stamps that carve natural organic valleys between major lobes
CREVICE_DIAG_RIGHT = [
    "......211...",
    "....221100..",
    "..22110012..",
    ".21100123...",
]

CREVICE_DIAG_LEFT = [
    "..112.......",
    "..001122....",
    "...2100112..",
    "....3211012.",
]


def draw_cathedral_canopy(cv: PixelCanvas) -> None:
    """Sculpt the sweeping unified cathedral canopy (y=03..46) over both trunks."""

    # ------------------------------------------------------------------
    # A. Solid interior canopy core backdrop (y = 14..36, x = 14..82)
    #    Guarantees ZERO accidental transparent pinholes between overlapping jagged shelves,
    #    while staying strictly above y = 37 so the bridge archway window stays crystal clear!
    # ------------------------------------------------------------------
    for y in range(14, 36):
        cv.hspan(y, 16, 80, F1 if y < 28 else F0)

    # Left under-canopy pocket (x = 7..39, y = 28..40)
    paint_jagged_leaf_shelf(
        cv,
        28,
        [
            (11, 38),
            (9, 39),
            (8, 40),
            (7, 40),
            (8, 39),
            (9, 38),
            (10, 38),
            (11, 37),
            (13, 36),
            (15, 34),
            (18, 32),
        ],
        sun_bias=-2,
        deep_bottom_overhang=True,
        seed=1,
    )

    # Right under-canopy pocket staggered +3px lower (x = 55..88, y = 31..44)
    paint_jagged_leaf_shelf(
        cv,
        31,
        [
            (56, 84),
            (55, 86),
            (55, 87),
            (56, 88),
            (56, 87),
            (57, 86),
            (58, 86),
            (58, 85),
            (60, 84),
            (62, 83),
            (64, 81),
            (67, 79),
        ],
        sun_bias=-2,
        deep_bottom_overhang=True,
        seed=4,
    )

    # ------------------------------------------------------------------
    # B. Back uniting cathedral crown mass (x = 31..73, y = 7..28)
    # ------------------------------------------------------------------
    paint_jagged_leaf_shelf(
        cv,
        7,
        [
            (39, 53),
            (36, 58),
            (34, 63),
            (32, 66),
            (31, 69),
            (31, 71),
            (32, 72),
            (32, 73),
            (33, 72),
            (33, 71),
            (34, 70),
            (35, 68),
            (36, 66),
            (37, 64),
            (39, 61),
        ],
        sun_bias=0,
        deep_bottom_overhang=True,
        seed=2,
    )

    # ------------------------------------------------------------------
    # C. Far-Left & Far-Right Overhanging Lower Bough Shelves
    # ------------------------------------------------------------------
    paint_jagged_leaf_shelf(
        cv,
        21,
        [
            (10, 24),
            (7, 26),
            (6, 27),
            (4, 28),
            (3, 28),
            (5, 28),
            (3, 27),
            (4, 27),
            (5, 26),
            (4, 26),
            (5, 25),
            (6, 25),
            (8, 24),
            (7, 23),
            (9, 22),
            (11, 20),
            (13, 18),
        ],
        sun_bias=1,
        deep_bottom_overhang=True,
        seed=3,
    )

    paint_jagged_leaf_shelf(
        cv,
        23,
        [
            (71, 84),
            (69, 87),
            (68, 89),
            (68, 91),
            (69, 92),
            (70, 93),
            (71, 92),
            (71, 93),
            (72, 93),
            (72, 91),
            (73, 92),
            (73, 91),
            (74, 90),
            (74, 89),
            (75, 88),
            (76, 86),
            (77, 85),
            (79, 83),
        ],
        sun_bias=-1,
        deep_bottom_overhang=True,
        seed=5,
    )

    # ------------------------------------------------------------------
    # D. Mid-Lower Front Boughs over Left Trunk, Center Archway, and Right Trunk
    # ------------------------------------------------------------------
    paint_jagged_leaf_shelf(
        cv,
        24,
        [
            (17, 34),
            (15, 36),
            (13, 38),
            (12, 39),
            (13, 39),
            (12, 38),
            (13, 38),
            (14, 37),
            (15, 37),
            (16, 36),
            (17, 35),
            (19, 34),
            (22, 31),
        ],
        sun_bias=1,
        deep_bottom_overhang=True,
        seed=6,
    )

    # Center keystone arch shelf uniting left & right canopy above the living bridge sky window
    paint_jagged_leaf_shelf(
        cv,
        21,
        [
            (37, 57),
            (35, 60),
            (34, 62),
            (33, 63),
            (33, 63),
            (34, 63),
            (34, 62),
            (35, 62),
            (35, 61),
            (36, 60),
            (37, 59),
            (38, 58),
            (39, 57),
            (41, 55),
            (43, 53),
        ],
        sun_bias=0,
        deep_bottom_overhang=True,
        seed=2,
    )

    # Right front lower shelf over Right Twin Trunk (x = 56..83, y = 26..42)
    paint_jagged_leaf_shelf(
        cv,
        26,
        [
            (60, 76),
            (58, 79),
            (57, 81),
            (56, 82),
            (56, 83),
            (57, 82),
            (56, 82),
            (57, 81),
            (58, 81),
            (58, 80),
            (59, 79),
            (60, 78),
            (62, 77),
            (64, 75),
            (67, 72),
        ],
        sun_bias=0,
        deep_bottom_overhang=True,
        seed=7,
    )

    # ------------------------------------------------------------------
    # E. Upper-Mid Broad 3/4 Cathedral Shelves (Left Flank, Right Companion Crown, Center Bridge)
    # ------------------------------------------------------------------
    paint_jagged_leaf_shelf(
        cv,
        12,
        [
            (15, 32),
            (12, 35),
            (10, 37),
            (9, 38),
            (8, 38),
            (9, 37),
            (8, 37),
            (9, 36),
            (10, 36),
            (10, 35),
            (11, 34),
            (12, 33),
            (14, 31),
            (17, 28),
        ],
        sun_bias=1,
        deep_bottom_overhang=True,
        seed=1,
    )

    paint_jagged_leaf_shelf(
        cv,
        10,
        [
            (62, 76),
            (58, 81),
            (56, 83),
            (55, 85),
            (54, 86),
            (55, 87),
            (54, 86),
            (55, 87),
            (56, 86),
            (56, 85),
            (57, 85),
            (58, 84),
            (59, 82),
            (61, 80),
            (64, 77),
            (68, 73),
        ],
        sun_bias=0,
        deep_bottom_overhang=True,
        seed=4,
    )

    paint_jagged_leaf_shelf(
        cv,
        17,
        [
            (54, 72),
            (52, 75),
            (50, 77),
            (50, 78),
            (51, 78),
            (50, 77),
            (51, 77),
            (52, 76),
            (52, 75),
            (53, 74),
            (55, 72),
            (57, 70),
            (60, 66),
        ],
        sun_bias=1,
        deep_bottom_overhang=True,
        seed=3,
    )

    paint_jagged_leaf_shelf(
        cv,
        13,
        [
            (34, 51),
            (31, 54),
            (30, 56),
            (29, 57),
            (29, 57),
            (30, 56),
            (29, 55),
            (30, 54),
            (31, 53),
            (32, 52),
            (34, 50),
            (37, 47),
        ],
        sun_bias=1,
        deep_bottom_overhang=True,
        seed=5,
    )

    # ------------------------------------------------------------------
    # F. Patriarch High Apex Crown Shelf (x = 18..51, y = 3..18)
    # ------------------------------------------------------------------
    paint_jagged_leaf_shelf(
        cv,
        3,
        [
            (27, 33),
            (24, 44),
            (21, 47),
            (19, 49),
            (18, 50),
            (19, 51),
            (18, 50),
            (19, 50),
            (20, 49),
            (20, 48),
            (21, 47),
            (23, 45),
            (25, 43),
            (28, 39),
        ],
        sun_bias=1,
        deep_bottom_overhang=True,
        seed=0,
    )

    # ------------------------------------------------------------------
    # G. Botanical Keyaki/Oak Leaf-Tuft Clusters + Diagonal Bough Valleys
    # ------------------------------------------------------------------
    cv.stamp_ascii(22, 4, TUFT_SUN_CROWN)
    cv.stamp_ascii(10, 13, TUFT_LEFT_BOUGH)
    cv.stamp_ascii(23, 15, TUFT_SUN_CLUSTER)
    cv.stamp_ascii(36, 14, TUFT_SUN_CROWN)
    cv.stamp_ascii(57, 11, TUFT_SUN_CROWN)
    cv.stamp_ascii(73, 14, TUFT_RIGHT_TURN)
    cv.stamp_ascii(5, 22, TUFT_LEFT_BOUGH)
    cv.stamp_ascii(17, 25, TUFT_SUN_CLUSTER)
    cv.stamp_ascii(38, 22, TUFT_SUN_CROWN)
    cv.stamp_ascii(54, 18, TUFT_SUN_CROWN)
    cv.stamp_ascii(60, 27, TUFT_SUN_CLUSTER)
    cv.stamp_ascii(76, 26, TUFT_RIGHT_TURN)

    # Diagonal 3/4 crevice valleys separating major overlapping boughs (organic / and \ pockets!)
    cv.stamp_ascii(29, 17, CREVICE_DIAG_RIGHT)
    cv.stamp_ascii(48, 15, CREVICE_DIAG_LEFT)
    cv.stamp_ascii(51, 26, CREVICE_DIAG_LEFT)
    cv.stamp_ascii(28, 28, CREVICE_DIAG_RIGHT)

    # Serrated outer crown tufts & hanging ragged under-canopy leaf tips over upper trunk forks
    cv.stamp_ascii(
        46,
        5,
        [
            "..4554...",
            ".4555543.",
            "455443322",
        ],
    )
    # Ragged hanging leaf clusters overlapping top of Left Trunk forks (y = 36..40)
    cv.stamp_ascii(
        16,
        36,
        [
            "332222111221110000",
            ".2111000..100000..",
            "..1000.....000....",
        ],
    )
    # Serrated under-arch leaf tips breaking up the center canopy bottom above the bridge window
    cv.stamp_ascii(
        41,
        35,
        [
            "11000111000011223",
            ".000..1000...0012",
            ".......00.....000",
        ],
    )
    # Ragged hanging leaf clusters overhanging Right Trunk's upper-left & center forks (y = 36..42)
    cv.stamp_ascii(
        53,
        36,
        [
            ".3322111...........",
            "332211000..........",
            ".211000.32221112210",
            "..000....2100001000",
            "..........000...00.",
        ],
    )


def clean_isolated_single_pixels(cv: PixelCanvas) -> None:
    """Eliminate any accidental 1px orphan color speckles so every pixel belongs to a >=2px cluster."""
    for _ in range(2):
        updates: list[tuple[int, int, tuple[int, int, int, int]]] = []
        for y in range(cv.h):
            for x in range(cv.w):
                col = cv.get(x, y)
                if col == TRANSPARENT:
                    continue
                orth = [
                    cv.get(x - 1, y),
                    cv.get(x + 1, y),
                    cv.get(x, y - 1),
                    cv.get(x, y + 1),
                ]
                opaque_orth = [c for c in orth if c != TRANSPARENT]
                if not opaque_orth:
                    updates.append((x, y, TRANSPARENT))
                    continue
                if col not in opaque_orth:
                    best = max(set(opaque_orth), key=opaque_orth.count)
                    updates.append((x, y, best))
        for x, y, new_col in updates:
            cv.put(x, y, new_col)


def build_sprite() -> Image.Image:
    cv = PixelCanvas(W, H)

    # 1. Staggered 3/4 twin patriarch trunks + splayed root buttresses + 2px contact shadows
    draw_splayed_roots_and_trunks(cv)

    # 2. Monumental 11px-thick 3/4 diagonal Yeonriji living wood bridge + moss pads + mossy boulders
    draw_diagonal_living_bridge_and_stones(cv)

    # 3. Sweeping unified cathedral canopy of jagged stepped 2-5px Keyaki/Oak leaf-tuft shelves
    draw_cathedral_canopy(cv)

    # 4. Crispness pass: remove any 1px single-pixel orphan noise while keeping 2-5px serrated clusters
    clean_isolated_single_pixels(cv)

    return cv.to_image()


def main() -> None:
    out_path = Path(__file__).resolve().parent / "pieces" / "bd-eco-elder-twin-bridge.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im = build_sprite()
    assert im.size == (W, H), f"Expected {W}x{H}, got {im.size}"
    im.save(out_path, format="PNG")
    print(f"Wrote {out_path} ({im.size[0]}x{im.size[1]})")


if __name__ == "__main__":
    main()
