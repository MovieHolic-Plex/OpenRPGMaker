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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def spans_to_set(spans):
    pts = set()
    for y, segs in spans.items():
        if isinstance(segs, tuple):
            segs = [segs]
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                pts.add((x, y))
    return pts


def paint_region(img, pts, shade_fn, outline_col):
    for (x, y) in pts:
        is_border = (
            (x - 1, y) not in pts
            or (x + 1, y) not in pts
            or (x, y - 1) not in pts
            or (x, y + 1) not in pts
        )
        if is_border:
            put(img, x, y, outline_col)
        else:
            put(img, x, y, shade_fn(x, y))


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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x},{y})"
                )


def draw_reed_pipe_sled():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    brick = PAL["brick"]
    darkwood = PAL["darkwood"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Opaque ground contact shadow
    hline(img, 9, 41, 30, pavement[0])
    hline(img, 6, 44, 29, pavement[0])
    hline(img, 9, 41, 29, asphalt[0])
    hline(img, 5, 44, 28, asphalt[0])
    hline(img, 8, 41, 28, ink[0])

    # 2. Far (back) willow runner rail & front-left curved runner tip
    far_runner_spans = {
        4: (3, 5),
        5: (2, 6),
        6: (2, 4),
        7: (2, 4),
        8: (2, 5),
        9: (3, 5),
        10: (3, 6),
        11: (4, 8),
        12: (5, 44),
        13: (6, 46),
        14: (7, 46),
    }
    far_pts = spans_to_set(far_runner_spans)
    paint_region(
        img,
        far_pts,
        lambda x, y: wood[6] if (x <= 5 and y <= 7) else (wood[4] if x < 28 else wood[3]),
        wood[0],
    )
    # Scroll curl detail on far runner tip
    put(img, 3, 5, wood[6])
    put(img, 4, 5, wood[5])
    put(img, 5, 5, wood[0])
    put(img, 3, 6, wood[5])
    put(img, 3, 7, wood[5])
    put(img, 3, 8, wood[4])
    put(img, 4, 9, wood[4])
    put(img, 45, 13, wood[4])

    # 3. Low woven willow sled deck (top plane: y=12..23, x=7..44)
    deck_spans = {y: (7, 44) for y in range(12, 24)}
    deck_pts = spans_to_set(deck_spans)

    def deck_shade(x, y):
        cross = (x - 8) % 4 == 0
        withe = (y % 2 == 0)
        if cross:
            return wood[5] if x < 26 else wood[4]
        if withe:
            return cedar[4] if (x + y) % 3 != 0 else wood[3]
        return wood[2] if x > 34 else wood[3]

    paint_region(img, deck_pts, deck_shade, wood[0])
    # Emphasize woven willow texture on exposed right deck (x=32..43, y=13..22)
    for y in range(13, 23):
        for x in range(32, 44):
            if (x - 32) % 4 == 1:
                put(img, x, y, wood[5] if y < 18 else wood[4])
            elif (x + y) % 2 == 0:
                put(img, x, y, cedar[4] if y < 19 else wood[3])
            else:
                put(img, x, y, wood[2])

    # Helper to draw a horizontal thick golden reed pipe with dark open mouth on left
    def draw_pipe(x_left, x_right, y_top, y_bot, nodes):
        height = y_bot - y_top + 1
        # Top and bottom outlines in darkest shade of golden ramp
        hline(img, x_left + 1, x_right - 1, y_top, yellow[0])
        hline(img, x_left + 1, x_right - 1, y_bot, yellow[0])
        vline(img, x_left, y_top + 1, y_bot - 1, yellow[0])
        vline(img, x_right, y_top + 1, y_bot - 1, yellow[0])

        bore_w = 3 if height >= 7 else 2
        rim_x = x_left + 1 + bore_w

        # Cylindrical body shading (top-left light)
        for y in range(y_top + 1, y_bot):
            rel = (y - (y_top + 1)) / max(1, (height - 3))
            for x in range(rim_x + 1, x_right):
                if rel <= 0.15:
                    col = yellow[5] if x < (x_left + (x_right - x_left) * 0.62) else yellow[4]
                elif rel <= 0.42:
                    col = yellow[4] if x < (x_left + (x_right - x_left) * 0.78) else yellow[3]
                elif rel <= 0.68:
                    col = yellow[3]
                elif rel <= 0.88:
                    col = yellow[2]
                else:
                    col = yellow[1]
                if x == x_right - 1:
                    col = yellow[2] if rel < 0.5 else yellow[1]
                put(img, x, y, col)

        # Reed segment nodes (subtle joint groove + raised bright golden ring)
        for nx in nodes:
            if rim_x + 2 < nx < x_right - 2:
                for y in range(y_top + 1, y_bot):
                    rel = (y - (y_top + 1)) / max(1, (height - 3))
                    put(img, nx, y, orange[2] if rel < 0.6 else yellow[1])
                    put(img, nx + 1, y, yellow[5] if rel < 0.45 else (yellow[4] if rel < 0.75 else yellow[2]))

        # Dark open hollow mouth facing forward-left + golden front rim
        for y in range(y_top + 1, y_bot):
            rel = (y - (y_top + 1)) / max(1, (height - 3))
            for bx in range(x_left + 1, rim_x):
                is_corner = height >= 7 and bx == x_left + 1 and y in (y_top + 1, y_bot - 1)
                if is_corner:
                    put(img, bx, y, yellow[1])
                else:
                    put(img, bx, y, darkwood[0] if rel < 0.6 else wood[0])
            rim_col = yellow[5] if rel <= 0.25 else (yellow[4] if rel <= 0.6 else yellow[2])
            put(img, rim_x, y, rim_col)

    # 4. Three thick golden reed pipes of clearly different lengths
    # Back pipe (medium: 33px long)
    draw_pipe(7, 39, 6, 11, [19, 30])
    # Middle pipe (longest: 41px long)
    draw_pipe(5, 45, 11, 17, [20, 31, 40])
    # Front pipe (shortest: 25px long, exposing willow deck on right)
    draw_pipe(8, 32, 17, 22, [21])

    # 5. Leather straps wrapping tightly across the pipes in 3/4 top-down angle
    def draw_strap(x_base, include_front=True):
        # Over Pipe 1 (y=6..11)
        sx1 = x_base
        for y, c1, c2 in [
            (6, brick[0], brick[0]),
            (7, brick[4], brick[5]),
            (8, brick[3], brick[4]),
            (9, brick[2], brick[3]),
            (10, brick[1], brick[2]),
            (11, brick[0], brick[0]),
        ]:
            put(img, sx1, y, c1)
            put(img, sx1 + 1, y, c2)
        # Over Pipe 2 (y=11..17)
        sx2 = x_base + 1
        for y, c1, c2 in [
            (11, brick[0], brick[0]),
            (12, brick[4], brick[5]),
            (13, brick[4], brick[4]),
            (14, brick[3], brick[3]),
            (15, brick[2], brick[2]),
            (16, brick[1], brick[1]),
            (17, brick[0], brick[0]),
        ]:
            put(img, sx2, y, c1)
            put(img, sx2 + 1, y, c2)
        if include_front:
            # Over Pipe 3 (y=17..22) and anchored to front sled rail (y=23)
            sx3 = x_base + 2
            for y, c1, c2 in [
                (17, brick[0], brick[0]),
                (18, brick[4], brick[5]),
                (19, brick[3], brick[4]),
                (20, brick[2], brick[3]),
                (21, brick[1], brick[2]),
                (22, brick[0], brick[0]),
                (23, brick[2], yellow[4]),
            ]:
                put(img, sx3, y, c1)
                put(img, sx3 + 1, y, c2)
        else:
            # Rear lashing anchored directly onto exposed willow deck
            put(img, sx2 + 1, 18, brick[2])
            put(img, sx2 + 2, 18, brick[1])
            put(img, sx2 + 1, 19, brick[0])

    draw_strap(13, include_front=True)
    draw_strap(24, include_front=True)
    draw_strap(34, include_front=False)

    # 6. Front face of low willow sled (deck edge, open stanchions, runner skid & front runner tip)
    # Front deck rail (y=23..24)
    put(img, 7, 23, wood[0])
    put(img, 44, 23, wood[0])
    for x in range(8, 44):
        if x not in (15, 16, 26, 27):
            put(img, x, 23, wood[5] if x < 26 else wood[4])
        put(img, x, 24, wood[2] if x < 30 else wood[1])
    put(img, 7, 24, wood[0])
    put(img, 44, 24, wood[0])

    # Open gap under deck (y=25) with four sturdy vertical sled stanchions
    hline(img, 8, 43, 25, ink[0])
    for sx in (10, 19, 29, 39):
        put(img, sx - 1, 25, wood[0])
        put(img, sx, 25, wood[4])
        put(img, sx + 1, 25, wood[2])
        put(img, sx + 2, 25, wood[0])

    # Bottom near willow runner skid (y=26..28)
    put(img, 6, 26, wood[0])
    for x in range(7, 45):
        put(img, x, 26, wood[5] if x < 23 else (wood[4] if x < 37 else wood[3]))
        put(img, x, 27, wood[3] if x < 23 else wood[2])
    put(img, 45, 26, wood[4])
    put(img, 46, 26, wood[0])
    put(img, 45, 27, wood[2])
    put(img, 46, 27, wood[0])
    hline(img, 7, 45, 28, wood[0])

    # Front-left near curved runner tip (x=2..7, y=18..27) framing the pipe mouths from below
    near_tip_spans = {
        18: (3, 5),
        19: (2, 6),
        20: (2, 4),
        21: (2, 4),
        22: (2, 5),
        23: (3, 5),
        24: (3, 6),
        25: (4, 7),
        26: (5, 8),
        27: (6, 8),
    }
    near_pts = spans_to_set(near_tip_spans)
    paint_region(img, near_pts, lambda x, y: wood[5] if y < 23 else wood[4], wood[0])
    put(img, 3, 19, wood[6])
    put(img, 4, 19, wood[5])
    put(img, 5, 19, wood[0])
    put(img, 3, 20, wood[6])
    put(img, 3, 21, wood[5])
    put(img, 3, 22, wood[5])
    put(img, 4, 22, wood[3])
    put(img, 4, 23, wood[4])
    put(img, 4, 24, wood[4])
    put(img, 5, 24, wood[2])
    put(img, 5, 25, wood[4])
    put(img, 6, 25, wood[2])
    put(img, 6, 26, wood[5])
    put(img, 7, 26, wood[5])
    put(img, 7, 27, wood[3])

    return img


def draw_hazelnut_dressing_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    foliage = PAL["foliage"]
    cream = PAL["cream"]
    cha = PAL["cha"]
    wood = PAL["wood"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow
    hline(img, 8, 23, 30, pavement[0])
    hline(img, 6, 25, 29, pavement[0])
    hline(img, 8, 23, 29, asphalt[0])
    hline(img, 6, 25, 28, asphalt[0])
    hline(img, 9, 22, 28, ink[0])
    hline(img, 9, 22, 27, ink[0])

    # 2. Three-pointed green husk rising behind the cushion
    husk_spans = {
        2: [(15, 16)],
        3: [(14, 17)],
        4: [(6, 7), (13, 18), (24, 25)],
        5: [(5, 8), (13, 18), (23, 26)],
        6: [(4, 9), (12, 19), (22, 27)],
        7: [(4, 10), (11, 20), (21, 27)],
        8: [(3, 28)],
        9: [(3, 28)],
        10: [(3, 28)],
        11: [(3, 28)],
        12: [(4, 27)],
        13: [(4, 27)],
        14: [(4, 27)],
    }
    husk_pts = spans_to_set(husk_spans)

    def husk_shade(x, y):
        if y >= 10 and 7 <= x <= 24:
            return foliage[1] if y >= 11 else foliage[2]
        # Leaf midribs on the 3 pointed lobes
        if x in (15, 16) and y <= 9:
            return foliage[5] if x == 15 else foliage[4]
        if (x - y == 2 or x - y == 3) and x <= 10 and y <= 9:
            return foliage[5]
        if (x + y == 29 or x + y == 28) and x >= 21 and y <= 9:
            return foliage[4]
        if x < 11:
            return foliage[6] if (y <= 6 and x <= 7) else (foliage[5] if y <= 8 else foliage[4])
        if x <= 20:
            return foliage[6] if (y <= 4 and x <= 15) else (foliage[4] if x <= 16 else foliage[3])
        return foliage[4] if y <= 6 else (foliage[3] if x <= 25 else foliage[2])

    paint_region(img, husk_pts, husk_shade, foliage[0])
    # Crisp bright leaf highlights near the 3 husk tips
    put(img, 15, 3, foliage[6])
    put(img, 6, 5, foliage[6])
    put(img, 24, 5, foliage[5])
    # Subtle notch veins separating the 3 lobes
    vline(img, 11, 8, 10, foliage[1])
    vline(img, 20, 8, 10, foliage[1])

    # 3. Low glossy hazelnut shell bowl cradling the seat
    shell_spans = {
        13: (4, 27),
        14: (4, 27),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (5, 26),
        20: (5, 26),
        21: (5, 26),
        22: (6, 25),
        23: (6, 25),
        24: (7, 24),
        25: (9, 22),
        26: (11, 20),
        27: (13, 18),
    }
    shell_pts = spans_to_set(shell_spans)

    def shell_shade(x, y):
        # Top-left lit curved hazelnut bowl with longitudinal grain streaks
        nx = (x - 15.5) / 11.5
        ny = (y - 18.0) / 9.0
        grain = ((x + (y // 3)) % 3 == 0)
        if nx < -0.35 and ny < 0.45:
            base = 6 if (nx < -0.5 and ny < 0.25) else 5
        elif nx < 0.1 and ny < 0.55:
            base = 4
        elif nx < 0.45 and ny < 0.72:
            base = 3
        elif nx < 0.7:
            base = 2
        else:
            base = 1
        if grain and 1 < base < 6 and y >= 19:
            base -= 1
        return cha[base]

    paint_region(img, shell_pts, shell_shade, cha[0])
    # Glossy hazelnut shell specular highlight on left-front bulge
    put(img, 8, 19, cha[7])
    put(img, 9, 19, cha[7])
    put(img, 8, 20, cha[7])
    put(img, 9, 20, cha[6])
    put(img, 7, 18, cha[6])
    put(img, 5, 15, cha[6])
    put(img, 5, 16, cha[5])

    # 4. Plump ivory seat cushion (top plane: ~36% of stool height)
    cushion_spans = {
        9: (10, 21),
        10: (8, 23),
        11: (7, 24),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (7, 24),
        17: (8, 23),
        18: (10, 21),
    }
    cushion_pts = spans_to_set(cushion_spans)

    def cushion_shade(x, y):
        if y <= 12 and x <= 16:
            return cream[6] if (9 <= x <= 14 and 10 <= y <= 12) else cream[5]
        if y <= 14 and x <= 20:
            return cream[5] if x <= 13 else cream[4]
        if y <= 16 and x <= 21:
            return cream[4] if x <= 15 else cream[3]
        return cream[2]

    paint_region(img, cushion_pts, cushion_shade, cream[0])
    # Soften front rim crease where cushion tucks into hazelnut shell
    for x in range(11, 21):
        put(img, x, 18, cha[1] if x > 16 else cha[2])
    put(img, 8, 17, cha[2])
    put(img, 9, 17, cream[1])
    put(img, 22, 17, cream[1])
    put(img, 23, 17, cha[1])

    # Central button tuft & subtle pillow pleat lines
    put(img, 15, 13, cream[1])
    put(img, 16, 13, cream[2])
    put(img, 14, 12, cream[3])
    put(img, 17, 12, cream[3])
    put(img, 14, 14, cream[3])
    put(img, 17, 14, cream[3])
    put(img, 16, 14, cream[6])

    # 5. Two blunt twig feet visible in front
    left_foot_spans = {
        24: (8, 11),
        25: (7, 11),
        26: (7, 11),
        27: (7, 11),
        28: (7, 11),
        29: (8, 10),
    }
    right_foot_spans = {
        24: (20, 23),
        25: (20, 24),
        26: (20, 24),
        27: (20, 24),
        28: (20, 24),
        29: (21, 23),
    }
    lf_pts = spans_to_set(left_foot_spans)
    rf_pts = spans_to_set(right_foot_spans)

    paint_region(
        img,
        lf_pts,
        lambda x, y: wood[5] if x == 8 else (wood[4] if y == 28 else (wood[3] if x == 9 else wood[2])),
        wood[0],
    )
    put(img, 8, 26, wood[6])
    put(img, 9, 28, wood[4])

    paint_region(
        img,
        rf_pts,
        lambda x, y: wood[4] if x == 21 else (wood[3] if (x == 22 or y == 28) else wood[1]),
        wood[0],
    )
    put(img, 21, 26, wood[4])
    put(img, 22, 28, wood[3])

    return img


def draw_lotus_cape_basket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pink = PAL["pink"]
    cedar = PAL["cedar"]
    foliage = PAL["foliage"]
    green = PAL["green"]
    straw = PAL["straw"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow
    hline(img, 8, 23, 30, pavement[0])
    hline(img, 12, 18, 30, asphalt[0])
    hline(img, 6, 25, 29, pavement[0])
    hline(img, 8, 23, 29, asphalt[0])
    hline(img, 12, 19, 29, ink[0])
    hline(img, 6, 25, 28, ink[0])

    # 2. Back broad pink lotus petal (forms back side of hamper)
    back_petal_spans = {
        2: (15, 16),
        3: (13, 18),
        4: (11, 20),
        5: (10, 21),
        6: (9, 22),
        7: (8, 23),
        8: (7, 24),
        9: (7, 24),
        10: (7, 24),
        11: (7, 24),
        12: (7, 24),
    }
    bp_pts = spans_to_set(back_petal_spans)

    def bp_shade(x, y):
        if y <= 4:
            return pink[5] if x <= 16 else pink[4]
        if y <= 6:
            if x in (15, 16):
                return pink[4]
            return pink[4] if x <= 14 else pink[3]
        if y <= 8:
            return pink[3] if x <= 17 else pink[2]
        return pink[2] if x <= 16 else pink[1]

    paint_region(img, bp_pts, bp_shade, pink[0])
    put(img, 15, 3, pink[5])
    put(img, 12, 5, pink[5])

    # 3. Open wicker hamper rim, interior frame & woven base
    wicker_spans = {
        8: (7, 24),
        9: (6, 25),
        10: (6, 25),
        11: (6, 25),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (6, 25),
        20: (6, 25),
        21: (6, 25),
        22: (6, 25),
        23: (6, 25),
        24: (6, 25),
        25: (6, 25),
        26: (6, 25),
        27: (7, 24),
        28: (9, 22),
    }
    wk_pts = spans_to_set(wicker_spans)

    def wicker_shade(x, y):
        weave = ((x // 2) + y) % 2 == 0
        if y <= 10:
            # Braided upper back wicker rim inside back petal
            return cedar[5] if (weave and x < 16) else (cedar[4] if weave else cedar[2])
        if x < 12:
            return cedar[6] if (weave and x < 9) else (cedar[5] if weave else cedar[3])
        if x < 20:
            return cedar[4] if weave else cedar[2]
        return cedar[3] if weave else cedar[1]

    paint_region(img, wk_pts, wicker_shade, cedar[0])
    # Inner basket hollow shadow before placing folded cloak
    for y in range(10, 15):
        hline(img, 8, 23, y, cedar[1] if y < 12 else cedar[0])

    # 4. Folded dark-green cloak piled inside the open top of the wicker hamper
    top_cloak_spans = {
        9: (10, 21),
        10: (8, 23),
        11: (8, 23),
        12: (8, 23),
        13: (8, 23),
        14: (9, 22),
        15: (10, 21),
    }
    tc_pts = spans_to_set(top_cloak_spans)

    def top_cloak_shade(x, y):
        if y == 12:
            # Horizontal fold crease between stacked layers of dark-green cloak
            return foliage[1] if x < 18 else foliage[0]
        if y in (10, 13):
            return green[2] if x < 16 else foliage[3]
        return foliage[2] if x < 18 else foliage[1]

    paint_region(img, tc_pts, top_cloak_shade, foliage[0])
    hline(img, 10, 16, 10, green[2])
    hline(img, 10, 17, 13, green[2])

    # 5. Two broad front pink lotus petals forming left & right hamper sides with central gap
    left_petal_spans = {
        6: (4, 5),
        7: (4, 6),
        8: (3, 7),
        9: (3, 8),
        10: (3, 9),
        11: (3, 10),
        12: (3, 11),
        13: (3, 12),
        14: (3, 12),
        15: (3, 12),
        16: (3, 12),
        17: (3, 12),
        18: (3, 12),
        19: (3, 12),
        20: (4, 12),
        21: (4, 12),
        22: (5, 11),
        23: (5, 11),
        24: (6, 10),
    }
    right_petal_spans = {
        6: (26, 27),
        7: (25, 27),
        8: (24, 28),
        9: (23, 28),
        10: (22, 28),
        11: (21, 28),
        12: (20, 28),
        13: (19, 28),
        14: (19, 28),
        15: (19, 28),
        16: (19, 28),
        17: (19, 28),
        18: (19, 28),
        19: (19, 28),
        20: (19, 27),
        21: (19, 27),
        22: (20, 26),
        23: (20, 26),
        24: (21, 25),
    }
    lp_pts = spans_to_set(left_petal_spans)
    rp_pts = spans_to_set(right_petal_spans)

    def lp_shade(x, y):
        if y <= 10:
            return pink[5] if x <= 6 else pink[4]
        if x <= 6 and y <= 17:
            return pink[5] if (x == 4 and y <= 14) else pink[4]
        if (x + y) % 5 == 0 and 5 <= x <= 10 and 13 <= y <= 20:
            return pink[2]  # subtle curved petal vein
        if y <= 19 and x <= 10:
            return pink[3]
        return pink[2]

    def rp_shade(x, y):
        if y <= 9:
            return pink[5] if (x == 26 and y <= 8) else pink[4]
        if x == 20 and 13 <= y <= 18:
            return pink[4]  # inner bevel edge catching top-left light
        if (x - y) % 5 == 0 and 21 <= x <= 26 and 13 <= y <= 20:
            return pink[1]
        if x <= 24 and y <= 18:
            return pink[3] if y <= 14 else pink[2]
        return pink[1]

    paint_region(img, lp_pts, lp_shade, pink[0])
    paint_region(img, rp_pts, rp_shade, pink[0])

    # 6. Folded dark-green cloak spilling forward & down through the gap between the two front petals
    spill_spans = {
        13: (12, 19),
        14: (12, 19),
        15: (12, 19),
        16: (11, 19),
        17: (11, 19),
        18: (11, 19),
        19: (11, 20),
        20: (11, 20),
        21: (11, 20),
        22: (11, 20),
        23: (11, 20),
        24: (11, 19),
        25: (11, 19),
        26: (12, 18),
        27: (12, 16),
        28: (13, 15),
    }
    sp_pts = spans_to_set(spill_spans)

    def spill_shade(x, y):
        # Rounded cloth lip rolling over the front wicker rim at y=14..15
        if y <= 15:
            return green[2] if x <= 15 else foliage[3]
        # Deep diagonal fold crease down the spilling cloak
        crease_x = 15 if y < 21 else 16
        if x == crease_x:
            return foliage[1]
        if x < crease_x:
            return green[2] if (x <= 13 and y <= 22) else (foliage[3] if x <= 13 else foliage[2])
        return foliage[2] if (x == crease_x + 1 and y <= 21) else foliage[1]

    paint_region(img, sp_pts, spill_shade, foliage[0])
    # Top seam blend so the spilling drape connects continuously to the folded top pile
    hline(img, 13, 18, 13, foliage[2])
    hline(img, 13, 16, 14, green[2])
    # Subtle golden-straw elven hem embroidery near the folded cloak corner
    put(img, 12, 25, straw[4])
    put(img, 13, 26, straw[4])
    put(img, 14, 27, straw[3])
    put(img, 15, 26, straw[3])
    put(img, 17, 25, straw[2])
    put(img, 18, 24, straw[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-reed-pipe-sled", (48, 32), draw_reed_pipe_sled()),
        ("fa-elven-hazelnut-dressing-stool", (32, 32), draw_hazelnut_dressing_stool()),
        ("fa-elven-lotus-cape-basket", (32, 32), draw_lotus_cape_basket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(out_dir) / f"{sprite_id}.png"
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()