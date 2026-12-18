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
    c = h.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), 255)


PAL = {name: [hex_to_rgba(col) for col in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def rect_fill(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def stamp_grid(img, x0, y0, grid, legend, clear_dots=False):
    for dy, row in enumerate(grid):
        for dx, ch in enumerate(row):
            if ch == ".":
                if clear_dots:
                    put(img, x0 + dx, y0 + dy, (0, 0, 0, 0))
            else:
                put(img, x0 + dx, y0 + dy, legend[ch])


def draw_pretzel_rolling_cart():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    cha = PAL["cha"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    orange = PAL["orange"]
    floorwood = PAL["floorwood"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadows beneath the two pretzel wheels
    hline(img, 12, 22, 31, pavement[0])
    hline(img, 14, 20, 31, ink[0])
    put(img, 13, 30, pavement[0])
    put(img, 21, 30, pavement[0])

    hline(img, 29, 39, 31, pavement[0])
    hline(img, 31, 37, 31, ink[0])
    put(img, 30, 30, pavement[0])
    put(img, 38, 30, pavement[0])

    # 2. Left 3/4 wooden push-handle assembly
    hline(img, 4, 8, 10, wood[0])
    hline(img, 4, 8, 11, wood[4])
    hline(img, 4, 8, 12, wood[1])

    put(img, 2, 11, wood[0])
    put(img, 3, 11, wood[5])
    put(img, 2, 12, wood[0])
    put(img, 3, 12, wood[6])
    put(img, 1, 13, wood[0])
    put(img, 2, 13, wood[6])
    put(img, 3, 13, wood[3])
    put(img, 1, 14, wood[0])

    hline(img, 3, 8, 13, wood[0])
    put(img, 2, 13, wood[6])
    hline(img, 2, 7, 14, wood[6])
    put(img, 8, 14, wood[5])
    hline(img, 2, 7, 15, wood[3])
    put(img, 8, 15, wood[2])
    hline(img, 2, 8, 16, wood[0])

    put(img, 8, 11, steel[3])
    put(img, 8, 14, steel[4])
    put(img, 8, 15, steel[2])

    # 3. 3/4 top-down wooden bread cart deck (y=9..14) and front planked box (y=15..19)
    hline(img, 10, 43, 9, wood[1])
    vline(img, 9, 10, 19, wood[0])
    vline(img, 44, 10, 19, wood[0])

    vline(img, 10, 10, 14, wood[6])
    vline(img, 42, 10, 14, wood[4])
    vline(img, 43, 10, 14, wood[2])

    # Linen-lined bread tray interior
    rect_fill(img, 11, 10, 41, 13, wood[2])
    rect_fill(img, 12, 10, 40, 13, cream[4])
    hline(img, 12, 32, 10, cream[5])
    hline(img, 12, 22, 11, cream[5])
    hline(img, 12, 40, 13, cream[3])
    vline(img, 40, 10, 13, cream[2])

    # Front top wooden rail
    hline(img, 10, 26, 14, wood[5])
    hline(img, 11, 19, 14, wood[6])
    hline(img, 27, 41, 14, wood[4])

    # Folded linen corner draping over front-right rim
    hline(img, 37, 40, 14, cream[4])
    put(img, 37, 14, cream[5])
    hline(img, 37, 39, 15, cream[3])
    put(img, 40, 15, cream[1])
    hline(img, 37, 39, 16, cream[0])

    # Two golden scored loaves on the 3/4 cart deck
    for lx, lw in ((14, 10), (27, 9)):
        hline(img, lx + 1, lx + lw - 2, 11, orange[4])
        hline(img, lx, lx + lw - 1, 12, orange[3])
        hline(img, lx + 1, lx + 4, 11, orange[5])
        put(img, lx + 1, 12, orange[4])
        put(img, lx + 3, 11, cream[5])
        put(img, lx + 2, 12, cream[4])
        put(img, lx + 6, 11, cream[5])
        put(img, lx + 5, 12, cream[4])
        hline(img, lx, lx + lw - 1, 13, floorwood[1])
        put(img, lx, 11, floorwood[2])
        put(img, lx + lw - 1, 11, floorwood[1])

    # Front wooden planked face (y=15..19) and shaded right side edge
    vline(img, 10, 15, 18, wood[4])
    vline(img, 42, 15, 18, wood[3])
    vline(img, 43, 15, 18, wood[1])

    for x in range(11, 42):
        if not (37 <= x <= 40):
            put(img, x, 15, wood[1] if x > 26 else wood[2])
        if not (37 <= x <= 39):
            c_up = wood[5] if x < 22 else (wood[4] if x < 34 else wood[3])
            put(img, x, 16, c_up)
        put(img, x, 17, wood[1])
        c_lo = wood[4] if x < 24 else (wood[3] if x < 36 else wood[2])
        put(img, x, 18, c_lo)

    put(img, 20, 16, wood[2])
    put(img, 31, 16, wood[2])
    put(img, 16, 18, wood[2])
    put(img, 26, 18, wood[1])
    put(img, 35, 18, wood[1])

    put(img, 10, 15, steel[4])
    put(img, 11, 15, steel[3])
    put(img, 10, 18, steel[3])
    put(img, 11, 18, steel[2])
    put(img, 41, 15, steel[2])
    put(img, 42, 15, steel[1])
    put(img, 41, 18, steel[2])
    put(img, 42, 18, steel[1])

    hline(img, 9, 44, 19, wood[0])
    hline(img, 24, 27, 20, darkwood[1])

    # 4. Upright wooden pretzel rack on top of the cart (x=10..42, y=1..9)
    hline(img, 13, 39, 8, wood[3])
    hline(img, 13, 39, 9, wood[1])

    vline(img, 10, 2, 9, wood[0])
    vline(img, 11, 1, 9, wood[5])
    vline(img, 12, 2, 9, wood[2])
    put(img, 10, 1, wood[0])
    put(img, 11, 1, wood[6])
    put(img, 12, 1, wood[0])

    vline(img, 40, 2, 9, wood[3])
    vline(img, 41, 1, 9, wood[2])
    vline(img, 42, 2, 9, wood[0])
    put(img, 40, 1, wood[0])
    put(img, 41, 1, wood[4])
    put(img, 42, 1, wood[0])

    hline(img, 13, 39, 1, wood[0])
    hline(img, 10, 42, 2, wood[5])
    hline(img, 11, 26, 2, wood[6])
    put(img, 10, 2, wood[0])
    put(img, 42, 2, wood[0])
    hline(img, 13, 39, 3, wood[2])

    # Three golden pretzels hanging on the top display rack with clean hollow loops
    mini_pretzel_grid = [
        ".kk..kk.",
        "kHHkkGGk",
        "kH.kk.gk",
        "kG.hg.gk",
        ".ksggbk.",
        ".kg..bk.",
        "..kbbk..",
    ]
    mini_pretzel_legend = {
        "k": orange[0],
        "b": orange[2],
        "g": orange[3],
        "G": orange[4],
        "H": orange[5],
        "h": orange[5],
        "s": cream[6],
    }
    for px in (13, 22, 31):
        stamp_grid(img, px, 2, mini_pretzel_grid, mini_pretzel_legend, clear_dots=False)
        for hy in (4, 5):
            put(img, px + 2, hy, (0, 0, 0, 0))
            put(img, px + 5, hy, (0, 0, 0, 0))
        put(img, px + 3, 7, (0, 0, 0, 0))
        put(img, px + 4, 7, (0, 0, 0, 0))

    # 5. Two large pretzel-shaped wooden wheels on the side, hollow cutouts with zero dots inside
    wheel_grid = [
        "..ooOOO.OOOoo..",
        ".oBHLLMoOMLLDo.",
        "oHL...oHo...MDo",
        "oH....oHo....Mo",
        "oL...oHLDo...Mo",
        "oLo..oHLDo..oMo",
        ".oLMoHLDoDLMMo.",
        ".oBHLo...oLMDo.",
        "..oHLo...oMDo..",
        "..oOMLo.oLMDo..",
        "...oHLLLLMMo...",
        "....oOOOOOo....",
    ]
    wheel_legend = {
        "O": cha[0],
        "o": cha[1],
        "D": cha[2],
        "M": cha[4],
        "L": cha[5],
        "H": cha[6],
        "B": cha[7],
    }
    for wx in (10, 27):
        stamp_grid(img, wx, 19, wheel_grid, wheel_legend, clear_dots=False)
        for dy in range(2, 10):
            for dx in range(1, 14):
                if wheel_grid[dy][dx] == ".":
                    upper_cutout = (2 <= dy <= 5) and (2 <= dx <= 5 or 9 <= dx <= 12)
                    lower_cutout = (7 <= dy <= 9) and (6 <= dx <= 8)
                    if upper_cutout or lower_cutout:
                        put(img, wx + dx, 19 + dy, (0, 0, 0, 0))

    return img


def draw_fan_of_cork_soles():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    navy = PAL["navy"]
    cedar = PAL["cedar"]
    brick = PAL["brick"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under the woven indigo cloth
    hline(img, 2, 29, 15, ink[0])
    put(img, 2, 15, pavement[0])
    put(img, 29, 15, pavement[0])

    # 2. Flat indigo display cloth in 3/4 view (x=1..30, y=2..14)
    hline(img, 2, 29, 2, navy[1])
    hline(img, 3, 17, 2, navy[2])

    for y in range(3, 14):
        hline(img, 1, 30, y, navy[0])
        for x in range(2, 30):
            dist = x + y * 2
            if dist < 16:
                col = navy[3] if (x + y) % 2 == 0 else navy[2]
            elif dist < 32:
                col = navy[2] if (x + y) % 2 == 0 else navy[1]
            else:
                col = navy[1]
            put(img, x, y, col)

        if y == 13:
            for x in range(3, 29):
                put(img, x, 13, navy[3] if x % 2 == 0 else navy[2])

        if y in (5, 7, 9, 11):
            put(img, 0, y, navy[3] if y <= 7 else navy[2])
            put(img, 1, y, navy[2])
            put(img, 30, y, navy[1])
            put(img, 31, y, navy[1])

    # Front 3/4 folded cloth edge
    hline(img, 1, 30, 14, navy[0])
    hline(img, 2, 18, 14, navy[1])

    # Subtle contact shadows on cloth beneath the four sandal heels
    hline(img, 5, 7, 13, navy[0])
    hline(img, 11, 13, 12, navy[0])
    hline(img, 18, 20, 12, navy[0])
    hline(img, 24, 26, 13, navy[0])

    # 3. Four tan cork foot-shaped sandal soles fanned flat, each with a thin leather strap
    sole_legend = {
        "k": cedar[0],
        "d": cedar[1],
        "e": cedar[2],
        "c": cedar[3],
        "t": cedar[4],
        "T": cedar[5],
        "H": cedar[6],
        "r": brick[1],
        "R": brick[3],
        "S": brick[4],
        "L": brick[5],
    }

    sole_outer_left = [
        ".ddd...",
        "dHHHTk.",
        "dHTTTtk",
        ".dLLSck",
        ".rLeeRr",
        "..dTTtk",
        "..dTTtk",
        "...dTck",
        "...dTck",
        "...keek",
        "....kk.",
    ]

    sole_inner_left = [
        ".ddd..",
        "dHHHTk",
        "dHTTtk",
        "dTLSck",
        "rLeeRr",
        ".dTTtk",
        ".dTTck",
        ".dHTck",
        ".dTcck",
        "..keek",
        "..kkk.",
    ]

    sole_inner_right = [
        "..ddd.",
        "dHHHTk",
        "dHTTtk",
        "dTLSck",
        "rLeeRr",
        "dTTtk.",
        "dTTck.",
        "dHTck.",
        "dTcck.",
        "keek..",
        ".kkk..",
    ]

    sole_outer_right = [
        "...ddd.",
        ".dHHHTk",
        "dHTTTtk",
        "dLLSck.",
        "rLeeRr.",
        "dTTtk..",
        "dTTtk..",
        "dTck...",
        "dTck...",
        "keek...",
        ".kk....",
    ]

    stamp_grid(img, 1, 2, sole_outer_left, sole_legend)
    stamp_grid(img, 9, 1, sole_inner_left, sole_legend)
    stamp_grid(img, 17, 1, sole_inner_right, sole_legend)
    stamp_grid(img, 24, 2, sole_outer_right, sole_legend)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: wrong mode {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: wrong size {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: invalid RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-pretzel-rolling-cart", (48, 32), draw_pretzel_rolling_cart()),
        ("fa-market-fan-of-cork-soles", (32, 16), draw_fan_of_cork_soles()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()