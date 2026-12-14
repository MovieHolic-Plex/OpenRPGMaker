#!/usr/bin/env python3
"""
Standalone fresh redraw generator for beodeul_city 3/4 mixed forest copse:
  bd-eco-grove-mixed-glade (96x64 px = 6x4 tiles)

Sculpts a cohesive, lush 96x64 3/4 staggered 4-tree mixed forest copse:
  1. Back-center-left tall tiered serrated dark-green conifer spire (y-base ~48)
     modeled on bd-eco-tree-columnar-b.png
  2. Back-right tall jagged Keyaki-tuft oak (y-base ~51)
     modeled on oak-copse-triad-5x4 & bd-eco-grove-duo-overlap.png
  3. Sunlit central glade pocket with beveled 3/4 mossy slate boulder,
     woodland chanterelles, and splayed serrated woodland fern rosettes
  4. Foreground-left forked medium broadleaf (y-base ~58)
  5. Foreground-right compact young oak (y-base ~60)

Craft guarantees:
  - 100% locked to palette_oak_ecosystem_24.json (pv=0, av=0, #000000=0)
  - ZERO smooth ellipses / radial distance blobs / concentric pillow rings
  - Cohesive gap-free crowns sculpted from overlapping jagged stepped 2-5px
    leaf-tuft clusters with generous 3/4 sunlit top leaf planes, serrated outer
    leaf notches, and open top-left sel-out
  - Cylindrical 45-deg top-left bark shading with splayed 3/4 root toes
    gripping mossy woodland turf mounds + contoured 2px grounded shadows
"""

from pathlib import Path
from PIL import Image

W, H = 96, 64

PAL = {
    # Foliage & moss ramp (darkest -> brightest)
    "F0": (0x07, 0x1D, 0x1B, 255),  # #071d1b deepest ink green / 2px contact shadow
    "F1": (0x13, 0x31, 0x20, 255),  # #133120 deep crevice & lower-right shade
    "F2": (0x25, 0x4D, 0x2C, 255),  # #254d2c cool deep pine / shaded leaf mass
    "F3": (0x36, 0x63, 0x24, 255),  # #366324 rich mid forest green
    "F4": (0x58, 0x79, 0x37, 255),  # #587937 warm sunlit olive mid-light
    "F5": (0x94, 0xB3, 0x53, 255),  # #94b353 bright sunlit chartreuse-lime tuft
    # Bark & wood ramp (darkest -> brightest)
    "B0": (0x2E, 0x20, 0x16, 255),  # #2e2016 deepest bark shadow
    "B1": (0x4C, 0x36, 0x20, 255),  # #4c3620 dark shaded bark / furrow
    "B2": (0x70, 0x50, 0x2E, 255),  # #70502e warm mid-brown cylinder body
    "B3": (0x96, 0x70, 0x42, 255),  # #967042 sunlit left bark ridge & root top
    # Mossy slate stone ramp (darkest -> brightest)
    "S0": (0x2B, 0x39, 0x34, 255),  # #2b3934 deep slate crack / right-bottom edge
    "S1": (0x6F, 0x7C, 0x78, 255),  # #6f7c78 shaded front-right stone facet
    "S2": (0x92, 0x94, 0x91, 255),  # #929491 mid front-left stone facet
    "S3": (0xB4, 0xC8, 0xB0, 255),  # #b4c8b0 pale mossy top bevel lip
    "S4": (0xD9, 0xD2, 0xBE, 255),  # #d9d2be sunlit 3/4 top stone plane
    # Woodland fungi accents
    "M1": (0xA2, 0x5A, 0x30, 255),  # #a25a30 shaded cap underside
    "M2": (0xDC, 0x9F, 0x5C, 255),  # #dc9f5c warm chanterelle cap
    "M3": (0xFF, 0xF0, 0xC0, 255),  # #fff0c0 sunlit cap rim / stem
}

TRANSPARENT = (0, 0, 0, 0)

LEG = {
    "0": "F0",
    "1": "F1",
    "2": "F2",
    "3": "F3",
    "4": "F4",
    "5": "F5",
    "b": "B0",
    "d": "B1",
    "m": "B2",
    "l": "B3",
    "s": "S0",
    "t": "S1",
    "u": "S2",
    "v": "S3",
    "w": "S4",
    "c": "M1",
    "o": "M2",
    "y": "M3",
}


class GridCanvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.px: list[list[str | None]] = [[None for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, key: str | None):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = key

    def get(self, x: int, y: int) -> str | None:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return None

    def rect(self, x: int, y: int, w: int, h: int, key: str):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, key)

    def hspan(self, y: int, x0: int, x1: int, key: str):
        if x1 < x0:
            x0, x1 = x1, x0
        for xx in range(x0, x1 + 1):
            self.set(xx, y, key)

    def poly(self, pts: list[tuple[int, int]], key: str):
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = int(round(xs[i]))
                xb = int(round(xs[i + 1])) - 1
                if xb >= xa:
                    self.hspan(y, xa, xb, key)

    def stamp(self, x0: int, y0: int, rows: list[str], legend: dict[str, str] = LEG):
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "." or ch == " ":
                    continue
                key = legend.get(ch)
                if key is not None:
                    self.set(x0 + dx, y0 + dy, key)


# ---------------------------------------------------------------------------
# Hand-Sculpted Jagged Leaf-Cluster Sub-Lobes (3/4 top-plane volume!)
# Modeled directly on bd-eco-grove-duo-overlap.png & oak-copse-triad-5x4:
#   - Generous 3-5px deep sunlit 3/4 top leaf table (F5 #94b353) with 2px F4
#     leaf dimples and open top-left sel-out (zero dark outline ring!)
#   - Jagged 2-5px interlocking F4 -> F3 -> F2 leaf-tuft teeth
#   - Serrated outer leaf notches and crisp F1/F0 bottom-right overhang lip
# ---------------------------------------------------------------------------

LOBE_CREST_WIDE = [
    "....5555...55554...",
    "..555555545555544..",
    ".55544555555445543.",
    "5555555445544443332",
    "5544554444443343321",
    "4444443334433332211",
    ".443333223332222110",
    ".33322222221121100.",
    "..322111221111000..",
    "...1100..110000....",
]

LOBE_SUN_LEFT = [
    "...55554..555...",
    ".5555554455543..",
    "555445554454432.",
    "555544444433321.",
    "5444433343332210",
    "4443322333221100",
    ".33322222211100.",
    ".3322111211000..",
    "..22110011000...",
    "...100...000....",
]

LOBE_FRONT_TUFT = [
    "...5555..555...",
    ".555555455543..",
    "55544554444332.",
    "55444433433321.",
    "444333333222110",
    ".43332222211100",
    ".3322112111000.",
    "..2110011000...",
    "...000..000....",
]

LOBE_MID_BOUGH = [
    "...5554..4443...",
    ".5554444444332..",
    "544443344333221.",
    "4443333333222110",
    "4333222322211100",
    ".33221122111100.",
    ".2221111110000..",
    "..21100010000...",
    "...000...000....",
]

LOBE_SHADE_RIGHT = [
    "..55443..4432...",
    ".5444333443321..",
    "444333233322210.",
    "433222223221110.",
    "3322211222111000",
    "222111121110000.",
    ".2211001110000..",
    ".211000010000...",
    "..1000...000....",
]

LOBE_UNDER_SKIRT = [
    "..443332.33221...",
    ".44332223322211..",
    "3332222222211100.",
    "33221112211110000",
    "2221100111100000.",
    ".21100001100000..",
    "..1000...0000....",
]


