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


ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}
RGBA_CACHE = {
    name: [hex_to_rgb(h) + (255,) for h in shades]
    for name, shades in PALETTE.items()
}


def c(ramp, idx):
    return RGBA_CACHE[ramp][idx]


def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    if x0 > x1:
        x0, x1 = x1, x0
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, col)


def draw_ballet_shoe_cabinet():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Floor contact shadow (opaque dark ramp shades)
    draw.polygon([(17, 42), (26, 40), (28, 43), (23, 45), (17, 45)], fill=c("pavement", 0))
    draw.polygon([(17, 43), (24, 41), (25, 43), (21, 44), (17, 44)], fill=c("asphalt", 0))
    rect(img, 2, 44, 17, 45, c("pavement", 0))
    hline(img, 4, 15, 46, c("pavement", 0))
    rect(img, 3, 44, 16, 45, c("ink", 0))

    # 2. Swinging Wedge Drawers on right side (drawn bottom-to-top for 3/4 painter's order)

    # --- Drawer 3 (Lowest, wide open ~85 deg, filled with rose satin dance shoes) ---
    y_back_3 = {
        17: 27, 18: 27, 19: 27, 20: 27,
        21: 28, 22: 28, 23: 28, 24: 28,
        25: 29, 26: 29, 27: 29, 28: 29,
        29: 30, 30: 30,
    }
    y_rim_3 = {
        17: 36, 18: 36, 19: 36, 20: 36, 21: 36,
        22: 35, 23: 35, 24: 35,
        25: 34, 26: 34,
        27: 33, 28: 32, 29: 31, 30: 30,
    }
    for x in range(17, 31):
        yb = y_back_3[x]
        yr = y_rim_3[x]
        # Top wedge cavity & back rim
        if x == 30:
            vline(img, 30, 30, 36, c("cream", 0))
        else:
            px(img, x, yb, c("cream", 0))
            if yb + 1 < yr:
                px(img, x, yb + 1, c("cream", 4 if x < 24 else 3))
            for y in range(yb + 2, yr):
                px(img, x, y, c("cedar", 0 if (x + y) % 3 == 0 else 1))
            # Front curved lip of wedge opening
            px(img, x, yr, c("cream", 5 if x < 24 else 4))
            # Curved vertical drawer front skirt (6px tall)
            for dy in range(1, 6):
                if x == 17:
                    shade = 2
                elif x <= 20:
                    shade = 4
                elif x <= 23:
                    shade = 4 if dy <= 2 else 3
                elif x <= 26:
                    shade = 3
                elif x <= 28:
                    shade = 2
                else:
                    shade = 1
                px(img, x, yr + dy, c("cream", shade))
            px(img, x, yr + 6, c("cream", 0))

    # Dainty gold pull knob on Drawer 3 front skirt
    px(img, 25, 37, c("yellow", 5))
    px(img, 26, 37, c("yellow", 3))
    px(img, 25, 38, c("yellow", 1))

    # Pair of Rose Satin Dance Shoes inside Drawer 3
    # Slipper 1 (inner/left shoe, angled toward front-right)
    px(img, 17, 30, c("pink", 0))
    px(img, 18, 29, c("pink", 2))
    px(img, 18, 30, c("pink", 2))
    px(img, 18, 31, c("pink", 3))
    px(img, 18, 32, c("pink", 3))
    px(img, 18, 33, c("pink", 2))
    px(img, 18, 34, c("pink", 0))
    # Foot opening & warm insole
    px(img, 19, 29, c("pink", 2))
    px(img, 19, 30, c("pink", 0))
    px(img, 20, 30, c("pink", 0))
    px(img, 19, 31, c("cream", 3))
    px(img, 20, 31, c("pink", 1))
    px(img, 21, 30, c("pink", 2))
    px(img, 21, 31, c("pink", 2))
    # Satin instep & squared pointe toe box with lustrous sheen
    px(img, 19, 32, c("pink", 4))
    px(img, 20, 32, c("pink", 5))
    px(img, 21, 32, c("pink", 3))
    px(img, 19, 33, c("pink", 4))
    px(img, 20, 33, c("pink", 5))
    px(img, 21, 33, c("pink", 4))
    px(img, 19, 34, c("pink", 3))
    px(img, 20, 34, c("pink", 3))
    px(img, 21, 34, c("pink", 2))
    hline(img, 19, 21, 35, c("pink", 0))

    # Slipper 2 (outer/right shoe nestled beside Slipper 1)
    vline(img, 22, 30, 33, c("pink", 0))
    px(img, 23, 29, c("pink", 3))
    px(img, 23, 30, c("pink", 3))
    px(img, 23, 31, c("pink", 3))
    px(img, 24, 29, c("pink", 2))
    # Foot opening & insole
    px(img, 24, 30, c("pink", 0))
    px(img, 25, 30, c("pink", 0))
    px(img, 24, 31, c("cream", 3))
    px(img, 25, 31, c("pink", 1))
    px(img, 26, 30, c("pink", 2))
    px(img, 26, 31, c("pink", 3))
    # Instep & lustrous satin toe box
    px(img, 23, 32, c("pink", 2))
    px(img, 24, 32, c("pink", 4))
    px(img, 25, 32, c("pink", 4))
    px(img, 26, 32, c("pink", 5))
    px(img, 27, 32, c("pink", 3))
    px(img, 28, 32, c("pink", 1))
    px(img, 24, 33, c("pink", 2))
    px(img, 25, 33, c("pink", 3))
    px(img, 26, 33, c("pink", 4))
    px(img, 27, 33, c("pink", 2))
    hline(img, 25, 26, 34, c("pink", 0))

    # Rose satin ankle ribbon draping delicately over the lowest drawer lip
    px(img, 22, 34, c("pink", 4))
    px(img, 23, 34, c("pink", 4))
    px(img, 23, 35, c("pink", 5))
    px(img, 23, 36, c("pink", 4))
    px(img, 24, 36, c("pink", 3))
    px(img, 22, 36, c("pink", 2))

    # --- Drawer 2 (Middle, medium open ~55 deg) ---
    y_back_2 = {
        17: 18, 18: 18, 19: 18,
        20: 19, 21: 19, 22: 19,
        23: 20, 24: 20, 25: 20,
        26: 21,
    }
    y_rim_2 = {
        17: 24, 18: 24, 19: 24, 20: 24,
        21: 23, 22: 23, 23: 23,
        24: 22, 25: 22,
        26: 21,
    }
    for x in range(17, 27):
        yb = y_back_2[x]
        yr = y_rim_2[x]
        if x == 26:
            vline(img, 26, 21, 26, c("cream", 0))
        else:
            px(img, x, yb, c("cream", 0))
            if yb + 1 < yr:
                px(img, x, yb + 1, c("cream", 4 if x < 22 else 3))
            for y in range(yb + 2, yr):
                px(img, x, y, c("cedar", 1 if x < 21 else 2))
            px(img, x, yr, c("cream", 5 if x < 22 else 4))
            for dy in range(1, 5):
                if x == 17:
                    shade = 2
                elif x <= 20:
                    shade = 4
                elif x <= 23:
                    shade = 3
                else:
                    shade = 2 if dy <= 2 else 1
                px(img, x, yr + dy, c("cream", shade))
            px(img, x, yr + 5, c("cream", 0))

    px(img, 22, 25, c("yellow", 5))
    px(img, 23, 25, c("yellow", 3))
    px(img, 22, 26, c("yellow", 1))

    # --- Drawer 1 (Top, slightly open ~30 deg) ---
    y_back_1 = {17: 11, 18: 11, 19: 12, 20: 12, 21: 13, 22: 13}
    y_rim_1 = {17: 15, 18: 15, 19: 15, 20: 14, 21: 14, 22: 13}
    for x in range(17, 23):
        yb = y_back_1[x]
        yr = y_rim_1[x]
        if x == 22:
            vline(img, 22, 13, 18, c("cream", 0))
        else:
            px(img, x, yb, c("cream", 0))
            if yb + 1 < yr:
                px(img, x, yb + 1, c("cream", 3))
            for y in range(yb + 2, yr):
                px(img, x, y, c("cedar", 0 if x < 19 else 1))
            px(img, x, yr, c("cream", 5 if x < 20 else 4))
            for dy in range(1, 5):
                if x == 17:
                    shade = 2
                elif x <= 19:
                    shade = 4
                else:
                    shade = 3 if x == 20 else 2
                px(img, x, yr + dy, c("cream", shade))
            px(img, x, yr + 5, c("cream", 0))

    px(img, 19, 17, c("yellow", 5))
    px(img, 20, 17, c("yellow", 3))

    # 3. Narrow Ivory Cabinet (left side, x=2..17, y=2..45)
    # Top plane (3/4 view, 9px deep: y=2..10)
    hline(img, 3, 16, 2, c("cream", 0))
    vline(img, 2, 3, 10, c("cream", 0))
    vline(img, 17, 3, 10, c("cream", 0))
    hline(img, 2, 17, 10, c("cream", 0))

    rect(img, 3, 3, 16, 9, c("cream", 5))
    hline(img, 3, 15, 3, c("cream", 6))
    vline(img, 3, 3, 9, c("cream", 6))
    vline(img, 16, 4, 9, c("cream", 4))
    hline(img, 4, 16, 9, c("cream", 4))

    # Recessed court top inlay
    hline(img, 5, 14, 5, c("cream", 3))
    vline(img, 5, 5, 8, c("cream", 3))
    hline(img, 6, 14, 8, c("cream", 6))
    vline(img, 14, 6, 8, c("cream", 6))
    rect(img, 6, 6, 13, 7, c("cream", 5))
    hline(img, 8, 11, 6, c("yellow", 4))
    hline(img, 8, 11, 7, c("cream", 4))

    # Cornice moulding (y=11..12)
    px(img, 2, 11, c("cream", 0))
    hline(img, 3, 10, 11, c("cream", 6))
    hline(img, 11, 15, 11, c("cream", 5))
    px(img, 16, 11, c("cream", 4))
    px(img, 17, 11, c("cream", 0))

    px(img, 2, 12, c("cream", 0))
    hline(img, 3, 16, 12, c("cream", 2))
    px(img, 17, 12, c("cream", 0))

    # Cabinet main vertical body (x=3..16, y=13..40)
    vline(img, 3, 13, 40, c("cream", 0))
    vline(img, 16, 13, 40, c("cream", 0))
    rect(img, 4, 13, 15, 40, c("cream", 4))
    vline(img, 4, 13, 40, c("cream", 5))
    vline(img, 4, 13, 28, c("cream", 6))
    vline(img, 15, 13, 40, c("cream", 3))

    # Three moulded front court panels matching the three internal wedge bays
    panels = [(14, 19, 16), (22, 28, 25), (31, 39, 35)]
    for y0, y1, ym in panels:
        hline(img, 6, 13, y0, c("cream", 2))
        vline(img, 6, y0, y1, c("cream", 2))
        hline(img, 7, 13, y1, c("cream", 5))
        vline(img, 13, y0 + 1, y1, c("cream", 5))
        rect(img, 7, y0 + 1, 12, y1 - 1, c("cream", 4))
        rect(img, 7, y0 + 1, 10, y0 + 2, c("cream", 5))
        # Gilded court medallion accent
        px(img, 9, ym, c("yellow", 5))
        px(img, 10, ym, c("yellow", 3))

    # Horizontal divider rails
    hline(img, 5, 14, 20, c("cream", 5))
    hline(img, 5, 14, 21, c("cream", 3))
    hline(img, 5, 14, 29, c("cream", 5))
    hline(img, 5, 14, 30, c("cream", 3))

    # Brass pivot hinge pins along the right corner post (x=16)
    for hy in (15, 19, 24, 28, 36, 40):
        px(img, 16, hy, c("yellow", 3))

    # Base plinth & carved bracket feet (y=41..45)
    px(img, 2, 41, c("cream", 0))
    hline(img, 3, 11, 41, c("cream", 5))
    hline(img, 12, 16, 41, c("cream", 3))
    px(img, 17, 41, c("cream", 0))

    px(img, 2, 42, c("cream", 0))
    hline(img, 3, 11, 42, c("cream", 4))
    hline(img, 12, 16, 42, c("cream", 2))
    px(img, 17, 42, c("cream", 0))

    px(img, 2, 43, c("cream", 0))
    hline(img, 3, 5, 43, c("cream", 4))
    hline(img, 6, 13, 43, c("cream", 0))
    hline(img, 14, 16, 43, c("cream", 2))
    px(img, 17, 43, c("cream", 0))

    # Left foot
    px(img, 2, 44, c("cream", 0))
    px(img, 3, 44, c("cream", 4))
    px(img, 4, 44, c("cream", 3))
    px(img, 5, 44, c("cream", 0))
    hline(img, 2, 5, 45, c("cream", 0))

    # Right foot
    px(img, 14, 44, c("cream", 0))
    px(img, 15, 44, c("cream", 2))
    px(img, 16, 44, c("cream", 1))
    px(img, 17, 44, c("cream", 0))
    hline(img, 14, 17, 45, c("cream", 0))

    return img


