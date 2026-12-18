#!/usr/bin/env python3
"""Gold-standard pixel-art generator for Micro-Batch jp_city-b14 (10 items).

Every sprite is hand-authored at the pixel level using locked colors from
harness/object-gen-v2/palettes/fable-city.json with strict Form-Class
3/4 orthographic perspective, top-left lighting, binary alpha, and 0 pure black.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/ogv2-cull-remake/gold-v2/jp_city/batches/jp_city-b14_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in ramp {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
T = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), T)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


def make_pb_scale() -> None:
    """1. jp-in-pb-scale (16x32): Vintage bathhouse dial bathroom scale."""
    c = Canvas(16, 32)
    ink0, ink1 = P["kuro"][0], P["kuro"][1]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    rd = P["red"]
    asph = P["asphalt"]

    # Grounded shadow under base platform
    c.hline(3, 13, 30, ink0)
    c.set(14, 29, ink0)

    # White scale platform base (3/4 view: y=21..29, 6px parallel top face y=21..26)
    c.hline(3, 12, 20, ink0)
    for y in range(21, 29):
        c.set(2, y, ink0)
        c.set(13, y, ink0)
    c.hline(2, 13, 29, ink0)

    # Platform top face (enameled white + inset ribbed dark rubber footpads)
    c.rect(3, 21, 12, 26, cw[4])
    c.hline(3, 11, 21, wh[5])
    c.vline(3, 21, 26, wh[6])
    c.vline(12, 21, 26, cw[2])
    # Non-slip ribbed foot mat (left & right rubber pads with center divider)
    c.rect(4, 22, 11, 25, asph[2])
    c.hline(4, 11, 22, asph[1])
    c.hline(4, 11, 24, asph[1])
    c.vline(7, 22, 25, wh[5])  # center enameled divider strip
    c.vline(8, 22, 25, cw[3])
    # Bright front bevel lip (y=27) & shaded vertical front skirt (y=28)
    c.hline(3, 11, 27, wh[6])
    c.set(12, 27, cw[4])
    c.hline(3, 9, 28, cw[3])
    c.hline(10, 12, 28, cw[1])
    c.set(3, 28, wh[5])

    # Dark cast-iron column rising from rear of platform (x=6..9, y=14..22)
    c.rect(6, 15, 9, 21, ink1)
    c.vline(6, 15, 21, ink0)
    c.vline(7, 15, 21, st[3])
    c.vline(8, 15, 21, st[1])
    c.vline(9, 15, 21, ink0)
    c.hline(6, 10, 22, asph[0])
    c.set(10, 21, cw[2])

    # Outlined chrome zero-adjust knob at top center (x=6..9, y=0..1)
    c.hline(7, 8, 0, ink0)
    c.set(6, 1, ink0)
    c.set(7, 1, st[6])
    c.set(8, 1, st[3])
    c.set(9, 1, ink0)

    # Round vintage dial head with 3/4 cylindrical top rim (x=2..13, y=2..14)
    c.hline(5, 10, 2, ink0)
    c.set(4, 3, ink0)
    c.set(11, 3, ink0)
    c.hline(5, 8, 3, st[6])   # bright top-left chrome bezel
    c.hline(9, 10, 3, st[4])
    c.set(3, 4, ink0)
    c.set(4, 4, st[5])
    c.hline(5, 10, 4, st[2])  # inner bezel step above dial face
    c.set(11, 4, st[3])
    c.set(12, 4, ink0)

    for y in range(5, 12):
        c.set(2, y, ink0)
        c.set(13, y, ink0)
    c.set(3, 12, ink0)
    c.set(12, 12, ink0)
    c.hline(4, 11, 13, ink0)
    c.hline(5, 10, 14, ink0)

    # Side & lower chrome casing rim
    c.vline(3, 5, 8, st[5])
    c.vline(3, 9, 11, st[3])
    c.vline(12, 5, 8, st[2])
    c.vline(12, 9, 11, st[1])
    c.hline(4, 7, 12, st[2])
    c.hline(8, 11, 12, st[1])
    c.hline(5, 10, 13, ink1)

    # Round cream-white dial face (x=4..11, y=5..11)
    c.rect(4, 5, 11, 11, cr[6])
    c.hline(5, 10, 5, cw[4])   # top inner shadow cast by bezel
    c.set(4, 5, st[4])
    c.set(11, 5, st[2])
    c.set(4, 11, st[2])
    c.set(11, 11, st[1])
    # Subtle glass sheen on top-left of dial
    c.set(5, 6, wh[6])
    c.set(6, 6, wh[6])
    c.set(5, 7, wh[6])

    # Perimeter tick dots ONLY around outer dial edge (NO cross/plus sign!)
    c.set(7, 6, cw[1])
    c.set(5, 8, cw[1])
    c.set(10, 8, cw[1])
    c.set(5, 10, cw[1])
    c.set(10, 10, cw[1])
    c.set(8, 11, cw[2])

    # Dark needle from center hub (7,9) pointing diagonally up-right, red dot ONLY at tip (9,6)
    c.set(7, 9, ink0)
    c.set(8, 8, ink0)
    c.set(9, 7, ink0)
    c.set(9, 6, rd[3])

    c.save("jp-in-pb-scale")


def make_pb_scale_height() -> None:
    """2. jp-in-pb-scale-height (16x32): Clinic height & weight scale."""
    c = Canvas(16, 32)
    ink0 = P["kuro"][0]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    tl = P["tile"]
    gl = P["glass"]
    rd = P["red"]

    # Floor shadow
    c.hline(3, 13, 30, ink0)
    c.set(14, 29, ink0)

    # White scale base platform (x=2..13, y=22..29, 5px top face y=22..26)
    c.hline(3, 12, 21, ink0)
    for y in range(22, 29):
        c.set(2, y, ink0)
        c.set(13, y, ink0)
    c.hline(2, 13, 29, ink0)

    c.rect(3, 22, 12, 26, cw[4])
    c.hline(3, 11, 22, wh[5])
    c.vline(3, 22, 26, wh[6])
    c.vline(12, 22, 26, cw[2])

    # Clinic blue-slate non-slip foot mat on top surface
    c.rect(4, 23, 11, 26, tl[2])
    c.hline(4, 11, 23, tl[3])
    c.vline(7, 23, 26, tl[1])
    # Bright front bevel lip (y=27) & front vertical skirt (y=28)
    c.hline(3, 11, 27, wh[6])
    c.set(12, 27, cw[3])
    c.hline(3, 9, 28, cw[3])
    c.hline(10, 12, 28, cw[1])

    # Graduated vertical height pillar (x=6..10, y=7..23)
    for y in range(7, 24):
        c.set(6, y, ink0)
        c.set(7, y, wh[6])     # left lit column edge
        c.set(8, y, cw[4])     # ruler face
        c.set(9, y, cw[2])     # right shaded face
        c.set(10, y, ink0)
    # Bolted base gusset on platform
    c.set(6, 23, cw[3])
    c.hline(7, 9, 23, cw[1])
    c.set(10, 23, tl[0])
    c.set(6, 22, ink0)

    # Measurement tick marks along pillar
    for ty in (8, 10, 15, 17, 19, 21):
        c.set(8, ty, st[1])

    # Red sliding height-bar stopper (3/4 volume: 2px top face y=11..12 + 1px front lip y=13)
    c.hline(3, 10, 10, ink0)
    for y in range(11, 14):
        c.set(2, y, ink0)
    c.hline(3, 9, 11, rd[5])   # top-rear bright edge
    c.hline(3, 9, 12, rd[4])   # top-front bevel
    c.set(9, 11, rd[3])
    c.hline(3, 9, 13, rd[2])   # vertical front face of red slider arm
    c.set(10, 11, rd[3])       # wrap clamp around pillar
    c.set(10, 12, rd[2])
    c.set(10, 13, ink0)
    c.hline(3, 9, 14, ink0)
    c.hline(7, 9, 14, cw[0])   # cast shadow onto pillar below slider

    # Top compact display head box (x=4..12, y=1..7) with 2px 3/4 top plane + lip
    c.hline(5, 11, 1, ink0)
    for y in range(2, 7):
        c.set(4, y, ink0)
        c.set(12, y, ink0)
    c.hline(4, 12, 7, ink0)
    c.hline(5, 10, 2, cw[4])   # 3/4 top plane
    c.set(11, 2, cw[3])
    c.hline(5, 10, 3, wh[6])   # top-front bevel lip
    c.set(11, 3, cw[3])
    # Recessed small dark display window (x=5..10, y=4..6)
    c.rect(5, 4, 10, 6, gl[0])
    c.vline(11, 4, 6, cw[2])
    c.hline(5, 10, 6, cw[2])
    # Subtle readout indicator dots (no numbers)
    c.set(6, 5, gl[5])
    c.set(8, 5, P["teal"][4])
    c.set(9, 5, P["teal"][3])

    c.save("jp-in-pb-scale-height")


def make_pb_water_dispenser() -> None:
    """3. jp-in-pb-water-dispenser (16x32): Bottled hot/cold water dispenser."""
    c = Canvas(16, 32)
    ink0 = P["kuro"][0]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    bl = P["blue"]
    gl = P["glass"]
    rd = P["red"]
    gr = P["green"]

    # Grounded shadow
    c.hline(3, 13, 30, ink0)
    c.set(14, 29, ink0)

    # Inverted large blue polycarbonate water jug on top (x=3..12, y=1..11)
    c.hline(5, 10, 1, ink0)
    c.set(4, 2, ink0)
    c.set(11, 2, ink0)
    c.hline(5, 7, 2, gl[6])    # top dome bright specular
    c.hline(8, 10, 2, gl[4])
    for y in range(3, 10):
        c.set(3, y, ink0)
        c.set(12, y, ink0)
    # Air pocket & water meniscus ellipse at y=3..4
    c.set(4, 3, gl[6])
    c.hline(5, 8, 3, gl[5])
    c.hline(9, 10, 3, bl[4])
    c.set(11, 3, bl[3])
    c.set(4, 4, gl[6])
    c.hline(5, 9, 4, bl[5])    # water surface
    c.hline(10, 11, 4, bl[3])

    # Jug cylindrical water body (y=5..9) with moulded structural ribs at y=6, y=8
    for y in range(5, 10):
        if y in (6, 8):
            c.set(4, y, gl[6])
            c.set(5, y, gl[5])
            c.set(6, y, bl[5])
            c.set(7, y, bl[4])
            c.set(8, y, bl[4])
            c.set(9, y, bl[3])
            c.set(10, y, bl[2])
            c.set(11, y, bl[1])
        else:
            c.set(4, y, gl[5])
            c.set(5, y, bl[4])
            c.set(6, y, bl[4])
            c.set(7, y, bl[3])
            c.set(8, y, bl[3])
            c.set(9, y, bl[2])
            c.set(10, y, bl[2])
            c.set(11, y, bl[1])
    # Tiny air bubbles inside jug
    c.set(7, 7, gl[6])
    c.set(6, 5, gl[6])

    # Tapering bottle shoulder & neck seated into white collar (y=10..11)
    c.set(4, 10, ink0)
    c.set(5, 10, gl[5])
    c.hline(6, 8, 10, bl[4])
    c.hline(9, 10, 10, bl[2])
    c.set(11, 10, ink0)
    c.set(6, 11, gl[4])
    c.set(7, 11, bl[3])
    c.set(8, 11, bl[2])
    c.set(9, 11, bl[1])

    # White dispenser cabinet body (x=2..13, y=11..29)
    # 3/4 top shoulder platform around bottle neck (y=11..14, 4px deep)
    c.set(3, 11, ink0)
    c.hline(4, 5, 11, cw[4])
    c.hline(10, 11, 11, cw[3])
    c.set(12, 11, ink0)
    for y in range(12, 29):
        c.set(2, y, ink0)
        c.set(13, y, ink0)
    c.hline(2, 13, 29, ink0)

    c.rect(3, 12, 12, 14, cw[4])
    c.vline(3, 12, 14, wh[6])
    c.vline(12, 12, 14, cw[2])
    # Bottle receiver collar ring
    c.hline(6, 9, 12, cw[2])
    c.hline(6, 9, 13, cw[3])
    # Bright 3/4 front top lip (y=14)
    c.hline(3, 11, 14, wh[6])
    c.set(12, 14, cw[3])

    # Upper fascia strip (y=15) with tiny hot/cold indicator LED dots (no text!)
    c.hline(3, 11, 15, wh[5])
    c.set(12, 15, cw[2])
    c.set(5, 15, rd[4])        # tiny hot LED
    c.set(10, 15, gr[4])       # tiny cold ready LED

    # Side cabinet walls flanking recessed tap bay (y=16..22)
    c.vline(3, 16, 22, wh[6])
    c.vline(12, 16, 22, cw[2])

    # Recessed dispensing alcove (x=4..11, y=16..20)
    c.rect(4, 16, 11, 20, cw[1])
    c.hline(4, 11, 16, cw[0])

    # Two distinct push-taps: Left = RED (hot), Right = BLUE (cold)
    # Left red hot tap (x=5..6, y=17..19)
    c.set(5, 17, rd[5])
    c.set(6, 17, rd[4])
    c.set(5, 18, rd[3])
    c.set(6, 18, rd[2])
    c.set(5, 19, st[5])        # nozzle tip
    # Right blue cold tap (x=9..10, y=17..19)
    c.set(9, 17, bl[5])
    c.set(10, 17, bl[4])
    c.set(9, 18, bl[3])
    c.set(10, 18, bl[2])
    c.set(10, 19, st[5])       # nozzle tip

    # Protruding cup rest / drip tray shelf (컵 받침: x=3..12, y=21..22)
    c.hline(4, 11, 21, st[5])  # metallic grate top
    for gx in (5, 7, 9, 11):
        c.set(gx, 21, st[1])   # crisp grate drainage slots
    c.hline(3, 11, 22, wh[6])  # tray front lip
    c.set(12, 22, cw[3])

    # Lower white front cabinet panel (x=3..12, y=23..28)
    c.rect(3, 23, 12, 28, wh[5])
    c.hline(4, 11, 23, cw[2])  # cast shadow directly under protruding drip tray!
    c.vline(3, 23, 28, wh[6])
    c.vline(11, 24, 28, cw[3])
    c.vline(12, 23, 28, cw[2])
    c.hline(4, 11, 24, cw[4])  # lower service door seam
    c.hline(3, 12, 28, cw[2])  # base plinth

    c.save("jp-in-pb-water-dispenser")


def make_pb_waiting_sofa_n() -> None:
    """4. jp-in-pb-waiting-sofa-n (48x32): 3-seater pale blue-gray vinyl sofa (North-facing)."""
    c = Canvas(48, 32)
    ink0, ink1 = P["kuro"][0], P["kuro"][1]
    tl = P["tile"]
    cw = P["coolwhite"]
    st = P["steel"]

    # North-facing 3-seater clinic vinyl sofa:
    # Sitters face North (up). Tall padded backrest stands on South (y=12..25), hiding seats,
    # while a 3px north edge of the 3 padded cushions peeks ahead at y=9..11,
    # framed by sculpted low side bolsters (x=2..4, x=43..45) and 4 clean steel legs!

    bays = ((4, 15), (17, 30), (32, 43))

    # 1) North peeking seat front (x=4..43, y=9..11)
    for bx0, bx1 in bays:
        c.hline(bx0, bx1, 8, ink0)
        c.hline(bx0, bx1, 9, tl[5])    # north seat front roll catching light
        c.hline(bx0, bx1, 10, tl[4])   # seat top plane
        c.hline(bx0, bx1, 11, tl[2])   # deep crease shadow behind backrest
        c.set(bx0, 9, tl[6])
        c.set(bx1, 10, tl[3])
    for sx in (16, 31):
        c.set(sx, 9, ink0)
        c.set(sx, 10, tl[2])
        c.set(sx, 11, tl[1])

    # 2) Low side armrests / side bolsters (x=2..4 and x=43..45, y=10..25)
    c.hline(2, 3, 9, ink0)
    c.hline(44, 45, 9, ink0)
    for y in range(10, 26):
        c.set(1, y, ink0)
        c.set(46, y, ink0)
    # Left bolster (lit from top-left)
    c.hline(2, 3, 10, tl[6])
    c.hline(2, 3, 11, tl[5])
    c.hline(2, 3, 12, cw[5])
    for y in range(13, 25):
        c.set(2, y, tl[5] if y < 21 else tl[4])
        c.set(3, y, tl[4] if y < 21 else tl[3])
    # Right bolster (shaded)
    c.hline(44, 45, 10, tl[5])
    c.hline(44, 45, 11, tl[4])
    c.hline(44, 45, 12, tl[5])
    for y in range(13, 25):
        c.set(44, y, tl[3] if y < 21 else tl[2])
        c.set(45, y, tl[2] if y < 21 else tl[1])

    # 3) Thick 3/4 Backrest Top Roll (x=4..43, y=12..16 -> 5px deep plush top crest!)
    for bx0, bx1 in bays:
        c.hline(bx0, bx1, 12, tl[5])   # north curve of backrest crown
        c.hline(bx0, bx1, 13, cw[5])   # bright plush top highlight
        c.hline(bx0, bx1, 14, tl[6])   # wide parallel top surface
        c.hline(bx0, bx1, 15, tl[5])   # parallel top surface
        c.hline(bx0, bx1, 16, tl[6])   # south-top bevel catching overhead light
        # Rounded cushion shoulder corners at each bay end
        c.set(bx0, 12, tl[4])
        c.set(bx1, 12, tl[4])
        c.set(bx0, 13, cw[5])
        c.set(bx1, 16, tl[4])

    # Soft tufted cushion seams across backrest top (x=16, 31)
    for sx in (16, 31):
        c.set(sx, 12, tl[2])
        c.set(sx, 13, tl[4])
        c.set(sx, 14, tl[4])
        c.set(sx, 15, tl[3])
        c.set(sx, 16, tl[3])

    # 4) Smooth Upholstered Backrest Rear Face (등받이 뒷면: y=17..25)
    for bx0, bx1 in bays:
        w_bay = bx1 - bx0
        for y in range(17, 25):
            dy = y - 17  # 0..7
            for x in range(bx0, bx1 + 1):
                dx = x - bx0  # 0..w_bay
                # Diagonal smooth upholstery gradient (top-left light -> bottom-right shade)
                score = dy * 2 + (dx * 5) // w_bay
                if score <= 4:
                    col = tl[5]
                elif score <= 9:
                    col = tl[4]
                elif score <= 14:
                    col = cw[2]
                else:
                    col = tl[3]
                c.set(x, y, col)
            # Subtle taut vinyl edge highlight on left of cushion, seam shadow on right
            if y <= 22:
                c.set(bx0, y, tl[5])
            c.set(bx1, y, tl[2])
        # Soft diagonal vinyl tension sheen near upper-left of each cushion
        c.set(bx0 + 2, 18, tl[6])
        c.set(bx0 + 3, 18, tl[5])
        c.set(bx0 + 1, 19, tl[6])

    # Tailored vertical piping seams between 3 cushions
    for sx in (16, 31):
        c.vline(sx, 17, 25, tl[2])
        c.set(sx, 24, tl[1])
        c.set(sx, 25, tl[1])

    # Lower upholstered welt & dark steel base rail (y=25..27)
    c.hline(2, 45, 25, tl[2])
    c.hline(1, 46, 26, st[2])
    c.hline(2, 20, 26, st[3])
    c.set(1, 26, ink0)
    c.set(46, 26, ink0)
    c.hline(1, 46, 27, ink0)

    # 5) Four short chrome/steel legs with individual grounded shadows (NO hollow closed wire!)
    leg_spans = ((3, 5), (15, 17), (30, 32), (42, 44))
    for lx0, lx1 in leg_spans:
        for y in range(28, 30):
            c.set(lx0 - 1, y, ink0)
            c.set(lx0, y, st[6])
            c.set(lx0 + 1, y, st[4])
            c.set(lx1, y, st[2])
            c.set(lx1 + 1, y, ink0)
        c.hline(lx0 - 1, lx1 + 1, 30, ink0)  # grounded foot shadow pad
        c.set(lx1 + 2, 30, ink1)

    c.save("jp-in-pb-waiting-sofa-n")


def make_po_parcel_scale() -> None:
    """5. jp-in-po-parcel-scale (16x32): Post-office parcel scale counter segment."""
    c = Canvas(16, 32)
    ink0, ink1 = P["kuro"][0], P["kuro"][1]
    st = P["steel"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    rd = P["red"]
    gr = P["green"]

    # 1-tile post-office service counter unit (x=0..15, y=13..30) with crisp dark side
    # outlines so it looks complete standalone AND forms clean module joints in a counter row.

    # Counter top (y=13..20: 8px deep parallel 3/4 counter top!)
    c.hline(0, 15, 13, ink0)
    for y in range(14, 30):
        c.set(0, y, ink0)
        c.set(15, y, ink0)
    c.hline(0, 15, 30, ink0)

    c.rect(1, 14, 14, 19, cr[5])
    c.hline(1, 14, 14, cr[6])
    c.vline(1, 14, 19, cr[6])
    c.vline(14, 14, 19, cr[3])
    # Warm oak front bumper lip (y=20)
    c.hline(1, 13, 20, cd[6])
    c.set(14, 20, cd[4])

    # Counter front cabinet wall (y=21..29)
    # Post-office crimson accent stripe under counter lip (y=21..22)
    c.hline(1, 14, 21, rd[2])
    c.hline(1, 13, 22, rd[4])
    c.set(14, 22, rd[2])
    # Warm cream lower cabinet with subtle recessed architectural panel (y=23..28)
    c.rect(1, 23, 14, 28, cr[4])
    c.hline(1, 14, 23, cr[3])
    c.vline(1, 24, 28, cr[5])
    c.vline(14, 23, 28, cr[2])
    c.rect(3, 25, 12, 27, cr[3])
    c.hline(3, 12, 27, cr[5])
    c.hline(1, 14, 28, cr[2])
    # Recessed dark toe-kick (y=29)
    c.hline(1, 14, 29, ink1)

    # Wide brushed-silver stainless parcel weighing pan (x=2..12, y=11..18)
    c.hline(3, 11, 10, ink0)
    for y in range(11, 18):
        c.set(2, y, ink0)
        c.set(12, y, ink0)
    c.hline(2, 12, 18, ink0)
    # 5px deep parallel stainless top surface (y=11..15)
    c.rect(3, 11, 11, 15, st[5])
    c.hline(3, 10, 11, st[6])
    c.vline(3, 11, 15, st[6])
    # Brushed diagonal metallic sheen
    c.set(5, 12, st[6])
    c.set(6, 12, st[6])
    c.set(4, 13, st[6])
    c.set(5, 13, st[6])
    c.set(8, 13, st[4])
    c.set(9, 14, st[4])
    c.set(10, 14, st[4])
    c.vline(11, 11, 15, st[4])
    # Corner scale rivets
    c.set(3, 12, st[3])
    c.set(10, 12, st[3])
    c.set(3, 15, st[3])
    c.set(10, 15, st[3])
    # 1px front stainless lip (y=16) + 1px dark scale mechanism gap (y=17)
    c.hline(3, 10, 16, st[6])
    c.set(11, 16, st[3])
    c.hline(3, 11, 17, st[2])
    # Cast shadow of scale onto counter top
    c.vline(13, 14, 18, cr[3])
    c.hline(3, 13, 19, cr[3])

    # Small dark digital weight display head on rear-right bracket (x=9..14, y=6..12)
    c.set(11, 12, st[3])
    c.set(12, 12, st[1])
    c.set(13, 12, ink0)
    c.hline(10, 13, 6, ink0)
    c.set(9, 7, ink0)
    c.hline(10, 12, 7, st[5])  # 3/4 top rim
    c.set(13, 7, st[3])
    c.set(14, 7, ink0)
    for y in range(8, 11):
        c.set(9, y, ink0)
        c.set(14, y, ink0)
    c.hline(9, 14, 11, ink0)
    # Dark screen window (x=10..13, y=8..10) with glowing green dot ONLY (no numbers!)
    c.rect(10, 8, 13, 10, ink0)
    c.hline(10, 13, 8, ink1)
    c.set(11, 9, gr[5])
    c.set(12, 9, gr[3])

    c.save("jp-in-po-parcel-scale")


def make_po_ticket_machine() -> None:
    """6. jp-in-po-ticket-machine (16x32): Post-office queue ticket dispenser on pedestal."""
    c = Canvas(16, 32)
    ink0 = P["kuro"][0]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    rd = P["red"]
    bl = P["blue"]
    gr = P["green"]
    yl = P["orange"]

    # Floor shadow
    c.hline(3, 13, 30, ink0)
    c.set(14, 29, ink0)

    # Weighted pedestal stand base plate (x=2..13, y=26..29) in 3/4 view
    c.hline(3, 12, 25, ink0)
    for y in range(26, 29):
        c.set(2, y, ink0)
        c.set(13, y, ink0)
    c.hline(2, 13, 29, ink0)
    c.hline(3, 12, 26, st[4])
    c.hline(3, 11, 27, st[5])  # base top front highlight
    c.set(12, 27, st[3])
    c.hline(3, 10, 28, st[2])  # base vertical front edge
    c.hline(11, 12, 28, st[1])

    # Pedestal vertical post (x=5..10, y=21..26)
    for y in range(21, 27):
        c.set(5, y, ink0)
        c.set(6, y, wh[5])
        c.set(7, y, cw[4])
        c.set(8, y, cw[2])
        c.set(9, y, st[2])
        c.set(10, y, ink0)
    c.hline(6, 9, 21, st[2])   # shadow under terminal head

    # Ticket machine body (x=2..13, y=4..20)
    c.hline(3, 12, 3, ink0)
    for y in range(4, 21):
        c.set(2, y, ink0)
        c.set(13, y, ink0)
    c.hline(2, 13, 20, ink0)

    # Red header cap (빨강 머리판: 4px 3/4 top face y=4..7 + 2px front header y=8..9)
    c.rect(3, 4, 12, 7, rd[3])
    c.hline(3, 10, 4, rd[4])
    c.vline(3, 4, 7, rd[5])
    c.vline(12, 4, 7, rd[2])
    c.hline(3, 11, 7, rd[5])   # bright front bevel lip of red top
    c.set(12, 7, rd[2])
    c.hline(3, 11, 8, rd[3])   # red header front band
    c.set(12, 8, rd[1])
    c.hline(3, 11, 9, rd[2])
    c.set(12, 9, rd[1])

    # White body (흰 몸통: y=10..19) with 1px right-side 3/4 depth column (x=12)
    c.rect(3, 10, 12, 19, wh[5])
    c.vline(3, 10, 19, wh[6])
    c.vline(11, 10, 19, cw[4])
    c.vline(12, 10, 19, cw[2])
    c.hline(4, 11, 10, cw[3])

    # Recessed front interface plate (x=4..10, y=11..18)
    c.rect(4, 11, 10, 18, cw[3])
    c.hline(4, 10, 11, cw[2])

    # Three distinct service buttons (버튼 셋 - 색 점, no digits/text!)
    # Button 1 (blue dot + tactile white key)
    c.set(5, 12, bl[5])
    c.set(6, 12, bl[3])
    c.hline(7, 9, 12, wh[6])
    # Button 2 (green dot + tactile white key)
    c.set(5, 14, gr[5])
    c.set(6, 14, gr[3])
    c.hline(7, 9, 14, wh[6])
    # Button 3 (orange dot + tactile white key)
    c.set(5, 16, yl[5])
    c.set(6, 16, yl[3])
    c.hline(7, 9, 16, wh[6])

    # Ticket dispenser mouth slot (표가 나오는 구멍: y=18) + protruding white ticket stub
    c.hline(5, 9, 18, ink0)
    c.set(7, 18, wh[6])
    c.set(8, 18, cw[5])
    c.set(7, 19, wh[6])
    c.set(8, 19, cw[4])

    c.save("jp-in-po-ticket-machine")


def make_po_bench_n() -> None:
    """7. jp-in-po-bench-n (32x32): 2-seater navy vinyl waiting bench (North-facing, steel legs)."""
    c = Canvas(32, 32)
    ink0, ink1 = P["kuro"][0], P["kuro"][1]
    nv = P["navy"]
    st = P["steel"]

    # North-facing 2-seater navy vinyl lobby bench:
    # 2 cushions: left (x=3..15) and right (x=16..28).
    # Low backrest stands on the south side (y=14..22), hiding the rear of the seats,
    # while 4px of the north seat front peeks ahead at y=10..13! Open tubular steel legs beneath.

    bays = ((3, 15), (16, 28))

    # 1) North peeking seat cushions (x=3..28, y=10..13) — inset 1px slightly at corners for 3D curve
    for bx0, bx1 in bays:
        c.hline(bx0 + 1, bx1 - 1, 9, ink0)
        c.set(bx0, 10, ink0)
        c.set(bx1, 10, ink0)
        c.hline(bx0 + 1, bx1 - 1, 10, nv[5])   # north seat front roll highlight
        c.hline(bx0, bx1, 11, nv[4])           # horizontal seat cushion plane
        c.hline(bx0, bx1, 12, nv[3])           # seat mid-plane
        c.hline(bx0, bx1, 13, nv[1])           # cast shadow behind low backrest
    for y in range(11, 14):
        c.set(2, y, ink0)
        c.set(29, y, ink0)
    # Center seam between the 2 seats
    c.vline(15, 10, 13, nv[2])
    c.vline(16, 10, 13, nv[1])

    # 2) Low Backrest 3/4 Top Crest (y=14..17 -> 4px deep sculpted navy vinyl top!)
    for y in range(14, 23):
        c.set(2, y, ink0)
        c.set(29, y, ink0)

    for bx0, bx1 in bays:
        c.hline(bx0, bx1, 14, nv[4])
        c.hline(bx0 + 1, bx1 - 1, 14, nv[5])   # curved top-north crown
        c.hline(bx0, bx1, 15, nv[5])           # bright top vinyl sheen
        c.hline(bx0, bx1, 16, nv[4])           # parallel top surface
        c.hline(bx0, bx1, 17, nv[5])           # south-top bevel catching light
        c.set(bx0, 15, nv[5])
        c.set(bx1, 17, nv[3])
    # Center division indent across backrest top
    c.vline(15, 14, 17, nv[2])
    c.vline(16, 14, 17, nv[2])

    # 3) Low Backrest Rear Face (낮은 등받이 뒷면: y=18..22, 5px tall)
    for bx0, bx1 in bays:
        w_bay = bx1 - bx0
        for y in range(18, 23):
            dy = y - 18
            for x in range(bx0, bx1 + 1):
                dx = x - bx0
                score = dy * 2 + (dx * 4) // w_bay
                if score <= 3:
                    col = nv[4]
                elif score <= 7:
                    col = nv[3]
                elif score <= 10:
                    col = nv[2]
                else:
                    col = nv[1]
                c.set(x, y, col)
            if y <= 20:
                c.set(bx0, y, nv[4])
            c.set(bx1, y, nv[1])

    c.vline(15, 18, 22, nv[1])
    c.vline(16, 18, 22, nv[0])
    c.hline(2, 29, 23, ink0)

    # Vertical brushed-steel spine brackets mounting backrest to frame beam (x=8..9, x=22..23)
    for sx in (8, 22):
        c.set(sx, 19, ink0)
        c.set(sx + 1, 19, ink0)
        c.vline(sx, 20, 24, st[6])
        c.vline(sx + 1, 20, 24, st[3])
        c.vline(sx + 2, 20, 23, ink0)

    # 4) Horizontal tubular steel under-frame beam (y=24..25, x=3..28)
    c.set(2, 24, ink0)
    c.set(29, 24, ink0)
    c.hline(3, 18, 24, st[5])
    c.hline(19, 28, 24, st[4])
    c.hline(2, 29, 25, ink0)

    # 5) Open tubular steel legs (철 다리) on left & right — clean open floor in center!
    # Rear-north steel legs peeking slightly inward (x=7..8 and x=23..24, y=26..28)
    for rx in (7, 23):
        for y in range(26, 29):
            c.set(rx - 1, y, ink0)
            c.set(rx, y, st[3])
            c.set(rx + 1, y, st[1])
            c.set(rx + 2, y, ink0)
        c.hline(rx - 1, rx + 2, 29, ink0)

    # Front-south steel legs (x=4..5 and x=26..27, y=26..29) + grounded foot shadows
    for lx in (4, 26):
        for y in range(26, 30):
            c.set(lx - 1, y, ink0)
            c.set(lx, y, st[6])
            c.set(lx + 1, y, st[3])
            c.set(lx + 2, y, ink0)
        c.hline(lx - 1, lx + 2, 30, ink0)
    # Connect left front/rear foot shadow & right front/rear foot shadow cleanly
    c.hline(4, 9, 29, ink1)
    c.set(4, 29, st[6])
    c.set(5, 29, st[3])
    c.set(6, 29, ink0)
    c.hline(23, 28, 29, ink1)
    c.set(25, 29, ink0)
    c.set(26, 29, st[6])
    c.set(27, 29, st[3])

    c.save("jp-in-po-bench-n")


def make_po_writing_desk() -> None:
    """8. jp-in-po-writing-desk (32x32): Post-office standing form-writing desk (2 tiles)."""
    c = Canvas(32, 32)
    ink0, ink1 = P["kuro"][0], P["kuro"][1]
    cd = P["cedar"]
    cr = P["cream"]
    fw = P["floorwood"]
    wd = P["wood"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    bl = P["blue"]
    gr = P["green"]
    tl = P["teal"]

    # 1) Rear organizer riser ledge (뒤쪽 턱: x=2..29, y=3..10) with 3px 3/4 wooden top!
    c.hline(3, 28, 3, ink0)
    for y in range(4, 11):
        c.set(2, y, ink0)
        c.set(29, y, ink0)
    # 3/4 top wooden cap of rear organizer (y=4..5)
    c.hline(3, 28, 4, cr[5])
    c.hline(3, 28, 5, cd[6])

    # Form compartments (서류 꽂이 - 색 칸: x=3..19, y=6..10)
    c.rect(3, 6, 19, 9, wd[1])
    form_slots = (
        (4, 6, rd[4], rd[5]),    # Red parcel/EMS slip
        (8, 10, bl[4], bl[5]),   # Blue transfer slip
        (12, 14, gr[4], gr[5]),  # Green savings slip
        (16, 18, wh[5], wh[6]),  # White postal form
    )
    for fx0, fx1, fbody, ftop in form_slots:
        c.hline(fx0, fx1, 6, ftop)
        c.rect(fx0, 7, fx1, 9, fbody)
        c.vline(fx1 + 1, 6, 9, wd[1])
    c.hline(3, 19, 10, cd[4])          # wooden front retaining rail of form slots

    # Right half of rear ledge (x=20..28, y=6..10): two pen holders (펜 꽂이 둘)!
    c.rect(20, 6, 28, 10, cd[5])
    c.hline(20, 28, 10, cd[4])
    # Pen holder 1 (x=21..22, y=7..9) with tethered blue pen
    c.set(21, 5, bl[5])
    c.set(21, 6, st[6])
    c.rect(21, 7, 22, 9, ink0)
    c.set(21, 7, st[4])
    c.set(21, 8, st[2])
    # Pen holder 2 (x=25..26, y=7..9) with tethered red pen
    c.set(26, 5, rd[5])
    c.set(25, 6, st[6])
    c.rect(25, 7, 26, 9, ink0)
    c.set(25, 7, st[4])
    c.set(25, 8, st[2])

    # 2) Warm Light-Wood Tabletop (연한 나무 상판: x=2..29, y=11..19 -> 8px top + 1px lip!)
    for y in range(11, 20):
        c.set(1, y, ink0)
        c.set(30, y, ink0)
    # Warm natural birch/cedar wood surface so white envelope & stamps POP cleanly!
    c.rect(2, 11, 29, 18, cd[6])
    c.hline(2, 29, 11, cd[4])          # subtle ambient shadow in front of organizer ledge
    c.vline(2, 11, 18, cr[5])          # lit left wood rim
    c.vline(29, 11, 18, cd[4])         # shaded right wood rim
    # Subtle natural wood grain lines across tabletop
    c.hline(4, 12, 12, cr[5])
    c.hline(15, 25, 13, cd[5])
    c.hline(3, 9, 16, cd[5])
    c.hline(17, 27, 17, cr[5])
    # Bright chamfered front tabletop lip (y=19)
    c.hline(2, 28, 19, cr[6])
    c.set(29, 19, cd[5])
    c.hline(1, 30, 20, ink0)

    # Envelope & stamps resting on tabletop (위에 봉투·우표를 놓는다)
    # Crisp white envelope (x=6..13, y=13..16) with red postage stamp at (12, 14)
    c.rect(6, 13, 13, 16, wh[6])
    c.hline(6, 13, 16, cw[4])
    c.vline(13, 13, 16, cw[4])
    c.hline(6, 13, 17, cd[4])          # 1px paper drop shadow on wood!
    c.set(12, 14, rd[4])               # red postage stamp!
    c.hline(7, 10, 15, cw[2])          # subtle ruled hint (zero text)
    # Small postage stamp sheet beside envelope (x=18..22, y=13..15)
    c.rect(18, 13, 22, 15, wh[6])
    c.hline(18, 22, 16, cd[4])         # paper drop shadow
    c.set(19, 14, tl[4])               # teal stamp
    c.set(21, 14, rd[4])               # red stamp

    # 3) Front modesty apron panel (앞판: x=3..28, y=21..25)
    for y in range(21, 25):
        c.set(2, y, ink0)
        c.set(29, y, ink0)
    c.rect(3, 21, 28, 24, cd[5])
    c.hline(3, 28, 21, cd[3])          # overhang shadow from tabletop
    c.vline(3, 22, 24, cd[6])
    c.vline(28, 21, 24, cd[3])
    c.vline(15, 22, 24, cd[4])         # center panel join seam
    c.vline(16, 22, 24, cd[6])
    c.hline(2, 29, 25, ink0)

    # 4) Open Steel Legs below modesty panel (앞판 아래로 철 다리: y=26..30)
    # Rear steel legs peeking inward (x=6..7 and x=24..25, y=26..28)
    for rx in (6, 24):
        for y in range(26, 29):
            c.set(rx - 1, y, ink0)
            c.set(rx, y, st[3])
            c.set(rx + 1, y, st[1])
            c.set(rx + 2, y, ink0)
        c.hline(rx - 1, rx + 2, 29, ink0)

    # Front steel legs on left (x=3..4) and right (x=27..28, y=26..29)
    for lx in (3, 27):
        for y in range(26, 30):
            c.set(lx - 1, y, ink0)
            c.set(lx, y, st[6])
            c.set(lx + 1, y, st[3])
            c.set(lx + 2, y, ink0)
        c.hline(lx - 1, lx + 2, 30, ink0)

    c.save("jp-in-po-writing-desk")


def make_sc_desk_n() -> None:
    """9. jp-in-sc-desk-n (16x16): Student desk & chair set (North-facing, textbook on desk)."""
    c = Canvas(16, 16)
    ink0 = P["kuro"][0]
    cd = P["cedar"]
    cr = P["cream"]
    fw = P["floorwood"]
    dw = P["darkwood"]
    wd = P["wood"]
    st = P["steel"]
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Desk in upper/north part (x=1..14, y=0..11)
    # 5px deep parallel 3/4 bright wood desktop (y=1..5 -> exceeds >=4px 1x1 rule!)
    c.hline(2, 13, 0, ink0)
    for y in range(1, 6):
        c.set(1, y, ink0)
        c.set(14, y, ink0)
    c.rect(2, 1, 13, 4, cd[6])
    c.hline(2, 8, 1, cr[6])            # bright top-left highlight edge
    c.vline(2, 1, 4, cr[6])
    # Single subtle wood grain streak (나뭇결 한 줄)
    c.hline(3, 7, 3, cd[4])
    # Front bevel lip of desktop (y=5)
    c.hline(2, 12, 5, fw[5])
    c.set(13, 5, cd[4])

    # Textbook resting on right side of desktop (상판에 교과서를 올린다: x=9..12, y=1..4)
    c.rect(9, 1, 12, 3, bl[4])
    c.hline(10, 12, 1, bl[5])          # cover top highlight
    c.vline(9, 1, 3, bl[2])            # crisp dark blue spine on left!
    c.hline(9, 12, 4, wh[6])           # white page block thickness
    c.set(12, 4, cw[4])

    # Under-desk steel book-box apron (y=6)
    c.hline(2, 13, 6, st[2])
    c.set(1, 6, ink0)
    c.set(14, 6, ink0)

    # Thin tubular steel desk legs on outer left (x=2) & outer right (x=13), y=7..11
    for y in range(7, 12):
        c.set(1, y, ink0)
        c.set(2, y, st[5])
        c.set(3, y, ink0)
        c.set(12, y, ink0)
        c.set(13, y, st[4])
        c.set(14, y, ink0)
    c.hline(1, 3, 12, ink0)
    c.hline(12, 14, 12, ink0)

    # Student Chair tucked on South side facing North (x=4..11, y=7..15)
    # 1) Wooden seat pan peeking between desk and backrest (나무 좌판: y=7..8, x=5..10)
    c.hline(5, 10, 7, cd[5])
    c.hline(5, 10, 8, cd[3])
    c.set(4, 7, ink0)
    c.set(11, 7, ink0)
    c.set(4, 8, ink0)
    c.set(11, 8, ink0)

    # 2) Dark curved backrest facing South toward camera (어두운 등받이: y=9..11, x=4..11)
    for y in range(9, 12):
        c.set(3, y, ink0)
        c.set(12, y, ink0)
    c.hline(4, 10, 9, wd[4])           # top rim of dark wood backrest
    c.set(11, 9, wd[2])
    c.hline(4, 10, 10, dw[4])          # dark wood rear face
    c.set(11, 10, dw[2])
    c.hline(4, 10, 11, dw[2])          # lower shaded edge
    c.set(11, 11, dw[1])
    c.hline(4, 11, 12, ink0)

    # 3) Open steel pipe chair legs (쇠 파이프 의자: y=13..15 at x=5 and x=10, clean gap between!)
    for y in range(13, 15):
        c.set(4, y, ink0)
        c.set(5, y, st[6])
        c.set(6, y, ink0)
        c.set(9, y, ink0)
        c.set(10, y, st[4])
        c.set(11, y, ink0)
    c.hline(4, 6, 15, ink0)
    c.hline(9, 11, 15, ink0)

    c.save("jp-in-sc-desk-n")


def make_sc_key_box() -> None:
    """10. jp-in-sc-key-box (16x32, hang): Open steel staffroom key cabinet (3 hook rows)."""
    c = Canvas(16, 32)
    ink0, ink1 = P["kuro"][0], P["kuro"][1]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    bl = P["blue"]
    yl = P["yellow"]
    gr = P["green"]
    orng = P["orange"]
    tl = P["teal"]
    pk = P["pink"]

    # Wall-mounted open steel key cabinet (y=4..26)
    # Main cabinet box (x=1..10, y=4..24) + swung-open steel door on right (x=11..14, y=5..25)

    # Wall drop shadow beneath cabinet & open door
    c.hline(2, 10, 25, ink1)
    c.hline(11, 14, 26, ink1)

    # 1) Main steel cabinet 3/4 top face (y=5..7 top plane + y=8 bright front lip = 4px top depth!)
    c.hline(2, 10, 4, ink0)
    for y in range(5, 25):
        c.set(1, y, ink0)
        c.set(10, y, ink0)
    c.hline(1, 10, 24, ink0)

    # Distinctly shaded 3/4 top plane (st[4]/cw[3]) so y=8 bright front lip snaps into 3D!
    c.hline(2, 9, 5, cw[4])
    c.hline(2, 9, 6, cw[3])
    c.hline(2, 9, 7, st[4])
    c.vline(2, 5, 7, cw[5])
    # Crisp bright front-top cabinet rim lip (y=8)
    c.hline(2, 8, 8, wh[6])
    c.set(9, 8, cw[4])

    # Left & bottom steel cabinet frame rim
    c.vline(2, 9, 23, wh[5])
    c.hline(2, 8, 23, cw[4])
    c.set(9, 23, st[3])

    # Dark recessed interior steel backboard (x=3..9, y=9..22)
    c.rect(3, 9, 9, 22, ink1)
    c.hline(3, 9, 9, ink0)
    c.vline(3, 9, 22, ink0)

    # 3 Horizontal Key Hook Rails (안에 고리 3단, 열쇠마다 색 꼬리표)
    # Row 1: rail at y=10, colored tags at y=11, glinting keys at y=12
    c.hline(4, 9, 10, st[4])
    row1 = ((4, rd[4], st[6]), (6, bl[4], yl[5]), (8, yl[4], st[6]), (9, gr[4], st[5]))
    for kx, tag_c, key_c in row1:
        c.set(kx, 11, tag_c)
        c.set(kx, 12, key_c)

    # Row 2: rail at y=14, tags at y=15, keys at y=16 (empty hook at x=7)
    c.hline(4, 9, 14, st[4])
    row2 = ((4, tl[4], st[6]), (5, orng[4], yl[5]), (9, pk[4], st[6]))
    for kx, tag_c, key_c in row2:
        c.set(kx, 15, tag_c)
        c.set(kx, 16, key_c)
    c.set(7, 15, st[2])

    # Row 3: rail at y=18, tags at y=19, keys at y=20
    c.hline(4, 9, 18, st[4])
    row3 = ((4, yl[4], st[6]), (6, rd[4], st[5]), (7, bl[4], yl[5]), (9, wh[6], st[6]))
    for kx, tag_c, key_c in row3:
        c.set(kx, 19, tag_c)
        c.set(kx, 20, key_c)

    # 2) Swung-open hinged steel cabinet door on right (x=10..14, y=5..25)
    c.hline(11, 13, 5, ink0)
    c.set(14, 6, ink0)
    # 3/4 top thickness plane of open steel door (y=6..7) + bright front lip (y=8)
    c.hline(11, 13, 6, cw[3])
    c.hline(11, 13, 7, st[4])
    c.hline(11, 13, 8, wh[6])
    for y in range(7, 25):
        c.set(14, y, ink0)
    c.hline(11, 14, 25, ink0)

    # Hinge knuckles along x=10
    c.set(10, 10, st[5])
    c.set(10, 20, st[5])

    # Recessed inner door steel panel (x=11..13, y=9..24)
    c.rect(11, 9, 12, 23, st[4])
    c.vline(13, 9, 24, cw[4])          # outer door flange highlight
    c.hline(11, 13, 24, cw[3])         # bottom door flange
    # White classroom key-index chart sticker inside door (x=11..12, y=10..15, no text)
    c.rect(11, 10, 12, 15, wh[5])
    c.hline(11, 12, 10, tl[3])         # colored index header band
    c.hline(11, 12, 12, cw[2])         # ruled divider
    c.hline(11, 12, 14, cw[2])         # ruled divider
    # Chrome cylinder lock cam latch on outer door edge (y=17)
    c.set(13, 17, wh[6])
    c.set(12, 17, st[2])

    c.save("jp-in-sc-key-box")


def main() -> None:
    make_pb_scale()
    make_pb_scale_height()
    make_pb_water_dispenser()
    make_pb_waiting_sofa_n()
    make_po_parcel_scale()
    make_po_ticket_machine()
    make_po_bench_n()
    make_po_writing_desk()
    make_sc_desk_n()
    make_sc_key_box()
    print(f"Generated 10 sprites into {OUT_DIR}")


if __name__ == "__main__":
    main()
