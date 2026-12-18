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
ALLOWED_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def stamp_grid(img, x0, y0, rows, ramp):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                idx = int(ch)
                px(img, x0 + dx, y0 + dy, ramp[idx])


def auto_outline_region(img, coords, outline_color):
    coord_set = set(coords)
    for x, y in coord_set:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in coord_set and 0 <= nx < img.width and 0 <= ny < img.height:
                if img.getpixel((nx, ny))[3] == 0:
                    px(img, nx, ny, outline_color)


def draw_chicory_disk(img, cx, cy, wide=False, seed_offset=0):
    b = PAL["blue"]
    f = PAL["foliage"]

    # Small green calyx cup peeking beneath the left/bottom attachment side
    px(img, cx - 5, cy + 2, f[0])
    px(img, cx - 4, cy + 3, f[2])
    px(img, cx - 5, cy + 3, f[0])
    px(img, cx - 4, cy + 4, f[0])

    if not wide:
        rows = [
            ".00.000.00.",
            "05505540440",
            "05442513430",
            ".054125230.",
            "04433433320",
            "03323322210",
            "02202210110",
            ".00.000.00.",
        ]
        stamp_grid(img, cx - 5, cy - 3, rows, b)
    else:
        rows = [
            ".00.0000.00.",
            "055055540440",
            "055425124430",
            ".0541215330.",
            "044334433320",
            "033233222210",
            "022022210110",
            ".00.0000.00.",
        ]
        stamp_grid(img, cx - 5, cy - 3, rows, b)

    if seed_offset == 1:
        px(img, cx - 1, cy, b[5])
        px(img, cx + 1, cy - 1, b[4])
    elif seed_offset == 2:
        px(img, cx, cy - 1, b[1])
        px(img, cx - 1, cy - 1, b[5])


def make_wild_chicory_spray():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    grn = PAL["green"]
    fol = PAL["foliage"]
    blu = PAL["blue"]

    # 1. Soft opaque contact shadow under the basal leaf rosette
    hspan(img, 6, 24, 27, ink[1])
    hspan(img, 4, 26, 28, ink[1])
    hspan(img, 7, 23, 28, ink[0])
    hspan(img, 5, 25, 29, ink[1])
    hspan(img, 9, 20, 29, ink[0])
    hspan(img, 10, 19, 30, ink[1])

    # 2. Low fan of dark toothed leaves (3/4 top-down basal rosette)
    # Back-left dark toothed leaf
    draw.polygon([(13, 24), (9, 20), (4, 20), (6, 23), (12, 25)], fill=grn[2])
    back_left_teeth = [
        "..0..0..0...",
        ".030030020..",
        "03322322220.",
        ".01122211220",
        "..000111110.",
    ]
    stamp_grid(img, 2, 19, back_left_teeth, grn)

    # Back-right dark toothed leaf
    back_right_teeth = [
        "...0..0..0..",
        "..020020020.",
        ".02222322220",
        "02211221110.",
        ".011111000..",
    ]
    stamp_grid(img, 16, 20, back_right_teeth, grn)

    # Front-left broad toothed leaf with 3/4 front thickness
    front_left_leaf = [
        "...0..0..0...",
        ".00300300300.",
        "0333343343320",
        "0344444432220",
        ".011211211210",
        "..0100100110.",
        "...0..0..00..",
    ]
    stamp_grid(img, 1, 22, front_left_leaf, grn)

    # Front-right broad toothed leaf with 3/4 front thickness
    front_right_leaf = [
        "...0..0..0...",
        ".00300300200.",
        "0333433422220",
        "0233344332220",
        ".012112112110",
        "..0110010010.",
        "...00..0..0..",
    ]
    stamp_grid(img, 16, 22, front_right_leaf, grn)

    # Center-front foreshortened toothed leaf coming toward viewer
    center_front_leaf = [
        "..0000000..",
        ".033342220.",
        "03334432220",
        ".033442220.",
        ".011232110.",
        "..0111110..",
        "...00000...",
    ]
    stamp_grid(img, 9, 24, center_front_leaf, grn)

    # 3. Crooked green stem rising on the left with side flower stalks to the right
    stem_knots = [(13, 24), (7, 18), (11, 12), (7, 6), (9, 3)]
    stalks = [((7, 18), (13, 18)), ((11, 12), (19, 12)), ((7, 6), (13, 5))]

    # Dark foliage[0] outline casing around stem and pedicels
    for i in range(len(stem_knots) - 1):
        x0, y0 = stem_knots[i]
        x1, y1 = stem_knots[i + 1]
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1), (-1, 1)):
            draw.line([(x0 + ox, y0 + oy), (x1 + ox, y1 + oy)], fill=fol[0], width=1)
    for (x0, y0), (x1, y1) in stalks:
        for ox, oy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            draw.line([(x0 + ox, y0 + oy), (x1 + ox, y1 + oy)], fill=fol[0], width=1)

    # Shaded stem core (top-left lit foliage[5], right/lower shaded foliage[3]/foliage[2])
    for i in range(len(stem_knots) - 1):
        x0, y0 = stem_knots[i]
        x1, y1 = stem_knots[i + 1]
        draw.line([(x0, y0 + 1), (x1, y1 + 1)], fill=fol[2], width=1)
        draw.line([(x0 + 1, y0), (x1 + 1, y1)], fill=fol[3], width=1)
        draw.line([(x0, y0), (x1, y1)], fill=fol[5], width=1)

    for (x0, y0), (x1, y1) in stalks:
        draw.line([(x0, y0 + 1), (x1, y1 + 1)], fill=fol[2], width=1)
        draw.line([(x0, y0), (x1, y1)], fill=fol[4], width=1)

    # Clasping node bracts and crooked elbow highlights
    for kx, ky in ((7, 18), (11, 12), (7, 6)):
        px(img, kx, ky, fol[6])
        px(img, kx - 1, ky - 1, fol[5])
        px(img, kx - 2, ky - 1, fol[0])
        px(img, kx - 1, ky - 2, fol[0])

    # Small unopened chicory bud at stem apex (8..10, 1..4)
    bud_grid = [
        ".00.",
        "0430",
        "0530",
        ".040",
    ]
    stamp_grid(img, 7, 1, bud_grid, fol)
    px(img, 8, 2, blu[4])
    px(img, 9, 2, blu[3])
    px(img, 8, 1, blu[0])
    px(img, 9, 1, blu[0])

    # 4. Three broad sky-blue flower disks carried along the right side of the crooked stem
    draw_chicory_disk(img, 18, 5, wide=False, seed_offset=0)
    draw_chicory_disk(img, 24, 12, wide=True, seed_offset=1)
    draw_chicory_disk(img, 17, 18, wide=False, seed_offset=2)

    return img


