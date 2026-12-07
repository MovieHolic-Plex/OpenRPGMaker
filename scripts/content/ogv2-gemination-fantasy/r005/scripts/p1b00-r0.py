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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def ramp_rgba(name):
    return [hex_to_rgba(c) for c in PALETTE[name]]


def build_allowed_rgb():
    allowed = set()
    for shades in PALETTE.values():
        for c in shades:
            r, g, b, _ = hex_to_rgba(c)
            allowed.add((r, g, b))
    return allowed


def put_row(img, y, start_x, colors):
    for i, col in enumerate(colors):
        if col is not None:
            img.putpixel((start_x + i, y), col)


def hspan(draw, x0, x1, y, color):
    draw.line([(x0, y), (x1, y)], fill=color)


def validate_sprite(img, expected_size, allowed_rgb):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_foxglove_filter():
    """16x32: Wide violet ceramic funnel mouth-up in squat cream jug neck, one amber drip."""
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = ramp_rgba("ink")
    rooftile = ramp_rgba("rooftile")
    navy = ramp_rgba("navy")
    white = ramp_rgba("white")
    cream = ramp_rgba("cream")
    orange = ramp_rgba("orange")
    asphalt = ramp_rgba("asphalt")

    # Violet ceramic shades (outlined with ink[0])
    V0 = ink[0]       # #1a1226 dark violet outline
    V1 = ink[1]       # #2b203f deep purple shadow
    V2 = rooftile[1]  # #562945 rich foxglove plum-violet
    V3 = ink[2]       # #3d2f52 royal purple mid-dark
    V4 = navy[4]      # #5a68a8 vibrant periwinkle-violet
    V5 = navy[5]      # #8690c4 lavender light
    V6 = white[3]     # #d0ccd4 pale lilac ceramic specular

    # Squat cream jug shades (outlined with cream[0])
    C0, C1, C2, C3, C4, C5, C6 = cream

    # Amber tincture drip shades (outlined/tipped with orange[0])
    A0, A1, A2, A3, A4, A5 = orange

    # Ground contact shadow (opaque dark ramp shades)
    S0, S1 = asphalt[0], asphalt[1]
    put_row(img, 29, 2, [S1, S0, None, None, None, None, None, S0, S0, S1])
    put_row(img, 30, 3, [S1, S0, S0, S0, S0, S0, S0, S1])

    # Squat cream jug neck, broad 3/4 shoulder plane, bulbous belly, and ear handle
    put_row(img, 12, 2, [C0, C4, None, None, None, None, None, C2, C0])
    put_row(img, 13, 2, [C0, C5, None, None, None, None, None, C2, C0])
    put_row(img, 14, 2, [C0, C5, C6, C5, C4, C3, C2, C1, C0, C0, C0, C0])
    put_row(img, 15, 3, [C0, C5, C4, C3, C3, C2, C1, C0, C4, C4, C3, C0])
    put_row(img, 16, 2, [C0, C5, C6, C6, C5, C4, C3, C2, C1, C0, C0, C4, C2, C0])
    put_row(img, 17, 1, [C0, C5, C6, C6, C5, C5, C4, C3, C2, C1, C0, None, C0, C3, C0])
    put_row(img, 18, 1, [C0, C5, C6, C5, C5, C4, C4, C3, C2, C1, C0, None, C0, C3, C0])
    put_row(img, 19, 1, [C0, C5, C5, C5, C4, C4, C3, C3, C2, C1, C0, None, C0, C2, C0])
    put_row(img, 20, 0, [C0, C4, C5, C5, C4, C4, C3, C3, C2, C2, C1, C1, C0, C2, C1, C0])
    put_row(img, 21, 0, [C0, C4, C5, C4, C4, C4, C3, C3, C2, C2, C1, C1, C1, C0, C0])
    put_row(img, 22, 0, [C0, C4, C4, C4, C4, C3, C3, C3, C2, C2, C1, C1, C0])
    put_row(img, 23, 0, [C0, C3, C4, C4, C3, C3, C3, C2, C2, C2, C1, C1, C0])
    put_row(img, 24, 0, [C0, C3, C3, C3, C3, C3, C2, C2, C2, C1, C1, C1, C0])
    put_row(img, 25, 0, [C0, C2, C3, C3, C3, C2, C2, C2, C1, C1, C1, C1, C0])
    put_row(img, 26, 1, [C0, C2, C3, C2, C2, C2, C1, C1, C1, C1, C0])
    put_row(img, 27, 1, [C0, C1, C2, C2, C2, C1, C1, C1, C1, C0, C0])
    put_row(img, 28, 2, [C0, C0, C1, C1, C1, C1, C1, C0, C0])
    hspan(draw, 4, 8, 29, C0)

    # Wide violet ceramic funnel: open 3/4 elliptical bowl (y=1..6) tapering into jug neck (y=7..13)
    hspan(draw, 3, 9, 1, V0)
    put_row(img, 2, 1, [V0, V0, V5, V5, V4, V4, V4, V3, V3, V0, V0])
    put_row(img, 3, 0, [V0, V6, V1, V1, V1, V2, V3, V3, V4, V4, V4, V3, V0])
    put_row(img, 4, 0, [V0, V5, V1, V1, V2, V3, V1, V3, V4, V5, V4, V2, V0])
    put_row(img, 5, 0, [V0, V5, V4, V1, V2, V0, A2, A3, V4, V4, V3, V2, V0])
    put_row(img, 6, 0, [V0, V4, V6, V6, V5, V5, V4, V4, V3, V3, V2, V1, V0])
    put_row(img, 7, 1, [V0, V5, V6, V5, V4, V4, V3, V2, V2, V1, V0])
    put_row(img, 8, 1, [V0, V4, V5, V5, V4, V3, V3, V2, V1, V1, V0])
    put_row(img, 9, 2, [V0, V5, V5, V4, V4, V3, V2, V1, V0])
    put_row(img, 10, 3, [V0, V5, V4, V4, V3, V1, V0])
    put_row(img, 11, 4, [V0, V5, V4, V2, V0])
    put_row(img, 12, 4, [V0, V4, V3, V1, V0])
    put_row(img, 13, 4, [V0, V4, V2, V1, V0])

    # Single amber drip spilling over front-left neck lip and beading down the jug's belly
    img.putpixel((5, 14), A3)
    put_row(img, 15, 5, [A4, A1])
    img.putpixel((5, 16), A3)
    img.putpixel((5, 17), A3)
    img.putpixel((5, 18), A2)
    put_row(img, 19, 5, [A2, C3])
    put_row(img, 20, 5, [A3, A1])
    put_row(img, 21, 4, [A3, A4, A1])
    put_row(img, 22, 4, [A5, A3, A1])
    put_row(img, 23, 4, [A2, A3, A0])
    put_row(img, 24, 5, [A0, C2])

    return img


