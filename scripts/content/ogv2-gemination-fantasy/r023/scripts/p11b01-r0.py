import math
import os
import random
import sys
from pathlib import Path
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE.items()}
VALID_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def draw_mold_half(img, bx, is_left):
    w = C["wood"]
    st = C["steel"]
    cr = C["cream"]
    so = C["soil"]
    yl = C["yellow"]
    asph = C["asphalt"]

    # Soft opaque ground contact shadow under this mold half (shifted down-right)
    rect(img, bx + 1, 28, bx + 13, 29, asph[0])
    hline(img, bx + 2, bx + 13, 30, asph[1])
    vline(img, bx + 14, 27, 29, asph[1])

    # Top plane (y=5..15, 11px tall) and front vertical flask wall (y=16..28, 13px tall)
    # Outer wooden box perimeter outline
    rect(img, bx, 5, bx + 13, 25, w[0])

    # Top plane wooden frame rim (1px thick back/front foreshortened rails, 1px inner rails)
    hline(img, bx + 1, bx + 7, 6, w[6])
    hline(img, bx + 8, bx + 12, 6, w[5])
    vline(img, bx + 1, 7, 11, w[6])
    vline(img, bx + 1, 12, 14, w[5])
    vline(img, bx + 12, 7, 10, w[5])
    vline(img, bx + 12, 11, 14, w[4])
    hline(img, bx + 1, bx + 7, 15, w[6])
    hline(img, bx + 8, bx + 12, 15, w[5])

    # Top-plane iron corner brackets
    for cx, cy, col in [
        (bx, 5, st[0]), (bx + 1, 5, st[0]), (bx, 6, st[0]), (bx + 1, 6, st[5]),
        (bx + 12, 5, st[0]), (bx + 13, 5, st[0]), (bx + 13, 6, st[0]), (bx + 12, 6, st[4]),
        (bx, 14, st[0]), (bx, 15, st[0]), (bx + 1, 15, st[5]),
        (bx + 13, 14, st[0]), (bx + 13, 15, st[0]), (bx + 12, 15, st[4]),
    ]:
        px(img, cx, cy, col)

    # Packed foundry sand bed (x = bx+2 .. bx+11, y = 7..14 -> 10x8 px)
    rect(img, bx + 2, 7, bx + 11, 14, cr[4])
    # Top/left subtle rim shadow from 1px wooden lip onto the sand bed
    hline(img, bx + 2, bx + 11, 7, cr[3])
    vline(img, bx + 2, 7, 13, cr[3])
    # Subtle tamped sand grain speckles
    px(img, bx + 3, 9, cr[3])
    px(img, bx + 10, 8, cr[5])
    px(img, bx + 10, 14, cr[3])
    px(img, bx + 3, 14, cr[3])

    # Hollow bell-shaped cavity sunk into the packed sand:
    # Concave shading: top-left inner overhang casts deep shadow (so[0..1]),
    # curving up across the deep bell floor (so[2..3]) to a lit right inner slope (cr[2..3]).
    sx = bx + 2
    # y=7: top bell canon / core-print neck (dx=4..5)
    px(img, sx + 4, 7, so[0])
    px(img, sx + 5, 7, so[2])

    # y=8: rounded bell crown (dx=3..6)
    px(img, sx + 3, 8, so[0])
    px(img, sx + 4, 8, so[1])
    px(img, sx + 5, 8, so[3])
    px(img, sx + 6, 8, cr[2])

    # y=9: upper bell body (dx=2..7)
    px(img, sx + 2, 9, so[0])
    px(img, sx + 3, 9, so[1])
    px(img, sx + 4, 9, so[2])
    px(img, sx + 5, 9, so[3])
    px(img, sx + 6, 9, cr[2])
    px(img, sx + 7, 9, cr[3])

    # y=10: mid bell waist with molded decorative inscription ring (dx=2..7)
    px(img, sx + 2, 10, so[1])
    px(img, sx + 3, 10, so[2])
    px(img, sx + 4, 10, so[3])
    px(img, sx + 5, 10, so[4])
    px(img, sx + 6, 10, cr[3])
    px(img, sx + 7, 10, cr[2])

    # y=11: flaring lower bell curve (dx=1..8)
    px(img, sx + 1, 11, so[0])
    px(img, sx + 2, 11, so[1])
    px(img, sx + 3, 11, so[2])
    px(img, sx + 4, 11, so[2])
    px(img, sx + 5, 11, so[3])
    px(img, sx + 6, 11, so[4])
    px(img, sx + 7, 11, cr[2])
    px(img, sx + 8, 11, cr[3])

    # y=12: wide flared bell mouth / sound-bow lip (dx=1..8)
    px(img, sx + 1, 12, so[1])
    px(img, sx + 2, 12, so[2])
    px(img, sx + 3, 12, so[3])
    px(img, sx + 4, 12, so[3])
    px(img, sx + 5, 12, so[4])
    px(img, sx + 6, 12, cr[2])
    px(img, sx + 7, 12, cr[3])
    px(img, sx + 8, 12, cr[3])

    # y=13: sunlit sand step below bell mouth + bottom clapper/core-print boss (dx=4..5)
    hline(img, sx + 1, sx + 3, 13, cr[5])
    px(img, sx + 4, 13, so[1])
    px(img, sx + 5, 13, cr[1])
    hline(img, sx + 6, sx + 8, 13, cr[5])

    # y=14: catchlight directly below bottom core-print recess
    px(img, sx + 4, 14, cr[5])
    px(img, sx + 5, 14, cr[5])

    # Alignment dowels on left half / matching dowel sockets on right half
    if is_left:
        px(img, bx + 12, 8, yl[3])
        px(img, bx + 13, 8, yl[2])
        px(img, bx + 14, 8, yl[4])
        px(img, bx + 14, 9, yl[0])

        px(img, bx + 12, 13, yl[3])
        px(img, bx + 13, 13, yl[2])
        px(img, bx + 14, 13, yl[4])
        px(img, bx + 14, 14, yl[0])
    else:
        px(img, bx + 1, 8, w[0])
        px(img, bx + 1, 7, yl[2])
        px(img, bx + 1, 13, w[0])
        px(img, bx + 1, 12, yl[2])

    # Front vertical face of wooden mold box (y=16..25)
    hline(img, bx + 1, bx + 12, 16, w[2])

    # Upper plank (y=17..20) shaded left-to-right
    rect(img, bx + 1, 17, bx + 4, 20, w[4])
    rect(img, bx + 5, 17, bx + 8, 20, w[3])
    rect(img, bx + 9, 17, bx + 12, 20, w[2])
    hline(img, bx + 2, bx + 7, 17, w[5])

    # Horizontal plank joint at y=21
    hline(img, bx + 1, bx + 12, 21, w[1])

    # Lower plank (y=22..24)
    rect(img, bx + 1, 22, bx + 4, 24, w[4])
    rect(img, bx + 5, 22, bx + 8, 24, w[3])
    rect(img, bx + 9, 22, bx + 12, 24, w[2])
    hline(img, bx + 3, bx + 10, 24, w[2])

    # Front iron corner straps & rivets
    for y in range(16, 19):
        px(img, bx, y, st[0])
        px(img, bx + 13, y, st[0])
    rect(img, bx + 1, 16, bx + 2, 18, st[3])
    px(img, bx + 1, 16, st[4])
    px(img, bx + 1, 17, st[6])
    rect(img, bx + 11, 16, bx + 12, 18, st[2])
    px(img, bx + 12, 17, st[5])

    for y in range(23, 26):
        px(img, bx, y, st[0])
        px(img, bx + 13, y, st[0])
    rect(img, bx + 1, 23, bx + 2, 24, st[3])
    px(img, bx + 1, 24, st[5])
    rect(img, bx + 11, 23, bx + 12, 24, st[2])
    px(img, bx + 12, 24, st[4])

    # Center brass foundry plate on front face
    rect(img, bx + 5, 19, bx + 8, 21, yl[0])
    px(img, bx + 6, 19, yl[4])
    px(img, bx + 7, 19, yl[3])
    px(img, bx + 6, 20, yl[3])
    px(img, bx + 7, 20, yl[2])

    # Protruding forged iron carrying handles on outer sides
    if is_left:
        vline(img, 0, 19, 23, st[0])
        px(img, 0, 20, st[4])
        px(img, 0, 21, st[3])
        px(img, 0, 22, st[2])
    else:
        vline(img, 31, 19, 23, st[0])
        px(img, 31, 20, st[3])
        px(img, 31, 21, st[2])
        px(img, 31, 22, st[1])

    # Bottom timber skid battens (y=26..28)
    # Left skid foot
    rect(img, bx + 1, 26, bx + 4, 28, w[0])
    px(img, bx + 2, 26, w[4])
    px(img, bx + 3, 26, w[3])
    px(img, bx + 2, 27, w[3])
    px(img, bx + 3, 27, w[2])

    # Right skid foot
    rect(img, bx + 9, 26, bx + 12, 28, w[0])
    px(img, bx + 10, 26, w[3])
    px(img, bx + 11, 26, w[2])
    px(img, bx + 10, 27, w[2])
    px(img, bx + 11, 27, w[1])


