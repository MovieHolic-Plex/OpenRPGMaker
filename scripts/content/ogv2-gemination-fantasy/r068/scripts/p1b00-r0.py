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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put_px(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put_px(img, x, y, col)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x},{y})")


def draw_octagonal_bath_seat() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    iron = PAL["kuro"]
    cop = PAL["orange"]
    wat = PAL["glass"]
    shd = PAL["ink"]

    # Foreshortened octagonal top rim bounds: y -> (x_left, x_right)
    oct_bounds = {
        5: (9, 22),
        6: (7, 24),
        7: (5, 26),
        8: (3, 28),
        9: (2, 29),
        10: (2, 29),
        11: (2, 29),
        12: (2, 29),
        13: (2, 29),
        14: (3, 28),
        15: (5, 26),
        16: (7, 24),
        17: (9, 22),
    }

    bot_rim_y = {}
    for y, (xl, xr) in oct_bounds.items():
        for x in range(xl, xr + 1):
            if x not in bot_rim_y or y > bot_rim_y[x]:
                bot_rim_y[x] = y

    wall_h = 11

    # 1. Opaque contact shadow beneath the octagonal base (shifted slightly bottom-right)
    for x in range(4, 29):
        by = bot_rim_y[x] + wall_h
        put_px(img, x + 1, by, shd[0])
        if 8 <= x <= 24:
            put_px(img, x, by + 1, shd[0])
            if 10 <= x <= 23:
                put_px(img, x + 1, by + 1, shd[1])

    # 2. Front 3-faceted vertical walls of the octagonal iron basin
    for x in range(2, 30):
        ry = bot_rim_y[x]
        by = ry + wall_h
        for dy in range(1, wall_h + 1):
            y = ry + dy
            if x in (2, 29) or dy == wall_h:
                col = iron[0]
            elif x <= 8:
                # Front-left chamfer panel (lit from top-left)
                if x == 8:
                    col = iron[5] if dy < wall_h - 1 else iron[3]
                elif dy == 3:
                    col = iron[5]
                elif dy == 4:
                    col = iron[2]
                elif dy == 9:
                    col = iron[4]
                elif dy == 10:
                    col = iron[2]
                else:
                    col = iron[4] if dy <= 5 else iron[3]
            elif x <= 22:
                # Front-center flat panel
                if x == 9:
                    col = iron[4]
                elif x == 22:
                    col = iron[1]
                elif dy == 3:
                    col = iron[4]
                elif dy == 4:
                    col = iron[1]
                elif dy == 9:
                    col = iron[3]
                elif dy == 10:
                    col = iron[1]
                else:
                    col = iron[3] if dy <= 2 else iron[2]
            else:
                # Front-right chamfer panel (shaded away from top-left light)
                if x == 23:
                    col = iron[0]
                elif dy == 3:
                    col = iron[3]
                elif dy == 4:
                    col = iron[0]
                elif dy == 9:
                    col = iron[2]
                elif dy == 10:
                    col = iron[0]
                else:
                    col = iron[2] if dy <= 5 else iron[1]
            put_px(img, x, y, col)

    # Recessed front-center decorative iron plate, rivets, and copper drain plug
    fill_rect(img, 11, 22, 20, 25, iron[1])
    hline(img, 11, 20, 22, iron[0])
    vline(img, 11, 22, 25, iron[0])
    hline(img, 12, 20, 25, iron[3])
    for rx, ry in [(4, 19), (7, 20), (4, 23), (7, 24)]:
        put_px(img, rx, ry, iron[6])
    for rx, ry in [(12, 23), (19, 23), (12, 24), (19, 24)]:
        put_px(img, rx, ry, iron[5])
    for rx, ry in [(25, 20), (27, 19), (25, 24), (27, 23)]:
        put_px(img, rx, ry, iron[3])
    # Copper drain boss on front center
    put_px(img, 15, 23, cop[4])
    put_px(img, 16, 23, cop[3])
    put_px(img, 15, 24, cop[2])
    put_px(img, 16, 24, cop[0])

    # 3. Octagonal basin top iron rim before placing water, seat, and armrests
    for y, (xl, xr) in oct_bounds.items():
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (5, 17):
                put_px(img, x, y, iron[0])
            elif y == 16 and 9 <= x <= 22:
                put_px(img, x, y, iron[5] if x <= 16 else iron[4])
            elif y == 15 and x in (7, 8, 23, 24):
                put_px(img, x, y, iron[4] if x < 16 else iron[3])
            else:
                put_px(img, x, y, iron[3])
    # Front outer rim crisp dark lip at y=17 (and chamfer outer lips)
    hline(img, 9, 22, 17, iron[0])
    hline(img, 9, 16, 16, iron[5])
    hline(img, 17, 22, 16, iron[4])
    for x in (7, 8):
        put_px(img, x, 16, iron[0])
        put_px(img, x, 15, iron[5])
    for x in (23, 24):
        put_px(img, x, 16, iron[0])
        put_px(img, x, 15, iron[3])

    # 4. Open front water surface between the two armrests (x=8..23, y=10..15)
    for y in range(10, 16):
        xl, xr = (9, 22) if y == 15 else (8, 23)
        for x in range(xl, xr + 1):
            if y == 10:
                col = wat[0] if x <= 10 else wat[1]
            elif y == 11:
                col = wat[1] if x <= 9 else (wat[2] if x <= 19 else wat[3])
            elif y == 12:
                col = wat[2] if x <= 9 else wat[3]
            elif y == 13:
                col = wat[2] if x == 8 else wat[4]
            elif y == 14:
                col = wat[3] if x <= 9 else wat[4]
            else:
                col = wat[4] if x <= 14 else wat[5]
            put_px(img, x, y, col)

    # Water surface ripples & bright top-left specular glints
    hline(img, 11, 16, 12, wat[5])
    hline(img, 12, 14, 12, wat[6])
    hline(img, 13, 18, 13, wat[2])
    hline(img, 16, 21, 14, wat[5])
    put_px(img, 18, 14, wat[6])
    put_px(img, 19, 14, wat[6])
    hline(img, 10, 13, 15, wat[5])
    put_px(img, 11, 15, wat[6])

    # 5. Broad copper seat spanning the back half of the octagonal basin (y=3..10)
    # Raised back bolster lip (y=3..4)
    hline(img, 9, 22, 3, cop[0])
    put_px(img, 8, 4, cop[0])
    hline(img, 9, 16, 4, cop[5])
    hline(img, 17, 21, 4, cop[4])
    put_px(img, 22, 4, cop[3])
    put_px(img, 23, 4, cop[0])

    # Broad copper seat top deck (y=5..8) conforming to back octagon
    seat_spans = {5: (7, 24), 6: (5, 26), 7: (3, 28), 8: (3, 28)}
    for y, (xl, xr) in seat_spans.items():
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                col = cop[0]
            elif y == 5:
                col = cop[2] if 9 <= x <= 22 else cop[4]
            elif y == 8 and 8 <= x <= 23:
                col = cop[5] if x <= 17 else cop[4]
            else:
                if x <= 13:
                    col = cop[4]
                elif x <= 21:
                    col = cop[3]
                else:
                    col = cop[2]
            put_px(img, x, y, col)

    # Hammered copper seat plank seams & bright copper rivets
    for sx in (11, 16, 20):
        vline(img, sx, 5, 7, cop[2])
        put_px(img, sx + 1, 6, cop[5])
    hline(img, 9, 15, 6, cop[5])

    # Front vertical apron of the copper seat overhanging the water (x=8..23, y=9..10)
    for x in range(8, 24):
        put_px(img, x, 9, cop[2] if x <= 16 else cop[1])
        put_px(img, x, 10, cop[0])
    for rx in (10, 15, 21):
        put_px(img, rx, 9, cop[4] if rx < 16 else cop[3])

    # 6. Two blocky copper armrests flanking the open water (left: x=2..7, right: x=24..29, y=7..15)
    # Left blocky armrest
    fill_rect(img, 2, 7, 7, 15, cop[0])
    fill_rect(img, 3, 8, 6, 10, cop[4])
    hline(img, 3, 5, 8, cop[5])
    put_px(img, 3, 9, cop[5])
    hline(img, 3, 6, 11, cop[5])  # front top bevel
    # Front block face (y=12..14)
    fill_rect(img, 3, 12, 6, 14, cop[2])
    vline(img, 6, 12, 14, cop[1])
    put_px(img, 4, 13, cop[4])  # blocky rivet
    put_px(img, 5, 13, cop[1])

    # Right blocky armrest
    fill_rect(img, 24, 7, 29, 15, cop[0])
    fill_rect(img, 25, 8, 28, 10, cop[3])
    vline(img, 25, 8, 10, cop[4])
    hline(img, 25, 28, 11, cop[4])  # front top bevel
    # Front block face (y=12..14)
    fill_rect(img, 25, 12, 28, 14, cop[1])
    vline(img, 25, 12, 13, cop[2])
    put_px(img, 27, 13, cop[3])  # blocky rivet
    put_px(img, 28, 13, cop[0])

    return img


