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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hspan(px, w, h, y, x1, x2, col):
    if 0 <= y < h:
        for x in range(max(0, x1), min(w - 1, x2) + 1):
            px[x, y] = col


def is_border_pixel(mask_set, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask_set:
            return True
    return False


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_court_lute_chair():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    pink = PAL["pink"]
    gold = PAL["yellow"]
    shd = PAL["asphalt"]

    # 1. Soft opaque contact shadow on floor under the three curved legs
    for y in range(39, 47):
        for x in range(2, 30):
            d_main = ((x - 15.8) / 11.2) ** 2 + ((y - 43.0) / 2.6) ** 2
            d_fl = ((x - 5.2) / 3.2) ** 2 + ((y - 44.2) / 1.5) ** 2
            d_fr = ((x - 26.0) / 3.2) ** 2 + ((y - 44.2) / 1.5) ** 2
            d_bk = ((x - 14.0) / 3.0) ** 2 + ((y - 41.0) / 1.4) ** 2
            d_min = min(d_fl, d_fr, d_bk)
            if d_min <= 0.55:
                put(px, w, h, x, y, shd[0])
            elif d_min <= 1.0 or d_main <= 0.65:
                put(px, w, h, x, y, shd[1])
            elif d_main <= 0.95:
                put(px, w, h, x, y, shd[2])

    # 2. Pear-shaped walnut back + short backward-bent lute neck (3/4 top-down volume)
    pear_front_spans = {
        10: (13, 18),
        11: (12, 19),
        12: (11, 20),
        13: (10, 21),
        14: (9, 22),
        15: (8, 23),
        16: (7, 24),
        17: (7, 24),
        18: (6, 25),
        19: (6, 25),
        20: (6, 25),
        21: (7, 24),
        22: (8, 23),
        23: (9, 22),
        24: (11, 20),
    }

    front_face = set()
    back_rim = set()
    for y, (xl, xr) in pear_front_spans.items():
        for x in range(xl, xr + 1):
            front_face.add((x, y))
        # Vaulted 3/4 top/left walnut thickness visible behind & above front face
        for dy, dxl, dxr in ((-1, -1, 0), (-2, -1, -1)):
            ny = y + dy
            for x in range(xl + dxl, xr + dxr + 1):
                back_rim.add((x, ny))

    # Short neck shaft (y=6..10) + backward-bent pegbox showing top plane (y=2..5)
    neck_front = set()
    pegbox_top = set()
    for y in range(6, 11):
        for x in range(13, 19):
            neck_front.add((x, y))
        back_rim.add((12, y))  # left 3D thickness of neck

    bent_spans = {
        2: (11, 15),
        3: (10, 16),
        4: (11, 17),
        5: (12, 18),
    }
    for y, (xl, xr) in bent_spans.items():
        for x in range(xl, xr + 1):
            pegbox_top.add((x, y))

    walnut_all = front_face | back_rim | neck_front | pegbox_top

    for x, y in walnut_all:
        if is_border_pixel(walnut_all, x, y):
            put(px, w, h, x, y, wood[0])
            continue
        if (x, y) in pegbox_top:
            # Upward-facing bent pegbox plane
            if x in (13, 14) and y in (3, 4):
                put(px, w, h, x, y, wood[1])  # peg-box recessed string trough
            elif x + y <= 16:
                put(px, w, h, x, y, wood[6])
            elif x <= 15:
                put(px, w, h, x, y, wood[5])
            else:
                put(px, w, h, x, y, wood[3])
        elif (x, y) in neck_front and (x, y) not in front_face:
            # Short fingerboard face
            if x == 13:
                put(px, w, h, x, y, wood[4])
            elif x in (14, 15, 16):
                put(px, w, h, x, y, wood[1] if y % 2 == 0 else wood[2])
            else:
                put(px, w, h, x, y, wood[2])
        elif (x, y) not in front_face:
            # Visible 3/4 top-left vaulted rim of pear backrest
            if x <= 14:
                put(px, w, h, x, y, wood[6] if (x + y) % 3 != 0 else wood[5])
            elif x <= 19:
                put(px, w, h, x, y, wood[5])
            else:
                put(px, w, h, x, y, wood[4])
        else:
            # Pear backrest front face with curved top-left lighting and walnut grain
            if (x - 1, y) not in front_face or (x, y - 1) not in front_face:
                # Crisp bevel ridge separating top plane from front face
                put(px, w, h, x, y, wood[5] if x <= 18 else wood[4])
            else:
                light_val = (x - 8) * 0.65 + (y - 11) * 0.55
                grain = ((x * 3 + y) % 5 == 0)
                if light_val < 4.5:
                    put(px, w, h, x, y, wood[5] if not grain else wood[4])
                elif light_val < 8.5:
                    put(px, w, h, x, y, wood[4] if not grain else wood[3])
                elif light_val < 12.5:
                    put(px, w, h, x, y, wood[3] if not grain else wood[2])
                else:
                    put(px, w, h, x, y, wood[2] if not grain else wood[1])

    # Gilded tuning pegs on the short bent pegbox
    pegs = [
        ((8, 3), gold[0]), ((9, 3), gold[4]),
        ((9, 5), gold[0]), ((10, 5), gold[4]),
        ((17, 3), gold[3]), ((18, 3), gold[0]),
        ((18, 5), gold[3]), ((19, 5), gold[0]),
    ]
    for (px_x, px_y), col in pegs:
        put(px, w, h, px_x, px_y, col)

    # Carved lute soundhole / gilded rosette in center of pear body
    for y in range(15, 21):
        for x in range(13, 19):
            dist = math.hypot(x - 15.5, y - 17.5)
            if dist <= 1.55:
                put(px, w, h, x, y, wood[0] if (x + y) % 2 == 0 else wood[1])
            elif dist <= 2.55:
                put(px, w, h, x, y, gold[4] if (x + y) <= 32 else gold[2])

    # Delicate lute strings from nut (y=6) down to bridge (y=21)
    put(px, w, h, 14, 6, gold[4])
    put(px, w, h, 15, 6, gold[3])
    put(px, w, h, 16, 6, gold[3])
    for y in range(7, 22):
        if y % 2 == 1:
            put(px, w, h, 14, y, gold[4] if y < 14 else gold[3])
            put(px, w, h, 17, y, gold[2])
        else:
            put(px, w, h, 15, y, gold[3])

    # 3. Three outward-curving gilded legs + gilded seat apron
    # Rear-center leg curving slightly outward-left/back in 3/4 depth
    rear_leg_spans = {
        35: (14, 17),
        36: (14, 17),
        37: (13, 16),
        38: (13, 16),
        39: (12, 15),
        40: (11, 15),
        41: (12, 14),
    }
    rear_leg = {(x, y) for y, (xl, xr) in rear_leg_spans.items() for x in range(xl, xr + 1)}
    for x, y in rear_leg:
        if is_border_pixel(rear_leg, x, y):
            put(px, w, h, x, y, gold[0])
        else:
            put(px, w, h, x, y, gold[3] if x <= 13 else gold[2])

    # Front-left and front-right outward-curving cabriole legs
    left_leg_spans = {
        34: (7, 10),
        35: (7, 10),
        36: (7, 10),
        37: (6, 9),
        38: (6, 9),
        39: (5, 8),
        40: (5, 8),
        41: (4, 7),
        42: (3, 7),
        43: (3, 6),
        44: (4, 6),
    }
    front_legs = set()
    for y, (xl, xr) in left_leg_spans.items():
        for x in range(xl, xr + 1):
            front_legs.add((x, y))
            front_legs.add((31 - x, y))

    for x, y in front_legs:
        if is_border_pixel(front_legs, x, y):
            put(px, w, h, x, y, gold[0])
        else:
            if x < 16:
                # Left leg: top-left curve catches bright gold specular
                if (x - 1, y) in front_legs and is_border_pixel(front_legs, x - 1, y):
                    put(px, w, h, x, y, gold[5] if y in (36, 37, 42, 43) else gold[4])
                else:
                    put(px, w, h, x, y, gold[3])
            else:
                # Right leg: inner-left side lit, outer-right shaded
                if (x - 1, y) in front_legs and is_border_pixel(front_legs, x - 1, y):
                    put(px, w, h, x, y, gold[4])
                else:
                    put(px, w, h, x, y, gold[2] if y > 39 else gold[3])

    # Gilded circular seat apron beneath the plum cushion
    apron = set()
    for y in range(29, 37):
        for x in range(5, 27):
            d = ((x - 15.5) / 10.4) ** 2 + ((y - 31.2) / 5.2) ** 2
            if d <= 1.0:
                apron.add((x, y))

    for x, y in apron:
        if is_border_pixel(apron, x, y):
            put(px, w, h, x, y, gold[0])
        else:
            beaded = (x % 3 == 1 and y == 35)
            if x < 12:
                put(px, w, h, x, y, gold[5] if beaded else gold[4])
            elif x < 18:
                put(px, w, h, x, y, gold[4] if beaded else gold[3])
            elif x < 22:
                put(px, w, h, x, y, gold[3] if beaded else gold[2])
            else:
                put(px, w, h, x, y, gold[1])

    # 4. Round plum cushion (large 3/4 top ellipse + plump cylindrical front bolster wall)
    cush_top = set()
    cush_all = set()
    for y in range(21, 35):
        for x in range(5, 27):
            d_top = ((x - 15.5) / 10.3) ** 2 + ((y - 26.8) / 5.2) ** 2
            d_bot = ((x - 15.5) / 10.3) ** 2 + ((y - 29.0) / 5.2) ** 2
            in_mid = (5.2 <= x <= 25.8) and (26.8 <= y <= 29.0)
            if d_top <= 1.0:
                cush_top.add((x, y))
                cush_all.add((x, y))
            elif d_bot <= 1.0 or in_mid:
                cush_all.add((x, y))

    for x, y in cush_all:
        if is_border_pixel(cush_all, x, y):
            put(px, w, h, x, y, pink[0])
            continue
        if (x, y) not in cush_top:
            # Plush front vertical face of round cushion
            if x <= 11:
                put(px, w, h, x, y, pink[2])
            elif x <= 20:
                put(px, w, h, x, y, pink[1])
            else:
                put(px, w, h, x, y, pink[0] if x >= 24 else pink[1])
        else:
            # Piped rim between top plane and front cushion side
            if (x, y + 1) in cush_all and (x, y + 1) not in cush_top:
                put(px, w, h, x, y, pink[3] if x <= 14 else (pink[2] if x <= 20 else pink[1]))
            else:
                # Velvet dome lighting from top-left
                dl = math.hypot((x - 11.2) / 1.2, (y - 24.8) / 0.85)
                if dl < 2.2:
                    put(px, w, h, x, y, pink[5] if dl < 1.15 else pink[4])
                elif dl < 4.6:
                    put(px, w, h, x, y, pink[4] if (x + y) % 2 == 0 and dl < 3.2 else pink[3])
                elif dl < 7.8:
                    put(px, w, h, x, y, pink[2])
                else:
                    put(px, w, h, x, y, pink[1])

    # Central tufted dimple + gilded button + radial velvet folds
    creases = [
        (13, 26), (14, 26), (17, 26), (18, 26),
        (13, 28), (14, 28), (17, 28), (18, 28),
        (15, 26), (16, 26), (15, 28), (16, 28),
    ]
    for cx_p, cy_p in creases:
        put(px, w, h, cx_p, cy_p, pink[1])
    put(px, w, h, 14, 27, pink[0])
    put(px, w, h, 17, 27, pink[0])
    put(px, w, h, 15, 27, gold[4])
    put(px, w, h, 16, 27, gold[2])

    return img


def draw_royal_bolster_bed():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    gold = PAL["yellow"]
    cream = PAL["cream"]
    green = PAL["green"]
    shd = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the low oval daybed and scroll feet
    feet_centers = [(5.5, 23.8), (15.0, 28.0), (32.0, 28.0), (41.5, 23.8)]
    for y in range(18, 31):
        for x in range(2, 46):
            d_oval = ((x - 23.8) / 21.2) ** 2 + ((y - 23.5) / 5.8) ** 2
            d_foot = min(((x - fx) / 3.0) ** 2 + ((y - fy) / 1.5) ** 2 for fx, fy in feet_centers)
            if d_foot <= 0.55:
                put(px, w, h, x, y, shd[0])
            elif d_foot <= 1.0 or (y >= 22 and d_oval <= 0.82):
                put(px, w, h, x, y, shd[1])
            elif y >= 21 and d_oval <= 0.98:
                put(px, w, h, x, y, shd[2])

    # 2. Four low gilded scroll feet
    foot_boxes = [
        (4, 7, 21, 24),
        (13, 17, 25, 28),
        (30, 34, 25, 28),
        (40, 43, 21, 24),
    ]
    feet_set = set()
    for x1, x2, y1, y2 in foot_boxes:
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                if (x == x1 or x == x2) and y == y2:
                    continue
                feet_set.add((x, y))

    for x, y in feet_set:
        if is_border_pixel(feet_set, x, y):
            put(px, w, h, x, y, gold[0])
        else:
            if (x - 1, y) in feet_set and is_border_pixel(feet_set, x - 1, y):
                put(px, w, h, x, y, gold[5] if x < 24 else gold[4])
            else:
                put(px, w, h, x, y, gold[3] if x < 24 else gold[2])

    # 3. Low oval walnut & gilded daybed frame (with slightly raised curved end-cradles)
    frame_set = set()
    for y in range(9, 27):
        for x in range(2, 46):
            # Extruded oval frame from cy=13.5..18.5, rising to cy=11.8 at extreme rounded ends
            end_lift = 1.6 * max(0.0, (abs(x - 23.5) - 15.5) / 5.5)
            cy_top = 13.5 - end_lift
            cy_bot = 18.6
            rx, ry = 21.2, 7.4
            in_top = ((x - 23.5) / rx) ** 2 + ((y - cy_top) / ry) ** 2 <= 1.0
            in_bot = ((x - 23.5) / rx) ** 2 + ((y - cy_bot) / ry) ** 2 <= 1.0
            dx_norm = abs(x - 23.5) / rx
            in_wall = False
            if dx_norm <= 1.0:
                half_h = ry * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
                if (cy_top - half_h * 0.2) <= y <= (cy_bot + half_h):
                    in_wall = True
            if in_top or in_bot or in_wall:
                frame_set.add((x, y))

    for x, y in frame_set:
        # Check if along the gilded bottom trim band (1-2px above lower border of frame)
        dist_to_bot = 0
        for k in range(1, 5):
            if (x, y + k) not in frame_set:
                dist_to_bot = k
                break
        if is_border_pixel(frame_set, x, y):
            if dist_to_bot == 1 and y >= 19:
                put(px, w, h, x, y, gold[0])
            else:
                put(px, w, h, x, y, wood[0])
        elif dist_to_bot == 2 and y >= 18:
            # Gilded royal molding band curving around the entire low oval apron
            if x < 14:
                put(px, w, h, x, y, gold[5] if x % 3 == 0 else gold[4])
            elif x < 28:
                put(px, w, h, x, y, gold[4] if x % 4 == 0 else gold[3])
            elif x < 38:
                put(px, w, h, x, y, gold[2])
            else:
                put(px, w, h, x, y, gold[1])
        else:
            # Carved walnut oval frame & end-cradle rims
            is_top_rim = (x, y - 1) in frame_set and is_border_pixel(frame_set, x, y - 1)
            if is_top_rim:
                put(px, w, h, x, y, wood[6] if x < 24 else wood[4])
            elif x < 12:
                put(px, w, h, x, y, wood[5] if y < 18 else wood[4])
            elif x < 26:
                put(px, w, h, x, y, wood[4] if (x % 6 in (1, 2) and y == 23) else wood[3])
            elif x < 37:
                put(px, w, h, x, y, wood[2])
            else:
                put(px, w, h, x, y, wood[1])

    # 4. Oval mattress deck + strip of emerald green silk stretched taut between the bolsters
    matt_top = set()
    matt_all = set()
    for y in range(6, 24):
        for x in range(4, 44):
            rx, ry = 19.6, 6.7
            d_top = ((x - 23.5) / rx) ** 2 + ((y - 12.8) / ry) ** 2
            d_bot = ((x - 23.5) / rx) ** 2 + ((y - 15.2) / ry) ** 2
            dx_norm = abs(x - 23.5) / rx
            in_mid = False
            if dx_norm <= 1.0:
                half_h = ry * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
                if 12.8 <= y <= 15.2 + half_h:
                    in_mid = d_bot <= 1.0 or (y <= 15.2 and abs(x - 23.5) <= rx)
            if d_top <= 1.0:
                matt_top.add((x, y))
                matt_all.add((x, y))
            elif d_bot <= 1.0 or in_mid:
                matt_all.add((x, y))

    for x, y in matt_all:
        in_silk = (11 <= x <= 36)
        if in_silk:
            if is_border_pixel(matt_all, x, y):
                put(px, w, h, x, y, green[0])
            elif (x, y) not in matt_top:
                # Taut vertical front drop of stretched green silk
                is_bottom_tuck = (x, y + 1) in matt_all and is_border_pixel(matt_all, x, y + 1)
                if is_bottom_tuck and x % 4 == 1:
                    put(px, w, h, x, y, gold[3] if x < 28 else gold[2])  # tiny gold upholstery tacks
                elif x < 20:
                    put(px, w, h, x, y, green[2])
                elif x < 30:
                    put(px, w, h, x, y, green[1] if y >= 21 else green[2])
                else:
                    put(px, w, h, x, y, green[1])
            else:
                # Top plane of taut green silk between the bolsters
                is_front_lip = (x, y + 1) in matt_all and (x, y + 1) not in matt_top
                if is_front_lip:
                    put(px, w, h, x, y, green[5] if 15 <= x <= 23 else (green[4] if x <= 30 else green[3]))
                elif x <= 14 or x >= 33:
                    # Contact shadow & taut pull creases beside bolsters
                    put(px, w, h, x, y, green[1] if (x <= 13 or x >= 34) else green[2])
                else:
                    # Anisotropic diagonal silk sheen bands across taut flat surface
                    sheen = (x - 14) + (y - 7) * 1.9
                    if 6.2 <= sheen <= 8.4:
                        put(px, w, h, x, y, green[5])
                    elif 4.2 <= sheen <= 11.2 or 16.5 <= sheen <= 19.5:
                        put(px, w, h, x, y, green[4])
                    elif (y in (10, 15) and (x in (15, 16, 31, 32))):
                        # Subtle horizontal tension pull line
                        put(px, w, h, x, y, green[2])
                    elif sheen > 24.5:
                        put(px, w, h, x, y, green[2])
                    else:
                        put(px, w, h, x, y, green[3])
        else:
            # Cream brocade mattress end-tips cradling the outer sides of the bolsters
            if is_border_pixel(matt_all, x, y):
                put(px, w, h, x, y, cream[0])
            elif (x, y) not in matt_top:
                put(px, w, h, x, y, cream[3] if x < 24 else cream[1])
            else:
                put(px, w, h, x, y, cream[5] if x < 24 else cream[3])

    # 5. Cream bolster across each rounded end (cylindrical 3/4 top + circular front end-cap)
    def draw_bolster(bx_back, by_back, bx_front, by_front, is_left):
        bol_all = set()
        cap_set = set()
        rad_x, rad_y = 4.0, 3.3

        # Sample points along cylinder spine from back to front
        steps = 28
        for y in range(3, 22):
            for x in range(4, 44):
                # Front circular end-cap test
                d_cap = ((x - bx_front) / rad_x) ** 2 + ((y - by_front) / rad_y) ** 2
                if d_cap <= 1.0:
                    bol_all.add((x, y))
                    cap_set.add((x, y))
                    continue
                # Swept elliptical cross-section along bolster axis
                min_d = 999.0
                for s in range(steps + 1):
                    t = s / steps
                    cx_s = bx_back + (bx_front - bx_back) * t
                    cy_s = by_back + (by_front - by_back) * t
                    d_s = ((x - cx_s) / rad_x) ** 2 + ((y - cy_s) / (rad_y * 0.88)) ** 2
                    if d_s < min_d:
                        min_d = d_s
                if min_d <= 1.0:
                    bol_all.add((x, y))

        for x, y in bol_all:
            if is_border_pixel(bol_all, x, y):
                put(px, w, h, x, y, cream[0])
                continue

            if (x, y) in cap_set:
                # Circular pleated front end-cap of bolster
                on_cap_seam = False
                for dx, dy in ((0, -1), (-1, 0), (1, 0)):
                    if (x + dx, y + dy) in bol_all and (x + dx, y + dy) not in cap_set:
                        on_cap_seam = True
                        break
                if on_cap_seam:
                    put(px, w, h, x, y, cream[2] if x > bx_front else cream[3])
                else:
                    dx_c = x - bx_front
                    dy_c = y - by_front
                    # Radial pleat lines toward central button
                    pleat = (abs(abs(dx_c) - abs(dy_c)) < 0.75)
                    if pleat:
                        put(px, w, h, x, y, cream[2] if dy_c <= 0 else cream[1])
                    elif dx_c + dy_c < -0.5:
                        put(px, w, h, x, y, cream[4])
                    elif dx_c + dy_c < 1.5:
                        put(px, w, h, x, y, cream[3])
                    else:
                        put(px, w, h, x, y, cream[2] if is_left else cream[1])
            else:
                # Cylindrical top barrel of bolster lit from top-left
                t = max(0.0, min(1.0, (y - by_back) / max(1.0, (by_front - by_back))))
                spine_x = bx_back + (bx_front - bx_back) * t
                u = x - spine_x  # horizontal offset across cylinder (-3..+3)
                if -2.3 <= u <= -0.9:
                    put(px, w, h, x, y, cream[6] if y <= by_front - 3 else cream[5])
                elif -3.2 <= u < -2.3 or -0.9 < u <= 0.4:
                    put(px, w, h, x, y, cream[5])
                elif 0.4 < u <= 1.7:
                    put(px, w, h, x, y, cream[4])
                elif 1.7 < u <= 2.6:
                    put(px, w, h, x, y, cream[3])
                else:
                    put(px, w, h, x, y, cream[2] if is_left else cream[1])

        # Gilded center button & short silk/gold tassel on each bolster's front cap
        tx = int(round(bx_front))
        ty = int(round(by_front))
        put(px, w, h, tx, ty, gold[5] if is_left else gold[4])
        put(px, w, h, tx, ty + 1, gold[3])
        put(px, w, h, tx, ty + 2, gold[2])

    draw_bolster(11.2, 6.8, 10.0, 16.5, True)
    draw_bolster(35.8, 6.8, 37.0, 16.5, False)

    return img


def draw_fleur_de_lis_topiary():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    white = PAL["white"]
    soil = PAL["soil"]
    wood = PAL["wood"]
    fol = PAL["foliage"]
    shd = PAL["asphalt"]

    # 1. Soft opaque contact shadow around & slightly bottom-right of square planter
    for y in range(42, 47):
        for x in range(5, 28):
            if 7 <= x <= 24 and 44 <= y <= 45:
                put(px, w, h, x, y, shd[0])
            elif 6 <= x <= 26 and 43 <= y <= 46:
                if (x in (6, 26) and y in (43, 46)):
                    continue
                put(px, w, h, x, y, shd[1] if 7 <= x <= 25 and y <= 45 else shd[2])
            elif x == 27 and y in (44, 45):
                put(px, w, h, x, y, shd[2])

    # 2. Square white planter in strict 3/4 top-down view (y=29..45, x=7..24)
    # Top rim plane (6px deep: y=29..34) + soil interior (y=31..33, x=10..21)
    hspan(px, w, h, 29, 8, 23, white[0])
    for y in range(30, 35):
        put(px, w, h, 7, y, white[0])
        put(px, w, h, 24, y, white[0])

    # Back top rim bar (y=30)
    hspan(px, w, h, 30, 8, 16, white[6])
    hspan(px, w, h, 30, 17, 23, white[5])

    # Side top rims + recessed dark potting soil bed (y=31..33)
    for y in range(31, 34):
        put(px, w, h, 8, y, white[6] if y <= 32 else white[5])
        put(px, w, h, 9, y, white[5])
        put(px, w, h, 22, y, white[4])
        put(px, w, h, 23, y, white[3])
        for x in range(10, 22):
            if y == 31 or x == 10:
                put(px, w, h, x, y, soil[0])  # inner rim cast shadow onto soil
            else:
                s_idx = 3 if (x + y * 2) % 4 == 0 and x < 19 else (2 if (x + y) % 2 == 0 else 1)
                put(px, w, h, x, y, soil[s_idx])

    # Front top rim bar (y=34) + front overhang lip face (y=35)
    hspan(px, w, h, 34, 8, 15, white[6])
    hspan(px, w, h, 34, 16, 21, white[5])
    hspan(px, w, h, 34, 22, 23, white[4])

    put(px, w, h, 7, 35, white[0])
    put(px, w, h, 24, 35, white[0])
    hspan(px, w, h, 35, 8, 13, white[4])
    hspan(px, w, h, 35, 14, 19, white[3])
    hspan(px, w, h, 35, 20, 23, white[2])

    # Planter square front face with classical recessed molding panel (y=36..42, x=8..23)
    for y in range(36, 43):
        put(px, w, h, 8, y, white[0])
        put(px, w, h, 23, y, white[0])
        if y == 36:
            # Cast shadow directly beneath top rim lip
            hspan(px, w, h, y, 9, 15, white[2])
            hspan(px, w, h, y, 16, 22, white[1])
        else:
            put(px, w, h, 9, y, white[5])
            put(px, w, h, 10, y, white[4])
            put(px, w, h, 21, y, white[2])
            put(px, w, h, 22, y, white[1])
            for x in range(11, 21):
                if y == 37 or x == 11:
                    put(px, w, h, x, y, white[2] if x < 18 else white[1])
                elif y == 42:
                    put(px, w, h, x, y, white[5] if x < 18 else white[4])
                elif x == 20:
                    put(px, w, h, x, y, white[4])
                else:
                    put(px, w, h, x, y, white[4] if (x + y) <= 53 else white[3])

    # Central relief boss on white planter panel
    put(px, w, h, 15, 39, white[6])
    put(px, w, h, 16, 39, white[4])
    put(px, w, h, 15, 40, white[4])
    put(px, w, h, 16, 40, white[2])

    # Planter protruding base plinth (y=43..45, x=7..24)
    put(px, w, h, 7, 43, white[0])
    put(px, w, h, 24, 43, white[0])
    hspan(px, w, h, 43, 8, 13, white[6])
    hspan(px, w, h, 43, 14, 19, white[5])
    hspan(px, w, h, 43, 20, 23, white[3])

    put(px, w, h, 7, 44, white[0])
    put(px, w, h, 24, 44, white[0])
    hspan(px, w, h, 44, 8, 13, white[4])
    hspan(px, w, h, 44, 14, 19, white[3])
    hspan(px, w, h, 44, 20, 23, white[2])

    hspan(px, w, h, 45, 7, 24, white[0])

    # 3. Short woody boxwood trunk rising out of the soil bed (y=28..32, x=14..17)
    for y in range(28, 33):
        put(px, w, h, 14, y, wood[0])
        put(px, w, h, 15, y, wood[4] if y < 32 else wood[3])
        put(px, w, h, 16, y, wood[2] if y < 31 else wood[1])
        put(px, w, h, 17, y, wood[0])
    put(px, w, h, 18, 32, soil[0])

    # 4. Broad clipped boxwood fleur-de-lis (two curling side lobes + tall pointed central blade)
    # Left-half x intervals (0..15) mirrored symmetrically across x -> 31 - x
    half_rows = {
        2: [(15, 15)],
        3: [(14, 15)],
        4: [(14, 15)],
        5: [(13, 15)],
        6: [(13, 15)],
        7: [(12, 15)],
        8: [(12, 15)],
        9: [(11, 15)],
        10: [(5, 8), (11, 15)],
        11: [(3, 9), (11, 15)],
        12: [(2, 9), (11, 15)],
        13: [(2, 10), (12, 15)],
        14: [(2, 10), (12, 15)],
        15: [(2, 6), (8, 10), (12, 15)],
        16: [(2, 5), (9, 15)],
        17: [(2, 5), (10, 15)],
        18: [(2, 5), (7, 8), (12, 15)],
        19: [(2, 8), (12, 15)],
        20: [(3, 8), (11, 15)],
        21: [(4, 7), (10, 15)],
        22: [(10, 15)],
        23: [(11, 15)],
        24: [(11, 15)],
        25: [(10, 15)],
        26: [(9, 15)],
        27: [(11, 15)],
        28: [(13, 15)],
    }

    fol_set = set()
    for y, spans in half_rows.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                fol_set.add((x, y))
                fol_set.add((31 - x, y))

    # Define upward-facing clipped 3/4 top planes of the boxwood hedge
    top_plane = set()
    for x, y in fol_set:
        if is_border_pixel(fol_set, x, y):
            continue
        # Central blade sloped upper spear plane (y=3..9)
        if 11 <= x <= 20 and 3 <= y <= 9 and (y - abs(x - 15.5) * 0.9 <= 7.8):
            top_plane.add((x, y))
        # Broad upper clipped arches of left & right curling lobes (y=11..14)
        if (3 <= x <= 9 or 22 <= x <= 28) and 11 <= y <= 14:
            top_plane.add((x, y))
        # Upper crown of inward spiral curl tips
        if (x in (7, 8, 23, 24)) and y == 19:
            top_plane.add((x, y))
        # Clipped horizontal collar band top shelf (y=21)
        if 11 <= x <= 20 and y == 21:
            top_plane.add((x, y))
        # Flared lower petals top bevel (y=25..26)
        if (x in (10, 11, 20, 21)) and y in (25, 26):
            top_plane.add((x, y))

    for x, y in fol_set:
        if is_border_pixel(fol_set, x, y):
            put(px, w, h, x, y, fol[0])
            continue

        # Sculpted internal creases: collar seam (y=23), lobe-to-blade tuck, & inner spiral curl
        if y == 23 and 12 <= x <= 19:
            put(px, w, h, x, y, fol[1] if x >= 16 else fol[2])
            continue
        if y in (16, 17) and x in (11, 20):
            put(px, w, h, x, y, fol[1])
            continue
        if y == 19 and x in (6, 25):
            put(px, w, h, x, y, fol[1])
            continue

        leaf_cluster = ((x * 5 + y * 3) % 4 == 0)

        if (x, y) in top_plane:
            # Brightly lit 3/4 top clipped planes (light from top-left)
            if x <= 15:
                put(px, w, h, x, y, fol[6] if (leaf_cluster or y in (11, 21) or x <= 14 and y <= 7) else fol[5])
            elif x <= 20:
                put(px, w, h, x, y, fol[5] if x <= 17 else fol[4])
            else:
                # Right curling lobe top plane (lit from top-left, slightly cooler toward far right)
                if x <= 25 and y <= 13:
                    put(px, w, h, x, y, fol[6] if (x == 23 and y == 12) else fol[5])
                else:
                    put(px, w, h, x, y, fol[4] if not leaf_cluster else fol[5])
        else:
            # Vertical front & underside clipped hedge faces
            if 11 <= x <= 20:
                # Central blade, collar front (y=22), & flared base
                if x <= 14:
                    put(px, w, h, x, y, fol[5] if (leaf_cluster and y < 20) else fol[4])
                elif x == 15:
                    put(px, w, h, x, y, fol[5] if y <= 16 else fol[4])  # central spear ridge
                elif x <= 17:
                    put(px, w, h, x, y, fol[3] if not leaf_cluster else fol[4])
                else:
                    put(px, w, h, x, y, fol[2] if y < 25 else fol[1])
            elif x < 11:
                # Left curling side lobe front & lower loop
                if x <= 4 and y <= 18:
                    put(px, w, h, x, y, fol[5] if leaf_cluster else fol[4])
                elif y >= 20:
                    put(px, w, h, x, y, fol[2] if x >= 6 else fol[3])
                else:
                    put(px, w, h, x, y, fol[3] if not leaf_cluster else fol[4])
            else:
                # Right curling side lobe front & shaded outer-right curl
                if x <= 24 and y <= 17:
                    put(px, w, h, x, y, fol[3])
                elif x >= 27 or y >= 20:
                    put(px, w, h, x, y, fol[1] if (x >= 28 or y >= 20 and not leaf_cluster) else fol[2])
                else:
                    put(px, w, h, x, y, fol[2] if not leaf_cluster else fol[3])

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-lute-chair", (32, 48), draw_court_lute_chair()),
        ("fa-royal-bolster-bed", (48, 32), draw_royal_bolster_bed()),
        ("fa-fleur-de-lis-topiary", (32, 48), draw_fleur_de_lis_topiary()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()