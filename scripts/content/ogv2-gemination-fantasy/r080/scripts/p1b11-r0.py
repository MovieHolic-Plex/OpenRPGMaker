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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hline(px, w, h, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, col)


def vline(px, w, h, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(px, w, h, x, y, col)


def rect(px, w, h, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        hline(px, w, h, x0, x1, y, col)


def draw_wishing_well_inkpot():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # Ramps: violet glass & ink, brass, wood, shadow
    v_out = PAL["ink"][0]       # #1a1226
    v_ink1 = PAL["ink"][1]      # #2b203f
    v_ink2 = PAL["ink"][2]      # #3d2f52
    v_plum = PAL["rooftile"][1] # #562945
    v_dark = PAL["concrete"][0] # #3a3452
    v_mid = PAL["concrete"][1]  # #544c68
    v_lit = PAL["white"][0]     # #6e6a84
    v_hi = PAL["white"][1]      # #9490a4
    v_rim = PAL["white"][3]     # #d0ccd4
    v_spec = PAL["white"][5]    # #f2eeea

    b_out, b_sh, b_dk, b_mid, b_hi, b_sp = PAL["yellow"]
    w_out = PAL["wood"][0]
    w_sh = PAL["wood"][3]
    w_mid = PAL["wood"][5]
    w_hi = PAL["wood"][6]

    sh_in = PAL["pavement"][0]
    sh_out = PAL["pavement"][1]

    # 1. Contact shadow under squat square glass inkwell
    hline(px, w, h, 3, 23, 28, sh_out)
    hline(px, w, h, 3, 23, 29, sh_out)
    hline(px, w, h, 4, 22, 29, sh_in)
    hline(px, w, h, 5, 21, 30, sh_out)

    # 2. Squat square violet glass body (x=3..22, y=10..28)
    # Top plane / shoulder (y=10..16, 7px tall clearly visible top plane)
    hline(px, w, h, 5, 20, 10, v_out)
    for y in range(11, 16):
        lx = 4 if y == 11 else 3
        rx = 21 if y == 11 else 22
        put(px, w, h, lx, y, v_out)
        put(px, w, h, rx, y, v_out)
        for x in range(lx + 1, rx):
            if x <= 10:
                col = v_hi
            elif x <= 16:
                col = v_lit
            elif x <= 19:
                col = v_mid
            else:
                col = v_dark
            put(px, w, h, x, y, col)

    # Top-left glass shoulder rim catchlight
    hline(px, w, h, 5, 10, 11, v_rim)
    vline(px, w, h, 4, 12, 15, v_rim)

    # Front shoulder bevel ridge at y=16 separating top plane from front face
    put(px, w, h, 3, 16, v_out)
    put(px, w, h, 22, 16, v_out)
    hline(px, w, h, 4, 10, 16, v_rim)
    hline(px, w, h, 5, 6, 16, v_spec)
    hline(px, w, h, 11, 16, 16, v_hi)
    hline(px, w, h, 17, 19, 16, v_lit)
    hline(px, w, h, 20, 21, 16, v_mid)

    # Front vertical glass face (y=17..28, x=3..22)
    for y in range(17, 27):
        put(px, w, h, 3, y, v_out)
        put(px, w, h, 22, y, v_out)
        # Left thick glass wall (x=4..5)
        put(px, w, h, 4, y, v_rim if 18 <= y <= 23 else v_hi)
        put(px, w, h, 5, y, v_lit)
        # Right thick glass wall (x=20..21)
        put(px, w, h, 20, y, v_dark)
        put(px, w, h, 21, y, v_ink2)

    # Thick glass bottom refraction (y=26..27) and chamfered base outline (y=27..28)
    hline(px, w, h, 5, 11, 26, v_lit)
    hline(px, w, h, 12, 16, 26, v_mid)
    hline(px, w, h, 17, 20, 26, v_dark)

    put(px, w, h, 3, 27, v_out)
    put(px, w, h, 4, 27, v_out)
    hline(px, w, h, 5, 11, 27, v_mid)
    hline(px, w, h, 12, 20, 27, v_ink2)
    put(px, w, h, 21, 27, v_out)
    put(px, w, h, 22, 27, v_out)
    hline(px, w, h, 4, 21, 28, v_out)

    # Interior ink chamber visible through square front glass (x=6..19, y=17..25)
    for y in (17, 18):
        hline(px, w, h, 6, 11, y, v_mid)
        hline(px, w, h, 12, 16, y, v_dark)
        hline(px, w, h, 17, 19, y, v_ink2)
    # Gentle sloshing violet ink meniscus inside bottle
    hline(px, w, h, 8, 12, 18, v_plum)
    hline(px, w, h, 13, 14, 18, v_ink2)
    hline(px, w, h, 6, 11, 19, v_plum)
    hline(px, w, h, 12, 16, 19, v_ink2)
    hline(px, w, h, 17, 19, 19, v_ink1)

    for y in range(20, 26):
        for x in range(6, 20):
            if x <= 8 and y <= 22:
                col = v_plum
            elif x <= 9:
                col = v_ink2
            elif x <= 15:
                col = v_ink1
            else:
                col = v_out
            put(px, w, h, x, y, col)

    # Diagonal glass reflection glint across front ink window
    for rx, ry, rcol in [
        (7, 19, v_rim), (7, 20, v_hi), (8, 20, v_rim),
        (8, 21, v_hi), (9, 21, v_hi), (9, 22, v_lit),
        (7, 24, v_hi),
    ]:
        put(px, w, h, rx, ry, rcol)

    # 3. Open circular/octagonal inkwell neck & collar (x=6..19, y=6..13)
    hline(px, w, h, 8, 17, 13, v_out)
    hline(px, w, h, 18, 19, 13, v_dark)  # small collar shadow on shoulder

    put(px, w, h, 7, 12, v_out)
    hline(px, w, h, 8, 10, 12, v_hi)
    hline(px, w, h, 11, 14, 12, v_lit)
    hline(px, w, h, 15, 17, 12, v_dark)
    put(px, w, h, 18, 12, v_out)
    put(px, w, h, 19, 12, v_dark)

    put(px, w, h, 6, 11, v_out)
    hline(px, w, h, 7, 10, 11, v_hi)
    hline(px, w, h, 11, 15, 11, v_mid)
    hline(px, w, h, 16, 18, 11, v_ink2)
    put(px, w, h, 19, 11, v_out)

    # Open top glass lip & dark violet ink pool inside mouth
    hline(px, w, h, 8, 17, 6, v_out)
    put(px, w, h, 7, 7, v_out)
    put(px, w, h, 8, 7, v_hi)
    hline(px, w, h, 9, 16, 7, v_out)
    put(px, w, h, 17, 7, v_lit)
    put(px, w, h, 18, 7, v_out)

    for y in (8, 9):
        put(px, w, h, 6, y, v_out)
        put(px, w, h, 7, y, v_rim)
        hline(px, w, h, 8, 17, y, v_ink1)
        put(px, w, h, 18, y, v_mid)
        put(px, w, h, 19, y, v_out)
    # Ink shimmer & ripples flanking the dipped bucket
    put(px, w, h, 9, 8, v_plum)
    put(px, w, h, 16, 8, v_plum)
    put(px, w, h, 8, 9, v_lit)
    put(px, w, h, 17, 9, v_lit)

    # Front glass rim of open mouth (y=10)
    put(px, w, h, 7, 10, v_out)
    hline(px, w, h, 8, 12, 10, v_rim)
    hline(px, w, h, 13, 17, 10, v_hi)
    put(px, w, h, 18, 10, v_out)

    # 4. Tiny brass bucket half dipped in the open inkwell top (x=10..15, y=2..9)
    # Bucket top rim & open mouth holding scooped violet ink
    put(px, w, h, 11, 5, b_out)
    put(px, w, h, 12, 5, b_hi)
    put(px, w, h, 13, 5, b_mid)
    put(px, w, h, 14, 5, b_out)

    put(px, w, h, 10, 6, b_out)
    put(px, w, h, 11, 6, b_sp)
    put(px, w, h, 12, 6, v_plum)
    put(px, w, h, 13, 6, v_ink1)
    put(px, w, h, 14, 6, b_dk)
    put(px, w, h, 15, 6, b_out)

    # Bucket front rim & upper half of brass body above ink line
    put(px, w, h, 10, 7, b_out)
    put(px, w, h, 11, 7, b_sp)
    put(px, w, h, 12, 7, b_hi)
    put(px, w, h, 13, 7, b_mid)
    put(px, w, h, 14, 7, b_dk)
    put(px, w, h, 15, 7, b_out)

    put(px, w, h, 10, 8, b_out)
    put(px, w, h, 11, 8, b_hi)
    put(px, w, h, 12, 8, b_sp)
    put(px, w, h, 13, 8, b_mid)
    put(px, w, h, 14, 8, b_sh)
    put(px, w, h, 15, 8, b_out)

    # Submerged transition line at y=9 where violet ink laps onto the brass bucket
    put(px, w, h, 10, 9, v_ink1)
    put(px, w, h, 11, 9, b_dk)
    put(px, w, h, 12, 9, v_plum)
    put(px, w, h, 13, 9, b_dk)
    put(px, w, h, 14, 9, b_sh)
    put(px, w, h, 15, 9, v_out)

    # Arched brass bail over tiny bucket
    for bx, by, bcol in [
        (11, 4, b_hi), (11, 3, b_out), (12, 2, b_out), (13, 2, b_out),
        (12, 3, b_sp), (13, 3, b_hi), (14, 3, b_mid), (14, 4, b_sh), (15, 4, b_out),
    ]:
        put(px, w, h, bx, by, bcol)

    # Small side guide roller on right lip & taut winch cord down to side axle
    c_out, _, c_mid, _, c_hi, _, _ = PAL["cream"]
    for cx, cy, ccol in [
        (15, 3, c_hi), (16, 4, c_hi), (17, 5, c_mid), (18, 6, c_mid),
        (16, 5, c_out), (17, 6, c_out),
    ]:
        put(px, w, h, cx, cy, ccol)

    # Compact brass roller & side strap connecting rim to crank hub
    rect(px, w, h, 18, 6, 20, 8, b_out)
    put(px, w, h, 19, 7, b_hi)
    put(px, w, h, 20, 7, b_mid)
    vline(px, w, h, 20, 9, 12, c_mid)
    vline(px, w, h, 21, 9, 13, b_out)

    # 5. Stout winding handle sticking out beside the square glass body (x=22..30, y=13..23)
    # Brass side axle boss attached to right glass wall
    vline(px, w, h, 22, 13, 17, b_out)
    hline(px, w, h, 23, 25, 13, b_out)
    put(px, w, h, 23, 14, b_hi)
    put(px, w, h, 24, 14, b_sp)
    put(px, w, h, 23, 15, b_mid)
    put(px, w, h, 24, 15, b_hi)
    put(px, w, h, 23, 16, b_sh)
    put(px, w, h, 24, 16, b_dk)
    put(px, w, h, 23, 17, b_out)

    # Stout vertical brass crank arm (x=24..27, y=14..22)
    vline(px, w, h, 24, 17, 22, b_out)
    vline(px, w, h, 25, 14, 17, b_hi)
    vline(px, w, h, 25, 18, 21, b_mid)
    put(px, w, h, 26, 14, b_out)
    vline(px, w, h, 26, 15, 19, b_dk)
    vline(px, w, h, 27, 15, 18, b_out)

    # Chunky turned wooden handle grip sticking out horizontally (x=25..30, y=19..23)
    hline(px, w, h, 26, 29, 19, w_out)
    put(px, w, h, 25, 20, b_out)
    hline(px, w, h, 26, 29, 20, w_hi)
    put(px, w, h, 30, 20, w_out)

    put(px, w, h, 25, 21, b_mid)
    hline(px, w, h, 26, 28, 21, w_mid)
    put(px, w, h, 29, 21, b_hi)  # brass end rivet
    put(px, w, h, 30, 21, b_out)

    put(px, w, h, 25, 22, b_out)
    hline(px, w, h, 26, 29, 22, w_sh)
    put(px, w, h, 30, 22, w_out)
    hline(px, w, h, 26, 29, 23, w_out)

    return img


def draw_folding_fan_bed():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # Ramps: indigo (navy), gold (yellow), cream, contact shadow
    n_out, n_dk, n_sh, n_mid, n_lit, n_hi = PAL["navy"]
    g_out, g_sh, g_dk, g_mid, g_hi, g_sp = PAL["yellow"]
    c_out, c_sh, c_dk, c_mid, c_lit, c_hi, c_sp = PAL["cream"]
    sh_in = PAL["pavement"][0]
    sh_out = PAL["pavement"][1]

    # 1. Contact shadow under low gold bed & fan-handle footboard
    hline(px, w, h, 7, 41, 28, sh_out)
    hline(px, w, h, 7, 41, 29, sh_out)
    hline(px, w, h, 8, 40, 29, sh_in)
    hline(px, w, h, 10, 38, 30, sh_out)

    # 2. Broad indigo folding fan opening behind the bed with 3 scallops above the pillow
    top_map = {}
    left_half = {
        3: 10, 4: 8, 5: 6, 6: 5, 7: 5,
        8: 4, 9: 4, 10: 4, 11: 4,       # Left scallop peak (y=4)
        12: 5, 13: 5, 14: 6, 15: 7,
        16: 8,                          # Left cleft valley (y=8)
        17: 6, 18: 4, 19: 3, 20: 3,
        21: 2, 22: 2, 23: 2,            # Center scallop peak (y=2)
    }
    for x, yt in left_half.items():
        top_map[x] = yt
        top_map[47 - x] = yt

    def fan_ybot(x):
        if x < 12:
            return 10 + int((x - 3) * 8 / 9)
        if x > 35:
            return fan_ybot(47 - x)
        return 18

    # Fill indigo pleated fan leaf with radial accordion shading from virtual pivot (23.5, 24.0)
    for x in range(3, 45):
        yt = top_map[x]
        yb = fan_ybot(x)
        for y in range(yt, yb + 1):
            # Project ray from (23.5, 24.0) through (x, y) to reference height y=6.0
            dy = max(1.0, 24.0 - y)
            u = 23.5 + (x - 23.5) * 18.0 / dy

            if y == yt:
                col = n_out
            elif y == yt + 1:
                col = g_hi if x < 27 else g_mid  # 1px gold trim accenting the 3 scallops
            else:
                # Radial pleat shading across each of the 3 scalloped lobes
                if abs(u - 16.0) < 0.55 or abs(u - 31.0) < 0.55:
                    col = g_mid if y >= 12 else n_dk
                elif y >= 13 and (abs(u - 9.8) < 0.45 or abs(u - 23.5) < 0.45 or abs(u - 37.2) < 0.45):
                    col = g_dk
                elif u < 9.8:
                    col = n_hi if y <= yt + 3 else n_lit
                elif u < 16.0:
                    col = n_mid if y <= yt + 4 else n_sh
                elif u < 23.5:
                    col = n_hi if y <= yt + 3 else n_lit
                elif u < 31.0:
                    col = n_mid if y <= yt + 4 else n_sh
                elif u < 37.2:
                    col = n_lit if y <= yt + 3 else n_mid
                else:
                    col = n_sh if y <= yt + 4 else n_dk
            put(px, w, h, x, y, col)

    # Crisp indigo outline along vertical steps of the 3 scallops
    for x in range(3, 45):
        yt = top_map[x]
        if x > 3 and top_map[x - 1] > yt:
            vline(px, w, h, x, yt, top_map[x - 1] - 1, n_out)
        if x < 44 and top_map[x + 1] > yt:
            vline(px, w, h, x, yt, top_map[x + 1] - 1, n_out)

    # Gold outer end-ribs on left & right edges of the open folding fan
    for x in range(2, 12):
        yb = 11 + int((x - 2) * 7 / 9)
        put(px, w, h, x, yb, g_out)
        put(px, w, h, x, yb - 1, g_hi if x < 8 else g_mid)
        if x == 2:
            put(px, w, h, 2, 10, g_out)
    for x in range(36, 46):
        yb = 11 + int((45 - x) * 7 / 9)
        put(px, w, h, x, yb, g_out)
        put(px, w, h, x, yb - 1, g_mid if x < 41 else g_dk)
        if x == 45:
            put(px, w, h, 45, 10, g_out)

    # Subtle gold star flecks on the indigo silk lobes
    for sx, sy in [(9, 7), (22, 6), (25, 8), (37, 7)]:
        put(px, w, h, sx, sy, g_hi)

    # 3. Low gold bed frame, plush pillow & 3/4 top-down mattress plane
    # Gold back corner finials & low headboard rail behind pillow
    hline(px, w, h, 11, 36, 12, g_out)
    hline(px, w, h, 11, 36, 13, g_hi)
    for fx, is_left in [(10, True), (35, False)]:
        rect(px, w, h, fx, 11, fx + 2, 13, g_out)
        put(px, w, h, fx + 1, 12, g_sp if is_left else g_hi)

    # Mattress & quilted bedcover top plane (x=12..35, y=15..23)
    for y in range(15, 24):
        for x in range(12, 36):
            if y <= 16:
                col = c_hi if x < 25 else c_lit
            elif y == 17:
                col = c_mid  # turned-down top sheet fold shadow
            elif y in (20, 21):
                # Indigo & gold brocade runner across foot of mattress
                col = n_mid if x < 24 else n_sh
            else:
                col = c_lit if x < 24 else c_mid
                if (x + y) % 5 == 0:
                    col = g_hi if x < 24 else g_mid
            put(px, w, h, x, y, col)
    hline(px, w, h, 12, 35, 19, g_hi)

    # Plush pillow centered below the three scallops (x=15..32, y=11..16)
    hline(px, w, h, 16, 31, 11, c_out)
    hline(px, w, h, 16, 31, 16, c_out)
    vline(px, w, h, 15, 12, 15, c_out)
    vline(px, w, h, 32, 12, 15, c_out)
    for y in range(12, 16):
        for x in range(16, 32):
            if y == 12:
                col = c_sp if x < 26 else c_hi
            elif y == 13:
                col = c_hi if x < 27 else c_lit
            elif y == 14:
                col = c_lit if x < 25 else c_mid
            else:
                col = c_mid if x < 23 else c_dk
            put(px, w, h, x, y, col)
    # Small gold corner piping on pillow
    put(px, w, h, 16, 13, g_mid)
    put(px, w, h, 31, 13, g_dk)

    # Low gold side rails (x=9..12 on left, x=35..38 on right, y=13..25)
    for y in range(13, 26):
        # Left gold rail
        put(px, w, h, 9, y, g_out)
        put(px, w, h, 10, y, g_sp if y < 19 else g_hi)
        put(px, w, h, 11, y, g_hi if y < 21 else g_mid)
        put(px, w, h, 12, y, g_out if y >= 15 else g_sh)
        # Right gold rail
        put(px, w, h, 35, y, g_out if y >= 15 else g_sh)
        put(px, w, h, 36, y, g_hi if y < 18 else g_mid)
        put(px, w, h, 37, y, g_dk if y < 21 else g_sh)
        put(px, w, h, 38, y, g_out)
    hline(px, w, h, 9, 12, 13, g_out)
    hline(px, w, h, 35, 38, 13, g_out)

    # Squat low gold corner feet & recessed gold platform under-rail (y=26..28)
    rect(px, w, h, 9, 26, 13, 28, g_out)
    put(px, w, h, 10, 26, g_hi)
    put(px, w, h, 10, 27, g_mid)
    put(px, w, h, 11, 26, g_mid)
    put(px, w, h, 11, 27, g_dk)
    put(px, w, h, 12, 27, g_sh)

    rect(px, w, h, 34, 26, 38, 28, g_out)
    put(px, w, h, 35, 26, g_mid)
    put(px, w, h, 35, 27, g_dk)
    put(px, w, h, 36, 26, g_dk)
    put(px, w, h, 36, 27, g_sh)
    put(px, w, h, 37, 27, g_sh)

    hline(px, w, h, 14, 33, 27, g_out)

    # 4. One thick fan handle forming the footboard across the front (x=6..44, y=21..28)
    # Left tapered rounded fan-stick blade tip (x=6..8, y=23..26)
    vline(px, w, h, 6, 24, 25, g_out)
    hline(px, w, h, 7, 8, 23, g_out)
    hline(px, w, h, 7, 8, 24, g_sp)
    hline(px, w, h, 7, 8, 25, g_mid)
    hline(px, w, h, 7, 8, 26, g_out)

    # Main thick carved fan-handle beam spanning footboard (x=9..35)
    for x in range(9, 36):
        yb = 26 if x < 28 else 27
        put(px, w, h, x, 22, g_out)
        put(px, w, h, x, 23, g_sp if x < 21 else g_hi)
        put(px, w, h, x, 24, g_mid)
        put(px, w, h, x, 25, g_hi if x < 21 else g_dk)
        if yb == 27:
            put(px, w, h, x, 26, g_sh)
        put(px, w, h, x, yb, g_out)

    # Classic carved openwork fan-guard filigree slots along the thick fan handle
    for sx in (13, 18, 23, 28):
        put(px, w, h, sx, 24, g_out)
        put(px, w, h, sx + 1, 24, n_dk)
        put(px, w, h, sx + 2, 24, n_sh)
        hline(px, w, h, sx, sx + 2, 25, g_hi if sx < 24 else g_mid)

    # Iconic rounded circular fan pivot head (kaname) on right end (x=36..41, y=21..27)
    hline(px, w, h, 37, 40, 21, g_out)
    hline(px, w, h, 36, 40, 27, g_out)
    vline(px, w, h, 41, 22, 26, g_out)
    put(px, w, h, 36, 22, g_out)
    for y in range(22, 27):
        for x in range(36, 41):
            if x == 36 and y == 22:
                continue
            if y <= 23 and x <= 38:
                col = g_hi
            elif y <= 25 and x <= 39:
                col = g_mid
            else:
                col = g_dk if y < 26 else g_sh
            put(px, w, h, x, y, col)

    # Recessed fan pivot rivet eyelet pin at (38..39, 23..25)
    rect(px, w, h, 38, 23, 39, 25, g_out)
    put(px, w, h, 38, 24, g_sp)
    put(px, w, h, 39, 24, g_mid)

    # Tiny indigo & gold silk wrist-cord tassel dangling from the fan pivot
    put(px, w, h, 42, 24, g_mid)
    put(px, w, h, 42, 25, g_out)
    put(px, w, h, 43, 24, n_out)
    put(px, w, h, 43, 25, n_mid)
    put(px, w, h, 43, 26, n_sh)
    put(px, w, h, 43, 27, n_out)
    put(px, w, h, 44, 25, n_out)
    put(px, w, h, 44, 26, n_dk)
    put(px, w, h, 44, 27, n_out)

    return img


def draw_witch_hat_mushroom_stool():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # Ramps: violet felt, cream mushroom stem, plum hatband & brass buckle, shadow
    v_out = PAL["ink"][0]       # #1a1226
    v_sh = PAL["ink"][1]        # #2b203f
    v_dk = PAL["ink"][2]        # #3d2f52
    v_warm = PAL["stone"][1]    # #4a3a52
    v_mid = PAL["concrete"][1]  # #544c68
    v_lit = PAL["white"][0]     # #6e6a84
    v_hi = PAL["white"][1]      # #9490a4
    v_sp = PAL["white"][2]      # #b4b0be

    c_out, c_sh, c_dk, c_mid, c_lit, c_hi, c_sp = PAL["cream"]
    band_lit = PAL["rooftile"][1]  # #562945
    band_dk = PAL["brick"][1]      # #4a2236
    b_out, b_sh, b_dk, b_mid, b_hi, b_sp = PAL["yellow"]

    sh_in = PAL["pavement"][0]
    sh_out = PAL["pavement"][1]

    # 1. Contact shadow beneath chunky cream mushroom stem
    hline(px, w, h, 8, 23, 28, sh_out)
    hline(px, w, h, 8, 23, 29, sh_out)
    hline(px, w, h, 9, 22, 29, sh_in)
    hline(px, w, h, 11, 20, 30, sh_out)

    # 2. Single chunky cream mushroom stem (x=9..22, y=18..29)
    stem_bounds = {
        18: (10, 21),
        19: (10, 21),
        20: (10, 21),
        21: (9, 22),
        22: (9, 22),
        23: (9, 22),
        24: (9, 22),
        25: (9, 22),
        26: (9, 22),
        27: (10, 21),
        28: (11, 20),
        29: (12, 19),
    }
    for y, (lx, rx) in stem_bounds.items():
        if y == 29:
            hline(px, w, h, lx, rx, y, c_out)
            continue
        put(px, w, h, lx, y, c_out)
        put(px, w, h, rx, y, c_out)
        if y in (27, 28):
            put(px, w, h, lx + 1, y, c_out if y == 28 and lx + 1 == 12 else c_mid)
        for x in range(lx + 1, rx):
            if y == 19:
                # Under-brim cast shadow & subtle mushroom gill notches
                col = c_out if x in (12, 14, 16, 18, 20) else c_sh
            elif y == 20:
                col = c_dk if x <= 15 else c_sh
            elif y == 28:
                col = c_dk if x <= 15 else c_sh
            else:
                if x == lx + 1:
                    col = c_lit
                elif x <= 13:
                    col = c_sp if 22 <= y <= 26 else c_hi
                elif x == 14:
                    col = c_hi
                elif x <= 16:
                    col = c_lit
                elif x <= 18:
                    col = c_mid
                elif x == 19:
                    col = c_dk
                else:
                    col = c_sh
            put(px, w, h, x, y, col)

    # Subtle vertical organic mushroom stem fiber striations
    vline(px, w, h, 15, 23, 26, c_mid)
    vline(px, w, h, 18, 22, 25, c_dk)

    # 3. Broad violet witch-hat brim flattened into a seat (x=2..29, y=10..19)
    # Compute oval top plane & 2px front felt thickness
    cx, cy = 15.5, 14.2
    rx_rad, ry_rad = 13.6, 3.8
    top_mask = set()
    for y in range(10, 19):
        for x in range(2, 30):
            # Gentle 0.3px organic felt wave around the broad oval seat
            wave = 0.25 * math.sin((x - 2) * 0.45)
            dx = (x - cx) / rx_rad
            dy = (y - (cy + wave)) / ry_rad
            if dx * dx + dy * dy <= 1.0:
                top_mask.add((x, y))

    # Extrude 2px downward for thick plush felt seat edge
    full_seat = set(top_mask)
    for (x, y) in list(top_mask):
        full_seat.add((x, y + 1))
        if 6 <= x <= 25:
            full_seat.add((x, y + 2))

    for (x, y) in sorted(full_seat):
        is_border = any(
            (x + dx, y + dy) not in full_seat
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(px, w, h, x, y, v_out)
        elif (x, y) not in top_mask:
            # Front vertical thickness of flattened brim seat
            if x < 13:
                col = v_mid if (x, y - 1) in top_mask else v_dk
            elif x <= 20:
                col = v_dk
            else:
                col = v_sh
            put(px, w, h, x, y, col)
        else:
            # Top sitting surface of the flattened brim
            # Outer rim bevel vs slightly dished flat seat center
            dist_sq = ((x - cx) / rx_rad) ** 2 + ((y - cy) / ry_rad) ** 2
            if x >= 20 and y <= 13:
                # Cast shadow on right rear brim under drooping crooked hat tip
                col = v_sh if x <= 24 else v_dk
            elif dist_sq > 0.68 and x < 18 and y <= 16:
                col = v_hi
            elif 10 <= x <= 19 and 14 <= y <= 15:
                # Flattened dished sitting hollow in middle-front of seat
                col = v_mid if x >= 13 else v_lit
            elif x < 17:
                col = v_lit
            elif x < 23:
                col = v_mid
            else:
                col = v_warm if y <= 15 else v_dk
            put(px, w, h, x, y, col)

    # Crisp highlight ridge along front-left seat lip & tiny felt stitch marks
    for x in range(5, 15):
        for y in range(15, 18):
            if (x, y) in top_mask and (x, y + 1) not in top_mask:
                put(px, w, h, x, y, v_hi if x < 11 else v_lit)
    put(px, w, h, 6, 15, v_dk)
    put(px, w, h, 7, 15, v_sp)

    # 4. Crooked violet witch hat forming the low back of the stool (x=8..27, y=2..12)
    # Seated on the rear half of the brim so the broad front seat stays wide open
    hline(px, w, h, 9, 20, 12, v_out)

    # Classic dark plum witch-hat band at base of crown (y=10..11, x=8..21)
    for y in (10, 11):
        put(px, w, h, 8, y, v_out)
        put(px, w, h, 21, y, v_out)
        for x in range(9, 21):
            put(px, w, h, x, y, band_lit if x <= 15 else band_dk)

    # Tiny brass buckle on the witch-hat band (x=12..15, y=10..12)
    put(px, w, h, 12, 10, b_sp)
    hline(px, w, h, 13, 14, 10, b_hi)
    put(px, w, h, 15, 10, b_mid)
    put(px, w, h, 12, 11, b_hi)
    put(px, w, h, 13, 11, band_lit)
    put(px, w, h, 14, 11, band_dk)
    put(px, w, h, 15, 11, b_dk)
    hline(px, w, h, 12, 14, 12, b_mid)
    put(px, w, h, 15, 12, b_sh)

    # Crooked low violet cone bending right with crease & drooping pointed tip (y=2..9)
    cone_rows = {
        2: [(13, 18, v_out)],
        3: [(11, 12, v_out), (13, 15, v_hi), (16, 18, v_lit), (19, 21, v_out)],
        4: [(10, 10, v_out), (11, 13, v_hi), (14, 17, v_lit), (18, 20, v_mid), (21, 21, v_dk), (22, 23, v_out)],
        5: [(10, 10, v_out), (11, 12, v_hi), (13, 16, v_lit), (17, 19, v_mid), (20, 22, v_warm), (23, 23, v_dk), (24, 25, v_out)],
        6: [
            (9, 9, v_out), (10, 11, v_hi), (12, 15, v_lit), (16, 18, v_mid), (19, 19, v_dk), (20, 20, v_out),
            (21, 22, v_out), (23, 24, v_dk), (25, 25, v_sh), (26, 26, v_out),
        ],
        7: [
            (9, 9, v_out), (10, 11, v_hi), (12, 14, v_lit), (15, 17, v_warm), (18, 19, v_sh), (20, 20, v_out),
            (23, 24, v_out), (25, 25, v_dk), (26, 26, v_sh), (27, 27, v_out),
        ],
        8: [
            (9, 9, v_out), (10, 11, v_hi), (12, 15, v_lit), (16, 18, v_mid), (19, 19, v_dk), (20, 20, v_out),
            (25, 27, v_out),
        ],
        9: [(8, 8, v_out), (9, 11, v_hi), (12, 15, v_lit), (16, 18, v_mid), (19, 20, v_dk), (21, 21, v_out)],
    }
    for y, spans in cone_rows.items():
        for x0, x1, col in spans:
            hline(px, w, h, x0, x1, y, col)

    # Soft sheen glint on top-left bend of witch hat
    put(px, w, h, 13, 3, v_sp)
    put(px, w, h, 12, 4, v_sp)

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
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wishing-well-inkpot", (32, 32), draw_wishing_well_inkpot()),
        ("fa-folding-fan-bed", (48, 32), draw_folding_fan_bed()),
        ("fa-witch-hat-mushroom-stool", (32, 32), draw_witch_hat_mushroom_stool()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()