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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {rgba[:3] for ramp in RAMPS.values() for rgba in ramp}


def C(ramp_name, idx):
    return RAMPS[ramp_name][idx]


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def fill_rect(img, draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_shelf_book(img, x0, width, y_top, y_bot, ramp_name, band_color=None, shaded=False):
    ramp = RAMPS[ramp_name]
    n = len(ramp)
    page_top_l = C("cream", 5 if shaded else 6)
    page_top_r = C("cream", 4 if shaded else 5)

    if width == 3:
        px(img, x0, y_top, page_top_l)
        px(img, x0 + 1, y_top, page_top_r)
        px(img, x0 + 2, y_top, ramp[max(0, min(n - 1, 1))])

        c_left = ramp[min(n - 1, 3 if shaded else 4)]
        c_mid = ramp[min(n - 1, 2 if shaded else 3)]
        c_sep = ramp[1 if not shaded else 0]
        vline(img, x0, y_top + 1, y_bot, c_left)
        vline(img, x0 + 1, y_top + 1, y_bot, c_mid)
        vline(img, x0 + 2, y_top + 1, y_bot, c_sep)

        if band_color is not None and (y_bot - y_top) >= 4:
            px(img, x0, y_top + 2, band_color)
            px(img, x0 + 1, y_top + 2, band_color)
            if (y_bot - y_top) >= 5:
                px(img, x0, y_bot - 1, band_color)
                px(img, x0 + 1, y_bot - 1, band_color)
    elif width == 2:
        px(img, x0, y_top, page_top_l)
        px(img, x0 + 1, y_top, ramp[max(0, min(n - 1, 1))])

        c_left = ramp[min(n - 1, 3 if shaded else 4)]
        c_sep = ramp[1 if not shaded else 0]
        vline(img, x0, y_top + 1, y_bot, c_left)
        vline(img, x0 + 1, y_top + 1, y_bot, c_sep)

        if band_color is not None and (y_bot - y_top) >= 4:
            px(img, x0, y_top + 2, band_color)


def draw_whale_spout_bookrack():
    """Draw fa-library-whale-spout-bookrack (32x48) in strict 3/4 top-down view."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow on the floor (top-left lighting -> slight bottom-right shift)
    hline(img, 4, 28, 47, C("pavement", 0))
    hline(img, 4, 8, 47, C("asphalt", 0))
    hline(img, 23, 28, 47, C("asphalt", 0))
    hline(img, 9, 22, 46, C("asphalt", 0))
    vline(img, 29, 44, 46, C("pavement", 0))

    # 2. Wooden plinth & bracket feet (y=43..46, x=3..28)
    px(img, 3, 43, C("blue", 0))
    hline(img, 4, 15, 43, C("blue", 4))
    hline(img, 16, 26, 43, C("blue", 3))
    px(img, 27, 43, C("blue", 2))
    px(img, 28, 43, C("blue", 0))

    px(img, 3, 44, C("blue", 0))
    hline(img, 4, 14, 44, C("blue", 3))
    hline(img, 15, 25, 44, C("blue", 2))
    hline(img, 26, 27, 44, C("blue", 1))
    px(img, 28, 44, C("blue", 0))

    # Scalloped center apron bottom outline
    hline(img, 9, 22, 45, C("blue", 0))

    # Left bracket foot (x=3..8, y=45..46)
    px(img, 3, 45, C("blue", 0))
    hline(img, 4, 6, 45, C("blue", 3))
    px(img, 7, 45, C("blue", 2))
    px(img, 8, 45, C("blue", 0))
    hline(img, 3, 8, 46, C("blue", 0))

    # Right bracket foot (x=23..28, y=45..46)
    px(img, 23, 45, C("blue", 0))
    hline(img, 24, 25, 45, C("blue", 2))
    hline(img, 26, 27, 45, C("blue", 1))
    px(img, 28, 45, C("blue", 0))
    hline(img, 23, 28, 46, C("blue", 0))

    # 3. Main straight bookcase body (x=4..27, y=17..42) - strictly straight vertical stiles, no side arms
    fill_rect(img, draw, 7, 17, 24, 42, C("darkwood", 2))
    for plank_x in (10, 14, 18, 22):
        vline(img, plank_x, 17, 42, C("darkwood", 1))

    # Cast shadows under cornice and shelves
    for sy in (17, 26, 35):
        hline(img, 7, 24, sy, C("darkwood", 0))

    # Left vertical wooden stile (x=4..6)
    vline(img, 4, 17, 42, C("blue", 0))
    vline(img, 5, 17, 29, C("blue", 4))
    vline(img, 5, 30, 42, C("blue", 3))
    vline(img, 6, 17, 42, C("blue", 2))
    for gy in (21, 30, 39):
        px(img, 5, gy, C("blue", 2))

    # Right vertical wooden stile (x=25..27)
    vline(img, 25, 17, 42, C("blue", 1))
    vline(img, 26, 17, 29, C("blue", 2))
    vline(img, 26, 30, 42, C("blue", 1))
    vline(img, 27, 17, 42, C("blue", 0))
    for sy in (17, 26, 35):
        px(img, 25, sy, C("blue", 0))

    # Straight horizontal shelves (Shelf 1 at y=24..25, Shelf 2 at y=33..34)
    for shelf_y in (24, 33):
        # Visible 3/4 shelf top edge
        hline(img, 6, 16, shelf_y, C("blue", 4))
        hline(img, 17, 24, shelf_y, C("blue", 3))
        px(img, 25, shelf_y, C("blue", 2))
        # Shelf front thickness
        hline(img, 6, 15, shelf_y + 1, C("blue", 2))
        hline(img, 16, 25, shelf_y + 1, C("blue", 1))

    # Books on Shelf 1 (standing on y=23, x=7..24)
    draw_shelf_book(img, 7, 3, 18, 23, "cream", C("yellow", 3), shaded=False)
    draw_shelf_book(img, 10, 2, 19, 23, "aka", C("yellow", 4), shaded=False)
    draw_shelf_book(img, 12, 3, 18, 23, "cream", C("cream", 1), shaded=False)
    draw_shelf_book(img, 15, 2, 18, 23, "teal", C("cream", 4), shaded=False)
    draw_shelf_book(img, 17, 3, 19, 23, "cream", C("yellow", 2), shaded=True)
    draw_shelf_book(img, 20, 2, 18, 23, "cha", C("yellow", 3), shaded=True)
    draw_shelf_book(img, 22, 3, 19, 23, "cream", C("cream", 1), shaded=True)

    # Books on Shelf 2 (standing on y=32, x=7..24)
    draw_shelf_book(img, 7, 2, 27, 32, "teal", C("yellow", 3), shaded=False)
    draw_shelf_book(img, 9, 3, 27, 32, "cream", C("aka", 3), shaded=False)
    draw_shelf_book(img, 12, 2, 28, 32, "cream", C("yellow", 3), shaded=False)
    draw_shelf_book(img, 14, 3, 27, 32, "wood", C("yellow", 4), shaded=False)
    draw_shelf_book(img, 17, 3, 27, 32, "cream", C("cream", 1), shaded=True)
    draw_shelf_book(img, 20, 2, 28, 32, "aka", C("yellow", 2), shaded=True)
    draw_shelf_book(img, 22, 3, 27, 32, "cream", C("yellow", 2), shaded=True)

    # Heavy folio books on Shelf 3 (standing on y=42, x=7..24)
    draw_shelf_book(img, 7, 3, 36, 42, "cream", C("yellow", 3), shaded=False)
    draw_shelf_book(img, 10, 3, 37, 42, "cream", C("yellow", 3), shaded=False)
    draw_shelf_book(img, 13, 3, 36, 42, "navy", C("yellow", 4), shaded=False)
    draw_shelf_book(img, 16, 3, 36, 42, "cream", C("aka", 2), shaded=True)
    draw_shelf_book(img, 19, 3, 37, 42, "cha", C("yellow", 2), shaded=True)
    draw_shelf_book(img, 22, 3, 36, 42, "cream", C("cream", 1), shaded=True)

    # 4. Horizontal front upper cornice bar (x=3..28, y=14..16)
    px(img, 3, 14, C("blue", 0))
    hline(img, 4, 15, 14, C("blue", 5))
    hline(img, 16, 24, 14, C("blue", 4))
    hline(img, 25, 27, 14, C("blue", 3))
    px(img, 28, 14, C("blue", 0))

    px(img, 3, 15, C("blue", 0))
    hline(img, 4, 14, 15, C("blue", 3))
    hline(img, 15, 24, 15, C("blue", 2))
    hline(img, 25, 27, 15, C("blue", 1))
    px(img, 28, 15, C("blue", 0))

    hline(img, 4, 27, 16, C("blue", 0))
    hline(img, 5, 6, 16, C("blue", 1))

    # 5. 3/4 Top plane deck + Carved fountain-spout fan pediment + Deep V book cradle (y=1..13)
    # Top horizontal cabinet deck (x=4..27, y=8..13)
    fill_rect(img, draw, 5, 9, 15, 13, C("blue", 4))
    fill_rect(img, draw, 16, 9, 26, 13, C("blue", 3))
    hline(img, 5, 15, 9, C("blue", 3))
    hline(img, 16, 26, 9, C("blue", 2))
    # Side rim moldings of top plane
    vline(img, 4, 5, 13, C("blue", 0))
    vline(img, 5, 10, 13, C("blue", 5))
    vline(img, 26, 10, 13, C("blue", 2))
    vline(img, 27, 5, 13, C("blue", 0))

    # Solid carved fountain-spout fan pediment backplate (y=1..9, x=4..27)
    hline(img, 9, 13, 1, C("blue", 0))
    hline(img, 18, 22, 1, C("blue", 0))

    px(img, 7, 2, C("blue", 0))
    px(img, 8, 2, C("blue", 0))
    hline(img, 9, 13, 2, C("blue", 5))
    px(img, 14, 2, C("blue", 0))
    hline(img, 15, 16, 2, C("blue", 0))
    px(img, 17, 2, C("blue", 0))
    hline(img, 18, 22, 2, C("blue", 4))
    px(img, 23, 2, C("blue", 0))
    px(img, 24, 2, C("blue", 0))

    hline(img, 5, 6, 3, C("blue", 0))
    hline(img, 7, 9, 3, C("blue", 5))
    hline(img, 10, 13, 3, C("blue", 4))
    hline(img, 14, 17, 3, C("blue", 2))
    hline(img, 18, 21, 3, C("blue", 3))
    hline(img, 22, 24, 3, C("blue", 4))
    hline(img, 25, 26, 3, C("blue", 0))

    px(img, 4, 4, C("blue", 0))
    hline(img, 5, 6, 4, C("blue", 5))
    hline(img, 7, 24, 4, C("blue", 2))
    hline(img, 25, 26, 4, C("blue", 3))
    px(img, 27, 4, C("blue", 0))

    fill_rect(img, draw, 5, 5, 26, 9, C("blue", 2))

    # Carved fountain-fan ribs & outward relief curls within the solid pediment (left wing x=5..11)
    left_curl_hi = [(11, 3), (9, 3), (7, 4), (6, 5), (5, 6), (5, 7), (6, 8), (7, 8), (8, 7), (7, 6)]
    for cx, cy in left_curl_hi:
        px(img, cx, cy, C("blue", 5 if cy <= 5 else 4))
    left_flute_dark = [(10, 4), (8, 4), (7, 5), (6, 6), (6, 7), (7, 9), (9, 5), (9, 8)]
    for cx, cy in left_flute_dark:
        px(img, cx, cy, C("blue", 1))
    for cx, cy in [(12, 4), (10, 5), (9, 6), (8, 9)]:
        px(img, cx, cy, C("blue", 4))

    # Carved fountain-fan ribs & outward relief curls within the solid pediment (right wing x=20..26)
    right_curl_hi = [(20, 3), (22, 3), (24, 4), (25, 5), (26, 6), (26, 7), (25, 8), (24, 8), (23, 7), (24, 6)]
    for cx, cy in right_curl_hi:
        px(img, cx, cy, C("blue", 4 if cy <= 5 else 3))
    right_flute_dark = [(21, 4), (23, 4), (24, 5), (25, 6), (25, 7), (24, 9), (22, 5), (22, 8)]
    for cx, cy in right_flute_dark:
        px(img, cx, cy, C("blue", 1))
    for cx, cy in [(19, 4), (21, 5), (22, 6), (23, 9)]:
        px(img, cx, cy, C("blue", 3))

    # Upright cream-spined volumes filling the deep V cradle (x=10..21, y=4..13)
    # Volume 1 (outer-left in V, x=10..12, y=5..10)
    hline(img, 10, 12, 5, C("cream", 0))
    px(img, 10, 6, C("cream", 6))
    px(img, 11, 6, C("cream", 6))
    px(img, 12, 6, C("cream", 4))
    vline(img, 10, 7, 10, C("cream", 5))
    vline(img, 11, 7, 10, C("cream", 4))
    vline(img, 12, 7, 10, C("cream", 1))
    px(img, 10, 8, C("yellow", 3))
    px(img, 11, 8, C("yellow", 3))

    # Volume 2 (inner-left deep V, x=13..15, y=4..13)
    hline(img, 13, 15, 4, C("cream", 0))
    px(img, 13, 5, C("cream", 6))
    px(img, 14, 5, C("cream", 6))
    px(img, 15, 5, C("cream", 4))
    vline(img, 13, 6, 13, C("cream", 5))
    vline(img, 14, 6, 13, C("cream", 4))
    vline(img, 15, 6, 13, C("cream", 1))
    for by in (7, 11):
        px(img, 13, by, C("yellow", 3))
        px(img, 14, by, C("yellow", 3))

    # Volume 3 (inner-right deep V, x=16..18, y=4..13)
    hline(img, 16, 18, 4, C("cream", 0))
    px(img, 16, 5, C("cream", 6))
    px(img, 17, 5, C("cream", 5))
    px(img, 18, 5, C("cream", 3))
    vline(img, 16, 6, 13, C("cream", 4))
    vline(img, 17, 6, 13, C("cream", 3))
    vline(img, 18, 6, 13, C("cream", 1))
    px(img, 16, 8, C("cream", 2))
    px(img, 17, 8, C("cream", 2))
    px(img, 16, 11, C("yellow", 3))
    px(img, 17, 11, C("yellow", 3))

    # Volume 4 (outer-right in V, x=19..21, y=5..10)
    hline(img, 19, 21, 5, C("cream", 0))
    px(img, 19, 6, C("cream", 5))
    px(img, 20, 6, C("cream", 4))
    px(img, 21, 6, C("cream", 2))
    vline(img, 19, 7, 10, C("cream", 4))
    vline(img, 20, 7, 10, C("cream", 3))
    vline(img, 21, 7, 10, C("cream", 0))
    px(img, 19, 8, C("yellow", 2))
    px(img, 20, 8, C("yellow", 2))

    # Diagonal wooden V-cradle cheeks cradling the cream books in 3/4 view
    for i in range(6):
        # Left V-cheek sloping from (8,8) down to (13,13)
        lx, ly = 8 + i, 8 + i
        px(img, lx, ly, C("blue", 5))
        if ly + 1 <= 13:
            px(img, lx, ly + 1, C("blue", 3))
        if i < 5:
            px(img, lx + 1, ly, C("blue", 1))

        # Right V-cheek sloping from (23,8) down to (18,13)
        rx, ry = 23 - i, 8 + i
        px(img, rx, ry, C("blue", 3))
        if ry + 1 <= 13:
            px(img, rx, ry + 1, C("blue", 2))
        if i < 5:
            px(img, rx - 1, ry, C("blue", 0))

    return img


def cubic_bezier(p0, p1, p2, p3, t):
    u = 1.0 - t
    x = (u ** 3) * p0[0] + 3 * (u ** 2) * t * p1[0] + 3 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0]
    y = (u ** 3) * p0[1] + 3 * (u ** 2) * t * p1[1] + 3 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1]
    return x, y


def draw_ink_drop_pouffe():
    """Draw fa-library-ink-drop-pouffe (32x32) in strict 3/4 top-down view."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Horizontal squat ink-drop cushion lying on the floor:
    # Wide rounded plump front/left cushion tapering to a bent point at the back-right (25, 6)
    p0 = (12.2, 13.2)
    p1 = (18.0, 12.6)
    p2 = (21.5, 6.8)
    p3 = (25.5, 6.0)

    top_mask = set()
    body_mask = set()

    steps = 90
    v_steps = 24
    for i in range(steps + 1):
        t = i / float(steps)
        sx, sy = cubic_bezier(p0, p1, p2, p3, t)
        taper = (1.0 - t) ** 1.15
        rx = 0.85 + 9.0 * taper
        ry = 0.65 + 4.55 * taper
        drop = 2.0 + 6.3 * taper

        for y in range(4, 29):
            for x in range(2, 28):
                dx = (x - sx) / rx
                dy = (y - sy) / ry
                if dx * dx + dy * dy <= 1.0:
                    top_mask.add((x, y))

        for j in range(v_steps + 1):
            s = j / float(v_steps)
            cy = sy + s * drop
            bulge = 0.75 * math.sin(math.pi * s) * (1.0 - 0.65 * t)
            rx_b = rx + bulge
            ry_b = ry + 0.25 * bulge
            for y in range(4, 29):
                for x in range(2, 28):
                    dx = (x - sx) / rx_b
                    dy = (y - cy) / ry_b
                    if dx * dx + dy * dy <= 1.0:
                        body_mask.add((x, y))

    # 1. Grounded opaque contact shadow under the cushion & tapering tail
    for x, y in body_mask:
        for sx_off, sy_off, col in (
            (0, 1, C("asphalt", 0)),
            (1, 1, C("pavement", 0)),
        ):
            nx, ny = x + sx_off, y + sy_off
            if (nx, ny) not in body_mask and 0 <= nx < 32 and 0 <= ny < 32:
                if ny >= 25 and sx_off == 0:
                    px(img, nx, ny, C("asphalt", 0))
                else:
                    # Do not overwrite inner asphalt shadow with lighter pavement shadow
                    if img.getpixel((nx, ny))[3] == 0:
                        px(img, nx, ny, col)

    # Identify outer boundary pixels of the velvet cushion
    outline_mask = set()
    for x, y in body_mask:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in body_mask:
                outline_mask.add((x, y))
                break

    # Precompute column top/bottom bounds for body and top seat plane
    y_front_top = {}
    y_bot_body = {}
    for x in range(2, 28):
        tops = [y for (px_x, y) in top_mask if px_x == x]
        if tops:
            y_front_top[x] = max(tops)
        bots = [y for (px_x, y) in body_mask if px_x == x]
        if bots:
            y_bot_body[x] = max(bots)

    # 2. Shade dark blue velvet top seat plane & plump vertical front bolster
    for x, y in sorted(body_mask):
        if (x, y) in outline_mask:
            px(img, x, y, C("navy", 0))
            continue

        yf = y_front_top.get(x, 14)
        yb = y_bot_body.get(x, 26)

        if (x, y) in top_mask and y <= yf - 2:
            # Top seat plane: matte velvet shading lit from top-left (no wet slime highlights)
            light = -(x - 11.5) * 0.11 - (y - 11.0) * 0.16
            if light > 0.55:
                col = C("navy", 4)
            elif light > -0.25:
                col = C("navy", 3)
            elif light > -1.05:
                col = C("navy", 2)
            else:
                col = C("navy", 1)
            px(img, x, y, col)
        else:
            # Vertical upholstered front/side bolster wall
            near_bottom = y >= yb - 1
            if x <= 8:
                col = C("navy", 2 if near_bottom else 3)
            elif x <= 14:
                col = C("navy", 1 if near_bottom else 2)
            elif x <= 19:
                col = C("navy", 1) if not near_bottom else C("ink", 1)
            else:
                col = C("ink", 1) if not near_bottom else C("navy", 0)
            px(img, x, y, col)

    # 3. Stitched gore seams & central tufted fabric button on top seat plane
    gore_seams = [
        [(11, 11), (10, 11), (9, 10), (8, 10), (7, 9), (6, 9)],
        [(11, 13), (10, 14), (9, 15), (8, 16)],
        [(14, 13), (15, 14), (16, 15), (17, 16)],
        [(14, 12), (16, 11), (18, 10), (20, 9), (22, 8), (24, 7)],
    ]
    for seam in gore_seams:
        for idx, (sx, sy) in enumerate(seam):
            if (sx, sy) in body_mask and (sx, sy) not in outline_mask:
                px(img, sx, sy, C("navy", 1))
                # Soft velvet puff ridge adjacent to seam
                if (sx, sy - 1) in top_mask and (sx, sy - 1) not in outline_mask:
                    px(img, sx, sy - 1, C("navy", 4 if sx <= 15 else 3))
                # Delicate cream top-stitching along the velvet seam
                if idx % 2 == 1 and (sx + 1, sy) in top_mask and (sx + 1, sy) not in outline_mask:
                    px(img, sx, sy, C("cream", 3 if sx <= 16 else 2))

    # Central tufted dimple & covered button at (12..13, 12..13)
    for dx, dy in ((-1, 0), (0, -1), (2, 0), (1, -1), (0, 2), (1, 2)):
        tx, ty = 12 + dx, 12 + dy
        if (tx, ty) in top_mask:
            px(img, tx, ty, C("navy", 1))
    px(img, 12, 12, C("cream", 5))
    px(img, 13, 12, C("cream", 3))
    px(img, 12, 13, C("cream", 2))
    px(img, 13, 13, C("navy", 0))

    # 4. Vertical pleated upholstery seams & lower cream stitched piping on front bolster
    for pleat_x in (8, 13, 17):
        yf = y_front_top.get(pleat_x, 17)
        yb = y_bot_body.get(pleat_x, 26)
        for py in range(yf + 2, yb):
            if (pleat_x, py) in body_mask and (pleat_x, py) not in outline_mask:
                px(img, pleat_x, py, C("navy", 0 if pleat_x >= 17 else 1))
                if (py - yf) in (3, 5):
                    px(img, pleat_x, py, C("cream", 2 if pleat_x <= 13 else 1))
                if pleat_x + 1 <= 18 and (pleat_x + 1, py) not in outline_mask:
                    px(img, pleat_x + 1, py, C("navy", 3 if pleat_x == 8 else 2))

    # Subtle stitched base piping 1px above bottom outline
    for x in range(5, 21):
        yb = y_bot_body.get(x)
        if yb is not None and (x, yb - 1) in body_mask and (x, yb - 1) not in outline_mask:
            if x % 2 == 1:
                px(img, x, yb - 1, C("cream", 3 if x <= 11 else (2 if x <= 16 else 1)))

    # 5. Broad cream welted seam following the rounded front of the seat (x=3..22) + tail piping
    for x in range(3, 26):
        yf = y_front_top.get(x)
        if yf is None:
            continue
        if x <= 22:
            if x == 3 or x == 22 or (x, yf) in outline_mask:
                px(img, x, yf - 1, C("cream", 0))
                px(img, x, yf, C("cream", 0))
                if x == 3 and (x + 1, yf) in body_mask:
                    px(img, x, yf, C("cream", 0))
            else:
                # Upper crease above broad welt
                if (x, yf - 2) in body_mask and (x, yf - 2) not in outline_mask:
                    px(img, x, yf - 2, C("navy", 1))
                # Broad 2px cream seam following rounded front
                top_c = C("cream", 6 if x <= 9 else (5 if x <= 15 else 4))
                bot_c = C("cream", 4 if x <= 9 else (3 if x <= 15 else 2))
                if x in (6, 9, 12, 15, 18):
                    bot_c = C("cream", 2 if x <= 12 else 1)
                px(img, x, yf - 1, top_c)
                px(img, x, yf, bot_c)
                # Shadow tuck beneath broad cream seam
                if (x, yf + 1) in body_mask and (x, yf + 1) not in outline_mask:
                    px(img, x, yf + 1, C("navy", 0))
        else:
            # Narrowing cream piping continuing up the bent back tail point
            if (x, yf) not in outline_mask:
                px(img, x, yf, C("cream", 2))

    # Ensure crisp bent tip pixels at (25..26, 6) connect cleanly to the tassel
    px(img, 25, 5, C("navy", 0))
    px(img, 25, 6, C("navy", 2))
    px(img, 25, 7, C("navy", 1))
    px(img, 25, 8, C("navy", 0))

    # 6. Braided cream & gold tassel hanging from the bent top point (x=25..29, y=5..13)
    # Cord loop & knot at point
    px(img, 26, 5, C("yellow", 0))
    px(img, 27, 5, C("yellow", 0))
    px(img, 26, 6, C("yellow", 4))
    px(img, 27, 6, C("yellow", 5))
    px(img, 28, 6, C("yellow", 0))

    px(img, 26, 7, C("yellow", 0))
    px(img, 27, 7, C("yellow", 3))
    px(img, 28, 7, C("yellow", 2))
    px(img, 29, 7, C("yellow", 0))

    # Tassel wrapped collar
    px(img, 26, 8, C("cream", 0))
    px(img, 27, 8, C("cream", 5))
    px(img, 28, 8, C("cream", 3))
    px(img, 29, 8, C("cream", 0))

    # Flared tassel fringe skirt (y=9..12)
    fringe_rows = [
        (9, [C("cream", 0), C("cream", 5), C("yellow", 4), C("cream", 2), C("cream", 0)]),
        (10, [C("cream", 0), C("cream", 5), C("cream", 3), C("yellow", 2), C("cream", 0)]),
        (11, [C("cream", 0), C("yellow", 4), C("cream", 4), C("cream", 1), C("cream", 0)]),
        (12, [C("cream", 0), C("cream", 4), C("yellow", 3), C("cream", 2), C("cream", 0)]),
    ]
    for fy, cols in fringe_rows:
        for idx, col in enumerate(cols):
            px(img, 25 + idx, fy, col)

    # Fringe bottom tips (y=13)
    px(img, 26, 13, C("cream", 0))
    px(img, 27, 13, C("yellow", 0))
    px(img, 28, 13, C("cream", 0))

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-whale-spout-bookrack", (32, 48), draw_whale_spout_bookrack()),
        ("fa-library-ink-drop-pouffe", (32, 32), draw_ink_drop_pouffe()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()