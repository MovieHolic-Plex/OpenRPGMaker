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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size):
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
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_rush_board(img, bx, by, phase=0):
    straw = RAMP["straw"]
    yellow = RAMP["yellow"]
    wood = RAMP["wood"]
    soil = RAMP["soil"]

    # Contact shadow pressed into mud under right and bottom edges (13x12 board)
    for dx in range(2, 13):
        set_px(img, bx + dx, by + 12, soil[0])
    for dy in range(2, 12):
        set_px(img, bx + 13, by + dy, soil[0])
    set_px(img, bx + 12, by + 11, soil[0])

    # Top outline (blunt corners at dx=0 and dx=12 left un-drawn)
    for dx in range(1, 12):
        set_px(img, bx + dx, by + 0, straw[0])

    # Upper golden-braid rim (dy = 1)
    set_px(img, bx + 0, by + 1, straw[0])
    for dx in range(1, 12):
        c = yellow[4] if (dx + phase) % 2 == 0 else yellow[3]
        if dx >= 10:
            c = yellow[2]
        set_px(img, bx + dx, by + 1, c)
    set_px(img, bx + 12, by + 1, straw[0])

    # Top woven-rush plane (dy = 2..7, dx = 2..10) + side golden braid borders
    for dy in range(2, 8):
        set_px(img, bx + 0, by + dy, straw[0])
        # Left lit golden braid border
        set_px(img, bx + 1, by + dy, yellow[4] if (dy + phase) % 2 == 0 else yellow[3])
        # Right shaded golden braid border
        set_px(img, bx + 11, by + dy, yellow[2] if (dy + phase) % 2 == 0 else yellow[1])
        set_px(img, bx + 12, by + dy, yellow[0])

        wy = dy - 2
        for dx in range(2, 11):
            wx = dx - 2
            # 2x2 perpendicular over-under rush basketweave pattern
            horiz_block = (((wx + phase) // 2) + (wy // 2)) % 2 == 0
            if horiz_block:
                if wy % 2 == 0:
                    c = straw[5] if (wx % 2 == 0 and dx < 9) else straw[4]
                else:
                    c = straw[2] if dx < 9 else straw[1]
            else:
                if (wx + phase) % 2 == 0:
                    c = straw[4] if wy < 4 else straw[3]
                else:
                    c = straw[1] if (wy % 2 == 1 or dx >= 9) else straw[2]
            set_px(img, bx + dx, by + dy, c)

    # Thick blunt front edge of golden braid (dy = 8..10) + bottom outline (dy = 11)
    set_px(img, bx + 0, by + 8, yellow[0])
    for dx in range(1, 12):
        braid_top = [yellow[4], yellow[3], yellow[2]][(dx + phase) % 3]
        if dx <= 2:
            braid_top = yellow[5] if dx == 1 else yellow[4]
        set_px(img, bx + dx, by + 8, braid_top)
    set_px(img, bx + 12, by + 8, yellow[0])

    set_px(img, bx + 0, by + 9, yellow[0])
    for dx in range(1, 12):
        braid_mid = [yellow[3], yellow[4], yellow[2]][(dx + 1 + phase) % 3]
        if dx >= 10:
            braid_mid = yellow[2] if dx == 10 else yellow[1]
        set_px(img, bx + dx, by + 9, braid_mid)
    set_px(img, bx + 12, by + 9, yellow[0])

    set_px(img, bx + 0, by + 10, yellow[0])
    for dx in range(1, 12):
        braid_low = [yellow[2], yellow[1], yellow[3]][(dx + 2 + phase) % 3]
        if dx >= 9:
            braid_low = yellow[1]
        set_px(img, bx + dx, by + 10, braid_low)
    set_px(img, bx + 12, by + 10, yellow[0])

    for dx in range(1, 12):
        set_px(img, bx + dx, by + 11, yellow[0])

    # Raised leather / rope foot loop arched at the front edge (dx = 3..9, dy = 5..8)
    # Hollow gap at (dx = 5..7, dy = 7) and continuous golden braid at (dx = 4..8, dy = 8)
    # show shaded weave underneath so the 3D loop arch reads clearly
    set_px(img, bx + 5, by + 5, wood[6])
    set_px(img, bx + 6, by + 5, wood[5])
    set_px(img, bx + 7, by + 5, wood[4])

    set_px(img, bx + 4, by + 6, wood[5])
    set_px(img, bx + 5, by + 6, wood[2])
    set_px(img, bx + 6, by + 6, wood[1])
    set_px(img, bx + 7, by + 6, wood[1])
    set_px(img, bx + 8, by + 6, wood[3])

    set_px(img, bx + 3, by + 7, wood[5])
    set_px(img, bx + 4, by + 7, wood[1])
    # Shaded weave visible under the hollow loop
    set_px(img, bx + 5, by + 7, straw[1])
    set_px(img, bx + 6, by + 7, straw[2])
    set_px(img, bx + 7, by + 7, straw[1])
    set_px(img, bx + 8, by + 7, wood[0])
    set_px(img, bx + 9, by + 7, wood[3])

    # Knotted anchors tied into the front edge at dx = 3 and dx = 9
    set_px(img, bx + 3, by + 8, wood[3])
    set_px(img, bx + 9, by + 8, wood[0])


def make_mudboards():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    soil = RAMP["soil"]

    # Organic harbor mud bank underneath both boards
    mud_spans = {
        1: (2, 14),
        2: (1, 29),
        3: (0, 30),
        4: (0, 30),
        5: (0, 31),
        6: (0, 31),
        7: (0, 31),
        8: (0, 31),
        9: (1, 31),
        10: (1, 31),
        11: (0, 31),
        12: (1, 31),
        13: (1, 30),
        14: (3, 30),
        15: (17, 29),
    }

    mud_mask = set()
    for y, (x0, x1) in mud_spans.items():
        for x in range(x0, x1 + 1):
            mud_mask.add((x, y))

    for x, y in mud_mask:
        is_edge = any((x + nx, y + ny) not in mud_mask for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            # Darker outline on bottom/right, slightly softer dark mud on top-left
            if (x + 1, y) not in mud_mask or (x, y + 1) not in mud_mask:
                set_px(img, x, y, soil[0])
            else:
                set_px(img, x, y, soil[1])
        else:
            # Wet mud undulations
            if (x + y * 2) % 5 == 0 and y < 12:
                set_px(img, x, y, soil[3])
            elif (x * 3 + y) % 7 == 0:
                set_px(img, x, y, soil[1])
            else:
                set_px(img, x, y, soil[2])

    # Glossy wet mud ridges between and around the boards
    for hx, hy, c in [
        (1, 4, soil[3]), (1, 5, soil[4]), (1, 6, soil[3]),
        (15, 3, soil[3]), (15, 4, soil[4]), (16, 4, soil[3]),
        (15, 9, soil[2]), (16, 10, soil[3]), (16, 13, soil[3]),
        (30, 7, soil[3]), (30, 8, soil[4]), (29, 14, soil[2]),
    ]:
        set_px(img, hx, hy, c)

    # Two distinct flat rectangular woven-rush boards resting on the mud
    draw_rush_board(img, bx=2, by=1, phase=0)
    draw_rush_board(img, bx=17, by=2, phase=2)

    # Tiny mud speck overlapping one lower corner of the right board to ground it
    set_px(img, 29, 12, soil[1])
    set_px(img, 28, 13, soil[0])

    return img


def make_ship_vent_cowl():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pavement = RAMP["pavement"]
    steel = RAMP["steel"]
    concrete = RAMP["concrete"]
    cream = RAMP["cream"]
    white = RAMP["white"]
    red = RAMP["red"]
    cedar = RAMP["cedar"]

    # 1. Soft opaque contact shadow under deck plate and overhanging bell scoop
    for y in range(24, 31):
        for x in range(3, 27):
            dx1 = (x - 12.5) / 10.0
            dy1 = (y - 27.2) / 3.4
            d1 = dx1 * dx1 + dy1 * dy1
            dx2 = (x - 21.5) / 5.2
            dy2 = (y - 28.0) / 2.3
            d2 = dx2 * dx2 + dy2 * dy2
            if d1 <= 0.78 or d2 <= 0.65:
                set_px(img, x, y, pavement[0])
            elif d1 <= 1.0 or d2 <= 1.0:
                set_px(img, x, y, pavement[1])

    # 2. Bolted 3/4 elliptical steel deck flange plate (x = 3..21, y = 23..29)
    # Lower rim / front thickness centered at (12.0, 26.7)
    flange_bot = set()
    flange_top = set()
    for y in range(22, 30):
        for x in range(3, 22):
            nx_b = (x - 12.0) / 9.2
            ny_b = (y - 26.6) / 2.9
            if nx_b * nx_b + ny_b * ny_b <= 1.0:
                flange_bot.add((x, y))
            nx_t = (x - 12.0) / 9.2
            ny_t = (y - 25.4) / 2.8
            if nx_t * nx_t + ny_t * ny_t <= 1.0:
                flange_top.add((x, y))

    flange_all = flange_bot | flange_top
    for x, y in flange_all:
        is_outer = any((x + dx, y + dy) not in flange_all for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            set_px(img, x, y, steel[0])
        elif (x, y) not in flange_top:
            # Front thickness of deck plate
            if x < 9:
                set_px(img, x, y, steel[3])
            elif x < 14:
                set_px(img, x, y, steel[2])
            else:
                set_px(img, x, y, steel[1])
        else:
            # Top plane of deck plate (clearly visible 3/4 ellipse)
            is_rim = any((x + dx, y + dy) not in flange_top for dx, dy in ((0, 1),))
            if is_rim and y >= 27:
                set_px(img, x, y, steel[5] if x < 12 else steel[3])
            elif x + (y - 23) * 2 < 12:
                set_px(img, x, y, steel[5])
            elif x + (y - 23) * 2 < 17:
                set_px(img, x, y, steel[4])
            else:
                set_px(img, x, y, steel[3])

    # Deck bolts around flange perimeter
    bolts = [(5, 25), (8, 27), (15, 27), (18, 25), (6, 24), (17, 24)]
    for bx, by in bolts:
        set_px(img, bx, by, steel[6] if bx < 14 else steel[5])
        set_px(img, bx + 1, by, steel[1] if bx < 14 else steel[0])

    # 3. Tall curved ship ventilator shaft & flared elbow hood (facing sideways-right)
    # Cowl white/cream exterior scanlines (left of or enclosing the elliptical bell mouth)
    cowl_rows = {
        2: [(17, 23)],
        3: [(14, 25)],
        4: [(12, 23)],
        5: [(11, 22)],
        6: [(10, 22)],
        7: [(9, 21)],
        8: [(8, 20)],
        9: [(8, 20)],
        10: [(7, 20)],
        11: [(7, 20)],
        12: [(7, 20)],
        13: [(7, 20)],
        14: [(7, 21)],
        15: [(7, 21)],
        # Concave neck undercut separates vertical pipe (7..17) from flared bell chin (19..29)
        16: [(7, 17), (19, 22)],
        17: [(7, 17), (20, 22)],
        18: [(7, 17), (21, 24)],
        19: [(7, 17), (22, 29)],
        20: [(7, 17), (24, 28)],
        21: [(7, 17)],
        22: [(7, 17)],
        23: [(7, 17)],
        24: [(7, 17)],
        25: [(7, 17)],
        26: [(9, 15)],
    }

    # Side-facing vertical ellipse mouth (scarlet interior + 1px far edge rim)
    mouth_rows = {
        4: (24, 25, 26),
        5: (23, 26, 27),
        6: (23, 26, 27),
        7: (22, 27, 28),
        8: (21, 27, 28),
        9: (21, 27, 28),
        10: (21, 27, 28),
        11: (21, 27, 28),
        12: (21, 27, 28),
        13: (21, 27, 28),
        14: (22, 27, 28),
        15: (22, 27, 28),
        16: (23, 28, 29),
        17: (23, 28, 29),
        18: (25, 28, 29),
    }

    cowl_mask = set()
    for y, spans in cowl_rows.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                cowl_mask.add((x, y))

    mouth_mask = set()
    for y, (rx0, rx1, far_x) in mouth_rows.items():
        for x in range(rx0, far_x + 1):
            mouth_mask.add((x, y))

    vent_union = cowl_mask | mouth_mask

    # Shade white/cream exterior of pipe and curved hood
    for x, y in cowl_mask:
        # Check if true outer silhouette pixel of the ventilator body
        is_outline = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in vent_union:
                is_outline = True
                break

        if is_outline:
            # Sel-out: warm cream[0] on upper-left sunlit dome, dark concrete[0] on shadowed edges/base
            top_left_lit = (y <= 13 and x <= 23 and ((x - 1, y) not in vent_union or (x, y - 1) not in vent_union))
            if top_left_lit and (x, y + 1) in vent_union:
                set_px(img, x, y, cream[0])
            else:
                set_px(img, x, y, concrete[0])
            continue

        # Interior shading: vertical pipe vs curved elbow hood
        if y >= 16 and x <= 17:
            # Cylindrical vertical trunk (x = 8..16)
            pipe_shades = {
                8: cream[5],
                9: white[6],
                10: cream[6],
                11: white[5],
                12: cream[5],
                13: concrete[6],
                14: concrete[5],
                15: concrete[3],
                16: concrete[2],
            }
            set_px(img, x, y, pipe_shades.get(x, concrete[4]))
        elif y >= 18 and x >= 22:
            # Curled lower lip exterior roll (y = 18..19)
            if x in (24, 25, 26):
                set_px(img, x, y, cream[6] if x == 25 else cream[5])
            else:
                set_px(img, x, y, concrete[5] if x < 25 else concrete[3])
        else:
            # Curved fat elbow & top dome (light from top-left, radial depth toward inner throat (18, 15))
            dist_throat = math.hypot((x - 18.5) * 0.85, (y - 15.5) * 1.05)
            # Combine distance from throat with top-left light vector
            light_val = dist_throat + (15.0 - y) * 0.35 + (18.0 - x) * 0.18
            if light_val >= 13.0:
                c = cream[5]  # Top-left fresnel edge inside outline
            elif light_val >= 10.2:
                c = white[6]
            elif light_val >= 8.2:
                c = cream[6]
            elif light_val >= 6.4:
                c = white[5]
            elif light_val >= 4.7:
                c = concrete[6]
            elif light_val >= 3.2:
                c = concrete[5]
            elif light_val >= 1.8:
                c = concrete[4]
            else:
                c = concrete[3]
            set_px(img, x, y, c)

    # Segmented sheet-metal elbow gore seams (unmistakable maritime ventilator construction)
    seam_neck = [(8, 15), (9, 15), (10, 16), (11, 16), (12, 16), (13, 16), (14, 16), (15, 15), (16, 15)]
    for sx, sy in seam_neck:
        set_px(img, sx, sy, concrete[4] if sx <= 11 else concrete[2])

    seam_mid = [(17, 14), (16, 14), (15, 13), (14, 13), (13, 12), (12, 12), (11, 11), (10, 10), (9, 10)]
    for sx, sy in seam_mid:
        if (sx, sy) in cowl_mask:
            set_px(img, sx, sy, concrete[5] if sx <= 12 else concrete[3])

    seam_top = [(18, 12), (17, 10), (17, 9), (16, 8), (16, 7), (15, 6), (15, 5), (14, 4)]
    for sx, sy in seam_top:
        if (sx, sy) in cowl_mask:
            set_px(img, sx, sy, concrete[5] if sy <= 7 else concrete[3])

    # Subtle weathered harbor paint chips on lower trunk
    set_px(img, 14, 23, cedar[3])
    set_px(img, 15, 23, cedar[2])
    set_px(img, 9, 18, cream[4])

    # 4. Steel swivel clamp collar around vertical pipe (y = 20..21, curved for 3/4 view)
    for x in range(6, 19):
        y_off = 1 if 9 <= x <= 15 else 0
        if x in (6, 18):
            set_px(img, x, 20, steel[0])
            set_px(img, x, 21, steel[0])
        else:
            if x <= 8:
                top_c, bot_c = steel[5], steel[3]
            elif x <= 11:
                top_c, bot_c = steel[6], steel[4]
            elif x <= 14:
                top_c, bot_c = steel[4], steel[2]
            else:
                top_c, bot_c = steel[2], steel[1]
            set_px(img, x, 19 + y_off, steel[0])
            set_px(img, x, 20 + y_off, top_c)
            set_px(img, x, 21 + y_off, steel[0] if y_off == 1 else bot_c)
            if y_off == 0:
                set_px(img, x, 22, steel[0])
    # Side clamp ear bolt on left of collar
    set_px(img, 5, 20, steel[0])
    set_px(img, 5, 21, steel[0])
    set_px(img, 6, 20, steel[5])

    # 5. Rolled white/cream near-rim bead of the elliptical bell mouth
    near_rim_pixels = [
        (23, 3, white[6]), (24, 3, cream[5]),
        (22, 4, white[6]), (23, 4, cream[5]),
        (21, 5, white[6]), (22, 5, cream[5]),
        (21, 6, white[6]), (22, 6, concrete[4]),
        (20, 7, white[6]), (21, 7, concrete[4]),
        (20, 8, white[6]),
        (20, 9, cream[6]),
        (20, 10, cream[6]),
        (20, 11, cream[5]),
        (20, 12, concrete[6]),
        (20, 13, concrete[6]),
        (20, 14, concrete[5]), (21, 14, concrete[4]),
        (21, 15, concrete[5]),
        (21, 16, concrete[5]), (22, 16, concrete[4]),
        (22, 17, cream[5]),
        (23, 18, cream[5]), (24, 18, cream[6]),
    ]
    for rx, ry, rc in near_rim_pixels:
        set_px(img, rx, ry, rc)

    # 6. Concave scarlet painted interior of the side-facing elliptical bell scoop
    for y, (rx0, rx1, far_x) in mouth_rows.items():
        # Far right rim of the bell ellipse
        set_px(img, far_x, y, red[0])
        for x in range(rx0, rx1 + 1):
            # Overhanging upper hood & left throat cast shadow inside upper-left of bell;
            # top-left light enters the lower-right concave bowl and curled lower lip.
            u = (x - rx0) / max(1, (rx1 - rx0))
            v = (y - 4) / 14.0
            illum = 0.52 * u + 0.68 * v
            if x == rx0 and y <= 11:
                c = red[0]
            elif illum < 0.26:
                c = red[1]
            elif illum < 0.46:
                c = red[2]
            elif illum < 0.68:
                c = red[3]
            elif illum < 0.88:
                c = red[4]
            else:
                c = red[5]
            set_px(img, x, y, c)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-braided-rush-mudboards", (32, 16), make_mudboards()),
        ("fa-harbor-ship-vent-cowl", (32, 32), make_ship_vent_cowl()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()