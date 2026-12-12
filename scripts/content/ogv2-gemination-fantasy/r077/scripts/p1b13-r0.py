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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def new_layer(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def pset(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hspan(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        pset(img, x, y, color)


def vspan(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        pset(img, x, y, color)


def rect_fill(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def poly_fill(img, pts, color):
    draw = ImageDraw.Draw(img)
    draw.polygon(pts, fill=color)


def outline_layer(layer, outline_color):
    w, h = layer.size
    px = layer.load()
    to_outline = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] == 255:
                        to_outline.append((x, y))
                        break
    for x, y in to_outline:
        px[x, y] = outline_color


def composite(dst, src):
    dst.paste(src, (0, 0), src)


def draw_laurel_crown_stand():
    w, h = 32, 32
    canvas = new_layer(w, h)
    pav = RAMPS["pavement"]
    wht = RAMPS["white"]
    strw = RAMPS["straw"]
    fol = RAMPS["foliage"]
    red = RAMPS["red"]

    # Ground contact shadow (opaque dark pixels)
    hspan(canvas, 7, 24, 29, pav[1])
    hspan(canvas, 8, 23, 29, pav[0])
    hspan(canvas, 9, 22, 30, pav[1])
    hspan(canvas, 11, 20, 30, pav[0])

    # Squat marble foot in 3/4 top-down perspective (top plane y=22..25, front face y=26..28)
    foot = new_layer(w, h)
    # Top plane (oval/octagonal marble pedestal top)
    hspan(foot, 10, 21, 22, wht[4])
    hspan(foot, 10, 15, 22, wht[5])
    hspan(foot, 8, 23, 23, wht[4])
    hspan(foot, 8, 16, 23, wht[5])
    hspan(foot, 7, 24, 24, wht[4])
    hspan(foot, 7, 16, 24, wht[5])
    hspan(foot, 9, 13, 24, wht[6])
    hspan(foot, 7, 24, 25, wht[3])
    hspan(foot, 7, 18, 25, wht[5])
    hspan(foot, 8, 14, 25, wht[6])

    # Carved front face of squat marble foot
    hspan(foot, 7, 24, 26, wht[2])
    hspan(foot, 7, 12, 26, wht[3])
    hspan(foot, 19, 24, 26, wht[1])

    hspan(foot, 7, 24, 27, wht[3])
    hspan(foot, 7, 12, 27, wht[4])
    hspan(foot, 18, 24, 27, wht[2])
    hspan(foot, 21, 24, 27, wht[1])

    hspan(foot, 9, 22, 28, wht[2])
    hspan(foot, 9, 13, 28, wht[3])
    hspan(foot, 18, 22, 28, wht[1])

    # Subtle marble veins and top contact shadows
    pset(foot, 11, 23, wht[3])
    pset(foot, 12, 24, wht[3])
    pset(foot, 19, 23, wht[3])
    pset(foot, 20, 24, wht[2])
    pset(foot, 21, 27, wht[1])
    pset(foot, 10, 27, wht[5])
    hspan(foot, 13, 18, 23, wht[3])
    hspan(foot, 14, 17, 24, wht[2])
    pset(foot, 10, 24, wht[2])
    pset(foot, 22, 24, wht[2])

    outline_layer(foot, wht[0])
    composite(canvas, foot)

    # Back prongs & stems of the two bronze forks mounted on the marble foot
    forks_back = new_layer(w, h)
    # Left fork stem + inner/back tine
    vspan(forks_back, 9, 20, 23, strw[3])
    vspan(forks_back, 10, 20, 23, strw[2])
    vspan(forks_back, 11, 16, 19, strw[2])
    pset(forks_back, 10, 19, strw[3])
    pset(forks_back, 11, 16, strw[4])
    # Right fork stem + inner/back tine
    vspan(forks_back, 21, 20, 23, strw[2])
    vspan(forks_back, 22, 20, 23, strw[1])
    vspan(forks_back, 20, 16, 19, strw[1])
    pset(forks_back, 21, 19, strw[2])
    pset(forks_back, 20, 16, strw[3])
    outline_layer(forks_back, strw[0])
    composite(canvas, forks_back)

    # Thick green laurel crown (upright 3/4 ring, hollow center, open top, two large outward-pointing top leaves)
    crown = new_layer(w, h)

    # Base of crown where left and right branches meet
    rect_fill(crown, 12, 19, 19, 21, fol[2])
    hspan(crown, 12, 19, 18, fol[4])
    hspan(crown, 13, 17, 18, fol[5])
    hspan(crown, 13, 18, 22, fol[1])

    # Left thick leafy branch (climbing y=20 up to y=6)
    poly_fill(crown, [(9, 20), (13, 21), (12, 17), (7, 17)], fol[3])
    poly_fill(crown, [(6, 17), (11, 17), (10, 13), (5, 14)], fol[4])
    poly_fill(crown, [(5, 13), (10, 13), (10, 9), (5, 10)], fol[4])
    poly_fill(crown, [(6, 9), (11, 10), (13, 6), (8, 6)], fol[5])

    # Left serrated leaf tips & 3/4 top-lit leaf planes
    hspan(crown, 6, 9, 18, fol[2])
    pset(crown, 6, 16, fol[5])
    hspan(crown, 5, 8, 15, fol[5])
    pset(crown, 4, 13, fol[5])
    hspan(crown, 5, 8, 12, fol[5])
    hspan(crown, 6, 8, 11, fol[6])
    pset(crown, 5, 9, fol[6])
    hspan(crown, 6, 10, 8, fol[5])
    hspan(crown, 7, 10, 7, fol[6])
    hspan(crown, 9, 12, 7, fol[5])
    # Leaf overlap crevices on left branch
    pset(crown, 9, 18, fol[1])
    pset(crown, 10, 19, fol[1])
    hspan(crown, 7, 9, 16, fol[2])
    pset(crown, 10, 15, fol[2])
    hspan(crown, 6, 8, 13, fol[2])
    pset(crown, 9, 12, fol[3])
    hspan(crown, 7, 9, 9, fol[3])
    pset(crown, 10, 10, fol[2])

    # Right thick leafy branch (climbing y=20 up to y=6, shaded right/bottom)
    poly_fill(crown, [(22, 20), (18, 21), (19, 17), (24, 17)], fol[2])
    poly_fill(crown, [(25, 17), (20, 17), (21, 13), (26, 14)], fol[3])
    poly_fill(crown, [(26, 13), (21, 13), (21, 9), (26, 10)], fol[3])
    poly_fill(crown, [(25, 9), (20, 10), (18, 6), (23, 6)], fol[4])

    # Right serrated leaf tips & top-edge highlights + dark right undersides
    hspan(crown, 22, 25, 18, fol[1])
    pset(crown, 25, 16, fol[4])
    hspan(crown, 23, 26, 15, fol[2])
    pset(crown, 27, 13, fol[4])
    hspan(crown, 23, 26, 12, fol[4])
    hspan(crown, 22, 24, 11, fol[5])
    pset(crown, 26, 9, fol[4])
    hspan(crown, 21, 25, 8, fol[4])
    hspan(crown, 20, 23, 7, fol[5])
    # Right side crevices and undersides
    pset(crown, 22, 19, fol[1])
    hspan(crown, 22, 24, 16, fol[1])
    pset(crown, 21, 15, fol[2])
    hspan(crown, 23, 25, 13, fol[1])
    pset(crown, 26, 14, fol[1])
    hspan(crown, 22, 24, 9, fol[2])
    pset(crown, 25, 10, fol[1])

    # Large outward-pointing top-left leaf at open top (gap x=14..17 kept clear!)
    hspan(crown, 10, 13, 6, fol[4])
    hspan(crown, 8, 12, 5, fol[5])
    hspan(crown, 6, 11, 4, fol[5])
    hspan(crown, 5, 9, 3, fol[6])
    hspan(crown, 4, 6, 2, fol[6])
    # Leaf midrib and lower-edge shading on large top-left leaf
    pset(crown, 7, 3, fol[5])
    hspan(crown, 7, 9, 4, fol[4])
    hspan(crown, 9, 11, 5, fol[3])
    pset(crown, 12, 6, fol[2])
    pset(crown, 11, 7, fol[0])
    pset(crown, 12, 7, fol[0])

    # Large outward-pointing top-right leaf at open top
    hspan(crown, 18, 21, 6, fol[3])
    hspan(crown, 19, 23, 5, fol[4])
    hspan(crown, 20, 25, 4, fol[4])
    hspan(crown, 22, 26, 3, fol[5])
    hspan(crown, 25, 27, 2, fol[5])
    # Highlight along upper ridge and shadow along lower belly of large top-right leaf
    pset(crown, 23, 3, fol[6])
    pset(crown, 24, 3, fol[6])
    hspan(crown, 21, 23, 4, fol[5])
    hspan(crown, 20, 22, 5, fol[3])
    hspan(crown, 23, 25, 4, fol[3])
    pset(crown, 24, 5, fol[2])
    pset(crown, 19, 6, fol[2])
    pset(crown, 19, 7, fol[0])
    pset(crown, 20, 7, fol[0])

    # Ensure hollow interior & open top remain crisp transparent
    for yy in range(9, 18):
        for xx in range(11, 21):
            if (xx - 15.5) ** 2 / 22.0 + (yy - 13.2) ** 2 / 18.0 < 1.0:
                pset(crown, xx, yy, (0, 0, 0, 0))
    for yy in range(0, 10):
        for xx in range(14, 18):
            pset(crown, xx, yy, (0, 0, 0, 0))

    outline_layer(crown, fol[0])
    composite(canvas, crown)

    # Small crimson binding ribbon at bottom center of laurel wreath
    ribbon = new_layer(w, h)
    rect_fill(ribbon, 15, 19, 16, 21, red[3])
    pset(ribbon, 15, 19, red[5])
    pset(ribbon, 15, 20, red[4])
    pset(ribbon, 16, 21, red[1])
    outline_layer(ribbon, red[0])
    composite(canvas, ribbon)

    # Front outer tines of the two forks wrapping the lower flanks of the wreath
    forks_front = new_layer(w, h)
    # Left front fork tine
    vspan(forks_front, 7, 17, 19, strw[4])
    pset(forks_front, 7, 17, strw[5])
    pset(forks_front, 8, 19, strw[4])
    pset(forks_front, 8, 20, strw[3])
    pset(forks_front, 9, 20, strw[4])
    pset(forks_front, 9, 21, strw[3])
    # Right front fork tine
    vspan(forks_front, 24, 17, 19, strw[3])
    pset(forks_front, 24, 17, strw[4])
    pset(forks_front, 23, 19, strw[2])
    pset(forks_front, 23, 20, strw[2])
    pset(forks_front, 22, 20, strw[3])
    pset(forks_front, 22, 21, strw[2])
    outline_layer(forks_front, strw[0])
    composite(canvas, forks_front)

    return canvas


def draw_river_pilgrim_statue():
    w, h = 32, 48
    canvas = new_layer(w, h)
    pav = RAMPS["pavement"]
    stn = RAMPS["stone"]
    ced = RAMPS["cedar"]
    sol = RAMPS["soil"]
    mos = RAMPS["moss"]

    # Ground contact shadow
    hspan(canvas, 3, 28, 45, pav[1])
    hspan(canvas, 4, 27, 45, pav[0])
    hspan(canvas, 5, 26, 46, pav[1])
    hspan(canvas, 7, 24, 46, pav[0])

    # Low stone plinth in 3/4 top-down view (top plane y=36..40, front face y=41..44)
    plinth = new_layer(w, h)
    hspan(plinth, 6, 26, 36, stn[4])
    hspan(plinth, 6, 15, 36, stn[5])
    hspan(plinth, 5, 27, 37, stn[4])
    hspan(plinth, 5, 16, 37, stn[5])
    rect_fill(plinth, 4, 38, 28, 40, stn[4])
    rect_fill(plinth, 4, 38, 16, 39, stn[5])
    # Front bevel highlight on plinth top surface
    hspan(plinth, 5, 16, 40, stn[6])
    hspan(plinth, 17, 22, 40, stn[5])
    hspan(plinth, 23, 27, 40, stn[3])
    # Contact shadows cast on top of plinth by pilgrim and wide paddle blade
    hspan(plinth, 7, 18, 38, stn[2])
    hspan(plinth, 7, 18, 39, stn[2])
    hspan(plinth, 20, 27, 39, stn[2])
    hspan(plinth, 20, 27, 40, stn[1])

    # Low front vertical face of stone plinth
    hspan(plinth, 4, 28, 41, stn[2])
    hspan(plinth, 19, 28, 41, stn[1])
    rect_fill(plinth, 4, 42, 28, 43, stn[3])
    rect_fill(plinth, 5, 42, 14, 43, stn[4])
    rect_fill(plinth, 20, 42, 28, 43, stn[2])
    vspan(plinth, 27, 41, 43, stn[1])
    vspan(plinth, 28, 41, 43, stn[1])
    hspan(plinth, 5, 27, 44, stn[2])
    hspan(plinth, 18, 27, 44, stn[1])
    # Weathered block joint lines
    vspan(plinth, 17, 36, 39, stn[3])
    vspan(plinth, 17, 41, 44, stn[1])
    pset(plinth, 10, 43, stn[2])
    pset(plinth, 11, 42, stn[2])

    outline_layer(plinth, stn[0])
    composite(canvas, plinth)

    # Small riverside moss tuft on front-left corner of plinth
    moss_layer = new_layer(w, h)
    hspan(moss_layer, 5, 8, 41, mos[3])
    pset(moss_layer, 6, 40, mos[4])
    pset(moss_layer, 7, 40, mos[3])
    hspan(moss_layer, 6, 8, 42, mos[2])
    outline_layer(moss_layer, mos[0])
    composite(canvas, moss_layer)

    # Sandstone pilgrim body & draped robes standing on plinth top
    pilgrim = new_layer(w, h)
    # Carved head & face beneath hat brim
    rect_fill(pilgrim, 9, 14, 15, 17, ced[3])
    hspan(pilgrim, 9, 15, 15, ced[1])
    hspan(pilgrim, 10, 13, 16, ced[4])
    pset(pilgrim, 11, 16, ced[5])
    hspan(pilgrim, 10, 14, 17, ced[3])
    pset(pilgrim, 11, 17, ced[4])

    # Shoulders, sleeves, and long layered pilgrim robe
    poly_fill(pilgrim, [(6, 19), (18, 19), (18, 37), (6, 37)], ced[3])
    # Left shoulder & folded left sleeve (lit from top-left)
    rect_fill(pilgrim, 6, 19, 11, 25, ced[4])
    vspan(pilgrim, 6, 20, 24, ced[5])
    vspan(pilgrim, 7, 19, 24, ced[5])
    pset(pilgrim, 7, 20, ced[6])
    hspan(pilgrim, 7, 12, 25, ced[2])
    # Prayer bead / pilgrim pouch detail at chest
    pset(pilgrim, 12, 22, ced[5])
    pset(pilgrim, 13, 23, ced[5])
    pset(pilgrim, 12, 24, ced[2])

    # Right arm extending to clasp the paddle shaft
    rect_fill(pilgrim, 17, 19, 22, 22, ced[3])
    hspan(pilgrim, 18, 22, 19, ced[4])
    hspan(pilgrim, 18, 22, 22, ced[1])

    # Waist sash / belt
    hspan(pilgrim, 7, 17, 26, ced[4])
    hspan(pilgrim, 11, 13, 26, ced[5])
    hspan(pilgrim, 7, 17, 27, ced[2])
    hspan(pilgrim, 15, 17, 26, ced[2])

    # Lower sandstone robe drapery folds (y=28..37)
    rect_fill(pilgrim, 7, 28, 10, 37, ced[4])
    vspan(pilgrim, 7, 28, 36, ced[5])
    vspan(pilgrim, 8, 29, 35, ced[5])
    vspan(pilgrim, 11, 28, 37, ced[2])  # carved fold valley
    rect_fill(pilgrim, 12, 28, 14, 37, ced[3])
    vspan(pilgrim, 12, 28, 36, ced[4])
    vspan(pilgrim, 15, 28, 37, ced[1])  # deep right fold valley
    rect_fill(pilgrim, 16, 28, 18, 37, ced[2])
    vspan(pilgrim, 18, 23, 37, ced[1])

    # Carved feet/sandals peeking at base of robe on plinth top
    hspan(pilgrim, 8, 10, 38, ced[4])
    hspan(pilgrim, 14, 16, 38, ced[3])

    outline_layer(pilgrim, ced[0])
    composite(canvas, pilgrim)

    # Full-length paddle standing beside pilgrim with wide blade resting flat against the base
    paddle = new_layer(w, h)
    # Top T-grip (y=5..6)
    hspan(paddle, 22, 26, 5, sol[5])
    pset(paddle, 26, 5, sol[4])
    hspan(paddle, 22, 26, 6, sol[3])
    pset(paddle, 26, 6, sol[2])
    # Full-length shaft (y=7..24)
    vspan(paddle, 24, 7, 24, sol[4])
    vspan(paddle, 25, 7, 24, sol[2])
    # Neck flaring into wide blade (y=25..27)
    hspan(paddle, 23, 26, 25, sol[3])
    pset(paddle, 23, 25, sol[4])
    hspan(paddle, 22, 27, 26, sol[3])
    hspan(paddle, 22, 24, 26, sol[4])
    # Wide paddle blade (x=21..27, y=27..40)
    rect_fill(paddle, 21, 27, 27, 35, sol[3])
    rect_fill(paddle, 21, 27, 23, 35, sol[4])
    vspan(paddle, 21, 28, 35, sol[5])
    # Central paddle blade spine
    vspan(paddle, 24, 26, 35, sol[5])
    vspan(paddle, 25, 27, 35, sol[2])
    vspan(paddle, 27, 28, 35, sol[2])
    # Lower wide blade resting flat across/against the stone plinth base (y=36..40)
    rect_fill(paddle, 21, 36, 27, 39, sol[4])
    rect_fill(paddle, 21, 36, 24, 38, sol[5])
    hspan(paddle, 21, 27, 39, sol[3])
    hspan(paddle, 24, 27, 39, sol[2])
    hspan(paddle, 21, 27, 40, sol[1])
    hspan(paddle, 21, 23, 40, sol[2])

    outline_layer(paddle, sol[0])
    composite(canvas, paddle)

    # Pilgrim's sandstone hand clasping front of paddle shaft
    hand = new_layer(w, h)
    rect_fill(hand, 23, 20, 25, 21, ced[4])
    pset(hand, 23, 20, ced[5])
    pset(hand, 25, 21, ced[3])
    outline_layer(hand, ced[0])
    composite(canvas, hand)

    # Broad sandstone rain hat (kasa) with prominent 3/4 conical top surface (y=3..14, x=3..20)
    hat = new_layer(w, h)
    # Conical top peak button
    hspan(hat, 11, 12, 3, ced[6])
    hspan(hat, 10, 13, 4, ced[5])
    pset(hat, 10, 4, ced[6])
    pset(hat, 13, 4, ced[4])

    # Sloping broad 3/4 oval rain hat dome/cone
    rows = [
        (5, 8, 15),
        (6, 6, 17),
        (7, 5, 18),
        (8, 4, 19),
        (9, 3, 20),
        (10, 3, 20),
        (11, 3, 20),
        (12, 4, 19),
        (13, 6, 17),
        (14, 8, 15),
    ]
    for yy, x1, x2 in rows:
        for xx in range(x1, x2 + 1):
            # Top-left directional lighting across conical hat plane
            dx = (xx - 11.5) / 9.0
            dy = (yy - 8.5) / 6.0
            light = -0.65 * dx - 0.55 * dy
            if light > 0.32:
                col = ced[6]
            elif light > 0.02:
                col = ced[5]
            elif light > -0.25:
                col = ced[4]
            elif light > -0.52:
                col = ced[3]
            else:
                col = ced[2]
            if xx >= x2 - 1 and yy >= 9:
                col = ced[1]
            pset(hat, xx, yy, col)

    # Carved concentric kasa weave ring & radial ribs on top plane
    hspan(hat, 10, 13, 5, ced[3])
    pset(hat, 7, 8, ced[4])
    pset(hat, 8, 9, ced[4])
    pset(hat, 9, 10, ced[4])
    hspan(hat, 10, 13, 10, ced[3])
    pset(hat, 14, 10, ced[2])
    pset(hat, 15, 9, ced[2])
    # Crisp front brim lip thickness
    hspan(hat, 8, 12, 14, ced[4])
    hspan(hat, 13, 15, 14, ced[3])

    outline_layer(hat, ced[0])
    composite(canvas, hat)

    return canvas


def draw_rice_sheaf_grains(layer, kernels, yel):
    for cx, cy, bright in kernels:
        # 2x2 or 3x2 plump golden rice grain cluster
        pset(layer, cx, cy, yel[5] if bright else yel[4])
        pset(layer, cx + 1, cy, yel[4] if bright else yel[3])
        pset(layer, cx, cy + 1, yel[3] if bright else yel[2])
        pset(layer, cx + 1, cy + 1, yel[2] if bright else yel[1])


def draw_rice_fan_offering():
    w, h = 32, 32
    canvas = new_layer(w, h)
    pav = RAMPS["pavement"]
    red = RAMPS["red"]
    wht = RAMPS["white"]
    strw = RAMPS["straw"]
    yel = RAMPS["yellow"]

    # Ground contact shadow
    hspan(canvas, 8, 23, 29, pav[1])
    hspan(canvas, 10, 21, 29, pav[0])
    hspan(canvas, 10, 21, 30, pav[1])
    hspan(canvas, 12, 19, 30, pav[0])

    # Low red lacquer bowl (3/4 open elliptical top y=17..22, shallow glossy curved body y=22..28)
    bowl = new_layer(w, h)
    # Elliptical top opening & inner lacquer wall
    hspan(bowl, 10, 21, 17, red[1])
    hspan(bowl, 17, 21, 17, red[2])
    hspan(bowl, 8, 23, 18, red[1])
    hspan(bowl, 17, 23, 18, red[3])
    hspan(bowl, 7, 24, 19, red[2])
    hspan(bowl, 19, 24, 19, red[4])
    hspan(bowl, 7, 24, 20, red[3])

    # Mounded white offering rice bed visible inside the bowl's 3/4 top plane
    hspan(bowl, 11, 20, 18, wht[4])
    hspan(bowl, 12, 17, 18, wht[5])
    hspan(bowl, 9, 22, 19, wht[5])
    hspan(bowl, 10, 16, 19, wht[6])
    hspan(bowl, 19, 22, 19, wht[3])
    hspan(bowl, 9, 22, 20, wht[4])
    hspan(bowl, 10, 15, 20, wht[5])
    hspan(bowl, 18, 22, 20, wht[3])
    # Grain texture dots inside rice bed
    pset(bowl, 11, 19, wht[3])
    pset(bowl, 14, 20, wht[3])
    pset(bowl, 17, 19, wht[5])

    # Low curved red lacquer bowl body & ring foot
    hspan(bowl, 7, 24, 21, red[3])
    hspan(bowl, 7, 24, 22, red[3])
    hspan(bowl, 7, 24, 23, red[3])
    hspan(bowl, 8, 23, 24, red[3])
    hspan(bowl, 9, 22, 25, red[2])
    hspan(bowl, 11, 20, 26, red[2])
    # Low ring foot (y=27..28)
    hspan(bowl, 11, 20, 27, red[1])
    hspan(bowl, 11, 20, 28, red[2])
    hspan(bowl, 12, 15, 28, red[4])
    hspan(bowl, 16, 17, 28, red[3])
    hspan(bowl, 18, 20, 28, red[1])

    # Inner dark lacquer rim separator & bright front rim lip
    hspan(bowl, 8, 23, 21, red[0])
    pset(bowl, 7, 20, red[4])
    pset(bowl, 24, 20, red[2])
    hspan(bowl, 8, 15, 22, red[5])
    hspan(bowl, 16, 20, 22, red[4])
    hspan(bowl, 21, 23, 22, red[2])

    # High-gloss lacquer highlights on left belly & deep crimson shadow on right belly
    hspan(bowl, 8, 14, 23, red[4])
    hspan(bowl, 9, 12, 23, red[5])
    hspan(bowl, 9, 14, 24, red[4])
    hspan(bowl, 10, 12, 24, red[5])
    hspan(bowl, 10, 13, 25, red[3])
    # Right side lacquer shading
    hspan(bowl, 19, 24, 23, red[2])
    hspan(bowl, 22, 24, 23, red[1])
    hspan(bowl, 18, 23, 24, red[2])
    hspan(bowl, 21, 23, 24, red[1])
    hspan(bowl, 17, 22, 25, red[1])
    hspan(bowl, 15, 20, 26, red[1])

    outline_layer(bowl, red[0])
    composite(canvas, bowl)

    # Bundled straw stems emerging from center of offering bowl
    stems = new_layer(w, h)
    # Central stem base
    vspan(stems, 15, 14, 19, strw[4])
    vspan(stems, 16, 14, 19, strw[2])
    # Left fanning stem
    pset(stems, 13, 19, strw[3])
    pset(stems, 13, 18, strw[4])
    pset(stems, 12, 17, strw[4])
    pset(stems, 11, 15, strw[4])
    pset(stems, 11, 16, strw[3])
    pset(stems, 10, 14, strw[4])
    # Right fanning stem
    pset(stems, 18, 19, strw[2])
    pset(stems, 18, 18, strw[3])
    pset(stems, 19, 17, strw[3])
    pset(stems, 20, 15, strw[3])
    pset(stems, 20, 16, strw[2])
    pset(stems, 21, 14, strw[3])
    # Small straw binding tie across stems inside bowl
    hspan(stems, 13, 18, 19, strw[3])
    pset(stems, 14, 19, strw[5])
    outline_layer(stems, strw[0])
    composite(canvas, stems)

    # Sheaf 1: Central heavy golden rice head standing upright (x=13..18, y=2..15)
    center_sheaf = new_layer(w, h)
    rect_fill(center_sheaf, 14, 4, 17, 14, yel[3])
    center_kernels = [
        (14, 2, True),
        (15, 2, True),
        (13, 4, True),
        (16, 4, False),
        (14, 5, True),
        (13, 6, True),
        (17, 6, False),
        (15, 7, True),
        (13, 8, True),
        (17, 8, False),
        (14, 9, True),
        (13, 10, True),
        (17, 10, False),
        (15, 11, False),
        (13, 12, True),
        (16, 12, False),
        (14, 13, True),
        (15, 14, False),
    ]
    draw_rice_sheaf_grains(center_sheaf, center_kernels, yel)
    outline_layer(center_sheaf, yel[0])
    composite(canvas, center_sheaf)

    # Sheaf 2: Left heavy golden rice head fanning outward and drooping past the left rim (bowl left rim is x=6, y=19..21)
    left_sheaf = new_layer(w, h)
    left_kernels = [
        (8, 12, True),
        (7, 10, True),
        (6, 9, True),
        (5, 9, True),
        (4, 10, True),
        (6, 11, False),
        (3, 11, True),
        (5, 12, False),
        (3, 13, True),
        (4, 14, False),
        (2, 15, True),
        (4, 16, False),
        (2, 17, True),
        (3, 18, False),
        (2, 19, True),
        (3, 20, False),
        (2, 21, False),
    ]
    draw_rice_sheaf_grains(left_sheaf, left_kernels, yel)
    pset(left_sheaf, 2, 22, yel[3])
    pset(left_sheaf, 3, 22, yel[1])
    outline_layer(left_sheaf, yel[0])
    composite(canvas, left_sheaf)

    # Sheaf 3: Right heavy golden rice head fanning outward and drooping past the right rim (bowl right rim is x=25, y=19..21)
    right_sheaf = new_layer(w, h)
    right_kernels = [
        (22, 12, False),
        (23, 10, True),
        (24, 9, True),
        (25, 9, True),
        (26, 10, True),
        (24, 11, False),
        (27, 11, True),
        (25, 12, False),
        (27, 13, True),
        (26, 14, False),
        (28, 15, True),
        (26, 16, False),
        (28, 17, False),
        (27, 18, False),
        (28, 19, False),
        (27, 20, False),
        (28, 21, False),
    ]
    draw_rice_sheaf_grains(right_sheaf, right_kernels, yel)
    pset(right_sheaf, 28, 22, yel[2])
    pset(right_sheaf, 29, 22, yel[1])
    outline_layer(right_sheaf, yel[0])
    composite(canvas, right_sheaf)

    # Re-establish front center rim lip of the red lacquer bowl in front of the stem bundle base
    hspan(canvas, 11, 20, 21, red[0])
    hspan(canvas, 11, 15, 22, red[5])
    hspan(canvas, 16, 20, 22, red[4])

    return canvas


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid image mode {img.mode}; expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid size {img.size}; expected {expected_size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(1634)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-laurel-crown-stand", (32, 32), draw_laurel_crown_stand()),
        ("fa-river-pilgrim-statue", (32, 48), draw_river_pilgrim_statue()),
        ("fa-rice-fan-offering", (32, 32), draw_rice_fan_offering()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()