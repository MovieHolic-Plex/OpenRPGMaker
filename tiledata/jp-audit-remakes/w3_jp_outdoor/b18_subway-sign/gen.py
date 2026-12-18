#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w3_jp_outdoor/b18_subway-sign.

Generates 6 Gold-standard 3/4 top-down RPG subway signage & structural wall tiles for `jp_city`:
  1. jp-ogv2-subway-sign-exit-up.png      (48x32, 3x2) - Suspended illuminated EXIT UP (↑ 出口) sign
  2. jp-ogv2-subway-sign-line.png         (48x32, 3x2) - Suspended illuminated Metro line-transfer sign
  3. jp-ogv2-subway-sign-line-down.png    (48x32, 3x2) - Suspended illuminated PLATFORM DOWN (↓ のりば) sign
  4. jp-ogv2-subway-station-sign-hang.png (96x32, 6x2) - Wide platform hanging station-name sign (さくら町)
  5. jp-ogv2-subway-wall-e.png            (16x16, 1x1) - Subway structural wall East edge cap (seamless Y)
  6. jp-ogv2-subway-wall-s.png            (16x16, 1x1) - Subway structural wall South edge cap (seamless X)

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: tuple[int, int, int, int],
        sub: tuple[int, int, int, int] | None = None,
    ) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    self.set(x0 + dx, y0 + dy, fg)
                elif ch == "+" and sub is not None:
                    self.set(x0 + dx, y0 + dy, sub)

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# Shared 3/4 Overhead Steel Light-Box Housing Helper (48x32 & 96x32)
# =============================================================================
def draw_hanging_housing_48(c: Canvas) -> None:
    """Draw 3/4 top-down suspended steel light-box housing for 48x32 signs.

    Geometry:
      - y=0..6 : Twin ceiling flange mounts & cylindrical steel hanger rods (around x=8..9, 38..39)
      - y=6..10: 5px-deep 3/4 top brushed dark-steel housing plane (x=2..45)
      - y=11..26: Inner backlit fascia opening (x=3..43) framed by slim steel stiles
      - x=45, y=7..27: 3/4 right-side steel depth face
      - y=27..29: Brushed steel lower bezel rail + recessed underside shadow lip
    """
    steel, kuro, ib = R["steel"], R["kuro"], R["ibushi"]

    # Twin ceiling mounting flanges & vertical suspension rods (aligned to x=8..9 and x=38..39)
    for rx in (8, 38):
        # Ceiling anchor flange plate (y=0..1)
        c.hline(rx - 2, rx + 3, 0, kuro[2])
        c.set(rx - 1, 0, steel[5])
        c.set(rx, 0, steel[6])
        c.set(rx + 1, 0, steel[4])
        c.hline(rx - 1, rx + 2, 1, steel[3])
        c.set(rx - 1, 1, steel[5])
        c.set(rx + 2, 1, kuro[1])
        # Cylindrical hanger rod (y=2..5) + dark outline on right
        for y in range(2, 6):
            c.set(rx - 1, y, kuro[2])
            c.set(rx, y, steel[6] if y < 4 else steel[5])
            c.set(rx + 1, y, steel[3])
            c.set(rx + 2, y, kuro[0])

    # 3/4 Top Housing Plane (y=6..10, x=2..44) + right bevel x=45
    c.hline(3, 43, 6, kuro[1])  # back top edge
    c.set(2, 7, kuro[2])
    for y in range(7, 10):
        for x in range(3, 45):
            # Top-left brushed steel sheen across housing roof
            if y == 7:
                col = steel[4] if x < 24 else steel[3]
            elif y == 8:
                col = steel[4] if x < 16 else (steel[3] if x < 34 else ib[3])
            else:
                col = steel[3] if x < 22 else kuro[4]
            # Subtle inspection panel seam lines at x=16, 31
            if x in (16, 31):
                col = kuro[2]
            c.set(x, y, col)
        c.set(2, y, steel[2] if y < 9 else steel[3])
        c.set(45, y, kuro[1])

    # Bolted U-clevis mounting saddles on top plane (around x=7..11, 37..41 at y=6..8)
    for rx in (8, 38):
        c.hline(rx - 1, rx + 2, 6, steel[4])
        c.set(rx - 1, 7, steel[6])
        c.set(rx, 7, steel[5])
        c.set(rx + 1, 7, steel[2])
        c.set(rx + 2, 7, kuro[1])
        c.hline(rx - 1, rx + 2, 8, kuro[2])

    # Central low-profile power junction cap on top plane (x=22..25, y=7..8)
    c.hline(22, 25, 7, steel[5])
    c.hline(22, 25, 8, kuro[3])
    c.set(26, 8, kuro[1])

    # Crisp sunlit front-top aluminum bezel rim (y=10, x=2..44)
    for x in range(2, 45):
        if x in (2, 44):
            c.set(x, 10, steel[3])
        elif x < 20:
            c.set(x, 10, steel[6])
        elif x < 35:
            c.set(x, 10, steel[5])
        else:
            c.set(x, 10, steel[4])
    c.set(45, 10, kuro[1])

    # Left & Right vertical steel frame stiles + 3/4 right casing wall (y=11..27)
    for y in range(11, 28):
        c.set(1, y, kuro[1] if y < 20 else kuro[0])  # outer-left crisp dark steel edge
        c.set(2, y, steel[4] if y < 18 else steel[3])  # sunlit left bezel stile
        c.set(44, y, steel[2] if y < 19 else kuro[3])  # front-right bezel stile
        c.set(45, y, kuro[2] if y < 16 else kuro[1])   # 3/4 right casing side plane
        c.set(46, y, kuro[0])                          # outer-right material outline

    # Bottom aluminum tray rail & underside recessed shadow lip (y=27..29)
    for x in range(2, 45):
        c.set(x, 27, steel[3] if x < 24 else steel[2])
        c.set(x, 28, kuro[1] if x < 20 else kuro[0])
    # Subtle lower latch clips at x=8..10 and x=37..39 (y=29)
    for lx in (8, 23, 38):
        c.set(lx, 29, kuro[1])
        c.set(lx + 1, 29, kuro[0])


