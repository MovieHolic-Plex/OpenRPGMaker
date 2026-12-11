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


def hex_to_rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


PALETTE = {
    name: [hex_to_rgb(h) + (255,) for h in shades]
    for name, shades in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    hex_to_rgb(h) for shades in PALETTE_HEX.values() for h in shades
}


def col(ramp, idx):
    return PALETTE[ramp][idx]


def put(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hline(img, x1, x2, y, c):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, c)


def vline(img, x, y1, y2, c):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, c)


def rect(img, x1, y1, x2, y2, c):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=c)


def draw_spoked_hub(img, cx, cy):
    w0 = col("wood", 0)
    w2 = col("wood", 2)
    w3 = col("wood", 3)
    w4 = col("wood", 4)
    w5 = col("wood", 5)
    c4 = col("cedar", 4)
    c5 = col("cedar", 5)
    c6 = col("cedar", 6)

    s0 = col("steel", 0)
    s1 = col("steel", 1)
    s2 = col("steel", 2)
    s3 = col("steel", 3)
    s4 = col("steel", 4)
    s5 = col("steel", 5)
    s6 = col("steel", 6)

    # Top vertical spoke (cy - 6 .. cy - 3)
    hline(img, cx - 1, cx + 1, cy - 7, w0)
    for dy in range(-6, -2):
        put(img, cx - 1, cy + dy, w0)
        put(img, cx, cy + dy, c5 if dy <= -5 else c4)
        put(img, cx + 1, cy + dy, w0)
    put(img, cx, cy - 6, c6)

    # Bottom vertical spoke (cy + 3 .. cy + 6)
    for dy in range(3, 7):
        put(img, cx - 1, cy + dy, w0)
        put(img, cx, cy + dy, w4 if dy <= 4 else w3)
        put(img, cx + 1, cy + dy, w0)
    hline(img, cx - 1, cx + 1, cy + 7, w0)

    # Upper-left diagonal spoke
    ul_core = [(cx - 2, cy - 3), (cx - 3, cy - 4), (cx - 4, cy - 5)]
    for sx, sy in ul_core:
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            put(img, sx + ox, sy + oy, w0)
    for i, (sx, sy) in enumerate(ul_core):
        put(img, sx, sy, c6 if i == 2 else c5)

    # Upper-right diagonal spoke
    ur_core = [(cx + 2, cy - 3), (cx + 3, cy - 4), (cx + 4, cy - 5)]
    for sx, sy in ur_core:
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            put(img, sx + ox, sy + oy, w0)
    for i, (sx, sy) in enumerate(ur_core):
        put(img, sx, sy, c4 if i == 2 else w5)

    # Lower-left diagonal spoke
    ll_core = [(cx - 2, cy + 3), (cx - 3, cy + 4), (cx - 4, cy + 5)]
    for sx, sy in ll_core:
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            put(img, sx + ox, sy + oy, w0)
    for i, (sx, sy) in enumerate(ll_core):
        put(img, sx, sy, w4 if i == 0 else w3)

    # Lower-right diagonal spoke
    lr_core = [(cx + 2, cy + 3), (cx + 3, cy + 4), (cx + 4, cy + 5)]
    for sx, sy in lr_core:
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            put(img, sx + ox, sy + oy, w0)
    for i, (sx, sy) in enumerate(lr_core):
        put(img, sx, sy, w3 if i == 0 else w2)

    # Central wooden hub barrel with two forged iron hub bands (cx - 3 .. cx + 3, cy - 2 .. cy + 2)
    hline(img, cx - 3, cx + 3, cy - 2, w0)
    hline(img, cx - 3, cx + 3, cy + 2, w0)
    vline(img, cx - 3, cy - 2, cy + 2, s0)
    vline(img, cx + 3, cy - 2, cy + 2, s0)

    # Oak hub core
    for x in range(cx - 2, cx + 3):
        put(img, x, cy - 1, c5)
        put(img, x, cy, w5)
        put(img, x, cy + 1, w3)
    put(img, cx - 1, cy - 1, c6)

    # Iron reinforcing hoops on the hub barrel
    for bx in (cx - 2, cx + 2):
        put(img, bx, cy - 2, s0)
        put(img, bx, cy - 1, s5)
        put(img, bx, cy, s3)
        put(img, bx, cy + 1, s1)
        put(img, bx, cy + 2, s0)

    # Projecting left axle spindle cap & nut
    vline(img, cx - 5, cy - 1, cy + 1, s0)
    put(img, cx - 4, cy - 2, s0)
    put(img, cx - 4, cy - 1, s6)
    put(img, cx - 4, cy, s4)
    put(img, cx - 4, cy + 1, s2)
    put(img, cx - 4, cy + 2, s0)


