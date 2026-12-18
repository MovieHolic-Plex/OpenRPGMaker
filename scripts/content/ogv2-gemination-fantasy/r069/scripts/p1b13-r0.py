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
VALID_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def is_border_of_set(x, y, coords):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in coords:
            return True
    return False


def draw_snow_patch(img, coords, shadow_coords=None):
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tl = PAL["tile"]
    if not coords:
        return
    min_y = min(y for _, y in coords)
    max_y = max(y for _, y in coords)
    min_x = min(x for x, _ in coords)
    max_x = max(x for x, _ in coords)
    span_y = max(1, max_y - min_y)
    span_x = max(1, max_x - min_x)

    for x, y in coords:
        if is_border_of_set(x, y, coords):
            px(img, x, y, cw[0])
        else:
            ny = (y - min_y) / span_y
            nx = (x - min_x) / span_x
            score = 1.0 - (0.65 * ny + 0.35 * nx)
            if score > 0.72:
                col = wh[6] if (x + y) % 3 == 0 else cw[5]
            elif score > 0.50:
                col = cw[4]
            elif score > 0.28:
                col = cw[3]
            else:
                col = cw[2] if ny < 0.85 else cw[1]
            px(img, x, y, col)

    if shadow_coords:
        for (x, y), shade in shadow_coords.items():
            if (x, y) in coords:
                px(img, x, y, shade)


