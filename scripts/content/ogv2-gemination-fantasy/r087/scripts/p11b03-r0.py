import os
import sys
from PIL import Image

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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, color)


def draw_rhubarb_ribbon_pie() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    dw = PAL["darkwood"]
    st = PAL["steel"]
    org = PAL["orange"]
    red = PAL["red"]
    pnk = PAL["pink"]

    # 1. Soft ground contact shadow under baker's board
    put(img, 2, 15, ink[1])
    hline(img, 3, 28, 15, ink[0])
    put(img, 29, 15, ink[1])

    # 2. Dark wooden baker's board (x=1..30, y=5..14)
    hline(img, 2, 29, 5, dw[0])
    for y in range(6, 12):
        put(img, 1, y, dw[0])
        put(img, 2, y, dw[4] if y < 10 else dw[5])
        hline(img, 3, 28, y, dw[3])
        put(img, 29, y, dw[2])
        put(img, 30, y, dw[0])

    # Board top-front bevel (y=12)
    put(img, 1, 12, dw[0])
    hline(img, 2, 11, 12, dw[5])
    hline(img, 12, 21, 12, dw[4])
    put(img, 7, 12, dw[4])
    put(img, 16, 12, dw[3])
    # Cast shadow under pulled-forward slice
    hline(img, 22, 28, 12, dw[1])
    put(img, 29, 12, dw[2])
    put(img, 30, 12, dw[0])

    # Board vertical front edge (y=13) & bottom outline (y=14)
    put(img, 1, 13, dw[0])
    hline(img, 2, 12, 13, dw[3])
    hline(img, 4, 6, 13, dw[4])
    hline(img, 13, 22, 13, dw[2])
    hline(img, 23, 29, 13, dw[1])
    put(img, 30, 13, dw[0])
    hline(img, 2, 29, 14, dw[0])

    # 3. Main rectangular pie in steel baking tin (x=3..22, y=0..11)
    hline(img, 4, 22, 0, org[0])

    # Back golden fluted pastry crust (y=1)
    put(img, 3, 1, org[0])
    for x in range(4, 23):
        m = (x - 4) % 3
        if m == 0:
            put(img, x, 1, org[5] if x < 17 else org[4])
        elif m == 1:
            put(img, x, 1, org[4])
        else:
            put(img, x, 1, org[3])

    # Left golden fluted pastry border (x=4..5, y=2..6)
    for y in range(2, 7):
        put(img, 3, y, org[0])
        put(img, 4, y, org[5] if y % 2 == 0 else org[4])
        put(img, 5, y, org[4] if y % 2 == 0 else org[3])

    # Rhubarb filling & woven pink rhubarb lattice strips (x=6..20, y=2..6)
    for x in range(6, 21):
        put(img, x, 2, red[1] if x in (6, 8, 11, 14, 17, 20) else red[2])
        put(img, x, 3, pnk[3])
        put(img, x, 4, red[2] if x % 2 == 0 else red[3])
        put(img, x, 5, pnk[3])
        put(img, x, 6, red[1] if x in (6, 8, 11, 14, 17, 20) else red[2])

    # Highlight & lattice weave accents inside filling windows
    for wx in (7, 12, 13, 18, 19):
        put(img, wx, 3, pnk[4])
        put(img, wx, 5, pnk[4])
    # Cross-woven pink rhubarb lattice diagonals in the 4px windows
    for base_x in (11, 17):
        put(img, base_x + 1, 2, pnk[2])
        put(img, base_x + 2, 4, pnk[3])
        put(img, base_x + 1, 4, red[3])
        put(img, base_x + 2, 6, pnk[2])
    # Glossy jam highlights
    put(img, 7, 4, red[4])
    put(img, 13, 4, pnk[5])
    put(img, 19, 4, red[4])

    # Three thick golden pastry strips crossing the rhubarb filling
    for sx in (9, 15, 21):
        for y in range(2, 7):
            put(img, sx, y, org[5] if y <= 4 else org[4])
            put(img, sx + 1, y, org[4] if y <= 3 else org[3])
            if sx < 21:
                # 1px woven cast shadow to the right of each golden strip
                if y in (3, 5):
                    put(img, sx + 2, y, pnk[2])
                else:
                    put(img, sx + 2, y, red[0] if y == 2 else red[1])

    # Front golden fluted pastry border (y=7..8, x=3..22)
    put(img, 3, 7, org[0])
    put(img, 3, 8, org[0])
    for x in range(4, 23):
        m = (x - 4) % 3
        if m == 0:
            put(img, x, 7, org[5] if x < 16 else org[4])
            put(img, x, 8, org[3])
        elif m == 1:
            put(img, x, 7, org[4])
            put(img, x, 8, org[2])
        else:
            put(img, x, 7, org[3])
            put(img, x, 8, org[1])

    # Gleaming steel baking tin front wall beneath crust overhang (y=9..11)
    put(img, 3, 9, st[0])
    hline(img, 4, 9, 9, st[5])
    hline(img, 10, 16, 9, st[4])
    hline(img, 17, 21, 9, st[3])
    put(img, 22, 9, st[1])

    put(img, 3, 10, st[0])
    hline(img, 4, 9, 10, st[3])
    hline(img, 10, 16, 10, st[2])
    hline(img, 17, 21, 10, st[1])
    put(img, 22, 10, st[0])

    hline(img, 4, 22, 11, st[0])

    # 4. Slice pulled 1px forward on the right end (x=23..28, y=1..11)
    hline(img, 23, 27, 1, org[0])

    # Back golden crust of pulled slice (y=2)
    put(img, 23, 2, org[4])
    put(img, 24, 2, org[5])
    put(img, 25, 2, org[4])
    put(img, 26, 2, org[3])
    put(img, 27, 2, org[3])
    put(img, 28, 2, org[0])

    # Pulled slice top rhubarb & pink strips (x=23..25, y=3..7) + right golden border (x=26..27)
    slice_rows = [
        (3, [red[0], red[2], red[1]]),
        (4, [pnk[2], pnk[4], pnk[3]]),
        (5, [red[1], red[3], red[2]]),
        (6, [pnk[2], pnk[4], pnk[3]]),
        (7, [red[0], red[2], red[1]]),
    ]
    for y, cols in slice_rows:
        for dx, c in enumerate(cols):
            put(img, 23 + dx, y, c)
        put(img, 26, y, org[4] if y % 2 == 0 else org[3])
        put(img, 27, y, org[3] if y % 2 == 0 else org[2])
        put(img, 28, y, org[0])

    # Pulled slice front golden crust overhang (y=8..9)
    for dx, c in enumerate([org[4], org[5], org[4], org[3], org[3]]):
        put(img, 23 + dx, 8, c)
    put(img, 28, 8, org[0])

    for dx, c in enumerate([org[3], org[2], org[3], org[2], org[1]]):
        put(img, 23 + dx, 9, c)
    put(img, 28, 9, org[0])

    # Exposed juicy red/pink rhubarb filling cross-section (y=10) & bottom pastry crust (y=11)
    for dx, c in enumerate([red[2], red[3], pnk[3], red[2], org[2]]):
        put(img, 23 + dx, 10, c)
    put(img, 28, 10, org[0])

    for dx, c in enumerate([org[3], org[3], org[2], org[2], org[1]]):
        put(img, 23 + dx, 11, c)
    put(img, 28, 11, org[0])

    return img


