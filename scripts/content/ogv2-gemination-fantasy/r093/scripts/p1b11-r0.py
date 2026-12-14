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


def build_palette():
    pal = {}
    valid_rgb = set()
    for name, shades in PALETTE_HEX.items():
        rgba_list = [hex_to_rgba(s) for s in shades]
        pal[name] = rgba_list
        for r, g, b, _ in rgba_list:
            valid_rgb.add((r, g, b))
    return pal, valid_rgb


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def stamp(img, ox, oy, rows, cmap):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and ch in cmap:
                px(img, ox + dx, oy + dy, cmap[ch])


def validate_sprite(img, expected_size, valid_rgb, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in valid_rgb:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_red_hot_pepper_pot(pal):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    Y = pal["yellow"]
    FW = pal["floorwood"]
    SO = pal["soil"]
    FL = pal["foliage"]
    MS = pal["moss"]
    R = pal["red"]
    INK = pal["ink"]
    PAV = pal["pavement"]

    # Soft opaque contact shadow beneath squat pot
    hline(img, 9, 22, 30, INK[0])
    px(img, 8, 30, PAV[0])
    px(img, 23, 30, PAV[0])
    hline(img, 7, 24, 29, PAV[0])
    hline(img, 9, 22, 29, INK[0])
    hline(img, 7, 24, 28, PAV[0])

    # Squat ochre pot: 3/4 top plane (y=15..21) + rounded front belly (y=22..29)
    # Back rim outline & top lip
    hline(img, 9, 22, 15, Y[0])
    hline(img, 6, 8, 16, Y[0])
    hline(img, 9, 14, 16, Y[3])
    hline(img, 15, 19, 16, Y[2])
    hline(img, 20, 22, 16, Y[1])
    hline(img, 23, 25, 16, Y[0])

    # Rim ellipse + dark potting soil bed (y=17..19)
    for y in (17, 18):
        px(img, 5, y, Y[0])
        px(img, 6, y, Y[4])
        px(img, 7, y, Y[3])
        hline(img, 8, 23, y, SO[1])
        px(img, 24, y, Y[2])
        px(img, 25, y, Y[1])
        px(img, 26, y, Y[0])

    # Soil shading & clumpy texture inside pot top plane
    hline(img, 8, 10, 17, SO[0])
    hline(img, 20, 23, 17, SO[0])
    px(img, 12, 17, SO[2])
    px(img, 14, 17, SO[2])
    px(img, 18, 17, SO[2])
    hline(img, 10, 18, 18, SO[2])
    px(img, 11, 18, SO[3])
    px(img, 13, 18, SO[3])
    px(img, 17, 18, SO[3])
    px(img, 15, 18, SO[0])
    px(img, 16, 18, SO[0])

    px(img, 6, 19, Y[0])
    px(img, 7, 19, Y[4])
    px(img, 8, 19, Y[3])
    px(img, 9, 19, Y[3])
    hline(img, 10, 16, 19, SO[2])
    px(img, 12, 19, SO[3])
    hline(img, 17, 21, 19, SO[1])
    px(img, 22, 19, Y[2])
    px(img, 23, 19, Y[2])
    px(img, 24, 19, Y[1])
    px(img, 25, 19, Y[0])

    # Rolled front rim top highlight (y=20) & collar overhang (y=21)
    px(img, 5, 20, Y[0])
    px(img, 6, 20, Y[3])
    hline(img, 7, 14, 20, Y[4])
    hline(img, 15, 20, 20, Y[3])
    hline(img, 21, 24, 20, Y[2])
    px(img, 25, 20, Y[1])
    px(img, 26, 20, Y[0])

    px(img, 6, 21, Y[0])
    hline(img, 7, 12, 21, Y[3])
    hline(img, 13, 19, 21, Y[2])
    hline(img, 20, 24, 21, Y[1])
    px(img, 25, 21, Y[0])

    # Neck shadow crease (y=22)
    px(img, 6, 22, Y[0])
    hline(img, 7, 13, 22, FW[3])
    hline(img, 14, 19, 22, Y[1])
    hline(img, 20, 24, 22, FW[1])
    px(img, 25, 22, Y[0])

    # Squat ochre belly (y=23..29)
    px(img, 6, 23, Y[0])
    px(img, 7, 23, Y[3])
    hline(img, 8, 11, 23, Y[4])
    hline(img, 12, 16, 23, Y[3])
    hline(img, 17, 21, 23, Y[2])
    hline(img, 22, 24, 23, Y[1])
    px(img, 25, 23, Y[0])

    px(img, 6, 24, Y[0])
    px(img, 7, 24, Y[3])
    hline(img, 8, 10, 24, Y[4])
    hline(img, 11, 16, 24, Y[3])
    hline(img, 17, 20, 24, Y[2])
    hline(img, 21, 24, 24, Y[1])
    px(img, 25, 24, Y[0])

    # Warm ochre-terracotta band at y=25
    px(img, 7, 25, Y[0])
    hline(img, 8, 14, 25, FW[4])
    hline(img, 15, 19, 25, FW[3])
    hline(img, 20, 23, 25, FW[2])
    px(img, 24, 25, Y[0])

    px(img, 7, 26, Y[0])
    hline(img, 8, 13, 26, Y[3])
    hline(img, 14, 18, 26, Y[2])
    hline(img, 19, 23, 26, Y[1])
    px(img, 24, 26, Y[0])

    px(img, 8, 27, Y[0])
    hline(img, 9, 13, 27, Y[2])
    hline(img, 14, 19, 27, Y[1])
    hline(img, 20, 22, 27, FW[1])
    px(img, 23, 27, Y[0])

    px(img, 9, 28, Y[0])
    px(img, 10, 28, Y[0])
    hline(img, 11, 15, 28, Y[1])
    hline(img, 16, 20, 28, FW[1])
    px(img, 21, 28, Y[0])
    px(img, 22, 28, Y[0])

    hline(img, 11, 20, 29, Y[0])

    # Leaf color map
    lmap = {
        "0": FL[0],
        "1": FL[1],
        "2": FL[2],
        "3": FL[3],
        "4": FL[4],
        "5": FL[5],
        "6": FL[6],
    }

    # Background foliage clusters behind stem & right pepper
    back_right_leaf = [
        "..0000...",
        ".023320..",
        "02232210.",
        ".01221100",
        "..001110.",
    ]
    stamp(img, 17, 11, back_right_leaf, lmap)

    lower_left_leaf = [
        "....0000.",
        "..0045430",
        ".04554320",
        "04543220.",
        "0032200..",
        "..000....",
    ]
    stamp(img, 2, 10, lower_left_leaf, lmap)

    # Central woody-green stem rising from soil and clearly forking into Y-branches
    vline(img, 14, 14, 17, FL[0])
    vline(img, 17, 14, 17, FL[0])
    px(img, 15, 18, MS[2])
    px(img, 16, 18, MS[1])
    px(img, 15, 17, MS[3])
    px(img, 16, 17, MS[2])
    vline(img, 15, 13, 16, FL[4])
    vline(img, 16, 13, 16, FL[2])
    px(img, 15, 13, FL[5])

    # Left fork branch: (14,13) -> (10,9)
    draw.line([(14, 13), (10, 9)], fill=FL[4])
    draw.line([(13, 13), (9, 9)], fill=FL[0])
    draw.line([(15, 12), (12, 9)], fill=FL[0])
    px(img, 13, 12, FL[5])
    px(img, 12, 11, FL[5])
    px(img, 11, 10, FL[4])

    # Right fork branch: (17,13) -> (21,9)
    draw.line([(17, 13), (21, 9)], fill=FL[3])
    draw.line([(16, 12), (19, 9)], fill=FL[0])
    draw.line([(18, 13), (22, 9)], fill=FL[0])
    px(img, 18, 12, FL[4])
    px(img, 19, 11, FL[4])
    px(img, 20, 10, FL[3])

    # Crown & side pepper leaves fanning from the two forks
    upper_left_leaf = [
        "..000....",
        "0056500..",
        "05665540.",
        ".04554430",
        "..0344320",
        "....0000.",
    ]
    stamp(img, 3, 4, upper_left_leaf, lmap)

    top_left_crown = [
        "...00....",
        "..0650...",
        ".056540..",
        ".055440..",
        ".045430..",
        "..04320..",
        "...030...",
    ]
    stamp(img, 9, 1, top_left_crown, lmap)

    top_right_crown = [
        "..00.....",
        ".0540....",
        "055430...",
        "045430...",
        "044320...",
        "03320....",
        ".020.....",
    ]
    stamp(img, 17, 1, top_right_crown, lmap)

    upper_right_leaf = [
        "....000..",
        "..0055400",
        ".04554430",
        "04454330.",
        "0334320..",
        ".0000....",
    ]
    stamp(img, 20, 4, upper_right_leaf, lmap)

    # Small front-right leaf overlapping back rim for 3/4 depth
    small_front_leaf = [
        ".000..",
        "04540.",
        "034320",
        ".0220.",
    ]
    stamp(img, 17, 14, small_front_leaf, lmap)

    # HERO PEPPER 1: Long scarlet pepper curling down past the front rim onto pot belly
    # Green stem & calyx cap hanging from left fork
    px(img, 12, 12, FL[4])
    px(img, 11, 13, FL[0])
    px(img, 12, 13, FL[5])
    px(img, 13, 13, FL[3])
    px(img, 14, 13, FL[0])

    # Subtle shadow cast by curling pepper onto front rim & pot face
    px(img, 15, 20, Y[2])
    px(img, 16, 21, Y[1])
    px(img, 17, 22, FW[1])
    px(img, 18, 23, Y[1])
    px(img, 19, 24, Y[1])
    px(img, 19, 25, FW[2])

    pepper1_rows = [
        (14, 10, [R[0], FL[4], FL[3], R[2], R[0]]),
        (15, 10, [R[0], R[5], R[4], R[3], R[0]]),
        (16, 10, [R[0], R[5], R[4], R[2], R[0]]),
        (17, 10, [R[0], R[4], R[3], R[2], R[0]]),
        (18, 10, [R[0], R[4], R[3], R[2], R[0]]),
        (19, 10, [R[0], R[4], R[3], R[1], R[0]]),
        (20, 10, [R[0], R[4], R[3], R[2], R[1], R[0]]),
        (21, 11, [R[0], R[4], R[3], R[2], R[0]]),
        (22, 11, [R[0], R[4], R[3], R[2], R[1], R[0]]),
        (23, 12, [R[0], R[3], R[4], R[2], R[1], R[0]]),
        (24, 13, [R[0], R[3], R[3], R[2], R[1], R[0]]),
        (25, 15, [R[0], R[2], R[3], R[1], R[0]]),
        (26, 17, [R[0], R[0], R[0]]),
    ]
    for y, x_start, cols in pepper1_rows:
        for dx, c in enumerate(cols):
            px(img, x_start + dx, y, c)

    # HERO PEPPER 2: Scarlet pepper pointing outward from right fork
    px(img, 20, 10, FL[0])
    px(img, 21, 10, FL[4])
    px(img, 22, 10, FL[0])

    pepper2_rows = [
        (11, 20, [FL[0], FL[5], FL[3], R[0], R[0], R[0], R[0], None, None, R[0], R[0]]),
        (12, 20, [FL[0], FL[3], R[4], R[5], R[4], R[4], R[3], R[0], R[0], R[3], R[0]]),
        (13, 21, [R[0], R[3], R[3], R[3], R[2], R[3], R[4], R[3], R[1], R[0]]),
        (14, 22, [R[0], R[1], R[1], R[2], R[2], R[2], R[1], R[0]]),
        (15, 23, [R[0], R[0], R[0], R[0], R[0], R[0]]),
    ]
    for y, x_start, cols in pepper2_rows:
        for dx, c in enumerate(cols):
            if c is not None:
                px(img, x_start + dx, y, c)

    return img


def draw_striped_squash_cradle(pal):
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    G = pal["green"]
    M = pal["moss"]
    OR = pal["orange"]
    ST = pal["straw"]
    CR = pal["cream"]
    INK = pal["ink"]
    PAV = pal["pavement"]

    # Contact shadow along ground
    hline(img, 5, 26, 15, INK[0])
    px(img, 4, 15, PAV[0])
    px(img, 27, 15, PAV[0])
    hline(img, 3, 28, 14, PAV[0])
    hline(img, 5, 26, 14, INK[0])

    # Back rim & stray golden wisps of the straw nest cradling left and right ends
    left_straw = [
        "..00..",
        "04531.",
        ".0342.",
        "0542..",
    ]
    right_straw = [
        "..00..",
        ".13430",
        ".1230.",
        "..2430",
    ]
    smap = {str(i): ST[i] for i in range(6)}
    stamp(img, 1, 7, left_straw, smap)
    stamp(img, 25, 7, right_straw, smap)

    # Upright thick crescent of striped green winter squash:
    # 3/4 striped green top plane (y=0..4 + curved rind shoulders)
    # above bright orange crescent cut face & deep central seed notch (y=5..10)
    qmap = {
        "g": G[0],
        "1": G[1],
        "2": G[2],
        "3": G[3],
        "4": G[4],
        "m": M[2],
        "n": M[3],
        "p": M[4],
        "q": M[5],
        "d": OR[0],
        "e": OR[1],
        "f": OR[2],
        "o": OR[3],
        "r": OR[4],
        "y": OR[5],
        "c": CR[4],
        "w": CR[5],
    }

    squash_rows = [
        "...........gggggggggg...........",  # y=0: scalloped rind top outline
        "........ggg3432qp232nggg........",  # y=1: 3/4 green rind + pale stripes
        "......gg34qp342qp221pn21gg......",  # y=2: 5 distinct ribs/stripes
        ".....g3q34qp332qp221pn21n1g.....",  # y=3: broad curved striped top plane
        "....g3qp32p2321pn121n121nm1g....",  # y=4: lower front edge of top rind
        "....g3q22qqyyrryrrooopp1n11g....",  # y=5: sub-rind & bright orange cut top
        "....g2pqyyrrryroooroooffn21g....",  # y=6: thick orange crescent bridge
        "....g2pyyrrooddddeeoofffem1g....",  # y=7: deep seed notch upper overhang
        ".....g2ryrooddeeeeffooffe1g.....",  # y=8: recessed 3D seed notch cavity
        ".....g1rrooddewcewffddffe1g.....",  # y=9: deep notch + tiny cream seeds
        "......goooeddcwdecdeddfeeg......",  # y=10: crescent feet tucking into nest
    ]
    stamp(img, 0, 0, squash_rows, qmap)

    # Woven front bolster of golden straw nest wrapping over base (y=10..14)
    px(img, 3, 10, ST[0])
    px(img, 4, 10, ST[5])
    px(img, 5, 10, ST[4])
    px(img, 13, 10, ST[5])
    px(img, 19, 10, ST[4])
    px(img, 26, 10, ST[3])
    px(img, 27, 10, ST[4])
    px(img, 28, 10, ST[0])

    front_straw_rows = [
        ".0455354355425443542443432430.",  # y=11: sunlit woven straw top wisps
        "043454324453435423432342321320",  # y=12: braided straw bundle mid
        "..02321332132232122121211210..",  # y=13: shaded straw underside
        "....0000000000000000000000....",  # y=14: dark straw base outline
    ]
    stamp(img, 1, 11, front_straw_rows, smap)

    return img


def draw_round_pea(img, cx, cy, fl):
    # 3x3 rounded sphere over dark pocket crevices
    px(img, cx, cy, fl[4])
    px(img, cx + 1, cy, fl[6])
    px(img, cx + 2, cy, fl[1])
    px(img, cx, cy + 1, fl[5])
    px(img, cx + 1, cy + 1, fl[5])
    px(img, cx + 2, cy + 1, fl[3])
    px(img, cx, cy + 2, fl[1])
    px(img, cx + 1, cy + 2, fl[3])
    px(img, cx + 2, cy + 2, fl[0])


def draw_pea_shelling_bin(pal):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    W = pal["wood"]
    C = pal["cedar"]
    ST = pal["steel"]
    MD = pal["midori"]
    MS = pal["moss"]
    FL = pal["foliage"]
    INK = pal["ink"]
    PAV = pal["pavement"]

    # Soft contact shadow beneath low wooden bin
    hline(img, 4, 27, 29, INK[0])
    px(img, 3, 29, PAV[0])
    px(img, 28, 29, PAV[0])
    hline(img, 3, 28, 28, INK[0])
    px(img, 2, 28, PAV[0])
    px(img, 29, 28, PAV[0])

    # Back wooden rim (y=7..8, x=5..26) & dark interior back recess
    hline(img, 5, 26, 7, W[0])
    hline(img, 6, 25, 8, C[5])
    px(img, 5, 8, W[0])
    px(img, 26, 8, W[0])
    for y in range(9, 14):
        hline(img, 6, 25, y, MD[1])

    # Open pale-green pea pods heaped high ABOVE the back rim (y=2..12)
    pmap = {
        "0": MD[0],
        "1": MD[1],
        "2": MD[2],
        "3": MS[1],
        "5": MS[5],
        "6": MD[6],
        "7": MD[7],
    }

    pod_arch_sky = [
        "..00000..",
        ".0777660.",
        "062223560",
        ".0566550.",
        "..11111..",
    ]
    pod_arch_inner = [
        "..11111..",
        ".1777661.",
        "162223561",
        ".1566551.",
        "..11111..",
    ]
    pod_diag_l = [
        "....0000.",
        "..0077660",
        ".07632250",
        "06322551.",
        ".165511..",
        "..111....",
    ]
    pod_diag_r = [
        ".0000....",
        "0776600..",
        "06223660.",
        ".15523560",
        "..115651.",
        "....111..",
    ]

    # Layer 7 overlapping split-open pale-green pods so they heap above y=7 back rim
    stamp(img, 6, 4, pod_diag_l, pmap)
    stamp(img, 17, 4, pod_diag_r, pmap)
    stamp(img, 8, 2, pod_arch_sky, pmap)
    stamp(img, 14, 2, pod_diag_r, pmap)
    stamp(img, 11, 5, pod_arch_inner, pmap)
    stamp(img, 16, 8, pod_arch_inner, pmap)
    stamp(img, 6, 7, pod_arch_inner, pmap)

    # Two tiny round peas still nestled inside the front-left split-open pod seam
    px(img, 9, 9, FL[6])
    px(img, 10, 9, FL[4])
    px(img, 11, 9, FL[6])
    px(img, 12, 9, FL[4])

    # Dark Pocket Interior below divider (y=14..19, x=5..26) before divider & peas
    for y in range(14, 20):
        hline(img, 5, 26, y, FL[0])

    # Sloping wooden divider board spanning x=6..25:
    # Slopes both forward as an angled ramp AND gently left-to-right (y=11..16)
    for x in range(6, 26):
        if x <= 12:
            yt = 11
        elif x <= 19:
            yt = 12
        else:
            yt = 13
        px(img, x, yt - 1, W[0])                      # crisp back edge against pods
        px(img, x, yt, C[6] if x < 20 else C[5])      # bright top-lit divider crest
        px(img, x, yt + 1, C[5] if x < 18 else C[4])  # upper sloped ramp face
        px(img, x, yt + 2, C[4] if x < 16 else C[3])  # lower sloped ramp face
        px(img, x, yt + 3, W[3])                      # beveled bottom lip
        px(img, x, yt + 4, W[0])                      # shadow cast into front pocket

    # Subtle diagonal wood grain along sloping divider ramp
    px(img, 9, 12, C[4])
    px(img, 10, 12, C[4])
    px(img, 15, 13, C[3])
    px(img, 16, 13, C[3])
    px(img, 22, 14, C[2])

    # Round vibrant-green peas collected in the shorter front pocket (y=14..19)
    pea_positions = [
        # Back row tucked under sloping divider
        (5, 15), (8, 15), (11, 15), (14, 16), (17, 16), (20, 16), (23, 17),
        # Middle packed row
        (6, 16), (9, 16), (12, 17), (15, 17), (18, 17), (21, 17), (24, 17),
        # Front brimming row right behind shorter front rim
        (5, 17), (8, 17), (11, 18), (14, 18), (17, 18), (20, 18), (23, 18),
    ]
    for cx, cy in pea_positions:
        draw_round_pea(img, cx, cy, FL)

    # Sloping left and right wooden side walls stepping down from taller back (y=8)
    # to shorter front pocket rim (y=20)
    for y in range(9, 13):
        px(img, 4, y, W[0])
        px(img, 5, y, C[6])
        px(img, 6, y, C[4])
        px(img, 25, y, C[3])
        px(img, 26, y, C[4])
        px(img, 27, y, W[0])

    # Outer side wall cheeks tapering down toward shorter front pocket
    for y in range(13, 20):
        px(img, 3, y, W[0])
        px(img, 4, y, C[6] if y < 17 else C[5])
        px(img, 5, y, C[4] if y < 17 else W[4])
        if y <= 15:
            px(img, 6, y, W[0])
            px(img, 25, y, W[0])
        px(img, 26, y, C[3] if y < 17 else W[3])
        px(img, 27, y, C[4] if y < 17 else C[3])
        px(img, 28, y, W[0])

    # Shorter front pocket wooden rim (y=20..21) & low front wooden face (y=22..28)
    px(img, 3, 20, W[0])
    hline(img, 4, 14, 20, C[6])
    hline(img, 15, 22, 20, C[5])
    hline(img, 23, 27, 20, C[4])
    px(img, 28, 20, W[0])

    px(img, 3, 21, W[0])
    hline(img, 4, 12, 21, W[6])
    hline(img, 13, 21, 21, W[5])
    hline(img, 22, 27, 21, W[4])
    px(img, 28, 21, W[0])

    # Upper front plank (y=22..24)
    px(img, 3, 22, W[0])
    hline(img, 4, 13, 22, W[3])
    hline(img, 14, 22, 22, W[2])
    hline(img, 23, 27, 22, W[1])
    px(img, 28, 22, W[0])

    px(img, 3, 23, W[0])
    hline(img, 4, 12, 23, W[5])
    hline(img, 8, 10, 23, W[6])
    hline(img, 13, 20, 23, W[4])
    px(img, 17, 23, W[3])
    hline(img, 21, 27, 23, W[3])
    px(img, 28, 23, W[0])

    # Plank seam groove at y=24
    px(img, 3, 24, W[0])
    hline(img, 4, 14, 24, W[2])
    hline(img, 15, 27, 24, W[1])
    px(img, 28, 24, W[0])

    # Lower front plank (y=25..27)
    px(img, 3, 25, W[0])
    hline(img, 4, 11, 25, W[5])
    hline(img, 12, 19, 25, W[4])
    hline(img, 20, 25, 25, W[3])
    hline(img, 26, 27, 25, W[2])
    px(img, 28, 25, W[0])

    px(img, 3, 26, W[0])
    hline(img, 4, 12, 26, W[4])
    hline(img, 13, 20, 26, W[3])
    hline(img, 21, 27, 26, W[2])
    px(img, 14, 26, W[2])
    px(img, 15, 26, W[2])
    px(img, 28, 26, W[0])

    px(img, 3, 27, W[0])
    hline(img, 4, 14, 27, W[2])
    hline(img, 15, 27, 27, W[1])
    px(img, 28, 27, W[0])

    # Iron corner pins/joinery studs
    px(img, 5, 22, ST[3])
    px(img, 5, 23, ST[1])
    px(img, 26, 23, ST[1])
    px(img, 5, 25, ST[3])
    px(img, 5, 26, ST[1])
    px(img, 26, 26, ST[1])

    # Crisp dark-wood bottom outline
    hline(img, 3, 28, 28, W[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    pal, valid_rgb = build_palette()

    sprites = [
        ("fa-garden-red-hot-pepper-pot", (32, 32), draw_red_hot_pepper_pot(pal)),
        ("fa-garden-striped-squash-cradle", (32, 16), draw_striped_squash_cradle(pal)),
        ("fa-garden-pea-shelling-bin", (32, 32), draw_pea_shelling_bin(pal)),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, valid_rgb, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()