def draw_lace_pillow_stand():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Floor contact shadow
    rect(img, 2, 28, 8, 29, c("pavement", 0))
    hline(img, 3, 7, 30, c("pavement", 0))
    hline(img, 3, 6, 29, c("ink", 0))

    rect(img, 23, 28, 29, 29, c("pavement", 0))
    hline(img, 24, 28, 30, c("pavement", 0))
    hline(img, 25, 28, 29, c("ink", 0))

    hline(img, 8, 23, 28, c("pavement", 0))

    # 2. Walnut Cradle Base, Sleigh Feet, Stretcher & Side Cheeks
    # Left sleigh foot (3/4 perspective: y=24..28, x=2..7)
    hline(img, 3, 6, 24, c("wood", 0))
    px(img, 2, 25, c("wood", 0))
    hline(img, 3, 5, 25, c("wood", 5))
    px(img, 6, 25, c("wood", 4))
    px(img, 7, 25, c("wood", 0))

    px(img, 2, 26, c("wood", 0))
    hline(img, 3, 4, 26, c("wood", 6))
    hline(img, 5, 6, 26, c("wood", 4))
    px(img, 7, 26, c("wood", 0))

    px(img, 2, 27, c("wood", 0))
    hline(img, 3, 5, 27, c("wood", 3))
    px(img, 6, 27, c("wood", 2))
    px(img, 7, 27, c("wood", 0))
    hline(img, 2, 7, 28, c("wood", 0))

    # Right sleigh foot (y=24..28, x=24..29)
    hline(img, 25, 28, 24, c("wood", 0))
    px(img, 24, 25, c("wood", 0))
    hline(img, 25, 27, 25, c("wood", 4))
    px(img, 28, 25, c("wood", 3))
    px(img, 29, 25, c("wood", 0))

    px(img, 24, 26, c("wood", 0))
    hline(img, 25, 26, 26, c("wood", 5))
    hline(img, 27, 28, 26, c("wood", 3))
    px(img, 29, 26, c("wood", 0))

    px(img, 24, 27, c("wood", 0))
    hline(img, 25, 27, 27, c("wood", 2))
    px(img, 28, 27, c("wood", 1))
    px(img, 29, 27, c("wood", 0))
    hline(img, 24, 29, 28, c("wood", 0))

    # Turned walnut lower stretcher rail (x=7..24, y=25..27)
    hline(img, 7, 24, 25, c("wood", 0))
    hline(img, 7, 15, 26, c("wood", 4))
    hline(img, 16, 24, 26, c("wood", 3))
    px(img, 9, 26, c("wood", 5))
    px(img, 22, 26, c("wood", 4))
    hline(img, 7, 24, 27, c("wood", 0))

    # Walnut cradle trough & carved front apron (x=5..26, y=18..23)
    hline(img, 6, 15, 19, c("wood", 5))
    hline(img, 16, 25, 19, c("wood", 4))
    rect(img, 6, 20, 25, 22, c("wood", 2))
    hline(img, 7, 15, 20, c("wood", 3))
    hline(img, 8, 23, 21, c("wood", 1))
    hline(img, 7, 16, 22, c("wood", 3))
    hline(img, 6, 25, 23, c("wood", 0))

    # Left upright cradle cheek & turned finial (x=2..6, y=7..24)
    hline(img, 3, 5, 7, c("wood", 0))
    px(img, 2, 8, c("wood", 0))
    px(img, 3, 8, c("wood", 6))
    px(img, 4, 8, c("wood", 5))
    px(img, 5, 8, c("wood", 0))
    px(img, 3, 9, c("wood", 4))
    px(img, 4, 9, c("wood", 3))
    px(img, 2, 9, c("wood", 0))
    px(img, 5, 9, c("wood", 0))

    for y in range(10, 25):
        px(img, 2 if y < 20 else 3, y, c("wood", 0))
        if y < 20:
            px(img, 3, y, c("wood", 5 if y < 16 else 4))
            px(img, 4, y, c("wood", 4 if y < 16 else 3))
            px(img, 5, y, c("wood", 0))
        else:
            px(img, 4, y, c("wood", 4))
            px(img, 5, y, c("wood", 3))
            px(img, 6, y, c("wood", 0))

    # Right upright cradle cheek & turned finial (x=25..29, y=7..24)
    hline(img, 26, 28, 7, c("wood", 0))
    px(img, 26, 8, c("wood", 0))
    px(img, 27, 8, c("wood", 5))
    px(img, 28, 8, c("wood", 3))
    px(img, 29, 8, c("wood", 0))
    px(img, 26, 9, c("wood", 0))
    px(img, 27, 9, c("wood", 3))
    px(img, 28, 9, c("wood", 2))
    px(img, 29, 9, c("wood", 0))

    for y in range(10, 25):
        if y < 20:
            px(img, 26, y, c("wood", 0))
            px(img, 27, y, c("wood", 3))
            px(img, 28, y, c("wood", 2 if y < 16 else 1))
            px(img, 29, y, c("wood", 0))
        else:
            px(img, 25, y, c("wood", 0))
            px(img, 26, y, c("wood", 3))
            px(img, 27, y, c("wood", 1))
            px(img, 28, y, c("wood", 0))

    # 3. Broad Blue Bolster sitting crosswise (x=5..26, y=4..19)
    bolster_span = {
        4: (8, 23),
        5: (6, 25),
        6: (5, 26),
        7: (5, 26),
        8: (5, 26),
        9: (5, 26),
        10: (5, 26),
        11: (5, 26),
        12: (5, 26),
        13: (5, 26),
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (6, 25),
        18: (6, 25),
        19: (7, 24),
    }
    for y, (x0, x1) in bolster_span.items():
        for x in range(x0, x1 + 1):
            is_border = (
                y in (4, 19)
                or x in (x0, x1)
                or (y == 5 and x in (6, 7, 24, 25))
                or (y == 18 and x in (6, 25))
            )
            if is_border:
                px(img, x, y, c("blue", 0))
            else:
                # 3/4 cylinder shading with top-left light
                if y == 5:
                    sh = 4 if x < 16 else 3
                elif y == 6:
                    sh = 4 if x < 23 else 3
                elif y in (7, 8):
                    if 7 <= x <= 19 and not (y == 8 and x in (7, 19)):
                        sh = 5
                    elif x <= 23:
                        sh = 4
                    else:
                        sh = 3
                elif y == 9:
                    sh = 5 if (8 <= x <= 15 and x % 2 == 0) else (4 if x <= 22 else 3)
                elif y in (10, 11):
                    sh = 4 if x <= 16 else 3
                elif y in (12, 13):
                    sh = 3 if x <= 21 else 2
                elif y in (14, 15):
                    sh = 2 if x <= 22 else 1
                elif y == 16:
                    sh = 2 if x <= 14 else 1
                else:
                    sh = 1
                px(img, x, y, c("blue", sh))

    # Gathered bolster end pleats & end rosettes
    px(img, 6, 12, c("cream", 4))
    px(img, 7, 10, c("blue", 2))
    px(img, 7, 12, c("blue", 2))
    px(img, 7, 14, c("blue", 1))

    px(img, 25, 12, c("cream", 2))
    px(img, 24, 10, c("blue", 1))
    px(img, 24, 12, c("blue", 1))
    px(img, 24, 14, c("blue", 0))

    # 4. Half-Finished Strip of White Scalloped Lace Falling Over Front (x=10..21, y=7..24)
    # Subtle drop shadow cast onto bolster right/underside & walnut apron
    for y in range(11, 19):
        px(img, 21 if (y % 3 != 1) else 22, y, c("blue", 0))
    for y in range(19, 23):
        px(img, 21, y, c("wood", 0))

    # Lace strip body with scalloped side picots & 3 bottom scallops
    for y in range(7, 25):
        # Asymmetric half-finished active working edge on top of bolster (y=7..9)
        if y == 7:
            lx0, lx1 = 11, 15
        elif y == 8:
            lx0, lx1 = 11, 18
        elif y == 23:
            lx0, lx1 = 11, 20
        elif y == 24:
            # Three rounded bottom scallops: (11..13), (15..16), (18..20)
            for sx in (11, 12, 13, 15, 16, 18, 19, 20):
                px(img, sx, 24, c("white", 0))
            for sx in (12, 15, 16, 19):
                px(img, sx, 23, c("white", 5))
            continue
        else:
            scallop_out = (y in (10, 11, 13, 14, 16, 17, 19, 20, 22))
            lx0 = 10 if scallop_out else 11
            lx1 = 21 if scallop_out else 20

        for x in range(lx0, lx1 + 1):
            on_edge = (
                x in (lx0, lx1)
                or (y == 7 and 11 <= x <= 15)
                or (y == 8 and 16 <= x <= 18)
                or (y == 9 and x >= 19)
                or (y == 23 and x in (11, 14, 17, 20))
            )
            if on_edge:
                # Soft lace outline using white ramp darks
                edge_sh = 1 if y <= 14 else 0
                px(img, x, y, c("white", edge_sh))
            else:
                # 3D lighting following the bolster top -> front curve -> free drape
                if y <= 11:
                    base_sh = 6 if x <= 17 else 5
                elif y <= 15:
                    base_sh = 5 if x <= 17 else 4
                elif y <= 18:
                    base_sh = 4 if x <= 17 else 3
                else:
                    base_sh = 5 if (y >= 21 and x % 2 == 0) else 4
                px(img, x, y, c("white", base_sh))

    # Openwork filigree diamond eyelets letting blue bolster & dark walnut peek through
    eyelets = [
        (13, 10), (16, 10),
        (12, 12), (15, 12), (18, 12),
        (14, 14), (17, 14),
        (12, 16), (15, 16), (18, 16),
        (14, 18), (17, 18),
        (13, 20), (16, 20), (18, 20),
        (12, 22), (15, 22), (19, 22),
    ]
    for ex, ey in eyelets:
        if ey <= 14:
            px(img, ex, ey, c("blue", 2))
        elif ey <= 18:
            px(img, ex, ey, c("blue", 1))
        else:
            px(img, ex, ey, c("wood", 1))
        # Bright lace stitch highlight adjacent to eyelet
        if ey <= 13:
            px(img, ex - 1, ey, c("white", 6))

    # Active half-finished pins & two tiny wooden bobbins on top of the bolster
    for pin_x, pin_y in ((11, 7), (15, 7), (18, 8), (20, 9)):
        px(img, pin_x, pin_y, c("yellow", 5))

    # Fine white working threads leading to two tiny resting bobbins on right top slope
    px(img, 19, 8, c("white", 3))
    px(img, 20, 8, c("white", 3))
    px(img, 21, 9, c("cedar", 5))
    px(img, 22, 9, c("cedar", 3))
    px(img, 22, 10, c("blue", 1))

    px(img, 21, 10, c("white", 3))
    px(img, 22, 11, c("cedar", 5))
    px(img, 23, 11, c("cedar", 2))
    px(img, 23, 12, c("blue", 1))

    return img


