import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


ALLOWED_RGB = set()
for _ramp in PALETTE.values():
    for _hex in _ramp:
        _rgba = hex_to_rgba(_hex)
        ALLOWED_RGB.add(_rgba[:3])


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx], 255)


def set_pixels(img, coords, color):
    px = img.load()
    w, h = img.size
    for x, y in coords:
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = color


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                )


def draw_ritual_whisk():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow beneath folded silk and spilled whisk tips
    draw.line([(3, 13), (7, 13)], fill=c("ink", 0))
    set_pixels(img, [(2, 13), (8, 14), (14, 14), (13, 15)], c("pavement", 0))
    draw.line([(9, 15), (12, 15)], fill=c("ink", 0))
    set_pixels(img, [(10, 15), (11, 15)], c("kuro", 0))

    # 2. Folded indigo silk base (3/4 top-down: top plane y=3..8, front folded edge y=9..12)
    draw.rectangle([2, 3, 13, 12], fill=c("navy", 0))
    draw.rectangle([1, 4, 14, 11], fill=c("navy", 0))

    # Silk top plane (lit from top-left)
    draw.rectangle([2, 4, 13, 8], fill=c("navy", 3))
    draw.rectangle([2, 4, 9, 5], fill=c("navy", 4))
    draw.line([(2, 6), (5, 6)], fill=c("navy", 4))
    # Subtle silk pleat and right-side falloff on top plane
    draw.line([(2, 7), (6, 7)], fill=c("navy", 2))
    draw.line([(10, 5), (13, 5)], fill=c("navy", 2))
    draw.rectangle([11, 6, 13, 8], fill=c("navy", 2))
    # Cast shadow on silk along underside of handle and whisk bundle
    set_pixels(img, [(3, 5), (4, 6), (5, 6), (5, 7), (6, 8), (7, 8)], c("navy", 1))

    # Near fold crest (y=9) catching sheen
    draw.line([(2, 9), (5, 9)], fill=c("navy", 5))
    draw.line([(6, 9), (7, 9)], fill=c("navy", 4))
    set_pixels(img, [(13, 9)], c("navy", 3))

    # Front folded face showing stacked silk layers (y=10..11)
    draw.line([(2, 10), (6, 10)], fill=c("navy", 2))
    set_pixels(img, [(7, 10), (13, 10)], c("navy", 1))
    draw.line([(2, 11), (5, 11)], fill=c("navy", 3))
    draw.line([(6, 11), (7, 11)], fill=c("navy", 1))

    # 3. Carved jade handle at the back-left lying diagonally (x=1..7, y=1..6)
    jade_outline = [
        (2, 1), (3, 1),
        (1, 2), (4, 2),
        (1, 3), (5, 3),
        (2, 4), (6, 4),
        (3, 5), (7, 5),
        (4, 6), (5, 6),
    ]
    set_pixels(img, jade_outline, c("teal", 0))
    set_pixels(img, [(2, 2), (5, 5)], c("teal", 5))
    set_pixels(img, [(3, 2), (2, 3), (3, 4)], c("teal", 4))
    set_pixels(img, [(3, 3), (4, 4), (4, 5)], c("teal", 3))
    set_pixels(img, [(4, 3), (6, 5)], c("teal", 2))
    set_pixels(img, [(5, 4)], c("teal", 1))

    # 4. White horsehair whisk tail sweeping diagonally and spilling over the near fold
    hair_outline = [
        (8, 5),
        (9, 6), (6, 7),
        (10, 7), (7, 8),
        (12, 8), (8, 9),
        (12, 9), (8, 10),
        (13, 10), (8, 11),
        (13, 11), (8, 12),
        (14, 12), (14, 13),
        (9, 14), (12, 14),
    ]
    set_pixels(img, hair_outline, c("white", 0))
    set_pixels(img, [(8, 13), (12, 13), (13, 14)], c("white", 1))

    # Lustrous top-left highlights and bright crest where hair bends over y=9 fold
    set_pixels(img, [(7, 6), (8, 7), (8, 8), (9, 9), (10, 9), (9, 12)], c("white", 6))
    set_pixels(
        img,
        [(6, 6), (7, 7), (9, 8), (11, 9), (9, 10), (11, 10), (9, 11), (11, 12), (9, 13), (11, 13)],
        c("white", 5),
    )
    set_pixels(
        img,
        [(7, 5), (8, 6), (9, 7), (11, 8), (12, 10), (10, 11), (12, 11), (10, 12), (13, 12), (13, 13), (10, 14)],
        c("white", 4),
    )
    set_pixels(img, [(10, 8), (10, 10), (12, 12), (10, 13)], c("white", 3))
    set_pixels(img, [(11, 11), (11, 14)], c("white", 2))

    return img


