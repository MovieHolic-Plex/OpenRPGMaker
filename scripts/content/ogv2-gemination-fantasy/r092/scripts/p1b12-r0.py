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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, y, x1, x2, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, col)


def paint_row_tokens(img, y, x_start, tokens):
    x = x_start
    for count, col in tokens:
        for _ in range(count):
            if col is not None:
                px(img, x, y, col)
            x += 1


def validate_sprite(img, name, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{name}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_rain_cloud_bell():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    P = PAL["pavement"]
    DW = PAL["darkwood"]
    R = PAL["red"]
    ST = PAL["steel"]
    B = PAL["straw"]
    MD = PAL["midori"]
    CR = PAL["cream"]

    # 1. Opaque ground contact shadow
    hline(img, 43, 3, 28, P[1])
    hline(img, 43, 10, 21, P[0])
    hline(img, 44, 2, 29, P[1])
    hline(img, 44, 3, 28, P[0])
    hline(img, 45, 2, 10, P[1])
    hline(img, 45, 3, 9, P[0])
    hline(img, 45, 11, 20, P[1])
    hline(img, 45, 21, 29, P[1])
    hline(img, 45, 22, 28, P[0])
    hline(img, 46, 3, 9, P[1])
    hline(img, 46, 22, 28, P[1])

    # 2. Freestanding darkwood sled feet (3/4 top-down top plane + front face)
    draw.rectangle([3, 41, 8, 44], fill=DW[0])
    hline(img, 40, 4, 7, DW[0])
    hline(img, 45, 4, 7, DW[0])
    paint_row_tokens(img, 41, 4, [(3, DW[4]), (1, DW[3])])
    paint_row_tokens(img, 42, 4, [(2, DW[4]), (2, DW[3])])
    paint_row_tokens(img, 43, 4, [(2, DW[3]), (2, DW[2])])
    paint_row_tokens(img, 44, 4, [(2, DW[2]), (2, DW[1])])

    draw.rectangle([23, 41, 28, 44], fill=DW[0])
    hline(img, 40, 24, 27, DW[0])
    hline(img, 45, 24, 27, DW[0])
    paint_row_tokens(img, 41, 24, [(2, DW[3]), (2, DW[2])])
    paint_row_tokens(img, 42, 24, [(2, DW[3]), (2, DW[2])])
    paint_row_tokens(img, 43, 24, [(2, DW[2]), (2, DW[1])])
    paint_row_tokens(img, 44, 24, [(4, DW[1])])

    # 3. Freestanding red timber fork (crotch base + curving limbs + upright prongs)
    hline(img, 44, 8, 23, R[0])
    paint_row_tokens(img, 43, 6, [(1, R[0]), (7, R[2]), (5, R[2]), (6, R[1]), (1, R[0])])
    paint_row_tokens(img, 42, 5, [(1, R[0]), (7, R[3]), (6, R[3]), (7, R[2]), (1, R[0])])
    paint_row_tokens(img, 41, 4, [(1, R[0]), (7, R[4]), (8, R[4]), (7, R[3]), (1, R[0])])
    paint_row_tokens(
        img, 40, 3, [(1, R[0]), (6, R[4]), (12, R[0]), (6, R[3]), (1, R[0])]
    )
    paint_row_tokens(img, 39, 2, [(1, R[0]), (4, R[4]), (2, R[2]), (1, R[0])])
    paint_row_tokens(img, 39, 22, [(1, R[0]), (3, R[3]), (3, R[1]), (1, R[0])])
    paint_row_tokens(img, 38, 2, [(1, R[0]), (3, R[4]), (2, R[2]), (1, R[0])])
    paint_row_tokens(img, 38, 23, [(1, R[0]), (2, R[3]), (3, R[1]), (1, R[0])])
    paint_row_tokens(img, 37, 1, [(1, R[0]), (3, R[4]), (2, R[2]), (1, R[0])])
    paint_row_tokens(img, 37, 24, [(1, R[0]), (2, R[3]), (3, R[1]), (1, R[0])])
    paint_row_tokens(img, 36, 1, [(1, R[0]), (2, R[4]), (2, R[2]), (1, R[0])])
    paint_row_tokens(img, 36, 25, [(1, R[0]), (2, R[3]), (2, R[1]), (1, R[0])])

    # Left & right upright red timber prongs with 3/4 top faces
    hline(img, 4, 2, 4, R[0])
    hline(img, 4, 27, 29, R[0])
    for y in (5, 6):
        paint_row_tokens(img, y, 1, [(1, R[0]), (2, R[5]), (1, R[4]), (1, R[0])])
        paint_row_tokens(img, y, 26, [(1, R[0]), (2, R[4]), (1, R[3]), (1, R[0])])
    paint_row_tokens(img, 7, 1, [(1, R[0]), (1, R[5]), (1, R[4]), (1, R[3]), (1, R[0])])
    paint_row_tokens(img, 7, 26, [(1, R[0]), (1, R[4]), (1, R[3]), (1, R[2]), (1, R[0])])

    for y in range(8, 36):
        c_left = R[5] if y <= 13 else R[4]
        paint_row_tokens(img, y, 1, [(1, R[0]), (1, c_left), (1, R[3]), (1, R[2]), (1, R[0])])
        paint_row_tokens(img, y, 26, [(1, R[0]), (1, R[3]), (1, R[2]), (1, R[1]), (1, R[0])])

    # Subtle wood grain texture along timber prongs
    for gy in (16, 23, 30):
        px(img, 3, gy, R[2])
        px(img, 4, gy + 1, R[1])
    for gy in (18, 25, 32):
        px(img, 28, gy, R[1])

    # 4. Steel suspension crossbar and prong bracket plates
    draw.rectangle([2, 9, 4, 11], fill=ST[0])
    px(img, 2, 10, ST[4])
    px(img, 3, 10, ST[3])
    draw.rectangle([27, 9, 29, 11], fill=ST[0])
    px(img, 27, 10, ST[3])
    px(img, 28, 10, ST[2])

    hline(img, 9, 6, 25, ST[0])
    hline(img, 10, 6, 15, ST[4])
    hline(img, 10, 16, 25, ST[3])
    hline(img, 11, 6, 25, ST[0])

    # 5. Cloud-shaped bronze crown rising between the prongs
    hline(img, 2, 14, 17, B[0])
    paint_row_tokens(img, 3, 13, [(1, B[0]), (2, B[5]), (2, B[4]), (1, B[0])])
    paint_row_tokens(img, 4, 12, [(1, B[0]), (3, B[5]), (2, B[3]), (1, B[2]), (1, B[0])])
    paint_row_tokens(
        img, 5, 10, [(2, B[0]), (4, B[4]), (1, B[2]), (2, B[3]), (1, B[2]), (2, B[0])]
    )
    paint_row_tokens(
        img,
        6,
        9,
        [(1, B[0]), (2, B[5]), (1, B[2]), (5, B[3]), (1, B[1]), (2, B[3]), (1, B[2]), (1, B[0])],
    )
    paint_row_tokens(
        img,
        7,
        8,
        [
            (1, B[0]),
            (2, B[5]),
            (1, B[4]),
            (1, B[1]),
            (2, B[4]),
            (2, B[0]),
            (2, B[3]),
            (1, B[1]),
            (2, B[2]),
            (1, B[1]),
            (1, B[0]),
        ],
    )
    paint_row_tokens(
        img,
        8,
        8,
        [
            (1, B[0]),
            (1, B[4]),
            (2, B[3]),
            (2, B[4]),
            (1, B[0]),
            (2, None),
            (1, B[0]),
            (4, B[2]),
            (1, B[1]),
            (1, B[0]),
        ],
    )
    paint_row_tokens(
        img,
        9,
        8,
        [
            (1, B[0]),
            (3, B[4]),
            (2, B[3]),
            (1, B[0]),
            (2, ST[0]),
            (1, B[0]),
            (3, B[2]),
            (2, B[1]),
            (1, B[0]),
        ],
    )
    paint_row_tokens(
        img,
        10,
        9,
        [
            (1, B[0]),
            (3, B[3]),
            (1, B[2]),
            (1, B[0]),
            (2, ST[4]),
            (1, B[0]),
            (3, B[2]),
            (1, B[1]),
            (1, B[0]),
        ],
    )
    paint_row_tokens(
        img,
        11,
        10,
        [(1, B[0]), (3, B[3]), (1, B[0]), (2, ST[0]), (1, B[0]), (3, B[1]), (1, B[0])],
    )
    paint_row_tokens(img, 12, 11, [(1, B[0]), (3, B[3]), (2, B[2]), (3, B[1]), (1, B[0])])
    paint_row_tokens(img, 13, 11, [(1, B[0]), (3, B[4]), (3, B[3]), (2, B[2]), (1, B[0])])

    # 6. Squat bronze bell: 3/4 oval top shoulder plane (y=14..20)
    paint_row_tokens(img, 14, 10, [(2, B[0]), (8, B[1]), (2, B[0])])
    px(img, 12, 14, B[4])
    px(img, 19, 14, B[2])
    paint_row_tokens(img, 15, 9, [(1, B[0]), (4, B[5]), (4, B[4]), (3, B[3]), (1, B[2]), (1, B[0])])
    paint_row_tokens(img, 16, 8, [(1, B[0]), (5, B[5]), (5, B[4]), (3, B[3]), (1, B[2]), (1, B[0])])
    paint_row_tokens(img, 17, 8, [(1, B[0]), (4, B[5]), (5, B[4]), (3, B[3]), (2, B[2]), (1, B[0])])
    paint_row_tokens(img, 18, 8, [(1, B[0]), (3, B[4]), (5, B[4]), (3, B[3]), (3, B[2]), (1, B[0])])
    paint_row_tokens(img, 19, 8, [(1, B[0]), (6, B[5]), (4, B[4]), (3, B[3]), (1, B[1]), (1, B[0])])
    paint_row_tokens(
        img, 20, 8, [(1, B[0]), (4, B[2]), (5, B[2]), (2, MD[2]), (2, B[1]), (1, B[0])]
    )

    # Squat cylindrical bronze barrel with studs and curved 3/4 relief band (y=21..28)
    for y in range(21, 29):
        paint_row_tokens(
            img, y, 8, [(1, B[0]), (1, B[3]), (3, B[4]), (4, B[3]), (3, B[2]), (3, B[1]), (1, B[0])]
        )
    # Temple bell studs (chi) & subtle verdigris accents
    for sx in (11, 14):
        px(img, sx, 22, B[5])
        px(img, sx, 23, B[2])
    px(img, 18, 22, B[3])
    px(img, 18, 23, B[1])
    px(img, 20, 23, MD[2])
    px(img, 21, 27, MD[2])

    # Curved 3/4 decorative horizontal band
    paint_row_tokens(img, 25, 9, [(3, B[5])])
    paint_row_tokens(img, 25, 20, [(2, B[2]), (1, B[1])])
    paint_row_tokens(img, 26, 9, [(3, B[2]), (4, B[5]), (4, B[4]), (3, B[1])])
    paint_row_tokens(img, 27, 12, [(8, B[2])])

    # Flared bronze rim framing the dark mouth cavity and pale clapper (y=29..37)
    paint_row_tokens(img, 29, 8, [(1, B[0]), (5, B[5]), (4, B[4]), (3, B[3]), (2, B[2]), (1, B[0])])
    paint_row_tokens(
        img, 30, 7, [(1, B[0]), (5, B[5]), (4, B[4]), (3, B[3]), (3, B[2]), (1, B[1]), (1, B[0])]
    )
    paint_row_tokens(
        img, 31, 7, [(1, B[0]), (3, B[5]), (2, B[4]), (6, B[0]), (2, B[3]), (2, B[2]), (1, B[1]), (1, B[0])]
    )
    paint_row_tokens(
        img,
        32,
        7,
        [
            (1, B[0]),
            (2, B[4]),
            (1, B[3]),
            (1, B[0]),
            (2, DW[0]),
            (4, CR[0]),
            (2, DW[0]),
            (1, B[0]),
            (1, B[2]),
            (2, B[1]),
            (1, B[0]),
        ],
    )
    paint_row_tokens(
        img,
        33,
        7,
        [
            (1, B[0]),
            (2, B[3]),
            (1, B[0]),
            (2, DW[0]),
            (1, CR[0]),
            (2, CR[6]),
            (2, CR[4]),
            (1, CR[0]),
            (2, DW[0]),
            (1, B[0]),
            (2, B[1]),
            (1, B[0]),
        ],
    )
    paint_row_tokens(
        img,
        34,
        8,
        [
            (1, B[0]),
            (2, B[1]),
            (2, DW[0]),
            (1, CR[0]),
            (2, CR[6]),
            (1, CR[5]),
            (1, CR[3]),
            (1, CR[0]),
            (2, DW[0]),
            (2, B[1]),
            (1, B[0]),
        ],
    )
    paint_row_tokens(
        img,
        35,
        9,
        [(4, B[0]), (1, CR[0]), (2, CR[5]), (2, CR[3]), (1, CR[0]), (4, B[0])],
    )
    paint_row_tokens(img, 36, 13, [(1, CR[0]), (2, CR[4]), (2, CR[2]), (1, CR[0])])
    paint_row_tokens(img, 37, 14, [(4, CR[0])])

    return img


def draw_ginger_lily_basin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    P = PAL["pavement"]
    W = PAL["white"]
    G = PAL["glass"]
    T = PAL["teal"]

    # 1. Opaque ground contact shadow
    hline(img, 27, 6, 25, P[1])
    hline(img, 28, 4, 27, P[1])
    hline(img, 28, 7, 24, P[0])
    hline(img, 29, 5, 26, P[1])
    hline(img, 29, 8, 23, P[0])
    hline(img, 30, 9, 22, P[1])

    # 2. Back-center tall blue-green iris leaf arching behind basin
    hline(img, 1, 14, 18, T[0])
    paint_row_tokens(img, 2, 12, [(1, T[0]), (4, T[5]), (3, T[4]), (1, T[0])])
    paint_row_tokens(img, 3, 11, [(1, T[0]), (3, T[5]), (3, T[4]), (3, T[2]), (1, T[0])])
    paint_row_tokens(img, 4, 10, [(1, T[0]), (3, T[4]), (3, T[3]), (1, T[0]), (4, T[1]), (1, T[0])])
    paint_row_tokens(img, 5, 10, [(1, T[0]), (2, T[4]), (3, T[3]), (1, T[0])])
    paint_row_tokens(img, 5, 19, [(1, T[0]), (2, T[2]), (1, T[0])])
    paint_row_tokens(img, 6, 10, [(1, T[0]), (2, T[4]), (1, T[2]), (2, T[3]), (1, T[0])])
    px(img, 21, 6, T[0])
    paint_row_tokens(img, 7, 10, [(1, T[0]), (2, T[4]), (1, T[2]), (2, T[3]), (1, T[0])])
    paint_row_tokens(img, 8, 11, [(1, T[0]), (2, T[4]), (1, T[2]), (2, T[3]), (1, T[0])])
    paint_row_tokens(img, 9, 11, [(1, T[0]), (2, T[3]), (1, T[1]), (2, T[2]), (1, T[0])])
    for y in (10, 11):
        paint_row_tokens(img, y, 12, [(1, T[0]), (4, T[2]), (1, T[0])])

    # 3. White stone basin in strict 3/4 top-down view (y=10..29, x=5..26)
    basin_bounds = {
        10: (11, 20),
        11: (8, 23),
        12: (7, 24),
        13: (6, 25),
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (6, 25),
        22: (6, 25),
        23: (7, 24),
        24: (7, 24),
        25: (8, 23),
        26: (8, 23),
        27: (8, 23),
        28: (9, 22),
        29: (11, 20),
    }

    # Fill outer outline of stone basin with white[0]
    for y, (x1, x2) in basin_bounds.items():
        hline(img, y, x1, x2, W[0])

    # Shade front/side carved white granite body (y=16..28)
    for y in range(16, 29):
        x1, x2 = basin_bounds[y]
        for x in range(x1 + 1, x2):
            if y == 28:
                col = W[3] if x <= 14 else (W[2] if x <= 18 else W[1])
            elif y == 25:
                # Chiseled neck groove above foot ring
                col = W[3] if x <= 12 else (W[2] if x <= 18 else W[1])
            elif y == 26:
                # Lit bevel of lower stone foot ring
                col = W[5] if x <= 13 else (W[4] if x <= 18 else W[2])
            else:
                if x <= 10:
                    col = W[6] if (y <= 19 and x <= 8) else W[5]
                elif x <= 15:
                    col = W[4]
                elif x <= 19:
                    col = W[3]
                elif x <= 22:
                    col = W[2]
                else:
                    col = W[1]
            px(img, x, y, col)

    # Subtle granite chisel texture flecks on stone front
    px(img, 9, 22, W[4])
    px(img, 10, 23, W[3])
    px(img, 20, 22, W[1])
    px(img, 21, 20, W[1])

    # Top chiseled stone rim plane (y=11..20)
    rim_bounds = {
        11: (9, 22),
        12: (8, 23),
        13: (7, 24),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (7, 24),
        20: (9, 22),
    }
    for y, (rx1, rx2) in rim_bounds.items():
        for x in range(rx1, rx2 + 1):
            if x <= 14 and y <= 18:
                col = W[6]
            elif x <= 19:
                col = W[5]
            else:
                col = W[4]
            px(img, x, y, col)
    # Crisp bottom outline of front rim overhang at y=20..21
    hline(img, 20, 7, 8, W[3])
    hline(img, 20, 23, 24, W[2])
    hline(img, 21, 9, 12, W[3])
    hline(img, 21, 19, 22, W[2])

    # Oval water surface and 1px inner stone basin drop wall (y=12..19, x=8..23)
    water_bounds = {
        12: (11, 20),
        13: (9, 22),
        14: (8, 23),
        15: (8, 23),
        16: (8, 23),
        17: (8, 23),
        18: (9, 22),
        19: (11, 20),
    }
    for y, (wx1, wx2) in water_bounds.items():
        for x in range(wx1, wx2 + 1):
            if y == 12:
                col = W[2] if x <= 15 else W[1]
            elif y == 13 and (x <= 10 or x >= 21):
                col = W[2] if x <= 10 else W[1]
            elif y == 13:
                col = G[2] if x <= 16 else G[1]
            elif y == 14:
                col = G[3] if x <= 17 else G[2]
            elif y in (15, 16):
                col = G[4]
            elif y == 17:
                col = G[5] if x >= 11 else G[4]
            else:
                col = G[5]
            px(img, x, y, col)

    # Water surface glints and oval ripples
    hline(img, 15, 11, 15, G[6])
    px(img, 10, 16, G[6])
    hline(img, 17, 16, 19, G[6])
    hline(img, 18, 12, 15, G[6])

    # 4. Deep pouring notch carved into the front stone rim (x=13..18, y=18..25)
    for y in range(19, 25):
        px(img, 13, y, W[0])
        px(img, 18, y, W[0])
    for y in range(19, 24):
        # Left inner notch wall faces right (shaded)
        px(img, 14, y, W[1])
        # Right inner notch wall faces top-left light (brightly lit)
        px(img, 17, y, W[6] if y <= 22 else W[5])
    px(img, 14, 24, W[0])
    px(img, 17, 24, W[0])
    hline(img, 25, 14, 17, W[0])

    # Clear temple water reaching into and glistening down the deep front pouring notch
    hline(img, 18, 14, 17, G[5])
    hline(img, 19, 15, 16, G[5])
    px(img, 15, 20, G[4])
    px(img, 16, 20, G[6])
    px(img, 15, 21, G[5])
    px(img, 16, 21, G[4])
    px(img, 15, 22, G[3])
    px(img, 16, 22, G[5])
    px(img, 15, 23, W[2])
    px(img, 16, 23, G[5])
    px(img, 15, 24, W[3])
    px(img, 16, 24, W[5])

    # 5. Left & right tall blue-green iris leaves curling around the basin sides
    # Left leaf (x=1..10, y=2..27)
    hline(img, 2, 4, 8, T[0])
    paint_row_tokens(img, 3, 3, [(1, T[0]), (3, T[5]), (2, T[4]), (1, T[0])])
    paint_row_tokens(img, 4, 2, [(1, T[0]), (3, T[5]), (1, T[4]), (1, T[0]), (2, T[2]), (1, T[0])])
    paint_row_tokens(img, 5, 2, [(1, T[0]), (2, T[5]), (1, T[3]), (1, T[0])])
    paint_row_tokens(img, 5, 8, [(1, T[0]), (1, T[1]), (1, T[0])])
    paint_row_tokens(img, 6, 1, [(1, T[0]), (2, T[5]), (2, T[3]), (1, T[0])])
    px(img, 9, 6, T[0])
    for y in range(7, 10):
        paint_row_tokens(img, y, 1, [(1, T[0]), (2, T[4]), (1, T[2]), (1, T[3]), (1, T[0])])
    for y in range(10, 19):
        c_hi = T[5] if y <= 13 else T[4]
        paint_row_tokens(img, y, 1, [(1, T[0]), (1, c_hi), (1, T[3]), (1, T[2]), (1, T[0])])
    for y in range(19, 23):
        paint_row_tokens(img, y, 2, [(1, T[0]), (1, T[4]), (1, T[3]), (1, T[2]), (1, T[0])])
    for y in range(23, 26):
        paint_row_tokens(img, y, 3, [(1, T[0]), (1, T[3]), (2, T[2]), (1, T[0])])
    paint_row_tokens(img, 26, 4, [(1, T[0]), (3, T[1]), (1, T[0])])
    hline(img, 27, 5, 8, T[0])

    # Right leaf (x=22..30, y=3..27)
    hline(img, 3, 24, 27, T[0])
    paint_row_tokens(img, 4, 23, [(1, T[0]), (3, T[4]), (1, T[3]), (1, T[0])])
    paint_row_tokens(img, 5, 22, [(1, T[0]), (2, T[4]), (1, T[0]), (3, T[3]), (1, T[0])])
    paint_row_tokens(img, 6, 22, [(1, T[0]), (1, T[2]), (1, T[0])])
    paint_row_tokens(img, 6, 26, [(1, T[0]), (2, T[3]), (1, T[2]), (1, T[0])])
    px(img, 22, 7, T[0])
    for y in range(7, 12):
        paint_row_tokens(img, y, 26, [(1, T[0]), (1, T[4]), (1, T[3]), (1, T[2]), (1, T[0])])
    for y in range(12, 19):
        paint_row_tokens(img, y, 26, [(1, T[0]), (1, T[3]), (1, T[2]), (1, T[1]), (1, T[0])])
    for y in range(19, 23):
        paint_row_tokens(img, y, 25, [(1, T[0]), (1, T[3]), (1, T[2]), (1, T[1]), (1, T[0])])
    for y in range(23, 26):
        paint_row_tokens(img, y, 24, [(1, T[0]), (1, T[2]), (2, T[1]), (1, T[0])])
    paint_row_tokens(img, 26, 23, [(1, T[0]), (3, T[1]), (1, T[0])])
    hline(img, 27, 23, 26, T[0])

    return img


def draw_crown_pumpkin_offering():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    P = PAL["pavement"]
    R = PAL["red"]
    F = PAL["foliage"]
    S = PAL["straw"]
    OR = PAL["orange"]
    YL = PAL["yellow"]
    CR = PAL["cream"]

    # 1. Opaque ground contact shadow
    hline(img, 28, 6, 25, P[1])
    hline(img, 28, 9, 22, P[0])
    hline(img, 29, 6, 25, P[1])
    hline(img, 29, 8, 23, P[0])
    hline(img, 30, 8, 23, P[1])

    # 2. Vermilion pedestal tray (takatsuki) - flared foot, stem, and wide dish
    # Flared pedestal foot (y=25..29)
    hline(img, 25, 11, 20, R[0])
    paint_row_tokens(img, 26, 9, [(1, R[0]), (4, R[4]), (4, R[3]), (4, R[2]), (1, R[0])])
    paint_row_tokens(img, 27, 8, [(1, R[0]), (4, R[5]), (4, R[4]), (3, R[3]), (3, R[1]), (1, R[0])])
    paint_row_tokens(img, 28, 8, [(1, R[0]), (4, R[3]), (5, R[2]), (5, R[1]), (1, R[0])])
    hline(img, 29, 9, 22, R[0])

    # Central pedestal stem (y=23..25)
    paint_row_tokens(img, 23, 12, [(1, R[0]), (2, R[2]), (2, R[1]), (2, R[1]), (1, R[0])])
    for y in (24, 25):
        paint_row_tokens(img, y, 12, [(1, R[0]), (1, R[3]), (1, R[4]), (2, R[2]), (2, R[1]), (1, R[0])])

    # Wide vermilion tray dish in 3/4 top-down view (y=14..23, x=2..29)
    tray_bounds = {
        14: (9, 22),
        15: (6, 25),
        16: (4, 27),
        17: (3, 28),
        18: (2, 29),
        19: (2, 29),
        20: (3, 28),
        21: (4, 27),
        22: (6, 25),
        23: (9, 22),
    }
    for y, (tx1, tx2) in tray_bounds.items():
        hline(img, y, tx1, tx2, R[0])
        for x in range(tx1 + 1, tx2):
            if y <= 19:
                # Top interior plane & upturned side wings of tray
                if 6 <= x <= 25 and y >= 17:
                    col = R[1]
                elif x <= 7:
                    col = R[5] if x <= tx1 + 2 else R[4]
                elif x >= 24:
                    col = R[2] if x >= tx2 - 2 else R[3]
                else:
                    col = R[3]
            elif y == 20:
                # Front inner cast shadow + bright upturned front rim lip
                if 8 <= x <= 23:
                    col = R[1]
                elif x < 8:
                    col = R[5]
                else:
                    col = R[2]
            elif y == 21:
                # Glossy front rim highlight
                col = R[5] if x <= 14 else (R[4] if x <= 20 else R[2])
            elif y == 22:
                # Tray underside front bevel
                col = R[3] if x <= 13 else (R[2] if x <= 19 else R[1])
            else:
                col = R[0]
            if y < 23:
                px(img, x, y, col)

    # 3. Deep green squash (ribbed kabocha / crown pumpkin, x=5..26, y=6..20)
    squash_bounds = {
        6: (10, 21),
        7: (8, 23),
        8: (7, 24),
        9: (6, 25),
        10: (5, 26),
        11: (5, 26),
        12: (5, 26),
        13: (5, 26),
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (5, 26),
        18: (6, 25),
        19: (7, 24),
        20: (9, 22),
    }
    for y, (sx1, sx2) in squash_bounds.items():
        hline(img, y, sx1, sx2, F[0])

    # Scalloped back rib dip behind stem pit
    hline(img, 6, 14, 17, (0, 0, 0, 0))
    hline(img, 7, 14, 17, F[0])

    # Fill deep green squash volume with 3/4 top plane lighting (top-left light)
    for y in range(7, 20):
        sx1, sx2 = squash_bounds[y]
        for x in range(sx1 + 1, sx2):
            if y == 7 and 14 <= x <= 17:
                continue
            # Distance from top-left highlight zone (9.5, 10.0)
            dx = (x - 9.5) / 8.0
            dy = (y - 10.0) / 6.5
            d = math.hypot(dx, dy)
            if d < 0.42:
                col = F[4]
            elif d < 0.95:
                col = F[3]
            elif d < 1.55:
                col = F[2]
            else:
                col = F[1]
            if y >= 18 and col in (F[3], F[4]):
                col = F[2]
            if y == 19 and x >= 16:
                col = F[1]
            px(img, x, y, col)

    # Specular sheen on top-left squash lobe
    px(img, 8, 9, F[5])
    px(img, 9, 9, F[5])
    px(img, 8, 10, F[5])

    # Radial pumpkin rib creases across 3/4 top plane and front/side lobes
    hline(img, 8, 13, 18, F[1])
    hline(img, 9, 13, 18, F[1])
    # Mid-left horizontal rib groove
    for rx, ry in [(6, 11), (7, 11), (8, 10), (9, 10), (10, 9), (11, 9), (12, 9)]:
        px(img, rx, ry, F[1])
    # Front-left lobe rib groove
    for rx, ry in [(12, 10), (11, 11), (10, 12), (9, 13), (9, 14), (8, 15), (8, 16), (8, 17), (9, 18)]:
        px(img, rx, ry, F[1])
    # Back-left groove
    px(img, 11, 7, F[1])
    px(img, 12, 8, F[1])
    # Back-right groove
    px(img, 20, 7, F[1])
    px(img, 19, 8, F[1])
    # Mid-right horizontal rib groove
    for rx, ry in [(19, 9), (20, 9), (21, 10), (22, 10), (23, 11), (24, 11), (25, 11)]:
        px(img, rx, ry, F[1])
    # Front-right lobe rib groove
    for rx, ry in [(20, 10), (21, 11), (22, 12), (22, 13), (23, 14), (23, 15), (23, 16), (23, 17), (22, 18)]:
        px(img, rx, ry, F[1])

    # Re-brighten lobe crests adjacent to rib grooves for crisp 1x volume
    for rx, ry in [(10, 11), (11, 10), (7, 13), (7, 14), (10, 15), (10, 16)]:
        px(img, rx, ry, F[4] if ry <= 13 else F[3])
    for rx, ry in [(20, 11), (21, 14), (21, 15)]:
        px(img, rx, ry, F[2])

    # 4. Thick golden wedge cut from the front (x=11..21, y=10..20)
    # Crisp dark-green rind skin border around the cut
    vline(img, 11, 11, 19, F[0])
    vline(img, 21, 11, 19, F[0])
    hline(img, 10, 12, 13, F[0])
    hline(img, 10, 18, 20, F[0])

    # Top-plane V-cut showing thick golden flesh cross-section
    paint_row_tokens(img, 10, 14, [(4, YL[4])])
    paint_row_tokens(img, 11, 12, [(3, YL[5]), (2, OR[3]), (4, YL[5])])
    paint_row_tokens(img, 12, 12, [(3, YL[4]), (2, OR[2]), (4, YL[5])])

    # Vertical front cut walls (3px left golden wall, 2px seed core, 4px sunlit right golden wall)
    for y in range(13, 19):
        # Left thick golden flesh wall (facing front-right)
        px(img, 12, y, YL[4])
        px(img, 13, y, OR[4])
        px(img, 14, y, OR[3])
        # Central fibrous seed cavity
        px(img, 15, y, OR[2] if y % 2 == 1 else OR[3])
        px(img, 16, y, OR[3] if y % 2 == 1 else OR[2])
        # Right thick golden flesh wall (facing front-left into top-left light)
        px(img, 17, y, YL[5])
        px(img, 18, y, YL[4])
        px(img, 19, y, YL[4])
        px(img, 20, y, YL[3])

    # Plump pale seeds inside central cavity
    px(img, 15, 14, CR[5])
    px(img, 16, 16, CR[5])
    px(img, 15, 18, CR[5])

    # Solid lower golden flesh join & dark golden-brown bottom outline resting on tray
    paint_row_tokens(img, 19, 12, [(3, OR[3]), (2, YL[3]), (3, YL[4]), (1, YL[3])])
    hline(img, 20, 12, 20, YL[0])

    # 5. Hooked woody stem rising from crown depression (x=13..21, y=1..9)
    hline(img, 1, 16, 19, S[0])
    paint_row_tokens(img, 2, 15, [(1, S[0]), (3, S[4]), (1, S[3]), (1, S[0])])
    paint_row_tokens(img, 3, 14, [(1, S[0]), (2, S[4]), (1, S[3]), (1, S[1]), (2, S[3]), (1, S[0])])
    paint_row_tokens(img, 4, 14, [(1, S[0]), (1, S[4]), (1, S[2]), (3, S[0]), (1, S[2]), (1, S[0])])
    paint_row_tokens(img, 5, 14, [(1, S[0]), (1, S[4]), (1, S[2]), (1, S[0])])
    px(img, 20, 5, S[0])
    paint_row_tokens(img, 6, 14, [(1, S[0]), (1, S[3]), (1, S[2]), (1, S[0])])
    paint_row_tokens(img, 7, 13, [(1, S[0]), (2, S[3]), (1, S[2]), (1, S[1]), (1, S[0])])
    paint_row_tokens(img, 8, 13, [(1, S[0]), (1, S[3]), (2, S[2]), (1, S[1]), (1, S[0])])
    hline(img, 9, 14, 17, S[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-rain-cloud-bell", (32, 48), draw_rain_cloud_bell()),
        ("fa-temple-ginger-lily-basin", (32, 32), draw_ginger_lily_basin()),
        ("fa-temple-crown-pumpkin-offering", (32, 32), draw_crown_pumpkin_offering()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()