def make_driftwood_fan_root():
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    stn = PAL["stone"]
    yel = PAL["yellow"]

    # 1. Soft opaque contact shadow beneath flat driftwood slab and splayed prongs
    hspan(img, 3, 21, 13, ink[0])
    hspan(img, 4, 20, 14, ink[1])
    hspan(img, 8, 16, 14, ink[0])
    hspan(img, 20, 28, 14, ink[1])
    hspan(img, 21, 27, 15, ink[0])
    px(img, 28, 15, ink[1])

    # 2. Main flat bleached driftwood trunk slab (x=1..22, y=2..13)
    # Base silhouette polygon
    draw.polygon(
        [(2, 5), (4, 3), (7, 2), (20, 2), (22, 4), (22, 11), (17, 13), (8, 13), (3, 12), (1, 10), (1, 6)],
        fill=stn[0],
    )

    # Broad bleached upper face (top plane: y=3..8, ~45% of object height)
    draw.rectangle([4, 4, 20, 8], fill=stn[5])
    hspan(img, 7, 20, 3, stn[6])
    hspan(img, 4, 19, 4, stn[6])
    hspan(img, 5, 11, 5, stn[6])
    hspan(img, 15, 20, 4, stn[5])
    # Subtle weathered bleached wood grain streaks on top plane
    hspan(img, 5, 8, 6, stn[4])
    hspan(img, 16, 20, 6, stn[4])
    hspan(img, 5, 12, 7, stn[6])
    hspan(img, 4, 20, 8, stn[4])
    hspan(img, 6, 10, 8, stn[5])

    # Worn rounded left butt end showing weathered end-grain in 3/4 view
    px(img, 2, 4, stn[0])
    px(img, 3, 3, stn[0])
    px(img, 2, 5, stn[4])
    px(img, 3, 4, stn[5])
    px(img, 2, 6, stn[3])
    px(img, 3, 5, stn[4])
    px(img, 2, 7, stn[4])
    px(img, 3, 6, stn[3])
    px(img, 2, 8, stn[2])
    px(img, 3, 7, stn[4])
    px(img, 2, 9, stn[3])
    px(img, 3, 8, stn[3])
    px(img, 2, 10, stn[1])
    px(img, 2, 11, stn[0])

    # Shaded 3/4 front face showing slab thickness & longitudinal cracks (y=9..12)
    hspan(img, 3, 20, 9, stn[3])
    hspan(img, 5, 8, 9, stn[2])
    hspan(img, 17, 19, 9, stn[2])
    hspan(img, 3, 20, 10, stn[2])
    hspan(img, 9, 13, 10, stn[3])
    hspan(img, 3, 19, 11, stn[1])
    hspan(img, 5, 7, 11, stn[2])
    hspan(img, 8, 16, 12, stn[1])
    # Bottom outline contour
    hspan(img, 3, 7, 12, stn[0])
    hspan(img, 17, 19, 12, stn[0])
    hspan(img, 8, 16, 13, stn[0])

    # 3. Right end worn into three distinct splayed blunt prongs with clear gaps
    # Prong 1 (upper/back blunt prong: x=20..28, y=1..4)
    prong1 = [
        ".0000000.",
        "566655540",
        ".43322320",
        ".5400000.",
    ]
    stamp_grid(img, 20, 1, prong1, stn)

    # Crotch 1 & transparent notch at y=5
    px(img, 21, 5, stn[5])
    px(img, 22, 5, stn[3])
    px(img, 23, 5, stn[0])
    for x in range(24, 32):
        px(img, x, 5, TRANSPARENT)

    # Prong 2 (middle longest blunt prong: x=20..30, y=6..9)
    prong2 = [
        "5554000000.",
        "56666555540",
        "43332332220",
        "3220000000.",
    ]
    stamp_grid(img, 20, 6, prong2, stn)

    # Crotch 2 & transparent notch at y=10
    px(img, 20, 10, stn[3])
    px(img, 21, 10, stn[2])
    px(img, 22, 10, stn[0])
    for x in range(23, 32):
        px(img, x, 10, TRANSPARENT)

    # Prong 3 (lower/front blunt prong: x=19..28, y=11..14)
    prong3 = [
        "455400000.",
        "3555544430",
        "1222212110",
        ".00000000.",
    ]
    stamp_grid(img, 19, 11, prong3, stn)

    # 4. Deep ochre groove cutting diagonally across the broad upper face and front bevel
    # Indent back edge slightly where the groove enters
    px(img, 10, 2, TRANSPARENT)
    px(img, 11, 2, TRANSPARENT)

    groove_pixels = [
        # y=3 (back notch entry)
        (9, 3, stn[4]), (10, 3, yel[0]), (11, 3, yel[0]), (12, 3, yel[2]), (13, 3, stn[6]),
        # y=4
        (9, 4, stn[4]), (10, 4, yel[0]), (11, 4, yel[1]), (12, 4, yel[2]), (13, 4, yel[3]),
        # y=5
        (10, 5, stn[4]), (11, 5, yel[0]), (12, 5, yel[1]), (13, 5, yel[2]), (14, 5, yel[4]),
        # y=6
        (11, 6, stn[4]), (12, 6, yel[0]), (13, 6, yel[1]), (14, 6, yel[2]), (15, 6, yel[3]),
        # y=7
        (12, 7, stn[4]), (13, 7, yel[0]), (14, 7, yel[1]), (15, 7, yel[2]), (16, 7, yel[4]),
        # y=8 (cuts across front-top bevel)
        (13, 8, yel[0]), (14, 8, yel[0]), (15, 8, yel[2]), (16, 8, yel[3]),
        # y=9..10 (visible V-channel depth on front face)
        (14, 9, yel[0]), (15, 9, yel[1]), (16, 9, yel[2]),
        (15, 10, yel[0]),
    ]
    for gx, gy, gc in groove_pixels:
        px(img, gx, gy, gc)

    return img


