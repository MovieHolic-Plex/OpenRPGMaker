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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def C(ramp, idx):
    return PAL[ramp][idx]


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put_px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put_px(img, x, y, color)


def stamp_grid(img, ox, oy, rows, cmap):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch in cmap and cmap[ch] is not None:
                put_px(img, ox + dx, oy + dy, cmap[ch])


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_strawberry_cushion():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Opaque floor contact shadow beneath the cushion
    hline(img, 5, 25, 15, C("ink", 1))
    hline(img, 7, 23, 15, C("ink", 0))
    hline(img, 3, 28, 14, C("ink", 1))
    hline(img, 5, 26, 14, C("ink", 0))
    hline(img, 27, 29, 12, C("ink", 1))
    hline(img, 26, 28, 13, C("ink", 0))

    # Plump strawberry cushion silhouette bounds (x -> (y_top, y_bot))
    bounds = {
        4: (4, 11),
        5: (3, 12),
        6: (2, 13),
        7: (2, 13),
        8: (1, 14),
        9: (1, 14),
        10: (1, 14),
        11: (1, 14),
        12: (1, 14),
        13: (1, 14),
        14: (1, 14),
        15: (1, 14),
        16: (1, 14),
        17: (2, 14),
        18: (2, 14),
        19: (2, 13),
        20: (2, 13),
        21: (2, 13),
        22: (3, 13),
        23: (3, 12),
        24: (4, 12),
        25: (4, 11),
        26: (5, 11),
        27: (5, 10),
        28: (6, 10),
        29: (7, 9),
    }

    # Fill berry volume with 3/4 top plane (top ~38% height) and rounded front face
    for x, (yt, yb) in bounds.items():
        if x in (4, 29):
            vline(img, x, yt, yb, C("red", 0))
            continue

        put_px(img, x, yt, C("red", 0))
        put_px(img, x, yb, C("red", 0))

        # 3/4 crown horizon separating visible top plane from front belly
        if x <= 16:
            crown_y = 5
        elif x <= 22:
            crown_y = 6
        else:
            crown_y = 7

        for y in range(yt + 1, yb):
            if y <= crown_y:
                # Visible top plane (top-left lit)
                if y <= crown_y - 1 and 9 <= x <= 18:
                    col = C("red", 5)
                elif x <= 22:
                    col = C("red", 4)
                else:
                    col = C("red", 3)
            elif y == crown_y + 1:
                # Plush upper-front turn catching light
                col = C("red", 4) if x <= 16 else C("red", 3)
            else:
                # Front face showing depth, cushion belly, and lower-right turn
                dist_bot = yb - y
                if dist_bot == 1 or (x >= 25 and y >= 8):
                    col = C("red", 1)
                elif dist_bot <= 3 or x >= 23:
                    col = C("red", 2)
                else:
                    col = C("red", 3)
            put_px(img, x, y, col)

    # Subtle fabric cushion seam & top-left highlight refinement
    hline(img, 11, 16, 2, C("red", 5))
    hline(img, 10, 19, 3, C("red", 5))
    for sx in range(10, 22, 2):
        put_px(img, sx, 12, C("red", 1))

    # Drop shadow cast by thick green felt calyx lobes onto the red cushion
    for sx, sy in [
        (11, 2), (12, 3), (11, 4), (10, 4),
        (12, 5), (13, 6), (12, 7), (10, 8),
        (11, 9), (12, 10), (11, 11), (9, 12),
    ]:
        if 4 <= sx <= 29 and bounds[sx][0] < sy < bounds[sx][1]:
            put_px(img, sx, sy, C("red", 2) if sy <= 5 else C("red", 1))

    # Broad green felt calyx wrapping the blunt left end + stubby stem
    draw.polygon([(6, 2), (10, 2), (11, 3), (9, 4), (4, 4)], fill=C("foliage", 5))
    draw.polygon([(4, 5), (11, 5), (12, 6), (11, 7), (4, 8)], fill=C("foliage", 4))
    draw.polygon([(4, 9), (10, 9), (11, 10), (9, 11), (5, 12)], fill=C("foliage", 3))

    calyx_map = {
        "0": C("foliage", 0),
        "1": C("foliage", 1),
        "2": C("foliage", 2),
        "3": C("foliage", 3),
        "4": C("foliage", 4),
        "5": C("foliage", 5),
        "6": C("foliage", 6),
    }
    calyx_rows = [
        "......0000...",  # y=1
        "....0056650..",  # y=2  top lobe on 3/4 top plane
        "...05665552..",  # y=3
        "..05655420...",  # y=4  notch
        ".0045565542..",  # y=5  broad central felt lobe
        "054146665541.",  # y=6  stem + central lobe tip at x=12
        "02213455432..",  # y=7
        ".002344320...",  # y=8  notch
        "..03444432...",  # y=9  lower front felt lobe
        "..023444321..",  # y=10 lower lobe tip at x=11
        "...0233321...",  # y=11
        "....01221....",  # y=12
        ".....000.....",  # y=13
    ]
    stamp_grid(img, 1, 1, calyx_rows, calyx_map)

    # Oversized cream seed stitches: 2 foreshortened on top plane, 5 bold tufted on red front
    # Top plane stitches
    put_px(img, 13, 3, C("red", 3))
    put_px(img, 14, 3, C("cream", 6))
    put_px(img, 15, 3, C("cream", 5))

    put_px(img, 19, 4, C("red", 3))
    put_px(img, 20, 4, C("cream", 6))
    put_px(img, 21, 4, C("cream", 4))

    # Front face oversized embroidered stitches with tufted plush dimples
    front_stitches = [
        (15, 7, True),
        (21, 7, True),
        (13, 10, True),
        (19, 10, True),
        (25, 8, False),
    ]
    for sx, sy, full_size in front_stitches:
        put_px(img, sx - 1, sy, C("red", 1))
        put_px(img, sx, sy, C("cream", 6))
        put_px(img, sx + 1, sy, C("cream", 5))
        if full_size:
            put_px(img, sx + 2, sy, C("cream", 3))
            put_px(img, sx + 1, sy + 1, C("cream", 4))
            put_px(img, sx, sy + 1, C("red", 1))
        else:
            put_px(img, sx, sy + 1, C("red", 1))

    return img


