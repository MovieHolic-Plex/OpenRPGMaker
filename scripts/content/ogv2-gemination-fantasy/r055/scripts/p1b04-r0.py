import math
import os
import random
import sys
from PIL import Image, ImageDraw

random.seed(1337)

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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(int(x1), int(x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(int(y1), int(y2) + 1):
        px(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([int(x1), int(y1), int(x2), int(y2)], fill=color)


def is_edge(mask, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x},{y})"
                )


def draw_helmet_stoneware():
    """fa-dungeon-helmet-stoneware: squat brown oil crock with tilted-back dented kettle helmet & front shoulder lug."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = RAMPS["ink"]
    cha = RAMPS["cha"]
    steel = RAMPS["steel"]

    # 1. Soft opaque ground contact shadow
    hline(img, 7, 24, 27, ink[1])
    hline(img, 5, 26, 28, ink[1])
    hline(img, 7, 24, 28, ink[0])
    hline(img, 6, 25, 29, ink[1])
    hline(img, 8, 23, 29, ink[0])
    hline(img, 10, 21, 30, ink[1])

    # 2. Squat brown oil crock body
    crock_spans = {
        12: (9, 22),
        13: (8, 23),
        14: (7, 24),
        15: (6, 25),
        16: (5, 26),
        17: (4, 27),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (5, 26),
        24: (5, 26),
        25: (6, 25),
        26: (7, 24),
        27: (8, 23),
        28: (10, 21),
    }
    crock_mask = set()
    for y, (x1, x2) in crock_spans.items():
        for x in range(x1, x2 + 1):
            crock_mask.add((x, y))

    for x, y in crock_mask:
        if is_edge(crock_mask, x, y):
            px(img, x, y, cha[0])
        else:
            dx = (x - 9.5) / 11.5
            dy = (y - 16.5) / 8.0
            dist = math.hypot(dx, dy)
            if dist < 0.28:
                col = cha[6]
            elif dist < 0.54:
                col = cha[5]
            elif dist < 0.84:
                col = cha[4]
            elif dist < 1.15:
                col = cha[3]
            elif dist < 1.45:
                col = cha[2]
            else:
                col = cha[1]
            px(img, x, y, col)

    # Crock stoneware collar/rim exposed beneath the lifted front helmet brim
    hline(img, 9, 14, 13, cha[5])
    hline(img, 15, 19, 13, cha[3])
    hline(img, 20, 22, 13, cha[2])
    hline(img, 8, 13, 14, cha[6])
    hline(img, 14, 18, 14, cha[4])
    hline(img, 19, 23, 14, cha[2])
    # Under-brim shadow cast onto neck top
    hline(img, 10, 21, 12, cha[1])
    px(img, 9, 13, cha[2])
    px(img, 22, 13, cha[1])

    # Glossy stoneware specular glints & subtle oil drip on left-front shoulder
    px(img, 8, 16, cha[7])
    px(img, 9, 16, cha[7])
    px(img, 8, 17, cha[7])
    px(img, 9, 15, cha[6])
    vline(img, 7, 17, 20, cha[6])
    px(img, 7, 21, cha[5])
    px(img, 8, 20, cha[3])

    # Thrown stoneware foot-ring groove & lower rim detail
    for x in range(8, 24):
        if (x, 26) in crock_mask and not is_edge(crock_mask, x, 26):
            px(img, x, 26, cha[2] if x < 15 else cha[1])
    for x in range(9, 23):
        if (x, 27) in crock_mask and not is_edge(crock_mask, x, 27):
            px(img, x, 27, cha[3] if x < 15 else cha[2])

    # Subtle horizontal stoneware wheel-throwing texture flecks
    for x in (6, 9, 21, 24):
        px(img, x, 22, cha[2] if x > 15 else cha[4])
    for x in (10, 14, 19):
        px(img, x, 24, cha[2])

    # 3. Heavy carrying lug sculpted on the front shoulder (x=12..19, y=16..20)
    # Cast shadow on crock belly under the lug
    hline(img, 13, 19, 21, cha[1])
    hline(img, 14, 17, 21, cha[0])
    hline(img, 14, 18, 22, cha[2])

    # Shoulder attachment crease & lug outline
    hline(img, 13, 18, 16, cha[2])
    px(img, 12, 17, cha[0])
    px(img, 12, 18, cha[0])
    px(img, 12, 19, cha[0])
    px(img, 19, 17, cha[0])
    px(img, 19, 18, cha[0])
    px(img, 19, 19, cha[0])
    px(img, 13, 20, cha[0])
    px(img, 18, 20, cha[0])

    # Thick arched stoneware lug bar & dark pass-through loop opening underneath
    px(img, 13, 17, cha[6])
    px(img, 14, 17, cha[7])
    px(img, 15, 17, cha[7])
    px(img, 16, 17, cha[6])
    px(img, 17, 17, cha[5])
    px(img, 18, 17, cha[4])

    px(img, 13, 18, cha[5])
    px(img, 14, 18, cha[5])
    px(img, 15, 18, cha[4])
    px(img, 16, 18, cha[4])
    px(img, 17, 18, cha[3])
    px(img, 18, 18, cha[2])

    # Left & right heavy lug piers + dark carrying hole in center
    px(img, 13, 19, cha[4])
    hline(img, 14, 17, 19, cha[0])
    px(img, 18, 19, cha[2])
    hline(img, 14, 17, 20, cha[0])

    # 4. Dented iron kettle helmet resting as a lid, wide brim tilted back
    brim_mask = set()

    def front_brim_limit(x):
        t = min(1.0, ((x - 15.5) / 9.2) ** 2)
        return int(round(11.8 + 2.0 * t))

    for y in range(4, 15):
        for x in range(2, 30):
            cy = 9.5 + 0.05 * (x - 15.5)
            val = ((x - 15.5) / 13.6) ** 2 + ((y - cy) / 4.7) ** 2
            if val <= 1.0 and y <= front_brim_limit(x):
                brim_mask.add((x, y))

    for x, y in brim_mask:
        if is_edge(brim_mask, x, y):
            px(img, x, y, steel[0])
        else:
            lim = front_brim_limit(x)
            if y == lim - 1 and 8 <= x <= 23:
                # Dark underside lip of the tilted-back front brim
                px(img, x, y, steel[1])
            elif y == lim - 2 and 7 <= x <= 23:
                # Bright rolled front edge of the lifted wide brim
                if x < 14:
                    px(img, x, y, steel[6])
                elif x < 19:
                    px(img, x, y, steel[5])
                else:
                    px(img, x, y, steel[4])
            else:
                # Top surface of wide angled brim lit from top-left
                lx = (x - 8.5) / 16.0
                ly = (y - 7.5) / 6.0
                d = lx * 0.78 + ly * 0.22
                if d < -0.10:
                    col = steel[6]
                elif d < 0.22:
                    col = steel[5]
                elif d < 0.55:
                    col = steel[4]
                elif d < 0.85:
                    col = steel[3]
                else:
                    col = steel[2]
                px(img, x, y, col)

    # Radial kettle-brim rib lines on left & right wings
    px(img, 5, 9, steel[3])
    px(img, 6, 9, steel[3])
    px(img, 25, 10, steel[1])
    px(img, 26, 11, steel[1])

    # Kettle helmet dome sitting on the tilted brim (with caved-in dent on upper-right)
    dome_mask = set()

    def dome_base_y(x):
        return int(round(9.4 - 1.4 * ((x - 15.5) / 8.2) ** 2))

    dent_cutout = {(19, 2), (20, 3), (21, 4)}
    for y in range(2, 11):
        for x in range(7, 24):
            if (x, y) in dent_cutout:
                continue
            by = dome_base_y(x)
            val = ((x - 15.5) / 8.3) ** 2 + ((y - 8.4) / 6.5) ** 2
            if val <= 1.0 and y <= by:
                dome_mask.add((x, y))

    for x, y in dome_mask:
        by = dome_base_y(x)
        if y == by:
            px(img, x, y, steel[1] if 9 <= x <= 21 else steel[0])
        elif is_edge(dome_mask, x, y):
            px(img, x, y, steel[0])
        else:
            dx = (x - 11.2) / 9.0
            dy = (y - 4.2) / 5.5
            dist = math.hypot(dx, dy)
            if dist < 0.28:
                col = steel[6]
            elif dist < 0.56:
                col = steel[5]
            elif dist < 0.86:
                col = steel[4]
            elif dist < 1.15:
                col = steel[3]
            else:
                col = steel[2]
            px(img, x, y, col)

    # Central iron comb/ridge running front-to-back over the dome
    ridge_pts = [(14, 8), (14, 7), (15, 6), (15, 5), (15, 4), (15, 3)]
    for rx, ry in ridge_pts:
        px(img, rx, ry, steel[6] if ry <= 5 else steel[5])
        if (rx + 1, ry) in dome_mask and not is_edge(dome_mask, rx + 1, ry):
            px(img, rx + 1, ry, steel[3])

    # Rivets around base of kettle dome
    for rx, ry in ((9, 8), (12, 9), (17, 9), (21, 8)):
        px(img, rx, ry - 1, steel[5] if rx < 18 else steel[4])
        px(img, rx, ry, steel[1])

    # Prominent caved-in dent crater on upper-right of dome (dark concave pit + bright catch-rim)
    px(img, 18, 4, steel[1])
    px(img, 19, 4, steel[0])
    px(img, 17, 5, steel[1])
    px(img, 18, 5, steel[0])
    px(img, 19, 5, steel[1])
    px(img, 17, 6, steel[2])
    px(img, 18, 6, steel[1])
    # Opposite inner rim of dent catching top-left light
    px(img, 20, 5, steel[5])
    px(img, 19, 6, steel[5])
    px(img, 20, 6, steel[6])
    px(img, 18, 7, steel[4])
    px(img, 19, 7, steel[5])

    return img


def draw_surveyor_knapsack():
    """fa-cave-surveyor-map-knapsack: upright boxy leather pack, broad folded cream map, two dark route strokes above front buckles."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = RAMPS["ink"]
    wood = RAMPS["wood"]
    dwood = RAMPS["darkwood"]
    cream = RAMPS["cream"]
    yellow = RAMPS["yellow"]

    # 1. Soft opaque ground contact shadow
    hline(img, 4, 27, 28, ink[0])
    px(img, 3, 28, ink[1])
    px(img, 28, 28, ink[1])
    hline(img, 5, 26, 29, ink[0])
    px(img, 4, 29, ink[1])
    px(img, 27, 29, ink[1])
    hline(img, 7, 24, 30, ink[1])

    # 2. Top leather carry handle loop at back edge (y=2..4, x=13..18)
    hline(img, 14, 17, 2, dwood[0])
    px(img, 13, 3, dwood[0])
    px(img, 14, 3, dwood[4])
    px(img, 15, 3, dwood[4])
    px(img, 16, 3, dwood[3])
    px(img, 17, 3, dwood[2])
    px(img, 18, 3, dwood[0])
    px(img, 13, 4, dwood[0])
    px(img, 18, 4, dwood[0])

    # 3. Side leather gusset pockets for boxy pack depth (left x=3..5, right x=26..28, y=13..26)
    # Left side pocket (top-left lit)
    hline(img, 4, 5, 13, wood[0])
    vline(img, 3, 14, 25, wood[0])
    hline(img, 4, 5, 26, wood[0])
    fill_rect(img, 4, 14, 5, 16, wood[5])
    px(img, 4, 14, wood[6])
    hline(img, 4, 5, 17, wood[2])
    fill_rect(img, 4, 18, 5, 24, wood[4])
    vline(img, 5, 19, 25, wood[3])
    hline(img, 4, 5, 25, wood[2])

    # Right side pocket (shaded side)
    hline(img, 26, 27, 13, wood[0])
    vline(img, 28, 14, 25, wood[0])
    hline(img, 26, 27, 26, wood[0])
    fill_rect(img, 26, 14, 27, 16, wood[3])
    hline(img, 26, 27, 17, wood[1])
    fill_rect(img, 26, 18, 27, 25, wood[2])
    vline(img, 27, 18, 25, wood[1])

    # 4. Upright boxy leather pack main body (x=6..25, y=4..28)
    # Outer leather outline (softened top corners)
    hline(img, 7, 24, 4, wood[0])
    vline(img, 6, 5, 27, wood[0])
    vline(img, 25, 5, 27, wood[0])
    hline(img, 7, 24, 28, wood[0])

    # Top plane of boxy pack (y=5..11, ~33% of pack height) showing open leather rim & dark open cavity
    hline(img, 7, 16, 5, wood[6])
    hline(img, 17, 24, 5, wood[5])
    vline(img, 7, 6, 11, wood[6])
    vline(img, 24, 6, 11, wood[3])
    # Dark recessed open pack interior visible around the folded map
    fill_rect(img, 8, 6, 23, 10, wood[1])
    hline(img, 8, 23, 6, wood[0])
    px(img, 8, 11, wood[5])
    px(img, 23, 11, wood[3])
    # Front upper leather seam separating top plane from front vertical face
    hline(img, 7, 24, 12, wood[2])
    px(img, 7, 12, wood[5])
    px(img, 24, 12, wood[1])

    # Front vertical face of boxy leather pack (y=13..27, x=7..24)
    for y in range(13, 28):
        for x in range(7, 25):
            if x == 7:
                col = wood[5] if y < 25 else wood[4]
            elif x == 24:
                col = wood[1]
            elif x >= 22:
                col = wood[2]
            elif y == 27:
                col = wood[2] if x < 17 else wood[1]
            elif x < 14 and y < 23:
                col = wood[4]
            elif x < 19 and y < 26:
                col = wood[3]
            else:
                col = wood[2]
            px(img, x, y, col)

    # Leather corner stitching & bottom piping accents
    for sy in (15, 18, 21, 24):
        px(img, 7, sy, wood[6])
    hline(img, 8, 16, 26, wood[4])

    # 5. Two vertical dark leather buckle straps on lower front (x=9..12 & x=19..22, y=19..27)
    for sx in (9, 19):
        lit = sx < 15
        for y in range(19, 27):
            px(img, sx, y, dwood[0])
            px(img, sx + 1, y, dwood[4] if lit else dwood[3])
            px(img, sx + 2, y, dwood[3] if lit else dwood[2])
            px(img, sx + 3, y, dwood[0])
        hline(img, sx + 1, sx + 2, 27, dwood[0])
        # Punched strap eyelet below buckle
        px(img, sx + 1, 26, dwood[1])

    # Two crisp brass front buckles (y=21..24 on left & right straps)
    for bx, bright in ((9, True), (19, False)):
        # Top buckle frame bar
        px(img, bx, 21, yellow[5] if bright else yellow[4])
        px(img, bx + 1, 21, yellow[5])
        px(img, bx + 2, 21, yellow[4] if bright else yellow[3])
        px(img, bx + 3, 21, yellow[2])
        # Side bars + dark strap center + brass prong
        for by in (22, 23):
            px(img, bx, by, yellow[4] if bright else yellow[3])
            px(img, bx + 1, by, dwood[1])
            px(img, bx + 2, by, dwood[1])
            px(img, bx + 3, by, yellow[2] if bright else yellow[1])
        px(img, bx + 2, 22, yellow[4] if bright else yellow[3])
        # Bottom buckle frame bar & shadow beneath
        px(img, bx, 24, yellow[3] if bright else yellow[2])
        px(img, bx + 1, 24, yellow[3] if bright else yellow[2])
        px(img, bx + 2, 24, yellow[2] if bright else yellow[1])
        px(img, bx + 3, 24, yellow[0])
        hline(img, bx, bx + 3, 25, dwood[0])

    # 6. Broad cream map folded over the open top (y=5..19, x=8..23)
    # Cast shadow of hanging map flap onto front leather & straps right above buckles (y=20)
    for x in range(9, 23):
        curr = img.getpixel((x, 20))
        if curr in dwood:
            px(img, x, 20, dwood[0])
        else:
            px(img, x, 20, wood[1])

    # Top plane of map emerging from open pack interior (y=5..10, x=9..22)
    hline(img, 10, 21, 5, cream[0])
    for y in range(6, 11):
        px(img, 9, y, cream[0])
        px(img, 22, y, cream[0])
        for x in range(10, 22):
            if y == 8:
                col = cream[3] if x >= 15 else cream[4]
            elif x < 15 and y < 8:
                col = cream[6]
            elif x < 19:
                col = cream[5]
            else:
                col = cream[4]
            px(img, x, y, col)

    # Crisp forward fold crease across the pack's open front rim (y=11, widening to x=8..23)
    px(img, 8, 10, cream[0])
    px(img, 23, 10, cream[0])
    px(img, 8, 11, cream[0])
    hline(img, 9, 17, 11, cream[6])
    hline(img, 18, 22, 11, cream[5])
    px(img, 23, 11, cream[0])

    # Front hanging map flap above the buckles (y=12..19, x=8..23, with folded bottom-right corner)
    for y in range(12, 19):
        px(img, 8, y, cream[0])
        if y <= 16:
            px(img, 23, y, cream[0])
        for x in range(9, 23):
            if x == 15:
                col = cream[3] if y > 14 else cream[4]
            elif x < 15 and y < 15:
                col = cream[5]
            elif x < 20 and y < 18:
                col = cream[4]
            else:
                col = cream[3]
            px(img, x, y, col)

    hline(img, 9, 20, 19, cream[0])

    # Dog-eared parchment corner at bottom-right of map flap (x=21..23, y=17..19)
    px(img, 23, 17, cream[0])
    px(img, 22, 18, cream[0])
    px(img, 21, 19, cream[0])
    px(img, 21, 17, cream[6])
    px(img, 22, 17, cream[5])
    px(img, 21, 18, cream[5])
    # Expose shaded pack leather behind upturned corner
    px(img, 23, 18, wood[1])
    px(img, 22, 19, dwood[0])
    px(img, 23, 19, wood[2])

    # Subtle faded terrain grid/contour marks on cream map
    for gx, gy in ((13, 7), (14, 7), (16, 9), (11, 15), (19, 15)):
        px(img, gx, gy, cream[2])

    # 7. Two dark route strokes crossing the flap above the front buckles
    # Faint continuation of both survey routes back across the top plane fold
    for rx, ry in ((11, 7), (11, 8), (10, 9), (10, 10), (18, 7), (19, 8), (19, 9), (20, 10)):
        px(img, rx, ry, cream[0])

    # Stroke 1: upper-left to lower-right diagonal route across front flap
    route_1 = [
        (10, 12), (10, 13), (11, 13), (12, 14), (13, 14), (14, 14),
        (15, 15), (16, 16), (17, 16), (18, 17), (19, 17), (20, 17),
    ]
    # Stroke 2: lower-left to upper-right diagonal route crossing Stroke 1 cleanly at (15, 15)
    route_2 = [
        (10, 17), (11, 17), (12, 17), (13, 16), (14, 16),
        (15, 15), (16, 14), (17, 14), (18, 13), (19, 13), (20, 12),
    ]
    for rx, ry in route_1 + route_2:
        px(img, rx, ry, dwood[1])

    return img


def draw_stone_pangolin_statue():
    """fa-stone-pangolin-statue: curled stone pangolin on square basalt plinth, 3 broad overlapping scale ridges, front-wrapped tapered tail."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = RAMPS["ink"]
    kuro = RAMPS["kuro"]
    stone = RAMPS["stone"]

    # 1. Soft opaque ground contact shadow
    px(img, 3, 28, ink[1])
    px(img, 28, 28, ink[1])
    hline(img, 4, 27, 29, ink[0])
    px(img, 3, 29, ink[1])
    px(img, 28, 29, ink[1])
    hline(img, 6, 25, 30, ink[1])

    # 2. Square basalt plinth in strict 3/4 top-down perspective (y=15..28, x=4..27)
    # Foreshortened square top plane (y=15..21)
    hline(img, 6, 25, 15, kuro[0])
    px(img, 5, 16, kuro[0])
    hline(img, 6, 18, 16, kuro[5])
    hline(img, 19, 25, 16, kuro[4])
    px(img, 26, 16, kuro[0])

    for y in range(17, 21):
        px(img, 5, y, kuro[0])
        px(img, 6, y, kuro[5])
        for x in range(7, 25):
            px(img, x, y, kuro[4] if x < 15 else kuro[3])
        px(img, 25, y, kuro[2])
        px(img, 26, y, kuro[0])

    # Dark statue contact shadow on plinth top surface
    fill_rect(img, 8, 17, 24, 20, kuro[1])
    px(img, 7, 19, kuro[2])

    # Crisp chiseled front-top bevel edge of square basalt plinth (y=21)
    px(img, 5, 21, kuro[0])
    hline(img, 6, 16, 21, kuro[6])
    hline(img, 17, 24, 21, kuro[5])
    px(img, 12, 21, kuro[3])  # small weathered stone nick
    px(img, 25, 21, kuro[3])
    px(img, 26, 21, kuro[0])

    # Front vertical face of plinth (y=22..25, x=5..26)
    for y in range(22, 26):
        px(img, 5, y, kuro[0])
        px(img, 6, y, kuro[4])
        for x in range(7, 25):
            if x < 16:
                col = kuro[3]
            elif x < 23:
                col = kuro[2]
            else:
                col = kuro[1]
            px(img, x, y, col)
        px(img, 25, y, kuro[1])
        px(img, 26, y, kuro[0])

    # Recessed carved front plinth panel & weathered basalt crack
    hline(img, 8, 23, 23, kuro[1])
    hline(img, 8, 15, 24, kuro[2])
    hline(img, 16, 23, 24, kuro[1])
    hline(img, 8, 16, 25, kuro[4])
    hline(img, 17, 22, 25, kuro[3])
    px(img, 19, 22, kuro[1])
    px(img, 19, 23, kuro[0])

    # Stepped wider base molding of basalt plinth (y=26..28, x=4..27)
    px(img, 4, 26, kuro[0])
    hline(img, 5, 15, 26, kuro[5])
    hline(img, 16, 24, 26, kuro[4])
    hline(img, 25, 26, 26, kuro[2])
    px(img, 27, 26, kuro[0])

    px(img, 4, 27, kuro[0])
    px(img, 5, 27, kuro[4])
    hline(img, 6, 15, 27, kuro[3])
    hline(img, 16, 24, 27, kuro[2])
    hline(img, 25, 26, 27, kuro[1])
    px(img, 27, 27, kuro[0])

    hline(img, 4, 27, 28, kuro[0])

    # 3. Curled stone pangolin sitting atop the plinth
    # Layered back-to-front so the 3 broad overlapping scale ridges read cleanly at 1x

    # --- Scale Ridge 3 (broad right/rear overlapping ridge across right back & haunch, x=18..25, y=5..15) ---
    r3_spans = {
        5: (19, 22),
        6: (18, 23),
        7: (18, 24),
        8: (18, 24),
        9: (18, 25),
        10: (18, 25),
        11: (18, 25),
        12: (18, 25),
        13: (18, 25),
        14: (18, 25),
        15: (18, 24),
    }
    r3_mask = {(x, y) for y, (x1, x2) in r3_spans.items() for x in range(x1, x2 + 1)}
    for x, y in r3_mask:
        if is_edge(r3_mask, x, y):
            px(img, x, y, stone[0])
        else:
            if y <= 6:
                col = stone[5]
            elif y <= 9 and x <= 22:
                col = stone[4]
            elif x <= 22 and y <= 12:
                col = stone[3]
            elif x == 23 and y <= 11:
                col = stone[3]
            else:
                col = stone[2]
            px(img, x, y, col)
    # Sculpted broad scale chevron facet inside Ridge 3
    px(img, 21, 7, stone[5])
    px(img, 22, 8, stone[5])
    px(img, 22, 9, stone[4])
    px(img, 21, 10, stone[4])
    px(img, 23, 9, stone[2])
    px(img, 22, 10, stone[2])

    # --- Scale Ridge 2 (broad central overlapping ridge across dome of back, x=13..20, y=3..15) ---
    # Dark undercut overlap shadow cast by Ridge 2 onto Ridge 3
    for sx, sy in ((20, 6), (20, 7), (20, 8), (20, 9), (20, 10), (20, 11), (19, 12), (19, 13), (19, 14)):
        px(img, sx, sy, stone[1])

    r2_spans = {
        3: (14, 18),
        4: (13, 19),
        5: (13, 19),
        6: (13, 19),
        7: (13, 19),
        8: (13, 19),
        9: (13, 19),
        10: (13, 19),
        11: (13, 19),
        12: (13, 18),
        13: (13, 18),
        14: (13, 18),
        15: (14, 18),
    }
    r2_mask = {(x, y) for y, (x1, x2) in r2_spans.items() for x in range(x1, x2 + 1)}
    for x, y in r2_mask:
        if y == 3 or (y == 4 and x in (13, 19)):
            px(img, x, y, stone[0])
        elif x == 19 and 5 <= y <= 11:
            # Crisp overlapping ridge rim catching light next to dark seam on Ridge 3
            px(img, x, y, stone[0] if y == 5 else (stone[6] if y <= 8 else stone[5]))
        elif x == 18 and 12 <= y <= 14:
            px(img, x, y, stone[4] if y <= 13 else stone[3])
        else:
            if y <= 5:
                col = stone[6]
            elif y <= 7:
                col = stone[5]
            elif y <= 10:
                col = stone[4]
            elif y <= 13:
                col = stone[3]
            else:
                col = stone[2]
            px(img, x, y, col)
    # Sculpted broad V-scale plate highlight & shadow facet on Ridge 2
    px(img, 16, 8, stone[5])
    px(img, 17, 9, stone[5])
    px(img, 18, 8, stone[5])
    px(img, 16, 9, stone[3])
    px(img, 17, 10, stone[2])

    # --- Scale Ridge 1 (broad upper-left overlapping ridge behind shoulders, x=9..15, y=4..14) ---
    # Dark undercut overlap shadow cast by Ridge 1 onto Ridge 2
    for sx, sy in ((15, 6), (15, 7), (15, 8), (15, 9), (15, 10), (14, 11), (14, 12), (14, 13), (14, 14)):
        px(img, sx, sy, stone[1])
    px(img, 15, 5, stone[0])

    r1_spans = {
        4: (10, 13),
        5: (9, 14),
        6: (9, 14),
        7: (8, 14),
        8: (8, 14),
        9: (8, 14),
        10: (9, 14),
        11: (9, 13),
        12: (9, 13),
        13: (10, 13),
        14: (11, 13),
    }
    r1_mask = {(x, y) for y, (x1, x2) in r1_spans.items() for x in range(x1, x2 + 1)}
    for x, y in r1_mask:
        if y == 4 or (x == 9 and y in (5, 6)) or (x == 8 and y in (7, 8, 9)) or (y == 5 and x == 14):
            px(img, x, y, stone[0])
        elif x == 14 and 6 <= y <= 10:
            # Crisp overlapping ridge rim facing top-left light
            px(img, x, y, stone[6] if y <= 8 else stone[5])
        elif x == 13 and 11 <= y <= 14:
            px(img, x, y, stone[5] if y <= 12 else stone[4])
        else:
            if y <= 7:
                col = stone[6]
            elif y <= 9:
                col = stone[5]
            elif y <= 12:
                col = stone[4]
            else:
                col = stone[3]
            px(img, x, y, col)
    # Sculpted scale chevron detail on Ridge 1
    px(img, 11, 9, stone[6])
    px(img, 12, 10, stone[5])
    px(img, 12, 11, stone[3])

    # --- Tucked carved stone head & foreclaw on front-left (x=6..14, y=9..16) ---
    # Collar crease separating Ridge 1 from tucked head
    px(img, 10, 9, stone[2])
    px(img, 10, 10, stone[1])
    px(img, 11, 11, stone[1])
    px(img, 11, 12, stone[2])

    # Conical pangolin head & snout pointing down-right
    hline(img, 7, 9, 9, stone[0])
    px(img, 6, 10, stone[0])
    px(img, 7, 10, stone[6])
    px(img, 8, 10, stone[6])
    px(img, 9, 10, stone[5])

    px(img, 6, 11, stone[0])
    px(img, 7, 11, stone[5])
    px(img, 8, 11, stone[6])
    px(img, 9, 11, stone[6])
    px(img, 10, 11, stone[4])

    px(img, 6, 12, stone[0])
    px(img, 7, 12, stone[5])
    px(img, 8, 12, stone[4])
    px(img, 9, 12, stone[0])  # carved dark stone eye slit
    px(img, 10, 12, stone[4])

    px(img, 6, 13, stone[0])
    px(img, 7, 13, stone[4])
    px(img, 8, 13, stone[5])
    px(img, 9, 13, stone[5])
    px(img, 10, 13, stone[4])
    px(img, 11, 13, stone[3])

    px(img, 7, 14, stone[0])
    px(img, 8, 14, stone[3])
    px(img, 9, 14, stone[4])
    px(img, 10, 14, stone[5])
    px(img, 11, 14, stone[4])
    px(img, 12, 14, stone[1])

    px(img, 8, 15, stone[0])
    px(img, 9, 15, stone[3])
    px(img, 10, 15, stone[4])
    px(img, 11, 15, stone[4])
    px(img, 12, 15, stone[0])
    # Small tucked stone foreclaw beside snout
    px(img, 13, 15, stone[4])
    px(img, 14, 15, stone[3])
    px(img, 13, 16, stone[1])

    # --- Tapered armored tail wrapped around the front (x=7..25, y=13..20) ---
    # Tail columns map: x -> (y_top_outline, y_bottom_outline) tapering smoothly right-to-left
    tail_cols = {
        25: (12, 17),
        24: (13, 18),
        23: (14, 19),
        22: (14, 19),
        21: (15, 20),
        20: (15, 20),
        19: (15, 20),
        18: (15, 20),
        17: (15, 20),
        16: (15, 20),
        15: (16, 20),
        14: (16, 20),
        13: (16, 20),
        12: (16, 19),
        11: (16, 19),
        10: (16, 19),
        9: (17, 19),
        8: (17, 19),
        7: (18, 18),
    }
    for x, (yt, yb) in tail_cols.items():
        if yt == yb:
            px(img, x, yt, stone[0])
            continue
        px(img, x, yt, stone[0] if x <= 22 else stone[1])
        px(img, x, yb, stone[0])
        if x == 25:
            for y in range(yt + 1, yb):
                px(img, x, y, stone[0])
            continue
        span = yb - yt - 1
        for i, y in enumerate(range(yt + 1, yb)):
            if x >= 23:
                col = stone[3] if i == 0 else stone[2]
            elif i == 0:
                col = stone[6] if x in (8, 13, 16, 19) else stone[5]
            elif i == span - 1 and span >= 3:
                col = stone[2]
            elif i == 1 and span >= 3:
                col = stone[4]
            else:
                col = stone[3]
            px(img, x, y, col)

    # Overlapping armored tail-scale notches along the wrapped tail
    for tx, ty in (
        (22, 15), (21, 16), (21, 17), (22, 18),
        (18, 16), (17, 17), (17, 18), (18, 19),
        (14, 17), (13, 18), (14, 19),
        (10, 17), (10, 18),
    ):
        px(img, tx, ty, stone[2] if ty <= 17 else stone[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dungeon-helmet-stoneware": draw_helmet_stoneware(),
        "fa-cave-surveyor-map-knapsack": draw_surveyor_knapsack(),
        "fa-stone-pangolin-statue": draw_stone_pangolin_statue(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()