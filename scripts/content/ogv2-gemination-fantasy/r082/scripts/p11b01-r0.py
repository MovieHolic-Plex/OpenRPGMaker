import math
import os
import sys
from PIL import Image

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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    hex_to_rgba(c)[:3]
    for ramp in PALETTE.values()
    for c in ramp
}


def pset(img: Image.Image, x: int, y: int, hex_color: str) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def pclear(img: Image.Image, x: int, y: int) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (0, 0, 0, 0))


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_hooded_ember_pan() -> Image.Image:
    """32x32: Open, low, wide shallow iron pan full of glowing orange embers,
    with a half-round hinged iron hood raised over the left side, stubby feet,
    and a long forged-iron handle extending to the right."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    kuro = PALETTE["kuro"]
    steel = PALETTE["steel"]
    asphalt = PALETTE["asphalt"]
    cha = PALETTE["cha"]
    red = PALETTE["red"]
    orange = PALETTE["orange"]
    yellow = PALETTE["yellow"]

    # 1. Opaque ground contact shadow beneath the low wide pan and feet
    for y in range(25, 30):
        for x in range(3, 22):
            d = ((x - 12.0) / 9.4) ** 2 + ((y - 27.3) / 2.2) ** 2
            if d <= 1.0:
                pset(img, x, y, asphalt[0] if d <= 0.55 else asphalt[1])

    # 2. Long forged-iron skillet handle extending out to the right (x=21..30)
    handle_cols = {
        21: [(16, kuro[0]), (17, kuro[4]), (18, kuro[3]), (19, kuro[2]), (20, kuro[1]), (21, kuro[0])],
        22: [(16, kuro[0]), (17, steel[5]), (18, kuro[3]), (19, kuro[2]), (20, kuro[0])],
        23: [(16, kuro[0]), (17, kuro[5]), (18, kuro[3]), (19, kuro[1]), (20, kuro[0])],
        24: [(16, kuro[0]), (17, kuro[5]), (18, kuro[3]), (19, kuro[0])],
        25: [(16, kuro[0]), (17, kuro[5]), (18, kuro[3]), (19, kuro[0])],
        26: [(15, kuro[0]), (16, kuro[6]), (17, kuro[4]), (18, kuro[2]), (19, kuro[0])],
        27: [(15, kuro[0]), (16, kuro[5]), (17, kuro[4]), (18, kuro[2]), (19, kuro[0])],
        28: [(15, kuro[0]), (16, steel[5]), (17, kuro[0]), (18, kuro[3]), (19, kuro[0])],
        29: [(15, kuro[0]), (16, kuro[4]), (18, kuro[2]), (19, kuro[0])],  # hanging hole at (29, 17)
        30: [(15, kuro[0]), (16, kuro[3]), (17, kuro[2]), (18, kuro[0])],
    }
    for hx, col_pixels in handle_cols.items():
        for hy, col in col_pixels:
            pset(img, hx, hy, col)
    pclear(img, 29, 17)

    # 3. Shallow wide iron pan body (x=2..22, y=13..25)
    # Lower shallow front belly wall (3-4px tall below the rim)
    cx, cy_top, rx_top, ry_top = 12.0, 17.8, 10.1, 4.5
    cy_bot, rx_bot, ry_bot = 20.1, 9.4, 4.9

    pan_mask = set()
    for y in range(13, 26):
        for x in range(2, 23):
            d_top = ((x - cx) / rx_top) ** 2 + ((y - cy_top) / ry_top) ** 2
            d_bot = ((x - cx) / rx_bot) ** 2 + ((y - cy_bot) / ry_bot) ** 2
            if d_top <= 1.0 or (y >= 18 and d_bot <= 1.0):
                pan_mask.add((x, y))

    for (x, y) in pan_mask:
        is_edge = any(
            (x + dx, y + dy) not in pan_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            # Join smoothly into handle neck on right
            if x == 22 and 17 <= y <= 19:
                pset(img, x, y, kuro[3])
            else:
                pset(img, x, y, kuro[0])
        else:
            # Shallow outer pan wall shading (top-left light, right/bottom dark)
            if x <= 7:
                c = kuro[5] if y <= 22 else kuro[4]
            elif x <= 13:
                c = kuro[4] if y <= 22 else (kuro[3] if y == 23 else kuro[2])
            elif x <= 17:
                c = kuro[3] if y <= 22 else kuro[2]
            else:
                c = kuro[2] if y <= 22 else kuro[1]
            pset(img, x, y, c)

    # Subtle rivets along the shallow front pan belly
    pset(img, 9, 23, steel[4])
    pset(img, 10, 23, kuro[1])
    pset(img, 15, 23, kuro[5])
    pset(img, 16, 23, kuro[1])

    # Two stubby front iron feet protruding beneath the shallow pan
    left_foot = [
        (5, 25, kuro[0]), (6, 25, kuro[4]), (7, 25, kuro[3]), (8, 25, kuro[0]),
        (5, 26, kuro[0]), (6, 26, kuro[5]), (7, 26, kuro[3]), (8, 26, kuro[0]),
        (5, 27, kuro[0]), (6, 27, kuro[4]), (7, 27, kuro[2]), (8, 27, kuro[0]),
        (6, 28, kuro[0]), (7, 28, kuro[0]),
    ]
    right_foot = [
        (16, 25, kuro[0]), (17, 25, kuro[3]), (18, 25, kuro[2]), (19, 25, kuro[0]),
        (16, 26, kuro[0]), (17, 26, kuro[4]), (18, 26, kuro[2]), (19, 26, kuro[0]),
        (16, 27, kuro[0]), (17, 27, kuro[3]), (18, 27, kuro[1]), (19, 27, kuro[0]),
        (17, 28, kuro[0]), (18, 28, kuro[0]),
    ]
    for fx, fy, fc in left_foot + right_foot:
        pset(img, fx, fy, fc)

    # 4. Pan rolled rim and wide open bed of glowing orange embers
    for y in range(13, 23):
        for x in range(2, 23):
            d_top = math.sqrt(((x - cx) / rx_top) ** 2 + ((y - cy_top) / ry_top) ** 2)
            if 0.79 <= d_top <= 0.92:
                # Rolled iron rim top plane
                if y >= 18 and x <= 11:
                    pset(img, x, y, steel[5] if x <= 8 else kuro[5])
                elif y >= 18:
                    pset(img, x, y, kuro[4] if x <= 17 else kuro[3])
                else:
                    # Rear inner rim catches warm firelight
                    pset(img, x, y, cha[4] if y >= 15 else kuro[4])

    # Ember bed inside the open pan (rx=8.2, ry=3.5)
    for y in range(14, 22):
        for x in range(4, 21):
            d_emb = math.sqrt(((x - 12.1) / 8.2) ** 2 + ((y - 17.7) / 3.55) ** 2)
            if d_emb <= 1.0:
                if d_emb > 0.85:
                    pset(img, x, y, red[2] if (x + y) % 2 == 0 else orange[1])
                elif d_emb > 0.62:
                    pset(img, x, y, orange[2] if (x * 3 + y) % 3 == 0 else orange[3])
                else:
                    pset(img, x, y, orange[4])

    # Heaped glowing coal chunks, bright incandescent cores, and dark char flecks
    hot_coals = [
        # Bright orange/yellow glowing coal facets
        (6, 17, orange[4]), (7, 17, orange[5]), (8, 17, yellow[4]), (8, 18, yellow[5]),
        (7, 18, orange[4]), (9, 18, orange[5]), (10, 17, orange[5]), (11, 16, yellow[4]),
        (12, 16, yellow[5]), (13, 16, orange[5]), (12, 15, orange[4]), (14, 15, orange[3]),
        (15, 16, orange[5]), (16, 16, yellow[4]), (17, 17, orange[5]), (18, 17, orange[4]),
        (14, 18, yellow[5]), (15, 18, yellow[4]), (16, 19, orange[5]), (13, 19, orange[5]),
        (10, 19, yellow[4]), (11, 19, orange[5]), (9, 20, orange[3]), (12, 20, orange[4]),
        (15, 20, orange[3]), (17, 19, orange[3]), (19, 18, red[3]),
        # Deep red ember crevices
        (6, 19, red[3]), (8, 20, red[3]), (14, 20, red[3]), (18, 19, red[2]),
        (15, 15, red[3]), (17, 16, red[3]),
        # Small dark charred coal lumps contrasting atop incandescent cracks
        (9, 16, asphalt[1]), (10, 16, red[1]),
        (13, 17, asphalt[0]), (14, 17, red[1]),
        (11, 18, red[0]),
        (7, 19, asphalt[1]),
        (16, 18, asphalt[1]), (17, 18, red[1]),
    ]
    for ex, ey, ec in hot_coals:
        pset(img, ex, ey, ec)

    # 5. Half-round hinged iron hood raised open at ~65 deg over the left side
    # Outer quarter-sphere dome + open front arched rim + fire-lit concave underside
    hood_pixels = {}

    # Fill outer dome silhouette (x=2..13, y=4..16) above hinge line
    for y in range(4, 17):
        for x in range(2, 14):
            # Quarter-dome outer arc centered near (9.3, 11.4)
            d_dome = math.sqrt(((x - 9.2) / 7.5) ** 2 + ((y - 11.5) / 7.6) ** 2)
            # Hinge chord along left-back rim from (3, 16) to (13, 11.5)
            y_hinge = 16.3 - 0.46 * (x - 3.0)
            # Right cutoff of raised opening
            x_right_limit = 13.3 - 0.18 * max(0.0, (9.0 - y)) ** 2
            if d_dome <= 1.0 and y <= y_hinge and x <= x_right_limit:
                hood_pixels[(x, y)] = True

    # Arched front opening ridge curve separating outer convex shell from concave underside
    def front_arch_y(px: float) -> float:
        # Sweeps from (3, 16) up-right through (6, 10.6), (9, 7.6), (12, 7.2) to (13, 8.2)
        t = (px - 3.0) / 9.5
        return 16.0 - 13.8 * t + 5.2 * (t ** 2)

    for (x, y) in hood_pixels:
        is_outer_edge = any(
            (x + dx, y + dy) not in hood_pixels
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        ya = front_arch_y(x)

        if is_outer_edge:
            pset(img, x, y, kuro[0])
        elif y > ya + 0.8:
            # Concave inner underside of raised hood catching warm orange ember glow
            if y >= ya + 2.6:
                pset(img, x, y, orange[2] if x >= 8 else orange[1])
            elif y >= ya + 1.7:
                pset(img, x, y, cha[3] if x >= 7 else cha[2])
            else:
                pset(img, x, y, cha[1])
        elif abs(y - ya) <= 0.8:
            # Raised forged-iron front arch band
            if 6 <= x <= 10:
                pset(img, x, y, steel[5] if x % 2 == 1 else kuro[5])
            else:
                pset(img, x, y, kuro[4])
        else:
            # Top-left lit convex outer iron dome
            spec_dist = math.hypot(x - 5.5, y - 7.2)
            if spec_dist <= 1.6:
                pset(img, x, y, steel[5])
            elif spec_dist <= 3.0:
                pset(img, x, y, kuro[6] if y <= 8 else kuro[5])
            elif spec_dist <= 4.8:
                pset(img, x, y, kuro[4])
            else:
                pset(img, x, y, kuro[3] if x <= 10 else kuro[2])

    # Small iron lift-handle loop protruding on the upper-left back of the hinged hood
    lift_loop = [
        (3, 5, kuro[0]), (4, 4, kuro[0]), (5, 4, kuro[0]),
        (3, 6, kuro[0]), (4, 5, steel[5]),
    ]
    for lx, ly, lc in lift_loop:
        pset(img, lx, ly, lc)

    # Two sturdy steel hinge knuckles anchoring the raised hood to the left/back pan rim
    hinges = [
        # Front-left hinge knuckle
        (3, 16, kuro[0]), (4, 16, steel[5]), (5, 16, kuro[0]),
        (3, 17, kuro[0]), (4, 17, steel[3]), (5, 17, kuro[2]),
        # Rear hinge knuckle
        (11, 11, kuro[0]), (12, 11, steel[5]), (13, 11, kuro[0]),
        (11, 12, kuro[2]), (12, 12, steel[3]), (13, 12, kuro[0]),
    ]
    for hx, hy, hc in hinges:
        pset(img, hx, hy, hc)

    # Tiny rising glowing spark inside the dark hood hollow
    pset(img, 9, 11, orange[4])

    return img


def draw_crookneck_gourd_vine() -> Image.Image:
    """32x16: A green vine with big broad leaves lying on cloddy garden soil,
    with two bumpy yellow crookneck squashes hanging from it, their necks
    curved down toward the ground."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    soil = PALETTE["soil"]
    foliage = PALETTE["foliage"]
    moss = PALETTE["moss"]
    yellow = PALETTE["yellow"]

    # 1. Organic cloddy garden soil bed in 3/4 view (x=1..30, y=5..15)
    soil_spans = {
        5: [(7, 13), (17, 24)],
        6: [(4, 27)],
        7: [(3, 28)],
        8: [(2, 29)],
        9: [(1, 30)],
        10: [(1, 30)],
        11: [(1, 30)],
        12: [(1, 30)],
        13: [(2, 29)],
        14: [(4, 15), (17, 28)],
        15: [(9, 14), (18, 23)],
    }
    soil_mask = set()
    for sy, intervals in soil_spans.items():
        for x0, x1 in intervals:
            for sx in range(x0, x1 + 1):
                soil_mask.add((sx, sy))

    for (x, y) in soil_mask:
        is_edge = any(
            (x + dx, y + dy) not in soil_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            pset(img, x, y, soil[0])
        else:
            # 3/4 top-down soil mound shading: top plane lighter, front clod face darker
            if y <= 8:
                c = soil[4] if (x + y) % 3 != 0 else soil[3]
            elif y <= 11:
                c = soil[3] if (x * 2 + y) % 3 != 0 else soil[2]
            elif y == 12:
                c = soil[2] if (x + y) % 2 == 0 else soil[1]
            else:
                c = soil[1]
            pset(img, x, y, c)

    # Soil clod crumb highlights and contact shadows under leaves & squashes
    soil_details = [
        (3, 9, soil[4]), (3, 10, soil[2]),
        (15, 8, soil[5]), (15, 9, soil[2]),
        (16, 10, soil[4]), (16, 11, soil[1]),
        (28, 9, soil[4]), (28, 10, soil[1]),
        # Contact shadows directly underneath the two squashes
        (5, 13, soil[0]), (6, 14, soil[0]), (7, 13, soil[0]), (8, 12, soil[0]),
        (10, 14, soil[0]), (11, 14, soil[0]), (12, 14, soil[0]), (13, 14, soil[0]),
        (18, 14, soil[0]), (22, 14, soil[0]), (23, 13, soil[0]),
        (25, 13, soil[0]), (26, 14, soil[0]), (27, 13, soil[0]),
    ]
    for sx, sy, sc in soil_details:
        if (sx, sy) in soil_mask:
            pset(img, sx, sy, sc)

    # 2. Helper to paint broad lobed squash leaves with dark foliage[0] outline
    def paint_region(char_map: list[str], ox: int, oy: int, lut: dict[str, str]) -> None:
        for ry, row in enumerate(char_map):
            for rx, ch in enumerate(row):
                if ch != ".":
                    pset(img, ox + rx, oy + ry, lut[ch])

    leaf_lut = {
        "0": foliage[0],
        "1": foliage[1],
        "2": foliage[2],
        "3": foliage[3],
        "4": foliage[4],
        "5": foliage[5],
        "6": foliage[6],
        "m": moss[4],
    }

    # Big Leaf 1 (Upper-Left broad lobed squash leaf, x=1..8, y=1..7)
    leaf_left = [
        "..00.00.",
        ".0550440",
        "05654m30",
        "05464320",
        "04546320",
        ".0343210",
        "..00210.",
    ]
    paint_region(leaf_left, 1, 1, leaf_lut)

    # Small trailing side-leaf & curling tendril on far left soil (x=1..4, y=8..11)
    tendril_left = [
        ".040",
        "0530",
        "0310",
        ".00.",
    ]
    paint_region(tendril_left, 1, 8, leaf_lut)

    # Big Leaf 2 (Upper-Center broad palmate squash leaf, x=11..20, y=0..7)
    leaf_center = [
        "..00..00..",
        ".05500440.",
        "056544m330",
        "0546543320",
        "0443643220",
        ".033462210",
        "..0234210.",
        "...00200..",
    ]
    paint_region(leaf_center, 11, 0, leaf_lut)

    # Big Leaf 3 (Upper-Right broad lobed squash leaf, x=23..30, y=1..8)
    leaf_right = [
        ".00.00..",
        "0550440.",
        "05644330",
        "04564m20",
        "04346320",
        "03324210",
        ".022110.",
        "..0000..",
    ]
    paint_region(leaf_right, 23, 1, leaf_lut)

    # Small trailing vine runner & tendril on far right soil (x=27..30, y=8..11)
    tendril_right = [
        "040.",
        "0430",
        ".020",
        "..0.",
    ]
    paint_region(tendril_right, 27, 8, leaf_lut)

    # Main winding green vine stem linking the leaves and squashes across the soil
    vine_pixels = [
        (7, 5, foliage[0]), (8, 4, foliage[0]), (9, 4, foliage[0]), (10, 4, foliage[0]),
        (8, 5, foliage[5]), (9, 5, foliage[4]), (10, 5, foliage[3]), (11, 5, foliage[3]),
        (15, 6, foliage[4]), (16, 6, foliage[3]), (15, 7, foliage[2]), (16, 7, foliage[1]),
        (16, 8, foliage[0]),
        (20, 5, foliage[3]), (21, 4, foliage[0]), (22, 4, foliage[0]), (23, 4, foliage[0]),
        (21, 5, foliage[5]), (22, 5, foliage[4]), (23, 5, foliage[2]),
    ]
    for vx, vy, vc in vine_pixels:
        pset(img, vx, vy, vc)

    # 3. Two bumpy yellow crookneck squashes hanging from the vine,
    #    with swollen warty bellies and necks curved DOWN toward the ground.
    squash_lut = {
        "0": yellow[0],  # dark brown-ochre outline (yellow[0])
        "1": yellow[1],  # deep underside shadow
        "2": yellow[2],  # shaded curve / bump crease
        "3": yellow[3],  # golden squash midtone
        "4": yellow[4],  # top-left lit yellow
        "5": yellow[5],  # bright raised wart/bump highlight
        "a": foliage[0],
        "b": foliage[2],
        "c": foliage[4],
    }

    # Squash 1 (Left-front, x=4..14, y=5..13):
    # Plump bumpy belly at x=9..14, narrow crookneck curving down-left to ground at (6, 13)
    squash_left = [
        "...acb.....",
        "..000000...",
        ".045444300.",
        "04342453420",
        "04520324310",
        "0320.045230",
        "0310.032410",
        ".020.023110",
        "..0...0000.",
    ]
    paint_region(squash_left, 4, 5, squash_lut)

    # Squash 2 (Right-front, x=17..27, y=5..14):
    # Plump bumpy belly at x=17..22, narrow crookneck curving down-right to ground at (26, 13)
    squash_right = [
        "....acb....",
        "...000000..",
        ".004544430.",
        "04534324520",
        "04352103410",
        "035240.0320",
        "032410.0310",
        "023120..020",
        ".02110...0.",
        "..000......",
    ]
    paint_region(squash_right, 17, 5, squash_lut)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-hooded-ember-pan", (32, 32), draw_hooded_ember_pan()),
        ("fa-camp-crookneck-gourd-vine", (32, 16), draw_crookneck_gourd_vine()),
    ]

    for sprite_id, expected_size, image in sprites:
        validate_sprite(image, expected_size, sprite_id)
        image.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()