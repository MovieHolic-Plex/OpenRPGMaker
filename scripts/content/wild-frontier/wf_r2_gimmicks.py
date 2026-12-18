#!/usr/bin/env python3
"""Wild-Frontier Wave 1 — Round 2 Batch 2: Korok Puzzles, Multi-State Chests & Interactive Gimmicks.

Crafts 12 distinct BoTW-inspired 3/4 top-down puzzle, Korok, multi-state chest, shrine switch/orb,
and glacial ice props using genuine `object-gen-v2` Carbon 4 Medium pixel craft locked 100% to
`palettes/fable-city.json` (`pv=0, av=0, #000000=0px`, binary alpha 0|255):

  1. `korok-pinwheel.png`         (16x32, 1x2)
  2. `korok-offering-statues.png` (48x32, 3x2)
  3. `korok-flower-yellow.png`    (16x16, 1x1)
  4. `wood-chest-closed.png`      (16x16, 1x1)
  5. `wood-chest-open.png`        (16x16, 1x1)
  6. `iron-chest-closed.png`      (16x16, 1x1)
  7. `iron-chest-open.png`        (16x16, 1x1)
  8. `sheikah-orb.png`            (16x16, 1x1)
  9. `sheikah-orb-socket.png`     (32x32, 2x2)
 10. `pressure-plate-up.png`      (16x16, 1x1)
 11. `pressure-plate-down.png`    (16x16, 1x1)
 12. `melting-ice-block.png`      (32x32, 2x2)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OGV2_ROOT = WORKSPACE / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
OUT_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "props" / "gimmicks"

QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/wild_frontier_vqa/r2_b2_gimmicks_4x.png"
)

RGBA = tuple[int, int, int, int]
Ramps = dict[str, list[RGBA]]
CLEAR: RGBA = (0, 0, 0, 0)
T = 16


def load_ramps(palette_path: Path = PALETTE_PATH) -> Ramps:
    raw = json.loads(palette_path.read_text(encoding="utf-8"))["ramps"]
    out: Ramps = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append((*rgb, 255))
        out[name] = cols
    return out


class PixCanvas:
    """Strict palette-locked binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int, ramps: Ramps) -> None:
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self._px = self.im.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        return self.R[ramp][idx]

    def put(self, x: int, y: int, col: RGBA | None) -> None:
        if col is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self._px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return CLEAR

    def put_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self._px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self._px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self._px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self._px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ascii_stamp(self, x0: int, y0: int, rows: list[str], cmap: dict[str, RGBA]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                col = cmap.get(ch)
                if col is not None and col[3] != 0:
                    self.put(x0 + dx, y0 + dy, col)


# ===========================================================================
# 1. korok-pinwheel.png (16x32, 1x2)
# ===========================================================================
def build_korok_pinwheel(R: Ramps) -> Image.Image:
    """16x32 Spinning wooden-stick Korok pinwheel with golden/red/cream paper blades in mossy tuft."""
    cv = PixCanvas(16, 32, R)
    c = cv.c

    # Ground contact shadow & mossy grass tuft at base (y=22..30, x=2..13)
    tuft_rows = [
        ".....g..h.......",  # y=22 sprouting grass tips
        "...f.G..H.l.....",  # y=23
        "..fGgMmmhHlL....",  # y=24 upper mossy mound + blades
        "..dFgMmNnhGlf...",  # y=25 sunlit NW moss & emerald tuft
        ".#dDfGmMmgFdd#..",  # y=26 stick enters moss center
        ".#0dDfGmMfDd0#..",  # y=27 shaded under-tuft
        "..#00dDdDd00##..",  # y=28 deep moss root collar
        "...##########...",  # y=29 soft contact shadow
        "....########....",  # y=30
    ]
    cv.ascii_stamp(
        0,
        22,
        tuft_rows,
        {
            ".": CLEAR,
            "#": c("foliage", 0),  # #0e2024 deep meadow contact shadow
            "0": c("foliage", 1),  # #163428 dark leaf recess
            "d": c("foliage", 2),  # #204c2c shaded grass
            "D": c("moss", 1),     # #3a4526 deep moss
            "f": c("foliage", 3),  # #2f6a36 emerald grass blade
            "F": c("moss", 2),     # #566432 mid moss
            "g": c("foliage", 4),  # #4b8c3c sunlit leaf
            "G": c("moss", 3),     # #768644 lit moss cushion
            "m": c("moss", 4),     # #98a85e bright moss highlight
            "M": c("foliage", 5),  # #73b83e lime sprout highlight
            "n": c("cream", 5),    # #f2e8c4 tiny clover blossom pip
            "N": c("yellow", 4),   # #ecd060 tiny blossom center
            "h": c("lawn", 4),     # #5c9c3d grass tip
            "H": c("foliage", 5),  # #73b83e lit blade
            "l": c("lawn", 3),     # #4b8c3c mid blade
            "L": c("moss", 2),     # #566432 right moss tip
        },
    )

    # Cylindrical wooden stick planted into mossy tuft (x=6..9, y=13..26)
    for y in range(13, 27):
        if y <= 24:
            cv.put(6, y, c("wood", 0))  # soft dark-wood contour left
            cv.put(9, y, c("wood", 0))  # soft dark-wood contour right
        # 2px stick core (x=7 lit NW cedar, x=8 shaded oak)
        if y <= 15:
            # shadow cast directly under paper pinwheel sails
            cv.put(7, y, c("wood", 2))
            cv.put(8, y, c("wood", 1))
        else:
            cv.put(7, y, c("cedar", 5) if y < 22 else c("cedar", 4))
            cv.put(8, y, c("wood", 3) if y < 23 else c("wood", 2))
    # Root collar shadow where stick meets moss
    cv.put(7, 26, c("wood", 1))
    cv.put(8, 26, c("wood", 0))

    # Cheerful 4-blade folded paper pinwheel head (y=2..15, x=1..14, hub at x=7..8, y=8..9)
    # 4 balanced 90-degree rotational paper sails curling into the central pin hub:
    #   NW sail: Warm Cream/Ivory paper + shaded fold pocket
    #   NE sail: Cheerful Crimson-Red paper + shaded crimson curl
    #   SE sail: Bright Golden-Yellow paper + amber inner curl
    #   SW sail: Warm Coral-Red / Golden-Orange paper + inner curl
    wheel_rows = [
        "..cccc....rrr...",  # y=2
        ".cWWWWc..rSSSr..",  # y=3
        ".cWCCCkc.rSRRRr.",  # y=4
        "..ckkCCc.rMMRRr.",  # y=5
        "...cckCCcrMRRr..",  # y=6
        "..oo.cCCBBMRr...",  # y=7
        ".oPPooLBByYyy...",  # y=8
        ".oPOOLLBBYYZZy..",  # y=9
        ".oOOOOo.yaYZZy..",  # y=10
        "..oOOo..yaaZZy..",  # y=11
        "...oo....yZZZy..",  # y=12
        "..........yyy...",  # y=13
    ]
    cv.ascii_stamp(
        0,
        2,
        wheel_rows,
        {
            ".": CLEAR,
            # NW Cream/Ivory paper blade
            "c": c("cream", 0),   # #5e4f5c soft warm-umber paper contour
            "k": c("cream", 2),   # #ab9a78 inner curled paper pocket
            "C": c("cream", 5),   # #f2e8c4 crisp ivory paper face
            "W": c("cream", 6),   # #faf3dc bright sunlit fold crest
            # NE Crimson-Red paper blade
            "r": c("red", 0),     # #3a1030 deep claret paper contour
            "M": c("red", 2),     # #8e2a30 folded inner crimson curl
            "R": c("red", 3),     # #b84434 rich crimson blade
            "S": c("red", 4),     # #d86a44 bright sunlit vermilion fold
            # SE Golden-Yellow paper blade
            "y": c("yellow", 0),  # #4a3020 dark ochre paper contour
            "a": c("yellow", 2),  # #aa8024 inner folded gold curl
            "Y": c("yellow", 3),  # #d4ac38 warm golden paper
            "Z": c("yellow", 5),  # #f8eca0 bright lemon-gold fold highlight
            # SW Coral-Red / Golden-Amber paper blade
            "o": c("red", 0),     # #3a1030 deep warm contour
            "L": c("orange", 2),  # #a85420 inner curled amber fold
            "O": c("red", 3),     # #b84434 cheerful red outer face
            "P": c("orange", 4),  # #e8a448 sunlit golden-coral fold crest
            # Central wooden/brass pin button
            "B": c("yellow", 4),  # #ecd060 brass pin head
        },
    )
    # Crisp 2x2 central brass/wood pin button at (7..8, 8..9)
    cv.put(7, 8, c("cream", 6))
    cv.put(8, 8, c("yellow", 4))
    cv.put(7, 9, c("yellow", 3))
    cv.put(8, 9, c("wood", 1))

    return cv.im


# ===========================================================================
# 2. korok-offering-statues.png (48x32, 3x2)
# ===========================================================================
def _draw_jizo_statue(
    cv: PixCanvas,
    x0: int,
    y0: int,
    *,
    moss_side: str,
    tall_hood: bool = False,
) -> None:
    """Draw one 14x19 weathered mossy stone Korok/Jizo statue (x0..x0+13, y0..y0+18)."""
    c = cv.c
    s_out = c("stone", 0)      # #2b203f carved stone contour
    s_shd = c("stone", 1)      # #4a3a52 deep carved eye/groove shadow
    s_drk = c("stone", 2)      # #6d6363 shaded stone right side
    s_mid = c("flagstone", 3)  # #7e7c68 olive-weathered stone mid
    s_warm = c("flagstone", 4) # #9c9a82 warm lichen-aged stone
    s_lit = c("stone", 5)      # #c4b8ac sunlit NW stone face
    s_top = c("stone", 6)      # #dcd4c4 bright hood crown

    # Ceremonial weathered red cloth bib (iconic BoTW Jizo offering statue detail!)
    b_out = c("red", 0)        # #3a1030
    b_shd = c("red", 1)        # #641a30
    b_mid = c("red", 2)        # #8e2a30
    b_lit = c("red", 3)        # #b84434
    b_hi = c("red", 4)         # #d86a44

    # Optional extra 1px pointed stone ear/hood tip on center statue for organic variety
    if tall_hood:
        cv.hline(x0 + 5, x0 + 8, y0 - 1, s_out)
        cv.put(x0 + 6, y0, s_top)
        cv.put(x0 + 7, y0, s_lit)

    # 14-wide x 18-tall Jizo stone figure + mossy stone plinth
    rows = [
        "....######....",  # dy=0  pointed/rounded Jizo stone hood crown
        "...#TTLLmm#...",  # dy=1
        "..#TTLLLwm2#..",  # dy=2  3/4 top-left sunlit hood
        "..#TLLLLwm2#..",  # dy=3
        "..#LL1LLw12#..",  # dy=4  gentle carved squinting Jizo eyes (1)
        "..#LLLwwLw2#..",  # dy=5  round stone cheeks & nose bridge
        "...#1LLw21#...",  # dy=6  neck / chin shadow
        "..#LHRRRrb2#..",  # dy=7  weathered red cloth Jizo bib + stone shoulders
        ".#TLHRRRrbm2#.",  # dy=8  folded stone hands under bib
        ".#LLwbRRbmm2#.",  # dy=9  bib point
        ".#LLwwLLwm22#.",  # dy=10 seated stone lap / robe folds
        ".#Lwwwm1wm22#.",  # dy=11
        ".#2mwwmmwm21#.",  # dy=12 lower robe base
        "#TLLLLLwwwm22#",  # dy=13 3/4 stone pedestal top bevel
        "#2mwmm22m2211#",  # dy=14 pedestal front stone face
        "#122211111110#",  # dy=15 grounded mossy plinth base
    ]
    cmap = {
        ".": CLEAR,
        "#": s_out,
        "0": s_out,
        "1": s_shd,
        "2": s_drk,
        "m": s_mid,
        "w": s_warm,
        "L": s_lit,
        "T": s_top,
        "b": b_out,
        "r": b_shd,
        "R": b_lit,
        "H": b_hi,
    }
    if tall_hood:
        # Keep crown clean when extended 1px higher
        rows[0] = "...###TT###..."
    cv.ascii_stamp(x0, y0, rows, cmap)
    # Soft mid-red shade on right half of bib so it wraps volumetrically
    cv.put(x0 + 7, y0 + 7, b_mid)
    cv.put(x0 + 7, y0 + 8, b_mid)

    # Sculpted highland moss cushions clinging naturally to hood & shoulders
    m1, m2, m3, m4 = c("moss", 1), c("moss", 2), c("moss", 3), c("moss", 4)
    f2, f3, f4 = c("foliage", 2), c("foliage", 3), c("foliage", 4)
    if moss_side == "left":
        moss_pts = [
            (3, 1, m4), (4, 1, m3), (2, 2, m3), (3, 2, f4), (4, 2, m2), (2, 3, f2),
            (2, 13, m4), (3, 13, m3), (1, 14, f3), (2, 14, m2), (11, 14, m2), (12, 15, f2),
        ]
    elif moss_side == "center":
        moss_pts = [
            (8, 1, m3), (9, 1, m2), (9, 2, f4), (10, 2, m3), (10, 3, m1),
            (2, 8, m3), (2, 9, f3), (3, 13, m4), (4, 13, m3), (10, 13, m3), (11, 14, m2),
        ]
    else:
        moss_pts = [
            (4, 1, m4), (5, 1, m3), (9, 2, m3), (10, 2, m2), (11, 3, m1),
            (10, 8, m3), (11, 8, m2), (11, 9, m1),
            (2, 13, m3), (9, 13, m4), (10, 13, f4), (11, 14, f3), (10, 14, m2),
        ]
    for dx, dy, col in moss_pts:
        cv.put(x0 + dx, y0 + dy, col)


def _draw_offering_dish(cv: PixCanvas, cx: int, y_dish: int, *, has_apple: bool) -> None:
    """Draw a 3/4 shallow carved circular stone offering dish (11x8) in front of a Jizo statue."""
    c = cv.c
    # Dish footprint: x in cx-5 .. cx+5 (11px wide), y in y_dish .. y_dish+7 (8px tall)
    # Perfectly readable concave stone bowl when empty, or cradling a crisp glossy red apple!
    dish_rows = [
        "..#######..",  # dy=0 back rim contour
        ".#TTLLLmm#.",  # dy=1 lit 3/4 stone rim back
        "#TL1112wm2#",  # dy=2 concave recessed interior (dark NW inner wall -> lit SE floor)
        "#T1122www2#",  # dy=3 empty bowl floor clearly concave!
        "#TL2wwwwL2#",  # dy=4
        ".#TTLLLL2#.",  # dy=5 raised front stone lip catchlight
        ".#2mm2210#.",  # dy=6 3/4 stone bowl front base thickness
        "..#######..",  # dy=7 grounded meadow contact shadow
    ]
    cv.ascii_stamp(
        cx - 5,
        y_dish,
        dish_rows,
        {
            ".": CLEAR,
            "#": c("foliage", 0),   # grounded meadow shadow
            "0": c("stone", 0),     # dark stone contour
            "1": c("stone", 1),     # deep concave inner rim shadow
            "2": c("stone", 2),     # shaded stone
            "m": c("flagstone", 3), # weathered olive-stone mid
            "w": c("stone", 4),     # pale concave bowl floor
            "L": c("stone", 5),     # sunlit stone rim
            "T": c("stone", 6),     # bright NW rim bevel
        },
    )
    # Restore crisp stone contour along top rim (dy=0)
    cv.hline(cx - 3, cx + 3, y_dish, c("stone", 0))
    cv.put(cx - 4, y_dish + 1, c("stone", 0))
    cv.put(cx + 4, y_dish + 1, c("stone", 0))

    if has_apple:
        # Plump, crisp glossy BoTW Red Apple sitting inside the stone offering dish!
        # Centered at (cx, y_dish + 1..2), casting shadow onto the stone bowl floor (dy=4)
        apple_rows = [
            "...sGG...",  # dy=-2 tiny brown stem (s) + crisp 2px green leaf (G)
            ".rrRHRr..",  # dy=-1 plump bilobed apple shoulders
            "rWHRRRr0.",  # dy=0  glossy white-cream specular glint (W) + rich red body
            "rHRRRdd0.",  # dy=1  luscious crimson core + shaded lower-right curve
            ".rRddd0..",  # dy=2  base resting inside dish + cast shadow in bowl
        ]
        cv.ascii_stamp(
            cx - 4,
            y_dish - 1,
            apple_rows,
            {
                ".": CLEAR,
                "s": c("wood", 1),     # #33202a dark apple stem
                "G": c("foliage", 5),  # #73b83e bright crisp apple leaf
                "r": c("red", 1),      # #641a30 deep crimson apple contour
                "d": c("red", 2),      # #8e2a30 shaded claret apple belly
                "R": c("red", 3),      # #b84434 vibrant red apple skin
                "H": c("red", 4),      # #d86a44 warm sunlit red highlight
                "W": c("cream", 6),    # #faf3dc crisp glossy apple catchlight!
                "0": c("stone", 1),    # cast shadow inside the stone dish
            },
        )
        # Extra emerald shade pixel on leaf base
        cv.put(cx, y_dish - 1, c("foliage", 3))


def build_korok_offering_statues(R: Ramps) -> Image.Image:
    """48x32 Row of 3 mossy stone Korok/Jizo offering statues: 2 dishes with red apples, 1 empty dish."""
    cv = PixCanvas(48, 32, R)
    c = cv.c

    # Organic mossy stone base cushions & meadow shadow directly under each of the 3 shrine pedestals
    # (no artificial ruler-flat 44px horizontal green bar!)
    for cx_s in (8, 24, 40):
        cv.hline(cx_s - 6, cx_s + 6, 20, c("foliage", 0))
        cv.hline(cx_s - 5, cx_s + 5, 21, c("foliage", 1))
        for dx, col in ((-6, c("moss", 2)), (-5, c("foliage", 3)), (5, c("moss", 2)), (6, c("foliage", 1))):
            cv.put(cx_s + dx, 19, col)

    # Small wild grass & moss tufts tucked organically between the 3 statues (x=15..16 and x=31..32)
    for gx in (15, 31):
        cv.put(gx, 16, c("foliage", 4))
        cv.put(gx + 1, 17, c("moss", 4))
        cv.put(gx, 17, c("foliage", 3))
        cv.put(gx, 18, c("foliage", 2))
        cv.put(gx + 1, 18, c("moss", 2))
        cv.put(gx, 19, c("foliage", 0))
        cv.put(gx + 1, 19, c("foliage", 0))
        # Tiny clover tuft near offering bowls
        cv.put(gx, 24, c("foliage", 4))
        cv.put(gx + 1, 24, c("moss", 3))
        cv.put(gx, 25, c("foliage", 1))
        cv.put(gx + 1, 25, c("foliage", 0))

    # 3 Jizo Statues in a row: Left (x=1..14), Center (x=17..30), Right (x=33..46)
    _draw_jizo_statue(cv, 1, 4, moss_side="left", tall_hood=False)
    _draw_jizo_statue(cv, 17, 3, moss_side="center", tall_hood=True)
    _draw_jizo_statue(cv, 33, 4, moss_side="right", tall_hood=False)

    # 3 Flat Stone Offering Dishes in front (y=21..28):
    # Dish 1 (cx=8): crisp red apple!
    # Dish 2 (cx=24): crisp red apple!
    # Dish 3 (cx=40): EMPTY stone dish waiting for the player's apple!
    _draw_offering_dish(cv, 8, 21, has_apple=True)
    _draw_offering_dish(cv, 24, 21, has_apple=True)
    _draw_offering_dish(cv, 40, 21, has_apple=False)

    return cv.im


# ===========================================================================
# 3. korok-flower-yellow.png (16x16, 1x1)
# ===========================================================================
def build_korok_flower_yellow(R: Ramps) -> Image.Image:
    """16x16 Bright glowing golden-yellow Korok chase flower resting on lush leaves."""
    cv = PixCanvas(16, 16, R)
    c = cv.c

    # Lush radiating emerald leaves at base + radiant 5-petal golden-yellow Korok lily crown!
    rows = [
        "......yyy.......",  # y=0  top golden petal tip
        ".....yZZZy......",  # y=1
        "..yy.yZYZy.yy...",  # y=2  upper-left & upper-right star petals
        ".yZZyyYOYyyZZy..",  # y=3
        ".yZZZYOWOYZZZy..",  # y=4  glowing cream-gold stamen core (W)
        "..yyYYOWOYYyy...",  # y=5
        "..gfGYOOOYGfg...",  # y=6  lush leaf tips emerging beneath blossom
        ".dGGyYZYyYZYGd..",  # y=7  lower-left & lower-right golden petals
        "#dGfyyZZyyZZfGd#",  # y=8
        "#0dfGyyyyyyGfd0#",  # y=9
        ".#0dfGGsSGGfd0#.",  # y=10 short sturdy flower stem + broad base leaves
        ".#00dfGssGfd00#.",  # y=11
        "..##0dffdfd0##..",  # y=12
        "...##########...",  # y=13 soft meadow contact shadow
        ".....######.....",  # y=14
    ]
    cv.ascii_stamp(
        0,
        1,
        rows,
        {
            ".": CLEAR,
            "#": c("foliage", 0),  # #0e2024 deep meadow contact shadow
            "0": c("foliage", 1),  # #163428 dark leaf shadow
            "d": c("foliage", 2),  # #204c2c shaded emerald leaf
            "f": c("foliage", 3),  # #2f6a36 mid emerald leaf
            "g": c("foliage", 4),  # #4b8c3c sunlit leaf
            "G": c("foliage", 5),  # #73b83e bright lime-emerald leaf vein/crest
            "s": c("moss", 2),     # #566432 flower calyx / stem
            "S": c("moss", 4),     # #98a85e lit stem highlight
            "y": c("yellow", 1),   # #7a5420 warm golden-ochre petal contour
            "O": c("orange", 3),   # #d07a2c warm amber inner flower cup
            "Y": c("yellow", 3),   # #d4ac38 rich golden petal body
            "Z": c("yellow", 4),   # #ecd060 bright golden-yellow petal
            "W": c("cream", 6),    # #faf3dc glowing radiant stamen core!
        },
    )
    # Extra luminous lemon-gold tips (`yellow[5]` #f8eca0) so the Korok flower visibly glows!
    for gx, gy in [(7, 2), (2, 4), (3, 5), (13, 4), (12, 5), (5, 8), (10, 8), (7, 4), (8, 5)]:
        cv.put(gx, gy, c("yellow", 5))
    cv.put(7, 5, c("cream", 6))
    cv.put(8, 5, c("cream", 6))

    return cv.im


# ===========================================================================
# 4 & 5. wood-chest-closed.png & wood-chest-open.png (16x16 Multi-State)
# ===========================================================================
def build_wood_chest_closed(R: Ramps) -> Image.Image:
    """16x16 Rustic iron-banded oak wooden treasure chest (closed), pixel-aligned with sheikah-chest."""
    cv = PixCanvas(16, 16, R)
    c = cv.c

    c_shd = c("kuro", 0)      # #14121f grounded contact shadow
    w_out = c("wood", 0)      # #1e1420 deep oak contour
    w_seam = c("wood", 1)     # #33202a oak plank seam / lid overhang shadow
    w_drk = c("wood", 2)      # #4a2e2c shaded lower oak plank
    w_mid = c("wood", 3)      # #633f2e rich mid oak
    w_lit = c("wood", 4)      # #7e5536 sunlit oak plank
    w_top = c("wood", 5)      # #9b6f44 vaulted lid top plane
    w_hi = c("cedar", 5)      # #d2ac78 crisp NW oak lid crown bevel

    # Wrought-iron straps, rivets & padlock escutcheon
    ir_out = c("steel", 0)    # #1c1c2c dark wrought-iron edge
    ir_drk = c("steel", 1)    # #30303f dark forged iron strap
    ir_mid = c("steel", 2)    # #484a58 mid wrought iron
    ir_lit = c("steel", 3)    # #646874 lit iron bevel
    ir_hi = c("steel", 5)     # #a8aeb0 silver rivet / lock glint

    # Ground contact shadow (y=15, x=2..13 — exact match to sheikah-chest-closed!)
    cv.rect(2, 15, 13, 15, c_shd)

    # Outer oak silhouette (vaulted barrel lid y=3..8 + lower box y=9..14, x=1..14)
    cv.rect(2, 3, 13, 3, w_out)
    cv.rect(1, 4, 14, 14, w_out)

    # Vaulted 3/4 Oak Plank Lid (y=4..7, x=2..13)
    cv.rect(3, 4, 12, 4, w_top)
    cv.rect(4, 4, 9, 4, w_hi)       # warm sunlit top-left oak crown
    cv.rect(2, 5, 13, 5, w_lit)
    cv.rect(2, 6, 13, 6, w_seam)    # crisp horizontal barrel-stave plank seam!
    cv.rect(2, 7, 13, 7, w_mid)

    # Forged Wrought-Iron Lid Straps (x=3 and x=12) + Rivets
    for sx, is_left in ((3, True), (12, False)):
        cv.put(sx, 3, ir_out)
        cv.put(sx, 4, ir_lit if is_left else ir_mid)
        cv.put(sx, 5, ir_hi if is_left else ir_lit)  # top rivet glint
        cv.put(sx, 6, ir_mid)
        cv.put(sx, 7, ir_drk)

    # Wrought-iron lid rim band at y=8
    cv.rect(2, 8, 13, 8, ir_mid)
    cv.rect(4, 8, 10, 8, ir_lit)
    cv.put(2, 8, ir_drk)
    cv.put(13, 8, ir_out)

    # Lower Oak Chest Box (y=9..13, x=2..13)
    cv.rect(2, 9, 13, 9, w_seam)    # lid overhang shadow
    cv.rect(2, 10, 13, 10, w_lit)   # upper front oak plank
    cv.rect(2, 11, 13, 11, w_seam)  # front plank joint line
    cv.rect(2, 12, 13, 12, w_mid)   # lower front oak plank
    cv.rect(2, 13, 13, 13, w_drk)   # bottom oak shadow

    # Wrought-iron vertical straps & corner brackets on lower box (x=2..3 and x=12..13)
    for y in range(9, 14):
        cv.put(2, y, ir_mid if y >= 10 else ir_drk)
        cv.put(3, y, ir_lit if y in (10, 12) else ir_drk)
        cv.put(12, y, ir_mid if y in (10, 12) else ir_drk)
        cv.put(13, y, ir_out)
    # Crisp iron rivets on lower straps
    cv.put(3, 11, ir_hi)
    cv.put(12, 11, ir_lit)
    # Sturdy iron-shod corner feet (y=14)
    cv.put(2, 14, ir_drk)
    cv.put(3, 14, ir_mid)
    cv.put(12, 14, ir_drk)
    cv.put(13, 14, ir_out)

    # Rustic Forged Iron Hasped Padlock Escutcheon (x=6..9, y=7..11)
    cv.put(7, 7, ir_hi)
    cv.put(8, 7, ir_lit)
    cv.rect(6, 8, 9, 11, ir_drk)
    cv.rect(6, 8, 9, 8, ir_lit)
    cv.put(6, 9, ir_hi)
    cv.put(9, 9, ir_mid)
    # Dark keyhole slot in center of iron lock plate
    cv.put(7, 9, c_shd)
    cv.put(8, 9, ir_mid)
    cv.put(7, 10, c_shd)
    cv.put(8, 10, ir_drk)

    return cv.im


def build_wood_chest_open(R: Ramps) -> Image.Image:
    """16x16 Hinged-open rustic iron-banded oak chest revealing warm golden treasure glint."""
    cv = PixCanvas(16, 16, R)
    c = cv.c

    c_shd = c("kuro", 0)
    w_out = c("wood", 0)
    w_in0 = c("darkwood", 0)  # #140c14 deep interior oak shadow
    w_in1 = c("darkwood", 2)  # #331e22 concave dark oak lid underside
    w_seam = c("wood", 1)
    w_drk = c("wood", 2)
    w_mid = c("wood", 3)
    w_lit = c("wood", 4)
    w_top = c("wood", 5)

    ir_out = c("steel", 0)
    ir_drk = c("steel", 1)
    ir_mid = c("steel", 2)
    ir_lit = c("steel", 3)
    ir_hi = c("steel", 5)

    # Warm golden treasure & green/red rupee sparkle inside open oak chest!
    gl0 = c("orange", 2)      # #a85420 deep amber glow
    gl1 = c("orange", 3)      # #d07a2c warm gold-amber
    gl2 = c("yellow", 4)      # #ecd060 bright gold coins
    gl3 = c("cream", 6)       # #faf3dc brilliant treasure sparkle
    gem_g = c("green", 4)     # #68bc74 emerald rupee glint

    # Ground contact shadow (exact pixel-aligned footprint y=15, x=2..13!)
    cv.rect(2, 15, 13, 15, c_shd)

    # Thrown-back open hinged oak lid (y=1..5) + lower box (y=6..14), x=1..14
    cv.rect(2, 1, 13, 1, w_out)
    cv.rect(1, 2, 14, 14, w_out)

    # Raised lid exterior oak top edge (y=2) & upturned wrought-iron front rim (y=3)
    cv.rect(2, 2, 13, 2, w_top)
    cv.put(3, 2, ir_hi)
    cv.put(12, 2, ir_lit)
    cv.rect(2, 3, 13, 3, ir_mid)
    cv.rect(4, 3, 10, 3, ir_lit)
    # Upturned unlatched iron hasp tab hanging from open lid center (x=7..8, y=3..4)
    cv.put(7, 3, ir_hi)
    cv.put(8, 3, ir_lit)

    # Concave dark-oak underside of thrown-back lid (y=4..5)
    cv.rect(2, 4, 13, 5, w_in1)
    cv.rect(4, 5, 11, 5, w_in0)
    cv.put(3, 4, ir_drk)
    cv.put(12, 4, ir_drk)
    cv.put(7, 4, ir_mid)
    cv.put(8, 4, ir_drk)

    # Open Chest Cavity brimming with warm golden treasure & emerald rupee glint (y=6..8, x=2..13)
    cv.rect(2, 6, 13, 8, w_in0)
    cv.rect(3, 6, 12, 8, gl0)
    cv.rect(4, 6, 11, 8, gl1)
    cv.rect(5, 7, 10, 8, gl2)
    cv.put(6, 7, gl3)
    cv.put(7, 7, gl3)
    cv.put(9, 7, gem_g)       # crisp emerald rupee peek!
    cv.put(10, 8, gl3)
    for y in (6, 7, 8):
        cv.put(2, y, ir_mid)
        cv.put(13, y, ir_drk)

    # Iron-rimmed front lip of lower oak chest box at y=9
    cv.rect(2, 9, 13, 9, ir_mid)
    cv.rect(4, 9, 11, 9, ir_lit)

    # Lower Oak Chest Body (exact pixel alignment with wood-chest-closed: y=10..14, x=2..13)
    cv.rect(2, 10, 13, 10, w_lit)
    cv.rect(2, 11, 13, 11, w_seam)
    cv.rect(2, 12, 13, 12, w_mid)
    cv.rect(2, 13, 13, 13, w_drk)

    for y in range(10, 14):
        cv.put(2, y, ir_mid)
        cv.put(3, y, ir_lit if y in (10, 12) else ir_drk)
        cv.put(12, y, ir_mid if y in (10, 12) else ir_drk)
        cv.put(13, y, ir_out)
    cv.put(3, 11, ir_hi)
    cv.put(12, 11, ir_lit)
    cv.put(2, 14, ir_drk)
    cv.put(3, 14, ir_mid)
    cv.put(12, 14, ir_drk)
    cv.put(13, 14, ir_out)

    # Lower half of iron keyhole plate on front box (x=6..9, y=10..11)
    cv.rect(6, 10, 9, 11, ir_drk)
    cv.put(6, 10, ir_lit)
    cv.put(7, 10, c_shd)
    cv.put(7, 11, c_shd)
    cv.put(8, 10, ir_mid)

    return cv.im


# ===========================================================================
# 6 & 7. iron-chest-closed.png & iron-chest-open.png (16x16 Multi-State)
# ===========================================================================
def build_iron_chest_closed(R: Ramps) -> Image.Image:
    """16x16 Heavy riveted dark-steel Magnesis metal treasure chest (closed)."""
    cv = PixCanvas(16, 16, R)
    c = cv.c

    # Matched directly to iron-magnesis-crate.png's heavy dark-steel & specular rivet ramp!
    c_out = c("kuro", 0)      # #14121f deep gunmetal contour & contact shadow
    st0 = c("steel", 0)       # #1c1c2c deep iron recess shadow
    kr2 = c("kuro", 2)        # #2f2e42 recessed dark gunmetal armor plate
    st1 = c("steel", 1)       # #30303f dark steel shadow
    st2 = c("steel", 2)       # #484a58 mid dark steel frame
    st3 = c("steel", 3)       # #646874 brushed steel girder
    st4 = c("steel", 4)       # #848a92 lit steel chamfer
    st5 = c("steel", 5)       # #a8aeb0 bright metallic knuckle ridge
    st6 = c("steel", 6)       # #cdd2d0 pinpoint steel rivet specular

    hub_amb = c("straw", 3)   # #aa9c5c subtle industrial brass-steel lock core

    # Ground contact shadow (y=15, x=2..13)
    cv.rect(2, 15, 13, 15, c_out)

    # Heavy armored steel silhouette (chamfered industrial box y=3..14, x=1..14)
    cv.rect(2, 3, 13, 3, c_out)
    cv.rect(1, 4, 14, 14, c_out)

    # Protruding side Magnesis bolster grip lugs on left/right cheeks (x=1 and x=14)
    for gy in (6, 10, 12):
        cv.put(1, gy, st2)
        cv.put(14, gy, st0)

    # Heavy Chamfered 3/4 Armored Steel Lid (y=4..8, x=2..13)
    # Outer brushed-steel lid frame + recessed dark gunmetal top plate with X-rib
    cv.rect(2, 4, 13, 4, st4)
    cv.rect(3, 4, 9, 4, st5)          # sharp NW metallic brow catchlight
    cv.rect(2, 5, 13, 6, st2)
    cv.rect(4, 5, 11, 6, kr2)         # recessed dark gunmetal top armor panel
    # Diagonal Magnesis reinforcement ribs across top panel
    cv.put(5, 5, st3)
    cv.put(6, 6, st3)
    cv.put(10, 5, st3)
    cv.put(9, 6, st2)
    # Top corner rivets
    cv.put(3, 5, st6)
    cv.put(12, 5, st4)

    # Front horizontal metallic knuckle bevel ridge of armored lid (y=7..8)
    cv.rect(2, 7, 13, 7, st5)
    cv.rect(3, 7, 9, 7, st6)          # signature Magnesis bright steel specular ridge!
    cv.rect(2, 8, 13, 8, st3)
    cv.put(2, 8, st2)
    cv.put(13, 8, st1)

    # Lower Heavy Riveted Steel Body (y=9..13, x=2..13)
    cv.rect(2, 9, 13, 9, st0)         # crisp under-lid overhang shadow
    cv.rect(2, 10, 3, 13, st3)        # thick left steel corner pillar
    cv.rect(2, 10, 2, 13, st4)        # left vertical catchlight
    cv.rect(12, 10, 13, 13, st2)      # thick right steel corner pillar
    cv.rect(13, 10, 13, 13, st1)
    cv.rect(4, 10, 11, 12, kr2)       # recessed dark gunmetal front armor plate
    cv.rect(4, 13, 11, 13, st2)       # heavy bottom steel rail

    # Mini diagonal steel brace & corner rivets on lower body
    cv.put(4, 10, st3)
    cv.put(5, 11, st3)
    cv.put(11, 10, st2)
    cv.put(10, 11, st2)
    cv.put(3, 10, st6)                # lower-left rivet glint
    cv.put(12, 10, st4)               # lower-right rivet glint
    cv.put(3, 13, st5)
    cv.put(12, 13, st3)

    # Heavy bolted steel skid feet (y=14)
    cv.rect(2, 14, 4, 14, st2)
    cv.put(2, 14, st3)
    cv.rect(11, 14, 13, 14, st1)
    cv.put(13, 14, st0)

    # Central Heavy Forged Magnesis Lock Clasp (x=6..9, y=8..12)
    cv.rect(6, 8, 9, 12, st1)
    cv.rect(6, 8, 9, 8, st5)
    cv.rect(6, 9, 9, 11, st3)
    cv.rect(7, 9, 8, 10, st0)
    cv.put(7, 9, hub_amb)             # metallic Magnesis bolt core
    cv.put(8, 10, st4)

    return cv.im


def build_iron_chest_open(R: Ramps) -> Image.Image:
    """16x16 Hinged-open heavy riveted dark-steel Magnesis chest with metallic/treasure gleam."""
    cv = PixCanvas(16, 16, R)
    c = cv.c

    c_out = c("kuro", 0)
    st0 = c("steel", 0)
    kr1 = c("kuro", 1)
    kr2 = c("kuro", 2)
    st1 = c("steel", 1)
    st2 = c("steel", 2)
    st3 = c("steel", 3)
    st4 = c("steel", 4)
    st5 = c("steel", 5)
    st6 = c("steel", 6)
    hub_amb = c("straw", 3)

    # Radiant golden & ice-diamond treasure gleam inside heavy steel vault!
    gl0 = c("orange", 2)
    gl1 = c("orange", 3)
    gl2 = c("yellow", 4)
    gl3 = c("cream", 6)
    dia = c("glass", 6)       # #c4e0e4 crisp diamond/sapphire sparkle inside iron chest

    # Ground contact shadow (pixel-aligned y=15, x=2..13)
    cv.rect(2, 15, 13, 15, c_out)

    # Open armored silhouette (y=1..14, x=1..14)
    cv.rect(2, 1, 13, 1, c_out)
    cv.rect(1, 2, 14, 14, c_out)
    for gy in (10, 12):
        cv.put(1, gy, st2)
        cv.put(14, gy, st0)

    # Swung-up heavy steel lid top & upturned specular knuckle lip (y=2..3)
    cv.rect(2, 2, 13, 2, st3)
    cv.put(3, 2, st6)
    cv.put(12, 2, st4)
    cv.rect(2, 3, 13, 3, st5)
    cv.rect(3, 3, 9, 3, st6)
    cv.put(7, 3, st6)
    cv.put(8, 3, st4)

    # Ribbed dark gunmetal underside of open armored lid (y=4..5)
    cv.rect(2, 4, 13, 5, kr1)
    cv.rect(4, 4, 11, 5, st0)
    cv.put(3, 4, st3)
    cv.put(12, 4, st2)
    cv.put(6, 4, st2)
    cv.put(9, 4, st2)

    # Open Armored Vault Cavity & Glowing Treasure Glint (y=6..8, x=2..13)
    cv.rect(2, 6, 13, 8, c_out)
    cv.rect(3, 6, 12, 8, gl0)
    cv.rect(4, 6, 11, 8, gl1)
    cv.rect(5, 7, 10, 8, gl2)
    cv.put(6, 7, gl3)
    cv.put(7, 7, gl3)
    cv.put(9, 7, dia)         # bright diamond/ancient core glint
    cv.put(10, 7, gl3)
    for y in (6, 7, 8):
        cv.put(2, y, st4)
        cv.put(13, y, st2)

    # Brushed-steel front lip of lower vault box at y=9
    cv.rect(2, 9, 13, 9, st4)
    cv.rect(3, 9, 10, 9, st5)

    # Lower Heavy Riveted Steel Body (exact pixel alignment with iron-chest-closed: y=10..14)
    cv.rect(2, 10, 3, 13, st3)
    cv.rect(2, 10, 2, 13, st4)
    cv.rect(12, 10, 13, 13, st2)
    cv.rect(13, 10, 13, 13, st1)
    cv.rect(4, 10, 11, 12, kr2)
    cv.rect(4, 13, 11, 13, st2)

    cv.put(4, 10, st3)
    cv.put(5, 11, st3)
    cv.put(11, 10, st2)
    cv.put(10, 11, st2)
    cv.put(3, 10, st6)
    cv.put(12, 10, st4)
    cv.put(3, 13, st5)
    cv.put(12, 13, st3)

    cv.rect(2, 14, 4, 14, st2)
    cv.put(2, 14, st3)
    cv.rect(11, 14, 13, 14, st1)
    cv.put(13, 14, st0)

    # Unlatched lower Magnesis lock housing (x=6..9, y=10..12)
    cv.rect(6, 10, 9, 12, st1)
    cv.rect(6, 10, 9, 11, st3)
    cv.put(7, 10, hub_amb)
    cv.put(8, 10, st0)

    return cv.im


# ===========================================================================
# 8. sheikah-orb.png (16x16, 1x1)
# ===========================================================================
def build_sheikah_orb(R: Ramps) -> Image.Image:
    """16x16 Carved dark-stone Ancient Sheikah Orb glowing with concentric cyan & amber rune lines."""
    cv = PixCanvas(16, 16, R)
    c = cv.c

    # True round 12x12 spherical dark Sheikah stone orb (x=2..13, y=2..13) + contact shadow (y=13..14)
    # Concentric 3/4 tilted ancient rune channels separated by crisp dark carved slate bands:
    #   - Outer concentric amber-orange rune meridian & lower arc
    #   - Inner concentric cyan rune ring surrounding a dark stone island & radiant cyan core!
    rows = [
        ".....######.....",  # y=2  top spherical crown contour
        "...##3432aa##...",  # y=3  NW polished dark-stone sheen (4,3) + amber outer meridian
        "..#342cCCc2A1#..",  # y=4  concentric cyan rune ring (c,C) + dark slate separation
        ".#34cC1WW1CoA0#.",  # y=5  dark slate separator (1) framing brilliant cyan core (W)!
        ".#32C1WWWW12A0#.",  # y=6  concentric cyan core
        ".#2cC11CC11oA0#.",  # y=7  lower half of concentric cyan ring
        ".#21cc2222oAY0#.",  # y=8  carved dark-slate band separating cyan ring & amber equator
        ".#1aoAAYYYYAo0#.",  # y=9  glowing concentric amber-orange ancient rune band!
        ".#101ooAAoo100#.",  # y=10 lower dark-obsidian hemisphere
        "..#1001cc1000#..",  # y=11 lower cyan rune tick
        "...##000000##...",  # y=12 bottom spherical curvature
        "....########....",  # y=13 orb base contour
        "...##########...",  # y=14 grounded 3/4 contact shadow
    ]
    cv.ascii_stamp(
        0,
        2,
        rows,
        {
            ".": CLEAR,
            "#": c("kuro", 0),    # #14121f abyssal Sheikah obsidian contour & shadow
            "0": c("kuro", 1),    # #201e30 deep spherical shadow
            "1": c("kuro", 2),    # #2f2e42 dark carved slate
            "2": c("kawara", 2),  # #3b4263 cool Sheikah blue-slate midtone
            "3": c("steel", 2),   # #484a58 lit polished slate
            "4": c("steel", 4),   # #848a92 NW spherical stone catchlight
            # Concentric Cyan Rune Lines
            "c": c("teal", 2),    # #20706c engraved teal rune groove
            "C": c("teal", 4),    # #6cbca0 bright glowing aqua rune ring
            "W": c("glass", 6),   # #c4e0e4 brilliant ice-cyan rune core!
            # Concentric Amber-Orange Rune Lines
            "a": c("orange", 2),  # #a85420 deep ember rune groove
            "o": c("orange", 3),  # #d07a2c warm glowing orange rune
            "A": c("orange", 4),  # #e8a448 bright Sheikah amber rune line
            "Y": c("yellow", 4),  # #ecd060 hot golden-amber rune highlight
        },
    )
    # 1px carved dark-stone pupil dot inside the cyan core so concentric rings read even sharper!
    cv.put(7, 6, c("kawara", 1))
    cv.put(8, 5, c("teal", 4))

    return cv.im


# ===========================================================================
# 9. sheikah-orb-socket.png (32x32, 2x2)
# ===========================================================================
def build_sheikah_orb_socket(R: Ramps) -> Image.Image:
    """32x32 Circular recessed ancient stone pedestal bowl glowing softly orange around its rim."""
    cv = PixCanvas(32, 32, R)
    c = cv.c

    k0, k1, k2, k3 = c("kuro", 0), c("kuro", 1), c("kuro", 2), c("kuro", 3)
    tm1, tm2, tm3, tm4 = c("tarmac", 1), c("tarmac", 2), c("tarmac", 3), c("tarmac", 4)
    kw1, kw2, kw3 = c("kawara", 1), c("kawara", 2), c("kawara", 3)
    st2, st3, st4 = c("steel", 2), c("steel", 3), c("steel", 4)
    br0, br1, br2, br3 = c("straw", 0), c("straw", 1), c("straw", 2), c("straw", 3)

    # Softly glowing Sheikah unactivated orange rune rim ramp
    or0 = c("red", 1)         # #641a30 warm ember stone falloff
    or1 = c("orange", 1)      # #783420 deep burnt-orange groove
    or2 = c("orange", 2)      # #a85420 warm orange rune channel
    or3 = c("orange", 3)      # #d07a2c glowing Sheikah orange rim
    or4 = c("orange", 4)      # #e8a448 bright orange-amber crest
    or5 = c("yellow", 4)      # #ecd060 hot amber cardinal node pip

    cx, cy_top = 15.5, 13.8

    # 1. Ground contact shadow ellipse beneath 3/4 pedestal skirt (y=16..30)
    for y in range(15, 31):
        for x in range(1, 31):
            dx = (x - cx) / 14.2
            dy = (y - 19.2) / 10.6
            d = math.hypot(dx, dy)
            if d <= 1.0:
                cv.put(x, y, k0 if d > 0.88 else k1)

    # 2. 3/4 Vertical Carved Ancient Stone Pedestal Skirt / Fluted Plinth (y=14..28)
    for x in range(2, 30):
        adx = abs(x - cx)
        if adx > 13.3:
            continue
        # Bottom edge of pedestal front apron follows 3/4 ellipse centered at y=18.2
        u = min(1.0, adx / 13.3)
        y_bot = int(round(18.0 + 9.6 * math.sqrt(max(0.0, 1.0 - u * u))))
        y_start = int(round(cy_top + 1.0))
        is_flute = (int(round(abs(x - 15.5))) in (3, 7, 11))
        for y in range(y_start, y_bot + 1):
            if adx >= 12.4 or y == y_bot:
                col = k0
            elif y == y_bot - 1:
                # Antique bronze-stone stepped plinth foot ring
                col = br2 if x < 16 else br0
            elif y == y_bot - 2:
                col = br3 if x < 15 else br1
            elif is_flute:
                # Carved vertical Sheikah flute groove with faint warm ember reflection at top
                if y <= y_start + 3 and int(round(abs(x - 15.5))) == 3:
                    col = or1
                else:
                    col = k1 if x >= 15 else k2
            else:
                # Cylindrical 3/4 lighting from NW across ancient dark slate skirt
                if x < 9:
                    col = st3 if y < y_bot - 4 else tm3
                elif x < 16:
                    col = tm3 if y < y_bot - 4 else tm2
                elif x < 22:
                    col = k3 if y < y_bot - 4 else k2
                else:
                    col = k1
            cv.put(x, y, col)

    # 3. 3/4 Top Elliptical Ancient Pedestal Deck + Glowing Orange Rim + Recessed Concave Bowl!
    # Outer deck ellipse: rx=13.2, ry=10.2 centered at (15.5, 13.8)
    for y in range(2, 26):
        for x in range(2, 30):
            dx = x - cx
            dy = y - cy_top
            # Normalized elliptical radius on 3/4 top plane
            r = math.hypot(dx / 13.2, dy / 10.2)
            if r > 1.0:
                continue

            on_cardinal = (abs(dx) <= 1.1 or abs(dy) <= 0.9)
            on_diag = (abs(abs(dx) * 0.78 - abs(dy)) <= 0.85)

            if r >= 0.92:
                # Outer bevelled dark-stone pedestal rim (lit NW, dark SE)
                if dx + dy < -4.0:
                    col = st3
                elif dx + dy < 3.0:
                    col = tm2
                else:
                    col = k0
            elif r >= 0.76:
                # Carved outer stone ring + bronze ring inlay + 4 cardinal rune channels!
                if on_cardinal and 0.78 <= r <= 0.90:
                    col = or2 if (dx + dy < 2) else or1
                elif 0.83 <= r <= 0.88:
                    col = br3 if (dx + dy < -2) else (br2 if dx + dy < 4 else br1)
                else:
                    col = tm4 if (dx + dy < -4) else (tm3 if dx + dy < 3 else k2)
            elif r >= 0.63:
                # Raised stone lip collar immediately surrounding the glowing orange socket!
                if on_cardinal:
                    col = or4 if (dx + dy <= 0) else or3
                elif on_diag and 0.67 <= r <= 0.73:
                    col = or1
                else:
                    # Warm orange bounce light tinting the raised inner stone lip
                    col = br3 if (dx + dy < -3) else (tm3 if dx + dy < 3 else k2)
            elif r >= 0.49:
                # ICONIC SOFTLY GLOWING ORANGE SOCKET RIM COLLAR!
                if 0.53 <= r <= 0.60:
                    col = or5 if on_cardinal else (or4 if dx + dy <= 2 else or3)
                else:
                    col = or3 if dx + dy <= 0 else or2
            elif r >= 0.42:
                # Warm ember glow falloff down the inner rim wall into the recessed bowl
                col = or1 if (dx + dy < 0) else or2
            else:
                # DEEP CONCAVE RECESSED SOCKET BOWL waiting for the 16x16 Sheikah Orb!
                # Concave lighting is inverted relative to a dome:
                #   NW inner wall (dx < 0, dy < 0) is cast in deep shadow (`k0`, `k1`),
                #   SE inner bowl floor (dx > 0, dy > 0) catches top-left sky & warm orange rim bounce!
                shade = (dx / 5.5) + (dy / 4.2)  # -2 (NW inner shadow) .. +2 (SE lit cup)
                if r <= 0.16:
                    # Unactivated central circular socket drain/contact rune ring at bottom of cup
                    col = or2 if r >= 0.10 else k0
                elif 0.27 <= r <= 0.32 and (on_cardinal or on_diag):
                    # Subtle engraved constellation pips inside concave cup
                    col = or1 if shade < 0 else or2
                elif shade < -0.55:
                    col = k0
                elif shade < 0.05:
                    col = k1
                elif shade < 0.65:
                    col = kw1
                elif shade < 1.15:
                    col = kw2
                else:
                    col = st2
            cv.put(x, y, col)

    # 4. Crisp 4-Cardinal Sculpted Stone Prong Lugs around Socket Rim (N, S, E, W)
    # North prong (x=14..17, y=2..4)
    cv.hline(14, 17, 2, k0)
    cv.hline(14, 17, 3, st4)
    cv.put(15, 4, or4)
    cv.put(16, 4, or4)
    # South front overhang prong (x=14..17, y=23..26)
    cv.hline(14, 17, 23, st3)
    cv.put(15, 23, or4)
    cv.put(16, 23, or4)
    cv.hline(14, 17, 24, tm2)
    cv.hline(14, 17, 25, br2)
    cv.hline(14, 17, 26, k0)
    # West prong (x=2..4, y=12..15)
    cv.vline(2, 12, 15, st3)
    cv.put(3, 13, st4)
    cv.put(4, 13, or4)
    cv.put(4, 14, or3)
    # East prong (x=27..29, y=12..15)
    cv.vline(29, 12, 15, k0)
    cv.put(28, 13, tm2)
    cv.put(27, 13, or3)
    cv.put(27, 14, or2)

    return cv.im


# ===========================================================================
# 10 & 11. pressure-plate-up.png & pressure-plate-down.png (16x16 Multi-State)
# ===========================================================================
def _draw_pressure_plate_bezel(cv: PixCanvas) -> None:
    """Shared 16x16 sunken ancient Sheikah stone floor bezel (x=1..14, y=2..15)."""
    c = cv.c
    k0, k1, k2 = c("kuro", 0), c("kuro", 1), c("kuro", 2)
    tm2, tm3 = c("tarmac", 2), c("tarmac", 3)
    st3 = c("steel", 3)

    # Chamfered octagonal/square floor frame (x=1..14, y=2..15 — 14x14 footprint)
    cv.hline(2, 13, 2, k0)
    cv.hline(2, 13, 15, k0)
    cv.vline(1, 3, 14, k0)
    cv.vline(14, 3, 14, k0)

    # Beveled outer stone collar (x=2..13, y=3..14)
    cv.hline(2, 13, 3, st3)       # sunlit NW stone bezel lip
    cv.vline(2, 3, 13, tm3)
    cv.hline(2, 13, 14, k2)       # front/bottom stone bezel lip
    cv.vline(13, 4, 14, k1)
    # Dark recessed socket trench (x=3..12, y=4..13)
    cv.rect(3, 4, 12, 13, k0)


def build_pressure_plate_up(R: Ramps) -> Image.Image:
    """16x16 Raised ancient carved floor switch with glowing orange rim & 2px 3/4 front riser."""
    cv = PixCanvas(16, 16, R)
    c = cv.c
    _draw_pressure_plate_bezel(cv)

    k0, k1, k2 = c("kuro", 0), c("kuro", 1), c("kuro", 2)
    tm2, tm3, tm4 = c("tarmac", 2), c("tarmac", 3), c("tarmac", 4)
    st3, st4 = c("steel", 3), c("steel", 4)

    or1 = c("orange", 1)  # #783420
    or2 = c("orange", 2)  # #a85420
    or3 = c("orange", 3)  # #d07a2c
    or4 = c("orange", 4)  # #e8a448
    or5 = c("yellow", 4)  # #ecd060

    # Raised central switch block shifts UP +2px:
    #   Top surface occupies x=3..12, y=3..9 (7px tall 3/4 top face, rising 1px proud of north bezel!)
    #   Front 3/4 vertical stone riser occupies x=3..12, y=10..12 (3px tall vertical step!)
    #   Deep recess shadow trench visible at y=13!
    cv.hline(4, 11, 2, k1)  # raised switch top rear edge sitting proud at y=2..3
    cv.rect(3, 3, 12, 9, tm3)

    # Sunlit NW stone chamfer along top of raised block
    cv.hline(3, 11, 3, st4)
    cv.vline(3, 3, 8, st3)
    cv.vline(12, 3, 9, tm2)

    # Glowing Amber-Orange Ancient Rune Rim inset 1px inside raised top face (x=4..11, y=4..8)
    cv.hline(4, 11, 4, or4)
    cv.hline(4, 11, 8, or3)
    cv.vline(4, 4, 8, or4)
    cv.vline(11, 4, 8, or2)
    # Corner stone clips on rune ring for ancient octagonal geometric feel
    for cx_i, cy_i in ((4, 4), (11, 4), (4, 8), (11, 8)):
        cv.put(cx_i, cy_i, or2)

    # Carved inner stone tablet (x=5..10, y=5..7) + central orange Sheikah switch emblem
    cv.rect(5, 5, 10, 7, tm2)
    cv.put(6, 6, or3)
    cv.put(7, 6, or5)
    cv.put(8, 6, or5)
    cv.put(9, 6, or3)
    cv.put(7, 5, or2)
    cv.put(8, 7, or2)

    # 3/4 Vertical Front Stone Riser Face of Raised Switch (x=3..12, y=10..12)
    cv.hline(3, 12, 10, tm4)      # sharp front-top knuckle edge
    cv.hline(3, 12, 11, k2)       # vertical carved riser face
    # Glowing orange vertical indicator ticks on front riser face!
    for tx in (5, 7, 8, 10):
        cv.put(tx, 11, or3 if tx in (7, 8) else or1)
    cv.hline(3, 12, 12, k1)       # riser base above deep shadow trench y=13
    cv.put(12, 10, tm2)
    cv.put(12, 11, k1)

    return cv.im


def build_pressure_plate_down(R: Ramps) -> Image.Image:
    """16x16 Depressed ancient carved floor switch sunk into socket with glowing cyan-blue rim."""
    cv = PixCanvas(16, 16, R)
    c = cv.c
    _draw_pressure_plate_bezel(cv)

    k0, k1, k2 = c("kuro", 0), c("kuro", 1), c("kuro", 2)
    kw1, kw2, kw3 = c("kawara", 1), c("kawara", 2), c("kawara", 3)

    cy1 = c("glass", 2)   # #224868 cool cyan bounce on sunken socket wall
    cy2 = c("teal", 2)    # #20706c deep teal rune channel
    cy3 = c("teal", 3)    # #3c9888 vibrant cyan rune
    cy4 = c("teal", 4)    # #6cbca0 bright glowing aqua rim
    cy5 = c("glass", 6)   # #c4e0e4 brilliant ice-cyan active rune core!

    # Exposed 2px inner north stone socket wall (y=4..5, x=3..12) because plate sank DOWN +2px!
    cv.hline(3, 12, 4, k0)
    cv.hline(3, 12, 5, cy1)       # cool cyan bounce light on inner north socket wall!
    cv.vline(3, 4, 12, k0)        # inner west socket drop shadow

    # Depressed central switch top surface (x=3..12, y=6..12 — flush/sunken, ZERO front riser!)
    cv.rect(3, 6, 12, 12, kw1)
    cv.hline(3, 12, 6, kw2)
    cv.hline(3, 12, 12, kw3)      # flush bottom edge catching light

    # Brilliant Glowing Sheikah Cyan Rim on Depressed Plate (x=4..11, y=7..11)
    cv.hline(4, 11, 7, cy4)
    cv.hline(4, 11, 11, cy4)
    cv.vline(4, 7, 11, cy3)
    cv.vline(11, 7, 11, cy4)
    for cx_i, cy_i in ((4, 7), (11, 7), (4, 11), (11, 11)):
        cv.put(cx_i, cy_i, cy5)   # bright active corner nodes!

    # Carved sunken inner tablet (x=5..10, y=8..10) + illuminated cyan Sheikah rune circuit
    cv.rect(5, 8, 10, 10, k2)
    cv.put(6, 9, cy4)
    cv.put(7, 9, cy5)
    cv.put(8, 9, cy5)
    cv.put(9, 9, cy4)
    cv.put(7, 8, cy3)
    cv.put(8, 8, cy3)
    cv.put(7, 10, cy3)
    cv.put(8, 10, cy3)

    # Subtle cyan glow spilling onto front bezel lip (y=13..14)
    cv.hline(5, 10, 13, cy2)
    cv.hline(6, 9, 14, cy1)

    return cv.im


# ===========================================================================
# 12. melting-ice-block.png (32x32, 2x2)
# ===========================================================================
def build_melting_ice_block(R: Ramps) -> Image.Image:
    """32x32 Translucent faceted glacial ice block (hiding faint treasure glint!) with cold frost base."""
    cv = PixCanvas(32, 32, R)
    c = cv.c

    # Glacial translucent ice & frost palette ramps (zero pure black!)
    g0 = c("glass", 0)      # #0e1630 deep glacial navy contour / base shadow
    g1 = c("glass", 1)      # #162a4a dark abyssal ice refraction
    g2 = c("glass", 2)      # #224868 deep arctic cerulean
    g3 = c("glass", 3)      # #346a86 mid glacial blue
    g4 = c("glass", 4)      # #5490a8 translucent cyan-blue ice body
    g5 = c("glass", 5)      # #86b8c8 bright icy sky blue
    g6 = c("glass", 6)      # #c4e0e4 crisp frost-cyan specular plane

    tl3 = c("tile", 3)      # #546a88 cool slate-ice shadow facet
    tl4 = c("tile", 4)      # #7088a0 muted internal ice refraction
    cw3 = c("coolwhite", 3) # #c4cad6 frost rime shadow
    cw4 = c("coolwhite", 4) # #dde2e8 snow-frost rime
    cw5 = c("coolwhite", 5) # #eef2f2 bright frost edge
    w6 = c("white", 6)      # #fcfaf4 diamond ice ridge glint

    # Diffused internal treasure glint colors (refracted inside translucent ice core!)
    tr_box = c("tile", 2)   # #2c3858 muted dark silhouette of embedded relic/chest
    tr_teal = c("teal", 3)  # #3c9888 cyan-gold caustic aura through ice
    tr_amb0 = c("straw", 2) # #857644 muted antique gold diffused through blue ice
    tr_amb1 = c("straw", 4) # #cabe7c soft warm-amber glow inside ice
    tr_gold = c("yellow", 4)# #ecd060 faint golden treasure core glint!
    tr_spk = c("cream", 6)  # #faf3dc pinpoint internal treasure sparkle!

    # 1. Cold Meltwater Puddle & Frost Rime Base (y=21..30, x=2..29)
    for y in range(21, 31):
        for x in range(1, 31):
            dx = (x - 15.5) / 13.8
            dy = (y - 25.8) / 4.3
            # Organic wavy meltwater boundary
            wobble = 0.08 * math.sin(x * 0.7 + y * 0.5) + 0.05 * math.cos(x * 1.1 - y * 0.9)
            d = math.hypot(dx, dy) + wobble
            if d <= 1.02:
                if d > 0.90:
                    col = g1 if y < 27 else g0
                elif d > 0.76:
                    # Glossy meltwater rim & frost crystals
                    col = g6 if (x + y) % 5 == 0 else (g4 if x < 17 else g3)
                else:
                    col = g2
                cv.put(x, y, col)

    # 2. Faceted 3/4 Prismatic Glacial Ice Block Mass (x=5..26, y=2..27)
    # Asymmetric natural chiseled glacier silhouette:
    #   - Sculpted 3/4 top table + bevelled craggy shoulders (y=2..11)
    #   - Three vertical/tapered front crystal facets:
    #       Left sunlit facet (x=5..11), Broad translucent center facet (x=12..20), Right shaded facet (x=21..26)
    for y in range(2, 28):
        # Tapered glacial crown & anchored icy base width
        if y <= 5:
            x_left = 10 - (y - 2) * 2     # 10, 8, 6, 4 -> clamped
            x_right = 20 + (y - 2) * 2    # 20, 22, 24, 26
        elif y <= 23:
            x_left = 4 + (1 if y > 18 else 0)
            x_right = 27 - (1 if y > 19 else 0)
        else:
            x_left = 5 + (y - 23)
            x_right = 26 - (y - 23)

        x_left = max(4, x_left)
        x_right = min(27, x_right)

        for x in range(x_left, x_right + 1):
            is_border = (x == x_left or x == x_right or y == 2 or y == 27)
            if is_border:
                # Translucent glacial-blue contour on upper crown & NW face, deep arctic navy only at base
                if y <= 10:
                    cv.put(x, y, g3 if x < 19 else g2)
                elif x == x_left and y < 22:
                    cv.put(x, y, g2)
                elif y < 21:
                    cv.put(x, y, g1)
                else:
                    cv.put(x, y, g0)
                continue

            # --- 3/4 TOP GLACIAL TABLE & CHAMFERED CROWN FACETS (y=3..10) ---
            # Front edge of 3/4 top table steps organically across the 3 crystal columns
            y_front_lip = 9 if x < 11 else (11 if x <= 20 else 9)
            if y < y_front_lip:
                if y <= 4:
                    col = cw5 if x < 16 else g6
                elif x < 11:
                    col = cw5 if (x + y) % 4 != 0 else g6
                elif x <= 20:
                    # Broad translucent top table looking down into deep cyan core
                    col = g6 if y <= 6 else (g5 if (x - y) % 5 != 0 else cw4)
                else:
                    col = g5 if y <= 6 else g4
                cv.put(x, y, col)
                continue

            if y == y_front_lip:
                # Brilliant diamond-white 3/4 front crystal ridge between top table & vertical facets!
                col = w6 if x <= 18 else cw5
                cv.put(x, y, col)
                continue

            # --- VERTICAL FRONT & SIDE TRANSLUCENT CRYSTAL FACETS (y > y_front_lip) ---
            if x == 11 or x == 20:
                # Sharp vertical internal crystal facet ridges separating Left / Center / Right planes!
                if x == 11:
                    col = cw5 if y < 20 else g6
                else:
                    col = g5 if y < 19 else g3
                cv.put(x, y, col)
                continue

            if x < 11:
                # Left NW-facing sunlit glacial facet
                diag = (x + y)
                if diag in (21, 22):
                    col = cw5  # diagonal ice sheen band
                elif y < 18:
                    col = g5 if x < 9 else g4
                elif y < 23:
                    col = g4
                else:
                    col = cw3  # frosty rime creeping up from base
            elif x < 20:
                # Broad Center Translucent Facet — reveals internal depth & trapped treasure glint!
                if (x + y) == 28:
                    col = g5   # crisp diagonal refraction plane across center face
                elif y < 15:
                    col = g4
                elif y < 22:
                    col = g3 if x > 15 else tl4
                else:
                    col = g2 if y < 25 else cw3
            else:
                # Right SE-facing deep cold shadow facet
                if (x - y) == 6:
                    col = g4   # subtle secondary internal fracture glint
                elif y < 17:
                    col = g3 if x < 24 else g2
                elif y < 23:
                    col = g2 if x < 25 else g1
                else:
                    col = g1

            cv.put(x, y, col)

    # 3. EMBEDDED FAINT TREASURE GLINT FROZEN DEEP INSIDE THE TRANSLUCENT ICE CORE!
    # Positioned at x=12..19, y=14..20 behind the front refraction streaks so it reads unmistakably
    # as a submerged golden relic/chest veiled behind translucent glacial blue ice!
    treasure_core = [
        "..tcca..",  # y=14 cyan-teal caustic halo
        ".tbbAAt.",  # y=15 diffused antique-brass lid silhouette
        ".tbYGAb.",  # y=16 muted golden core + bright pinpoint treasure sparkle (S at 15,16)
        ".tbbAAt.",  # y=17
        "..xbbx..",  # y=18 submerged dark chest base silhouette
    ]
    cv.ascii_stamp(
        12,
        14,
        treasure_core,
        {
            ".": CLEAR,
            "x": tr_box,
            "t": tl3,
            "c": tr_teal,
            "b": tr_amb0,
            "a": tr_amb1,
            "A": tr_amb1,
            "Y": tr_gold,
            "G": tr_spk,
        },
    )
    # Overlay a 1px translucent ice refraction streak (`g6` / `cw5`) diagonally ACROSS one corner
    # of the embedded treasure so the gold visibly sits *inside* the ice rather than painted on top!
    cv.put(13, 15, g5)
    cv.put(14, 14, g6)
    cv.put(17, 17, g5)

    # 4. Crisp Cold Frost Rime Clusters & Mini Ice Shards hugging the base (y=23..28)
    frost_tufts = [
        # Left frost crystal cluster
        (4, 24, cw5), (5, 24, w6), (5, 25, cw4), (6, 25, cw5), (7, 26, cw4), (4, 25, g5),
        # Front-left snow/rime cushion
        (9, 25, w6), (10, 25, cw5), (11, 26, cw5), (10, 26, cw4), (9, 26, g6), (12, 26, cw3),
        # Front-right frost shard & rime
        (18, 26, cw5), (19, 25, g6), (19, 26, cw4), (20, 26, cw3), (21, 25, g5),
        # Right basal ice spur
        (25, 23, g5), (26, 23, g6), (26, 24, cw3), (25, 24, g4), (27, 25, g3),
        # Meltwater ice droplets
        (3, 26, g6), (28, 26, g5), (15, 28, g6), (16, 28, g4),
    ]
    for fx, fy, col in frost_tufts:
        cv.put(fx, fy, col)

    # Internal white specular sparkles on top crown ridges
    for sx, sy in [(8, 5), (9, 5), (14, 4), (15, 4), (6, 9), (11, 12), (11, 13)]:
        cv.put(sx, sy, w6)

    return cv.im


# ===========================================================================
# 4x VISUAL QA SHEET BUILDER (Grid Cards + Dual-Biome Live Scale Diorama)
# ===========================================================================
def load_rpg_character(charset_path: Path) -> Image.Image:
    sheet = Image.open(charset_path).convert("RGBA")
    # Front-facing 24x32 RPG hero from FantasyPeople1.png
    return sheet.crop((24, 64, 48, 96))


def render_qa_sheet(
    written: list[tuple[str, Path]],
    R: Ramps,
    out_path: Path,
) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scale = 4
    actor = load_rpg_character(CHARSET_PATH)

    # Load all 12 newly crafted assets + 2 reference anchors from same gimmicks directory
    imgs: dict[str, Image.Image] = {name: Image.open(p).convert("RGBA") for name, p in written}
    ref_chest_p = OUT_DIR / "sheikah-chest-closed.png"
    ref_crate_p = OUT_DIR / "iron-magnesis-crate.png"
    ref_chest = Image.open(ref_chest_p).convert("RGBA") if ref_chest_p.is_file() else None
    ref_crate = Image.open(ref_crate_p).convert("RGBA") if ref_crate_p.is_file() else None

    # --- TOP SECTION: 4x Checkerboard Inspection Cards (5 cols x 3 rows = 15 slots) ---
    cards: list[tuple[str, Image.Image]] = [(name, imgs[name]) for name, _ in written]
    if ref_chest is not None:
        cards.append(("REF sheikah-chest", ref_chest))
    if ref_crate is not None:
        cards.append(("REF magnesis-crate", ref_crate))
    cards.append(("REF actor (24x32)", actor))

    cols = 5
    rows_n = (len(cards) + cols - 1) // cols
    cell_w, cell_h = 228, 184
    top_h = 40 + rows_n * cell_h

    # --- BOTTOM SECTION: 4x Dual-Biome Live In-Scene Diorama (18x6 tiles = 288x96 -> 1152x384 at 4x) ---
    # Left 9 tiles (x=0..143): Hyrule Meadow + Frost corner for Korok puzzles, Wood Chests & Melting Ice Block
    # Right 9 tiles (x=144..287): Dark Sheikah Shrine Slate Floor for Iron Chests, Switches & Orb/Socket
    dio_w, dio_h = 288, 104
    dio = Image.new("RGBA", (dio_w, dio_h), R["lawn"][2])
    dpx = dio.load()

    turf_cols = [R["lawn"][2], R["lawn"][3], R["lawn"][3], R["moss"][3], R["lawn"][4]]
    snow_cols = [R["coolwhite"][2], R["coolwhite"][3], R["coolwhite"][3], R["white"][3]]
    shrine_cols = [R["tarmac"][1], R["tarmac"][2], R["tarmac"][2], R["pavement"][1]]

    for y in range(dio_h):
        for x in range(dio_w):
            if x < 144:
                # Frosty highland patch in bottom-left corner (x=92..142, y=52..100) under melting-ice-block
                in_frost = (88 + ((y // 3) % 3) <= x <= 141) and (y >= 48 + ((x // 4) % 3))
                if in_frost:
                    sid = ((x // 3) * 7 + (y // 2) * 13) % len(snow_cols)
                    dpx[x, y] = snow_cols[sid]
                else:
                    cid = ((x // 3) * 11 + (y // 2) * 17 + ((x + y) // 4) * 5) % len(turf_cols)
                    dpx[x, y] = turf_cols[cid]
            else:
                # Low-contrast Sheikah shrine stone tiles (16px subtle joints)
                tid = ((x // 4) * 9 + (y // 4) * 13) % len(shrine_cols)
                col = shrine_cols[tid]
                if x % 16 == 0 or y % 16 == 0:
                    col = R["tarmac"][0]
                elif x == 144:
                    col = R["stone"][1]
                dpx[x, y] = col

    # Place all 12 props + references + two 24x32 RPG actors into the live scene
    placements: list[tuple[Image.Image, int, int]] = [
        # Left Meadow & Highland Zone
        (imgs["korok-offering-statues"], 8, 8),
        (imgs["korok-pinwheel"], 66, 8),
        (actor, 92, 10),
        (imgs["korok-flower-yellow"], 122, 22),
        (imgs["wood-chest-closed"], 14, 64),
        (imgs["wood-chest-open"], 36, 64),
        (imgs["melting-ice-block"], 98, 56),
        # Right Sheikah Shrine Zone
        (imgs["sheikah-orb-socket"], 154, 12),
        (imgs["sheikah-orb"], 192, 20),
        (actor, 216, 12),
        (imgs["pressure-plate-up"], 156, 64),
        (imgs["pressure-plate-down"], 178, 64),
        (imgs["iron-chest-closed"], 206, 64),
        (imgs["iron-chest-open"], 226, 64),
    ]
    if ref_chest is not None:
        placements.append((ref_chest, 252, 64))
    if ref_crate is not None:
        placements.append((ref_crate, 248, 16))

    for im, px_x, px_y in placements:
        dio.alpha_composite(im, (px_x, px_y))

    dio_4x = dio.resize((dio_w * scale, dio_h * scale), Image.Resampling.NEAREST)

    sheet_w = max(cols * cell_w + 16, dio_4x.width + 24)
    sheet_h = top_h + dio_4x.height + 52
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 28, 36, 255))
    draw = ImageDraw.Draw(sheet)

    draw.text(
        (12, 10),
        "Wild-Frontier R2 Batch 2 (4x QA) -- 12 BoTW Korok, Multi-State Chests, Shrine Orb/Switch & Melting Ice Props",
        fill=(238, 242, 250, 255),
    )

    for idx, (label, im) in enumerate(cards):
        col_i, row_i = idx % cols, idx // cols
        x0 = 8 + col_i * cell_w
        y0 = 36 + row_i * cell_h
        bx0, by0, bx1, by1 = x0 + 6, y0 + 22, x0 + cell_w - 6, y0 + cell_h - 8
        draw.rectangle([bx0, by0, bx1, by1], fill=(56, 62, 74, 255), outline=(88, 96, 114, 255))
        for cy_i in range(by0 + 2, by1 - 1, 16):
            for cx_i in range(bx0 + 2, bx1 - 1, 16):
                if ((cx_i // 16) + (cy_i // 16)) % 2 == 0:
                    draw.rectangle(
                        [cx_i, cy_i, min(bx1 - 2, cx_i + 15), min(by1 - 2, cy_i + 15)],
                        fill=(64, 70, 84, 255),
                    )
        draw.text((x0 + 8, y0 + 5), f"{label} ({im.width}x{im.height})", fill=(224, 232, 246, 255))
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        cx_p = bx0 + ((bx1 - bx0) - up.width) // 2
        cy_p = by0 + ((by1 - by0) - up.height) // 2
        sheet.alpha_composite(up, (cx_p, cy_p))

    dy0 = top_h + 8
    draw.text(
        (12, dy0),
        "4x Dual-Biome In-Scene Scale & Multi-State QA (Meadow/Frost vs Sheikah Shrine + 24x32 RPG Character & Refs):",
        fill=(182, 218, 240, 255),
    )
    sheet.paste(dio_4x, (12, dy0 + 20))
    draw.rectangle(
        [11, dy0 + 19, 12 + dio_4x.width, dy0 + 20 + dio_4x.height],
        outline=(88, 96, 114, 255),
    )

    sheet.save(out_path)
    return out_path


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    R = load_ramps(PALETTE_PATH)
    allowed = load_palette(PALETTE_PATH)

    specs: list[tuple[str, tuple[int, int], callable]] = [
        ("korok-pinwheel", (16, 32), build_korok_pinwheel),
        ("korok-offering-statues", (48, 32), build_korok_offering_statues),
        ("korok-flower-yellow", (16, 16), build_korok_flower_yellow),
        ("wood-chest-closed", (16, 16), build_wood_chest_closed),
        ("wood-chest-open", (16, 16), build_wood_chest_open),
        ("iron-chest-closed", (16, 16), build_iron_chest_closed),
        ("iron-chest-open", (16, 16), build_iron_chest_open),
        ("sheikah-orb", (16, 16), build_sheikah_orb),
        ("sheikah-orb-socket", (32, 32), build_sheikah_orb_socket),
        ("pressure-plate-up", (16, 16), build_pressure_plate_up),
        ("pressure-plate-down", (16, 16), build_pressure_plate_down),
        ("melting-ice-block", (32, 32), build_melting_ice_block),
    ]

    written: list[tuple[str, Path]] = []
    for name, expected_sz, builder in specs:
        im = builder(R)
        out_p = OUT_DIR / f"{name}.png"
        im.save(out_p)
        rep = verify_sprite(out_p, allowed, forbid_pure_black=True)
        if not rep.ok:
            raise AssertionError(f"{name}.png failed verify_sprite: {rep.errors}")
        if (rep.width, rep.height) != expected_sz:
            raise AssertionError(f"{name}.png size {(rep.width, rep.height)} != {expected_sz}")
        if rep.opaque_pixels >= rep.width * rep.height:
            raise AssertionError(f"{name}.png must have transparent RGBA background")
        written.append((name, out_p))
        print(
            f"PASS | {out_p.name:28s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:4d} | cols={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} #000={rep.pure_black_pixels}"
        )

    qa_p = render_qa_sheet(written, R, QA_SHEET_PATH)
    print(f"QA_SHEET | {qa_p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