def draw_cradle_beam_back_and_mid(img, x0):
    w0 = col("wood", 0)
    w1 = col("wood", 1)
    w2 = col("wood", 2)
    w3 = col("wood", 3)
    w4 = col("wood", 4)
    w5 = col("wood", 5)
    w6 = col("wood", 6)
    c5 = col("cedar", 5)
    c6 = col("cedar", 6)

    # Back raised peak (y = 3..6) behind V-notch #1
    hline(img, x0 + 1, x0 + 5, 3, w0)
    for y in (4, 5):
        put(img, x0, y, w0)
        put(img, x0 + 1, y, c5 if y == 4 else w6)
        put(img, x0 + 2, y, c5 if y == 4 else w5)
        put(img, x0 + 3, y, w6 if y == 4 else w5)
        put(img, x0 + 4, y, w5 if y == 4 else w4)
        put(img, x0 + 5, y, w3)
        put(img, x0 + 6, y, w0)
    # Downward V-slope into V-notch #1 (y = 6..10)
    put(img, x0, 6, w0)
    hline(img, x0 + 1, x0 + 4, 6, w3)
    put(img, x0 + 5, 6, w2)
    put(img, x0 + 6, 6, w0)
    rect(img, x0 + 1, 7, x0 + 5, 10, w1)
    vline(img, x0, 7, 10, w0)
    vline(img, x0 + 6, 7, 10, w0)
    # Recessed V-notch #2 bed (y = 18..22)
    rect(img, x0 + 1, 18, x0 + 5, 22, w1)
    vline(img, x0, 18, 22, w0)
    vline(img, x0 + 6, 18, 22, w0)


def draw_cradle_beam_center_peak(img, x0):
    w0 = col("wood", 0)
    w1 = col("wood", 1)
    w2 = col("wood", 2)
    w3 = col("wood", 3)
    w4 = col("wood", 4)
    w5 = col("wood", 5)
    w6 = col("wood", 6)
    c5 = col("cedar", 5)
    c6 = col("cedar", 6)

    # Outer V-notch jaws rising around bottom of back axle at y = 10
    put(img, x0, 10, w0)
    put(img, x0 + 1, 10, c5)
    put(img, x0 + 5, 10, w4)
    put(img, x0 + 6, 10, w0)

    # Upward slope to center divider peak (y = 11)
    put(img, x0, 11, w0)
    put(img, x0 + 1, 11, c6)
    put(img, x0 + 2, 11, c5)
    put(img, x0 + 3, 11, w5)
    put(img, x0 + 4, 11, c5)
    put(img, x0 + 5, 11, w3)
    put(img, x0 + 6, 11, w0)

    # Top plane of center peak (y = 12..13)
    for y in (12, 13):
        put(img, x0, y, w0)
        put(img, x0 + 1, y, c5)
        put(img, x0 + 2, y, w6 if y == 12 else w5)
        put(img, x0 + 3, y, w5)
        put(img, x0 + 4, y, w5 if y == 12 else w4)
        put(img, x0 + 5, y, w3)
        put(img, x0 + 6, y, w0)

    # Downward V-shaped chute pitching into V-notch #2 (y = 14..17)
    put(img, x0, 14, w0)
    hline(img, x0 + 1, x0 + 4, 14, w4)
    put(img, x0 + 5, 14, w2)
    put(img, x0 + 6, 14, w0)

    put(img, x0, 15, w0)
    put(img, x0 + 1, 15, w4)
    hline(img, x0 + 2, x0 + 4, 15, w3)
    put(img, x0 + 5, 15, w2)
    put(img, x0 + 6, 15, w0)

    put(img, x0, 16, w0)
    put(img, x0 + 1, 16, w3)
    put(img, x0 + 2, 16, w2)
    put(img, x0 + 3, 16, w1)
    put(img, x0 + 4, 16, w2)
    put(img, x0 + 5, 16, w2)
    put(img, x0 + 6, 16, w0)

    put(img, x0, 17, w0)
    hline(img, x0 + 1, x0 + 5, 17, w1)
    put(img, x0 + 6, 17, w0)