def draw_copper_bedpan_stack() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    org = PAL["orange"]
    brk = PAL["brick"]
    yel = PAL["yellow"]
    st = PAL["steel"]

    # 1. Soft ground contact shadow under stacked pan base & lowest handle tip
    put(img, 4, 15, ink[1])
    hline(img, 5, 14, 15, ink[0])
    put(img, 15, 15, ink[1])
    hline(img, 26, 28, 15, ink[0])

    # 2. Three long forged-steel handles fanned slightly on the right (x=16..30)
    # Drawn before final pan rim touch-ups so riveted brackets sit cleanly on each pan rim

    # Handle 1 (Top Pan, angled slightly upward-right: y=2..4 -> y=0..3)
    hline(img, 17, 21, 2, st[0])
    hline(img, 17, 19, 3, st[5])
    hline(img, 20, 21, 3, st[4])
    hline(img, 17, 21, 4, st[0])
    # Smooth step-up transition at x=22
    put(img, 22, 1, st[0])
    put(img, 22, 2, st[5])
    put(img, 22, 3, st[3])
    put(img, 22, 4, st[0])
    # Mid neck x=23..25
    hline(img, 23, 25, 1, st[0])
    hline(img, 23, 24, 2, st[5])
    put(img, 25, 2, st[4])
    hline(img, 23, 25, 3, st[0])
    # Flared paddle tip with hanging eyelet x=26..29
    hline(img, 26, 28, 0, st[0])
    put(img, 26, 1, st[5])
    hline(img, 27, 28, 1, st[4])
    put(img, 26, 2, st[3])
    put(img, 27, 2, st[0])  # eyelet hole
    put(img, 28, 2, st[2])
    hline(img, 26, 28, 3, st[0])
    put(img, 29, 1, st[0])
    put(img, 29, 2, st[0])

    # Handle 2 (Middle Pan, extending horizontally right: y=6..8 -> y=6..9)
    hline(img, 17, 24, 6, st[0])
    hline(img, 17, 21, 7, st[5])
    hline(img, 22, 24, 7, st[4])
    hline(img, 17, 24, 8, st[0])
    # Flared paddle tip with hanging eyelet x=25..30
    hline(img, 25, 29, 6, st[0])
    hline(img, 25, 26, 7, st[5])
    hline(img, 27, 29, 7, st[4])
    hline(img, 25, 27, 8, st[3])
    put(img, 28, 8, st[0])  # eyelet hole
    put(img, 29, 8, st[2])
    hline(img, 25, 29, 9, st[0])
    put(img, 30, 7, st[0])
    put(img, 30, 8, st[0])

    # Handle 3 (Bottom Pan, angled slightly downward-right: y=10..12 -> y=11..14)
    hline(img, 17, 21, 10, st[0])
    hline(img, 17, 19, 11, st[5])
    hline(img, 20, 21, 11, st[4])
    hline(img, 17, 21, 12, st[0])
    # Smooth step-down transition at x=22
    put(img, 22, 10, st[0])
    put(img, 22, 11, st[4])
    put(img, 22, 12, st[3])
    put(img, 22, 13, st[0])
    # Mid neck x=23..25
    hline(img, 23, 25, 11, st[0])
    hline(img, 23, 24, 12, st[5])
    put(img, 25, 12, st[4])
    hline(img, 23, 25, 13, st[0])
    # Flared paddle tip with hanging eyelet x=26..29
    hline(img, 26, 28, 11, st[0])
    put(img, 26, 12, st[5])
    hline(img, 27, 28, 12, st[4])
    put(img, 26, 13, st[3])
    put(img, 27, 13, st[0])  # eyelet hole
    put(img, 28, 13, st[2])
    hline(img, 26, 28, 14, st[0])
    put(img, 29, 12, st[0])
    put(img, 29, 13, st[0])

    # 3. Three deep round nested copper pans (x=2..17, y=0..14)

    # Top Pan (Pan 1) open 3/4 elliptical bowl (y=0..6)
    hline(img, 6, 13, 0, org[0])

    # y=1: back copper rim
    hline(img, 4, 5, 1, org[0])
    hline(img, 6, 9, 1, org[4])
    hline(img, 10, 13, 1, org[3])
    hline(img, 14, 15, 1, org[0])

    # y=2: upper rim curve + deep recessed hollow interior (cast shadow left, lit right)
    row2 = [
        (3, org[0]), (4, org[5]), (5, org[4]),
        (6, org[0]), (7, brk[1]), (8, brk[1]), (9, brk[2]),
        (10, org[1]), (11, org[1]), (12, org[2]), (13, org[2]),
        (14, org[3]), (15, org[2]), (16, org[0]),
    ]
    for x, c in row2:
        put(img, x, 2, c)

    # y=3: wide open copper bowl interior
    row3 = [
        (2, org[0]), (3, org[5]),
        (4, org[0]), (5, brk[1]), (6, brk[1]), (7, brk[2]),
        (8, org[1]), (9, org[1]), (10, org[2]), (11, org[2]),
        (12, org[3]), (13, org[3]), (14, org[4]),
        (15, org[3]), (16, st[4]), (17, st[2]),
    ]
    for x, c in row3:
        put(img, x, 3, c)

    # y=4: lower hollow bowl interior
    row4 = [
        (2, org[0]), (3, org[4]),
        (4, brk[1]), (5, brk[2]), (6, org[1]), (7, org[1]),
        (8, org[1]), (9, org[2]), (10, org[2]), (11, org[3]),
        (12, org[3]), (13, org[4]), (14, org[3]),
        (15, org[2]), (16, org[1]), (17, st[0]),
    ]
    for x, c in row4:
        put(img, x, 4, c)

    # y=5: front-curving copper rim & inner crease
    row5 = [
        (2, org[0]), (3, org[3]), (4, org[5]), (5, org[5]),
        (6, brk[1]), (7, org[1]), (8, org[1]), (9, org[2]),
        (10, org[2]), (11, org[2]), (12, org[3]), (13, org[2]),
        (14, org[3]), (15, org[2]), (16, org[1]), (17, org[0]),
    ]
    for x, c in row5:
        put(img, x, 5, c)

    # y=6: gleaming front copper rim lip of Pan 1
    row6 = [
        (2, org[0]), (3, org[3]), (4, org[4]), (5, org[5]),
        (6, yel[5]), (7, yel[5]), (8, org[5]), (9, org[5]),
        (10, org[4]), (11, org[4]), (12, org[3]), (13, org[3]),
        (14, org[2]), (15, org[1]), (16, brk[1]), (17, st[0]),
    ]
    for x, c in row6:
        put(img, x, 6, c)

    # y=7: Pan 1 deep curved copper exterior wall + Handle 2 rivet plate at x=16..17
    row7 = [
        (2, org[0]), (3, org[3]), (4, org[4]),
        (5, org[5]), (6, yel[5]), (7, org[4]),
        (8, org[3]), (9, org[3]), (10, org[2]), (11, org[2]),
        (12, org[1]), (13, org[1]), (14, brk[2]), (15, brk[1]),
        (16, st[4]), (17, st[3]),
    ]
    for x, c in row7:
        put(img, x, 7, c)

    # y=8: Dark nesting crease where Pan 1 sits inside Pan 2's rolled rim
    row8 = [
        (2, org[0]), (3, org[4]), (4, org[4]),
        (5, brk[1]), (6, org[0]), (7, org[0]), (8, org[0]),
        (9, org[0]), (10, org[0]), (11, org[0]), (12, org[0]),
        (13, org[0]), (14, brk[1]),
        (15, org[2]), (16, org[1]), (17, st[0]),
    ]
    for x, c in row8:
        put(img, x, 8, c)

    # y=9: Pan 2 gleaming rolled front copper rim
    row9 = [
        (2, org[0]), (3, org[3]), (4, org[4]),
        (5, org[5]), (6, yel[5]), (7, org[5]), (8, org[4]),
        (9, org[4]), (10, org[3]), (11, org[3]), (12, org[2]),
        (13, org[2]), (14, org[1]), (15, brk[1]), (16, brk[1]), (17, org[0]),
    ]
    for x, c in row9:
        put(img, x, 9, c)

    # y=10: Pan 2 curved copper exterior wall
    row10 = [
        (3, org[0]), (4, org[3]),
        (5, org[5]), (6, org[4]), (7, org[4]),
        (8, org[3]), (9, org[3]), (10, org[2]), (11, org[2]),
        (12, org[1]), (13, brk[2]), (14, brk[1]), (15, brk[1]), (16, org[0]),
    ]
    for x, c in row10:
        put(img, x, 10, c)

    # y=11: Dark nesting crease where Pan 2 sits inside Pan 3's rolled rim + Handle 3 rivet plate
    row11 = [
        (2, org[0]), (3, org[4]), (4, org[4]),
        (5, brk[1]), (6, org[0]), (7, org[0]), (8, org[0]),
        (9, org[0]), (10, org[0]), (11, org[0]), (12, org[0]),
        (13, org[0]), (14, brk[1]),
        (15, org[2]), (16, st[4]), (17, st[3]),
    ]
    for x, c in row11:
        put(img, x, 11, c)

    # y=12: Pan 3 gleaming rolled front copper rim
    row12 = [
        (2, org[0]), (3, org[3]), (4, org[4]),
        (5, org[5]), (6, yel[5]), (7, org[5]), (8, org[4]),
        (9, org[4]), (10, org[3]), (11, org[3]), (12, org[2]),
        (13, org[2]), (14, org[1]), (15, brk[1]), (16, brk[1]), (17, st[0]),
    ]
    for x, c in row12:
        put(img, x, 12, c)

    # y=13: Pan 3 deep curved copper base wall
    row13 = [
        (3, org[0]), (4, org[3]),
        (5, org[4]), (6, org[5]), (7, org[4]),
        (8, org[3]), (9, org[2]), (10, org[2]), (11, org[1]),
        (12, org[1]), (13, brk[2]), (14, brk[1]), (15, org[0]), (16, org[0]),
    ]
    for x, c in row13:
        put(img, x, 13, c)

    # y=14: Pan 3 rounded bottom outline
    put(img, 4, 14, ink[0])
    hline(img, 5, 14, 14, org[0])
    put(img, 15, 14, ink[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB ({r}, {g}, {b}) at ({x}, {y}) is not in locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-rhubarb-ribbon-pie", (32, 16), draw_rhubarb_ribbon_pie()),
        ("fa-market-copper-bedpan-stack", (32, 16), draw_copper_bedpan_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()