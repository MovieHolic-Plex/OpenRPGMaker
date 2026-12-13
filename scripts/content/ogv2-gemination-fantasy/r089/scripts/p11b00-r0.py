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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {(r, g, b) for cols in RAMPS.values() for (r, g, b, _) in cols}


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hline(px, w, h, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(px, w, h, x, y, col)


def vline(px, w, h, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(px, w, h, x, y, col)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in palette")


def draw_sandstone_beetle_wing_bench():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    cedar = RAMPS["cedar"]      # 0..6 ochre sandstone
    teal = RAMPS["teal"]        # 0..5 teal cushion
    shadow = RAMPS["asphalt"]   # 0..1 contact shadow

    def y_slope(u):
        return -(u // 9)

    # 1. Ground contact shadows under all 4 sandstone feet
    # Back-left foot shadow
    hline(px, w, h, 2, 7, 22, shadow[1])
    hline(px, w, h, 3, 6, 22, shadow[0])
    hline(px, w, h, 3, 6, 23, shadow[1])

    # Back-right peeking foot shadow
    hline(px, w, h, 33, 38, 22, shadow[1])
    hline(px, w, h, 34, 37, 22, shadow[0])

    # Front-left foot shadow
    hline(px, w, h, 9, 16, 29, shadow[1])
    hline(px, w, h, 10, 15, 29, shadow[0])
    hline(px, w, h, 10, 15, 30, shadow[1])

    # Front-right foot shadow
    hline(px, w, h, 39, 45, 26, shadow[1])
    hline(px, w, h, 40, 44, 26, shadow[0])
    hline(px, w, h, 40, 44, 27, shadow[1])

    # 2. Far back-right peeking sandstone foot (adds 3/4 depth under the stone arch)
    for x in range(34, 38):
        for y in range(19, 22):
            if x in (34, 37) or y == 21:
                put(px, w, h, x, y, cedar[0])
            else:
                put(px, w, h, x, y, cedar[1])

    # 3. Left sandstone side slab & Back-Left / Front-Left block feet
    # Back-left foot (x=3..6, y=14..21)
    draw.rectangle([3, 14, 6, 21], fill=cedar[4], outline=cedar[0])
    vline(px, w, h, 4, 15, 20, cedar[5])
    vline(px, w, h, 5, 15, 20, cedar[3])

    # Left side stone plinth connecting back-left to front-left (d = 0..6, x = 6..12)
    for d in range(0, 7):
        x = 6 + d
        yp = 16 + d  # top of stone plinth on left face
        put(px, w, h, x, yp, cedar[5])
        put(px, w, h, x, yp + 1, cedar[4])
        put(px, w, h, x, yp + 2, cedar[3])
        put(px, w, h, x, yp + 3, cedar[0])

    # Front-left sandstone foot (x=10..15, y=22..28)
    for x in range(10, 16):
        for y in range(22, 29):
            if x == 10 or x == 15 or y == 28:
                put(px, w, h, x, y, cedar[0])
            elif x == 11:
                put(px, w, h, x, y, cedar[5] if y < 26 else cedar[4])
            elif x in (12, 13):
                put(px, w, h, x, y, cedar[3] if y < 27 else cedar[2])
            else:
                put(px, w, h, x, y, cedar[2])
    # Smooth join between left plinth and front-left foot
    vline(px, w, h, 11, 21, 24, cedar[4])
    vline(px, w, h, 12, 22, 24, cedar[3])

    # Front-right sandstone foot (x=40..44, y=19..25)
    for x in range(40, 45):
        for y in range(19, 26):
            if x == 40 or x == 44 or y == 25:
                put(px, w, h, x, y, cedar[0])
            elif x == 41:
                put(px, w, h, x, y, cedar[3])
            elif x == 42:
                put(px, w, h, x, y, cedar[2])
            else:
                put(px, w, h, x, y, cedar[1])

    # 4. Long front sandstone plinth / carved arch apron (u = 0..32 -> x = 12..44)
    for u in range(0, 33):
        x = 12 + u
        yb = 22 + y_slope(u)  # top of front sandstone apron
        # Shade slightly darker toward the right side (top-left lighting)
        top_c = cedar[4] if u < 18 else cedar[3]
        mid_c = cedar[3] if u < 14 else (cedar[2] if u < 26 else cedar[1])
        low_c = cedar[2] if u < 16 else cedar[1]

        put(px, w, h, x, yb, top_c)
        put(px, w, h, x, yb + 1, mid_c)
        put(px, w, h, x, yb + 2, low_c)

        # Bottom outline except where continuous with front feet
        if 4 <= u <= 27:
            put(px, w, h, x, yb + 3, cedar[0])
            # Carved stone arch corbel brackets flanking the feet
            if u in (4, 5, 26, 27):
                put(px, w, h, x, yb + 3, cedar[2] if u < 10 else cedar[1])
                put(px, w, h, x, yb + 4, cedar[0])
        if u == 32:
            vline(px, w, h, x, yb, yb + 2, cedar[0])

    # Subtle sandstone block seams & carved desert relief dots on front plinth
    for u_seam in (10, 21):
        xs = 12 + u_seam
        ys = 22 + y_slope(u_seam)
        put(px, w, h, xs, ys + 1, cedar[1])
        put(px, w, h, xs, ys + 2, cedar[1])
    put(px, w, h, 16, 22 + y_slope(4), cedar[5])
    put(px, w, h, 25, 22 + y_slope(13), cedar[4])

    # 5. Carved Sandstone Backrest: Two Folded Beetle Wing Cases lying flat along the back
    # Height profile: two horizontal convex elytra domes meeting at central seam u=16,
    # tapering DOWN smoothly toward the blunt outer tips so it never flares like a bow tie.
    def wing_h(u):
        if u in (0, 32):
            return 4
        if u in (1, 31):
            return 5
        if u in (2, 3, 14, 15, 17, 18, 29, 30):
            return 6
        if u == 16:
            return 5
        return 7

    # Back 3D thickness slab of the stone backrest (2px depth offset dx=-2..-1, dy=-2..-1)
    for b in (2, 1):
        for u in range(0, 33):
            xb = 6 + u - b
            y_base = 13 + y_slope(u) - b
            hb = wing_h(u) + (1 if (b == 2 and u == 16) else 0)
            y_top = y_base - hb
            for y in range(y_top, y_base + 2):
                if b == 2:
                    if y == y_top or u == 0 or u == 32:
                        put(px, w, h, xb, y, cedar[0])
                    else:
                        put(px, w, h, xb, y, cedar[5])
                else:
                    if u == 0:
                        put(px, w, h, xb, y, cedar[4] if y > y_top else cedar[0])
                    elif y == y_top:
                        # Bright top plane of the carved ochre backrest
                        put(px, w, h, xb, y, cedar[6] if u not in (0, 16, 32) else cedar[5])
                    else:
                        put(px, w, h, xb, y, cedar[5])

    # Left vertical edge of backrest slab connecting down into back-left stone side
    vline(px, w, h, 3, 8, 15, cedar[0])
    vline(px, w, h, 4, 9, 15, cedar[4])
    vline(px, w, h, 5, 10, 15, cedar[5])

    # Front carved face of the two folded beetle wing cases (u = 0..32)
    for u in range(0, 33):
        xf = 6 + u
        y_base = 13 + y_slope(u)
        hf = wing_h(u)
        y_top = y_base - hf

        for dy in range(0, hf + 1):
            y = y_top + dy
            if u in (0, 32):
                col = cedar[0] if (dy == 0 or u == 32) else cedar[3]
            elif u == 16:
                # Central elytra suture seam dividing the two folded wing cases
                col = cedar[0] if dy == 0 else cedar[1]
            else:
                in_left_wing = u < 16
                if dy == 0:
                    # Upper convex rim highlight of each wing case
                    if (3 <= u <= 11) or (19 <= u <= 26):
                        col = cedar[6]
                    else:
                        col = cedar[5]
                elif dy == 1:
                    col = cedar[5] if in_left_wing or u < 26 else cedar[4]
                elif dy == 2:
                    # First longitudinal beetle elytra ridge groove
                    if (2 <= u <= 14) or (18 <= u <= 30):
                        col = cedar[2]
                    else:
                        col = cedar[4]
                elif dy == 3:
                    # Convex gleam below first stria
                    col = cedar[5] if ((3 <= u <= 12) or (19 <= u <= 26)) else cedar[4]
                elif dy == 4:
                    # Second longitudinal beetle elytra ridge groove
                    if (3 <= u <= 13) or (19 <= u <= 29):
                        col = cedar[2]
                    else:
                        col = cedar[3]
                elif dy == hf:
                    col = cedar[2] if in_left_wing else cedar[1]
                else:
                    col = cedar[3] if in_left_wing else cedar[2]
            put(px, w, h, xf, y, col)

    # Carved triangular scutellum plate at top-center junction (u = 15..17) & inner tip notch
    yc = 13 + y_slope(16)
    put(px, w, h, 6 + 15, yc - 5, cedar[1])
    put(px, w, h, 6 + 16, yc - 4, cedar[5])
    put(px, w, h, 6 + 17, yc - 5, cedar[1])
    put(px, w, h, 6 + 16, yc - 3, cedar[1])
    # Subtle folded wing-tip split just above the cushion center
    put(px, w, h, 6 + 15, yc - 1, cedar[1])
    put(px, w, h, 6 + 16, yc - 1, cedar[0])
    put(px, w, h, 6 + 17, yc - 1, cedar[1])

    # 6. Plush Teal Seat Cushion (3/4 top plane d=0..6 + plump 2px side/front thickness)
    for u in range(0, 33):
        for d in range(0, 7):
            xc = 6 + u + d
            yc = 13 + y_slope(u) + d

            # Outlines around exposed cushion top edges
            if d == 0:
                col = teal[1] if 0 < u < 32 else teal[0]
            elif u == 0:
                col = teal[0]
            elif u == 32:
                col = teal[0]
            elif d == 6:
                # Rounded front-top crease highlight
                col = teal[5] if u < 20 else teal[4]
            else:
                # Top plane shading (top-left lit)
                if d <= 2 and u < 22:
                    col = teal[5] if (d == 1 and 2 <= u <= 14) else teal[4]
                elif u > 26 or d == 5:
                    col = teal[3]
                else:
                    col = teal[4]
            put(px, w, h, xc, yc, col)

    # Button-tuft dimples across the wide teal cushion top plane
    for u_tuft in (6, 16, 25):
        xt = 6 + u_tuft + 3
        yt = 13 + y_slope(u_tuft) + 3
        put(px, w, h, xt, yt, teal[2])
        put(px, w, h, xt + 1, yt, teal[1])
        put(px, w, h, xt + 1, yt + 1, teal[5])

    # Left side thickness of teal cushion (u = 0, d = 0..6)
    for d in range(0, 7):
        xc = 6 + d
        yc = 13 + d
        put(px, w, h, xc, yc + 1, teal[0] if d == 0 else teal[3])
        put(px, w, h, xc, yc + 2, teal[0] if d == 0 else teal[2])
        put(px, w, h, xc, yc + 3, teal[0])

    # Long front thickness of teal cushion (d = 6, u = 0..32)
    for u in range(0, 33):
        xc = 12 + u
        yc = 19 + y_slope(u)
        if u == 0 or u == 32:
            put(px, w, h, xc, yc + 1, teal[0])
            put(px, w, h, xc, yc + 2, teal[0])
            put(px, w, h, xc, yc + 3, teal[0])
        else:
            put(px, w, h, xc, yc + 1, teal[3] if u < 18 else teal[2])
            put(px, w, h, xc, yc + 2, teal[2] if u < 15 else teal[1])
            put(px, w, h, xc, yc + 3, teal[0])

    return img


def draw_oasis_grain_scoop_chair():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = RAMPS["wood"]        # 0..6 wooden armchair frame, plain armrests, 4 legs
    brass = RAMPS["yellow"]     # 0..5 deep curved brass grain scoop seat
    shadow = RAMPS["asphalt"]   # 0..1 contact shadow

    # 1. Ground contact shadows under all four legs
    # Leg 1 (Front-Left, x=4..7, y_foot=27)
    hline(px, w, h, 3, 8, 27, shadow[1])
    hline(px, w, h, 4, 7, 27, shadow[0])
    hline(px, w, h, 4, 8, 28, shadow[1])

    # Leg 2 (Back-Left, x=12..14, y_foot=24)
    hline(px, w, h, 11, 15, 24, shadow[1])
    hline(px, w, h, 12, 14, 24, shadow[0])
    hline(px, w, h, 12, 14, 25, shadow[1])

    # Leg 3 (Front-Right, x=16..19, y_foot=29)
    hline(px, w, h, 15, 20, 29, shadow[1])
    hline(px, w, h, 16, 19, 29, shadow[0])
    hline(px, w, h, 16, 20, 30, shadow[1])

    # Leg 4 (Back-Right, x=25..28, y_foot=25)
    hline(px, w, h, 24, 29, 25, shadow[1])
    hline(px, w, h, 25, 28, 25, shadow[0])
    hline(px, w, h, 25, 28, 26, shadow[1])

    # 2. Rear & Front-Left Wooden Legs (drawn before scoop overhang)
    # Leg 2: Back-Left leg (x=12..14, y=17..24) clearly visible under scoop
    for y in range(17, 25):
        put(px, w, h, 12, y, wood[0])
        put(px, w, h, 13, y, wood[0] if y == 24 else (wood[2] if y < 20 else wood[3]))
        put(px, w, h, 14, y, wood[0])

    # Leg 4: Back-Right leg (x=25..28, y=16..25)
    for y in range(16, 26):
        put(px, w, h, 25, y, wood[0])
        put(px, w, h, 26, y, wood[0] if y == 25 else (wood[3] if y < 19 else wood[4]))
        put(px, w, h, 27, y, wood[0] if y == 25 else wood[2])
        put(px, w, h, 28, y, wood[0])

    # Leg 1: Front-Left leg (x=4..7, y=17..27)
    for y in range(17, 28):
        put(px, w, h, 4, y, wood[0])
        put(px, w, h, 5, y, wood[0] if y == 27 else (wood[3] if y < 19 else wood[5]))
        put(px, w, h, 6, y, wood[0] if y == 27 else (wood[2] if y < 19 else wood[3]))
        put(px, w, h, 7, y, wood[0])

    # 3. Wooden Chair Backrest (x=13..28, y=2..16) with wide scoop-handle central splat
    # Left rear stile (x=13..15, y=2..11)
    for y in range(2, 12):
        put(px, w, h, 13, y, wood[0])
        put(px, w, h, 14, y, wood[0] if y == 2 else wood[5])
        put(px, w, h, 15, y, wood[0] if (y == 2 or 6 <= y <= 10) else wood[4])

    # Right rear stile (x=25..28, y=5..16, continuous with Back-Right leg)
    for y in range(5, 17):
        put(px, w, h, 25, y, wood[0] if (y == 5 or 7 <= y <= 13) else wood[4])
        put(px, w, h, 26, y, wood[0] if y == 5 else wood[4])
        put(px, w, h, 27, y, wood[0] if y == 5 else wood[2])
        put(px, w, h, 28, y, wood[0])

    # Gently arched 3/4 top rail of backrest (x=13..28)
    for x in range(13, 29):
        yr = 2 + ((x - 13) * 3 // 15)
        if 17 <= x <= 22:
            yr -= 1  # subtle paddle-arch crest
        put(px, w, h, x, yr, wood[0])
        if 13 < x < 28:
            # 3/4 visible top plane of wooden top rail
            put(px, w, h, x, yr + 1, wood[6] if x < 21 else wood[5])
            put(px, w, h, x, yr + 2, wood[5] if x < 21 else wood[4])
            put(px, w, h, x, yr + 3, wood[3] if x < 22 else wood[2])
            if x in (16, 24):
                put(px, w, h, x, yr + 4, wood[0])  # top border of open chair-back slat gaps

    # Wide wooden scoop-handle central back splat (x=17..23, leaving x=16 & x=24 open daylight gaps)
    for x in range(17, 24):
        y_start = 5 + ((x - 17) * 2 // 6)
        for y in range(y_start, 14):
            if x in (17, 23):
                put(px, w, h, x, y, wood[0])
            elif x == 18:
                put(px, w, h, x, y, wood[5])
            elif x in (19, 20):
                put(px, w, h, x, y, wood[4])
            elif x == 21:
                put(px, w, h, x, y, wood[3])
            else:
                put(px, w, h, x, y, wood[2])
    # Carved vertical handle grain accent on central splat
    vline(px, w, h, 20, 6, 10, wood[5])
    vline(px, w, h, 21, 7, 11, wood[2])

    # 4. Far-Left Plain Wooden Armrest & Front-Left Support Post
    # Front-left post (x=4..6, y=12..17)
    for y in range(12, 18):
        put(px, w, h, 4, y, wood[0])
        put(px, w, h, 5, y, wood[5])
        put(px, w, h, 6, y, wood[0])

    # Far plain wooden armrest bar (x=4..14, slanting from (14,7) to (4,10))
    for x in range(4, 15):
        ya = 10 - ((x - 4) * 3 // 10)
        put(px, w, h, x, ya, wood[0])
        if x in (4, 14):
            put(px, w, h, x, ya + 1, wood[0])
            put(px, w, h, x, ya + 2, wood[0])
        else:
            put(px, w, h, x, ya + 1, wood[6] if x < 10 else wood[5])
            put(px, w, h, x, ya + 2, wood[5] if x < 10 else wood[4])
            put(px, w, h, x, ya + 3, wood[0])

    # 5. Deep Curved Brass Grain Scoop Seat (cradled inside the wooden chair frame)
    # Upper/rear curved rim y_top[x] and front open U-lip / side belly y_bot[x]
    y_top_map = {
        4: 16,
        5: 15,
        6: 14,
        7: 13,
        8: 13,
        9: 12,
        10: 12,
        11: 11,
        12: 11,
        13: 10,
        14: 10,
        15: 10,
        16: 10,
        17: 10,
        18: 11,
        19: 11,
        20: 11,
        21: 12,
        22: 12,
        23: 13,
        24: 14,
    }
    # Front open U-shaped scoop mouth rim (x=4..16)
    y_front_rim = {
        4: 16,
        5: 17,
        6: 18,
        7: 19,
        8: 19,
        9: 19,
        10: 19,
        11: 18,
        12: 18,
        13: 17,
        14: 17,
        15: 16,
        16: 16,
    }

    # Draw deep concave interior of the brass grain scoop (x=5..23)
    for x in range(5, 24):
        yt = y_top_map[x]
        yb = y_front_rim[x] if x <= 16 else (17 + ((x - 17) // 3))

        for y in range(yt, yb + 1):
            if y == yt:
                put(px, w, h, x, y, brass[0])
            elif y == yt + 1:
                # Gleaming rolled top brass rim of the grain scoop hood & left wall
                put(px, w, h, x, y, brass[5] if 11 <= x <= 18 else brass[4])
            else:
                # Concave cylindrical interior shading (top-left light hits far inner-right wall;
                # near inner-left wall and deep diagonal trough crease sit in rich brass shadow)
                # Trough axis runs roughly along (x + 2*y == 44)
                axis_dist = (x + 2 * y) - 44
                if x <= 11 and y == yt + 2:
                    # Inner-left overhang undercut
                    col = brass[2]
                elif -1 <= axis_dist <= 2 and y >= yt + 3:
                    # Deepest hollow curved bottom of the scoop trough
                    col = brass[1] if 0 <= axis_dist <= 1 else brass[2]
                elif axis_dist < -1:
                    # Upper-rear inner curved wall facing toward top-left light
                    if axis_dist <= -5 and 12 <= x <= 20:
                        col = brass[5]
                    elif axis_dist <= -3:
                        col = brass[4]
                    else:
                        col = brass[3]
                else:
                    # Rising forward toward the open scoop lip
                    col = brass[2] if axis_dist <= 4 else brass[3]
                put(px, w, h, x, y, col)

    # Rolled open U-shaped front cutaway brass scoop lip & curved underside chin (x=4..15)
    for x in range(4, 16):
        yr = y_front_rim[x]
        if x == 4:
            put(px, w, h, x, yr, brass[0])
            put(px, w, h, x, yr + 1, brass[0])
        else:
            # Bright metallic rolled front lip edge
            put(px, w, h, x, yr, brass[5] if 6 <= x <= 10 else brass[4])
            # Curved brass under-lip / chin
            put(px, w, h, x, yr + 1, brass[2] if x < 10 else brass[1])
            put(px, w, h, x, yr + 2, brass[0])

    # Exterior curved right brass belly of the deep scoop (x=19..24, visible under near armrest)
    for x in range(19, 25):
        y_belly_bot = 20 - ((x - 19) * 2 // 5)
        put(px, w, h, x, y_belly_bot - 3, brass[3])
        put(px, w, h, x, y_belly_bot - 2, brass[2])
        put(px, w, h, x, y_belly_bot - 1, brass[1])
        put(px, w, h, x, y_belly_bot, brass[0])
    vline(px, w, h, 24, 14, 18, brass[0])

    # 6. Right Wooden Side Stretcher Rail, Near-Right Plain Armrest & Front-Right Post/Leg
    # Wooden side rail connecting Front-Right leg (x=19, y=20) to Back-Right leg (x=25, y=18)
    for x in range(19, 26):
        ys = 20 - ((x - 19) * 2 // 6)
        put(px, w, h, x, ys, wood[0])
        put(px, w, h, x, ys + 1, wood[3] if x < 23 else wood[2])
        put(px, w, h, x, ys + 2, wood[0])

    # Leg 3 & Front-Right Armrest Support Post (x=16..19, y=16..29)
    for y in range(16, 30):
        put(px, w, h, 16, y, wood[0])
        if y == 29:
            put(px, w, h, 17, y, wood[0])
            put(px, w, h, 18, y, wood[0])
        elif y == 20:
            # Crisp mortise joint line at seat frame level
            put(px, w, h, 17, y, wood[2])
            put(px, w, h, 18, y, wood[1])
        else:
            put(px, w, h, 17, y, wood[5] if y < 20 else wood[4])
            put(px, w, h, 18, y, wood[3] if y < 20 else wood[2])
        put(px, w, h, 19, y, wood[0])

    # Near-Right Plain Wooden Armrest Bar (x=15..27, slanting from (27,10) to (15,13))
    for x in range(15, 28):
        yb = 13 - ((x - 15) * 3 // 12)
        put(px, w, h, x, yb, wood[0])
        if x in (15, 27):
            put(px, w, h, x, yb + 1, wood[0])
            put(px, w, h, x, yb + 2, wood[0])
            put(px, w, h, x, yb + 3, wood[0])
        else:
            # Flat 3/4 top plane of plain wooden armrest
            put(px, w, h, x, yb + 1, wood[6] if x < 21 else wood[5])
            put(px, w, h, x, yb + 2, wood[5] if x < 22 else wood[4])
            # Side face thickness of armrest
            put(px, w, h, x, yb + 3, wood[3] if x < 22 else wood[2])
            put(px, w, h, x, yb + 4, wood[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sandstone-beetle-wing-bench", (48, 32), draw_sandstone_beetle_wing_bench()),
        ("fa-oasis-grain-scoop-chair", (32, 32), draw_oasis_grain_scoop_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()