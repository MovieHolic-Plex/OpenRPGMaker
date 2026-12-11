import os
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
VALID_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(draw, x1, x2, y, col):
    if x1 <= x2:
        draw.line([(x1, y), (x2, y)], fill=col)


def vline(draw, x, y1, y2, col):
    if y1 <= y2:
        draw.line([(x, y1), (x, y2)], fill=col)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                )


def draw_petal_soaking_basin():
    """32x16: Low white basin with pinched pouring lip on left, cobalt foot below,
    and mass of crimson petals banked against far rim."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W = PAL["white"]      # 0..6 porcelain
    B = PAL["blue"]       # 0..5 cobalt foot
    G = PAL["glass"]      # 0..6 soaking water
    M = PAL["maple"]      # 0..5 crimson petals
    S = PAL["pavement"]   # 0..1 opaque contact shadow

    # 1. Soft opaque contact shadow under cobalt foot
    hline(draw, 10, 23, 15, S[1])
    hline(draw, 12, 21, 15, S[0])
    hline(draw, 8, 25, 14, S[1])

    # 2. Cobalt foot below (y = 12..14)
    # Recessed neck under porcelain belly
    hline(draw, 10, 23, 12, B[1])
    hline(draw, 11, 14, 12, B[2])
    px(img, 10, 12, B[0])
    px(img, 23, 12, B[0])
    # Flared cobalt foot ring
    hline(draw, 9, 24, 13, B[0])
    px(img, 10, 13, B[3])
    hline(draw, 11, 12, 13, B[4])
    px(img, 13, 13, B[5])
    px(img, 14, 13, B[4])
    hline(draw, 15, 17, 13, B[3])
    hline(draw, 18, 20, 13, B[2])
    hline(draw, 21, 23, 13, B[1])
    # Curved foot bottom outline
    hline(draw, 10, 23, 14, B[0])

    # 3. White porcelain basin body, interior wall, and left pinched pouring lip
    # Row y=2: far back rim outline
    hline(draw, 10, 24, 2, W[0])

    # Row y=3: upper back rim & interior shaded wall
    hline(draw, 7, 27, 3, W[0])
    hline(draw, 10, 24, 3, W[3])

    # Row y=4: back pinch wall of left pouring lip + back-left inner ceramic wall
    hline(draw, 2, 29, 4, W[3])
    hline(draw, 2, 6, 4, W[0])
    hline(draw, 7, 8, 4, W[5])
    hline(draw, 9, 11, 4, W[3])
    hline(draw, 28, 29, 4, W[0])

    # Row y=5: pinched lip pouring tip on left + soaking water pool across bowl
    hline(draw, 1, 30, 5, G[5])
    px(img, 1, 5, W[0])
    px(img, 2, 5, W[6])          # sharp pouring lip edge
    px(img, 3, 5, G[6])          # water glint inside pinched channel
    hline(draw, 4, 7, 5, G[5])
    hline(draw, 8, 10, 5, G[6])  # water surface highlight
    px(img, 11, 5, G[5])
    hline(draw, 12, 14, 5, G[4])
    px(img, 29, 5, W[4])
    px(img, 30, 5, W[0])

    # Row y=6: front pinched fold of pouring lip + mid water pool
    hline(draw, 1, 30, 6, G[5])
    px(img, 1, 6, W[0])
    hline(draw, 2, 4, 6, W[6])   # bright pinched front lip crest
    px(img, 5, 6, G[5])
    hline(draw, 6, 7, 6, G[5])
    hline(draw, 8, 11, 6, G[6])
    hline(draw, 12, 14, 6, G[5])
    hline(draw, 15, 16, 6, G[4])
    px(img, 17, 6, G[3])
    hline(draw, 28, 29, 6, W[4])
    px(img, 30, 6, W[0])

    # Row y=7: underside curve of pinched lip + front water edge + side rims
    hline(draw, 2, 29, 7, W[5])
    hline(draw, 2, 3, 7, W[0])
    px(img, 4, 7, W[3])          # shaded underside of spout pinch
    px(img, 5, 7, W[5])
    hline(draw, 6, 8, 7, W[6])   # front-left rim highlight
    hline(draw, 9, 11, 7, G[5])
    hline(draw, 12, 14, 7, G[6])
    hline(draw, 15, 17, 7, G[4])
    hline(draw, 18, 19, 7, G[3])
    hline(draw, 24, 27, 7, W[5])
    px(img, 28, 7, W[3])
    px(img, 29, 7, W[0])

    # Row y=8: continuous front elliptical rim + outer porcelain wall
    hline(draw, 4, 28, 8, W[5])
    px(img, 4, 8, W[0])
    px(img, 5, 8, W[3])          # exterior dimple under pinched lip
    hline(draw, 6, 8, 8, W[5])
    hline(draw, 9, 17, 8, W[6])  # bright top-left lit front rim
    hline(draw, 18, 24, 8, W[5])
    hline(draw, 25, 26, 8, W[3])
    px(img, 27, 8, W[2])
    px(img, 28, 8, W[0])

    # Row y=9: upper exterior belly of white basin
    hline(draw, 5, 27, 9, W[4])
    px(img, 5, 9, W[0])
    px(img, 6, 9, W[3])
    hline(draw, 7, 10, 9, W[5])
    hline(draw, 11, 16, 9, W[6])  # left-front porcelain specular belly
    hline(draw, 17, 21, 9, W[4])
    hline(draw, 22, 24, 9, W[2])
    hline(draw, 25, 26, 9, W[1])
    px(img, 27, 9, W[0])

    # Row y=10: mid-lower exterior belly
    hline(draw, 6, 26, 10, W[3])
    hline(draw, 6, 7, 10, W[0])
    hline(draw, 8, 10, 10, W[4])
    hline(draw, 11, 15, 10, W[5])
    hline(draw, 16, 19, 10, W[3])
    hline(draw, 20, 22, 10, W[2])
    hline(draw, 23, 24, 10, W[1])
    hline(draw, 25, 26, 10, W[0])

    # Row y=11: lower curve of porcelain basin tapering into cobalt foot
    hline(draw, 8, 24, 11, W[2])
    hline(draw, 8, 9, 11, W[0])
    hline(draw, 10, 14, 11, W[3])
    hline(draw, 15, 18, 11, W[2])
    hline(draw, 19, 22, 11, W[1])
    hline(draw, 23, 24, 11, W[0])

    # 4. Mass of crimson petals banked high against the far/back-right rim (y = 1..7)
    # Row y=1: heaped petal crests rising slightly above far rim
    hline(draw, 13, 16, 1, M[0])
    hline(draw, 18, 22, 1, M[0])

    # Row y=2: upper banked petal clusters
    row2 = [
        (12, M[0]), (13, M[4]), (14, M[4]), (15, M[3]), (16, M[2]),
        (17, M[0]), (18, M[4]), (19, M[4]), (20, M[3]), (21, M[2]),
        (22, M[1]), (23, M[0]), (24, M[0]),
    ]
    for x, c in row2:
        px(img, x, 2, c)

    # Row y=3: overlapping crimson petals spreading along far rim
    row3 = [
        (11, M[0]), (12, M[3]), (13, M[4]), (14, M[3]), (15, M[1]),
        (16, M[2]), (17, M[4]), (18, M[4]), (19, M[3]), (20, M[2]),
        (21, M[0]), (22, M[3]), (23, M[4]), (24, M[3]), (25, M[2]),
        (26, M[0]),
    ]
    for x, c in row3:
        px(img, x, 3, c)

    # Row y=4: thick middle bank of crimson petals
    row4 = [
        (10, M[0]), (11, M[3]), (12, M[4]), (13, M[2]), (14, M[1]),
        (15, M[0]), (16, M[3]), (17, M[4]), (18, M[3]), (19, M[2]),
        (20, M[1]), (21, M[2]), (22, M[4]), (23, M[3]), (24, M[3]),
        (25, M[2]), (26, M[1]), (27, M[0]),
    ]
    for x, c in row4:
        px(img, x, 4, c)

    # Row y=5: lower slope of petal mass meeting soaking water on the left
    row5 = [
        (13, M[0]), (14, M[3]), (15, M[3]), (16, M[2]), (17, M[1]),
        (18, M[3]), (19, M[4]), (20, M[3]), (21, M[2]), (22, M[1]),
        (23, M[3]), (24, M[3]), (25, M[2]), (26, M[1]), (27, M[1]),
        (28, M[0]),
    ]
    for x, c in row5:
        px(img, x, 5, c)

    # Row y=6: submerged/wet crimson petals banked along right side
    row6 = [
        (17, M[0]), (18, M[2]), (19, M[3]), (20, M[2]), (21, M[1]),
        (22, M[2]), (23, M[3]), (24, M[2]), (25, M[1]), (26, M[1]),
        (27, M[0]),
    ]
    for x, c in row6:
        px(img, x, 6, c)

    # Row y=7: front-right toe of banked petal mass behind front rim
    row7 = [
        (19, M[0]), (20, M[2]), (21, M[2]), (22, M[1]), (23, M[0]),
    ]
    for x, c in row7:
        px(img, x, 7, c)

    return img


def draw_copper_flask_jacket():
    """32x32: Pear-shaped blue flask sitting in a copper jacket whose high
    scalloped sides leave a deep V of glass visible down the front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    B = PAL["blue"]       # 0..5 blue glass flask
    C = PAL["orange"]     # 0..5 copper jacket
    S = PAL["pavement"]   # 0..1 opaque contact shadow

    # 1. Soft opaque contact shadow under copper foot (y = 29..30)
    hline(draw, 10, 22, 30, S[1])
    hline(draw, 12, 20, 30, S[0])
    hline(draw, 8, 24, 29, S[1])

    # 2. Back rim of high copper collar peeking behind flask shoulders in 3/4 view
    hline(draw, 8, 10, 8, C[0])
    px(img, 10, 8, C[2])
    hline(draw, 22, 24, 8, C[0])
    px(img, 22, 8, C[1])

    # 3. Pear-shaped blue glass flask (mouth, neck, sloping shoulders, and belly)
    # Elliptical open top mouth in strict 3/4 top-down view (y = 1..5)
    hline(draw, 13, 19, 1, B[0])

    hline(draw, 11, 21, 2, B[0])
    hline(draw, 13, 15, 2, B[5])
    hline(draw, 16, 17, 2, B[4])
    hline(draw, 18, 19, 2, B[3])

    # Mouth interior bore (left inner wall shaded, right inner wall catching top-left light)
    hline(draw, 11, 21, 3, B[0])
    px(img, 12, 3, B[5])
    hline(draw, 13, 14, 3, B[0])
    hline(draw, 15, 16, 3, B[1])
    hline(draw, 17, 18, 3, B[2])
    px(img, 19, 3, B[3])
    px(img, 20, 3, B[3])

    hline(draw, 11, 21, 4, B[0])
    px(img, 12, 4, B[5])
    hline(draw, 13, 15, 4, B[1])
    hline(draw, 16, 17, 4, B[2])
    hline(draw, 18, 19, 4, B[3])
    px(img, 20, 4, B[2])

    # Front rolled glass lip
    hline(draw, 12, 20, 5, B[0])
    hline(draw, 13, 16, 5, B[5])
    hline(draw, 17, 18, 5, B[4])
    px(img, 19, 5, B[3])

    # Pear neck & bulb horizontal spans (y = 6..23)
    glass_spans = {
        6: (13, 19),
        7: (12, 20),
        8: (11, 21),
        9: (10, 22),
        10: (9, 23),
        11: (8, 24),
        12: (7, 25),
        13: (6, 26),
        14: (5, 27),
        15: (5, 27),
        16: (5, 27),
        17: (5, 27),
        18: (5, 27),
        19: (5, 27),
        20: (5, 27),
        21: (5, 27),
        22: (5, 27),
        23: (6, 26),
    }

    for y, (xl, xr) in glass_spans.items():
        w_span = xr - xl
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                col = B[0]
            elif y == 6:
                # Subtle collar shadow under rolled mouth lip
                col = B[3] if x <= 15 else (B[2] if x <= 17 else B[1])
            else:
                t = (x - xl) / max(1, w_span)
                # Top-left 3/4 dome illumination on upper pear shoulder
                if y <= 14 and 0.14 <= t <= 0.52:
                    col = B[4]
                elif t < 0.18:
                    col = B[3]
                elif t < 0.58:
                    col = B[3] if y <= 19 else B[2]
                elif t < 0.78:
                    col = B[2]
                else:
                    col = B[1]
            px(img, x, y, col)

    # Refractive inner translucent glow & 3/4 shoulder contour inside glass V
    for y in range(13, 21):
        px(img, 15, y, B[4])
        if y <= 18:
            px(img, 16, y, B[3])
            px(img, 17, y, B[3] if y <= 15 else B[2])
    hline(draw, 13, 18, 11, B[4])
    hline(draw, 14, 17, 12, B[4])

    # Curved specular window highlights along pear-shaped blue glass
    glass_highlights = [
        (14, 7),
        (13, 8), (14, 8),
        (12, 9), (13, 9),
        (11, 10), (12, 10),
        (12, 11), (13, 11),
        (12, 12), (13, 12),
        (13, 13), (14, 13),
        (14, 14), (14, 15), (14, 16),
        (15, 18), (15, 19),
    ]
    for hx, hy in glass_highlights:
        px(img, hx, hy, B[5])

    # 4. Copper jacket with high scalloped sides & deep V front cutout (y = 9..29)
    # Left copper span (xl_out, xl_in); right side mirrors around cx = 16 -> (32 - xl_in, 32 - xl_out).
    # Note the 3 distinct rounded scallops stepping down the V from y=9 to sharp V tip at y=22!
    v_cut_left = {
        9: (7, 9),     # High side crown
        10: (6, 10),   # Scallop 1 upper curve
        11: (6, 11),   # Scallop 1 crest
        12: (5, 10),   # Cusp notch 1
        13: (5, 11),   # Scallop 2 upper curve
        14: (4, 12),   # Scallop 2 mid
        15: (4, 13),   # Scallop 2 crest
        16: (4, 12),   # Cusp notch 2
        17: (4, 13),   # Scallop 3 upper curve
        18: (4, 14),   # Scallop 3 crest
        19: (4, 14),   # Scallop 3 lower lobe
        20: (4, 13),   # Cusp notch 3
        21: (4, 14),   # Lower V taper
        22: (5, 15),   # Leaves x=16 open as 1px sharp bottom tip of blue glass V
    }

    def copper_body_shade(x, full_xl, full_xr):
        span = full_xr - full_xl
        t = (x - full_xl) / max(1, span)
        if t < 0.10:
            return C[3]
        elif t < 0.24:
            return C[5]
        elif t < 0.42:
            return C[4]
        elif t < 0.62:
            return C[3]
        elif t < 0.80:
            return C[2]
        elif t < 0.92:
            return C[1]
        else:
            return C[2]  # subtle metallic rim reflection on far right

    for y, (xl_out, xl_in) in v_cut_left.items():
        xr_in = 32 - xl_in
        xr_out = 32 - xl_out

        # Cast shadow from left copper jacket wall onto blue glass inside V
        if xl_in + 1 < xr_in:
            px(img, xl_in + 1, y, B[1] if y >= 12 else B[2])

        # Left scalloped copper side
        for x in range(xl_out, xl_in + 1):
            if x == xl_out or x == xl_in:
                col = C[0]
            elif y == 9:
                col = C[5]
            elif x == xl_in - 1 and y in (10, 13, 14, 17, 18, 21):
                col = C[5]  # top-facing scallop bevel highlight
            else:
                col = copper_body_shade(x, xl_out, xr_out)
            px(img, x, y, col)

        # Right scalloped copper side
        for x in range(xr_in, xr_out + 1):
            if x == xr_in or x == xr_out:
                col = C[0]
            elif y == 9:
                col = C[3]
            elif x == xr_in + 1:
                # Upward/left-facing inner bevel of right V-scallops catches top-left light
                col = C[5] if y in (10, 13, 14, 17, 18, 21) else C[4]
            else:
                col = copper_body_shade(x, xl_out, xr_out)
            px(img, x, y, col)

    # Solid lower copper cup below the V vertex (y = 23..26)
    lower_cup_spans = {
        23: (5, 27),
        24: (5, 27),
        25: (6, 26),
        26: (7, 25),
    }
    for y, (xl, xr) in lower_cup_spans.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                col = C[0]
            else:
                col = copper_body_shade(x, xl, xr)
            px(img, x, y, col)

    # Sharp V bottom vertex & beveled V-point collar details
    px(img, 16, 23, C[0])
    px(img, 15, 23, C[4])
    px(img, 17, 23, C[4])
    px(img, 16, 24, C[4])
    # Embossed rivet accents flanking lower V
    px(img, 12, 24, C[5])
    px(img, 13, 24, C[1])
    px(img, 19, 24, C[4])
    px(img, 20, 24, C[1])

    # Recessed waist groove above copper foot ring (y = 27)
    hline(draw, 8, 24, 27, C[1])
    px(img, 8, 27, C[0])
    hline(draw, 9, 12, 27, C[2])
    px(img, 24, 27, C[0])

    # Molded flared copper foot ring (y = 28..29)
    hline(draw, 8, 24, 28, C[0])
    px(img, 9, 28, C[4])
    hline(draw, 10, 12, 28, C[5])
    px(img, 13, 28, C[4])
    hline(draw, 14, 17, 28, C[3])
    hline(draw, 18, 20, 28, C[2])
    hline(draw, 21, 23, 28, C[1])
    hline(draw, 9, 23, 29, C[0])

    return img


