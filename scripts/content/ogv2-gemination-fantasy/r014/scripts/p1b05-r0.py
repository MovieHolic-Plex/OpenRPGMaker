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
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    w, h = img.size
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                img.putpixel((x, y), col)


def draw_seedpod_maracas():
    """48x32: Five plump golden seedpods of descending length across two mossy twig rails."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    moss = PAL["moss"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    asphalt = PAL["asphalt"]

    def back_rail_y(x):
        return int(round(6.2 + (x - 1) * 5.6 / 45.0))

    def front_rail_y(x):
        if x <= 3:
            return 20
        if 20 <= x <= 27:
            return 20
        return 19

    # 1. Soft opaque contact shadows under both rails and overhanging pod tips
    for x in range(2, 46):
        by = back_rail_y(x)
        put(img, x, by + 4, asphalt[0])
        if 4 <= x <= 43:
            put(img, x, by + 5, asphalt[1])

        fy = front_rail_y(x)
        put(img, x, fy + 4, asphalt[0])
        if 3 <= x <= 44:
            put(img, x, fy + 5, asphalt[1])

    pods = [
        (5, 2, 29),   # Pod 0: longest (28 px)
        (13, 4, 28),  # Pod 1: (25 px)
        (21, 6, 27),  # Pod 2: (22 px)
        (29, 8, 26),  # Pod 3: (19 px)
        (37, 10, 25), # Pod 4: shortest (16 px)
    ]

    for x0, _, y_bot in pods:
        for dx in range(1, 5):
            put(img, x0 + dx, y_bot + 1, asphalt[0])
        for dx in range(2, 4):
            if y_bot + 2 < 32:
                put(img, x0 + dx, y_bot + 2, asphalt[1])

    # 2. Draw back and front mossy twig rails (4 px high: top plane + front bark face)
    moss_spans_back = {(2, 4), (11, 12), (19, 20), (27, 28), (35, 36), (43, 45)}
    moss_spans_front = {(1, 4), (11, 12), (19, 20), (27, 28), (35, 36), (43, 45)}

    def in_spans(x, spans):
        return any(a <= x <= b for a, b in spans)

    for is_front, rail_fn, m_spans in (
        (False, back_rail_y, moss_spans_back),
        (True, front_rail_y, moss_spans_front),
    ):
        for x in range(1, 47):
            ry = rail_fn(x)
            if x in (1, 46):
                # Rounded twig ends
                put(img, x, ry + 1, wood[0])
                put(img, x, ry + 2, wood[0])
                continue
            has_moss = in_spans(x, m_spans)
            if has_moss:
                put(img, x, ry, moss[0])
                put(img, x, ry + 1, moss[5] if (x + int(is_front)) % 2 == 0 else moss[4])
                put(img, x, ry + 2, moss[3] if x % 2 == 0 else moss[2])
                put(img, x, ry + 3, moss[0] if x % 3 == 0 else wood[0])
                # Extra lush moss tuft rising 1 px on visible gaps/ends
                if x in (3, 11, 20, 27, 36, 44):
                    put(img, x, ry - 1, moss[0])
                    put(img, x, ry, moss[4])
            else:
                put(img, x, ry, wood[0])
                put(img, x, ry + 1, wood[5] if x % 3 != 0 else wood[4])
                put(img, x, ry + 2, wood[3] if x % 2 == 0 else wood[2])
                put(img, x, ry + 3, wood[0])

        # Cast shadows from pods onto rails (1 px right of each pod)
        for x0, _, _ in pods:
            sx = x0 + 6
            if sx < 46:
                ry = rail_fn(sx)
                put(img, sx, ry + 1, moss[1] if in_spans(sx, m_spans) else wood[1])
                put(img, sx, ry + 2, moss[0] if in_spans(sx, m_spans) else wood[0])

    # Small gnarly twig knot details at rail ends
    put(img, 2, back_rail_y(2) - 1, wood[0])
    put(img, 45, front_rail_y(45) + 3, wood[0])

    # 3. Draw five plump golden seedpods (6 px wide: x0..x0+5)
    for idx, (x0, y_top, y_bot) in enumerate(pods):
        length = y_bot - y_top + 1
        y_front_crest = y_bot - 3  # Top plane above this, rounded overhanging front tip below

        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot:
                # 2 px rounded cap outline
                put(img, x0 + 2, y, yellow[0])
                put(img, x0 + 3, y, yellow[0])
            elif y == y_top + 1:
                # 4 px back taper
                put(img, x0 + 1, y, yellow[0])
                put(img, x0 + 2, y, yellow[4])
                put(img, x0 + 3, y, yellow[3])
                put(img, x0 + 4, y, yellow[0])
            elif y == y_bot - 1:
                # 4 px rounded overhanging front tip underside
                put(img, x0 + 1, y, yellow[0])
                put(img, x0 + 2, y, yellow[2])
                put(img, x0 + 3, y, yellow[1])
                put(img, x0 + 4, y, yellow[0])
            elif y == y_bot - 2:
                # 6 px lower front face of overhanging rounded tip
                put(img, x0, y, yellow[0])
                put(img, x0 + 1, y, yellow[3])
                put(img, x0 + 2, y, yellow[3])
                put(img, x0 + 3, y, yellow[2])
                put(img, x0 + 4, y, yellow[1])
                put(img, x0 + 5, y, yellow[0])
            elif y == y_front_crest:
                # 6 px bright crest rounding down over the front rail
                put(img, x0, y, yellow[0])
                put(img, x0 + 1, y, yellow[4])
                put(img, x0 + 2, y, yellow[5])
                put(img, x0 + 3, y, yellow[4])
                put(img, x0 + 4, y, yellow[2])
                put(img, x0 + 5, y, yellow[0])
            else:
                # Plump 6 px top plane of seedpod
                put(img, x0, y, yellow[0])
                if y == y_top + 2:
                    put(img, x0 + 1, y, yellow[5])
                    put(img, x0 + 2, y, yellow[5])
                    put(img, x0 + 3, y, yellow[4])
                    put(img, x0 + 4, y, yellow[3])
                else:
                    put(img, x0 + 1, y, yellow[5] if y < y_front_crest - 2 else yellow[4])
                    put(img, x0 + 2, y, yellow[4])
                    put(img, x0 + 3, y, yellow[3])
                    put(img, x0 + 4, y, orange[3] if y > y_top + length // 2 else yellow[2])
                put(img, x0 + 5, y, yellow[0])

        # Carve dark longitudinal sound slit along top plane of each pod
        slit_len = max(5, length - 11)
        slit_y0 = y_top + 4
        slit_y1 = slit_y0 + slit_len - 1
        slit_mid = (slit_y0 + slit_y1) // 2

        for sy in range(slit_y0, slit_y1 + 1):
            if sy == slit_y0 or sy == slit_y1:
                put(img, x0 + 2, sy, yellow[0])
                put(img, x0 + 3, sy, yellow[4])
            elif abs(sy - slit_mid) <= 1:
                # Slightly wider 2 px resonant opening at slit center
                put(img, x0 + 2, sy, darkwood[0])
                put(img, x0 + 3, sy, darkwood[0])
                put(img, x0 + 4, sy, yellow[4])  # Catch-light on right lip
            else:
                put(img, x0 + 2, sy, darkwood[0])
                put(img, x0 + 3, sy, yellow[5])  # Bright inner bevel catch-light

    return img


def draw_thimble_washtub():
    """32x32: Upturned silver thimble with blue water, broad pink petal cloth, and rows of dimples."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    blue = PAL["blue"]
    glass = PAL["glass"]
    pink = PAL["pink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow on ground
    fill_ellipse(img, 16.0, 28.0, 9.8, 2.6, asphalt[1])
    fill_ellipse(img, 16.0, 28.0, 8.2, 1.8, asphalt[0])

    # 2. Upturned thimble silver frustum body (y = 9..28)
    def in_body(x, y):
        if y < 9 or y > 28:
            return False
        if y <= 25:
            hw = 10.3 - 2.1 * ((y - 9.0) / 16.0)
            return abs(x - 16.0) <= hw
        return ((x - 16.0) / 8.3) ** 2 + ((y - 25.0) / 3.2) ** 2 <= 1.0

    body_idx = {}
    for y in range(9, 29):
        hw = 10.3 - 2.1 * (min(16.0, max(0.0, y - 9.0)) / 16.0)
        for x in range(32):
            if not in_body(x, y):
                continue
            is_edge = (
                not in_body(x - 1, y)
                or not in_body(x + 1, y)
                or not in_body(x, y + 1)
                or not in_body(x, y - 1)
            )
            if is_edge and y >= 12:
                put(img, x, y, steel[0])
                body_idx[(x, y)] = 0
                continue

            u = (x - 16.0) / hw
            if u < -0.74:
                s = 3
            elif u < -0.45:
                s = 5
            elif u < -0.14:
                s = 6
            elif u < 0.22:
                s = 4
            elif u < 0.56:
                s = 3
            elif u < 0.80:
                s = 2
            else:
                s = 1

            # Under-rim shadow collar and smooth bottom dome base ring
            rim_front_y = 9.0 + 4.8 * math.sqrt(max(0.0, 1.0 - ((x - 16.0) / 11.4) ** 2))
            if y <= rim_front_y + 1.4:
                s = max(1, s - 2)
            elif not in_body(x, y + 2):
                s = max(1, s - 1)

            put(img, x, y, steel[s])
            body_idx[(x, y)] = s

    # 3. Curved 3/4 rows of sunken dimples down the front face
    for row_base in (14, 18, 22):
        for dx in (-7, -4, -1, 2, 5):
            x0 = 16 + dx
            sag = int(round(2.2 * math.sqrt(max(0.0, 1.0 - ((dx + 0.5) / 10.0) ** 2))))
            y0 = row_base + sag
            coords = [(x0, y0), (x0 + 1, y0), (x0, y0 + 1), (x0 + 1, y0 + 1)]
            if all(body_idx.get(c, 0) > 0 for c in coords):
                b = body_idx[(x0, y0)]
                # Concave pit under top-left light: dark upper-left, bright lower-right catch-light
                put(img, x0, y0, steel[max(1, b - 3)])
                put(img, x0 + 1, y0, steel[max(1, b - 2)])
                put(img, x0, y0 + 1, steel[max(1, b - 2)])
                put(img, x0 + 1, y0 + 1, steel[min(6, b + 1)])

    # 4. Rolled open top rim & pool of blue water (top plane ~42% of height)
    def in_outer_rim(x, y):
        return ((x - 16.0) / 11.5) ** 2 + ((y - 9.0) / 4.8) ** 2 <= 1.0

    def in_inner_rim(x, y):
        return ((x - 16.0) / 9.4) ** 2 + ((y - 9.0) / 3.3) ** 2 <= 1.0

    for y in range(3, 16):
        for x in range(3, 29):
            if not in_outer_rim(x, y):
                continue
            if not in_inner_rim(x, y):
                edge = (
                    not in_outer_rim(x - 1, y)
                    or not in_outer_rim(x + 1, y)
                    or not in_outer_rim(x, y - 1)
                    or not in_outer_rim(x, y + 1)
                )
                if edge:
                    put(img, x, y, steel[0])
                else:
                    # Lit top-left and front-left rolled silver rim
                    if x < 16 and y <= 11:
                        put(img, x, y, steel[6])
                    elif x < 21 and y >= 11:
                        put(img, x, y, steel[5])
                    elif x < 22:
                        put(img, x, y, steel[4])
                    else:
                        put(img, x, y, steel[3])
            else:
                # Inside open tub cavity: 1 px silver back wall above water surface
                if not in_inner_rim(x, y - 1):
                    put(img, x, y, steel[2] if x < 16 else steel[4])
                else:
                    # Blue water with depth shading and meniscus
                    wy = (y - 9.2) / 3.0
                    wx = (x - 16.0) / 9.2
                    if not in_inner_rim(x, y - 2) and y <= 7:
                        put(img, x, y, blue[1] if wx < 0 else blue[2])
                    elif wy < -0.15:
                        put(img, x, y, blue[2] if wx < -0.2 else blue[3])
                    elif wy < 0.45:
                        put(img, x, y, blue[3] if wx < -0.3 else blue[4])
                    else:
                        put(img, x, y, blue[5] if abs(wx) < 0.65 else blue[4])

    # Crisp water ripples and specular sparkle
    for rx in range(13, 18):
        put(img, rx, 8, blue[5])
    put(img, 15, 8, glass[6])
    put(img, 16, 8, glass[6])
    for rx in range(18, 23):
        put(img, rx, 10, blue[5])
    put(img, 20, 10, glass[6])

    # 5. Broad pink petal cloth folded over the front-left open rim (x = 4..12, y = 8..21)
    # Cast shadow onto silver body & rim first
    for sy in range(13, 21):
        if body_idx.get((13, sy), 0) > 0:
            put(img, 13, sy, steel[1])
    for sx in range(6, 13):
        for sy in (21, 22):
            if body_idx.get((sx, sy), 0) > 0:
                put(img, sx, sy, steel[1])

    cloth_mask = set()
    # Submerged/tucked inner tail dipping into water over rim
    for y in range(8, 11):
        for x in range(8, 13):
            if y == 8 and x in (8, 12):
                continue
            cloth_mask.add((x, y))
    # Top arch folded broadly over the silver rolled rim
    for y in range(10, 14):
        x_start = 5 if y >= 11 else 6
        for x in range(x_start, 13):
            cloth_mask.add((x, y))
    # Front hanging broad rose-petal flap with notched bilobed bottom edge
    for y in range(14, 22):
        for x in range(4, 13):
            if y == 14 and x == 4:
                continue
            if y == 20 and x in (4, 8, 12):
                continue
            if y == 21 and x not in (6, 7, 10):
                continue
            cloth_mask.add((x, y))

    for (x, y) in cloth_mask:
        is_outline = (
            (x - 1, y) not in cloth_mask
            or (x + 1, y) not in cloth_mask
            or (x, y - 1) not in cloth_mask
            or (x, y + 1) not in cloth_mask
        )
        if is_outline:
            put(img, x, y, pink[0])
        elif y <= 9:
            # Inner tail dipping toward water
            put(img, x, y, pink[2] if x >= 10 else pink[3])
        elif y <= 12:
            # Bright top fold crest over rim
            put(img, x, y, pink[5] if x <= 9 else pink[4])
        else:
            # Front hanging petal with soft central fold crease at x = 8
            if x == 8:
                put(img, x, y, pink[2] if y >= 16 else pink[3])
            elif x < 8:
                put(img, x, y, pink[5] if y <= 15 else pink[4])
            else:
                put(img, x, y, pink[4] if (y <= 15 and x == 9) else (pink[3] if x <= 10 else pink[2]))

    return img


def draw_dandelion_puff():
    """32x48: Oversized white dandelion puff on stout pale-green stem, golden seed bed wedge, two notched leaves."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    white = PAL["white"]
    moss = PAL["moss"]
    foliage = PAL["foliage"]
    yellow = PAL["yellow"]
    straw = PAL["straw"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under spread leaves and stem base
    fill_ellipse(img, 10.5, 42.0, 8.2, 2.6, asphalt[1])
    fill_ellipse(img, 21.0, 42.0, 8.2, 2.6, asphalt[1])
    fill_ellipse(img, 16.0, 42.0, 11.0, 2.2, asphalt[0])

    # 2. Two notched ("lion-tooth") dandelion leaves spread left and right across the ground
    left_leaf_cols = {
        1: (38, 39),
        2: (37, 40),
        3: (36, 41),
        4: (35, 42),
        5: (36, 41),
        6: (37, 40),   # Deep V-notch 1
        7: (35, 41),
        8: (34, 43),   # Pointed backward tooth lobe
        9: (35, 42),
        10: (36, 41),
        11: (37, 41),  # Deep V-notch 2
        12: (36, 42),
        13: (35, 43),  # Inner tooth lobe
        14: (37, 42),
        15: (38, 41),
    }

    right_leaf_cols = {
        16: (38, 41),
        17: (37, 42),
        18: (35, 43),  # Inner tooth lobe
        19: (36, 42),
        20: (38, 41),  # Deep V-notch 1
        21: (36, 42),
        22: (35, 42),
        23: (34, 43),  # Pointed backward tooth lobe
        24: (36, 42),
        25: (38, 41),  # Deep V-notch 2
        26: (37, 42),
        27: (36, 42),  # Spear tip lobe
        28: (37, 41),
        29: (38, 41),
        30: (39, 40),
    }

    def paint_leaf(col_spans, is_left):
        mask = set()
        for x, (y0, y1) in col_spans.items():
            for y in range(y0, y1 + 1):
                mask.add((x, y))
        for (x, y) in mask:
            edge = (
                (x - 1, y) not in mask
                or (x + 1, y) not in mask
                or (x, y - 1) not in mask
                or (x, y + 1) not in mask
            )
            y0, y1 = col_spans[x]
            mid_y = (y0 + y1) // 2
            if edge:
                put(img, x, y, foliage[0])
            elif y == mid_y:
                # Pale central midrib vein
                put(img, x, y, foliage[6] if is_left else foliage[5])
            elif y < mid_y:
                put(img, x, y, foliage[5] if is_left else foliage[4])
            else:
                put(img, x, y, foliage[3] if (is_left and y < y1 - 1) else foliage[2])

    paint_leaf(left_leaf_cols, True)
    paint_leaf(right_leaf_cols, False)

    # 3. Stout pale-green stem (x = 13..18, y = 25..41)
    for y in range(25, 42):
        if y == 41:
            for x in range(14, 18):
                put(img, x, y, moss[0])
            continue
        under_puff_shadow = y <= 28
        put(img, 13, y, moss[0])
        put(img, 14, y, moss[2] if under_puff_shadow else moss[4])
        put(img, 15, y, moss[3] if under_puff_shadow else moss[5])
        put(img, 16, y, moss[2] if y <= 29 else moss[4])
        put(img, 17, y, moss[1] if y <= 30 else moss[2])
        put(img, 18, y, moss[0])

    # 4. Oversized white dandelion puff (x = 2..29, y = 2..28) with missing wedge on front-right
    cx, cy = 15.5, 15.0
    tuft_bumps = []
    for k in range(16):
        ang = k * (2.0 * math.pi / 16.0)
        tuft_bumps.append((cx + 10.2 * math.cos(ang), cy + 10.2 * math.sin(ang), 3.1))

    def in_full_puff(x, y):
        if math.hypot(x - cx, y - cy) <= 11.7:
            return True
        for bx, by, br in tuft_bumps:
            if math.hypot(x - bx, y - by) <= br:
                return True
        return False

    # Carve front-right pie wedge exposing the interior golden seed bed around (17, 16)
    def in_missing_wedge(x, y):
        dx = x - 15.0
        dy = y - 16.0
        if dx <= 0 and abs(dy) > 2:
            return False
        ang = math.degrees(math.atan2(dy, dx))
        r = math.hypot(dx, dy)
        # Outer wedge cutout (-20 deg to +48 deg) indents the right-front puff silhouette
        if -20.0 <= ang <= 48.0 and r >= 2.2:
            return True
        return False

    puff_mask = set()
    for y in range(1, 30):
        for x in range(1, 31):
            if in_full_puff(x, y) and not in_missing_wedge(x, y):
                puff_mask.add((x, y))

    puff_shade = {}
    for (x, y) in puff_mask:
        edge = (
            (x - 1, y) not in puff_mask
            or (x + 1, y) not in puff_mask
            or (x, y - 1) not in puff_mask
            or (x, y + 1) not in puff_mask
        )
        if edge:
            put(img, x, y, white[0])
            puff_shade[(x, y)] = 0
            continue

        d_light = math.hypot(x - 10.5, y - 9.0)
        if d_light < 5.2:
            s = 6
        elif d_light < 9.0:
            s = 5
        elif d_light < 12.8:
            s = 4
        elif d_light < 16.2:
            s = 3
        elif d_light < 19.5:
            s = 2
        else:
            s = 1
        put(img, x, y, white[s])
        puff_shade[(x, y)] = s

    # Fluffy pappus floret dimples & star highlights across intact puff surface
    tuft_seeds = [
        (8, 6), (13, 5), (19, 6), (6, 10), (11, 10), (16, 9), (22, 9),
        (5, 15), (10, 15), (7, 20), (12, 20), (11, 24), (16, 24),
    ]
    for tx, ty in tuft_seeds:
        s = puff_shade.get((tx, ty), 0)
        if s >= 2:
            put(img, tx, ty, white[max(1, s - 2)])
        s_hi = puff_shade.get((tx - 1, ty - 1), 0)
        if s_hi >= 1:
            put(img, tx - 1, ty - 1, white[min(6, s_hi + 1)])

    # 5. Recessed inner wedge cross-section walls & radiating pappus stalks
    # Dark interior pocket behind/around the exposed golden seed bed
    for y in range(12, 22):
        for x in range(14, 24):
            if in_full_puff(x, y) and (x - 16.5) ** 2 / 36.0 + (y - 16.5) ** 2 / 22.0 <= 1.0:
                if (x, y) not in puff_mask:
                    if x <= 21 and 12 <= y <= 21:
                        put(img, x, y, white[0])

    # Radiating pappus stalks along upper and lower cut cliff walls of the wedge
    stalk_rays = [
        [(18, 13), (20, 12), (22, 11), (24, 11)],
        [(19, 14), (21, 13), (23, 13)],
        [(16, 19), (17, 21), (19, 23), (20, 24)],
        [(18, 19), (19, 20), (21, 22)],
    ]
    for ray in stalk_rays:
        for i, (rx, ry) in enumerate(ray):
            put(img, rx, ry, straw[3] if i == 0 else (white[3] if i == 1 else white[5]))

    # 6. Plump exposed golden seed bed dome inside the wedge (centered around x=16.5, y=16.2)
    bed_mask = set()
    for y in range(13, 20):
        for x in range(13, 21):
            if ((x - 16.6) / 3.6) ** 2 + ((y - 16.2) / 3.1) ** 2 <= 1.0:
                bed_mask.add((x, y))

    for (x, y) in bed_mask:
        edge = (
            (x - 1, y) not in bed_mask
            or (x + 1, y) not in bed_mask
            or (x, y - 1) not in bed_mask
            or (x, y + 1) not in bed_mask
        )
        if edge:
            put(img, x, y, yellow[0])
        else:
            dl = math.hypot(x - 15.2, y - 14.8)
            if dl < 1.6:
                put(img, x, y, yellow[5])
            elif dl < 2.8:
                put(img, x, y, yellow[4])
            elif dl < 4.0:
                put(img, x, y, yellow[3])
            else:
                put(img, x, y, yellow[2])

    # Seed-socket pores on the golden seed bed dome
    for px_x, px_y, col in [
        (15, 15, yellow[2]),
        (17, 15, yellow[1]),
        (16, 17, yellow[1]),
        (18, 17, yellow[1]),
        (16, 16, yellow[5]),
        (18, 16, yellow[4]),
    ]:
        if (px_x, px_y) in bed_mask:
            put(img, px_x, px_y, col)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-seedpod-maracas", (48, 32), draw_seedpod_maracas()),
        ("fa-thimble-washtub", (32, 32), draw_thimble_washtub()),
        ("fa-dandelion-puff", (32, 48), draw_dandelion_puff()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()