def draw_cradle_beam_front_peak(img, x0):
    w0 = col("wood", 0)
    w1 = col("wood", 1)
    w2 = col("wood", 2)
    w3 = col("wood", 3)
    w4 = col("wood", 4)
    w5 = col("wood", 5)
    w6 = col("wood", 6)
    c5 = col("cedar", 5)
    c6 = col("cedar", 6)
    s1 = col("steel", 1)
    s4 = col("steel", 4)

    # Outer V-notch jaws cradling front axle at y = 21..22
    put(img, x0, 21, w0)
    put(img, x0 + 1, 21, c6)
    put(img, x0 + 5, 21, w4)
    put(img, x0 + 6, 21, w0)

    put(img, x0, 22, w0)
    put(img, x0 + 1, 22, c5)
    put(img, x0 + 2, 22, w6)
    put(img, x0 + 3, 22, w4)
    put(img, x0 + 4, 22, w5)
    put(img, x0 + 5, 22, w3)
    put(img, x0 + 6, 22, w0)

    # Top plane of front block peak (y = 23)
    put(img, x0, 23, w0)
    put(img, x0 + 1, 23, c5)
    put(img, x0 + 2, 23, c5)
    put(img, x0 + 3, 23, w6)
    put(img, x0 + 4, 23, w5)
    put(img, x0 + 5, 23, w3)
    put(img, x0 + 6, 23, w0)

    # Sturdy front oak face (y = 24..27) + dark outline at y = 28
    for y, main_c, right_c in [
        (24, w4, w2),
        (25, w3, w2),
        (26, w3, w1),
        (27, w2, w1),
    ]:
        put(img, x0, y, w0)
        hline(img, x0 + 1, x0 + 4, y, main_c)
        put(img, x0 + 5, y, right_c)
        put(img, x0 + 6, y, w0)

    # Wood grain & iron tie-bolt detail on front face
    put(img, x0 + 1, 24, w5)
    put(img, x0 + 2, 26, w2)
    put(img, x0 + 4, 25, w2)
    put(img, x0 + 3, 25, s4)
    put(img, x0 + 3, 26, s1)

    hline(img, x0, x0 + 6, 28, w0)


