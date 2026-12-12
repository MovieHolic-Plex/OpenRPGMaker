import math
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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def apply_outlined_layer(img, core_map, outline_color):
    w, h = img.size
    for x, y in core_map:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in core_map and 0 <= nx < w and 0 <= ny < h:
                img.putpixel((nx, ny), outline_color)
    for (x, y), col in core_map.items():
        if 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in palette")


def draw_ice_block_skate_bench():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    glass = PAL["glass"]
    cream = PAL["cream"]
    white = PAL["white"]
    tile = PAL["tile"]

    # 1. Opaque ground contact shadow under boots and subtly beneath seat span
    draw.rectangle([2, 27, 15, 29], fill=tile[1])
    draw.rectangle([3, 30, 14, 30], fill=tile[1])
    draw.rectangle([3, 28, 14, 29], fill=tile[0])

    draw.rectangle([32, 27, 45, 29], fill=tile[1])
    draw.rectangle([33, 30, 44, 30], fill=tile[1])
    draw.rectangle([33, 28, 44, 29], fill=tile[0])

    draw.rectangle([16, 26, 31, 27], fill=tile[1])
    draw.rectangle([16, 27, 18, 27], fill=tile[0])
    draw.rectangle([29, 27, 31, 27], fill=tile[0])

    # 2. Flat birch plank seat between the two ice boots (3/4 top plane + front edge)
    seat_core = {}
    for y in range(11, 21):
        for x in range(14, 34):
            if y <= 13:
                # Upper plank (3/4 top plane)
                if y == 11 and 15 <= x <= 26:
                    c = cream[6]
                elif x >= 31:
                    c = cream[3]
                elif x == 14:
                    c = cream[4]
                else:
                    c = cream[5]
            elif y == 14:
                # Plank seam between two birch boards
                c = cream[1] if x in (16, 23, 31) else cream[2]
            elif y <= 17:
                # Lower plank (3/4 top plane)
                if y == 15 and 15 <= x <= 25:
                    c = cream[6]
                elif y == 17:
                    c = cream[4] if x <= 30 else cream[3]
                elif x >= 31:
                    c = cream[3]
                else:
                    c = cream[5]
            elif y == 18:
                # Front bevel highlight separating top plane from front face
                c = cream[6] if x <= 23 else (cream[5] if x <= 30 else cream[4])
            elif y == 19:
                # Front vertical face upper row
                c = cream[3] if x <= 29 else cream[2]
            else:
                # Front vertical face lower shaded row
                c = cream[2] if x <= 27 else cream[1]
            seat_core[(x, y)] = c

    # Birch wood bark/knot lenticels on top and front
    for bx, by, bc in [
        (17, 12, cream[2]), (18, 12, cream[1]), (19, 12, cream[3]),
        (26, 12, cream[3]), (27, 12, cream[2]),
        (20, 16, cream[1]), (21, 16, cream[2]), (22, 16, cream[3]),
        (28, 15, cream[2]), (29, 15, cream[3]),
        (18, 19, cream[2]), (19, 19, cream[2]), (25, 19, cream[1]),
    ]:
        seat_core[(bx, by)] = bc

    apply_outlined_layer(img, seat_core, cream[0])

    # Small carved blue-ice corbel brackets directly under seat ends
    corbel_core = {
        (15, 22): glass[3], (16, 22): glass[2], (15, 23): glass[2],
        (31, 22): glass[2], (32, 22): glass[1], (32, 23): glass[1],
    }
    apply_outlined_layer(img, corbel_core, glass[0])

    # 3. Left Blue Ice Boot Support (angled 3/4 forward-left, raised laced front + toe + blade)
    left_boot = {}

    def left_x_bounds(y):
        if 3 <= y <= 5:
            return (7, 13)
        if 6 <= y <= 9:
            return (6, 13)
        if y == 10:
            return (6, 13)
        if 11 <= y <= 13:
            return (5, 13)
        if 14 <= y <= 16:
            return (4, 13)
        if y == 17:
            return (3, 13)
        if y == 18:
            return (3, 13)
        if 19 <= y <= 20:
            return (2, 13)
        if 21 <= y <= 23:
            return (2, 14)
        if y == 24:
            return (3, 14)
        return None

    for y in range(3, 25):
        x0, x1 = left_x_bounds(y)
        for x in range(x0, x1 + 1):
            # 3/4 top cuff opening
            if y == 3:
                c = glass[6] if x <= 10 else glass[5]
            elif y == 4:
                if 8 <= x <= 12:
                    c = glass[2] if x >= 10 else glass[3]
                else:
                    c = glass[6] if x == 7 else glass[5]
            elif y == 5:
                c = glass[6] if x <= 10 else glass[5]
            # Ankle shaft & carved ice facets
            elif 6 <= y <= 16:
                if x == x0:
                    c = glass[5] if y <= 13 else glass[6]
                elif x == 12:
                    c = glass[5] if y <= 12 else glass[4]
                elif x == 13:
                    c = glass[3] if y <= 14 else glass[2]
                else:
                    c = glass[4]
            # Rounded 3/4 toe box top plane & curved front/side
            elif 17 <= y <= 20:
                if x <= 8:
                    if y in (18, 19) and 3 <= x <= 6:
                        c = glass[6]
                    else:
                        c = glass[5]
                elif x <= 11:
                    c = glass[4]
                else:
                    c = glass[3]
            else:
                # Lower toe front and blocky ice heel
                if y == 21:
                    c = glass[4] if x <= 9 else (glass[3] if x <= 12 else glass[2])
                elif y == 22:
                    c = glass[3] if x <= 9 else glass[2]
                elif y == 23:
                    c = glass[2] if x <= 10 else glass[1]
                else:
                    c = glass[2] if x <= 8 else glass[1]
            left_boot[(x, y)] = c

    # Sole & heel arch cutout at y=25, skate stanchions at y=26, runner blade at y=27
    for x in range(3, 9):
        left_boot[(x, 25)] = glass[2] if x <= 6 else glass[1]
    for x in range(11, 15):
        left_boot[(x, 25)] = glass[1]
    for x in (4, 5, 12, 13):
        left_boot[(x, 26)] = glass[3] if x <= 5 else glass[2]
    for x in range(2, 15):
        left_boot[(x, 27)] = glass[6] if x <= 9 else (glass[5] if x <= 12 else glass[4])
    # Upturned skate toe-pick curl
    left_boot[(2, 26)] = glass[6]
    left_boot[(1, 25)] = glass[6]

    # Recessed dark ice tongue channel under the front laces
    for y, tx0, tx1 in [
        (6, 7, 10), (7, 7, 10), (8, 7, 10), (9, 7, 10), (10, 6, 10),
        (11, 6, 9), (12, 6, 9), (13, 6, 9), (14, 5, 9),
        (15, 5, 8), (16, 5, 8), (17, 5, 8),
    ]:
        for x in range(tx0, tx1 + 1):
            left_boot[(x, y)] = glass[1] if x <= (tx0 + tx1) // 2 else glass[2]

    apply_outlined_layer(img, left_boot, glass[0])

    # Thick white crossed X-laces on Left Boot's raised front
    for lx0, ly0 in [(6, 7), (5, 11), (4, 15)]:
        # Dark eyelets at corners
        put_px(img, lx0, ly0, white[0])
        put_px(img, lx0 + 5, ly0, white[0])
        put_px(img, lx0, ly0 + 2, white[0])
        put_px(img, lx0 + 5, ly0 + 2, white[0])
        # Under-diagonal (bottom-left to top-right)
        put_px(img, lx0 + 1, ly0 + 2, white[5])
        put_px(img, lx0 + 2, ly0 + 2, white[3])
        put_px(img, lx0 + 3, ly0, white[5])
        put_px(img, lx0 + 4, ly0, white[3])
        # Over-diagonal (top-left to bottom-right, 2px thick bright white)
        put_px(img, lx0 + 1, ly0, white[6])
        put_px(img, lx0 + 2, ly0, white[6])
        put_px(img, lx0 + 1, ly0 + 1, white[5])
        put_px(img, lx0 + 2, ly0 + 1, white[6])
        put_px(img, lx0 + 3, ly0 + 1, white[5])
        put_px(img, lx0 + 4, ly0 + 1, white[3])
        put_px(img, lx0 + 3, ly0 + 2, white[5])
        put_px(img, lx0 + 4, ly0 + 2, white[3])

    # 4. Right Blue Ice Boot Support (symmetrical shape, true top-left light shading)
    right_boot = {}
    for (lx, ly), _ in left_boot.items():
        rx = 47 - lx
        # Re-shade strictly for top-left light
        if ly == 3:
            c = glass[6] if rx <= 37 else glass[5]
        elif ly == 4:
            if 35 <= rx <= 39:
                c = glass[3] if rx >= 37 else glass[2]
            else:
                c = glass[6] if rx == 34 else glass[4]
        elif ly == 5:
            c = glass[6] if rx <= 37 else glass[5]
        elif 6 <= ly <= 16:
            if rx == 34:
                c = glass[5] if ly <= 13 else glass[4]
            elif rx == 35:
                c = glass[5] if ly <= 11 else glass[4]
            elif rx >= 47 - left_x_bounds(ly)[0] - 1:
                c = glass[3] if ly <= 12 else glass[2]
            else:
                c = glass[4]
        elif 17 <= ly <= 20:
            if rx >= 39:
                if ly == 18 and 39 <= rx <= 42:
                    c = glass[6]
                elif rx >= 44:
                    c = glass[3]
                else:
                    c = glass[5] if ly <= 19 else glass[4]
            elif rx <= 35:
                c = glass[4]
            else:
                c = glass[3]
        elif 21 <= ly <= 24:
            if ly == 21:
                c = glass[3] if rx <= 41 else glass[2]
            elif ly == 22:
                c = glass[3] if rx <= 36 else (glass[2] if rx <= 43 else glass[1])
            else:
                c = glass[2] if rx <= 37 else glass[1]
        elif ly == 25:
            if rx == 46:
                c = glass[5]
            else:
                c = glass[2] if rx <= 36 else glass[1]
        elif ly == 26:
            c = glass[5] if rx == 45 else glass[2]
        else:
            c = glass[6] if rx <= 37 else (glass[5] if rx <= 42 else glass[4])
        right_boot[(rx, ly)] = c

    # Recessed dark ice tongue channel on Right Boot
    for y, tx0, tx1 in [
        (6, 37, 40), (7, 37, 40), (8, 37, 40), (9, 37, 40), (10, 37, 41),
        (11, 38, 41), (12, 38, 41), (13, 38, 41), (14, 38, 42),
        (15, 39, 42), (16, 39, 42), (17, 39, 42),
    ]:
        for x in range(tx0, tx1 + 1):
            right_boot[(x, y)] = glass[1] if x >= (tx0 + tx1) // 2 else glass[2]

    apply_outlined_layer(img, right_boot, glass[0])

    # Thick white crossed X-laces on Right Boot's raised front (lit from top-left)
    for rx0, ry0 in [(36, 7), (37, 11), (38, 15)]:
        put_px(img, rx0, ry0, white[0])
        put_px(img, rx0 + 5, ry0, white[0])
        put_px(img, rx0, ry0 + 2, white[0])
        put_px(img, rx0 + 5, ry0 + 2, white[0])
        # Under-diagonal (top-left to bottom-right)
        put_px(img, rx0 + 1, ry0, white[6])
        put_px(img, rx0 + 2, ry0, white[5])
        put_px(img, rx0 + 3, ry0 + 2, white[3])
        put_px(img, rx0 + 4, ry0 + 2, white[2])
        # Over-diagonal (bottom-left to top-right, 2px thick)
        put_px(img, rx0 + 3, ry0, white[6])
        put_px(img, rx0 + 4, ry0, white[5])
        put_px(img, rx0 + 1, ry0 + 1, white[6])
        put_px(img, rx0 + 2, ry0 + 1, white[5])
        put_px(img, rx0 + 3, ry0 + 1, white[5])
        put_px(img, rx0 + 4, ry0 + 1, white[3])
        put_px(img, rx0 + 1, ry0 + 2, white[5])
        put_px(img, rx0 + 2, ry0 + 2, white[3])

    return img


