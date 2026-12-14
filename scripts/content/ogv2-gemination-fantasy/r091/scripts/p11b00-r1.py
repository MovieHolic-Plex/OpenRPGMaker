import os
import random
import sys
from PIL import Image

random.seed(0)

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
ALLOWED_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            px(img, x, y, color)


def draw_royal_glove_cabinet():
    """32x32 small walnut side table with domed kidney-curved top and one open
    drawer showing neatly folded white long gloves lying horizontally flat."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    w = RAMPS["wood"]
    cd = RAMPS["cedar"]
    wh = RAMPS["white"]
    yl = RAMPS["yellow"]
    sh = RAMPS["asphalt"]

    # 1. Soft opaque floor contact shadow under legs and table footprint
    hline(img, 7, 24, 26, sh[1])
    hline(img, 8, 10, 26, sh[0])
    hline(img, 21, 23, 26, sh[0])
    hline(img, 6, 25, 27, sh[1])
    hline(img, 8, 23, 27, sh[0])
    hline(img, 4, 27, 28, sh[1])
    hline(img, 5, 10, 28, sh[0])
    hline(img, 21, 26, 28, sh[0])
    hline(img, 3, 8, 29, sh[1])
    hline(img, 4, 7, 29, sh[0])
    hline(img, 23, 28, 29, sh[1])
    hline(img, 24, 27, 29, sh[0])
    hline(img, 4, 6, 30, sh[1])
    hline(img, 25, 27, 30, sh[1])

    # 2. Rear legs (visible under the open drawer in 3/4 view)
    for y in range(23, 26):
        px(img, 8, y, w[0])
        px(img, 9, y, w[1] if y == 23 else w[3])
        px(img, 10, y, w[0])

        px(img, 21, y, w[0])
        px(img, 22, y, w[1] if y == 23 else w[2])
        px(img, 23, y, w[0])
    hline(img, 8, 10, 26, w[0])
    hline(img, 21, 23, 26, w[0])

    # 3. Front legs (4..6 left, 25..27 right)
    for y in range(12, 29):
        px(img, 4, y, w[0])
        if y == 12:
            px(img, 5, y, w[1])
            px(img, 6, y, w[1])
        elif y <= 18:
            px(img, 5, y, w[5])
            px(img, 6, y, w[4])
        elif y == 24:
            # Turned spindle ring highlight
            px(img, 5, y, w[6])
            px(img, 6, y, w[0])
        else:
            px(img, 5, y, w[5] if y < 24 else w[4])
            px(img, 6, y, w[0])

        px(img, 27, y, w[0])
        if y == 12:
            px(img, 25, y, w[1])
            px(img, 26, y, w[1])
        elif y <= 18:
            px(img, 25, y, w[3])
            px(img, 26, y, w[2])
        elif y == 24:
            px(img, 25, y, w[0])
            px(img, 26, y, w[4])
        else:
            px(img, 25, y, w[0])
            px(img, 26, y, w[3] if y < 24 else w[2])
    hline(img, 4, 6, 29, w[0])
    hline(img, 25, 27, 29, w[0])

    # 4. Cabinet apron under overhanging top
    hline(img, 7, 24, 12, w[1])
    px(img, 7, 13, w[3])
    hline(img, 8, 23, 13, w[0])
    px(img, 24, 13, w[2])

    # 5. Pulled-forward shallow open drawer (x=7..24, y=14..22)
    for y in range(14, 19):
        px(img, 7, y, w[0])
        px(img, 8, y, w[5] if y < 18 else w[4])  # Left drawer wall top edge
        px(img, 23, y, w[4] if y < 18 else w[3])  # Right drawer wall top edge
        px(img, 24, y, w[0])

    # Warm cedar-lined drawer interior floor (x=9..22, y=14..18)
    hline(img, 9, 22, 14, cd[1])
    for y in range(15, 19):
        hline(img, 9, 15, y, cd[3])
        hline(img, 16, 22, y, cd[2])

    # Pair of neatly folded long white gloves lying horizontally flat inside drawer
    # Upper glove (lying horizontally left-to-right, x=10..20, y=14..15)
    px(img, 10, 14, wh[2])
    hline(img, 11, 17, 14, wh[4])
    hline(img, 18, 19, 14, wh[3])

    px(img, 10, 15, wh[5])  # Flared cuff end
    hline(img, 11, 16, 15, wh[6])  # Smooth lit long forearm
    hline(img, 17, 19, 15, wh[5])  # Smooth folded hand
    px(img, 20, 15, wh[4])  # Rounded horizontal tip

    # Horizontal fold separation & tucked thumb of second glove (y=16)
    px(img, 10, 16, wh[1])
    hline(img, 11, 17, 16, wh[2])
    hline(img, 18, 19, 16, wh[5])
    px(img, 20, 16, wh[3])
    px(img, 21, 16, wh[2])

    # Lower paired glove (lying horizontally left-to-right, x=11..21, y=17..18)
    px(img, 11, 17, wh[5])
    hline(img, 12, 17, 17, wh[6])
    hline(img, 18, 20, 17, wh[5])
    px(img, 21, 17, wh[4])

    hline(img, 11, 20, 18, wh[1])
    px(img, 21, 18, wh[0])

    # Drawer front wooden face (y=19..22) + small brass knob
    px(img, 7, 19, w[0])
    hline(img, 8, 16, 19, w[5])
    hline(img, 17, 23, 19, w[4])
    px(img, 24, 19, w[0])

    px(img, 7, 20, w[0])
    px(img, 8, 20, w[4])
    hline(img, 9, 14, 20, w[3])
    px(img, 15, 20, yl[5])  # Brass pull highlight
    px(img, 16, 20, yl[3])
    hline(img, 17, 23, 20, w[2])
    px(img, 24, 20, w[0])

    px(img, 7, 21, w[0])
    hline(img, 8, 14, 21, w[2])
    px(img, 15, 21, yl[3])
    px(img, 16, 21, yl[0])  # Brass pull shadow
    hline(img, 17, 23, 21, w[1])
    px(img, 24, 21, w[0])

    hline(img, 7, 24, 22, w[0])

    # 6. Domed walnut kidney-shaped top (y=2..12, x=2..29)
    hline(img, 9, 22, 2, w[0])

    hline(img, 6, 8, 3, w[0])
    hline(img, 9, 16, 3, w[5])
    hline(img, 17, 22, 3, w[4])
    hline(img, 23, 25, 3, w[0])

    hline(img, 4, 5, 4, w[0])
    hline(img, 6, 8, 4, w[5])
    hline(img, 9, 15, 4, w[6])  # Upper-left dome highlight
    hline(img, 16, 21, 4, w[5])
    hline(img, 22, 25, 4, w[3])
    hline(img, 26, 27, 4, w[0])

    px(img, 3, 5, w[0])
    hline(img, 4, 7, 5, w[5])
    hline(img, 8, 16, 5, w[6])
    px(img, 11, 5, w[5])  # Subtle walnut wood grain
    hline(img, 17, 22, 5, w[4])
    px(img, 19, 5, w[5])
    hline(img, 23, 27, 5, w[3])
    px(img, 28, 5, w[0])

    px(img, 2, 6, w[0])
    hline(img, 3, 6, 6, w[5])
    hline(img, 7, 14, 6, w[6])
    hline(img, 15, 21, 6, w[4])
    hline(img, 22, 26, 6, w[3])
    hline(img, 27, 28, 6, w[2])
    px(img, 29, 6, w[0])

    px(img, 2, 7, w[0])
    hline(img, 3, 12, 7, w[5])
    hline(img, 8, 10, 7, w[4])  # Walnut grain
    hline(img, 13, 20, 7, w[4])
    hline(img, 21, 26, 7, w[3])
    hline(img, 27, 28, 7, w[2])
    px(img, 29, 7, w[0])

    px(img, 2, 8, w[0])
    hline(img, 3, 10, 8, w[5])
    hline(img, 11, 19, 8, w[4])
    hline(img, 15, 18, 8, w[3])  # Walnut grain
    hline(img, 20, 26, 8, w[3])
    hline(img, 27, 28, 8, w[2])
    px(img, 29, 8, w[0])

    # Gentle kidney-curved front edge & molded bevel (lobes on x=4..9 and x=22..27)
    px(img, 3, 9, w[0])
    hline(img, 4, 9, 9, w[4])
    hline(img, 10, 17, 9, w[5])  # Center front bevel highlight
    hline(img, 18, 21, 9, w[4])
    hline(img, 22, 27, 9, w[3])
    px(img, 28, 9, w[0])

    px(img, 3, 10, w[0])
    hline(img, 4, 9, 10, w[5])  # Left kidney lobe front bevel
    hline(img, 10, 16, 10, w[3])  # Center rim face
    hline(img, 17, 21, 10, w[2])
    hline(img, 22, 27, 10, w[3])  # Right kidney lobe front bevel
    px(img, 28, 10, w[0])

    px(img, 4, 11, w[0])
    hline(img, 5, 8, 11, w[3])  # Left lobe rim face
    hline(img, 9, 22, 11, w[0])  # Center waist bottom outline
    hline(img, 23, 26, 11, w[2])  # Right lobe rim face
    px(img, 27, 11, w[0])

    hline(img, 5, 8, 12, w[0])  # Left lobe bottom outline
    hline(img, 23, 26, 12, w[0])  # Right lobe bottom outline

    return img


def draw_page_statue_cushion():
    """32x48 limestone statue of a page boy in beret & short pleated tunic
    standing on a stone plinth, holding a flat square tasselled cushion in 3/4 view."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    c = RAMPS["concrete"]
    st = RAMPS["stone"]
    pv = RAMPS["pavement"]
    sh = RAMPS["asphalt"]

    # 1. Ground contact shadow under plinth
    px(img, 4, 45, sh[1])
    px(img, 27, 45, sh[1])
    hline(img, 4, 27, 46, sh[1])
    hline(img, 6, 25, 46, sh[0])

    # 2. Architectural stone plinth in 3/4 top-down view (y=36..45, x=5..26)
    hline(img, 6, 25, 36, pv[0])
    for y in range(37, 41):
        px(img, 6, y, pv[0])
        hline(img, 7, 14, y, pv[6] if y <= 38 else pv[5])
        hline(img, 15, 20, y, pv[5])
        hline(img, 21, 24, y, pv[4])
        px(img, 25, y, pv[0])

    # Plinth front bevel & molded front panel
    px(img, 6, 41, pv[0])
    hline(img, 7, 16, 41, pv[6])
    hline(img, 17, 24, 41, pv[5])
    px(img, 25, 41, pv[0])

    for y in (42, 43):
        px(img, 6, y, pv[0])
        px(img, 7, y, pv[4])
        hline(img, 8, 16, y, pv[3])
        hline(img, 17, 23, y, pv[2])
        px(img, 24, y, pv[2])
        px(img, 25, y, pv[0])

    # Stepped wider plinth base molding
    px(img, 5, 44, pv[0])
    hline(img, 6, 15, 44, pv[5])
    hline(img, 16, 25, 44, pv[3])
    px(img, 26, 44, pv[0])
    hline(img, 5, 26, 45, pv[0])

    # 3. Carved limestone legs & boots standing on plinth top (y=33..39)
    # Cast shadows of boots on plinth top plane
    px(img, 14, 38, pv[2])
    hline(img, 14, 15, 39, pv[2])
    px(img, 22, 38, pv[2])
    hline(img, 22, 23, 39, pv[2])

    # Left leg & boot
    for y in range(33, 38):
        px(img, 10, y, c[0])
        px(img, 11, y, c[3] if y == 33 else c[5])
        px(img, 12, y, c[3] if y == 33 else c[5])
        px(img, 13, y, c[2] if y == 33 else c[4])
        px(img, 14, y, c[0])
    px(img, 9, 38, c[0])
    hline(img, 10, 12, 38, c[6])
    px(img, 13, 38, c[4])
    px(img, 14, 38, c[0])
    hline(img, 9, 14, 39, c[0])

    # Right leg & boot (separated by 2px gap at x=15..16)
    for y in range(33, 38):
        px(img, 17, y, c[0])
        px(img, 18, y, c[2] if y == 33 else c[4])
        px(img, 19, y, c[2] if y == 33 else c[4])
        px(img, 20, y, c[1] if y == 33 else c[3])
        px(img, 21, y, c[0])
    px(img, 17, 38, c[0])
    hline(img, 18, 20, 38, c[5])
    px(img, 21, 38, c[3])
    px(img, 22, 38, c[0])
    hline(img, 17, 22, 39, c[0])

    # 4. Short pleated page tunic skirt below cushion (y=25..32)
    px(img, 9, 25, c[0])
    hline(img, 10, 21, 25, c[1])  # Cast shadow under cushion
    px(img, 22, 25, c[0])

    px(img, 9, 26, c[0])
    hline(img, 10, 15, 26, st[4])  # Carved waist belt
    hline(img, 16, 21, 26, st[2])
    px(img, 22, 26, c[0])

    for y in (27, 28):
        px(img, 9, y, c[0])
        hline(img, 10, 11, y, c[5])
        px(img, 12, y, c[3])
        hline(img, 13, 14, y, c[5])
        hline(img, 15, 16, y, c[2])
        hline(img, 17, 18, y, c[4])
        px(img, 19, y, c[2])
        hline(img, 20, 21, y, c[3])
        px(img, 22, y, c[0])

    for y in (29, 30):
        px(img, 8, y, c[0])
        hline(img, 9, 11, y, c[6] if y == 29 else c[5])
        px(img, 12, y, c[3])
        hline(img, 13, 14, y, c[5])
        hline(img, 15, 16, y, c[2])
        hline(img, 17, 18, y, c[4])
        px(img, 19, y, c[2])
        hline(img, 20, 22, y, c[3] if y == 29 else c[2])
        px(img, 23, y, c[0])

    # Carved tunic hem border
    px(img, 8, 31, c[0])
    hline(img, 9, 15, 31, st[5])
    hline(img, 16, 22, 31, st[3])
    px(img, 23, 31, c[0])
    hline(img, 9, 22, 32, c[0])

    # 5. Page head, flat Tudor beret, bob hair, shoulders & sleeves (y=2..16)
    # Flat sculpted page beret (y=2..5)
    hline(img, 12, 19, 2, st[0])
    hline(img, 10, 11, 3, st[0])
    hline(img, 12, 16, 3, st[6])
    hline(img, 17, 19, 3, st[5])
    hline(img, 20, 21, 3, st[0])

    px(img, 9, 4, st[0])
    hline(img, 10, 14, 4, st[6])
    hline(img, 15, 18, 4, st[5])
    hline(img, 19, 21, 4, st[4])
    px(img, 22, 4, st[0])

    px(img, 10, 5, st[0])
    hline(img, 11, 15, 5, st[4])
    hline(img, 16, 20, 5, st[3])
    px(img, 21, 5, st[0])

    # Pageboy bob haircut + smooth carved limestone face (no dark eye holes)
    px(img, 10, 6, st[0])
    hline(img, 11, 12, 6, st[5])
    hline(img, 13, 16, 6, st[4])  # Bangs
    hline(img, 17, 18, 6, st[3])
    hline(img, 19, 20, 6, st[2])
    px(img, 21, 6, st[0])

    px(img, 10, 7, st[0])
    hline(img, 11, 12, 7, st[5])
    hline(img, 13, 15, 7, c[6])
    hline(img, 16, 18, 7, c[5])
    hline(img, 19, 20, 7, st[2])
    px(img, 21, 7, st[0])

    px(img, 10, 8, st[0])
    hline(img, 11, 12, 8, st[4])
    px(img, 13, 8, c[6])
    px(img, 14, 8, c[3])  # Gentle sculpted stone eye crease
    px(img, 15, 8, c[6])
    px(img, 16, 8, c[5])
    px(img, 17, 8, c[3])  # Gentle sculpted stone eye crease
    px(img, 18, 8, c[4])
    hline(img, 19, 20, 8, st[2])
    px(img, 21, 8, st[0])

    px(img, 10, 9, st[0])
    hline(img, 11, 12, 9, st[4])
    hline(img, 13, 15, 9, c[6])
    hline(img, 16, 18, 9, c[4])
    hline(img, 19, 20, 9, st[1])
    px(img, 21, 9, st[0])

    px(img, 11, 10, st[0])
    px(img, 12, 10, st[3])
    hline(img, 13, 14, 10, c[5])
    hline(img, 15, 16, 10, c[4])
    hline(img, 17, 18, 10, c[3])
    px(img, 19, 10, st[1])
    px(img, 20, 10, st[0])

    px(img, 12, 11, c[0])
    hline(img, 13, 15, 11, c[5])
    hline(img, 16, 18, 11, c[3])
    px(img, 19, 11, c[0])

    # Neck, carved collar, shoulders & upper sleeves (elbows at x=7 and x=24)
    hline(img, 9, 11, 12, c[0])
    px(img, 12, 12, c[4])
    hline(img, 13, 15, 12, c[3])
    hline(img, 16, 18, 12, c[2])
    px(img, 19, 12, c[3])
    hline(img, 20, 22, 12, c[0])

    hline(img, 7, 8, 13, c[0])
    hline(img, 9, 12, 13, c[6])  # Lit left shoulder top plane
    hline(img, 13, 15, 13, st[5])  # Tunic collar
    hline(img, 16, 18, 13, st[4])
    hline(img, 19, 22, 13, c[4])  # Right shoulder top plane
    hline(img, 23, 24, 13, c[0])

    for y in (14, 15):
        px(img, 7, y, c[0])
        hline(img, 8, 10, y, c[6] if y == 14 else c[5])  # Left sleeve
        px(img, 11, y, c[3])
        hline(img, 12, 15, y, c[5])  # Left chest
        px(img, 16, y, c[3])  # Center tunic seam
        hline(img, 17, 20, y, c[4] if y == 14 else c[3])  # Right chest
        px(img, 21, y, c[2])
        hline(img, 22, 23, y, c[3])  # Right sleeve
        px(img, 24, y, c[0])

    # 6. Large flat square cushion held at chest height (x=7..24, y=16..24)
    #    with four vertical drooping tassels projecting beyond elbows (x=3..6, x=25..28)
    hline(img, 4, 6, 16, st[0])
    px(img, 7, 16, c[0])
    hline(img, 8, 23, 16, c[1])  # Crease where cushion meets chest
    px(img, 24, 16, c[0])
    hline(img, 25, 27, 16, st[0])

    # Back-left vertical drooping tassel (projects past elbow at x=3..6, y=17..21)
    px(img, 3, 17, st[0])
    hline(img, 4, 6, 17, st[5])
    for y in range(18, 21):
        px(img, 3, y, st[0])
        px(img, 4, y, st[6])
        px(img, 5, y, st[4])
        px(img, 6, y, st[0])
    hline(img, 4, 6, 21, st[0])

    # Back-right vertical drooping tassel (projects past elbow at x=25..28, y=17..21)
    hline(img, 25, 27, 17, st[4])
    px(img, 28, 17, st[0])
    for y in range(18, 21):
        px(img, 25, y, st[0])
        px(img, 26, y, st[4])
        px(img, 27, y, st[2])
        px(img, 28, y, st[0])
    hline(img, 25, 27, 21, st[0])

    # Flat top plane of the square cushion in 3/4 view (x=7..24, y=17..21)
    for y in range(17, 22):
        px(img, 7, y, c[0])
        px(img, 24, y, c[0])

    hline(img, 8, 18, 17, c[6])
    hline(img, 19, 23, 17, c[5])

    hline(img, 8, 19, 18, c[6])
    hline(img, 20, 23, 18, c[5])

    hline(img, 8, 12, 19, c[6])
    hline(img, 13, 18, 19, c[4])  # Subtle sculpted center cushion dimple
    hline(img, 19, 21, 19, c[5])
    hline(img, 22, 23, 19, c[4])

    hline(img, 8, 13, 20, c[6])
    hline(img, 14, 18, 20, c[5])
    hline(img, 19, 23, 20, c[4])

    hline(img, 8, 16, 21, c[5])
    hline(img, 17, 23, 21, c[4])

    # Cushion corded seam & front thickness + outstretched hands underneath (y=22..25)
    px(img, 7, 22, c[0])
    hline(img, 8, 16, 22, st[6])  # Carved cord trim
    hline(img, 17, 23, 22, st[5])
    px(img, 24, 22, c[0])

    px(img, 7, 23, c[0])
    hline(img, 8, 9, 23, c[4])
    hline(img, 10, 12, 23, c[6])  # Left hand fingers supporting front-underside
    hline(img, 13, 18, 23, c[3])  # Cushion front face
    hline(img, 19, 21, 23, c[5])  # Right hand fingers supporting front-underside
    hline(img, 22, 23, 23, c[2])
    px(img, 24, 23, c[0])

    px(img, 8, 24, c[0])
    hline(img, 9, 12, 24, c[5])  # Outstretched left hand/palm
    hline(img, 13, 18, 24, c[0])  # Cushion bottom outline
    hline(img, 19, 22, 24, c[4])  # Outstretched right hand/palm
    px(img, 23, 24, c[0])

    hline(img, 9, 12, 25, c[0])  # Left hand bottom outline
    hline(img, 19, 22, 25, c[0])  # Right hand bottom outline

    # Front-left vertical drooping bell-tassel (projects past elbow at x=3..7, y=22..26)
    px(img, 3, 22, st[0])
    hline(img, 4, 6, 22, st[6])
    px(img, 3, 23, st[0])
    px(img, 4, 23, st[6])
    px(img, 5, 23, st[4])
    px(img, 6, 23, st[0])
    for y in (24, 25):
        px(img, 3, y, st[0])
        px(img, 4, y, st[6])
        px(img, 5, y, st[3])  # Vertical carved fringe pleat
        px(img, 6, y, st[5])
        px(img, 7, y, st[0])
    hline(img, 4, 6, 26, st[0])

    # Front-right vertical drooping bell-tassel (projects past elbow at x=24..28, y=22..26)
    hline(img, 25, 27, 22, st[4])
    px(img, 28, 22, st[0])
    px(img, 25, 23, st[0])
    px(img, 26, 23, st[4])
    px(img, 27, 23, st[2])
    px(img, 28, 23, st[0])
    for y in (24, 25):
        px(img, 24, y, st[0])
        px(img, 25, y, st[4])
        px(img, 26, y, st[2])  # Vertical carved fringe pleat
        px(img, 27, y, st[3])
        px(img, 28, y, st[0])
    hline(img, 25, 27, 26, st[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: color ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-royal-glove-cabinet", (32, 32), draw_royal_glove_cabinet()),
        ("fa-page-statue-cushion", (32, 48), draw_page_statue_cushion()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()