def draw_horizontal_axle(img, x_start, x_collar, cy):
    s0 = col("steel", 0)
    s1 = col("steel", 1)
    s2 = col("steel", 2)
    s3 = col("steel", 3)
    s4 = col("steel", 4)
    s5 = col("steel", 5)
    s6 = col("steel", 6)

    # Heavy forged horizontal iron axle bar (5px tall: cy - 2 .. cy + 2)
    hline(img, x_start, x_collar - 1, cy - 2, s0)
    hline(img, x_start, x_collar - 1, cy - 1, s5)
    hline(img, x_start, x_collar - 1, cy, s3)
    hline(img, x_start, x_collar - 1, cy + 1, s1)
    hline(img, x_start, x_collar - 1, cy + 2, s0)

    # Specular forged ridge highlights and subtle hammer texture
    for x in range(x_start + 2, x_collar - 2):
        if (x + cy) % 5 == 0:
            put(img, x, cy - 1, s6)
        elif (x + cy) % 7 == 0:
            put(img, x, cy, s4)
        if x in (18, 24, 31, 37):
            put(img, x, cy + 1, s2)

    # Shadow right adjacent to wheel hub
    put(img, x_start, cy - 1, s3)
    put(img, x_start, cy, s2)

    # Forged iron shoulder collar (x_collar .. x_collar + 1, cy - 3 .. cy + 3)
    for x in (x_collar, x_collar + 1):
        put(img, x, cy - 3, s0)
        put(img, x, cy - 2, s6 if x == x_collar else s5)
        put(img, x, cy - 1, s5 if x == x_collar else s4)
        put(img, x, cy, s3)
        put(img, x, cy + 1, s2)
        put(img, x, cy + 2, s1)
        put(img, x, cy + 3, s0)
    vline(img, x_collar - 1, cy - 2, cy + 2, s2)

    # Stepped silver spindle Step 1 (4px/5px machined bright silver: x_collar + 2 .. x_collar + 4)
    j1_start = x_collar + 2
    j1_end = x_collar + 4
    hline(img, j1_start, j1_end, cy - 2, s0)
    hline(img, j1_start, j1_end, cy - 1, s6)
    hline(img, j1_start, j1_end, cy, s5)
    hline(img, j1_start, j1_end, cy + 1, s3)
    hline(img, j1_start, j1_end, cy + 2, s0)

    # Stepped silver spindle Step 2 (narrower silver tip + vertical linchpin: x_collar + 5 .. x_collar + 7)
    j2_start = x_collar + 5
    j2_end = x_collar + 7
    hline(img, j2_start, j2_end, cy - 1, s0)
    hline(img, j2_start, j2_end, cy, s6)
    hline(img, j2_start, j2_end, cy + 1, s0)
    vline(img, j2_end, cy - 1, cy + 1, s0)
    put(img, j2_end - 1, cy, s5)

    # Vertical silver linchpin near tip
    pin_x = x_collar + 6
    put(img, pin_x, cy - 2, s0)
    put(img, pin_x, cy - 1, s6)
    put(img, pin_x, cy, s5)
    put(img, pin_x, cy + 1, s4)
    put(img, pin_x, cy + 2, s0)