def draw_solstice_ribbon_parcel():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tl = PAL["tile"]
    rd = PAL["red"]
    cr = PAL["cream"]
    st = PAL["straw"]

    # 1. Snow bed and soft opaque contact shadow
    snow = set()
    snow_spans = {
        8: [(3, 7), (24, 28)],
        9: [(2, 29)],
        10: [(1, 30)],
        11: [(1, 30)],
        12: [(1, 30)],
        13: [(2, 29)],
        14: [(4, 15), (17, 27)],
    }
    for y, segs in snow_spans.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                snow.add((x, y))

    shadow = {}
    for x in range(7, 25):
        shadow[(x, 12)] = tl[1]
        shadow[(x, 13)] = cw[0]
    for x in (5, 6, 25, 26):
        shadow[(x, 12)] = cw[0]
        shadow[(x, 11)] = cw[1]
    for x in range(8, 24):
        shadow[(x, 11)] = tl[0]
    draw_snow_patch(img, snow, shadow)

    # Extra snow puffs top-left and front drifts
    for x, y in ((3, 10), (4, 10), (3, 11), (27, 10)):
        px(img, x, y, wh[6])

    # 2. Flared twist ends (left x=1..7, right x=24..30)
    left_flare = set()
    left_rows = {
        2: [(2, 4)],
        3: [(2, 5)],
        4: [(3, 6)],
        5: [(4, 7)],
        6: [(2, 7)],
        7: [(1, 7)],
        8: [(2, 7)],
        9: [(4, 7)],
        10: [(3, 6)],
        11: [(2, 5)],
    }
    for y, segs in left_rows.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                left_flare.add((x, y))

    for x, y in left_flare:
        if is_border_of_set(x, y, left_flare):
            px(img, x, y, rd[0])
        else:
            if y <= 4:
                px(img, x, y, rd[5] if x <= 4 and y == 3 else rd[4])
            elif y == 5:
                px(img, x, y, rd[1])
            elif y in (6, 7):
                px(img, x, y, rd[4] if (x <= 4 and y == 7) else rd[3])
            elif y == 8:
                px(img, x, y, rd[1] if x >= 4 else rd[2])
            else:
                px(img, x, y, rd[2] if x == 3 else rd[1])
    # Crisp pleat tips & highlights on left flare
    px(img, 3, 3, rd[5])
    px(img, 4, 3, rd[5])
    px(img, 4, 4, rd[4])
    px(img, 5, 4, rd[3])
    px(img, 2, 7, rd[4])
    px(img, 3, 7, rd[4])
    px(img, 4, 7, rd[3])
    px(img, 5, 7, rd[2])
    px(img, 3, 10, rd[2])
    px(img, 4, 10, rd[2])

    right_flare = set()
    right_rows = {
        2: [(27, 29)],
        3: [(26, 29)],
        4: [(25, 28)],
        5: [(24, 27)],
        6: [(24, 29)],
        7: [(24, 30)],
        8: [(24, 29)],
        9: [(24, 27)],
        10: [(25, 28)],
        11: [(26, 29)],
    }
    for y, segs in right_rows.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                right_flare.add((x, y))

    for x, y in right_flare:
        if is_border_of_set(x, y, right_flare):
            px(img, x, y, rd[0])
        else:
            if y <= 4:
                px(img, x, y, rd[4] if y == 3 else rd[3])
            elif y == 5:
                px(img, x, y, rd[1])
            elif y in (6, 7):
                px(img, x, y, rd[3] if y == 7 else rd[2])
            elif y == 8:
                px(img, x, y, rd[1])
            else:
                px(img, x, y, rd[1])
    px(img, 27, 3, rd[5])
    px(img, 28, 3, rd[4])
    px(img, 27, 4, rd[3])
    px(img, 27, 7, rd[4])
    px(img, 28, 7, rd[3])
    px(img, 29, 7, rd[2])
    px(img, 27, 10, rd[2])

    # 3. Main cylinder (x=7..24, y=1..11)
    # 3/4 top plane: y=2..5 (4 px), front/belly face: y=6..10 (5 px)
    for x in range(7, 25):
        if x in (7, 24):
            y0, y1 = 3, 9
        elif x in (8, 23):
            y0, y1 = 2, 10
        else:
            y0, y1 = 1, 11

        is_cream = 12 <= x <= 19
        for y in range(y0, y1 + 1):
            if y == y0 or y == y1:
                px(img, x, y, cr[0] if is_cream else rd[0])
                continue
            if is_cream:
                # Broad cream stripe around the middle
                edge_seam = x in (12, 19)
                if y == 2:
                    col = cr[4] if edge_seam else cr[5]
                elif y == 3:
                    col = cr[5] if edge_seam else (cr[6] if x <= 17 else cr[5])
                elif y == 4:
                    col = cr[4] if edge_seam else (cr[6] if x <= 15 else cr[5])
                elif y == 5:
                    col = cr[3] if edge_seam else cr[4]
                elif y in (6, 7):
                    col = cr[3] if edge_seam else (cr[4] if y == 6 else cr[3])
                elif y in (8, 9):
                    col = cr[2] if edge_seam else (cr[3] if y == 8 else cr[2])
                else:
                    col = cr[1] if edge_seam else cr[2]
                px(img, x, y, col)
            else:
                # Red waxed paper cylinder with glossy top-left sheen and crinkle facets
                right_side = x >= 20
                if y == 2:
                    col = rd[3] if right_side else rd[4]
                elif y == 3:
                    col = rd[5] if (not right_side or x <= 21) else rd[4]
                elif y == 4:
                    col = rd[3] if (right_side and x >= 22) else rd[4]
                elif y == 5:
                    col = rd[3]
                elif y in (6, 7):
                    col = rd[2] if (right_side and y == 7) else rd[3]
                elif y in (8, 9):
                    col = rd[1] if (right_side and y == 9) else rd[2]
                else:
                    col = rd[1]
                px(img, x, y, col)

    # Waxed paper crinkle highlights & folds
    px(img, 8, 4, rd[5])
    px(img, 10, 6, rd[4])
    px(img, 9, 7, rd[2])
    px(img, 21, 5, rd[4])
    px(img, 22, 6, rd[2])
    # Subtle cream paper crease texture
    px(img, 14, 5, cr[5])
    px(img, 15, 5, cr[5])
    px(img, 17, 8, cr[2])

    # Cinch twine ties at twist necks (x=7 and x=24)
    for tx in (7, 24):
        px(img, tx, 4, st[0])
        px(img, tx, 5, st[5] if tx == 7 else st[4])
        px(img, tx, 6, st[4] if tx == 7 else st[3])
        px(img, tx, 7, st[3] if tx == 7 else st[2])
        px(img, tx, 8, st[1])
        px(img, tx, 9, st[0])

    # Small snow tufts lapping against front bottom of cylinder
    px(img, 10, 11, cw[4])
    px(img, 11, 11, cw[5])
    px(img, 11, 12, cw[3])
    px(img, 20, 11, cw[3])
    px(img, 21, 11, cw[4])

    return img