def draw_shield_lid_dough_bin() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    iron = PAL["kuro"]
    cop = PAL["orange"]
    dough = PAL["cream"]
    shd = PAL["ink"]

    # 1. Opaque contact shadow at base
    hline(img, 5, 28, 30, shd[0])
    hline(img, 9, 23, 30, shd[1])
    vline(img, 28, 28, 30, shd[0])

    # 2. Round copper shield lid tipped up steeply at the back (x=5..26, y=1..14)
    cx, cy = 15.5, 8.0
    rx, ry = 10.5, 6.8
    # Back-top 3D rim thickness shifted (-0.6, -0.8)
    for y in range(1, 15):
        for x in range(5, 27):
            dx_b = (x - (cx - 0.5)) / rx
            dy_b = (y - (cy - 0.8)) / ry
            if dx_b * dx_b + dy_b * dy_b <= 1.0:
                put_px(img, x, y, cop[0])

    for y in range(1, 16):
        for x in range(5, 27):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                d = math.sqrt(d2)
                # Directional light from top-left
                light = (-0.65 * nx - 0.75 * ny)
                if d >= 0.88:
                    col = cop[0]
                elif d >= 0.72:
                    # Raised outer shield rim
                    if light > 0.35:
                        col = cop[5]
                    elif light > 0.0:
                        col = cop[4]
                    elif light > -0.35:
                        col = cop[3]
                    else:
                        col = cop[1]
                elif d >= 0.63:
                    # Incised dark groove inside shield rim
                    col = cop[1] if light >= 0 else cop[0]
                else:
                    # Hammered copper shield field
                    diag = nx + ny
                    if -0.35 <= diag <= 0.05:
                        col = cop[4] if ny < 0 else cop[3]
                    elif diag < -0.35:
                        col = cop[5] if d < 0.45 else cop[4]
                    elif diag <= 0.45:
                        col = cop[3] if nx < 0.2 else cop[2]
                    else:
                        col = cop[1]
                put_px(img, x, y, col)

    # Shield rim rivets
    for rvx, rvy in [(8, 5), (12, 3), (19, 3), (23, 5), (7, 9), (24, 9)]:
        put_px(img, rvx, rvy, cop[5])
        put_px(img, rvx + 1, rvy, cop[1])

    # Central raised round shield boss (umbo) at x=13..18, y=5..9
    boss_pts = [
        (14, 5, cop[0]), (15, 5, cop[0]), (16, 5, cop[0]), (17, 5, cop[0]),
        (13, 6, cop[0]), (14, 6, cop[5]), (15, 6, cop[5]), (16, 6, cop[4]), (17, 6, cop[2]), (18, 6, cop[0]),
        (13, 7, cop[0]), (14, 7, cop[5]), (15, 7, cop[4]), (16, 7, cop[3]), (17, 7, cop[1]), (18, 7, cop[0]),
        (13, 8, cop[0]), (14, 8, cop[3]), (15, 8, cop[3]), (16, 8, cop[2]), (17, 8, cop[1]), (18, 8, cop[0]),
        (14, 9, cop[0]), (15, 9, cop[0]), (16, 9, cop[0]), (17, 9, cop[0]),
    ]
    for bx, by, bc in boss_pts:
        put_px(img, bx, by, bc)

    # 3. Square black iron bin (top plane y=13..19, front face y=20..29, corner feet y=29..30)
    # Top foreshortened square rim (x=4..27, y=13..19)
    fill_rect(img, 4, 13, 27, 19, iron[0])
    # Left & right iron side rims visible flanking the dough
    vline(img, 5, 14, 19, iron[5])
    vline(img, 6, 14, 19, iron[3])
    vline(img, 25, 14, 19, iron[2])
    vline(img, 26, 14, 19, iron[3])
    # Iron hinge brackets at back corners
    fill_rect(img, 8, 12, 9, 13, iron[3])
    put_px(img, 8, 12, iron[5])
    fill_rect(img, 22, 12, 23, 13, iron[2])

    # Front rim bar at y=19..20 (exposed on left & right corners)
    hline(img, 5, 26, 19, iron[4])
    hline(img, 18, 26, 19, iron[3])
    hline(img, 4, 27, 20, iron[0])

    # Front vertical face of square black iron bin (x=4..27, y=20..29)
    fill_rect(img, 4, 20, 27, 29, iron[0])
    # Stout corner feet at bottom left (x=4..8) & bottom right (x=23..27) extending to y=30
    fill_rect(img, 4, 29, 8, 30, iron[0])
    hline(img, 5, 7, 29, iron[3])
    fill_rect(img, 23, 29, 27, 30, iron[0])
    hline(img, 24, 26, 29, iron[1])

    # Left vertical iron corner post (x=5..6) & right vertical corner post (x=25..26)
    vline(img, 5, 20, 28, iron[4])
    vline(img, 6, 20, 28, iron[3])
    vline(img, 25, 20, 28, iron[2])
    vline(img, 26, 20, 28, iron[1])

    # Main black iron front panel (x=7..24, y=21..28)
    fill_rect(img, 7, 21, 24, 28, iron[2])
    fill_rect(img, 8, 22, 23, 27, iron[1])
    hline(img, 7, 24, 28, iron[3])
    hline(img, 17, 24, 28, iron[2])
    # Forged rivets along lower front & corner posts
    for ry in (22, 27):
        put_px(img, 5, ry, iron[6])
        put_px(img, 26, ry, iron[3])
    for rx in (9, 13, 18, 22):
        put_px(img, rx, 27, iron[4] if rx < 16 else iron[3])

    # Heavy side iron carry handles (x=3 and x=28, y=22..25)
    vline(img, 3, 22, 25, iron[0])
    vline(img, 3, 23, 24, iron[4])
    put_px(img, 2, 23, iron[0])
    put_px(img, 2, 24, iron[0])
    vline(img, 28, 22, 25, iron[0])
    vline(img, 28, 23, 24, iron[2])
    put_px(img, 29, 23, iron[0])
    put_px(img, 29, 24, iron[0])

    # 4. Pale dough rising high inside bin and bulging over the front iron rim (x=6..25, y=10..25)
    # Per-column top & bottom profile of the billowing dough mass
    dough_top = {
        6: 14, 7: 12, 8: 11, 9: 11, 10: 10, 11: 10, 12: 10, 13: 10, 14: 11, 15: 11,
        16: 11, 17: 10, 18: 10, 19: 10, 20: 11, 21: 11, 22: 12, 23: 12, 24: 13, 25: 15,
    }
    dough_bot = {
        6: 19, 7: 22, 8: 23, 9: 23, 10: 23, 11: 24, 12: 25, 13: 25, 14: 25, 15: 25,
        16: 25, 17: 24, 18: 23, 19: 24, 20: 24, 21: 24, 22: 23, 23: 22, 24: 20, 25: 19,
    }

    # Cast shadow from overhanging dough bulge onto the black iron front panel
    for x, yb in dough_bot.items():
        if 7 <= x <= 24 and yb >= 20:
            if yb + 1 <= 27:
                put_px(img, x, yb + 1, iron[0])
            if yb + 2 <= 27 and 8 <= x <= 23:
                put_px(img, x + 1, yb + 2, iron[0])

    # Dark shadow tucked behind rising dough on the copper shield underside
    for x in range(8, 24):
        yt = dough_top[x]
        if yt - 1 >= 9:
            r, g, b, a = img.getpixel((x, yt - 1))
            if a == 255:
                put_px(img, x, yt - 1, cop[0] if x > 16 else cop[1])

    # Fill dough body with 6-shade volume from cream ramp
    for x in range(6, 26):
        yt = dough_top[x]
        yb = dough_bot[x]
        for y in range(yt, yb + 1):
            is_edge = (
                x in (6, 25)
                or y == yt
                or y == yb
                or (x > 6 and (y < dough_top[x - 1] or y > dough_bot[x - 1]))
                or (x < 25 and (y < dough_top[x + 1] or y > dough_bot[x + 1]))
            )
            if is_edge:
                col = dough[0]
            else:
                # Distance from top and bottom to shade puffy top and drooping front overhang
                if y <= yt + 3 and x <= 20:
                    col = dough[6] if (x <= 15 or y <= yt + 2) else dough[5]
                elif y <= 17:
                    col = dough[5] if x <= 19 else dough[4]
                elif y <= 20:
                    # Swelling outward over the front rim (catchlight on upper bulge roll)
                    col = dough[6] if (9 <= x <= 16 and y == 19) else (dough[5] if x <= 18 else dough[4])
                elif y >= yb - 1:
                    col = dough[2] if x >= 14 else dough[3]
                elif y == yb - 2:
                    col = dough[3] if x >= 17 else dough[4]
                else:
                    col = dough[4]
            put_px(img, x, y, col)

    # Soft dough fold creases between the three bulging lobes
    for y in range(12, 16):
        put_px(img, 15, y, dough[4] if y < 14 else dough[3])
    for y in range(19, 23):
        put_px(img, 10, y, dough[3] if y < 21 else dough[2])
    for y in range(18, 23):
        put_px(img, 18, y, dough[3] if y < 21 else dough[2])
    # Extra bright specular dough puffs on top-left crowns
    hline(img, 9, 13, 12, dough[6])
    hline(img, 11, 15, 19, dough[6])
    hline(img, 18, 20, 12, dough[6])

    return img


