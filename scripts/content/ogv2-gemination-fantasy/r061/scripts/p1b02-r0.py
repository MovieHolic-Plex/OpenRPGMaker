import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def col(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for shades in PALETTE.values() for c in shades}


def put(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hline(img, x1, x2, y, rgba):
    for x in range(x1, x2 + 1):
        put(img, x, y, rgba)


def vline(img, x, y1, y2, rgba):
    for y in range(y1, y2 + 1):
        put(img, x, y, rgba)


def fill_rect(img, x1, y1, x2, y2, rgba):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=rgba)


def put_row_seq(img, x_start, y, seq):
    for i, rgba in enumerate(seq):
        if rgba is not None:
            put(img, x_start + i, y, rgba)


def draw_iron_bucket_yoke():
    """48x32: Four square iron pails sit in an oak carrier, with four dark openings
    around one thick central handle and a low rail across the front pair."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow on the floor
    hline(img, 6, 41, 30, col("kuro", 0))
    hline(img, 4, 5, 30, col("asphalt", 0))
    hline(img, 42, 43, 30, col("asphalt", 0))
    put(img, 44, 29, col("asphalt", 0))

    # 2. Oak carrier outer frame (top back rim + left/right posts + center spine)
    # Top back oak rim
    hline(img, 4, 43, 4, col("cha", 0))
    hline(img, 4, 20, 5, col("cha", 6))
    hline(img, 27, 42, 5, col("cha", 5))
    put(img, 43, 5, col("cha", 3))

    # Left oak side wall & corner post (x=3..5, y=5..29)
    vline(img, 3, 5, 29, col("cha", 0))
    vline(img, 4, 5, 16, col("cha", 6))
    vline(img, 5, 5, 16, col("cha", 5))
    put(img, 4, 5, col("cha", 7))
    put(img, 4, 6, col("cha", 7))
    vline(img, 4, 17, 28, col("cha", 5))
    vline(img, 5, 17, 28, col("cha", 4))
    # Subtle oak wood grain on left post
    put(img, 4, 19, col("cha", 4))
    put(img, 5, 20, col("cha", 3))
    put(img, 4, 26, col("cha", 4))

    # Right oak side wall & corner post (x=42..44, y=5..29)
    vline(img, 44, 5, 29, col("cha", 0))
    vline(img, 42, 5, 16, col("cha", 4))
    vline(img, 43, 5, 16, col("cha", 3))
    vline(img, 42, 17, 28, col("cha", 3))
    vline(img, 43, 17, 28, col("cha", 2))
    put(img, 43, 19, col("cha", 1))
    put(img, 42, 25, col("cha", 2))

    # Center vertical oak post on front face (x=21..26, y=16..28)
    for y in range(16, 29):
        put_row_seq(
            img,
            21,
            y,
            [
                col("cha", 5),
                col("cha", 4),
                col("cha", 4),
                col("cha", 3),
                col("cha", 3),
                col("cha", 2),
            ],
        )

    # 3. Four square iron pails (2x2 grid) with four dark openings
    def draw_pail_top(x1, y1, is_left, is_front):
        # x1..x1+14 (15px wide), y1..y1+5 (6px tall top plane)
        x2 = x1 + 14
        y2 = y1 + 5
        fill_rect(img, x1, y1, x2, y2, col("steel", 0))

        # Rolled square iron rim
        top_hi = col("steel", 5 if is_left else 4)
        top_mid = col("steel", 4 if is_left else 3)
        top_sh = col("steel", 3 if is_left else 2)

        # Back rim (y1 + 1) -> keep y1 as steel[0] outer outline against oak back/divider
        hline(img, x1 + 1, x1 + 7, y1, top_hi if not is_front else top_mid)
        hline(img, x1 + 8, x2 - 1, y1, top_mid if not is_front else top_sh)
        put(img, x1, y1, col("steel", 0))
        put(img, x2, y1, col("steel", 0))

        # Left and right rims
        vline(img, x1 + 1, y1 + 1, y2 - 1, top_hi if is_left else top_mid)
        vline(img, x2 - 1, y1 + 1, y2 - 1, col("steel", 2 if is_left else 1))

        # Near rim of pail top (y2)
        near_hi = col("steel", 5 if (is_left and is_front) else 4)
        near_mid = col("steel", 4 if is_front else 3)
        near_sh = col("steel", 3 if is_left else 2)
        hline(img, x1 + 1, x1 + 7, y2, near_hi if is_left else near_mid)
        hline(img, x1 + 8, x2 - 1, y2, near_mid if is_left else near_sh)

        # Dark square opening inside (11px wide x 4px tall: x1+2..x2-2, y1+1..y2-1)
        fill_rect(img, x1 + 2, y1 + 1, x2 - 2, y2 - 1, col("kuro", 0))
        # Subtle inner back-wall iron rim shadow at top row of opening
        hline(img, x1 + 2, x2 - 4, y1 + 1, col("steel", 0))
        hline(img, x2 - 3, x2 - 2, y1 + 1, col("steel", 1))
        vline(img, x2 - 2, y1 + 2, y2 - 1, col("steel", 0))

    # Back pair (y=6..11)
    draw_pail_top(6, 6, is_left=True, is_front=False)
    draw_pail_top(27, 6, is_left=False, is_front=False)

    # Oak cross-divider tabs visible between back & front rows
    hline(img, 6, 20, 11, col("steel", 0))
    hline(img, 27, 41, 11, col("steel", 0))
    put(img, 6, 11, col("cha", 4))
    put(img, 41, 11, col("cha", 2))

    # Front pair top openings (y=12..17 -> y1=11..16 so dark opening is 3px tall y=12..14, near rim y=16)
    draw_pail_top(6, 11, is_left=True, is_front=True)
    draw_pail_top(27, 11, is_left=False, is_front=True)
    # Re-enforce 1px dark iron separation seam at y=11 between back pails' near rim (y=10) & front pails
    hline(img, 7, 19, 10, col("steel", 3))
    hline(img, 7, 12, 10, col("steel", 4))
    hline(img, 28, 40, 10, col("steel", 3))
    hline(img, 35, 40, 10, col("steel", 2))
    hline(img, 6, 20, 11, col("steel", 0))
    hline(img, 27, 41, 11, col("steel", 0))
    # Re-draw crisp back lip of front pails at y=12 so opening at y=13..15 is 11x3 dark
    hline(img, 7, 13, 12, col("steel", 4))
    hline(img, 14, 19, 12, col("steel", 3))
    hline(img, 28, 34, 12, col("steel", 4))
    hline(img, 35, 40, 12, col("steel", 3))
    hline(img, 8, 16, 13, col("steel", 0))
    hline(img, 17, 18, 13, col("steel", 1))
    hline(img, 29, 37, 13, col("steel", 0))
    hline(img, 38, 39, 13, col("steel", 1))

    # 4. Front walls of the front pair of square iron pails (y=17..26)
    for y in range(17, 27):
        # Front-left square iron pail (x=6..20)
        put(img, 6, y, col("steel", 0))
        put(img, 20, y, col("steel", 0))
        if y == 17:
            hline(img, 7, 19, y, col("steel", 1))
        else:
            put(img, 7, y, col("steel", 4))
            put(img, 8, y, col("steel", 4 if y < 21 else 3))
            hline(img, 9, 15, y, col("steel", 3 if y < 25 else 2))
            hline(img, 16, 18, y, col("steel", 2))
            put(img, 19, y, col("steel", 1))

        # Front-right square iron pail (x=27..41)
        put(img, 27, y, col("steel", 0))
        put(img, 41, y, col("steel", 0))
        if y == 17:
            hline(img, 28, 40, y, col("steel", 1))
        else:
            put(img, 28, y, col("steel", 2))
            put(img, 29, y, col("steel", 4 if y < 21 else 3))
            put(img, 30, y, col("steel", 3))
            hline(img, 31, 35, y, col("steel", 3 if y < 20 else 2))
            hline(img, 36, 37, y, col("steel", 2 if y < 20 else 1))
            hline(img, 38, 40, y, col("steel", 1))

    # Metallic sheen accents on upper front faces of pails
    put(img, 9, 18, col("steel", 4))
    put(img, 9, 19, col("steel", 4))
    put(img, 30, 18, col("steel", 4))

    # 5. One thick central handle (x=20..27, arching up to y=2..15 between all 4 openings)
    # Cross-divider anchor lugs at y=10..12
    for y in range(10, 13):
        put(img, 19, y, col("cha", 0))
        put(img, 28, y, col("cha", 0))
    put(img, 19, 11, col("cha", 5))
    put(img, 28, 11, col("cha", 2))

    # Cast shadow to the right of the raised handle onto back-right/front-right inner rims
    vline(img, 28, 6, 10, col("steel", 2))
    vline(img, 28, 12, 15, col("steel", 2))

    # Arched thick oak handle top and grip (x=20..27, y=2..12)
    hline(img, 21, 26, 2, col("cha", 0))
    put_row_seq(
        img,
        20,
        3,
        [
            col("cha", 0),
            col("cha", 7),
            col("cha", 6),
            col("cha", 6),
            col("cha", 5),
            col("cha", 4),
            col("cha", 3),
            col("cha", 0),
        ],
    )
    # Back iron handle strap at y=4
    put_row_seq(
        img,
        20,
        4,
        [
            col("steel", 0),
            col("steel", 5),
            col("steel", 4),
            col("steel", 3),
            col("steel", 3),
            col("steel", 2),
            col("steel", 1),
            col("steel", 0),
        ],
    )
    # Thick carved wooden grip cylinder (y=5..10)
    for y in range(5, 11):
        put_row_seq(
            img,
            20,
            y,
            [
                col("cha", 0),
                col("cha", 7 if y <= 8 else 6),
                col("cha", 6),
                col("cha", 5),
                col("cha", 4 if y in (7, 9) else 5),
                col("cha", 4),
                col("cha", 2),
                col("cha", 0),
            ],
        )
    # Front iron handle strap at y=11
    put_row_seq(
        img,
        20,
        11,
        [
            col("steel", 0),
            col("steel", 5),
            col("steel", 4),
            col("steel", 3),
            col("steel", 3),
            col("steel", 2),
            col("steel", 1),
            col("steel", 0),
        ],
    )
    # Rounded front nose of handle arch at y=12
    put_row_seq(
        img,
        20,
        12,
        [
            col("cha", 0),
            col("cha", 6),
            col("cha", 5),
            col("cha", 5),
            col("cha", 4),
            col("cha", 3),
            col("cha", 2),
            col("cha", 0),
        ],
    )
    # Shaded vertical front post of handle arch descending at y=13..15
    hline(img, 21, 26, 13, col("cha", 0))
    for y in (14, 15):
        put_row_seq(
            img,
            20,
            y,
            [
                col("cha", 0),
                col("cha", 4),
                col("cha", 3),
                col("cha", 3),
                col("cha", 2),
                col("cha", 2),
                col("cha", 1),
                col("cha", 0),
            ],
        )

    # 6. Low oak rail across the front pair (y=21..24, x=3..44)
    hline(img, 3, 44, 21, col("cha", 0))
    # 3/4 top edge of projecting low rail
    put(img, 3, 22, col("cha", 0))
    hline(img, 4, 9, 22, col("cha", 7))
    hline(img, 10, 23, 22, col("cha", 6))
    hline(img, 24, 40, 22, col("cha", 5))
    hline(img, 41, 43, 22, col("cha", 4))
    put(img, 44, 22, col("cha", 0))

    # Front face of low rail (y=23) with grain and iron bolt pins
    put(img, 3, 23, col("cha", 0))
    hline(img, 4, 22, 23, col("cha", 4))
    hline(img, 23, 36, 23, col("cha", 3))
    hline(img, 37, 43, 23, col("cha", 2))
    put(img, 44, 23, col("cha", 0))
    # Wood grain highlights & iron fastener bolts on rail
    hline(img, 8, 12, 23, col("cha", 5))
    hline(img, 16, 18, 23, col("cha", 3))
    hline(img, 29, 32, 23, col("cha", 4))
    put(img, 5, 23, col("steel", 4))
    put(img, 22, 23, col("steel", 4))
    put(img, 25, 23, col("steel", 3))
    put(img, 42, 23, col("steel", 2))

    # Bottom outline of low rail (y=24) & cast shadow onto lower iron pails (y=25)
    hline(img, 3, 44, 24, col("cha", 0))
    hline(img, 7, 19, 25, col("steel", 1))
    put(img, 19, 25, col("steel", 0))
    hline(img, 28, 38, 25, col("steel", 1))
    hline(img, 39, 40, 25, col("steel", 0))
    put_row_seq(
        img,
        21,
        25,
        [col("cha", 3), col("cha", 2), col("cha", 2), col("cha", 2), col("cha", 1), col("cha", 1)],
    )

    # 7. Sturdy oak bottom carrier base sill (y=27..29) with forged iron corner shoes
    put(img, 3, 27, col("cha", 0))
    hline(img, 4, 22, 27, col("cha", 5))
    hline(img, 23, 39, 27, col("cha", 4))
    hline(img, 40, 43, 27, col("cha", 3))
    put(img, 44, 27, col("cha", 0))

    put(img, 3, 28, col("cha", 0))
    hline(img, 7, 22, 28, col("cha", 3))
    hline(img, 10, 14, 28, col("cha", 4))
    hline(img, 23, 40, 28, col("cha", 2))
    hline(img, 33, 37, 28, col("cha", 1))
    put(img, 44, 28, col("cha", 0))
    # Forged iron corner brackets at base
    put_row_seq(img, 4, 28, [col("steel", 3), col("steel", 2), col("steel", 1)])
    put_row_seq(img, 41, 28, [col("steel", 2), col("steel", 1), col("steel", 1)])

    hline(img, 3, 44, 29, col("cha", 0))
    hline(img, 4, 6, 29, col("steel", 0))
    hline(img, 41, 43, 29, col("steel", 0))

    return img


def draw_copper_float_ball():
    """16x16: A hollow copper float ball rests on the floor, its bright upper dome
    meeting its dark lower half at a raised equatorial seam."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    mapping = {
        ".": None,
        "k": col("kuro", 0),
        "s": col("asphalt", 0),
        "0": col("orange", 0),
        "1": col("orange", 1),
        "2": col("orange", 2),
        "3": col("orange", 3),
        "4": col("orange", 4),
        "5": col("orange", 5),
    }

    rows = [
        "................",
        "......0000......",
        "....00443300....",
        "...0455443320...",
        "...0455443320...",
        "..044444333210..",
        "..034444332210..",
        ".05233333322120.",
        ".00442222213200.",
        "...0144433210...",
        "...0121111000...",
        "....01111000s...",
        "....sk0000kks...",
        ".....skkkkkks...",
        "......ssssss....",
        "................",
    ]

    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            rgba = mapping[ch]
            if rgba is not None:
                put(img, x, y, rgba)

    return img