def draw_lime_tuft(img, x0, y0, variant=0):
    fol = PAL["foliage"]
    if variant == 0:
        rows = [
            ".00.00.",
            "0650650",
            "0665540",
            "0554530",
            "0434320",
            ".03220.",
            "..000..",
        ]
    elif variant == 1:
        rows = [
            ".0.00.0",
            "0606505",
            "0665540",
            "0545430",
            "0433320",
            ".03220.",
            "..000..",
        ]
        # Ensure right spike on row 1 is outlined
        stamp_grid(img, x0, y0, rows, fol)
        px(img, x0 + 6, y0 + 1, fol[0])
        return
    else:
        rows = [
            ".00.00.",
            "0650540",
            "0655540",
            "0545430",
            "0433220",
            ".03210.",
            "..000..",
        ]
    stamp_grid(img, x0, y0, rows, fol)


def draw_rose_cone(img, x0, y0, variant=0):
    pnk = PAL["pink"]
    if variant == 0:
        rows = [
            "..00..",
            ".0540.",
            "043420",
            "031310",
            "044230",
            "021310",
            "033220",
            ".0210.",
            "..00..",
        ]
    else:
        rows = [
            "..00..",
            ".0540.",
            "044320",
            "031210",
            "043420",
            "021210",
            "032310",
            ".0210.",
            "..00..",
        ]
    stamp_grid(img, x0, y0, rows, pnk)