# Shared Hiragana `のりば` bitmaps (8px tall, crisp Japanese transit gothic)
GLYPH_NO = [
    "..###.",
    ".#.#.#",
    "#..#.#",
    "#..#.#",
    "#.#..#",
    ".##..#",
    "....#.",
    "...#..",
]

GLYPH_RI = [
    "#...#",
    "#...#",
    "#...#",
    "#...#",
    ".#..#",
    "....#",
    "...#.",
    "..##.",
]

GLYPH_BA = [
    ".....#.#",
    "#...#..#",
    "#..####.",
    "#....#..",
    "#....#..",
    "#..###..",
    "#.#..##.",
    "..###...",
]


# =============================================================================
# 1. jp-ogv2-subway-sign-exit-up.png (48x32, 3x2) - Illuminated EXIT UP (↑ 出口)
# =============================================================================
def gen_sign_exit_up() -> Path:
    c = Canvas(48, 32)
    draw_hanging_housing_48(c)

    yel, org, cream, kuro, ink = R["yellow"], R["orange"], R["cream"], R["kuro"], R["ink"]

    # Backlit Warm Yellow-Gold Acrylic Fascia (x=3..43, y=11..26)
    for y in range(11, 27):
        for x in range(3, 44):
            if y == 11:
                # 1px recessed top shadow beneath front steel bezel overhang
                col = yel[3] if x < 28 else org[3]
            elif y == 26:
                # Warm lower acrylic edge glow
                col = yel[3] if x < 24 else org[4]
            elif x == 3:
                col = yel[5]
            elif x == 43:
                col = yel[3]
            else:
                # Smooth backlit gradient: hot pale gold center-left -> rich warm gold right
                d = (x - 14) * 0.4 + (y - 16) * 0.7
                if d < 2.5:
                    col = yel[5] if ((x + y) % 5 != 0) else cream[6]
                elif d < 9.5:
                    col = yel[4]
                else:
                    col = org[5] if ((x + y) % 2 == 0) else yel[4]
            c.set(x, y, col)

    # Subtle vertical graphic divider rule at x=19 (separating pictogram from 出口 kanji)
    for y in range(13, 25):
        c.set(19, y, yel[2] if y % 2 == 0 else yel[3])

    # Left: Bold Upward Arrow (↑) at x=4..10, y=13..24
    arrow_up = [
        "...#...",
        "..###..",
        ".#####.",
        "#######",
        "##.#.##",
        "...#...",
        "...#...",
        "...#...",
        "...#...",
        "...#...",
        "...#...",
    ]
    # Bright halo behind dark glyph for authentic backlit contrast
    c.bitmap(4, 13, arrow_up, kuro[0])
    for y in range(17, 24):
        c.set(8, y, ink[0])  # 2px bold shaft (x=7..8)

    # Ascending 3-Step Staircase Pictogram beside arrow (x=11..17, y=16..24)
    stairs_up = [
        ".....##",
        "....###",
        "...###.",
        "..####.",
        ".####..",
        "####...",
        "###....",
    ]
    c.bitmap(11, 17, stairs_up, kuro[0])
    # Crisp stair step tread highlights along top of steps
    c.hline(16, 17, 16, yel[5])
    c.hline(14, 15, 18, yel[5])
    c.hline(12, 13, 20, yel[5])

    # Right: Bold Japanese Gothic Kanji `出口` (x=21..41, y=13..24)
    kanji_de = [
        "....##....",
        ".#..##..#.",
        ".#..##..#.",
        ".#..##..#.",
        ".########.",
        "....##....",
        "#...##...#",
        "#...##...#",
        "#...##...#",
        "##########",
        "#........#",
    ]
    kanji_guchi = [
        "#########",
        "##.....##",
        "##.....##",
        "##.....##",
        "##.....##",
        "##.....##",
        "##.....##",
        "#########",
        "##.....##",
    ]
    c.bitmap(21, 13, kanji_de, kuro[0])
    c.bitmap(33, 14, kanji_guchi, kuro[0])
    # Crisp bright backlit counter inside `口`
    c.rect(35, 16, 39, 20, yel[5])

    # Micro `EXIT` sub-caption dots along y=25 under kanji
    for mx in (23, 24, 27, 29, 32, 35, 36, 37):
        c.set(mx, 25, yel[1])

    return c.save("jp-ogv2-subway-sign-exit-up.png")


