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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def new_canvas(w=32, h=32):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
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


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def poly(img, pts, color):
    draw = ImageDraw.Draw(img)
    draw.polygon(pts, fill=color)


def paste_opaque(dst, src):
    w, h = dst.size
    for y in range(h):
        for x in range(w):
            c = src.getpixel((x, y))
            if c[3] == 255:
                dst.putpixel((x, y), c)


def outline_4n(layer, outline_color, skip_rect=None):
    w, h = layer.size
    to_set = []
    for y in range(h):
        for x in range(w):
            if layer.getpixel((x, y))[3] == 0:
                if skip_rect is not None:
                    sx0, sy0, sx1, sy1 = skip_rect
                    if sx0 <= x <= sx1 and sy0 <= y <= sy1:
                        continue
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and layer.getpixel((nx, ny))[3] == 255:
                        to_set.append((x, y))
                        break
    for x, y in to_set:
        layer.putpixel((x, y), outline_color)


def validate_image(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Disallowed RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-captains-pipe-rack
# ---------------------------------------------------------------------------
def build_captains_pipe_rack():
    img = new_canvas(32, 32)
    cha = PAL["cha"]
    cream = PAL["cream"]
    darkwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # Soft opaque contact shadow under the mahogany block
    hline(img, 3, 29, 29, asphalt[0])
    hline(img, 4, 29, 30, asphalt[1])
    hline(img, 6, 27, 30, asphalt[0])

    # Stepped mahogany block layer
    block = new_canvas(32, 32)

    # Left step (highest): x=3..11, top plane y=8..13, front face y=14..26
    rect(block, 4, 9, 11, 12, cha[4])
    hline(block, 4, 10, 9, cha[5])
    hline(block, 5, 9, 11, cha[3])
    hline(block, 4, 11, 13, cha[5])
    hline(block, 4, 7, 13, cha[6])
    rect(block, 4, 14, 11, 25, cha[2])
    rect(block, 5, 15, 10, 24, cha[1])
    vline(block, 4, 9, 25, cha[3])

    # Step 1 -> Step 2 drop riser at x=11
    vline(block, 11, 9, 15, cha[2])
    px(block, 11, 10, cha[1])

    # Middle step: x=11..20, top plane y=10..15, front face y=16..26
    rect(block, 12, 11, 19, 14, cha[4])
    hline(block, 12, 18, 11, cha[5])
    hline(block, 13, 18, 13, cha[3])
    hline(block, 12, 19, 15, cha[5])
    hline(block, 12, 14, 15, cha[6])
    rect(block, 11, 16, 19, 25, cha[2])
    rect(block, 12, 17, 18, 24, cha[1])
    rect(block, 5, 17, 18, 24, cha[1])

    # Step 2 -> Step 3 drop riser at x=20
    vline(block, 20, 11, 17, cha[1])

    # Right step (lowest): x=20..28, top plane y=12..17, front face y=18..26
    rect(block, 21, 13, 27, 16, cha[3])
    hline(block, 21, 26, 13, cha[4])
    hline(block, 22, 26, 15, cha[2])
    hline(block, 21, 27, 17, cha[4])
    hline(block, 21, 23, 17, cha[5])
    rect(block, 20, 18, 27, 25, cha[2])
    rect(block, 5, 19, 25, 24, cha[1])
    vline(block, 27, 13, 25, cha[1])

    # Subtle vertical panel molding dividers in dark mahogany front
    vline(block, 11, 16, 24, cha[2])
    vline(block, 19, 18, 24, cha[2])

    # Base plinth molding: x=3..28, y=26..28
    hline(block, 3, 28, 26, cha[4])
    hline(block, 3, 12, 26, cha[5])
    hline(block, 23, 28, 26, cha[3])
    hline(block, 3, 28, 27, cha[2])
    hline(block, 18, 28, 27, cha[1])
    hline(block, 3, 28, 28, cha[1])

    # Dark drilled pipe sockets on the 3 stepped top planes
    rect(block, 5, 9, 9, 10, darkwood[1])
    rect(block, 13, 11, 17, 12, darkwood[1])
    rect(block, 22, 13, 26, 14, darkwood[1])

    # Outline mahogany block with cha[0]
    outline_4n(block, cha[0])
    hline(block, 4, 11, 14, cha[0])
    hline(block, 12, 19, 16, cha[0])
    hline(block, 20, 27, 18, cha[0])
    paste_opaque(img, block)

    # Small brass corner trim on plinth
    for bx in (3, 28):
        px(img, bx, 26, yellow[4] if bx == 3 else yellow[2])
        px(img, bx, 27, yellow[2] if bx == 3 else yellow[1])
        px(img, bx, 28, yellow[0])

    def draw_clay_bowl(cx, top_y):
        bowl = new_canvas(32, 32)
        hline(bowl, cx - 2, cx + 2, top_y + 1, cream[4])
        hline(bowl, cx - 2, cx + 2, top_y + 2, darkwood[0])
        hline(bowl, cx - 1, cx + 1, top_y + 1, darkwood[1])
        px(bowl, cx - 2, top_y + 1, cream[5])
        px(bowl, cx + 2, top_y + 1, cream[3])

        hline(bowl, cx - 2, cx + 2, top_y + 3, cream[5])
        px(bowl, cx - 2, top_y + 3, cream[6])
        px(bowl, cx - 1, top_y + 3, cream[6])
        px(bowl, cx + 2, top_y + 3, cream[3])

        for dy in (4, 5):
            y = top_y + dy
            px(bowl, cx - 2, y, cream[5])
            px(bowl, cx - 1, y, cream[6] if dy == 4 else cream[5])
            px(bowl, cx, y, cream[4])
            px(bowl, cx + 1, y, cream[3])
            px(bowl, cx + 2, y, cream[2])

        y6 = top_y + 6
        px(bowl, cx - 1, y6, cream[5])
        px(bowl, cx, y6, cream[4])
        px(bowl, cx + 1, y6, cream[2])
        y7 = top_y + 7
        px(bowl, cx - 1, y7, cream[4])
        px(bowl, cx, y7, cream[3])

        outline_4n(bowl, cream[0])
        paste_opaque(img, bowl)

    def draw_curved_stem(pixels, skip_box):
        stem = new_canvas(32, 32)
        for x, y, c in pixels:
            px(stem, x, y, c)
        outline_4n(stem, cream[0], skip_rect=skip_box)
        paste_opaque(img, stem)

    # Three upward-cupping cream bowls on the 3 steps
    draw_clay_bowl(7, 2)
    draw_clay_bowl(15, 4)
    draw_clay_bowl(24, 6)

    # Brass support pegs mounted on the dark front panel
    for px_x, px_y in ((9, 23), (16, 22), (23, 24)):
        px(img, px_x, px_y, yellow[3])
        px(img, px_x, px_y + 1, yellow[0])

    # Stem 1: from Left Bowl sweeping down-right across the dark front
    stem1_pixels = [
        (6, 10, cream[5]), (7, 10, cream[3]),
        (6, 11, cream[5]), (7, 11, cream[3]),
        (6, 12, cream[6]), (7, 12, cream[4]),
        (6, 13, cream[6]), (7, 13, cream[4]),
        (7, 14, cream[5]), (8, 14, cream[3]),
        (7, 15, cream[5]), (8, 15, cream[3]),
        (8, 16, cream[5]), (9, 16, cream[3]),
        (9, 17, cream[5]), (10, 17, cream[4]), (9, 18, cream[2]),
        (10, 18, cream[3]),
        (11, 18, cream[5]), (11, 19, cream[3]),
        (12, 18, cream[5]), (12, 19, cream[3]),
        (13, 19, cream[5]), (13, 20, cream[3]),
        (14, 19, cream[5]), (14, 20, cream[3]),
        (15, 20, cream[5]), (15, 21, cream[3]),
        (16, 20, cream[5]), (16, 21, cream[3]),
        (17, 20, cream[5]), (17, 21, cream[3]),
        (18, 21, cream[4]), (18, 22, cream[2]),
        (19, 21, cream[4]), (19, 22, cream[2]),
        (20, 21, cream[4]), (20, 22, cream[2]),
        (21, 22, cream[4]), (21, 23, cream[2]),
        (22, 22, cream[4]), (22, 23, cream[2]),
        (23, 22, cream[5]), (23, 23, cream[3]),
        (24, 22, cream[5]), (24, 23, cream[3]),
        (25, 21, cream[5]), (25, 22, cream[3]),
        (26, 21, cream[6]),
    ]
    draw_curved_stem(stem1_pixels, skip_box=(5, 0, 8, 9))

    # Stem 2: from Middle Bowl sweeping down-left, crossing Stem 1
    stem2_pixels = [
        (14, 12, cream[5]), (15, 12, cream[3]),
        (14, 13, cream[5]), (15, 13, cream[3]),
        (14, 14, cream[6]), (15, 14, cream[4]),
        (14, 15, cream[6]), (15, 15, cream[4]),
        (13, 16, cream[5]), (14, 16, cream[3]),
        (13, 17, cream[5]), (14, 17, cream[3]),
        (13, 18, cream[5]), (13, 19, cream[3]),
        (12, 18, cream[5]), (12, 19, cream[3]),
        (11, 19, cream[5]), (11, 20, cream[3]),
        (10, 20, cream[5]), (10, 21, cream[3]),
        (9, 20, cream[5]), (9, 21, cream[3]),
        (8, 21, cream[5]), (8, 22, cream[3]),
        (7, 21, cream[5]), (7, 22, cream[3]),
        (6, 21, cream[6]), (6, 22, cream[4]),
        (5, 21, cream[6]),
    ]
    draw_curved_stem(stem2_pixels, skip_box=(13, 0, 16, 11))

    # Stem 3: from Right Bowl sweeping down-left, crossing Stem 1
    stem3_pixels = [
        (23, 14, cream[5]), (24, 14, cream[3]),
        (23, 15, cream[5]), (24, 15, cream[3]),
        (23, 16, cream[6]), (24, 16, cream[4]),
        (23, 17, cream[6]), (24, 17, cream[4]),
        (23, 18, cream[5]), (24, 18, cream[3]),
        (22, 19, cream[5]), (23, 19, cream[3]),
        (22, 20, cream[5]), (23, 20, cream[3]),
        (22, 21, cream[5]), (22, 22, cream[3]),
        (21, 22, cream[5]), (21, 23, cream[3]),
        (20, 22, cream[5]), (20, 23, cream[3]),
        (19, 23, cream[5]), (19, 24, cream[3]),
        (18, 23, cream[5]), (18, 24, cream[3]),
        (17, 24, cream[5]), (17, 25, cream[3]),
        (16, 24, cream[5]), (16, 25, cream[3]),
        (15, 24, cream[5]), (15, 25, cream[3]),
        (14, 24, cream[5]), (14, 25, cream[3]),
        (13, 23, cream[6]), (13, 24, cream[4]),
        (12, 23, cream[6]),
    ]
    draw_curved_stem(stem3_pixels, skip_box=(22, 0, 25, 13))

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-treasure-scoop-chair
# ---------------------------------------------------------------------------
def build_treasure_scoop_chair():
    img = new_canvas(32, 32)
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    navy = PAL["navy"]
    straw = PAL["straw"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]

    # Soft opaque contact shadow under the teak chest
    hline(img, 3, 29, 29, asphalt[0])
    hline(img, 4, 29, 30, asphalt[1])
    hline(img, 6, 27, 30, asphalt[0])

    # 1. Raised teak chest lid tilted back behind the sack backrest
    lid = new_canvas(32, 32)
    rect(lid, 5, 7, 26, 13, wood[2])
    rect(lid, 6, 8, 25, 13, wood[1])
    hline(lid, 5, 26, 7, wood[5])
    hline(lid, 5, 15, 7, wood[6])
    vline(lid, 5, 7, 13, wood[5])
    vline(lid, 26, 7, 13, wood[4])
    outline_4n(lid, wood[0])
    paste_opaque(img, lid)

    # Brass lid straps flanking the backrest
    for sx in (7, 24):
        vline(img, sx, 7, 12, yellow[3] if sx == 7 else yellow[2])
        px(img, sx, 7, yellow[4] if sx == 7 else yellow[3])
        px(img, sx, 6, yellow[0])

    # 2. Teak chest lower box and 3/4 rim walls
    chest = new_canvas(32, 32)
    rect(chest, 6, 14, 25, 19, wood[1])

    rect(chest, 4, 14, 5, 20, wood[5])
    vline(chest, 4, 14, 19, wood[6])
    rect(chest, 26, 14, 27, 20, wood[4])
    vline(chest, 26, 14, 19, wood[5])

    # Front teak lip top plane
    rect(chest, 4, 19, 27, 20, wood[5])
    hline(chest, 4, 18, 19, wood[6])
    hline(chest, 19, 27, 20, wood[4])

    # Chest front planked face
    rect(chest, 4, 22, 27, 28, wood[4])
    rect(chest, 17, 22, 27, 28, wood[3])
    vline(chest, 27, 22, 28, wood[2])
    hline(chest, 4, 27, 21, wood[2])
    hline(chest, 4, 27, 25, wood[2])
    hline(chest, 5, 15, 26, wood[5])
    hline(chest, 4, 27, 28, wood[2])

    outline_4n(chest, wood[0])
    vline(chest, 6, 14, 18, wood[0])
    vline(chest, 25, 14, 18, wood[0])
    paste_opaque(img, chest)

    # Brass corner brackets and central treasure lock plate
    brass = new_canvas(32, 32)
    rect(brass, 4, 19, 5, 21, yellow[3])
    px(brass, 4, 19, yellow[4])
    rect(brass, 26, 19, 27, 21, yellow[2])
    px(brass, 26, 19, yellow[3])
    rect(brass, 4, 26, 6, 28, yellow[3])
    px(brass, 4, 26, yellow[4])
    rect(brass, 25, 26, 27, 28, yellow[2])
    rect(brass, 14, 22, 17, 26, yellow[3])
    vline(brass, 14, 22, 25, yellow[4])
    vline(brass, 17, 23, 26, yellow[2])
    for bx in (3, 28):
        px(img, bx, 20, yellow[0])
        px(img, bx, 27, yellow[0])
    paste_opaque(img, brass)
    hline(img, 14, 17, 27, yellow[0])
    vline(img, 13, 22, 26, yellow[0])
    vline(img, 18, 22, 26, yellow[0])
    px(img, 15, 23, wood[0])
    px(img, 16, 23, wood[0])
    px(img, 15, 24, wood[0])
    px(img, 15, 25, wood[0])

    # 3. Slumped navy coin sack forming deep seat + tied neck backrest
    sack = new_canvas(32, 32)

    # Gathered sack ruffles above the tied neck
    rect(sack, 11, 3, 20, 6, navy[3])
    rect(sack, 14, 2, 17, 5, navy[4])
    px(sack, 11, 2, navy[4])
    px(sack, 12, 2, navy[5])
    px(sack, 14, 2, navy[5])
    px(sack, 15, 2, navy[5])
    px(sack, 19, 2, navy[3])
    px(sack, 20, 3, navy[2])
    px(sack, 13, 3, navy[1])
    px(sack, 13, 4, navy[2])
    px(sack, 17, 3, navy[1])
    px(sack, 17, 4, navy[2])
    px(sack, 19, 4, navy[1])

    # Cinched neck zone
    rect(sack, 12, 6, 19, 7, navy[2])

    # Plump upper backrest bolster swelling out below tie
    rect(sack, 9, 8, 22, 13, navy[3])
    rect(sack, 8, 9, 23, 14, navy[3])
    rect(sack, 9, 8, 15, 12, navy[4])
    rect(sack, 10, 9, 13, 11, navy[5])
    px(sack, 9, 10, navy[5])
    px(sack, 13, 8, navy[2])
    px(sack, 12, 9, navy[3])
    px(sack, 16, 8, navy[2])
    px(sack, 16, 9, navy[2])
    px(sack, 17, 10, navy[2])
    rect(sack, 20, 9, 23, 13, navy[2])
    vline(sack, 23, 10, 14, navy[1])

    # Slumped deep scooped seat inside chest cavity
    rect(sack, 6, 14, 25, 18, navy[3])
    hline(sack, 8, 23, 19, navy[3])

    # Plush left and right side bolsters
    rect(sack, 6, 14, 9, 18, navy[4])
    vline(sack, 7, 14, 17, navy[5])
    rect(sack, 22, 14, 25, 18, navy[2])
    vline(sack, 22, 14, 17, navy[3])
    vline(sack, 25, 15, 18, navy[1])

    # Deep concave seat scoop depression in the center
    hline(sack, 11, 20, 13, navy[1])
    hline(sack, 10, 21, 14, navy[1])
    hline(sack, 12, 19, 14, navy[0])
    hline(sack, 10, 21, 15, navy[1])
    hline(sack, 10, 21, 16, navy[2])
    hline(sack, 11, 20, 17, navy[3])

    # Plump front roll resting behind the front teak lip
    hline(sack, 8, 17, 18, navy[4])
    hline(sack, 9, 14, 18, navy[5])
    hline(sack, 18, 22, 18, navy[3])
    hline(sack, 9, 16, 19, navy[3])
    hline(sack, 17, 22, 19, navy[2])

    outline_4n(sack, navy[0])
    paste_opaque(img, sack)

    # 4. Braided rope tie around the sack's cinched neck
    rope = new_canvas(32, 32)
    for rx in range(12, 20):
        c_top = straw[5] if rx % 2 == 0 else straw[3]
        c_bot = straw[4] if rx % 2 == 0 else straw[2]
        if rx >= 17:
            c_top = straw[3] if rx % 2 == 0 else straw[2]
            c_bot = straw[2] if rx % 2 == 0 else straw[1]
        px(rope, rx, 6, c_top)
        px(rope, rx, 7, c_bot)
    px(rope, 18, 7, straw[4])
    px(rope, 19, 8, straw[3])
    px(rope, 20, 9, straw[4])
    outline_4n(rope, straw[0])
    paste_opaque(img, rope)

    # 5. Silver coins caught along the front lip
    coins = new_canvas(32, 32)

    def add_coin(cx, cy, bright=True):
        px(coins, cx, cy, steel[6] if bright else steel[5])
        px(coins, cx + 1, cy, steel[5] if bright else steel[4])
        px(coins, cx, cy + 1, steel[4])
        px(coins, cx + 1, cy + 1, steel[3])

    add_coin(8, 18, True)
    add_coin(11, 19, True)
    add_coin(16, 19, True)
    add_coin(19, 18, False)
    add_coin(21, 19, True)

    outline_4n(coins, steel[0])
    paste_opaque(img, coins)

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-sailor-seaboot-planter
# ---------------------------------------------------------------------------
def build_sailor_seaboot_planter():
    img = new_canvas(32, 32)
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]
    soil = PAL["soil"]
    orange = PAL["orange"]
    foliage = PAL["foliage"]

    # Soft opaque contact shadow under heel and wide toe sole
    hline(img, 5, 12, 29, asphalt[0])
    hline(img, 14, 28, 29, asphalt[0])
    hline(img, 6, 28, 30, asphalt[1])
    hline(img, 15, 26, 30, asphalt[0])

    # 1. Chunky dark rubber lug sole and heel block
    sole = new_canvas(32, 32)
    rect(sole, 6, 26, 12, 28, asphalt[2])
    hline(sole, 6, 9, 27, asphalt[3])
    rect(sole, 12, 26, 14, 27, asphalt[1])
    rect(sole, 14, 26, 27, 28, asphalt[2])
    rect(sole, 15, 27, 21, 28, asphalt[3])
    rect(sole, 24, 26, 28, 27, asphalt[1])
    px(sole, 28, 25, asphalt[2])
    outline_4n(sole, asphalt[0])
    px(sole, 8, 28, asphalt[0])
    px(sole, 18, 28, asphalt[0])
    px(sole, 22, 28, asphalt[0])
    px(sole, 25, 28, asphalt[0])
    paste_opaque(img, sole)

    # 2. Waxed yellow sea boot body + wide 3/4 toe box + back cuff rim
    boot = new_canvas(32, 32)

    # Sailor pull-loop strap at back-left of cuff
    px(boot, 5, 14, yellow[4])
    px(boot, 4, 15, yellow[4])
    px(boot, 4, 16, yellow[3])
    px(boot, 5, 17, yellow[2])

    # Back half of cuff collar
    hline(boot, 8, 18, 13, yellow[3])
    hline(boot, 7, 19, 14, yellow[3])
    hline(boot, 7, 19, 15, yellow[2])

    # Cylindrical boot shaft with ankle flex and wide toe box
    rect(boot, 7, 16, 19, 19, yellow[3])
    rect(boot, 8, 20, 22, 21, yellow[3])
    rect(boot, 7, 22, 26, 25, yellow[3])

    # Wide bulbous 3/4 toe box projecting forward-right
    hline(boot, 12, 22, 20, yellow[4])
    hline(boot, 13, 25, 21, yellow[4])
    rect(boot, 13, 22, 27, 25, yellow[4])
    hline(boot, 14, 26, 26, yellow[3])
    hline(boot, 16, 24, 27, yellow[2])

    # Shaft top-left lighting and waxed glossy sheen
    rect(boot, 7, 16, 12, 19, yellow[4])
    rect(boot, 8, 20, 12, 21, yellow[4])
    rect(boot, 7, 22, 12, 25, yellow[4])
    vline(boot, 9, 17, 19, yellow[5])
    vline(boot, 9, 22, 24, yellow[5])
    px(boot, 8, 23, yellow[5])

    # Shaft right side shading
    rect(boot, 16, 16, 19, 19, yellow[2])
    vline(boot, 19, 15, 19, yellow[1])

    # Ankle flex crease and heel counter stitch line
    hline(boot, 9, 15, 20, yellow[2])
    px(boot, 11, 22, yellow[2])
    px(boot, 12, 23, yellow[2])
    px(boot, 12, 24, yellow[2])
    px(boot, 12, 25, yellow[2])
    hline(boot, 7, 11, 25, yellow[2])

    # Wide toe-cap stitched seam arc across instep
    for sx, sy in ((15, 25), (15, 24), (16, 22), (17, 21), (19, 20), (21, 20)):
        px(boot, sx, sy, yellow[2])

    # Broad waxed specular highlight dome on top plane of the wide toe
    hline(boot, 18, 23, 21, yellow[5])
    hline(boot, 17, 24, 22, yellow[5])
    hline(boot, 18, 22, 23, yellow[5])

    # Right and bottom depth shading of the bulbous wide toe wall
    hline(boot, 15, 26, 25, yellow[3])
    hline(boot, 23, 27, 25, yellow[2])
    hline(boot, 15, 26, 26, yellow[2])
    hline(boot, 22, 26, 26, yellow[1])
    vline(boot, 27, 23, 25, yellow[1])

    outline_4n(boot, yellow[0])
    paste_opaque(img, boot)

    # 3. Dark potting soil visible inside the boot cuff
    rect(img, 8, 14, 18, 16, soil[1])
    hline(img, 8, 18, 14, soil[0])
    px(img, 8, 15, soil[2])
    px(img, 9, 15, soil[2])
    px(img, 17, 15, soil[0])

    # 4. Single gold pineapple nestled inside the cuff
    pine = new_canvas(32, 32)
    for py in range(9, 17):
        x_min = 9 if py not in (9, 16) else 10
        x_max = 17 if py not in (9, 16) else 16
        for px_x in range(x_min, x_max + 1):
            if (px_x + py) % 3 == 0 or (px_x - py) % 3 == 0:
                c = orange[2] if px_x < 14 else orange[1]
            else:
                if px_x <= 11 and py <= 13:
                    c = orange[5]
                elif px_x <= 14:
                    c = orange[4]
                elif px_x <= 15:
                    c = orange[3]
                else:
                    c = orange[2]
            px(pine, px_x, py, c)
    px(pine, 10, 11, orange[5])
    px(pine, 12, 10, orange[5])
    px(pine, 11, 13, orange[5])
    px(pine, 13, 12, orange[4])

    outline_4n(pine, orange[0])
    paste_opaque(img, pine)

    # 5. Rolled front cuff rim wrapping in front of the pineapple base
    cuff_front = new_canvas(32, 32)
    px(cuff_front, 7, 15, yellow[4])
    px(cuff_front, 7, 16, yellow[3])
    px(cuff_front, 8, 16, yellow[4])
    px(cuff_front, 8, 17, yellow[3])
    hline(cuff_front, 9, 17, 16, yellow[4])
    hline(cuff_front, 9, 13, 16, yellow[5])
    hline(cuff_front, 15, 17, 16, yellow[3])
    hline(cuff_front, 9, 17, 17, yellow[3])
    hline(cuff_front, 15, 17, 17, yellow[2])
    px(cuff_front, 18, 16, yellow[2])
    px(cuff_front, 18, 17, yellow[1])
    px(cuff_front, 19, 15, yellow[2])
    px(cuff_front, 19, 16, yellow[1])

    hline(img, 9, 17, 15, yellow[0])
    px(img, 8, 15, yellow[0])
    px(img, 18, 15, yellow[0])
    hline(img, 9, 17, 18, yellow[1])
    hline(img, 14, 18, 18, yellow[0])
    paste_opaque(img, cuff_front)

    # 6. Stiff green pineapple crown spreading wide beyond the cuff
    crown = new_canvas(32, 32)

    rect(crown, 11, 7, 15, 9, foliage[2])

    poly(crown, [(12, 7), (14, 7), (13, 2)], foliage[4])
    vline(crown, 13, 2, 6, foliage[5])
    px(crown, 13, 2, foliage[6])

    poly(crown, [(11, 7), (13, 6), (8, 2)], foliage[5])
    px(crown, 8, 2, foliage[6])
    px(crown, 9, 3, foliage[6])
    px(crown, 10, 5, foliage[3])

    poly(crown, [(13, 6), (15, 7), (18, 2)], foliage[4])
    px(crown, 18, 2, foliage[5])
    px(crown, 17, 3, foliage[5])
    px(crown, 16, 5, foliage[2])

    poly(crown, [(11, 8), (12, 7), (7, 4), (4, 4)], foliage[5])
    hline(crown, 4, 6, 4, foliage[6])
    hline(crown, 7, 10, 6, foliage[3])

    poly(crown, [(14, 7), (15, 8), (19, 4), (22, 4)], foliage[4])
    hline(crown, 20, 22, 4, foliage[5])
    hline(crown, 16, 19, 6, foliage[2])

    poly(crown, [(11, 9), (11, 7), (6, 6), (2, 8), (6, 8)], foliage[4])
    hline(crown, 5, 9, 7, foliage[5])
    px(crown, 3, 7, foliage[6])
    px(crown, 2, 8, foliage[6])
    hline(crown, 6, 10, 8, foliage[2])

    poly(crown, [(15, 9), (15, 7), (20, 6), (24, 8), (20, 8)], foliage[3])
    hline(crown, 17, 21, 7, foliage[4])
    px(crown, 23, 7, foliage[5])
    px(crown, 24, 8, foliage[5])
    hline(crown, 16, 20, 8, foliage[2])

    poly(crown, [(11, 8), (13, 9), (8, 10)], foliage[5])
    px(crown, 8, 10, foliage[6])
    px(crown, 9, 9, foliage[6])
    poly(crown, [(13, 9), (15, 8), (18, 10)], foliage[4])
    px(crown, 18, 10, foliage[5])

    px(crown, 13, 8, foliage[1])
    px(crown, 12, 8, foliage[2])
    px(crown, 14, 8, foliage[1])

    outline_4n(crown, foliage[0])
    paste_opaque(img, crown)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python generate_sprites.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-captains-pipe-rack": build_captains_pipe_rack(),
        "fa-treasure-scoop-chair": build_treasure_scoop_chair(),
        "fa-sailor-seaboot-planter": build_sailor_seaboot_planter(),
    }

    for sprite_id, image in sprites.items():
        validate_image(image, expected_size=(32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        image.save(out_path, "PNG")


if __name__ == "__main__":
    main()