def draw_ice_fishing_tipup():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tl = PAL["tile"]
    gl = PAL["glass"]
    cr = PAL["cream"]
    cd = PAL["cedar"]
    st = PAL["steel"]
    kr = PAL["kuro"]
    rd = PAL["red"]
    yl = PAL["yellow"]

    # 1. Snowy ice rim patch around the augered hole
    snow = set()
    for y in range(11, 31):
        for x in range(1, 31):
            dx = (x - 15.5) / 14.3
            dy = (y - 20.8) / 9.2
            d = dx * dx + dy * dy
            # Organic snow mounds around rim
            bump = 0.08 * math.sin(x * 0.7 + y * 0.5) + 0.06 * math.cos(x * 0.4 - y * 0.9)
            if d <= 1.0 + bump:
                snow.add((x, y))

    # Contact shadows under the 4 resting plank ends
    snow_shadow = {}
    for x in range(2, 8):
        snow_shadow[(x, 19)] = cw[0]
        snow_shadow[(x, 20)] = cw[1]
    for x in range(24, 30):
        snow_shadow[(x, 22)] = cw[0]
        snow_shadow[(x, 23)] = cw[1]
    for x in range(9, 15):
        snow_shadow[(x, 28)] = cw[0]
        snow_shadow[(x, 29)] = cw[1]
    for x in range(16, 21):
        snow_shadow[(x, 14)] = cw[1]
    draw_snow_patch(img, snow, snow_shadow)

    # Extra augered snow chips top-left and front-left
    for x, y in ((4, 14), (5, 14), (6, 13), (3, 21), (4, 22), (24, 26), (25, 25)):
        if (x, y) in snow and not is_border_of_set(x, y, snow):
            px(img, x, y, wh[6])

    # 2. Dark Ice Hole (3/4 oval with visible cut-ice back wall & dark water)
    hole = set()
    for y in range(14, 27):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.4
            dy = (y - 20.2) / 5.7
            if dx * dx + dy * dy <= 1.0:
                hole.add((x, y))

    # Top cut-ice rim line and interior
    for x, y in hole:
        if (x, y - 1) not in hole:
            # Upper rim of augered ice hole
            px(img, x, y, cw[0] if x > 16 else tl[3])
        elif (x, y - 2) not in hole:
            # Upper cut-ice thickness wall (2-3 px visible in 3/4 view)
            px(img, x, y, gl[6] if x <= 14 else gl[5])
        elif (x, y - 3) not in hole and y <= 18:
            px(img, x, y, gl[5] if x <= 14 else gl[4])
        elif (x, y + 1) not in hole:
            # Front water/ice bevel
            px(img, x, y, gl[3] if x <= 16 else tl[2])
        else:
            # Deep dark freezing water
            if y <= 18:
                col = gl[0]
            elif y <= 20:
                col = gl[1] if x >= 11 else gl[0]
            else:
                col = gl[1]
            px(img, x, y, col)

    # Subtle cold water sheen in the front-right quadrant so the black reel silhouette pops cleanly
    for x, y in (
        (14, 21), (15, 21), (20, 21), (21, 21),
        (14, 22), (20, 22), (21, 22), (22, 22),
        (14, 23), (20, 23), (21, 23),
        (15, 24), (16, 24), (19, 24), (20, 24),
        (16, 25), (17, 25), (18, 25), (10, 22), (11, 22),
    ):
        if (x, y) in hole:
            px(img, x, y, gl[2])
    for x, y in ((21, 22), (20, 23), (17, 25), (10, 22)):
        if (x, y) in hole:
            px(img, x, y, gl[3])

    # 3. Round black reel peeking below the front arm (cx=17, cy=22.5, 7x6 round wheel)
    # Underwater spindle bracket
    vline(img, 16, 19, 22, st[1])
    vline(img, 17, 19, 22, st[4])

    reel_rows = {
        20: (16, 18),
        21: (15, 19),
        22: (14, 20),
        23: (14, 20),
        24: (15, 19),
        25: (16, 18),
    }
    reel_set = set()
    for ry, (rx0, rx1) in reel_rows.items():
        for rx in range(rx0, rx1 + 1):
            reel_set.add((rx, ry))

    for rx, ry in reel_set:
        if is_border_of_set(rx, ry, reel_set):
            # Dark kuro[0] outline with crisp metallic-ebony rim glint on upper/right exposed flange
            if (rx, ry) in ((18, 20), (19, 21), (20, 22)):
                px(img, rx, ry, kr[2])
            else:
                px(img, rx, ry, kr[0])
        else:
            px(img, rx, ry, kr[1])

    # Circular flange sheen, spokes, and center axle pin on the black reel
    px(img, 16, 21, kr[4])
    px(img, 17, 21, kr[5])
    px(img, 18, 21, kr[4])
    px(img, 19, 22, kr[4])
    px(img, 19, 23, kr[3])
    px(img, 18, 24, kr[3])
    px(img, 16, 24, kr[2])
    px(img, 15, 23, kr[2])
    # Center hub nut
    px(img, 17, 22, st[5])
    px(img, 17, 23, kr[3])
    # Thin fishing line dropping from right side of reel into dark water
    px(img, 20, 24, gl[5])

    # 4. Flat Birch Cross straddling the dark ice hole
    # Plank A: West-to-East arm (2.5, 16.0) -> (28.5, 19.6)
    # Plank B: North-to-South arm (18.2, 11.5) -> (11.2, 26.8) (front arm extends to (11, 27))
    top_a = set()
    for x in range(2, 30):
        yc = 16.0 + (x - 2.5) * (3.6 / 26.0)
        y_mid = int(round(yc))
        for y in (y_mid - 1, y_mid, y_mid + 1):
            top_a.add((x, y))

    top_b = set()
    for y in range(11, 27):
        xc = 18.2 + (y - 11.5) * (-7.0 / 15.3)
        x_mid = int(round(xc))
        for x in (x_mid - 1, x_mid, x_mid + 1):
            top_b.add((x, y))

    top_cross = top_a | top_b

    # Front / vertical thickness faces (2 px depth below top plane)
    front_cross = set()
    for x, y in top_cross:
        for dy in (1, 2):
            if (x, y + dy) not in top_cross:
                front_cross.add((x, y + dy))
    # Right-side 1px thickness on North-South arm
    side_b = set()
    for x, y in top_b:
        if (x + 1, y) not in top_cross and (x + 1, y) not in front_cross:
            side_b.add((x + 1, y))

    all_birch = top_cross | front_cross | side_b

    for x, y in all_birch:
        if is_border_of_set(x, y, all_birch):
            px(img, x, y, cd[0])
        elif (x, y) in top_cross:
            # Pale warm creamy birch top plane
            in_both = (x, y) in top_a and (x, y) in top_b
            if in_both:
                col = cr[5]
            elif (x, y - 1) not in top_cross:
                col = cr[6] if x < 22 else cr[5]
            elif (x, y + 1) not in top_cross:
                col = cr[4]
            else:
                col = cr[5] if (x + y) % 4 != 0 else cr[4]
            px(img, x, y, col)
        elif (x, y) in side_b:
            px(img, x, y, cd[2])
        else:
            # Vertical front plank face in warm birch tan
            px(img, x, y, cd[3] if x < 18 else cd[2])

    # Crisp separation edge between top plane and front thickness + birch bark lenticel flecks
    for x, y in top_cross:
        if (x, y + 1) in front_cross and not is_border_of_set(x, y + 1, all_birch):
            px(img, x, y + 1, cd[4] if x < 16 else cd[3])
    # Half-lap cross joint lines & center hardware pivot
    for jx, jy in ((13, 17), (13, 18), (17, 18), (17, 19)):
        if (jx, jy) in top_cross:
            px(img, jx, jy, cr[2])
    # Birch grain / bark lenticel dashes
    for bx, by in ((8, 17), (9, 17), (22, 19), (23, 19), (13, 23), (17, 14)):
        if (bx, by) in top_cross:
            px(img, bx, by, cr[3])
    for bx, by in ((6, 18), (24, 21), (12, 26)):
        if (bx, by) in front_cross and not is_border_of_set(bx, by, all_birch):
            px(img, bx, by, cd[1])

    # Central metal spool shaft nut & brass trigger trip bar on the cross center
    px(img, 15, 17, st[1])
    px(img, 15, 18, st[6])
    px(img, 16, 18, yl[3])
    px(img, 14, 18, st[3])

    # 5. Raised Red Pennant on spring-steel mast at the left end of the cross (x=5..6, y=1..16)
    # Coiled brass/steel tension spring base mounted on left arm (x=5..6, y=14..16)
    px(img, 5, 16, st[0])
    px(img, 6, 16, yl[3])
    px(img, 5, 15, yl[4])
    px(img, 6, 15, yl[1])
    px(img, 5, 14, st[0])
    px(img, 6, 14, yl[4])

    # Slender 2px steel mast (dark steel[0] outline + gleaming steel[4..6] wire) rising to y=1
    for y in range(2, 14):
        mx = 5 if y >= 8 else 6
        px(img, mx, y, st[0])
        px(img, mx + 1, y, st[6] if y <= 6 else st[4])
    px(img, 6, 1, st[0])
    px(img, 7, 1, st[5])

    # Fluttering raised red pennant (x=7..21, y=1..8)
    pennant = set()
    pennant_rows = {
        1: (7, 10),
        2: (7, 14),
        3: (7, 18),
        4: (7, 21),
        5: (7, 19),
        6: (7, 15),
        7: (7, 11),
        8: (7, 8),
    }
    for py, (px0, px1) in pennant_rows.items():
        for fx in range(px0, px1 + 1):
            pennant.add((fx, py))

    for fx, py in pennant:
        if fx == 7:
            # Hoist seam attached to mast
            px(img, fx, py, rd[0] if py in (1, 8) else rd[2])
        elif is_border_of_set(fx, py, pennant):
            px(img, fx, py, rd[0])
        else:
            # Waving cloth volume: bright crest on left (x=8..11), shaded ripple trough (x=12..14), lit second crest (x=15..18)
            if fx <= 11:
                col = rd[5] if py <= 3 else (rd[4] if py <= 5 else rd[3])
            elif fx <= 14:
                col = rd[2] if py >= 4 else rd[3]
            else:
                col = rd[4] if py <= 4 else rd[3]
            px(img, fx, py, col)

    # Extra crisp specular fold on the red pennant
    px(img, 9, 2, rd[5])
    px(img, 10, 3, rd[5])
    px(img, 13, 5, rd[1])
    px(img, 16, 4, rd[5])

    return img