# =============================================================================
# 2. jp-ogv2-subway-sign-line.png (48x32, 3x2) - Metro Line Transfer Sign
# =============================================================================
def gen_sign_line() -> Path:
    c = Canvas(48, 32)
    draw_hanging_housing_48(c)

    wh, cw = R["white"], R["coolwhite"]
    blue, grn, navy, kuro = R["blue"], R["green"], R["navy"], R["kuro"]

    # Backlit Cool/Pure White Acrylic Fascia (x=3..43, y=11..26)
    for y in range(11, 27):
        for x in range(3, 44):
            if y == 11:
                col = cw[3] if x < 28 else cw[2]
            elif x == 3:
                col = wh[6]
            elif x == 43:
                col = cw[4]
            elif y < 19 and x < 32:
                col = wh[6] if ((x + y) % 6 != 0) else wh[5]
            else:
                col = cw[5] if x < 34 else cw[4]
            c.set(x, y, col)

    # Horizontal Tokyo Metro Line-Transfer Route Bar (y=23..26, x=3..43)
    c.hline(3, 43, 22, cw[3])  # subtle crisp divider rule above route bar
    for x in range(3, 44):
        if x < 24:
            # Sky/Metro Blue route segment
            c.set(x, 23, blue[4] if x < 16 else blue[3])
            c.set(x, 24, blue[3])
            c.set(x, 25, blue[2])
        elif x in (24, 25):
            # Crisp white transfer station node pip!
            c.set(x, 23, wh[6])
            c.set(x, 24, wh[6])
            c.set(x, 25, cw[4])
        else:
            # Emerald-Green connecting Metro line segment
            c.set(x, 23, grn[4] if x < 36 else grn[3])
            c.set(x, 24, grn[3])
            c.set(x, 25, grn[2])
    c.hline(3, 43, 26, navy[1])

    # Left: Vivid Tokyo Metro Circle Line Emblem (9x9 ring at x=4..12, y=12..20)
    ring_rows = [
        "..#####..",
        ".#######.",
        "##.....##",
        "##.....##",
        "##.....##",
        "##.....##",
        "##.....##",
        ".#######.",
        "..#####..",
    ]
    for dy, row in enumerate(ring_rows):
        for dx, ch in enumerate(row):
            px_x, px_y = 4 + dx, 12 + dy
            if ch == "#":
                # Top-left sky-blue -> lower-right emerald/blue dual transfer ring sheen
                if dx + dy < 6:
                    col = blue[4]
                elif dx + dy < 11:
                    col = blue[3]
                else:
                    col = grn[3] if dx >= 5 else blue[2]
                c.set(px_x, px_y, col)
            elif 2 <= dx <= 6 and 2 <= dy <= 6:
                c.set(px_x, px_y, wh[6])
    # Crisp `M` / line glyph inside the white circle core (x=6..10, y=15..18)
    c.vline(7, 15, 18, blue[2])
    c.set(8, 16, grn[2])
    c.vline(9, 15, 18, blue[2])

    # Center: Crisp Japanese `のりば` Typography (x=14..34, y=13..20)
    c.bitmap(14, 13, GLYPH_NO, navy[0])
    c.bitmap(21, 13, GLYPH_RI, navy[0])
    c.bitmap(27, 13, GLYPH_BA, navy[0])

    # Right: Bold Directional Transfer Arrow `→` (x=36..42, y=14..20)
    arrow_right = [
        "...##..",
        "....##.",
        "######.",
        "#######",
        "######.",
        "....##.",
        "...##..",
    ]
    c.bitmap(36, 14, arrow_right, kuro[0])

    return c.save("jp-ogv2-subway-sign-line.png")


