import math
import os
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
    s = h[1:] if h[0] == "#" else h
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for shades in RAMP.values() for rgba in shades}
TRANSPARENT = (0, 0, 0, 0)


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def put_row(img, x0, y, colors):
    for i, c in enumerate(colors):
        if c is not None:
            put(img, x0 + i, y, c)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def make_bottle_crate():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    ink = RAMP["ink"]
    pave = RAMP["pavement"]
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    kuro = RAMP["kuro"]
    steel = RAMP["steel"]
    orange = RAMP["orange"]

    # Opaque contact shadow beneath the low oak crate
    hline(img, 3, 29, 30, pave[0])
    hline(img, 2, 29, 29, ink[0])
    put(img, 1, 29, pave[0])
    put(img, 30, 29, pave[0])
    put(img, 30, 28, pave[0])

    # Back wall and deep interior cavity of the low oak crate in 3/4 top-down view
    hline(img, 1, 30, 11, wood[0])
    hline(img, 2, 15, 12, cedar[5])
    hline(img, 16, 29, 12, wood[6])
    put(img, 1, 12, wood[0])
    put(img, 30, 12, wood[0])
    hline(img, 2, 29, 13, wood[3])
    put(img, 1, 13, wood[0])
    put(img, 30, 13, wood[0])
    rect(img, 2, 14, 29, 23, wood[1])
    rect(img, 4, 15, 27, 22, wood[0])

    # Internal oak divider slats visible between bottle shoulders
    for dx in (11, 19):
        put(img, dx, 12, wood[5])
        put(img, dx + 1, 12, wood[4])
        vline(img, dx, 13, 16, wood[3])
        vline(img, dx + 1, 13, 16, wood[2])

    # Three broad-shouldered iron bottles with blunt copper stoppers
    bottle_xs = [4, 12, 20]
    for idx, bx in enumerate(bottle_xs):
        spec = steel[6] if idx < 2 else kuro[7]
        c_top = orange[5] if idx < 2 else orange[4]

        # Blunt copper stopper with 3/4 top plane and cylindrical plug
        put_row(img, bx + 2, 1, [None, orange[0], orange[0], None])
        put_row(img, bx + 2, 2, [orange[0], c_top, orange[4], orange[0]])
        put_row(img, bx + 2, 3, [orange[0], orange[4], orange[3], orange[0]])
        put_row(img, bx + 2, 4, [orange[0], orange[3], orange[2], orange[0]])
        put_row(img, bx + 2, 5, [orange[0], orange[2], orange[1], orange[0]])

        # Forged iron lip collar and short neck
        put_row(img, bx + 1, 6, [kuro[0], kuro[6], kuro[7], kuro[5], kuro[3], kuro[0]])
        put_row(img, bx + 2, 7, [kuro[0], kuro[4], kuro[2], kuro[0]])
        put_row(img, bx + 1, 8, [kuro[0], kuro[5], kuro[6], kuro[4], kuro[2], kuro[0]])

        # Broad upward-facing iron shoulder dome
        put_row(img, bx, 9, [kuro[0], kuro[6], kuro[7], kuro[6], kuro[5], kuro[3], kuro[1], kuro[0]])
        put_row(img, bx, 10, [kuro[0], kuro[6], spec, kuro[7], kuro[5], kuro[4], kuro[2], kuro[0]])
        put_row(img, bx, 11, [kuro[0], kuro[5], kuro[7], kuro[6], kuro[5], kuro[3], kuro[2], kuro[0]])
        put_row(img, bx, 12, [kuro[0], kuro[4], kuro[6], kuro[5], kuro[4], kuro[3], kuro[1], kuro[0]])

        # Shoulder-to-belly ridge and exposed cylindrical iron belly
        put_row(img, bx, 13, [kuro[0], kuro[4], kuro[7], kuro[6], kuro[4], kuro[3], kuro[1], kuro[0]])
        for y in range(14, 20):
            mid = kuro[5] if y < 18 else kuro[4]
            hi = kuro[6] if y < 19 else kuro[5]
            put_row(img, bx, y, [kuro[0], kuro[3], hi, mid, kuro[4], kuro[2], kuro[1], kuro[0]])
        put_row(img, bx, 20, [kuro[0], kuro[3], kuro[5], kuro[4], kuro[3], kuro[2], kuro[1], kuro[0]])
        put_row(img, bx, 21, [kuro[0], kuro[2], kuro[4], kuro[3], kuro[2], kuro[1], kuro[1], kuro[0]])
        put_row(img, bx, 22, [kuro[0], kuro[1], kuro[3], kuro[2], kuro[1], kuro[1], kuro[0], kuro[0]])

    # Left and right crate side walls receding in 3/4 view
    for y in range(12, 18):
        top_l = cedar[5] if y < 15 else wood[6]
        put_row(img, 1, y, [wood[0], top_l, wood[3]])
        put_row(img, 28, y, [wood[4], wood[5], wood[0]])

    # Front full-height corner cheeks flanking the cut-down front window
    put_row(img, 1, 17, [wood[0], cedar[5], cedar[5], wood[6], wood[0]])
    put_row(img, 1, 18, [wood[0], wood[6], wood[6], wood[5], wood[0]])
    put_row(img, 26, 17, [wood[0], wood[5], wood[5], wood[4], wood[0]])
    put_row(img, 26, 18, [wood[0], wood[5], wood[4], wood[4], wood[0]])

    for y in range(19, 23):
        put_row(img, 1, y, [wood[0], wood[5], wood[5], wood[4], wood[0]])
        put_row(img, 26, y, [wood[0], wood[3], wood[3], wood[2], wood[0]])
    put(img, 5, 22, cedar[5])
    put(img, 6, 22, wood[0])
    put(img, 25, 22, wood[0])
    put(img, 26, 22, wood[5])

    # Cut-down front plank top thickness plane exposing bottle bellies
    hline(img, 6, 25, 22, wood[0])
    hline(img, 5, 14, 23, cedar[5])
    hline(img, 15, 22, 23, wood[6])
    hline(img, 23, 26, 23, wood[5])
    put_row(img, 1, 23, [wood[0], wood[5], wood[4], wood[4]])
    put_row(img, 27, 23, [wood[3], wood[3], wood[2], wood[0]])

    # Lower front oak plank face with wood grain and seam
    for y in range(24, 28):
        put(img, 1, y, wood[0])
        put(img, 30, y, wood[0])
    hline(img, 2, 16, 24, wood[5])
    hline(img, 17, 29, 24, wood[4])

    hline(img, 2, 14, 25, wood[4])
    hline(img, 15, 25, 25, wood[3])
    hline(img, 26, 29, 25, wood[2])
    put(img, 8, 25, wood[5])
    put(img, 9, 25, wood[5])
    put(img, 19, 25, wood[4])

    hline(img, 2, 20, 26, wood[2])
    hline(img, 21, 29, 26, wood[1])

    hline(img, 2, 13, 27, wood[4])
    hline(img, 14, 24, 27, wood[3])
    hline(img, 25, 29, 27, wood[2])
    put(img, 11, 27, wood[2])
    put(img, 22, 27, wood[2])

    hline(img, 1, 30, 28, wood[0])

    # Iron corner straps and rivets on oak crate
    for y in (19, 20, 26, 27):
        put_row(img, 2, y, [steel[0], steel[4], steel[1]])
        put_row(img, 27, y, [steel[1], steel[3], steel[0]])
    put(img, 3, 19, steel[5])
    put(img, 3, 26, steel[5])
    put(img, 28, 19, steel[4])
    put(img, 28, 26, steel[4])

    return img