def draw_curled_fern():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Ground contact shadow beneath shared moss tuft
    hline(img, 7, 24, 31, C("ink", 0))
    hline(img, 4, 27, 30, C("ink", 1))
    hline(img, 6, 25, 30, C("ink", 0))

    # Shared moss tuft mound in 3/4 view (top plane y=22..25, front face y=26..29)
    draw.polygon(
        [(7, 23), (12, 22), (19, 22), (24, 23), (27, 25), (27, 29), (24, 30), (7, 30), (4, 29), (4, 25)],
        fill=C("moss", 2),
    )

    moss_back_map = {
        "0": C("moss", 0),
        "1": C("moss", 1),
        "2": C("moss", 2),
        "3": C("moss", 3),
        "4": C("moss", 4),
        "5": C("moss", 5),
    }
    moss_rows = [
        "......0000.00000..000.......",  # y=22
        "....0045540455440044300.....",  # y=23 bumpy sunlit 3/4 top surface
        "..00455443234433223443200...",  # y=24
        ".0455432112211221122343320..",  # y=25 root sockets darkened on top plane
        "034433234432343233322332210.",  # y=26 upper front face moss clumps
        "023432123321233223211232110.",  # y=27 mid front face
        "012211012211122112101121100.",  # y=28 shaded lower front tufts
        ".00100.001100110010.00100...",  # y=29 scalloped moss outline
    ]
    stamp_grid(img, 2, 22, moss_rows, moss_back_map)

    fern_map = {
        "P": C("ink", 0),       # darkest purple-black outline on underside
        "p": C("pink", 0),      # deep plum underside shadow
        "u": C("rooftile", 1),  # rich berry-purple underside midtone
        "v": C("pink", 1),      # purple underside rim highlight
        "G": C("foliage", 0),   # dark green outline
        "d": C("foliage", 3),   # shaded green crease
        "g": C("foliage", 4),   # mid leaf green
        "l": C("foliage", 5),   # bright lime green
        "L": C("foliage", 6),   # vivid lime highlight
        "H": C("moss", 5),      # sunlit top-left lime crest highlight
    }

    # Three thick stalks rising from one moss tuft at staggered 3/4 positions
    # 1. Center tallest stalk (y=13..24)
    center_stalk = [
        "puLlgP",  # y=13
        "puLlgP",  # y=14
        "vuLlgP",  # y=15
        ".pLlgP",  # y=16
        ".pLlgv",  # y=17 tiny scale nub on right
        ".pLlgu",  # y=18
        ".puLlg",  # y=19
        "..pLlg",  # y=20
        "..pLlg",  # y=21
        "..pLlg",  # y=22
        "..pLlg",  # y=23
        "..pdlg",  # y=24 rooted in moss center
    ]
    for dy, row in enumerate(center_stalk):
        y = 13 + dy
        stamp_grid(img, 11, y, [row], fern_map)
        if y >= 19:
            put_px(img, 17, y, C("ink", 0))

    # 2. Right medium stalk (y=16..24, leaning right out of moss)
    right_stalk = [
        "..pLlguP",  # y=16
        "..dLluP.",  # y=17
        ".pdLluP.",  # y=18 tiny scale nub
        ".dLluP..",  # y=19
        ".dLluP..",  # y=20
        "dLluP...",  # y=21
        "dLluP...",  # y=22
        "dLluP...",  # y=23
        "dlluP...",  # y=24 rooted in right moss socket
    ]
    stamp_grid(img, 18, 16, right_stalk, fern_map)

    # 3. Left shortest stalk (y=21..25, emerging slightly forward on moss tuft)
    left_stalk = [
        "puLlP.",  # y=21
        "puLlgP",  # y=22
        ".puLlP",  # y=23
        ".puLlP",  # y=24
        ".pudlP",  # y=25 rooted in front-left moss socket
    ]
    stamp_grid(img, 7, 21, left_stalk, fern_map)

    # Fiddlehead 1: Tallest spiral head (center, x=8..19, y=1..12)
    tall_head = [
        "...puuuup...",  # y=1
        "..pvHHLLlup.",  # y=2  3/4 sunlit lime top plane
        ".pvHLLllLlup",  # y=3
        "pvHLlppppLlu",  # y=4  deep purple spiral groove wraps inside
        "puLlpvLLpLlP",  # y=5  inner lime spiral tip
        "puLlpHLlpglP",  # y=6
        "puLlpulgpglP",  # y=7
        ".pLldpllgguP",  # y=8  continuous lime coil turns upward
        ".puLlPugguvP",  # y=9  deep purple underside wraps chin
        "..puLlPpuuP.",  # y=10
        "...puLlgPP..",  # y=11
        "....puLlgP..",  # y=12
    ]
    stamp_grid(img, 8, 1, tall_head, fern_map)

    # Fiddlehead 2: Medium spiral head (right, x=21..30, y=6..15)
    mid_head = [
        "..puuuup..",  # y=6
        ".pvHLLllu.",  # y=7  3/4 sunlit lime top crest
        "pvHLlppLlu",  # y=8
        "puLlpHLplP",  # y=9  coiled inner bud
        "puLlpLlpgP",  # y=10
        "puLlpulggP",  # y=11
        ".pLlgPuguP",  # y=12 purple underside along lower outer curve
        ".puLlPpuP.",  # y=13
        ".puLlgP...",  # y=14
        "puLlgP....",  # y=15
    ]
    stamp_grid(img, 21, 6, mid_head, fern_map)

    # Fiddlehead 3: Shortest spiral head (left, x=1..10, y=11..20)
    short_head = [
        "..pvuuup..",  # y=11
        ".pHHLLllu.",  # y=12 top-left lit 3/4 lime crest
        "pHLlppLlgu",  # y=13
        "pLlpHLpLgP",  # y=14 inner spiral bud
        "pLgpLlplgP",  # y=15
        "pullguplgP",  # y=16
        ".puguPdLgP",  # y=17 deep purple underside chin
        "..puPPLlgP",  # y=18
        ".....pLlgu",  # y=19
        "......pLlg",  # y=20
    ]
    stamp_grid(img, 1, 11, short_head, fern_map)
    put_px(img, 11, 20, C("ink", 0))

    # Overlap small foreground moss blades across stalk bases so they sit inside the tuft
    fg_moss = [
        (7, 25, 4), (8, 26, 4), (9, 25, 5), (10, 26, 3), (11, 25, 3),
        (13, 24, 4), (14, 25, 5), (15, 24, 4), (16, 25, 3),
        (18, 24, 4), (19, 25, 3), (20, 24, 4), (21, 25, 2),
    ]
    for mx, my, shade in fg_moss:
        put_px(img, mx, my, C("moss", shade))

    return img


