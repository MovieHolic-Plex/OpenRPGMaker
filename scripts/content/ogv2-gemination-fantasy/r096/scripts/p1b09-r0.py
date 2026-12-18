import math
import os
from pathlib import Path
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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=col)


def draw_hunting_dog_towel_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    c = PAL["cedar"]      # Pine stool ramp
    y_och = PAL["yellow"] # Folded ocher towel ramp
    w = PAL["white"]      # Thick white towel ramp
    sh = PAL["asphalt"]   # Contact shadow ramp

    # Ground contact shadow
    hline(img, 6, 10, 25, sh[1])
    hline(img, 21, 25, 25, sh[1])
    hline(img, 4, 27, 27, sh[1])
    hline(img, 3, 28, 28, sh[1])
    hline(img, 4, 27, 28, sh[0])
    hline(img, 4, 27, 29, sh[0])
    put(img, 3, 29, sh[1])
    put(img, 28, 29, sh[1])
    hline(img, 9, 22, 30, sh[1])

    # Back legs visible beneath apron for 3/4 depth
    rect(img, 7, 22, 9, 25, c[0])
    vline(img, 8, 22, 24, c[2])
    rect(img, 22, 22, 24, 25, c[0])
    vline(img, 23, 22, 24, c[1])

    # Square pine stool top plane (3/4 perspective: Y=5..13, X=3..28)
    hline(img, 4, 27, 5, c[0])
    for py in range(6, 14):
        put(img, 3, py, c[0])
        put(img, 28, py, c[0])
        for px in range(4, 28):
            col = c[5]
            if py == 6 and px < 22:
                col = c[6]
            elif px in (4, 5) and py < 12:
                col = c[6]
            elif px >= 25:
                col = c[4]
            if (py == 8 and px in (5, 6, 25, 26)) or (py == 11 and px in (4, 5, 24, 25)):
                col = c[4]
            put(img, px, py, col)

    # Front top bevel edge of pine seat
    hline(img, 4, 18, 13, c[6])
    hline(img, 19, 26, 13, c[5])
    put(img, 27, 13, c[4])

    # Shadow cast by folded ocher towel onto pine seat top
    vline(img, 25, 6, 11, c[3])
    hline(img, 8, 18, 12, c[3])
    hline(img, 19, 25, 12, c[2])

    # Pine seat front slab thickness (Y=14..16)
    for py in (14, 15):
        put(img, 3, py, c[0])
        put(img, 28, py, c[0])
        for px in range(4, 28):
            if px < 11:
                col = c[5] if py == 14 else c[4]
            elif px < 21:
                col = c[4] if py == 14 else c[3]
            else:
                col = c[3] if py == 14 else c[2]
            put(img, px, py, col)
    # Wood grain details on seat edge
    hline(img, 6, 9, 15, c[3])
    hline(img, 14, 17, 14, c[3])
    hline(img, 22, 25, 15, c[1])
    hline(img, 3, 28, 16, c[0])

    # Front-left pine leg (X=4..7, Y=17..28)
    rect(img, 4, 17, 7, 28, c[0])
    for py in range(17, 28):
        if py == 17:
            put(img, 5, py, c[2])
            put(img, 6, py, c[2])
        else:
            put(img, 5, py, c[5] if py < 25 else c[4])
            put(img, 6, py, c[4] if py < 24 else c[3])
    put(img, 6, 21, c[3])
    put(img, 5, 23, c[4])

    # Front-right pine leg (X=24..27, Y=17..28)
    rect(img, 24, 17, 27, 28, c[0])
    for py in range(17, 28):
        if py == 17:
            put(img, 25, py, c[1])
            put(img, 26, py, c[1])
        else:
            put(img, 25, py, c[3] if py < 25 else c[2])
            put(img, 26, py, c[2] if py < 25 else c[1])
    put(img, 25, 20, c[2])
    put(img, 26, 23, c[1])

    # Front apron between front legs (X=7..24, Y=17..22)
    hline(img, 8, 12, 17, c[2])
    hline(img, 13, 23, 17, c[1])
    hline(img, 8, 15, 18, c[4])
    hline(img, 16, 23, 18, c[3])
    vline(img, 8, 19, 21, c[4])
    vline(img, 23, 19, 21, c[2])
    hline(img, 8, 14, 21, c[4])
    hline(img, 15, 23, 21, c[2])
    hline(img, 8, 23, 22, c[0])

    # Wide slot cut in the front apron (X=9..22, Y=19..20)
    rect(img, 9, 19, 22, 20, c[0])
    put(img, 9, 20, c[1])
    put(img, 10, 21, c[5])  # Lower slot rim catchlight on exposed left side

    # Folded ocher towel on top of seat (X=7..24, Y=2..11)
    hline(img, 8, 23, 2, y_och[0])
    for py in range(3, 8):
        put(img, 7, py, y_och[0])
        put(img, 24, py, y_och[0])
        for px in range(8, 24):
            col = y_och[3]
            if py == 3 and px < 19:
                col = y_och[4]
            elif px in (8, 9) and py < 7:
                col = y_och[4]
            elif px >= 20:
                col = y_och[2]
            # Woven terry texture
            if py in (4, 5, 7) and (px + py) % 2 == 0:
                if px < 15:
                    col = y_och[4]
                elif px >= 19:
                    col = y_och[2]
            # Woven dobby stripe across towel top
            if py == 6:
                col = y_och[2] if px < 19 else y_och[1]
            put(img, px, py, col)

    # Top-left bright highlight on folded ocher towel
    hline(img, 8, 11, 3, y_och[5])
    put(img, 8, 4, y_och[5])

    # Front folded edge showing 2 stacked towel layers (Y=8..11)
    put(img, 7, 8, y_och[0])
    hline(img, 8, 16, 8, y_och[4])
    hline(img, 17, 23, 8, y_och[3])
    put(img, 24, 8, y_och[0])

    # U-fold bend on left + dark layer seam across front
    put(img, 7, 9, y_och[0])
    put(img, 8, 9, y_och[4])
    put(img, 9, 9, y_och[3])
    hline(img, 10, 20, 9, y_och[1])
    hline(img, 21, 23, 9, y_och[0])
    put(img, 24, 9, y_och[0])

    # Lower folded layer front
    put(img, 7, 10, y_och[0])
    hline(img, 8, 14, 10, y_och[3])
    hline(img, 15, 20, 10, y_och[2])
    hline(img, 21, 23, 10, y_och[1])
    put(img, 24, 10, y_och[0])
    hline(img, 8, 23, 11, y_och[0])

    # Thick white towel threaded through the wide slot (X=10..21, Y=19..27)
    # Tucked pinch inside slot at Y=19 (slot ends X=9..10 and X=21..22 stay open)
    put(img, 11, 19, w[0])
    hline(img, 12, 15, 19, w[3])
    hline(img, 16, 19, 19, w[2])
    put(img, 20, 19, w[0])

    # Bulging forward out of slot at Y=20
    put(img, 10, 20, w[0])
    hline(img, 11, 14, 20, w[6])
    hline(img, 15, 17, 20, w[5])
    hline(img, 18, 20, 20, w[4])
    put(img, 21, 20, w[0])

    # Plush vertical folds hanging down (Y=21..24)
    fold_cols_top = [w[5], w[6], w[5], w[3], w[5], w[5], w[4], w[2], w[4], w[3]]
    fold_cols_mid = [w[4], w[6], w[5], w[3], w[5], w[4], w[4], w[2], w[4], w[2]]
    stripe_cols   = [w[3], w[4], w[3], w[2], w[4], w[3], w[2], w[1], w[3], w[2]]

    for py in (21, 22, 23, 24):
        put(img, 10, py, w[0])
        put(img, 21, py, w[0])
        cols = stripe_cols if py == 23 else (fold_cols_top if py == 21 else fold_cols_mid)
        for idx, col in enumerate(cols):
            put(img, 11 + idx, py, col)

    # Front hanging towel end outline at Y=25
    hline(img, 10, 21, 25, w[0])
    put(img, 12, 25, w[4])
    put(img, 13, 25, w[3])
    put(img, 15, 25, w[4])
    put(img, 16, 25, w[3])
    put(img, 19, 25, w[2])

    # Rear end of threaded towel peeking below front flap (Y=26..27)
    put(img, 11, 26, w[0])
    put(img, 12, 26, w[0])
    put(img, 13, 26, w[0])
    put(img, 14, 26, w[2])
    put(img, 15, 26, w[0])
    put(img, 16, 26, w[0])
    put(img, 17, 26, w[2])
    put(img, 18, 26, w[1])
    put(img, 19, 26, w[0])
    put(img, 20, 26, w[1])
    put(img, 21, 26, w[0])

    # Clean second-layer towel hem at Y=26..27
    for px, col in [(12, w[3]), (13, w[2]), (14, w[2]), (15, w[3]), (16, w[2]), (17, w[2]), (18, w[1]), (19, w[2]), (20, w[1])]:
        if img.getpixel((px, 25)) == w[0]:
            put(img, px, 26, col)
    put(img, 11, 26, w[0])
    put(img, 21, 26, w[0])
    hline(img, 11, 20, 27, w[0])
    # Ensure front hem outline separates front & rear ends crisply
    hline(img, 11, 20, 25, w[0])
    for px, col in [(12, w[3]), (13, w[3]), (14, w[1]), (15, w[3]), (16, w[2]), (17, w[2]), (18, w[1]), (19, w[2]), (20, w[1])]:
        put(img, px, 26, col)

    return img