def draw_forge_mitten_bin():
    """32x32: Two broad russet leather mitts stand cuff-up in an oval iron bin,
    with one padded thumb folded over the near rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Floor contact shadow (opaque dark ramp shades)
    hline(img, 5, 6, 28, col("asphalt", 0))
    hline(img, 25, 26, 28, col("kuro", 0))
    hline(img, 6, 8, 29, col("kuro", 0))
    hline(img, 23, 26, 29, col("kuro", 0))
    put(img, 27, 29, col("asphalt", 0))
    hline(img, 6, 7, 30, col("asphalt", 0))
    hline(img, 8, 24, 30, col("kuro", 0))
    hline(img, 25, 26, 30, col("asphalt", 0))

    # 2. Back half of oval iron bin + dark bin cavity + small forged side lugs
    hline(img, 8, 23, 10, col("steel", 0))
    hline(img, 5, 7, 11, col("steel", 0))
    hline(img, 8, 16, 11, col("steel", 4))
    hline(img, 17, 23, 11, col("steel", 3))
    hline(img, 24, 26, 11, col("steel", 0))

    hline(img, 3, 4, 12, col("steel", 0))
    hline(img, 5, 7, 12, col("steel", 4))
    hline(img, 8, 23, 12, col("kuro", 0))
    hline(img, 24, 26, 12, col("steel", 3))
    hline(img, 27, 28, 12, col("steel", 0))

    put(img, 2, 13, col("steel", 0))
    hline(img, 3, 4, 13, col("steel", 4))
    hline(img, 5, 26, 13, col("kuro", 0))
    hline(img, 27, 28, 13, col("steel", 2))
    put(img, 29, 13, col("steel", 0))

    put(img, 2, 14, col("steel", 0))
    put(img, 3, 14, col("steel", 5))
    put(img, 4, 14, col("steel", 1))
    hline(img, 5, 26, 14, col("kuro", 0))
    put(img, 27, 14, col("steel", 1))
    put(img, 28, 14, col("steel", 2))
    put(img, 29, 14, col("steel", 0))

    fill_rect(img, 4, 15, 27, 17, col("kuro", 0))

    # Small forged iron side lug handles on left (x=1..2) & right (x=29..30)
    vline(img, 1, 14, 17, col("steel", 0))
    put(img, 2, 14, col("steel", 0))
    put(img, 2, 15, col("steel", 4))
    put(img, 2, 16, col("steel", 3))
    put(img, 2, 17, col("steel", 0))

    vline(img, 30, 14, 17, col("steel", 0))
    put(img, 29, 14, col("steel", 0))
    put(img, 29, 15, col("steel", 3))
    put(img, 29, 16, col("steel", 1))
    put(img, 29, 17, col("steel", 0))

    # 3. Two broad russet leather mitts standing cuff-up inside the bin
    # Right Mitt (x=16..26, y=3..17)
    hline(img, 18, 24, 3, col("aka", 0))
    put_row_seq(
        img,
        17,
        4,
        [
            col("aka", 0),
            col("aka", 6),
            col("aka", 5),
            col("aka", 5),
            col("aka", 5),
            col("aka", 4),
            col("aka", 4),
            col("aka", 4),
            col("aka", 0),
        ],
    )
    # Dark open cuff cavity of Right Mitt (y=5..6)
    for y in (5, 6):
        put_row_seq(
            img,
            16,
            y,
            [
                col("aka", 0),
                col("aka", 5),
                col("aka", 0),
                col("aka", 0),
                col("aka", 0),
                col("aka", 0),
                col("aka", 1),
                col("aka", 1),
                col("aka", 2 if y == 5 else 1),
                col("aka", 3),
                col("aka", 0),
            ],
        )
    # Near cuff lip & flared gauntlet body of Right Mitt (y=7..10)
    put_row_seq(
        img,
        16,
        7,
        [
            col("aka", 0),
            col("aka", 6),
            col("aka", 6),
            col("aka", 5),
            col("aka", 5),
            col("aka", 5),
            col("aka", 4),
            col("aka", 4),
            col("aka", 3),
            col("aka", 3),
            col("aka", 0),
        ],
    )
    for y in (8, 9, 10):
        hi = 5 if y < 10 else 4
        mid = 4 if y < 10 else 3
        put_row_seq(
            img,
            16,
            y,
            [
                col("aka", 0),
                col("aka", hi),
                col("aka", hi),
                col("aka", mid),
                col("aka", mid),
                col("aka", mid),
                col("aka", 3),
                col("aka", 3 if y == 8 else 2),
                col("aka", 2),
                col("aka", 2 if y == 8 else 1),
                col("aka", 0),
            ],
        )
    # Stitched wrist cinch of Right Mitt (y=11, pinched 1px on right to x=16..25)
    put_row_seq(
        img,
        16,
        11,
        [
            col("aka", 0),
            col("aka", 2),
            col("aka", 5),
            col("aka", 2),
            col("aka", 5),
            col("aka", 2),
            col("aka", 4),
            col("aka", 2),
            col("aka", 1),
            col("aka", 0),
        ],
    )
    # Broad padded russet hand of Right Mitt descending into bin (y=12..17)
    for y in range(12, 18):
        put_row_seq(
            img,
            16,
            y,
            [
                col("aka", 0),
                col("aka", 5),
                col("aka", 5),
                col("aka", 4),
                col("aka", 4),
                col("aka", 4),
                col("aka", 3),
                col("aka", 3),
                col("aka", 2),
                col("aka", 1),
                col("aka", 0),
            ],
        )
    # Quilted leather stitch accents on Right Mitt
    put(img, 19, 13, col("aka", 5))
    put(img, 20, 14, col("aka", 3))
    put(img, 21, 15, col("aka", 2))
    put(img, 22, 13, col("aka", 4))
    put(img, 23, 14, col("aka", 2))

    # Left Mitt (x=5..16, y=2..17) standing cuff-up
    hline(img, 7, 13, 2, col("aka", 0))
    put_row_seq(
        img,
        6,
        3,
        [
            col("aka", 0),
            col("aka", 6),
            col("aka", 6),
            col("aka", 6),
            col("aka", 6),
            col("aka", 5),
            col("aka", 5),
            col("aka", 5),
            col("aka", 0),
        ],
    )
    # Dark open cuff cavity of Left Mitt (y=4..5)
    for y in (4, 5):
        put_row_seq(
            img,
            5,
            y,
            [
                col("aka", 0),
                col("aka", 6),
                col("aka", 0),
                col("aka", 0),
                col("aka", 0),
                col("aka", 0),
                col("aka", 0),
                col("aka", 1),
                col("aka", 2 if y == 4 else 1),
                col("aka", 4 if y == 4 else 3),
                col("aka", 0),
            ],
        )
    # Near cuff lip & flared gauntlet body of Left Mitt (y=6..9)
    put_row_seq(
        img,
        5,
        6,
        [
            col("aka", 0),
            col("aka", 6),
            col("aka", 6),
            col("aka", 6),
            col("aka", 5),
            col("aka", 5),
            col("aka", 5),
            col("aka", 5),
            col("aka", 4),
            col("aka", 4),
            col("aka", 0),
        ],
    )
    for y in (7, 8, 9):
        hi = 6 if y == 8 else 5
        put_row_seq(
            img,
            5,
            y,
            [
                col("aka", 0),
                col("aka", hi),
                col("aka", hi),
                col("aka", 5),
                col("aka", 5 if y == 8 else 4),
                col("aka", 4),
                col("aka", 4),
                col("aka", 3),
                col("aka", 3),
                col("aka", 2),
                col("aka", 0),
            ],
        )
    # Stitched wrist cinch of Left Mitt (y=10, pinched 1px on left to x=6..15)
    put_row_seq(
        img,
        6,
        10,
        [
            col("aka", 0),
            col("aka", 2),
            col("aka", 6),
            col("aka", 2),
            col("aka", 5),
            col("aka", 2),
            col("aka", 5),
            col("aka", 2),
            col("aka", 1),
            col("aka", 0),
        ],
    )
    # Broad padded russet hand of Left Mitt inside bin (y=11..17)
    for y in range(11, 18):
        put_row_seq(
            img,
            5,
            y,
            [
                col("aka", 0),
                col("aka", 6 if y <= 13 else 5),
                col("aka", 6 if y <= 12 else 5),
                col("aka", 5),
                col("aka", 5 if y <= 12 else 4),
                col("aka", 4),
                col("aka", 4),
                col("aka", 4),
                col("aka", 3),
                col("aka", 3),
                col("aka", 2),
                col("aka", 0),
            ],
        )

    # 4. Oval iron bin curved front body wall (y=16..29) & near rolled iron rim
    def y_body_top(x):
        if x in (3, 4, 27, 28):
            return 16
        if x in (5, 6, 7, 24, 25, 26):
            return 17
        return 18

    def y_body_bot(x):
        if x < 3 or x > 28:
            return -1
        if x in (3, 28):
            return 23
        if x in (4, 27):
            return 26
        if x in (5, 6, 25, 26):
            return 27
        if x in (7, 8, 23, 24):
            return 28
        return 29

    for x in range(3, 29):
        yt = y_body_top(x)
        yb = y_body_bot(x)
        for y in range(yt, yb + 1):
            is_outline = (
                x == 3
                or x == 28
                or y == yb
                or y > y_body_bot(x - 1)
                or y > y_body_bot(x + 1)
            )
            if is_outline:
                put(img, x, y, col("steel", 0))
            elif y == yt:
                put(img, x, y, col("steel", 0 if x >= 24 else 1))
            else:
                if x in (4, 5):
                    s = 3
                elif x in (6, 7, 8, 9):
                    s = 4 if y < 26 else 3
                elif x < 17:
                    s = 3
                elif x < 22:
                    s = 2
                else:
                    s = 1

                # Curved lower riveted hoop band
                y_hoop = yb - 3
                if y == y_hoop - 1:
                    s = max(1, s - 1)
                elif y == y_hoop:
                    s = min(5, s + 1)

                put(img, x, y, col("steel", s))

    # Rivet highlights along the curved iron hoop band
    for rx, r_hi in ((7, 5), (13, 5), (19, 4), (24, 3)):
        ry = y_body_bot(rx) - 3
        put(img, rx, ry, col("steel", r_hi))
        put(img, rx, ry + 1, col("steel", 1))

    # Near rolled iron rim curving cleanly across the front of the oval bin
    put(img, 3, 15, col("steel", 5))
    put(img, 4, 15, col("steel", 4))
    hline(img, 5, 7, 15, col("steel", 0))
    hline(img, 5, 7, 16, col("steel", 5))

    hline(img, 8, 23, 16, col("steel", 0))
    hline(img, 8, 11, 17, col("steel", 5))
    hline(img, 12, 18, 17, col("steel", 4))
    hline(img, 19, 23, 17, col("steel", 3))

    hline(img, 24, 26, 15, col("steel", 0))
    hline(img, 24, 25, 16, col("steel", 3))
    put(img, 26, 16, col("steel", 2))
    hline(img, 27, 28, 15, col("steel", 2))

    # 5. Cast shadow + one padded russet thumb folded over the near rim (x=8..14, y=15..23)
    put(img, 15, 17, col("steel", 0))
    put(img, 15, 18, col("steel", 0))
    vline(img, 15, 19, 22, col("steel", 1))
    vline(img, 14, 22, 23, col("steel", 1))
    hline(img, 10, 13, 24, col("steel", 1))
    hline(img, 11, 12, 24, col("steel", 0))

    # Thumb bend crease emerging from Left Mitt at y=15
    put_row_seq(
        img,
        9,
        15,
        [col("aka", 2), col("aka", 3), col("aka", 3), col("aka", 2), col("aka", 1)],
    )
    # Bright padded crest arching over the near iron rim (y=16..17)
    put_row_seq(
        img,
        8,
        16,
        [
            col("aka", 0),
            col("aka", 6),
            col("aka", 6),
            col("aka", 6),
            col("aka", 5),
            col("aka", 4),
            col("aka", 0),
        ],
    )
    put_row_seq(
        img,
        8,
        17,
        [
            col("aka", 0),
            col("aka", 6),
            col("aka", 6),
            col("aka", 5),
            col("aka", 4),
            col("aka", 3),
            col("aka", 0),
        ],
    )
    # Hanging padded thumb body & quilted knuckle seam (y=18..23)
    put_row_seq(
        img,
        8,
        18,
        [
            col("aka", 0),
            col("aka", 5),
            col("aka", 5),
            col("aka", 4),
            col("aka", 4),
            col("aka", 3),
            col("aka", 0),
        ],
    )
    put_row_seq(
        img,
        8,
        19,
        [
            col("aka", 0),
            col("aka", 5),
            col("aka", 3),
            col("aka", 3),
            col("aka", 3),
            col("aka", 2),
            col("aka", 0),
        ],
    )
    put_row_seq(
        img,
        8,
        20,
        [
            col("aka", 0),
            col("aka", 5),
            col("aka", 5),
            col("aka", 4),
            col("aka", 3),
            col("aka", 2),
            col("aka", 0),
        ],
    )
    put_row_seq(
        img,
        8,
        21,
        [
            col("aka", 0),
            col("aka", 4),
            col("aka", 4),
            col("aka", 3),
            col("aka", 2),
            col("aka", 1),
            col("aka", 0),
        ],
    )
    put_row_seq(
        img,
        9,
        22,
        [col("aka", 0), col("aka", 3), col("aka", 2), col("aka", 1), col("aka", 0)],
    )
    hline(img, 10, 12, 23, col("aka", 0))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-iron-bucket-yoke", (48, 32), draw_iron_bucket_yoke()),
        ("fa-copper-float-ball", (16, 16), draw_copper_float_ball()),
        ("fa-forge-mitten-bin", (32, 32), draw_forge_mitten_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()