def draw_solstice_straw_goat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = random.Random(202612)

    yellow = PAL["yellow"]
    red = PAL["red"]
    pavement = PAL["pavement"]

    # 1. Soft opaque ground contact shadow under plinth
    draw.rectangle([2, 29, 29, 29], fill=pavement[1])
    draw.rectangle([4, 29, 27, 29], fill=pavement[0])
    draw.rectangle([3, 30, 28, 30], fill=pavement[1])
    draw.rectangle([6, 30, 25, 30], fill=pavement[0])

    # 2. Red wooden plinth in 3/4 top-down perspective
    plinth_core = {}
    for y in range(22, 29):
        for x in range(3, 29):
            if y == 22 and x in (3, 28):
                continue
            if y == 22:
                c = red[4] if x <= 17 else red[3]
            elif y == 23:
                c = red[4] if x <= 13 else (red[2] if 17 <= x <= 21 else red[3])
            elif y == 24:
                c = red[2] if (6 <= x <= 10 or 23 <= x <= 26) else red[3]
            elif y == 25:
                # Front bevel separating top plane from front wooden face
                c = red[5] if x <= 15 else red[4]
            elif y == 26:
                c = red[3] if x <= 18 else red[2]
            elif y == 27:
                if 6 <= x <= 9:
                    c = red[3]
                elif x <= 15:
                    c = red[2]
                else:
                    c = red[1]
            else:
                c = red[1]
            plinth_core[(x, y)] = c

    # Hoof contact shadows on plinth top plane
    for hx0, hx1, hy in [(5, 8, 23), (17, 20, 23), (10, 13, 24), (22, 25, 24)]:
        for hx in range(hx0, hx1 + 1):
            plinth_core[(hx, hy)] = red[1]

    apply_outlined_layer(img, plinth_core, red[0])

    # 3. Far legs (front-far and hind-far) with broad red leg bands
    far_legs = {}
    for y in range(17, 23):
        far_legs[(6, y)] = yellow[3]
        far_legs[(7, y)] = yellow[2]
        far_legs[(18, y)] = yellow[2]
        far_legs[(19, y)] = yellow[1]
    apply_outlined_layer(img, far_legs, yellow[0])

    # Broad red bands around far legs (y=19..20)
    for y in (19, 20):
        put_px(img, 5, y, red[0])
        put_px(img, 6, y, red[4] if y == 19 else red[3])
        put_px(img, 7, y, red[3] if y == 19 else red[2])
        put_px(img, 8, y, red[0])

        put_px(img, 17, y, red[0])
        put_px(img, 18, y, red[3] if y == 19 else red[2])
        put_px(img, 19, y, red[2] if y == 19 else red[1])
        put_px(img, 20, y, red[0])

    # 4. Near legs (front-near and hind-near)
    near_legs = {}
    for y in range(18, 24):
        near_legs[(11, y)] = yellow[4]
        near_legs[(12, y)] = yellow[3]
        near_legs[(23, y)] = yellow[3]
        near_legs[(24, y)] = yellow[2]
    apply_outlined_layer(img, near_legs, yellow[0])

    # 5. Squared chest, torso (with 3/4 top back plane), tail, neck, head, beard
    body = {}
    # Squared chest + torso
    for y in range(11, 18):
        for x in range(6, 25):
            if y == 11 and x == 24:
                continue
            if x <= 10:
                # Squared front chest plane facing front-left
                if x == 10:
                    c = yellow[5] if y <= 13 else yellow[4]
                elif y <= 12:
                    c = yellow[5] if x <= 8 else yellow[4]
                elif y <= 16:
                    c = yellow[4] if x <= 8 else yellow[3]
                else:
                    c = yellow[3]
            else:
                # 3/4 top plane of back (y=11..12) + side torso (y=13..17)
                if y <= 12:
                    c = yellow[5] if (x + y) % 3 != 0 else yellow[4]
                elif y <= 14:
                    c = yellow[4] if rng.random() < 0.35 else yellow[3]
                elif y <= 16:
                    c = yellow[3] if x <= 18 else yellow[2]
                else:
                    c = yellow[2] if x <= 16 else yellow[1]
            body[(x, y)] = c

    # Upright bundled straw tail
    for tx, ty, tc in [
        (25, 11, yellow[4]), (25, 12, yellow[3]), (25, 13, yellow[2]),
        (26, 9, yellow[5]), (26, 10, yellow[4]), (26, 11, yellow[3]), (26, 12, yellow[2]),
        (27, 9, yellow[4]), (27, 10, yellow[3]),
    ]:
        body[(tx, ty)] = tc

    # Neck rising from squared chest
    for y in range(8, 11):
        for x in range(7, 12):
            body[(x, y)] = yellow[5] if x == 7 else (yellow[4] if x <= 9 else yellow[3])

    # Head, squared straw snout, ear, and pointed straw goatee
    for x in range(5, 11):
        body[(x, 6)] = yellow[5] if x <= 8 else yellow[4]
    for x in range(3, 12):
        body[(x, 7)] = yellow[5] if x <= 5 else (yellow[4] if x <= 9 else yellow[3])
    for x in range(3, 10):
        body[(x, 8)] = yellow[4] if x <= 6 else yellow[3]
    for x in range(4, 10):
        body[(x, 9)] = yellow[3] if x <= 6 else yellow[2]
    # Pointed beard
    body[(5, 10)] = yellow[4]
    body[(6, 10)] = yellow[2]
    body[(5, 11)] = yellow[3]
    # Eye notch
    body[(7, 7)] = yellow[0]

    apply_outlined_layer(img, body, yellow[0])

    # Seamless straw join at top of near legs
    put_px(img, 11, 18, yellow[3])
    put_px(img, 12, 18, yellow[2])
    put_px(img, 23, 18, yellow[2])
    put_px(img, 24, 18, yellow[1])

    # Broad red bands around near legs (y=20..21)
    for y in (20, 21):
        put_px(img, 10, y, red[0])
        put_px(img, 11, y, red[5] if y == 20 else red[4])
        put_px(img, 12, y, red[3] if y == 20 else red[2])
        put_px(img, 13, y, red[0])

        put_px(img, 22, y, red[0])
        put_px(img, 23, y, red[4] if y == 20 else red[3])
        put_px(img, 24, y, red[2] if y == 20 else red[1])
        put_px(img, 25, y, red[0])

    # Broad red bands binding the squared chest (3px horizontal chest strap + 3px shoulder girth)
    for y in (13, 14, 15):
        put_px(img, 5, y, red[0])
        for x in range(6, 11):
            if y == 13:
                rc = red[5] if x <= 9 else red[4]
            elif y == 14:
                rc = red[4] if x <= 8 else red[3]
            else:
                rc = red[2]
            put_px(img, x, y, rc)

    for x in (11, 12, 13):
        put_px(img, x, 10, red[0])
        for y in range(11, 18):
            if y <= 12:
                rc = red[5] if x <= 12 else red[4]
            elif y <= 14:
                rc = red[4] if x == 11 else (red[3] if x == 12 else red[2])
            elif y <= 16:
                rc = red[3] if x == 11 else (red[2] if x == 12 else red[1])
            else:
                rc = red[2] if x == 11 else red[1]
            put_px(img, x, y, rc)
        if x == 13:
            put_px(img, x, 18, red[0])

    # 6. Two swept-back golden straw horns (clearly separated in 3/4 view)
    far_horn = {}
    for hx, hy in [
        (6, 5), (7, 5), (7, 4), (8, 4), (8, 3), (9, 3),
        (9, 2), (10, 2), (11, 2), (12, 2), (13, 2), (14, 2),
        (11, 3), (12, 3), (13, 3), (14, 3), (15, 3),
        (15, 4), (16, 4),
    ]:
        if hy == 2 or hx <= 9:
            c = yellow[5] if (hx + hy) % 2 == 0 else yellow[4]
        else:
            c = yellow[3] if hx % 2 == 0 else yellow[2]
        far_horn[(hx, hy)] = c
    apply_outlined_layer(img, far_horn, yellow[0])

    near_horn = {}
    for hx, hy in [
        (9, 6), (10, 6),
        (11, 6), (12, 6), (13, 6), (14, 6), (15, 6), (16, 6), (17, 6), (18, 6),
        (13, 7), (14, 7), (15, 7), (16, 7), (17, 7), (18, 7), (19, 7),
        (19, 8), (20, 8), (21, 8),
    ]:
        if hy == 6:
            c = yellow[5] if hx % 2 == 1 else yellow[4]
        elif hy == 7:
            c = yellow[4] if hx <= 15 else (yellow[3] if hx % 2 == 0 else yellow[2])
        else:
            c = yellow[3] if hx == 19 else yellow[2]
        near_horn[(hx, hy)] = c
    apply_outlined_layer(img, near_horn, yellow[0])

    # Clean forehead integration where horns grow out of the head
    put_px(img, 6, 6, yellow[5])
    put_px(img, 7, 6, yellow[5])
    put_px(img, 9, 7, yellow[4])
    put_px(img, 10, 7, yellow[3])

    return img