def draw_leaning_book(
    img: Image.Image,
    x_bot: int,
    w: int,
    y_top: int,
    y_bot: int,
    dx_top: int,
    ramp: list[tuple[int, int, int, int]],
    gold: list[tuple[int, int, int, int]],
    pages: list[tuple[int, int, int, int]],
) -> None:
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        u = (y_bot - y) / span
        x0 = int(round(x_bot + dx_top * u))
        x1 = x0 + w - 1
        for x in range(x0, x1 + 1):
            if y == y_top:
                col = ramp[0]
            elif y == y_bot:
                col = ramp[0]
            elif x in (x0, x1):
                col = ramp[0]
            elif y == y_top + 1:
                # 3/4 top page-block glimpse framed by book boards
                col = pages[5] if x == x0 + 1 else pages[4]
            elif y in (y_top + 3, y_bot - 2):
                # Embossed gold dwarven spine rib
                col = gold[4] if x == x0 + 1 else gold[3]
            else:
                if x == x0 + 1:
                    col = ramp[4] if y <= (y_top + y_bot) // 2 else ramp[3]
                elif x == x1 - 1 and w >= 5:
                    col = ramp[1] if dx_top <= 0 else ramp[2]
                else:
                    col = ramp[3] if y <= y_top + 4 else ramp[2]
            put_px(img, x, y, col)