def draw_twin_axle_cradle():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    dw0 = col("darkwood", 0)
    dw1 = col("darkwood", 1)
    dw2 = col("darkwood", 2)
    dw3 = col("darkwood", 3)
    a0 = col("asphalt", 0)
    w0 = col("wood", 0)
    w2 = col("wood", 2)
    w3 = col("wood", 3)
    w4 = col("wood", 4)
    w5 = col("wood", 5)
    c4 = col("cedar", 4)
    c5 = col("cedar", 5)

    # 1. Opaque ground contact shadow under cradle and wheel hubs
    hline(img, 18, 38, 29, dw0)
    hline(img, 19, 37, 30, a0)
    hline(img, 4, 8, 28, dw0)
    hline(img, 5, 7, 29, a0)
    hline(img, 10, 14, 16, a0)

    # 2. Connecting low cradle box frame between left beam (x=18..24) and right beam (x=31..37)
    # Back cross-stretcher
    hline(img, 25, 30, 5, w0)
    hline(img, 25, 30, 6, w5)
    put(img, 25, 6, c4)
    rect(img, 25, 7, 30, 10, w2)
    # Recessed lower wooden floor tray
    rect(img, 25, 11, 30, 23, dw2)
    hline(img, 25, 30, 12, dw3)
    hline(img, 25, 30, 13, w4)
    hline(img, 25, 30, 14, w2)
    hline(img, 25, 30, 15, dw1)
    # Front low oak cross-beam / stretcher
    hline(img, 25, 30, 23, w0)
    hline(img, 25, 30, 24, w5)
    put(img, 25, 24, c5)
    put(img, 26, 24, c4)
    hline(img, 25, 30, 25, w4)
    hline(img, 25, 30, 26, w3)
    hline(img, 25, 30, 27, w2)
    hline(img, 25, 30, 28, w0)

    # 3. Back peaks and V-notch beds of Left (x0=18) and Right (x0=31) cradle blocks
    draw_cradle_beam_back_and_mid(img, 18)
    draw_cradle_beam_back_and_mid(img, 31)

    # 4. Back horizontal iron cart axle (cy = 8) + spoked wheel hub on left end (cx = 12, cy = 8)
    draw_horizontal_axle(img, 16, 39, 8)
    draw_spoked_hub(img, 12, 8)

    # 5. Center V-divider peaks on Left and Right cradle blocks (y = 10..17)
    draw_cradle_beam_center_peak(img, 18)
    draw_cradle_beam_center_peak(img, 31)

    # 6. Front horizontal iron cart axle (cy = 20) + spoked wheel hub on left end (cx = 6, cy = 20)
    draw_horizontal_axle(img, 10, 38, 20)
    draw_spoked_hub(img, 6, 20)

    # 7. Front V-notch jaws & sturdy oak front blocks (y = 21..28)
    draw_cradle_beam_front_peak(img, 18)
    draw_cradle_beam_front_peak(img, 31)

    return img


def draw_hex_nut(img, cx, y_top):
    """
    Draws a 13x10 foreshortened 3/4 top-down hexagonal iron nut:
    - Top 6-sided flat ring spans dy = 0..6, dx = -6..+6
    - Round center through-hole spans dy = 2..4, dx = -2..+2
    - Three vertical front facets span dy = 4..9 (3px thickness below front 3 hex edges)
    - Pure steel/kuro shades only (zero red marks)
    """
    s0 = col("steel", 0)
    s1 = col("steel", 1)
    s2 = col("steel", 2)
    s3 = col("steel", 3)
    s4 = col("steel", 4)
    s5 = col("steel", 5)
    s6 = col("steel", 6)
    k0 = col("kuro", 0)

    # Top face horizontal bounds per dy (0..6): exact 6-sided polygon
    top_spans = {
        0: (-3, 3),
        1: (-4, 4),
        2: (-5, 5),
        3: (-6, 6),
        4: (-5, 5),
        5: (-4, 4),
        6: (-3, 3),
    }

    # 1. Extrude front 3 hexagonal facets downward by 3 pixels before top face
    for dx in range(-6, 7):
        # Front edge of top face at this dx
        dy_front = 6 - max(0, abs(dx) - 3)
        y_start = y_top + dy_front + 1
        y_end = y_top + dy_front + 3
        for y in range(y_start, y_end + 1):
            if dx == -6 or dx == 6 or y == y_end:
                put(img, cx + dx, y, s0)
            elif dx < -3:
                # Left-front angled facet (lit from top-left)
                put(img, cx + dx, y, s4 if y == y_start else s3)
            elif dx == -3:
                # Left vertical facet ridge highlight
                put(img, cx + dx, y, s4 if y == y_start else s3)
            elif dx < 3:
                # Center-front flat facet
                if dx <= 0 and y == y_start:
                    put(img, cx + dx, y, s3)
                else:
                    put(img, cx + dx, y, s2)
            elif dx == 3:
                # Right vertical facet ridge crease
                put(img, cx + dx, y, s1)
            else:
                # Right-front angled facet (shaded away from top-left light)
                put(img, cx + dx, y, s1 if dx == 5 or y > y_start else s2)

    # 2. Fill flat 6-sided top ring
    for dy, (x_min, x_max) in top_spans.items():
        y = y_top + dy
        for dx in range(x_min, x_max + 1):
            x = cx + dx
            if dy == 0 or dx == x_min or dx == x_max:
                if dy >= 4 and x_min < dx < x_max:
                    pass
                elif dy == 0 or (dy <= 3 and (dx == x_min or dx == x_max)):
                    put(img, x, y, s0)
                    continue
            # Front top bevel edge between top plane and front facets
            dy_front = 6 - max(0, abs(dx) - 3)
            if dy == dy_front:
                if dx <= -1:
                    put(img, x, y, s6 if dx >= -3 else s5)
                elif dx <= 2:
                    put(img, x, y, s5)
                else:
                    put(img, x, y, s4)
            else:
                # Flat top surface with top-left directional lighting
                if dx + dy <= -1:
                    put(img, x, y, s5)
                elif dx + dy >= 5:
                    put(img, x, y, s3)
                else:
                    put(img, x, y, s4)

    # Specular glint on top-left hex bevel
    put(img, cx - 2, y_top + 1, s6)
    put(img, cx - 3, y_top + 1, s6)
    put(img, cx - 4, y_top + 2, s6)

    # 3. Round through-hole in the middle of the top plane (centered at dy = 3)
    # Soft corner bevels so the 5x3 bore reads unmistakably round
    put(img, cx - 2, y_top + 2, s2)
    put(img, cx + 2, y_top + 2, s3)
    put(img, cx - 2, y_top + 4, s3)
    put(img, cx + 2, y_top + 4, s5)
    hline(img, cx - 1, cx + 1, y_top + 5, s5)
    put(img, cx, y_top + 5, s6)

    # Inner bore walls & deep center through-hole void
    put(img, cx - 1, y_top + 2, s0)
    put(img, cx, y_top + 2, s1)
    put(img, cx + 1, y_top + 2, s2)

    put(img, cx - 2, y_top + 3, s0)
    put(img, cx - 1, y_top + 3, k0)
    put(img, cx, y_top + 3, k0)
    put(img, cx + 1, y_top + 3, s1)
    put(img, cx + 2, y_top + 3, s2)

    put(img, cx - 1, y_top + 4, k0)
    put(img, cx, y_top + 4, s0)
    put(img, cx + 1, y_top + 4, s1)


