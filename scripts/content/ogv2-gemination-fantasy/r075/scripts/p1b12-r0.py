import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}
TRANSPARENT = (0, 0, 0, 0)


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hline(px, w, h, x1, x2, y, col):
    for x in range(x1, x2 + 1):
        put(px, w, h, x, y, col)


def vline(px, w, h, x, y1, y2, col):
    for y in range(y1, y2 + 1):
        put(px, w, h, x, y, col)


def stamp_grid(px, w, h, x0, y0, rows, cmap):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                put(px, w, h, x0 + dx, y0 + dy, cmap[ch])


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def draw_pretzel_mug_carrier():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    draw = ImageDraw.Draw(img)
    px = img.load()

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cha = PAL["cha"]
    stone = PAL["stone"]
    tile = PAL["tile"]
    white = PAL["white"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under the low oak carrier
    hline(px, w, h, 4, 27, 30, pavement[1])
    hline(px, w, h, 5, 26, 30, pavement[0])
    hline(px, w, h, 7, 24, 30, asphalt[0])
    hline(px, w, h, 2, 29, 29, pavement[1])
    hline(px, w, h, 8, 23, 29, pavement[0])
    hline(px, w, h, 10, 21, 29, asphalt[0])

    # 2. Central vertical oak post rising between the mugs
    for y in range(11, 22):
        put(px, w, h, 14, y, cha[0] if y < 14 else cha[4])
        put(px, w, h, 15, y, cha[6] if y < 15 else cha[5])
        put(px, w, h, 16, y, cha[4] if y < 15 else cha[3])
        put(px, w, h, 17, y, cha[0] if y < 14 else wood[1])

    # 3. Two broad stoneware mugs (left x=5..13, right x=18..26)
    def draw_stoneware_mug(x0, side):
        # Outer C-handle above carrier side wall (y=14..19)
        if side == "left":
            hline(px, w, h, 2, 4, 14, stone[0])
            put(px, w, h, 1, 15, stone[0])
            put(px, w, h, 2, 15, stone[6])
            put(px, w, h, 3, 15, stone[5])
            put(px, w, h, 4, 15, stone[4])
            for hy, shade in ((16, stone[5]), (17, stone[4])):
                put(px, w, h, 1, hy, stone[0])
                put(px, w, h, 2, hy, shade)
                put(px, w, h, 3, hy, stone[0])
                put(px, w, h, 4, hy, TRANSPARENT)
            put(px, w, h, 1, 18, stone[0])
            put(px, w, h, 2, 18, stone[3])
            put(px, w, h, 3, 18, stone[3])
            put(px, w, h, 4, 18, stone[2])
            hline(px, w, h, 2, 4, 19, stone[0])
        else:
            hline(px, w, h, 27, 29, 14, stone[0])
            put(px, w, h, 27, 15, stone[5])
            put(px, w, h, 28, 15, stone[4])
            put(px, w, h, 29, 15, stone[3])
            put(px, w, h, 30, 15, stone[0])
            for hy, shade in ((16, stone[4]), (17, stone[3])):
                put(px, w, h, 27, hy, TRANSPARENT)
                put(px, w, h, 28, hy, stone[0])
                put(px, w, h, 29, hy, shade)
                put(px, w, h, 30, hy, stone[0])
            put(px, w, h, 27, 18, stone[3])
            put(px, w, h, 28, 18, stone[2])
            put(px, w, h, 29, 18, stone[2])
            put(px, w, h, 30, 18, stone[0])
            hline(px, w, h, 27, 29, 19, stone[0])

        # Elliptical 3/4 top plane & hollow stoneware cavity (y=12..16)
        hline(px, w, h, x0 + 2, x0 + 6, 12, stone[0])
        put(px, w, h, x0 + 1, 13, stone[0])
        put(px, w, h, x0 + 2, 13, stone[6])
        put(px, w, h, x0 + 3, 13, stone[6])
        put(px, w, h, x0 + 4, 13, stone[5])
        put(px, w, h, x0 + 5, 13, stone[5])
        put(px, w, h, x0 + 6, 13, stone[4])
        put(px, w, h, x0 + 7, 13, stone[0])

        for ry in (14, 15):
            put(px, w, h, x0 + 0, ry, stone[0])
            put(px, w, h, x0 + 1, ry, stone[6])
            put(px, w, h, x0 + 2, ry, stone[1])
            put(px, w, h, x0 + 3, ry, stone[1] if ry == 14 else stone[2])
            put(px, w, h, x0 + 4, ry, stone[2])
            put(px, w, h, x0 + 5, ry, stone[2] if ry == 14 else stone[3])
            put(px, w, h, x0 + 6, ry, stone[3])
            put(px, w, h, x0 + 7, ry, stone[4])
            put(px, w, h, x0 + 8, ry, stone[0])

        # Front lip of top rim
        rim_front = [
            stone[0], stone[5], white[5], stone[6], stone[5],
            stone[5], stone[4], stone[3], stone[0],
        ]
        for dx, col in enumerate(rim_front):
            put(px, w, h, x0 + dx, 16, col)

        # Cylindrical stoneware body & salt-glaze cobalt band (y=17..21)
        body_shades = [
            stone[0], stone[4], stone[6], stone[6], stone[5],
            stone[4], stone[3], stone[2], stone[0],
        ]
        band_shades = [
            stone[0], tile[3], tile[5], tile[6], tile[4],
            tile[3], tile[2], tile[1], stone[0],
        ]
        for cy in (17, 20, 21):
            for dx, col in enumerate(body_shades):
                put(px, w, h, x0 + dx, cy, col)
        put(px, w, h, x0 + 3, 21, stone[5])
        put(px, w, h, x0 + 5, 17, stone[5])
        for cy in (18, 19):
            for dx, col in enumerate(band_shades):
                put(px, w, h, x0 + dx, cy, col)

    draw_stoneware_mug(5, "left")
    draw_stoneware_mug(18, "right")

    # 4. Low oak carrier (side rims, divider bevel, front rail, plank box & feet)
    # Left & right 3/4 side walls wrapping forward (y=19..22)
    for sy in (20, 21):
        put(px, w, h, 2, sy, wood[0])
        put(px, w, h, 3, sy, wood[6])
        put(px, w, h, 4, sy, wood[5])
        put(px, w, h, 27, sy, wood[5])
        put(px, w, h, 28, sy, wood[4])
        put(px, w, h, 29, sy, wood[0])

    # Center divider top bevel between mugs
    for dy in (19, 20, 21):
        put(px, w, h, 14, dy, wood[2])
        put(px, w, h, 15, dy, wood[6])
        put(px, w, h, 16, dy, wood[5])
        put(px, w, h, 17, dy, wood[1])

    # Dark inner tray shadow crease where mugs rest inside carrier
    hline(px, w, h, 5, 13, 21, wood[0])
    hline(px, w, h, 18, 26, 21, wood[0])

    # Front oak top rail plane (y=22)
    draw.rectangle([2, 22, 29, 28], outline=wood[0], fill=wood[4])
    hline(px, w, h, 3, 14, 22, cedar[5])
    hline(px, w, h, 9, 14, 22, wood[6])
    put(px, w, h, 15, 22, cedar[5])
    put(px, w, h, 16, 22, wood[5])
    hline(px, w, h, 17, 23, 22, wood[5])
    hline(px, w, h, 24, 28, 22, wood[4])

    # Under-rail bevel crease (y=23)
    hline(px, w, h, 3, 28, 23, wood[2])
    put(px, w, h, 3, 23, wood[5])
    put(px, w, h, 4, 23, wood[4])
    put(px, w, h, 27, 23, wood[3])
    put(px, w, h, 28, 23, wood[2])

    # Front oak plank face & joinery (y=24..27)
    for fy in range(24, 28):
        # Left corner post
        put(px, w, h, 3, fy, wood[5])
        put(px, w, h, 4, fy, wood[4])
        # Center divider front stile
        put(px, w, h, 14, fy, wood[2])
        put(px, w, h, 15, fy, wood[5])
        put(px, w, h, 16, fy, wood[3])
        put(px, w, h, 17, fy, wood[1])
        # Right corner post
        put(px, w, h, 27, fy, wood[3])
        put(px, w, h, 28, fy, wood[2])

    # Recessed oak planks on left bay (x=5..13) & right bay (x=18..26)
    hline(px, w, h, 5, 13, 24, wood[5])
    hline(px, w, h, 18, 26, 24, wood[4])
    hline(px, w, h, 5, 13, 25, wood[4])
    hline(px, w, h, 18, 26, 25, wood[3])
    put(px, w, h, 7, 25, wood[5])
    put(px, w, h, 11, 25, wood[3])
    put(px, w, h, 21, 25, wood[4])
    hline(px, w, h, 5, 13, 26, wood[2])
    hline(px, w, h, 18, 26, 26, wood[2])
    hline(px, w, h, 5, 13, 27, wood[3])
    hline(px, w, h, 18, 26, 27, wood[2])

    # Corner oak pegs
    put(px, w, h, 3, 25, wood[1])
    put(px, w, h, 15, 25, wood[2])
    put(px, w, h, 28, 25, wood[1])

    # Stubby oak carrier feet (left x=3..7, right x=24..28 at y=28..29)
    for fx, fcol in ((4, wood[4]), (5, wood[3]), (6, wood[3])):
        put(px, w, h, fx, 28, fcol)
    put(px, w, h, 3, 28, wood[0])
    put(px, w, h, 7, 28, wood[0])
    hline(px, w, h, 3, 7, 29, wood[0])

    for fx, fcol in ((25, wood[3]), (26, wood[2]), (27, wood[2])):
        put(px, w, h, fx, 28, fcol)
    put(px, w, h, 24, 28, wood[0])
    put(px, w, h, 28, 28, wood[0])
    hline(px, w, h, 24, 28, 29, wood[0])

    # 5. Pretzel-shaped wooden handle with two clear transparent holes (x=5..26, y=1..11)
    pretzel_rows = [
        "...OOOOO......OOOOO...",
        "..OSHHHMO....OHHLLMO..",
        ".OSHLLLLMLOOHLLLMMMMO.",
        "OSHLOOOOHHCHLMOOOOLLMO",
        "OSLO....OHLCHO....OHMO",
        "OHLO....OCHHCO....OLMO",
        "OHMO....OHCLMO....OLDO",
        ".OHLO..OLHLCLMO..OLMO.",
        "OHCHLOOHLLHLMMDOOLMCMO",
        "OOOLLMMLMHLMDLMMDDDOOO",
        "...OOOOOOOHMOOOOOOO...",
    ]
    pretzel_cmap = {
        "O": cha[0],
        "D": cha[2],
        "C": cha[2],
        "M": cha[4],
        "L": cha[5],
        "H": cha[6],
        "S": cha[7],
    }
    for r in pretzel_rows:
        if len(r) != 22:
            raise AssertionError("Pretzel row width mismatch")
    stamp_grid(px, w, h, 5, 1, pretzel_rows, pretzel_cmap)

    return img


def draw_barley_sheaf_pie():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()

    dw = PAL["darkwood"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow & arched under-board shadow gap
    hline(px, w, h, 4, 10, 15, pavement[0])
    hline(px, w, h, 5, 8, 15, asphalt[0])
    hline(px, w, h, 20, 26, 15, pavement[0])
    hline(px, w, h, 22, 25, 15, asphalt[0])
    hline(px, w, h, 9, 21, 14, pavement[0])
    hline(px, w, h, 9, 21, 13, asphalt[0])
    put(px, w, h, 4, 14, pavement[1])
    put(px, w, h, 26, 14, pavement[1])

    # 2. Footed darkwood baking board (y=3..14, x=1..30)
    # Board top plane
    hline(px, w, h, 5, 28, 3, dw[0])
    put(px, w, h, 4, 4, dw[0])
    hline(px, w, h, 5, 20, 4, dw[5])
    hline(px, w, h, 21, 28, 4, dw[4])
    put(px, w, h, 29, 4, dw[0])

    for by in range(5, 10):
        put(px, w, h, 3, by, dw[0])
        hline(px, w, h, 4, 17, by, dw[4])
        hline(px, w, h, 18, 29, by, dw[3])
        put(px, w, h, 30, by, dw[0])
    # Subtle wood grain on visible board top
    hline(px, w, h, 5, 12, 6, dw[5])
    hline(px, w, h, 24, 29, 7, dw[4])
    hline(px, w, h, 11, 18, 9, dw[5])

    # Left paddle lug / handle of baking board (x=1..3, y=6..10)
    hline(px, w, h, 2, 3, 6, dw[0])
    put(px, w, h, 1, 7, dw[0])
    put(px, w, h, 2, 7, dw[5])
    put(px, w, h, 3, 7, dw[5])
    put(px, w, h, 1, 8, dw[0])
    put(px, w, h, 2, 8, dw[4])
    put(px, w, h, 3, 8, dw[4])
    put(px, w, h, 1, 9, dw[0])
    put(px, w, h, 2, 9, dw[2])
    put(px, w, h, 3, 9, dw[2])
    hline(px, w, h, 2, 3, 10, dw[0])

    # Front rim of board top plane (y=10) & front vertical slab edge (y=11..12)
    put(px, w, h, 3, 10, dw[0])
    hline(px, w, h, 4, 19, 10, dw[5])
    hline(px, w, h, 20, 29, 10, dw[4])
    put(px, w, h, 30, 10, dw[0])

    put(px, w, h, 3, 11, dw[0])
    hline(px, w, h, 4, 17, 11, dw[3])
    hline(px, w, h, 18, 28, 11, dw[2])
    put(px, w, h, 29, 11, dw[0])

    hline(px, w, h, 4, 28, 12, dw[0])

    # Two sturdy wooden board feet (left x=5..8, right x=22..25 at y=12..14)
    put(px, w, h, 6, 12, dw[2])
    put(px, w, h, 7, 12, dw[2])
    put(px, w, h, 5, 13, dw[0])
    put(px, w, h, 6, 13, dw[5])
    put(px, w, h, 7, 13, dw[4])
    put(px, w, h, 8, 13, dw[0])
    hline(px, w, h, 5, 8, 14, dw[0])

    put(px, w, h, 23, 12, dw[2])
    put(px, w, h, 24, 12, dw[1])
    put(px, w, h, 22, 13, dw[0])
    put(px, w, h, 23, 13, dw[4])
    put(px, w, h, 24, 13, dw[3])
    put(px, w, h, 25, 13, dw[0])
    hline(px, w, h, 22, 25, 14, dw[0])

    # 3. Long golden pie: flared sheaf base, pinched braided waist, 3 fanned barley heads
    pie_rows = [
        "..OOOOO.........OOOOOOOO..",
        ".OSLYLGOO....OOOSLDGLDGLO.",
        "OSLLYDLGOO..OSLYGDAYGDAGO.",
        "OLGYGGLDYGOOGAGBDDDDDOOOO.",
        "OSLYDGGAGDSLDSLGDGLGDGLGLO",
        "OLGGYGDLGDGYDYGADAGADAGBAO",
        "OAGADGAAGBLABGBDDDDDDOOOOO",
        "OBAAABBAOOBBOSLGDGLGDGLAO.",
        ".OBBBBBO..OO.OBAGDBAGDBBO.",
        "..OOOOOC......OOOOOOOOOOC.",
    ]
    pie_cmap = {
        "O": orange[0],
        "D": orange[1],
        "B": orange[2],
        "A": orange[3],
        "G": orange[4],
        "Y": yellow[3],
        "L": yellow[4],
        "S": yellow[5],
        "C": dw[1],
    }
    for r in pie_rows:
        if len(r) != 26:
            raise AssertionError("Pie row width mismatch")
    stamp_grid(px, w, h, 4, 1, pie_rows, pie_cmap)

    return img


def draw_cider_pear_rocking_chair():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()

    cha = PAL["cha"]
    wood = PAL["wood"]
    foliage = PAL["foliage"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow (leaving front rocker toes visibly lifted above ground)
    hline(px, w, h, 4, 9, 30, pavement[0])
    hline(px, w, h, 6, 8, 30, asphalt[0])
    put(px, w, h, 4, 30, pavement[1])
    hline(px, w, h, 10, 21, 30, pavement[1])
    hline(px, w, h, 22, 27, 30, pavement[0])
    hline(px, w, h, 23, 25, 30, asphalt[0])
    put(px, w, h, 27, 30, pavement[1])

    hline(px, w, h, 8, 23, 29, pavement[0])
    hline(px, w, h, 8, 9, 29, asphalt[0])
    hline(px, w, h, 22, 23, 29, asphalt[0])

    # 2. Curved oak runners (left x=3..11, right x=20..28, y=24..29)
    # Left runner core & watertight outline
    left_runner_core = [
        (3, 26, cha[6]),
        (4, 27, cha[7]),
        (5, 28, cha[6]),
        (6, 27, cha[6]), (6, 28, cha[5]),
        (7, 27, cha[5]), (7, 28, cha[4]),
        (8, 28, cha[5]),
        (9, 27, cha[5]),
        (10, 26, cha[4]),
        (11, 25, cha[4]),
    ]
    right_runner_core = [
        (28, 26, cha[5]),
        (27, 27, cha[5]),
        (26, 28, cha[4]),
        (25, 27, cha[4]), (25, 28, cha[3]),
        (24, 27, cha[5]), (24, 28, cha[3]),
        (23, 28, cha[4]),
        (22, 27, cha[3]),
        (21, 26, cha[3]),
        (20, 25, cha[2]),
    ]

    for core in (left_runner_core, right_runner_core):
        for rx, ry, _ in core:
            for ox, oy in ((rx - 1, ry), (rx + 1, ry), (rx, ry - 1), (rx, ry + 1)):
                put(px, w, h, ox, oy, cha[0])
    for core in (left_runner_core, right_runner_core):
        for rx, ry, col in core:
            put(px, w, h, rx, ry, col)

    # 3. Recessed back legs & turned front oak legs joining seat frame to runners
    # Back legs (in under-seat shadow)
    for by in (24, 25):
        put(px, w, h, 9, by, cha[0])
        put(px, w, h, 10, by, wood[2])
        put(px, w, h, 11, by, cha[0])

        put(px, w, h, 20, by, cha[0])
        put(px, w, h, 21, by, wood[2])
        put(px, w, h, 22, by, cha[0])

    # Front legs
    for fy in range(24, 28):
        put(px, w, h, 5, fy, cha[0])
        put(px, w, h, 6, fy, cha[6] if fy != 25 else cha[7])
        put(px, w, h, 7, fy, cha[4])
        put(px, w, h, 8, fy, cha[0])

        put(px, w, h, 23, fy, cha[0])
        put(px, w, h, 24, fy, cha[5] if fy != 25 else cha[6])
        put(px, w, h, 25, fy, cha[3])
        put(px, w, h, 26, fy, cha[0])

    # 4. Pear-shaped oak back (y=4..15, x=7..24) & short carved stem tipping right (y=1..4)
    pear_spans = {
        4: (13, 18),
        5: (11, 20),
        6: (10, 21),
        7: (10, 21),
        8: (9, 22),
        9: (8, 23),
        10: (7, 24),
        11: (7, 24),
        12: (7, 24),
        13: (7, 24),
        14: (8, 23),
        15: (9, 22),
    }
    for py, (x1, x2) in pear_spans.items():
        if py == 4:
            hline(px, w, h, x1, x2, py, cha[0])
            continue
        put(px, w, h, x1, py, cha[0])
        put(px, w, h, x2, py, cha[0])
        for x in range(x1 + 1, x2):
            # Directional top-left oak shading across the plump pear backrest
            if py == 5:
                col = cha[7] if x <= 15 else cha[6]
            elif x <= x1 + 2 and py <= 11:
                col = cha[7] if x == x1 + 1 else cha[6]
            elif x >= x2 - 2:
                col = cha[3] if x == x2 - 1 else cha[4]
            elif x < 16:
                col = cha[5]
            else:
                col = cha[4]
            put(px, w, h, x, py, col)

    # Seal shoulder steps of pear outline cleanly
    for py in range(5, 15):
        x1, x2 = pear_spans[py]
        nx1, nx2 = pear_spans[py + 1]
        if nx1 < x1:
            hline(px, w, h, nx1 + 1, x1, py, cha[0])
        elif nx1 > x1:
            hline(px, w, h, x1, nx1 - 1, py, cha[0])
        if nx2 > x2:
            hline(px, w, h, x2, nx2 - 1, py, cha[0])
        elif nx2 < x2:
            hline(px, w, h, nx2 + 1, x2, py, cha[0])

    # Restore 3/4 thick top oak bevel just inside the pear crown & shoulders
    hline(px, w, h, 13, 16, 5, cha[7])
    hline(px, w, h, 17, 18, 5, cha[6])
    hline(px, w, h, 11, 13, 6, cha[7])
    hline(px, w, h, 18, 20, 6, cha[5])
    put(px, w, h, 10, 8, cha[7])
    put(px, w, h, 9, 9, cha[7])
    put(px, w, h, 8, 10, cha[6])

    # Carved inner pear panel & warm cheek highlight
    hline(px, w, h, 14, 17, 7, cha[3])
    vline(px, w, h, 12, 8, 9, cha[3])
    vline(px, w, h, 10, 10, 13, cha[3])
    vline(px, w, h, 19, 8, 9, cha[5])
    vline(px, w, h, 21, 10, 13, cha[6])
    hline(px, w, h, 12, 19, 14, cha[6])
    put(px, w, h, 12, 11, cha[6])
    put(px, w, h, 13, 11, cha[6])
    put(px, w, h, 12, 12, cha[6])
    vline(px, w, h, 16, 9, 13, cha[4])

    # Short carved stem tipping to the right (y=1..4, x=14..20)
    hline(px, w, h, 17, 19, 1, cha[0])
    put(px, w, h, 16, 2, cha[0])
    put(px, w, h, 17, 2, cha[7])
    put(px, w, h, 18, 2, cha[6])
    put(px, w, h, 19, 2, cha[4])
    put(px, w, h, 20, 2, cha[0])

    put(px, w, h, 15, 3, cha[0])
    put(px, w, h, 16, 3, cha[7])
    put(px, w, h, 17, 3, cha[5])
    put(px, w, h, 18, 3, cha[3])
    put(px, w, h, 19, 3, cha[0])
    put(px, w, h, 20, 3, cha[0])

    put(px, w, h, 14, 4, cha[0])
    put(px, w, h, 15, 4, cha[6])
    put(px, w, h, 16, 4, cha[4])
    put(px, w, h, 17, 4, cha[0])

    # 5. Green cushioned seat (y=15..22, x=5..26) & oak seat frame (y=23..24)
    # Back outline of green cushion meeting bottom of pear back
    hline(px, w, h, 7, 24, 15, foliage[0])

    # 3/4 Top plane of green cushion (y=16..19)
    put(px, w, h, 6, 16, foliage[0])
    hline(px, w, h, 7, 10, 16, foliage[5])
    hline(px, w, h, 11, 21, 16, foliage[3])
    hline(px, w, h, 22, 24, 16, foliage[4])
    put(px, w, h, 25, 16, foliage[0])

    put(px, w, h, 5, 17, foliage[0])
    hline(px, w, h, 6, 11, 17, foliage[5])
    hline(px, w, h, 12, 20, 17, foliage[4])
    hline(px, w, h, 21, 25, 17, foliage[3])
    put(px, w, h, 26, 17, foliage[0])

    put(px, w, h, 5, 18, foliage[0])
    hline(px, w, h, 6, 9, 18, foliage[6])
    hline(px, w, h, 10, 18, 18, foliage[5])
    hline(px, w, h, 19, 23, 18, foliage[4])
    hline(px, w, h, 24, 25, 18, foliage[3])
    put(px, w, h, 26, 18, foliage[0])
    # Two upholstered button-tuft dimples on top plane
    put(px, w, h, 12, 18, foliage[2])
    put(px, w, h, 19, 18, foliage[2])

    put(px, w, h, 5, 19, foliage[0])
    hline(px, w, h, 6, 13, 19, foliage[6])
    hline(px, w, h, 14, 19, 19, foliage[5])
    hline(px, w, h, 20, 24, 19, foliage[4])
    put(px, w, h, 25, 19, foliage[3])
    put(px, w, h, 26, 19, foliage[0])

    # Plump front cushion bolster (y=20..21) & green bottom seam (y=22)
    put(px, w, h, 5, 20, foliage[0])
    hline(px, w, h, 6, 14, 20, foliage[4])
    hline(px, w, h, 15, 21, 20, foliage[3])
    hline(px, w, h, 22, 25, 20, foliage[2])
    put(px, w, h, 26, 20, foliage[0])

    put(px, w, h, 5, 21, foliage[0])
    hline(px, w, h, 6, 12, 21, foliage[3])
    hline(px, w, h, 13, 20, 21, foliage[2])
    hline(px, w, h, 21, 25, 21, foliage[1])
    put(px, w, h, 26, 21, foliage[0])

    hline(px, w, h, 5, 26, 22, foliage[0])

    # Sturdy oak seat apron directly under the green cushion (y=23..24)
    put(px, w, h, 5, 23, cha[0])
    hline(px, w, h, 6, 13, 23, cha[5])
    hline(px, w, h, 14, 20, 23, cha[4])
    hline(px, w, h, 21, 25, 23, cha[3])
    put(px, w, h, 26, 23, cha[0])

    hline(px, w, h, 5, 26, 24, cha[0])
    # Connect front legs smoothly into oak seat apron
    put(px, w, h, 6, 24, cha[5])
    put(px, w, h, 7, 24, cha[4])
    put(px, w, h, 24, 24, cha[4])
    put(px, w, h, 25, 24, cha[3])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pretzel-mug-carrier", 32, 32, draw_pretzel_mug_carrier),
        ("fa-barley-sheaf-pie", 32, 16, draw_barley_sheaf_pie),
        ("fa-cider-pear-rocking-chair", 32, 32, draw_cider_pear_rocking_chair),
    ]

    for sprite_id, exp_w, exp_h, builder in sprites:
        img = builder()
        validate_sprite(img, exp_w, exp_h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()