def draw_alum_cake_mold():
    """32x16: Low charcoal slab on block feet, two chalk-white alum cakes, empty square mold with bite notch."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kuro = ramp_rgba("kuro")
    white = ramp_rgba("white")
    asphalt = ramp_rgba("asphalt")

    # Charcoal slab & mold shades (outlined with kuro[0])
    K0, K1, K2, K3, K4, K5 = kuro[0], kuro[1], kuro[2], kuro[3], kuro[4], kuro[5]

    # Chalk-white alum cake shades (outlined with white[0])
    W0, W1, W2, W3, W4, W5, W6 = white

    # Ground contact shadow under block feet
    S0, S1 = asphalt[0], asphalt[1]

    # Low charcoal slab top plane (y=2..8) and front vertical thickness (y=9..11)
    hspan(draw, 2, 29, 2, K0)
    draw.rectangle([1, 3, 30, 11], fill=K4, outline=K0)

    # Top plane shading (top-left light: brighter left/front bevel, slightly deeper right)
    draw.rectangle([2, 3, 15, 7], fill=K4)
    draw.rectangle([16, 3, 29, 7], fill=K3)
    hspan(draw, 2, 19, 3, K5)
    img.putpixel((2, 4), K5)
    img.putpixel((2, 5), K5)

    # Front lip ridge (y=8) and slab front vertical face (y=9..10)
    hspan(draw, 2, 14, 8, K5)
    hspan(draw, 15, 29, 8, K4)
    hspan(draw, 2, 17, 9, K3)
    hspan(draw, 18, 29, 9, K2)
    hspan(draw, 2, 14, 10, K2)
    hspan(draw, 15, 29, 10, K1)
    hspan(draw, 1, 30, 11, K0)

    # Sturdy 3D block feet on left (x=2..7) and right (x=24..29) with open clearance between
    put_row(img, 12, 2, [K0, K3, K3, K2, K1, K0])
    put_row(img, 13, 2, [K0, K3, K2, K2, K1, K0])
    put_row(img, 14, 2, [K0, K0, K0, K0, K0, K0, S1])
    put_row(img, 15, 3, [S0, S0, S0, S0, S0, S1])

    put_row(img, 12, 24, [K0, K3, K2, K2, K1, K0])
    put_row(img, 13, 24, [K0, K2, K2, K1, K1, K0])
    put_row(img, 14, 24, [K0, K0, K0, K0, K0, K0, S1])
    put_row(img, 15, 25, [S0, S0, S0, S0, S0, S1])

    # Empty square mold recessed on right side of slab (x=20..27, y=3..7)
    hspan(draw, 20, 27, 3, K0)
    put_row(img, 4, 20, [K0, K1, K1, K1, K1, K1, K1, K3])
    put_row(img, 5, 20, [K0, K0, K1, K1, K1, K2, K2, K4])
    put_row(img, 6, 20, [K0, K1, K1, K2, K2, K2, K2, K5])
    put_row(img, 7, 20, [K0, K1, K2, K1, K1, K2, K2, K4])

    # Bite-shaped pouring notch carved into the front lip of the empty square mold (x=22..25, y=8..10)
    put_row(img, 8, 21, [K4, K0, K1, K1, K4, K4])
    put_row(img, 9, 21, [K2, K1, K0, K0, K5, K2])
    put_row(img, 10, 22, [K2, K5, K5, K3])

    # Helper to draw a chalk-white square alum cake sitting proudly on the slab
    def draw_cake(x0, grain_variant):
        # Cast shadow on charcoal slab to the right and front-right of cake
        for sy in range(3, 8):
            img.putpixel((x0 + 7, sy), K1)
        hspan(draw, x0 + 1, x0 + 6, 8, K3)

        # Outlined cake block (7px wide x 7px tall: 3px 3/4 top face + 2px front face)
        hspan(draw, x0, x0 + 6, 1, W0)
        if grain_variant == 0:
            put_row(img, 2, x0, [W0, W6, W6, W5, W5, W5, W0])
            put_row(img, 3, x0, [W0, W6, W5, W4, W5, W4, W0])
            put_row(img, 4, x0, [W0, W5, W6, W5, W5, W4, W0])
        else:
            put_row(img, 2, x0, [W0, W6, W5, W5, W4, W5, W0])
            put_row(img, 3, x0, [W0, W6, W6, W5, W5, W4, W0])
            put_row(img, 4, x0, [W0, W5, W5, W6, W4, W4, W0])
        put_row(img, 5, x0, [W0, W3, W3, W2, W2, W1, W0])
        put_row(img, 6, x0, [W0, W2, W2, W1, W1, W1, W0])
        hspan(draw, x0, x0 + 6, 7, W0)

    draw_cake(3, 0)
    draw_cake(11, 1)

    return img


def draw_blue_vitriol_carboy():
    """16x32: Fat cobalt carboy in straw jacket, blunt cork, bare glass shoulders, broad wicker belly band."""
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cedar = ramp_rgba("cedar")
    blue = ramp_rgba("blue")
    straw = ramp_rgba("straw")
    wood = ramp_rgba("wood")
    asphalt = ramp_rgba("asphalt")

    # Blunt cork shades (outlined with cedar[0])
    CK0, CK1, CK2, CK3, CK4, CK5, CK6 = cedar

    # Cobalt glass shades (outlined with blue[0])
    B0, B1, B2, B3, B4, B5 = blue

    # Straw jacket shades (outlined with straw[0])
    ST0, ST1, ST2, ST3, ST4, ST5 = straw

    # Broad chestnut wicker band shades (outlined with wood[0])
    WK0, WK1, WK2, WK3, WK4, WK5, WK6 = wood

    # Ground contact shadow
    S0, S1 = asphalt[0], asphalt[1]
    put_row(img, 28, 13, [S1])
    put_row(img, 29, 3, [S1, ST0, ST0, ST0, ST0, ST0, ST0, ST0, ST0, S0, S1])
    put_row(img, 30, 4, [S1, S0, S0, S0, S0, S0, S0, S0, S1])

    # Blunt cork stopper at top (y=1..5, flat 3/4 elliptical top + stubby cylindrical front)
    hspan(draw, 6, 9, 1, CK0)
    put_row(img, 2, 5, [CK0, CK6, CK5, CK5, CK4, CK0])
    put_row(img, 3, 5, [CK0, CK5, CK4, CK3, CK2, CK0])
    put_row(img, 4, 5, [CK0, CK4, CK2, CK3, CK1, CK0])

    # Carboy glass mouth flange & short neck (y=5..7)
    put_row(img, 5, 4, [B0, B4, CK0, CK3, CK2, CK0, B2, B0])
    put_row(img, 6, 4, [B0, B4, B5, B4, B3, B2, B1, B0])
    put_row(img, 7, 5, [B0, B4, B3, B2, B1, B0])

    # Bare cobalt glass shoulders (y=8..14, rounded 3/4 dome with glossy window reflection)
    put_row(img, 8, 3, [B0, B4, B5, B4, B3, B3, B2, B2, B1, B0])
    put_row(img, 9, 2, [B0, B4, B5, B5, B4, B3, B3, B2, B1, B2, B1, B0])
    put_row(img, 10, 2, [B0, B4, B5, B5, B4, B3, B2, B2, B1, B2, B1, B0])
    put_row(img, 11, 2, [B0, B3, B4, B5, B3, B3, B2, B1, B1, B2, B1, B0])
    put_row(img, 12, 2, [B0, B3, B4, B3, B3, B2, B2, B1, B1, B2, B1, B0])

    # 3/4 elliptical collar where fat straw jacket (x=1..14) wraps around bare glass shoulders
    put_row(img, 13, 1, [ST0, ST5, B3, B4, B3, B2, B2, B2, B1, B1, B1, B1, ST2, ST0])
    put_row(img, 14, 1, [ST0, ST4, ST5, ST5, B3, B2, B2, B1, B1, B1, ST3, ST2, ST1, ST0])
    put_row(img, 15, 1, [ST0, ST4, ST3, ST5, ST5, ST5, ST4, ST4, ST3, ST2, ST1, ST2, ST1, ST0])

    # Upper straw jacket vertical bundled stalks (y=16..17)
    put_row(img, 16, 1, [ST0, ST4, ST2, ST5, ST3, ST4, ST2, ST3, ST2, ST3, ST1, ST2, ST1, ST0])
    put_row(img, 17, 1, [ST0, ST4, ST3, ST4, ST2, ST4, ST3, ST3, ST1, ST2, ST1, ST2, ST1, ST0])

    # Broad woven wicker band curving in 3/4 perspective across the fat belly (y=18..24)
    put_row(img, 18, 1, [WK0, WK5, WK6, WK5, ST3, ST2, ST3, ST2, ST2, ST1, WK3, WK2, WK1, WK0])
    put_row(img, 19, 1, [WK0, WK4, WK3, WK5, WK6, WK6, WK5, WK5, WK4, WK3, WK2, WK3, WK1, WK0])
    put_row(img, 20, 1, [WK0, WK5, WK6, WK3, WK5, WK3, WK5, WK2, WK4, WK2, WK3, WK1, WK2, WK0])
    put_row(img, 21, 1, [WK0, WK3, WK4, WK6, WK3, WK5, WK2, WK4, WK2, WK3, WK1, WK2, WK1, WK0])
    put_row(img, 22, 1, [WK0, WK5, WK5, WK3, WK5, WK2, WK4, WK2, WK3, WK1, WK3, WK1, WK1, WK0])
    put_row(img, 23, 1, [WK0, WK3, WK4, WK3, WK2, WK4, WK2, WK3, WK1, WK2, WK2, WK1, WK1, WK0])
    put_row(img, 24, 1, [ST0, ST3, ST4, ST2, WK3, WK4, WK3, WK3, WK2, WK1, ST1, ST2, ST1, ST0])

    # Lower straw jacket tapering to braided basket foot-ring (y=25..28)
    put_row(img, 25, 1, [ST0, ST4, ST2, ST4, ST2, ST3, ST1, ST2, ST1, ST2, ST1, ST2, ST1, ST0])
    put_row(img, 26, 1, [ST0, ST3, ST2, ST4, ST3, ST4, ST2, ST3, ST2, ST2, ST1, ST1, ST1, ST0])
    put_row(img, 27, 2, [ST0, ST3, ST2, ST3, ST2, ST3, ST2, ST1, ST2, ST1, ST1, ST0])
    put_row(img, 28, 3, [ST0, ST2, ST3, ST2, ST2, ST1, ST1, ST1, ST0, ST0])

    return img


def main():
    random.seed(1632)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = build_allowed_rgb()
    # Ensure pure black is never permitted
    if (0, 0, 0) in allowed_rgb:
        raise RuntimeError("Pure black #000000 must not be in palette")

    # Small math sanity check for perspective ratio tracking
    _ = math.pi * 0.25

    sprites = [
        ("fa-foxglove-filter", (16, 32), draw_foxglove_filter()),
        ("fa-alum-cake-mold", (32, 16), draw_alum_cake_mold()),
        ("fa-blue-vitriol-carboy", (16, 32), draw_blue_vitriol_carboy()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, allowed_rgb)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()