def draw_spoked_wheel(img, cx, cy):
    kuro = RAMP["kuro"]
    steel = RAMP["steel"]

    # 3/4 top-down wheel with upper tire tread plane and spoked side face
    hline(img, cx - 2, cx + 2, cy - 6, kuro[0])
    put_row(
        img,
        cx - 4,
        cy - 5,
        [kuro[0], kuro[6], steel[5], kuro[7], kuro[6], kuro[5], kuro[4], kuro[3], kuro[0]],
    )
    put_row(
        img,
        cx - 4,
        cy - 4,
        [kuro[0], kuro[5], kuro[6], kuro[5], kuro[5], kuro[4], kuro[3], kuro[2], kuro[0]],
    )
    put_row(
        img,
        cx - 5,
        cy - 3,
        [kuro[0], kuro[5], kuro[0], kuro[0], kuro[0], kuro[4], kuro[0], kuro[0], kuro[0], kuro[2], kuro[0]],
    )
    put_row(
        img,
        cx - 5,
        cy - 2,
        [kuro[0], kuro[5], kuro[0], None, None, kuro[5], None, None, kuro[0], kuro[2], kuro[0]],
    )
    put_row(
        img,
        cx - 5,
        cy - 1,
        [kuro[0], kuro[5], kuro[0], None, kuro[4], steel[6], kuro[2], None, kuro[0], kuro[2], kuro[0]],
    )
    put_row(
        img,
        cx - 5,
        cy,
        [kuro[0], kuro[4], kuro[5], kuro[5], steel[5], kuro[6], kuro[2], kuro[4], kuro[3], kuro[2], kuro[0]],
    )
    put_row(
        img,
        cx - 5,
        cy + 1,
        [kuro[0], kuro[4], kuro[0], None, kuro[2], kuro[1], kuro[0], None, kuro[0], kuro[1], kuro[0]],
    )
    put_row(
        img,
        cx - 5,
        cy + 2,
        [kuro[0], kuro[3], kuro[0], None, None, kuro[4], None, None, kuro[0], kuro[1], kuro[0]],
    )
    put_row(
        img,
        cx - 4,
        cy + 3,
        [kuro[0], kuro[3], kuro[5], kuro[5], kuro[3], kuro[4], kuro[3], kuro[1], kuro[0]],
    )
    put_row(
        img,
        cx - 4,
        cy + 4,
        [kuro[0], kuro[3], kuro[3], kuro[2], kuro[2], kuro[2], kuro[1], kuro[1], kuro[0]],
    )
    hline(img, cx - 2, cx + 2, cy + 5, kuro[0])


