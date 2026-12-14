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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def render_masked_poly(img, pts, shade_fn, outline_col):
    w, h = img.size
    mask = Image.new("1", (w, h), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.polygon(pts, fill=1)
    mpx = mask.load()
    px = img.load()
    for y in range(h):
        for x in range(w):
            if mpx[x, y]:
                is_edge = (
                    x == 0
                    or x == w - 1
                    or y == 0
                    or y == h - 1
                    or not mpx[x - 1, y]
                    or not mpx[x + 1, y]
                    or not mpx[x, y - 1]
                    or not mpx[x, y + 1]
                )
                if is_edge:
                    px[x, y] = outline_col
                else:
                    px[x, y] = shade_fn(x, y)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel {idx}")
        if a == 255 and (r, g, b) not in VALID_RGB:
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at pixel {idx}")


def draw_teasel_egg(img, cx_left, y_top, spans):
    w, h = img.size
    px = img.load()
    y_bot = y_top + len(spans) - 1
    total_h = len(spans)

    mask = Image.new("1", (w, h), 0)
    mpx = mask.load()
    for dy, (dx0, dx1) in enumerate(spans):
        y = y_top + dy
        for x in range(cx_left + dx0, cx_left + dx1 + 1):
            if 0 <= x < w and 0 <= y < h:
                mpx[x, y] = 1

    mid_x = cx_left + 4.5
    for dy, (dx0, dx1) in enumerate(spans):
        y = y_top + dy
        ry = dy / max(1, total_h - 1)
        for x in range(cx_left + dx0, cx_left + dx1 + 1):
            is_edge = (
                x == 0
                or x == w - 1
                or y == 0
                or y == h - 1
                or not mpx[x - 1, y]
                or not mpx[x + 1, y]
                or not mpx[x, y - 1]
                or not mpx[x, y + 1]
            )
            rx = (x - (cx_left + dx0)) / max(1, dx1 - dx0)
            frost_zone = (dy <= 2 and rx <= 0.85) or (dy <= 4 and rx <= 0.45) or (dy <= 7 and rx <= 0.22)

            if is_edge:
                if frost_zone and (dy == 0 or x <= mid_x):
                    px[x, y] = PAL["coolwhite"][0]
                else:
                    px[x, y] = PAL["wood"][0]
            else:
                if dy == 1 and rx <= 0.78:
                    px[x, y] = PAL["white"][6] if rx <= 0.55 else PAL["coolwhite"][4]
                elif dy == 2 and rx <= 0.65:
                    px[x, y] = PAL["white"][6] if rx <= 0.38 else PAL["coolwhite"][3]
                elif dy == 3 and rx <= 0.42:
                    px[x, y] = PAL["coolwhite"][5] if rx <= 0.25 else PAL["coolwhite"][2]
                elif dy <= 6 and x == cx_left + dx0 + 1:
                    px[x, y] = PAL["coolwhite"][5] if dy <= 5 else PAL["coolwhite"][3]
                else:
                    cell = (x + y) % 2 == 0
                    light = (1.0 - rx) * 0.58 + (1.0 - ry) * 0.42
                    if cell:
                        if light > 0.66:
                            px[x, y] = PAL["cedar"][5]
                        elif light > 0.50:
                            px[x, y] = PAL["wood"][6]
                        elif light > 0.34:
                            px[x, y] = PAL["wood"][5]
                        else:
                            px[x, y] = PAL["wood"][3]
                    else:
                        if light > 0.58:
                            px[x, y] = PAL["wood"][4]
                        elif light > 0.38:
                            px[x, y] = PAL["wood"][2]
                        else:
                            px[x, y] = PAL["wood"][1]

    # Extra frost sparkles catching on upper prickly bracts
    set_px(px, w, h, cx_left + 3, y_top + 4, PAL["coolwhite"][4])
    set_px(px, w, h, cx_left + 5, y_top + 3, PAL["coolwhite"][4])
    set_px(px, w, h, cx_left + 2, y_top + 7, PAL["coolwhite"][3])
    set_px(px, w, h, cx_left + 4, y_bot - 5, PAL["cedar"][4])


def draw_curved_spike(img, core_pts, outline_pts, frost_pts):
    w, h = img.size
    px = img.load()
    for x, y in outline_pts:
        set_px(px, w, h, x, y, PAL["straw"][0])
    for idx, (x, y) in enumerate(core_pts):
        col = PAL["straw"][5] if idx >= len(core_pts) // 2 else PAL["straw"][3]
        set_px(px, w, h, x, y, col)
    for idx, (x, y) in enumerate(frost_pts):
        col = PAL["white"][6] if idx == len(frost_pts) - 1 else PAL["coolwhite"][4]
        set_px(px, w, h, x, y, col)


def make_frosted_teasel_pair():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    # 1. Ground contact shadow (opaque dark ramp shades)
    draw.ellipse([3, 26, 29, 30], fill=PAL["ink"][1])
    draw.ellipse([5, 27, 27, 30], fill=PAL["ink"][0])

    # 2. Low winter leaf clump in 3/4 rosette perspective
    leaves = [
        # Back top-plane leaves
        ([(14, 23), (9, 19), (3, 20), (5, 23), (12, 24)], -1, True),
        ([(14, 23), (16, 19), (20, 19), (19, 23)], 0, True),
        ([(18, 23), (24, 19), (29, 21), (27, 24), (20, 24)], 1, True),
        # Side wide 3/4 leaves
        ([(13, 24), (5, 22), (1, 25), (5, 27), (13, 26)], -1, False),
        ([(19, 24), (27, 22), (30, 25), (26, 28), (19, 27)], 1, False),
        # Front drooping leaves showing front thickness
        ([(15, 24), (9, 24), (6, 28), (11, 29), (16, 27)], -1, False),
        ([(16, 24), (22, 24), (25, 28), (20, 29), (15, 27)], 1, False),
    ]

    for pts, side, is_back in leaves:
        def leaf_shader(x, y, side=side, is_back=is_back):
            if is_back:
                if x < 12 and y <= 21:
                    return PAL["midori"][5]
                return PAL["midori"][4] if side <= 0 else PAL["midori"][3]
            if side < 0:
                if y <= 24:
                    return PAL["midori"][5]
                if y <= 26:
                    return PAL["midori"][4]
                return PAL["midori"][2]
            else:
                if y <= 24:
                    return PAL["midori"][3]
                if y <= 26:
                    return PAL["midori"][2]
                return PAL["midori"][1]

        render_masked_poly(img, pts, leaf_shader, PAL["midori"][0])

    # Leaf veins and subtle frost tips on the low rosette
    for x, y in [(4, 24), (6, 24), (8, 25), (10, 25), (10, 26), (9, 27)]:
        set_px(px, w, h, x, y, PAL["midori"][6])
    for x, y in [(21, 25), (23, 25), (25, 25), (20, 26), (21, 27)]:
        set_px(px, w, h, x, y, PAL["midori"][4])
    for x, y in [(3, 24), (4, 23), (5, 20), (8, 27)]:
        set_px(px, w, h, x, y, PAL["coolwhite"][4])

    # 3. Two stems rising at different heights
    # Left taller stem (x=7..10, y=13..24)
    draw.rectangle([7, 13, 10, 24], fill=PAL["midori"][0])
    for y in range(14, 24):
        set_px(px, w, h, 8, y, PAL["midori"][5] if y < 20 else PAL["midori"][4])
        set_px(px, w, h, 9, y, PAL["midori"][3] if y < 20 else PAL["midori"][2])
    set_px(px, w, h, 6, 17, PAL["midori"][0])
    set_px(px, w, h, 6, 20, PAL["midori"][0])
    set_px(px, w, h, 11, 18, PAL["midori"][0])

    # Right shorter stem (x=21..24, y=18..25)
    draw.rectangle([21, 18, 24, 25], fill=PAL["midori"][0])
    for y in range(19, 25):
        set_px(px, w, h, 22, y, PAL["midori"][4])
        set_px(px, w, h, 23, y, PAL["midori"][2])
    set_px(px, w, h, 20, 21, PAL["midori"][0])
    set_px(px, w, h, 25, 22, PAL["midori"][0])

    # 4. Two egg-shaped brown seed heads at different heights
    tall_spans = [
        (3, 6),
        (2, 7),
        (2, 7),
        (1, 8),
        (1, 8),
        (0, 9),
        (0, 9),
        (0, 9),
        (0, 9),
        (0, 9),
        (1, 8),
        (2, 7),
        (3, 6),
    ]
    draw_teasel_egg(img, cx_left=4, y_top=1, spans=tall_spans)

    short_spans = [
        (3, 6),
        (2, 7),
        (2, 7),
        (1, 8),
        (1, 8),
        (0, 9),
        (0, 9),
        (0, 9),
        (0, 9),
        (1, 8),
        (2, 7),
        (3, 6),
    ]
    draw_teasel_egg(img, cx_left=18, y_top=7, spans=short_spans)

    # 5. Three curved spikes cupping Head 1 (left, right, center-front)
    draw_curved_spike(
        img,
        core_pts=[(6, 13), (4, 13), (3, 12), (2, 10), (2, 9), (2, 8)],
        outline_pts=[
            (6, 14), (5, 14), (4, 14), (3, 13), (2, 12), (1, 10), (1, 9), (1, 8),
            (1, 7), (2, 5), (3, 4), (5, 12), (4, 11), (3, 10), (3, 9), (3, 8), (3, 7), (4, 5),
        ],
        frost_pts=[(2, 7), (3, 6), (3, 5)],
    )
    draw_curved_spike(
        img,
        core_pts=[(11, 13), (13, 13), (14, 12), (15, 10), (15, 9), (15, 8)],
        outline_pts=[
            (11, 14), (12, 14), (13, 14), (14, 13), (15, 12), (16, 10), (16, 9), (16, 8),
            (16, 7), (15, 5), (14, 4), (12, 12), (13, 11), (14, 10), (14, 9), (14, 8), (14, 7),
        ],
        frost_pts=[(15, 7), (14, 6), (14, 5)],
    )
    draw_curved_spike(
        img,
        core_pts=[(8, 14), (9, 14), (9, 13), (9, 12), (8, 11)],
        outline_pts=[
            (7, 14), (8, 15), (9, 15), (10, 14), (10, 13), (10, 12),
            (8, 13), (8, 12), (7, 11), (9, 11), (7, 10), (9, 10), (8, 8),
        ],
        frost_pts=[(8, 10), (8, 9)],
    )

    # 6. Three curved spikes cupping Head 2 (left, right, center-front)
    draw_curved_spike(
        img,
        core_pts=[(20, 18), (18, 18), (17, 17), (16, 15), (16, 14), (16, 13)],
        outline_pts=[
            (20, 19), (19, 19), (18, 19), (17, 18), (16, 17), (15, 15), (15, 14), (15, 13),
            (15, 12), (16, 10), (17, 9), (19, 17), (18, 16), (17, 15), (17, 14), (17, 13), (17, 12),
        ],
        frost_pts=[(16, 12), (17, 11), (17, 10)],
    )
    draw_curved_spike(
        img,
        core_pts=[(25, 18), (27, 18), (28, 17), (29, 15), (29, 14), (29, 13)],
        outline_pts=[
            (25, 19), (26, 19), (27, 19), (28, 18), (29, 17), (30, 15), (30, 14), (30, 13),
            (30, 12), (29, 10), (28, 9), (26, 17), (27, 16), (28, 15), (28, 14), (28, 13), (28, 12),
        ],
        frost_pts=[(29, 12), (28, 11), (28, 10)],
    )
    draw_curved_spike(
        img,
        core_pts=[(22, 19), (23, 19), (23, 18), (23, 17), (22, 16)],
        outline_pts=[
            (21, 19), (22, 20), (23, 20), (24, 19), (24, 18), (24, 17),
            (22, 18), (22, 17), (21, 16), (23, 16), (21, 15), (23, 15), (22, 13),
        ],
        frost_pts=[(22, 15), (22, 14)],
    )

    return img


def make_beech_leaf_cup():
    w, h = 16, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    # Base polygons for contact shadow, copper leaf hull, and concave hollow
    draw.polygon([(4, 12), (12, 12), (11, 14), (6, 14)], fill=PAL["ink"][0])
    draw.polygon(
        [(0, 4), (2, 3), (6, 1), (11, 1), (14, 3), (15, 5), (13, 9), (11, 12), (5, 12), (2, 8)],
        fill=PAL["floorwood"][2],
    )
    draw.polygon(
        [(3, 4), (6, 3), (12, 3), (13, 6), (11, 8), (4, 7)],
        fill=PAL["floorwood"][1],
    )

    # Exact pixel detailing for 3/4 rippled rims, pointed prow, copper hull shading, and single gold vein
    cmap = {
        "O": PAL["floorwood"][0],
        "1": PAL["floorwood"][1],
        "2": PAL["floorwood"][2],
        "3": PAL["floorwood"][3],
        "4": PAL["floorwood"][4],
        "5": PAL["floorwood"][5],
        "G": PAL["yellow"][5],
        "g": PAL["yellow"][4],
        "d": PAL["yellow"][3],
        "s": PAL["wood"][0],
        "S": PAL["ink"][0],
    }
    grid = [
        "................",
        "......OO..OO....",
        "....OO54OO54OO..",
        ".OOO4211321143O.",
        "O5431111111224O.",
        ".O43GG1111ddd4OO",
        "..O421gggg2234OO",
        "..O53212222343O.",
        "..O45254225432O.",
        "...O4433443321O.",
        "...O3432332211O.",
        "....O32222111O..",
        "....sOO2111OOs..",
        ".....sSOOOOSs...",
        "......sSSSSs....",
        "................",
    ]
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch == ".":
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = cmap[ch]

    return img


def make_bent_bulrush_raft():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    # 1. Ground contact shadow
    draw.ellipse([2, 26, 30, 30], fill=PAL["ink"][1])
    draw.ellipse([4, 27, 29, 30], fill=PAL["ink"][0])

    # 2. 3/4 Wet mud patch (top mud plane y=21..25 + front wet bank lip y=26..29)
    mud_pts = [
        (2, 25), (4, 22), (9, 21), (16, 21), (24, 21), (29, 23),
        (30, 26), (27, 28), (21, 29), (12, 29), (5, 28), (2, 27),
    ]

    def mud_shader(x, y):
        if y <= 23:
            return PAL["soil"][4] if x < 14 else PAL["soil"][3]
        if y <= 25:
            return PAL["soil"][3] if x < 17 else PAL["soil"][2]
        if y <= 27:
            return PAL["soil"][2] if x < 13 else PAL["soil"][1]
        return PAL["soil"][1]

    render_masked_poly(img, mud_pts, mud_shader, PAL["soil"][0])
    for x, y in [(6, 23), (7, 23), (8, 22), (11, 26), (12, 26)]:
        set_px(px, w, h, x, y, PAL["soil"][5])
    for x, y in [(5, 25), (9, 27), (17, 27), (23, 27), (26, 26)]:
        set_px(px, w, h, x, y, PAL["soil"][1])

    # 3. Broad Green Reed Blade 2 (right-back broad ribbon arching in 3/4 view)
    blade2_pts = [
        (11, 21), (11, 15), (13, 9), (16, 4), (20, 2), (24, 4),
        (26, 7), (23, 6), (20, 6), (18, 10), (16, 15), (15, 21),
    ]

    def blade2_shader(x, y):
        if y <= 6:
            return PAL["foliage"][6] if x <= 21 else PAL["foliage"][5]
        if y <= 10:
            return PAL["foliage"][5] if x <= 16 else PAL["foliage"][4]
        if y <= 16:
            return PAL["foliage"][4] if x <= 14 else PAL["foliage"][2]
        return PAL["foliage"][3] if x <= 13 else PAL["foliage"][1]

    render_masked_poly(img, blade2_pts, blade2_shader, PAL["foliage"][0])
    # Midrib vein along broad Blade 2
    for x, y in [(13, 19), (13, 17), (14, 15), (14, 13), (15, 11), (16, 9), (17, 7), (19, 5), (21, 4), (23, 5)]:
        set_px(px, w, h, x, y, PAL["foliage"][5] if y > 8 else PAL["foliage"][6])

    # 4. Broad Green Reed Blade 1 (tall left broad ribbon arching top-left in 3/4 view)
    blade1_pts = [
        (6, 24), (5, 17), (4, 10), (3, 5), (5, 2), (8, 3),
        (9, 8), (10, 15), (10, 23), (8, 24),
    ]

    def blade1_shader(x, y):
        if y <= 6:
            return PAL["foliage"][6] if x <= 6 else PAL["foliage"][5]
        if x <= 6:
            return PAL["foliage"][5] if y <= 16 else PAL["foliage"][4]
        if x == 7:
            return PAL["foliage"][6] if y <= 13 else PAL["foliage"][5]
        return PAL["foliage"][3] if y <= 17 else PAL["foliage"][2]

    render_masked_poly(img, blade1_pts, blade1_shader, PAL["foliage"][0])
    # Arching 3/4 pointed tip on left of Blade 1
    tip1_pts = [(4, 3), (2, 4), (1, 7), (3, 6), (5, 5)]
    render_masked_poly(img, tip1_pts, lambda x, y: PAL["foliage"][6], PAL["foliage"][0])
    set_px(px, w, h, 3, 4, PAL["foliage"][6])
    set_px(px, w, h, 4, 4, PAL["foliage"][6])
    set_px(px, w, h, 2, 5, PAL["foliage"][5])

    # 5. Bent cattail stalk rising between the two broad blades and kinking down to the mud
    # Vertical lower stalk (x=8..11, y=11..23)
    for y in range(11, 24):
        set_px(px, w, h, 8, y, PAL["moss"][0])
        set_px(px, w, h, 9, y, PAL["straw"][4] if y < 17 else PAL["moss"][4])
        set_px(px, w, h, 10, y, PAL["moss"][3] if y < 18 else PAL["moss"][2])
        set_px(px, w, h, 11, y, PAL["moss"][0])

    # Sharp elbow kink at top (x=9..12, y=9..12) and angled upper stalk down to (14, 21)
    stalk_bend_outline = [
        (9, 10), (10, 9), (11, 9), (12, 10), (12, 11), (13, 12), (13, 13),
        (14, 14), (14, 15), (15, 16), (15, 17), (15, 18), (16, 19),
        (10, 12), (11, 13), (11, 14), (12, 15), (12, 16), (13, 17), (13, 18), (13, 19), (13, 20),
    ]
    for x, y in stalk_bend_outline:
        set_px(px, w, h, x, y, PAL["straw"][0])

    stalk_bend_lit = [
        (10, 10), (11, 10), (11, 11), (12, 12), (12, 13),
        (13, 14), (13, 15), (14, 16), (14, 17), (14, 18), (14, 19), (14, 20),
    ]
    for idx, (x, y) in enumerate(stalk_bend_lit):
        set_px(px, w, h, x, y, PAL["straw"][5] if idx <= 2 else PAL["straw"][4])

    for x, y in [(10, 11), (11, 12), (12, 14), (13, 16), (13, 17), (14, 21)]:
        set_px(px, w, h, x, y, PAL["straw"][2])

    # 6. Heavy brown cattail head resting horizontally on the mud (x=13..29, y=18..25)
    # Wet contact depression shadow directly beneath the resting brown head
    for x in range(14, 29):
        set_px(px, w, h, x, 25, PAL["ink"][0] if 15 <= x <= 26 else PAL["soil"][0])
    for x in range(15, 28):
        set_px(px, w, h, x, 26, PAL["soil"][0] if 16 <= x <= 25 else PAL["soil"][1])

    cattail_rows = {
        18: (15, 25),
        19: (14, 26),
        20: (13, 27),
        21: (13, 27),
        22: (13, 27),
        23: (14, 26),
        24: (15, 25),
    }
    for y, (x0, x1) in cattail_rows.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                y == 18
                or y == 24
                or x == x0
                or x == x1
                or (y == 19 and x in (14, 26))
                or (y == 23 and x in (14, 26))
            )
            if is_edge:
                px[x, y] = PAL["wood"][0]
            elif y == 19:
                px[x, y] = PAL["wood"][6] if x <= 22 else PAL["wood"][5]
            elif y == 20:
                if (x + y) % 3 == 0 and x <= 23:
                    px[x, y] = PAL["cedar"][4]
                else:
                    px[x, y] = PAL["wood"][5] if x <= 23 else PAL["wood"][4]
            elif y == 21:
                px[x, y] = PAL["wood"][4] if (x % 2 == 0 and x <= 23) else PAL["wood"][3]
            elif y == 22:
                px[x, y] = PAL["wood"][2] if x <= 21 else PAL["wood"][1]
            elif y == 23:
                px[x, y] = PAL["wood"][1]

    # Stalk collar joining left end of cattail cylinder
    set_px(px, w, h, 14, 20, PAL["straw"][4])
    set_px(px, w, h, 14, 21, PAL["straw"][3])
    set_px(px, w, h, 13, 20, PAL["straw"][0])

    # Horizontal woody terminal spike on right end of cattail head
    set_px(px, w, h, 27, 21, PAL["wood"][3])
    set_px(px, w, h, 28, 20, PAL["wood"][0])
    set_px(px, w, h, 28, 21, PAL["straw"][3])
    set_px(px, w, h, 28, 22, PAL["wood"][0])
    set_px(px, w, h, 29, 21, PAL["wood"][0])

    # Small tuft of pale seed fluff on top-right of the resting brown head
    set_px(px, w, h, 23, 19, PAL["cream"][5])
    set_px(px, w, h, 24, 19, PAL["straw"][5])
    set_px(px, w, h, 24, 18, PAL["cream"][2])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    random.seed(1337)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-frosted-teasel-pair", (32, 32), make_frosted_teasel_pair()),
        ("fa-beech-leaf-cup", (16, 16), make_beech_leaf_cup()),
        ("fa-bent-bulrush-raft", (32, 32), make_bent_bulrush_raft()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()