# =============================================================================
# 3. jp-ogv2-subway-sign-line-down.png (48x32, 3x2) - Platform Down (↓ のりば)
# =============================================================================
def gen_sign_line_down() -> Path:
    c = Canvas(48, 32)
    draw_hanging_housing_48(c)

    wh, cw = R["white"], R["coolwhite"]
    navy, blue, org, kuro = R["navy"], R["blue"], R["orange"], R["kuro"]

    # Two-Tone Backlit Fascia (x=3..43, y=11..26):
    #   Left Bay (x=3..12): Deep backlit Navy directional stair/arrow bay
    #   Right Bay (x=13..43): Bright backlit White platform panel with Navy header
    for y in range(11, 27):
        for x in range(3, 13):
            if y == 11:
                col = navy[0]
            elif x == 3:
                col = navy[3] if y < 19 else navy[2]
            elif x == 12:
                col = navy[0]
            else:
                col = navy[2] if (x + y < 23) else navy[1]
            c.set(x, y, col)

        for x in range(13, 44):
            if y == 11:
                col = navy[1]
            elif y == 12:
                col = navy[2] if x < 30 else navy[1]
            elif x == 43:
                col = cw[3]
            else:
                col = wh[6] if (x + y < 48) else cw[5]
            c.set(x, y, col)

    # Left Navy Bay: Bold Glowing White Downward Arrow `↓` (x=4..10, y=12..19) + Descending Stairs (y=21..25)
    arrow_down = [
        "...#...",
        "...#...",
        "...#...",
        "...#...",
        "##.#.##",
        ".#####.",
        "..###..",
        "...#...",
    ]
    c.bitmap(4, 12, arrow_down, wh[6])
    for y in range(12, 16):
        c.set(8, y, cw[4])  # subtle 2px illuminated arrow stem

    # Descending 3-step staircase icon under downward arrow (x=4..11, y=21..25)
    c.hline(4, 6, 21, wh[6])
    c.rect(4, 22, 8, 22, cw[5])
    c.hline(7, 9, 23, wh[6])
    c.rect(4, 23, 6, 25, cw[3])
    c.rect(7, 24, 11, 24, cw[5])
    c.hline(9, 11, 24, wh[6])
    c.rect(7, 25, 11, 25, cw[3])

    # Stacked Vivid Line Badges on Left of White Bay (x=14..19):
    #   Top Badge (y=13..17): Ginza/Chuo Vivid Orange Line [1]
    #   Bottom Badge (y=19..23): Tozai/Mita Vivid Blue Line [2]
    for bx0, by0, ramp, num_col in [(14, 13, org, wh[6]), (14, 19, blue, wh[6])]:
        for dy in range(5):
            for dx in range(6):
                if (dx in (0, 5)) and (dy in (0, 4)):
                    continue  # crisp rounded corners
                col = ramp[4] if (dx + dy < 4) else (ramp[3] if dy < 4 else ramp[2])
                c.set(bx0 + dx, by0 + dy, col)
        # Crisp white center line symbol inside badge
        c.vline(bx0 + 2, by0 + 1, by0 + 3, num_col)
        c.set(bx0 + 3, by0 + 1, num_col)
        if ramp is blue:
            c.set(bx0 + 3, by0 + 3, num_col)

    # Right Main Panel: Crisp `のりば` Typography (x=21..41, y=14..21)
    c.bitmap(21, 14, GLYPH_NO, navy[0])
    c.bitmap(28, 14, GLYPH_RI, navy[0])
    c.bitmap(34, 14, GLYPH_BA, navy[0])

    # Bottom Orange + Blue Dual Line Route Bar (y=24..26, x=13..43)
    for x in range(13, 44):
        if x < 28:
            c.set(x, 24, org[4])
            c.set(x, 25, org[3])
            c.set(x, 26, org[2])
        elif x == 28:
            c.set(x, 24, wh[6])
            c.set(x, 25, wh[5])
            c.set(x, 26, cw[3])
        else:
            c.set(x, 24, blue[4])
            c.set(x, 25, blue[3])
            c.set(x, 26, blue[2])

    return c.save("jp-ogv2-subway-sign-line-down.png")