def make_handcart():
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    ink = RAMP["ink"]
    pave = RAMP["pavement"]
    kuro = RAMP["kuro"]
    steel = RAMP["steel"]
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    cream = RAMP["cream"]

    # Ground contact shadows beneath rear skids, wheels, forward toes, and billet
    hline(img, 7, 11, 17, pave[0])
    hline(img, 8, 10, 16, ink[0])
    hline(img, 6, 12, 27, pave[0])
    hline(img, 7, 11, 26, ink[0])

    hline(img, 18, 24, 15, pave[0])
    hline(img, 15, 25, 30, pave[0])
    hline(img, 16, 24, 29, ink[0])

    hline(img, 26, 44, 16, pave[0])
    hline(img, 29, 41, 15, ink[0])
    hline(img, 25, 45, 26, pave[0])
    hline(img, 26, 44, 25, ink[0])

    # Far spoked iron wheel behind cart rails
    draw_spoked_wheel(img, 21, 9)

    # Rear curved iron U-skids supporting the tipped-back frame
    vline(img, 8, 9, 15, kuro[0])
    vline(img, 9, 9, 15, kuro[3])
    vline(img, 10, 10, 15, kuro[0])
    put(img, 9, 15, kuro[0])

    vline(img, 7, 18, 24, kuro[0])
    vline(img, 8, 18, 25, kuro[5])
    vline(img, 9, 18, 24, kuro[1])
    put(img, 8, 25, kuro[0])
    hline(img, 9, 10, 25, kuro[0])
    hline(img, 9, 10, 24, kuro[4])
    hline(img, 9, 10, 23, kuro[0])
    vline(img, 11, 19, 24, kuro[3])
    vline(img, 12, 19, 24, kuro[0])

    # Rear grip crossbar and transverse iron braces across the ladder frame
    vline(img, 2, 7, 16, kuro[0])
    vline(img, 3, 6, 17, steel[5])
    vline(img, 4, 6, 17, kuro[4])
    put(img, 3, 6, kuro[0])
    put(img, 4, 6, kuro[0])
    put(img, 3, 17, kuro[0])
    put(img, 4, 17, kuro[0])
    put(img, 3, 8, steel[6])
    put(img, 3, 9, steel[6])

    for sx, y_top, y_bot in ((9, 8, 16), (15, 10, 18)):
        vline(img, sx - 1, y_top, y_bot, kuro[0])
        vline(img, sx, y_top, y_bot, kuro[5])
        vline(img, sx + 1, y_top, y_bot, kuro[2])
        vline(img, sx + 2, y_top, y_bot, kuro[0])

    # Heavy iron axle bolster bed
    rect(img, 21, 11, 24, 21, kuro[4])
    vline(img, 21, 11, 21, kuro[0])
    vline(img, 22, 11, 21, kuro[5])
    vline(img, 24, 11, 21, kuro[2])

    # Tipped-back twin handle rails sloping from rear handle down-right to axle
    for x in range(3, 24):
        dy = (x - 3) // 4
        yn = 6 + dy
        ys = 15 + dy
        put(img, x, yn, kuro[0])
        put(img, x, yn + 1, steel[5] if x < 14 else kuro[6])
        put(img, x, yn + 2, kuro[3])
        put(img, x, yn + 3, kuro[0])

        put(img, x, ys, kuro[0])
        put(img, x, ys + 1, steel[5] if x < 16 else kuro[6])
        put(img, x, ys + 2, kuro[3])
        put(img, x, ys + 3, kuro[0])

    # Upright iron heel backstop at the base of the rails
    rect(img, 23, 8, 25, 20, kuro[3])
    vline(img, 23, 8, 20, kuro[0])
    vline(img, 24, 8, 19, kuro[6])
    vline(img, 25, 8, 20, kuro[0])
    hline(img, 23, 25, 7, kuro[0])
    put(img, 24, 8, steel[6])

    # Long forged-iron fork toes pointing forward beneath the pale oak billet
    for x in range(24, 43):
        yn = 11 if x < 35 else 10
        put(img, x, yn, kuro[0])
        put(img, x, yn + 1, steel[5] if x > 38 else kuro[6])
        put(img, x, yn + 2, kuro[5])
        put(img, x, yn + 3, kuro[2])
        put(img, x, yn + 4, kuro[0])
    for x in (43, 44):
        put(img, x, 10, kuro[0])
        put(img, x, 11, steel[6])
        put(img, x, 12, kuro[4])
        put(img, x, 13, kuro[0])
    put(img, 45, 11, kuro[0])
    put(img, 45, 12, kuro[0])

    for x in range(24, 44):
        ys = 20 if x < 36 else 19
        put(img, x, ys, kuro[0])
        put(img, x, ys + 1, steel[5] if x > 40 else kuro[6])
        put(img, x, ys + 2, kuro[5])
        put(img, x, ys + 3, kuro[2])
        put(img, x, ys + 4, kuro[0])
    for x in (44, 45):
        put(img, x, 19, kuro[0])
        put(img, x, 20, steel[6])
        put(img, x, 21, kuro[4])
        put(img, x, 22, kuro[0])
    put(img, 46, 20, kuro[0])
    put(img, 46, 21, kuro[0])

    # Upright split billet of pale oak seated atop the two forward fork toes
    for y in range(6, 20):
        put(img, 29, y, wood[0])
        bark_sh = wood[3] if (y % 3 != 0) else wood[2]
        put(img, 30, y, bark_sh)
        put(img, 31, y, cedar[5] if y % 4 == 0 else cream[4])
        put(img, 32, y, cream[5])
        put(img, 33, y, cream[6] if y < 15 else cream[5])
        put(img, 34, y, cedar[5] if 10 <= y <= 16 else cream[5])
        put(img, 35, y, cream[5] if y % 3 else cream[4])
        put(img, 36, y, cream[6] if y < 18 else cream[5])
        put(img, 37, y, cream[3])
        put(img, 38, y, cedar[5] if y % 3 == 1 else cream[3])
        put(img, 39, y, cream[2] if y < 16 else cedar[4])
        put(img, 40, y, cedar[0])

    put_row(
        img,
        29,
        20,
        [wood[0], wood[1], cedar[0], cedar[1], cedar[1], cedar[1], cedar[0], cedar[1], cedar[0], cedar[0], cedar[0], None],
    )
    hline(img, 32, 38, 21, cedar[0])

    # 3/4 top D-wedge split end-grain plane of the pale oak billet
    hline(img, 32, 36, 2, wood[0])
    put_row(img, 30, 3, [wood[0], wood[0], wood[3], wood[4], wood[3], wood[2], cream[6], cream[5], cedar[0]])
    put_row(
        img,
        29,
        4,
        [wood[0], wood[3], wood[4], cream[6], cream[6], cream[5], cedar[5], cedar[4], cream[5], cream[4], cedar[0]],
    )
    put_row(
        img,
        29,
        5,
        [wood[0], wood[2], cream[5], cream[6], cream[5], cedar[5], cream[6], cream[5], cedar[4], cream[4], cream[3], cedar[0]],
    )
    put_row(
        img,
        29,
        6,
        [wood[0], wood[3], cream[6], cream[6], cedar[5], cedar[4], cream[5], cedar[3], cream[5], cream[4], cream[3], cedar[0]],
    )
    put_row(
        img,
        30,
        7,
        [wood[2], cream[6], cream[6], cream[6], cream[5], cream[6], cream[6], cream[4], cream[4], cedar[3]],
    )
    put_row(img, 33, 8, [cream[6], cream[6], cream[6], cream[6], cream[4]])

    # Foreground spoked iron wheel overlapping the near rail
    draw_spoked_wheel(img, 20, 24)

    return img


