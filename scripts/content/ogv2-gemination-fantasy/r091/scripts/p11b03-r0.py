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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(c), 255) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for cols in PALETTE.values() for c in cols
}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def vspan(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y1 < y0:
        return
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 < x0:
        return
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def draw_fa_riveted_scoop_seat() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    steel = RAMPS["steel"]
    copper = RAMPS["aka"]
    orange = RAMPS["orange"]
    wood = RAMPS["wood"]
    asphalt = RAMPS["asphalt"]

    # -------------------------------------------------------------------------
    # 1. Contact shadows on floor (strictly opaque dark ramp shades under skids)
    # -------------------------------------------------------------------------
    # Far rocker contact patch
    put(img, 14, 26, asphalt[2])
    hspan(img, 15, 22, 26, asphalt[1])
    put(img, 23, 26, asphalt[2])

    # Near rocker contact patch
    put(img, 9, 29, asphalt[2])
    put(img, 10, 29, asphalt[1])
    put(img, 19, 29, asphalt[1])
    put(img, 20, 29, asphalt[2])
    put(img, 9, 30, asphalt[2])
    hspan(img, 10, 11, 30, asphalt[1])
    hspan(img, 12, 17, 30, asphalt[0])
    hspan(img, 18, 19, 30, asphalt[1])
    put(img, 20, 30, asphalt[2])

    # -------------------------------------------------------------------------
    # 2. Far bowed rocker runner, far support posts & 3/4 cross-stretchers
    # -------------------------------------------------------------------------
    # Far bowed runner (smile-curved upward at both ends)
    vspan(img, 9, 21, 22, wood[0])
    for x in (10, 11):
        put(img, x, 21, wood[0])
        put(img, x, 22, wood[3])
        put(img, x, 23, wood[0])
    for x in (12, 13, 14):
        put(img, x, 22, wood[0])
        put(img, x, 23, wood[3])
        put(img, x, 24, wood[0])
    for x in range(15, 23):
        put(img, x, 23, wood[0])
        put(img, x, 24, wood[4] if x <= 19 else wood[3])
        put(img, x, 25, wood[0])
    for x in (23, 24, 25):
        put(img, x, 22, wood[0])
        put(img, x, 23, wood[3])
        put(img, x, 24, wood[0])
    for x in (26, 27):
        put(img, x, 21, wood[0])
        put(img, x, 22, wood[4])
        put(img, x, 23, wood[0])
    # Upturned front scroll tip of far runner
    put(img, 28, 20, wood[0])
    put(img, 28, 21, wood[4])
    put(img, 28, 22, wood[0])
    put(img, 29, 19, wood[0])
    put(img, 29, 20, wood[5])
    put(img, 29, 21, wood[2])
    put(img, 29, 22, wood[0])
    vspan(img, 30, 19, 21, wood[0])

    # Far rear & far front vertical support posts
    for y in range(19, 23):
        put(img, 11, y, wood[0])
        put(img, 12, y, wood[2])
        put(img, 13, y, wood[0])
    for y in range(17, 22):
        put(img, 23, y, wood[0])
        put(img, 24, y, wood[3])
        put(img, 25, y, wood[1])
        put(img, 26, y, wood[0])
    # Seamless join onto far runner
    put(img, 24, 22, wood[2])
    put(img, 25, 22, wood[1])

    # Rear cross-stretcher rung between near and far runners
    rear_rung = [(8, 25), (9, 24), (10, 24), (11, 23), (12, 22)]
    for rx, ry in rear_rung:
        put(img, rx, ry - 1, wood[0])
        put(img, rx, ry, wood[3])
        put(img, rx, ry + 1, wood[0])

    # Front cross-stretcher rung between near and far runners
    front_rung = [(20, 25), (21, 24), (22, 24), (23, 23), (24, 22)]
    for rx, ry in front_rung:
        put(img, rx, ry - 1, wood[0])
        put(img, rx, ry, wood[4] if rx <= 22 else wood[3])
        put(img, rx, ry + 1, wood[0])

    # -------------------------------------------------------------------------
    # 3. Broad coal scoop outer top/far rim & open copper-colored seat basin
    # -------------------------------------------------------------------------
    # Top & far steel rim coordinates: x -> (y_outline, y_rim_end, rim_shade_idx)
    far_rim_spec = {
        4: (4, 5, 5),
        5: (3, 4, 5),
        6: (3, 4, 5),
        7: (2, 3, 5),
        8: (2, 3, 5),
        9: (1, 2, 5),
        10: (1, 2, 5),
        11: (1, 2, 5),
        12: (1, 2, 5),
        13: (1, 2, 4),
        14: (1, 2, 4),
        15: (2, 3, 4),
        16: (2, 3, 4),
        17: (3, 5, 4),
        18: (5, 6, 4),
        19: (7, 8, 4),
        20: (8, 9, 4),
        21: (8, 9, 4),
        22: (9, 10, 3),
        23: (9, 10, 3),
        24: (10, 11, 3),
        25: (10, 11, 3),
        26: (11, 12, 3),
        27: (11, 12, 3),
    }

    # Bottom limit of the open copper interior before near rim / front lip
    copper_bot_spec = {
        5: 7,
        6: 10,
        7: 12,
        8: 13,
        9: 14,
        10: 14,
        11: 15,
        12: 15,
        13: 16,
        14: 16,
        15: 16,
        16: 17,
        17: 17,
        18: 17,
        19: 17,
        20: 17,
        21: 17,
        22: 17,
        23: 17,
        24: 16,
        25: 16,
        26: 15,
        27: 14,
    }

    # Draw top/far steel rim
    for x, (yo, yr, s_idx) in far_rim_spec.items():
        put(img, x, yo, steel[0])
        vspan(img, x, yo + 1, yr, steel[s_idx])

    # Far-front tip of the scoop blade at x=28
    put(img, 28, 12, steel[0])
    put(img, 28, 13, steel[4])
    put(img, 28, 14, steel[0])

    # Fill open copper-colored scoop interior (concave backrest + open seat pan)
    for x in range(5, 28):
        y_top = far_rim_spec[x][1] + 1
        y_bot = copper_bot_spec[x]
        for y in range(y_top, y_bot + 1):
            # 1px rim shadow just underneath the steel collar
            if y == y_top and x >= 15:
                c = copper[2]
            elif x <= 6:
                c = copper[1]
            elif x <= 8:
                c = copper[2] if y <= y_top + 1 else copper[3]
            elif x <= 10:
                c = copper[3]
            elif x <= 12:
                c = copper[4]
            elif x <= 16:
                # Concave backrest catches top-left light directly
                if 14 <= x <= 15 and 4 <= y <= 8:
                    c = copper[6]
                else:
                    c = copper[5]
            elif x <= 20:
                # Far inner side wing
                c = copper[4] if y <= 10 else copper[5]
            else:
                # Projecting open front copper scoop seat pan / spout
                if 23 <= x <= 26 and 13 <= y <= 14:
                    c = copper[6]
                elif x == 27:
                    c = copper[4]
                else:
                    c = copper[5]
            put(img, x, y, c)

    # Metallic specular sheen on concave copper backrest
    put(img, 14, 5, copper[7])
    put(img, 15, 6, copper[7])
    put(img, 13, 4, copper[6])
    put(img, 13, 5, copper[6])

    # -------------------------------------------------------------------------
    # 4. Plump tufted orange cushion sitting inside the copper scoop seat
    # -------------------------------------------------------------------------
    cushion_bounds = {
        9: (12, 14),
        10: (11, 15),
        11: (10, 15),
        12: (10, 16),
        13: (9, 16),
        14: (9, 16),
        15: (9, 16),
        16: (9, 16),
        17: (10, 16),
        18: (10, 16),
        19: (10, 16),
        20: (11, 16),
        21: (11, 15),
        22: (12, 14),
    }

    # Cast shadow from the cushion bolster onto the open copper scoop tray
    put(img, 23, 13, copper[1])
    put(img, 23, 14, copper[1])
    put(img, 22, 15, copper[1])
    put(img, 21, 16, copper[1])
    put(img, 20, 17, copper[1])

    # Cushion base fill & dark seam outline
    for x, (cy0, cy1) in cushion_bounds.items():
        for y in range(cy0, cy1 + 1):
            is_edge = (
                y == cy0
                or y == cy1
                or x == 9
                or x == 22
                or (x - 1 in cushion_bounds and (y < cushion_bounds[x - 1][0] or y > cushion_bounds[x - 1][1]))
                or (x + 1 in cushion_bounds and (y < cushion_bounds[x + 1][0] or y > cushion_bounds[x + 1][1]))
            )
            if is_edge:
                put(img, x, y, orange[0])
            else:
                # Lit top plane vs front-right rounded bolster face
                if x >= 20 or y >= cy1 - 1:
                    c = orange[2] if (x + y) % 2 == 0 else orange[1]
                elif y <= 12 and x <= 18:
                    c = orange[4]
                else:
                    c = orange[3]
                put(img, x, y, c)

    # Refine cushion bolster shading, soft top-left puff highlights & center tuft
    for px, py in [(13, 10), (14, 10), (15, 10), (12, 11), (13, 11), (14, 11), (17, 11), (18, 11)]:
        put(img, px, py, orange[5])
    for px, py in [(16, 10), (15, 11), (16, 11), (12, 12), (13, 12), (17, 12), (18, 12), (19, 12)]:
        put(img, px, py, orange[4])
    # Button tuft dimple & radial fabric creases
    put(img, 15, 12, orange[1])
    put(img, 14, 12, orange[2])
    put(img, 16, 13, orange[2])
    put(img, 15, 13, orange[3])
    # Rounded front bolster highlight-to-shadow roll
    put(img, 20, 12, orange[3])
    put(img, 20, 13, orange[2])
    put(img, 21, 13, orange[2])
    put(img, 21, 14, orange[1])
    put(img, 20, 15, orange[1])
    put(img, 19, 15, orange[2])

    # -------------------------------------------------------------------------
    # 5. Near riveted iron scoop cheek, rolled armrest rim & curved belly
    #    (overlaps lower-left edge of cushion so cushion sits deeply inside)
    # -------------------------------------------------------------------------
    # Leftmost backrest outer contour
    vspan(img, 3, 6, 12, steel[0])

    # Column-by-column sculpting of the near exterior riveted iron scoop body:
    # x -> (y_inner_border, y_rim_roll, y_outer_outline)
    near_wall_spec = {
        4: (5, 5, 14),
        5: (6, 7, 16),
        6: (8, 9, 17),
        7: (11, 12, 18),
        8: (12, 13, 19),
        9: (13, 14, 19),
        10: (13, 14, 20),
        11: (14, 15, 20),
        12: (14, 15, 20),
        13: (15, 16, 20),
        14: (15, 16, 20),
        15: (15, 16, 20),
        16: (16, 17, 20),
        17: (16, 17, 20),
        18: (16, 17, 20),
        19: (16, 17, 20),
        20: (17, 18, 20),
        21: (17, 18, 20),
        22: (17, 18, 19),
        23: (17, 18, 19),
    }

    for x, (y_in, y_rim, y_out) in near_wall_spec.items():
        if x >= 5:
            put(img, x, y_in, steel[0])
        # Rolled iron armrest / backrest rim
        rim_col = steel[5] if x <= 10 else (steel[4] if x <= 19 else steel[3])
        put(img, x, y_rim, rim_col)

        # Exterior curved iron hull between y_rim+1 and y_out-1
        hull_top = y_rim + 1
        hull_bot = y_out - 1
        for y in range(hull_top, hull_bot + 1):
            if x == 4:
                c = steel[5] if y <= 8 else steel[4]
            elif x <= 6:
                if y <= 11:
                    c = steel[4]
                elif y <= 14:
                    c = steel[3]
                else:
                    c = steel[2]
            elif x <= 10:
                if y == hull_bot:
                    c = steel[1]
                elif y <= 15:
                    c = steel[3]
                else:
                    c = steel[2]
            else:
                if y == hull_bot:
                    c = steel[1]
                elif y == hull_top and x <= 16:
                    c = steel[3]
                else:
                    c = steel[2]
            put(img, x, y, c)

        # Crisp dark steel outer outline (2px step at steep left curve x=4,5)
        if x == 4:
            vspan(img, 4, 13, 14, steel[0])
        elif x == 5:
            vspan(img, 5, 15, 16, steel[0])
        else:
            put(img, x, y_out, steel[0])

    # Beveled steel underside of the projecting front scoop spout (x=24..27)
    put(img, 24, 17, steel[0])
    put(img, 24, 18, steel[2])
    put(img, 24, 19, steel[0])

    put(img, 25, 17, steel[2])
    put(img, 25, 18, steel[0])

    put(img, 26, 16, steel[2])
    put(img, 26, 17, steel[0])

    put(img, 27, 15, steel[3])
    put(img, 27, 16, steel[0])

    # Iron lap-joint plate seams across the exterior coal-scoop hull
    # Upper backrest plate seam
    put(img, 4, 9, steel[5])
    put(img, 4, 10, steel[2])
    put(img, 5, 10, steel[5])
    put(img, 5, 11, steel[2])
    # Curved lower-heel seam strap
    for sx, sy in [(8, 15), (8, 16), (7, 17)]:
        put(img, sx, sy, steel[1])
        put(img, sx + 1, sy, steel[3])
    # Mid-belly vertical plate seam
    for sy in (17, 18, 19):
        put(img, 15, sy, steel[1])
        if sy < 19:
            put(img, 16, sy, steel[3])

    # Raised specular steel rivets along rims and plate joints
    bright_rivets = [
        (6, 4), (10, 2), (14, 2),          # Top backrest collar rivets
        (5, 7), (8, 13), (12, 15), (17, 17), (22, 18),  # Near rolled armrest rivets
    ]
    for rx, ry in bright_rivets:
        put(img, rx, ry, steel[6])

    hull_rivets = [
        (5, 8), (6, 13), (10, 16), (13, 17), (18, 18), (21, 18),
        (18, 6), (22, 10), (26, 12),       # Far steel rim rivets
    ]
    for rx, ry in hull_rivets:
        put(img, rx, ry, steel[5])

    # -------------------------------------------------------------------------
    # 6. Near steel mounting brackets, near wooden posts & near bowed runner
    # -------------------------------------------------------------------------
    # Near rear wooden support post (y=21..24)
    put(img, 7, 21, wood[0])
    put(img, 8, 21, wood[5])
    put(img, 9, 21, wood[3])
    put(img, 10, 21, wood[0])
    for y in range(22, 25):
        put(img, 6, y, wood[0])
        put(img, 7, y, wood[5])
        put(img, 8, y, wood[3])
        put(img, 9, y, wood[0])

    # Near rear riveted steel mounting gusset bolting scoop heel to post
    put(img, 7, 19, steel[0])
    put(img, 7, 20, steel[0])
    put(img, 8, 19, steel[3])
    put(img, 8, 20, steel[6])  # Bolt head
    put(img, 9, 19, steel[2])
    put(img, 9, 20, steel[2])
    put(img, 10, 20, steel[0])
    put(img, 8, 21, steel[0])
    put(img, 9, 21, steel[0])

    # Near front wooden support post (y=21..24)
    put(img, 18, 21, wood[0])
    put(img, 19, 21, wood[5])
    put(img, 20, 21, wood[3])
    put(img, 21, 21, wood[0])
    for y in range(22, 25):
        put(img, 19, y, wood[0])
        put(img, 20, y, wood[5])
        put(img, 21, y, wood[3])
        put(img, 22, y, wood[0])

    # Near front riveted steel mounting gusset bolting scoop seat to post
    put(img, 18, 20, steel[0])
    put(img, 19, 19, steel[3])
    put(img, 19, 20, steel[6])  # Bolt head
    put(img, 20, 19, steel[2])
    put(img, 20, 20, steel[2])
    put(img, 21, 19, steel[0])
    put(img, 21, 20, steel[0])
    put(img, 19, 21, steel[0])
    put(img, 20, 21, steel[0])

    # Near bowed rocker runner (foreground smile-curved skid, x=1..27)
    # Smooth 1px-max curve progression: 21 -> 22 -> 23(x2) -> 24(x2) -> 25(x3) -> 26(x8) -> 25(x3) -> 24(x2) -> 23(x2) -> 22
    near_runner_top = {
        2: 21,
        3: 22,
        4: 23,
        5: 23,
        6: 24,
        7: 24,
        8: 25,
        9: 25,
        10: 25,
        11: 26,
        12: 26,
        13: 26,
        14: 26,
        15: 26,
        16: 26,
        17: 26,
        18: 26,
        19: 25,
        20: 25,
        21: 25,
        22: 24,
        23: 24,
        24: 23,
        25: 23,
        26: 22,
    }

    # Rear upturned scroll end cap
    vspan(img, 1, 22, 23, wood[0])
    for x, ty in near_runner_top.items():
        put(img, x, ty, wood[0])
        top_wood = wood[6] if (2 <= x <= 4 or 11 <= x <= 15) else wood[5]
        mid_wood = wood[4] if x <= 5 else (wood[3] if x <= 19 else wood[2])
        put(img, x, ty + 1, top_wood)
        put(img, x, ty + 2, mid_wood)
        put(img, x, ty + 3, wood[0])
    # Front upturned scroll end cap
    vspan(img, 27, 22, 24, wood[0])

    # Clean mortise joinery where the near posts meet the near bowed runner
    put(img, 7, 24, wood[5])
    put(img, 8, 25, wood[3])
    put(img, 20, 25, wood[4])
    put(img, 21, 25, wood[2])

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Output directory must be provided in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-riveted-scoop-seat"
    sprite = draw_fa_riveted_scoop_seat()
    verify_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()