def draw_lodge_carved_loon():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    c = PAL["cedar"]      # Cedar plinth ramp
    k = PAL["kuro"]       # Carved black loon ramp
    w = PAL["white"]      # Carved white loon markings ramp
    g = PAL["concrete"]   # Carved gray chick ramp
    r = PAL["red"]        # Carved ruby eye accent
    sh = PAL["asphalt"]   # Ground contact shadow

    # Ground contact shadow
    hline(img, 3, 28, 29, sh[0])
    put(img, 2, 29, sh[1])
    put(img, 29, 29, sh[1])
    hline(img, 5, 26, 30, sh[1])

    # Rectangular cedar plinth in 3/4 top-down view (X=3..28, Y=20..28)
    # Top plane (Y=20..24)
    hline(img, 4, 27, 20, c[0])
    for py in range(21, 25):
        put(img, 3, py, c[0])
        put(img, 28, py, c[0])
        for px in range(4, 28):
            col = c[5]
            if py == 21 and px < 18:
                col = c[6]
            elif px in (4, 5) and py < 24:
                col = c[6]
            elif px >= 24:
                col = c[4]
            if py == 22 and px in (6, 7, 25, 26):
                col = c[4]
            put(img, px, py, col)

    # Front bevel ridge of plinth top
    hline(img, 4, 16, 24, c[6])
    hline(img, 17, 23, 24, c[5])
    hline(img, 24, 27, 24, c[4])

    # Contact shadow of carved loon block on cedar plinth top
    hline(img, 8, 25, 23, c[3])
    hline(img, 19, 26, 23, c[2])
    hline(img, 23, 26, 22, c[2])

    # Front face of rectangular cedar plinth (Y=25..28)
    for py in (25, 26, 27):
        put(img, 3, py, c[0])
        put(img, 28, py, c[0])
        for px in range(4, 28):
            if py == 25:
                col = c[4] if px < 14 else (c[3] if px < 23 else c[2])
            elif py == 26:
                col = c[4] if px < 11 else (c[3] if px < 21 else c[2])
            else:
                col = c[3] if px < 10 else (c[2] if px < 20 else c[1])
            put(img, px, py, col)
    # Wood grain & carved router groove on plinth front
    hline(img, 5, 10, 25, c[5])
    hline(img, 7, 15, 26, c[3])
    hline(img, 16, 22, 26, c[2])
    hline(img, 23, 27, 27, c[1])
    hline(img, 3, 28, 28, c[0])

    # Watertight scanline silhouette of carved loon (head, bill, neck, broad body, tail)
    loon_spans = {
        3: (7, 10),
        4: (6, 11),
        5: (5, 12),
        6: (2, 12),
        7: (1, 12),
        8: (2, 12),
        9: (6, 12),
        10: (6, 12),
        11: (6, 13),
        12: (6, 25),
        13: (6, 27),
        14: (6, 28),
        15: (6, 29),
        16: (6, 28),
        17: (6, 27),
        18: (6, 26),
        19: (6, 25),
        20: (6, 25),
        21: (7, 24),
        22: (8, 23),
    }
    for py, (x1, x2) in loon_spans.items():
        hline(img, x1, x2, py, k[0])

    # Interior carved shading of loon head & dagger bill
    hline(img, 7, 9, 4, k[4])
    put(img, 7, 4, k[5])
    put(img, 10, 4, k[3])

    put(img, 6, 5, k[5])
    hline(img, 7, 9, 5, k[4])
    hline(img, 10, 11, 5, k[2])

    put(img, 6, 6, k[4])
    put(img, 7, 6, r[4])  # Carved ruby eye highlight
    put(img, 8, 6, r[1])  # Eye shade
    hline(img, 9, 10, 6, k[2])
    put(img, 11, 6, k[1])

    # Straight pointed loon bill core (Y=7)
    put(img, 2, 7, k[5])
    hline(img, 3, 4, 7, k[4])
    put(img, 5, 7, k[3])
    hline(img, 6, 7, 7, k[3])
    hline(img, 8, 10, 7, k[2])
    put(img, 11, 7, k[1])

    # Chin & throat
    put(img, 7, 8, k[2])
    put(img, 8, 8, w[4])  # White chin strap mark
    hline(img, 9, 10, 8, k[2])
    put(img, 11, 8, k[1])

    for py in (9, 10):
        put(img, 7, py, k[3])
        hline(img, 8, 10, py, k[2])
        put(img, 11, py, k[1])

    # White striped necklace collar (Y=11..12)
    put(img, 7, 11, k[2])
    put(img, 8, 11, w[6])
    put(img, 9, 11, w[5])
    put(img, 10, 11, k[2])
    put(img, 11, 11, w[4])
    put(img, 12, 11, k[1])

    put(img, 7, 12, w[5])
    put(img, 8, 12, k[2])
    put(img, 9, 12, w[6])
    put(img, 10, 12, w[4])
    put(img, 11, 12, w[2])
    put(img, 12, 12, k[1])

    # Broad back top plane (Y=12..16) & sculpted body/tail interior
    hline(img, 13, 24, 12, k[0])
    for py in range(13, 22):
        x1, x2 = loon_spans[py]
        for px in range(x1 + 1, x2):
            if py <= 15:
                # Broad horizontal back top plane
                col = k[4] if px < 21 else k[3]
                if px >= 25:
                    col = k[3] if py == 14 else k[2]
            elif py == 16:
                # Upper wing chisel ridge
                col = k[3] if px < 20 else k[2]
            elif py <= 19:
                # Carved wing & flank
                col = k[2] if px < 19 else k[1]
            else:
                # Shaded lower belly meeting plinth block
                col = k[2] if px < 14 else k[1]
            put(img, px, py, col)

    # Upturned carved wedge tail planes (X=25..28, Y=14..17)
    put(img, 26, 14, k[4])
    put(img, 27, 14, k[3])
    put(img, 26, 15, k[3])
    put(img, 27, 15, k[2])
    put(img, 28, 15, k[1])

    # White carved breast on front-left (outlined on exterior with white[0])
    put(img, 8, 14, w[4])
    put(img, 10, 14, w[4])
    vline(img, 6, 15, 20, w[0])
    put(img, 7, 15, w[6])
    put(img, 8, 15, w[5])
    put(img, 10, 15, w[5])
    for py in range(16, 21):
        put(img, 7, py, w[6] if py < 19 else w[5])
        put(img, 8, py, w[5] if py < 20 else w[4])
        put(img, 9, py, w[5] if py < 19 else w[4])
        put(img, 10, py, w[4] if py < 19 else w[3])
        if py >= 17:
            put(img, 11, py, w[2])
    put(img, 7, 21, w[0])
    put(img, 8, 21, w[3])
    put(img, 9, 21, w[2])
    put(img, 10, 21, w[0])
    hline(img, 8, 9, 22, w[0])

    # Classic loon white checkered spots across back edge & folded wing
    back_spots = [
        (12, 15, w[6]), (15, 15, w[5]), (18, 15, w[5]), (21, 15, w[4]), (24, 15, w[3]),
        (12, 17, w[6]), (13, 17, w[5]), (15, 17, w[5]), (16, 17, w[5]),
        (18, 17, w[4]), (19, 17, w[4]), (21, 17, w[3]), (23, 17, w[2]),
        (13, 19, w[5]), (15, 19, w[5]), (17, 19, w[4]), (19, 19, w[3]), (21, 19, w[2]),
    ]
    for sx, sy, scol in back_spots:
        put(img, sx, sy, scol)

    # Small gray chick cut from the same block atop the loon's broad back (X=13..23, Y=7..14)
    chick_spans = {
        7: (15, 17),
        8: (14, 18),
        9: (13, 18),
        10: (14, 21),
        11: (14, 23),
        12: (15, 23),
        13: (15, 22),
        14: (16, 21),
    }
    for py, (x1, x2) in chick_spans.items():
        hline(img, x1, x2, py, g[0])

    # Chick head & stubby bill
    put(img, 15, 8, g[5])
    put(img, 16, 8, g[5])
    put(img, 17, 8, g[4])

    put(img, 14, 9, g[3])  # Upper bill
    put(img, 15, 9, g[0])  # Carved dark eye
    put(img, 16, 9, g[4])
    put(img, 17, 9, g[3])

    # Chick broad back & carved wing facet
    put(img, 15, 10, g[4])
    put(img, 16, 10, g[4])
    put(img, 17, 10, g[4])
    put(img, 18, 10, g[5])
    put(img, 19, 10, g[5])
    put(img, 20, 10, g[4])

    put(img, 15, 11, g[4])
    put(img, 16, 11, g[3])
    hline(img, 17, 19, 11, g[4])
    hline(img, 20, 21, 11, g[3])
    put(img, 22, 11, g[2])

    put(img, 16, 12, g[3])
    put(img, 17, 12, g[5])  # Wing facet ridge
    hline(img, 18, 19, 12, g[4])
    put(img, 20, 12, g[3])
    put(img, 21, 12, g[2])
    put(img, 22, 12, g[1])

    # Monolithic carved wood join into parent's broad back
    put(img, 16, 13, g[2])
    hline(img, 17, 18, 13, g[3])
    hline(img, 19, 20, 13, g[2])
    put(img, 21, 13, g[1])

    # Subtle ambient contact shading on loon back beside chick block
    put(img, 22, 14, k[2])
    put(img, 23, 13, k[2])
    put(img, 24, 13, k[3])

    return img


