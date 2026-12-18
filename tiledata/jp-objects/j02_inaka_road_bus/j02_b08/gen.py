#!/usr/bin/env python3
"""
Blank-slate 1-Pass Pixel Art Generator for Japanese Rural Objects J02 (j02_inaka_road_bus)
Batch j02_b08 — Retro Roadside Vending Machines, Auto-Parlor Drive-In & Coin Rice-Polishing Booth (10 sprites)

Palette: strictly locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px).
Perspective: Form-Class A strict 3/4 top-down orthographic (deep parallel rectangular/elliptical top planes,
crisp 1px front bevels, rich vertical front craftsmanship, grounded opaque bottom-right shadows).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert rgb != (0, 0, 0), "Pure black #000000 is strictly forbidden"
    return (rgb[0], rgb[1], rgb[2], 255)


def load_palette() -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols = [hex_to_rgba(c) for c in hex_list]
        ramps[name] = cols
        for r, g, b, _ in cols:
            allowed.add((r, g, b))
    return ramps, allowed


P, ALLOWED_RGB = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.pix = self.img.load()

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.pix[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.pix[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.pix[x, y] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def bitmap(self, x0: int, y0: int, rows: list[str], cmap: dict[str, RGBA]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != "." and ch != " " and ch in cmap:
                    self.px(x0 + dx, y0 + dy, cmap[ch])


def draw_cabinet_base_34(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    roof_h: int,
    y_bot: int,
    outline: RGBA,
    roof_dark: RGBA,
    roof_mid: RGBA,
    roof_light: RGBA,
    roof_lip: RGBA,
    eave_shadow: RGBA,
    body_dark: RGBA,
    body_mid: RGBA,
    body_light: RGBA,
    shadow_dark: RGBA,
    shadow_mid: RGBA,
) -> int:
    """
    Draws a strict Form-Class A 3/4 orthographic box cabinet:
    - Straight vertical left/right walls (no trapezoid, no isometric side face)
    - Deep parallel rectangular roof plane (roof_h px, typically 7px) + 1px bright front bevel + 1px eave shadow
    - Grounded leveling feet and opaque bottom-right ground contact shadow.
    Returns y_front_start (first row below eave shadow).
    """
    # Ground contact shadow (strictly ground-hugging so no isometric side wall appears)
    cv.rect(x0 + 1, y_bot + 1, min(cv.w - 2, x1 + 2), min(cv.h - 2, y_bot + 3), shadow_mid)
    cv.rect(x0 + 2, y_bot + 1, min(cv.w - 3, x1 + 1), min(cv.h - 3, y_bot + 2), shadow_dark)
    cv.rect(x1 + 1, y_bot - 1, min(cv.w - 2, x1 + 2), min(cv.h - 2, y_bot + 2), shadow_mid)

    # Leveling feet
    cv.rect(x0 + 1, y_bot + 1, x0 + 3, y_bot + 1, P["kuro"][1])
    cv.rect(x1 - 3, y_bot + 1, x1 - 1, y_bot + 1, P["kuro"][1])

    # Outer cabinet contour with subtle 1px top corner bevel
    cv.rect(x0, y_top + 1, x1, y_bot, outline)
    cv.hline(x0 + 1, x1 - 1, y_top, outline)

    # 3/4 Top plane (y_top+1 .. y_top+roof_h)
    y_roof_end = y_top + roof_h
    cv.rect(x0 + 1, y_top + 1, x1 - 1, y_roof_end, roof_mid)
    # Sunlit top-left portion of roof sheet
    cv.rect(x0 + 2, y_top + 2, x1 - 4, y_top + 4, roof_light)
    # Recessed roof panel seam
    cv.hline(x0 + 2, x1 - 2, y_top + 1, roof_dark)
    cv.vline(x1 - 2, y_top + 2, y_roof_end - 1, roof_dark)
    cv.hline(x0 + 3, x1 - 3, y_roof_end - 1, roof_dark)

    # 1px crisp front top bevel
    y_lip = y_roof_end + 1
    cv.hline(x0 + 1, x1 - 1, y_lip, roof_lip)

    # 1px eave / upper door recess shadow
    y_eave = y_lip + 1
    cv.hline(x0 + 1, x1 - 1, y_eave, eave_shadow)

    # Main vertical front face fill with top-left to right cylindrical/planar falloff
    y_front = y_eave + 1
    cv.rect(x0 + 1, y_front, x1 - 1, y_bot - 1, body_mid)
    cv.vline(x0 + 1, y_front, y_bot - 2, body_light)
    cv.vline(x0 + 2, y_front, y_bot - 3, body_light)
    cv.vline(x1 - 1, y_front, y_bot - 1, body_dark)
    cv.hline(x0 + 1, x1 - 1, y_bot - 1, body_dark)
    return y_front


def make_vend_udon_retro() -> Image.Image:
    """1. jp-j02-vend-udon-retro (32x48): 1970s Fuji Electric cream & vermilion hot udon/soba machine."""
    cv = Canvas(32, 48)
    cr = P["cream"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    st = P["steel"]
    kr = P["kuro"]

    yf = draw_cabinet_base_34(
        cv,
        x0=3,
        x1=27,
        y_top=2,
        roof_h=6,  # y=3..8 roof + y=9 lip = 7px visible 3/4 top!
        y_bot=43,
        outline=P["cha"][1],
        roof_dark=cr[2],
        roof_mid=cr[4],
        roof_light=cr[5],
        roof_lip=cr[6],
        eave_shadow=P["cha"][2],
        body_dark=cr[2],
        body_mid=cr[4],
        body_light=cr[5],
        shadow_dark=P["asphalt"][0],
        shadow_mid=P["asphalt"][1],
    )
    # Subtle weather speck on roof
    cv.px(21, 5, cr[3])
    cv.px(22, 5, P["cha"][4])

    # Classic vermilion side accent trims & waist band
    cv.vline(4, yf, 40, rd[3])
    cv.vline(26, yf, 40, rd[2])
    cv.rect(4, 30, 26, 31, rd[3])
    cv.hline(4, 26, 30, og[4])

    # Top glowing 'うどん・そば' lightbox (x=5..25, y=11..17)
    cv.rect(5, 11, 25, 17, rd[2])
    cv.rect(6, 12, 24, 16, yl[5])
    cv.hline(6, 20, 12, cr[6])
    # Pixel kana 'うどん' with crisp 1px inter-glyph air + vermilion 'そば' stamp
    cv.bitmap(
        6,
        12,
        [
            ".##..#..#.......###",
            ".....#.##..#....#R#",
            "###..###..##....###",
            "..#..#...#..#...#R#",
            "##....##.#..#...###",
        ],
        {"#": rd[1], "R": og[4]},
    )

    # Mid-left backlit udon bowl photo showcase (x=5..16, y=19..28)
    cv.frame(5, 19, 16, 28, st[3])
    cv.hline(5, 15, 19, st[5])
    cv.rect(6, 20, 15, 27, P["cha"][1])
    cv.bitmap(
        6,
        20,
        [
            "..w..w....",
            "..yTTYgg..",
            ".wwwwwwpp.",
            ".oowwwwoo.",
            ".RRRRRRRR.",
            "..KKKKKK..",
            "...RRRR...",
            "..........",
        ],
        {
            "w": cr[6],
            "y": yl[4],
            "T": og[4],
            "Y": yl[5],
            "g": P["foliage"][5],
            "p": P["pink"][4],
            "o": og[3],
            "R": rd[3],
            "K": kr[1],
        },
    )

    # Mid-right stainless control plate + Red Nixie tube countdown (x=18..25, y=19..28)
    cv.rect(18, 19, 25, 28, st[4])
    cv.vline(18, 19, 28, st[5])
    cv.vline(25, 19, 28, st[2])
    # Nixie window (x=19..24, y=19..22) showing glowing '25'
    cv.rect(19, 19, 24, 22, kr[0])
    cv.px(20, 20, og[4])
    cv.px(21, 20, yl[5])
    cv.px(20, 21, rd[4])
    cv.px(23, 20, yl[5])
    cv.px(23, 21, og[4])
    # Coin slot & return lever (y=23..25)
    cv.px(23, 24, kr[0])
    cv.px(20, 24, st[6])
    cv.px(21, 24, st[2])
    # Two lit selection buttons (天ぷらうどん / きつねそば)
    cv.rect(19, 26, 21, 27, yl[5])
    cv.px(19, 27, og[4])
    cv.rect(23, 26, 24, 27, og[4])
    cv.px(23, 26, yl[5])

    # Lower recessed steaming bowl pickup bay (x=6..24, y=32..40)
    cv.frame(6, 32, 24, 40, st[3])
    cv.rect(7, 33, 23, 38, kr[0])
    cv.rect(7, 33, 23, 34, kr[1])
    # Stainless steel pickup shelf
    cv.hline(7, 23, 39, st[4])
    cv.hline(7, 23, 38, st[2])
    # Freshly dispensed hot udon bowl + rising steam wisps inside bay
    cv.hline(12, 18, 36, cr[6])
    cv.px(14, 36, P["foliage"][5])
    cv.px(16, 36, og[4])
    cv.hline(11, 19, 37, rd[3])
    cv.hline(12, 18, 38, kr[1])
    # Steam wisps
    cv.px(13, 34, P["white"][6])
    cv.px(14, 33, P["coolwhite"][4])
    cv.px(16, 35, P["white"][6])
    cv.px(17, 33, P["white"][5])

    # Dark steel kickplate (y=41..42)
    cv.rect(4, 41, 26, 42, st[1])
    cv.hline(4, 26, 41, st[2])
    return cv.img


def make_vend_toast_retro() -> Image.Image:
    """2. jp-j02-vend-toast-retro (32x48): Mustard-yellow & orange hot toast sandwich machine."""
    cv = Canvas(32, 48)
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    cr = P["cream"]
    st = P["steel"]
    kr = P["kuro"]

    draw_cabinet_base_34(
        cv,
        x0=3,
        x1=27,
        y_top=2,
        roof_h=6,
        y_bot=43,
        outline=P["cha"][1],
        roof_dark=yl[2],
        roof_mid=yl[3],
        roof_light=yl[4],
        roof_lip=yl[5],
        eave_shadow=og[1],
        body_dark=yl[2],
        body_mid=yl[3],
        body_light=yl[4],
        shadow_dark=P["asphalt"][0],
        shadow_mid=P["asphalt"][1],
    )
    # Warm sun-baked tint on roof corner
    cv.rect(20, 4, 25, 7, og[3])
    cv.px(23, 5, og[2])

    # Lower burnt-orange striped apron (y=32..41)
    cv.rect(4, 32, 26, 41, og[3])
    cv.hline(4, 26, 32, rd[3])
    cv.hline(4, 26, 33, yl[4])
    cv.vline(4, 32, 41, og[4])
    cv.vline(26, 32, 41, og[2])

    # Glowing 'トースト' header marquee (x=5..25, y=11..17)
    cv.rect(5, 11, 25, 17, og[2])
    cv.hline(5, 25, 11, rd[3])
    cv.rect(6, 12, 24, 16, yl[5])
    cv.hline(7, 22, 12, cr[6])
    # Bold katakana 'トースト' (16px wide centered at x=7..22)
    cv.bitmap(
        7,
        12,
        [
            "#.......###..#..",
            "#.........#..#..",
            "##..###..##..##.",
            "#.#.....#.#..#.#",
            "#......#..#..#..",
        ],
        {"#": rd[2]},
    )

    # Left toast illustration graphic card (x=5..17, y=19..30)
    cv.frame(5, 19, 17, 30, og[2])
    cv.rect(6, 20, 16, 29, cr[5])
    cv.hline(6, 16, 20, cr[6])
    # Two golden diagonal-cut grilled toast triangles with grill marks, melted cheese & ham!
    cv.bitmap(
        6,
        21,
        [
            ".ccccccc...",
            ".cBBgBBcc..",
            ".cBgBBpYc..",
            ".cgBBpYccc.",
            ".cBBpYcBBc.",
            ".cBpYcBgBc.",
            "..cccBBgBc.",
            "....cccccc.",
        ],
        {
            "c": P["cedar"][3],
            "B": yl[4],
            "g": og[2],
            "p": P["pink"][3],
            "Y": yl[5],
        },
    )

    # Right metallic control column + 'トースト中' red heating lamp (x=19..25, y=19..30)
    cv.rect(19, 19, 25, 30, st[4])
    cv.vline(19, 19, 30, st[5])
    cv.vline(25, 19, 30, st[2])
    # Glowing 'トースト中' indicator lamp
    cv.rect(20, 20, 24, 22, rd[2])
    cv.rect(21, 20, 23, 21, rd[4])
    cv.px(22, 21, yl[5])
    # Coin slot & return
    cv.px(23, 24, kr[0])
    cv.px(20, 24, st[6])
    # Two vertical lit flavor buttons (ハム / チーズ)
    cv.rect(20, 26, 21, 29, yl[5])
    cv.px(20, 29, og[4])
    cv.rect(23, 26, 24, 29, cr[6])
    cv.px(23, 29, yl[4])

    # Aluminum-foil pickup slot (x=7..23, y=34..39)
    cv.frame(7, 34, 23, 39, st[2])
    cv.hline(7, 23, 34, kr[0])
    cv.rect(8, 35, 22, 38, kr[1])
    cv.hline(8, 22, 39, st[5])
    # Gleaming crinkled aluminum-foil wrapped hot toast packet sitting in chute!
    cv.rect(11, 36, 19, 38, P["coolwhite"][4])
    cv.hline(12, 18, 36, P["white"][6])
    cv.px(13, 37, P["white"][6])
    cv.px(15, 37, st[3])
    cv.px(17, 37, P["coolwhite"][5])
    cv.px(14, 38, st[3])

    # Dark plinth (y=42)
    cv.hline(4, 26, 42, P["cha"][1])
    return cv.img


def make_vend_ramen_cup() -> Image.Image:
    """3. jp-j02-vend-ramen-cup (32x48): Crimson & white cup-noodle machine + hot water niche & chopsticks."""
    cv = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    yl = P["yellow"]
    st = P["steel"]
    gl = P["glass"]
    kr = P["kuro"]

    draw_cabinet_base_34(
        cv,
        x0=3,
        x1=27,
        y_top=2,
        roof_h=6,
        y_bot=43,
        outline=P["aka"][0],
        roof_dark=cw[2],
        roof_mid=wh[4],
        roof_light=wh[5],
        roof_lip=wh[6],
        eave_shadow=rd[1],
        body_dark=cw[2],
        body_mid=wh[5],
        body_light=wh[6],
        shadow_dark=P["asphalt"][0],
        shadow_mid=P["asphalt"][1],
    )

    # Nostalgic crimson header banner with gold noodle trim (y=11..15)
    cv.rect(4, 11, 26, 15, rd[2])
    cv.hline(4, 26, 11, rd[3])
    cv.hline(4, 26, 15, yl[4])
    # Crisp white pixel script motif on crimson banner
    cv.bitmap(
        6,
        12,
        [
            ".##.#.#.##...#.#.##.",
            "#...#.#.#.#..###.#.#",
            ".##.###.#....#.#.##.",
        ],
        {"#": wh[6]},
    )

    # Upper clear showcase displaying miniature cup-noodle cups (x=5..19, y=16..27)
    cv.frame(5, 16, 19, 27, st[3])
    cv.rect(6, 17, 18, 26, gl[0])
    cv.hline(6, 18, 21, st[4])  # middle shelf
    cv.hline(6, 18, 26, st[4])  # bottom shelf
    # Diagonal glass sheen
    cv.px(7, 18, gl[5])
    cv.px(8, 17, gl[5])

    # Helper to draw 3x4 tapered cup noodle
    def draw_cup(cx: int, cy: int, band: RGBA) -> None:
        cv.hline(cx, cx + 2, cy, yl[4])      # gold foil lid
        cv.hline(cx, cx + 2, cy + 1, wh[6])  # upper rim
        cv.hline(cx, cx + 2, cy + 2, band)   # flavor label
        cv.px(cx + 1, cy + 3, wh[5])         # tapered cup base
        cv.px(cx, cy + 3, wh[4])
        cv.px(cx + 2, cy + 3, wh[4])

    # Top shelf cups (original red, curry yellow, seafood blue)
    draw_cup(7, 17, rd[3])
    draw_cup(11, 17, yl[3])
    draw_cup(15, 17, P["blue"][3])
    # Second shelf cups
    draw_cup(7, 22, P["blue"][4])
    draw_cup(11, 22, rd[3])
    draw_cup(15, 22, P["green"][3])

    # Right coin & selection strip (x=21..25, y=16..27)
    cv.rect(21, 16, 25, 27, st[4])
    cv.vline(21, 16, 27, st[5])
    cv.rect(22, 17, 24, 18, kr[0])
    cv.px(23, 17, rd[4])  # red price LED
    cv.px(23, 20, kr[0])  # coin slot
    for by in (22, 24, 26):
        cv.px(22, by, rd[3])
        cv.px(24, by, yl[4])

    # Crimson retro wave stripes across waist & lower skirt
    cv.rect(4, 28, 26, 29, rd[3])
    cv.hline(4, 26, 28, rd[4])
    cv.rect(4, 40, 26, 42, rd[2])
    cv.hline(4, 26, 40, yl[4])

    # Lower Left: Cup pickup push-flap (x=5..12, y=31..39)
    cv.frame(5, 31, 12, 39, st[3])
    cv.rect(6, 32, 11, 38, kr[1])
    cv.hline(7, 10, 34, st[5])

    # Lower Center-Right: Built-in Hot Water Dispenser Niche (x=14..22, y=30..39)
    cv.frame(14, 30, 22, 39, st[3])
    cv.rect(15, 31, 21, 38, st[1])
    cv.hline(15, 21, 31, kr[0])
    cv.hline(15, 21, 38, st[4])
    # Hot water red caution badge + silver spout + hot water stream into a cup!
    cv.rect(16, 32, 17, 33, rd[4])
    cv.px(19, 32, st[6])  # hot water nozzle
    cv.px(19, 33, gl[6])  # hot water stream
    cv.px(19, 34, wh[6])  # steam/splash pixel
    # Cup sitting under spout
    cv.hline(18, 20, 35, wh[6])
    cv.hline(18, 20, 36, rd[3])
    cv.hline(18, 20, 37, wh[5])

    # Right Side: Built-in Wooden Chopstick (割り箸) Tray/Holder (x=23..26, y=29..37)
    cv.rect(23, 32, 26, 37, rd[2])
    cv.frame(23, 32, 26, 37, rd[1])
    cv.hline(24, 25, 33, rd[4])
    # Upright wooden waribashi chopsticks sticking out of pocket (y=29..32)
    cv.vline(24, 29, 32, P["cedar"][6])
    cv.vline(25, 30, 32, P["cedar"][4])
    cv.px(23, 30, P["cream"][5])
    cv.px(23, 31, P["cedar"][5])

    return cv.img


def make_vend_night_glow() -> Image.Image:
    """4. jp-j02-vend-night-glow (32x48): Eerie mountain-road machine glowing icy cyan-white + flickering top row + moths."""
    cv = Canvas(32, 48)
    nv = P["navy"]
    tl = P["tile"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    te = P["teal"]
    kr = P["kuro"]

    draw_cabinet_base_34(
        cv,
        x0=3,
        x1=27,
        y_top=2,
        roof_h=6,
        y_bot=43,
        outline=nv[0],
        roof_dark=nv[0],
        roof_mid=nv[1],
        roof_light=tl[1],
        roof_lip=tl[3],
        eave_shadow=nv[0],
        body_dark=nv[0],
        body_mid=nv[1],
        body_light=tl[2],
        shadow_dark=nv[0],
        shadow_mid=P["asphalt"][0],
    )
    # Upward icy cyan spill catching the center of the 1px front roof bevel & ground pool!
    cv.hline(6, 20, 9, gl[4])
    cv.hline(10, 17, 9, gl[5])
    # Cold cyan light pool on dark mountain asphalt directly in front of machine
    cv.rect(5, 44, 22, 46, tl[1])
    cv.rect(7, 44, 19, 45, gl[2])
    cv.hline(9, 17, 44, gl[3])

    # Rim-lit inner frame around glowing display
    cv.frame(4, 11, 21, 30, tl[3])
    cv.vline(4, 18, 29, gl[4])
    cv.vline(21, 18, 29, gl[3])

    # Large display window (x=5..20, y=12..29)
    cv.rect(5, 12, 20, 29, gl[0])

    # ROW 1 (y=12..17): FLICKERING / HALF-DEAD TOP FLUORESCENT ROW!
    # Left two-thirds dark/dead, right third sputtering pale cyan spark
    cv.rect(5, 12, 14, 17, nv[0])
    cv.rect(15, 12, 20, 17, gl[2])
    cv.hline(16, 19, 12, gl[5])  # flickering tube end
    cv.px(17, 13, cw[5])
    # Dim unlit can silhouettes on dead left vs half-lit cans on right
    for cx in (6, 9, 12):
        cv.rect(cx, 14, cx + 1, 16, nv[2])
        cv.px(cx, 14, tl[2])
    for cx in (15, 18):
        cv.rect(cx, 14, cx + 1, 16, gl[4])
        cv.px(cx, 15, te[4])
    cv.hline(5, 20, 17, tl[2])  # shelf bar

    # ROW 2 & ROW 3 (y=18..29): BLAZING ICY PALE CYAN-WHITE FLUORESCENT GLOW!
    cv.rect(5, 18, 20, 28, cw[5])
    cv.hline(5, 20, 18, wh[6])
    cv.hline(5, 20, 23, gl[5])  # middle glowing price strip
    cv.hline(5, 20, 24, wh[6])
    cv.hline(5, 20, 29, gl[5])  # bottom glowing price strip

    # Crisp backlit cans bathed in icy cyan halo
    row2_cans = [(6, P["blue"][4]), (9, te[3]), (12, gl[4]), (15, P["green"][3]), (18, P["blue"][3])]
    for cx, col in row2_cans:
        cv.rect(cx, 19, cx + 1, 22, col)
        cv.px(cx, 19, gl[6])
    row3_cans = [(6, te[4]), (9, P["red"][3]), (12, P["blue"][4]), (15, P["yellow"][4]), (18, te[3])]
    for cx, col in row3_cans:
        cv.rect(cx, 25, cx + 1, 28, col)
        cv.px(cx, 25, wh[6])

    # Dark night control panel on right (x=22..25, y=12..30) with eerie glowing indicators
    cv.rect(22, 12, 25, 30, kr[1])
    cv.rect(23, 14, 24, 15, kr[0])
    cv.px(23, 14, P["red"][4])   # red digital LED in dark
    cv.px(24, 18, te[5])         # glowing cyan coin slot
    for by in (21, 23, 25, 27):
        cv.px(23, by, te[5])
        cv.px(24, by, P["green"][5])

    # Lower nocturnal cabinet + glowing cyan pickup bay spill (x=6..20, y=34..40)
    cv.frame(6, 34, 20, 40, tl[2])
    cv.rect(7, 35, 19, 39, gl[1])
    cv.hline(7, 19, 35, gl[5])
    cv.hline(8, 18, 36, te[5])
    cv.hline(7, 19, 40, gl[4])
    # Subtle cyan bounce down front skirt
    cv.rect(7, 41, 19, 42, tl[2])

    # Tiny fluttering moths drawn to the icy light (delicate asymmetric 2-3px wing flutter)
    # Moth 1: fluttering near left mid cyan glow (x=1..2, y=20..21)
    cv.px(2, 20, P["cream"][6])
    cv.px(1, 19, cw[5])
    cv.px(1, 21, gl[5])
    # Moth 2: fluttering near upper-right light spill (x=28..29, y=14..15)
    cv.px(28, 15, P["cream"][6])
    cv.px(29, 14, cw[5])
    cv.px(28, 14, gl[5])
    # Moth 3: tiny moth right against the bright fluorescent pane (x=13..14, y=19..20)
    cv.px(14, 20, nv[2])
    cv.px(13, 19, tl[4])
    cv.px(15, 19, tl[4])

    return cv.img


def make_vend_dead_ivy() -> Image.Image:
    """5. jp-j02-vend-dead-ivy (32x48): Sun-bleached abandoned machine with shattered dark glass & lush climbing ivy."""
    cv = Canvas(32, 48)
    st = P["stone"]
    cw = P["coolwhite"]
    ch = P["cha"]
    fl = P["foliage"]
    kr = P["kuro"]
    gl = P["glass"]

    draw_cabinet_base_34(
        cv,
        x0=3,
        x1=27,
        y_top=2,
        roof_h=6,
        y_bot=43,
        outline=st[0],
        roof_dark=st[2],
        roof_mid=st[4],
        roof_light=cw[3],
        roof_lip=cw[4],
        eave_shadow=st[1],
        body_dark=st[3],
        body_mid=st[5],
        body_light=cw[4],
        shadow_dark=P["asphalt"][0],
        shadow_mid=P["asphalt"][1],
    )

    # Faded sun-bleached blue stripe ghost on lower body + orange-brown rust drips
    cv.rect(4, 30, 26, 32, P["tile"][4])
    cv.hline(4, 26, 30, P["tile"][5])
    # Rust streaks from roof seams and corners
    for rx, ry0, ry1 in [(5, 10, 14), (11, 3, 6), (21, 10, 16), (25, 31, 39), (8, 39, 42)]:
        cv.vline(rx, ry0, ry1, ch[4])
        cv.px(rx, ry0, ch[3])

    # Dark shattered display window (x=5..20, y=12..29)
    cv.frame(5, 12, 20, 29, st[2])
    cv.rect(6, 13, 19, 28, kr[0])
    cv.hline(6, 19, 20, kr[1])  # broken shelf inside dark cavity
    # Dusty toppled faded cans deep inside dark cavity
    cv.rect(9, 18, 10, 19, st[2])
    cv.rect(14, 26, 16, 27, P["aka"][2])
    cv.px(11, 27, P["tile"][2])

    # Jagged broken glass shards clinging to frame corners!
    cv.bitmap(
        6,
        13,
        [
            "GGg..... ..gGG".replace(" ", "."),
            "Gg.........gG.",
            "g...........g.",
            "..............",
            "..............",
            "..............",
            "..............",
            "..............",
            "..............",
            "..............",
            "..............",
            "..............",
            "g............g",
            "Gg..g.....g.gG",
            "GGg.Gg...gGGGg",
        ],
        {"G": cw[4], "g": gl[4]},
    )

    # Rusted dead control strip (x=21..25, y=12..29)
    cv.rect(21, 12, 25, 29, st[3])
    cv.rect(22, 14, 24, 16, kr[0])
    cv.px(23, 19, kr[0])  # hollowed coin slot
    cv.vline(23, 20, 23, ch[3])  # rust drip from coin slot
    cv.px(22, 25, kr[1])
    cv.px(24, 25, kr[1])

    # Broken open dark pickup bay (x=6..19, y=34..40)
    cv.frame(6, 34, 19, 40, st[2])
    cv.rect(7, 35, 18, 39, kr[0])
    cv.hline(7, 15, 38, st[2])  # crooked jammed flap

    # LUSH CLIMBING IVY VINES (clustered 2-4px organic foliage clumps over roof, left side & right flank!)
    # Woody vine tendrils
    for vx, vy in [(4, 41), (4, 40), (5, 33), (6, 28), (7, 22), (9, 14), (13, 10), (26, 24), (26, 18)]:
        cv.px(vx, vy, P["wood"][2])

    # Roof & upper facade lush ivy mantle (x=10..28, y=1..15)
    cv.bitmap(
        10,
        1,
        [
            "...llLLL..llLL.....",
            "..lLLLLmmLLLLLLl...",
            ".dLLLLddLLLLmmLLd..",
            ".ddLLddddLLLLLLdd..",
            "..dddd..ddLLLLddd..",
            ".........dLLLddLLl.",
            "..........ddLddLLLd",
            "...........dd..dLLd",
            "..........lLL...ddd",
            ".........lLLLd..lLL",
            ".........dLLdd..dLL",
            "..........dd....ddd",
            ".................dL",
            ".................dd",
        ],
        {"L": fl[5], "l": fl[6], "m": fl[4], "d": fl[2]},
    )
    # Deep leaf pocket shadows on roof ivy
    for sx, sy in [(14, 4), (19, 5), (23, 6), (22, 9), (26, 11)]:
        cv.px(sx, sy, fl[1])

    # Left climbing ivy clusters & base weeds (x=2..11, y=19..45)
    cv.bitmap(
        2,
        19,
        [
            "..lLL.....",
            ".lLLLd....",
            ".dLLdd....",
            "..dLd.....",
            ".lLLm.....",
            "lLLLLd....",
            "dLLLdd....",
            ".ddLd.....",
            "..lLLl....",
            ".lLLLLd...",
            ".dLLLdd...",
            "..ddLml...",
            ".lLLLLLd..",
            ".dLLLLdd..",
            "..dddLd...",
            ".lLLd.....",
            "lLLLLd....",
            "dLLLdd....",
            ".ddLml....",
            ".lLLLLd...",
            "lLLLLLLl..",
            "dLLLLLLdd.",
            "ddLLLLddd.",
            ".ddddddd..",
        ],
        {"L": fl[4], "l": fl[5], "m": fl[6], "d": fl[2]},
    )
    # Right base weed tuft
    cv.bitmap(
        22,
        40,
        [
            "..lLL...",
            ".lLLLd..",
            "dLLLLdd.",
            "ddLLLddd",
        ],
        {"L": fl[4], "l": fl[5], "d": fl[2]},
    )

    return cv.img


def make_vend_tilted_rust() -> Image.Image:
    """6. jp-j02-vend-tilted-rust (32x48): Heavily rusted derelict machine leaning slightly + peeling stickers + crushed cans."""
    cv = Canvas(32, 48)
    ch = P["cha"]
    br = P["brick"]
    wd = P["wood"]
    og = P["orange"]
    st = P["straw"]
    ms = P["moss"]
    kr = P["kuro"]

    # Ground shadow & dirt/weed bed first
    cv.rect(4, 44, 29, 46, P["asphalt"][0])
    cv.rect(3, 45, 30, 46, P["asphalt"][1])

    # Subtle 1px right-leaning derelict geometry WITH unmistakable 7px 3/4 parallel roof plane!
    # Sunlit weathered ochre/rust horizontal top plane (cha[4..5]) clearly separated from darker corroded front wall (cha[2..3])
    for x in range(4, 28):
        dy = 1 if x >= 16 else 0
        cv.px(x, 2 + dy, wd[0])
        for ry in range(3, 9):
            if ry == 3 or x == 26 or ry == 8:
                c = ch[3]  # recessed roof seam
            elif ry <= 5 and x <= 21:
                c = ch[5] if (x + ry) % 4 != 0 else P["rooftile"][4]
            else:
                c = ch[4] if (x * 3 + ry) % 5 != 0 else og[2]
            cv.px(x, ry + dy, c)
        if x in (4, 27):
            cv.vline(x, 2 + dy, 24 + dy, wd[0])
        if 5 <= x <= 26:
            cv.px(x, 9 + dy, ch[6] if x < 19 else ch[5])  # crisp 1px bright front roof bevel
            cv.px(x, 10 + dy, wd[0])                      # deep 1px eave shadow under lip

    # Front vertical body: upper section (y=11..24 at x=4..27) + lower section (y=25..43 at x=3..26)
    for y in range(11, 44):
        x0 = 4 if y <= 24 else 3
        x1 = 27 if y <= 24 else 26
        cv.px(x0, y, wd[0])
        cv.px(x1, y, wd[0])
        for x in range(x0 + 1, x1):
            dy = 1 if x >= 16 else 0
            if y == 11 and dy == 1:
                continue  # keep y=11 as eave shadow on right half!
            c = ch[2]
            if x <= x0 + 2:
                c = ch[3]
            elif x >= x1 - 2:
                c = ch[1]
            if (x * 5 + y * 3) % 11 == 0:
                c = br[2]  # remnant faded maroon paint island
            elif (x * 7 + y * 2) % 9 == 0:
                c = og[2]  # bright iron-oxide rust flake
            elif (x + y * 3) % 13 == 0:
                c = wd[1]  # deep pitted rust
            cv.px(x, y, c)
    # Bottom edge
    cv.hline(3, 15, 43, wd[0])
    cv.hline(15, 26, 44, wd[0])

    # Cloudy yellowed cracked acrylic display window (tilted +1px on right half!)
    for x in range(6, 21):
        dy = 1 if x >= 15 else 0
        cv.px(x, 12 + dy, wd[1])
        cv.px(x, 27 + dy, wd[1])
        for y in range(13, 27):
            c = st[3] if (x + y) % 4 != 0 else st[2]
            if y in (19, 25):
                c = ch[2]  # rusty shelf bar
            cv.px(x, y + dy, c)
    cv.vline(6, 12, 27, wd[1])
    cv.vline(20, 13, 28, wd[1])
    # Toppled faded cans behind cloudy plastic
    cv.rect(8, 16, 9, 18, P["aka"][3])
    cv.rect(11, 17, 13, 18, P["tile"][3])
    cv.rect(16, 23, 17, 25, og[3])

    # Crooked '故障' (out-of-order) paper notice taped diagonally on window (x=9..17, y=19..23)
    cv.rect(9, 19, 16, 22, P["cream"][5])
    cv.hline(10, 17, 20, P["cream"][6])
    cv.px(11, 20, P["red"][3])
    cv.px(12, 21, P["red"][3])
    cv.px(14, 20, P["red"][3])
    cv.px(15, 21, P["red"][3])

    # Rusted control strip on right (x=22..25, y=13..28)
    cv.rect(22, 14, 25, 28, ch[2])
    cv.rect(23, 15, 24, 17, kr[0])
    cv.px(23, 20, kr[0])

    # Peeling faded stickers on lower front panel (curled white corners + 1px dark drop shadow!)
    # Yellow faded sticker (x=5..11, y=29..32)
    cv.rect(5, 29, 11, 32, P["yellow"][3])
    cv.hline(5, 9, 29, P["yellow"][4])
    cv.px(10, 31, P["white"][5])  # curled peeling corner
    cv.px(11, 32, wd[0])          # shadow under curl
    # Faded blue sticker (x=17..23, y=30..32)
    cv.rect(17, 30, 22, 32, P["blue"][3])
    cv.px(17, 30, P["white"][5])  # peeled top-left corner
    cv.px(18, 31, wd[0])

    # Dented dark pickup slot (x=6..19, y=35..40)
    cv.rect(6, 35, 14, 39, kr[0])
    cv.rect(15, 36, 19, 40, kr[0])
    cv.hline(7, 14, 39, P["steel"][2])
    cv.hline(15, 18, 40, P["steel"][2])

    # Overgrown weeds & dry grass blades hugging sunken base (y=39..46)
    cv.bitmap(
        2,
        40,
        [
            "..m.......s....m........m...",
            ".mMm..s..mM...mMm..s...mMm..",
            "mMMMm.sm.MMm.mMMMm.ms.mMMMm.",
            "dMMMdmMMdMMMdMMMMmdMMdMMMMmd",
            ".ddd..dddddddddddddddddddd..",
        ],
        {"M": ms[3], "m": ms[4], "d": P["foliage"][2], "s": st[4]},
    )

    # Crushed litter cans scattered beside the machine!
    # 1. Crumpled red cola can on left (x=0..3, y=43..45)
    cv.rect(1, 43, 3, 44, P["red"][3])
    cv.px(1, 43, P["steel"][5])
    cv.px(2, 44, P["white"][5])
    cv.hline(1, 3, 45, P["asphalt"][0])
    # 2. Crushed blue can on right (x=27..30, y=44..46)
    cv.rect(27, 44, 29, 45, P["blue"][4])
    cv.px(29, 44, P["steel"][5])
    cv.px(28, 45, P["blue"][2])
    cv.hline(27, 30, 46, P["asphalt"][0])
    # 3. Silver aluminum can in front weeds (x=11..13, y=44..45)
    cv.rect(11, 44, 13, 45, P["steel"][4])
    cv.px(12, 44, P["steel"][6])

    return cv.img


def make_vend_retro_red() -> Image.Image:
    """7. jp-j02-vend-retro-red (32x48): Vibrant crimson & white glass-bottle soda machine + opener & cap catch box."""
    cv = Canvas(32, 48)
    rd = P["red"]
    wh = P["white"]
    st = P["steel"]
    gl = P["glass"]
    gr = P["green"]
    kr = P["kuro"]

    draw_cabinet_base_34(
        cv,
        x0=3,
        x1=27,
        y_top=2,
        roof_h=6,
        y_bot=43,
        outline=rd[0],
        roof_dark=rd[1],
        roof_mid=rd[3],
        roof_light=rd[4],
        roof_lip=rd[5],
        eave_shadow=rd[0],
        body_dark=rd[1],
        body_mid=rd[3],
        body_light=rd[4],
        shadow_dark=P["asphalt"][0],
        shadow_mid=P["asphalt"][1],
    )

    # Gleaming white vintage header marquee with dynamic crimson ribbon motif (x=5..25, y=11..16)
    cv.frame(5, 11, 25, 16, st[4])
    cv.hline(5, 25, 11, st[6])
    cv.rect(6, 12, 24, 15, wh[6])
    cv.bitmap(
        7,
        12,
        [
            "..RRR....R..R..RRR.",
            ".RRRRR..RR.RR.R...R",
            "..RRR..R...R...RRR.",
        ],
        {"R": rd[3]},
    )

    # Sweeping white vintage wave stripe along right lower flank
    cv.hline(17, 26, 38, wh[6])
    cv.hline(17, 26, 39, wh[4])

    # Left Tall Narrow Glass-Bottle Dispenser Rack Window (x=5..15, y=18..40)
    cv.frame(5, 18, 15, 40, st[4])
    cv.vline(5, 18, 40, st[6])
    cv.hline(5, 15, 18, st[6])
    cv.rect(6, 19, 14, 39, gl[0])
    # 6 stacked horizontal chilled glass soda bottles behind silver dispenser gates!
    bottle_caps = [rd[4], P["yellow"][4], wh[6], P["orange"][4], rd[4], gr[5]]
    for idx, by in enumerate(range(20, 38, 3)):
        # Green-tinted glass bottle body + dark cola core + bright crown cap + chrome gate
        cv.hline(7, 12, by, gr[4])
        cv.hline(8, 11, by + 1, P["cha"][1])
        cv.px(7, by + 1, gr[3])
        cv.px(13, by, bottle_caps[idx])      # crown bottle cap
        cv.px(13, by + 1, st[5])             # bottle neck collar
        cv.hline(6, 14, by + 2, st[3])       # chrome roller gate
    # Vertical chrome pull bar handle on bottle door
    cv.vline(15, 26, 31, st[6])

    # Right Crimson Service Column: Coin bezel + Bottle Opener + Protruding Cap Catch Box (x=17..25)
    # Chrome coin plate & '100' decal (x=18..24, y=18..23)
    cv.rect(18, 18, 24, 23, st[4])
    cv.vline(18, 18, 23, st[6])
    cv.px(22, 20, kr[0])  # coin slot
    cv.rect(19, 19, 20, 20, rd[3])
    cv.px(19, 19, wh[6])
    cv.px(20, 22, st[6])  # coin return

    # Built-in Cast-Metal Bottle Opener (栓抜き) (x=19..23, y=25..28)
    cv.rect(19, 25, 23, 28, st[5])
    cv.hline(19, 23, 25, st[6])
    cv.hline(20, 22, 26, kr[0])  # opener lip shadow
    cv.px(21, 27, st[2])

    # Protruding Mini 3/4 Metal Cap Catch Box (王冠受け) (x=18..24, y=30..36)
    cv.hline(18, 24, 30, st[6])              # 3/4 top rim of catch box
    cv.hline(19, 23, 31, kr[1])              # dark open top mouth with discarded caps!
    cv.px(20, 31, rd[4])                     # discarded red cap inside
    cv.px(22, 31, P["yellow"][4])            # discarded gold cap inside
    cv.rect(18, 32, 24, 36, st[4])           # metal catch box front
    cv.vline(18, 32, 36, st[5])
    cv.vline(24, 32, 36, st[2])
    cv.hline(18, 24, 37, rd[0])              # cast shadow of protruding box on red body

    # Chrome lower bumper trim (y=41)
    cv.hline(4, 26, 41, st[5])
    cv.hline(4, 26, 42, st[2])
    return cv.img


def make_vend_drivein_row() -> Image.Image:
    """8. jp-j02-vend-drivein-row (64x48): Twin drink & snack machines flanking blue recycling bin under tin rain eave."""
    cv = Canvas(64, 48)
    st = P["steel"]
    ib = P["ibushi"]
    ch = P["cha"]
    bl = P["blue"]
    wh = P["white"]
    cc = P["concrete"]
    kr = P["kuro"]

    # Ground shadow & roadside concrete pad (x=1..61, y=43..46)
    cv.rect(3, 45, 62, 46, P["asphalt"][0])
    cv.rect(2, 46, 62, 46, P["asphalt"][1])
    cv.rect(2, 43, 60, 44, cc[4])
    cv.hline(2, 60, 43, cc[5])
    cv.hline(2, 60, 45, P["pavement"][1])

    # Steel shelter side pipe posts (x=2..3 and x=59..60, y=10..43)
    for px0 in (2, 59):
        cv.vline(px0, 10, 43, st[4])
        cv.vline(px0 + 1, 10, 43, st[1])
    # Dark sheltered back wall behind machines
    cv.rect(4, 10, 58, 42, P["pavement"][0])

    # WEATHERED CORRUGATED-TIN RAIN EAVE (x=1..61, y=1..10: 8px deep 3/4 sloped roof + 2px fascia!)
    cv.hline(2, 60, 1, st[0])
    cv.vline(1, 2, 10, st[0])
    cv.vline(61, 2, 10, st[0])
    for x in range(2, 61):
        # Vertical 3px galvanized corrugation ribs
        rib = x % 3
        c_top = ib[6] if rib == 0 else (st[4] if rib == 1 else st[3])
        c_low = st[5] if rib == 0 else (st[3] if rib == 1 else st[2])
        for y in range(2, 6):
            cv.px(x, y, c_top)
        for y in range(6, 9):
            cv.px(x, y, c_low)
    # Realistic weathered rust patches across the corrugated tin roof!
    for rx, ry, rw, rh in [(7, 4, 5, 3), (22, 2, 6, 4), (39, 5, 7, 3), (51, 3, 5, 4)]:
        for yy in range(ry, ry + rh):
            for xx in range(rx, rx + rw):
                cv.px(xx, yy, ch[4] if (xx % 3 == 0) else ch[3])
    # Front tin eave lip & gutter fascia (y=9..10) + overhang shadow (y=11)
    cv.hline(2, 60, 9, st[6])
    for x in range(2, 61):
        cv.px(x, 10, ch[3] if x in (9, 10, 24, 41, 42, 53) else st[2])
    cv.hline(4, 58, 11, kr[0])

    # --- LEFT MACHINE (x=5..24, y=12..42): Royal-Blue & White Canned/PET Drink Machine ---
    cv.frame(5, 12, 24, 42, bl[0])
    # Visible 3px recessed 3/4 cabinet top under shelter + 1px bright lip (y=12..15)
    cv.rect(6, 12, 23, 14, bl[2])
    cv.hline(6, 23, 15, bl[5])
    # Front blue & white body
    cv.rect(6, 16, 23, 41, bl[3])
    cv.vline(6, 16, 41, bl[4])
    cv.rect(6, 32, 23, 41, wh[5])
    cv.hline(6, 23, 33, bl[4])
    # Illuminated 2-row drink display (x=7..19, y=17..29)
    cv.rect(7, 17, 19, 29, wh[6])
    cv.hline(7, 19, 22, bl[4])        # cold blue tag strip
    cv.hline(14, 19, 22, P["red"][3]) # hot red tag strip
    cv.hline(7, 19, 28, bl[4])
    for idx, cx in enumerate((8, 11, 14, 17)):
        c1 = [bl[4], P["green"][4], P["orange"][4], P["red"][3]][idx]
        c2 = [P["yellow"][4], bl[3], P["teal"][4], P["cha"][3]][idx]
        cv.rect(cx, 18, cx + 1, 21, c1)
        cv.rect(cx, 24, cx + 1, 27, c2)
    # Coin strip & dark pickup flap
    cv.rect(20, 17, 22, 29, st[4])
    cv.px(21, 19, P["red"][4])
    cv.px(21, 22, kr[0])
    cv.rect(8, 35, 19, 39, kr[1])
    cv.hline(8, 19, 35, st[3])

    # --- CENTER BLUE RECYCLING CAN BIN (x=26..36, y=25..42) ---
    # 5px 3/4 hooded top (y=25..29) + front body with twin circular drop holes
    cv.hline(27, 35, 25, bl[0])
    cv.frame(26, 26, 36, 42, bl[0])
    cv.rect(27, 26, 35, 28, bl[4])
    cv.hline(27, 34, 26, bl[5])
    cv.hline(27, 35, 29, wh[5])  # crisp hood rim
    cv.rect(27, 30, 35, 41, bl[3])
    cv.vline(27, 30, 41, bl[4])
    # Twin circular can-insertion holes
    for hx in (28, 32):
        cv.rect(hx, 31, hx + 2, 33, wh[5])
        cv.px(hx + 1, 32, kr[0])
        cv.px(hx + 1, 31, kr[1])
    # White recycling label decal
    cv.rect(28, 36, 34, 39, wh[6])
    cv.px(30, 37, P["green"][4])
    cv.px(31, 38, P["green"][4])
    cv.px(32, 37, bl[4])

    # --- RIGHT MACHINE (x=38..57, y=12..42): Warm Brown/Cream & Orange Snack Showcase Machine ---
    cv.frame(38, 12, 57, 42, ch[0])
    # 3px recessed 3/4 cabinet top + 1px front bevel
    cv.rect(39, 12, 56, 14, ch[2])
    cv.hline(39, 56, 15, P["cream"][5])
    # Front body
    cv.rect(39, 16, 56, 41, P["cream"][4])
    cv.rect(39, 16, 56, 18, P["orange"][3])
    cv.hline(41, 54, 17, P["yellow"][5])
    # Wide glass snack showcase (x=40..51, y=19..33) with 3 shelves of snacks/bread/chips!
    cv.frame(40, 19, 51, 33, st[3])
    cv.rect(41, 20, 50, 32, kr[1])
    cv.hline(41, 50, 20, P["yellow"][5])  # interior top tube light
    snacks = [
        (21, [P["orange"][4], P["yellow"][4], P["pink"][4]]),
        (25, [P["cedar"][5], P["cream"][5], P["green"][4]]),
        (29, [P["red"][4], P["blue"][4], P["yellow"][4]]),
    ]
    for sy, row_cols in snacks:
        for idx, scol in enumerate(row_cols):
            sx = 41 + idx * 3
            cv.rect(sx, sy, sx + 1, sy + 2, scol)
            cv.px(sx, sy, wh[6])
        cv.hline(41, 50, sy + 3, st[3])
    # Keypad & wide push delivery bin
    cv.rect(52, 19, 55, 33, ch[2])
    cv.rect(53, 21, 54, 24, st[5])  # numeric keypad
    cv.px(53, 27, kr[0])
    cv.frame(41, 35, 53, 40, ch[1])
    cv.rect(42, 36, 52, 39, kr[0])
    cv.hline(42, 52, 36, st[4])

    return cv.img


def make_drivein_bench_ash() -> Image.Image:
    """9. jp-j02-drivein-bench-ash (48x32): Weathered green-slatted wooden bench + tall metal standing ashtray + paper cup."""
    cv = Canvas(48, 32)
    md = P["midori"]
    cd = P["cedar"]
    wd = P["wood"]
    st = P["steel"]
    wh = P["white"]
    rd = P["red"]
    kr = P["kuro"]

    # Ground contact shadows (bench + standing ashtray)
    cv.rect(3, 27, 35, 29, P["asphalt"][1])
    cv.rect(4, 27, 34, 28, P["asphalt"][0])
    cv.rect(37, 28, 46, 30, P["asphalt"][1])
    cv.rect(38, 28, 45, 29, P["asphalt"][0])

    # --- WEATHERED GREEN-SLATTED WOODEN BENCH (x=2..34, y=6..28) ---
    # 3 vertical dark-iron backrest stanchions (x=5..6, x=18, x=30..31)
    for bx in (5, 18, 30):
        cv.vline(bx, 6, 25, st[1])
        cv.px(bx, 6, st[4])
    cv.vline(6, 7, 25, st[0])
    cv.vline(31, 7, 25, st[0])

    # Two horizontal weathered green backrest slats (y=7..9 and y=11..13, x=3..33)
    for sy in (7, 11):
        cv.frame(3, sy, 33, sy + 2, md[0])
        cv.hline(4, 32, sy, md[5])
        cv.hline(4, 32, sy + 1, md[4])
        cv.hline(4, 32, sy + 2, md[2])
        # Chipped paint exposing aged cedar wood grain + iron bolt dots
        cv.hline(11, 14, sy + 1, cd[4])
        cv.px(12, sy, cd[5])
        cv.hline(23, 25, sy + 1, cd[3])
        for bolt_x in (5, 18, 30):
            cv.px(bolt_x, sy + 1, st[3])

    # DEEP 5px 3/4 HORIZONTAL SEAT PLANE (y=15..19) + 1px bright front bevel (y=20) + 1px dark apron (y=21)
    cv.frame(2, 15, 34, 21, md[0])
    # 3 distinct 3/4 wooden seat planks across the 6px top depth!
    # Rear plank (y=15..16)
    cv.hline(3, 33, 15, md[5])
    cv.hline(3, 33, 16, md[3])
    # Middle plank (y=17..18)
    cv.hline(3, 33, 17, md[1])  # plank gap
    cv.hline(3, 33, 18, md[4])
    # Front plank (y=19..20) + 1px dark underside apron (y=21)
    cv.hline(3, 33, 19, md[5])
    cv.hline(3, 33, 20, md[6])  # bright 1px front seat edge!
    cv.hline(3, 33, 21, md[1])  # seat thickness shadow
    # Weathered wood grain patches on seat where travelers sit
    cv.hline(9, 13, 16, cd[4])
    cv.hline(14, 19, 18, cd[4])
    cv.hline(10, 15, 19, cd[5])
    cv.px(21, 20, cd[5])

    # 3/4 Offset Bench Legs (rear legs end higher at y=26; front legs extend to y=28!)
    # Rear legs (darker, recessed)
    cv.rect(6, 22, 7, 26, st[1])
    cv.rect(29, 22, 30, 26, st[1])
    # Under-seat stretcher bar
    cv.hline(5, 31, 24, st[1])
    # Front legs (brighter, closer to viewer, y=22..28)
    for fx in (3, 17, 31):
        cv.vline(fx, 22, 28, st[4])
        cv.vline(fx + 1, 22, 28, st[2])
        cv.px(fx, 22, st[3])

    # EMPTY PAPER VENDING COFFEE CUP sitting on right side of bench seat (x=25..28, y=13..18)!
    cv.hline(25, 28, 13, wh[6])
    cv.hline(26, 27, 13, P["cha"][1])  # dark empty coffee-stained inner cup opening!
    cv.hline(25, 28, 14, wh[6])
    cv.hline(25, 28, 15, P["orange"][3])  # retro cup stripe
    cv.hline(25, 28, 16, rd[3])
    cv.hline(26, 27, 17, wh[5])           # tapered cup base
    cv.px(25, 17, wh[4])
    cv.px(28, 17, cw := P["coolwhite"][3])
    # Paper cup contact shadow on bench seat
    cv.hline(26, 29, 18, md[1])
    cv.px(29, 17, md[2])

    # --- TALL RETRO METAL STANDING ASHTRAY (吸殻入れ, x=36..45, y=4..28) ---
    # 5px 3/4 Elliptical Chrome Top Ash Basin (y=4..8, x=37..44)
    cv.bitmap(
        37,
        4,
        [
            ".SSSSSS.",
            "SHHHHHHS",
            "SHaBaaDS",
            "SHaaBaDS",
            ".SHHHDD.",
        ],
        {
            "S": st[1],
            "H": st[6],
            "D": st[4],
            "a": P["concrete"][3],
            "B": wh[6],  # tiny white cigarette butts in sand!
        },
    )
    cv.px(40, 6, P["orange"][4])  # cigarette filter tip

    # Cylindrical Stainless Steel Pillar Body (x=38..43, y=9..25)
    for y in range(9, 26):
        cv.px(37, y, st[0])
        cv.px(38, y, st[3])
        cv.px(39, y, st[6])  # specular cylinder highlight
        cv.px(40, y, st[5])
        cv.px(41, y, st[4])
        cv.px(42, y, st[2])
        cv.px(43, y, st[1])
        cv.px(44, y, st[0])

    # Dark side trash/butt drop slot near upper neck (y=10..11)
    cv.rect(40, 10, 42, 11, kr[0])

    # Classic Showa vermilion-red middle band with white cigarette emblem (y=14..18)
    for y in range(14, 19):
        cv.px(38, y, rd[2])
        cv.px(39, y, rd[4])
        cv.px(40, y, rd[3])
        cv.px(41, y, rd[3])
        cv.px(42, y, rd[2])
        cv.px(43, y, rd[1])
    cv.hline(39, 41, 16, wh[6])
    cv.px(42, 16, P["orange"][4])

    # Flared 3/4 Weighted Metal Base (x=36..45, y=26..28)
    cv.hline(37, 44, 26, st[5])
    cv.px(36, 27, st[0])
    cv.hline(37, 40, 27, st[6])
    cv.hline(41, 44, 27, st[3])
    cv.px(45, 27, st[0])
    cv.hline(37, 44, 28, st[1])

    return cv.img


def make_coin_seimai_booth() -> Image.Image:
    """10. jp-j02-coin-seimai-booth (64x48): Cream & emerald countryside automated coin rice-polishing kiosk ('精米')."""
    cv = Canvas(64, 48)
    cr = P["cream"]
    gr = P["green"]
    yl = P["yellow"]
    st = P["steel"]
    cw = P["coolwhite"]
    gl = P["glass"]
    cc = P["concrete"]
    wh = P["white"]
    kr = P["kuro"]

    # Ground shadow + concrete foundation sill + sliding-door step
    cv.rect(7, 45, 61, 46, P["asphalt"][0])
    cv.rect(6, 46, 62, 46, P["asphalt"][1])
    cv.rect(7, 43, 58, 44, cc[3])
    cv.hline(7, 58, 44, cc[1])
    # Concrete step in front of right sliding glass door (x=32..55, y=44..45)
    cv.rect(32, 44, 55, 45, cc[4])
    cv.hline(32, 55, 44, cc[5])
    cv.hline(32, 55, 45, cc[2])

    # --- DEEP 3/4 PREFAB ROOF (x=6..59, y=1..8) ---
    cv.frame(6, 1, 59, 8, gr[0])
    # Emerald roof coping trim around corrugated steel deck
    cv.rect(7, 2, 58, 7, gr[3])
    cv.hline(7, 58, 2, gr[4])
    cv.rect(9, 3, 56, 6, cw[3])
    for rx in range(10, 56, 4):
        cv.vline(rx, 3, 6, cw[4])
        cv.vline(rx + 2, 3, 6, st[3])
    # Low-profile 3/4 metal exhaust vent cap on left roof (x=12..19, y=2..6)
    cv.rect(12, 2, 19, 4, st[5])
    cv.hline(12, 19, 2, wh[5])
    cv.hline(12, 19, 5, st[2])
    cv.hline(13, 19, 6, st[1])

    # --- EMERALD-GREEN & CREAM 'コイン 精米' HEADER FASCIA (x=6..59, y=9..17) ---
    cv.hline(6, 59, 9, gr[5])  # 1px bright roof overhang lip
    cv.frame(6, 10, 59, 17, gr[0])
    cv.rect(7, 10, 58, 16, gr[2])
    cv.hline(7, 58, 10, gr[3])

    # Left green fascia: golden rice-ear icon + 'コイン' micro-badge (x=8..19, y=11..15)
    cv.px(9, 12, yl[5])
    cv.px(10, 13, yl[4])
    cv.px(9, 14, yl[4])
    cv.px(11, 12, yl[5])
    cv.px(10, 15, yl[3])
    # Micro 'コイン' pixel motif (x=13..19, y=12..14)
    cv.bitmap(
        13,
        12,
        [
            "##..#.#.#",
            ".#.##.#.#",
            "##..#..##",
        ],
        {"#": wh[6]},
    )

    # Center Cream Signboard with bold legible 7px Kanji '精米' (x=20..46, y=9..17)
    cv.frame(20, 9, 46, 17, yl[4])
    cv.rect(21, 10, 45, 16, cr[6])
    # Crisp 9x7 '精' (3w 米-radical + 1px gap + 5w 青) + 2px space + 7x7 '米' = 18px wide at x=24..41!
    cv.bitmap(
        24,
        10,
        [
            ".#....#.... ...#...".replace(" ", ""),
            ".#..#####.. .#.#.#.".replace(" ", ""),
            "###...#.... ..###..".replace(" ", ""),
            ".#..#####.. #######".replace(" ", ""),
            "#.#..###... ..###..".replace(" ", ""),
            ".#...#.#... .#.#.#.".replace(" ", ""),
            "#.#..#.#... #..#..#".replace(" ", ""),
        ],
        {"#": gr[1]},
    )

    # Right emerald fascia: '無人 24h' yellow/white badge (x=47..57, y=11..15)
    cv.rect(48, 11, 56, 15, gr[3])
    cv.bitmap(
        49,
        12,
        [
            "##.#.#.",
            ".#.###.",
            "##...#.",
        ],
        {"#": yl[5]},
    )

    # --- CREAM PREFAB KIOSK FRONT FACADE (x=7..58, y=18..42) ---
    cv.frame(7, 18, 58, 42, P["cha"][1])
    cv.hline(8, 57, 18, cr[2])  # 1px eave shadow under header signboard
    cv.rect(8, 19, 57, 41, cr[5])
    # Vertical prefab panel seams
    for sx in (14, 20, 26, 31, 55):
        cv.vline(sx, 19, 37, cr[3])
        cv.vline(sx + 1, 19, 37, cr[6])

    # Crisp emerald-green & yellow lower prefab stripe (y=38..41)
    cv.rect(8, 38, 32, 41, gr[3])
    cv.hline(8, 32, 38, yl[4])
    cv.hline(8, 32, 41, gr[1])
    cv.rect(55, 38, 57, 41, gr[3])
    cv.hline(55, 57, 38, yl[4])

    # Left Wall Instructional Chart Sign ('白米・上白・無洗米' x=10..29, y=20..31)
    cv.frame(10, 20, 29, 31, gr[2])
    cv.rect(11, 21, 28, 30, wh[6])
    cv.rect(11, 21, 28, 23, gr[3])
    cv.hline(13, 26, 22, wh[6])
    # 3 color-coded rice-polishing step blocks on chart
    cv.rect(12, 25, 16, 28, yl[4])
    cv.rect(18, 25, 22, 28, P["orange"][4])
    cv.rect(24, 25, 27, 28, gr[4])
    cv.hline(12, 27, 29, st[4])

    # Stainless bran exhaust louver vent (x=11..20, y=33..36) + conduit box (x=24..28, y=33..36)
    cv.frame(11, 33, 20, 36, st[2])
    cv.hline(12, 19, 34, st[5])
    cv.hline(12, 19, 35, st[3])
    cv.rect(24, 33, 28, 36, st[4])
    cv.frame(24, 33, 28, 36, st[2])
    cv.vline(26, 19, 33, st[4])  # conduit pipe

    # Plump 30kg Kraft-Paper Brown-Rice Sack (玄米袋) on small wooden pallet at left base (x=1..8, y=35..45)
    cv.rect(1, 43, 8, 44, P["wood"][3])
    cv.hline(1, 8, 43, P["cedar"][5])
    cv.bitmap(
        2,
        35,
        [
            ".sssss.",
            "sSSSSds",
            "sSgggds",
            "sSSSSds",
            "sSSrrds",
            "sSSSSds",
            "sSdddds",
            ".ddddd.",
        ],
        {
            "s": P["wood"][2],
            "S": P["straw"][4],
            "d": P["straw"][2],
            "g": gr[3],
            "r": P["red"][3],
        },
    )

    # --- RIGHT ALUMINUM SLIDING GLASS DOOR (x=33..54, y=19..42) ---
    cv.frame(33, 19, 54, 42, st[2])
    cv.frame(34, 20, 53, 41, st[5])
    # Warm brightly-lit interior visible behind glass panes (left pane x=35..43, right pane x=45..52)
    cv.rect(35, 21, 52, 40, cr[4])
    cv.hline(35, 52, 21, yl[5])          # bright ceiling fluorescent fixture
    cv.rect(35, 36, 52, 40, P["stone"][2])  # interior concrete floor

    # Automated Green & Cream Rice-Polishing Hopper Machine inside booth!
    # Green trapezoidal grain hopper funnel (x=36..42, y=24..29)
    cv.hline(36, 42, 24, gr[4])
    cv.hline(36, 42, 25, gr[3])
    cv.hline(37, 41, 26, gr[3])
    cv.hline(37, 41, 27, gr[2])
    cv.hline(38, 40, 28, gr[2])
    # Machine lower cream body & silver rice discharge chute (x=36..50, y=29..38)
    cv.rect(36, 29, 50, 38, cr[5])
    cv.hline(36, 50, 29, gr[3])
    cv.rect(38, 33, 41, 36, st[4])       # silver polished-rice spout
    cv.rect(38, 36, 41, 38, wh[6])       # white rice bag receiving rice
    # Right control console inside with coin slot & glowing grade buttons (x=46..50, y=25..33)
    cv.rect(46, 25, 50, 34, gr[2])
    cv.px(47, 26, P["red"][4])
    cv.px(49, 26, yl[5])
    cv.rect(47, 28, 49, 30, wh[6])

    # Subtle glass tint & crisp diagonal reflection streaks across sliding glass panes
    for gx, gy in [(36, 23), (37, 22), (36, 26), (37, 25), (38, 24), (47, 23), (48, 22), (47, 33), (48, 32), (49, 31)]:
        cv.px(gx, gy, gl[6])
    for gx, gy in [(35, 39), (36, 39), (51, 39), (52, 39), (52, 38)]:
        cv.px(gx, gy, gl[3])

    # Center vertical aluminum sliding-door meeting stile & door handle!
    cv.vline(43, 20, 41, st[5])
    cv.vline(44, 20, 41, st[2])
    # Door latch handle on left sliding leaf
    cv.vline(35, 29, 32, st[6])
    cv.px(36, 30, kr[1])

    return cv.img


SPRITES: list[tuple[str, int, int, callable]] = [
    ("jp-j02-vend-udon-retro", 32, 48, make_vend_udon_retro),
    ("jp-j02-vend-toast-retro", 32, 48, make_vend_toast_retro),
    ("jp-j02-vend-ramen-cup", 32, 48, make_vend_ramen_cup),
    ("jp-j02-vend-night-glow", 32, 48, make_vend_night_glow),
    ("jp-j02-vend-dead-ivy", 32, 48, make_vend_dead_ivy),
    ("jp-j02-vend-tilted-rust", 32, 48, make_vend_tilted_rust),
    ("jp-j02-vend-retro-red", 32, 48, make_vend_retro_red),
    ("jp-j02-vend-drivein-row", 64, 48, make_vend_drivein_row),
    ("jp-j02-drivein-bench-ash", 48, 32, make_drivein_bench_ash),
    ("jp-j02-coin-seimai-booth", 64, 48, make_coin_seimai_booth),
]


def verify_image(name: str, img: Image.Image, exp_w: int, exp_h: int) -> None:
    assert img.size == (exp_w, exp_h), f"{name}: size {img.size} != {(exp_w, exp_h)}"
    pv = 0
    av = 0
    pure_black = 0
    raw = img.tobytes()
    for i in range(0, len(raw), 4):
        r, g, b, a = raw[i], raw[i + 1], raw[i + 2], raw[i + 3]
        if a == 0:
            continue
        if a != 255:
            av += 1
        if (r, g, b) == (0, 0, 0):
            pure_black += 1
        if (r, g, b) not in ALLOWED_RGB:
            pv += 1
    assert pv == 0 and av == 0 and pure_black == 0, (
        f"{name}: pv={pv}, av={av}, pure_black={pure_black}"
    )


def build_preview_4x(generated: list[tuple[str, Image.Image]]) -> None:
    """Renders a clean labeled 4x nearest-neighbor QA contact sheet on neutral dark slate."""
    cols = 4
    rows = (len(generated) + cols - 1) // cols
    cell_w = 300
    cell_h = 260
    pad = 16
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = 52 + rows * cell_h + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "J02 j02_b08 — Retro Roadside Vending Machines, Drive-In & Coin Seimai (4x Nearest QA)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, img) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = 52 + row * cell_h

        # Card background with checkerboard tile grid at 4x (64px = 16px*4)
        draw.rectangle([cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6], fill=(46, 49, 62, 255), outline=(76, 80, 98, 255))
        up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        ux = cx0 + (cell_w - up.width) // 2
        uy = cy0 + 18 + (196 - up.height) // 2

        # Subtle 16px-grid (64px @ 4x) backdrop behind sprite
        for gy in range(0, up.height, 64):
            for gx in range(0, up.width, 64):
                shade = (56, 60, 74, 255) if ((gx // 64 + gy // 64) % 2 == 0) else (50, 54, 68, 255)
                draw.rectangle(
                    [ux + gx, uy + gy, min(ux + up.width - 1, ux + gx + 63), min(uy + up.height - 1, uy + gy + 63)],
                    fill=shade,
                )

        sheet.alpha_composite(up, (ux, uy))
        # Also include actual 1x thumbnail top-right of each cell for 1x readability check!
        sheet.alpha_composite(img, (cx0 + cell_w - img.width - 14, cy0 + 12))

        label = f"{idx + 1}. {name} ({img.width}x{img.height})"
        draw.text((cx0 + 12, cy0 + cell_h - 26), label, fill=(220, 226, 236, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    generated: list[tuple[str, Image.Image]] = []
    for name, w, h, fn in SPRITES:
        img = fn()
        verify_image(name, img, w, h)
        out_path = PIECES_DIR / f"{name}.png"
        img.save(out_path)
        generated.append((name, img))
        print(f"OK  {name}.png  ({w}x{h})")

    build_preview_4x(generated)
    print(f"Saved 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
