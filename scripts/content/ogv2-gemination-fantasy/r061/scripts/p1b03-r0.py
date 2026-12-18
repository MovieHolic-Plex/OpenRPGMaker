import math
import os
import pathlib
import random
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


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
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, col)


def draw_handcart_shaft_forks():
    """32x32: Two U-shaped iron cart shafts nested on an oak skid."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    S = PAL["steel"]
    K = PAL["kuro"]
    INK = PAL["ink"]

    # 1. Soft opaque contact shadow under the skid and protruding runner ends
    hline(img, 5, 9, 30, K[0])
    hline(img, 24, 28, 30, K[0])
    px(img, 4, 30, INK[0])
    px(img, 9, 29, INK[0])
    px(img, 23, 30, INK[0])
    px(img, 28, 29, INK[0])
    hline(img, 3, 29, 27, K[0])
    px(img, 30, 26, INK[0])
    px(img, 30, 27, INK[0])
    px(img, 30, 19, INK[0])
    px(img, 30, 12, INK[0])

    # 2. Longitudinal oak skid runners underneath the cross-planks (left x=4..8, right x=23..27)
    for rx in (4, 23):
        vline(img, rx, 8, 29, W[0])
        vline(img, rx + 4, 8, 29, W[0])
        hline(img, rx, rx + 4, 29, W[0])
        # Visible runner tops inside deck gaps (y=13 and y=20)
        for gy in (13, 20):
            px(img, rx + 1, gy, W[2])
            px(img, rx + 2, gy, W[3])
            px(img, rx + 3, gy, W[1])
        # Square timber end-grain protruding forward at y=27..28
        px(img, rx + 1, 27, W[4])
        px(img, rx + 2, 27, W[3])
        px(img, rx + 3, 27, W[2])
        px(img, rx + 1, 28, W[3])
        px(img, rx + 2, 28, W[2])
        px(img, rx + 3, 28, W[1])

    # 3. Three transverse oak deck planks (y=7..12, y=14..19, y=21..26)
    plank_tops = [7, 14, 21]
    for idx, yt in enumerate(plank_tops):
        hline(img, 3, 28, yt, W[0])
        hline(img, 2, 29, yt + 5, W[0])
        vline(img, 2, yt + 1, yt + 4, W[0])
        vline(img, 29, yt + 1, yt + 4, W[0])

        # Top plane (3 px tall: yt+1 .. yt+3)
        for dy in (1, 2, 3):
            y = yt + dy
            for x in range(3, 29):
                if x < 11:
                    col = W[5]
                elif x < 22:
                    col = W[4]
                else:
                    col = W[3] if dy < 3 else W[4]
                px(img, x, y, col)

        # Top-left highlight & oak grain lines
        hline(img, 3, 15, yt + 1, W[6])
        hline(img, 10, 14, yt + 2, W[3])
        hline(img, 18, 23, yt + 1, W[3])
        hline(img, 6, 9, yt + 3, W[6])
        hline(img, 15, 19, yt + 3, W[5])
        if idx == 1:
            hline(img, 13, 17, yt + 2, W[5])
            hline(img, 21, 25, yt + 2, W[3])
        elif idx == 2:
            hline(img, 14, 17, yt + 2, W[3])

        # Treenail oak pegs over the skid runners
        for peg_x in (6, 25):
            px(img, peg_x, yt + 2, W[2])
            px(img, peg_x + 1, yt + 2, W[5])

        # Front thickness face (yt+4)
        for x in range(3, 29):
            if x < 11:
                col = W[3]
            elif x < 23:
                col = W[2]
            else:
                col = W[1]
            px(img, x, yt + 4, col)
        px(img, 7, yt + 4, W[2])
        px(img, 16, yt + 4, W[1])
        px(img, 24, yt + 4, W[2])

    # 4. Cast shadows from the two nested iron shafts onto the oak planks
    wood_index = {W[i]: i for i in range(len(W))}

    def shade_oak(x, y, drop=2):
        cur = img.getpixel((x, y))
        if cur in wood_index and wood_index[cur] >= 2:
            ni = max(1, wood_index[cur] - drop)
            px(img, x, y, W[ni])

    # Shadow under raised curved backs across rear bolster plank (y=8..11)
    for x in range(8, 24):
        shade_oak(x, 8, 2)
        shade_oak(x, 9, 2)
    for x in range(13, 19):
        shade_oak(x, 10, 2)
        shade_oak(x, 11, 2)
    # Side contact shadows beside the four shaft arms on all planks
    for sy in list(range(8, 12)) + list(range(15, 19)) + list(range(22, 26)):
        for sx in (9, 14, 22, 27):
            shade_oak(sx, sy, 2)

    # 5. Outer U-shaped iron cart shaft (x=5..26, rising arch y=1..7, forward arms to blunt ends y=26)
    hline(img, 11, 20, 1, S[0])

    # y=2
    hline(img, 8, 10, 2, S[0])
    hline(img, 11, 16, 2, S[5])
    hline(img, 12, 15, 2, S[6])
    hline(img, 17, 20, 2, S[4])
    hline(img, 21, 23, 2, S[0])

    # y=3 (lit broad curved top plane of rising arch)
    hline(img, 6, 7, 3, S[0])
    px(img, 8, 3, S[6])
    px(img, 9, 3, S[6])
    px(img, 10, 3, S[5])
    hline(img, 11, 15, 3, S[5])
    hline(img, 16, 20, 3, S[4])
    px(img, 21, 3, S[4])
    px(img, 22, 3, S[4])
    px(img, 23, 3, S[3])
    hline(img, 24, 25, 3, S[0])

    # y=4 (shoulders + vertical front face under arch peak showing upward rise)
    px(img, 5, 4, S[0])
    px(img, 6, 4, S[5])
    px(img, 7, 4, S[6])
    px(img, 8, 4, S[5])
    px(img, 9, 4, S[4])
    px(img, 10, 4, S[3])
    hline(img, 11, 16, 4, S[2])
    hline(img, 17, 20, 4, S[1])
    px(img, 21, 4, S[2])
    px(img, 22, 4, S[3])
    px(img, 23, 4, S[4])
    px(img, 24, 4, S[4])
    px(img, 25, 4, S[3])
    px(img, 26, 4, S[0])

    # y=5 (lower vertical arch face + underside outline at peak)
    px(img, 5, 5, S[0])
    px(img, 6, 5, S[5])
    px(img, 7, 5, S[5])
    px(img, 8, 5, S[3])
    px(img, 9, 5, S[2])
    px(img, 10, 5, S[1])
    hline(img, 11, 13, 5, S[1])
    hline(img, 14, 17, 5, S[0])
    hline(img, 18, 20, 5, S[1])
    px(img, 21, 5, S[1])
    px(img, 22, 5, S[2])
    px(img, 23, 5, S[3])
    px(img, 24, 5, S[4])
    px(img, 25, 5, S[3])
    px(img, 26, 5, S[0])

    # y=6 (inner shoulder outlines; x=14..17 stays open air gap above nested arch!)
    px(img, 5, 6, S[0])
    px(img, 6, 6, S[5])
    px(img, 7, 6, S[4])
    px(img, 8, 6, S[2])
    px(img, 9, 6, S[1])
    hline(img, 10, 13, 6, S[0])
    hline(img, 18, 21, 6, S[0])
    px(img, 22, 6, S[1])
    px(img, 23, 6, S[2])
    px(img, 24, 6, S[4])
    px(img, 25, 6, S[3])
    px(img, 26, 6, S[0])

    # y=7
    px(img, 5, 7, S[0])
    px(img, 6, 7, S[5])
    px(img, 7, 7, S[4])
    px(img, 8, 7, S[2])
    px(img, 9, 7, S[0])
    px(img, 22, 7, S[0])
    px(img, 23, 7, S[3])
    px(img, 24, 7, S[4])
    px(img, 25, 7, S[2])
    px(img, 26, 7, S[0])

    # Outer forward-pointing arms (y=8..22)
    for y in range(8, 23):
        # Left arm x=5..8
        px(img, 5, y, S[0])
        px(img, 6, y, S[5] if y < 15 else S[4])
        px(img, 7, y, S[4] if y < 13 else S[3])
        px(img, 8, y, S[0])
        # Right arm x=23..26
        px(img, 23, y, S[0])
        px(img, 24, y, S[4])
        px(img, 25, y, S[3] if y < 15 else S[2])
        px(img, 26, y, S[0])

    # Forged iron hitch/bolster collars on outer arms (y=15..16)
    px(img, 6, 15, S[6])
    px(img, 7, 15, S[5])
    px(img, 6, 16, S[3])
    px(img, 7, 16, S[2])
    px(img, 24, 15, S[5])
    px(img, 25, 15, S[4])
    px(img, 24, 16, S[2])
    px(img, 25, 16, S[1])

    # Blunt forward ends of outer shaft (y=23..26)
    for ax, c_hi, c_mid, c_lo in ((5, S[6], S[3], S[2]), (23, S[5], S[2], S[1])):
        px(img, ax, 23, S[0])
        px(img, ax + 1, 23, c_hi)
        px(img, ax + 2, 23, S[4])
        px(img, ax + 3, 23, S[0])

        px(img, ax, 24, S[0])
        px(img, ax + 1, 24, c_mid)
        px(img, ax + 2, 24, c_lo)
        px(img, ax + 3, 24, S[0])

        px(img, ax, 25, S[0])
        px(img, ax + 1, 25, c_lo)
        px(img, ax + 2, 25, S[1])
        px(img, ax + 3, 25, S[0])

        hline(img, ax, ax + 3, 26, S[0])

    # 6. Inner nested U-shaped iron cart shaft (x=10..21, rising arch y=7..11, forward arms to y=28)
    hline(img, 13, 18, 7, S[0])

    # y=8 (lit curved top plane of inner rising arch)
    hline(img, 11, 12, 8, S[0])
    px(img, 13, 8, S[6])
    px(img, 14, 8, S[6])
    px(img, 15, 8, S[5])
    px(img, 16, 8, S[5])
    px(img, 17, 8, S[4])
    px(img, 18, 8, S[4])
    hline(img, 19, 20, 8, S[0])

    # y=9 (curved shoulders + vertical front face of inner rising arch)
    px(img, 10, 9, S[0])
    px(img, 11, 9, S[5])
    px(img, 12, 9, S[6])
    px(img, 13, 9, S[5])
    px(img, 14, 9, S[2])
    px(img, 15, 9, S[2])
    px(img, 16, 9, S[1])
    px(img, 17, 9, S[1])
    px(img, 18, 9, S[4])
    px(img, 19, 9, S[4])
    px(img, 20, 9, S[3])
    px(img, 21, 9, S[0])

    # y=10 (underside outline of inner raised arch)
    px(img, 10, 10, S[0])
    px(img, 11, 10, S[5])
    px(img, 12, 10, S[4])
    px(img, 13, 10, S[2])
    hline(img, 14, 17, 10, S[0])
    px(img, 18, 10, S[2])
    px(img, 19, 10, S[4])
    px(img, 20, 10, S[3])
    px(img, 21, 10, S[0])

    # y=11..24 (inner forward-pointing arms: x=10..13 and x=18..21)
    for y in range(11, 25):
        px(img, 10, y, S[0])
        px(img, 11, y, S[5] if y < 17 else S[4])
        px(img, 12, y, S[4] if y < 16 else S[3])
        px(img, 13, y, S[0])

        px(img, 18, y, S[0])
        px(img, 19, y, S[4])
        px(img, 20, y, S[3] if y < 17 else S[2])
        px(img, 21, y, S[0])

    # Forged iron collars on inner arms (y=17..18)
    px(img, 11, 17, S[6])
    px(img, 12, 17, S[5])
    px(img, 11, 18, S[3])
    px(img, 12, 18, S[2])
    px(img, 19, 17, S[5])
    px(img, 20, 17, S[4])
    px(img, 19, 18, S[2])
    px(img, 20, 18, S[1])

    # Blunt forward ends of inner shaft (y=25..28)
    for ax, c_hi, c_mid, c_lo in ((10, S[6], S[3], S[2]), (18, S[5], S[2], S[1])):
        px(img, ax, 25, S[0])
        px(img, ax + 1, 25, c_hi)
        px(img, ax + 2, 25, S[4])
        px(img, ax + 3, 25, S[0])

        px(img, ax, 26, S[0])
        px(img, ax + 1, 26, c_mid)
        px(img, ax + 2, 26, c_lo)
        px(img, ax + 3, 26, S[0])

        px(img, ax, 27, S[0])
        px(img, ax + 1, 27, c_lo)
        px(img, ax + 2, 27, S[1])
        px(img, ax + 3, 27, S[0])

        hline(img, ax, ax + 3, 28, S[0])

    return img


def draw_copper_hip_flask_rack():
    """32x32: Three flattened copper flasks shoulder to shoulder in a low black rack."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    C = PAL["orange"]  # Copper ramp (6 shades)
    B = PAL["yellow"]  # Brass screw-cap ramp
    K = PAL["kuro"]    # Black iron rack ramp
    INK = PAL["ink"]

    # 1. Soft opaque contact shadow under the low black rack (y=29..30)
    hline(img, 3, 29, 30, INK[0])
    hline(img, 5, 27, 30, K[0])
    hline(img, 2, 29, 29, K[0])
    px(img, 30, 28, INK[0])
    px(img, 30, 29, INK[0])

    # 2. Back rail & side cheek walls of the low black rack (3/4 depth behind flasks)
    for sx in (1, 28):
        px(img, sx, 17, K[0])
        px(img, sx + 1, 17, K[0])
        px(img, sx, 18, K[0])
        px(img, sx + 1, 18, K[3])
        px(img, sx, 19, K[0])
        px(img, sx + 1, 19, K[3])
        px(img, sx, 20, K[0])
        px(img, sx + 1, 20, K[2])
    px(img, 2, 18, K[4])

    # 3. Three flattened copper hip flasks standing shoulder to shoulder
    # Interiors: Flask 1 x=4..10, Flask 2 x=12..18, Flask 3 x=20..26 (7px interior each)
    # Outlines/seams at x=3, 11, 19, 27
    flask_starts = [4, 12, 20]
    for idx, bx in enumerate(flask_starts):
        # Vertical outlines of flask body (y=8..26)
        vline(img, bx - 1, 8, 26, C[0])
        vline(img, bx + 7, 8, 26, C[0])

        # Flattened oval 3/4 top shoulder plane (y=6..10)
        # Back shoulder rim (left of the offset neck)
        hline(img, bx + 1, bx + 2, 6, C[0])
        px(img, bx, 7, C[0])
        px(img, bx + 1, 7, C[4])
        px(img, bx + 2, 7, C[4])
        px(img, bx + 7, 7, C[0])

        # Short offset neck + brass screw-cap on right half of shoulder (x = bx+3 .. bx+6)
        # Brass screw-cap (y=2..4)
        hline(img, bx + 3, bx + 6, 2, B[0])
        px(img, bx + 3, 3, B[0])
        px(img, bx + 4, 3, B[5])
        px(img, bx + 5, 3, B[4])
        px(img, bx + 6, 3, B[0])
        px(img, bx + 3, 4, B[0])
        px(img, bx + 4, 4, B[3])
        px(img, bx + 5, 4, B[2])
        px(img, bx + 6, 4, B[0])

        # Short cylindrical copper neck (y=5..6) & seated collar (y=7)
        for ny in (5, 6):
            px(img, bx + 3, ny, C[0])
            px(img, bx + 4, ny, C[4] if ny == 5 else C[5])
            px(img, bx + 5, ny, C[2])
            px(img, bx + 6, ny, C[0])
        px(img, bx + 3, 7, C[1])
        px(img, bx + 4, 7, C[2])
        px(img, bx + 5, 7, C[1])
        px(img, bx + 6, 7, C[2])

        # Main oval 3/4 top plane of shoulder (y=8..9) + bright front shoulder bevel (y=10)
        top_row8 = [C[4], C[5], C[4], C[4], C[3], C[2], C[1]]
        top_row9 = [C[4], C[5], C[5], C[4], C[3], C[3], C[2]]
        bevel_10 = [C[4], C[5], C[5], C[5], C[4], C[3], C[2]]
        for dx in range(7):
            px(img, bx + dx, 8, top_row8[dx])
            px(img, bx + dx, 9, top_row9[dx])
            px(img, bx + dx, 10, bevel_10[dx])

        # Broad polished copper front face (y=11..25)
        for y in range(11, 26):
            for dx in range(7):
                # Base cylindrical-pillow shading left-to-right
                if dx == 0:
                    col = C[3] if y < 19 else C[2]
                elif dx == 1:
                    col = C[4]
                elif dx == 2:
                    col = C[4] if y < 18 else C[3]
                elif dx == 3:
                    col = C[3]
                elif dx == 4:
                    col = C[3] if y < 16 else C[2]
                elif dx == 5:
                    col = C[2]
                else:
                    col = C[1]

                # Diagonal high-polish specular streak across the broad copper front
                gleam_pos = (y - 11) // 3 + 1
                if dx == gleam_pos and 11 <= y <= 19:
                    col = C[5]
                elif dx == gleam_pos + 1 and 12 <= y <= 18 and dx <= 4:
                    col = C[4]

                # Subtle shadow cast right under and inside the black rack front rail
                if y == 20:
                    if col == C[5]:
                        col = C[4]
                    elif col == C[4]:
                        col = C[3]
                    elif col == C[3]:
                        col = C[2]
                elif y >= 23:
                    if col in (C[5], C[4]):
                        col = C[3]
                    elif col == C[3] and dx >= 3:
                        col = C[2]
                    if y == 23:
                        col = C[1] if dx >= 4 else C[2]

                px(img, bx + dx, y, col)

        # Tiny embossed maker's mark / specular accent differentiation
        px(img, bx + 4, 13 + (idx % 2), C[4])

    # 4. Low black wrought-iron rack wrapping the lower third of the three flasks (y=19..29)
    # Short divider fins peeking between flasks at y=19..20
    for dx_post in (11, 19):
        px(img, dx_post, 19, K[0])
        px(img, dx_post, 20, K[3])

    # Front retaining bar across x=1..29 at y=21..23
    vline(img, 1, 21, 28, K[0])
    vline(img, 29, 21, 28, K[0])

    # Top plane of front retaining bar (y=21)
    for x in range(2, 29):
        px(img, x, 21, K[3] if x < 23 else K[2])
    hline(img, 2, 6, 21, K[4])
    px(img, 11, 21, K[4])
    px(img, 19, 21, K[4])

    # Front vertical face of retaining bar (y=22)
    for x in range(2, 29):
        px(img, x, 22, K[2] if x < 21 else K[1])
    px(img, 3, 22, K[3])
    px(img, 11, 22, K[3])
    px(img, 19, 22, K[2])

    # Underside outline of bar above the 3 window cutouts (y=23) + vertical posts
    for bx in flask_starts:
        hline(img, bx + 1, bx + 5, 23, K[0])
        # Narrow rack frame posts flanking each window cutout (y=23..25)
        vline(img, bx, 23, 25, K[0])
        vline(img, bx + 6, 23, 25, K[0])

    # Solid black rack side uprights (x=2..3 and x=27..28) & slot dividers (x=11, x=19) at y=23..25
    for y in range(23, 26):
        px(img, 2, y, K[2])
        px(img, 3, y, K[1])
        px(img, 11, y, K[2])
        px(img, 19, y, K[2])
        px(img, 27, y, K[1])
        px(img, 28, y, K[1])

    # Low black rack base tray ledge (y=26..28) & bracket feet (y=29)
    for x in range(2, 29):
        px(img, x, 26, K[3] if x < 22 else K[2])
        px(img, x, 27, K[2] if x < 18 else K[1])
    hline(img, 2, 7, 26, K[4])
    hline(img, 1, 29, 28, K[0])

    # Corner & center bracket feet at y=28..29
    for fx0, fx1 in ((2, 5), (14, 16), (25, 28)):
        hline(img, fx0 + 1, fx1 - 1, 28, K[1])
        hline(img, fx0, fx1, 29, K[0])

    return img