def draw_slate_slab_bookcase() -> Image.Image:
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    rng = random.Random(4207)

    gran = PAL["stone"]
    slate = PAL["kawara"]
    red1 = PAL["red"]
    red2 = PAL["maple"]
    red3 = PAL["brick"]
    gold = PAL["yellow"]
    pages = PAL["cream"]
    shd = PAL["ink"]

    # 1. Opaque contact shadow beneath bookcase & granite cheeks
    hline(img, 3, 45, 43, shd[0])
    hline(img, 5, 44, 44, shd[0])
    hline(img, 12, 36, 43, shd[1])
    vline(img, 46, 41, 43, shd[0])

    # 2. Back-side thick red book crowns peeking behind the blunt slate ridge (proving double-sided!)
    back_books = [
        (12, 4, 8, 11, 1, red2),
        (16, 4, 8, 11, 1, red1),
        (20, 4, 9, 11, 1, red3),
        (24, 4, 9, 11, -1, red1),
        (28, 4, 8, 11, -1, red2),
        (32, 4, 8, 11, -1, red3),
    ]
    for bx, bw, byt, byb, bdx, bramp in back_books:
        for y in range(byt, byb + 1):
            x0 = bx + (bdx if y <= byt + 1 else 0)
            x1 = x0 + bw - 1
            for x in range(x0, x1 + 1):
                if y == byt or x in (x0, x1):
                    col = bramp[0]
                elif y == byt + 1:
                    col = pages[4] if x == x0 + 1 else pages[3]
                else:
                    col = bramp[3] if x == x0 + 1 else bramp[2]
                put_px(img, x, y, col)

    # 3. Dark recessed slate interior cavity & shelves (x=10..37, y=18..42)
    fill_rect(img, 10, 18, 37, 41, slate[0])
    # Slight ambient slate backboard tone inside bays
    fill_rect(img, 11, 20, 36, 28, slate[1])
    fill_rect(img, 12, 33, 35, 39, slate[1])
    # Shadow band right under blunt ridge & middle shelf
    hline(img, 10, 37, 19, slate[0])
    hline(img, 11, 36, 32, slate[0])

    # 4. Thick red books leaning inward on Upper Shelf (y=19..28) and Lower Shelf (y=32..39)
    # Upper shelf bay (x=12..35): two 5px-thick tomes on left leaning right (/), two on right leaning left (\)
    draw_leaning_book(img, 12, 5, 20, 28, 2, red2, gold, pages)
    draw_leaning_book(img, 17, 5, 19, 28, 2, red1, gold, pages)
    draw_leaning_book(img, 31, 5, 20, 28, -2, red2, gold, pages)
    draw_leaning_book(img, 26, 5, 19, 28, -2, red3, gold, pages)

    # Lower shelf bay (x=13..34): thick red books leaning inward toward center
    draw_leaning_book(img, 13, 4, 33, 39, 2, red1, gold, pages)
    draw_leaning_book(img, 17, 5, 32, 39, 2, red2, gold, pages)
    draw_leaning_book(img, 31, 4, 33, 39, -2, red3, gold, pages)
    draw_leaning_book(img, 26, 5, 32, 39, -2, red1, gold, pages)

    # 5. Middle Slate Shelf Slab (y=29..31) & Heavy Bottom Slate Base Plinth (y=40..42)
    # Middle slate shelf
    hline(img, 11, 24, 29, slate[5])
    hline(img, 25, 36, 29, slate[4])
    # Bright shelf lip in central arch gap where no book sits directly atop it
    hline(img, 22, 25, 29, slate[6])
    hline(img, 11, 23, 30, slate[3])
    hline(img, 24, 36, 30, slate[2])
    hline(img, 11, 36, 31, slate[0])

    # Bottom slate base slab
    hline(img, 12, 24, 40, slate[5])
    hline(img, 25, 35, 40, slate[4])
    hline(img, 22, 25, 40, slate[6])
    hline(img, 12, 23, 41, slate[3])
    hline(img, 24, 35, 41, slate[2])
    hline(img, 12, 35, 42, slate[0])

    # 6. Blunt Slate Ridge spanning between the two granite cheek peaks (x=10..37, y=10..18)
    # Top flat plane (y=10..15)
    hline(img, 10, 37, 10, slate[0])
    for y in range(11, 15):
        for x in range(10, 38):
            if y == 11:
                col = slate[6] if x <= 20 else slate[5]
            elif x <= 19:
                col = slate[5]
            elif x <= 30:
                col = slate[4]
            else:
                col = slate[3]
            put_px(img, x, y, col)

    # Natural horizontal slate cleavage streaks on top plane
    hline(img, 13, 18, 12, slate[6])
    hline(img, 22, 28, 13, slate[3])
    hline(img, 29, 34, 12, slate[4])
    put_px(img, 15, 11, slate[7])
    put_px(img, 16, 11, slate[7])

    # Blunt front bevel highlight (y=15) & thick vertical blunt slate front face (y=16..18)
    hline(img, 10, 25, 15, slate[6])
    hline(img, 26, 37, 15, slate[5])
    for y in (16, 17):
        for x in range(10, 38):
            if x <= 22:
                col = slate[3] if y == 16 else slate[2]
            else:
                col = slate[2] if y == 16 else slate[1]
            put_px(img, x, y, col)
    # Chiseled slate edge nicks
    for nx in (14, 21, 29, 33):
        put_px(img, nx, 16, slate[4] if nx < 24 else slate[3])
        put_px(img, nx + 1, 16, slate[1])
    hline(img, 10, 37, 18, slate[0])

    # 7. Two Triangular Granite Cheeks (Left: x=2..12, Right: x=35..45)
    # Left Cheek: 3/4 upper-back depth plane (y=9..39) + front upright triangular face (y=13..42)
    def left_bounds(yf: float) -> tuple[int, int]:
        t = max(0.0, min(1.0, (yf - 13.0) / 27.0))
        return int(round(7.0 - 5.0 * t)), int(round(10.0 + 2.0 * t))

    def right_bounds(yf: float) -> tuple[int, int]:
        t = max(0.0, min(1.0, (yf - 13.0) / 27.0))
        return int(round(37.0 - 2.0 * t)), int(round(40.0 + 5.0 * t))

    # Draw 3/4 top & sloped side thickness planes of Left Granite Cheek (shifted dy = -4)
    for y in range(9, 40):
        xl_back, xr_back = left_bounds(y + 4)
        for x in range(xl_back, xr_back + 1):
            if y == 9 or x in (xl_back, xr_back):
                col = gran[0]
            elif y <= 12:
                # Flat blunt peak top facet
                col = gran[6] if x <= 8 else gran[5]
            else:
                # Sloped outer-left granite bevel catching direct top-left light
                col = gran[6] if x == xl_back + 1 else gran[5]
            put_px(img, x, y, col)

    # Draw Front Triangular Face of Left Granite Cheek (y=13..40) + Plinth Foot (y=40..42)
    for y in range(13, 40):
        xl, xr = left_bounds(y)
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                col = gran[0]
            elif y == 13:
                col = gran[6]
            elif x == xl + 1:
                col = gran[5]
            elif x >= xr - 1:
                col = gran[3]
            else:
                col = gran[4] if y < 28 else gran[3]
            put_px(img, x, y, col)

    # Granitic speckles & carved dwarf triangular groove on Left Cheek
    for _ in range(18):
        sy = rng.randint(16, 38)
        xl, xr = left_bounds(sy)
        if xr - xl >= 4:
            sx = rng.randint(xl + 1, xr - 1)
            put_px(img, sx, sy, gran[5] if rng.random() < 0.5 else gran[2])
    vline(img, 8, 19, 36, gran[2])
    vline(img, 9, 19, 36, gran[5])
    hline(img, 5, 9, 36, gran[2])

    # Left Cheek stepped base plinth (x=2..12, y=40..42)
    fill_rect(img, 2, 40, 12, 42, gran[0])
    hline(img, 3, 11, 40, gran[5])
    hline(img, 3, 8, 41, gran[4])
    hline(img, 9, 11, 41, gran[3])

    # Draw 3/4 top & sloped side thickness planes of Right Granite Cheek (shifted dy = -4)
    for y in range(9, 40):
        xl_back, xr_back = right_bounds(y + 4)
        for x in range(xl_back, xr_back + 1):
            if y == 9 or x in (xl_back, xr_back):
                col = gran[0]
            elif y <= 12:
                # Flat blunt peak top facet
                col = gran[5] if x <= 38 else gran[4]
            elif x <= xl_back + 2:
                # Inner-left slope faces top-left light
                col = gran[5]
            else:
                # Outer-right slope faces top-right away from light
                col = gran[2] if x < xr_back - 1 else gran[1]
            put_px(img, x, y, col)

    # Draw Front Triangular Face of Right Granite Cheek (y=13..40) + Plinth Foot (y=40..42)
    for y in range(13, 40):
        xl, xr = right_bounds(y)
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                col = gran[0]
            elif y == 13:
                col = gran[5]
            elif x == xl + 1:
                col = gran[4]
            elif x >= xr - 1:
                col = gran[2]
            else:
                col = gran[3] if y < 28 else gran[2]
            put_px(img, x, y, col)

    # Granitic speckles & carved dwarf triangular groove on Right Cheek
    for _ in range(18):
        sy = rng.randint(16, 38)
        xl, xr = right_bounds(sy)
        if xr - xl >= 4:
            sx = rng.randint(xl + 1, xr - 1)
            put_px(img, sx, sy, gran[4] if rng.random() < 0.45 else gran[1])
    vline(img, 38, 19, 36, gran[1])
    vline(img, 39, 19, 36, gran[4])
    hline(img, 38, 42, 36, gran[1])

    # Right Cheek stepped base plinth (x=35..45, y=40..42)
    fill_rect(img, 35, 40, 45, 42, gran[0])
    hline(img, 36, 44, 40, gran[4])
    hline(img, 36, 40, 41, gran[3])
    hline(img, 41, 44, 41, gran[2])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarf-octagonal-bath-seat", (32, 32), draw_octagonal_bath_seat()),
        ("fa-dwarf-shield-lid-dough-bin", (32, 32), draw_shield_lid_dough_bin()),
        ("fa-dwarf-slate-slab-bookcase", (48, 48), draw_slate_slab_bookcase()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()