def draw_conifer_spire(g: GridCanvas):
    """
    Tree 1 (Back-center-left): Cohesive tiered serrated conifer spire
    modeled on bd-eco-tree-columnar-b.png (x = 25..50, y = 2..49).
    """
    # Mossy turf bed & contoured 2px grounded contact shadow (x = 30..46, y = 44..49)
    g.stamp(
        30,
        44,
        [
            "..4433322222211..",
            ".443332222111110.",
            ".332221111111100.",
            ".000000000000000.",
            "..0000000000000..",
        ],
    )

    # Stout root-flared conifer trunk gripping the mossy bed (x = 32..45, y = 38..46)
    g.stamp(
        32,
        38,
        [
            "...bbbbbbb....",
            "...bmmddbb....",
            "..lmmmdddbb...",
            "..lmmbmddbb...",
            ".llmmmdmdbbb..",
            ".llmmddmdbbbb.",
            "lllmmdddbdbbb.",
            "llmm.dddb..bb.",
        ],
    )
    g.hspan(47, 31, 45, "F0")
    g.hspan(48, 33, 43, "F0")

    # Solid inner dark pine spine so zero background leaks between tiers
    g.poly([(38, 4), (31, 38), (45, 38), (39, 4)], "F1")

    # Tier 6 (lowest widest bough skirt, y = 32..40, x = 25..50)
    g.stamp(
        25,
        32,
        [
            "..55433.544332.3322221....",
            ".5544333443332233222111...",
            "554433224333221322211110..",
            "4433222133222112221110000.",
            "4332211033221102211100000.",
            ".32211002211000211000000..",
            "..1100...11000..00000.....",
        ],
    )

    # Tier 5 (y = 26..34, x = 26..49)
    g.stamp(
        26,
        26,
        [
            "..55433.543332.332221...",
            ".554433444332233222111..",
            "55443224333221322111100.",
            "44332213322211221110000.",
            ".332110322110021100000..",
            "..1100..11000..0000.....",
        ],
    )

    # Tier 4 (y = 20..28, x = 28..48)
    g.stamp(
        28,
        20,
        [
            "..5543.54332.33221..",
            ".554433443322322110.",
            "55433224332212211100",
            "4332211322110211000.",
            ".32110021100010000..",
            "..000...1000..000...",
        ],
    )

    # Tier 3 (y = 14..21, x = 30..46)
    g.stamp(
        30,
        14,
        [
            "..5543.54322.321..",
            ".5544344332232210.",
            "54432233221121100.",
            "43221132210011000.",
            ".21100.1000..000..",
        ],
    )

    # Tier 2 (y = 9..15, x = 32..44)
    g.stamp(
        32,
        9,
        [
            "..554343321..",
            ".55433432210.",
            "4433223211000",
            ".32110210000.",
            "..000..000...",
        ],
    )

    # Tier 1 (pointed conifer spire leader, y = 2..10, x = 34..42)
    g.stamp(
        34,
        2,
        [
            "....54...",
            "...553...",
            "...5432..",
            "..554321.",
            ".55433210",
            ".43322100",
            "..210000.",
        ],
    )


def draw_back_right_oak(g: GridCanvas):
    """
    Tree 2 (Back-right): Tall jagged Keyaki-tuft oak (x = 45..88, y = 4..52).
    Dense cohesive multi-lobed canopy + forked cylindrical trunk + splayed roots
    firmly planted into mossy turf (zero root-to-turf gaps!).
    """
    # Mossy turf mound & contoured 2px base shadow (x = 50..75, y = 43..51)
    g.stamp(
        50,
        43,
        [
            "....444333332222222111....",
            "..444333332222222111110...",
            ".44433332222221111111110..",
            ".43332222211111111111100..",
            ".33222211111111111111000..",
            ".22111111111111111110000..",
            "000000000000000000000000..",
            ".0000000000000000000000...",
        ],
    )

    # Dark under-canopy pocket between forked limbs so no sky pinhole leaks through crotch
    g.rect(55, 29, 14, 6, "B0")

    # Cylindrical forked trunk & splayed 3/4 root toes gripping turf (x = 51..74, y = 29..49)
    g.stamp(
        51,
        29,
        [
            "...bbbbbb.....bbbbbbb..",
            "...bbmmddb...bbmmmddb..",
            "....bmmddb..bbmmddbb...",
            "....lmmddbb.bmmddbb....",
            ".....lmmddbbmmddbb.....",
            ".....llmmddmmddbb......",
            "......llmmmmddbb.......",
            "......llmmbmddbb.......",
            "......llmmbmddbb.......",
            "......llmmddmdbb.......",
            ".....lllmmddmdbbb......",
            ".....llmmmdmddbbb......",
            "....lllmmddmddbbbb.....",
            "...lllmmdddmdddbbbb....",
            "..lllmm.llmmdddbdbbb...",
            ".lllmm..llmmdd..ddbbb..",
            "lllmm...llmmdd...ddbb..",
            "llmm....llmm......ddb..",
            "........llm............",
        ],
    )
    # Contoured 2px contact shadow hugging splayed root tips
    g.hspan(50, 50, 73, "F0")
    g.hspan(51, 51, 72, "F0")
    g.hspan(52, 57, 65, "F0")

    # Cohesive inner dark-foliage core connecting all lobes & meeting trunk limbs
    g.poly([(56, 7), (47, 20), (50, 31), (78, 32), (84, 21), (74, 9)], "F2")
    g.poly([(50, 27), (53, 33), (75, 33), (81, 26)], "F1")

    # Back/lower & right shaded sub-lobes first
    g.stamp(60, 25, LOBE_UNDER_SKIRT)
    g.stamp(48, 24, LOBE_UNDER_SKIRT)
    g.stamp(71, 19, LOBE_SHADE_RIGHT)
    g.stamp(69, 10, LOBE_SHADE_RIGHT)

    # Mid-canopy interlocking bough clusters
    g.stamp(58, 17, LOBE_MID_BOUGH)
    g.stamp(62, 11, LOBE_MID_BOUGH)

    # Sunlit left wing, upper crown crest, and front leaf-tuft cushions
    g.stamp(45, 16, LOBE_SUN_LEFT)
    g.stamp(48, 9, LOBE_SUN_LEFT)
    g.stamp(55, 4, LOBE_CREST_WIDE)
    g.stamp(54, 15, LOBE_FRONT_TUFT)
    g.stamp(49, 21, LOBE_FRONT_TUFT)

    # Subtle diagonal 3-4px twig peeks tucked inside dark canopy crotches
    g.stamp(
        60,
        23,
        [
            ".mm",
            "mdd",
        ],
    )
    g.stamp(
        68,
        18,
        [
            "mm.",
            ".dd",
        ],
    )


