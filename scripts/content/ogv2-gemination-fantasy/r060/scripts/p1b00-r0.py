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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_frost_collared_flask():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    glass = PAL["glass"]
    blue = PAL["blue"]
    coolwhite = PAL["coolwhite"]
    white = PAL["white"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the broad flat heel
    for y in range(25, 31):
        for x in range(2, 30):
            d = ((x - 16.0) / 13.0) ** 2 + ((y - 27.6) / 3.1) ** 2
            if d <= 0.76:
                put_px(img, x, y, ink[0])
            elif d <= 1.0:
                put_px(img, x, y, asphalt[1])

    # 2. Broad triangular flask silhouette + flat glass heel (y = 11..28)
    # Clean 2px stepped triangular sides flaring to 28px wide, resting on a flat heel
    row_spans = {
        11: (9, 22),
        12: (8, 23),
        13: (8, 23),
        14: (7, 24),
        15: (7, 24),
        16: (6, 25),
        17: (6, 25),
        18: (5, 26),
        19: (5, 26),
        20: (4, 27),
        21: (4, 27),
        22: (3, 28),
        23: (3, 28),
        24: (2, 29),
        25: (2, 29),
        26: (3, 28),
        27: (5, 26),
        28: (8, 23),
    }

    flask_mask = set()
    for y, (xl, xr) in row_spans.items():
        for x in range(xl, xr + 1):
            flask_mask.add((x, y))

    for (x, y) in sorted(flask_mask):
        xl, xr = row_spans[y]
        is_outline = (
            x == xl
            or x == xr
            or (x, y + 1) not in flask_mask
            or (x, y - 1) not in flask_mask and y > 11
        )
        if is_outline:
            # Left lit glass outline slightly lighter dark-glass than shaded right/bottom
            if x < 14 and y <= 23:
                put_px(img, x, y, glass[1])
            else:
                put_px(img, x, y, glass[0])
            continue

        # Inner floor between blue tonic cavity and solid flat glass heel
        norm_x = (x - 15.5) / 12.2
        y_floor = 24.4 + 1.5 * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))

        # 3/4 top plane of blue tonic inside the wide triangular cone
        d_top = ((x - 15.5) / 8.4) ** 2 + ((y - 17.8) / 2.35) ** 2

        if y > y_floor:
            # Thick solid flat glass heel
            if x <= 10:
                col = glass[6] if (7 <= x <= 9 and y == 26) else glass[5]
            elif x <= 16:
                col = glass[4] if y <= 26 else glass[3]
            elif x <= 21:
                col = glass[3] if y <= 26 else glass[2]
            else:
                col = glass[3] if (x == 24 and y == 26) else glass[1]
            put_px(img, x, y, col)
        elif d_top <= 1.0:
            # Elliptical 3/4 top surface of the blue tonic
            if d_top >= 0.72 and y >= 18:
                col = glass[6] if x <= 14 else blue[5]
            elif x <= 13 and 17 <= y <= 18:
                col = blue[5]
            elif x <= 19:
                col = blue[4]
            else:
                col = blue[3]
            put_px(img, x, y, col)
        elif y < 17.8:
            # Upper chilled translucent glass cone above the tonic plane
            if x == xl + 1:
                col = glass[5]
            elif x == xl + 2:
                col = glass[4]
            elif x < 15:
                col = glass[3]
            elif x == xr - 1:
                col = glass[1]
            else:
                col = glass[2]
            put_px(img, x, y, col)
        else:
            # Deep blue tonic volume
            u = (x - xl) / max(1.0, float(xr - xl))
            if x == xl + 1:
                col = glass[5] if y <= 23 else glass[4]
            elif x == xl + 2 and 20 <= y <= 23:
                col = blue[5]
            elif x == xr - 1:
                col = glass[2]
            elif 0.14 <= u <= 0.38 and y <= 24:
                col = blue[4]
            elif u <= 0.60 and y <= 24:
                col = blue[3]
            elif u <= 0.80 and y <= 25:
                col = blue[2]
            else:
                col = blue[1]
            put_px(img, x, y, col)

    # Internal tonic highlights/bubbles & right-corner deep caustic crease
    put_px(img, 12, 23, blue[5])
    put_px(img, 15, 22, blue[4])
    put_px(img, 10, 24, blue[5])
    for x in range(22, 26):
        if (x, 25) in flask_mask:
            put_px(img, x, 25, blue[0])

    # 3. Build thick white frost collar + 3 blunt icicles down the front
    frost_core = set()
    for y in range(6, 13):
        for x in range(8, 24):
            d1 = ((x - 15.5) / 7.4) ** 2 + ((y - 8.2) / 2.35) ** 2
            d2 = ((x - 15.5) / 7.4) ** 2 + ((y - 9.9) / 2.35) ** 2
            if d1 <= 1.0 or d2 <= 1.0:
                frost_core.add((x, y))

    # Notch collar slightly between the 3 icicles so gaps stay crisp
    frost_core.discard((13, 12))
    frost_core.discard((18, 12))

    # Three blunt 2px-core icicles down the front
    for y in range(11, 18):
        frost_core.add((10, y))
        frost_core.add((11, y))
    for y in range(11, 21):
        frost_core.add((15, y))
        frost_core.add((16, y))
    for y in range(11, 17):
        frost_core.add((20, y))
        frost_core.add((21, y))

    frost_outline = set()
    for (x, y) in frost_core:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (x + dx, y + dy)
            if nb not in frost_core:
                frost_outline.add(nb)

    # Cast shadow from frost collar and icicles onto the glass and blue tonic
    for (x, y) in frost_outline | frost_core:
        for sx, sy in ((x + 1, y + 1), (x, y + 1)):
            if (sx, sy) in flask_mask and (sx, sy) not in frost_core and (sx, sy) not in frost_outline:
                xl, xr = row_spans[sy]
                if xl < sx < xr and sy < 27:
                    cur = img.getpixel((sx, sy))
                    if cur in (glass[3], glass[4], glass[5]):
                        put_px(img, sx, sy, glass[2])
                    elif cur == glass[2]:
                        put_px(img, sx, sy, glass[1])
                    elif cur in (blue[4], blue[5]):
                        put_px(img, sx, sy, blue[2])
                    elif cur == blue[3]:
                        put_px(img, sx, sy, blue[1])

    # Render frost outline in coolwhite[0]
    for (x, y) in frost_outline:
        put_px(img, x, y, coolwhite[0])

    # Render frost collar top plane, front cuff, and three blunt icicles
    for (x, y) in sorted(frost_core):
        if y <= 11 and not (y == 11 and x >= 19):
            # 3/4 snowy top plane of frost collar
            d_top_collar = ((x - 15.5) / 7.2) ** 2 + ((y - 8.1) / 2.2) ** 2
            if d_top_collar <= 1.0:
                if x <= 14 and y <= 9:
                    col = white[6]
                elif x <= 18:
                    col = coolwhite[5]
                else:
                    col = coolwhite[4]
                # Bright front rim of collar top plane
                if y == 10 and 10 <= x <= 17:
                    col = white[6] if x <= 14 else coolwhite[5]
                put_px(img, x, y, col)
                continue

        # Blunt icicles & collar lower front cuff
        if x in (10, 11) and y >= 12:
            if x == 10:
                col = white[6] if y <= 14 else coolwhite[5]
            else:
                col = coolwhite[4] if y <= 14 else coolwhite[3]
        elif x in (15, 16) and y >= 12:
            if x == 15:
                col = white[6] if y <= 15 else (coolwhite[5] if y <= 19 else coolwhite[4])
            else:
                col = coolwhite[4] if y <= 15 else (coolwhite[3] if y <= 18 else coolwhite[2])
        elif x in (20, 21) and y >= 12:
            if x == 20:
                col = coolwhite[5] if y <= 13 else coolwhite[4]
            else:
                col = coolwhite[2] if y <= 14 else coolwhite[1]
        else:
            # Collar front face between/around icicle roots
            if x <= 12:
                col = coolwhite[4]
            elif x <= 17:
                col = coolwhite[3]
            else:
                col = coolwhite[2] if y <= 10 else coolwhite[1]
        put_px(img, x, y, col)

    # 4. Square cork above the frost collar (x=12..19, y=1..7)
    draw.rectangle([12, 1, 19, 7], outline=cedar[0], fill=cedar[4])

    # Square cork 3/4 top plane (y=2..4, x=13..18)
    for x in range(13, 19):
        put_px(img, x, 2, cedar[6] if x <= 16 else cedar[5])
        put_px(img, x, 3, cedar[6] if x <= 14 else (cedar[5] if x <= 17 else cedar[4]))
        # Front horizontal edge of square top plane
        put_px(img, x, 4, cedar[6] if x <= 15 else cedar[5])
    put_px(img, 16, 3, cedar[3])

    # Square cork front face (y=5..7, x=13..18)
    for x in range(13, 19):
        if x <= 14:
            c5, c6, c7 = cedar[4], cedar[4], cedar[2]
        elif x <= 16:
            c5, c6, c7 = cedar[3], cedar[3], cedar[1]
        else:
            c5, c6, c7 = cedar[2], cedar[2], cedar[0]
        put_px(img, x, 5, c5)
        put_px(img, x, 6, c6)
        put_px(img, x, 7, c7)
    put_px(img, 18, 6, cedar[1])
    put_px(img, 14, 5, cedar[2])
    put_px(img, 17, 6, cedar[1])

    # Snug frost drift hugging base of square cork
    put_px(img, 12, 8, white[6])
    put_px(img, 13, 8, white[6])
    put_px(img, 14, 8, coolwhite[5])
    put_px(img, 15, 8, coolwhite[4])
    put_px(img, 16, 8, coolwhite[4])
    put_px(img, 17, 8, coolwhite[3])
    put_px(img, 18, 8, coolwhite[2])
    put_px(img, 19, 8, coolwhite[2])

    return img