def draw_leaf_book():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Contact shadow & lush forest moss bed beneath the oversized open book
    hline(img, 4, 27, 15, C("ink", 0))
    put_px(img, 3, 15, C("moss", 0))
    put_px(img, 28, 15, C("moss", 0))
    hline(img, 2, 29, 14, C("moss", 0))
    hline(img, 5, 13, 14, C("ink", 0))
    hline(img, 18, 26, 14, C("ink", 0))

    # Moss tufts peeking out around book corners and outer leaf tips
    draw.polygon([(0, 10), (2, 7), (4, 8), (4, 13), (1, 13)], fill=C("moss", 2))
    draw.polygon([(31, 10), (29, 8), (27, 8), (27, 13), (30, 13)], fill=C("moss", 1))
    moss_accents = [
        # Left moss clump (top-left lit)
        (1, 7, 0), (2, 6, 0), (3, 3, 0), (4, 2, 0), (4, 3, 4), (3, 4, 5),
        (0, 9, 0), (0, 10, 0), (0, 11, 0), (0, 12, 0), (1, 13, 0),
        (1, 9, 5), (2, 8, 5), (1, 10, 4), (2, 9, 4), (1, 11, 3), (2, 12, 2), (1, 12, 1),
        # Right moss clump (shaded right)
        (27, 2, 0), (28, 3, 0), (27, 3, 3), (28, 4, 2),
        (29, 7, 0), (30, 8, 0), (31, 9, 0), (31, 10, 0), (31, 11, 0), (31, 12, 0), (30, 13, 0),
        (29, 8, 3), (30, 9, 3), (29, 9, 2), (30, 10, 2), (29, 11, 1), (30, 11, 1), (30, 12, 0),
        # Small moss blades hugging bottom front edge
        (4, 14, 2), (5, 13, 3), (12, 14, 1), (19, 14, 1), (26, 13, 2), (27, 14, 1),
    ]
    for mx, my, shade in moss_accents:
        put_px(img, mx, my, C("moss", shade))

    # Book geometry: each wing arches upward in 3/4 perspective with pointed leaf-page tips
    # Left wing x=2..14, Twig spine x=15..16, Right wing x=17..29
    def wing_profile(dx):
        # dx is distance from outer tip (0..12, where 0 is pointed leaf tip, 12 is next to spine)
        if dx == 0:
            return (5, 6, 9)    # (gold_top, gold_bot, green_stack_bot)
        if dx == 1:
            return (4, 7, 11)
        if dx in (2, 3):
            return (3, 8, 13)
        if dx in (4, 5, 7, 8, 9):
            return (2, 7, 12)   # arched leaf crest (6px top plane, 5px front green page stack)
        if dx == 6:
            return (3, 7, 12)   # subtle leaf-margin serration notch on back edge
        if dx in (10, 11):
            return (3, 8, 13)   # curves down toward central spine
        return (4, 8, 13)       # dx == 12, spine valley

    # Draw left wing (x=2..14) and right wing (x=17..29)
    for side in ("left", "right"):
        for dx in range(13):
            x = (2 + dx) if side == "left" else (29 - dx)
            g_top, g_bot, s_bot = wing_profile(dx)

            # 1. Thick green page layers along the near edge (g_bot + 1 .. s_bot)
            for y in range(g_bot + 1, s_bot + 1):
                layer_idx = y - (g_bot + 1)
                if y == s_bot or dx == 0:
                    col = C("green", 0)  # dark green bottom cover / outer leaf stack outline
                elif dx == 1 and y >= s_bot - 1:
                    col = C("green", 1)
                else:
                    # Distinct alternating bright leaf edges and dark inter-page creases
                    if layer_idx == 0:
                        col = C("green", 5) if (side == "left" and dx % 4 != 2) else C("green", 4)
                        if side == "right":
                            col = C("green", 4) if dx % 4 != 2 else C("green", 3)
                    elif layer_idx == 1:
                        col = C("green", 2) if side == "left" else C("green", 1)
                    elif layer_idx == 2:
                        col = C("foliage", 5) if side == "left" else C("green", 3)
                    elif layer_idx == 3:
                        col = C("green", 1)
                    else:
                        col = C("foliage", 4) if side == "left" else C("foliage", 2)
                put_px(img, x, y, col)

            # 2. Golden leaf top page (g_top .. g_bot)
            for y in range(g_top, g_bot + 1):
                if y == g_top or dx == 0:
                    # Dark golden-brown outline of golden leaf material
                    col = C("yellow", 0)
                elif y == g_bot:
                    # Crisp golden rim above the green page layers
                    col = C("yellow", 1) if (side == "right" or dx >= 10) else C("yellow", 2)
                else:
                    # Top-left lit golden leaf gradient with spine gully shading
                    if side == "left":
                        if dx >= 11:
                            col = C("orange", 2) if dx == 12 else C("yellow", 2)
                        elif dx >= 9:
                            col = C("yellow", 3)
                        elif y <= g_top + 2 and 3 <= dx <= 8:
                            col = C("yellow", 5)
                        else:
                            col = C("yellow", 4)
                    else:
                        if dx >= 11:
                            col = C("yellow", 1) if dx == 12 else C("orange", 2)
                        elif dx == 10:
                            col = C("yellow", 2)
                        elif 4 <= dx <= 8 and y <= g_top + 2:
                            col = C("yellow", 4)
                        elif dx <= 2:
                            col = C("yellow", 2)
                        else:
                            col = C("yellow", 3)
                put_px(img, x, y, col)

    # Delicate leaf midribs and branching veins across both golden leaf pages
    left_veins = [
        (4, 5, 2), (5, 5, 3), (6, 5, 3), (7, 5, 3), (8, 5, 3),
        (9, 5, 2), (10, 5, 2), (11, 6, 2), (12, 6, 2), (13, 6, 1),
        (7, 4, 3), (10, 4, 2), (6, 6, 3), (9, 6, 2),
    ]
    for vx, vy, shade in left_veins:
        put_px(img, vx, vy, C("yellow", shade))

    right_veins = [
        (18, 6, 1), (19, 6, 1), (20, 6, 2), (21, 5, 2), (22, 5, 2),
        (23, 5, 2), (24, 5, 2), (25, 5, 2), (26, 5, 1), (27, 5, 1),
        (21, 4, 2), (24, 4, 2), (22, 6, 2), (25, 6, 1),
    ]
    for vx, vy, shade in right_veins:
        put_px(img, vx, vy, C("yellow", shade))

    # Gnarled wooden twig spine joining the two golden leaf pages down the center (x=14..17)
    # Crooked top twig stem tip protruding at y=0..3
    put_px(img, 14, 0, C("wood", 0))
    put_px(img, 15, 0, C("wood", 0))
    put_px(img, 13, 1, C("wood", 0))
    put_px(img, 14, 1, C("wood", 6))
    put_px(img, 15, 1, C("wood", 3))
    put_px(img, 16, 1, C("wood", 0))
    put_px(img, 14, 2, C("wood", 0))
    put_px(img, 15, 2, C("wood", 6))
    put_px(img, 16, 2, C("wood", 2))
    put_px(img, 17, 2, C("wood", 0))

    # Main twig spine along center valley (y=3..9)
    for y in range(3, 10):
        put_px(img, 15, y, C("wood", 5) if y < 8 else C("wood", 4))
        put_px(img, 16, y, C("wood", 2) if y < 8 else C("wood", 1))
    put_px(img, 15, 3, C("wood", 6))
    put_px(img, 15, 4, C("wood", 6))

    # Two rustic bark bindings tying the golden leaf pages to the twig spine
    for by in (5, 8):
        put_px(img, 14, by, C("wood", 4))
        put_px(img, 15, by, C("wood", 6))
        put_px(img, 16, by, C("wood", 3))
        put_px(img, 17, by, C("wood", 1))

    # Protruding front cut end of twig nestled between the thick green page stacks (y=10..14)
    twig_end = [
        (14, 10, ("wood", 0)), (15, 10, ("wood", 4)), (16, 10, ("wood", 2)), (17, 10, ("wood", 0)),
        (14, 11, ("wood", 0)), (15, 11, ("cedar", 5)), (16, 11, ("wood", 4)), (17, 11, ("wood", 0)),
        (14, 12, ("wood", 0)), (15, 12, ("wood", 5)), (16, 12, ("wood", 2)), (17, 12, ("wood", 0)),
        (14, 13, ("wood", 0)), (15, 13, ("wood", 1)), (16, 13, ("wood", 0)),
        (15, 14, ("wood", 0)), (16, 14, ("wood", 0)),
    ]
    for tx, ty, (ramp, idx) in twig_end:
        put_px(img, tx, ty, C(ramp, idx))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-strawberry-cushion", (32, 16), draw_strawberry_cushion),
        ("fa-fairy-curled-fern", (32, 32), draw_curled_fern),
        ("fa-fairy-leaf-book", (32, 16), draw_leaf_book),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()