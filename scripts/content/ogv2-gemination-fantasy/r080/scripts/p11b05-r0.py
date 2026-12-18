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


def build_palette():
    pal = {}
    allowed_rgb = set()
    for name, shades in PALETTE_HEX.items():
        rgba_list = [hex_to_rgba(s) for s in shades]
        pal[name] = rgba_list
        for r, g, b, _ in rgba_list:
            allowed_rgb.add((r, g, b))
    return pal, allowed_rgb


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size, allowed_rgb):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in allowed_rgb:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


def draw_unrolling_carpet_hamper(pal):
    """Draw 32x32 tall open wicker laundry hamper (lid off, leaning at side)
    with a single rolled crimson carpet end rising inside and an ornate
    patterned crimson rug spilling over the front-right side onto the floor.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wood = pal["wood"]
    cedar = pal["cedar"]
    darkwood = pal["darkwood"]
    red = pal["red"]
    maple = pal["maple"]
    yellow = pal["yellow"]
    teal = pal["teal"]
    cream = pal["cream"]
    asphalt = pal["asphalt"]

    # 1. Opaque ground contact shadow under leaning lid, hamper base, and floor carpet
    for y in range(23, 28):
        for x in range(6, 24):
            d = ((x - 14.5) / 8.8) ** 2 + ((y - 24.8) / 2.6) ** 2
            if d <= 1.0:
                put(img, x, y, asphalt[0] if d < 0.6 else asphalt[1])

    for y in range(24, 27):
        for x in range(3, 8):
            d = ((x - 5.0) / 2.6) ** 2 + ((y - 25.2) / 1.4) ** 2
            if d <= 1.0:
                put(img, x, y, asphalt[1])

    floor_shadow_spans = {
        24: (15, 29),
        25: (15, 29),
        26: (15, 30),
        27: (15, 30),
        28: (15, 30),
        29: (15, 30),
        30: (16, 30),
    }
    for y, (sx0, sx1) in floor_shadow_spans.items():
        for x in range(sx0, sx1 + 1):
            c = asphalt[2] if (x == sx0 or x == sx1 or y == 30) else asphalt[1]
            put(img, x, y, c)

    # 2. Tall oval wicker hamper body (x=7..22, y=9..25)
    for x in range(7, 23):
        dx_body = (x - 14.5) / 7.8
        arc_body = math.sqrt(max(0.0, 1.0 - dx_body * dx_body))
        dx_rim = (x - 14.5) / 8.6
        arc_rim = math.sqrt(max(0.0, 1.0 - dx_rim * dx_rim))
        y_top = int(round(8.8 + 3.0 * arc_rim))
        y_bot = int(round(22.4 + 2.6 * arc_body))

        for y in range(y_top, y_bot + 1):
            if x == 7 or x == 22 or y == y_bot:
                put(img, x, y, wood[0])
            elif y == y_bot - 1:
                # Braided wicker bottom trim
                if x <= 11:
                    c = cedar[4] if x % 2 == 0 else cedar[3]
                elif x <= 16:
                    c = cedar[3] if x % 2 == 0 else cedar[2]
                else:
                    c = cedar[2] if x % 2 == 0 else cedar[1]
                put(img, x, y, c)
            elif y == y_top + 1:
                # Overhang shadow under rolled top rim
                c = cedar[1] if x <= 11 else (cedar[0] if x <= 16 else wood[0])
                put(img, x, y, c)
            else:
                # Curved 3/4 wicker basketweave pattern
                wy = y - int(round(1.6 * arc_body))
                rp = wy % 2
                cp = (x + rp * 2) % 3
                if x <= 11:
                    if cp == 0:
                        c = cedar[1]
                    elif rp == 0:
                        c = cedar[5] if cp == 1 else cedar[4]
                    else:
                        c = cedar[4] if cp == 1 else cedar[3]
                elif x <= 16:
                    if cp == 0:
                        c = cedar[0]
                    elif rp == 0:
                        c = cedar[4] if cp == 1 else cedar[3]
                    else:
                        c = cedar[3] if cp == 1 else cedar[2]
                else:
                    if cp == 0:
                        c = wood[0]
                    elif rp == 0:
                        c = cedar[2] if cp == 1 else cedar[1]
                    else:
                        c = cedar[1] if cp == 1 else cedar[0]
                put(img, x, y, c)

    # 3. Open oval top plane: back wicker rim & hollow dark interior
    rim_mask = set()
    in_mask = set()
    for y in range(5, 13):
        for x in range(6, 24):
            d_out = ((x - 14.5) / 8.6) ** 2 + ((y - 8.8) / 3.2) ** 2
            d_in = ((x - 14.5) / 6.8) ** 2 + ((y - 9.0) / 1.9) ** 2
            if d_in <= 1.0:
                in_mask.add((x, y))
            elif d_out <= 1.0:
                rim_mask.add((x, y))

    # Draw back half of rim and hollow interior first
    for (x, y) in sorted(rim_mask):
        if y <= 9:
            is_outer = any(
                (nx, ny) not in rim_mask and (nx, ny) not in in_mask and ny <= 9
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1))
            )
            if is_outer:
                put(img, x, y, wood[0])
            else:
                braid = (x + y) % 2 == 0
                if x <= 12:
                    put(img, x, y, cedar[5] if braid else cedar[4])
                elif x <= 17:
                    put(img, x, y, cedar[4] if braid else cedar[3])
                else:
                    put(img, x, y, cedar[3] if braid else cedar[2])

    for (x, y) in sorted(in_mask):
        if y <= 8:
            # Hint of woven inner back wall inside open hamper
            put(img, x, y, darkwood[2] if (x + y) % 2 == 0 else darkwood[1])
        else:
            put(img, x, y, darkwood[0])

    # 4. Single rolled carpet end rising asymmetrically on back-left inside hamper
    # Cylinder body (y=4..10) before front hamper rim overlaps its base
    for y in range(4, 11):
        shift = 1 if y >= 8 else 0
        x0 = 9 + shift
        put(img, x0, y, maple[0])
        put(img, x0 + 1, y, red[4])
        # Diagonal gold woven stripe wrapping the rolled end
        if (y + 0) in (6, 7):
            put(img, x0 + 2, y, yellow[3])
        else:
            put(img, x0 + 2, y, red[3])
        if y in (7, 8):
            put(img, x0 + 3, y, yellow[3])
        else:
            put(img, x0 + 3, y, red[3] if y < 7 else red[2])
        if y in (8, 9):
            put(img, x0 + 4, y, yellow[2])
        else:
            put(img, x0 + 4, y, red[2])
        put(img, x0 + 5, y, red[1])
        put(img, x0 + 6, y, maple[0])

    # Top angled 3/4 cross-section of the single crimson roll (spiral fabric crease, no eye look)
    for x in range(10, 15):
        put(img, x, 2, maple[0])
    roll_top_rows = {
        3: [
            (9, maple[0]),
            (10, red[4]),
            (11, maple[0]),
            (12, red[3]),
            (13, red[4]),
            (14, red[2]),
            (15, maple[0]),
        ],
        4: [
            (9, maple[0]),
            (10, red[3]),
            (11, red[2]),
            (12, maple[0]),
            (13, red[1]),
            (14, red[2]),
            (15, maple[0]),
        ],
    }
    for y, pixels in roll_top_rows.items():
        for x, c in pixels:
            put(img, x, y, c)

    # 5. Front half of braided wicker rim (overlaps lower part of roll inside basket)
    for (x, y) in sorted(rim_mask):
        if y >= 9:
            is_bottom_edge = (x, y + 1) not in rim_mask and y >= 10
            is_side_edge = (x == 6 or x == 23)
            if is_bottom_edge or is_side_edge:
                put(img, x, y, wood[0] if x >= 15 or y >= 11 else cedar[0])
            else:
                braid = (x + y) % 2 == 0
                if x <= 11:
                    put(img, x, y, cedar[6] if braid else cedar[5])
                elif x <= 17:
                    put(img, x, y, cedar[5] if braid else cedar[4])
                else:
                    put(img, x, y, cedar[3] if braid else cedar[2])

    # 6. Detached wicker lid leaning against the lower-left side of the hamper
    for y in range(15, 24):
        put(img, 7, y, wood[0])
    lid_rows = {
        13: [(5, wood[0]), (6, wood[0])],
        14: [(4, wood[0]), (5, cedar[5]), (6, cedar[3]), (7, wood[0])],
        15: [(4, wood[0]), (5, cedar[6]), (6, cedar[4]), (7, wood[0])],
        16: [(3, wood[0]), (4, cedar[5]), (5, cedar[4]), (6, cedar[2]), (7, wood[0])],
        17: [(3, wood[0]), (4, cedar[6]), (5, cedar[3]), (6, cedar[2]), (7, wood[0])],
        18: [(2, wood[0]), (3, cedar[5]), (4, cedar[5]), (5, cedar[4]), (6, cedar[1]), (7, wood[0])],
        19: [(2, wood[0]), (3, cedar[3]), (4, cedar[4]), (5, cedar[2]), (6, cedar[1]), (7, wood[0])],
        20: [(3, wood[0]), (4, cedar[5]), (5, cedar[3]), (6, cedar[1]), (7, wood[0])],
        21: [(3, wood[0]), (4, cedar[4]), (5, cedar[2]), (6, cedar[1]), (7, wood[0])],
        22: [(3, wood[0]), (4, cedar[5]), (5, cedar[3]), (6, wood[0])],
        23: [(3, wood[0]), (4, cedar[4]), (5, cedar[2]), (6, wood[0])],
        24: [(3, wood[0]), (4, cedar[3]), (5, cedar[1]), (6, wood[0])],
        25: [(4, wood[0]), (5, wood[0])],
    }
    for y, pixels in lid_rows.items():
        for x, c in pixels:
            put(img, x, y, c)

    # 7. Unrolled patterned red carpet spilling over the front-right side to the floor
    # Drop shadow cast by hanging carpet onto wicker wall
    for y in range(11, 22):
        put(img, 12, y, wood[0])
    for y in range(19, 24):
        put(img, 13, y, wood[0])

    carpet_spans = {
        8: (14, 20),
        9: (13, 21),
        10: (13, 22),
        11: (13, 23),
        12: (13, 23),
        13: (13, 23),
        14: (13, 23),
        15: (13, 23),
        16: (13, 23),
        17: (13, 23),
        18: (13, 23),
        19: (14, 24),
        20: (14, 24),
        21: (14, 25),
        22: (14, 26),
        23: (15, 27),
        24: (15, 28),
        25: (16, 28),
        26: (16, 29),
        27: (16, 29),
        28: (16, 29),
    }

    for y, (x0, x1) in carpet_spans.items():
        mid_x = (x0 + x1) / 2.0
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                put(img, x, y, maple[0])
                continue
            if y == 8 and x >= 17:
                put(img, x, y, maple[0])
                continue
            if y == 28:
                # Front crimson binding edge above floor fringe
                put(img, x, y, red[2] if x < mid_x else red[1])
                continue
            if y == 27:
                # Bottom gold border across front end of rug
                put(img, x, y, yellow[4] if x < mid_x else yellow[3])
                continue

            # Left & right continuous gold border stripes
            if x == x0 + 1:
                if y in (10, 11) or y >= 23:
                    put(img, x, y, yellow[4])
                elif y in (8, 9, 20, 21):
                    put(img, x, y, yellow[2])
                else:
                    put(img, x, y, yellow[3])
                continue
            if x == x1 - 1:
                if y in (10, 11) or y >= 24:
                    put(img, x, y, yellow[3])
                else:
                    put(img, x, y, yellow[2])
                continue

            # Crimson field shading based on 3D surface curvature
            if y in (8, 9):
                c = red[2] if x < mid_x else red[1]
            elif y == 10:
                c = red[5] if x in (15, 16, 17) else (red[4] if x < mid_x + 1 else red[3])
            elif y == 11:
                c = red[4] if x < mid_x + 1 else red[3]
            elif y == 12:
                c = red[3] if x < mid_x else red[2]
            elif 13 <= y <= 18:
                c = red[3] if x <= x0 + 4 else red[2]
            elif y in (19, 21):
                c = red[2] if x < mid_x else red[1]
            elif y == 20:
                # Deep concave fold crease before spreading onto ground
                c = red[1]
            else:
                # Horizontal floor section catching top-left light
                c = red[4] if x <= x0 + 5 else red[3]
            put(img, x, y, c)

    # Ornate Persian/RPG diamond medallions following carpet curvature
    medallions = [
        # Crest medallion over rim
        (18, 10, yellow[4]),
        (17, 11, yellow[4]),
        (18, 11, cream[5]),
        (19, 11, yellow[4]),
        (18, 12, yellow[3]),
        # Hanging front face medallion
        (18, 14, yellow[4]),
        (17, 15, yellow[4]),
        (18, 15, cream[5]),
        (19, 15, yellow[3]),
        (16, 16, yellow[4]),
        (17, 16, cream[4]),
        (18, 16, teal[3]),
        (19, 16, cream[3]),
        (20, 16, yellow[3]),
        (17, 17, yellow[3]),
        (18, 17, cream[4]),
        (19, 17, yellow[2]),
        (18, 18, yellow[3]),
        # Foreshortened horizontal floor medallion
        (21, 23, yellow[4]),
        (22, 23, yellow[4]),
        (23, 23, yellow[3]),
        (19, 24, yellow[4]),
        (20, 24, cream[5]),
        (21, 24, teal[3]),
        (22, 24, teal[2]),
        (23, 24, cream[4]),
        (24, 24, yellow[3]),
        (21, 25, yellow[4]),
        (22, 25, yellow[3]),
        (23, 25, yellow[3]),
    ]
    for mx, my, mc in medallions:
        put(img, mx, my, mc)

    # 8. Fringe tassels brushing the floor along the front edge (y=29..30)
    for tx in range(16, 30):
        if tx % 2 == 0:
            put(img, tx, 29, cream[6] if tx <= 22 else cream[5])
            put(img, tx + 1, 30, cream[4] if tx <= 22 else cream[3])
        else:
            put(img, tx, 29, cream[0])
            put(img, tx + 1, 30, asphalt[1])

    return img


def draw_cloud_sole_clogs(pal):
    """Draw 32x16 pair of broad blue wooden clogs in 3/4 side-angled perspective
    (facing right, staggered pair), with dark oval foot openings on top, smooth
    plain blue wooden tops, upturned clog toes, and puffy scalloped white cloud soles.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    blue = pal["blue"]
    darkwood = pal["darkwood"]
    wood = pal["wood"]
    white = pal["white"]
    coolwhite = pal["coolwhite"]
    pavement = pal["pavement"]

    # ------------------------------------------------------------------
    # 1. Back clog (further from camera, shifted up-left: x=1..22, y=0..11)
    # ------------------------------------------------------------------
    back_rows = {
        0: [
            (20, blue[0]), (21, blue[0]),
        ],
        1: [
            (3, blue[0]), (4, blue[0]), (5, blue[0]), (6, blue[0]),
            (7, blue[0]), (8, blue[0]), (9, blue[0]),
            (19, blue[0]), (20, blue[5]), (21, blue[4]), (22, blue[0]),
        ],
        2: [
            (2, blue[0]), (3, blue[4]),
            (4, darkwood[0]), (5, darkwood[0]), (6, darkwood[1]), (7, wood[2]), (8, darkwood[0]),
            (9, blue[3]),
            (10, blue[0]), (11, blue[0]), (12, blue[0]), (13, blue[0]),
            (14, blue[0]), (15, blue[0]), (16, blue[0]), (17, blue[0]), (18, blue[0]),
            (19, blue[4]), (20, blue[3]), (21, blue[2]), (22, blue[0]),
        ],
        3: [
            (2, blue[0]), (3, blue[3]),
            (4, darkwood[0]), (5, darkwood[1]), (6, wood[2]), (7, wood[3]), (8, wood[2]), (9, darkwood[0]),
            (10, blue[4]), (11, blue[4]), (12, blue[4]), (13, blue[3]),
            (14, blue[3]), (15, blue[3]), (16, blue[3]), (17, blue[3]),
            (18, blue[4]), (19, blue[3]), (20, blue[2]), (21, blue[1]), (22, blue[0]),
        ],
        4: [
            (2, blue[0]), (3, blue[2]), (4, blue[3]),
            (5, blue[4]), (6, blue[4]), (7, blue[3]), (8, blue[3]), (9, blue[3]),
            (10, blue[3]), (11, blue[3]), (12, blue[3]), (13, blue[2]),
            (14, blue[2]), (15, blue[2]), (16, blue[2]), (17, blue[2]),
            (18, blue[2]), (19, blue[2]), (20, blue[1]), (21, blue[0]),
        ],
        5: [
            (2, blue[0]), (3, blue[2]), (4, blue[2]), (5, blue[2]),
            (6, blue[2]), (7, blue[2]), (8, blue[1]), (9, blue[1]), (10, blue[1]),
            (18, blue[1]), (19, blue[1]), (20, blue[0]),
        ],
        # Puffy scalloped white cloud sole visible under back clog heel & arch (x=1..9)
        6: [
            (1, coolwhite[0]), (2, white[6]), (3, white[5]), (4, white[4]),
            (5, blue[1]), (6, blue[0]),
            (7, white[6]), (8, white[5]), (9, white[4]),
        ],
        7: [
            (1, coolwhite[0]), (2, white[6]), (3, white[5]), (4, coolwhite[3]),
            (5, coolwhite[2]),
            (6, white[5]), (7, white[4]), (8, coolwhite[3]), (9, coolwhite[2]),
        ],
        8: [
            (1, coolwhite[0]), (2, coolwhite[3]), (3, coolwhite[2]), (4, coolwhite[1]),
            (5, coolwhite[1]),
            (6, white[4]), (7, coolwhite[3]), (8, coolwhite[2]), (9, coolwhite[1]),
        ],
        9: [
            (2, coolwhite[0]), (3, coolwhite[0]), (4, coolwhite[0]),
            (5, pavement[1]),
            (6, coolwhite[2]), (7, coolwhite[1]), (8, coolwhite[1]), (9, coolwhite[0]),
        ],
        10: [
            (2, pavement[2]), (3, pavement[1]), (4, pavement[1]), (5, pavement[1]),
            (6, coolwhite[0]), (7, coolwhite[0]), (8, coolwhite[0]),
        ],
        11: [
            (6, pavement[1]), (7, pavement[1]), (8, pavement[1]),
        ],
    }

    for y, pixels in back_rows.items():
        for x, c in pixels:
            put(img, x, y, c)

    # ------------------------------------------------------------------
    # 2. Front clog (closer to camera, shifted down-right: x=9..30, y=4..15)
    # ------------------------------------------------------------------
    front_rows = {
        4: [
            (28, blue[0]), (29, blue[0]),
        ],
        5: [
            (11, blue[0]), (12, blue[0]), (13, blue[0]), (14, blue[0]),
            (15, blue[0]), (16, blue[0]), (17, blue[0]),
            (27, blue[0]), (28, blue[5]), (29, blue[4]), (30, blue[0]),
        ],
        6: [
            (10, blue[0]), (11, blue[5]),
            (12, darkwood[0]), (13, darkwood[0]), (14, darkwood[1]), (15, wood[2]), (16, darkwood[0]),
            (17, blue[4]),
            (18, blue[0]), (19, blue[0]), (20, blue[0]), (21, blue[0]),
            (22, blue[0]), (23, blue[0]), (24, blue[0]), (25, blue[0]), (26, blue[0]),
            (27, blue[5]), (28, blue[4]), (29, blue[3]), (30, blue[0]),
        ],
        7: [
            (10, blue[0]), (11, blue[4]),
            (12, darkwood[0]), (13, darkwood[0]), (14, darkwood[1]),
            (15, wood[2]), (16, wood[3]), (17, darkwood[0]),
            # Broad plain 3/4 top surface of blue wooden vamp
            (18, blue[5]), (19, blue[5]), (20, blue[4]), (21, blue[4]),
            (22, blue[4]), (23, blue[4]), (24, blue[3]), (25, blue[4]),
            (26, blue[5]), (27, blue[4]), (28, blue[3]), (29, blue[2]), (30, blue[0]),
        ],
        8: [
            (10, blue[0]), (11, blue[3]), (12, blue[4]),
            # Top-lit collar lip wrapping around front of dark foot opening
            (13, blue[5]), (14, blue[5]), (15, blue[4]), (16, blue[4]), (17, blue[4]),
            (18, blue[4]), (19, blue[4]), (20, blue[3]), (21, blue[3]),
            (22, blue[3]), (23, blue[3]), (24, blue[3]), (25, blue[2]),
            (26, blue[3]), (27, blue[2]), (28, blue[1]), (29, blue[0]),
        ],
        9: [
            (10, blue[0]),
            (11, blue[2]), (12, blue[3]), (13, blue[3]), (14, blue[3]),
            (15, blue[2]), (16, blue[2]), (17, blue[2]), (18, blue[2]),
            (19, blue[2]), (20, blue[2]), (21, blue[2]), (22, blue[1]),
            (23, blue[1]), (24, blue[1]), (25, blue[1]), (26, blue[1]), (27, blue[0]),
            # Front cloud puff #4 rising under the upturned toe
            (28, white[5]), (29, coolwhite[2]), (30, coolwhite[0]),
        ],
        10: [
            # Billowy upper cloud puffs cushioning the wooden clog base
            (9, coolwhite[0]), (10, white[6]), (11, white[6]), (12, white[5]),
            (13, blue[1]), (14, blue[0]),
            (15, white[6]), (16, white[6]), (17, white[5]),
            (18, blue[1]), (19, blue[0]),
            (20, white[6]), (21, white[6]), (22, white[5]), (23, white[4]),
            (24, blue[0]), (25, coolwhite[2]),
            (26, white[6]), (27, white[5]), (28, white[4]), (29, coolwhite[2]), (30, coolwhite[0]),
        ],
        11: [
            # Full fluffy cloud sole body with soft dimple creases between 4 lobes
            (9, coolwhite[0]),
            (10, white[6]), (11, white[5]), (12, white[5]), (13, coolwhite[3]),
            (14, coolwhite[2]),
            (15, white[6]), (16, white[5]), (17, white[5]), (18, coolwhite[3]),
            (19, coolwhite[2]),
            (20, white[6]), (21, white[5]), (22, white[5]), (23, white[4]), (24, coolwhite[3]),
            (25, coolwhite[1]),
            (26, white[5]), (27, white[4]), (28, coolwhite[2]), (29, coolwhite[1]),
            (30, coolwhite[0]),
        ],
        12: [
            (9, coolwhite[0]),
            (10, white[4]), (11, coolwhite[3]), (12, coolwhite[2]), (13, coolwhite[1]),
            (14, coolwhite[1]),
            (15, white[5]), (16, white[4]), (17, coolwhite[3]), (18, coolwhite[2]),
            (19, coolwhite[1]),
            (20, white[5]), (21, white[4]), (22, coolwhite[3]), (23, coolwhite[2]), (24, coolwhite[1]),
            (25, coolwhite[0]),
            (26, coolwhite[0]), (27, coolwhite[0]), (28, coolwhite[0]), (29, pavement[2]),
        ],
        13: [
            (10, coolwhite[0]), (11, coolwhite[0]), (12, coolwhite[0]), (13, coolwhite[0]),
            (14, pavement[1]),
            (15, coolwhite[2]), (16, coolwhite[2]), (17, coolwhite[1]), (18, coolwhite[1]),
            (19, coolwhite[0]),
            (20, coolwhite[2]), (21, coolwhite[2]), (22, coolwhite[1]), (23, coolwhite[1]), (24, coolwhite[0]),
            (25, pavement[1]), (26, pavement[1]), (27, pavement[2]), (28, pavement[2]),
        ],
        14: [
            (10, pavement[2]), (11, pavement[1]), (12, pavement[1]), (13, pavement[1]), (14, pavement[1]),
            (15, coolwhite[0]), (16, coolwhite[0]), (17, coolwhite[0]), (18, coolwhite[0]),
            (19, pavement[1]),
            (20, coolwhite[0]), (21, coolwhite[0]), (22, coolwhite[0]), (23, coolwhite[0]),
            (24, pavement[1]), (25, pavement[2]), (26, pavement[2]),
        ],
        15: [
            (15, pavement[1]), (16, pavement[1]), (17, pavement[1]), (18, pavement[1]),
            (19, pavement[2]),
            (20, pavement[1]), (21, pavement[1]), (22, pavement[1]), (23, pavement[1]),
        ],
    }

    for y, pixels in front_rows.items():
        for x, c in pixels:
            put(img, x, y, c)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    pal, allowed_rgb = build_palette()

    sprites = [
        ("fa-unrolling-carpet-hamper", (32, 32), draw_unrolling_carpet_hamper(pal)),
        ("fa-cloud-sole-clogs", (32, 16), draw_cloud_sole_clogs(pal)),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, allowed_rgb)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()