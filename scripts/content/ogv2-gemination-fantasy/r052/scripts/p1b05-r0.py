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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def col(ramp, idx):
    return PAL[ramp][idx]


def pset(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        pset(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        pset(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            pset(img, x, y, color)


def bresenham(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        pset(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def draw_tilted_bookcase():
    """fa-library-tilted-bookcase: 32x48 px"""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    # Soft opaque ground contact shadow
    hline(img, 4, 27, 46, col("asphalt", 1))
    hline(img, 2, 29, 45, col("asphalt", 1))
    hline(img, 4, 27, 45, col("asphalt", 0))
    pset(img, 2, 44, col("asphalt", 1))
    pset(img, 29, 44, col("asphalt", 0))

    # Top 3/4 plane of rectangular oak bookcase (y=2..13, 12px tall ~27% of height)
    hline(img, 3, 28, 2, col("wood", 0))
    vline(img, 2, 3, 10, col("wood", 0))
    vline(img, 29, 3, 10, col("wood", 0))
    fill_rect(img, 3, 3, 28, 10, col("wood", 5))

    # Top-left highlight frame & right shade on top plane
    hline(img, 3, 26, 3, col("cedar", 5))
    vline(img, 3, 3, 10, col("cedar", 5))
    pset(img, 3, 3, col("cedar", 6))
    vline(img, 28, 3, 10, col("wood", 4))

    # Recessed top oak panel with grain
    hline(img, 5, 26, 5, col("wood", 3))
    vline(img, 5, 5, 9, col("wood", 3))
    fill_rect(img, 6, 6, 25, 9, col("wood", 5))
    hline(img, 7, 14, 6, col("wood", 6))
    hline(img, 15, 23, 7, col("wood", 4))
    hline(img, 10, 19, 8, col("wood", 6))
    hline(img, 18, 25, 9, col("wood", 4))
    hline(img, 5, 26, 9, col("wood", 6))
    vline(img, 26, 6, 9, col("wood", 6))

    # Overhanging front cornice molding (y=11..13, x=1..30)
    vline(img, 1, 11, 13, col("wood", 0))
    vline(img, 30, 11, 13, col("wood", 0))
    pset(img, 2, 10, col("wood", 0))
    pset(img, 29, 10, col("wood", 0))
    hline(img, 2, 24, 11, col("cedar", 5))
    hline(img, 25, 29, 11, col("wood", 6))
    pset(img, 2, 11, col("cedar", 6))
    hline(img, 2, 23, 12, col("wood", 5))
    hline(img, 24, 29, 12, col("wood", 4))
    hline(img, 2, 29, 13, col("wood", 2))
    pset(img, 1, 14, col("wood", 0))
    pset(img, 30, 14, col("wood", 0))

    # Main vertical frame pillars (x=2..5 and x=26..29, y=14..41)
    vline(img, 2, 14, 44, col("wood", 0))
    vline(img, 29, 14, 44, col("wood", 0))

    # Left pillar
    vline(img, 3, 14, 40, col("wood", 5))
    vline(img, 4, 14, 40, col("wood", 4))
    vline(img, 5, 14, 40, col("wood", 2))
    hline(img, 3, 5, 14, col("wood", 2))
    for gy in (19, 27, 35):
        pset(img, 4, gy, col("wood", 3))
        pset(img, 3, gy + 1, col("wood", 6))

    # Right pillar (inner left-facing bevel catches top-left light)
    vline(img, 26, 15, 40, col("wood", 4))
    vline(img, 27, 14, 40, col("wood", 4))
    vline(img, 28, 14, 40, col("wood", 3))
    hline(img, 26, 28, 14, col("wood", 2))
    for gy in (18, 25, 34):
        pset(img, 27, gy, col("wood", 3))
        pset(img, 28, gy + 1, col("wood", 2))

    # Recessed dark oak back wall inside cavity (x=6..25, y=14..40)
    fill_rect(img, 6, 14, 25, 40, col("darkwood", 2))
    hline(img, 6, 25, 14, col("darkwood", 0))
    hline(img, 6, 25, 15, col("darkwood", 1))
    vline(img, 6, 15, 40, col("darkwood", 1))
    for seam_x in (10, 15, 20):
        vline(img, seam_x, 15, 40, col("darkwood", 1))
        vline(img, seam_x + 1, 16, 40, col("darkwood", 3))

    # Base plinth and corner feet (y=41..45)
    hline(img, 3, 22, 41, col("wood", 5))
    hline(img, 23, 28, 41, col("wood", 4))
    pset(img, 3, 41, col("cedar", 5))
    hline(img, 3, 22, 42, col("wood", 4))
    hline(img, 23, 28, 42, col("wood", 3))
    hline(img, 3, 28, 43, col("wood", 2))
    hline(img, 9, 22, 44, col("wood", 0))

    # Left foot (x=2..8, y=43..45) & Right foot (x=23..29, y=43..45)
    fill_rect(img, 3, 43, 7, 44, col("wood", 3))
    vline(img, 3, 43, 44, col("wood", 4))
    vline(img, 8, 44, 45, col("wood", 0))
    hline(img, 2, 8, 45, col("wood", 0))

    fill_rect(img, 24, 43, 28, 44, col("wood", 2))
    vline(img, 28, 43, 44, col("wood", 1))
    vline(img, 23, 44, 45, col("wood", 0))
    hline(img, 23, 29, 45, col("wood", 0))

    # --- UPPER SHELF: tilts DOWN to the LEFT (high at x=25, low at x=6) ---
    def upper_shelf_y(x):
        return 26 - (x - 6) // 4

    for x in range(6, 26):
        sy = upper_shelf_y(x)
        top_c = col("cedar", 5) if x >= 19 else col("wood", 5)
        pset(img, x, sy, top_c)
        pset(img, x, sy + 1, col("wood", 4) if x < 21 else col("wood", 3))
        pset(img, x, sy + 2, col("wood", 0))
        pset(img, x, sy + 3, col("darkwood", 0))

    # Thick blue & ochre books leaning LEFT into low end of upper shelf (x=6..20)
    # Book U1: thick blue tome pressed into left wall (x=6..9, y=16..25)
    hline(img, 6, 9, 16, col("blue", 0))
    hline(img, 6, 8, 17, col("cream", 5))
    pset(img, 9, 17, col("blue", 0))
    for y in range(18, 26):
        pset(img, 6, y, col("blue", 4))
        pset(img, 7, y, col("blue", 3))
        pset(img, 8, y, col("blue", 2))
        pset(img, 9, y, col("blue", 0))
    for by in (19, 23):
        pset(img, 6, by, col("yellow", 4))
        pset(img, 7, by, col("yellow", 3))
        pset(img, 8, by, col("yellow", 2))

    # Book U2: thick ochre tome leaning left against U1 (x=10..13)
    for y in range(16, 25):
        dx = -1 if y <= 18 else 0
        bx = 10 + dx
        if y == 16:
            hline(img, bx, bx + 3, y, col("yellow", 0))
        elif y == 17:
            pset(img, bx, y, col("yellow", 0))
            pset(img, bx + 1, y, col("cream", 5))
            pset(img, bx + 2, y, col("cream", 4))
            pset(img, bx + 3, y, col("yellow", 0))
        else:
            pset(img, bx, y, col("yellow", 4))
            pset(img, bx + 1, y, col("yellow", 3))
            pset(img, bx + 2, y, col("yellow", 2))
            pset(img, bx + 3, y, col("yellow", 0))
            if y in (19, 22):
                pset(img, bx, y, col("orange", 3))
                pset(img, bx + 1, y, col("orange", 2))

    # Book U3: thick royal-blue tome leaning left (x=14..17)
    for y in range(15, 24):
        dx = -1 if y <= 18 else 0
        bx = 14 + dx
        if y == 15:
            hline(img, bx, bx + 3, y, col("navy", 0))
        elif y == 16:
            pset(img, bx, y, col("navy", 0))
            pset(img, bx + 1, y, col("cream", 5))
            pset(img, bx + 2, y, col("cream", 3))
            pset(img, bx + 3, y, col("navy", 0))
        else:
            pset(img, bx, y, col("blue", 4))
            pset(img, bx + 1, y, col("navy", 4))
            pset(img, bx + 2, y, col("navy", 2))
            pset(img, bx + 3, y, col("navy", 0))
            if y == 19:
                pset(img, bx, y, col("yellow", 4))
                pset(img, bx + 1, y, col("yellow", 3))

    # Book U4: thick ochre book leaning diagonally left onto U3 (x=17..21)
    for y in range(16, 23):
        dx = -2 if y <= 17 else (-1 if y <= 19 else 0)
        bx = 18 + dx
        if y == 16:
            hline(img, bx, bx + 3, y, col("yellow", 0))
        elif y == 17:
            pset(img, bx, y, col("yellow", 0))
            pset(img, bx + 1, y, col("cream", 5))
            pset(img, bx + 2, y, col("cream", 3))
            pset(img, bx + 3, y, col("yellow", 0))
        else:
            pset(img, bx, y, col("yellow", 4))
            pset(img, bx + 1, y, col("orange", 4))
            pset(img, bx + 2, y, col("orange", 2))
            pset(img, bx + 3, y, col("yellow", 0))

    # --- LOWER SHELF: tilts DOWN to the RIGHT (high at x=6, low at x=25) ---
    def lower_shelf_y(x):
        return 35 + (x - 6) // 4

    for x in range(6, 26):
        sy = lower_shelf_y(x)
        top_c = col("cedar", 5) if x <= 11 else col("wood", 5)
        pset(img, x, sy, top_c)
        if sy + 1 <= 40:
            pset(img, x, sy + 1, col("wood", 4) if x < 18 else col("wood", 3))
        if sy + 2 <= 40:
            pset(img, x, sy + 2, col("wood", 0))
        for wy in range(sy + 3, 41):
            pset(img, x, wy, col("darkwood", 0) if wy == sy + 3 else col("darkwood", 1))

    # Thick ochre & blue books leaning RIGHT into low end of lower shelf (x=10..25)
    # Book L1: thick ochre tome pressed into right wall (x=22..25, y=28..38)
    hline(img, 22, 25, 28, col("yellow", 0))
    pset(img, 22, 29, col("yellow", 0))
    pset(img, 23, 29, col("cream", 5))
    pset(img, 24, 29, col("cream", 4))
    pset(img, 25, 29, col("yellow", 1))
    for y in range(30, 39):
        pset(img, 22, y, col("yellow", 0))
        pset(img, 23, y, col("yellow", 4))
        pset(img, 24, y, col("yellow", 3))
        pset(img, 25, y, col("yellow", 2))
    for by in (32, 36):
        pset(img, 23, by, col("blue", 3))
        pset(img, 24, by, col("blue", 2))

    # Book L2: thick blue tome leaning right against L1 (x=18..21)
    for y in range(28, 38):
        dx = 1 if y <= 31 else 0
        bx = 18 + dx
        if y == 28:
            hline(img, bx, bx + 3, y, col("blue", 0))
        elif y == 29:
            pset(img, bx, y, col("blue", 0))
            pset(img, bx + 1, y, col("cream", 5))
            pset(img, bx + 2, y, col("cream", 3))
            pset(img, bx + 3, y, col("blue", 0))
        else:
            pset(img, bx, y, col("blue", 0))
            pset(img, bx + 1, y, col("blue", 4))
            pset(img, bx + 2, y, col("blue", 3))
            pset(img, bx + 3, y, col("blue", 2))
            if y in (32, 35):
                pset(img, bx + 1, y, col("yellow", 4))
                pset(img, bx + 2, y, col("yellow", 3))

    # Book L3: thick warm ochre tome leaning right (x=14..17)
    for y in range(28, 37):
        dx = 1 if y <= 31 else 0
        bx = 14 + dx
        if y == 28:
            hline(img, bx, bx + 3, y, col("yellow", 0))
        elif y == 29:
            pset(img, bx, y, col("yellow", 0))
            pset(img, bx + 1, y, col("cream", 5))
            pset(img, bx + 2, y, col("cream", 4))
            pset(img, bx + 3, y, col("yellow", 0))
        else:
            pset(img, bx, y, col("yellow", 0))
            pset(img, bx + 1, y, col("yellow", 4))
            pset(img, bx + 2, y, col("orange", 3))
            pset(img, bx + 3, y, col("yellow", 2))
            if y == 33:
                pset(img, bx + 1, y, col("orange", 2))
                pset(img, bx + 2, y, col("yellow", 1))

    # Book L4: thick blue tome leaning diagonally right onto L3 (x=10..15)
    for y in range(29, 36):
        dx = 2 if y <= 30 else (1 if y <= 32 else 0)
        bx = 10 + dx
        if y == 29:
            hline(img, bx, bx + 3, y, col("blue", 0))
        elif y == 30:
            pset(img, bx, y, col("blue", 0))
            pset(img, bx + 1, y, col("cream", 5))
            pset(img, bx + 2, y, col("cream", 4))
            pset(img, bx + 3, y, col("blue", 0))
        else:
            pset(img, bx, y, col("blue", 0))
            pset(img, bx + 1, y, col("blue", 5))
            pset(img, bx + 2, y, col("blue", 3))
            pset(img, bx + 3, y, col("blue", 2))

    return img


def draw_saddle_folio_bench():
    """fa-library-saddle-folio-bench: 48x32 px"""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    # Ground contact shadow (opaque dark ramp pixels)
    hline(img, 3, 44, 29, col("asphalt", 1))
    hline(img, 4, 11, 28, col("asphalt", 0))
    hline(img, 36, 43, 28, col("asphalt", 0))
    hline(img, 5, 10, 29, col("asphalt", 0))
    hline(img, 37, 42, 29, col("asphalt", 0))

    # Horizontal oak stretcher rail between trestle legs (x=9..38, y=23..25)
    hline(img, 9, 38, 23, col("wood", 4))
    hline(img, 12, 35, 23, col("wood", 1))  # cast shadow under hanging front cover
    hline(img, 9, 38, 24, col("wood", 3))
    hline(img, 13, 34, 24, col("wood", 2))
    hline(img, 9, 38, 25, col("wood", 0))

    # Left oak trestle leg & flared foot (x=4..10, y=18..28)
    vline(img, 5, 18, 25, col("wood", 0))
    vline(img, 6, 19, 25, col("wood", 5))
    vline(img, 7, 19, 25, col("wood", 4))
    vline(img, 8, 19, 25, col("wood", 3))
    vline(img, 9, 18, 22, col("wood", 0))
    hline(img, 6, 8, 19, col("wood", 1))
    pset(img, 7, 24, col("cedar", 5))  # mortise peg

    fill_rect(img, 5, 26, 9, 27, col("wood", 4))
    vline(img, 5, 26, 27, col("wood", 5))
    vline(img, 9, 26, 27, col("wood", 2))
    vline(img, 4, 26, 28, col("wood", 0))
    vline(img, 10, 26, 28, col("wood", 0))
    hline(img, 4, 10, 28, col("wood", 0))

    # Right oak trestle leg & flared foot (x=37..43, y=18..28)
    vline(img, 38, 18, 22, col("wood", 0))
    vline(img, 39, 19, 25, col("wood", 4))
    vline(img, 40, 19, 25, col("wood", 3))
    vline(img, 41, 19, 25, col("wood", 2))
    vline(img, 42, 18, 25, col("wood", 0))
    hline(img, 39, 41, 19, col("wood", 1))
    pset(img, 40, 24, col("wood", 5))  # mortise peg

    fill_rect(img, 38, 26, 42, 27, col("wood", 3))
    vline(img, 41, 26, 27, col("wood", 2))
    vline(img, 42, 26, 27, col("wood", 1))
    vline(img, 37, 26, 28, col("wood", 0))
    vline(img, 43, 26, 28, col("wood", 0))
    hline(img, 37, 43, 28, col("wood", 0))

    # Long oak bench with a distinctly rounded barrel/saddle ridge (x=2..45, y=6..18)
    # Arched end-profiles at x=2..4 and x=43..45 make the rounded ridge unmistakable
    row_spans = {
        6: (5, 42),
        7: (4, 43),
        8: (3, 44),
        9: (3, 44),
        10: (2, 45),
        11: (2, 45),
        12: (2, 45),
        13: (2, 45),
        14: (2, 45),
        15: (2, 45),
        16: (2, 45),
        17: (3, 44),
        18: (4, 43),
    }
    row_shades_left = {
        7: col("wood", 4),
        8: col("wood", 5),
        9: col("cedar", 5),   # rounded ridge crest highlight
        10: col("cedar", 5),  # rounded ridge crest highlight
        11: col("wood", 6),
        12: col("wood", 5),
        13: col("wood", 5),
        14: col("wood", 4),
        15: col("wood", 4),
        16: col("wood", 2),   # carved lower apron groove
        17: col("wood", 3),
    }
    row_shades_right = {
        7: col("wood", 3),
        8: col("wood", 4),
        9: col("wood", 6),
        10: col("wood", 6),
        11: col("wood", 5),
        12: col("wood", 4),
        13: col("wood", 4),
        14: col("wood", 3),
        15: col("wood", 3),
        16: col("wood", 1),
        17: col("wood", 2),
    }

    hline(img, 5, 42, 6, col("wood", 0))
    hline(img, 4, 43, 18, col("wood", 0))
    for y in range(7, 18):
        xL, xR = row_spans[y]
        for x in range(xL + 1, xR):
            c_fill = row_shades_left[y] if x < 34 else row_shades_right[y]
            pset(img, x, y, c_fill)
        pset(img, xL, y, col("wood", 0))
        pset(img, xR, y, col("wood", 0))

    # Bright specular wood grain along the rounded oak ridge & end-bolster arch seams
    hline(img, 5, 10, 9, col("cedar", 6))
    hline(img, 6, 11, 12, col("wood", 6))
    hline(img, 37, 41, 11, col("wood", 6))
    hline(img, 5, 9, 14, col("wood", 3))
    hline(img, 38, 42, 13, col("wood", 3))

    # Arched end-cap seams showing rounded saddle cross-section
    for y in range(8, 17):
        arch_dx = 1 if y in (8, 9, 16) else 0
        pset(img, 4 + arch_dx, y, col("wood", 3))
        pset(img, 42 - arch_dx, y, col("wood", 2))
        if y in range(10, 16):
            pset(img, 44, y, col("wood", 2))

    # Cast shadow of straddling folio onto the rounded oak bench
    for y in range(7, 18):
        pset(img, 11, y, col("wood", 2) if y > 10 else col("wood", 3))
        pset(img, 36, y, col("wood", 2) if y in (9, 10) else col("wood", 1))
        if y >= 11:
            pset(img, 37, y, col("wood", 2))

    # --- OPEN CREAM FOLIO STRADDLING THE ROUNDED RIDGE WITH RED COVER BOARDS ---
    # 1. Back/upper slope (y=3..9): red cover board & cream page sloping down far side
    hline(img, 14, 33, 3, col("red", 0))
    pset(img, 13, 4, col("red", 0))
    pset(img, 34, 4, col("red", 0))
    hline(img, 14, 26, 4, col("red", 3))
    hline(img, 27, 33, 4, col("red", 2))
    pset(img, 14, 4, col("yellow", 3))  # brass corner boss on back red board
    pset(img, 33, 4, col("yellow", 2))

    for y in range(5, 10):
        xL = 13 if y <= 6 else 12
        xR = 34 if y <= 6 else 35
        pset(img, xL, y, col("red", 0))
        pset(img, xR, y, col("red", 0))
        # Red cover board margins sloping down the back side
        for rx in range(xL + 1, 15):
            pset(img, rx, y, col("red", 4) if rx == xL + 1 else col("red", 3))
        for rx in range(33, xR):
            pset(img, rx, y, col("red", 2) if rx == 33 else col("red", 1))

    # Upper/back-sloping open cream folio page (x=15..32, y=5..9)
    hline(img, 15, 32, 5, col("red", 2))     # inner bevel of back red board
    hline(img, 15, 32, 6, col("cream", 2))   # foreshortened far page-block edge
    hline(img, 15, 32, 7, col("cream", 4))   # back-sloping cream parchment
    hline(img, 15, 32, 8, col("cream", 5))
    hline(img, 15, 28, 9, col("cream", 6))   # bright lit arch crest over ridge
    hline(img, 29, 32, 9, col("cream", 5))

    # Script lines & rubric accent on upper/back page
    hline(img, 17, 22, 7, col("cream", 2))
    hline(img, 25, 30, 7, col("cream", 2))
    pset(img, 17, 8, col("red", 3))
    hline(img, 19, 22, 8, col("cream", 3))
    hline(img, 25, 29, 8, col("cream", 3))

    # 2. Central gutter crease / binding straddling the rounded ridge (y=10)
    pset(img, 12, 10, col("red", 0))
    pset(img, 13, 10, col("yellow", 4))  # raised spine band hardware
    pset(img, 14, 10, col("red", 3))
    hline(img, 15, 32, 10, col("cream", 2))
    for sx in (17, 21, 26, 30):
        pset(img, sx, 10, col("cream", 0))  # binding stitches along gutter
    pset(img, 33, 10, col("red", 2))
    pset(img, 34, 10, col("yellow", 2))
    pset(img, 35, 10, col("red", 0))

    # 3. Front slope (y=11..22): red cover board & cream page sloping down front side
    vline(img, 12, 11, 21, col("red", 0))
    vline(img, 35, 11, 21, col("red", 0))
    hline(img, 13, 34, 22, col("red", 0))

    for y in range(11, 22):
        # Left & right red cover board borders sloping down the front
        pset(img, 13, y, col("red", 4) if y < 18 else col("red", 3))
        pset(img, 14, y, col("red", 3) if y < 19 else col("red", 2))
        pset(img, 33, y, col("red", 2))
        pset(img, 34, y, col("red", 1))

    # Lower band of front red cover board below page block (y=19..21)
    hline(img, 15, 32, 19, col("red", 1))
    hline(img, 15, 25, 20, col("red", 3))
    hline(img, 26, 32, 20, col("red", 2))
    hline(img, 15, 24, 21, col("red", 2))
    hline(img, 25, 32, 21, col("red", 1))
    # Brass corner bosses on front red cover board
    pset(img, 13, 20, col("yellow", 4))
    pset(img, 14, 21, col("yellow", 3))
    pset(img, 34, 20, col("yellow", 3))
    pset(img, 33, 21, col("yellow", 2))

    # Front-sloping open cream folio page & thick sheaf edge (x=15..32, y=11..18)
    hline(img, 15, 27, 11, col("cream", 6))
    hline(img, 28, 32, 11, col("cream", 5))
    for y in (12, 13, 14):
        hline(img, 15, 28, y, col("cream", 5))
        hline(img, 29, 32, y, col("cream", 4))
    for y in (15, 16):
        hline(img, 15, 28, y, col("cream", 4))
        hline(img, 29, 32, y, col("cream", 3))
    hline(img, 15, 27, 17, col("cream", 3))
    hline(img, 28, 32, 17, col("cream", 2))
    # Thick layered page sheaf edge at y=18
    hline(img, 15, 32, 18, col("cream", 1))
    for px_x in range(16, 32, 2):
        pset(img, px_x, 18, col("cream", 2))

    # Illuminated miniature & two-column folio text on front-sloping cream page
    fill_rect(img, 17, 12, 19, 14, col("blue", 3))
    pset(img, 17, 12, col("yellow", 4))
    pset(img, 18, 13, col("red", 3))
    hline(img, 20, 22, 12, col("cream", 2))
    hline(img, 20, 22, 14, col("cream", 2))
    hline(img, 17, 22, 16, col("cream", 1))

    hline(img, 25, 30, 12, col("cream", 2))
    hline(img, 25, 29, 14, col("cream", 2))
    hline(img, 25, 30, 16, col("cream", 1))
    vline(img, 23, 11, 17, col("cream", 3))  # subtle page column divider

    return img


def draw_bellows_bookcase():
    """fa-library-bellows-bookcase: 32x32 px"""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    # Soft opaque ground contact shadow
    hline(img, 6, 25, 30, col("asphalt", 1))
    hline(img, 4, 27, 29, col("asphalt", 1))
    hline(img, 6, 25, 29, col("asphalt", 0))

    # Rear burgundy collar behind folders (y=3..5, x=6..25)
    hline(img, 6, 25, 3, col("maple", 0))
    hline(img, 6, 25, 4, col("maple", 2))

    # --- DEEP ACCORDION PLEATS (Left gusset x=2..6, Right gusset x=25..29) ---
    # 1. Side bellows vertical/fanning ribs & deep accordion valleys (y=6..27)
    for y in range(6, 28):
        # Taper slightly inward near base (y>=21) so bag visibly spreads open upward
        taper = 0 if y < 19 else (1 if y < 23 else 2)

        # Left accordion side (lit from top-left)
        lx0 = 2 + taper
        if y <= 24:
            pset(img, lx0, y, col("maple", 0))
            pset(img, lx0 + 1, y, col("maple", 4) if y < 16 else col("maple", 3))
            pset(img, lx0 + 2, y, col("maple", 0) if y % 2 == 0 else col("maple", 1))
        if y >= 9 and y <= 26:
            mx = min(5, 3 + (1 if y >= 17 else 0) + (1 if y >= 22 else 0))
            pset(img, mx - 1, y, col("maple", 0))
            pset(img, mx, y, col("brick", 5) if y < 16 else col("maple", 4))
            if mx + 1 <= 6:
                pset(img, mx + 1, y, col("maple", 1))
        if y >= 13:
            pset(img, 5, y, col("maple", 0) if y < 25 else col("maple", 0))
            pset(img, 6, y, col("maple", 4) if y < 22 else col("maple", 3))

        # Right accordion side (shaded away from top-left light)
        rx0 = 29 - taper
        if y <= 24:
            pset(img, rx0, y, col("maple", 0))
            pset(img, rx0 - 1, y, col("maple", 2) if y < 16 else col("maple", 1))
            pset(img, rx0 - 2, y, col("maple", 0))
        if y >= 9 and y <= 26:
            mx_r = max(26, 28 - (1 if y >= 17 else 0) - (1 if y >= 22 else 0))
            pset(img, mx_r + 1, y, col("maple", 0))
            pset(img, mx_r, y, col("rooftile", 2) if y < 16 else col("maple", 2))
            if mx_r - 1 >= 25:
                pset(img, mx_r - 1, y, col("maple", 0))
        if y >= 13:
            pset(img, 26, y, col("maple", 0))
            pset(img, 25, y, col("maple", 2) if y < 22 else col("maple", 1))

    # Crisp sawtooth zig-zag accordion top gussets (3 deep bellows folds y=4..15)
    # Left 3/4 zig-zag top edges:
    # Pleat 1 (y=4..8)
    bresenham(img, 6, 4, 2, 6, col("maple", 0))
    bresenham(img, 6, 5, 3, 6, col("maple", 4))
    bresenham(img, 2, 7, 6, 8, col("maple", 1))
    pset(img, 2, 6, col("maple", 0))
    pset(img, 3, 7, col("maple", 4))
    pset(img, 5, 8, col("maple", 0))
    # Pleat 2 (y=8..12)
    bresenham(img, 5, 8, 2, 10, col("maple", 0))
    bresenham(img, 6, 9, 3, 10, col("brick", 5))
    bresenham(img, 2, 11, 6, 12, col("maple", 1))
    pset(img, 3, 11, col("maple", 4))
    pset(img, 5, 12, col("maple", 0))
    # Pleat 3 (y=12..15)
    bresenham(img, 5, 12, 3, 14, col("maple", 0))
    bresenham(img, 6, 13, 4, 14, col("brick", 5))
    bresenham(img, 3, 15, 6, 15, col("maple", 2))
    pset(img, 3, 15, col("maple", 0))

    # Right 3/4 zig-zag top edges:
    # Pleat 1 (y=4..8)
    bresenham(img, 25, 4, 29, 6, col("maple", 0))
    bresenham(img, 25, 5, 28, 6, col("maple", 3))
    bresenham(img, 29, 7, 25, 8, col("maple", 1))
    pset(img, 28, 7, col("rooftile", 2))
    pset(img, 26, 8, col("maple", 0))
    # Pleat 2 (y=8..12)
    bresenham(img, 26, 8, 29, 10, col("maple", 0))
    bresenham(img, 25, 9, 28, 10, col("maple", 3))
    bresenham(img, 29, 11, 25, 12, col("maple", 1))
    pset(img, 28, 11, col("rooftile", 2))
    pset(img, 26, 12, col("maple", 0))
    # Pleat 3 (y=12..15)
    bresenham(img, 26, 12, 28, 14, col("maple", 0))
    bresenham(img, 25, 13, 27, 14, col("maple", 3))
    bresenham(img, 28, 15, 25, 15, col("maple", 1))
    pset(img, 28, 15, col("maple", 0))

    # Explicit vertical accordion pleat channels down both side gussets for crisp 1x read
    for y in range(15, 25):
        # Left 3-pleat vertical ribs (x=2..6)
        if y <= 21:
            pset(img, 2, y, col("maple", 0))
            pset(img, 3, y, col("maple", 3))
            pset(img, 4, y, col("maple", 0))
            pset(img, 5, y, col("maple", 4))
            pset(img, 6, y, col("maple", 1))
            # Right 3-pleat vertical ribs (x=25..29)
            pset(img, 29, y, col("maple", 0))
            pset(img, 28, y, col("maple", 2))
            pset(img, 27, y, col("maple", 0))
            pset(img, 26, y, col("rooftile", 2))
            pset(img, 25, y, col("maple", 0))
        else:
            pset(img, 3, y, col("maple", 0))
            pset(img, 4, y, col("maple", 3))
            pset(img, 5, y, col("maple", 0))
            pset(img, 6, y, col("maple", 3))
            pset(img, 28, y, col("maple", 0))
            pset(img, 27, y, col("maple", 2))
            pset(img, 26, y, col("maple", 0))
            pset(img, 25, y, col("maple", 1))

    # --- THREE BROAD CREAM FOLDERS PROJECTING ABOVE LOW FRONT FLAP (x=7..24) ---
    # Folder 1 (Back broad cream folder, left tab x=8..13, y=1..6)
    hline(img, 8, 13, 1, col("cream", 0))
    pset(img, 7, 2, col("cream", 0))
    hline(img, 8, 13, 2, col("cream", 6))
    hline(img, 14, 24, 2, col("cream", 0))
    vline(img, 7, 3, 6, col("cream", 0))
    vline(img, 24, 3, 6, col("cream", 0))
    hline(img, 8, 20, 3, col("cream", 6))
    hline(img, 21, 23, 3, col("cream", 5))
    hline(img, 8, 20, 4, col("cream", 5))
    hline(img, 21, 23, 4, col("cream", 4))
    hline(img, 9, 12, 3, col("cream", 2))  # index tab mark
    hline(img, 8, 23, 5, col("cream", 3))

    # Internal burgundy accordion divider 1 (y=6)
    hline(img, 6, 25, 6, col("maple", 1))

    # Folder 2 (Middle broad cream folder, center tab x=13..18, y=5..10)
    hline(img, 13, 18, 5, col("cream", 0))
    hline(img, 8, 12, 6, col("cream", 0))
    hline(img, 13, 18, 6, col("cream", 6))
    hline(img, 19, 23, 6, col("cream", 0))
    pset(img, 7, 6, col("cream", 0))
    pset(img, 24, 6, col("cream", 0))
    vline(img, 7, 7, 10, col("cream", 0))
    vline(img, 24, 7, 10, col("cream", 0))
    hline(img, 8, 20, 7, col("cream", 6))
    hline(img, 21, 23, 7, col("cream", 5))
    hline(img, 14, 17, 7, col("cream", 2))  # index tab mark
    hline(img, 8, 20, 8, col("cream", 5))
    hline(img, 21, 23, 8, col("cream", 4))
    hline(img, 8, 23, 9, col("cream", 3))

    # Internal burgundy accordion divider 2 (y=10)
    hline(img, 6, 25, 10, col("maple", 1))

    # Folder 3 (Front broad cream folder, right tab x=18..23, y=9..15)
    hline(img, 18, 23, 9, col("cream", 0))
    hline(img, 8, 17, 10, col("cream", 0))
    hline(img, 18, 23, 10, col("cream", 6))
    pset(img, 7, 10, col("cream", 0))
    pset(img, 24, 10, col("cream", 0))
    vline(img, 7, 11, 15, col("cream", 0))
    vline(img, 24, 11, 15, col("cream", 0))
    hline(img, 8, 19, 11, col("cream", 6))
    hline(img, 20, 23, 11, col("cream", 5))
    hline(img, 19, 22, 11, col("cream", 2))  # index tab mark
    hline(img, 8, 19, 12, col("cream", 5))
    hline(img, 20, 23, 12, col("cream", 4))
    hline(img, 8, 18, 13, col("cream", 5))
    hline(img, 19, 23, 13, col("cream", 4))
    hline(img, 10, 16, 13, col("cream", 2))  # printed folder header line
    hline(img, 8, 18, 14, col("cream", 4))
    hline(img, 19, 23, 14, col("cream", 3))
    hline(img, 8, 18, 15, col("cream", 3))
    hline(img, 19, 23, 15, col("cream", 2))

    # --- LOW BURGUNDY FRONT FLAP & LOWER DOCUMENT BAG BODY (x=6..25, y=16..28) ---
    vline(img, 6, 16, 27, col("maple", 0))
    vline(img, 25, 16, 27, col("maple", 0))
    pset(img, 5, 25, col("maple", 0))
    pset(img, 26, 25, col("maple", 0))
    hline(img, 6, 25, 28, col("maple", 0))

    # Crisp dark rim & lit leather piping along top of low front flap (y=16..17)
    hline(img, 7, 24, 16, col("maple", 0))
    hline(img, 7, 17, 17, col("brick", 5))
    hline(img, 18, 24, 17, col("maple", 4))

    # Low front flap panel (y=18..22) with central tongue & brass clasp
    for y in range(18, 22):
        hline(img, 7, 17, y, col("maple", 3))
        hline(img, 18, 24, y, col("rooftile", 2))
        pset(img, 7, y, col("maple", 4))
        pset(img, 24, y, col("maple", 2))

    # Subtle leather saddle-stitching along low front flap
    for sx in (9, 12, 15, 19, 22):
        pset(img, sx, 18, col("brick", 4))

    # Lower pocket body below the shaped low front flap (y=22..27)
    for y in range(22, 28):
        hline(img, 7, 17, y, col("maple", 2) if y < 26 else col("maple", 1))
        hline(img, 18, 24, y, col("maple", 1) if y < 26 else col("rooftile", 1))
        pset(img, 7, y, col("maple", 3) if y < 26 else col("maple", 2))

    # Shaped bottom lip of low front flap & cast shadow onto lower bag face
    hline(img, 7, 9, 21, col("maple", 2))
    hline(img, 22, 24, 21, col("maple", 1))
    hline(img, 7, 9, 22, col("maple", 0))
    hline(img, 22, 24, 22, col("maple", 0))
    hline(img, 10, 21, 22, col("maple", 2))
    hline(img, 10, 13, 23, col("maple", 0))
    hline(img, 18, 21, 23, col("maple", 0))
    hline(img, 14, 17, 23, col("maple", 3))  # central clasp tongue
    hline(img, 14, 17, 24, col("maple", 0))

    # Brass turn-lock clasp on the low front flap
    pset(img, 15, 21, col("yellow", 5))
    pset(img, 16, 21, col("yellow", 3))
    pset(img, 15, 22, col("yellow", 4))
    pset(img, 16, 22, col("yellow", 2))

    # Reinforced bottom leather corners
    fill_rect(img, 7, 26, 8, 27, col("maple", 3))
    fill_rect(img, 23, 26, 24, 27, col("maple", 2))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise RuntimeError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise RuntimeError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise RuntimeError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise RuntimeError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-tilted-bookcase", (32, 48), draw_tilted_bookcase()),
        ("fa-library-saddle-folio-bench", (48, 32), draw_saddle_folio_bench()),
        ("fa-library-bellows-bookcase", (32, 32), draw_bellows_bookcase()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()