def draw_midground_glade_floor(g: GridCanvas):
    """
    Central sunlit glade floor (y = 48..61):
      - Beveled 3/4 mossy slate boulder (x = 43..59, y = 48..60)
      - Woodland chanterelle mushroom pair tucked at boulder's shaded right base
      - Star-splayed 3/4 serrated woodland fern rosettes bridging staggered trunks
    """
    # Dappled mossy woodland glade floor bed linking ferns & boulder
    g.stamp(
        26,
        52,
        [
            "...443332222...333222222222...443332222...",
            ".443332222111.33222211111111.43332222111..",
            ".3322211111000221111100000000322211111000.",
        ],
    )

    # 3/4 Beveled Mossy Slate Boulder (x = 43..59, y = 48..60)
    # Top sunlit table (S4) -> crisp 1px bevel lip (S3) -> textured front-left (S2/S1) & right shade (S1/S0)
    g.stamp(
        43,
        48,
        [
            "..5544.wwwwww....",
            ".55543wwwwwwwwv..",
            "554332vwwwwwwwvt.",
            "443210vvvvvvvvvtt",
            ".3210.uuuuuvvvtts",
            "..10..uuttustttts",
            "......uuuuustttts",
            "......uuuuutttsss",
            "......uuuuttttsss",
            ".......uutttssss.",
            "......00000000000",
            ".......000000000.",
        ],
    )

    # Small woodland chanterelle pair tucked at shaded right base of boulder (x = 57..61, y = 55..60)
    g.stamp(
        57,
        55,
        [
            ".yyoo",
            "yoocc",
            ".yyo.",
            ".yyc.",
            "00000",
        ],
    )

    # Star-splayed 3/4 Woodland Fern Rosette A (x = 25..43, y = 48..59)
    # Distinct arching serrated frond blades radiating from deep F0/F1 center rosette
    g.stamp(
        25,
        48,
        [
            ".554..........554.",
            "..5543.......5443.",
            "...44332....44321.",
            "554.43321..432210.",
            ".55443210013321...",
            "..443211001233321.",
            ".54432124321233220",
            "443321023321012210",
            ".0000000000000000.",
            "..00000000000000..",
        ],
    )

    # Star-splayed 3/4 Woodland Fern Rosette B (x = 60..75, y = 48..59)
    g.stamp(
        60,
        48,
        [
            ".554........544",
            "..5543.....4432",
            "...44321..43221",
            "554.33210132210",
            ".54432110013321",
            "..4321233212210",
            ".44321232100100",
            ".0000000000000.",
            "..00000000000..",
        ],
    )


