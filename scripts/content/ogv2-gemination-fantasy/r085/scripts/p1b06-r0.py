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


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for shades in PALETTE.values() for c in shades}


def put(img, x, y, hex_col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), hex_to_rgba(hex_col))


def hline(img, x0, x1, y, hex_col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, hex_col)


def vline(img, x, y0, y1, hex_col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, hex_col)


def rect(img, x0, y0, x1, y1, hex_col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=hex_to_rgba(hex_col))


def ellipse_set(w, h, cx, cy, rx, ry):
    pts = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def boundary_of(pts):
    b = set()
    for x, y in pts:
        if (
            (x - 1, y) not in pts
            or (x + 1, y) not in pts
            or (x, y - 1) not in pts
            or (x, y + 1) not in pts
        ):
            b.add((x, y))
    return b


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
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
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_basalt_map_weights():
    """32x16: A giant stone mitten pins one corner of a folded ochre map to the floor,
    its blunt thumb sticking sideways and two curled paper corners rising behind it."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    Y = PALETTE["yellow"]
    A = PALETTE["asphalt"]
    B = PALETTE["brick"]
    INK = PALETTE["ink"]
    PAV = PALETTE["pavement"]

    # 1. Ground contact shadow
    hline(img, 5, 15, 15, INK[0])
    hline(img, 16, 26, 15, PAV[0])
    hline(img, 3, 4, 14, PAV[0])
    put(img, 27, 14, PAV[0])

    # 2. Folded ochre map base lying on floor
    # Left corner peeking out from under the basalt mitten
    hline(img, 2, 4, 8, Y[0])
    put(img, 2, 9, Y[0])
    hline(img, 3, 5, 9, Y[5])
    put(img, 2, 10, Y[0])
    put(img, 3, 10, Y[5])
    hline(img, 4, 6, 10, Y[4])
    put(img, 2, 11, Y[0])
    hline(img, 3, 6, 11, Y[4])

    # Main ochre map sheet across center and right (y: 6..14, x: 3..29)
    hline(img, 15, 28, 6, Y[0])
    for y in range(7, 12):
        hline(img, 14, 28, y, Y[4])
        put(img, 29, y, Y[0])

    # Diagonal map fold plane on right half (tilted slightly away from top-left light)
    for y in range(7, 12):
        fold_x = 24 - (y - 7)
        put(img, fold_x - 1, y, Y[5])
        hline(img, fold_x, 28, y, Y[3])
        put(img, 28, y, Y[2])
        put(img, 29, y, Y[0])

    # Front top edge & folded multi-layer map thickness (y: 12..14)
    put(img, 3, 12, Y[0])
    hline(img, 4, 21, 12, Y[4])
    hline(img, 22, 27, 12, Y[3])
    put(img, 28, 12, Y[2])
    put(img, 29, 12, Y[0])

    # Folded paper front face (2 layers visible at y=13, bottom outline y=14)
    put(img, 3, 13, Y[0])
    for x in range(4, 28):
        put(img, x, 13, Y[2] if x % 5 != 0 else Y[1])
    hline(img, 18, 25, 13, Y[1])  # inner fold shadow seam
    put(img, 22, 13, Y[3])
    put(img, 28, 13, Y[0])
    hline(img, 4, 27, 14, Y[0])

    # Faint map ink markings (route dots, coastline, X mark)
    put(img, 17, 7, Y[2])
    put(img, 18, 8, Y[2])
    put(img, 22, 11, B[3])
    put(img, 23, 10, B[3])
    put(img, 25, 9, B[3])
    put(img, 26, 8, B[2])
    put(img, 27, 9, B[2])

    # 3. Two curled paper corners rising behind the mitten and thumb
    # Curl 1: Back-center curl rising behind the thumb (x: 14..21, y: 1..6)
    hline(img, 16, 19, 1, Y[0])
    put(img, 15, 2, Y[0])
    hline(img, 16, 19, 2, Y[5])
    put(img, 20, 2, Y[0])

    put(img, 14, 3, Y[0])
    put(img, 15, 3, Y[5])
    hline(img, 16, 18, 3, Y[4])
    put(img, 19, 3, Y[3])
    put(img, 20, 3, Y[0])

    put(img, 14, 4, Y[0])
    put(img, 15, 4, Y[2])
    hline(img, 16, 18, 4, Y[1])  # dark hollow underside of paper curl
    put(img, 19, 4, Y[3])
    put(img, 20, 4, Y[0])

    put(img, 15, 5, Y[0])
    hline(img, 16, 18, 5, Y[2])
    hline(img, 19, 20, 5, Y[3])
    put(img, 21, 5, Y[0])

    hline(img, 16, 20, 6, Y[3])
    put(img, 21, 6, Y[0])

    # Curl 2: Back-right corner curling upward and inward (x: 22..30, y: 1..7)
    hline(img, 24, 28, 1, Y[0])
    put(img, 23, 2, Y[0])
    hline(img, 24, 27, 2, Y[5])
    put(img, 28, 2, Y[4])
    put(img, 29, 2, Y[0])

    put(img, 22, 3, Y[0])
    put(img, 23, 3, Y[5])
    hline(img, 24, 26, 3, Y[1])  # hollow curl interior
    hline(img, 27, 28, 3, Y[4])
    put(img, 29, 3, Y[3])
    put(img, 30, 3, Y[0])

    put(img, 22, 4, Y[0])
    put(img, 23, 4, Y[2])
    put(img, 24, 4, Y[0])  # curled corner tip lip
    hline(img, 25, 26, 4, Y[1])
    hline(img, 27, 28, 4, Y[4])
    put(img, 29, 4, Y[3])
    put(img, 30, 4, Y[0])

    put(img, 23, 5, Y[0])
    hline(img, 24, 25, 5, Y[2])
    hline(img, 26, 28, 5, Y[4])
    put(img, 29, 5, Y[3])
    put(img, 30, 5, Y[0])

    hline(img, 24, 27, 6, Y[4])
    hline(img, 28, 29, 6, Y[3])
    put(img, 30, 6, Y[0])

    # 4. Cast shadow from giant basalt mitten & thumb onto the ochre map
    hline(img, 5, 6, 12, Y[1])
    hline(img, 13, 22, 12, Y[1])
    hline(img, 16, 22, 11, Y[1])
    put(img, 22, 10, Y[2])

    # 5. Giant basalt stone mitten (x: 4..15, y: 1..13) + blunt sideways thumb (x: 15..21, y: 7..11)
    # Chunky stone wrist cuff at upper-left (y: 1..4)
    hline(img, 6, 11, 1, A[0])
    put(img, 5, 2, A[0])
    hline(img, 6, 9, 2, A[5])
    hline(img, 10, 11, 2, A[4])
    put(img, 12, 2, A[0])

    put(img, 4, 3, A[0])
    put(img, 5, 3, A[5])
    hline(img, 6, 10, 3, A[4])
    hline(img, 11, 12, 3, A[3])
    put(img, 13, 3, A[0])

    put(img, 4, 4, A[0])
    put(img, 5, 4, A[3])
    hline(img, 6, 11, 4, A[2])  # carved wrist furrow
    put(img, 12, 4, A[3])
    put(img, 13, 4, A[0])

    # Broad rounded mitten top plane (y: 5..8)
    put(img, 4, 5, A[0])
    hline(img, 5, 8, 5, A[5])
    hline(img, 9, 12, 5, A[4])
    put(img, 13, 5, A[3])
    put(img, 14, 5, A[0])

    put(img, 4, 6, A[0])
    hline(img, 5, 8, 6, A[5])
    put(img, 8, 6, A[3])  # basalt chisel pit
    hline(img, 9, 13, 6, A[4])
    put(img, 14, 6, A[3])
    put(img, 15, 6, A[0])

    put(img, 4, 7, A[0])
    hline(img, 5, 11, 7, A[4])
    hline(img, 12, 14, 7, A[3])
    put(img, 15, 7, A[1])  # thumb joint crease

    put(img, 4, 8, A[0])
    hline(img, 5, 10, 8, A[4])
    hline(img, 11, 13, 8, A[3])
    put(img, 14, 8, A[2])

    # Thick 3/4 vertical front face of the basalt mitten (y: 9..13)
    put(img, 4, 9, A[0])
    hline(img, 5, 8, 9, A[3])
    hline(img, 9, 12, 9, A[2])
    hline(img, 13, 14, 9, A[1])

    put(img, 4, 10, A[0])
    hline(img, 5, 7, 10, A[2])
    put(img, 8, 10, A[1])  # stone crack
    hline(img, 9, 11, 10, A[2])
    hline(img, 12, 14, 10, A[1])
    put(img, 15, 10, A[0])

    put(img, 5, 11, A[0])
    hline(img, 6, 9, 11, A[2])
    hline(img, 10, 13, 11, A[1])
    put(img, 14, 11, A[0])

    put(img, 6, 12, A[0])
    hline(img, 7, 12, 12, A[1])
    put(img, 13, 12, A[0])

    hline(img, 7, 12, 13, A[0])

    # Blunt stone thumb sticking sideways to the right (x: 15..21, y: 7..11)
    hline(img, 16, 19, 7, A[0])
    put(img, 15, 8, A[2])
    hline(img, 16, 17, 8, A[5])
    hline(img, 18, 19, 8, A[4])
    put(img, 20, 8, A[3])
    put(img, 21, 8, A[0])

    put(img, 15, 9, A[1])
    hline(img, 16, 18, 9, A[4])
    put(img, 19, 9, A[3])
    put(img, 20, 9, A[2])
    put(img, 21, 9, A[0])

    put(img, 15, 10, A[0])
    hline(img, 16, 18, 10, A[2])
    hline(img, 19, 20, 10, A[1])
    put(img, 21, 10, A[0])

    hline(img, 16, 20, 11, A[0])

    return img


def draw_iron_kettle_backpack():
    """32x32: A soot-black kettle serves as a backpack with a broad open mouth,
    a tan bedroll across the top rear and two stiff leather straps bowed out in front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    K = PALETTE["kuro"]
    C = PALETTE["cream"]
    W = PALETTE["wood"]
    Y = PALETTE["yellow"]
    INK = PALETTE["ink"]
    PAV = PALETTE["pavement"]

    # 1. Ground contact shadow
    hline(img, 10, 21, 30, INK[0])
    hline(img, 8, 23, 29, INK[0])
    put(img, 7, 29, PAV[0])
    put(img, 24, 29, PAV[0])
    hline(img, 8, 23, 28, INK[0])

    # 2. Tan bedroll strapped horizontally across the top rear (x: 5..26, y: 2..8)
    hline(img, 7, 24, 2, C[0])
    for y in range(3, 8):
        x0 = 5 if 4 <= y <= 6 else 6
        x1 = 26 if 4 <= y <= 6 else 25
        put(img, x0, y, C[0])
        put(img, x1, y, C[0])
        for x in range(x0 + 1, x1):
            if y == 3:
                col = C[5] if x < 20 else C[4]
            elif y == 4:
                col = C[5] if x < 17 else (C[4] if x < 23 else C[3])
            elif y == 5:
                col = C[4] if x < 21 else C[3]
            elif y == 6:
                col = C[3] if x < 20 else C[2]
            else:
                col = C[2] if x < 19 else C[1]
            put(img, x, y, col)
    hline(img, 7, 24, 8, C[0])

    # Rolled spiral detail on left end of bedroll (x: 6..9, y: 3..7)
    put(img, 9, 4, C[2])
    put(img, 9, 5, C[2])
    put(img, 9, 6, C[1])
    put(img, 7, 4, C[1])
    put(img, 7, 5, C[1])
    put(img, 8, 6, C[1])
    put(img, 6, 5, C[4])
    put(img, 7, 3, C[5])
    put(img, 8, 4, C[5])

    # Two narrow leather cinch straps around the bedroll
    for sx in (12, 20):
        put(img, sx, 2, W[0])
        put(img, sx, 3, W[5])
        put(img, sx, 4, W[4])
        put(img, sx, 5, W[3])
        put(img, sx, 6, W[2])
        put(img, sx, 7, W[1])
        put(img, sx - 1, 3, C[3])
        put(img, sx + 1, 3, C[3])

    # 3. Curved iron kettle spout on left (x: 1..6, y: 12..20)
    hline(img, 2, 3, 12, K[0])
    put(img, 1, 13, K[0])
    put(img, 2, 13, K[5])
    put(img, 3, 13, K[0])  # spout opening
    put(img, 4, 13, K[0])

    put(img, 1, 14, K[0])
    put(img, 2, 14, K[4])
    put(img, 3, 14, K[3])
    put(img, 4, 14, K[0])

    put(img, 2, 15, K[0])
    put(img, 3, 15, K[4])
    put(img, 4, 15, K[2])
    put(img, 5, 15, K[0])

    put(img, 2, 16, K[0])
    put(img, 3, 16, K[4])
    put(img, 4, 16, K[3])
    put(img, 5, 16, K[2])

    put(img, 3, 17, K[0])
    put(img, 4, 17, K[3])
    put(img, 5, 17, K[2])

    put(img, 3, 18, K[0])
    put(img, 4, 18, K[2])
    put(img, 5, 18, K[1])

    put(img, 4, 19, K[0])
    put(img, 5, 19, K[1])
    put(img, 4, 20, K[0])

    # 4. Forged iron bail-lug ring on right shoulder (x: 26..29, y: 14..18)
    hline(img, 26, 28, 14, K[0])
    put(img, 26, 15, K[3])
    hline(img, 27, 28, 15, K[4])
    put(img, 29, 15, K[0])
    put(img, 26, 16, K[2])
    put(img, 27, 16, K[0])  # ring hole
    put(img, 28, 16, K[2])
    put(img, 29, 16, K[0])
    hline(img, 26, 28, 17, K[1])
    put(img, 29, 17, K[0])
    hline(img, 26, 28, 18, K[0])

    # 5. Bulbous soot-black kettle belly (y: 11..28)
    belly_spans = {
        11: (7, 24),
        12: (7, 24),
        13: (6, 25),
        14: (6, 25),
        15: (5, 26),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (5, 26),
        22: (5, 26),
        23: (6, 25),
        24: (6, 25),
        25: (7, 24),
        26: (8, 23),
        27: (9, 22),
        28: (11, 20),
    }
    belly_pts = set()
    for y, (x0, x1) in belly_spans.items():
        for x in range(x0, x1 + 1):
            belly_pts.add((x, y))
    belly_border = boundary_of(belly_pts)

    for x, y in belly_pts:
        if (x, y) in belly_border and y >= 13:
            put(img, x, y, K[0])
            continue
        dist = math.hypot((x - 10.0) / 1.1, (y - 16.5) / 1.0)
        if dist < 2.2:
            col = K[5]
        elif dist < 4.2:
            col = K[4]
        elif dist < 7.2 and y < 23:
            col = K[3]
        elif dist < 11.5 and y < 24 and x < 23:
            col = K[2]
        elif y < 26 and x < 24:
            col = K[1]
        else:
            # Heavy campfire soot crust at lower-right and base
            col = K[0] if (x + y) % 2 == 0 and y >= 26 else K[1]
        put(img, x, y, col)

    # Spout weld shadow on left belly
    put(img, 6, 17, K[1])
    put(img, 6, 18, K[1])
    put(img, 5, 19, K[0])

    # 6. Broad open mouth & thick rolled iron rim in 3/4 top-down view (y: 7..14, x: 7..24)
    rim_pts = ellipse_set(32, 32, 15.5, 10.6, 8.6, 3.8)
    mouth_pts = ellipse_set(32, 32, 15.5, 10.3, 6.4, 2.2)
    rim_border = boundary_of(rim_pts)
    mouth_border = boundary_of(mouth_pts)

    for x, y in rim_pts - mouth_pts:
        if (x, y) in rim_border:
            put(img, x, y, K[0])
        elif y <= 9 and x < 18:
            put(img, x, y, K[5])
        elif x < 12:
            put(img, x, y, K[6] if (x, y) in ((8, 11), (9, 12)) else K[5])
        elif x < 19:
            put(img, x, y, K[4])
        else:
            put(img, x, y, K[3] if y < 12 else K[2])

    for x, y in mouth_pts:
        if (x, y) in mouth_border and y <= 9:
            put(img, x, y, K[0])
        else:
            # Deep soot-black hollow interior with subtle light on far inner right wall
            if x >= 19 and 9 <= y <= 11:
                put(img, x, y, K[2])
            elif x >= 15 and 9 <= y <= 11:
                put(img, x, y, K[1])
            else:
                put(img, x, y, K[0])

    # Under-rim shadow collar across kettle neck
    for x in range(8, 24):
        if (x, 14) not in rim_pts and (x, 13) in rim_pts:
            put(img, x, 14, K[0])
        elif (x, 15) not in rim_pts and (x, 14) in rim_pts:
            put(img, x, 15, K[1] if x < 15 else K[0])

    # 7. Two stiff leather straps bowed out in front (left and right arches)
    # Drop shadows cast onto the kettle belly behind the bowed arches
    for y in range(17, 26):
        put(img, 12, y, K[0])
        if 18 <= y <= 23:
            put(img, 13, y, K[0])
        put(img, 24, y, K[0])

    # Left stiff strap: anchored at x=10..12, y=14, bows outward/left to x=8..11 at y=18..22, returns to x=10..12 at y=27..28
    left_arch = {
        14: (10, 12),
        15: (9, 12),
        16: (9, 11),
        17: (8, 11),
        18: (8, 11),
        19: (7, 10),
        20: (7, 10),
        21: (7, 10),
        22: (8, 11),
        23: (8, 11),
        24: (8, 11),
        25: (9, 12),
        26: (9, 12),
        27: (10, 12),
        28: (10, 12),
    }
    for y, (x0, x1) in left_arch.items():
        put(img, x0, y, W[0])
        put(img, x1, y, W[0])
        if y == 14:
            put(img, x0 + 1, y, W[0])
        elif y == 15:
            put(img, 10, y, W[4])
            put(img, 11, y, Y[4])  # brass anchor rivet
        elif y in (16, 17, 18):
            # Upward-facing bowed leather slope catches top-left light
            put(img, x0 + 1, y, W[6])
            if x0 + 2 < x1:
                put(img, x0 + 2, y, W[5])
        elif y in (19, 20, 21):
            # Apex of forward bow + side leather thickness
            put(img, x0 + 1, y, W[5])
            put(img, x0 + 2, y, W[3])
        elif y in (22, 23):
            # Brass buckle on lower curve
            put(img, x0 + 1, y, Y[4] if y == 22 else Y[3])
            put(img, x0 + 2, y, W[4] if y == 22 else Y[2])
        elif y in (24, 25):
            put(img, x0 + 1, y, W[3])
            put(img, x0 + 2, y, W[2])
        elif y in (26, 27):
            put(img, x0 + 1, y, W[2] if y == 26 else W[1])
            if x0 + 2 < x1:
                put(img, x0 + 2, y, W[1])
        else:
            put(img, x0 + 1, y, W[0])

    # Right stiff strap: anchored at x=19..21, y=14, bows outward/right to x=21..24 at y=19..21, returns to x=19..21 at y=27..28
    right_arch = {
        14: (19, 21),
        15: (19, 22),
        16: (20, 22),
        17: (20, 23),
        18: (20, 23),
        19: (21, 24),
        20: (21, 24),
        21: (21, 24),
        22: (20, 23),
        23: (20, 23),
        24: (20, 23),
        25: (19, 22),
        26: (19, 22),
        27: (19, 21),
        28: (19, 21),
    }
    for y, (x0, x1) in right_arch.items():
        put(img, x0, y, W[0])
        put(img, x1, y, W[0])
        if y == 14:
            put(img, x0 + 1, y, W[0])
        elif y == 15:
            put(img, 20, y, Y[4])  # brass anchor rivet
            put(img, 21, y, W[3])
        elif y in (16, 17, 18):
            put(img, x0 + 1, y, W[5])
            if x0 + 2 < x1:
                put(img, x0 + 2, y, W[4])
        elif y in (19, 20, 21):
            put(img, x0 + 1, y, W[5])
            put(img, x0 + 2, y, W[3])
        elif y in (22, 23):
            put(img, x0 + 1, y, Y[4] if y == 22 else W[3])
            put(img, x0 + 2, y, Y[3] if y == 22 else Y[2])
        elif y in (24, 25):
            put(img, x0 + 1, y, W[3])
            put(img, x0 + 2, y, W[2])
        elif y in (26, 27):
            put(img, x0 + 1, y, W[2] if y == 26 else W[1])
            if x0 + 2 < x1:
                put(img, x0 + 2, y, W[1])
        else:
            put(img, x0 + 1, y, W[0])

    return img


