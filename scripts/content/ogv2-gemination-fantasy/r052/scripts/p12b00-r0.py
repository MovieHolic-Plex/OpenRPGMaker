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


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


VALID_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def set_px(img, x, y, hex_color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def hline(img, x1, x2, y, hex_color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        set_px(img, x, y, hex_color)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def draw_papaya_half(img, x0, y0, shaded_right=False):
    """
    Draws one long oval lengthwise-cut papaya half (15x6 px) at (x0..x0+14, y0..y0+5),
    oriented stem-left to blossom-right so two halves placed end-to-end form a translational
    head-to-tail line without bilateral face/eye symmetry.
    """
    orng = PALETTE["orange"]
    red = PALETTE["red"]
    yel = PALETTE["yellow"]
    fol = PALETTE["foliage"]
    moss = PALETTE["moss"]
    ink = PALETTE["ink"]
    dw = PALETTE["darkwood"]

    # Row 0 (y0): top outline separating from whole papaya / tray behind
    hline(img, x0 + 4, x0 + 12, y0, orng[0])

    # Row 1 (y0 + 1): sunlit upper cut flesh plane
    set_px(img, x0 + 2, y0 + 1, orng[0])
    set_px(img, x0 + 3, y0 + 1, orng[0])
    for dx in range(4, 8):
        set_px(img, x0 + dx, y0 + 1, orng[4] if shaded_right and dx > 5 else orng[5])
    for dx in range(8, 12):
        set_px(img, x0 + dx, y0 + 1, orng[3] if shaded_right and dx > 10 else orng[4])
    set_px(img, x0 + 12, y0 + 1, orng[3])
    set_px(img, x0 + 13, y0 + 1, orng[0])

    # Row 2 (y0 + 2): tapered stem tip, coral cavity flesh, and narrow 7px stripe of black seeds
    set_px(img, x0 + 0, y0 + 2, fol[0])
    set_px(img, x0 + 1, y0 + 2, moss[2])
    set_px(img, x0 + 2, y0 + 2, orng[5] if not shaded_right else orng[4])
    set_px(img, x0 + 3, y0 + 2, orng[4])
    set_px(img, x0 + 4, y0 + 2, red[4])
    seeds = [ink[0], dw[0], ink[1], ink[0], dw[0], ink[1], ink[0]]
    for i, sc in enumerate(seeds):
        set_px(img, x0 + 5 + i, y0 + 2, sc)
    set_px(img, x0 + 12, y0 + 2, red[4])
    set_px(img, x0 + 13, y0 + 2, orng[3] if shaded_right else orng[4])
    set_px(img, x0 + 14, y0 + 2, orng[0])

    # Row 3 (y0 + 3): lower cut flesh rim cradling the seed stripe
    set_px(img, x0 + 0, y0 + 3, orng[0])
    set_px(img, x0 + 1, y0 + 3, orng[0])
    set_px(img, x0 + 2, y0 + 3, orng[4])
    set_px(img, x0 + 3, y0 + 3, orng[4])
    set_px(img, x0 + 4, y0 + 3, red[4])
    cavity_row = [red[4], orng[4], red[3], red[4], orng[4], red[3], orng[3]]
    for i, cc in enumerate(cavity_row):
        set_px(img, x0 + 5 + i, y0 + 3, cc)
    set_px(img, x0 + 12, y0 + 3, orng[3])
    set_px(img, x0 + 13, y0 + 3, orng[2] if shaded_right else orng[3])
    set_px(img, x0 + 14, y0 + 3, orng[0])

    # Row 4 (y0 + 4): 3/4 lower outer skin/rind thickness showing boat-like 3D volume
    set_px(img, x0 + 1, y0 + 4, orng[0])
    set_px(img, x0 + 2, y0 + 4, orng[0])
    set_px(img, x0 + 3, y0 + 4, moss[3])
    set_px(img, x0 + 4, y0 + 4, yel[3])
    set_px(img, x0 + 5, y0 + 4, orng[3])
    for dx in range(6, 10):
        set_px(img, x0 + dx, y0 + 4, orng[2])
    for dx in range(10, 13):
        set_px(img, x0 + dx, y0 + 4, orng[1])
    set_px(img, x0 + 13, y0 + 4, orng[0])

    # Row 5 (y0 + 5): bottom outline of papaya half sitting inside the tray
    hline(img, x0 + 3, x0 + 12, y0 + 5, orng[0])


def make_split_papaya_tray():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    straw = PALETTE["straw"]
    wood = PALETTE["wood"]
    dw = PALETTE["darkwood"]
    orng = PALETTE["orange"]
    yel = PALETTE["yellow"]
    fol = PALETTE["foliage"]
    moss = PALETTE["moss"]

    # 1. Soft opaque contact shadow under bottom-right of woven tray
    hline(img, 5, 28, 15, dw[0])
    hline(img, 27, 29, 14, dw[0])
    set_px(img, 29, 13, dw[0])

    # 2. Shallow rectangular-oval woven rattan tray (x=2..29, y=3..14)
    hline(img, 6, 25, 3, straw[0])
    set_px(img, 4, 4, straw[0])
    set_px(img, 5, 4, straw[0])
    hline(img, 6, 16, 4, straw[4])
    hline(img, 17, 25, 4, straw[3])
    set_px(img, 26, 4, straw[0])
    set_px(img, 27, 4, straw[0])

    set_px(img, 3, 5, straw[0])
    set_px(img, 4, 5, straw[4])
    for x in range(5, 27):
        set_px(img, x, 5, straw[1] if (x + 5) % 2 == 0 else wood[2])
    set_px(img, 27, 5, straw[2])
    set_px(img, 28, 5, straw[0])

    for y in range(6, 11):
        set_px(img, 2, y, straw[0])
        set_px(img, 3, y, straw[4] if y < 9 else straw[3])
        for x in range(4, 28):
            if y == 10:
                set_px(img, x, y, dw[1])
            else:
                set_px(img, x, y, straw[1] if (x + y) % 2 == 0 else wood[2])
        set_px(img, 28, y, straw[1])
        set_px(img, 29, y, straw[0])

    # 3. Whole papaya behind the split halves (off-center x=6..26, y=0..5)
    # Green stem peduncle on left
    set_px(img, 5, 2, fol[0])
    set_px(img, 6, 2, fol[3])
    set_px(img, 5, 3, fol[0])
    set_px(img, 6, 3, fol[2])
    set_px(img, 7, 2, fol[0])
    set_px(img, 7, 3, moss[3])
    set_px(img, 7, 4, fol[0])

    # Top outline & plump upper curve of whole papaya
    hline(img, 13, 23, 0, orng[0])
    hline(img, 9, 12, 1, fol[0])
    set_px(img, 13, 1, yel[4])
    set_px(img, 14, 1, orng[5])
    set_px(img, 15, 1, orng[5])
    set_px(img, 16, 1, orng[5])
    hline(img, 17, 21, 1, orng[4])
    set_px(img, 22, 1, orng[3])
    set_px(img, 23, 1, orng[3])
    set_px(img, 24, 1, orng[0])
    set_px(img, 25, 1, orng[0])

    # Whole papaya sunlit upper body (y=2)
    set_px(img, 8, 2, fol[0])
    set_px(img, 9, 2, fol[4])
    set_px(img, 10, 2, moss[4])
    set_px(img, 11, 2, yel[4])
    set_px(img, 12, 2, yel[4])
    hline(img, 13, 19, 2, orng[4])
    set_px(img, 15, 2, orng[5])
    set_px(img, 16, 2, orng[5])
    hline(img, 20, 23, 2, orng[3])
    set_px(img, 24, 2, orng[2])
    set_px(img, 25, 2, orng[2])
    set_px(img, 26, 2, orng[0])

    # Whole papaya midtone belly (y=3)
    set_px(img, 8, 3, fol[3])
    set_px(img, 9, 3, moss[3])
    set_px(img, 10, 3, yel[3])
    set_px(img, 11, 3, orng[4])
    hline(img, 12, 21, 3, orng[3])
    hline(img, 22, 24, 3, orng[2])
    set_px(img, 25, 3, orng[1])
    set_px(img, 26, 3, orng[0])

    # Whole papaya shaded lower belly (y=4..5, tucked behind front split halves)
    set_px(img, 8, 4, fol[0])
    set_px(img, 9, 4, moss[2])
    set_px(img, 10, 4, orng[2])
    hline(img, 11, 21, 4, orng[2])
    hline(img, 22, 24, 4, orng[1])
    set_px(img, 25, 4, orng[1])
    set_px(img, 26, 4, orng[0])

    hline(img, 9, 25, 5, orng[1])
    set_px(img, 25, 5, orng[0])

    # 4. Two lengthwise-cut papaya halves placed end-to-end in a line (y=5..10)
    # Half 1: x=1..15 (projects 1px past left rim x=2); Half 2: x=16..30 (projects 1px past right rim x=29)
    draw_papaya_half(img, 1, 5, shaded_right=False)
    draw_papaya_half(img, 16, 5, shaded_right=True)

    # 5. Front braided rim (y=11) and 3/4 woven basket front face (y=12..14)
    set_px(img, 2, 11, straw[0])
    for x in range(3, 29):
        if x < 19:
            c = straw[5] if x in (5, 9, 13) else (straw[4] if (x // 2) % 2 == 0 else straw[3])
        else:
            c = straw[3] if (x // 2) % 2 == 0 else straw[2]
        set_px(img, x, 11, c)
    set_px(img, 29, 11, straw[0])

    # Front woven wall row 1 (y=12)
    set_px(img, 2, 12, straw[0])
    for x in range(3, 29):
        phase = x % 3
        if x <= 20:
            c = straw[4] if phase == 1 else (straw[2] if phase == 2 else straw[1])
        else:
            c = straw[3] if phase == 1 else (straw[1] if phase == 2 else straw[0])
        set_px(img, x, 12, c)
    set_px(img, 29, 12, straw[0])

    # Front woven wall row 2 (y=13)
    set_px(img, 3, 13, straw[0])
    for x in range(4, 28):
        phase = (x + 1) % 3
        if x <= 19:
            c = straw[3] if phase == 1 else (straw[1] if phase == 2 else straw[2])
        else:
            c = straw[2] if phase == 1 else (straw[0] if phase == 2 else straw[1])
        set_px(img, x, 13, c)
    set_px(img, 28, 13, straw[0])

    # Tray bottom outline (y=14)
    hline(img, 4, 19, 14, straw[0])
    hline(img, 20, 27, 14, wood[0])

    return img


def draw_corn_block(img, x_start, y_c, mode="full", darkened=False):
    """
    Draws a 3px-wide lockstep ring of purple corn kernels (2px plump kernel crown + 1px dark groove)
    centered vertically at y_c, preserving 3 unbroken longitudinal rows of glossy purple kernels.
    """
    ink = PALETTE["ink"]
    pink = PALETTE["pink"]
    roof = PALETTE["rooftile"]

    if darkened:
        k_top = [pink[1], roof[1], ink[1]]
        s_top = [ink[1], ink[1], ink[0]]
        k_mid = [pink[2], pink[1], pink[0]]
        s_bot = [ink[0], ink[0], ink[0]]
        k_bot = [roof[1], ink[1], ink[0]]
    else:
        k_top = [pink[3], pink[2], pink[1]]
        s_top = [pink[0], pink[0], ink[0]]
        k_mid = [pink[4], pink[2], pink[0]]
        s_bot = [ink[1], ink[1], ink[0]]
        k_bot = [pink[1], roof[1], ink[1]]

    for dx in range(3):
        x = x_start + dx
        if mode == "full":
            set_px(img, x, y_c - 3, ink[0])
            set_px(img, x, y_c - 2, k_top[dx])
            set_px(img, x, y_c - 1, s_top[dx])
            set_px(img, x, y_c, k_mid[dx])
            set_px(img, x, y_c + 1, s_bot[dx])
            set_px(img, x, y_c + 2, k_bot[dx])
            set_px(img, x, y_c + 3, ink[0])
        elif mode == "taper2":
            # 2 visible rows of kernels near tapered tip
            set_px(img, x, y_c - 2, ink[0])
            set_px(img, x, y_c - 1, k_top[dx])
            set_px(img, x, y_c, s_top[dx])
            set_px(img, x, y_c + 1, k_bot[dx] if darkened else [pink[2], pink[1], roof[1]][dx])
            set_px(img, x, y_c + 2, ink[0])


def make_purple_corn_fan():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wood = PALETTE["wood"]
    cedar = PALETTE["cedar"]
    dw = PALETTE["darkwood"]
    ink = PALETTE["ink"]
    pink = PALETTE["pink"]
    roof = PALETTE["rooftile"]
    straw = PALETTE["straw"]
    cream = PALETTE["cream"]
    moss = PALETTE["moss"]

    # 1. Contact shadow beneath wooden board & handle
    hline(img, 5, 29, 15, dw[0])
    set_px(img, 29, 14, dw[0])
    for y in range(12, 15):
        set_px(img, 30, y, dw[0])
    hline(img, 2, 3, 11, dw[0])

    # 2. 3/4 Wooden cutting/display board with left handle lug
    # Handle lug (x=1..3, y=6..10)
    hline(img, 2, 3, 6, wood[0])
    set_px(img, 1, 7, wood[0])
    set_px(img, 2, 7, cedar[5])
    set_px(img, 3, 7, cedar[4])
    set_px(img, 1, 8, wood[0])
    set_px(img, 2, 8, wood[0])
    set_px(img, 3, 8, cedar[4])
    set_px(img, 1, 9, wood[0])
    set_px(img, 2, 9, cedar[2])
    set_px(img, 3, 9, cedar[2])
    hline(img, 2, 3, 10, wood[0])

    # Main board top outline (y=2) & sunlit top bevel (y=3)
    hline(img, 5, 28, 2, wood[0])
    set_px(img, 4, 3, wood[0])
    hline(img, 5, 26, 3, cedar[5])
    hline(img, 27, 28, 3, cedar[4])
    set_px(img, 29, 3, wood[0])

    # Main board top plane (y=4..10) with horizontal wood grain
    for y in range(4, 11):
        set_px(img, 4, y, wood[0])
        set_px(img, 5, y, cedar[5] if y < 9 else cedar[4])
        for x in range(6, 29):
            base = cedar[4] if x < 24 else cedar[3]
            if (y == 5 and 9 <= x <= 18) or (y == 8 and 7 <= x <= 21) or (y == 10 and 12 <= x <= 25):
                base = cedar[3] if x < 24 else cedar[2]
            elif y == 6 and 7 <= x <= 13:
                base = cedar[5]
            set_px(img, x, y, base)
        set_px(img, 29, y, wood[0])

    # Front lip bevel (y=11) & 3/4 vertical front plank thickness (y=12..14)
    set_px(img, 4, 11, wood[0])
    hline(img, 5, 18, 11, cedar[5])
    hline(img, 19, 28, 11, cedar[4])
    set_px(img, 29, 11, wood[0])

    set_px(img, 4, 12, wood[0])
    for x in range(5, 29):
        c = cedar[2] if x < 22 else cedar[1]
        if x in (8, 13, 19):
            c = cedar[3]
        set_px(img, x, 12, c)
    set_px(img, 29, 12, wood[0])

    set_px(img, 4, 13, wood[0])
    for x in range(5, 29):
        set_px(img, x, 13, cedar[1] if x < 20 else wood[2])
    set_px(img, 29, 13, wood[0])

    hline(img, 5, 28, 14, wood[0])

    # 3. Cast shadows of the two crossed cobs onto the wooden board surface
    hline(img, 7, 12, 12, wood[2])
    hline(img, 10, 14, 11, cedar[1])
    hline(img, 19, 24, 9, cedar[2])
    hline(img, 22, 26, 7, cedar[2])
    hline(img, 7, 11, 7, cedar[2])

    # 4. Cob A (lower cob: bottom-left stalk at x=5..6, y=10..11 -> top-right tip at x=27, y=3)
    set_px(img, 5, 9, straw[0])
    set_px(img, 5, 10, straw[0])
    set_px(img, 5, 11, straw[0])
    set_px(img, 6, 9, straw[4])
    set_px(img, 6, 10, moss[3])
    set_px(img, 6, 11, straw[2])
    set_px(img, 6, 12, straw[0])

    draw_corn_block(img, 7, 9, mode="full", darkened=False)
    draw_corn_block(img, 10, 8, mode="full", darkened=True)
    draw_corn_block(img, 13, 7, mode="full", darkened=True)
    draw_corn_block(img, 16, 6, mode="full", darkened=True)
    draw_corn_block(img, 19, 5, mode="full", darkened=False)
    draw_corn_block(img, 22, 4, mode="taper2", darkened=False)

    # Cob A tapered rounded purple kernel tip at top-right (x=25..27, rising to y=1)
    set_px(img, 25, 1, ink[0])
    set_px(img, 25, 2, pink[3])
    set_px(img, 25, 3, pink[0])
    set_px(img, 25, 4, pink[2])
    set_px(img, 25, 5, ink[0])

    set_px(img, 26, 2, ink[0])
    set_px(img, 26, 3, pink[2])
    set_px(img, 26, 4, roof[1])
    set_px(img, 26, 5, ink[0])

    set_px(img, 27, 3, ink[0])
    set_px(img, 27, 4, ink[0])

    # 5. Back/upper peeled pale husk leaf behind Cob B's base (x=21..28, y=6..9)
    hline(img, 26, 27, 6, straw[0])
    hline(img, 23, 25, 7, straw[0])
    set_px(img, 26, 7, cream[5])
    set_px(img, 27, 7, cream[4])
    set_px(img, 28, 7, straw[0])

    hline(img, 21, 22, 8, straw[0])
    set_px(img, 23, 8, cream[4])
    set_px(img, 24, 8, cream[5])
    set_px(img, 25, 8, cream[3])
    set_px(img, 26, 8, cream[2])
    set_px(img, 27, 8, straw[0])
    hline(img, 21, 25, 9, cream[2])

    # 6. Cob B (upper crossed cob: top-left tip x=5, y=3 -> bottom-right husk x=21, y=9)
    set_px(img, 5, 2, ink[0])
    set_px(img, 5, 3, ink[0])
    set_px(img, 6, 1, ink[0])
    set_px(img, 6, 2, pink[3])
    set_px(img, 6, 3, pink[1])
    set_px(img, 6, 4, ink[0])

    draw_corn_block(img, 7, 3, mode="taper2", darkened=False)
    draw_corn_block(img, 10, 5, mode="full", darkened=False)
    draw_corn_block(img, 13, 6, mode="full", darkened=False)
    draw_corn_block(img, 16, 7, mode="full", darkened=False)
    draw_corn_block(img, 19, 8, mode="full", darkened=False)

    # 7. Peeled-back pale cream husks on Cob B (sheath base, knot, and broad front folded leaf)
    # Husk sheath & twisted shank knot (x=21..29, y=8..12)
    set_px(img, 22, 8, straw[1])
    set_px(img, 23, 8, cream[5])
    set_px(img, 24, 8, cream[4])

    set_px(img, 21, 9, straw[1])
    set_px(img, 22, 9, cream[5])
    set_px(img, 23, 9, cream[4])
    set_px(img, 24, 9, cream[5])
    set_px(img, 25, 9, cream[3])
    set_px(img, 26, 9, straw[0])

    set_px(img, 21, 10, straw[1])
    set_px(img, 22, 10, cream[4])
    set_px(img, 23, 10, cream[3])
    set_px(img, 24, 10, cream[4])
    set_px(img, 25, 10, cream[2])
    set_px(img, 26, 10, straw[3])
    hline(img, 27, 28, 10, straw[0])

    set_px(img, 22, 11, cream[3])
    set_px(img, 23, 11, cream[2])
    set_px(img, 24, 11, straw[3])
    set_px(img, 25, 11, straw[2])
    set_px(img, 26, 11, straw[2])
    set_px(img, 27, 11, cream[3])
    set_px(img, 28, 11, straw[2])
    set_px(img, 29, 11, straw[0])

    hline(img, 23, 28, 12, straw[0])

    # Broad front husk leaf peeled open and folded back toward bottom-left (x=14..23, y=9..14)
    hline(img, 18, 21, 9, straw[1])

    set_px(img, 17, 10, straw[0])
    set_px(img, 18, 10, cream[6])
    set_px(img, 19, 10, cream[6])
    set_px(img, 20, 10, cream[5])
    set_px(img, 21, 10, cream[5])
    set_px(img, 22, 10, cream[4])

    set_px(img, 16, 11, straw[0])
    set_px(img, 17, 11, cream[5])
    set_px(img, 18, 11, cream[4])
    set_px(img, 19, 11, cream[5])
    set_px(img, 20, 11, cream[3])
    set_px(img, 21, 11, cream[4])
    set_px(img, 22, 11, cream[3])
    set_px(img, 23, 11, straw[1])

    set_px(img, 15, 12, straw[0])
    set_px(img, 16, 12, cream[5])
    set_px(img, 17, 12, cream[4])
    set_px(img, 18, 12, cream[3])
    set_px(img, 19, 12, cream[4])
    set_px(img, 20, 12, cream[2])
    hline(img, 21, 22, 12, straw[0])

    set_px(img, 14, 13, straw[0])
    set_px(img, 15, 13, cream[4])
    set_px(img, 16, 13, cream[3])
    set_px(img, 17, 13, cream[2])
    hline(img, 18, 20, 13, straw[0])

    hline(img, 15, 17, 14, straw[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-split-papaya-tray", (32, 16), make_split_papaya_tray()),
        ("fa-market-purple-corn-fan", (32, 16), make_purple_corn_fan()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()