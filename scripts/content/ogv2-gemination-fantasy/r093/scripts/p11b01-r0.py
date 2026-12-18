import math
import os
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
VALID_RGBS = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, y, x1, x2, color):
    for x in range(x1, x2 + 1):
        put_px(img, x, y, color)


def draw_dwarven_granite_pie_crimper():
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    gr = RAMPS["ibushi"]     # 0..7 granite ramp
    fe = RAMPS["kawara"]     # 0..7 dark blue-forged iron ramp
    do = RAMPS["cream"]      # 0..6 pale dough & dumpling ramp
    sh = RAMPS["asphalt"]    # 0..5 contact shadow ramp

    # ---------------------------------------------------------
    # 0. Contact shadows on ground plane (opaque dark shades)
    # ---------------------------------------------------------
    # Under the low iron foot of the press (x = 2..18)
    put_px(img, 2, 26, sh[1])
    hspan(img, 26, 7, 14, sh[0])  # shadow inside central foot arch
    put_px(img, 3, 27, sh[1])
    hspan(img, 27, 4, 17, sh[0])
    put_px(img, 18, 27, sh[1])

    # Under the folded half-moon dumpling (x = 21..29, y = 29..30)
    put_px(img, 21, 28, sh[1])
    put_px(img, 29, 28, sh[1])
    put_px(img, 22, 29, sh[1])
    hspan(img, 29, 23, 27, sh[0])
    put_px(img, 28, 29, sh[1])
    for x in (23, 25, 27):
        put_px(img, x, 30, sh[0])
    for x in (24, 26):
        put_px(img, x, 30, sh[1])

    # ---------------------------------------------------------
    # 1. Low Forged Iron Foot / Base under the lower granite half
    # ---------------------------------------------------------
    # Left iron foot (x = 3..6, y = 22..26)
    draw.rectangle([3, 22, 6, 26], fill=fe[0])
    put_px(img, 4, 23, fe[5])
    put_px(img, 5, 23, fe[3])
    put_px(img, 4, 24, fe[3])
    put_px(img, 5, 24, fe[2])
    put_px(img, 6, 24, fe[1])
    put_px(img, 4, 25, fe[2])
    put_px(img, 5, 25, fe[1])

    # Arched low iron base collar connecting the two feet (x = 7..14, y = 23..25)
    hspan(img, 23, 7, 14, fe[0])
    hspan(img, 24, 7, 10, fe[2])
    hspan(img, 24, 11, 14, fe[1])
    hspan(img, 25, 7, 14, fe[0])

    # Right iron foot (x = 15..18, y = 22..26)
    draw.rectangle([15, 22, 18, 26], fill=fe[0])
    put_px(img, 16, 23, fe[3])
    put_px(img, 17, 23, fe[2])
    put_px(img, 15, 24, fe[1])
    put_px(img, 16, 24, fe[2])
    put_px(img, 17, 24, fe[1])
    put_px(img, 16, 25, fe[1])
    put_px(img, 17, 25, fe[1])

    # ---------------------------------------------------------
    # 2. Upper Half-Disc lying open flat (y = 1..9, x = 1..21)
    #    Concave inner stone mold + broad radial crimping teeth
    # ---------------------------------------------------------
    # y = 1: top semicircular outline
    hspan(img, 1, 8, 14, gr[0])

    # y = 2: upper toothed rim
    hspan(img, 2, 5, 7, gr[0])
    put_px(img, 8, 2, gr[7])
    put_px(img, 9, 2, gr[6])
    put_px(img, 10, 2, gr[2])  # radial groove
    put_px(img, 11, 2, gr[7])
    put_px(img, 12, 2, gr[6])
    put_px(img, 13, 2, gr[2])  # radial groove
    put_px(img, 14, 2, gr[6])
    hspan(img, 2, 15, 17, gr[0])

    # y = 3: broad radial crimping teeth around upper arc
    hspan(img, 3, 3, 4, gr[0])
    put_px(img, 5, 3, gr[7])
    put_px(img, 6, 3, gr[6])
    put_px(img, 7, 3, gr[2])   # radial groove
    put_px(img, 8, 3, gr[7])
    put_px(img, 9, 3, gr[6])
    put_px(img, 10, 3, gr[2])  # radial groove
    put_px(img, 11, 3, gr[6])
    put_px(img, 12, 3, gr[5])
    put_px(img, 13, 3, gr[2])  # radial groove
    put_px(img, 14, 3, gr[6])
    put_px(img, 15, 3, gr[5])
    put_px(img, 16, 3, gr[1])  # radial groove
    put_px(img, 17, 3, gr[5])
    hspan(img, 3, 18, 19, gr[0])

    # y = 4: left/right teeth + top inner drop-shadow of concave mold cavity
    put_px(img, 2, 4, gr[0])
    put_px(img, 3, 4, gr[7])
    put_px(img, 4, 4, gr[6])
    put_px(img, 5, 4, gr[2])   # radial groove continuation
    put_px(img, 6, 4, gr[6])
    hspan(img, 4, 7, 11, gr[1])   # concave drop-wall shadow (top-left light blocked by rim)
    hspan(img, 4, 12, 15, gr[2])
    put_px(img, 16, 4, gr[5])
    put_px(img, 17, 4, gr[1])  # radial groove continuation
    put_px(img, 18, 4, gr[5])
    put_px(img, 19, 4, gr[4])
    put_px(img, 20, 4, gr[0])

    # y = 5: horizontal radial grooves on left & right rims + concave basin
    put_px(img, 1, 5, gr[0])
    hspan(img, 5, 2, 4, gr[2])    # left radial groove
    hspan(img, 5, 5, 6, gr[1])    # left concave inner shadow
    hspan(img, 5, 7, 11, gr[3])
    hspan(img, 5, 12, 16, gr[4])
    put_px(img, 17, 5, gr[4])
    hspan(img, 5, 18, 20, gr[1])  # right radial groove
    put_px(img, 21, 5, gr[0])

    # y = 6: broad 2px side teeth + concave basin brightening toward bottom-right
    put_px(img, 1, 6, gr[0])
    put_px(img, 2, 6, gr[7])
    put_px(img, 3, 6, gr[6])
    put_px(img, 4, 6, gr[6])
    put_px(img, 5, 6, gr[2])
    hspan(img, 6, 6, 8, gr[3])
    put_px(img, 9, 6, gr[4])      # subtle granite mineral fleck
    hspan(img, 6, 10, 14, gr[4])
    hspan(img, 6, 15, 17, gr[5])
    put_px(img, 18, 6, gr[5])
    put_px(img, 19, 6, gr[4])
    put_px(img, 20, 6, gr[4])
    put_px(img, 21, 6, gr[0])

    # y = 7: second row of broad 2px side teeth + concave basin floor
    put_px(img, 1, 7, gr[0])
    put_px(img, 2, 7, gr[6])
    put_px(img, 3, 7, gr[6])
    put_px(img, 4, 7, gr[5])
    put_px(img, 5, 7, gr[2])
    hspan(img, 7, 6, 8, gr[3])
    hspan(img, 7, 9, 12, gr[4])
    put_px(img, 13, 7, gr[3])     # granite speckle
    hspan(img, 7, 14, 17, gr[5])
    put_px(img, 18, 7, gr[5])
    put_px(img, 19, 7, gr[4])
    put_px(img, 20, 7, gr[3])
    put_px(img, 21, 7, gr[0])

    # y = 8: outer slab side thickness + lower radial grooves + flat hinge apron
    put_px(img, 1, 8, gr[0])
    put_px(img, 2, 8, gr[3])      # thick upper slab left side-wall
    hspan(img, 8, 3, 4, gr[2])    # left radial groove
    put_px(img, 5, 8, gr[3])
    hspan(img, 8, 6, 11, gr[4])
    hspan(img, 8, 12, 16, gr[5])
    put_px(img, 17, 8, gr[4])
    hspan(img, 8, 18, 19, gr[1])  # right radial groove
    put_px(img, 20, 8, gr[1])     # thick upper slab right side-wall
    put_px(img, 21, 8, gr[0])

    # y = 9: upper half curves inward toward the pinched hinge waist
    put_px(img, 2, 9, gr[0])
    put_px(img, 3, 9, gr[5])      # corner tooth lug
    put_px(img, 4, 9, gr[4])
    hspan(img, 9, 5, 11, gr[3])   # straight stone bevel above hinge
    hspan(img, 9, 12, 17, gr[2])
    put_px(img, 18, 9, gr[3])     # corner tooth lug
    put_px(img, 19, 9, gr[2])
    put_px(img, 20, 9, gr[0])

    # ---------------------------------------------------------
    # 3. Thick Granite Front Vertical Wall of Lower Half-Disc
    #    (5px deep stone block shaded cylindrically from top-left)
    # ---------------------------------------------------------
    wall_spans = {
        1: (15, 19),
        2: (16, 20),
        3: (17, 21),
        4: (17, 22),
        5: (18, 23),
        6: (18, 23),
        7: (18, 23),
        8: (19, 24),
        9: (19, 24),
        10: (19, 24),
        11: (19, 24),
        12: (19, 24),
        13: (19, 24),
        14: (19, 24),
        15: (18, 23),
        16: (18, 23),
        17: (18, 23),
        18: (17, 22),
        19: (17, 21),
        20: (16, 20),
        21: (15, 19),
    }
    for x, (yt, yb) in wall_spans.items():
        if x in (1, 21):
            for y in range(yt, yb + 1):
                put_px(img, x, y, gr[0])
            continue
        put_px(img, x, yb, gr[0])  # bottom granite outline
        for y in range(yt, yb):
            if x == 2:
                col = gr[3]
            elif x in (3, 4):
                col = gr[3] if y == yb - 1 else gr[4]
            elif 5 <= x <= 9:
                if y == yt + 1 and x != 7:
                    col = gr[5]
                elif y == yb - 1:
                    col = gr[3]
                else:
                    col = gr[4]
            elif 10 <= x <= 13:
                if y == yt + 1 and x in (11, 12):
                    col = gr[4]
                elif y == yb - 1:
                    col = gr[2]
                else:
                    col = gr[3]
            elif 14 <= x <= 17:
                if y == yt + 1 and x in (14, 15):
                    col = gr[3]
                elif y == yb - 1:
                    col = gr[1]
                else:
                    col = gr[2]
            else:
                col = gr[1]
            put_px(img, x, y, col)

    # Tooth-groove notches indenting the top lip of the front wall + mineral flecks
    put_px(img, 7, 19, gr[2])
    put_px(img, 10, 20, gr[1])
    put_px(img, 13, 20, gr[1])
    put_px(img, 16, 19, gr[1])
    put_px(img, 6, 21, gr[5])     # quartz fleck
    put_px(img, 8, 22, gr[2])     # dark mica fleck
    put_px(img, 12, 21, gr[4])    # feldspar fleck
    put_px(img, 15, 21, gr[1])    # dark fleck

    # ---------------------------------------------------------
    # 4. Lower Half-Disc Top Plane (y = 11..19, x = 1..21)
    #    Broad radial crimping teeth around raised rim + basin
    # ---------------------------------------------------------
    # y = 11: straight hinge edge flaring out from the pinched waist
    put_px(img, 2, 11, gr[0])
    put_px(img, 3, 11, gr[6])     # left corner tooth lug
    put_px(img, 4, 11, gr[5])
    hspan(img, 11, 5, 11, gr[5])  # lit top-back granite apron below hinge
    hspan(img, 11, 12, 17, gr[4])
    put_px(img, 18, 11, gr[4])    # right corner tooth lug
    put_px(img, 19, 11, gr[3])
    put_px(img, 20, 11, gr[0])

    # y = 12: horizontal radial grooves on left & right rims + inner basin
    put_px(img, 1, 12, gr[0])
    put_px(img, 2, 12, gr[5])
    hspan(img, 12, 3, 4, gr[2])   # left radial groove
    hspan(img, 12, 5, 7, gr[2])   # concave inner shadow
    hspan(img, 12, 8, 14, gr[3])
    hspan(img, 12, 15, 17, gr[4])
    hspan(img, 12, 18, 19, gr[1]) # right radial groove
    put_px(img, 20, 12, gr[3])
    put_px(img, 21, 12, gr[0])

    # y = 13: broad 2px left & right crimping teeth + basin
    put_px(img, 1, 13, gr[0])
    put_px(img, 2, 13, gr[7])
    put_px(img, 3, 13, gr[6])
    put_px(img, 4, 13, gr[5])
    hspan(img, 13, 5, 6, gr[2])
    hspan(img, 13, 7, 15, gr[3])
    hspan(img, 13, 16, 17, gr[4])
    put_px(img, 18, 13, gr[5])
    put_px(img, 19, 13, gr[4])
    put_px(img, 20, 13, gr[4])
    put_px(img, 21, 13, gr[0])

    # y = 14: second row of broad 2px left & right crimping teeth + basin
    put_px(img, 1, 14, gr[0])
    put_px(img, 2, 14, gr[6])
    put_px(img, 3, 14, gr[6])
    put_px(img, 4, 14, gr[5])
    put_px(img, 5, 14, gr[2])
    hspan(img, 14, 6, 16, gr[3])
    put_px(img, 17, 14, gr[5])
    put_px(img, 18, 14, gr[5])
    put_px(img, 19, 14, gr[4])
    put_px(img, 20, 14, gr[3])
    put_px(img, 21, 14, gr[0])

    # y = 15: second set of horizontal radial grooves on left & right rims
    put_px(img, 1, 15, gr[0])
    hspan(img, 15, 2, 4, gr[2])   # left radial groove
    hspan(img, 15, 5, 6, gr[2])
    hspan(img, 15, 7, 15, gr[4])
    hspan(img, 15, 16, 17, gr[5])
    hspan(img, 15, 18, 20, gr[1]) # right radial groove
    put_px(img, 21, 15, gr[0])

    # y = 16: diagonal front-side teeth + lower basin floor
    put_px(img, 2, 16, gr[0])
    put_px(img, 3, 16, gr[7])
    put_px(img, 4, 16, gr[6])
    put_px(img, 5, 16, gr[2])     # diagonal radial groove
    hspan(img, 16, 6, 7, gr[3])
    hspan(img, 16, 8, 14, gr[4])
    hspan(img, 16, 15, 16, gr[5])
    put_px(img, 17, 16, gr[1])    # diagonal radial groove
    put_px(img, 18, 16, gr[5])
    put_px(img, 19, 16, gr[4])
    put_px(img, 20, 16, gr[0])

    # y = 17: inner step & broad front-arc crimping teeth
    put_px(img, 3, 17, gr[0])
    put_px(img, 4, 17, gr[6])
    put_px(img, 5, 17, gr[7])
    put_px(img, 6, 17, gr[6])
    put_px(img, 7, 17, gr[2])     # radial groove
    put_px(img, 8, 17, gr[5])
    put_px(img, 9, 17, gr[5])
    put_px(img, 10, 17, gr[2])    # radial groove
    put_px(img, 11, 17, gr[5])
    put_px(img, 12, 17, gr[5])
    put_px(img, 13, 17, gr[2])    # radial groove
    put_px(img, 14, 17, gr[5])
    put_px(img, 15, 17, gr[4])
    put_px(img, 16, 17, gr[1])    # radial groove
    put_px(img, 17, 17, gr[5])
    put_px(img, 18, 17, gr[4])
    put_px(img, 19, 17, gr[0])

    # y = 18: broad front crimping teeth along raised rim
    put_px(img, 5, 18, gr[6])
    put_px(img, 6, 18, gr[6])
    put_px(img, 7, 18, gr[2])     # radial groove
    put_px(img, 8, 18, gr[7])
    put_px(img, 9, 18, gr[6])
    put_px(img, 10, 18, gr[2])    # radial groove
    put_px(img, 11, 18, gr[6])
    put_px(img, 12, 18, gr[5])
    put_px(img, 13, 18, gr[1])    # radial groove
    put_px(img, 14, 18, gr[5])
    put_px(img, 15, 18, gr[5])
    put_px(img, 16, 18, gr[1])    # radial groove
    put_px(img, 17, 18, gr[4])

    # y = 19: frontmost curved brink of toothed rim above front stone wall
    put_px(img, 8, 19, gr[6])
    put_px(img, 9, 19, gr[6])
    put_px(img, 10, 19, gr[2])    # radial groove
    put_px(img, 11, 19, gr[6])
    put_px(img, 12, 19, gr[5])
    put_px(img, 13, 19, gr[1])    # radial groove
    put_px(img, 14, 19, gr[5])

    # ---------------------------------------------------------
    # 5. Center Forged Iron Barrel Hinge (y = 9..11, x = 3..19)
    #    Deep 2px butterfly waist pinch at x = 1..2 & 20..21 on y = 10
    # ---------------------------------------------------------
    # Continuous axle rod at y = 10
    put_px(img, 3, 10, fe[0])
    put_px(img, 4, 10, fe[3])     # left hinge pin cap
    hspan(img, 10, 7, 9, fe[1])
    hspan(img, 10, 13, 15, fe[1])
    put_px(img, 18, 10, fe[2])    # right hinge pin cap
    put_px(img, 19, 10, fe[0])

    # Left iron barrel knuckle (x = 5..6, y = 9..11)
    put_px(img, 5, 9, fe[5])
    put_px(img, 6, 9, fe[3])
    put_px(img, 5, 10, fe[3])
    put_px(img, 6, 10, fe[2])
    put_px(img, 5, 11, fe[1])
    put_px(img, 6, 11, fe[0])

    # Center iron barrel knuckle (x = 10..12, y = 9..11)
    put_px(img, 10, 9, fe[5])
    put_px(img, 11, 9, fe[3])
    put_px(img, 12, 9, fe[2])
    put_px(img, 10, 10, fe[3])
    put_px(img, 11, 10, fe[2])
    put_px(img, 12, 10, fe[1])
    put_px(img, 10, 11, fe[1])
    put_px(img, 11, 11, fe[0])
    put_px(img, 12, 11, fe[0])

    # Right iron barrel knuckle (x = 16..17, y = 9..11)
    put_px(img, 16, 9, fe[3])
    put_px(img, 17, 9, fe[2])
    put_px(img, 16, 10, fe[2])
    put_px(img, 17, 10, fe[1])
    put_px(img, 16, 11, fe[0])
    put_px(img, 17, 11, fe[0])

    # ---------------------------------------------------------
    # 6. Pale Dough Circle resting on the lower granite half
    #    (3/4 foreshortened round dough sheet, x = 6..16, y = 12..16)
    # ---------------------------------------------------------
    hspan(img, 12, 8, 14, do[0])
    put_px(img, 7, 13, do[0])
    hspan(img, 13, 8, 10, do[6])
    hspan(img, 13, 11, 13, do[5])
    put_px(img, 14, 13, do[4])
    put_px(img, 15, 13, do[0])

    put_px(img, 6, 14, do[0])
    hspan(img, 14, 7, 9, do[6])
    hspan(img, 14, 10, 12, do[5])
    hspan(img, 14, 13, 14, do[4])
    put_px(img, 15, 14, do[3])
    put_px(img, 16, 14, do[0])

    put_px(img, 7, 15, do[0])
    hspan(img, 15, 8, 10, do[5])
    hspan(img, 15, 11, 12, do[4])
    hspan(img, 15, 13, 14, do[3])
    put_px(img, 15, 15, do[0])

    hspan(img, 16, 8, 14, do[0])

    # ---------------------------------------------------------
    # 7. One Folded Half-Moon Dumpling sitting beside the press
    #    (x = 20..30, y = 22..29: plump belly + crimped scalloped edge)
    # ---------------------------------------------------------
    # y = 22: arched folded back outline
    hspan(img, 22, 22, 27, do[0])

    # y = 23: plump stuffed belly top highlight
    put_px(img, 21, 23, do[0])
    hspan(img, 23, 22, 24, do[6])
    hspan(img, 23, 25, 26, do[5])
    put_px(img, 27, 23, do[4])
    hspan(img, 23, 28, 29, do[0])

    # y = 24: full rounded belly dome
    put_px(img, 20, 24, do[0])
    put_px(img, 21, 24, do[5])
    hspan(img, 24, 22, 24, do[6])
    hspan(img, 24, 25, 26, do[5])
    hspan(img, 24, 27, 28, do[4])
    put_px(img, 29, 24, do[3])
    put_px(img, 30, 24, do[0])

    # y = 25: lower belly curve transitioning into outer wings
    put_px(img, 20, 25, do[0])
    put_px(img, 21, 25, do[5])
    put_px(img, 22, 25, do[4])
    hspan(img, 25, 23, 24, do[5])
    put_px(img, 25, 25, do[4])
    hspan(img, 25, 26, 27, do[3])
    put_px(img, 28, 25, do[2])
    put_px(img, 29, 25, do[4])
    put_px(img, 30, 25, do[0])

    # y = 26: belly-to-flange pinch line + radial crimp pleats
    put_px(img, 20, 26, do[0])
    put_px(img, 21, 26, do[5])    # pleat 1
    put_px(img, 22, 26, do[2])    # indent 1
    put_px(img, 23, 26, do[4])    # pleat 2 top
    put_px(img, 24, 26, do[3])    # crease
    put_px(img, 25, 26, do[4])    # pleat 3 top
    put_px(img, 26, 26, do[2])    # indent 3
    put_px(img, 27, 26, do[4])    # pleat 4 top
    put_px(img, 28, 26, do[1])    # indent 4
    put_px(img, 29, 26, do[3])    # pleat 5
    put_px(img, 30, 26, do[0])

    # y = 27: pressed semicircular crimped dough skirt
    put_px(img, 21, 27, do[0])
    put_px(img, 22, 27, do[2])
    put_px(img, 23, 27, do[5])    # bright crimp ridge
    put_px(img, 24, 27, do[2])    # pinch dimple
    put_px(img, 25, 27, do[5])    # bright crimp ridge
    put_px(img, 26, 27, do[2])    # pinch dimple
    put_px(img, 27, 27, do[4])    # crimp ridge
    put_px(img, 28, 27, do[1])    # pinch dimple
    put_px(img, 29, 27, do[0])

    # y = 28..29: wavy scalloped bottom rim matching the crimp pleats
    put_px(img, 22, 28, do[0])
    put_px(img, 23, 28, do[4])
    put_px(img, 24, 28, do[0])
    put_px(img, 25, 28, do[4])
    put_px(img, 26, 28, do[0])
    put_px(img, 27, 28, do[3])
    put_px(img, 28, 28, do[0])

    put_px(img, 23, 29, do[0])
    put_px(img, 25, 29, do[0])
    put_px(img, 27, 29, do[0])

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-dwarven-granite-pie-crimper"
    img = draw_dwarven_granite_pie_crimper()
    validate_sprite(img, (32, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
    main()