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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def pset(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def draw_rusty_lift_seat():
    random.seed(1337)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    steel = PAL["steel"]
    kuro = PAL["kuro"]
    cha = PAL["cha"]
    orange = PAL["orange"]
    rooftile = PAL["rooftile"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow on ground under the suspended bucket
    for x in range(11, 22):
        col = asphalt[1] if x in (11, 12, 20, 21) else asphalt[0]
        pset(img, x, 30, col)
    for x in range(13, 20):
        col = asphalt[1] if x in (13, 19) else asphalt[0]
        pset(img, x, 31, col)

    # 2. Back-left bridle chain & back-left iron lug (drawn behind bucket rim/plank)
    bl_chain_cores = [
        (14, 5, steel[4]),
        (13, 6, steel[3]),
        (12, 7, orange[3]),
        (11, 7, steel[4]),
        (10, 8, steel[2]),
        (9, 9, steel[5]),
        (8, 10, orange[2]),
    ]
    for cx, cy, _c in bl_chain_cores:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            pset(img, cx + dx, cy + dy, steel[0])
    for cx, cy, col in bl_chain_cores:
        pset(img, cx, cy, col)

    # Back-left rim lug (x=6..8, y=10..12)
    for lx in range(6, 9):
        for ly in range(10, 13):
            pset(img, lx, ly, steel[0])
    pset(img, 7, 10, steel[4])
    pset(img, 7, 11, steel[2])
    pset(img, 8, 11, orange[2])

    # 3. Bucket geometry: tapered frustum (wider at top rim, narrower at base; NO front cutout)
    cx = 16.0
    cy_top = 13.5
    rx_top = 10.2
    ry_top = 4.5

    cy_bot = 26.2
    rx_bot = 7.2
    ry_bot = 2.0

    in_cx = 16.0
    in_cy = 13.6
    in_rx = 8.4
    in_ry = 3.1

    bucket_mask = set()
    top_ellipse_mask = set()
    inner_mouth_mask = set()

    for y in range(8, 30):
        for x in range(4, 29):
            # Top ellipse check
            nt = ((x - cx) / rx_top) ** 2 + ((y - cy_top) / ry_top) ** 2
            if nt <= 1.0:
                top_ellipse_mask.add((x, y))
                bucket_mask.add((x, y))

            # Bottom ellipse check
            nb = ((x - cx) / rx_bot) ** 2 + ((y - cy_bot) / ry_bot) ** 2
            if nb <= 1.0:
                bucket_mask.add((x, y))

            # Tapered frustum side walls between cy_top and cy_bot
            if cy_top <= y <= cy_bot:
                t = (y - cy_top) / (cy_bot - cy_top)
                rx_y = rx_top * (1.0 - t) + rx_bot * t
                if abs(x - cx) <= rx_y:
                    bucket_mask.add((x, y))

            # Open hollow bucket interior ellipse
            ni = ((x - in_cx) / in_rx) ** 2 + ((y - in_cy) / in_ry) ** 2
            if ni <= 1.0:
                inner_mouth_mask.add((x, y))

    # Determine front rim curve y for each column x
    front_rim_y = {}
    back_rim_y = {}
    for x in range(5, 28):
        ys = [y for (px, y) in top_ellipse_mask if px == x]
        if ys:
            back_rim_y[x] = min(ys)
            front_rim_y[x] = max(ys)

    bottom_y = {}
    for x in range(5, 28):
        ys = [y for (px, y) in bucket_mask if px == x]
        if ys:
            bottom_y[x] = max(ys)

    # Coherent rust patch map across the iron bucket
    def is_rust(x, y):
        # Upper-mid rust drip from front rim
        if 13 <= x <= 17 and 17 <= y <= 21 and (x + y) % 5 != 0:
            return 2
        if 14 <= x <= 15 and 22 <= y <= 25:
            return 1
        # Left sunlit rust patch near lower hoop
        if 9 <= x <= 12 and 22 <= y <= 26 and (x * 3 + y) % 4 != 0:
            return 2
        # Right shaded heavy oxidation
        if 19 <= x <= 24 and 19 <= y <= 26 and (x + y * 2) % 3 != 0:
            return 2
        # Scattered minor rust spots
        if (x, y) in {(10, 19), (11, 20), (18, 22), (21, 17), (15, 10), (16, 10)}:
            return 1
        return 0

    # Paint bucket base shading (exterior iron + rust + interior hollow mouth)
    for (x, y) in sorted(bucket_mask):
        # Check outer silhouette outline of bucket
        is_outer = any(
            (x + dx, y + dy) not in bucket_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        rust_lvl = is_rust(x, y)

        if is_outer:
            col = cha[0] if (rust_lvl > 0 and (x >= 16 or y >= 25)) else steel[0]
            pset(img, x, y, col)
            continue

        # Inside open top mouth (above front rolled rim)
        if (x, y) in inner_mouth_mask and y < front_rim_y.get(x, 99) - 0:
            # Opposite interior cylinder lighting: left inner wall in cast shadow, right inner wall faintly lit
            if x <= 13:
                col = kuro[0]
            elif x <= 17:
                col = kuro[1] if y <= 12 else kuro[0]
            elif x <= 21:
                col = cha[1] if (x + y) % 2 == 0 else steel[1]
            else:
                col = cha[2] if y <= 14 else steel[1]
            pset(img, x, y, col)
            continue

        # Back rolled iron rim (top edge above hollow mouth)
        if y <= cy_top and (x, y) not in inner_mouth_mask:
            if x < 13:
                col = orange[3] if rust_lvl else steel[4]
            elif x < 19:
                col = orange[2] if rust_lvl else steel[3]
            else:
                col = cha[2] if rust_lvl else steel[2]
            pset(img, x, y, col)
            continue

        # Cylindrical horizontal lighting factor (-1.0 left to +1.0 right)
        t = max(0.0, min(1.0, (y - cy_top) / max(1.0, cy_bot - cy_top)))
        rx_here = rx_top * (1.0 - t) + rx_bot * t
        nx = (x - cx) / max(1.0, rx_here)

        # Rolled front rim highlight & undercut crease
        fy = front_rim_y.get(x, 18)
        by = bottom_y.get(x, 28)

        if y == fy - 1 or (y == fy and not is_outer):
            # Bright top lip of front rolled iron rim
            if nx < -0.25:
                col = orange[4] if rust_lvl else steel[5]
            elif nx < 0.25:
                col = orange[3] if rust_lvl else steel[4]
            elif nx < 0.65:
                col = orange[2] if rust_lvl else steel[3]
            else:
                col = cha[2] if rust_lvl else steel[2]
            pset(img, x, y, col)
            continue

        if y == fy + 1:
            # Dark undercut shadow beneath rolled front rim
            col = cha[1] if (rust_lvl or nx > 0.2) else steel[1]
            pset(img, x, y, col)
            continue

        # Lower reinforcing iron hoop band (follows curved 3/4 contour around y=23..24)
        hoop_y = int(round(22.2 + 1.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        if y == hoop_y:
            if nx < -0.25:
                col = orange[3] if rust_lvl else steel[4]
            elif nx < 0.25:
                col = orange[2] if rust_lvl else steel[3]
            else:
                col = cha[2] if rust_lvl else steel[2]
            pset(img, x, y, col)
            continue
        elif y == hoop_y + 1 and y < by:
            col = orange[0] if rust_lvl else steel[1]
            pset(img, x, y, col)
            continue

        # Bottom base reinforced lip (just above bottom outline)
        if y == by - 1:
            if nx < -0.15:
                col = orange[2] if rust_lvl else steel[3]
            elif nx < 0.35:
                col = cha[2] if rust_lvl else steel[2]
            else:
                col = cha[1] if rust_lvl else steel[1]
            pset(img, x, y, col)
            continue

        # Main tapered iron body shading with rust volume
        if nx < -0.45:
            col = orange[3] if rust_lvl else steel[4]
        elif nx < -0.10:
            col = orange[3] if rust_lvl == 2 else (rooftile[3] if rust_lvl == 1 else steel[4])
        elif nx < 0.25:
            col = orange[2] if rust_lvl == 2 else (cha[3] if rust_lvl == 1 else steel[3])
        elif nx < 0.58:
            col = orange[1] if rust_lvl == 2 else (cha[2] if rust_lvl == 1 else steel[2])
        else:
            col = orange[0] if rust_lvl else steel[1]

        pset(img, x, y, col)

    # Vertical lap-seam & rivets along the solid iron front wall (asymmetric & non-facial)
    for sy in range(19, 26):
        pset(img, 12, sy, cha[2] if is_rust(12, sy) else steel[1])
        pset(img, 13, sy, orange[3] if is_rust(13, sy) else steel[4])

    rivets = [(9, 20), (13, 20), (17, 21), (21, 20), (10, 23), (15, 24), (20, 23)]
    for rx_p, ry_p in rivets:
        if (rx_p, ry_p) in bucket_mask:
            hi = steel[5] if rx_p <= 15 else (orange[3] if is_rust(rx_p, ry_p) else steel[3])
            sh = cha[0] if is_rust(rx_p, ry_p + 1) else steel[0]
            pset(img, rx_p, ry_p, hi)
            if (rx_p, ry_p + 1) in bucket_mask:
                pset(img, rx_p, ry_p + 1, sh)

    # 4. Wooden plank seat laid diagonally across the open bucket rim (x=3..29)
    # Leaves clear open dark bucket interior visible both behind (back-left) and in front (front-right)
    def plank_top_y(x):
        if x <= 10:
            return 13
        elif x <= 21:
            return 12
        else:
            return 11

    # Cast small contact shadow from plank onto bucket wall & inner rim
    for x in range(7, 25):
        py_bot = plank_top_y(x) + 4
        if (x, py_bot + 1) in inner_mouth_mask and py_bot + 1 < front_rim_y.get(x, 99):
            pset(img, x, py_bot + 1, kuro[0])
    pset(img, 7, 18, steel[1])
    pset(img, 8, 18, steel[1])

    for x in range(3, 30):
        pt = plank_top_y(x)
        if x == 3:
            # Chamfered left wooden plank end outline
            for py in range(pt + 1, pt + 4):
                pset(img, x, py, wood[0])
            continue
        if x == 29:
            # Chamfered right wooden plank end outline
            for py in range(pt + 1, pt + 4):
                pset(img, x, py, wood[0])
            continue

        # Back/top outline and bottom/front outline of plank
        pset(img, x, pt, cedar[0] if x < 16 else wood[0])
        pset(img, x, pt + 4, wood[0])

        # Left end-grain highlight bevel at x=4
        if x == 4:
            pset(img, x, pt + 1, cedar[6])
            pset(img, x, pt + 2, cedar[4])
            pset(img, x, pt + 3, wood[3])
            continue
        # Right end-grain shaded bevel at x=28
        if x == 28:
            pset(img, x, pt + 1, cedar[3])
            pset(img, x, pt + 2, cedar[2])
            pset(img, x, pt + 3, wood[2])
            continue

        # Top surface of wooden plank (2px tall: pt+1, pt+2) with wood grain & slightly worn seat center
        if x < 10:
            top1 = cedar[6] if x % 3 != 0 else cedar[5]
            top2 = cedar[5] if (x + 1) % 4 != 0 else cedar[4]
            edge = cedar[2]
        elif x <= 20:
            # Worn seat area in middle of plank
            top1 = cedar[5] if x % 4 != 1 else cedar[4]
            top2 = cedar[4] if x % 3 != 0 else cedar[3]
            edge = wood[4] if x < 16 else wood[3]
        else:
            top1 = cedar[4] if x % 3 != 0 else cedar[3]
            top2 = cedar[3] if (x + 2) % 4 != 0 else cedar[2]
            edge = wood[2]

        pset(img, x, pt + 1, top1)
        pset(img, x, pt + 2, top2)
        # Front 1px vertical thickness face of the wooden board
        pset(img, x, pt + 3, edge)

    # Small iron nail heads fastening plank cleat near right rim
    pset(img, 24, 12, steel[4])
    pset(img, 25, 13, wood[1])

    # Re-assert front-center/front-right rolled iron rim where it sits IN FRONT OF the hollow gap
    for x in range(12, 25):
        fy = front_rim_y.get(x, 18)
        pt_bot = plank_top_y(x) + 4
        if fy > pt_bot + 1:
            rust_lvl = is_rust(x, fy - 1)
            nx = (x - cx) / rx_top
            if nx < 0.25:
                col = orange[3] if rust_lvl else steel[4]
            elif nx < 0.65:
                col = orange[2] if rust_lvl else steel[3]
            else:
                col = cha[2] if rust_lvl else steel[2]
            pset(img, x, fy - 1, col)

    # 5. Front-right iron rim lug & front-right bridle chain + top hanging chain
    # Front-right lug bolted to rim at x=24..26, y=13..15
    for lx in range(24, 27):
        for ly in range(13, 16):
            pset(img, lx, ly, steel[0])
    pset(img, 25, 13, steel[3])
    pset(img, 25, 14, steel[4])
    pset(img, 24, 14, orange[2])
    pset(img, 25, 15, steel[1])

    fr_chain_cores = [
        (18, 5, steel[3]),
        (19, 6, steel[2]),
        (20, 7, orange[2]),
        (21, 8, steel[4]),
        (22, 9, steel[2]),
        (23, 10, steel[3]),
        (24, 11, orange[2]),
        (24, 12, steel[2]),
    ]
    for cx_p, cy_p, _c in fr_chain_cores:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            pset(img, cx_p + dx, cy_p + dy, steel[0])
    for cx_p, cy_p, col in fr_chain_cores:
        pset(img, cx_p, cy_p, col)

    # Top vertical chain & master suspension ring (centered at x=16, y=0..6, leaving clear gap at y=7..8)
    # Link 1 at top edge (y=0..1) with open center at (16, 0)
    pset(img, 14, 0, steel[0])
    pset(img, 15, 0, steel[5])
    pset(img, 17, 0, steel[2])
    pset(img, 18, 0, steel[0])

    pset(img, 14, 1, steel[0])
    pset(img, 15, 1, steel[4])
    pset(img, 16, 1, steel[3])
    pset(img, 17, 1, steel[1])
    pset(img, 18, 1, steel[0])

    # Edge-on connecting link (y=2)
    pset(img, 15, 2, steel[0])
    pset(img, 16, 2, steel[5])
    pset(img, 17, 2, steel[0])

    # Master ring (y=3..6) with transparent hole at (16, 4)
    pset(img, 14, 3, steel[0])
    pset(img, 15, 3, steel[4])
    pset(img, 16, 3, steel[3])
    pset(img, 17, 3, steel[2])
    pset(img, 18, 3, steel[0])

    pset(img, 14, 4, steel[0])
    pset(img, 15, 4, steel[5])
    pset(img, 16, 4, (0, 0, 0, 0))
    pset(img, 17, 4, orange[2])
    pset(img, 18, 4, steel[0])

    pset(img, 14, 5, steel[0])
    pset(img, 15, 5, steel[3])
    pset(img, 16, 5, steel[2])
    pset(img, 17, 5, steel[1])
    pset(img, 18, 5, steel[0])

    pset(img, 15, 6, steel[0])
    pset(img, 16, 6, steel[0])
    pset(img, 17, 6, steel[0])

    # 6. Braided hemp rope knotted around front-left of plank/rim and dangling freely (x=3..8, y=13..29)
    # Rope loop tied tightly over wooden plank at x=6..7, y=13..17
    pset(img, 6, 13, straw[0])
    pset(img, 7, 13, straw[0])

    for ry, c_left, c_right in (
        (14, straw[5], straw[3]),
        (15, straw[4], straw[2]),
        (16, straw[3], straw[1]),
    ):
        pset(img, 5, ry, straw[0])
        pset(img, 6, ry, c_left)
        pset(img, 7, ry, c_right)
        pset(img, 8, ry, straw[0])

    # Knot collar under plank (y=17..18)
    pset(img, 4, 17, straw[0])
    pset(img, 5, 17, straw[5])
    pset(img, 6, 17, straw[3])
    pset(img, 7, 17, straw[1])
    pset(img, 8, 17, straw[0])

    pset(img, 4, 18, straw[0])
    pset(img, 5, 18, straw[4])
    pset(img, 6, 18, straw[2])
    pset(img, 7, 18, straw[0])

    # Free-hanging twisted rope strand beside tapered bucket wall (clear gap between rope and lower bucket)
    rope_segments = [
        (19, 4, straw[5], straw[2]),
        (20, 4, straw[3], straw[1]),
        (21, 3, straw[5], straw[3]),
        (22, 3, straw[4], straw[2]),
        (23, 3, straw[3], straw[1]),
        (24, 3, straw[5], straw[2]),
        (25, 3, straw[4], straw[1]),
    ]
    for ry, rx0, c1, c2 in rope_segments:
        pset(img, rx0, ry, straw[0])
        pset(img, rx0 + 1, ry, c1)
        pset(img, rx0 + 2, ry, c2)
        pset(img, rx0 + 3, ry, straw[0])

    # Stopper knot & frayed dangling tassel hanging below bucket bottom level (y=26..29)
    pset(img, 3, 26, straw[0])
    pset(img, 4, 26, straw[5])
    pset(img, 5, 26, straw[3])
    pset(img, 6, 26, straw[1])
    pset(img, 7, 26, straw[0])

    pset(img, 3, 27, straw[0])
    pset(img, 4, 27, straw[3])
    pset(img, 5, 27, straw[2])
    pset(img, 6, 27, straw[0])

    pset(img, 3, 28, straw[0])
    pset(img, 4, 28, straw[4])
    pset(img, 5, 28, straw[1])
    pset(img, 6, 28, straw[0])

    pset(img, 4, 29, straw[0])
    pset(img, 5, 29, straw[0])

    return img


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_rusty_lift_seat()
    validate_sprite(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-rusty-lift-seat.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()