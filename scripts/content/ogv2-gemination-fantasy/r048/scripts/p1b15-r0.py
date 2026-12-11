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
VALID_RGBS = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def put_span(img, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def put_row(img, y, x0, ramp, indices):
    for i, idx in enumerate(indices):
        if idx is not None:
            put_px(img, x0 + i, y, ramp[idx])


def draw_cargo_pitcher():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    white = PAL["white"]
    straw = PAL["straw"]
    ink = PAL["ink"]
    pave = PAL["pavement"]
    glint = PAL["coolwhite"][5]

    # 1. Soft contact shadow under flat rope cradle
    put_span(img, 28, 6, 24, pave[0])
    put_span(img, 29, 5, 25, pave[0])
    put_span(img, 29, 7, 23, ink[0])
    put_span(img, 30, 8, 22, pave[0])
    put_span(img, 30, 10, 20, ink[0])

    # 2. Thick white handle curving right (back layer + full outer D-arc)
    handle_rows = [
        (5, 22, [0, 0, 0, 0, 0, 0]),
        (6, 21, [0, 5, 6, 6, 6, 6, 5, 0]),
        (7, 21, [4, 5, 6, 4, 4, 5, 6, 5, 0]),
        (8, 21, [2, 3, 0, 0, 0, 0, 5, 6, 4, 0]),
        (9, 26, [0, 5, 6, 3, 0]),
        (10, 26, [0, 5, 5, 3, 0]),
        (11, 26, [0, 5, 4, 3, 0]),
        (12, 26, [0, 5, 4, 2, 0]),
        (13, 26, [0, 4, 4, 2, 0]),
        (14, 25, [0, 4, 4, 3, 0]),
        (15, 24, [0, 4, 4, 3, 2, 0]),
        (16, 23, [0, 4, 3, 3, 2, 0]),
        (17, 23, [0, 2, 2, 1, 0]),
        (18, 24, [0, 0, 0]),
    ]
    for y, x0, idxs in handle_rows:
        put_row(img, y, x0, white, idxs)

    # 3. Broad blue stoneware pitcher with open pouring lip jutting left
    pitcher_top_rows = [
        (2, 10, [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]),
        (3, 5, [0, 0, 0, 0, 0, 4, 5, 5, 5, 4, 4, 4, 3, 3, 2, 0]),
        (4, 3, [0, 0, 5, 5, 4, 3, 2, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 3, 0]),
        (5, 2, [0, 5, 4, 1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 3, 3, 4, 2, 0]),
        (6, 2, [0, 4, 5, 5, 1, 0, 0, 0, 0, 0, 1, 1, 1, 2, 2, 3, 4, 3, 2, 0]),
        (7, 3, [0, 3, 4, 5, 5, 5, 4, 1, 0, 0, 0, 1, 1, 2, 4, 4, 3, 1, 0]),
        (8, 4, [0, 0, 2, 3, 4, 5, 5, 5, 5, 5, 4, 4, 4, 3, 2, 2, 1, 0]),
        (9, 6, [0, 0, 1, 2, 3, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1, 0]),
        (10, 8, [0, 3, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 1, 0]),
        (11, 7, [0, 4, 5, 5, 5, 4, 4, 3, 3, 3, 2, 2, 1, 1, 1, 0]),
        (12, 6, [0, 4, 4, 5, 5, 5, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 1, 0]),
        (13, 5, [0, 3, 4, 5, 5, 5, 5, 5, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 2, 0]),
        (14, 5, [0, 3, 4, 5, 5, 5, 5, 4, 4, 4, 3, 3, 3, 2, 2, 1, 1, 1, 2, 0]),
        (15, 5, [0, 2, 3, 3, 4, 5, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 1, 1, 1, 0]),
        (16, 5, [0, 3, 4, 5, 4, 3, 3, 2, 2, 2, 2, 1, 1, 1, 2, 2, 1, 1, 2, 0]),
        (17, 5, [0, 3, 4, 4, 5, 5, 4, 4, 4, 3, 3, 3, 2, 2, 1, 1, 1, 1, 2, 0]),
        (18, 5, [0, 3, 4, 4, 4, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 1, 1, 1, 1, 0]),
        (19, 5, [0, 3, 3, 4, 4, 4, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 0]),
        (20, 5, [0, 2, 3, 4, 4, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 0, 0]),
        (21, 6, [0, 3, 3, 4, 3, 3, 3, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 0]),
        (22, 6, [0, 3, 3, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 0]),
        (23, 6, [0, 2, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 0]),
        (24, 7, [0, 2, 3, 3, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 0, 0]),
        (25, 7, [0, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0]),
    ]
    for y, x0, idxs in pitcher_top_rows:
        put_row(img, y, x0, blue, idxs)

    # Wet ceramic glaze specular highlights on top-left shoulder
    put_px(img, 9, 13, glint)
    put_px(img, 10, 13, glint)
    put_px(img, 9, 14, glint)

    # Integrate upper & lower ceramic handle pads cleanly onto right wall
    put_row(img, 6, 20, white, [0, 4, 5])
    put_row(img, 7, 20, white, [0, 5, 5])
    put_row(img, 8, 20, white, [0, 2, 3])
    put_row(img, 15, 23, white, [0, 3, 4])
    put_row(img, 16, 22, white, [0, 3, 4, 3])
    put_row(img, 17, 22, white, [0, 2, 2, 2])
    put_px(img, 23, 18, blue[0])

    # 4. Flat-bottomed rope cradle wrapping lower half of pitcher
    # Side knotted ears & curved 3/4 upper rope collar
    cradle_collar = [
        (17, 4, [0, 0]),
        (17, 24, [0, 0]),
        (18, 3, [0, 5, 4, 0, 0]),
        (18, 22, [0, 0, 3, 2, 0]),
        (19, 3, [0, 4, 5, 5, 4, 0, 0, 0]),
        (19, 19, [0, 0, 0, 3, 3, 2, 1, 0]),
        (20, 4, [0, 0, 3, 4, 5, 4, 4, 0, 0, 0, 0, 0, 0, 0, 0, 3, 3, 2, 2, 1, 0, 0]),
        (21, 5, [0, 4, 0, 0, 4, 5, 4, 5, 4, 3, 4, 3, 3, 2, 3, 2, 0, 0, 2, 0]),
        (22, 5, [0, 4, 0, None, None, 0, 0, 4, 3, 4, 3, 3, 2, 0, 0, None, None, 0, 2, 0]),
    ]
    for y, x0, idxs in cradle_collar:
        put_row(img, y, x0, straw, idxs)

    # Woven vertical/diagonal rope ribs (y=22..24) with stoneware belly peeking through windows
    put_row(img, 22, 5, straw, [0, 4, 0, None, None, 0, 4, 0, 0, 3, 4, 0, 0, 0, 3, 0, None, None, 0, 2, 0])
    # Restore clean window outlines & blue belly glimpses across y=22..24
    for y in (22, 23, 24):
        # Outer left strut (x=5..6)
        put_px(img, 5, y, straw[0])
        put_px(img, 6, y, straw[4] if y < 24 else straw[3])
        put_px(img, 7, y, straw[0])
        # Window 1 (x=8): blue stoneware glimpse
        put_px(img, 8, y, blue[3] if y == 22 else blue[2])
        # Left-mid strut (x=9..11)
        put_px(img, 9, y, straw[0])
        put_px(img, 10, y, straw[5] if y == 22 else straw[4])
        put_px(img, 11, y, straw[0])
        # Window 2 (x=12..13): blue stoneware glimpse
        put_px(img, 12, y, blue[3] if y == 22 else blue[2])
        put_px(img, 13, y, blue[2])
        # Center strut (x=14..16)
        put_px(img, 14, y, straw[0])
        put_px(img, 15, y, straw[4] if y == 22 else straw[3])
        put_px(img, 16, y, straw[0])
        # Window 3 (x=17..18): shaded blue stoneware glimpse
        put_px(img, 17, y, blue[2] if y == 22 else blue[1])
        put_px(img, 18, y, blue[1])
        # Right-mid strut (x=19..21)
        put_px(img, 19, y, straw[0])
        put_px(img, 20, y, straw[3] if y == 22 else straw[2])
        put_px(img, 21, y, straw[0])
        # Window 4 (x=22): deep blue stoneware shadow
        put_px(img, 22, y, blue[1])
        # Outer right strut (x=23..24)
        put_px(img, 23, y, straw[2] if y == 22 else straw[1])
        put_px(img, 24, y, straw[0])

    # Re-apply front upper collar overlap at y=22 center so collar curves smoothly
    put_row(img, 22, 10, straw, [4, 3, 4, 3, 4, 3, 3, 2, 2, 3])
    put_row(img, 23, 11, straw, [0, None, None, 0, None, 0, None, None, 0])

    # Heavy flat-bottomed double braided rope base pad (y=25..29)
    put_span(img, 25, 5, 24, straw[0])
    put_row(img, 26, 5, straw, [0, 5, 5, 4, 5, 4, 4, 3, 4, 4, 3, 3, 4, 3, 3, 2, 3, 2, 1, 0])
    put_row(img, 27, 5, straw, [0, 3, 2, 0, 3, 2, 0, 3, 2, 0, 2, 2, 0, 2, 1, 0, 2, 1, 0, 0])
    put_row(img, 28, 5, straw, [0, 4, 5, 4, 4, 4, 3, 3, 4, 3, 3, 2, 3, 2, 2, 2, 1, 2, 1, 0])
    put_span(img, 29, 6, 23, straw[0])

    return img


def draw_stowed_bosuns_chair():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    straw = PAL["straw"]
    brick = PAL["brick"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Quay contact shadow beneath plank, outward rope loops, and drooping pocket
    put_span(img, 12, 7, 24, ink[0])
    put_span(img, 13, 3, 8, pave[0])
    put_span(img, 13, 4, 7, ink[0])
    put_span(img, 13, 23, 28, pave[0])
    put_span(img, 13, 24, 27, ink[0])
    put_span(img, 14, 9, 22, pave[0])
    put_span(img, 14, 11, 20, ink[0])

    # 2. Short tarred plank seat lying flat on the quay (x=7..24, y=2..11)
    # Top outline & top tarred wood plane (y=2..7)
    put_span(img, 2, 8, 23, dw[0])
    plank_top = [
        (3, 7, [0, 5, 5, 5, 4, 5, 4, 4, 4, 4, 3, 4, 3, 3, 3, 3, 2, 0]),
        (4, 7, [0, 0, 4, 3, 4, 4, 3, 2, 3, 4, 4, 3, 2, 3, 3, 0, 2, 0]),
        (5, 7, [0, 4, 5, 4, 3, 3, 4, 4, 3, 3, 2, 3, 3, 2, 2, 3, 2, 0]),
        (6, 7, [0, 0, 4, 4, 5, 4, 3, 3, 4, 3, 3, 3, 2, 2, 3, 0, 2, 0]),
        (7, 7, [0, 5, 5, 5, 4, 4, 4, 4, 3, 3, 3, 3, 3, 3, 4, 4, 3, 0]),
    ]
    for y, x0, idxs in plank_top:
        put_row(img, y, x0, dw, idxs)

    # Plank front face thickness (y=8..11)
    put_row(img, 8, 7, dw, [0, 3, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 2, 1, 0])
    put_row(img, 9, 7, dw, [0, 2, 2, 1, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0])
    put_row(img, 10, 7, dw, [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0])
    put_span(img, 11, 7, 24, dw[0])

    # 3. Two thick rope loops folded outward on the quay (left x=1..9, right x=22..30)
    left_rope = [
        (3, 4, [0, 0, 0, 0]),
        (4, 2, [0, 0, 5, 4, 5, 4, 3]),
        (5, 1, [0, 5, 5, 4, 3, 0, 0, 0]),
        (6, 1, [0, 5, 4, 0, None, None, 0, 4]),
        (7, 1, [0, 5, 3, 0, None, None, 0, 4, 0]),
        (8, 1, [0, 4, 3, 0, None, None, 0, 3, 0]),
        (9, 1, [0, 4, 2, 0, None, 0, 3, 2, 0]),
        (10, 1, [0, 3, 4, 3, 4, 3, 2, 0]),
        (11, 2, [0, 2, 3, 3, 2, 1, 0]),
        (12, 3, [0, 0, 0, 0, 0]),
    ]
    for y, x0, idxs in left_rope:
        put_row(img, y, x0, straw, idxs)
    # Crisp dark drilled bridle hole rims on left plank end
    put_px(img, 9, 4, dw[0])
    put_px(img, 9, 6, dw[0])

    right_rope = [
        (3, 24, [0, 0, 0, 0]),
        (4, 23, [3, 4, 5, 4, 4, 0, 0]),
        (5, 23, [0, 0, 0, 3, 4, 4, 3, 0]),
        (6, 23, [3, 0, None, None, 0, 4, 3, 0]),
        (7, 22, [0, 3, 0, None, None, 0, 4, 2, 0]),
        (8, 22, [0, 2, 0, None, None, 0, 3, 2, 0]),
        (9, 22, [0, 2, 3, 0, None, 0, 3, 1, 0]),
        (10, 23, [0, 2, 3, 3, 2, 3, 2, 0]),
        (11, 23, [0, 1, 2, 2, 2, 1, 0]),
        (12, 24, [0, 0, 0, 0, 0]),
    ]
    for y, x0, idxs in right_rope:
        put_row(img, y, x0, straw, idxs)
    put_px(img, 22, 4, dw[0])
    put_px(img, 22, 6, dw[0])

    # 4. Broad rust-red canvas tool pocket draped over the front edge (x=10..21, y=5..13)
    pocket_rows = [
        # Tacked top anchor strip on plank top plane
        (5, 10, [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]),
        (6, 10, [0, 6, 4, 5, 4, 2, 5, 4, 4, 3, 5, 0]),
        # Folded canvas bend over front edge + two open dark pocket mouth slots (y=8)
        (7, 10, [0, 5, 6, 6, 5, 4, 5, 5, 4, 4, 3, 0]),
        (8, 10, [0, 1, 0, 0, 1, 4, 3, 1, 0, 0, 1, 0]),
        # Rolled front pocket rim & pleated twin bulging tool pouches
        (9, 10, [0, 5, 6, 5, 4, 3, 4, 5, 4, 4, 3, 0]),
        (10, 10, [0, 4, 5, 5, 4, 2, 3, 4, 4, 3, 2, 0]),
        (11, 10, [0, 4, 4, 4, 3, 1, 2, 3, 3, 3, 2, 0]),
        (12, 10, [0, 2, 3, 3, 2, 1, 1, 2, 2, 2, 1, 0]),
        (13, 10, [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]),
    ]
    for y, x0, idxs in pocket_rows:
        put_row(img, y, x0, brick, idxs)

    return img


def draw_skate_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    teal = PAL["teal"]
    midori = PAL["midori"]
    straw = PAL["straw"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow beneath sandstone plinth
    put_span(img, 29, 3, 28, pave[0])
    put_span(img, 29, 5, 26, ink[0])
    put_span(img, 30, 6, 25, pave[0])

    # 2. Low sandstone plinth (x=3..28, y=10..28)
    # Top plane (y=10..18)
    put_span(img, 10, 5, 26, cedar[0])
    put_row(img, 11, 4, cedar, [0] + [6] * 8 + [5] * 8 + [4] * 6 + [0])
    for y in range(12, 18):
        put_px(img, 3, y, cedar[0])
        put_px(img, 28, y, cedar[0])
        for x in range(4, 28):
            if x == 4 or y == 12:
                c = cedar[6] if x < 16 else cedar[5]
            elif x + y < 27:
                c = cedar[5]
            elif x + y < 35:
                c = cedar[4]
            else:
                c = cedar[3]
            put_px(img, x, y, c)

    # Subtle dressed sandstone slab joint & inset border on visible top corners
    for y in range(13, 18):
        put_px(img, 5, y, cedar[4])
        put_px(img, 26, y, cedar[3])
    put_span(img, 16, 5, 11, cedar[4])
    put_span(img, 16, 20, 26, cedar[3])

    # Front rim / cornice molding (y=18..20)
    put_row(img, 18, 3, cedar, [0] + [6] * 10 + [5] * 8 + [4] * 6 + [0])
    put_row(img, 19, 3, cedar, [0] + [4] * 10 + [3] * 8 + [2] * 6 + [0])
    put_row(img, 20, 3, cedar, [0] + [1] * 19 + [0] * 6)

    # Carved sandstone block front face (y=21..25, x=4..27)
    for y in range(21, 26):
        put_px(img, 4, y, cedar[0])
        put_px(img, 27, y, cedar[0])
        for x in range(5, 27):
            base = cedar[4] if x < 12 else (cedar[3] if x < 21 else cedar[2])
            put_px(img, x, y, base)

    # Left sunken carved panel (x=6..14, y=22..24)
    put_span(img, 22, 6, 14, cedar[2])
    put_px(img, 6, 23, cedar[2])
    put_px(img, 6, 24, cedar[2])
    put_span(img, 23, 7, 13, cedar[3])
    put_span(img, 24, 7, 14, cedar[4])
    put_px(img, 14, 23, cedar[5])

    # Central masonry block joint (x=15..16)
    for y in range(21, 26):
        put_px(img, 15, y, cedar[1])
        put_px(img, 16, y, cedar[4] if y < 24 else cedar[3])

    # Right sunken carved panel (x=18..25, y=22..24)
    put_span(img, 22, 18, 25, cedar[1])
    put_px(img, 18, 23, cedar[1])
    put_px(img, 18, 24, cedar[1])
    put_span(img, 23, 19, 24, cedar[2])
    put_span(img, 24, 19, 25, cedar[3])
    put_px(img, 25, 23, cedar[3])

    # Stepped plinth base foot (y=26..28, x=3..28)
    put_row(img, 26, 3, cedar, [0] + [5] * 8 + [4] * 9 + [3] * 4 + [2] * 3 + [0])
    put_row(img, 27, 3, cedar, [0] + [3] * 8 + [2] * 9 + [1] * 7 + [0])
    put_span(img, 28, 3, 28, cedar[0])

    # 3. Cast shadow of bronze wings & tail onto sandstone top plane
    shadow_spans = [
        (13, 4, 6),
        (13, 25, 27),
        (14, 5, 8),
        (14, 23, 27),
        (15, 7, 11),
        (15, 20, 25),
        (16, 9, 22),
        (17, 11, 19),
    ]
    for y, x0, x1 in shadow_spans:
        for x in range(x0, x1 + 1):
            put_px(img, x, y, cedar[1] if x > 14 else cedar[2])

    # 4. Verdigris bronze ray spreading two broad diamond-shaped wings (x=1..30, y=2..16)
    ray_rows = [
        (2, 15, [0, 0]),
        (3, 14, [0, 5, 4, 0]),
        (4, 13, [0, 5, 5, 4, 3, 0]),
        (5, 11, [0, 0, 5, 4, 5, 4, 3, 4, 0, 0]),
        (6, 9, [0, 0, 5, 4, 0, 5, 5, 4, 3, 0, 3, 4, 0, 0]),
        (7, 7, [0, 0, 5, 5, 4, 4, 1, 4, 5, 3, 2, 1, 3, 3, 4, 3, 0, 0]),
        (8, 5, [0, 0, 5, 5, 4, 4, 4, 3, 3, 4, 5, 2, 3, 3, 3, 3, 3, 3, 2, 2, 0, 0]),
        (9, 3, [0, 0, 5, 5, 4, 4, 4, 3, 4, 3, 2, 4, 5, 2, 2, 3, 3, 2, 3, 2, 2, 2, 1, 1, 0, 0]),
        (10, 1, [0, 0, 5, 4, 4, 4, 3, 4, 3, 3, 3, 2, 4, 4, 2, 2, 3, 2, 3, 2, 2, 2, 2, 2, 1, 1, 1, 1, 0, 0]),
        (11, 1, [0, 4, 4, 3, 3, 3, 3, 3, 3, 3, 2, 2, 3, 5, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 0]),
        (12, 3, [0, 0, 2, 2, 3, 3, 3, 2, 2, 2, 4, 4, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 0, 0]),
        (13, 5, [0, 0, 1, 2, 2, 2, 2, 2, 4, 5, 2, 1, 1, 2, 1, 1, 1, 1, 0, 0]),
        (14, 7, [0, 0, 1, 1, 2, 1, 3, 4, 2, 1, 1, 1, 1, 1, 0, 0]),
        (15, 9, [0, 0, None, 0, 3, 4, 4, 2, 2, 0, None, 0, 0]),
        (16, 12, [0, 4, 3, 0, None, 0]),
    ]
    for y, x0, idxs in ray_rows:
        put_row(img, y, x0, teal, idxs)

    # Subtle weathered patina & rubbed bronze dorsal spine tubercles
    put_px(img, 15, 8, straw[3])
    put_px(img, 15, 10, straw[3])
    put_px(img, 15, 12, straw[3])
    put_px(img, 8, 9, midori[5])
    put_px(img, 10, 10, midori[5])
    put_px(img, 20, 9, midori[4])
    put_px(img, 22, 10, midori[3])

    # 5. Curved verdigris bronze tail sweeping out and fixed along the front rim (y=16..19, x=11..26)
    put_row(img, 16, 25, teal, [0, 0])
    put_row(img, 17, 11, teal, [0, 5, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 2, 0])
    put_row(img, 18, 11, teal, [0, 4, 5, 5, 4, 4, 4, 4, 3, 3, 3, 3, 2, 2, 0])
    put_span(img, 19, 12, 24, teal[0])

    # Two iron/steel mounting brackets clamping the curved tail along the front rim
    put_px(img, 16, 17, steel[0])
    put_px(img, 16, 18, steel[5])
    put_px(img, 16, 19, steel[0])

    put_px(img, 21, 17, steel[0])
    put_px(img, 21, 18, steel[4])
    put_px(img, 21, 19, steel[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-cargo-pitcher", (32, 32), draw_cargo_pitcher()),
        ("fa-harbor-stowed-bosuns-chair", (32, 16), draw_stowed_bosuns_chair()),
        ("fa-harbor-skate-statue", (32, 32), draw_skate_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()