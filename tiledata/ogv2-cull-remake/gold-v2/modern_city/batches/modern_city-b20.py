#!/usr/bin/env python3
"""Bespoke 1-pass pixel-art generator for micro-batch modern_city-b20 (10 items).

Palette: harness/object-gen-v2/palettes/hunter-gate.json
Craft rules:
- Zero shared box34 / framed_rect templates; each sprite has bespoke geometry & silhouette.
- Strict 3/4 top-down orthographic depth with upper-left directional light & contact shadows.
- Binary alpha (0 or 255), zero pure black (#000000), 100% locked palette colors.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b20_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramp = []
        for h in hexes:
            s = h.lstrip("#")
            ramp.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255))
        pal[name] = ramp
    return pal


P = load_palette()


def new_canvas(w_tiles: int, h_tiles: int) -> Image.Image:
    return Image.new("RGBA", (w_tiles * 16, h_tiles * 16), (0, 0, 0, 0))


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hline(img: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, c)


def vline(img: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, c)


def fill(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, c)


def disc(img: Image.Image, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
    ix0 = int(cx - rx - 1)
    ix1 = int(cx + rx + 1)
    iy0 = int(cy - ry - 1)
    iy1 = int(cy + ry + 1)
    for y in range(iy0, iy1 + 1):
        for x in range(ix0, ix1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, c)


# ---------------------------------------------------------------------------
# 1. mc-in-r11-jp-tea-hearth (32x32) — Sunken Japanese ro hearth, kettle, bowl, whisk
# ---------------------------------------------------------------------------
def gen_jp_tea_hearth() -> Image.Image:
    img = new_canvas(2, 2)
    cha = P["cha"]
    darkwood = P["darkwood"]
    stone = P["stone"]
    concrete = P["concrete"]
    kuro = P["kuro"]
    ibushi = P["ibushi"]
    red = P["red"]
    orange = P["orange"]
    aka = P["aka"]
    midori = P["midori"]
    cream = P["cream"]
    white = P["white"]
    ink = P["ink"]

    # Tatami surround / woven mat base around sunken ro (x=2..23, y=3..27)
    fill(img, 2, 3, 23, 27, midori[1])
    fill(img, 3, 4, 22, 26, midori[4])
    for y in range(4, 27):
        for x in range(3, 23):
            if (x + y * 2) % 4 == 0:
                px(img, x, y, midori[5])
            elif (x + y) % 5 == 0:
                px(img, x, y, midori[3])
    # Brocade tatami heri borders on left and right edges
    fill(img, 2, 4, 3, 26, midori[1])
    fill(img, 22, 4, 23, 26, midori[1])
    for y in range(5, 26, 3):
        px(img, 3, y, cha[5])
        px(img, 22, y, cha[5])
    hline(img, 3, 23, 27, ink[0])

    # Seasoned zelkova wood ro-buchi (sunken hearth mitered frame: x=4..21, y=5..25)
    fill(img, 4, 5, 21, 25, darkwood[1])
    # Top rail of wooden frame
    fill(img, 5, 6, 20, 7, cha[5])
    hline(img, 5, 20, 6, cha[6])
    # Left & right rails
    fill(img, 5, 8, 6, 23, cha[4])
    vline(img, 5, 7, 23, cha[5])
    fill(img, 19, 8, 20, 23, cha[3])
    # Bottom rail with 1px front lip
    fill(img, 5, 23, 20, 24, cha[4])
    hline(img, 5, 20, 23, cha[6])
    hline(img, 5, 20, 24, cha[2])
    # Mitered corner seams
    for cx0, cy0 in ((5, 6), (20, 6), (5, 24), (20, 24)):
        px(img, cx0, cy0, darkwood[2])

    # Sunken hearth pit interior (x=7..18, y=8..22)
    # 3/4 visible north vertical stone firebox wall (y=8..11 — clearly visible behind kettle!)
    fill(img, 7, 8, 18, 11, stone[1])
    hline(img, 7, 18, 8, darkwood[0])
    hline(img, 8, 17, 10, stone[2])
    vline(img, 7, 8, 22, stone[0])
    vline(img, 18, 8, 22, stone[0])

    # Combed fine grey hearth ash bed (y=12..22)
    fill(img, 8, 12, 17, 22, concrete[3])
    for y in range(12, 23, 2):
        hline(img, 8, 17, y, concrete[4])
    hline(img, 8, 17, 22, stone[2])

    # Glowing binchotan charcoal embers & iron trivet (gotoku) under kettle (y=18..21)
    disc(img, 12.5, 19.2, 3.6, 2.0, kuro[1])
    for ex, ey, ec in (
        (10, 19, red[3]), (11, 20, orange[4]), (12, 20, orange[5]),
        (13, 20, red[4]), (14, 19, orange[5]), (15, 19, red[3]),
    ):
        px(img, ex, ey, ec)
    px(img, 9, 19, ibushi[4])   # trivet claw
    px(img, 16, 19, ibushi[4])  # trivet claw

    # Cast-iron chagama / tetsubin tea kettle centered over embers (cx=12.5, cy=15.5)
    # Neat arched wrought-iron handle rising over kettle (y=9..13)
    hline(img, 11, 14, 9, kuro[0])
    hline(img, 11, 14, 10, ibushi[4])
    vline(img, 10, 10, 13, kuro[0])
    vline(img, 15, 10, 13, kuro[0])

    # Kettle spherical cast-iron body with crisp kuro[0] silhouette
    disc(img, 12.5, 15.5, 4.6, 3.6, kuro[0])
    disc(img, 12.5, 15.4, 3.8, 2.9, kuro[2])
    disc(img, 11.8, 14.7, 2.5, 1.9, kuro[3])
    # Horizontal cast-iron flange & hailstone (arare) specular dots
    hline(img, 9, 16, 16, kuro[4])
    px(img, 10, 14, ibushi[5])
    px(img, 11, 15, ibushi[6])
    px(img, 13, 15, ibushi[4])
    # Curved kettle spout on left (x=7..8, y=13..15) + gentle white steam wisps
    px(img, 8, 15, kuro[1])
    px(img, 7, 14, kuro[2])
    px(img, 7, 13, ibushi[5])
    px(img, 6, 11, white[5])
    px(img, 7, 9, white[6])
    px(img, 6, 7, white[4])
    # Bronze/brass lid & finial knob on 3/4 top of kettle
    hline(img, 11, 14, 13, orange[3])
    hline(img, 11, 14, 12, orange[4])
    px(img, 12, 11, orange[5])
    px(img, 13, 12, cha[7])

    # Lacquered tea tray protruding at right/bottom-right (x=21..30, y=11..29) — asymmetric silhouette!
    fill(img, 22, 12, 30, 29, ink[0])  # grounded contact shadow
    fill(img, 21, 11, 29, 28, aka[0])
    fill(img, 22, 12, 28, 26, aka[2])
    hline(img, 22, 28, 12, aka[4])
    hline(img, 22, 28, 27, aka[1])

    # Bamboo water ladle (hishaku) resting cleanly across top of tray (x=19..28, y=12..15)
    fill(img, 25, 12, 27, 14, cha[5])  # bamboo cup head
    px(img, 26, 12, cha[7])
    px(img, 26, 13, darkwood[2])       # hollow cup interior
    hline(img, 19, 24, 13, cha[6])     # slender bamboo handle extending toward hearth
    hline(img, 19, 24, 14, aka[1])     # handle shadow

    # Matcha tea bowl (chawan) on middle of tray (x=22..28, y=16..21)
    disc(img, 25, 19.0, 2.9, 2.3, kuro[0])
    disc(img, 25, 18.7, 2.3, 1.7, cream[4])
    disc(img, 25, 18.3, 1.7, 1.0, midori[5])  # frothy vibrant matcha green
    px(img, 24, 18, midori[6])
    px(img, 24, 20, cream[6])

    # Bamboo tea whisk (chasen) standing on bottom of tray (x=24..27, y=22..26)
    fill(img, 25, 24, 26, 26, cha[5])
    hline(img, 24, 27, 23, cha[6])
    px(img, 24, 22, cha[7])
    px(img, 26, 22, cha[7])
    px(img, 25, 23, cha[3])

    return img


# ---------------------------------------------------------------------------
# 2. mc-in-r11-kinder-cubby (32x32) — Kindergarten wooden cubby with backpacks & plushies
# ---------------------------------------------------------------------------
def gen_kinder_cubby() -> Image.Image:
    img = new_canvas(2, 2)
    cha = P["cha"]
    darkwood = P["darkwood"]
    wood = P["wood"]
    red = P["red"]
    pink = P["pink"]
    blue = P["blue"]
    teal = P["teal"]
    green = P["green"]
    orange = P["orange"]
    white = P["white"]
    cream = P["cream"]
    ink = P["ink"]

    # Ground contact shadow
    fill(img, 4, 29, 30, 30, ink[0])
    vline(img, 30, 11, 29, ink[0])

    # Main birch/maple cubby cabinet body (x=2..29, y=6..28) + recessed wooden feet
    fill(img, 4, 28, 6, 30, darkwood[1])
    px(img, 5, 28, cha[4])
    fill(img, 25, 28, 27, 30, darkwood[1])
    px(img, 26, 28, cha[3])

    # Outer outline of cabinet
    fill(img, 2, 6, 29, 28, darkwood[1])

    # 3/4 Top plane (y=7..11, 5px deep warm maple top)
    fill(img, 3, 7, 28, 11, cha[6])
    hline(img, 3, 28, 7, cha[5])
    # Wood grain streaks on top plane
    hline(img, 5, 11, 9, cha[5])
    hline(img, 16, 23, 8, cha[7])
    hline(img, 19, 26, 10, cha[5])
    # Front bevel highlight + under-eave shadow
    hline(img, 3, 28, 11, cha[7])
    hline(img, 3, 28, 12, cha[3])

    # Props sitting ON TOP of cubby (breaks top box silhouette: y=1..9!)
    # Left: woven craft basket with colorful rolled construction paper tubes
    hline(img, 6, 13, 10, cha[4])  # grounded shadow on cubby top
    vline(img, 13, 7, 10, cha[4])
    fill(img, 5, 5, 12, 9, darkwood[1])
    fill(img, 6, 6, 11, 8, orange[3])
    px(img, 7, 7, orange[4])
    px(img, 9, 7, orange[4])
    px(img, 11, 6, orange[2])
    # Rolled paper tubes poking up out of basket (y=2..5)
    vline(img, 6, 3, 5, pink[4])
    vline(img, 7, 3, 5, pink[5])
    vline(img, 8, 2, 5, teal[4])
    vline(img, 9, 2, 5, teal[5])
    vline(img, 10, 3, 5, orange[5])

    # Right top: cute yellow-amber duckling toy & stacked picture books
    hline(img, 20, 27, 10, cha[4])  # grounded shadow on cubby top
    vline(img, 27, 7, 10, cha[4])
    fill(img, 19, 6, 26, 9, blue[1])
    hline(img, 20, 25, 7, blue[4])
    hline(img, 20, 25, 8, white[5])
    # Little plush duck sitting on the book stack (y=2..6)
    fill(img, 21, 4, 24, 6, orange[5])
    fill(img, 21, 2, 23, 4, orange[5])
    px(img, 21, 2, white[6])
    px(img, 22, 3, darkwood[0])  # eye
    px(img, 20, 3, red[3])       # tiny beak

    # Cabinet front frame & 3x2 open cubby grid (y=13..27)
    fill(img, 3, 13, 28, 27, cha[5])
    vline(img, 3, 13, 27, cha[6])
    vline(img, 28, 13, 27, cha[4])
    hline(img, 3, 28, 27, cha[4])
    # Horizontal shelf divider with colorful student name-tag stickers
    fill(img, 3, 20, 28, 21, cha[5])
    hline(img, 4, 27, 20, cha[7])
    # Vertical dividers at x=11 and x=20
    fill(img, 11, 13, 12, 26, cha[5])
    fill(img, 19, 13, 20, 26, cha[5])

    # Name stickers on divider rail (y=20..21)
    fill(img, 6, 20, 8, 21, pink[4])
    px(img, 7, 20, white[6])
    fill(img, 14, 20, 16, 21, teal[4])
    px(img, 15, 20, white[6])
    fill(img, 23, 20, 25, 21, orange[4])
    px(img, 24, 20, white[6])

    # Six recessed cubby interiors: (x=4..10), (x=13..18), (x=21..27)
    slots_x = [(4, 10), (13, 18), (21, 27)]
    for x0, x1 in slots_x:
        # Upper cubby recess
        fill(img, x0, 13, x1, 19, darkwood[2])
        hline(img, x0, x1, 13, darkwood[0])
        hline(img, x0, x1, 19, cha[3])
        # Lower shoe cubby recess
        fill(img, x0, 22, x1, 26, darkwood[2])
        hline(img, x0, x1, 22, darkwood[0])
        hline(img, x0, x1, 26, cha[3])

    # Cubby 1 (top-left): bright red kid backpack with yellow buckle & hanging strap
    fill(img, 5, 14, 9, 19, red[3])
    hline(img, 6, 8, 14, red[4])
    fill(img, 6, 16, 8, 18, red[4])
    px(img, 7, 16, orange[5])  # buckle
    px(img, 5, 19, red[2])     # strap dangling over edge
    px(img, 5, 20, red[3])

    # Cubby 2 (top-center): cute cream plush bunny with floppy ears poking out!
    vline(img, 14, 13, 15, cream[5])  # left bunny ear
    vline(img, 17, 13, 15, cream[5])  # right bunny ear
    px(img, 14, 14, pink[4])
    px(img, 17, 14, pink[4])
    fill(img, 14, 15, 17, 19, cream[5])
    hline(img, 15, 16, 15, white[6])
    px(img, 14, 16, darkwood[0])  # eye
    px(img, 17, 16, darkwood[0])  # eye
    px(img, 15, 17, pink[3])      # nose
    px(img, 14, 19, cream[6])     # paw over shelf lip
    px(img, 17, 19, cream[6])

    # Cubby 3 (top-right): sky-blue backpack + yellow kindergarten sun hat
    fill(img, 22, 15, 26, 19, blue[3])
    hline(img, 23, 25, 16, blue[5])
    # Yellow-orange sun hat resting tilted atop blue bag
    hline(img, 21, 26, 15, orange[4])
    fill(img, 22, 14, 25, 14, orange[5])

    # Lower cubbies: pairs of cute kid indoor shoes (uwabaki) & lunch bag
    # Slot 1 bottom: white/red indoor shoes
    fill(img, 5, 24, 6, 26, white[5])
    px(img, 5, 26, red[3])
    fill(img, 8, 24, 9, 26, white[5])
    px(img, 8, 26, red[3])
    # Slot 2 bottom: mint/green lunch tote bag
    fill(img, 14, 23, 17, 26, green[4])
    hline(img, 15, 16, 23, white[6])
    px(img, 15, 25, orange[5])
    # Slot 3 bottom: blue sneakers
    fill(img, 22, 24, 23, 26, blue[4])
    px(img, 22, 26, white[6])
    fill(img, 25, 24, 26, 26, blue[4])
    px(img, 25, 26, white[6])

    return img


# ---------------------------------------------------------------------------
# 3. mc-in-r11-school-piano (32x32) — Glossy black upright piano, sheet music, keys, pedals
# ---------------------------------------------------------------------------
def gen_school_piano() -> Image.Image:
    img = new_canvas(2, 2)
    kuro = P["kuro"]
    ibushi = P["ibushi"]
    navy = P["navy"]
    white = P["white"]
    cream = P["cream"]
    orange = P["orange"]
    cha = P["cha"]
    ink = P["ink"]

    # Ground contact shadow under stepped legs & body
    fill(img, 4, 29, 29, 30, ink[0])
    fill(img, 3, 30, 6, 30, ink[0])
    fill(img, 26, 30, 29, 30, ink[0])

    # Upper cabinet body (x=4..27, y=4..16) — narrower than protruding keyboard bed!
    fill(img, 4, 4, 27, 16, kuro[0])
    # 3/4 Top lid (y=5..9, 5px deep glossy ebony top — brighter tonal value than front board!)
    fill(img, 5, 5, 26, 9, kuro[3])
    hline(img, 5, 26, 5, kuro[4])
    # Diagonal glossy lacquer reflection across lid
    for i in range(5):
        px(img, 9 + i * 2, 6 + (i // 2), kuro[5])
        px(img, 10 + i * 2, 6 + (i // 2), ibushi[6])
    hline(img, 5, 26, 9, ibushi[6])  # crisp front lid bevel
    hline(img, 5, 26, 10, kuro[0])   # lid overhang shadow
    # Brass lid hinges
    px(img, 8, 5, orange[4])
    px(img, 23, 5, orange[4])

    # Wooden pyramid metronome sitting on top-left of piano lid (y=1..7, breaks flat roofline!)
    px(img, 7, 1, cha[4])
    fill(img, 6, 2, 8, 4, cha[4])
    fill(img, 5, 5, 9, 7, cha[3])
    vline(img, 6, 3, 6, cha[6])
    px(img, 7, 4, white[6])  # pendulum weight
    px(img, 8, 3, orange[5]) # brass rod tip

    # Upper front board (y=11..15) with recessed decorative molding panels
    fill(img, 5, 11, 26, 15, kuro[1])
    fill(img, 6, 12, 10, 14, kuro[2])
    px(img, 6, 12, kuro[3])
    fill(img, 21, 12, 25, 14, kuro[2])
    px(img, 21, 12, kuro[3])

    # Open double-page sheet music on music desk (x=11..20, y=9..15 — rises slightly over front lip!)
    fill(img, 11, 10, 20, 15, kuro[0])
    fill(img, 12, 10, 15, 14, white[6])   # left page (brighter)
    fill(img, 16, 10, 19, 14, cream[4])   # right page
    vline(img, 15, 10, 14, cream[2])      # center spine crease
    # Tiny musical staff lines & notes
    hline(img, 12, 14, 11, kuro[3])
    hline(img, 12, 14, 13, kuro[3])
    hline(img, 17, 19, 11, kuro[3])
    hline(img, 17, 19, 13, kuro[3])
    px(img, 13, 12, kuro[1])
    px(img, 18, 12, kuro[1])
    hline(img, 11, 20, 15, orange[4])     # brass music ledge strip

    # Protruding keyboard bed + curved cheek blocks (x=2..29, y=15..21 — steps 2px wider!)
    fill(img, 2, 15, 29, 21, kuro[0])
    # Left & right cheek armrests (3/4 top caps at x=3..4 and x=27..28)
    fill(img, 3, 15, 4, 18, kuro[3])
    px(img, 3, 15, kuro[5])
    fill(img, 3, 19, 4, 20, kuro[1])
    fill(img, 27, 15, 28, 18, kuro[2])
    px(img, 27, 15, kuro[4])
    fill(img, 27, 19, 28, 20, kuro[1])

    # 88-key ivory & ebony keyboard surface (x=5..26, y=16..19: 4px deep 3/4 keys!)
    fill(img, 5, 16, 26, 18, white[6])
    hline(img, 5, 26, 19, cream[3])  # vertical front lip of white keys
    # Alternating raised black keys along back 2 rows (y=16..17) in 2-3 musical groups
    black_key_xs = [6, 8, 11, 13, 15, 18, 20, 23, 25]
    for bx in black_key_xs:
        px(img, bx, 16, kuro[0])
        px(img, bx, 17, kuro[1])
    # Subtle key division shadows on white keys
    for wx in range(7, 26, 3):
        px(img, wx, 18, cream[4])

    # Keybed front rail with brass keyhole
    hline(img, 3, 28, 20, kuro[2])
    px(img, 15, 20, orange[4])
    hline(img, 3, 28, 21, kuro[0])

    # Lower recessed soundboard & pedal plinth (x=5..26, y=22..28)
    fill(img, 5, 22, 26, 28, kuro[0])
    fill(img, 6, 22, 25, 27, kuro[1])
    fill(img, 8, 23, 23, 26, navy[0])  # subtle deep cool reflection in lower panel
    hline(img, 8, 23, 23, kuro[2])

    # Protruding front piano support columns & toe blocks (x=3..5 and x=26..28, y=21..29)
    fill(img, 3, 22, 5, 29, kuro[0])
    vline(img, 4, 22, 28, kuro[3])
    px(img, 4, 28, kuro[4])  # toe block highlight
    px(img, 4, 29, orange[3])  # brass caster wheel

    fill(img, 26, 22, 28, 29, kuro[0])
    vline(img, 27, 22, 28, kuro[2])
    px(img, 27, 28, kuro[3])
    px(img, 27, 29, orange[3])

    # Central pedal box & 3 gleaming brass pedals (x=12..19, y=27..29)
    fill(img, 12, 27, 19, 29, kuro[0])
    px(img, 13, 28, orange[4])
    px(img, 13, 29, orange[5])
    px(img, 15, 28, orange[4])
    px(img, 16, 29, orange[5])
    px(img, 18, 28, orange[4])
    px(img, 18, 29, orange[5])

    return img


# ---------------------------------------------------------------------------
# 4. mc-in-r11-shop-drug-gondola (32x32) — Drugstore gondola with pink/green cosmetics & promo strips
# ---------------------------------------------------------------------------
def gen_drug_gondola() -> Image.Image:
    img = new_canvas(2, 2)
    white = P["white"]
    coolwhite = P["coolwhite"]
    steel = P["steel"]
    pink = P["pink"]
    green = P["green"]
    foliage = P["foliage"]
    teal = P["teal"]
    orange = P["orange"]
    red = P["red"]
    blue = P["blue"]
    ink = P["ink"]

    # Ground contact shadow
    fill(img, 3, 29, 30, 30, ink[0])
    vline(img, 30, 12, 29, ink[0])

    # Pop-up promotional header sign + tilted circular SALE starburst at top-left (y=1..6)
    fill(img, 5, 2, 27, 6, pink[1])
    fill(img, 6, 3, 26, 5, pink[3])
    hline(img, 6, 26, 3, pink[4])
    # Bold white promo lettering blocks on pink header
    for lx in (10, 11, 13, 15, 16, 18, 20, 21, 23):
        px(img, lx, 4, white[6])
    # Circular yellow-orange promo POP badge protruding at top-left (x=2..7, y=1..6)
    disc(img, 4.5, 3.5, 2.6, 2.5, red[2])
    disc(img, 4.5, 3.5, 1.9, 1.8, orange[5])
    px(img, 4, 3, red[3])
    px(img, 5, 4, white[6])

    # 3/4 Top canopy shelf of gondola (x=3..28, y=6..11, 5px deep white metal shelf)
    fill(img, 3, 6, 28, 29, steel[0])
    fill(img, 4, 7, 27, 10, white[4])
    hline(img, 4, 27, 7, coolwhite[3])
    hline(img, 4, 27, 10, white[6])  # bright front edge

    # Cosmetics standing ON the top shelf (x=6..26, y=4..9 — overlapping header!)
    # Pink pump lotion bottle
    fill(img, 8, 6, 10, 9, pink[4])
    vline(img, 8, 6, 9, pink[5])
    px(img, 9, 5, white[6])
    px(img, 10, 5, white[5])
    # Tall green aloe bottle
    fill(img, 12, 5, 14, 9, green[3])
    vline(img, 12, 5, 9, green[5])
    px(img, 13, 4, white[6])
    # Twin pastel cosmetic boxes
    fill(img, 16, 6, 19, 9, pink[5])
    hline(img, 16, 19, 6, white[6])
    px(img, 17, 8, pink[3])
    fill(img, 21, 6, 24, 9, teal[4])
    hline(img, 21, 24, 6, teal[5])
    px(img, 22, 8, white[6])

    # Promo shelf strip #1 (y=11..12) — bright pink & amber POP talkers
    hline(img, 4, 27, 11, pink[3])
    hline(img, 4, 27, 12, steel[2])
    fill(img, 7, 11, 10, 12, orange[5])
    px(img, 8, 11, red[3])
    fill(img, 19, 11, 22, 12, orange[5])
    px(img, 20, 11, red[3])

    # Middle shelf recess & products (y=13..18)
    fill(img, 4, 13, 27, 18, steel[1])
    hline(img, 4, 27, 13, ink[0])
    # Side white metal uprights
    vline(img, 4, 11, 27, coolwhite[4])
    vline(img, 27, 11, 27, coolwhite[2])
    # Row of colorful cosmetic boxes & bottles on middle tier:
    # Green CICA skincare boxes
    fill(img, 5, 14, 8, 18, green[3])
    vline(img, 5, 14, 18, green[4])
    hline(img, 6, 7, 15, white[6])
    # Pink serum bottles
    fill(img, 10, 15, 11, 18, pink[3])
    px(img, 10, 14, white[6])
    fill(img, 12, 15, 13, 18, pink[4])
    px(img, 12, 14, orange[5])
    # Mint/teal cleanser tubes (standing inverted on caps)
    fill(img, 15, 14, 17, 17, teal[4])
    hline(img, 15, 17, 18, white[6])
    fill(img, 18, 14, 20, 17, foliage[5])
    hline(img, 18, 20, 18, white[6])
    # Rose face-mask box pack
    fill(img, 22, 14, 26, 18, pink[2])
    fill(img, 23, 15, 25, 17, pink[4])
    px(img, 24, 16, white[6])

    # Promo shelf strip #2 (y=19..20) — green & orange promo ribbon
    hline(img, 4, 27, 19, green[4])
    hline(img, 4, 27, 20, steel[2])
    fill(img, 11, 19, 15, 20, orange[5])
    px(img, 12, 19, red[3])
    px(img, 14, 19, red[3])
    fill(img, 23, 19, 25, 20, pink[4])

    # Protruding deeper lower gondola deck (x=2..29, y=21..28 — steps 1px wider forward!)
    fill(img, 2, 21, 29, 29, steel[0])
    fill(img, 3, 21, 28, 26, steel[1])
    # Lower shelf bulk boxes in 3/4 depth (showing box tops + fronts)
    # Pink value pack box
    fill(img, 4, 22, 9, 23, pink[5])
    fill(img, 4, 24, 9, 26, pink[3])
    hline(img, 5, 8, 25, white[6])
    # Green herbal box
    fill(img, 11, 22, 16, 23, green[5])
    fill(img, 11, 24, 16, 26, green[3])
    hline(img, 12, 15, 25, white[6])
    # Blue moisture bottle multi-pack
    fill(img, 18, 22, 22, 23, blue[5])
    fill(img, 18, 24, 22, 26, blue[3])
    px(img, 19, 25, white[6])
    px(img, 21, 25, white[6])
    # Peach/pink cream jars
    fill(img, 24, 23, 27, 24, white[6])
    fill(img, 24, 25, 27, 26, pink[4])

    # Front lip of lower gondola base & recessed dark kickplate
    hline(img, 3, 28, 27, white[5])
    hline(img, 4, 27, 28, steel[2])

    return img


# ---------------------------------------------------------------------------
# 5. mc-in-r11-shop-used-shelf (32x32) — Secondhand thrift shelf: lamp, radio, toys, cassettes, tags
# ---------------------------------------------------------------------------
def gen_used_shelf() -> Image.Image:
    img = new_canvas(2, 2)
    wood = P["wood"]
    cedar = P["cedar"]
    darkwood = P["darkwood"]
    cha = P["cha"]
    steel = P["steel"]
    kuro = P["kuro"]
    orange = P["orange"]
    red = P["red"]
    teal = P["teal"]
    blue = P["blue"]
    pink = P["pink"]
    white = P["white"]
    cream = P["cream"]
    ink = P["ink"]

    # Ground contact shadow
    fill(img, 4, 29, 29, 30, ink[0])

    # Open metal-and-wood thrift rack posts (legs protrude cleanly at y=28..30)
    vline(img, 3, 9, 30, steel[1])
    vline(img, 4, 9, 30, steel[3])
    vline(img, 27, 9, 30, steel[2])
    vline(img, 28, 9, 30, steel[0])

    # 3/4 Top wooden shelf plank (x=3..28, y=8..12: 5px deep worn cedar board)
    fill(img, 3, 8, 28, 12, darkwood[1])
    fill(img, 4, 9, 27, 11, cedar[4])
    hline(img, 4, 27, 9, cedar[3])
    hline(img, 4, 27, 11, cedar[5])
    hline(img, 4, 27, 12, wood[2])

    # Vintage props sitting ON TOP of shelf (y=1..10 — bold, asymmetric silhouette!)
    # Left top: Retro dome-shade table lamp (x=5..12, y=2..10)
    fill(img, 7, 9, 10, 10, cha[5])     # brass lamp base
    vline(img, 8, 7, 9, orange[4])      # brass stem
    vline(img, 9, 7, 9, cha[3])
    # Pleated warm amber lampshade with elliptical top opening
    hline(img, 7, 10, 2, orange[5])
    fill(img, 6, 3, 11, 4, orange[4])
    fill(img, 5, 5, 12, 6, orange[3])
    vline(img, 6, 3, 6, orange[5])
    vline(img, 8, 3, 6, orange[5])
    px(img, 8, 2, cream[5])             # bulb glow at top opening

    # Right top: Vintage boombox / transistor radio + diagonal silver antenna (x=15..26, y=1..10)
    # Diagonal telescopic antenna rising to top-right (y=1..5)
    for i in range(5):
        px(img, 21 + i, 5 - i, white[5])
    px(img, 25, 1, orange[4])           # antenna tip
    # Radio carry handle
    hline(img, 17, 23, 4, steel[3])
    px(img, 17, 5, steel[2])
    px(img, 23, 5, steel[2])
    # Radio boxy 3/4 body (top bevel y=5..6, front y=7..10)
    fill(img, 15, 5, 25, 10, kuro[0])
    hline(img, 16, 24, 6, steel[4])
    fill(img, 16, 7, 24, 9, steel[2])
    # Dual dark speaker cones + glowing tuner scale
    fill(img, 16, 8, 17, 9, kuro[1])
    fill(img, 23, 8, 24, 9, kuro[1])
    hline(img, 19, 21, 7, cream[5])
    px(img, 20, 7, red[4])              # red tuning needle
    fill(img, 19, 8, 21, 9, kuro[2])    # tape deck window

    # Handwritten dangling price tag on top shelf lip (x=12..14, y=11..13)
    fill(img, 12, 11, 14, 13, white[6])
    px(img, 13, 12, red[3])

    # Middle shelf interior & plank (y=13..20)
    fill(img, 5, 13, 26, 19, darkwood[1])
    hline(img, 5, 26, 13, darkwood[0])
    # Middle wooden shelf lip (y=19..20)
    hline(img, 4, 27, 19, cedar[5])
    hline(img, 4, 27, 20, wood[2])

    # Middle shelf items:
    # 1) Retro tin robot toy (x=6..10, y=14..18)
    fill(img, 7, 14, 9, 15, teal[4])
    px(img, 7, 14, orange[5])  # robot eye
    px(img, 9, 14, orange[5])  # robot eye
    px(img, 8, 13, red[4])     # head antenna
    fill(img, 6, 16, 10, 18, teal[3])
    fill(img, 7, 16, 9, 17, red[3])  # chest meter
    # 2) Stack of colorful cassette tape cases (x=12..18, y=15..18)
    hline(img, 12, 17, 15, pink[4])
    hline(img, 12, 17, 16, blue[4])
    hline(img, 12, 17, 17, orange[4])
    hline(img, 12, 17, 18, teal[4])
    vline(img, 13, 15, 18, white[6])  # cassette spine labels
    # Upright cassette tape leaning next to stack
    fill(img, 19, 15, 21, 18, kuro[2])
    hline(img, 19, 21, 16, orange[5])
    # 3) Vintage rangefinder camera (x=22..25, y=16..18)
    fill(img, 22, 16, 25, 18, kuro[1])
    hline(img, 22, 25, 16, steel[5])
    px(img, 24, 17, steel[4])
    # Handwritten yellow/cream price tag on middle shelf (x=16..18, y=19..21)
    fill(img, 16, 19, 18, 21, orange[5])
    px(img, 17, 20, darkwood[0])

    # Lower shelf interior & plank (y=21..28)
    fill(img, 5, 21, 26, 27, darkwood[1])
    hline(img, 5, 26, 21, darkwood[0])
    hline(img, 4, 27, 27, cedar[5])
    hline(img, 4, 27, 28, wood[1])

    # Lower shelf items:
    # Cardboard dig-box with colorful vinyl LP sleeves sticking up (x=6..14, y=22..26)
    vline(img, 7, 22, 24, red[4])
    vline(img, 8, 22, 24, white[5])
    vline(img, 9, 21, 24, blue[4])
    vline(img, 10, 22, 24, orange[5])
    vline(img, 12, 22, 24, teal[4])
    fill(img, 6, 24, 13, 26, cha[5])
    hline(img, 6, 13, 24, cha[6])
    # Handwritten tag stuck on cardboard crate
    fill(img, 8, 25, 10, 26, white[6])
    px(img, 9, 25, red[3])

    # Retro twin-bell alarm clock & game cartridges on lower-right (x=16..25, y=22..26)
    disc(img, 18, 24.5, 2.0, 2.0, red[3])
    px(img, 18, 24, white[6])
    px(img, 17, 22, orange[5])  # left bell
    px(img, 19, 22, orange[5])  # right bell
    # Cartridge stack with price sticker
    fill(img, 21, 23, 25, 26, steel[3])
    hline(img, 22, 24, 23, blue[4])
    hline(img, 22, 24, 25, pink[4])
    fill(img, 23, 27, 25, 29, white[6])
    px(img, 24, 28, red[3])

    return img


# ---------------------------------------------------------------------------
# 6. mc-in-r11-svc-salon-basin (32x32) — Reclining salon chair, ceramic shampoo basin, faucet, bottle caddy
# ---------------------------------------------------------------------------
def gen_salon_basin() -> Image.Image:
    img = new_canvas(2, 2)
    white = P["white"]
    coolwhite = P["coolwhite"]
    glass = P["glass"]
    steel = P["steel"]
    kuro = P["kuro"]
    navy = P["navy"]
    teal = P["teal"]
    pink = P["pink"]
    orange = P["orange"]
    ink = P["ink"]

    # Ground contact shadows for reclining chair pedestal & side bottle caddy
    disc(img, 13, 29, 8.0, 2.0, ink[0])
    fill(img, 22, 24, 30, 26, ink[0])

    # --- Back-upper Ceramic Shampoo Washbasin on dark plumbing pedestal (x=5..21, y=2..14) ---
    # Dark plumbing shroud column behind/under basin
    fill(img, 9, 9, 17, 15, kuro[0])
    fill(img, 10, 10, 16, 14, kuro[2])
    # Sculpted glossy white porcelain tilting bowl with crisp dark outer contour
    disc(img, 13, 7.3, 7.6, 5.3, steel[1])
    disc(img, 13, 7.1, 6.8, 4.5, white[5])
    disc(img, 12.7, 6.7, 6.0, 3.8, white[6])
    # Concave inner porcelain basin well (shaded cool blue-grey ceramic depth)
    disc(img, 13, 6.9, 4.7, 2.7, coolwhite[3])
    disc(img, 13.3, 7.2, 3.6, 1.9, coolwhite[2])
    px(img, 13, 7, steel[1])     # central chrome drain strainer
    px(img, 12, 7, steel[4])
    # Specular water/glaze highlight inside bowl
    px(img, 10, 5, white[6])
    px(img, 11, 5, glass[6])

    # Chrome single-lever mixer faucet (top-left of bowl rim: x=8..10, y=1..5)
    fill(img, 8, 1, 10, 4, steel[0])
    vline(img, 9, 2, 5, steel[5])
    px(img, 9, 2, white[6])
    px(img, 10, 2, steel[6])     # faucet lever
    px(img, 10, 4, steel[4])     # spout tip over bowl
    # Handheld shampoo sprayer head & black hose on right rim (x=16..18, y=4..7)
    fill(img, 16, 4, 17, 5, steel[5])
    px(img, 16, 4, white[6])
    px(img, 17, 6, kuro[1])
    px(img, 17, 7, kuro[1])

    # Black cushioned U-shaped rubber neck-rest notch on front rim of bowl (x=11..15, y=10..12)
    fill(img, 11, 10, 15, 12, kuro[1])
    hline(img, 12, 14, 10, kuro[0])
    px(img, 11, 10, kuro[3])
    px(img, 15, 10, kuro[3])

    # --- Asymmetric Salon Side Caddy with shampoo pump bottles & white towels (x=22..29, y=9..25) ---
    fill(img, 22, 11, 29, 24, steel[0])
    # Top tray (3/4 surface y=11..14)
    fill(img, 23, 12, 28, 14, steel[4])
    hline(img, 23, 28, 14, steel[6])
    # Three salon pump bottles standing on top tray (y=8..13)
    fill(img, 23, 9, 24, 13, teal[4])
    px(img, 23, 8, white[6])
    fill(img, 25, 10, 26, 13, pink[4])
    px(img, 25, 9, white[6])
    fill(img, 27, 9, 28, 13, orange[4])
    px(img, 27, 8, white[6])
    # Lower open towel cubby with rolled white salon towels (y=16..23)
    fill(img, 23, 16, 28, 22, steel[1])
    fill(img, 24, 17, 25, 19, white[6])
    fill(img, 26, 17, 27, 19, coolwhite[4])
    fill(img, 24, 20, 27, 21, white[5])
    hline(img, 23, 28, 23, steel[4])

    # --- Plush Reclining Salon Chair extending forward in 3/4 view (x=3..21, y=12..29) ---
    # Heavy brushed-chrome circular pedestal base under chair (x=8..18, y=26..29)
    disc(img, 13, 28, 5.0, 1.5, steel[2])
    hline(img, 10, 16, 28, steel[5])
    fill(img, 12, 25, 14, 27, steel[3])

    # Reclined padded leather backrest sloping down from neck-rest (x=6..19, y=12..18)
    fill(img, 6, 12, 19, 18, kuro[0])
    fill(img, 7, 12, 18, 17, navy[1])
    fill(img, 8, 13, 17, 16, navy[2])
    hline(img, 8, 16, 13, navy[3])   # upper-left leather highlight
    hline(img, 7, 18, 15, kuro[1])   # quilted lumbar stitch seam

    # Deep 3/4 horizontal seat cushion (x=6..19, y=18..23 — 6px deep top plane!)
    fill(img, 6, 18, 19, 23, kuro[0])
    fill(img, 7, 18, 18, 22, navy[2])
    fill(img, 8, 19, 16, 21, navy[3])
    hline(img, 7, 18, 22, navy[4])   # seat front roll highlight

    # Raised angled legrest / calf cushion at front (x=6..19, y=23..27)
    fill(img, 6, 23, 19, 26, kuro[0])
    fill(img, 7, 23, 18, 25, navy[1])
    hline(img, 8, 17, 24, navy[2])

    # Flanking curved chrome + padded salon armrests (left x=4..6, right x=19..21, y=15..23)
    # Left armrest (brighter upper-left light)
    fill(img, 4, 15, 6, 23, steel[0])
    fill(img, 4, 15, 5, 19, steel[5])
    px(img, 4, 15, white[6])
    vline(img, 5, 20, 22, steel[4])
    # Right armrest
    fill(img, 19, 15, 21, 23, steel[0])
    fill(img, 19, 15, 20, 19, steel[4])
    px(img, 19, 15, steel[6])
    vline(img, 20, 20, 22, steel[3])

    return img


# ---------------------------------------------------------------------------
# 7. mc-in-r11-clinic-pet-kennels (32x48) — Two-tier stainless vet recovery kennels: sleepy cat & dog
# ---------------------------------------------------------------------------
def gen_pet_kennels() -> Image.Image:
    img = new_canvas(2, 3)
    steel = P["steel"]
    coolwhite = P["coolwhite"]
    white = P["white"]
    cream = P["cream"]
    blue = P["blue"]
    teal = P["teal"]
    pink = P["pink"]
    orange = P["orange"]
    cha = P["cha"]
    darkwood = P["darkwood"]
    green = P["green"]
    red = P["red"]
    glass = P["glass"]
    ink = P["ink"]

    # Ground contact shadow
    fill(img, 3, 45, 30, 46, ink[0])
    vline(img, 30, 13, 45, ink[0])

    # Locking hospital caster wheels at bottom corners (y=43..46)
    for lx in (4, 25):
        fill(img, lx, 43, lx + 2, 46, steel[0])
        px(img, lx + 1, 44, steel[4])
        px(img, lx + 1, 45, steel[2])

    # Main stainless-steel kennel bank body (x=2..29, y=6..43)
    fill(img, 2, 6, 29, 43, steel[0])

    # 3/4 Brushed stainless-steel top plane (y=7..12, 6px deep)
    fill(img, 3, 7, 28, 12, steel[4])
    hline(img, 3, 28, 7, steel[3])
    hline(img, 5, 16, 9, steel[5])
    hline(img, 18, 26, 10, steel[5])
    hline(img, 3, 28, 12, steel[6])  # bright front bevel
    hline(img, 3, 28, 13, steel[1])  # under-lip shadow

    # Vet supplies ON TOP of kennel bank (y=2..10 — breaks rectangular top silhouette!)
    # Left top: Stack of folded mint-teal clinic towels + pet medicine bottle
    fill(img, 5, 7, 12, 10, teal[1])
    fill(img, 6, 8, 11, 9, teal[4])
    hline(img, 6, 11, 6, teal[5])
    hline(img, 6, 11, 7, teal[3])
    # Amber medicine bottle & white spray bottle next to towels (y=3..9)
    fill(img, 13, 6, 14, 9, orange[3])
    px(img, 13, 5, white[6])
    fill(img, 15, 4, 16, 9, white[5])
    px(img, 15, 3, teal[4])
    px(img, 16, 3, teal[4])
    # Right top: Pastel blue pet travel carrier / supply basket (x=19..26, y=3..10)
    fill(img, 19, 4, 26, 10, blue[1])
    fill(img, 20, 5, 25, 6, blue[4])
    fill(img, 20, 7, 25, 9, coolwhite[4])
    hline(img, 21, 24, 3, blue[2])  # carrier top handle
    px(img, 21, 8, steel[2])
    px(img, 23, 8, steel[2])

    # Outer stainless frame pillars & central horizontal divider beam (y=27..29)
    fill(img, 3, 14, 4, 42, coolwhite[3])
    vline(img, 3, 14, 42, coolwhite[4])
    fill(img, 27, 14, 28, 42, steel[3])
    fill(img, 3, 27, 28, 29, coolwhite[3])
    hline(img, 3, 28, 27, coolwhite[5])
    hline(img, 3, 28, 29, steel[2])
    fill(img, 3, 41, 28, 42, steel[3])
    hline(img, 3, 28, 41, coolwhite[4])

    # ==================== UPPER TIER KENNEL (y=14..26): Sleepy curled ginger/white cat ====================
    fill(img, 5, 14, 26, 26, steel[1])
    hline(img, 5, 26, 14, ink[0])
    # 3/4 visible stainless cage floor inside upper compartment (y=23..26)
    fill(img, 5, 23, 26, 26, steel[2])
    # Soft pink fleece pet mat on floor (x=7..21, y=22..25)
    fill(img, 7, 23, 21, 25, pink[3])
    hline(img, 8, 20, 22, pink[4])

    # Cute curled-up sleepy ginger-and-white cat resting on the pink mat (x=9..19, y=17..24)
    # Coiled body & fluffy tail wrapped forward
    fill(img, 12, 19, 18, 23, orange[4])
    hline(img, 13, 17, 19, orange[5])
    px(img, 15, 20, orange[3])       # tabby stripe
    px(img, 17, 21, orange[3])       # tabby stripe
    hline(img, 13, 18, 23, white[5]) # curled tail tip & belly
    px(img, 18, 23, white[6])
    # Cat head with pointed ears on left (x=9..13, y=17..22)
    px(img, 9, 17, orange[4])        # left cat ear
    px(img, 12, 17, orange[4])       # right cat ear
    px(img, 9, 18, pink[4])
    px(img, 12, 18, pink[4])
    fill(img, 9, 18, 13, 22, orange[4])
    fill(img, 10, 21, 12, 22, white[6])  # white muzzle & tucked paws
    # Closed sleepy curved eyes (- -)
    px(img, 10, 20, darkwood[1])
    px(img, 12, 20, darkwood[1])
    px(img, 11, 21, pink[3])         # tiny pink nose

    # Small ceramic water dish on right of upper cage (x=22..24, y=23..25)
    fill(img, 22, 23, 24, 25, blue[4])
    px(img, 23, 23, glass[6])

    # Wire mesh cage door bars over upper kennel (spaced cleanly at x=6, 11, 16, 20, 25 so cat face is unobstructed!)
    for bx in (6, 15, 19, 25):
        vline(img, bx, 14, 26, coolwhite[4])
    # Horizontal cross wire near top (y=16) & heavy slide-bolt latch + patient chart clip on right
    hline(img, 5, 26, 16, steel[4])
    # Clipped medical chart card on upper cage door (x=21..24, y=16..20)
    fill(img, 21, 16, 24, 20, white[6])
    hline(img, 21, 24, 16, green[4])
    hline(img, 22, 23, 18, steel[3])
    # Heavy stainless latch handle at x=5..7, y=19..21
    fill(img, 5, 19, 7, 20, steel[5])

    # ==================== LOWER TIER KENNEL (y=30..40): Sleepy floppy-eared golden puppy ====================
    fill(img, 5, 30, 26, 40, steel[1])
    hline(img, 5, 26, 30, ink[0])
    # 3/4 cage floor + sky-blue orthopedic pad
    fill(img, 5, 37, 26, 40, steel[2])
    fill(img, 7, 37, 23, 39, blue[3])
    hline(img, 8, 22, 36, blue[4])

    # Sleepy floppy-eared golden/tan dog lying chin-down on blue pad (x=10..22, y=33..39)
    # Dog body lying down (x=11..19, y=34..38)
    fill(img, 11, 35, 18, 38, cha[5])
    hline(img, 12, 17, 34, cha[6])
    px(img, 10, 37, cha[6])          # wagging tail tucked at left
    # Dog head & paws resting toward right-center (x=16..22, y=33..38)
    fill(img, 17, 33, 21, 37, cha[6])
    vline(img, 16, 34, 37, cha[3])   # floppy dark-brown left ear
    vline(img, 21, 34, 37, cha[3])   # floppy dark-brown right ear
    fill(img, 18, 36, 20, 38, cream[5])  # snout + front paws
    px(img, 18, 35, darkwood[1])     # sleepy closed eye
    px(img, 20, 35, darkwood[1])     # sleepy closed eye
    px(img, 19, 36, darkwood[0])     # black button nose
    # Tiny red food bowl on left (x=7..9, y=38..39)
    fill(img, 7, 38, 9, 39, red[3])
    px(img, 8, 38, cha[4])

    # Wire mesh cage door bars over lower kennel (clean spacing avoiding puppy's eyes/nose: x=6, 11, 15, 23, 25)
    for bx in (6, 11, 15, 23, 25):
        vline(img, bx, 30, 40, coolwhite[4])
    hline(img, 5, 26, 32, steel[4])
    # Patient chart card on left of lower cage (x=7..10, y=31..35)
    fill(img, 7, 31, 10, 35, white[6])
    hline(img, 7, 10, 31, blue[4])
    hline(img, 8, 9, 33, steel[3])
    # Heavy latch handle
    fill(img, 24, 35, 26, 36, steel[5])

    return img


# ---------------------------------------------------------------------------
# 8. mc-in-r11-food-grill-table (32x48) — Yakiniku table: round charcoal grill, meat plate, tongs, ceiling duct
# ---------------------------------------------------------------------------
def gen_food_grill_table() -> Image.Image:
    img = new_canvas(2, 3)
    steel = P["steel"]
    ibushi = P["ibushi"]
    kuro = P["kuro"]
    cha = P["cha"]
    wood = P["wood"]
    darkwood = P["darkwood"]
    red = P["red"]
    pink = P["pink"]
    orange = P["orange"]
    aka = P["aka"]
    green = P["green"]
    white = P["white"]
    coolwhite = P["coolwhite"]
    ink = P["ink"]

    # ==================== CEILING EXHAUST DUCT (y=0..18) ====================
    # Ceiling flange collar at y=0..1
    fill(img, 11, 0, 20, 1, steel[1])
    hline(img, 12, 19, 0, steel[4])
    # Cylindrical flexible silver/gunmetal duct pipe descending (x=13..18, y=2..12)
    for y in range(2, 13):
        px(img, 12, y, steel[0])
        px(img, 13, y, steel[3])
        px(img, 14, y, steel[5] if y % 2 == 0 else steel[4])
        px(img, 15, y, white[5] if y % 2 == 0 else steel[5])
        px(img, 16, y, steel[4] if y % 2 == 0 else steel[3])
        px(img, 17, y, steel[2])
        px(img, 18, y, steel[1])
        px(img, 19, y, steel[0])
    # Adjustable damper collar & side pull handle at y=7..9 (clean dark outline)
    fill(img, 12, 7, 20, 9, steel[0])
    hline(img, 12, 19, 8, cha[5])
    px(img, 20, 8, orange[5])  # brass damper knob

    # Flared conical exhaust hood bell (y=13..18, widens to x=8..23 with curved 3/4 elliptical rim)
    for dy, hw in enumerate((5, 6, 7, 8)):
        yy = 13 + dy
        x0, x1 = 15 - hw, 16 + hw
        px(img, x0, yy, steel[0])
        px(img, x0 + 1, yy, steel[4])
        fill(img, x0 + 2, yy, 15, yy, steel[5])
        px(img, 14, yy, white[5])
        fill(img, 16, yy, x1 - 1, yy, steel[3])
        px(img, x1, yy, steel[0])
    # Curved 3/4 elliptical bottom rim & dark recessed suction mouth of hood
    px(img, 8, 16, cha[5])
    px(img, 23, 16, cha[4])
    hline(img, 9, 22, 17, cha[5])     # warm copper/brass grease rim accent!
    hline(img, 10, 21, 18, kuro[0])
    hline(img, 10, 21, 16, steel[2])

    # Wisps of savory grill smoke being drawn upward into the hood (y=19..21)
    px(img, 14, 19, coolwhite[4])
    px(img, 17, 20, coolwhite[3])
    px(img, 15, 21, coolwhite[5])

    # ==================== YAKINIKU TABLE & STOOLS (y=22..46) ====================
    # Ground contact shadow
    fill(img, 3, 45, 29, 46, ink[0])
    fill(img, 1, 39, 4, 41, ink[0])
    fill(img, 28, 39, 30, 41, ink[0])

    # Tucked cushioned wooden stools peeking out on left & right (non-boxy silhouette!)
    # Left stool (x=1..4, y=29..40)
    fill(img, 1, 29, 4, 34, darkwood[1])
    fill(img, 2, 30, 4, 32, red[3])      # red izakaya stool cushion (3/4 top)
    hline(img, 2, 4, 30, red[4])
    hline(img, 2, 4, 33, cha[4])         # wooden seat frame
    fill(img, 2, 35, 3, 40, darkwood[1])
    vline(img, 2, 35, 39, cha[3])
    # Right stool (x=27..30, y=29..40)
    fill(img, 27, 29, 30, 34, darkwood[1])
    fill(img, 27, 30, 29, 32, red[2])
    hline(img, 27, 29, 30, red[3])
    hline(img, 27, 29, 33, cha[3])
    fill(img, 28, 35, 29, 40, darkwood[1])
    vline(img, 28, 35, 39, cha[2])

    # Pedestal smoke-box column & sturdy wooden table legs under table (y=38..45)
    fill(img, 11, 39, 20, 45, darkwood[1])  # central under-table grill exhaust box
    fill(img, 12, 39, 19, 44, darkwood[2])
    vline(img, 13, 40, 44, wood[3])
    # Corner wooden legs
    fill(img, 5, 39, 7, 45, darkwood[1])
    vline(img, 6, 39, 44, cha[3])
    fill(img, 24, 39, 26, 45, darkwood[1])
    vline(img, 25, 39, 44, cha[2])

    # Thick seasoned wood yakiniku tabletop (x=4..27, y=23..38)
    fill(img, 4, 23, 27, 38, darkwood[1])
    # 3/4 Top surface (13px deep: y=24..36)
    fill(img, 5, 24, 26, 36, cha[4])
    hline(img, 5, 26, 24, cha[5])
    # Subtle wood plank grain lines
    hline(img, 6, 12, 27, cha[5])
    hline(img, 19, 25, 26, cha[3])
    hline(img, 6, 11, 33, cha[3])
    hline(img, 20, 25, 34, cha[5])
    # Front bevel & thick wooden apron (y=36..38)
    hline(img, 5, 26, 36, cha[6])
    hline(img, 5, 26, 37, cha[3])
    hline(img, 5, 26, 38, darkwood[1])

    # --- Sunken Round Charcoal Grill (cx=15.5, cy=30, 10x7 ellipse) ---
    disc(img, 15.5, 30.0, 5.2, 3.6, kuro[1])     # cast-iron outer bezel ring
    disc(img, 15.5, 30.0, 4.1, 2.7, kuro[0])     # charcoal pit
    # Glowing red/orange binchotan charcoal embers inside
    for gx, gy, gc in (
        (13, 30, red[3]), (14, 29, orange[4]), (15, 30, orange[5]),
        (16, 31, orange[4]), (17, 29, red[4]), (18, 30, orange[3]),
        (14, 31, red[4]), (16, 29, orange[5]),
    ):
        px(img, gx, gy, gc)
    # Crosshatched stainless grill mesh lines + sizzling beef slices on grate!
    for mx in (13, 15, 17):
        vline(img, mx, 28, 32, steel[4])
    hline(img, 12, 19, 30, steel[4])
    # Two sizzling meat slices cooking on grill
    fill(img, 13, 29, 14, 30, aka[5])
    px(img, 14, 29, aka[6])
    fill(img, 16, 30, 17, 31, cha[5])
    px(img, 17, 30, red[4])

    # --- Platter of marbled raw yakiniku beef on left of tabletop (x=5..10, y=26..31) ---
    fill(img, 5, 26, 10, 31, white[3])
    fill(img, 6, 27, 9, 30, white[6])
    px(img, 6, 27, green[4])  # shiso/lettuce leaf garnish
    px(img, 7, 27, green[5])
    # Slices of bright red beef with pink/white marbling
    hline(img, 7, 9, 28, red[3])
    px(img, 8, 28, pink[5])
    hline(img, 6, 9, 29, red[4])
    px(img, 7, 29, white[6])
    hline(img, 7, 9, 30, red[3])

    # --- Silver metal grilling tongs on right of grill (x=21..25, y=29..34) ---
    px(img, 24, 33, steel[5])
    px(img, 23, 32, steel[6])
    px(img, 22, 31, steel[5])
    px(img, 21, 30, steel[4])
    px(img, 23, 31, steel[5])
    px(img, 22, 29, steel[6])

    # --- Dipping sauce bowls (tare) & chopsticks (front & top-right) ---
    # Top-right small white dish & dark soy tare bowl
    fill(img, 21, 25, 23, 27, white[5])
    px(img, 22, 26, orange[4])
    fill(img, 24, 26, 25, 27, kuro[2])
    px(img, 24, 26, cha[3])
    # Front guest setting: small bowl + wooden chopsticks (x=12..19, y=34..35)
    fill(img, 8, 33, 10, 35, white[5])
    px(img, 9, 34, cha[3])
    hline(img, 13, 18, 35, cha[7])

    return img


# ---------------------------------------------------------------------------
# 9. mc-in-r11-pub-fire-locker (32x48) — Open grey firefighter turnout locker: orange suit, helmet, boots
# ---------------------------------------------------------------------------
def gen_fire_locker() -> Image.Image:
    img = new_canvas(2, 3)
    steel = P["steel"]
    ibushi = P["ibushi"]
    asphalt = P["asphalt"]
    kuro = P["kuro"]
    orange = P["orange"]
    red = P["red"]
    white = P["white"]
    cream = P["cream"]
    foliage = P["foliage"]
    glass = P["glass"]
    ink = P["ink"]

    # Ground contact shadow
    fill(img, 3, 45, 30, 46, ink[0])
    vline(img, 30, 12, 45, ink[0])

    # Sturdy bolted steel corner legs (y=43..46)
    fill(img, 3, 43, 5, 46, steel[0])
    px(img, 4, 44, steel[4])
    fill(img, 26, 43, 28, 46, steel[0])
    px(img, 27, 44, steel[3])

    # Main heavy-duty grey steel turnout gear locker frame (x=2..29, y=6..43)
    fill(img, 2, 6, 29, 43, steel[0])

    # 3/4 Industrial grey steel top roof (y=7..12, 6px deep)
    fill(img, 3, 7, 28, 12, steel[3])
    hline(img, 3, 28, 7, steel[2])
    hline(img, 5, 25, 9, steel[4])
    hline(img, 3, 28, 12, steel[5])
    hline(img, 3, 28, 13, steel[1])

    # Firehouse gear ON TOP of locker roof (y=3..10 — non-boxy top silhouette!)
    # Left top: 3/4 Flat-lying coiled canvas fire hose roll + brass nozzle (x=5..15, y=4..10)
    disc(img, 9.5, 7.5, 4.6, 2.7, steel[0])
    disc(img, 9.5, 7.2, 3.9, 2.1, cream[4])
    disc(img, 9.5, 7.0, 2.5, 1.3, cream[2])
    hline(img, 7, 11, 6, white[6])
    px(img, 9, 7, steel[1])
    # Brass fire-hose nozzle extending forward-right (x=12..15, y=8..9)
    fill(img, 12, 8, 15, 9, steel[0])
    hline(img, 12, 14, 8, orange[4])
    px(img, 15, 8, orange[5])
    # Right top: Red emergency rescue kit duffel bag (x=17..26, y=4..10)
    fill(img, 17, 5, 26, 10, red[0])
    fill(img, 18, 6, 25, 9, red[3])
    hline(img, 18, 25, 6, red[4])
    hline(img, 20, 23, 4, kuro[1])  # carry strap handle on top of duffel!
    # White cross emblem on red rescue bag
    hline(img, 20, 22, 8, white[6])
    vline(img, 21, 7, 9, white[6])

    # Locker vertical steel side walls & center divider partition (x=15..16)
    fill(img, 3, 14, 4, 42, steel[4])
    fill(img, 27, 14, 28, 42, steel[3])
    fill(img, 15, 14, 16, 41, steel[3])
    vline(img, 15, 14, 41, steel[4])

    # Upper helmet cubby shelf divider at y=20..21 with firefighter nameplates
    fill(img, 4, 20, 27, 21, steel[3])
    hline(img, 4, 27, 20, steel[5])
    fill(img, 7, 20, 11, 20, white[5])   # nameplate bay 1
    fill(img, 19, 20, 23, 20, white[5])  # nameplate bay 2

    # ==================== UPPER HELMET CUBBIES (y=14..19) ====================
    fill(img, 5, 14, 14, 19, asphalt[1])
    fill(img, 17, 14, 26, 19, asphalt[1])
    # Bay 1 Helmet: Bright orange firefighter helmet with white eagle shield & visor
    fill(img, 7, 15, 12, 18, orange[4])
    hline(img, 8, 11, 14, orange[5])
    hline(img, 6, 13, 18, orange[3])     # rear/side brim
    fill(img, 9, 15, 10, 16, white[6])   # front badge shield
    hline(img, 8, 11, 17, glass[4])      # protective face visor
    # Bay 2 Helmet: Yellow-amber chief/rescue helmet
    fill(img, 19, 15, 24, 18, orange[5])
    hline(img, 20, 23, 14, white[6])
    hline(img, 18, 25, 18, orange[4])
    px(img, 21, 16, red[3])              # red shield emblem
    hline(img, 20, 23, 17, glass[4])

    # ==================== MAIN HANGING GEAR BAYS (y=22..37) ====================
    # Perforated dark steel grid backwall inside both open bays
    for x0, x1 in ((5, 14), (17, 26)):
        fill(img, x0, 22, x1, 37, asphalt[1])
        hline(img, x0, x1, 22, ink[0])
        for gy in range(24, 37, 2):
            for gx in range(x0 + 1, x1, 2):
                px(img, gx, gy, asphalt[2])

    # Bay 1 (left, x=6..13, y=23..36): Full hanging ORANGE firefighter turnout bunker coat!
    px(img, 9, 22, steel[5])             # coat hook
    fill(img, 8, 23, 11, 24, kuro[1])    # dark protective storm collar
    # Shoulders & sleeves + torso in vivid orange
    fill(img, 6, 24, 13, 35, orange[3])
    fill(img, 7, 24, 11, 34, orange[4])
    vline(img, 6, 25, 33, orange[4])     # left sleeve highlight
    vline(img, 13, 25, 33, orange[2])    # right sleeve shadow
    vline(img, 9, 25, 35, kuro[1])       # central storm-flap zipper line
    # High-visibility lime-silver reflective triple trim bands across chest, hem & cuffs!
    hline(img, 6, 13, 28, foliage[6])
    hline(img, 7, 12, 29, white[6])
    hline(img, 6, 13, 33, foliage[6])
    hline(img, 7, 12, 34, white[6])

    # Bay 2 (right, x=17..26, y=23..36): Orange bunker coat + contrasting Silver/Blue SCBA oxygen tank & axe!
    # Hanging orange turnout jacket on left half of bay 2 (x=17..21)
    px(img, 19, 22, steel[5])
    fill(img, 17, 24, 21, 35, orange[3])
    vline(img, 18, 24, 34, orange[4])
    hline(img, 17, 21, 28, foliage[6])
    hline(img, 17, 21, 29, white[6])
    hline(img, 17, 21, 33, white[6])
    vline(img, 22, 23, 36, ink[0])       # crisp separation shadow between coat and SCBA cylinder!
    # Brushed silver/white SCBA air cylinder & red fire axe mounted on right side of bay 2 (x=23..26)
    px(img, 24, 23, orange[5])           # brass tank valve gauge
    fill(img, 23, 24, 25, 31, steel[5])  # silver-white air cylinder
    vline(img, 23, 25, 30, white[6])
    hline(img, 23, 25, 27, kuro[1])      # black harness strap
    # Fire axe wooden handle & red axe head below/beside
    vline(img, 25, 30, 36, orange[4])
    fill(img, 23, 32, 25, 33, red[3])
    px(img, 23, 32, white[6])            # polished axe blade edge

    # ==================== BOTTOM BOOT DECK (y=38..43) ====================
    fill(img, 3, 38, 28, 43, steel[1])
    hline(img, 4, 27, 38, steel[3])
    # Pair 1 bunker boots (x=6..12, y=38..42): heavy black rubber with bright orange top & toe trim
    fill(img, 6, 38, 8, 42, kuro[1])
    hline(img, 6, 8, 38, orange[4])
    px(img, 6, 42, orange[4])
    fill(img, 10, 38, 12, 42, kuro[1])
    hline(img, 10, 12, 38, orange[4])
    px(img, 10, 42, orange[4])
    # Pair 2 bunker boots (x=18..24, y=38..42)
    fill(img, 18, 38, 20, 42, kuro[1])
    hline(img, 18, 20, 38, orange[5])
    px(img, 18, 42, orange[4])
    fill(img, 22, 38, 24, 42, kuro[1])
    hline(img, 22, 24, 38, orange[5])
    px(img, 22, 42, orange[4])

    # Bottom locker sill lip
    hline(img, 3, 28, 42, steel[4])
    hline(img, 3, 28, 43, steel[0])

    return img


# ---------------------------------------------------------------------------
# 10. mc-in-r11-pub-vault-door (32x48) — Heavy circular steel bank vault door, wheel, bolts, timelock
# ---------------------------------------------------------------------------
def gen_vault_door() -> Image.Image:
    img = new_canvas(2, 3)
    steel = P["steel"]
    concrete = P["concrete"]
    coolwhite = P["coolwhite"]
    ibushi = P["ibushi"]
    kuro = P["kuro"]
    white = P["white"]
    orange = P["orange"]
    cha = P["cha"]
    glass = P["glass"]
    red = P["red"]
    ink = P["ink"]

    # Ground contact shadow under stepped vault frame & threshold ramp
    fill(img, 3, 45, 30, 46, ink[0])
    vline(img, 30, 14, 45, ink[0])

    # ==================== STEPPED 3/4 REINFORCED ARCH PORTAL (y=3..43) ====================
    # Upper stepped lintel crown (x=5..26, y=3..9 — deep 3/4 architectural top plane!)
    fill(img, 5, 3, 26, 9, steel[0])
    fill(img, 6, 4, 25, 8, concrete[3])
    hline(img, 6, 25, 4, concrete[2])
    hline(img, 6, 25, 8, concrete[5])  # top crown front bevel
    # Main wider concrete/armor-steel portal block (x=3..28, y=7..43)
    fill(img, 3, 8, 28, 43, steel[0])
    # 3/4 Portal cornice top shelf (y=8..12, 5px deep)
    fill(img, 4, 8, 27, 12, steel[3])
    hline(img, 6, 25, 9, steel[2])     # shadow cast by upper crown block
    hline(img, 4, 27, 11, steel[4])
    hline(img, 4, 27, 12, steel[6])    # gleaming steel front edge
    hline(img, 4, 27, 13, steel[1])    # eave shadow

    # Portal armor-plate front surround (x=4..27, y=14..42)
    fill(img, 4, 14, 27, 42, concrete[2])
    vline(img, 4, 14, 42, concrete[4])
    vline(img, 27, 14, 42, concrete[1])
    # Rivets along upper steel security header plate (y=15)
    fill(img, 5, 14, 26, 16, steel[2])
    for rx in (6, 10, 21, 25):
        px(img, rx, 15, steel[5])
    # Electronic red/teal status indicator above vault arch (x=14..17, y=14..15)
    fill(img, 14, 14, 17, 15, kuro[0])
    px(img, 15, 15, red[4])
    px(img, 16, 15, glass[5])

    # ==================== MASSIVE CIRCULAR STEEL VAULT DOOR (cx=14.5, cy=28.5, r=12) ====================
    cx, cy = 14.5, 28.5
    # Deep recessed circular vault jamb opening
    disc(img, cx, cy, 11.8, 12.2, ink[0])
    disc(img, cx, cy, 10.8, 11.2, kuro[1])

    # Radial heavy chrome locking bolts engaging into jamb around perimeter (8 piston bolts!)
    bolt_coords = [
        (14, 18, 15, 19),  # 12 o'clock
        (14, 38, 15, 39),  # 6 o'clock
        (4, 24, 6, 25),    # 10 o'clock
        (4, 32, 6, 33),    # 8 o'clock
        (23, 24, 25, 25),  # 2 o'clock
        (23, 32, 25, 33),  # 4 o'clock
        (7, 20, 8, 21),    # 11 o'clock
        (7, 36, 8, 37),    # 7 o'clock
    ]
    for bx0, by0, bx1, by1 in bolt_coords:
        fill(img, bx0, by0, bx1, by1, steel[5])
        px(img, bx0, by0, white[6])

    # Thick circular machined-steel door slab (concentric bevel rings + diagonal brushed sheen)
    disc(img, cx, cy, 9.8, 10.2, steel[1])
    disc(img, cx, cy, 9.0, 9.4, steel[3])
    disc(img, cx - 0.3, cy - 0.3, 8.0, 8.4, steel[4])
    disc(img, cx, cy, 7.0, 7.4, ibushi[4])

    # Diagonal brushed-platinum specular highlight across circular door face
    for d in range(-5, 5):
        px(img, int(13 + d), int(25 + d), steel[6])
        px(img, int(14 + d), int(25 + d), coolwhite[4])

    # Inner recessed precision mechanism ring
    disc(img, cx, cy, 5.4, 5.6, steel[2])
    disc(img, cx, cy, 4.6, 4.8, steel[3])

    # --- Dual Brass & Glass Time-Lock Dials (right side of door face: x=16..19, y=25..31) ---
    fill(img, 16, 25, 19, 32, kuro[1])      # glass-fronted timelock casing
    # Upper brass time-lock dial
    fill(img, 17, 26, 18, 27, orange[4])
    px(img, 17, 26, white[6])
    # Lower brass time-lock dial
    fill(img, 17, 29, 18, 30, orange[4])
    px(img, 17, 29, white[6])
    px(img, 18, 31, glass[5])               # glass reflection

    # --- Iconic Spoked Vault Wheel Handle (centered slightly left at x=12, y=28) ---
    # Drop shadow of wheel onto steel face
    disc(img, 12.5, 29.5, 3.3, 3.3, steel[1])
    # Outer wheel rim
    for wx, wy in (
        (11, 25), (12, 25), (13, 25),
        (11, 31), (12, 31), (13, 31),
        (9, 27), (9, 28), (9, 29),
        (15, 27), (15, 28), (15, 29),
        (10, 26), (14, 26), (10, 30), (14, 30),
    ):
        px(img, wx, wy, white[5] if (wx + wy) < 40 else steel[5])
    # Four radial spokes + gleaming brass/chrome center hub
    hline(img, 10, 14, 28, white[6])
    vline(img, 12, 26, 30, white[6])
    fill(img, 11, 27, 13, 29, steel[4])
    px(img, 12, 28, orange[5])  # brass center cap

    # ==================== MASSIVE EXTERNAL CYLINDRICAL HINGE COLUMN (right: x=24..29, y=16..41) ====================
    # Protrudes outside right edge to x=29 for unmistakable bank-vault silhouette!
    fill(img, 25, 16, 29, 41, steel[0])
    # Upper hinge bracket arm connecting to door
    fill(img, 21, 20, 26, 22, steel[2])
    hline(img, 21, 26, 20, steel[5])
    # Lower hinge bracket arm connecting to door
    fill(img, 21, 35, 26, 37, steel[2])
    hline(img, 21, 26, 35, steel[5])
    # Cylindrical vertical hinge barrel with 3/4 elliptical top cap
    hline(img, 26, 28, 16, white[6])     # elliptical top cap highlight
    hline(img, 26, 28, 17, steel[5])
    vline(img, 26, 18, 40, steel[5])
    vline(img, 27, 18, 40, white[5])     # cylindrical specular ridge
    vline(img, 28, 18, 40, steel[3])
    # Hinge barrel collar bands
    for hy in (21, 28, 36):
        hline(img, 26, 28, hy, orange[4])

    # ==================== PROTRUDING BEVELED STEEL VAULT THRESHOLD RAMP (y=41..45) ====================
    fill(img, 4, 41, 27, 45, steel[0])
    hline(img, 5, 26, 41, steel[4])
    hline(img, 5, 26, 42, coolwhite[4])  # tread plate top
    # Diamond/ribbed anti-slip tread dots
    for tx in range(6, 26, 3):
        px(img, tx, 42, white[6])
    hline(img, 5, 26, 43, steel[3])
    hline(img, 5, 26, 44, steel[2])

    return img


GENERATORS = {
    "mc-in-r11-jp-tea-hearth": gen_jp_tea_hearth,
    "mc-in-r11-kinder-cubby": gen_kinder_cubby,
    "mc-in-r11-school-piano": gen_school_piano,
    "mc-in-r11-shop-drug-gondola": gen_drug_gondola,
    "mc-in-r11-shop-used-shelf": gen_used_shelf,
    "mc-in-r11-svc-salon-basin": gen_salon_basin,
    "mc-in-r11-clinic-pet-kennels": gen_pet_kennels,
    "mc-in-r11-food-grill-table": gen_food_grill_table,
    "mc-in-r11-pub-fire-locker": gen_fire_locker,
    "mc-in-r11-pub-vault-door": gen_vault_door,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item_id, fn in GENERATORS.items():
        img = fn()
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path, format="PNG")
        print(f"wrote {out_path.name} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