# =============================================================================
# 4. jp-ogv2-subway-station-sign-hang.png (96x32, 6x2) - Platform Ekimeihyo
# =============================================================================
def gen_station_sign_hang() -> Path:
    c = Canvas(96, 32)
    steel, kuro, ib = R["steel"], R["kuro"], R["ibushi"]
    wh, cw = R["white"], R["coolwhite"]
    grn, fol, blue, navy, yel = R["green"], R["foliage"], R["blue"], R["navy"], R["yellow"]

    # --- Twin Heavy-Duty Ceiling Hanger Rods (x=14..16 and x=79..81, y=0..6) ---
    for rx in (14, 79):
        # Bolted ceiling flange plate (y=0..1)
        c.hline(rx - 2, rx + 4, 0, kuro[2])
        c.hline(rx - 1, rx + 3, 0, steel[5])
        c.set(rx, 0, steel[6])
        c.hline(rx - 1, rx + 3, 1, steel[3])
        c.set(rx - 1, 1, steel[5])
        c.set(rx + 3, 1, kuro[1])
        # Brushed steel vertical strut (y=2..5)
        for y in range(2, 6):
            c.set(rx - 1, y, kuro[2])
            c.set(rx, y, steel[6] if y < 4 else steel[5])
            c.set(rx + 1, y, steel[4])
            c.set(rx + 2, y, steel[2])
            c.set(rx + 3, y, kuro[0])

    # Central thin electrical conduit drop (x=47..48, y=0..6)
    for y in range(0, 6):
        c.set(47, y, steel[4] if y > 0 else steel[5])
        c.set(48, y, kuro[1])

    # --- 3/4 Top Plane of Wide 6-Tile Steel Lightbox Housing (y=6..10, x=2..93) ---
    c.hline(3, 92, 6, kuro[1])
    for y in range(7, 10):
        c.set(2, y, steel[3])
        for x in range(3, 93):
            if y == 7:
                col = steel[5] if x < 32 else (steel[4] if x < 68 else steel[3])
            elif y == 8:
                col = steel[4] if x < 44 else (steel[3] if x < 76 else ib[3])
            else:
                col = steel[3] if x < 50 else kuro[4]
            # Architectural bay seams across the 6-tile housing roof
            if x in (31, 64):
                col = kuro[2]
            c.set(x, y, col)
        c.set(93, y, kuro[2])
        c.set(94, y, kuro[0])

    # Clevis bracket saddles on top plane (around x=13..17, 78..82) + center junction box (x=45..50)
    for rx in (14, 79):
        c.hline(rx - 1, rx + 3, 6, steel[4])
        c.hline(rx - 1, rx + 3, 7, steel[6])
        c.set(rx + 3, 7, kuro[1])
        c.hline(rx - 1, rx + 3, 8, kuro[2])
    c.hline(45, 50, 7, steel[5])
    c.hline(45, 50, 8, kuro[3])

    # Crisp sunlit front-top aluminum bezel rim (y=10, x=2..93)
    for x in range(2, 94):
        if x in (2, 93):
            c.set(x, 10, steel[3])
        elif x < 42:
            c.set(x, 10, steel[6])
        elif x < 74:
            c.set(x, 10, steel[5])
        else:
            c.set(x, 10, steel[4])
    c.set(94, 10, kuro[0])

    # Left & Right Steel Frame Stiles + 3/4 Right Depth Side (y=11..28)
    for y in range(11, 29):
        c.set(1, y, kuro[1] if y < 20 else kuro[0])
        c.set(2, y, steel[4] if y < 19 else steel[3])
        c.set(92, y, steel[2] if y < 19 else kuro[3])
        c.set(93, y, kuro[2] if y < 17 else kuro[1])
        c.set(94, y, kuro[0])

    # --- Bright Backlit White Ekimeihyo Fascia (x=3..91, y=11..26) ---
    for y in range(11, 21):
        for x in range(3, 92):
            if y == 11:
                col = cw[3] if x < 60 else cw[2]
            elif x == 3:
                col = wh[6]
            elif x == 91:
                col = cw[4]
            elif x + y < 72:
                col = wh[6] if ((x + y) % 7 != 0) else wh[5]
            else:
                col = cw[5] if x < 78 else cw[4]
            c.set(x, y, col)

    # Left Station Numbering Dual-Ring Emblem (x=7..15, y=12..19, 9x8px)
    badge_rows = [
        "..#####..",
        ".#######.",
        "##.....##",
        "##.....##",
        "##.....##",
        "##.....##",
        ".#######.",
        "..#####..",
    ]
    for dy, row in enumerate(badge_rows):
        for dx, ch in enumerate(row):
            px_x, px_y = 7 + dx, 12 + dy
            if ch == "#":
                col = grn[4] if (dy < 4 and dx < 5) else (grn[3] if dy < 5 else blue[3])
                c.set(px_x, px_y, col)
            elif 2 <= dx <= 6 and 2 <= dy <= 5:
                c.set(px_x, px_y, wh[6])
    # Station code pip inside emblem (`J-08` micro-mark)
    c.vline(10, 14, 16, kuro[0])
    c.vline(12, 14, 16, blue[2])
    c.set(13, 15, grn[2])

    # --- Central Bold Station-Name Block: `さくら町` (x=27..67, y=12..19) ---
    glyph_sa = [
        "...##...",
        "########",
        "....##..",
        ".....##.",
        ".####...",
        "##......",
        ".######.",
        "........",
    ]
    glyph_ku = [
        "....##",
        "...##.",
        "..##..",
        ".##...",
        "..##..",
        "...##.",
        "....##",
        "......",
    ]
    glyph_ra = [
        "..####..",
        "........",
        ".##.....",
        ".#####..",
        ".##...##",
        "......##",
        "..#####.",
        "........",
    ]
    glyph_machi = [
        "######.....",
        "##.#.##.###",
        "######...#.",
        "##.#.##..#.",
        "######...#.",
        "##...##..#.",
        "........##.",
        "...........",
    ]
    c.bitmap(27, 12, glyph_sa, kuro[0])
    c.bitmap(37, 12, glyph_ku, kuro[0])
    c.bitmap(45, 12, glyph_ra, kuro[0])
    c.bitmap(56, 12, glyph_machi, kuro[0])

    # Right Secondary Romaji / English Sub-Caption (`SAKURA-CHO` crisp pixel track, x=71..88, y=14..17)
    for rx_seg in [(71, 73), (75, 77), (79, 82), (84, 88)]:
        c.hline(rx_seg[0], rx_seg[1], 14, steel[3])
        c.hline(rx_seg[0], rx_seg[1], 16, cw[2])
    c.set(74, 15, blue[3])
    c.set(83, 15, grn[3])

    # --- Full-Width JR Emerald-Green & Metro Sky-Blue Line Band (y=21..26, x=3..91) ---
    c.hline(3, 91, 20, cw[3])  # crisp upper trim line
    for x in range(3, 92):
        # Emerald-green main band (y=21..23)
        c.set(x, 21, grn[4] if x < 56 else grn[3])
        c.set(x, 22, grn[3] if x < 64 else fol[3])
        c.set(x, 23, grn[2])
        # Sky-blue lower metro transfer stripe (y=24..25)
        c.set(x, 24, blue[4] if x < 56 else blue[3])
        c.set(x, 25, blue[3] if x < 64 else blue[2])
        c.set(x, 26, navy[1])

    # Center Current-Station Pillow Marker (x=44..51, y=20..25)
    for y in range(20, 26):
        for x in range(44, 52):
            if (x in (44, 51)) and (y in (20, 25)):
                continue
            c.set(x, y, wh[6] if y < 24 else cw[5])
    # Warm gold current-station center pip inside marker
    c.rect(47, 22, 48, 23, yel[4])
    c.set(47, 22, yel[5])

    # Left Previous-Station Arrow `◀` (x=5..8, y=21..25) + prev station micro-glyphs (x=11..23)
    prev_arrow = [
        "...#",
        "..##",
        ".###",
        "..##",
        "...#",
    ]
    c.bitmap(5, 21, prev_arrow, wh[6])
    for px0, px1 in [(11, 13), (15, 18), (20, 22)]:
        c.hline(px0, px1, 22, wh[6])
        c.hline(px0, px1, 23, cw[5])

    # Right Next-Station Arrow `▶` (x=86..89, y=21..25) + next station micro-glyphs (x=72..83)
    next_arrow = [
        "#...",
        "##..",
        "###.",
        "##..",
        "#...",
    ]
    c.bitmap(86, 21, next_arrow, wh[6])
    for nx0, nx1 in [(72, 74), (76, 79), (81, 83)]:
        c.hline(nx0, nx1, 22, wh[6])
        c.hline(nx0, nx1, 23, cw[5])

    # Bottom Steel Housing Rail & Recessed Underside (y=27..29, x=2..93)
    for x in range(2, 94):
        c.set(x, 27, steel[3] if x < 54 else steel[2])
        c.set(x, 28, kuro[1] if x < 48 else kuro[0])
    # Underside latch brackets aligned with struts & center
    for lx in (14, 47, 79):
        c.set(lx, 29, kuro[1])
        c.set(lx + 1, 29, kuro[0])

    return c.save("jp-ogv2-subway-station-sign-hang.png")


