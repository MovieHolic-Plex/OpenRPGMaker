import math
import os
import random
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
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, col)


def in_ellipse(x, y, cx, cy, rx, ry):
    dx = (x - cx) / rx
    dy = (y - cy) / ry
    return (dx * dx + dy * dy) <= 1.0


def fill_ellipse(img, cx, cy, rx, ry, col):
    w, h = img.size
    for y in range(max(0, int(math.floor(cy - ry - 1))), min(h, int(math.ceil(cy + ry + 2)))):
        for x in range(max(0, int(math.floor(cx - rx - 1))), min(w, int(math.ceil(cx + rx + 2)))):
            if in_ellipse(x, y, cx, cy, rx, ry):
                px(img, x, y, col)


def draw_deck_pump():
    """fa-deck-pump: 32x48 px.
    Dark green cast-iron pump on an oval timber base, with a long curved handle
    over the crown and a thick brass spout projecting from the front.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wood = PAL["wood"]
    iron = PAL["midori"]
    brass = PAL["yellow"]
    steel = PAL["steel"]
    shadow = PAL["asphalt"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under oval timber base and right handle overhang
    fill_ellipse(img, 14.5, 42.6, 12.2, 4.1, shadow[1])
    fill_ellipse(img, 25.5, 43.0, 3.2, 1.6, shadow[1])
    fill_ellipse(img, 14.3, 42.6, 11.0, 3.4, shadow[0])

    # 2. Oval timber base (3/4 top-down oval plinth with 3px vertical front rim)
    bcx, bcy, brx, bry = 14.0, 38.4, 11.2, 4.1

    # Bottom outline of timber base (dy = 3)
    fill_ellipse(img, bcx, bcy + 3.0, brx, bry, wood[0])

    # Front vertical edge of timber base (dy = 1..2)
    for dy in (2.0, 1.0):
        for y in range(34, 47):
            for x in range(2, 27):
                if in_ellipse(x, y, bcx, bcy + dy, brx, bry):
                    if not in_ellipse(x - 1, y, bcx, bcy + dy, brx, bry) or not in_ellipse(x + 1, y, bcx, bcy + dy, brx, bry):
                        col = wood[0]
                    elif x in (8, 14, 20):
                        col = wood[1]
                    elif x <= 6:
                        col = wood[2]
                    elif x <= 13:
                        col = wood[4]
                    elif x <= 18:
                        col = wood[3]
                    elif x <= 21:
                        col = wood[2]
                    else:
                        col = wood[1]
                    px(img, x, y, col)

    # Top plane of oval timber base
    fill_ellipse(img, bcx, bcy, brx, bry, wood[0])
    irx, iry = brx - 1.0, bry - 0.9
    for y in range(33, 44):
        for x in range(3, 26):
            if in_ellipse(x, y, bcx, bcy, irx, iry):
                if x in (8, 14, 20):
                    col = wood[2]
                elif x < 13:
                    col = wood[5]
                elif x <= 18:
                    col = wood[4]
                else:
                    col = wood[3]
                # Subtle wood grain streaks
                if (y == 37 and x in (6, 7, 10, 11)) or (y == 39 and x in (5, 6, 9, 10, 12)):
                    col = wood[6]
                elif y == 40 and x in (16, 17, 21, 22):
                    col = wood[2]
                # Front bevel highlight of top wood plane
                if y >= 39 and not in_ellipse(x, y + 1, bcx, bcy, irx, iry):
                    if 6 <= x <= 13 and x != 8:
                        col = wood[6]
                    elif 14 < x <= 18:
                        col = wood[5]
                px(img, x, y, col)

    # Shadow cast by pump body onto timber base
    for y in range(35, 41):
        for x in range(8, 22):
            if in_ellipse(x, y, 14.8, 37.6, 6.3, 2.3) and in_ellipse(x, y, bcx, bcy, irx, iry):
                px(img, x, y, wood[1] if x >= 15 else wood[2])

    # Deck mounting bolts on wood base
    px(img, 5, 38, steel[5])
    px(img, 5, 39, steel[1])
    px(img, 22, 38, steel[4])
    px(img, 22, 39, steel[0])

    # 3. Cast-iron base flange
    fill_ellipse(img, 14.0, 37.3, 5.6, 2.1, iron[0])
    for y in range(34, 40):
        for x in range(8, 21):
            if in_ellipse(x, y, 14.0, 36.7, 5.5, 2.0):
                if not in_ellipse(x - 1, y, 14.0, 36.7, 5.5, 2.0) or not in_ellipse(x + 1, y, 14.0, 36.7, 5.5, 2.0) or not in_ellipse(x, y - 1, 14.0, 36.7, 5.5, 2.0):
                    col = iron[0]
                elif x <= 12:
                    col = iron[4]
                elif x <= 15:
                    col = iron[3]
                elif x <= 17:
                    col = iron[2]
                else:
                    col = iron[1]
                px(img, x, y, col)
    # Flange bolts
    px(img, 10, 37, steel[5])
    px(img, 14, 38, steel[5])
    px(img, 18, 37, steel[3])

    # 4. Main dark green cast-iron cylindrical column (x=10..18, y=16..36)
    col_shades = {
        10: iron[0],
        11: iron[3],
        12: iron[5],
        13: iron[4],
        14: iron[3],
        15: iron[2],
        16: iron[1],
        17: iron[2],
        18: iron[0],
    }
    for y in range(16, 36):
        for x in range(10, 19):
            px(img, x, y, col_shades[x])
    # Curved cylinder base merge into flange
    for x in range(11, 18):
        px(img, x, 36, col_shades[x])
    for x in range(12, 17):
        px(img, x, 37, iron[1] if x >= 15 else iron[2])

    # Lower 3/4 elliptical cast-iron collar around column
    for x in range(9, 20):
        cy_off = 1 if 12 <= x <= 16 else 0
        y_ring = 32 + cy_off
        if x in (9, 19):
            px(img, x, y_ring, iron[0])
            px(img, x, y_ring + 1, iron[0])
        else:
            top_c = iron[5] if x in (11, 12, 13) else (iron[4] if x in (10, 14) else (iron[3] if x == 15 else iron[2]))
            bot_c = iron[3] if x in (11, 12, 13) else (iron[2] if x in (10, 14, 15) else iron[1])
            px(img, x, y_ring, top_c)
            px(img, x, y_ring + 1, bot_c)
            px(img, x, y_ring + 2, iron[0] if x >= 15 else iron[1])

    # Upper neck collar under crown
    for x in range(9, 20):
        cy_off = 1 if 12 <= x <= 16 else 0
        y_ring = 16 + cy_off
        if x in (9, 19):
            px(img, x, y_ring, iron[0])
            px(img, x, y_ring + 1, iron[0])
        else:
            px(img, x, y_ring, iron[4] if x <= 14 else iron[2])
            px(img, x, y_ring + 1, iron[2] if x <= 14 else iron[1])
            px(img, x, y_ring + 2, iron[1] if x <= 13 else iron[0])

    # 5. Domed crown with clear 3/4 oval top plane (x=7..21, y=8..16)
    fill_ellipse(img, 14.0, 13.2, 6.7, 3.3, iron[0])
    for y in range(10, 17):
        for x in range(8, 21):
            if in_ellipse(x, y, 14.0, 13.0, 5.8, 2.7):
                if x <= 9:
                    col = iron[3]
                elif x <= 12:
                    col = iron[5]
                elif x <= 15:
                    col = iron[3]
                elif x <= 18:
                    col = iron[2]
                else:
                    col = iron[1]
                px(img, x, y, col)

    # Top oval plane of crown
    fill_ellipse(img, 14.0, 11.0, 6.2, 2.7, iron[0])
    for y in range(8, 15):
        for x in range(8, 21):
            if in_ellipse(x, y, 14.0, 11.1, 5.3, 2.0):
                if x <= 13 and y <= 11:
                    col = iron[5]
                elif x <= 16:
                    col = iron[4]
                else:
                    col = iron[3]
                # Bright front bevel separating crown top plane from crown side wall
                if y >= 12 and not in_ellipse(x, y + 1, 14.0, 11.1, 5.3, 2.0):
                    col = iron[6] if 10 <= x <= 13 else (iron[5] if x <= 16 else iron[3])
                px(img, x, y, col)

    # Stuffing-box gland boss and hole in center of crown top plane
    rect(img, 12, 10, 16, 11, iron[3])
    px(img, 12, 10, iron[5])
    hline(img, 13, 15, 11, iron[0])

    # 6. Vertical steel piston rod entering crown center (x=13..15, y=4..11)
    for y in range(5, 11):
        px(img, 13, y, steel[0])
        px(img, 14, y, steel[6] if y >= 6 else steel[3])
        px(img, 15, y, steel[1])
    px(img, 14, 11, steel[4])

    # 7. Left fulcrum bracket rising from crown flange
    bracket_core = [(7, y) for y in range(7, 12)] + [(8, y) for y in range(7, 12)]
    for bx, by in bracket_core:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            px(img, bx + dx, by + dy, iron[0])
    for bx, by in bracket_core:
        px(img, bx, by, iron[4] if bx == 7 else iron[2])

    # 8. Long curved handle arching over the crown and sweeping down on the right
    handle_core = []
    handle_spans = [
        (7, 6, 7),
        (8, 5, 6),
        (9, 4, 5),
        (10, 3, 4),
        (11, 3, 4),
        (12, 3, 4),
        (13, 3, 4),
        (14, 3, 4),
        (15, 3, 4),
        (16, 3, 4),
        (17, 3, 4),
        (18, 3, 4),
        (19, 4, 5),
        (20, 4, 5),
        (21, 5, 6),
        (22, 6, 7),
        (23, 7, 9),
        (24, 9, 12),
        (25, 12, 17),
        (26, 17, 22),
        (27, 22, 25),
    ]
    for hx, y0, y1 in handle_spans:
        for hy in range(y0, y1 + 1):
            handle_core.append((hx, hy))
        # For vertical runs, make core 2px wide horizontally so arm stays sturdy
        if y1 - y0 >= 2:
            for hy in range(y0 + 1, y1 + 1):
                handle_core.append((hx + 1, hy))

    # Counterweight ball at end of curved handle (centered around 27.5, 26.5)
    ball_core = []
    for by in range(24, 29):
        for bx in range(25, 30):
            if in_ellipse(bx, by, 27.2, 26.2, 2.1, 2.1):
                ball_core.append((bx, by))

    all_handle = set(handle_core) | set(ball_core)
    # 1px watertight dark iron outline around entire handle + ball
    for hx, hy in all_handle:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (hx + dx, hy + dy) not in all_handle:
                px(img, hx + dx, hy + dy, iron[0])

    # Shade handle interior with top-left light
    for hx, hy in handle_core:
        if (hx, hy - 1) not in all_handle or (hx - 1, hy) not in all_handle:
            if 11 <= hx <= 15 and hy == 3:
                col = iron[6]
            else:
                col = iron[5]
        elif (hx, hy + 1) not in all_handle or (hx + 1, hy) not in all_handle:
            col = iron[2] if hx >= 22 else iron[3]
        else:
            col = iron[4]
        px(img, hx, hy, col)

    # Shade counterweight grip ball
    for bx, by in ball_core:
        if bx <= 27 and by <= 25:
            col = iron[6] if (bx == 26 and by == 25) else iron[5]
        elif bx <= 27 and by == 26:
            col = iron[4]
        elif bx == 28 or by == 27:
            col = iron[2]
        else:
            col = iron[1]
        px(img, bx, by, col)

    # Pivot pins at left fulcrum and center plunger clevis
    px(img, 7, 7, steel[6])
    px(img, 8, 7, steel[3])
    px(img, 13, 2, iron[0])
    px(img, 14, 2, iron[0])
    px(img, 15, 2, iron[0])
    px(img, 13, 3, iron[4])
    px(img, 14, 3, brass[5])
    px(img, 15, 3, iron[3])
    px(img, 14, 4, iron[2])

    # 9. Thick brass spout projecting from the front of the column (y=20..33)
    # Cast shadow on column below and right of projecting spout
    for sy in range(27, 35):
        for sx in range(13, 18):
            if sx <= 17:
                px(img, sx, sy, iron[0] if sx >= 15 else iron[1])

    # Green cast-iron boss mounting collar on front of column
    fill_ellipse(img, 14.0, 22.5, 4.2, 2.6, iron[0])
    for sy in range(20, 26):
        for sx in range(11, 18):
            if in_ellipse(sx, sy, 14.0, 22.5, 3.3, 1.9):
                px(img, sx, sy, iron[4] if sx <= 13 else (iron[3] if sx == 14 else iron[1]))

    # Brass mounting ring at back of spout
    hline(img, 12, 16, 21, brass[0])
    for sx, c in ((11, brass[0]), (12, brass[4]), (13, brass[5]), (14, brass[4]), (15, brass[3]), (16, brass[1]), (17, brass[0])):
        px(img, sx, 22, c)

    # Thick horizontal projecting brass pipe top plane (y=23..28, x=11..17)
    spout_cols = {
        11: brass[0],
        12: brass[3],
        13: brass[5],
        14: brass[4],
        15: brass[3],
        16: brass[1],
        17: brass[0],
    }
    for sy in range(23, 29):
        for sx in range(11, 18):
            px(img, sx, sy, spout_cols[sx])
    # Extra top-left specular gleam along projecting barrel
    px(img, 14, 24, brass[5])
    px(img, 14, 25, brass[5])

    # Flared brass nozzle collar at front elbow (x=10..18, y=29..30)
    for sx, c in ((10, brass[0]), (11, brass[3]), (12, brass[5]), (13, brass[5]), (14, brass[4]), (15, brass[3]), (16, brass[2]), (17, brass[1]), (18, brass[0])):
        px(img, sx, 29, c)
    for sx, c in ((10, brass[0]), (11, brass[2]), (12, brass[3]), (13, brass[4]), (14, brass[3]), (15, brass[2]), (16, brass[1]), (17, brass[1]), (18, brass[0])):
        px(img, sx, 30, c)

    # Downward-facing thick brass spout mouth with dark bore (y=31..33)
    for sx, c in ((11, brass[0]), (12, brass[2]), (13, ink[0]), (14, ink[0]), (15, ink[0]), (16, brass[1]), (17, brass[0])):
        px(img, sx, 31, c)
    for sx, c in ((11, brass[0]), (12, brass[0]), (13, ink[0]), (14, ink[0]), (15, brass[1]), (16, brass[0]), (17, brass[0])):
        px(img, sx, 32, c)
    hline(img, 12, 16, 33, brass[0])

    return img


def draw_pearl_oyster_shell():
    """fa-pearl-oyster-shell: 32x32 px.
    An empty oyster shell rests open on the sand, its tall scalloped back
    framing one black pearl in the lavender cup above a rough chalk-white front lip.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    white = PAL["white"]
    pave = PAL["pavement"]
    navy = PAL["navy"]
    pink = PAL["pink"]
    kuro = PAL["kuro"]
    glass = PAL["glass"]
    cream = PAL["cream"]
    soil = PAL["soil"]
    ink = PAL["ink"]

    # 1. Organic sand bed underneath the open shell (y=20..30, x=2..29)
    def in_sand(x, y):
        return in_ellipse(x, y, 13.5, 25.8, 11.8, 4.1) or in_ellipse(x, y, 18.8, 26.2, 10.2, 3.8)

    for y in range(20, 31):
        for x in range(1, 31):
            if in_sand(x, y):
                edge = not (in_sand(x - 1, y) and in_sand(x + 1, y) and in_sand(x, y - 1) and in_sand(x, y + 1))
                if edge:
                    col = cream[0] if (y >= 27 or x >= 22) else cream[1]
                elif x < 11 and y <= 25:
                    col = cream[5]
                elif x < 17 and y <= 26:
                    col = cream[4]
                elif x < 23 and y <= 27:
                    col = cream[3]
                elif y <= 28 and x < 26:
                    col = cream[2]
                else:
                    col = cream[1]
                px(img, x, y, col)

    # Deterministic sand ripples and grain speckles
    for sx, sy, sc in (
        (5, 25, cream[5]), (8, 27, cream[4]), (11, 28, cream[4]), (15, 28, cream[3]),
        (20, 28, cream[3]), (24, 26, cream[4]), (6, 26, cream[2]), (18, 29, cream[1]),
        (25, 27, cream[1]), (9, 24, cream[5]),
    ):
        if in_sand(sx, sy):
            px(img, sx, sy, sc)

    # Opaque dark contact shadow directly under the chalk-white front lip
    for y in range(23, 28):
        for x in range(5, 27):
            if in_ellipse(x, y, 15.5, 24.8, 10.2, 2.6) and in_sand(x, y):
                px(img, x, y, soil[0] if in_ellipse(x, y, 15.5, 24.5, 8.8, 1.9) else cream[0])

    # 2. Tall scalloped back valve (y=1..16, x=4..27) fanning up from hinge (15.5, 17.0)
    hcx, hcy = 15.5, 17.0
    max_ang = 1.03

    def back_shell_rmax(ang):
        base = 14.7 * math.cos(ang * 0.60)
        wave = 1.15 * math.cos(ang * 5.0 * math.pi / (2.0 * max_ang))
        return base + wave

    def in_back_shell(x, y):
        if y > 16 or y < 1:
            return False
        dx = x - hcx
        dy = hcy - y
        if dy <= 0:
            return False
        ang = math.atan2(dx, dy)
        if abs(ang) > max_ang:
            return False
        dist = math.hypot(dx, dy)
        return dist <= back_shell_rmax(ang)

    for y in range(1, 17):
        for x in range(3, 29):
            if in_back_shell(x, y):
                edge = not (
                    in_back_shell(x - 1, y)
                    and in_back_shell(x + 1, y)
                    and in_back_shell(x, y - 1)
                    and (y == 16 or in_back_shell(x, y + 1))
                )
                dx = x - hcx
                dy = hcy - y
                ang = math.atan2(dx, dy)
                dist = math.hypot(dx, dy)
                rmax = back_shell_rmax(ang)
                rim_d = rmax - dist
                phase = ang * 5.0 * math.pi / (2.0 * max_ang)
                flute_slope = math.sin(phase)

                if edge:
                    col = pave[1] if x >= 21 else white[0]
                elif rim_d < 1.9:
                    # Chalk-white scalloped outer rim of upper shell
                    if x <= 14:
                        col = white[6] if flute_slope <= 0.2 else white[5]
                    elif x <= 21:
                        col = white[5] if flute_slope <= 0.0 else white[4]
                    else:
                        col = white[4] if flute_slope <= -0.1 else white[3]
                elif dist < 6.2:
                    # Deep hinge recess behind pearl for high contrast framing
                    col = ink[2] if flute_slope > 0.1 else pave[2]
                else:
                    # Radiating scalloped pearly flutes
                    if flute_slope < -0.35:
                        col = white[4] if x <= 18 else white[3]
                    elif flute_slope < 0.05:
                        col = pink[4] if (9.0 < dist < 11.8 and x in (10, 15, 20)) else white[2]
                    elif flute_slope < 0.45:
                        col = navy[5] if dist < 11.5 else white[1]
                    else:
                        col = white[0] if dist >= 9.0 else pave[2]
                px(img, x, y, col)

    # 3. Lower valve exterior: rough chalk-white front lip (y=15..25, x=4..27)
    def front_lip_ymax(x):
        dx = (x - 15.5) / 11.6
        if abs(dx) > 1.0:
            return -1.0
        oval_y = 18.8 + 5.6 * math.sqrt(max(0.0, 1.0 - dx * dx))
        scallop = 0.75 * math.cos((x - 15.5) * 0.95)
        return oval_y + scallop

    def in_lower_valve(x, y):
        ym = front_lip_ymax(x)
        if ym < 0:
            return False
        dx = (x - 15.5) / 11.6
        top_y = 17.5 - 3.6 * math.sqrt(max(0.0, 1.0 - dx * dx))
        return top_y <= y <= ym

    for y in range(14, 27):
        for x in range(3, 29):
            if in_lower_valve(x, y):
                edge = not (
                    in_lower_valve(x - 1, y)
                    and in_lower_valve(x + 1, y)
                    and in_lower_valve(x, y + 1)
                )
                ym = front_lip_ymax(x)
                depth_from_bottom = ym - y
                scallop_ridge = math.cos((x - 15.5) * 0.95)

                if edge and y >= 18:
                    col = pave[1] if (x >= 20 or y >= 24) else white[0]
                elif depth_from_bottom < 1.5:
                    # Craggy lower chalk strata
                    col = white[2] if x >= 19 else (white[3] if scallop_ridge > 0 else white[2])
                elif depth_from_bottom < 2.8:
                    # Rough middle chalk ridge
                    if x <= 15:
                        col = white[5] if scallop_ridge > -0.1 else white[3]
                    elif x <= 21:
                        col = white[4] if scallop_ridge > 0.0 else white[2]
                    else:
                        col = white[3] if scallop_ridge > 0.1 else white[1]
                else:
                    # Bright bumpy chalk-white upper lip margin
                    if x <= 16:
                        col = white[6] if ((x + y) % 3 != 0) else white[5]
                    elif x <= 22:
                        col = white[5] if ((x + y) % 2 == 0) else white[4]
                    else:
                        col = white[4] if scallop_ridge > 0 else white[3]
                px(img, x, y, col)

    # 4. Lavender cup (concave mother-of-pearl interior basin, x=6..25, y=14..21)
    ccx, ccy, crx, cry = 15.5, 17.6, 9.6, 3.6
    for y in range(14, 22):
        for x in range(6, 26):
            if in_ellipse(x, y, ccx, ccy, crx, cry):
                # Hinge shadow line along top of cup
                if not in_ellipse(x, y - 1, ccx, ccy, crx, cry):
                    col = ink[2] if x <= 19 else pave[2]
                # Bright pearly rim transition along front edge of cup before chalk-white lip
                elif not in_ellipse(x, y + 1, ccx, ccy, crx, cry):
                    col = white[3] if 10 <= x <= 21 else white[2]
                else:
                    # Concave bowl lighting: top-left inner wall shaded, right/bottom floor glowing lavender
                    nx = (x - ccx) / crx
                    ny = (y - ccy) / cry
                    val = nx * 0.65 + ny * 0.55
                    if val < -0.35:
                        col = pave[2]
                    elif val < -0.10:
                        col = white[0]
                    elif val < 0.18:
                        col = navy[5]
                    elif val < 0.42:
                        col = pink[4] if (y == 18 and x in (19, 20)) else white[1]
                    else:
                        col = navy[5] if y == 17 else white[2]
                px(img, x, y, col)

    # Extra lavender iridescence accents inside cup around the pearl
    for lx, ly, lc in (
        (9, 17, navy[4]), (10, 18, navy[5]), (11, 19, navy[5]),
        (19, 17, navy[5]), (20, 17, navy[5]), (21, 18, white[2]),
        (18, 19, navy[5]), (12, 19, white[1]),
    ):
        px(img, lx, ly, lc)

    # 5. Cast shadow of black pearl inside the lavender cup (bottom-right)
    for sx, sy, sc in (
        (15, 19, ink[1]), (16, 19, ink[1]), (17, 19, ink[2]), (18, 19, ink[2]),
        (18, 18, ink[1]), (19, 18, ink[2]), (19, 17, pave[2]),
    ):
        px(img, sx, sy, sc)

    # 6. One lustrous black pearl (7x7 px circle at x=12..18, y=13..19)
    pearl_rows = {
        13: [(14, kuro[0]), (15, kuro[0]), (16, kuro[0])],
        14: [(13, kuro[0]), (14, kuro[6]), (15, kuro[4]), (16, kuro[2]), (17, kuro[0])],
        15: [(12, kuro[0]), (13, kuro[5]), (14, white[6]), (15, glass[3]), (16, kuro[2]), (17, kuro[1]), (18, kuro[0])],
        16: [(12, kuro[0]), (13, kuro[3]), (14, glass[2]), (15, kuro[2]), (16, kuro[1]), (17, kuro[1]), (18, kuro[0])],
        17: [(12, kuro[0]), (13, kuro[2]), (14, kuro[1]), (15, kuro[1]), (16, kuro[2]), (17, navy[4]), (18, kuro[0])],
        18: [(13, kuro[0]), (14, kuro[1]), (15, kuro[2]), (16, pave[2]), (17, kuro[0])],
        19: [(14, kuro[0]), (15, kuro[0]), (16, kuro[0])],
    }
    for py, row in pearl_rows.items():
        for px_x, pcol in row:
            px(img, px_x, py, pcol)

    return img


