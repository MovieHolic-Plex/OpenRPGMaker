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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE = {
    name: [hex_to_rgb(c) for c in shades]
    for name, shades in PALETTE_HEX.items()
}
VALID_RGBS = {rgb for shades in PALETTE.values() for rgb in shades}


def set_px(img, x, y, ramp, idx):
    if not (0 <= x < img.width and 0 <= y < img.height):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for {img.size}")
    r, g, b = PALETTE[ramp][idx]
    img.putpixel((x, y), (r, g, b, 255))


def hline(img, x0, x1, y, ramp, idx):
    for x in range(x0, x1 + 1):
        set_px(img, x, y, ramp, idx)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 forbidden at ({x}, {y})")
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_strawberry_pincushion():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    # Soft opaque contact shadow under the tapered berry tip
    set_px(img, 5, 14, "pavement", 0)
    set_px(img, 10, 14, "pavement", 0)
    set_px(img, 5, 15, "pavement", 0)
    hline(img, 6, 9, 15, "ink", 0)
    set_px(img, 10, 15, "pavement", 0)

    # Large heart-tapered scarlet strawberry body (3/4 top-down volume, lit top-left)
    # Row y=6 (width 14: x=1..14)
    set_px(img, 1, 6, "red", 0)
    set_px(img, 2, 6, "red", 4)
    hline(img, 3, 9, 6, "red", 4)
    hline(img, 10, 12, 6, "red", 3)
    set_px(img, 13, 6, "red", 2)
    set_px(img, 14, 6, "red", 0)

    # Row y=7 (width 14: x=1..14)
    set_px(img, 1, 7, "red", 0)
    set_px(img, 2, 7, "red", 4)
    set_px(img, 3, 7, "red", 4)
    set_px(img, 4, 7, "red", 5)
    hline(img, 5, 6, 7, "red", 4)
    hline(img, 7, 10, 7, "red", 3)
    hline(img, 11, 13, 7, "red", 2)
    set_px(img, 14, 7, "red", 0)

    # Row y=8 (width 14: x=1..14)
    set_px(img, 1, 8, "red", 0)
    set_px(img, 2, 8, "red", 4)
    set_px(img, 3, 8, "red", 5)
    hline(img, 4, 6, 8, "red", 4)
    hline(img, 7, 10, 8, "red", 3)
    hline(img, 11, 12, 8, "red", 2)
    set_px(img, 13, 8, "red", 1)
    set_px(img, 14, 8, "red", 0)

    # Row y=9 (width 12: x=2..13)
    set_px(img, 2, 9, "red", 0)
    hline(img, 3, 5, 9, "red", 4)
    hline(img, 6, 9, 9, "red", 3)
    hline(img, 10, 11, 9, "red", 2)
    set_px(img, 12, 9, "red", 1)
    set_px(img, 13, 9, "red", 0)

    # Row y=10 (width 12: x=2..13)
    set_px(img, 2, 10, "red", 0)
    hline(img, 3, 4, 10, "red", 4)
    hline(img, 5, 7, 10, "red", 3)
    hline(img, 8, 10, 10, "red", 2)
    hline(img, 11, 12, 10, "red", 1)
    set_px(img, 13, 10, "red", 0)

    # Row y=11 (width 10: x=3..12)
    set_px(img, 3, 11, "red", 0)
    hline(img, 4, 6, 11, "red", 3)
    hline(img, 7, 9, 11, "red", 2)
    hline(img, 10, 11, 11, "red", 1)
    set_px(img, 12, 11, "red", 0)

    # Row y=12 (width 8: x=4..11)
    set_px(img, 4, 12, "red", 0)
    set_px(img, 5, 12, "red", 3)
    hline(img, 6, 8, 12, "red", 2)
    hline(img, 9, 10, 12, "red", 1)
    set_px(img, 11, 12, "red", 0)

    # Row y=13 (width 6: x=5..10)
    set_px(img, 5, 13, "red", 0)
    hline(img, 6, 7, 13, "red", 2)
    hline(img, 8, 9, 13, "red", 1)
    set_px(img, 10, 13, "red", 0)

    # Row y=14 (width 4 rounded berry tip outline: x=6..9)
    hline(img, 6, 9, 14, "red", 0)

    # Staggered bright yellow seed dots across the front and sides
    seeds = [
        (5, 8, 5), (9, 8, 5), (12, 8, 4),
        (3, 9, 5), (7, 9, 5),
        (10, 10, 4),
        (5, 11, 5), (8, 11, 4),
        (7, 13, 4),
    ]
    for sx, sy, sidx in seeds:
        set_px(img, sx, sy, "yellow", sidx)

    # Lush 3/4 top-plane green leaf cap (spiky rosette draping onto upper shoulders)
    set_px(img, 7, 3, "foliage", 1)
    set_px(img, 8, 3, "foliage", 0)

    # Row y=4 (width 10: x=3..12)
    set_px(img, 3, 4, "foliage", 1)
    set_px(img, 4, 4, "foliage", 5)
    set_px(img, 5, 4, "foliage", 6)
    set_px(img, 6, 4, "foliage", 1)  # Pin 2 entry dimple
    set_px(img, 7, 4, "foliage", 5)
    set_px(img, 8, 4, "foliage", 4)
    set_px(img, 9, 4, "foliage", 0)  # Pin 3 entry dimple
    set_px(img, 10, 4, "foliage", 4)
    set_px(img, 11, 4, "foliage", 3)
    set_px(img, 12, 4, "foliage", 0)

    # Row y=5 (width 12: x=2..13)
    set_px(img, 2, 5, "foliage", 1)
    set_px(img, 3, 5, "foliage", 6)
    set_px(img, 4, 5, "foliage", 5)
    set_px(img, 5, 5, "foliage", 4)
    set_px(img, 6, 5, "foliage", 5)
    set_px(img, 7, 5, "foliage", 6)
    set_px(img, 8, 5, "foliage", 4)
    set_px(img, 9, 5, "foliage", 3)
    set_px(img, 10, 5, "foliage", 4)
    set_px(img, 11, 5, "foliage", 3)
    set_px(img, 12, 5, "foliage", 2)
    set_px(img, 13, 5, "foliage", 0)

    # 3 pointed front green sepals draping down at y=6..7
    # Left front sepal
    set_px(img, 3, 6, "foliage", 5)
    set_px(img, 4, 6, "foliage", 4)
    set_px(img, 5, 6, "foliage", 1)
    set_px(img, 3, 7, "foliage", 2)
    # Center front sepal
    set_px(img, 7, 6, "foliage", 5)
    set_px(img, 8, 6, "foliage", 3)
    set_px(img, 9, 6, "foliage", 1)
    set_px(img, 7, 7, "foliage", 3)
    set_px(img, 8, 7, "foliage", 0)
    # Right front sepal
    set_px(img, 11, 6, "foliage", 3)
    set_px(img, 12, 6, "foliage", 2)
    set_px(img, 11, 7, "foliage", 1)

    # 4 pins with distinct colored heads sticking out of the top
    # Pin 1 (left, sky blue head)
    set_px(img, 1, 1, "blue", 5)
    set_px(img, 2, 1, "blue", 4)
    set_px(img, 1, 2, "blue", 3)
    set_px(img, 2, 2, "blue", 0)
    set_px(img, 3, 3, "steel", 6)

    # Pin 2 (top-left-center, sunny yellow head)
    set_px(img, 5, 0, "yellow", 5)
    set_px(img, 6, 0, "yellow", 4)
    set_px(img, 5, 1, "yellow", 3)
    set_px(img, 6, 1, "yellow", 0)
    set_px(img, 6, 2, "steel", 6)
    set_px(img, 6, 3, "steel", 4)

    # Pin 3 (top-right-center, pearl white head)
    set_px(img, 9, 0, "white", 6)
    set_px(img, 10, 0, "white", 5)
    set_px(img, 9, 1, "white", 3)
    set_px(img, 10, 1, "white", 0)
    set_px(img, 9, 2, "steel", 6)
    set_px(img, 9, 3, "steel", 3)

    # Pin 4 (right, rose pink head)
    set_px(img, 13, 1, "pink", 5)
    set_px(img, 14, 1, "pink", 4)
    set_px(img, 13, 2, "pink", 3)
    set_px(img, 14, 2, "pink", 0)
    set_px(img, 12, 3, "steel", 5)

    return img