def draw_turmeric_cut_root():
    """32x16: Three thick fingers branching from a single ochre root,
    with a bright orange cut end facing forward and two broad ridges across the skin."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    Y = PAL["yellow"]     # 0..5 ochre root skin
    O = PAL["orange"]     # 0..5 bright orange cut flesh
    S = PAL["pavement"]   # 0..1 opaque contact shadow

    # 1. Soft opaque ground contact shadow under main root and lower-front finger
    hline(draw, 2, 17, 14, S[1])
    hline(draw, 4, 16, 14, S[0])
    hline(draw, 4, 15, 15, S[1])
    hline(draw, 6, 13, 15, S[0])
    hline(draw, 18, 27, 15, S[1])
    hline(draw, 20, 25, 15, S[0])

    # 2. Three thick branching ochre fingers on the right (each 5px thick, radially splayed)
    # Finger 1: Upper-back thick finger (x = 16..23, y = 0..4)
    for x in range(16, 23):
        top_y = 1 if x <= 17 else 0
        px(img, x, top_y, Y[0])
        px(img, x, 1 if top_y == 0 else 2, Y[4] if x in (19, 20) else Y[3])
        px(img, x, 2, Y[3] if x != 20 else Y[2])
        px(img, x, 3, Y[2] if x <= 18 else Y[1])
        if x >= 19:
            px(img, x, 4, Y[0])
    vline(draw, 23, 1, 3, Y[0])  # rounded blunt tip of Finger 1

    # Finger 2: Middle-right longest thick finger (x = 19..30, y = 4..9)
    for x in range(19, 30):
        if x <= 23:
            yt, yb = 5, 9
        elif x == 24:
            yt, yb = 5, 8
        else:
            yt, yb = 4, 8

        px(img, x, yt, Y[0])
        px(img, x, yt + 1, Y[4] if x in (22, 26, 27) else Y[3])
        if yb - yt == 4:
            mid_col = Y[1] if x == 23 else (Y[3] if x in (26, 27) else Y[2])
            px(img, x, yt + 2, mid_col)
            px(img, x, yt + 3, Y[2] if x <= 20 else Y[1])
        else:
            px(img, x, yt + 2, Y[1])
        if x >= 20:
            px(img, x, yb, Y[0])
    vline(draw, 30, 5, 7, Y[0])  # rounded blunt tip of Finger 2

    # Finger 3: Lower-front thick finger (x = 17..27, y = 9..14)
    for x in range(17, 27):
        if x <= 20:
            yt, yb = 9, 13
        elif x == 21:
            yt, yb = 10, 13
        else:
            yt, yb = 10, 14

        if x >= 19:
            px(img, x, yt, Y[0])
        px(img, x, yt + 1, Y[4] if x in (22, 23) else Y[3])
        if yb - yt == 4:
            px(img, x, yt + 2, Y[1] if x == 20 else Y[2])
            px(img, x, yt + 3, Y[1])
        else:
            px(img, x, yt + 2, Y[1])
        px(img, x, yb, Y[0])
    vline(draw, 27, 11, 13, Y[0])  # rounded blunt tip of Finger 3

    # 3. Single thick ochre root trunk (x = 6..19) with two broad ridges across the skin
    # Column vertical bounds incorporating silhouette bulges at Ridge 1 (9..11) and Ridge 2 (14..16)
    trunk_cols = {
        6: (4, 13),
        7: (4, 13),
        8: (3, 13),
        9: (2, 13),   # Broad Ridge 1 bulge
        10: (2, 13),  # Broad Ridge 1 bulge
        11: (2, 13),  # Broad Ridge 1 right edge
        12: (3, 12),  # Trough waist between ridges
        13: (3, 12),  # Trough waist
        14: (2, 13),  # Broad Ridge 2 bulge
        15: (2, 13),  # Broad Ridge 2 bulge
        16: (1, 13),  # Broad Ridge 2 / Finger 1 merge
        17: (1, 13),  # Branching hub
        18: (0, 13),  # Branching hub
    }

    for x, (yt, yb) in trunk_cols.items():
        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                col = Y[0]
            elif y <= 5:
                col = Y[3]  # 3/4 top plane of ochre root
            elif y <= 9:
                col = Y[2]  # rounded front face
            else:
                col = Y[1]  # shaded lower underside
            px(img, x, y, col)

    # Sculpt Broad Ridge 1 (wraps across x=9..11 with +1px 3D cylinder curve on front face)
    # Top plane highlight of Ridge 1
    for y in (3, 4, 5):
        px(img, 9, y, Y[4])
        px(img, 10, y, Y[4])
        px(img, 11, y, Y[3])
        px(img, 12, y, Y[2] if y == 4 else Y[1])  # crease behind Ridge 1
    # Front curved belly of Ridge 1
    for y in (6, 7, 8, 9):
        px(img, 10, y, Y[4] if y <= 7 else Y[3])
        px(img, 11, y, Y[3] if y <= 7 else Y[2])
        px(img, 12, y, Y[1])  # deep trough shadow
    # Lower wrap of Ridge 1
    for y in (10, 11):
        px(img, 9, y, Y[2])
        px(img, 10, y, Y[2])
        px(img, 11, y, Y[1])

    # Sculpt Broad Ridge 2 (wraps across x=14..16 with +1px 3D cylinder curve on front face)
    # Top plane highlight of Ridge 2
    for y in (3, 4, 5):
        px(img, 14, y, Y[4])
        px(img, 15, y, Y[4])
        px(img, 16, y, Y[3])
        px(img, 17, y, Y[2] if y == 3 else Y[1])  # crease behind Ridge 2
    # Front curved belly of Ridge 2
    for y in (6, 7, 8, 9):
        px(img, 15, y, Y[4] if y <= 7 else Y[3])
        px(img, 16, y, Y[3] if y <= 7 else Y[2])
        px(img, 17, y, Y[1])  # deep trough shadow before branching hub
    # Lower wrap of Ridge 2
    for y in (10, 11):
        px(img, 14, y, Y[2])
        px(img, 15, y, Y[2])
        px(img, 16, y, Y[1])

    # Smooth hub shading feeding into the 3 fingers (x = 18..19)
    px(img, 18, 1, Y[3])
    px(img, 18, 2, Y[3])
    px(img, 18, 3, Y[2])
    px(img, 18, 4, Y[1])
    px(img, 18, 6, Y[3])
    px(img, 18, 7, Y[2])
    px(img, 18, 8, Y[2])
    px(img, 18, 9, Y[1])
    px(img, 18, 10, Y[3])
    px(img, 18, 11, Y[2])
    px(img, 18, 12, Y[1])

    # 4. Bright orange cut end facing forward (oval slice at x = 2..9, y = 5..13)
    hline(draw, 4, 7, 5, Y[0])

    cut_rows = {
        6: [(3, Y[0]), (4, O[3]), (5, O[4]), (6, O[4]), (7, O[3]), (8, O[1])],
        7: [(2, Y[0]), (3, O[3]), (4, O[5]), (5, O[5]), (6, O[4]), (7, O[4]), (8, O[3]), (9, O[1])],
        8: [(2, Y[0]), (3, O[4]), (4, O[5]), (5, O[3]), (6, O[2]), (7, O[5]), (8, O[3]), (9, O[1])],
        9: [(2, Y[0]), (3, O[4]), (4, O[5]), (5, O[2]), (6, O[3]), (7, O[4]), (8, O[3]), (9, O[1])],
        10: [(2, Y[0]), (3, O[3]), (4, O[4]), (5, O[5]), (6, O[5]), (7, O[4]), (8, O[3]), (9, O[1])],
        11: [(2, Y[0]), (3, O[3]), (4, O[4]), (5, O[4]), (6, O[3]), (7, O[3]), (8, O[2]), (9, O[1])],
        12: [(3, Y[0]), (4, O[2]), (5, O[3]), (6, O[3]), (7, O[2]), (8, Y[0])],
    }
    for y, row_pixels in cut_rows.items():
        for x, c in row_pixels:
            px(img, x, y, c)

    hline(draw, 4, 7, 13, Y[0])

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-petal-soaking-basin", (32, 16), draw_petal_soaking_basin()),
        ("fa-copper-flask-jacket", (32, 32), draw_copper_flask_jacket()),
        ("fa-turmeric-cut-root", (32, 16), draw_turmeric_cut_root()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()