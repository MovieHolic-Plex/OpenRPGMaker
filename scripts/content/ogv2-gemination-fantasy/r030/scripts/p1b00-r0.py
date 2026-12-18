import os
import sys
from PIL import Image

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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def c_rgba(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def put(px, x, y, color):
    if color is None:
        px[x, y] = (0, 0, 0, 0)
    else:
        px[x, y] = color


def span(px, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        put(px, x, y, color)


def draw_segments(px, y, segs):
    for item in segs:
        if len(item) == 2:
            x, col = item
            put(px, x, y, col)
        else:
            x0, x1, col = item
            span(px, y, x0, x1, col)


def draw_ring_flask():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    T0 = c_rgba("teal", 0)
    T1 = c_rgba("teal", 1)
    T2 = c_rgba("teal", 2)
    T3 = c_rgba("teal", 3)
    T4 = c_rgba("teal", 4)
    T5 = c_rgba("teal", 5)
    SPEC = c_rgba("coolwhite", 5)

    C0 = c_rgba("cedar", 0)
    C1 = c_rgba("cedar", 1)
    C2 = c_rgba("cedar", 2)
    C3 = c_rgba("cedar", 3)
    C4 = c_rgba("cedar", 4)
    C5 = c_rgba("cedar", 5)
    CORK_SUB = c_rgba("moss", 2)

    O0 = c_rgba("orange", 0)
    O1 = c_rgba("orange", 1)
    O2 = c_rgba("orange", 2)
    O3 = c_rgba("orange", 3)
    O4 = c_rgba("orange", 4)
    Y3 = c_rgba("yellow", 3)
    Y4 = c_rgba("yellow", 4)
    Y5 = c_rgba("yellow", 5)

    SH0 = c_rgba("ink", 0)
    SH1 = c_rgba("pavement", 0)

    # Cork stopper & flanged 3/4 glass lip/neck (y=1..7)
    draw_segments(px, 1, [(14, 17, C0)])
    draw_segments(px, 2, [(13, C0), (14, 15, C5), (16, 17, C4), (18, C0)])
    draw_segments(px, 3, [(12, T0), (13, C0), (14, C5), (15, 16, C4), (17, C3), (18, C0), (19, T0)])
    draw_segments(px, 4, [(11, T0), (12, T5), (13, C1), (14, C4), (15, C3), (16, C2), (17, C1), (18, C0), (19, T3), (20, T0)])
    draw_segments(px, 5, [(11, T0), (12, T4), (13, SPEC), (14, C3), (15, 16, C2), (17, C1), (18, T3), (19, T2), (20, T0)])
    draw_segments(px, 6, [(12, T0), (13, T4), (14, 15, T5), (16, 17, T3), (18, T2), (19, T0)])
    draw_segments(px, 7, [(12, T0), (13, T4), (14, T3), (15, 16, CORK_SUB), (17, T2), (18, T1), (19, T0)])

    # Upper teal glass arch of ring belly (y=8..13)
    draw_segments(px, 8, [(11, T0), (12, T4), (13, 15, T5), (16, 17, T4), (18, T3), (19, T2), (20, T0)])
    draw_segments(px, 9, [(9, 10, T0), (11, 13, SPEC), (14, 16, T5), (17, 18, T4), (19, T3), (20, T2), (21, 22, T0)])
    draw_segments(px, 10, [(8, T0), (9, 10, SPEC), (11, 13, T5), (14, 17, T4), (18, 19, T3), (20, 21, T2), (22, T1), (23, T0)])
    draw_segments(px, 11, [(7, T0), (8, 9, SPEC), (10, 11, T5), (12, 14, T4), (15, 18, T3), (19, 21, T2), (22, 23, T1), (24, T0)])
    draw_segments(px, 12, [(6, T0), (7, 8, SPEC), (9, 10, T5), (11, 13, T4), (14, 17, T3), (18, 21, T2), (22, 24, T1), (25, T0)])
    draw_segments(px, 13, [(6, T0), (7, SPEC), (8, 9, T5), (10, 11, T4), (12, 13, T3), (14, 17, T0), (18, 22, T2), (23, 24, T1), (25, T0)])

    # Thumb-wide central through-hole (alpha=0 at center) & amber liquid meniscus in side arms (y=14..19)
    draw_segments(px, 14, [
        (5, T0), (6, T4), (7, SPEC), (8, 9, T4), (10, 11, T3), (12, T2), (13, T0),
        (14, 17, None),
        (18, T0), (19, T3), (20, 22, T2), (23, 25, T1), (26, T0),
    ])
    draw_segments(px, 15, [
        (5, T0), (6, T4), (7, T5), (8, 9, T4), (10, T3), (11, T2), (12, T0),
        (13, 18, None),
        (19, T0), (20, T3), (21, 23, T2), (24, 25, T1), (26, T0),
    ])
    draw_segments(px, 16, [
        (5, T0), (6, T4), (7, Y4), (8, Y5), (9, Y4), (10, O4), (11, T2), (12, T0),
        (13, 18, None),
        (19, T0), (20, T2), (21, O4), (22, Y3), (23, O4), (24, O3), (25, T1), (26, T0),
    ])
    draw_segments(px, 17, [
        (5, T0), (6, T3), (7, O4), (8, Y4), (9, O4), (10, O3), (11, T2), (12, T1), (13, T0),
        (14, 17, None),
        (18, T0), (19, 20, T2), (21, O3), (22, O4), (23, O3), (24, O2), (25, T1), (26, T0),
    ])
    # 3/4 upward-facing inner glass sill of the hole (y=18..20)
    draw_segments(px, 18, [
        (5, T0), (6, T3), (7, 8, O4), (9, 10, O3), (11, O2), (12, T1),
        (13, T4), (14, 17, T0), (18, T3),
        (19, T1), (20, 21, O3), (22, 23, O2), (24, O1), (25, T1), (26, T0),
    ])
    draw_segments(px, 19, [
        (5, T0), (6, T3), (7, 8, O4), (9, 10, O3), (11, O2), (12, T1),
        (13, T4), (14, 15, T5), (16, 17, T4), (18, T3),
        (19, T1), (20, O3), (21, 22, O2), (23, 24, O1), (25, T1), (26, T0),
    ])
    draw_segments(px, 20, [
        (5, T0), (6, T3), (7, Y5), (8, 9, O4), (10, O3), (11, O2), (12, O3),
        (13, 14, T2), (15, 18, T1),
        (19, 21, O2), (22, 23, O1), (24, O0), (25, T1), (26, T0),
    ])

    # Continuous amber liquid filling the lower U-curve inside teal glass wall (y=21..26)
    draw_segments(px, 21, [
        (5, T0), (6, T3), (7, Y5), (8, Y4), (9, 12, O4), (13, 16, O3), (17, 20, O2), (21, 23, O1), (24, O0), (25, T1), (26, T0),
    ])
    draw_segments(px, 22, [
        (6, T0), (7, T3), (8, Y5), (9, Y4), (10, 12, O4), (13, 16, O3), (17, 20, O2), (21, 22, O1), (23, O0), (24, T1), (25, T0),
    ])
    draw_segments(px, 23, [
        (6, T0), (7, T3), (8, T4), (9, Y4), (10, 12, O4), (13, 16, O3), (17, 19, O2), (20, 22, O1), (23, O0), (24, T1), (25, T0),
    ])
    draw_segments(px, 24, [
        (7, T0), (8, T3), (9, O4), (10, 13, O3), (14, 17, O2), (18, 21, O1), (22, O0), (23, T1), (24, T0),
    ])
    draw_segments(px, 25, [
        (8, T0), (9, T2), (10, T3), (11, 13, O3), (14, 17, O2), (18, 20, O1), (21, 22, T1), (23, T0),
    ])
    draw_segments(px, 26, [(9, 10, T0), (11, 13, T3), (14, 17, T2), (18, 20, T1), (21, 22, T0)])

    # Flattened glass foot & contact shadow (y=27..30)
    draw_segments(px, 27, [(8, T0), (9, 10, T4), (11, T5), (12, 15, T2), (16, 19, T1), (20, T3), (21, 22, T2), (23, T0)])
    draw_segments(px, 28, [(8, T0), (9, T4), (10, SPEC), (11, T5), (12, T4), (13, 16, T3), (17, 19, T2), (20, 22, T1), (23, T0)])
    draw_segments(px, 29, [(7, 8, SH1), (9, 22, T0), (23, 24, SH0)])
    draw_segments(px, 30, [(9, 10, SH1), (11, 21, SH0), (22, 23, SH1)])

    return img


def draw_spouted_mixing_bowl():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    CR0 = c_rgba("cream", 0)
    CR1 = c_rgba("cream", 1)
    CR2 = c_rgba("cream", 2)
    CR3 = c_rgba("cream", 3)
    CR4 = c_rgba("cream", 4)
    CR5 = c_rgba("cream", 5)
    CR6 = c_rgba("cream", 6)

    # Violet paste shades
    VP0 = c_rgba("ink", 1)        # #2b203f dark violet outline
    VP1 = c_rgba("ink", 2)        # #3d2f52 deep violet shadow
    VP2 = c_rgba("rooftile", 1)   # #562945 warm plum core
    VP3 = c_rgba("concrete", 1)   # #544c68 mid violet
    VP4 = c_rgba("white", 0)      # #6e6a84 soft violet
    VP5 = c_rgba("navy", 5)       # #8690c4 bright periwinkle-violet
    VP6 = c_rgba("white", 2)      # #b4b0be lavender light
    VP7 = c_rgba("white", 3)      # #d0ccd4 pale lilac gloss

    SH0 = c_rgba("ink", 0)
    SH1 = c_rgba("pavement", 0)

    # Back rim of low cream mixing bowl (y=1..2)
    draw_segments(px, 1, [(10, 19, CR0)])
    draw_segments(px, 2, [(6, 9, CR0), (10, 15, CR5), (16, 19, CR4), (20, 22, CR0)])

    # Upper bowl interior, left triangular pouring lip, & right broad loop handle top (y=3..6)
    draw_segments(px, 3, [
        (3, 5, CR0), (6, 7, CR5),
        (8, 12, CR1), (13, 16, CR2), (17, 20, CR3),
        (21, 22, CR4), (23, CR0), (24, 27, CR0),
    ])
    draw_segments(px, 4, [
        (1, 2, CR0), (3, CR4), (4, 7, CR2),
        (8, 11, CR2), (12, 15, CR3), (16, 21, CR4),
        (22, 24, CR4), (25, 27, CR5), (28, 29, CR0),
    ])
    draw_segments(px, 5, [
        (1, CR0), (2, CR6), (3, 5, CR5), (6, 7, CR4),
        (8, 10, CR3),
        (11, VP1), (12, VP3), (13, 14, VP5), (15, VP6), (16, VP3), (17, VP2),
        (18, 21, CR4), (22, 23, CR3), (24, CR2),
        (25, 27, CR0), (28, CR4), (29, CR3), (30, CR0),
    ])
    draw_segments(px, 6, [
        (2, CR0), (3, 4, CR6), (5, 6, CR5),
        (7, 9, CR6), (10, 11, CR5),
        (12, VP0), (13, VP7), (14, VP5), (15, VP3), (16, VP0),
        (17, 19, CR5), (20, 22, CR4), (23, CR3),
        (24, CR0), (25, 27, None), (28, CR0), (29, CR3), (30, CR0),
    ])

    # Front belly, triangular spout chin, broad loop handle hole, & violet paste streak (y=7..12)
    draw_segments(px, 7, [
        (3, 4, CR0), (5, CR4), (6, 9, CR5), (10, 11, CR4),
        (12, VP0), (13, VP6), (14, VP5), (15, VP2), (16, VP0),
        (17, 19, CR4), (20, 21, CR3), (22, 23, CR2),
        (24, CR0), (25, 27, None), (28, CR0), (29, CR2), (30, CR0),
    ])
    draw_segments(px, 8, [
        (5, CR0), (6, 8, CR5), (9, 11, CR4),
        (12, VP0), (13, VP5), (14, VP3), (15, VP1), (16, VP0),
        (17, 18, CR3), (19, 21, CR2), (22, CR1), (23, CR0),
        (24, 26, None), (27, CR0), (28, CR2), (29, CR1), (30, CR0),
    ])
    draw_segments(px, 9, [
        (6, CR0), (7, 8, CR5), (9, 11, CR4),
        (12, VP0), (13, VP5), (14, VP3), (15, VP0),
        (16, 18, CR3), (19, 20, CR2), (21, CR1), (22, CR0),
        (23, 26, CR0), (27, CR2), (28, CR1), (29, CR0),
    ])
    draw_segments(px, 10, [
        (6, CR0), (7, 11, CR4),
        (12, VP0), (13, VP7), (14, VP5), (15, VP2), (16, VP0),
        (17, 18, CR2), (19, 21, CR1),
        (22, 24, CR2), (25, 26, CR1), (27, 28, CR0),
    ])
    draw_segments(px, 11, [
        (7, CR0), (8, 11, CR3),
        (12, VP0), (13, VP4), (14, VP1), (15, VP0),
        (16, 18, CR2), (19, 20, CR1), (21, CR0),
        (22, 26, CR0),
    ])
    draw_segments(px, 12, [
        (8, CR0), (9, 12, CR2), (13, 14, VP0), (15, 17, CR2), (18, 19, CR1), (20, CR0),
    ])

    # Low ceramic ring foot & soft contact shadow (y=13..15)
    draw_segments(px, 13, [(9, CR0), (10, 12, CR3), (13, 15, CR2), (16, 18, CR1), (19, CR0)])
    draw_segments(px, 14, [(8, 9, SH1), (10, 18, CR0), (19, 20, SH0), (21, SH1)])
    draw_segments(px, 15, [(9, 10, SH1), (11, 18, SH0), (19, 20, SH1)])

    return img


def draw_closed_salve_tin(px, x0, y0):
    B0 = c_rgba("blue", 0)
    B1 = c_rgba("blue", 1)
    B2 = c_rgba("blue", 2)
    B3 = c_rgba("blue", 3)
    B4 = c_rgba("blue", 4)
    B5 = c_rgba("blue", 5)
    FROST = c_rgba("coolwhite", 4)

    S0 = c_rgba("steel", 0)
    S1 = c_rgba("steel", 1)
    S2 = c_rgba("steel", 2)
    S3 = c_rgba("steel", 3)
    S4 = c_rgba("steel", 4)
    S5 = c_rgba("steel", 5)
    S6 = c_rgba("steel", 6)
    GLINT = c_rgba("coolwhite", 5)

    # 15px wide (x0..x0+14) x 8px tall (y0..y0+7) squat closed frosted-blue tin with silver rim
    draw_segments(px, y0 + 0, [(x0 + 4, x0 + 10, B0)])
    draw_segments(px, y0 + 1, [
        (x0 + 2, x0 + 3, S1), (x0 + 4, FROST), (x0 + 5, x0 + 6, B5),
        (x0 + 7, x0 + 8, B4), (x0 + 9, x0 + 10, B3), (x0 + 11, x0 + 12, S1),
    ])
    draw_segments(px, y0 + 2, [
        (x0 + 0, S0), (x0 + 1, S5), (x0 + 2, S6),
        (x0 + 3, x0 + 5, B5), (x0 + 6, x0 + 8, B4), (x0 + 9, x0 + 11, B3),
        (x0 + 12, S3), (x0 + 13, S2), (x0 + 14, S0),
    ])
    draw_segments(px, y0 + 3, [
        (x0 + 0, S0), (x0 + 1, S5), (x0 + 2, GLINT), (x0 + 3, x0 + 4, S6),
        (x0 + 5, x0 + 6, S5), (x0 + 7, x0 + 9, S4), (x0 + 10, x0 + 11, S3),
        (x0 + 12, x0 + 13, S2), (x0 + 14, S0),
    ])
    draw_segments(px, y0 + 4, [
        (x0 + 0, B0), (x0 + 1, B4), (x0 + 2, S5), (x0 + 3, S6),
        (x0 + 4, x0 + 6, S5), (x0 + 7, x0 + 9, S4), (x0 + 10, S3),
        (x0 + 11, S2), (x0 + 12, S1), (x0 + 13, B1), (x0 + 14, B0),
    ])
    draw_segments(px, y0 + 5, [
        (x0 + 0, B0), (x0 + 1, B4), (x0 + 2, FROST), (x0 + 3, B5),
        (x0 + 4, B4), (x0 + 5, B5), (x0 + 6, B4), (x0 + 7, x0 + 9, B3),
        (x0 + 10, x0 + 11, B2), (x0 + 12, x0 + 13, B1), (x0 + 14, B0),
    ])
    draw_segments(px, y0 + 6, [
        (x0 + 1, B0), (x0 + 2, B4), (x0 + 3, B5), (x0 + 4, B4),
        (x0 + 5, x0 + 7, B3), (x0 + 8, x0 + 10, B2), (x0 + 11, x0 + 12, B1), (x0 + 13, B0),
    ])
    draw_segments(px, y0 + 7, [(x0 + 2, x0 + 12, B0)])


def draw_frosted_salve_rounds():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    B0 = c_rgba("blue", 0)
    B1 = c_rgba("blue", 1)
    B2 = c_rgba("blue", 2)
    B3 = c_rgba("blue", 3)
    B4 = c_rgba("blue", 4)
    B5 = c_rgba("blue", 5)
    FROST = c_rgba("coolwhite", 4)

    S0 = c_rgba("steel", 0)
    S1 = c_rgba("steel", 1)
    S2 = c_rgba("steel", 2)
    S3 = c_rgba("steel", 3)
    S4 = c_rgba("steel", 4)
    S5 = c_rgba("steel", 5)
    S6 = c_rgba("steel", 6)
    GLINT = c_rgba("coolwhite", 5)

    # Mint-green balm swirl shades
    M1 = c_rgba("teal", 1)
    M2 = c_rgba("teal", 2)
    M3 = c_rgba("teal", 3)
    M4 = c_rgba("teal", 4)
    M5 = c_rgba("teal", 5)
    M6 = c_rgba("green", 5)
    M_PEAK = c_rgba("coolwhite", 5)

    SH0 = c_rgba("ink", 0)
    SH1 = c_rgba("pavement", 0)

    # Contact shadow under both bottom tins (y=14..15)
    draw_segments(px, 14, [(2, 3, SH1), (15, 16, SH0), (28, 30, SH1)])
    draw_segments(px, 15, [(4, 5, SH1), (6, 14, SH0), (15, 16, SH1), (17, 26, SH0), (27, 28, SH1)])

    # Bottom-right and bottom-left closed tins with silver rims (y=7..14)
    draw_closed_salve_tin(px, 15, 7)
    # Subtle overlap shadow on right tin where left tin meets it
    put(px, 17, 10, S3)
    put(px, 17, 11, S2)
    put(px, 17, 12, B2)
    put(px, 17, 13, B1)
    draw_closed_salve_tin(px, 2, 7)

    # Cast shadow from upper tin onto inner shoulders of the two lower tins
    put(px, 10, 9, B3)
    put(px, 21, 9, B2)

    # Upper open salve tin centered in a low pyramid (x=9..22, y=0..9)
    # Open silver-threaded rim & single continuous swirl of mint-green balm (y=0..6)
    draw_segments(px, 0, [(12, S1), (13, 15, S5), (16, 18, S4), (19, S1)])
    draw_segments(px, 1, [
        (10, S0), (11, S5),
        (12, M3), (13, 17, M5), (18, M4), (19, M2),
        (20, S3), (21, S0),
    ])
    draw_segments(px, 2, [
        (9, S0), (10, S6),
        (11, M4), (12, M5), (13, 14, M2), (15, 16, M1), (17, 18, M2), (19, M4), (20, M3),
        (21, S3), (22, S0),
    ])
    draw_segments(px, 3, [
        (9, S0), (10, GLINT),
        (11, M4), (12, M5), (13, M1), (14, M_PEAK), (15, M6), (16, 17, M5), (18, M2), (19, M4), (20, M3),
        (21, S2), (22, S0),
    ])
    draw_segments(px, 4, [
        (9, B0), (10, S5), (11, S6),
        (12, M4), (13, M5), (14, 16, M2), (17, M5), (18, M2), (19, M3),
        (20, S4), (21, S2), (22, B0),
    ])
    draw_segments(px, 5, [
        (9, B0), (10, B4), (11, B5), (12, S6), (13, S5),
        (14, 16, M5), (17, M4),
        (18, S4), (19, S3), (20, B2), (21, B1), (22, B0),
    ])
    draw_segments(px, 6, [
        (9, B0), (10, B4), (11, FROST), (12, B5),
        (13, 14, S6), (15, S5), (16, 17, S4), (18, S3),
        (19, B3), (20, B2), (21, B1), (22, B0),
    ])

    # Squat frosted-blue body of upper tin resting above the two silver rims below (y=7..9)
    draw_segments(px, 7, [
        (9, B0), (10, B4), (11, B5), (12, FROST), (13, 15, B4), (16, 18, B3), (19, 20, B2), (21, B1), (22, B0),
    ])
    draw_segments(px, 8, [
        (10, B0), (11, 12, B4), (13, B3), (14, B4), (15, B3), (16, 18, B2), (19, 20, B1), (21, B0),
    ])
    draw_segments(px, 9, [(11, 20, B0)])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: non-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ring-flask", (32, 32), draw_ring_flask()),
        ("fa-spouted-mixing-bowl", (32, 16), draw_spouted_mixing_bowl()),
        ("fa-frosted-salve-rounds", (32, 16), draw_frosted_salve_rounds()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()