def draw_duchess_writing_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft floor contact shadow (opaque dark ramp pixels)
    rect(img, 5, 27, 25, 29, c("pavement", 0))
    rect(img, 9, 27, 21, 28, c("asphalt", 0))
    hline(img, 6, 9, 30, c("pavement", 0))
    hline(img, 21, 25, 30, c("pavement", 0))
    hline(img, 6, 8, 29, c("ink", 0))
    hline(img, 22, 24, 29, c("ink", 0))

    # 2. Back Walnut Legs (y=22..26)
    vline(img, 5, 22, 26, c("wood", 0))
    vline(img, 6, 22, 25, c("wood", 2))
    px(img, 6, 26, c("wood", 0))
    vline(img, 7, 22, 25, c("wood", 0))

    vline(img, 23, 22, 25, c("wood", 0))
    vline(img, 24, 22, 25, c("wood", 1))
    px(img, 24, 26, c("wood", 0))
    vline(img, 25, 22, 26, c("wood", 0))

    # 3. Backrest: Carved Walnut Crest Frame + Tufted Plum Velvet Cushion (x=6..24, y=2..15)
    crest_span = {
        2: (10, 20),
        3: (8, 22),
        4: (7, 23),
    }
    for y, (x0, x1) in crest_span.items():
        for x in range(x0, x1 + 1):
            if y == 2 or x in (x0, x1):
                px(img, x, y, c("wood", 0))
            elif y == 3:
                px(img, x, y, c("wood", 6 if x <= 14 else (5 if x <= 18 else 4)))
            else:
                px(img, x, y, c("wood", 5 if x <= 13 else 3))

    for y in range(5, 15):
        # Walnut side stiles
        px(img, 6, y, c("wood", 0))
        px(img, 7, y, c("wood", 5 if y < 11 else 4))
        px(img, 23, y, c("wood", 3 if y < 10 else 2))
        px(img, 24, y, c("wood", 0))

        # Tufted plum velvet upholstery (x=8..22)
        for x in range(8, 23):
            if y == 5 and (x <= 8 or x >= 22):
                px(img, x, y, c("pink", 0))
            elif y == 5:
                # 3/4 top roll of velvet backrest
                px(img, x, y, c("pink", 4 if 10 <= x <= 12 else (3 if x <= 17 else 2)))
            elif y == 6:
                px(img, x, y, c("pink", 3 if x <= 15 else 2))
            elif y >= 13:
                px(img, x, y, c("rooftile", 1) if x <= 15 else c("pink", 0))
            else:
                sh = 2 if (x <= 16 and y <= 10) else 1
                px(img, x, y, c("pink", sh))

    # Diamond button tufts & plush velvet highlights on backrest
    for tx, ty in ((11, 8), (15, 10), (19, 8)):
        px(img, tx, ty, c("aka", 0))
        px(img, tx - 1, ty - 1, c("pink", 3))
        px(img, tx, ty - 1, c("pink", 3))
        px(img, tx + 1, ty + 1, c("rooftile", 1))
        px(img, tx - 1, ty + 1, c("rooftile", 1))

    # 4. Plum Velvet Seat Cushion, Carved Walnut Apron & Front Cabriole Legs
    # Seat top plane (x=7..23, y=14..20)
    for y in range(14, 21):
        for x in range(7, 24):
            if x in (7, 23):
                px(img, x, y, c("pink", 0))
            elif y <= 15:
                px(img, x, y, c("pink", 1) if x <= 15 else c("rooftile", 1))
            elif x <= 11:
                px(img, x, y, c("pink", 3 if (x in (8, 9) and y in (17, 18)) else 2))
            else:
                px(img, x, y, c("pink", 1))

    # Plush front roll of seat cushion (y=21..22)
    hline(img, 7, 12, 21, c("pink", 2))
    hline(img, 13, 22, 21, c("aka", 0))  # Shadow directly under writing leaf
    hline(img, 7, 12, 22, c("pink", 1))
    hline(img, 13, 23, 22, c("rooftile", 1))
    px(img, 6, 21, c("pink", 0))
    px(img, 6, 22, c("pink", 0))

    # Carved walnut seat rail / apron (y=23..24)
    px(img, 6, 23, c("wood", 0))
    hline(img, 7, 12, 23, c("wood", 4))
    hline(img, 13, 17, 23, c("wood", 5))
    hline(img, 18, 23, 23, c("wood", 2))
    px(img, 24, 23, c("wood", 0))
    hline(img, 6, 24, 24, c("wood", 0))

    # Front-left cabriole walnut leg (x=6..8, y=24..29)
    px(img, 6, 24, c("wood", 0))
    px(img, 7, 24, c("wood", 5))
    px(img, 8, 24, c("wood", 3))
    px(img, 9, 24, c("wood", 0))

    px(img, 5, 25, c("wood", 0))
    px(img, 6, 25, c("wood", 5))
    px(img, 7, 25, c("wood", 4))
    px(img, 8, 25, c("wood", 0))

    for y in (26, 27):
        px(img, 6, y, c("wood", 0))
        px(img, 7, y, c("wood", 4 if y == 26 else 3))
        px(img, 8, y, c("wood", 0))

    px(img, 5, 28, c("wood", 0))
    px(img, 6, 28, c("wood", 4))
    px(img, 7, 28, c("wood", 3))
    px(img, 8, 28, c("wood", 0))
    hline(img, 5, 8, 29, c("wood", 0))

    # Front-right cabriole walnut leg (x=21..24, y=24..29)
    px(img, 21, 24, c("wood", 0))
    px(img, 22, 24, c("wood", 3))
    px(img, 23, 24, c("wood", 4))
    px(img, 24, 24, c("wood", 0))

    px(img, 22, 25, c("wood", 0))
    px(img, 23, 25, c("wood", 3))
    px(img, 24, 25, c("wood", 2))
    px(img, 25, 25, c("wood", 0))

    for y in (26, 27):
        px(img, 22, y, c("wood", 0))
        px(img, 23, y, c("wood", 2))
        px(img, 24, y, c("wood", 0))

    px(img, 22, 28, c("wood", 0))
    px(img, 23, 28, c("wood", 3))
    px(img, 24, 28, c("wood", 1))
    px(img, 25, 28, c("wood", 0))
    hline(img, 22, 25, 29, c("wood", 0))

    # 5. Ordinary Left Arm (plum velvet pad on carved walnut scroll support, x=3..8, y=11..21)
    # Walnut scroll front post
    for y in range(15, 22):
        px(img, 4, y, c("wood", 0))
        px(img, 5, y, c("wood", 5 if y <= 16 else 4))
        px(img, 6, y, c("wood", 3 if y <= 17 else 2))
        px(img, 7, y, c("wood", 0))
    px(img, 3, 15, c("wood", 0))
    px(img, 4, 15, c("wood", 6))

    # Padded plum velvet armrest top (angled forward-left in 3/4 perspective)
    arm_pad = {
        11: (5, 8),
        12: (4, 8),
        13: (3, 7),
        14: (3, 7),
    }
    for y, (x0, x1) in arm_pad.items():
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 11 or (y == 14 and x <= 6):
                px(img, x, y, c("pink", 0))
            else:
                px(img, x, y, c("pink", 3 if x <= 5 else 2))
    px(img, 5, 12, c("pink", 4))

    # 6. Cast shadow on left seat cushion & walnut spindle under the right writing leaf
    for y in range(15, 21):
        px(img, 10, y, c("rooftile", 1))
        px(img, 11, y, c("aka", 0))

    # Turned walnut support post under right side of writing leaf (x=23..26, y=19..23)
    for y in range(19, 23):
        px(img, 23, y, c("wood", 0))
        px(img, 24, y, c("wood", 4))
        px(img, 25, y, c("wood", 2))
        px(img, 26, y, c("wood", 0))

    # 7. Broad Kidney-Shaped Writing Leaf of Polished Walnut (x=11..29, y=10..21)
    # Top plane segments per row (creating concave inner kidney notch & broad sweeping outer arc)
    kidney_rows = {
        10: [(22, 25)],
        11: [(22, 27)],
        12: [(22, 28)],
        13: [(13, 16), (21, 29)],
        14: [(12, 17), (20, 29)],
        15: [(11, 29)],
        16: [(11, 29)],
        17: [(11, 29)],
        18: [(12, 28)],
        19: [(14, 26)],
    }

    top_set = set()
    for y, segs in kidney_rows.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                top_set.add((x, y))

    # Draw 2px vertical front slab thickness below the front convex edge of the kidney leaf
    for x, y in sorted(top_set):
        if (x, y + 1) not in top_set and y >= 15:
            # 1px walnut front bevel + 1px dark walnut bottom outline
            bevel_sh = 3 if x <= 20 else 2
            px(img, x, y + 1, c("wood", bevel_sh))
            px(img, x, y + 2, c("wood", 0))

    # Draw kidney leaf top plane with perimeter outline & rich walnut shading
    for x, y in sorted(top_set):
        is_outline = (
            (x - 1, y) not in top_set
            or (x + 1, y) not in top_set
            or (x, y - 1) not in top_set
            or (x, y + 1) not in top_set
        )
        if is_outline:
            # Crisp dark walnut border on outer silhouette; warm bevel lip on front edge
            if (x, y + 1) not in top_set and y >= 16 and (x - 1, y) in top_set and (x + 1, y) in top_set:
                px(img, x, y, c("wood", 3 if x > 21 else 4))
            else:
                px(img, x, y, c("wood", 0))
        else:
            # Smooth top-left to bottom-right walnut wood gradient
            if x <= 19 and y <= 16:
                sh = 5
            elif x <= 24 and y <= 17:
                sh = 4
            elif y <= 13:
                sh = 5 if x <= 25 else 4
            else:
                sh = 3
            px(img, x, y, c("wood", sh))

    # Inner lit rim catchlight along top-left & right-arm curves
    for rx, ry in ((13, 14), (14, 14), (15, 14), (23, 11), (24, 11), (25, 12)):
        px(img, rx, ry, c("wood", 6))

    # Subtle curved dark walnut woodgrain arcs
    for gx, gy in ((13, 17), (14, 18), (15, 18), (21, 17), (22, 17), (23, 16), (26, 14), (27, 15)):
        px(img, gx, gy, c("wood", 3))

    # Diagonal high-gloss specular polish streaks across the broad walnut leaf
    polish_6 = [(14, 15), (15, 16), (16, 17), (18, 16), (19, 17), (23, 13), (24, 14), (25, 15)]
    for sx, sy in polish_6:
        px(img, sx, sy, c("wood", 6))

    polish_bright = [(15, 15), (16, 16), (17, 16), (18, 17), (24, 13)]
    for sx, sy in polish_bright:
        px(img, sx, sy, c("cedar", 5))

    px(img, 16, 15, c("cedar", 6))
    px(img, 17, 16, c("cedar", 6))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-ballet-shoe-cabinet", (32, 48), draw_ballet_shoe_cabinet()),
        ("fa-court-lace-pillow-stand", (32, 32), draw_lace_pillow_stand()),
        ("fa-duchess-writing-chair", (32, 32), draw_duchess_writing_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()