def draw_dwarven_beard_washstand():
    """32x48: A deep copper basin stands on three blocky feet, with a wide wooden
    beard rest projecting from a notch in the front rim like a short ramp."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    O = PALETTE["orange"]
    C = PALETTE["cedar"]
    I = PALETTE["ibushi"]
    G = PALETTE["glass"]
    INK = PALETTE["ink"]
    PAV = PALETTE["pavement"]

    # 1. Ground contact shadows under each of the three blocky feet
    hline(img, 3, 9, 46, INK[0])
    put(img, 2, 46, PAV[0])
    hline(img, 22, 28, 46, INK[0])
    put(img, 29, 46, PAV[0])
    hline(img, 13, 18, 42, INK[0])
    put(img, 12, 42, PAV[0])
    put(img, 19, 42, PAV[0])

    # 2. Rear-center blocky foot (x: 12..19, y: 34..41) - drawn before basin bottom
    for y in range(34, 38):
        put(img, 12, y, I[0])
        hline(img, 13, 15, y, I[2])
        hline(img, 16, 18, y, I[1])
        put(img, 19, y, I[0])
    # Stepped blocky toe ledge on rear foot at y=38
    put(img, 12, 38, I[0])
    hline(img, 13, 15, 38, I[3])
    hline(img, 16, 18, 38, I[2])
    put(img, 19, 38, I[0])
    for y in (39, 40):
        put(img, 12, y, I[0])
        hline(img, 13, 15, y, I[2])
        hline(img, 16, 18, y, I[1])
        put(img, 19, y, I[0])
    hline(img, 12, 19, 41, I[0])

    # 3. Deep copper basin cylindrical/tapered body (y: 10..35)
    tub_spans = {}
    for y in range(10, 19):
        tub_spans[y] = (3, 28)
    for y in range(19, 28):
        tub_spans[y] = (4, 27)
    for y in range(28, 32):
        tub_spans[y] = (5, 26)
    tub_spans[32] = (6, 25)
    tub_spans[33] = (7, 24)
    tub_spans[34] = (9, 22)
    tub_spans[35] = (11, 20)

    tub_pts = set()
    for y, (x0, x1) in tub_spans.items():
        for x in range(x0, x1 + 1):
            tub_pts.add((x, y))
    tub_border = boundary_of(tub_pts)

    for x, y in tub_pts:
        if (x, y) in tub_border and y >= 13:
            put(img, x, y, O[0])
            continue
        x0, x1 = tub_spans[y]
        # Cylindrical hammered copper shading (top-left light)
        if x == x0 + 1:
            col = O[3]
        elif x <= 7:
            col = O[5] if x in (6, 7) and (y % 6 != 0) else O[4]
        elif x <= 11:
            col = O[4]
        elif x <= 17:
            col = O[3]
        elif x <= 22:
            col = O[2]
        else:
            col = O[1]
        put(img, x, y, col)

    # Dwarven riveted copper band across lower basin (y: 29..31)
    for x in range(6, 26):
        put(img, x, 29, O[5] if x <= 11 else (O[4] if x <= 18 else O[2]))
        put(img, x, 31, O[0] if x >= 18 else O[1])
    for rx in (8, 13, 18, 23):
        put(img, rx, 30, O[5] if rx < 18 else O[3])
        put(img, rx + 1, 30, O[1] if rx < 18 else O[0])

    # 4. Basin top rolled copper rim & deep interior with soapy water (y: 2..16, x: 2..29)
    outer_rim = ellipse_set(32, 48, 15.5, 9.0, 13.6, 7.0)
    # Add 1px rolled front lip thickness under the lower half of the outer rim
    front_lip = {(x, y + 1) for (x, y) in outer_rim if y >= 9}
    full_rim = outer_rim | front_lip
    inner_basin = ellipse_set(32, 48, 15.5, 9.0, 11.3, 5.1)
    rim_outline = boundary_of(full_rim)
    inner_outline = boundary_of(inner_basin)

    for x, y in full_rim - inner_basin:
        if (x, y) in rim_outline:
            put(img, x, y, O[0])
        elif (x, y) not in outer_rim:
            # Rolled lower front lip of rim
            put(img, x, y, O[3] if x < 14 else (O[2] if x < 22 else O[1]))
        elif y <= 5:
            put(img, x, y, O[5] if x < 16 else (O[4] if x < 23 else O[3]))
        elif x < 10:
            put(img, x, y, O[5])
        elif x < 21:
            put(img, x, y, O[4])
        else:
            put(img, x, y, O[3] if y < 11 else O[2])

    # Deep inner copper wall + wash water pool at bottom of visible interior
    water_pts = ellipse_set(32, 48, 15.5, 11.4, 11.0, 3.6) & inner_basin
    for x, y in inner_basin:
        if (x, y) in inner_outline and y <= 5:
            put(img, x, y, O[0])
        elif (x, y) in water_pts:
            # Soapy blue-teal wash water inside deep basin
            if y == 8 or (y == 9 and (x < 9 or x > 22)):
                put(img, x, y, G[5])  # water meniscus against copper wall
            elif (x, y) in ((12, 10), (13, 10), (14, 10), (19, 11), (20, 11)):
                put(img, x, y, G[6])  # soap suds / surface shimmer
            elif x < 11:
                put(img, x, y, G[2])
            elif x < 19:
                put(img, x, y, G[3] if y < 11 else G[4])
            else:
                put(img, x, y, G[4])
        else:
            # Exposed deep vertical copper interior wall above the water line
            if y == 7 and 7 <= x <= 24:
                put(img, x, y, O[1])  # inner hammered copper seam
            elif x < 10:
                put(img, x, y, O[1])
            elif x < 16:
                put(img, x, y, O[2])
            elif x < 22:
                put(img, x, y, O[3])
            else:
                put(img, x, y, O[4])

    # 5. Front-left (x: 2..9) and front-right (x: 22..29) blocky dwarven feet (y: 31..45)
    # Front-left blocky foot
    hline(img, 4, 8, 31, I[0])
    put(img, 3, 32, I[0])
    hline(img, 4, 6, 32, I[5])
    hline(img, 7, 8, 32, I[3])
    put(img, 9, 32, I[0])
    for y in range(33, 40):
        put(img, 3, y, I[0])
        hline(img, 4, 6, y, I[4])
        hline(img, 7, 8, y, I[2])
        put(img, 9, y, I[0])
    put(img, 5, 34, O[4])  # copper mounting rivet
    # Stepped wider cubic toe block (y: 40..45)
    put(img, 2, 40, I[0])
    hline(img, 3, 6, 40, I[5])
    hline(img, 7, 8, 40, I[3])
    put(img, 9, 40, I[0])
    for y in range(41, 45):
        put(img, 2, y, I[0])
        hline(img, 3, 6, y, I[4] if y < 43 else I[3])
        hline(img, 7, 8, y, I[2] if y < 43 else I[1])
        put(img, 9, y, I[0])
    hline(img, 2, 9, 45, I[0])

    # Front-right blocky foot
    hline(img, 23, 27, 31, I[0])
    put(img, 22, 32, I[0])
    hline(img, 23, 25, 32, I[4])
    hline(img, 26, 27, 32, I[2])
    put(img, 28, 32, I[0])
    for y in range(33, 40):
        put(img, 22, y, I[0])
        hline(img, 23, 25, y, I[3])
        hline(img, 26, 27, y, I[1])
        put(img, 28, y, I[0])
    put(img, 24, 34, O[3])  # copper mounting rivet
    # Stepped wider cubic toe block (y: 40..45)
    put(img, 22, 40, I[0])
    hline(img, 23, 25, 40, I[4])
    hline(img, 26, 28, 40, I[3])
    put(img, 29, 40, I[0])
    for y in range(41, 45):
        put(img, 22, y, I[0])
        hline(img, 23, 25, y, I[3] if y < 43 else I[2])
        hline(img, 26, 28, y, I[1])
        put(img, 29, y, I[0])
    hline(img, 22, 29, 45, I[0])

    # 6. Notch in the front copper rim + wide wooden beard rest projecting like a short ramp
    # Vertical copper rim cut-ends flanking the notch at x=9 and x=22
    for y in range(13, 17):
        put(img, 9, y, O[5] if y <= 14 else O[4])
        put(img, 22, y, O[3] if y <= 14 else O[2])

    # Cast shadow thrown by the projecting wooden ramp onto the front copper wall
    for y in range(18, 27):
        put(img, 24, y, O[1])
        if y >= 21:
            put(img, 25, y, O[1])
    hline(img, 9, 24, 26, O[0])
    hline(img, 9, 24, 27, O[1])
    hline(img, 11, 23, 28, O[1])

    # Sloped top surface of the wide wooden beard rest ramp (y: 12..22, flaring x: 10..21 -> 7..24)
    hline(img, 10, 21, 12, C[0])  # inner back edge seated inside the rim notch
    for y in range(13, 23):
        flare = (y - 12) // 3  # 0 -> 3 px flare per side
        x0 = 10 - flare
        x1 = 21 + flare
        put(img, x0, y, C[0])
        put(img, x1, y, C[0])

        # Low raised wooden side guide rails (2px each side)
        put(img, x0 + 1, y, C[6])
        put(img, x0 + 2, y, C[2])  # inner rail shadow groove
        put(img, x1 - 2, y, C[5] if y < 18 else C[4])
        put(img, x1 - 1, y, C[3] if y < 18 else C[2])

        # Wide sloped plank bed between the side rails
        for x in range(x0 + 3, x1 - 2):
            if x in (13, 18):
                # Longitudinal plank seams
                col = C[2] if y >= 18 else C[3]
            elif (x == 11 and y in (16, 20)) or (x == 16 and y in (15, 19)) or (x == 20 and y == 18):
                # Subtle wood grain texture
                col = C[3]
            elif y <= 16 and x <= 16:
                col = C[5]
            elif y <= 19 and x <= 19:
                col = C[5] if x <= 14 else C[4]
            else:
                col = C[4] if x <= 18 else C[3]
            put(img, x, y, col)

    # Crisp front bevel & end-grain thickness lip of the wooden ramp (y: 23..25, x: 7..24)
    put(img, 7, 23, C[0])
    put(img, 8, 23, C[6])
    put(img, 9, 23, C[5])
    hline(img, 10, 17, 23, C[5])
    hline(img, 18, 21, 23, C[4])
    put(img, 22, 23, C[5])
    put(img, 23, 23, C[3])
    put(img, 24, 23, C[0])

    put(img, 7, 24, C[0])
    hline(img, 8, 15, 24, C[2])
    hline(img, 16, 23, 24, C[1])
    put(img, 13, 24, C[0])  # end-grain plank split
    put(img, 18, 24, C[0])  # end-grain plank split
    put(img, 24, 24, C[0])

    hline(img, 8, 23, 25, C[0])

    # Small wooden support cleats tucked beneath the ramp
    for bx in (10, 20):
        put(img, bx, 26, C[0])
        put(img, bx + 1, 26, C[1])
        put(img, bx + 2, 26, C[0])

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-basalt-map-weights", (32, 16), draw_basalt_map_weights),
        ("fa-iron-kettle-backpack", (32, 32), draw_iron_kettle_backpack),
        ("fa-dwarven-beard-washstand", (32, 48), draw_dwarven_beard_washstand),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()