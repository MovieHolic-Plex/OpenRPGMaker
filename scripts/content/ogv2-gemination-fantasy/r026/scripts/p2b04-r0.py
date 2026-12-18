import math
import os
from pathlib import Path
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
ALLOWED_RGBS = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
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
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, col)


def draw_berry(img, cx, cy, bright=False):
    ink = PAL["ink"]
    pink = PAL["pink"]
    rt = PAL["rooftile"]
    pav = PAL["pavement"]

    # 3x3 plump berry with 1px dark outline crevices
    for dy in range(-1, 3):
        for dx in range(-1, 3):
            if (dx in (-1, 2)) and (dy in (-1, 2)):
                continue
            if dx == -1 or dx == 2 or dy == -1 or dy == 2:
                px(img, cx + dx, cy + dy, ink[0])

    px(img, cx, cy, pink[3] if bright else pink[2])
    px(img, cx + 1, cy, pink[1] if bright else pav[2])
    px(img, cx, cy + 1, pink[1])
    px(img, cx + 1, cy + 1, rt[1] if bright else ink[1])


def build_berry_picking_sled():
    # 32x16: wooden berry scoop resting flat, full-width blunt comb teeth at mouth,
    # purple berries mounded beneath arched grip.
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    w = PAL["wood"]
    cd = PAL["cedar"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]
    st = PAL["steel"]
    yl = PAL["yellow"]
    ink = PAL["ink"]
    fol = PAL["foliage"]

    # Ground contact shadow (right side & beneath comb teeth)
    vline(img, 30, 6, 12, asp[0])
    px(img, 29, 13, pav[0])
    hline(img, 4, 27, 13, asp[0])

    # Perspective trapezoid wooden scoop body (back narrower x=4..27 at y=2..4, front wider x=2..29 at y=9..11)
    draw.polygon([(4, 2), (27, 2), (29, 10), (2, 10)], fill=w[1], outline=w[0])

    # Back wooden wall top plane (y=2..4)
    hline(img, 5, 26, 2, w[0])
    hline(img, 5, 14, 3, cd[5])
    hline(img, 15, 21, 3, w[6])
    hline(img, 22, 26, 3, w[5])
    hline(img, 5, 16, 4, w[3])
    hline(img, 17, 26, 4, w[2])

    # Recessed wooden floor texture inside tray (visible around mound edges)
    for y in range(5, 10):
        hline(img, 5, 26, y, w[1] if y % 2 == 1 else w[2])
    hline(img, 5, 8, 8, w[3])
    hline(img, 23, 26, 8, w[1])

    # Left wooden cheek / side wall (3/4 top rim + front thickness)
    px(img, 4, 3, w[0])
    px(img, 3, 4, w[0])
    px(img, 4, 4, cd[5])
    px(img, 3, 5, w[0])
    px(img, 4, 5, cd[5])
    px(img, 5, 5, w[5])
    for y in range(6, 10):
        px(img, 2, y, w[0])
        px(img, 3, y, cd[5] if y < 8 else w[6])
        px(img, 4, y, w[4] if y < 9 else w[3])
    px(img, 3, 9, yl[4])  # small brass corner pin

    # Right wooden cheek / side wall (top plane + shaded right exterior)
    px(img, 27, 3, w[0])
    px(img, 28, 4, w[0])
    px(img, 27, 4, w[4])
    px(img, 28, 5, w[0])
    px(img, 27, 5, w[4])
    px(img, 26, 5, w[3])
    for y in range(6, 10):
        px(img, 27, y, w[4] if y < 8 else w[3])
        px(img, 28, y, w[2])
        px(img, 29, y, w[0])
    px(img, 28, 9, yl[3])  # small brass corner pin

    # Tiny green berry leaves tucked at corners of berry mound
    px(img, 5, 7, fol[2])
    px(img, 6, 6, fol[4])
    px(img, 6, 7, fol[3])
    px(img, 25, 7, fol[2])
    px(img, 26, 8, fol[1])

    # Mound of purple berries heaped high beneath the arched grip (y=3..10, x=6..25)
    berry_back = [(11, 4), (14, 4), (17, 4), (20, 4), (8, 5), (22, 5)]
    berry_mid = [(7, 7), (10, 6), (13, 5), (16, 5), (19, 6), (23, 7)]
    berry_front = [(9, 8), (12, 7), (15, 7), (18, 7), (21, 8), (14, 8), (17, 8)]

    for bx, by in berry_back:
        draw_berry(img, bx, by, bright=False)
    for bx, by in berry_mid:
        draw_berry(img, bx, by, bright=True)
    for bx, by in berry_front:
        draw_berry(img, bx, by, bright=True)

    # Mouth wooden comb bar across front (y=10, x=2..29)
    px(img, 2, 10, w[0])
    hline(img, 3, 13, 10, w[5])
    hline(img, 14, 21, 10, w[4])
    hline(img, 22, 28, 10, w[3])
    px(img, 29, 10, w[0])
    # Slight berry contact shadow along mouth bar
    for sx in (9, 10, 14, 15, 17, 18, 21):
        px(img, sx, 10, w[2])

    # Full-width row of 9 blunt wooden comb teeth at the mouth (x=2..29, y=11..15)
    # Clear old shadow in slot region first so slots separate teeth cleanly
    rect(img, 2, 11, 29, 15, TRANSPARENT)
    vline(img, 2, 11, 13, w[0])
    vline(img, 29, 11, 13, w[0])

    tooth_xs = [3, 6, 9, 12, 15, 18, 21, 24, 27]
    for idx, tx in enumerate(tooth_xs):
        top_l = cd[5] if idx < 5 else w[5]
        top_r = w[5] if idx < 4 else (w[4] if idx < 7 else w[3])
        tip_l = w[4] if idx < 5 else w[3]
        tip_r = w[3] if idx < 5 else w[2]

        # Tooth top plane (y=11..12)
        px(img, tx, 11, top_l)
        px(img, tx + 1, 11, top_r)
        px(img, tx, 12, top_l if idx < 3 else w[5] if idx < 6 else w[4])
        px(img, tx + 1, 12, tip_r)
        # Blunt front face of tooth tip (y=13)
        px(img, tx, 13, tip_l)
        px(img, tx + 1, 13, w[2] if idx < 6 else w[1])
        # Blunt tip dark wood outline (y=14) & ground contact shadow (y=15)
        px(img, tx, 14, w[0])
        px(img, tx + 1, 14, w[0])
        px(img, tx, 15, asp[0])
        px(img, tx + 1, 15, asp[0])

    # Slots between the 9 teeth
    for gx in (5, 8, 11, 14, 17, 20, 23, 26):
        px(img, gx, 10, w[2])
        px(img, gx, 11, w[0])
        px(img, gx, 12, w[0])
        px(img, gx, 13, asp[0])

    # Cast shadow from arched grip onto top row of berries right beneath it
    for sx in range(11, 21):
        r, g, b, a = img.getpixel((sx, 4))
        if a == 255:
            px(img, sx, 4, ink[0] if sx % 3 == 0 else ink[1])

    # Arched wooden grip bridging across the scoop above the mounded berries (x=6..25, y=0..6)
    # Left anchor post + rivet
    px(img, 6, 6, w[0]); px(img, 7, 6, w[3]); px(img, 8, 6, w[0])
    px(img, 6, 5, w[0]); px(img, 7, 5, st[5]); px(img, 8, 5, w[3]); px(img, 9, 5, w[0])
    px(img, 7, 4, w[0]); px(img, 8, 4, cd[4]); px(img, 9, 4, w[4]); px(img, 10, 4, w[0])
    px(img, 7, 3, w[0]); px(img, 8, 3, cd[5]); px(img, 9, 3, cd[5]); px(img, 10, 3, w[4]); px(img, 11, 3, w[0])

    # Right anchor post + rivet
    px(img, 23, 6, w[0]); px(img, 24, 6, w[2]); px(img, 25, 6, w[0])
    px(img, 22, 5, w[0]); px(img, 23, 5, w[2]); px(img, 24, 5, st[4]); px(img, 25, 5, w[0])
    px(img, 21, 4, w[0]); px(img, 22, 4, w[2]); px(img, 23, 4, w[3]); px(img, 24, 4, w[0])
    px(img, 20, 3, w[0]); px(img, 21, 3, w[3]); px(img, 22, 3, w[4]); px(img, 23, 3, w[2]); px(img, 24, 3, w[0])

    # Top span of arched grip (y=0..3)
    hline(img, 12, 19, 0, w[0])
    px(img, 10, 1, w[0]); px(img, 11, 1, w[0])
    hline(img, 12, 15, 1, cd[6])
    hline(img, 16, 18, 1, cd[5])
    px(img, 19, 1, w[6])
    px(img, 20, 1, w[0]); px(img, 21, 1, w[0])

    px(img, 8, 2, w[0]); px(img, 9, 2, w[0])
    px(img, 10, 2, cd[6]); px(img, 11, 2, cd[5])
    hline(img, 12, 15, 2, w[5])
    hline(img, 16, 18, 2, w[4])
    px(img, 19, 2, w[3]); px(img, 20, 2, w[4]); px(img, 21, 2, w[3])
    px(img, 22, 2, w[0]); px(img, 23, 2, w[0])

    hline(img, 12, 19, 3, w[0])

    return img