def draw_dwarven_core_box():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    # Left half (x=1..14) and Right half (x=17..30) lying open side by side
    draw_mold_half(img, 1, is_left=True)
    draw_mold_half(img, 17, is_left=False)
    return img


def draw_dwarven_ratchet_brace():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    w = C["wood"]
    cd = C["cedar"]
    dw = C["darkwood"]
    fw = C["floorwood"]
    st = C["steel"]
    yl = C["yellow"]
    asph = C["asphalt"]

    # 1. Ground contact shadow under half-assembled barrel base (shifted down-right)
    rect(img, 6, 28, 19, 29, asph[0])
    hline(img, 5, 20, 27, asph[0])
    hline(img, 8, 18, 30, asph[1])
    px(img, 20, 28, asph[1])
    px(img, 21, 27, asph[1])

    # 2. Open top rim & hollow interior of half-assembled barrel (y=2..11, x=3..20)
    # Back-left stave (x=7..9) protrudes 1px higher (unseated/half-assembled detail)
    hline(img, 7, 9, 2, w[0])
    hline(img, 10, 16, 3, w[0])
    px(img, 6, 3, w[0])
    px(img, 7, 3, cd[6])
    px(img, 8, 3, cd[5])
    px(img, 9, 3, cd[5])

    # y=4: back stave tops & radial joints
    px(img, 5, 4, w[0])
    px(img, 6, 4, cd[5])
    px(img, 7, 4, cd[5])
    px(img, 8, 4, cd[4])
    px(img, 9, 4, w[1])
    px(img, 10, 4, cd[5])
    px(img, 11, 4, cd[4])
    px(img, 12, 4, cd[4])
    px(img, 13, 4, w[1])
    px(img, 14, 4, cd[4])
    px(img, 15, 4, cd[3])
    px(img, 16, 4, cd[3])
    px(img, 17, 4, w[0])
    px(img, 18, 4, w[0])

    # y=5: rim sides + inner croze groove
    px(img, 4, 5, w[0])
    px(img, 5, 5, cd[5])
    px(img, 6, 5, cd[4])
    hline(img, 7, 11, 5, dw[1])
    hline(img, 12, 16, 5, w[2])
    px(img, 9, 5, dw[0])
    px(img, 13, 5, dw[0])
    px(img, 17, 5, cd[3])
    px(img, 18, 5, cd[3])
    px(img, 19, 5, w[0])

    # y=6..9: hollow curved interior showing vertical inner back staves
    for y in range(6, 10):
        px(img, 3, y, w[0])
        px(img, 4, y, cd[5] if y < 9 else cd[6])
        px(img, 5, y, dw[0])
        px(img, 6, y, dw[0])
        px(img, 7, y, dw[1])
        px(img, 8, y, dw[1])
        px(img, 9, y, dw[0])
        px(img, 10, y, dw[2])
        px(img, 11, y, dw[3])
        px(img, 12, y, w[2])
        px(img, 13, y, dw[1])
        px(img, 14, y, w[3])
        px(img, 15, y, w[4])
        px(img, 16, y, w[3])
        px(img, 17, y, dw[1])
        px(img, 18, y, w[2])
        px(img, 19, y, cd[3])
        px(img, 20, y, w[0])

    # Narrow front-left/right inner curve at y=9
    px(img, 5, 9, cd[5])
    px(img, 18, 9, cd[3])

    # y=10..11: front half of open top stave rim, with 1px open assembly cleft at x=14
    px(img, 4, 10, cd[5])
    px(img, 5, 10, cd[5])
    px(img, 6, 10, cd[6])
    px(img, 7, 10, w[1])
    hline(img, 8, 10, 10, cd[6])
    px(img, 11, 10, w[1])
    px(img, 12, 10, cd[5])
    px(img, 13, 10, cd[5])
    px(img, 14, 10, dw[0])  # Open stave gap being pulled tight
    px(img, 15, 10, cd[4])
    px(img, 16, 10, cd[4])
    px(img, 17, 10, w[1])
    px(img, 18, 10, cd[3])
    px(img, 19, 10, cd[2])

    px(img, 5, 11, w[2])
    px(img, 6, 11, w[2])
    px(img, 7, 11, w[1])
    hline(img, 8, 10, 11, cd[5])
    px(img, 11, 11, w[1])
    px(img, 12, 11, cd[5])
    px(img, 13, 11, cd[4])
    px(img, 14, 11, dw[0])  # Open stave gap continues
    px(img, 15, 11, cd[4])
    px(img, 16, 11, cd[3])
    px(img, 17, 11, w[1])
    px(img, 18, 11, w[2])

    # 3. Curved front vertical wooden barrel staves (y=9..28)
    # Barrel horizontal span by y (bulging bilge waist at y=13..21)
    span_by_y = {
        9: (3, 20),
        10: (3, 20),
        11: (3, 20),
        12: (3, 20),
        13: (2, 21),
        14: (2, 21),
        15: (2, 21),
        16: (2, 21),
        17: (2, 21),
        18: (2, 21),
        19: (2, 21),
        20: (2, 21),
        21: (2, 21),
        22: (3, 20),
        23: (3, 20),
        24: (3, 20),
        25: (4, 19),
        26: (4, 19),
        27: (6, 17),
        28: (8, 15),
    }

    front_start_y = {
        2: 13, 3: 9, 4: 11, 5: 12, 6: 12,
        7: 12, 8: 12, 9: 12, 10: 12, 11: 12, 12: 12, 13: 12, 14: 12, 15: 12, 16: 12,
        17: 12, 18: 12, 19: 11, 20: 9, 21: 13,
    }

    for y, (xl, xr) in span_by_y.items():
        for x in range(xl, xr + 1):
            if y < front_start_y[x]:
                continue
            # Left and right outer contour outlines
            if x == xl or x == xr:
                px(img, x, y, w[0])
                continue

            # Curved stave seams following the 3D bilge
            s1 = 4 if 13 <= y <= 22 else 5
            s2 = 7 if 12 <= y <= 24 else 8
            s3 = 11
            s4 = 14  # Unclosed stave cleft being cinched by ratchet band
            s5 = 17 if 12 <= y <= 24 else 16

            if x == s4:
                px(img, x, y, dw[0])
            elif x == s2 and y >= 25:
                # Secondary splayed gap at unhooped bottom
                px(img, x, y, dw[0])
            elif x in (s1, s2, s3, s5):
                px(img, x, y, w[1] if x <= 11 else dw[1])
            else:
                # Cylindrical lighting across individual staves (top-left light)
                if x < s1:
                    col = cd[3] if y < 22 else w[4]
                elif x < s2:
                    col = cd[5] if (x == s1 + 1 and y < 21) else (cd[4] if y < 24 else cd[3])
                elif x < s3:
                    col = cd[4] if (x == s2 + 1 and y < 23) else (cd[3] if y < 25 else w[4])
                elif x < s4:
                    col = cd[3] if (x == s3 + 1 and y < 22) else (w[4] if y < 25 else w[3])
                elif x < s5:
                    # Catchlight along left lip of stave right after the open cleft at x=14
                    col = w[4] if (x == s4 + 1 and y < 23) else (w[3] if y < 25 else w[2])
                else:
                    col = w[2] if x < xr - 1 else w[1]
                px(img, x, y, col)

    # Bottom wood outline along stepped half-assembled stave ends
    for x in range(2, 22):
        # Find lowest opaque pixel in this column of the barrel
        max_y = -1
        for y in range(13, 29):
            if img.getpixel((x, y))[3] == 255:
                max_y = y
        if max_y >= 20:
            if x == 14:
                # Keep cleft open at bottom notch
                img.putpixel((14, 28), (0, 0, 0, 0))
                px(img, 14, 27, dw[0])
            else:
                px(img, x, max_y, w[0])

    # Step stave x=15..16 1px higher at bottom (y=28 cleared, y=27 outlined) for half-assembled feel
    img.putpixel((15, 28), asph[0])
    px(img, 15, 27, w[0])

    # 4. Thick iron tightening band around the waist of the barrel (y=14..19)
    band_top_by_x = {
        2: 14, 3: 14,
        4: 15, 5: 15, 6: 15,
        7: 16, 8: 16, 9: 16, 10: 16, 11: 16, 12: 16, 13: 16, 14: 16, 15: 16,
        16: 15, 17: 15, 18: 15, 19: 15,
    }
    for x, yt in band_top_by_x.items():
        px(img, x, yt, st[0])
        px(img, x, yt + 3, st[0])
        # Drop shadow cast by thick iron band onto wooden staves below
        if 3 <= x <= 19:
            cur = img.getpixel((x, yt + 4))
            if cur[3] == 255 and cur != dw[0]:
                px(img, x, yt + 4, dw[1] if x >= 12 else w[2])

        if x <= 3:
            c_hi, c_lo = st[3], st[2]
        elif x <= 5:
            c_hi, c_lo = st[5], st[4]
        elif x <= 8:
            c_hi, c_lo = st[6], st[5]
        elif x <= 12:
            c_hi, c_lo = st[5], st[4]
        elif x <= 16:
            c_hi, c_lo = st[4], st[3]
        else:
            c_hi, c_lo = st[3], st[2]
        px(img, x, yt + 1, c_hi)
        px(img, x, yt + 2, c_lo)

    # Iron strap rivets
    px(img, 5, 16, st[6])
    px(img, 5, 17, st[2])
    px(img, 10, 17, st[6])
    px(img, 10, 18, st[2])
    px(img, 16, 16, st[5])
    px(img, 16, 17, st[1])

    # 5. Ratchet housing, toothed gear, diagonal ratchet lever, and L-crank on right side (x=19..30)
    # Square bronze ratchet clamp housing (x=19..23, y=14..20)
    rect(img, 19, 14, 23, 20, yl[0])
    px(img, 20, 15, yl[4])
    px(img, 21, 15, yl[4])
    px(img, 22, 15, yl[3])
    px(img, 20, 16, yl[3])
    px(img, 21, 16, yl[2])
    px(img, 20, 17, yl[5])  # Bronze bolt highlight
    px(img, 21, 17, yl[2])
    px(img, 20, 18, yl[2])
    px(img, 21, 18, yl[1])
    px(img, 20, 19, yl[1])
    px(img, 21, 19, yl[1])

    # Toothed steel ratchet gear wheel (x=22..25, y=14..19)
    rect(img, 22, 15, 25, 18, st[3])
    px(img, 22, 15, st[5])
    px(img, 23, 15, st[5])
    px(img, 23, 16, st[4])
    px(img, 24, 16, st[4])
    px(img, 22, 18, st[2])
    px(img, 23, 18, st[2])
    # Distinct gear teeth & notches
    px(img, 22, 14, st[5])
    px(img, 23, 14, st[0])
    px(img, 24, 14, st[4])
    px(img, 25, 14, st[0])
    px(img, 25, 15, st[4])
    px(img, 26, 15, st[0])
    px(img, 22, 19, st[0])
    px(img, 23, 19, st[3])
    px(img, 23, 20, st[0])
    px(img, 24, 19, st[0])
    # Brass gear center axle
    px(img, 23, 17, yl[4])

    # Angled ratchet pawl & lever bar rising diagonally up-right (x=22..30, y=6..13)
    lever_pixels = [
        (22, 13, st[0]), (23, 13, st[5]), (24, 13, st[3]), (25, 13, st[0]),
        (23, 12, st[0]), (24, 12, st[5]), (25, 12, st[3]), (26, 12, st[0]),
        (24, 11, st[0]), (25, 11, st[5]), (26, 11, st[3]), (27, 11, st[0]),
        (25, 10, st[0]), (26, 10, st[5]), (27, 10, st[3]), (28, 10, yl[0]),
    ]
    for lx, ly, lcol in lever_pixels:
        px(img, lx, ly, lcol)

    # Brass ferrule & turned wooden lever handle (x=26..30, y=6..9)
    px(img, 26, 9, yl[0])
    px(img, 27, 9, yl[4])
    px(img, 28, 9, yl[2])
    px(img, 29, 9, fw[0])

    px(img, 28, 6, fw[0])
    px(img, 29, 6, fw[0])
    px(img, 27, 7, fw[0])
    px(img, 28, 7, fw[5])
    px(img, 29, 7, fw[4])
    px(img, 30, 7, fw[0])
    px(img, 26, 8, fw[0])
    px(img, 27, 8, fw[4])
    px(img, 28, 8, fw[3])
    px(img, 29, 8, fw[2])
    px(img, 30, 8, fw[0])

    # L-shaped winding crank & wooden grip extending right and downward (x=24..30, y=16..24)
    # Horizontal axle boss from gear center (24..27, y=16..18)
    hline(img, 24, 26, 16, st[0])
    px(img, 24, 17, st[5])
    px(img, 25, 17, st[5])
    px(img, 26, 17, st[4])
    px(img, 27, 17, st[0])
    px(img, 24, 18, st[0])
    px(img, 25, 18, st[0])
    px(img, 26, 18, st[3])
    px(img, 27, 18, st[0])

    # Vertical steel crank throw arm (x=25..27, y=19..23)
    for cy in range(19, 23):
        px(img, 25, cy, st[0])
        px(img, 26, cy, st[4] if cy <= 20 else st[3])
        px(img, 27, cy, st[0])
    px(img, 25, 23, st[0])
    px(img, 26, 23, st[0])

    # Horizontal turned hardwood crank handle (x=27..30, y=21..24)
    hline(img, 27, 29, 21, fw[0])
    px(img, 27, 22, fw[5])
    px(img, 28, 22, fw[4])
    px(img, 29, 22, yl[4])
    px(img, 30, 22, yl[0])
    px(img, 27, 23, fw[3])
    px(img, 28, 23, fw[2])
    px(img, 29, 23, yl[2])
    px(img, 30, 23, yl[0])
    hline(img, 27, 29, 24, fw[0])

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected 32x32, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-core-box": draw_dwarven_core_box(),
        "fa-dwarven-ratchet-brace": draw_dwarven_ratchet_brace(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()