def draw_hardtack_tin():
    """fa-hardtack-tin: 32x32 px.
    Thick square biscuits stand edgewise in an open blue tin, with a perforated
    biscuit laid flat on top and a broad silver clasp on the front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    steel = PAL["steel"]
    bisc = PAL["cedar"]
    shadow = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the tin
    hline(img, 3, 28, 28, shadow[1])
    hline(img, 4, 27, 28, shadow[0])
    hline(img, 5, 26, 29, shadow[1])
    hline(img, 7, 24, 29, shadow[0])

    # 2. Open blue tin upper walls & dark interior cavity (x=3..28, y=5..16)
    hline(img, 4, 27, 5, blue[0])
    hline(img, 4, 27, 6, blue[4])
    vline(img, 3, 6, 26, blue[0])
    vline(img, 4, 6, 15, blue[5])
    vline(img, 27, 6, 15, blue[2])
    vline(img, 28, 6, 26, blue[0])
    rect(img, 5, 7, 26, 15, blue[0])

    # 3. Thick square biscuits standing edgewise inside the open tin (x=5..26, y=3..15)
    # 6 thick upright slices side-by-side running front-to-back, protruding slightly at y=3..5
    slices = [(5, 7), (9, 11), (13, 15), (17, 19), (21, 23), (25, 26)]

    # Closed biscuit outlines where protruding above tin rim (y=3..5) and seams between slices
    px(img, 4, 4, bisc[0])
    px(img, 4, 5, bisc[0])
    px(img, 27, 4, bisc[0])
    px(img, 27, 5, bisc[0])
    for seam_x in (8, 12, 16, 20, 24):
        vline(img, seam_x, 4, 13, bisc[0])
        vline(img, seam_x, 14, 15, bisc[1])

    for x0, x1 in slices:
        # Top outline of each upright biscuit
        hline(img, x0, x1, 3, bisc[0])
        # Horizontal top edge of upright square biscuit (y=4..11)
        for y in range(4, 12):
            for x in range(x0, x1 + 1):
                if x == x0:
                    col = bisc[6]
                elif x == x1:
                    col = bisc[3] if y in (6, 9) else bisc[4]
                else:
                    col = bisc[4] if y in (7, 10) else bisc[5]
                px(img, x, y, col)
        # Front 90-degree square corner bevel (y=12)
        for x in range(x0, x1 + 1):
            px(img, x, 12, bisc[6] if x == x0 else bisc[5])
        # Front vertical biscuit edge diving down into tin behind front rim (y=13..15)
        for x in range(x0, x1 + 1):
            px(img, x, 13, bisc[4] if x == x0 else bisc[3])
            px(img, x, 14, bisc[3] if x == x0 else bisc[2])
            px(img, x, 15, bisc[2] if x == x0 else bisc[1])

    # Cast shadow from flat biscuit onto rightmost upright biscuit (x=26, y=6..15)
    vline(img, 26, 6, 15, bisc[1])

    # 4. One perforated square hardtack biscuit laid flat on top (x=13..25, y=5..15)
    # Leaves two full upright biscuits (x=5..11) unobstructed on the left + back crowns across y=3..4
    rect(img, 13, 5, 25, 15, bisc[0])

    # Foreshortened square flat top face (x=14..24, y=6..12 -> 11x7 inner face)
    for y in range(6, 13):
        for x in range(14, 25):
            if (y == 6 and x <= 22) or (x == 14 and y <= 11):
                col = bisc[6]
            elif x == 24 or (y == 12 and x >= 22):
                col = bisc[4]
            elif y == 12:
                col = bisc[6] if x <= 19 else bisc[5]
            else:
                col = bisc[5]
            px(img, x, y, col)

    # 3x3 symmetric grid of docker perforations on flat biscuit top face
    for hy in (7, 9, 11):
        for hx in (16, 19, 22):
            px(img, hx, hy, bisc[1])
            px(img, hx + 1, hy, bisc[6])

    # Thick toasted front vertical edge of the flat biscuit (y=13..14, x=14..24)
    for y in (13, 14):
        for x in range(14, 25):
            if x <= 15:
                col = bisc[4] if y == 13 else bisc[3]
            elif x <= 21:
                col = bisc[3]
            else:
                col = bisc[2]
            px(img, x, y, col)

    # 5. Front face of the open blue tin (x=3..28, y=16..27)
    # Rolled front metal rim (y=16) and undercut shadow (y=17)
    hline(img, 4, 10, 16, blue[5])
    hline(img, 21, 26, 16, blue[4])
    px(img, 27, 16, blue[3])
    hline(img, 4, 10, 17, blue[1])
    hline(img, 21, 27, 17, blue[0])

    # Main painted blue tin front face (y=18..26, x=4..27)
    for y in range(18, 27):
        for x in range(4, 28):
            if x == 4:
                col = blue[3]
            elif x == 5:
                col = blue[4]
            elif x <= 18:
                col = blue[3]
            elif x <= 25:
                col = blue[2]
            else:
                col = blue[1]
            px(img, x, y, col)

    # Embossed tin side panel details & bottom rolled bead seam
    vline(img, 7, 19, 23, blue[2])
    vline(img, 8, 19, 23, blue[4])
    vline(img, 23, 19, 23, blue[1])
    vline(img, 24, 19, 23, blue[3])
    hline(img, 5, 11, 25, blue[4])
    hline(img, 21, 25, 25, blue[3])
    hline(img, 4, 27, 26, blue[1])
    px(img, 5, 26, blue[2])

    # Rounded bottom corners and bottom blue outline
    px(img, 3, 26, blue[0])
    px(img, 28, 26, blue[0])
    px(img, 4, 26, blue[0])
    px(img, 27, 26, blue[0])
    hline(img, 4, 27, 27, blue[0])

    # Cast shadow of the broad silver clasp on the blue tin front face
    hline(img, 12, 20, 25, blue[0])
    vline(img, 21, 18, 24, blue[0])

    # 6. Broad silver clasp centered on the front face (x=11..20, y=16..24)
    # Top hook gripping front rim (y=16..17)
    px(img, 11, 16, steel[0])
    hline(img, 12, 17, 16, steel[6])
    hline(img, 18, 19, 16, steel[5])
    px(img, 20, 16, steel[0])

    px(img, 11, 17, steel[0])
    hline(img, 12, 19, 17, steel[2])
    px(img, 20, 17, steel[0])

    # Broad silver latch plate (x=11..20, y=18..24) with beveled corners at y=24
    vline(img, 11, 18, 23, steel[0])
    vline(img, 20, 18, 23, steel[0])
    hline(img, 12, 19, 24, steel[0])
    px(img, 11, 24, blue[2])
    px(img, 20, 24, blue[0])

    rect(img, 12, 18, 19, 23, steel[4])
    # Top and left bright silver bevel
    hline(img, 12, 18, 18, steel[6])
    px(img, 19, 18, steel[5])
    vline(img, 12, 18, 22, steel[6])
    px(img, 12, 23, steel[5])
    # Diagonal metallic sheen
    px(img, 13, 19, steel[6])
    px(img, 14, 19, steel[5])
    px(img, 13, 20, steel[5])
    px(img, 17, 19, steel[5])
    # Shaded right and bottom inner bevel
    vline(img, 19, 19, 23, steel[2])
    hline(img, 13, 19, 23, steel[2])

    # Central clasp toggle slot + thumb catch + flanking rivets
    px(img, 15, 20, steel[1])
    px(img, 16, 20, steel[1])
    px(img, 15, 21, steel[0])
    px(img, 16, 21, steel[1])
    px(img, 15, 22, steel[6])
    px(img, 16, 22, steel[5])
    px(img, 13, 21, steel[2])
    px(img, 18, 21, steel[2])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-deck-pump", (32, 48), draw_deck_pump()),
        ("fa-pearl-oyster-shell", (32, 32), draw_pearl_oyster_shell()),
        ("fa-hardtack-tin", (32, 32), draw_hardtack_tin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()