import math
import os
import pathlib
import random
import sys
from PIL import Image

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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = set()
for _ramp in PALETTE.values():
    for _c in _ramp:
        _rgba = hex_to_rgba(_c)
        ALLOWED_RGB.add((_rgba[0], _rgba[1], _rgba[2]))


def px(img, x, y, color_hex):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(color_hex))


def hline(img, x1, x2, y, color_hex):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color_hex)


def vline(img, x, y1, y2, color_hex):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color_hex)


def fill_ellipse(img, cx, cy, rx, ry, color_hex):
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, color_hex)


def draw_row_pixels(img, y, x_start, colors):
    for i, c in enumerate(colors):
        if c is not None:
            px(img, x_start + i, y, c)


def validate_sprite(img, name):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{name}: invalid mode/size {img.mode} {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_forked_pack_stand():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    W = PALETTE["wood"]
    CD = PALETTE["cedar"]
    DW = PALETTE["darkwood"]
    FW = PALETTE["floorwood"]
    CH = PALETTE["cha"]
    CR = PALETTE["cream"]
    YL = PALETTE["yellow"]
    SL = PALETTE["soil"]
    ST = PALETTE["stone"]
    MS = PALETTE["moss"]
    AS = PALETTE["asphalt"]
    PV = PALETTE["pavement"]

    # 1. Ground contact shadows (opaque dark ramp shades)
    fill_ellipse(img, 9.8, 28.2, 6.8, 2.2, PV[0])
    fill_ellipse(img, 20.8, 28.2, 7.6, 2.2, PV[0])
    fill_ellipse(img, 9.8, 28.0, 4.8, 1.4, AS[0])
    fill_ellipse(img, 20.8, 27.8, 5.8, 1.5, AS[0])

    # 2. Earth mound & wedging stones where branch is stuck upright into ground
    hline(img, 5, 13, 28, SL[0])
    hline(img, 4, 14, 27, SL[1])
    hline(img, 5, 13, 26, SL[2])
    hline(img, 6, 12, 25, SL[3])
    px(img, 7, 25, SL[4])
    px(img, 8, 26, SL[3])
    px(img, 4, 27, SL[0])
    px(img, 14, 27, SL[0])
    px(img, 5, 26, SL[0])
    px(img, 13, 26, SL[0])

    # Bracing stone on left of post base
    draw_row_pixels(img, 26, 5, [ST[0], ST[5], ST[3], ST[0]])
    draw_row_pixels(img, 27, 5, [ST[0], ST[3], ST[1], ST[0]])
    draw_row_pixels(img, 28, 6, [ST[0], ST[0]])

    # Small moss tuft at base
    px(img, 4, 26, MS[0])
    px(img, 4, 25, MS[3])
    px(img, 3, 24, MS[4])
    px(img, 5, 25, MS[2])

    # 3. Upright forked tree branch post
    # Main vertical trunk planted into soil (x=8..12, y=14..27)
    for y in range(14, 28):
        if y == 27:
            draw_row_pixels(img, y, 8, [W[0], W[2], W[1], W[1], W[0]])
        elif y == 26:
            draw_row_pixels(img, y, 8, [W[0], W[4], W[3], W[2], W[0]])
        else:
            c1 = W[5] if y not in (18, 23) else W[4]
            c2 = W[4] if y not in (16, 21) else W[3]
            c3 = W[2] if y != 20 else W[3]
            draw_row_pixels(img, y, 8, [W[0], c1, c2, c3, W[0]])
    # Small bark knot detail on trunk
    px(img, 10, 20, W[5])
    px(img, 10, 21, W[1])
    px(img, 11, 21, W[1])

    # Fork crotch split (y=12..14)
    draw_row_pixels(img, 14, 7, [W[0], W[5], W[4], W[3], W[3], W[2], W[0]])
    draw_row_pixels(img, 13, 6, [W[0], W[5], W[4], W[3], W[5], W[4], W[2], W[0]])
    draw_row_pixels(img, 12, 6, [W[0], W[5], W[4], W[2], W[0], W[0], W[4], W[3], W[2], W[0]])
    # Lit top saddle of crotch
    px(img, 10, 13, W[5])
    px(img, 11, 13, W[4])

    # Left fork branch rising up-left (y=3..11) + small trimmed side twig stub
    left_rows = {
        11: (5, [W[0], W[5], W[4], W[2], W[0]]),
        10: (5, [W[0], W[5], W[3], W[2], W[0]]),
        9: (4, [W[0], W[5], W[4], W[2], W[0]]),
        8: (4, [W[0], W[5], W[3], W[2], W[0]]),
        7: (3, [W[0], W[5], W[4], W[2], W[0]]),
        6: (3, [W[0], W[5], W[3], W[2], W[0]]),
    }
    for y, (xs, cols) in left_rows.items():
        draw_row_pixels(img, y, xs, cols)

    # Small side twig stub on left branch with 3/4 cut tip
    draw_row_pixels(img, 9, 2, [W[1], CD[5], W[0]])
    draw_row_pixels(img, 10, 2, [W[0], W[3], W[4]])

    # 3/4 top-down oval cut wood cross-section on left fork tip (y=3..5, x=3..7)
    draw_row_pixels(img, 5, 3, [W[0], CD[4], CD[5], CD[3], W[0]])
    draw_row_pixels(img, 4, 3, [W[1], CD[6], CD[3], CD[5], W[0]])
    draw_row_pixels(img, 3, 4, [W[1], CD[5], W[1]])

    # Right fork branch rising up-right (y=3..11)
    right_rows = {
        11: (12, [W[0], W[5], W[4], W[2], W[0]]),
        10: (13, [W[0], W[5], W[4], W[2], W[0]]),
        9: (14, [W[0], W[5], W[3], W[2], W[0]]),
        8: (15, [W[0], W[5], W[4], W[2], W[0]]),
        7: (16, [W[0], W[5], W[3], W[2], W[0]]),
        6: (17, [W[0], W[5], W[4], W[2], W[0]]),
    }
    for y, (xs, cols) in right_rows.items():
        draw_row_pixels(img, y, xs, cols)

    # 3/4 top-down oval cut wood cross-section on right fork tip (y=3..5, x=18..22)
    draw_row_pixels(img, 5, 18, [W[0], CD[4], CD[5], CD[3], W[0]])
    draw_row_pixels(img, 4, 18, [W[1], CD[6], CD[3], CD[5], W[0]])
    draw_row_pixels(img, 3, 19, [W[1], CD[5], W[1]])

    # 4. Hanging leather strap looped over the right fork branch
    # Strap wrapping snugly over the branch around (15..19, 6..8)
    px(img, 16, 6, DW[1])
    px(img, 17, 6, CD[5])
    px(img, 18, 6, FW[4])
    px(img, 16, 7, FW[4])
    px(img, 17, 7, FW[3])
    px(img, 18, 7, FW[2])
    px(img, 19, 7, DW[1])

    # Left hanging strap leg down to pack top (x=15..16, y=8..11)
    px(img, 15, 8, DW[0])
    px(img, 16, 8, FW[4])
    px(img, 15, 9, DW[0])
    px(img, 16, 9, FW[3])
    px(img, 15, 10, DW[0])
    px(img, 16, 10, FW[3])
    px(img, 17, 10, DW[1])

    # Right hanging strap leg angling down-right to pack top (x=19..22, y=8..11)
    # Leaves (18..19, 9..10) open so the hanging loop triangle is unmistakable
    px(img, 19, 8, FW[3])
    px(img, 20, 8, DW[0])
    px(img, 20, 9, FW[3])
    px(img, 21, 9, DW[0])
    px(img, 20, 10, DW[1])
    px(img, 21, 10, FW[2])
    px(img, 22, 10, DW[0])

    # 5. Brown leather backpack in strict 3/4 top-down view (x=13..29, y=11..26)
    # NO red anywhere: rich brown leather (cha / floorwood / darkwood), brass buckles, linen cinch peek

    # Curved side/back shoulder strap loop bowing out on far right (x=27..29, y=14..23)
    px(img, 27, 14, DW[1])
    px(img, 28, 14, DW[0])
    px(img, 28, 15, FW[3])
    px(img, 29, 15, DW[0])
    for sy in range(16, 21):
        px(img, 29, sy, FW[2] if sy < 19 else DW[3])
        px(img, 30, sy, DW[0])
    px(img, 28, 21, DW[3])
    px(img, 29, 21, DW[0])
    px(img, 28, 22, DW[1])

    # Top Plane of Backpack: 3/4 curved brown leather top flap (y=11..16, ~38% of pack height)
    draw_row_pixels(img, 11, 15, [CH[0], CH[0], CH[0], CH[0], CH[0], CH[0], CH[0], CH[0], CH[0], CH[0]])
    draw_row_pixels(
        img, 12, 14,
        [CH[0], CH[6], CH[6], CH[6], CH[5], CH[5], CH[5], CH[4], CH[4], CH[3], CH[2], CH[0]]
    )
    draw_row_pixels(
        img, 13, 13,
        [CH[0], CH[5], CH[7], CH[6], CH[6], CH[5], CH[5], CH[5], CH[4], CH[4], CH[3], CH[2], CH[1], CH[0]]
    )
    draw_row_pixels(
        img, 14, 13,
        [CH[0], CH[5], CH[6], CH[6], CH[5], CH[5], CH[5], CH[4], CH[4], CH[3], CH[3], CH[2], CH[2], CH[1], CH[0]]
    )
    draw_row_pixels(
        img, 15, 13,
        [CH[0], CH[4], CH[5], CH[5], CH[5], CH[4], CH[4], CH[4], CH[3], CH[3], CH[2], CH[0], CH[2], CH[1], CH[0]]
    )
    # Front stitched lip of top flap + right side gusset upper section
    draw_row_pixels(
        img, 16, 13,
        [CH[0], CH[1], CH[5], CH[5], CH[4], CH[4], CH[4], CH[3], CH[3], CH[2], CH[1], CH[0], CH[2], CH[1], CH[0]]
    )

    # Front face + cream drawstring mouth peek + shaded right side gusset (y=17..26)
    draw_row_pixels(
        img, 17, 13,
        [CH[0], CH[4], CR[4], CR[5], CR[4], CR[3], CR[4], CR[3], CR[2], CH[3], CH[2], CH[0], CH[2], CH[1], CH[0]]
    )
    draw_row_pixels(
        img, 18, 13,
        [CH[0], CH[5], CH[4], CH[4], CH[4], CH[4], CH[3], CH[3], CH[3], CH[2], CH[2], CH[0], CH[2], CH[1], CH[0]]
    )
    draw_row_pixels(
        img, 19, 13,
        [CH[0], CH[5], CH[4], CH[4], CH[4], CH[4], CH[3], CH[3], CH[3], CH[2], CH[2], CH[0], CH[4], CH[3], CH[0]]
    )
    # Bulging front pouch pocket (x=14..23, y=20..25) + right side pouch (x=25..27, y=19..24)
    # Row 20 is the 3/4 top ledge of the front pocket
    draw_row_pixels(
        img, 20, 13,
        [CH[0], CH[4], CH[6], CH[6], CH[5], CH[5], CH[5], CH[4], CH[4], CH[3], CH[2], CH[0], CH[3], CH[2], CH[0]]
    )
    draw_row_pixels(
        img, 21, 13,
        [CH[0], CH[4], CH[5], CH[5], CH[4], CH[4], CH[4], CH[3], CH[3], CH[2], CH[1], CH[0], CH[2], CH[1], CH[0]]
    )
    draw_row_pixels(
        img, 22, 13,
        [CH[0], CH[4], CH[5], CH[4], CH[4], CH[4], CH[3], CH[3], CH[3], CH[2], CH[1], CH[0], CH[2], CH[1], CH[0]]
    )
    draw_row_pixels(
        img, 23, 13,
        [CH[0], CH[3], CH[4], CH[4], CH[4], CH[3], CH[3], CH[3], CH[2], CH[2], CH[1], CH[0], CH[2], CH[1], CH[0]]
    )
    draw_row_pixels(
        img, 24, 13,
        [CH[0], CH[2], CH[3], CH[3], CH[3], CH[3], CH[2], CH[2], CH[2], CH[1], CH[1], CH[0], CH[1], CH[1], CH[0]]
    )
    draw_row_pixels(
        img, 25, 13,
        [CH[0], CH[2], CH[1], CH[1], CH[1], CH[1], CH[1], CH[1], CH[1], CH[1], CH[1], CH[0], CH[1], CH[0]]
    )
    draw_row_pixels(
        img, 26, 14,
        [CH[0], CH[0], CH[0], CH[0], CH[0], CH[0], CH[0], CH[0], CH[0], CH[0], CH[0], CH[0]]
    )

    # Twin vertical dark-leather closure straps & brass buckles on front of pack (x=16 and x=21)
    for sx in (16, 21):
        px(img, sx, 15, DW[3])
        px(img, sx, 16, DW[2])
        px(img, sx, 17, DW[1])
        # Brass buckle (2x2) at y=18..19
        px(img, sx, 18, YL[5])
        px(img, sx + 1, 18, YL[4])
        px(img, sx, 19, YL[3])
        px(img, sx + 1, 19, YL[2])
        # Lower strap tail over pocket
        px(img, sx, 20, DW[3])
        px(img, sx, 21, DW[2])
        px(img, sx, 22, DW[1])

    return img


def draw_birch_bark_food_cone():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    WH = PALETTE["white"]
    CN = PALETTE["concrete"]
    CR = PALETTE["cream"]
    W = PALETTE["wood"]
    CD = PALETTE["cedar"]
    FW = PALETTE["floorwood"]
    CH = PALETTE["cha"]
    RD = PALETTE["red"]
    PK = PALETTE["pink"]
    NV = PALETTE["navy"]
    AS = PALETTE["asphalt"]
    PV = PALETTE["pavement"]

    # 1. Ground contact shadow under small wooden stand & suspended cone point
    fill_ellipse(img, 15.5, 28.2, 9.8, 2.2, PV[0])
    fill_ellipse(img, 15.5, 28.0, 6.8, 1.4, AS[0])

    # 2. Rear parts of the small wooden ring stand (behind the upright cone)
    # Rear short wooden support pegs in 3/4 perspective
    for y in range(21, 26):
        draw_row_pixels(img, y, 10, [W[0], W[2], W[0]])
        draw_row_pixels(img, y, 19, [W[0], W[1], W[0]])
    hline(img, 10, 12, 26, W[0])
    hline(img, 19, 21, 26, W[0])

    # Back shoulders of wooden ring collar peeking around the cone sides (y=19..21)
    draw_row_pixels(img, 19, 9, [W[0], W[4], W[3]])
    draw_row_pixels(img, 19, 20, [W[2], W[3], W[0]])
    draw_row_pixels(img, 20, 8, [W[0], W[5], W[3]])
    draw_row_pixels(img, 20, 21, [W[2], W[2], W[0]])

    # 3. Upright rolled white birch-bark cone body tapering to its point at y=27
    # Equator at y=7 spans x=5..26; tip at y=27 sits at x=15..16 suspended inside stand
    cone_bounds = {}
    for y in range(7, 28):
        t = (y - 7) / 20.0
        half_w = 10.5 * (1.0 - t) + 0.9 * t
        xl = int(round(15.5 - half_w))
        xr = int(round(15.5 + half_w))
        if y == 27:
            xl, xr = 15, 16
        elif y == 26:
            xl, xr = 14, 17
        cone_bounds[y] = (xl, xr)

        if y == 27:
            px(img, 15, 27, WH[0])
            px(img, 16, 27, CN[0])
            continue

        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            if x == xl:
                px(img, x, y, WH[0] if y < 25 else CN[0])
            elif x == xr:
                px(img, x, y, CN[0])
            else:
                u = (x - xl) / float(span)
                if u < 0.18:
                    c = WH[5]
                elif u < 0.48:
                    c = WH[6]
                elif u < 0.66:
                    c = WH[4]
                elif u < 0.82:
                    c = WH[3]
                else:
                    c = WH[2] if u < 0.92 else WH[1]
                px(img, x, y, c)

    # Rolled outer birch-bark overlap seam running diagonally down front of cone
    for y in range(11, 25):
        xl, xr = cone_bounds[y]
        xs = int(round(18.5 - 0.24 * (y - 11)))
        if xl + 1 < xs < xr - 1:
            px(img, xs, y, CR[3])
            if xs + 1 < xr:
                px(img, xs + 1, y, WH[1])

    # Subtle warm papery birch highlights & asymmetrical black lenticel marks (no face pattern!)
    px(img, 9, 12, CR[5])
    px(img, 10, 12, CR[5])
    px(img, 12, 18, CR[5])
    px(img, 13, 21, CR[5])

    lenticels = [
        (13, 8, CN[1]), (13, 9, AS[1]), (13, 10, AS[1]), (13, 11, CN[1]),
        (12, 21, CN[1]), (12, 22, AS[1]), (12, 23, AS[1]),
        (14, 14, CN[1]), (14, 15, AS[1]),
        (18, 19, AS[1]), (18, 20, CN[1]),
        (19, 11, AS[1]), (19, 12, AS[1]), (19, 13, CN[1]),
        (20, 17, CN[1]),
        (24, 15, AS[1]),
    ]
    for ly, lx, lc in lenticels:
        xl, xr = cone_bounds[ly]
        if xl < lx < xr:
            px(img, lx, ly, lc)

    # Tied with spruce-root string: double waist wrap (y=15..17) + seam knot + upper rim stitch
    for x in range(cone_bounds[15][0] + 1, cone_bounds[15][1]):
        yc = 16 if 12 <= x <= 19 else 15
        u = (x - cone_bounds[15][0]) / float(cone_bounds[15][1] - cone_bounds[15][0])
        if u < 0.45:
            top_c, bot_c = CD[5], CD[3]
        elif u < 0.75:
            top_c, bot_c = CD[4], CD[2]
        else:
            top_c, bot_c = CD[3], CD[1]
        px(img, x, yc, top_c)
        px(img, x, yc + 1, bot_c)

    # Root-string cross knot & short hanging cord tails over the rolled bark seam
    px(img, 16, 15, CD[2])
    px(img, 16, 16, CD[6])
    px(img, 17, 16, CD[4])
    px(img, 16, 17, CD[3])
    px(img, 17, 17, CD[2])
    px(img, 17, 18, CD[4])
    px(img, 17, 19, CD[2])
    px(img, 18, 18, CD[3])

    # Upper root-string stitch securing top bark overlap
    px(img, 18, 11, CD[5])
    px(img, 19, 11, CD[3])
    px(img, 18, 12, CD[2])

    # 4. Open 3/4 Top Plane (y=2..11, ~36% of sprite height) brimming with nuts and berries
    # Outer back birch rim & golden-tan inner bark lining
    fill_ellipse(img, 15.5, 6.8, 10.6, 4.2, WH[0])
    fill_ellipse(img, 15.5, 6.9, 9.7, 3.5, WH[5])
    fill_ellipse(img, 15.5, 7.1, 8.9, 3.0, CR[3])
    # Highlight top-left back rim edge
    for x in range(7, 16):
        for y in range(3, 6):
            if img.getpixel((x, y)) == hex_to_rgba(WH[5]):
                px(img, x, y, WH[6])

    # Deep interior shadow cavity before packing nuts and berries
    fill_ellipse(img, 15.5, 7.3, 8.2, 2.6, W[0])

    # Helper for plump round berries & nuts inside the open cone mouth
    def draw_berry(cx, cy, ramp, glint):
        px(img, cx, cy, ramp[3])
        px(img, cx - 1, cy, ramp[4])
        px(img, cx + 1, cy, ramp[1])
        px(img, cx, cy - 1, ramp[4])
        px(img, cx - 1, cy - 1, glint)
        px(img, cx + 1, cy - 1, ramp[2])
        px(img, cx, cy + 1, ramp[1])
        px(img, cx - 1, cy + 1, ramp[2])
        px(img, cx + 1, cy + 1, ramp[0])

    def draw_nut(x0, y0):
        # 4x3 warm brown hazelnut / acorn with pale cap highlight
        draw_row_pixels(img, y0, x0, [CD[5], CD[6], FW[4], FW[2]])
        draw_row_pixels(img, y0 + 1, x0, [FW[4], FW[4], FW[3], FW[1]])
        draw_row_pixels(img, y0 + 2, x0, [CH[1], FW[2], FW[1], CH[0]])

    # Pack rich assortment of nuts and berries mounded inside open top
    draw_nut(7, 6)                      # Left hazelnut
    draw_berry(11, 5, RD, PK[5])        # Upper-left red berry
    draw_berry(14, 5, NV, NV[5])        # Center-back wild blueberry
    draw_berry(17, 4, RD, RD[5])        # Top mounded red berry
    draw_nut(20, 5)                     # Right hazelnut
    draw_nut(14, 6)                     # Center plump nut
    draw_berry(19, 7, NV, NV[5])        # Mid-right blueberry
    draw_berry(11, 8, RD, RD[5])        # Front-left red berry
    draw_berry(18, 8, RD, PK[5])        # Front-right red berry
    # Extra small nut & berry tucked in front center
    draw_row_pixels(img, 8, 14, [CD[5], FW[4], FW[2]])
    draw_row_pixels(img, 9, 14, [FW[3], FW[2], FW[1]])

    # Redraw crisp front 3/4 birch-bark rim lip wrapping in front of the contents (y=8..11)
    for x in range(5, 27):
        dx = (x - 15.5) / 10.5
        if abs(dx) <= 1.0:
            yf = int(round(6.8 + 4.1 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            if yf >= 8:
                u = (x - 5) / 21.0
                lip_hi = WH[6] if u < 0.55 else (WH[5] if u < 0.8 else WH[3])
                lip_mid = WH[5] if u < 0.5 else (WH[4] if u < 0.78 else WH[2])
                px(img, x, yf - 1, lip_hi)
                px(img, x, yf, lip_mid)
                if 8 <= x <= 23:
                    px(img, x, yf + 1, WH[4] if u < 0.6 else WH[3])

    # Re-accent the overlap flap corner on the front rim & top stitch
    px(img, 18, 10, CR[3])
    px(img, 19, 10, WH[2])
    px(img, 18, 11, CD[5])
    px(img, 19, 11, CD[3])

    # 5. Front wooden collar ring & splayed front legs of the small stand
    # Note: center space x=13..18 below y=23 remains open so the white cone point (y=24..27) is clearly visible!
    for x in range(9, 23):
        yr = 22 if (11 <= x <= 20) else 21
        if x < 15:
            top_w, bot_w = W[5], W[3]
        elif x < 19:
            top_w, bot_w = W[4], W[2]
        else:
            top_w, bot_w = W[3], W[1]
        px(img, x, yr - 1, W[0])
        px(img, x, yr, top_w)
        px(img, x, yr + 1, bot_w)
        px(img, x, yr + 2, W[0])

    # Front-left splayed wooden stand leg (x=6..10, y=21..28)
    draw_row_pixels(img, 21, 8, [W[0], W[5], W[4], W[0]])
    draw_row_pixels(img, 22, 7, [W[0], W[5], W[4], W[2], W[0]])
    draw_row_pixels(img, 23, 7, [W[0], W[5], W[3], W[2], W[0]])
    draw_row_pixels(img, 24, 6, [W[0], W[5], W[4], W[2], W[0]])
    draw_row_pixels(img, 25, 6, [W[0], W[4], W[3], W[0]])
    draw_row_pixels(img, 26, 6, [W[0], W[4], W[2], W[0]])
    draw_row_pixels(img, 27, 6, [W[0], W[3], W[1], W[0]])
    draw_row_pixels(img, 28, 6, [W[0], W[0], W[0]])

    # Front-right splayed wooden stand leg (x=21..25, y=21..28)
    draw_row_pixels(img, 21, 20, [W[0], W[3], W[2], W[0]])
    draw_row_pixels(img, 22, 20, [W[0], W[4], W[2], W[1], W[0]])
    draw_row_pixels(img, 23, 20, [W[0], W[3], W[2], W[1], W[0]])
    draw_row_pixels(img, 24, 21, [W[0], W[3], W[2], W[1], W[0]])
    draw_row_pixels(img, 25, 22, [W[0], W[3], W[1], W[0]])
    draw_row_pixels(img, 26, 22, [W[0], W[2], W[1], W[0]])
    draw_row_pixels(img, 27, 22, [W[0], W[2], W[1], W[0]])
    draw_row_pixels(img, 28, 23, [W[0], W[0], W[0]])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-forked-pack-stand": draw_forked_pack_stand(),
        "fa-birch-bark-food-cone": draw_birch_bark_food_cone(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()