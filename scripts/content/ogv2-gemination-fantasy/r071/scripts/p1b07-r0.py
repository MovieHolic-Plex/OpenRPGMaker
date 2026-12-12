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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def col(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def px(img, x, y, rgba):
    w, h = img.size
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for {w}x{h}")
    img.putpixel((x, y), rgba)


def hline(img, x1, x2, y, rgba):
    for x in range(x1, x2 + 1):
        px(img, x, y, rgba)


def vline(img, x, y1, y2, rgba):
    for y in range(y1, y2 + 1):
        px(img, x, y, rgba)


def rect(draw, x1, y1, x2, y2, rgba):
    draw.rectangle([x1, y1, x2, y2], fill=rgba)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def draw_hunters_cape_peg_stump():
    """32x32: A short three-pronged stump holds a moss-green cape by its hood,
    leaving one pale cut prong exposed and the pointed hem brushing the ground."""
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque ground contact shadow under roots and pointed hem
    hline(img, 3, 8, 27, col("asphalt", 1))
    hline(img, 4, 7, 27, col("ink", 0))
    hline(img, 9, 16, 28, col("asphalt", 1))
    hline(img, 10, 15, 28, col("ink", 0))
    hline(img, 10, 14, 29, col("asphalt", 1))
    hline(img, 24, 28, 27, col("asphalt", 1))
    hline(img, 25, 27, 27, col("ink", 0))
    # Shadow under trailing pointed cape hem
    hline(img, 16, 24, 28, col("ink", 0))
    hline(img, 16, 24, 29, col("asphalt", 1))
    hline(img, 17, 23, 29, col("ink", 0))
    hline(img, 18, 22, 30, col("asphalt", 1))
    hline(img, 19, 21, 30, col("ink", 0))

    # 2. Stump silhouette (exposed left prong + trunk + flaring roots + right root toe)
    stump_spans = {
        4: [(5, 9)],
        5: [(4, 10)],
        6: [(3, 11)],
        7: [(3, 11)],
        8: [(4, 11)],
        9: [(4, 12)],
        10: [(5, 14)],
        11: [(5, 16)],
        12: [(6, 17)],
        13: [(6, 17)],
        14: [(7, 17)],
        15: [(7, 17)],
        16: [(7, 17)],
        17: [(7, 17)],
        18: [(7, 17)],
        19: [(7, 17)],
        20: [(6, 17)],
        21: [(6, 17)],
        22: [(5, 17)],
        23: [(4, 17)],
        24: [(3, 17), (25, 27)],
        25: [(3, 16), (25, 28)],
        26: [(3, 8), (10, 16), (25, 28)],
        27: [(4, 7), (10, 15), (25, 27)],
        28: [(11, 14)],
    }
    for y, spans in stump_spans.items():
        for x1, x2 in spans:
            hline(img, x1, x2, y, col("wood", 0))

    # Exposed Prong 1: pale cut 3/4 oval cross-section (x: 4..10, y: 5..8)
    hline(img, 5, 6, 5, col("cream", 6))
    hline(img, 7, 8, 5, col("cream", 5))
    px(img, 9, 5, col("cream", 4))

    px(img, 4, 6, col("cream", 5))
    hline(img, 5, 6, 6, col("cream", 6))
    px(img, 7, 6, col("cedar", 4))  # exposed heartwood center ring
    hline(img, 8, 9, 6, col("cream", 4))
    px(img, 10, 6, col("cream", 3))

    px(img, 4, 7, col("cream", 4))
    px(img, 5, 7, col("cream", 5))
    hline(img, 6, 8, 7, col("cream", 3))
    px(img, 9, 7, col("cream", 4))
    px(img, 10, 7, col("cream", 2))

    hline(img, 5, 6, 8, col("cream", 4))
    hline(img, 7, 8, 8, col("cream", 3))
    px(img, 9, 8, col("cream", 2))
    px(img, 10, 8, col("wood", 2))

    # Bark rim directly under the pale cut face
    hline(img, 5, 9, 9, col("wood", 1))
    px(img, 10, 9, col("wood", 3))
    px(img, 11, 9, col("wood", 2))

    # Bark cylindrical shading on left prong, crotch saddle, trunk, and roots
    bark_rows = {
        10: (6, [5, 4, 4, 3, 2, 4, 5, 3]),
        11: (6, [5, 5, 4, 3, 3, 4, 5, 4, 2, 1]),
        12: (7, [5, 4, 4, 3, 2, 3, 4, 2, 1, 1]),
        13: (7, [5, 4, 3, 4, 3, 2, 3, 2, 1, 1]),
        14: (8, [5, 4, 3, 4, 3, 2, 1, 1]),
        15: (8, [5, 4, 3, 3, 2, 2, 1, 1]),
        16: (8, [5, 4, 4, 3, 2, 3, 1, 1]),
        17: (8, [4, 5, 4, 2, 3, 2, 1, 1]),
        18: (8, [4, 5, 1, 1, 3, 2, 1, 1]),  # dark bark knot
        19: (8, [4, 4, 3, 2, 3, 2, 1, 1]),
        20: (7, [5, 4, 4, 3, 2, 3, 2, 1, 1]),
        21: (7, [5, 4, 3, 3, 4, 3, 2, 1, 1]),
        22: (6, [5, 4, 4, 3, 2, 4, 3, 2, 1, 1]),
        23: (5, [5, 5, 4, 3, 2, 3, 4, 3, 2, 1, 1]),
        24: (4, [6, 5, 4, 3, 2, 2, 4, 4, 3, 2, 1, 1]),
        25: (4, [5, 4, 3, 2, 1, 0, 3, 4, 3, 2, 1]),
    }
    for y, (x_start, shades) in bark_rows.items():
        for i, s in enumerate(shades):
            px(img, x_start + i, y, col("wood", s))

    # Root toes detail (y = 26..27)
    hline(img, 4, 7, 26, col("wood", 3))
    px(img, 4, 26, col("wood", 4))
    px(img, 7, 26, col("wood", 2))
    hline(img, 11, 15, 26, col("wood", 3))
    px(img, 11, 26, col("wood", 4))
    px(img, 15, 26, col("wood", 1))
    hline(img, 11, 14, 27, col("wood", 2))
    px(img, 12, 27, col("wood", 3))

    # Peeking right root toe behind cape (x = 25..28, y = 24..26)
    px(img, 26, 24, col("wood", 3))
    hline(img, 26, 27, 25, col("wood", 3))
    px(img, 27, 25, col("wood", 2))
    hline(img, 26, 27, 26, col("wood", 2))
    px(img, 27, 26, col("wood", 1))

    # 3. Moss-green cape hanging by its hood over tall center prong & draped over right prong
    cape_spans = {
        2: (16, 20),
        3: (14, 21),
        4: (13, 22),
        5: (13, 22),
        6: (13, 22),
        7: (13, 22),
        8: (13, 26),
        9: (13, 27),
        10: (14, 28),
        11: (14, 28),
        12: (13, 28),
        13: (13, 28),
        14: (13, 28),
        15: (13, 28),
        16: (13, 27),
        17: (13, 27),
        18: (13, 27),
        19: (13, 27),
        20: (13, 27),
        21: (13, 26),
        22: (13, 26),
        23: (13, 26),
        24: (13, 26),
        25: (14, 25),
        26: (15, 24),
        27: (16, 23),
        28: (17, 23),
        29: (18, 22),
        30: (19, 21),
    }
    for y, (x1, x2) in cape_spans.items():
        hline(img, x1, x2, y, col("moss", 0))

    # Hood top plane & opening (y = 3..9)
    hline(img, 16, 18, 3, col("moss", 5))
    hline(img, 19, 20, 3, col("moss", 4))

    hline(img, 14, 16, 4, col("moss", 5))
    hline(img, 17, 19, 4, col("moss", 4))
    hline(img, 20, 21, 4, col("moss", 3))

    hline(img, 14, 16, 5, col("moss", 4))
    px(img, 17, 5, col("moss", 3))
    hline(img, 18, 20, 5, col("moss", 4))
    px(img, 21, 5, col("moss", 2))

    # Hood hollow (x = 14..17, y = 6..9) with wooden center prong tip nestled inside
    for y in range(6, 10):
        px(img, 14, y, col("moss", 1 if y < 9 else 2))
        hline(img, 15, 17, y, col("moss", 0 if y == 6 else 1))
        px(img, 18, y, col("moss", 4))
        hline(img, 19, 20, y, col("moss", 3))
        px(img, 21, y, col("moss", 2))
    px(img, 14, 6, col("moss", 3))
    # Tall center prong wooden peg peeking inside the open hood throat
    px(img, 15, 7, col("wood", 4))
    px(img, 16, 7, col("wood", 3))
    px(img, 15, 8, col("wood", 3))
    px(img, 16, 8, col("wood", 2))

    # Right shoulder dome draped over Prong 3 (x = 22..27, y = 9..11)
    hline(img, 23, 25, 9, col("moss", 5))
    px(img, 26, 9, col("moss", 4))

    # Neck gather + brass hood clasp (y = 10..11)
    px(img, 15, 10, col("yellow", 5))
    px(img, 16, 10, col("yellow", 3))
    hline(img, 17, 19, 10, col("moss", 1))
    hline(img, 20, 22, 10, col("moss", 4))
    hline(img, 23, 25, 10, col("moss", 5))
    hline(img, 26, 27, 10, col("moss", 3))

    px(img, 15, 11, col("yellow", 3))
    px(img, 16, 11, col("yellow", 1))
    hline(img, 17, 18, 11, col("moss", 2))
    hline(img, 19, 21, 11, col("moss", 3))
    hline(img, 22, 25, 11, col("moss", 4))
    hline(img, 26, 27, 11, col("moss", 2))

    # Cascading vertical pleats down the cape body (y = 12..24)
    for y in range(12, 25):
        _, x_right = cape_spans[y]
        px(img, 14, y, col("moss", 3 if y < 22 else 4))
        px(img, 15, y, col("moss", 5 if y < 21 else 4))
        px(img, 16, y, col("moss", 4))
        px(img, 17, y, col("moss", 3))
        px(img, 18, y, col("moss", 2))
        px(img, 19, y, col("moss", 1))
        px(img, 20, y, col("moss", 4))
        px(img, 21, y, col("moss", 3))
        px(img, 22, y, col("moss", 3 if y < 18 else 2))
        if 23 < x_right:
            px(img, 23, y, col("moss", 2))
        for xr in range(24, x_right):
            px(img, xr, y, col("moss", 1))
        # Subtle right-shoulder highlight spill near Prong 3
        if y in (12, 13):
            px(img, 23, y, col("moss", 3))
            px(img, 24, y, col("moss", 3 if y == 12 else 2))
            px(img, 25, y, col("moss", 2))

    # Tapering pointed hem brushing and bending onto the ground (y = 25..29)
    hem_rows = {
        25: (15, [4, 5, 3, 2, 1, 4, 3, 2, 1, 1]),
        26: (16, [4, 4, 3, 1, 4, 3, 2, 1]),
        27: (17, [4, 3, 2, 4, 3, 1]),
        28: (18, [4, 5, 4, 3, 2]),  # lit fold kick where pointed hem brushes ground
        29: (19, [4, 4, 2]),
    }
    for y, (xs, shades) in hem_rows.items():
        for i, s in enumerate(shades):
            px(img, xs + i, y, col("moss", s))

    return img


def draw_lodge_trefoil_salt_box():
    """32x16: A low wooden trough carved into three joined round wells
    holds white salt in the middle, with thick scallops along its front edge."""
    random.seed(202)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Top plane: three joined round wells (trefoil silhouette, y = 1..6)
    # Back wood outlines of the three lobes
    hline(img, 12, 19, 1, col("wood", 0))
    hline(img, 3, 8, 2, col("wood", 0))
    hline(img, 11, 20, 2, col("wood", 0))
    hline(img, 23, 28, 2, col("wood", 0))

    # Fill wood top plane base (y = 3..6)
    hline(img, 2, 29, 3, col("wood", 0))
    rect(draw, 1, 4, 30, 6, col("wood", 4))
    vline(img, 1, 4, 6, col("wood", 0))
    vline(img, 30, 4, 6, col("wood", 0))

    # Top rim highlights along back lobes & outer walls
    px(img, 12, 2, col("wood", 5))
    px(img, 19, 2, col("wood", 4))
    px(img, 3, 3, col("wood", 6))
    px(img, 8, 3, col("wood", 5))
    px(img, 11, 3, col("wood", 5))
    px(img, 20, 3, col("wood", 4))
    px(img, 23, 3, col("wood", 5))
    px(img, 28, 3, col("wood", 4))
    px(img, 2, 4, col("wood", 6))
    px(img, 2, 5, col("wood", 5))
    hline(img, 2, 3, 6, col("wood", 5))
    px(img, 29, 4, col("wood", 4))
    px(img, 29, 5, col("wood", 3))
    hline(img, 28, 29, 6, col("wood", 4))

    # Left carved round well (concave shading: dark top-left inner wall, lit lower-right floor)
    hline(img, 4, 7, 3, col("wood", 1))
    for i, s in enumerate([1, 1, 2, 2, 3, 3]):
        px(img, 3 + i, 4, col("wood", s))
    for i, s in enumerate([1, 2, 2, 3, 3, 4]):
        px(img, 3 + i, 5, col("wood", s))
    for i, s in enumerate([2, 3, 3, 4]):
        px(img, 4 + i, 6, col("wood", s))

    # Right carved round well (concave shading)
    hline(img, 24, 27, 3, col("wood", 1))
    for i, s in enumerate([1, 1, 2, 2, 3, 3]):
        px(img, 23 + i, 4, col("wood", s))
    for i, s in enumerate([1, 2, 2, 3, 3, 4]):
        px(img, 23 + i, 5, col("wood", s))
    for i, s in enumerate([2, 3, 3, 4]):
        px(img, 24 + i, 6, col("wood", s))

    # Carved joining channels connecting the three round wells (x = 9..11 and x = 20..22)
    px(img, 9, 4, col("wood", 2))
    px(img, 10, 4, col("wood", 1))
    px(img, 11, 4, col("wood", 2))
    hline(img, 9, 11, 5, col("wood", 3))
    hline(img, 8, 12, 6, col("wood", 5))

    px(img, 20, 4, col("wood", 2))
    px(img, 21, 4, col("wood", 1))
    px(img, 22, 4, col("wood", 2))
    hline(img, 20, 22, 5, col("wood", 3))
    hline(img, 19, 23, 6, col("wood", 4))

    # Heaped white salt mound filling the middle round well (x = 12..19, y = 1..6)
    hline(img, 14, 17, 1, col("white", 0))
    salt_rows = {
        2: (13, [0, 6, 6, 5, 4, 0]),
        3: (12, [5, 6, 6, 5, 6, 4, 3, 2]),
        4: (12, [5, 6, 5, 5, 4, 4, 3, 2]),
        5: (12, [4, 5, 5, 4, 4, 3, 3, 2]),
        6: (13, [3, 4, 4, 3, 3, 2]),
    }
    for y, (xs, shades) in salt_rows.items():
        for i, s in enumerate(shades):
            px(img, xs + i, y, col("white", s))

    # 2. Five thick carved scallops along the front rim and front face (x = 1..30, y = 7..14)
    for s_idx in range(5):
        x0 = 1 + s_idx * 6
        is_left = s_idx == 0
        is_right = s_idx == 4
        # Slight global top-left light falloff on rightmost scallop
        hi = 5 if is_right else 6
        mid_hi = 4 if is_right else 5
        mid = 3 if is_right else 4
        mid_lo = 2 if is_right else 3
        lo = 1 if is_right else 2

        # y = 7: thick scalloped front rim top surface
        px(img, x0 + 0, 7, col("wood", 0 if is_left else 4))
        px(img, x0 + 1, 7, col("wood", hi))
        px(img, x0 + 2, 7, col("wood", hi))
        px(img, x0 + 3, 7, col("wood", mid_hi))
        px(img, x0 + 4, 7, col("wood", mid_hi))
        px(img, x0 + 5, 7, col("wood", 0 if is_right else 4))

        # y = 8: proud front curve of each thick scallop lip + cusp notches
        px(img, x0 + 0, 8, col("wood", 0 if is_left else 1))
        px(img, x0 + 1, 8, col("wood", mid_hi))
        px(img, x0 + 2, 8, col("wood", hi if s_idx < 3 else mid_hi))
        px(img, x0 + 3, 8, col("wood", mid_hi))
        px(img, x0 + 4, 8, col("wood", mid))
        px(img, x0 + 5, 8, col("wood", 0 if is_right else 1))

        # y = 9: under-rim crease showing thick lip overhang
        px(img, x0 + 0, 9, col("wood", 0 if is_left else 1))
        px(img, x0 + 1, 9, col("wood", mid_lo))
        px(img, x0 + 2, 9, col("wood", 2))
        px(img, x0 + 3, 9, col("wood", 2))
        px(img, x0 + 4, 9, col("wood", 2 if not is_right else 1))
        px(img, x0 + 5, 9, col("wood", 0 if is_right else 1))

        # y = 10: carved scallop cylindrical front wall (upper)
        px(img, x0 + 0, 10, col("wood", 0 if is_left else 1))
        px(img, x0 + 1, 10, col("wood", mid))
        px(img, x0 + 2, 10, col("wood", mid_hi))
        px(img, x0 + 3, 10, col("wood", mid_lo))
        px(img, x0 + 4, 10, col("wood", lo))
        px(img, x0 + 5, 10, col("wood", 0 if is_right else 1))

        # y = 11: carved scallop cylindrical front wall (lower)
        px(img, x0 + 0, 11, col("wood", 0 if is_left else 1))
        px(img, x0 + 1, 11, col("wood", mid_lo))
        px(img, x0 + 2, 11, col("wood", mid))
        px(img, x0 + 3, 11, col("wood", mid_lo))
        px(img, x0 + 4, 11, col("wood", lo))
        px(img, x0 + 5, 11, col("wood", 0 if is_right else 1))

        # y = 12: bottom curve of scallop lobes (notches step up)
        px(img, x0 + 0, 12, col("wood", 0))
        px(img, x0 + 1, 12, col("wood", 2))
        px(img, x0 + 2, 12, col("wood", mid_lo))
        px(img, x0 + 3, 12, col("wood", 2))
        px(img, x0 + 4, 12, col("wood", 1))
        px(img, x0 + 5, 12, col("wood", 0))

        # y = 13: rounded bottom outline of each thick scallop + notch shadow
        px(img, x0 + 0, 13, col("asphalt", 1) if is_left else col("ink", 0))
        hline(img, x0 + 1, x0 + 4, 13, col("wood", 0))
        px(img, x0 + 5, 13, col("asphalt", 1) if is_right else col("ink", 0))

        # y = 14: soft scalloped contact shadow on floor
        px(img, x0 + 1, 14, col("asphalt", 1))
        hline(img, x0 + 2, x0 + 3, 14, col("ink", 0))
        px(img, x0 + 4, 14, col("asphalt", 1))

    return img


def draw_hunters_packable_basin():
    """32x32: A square travel chest stands open on the floor with a broad copper
    washbasin sunk into its top and two leather shoulder straps folded over the raised lid."""
    random.seed(303)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under square chest and corner feet
    px(img, 3, 30, col("asphalt", 1))
    hline(img, 4, 27, 30, col("ink", 0))
    px(img, 28, 30, col("asphalt", 1))
    hline(img, 8, 23, 29, col("ink", 0))

    # 2. Raised Lid at the back (x = 3..28, y = 2..11)
    rect(draw, 3, 2, 28, 11, col("darkwood", 0))
    # Top thickness & upper frame bar of raised lid
    hline(img, 7, 13, 3, col("darkwood", 5))
    hline(img, 18, 24, 3, col("darkwood", 4))
    hline(img, 7, 13, 4, col("darkwood", 3))
    hline(img, 18, 24, 4, col("darkwood", 3))

    # Steel upper corner caps on raised lid
    hline(img, 4, 6, 2, col("steel", 0))
    px(img, 3, 3, col("steel", 0))
    hline(img, 4, 5, 3, col("steel", 5))
    px(img, 6, 3, col("steel", 3))
    px(img, 3, 4, col("steel", 0))
    px(img, 4, 4, col("steel", 4))
    px(img, 5, 4, col("steel", 3))
    px(img, 6, 4, col("steel", 0))

    hline(img, 25, 27, 2, col("steel", 0))
    px(img, 25, 3, col("steel", 3))
    hline(img, 26, 27, 3, col("steel", 4))
    px(img, 28, 3, col("steel", 0))
    px(img, 25, 4, col("steel", 0))
    px(img, 26, 4, col("steel", 3))
    px(img, 27, 4, col("steel", 2))
    px(img, 28, 4, col("steel", 0))

    # Upper steel latch strike-plate centered on lid rim (x = 14..17, y = 2..4)
    hline(img, 14, 17, 2, col("steel", 0))
    px(img, 14, 3, col("steel", 0))
    px(img, 15, 3, col("steel", 5))
    px(img, 16, 3, col("steel", 3))
    px(img, 17, 3, col("steel", 0))
    hline(img, 14, 17, 4, col("steel", 0))

    # Recessed inner wooden face of the open lid (x = 4..27, y = 5..11)
    vline(img, 4, 5, 10, col("darkwood", 4))
    vline(img, 5, 5, 10, col("darkwood", 1))
    hline(img, 5, 25, 5, col("darkwood", 1))
    rect(draw, 6, 6, 25, 7, col("darkwood", 2))
    hline(img, 12, 19, 7, col("darkwood", 3))
    hline(img, 6, 25, 8, col("darkwood", 1))  # plank seam
    rect(draw, 6, 9, 25, 10, col("darkwood", 2))
    hline(img, 11, 20, 9, col("darkwood", 3))
    vline(img, 26, 5, 10, col("darkwood", 4))
    vline(img, 27, 5, 10, col("darkwood", 3))
    hline(img, 4, 27, 11, col("darkwood", 2))

    # 3. Two leather shoulder straps folded over the raised lid (x = 7..10 and x = 21..24)
    for idx, sx in enumerate((7, 21)):
        hi = 6 if idx == 0 else 5
        mid_hi = 5 if idx == 0 else 4
        mid = 4 if idx == 0 else 3
        lo = 3 if idx == 0 else 2

        # 1px rear-ply shoulder peeking from behind the lid top edge
        px(img, sx - 1, 2, col("cedar", 0))
        px(img, sx - 1, 3, col("cedar", 2))

        # Top loop arch breaking 1px above lid
        hline(img, sx + 1, sx + 2, 1, col("cedar", 0))
        for y in (2, 3):
            px(img, sx + 0, y, col("cedar", 0))
            px(img, sx + 1, y, col("cedar", hi))
            px(img, sx + 2, y, col("cedar", mid_hi))
            px(img, sx + 3, y, col("cedar", 0))

        # Fold crease & hanging strap body (y = 4..6)
        px(img, sx + 0, 4, col("cedar", 0))
        px(img, sx + 1, 4, col("cedar", mid))
        px(img, sx + 2, 4, col("cedar", lo))
        px(img, sx + 3, 4, col("cedar", 0))

        for y in (5, 6):
            px(img, sx + 0, y, col("cedar", 0))
            px(img, sx + 1, y, col("cedar", mid_hi))
            px(img, sx + 2, y, col("cedar", mid))
            px(img, sx + 3, y, col("cedar", 0))
            px(img, sx + 4, y, col("darkwood", 0))  # cast shadow on lid

        # Steel adjustment buckle on each strap (y = 7..8)
        px(img, sx + 0, 7, col("steel", 0))
        px(img, sx + 1, 7, col("steel", 6))
        px(img, sx + 2, 7, col("steel", 4))
        px(img, sx + 3, 7, col("steel", 0))
        px(img, sx + 4, 7, col("darkwood", 0))

        px(img, sx + 0, 8, col("steel", 0))
        px(img, sx + 1, 8, col("cedar", lo))
        px(img, sx + 2, 8, col("steel", 5))
        px(img, sx + 3, 8, col("steel", 0))
        px(img, sx + 4, 8, col("darkwood", 0))

        # Tapered leather strap tongue tip (y = 9..10)
        px(img, sx + 0, 9, col("cedar", 0))
        px(img, sx + 1, 9, col("cedar", mid))
        px(img, sx + 2, 9, col("cedar", lo))
        px(img, sx + 3, 9, col("cedar", 0))
        px(img, sx + 4, 9, col("darkwood", 1))

        hline(img, sx + 1, sx + 2, 10, col("cedar", 0))
        px(img, sx + 3, 10, col("darkwood", 1))

    # 4. Horizontal top plane of open square chest (x = 3..28, y = 12..20)
    rect(draw, 3, 12, 28, 20, col("darkwood", 0))
    hline(img, 4, 27, 12, col("darkwood", 1))
    # Steel hinges connecting lid and chest deck
    for hx in (8, 22):
        px(img, hx, 11, col("steel", 4))
        px(img, hx + 1, 11, col("steel", 2))
        px(img, hx, 12, col("steel", 5))
        px(img, hx + 1, 12, col("steel", 3))

    rect(draw, 4, 13, 27, 19, col("darkwood", 3))
    rect(draw, 4, 13, 6, 19, col("darkwood", 4))
    vline(img, 4, 13, 18, col("darkwood", 5))

    # Front horizontal bevel separating top plane from front face (y = 20)
    px(img, 3, 20, col("steel", 0))
    hline(img, 4, 5, 20, col("steel", 5))
    px(img, 6, 20, col("steel", 4))
    hline(img, 7, 12, 20, col("darkwood", 5))
    hline(img, 19, 24, 20, col("darkwood", 4))
    px(img, 25, 20, col("steel", 4))
    hline(img, 26, 27, 20, col("steel", 3))
    px(img, 28, 20, col("steel", 0))

    # 5. Broad sunken copper washbasin in the chest top (x = 6..25, y = 12..19)
    hline(img, 11, 20, 12, col("orange", 0))

    hline(img, 8, 10, 13, col("orange", 0))
    hline(img, 11, 15, 13, col("orange", 5))  # flanged top-left copper rim
    hline(img, 16, 20, 13, col("orange", 4))
    hline(img, 21, 23, 13, col("orange", 0))

    basin_rows = {
        14: (7, [0, 5, 5, 0, 1, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 4, 4, 0]),
        15: (6, [0, 5, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 4, 4, 4, 0, 4, 0]),
        16: (6, [0, 4, 2, 2, 2, 3, 3, 3, 2, 2, 3, 4, 4, 5, 5, 5, 4, 4, 3, 0]),
        17: (7, [0, 4, 4, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 4, 3, 3, 0]),
    }
    for y, (xs, shades) in basin_rows.items():
        for i, s in enumerate(shades):
            px(img, xs + i, y, col("orange", s))

    hline(img, 8, 10, 18, col("orange", 0))
    hline(img, 11, 16, 18, col("orange", 4))  # flanged front copper lip
    hline(img, 17, 20, 18, col("orange", 3))
    hline(img, 21, 23, 18, col("orange", 0))

    hline(img, 11, 20, 19, col("orange", 0))

    # 6. Chest vertical front face (x = 3..28, y = 21..29)
    rect(draw, 6, 21, 25, 27, col("darkwood", 3))
    hline(img, 6, 25, 21, col("darkwood", 1))  # under-bevel shadow

    # Walnut wood plank shading & grain
    rect(draw, 6, 22, 13, 24, col("darkwood", 4))
    hline(img, 8, 11, 23, col("darkwood", 5))
    rect(draw, 20, 22, 25, 24, col("darkwood", 2))
    hline(img, 6, 25, 25, col("darkwood", 1))  # horizontal plank seam
    rect(draw, 6, 26, 12, 27, col("darkwood", 3))
    rect(draw, 13, 26, 25, 27, col("darkwood", 2))
    hline(img, 22, 25, 27, col("darkwood", 1))
    hline(img, 8, 23, 28, col("darkwood", 0))

    # Left and right vertical steel corner bindings + rivets
    for y in range(21, 28):
        px(img, 3, y, col("steel", 0))
        px(img, 4, y, col("steel", 4 if y < 25 else 3))
        px(img, 5, y, col("steel", 1))

        px(img, 26, y, col("steel", 1))
        px(img, 27, y, col("steel", 3 if y < 25 else 2))
        px(img, 28, y, col("steel", 0))
    px(img, 4, 22, col("steel", 5))
    px(img, 4, 26, col("steel", 5))
    px(img, 27, 22, col("steel", 4))
    px(img, 27, 26, col("steel", 4))

    # Central steel lock plate / keyhole hasp (x = 13..18, y = 20..25)
    px(img, 13, 20, col("steel", 0))
    hline(img, 14, 15, 20, col("steel", 5))
    hline(img, 16, 17, 20, col("steel", 4))
    px(img, 18, 20, col("steel", 0))

    lock_rows = {
        21: [0, 5, 4, 4, 3, 0],
        22: [0, 4, 0, 0, 3, 0],
        23: [0, 4, 0, 0, 2, 0],
        24: [0, 3, 2, 2, 2, 0],
        25: [0, 0, 0, 0, 0, 0],
    }
    for y, shades in lock_rows.items():
        for i, s in enumerate(shades):
            px(img, 13 + i, y, col("steel", s))

    # Reinforced steel corner feet (y = 28..29)
    px(img, 3, 28, col("steel", 0))
    hline(img, 4, 6, 28, col("steel", 3))
    px(img, 7, 28, col("steel", 0))
    hline(img, 4, 7, 29, col("steel", 0))

    px(img, 24, 28, col("steel", 0))
    hline(img, 25, 27, 28, col("steel", 2))
    px(img, 28, 28, col("steel", 0))
    hline(img, 24, 27, 29, col("steel", 0))

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-hunters-cape-peg-stump", (32, 32), draw_hunters_cape_peg_stump),
        ("fa-lodge-trefoil-salt-box", (32, 16), draw_lodge_trefoil_salt_box),
        ("fa-hunters-packable-basin", (32, 32), draw_hunters_packable_basin),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()