def build_wading_breeches():
    # 32x48: Rust-brown chest waders standing open on a forked wooden frame,
    # high square bib, widely parted legs, two broad toes planted below.
    img = Image.new("RGBA", (32, 48), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    asp = PAL["asphalt"]
    pav = PAL["pavement"]
    soil = PAL["soil"]
    earth = PAL["earth"]
    cd = PAL["cedar"]
    crm = PAL["cream"]
    fw = PAL["floorwood"]
    br = PAL["brick"]
    rt = PAL["rooftile"]
    org = PAL["orange"]
    cha = PAL["cha"]
    dw = PAL["darkwood"]
    yl = PAL["yellow"]
    kr = PAL["kuro"]

    # 1. Ground contact shadows under wooden stand base and two broad boots
    hline(img, 10, 21, 43, asp[0])
    hline(img, 11, 20, 44, pav[0])
    draw.ellipse([1, 43, 12, 46], fill=asp[0])
    hline(img, 2, 11, 46, pav[0])
    draw.ellipse([19, 43, 30, 46], fill=asp[0])
    hline(img, 20, 29, 46, pav[0])

    # 2. Forked wooden frame (base sleeper, central pole visible between parted legs, Y-fork arms at top)
    # Wooden stand cross-base (y=40..42, x=10..21)
    hline(img, 11, 20, 40, soil[0])
    px(img, 10, 41, soil[0])
    hline(img, 11, 15, 41, cd[5])
    hline(img, 16, 20, 41, cd[4])
    px(img, 21, 41, soil[0])
    px(img, 10, 42, soil[0])
    hline(img, 11, 15, 42, earth[3])
    hline(img, 16, 20, 42, soil[2])
    px(img, 21, 42, soil[0])
    hline(img, 11, 20, 43, soil[0])

    # Central vertical wooden post visible between the widely parted legs (x=14..17, y=24..41)
    for y in range(24, 41):
        px(img, 14, y, soil[0])
        px(img, 15, y, cd[5] if y % 6 != 0 else earth[3])
        px(img, 16, y, earth[3] if y % 5 != 0 else soil[2])
        px(img, 17, y, soil[0])

    # Back rim & open hollow cavity of chest waders (3/4 top-down open mouth, y=7..13, x=8..23)
    draw.ellipse([8, 7, 23, 13], fill=cha[1], outline=fw[0])
    hline(img, 10, 16, 7, fw[0])
    hline(img, 10, 16, 8, br[5])
    hline(img, 17, 21, 8, rt[3])
    hline(img, 10, 21, 9, cha[2])
    hline(img, 9, 22, 10, cha[1])
    hline(img, 9, 22, 11, cha[0])

    # Upper Y-fork wooden arms rising UP out of the open wader mouth (propping waders open!)
    # Left fork branch: rises from (10..12, 11) up-left to (5..8, 1..3)
    for step in range(9):
        y = 10 - step
        x_l = 9 - (step * 4) // 8
        px(img, x_l, y, soil[0])
        px(img, x_l + 1, y, crm[4] if step > 5 else cd[5])
        px(img, x_l + 2, y, cd[4])
        px(img, x_l + 3, y, soil[2])
        px(img, x_l + 4, y, soil[0])
    # Left fork cut wood top end-grain (3/4 top plane at y=1..2)
    hline(img, 6, 8, 1, soil[0])
    px(img, 5, 2, soil[0]); px(img, 6, 2, crm[5]); px(img, 7, 2, crm[4]); px(img, 8, 2, cd[5]); px(img, 9, 2, soil[0])
    hline(img, 6, 8, 3, soil[2])

    # Right fork branch: rises from (19..21, 11) up-right to (23..26, 1..3)
    for step in range(9):
        y = 10 - step
        x_l = 18 + (step * 4) // 8
        px(img, x_l, y, soil[0])
        px(img, x_l + 1, y, cd[5])
        px(img, x_l + 2, y, earth[3])
        px(img, x_l + 3, y, soil[2])
        px(img, x_l + 4, y, soil[0])
    # Right fork cut wood top end-grain (3/4 top plane at y=1..2)
    hline(img, 23, 25, 1, soil[0])
    px(img, 22, 2, soil[0]); px(img, 23, 2, crm[4]); px(img, 24, 2, cd[5]); px(img, 25, 2, cd[4]); px(img, 26, 2, soil[0])
    hline(img, 23, 25, 3, soil[2])

    # Shoulder suspender straps looped over the forked wooden tips down to the front square bib
    # Left strap (x=6..10, y=3..10)
    px(img, 6, 3, dw[0]); px(img, 7, 3, dw[4]); px(img, 8, 3, dw[3]); px(img, 9, 3, dw[0])
    for y in range(4, 10):
        sx = 7 + (y - 4) // 3
        px(img, sx, y, dw[0])
        px(img, sx + 1, y, dw[4] if y < 7 else dw[3])
        px(img, sx + 2, y, dw[2])
        px(img, sx + 3, y, dw[0])

    # Right strap (x=21..25, y=3..10)
    px(img, 22, 3, dw[0]); px(img, 23, 3, dw[3]); px(img, 24, 3, dw[2]); px(img, 25, 3, dw[0])
    for y in range(4, 10):
        sx = 21 - (y - 4) // 3
        px(img, sx, y, dw[0])
        px(img, sx + 1, y, dw[3])
        px(img, sx + 2, y, dw[1])
        px(img, sx + 3, y, dw[0])

    # 3. High Square Bib & Upper Torso (x=8..23 at y=10..20, widening to x=7..24 at hips y=21..24)
    # Square bib top edge & hem
    hline(img, 8, 23, 10, fw[0])
    px(img, 8, 11, fw[0])
    hline(img, 9, 17, 11, br[6])
    hline(img, 18, 22, 11, br[5])
    px(img, 23, 11, fw[0])

    # Fill square bib torso (y=12..21)
    for y in range(12, 22):
        x0 = 8 if y < 20 else 7
        x1 = 23 if y < 20 else 24
        px(img, x0, y, fw[0])
        for x in range(x0 + 1, x1):
            if x < 12:
                col = br[5]
            elif x < 18:
                col = rt[3]
            elif x < 21:
                col = org[1]
            else:
                col = br[2]
            px(img, x, y, col)
        px(img, x1, y, fw[0])

    # Bib top stitch shadow line & brass suspender buckles
    hline(img, 9, 22, 12, org[1])
    rect(img, 9, 10, 10, 11, yl[4])
    px(img, 10, 11, yl[2])
    rect(img, 21, 10, 22, 11, yl[3])
    px(img, 22, 11, yl[1])

    # Chest hand-warmer / tackle pouch pocket on square bib (x=11..20, y=14..19)
    hline(img, 11, 20, 14, fw[1])
    hline(img, 11, 17, 15, br[6])
    hline(img, 18, 20, 15, br[5])
    hline(img, 11, 20, 16, fw[1])  # under-flap shadow
    px(img, 15, 15, yl[4])         # brass snap button
    for y in range(17, 19):
        px(img, 11, y, fw[1])
        hline(img, 12, 16, y, br[5])
        hline(img, 17, 19, y, rt[3])
        px(img, 20, y, fw[1])
    hline(img, 11, 20, 19, fw[1])

    # Reinforced waist seam & hip gusset (y=21..25)
    hline(img, 8, 16, 21, br[5])
    hline(img, 17, 23, 21, org[1])
    hline(img, 8, 23, 22, fw[1])
    for y in range(22, 26):
        px(img, 7, y, fw[0])
        hline(img, 8, 12, y, br[5] if y < 24 else rt[3])
        hline(img, 13, 18, y, rt[3] if y < 24 else org[1])
        hline(img, 19, 23, y, org[1] if y < 24 else br[2])
        px(img, 24, y, fw[0])
    # Crotch arch notch at y=25
    hline(img, 14, 17, 25, fw[0])

    # Diagonal hip/crotch tension folds
    px(img, 11, 23, br[6]); px(img, 12, 24, br[5])
    px(img, 20, 23, fw[1]); px(img, 19, 24, fw[1])

    # 4. Widely Parted Legs (y=26..38) exposing wooden frame pole at x=14..17
    for y in range(26, 39):
        t = (y - 26) / 12.0
        # Left leg bounds
        lx0 = int(round(6.5 - 3.0 * t))  # 6 -> 4
        lx1 = int(round(13.2 - 2.2 * t)) # 13 -> 11
        px(img, lx0, y, fw[0])
        for x in range(lx0 + 1, lx1):
            rel = (x - lx0) / max(1, (lx1 - lx0))
            if rel < 0.35:
                col = br[6] if (30 <= y <= 33 and x == lx0 + 1) else br[5]
            elif rel < 0.72:
                col = rt[3]
            else:
                col = org[1] if y < 34 else fw[1]
            px(img, x, y, col)
        px(img, lx1, y, fw[0])

        # Right leg bounds
        rx0 = int(round(18.0 + 2.0 * t)) # 18 -> 20
        rx1 = int(round(24.5 + 3.0 * t)) # 25 -> 27
        px(img, rx0, y, fw[0])
        for x in range(rx0 + 1, rx1):
            rel = (x - rx0) / max(1, (rx1 - rx0))
            if rel < 0.32:
                col = br[5] if (30 <= y <= 33) else rt[3]
            elif rel < 0.65:
                col = org[1]
            else:
                col = br[2] if y < 33 else fw[1]
            px(img, x, y, col)
        px(img, rx1, y, fw[0])

    # Reinforced double-knee patches & horizontal knee creases on both legs (y=29..34)
    hline(img, 6, 11, 29, br[6])
    hline(img, 5, 10, 34, fw[1])
    hline(img, 20, 25, 29, br[5])
    hline(img, 21, 26, 34, fw[1])

    # 5. Two Broad Toes Planted Below (3/4 top-down rounded broad wading boots, y=38..45)
    # Left broad boot (x=1..11, y=38..45, jutting forward-left)
    hline(img, 4, 10, 38, fw[1])  # boot ankle seam
    draw.polygon([(4, 39), (11, 39), (11, 44), (2, 44), (1, 42), (2, 40)], fill=rt[3], outline=fw[0])
    # Broad 3/4 top toe plane (lit from top-left)
    hline(img, 3, 9, 40, br[5])
    hline(img, 3, 6, 41, br[6])
    hline(img, 7, 10, 41, rt[3])
    hline(img, 2, 7, 42, br[5])
    hline(img, 8, 10, 42, org[1])
    # Vulcanized dark rubber toe bumper & thick lugged sole (y=43..45)
    hline(img, 2, 6, 43, kr[3])
    hline(img, 7, 10, 43, kr[2])
    hline(img, 2, 10, 44, kr[1])
    px(img, 1, 43, kr[0]); px(img, 11, 43, kr[0])
    px(img, 1, 44, kr[0]); px(img, 11, 44, kr[0])
    hline(img, 2, 10, 45, kr[0])
    # Sole tread notches
    px(img, 4, 44, kr[2]); px(img, 7, 44, kr[2])

    # Right broad boot (x=20..30, y=38..45, jutting forward-right)
    hline(img, 21, 27, 38, fw[1])  # boot ankle seam
    draw.polygon([(20, 39), (27, 39), (29, 40), (30, 42), (29, 44), (20, 44)], fill=org[1], outline=fw[0])
    # Broad 3/4 top toe plane
    hline(img, 21, 27, 40, rt[3])
    hline(img, 22, 25, 40, br[5])
    hline(img, 22, 25, 41, br[5])
    hline(img, 26, 28, 41, org[1])
    hline(img, 21, 25, 42, rt[3])
    hline(img, 26, 29, 42, br[2])
    # Vulcanized dark rubber toe bumper & thick lugged sole (y=43..45)
    hline(img, 21, 25, 43, kr[2])
    hline(img, 26, 29, 43, kr[1])
    hline(img, 21, 29, 44, kr[1])
    px(img, 20, 43, kr[0]); px(img, 30, 43, kr[0])
    px(img, 20, 44, kr[0]); px(img, 30, 44, kr[0])
    hline(img, 21, 29, 45, kr[0])
    px(img, 23, 44, kr[2]); px(img, 26, 44, kr[2])

    return img


def build_hearth_kettle():
    # 32x32: Soot-black kettle on three stub feet, high copper bail over domed lid,
    # stubby upturned spout breaking the left outline.
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    kr = PAL["kuro"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]
    org = PAL["orange"]

    # 1. Hearth floor contact shadow (opaque dark shades under belly & three stub feet)
    draw.ellipse([8, 27, 27, 30], fill=asp[0])
    px(img, 8, 28, pav[0]); px(img, 27, 28, pav[0])
    hline(img, 14, 21, 30, asp[0])

    # 2. Outer two stub feet (left-side & right-side tripod feet, y=25..28)
    # Left stub foot (x=8..11, y=25..28)
    rect(img, 8, 25, 11, 28, kr[0])
    px(img, 9, 26, kr[3]); px(img, 10, 26, kr[2])
    px(img, 9, 27, kr[2]); px(img, 10, 27, kr[1])

    # Right stub foot (x=24..27, y=25..28)
    rect(img, 24, 25, 27, 28, kr[0])
    px(img, 25, 26, kr[2]); px(img, 26, 26, kr[1])
    px(img, 25, 27, kr[1]); px(img, 26, 27, kr[0])

    # 3. Soot-black cast-iron kettle body (x=7..28, y=10..26, centered around cx=17.5)
    row_spans = {
        10: (11, 24),
        11: (9, 26),
        12: (8, 27),
        13: (8, 27),
        14: (7, 28),
        15: (7, 28),
        16: (7, 28),
        17: (7, 28),
        18: (7, 28),
        19: (7, 28),
        20: (7, 28),
        21: (7, 28),
        22: (8, 27),
        23: (8, 27),
        24: (9, 26),
        25: (11, 24),
        26: (13, 22),
    }

    for y, (x0, x1) in row_spans.items():
        px(img, x0, y, kr[0])
        px(img, x1, y, kr[0])
        for x in range(x0 + 1, x1):
            if y == 10 or y == 26:
                px(img, x, y, kr[0])
                continue
            # Spherical + 3/4 top-left illumination vector
            nx = (x - 17.5) / 10.5
            ny = (y - 18.0) / 8.5
            d_light = math.hypot(nx + 0.42, ny + 0.48)
            if d_light < 0.34:
                col = kr[4]
            elif d_light < 0.64:
                col = kr[3]
            elif d_light < 1.02:
                col = kr[2]
            elif d_light < 1.38:
                col = kr[1]
            else:
                col = kr[0]
            px(img, x, y, col)

    # Crisp specular highlight on upper-left cast-iron shoulder & subtle mold seam
    px(img, 10, 14, kr[5]); px(img, 11, 14, kr[5]); px(img, 10, 15, kr[5])
    hline(img, 9, 15, 19, kr[3])
    hline(img, 16, 22, 19, kr[2])
    hline(img, 23, 26, 19, kr[1])
    # Subtle hearth bounce reflection along lower belly rim above outline
    hline(img, 13, 19, 25, kr[2])

    # 4. Front-center stub foot (x=16..19, y=26..30, third tripod foot jutting down in front)
    rect(img, 16, 26, 19, 30, kr[0])
    px(img, 17, 26, kr[3]); px(img, 18, 26, kr[2])
    px(img, 17, 27, kr[3]); px(img, 18, 27, kr[1])
    px(img, 17, 28, kr[2]); px(img, 18, 28, kr[1])
    px(img, 17, 29, kr[2]); px(img, 18, 29, kr[1])

    # 5. Stubby upturned spout breaking the left outline (x=1..7, y=11..19)
    # Top lip & 3/4 upturned bore opening
    hline(img, 2, 4, 11, kr[0])
    px(img, 1, 12, kr[0]); px(img, 2, 12, kr[5]); px(img, 3, 12, kr[0]); px(img, 4, 12, kr[4]); px(img, 5, 12, kr[0])
    px(img, 1, 13, kr[0]); px(img, 2, 13, kr[4]); px(img, 3, 13, kr[3]); px(img, 4, 13, kr[3]); px(img, 5, 13, kr[0])
    px(img, 1, 14, kr[0]); px(img, 2, 14, kr[3]); px(img, 3, 14, kr[4]); px(img, 4, 14, kr[3]); px(img, 5, 14, kr[2]); px(img, 6, 14, kr[0])
    px(img, 2, 15, kr[0]); px(img, 3, 15, kr[3]); px(img, 4, 15, kr[3]); px(img, 5, 15, kr[2]); px(img, 6, 15, kr[2]); px(img, 7, 15, kr[2])
    px(img, 2, 16, kr[0]); px(img, 3, 16, kr[2]); px(img, 4, 16, kr[2]); px(img, 5, 16, kr[2]); px(img, 6, 16, kr[1]); px(img, 7, 16, kr[1])
    px(img, 3, 17, kr[0]); px(img, 4, 17, kr[1]); px(img, 5, 17, kr[1]); px(img, 6, 17, kr[1]); px(img, 7, 17, kr[0])
    px(img, 4, 18, kr[0]); px(img, 5, 18, kr[0]); px(img, 6, 18, kr[1]); px(img, 7, 18, kr[0])
    px(img, 6, 19, kr[0])

    # 6. Domed Lid nested into top plane of kettle (x=11..24, y=8..15) + central knob (y=7..9)
    # Dark recessed lid groove ring
    draw.ellipse([10, 9, 25, 15], fill=kr[2], outline=kr[0])
    # Plump domed lid surface rising slightly at y=8..14
    draw.ellipse([11, 8, 24, 14], fill=kr[2], outline=kr[0])
    for y in range(9, 14):
        for x in range(12, 24):
            r, g, b, a = img.getpixel((x, y))
            if (r, g, b, a) == kr[2]:
                d = math.hypot((x - 14.5) / 5.0, (y - 10.0) / 2.8)
                if d < 0.45:
                    px(img, x, y, kr[4])
                elif d < 1.05:
                    px(img, x, y, kr[3])
                elif x > 20 or y > 12:
                    px(img, x, y, kr[1])
    px(img, 13, 10, kr[5]); px(img, 14, 10, kr[5])  # lid dome sheen

    # Domed lid central finial knob (x=16..19, y=7..10)
    hline(img, 17, 18, 7, kr[0])
    px(img, 16, 8, kr[0]); px(img, 17, 8, kr[5]); px(img, 18, 8, kr[3]); px(img, 19, 8, kr[0])
    px(img, 16, 9, kr[0]); px(img, 17, 9, kr[2]); px(img, 18, 9, kr[1]); px(img, 19, 9, kr[0])
    hline(img, 17, 18, 10, kr[0])

    # 7. Bail mounting lugs on left & right kettle shoulders + High Copper Bail (y=1..12)
    # Left bail lug (x=7..9, y=11..13)
    rect(img, 7, 11, 9, 13, kr[0])
    px(img, 8, 12, org[4])  # copper rivet
    # Right bail lug (x=26..28, y=11..13)
    rect(img, 26, 11, 28, 13, kr[0])
    px(img, 27, 12, org[3])  # copper rivet

    # High copper bail arching cleanly over the domed lid (x=7..28, y=1..11)
    # Top rolled copper grip apex (y=1..4, x=12..23)
    hline(img, 14, 21, 1, org[0])

    px(img, 12, 2, org[0]); px(img, 13, 2, org[0])
    px(img, 14, 2, org[4]); px(img, 15, 2, org[5]); px(img, 16, 2, org[5])
    hline(img, 17, 19, 2, org[4])
    px(img, 20, 2, org[3]); px(img, 21, 2, org[3])
    px(img, 22, 2, org[0]); px(img, 23, 2, org[0])

    px(img, 10, 3, org[0]); px(img, 11, 3, org[0])
    px(img, 12, 3, org[4]); px(img, 13, 3, org[4])
    hline(img, 14, 18, 3, org[3])
    hline(img, 19, 21, 3, org[2])
    px(img, 22, 3, org[2]); px(img, 23, 3, org[1])
    px(img, 24, 3, org[0]); px(img, 25, 3, org[0])

    px(img, 9, 4, org[0]); px(img, 10, 4, org[4]); px(img, 11, 4, org[3])
    hline(img, 12, 23, 4, org[0])
    px(img, 24, 4, org[2]); px(img, 25, 4, org[1]); px(img, 26, 4, org[0])

    # Left rising copper bail strap (y=5..11)
    px(img, 8, 5, org[0]); px(img, 9, 5, org[4]); px(img, 10, 5, org[3]); px(img, 11, 5, org[0])
    px(img, 8, 6, org[0]); px(img, 9, 6, org[4]); px(img, 10, 6, org[0])
    for y in range(7, 11):
        px(img, 7, y, org[0])
        px(img, 8, y, org[4] if y < 9 else org[3])
        px(img, 9, y, org[0])

    # Right descending copper bail strap (y=5..11)
    px(img, 24, 5, org[0]); px(img, 25, 5, org[2]); px(img, 26, 5, org[1]); px(img, 27, 5, org[0])
    px(img, 25, 6, org[0]); px(img, 26, 6, org[2]); px(img, 27, 6, org[0])
    for y in range(7, 11):
        px(img, 26, y, org[0])
        px(img, 27, y, org[2] if y < 9 else org[1])
        px(img, 28, y, org[0])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-berry-picking-sled", (32, 16), build_berry_picking_sled()),
        ("fa-lodge-wading-breeches", (32, 48), build_wading_breeches()),
        ("fa-lodge-hearth-kettle", (32, 32), build_hearth_kettle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()