def apply_overlap_shadow(img, cx, y_top):
    """Casts a 1px contact shadow from the stacked top nut onto the base nuts below."""
    s0 = col("steel", 0)
    s1 = col("steel", 1)
    for dx in range(-6, 7):
        dy_front = 6 - max(0, abs(dx) - 3)
        y_bot = y_top + dy_front + 3
        for sx, sy, sh in [
            (cx + dx, y_bot + 1, s0),
            (cx + dx + 1, y_bot + 1, s1),
        ]:
            if 0 <= sx < img.width and 0 <= sy < img.height:
                if img.getpixel((sx, sy))[3] == 255:
                    put(img, sx, sy, sh)


def draw_giant_hex_nuts():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    a0 = col("asphalt", 0)
    k0 = col("kuro", 0)

    # Opaque ground contact shadow beneath the pile of three giant hex nuts
    hline(img, 3, 11, 15, k0)
    hline(img, 20, 28, 14, k0)
    hline(img, 12, 19, 13, a0)
    hline(img, 13, 18, 12, k0)

    # Base Nut 1 (front-left, lying flat) & Base Nut 2 (mid-right, lying flat)
    draw_hex_nut(img, 24, 4)
    draw_hex_nut(img, 7, 5)

    # Cast shadow from Top Nut 3 onto the two lower nuts
    apply_overlap_shadow(img, 15, 0)

    # Top Nut 3 (stacked atop the pile, bridging the two lower hexagonal nuts)
    draw_hex_nut(img, 15, 0)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-forge-twin-axle-cradle", (48, 32), draw_twin_axle_cradle()),
        ("fa-forge-giant-hex-nuts", (32, 16), draw_giant_hex_nuts()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()