def draw_foreground_left_forked_broadleaf(g: GridCanvas):
    """
    Tree 3 (Foreground-left): Forked medium broadleaf overlapping cleanly in front
    of the lower-left conifer spire (x = 2..41, y = 14..60).
    """
    # Mossy woodland turf mound & far-left fern fronds under splayed roots (x = 3..31, y = 50..59)
    g.stamp(
        3,
        50,
        [
            ".554......................",
            "..5543...44433332222211...",
            "5544332.4433332222111110..",
            ".443322133322221111111000.",
            "..33221122211111111110000.",
            "..00000000000000000000000.",
            "...000000000000000000000..",
        ],
    )

    # Dark canopy-overhang shadow pocket between forked limbs (zero sky pinhole!)
    g.rect(14, 35, 13, 6, "B0")

    # Forked Y-shaped cylindrical trunk & splayed 3/4 root toes gripping the turf (x = 10..30, y = 35..57)
    g.stamp(
        10,
        35,
        [
            "..bbbbbb......bbbbbbb",
            "..bbmmddb....bbmmmddb",
            "...bmmddb...bbmmddbb.",
            "...lmmddbb..bmmddbb..",
            "....llmmddbbmmddbb...",
            ".....llmmddmmddbb....",
            "......llmmmmddbb.....",
            "......llmmbmddbb.....",
            "......llmmbmddbb.....",
            "......llmmddmdbb.....",
            "......llmmddmdbb.....",
            ".....lllmmddmdbbb....",
            ".....llmmmdmddbbb....",
            "....lllmmddmddbbbb...",
            "...lllmmdddmdddbbbb..",
            "..lllmm.llmmdd.ddbbb.",
            ".lllmm..llmmdd..ddbbb",
            ".llmm...llmmd....ddbb",
            "........llmm.........",
        ],
    )
    # Contoured 2px grounded contact shadow hugging front-left root toes (y = 57..59)
    g.hspan(57, 9, 30, "F0")
    g.hspan(58, 10, 29, "F0")
    g.hspan(59, 17, 23, "F0")

    # Cohesive inner foliage core uniting the twin-forked crown & meeting both limbs
    g.poly([(11, 17), (4, 27), (6, 37), (35, 38), (39, 27), (31, 18)], "F2")
    g.poly([(6, 33), (10, 38), (34, 38), (37, 32)], "F1")

    # Shaded right & lower-overhang boughs first (carves crisp dark F0/F1 edge
    # in front of the conifer spire behind!)
    g.stamp(20, 31, LOBE_UNDER_SKIRT)
    g.stamp(4, 30, LOBE_UNDER_SKIRT)
    g.stamp(25, 25, LOBE_SHADE_RIGHT)
    g.stamp(24, 17, LOBE_SHADE_RIGHT)

    # Mid-canopy & right-fork bough tufts
    g.stamp(16, 24, LOBE_MID_BOUGH)
    g.stamp(20, 17, LOBE_FRONT_TUFT)

    # Sunlit left-sweeping bough, upper-left crown crest & center-front tuft cushion
    g.stamp(2, 24, LOBE_SUN_LEFT)
    g.stamp(5, 17, LOBE_SUN_LEFT)
    g.stamp(9, 14, LOBE_CREST_WIDE)
    g.stamp(12, 23, LOBE_FRONT_TUFT)

    # Subtle diagonal 3-4px twig peek in fork canopy pocket
    g.stamp(
        21,
        30,
        [
            ".mm",
            "mdd",
        ],
    )