# =============================================================================
# 5. jp-ogv2-subway-wall-e.png (16x16, 1x1) - Concourse East Wall Cap (Seamless Y)
# =============================================================================
def gen_subway_wall_e() -> Path:
    """East concourse perimeter structural wall cap tile (16x16, seamless vertically!).

    Matches exact structural zones of `before_strip_4x.png`:
      - x=0     : Inner edge border facing the concourse floor on the West
      - x=1..4  : 4px beveled precast concrete/ceramic coping cap (8px vertical courses)
      - x=5..6  : 2px stepped steel/concrete shadow groove
      - x=7..15 : 9px cut-away reinforced-concrete structural slab mass (staggered formwork)
    """
    c = Canvas(16, 16)
    cw, conc, steel, kuro, asp, pav = (
        R["coolwhite"],
        R["concrete"],
        R["steel"],
        R["kuro"],
        R["asphalt"],
        R["pavement"],
    )

    for y in range(16):
        is_coping_joint = y in (7, 15)
        is_stone_top = y in (0, 8)

        # x=0: Crisp dark slate inner curb edge facing concourse floor
        c.set(0, y, kuro[0] if is_coping_joint else pav[0])

        # x=1..4: Beveled precast concrete & glazed subway coping cap (top-left lit!)
        if is_coping_joint:
            # Recessed mortar joint across the 4px coping cap
            c.set(1, y, cw[2])
            c.set(2, y, steel[4])
            c.set(3, y, steel[3])
            c.set(4, y, steel[2])
        elif is_stone_top:
            # Crisp top-left bevel highlight at top of each 8px coping stone
            c.set(1, y, R["white"][6])
            c.set(2, y, cw[5])
            c.set(3, y, cw[4])
            c.set(4, y, cw[2])
        else:
            c.set(1, y, cw[5])
            c.set(2, y, cw[4] if (y % 3 != 0) else conc[6])
            c.set(3, y, cw[3] if (y % 2 == 0) else conc[5])
            c.set(4, y, cw[2] if y not in (6, 14) else steel[4])

        # Subtle stainless anchor pin on coping stone midpoint (y=3, 11 at x=3)
        if y in (3, 11):
            c.set(3, y, steel[4])

        # x=5..6: Stepped outer molding & crisp shadow drop into structural slab
        c.set(5, y, kuro[1] if is_coping_joint else steel[1])
        c.set(6, y, kuro[0])

    # x=7..15: Cut-away dark architectural reinforced-concrete slab (4px courses, seamless Y & X!)
    # Courses: y=0..3 (joint x=11), y=4..7 (joint x=15), y=8..11 (joint x=11), y=12..15 (joint x=15)
    for y in range(16):
        band = y // 4
        dy = y % 4
        vjoint_x = 11 if (band % 2 == 0) else 15
        for x in range(7, 16):
            if dy == 3:
                # Horizontal formwork mortar seam (y=3, 7, 11, 15 -> wraps into y=0!)
                col = kuro[0] if x == vjoint_x else asp[0]
            elif x == vjoint_x:
                # Vertical staggered block seam
                col = asp[0]
            elif dy == 0:
                # Top micro-bevel of dark cast-concrete block
                col = asp[2] if (x != vjoint_x + 1 and x > 7) else asp[3]
            else:
                # Subtle cast-concrete aggregate & formwork texture
                col = asp[1] if ((x + y) % 3 != 0) else pav[0]
            c.set(x, y, col)

    # Classic Japanese cast-concrete formwork tie-cone dimples (p-con holes)
    for tx, ty in [(9, 1), (13, 5), (9, 9), (13, 13)]:
        c.set(tx, ty, kuro[0])
        c.set(tx + 1, ty, asp[2])

    return c.save("jp-ogv2-subway-wall-e.png")