def draw_giants_brass_whistle():
    """32x16: Forge-sized brass whistle on its side (round drum, square notch on top, flat mouthpiece)."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    Y = PAL["yellow"]  # Brass ramp (6 shades)
    W = PAL["wood"]    # Deep cavity accent (#1e1420)
    K = PAL["kuro"]    # Contact shadow
    INK = PAL["ink"]

    # 1. Opaque ground contact shadow underneath drum, throat, and resting mouthpiece tip
    hline(img, 5, 13, 14, K[0])
    px(img, 4, 14, INK[0])
    px(img, 14, 14, INK[0])
    hline(img, 13, 15, 13, K[0])
    hline(img, 16, 20, 12, INK[0])
    hline(img, 21, 26, 12, K[0])
    hline(img, 27, 30, 13, K[0])
    px(img, 30, 12, INK[0])

    # 2. Heavy forged brass lanyard lug/ring on far left of drum (x=1..3, y=6..10)
    vline(img, 1, 7, 9, Y[0])
    hline(img, 2, 3, 6, Y[0])
    hline(img, 2, 3, 10, Y[0])
    px(img, 2, 7, Y[5])
    px(img, 3, 7, Y[3])
    px(img, 2, 8, Y[3])
    px(img, 3, 8, Y[0])  # Dark eyelet hole center
    px(img, 2, 9, Y[2])
    px(img, 3, 9, Y[1])

    # 3. Round brass drum at left end (x=3..14, y=1..13)
    # 3/4 curved cylindrical top barrel plane of the drum (y=1..4)
    hline(img, 6, 12, 1, Y[0])

    hline(img, 4, 5, 2, Y[0])
    px(img, 6, 2, Y[4])
    px(img, 7, 2, Y[5])
    px(img, 8, 2, Y[5])
    px(img, 9, 2, Y[4])
    px(img, 10, 2, Y[4])
    px(img, 11, 2, Y[3])
    px(img, 12, 2, Y[3])
    hline(img, 13, 14, 2, Y[0])

    px(img, 3, 3, Y[0])
    top_barrel_y3 = [Y[4], Y[5], Y[5], Y[5], Y[4], Y[4], Y[4], Y[3], Y[3], Y[3], Y[2]]
    for i, col in enumerate(top_barrel_y3):
        px(img, 4 + i, 3, col)

    # Circular front face of the round drum (y=4..13, x=3..14)
    # Outer drum silhouette outline
    vline(img, 3, 4, 10, Y[0])
    px(img, 4, 11, Y[0])
    px(img, 5, 12, Y[0])
    hline(img, 6, 12, 13, Y[0])
    px(img, 13, 12, Y[0])
    px(img, 14, 11, Y[0])

    # Fill circular drum front face with turned concentric rim & recessed center plate
    cx, cy = 8.8, 8.3
    for y in range(4, 13):
        for x in range(4, 15):
            # Respect rounded lower corners of drum
            if y == 11 and (x <= 4 or x >= 14):
                continue
            if y == 12 and (x <= 5 or x >= 13):
                continue

            dist = math.hypot(x - cx, y - cy)
            # Front-top circular rim ridge separating top plane from front disc
            if y == 4:
                if x == 4:
                    col = Y[3]
                elif 5 <= x <= 9:
                    col = Y[5]
                elif 10 <= x <= 12:
                    col = Y[4]
                else:
                    col = Y[3]
            elif dist >= 3.6:
                # Turned outer brass bezel ring
                if (x - cx) + (y - cy) < -0.5:
                    col = Y[5] if x <= 7 and y <= 6 else Y[4]
                elif (x - cx) + (y - cy) < 2.2:
                    col = Y[3]
                else:
                    col = Y[2] if y < 12 else Y[1]
            elif dist >= 2.7:
                # Crisp recessed groove inside the turned rim
                if (x - cx) + (y - cy) < 0:
                    col = Y[1]
                else:
                    col = Y[4] if (x >= 10 and y >= 9 and dist < 3.3) else Y[2]
            else:
                # Flat recessed circular drum plate
                if (x - cx) + (y - cy) < -0.8:
                    col = Y[3]
                elif (x - cx) + (y - cy) < 1.4:
                    col = Y[2]
                else:
                    col = Y[1]
            px(img, x, y, col)

    # Central forged brass boss / rivet on the drum face
    px(img, 9, 8, Y[5])
    px(img, 8, 8, Y[4])
    px(img, 9, 9, Y[1])
    px(img, 8, 9, Y[2])

    # 4. Square notch on top (x=15..18, y=3..6; y=2 left transparent for crisp notch step)
    # Back rim of square fipple window (y=3)
    hline(img, 15, 18, 3, Y[0])
    # Deep square window cavity visible on the 3/4 top plane (y=4..5)
    for ny in (4, 5):
        px(img, 15, ny, Y[0])
        px(img, 16, ny, W[0])
        px(img, 17, ny, W[0])
        px(img, 18, ny, Y[0])
    # Front lip of square notch (y=6)
    px(img, 15, 6, Y[2])
    px(img, 16, 6, Y[1])
    px(img, 17, 6, Y[1])
    px(img, 18, 6, Y[2])

    # Lower brass throat under the square notch connecting drum to mouthpiece (x=15..18, y=7..11)
    hline(img, 15, 18, 7, Y[4])
    hline(img, 15, 18, 8, Y[3])
    hline(img, 15, 18, 9, Y[2])
    hline(img, 15, 18, 10, Y[1])
    hline(img, 15, 18, 11, Y[0])

    # 5. Flattened mouthpiece at right end (x=19..30, y=3..12)
    # Sharp bevelled fipple blade edge at x=19 (catches bright top-left light)
    px(img, 19, 3, Y[0])
    px(img, 19, 4, Y[5])
    px(img, 19, 5, Y[5])
    px(img, 19, 6, Y[4])
    px(img, 19, 7, Y[5])
    px(img, 19, 8, Y[3])
    px(img, 19, 9, Y[2])
    px(img, 19, 10, Y[1])
    px(img, 19, 11, Y[0])

    # First broad section of flattened mouthpiece (x=20..24, y=3..11)
    for x in range(20, 25):
        px(img, x, 3, Y[0])                       # Back outline
        px(img, x, 4, Y[4])                       # 3/4 flat top plane (row 1)
        px(img, x, 5, Y[5] if x < 24 else Y[4])   # 3/4 flat top plane (row 2, bright sheen)
        px(img, x, 6, Y[4])                       # 3/4 flat top plane (row 3)
        px(img, x, 7, Y[5] if x < 23 else Y[4])   # Sharp front-top bevel edge
        px(img, x, 8, Y[3] if x < 22 else Y[2])   # Flattened front thickness face
        px(img, x, 9, Y[2] if x < 23 else Y[1])   # Flattened front thickness face
        px(img, x, 10, Y[1])                      # Lower shaded front edge
        px(img, x, 11, Y[0])                      # Bottom outline

    # Gently tapered flattened tip section (x=25..28, y=4..11) + bite-lip ridge (x=28..29, y=4..12)
    for x in range(25, 28):
        px(img, x, 4, Y[0])   # Back outline
        px(img, x, 5, Y[4])   # 3/4 flat top plane
        px(img, x, 6, Y[4])   # 3/4 flat top plane
        px(img, x, 7, Y[3])   # 3/4 flat top plane
        px(img, x, 8, Y[5] if x == 25 else Y[4])  # Front-top bevel edge
        px(img, x, 9, Y[2])   # Thin flattened front face
        px(img, x, 10, Y[1])  # Thin flattened front face
        px(img, x, 11, Y[0])  # Bottom outline

    # Forged bite-lip rim at the mouthpiece tip (x=28..29) + right end outline/slot (x=30)
    px(img, 28, 4, Y[0])
    px(img, 29, 4, Y[0])
    px(img, 28, 5, Y[5])
    px(img, 29, 5, Y[4])
    px(img, 28, 6, Y[5])
    px(img, 29, 6, Y[3])
    px(img, 28, 7, Y[4])
    px(img, 29, 7, Y[3])
    px(img, 28, 8, Y[4])
    px(img, 29, 8, Y[2])
    px(img, 28, 9, Y[2])
    px(img, 29, 9, W[0])  # Narrow dark airway slot hint at tip end
    px(img, 28, 10, Y[1])
    px(img, 29, 10, Y[1])
    px(img, 28, 11, Y[1])
    px(img, 29, 11, Y[0])
    px(img, 28, 12, Y[0])
    px(img, 29, 12, Y[0])
    vline(img, 30, 5, 11, Y[0])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image contains no opaque pixels")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-handcart-shaft-forks", (32, 32), draw_handcart_shaft_forks()),
        ("fa-copper-hip-flask-rack", (32, 32), draw_copper_hip_flask_rack()),
        ("fa-giants-brass-whistle", (32, 16), draw_giants_brass_whistle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()