def draw_frosted_birdbath_brush():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    coolwhite = PAL["coolwhite"]
    white = PAL["white"]
    cream = PAL["cream"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    wood = PAL["wood"]
    tile = PAL["tile"]

    # 1. Organic 3/4 snow patch on the ground beneath the diagonal broom
    snow_set = set()
    ellipses = [
        (9.0, 10.5, 7.2, 5.2),
        (15.5, 18.0, 11.2, 7.5),
        (20.5, 22.0, 9.2, 6.8),
    ]
    for y in range(5, 30):
        for x in range(2, 30):
            for cx, cy, rx, ry in ellipses:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    snow_set.add((x, y))
                    break

    snow_core = {}
    for x, y in snow_set:
        # 3/4 top-down snowdrift depth along lower rim
        if (x, y + 1) not in snow_set:
            c = coolwhite[1] if x >= 14 else coolwhite[2]
        elif (x, y + 2) not in snow_set:
            c = coolwhite[2] if x >= 16 else coolwhite[3]
        elif (x - 8) ** 2 + (y - 9) ** 2 <= 16 or (x - 10) ** 2 + (y - 20) ** 2 <= 14:
            c = coolwhite[5]
        elif x + y >= 43:
            c = coolwhite[3]
        else:
            c = coolwhite[4]
        snow_core[(x, y)] = c

    apply_outlined_layer(img, snow_core, coolwhite[0])

    # 2. Precompute broad fan-shaped twig brush mask so we can cast an accurate contact shadow
    cx_f, cy_f = 13.3, 13.3
    ray_offsets = [-0.4, 0.5, -0.2, 0.7, -0.5, 0.6, 0.1, 0.8, -0.3, 0.6, -0.4, 0.5, -0.1, 0.4, -0.3]

    twig_set = set()
    twig_ray = {}
    for y in range(12, 28):
        for x in range(12, 29):
            dx, dy = x - cx_f, y - cy_f
            r = math.hypot(dx, dy)
            if r < 1.8:
                continue
            theta = math.atan2(dy, dx)
            if 0.08 <= theta <= 1.49:
                norm_t = (theta - 0.08) / 1.41
                r_idx = min(len(ray_offsets) - 1, int(norm_t * len(ray_offsets)))
                r_max = 14.3 + 1.0 * math.sin(norm_t * math.pi) + ray_offsets[r_idx]
                if r <= r_max:
                    twig_set.add((x, y))
                    twig_ray[(x, y)] = (r, theta, r_idx)

    # Add 2px 3/4 vertical front bristle thickness beneath the fan's lower arc
    front_edge_set = set()
    for x, y in list(twig_set):
        for drop in (1, 2):
            ny = y + drop
            if ny <= 27 and (x, ny) not in twig_set:
                front_edge_set.add((x, ny))
    all_twig_set = twig_set | front_edge_set

    # Compute handle + binding footprint for contact shadow on the snow
    sqrt2 = math.sqrt(2.0)
    handle_pts = set()
    for y in range(3, 17):
        for x in range(3, 17):
            u = ((x - 4.5) + (y - 4.0)) / sqrt2
            p = ((x - y) - 0.5) / sqrt2
            if -0.2 <= u <= 13.2 and abs(p) <= 1.75:
                handle_pts.add((x, y))

    # Paint opaque contact shadow onto snow interior pixels beneath handle and twig fan
    for x, y in handle_pts:
        for sy in (y + 2, y + 3):
            if (x, sy) in snow_set:
                put_px(img, x, sy, tile[2] if sy == y + 2 else coolwhite[1])

    for x, y in all_twig_set:
        for dx, dy, scol in [(0, 2, tile[1]), (1, 2, tile[1]), (0, 3, coolwhite[0]), (1, 3, coolwhite[1])]:
            sx, sy = x + dx, y + dy
            if (sx, sy) in snow_set:
                put_px(img, sx, sy, scol)

    # 3. Broad fan-shaped twig brush (3/4 top plane of radiating twigs + thick shaded bristle front)
    twig_core = {}
    for x, y in all_twig_set:
        if (x, y) in front_edge_set or (x, y + 1) not in all_twig_set:
            c = wood[1] if (x, y + 1) not in all_twig_set else wood[2]
        else:
            r, theta, r_idx = twig_ray[(x, y)]
            # Distinct radiating twig ridges & grooves shaded from top-left
            sub_t = ((theta - 0.08) / 1.41) * len(ray_offsets) - r_idx
            if sub_t < 0.24:
                c = wood[2] if theta > 0.7 else wood[3]
            else:
                if theta < 0.55:
                    c = wood[6] if int(r) % 3 == 0 else wood[5]
                elif theta < 1.05:
                    c = wood[5] if int(r) % 2 == 0 else wood[4]
                else:
                    c = wood[4] if int(r) % 3 == 0 else wood[3]
        twig_core[(x, y)] = c

    apply_outlined_layer(img, twig_core, wood[0])

    # 4. White cap covering the upper shoulder of the fan-shaped brush
    cap_set = set()
    cap_polar = {}
    for y in range(12, 23):
        for x in range(12, 24):
            dx, dy = x - cx_f, y - cy_f
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            if 1.0 <= r <= 8.0 and 0.03 <= theta <= 1.54:
                r_cap = 7.4 + 0.45 * math.sin((theta - 0.03) * 10.0)
                if r <= r_cap:
                    cap_set.add((x, y))
                    cap_polar[(x, y)] = (r, theta)

    cap_core = {}
    for x, y in cap_set:
        r, theta = cap_polar[(x, y)]
        if (x, y + 1) not in cap_set or (x + 1, y) not in cap_set:
            # 3/4 lower-right curved cap lip overlapping the twigs
            c = white[2] if (x, y + 1) not in cap_set and theta > 0.8 else white[3]
        elif r <= 4.8 and theta <= 0.95:
            c = white[6]
        elif theta <= 1.05:
            c = white[5]
        else:
            c = white[4]
        cap_core[(x, y)] = c

    apply_outlined_layer(img, cap_core, white[0])

    # 5. Pale birch handle (3/4 cylinder with end-grain cut and dark birch bark marks)
    handle_core = {}
    for x, y in handle_pts:
        u = ((x - 4.5) + (y - 4.0)) / sqrt2
        p = ((x - y) - 0.5) / sqrt2
        if u < 0.9:
            # 3/4 cut birch wood end-grain at top-left tip
            c = cedar[4] if abs(p) < 0.8 else cream[4]
        elif (2.8 <= u <= 3.5 and -0.4 <= p <= 0.9) or (5.3 <= u <= 5.9 and -1.0 <= p <= 0.3):
            # Characteristic dark horizontal/diagonal birch bark lenticels
            c = cream[1]
        else:
            if p >= 0.7:
                c = cream[6] if u <= 8.0 else cream[5]
            elif p >= -0.2:
                c = cream[5]
            elif p >= -1.0:
                c = cream[4]
            else:
                c = cream[2]
        handle_core[(x, y)] = c

    apply_outlined_layer(img, handle_core, cream[0])

    # 6. Broad red cord binding wrapped around the birch handle
    binding_core = {}
    for y in range(7, 17):
        for x in range(7, 17):
            u = ((x - 4.5) + (y - 4.0)) / sqrt2
            p = ((x - y) - 0.5) / sqrt2
            if 7.1 <= u <= 10.6 and abs(p) <= 2.05:
                cord_rib = int((u - 7.1) * 1.4) % 2
                if p >= 0.8:
                    c = red[5] if cord_rib == 0 else red[4]
                elif p >= -0.2:
                    c = red[4] if cord_rib == 0 else red[3]
                elif p >= -1.1:
                    c = red[3] if cord_rib == 0 else red[2]
                else:
                    c = red[1]
                binding_core[(x, y)] = c

    apply_outlined_layer(img, binding_core, red[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ice-block-skate-bench", (48, 32), draw_ice_block_skate_bench),
        ("fa-solstice-straw-goat", (32, 32), draw_solstice_straw_goat),
        ("fa-frosted-birdbath-brush", (32, 32), draw_frosted_birdbath_brush),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()