# =============================================================================
# 6. jp-ogv2-subway-wall-s.png (16x16, 1x1) - Concourse South Wall Cap (Seamless X)
# =============================================================================
def gen_subway_wall_s() -> Path:
    """South concourse perimeter structural wall cap tile (16x16, seamless horizontally!).

    Matches exact structural zones of `before_strip_4x.png`:
      - y=0     : Inner edge border facing the concourse floor to the North
      - y=1..4  : 4px beveled precast concrete/ceramic coping cap (8px horizontal stones)
      - y=5..6  : 2px front fascia overhang & recessed shadow groove
      - y=7..15 : 9px cut-away reinforced-concrete structural wall mass (seamless X)
    """
    c = Canvas(16, 16)
    cw, conc, steel, kuro, asp, pav = (
        R["coolwhite"],
        R["concrete"],
        R["steel"],
        R["kuro"],
        R["asphalt"],
        R["pavement"],
    )

    for x in range(16):
        is_coping_joint = x in (7, 15)
        is_stone_left = x in (0, 8)

        # y=0: Crisp dark slate inner curb edge facing concourse floor above
        c.set(x, 0, kuro[0] if is_coping_joint else pav[0])

        # y=1..4: Beveled precast concrete & glazed subway coping cap (top-left lit!)
        if is_coping_joint:
            # Recessed vertical mortar seam between 8px coping stones (x=7, 15 -> wraps into x=0!)
            c.set(x, 1, cw[2])
            c.set(x, 2, steel[4])
            c.set(x, 3, steel[3])
            c.set(x, 4, steel[2])
        elif is_stone_left:
            # Crisp left-end chamfer highlight on each 8px coping stone
            c.set(x, 1, R["white"][6])
            c.set(x, 2, cw[5])
            c.set(x, 3, cw[4])
            c.set(x, 4, cw[2])
        else:
            c.set(x, 1, cw[5] if x not in (6, 14) else cw[4])
            c.set(x, 2, cw[4] if (x % 3 != 0) else conc[6])
            c.set(x, 3, cw[3] if (x % 2 == 0) else conc[5])
            c.set(x, 4, cw[2] if x not in (6, 14) else steel[4])

        # Subtle stainless anchor pin on coping stone midpoint (x=3, 11 at y=3)
        if x in (3, 11):
            c.set(x, 3, steel[4])

        # y=5..6: Stepped front fascia under-lip & deep overhang shadow
        c.set(x, 5, kuro[1] if is_coping_joint else steel[1])
        c.set(x, 6, kuro[0])

    # y=7..15: Cut-away dark architectural reinforced-concrete wall mass (seamless X!)
    # Course 1 (y=7..10): 8px blocks with vertical joints at x=3, 11 (wraps 12..15->0..2 = 7px + 1px joint!)
    # Course 2 (y=11..14) + bottom seam y=15: 8px blocks with vertical joints at x=7, 15
    for y in range(7, 16):
        if y <= 10:
            dy = y - 7
            vjoints = (3, 11)
            is_hseam = (y == 10)
        else:
            dy = y - 11
            vjoints = (7, 15)
            is_hseam = (y == 15)

        for x in range(16):
            is_vjoint = x in vjoints
            is_left_of_block = ((x - 1) % 16) in vjoints
            if is_hseam:
                col = kuro[0] if is_vjoint else asp[0]
            elif is_vjoint:
                col = asp[0]
            elif dy == 0:
                col = asp[3] if is_left_of_block else asp[2]
            else:
                col = asp[1] if ((x + y) % 3 != 0) else pav[0]
            c.set(x, y, col)

    # Classic Japanese cast-concrete formwork tie-cone dimples (staggered & X-seamless)
    for tx, ty in [(6, 8), (14, 8), (2, 12), (10, 12)]:
        c.set(tx, ty, kuro[0])
        c.set((tx + 1) % 16, ty, asp[2])

    return c.save("jp-ogv2-subway-wall-s.png")


def main() -> None:
    generated = [
        gen_sign_exit_up(),
        gen_sign_line(),
        gen_sign_line_down(),
        gen_station_sign_hang(),
        gen_subway_wall_e(),
        gen_subway_wall_s(),
    ]
    for p in generated:
        with Image.open(p) as im:
            print(f"Generated {p.name}: {im.size} {im.mode}")


if __name__ == "__main__":
    main()