def sample_catmull_tube(ctrl_pts, steps_per_seg=40):
    samples = []
    n = len(ctrl_pts)
    for i in range(n - 1):
        p0 = ctrl_pts[max(0, i - 1)]
        p1 = ctrl_pts[i]
        p2 = ctrl_pts[i + 1]
        p3 = ctrl_pts[min(n - 1, i + 2)]
        for s in range(steps_per_seg):
            t = s / float(steps_per_seg)
            t2 = t * t
            t3 = t2 * t
            vals = []
            for k in range(3):
                v = 0.5 * (
                    (2.0 * p1[k])
                    + (-p0[k] + p2[k]) * t
                    + (2.0 * p0[k] - 5.0 * p1[k] + 4.0 * p2[k] - p3[k]) * t2
                    + (-p0[k] + 3.0 * p1[k] - 3.0 * p2[k] + p3[k]) * t3
                )
                vals.append(v)
            samples.append((vals[0], vals[1], vals[2]))
    samples.append(ctrl_pts[-1])
    return samples


def draw_brass_tube_layer(img, samples, shade_bias=0.0):
    yl = PAL["yellow"]
    tube_pixels = {}
    for y in range(32):
        for x in range(32):
            best_norm = 999.0
            best_dx = 0.0
            best_dy = 0.0
            best_r = 1.0
            for cx, cy, r in samples:
                dx = x - cx
                dy = y - cy
                d = math.hypot(dx, dy) / r
                if d < best_norm:
                    best_norm = d
                    best_dx = dx
                    best_dy = dy
                    best_r = r
            if best_norm <= 1.0:
                tube_pixels[(x, y)] = (best_dx / best_r, best_dy / best_r)

    coords = set(tube_pixels.keys())
    for (x, y), (nx, ny) in tube_pixels.items():
        if is_border_of_set(x, y, coords):
            px(img, x, y, yl[0])
        else:
            # Top-left directional light on cylindrical brass cross-section
            lit = -(0.65 * nx + 0.76 * ny) + shade_bias
            if lit > 0.58:
                col = yl[5] if (x + y) % 2 == 0 else yl[4]
            elif lit > 0.25:
                col = yl[4]
            elif lit > -0.10:
                col = yl[3]
            elif lit > -0.45:
                col = yl[2]
            else:
                # Subtle upward snow bounce reflection on lowest belly
                col = yl[2] if y >= 26 and ny > 0.65 else yl[1]
            px(img, x, y, col)
    return coords