def make_larch_cone_branch():
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    wod = PAL["wood"]

    # 1. Soft opaque contact shadow under the resting bent elbow & lower branch curve
    hspan(img, 7, 10, 13, ink[1])
    hspan(img, 21, 24, 13, ink[1])
    hspan(img, 10, 21, 14, ink[1])
    hspan(img, 12, 19, 14, ink[0])
    hspan(img, 12, 19, 15, ink[1])
    hspan(img, 14, 17, 15, ink[0])

    # 2. Fallen woody larch bough lying on its bent elbow (left limb -> low elbow -> right limb)
    # Define bottom contour y_bot(x) and thickness so the bent elbow rests at (14..17, 14)
    branch_cols = {
        1: (8, 10),
        2: (7, 11),
        3: (7, 11),
        4: (8, 11),
        5: (8, 11),
        6: (8, 12),
        7: (9, 12),
        8: (9, 12),
        9: (9, 12),
        10: (9, 13),
        11: (10, 13),
        12: (10, 13),
        13: (10, 13),
        14: (10, 14),
        15: (10, 14),
        16: (10, 14),
        17: (10, 14),
        18: (10, 13),
        19: (10, 13),
        20: (10, 13),
        21: (9, 13),
        22: (9, 12),
        23: (9, 12),
        24: (8, 12),
        25: (8, 12),
        26: (8, 11),
        27: (8, 11),
        28: (7, 11),
        29: (7, 10),
        30: (7, 10),
    }

    for x, (yt, yb) in branch_cols.items():
        px(img, x, yt, wod[0])
        px(img, x, yb, wod[0])
        if x in (1, 30):
            for y in range(yt, yb + 1):
                px(img, x, y, wod[0])
        else:
            # Top plane of woody bough (lit from top-left)
            if yt + 1 < yb:
                top_shade = wod[5] if (x + yt) % 3 != 0 else wod[4]
                px(img, x, yt + 1, top_shade)
            # Mid bark transition
            if yt + 2 < yb:
                mid_shade = wod[3] if x % 2 == 0 else wod[4]
                px(img, x, yt + 2, mid_shade)
            # Lower/front shaded bark face
            for y in range(yt + 3, yb):
                low_shade = wod[2] if (x + y) % 2 == 0 else wod[1]
                px(img, x, y, low_shade)
            if yb - yt == 3:
                px(img, x, yb - 1, wod[2])

    # Cut pale heartwood end on the left (x=2, y=8..10) & knot highlight on the bent elbow
    px(img, 2, 8, wod[6])
    px(img, 2, 9, wod[5])
    px(img, 2, 10, wod[3])
    px(img, 14, 11, wod[6])
    px(img, 15, 11, wod[5])
    px(img, 16, 12, wod[4])
    px(img, 29, 8, wod[5])
    px(img, 29, 9, wod[2])

    # 3. Three chunky tufts of lime needles along the top of the bough
    draw_lime_tuft(img, 2, 3, variant=0)
    draw_lime_tuft(img, 13, 5, variant=1)
    draw_lime_tuft(img, 23, 3, variant=2)

    # 4. Two upright rose-colored cones seated along the top between the tufts
    # Small woody cone-base seats connecting cones to the bough
    draw.rectangle([9, 9, 12, 10], fill=wod[3])
    draw.rectangle([19, 9, 22, 10], fill=wod[3])
    draw_rose_cone(img, 8, 1, variant=0)
    draw_rose_cone(img, 18, 1, variant=1)

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(1337)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    out_path = pathlib.Path(out_dir)

    sprites = [
        ("fa-wild-chicory-spray", (32, 32), make_wild_chicory_spray()),
        ("fa-driftwood-fan-root", (32, 16), make_driftwood_fan_root()),
        ("fa-larch-cone-branch", (32, 16), make_larch_cone_branch()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        img.save(out_path / f"{sprite_id}.png", format="PNG")


if __name__ == "__main__":
    main()