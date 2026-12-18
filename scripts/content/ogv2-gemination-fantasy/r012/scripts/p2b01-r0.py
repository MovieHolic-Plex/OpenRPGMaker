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
ALLOWED_RGB = {(rgba[0], rgba[1], rgba[2]) for cols in PAL.values() for rgba in cols}


def C(ramp, idx):
    return PAL[ramp][idx]


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put_px(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def stamp_grid(img, ox, oy, rows, legend):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                put_px(img, ox + dx, oy + dy, legend[ch])


def draw_temple_rams():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # Opaque floor contact shadow under rectangular plinth (shifted slightly down-right)
    hline(img, 3, 45, 29, C("ink", 0))
    put_px(img, 2, 29, C("ink", 1))
    put_px(img, 46, 29, C("ink", 1))
    hline(img, 5, 44, 30, C("ink", 1))
    vline(img, 46, 22, 24, C("ink", 1))
    vline(img, 46, 25, 28, C("ink", 0))

    # Rectangular stone plinth (3/4 top-down: visible top plane y=17..22, front face y=23..28)
    hline(img, 4, 43, 17, C("stone", 0))
    vline(img, 3, 18, 26, C("stone", 0))
    vline(img, 44, 18, 26, C("stone", 0))

    # Plinth top plane
    fill_rect(img, 4, 18, 27, 21, C("stone", 5))
    fill_rect(img, 28, 18, 43, 21, C("stone", 4))
    hline(img, 4, 26, 18, C("stone", 6))
    vline(img, 4, 18, 21, C("stone", 6))
    vline(img, 43, 18, 21, C("stone", 3))

    # Masonry slab seams on plinth top plane
    vline(img, 15, 18, 21, C("stone", 3))
    put_px(img, 16, 18, C("stone", 6))
    vline(img, 32, 18, 21, C("stone", 3))
    put_px(img, 33, 18, C("stone", 5))

    # Cast shadows of the two squat rams onto plinth top plane (leaving center triangle base bright)
    fill_rect(img, 6, 19, 18, 21, C("stone", 1))
    vline(img, 19, 20, 21, C("stone", 2))
    fill_rect(img, 29, 19, 42, 21, C("stone", 1))
    vline(img, 28, 20, 21, C("stone", 2))

    # Plinth top front cornice edge
    hline(img, 4, 25, 22, C("stone", 6))
    hline(img, 26, 41, 22, C("stone", 5))
    hline(img, 42, 43, 22, C("stone", 3))
    put_px(img, 15, 22, C("stone", 3))
    put_px(img, 32, 22, C("stone", 2))

    # Plinth front elevation with carved relief panels
    hline(img, 4, 43, 23, C("stone", 1))
    fill_rect(img, 4, 24, 23, 26, C("stone", 3))
    fill_rect(img, 24, 24, 43, 26, C("stone", 2))

    # Corner & center pilasters
    vline(img, 4, 23, 26, C("stone", 5))
    vline(img, 5, 24, 26, C("stone", 4))
    vline(img, 6, 24, 26, C("stone", 2))

    vline(img, 22, 23, 26, C("stone", 4))
    vline(img, 23, 24, 26, C("stone", 3))
    vline(img, 24, 24, 26, C("stone", 3))
    vline(img, 25, 23, 26, C("stone", 1))

    vline(img, 41, 24, 26, C("stone", 3))
    vline(img, 42, 24, 26, C("stone", 2))
    vline(img, 43, 23, 26, C("stone", 1))

    # Left & right recessed frieze reliefs
    hline(img, 8, 20, 24, C("stone", 1))
    put_px(img, 8, 25, C("stone", 1))
    hline(img, 9, 19, 25, C("stone", 4))
    hline(img, 8, 20, 26, C("stone", 2))

    hline(img, 27, 39, 24, C("stone", 1))
    put_px(img, 27, 25, C("stone", 1))
    hline(img, 28, 38, 25, C("stone", 3))
    hline(img, 27, 39, 26, C("stone", 1))

    # Stepped base foot of plinth
    put_px(img, 2, 27, C("stone", 0))
    put_px(img, 45, 27, C("stone", 0))
    hline(img, 3, 23, 27, C("stone", 5))
    hline(img, 24, 42, 27, C("stone", 4))
    hline(img, 43, 44, 27, C("stone", 2))
    hline(img, 2, 45, 28, C("stone", 0))

    # Two squat basalt ram statues facing each other, pale carved horns touching
    # at x=23..24 (y=5..8) directly above a crisp triangular gap between their chests (y=9..20)
    legend = {
        "k": C("kuro", 0),
        "1": C("kuro", 1),
        "2": C("kuro", 2),
        "3": C("kuro", 3),
        "4": C("kuro", 4),
        "5": C("kuro", 5),
        "6": C("kuro", 6),
        "c": C("cream", 0),
        "a": C("cream", 1),
        "b": C("cream", 2),
        "d": C("cream", 3),
        "e": C("cream", 4),
        "f": C("cream", 5),
        "g": C("cream", 6),
    }

    ram_rows = [
        "...............ccccc........ccccc...............",
        ".............ccfgfdec......cefgfdcc.............",
        "............cfgfeadfgcc..ccgfdaefedc............",
        "...........cfgecckcefgfccfgfeckccebdc...........",
        "...........cfdack5kcegfeafgdck4kcebdc...........",
        "......kkkkkkcfbc554cedbdadbdc443cebckkkkkk......",
        ".....k655544cfebc4614cccccc5143cfdbc444443k.....",
        "....kk6555443ccfec3451k..k1543cefcc3444432kk....",
        "....k545554443cccc3322k..k3222cccc344443321k....",
        "....k424444443344432kk....kk443323333332212k....",
        "....kk134333323443322k....k443322222232211kk....",
        ".....k34332222134322k......k43321222223221k.....",
        ".....k34321222123321k......k33221211212211k.....",
        ".....k2332111113432k........k3322111112221k.....",
        ".....k2333221223321k........k3322111122211k.....",
        "......k23321k13321k..........k32211k22211k......",
        "......k22211k22211k..........k22111k21111k......",
        "......k2211kk2211k............k2111kk2111k......",
        "......kkkkkkkkkkkk............kkkkkkkkkkkk......",
    ]
    assert all(len(r) == 48 for r in ram_rows)
    stamp_grid(img, 0, 2, ram_rows, legend)
    return img


def draw_carrying_pole(img, y_top, shaded_center=False):
    # Opaque pole spanning x=1..46, 4px tall (y_top .. y_top+3) with gold ferrules at ends
    hline(img, 1, 4, y_top, C("yellow", 0))
    hline(img, 5, 42, y_top, C("cedar", 0))
    hline(img, 43, 46, y_top, C("yellow", 0))

    hline(img, 1, 4, y_top + 3, C("yellow", 0))
    hline(img, 5, 42, y_top + 3, C("cedar", 0))
    hline(img, 43, 46, y_top + 3, C("yellow", 0))

    vline(img, 1, y_top + 1, y_top + 2, C("yellow", 0))
    vline(img, 46, y_top + 1, y_top + 2, C("yellow", 0))

    # Left gold end-cap & ring (x=2..5)
    put_px(img, 2, y_top + 1, C("yellow", 5))
    put_px(img, 3, y_top + 1, C("yellow", 4))
    put_px(img, 4, y_top + 1, C("yellow", 3))
    put_px(img, 5, y_top + 1, C("yellow", 4))

    put_px(img, 2, y_top + 2, C("yellow", 3))
    put_px(img, 3, y_top + 2, C("yellow", 2))
    put_px(img, 4, y_top + 2, C("yellow", 1))
    put_px(img, 5, y_top + 2, C("yellow", 2))

    # Right gold end-cap & ring (x=42..45)
    put_px(img, 42, y_top + 1, C("yellow", 3))
    put_px(img, 43, y_top + 1, C("yellow", 4))
    put_px(img, 44, y_top + 1, C("yellow", 3))
    put_px(img, 45, y_top + 1, C("yellow", 2))

    put_px(img, 42, y_top + 2, C("yellow", 1))
    put_px(img, 43, y_top + 2, C("yellow", 2))
    put_px(img, 44, y_top + 2, C("yellow", 2))
    put_px(img, 45, y_top + 2, C("yellow", 1))

    # Left extending cedar pole shaft (x=6..11)
    left_top = [6, 5, 5, 5, 4, 3]
    left_front = [3, 3, 2, 3, 2, 1]
    for i, x in enumerate(range(6, 12)):
        put_px(img, x, y_top + 1, C("cedar", left_top[i]))
        put_px(img, x, y_top + 2, C("cedar", left_front[i]))

    # Right extending cedar pole shaft (x=36..41), shaded near right edge of litter base
    right_top = [1, 2, 4, 5, 4, 3]
    right_front = [1, 1, 2, 2, 2, 1]
    for i, x in enumerate(range(36, 42)):
        put_px(img, x, y_top + 1, C("cedar", right_top[i]))
        put_px(img, x, y_top + 2, C("cedar", right_front[i]))

    # Center span (x=12..35)
    for x in range(12, 36):
        if shaded_center:
            put_px(img, x, y_top + 1, C("cedar", 3 if x < 24 else 2))
            put_px(img, x, y_top + 2, C("cedar", 2 if x < 23 else 1))
        else:
            put_px(img, x, y_top + 1, C("cedar", 4))
            put_px(img, x, y_top + 2, C("cedar", 2))


def draw_temple_procession_litter():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # Contact shadows under the four extending carrying pole ends & central litter base
    hline(img, 3, 11, 23, C("ink", 0))
    put_px(img, 2, 23, C("ink", 1))
    hline(img, 36, 45, 23, C("ink", 0))
    put_px(img, 46, 23, C("ink", 1))

    hline(img, 2, 45, 29, C("ink", 0))
    put_px(img, 1, 29, C("ink", 1))
    put_px(img, 46, 29, C("ink", 1))
    hline(img, 12, 36, 30, C("ink", 1))

    # Two long horizontal carrying poles (rear pole y=19..22, front pole y=25..28)
    # extending well beyond the x=11..36 litter base on both left and right
    draw_carrying_pole(img, 19, shaded_center=False)
    draw_carrying_pole(img, 25, shaded_center=True)

    # Red lacquer & gold clamping brackets mounting the litter base onto the front pole
    for bx, top_cols, bot_cols in [
        (13, [C("red", 4), C("yellow", 4), C("red", 3)], [C("red", 2), C("yellow", 2), C("red", 1)]),
        (32, [C("red", 3), C("yellow", 3), C("red", 2)], [C("red", 2), C("yellow", 1), C("red", 1)]),
    ]:
        hline(img, bx, bx + 2, 25, C("red", 0))
        hline(img, bx, bx + 2, 28, C("red", 0))
        for i in range(3):
            put_px(img, bx + i, 26, top_cols[i])
            put_px(img, bx + i, 27, bot_cols[i])

    # Open red lacquer litter with 5-petal gold lotus backrest above broad 3/4 ivory seat
    legend = {
        "r": C("red", 0),
        "1": C("red", 1),
        "2": C("red", 2),
        "3": C("red", 3),
        "4": C("red", 4),
        "5": C("red", 5),
        "y": C("yellow", 0),
        "A": C("yellow", 1),
        "B": C("yellow", 2),
        "C": C("yellow", 3),
        "D": C("yellow", 4),
        "E": C("yellow", 5),
        "c": C("cream", 0),
        "u": C("cream", 1),
        "v": C("cream", 2),
        "w": C("cream", 3),
        "i": C("cream", 4),
        "j": C("cream", 5),
        "k": C("cream", 6),
    }

    litter_rows = [
        "............yy............",
        ".......yy..yEEy..yy.......",
        "......yEDyyEDDCyyDCy......",
        "...yy.yEDCACEDCBADBy.yy...",
        "..yEDyEDCAEDDCBAADCByDCy..",
        "..yECADCBAEDDCBAACCBADBy..",
        "..yDCBADCBEDCBBADCBADCBy..",
        "..yCBAADCByEDDCyDCBACBBy..",
        "...yCBACBAyDCBCyDCBABBy...",
        ".rrryBACBAyCBBAyCBABAyrrr.",
        "r54ryDDCCCCCCCCCCCCBAyr43r",
        "r54ryyyyyyyyyyyyyyyyyyr43r",
        "r54rwiiiiiiiiiiiiiiiwvr43r",
        "rEDrikkkkkjjjjjjjjjjivrDCr",
        "r32rikkkkkkjjjjjjjjjivr21r",
        "r31rijjjjjjjjjjjjjjiivr21r",
        "r32rikkkkkkkkjjjjjjiivr21r",
        "r32rcwwwwwwwwvvvvvvvucr21r",
        "r44rccccccccccccccccccr33r",
        "r554444444444433333333332r",
        "r332222222222222222222111r",
        "r3D1222yEDDDDDDCBAy2111C1r",
        "r321222yBBBBBBBBAAy211121r",
        ".r4333333333332222222221r.",
        ".rrrrrrrrrrrrrrrrrrrrrrrr.",
    ]
    assert all(len(r) == 26 for r in litter_rows)
    stamp_grid(img, 11, 1, litter_rows, legend)
    return img


def draw_temple_prayer_beads():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Sandalwood beads arranged in a foreshortened 3/4 oval on the floor (ordered back to front)
    # Top center bead is 6x5; 6 symmetric pairs of 5x5 beads step around the oval
    beads_5x5 = [
        (9, 2, True),
        (18, 2, False),
        (5, 4, True),
        (22, 4, False),
        (2, 7, True),
        (25, 7, False),
        (3, 11, True),
        (24, 11, False),
        (6, 14, False),
        (21, 14, False),
        (9, 16, False),
        (18, 16, False),
    ]

    # Pass 1: Floor contact shadows beneath every bead (visible around & inside oval hole)
    hline(img, 14, 17, 6, C("ink", 0))
    put_px(img, 18, 5, C("ink", 1))
    put_px(img, 18, 6, C("ink", 1))

    for bx, by, _ in beads_5x5:
        hline(img, bx + 1, bx + 3, by + 5, C("ink", 0))
        put_px(img, bx + 4, by + 4, C("ink", 1))
        put_px(img, bx + 4, by + 5, C("ink", 1))

    # Contact shadow for larger ivory bead at near end
    hline(img, 13, 18, 22, C("ink", 0))
    put_px(img, 19, 20, C("ink", 1))
    put_px(img, 19, 21, C("ink", 1))
    put_px(img, 20, 21, C("ink", 1))

    cha_legend = {str(i): C("cha", i) for i in range(8)}

    # Pass 2: Top-center 6x5 sandalwood bead (x=13..18, y=1..5)
    top_bead = [
        ".0000.",
        "076640",
        "065530",
        "043320",
        ".0000.",
    ]
    stamp_grid(img, 13, 1, top_bead, cha_legend)

    # Pass 3: 12 fist-sized 5x5 sandalwood beads in back-to-front Y order
    lit_bead = [
        ".000.",
        "07640",
        "06530",
        "04320",
        ".000.",
    ]
    shaded_bead = [
        ".000.",
        "06540",
        "05430",
        "03210",
        ".000.",
    ]
    for bx, by, bright in beads_5x5:
        stamp_grid(img, bx, by, lit_bead if bright else shaded_bead, cha_legend)

    # Pass 4: Larger 8x7 ivory guru bead at the near end (x=12..19, y=15..21)
    near_legend = {
        "c": C("cream", 0),
        "u": C("cream", 1),
        "v": C("cream", 2),
        "w": C("cream", 3),
        "i": C("cream", 4),
        "j": C("cream", 5),
        "k": C("cream", 6),
        "m": C("maple", 0),
        "1": C("maple", 1),
        "2": C("maple", 2),
        "3": C("maple", 3),
        "4": C("maple", 4),
        "5": C("maple", 5),
        "s": C("ink", 0),
        "t": C("ink", 1),
    }

    ivory_bead_rows = [
        "..cccc..",
        ".ckkkjc.",
        "ckkjjjic",
        "ckjjjiwc",
        "cjiwiwvc",
        ".cwvvuc.",
        "..c42c..",
    ]
    assert all(len(r) == 8 for r in ivory_bead_rows)
    stamp_grid(img, 12, 15, ivory_bead_rows, near_legend)

    # Pass 5: Broad crimson tassel fanning out across the floor at the near end (x=7..24, y=22..30)
    tassel_rows = [
        "......m5432m......",
        ".....m454332mt....",
        "....m54324321mt...",
        "...m5431442321mt..",
        "..m543144213321mt.",
        ".m54214321321221ms",
        ".mmmm1321m221mmmms",
        "..sssmmmmmmmmmssst",
        ".....tssssssst....",
    ]
    assert all(len(r) == 18 for r in tassel_rows)
    stamp_grid(img, 7, 22, tassel_rows, near_legend)
    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at pixel index {idx}")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-rams", (48, 32), draw_temple_rams()),
        ("fa-temple-procession-litter", (48, 32), draw_temple_procession_litter()),
        ("fa-temple-prayer-beads", (32, 32), draw_temple_prayer_beads()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()