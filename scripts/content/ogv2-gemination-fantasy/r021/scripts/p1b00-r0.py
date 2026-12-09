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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE = {
    ramp: [hex_to_rgb(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}

ALLOWED_RGB = {rgb for colors in PALETTE.values() for rgb in colors}


def col(ramp, idx):
    r, g, b = PALETTE[ramp][idx]
    return (r, g, b, 255)


def put(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hline(px, w, h, x0, x1, y, color):
    if 0 <= y < h:
        xa = max(0, min(x0, x1))
        xb = min(w - 1, max(x0, x1))
        for x in range(xa, xb + 1):
            px[x, y] = color


def vline(px, w, h, x, y0, y1, color):
    if 0 <= x < w:
        ya = max(0, min(y0, y1))
        yb = min(h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            px[x, y] = color


def fill_rect(px, w, h, x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(h - 1, y1) + 1):
        for x in range(max(0, x0), min(w - 1, x1) + 1):
            px[x, y] = color


def draw_linen_press():
    """fa-palace-linen-press: 32x48 px heavy oak linen press in 3/4 top-down view."""
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadow (opaque dark ramp shades)
    draw.rectangle([2, 45, 29, 45], fill=col("asphalt", 1))
    draw.rectangle([4, 46, 27, 46], fill=col("asphalt", 1))
    draw.rectangle([3, 44, 28, 45], fill=col("asphalt", 0))
    hline(px, w, h, 7, 24, 46, col("asphalt", 0))

    # 2. Square oak crown: visible 3/4 top plane (y=1..10) + front cornice & beam (y=10..15)
    # Top surface (x=3..28, y=1..9)
    hline(px, w, h, 3, 28, 1, col("wood", 0))
    vline(px, w, h, 3, 1, 9, col("wood", 0))
    vline(px, w, h, 28, 1, 9, col("wood", 0))

    # Mitered oak top frame
    fill_rect(px, w, h, 4, 2, 27, 9, col("wood", 4))
    hline(px, w, h, 4, 15, 2, col("wood", 5))
    hline(px, w, h, 4, 8, 2, col("cedar", 5))
    hline(px, w, h, 16, 27, 2, col("wood", 4))
    vline(px, w, h, 4, 2, 9, col("wood", 6))
    vline(px, w, h, 4, 2, 5, col("cedar", 5))
    vline(px, w, h, 5, 3, 8, col("wood", 5))
    vline(px, w, h, 26, 3, 8, col("wood", 4))
    vline(px, w, h, 27, 2, 9, col("wood", 3))
    hline(px, w, h, 4, 12, 9, col("cedar", 5))
    hline(px, w, h, 13, 21, 9, col("wood", 6))
    hline(px, w, h, 22, 27, 9, col("wood", 5))

    # Recessed oak top panel inside square crown
    fill_rect(px, w, h, 6, 3, 25, 8, col("wood", 4))
    hline(px, w, h, 6, 25, 3, col("wood", 2))
    vline(px, w, h, 6, 3, 8, col("wood", 3))
    hline(px, w, h, 8, 11, 5, col("wood", 5))
    hline(px, w, h, 20, 23, 7, col("wood", 5))
    hline(px, w, h, 7, 10, 7, col("wood", 3))
    hline(px, w, h, 20, 24, 5, col("wood", 3))

    # Central raised screw-nut cap on top of square crown
    fill_rect(px, w, h, 12, 4, 19, 7, col("wood", 4))
    hline(px, w, h, 12, 18, 4, col("wood", 6))
    put(px, w, h, 12, 4, col("cedar", 5))
    put(px, w, h, 13, 4, col("cedar", 5))
    vline(px, w, h, 12, 4, 6, col("wood", 5))
    hline(px, w, h, 12, 19, 7, col("wood", 1))
    vline(px, w, h, 19, 4, 7, col("wood", 1))
    put(px, w, h, 15, 5, col("wood", 6))
    put(px, w, h, 16, 5, col("wood", 5))
    put(px, w, h, 15, 6, col("wood", 3))
    put(px, w, h, 16, 6, col("wood", 2))

    # Overhanging front cornice (y=10..12) and heavy crown architrave (y=13..15)
    hline(px, w, h, 2, 29, 10, col("wood", 5))
    hline(px, w, h, 3, 12, 10, col("cedar", 5))
    hline(px, w, h, 13, 20, 10, col("wood", 6))
    hline(px, w, h, 21, 28, 10, col("wood", 4))
    put(px, w, h, 2, 10, col("wood", 0))
    put(px, w, h, 29, 10, col("wood", 0))

    hline(px, w, h, 2, 29, 11, col("wood", 4))
    hline(px, w, h, 3, 14, 11, col("wood", 5))
    hline(px, w, h, 21, 28, 11, col("wood", 3))
    put(px, w, h, 2, 11, col("wood", 0))
    put(px, w, h, 29, 11, col("wood", 0))

    hline(px, w, h, 3, 28, 12, col("wood", 1))
    put(px, w, h, 3, 12, col("wood", 0))
    put(px, w, h, 28, 12, col("wood", 0))

    for ry in (13, 14):
        put(px, w, h, 3, ry, col("wood", 0))
        hline(px, w, h, 4, 10, ry, col("wood", 5 if ry == 13 else 4))
        hline(px, w, h, 11, 20, ry, col("wood", 4 if ry == 13 else 3))
        hline(px, w, h, 21, 27, ry, col("wood", 3 if ry == 13 else 2))
        put(px, w, h, 28, ry, col("wood", 0))
    # Oak joinery pegs on crown beam
    put(px, w, h, 6, 13, col("wood", 6))
    put(px, w, h, 6, 14, col("wood", 2))
    put(px, w, h, 25, 13, col("wood", 4))
    put(px, w, h, 25, 14, col("wood", 1))
    hline(px, w, h, 3, 28, 15, col("wood", 0))

    # 3. Heavy vertical side posts (y=16..32) + recessed inner 3D depth cheeks
    for y in range(16, 33):
        # Left post (x=3..6 front face, x=7..8 inner side face)
        put(px, w, h, 3, y, col("wood", 0))
        if y == 16:
            put(px, w, h, 4, y, col("wood", 3))
            put(px, w, h, 5, y, col("wood", 2))
            put(px, w, h, 6, y, col("wood", 1))
        else:
            put(px, w, h, 4, y, col("wood", 6 if y < 27 else 5))
            put(px, w, h, 5, y, col("wood", 5 if y < 28 else 4))
            put(px, w, h, 6, y, col("wood", 3))
        if y <= 21:
            put(px, w, h, 7, y, col("wood", 1))
            put(px, w, h, 8, y, col("wood", 0))

        # Right post (x=23..24 inner side face catching top-left light, x=25..28 front face)
        if y <= 21:
            put(px, w, h, 23, y, col("wood", 0))
            put(px, w, h, 24, y, col("wood", 3 if y > 16 else 1))
        if y == 16:
            put(px, w, h, 25, y, col("wood", 2))
            put(px, w, h, 26, y, col("wood", 1))
            put(px, w, h, 27, y, col("wood", 1))
        else:
            put(px, w, h, 25, y, col("wood", 4))
            put(px, w, h, 26, y, col("wood", 3))
            put(px, w, h, 27, y, col("wood", 2 if y < 28 else 1))
        put(px, w, h, 28, y, col("wood", 0))

    # Subtle oak woodgrain ticks on side posts
    for gy in (19, 24, 29):
        put(px, w, h, 5, gy, col("wood", 4))
        put(px, w, h, 26, gy + 1, col("wood", 2))

    # 4. Broad wooden screw beneath crown (y=16..22, x=11..20 helical threads)
    screw_rows = {
        16: (12, [0, 3, 2, 1, 2, 3, 2, 0]),
        17: (11, [0, "c5", 6, 5, 4, 2, 1, 1, 0]),
        18: (12, [0, 2, 4, "c5", 6, 5, 3, 2, 0]),
        19: (11, [0, "c5", 6, 5, 4, 2, 1, 1, 0]),
        20: (12, [0, 2, 4, "c5", 6, 5, 3, 2, 0]),
    }
    for sy, (sx0, shades) in screw_rows.items():
        for dx, sh in enumerate(shades):
            c = col("cedar", 5) if sh == "c5" else col("wood", sh)
            put(px, w, h, sx0 + dx, sy, c)

    # Stout screw thrust collar meeting the platen (y=21..22, x=12..19)
    collar_21 = [0, 5, 6, 1, 0, 4, 2, 0]  # central turning-bar socket at x=15..16
    collar_22 = [1, 4, 5, 4, 3, 3, 2, 1]
    for dx, sh in enumerate(collar_21):
        put(px, w, h, 12 + dx, 21, col("wood", sh))
    for dx, sh in enumerate(collar_22):
        put(px, w, h, 12 + dx, 22, col("wood", sh))

    # 5. Flat platen (x=7..24, y=22..25) showing 3/4 top surface + front edge
    hline(px, w, h, 7, 11, 22, col("wood", 0))
    hline(px, w, h, 20, 24, 22, col("wood", 0))

    put(px, w, h, 7, 23, col("wood", 2))
    hline(px, w, h, 8, 13, 23, col("cedar", 5))
    hline(px, w, h, 14, 19, 23, col("wood", 6))
    hline(px, w, h, 20, 23, 23, col("wood", 5))
    put(px, w, h, 24, 23, col("wood", 2))

    put(px, w, h, 7, 24, col("wood", 1))
    hline(px, w, h, 8, 13, 24, col("wood", 5))
    hline(px, w, h, 14, 19, 24, col("wood", 4))
    hline(px, w, h, 20, 23, 24, col("wood", 3))
    put(px, w, h, 24, 24, col("wood", 1))

    hline(px, w, h, 7, 24, 25, col("wood", 0))

    # 6. Thick stack of ivory sheets (x=7..24, y=26..33) compressed under platen
    # Row 26: platen overhang shadow on top ivory sheet
    put(px, w, h, 7, 26, col("cream", 0))
    hline(px, w, h, 8, 13, 26, col("cream", 3))
    hline(px, w, h, 14, 19, 26, col("cream", 2))
    hline(px, w, h, 20, 23, 26, col("cream", 1))
    put(px, w, h, 24, 26, col("cream", 0))

    # Row 27: upper folded ivory bundle highlight
    put(px, w, h, 7, 27, col("cream", 0))
    hline(px, w, h, 8, 10, 27, col("white", 6))
    hline(px, w, h, 11, 16, 27, col("cream", 6))
    hline(px, w, h, 17, 20, 27, col("cream", 5))
    hline(px, w, h, 21, 23, 27, col("cream", 4))
    put(px, w, h, 24, 27, col("cream", 0))

    # Row 28: folded layer crease 1
    put(px, w, h, 7, 28, col("cream", 0))
    put(px, w, h, 8, 28, col("cream", 5))
    hline(px, w, h, 9, 15, 28, col("cream", 2))
    hline(px, w, h, 16, 18, 28, col("cream", 4))
    hline(px, w, h, 19, 23, 28, col("cream", 1))
    put(px, w, h, 24, 28, col("cream", 0))

    # Row 29: middle folded ivory bundle highlight
    put(px, w, h, 7, 29, col("cream", 0))
    hline(px, w, h, 8, 11, 29, col("white", 6))
    hline(px, w, h, 12, 17, 29, col("cream", 6))
    hline(px, w, h, 18, 21, 29, col("cream", 5))
    hline(px, w, h, 22, 23, 29, col("cream", 3))
    put(px, w, h, 24, 29, col("cream", 0))

    # Row 30: folded layer crease 2
    put(px, w, h, 7, 30, col("cream", 0))
    hline(px, w, h, 8, 10, 30, col("cream", 3))
    hline(px, w, h, 11, 19, 30, col("cream", 2))
    hline(px, w, h, 20, 21, 30, col("cream", 3))
    hline(px, w, h, 22, 23, 30, col("cream", 1))
    put(px, w, h, 24, 30, col("cream", 0))

    # Row 31: lower folded ivory bundle highlight
    put(px, w, h, 7, 31, col("cream", 0))
    hline(px, w, h, 8, 12, 31, col("cream", 6))
    hline(px, w, h, 13, 18, 31, col("cream", 5))
    hline(px, w, h, 19, 21, 31, col("cream", 4))
    hline(px, w, h, 22, 23, 31, col("cream", 3))
    put(px, w, h, 24, 31, col("cream", 0))

    # Row 32: tucked bottom fold of ivory stack on press bed
    put(px, w, h, 7, 32, col("wood", 5))
    put(px, w, h, 8, 32, col("cream", 0))
    hline(px, w, h, 9, 15, 32, col("cream", 4))
    hline(px, w, h, 16, 20, 32, col("cream", 3))
    hline(px, w, h, 21, 22, 32, col("cream", 2))
    put(px, w, h, 23, 32, col("cream", 0))
    put(px, w, h, 24, 32, col("wood", 4))

    # 7. Press bed 3/4 top ledge (y=33..35)
    put(px, w, h, 3, 33, col("wood", 0))
    hline(px, w, h, 4, 7, 33, col("wood", 5))
    hline(px, w, h, 8, 23, 33, col("cream", 0))
    hline(px, w, h, 24, 27, 33, col("wood", 4))
    put(px, w, h, 28, 33, col("wood", 0))

    put(px, w, h, 2, 34, col("wood", 0))
    hline(px, w, h, 3, 11, 34, col("cedar", 5))
    hline(px, w, h, 12, 20, 34, col("wood", 6))
    hline(px, w, h, 21, 28, 34, col("wood", 4))
    put(px, w, h, 29, 34, col("wood", 0))

    put(px, w, h, 3, 35, col("wood", 0))
    hline(px, w, h, 4, 27, 35, col("wood", 1))
    put(px, w, h, 28, 35, col("wood", 0))

    # 8. Lower drawer cabinet (y=36..45)
    for y in range(36, 42):
        put(px, w, h, 3, y, col("wood", 0))
        put(px, w, h, 4, y, col("wood", 5))
        put(px, w, h, 5, y, col("wood", 4))
        put(px, w, h, 26, y, col("wood", 3))
        put(px, w, h, 27, y, col("wood", 2))
        put(px, w, h, 28, y, col("wood", 0))

    # Inset lower drawer (x=6..25, y=36..41)
    hline(px, w, h, 6, 25, 36, col("wood", 0))
    hline(px, w, h, 6, 25, 41, col("wood", 0))
    vline(px, w, h, 6, 36, 41, col("wood", 0))
    vline(px, w, h, 25, 36, 41, col("wood", 0))

    fill_rect(px, w, h, 7, 37, 15, 39, col("wood", 4))
    fill_rect(px, w, h, 16, 37, 24, 39, col("wood", 3))
    hline(px, w, h, 7, 15, 37, col("wood", 6))
    hline(px, w, h, 16, 24, 37, col("wood", 5))
    vline(px, w, h, 7, 37, 40, col("wood", 5))
    vline(px, w, h, 24, 37, 40, col("wood", 2))
    hline(px, w, h, 8, 23, 40, col("wood", 2))

    # Subtle drawer oak grain
    hline(px, w, h, 13, 17, 39, col("wood", 4))
    hline(px, w, h, 14, 18, 38, col("wood", 3))

    # Two brass drawer pulls
    for kx in (10, 20):
        put(px, w, h, kx, 38, col("yellow", 5))
        put(px, w, h, kx + 1, 38, col("yellow", 3))
        put(px, w, h, kx, 39, col("yellow", 2))
        put(px, w, h, kx + 1, 39, col("wood", 0))

    # Lower rail & sturdy corner feet (y=42..45)
    put(px, w, h, 3, 42, col("wood", 0))
    hline(px, w, h, 4, 14, 42, col("wood", 4))
    hline(px, w, h, 15, 27, 42, col("wood", 2))
    put(px, w, h, 28, 42, col("wood", 0))

    # Carved apron arch
    hline(px, w, h, 8, 23, 43, col("wood", 0))

    for fy in (43, 44):
        # Left foot
        put(px, w, h, 3, fy, col("wood", 0))
        put(px, w, h, 4, fy, col("wood", 5))
        put(px, w, h, 5, fy, col("wood", 4))
        put(px, w, h, 6, fy, col("wood", 3))
        put(px, w, h, 7, fy, col("wood", 0))
        # Right foot
        put(px, w, h, 24, fy, col("wood", 0))
        put(px, w, h, 25, fy, col("wood", 3))
        put(px, w, h, 26, fy, col("wood", 2))
        put(px, w, h, 27, fy, col("wood", 1))
        put(px, w, h, 28, fy, col("wood", 0))

    hline(px, w, h, 3, 7, 45, col("wood", 0))
    hline(px, w, h, 24, 28, 45, col("wood", 0))

    return img


def draw_court_bath():
    """fa-court-bath: 48x32 px oval bronze bath on four flared brass feet."""
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Oval floor contact shadow under bath and all four feet
    for y in range(22, 31):
        for x in range(2, 46):
            dx = (x - 23.5) / 20.5
            dy = (y - 26.5) / 3.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                px[x, y] = col("asphalt", 0 if d2 <= 0.62 else 1)

    # Extra shadow pads directly under the four flared feet
    hline(px, w, h, 2, 6, 24, col("asphalt", 0))
    hline(px, w, h, 41, 45, 24, col("asphalt", 0))
    hline(px, w, h, 8, 15, 29, col("asphalt", 0))
    hline(px, w, h, 9, 14, 30, col("asphalt", 1))
    hline(px, w, h, 32, 39, 29, col("asphalt", 0))
    hline(px, w, h, 33, 38, 30, col("asphalt", 1))

    # 2. Rear two flared brass feet peeking out at left & right flanks in 3/4 view
    rear_left = [
        (5, 19, 0), (6, 19, 0),
        (4, 20, 0), (5, 20, 4), (6, 20, 3),
        (3, 21, 0), (4, 21, 5), (5, 21, 4), (6, 21, 2),
        (2, 22, 0), (3, 22, 5), (4, 22, 4), (5, 22, 3), (6, 22, 0),
        (2, 23, 0), (3, 23, 3), (4, 23, 2), (5, 23, 0),
        (2, 24, 0), (3, 24, 0), (4, 24, 0),
    ]
    for rx, ry, sh in rear_left:
        put(px, w, h, rx, ry, col("yellow", sh))
        # Mirror rear-right flared brass foot with slightly darker right-side lighting
        rsh = max(0, sh - 1) if sh >= 2 else sh
        put(px, w, h, 47 - rx, ry, col("yellow", rsh))

    # Precompute oval tub curves across x = 3..44
    y_back = {}
    y_front = {}
    y_bot = {}
    for x in range(3, 45):
        u = (x - 23.5) / 20.5
        # High curved back rising to y=2 at center, curving down to y=11 at ends
        y_back[x] = int(round(2.0 + 9.0 * (u * u)))
        # Rolled rim dipping low across the front to y=17 at center
        y_front[x] = int(round(17.0 - 6.0 * (u * u)))
        # Rounded bronze belly bottom curving down to y=26 across center
        y_bot[x] = int(round(26.0 - 9.5 * (abs(u) ** 2.2)))

    # 3. High curved back rim & concave inner bronze back wall
    for x in range(3, 45):
        u = (x - 23.5) / 20.5
        yb = y_back[x]
        yf = y_front[x]

        for y in range(yb, yf + 1):
            if y == yb:
                c = col("cha", 0)
            elif y == yb + 1:
                if u < -0.15:
                    c = col("cha", 7 if u > -0.75 else 6)
                elif u < 0.35:
                    c = col("cha", 6)
                else:
                    c = col("cha", 5 if u < 0.75 else 4)
            elif y == yb + 2:
                c = col("cha", 3 if u < 0.2 else 2)
            else:
                # Concave inner bronze back wall: left wall in cast shadow, right wall sunlit
                if u < -0.45:
                    c = col("cha", 1)
                elif u < -0.10:
                    c = col("cha", 2)
                elif u < 0.25:
                    c = col("cha", 4)
                elif u < 0.65:
                    c = col("cha", 6 if 0.38 <= u <= 0.56 else 5)
                else:
                    c = col("cha", 4)
            put(px, w, h, x, y, c)

    # Clean continuous 1px dark outline along steep outer curve of high back arch
    for x in range(3, 44):
        if abs(y_back[x + 1] - y_back[x]) > 1:
            ymid = (y_back[x] + y_back[x + 1]) // 2
            put(px, w, h, x if x < 24 else x + 1, ymid, col("cha", 0))

    # 4. Pale blue oval water surface inside the basin (x=5..42)
    for x in range(5, 43):
        uw = (x - 23.5) / 18.5
        yw_top = max(y_back[x] + 2, int(round(7.6 + 3.8 * (uw * uw))))
        yw_bot = y_front[x] - 1
        if yw_top > yw_bot:
            continue
        for y in range(yw_top, yw_bot + 1):
            if y == yw_top:
                # Waterline / meniscus against inner bronze wall
                if uw < -0.25:
                    c = col("glass", 3)
                elif uw < 0.15:
                    c = col("glass", 4)
                elif uw < 0.78:
                    c = col("coolwhite", 5)
                else:
                    c = col("glass", 5)
            elif y == yw_bot:
                c = col("glass", 4 if uw < -0.2 else 5)
            else:
                # Translucent pale blue water gradient
                if uw < -0.62 or (y == yw_top + 1 and uw < -0.18):
                    c = col("glass", 4)
                elif uw > 0.05 and y >= yw_top + 2:
                    c = col("glass", 6)
                elif -0.35 <= uw <= 0.05 and y >= 12:
                    c = col("glass", 6)
                else:
                    c = col("glass", 5)
            put(px, w, h, x, y, c)

    # Crisp pale-blue water surface ripples & highlights
    hline(px, w, h, 14, 21, 11, col("coolwhite", 5))
    hline(px, w, h, 15, 22, 12, col("glass", 6))
    hline(px, w, h, 25, 33, 13, col("coolwhite", 5))
    hline(px, w, h, 18, 25, 15, col("coolwhite", 5))

    # 5. Bronze exterior tub belly & rolled rim dipping low across the front
    for x in range(3, 45):
        u = (x - 23.5) / 20.5
        yf = y_front[x]
        ybt = y_bot[x]

        # Rolled front rim (3px thick cylindrical lip dipping low across front)
        if x in (3, 44):
            for ry in range(y_back[x], ybt + 1):
                put(px, w, h, x, ry, col("cha", 0))
            continue

        # Top inner edge of dipping rolled front rim
        put(px, w, h, x, yf, col("cha", 2 if u < 0.1 else 1))

        # Bright rounded top crest of the rolled bronze rim
        if u < -0.78:
            crest_sh = 5
        elif u < -0.05:
            crest_sh = 7
        elif u < 0.45:
            crest_sh = 6
        elif u < 0.80:
            crest_sh = 5
        else:
            crest_sh = 3
        put(px, w, h, x, yf + 1, col("cha", crest_sh))

        # Lower rounded turn of rolled rim
        low_rim_sh = max(2, crest_sh - 3)
        put(px, w, h, x, yf + 2, col("cha", low_rim_sh))

        # Exterior bronze belly below the rolled front rim
        for y in range(yf + 3, ybt + 1):
            if y == ybt:
                put(px, w, h, x, y, col("cha", 0))
                continue

            # Horizontal convex bronze cylinder lighting
            if u < -0.82:
                sh = 4
            elif u < -0.64:
                sh = 6
            elif u < -0.42:
                sh = 7 if y < ybt - 2 else 6
            elif u < -0.18:
                sh = 6
            elif u < 0.12:
                sh = 5
            elif u < 0.42:
                sh = 4
            elif u < 0.68:
                sh = 3
            elif u < 0.88:
                sh = 1 if y > yf + 4 else 2
            else:
                sh = 2  # subtle reflected rim light inside right outline

            # Overhang tuck shadow directly under the rolled rim
            if y == yf + 3:
                sh = min(sh, 2 if u < 0.0 else 1)
            # Subtle embossed bronze band 2px above bottom curve
            elif y == ybt - 2 and -0.72 <= u <= 0.72:
                sh = min(7, sh + 1)
            # Downward belly curvature shadow near bottom outline
            elif y == ybt - 1:
                sh = max(1, sh - 2)

            put(px, w, h, x, y, col("cha", sh))

    # Ensure continuous 1px dark bronze outline along curved lower flanks
    for x in range(3, 44):
        y0, y1 = y_bot[x], y_bot[x + 1]
        if abs(y1 - y0) > 1:
            xa = x if x < 24 else x + 1
            for yy in range(min(y0, y1), max(y0, y1) + 1):
                put(px, w, h, xa, yy, col("cha", 0))
    vline(px, w, h, 4, y_back[4], 14, col("cha", 4))
    vline(px, w, h, 43, y_back[43], 14, col("cha", 2))

    # 6. Front two ornate flared brass feet (left x=8..14, right x=33..39, y=23..29)
    front_left_foot = [
        # Upper scroll bracket gripping lower tub wall
        (11, 23, 0), (12, 23, 0), (13, 23, 0),
        (10, 24, 0), (11, 24, 5), (12, 24, 4), (13, 24, 3), (14, 24, 0),
        (10, 25, 0), (11, 25, 5), (12, 25, 4), (13, 25, 2), (14, 25, 0),
        # Tapered ankle
        (10, 26, 0), (11, 26, 4), (12, 26, 3), (13, 26, 2), (14, 26, 0),
        # Outward-flared brass paw/scroll foot
        (9, 27, 0), (10, 27, 5), (11, 27, 4), (12, 27, 3), (13, 27, 2), (14, 27, 0),
        (8, 28, 0), (9, 28, 5), (10, 28, 4), (11, 28, 3), (12, 28, 2), (13, 28, 1), (14, 28, 0),
        (8, 29, 0), (9, 29, 0), (10, 29, 0), (11, 29, 0), (12, 29, 0), (13, 29, 0),
    ]
    for fx, fy, sh in front_left_foot:
        put(px, w, h, fx, fy, col("yellow", sh))

    front_right_foot = [
        (34, 23, 0), (35, 23, 0), (36, 23, 0),
        (33, 24, 0), (34, 24, 4), (35, 24, 3), (36, 24, 2), (37, 24, 0),
        (33, 25, 0), (34, 25, 4), (35, 25, 3), (36, 25, 1), (37, 25, 0),
        (33, 26, 0), (34, 26, 3), (35, 26, 2), (36, 26, 1), (37, 26, 0),
        (33, 27, 0), (34, 27, 4), (35, 27, 3), (36, 27, 2), (37, 27, 2), (38, 27, 0),
        (33, 28, 0), (34, 28, 3), (35, 28, 2), (36, 28, 2), (37, 28, 1), (38, 28, 1), (39, 28, 0),
        (34, 29, 0), (35, 29, 0), (36, 29, 0), (37, 29, 0), (38, 29, 0), (39, 29, 0),
    ]
    for fx, fy, sh in front_right_foot:
        put(px, w, h, fx, fy, col("yellow", sh))

    return img


def clean_mask(mask, w, h):
    """Remove 1px burrs and fill tiny pinholes for crisp pixel-art silhouettes."""
    cleaned = set(mask)
    for y in range(h):
        for x in range(w):
            nbrs = sum(
                ((x + dx, y + dy) in mask)
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if (x, y) in mask and nbrs <= 1:
                cleaned.discard((x, y))
            elif (x, y) not in mask and nbrs >= 3:
                cleaned.add((x, y))
    return cleaned


def draw_firescreen():
    """fa-palace-firescreen: 32x32 px 5-leaf scalloped brass fan firescreen."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Grounded 3/4 floor contact shadow beneath the two short feet & stand
    hline(px, w, h, 7, 24, 27, col("asphalt", 1))
    hline(px, w, h, 4, 27, 28, col("asphalt", 1))
    hline(px, w, h, 4, 27, 29, col("asphalt", 1))
    hline(px, w, h, 6, 25, 30, col("asphalt", 1))
    # Darker core shadows under both feet and central arch
    fill_rect(px, w, h, 5, 28, 12, 29, col("asphalt", 0))
    fill_rect(px, w, h, 19, 28, 26, 29, col("asphalt", 0))
    hline(px, w, h, 12, 19, 27, col("asphalt", 0))

    # 2. Lower brass base yoke & two short splayed 3/4 feet (y=22..29)
    # Central yoke connecting pivot down to the two short feet, arched open below y=25
    fill_rect(px, w, h, 11, 22, 20, 25, col("yellow", 2))
    hline(px, w, h, 12, 19, 25, col("yellow", 0))
    vline(px, w, h, 11, 22, 24, col("yellow", 0))
    vline(px, w, h, 20, 22, 24, col("yellow", 0))
    hline(px, w, h, 12, 15, 24, col("yellow", 3))
    hline(px, w, h, 16, 19, 24, col("yellow", 1))

    # Left short foot splayed forward-left (x=6..11, y=24..29) with visible 3/4 top plane
    left_foot = [
        (9, 24, 0), (10, 24, 4), (11, 24, 3),
        (8, 25, 0), (9, 25, 5), (10, 25, 4), (11, 25, 3), (12, 25, 0),
        (7, 26, 0), (8, 26, 5), (9, 26, 4), (10, 26, 3), (11, 26, 2), (12, 26, 0),
        (6, 27, 0), (7, 27, 5), (8, 27, 4), (9, 27, 3), (10, 27, 2), (11, 27, 0),
        (6, 28, 0), (7, 28, 3), (8, 28, 3), (9, 28, 2), (10, 28, 1), (11, 28, 0),
        (6, 29, 0), (7, 29, 0), (8, 29, 0), (9, 29, 0), (10, 29, 0),
    ]
    for fx, fy, sh in left_foot:
        put(px, w, h, fx, fy, col("yellow", sh))

    # Right short foot splayed forward-right (x=20..25, y=24..29) with visible 3/4 top plane
    right_foot = [
        (20, 24, 2), (21, 24, 3), (22, 24, 0),
        (19, 25, 0), (20, 25, 3), (21, 25, 4), (22, 25, 3), (23, 25, 0),
        (19, 26, 0), (20, 26, 2), (21, 26, 3), (22, 26, 4), (23, 26, 2), (24, 26, 0),
        (20, 27, 0), (21, 27, 2), (22, 27, 3), (23, 27, 3), (24, 27, 2), (25, 27, 0),
        (20, 28, 0), (21, 28, 1), (22, 28, 2), (23, 28, 2), (24, 28, 1), (25, 28, 0),
        (21, 29, 0), (22, 29, 0), (23, 29, 0), (24, 29, 0), (25, 29, 0),
    ]
    for fx, fy, sh in right_foot:
        put(px, w, h, fx, fy, col("yellow", sh))

    # 3. Five overlapping brass leaves spreading into a scalloped fan
    px_c, py_c = 15.5, 20.5
    leaf_specs = [
        # (index, angle_deg, length, base_left_shade, base_right_shade, hood_shade)
        (0, -68.0, 14.6, 4, 3, 5),
        (1, -34.0, 16.7, 4, 3, 5),
        (2,   0.0, 18.0, 4, 3, 5),
        (3,  34.0, 16.7, 3, 2, 4),
        (4,  68.0, 14.6, 2, 1, 3),
    ]

    leaf_masks = {}
    leaf_coords = {}
    for idx, deg, length, _, _, _ in leaf_specs:
        rad = math.radians(deg)
        st, ct = math.sin(rad), math.cos(rad)
        raw = set()
        coords = {}
        for y in range(1, 23):
            for x in range(1, 31):
                dx = x - px_c
                dy = y - py_c
                s = dx * st - dy * ct
                t = dx * ct + dy * st
                half_w = min(4.85, 1.15 + 0.28 * max(0.0, s))
                s_cap = length - 0.17 * (t * t)
                if s >= 0.4 and abs(t) <= half_w and s <= s_cap:
                    raw.add((x, y))
                coords[(x, y)] = (s, t, s_cap)
        leaf_masks[idx] = clean_mask(raw, w, h)
        leaf_coords[idx] = coords

    # Painter's order: outer leaves (0, 4), then mid leaves (1, 3), then center leaf (2)
    draw_order = [0, 4, 1, 3, 2]
    spec_by_idx = {sp[0]: sp for sp in leaf_specs}
    painted_fan = set()

    for idx in draw_order:
        _, deg, length, sh_l, sh_r, sh_hood = spec_by_idx[idx]
        mask = leaf_masks[idx]
        coords = leaf_coords[idx]

        # Cast crisp overlap shadow onto already-drawn adjacent brass leaves underneath
        for (x, y) in mask:
            for sx, sy in ((x + 1, y), (x + 1, y + 1), (x - 1, y)):
                if (sx, sy) not in mask and (sx, sy) in painted_fan:
                    if sx > x:
                        # Right-side overlap casts dark top-left light drop-shadow
                        put(px, w, h, sx, sy, col("yellow", 0 if sy == y else 1))
                    else:
                        # Left-side overlap crease
                        put(px, w, h, sx, sy, col("yellow", 0))

        # Render the leaf interior, 3/4 upper scalloped hood bevel, broad radial rib & outline
        for (x, y) in mask:
            s, t, s_cap = coords[(x, y)]
            is_outer_edge = any(
                (x + dx, y + dy) not in mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )

            if is_outer_edge:
                touches_empty = any(
                    ((x + dx, y + dy) not in mask and (x + dx, y + dy) not in painted_fan)
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if touches_empty:
                    # Outer fan silhouette outlined in darkest brass ramp shade
                    put(px, w, h, x, y, col("yellow", 0))
                else:
                    # Overlapping inner step: lit bevel on left edge, dark step on right edge
                    if t < 0:
                        put(px, w, h, x, y, col("yellow", min(5, sh_l + 1)))
                    else:
                        put(px, w, h, x, y, col("yellow", 0))
                continue

            # 3/4 top-down scalloped upper hood plane (curved top ~30% of each leaf)
            hood_depth = s_cap - s
            if hood_depth <= 3.0:
                if hood_depth >= 2.1:
                    # Specular crest ridge where top hood turns down into front blade
                    sh = sh_hood
                else:
                    sh = max(2, sh_hood - (0 if t <= 0.5 else 1))
            else:
                # Pleated 3D front face of leaf
                sh = sh_l if t < 0 else sh_r
                if s < 6.0 and t > 0.8:
                    sh = max(1, sh - 1)

            # Broad 2px raised radial rib running down the center of each leaf to the pivot
            if 2.8 <= s <= length - 2.0:
                if -1.05 <= t < 0.0:
                    sh = 5 if idx < 4 else 4
                elif 0.0 <= t <= 1.05:
                    sh = 4 if idx <= 2 else (3 if idx == 3 else 2)
                elif 1.05 < t <= 1.95:
                    sh = max(1, sh - 1)

            put(px, w, h, x, y, col("yellow", sh))

        painted_fan.update(mask)

    # 4. Dark wrought-iron pivot boss on the lower front (x=12..19, y=18..23)
    # Subtle drop-shadow under pivot onto central brass yoke
    hline(px, w, h, 13, 18, 24, col("yellow", 0))

    pivot_pixels = [
        # y=18: upper 3/4 rim outline
        (13, 18, 0), (14, 18, 0), (15, 18, 0), (16, 18, 0), (17, 18, 0), (18, 18, 0),
        # y=19: visible 3/4 top plane of dark pivot boss catching top-left light
        (12, 19, 0), (13, 19, 4), (14, 19, 5), (15, 19, 5), (16, 19, 4), (17, 19, 3), (18, 19, 2), (19, 19, 0),
        # y=20: upper-front pivot dome & central rivet head
        (12, 20, 0), (13, 20, 3), (14, 20, 4), (15, 20, 5), (16, 20, 2), (17, 20, 2), (18, 20, 1), (19, 20, 0),
        # y=21: lower-front dark iron face & central rivet shadow
        (12, 21, 0), (13, 21, 2), (14, 21, 2), (15, 21, 1), (16, 21, 0), (17, 21, 1), (18, 21, 1), (19, 21, 0),
        # y=22: shaded underside turn
        (12, 22, 0), (13, 22, 1), (14, 22, 2), (15, 22, 1), (16, 22, 1), (17, 22, 1), (18, 22, 0), (19, 22, 0),
        # y=23: bottom outline of dark pivot
        (13, 23, 0), (14, 23, 0), (15, 23, 0), (16, 23, 0), (17, 23, 0), (18, 23, 0),
    ]
    for px_x, px_y, ksh in pivot_pixels:
        put(px, w, h, px_x, px_y, col("kuro", ksh))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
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
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-palace-linen-press", (32, 48), draw_linen_press()),
        ("fa-court-bath", (48, 32), draw_court_bath()),
        ("fa-palace-firescreen", (32, 32), draw_firescreen()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()