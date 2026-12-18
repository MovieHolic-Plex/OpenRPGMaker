import math
import os
import sys
from PIL import Image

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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_rocking_horse_statue():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    gl = PAL["glass"]
    bl = PAL["blue"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tl = PAL["tile"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under plinth and snow drifts
    hline(img, 3, 44, 30, cw[0])
    hline(img, 6, 41, 30, tl[1])
    hline(img, 2, 15, 29, cw[0])
    hline(img, 34, 45, 29, cw[0])

    # 2. Rectangular ice plinth (3/4 top plane y=19..24, front face y=25..29)
    # Top plane of rectangular plinth
    hline(img, 6, 41, 19, gl[1])
    for y in range(20, 24):
        put(img, 5, y, gl[1])
        put(img, 42, y, gl[0])
        for x in range(6, 42):
            if x < 16:
                c = gl[5]
            elif x < 31:
                c = gl[4]
            else:
                c = gl[3]
            if y == 20 and x < 28:
                c = gl[6]
            put(img, x, y, c)

    # Cast shadow of horse & rocker on plinth top plane
    hline(img, 10, 37, 22, gl[2])
    hline(img, 12, 35, 23, gl[2])
    hline(img, 16, 30, 21, gl[2])

    # Crisp specular bevel separating top plane and front vertical face
    put(img, 5, 24, gl[1])
    hline(img, 6, 26, 24, cw[5])
    hline(img, 27, 37, 24, gl[6])
    hline(img, 38, 41, 24, gl[5])
    put(img, 42, 24, gl[0])

    # Front vertical face of rectangular plinth (y=25..29)
    for y in range(25, 29):
        put(img, 5, y, gl[1])
        put(img, 42, y, gl[0])
        for x in range(6, 42):
            if x < 15:
                c = gl[4]
            elif x < 30:
                c = gl[3]
            else:
                c = gl[2]
            # Diagonal ice refraction streaks
            if (x + y) % 9 in (0, 1) and x < 36:
                c = gl[5] if x < 22 else gl[4]
            elif (x + y) % 9 == 5:
                c = gl[2] if x < 26 else gl[1]
            put(img, x, y, c)
    # Recessed carved rectangular border detail on front plinth face
    hline(img, 15, 33, 26, gl[2])
    hline(img, 15, 32, 27, gl[5])
    hline(img, 5, 42, 29, gl[0])

    # 3. Dark opening above the curved rocker (enclosed arch x=16..30, y=15..20)
    for y in range(15, 21):
        for x in range(16, 31):
            put(img, x, y, ink[0])
    # Inner dark-ice refraction rim framing the opening
    hline(img, 17, 29, 16, gl[1])
    vline(img, 17, 16, 19, gl[1])
    vline(img, 29, 16, 19, gl[0])
    put(img, 18, 16, gl[1])
    put(img, 28, 16, gl[0])
    for y in range(17, 20):
        for x in range(18, 29):
            c = ink[0] if y < 19 else gl[0]
            put(img, x, y, c)

    # 4. Curved ice rocker (x=6..41) with visible 3/4 top bevel and front face
    for x in range(6, 42):
        dx = abs(x - 23.5)
        lift = 0
        if dx > 6.5:
            lift = int(round(((dx - 6.5) ** 2) / 21.0))
        y_top = 20 - lift
        # 3/4 top surface of rocker (2px thick) + front edge + dark outline
        top_hi = cw[5] if x < 22 else (gl[6] if x < 33 else gl[5])
        mid_c = gl[5] if x < 20 else (gl[4] if x < 34 else gl[3])
        front_c = gl[3] if x < 24 else gl[2]
        out_c = gl[1] if x < 20 else gl[0]

        put(img, x, y_top - 1, gl[1] if x < 24 else gl[0])
        put(img, x, y_top, top_hi)
        put(img, x, y_top + 1, mid_c)
        put(img, x, y_top + 2, front_c)
        put(img, x, y_top + 3, out_c)

    # Rolled scroll tips on left & right ends of curved rocker
    for x, side in ((6, "L"), (7, "L"), (40, "R"), (41, "R")):
        put(img, x, 14, gl[1] if side == "L" else gl[0])
        put(img, x, 15, cw[5] if side == "L" else gl[5])
        put(img, x, 16, gl[5] if side == "L" else gl[3])
        put(img, 5 if side == "L" else 42, 15, gl[1] if side == "L" else gl[0])
        put(img, 5 if side == "L" else 42, 16, gl[1] if side == "L" else gl[0])

    # 5. Pale blue ice horse body, legs, neck, head, swept mane, tail
    # Front legs planted on left curve of rocker (x=10..17, y=13..20)
    front_leg_rows = [
        (13, 12, 17),
        (14, 11, 17),
        (15, 11, 17),
        (16, 10, 16),
        (17, 10, 16),
        (18, 10, 16),
        (19, 10, 15),
    ]
    for y, x0, x1 in front_leg_rows:
        put(img, x0, y, gl[1])
        put(img, x0 + 1, y, cw[5] if y < 17 else gl[6])
        for x in range(x0 + 2, x1 - 1):
            put(img, x, y, gl[5] if x < x0 + 4 else gl[4])
        put(img, x1 - 1, y, gl[3])
        put(img, x1, y, gl[1])
    # Front leg separation crease
    vline(img, 13, 15, 18, gl[2])

    # Hind legs planted on right curve of rocker (x=29..36, y=13..20)
    hind_leg_rows = [
        (13, 29, 35),
        (14, 29, 35),
        (15, 30, 36),
        (16, 30, 36),
        (17, 30, 36),
        (18, 31, 36),
        (19, 31, 36),
    ]
    for y, x0, x1 in hind_leg_rows:
        put(img, x0, y, gl[1])
        put(img, x0 + 1, y, gl[5])
        for x in range(x0 + 2, x1 - 1):
            put(img, x, y, gl[4] if x < x0 + 3 else gl[3])
        put(img, x1 - 1, y, gl[2])
        put(img, x1, y, gl[0])
    vline(img, 33, 15, 18, gl[2])

    # Horse barrel / torso (3/4 top plane y=9..12, shaded side/belly y=13..15)
    torso_rows = [
        (9, 14, 34),
        (10, 13, 35),
        (11, 12, 36),
        (12, 12, 36),
        (13, 12, 35),
        (14, 13, 35),
        (15, 14, 34),
    ]
    for y, x0, x1 in torso_rows:
        put(img, x0, y, gl[1])
        put(img, x1, y, gl[0])
        for x in range(x0 + 1, x1):
            if y == 9:
                c = gl[1] if 29 <= x <= 34 else gl[6]
            elif y <= 11:
                # Clear 3/4 top plane of horse back & rump
                c = cw[5] if x < 21 else (gl[6] if x < 31 else gl[5])
            elif y == 12:
                c = gl[5] if x < 25 else gl[4]
            elif y <= 14:
                c = gl[5] if x < 17 else (gl[4] if x < 28 else gl[3])
            else:
                c = gl[2]
            put(img, x, y, c)
    hline(img, 16, 30, 15, gl[1])
    hline(img, 29, 33, 9, gl[1])

    # Sculpted ice tail sweeping out right (x=35..43, y=9..17)
    tail_rows = [
        (9, 35, 39),
        (10, 35, 41),
        (11, 36, 42),
        (12, 36, 43),
        (13, 37, 43),
        (14, 38, 43),
        (15, 38, 42),
        (16, 39, 41),
    ]
    for y, x0, x1 in tail_rows:
        for x in range(x0, x1 + 1):
            if x == x1 or y == 16 or (y == 9 and x >= 36):
                c = gl[0] if x >= 39 else gl[1]
            elif y <= 11:
                c = gl[6] if x < 39 else gl[5]
            elif y <= 13:
                c = gl[4] if x < 40 else gl[3]
            else:
                c = gl[3] if x == x0 else gl[2]
            put(img, x, y, c)
    put(img, 35, 10, gl[6])
    put(img, 36, 10, cw[5])

    # Neck & chest rising up-left (x=10..18, y=5..12)
    neck_rows = [
        (5, 11, 16),
        (6, 10, 17),
        (7, 10, 17),
        (8, 11, 18),
        (9, 11, 18),
        (10, 11, 18),
        (11, 12, 18),
    ]
    for y, x0, x1 in neck_rows:
        put(img, x0, y, gl[1])
        for x in range(x0 + 1, x1):
            if x <= x0 + 2:
                c = cw[5]
            elif x <= x0 + 4:
                c = gl[6]
            else:
                c = gl[4]
            put(img, x, y, c)
        put(img, x1, y, gl[2])

    # Horse head & ears in 3/4 top-down view (x=7..15, y=1..9)
    # Two pointed ice ears
    put(img, 11, 1, gl[1])
    put(img, 12, 1, gl[1])
    put(img, 11, 2, gl[1])
    put(img, 12, 2, cw[5])
    put(img, 14, 1, gl[1])
    put(img, 15, 1, gl[1])
    put(img, 14, 2, gl[6])
    put(img, 15, 2, gl[1])

    head_rows = [
        (3, 10, 15),
        (4, 9, 15),
        (5, 8, 14),
        (6, 7, 14),
        (7, 7, 13),
        (8, 7, 12),
        (9, 8, 11),
    ]
    for y, x0, x1 in head_rows:
        for x in range(x0, x1 + 1):
            if x == x0 or y == 3 and x in (10, 13):
                c = gl[1]
            elif y == 9 or (y == 8 and x >= 10):
                c = gl[1]
            elif x <= x0 + 2 and y <= 6:
                # Lit 3/4 top nasal bridge / forehead plane
                c = cw[5]
            elif y <= 6:
                c = gl[6]
            else:
                c = gl[4] if x < 10 else gl[3]
            put(img, x, y, c)
    # Carved eye and muzzle nostril
    put(img, 11, 5, gl[0])
    put(img, 11, 4, cw[5])
    put(img, 8, 7, gl[1])

    # Swept mane: 3 bold sculpted ice locks streaming backward (x=15..23, y=2..9)
    mane_locks = [
        # (y_top, x_start, x_tip)
        (2, 15, 22),
        (5, 15, 23),
        (7, 16, 21),
    ]
    for y0, xs, xt in mane_locks:
        hline(img, xs, xt - 1, y0, gl[1])
        hline(img, xs, xt - 1, y0 + 1, cw[5])
        hline(img, xs + 1, xt, y0 + 2, bl[5])
        put(img, xt, y0 + 1, gl[1])
        put(img, xt + 1 if xt < 23 else xt, y0 + 2, gl[1])
        hline(img, xs + 1, xt - 1, y0 + 3 if y0 < 7 else y0 + 2, bl[2])
    # Refine mane silhouettes and bright ridges
    hline(img, 15, 21, 3, cw[5])
    hline(img, 16, 22, 4, bl[4])
    hline(img, 16, 21, 5, bl[2])
    hline(img, 16, 22, 6, cw[5])
    hline(img, 16, 22, 7, bl[4])
    hline(img, 17, 20, 8, bl[5])
    hline(img, 17, 20, 9, bl[2])
    put(img, 22, 3, gl[1])
    put(img, 23, 6, gl[1])
    put(img, 21, 8, gl[1])

    # 6. Square saddle on horse back (x=20..28, y=7..15)
    # 3/4 rectangular/square top seat plane (y=8..11) with pommel & cantle
    hline(img, 20, 28, 7, bl[1])
    for y in range(8, 11):
        put(img, 20, y, bl[1])
        put(img, 28, y, bl[0])
        for x in range(21, 28):
            if x == 21 or y == 8:
                c = cw[5]
            elif x == 27:
                c = bl[5]
            else:
                c = bl[4]
            put(img, x, y, c)
    # Front edge bevel of square saddle seat
    hline(img, 20, 28, 11, cw[5])
    put(img, 20, 11, bl[1])
    put(img, 28, 11, bl[0])

    # Square hanging side flap of saddle (x=21..27, y=12..15)
    for y in range(12, 15):
        put(img, 21, y, bl[1])
        put(img, 27, y, bl[0])
        for x in range(22, 27):
            if x == 22:
                c = bl[5]
            elif y == 14 or x == 26:
                c = bl[2]
            else:
                c = bl[3]
            put(img, x, y, c)
    hline(img, 21, 27, 15, bl[0])

    # 7. Snow drifts partially burying left & right ends of plinth/rocker base
    # Left snow drift (x=2..15, y=21..29)
    left_snow = [
        (21, 5, 11),
        (22, 4, 13),
        (23, 3, 14),
        (24, 2, 15),
        (25, 2, 15),
        (26, 2, 14),
        (27, 2, 14),
        (28, 3, 13),
        (29, 4, 12),
    ]
    for y, x0, x1 in left_snow:
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 29 or (y == 21) or (y == 22 and x in (4, 12, 13)):
                c = cw[0]
            elif y <= 24:
                c = wh[6] if x < 11 else wh[5]
            elif y <= 26:
                c = cw[4] if x < 10 else cw[3]
            else:
                c = cw[3] if x < 8 else cw[2]
            put(img, x, y, c)
    hline(img, 5, 11, 22, wh[6])
    hline(img, 4, 12, 23, wh[6])

    # Right snow drift (x=34..45, y=23..29)
    right_snow = [
        (23, 37, 43),
        (24, 35, 44),
        (25, 34, 45),
        (26, 34, 45),
        (27, 34, 45),
        (28, 35, 44),
        (29, 36, 43),
    ]
    for y, x0, x1 in right_snow:
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (23, 29) or (y == 24 and x in (35, 36, 44)):
                c = cw[0]
            elif y <= 25:
                c = wh[6] if x < 40 else wh[5]
            elif y == 26:
                c = cw[4] if x < 41 else cw[3]
            else:
                c = cw[2]
            put(img, x, y, c)
    hline(img, 37, 42, 24, wh[6])

    return img


def draw_snow_capped_beekeeper_skep():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = PAL["straw"]
    yl = PAL["yellow"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]

    # 1. Soft opaque contact shadow at ground level (y=28..30)
    hline(img, 5, 26, 30, cw[0])
    hline(img, 3, 28, 29, cw[0])
    hline(img, 6, 25, 29, st[0])
    hline(img, 4, 27, 28, st[0])

    # 2. Three wide golden straw coils curved downward in 3/4 perspective
    # Coils stacked from y=10 down to ground level y=28
    coil_specs = [
        # (idx, y_edge_start, half_width)
        (0, 10, 11.5),
        (1, 16, 12.5),
        (2, 22, 13.0),
    ]

    for idx, y_start, hw in coil_specs:
        # 6 rows thick per wide coil (r = 0..5)
        for r in range(6):
            # Scalloped rounded profile per coil
            bulge = 0.6 if r in (2, 3) else (0.2 if r in (1, 4) else -0.4)
            w_cur = hw + bulge
            x_left = int(round(15.5 - w_cur))
            x_right = int(round(15.5 + w_cur))
            for x in range(x_left, x_right + 1):
                nx = (x - 15.5) / max(1.0, hw)
                # 3/4 downward front elliptic arc (+2px in center)
                arc = int(round(2.0 * max(0.0, 1.0 - nx * nx)))
                y = y_start + r + arc

                if x == x_left or x == x_right:
                    c = st[0] if x > 15 else yl[0]
                elif r == 0:
                    c = yl[1] if x < 14 else st[0]
                elif r == 5:
                    c = st[0] if idx == 2 else yl[0]
                elif r == 1:
                    if x < 13:
                        c = yl[5]
                    elif x < 19:
                        c = yl[4]
                    elif x < 24:
                        c = yl[3]
                    else:
                        c = yl[2]
                elif r == 2:
                    if x < 12:
                        c = yl[4]
                    elif x < 19:
                        c = yl[3]
                    elif x < 24:
                        c = st[3]
                    else:
                        c = yl[1]
                elif r == 3:
                    if x < 11:
                        c = yl[3]
                    elif x < 18:
                        c = yl[2]
                    elif x < 23:
                        c = st[2]
                    else:
                        c = yl[1]
                else:  # r == 4
                    if x < 12:
                        c = yl[2]
                    elif x < 19:
                        c = yl[1]
                    else:
                        c = st[1]

                # Subtle diagonal woven binding stitches across golden straw coils
                if x_left + 1 < x < x_right - 1 and r in (2, 3):
                    if (x + idx * 2 + (1 if r == 3 else 0)) % 4 == 0:
                        if x < 15 and r == 2:
                            c = yl[5]
                        elif r == 3:
                            c = yl[1] if x < 19 else st[1]

                put(img, x, y, c)

    # Ensure crisp bottom outline of lowest coil on ground
    for x in range(3, 29):
        nx = (x - 15.5) / 13.0
        arc = int(round(2.0 * max(0.0, 1.0 - nx * nx)))
        y_bot = 22 + 5 + arc
        if 3 <= x <= 28:
            put(img, x, y_bot, st[0])

    # 3. Single dark entrance at ground level (centered x=12..19, y=23..29)
    for y in range(23, 30):
        for x in range(11, 20):
            dx = abs(x - 15.0)
            # Outer straw tunnel rim
            if y == 23 and dx <= 2.5:
                put(img, x, y, yl[0])
            elif y == 24 and dx <= 3.5:
                if dx >= 2.5:
                    put(img, x, y, yl[3] if x < 15 else st[0])
                else:
                    put(img, x, y, yl[0])
            elif 25 <= y <= 28 and dx <= 4.0:
                if dx >= 3.0:
                    put(img, x, y, yl[2] if x < 15 else st[0])
                elif dx >= 2.2 and y == 25:
                    put(img, x, y, wd[0])
                else:
                    # Deep dark opening interior
                    put(img, x, y, dw[0] if y < 28 else wd[0])
            elif y == 29 and dx <= 3.0:
                put(img, x, y, dw[0] if dx <= 2.0 else st[0])
    # Lit top-left lip on the braided entrance arch
    put(img, 13, 23, yl[3])
    put(img, 14, 23, yl[4])
    put(img, 12, 24, yl[4])

    # 4. Lopsided white snow cap (3/4 top plane y=2..15, higher on left, heavy droop on right)
    for x in range(4, 29):
        # Dome top profile with small skep crown bump around x=14..17
        dx_top = (x - 15.5) / 11.8
        if abs(dx_top) > 1.0:
            continue
        y_top = int(round(9.0 - 6.5 * math.sqrt(max(0.0, 1.0 - dx_top * dx_top))))
        if 14 <= x <= 17:
            y_top = min(y_top, 2)

        # Lopsided bottom snow edge: high on left (y~10), drooping low on right (y~15..16)
        t = (x - 4.0) / 24.0
        lopsided_drop = 10.0 + 5.2 * (t ** 1.35)
        # Soft organic snow wave in middle & plump right overhang
        wave = 0.8 * math.sin((x - 5) * 0.55)
        y_bot = int(round(lopsided_drop + wave))
        if x in (4, 5):
            y_bot = min(y_bot, 10)
        if x == 28:
            y_top = max(y_top, 10)
            y_bot = 14

        if y_top > y_bot:
            continue

        # Cast shadow of snow cap onto golden coil just below snow lip
        if 5 <= x <= 26:
            put(img, x, y_bot + 1, yl[0] if x < 17 else st[0])

        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot or x == 4 or x == 28:
                c = cw[0]
            elif (x == 5 and y >= y_top) or (x == 27 and (y <= y_top + 1 or y >= y_bot)):
                c = cw[0]
            else:
                # 3/4 top-left lit snow dome shading
                if y >= y_bot - 1:
                    c = cw[3] if x < 15 else (cw[2] if x < 22 else cw[1])
                elif y >= y_bot - 2 and x >= 18:
                    c = cw[3] if x < 23 else cw[2]
                elif x < 17 and y <= y_top + 5:
                    c = wh[6]
                elif x < 21 and y <= y_top + 6:
                    c = wh[5]
                elif x < 24:
                    c = cw[4]
                else:
                    c = cw[3]
            put(img, x, y, c)

    # Clean outline continuity along snow cap perimeter
    for x in range(5, 28):
        for y in range(2, 17):
            r, g, b, a = img.getpixel((x, y))
            if a == 255 and (r, g, b) in {c[:3] for c in (wh[6], wh[5], cw[4], cw[3], cw[2], cw[1])}:
                for nx_off, ny_off in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if img.getpixel((x + nx_off, y + ny_off))[3] == 0:
                        put(img, x, y, cw[0])
                        break

    # Tiny ground snow tufts flanking bottom corners
    for px_x, px_y, col in (
        (2, 28, cw[0]), (3, 27, cw[0]), (4, 27, cw[0]),
        (3, 28, wh[6]), (4, 28, cw[4]), (2, 29, cw[0]), (3, 29, cw[0]),
        (27, 27, cw[0]), (28, 27, cw[0]), (29, 28, cw[0]),
        (27, 28, cw[4]), (28, 28, cw[3]), (28, 29, cw[0]), (29, 29, cw[0]),
    ):
        put(img, px_x, px_y, col)

    return img


def draw_frozen_scarf_loop():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rd = PAL["red"]
    mp = PAL["maple"]
    cr = PAL["cream"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    ink = PAL["ink"]

    # 1. Snow patch base on ground (x=1..30, y=21..30)
    for y in range(21, 31):
        for x in range(1, 31):
            dx = (x - 15.5) / 14.5
            dy = (y - 25.8) / 4.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.80 or y == 30 or (y == 21 and abs(x - 15.5) > 7):
                    c = cw[0]
                elif y >= 29:
                    c = cw[2]
                elif y == 28:
                    c = cw[3] if x < 18 else cw[2]
                elif x < 15 and y <= 25:
                    c = wh[6]
                elif x < 22 and y <= 26:
                    c = wh[5]
                else:
                    c = cw[4]
                put(img, x, y, c)

    # Contact shadow on the snow under scarf crossover & splayed feet
    hline(img, 8, 23, 22, cw[1])
    hline(img, 9, 22, 23, cw[0])
    hline(img, 4, 13, 27, cw[1])
    hline(img, 18, 27, 27, cw[1])
    hline(img, 5, 11, 28, cw[1])
    hline(img, 20, 26, 28, cw[1])

    # 2. Cream-striped fringed ends splayed flat on the snow as feet (left & right)
    # Left foot splaying down-left from (13, 20) to (3, 27)
    for y in range(20, 29):
        for x in range(3, 16):
            # Local coordinates along left foot axis pointing down-left (-0.82, +0.57)
            dx = x - 13.5
            dy = y - 20.5
            along = -dx * 0.80 + dy * 0.60
            perp = dx * 0.60 + dy * 0.80
            half_w = 2.4 + 0.10 * along
            if 0.0 <= along <= 9.6 and abs(perp) <= half_w:
                is_edge = (
                    abs(perp) >= half_w - 0.75
                    or along >= 9.0
                )
                # Pattern along foot: red -> cream stripe 1 -> red -> cream stripe 2 -> red hem
                if 2.3 <= along < 4.3 or 6.1 <= along < 8.1:
                    if is_edge:
                        c = cr[0]
                    elif perp < -0.5:
                        c = cr[6]
                    elif perp < 1.0:
                        c = cr[5]
                    else:
                        c = cr[4]
                else:
                    if is_edge:
                        c = rd[0]
                    elif perp < -0.4:
                        c = rd[4]
                    elif perp < 1.0:
                        c = rd[3]
                    else:
                        c = rd[2]
                put(img, x, y, c)

    # Right foot splaying down-right from (18, 20) to (28, 27)
    for y in range(20, 29):
        for x in range(16, 29):
            dx = x - 17.5
            dy = y - 20.5
            along = dx * 0.80 + dy * 0.60
            perp = -dx * 0.60 + dy * 0.80
            half_w = 2.4 + 0.10 * along
            if 0.0 <= along <= 9.6 and abs(perp) <= half_w:
                is_edge = (
                    abs(perp) >= half_w - 0.75
                    or along >= 9.0
                )
                if 2.3 <= along < 4.3 or 6.1 <= along < 8.1:
                    if is_edge:
                        c = cr[0]
                    elif perp < -0.5:
                        c = cr[5]
                    elif perp < 1.0:
                        c = cr[4]
                    else:
                        c = cr[3]
                else:
                    if is_edge:
                        c = rd[0]
                    elif perp < -0.4:
                        c = rd[3]
                    elif perp < 1.0:
                        c = rd[2]
                    else:
                        c = rd[1]
                put(img, x, y, c)

    # Distinct splayed cream fringe tassels on snow as toes (4 per foot)
    left_tassels = [
        [(4, 24, cr[6]), (3, 24, cr[5]), (2, 25, cr[0])],
        [(5, 25, cr[6]), (4, 26, cr[5]), (3, 26, cr[0])],
        [(6, 26, cr[5]), (5, 27, cr[4]), (4, 28, cr[0])],
        [(8, 27, cr[5]), (7, 28, cr[3]), (6, 28, cr[0])],
    ]
    for strand in left_tassels:
        for tx, ty, tc in strand:
            put(img, tx, ty, tc)

    right_tassels = [
        [(27, 24, cr[5]), (28, 24, cr[4]), (29, 25, cr[0])],
        [(26, 25, cr[5]), (27, 26, cr[4]), (28, 26, cr[0])],
        [(25, 26, cr[4]), (26, 27, cr[3]), (27, 28, cr[0])],
        [(23, 27, cr[4]), (24, 28, cr[2]), (25, 28, cr[0])],
    ]
    for strand in right_tassels:
        for tx, ty, tc in strand:
            put(img, tx, ty, tc)

    # 3. Stiff red scarf standing in one broad loop (x=5..26, y=2..21)
    # Outer loop covers broad 3/4 top ribbon surface (y=2..8) + thick front arch & crossover
    for y in range(2, 23):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.6
            dy = (y - 12.0) / 10.2
            r_out = dx * dx + dy * dy
            if r_out > 1.0:
                continue

            # Inner opening boundary (shifted down in Y so top 3/4 plane is 6px tall!)
            idx = (x - 15.5) / 5.8
            idy = (y - 13.7) / 4.8
            r_in = idx * idx + idy * idy

            if r_in < 1.0:
                # Dark opening inside the broad loop
                if r_in >= 0.72:
                    c = rd[0]
                elif y >= 17:
                    # Subtle inner bottom wall curve inside dark tunnel
                    c = mp[1] if x < 17 else rd[0]
                elif y == 16 or abs(x - 15.5) > 3.8:
                    c = mp[0]
                else:
                    c = ink[0]
                put(img, x, y, c)
            else:
                # Outer boundary outline of red wool scarf
                if r_out >= 0.84:
                    c = rd[0]
                else:
                    # Front lip crease separating broad 3/4 top plane from front loop face
                    front_lip_y = int(round(7.5 + 1.8 * (dx * dx)))
                    if y < front_lip_y:
                        # Clearly visible 3/4 top plane of stiff red loop (y=3..8)
                        if x < 15 and y <= 5:
                            c = rd[5]
                        elif x < 19:
                            c = rd[4]
                        elif x < 23:
                            c = rd[3]
                        else:
                            c = rd[2]
                        # Subtle wool rib texture on top plane
                        if (x + y) % 4 == 0 and 8 <= x <= 22 and y >= 4:
                            c = rd[5] if x < 13 else (rd[3] if x < 20 else rd[2])
                    elif y == front_lip_y and abs(dx) < 0.78:
                        # Bright top-front bevel edge of the loop
                        c = rd[5] if x < 17 else (rd[4] if x < 22 else rd[3])
                    else:
                        # Front arch pillars & bottom pinch shaded from top-left
                        if x < 11:
                            c = rd[4] if x <= 7 and y < 16 else rd[3]
                        elif x > 20:
                            # Inner thickness of right pillar vs darker outer-right face
                            if x <= 22 and y < 17:
                                c = rd[3]
                            elif x <= 24 and y < 16:
                                c = rd[2]
                            else:
                                c = rd[1]
                        else:
                            # Bottom crossover pinch (y=18..21) or upper arch underside lip
                            if y < 11:
                                c = rd[2] if x < 17 else rd[1]
                            else:
                                c = rd[3] if x < 16 else rd[2]
                put(img, x, y, c)

    # Diagonal overlap crease at bottom crossover where left side crosses over right side
    put(img, 14, 19, rd[4])
    put(img, 15, 20, rd[4])
    put(img, 16, 21, rd[3])
    put(img, 15, 19, rd[0])
    put(img, 16, 20, rd[0])
    put(img, 17, 21, rd[0])
    put(img, 18, 21, rd[1])

    # Tiny crisp frost crystals on stiff top-left shoulder of frozen scarf
    put(img, 10, 4, cw[5])
    put(img, 11, 4, cw[4])
    put(img, 13, 3, cw[5])
    put(img, 7, 9, cw[4])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snow-buried-rocking-horse-statue", (48, 32), draw_rocking_horse_statue),
        ("fa-snow-capped-beekeeper-skep", (32, 32), draw_snow_capped_beekeeper_skep),
        ("fa-frozen-scarf-loop", (32, 32), draw_frozen_scarf_loop),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()