def draw_festival_lion_mask():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow beneath shaggy beard tufts
    set_pixels(img, [(4, 27), (5, 28), (27, 27), (26, 28), (6, 30), (25, 30)], c("pavement", 0))
    draw.line([(9, 31), (22, 31)], fill=c("pavement", 0))
    draw.line([(7, 30), (12, 30)], fill=c("ink", 0))
    draw.line([(19, 30), (24, 30)], fill=c("ink", 0))
    draw.line([(11, 31), (20, 31)], fill=c("ink", 0))
    draw.line([(13, 31), (18, 31)], fill=c("kuro", 0))

    # 2. Shaggy white beard framing left jowl, right jowl, and lower jaw
    left_beard_poly = [
        (4, 15), (2, 17), (4, 19), (2, 21), (2, 22),
        (4, 24), (3, 25), (5, 27), (9, 27), (9, 15),
    ]
    right_beard_poly = [
        (27, 15), (29, 17), (27, 19), (29, 21), (29, 22),
        (27, 24), (28, 25), (26, 27), (22, 27), (22, 15),
    ]
    chin_beard_poly = [
        (5, 24), (26, 24), (26, 27), (25, 28), (24, 28),
        (23, 27), (21, 29), (20, 29), (19, 28), (17, 30),
        (14, 30), (12, 28), (11, 29), (10, 29), (8, 27),
        (7, 28), (6, 28), (5, 27),
    ]
    draw.polygon(left_beard_poly, fill=c("white", 4), outline=c("white", 0))
    draw.polygon(right_beard_poly, fill=c("white", 3), outline=c("white", 0))
    draw.polygon(chin_beard_poly, fill=c("white", 4), outline=c("white", 0))

    # Re-fill internal overlap seams of the three beard regions before sculpting locks
    draw.rectangle([6, 24, 9, 26], fill=c("white", 4))
    draw.rectangle([22, 24, 25, 26], fill=c("white", 3))

    # Beard shading: bright top-left locks, midtones on center, cooler shaded locks on right
    set_pixels(
        img,
        [
            (4, 16), (3, 17), (5, 16),
            (4, 20), (3, 21), (4, 21),
            (6, 26), (7, 26), (9, 26), (10, 27), (13, 27), (14, 27),
        ],
        c("white", 6),
    )
    set_pixels(
        img,
        [
            (5, 17), (4, 17), (5, 20), (5, 21), (3, 22), (4, 22),
            (4, 25), (5, 25), (6, 27), (10, 28), (13, 28), (14, 28), (14, 29),
            (17, 27), (20, 27),
        ],
        c("white", 5),
    )
    # Right-side beard falloff and strand separation valleys
    draw.rectangle([18, 26, 24, 27], fill=c("white", 3))
    set_pixels(
        img,
        [(27, 16), (28, 17), (27, 20), (28, 21), (20, 27), (21, 27), (24, 26)],
        c("white", 4),
    )
    set_pixels(
        img,
        [
            (5, 18), (5, 23), (8, 26), (12, 27), (15, 28), (19, 27),
            (26, 18), (27, 22), (26, 23), (27, 25), (25, 27), (21, 28), (17, 29),
        ],
        c("white", 2),
    )
    set_pixels(
        img,
        [
            (4, 18), (4, 23), (12, 26), (16, 27), (16, 28), (16, 29),
            (19, 26), (23, 26), (26, 19), (26, 24), (26, 26),
        ],
        c("white", 1),
    )
    # Center beard fork detail at bottom tip
    set_pixels(img, [(15, 30), (16, 30)], c("white", 0))

    # 3. Swept-back vermilion lacquer lion ears on upper sides of dome
    left_ear = [(7, 5), (4, 4), (3, 4), (2, 5), (2, 7), (4, 10), (7, 11)]
    right_ear = [(24, 5), (27, 4), (28, 4), (29, 5), (29, 7), (27, 10), (24, 11)]
    draw.polygon(left_ear, fill=c("red", 3), outline=c("red", 0))
    draw.polygon(right_ear, fill=c("red", 2), outline=c("red", 0))

    set_pixels(img, [(3, 5), (4, 5)], c("red", 5))
    set_pixels(img, [(3, 6), (5, 5), (5, 6)], c("red", 4))
    set_pixels(img, [(4, 7), (5, 8)], c("red", 0))
    set_pixels(img, [(4, 8), (5, 7)], c("yellow", 3))

    set_pixels(img, [(27, 5), (28, 5)], c("red", 3))
    set_pixels(img, [(28, 6), (27, 9), (26, 9)], c("red", 1))
    set_pixels(img, [(27, 7), (26, 8)], c("red", 0))
    set_pixels(img, [(27, 8), (26, 7)], c("yellow", 2))

    # 4. Vermilion lacquer cranial dome (3/4 top-down top plane y=1..11) and front mask face
    head_poly = [
        (11, 1), (20, 1),
        (22, 2), (24, 3), (25, 5), (25, 12),
        (26, 14), (26, 18), (25, 19), (24, 20), (24, 25), (22, 26),
        (9, 26), (7, 25), (7, 20), (6, 19), (5, 18), (5, 14),
        (6, 12), (6, 5), (7, 3), (9, 2),
    ]
    draw.polygon(head_poly, fill=c("red", 3), outline=c("red", 0))

    # Shade lacquer cranial dome (top-left light, curved 3D volume)
    draw.polygon([(19, 2), (22, 3), (24, 5), (24, 12), (18, 12)], fill=c("red", 2))
    draw.line([(23, 5), (23, 11)], fill=c("red", 1))
    draw.line([(24, 6), (24, 11)], fill=c("red", 1))

    draw.polygon([(10, 2), (17, 2), (16, 9), (7, 9), (7, 4)], fill=c("red", 4))
    # Glossy vermilion lacquer specular highlight on upper-left dome
    draw.polygon([(10, 3), (14, 3), (13, 5), (9, 6), (8, 4)], fill=c("red", 5))
    set_pixels(img, [(11, 6), (12, 6)], c("red", 5))

    # Subtle sculpted median cranial ridge on forehead
    draw.line([(15, 4), (15, 11)], fill=c("red", 2))
    draw.line([(16, 4), (16, 11)], fill=c("red", 4))

    # Cheekbones and wide flared upper lip/jaw shading
    set_pixels(img, [(6, 14), (6, 15), (6, 16), (7, 18), (8, 19), (9, 19)], c("red", 5))
    draw.rectangle([6, 17, 14, 19], fill=c("red", 4))
    set_pixels(img, [(6, 17), (7, 18)], c("red", 5))
    draw.rectangle([17, 18, 24, 19], fill=c("red", 2))
    draw.rectangle([22, 14, 25, 19], fill=c("red", 2))
    draw.line([(25, 14), (25, 18)], fill=c("red", 1))
    set_pixels(img, [(23, 19), (24, 19)], c("red", 1))

    # Lower lacquer chin rim (y=25) above shaggy chin beard
    draw.line([(9, 25), (14, 25)], fill=c("red", 3))
    draw.line([(15, 25), (19, 25)], fill=c("red", 2))
    draw.line([(20, 25), (22, 25)], fill=c("red", 1))

    # Small shaggy beard wisps overlapping the jaw sides for natural integration
    set_pixels(img, [(6, 21), (6, 23), (7, 25)], c("white", 5))
    set_pixels(img, [(7, 22), (7, 24), (8, 26)], c("white", 0))
    set_pixels(img, [(25, 21), (25, 23), (24, 25)], c("white", 3))
    set_pixels(img, [(24, 22), (24, 24), (23, 26)], c("white", 0))

    # 5. Two protruding gilded brow knobs (y=8..13)
    # Cast shadows from knobs onto red forehead furrow
    set_pixels(img, [(14, 10), (14, 11), (14, 12), (25, 10), (25, 11)], c("red", 1))

    # Left gilded knob (x=7..13, y=8..13)
    draw.rectangle([8, 8, 12, 13], fill=c("yellow", 0))
    draw.rectangle([7, 9, 13, 12], fill=c("yellow", 0))
    draw.rectangle([8, 9, 12, 12], fill=c("yellow", 3))
    set_pixels(img, [(8, 9), (9, 9), (8, 10)], c("yellow", 5))
    set_pixels(img, [(10, 9), (9, 10), (10, 10), (8, 11)], c("yellow", 4))
    set_pixels(img, [(12, 9), (12, 10), (11, 11), (9, 12), (10, 12)], c("yellow", 2))
    set_pixels(img, [(12, 11), (8, 12), (11, 12), (12, 12)], c("yellow", 1))

    # Right gilded knob (x=18..24, y=8..13)
    draw.rectangle([19, 8, 23, 13], fill=c("yellow", 0))
    draw.rectangle([18, 9, 24, 12], fill=c("yellow", 0))
    draw.rectangle([19, 9, 23, 12], fill=c("yellow", 3))
    set_pixels(img, [(19, 9), (20, 9)], c("yellow", 5))
    set_pixels(img, [(21, 9), (19, 10), (20, 10)], c("yellow", 4))
    set_pixels(img, [(22, 10), (21, 11), (22, 11), (19, 12), (20, 12)], c("yellow", 2))
    set_pixels(img, [(23, 9), (23, 10), (23, 11), (21, 12), (22, 12), (23, 12)], c("yellow", 1))

    # 6. Bulging ivory eyes beneath the gilded brow knobs (y=13..18)
    # Left bulging eye (x=6..12, y=13..18)
    draw.rectangle([7, 13, 11, 18], fill=c("cream", 0))
    draw.rectangle([6, 14, 12, 17], fill=c("cream", 0))
    draw.rectangle([7, 14, 11, 17], fill=c("cream", 4))
    set_pixels(img, [(7, 14), (8, 14), (7, 15), (8, 15)], c("cream", 6))
    set_pixels(img, [(9, 14), (7, 16), (8, 16)], c("cream", 5))
    set_pixels(img, [(11, 14), (11, 15), (11, 16), (7, 17), (8, 17), (10, 17)], c("cream", 3))
    set_pixels(img, [(11, 17)], c("cream", 2))
    draw.rectangle([9, 15, 10, 16], fill=c("ink", 0))

    # Right bulging eye (x=19..25, y=13..18)
    draw.rectangle([20, 13, 24, 18], fill=c("cream", 0))
    draw.rectangle([19, 14, 25, 17], fill=c("cream", 0))
    draw.rectangle([20, 14, 24, 17], fill=c("cream", 4))
    set_pixels(img, [(20, 14), (21, 14), (20, 15)], c("cream", 6))
    set_pixels(img, [(22, 14), (20, 16)], c("cream", 5))
    set_pixels(img, [(24, 14), (24, 15), (24, 16), (20, 17), (22, 17), (23, 17)], c("cream", 3))
    set_pixels(img, [(24, 17)], c("cream", 2))
    draw.rectangle([21, 15, 22, 16], fill=c("ink", 0))

    # 7. Broad sculpted vermilion nose bridge and upturned snout tip (x=13..18, y=13..18)
    draw.rectangle([14, 13, 17, 14], fill=c("red", 3))
    set_pixels(img, [(14, 13), (14, 14), (15, 14)], c("red", 4))
    draw.rectangle([13, 15, 18, 17], fill=c("red", 3))
    set_pixels(img, [(13, 15), (14, 15), (14, 16)], c("red", 5))
    set_pixels(img, [(15, 15), (16, 15), (13, 16), (15, 16), (16, 16)], c("red", 4))
    set_pixels(img, [(18, 15), (16, 17)], c("red", 2))
    set_pixels(img, [(18, 17)], c("red", 1))
    # Flared nostrils and nose underside shadow
    set_pixels(img, [(14, 17), (17, 17)], c("red", 0))
    draw.line([(13, 18), (18, 18)], fill=c("red", 0))

    # 8. Rectangular mouth housing a crisp square row of ivory teeth (x=8..23, y=20..24)
    draw.line([(8, 20), (23, 20)], fill=c("red", 0))
    draw.rectangle([8, 21, 23, 24], fill=c("ink", 0))

    tooth_columns = [(9, 10), (12, 13), (15, 16), (18, 19), (21, 22)]
    for idx, (tx0, tx1) in enumerate(tooth_columns):
        if idx < 3:
            set_pixels(img, [(tx0, 21)], c("cream", 6))
            set_pixels(img, [(tx1, 21), (tx0, 22)], c("cream", 5))
            set_pixels(img, [(tx1, 22), (tx0, 23)], c("cream", 4))
            set_pixels(img, [(tx1, 23)], c("cream", 3))
        else:
            set_pixels(img, [(tx0, 21)], c("cream", 5))
            set_pixels(img, [(tx1, 21), (tx0, 22)], c("cream", 4))
            set_pixels(img, [(tx1, 22), (tx0, 23)], c("cream", 3))
            set_pixels(img, [(tx1, 23)], c("cream", 2))

    # Defined enamel crevices between square teeth
    for gx in (11, 14, 17, 20):
        set_pixels(img, [(gx, 21), (gx, 22)], c("cream", 0))
        set_pixels(img, [(gx, 23)], c("ink", 0))

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ritual-whisk", (16, 16), draw_ritual_whisk()),
        ("fa-festival-lion-mask", (32, 32), draw_festival_lion_mask()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()