def draw_berry_jam_carry_yoke():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    r = PAL["red"]        # Squat red jam crocks
    p = PAL["kinari"]     # Pale cloth caps
    s = PAL["straw"]      # Bowed ash yoke
    l = PAL["wood"]       # Broad leather loops
    sh = PAL["asphalt"]   # Floor contact shadow

    def draw_crock_base_and_rear_cap(cx):
        # Floor contact shadow
        hline(img, cx - 7, cx + 7, 14, sh[1])
        hline(img, cx - 6, cx + 6, 15, sh[1])
        hline(img, cx - 4, cx + 5, 15, sh[0])

        # Squat red stoneware crock belly (Y=8..14, width 13px + lug handles)
        for py in range(8, 13):
            hline(img, cx - 6, cx + 6, py, r[0])
            for px in range(cx - 5, cx + 6):
                dx = px - cx
                if py == 8:
                    col = r[1]
                elif dx <= -2:
                    col = r[4]
                elif dx <= 2:
                    col = r[3]
                elif dx <= 4:
                    col = r[2]
                else:
                    col = r[1]
                # Ceramic horizontal turn-line & bottom curve shade
                if py == 11 and -2 <= dx <= 2:
                    col = r[4] if dx < 0 else r[2]
                if py == 12 and dx >= 2:
                    col = r[1]
                put(img, px, py, col)

        # Glossy ceramic highlight on top-left of crock belly
        put(img, cx - 4, 10, r[5])
        put(img, cx - 3, 10, r[5])
        put(img, cx - 4, 11, r[5])

        # Squat ceramic side lug ears at Y=10..11
        put(img, cx - 7, 10, r[0])
        put(img, cx - 7, 11, r[0])
        put(img, cx - 6, 10, r[4])
        put(img, cx - 6, 11, r[3])

        put(img, cx + 7, 10, r[0])
        put(img, cx + 7, 11, r[0])
        put(img, cx + 6, 10, r[2])
        put(img, cx + 6, 11, r[1])

        # Rounded squat crock base (Y=13..14)
        hline(img, cx - 5, cx + 5, 13, r[0])
        put(img, cx - 4, 13, r[3])
        put(img, cx - 3, 13, r[3])
        hline(img, cx - 2, cx + 1, 13, r[2])
        hline(img, cx + 2, cx + 4, 13, r[1])
        hline(img, cx - 4, cx + 4, 14, r[0])

        # Rear puffed lobes of pale cloth cap peeking behind the yoke (Y=2..3)
        hline(img, cx - 4, cx - 2, 2, p[0])
        hline(img, cx + 2, cx + 4, 2, p[0])
        put(img, cx - 5, 3, p[0])
        put(img, cx - 4, 3, p[5])
        put(img, cx - 3, 3, p[4])
        put(img, cx - 2, 3, p[3])
        put(img, cx + 2, 3, p[3])
        put(img, cx + 3, 3, p[4])
        put(img, cx + 4, 3, p[3])
        put(img, cx + 5, 3, p[0])

    # 1. Draw both squat red crocks on floor (left cx=11, right cx=36)
    draw_crock_base_and_rear_cap(11)
    draw_crock_base_and_rear_cap(36)

    # 2. Bowed ash yoke resting across both crocks (X=1..46)
    # Left carved tip (X=1..4)
    put(img, 1, 5, s[0])
    put(img, 1, 6, s[4])
    put(img, 1, 7, s[0])
    put(img, 2, 5, s[0])
    put(img, 2, 6, s[5])
    put(img, 2, 7, s[3])
    put(img, 2, 8, s[0])
    for px in (3, 4):
        put(img, px, 4, s[0])
        put(img, px, 5, s[5])
        put(img, px, 6, s[3])
        put(img, px, 7, s[0])

    # Left yoke arm resting across left crock (X=5..15)
    for px in range(5, 16):
        put(img, px, 3, s[0])
        put(img, px, 4, s[5] if px < 12 else s[4])
        put(img, px, 5, s[3] if px < 12 else s[2])
        put(img, px, 6, s[0])

    # Central bowed shoulder arch spanning between crocks (X=16..31)
    # Ascending left curve (X=16..19)
    for px in (16, 17):
        put(img, px, 3, s[0])
        put(img, px, 4, s[5])
        put(img, px, 5, s[3])
        put(img, px, 6, s[0])
    for px in (18, 19):
        put(img, px, 2, s[0])
        put(img, px, 3, s[5])
        put(img, px, 4, s[3])
        put(img, px, 5, s[0])

    # Bowed center peak with carved collar cutout (X=20..27)
    hline(img, 20, 27, 1, s[0])
    hline(img, 20, 23, 2, s[5])
    hline(img, 24, 27, 2, s[4])
    put(img, 20, 3, s[4])
    put(img, 21, 3, s[4])
    hline(img, 22, 25, 3, s[3])
    put(img, 26, 3, s[4])
    put(img, 27, 3, s[3])

    put(img, 20, 4, s[2])
    put(img, 21, 4, s[0])
    hline(img, 22, 25, 4, s[0])  # Scooped neck hollow underneath
    put(img, 26, 4, s[0])
    put(img, 27, 4, s[2])
    put(img, 20, 5, s[0])
    put(img, 27, 5, s[0])

    # Descending right curve (X=28..31)
    for px in (28, 29):
        put(img, px, 2, s[0])
        put(img, px, 3, s[4])
        put(img, px, 4, s[2])
        put(img, px, 5, s[0])
    for px in (30, 31):
        put(img, px, 3, s[0])
        put(img, px, 4, s[4])
        put(img, px, 5, s[2])
        put(img, px, 6, s[0])

    # Right yoke arm resting across right crock (X=32..42)
    for px in range(32, 43):
        put(img, px, 3, s[0])
        put(img, px, 4, s[4] if px < 39 else s[3])
        put(img, px, 5, s[2] if px < 39 else s[1])
        put(img, px, 6, s[0])

    # Right carved tip (X=43..46)
    for px in (43, 44):
        put(img, px, 4, s[0])
        put(img, px, 5, s[4])
        put(img, px, 6, s[2])
        put(img, px, 7, s[0])
    put(img, 45, 5, s[0])
    put(img, 45, 6, s[3])
    put(img, 45, 7, s[1])
    put(img, 45, 8, s[0])
    put(img, 46, 5, s[0])
    put(img, 46, 6, s[2])
    put(img, 46, 7, s[0])

    # 3. Front puffed pale cloth caps & pinching broad leather loops
    def draw_front_cap_and_leather_loop(cx):
        # Left puffed lobe of pale cloth cap (cx-6..cx-4, puffing up to Y=5..8)
        put(img, cx - 6, 5, p[0])
        put(img, cx - 5, 5, p[5])
        put(img, cx - 4, 5, p[4])

        put(img, cx - 6, 6, p[0])
        put(img, cx - 5, 6, p[5])
        put(img, cx - 4, 6, p[4])

        put(img, cx - 7, 7, p[0])
        put(img, cx - 6, 7, p[4])
        put(img, cx - 5, 7, p[5])
        put(img, cx - 4, 7, p[3])
        hline(img, cx - 6, cx - 4, 8, p[0])

        # Right puffed lobe of pale cloth cap (cx+4..cx+6, puffing up to Y=5..8)
        put(img, cx + 4, 5, p[4])
        put(img, cx + 5, 5, p[3])
        put(img, cx + 6, 5, p[0])

        put(img, cx + 4, 6, p[3])
        put(img, cx + 5, 6, p[2])
        put(img, cx + 6, 6, p[0])

        put(img, cx + 4, 7, p[3])
        put(img, cx + 5, 7, p[2])
        put(img, cx + 6, 7, p[1])
        put(img, cx + 7, 7, p[0])
        hline(img, cx + 4, cx + 6, 8, p[0])

        # Broad leather loop wrapping over yoke (Y=3..5) and looping down (Y=6..9)
        hline(img, cx - 2, cx + 2, 3, l[0])
        put(img, cx - 2, 4, l[0])
        put(img, cx - 1, 4, l[5])
        put(img, cx, 4, l[4])
        put(img, cx + 1, 4, l[3])
        put(img, cx + 2, 4, l[0])

        put(img, cx - 3, 5, l[0])
        put(img, cx - 2, 5, l[4])
        put(img, cx - 1, 5, l[4])
        put(img, cx, 5, l[3])
        put(img, cx + 1, 5, l[3])
        put(img, cx + 2, 5, l[2])
        put(img, cx + 3, 5, l[0])

        # Sides of broad leather loop pinching the pale cloth cap beneath it
        put(img, cx - 3, 6, l[0])
        put(img, cx - 2, 6, l[4])
        put(img, cx - 1, 6, p[2])  # Pinched cloth crease tucked beneath loop
        put(img, cx, 6, p[1])
        put(img, cx + 1, 6, p[2])
        put(img, cx + 2, 6, l[2])
        put(img, cx + 3, 6, l[0])

        put(img, cx - 3, 7, l[0])
        put(img, cx - 2, 7, l[4])
        put(img, cx - 1, 7, p[3])  # Pinched pale cloth gathered inside loop
        put(img, cx, 7, p[4])
        put(img, cx + 1, 7, p[2])
        put(img, cx + 2, 7, l[2])
        put(img, cx + 3, 7, l[0])

        # Broad bottom strap of leather loop crossing crock collar (Y=8..9)
        put(img, cx - 3, 8, l[0])
        put(img, cx - 2, 8, l[3])
        put(img, cx - 1, 8, l[4])
        put(img, cx, 8, l[4])
        put(img, cx + 1, 8, l[3])
        put(img, cx + 2, 8, l[2])
        put(img, cx + 3, 8, l[0])
        hline(img, cx - 2, cx + 2, 9, l[0])

        # Cast shadow under cap skirt & leather loop onto red crock neck
        hline(img, cx - 5, cx - 3, 9, r[1])
        hline(img, cx + 3, cx + 5, 9, r[1])
        hline(img, cx - 2, cx + 2, 10, r[2])
        put(img, cx + 2, 10, r[1])

    draw_front_cap_and_leather_loop(11)
    draw_front_cap_and_leather_loop(36)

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
            r_v, g_v, b_v, a_v = px[x, y]
            if a_v not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a_v} at ({x}, {y})")
            if a_v == 255 and (r_v, g_v, b_v) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel {(r_v, g_v, b_v)} at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-hunting-dog-towel-seat", (32, 32), draw_hunting_dog_towel_seat()),
        ("fa-lodge-carved-loon", (32, 32), draw_lodge_carved_loon()),
        ("fa-berry-jam-carry-yoke", (48, 16), draw_berry_jam_carry_yoke()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()