def draw_foreground_right_young_oak(g: GridCanvas):
    """
    Tree 4 (Foreground-right): Compact young oak overlapping in front of the
    back-right tall oak's lower-right trunk/canopy (x = 63..94, y = 24..62).
    """
    # Mossy turf bed + right flank fern fronds under splayed roots (x = 69..94, y = 52..61)
    g.stamp(
        69,
        52,
        [
            "....................554..",
            "...4433322222211...55432.",
            ".4433322221111110.544321.",
            ".33222111111111004433210.",
            ".22111111111110003322100.",
            "00000000000000000000000..",
            ".000000000000000000000...",
        ],
    )

    # Compact sturdy cylindrical trunk & splayed 3/4 root toes (x = 70..86, y = 43..59)
    g.stamp(
        70,
        43,
        [
            "...bbbbbbbb.....",
            "...bbmmmddbb....",
            "....bmmdddbb....",
            ".....lmmddbb....",
            ".....llmmddb....",
            ".....llmmddb....",
            ".....llmmddbb...",
            ".....llmmdmdbb..",
            "....lllmmddmdbb.",
            "...lllmmdddmddbb",
            "..lllmm.llmmddbb",
            ".lllmm..llmmddbb",
            ".llmm...llmmd.bb",
            "........llmm....",
        ],
    )
    # Contoured 2px grounded contact shadow hugging front-right root toes (y = 59..61)
    g.hspan(59, 70, 91, "F0")
    g.hspan(60, 71, 90, "F0")
    g.hspan(61, 77, 83, "F0")

    # Cohesive inner dark foliage core connecting young-oak lobes to trunk top
    g.poly([(69, 27), (65, 35), (67, 44), (88, 44), (91, 35), (84, 27)], "F2")
    g.poly([(67, 40), (71, 45), (87, 45), (90, 39)], "F1")

    # Shaded lower & right sub-lobes first
    g.stamp(71, 38, LOBE_UNDER_SKIRT)
    g.stamp(78, 33, LOBE_SHADE_RIGHT)
    g.stamp(77, 27, LOBE_SHADE_RIGHT)

    # Sunlit left & upper-left crest tufts (bright F5/F4 open sel-out popping
    # directly against the dark F1/F0 lower canopy of the back-right tall oak!)
    g.stamp(63, 32, LOBE_SUN_LEFT)
    g.stamp(66, 24, LOBE_CREST_WIDE)
    g.stamp(69, 31, LOBE_FRONT_TUFT)

    # Subtle diagonal 3-4px branchlet peek
    g.stamp(
        77,
        38,
        [
            "mm.",
            ".dd",
        ],
    )


def enforce_cluster_discipline(g: GridCanvas):
    """
    Ensures 100% crisp 2-5px+ pixel clusters:
      1. Closes any 1px internal transparent pinhole surrounded by 4 opaque neighbors.
      2. Removes any detached 1px floating pixel.
      3. Merges any 1px single-color orphan (0 orthogonal neighbors of exact same color)
         into its dominant adjacent same-material cluster.
    """
    for y in range(1, g.h - 1):
        for x in range(1, g.w - 1):
            if g.get(x, y) is None:
                nbrs = [g.get(x - 1, y), g.get(x + 1, y), g.get(x, y - 1), g.get(x, y + 1)]
                if all(n is not None for n in nbrs):
                    g.set(x, y, nbrs[0])

    for y in range(g.h):
        for x in range(g.w):
            if g.get(x, y) is None:
                continue
            orth = [g.get(x - 1, y), g.get(x + 1, y), g.get(x, y - 1), g.get(x, y + 1)]
            if all(n is None for n in orth):
                g.set(x, y, None)

    for _ in range(4):
        updates: list[tuple[int, int, str]] = []
        for y in range(g.h):
            for x in range(g.w):
                cur = g.get(x, y)
                if cur is None:
                    continue
                orth = [
                    n
                    for n in (
                        g.get(x - 1, y),
                        g.get(x + 1, y),
                        g.get(x, y - 1),
                        g.get(x, y + 1),
                    )
                    if n is not None
                ]
                if not orth or cur in orth:
                    continue
                same_fam = [n for n in orth if n[0] == cur[0]]
                pool = same_fam if same_fam else orth
                best = max(set(pool), key=pool.count)
                updates.append((x, y, best))
        if not updates:
            break
        for x, y, best in updates:
            g.set(x, y, best)


def build_image() -> Image.Image:
    g = GridCanvas(W, H)

    draw_conifer_spire(g)
    draw_back_right_oak(g)
    draw_midground_glade_floor(g)
    draw_foreground_left_forked_broadleaf(g)
    draw_foreground_right_young_oak(g)
    enforce_cluster_discipline(g)

    img = Image.new("RGBA", (W, H), TRANSPARENT)
    pixels = img.load()
    for y in range(H):
        for x in range(W):
            key = g.get(x, y)
            if key is not None:
                pixels[x, y] = PAL[key]
    return img


def main():
    out_path = (
        Path(__file__).resolve().parent
        / "pieces"
        / "bd-eco-grove-mixed-glade.png"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img = build_image()
    img.save(out_path, format="PNG")
    print(f"Wrote {out_path} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