def draw_puffball_powder_puff():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow beneath the round powder box
    set_px(img, 4, 13, "pavement", 0)
    set_px(img, 27, 13, "pavement", 0)
    hline(img, 5, 8, 14, "pavement", 0)
    hline(img, 23, 26, 14, "pavement", 0)
    hline(img, 7, 9, 15, "pavement", 0)
    hline(img, 10, 21, 15, "ink", 0)
    hline(img, 22, 24, 15, "pavement", 0)

    # 2. Cylindrical round powder box wall (x=4..27) + curved pink ribbon band
    # Vertical side outlines at x=4 and x=27
    for x in (4, 27):
        set_px(img, x, 8, "pavement", 0)
        set_px(img, x, 9, "pink", 0)
        set_px(img, x, 10, "pink", 0)
        set_px(img, x, 11, "pavement", 0)
        set_px(img, x, 12, "pavement", 0)

    # Left curved side of cylinder (x=5..8)
    for x in range(5, 9):
        set_px(img, x, 9, "pavement", 4 if x <= 6 else 3)
        set_px(img, x, 10, "pink", 5 if x <= 7 else 4)
        set_px(img, x, 11, "pink", 4 if x <= 7 else 3)
        set_px(img, x, 12, "pavement", 4)
        set_px(img, x, 13, "pavement", 0)

    # Right curved side of cylinder (x=23..26)
    for x in range(23, 27):
        set_px(img, x, 9, "pavement", 2 if x <= 24 else 1)
        set_px(img, x, 10, "pink", 2 if x <= 24 else 1)
        set_px(img, x, 11, "pink", 2 if x <= 24 else 1)
        set_px(img, x, 12, "pavement", 2 if x <= 24 else 1)
        set_px(img, x, 13, "pavement", 0)

    # Front center curve of cylinder (x=9..22)
    for x in range(9, 23):
        upper_idx = 3 if x <= 14 else (2 if x <= 19 else 1)
        rib_top_idx = 5 if x <= 13 else (4 if x <= 18 else 3)
        rib_bot_idx = 4 if x <= 13 else (3 if x <= 18 else 2)
        lower_idx = 4 if x <= 13 else (3 if x <= 18 else 2)
        set_px(img, x, 10, "pavement", upper_idx)
        set_px(img, x, 11, "pink", rib_top_idx)
        set_px(img, x, 12, "pink", rib_bot_idx)
        set_px(img, x, 13, "pavement", lower_idx)
        set_px(img, x, 14, "pavement", 0)

    # 3. Overhanging flat circular lid of the round powder box (x=3..28, y=4..9)
    hline(img, 9, 22, 4, "pavement", 0)

    hline(img, 5, 8, 5, "pavement", 0)
    hline(img, 9, 15, 5, "pavement", 4)
    hline(img, 16, 22, 5, "pavement", 3)
    hline(img, 23, 26, 5, "pavement", 0)

    set_px(img, 3, 6, "pavement", 0)
    set_px(img, 4, 6, "pavement", 0)
    hline(img, 5, 10, 6, "pavement", 5)
    hline(img, 11, 20, 6, "pavement", 4)
    hline(img, 21, 26, 6, "pavement", 3)
    set_px(img, 27, 6, "pavement", 0)
    set_px(img, 28, 6, "pavement", 0)

    set_px(img, 3, 7, "pavement", 0)
    set_px(img, 4, 7, "pavement", 5)
    set_px(img, 5, 7, "pavement", 6)
    set_px(img, 6, 7, "pavement", 6)
    set_px(img, 7, 7, "pavement", 5)
    set_px(img, 8, 7, "pavement", 5)
    hline(img, 9, 10, 7, "pavement", 4)
    # Soft cushion shadow cast onto the flat lid directly beneath the white puff
    hline(img, 11, 16, 7, "pavement", 2)
    hline(img, 17, 21, 7, "pavement", 1)
    set_px(img, 22, 7, "pavement", 3)
    set_px(img, 23, 7, "pavement", 4)
    set_px(img, 24, 7, "pavement", 3)
    set_px(img, 25, 7, "pavement", 3)
    set_px(img, 26, 7, "pavement", 2)
    set_px(img, 27, 7, "pavement", 2)
    set_px(img, 28, 7, "pavement", 0)

    # Gleaming front elliptical lid rim & overhanging lid lip
    hline(img, 4, 8, 8, "pavement", 0)
    hline(img, 9, 13, 8, "pavement", 6)
    hline(img, 14, 18, 8, "pavement", 5)
    hline(img, 19, 22, 8, "pavement", 4)
    hline(img, 23, 27, 8, "pavement", 0)

    hline(img, 9, 22, 9, "pavement", 0)

    # 4. Dainty off-center left pink ribbon bow (x=7..11, keeping the middle plain)
    set_px(img, 7, 9, "pink", 5)
    set_px(img, 8, 9, "pink", 4)
    set_px(img, 7, 10, "pink", 5)
    set_px(img, 8, 10, "pink", 4)
    set_px(img, 7, 11, "pink", 3)
    set_px(img, 8, 11, "pink", 2)
    set_px(img, 8, 12, "pink", 3)

    set_px(img, 9, 10, "pink", 3)
    set_px(img, 9, 11, "pink", 5)
    set_px(img, 9, 12, "pink", 2)

    set_px(img, 10, 10, "pink", 4)
    set_px(img, 11, 10, "pink", 5)
    set_px(img, 10, 11, "pink", 4)
    set_px(img, 11, 11, "pink", 4)
    set_px(img, 10, 12, "pink", 3)
    set_px(img, 11, 12, "pink", 3)
    set_px(img, 10, 13, "pink", 2)

    # 5. Soft round white puff of mushroom resting on the flat lid (plain center, zero dark middle shapes)
    hline(img, 12, 15, 0, "white", 1)
    hline(img, 16, 19, 0, "white", 0)

    set_px(img, 10, 1, "white", 1)
    set_px(img, 11, 1, "white", 1)
    hline(img, 12, 16, 1, "white", 6)
    hline(img, 17, 19, 1, "white", 5)
    set_px(img, 20, 1, "white", 0)
    set_px(img, 21, 1, "white", 0)

    set_px(img, 9, 2, "white", 1)
    hline(img, 10, 15, 2, "white", 6)
    hline(img, 16, 19, 2, "white", 5)
    hline(img, 20, 21, 2, "white", 4)
    set_px(img, 22, 2, "white", 0)

    set_px(img, 8, 3, "white", 1)
    hline(img, 9, 14, 3, "white", 6)
    hline(img, 15, 19, 3, "white", 5)
    hline(img, 20, 22, 3, "white", 4)
    set_px(img, 23, 3, "white", 0)

    set_px(img, 8, 4, "white", 0)
    hline(img, 9, 18, 4, "white", 5)
    hline(img, 19, 21, 4, "white", 4)
    set_px(img, 22, 4, "white", 3)
    set_px(img, 23, 4, "white", 0)

    set_px(img, 9, 5, "white", 0)
    set_px(img, 10, 5, "white", 0)
    hline(img, 11, 15, 5, "white", 4)
    hline(img, 16, 20, 5, "white", 3)
    set_px(img, 21, 5, "white", 0)
    set_px(img, 22, 5, "white", 0)

    hline(img, 11, 20, 6, "white", 0)

    # 6. A few subtle warm pastel spore dots on the puff edges and flat lid
    set_px(img, 11, 2, "aka", 7)
    set_px(img, 10, 4, "aka", 6)
    set_px(img, 18, 2, "cream", 4)
    set_px(img, 20, 4, "aka", 6)
    set_px(img, 7, 6, "aka", 7)
    set_px(img, 23, 6, "aka", 6)

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-strawberry-pincushion", (16, 16), draw_strawberry_pincushion()),
        ("fa-puffball-powder-puff", (32, 16), draw_puffball_powder_puff()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
    main()