def draw_dripping_pigment_pan():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cha = PAL["cha"]
    red = PAL["red"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Contact shadow beneath shallow copper pan and low-hanging paste tongue
    for y in range(19, 28):
        for x in range(5, 27):
            d_pan = ((x - 15.8) / 10.2) ** 2 + ((y - 19.6) / 4.9) ** 2
            d_tongue = ((x - 15.2) / 4.2) ** 2 + ((y - 25.4) / 2.2) ** 2
            if y >= 21 and (d_pan <= 0.80 or d_tongue <= 0.72):
                put_px(img, x, y, ink[0])
            elif y >= 21 and (d_pan <= 1.0 or d_tongue <= 1.0):
                put_px(img, x, y, asphalt[1])

    # 2. Shallow copper pan body (3/4 top opening + shallow hammered front wall)
    pan_mask = set()
    for y in range(5, 24):
        for x in range(5, 27):
            d_top = ((x - 15.5) / 10.5) ** 2 + ((y - 10.5) / 5.2) ** 2
            d_bot = ((x - 15.5) / 9.5) ** 2 + ((y - 17.5) / 4.8) ** 2
            in_wall = False
            if 10.5 <= y <= 17.5:
                t = (y - 10.5) / 7.0
                rx = 10.5 * (1.0 - t) + 9.5 * t
                if abs(x - 15.5) <= rx:
                    in_wall = True
            if d_top <= 1.0 or d_bot <= 1.0 or in_wall:
                pan_mask.add((x, y))

    # Determine bottom and front-rim curves per x for copper pan wall shading
    y_bot_by_x = {}
    y_rim_front_by_x = {}
    for x in range(5, 27):
        ys = [y for (px, y) in pan_mask if px == x]
        if ys:
            y_bot_by_x[x] = max(ys)
        nx = (x - 15.5) / 10.5
        if abs(nx) <= 1.0:
            y_rim_front_by_x[x] = int(round(10.5 + 5.2 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    for (x, y) in sorted(pan_mask):
        is_outline = any(
            (x + dx, y + dy) not in pan_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            put_px(img, x, y, cha[0])
            continue

        # Base cylindrical copper wall shading
        if x <= 7:
            idx = 4
        elif x == 8 or x == 10:
            idx = 6
        elif x == 9:
            idx = 7
        elif x <= 14:
            idx = 5
        elif x <= 18:
            idx = 4
        elif x <= 21:
            idx = 3
        elif x <= 23:
            idx = 2
        elif x == 24:
            idx = 3
        else:
            idx = 1

        # Shadow groove right beneath rolled upper lip
        y_rf = y_rim_front_by_x.get(x, 15)
        if y == y_rf + 1:
            idx = max(1, idx - 2)
        # Subtle catch-light along bottom flared copper foot ring
        elif y == y_bot_by_x.get(x, 22) - 1 and x <= 15:
            idx = min(6, idx + 1)

        put_px(img, x, y, cha[idx])

    # 3. Two flanking copper slab handles (left x=1..5, right x=26..30, y=8..15)
    # Left slab handle
    draw.rectangle([2, 8, 5, 15], outline=cha[0], fill=cha[4])
    for y in range(9, 15):
        put_px(img, 1, y, cha[0])
    # Top plane of left slab (y=9..11)
    for x in range(2, 6):
        put_px(img, x, 9, cha[7] if x <= 4 else cha[6])
        put_px(img, x, 10, cha[6] if x <= 4 else cha[5])
        put_px(img, x, 11, cha[7] if x <= 3 else cha[6])
    # Front slab face of left handle (y=12..14)
    for x in range(2, 6):
        put_px(img, x, 12, cha[4] if x <= 3 else cha[3])
        put_px(img, x, 13, cha[4] if x == 2 else (cha[3] if x <= 4 else cha[2]))
        put_px(img, x, 14, cha[2] if x <= 3 else cha[1])
    # Weld join on left pan flank
    for y in range(9, 14):
        put_px(img, 5, y, cha[5] if y <= 11 else cha[2])
    put_px(img, 4, 10, cha[7])

    # Right slab handle
    draw.rectangle([26, 8, 29, 15], outline=cha[0], fill=cha[3])
    for y in range(9, 15):
        put_px(img, 30, y, cha[0])
    # Top plane of right slab (y=9..11)
    for x in range(26, 30):
        put_px(img, x, 9, cha[5] if x <= 27 else cha[4])
        put_px(img, x, 10, cha[5] if x == 26 else (cha[4] if x <= 28 else cha[3]))
        put_px(img, x, 11, cha[6] if x <= 27 else cha[5])
    # Front slab face of right handle (y=12..14)
    for x in range(26, 30):
        put_px(img, x, 12, cha[3] if x <= 27 else cha[2])
        put_px(img, x, 13, cha[2] if x <= 27 else cha[1])
        put_px(img, x, 14, cha[1])
    # Weld join on right pan flank
    for y in range(9, 14):
        put_px(img, 26, y, cha[4] if y <= 11 else cha[1])
    put_px(img, 27, 10, cha[6])

    # 4. Rolled top copper rim + caked vermilion pigment pool in 3/4 view
    for y in range(5, 17):
        for x in range(5, 27):
            d_out = ((x - 15.5) / 10.5) ** 2 + ((y - 10.5) / 5.2) ** 2
            d_in = ((x - 15.5) / 8.6) ** 2 + ((y - 10.7) / 3.8) ** 2
            if d_out <= 1.0 and d_in > 1.0:
                is_outer = any(
                    (((x + dx - 15.5) / 10.5) ** 2 + ((y + dy - 10.5) / 5.2) ** 2) > 1.0
                    and (x + dx, y + dy) not in pan_mask
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_outer and not (9 <= y <= 14 and (x <= 5 or x >= 26)):
                    put_px(img, x, y, cha[0])
                else:
                    # Lit metallic rolled rim
                    if (x <= 14 and y <= 9) or (7 <= x <= 11 and y >= 13):
                        col = cha[7] if (x <= 12 and y in (6, 14, 15)) else cha[6]
                    elif x <= 20:
                        col = cha[5] if y >= 13 else cha[6]
                    else:
                        col = cha[4] if y <= 11 else cha[3]
                    put_px(img, x, y, col)
            elif d_in <= 1.0:
                # Vermilion pigment pool
                if y <= 7 or (y == 8 and x <= 14):
                    col = red[1] if y == 7 else red[2]
                elif x >= 21:
                    col = red[2]
                else:
                    col = red[3]
                put_px(img, x, y, col)

    # Caked impasto vermilion pigment ridges inside the pan
    for x, y, c in [
        (9, 10, red[4]), (10, 10, red[5]), (11, 9, red[5]), (12, 9, red[5]),
        (13, 9, red[4]), (14, 9, red[4]), (15, 9, red[4]), (16, 9, red[3]),
        (11, 10, red[2]), (12, 10, red[2]), (13, 10, red[2]), (14, 10, red[2]),
        (9, 12, red[4]), (10, 12, red[4]), (11, 12, red[5]), (12, 12, red[5]),
        (13, 12, red[4]), (14, 12, red[4]), (15, 12, red[4]), (16, 12, red[3]),
        (17, 11, red[2]), (18, 11, red[2]), (19, 11, red[4]), (20, 10, red[4]),
    ]:
        put_px(img, x, y, c)

    # 5. Cast shadow on front copper pan wall to the right of the folded paste tongue
    for y in range(16, 23):
        for x in (19, 20):
            if (x, y) in pan_mask:
                put_px(img, x, y, cha[0] if x == 19 else cha[1])

    # 6. Solid tongue of dried red paste folded over the near rim (y=13..26)
    tongue_rows = {
        13: [
            (11, red[2]), (12, red[4]), (13, red[5]), (14, red[5]),
            (15, red[4]), (16, red[4]), (17, red[3]), (18, red[2]),
        ],
        14: [
            (11, red[1]), (12, red[5]), (13, red[5]), (14, red[5]), (15, red[5]),
            (16, red[4]), (17, red[4]), (18, red[3]), (19, red[0]),
        ],
        15: [
            (10, red[0]), (11, red[5]), (12, red[5]), (13, red[5]), (14, red[5]),
            (15, red[4]), (16, red[4]), (17, red[3]), (18, red[2]), (19, red[0]),
        ],
        16: [
            (10, red[0]), (11, red[4]), (12, red[4]), (13, red[3]), (14, red[3]),
            (15, red[3]), (16, red[3]), (17, red[2]), (18, red[1]), (19, red[0]),
        ],
        17: [
            # Horizontal compression fold crease right below the pan rim
            (10, red[0]), (11, red[3]), (12, red[2]), (13, red[2]), (14, red[2]),
            (15, red[2]), (16, red[2]), (17, red[1]), (18, red[1]), (19, red[0]),
        ],
        18: [
            (10, red[0]), (11, red[4]), (12, red[5]), (13, red[5]), (14, red[4]),
            (15, red[4]), (16, red[3]), (17, red[2]), (18, red[1]), (19, red[0]),
        ],
        19: [
            (10, red[0]), (11, red[4]), (12, red[5]), (13, red[4]), (14, red[3]),
            (15, red[3]), (16, red[2]), (17, red[2]), (18, red[1]), (19, red[0]),
        ],
        20: [
            (11, red[0]), (12, red[4]), (13, red[4]), (14, red[2]), (15, red[3]),
            (16, red[3]), (17, red[2]), (18, red[1]), (19, red[0]),
        ],
        21: [
            (11, red[0]), (12, red[4]), (13, red[3]), (14, red[3]),
            (15, red[3]), (16, red[2]), (17, red[1]), (18, red[0]),
        ],
        22: [
            (11, red[0]), (12, red[4]), (13, red[3]), (14, red[3]),
            (15, red[2]), (16, red[2]), (17, red[1]), (18, red[0]),
        ],
        23: [
            (12, red[0]), (13, red[4]), (14, red[3]), (15, red[3]),
            (16, red[2]), (17, red[1]), (18, red[0]),
        ],
        24: [
            (12, red[0]), (13, red[3]), (14, red[3]),
            (15, red[2]), (16, red[1]), (17, red[0]),
        ],
        25: [
            (13, red[0]), (14, red[1]), (15, red[1]), (16, red[1]), (17, red[0]),
        ],
        26: [
            (14, red[0]), (15, red[0]), (16, red[0]),
        ],
    }
    for y, cols in tongue_rows.items():
        for x, c in cols:
            put_px(img, x, y, c)

    return img


def draw_stacked_peel_pressings():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    orange = PAL["orange"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft contact shadow beneath the low wooden board (y=14..15)
    for x in range(2, 30):
        put_px(img, x, 15, ink[0] if 4 <= x <= 27 else asphalt[1])
    put_px(img, 1, 14, asphalt[1])
    put_px(img, 30, 14, asphalt[1])

    # 2. Low wooden board in 3/4 top-down view (x=1..30, y=6..14)
    draw.rectangle([2, 6, 29, 14], outline=wood[0], fill=wood[4])
    for y in range(7, 14):
        put_px(img, 1, y, wood[0])
        put_px(img, 30, y, wood[0])

    # Top plane of wooden board (y=7..11)
    for y in range(7, 12):
        for x in range(2, 30):
            if x <= 8:
                col = wood[6] if (x <= 4 and y <= 8) else wood[5]
            elif x <= 21:
                col = wood[4]
            elif x <= 26:
                col = wood[4] if y <= 8 else wood[3]
            else:
                col = wood[3]
            put_px(img, x, y, col)

    # Wood grain details & peel stack shadow on board top plane
    for x in (3, 4, 5):
        put_px(img, x, 9, wood[4])
    for x in (26, 27, 28):
        put_px(img, x, 8, wood[3])
        put_px(img, x, 10, wood[2])
    for x in range(5, 28):
        put_px(img, x, 10, wood[2] if x <= 16 else wood[1])
        put_px(img, x, 11, wood[2] if x <= 14 else wood[1])

    # Front edge bevel highlight of board (y=12) & low front face (y=13)
    for x in range(2, 30):
        if x <= 8:
            c12 = wood[6] if x <= 5 else wood[5]
            c13 = wood[3] if x in (4, 7) else wood[4]
        elif x <= 22:
            c12 = wood[3] if x <= 16 else wood[2]
            c13 = wood[1] if x in (13, 19) else (wood[3] if x <= 15 else wood[2])
        else:
            c12 = wood[4] if x <= 26 else wood[3]
            c13 = wood[2] if x <= 26 else wood[1]
        put_px(img, x, 12, c12)
        put_px(img, x, 13, c13)

    # Helper to render a rind-side-down flattened orange half with scalloped outer rim
    def render_scalloped_tier(x_min, x_max, y_top_map, y_bot_map, cusps, pith_glints):
        tier_mask = set()
        for x in range(x_min, x_max + 1):
            for y in range(y_top_map[x], y_bot_map[x] + 1):
                tier_mask.add((x, y))

        for (x, y) in sorted(tier_mask):
            is_outline = (
                x == x_min
                or x == x_max
                or y == y_top_map[x]
                or y == y_bot_map[x]
                or (x - 1, y) not in tier_mask
                or (x + 1, y) not in tier_mask
            )
            if is_outline:
                put_px(img, x, y, orange[0])
                continue

            # Scalloped orange rind shading (top-left light across lobes)
            if x in cusps:
                col = orange[2] if x <= 14 else orange[1]
            else:
                is_upper_lobe = (y <= y_bot_map[x] - 2)
                if x <= 11:
                    col = orange[5] if is_upper_lobe or (x - 1) in cusps else orange[4]
                elif x <= 18:
                    col = orange[4] if is_upper_lobe or (x - 1) in cusps else orange[3]
                elif x <= 23:
                    col = orange[3] if is_upper_lobe else orange[2]
                else:
                    col = orange[2] if is_upper_lobe else orange[1]
            put_px(img, x, y, col)

        for gx, gy, gc in pith_glints:
            put_px(img, gx, gy, gc)

    # 3. Tier 1: Bottom flattened orange half (x=4..27, widest scalloped skirt)
    y_top_1 = {
        4: 7, 5: 6, 6: 5, 7: 5, 8: 4, 9: 4, 10: 4, 11: 4,
        12: 4, 13: 4, 14: 4, 15: 4, 16: 4, 17: 4, 18: 4, 19: 4,
        20: 4, 21: 4, 22: 4, 23: 4, 24: 5, 25: 5, 26: 6, 27: 7,
    }
    y_bot_1 = {
        4: 8, 5: 9, 6: 9, 7: 11, 8: 11, 9: 11, 10: 10,
        11: 12, 12: 12, 13: 12, 14: 11, 15: 12, 16: 12, 17: 11,
        18: 12, 19: 12, 20: 12, 21: 10, 22: 11, 23: 11, 24: 11,
        25: 9, 26: 9, 27: 8,
    }
    render_scalloped_tier(
        4, 27, y_top_1, y_bot_1,
        cusps={6, 10, 14, 17, 21, 25},
        pith_glints=[(5, 7, cream[4]), (26, 7, cream[3])],
    )

    # 4. Tier 2: Middle flattened orange half (x=6..25, steps 2px inward & 2px higher)
    y_top_2 = {
        6: 4, 7: 4, 8: 3, 9: 2, 10: 2, 11: 2, 12: 2, 13: 2, 14: 2, 15: 2,
        16: 2, 17: 2, 18: 2, 19: 2, 20: 2, 21: 2, 22: 2, 23: 3, 24: 4, 25: 4,
    }
    y_bot_2 = {
        6: 6, 7: 7, 8: 9, 9: 9, 10: 8,
        11: 10, 12: 10, 13: 10, 14: 9, 15: 10, 16: 10, 17: 9,
        18: 10, 19: 10, 20: 10, 21: 8, 22: 9, 23: 9, 24: 7, 25: 6,
    }
    render_scalloped_tier(
        6, 25, y_top_2, y_bot_2,
        cusps={7, 10, 14, 17, 21, 24},
        pith_glints=[(7, 5, cream[4]), (24, 5, cream[3])],
    )

    # 5. Tier 3: Top flattened orange half (x=8..23, steps 2px inward & 2px higher)
    y_top_3 = {
        8: 3, 9: 2, 10: 1, 11: 0, 12: 0, 13: 1, 14: 0, 15: 0,
        16: 0, 17: 0, 18: 1, 19: 0, 20: 0, 21: 1, 22: 2, 23: 3,
    }
    y_bot_3 = {
        8: 5, 9: 7, 10: 6,
        11: 8, 12: 8, 13: 8, 14: 7, 15: 8, 16: 8, 17: 7,
        18: 8, 19: 8, 20: 8, 21: 6, 22: 7, 23: 5,
    }
    render_scalloped_tier(
        8, 23, y_top_3, y_bot_3,
        cusps={10, 14, 17, 21},
        pith_glints=[],
    )

    # 6. Pressed citrus interior & pale star of pith on top of Tier 3
    # Fill pressed amber-orange pulp basin inside the scalloped orange rim
    for x in range(9, 23):
        y_start = max(2, y_top_3[x] + 1)
        y_end = y_bot_3[x] - 2
        for y in range(y_start, y_end + 1):
            if x in (9, 22):
                put_px(img, x, y, cream[4] if x == 9 else cream[3])
            else:
                # Pressed juiced pulp segments (darker near pith seams, warm mid highlights)
                if (x + y) % 3 == 0 and x <= 18:
                    put_px(img, x, y, orange[3])
                elif x <= 16:
                    put_px(img, x, y, orange[2])
                else:
                    put_px(img, x, y, orange[1])

    # Back inner pith albedo lining along y=1..2
    for x in (11, 12, 14, 15, 16, 17, 19, 20):
        put_px(img, x, 1, orange[4] if x <= 15 else orange[3])
    for x in (10, 11, 20, 21):
        put_px(img, x, 2, cream[4] if x <= 15 else cream[3])

    # Crisp 6-rayed pale star of pith radiating across the 3/4 top face
    star_pixels = [
        # Bright central pith core
        (15, 3, cream[6]), (16, 3, cream[5]),
        (15, 4, cream[6]), (16, 4, cream[6]),
        # Upper-left ray
        (14, 3, cream[5]), (13, 2, cream[6]), (12, 2, cream[5]),
        # Upper-right ray
        (17, 3, cream[5]), (18, 2, cream[5]), (19, 2, cream[4]),
        # Horizontal-left ray
        (14, 4, cream[6]), (13, 4, cream[5]), (12, 4, cream[5]),
        (11, 4, cream[4]), (10, 4, cream[4]),
        # Horizontal-right ray
        (17, 4, cream[5]), (18, 4, cream[5]), (19, 4, cream[4]),
        (20, 4, cream[4]), (21, 4, cream[3]),
        # Lower-left ray
        (14, 5, cream[5]), (13, 6, cream[5]), (12, 6, cream[4]),
        # Lower-right ray
        (17, 5, cream[4]), (18, 6, cream[4]), (19, 6, cream[3]),
    ]
    for sx, sy, sc in star_pixels:
        put_px(img, sx, sy, sc)

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-frost-collared-flask", (32, 32), draw_frost_collared_flask()),
        ("fa-dripping-pigment-pan", (32, 32), draw_dripping_pigment_pan()),
        ("fa-stacked-peel-pressings", (32, 16), draw_stacked_peel_pressings()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()