def draw_snowbound_tuba_planter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tl = PAL["tile"]
    yl = PAL["yellow"]
    st = PAL["steel"]
    gr = PAL["green"]
    wd = PAL["wood"]

    # 1. Snow drift cushion underneath the coiled tuba
    snow = set()
    snow_rows = {
        23: [(3, 7), (24, 28)],
        24: [(2, 29)],
        25: [(2, 29)],
        26: [(2, 29)],
        27: [(2, 29)],
        28: [(3, 29)],
        29: [(4, 27)],
        30: [(7, 24)],
    }
    for y, segs in snow_rows.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                snow.add((x, y))

    shadow = {}
    for x in range(8, 25):
        shadow[(x, 28)] = tl[0]
        shadow[(x, 29)] = tl[1] if 10 <= x <= 22 else cw[0]
    for x in (6, 7, 25, 26):
        shadow[(x, 28)] = cw[0]
    draw_snow_patch(img, snow, shadow)

    # 2. Inner coiled brass tubing & rotary/piston valves (back layer)
    inner_ctrl = [
        (13.0, 18.0, 1.8),
        (15.0, 22.0, 1.8),
        (20.0, 22.5, 1.8),
        (22.8, 18.5, 1.8),
        (21.5, 14.0, 1.9),
        (17.5, 13.5, 1.8),
        (15.0, 16.5, 1.7),
    ]
    draw_brass_tube_layer(img, sample_catmull_tube(inner_ctrl), shade_bias=-0.12)

    # Leadpipe & silver mouthpiece sticking out on right (x=26..29, y=15..17)
    px(img, 27, 16, yl[0])
    px(img, 27, 17, yl[2])
    px(img, 28, 15, st[0])
    px(img, 29, 15, st[0])
    px(img, 28, 16, st[6])
    px(img, 29, 16, st[4])
    px(img, 28, 17, st[0])
    px(img, 29, 17, st[0])

    # Three gleaming valves & slides nestled inside the coil window (x=16..20, y=15..21)
    for vx in (16, 18, 20):
        px(img, vx, 15, st[0])
        px(img, vx, 16, wh[6] if vx == 16 else st[6])  # Pearl valve caps
        px(img, vx, 17, st[3])
        px(img, vx, 18, yl[4])
        px(img, vx, 19, yl[3])
        px(img, vx, 20, yl[2])
        px(img, vx, 21, yl[0])
    for sx in (17, 19):
        vline(img, sx, 17, 20, yl[0])

    # 3. Heavy Outer Conical Brass Bow (coiling from top-right down across bottom & up into bell throat)
    outer_ctrl = [
        (18.5, 12.8, 1.9),
        (23.5, 12.8, 2.1),
        (26.0, 17.5, 2.3),
        (24.8, 22.8, 2.6),
        (20.0, 25.5, 2.8),
        (14.0, 25.6, 3.0),
        (10.0, 22.0, 3.2),
        (11.2, 16.8, 3.8),
    ]
    draw_brass_tube_layer(img, sample_catmull_tube(outer_ctrl), shade_bias=0.05)

    # 4. Flared Conical Bell Underside (tapering from wide rim y=12 down to throat y=18)
    bell_cone = set()
    for y in range(12, 19):
        t = (y - 12) / 6.0
        # Concave trumpet/tuba bell flare profile
        rx = 8.8 * ((1.0 - t) ** 1.35) + 4.0 * t
        cx = 12.0 - 0.5 * t
        for x in range(3, 22):
            if abs(x - cx) <= rx:
                bell_cone.add((x, y))

    for x, y in bell_cone:
        t = (y - 12) / 6.0
        rx = max(1.0, 8.8 * ((1.0 - t) ** 1.35) + 4.0 * t)
        cx = 12.0 - 0.5 * t
        nx = (x - cx) / rx
        if x - 1 < cx - rx or x + 1 > cx + rx:
            px(img, x, y, yl[0])
        else:
            if -0.62 <= nx <= -0.32:
                col = yl[5] if y <= 15 else yl[4]
            elif nx < -0.62:
                col = yl[4]
            elif nx <= 0.12:
                col = yl[3]
            elif nx <= 0.52:
                col = yl[2]
            else:
                col = yl[1]
            px(img, x, y, col)

    # Explicit dents on the brass tubing & bell throat (dark concave pocket + sharp lower-right rim glint)
    # Dent 1: large dent on front-left bell throat (x=9..12, y=18..20)
    px(img, 9, 18, yl[1])
    px(img, 10, 18, yl[0])
    px(img, 11, 18, yl[1])
    px(img, 9, 19, yl[1])
    px(img, 10, 19, yl[1])
    px(img, 11, 19, yl[4])
    px(img, 10, 20, yl[5])
    px(img, 11, 20, yl[4])
    px(img, 12, 19, yl[4])

    # Dent 2: dent on lower-right outer coil bow (x=20..23, y=23..25)
    px(img, 20, 24, yl[0])
    px(img, 21, 24, yl[1])
    px(img, 22, 24, yl[1])
    px(img, 21, 25, yl[4])
    px(img, 22, 25, yl[5])
    px(img, 23, 24, yl[4])

    # Dent 3: nicked dent on right upright outer bow (x=26..28, y=18..20)
    px(img, 28, 19, (0, 0, 0, 0))  # 1px inward dent in right silhouette
    px(img, 27, 19, yl[0])
    px(img, 26, 18, yl[1])
    px(img, 26, 19, yl[0])
    px(img, 25, 19, yl[1])
    px(img, 26, 20, yl[4])
    px(img, 25, 20, yl[5])

    # 5. Wide Upward-Facing Bell Rim (ellipse cx=12.0, cy=11.5, rx=9.2, ry=3.6 -> x=3..21, y=8..15)
    bell_rim = set()
    bell_inner = set()
    for y in range(8, 16):
        for x in range(3, 22):
            dx = (x - 12.0) / 9.2
            dy = (y - 11.5) / 3.6
            if dx * dx + dy * dy <= 1.0:
                bell_rim.add((x, y))
            idx = (x - 12.0) / 7.3
            idy = (y - 11.4) / 2.3
            if idx * idx + idy * idy <= 1.0:
                bell_inner.add((x, y))

    for x, y in bell_rim:
        if is_border_of_set(x, y, bell_rim):
            px(img, x, y, yl[0])
        elif (x, y) not in bell_inner:
            # Rolled brass bell lip
            if x <= 10 and y <= 13:
                col = yl[5] if y >= 11 else yl[4]
            elif x <= 15:
                col = yl[4] if y >= 13 else yl[3]
            else:
                col = yl[2] if y >= 12 else yl[3]
            px(img, x, y, col)

    # Slight dented kink on front brass bell lip (x=13..15, y=14..15)
    px(img, 14, 15, yl[0])
    px(img, 14, 14, yl[1])
    px(img, 15, 14, yl[5])
    px(img, 13, 14, yl[3])

    # Interior of upward-facing bell: deep brass shadow on back-right wall + mound of snow inside!
    for x, y in bell_inner:
        px(img, x, y, yl[1] if x >= 15 else yl[2])
    # Inner brass lip crease along back edge
    for x in range(6, 19):
        if (x, 9) in bell_inner:
            px(img, x, 9, yl[1] if x >= 13 else yl[2])

    # Packed snow mound inside the bell mouth (x=5..17, y=9..13) + tiny snow spill on front-left rim
    bell_snow = set()
    for x, y in bell_inner:
        if x <= 17 and y >= 10:
            bell_snow.add((x, y))
    for x in range(8, 16):
        bell_snow.add((x, 10))
        if 9 <= x <= 15:
            bell_snow.add((x, 9))
    for sx, sy in ((6, 13), (7, 13), (7, 14), (8, 13)):
        bell_snow.add((sx, sy))

    for sx, sy in bell_snow:
        if sx <= 9:
            col = wh[6] if sy <= 11 else cw[5]
        elif sx <= 13:
            col = cw[4] if sy <= 11 else cw[3]
        else:
            col = cw[3] if sy <= 11 else cw[2]
        px(img, sx, sy, col)
    # Contact shadow of spruce boughs on the snow inside the bell
    for sx in range(9, 16):
        if (sx, 11) in bell_snow:
            px(img, sx, 11, cw[1])
        if (sx, 12) in bell_snow and 10 <= sx <= 14:
            px(img, sx, 12, cw[2])

    # Extra snowbound touches on outer tuba coil & lower snow overlap
    for sx, sy, scol in (
        (22, 11, cw[5]), (23, 11, wh[6]), (24, 11, cw[4]), (23, 12, cw[2]),
        (8, 27, cw[4]), (9, 27, wh[6]), (10, 27, cw[5]), (11, 28, cw[3]),
        (22, 27, cw[4]), (23, 27, cw[5]), (24, 26, cw[4]), (25, 27, cw[3]),
    ):
        px(img, sx, sy, scol)

    # 6. Small Spruce sprouting from the snow inside the upward-facing bell (x=6..18, y=1..12)
    # Short dark wood trunk rooted in the snow inside the bell
    px(img, 11, 11, wd[0])
    px(img, 12, 11, wd[3])
    px(img, 12, 12, wd[2])
    px(img, 13, 11, wd[0])

    spruce = set()
    spruce_rows = {
        1: [(12, 12)],
        2: [(11, 13)],
        3: [(11, 13)],
        4: [(10, 14)],
        5: [(9, 15)],
        6: [(10, 14)],
        7: [(8, 16)],
        8: [(7, 17)],
        9: [(9, 15)],
        10: [(7, 17)],
        11: [(6, 10), (11, 13), (14, 18)],
    }
    for sy, segs in spruce_rows.items():
        for x0, x1 in segs:
            for sx in range(x0, x1 + 1):
                spruce.add((sx, sy))

    for sx, sy in spruce:
        if is_border_of_set(sx, sy, spruce):
            px(img, sx, sy, gr[0])
        else:
            # Tiered evergreen spruce boughs lit from top-left
            under_tier = sy in (5, 8) and 10 <= sx <= 14
            if under_tier:
                col = gr[1] if sx >= 12 else gr[2]
            elif sx <= 11:
                col = gr[4] if sy in (3, 4, 7, 10) else gr[3]
            elif sx == 12:
                col = gr[3] if sy <= 7 else gr[2]
            elif sx <= 14:
                col = gr[2]
            else:
                col = gr[1]
            px(img, sx, sy, col)

    # Refine spruce needle texture, tier shadows, and small winter frost flecks
    px(img, 12, 2, gr[4])
    px(img, 11, 4, gr[4])
    px(img, 10, 5, gr[4])
    px(img, 12, 6, gr[1])
    px(img, 13, 6, gr[1])
    px(img, 9, 7, gr[4])
    px(img, 10, 7, gr[4])
    px(img, 11, 9, gr[1])
    px(img, 12, 9, gr[1])
    px(img, 13, 9, gr[1])
    px(img, 8, 10, gr[4])
    px(img, 9, 10, gr[3])
    px(img, 12, 10, gr[3])
    px(img, 15, 10, gr[2])
    # Tiny snow tufts resting on two spruce boughs
    px(img, 10, 4, wh[6])
    px(img, 9, 8, cw[5])
    px(img, 8, 10, wh[6])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-solstice-ribbon-parcel", (32, 16), draw_solstice_ribbon_parcel()),
        ("fa-ice-fishing-tipup", (32, 32), draw_ice_fishing_tipup()),
        ("fa-snowbound-tuba-planter", (32, 32), draw_snowbound_tuba_planter()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()