def make_bell_clapper():
    img = Image.new("RGBA", (32, 48), TRANSPARENT)
    ink = RAMP["ink"]
    pave = RAMP["pavement"]
    kuro = RAMP["kuro"]
    steel = RAMP["steel"]
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]

    # Contact shadow beneath the square oak cradle
    hline(img, 3, 29, 46, pave[0])
    hline(img, 2, 29, 45, ink[0])
    put(img, 30, 45, pave[0])
    hline(img, 8, 23, 44, ink[0])

    # Back half of the square oak cradle and recessed socket well
    hline(img, 2, 7, 28, wood[0])
    hline(img, 24, 29, 28, wood[0])
    for y in (29, 30):
        put_row(img, 2, y, [wood[0], cedar[5], cedar[5], wood[6], wood[5], wood[0]])
        put_row(img, 24, y, [wood[0], wood[5], wood[5], wood[4], wood[4], wood[0]])

    hline(img, 8, 23, 29, wood[0])
    hline(img, 8, 16, 30, wood[6])
    hline(img, 17, 23, 30, wood[5])

    for y in range(31, 37):
        put_row(img, 2, y, [wood[0], cedar[5], wood[6], wood[5], wood[4], wood[2]])
        put_row(img, 24, y, [wood[5], wood[5], wood[4], wood[4], wood[3], wood[0]])
        hline(img, 8, 23, y, wood[0])
        put(img, 8, y, wood[1])
        put(img, 9, y, wood[1])
        put(img, 22, y, wood[3])
        put(img, 23, y, wood[4])

    # Top forged suspension head with 3/4 top arch plane and large round hole
    hline(img, 12, 19, 1, kuro[0])
    put_row(
        img,
        10,
        2,
        [kuro[0], kuro[6], kuro[7], steel[6], kuro[7], kuro[6], kuro[6], kuro[5], kuro[5], kuro[4], kuro[3], kuro[0]],
    )
    put_row(
        img,
        9,
        3,
        [kuro[0], kuro[5], kuro[7], kuro[7], kuro[6], kuro[6], kuro[5], kuro[5], kuro[4], kuro[4], kuro[3], kuro[2], kuro[1], kuro[0]],
    )
    put_row(
        img,
        9,
        4,
        [kuro[0], kuro[6], kuro[6], kuro[5], kuro[2], kuro[0], kuro[0], kuro[0], kuro[0], kuro[2], kuro[3], kuro[3], kuro[2], kuro[0]],
    )
    put_row(
        img,
        9,
        5,
        [kuro[0], kuro[6], kuro[5], kuro[3], kuro[0], TRANSPARENT, TRANSPARENT, TRANSPARENT, TRANSPARENT, kuro[0], kuro[2], kuro[3], kuro[2], kuro[0]],
    )
    for y in (6, 7, 8):
        put_row(
            img,
            9,
            y,
            [kuro[0], kuro[6], kuro[4], kuro[0], TRANSPARENT, TRANSPARENT, TRANSPARENT, TRANSPARENT, TRANSPARENT, TRANSPARENT, kuro[0], kuro[3], kuro[2], kuro[0]],
        )
    put_row(
        img,
        9,
        9,
        [kuro[0], kuro[5], kuro[4], kuro[3], kuro[0], TRANSPARENT, TRANSPARENT, TRANSPARENT, TRANSPARENT, kuro[0], kuro[3], kuro[2], kuro[1], kuro[0]],
    )
    put_row(
        img,
        10,
        10,
        [kuro[0], kuro[5], kuro[4], kuro[3], kuro[0], kuro[0], kuro[0], kuro[0], kuro[3], kuro[2], kuro[1], kuro[0]],
    )
    put_row(
        img,
        10,
        11,
        [kuro[0], kuro[4], kuro[5], kuro[5], kuro[6], kuro[5], kuro[4], kuro[3], kuro[2], kuro[2], kuro[1], kuro[0]],
    )
    put_row(
        img,
        11,
        12,
        [kuro[0], kuro[3], kuro[4], kuro[3], kuro[3], kuro[2], kuro[2], kuro[1], kuro[1], kuro[0]],
    )

    # Forged neck collar beneath the suspension head
    put_row(
        img,
        11,
        13,
        [kuro[0], kuro[6], kuro[7], steel[6], kuro[6], kuro[5], kuro[4], kuro[3], kuro[2], kuro[0]],
    )
    put_row(
        img,
        11,
        14,
        [kuro[0], kuro[4], kuro[5], kuro[5], kuro[4], kuro[3], kuro[2], kuro[2], kuro[1], kuro[0]],
    )

    # Thick tapered iron stem widening smoothly down into the great bulb
    put_row(img, 13, 15, [kuro[0], kuro[3], kuro[5], kuro[4], kuro[2], kuro[0]])
    for y in (16, 17):
        put_row(img, 13, y, [kuro[0], kuro[5], kuro[7], kuro[5], kuro[3], kuro[0]])
    for y in (18, 19, 20):
        put_row(img, 12, y, [kuro[0], kuro[4], kuro[6], kuro[7], kuro[5], kuro[3], kuro[2], kuro[0]])
    for y in (21, 22):
        put_row(
            img,
            11,
            y,
            [kuro[0], kuro[4], kuro[6], kuro[7], kuro[6], kuro[5], kuro[3], kuro[2], kuro[1], kuro[0]],
        )
    put_row(
        img,
        10,
        23,
        [kuro[0], kuro[4], kuro[6], kuro[7], kuro[6], kuro[5], kuro[4], kuro[3], kuro[2], kuro[1], kuro[1], kuro[0]],
    )
    put_row(
        img,
        9,
        24,
        [kuro[0], kuro[5], kuro[6], kuro[7], kuro[7], kuro[6], kuro[5], kuro[4], kuro[3], kuro[3], kuro[2], kuro[1], kuro[1], kuro[0]],
    )

    # Great bell clapper bulb resting bulb-down inside the cradle socket
    bulb_spans = {
        25: (7, 24),
        26: (7, 24),
        27: (6, 25),
        28: (6, 25),
        29: (5, 26),
        30: (5, 26),
        31: (5, 26),
        32: (6, 25),
        33: (7, 24),
        34: (8, 23),
        35: (9, 22),
        36: (11, 20),
    }
    lx, ly, lz = -0.52, -0.62, 0.59
    for y, (x1, x2) in bulb_spans.items():
        put(img, x1, y, kuro[0])
        put(img, x2, y, kuro[0])
        for x in range(x1 + 1, x2):
            nx = (x - 15.5) / 10.5
            ny = (y - 30.2) / 6.8
            nz2 = max(0.04, 1.0 - nx * nx - ny * ny)
            nz = math.sqrt(nz2)
            dot = max(0.0, nx * lx + ny * ly + nz * lz)

            if y == 29 and x < 21:
                dot = min(1.0, dot + 0.14)
            elif y == 31:
                dot = max(0.0, dot - 0.10)

            if dot > 0.87:
                c = steel[6]
            elif dot > 0.75:
                c = kuro[7]
            elif dot > 0.61:
                c = kuro[6]
            elif dot > 0.46:
                c = kuro[5]
            elif dot > 0.32:
                c = kuro[4]
            elif dot > 0.20:
                c = kuro[3]
            elif dot > 0.10:
                c = kuro[2]
            else:
                c = kuro[1]
            put(img, x, y, c)

    # Front half of the square oak cradle occluding the bottom tip of the bulb
    hline(img, 2, 7, 35, wood[0])
    hline(img, 24, 29, 35, wood[0])
    for y in (36, 37):
        put_row(img, 2, y, [wood[0], cedar[5], cedar[5], wood[6], wood[5], wood[0]])
        put_row(img, 24, y, [wood[0], wood[5], wood[5], wood[4], wood[3], wood[0]])

    hline(img, 8, 10, 35, wood[0])
    hline(img, 21, 23, 35, wood[0])
    hline(img, 11, 20, 36, wood[0])
    hline(img, 8, 10, 36, cedar[5])
    hline(img, 21, 23, 36, wood[5])
    hline(img, 8, 14, 37, cedar[5])
    hline(img, 15, 20, 37, wood[6])
    hline(img, 21, 23, 37, wood[5])
    hline(img, 2, 29, 38, wood[0])

    # Front vertical faces of corner feet and mortised center beam
    for y in range(39, 45):
        put_row(img, 2, y, [wood[0], wood[6], wood[5], wood[4], wood[4], wood[1]])
        put_row(img, 24, y, [wood[1], wood[4], wood[3], wood[3], wood[2], wood[0]])
    hline(img, 2, 7, 45, wood[0])
    hline(img, 24, 29, 45, wood[0])

    hline(img, 8, 15, 39, wood[5])
    hline(img, 16, 23, 39, wood[4])
    hline(img, 8, 14, 40, wood[4])
    hline(img, 15, 23, 40, wood[3])
    put(img, 11, 40, wood[5])
    put(img, 12, 40, wood[5])
    hline(img, 8, 17, 41, wood[3])
    hline(img, 18, 23, 41, wood[2])
    put(img, 16, 41, wood[4])
    hline(img, 8, 15, 42, wood[4])
    hline(img, 16, 23, 42, wood[2])
    hline(img, 8, 23, 43, wood[0])

    # Forged iron tie-straps on both front oak corner posts
    for y in (40, 41):
        put_row(img, 3, y, [steel[0], steel[5], steel[4], steel[1]])
        put_row(img, 25, y, [steel[1], steel[4], steel[3], steel[0]])
    put(img, 4, 40, steel[6])
    put(img, 26, 40, steel[5])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(sprite_id + ": expected RGBA mode")
    if img.size != expected_size:
        raise ValueError(sprite_id + ": unexpected image dimensions")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(sprite_id + ": non-binary alpha detected")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(sprite_id + ": pixel RGB outside locked palette")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-forge-iron-bottle-crate", (32, 32), make_bottle_crate()),
        ("fa-forge-firewood-fork-cart", (48, 32), make_handcart()),
        ("fa-forge-tall-bell-clapper", (32, 48), make_bell_clapper()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, sprite_id + ".png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()