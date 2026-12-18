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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for cols in PAL.values() for rgb in cols}


def put(img, x, y, rgb):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def hline(img, x1, x2, y, rgb):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, rgb)


def vline(img, x, y1, y2, rgb):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, rgb)


def fill_rect(img, x1, y1, x2, y2, rgb):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=(rgb[0], rgb[1], rgb[2], 255))


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_w
            y = idx // expected_w
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_w
            y = idx // expected_w
            raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_open_book_lamp():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    white = PAL["white"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow around the rectangular base
    for y in range(23, 31):
        for x in range(6, 27):
            if (x in (6, 26)) and (y in (23, 30)):
                continue
            if x == 6 or x == 26 or y == 23 or y == 30:
                put(img, x, y, pavement[0])
            else:
                put(img, x, y, asphalt[0])

    # 2. Broad rectangular base in 3/4 top-down view (x=7..24, y=21..29)
    fill_rect(img, 7, 21, 24, 29, kuro[0])

    # Top plane of base (x=8..23, y=22..26)
    for y in range(22, 27):
        for x in range(8, 24):
            val = (x - 8) + (y - 22) * 2
            if y == 22 and x <= 18:
                col = kuro[5]
            elif x == 8 and y <= 25:
                col = kuro[5]
            elif val <= 8:
                col = kuro[4]
            elif val <= 15:
                col = kuro[3]
            else:
                col = kuro[2]
            put(img, x, y, col)

    # Stem cast shadow onto top plane of base (down-right)
    for y in range(24, 27):
        for x in range(17, 22):
            if (x - 17) + (y - 24) <= 4:
                put(img, x, y, kuro[1])

    # Stepped rectangular mounting plinth on top plane
    hline(img, 12, 16, 23, kuro[5])
    hline(img, 17, 19, 23, kuro[3])
    hline(img, 12, 16, 24, kuro[4])
    hline(img, 17, 19, 24, kuro[2])
    hline(img, 12, 19, 25, kuro[1])

    # Front bevel & vertical face of rectangular base (y=27..28, y=29 is kuro[0])
    for x in range(8, 24):
        if x <= 13:
            put(img, x, 27, kuro[5])
            put(img, x, 28, kuro[3])
        elif x <= 19:
            put(img, x, 27, kuro[4])
            put(img, x, 28, kuro[2])
        else:
            put(img, x, 27, kuro[3])
            put(img, x, 28, kuro[1])

    # 3. Dark central stem (x=14..17, y=15..24)
    # Flared stem base ring
    ring_cols = [kuro[0], kuro[4], kuro[5], kuro[3], kuro[1], kuro[0]]
    for i, x in enumerate(range(13, 19)):
        put(img, x, 24, ring_cols[i])

    for y in range(16, 24):
        put(img, 14, y, kuro[0])
        put(img, 15, y, kuro[5] if y >= 19 else kuro[3])
        put(img, 16, y, kuro[2] if y >= 19 else kuro[1])
        put(img, 17, y, kuro[0])

    # Warm brass fixture collar right beneath the book spine
    put(img, 14, 18, yellow[0])
    put(img, 15, 18, yellow[4])
    put(img, 16, 18, yellow[2])
    put(img, 17, 18, yellow[0])

    # 4. Two glowing ivory shades shaped like the halves of an open book (x=3..28, y=2..17)
    # Gull-wing open-book arch offset indexed by distance dx=0..11 from central spine
    arch_offset = [2, 1, 1, 0, 0, 0, 0, 0, 1, 1, 2, 2]

    for side in (-1, 1):
        for dx in range(0, 12):
            x = (15 - dx) if side == -1 else (16 + dx)
            off = arch_offset[dx]
            y_back = 2 + off
            y_front = 7 + off
            y_bot = 15 + off

            # Back outline of open-book top opening
            put(img, x, y_back, cream[0])

            # 3/4 Top plane: glowing open book-shade interior chamber (y_back+1 .. y_front-1)
            for y in range(y_back + 1, y_front):
                rel_y = y - y_back
                bulb_dist = math.hypot(dx - 4.5, rel_y - 2.6)
                if dx == 0:
                    col = cream[2] if rel_y > 1 else cream[1]
                elif rel_y == 1:
                    col = cream[5] if side == -1 else cream[4]
                elif bulb_dist < 1.5:
                    col = white[6]
                elif bulb_dist < 2.9:
                    col = yellow[5]
                elif bulb_dist < 4.5:
                    col = cream[6]
                else:
                    col = cream[5] if side == -1 else cream[4]
                put(img, x, y, col)

            # Front upper page rim separating top opening from front shade face
            if dx == 0:
                put(img, x, y_front, cream[2] if side == -1 else cream[1])
            elif dx >= 10 and side == 1:
                put(img, x, y_front, cream[4])
            elif side == -1 or dx <= 7:
                put(img, x, y_front, cream[6])
            else:
                put(img, x, y_front, cream[5])

            # Glowing front face of each open-book half (y_front+1 .. y_bot-1)
            for y in range(y_front + 1, y_bot):
                if dx == 0:
                    # Central book spine crease
                    put(img, x, y, cream[1] if side == -1 else cream[2])
                elif dx == 11:
                    # Fanned book-page striations on outer flanks (x=4 and x=27)
                    if side == -1:
                        col = cream[5] if (y % 2 == 0) else cream[3]
                    else:
                        col = cream[3] if (y % 2 == 0) else cream[1]
                    put(img, x, y, col)
                elif dx == 10:
                    # Inner page-step bevel next to fanned edges
                    put(img, x, y, cream[3] if side == -1 else cream[2])
                else:
                    # Radial warm lamp glow through ivory parchment page
                    glow_d = math.hypot(dx - 5.0, y - (y_front + 3.6))
                    bias = 0.0 if side == -1 else 0.45
                    d = glow_d + bias
                    if d < 1.9:
                        col = yellow[5]
                    elif d < 3.2:
                        col = cream[6]
                    elif d < 4.5:
                        col = cream[5]
                    elif d < 5.7:
                        col = cream[4]
                    else:
                        col = cream[3] if side == -1 else cream[2]
                    put(img, x, y, col)

            # Bottom gull-wing outline of open book shade
            put(img, x, y_bot, cream[0])

    # Outer vertical outlines framing the fanned ivory book-page edges (x=3 and x=28)
    vline(img, 3, 5, 16, cream[0])
    vline(img, 28, 5, 16, cream[0])

    # Subtle central spine bridge & brass finial inside the top cavity
    put(img, 15, 4, cream[0])
    put(img, 16, 4, cream[0])
    put(img, 15, 6, yellow[4])
    put(img, 16, 6, yellow[3])
    put(img, 15, 7, yellow[2])
    put(img, 16, 7, yellow[1])

    # Faint decorative ruled text-line hint on outer half of each glowing ivory page
    for x in (7, 8, 9):
        put(img, x, 10, cream[4])
        put(img, x, 12, cream[4])
    for x in (22, 23, 24):
        put(img, x, 10, cream[3])
        put(img, x, 12, cream[3])

    return img


def draw_basket_rocker():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    kinari = PAL["kinari"]
    green = PAL["green"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under the two runners and basket overhang
    for y in range(36, 46):
        for x in range(5, 26):
            in_left_run = (5 <= x <= 10) and (36 <= y <= 45)
            in_right_run = (18 <= x <= 24) and (36 <= y <= 45)
            in_body = (7 <= x <= 23) and (37 <= y <= 43)
            in_pocket_sh = (22 <= x <= 26) and (38 <= y <= 42)
            if not (in_left_run or in_right_run or in_body or in_pocket_sh):
                continue
            if (x in (5, 24) and y in (36, 45)) or (x == 26 and y in (38, 42)):
                continue
            is_edge = (
                y == 36
                or y == 45
                or x == 5
                or x >= 24
                or (11 <= x <= 17 and y == 43)
            )
            put(img, x, y, pavement[0] if is_edge else asphalt[0])

    # 2. Curved wooden runners and under-chair support frame
    # Rear upturned rocker tails peeking behind basket (y=33..37)
    for dx_side, rx0 in ((-1, 4), (1, 22)):
        put(img, rx0, 33, wood[0])
        put(img, rx0 + 1, 33, wood[0])
        put(img, rx0, 34, wood[0])
        put(img, rx0 + 1, 34, wood[5] if dx_side == -1 else wood[4])
        put(img, rx0 + 2, 34, wood[0])
        for y in range(35, 38):
            put(img, rx0, y, wood[0])
            put(img, rx0 + 1, y, wood[4] if dx_side == -1 else wood[3])
            put(img, rx0 + 2, y, wood[2] if dx_side == -1 else wood[1])

    # Horizontal wooden stretcher bar between legs
    hline(img, 8, 20, 38, wood[0])
    hline(img, 8, 14, 39, wood[3])
    hline(img, 15, 20, 39, wood[2])
    hline(img, 8, 20, 40, wood[0])

    # Two curved wooden rocker runners extending forward with upturned scroll toes
    for is_right, bx in ((False, 6), (True, 19)):
        # Vertical leg strut from basket bottom down to runner
        for y in range(35, 40):
            put(img, bx, y, wood[0])
            put(img, bx + 1, y, wood[4] if not is_right else wood[3])
            put(img, bx + 2, y, wood[2] if not is_right else wood[1])
            put(img, bx + 3, y, wood[0])

        # Forward sloping runner top surface (y=39..44), splaying 1px for 3/4 depth
        sx = bx - 1 if not is_right else bx + 1
        for y in range(39, 44):
            cur_x = bx if y <= 40 else sx
            put(img, cur_x, y, wood[0])
            put(img, cur_x + 1, y, wood[6] if not is_right else wood[5])
            put(img, cur_x + 2, y, wood[5] if not is_right else wood[4])
            put(img, cur_x + 3, y, wood[2] if not is_right else wood[1])
            put(img, cur_x + 4, y, wood[0])

        # Belly touching ground at y=44 and upturned scroll toe at y=41..43
        put(img, sx + 1, 44, wood[0])
        put(img, sx + 2, 44, wood[0])
        put(img, sx + 3, 44, wood[0])

        # Upturned scroll tip highlight at front of runner
        toe_x = sx if not is_right else sx + 1
        put(img, toe_x, 41, wood[0])
        put(img, toe_x + 1, 41, wood[0])
        put(img, toe_x + 2, 41, wood[0])
        put(img, toe_x, 42, wood[0])
        put(img, toe_x + 1, 42, wood[6] if not is_right else wood[5])
        put(img, toe_x + 2, 42, wood[5] if not is_right else wood[3])
        put(img, toe_x + 3, 42, wood[0])

    # 3. Oval wicker basket back, cupped armrests, and rounded basket seat bowl
    cx = 14.0
    cy = 18.8
    rx = 11.2
    ry = 16.8

    oval_mask = set()
    for y in range(2, 36):
        for x in range(3, 26):
            val = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if val <= 1.0:
                oval_mask.add((x, y))

    for (x, y) in sorted(oval_mask):
        is_outline = any(
            (x + dx, y + dy) not in oval_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            put(img, x, y, cedar[0])
            continue

        # Check distance from outer outline for the thick braided oval basket rim
        near_edge = any(
            (x + dx, y + dy) not in oval_mask
            for dx in range(-2, 3)
            for dy in range(-2, 3)
            if abs(dx) + abs(dy) <= 3
        )

        if y <= 29 and near_edge:
            # Chunky braided wicker rim around top oval arch and side armrests
            braid = (x + y) % 2 == 0
            if x <= 15 and y <= 22:
                col = cedar[6] if braid else cedar[5]
            elif x <= 19 and y <= 25:
                col = cedar[5] if braid else cedar[4]
            else:
                col = cedar[4] if braid else cedar[3]
            put(img, x, y, col)
        elif y <= 21:
            # Concave woven wicker oval backrest interior (hollow bowl shading)
            weave = (x + y) % 2 == 0
            rib = (x in (8, 11, 14, 17, 20))
            # Inner border crease just inside the braided rim
            inner_rim = any(
                (x + dx, y + dy) not in oval_mask
                for dx in range(-3, 4)
                for dy in range(-3, 4)
                if abs(dx) + abs(dy) <= 4
            )
            if inner_rim and y <= 14:
                col = cedar[2] if x <= 14 else cedar[3]
            elif y >= 19:
                col = cedar[2] if weave else cedar[1]
            elif x <= 11:
                # Overhung left concavity receives slightly softer inner shade
                col = cedar[3] if (weave and not rib) else cedar[2]
            elif x <= 18:
                col = cedar[5] if (weave and not rib) else cedar[3]
            else:
                col = cedar[4] if (weave and not rib) else cedar[3]
            put(img, x, y, col)
        else:
            # Front curved wicker apron below cushion (y=30..35)
            weave = (x + y) % 2 == 0
            if y >= 34 or x >= 21:
                col = cedar[2] if weave else cedar[1]
            elif x <= 11:
                col = cedar[5] if weave else cedar[4]
            elif x <= 17:
                col = cedar[4] if weave else cedar[3]
            else:
                col = cedar[3] if weave else cedar[2]
            put(img, x, y, col)

    # 4. Plush tufted seat cushion (clear 3/4 horizontal seat plane, y=19..30, x=6..22)
    for y in range(19, 31):
        for x in range(6, 23):
            c_val = ((x - 14.0) / 8.5) ** 2 + ((y - 24.5) / 5.8) ** 2
            if c_val > 1.0:
                continue
            c_next_out = any(
                (((x + dx - 14.0) / 8.5) ** 2 + ((y + dy - 24.5) / 5.8) ** 2) > 1.0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if c_next_out:
                put(img, x, y, kinari[0])
            elif y >= 28:
                # Front plump roll thickness of seat cushion
                put(img, x, y, kinari[3] if x <= 13 else kinari[2])
            else:
                # Sunlit horizontal seat top plane
                d_tl = (x - 7) + (y - 20) * 1.4
                if d_tl < 7.5:
                    col = kinari[5]
                elif d_tl < 14.0:
                    col = kinari[4]
                else:
                    col = kinari[3]
                put(img, x, y, col)

    # Two tufted cushion buttons on the seat plane
    for bx in (11, 17):
        put(img, bx, 23, kinari[1])
        put(img, bx + 1, 23, kinari[2])
        put(img, bx, 24, kinari[5])

    # Continuous braided wicker front rim lip directly beneath the cushion
    for x in range(6, 23):
        y_lip = 30 if 9 <= x <= 19 else 29
        if (x, y_lip) in oval_mask:
            braid = (x % 2 == 0)
            if x <= 13:
                put(img, x, y_lip, cedar[6] if braid else cedar[5])
            elif x <= 18:
                put(img, x, y_lip, cedar[5] if braid else cedar[4])
            else:
                put(img, x, y_lip, cedar[3] if braid else cedar[2])

    # 5. Side pocket on right outer wall holding a thick green book spine-up (x=23..29, y=16..32)
    # Thick green book spine-up sticking out of top of pocket (x=23..29, y=16..22)
    hline(img, 24, 28, 16, green[0])
    spine_shades = [green[5], green[4], green[3], green[2], green[1]]
    gold_band = [yellow[4], yellow[5], yellow[4], yellow[3], yellow[2]]
    for y in range(17, 21):
        put(img, 23, y, green[0])
        put(img, 29, y, green[0])
        for i, x in enumerate(range(24, 29)):
            if y == 18:
                put(img, x, y, gold_band[i])
            else:
                put(img, x, y, spine_shades[i])

    # Front end of thick book showing cream paper block sandwiched between green covers (y=21..22)
    for y in (21, 22):
        put(img, 23, y, green[0])
        put(img, 24, y, green[2])
        put(img, 25, y, cream[5])
        put(img, 26, y, cream[4])
        put(img, 27, y, cream[3])
        put(img, 28, y, green[1])
        put(img, 29, y, green[0])

    # Woven wicker side pocket overlapping lower half of book (x=23..29, y=23..32)
    # Braided pocket top lip at y=23
    put(img, 23, 23, cedar[0])
    lip_cols = [cedar[6], cedar[4], cedar[5], cedar[3], cedar[4]]
    for i, x in enumerate(range(24, 29)):
        put(img, x, 23, lip_cols[i])
    put(img, 29, 23, cedar[0])

    # Woven bulging pouch body (y=24..31)
    for y in range(24, 32):
        put(img, 23, y, cedar[0])
        put(img, 29, y, cedar[0])
        for x in range(24, 29):
            weave = (x + y) % 2 == 0
            if y == 24:
                col = cedar[2] if x >= 27 else cedar[3]
            elif y == 31 or x == 28:
                col = cedar[2] if weave else cedar[1]
            elif x <= 25:
                col = cedar[5] if weave else cedar[4]
            else:
                col = cedar[4] if weave else cedar[3]
            put(img, x, y, col)

    # Rounded bottom outline of side pocket
    hline(img, 24, 28, 32, cedar[0])

    return img


def draw_folio(img, x1, x2, y_spine_top, y_spine_bot, top_depth, ramp, band_rgb):
    cream = PAL["cream"]
    y_top = y_spine_top - top_depth

    # 3/4 Top plane of folio (cover boards + gilded cream page block)
    hline(img, x1, x2, y_top, ramp[0])
    for y in range(y_top + 1, y_spine_top):
        for x in range(x1, x2 + 1):
            if x == x2:
                put(img, x, y, ramp[0])
            elif x == x1:
                put(img, x, y, ramp[3])
            else:
                put(img, x, y, cream[5] if x == x1 + 1 else cream[4])

    # Vertical book spine with bands and right divider crease
    for y in range(y_spine_top, y_spine_bot + 1):
        is_band = (y == y_spine_top + 2) or (y == y_spine_bot - 1 and (y_spine_bot - y_spine_top) >= 5)
        for x in range(x1, x2 + 1):
            if x == x2:
                put(img, x, y, ramp[0])
            elif y == y_spine_top:
                put(img, x, y, ramp[5] if x == x1 else ramp[4])
            elif is_band:
                put(img, x, y, band_rgb)
            elif x == x1:
                put(img, x, y, ramp[4])
            else:
                put(img, x, y, ramp[3] if y < y_spine_bot else ramp[2])


def draw_harp_book_rack():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cha = PAL["cha"]
    darkwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under the oak pedestal base
    for y in range(43, 47):
        for x in range(2, 29):
            if (x in (2, 28)) and (y in (43, 46)):
                continue
            if x == 2 or x == 28 or y == 46:
                put(img, x, y, pavement[0])
            else:
                put(img, x, y, asphalt[0])

    # Harp harmonic S-curve back Y coordinate for x=7..28
    # High arch near left straight post (y=2), sweeping down to valley (y=8), curling up at right scroll (y=7)
    neck_yb = {
        7: 2, 8: 2, 9: 2, 10: 2,
        11: 3, 12: 3, 13: 4, 14: 4,
        15: 5, 16: 5, 17: 6, 18: 6,
        19: 7, 20: 7, 21: 8, 22: 8, 23: 8,
        24: 7, 25: 7, 26: 7, 27: 7, 28: 8,
    }
    neck_depth = 7  # 7px 3/4 top plane + 3px front arch molding

    # Right curved harp cheek inner & outer X coordinates for y=17..41
    def right_frame_x(y):
        if y <= 22:
            return 26
        elif y <= 30:
            return 25
        elif y <= 37:
            return 24
        else:
            return 23

    # 2. Dark wood interior recess & vertical golden harp-string rods behind the folios
    for x in range(8, 26):
        y_start = neck_yb[x] + neck_depth + 3
        for y in range(y_start, 41):
            if x >= right_frame_x(y):
                continue
            under_neck = (y <= y_start + 1)
            under_shelf = (30 <= y <= 31)
            if under_neck or under_shelf:
                bg = darkwood[0]
            elif y >= 36:
                bg = darkwood[2]
            else:
                bg = darkwood[1]
            put(img, x, y, bg)

            # Vertical brass harp strings gleaming in the open spaces above graduated folios
            if x in (9, 12, 15, 18, 21, 24):
                if y == y_start:
                    put(img, x, y, yellow[4])
                elif under_neck or under_shelf:
                    put(img, x, y, yellow[1])
                else:
                    put(img, x, y, yellow[3])

    # 3. Upper Shelf (3/4 top plane y=25..27, front oak edge y=28..29) & Graduated Folios
    for y in range(25, 28):
        rmax = right_frame_x(y) - 1
        for x in range(8, rmax + 1):
            put(img, x, y, cha[5] if (y == 25 and x <= 18) else cha[4])
    hline(img, 7, 16, 28, cha[6])
    hline(img, 17, 25, 28, cha[5])
    hline(img, 7, 17, 29, cha[3])
    hline(img, 18, 25, 29, cha[2])

    # Upper shelf folios in graduated heights (11px spine on left -> 4px spine on right)
    draw_folio(img, 8, 10, 17, 27, 3, PAL["brick"], yellow[4])
    draw_folio(img, 11, 13, 19, 27, 3, PAL["navy"], yellow[4])
    draw_folio(img, 14, 16, 20, 27, 2, PAL["midori"], cream[5])
    draw_folio(img, 17, 19, 22, 27, 2, PAL["rooftile"], yellow[5])
    draw_folio(img, 20, 21, 23, 27, 2, PAL["teal"], yellow[4])
    draw_folio(img, 22, 23, 24, 27, 2, PAL["maple"], cream[5])

    # 4. Lower Shelf (3/4 top plane y=38..40, front edge y=41) & Graduated Folios
    for y in range(38, 41):
        rmax = right_frame_x(y) - 1
        for x in range(8, rmax + 1):
            put(img, x, y, cha[4] if x <= 17 else cha[3])

    # Lower shelf folios in graduated heights (8px spine on left -> 3px spine on right)
    draw_folio(img, 8, 10, 33, 40, 2, PAL["blue"], yellow[4])
    draw_folio(img, 11, 13, 34, 40, 2, PAL["aka"], yellow[4])
    draw_folio(img, 14, 16, 35, 40, 2, PAL["straw"], PAL["brick"][3])
    draw_folio(img, 17, 19, 36, 40, 2, PAL["green"], yellow[4])
    draw_folio(img, 20, 21, 37, 40, 2, PAL["brick"], cream[5])
    draw_folio(img, 22, 23, 38, 40, 2, PAL["navy"], yellow[4])

    # 5. Curved Right Harp Cheek / Side Pillar (y=17..41)
    for y in range(17, 42):
        rx = right_frame_x(y)
        put(img, rx, y, cha[0])
        put(img, rx + 1, y, cha[4] if y <= 26 else cha[3])
        put(img, rx + 2, y, cha[2] if y <= 28 else cha[1])
        put(img, rx + 3, y, cha[0])

    # 6. Straight Front Post on Left (forepillar x=3..7, y=2..41)
    # 3/4 Top plane of carved post cap (x=3..7, y=2..9)
    fill_rect(img, 3, 2, 7, 9, cha[0])
    for y in range(3, 9):
        for x in range(4, 7):
            if y == 3 or x == 4:
                put(img, x, y, cha[7])
            elif y <= 6:
                put(img, x, y, cha[6])
            else:
                put(img, x, y, cha[5])
    # Raised brass-inlaid finial boss on post cap top plane
    put(img, 5, 5, yellow[4])
    put(img, 5, 6, yellow[3])

    # Straight vertical oak front post shaft (x=3..7, y=10..41)
    for y in range(10, 42):
        put(img, 3, y, cha[0])
        put(img, 7, y, cha[0])
        if y == 10:
            # Carved capital collar under post cap
            put(img, 4, y, cha[7])
            put(img, 5, y, cha[6])
            put(img, 6, y, cha[4])
        elif y in (11, 40):
            put(img, 4, y, cha[4])
            put(img, 5, y, cha[3])
            put(img, 6, y, cha[2])
        else:
            put(img, 4, y, cha[6] if y <= 28 else cha[5])
            put(img, 5, y, cha[5] if y <= 30 else cha[4])
            put(img, 6, y, cha[3] if y <= 32 else cha[2])

    # Brass harp rosette emblem on upper straight front post
    put(img, 5, 13, yellow[4])
    put(img, 5, 14, yellow[2])

    # 7. High Curved Oak Harp Neck (deep 3/4 top plane + sculpted front S-arch, x=7..28)
    for x in range(7, 29):
        yb = neck_yb[x]
        yf = yb + neck_depth

        # Back outline of curved neck top plane
        put(img, x, yb, cha[0])

        # Broad 3/4 sunlit oak top plane following the harmonic curve
        for y in range(yb + 1, yf):
            dy = y - yb
            if x == 28:
                put(img, x, y, cha[0])
                continue
            if dy == 1:
                col = cha[7] if x <= 17 else cha[6]
            elif dy == 4:
                # Subtle curved oak grain streak
                col = cha[5] if x <= 16 else cha[4]
            elif x <= 14:
                col = cha[6]
            elif x <= 22:
                col = cha[5]
            else:
                col = cha[4]
            put(img, x, y, col)

        # Front top edge bevel & sculpted front face of curved harp neck
        if x == 28:
            vline(img, 28, yf, yf + 2, cha[0])
        else:
            put(img, x, yf, cha[7] if x <= 14 else (cha[6] if x <= 22 else cha[5]))
            put(img, x, yf + 1, cha[5] if x <= 12 else (cha[4] if x <= 21 else cha[3]))
            put(img, x, yf + 2, cha[3] if x <= 15 else cha[2])
            put(img, x, yf + 3, cha[0])

    # Right shoulder carved harp scroll medallion detail
    put(img, 26, 15, cha[6])
    put(img, 27, 15, cha[5])
    put(img, 26, 16, yellow[4])
    put(img, 27, 16, cha[2])

    # 8. Molded Oak Pedestal Base, Two Brass Harp Pedals & Bracket Feet (y=41..45)
    # Stepped top lip of pedestal base
    put(img, 3, 41, cha[0])
    hline(img, 4, 15, 41, cha[6])
    hline(img, 16, 25, 41, cha[5])
    put(img, 26, 41, cha[0])

    # Molded plinth front face
    put(img, 3, 42, cha[0])
    hline(img, 4, 11, 42, cha[5])
    hline(img, 12, 19, 42, cha[4])
    hline(img, 20, 25, 42, cha[3])
    put(img, 26, 42, cha[0])

    # Lower plinth rim & recessed center arch
    put(img, 3, 43, cha[0])
    hline(img, 4, 8, 43, cha[3])
    hline(img, 9, 19, 43, cha[0])
    hline(img, 20, 25, 43, cha[2])
    put(img, 26, 43, cha[0])

    # Left and right carved oak bracket feet (y=44..45)
    left_foot = [cha[0], cha[4], cha[3], cha[3], cha[2], cha[0]]
    for i, x in enumerate(range(3, 9)):
        put(img, x, 44, left_foot[i])
        put(img, x, 45, cha[0])

    right_foot = [cha[0], cha[3], cha[2], cha[2], cha[1], cha[1], cha[0]]
    for i, x in enumerate(range(20, 27)):
        put(img, x, 44, right_foot[i])
        put(img, x, 45, cha[0])

    # Two small brass harp pedals at bottom center of pedestal
    for px in (13, 16):
        put(img, px, 43, yellow[4])
        put(img, px, 44, yellow[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-open-book-lamp", (32, 32), draw_open_book_lamp()),
        ("fa-library-basket-rocker", (32, 48), draw_basket_rocker()),
        ("fa-library-harp-book-rack", (32, 48), draw_harp_book_rack()),
    ]

    for sprite_id, (w, h), img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()