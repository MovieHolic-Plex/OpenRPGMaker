import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {ramp: [hex_to_rgba(h) for h in shades] for ramp, shades in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for shades in C.values() for c in shades}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def ellipse_set(cx, cy, rx, ry, w=32, h=32):
    pts = set()
    for y in range(h):
        for x in range(w):
            val = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if val <= 1.0:
                pts.add((x, y))
    return pts


def interior_outline(region):
    out = set()
    for x, y in region:
        if (
            (x - 1, y) not in region
            or (x + 1, y) not in region
            or (x, y - 1) not in region
            or (x, y + 1) not in region
        ):
            out.add((x, y))
    return out


def dist_point_to_seg(px, py, x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    l2 = dx * dx + dy * dy
    if l2 == 0.0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
    proj_x = x1 + t * dx
    proj_y = y1 + t * dy
    return math.hypot(px - proj_x, py - proj_y)


def polyline_region(points, radius, w=32, h=32):
    pts = set()
    for y in range(h):
        for x in range(w):
            for i in range(len(points) - 1):
                x1, y1 = points[i]
                x2, y2 = points[i + 1]
                if dist_point_to_seg(x, y, x1, y1, x2, y2) <= radius:
                    pts.add((x, y))
                    break
    return pts


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode or dimensions {img.mode} {img.size}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_carrot_cake():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = random.Random(101)

    # 1. Soft opaque contact shadow under the low wooden board
    shadow_outer = ellipse_set(16.2, 23.8, 13.8, 6.2)
    shadow_inner = ellipse_set(16.0, 23.6, 12.6, 5.4)
    for x, y in shadow_outer:
        if y >= 24:
            put_px(img, x, y, C["asphalt"][0])
    for x, y in shadow_inner:
        if y >= 24:
            put_px(img, x, y, C["ink"][0])

    # 2. Low round wooden board (3/4 top-down ellipse + 2px front rim)
    board_top = ellipse_set(15.5, 21.3, 13.5, 5.9)
    board_side = set()
    for x, y in board_top:
        for dy in (1, 2):
            if (x, y + dy) not in board_top:
                board_side.add((x, y + dy))
    board_all = board_top | board_side

    for x, y in board_top:
        light_val = (15.5 - x) * 0.6 + (21.3 - y) * 0.9
        if light_val > 4.0:
            col = C["wood"][6]
        elif light_val > -2.0:
            col = C["wood"][5]
        elif light_val > -8.0:
            col = C["wood"][4]
        else:
            col = C["wood"][3]
        # Subtle wood plank seams & grain
        if y in (18, 22, 25):
            col = C["wood"][3] if light_val > -4.0 else C["wood"][2]
        elif (x * 3 + y * 5) % 11 == 0 and light_val > 0:
            col = C["wood"][6]
        put_px(img, x, y, col)

    for x, y in board_side:
        if x < 9:
            col = C["wood"][4]
        elif x < 16:
            col = C["wood"][3]
        elif x < 23:
            col = C["wood"][2]
        else:
            col = C["wood"][1]
        put_px(img, x, y, col)

    # Top bevel highlight along front edge of wooden board
    for x, y in board_top:
        if (x, y + 1) in board_side and x >= 3 and x <= 28:
            if x < 13:
                put_px(img, x, y, C["wood"][6])
            elif x < 21:
                put_px(img, x, y, C["wood"][5])
            else:
                put_px(img, x, y, C["wood"][3])

    for x, y in interior_outline(board_all):
        put_px(img, x, y, C["wood"][0])

    # Cake cast shadow on the wooden board top surface (including inside cut wedge)
    cake_base_footprint = ellipse_set(16.0, 20.0, 10.6, 4.7)
    for x, y in cake_base_footprint:
        if (x, y) in board_top and (x, y) not in interior_outline(board_all):
            put_px(img, x, y, C["wood"][2] if x < 18 else C["wood"][1])

    # 3. Round carrot cake with front V-wedge removed exposing two orange layers
    cake_full_top = ellipse_set(15.0, 11.5, 10.2, 4.6)

    def y_cut_line(x):
        if x <= 15:
            return int(round(11.0 + (15 - x) * 4.0 / 5.0))
        return int(round(11.0 + (x - 15) * 3.0 / 8.0))

    cake_top = set()
    for x, y in cake_full_top:
        if 10 <= x <= 23 and y > y_cut_line(x):
            continue
        cake_top.add((x, y))

    CAKE_H = 8
    cake_ext_wall = set()
    for x in range(32):
        col_ys = [y for (cx, y) in cake_top if cx == x]
        if not col_ys:
            continue
        # Exterior frosted cylinder appears on left flank (x <= 10) and right flank (x >= 23)
        if x <= 10 or x >= 23:
            y_front = max(col_ys)
            for dy in range(1, CAKE_H + 1):
                cake_ext_wall.add((x, y_front + dy))

    # Inner cut walls facing viewer (x = 11..14 left cut wall, x = 15 inner corner, x = 16..22 right cut wall)
    cut_walls = set()
    for x in range(11, 23):
        yc = y_cut_line(x)
        for dy in range(1, CAKE_H + 1):
            cut_walls.add((x, yc + dy))

    cake_body = cake_top | cake_ext_wall | cut_walls

    # Paint frosted exterior cylinder walls
    for x, y in cake_ext_wall:
        if x <= 7:
            col = C["cream"][5]
        elif x <= 9:
            col = C["cream"][4]
        elif x == 10:
            col = C["cream"][3]
        elif x == 23:
            col = C["cream"][3]
        elif x == 24:
            col = C["cream"][2]
        else:
            col = C["cream"][1]
        put_px(img, x, y, col)

    # Paint frosted top plane of cake
    for x, y in cake_top:
        d_light = (14.0 - x) * 0.7 + (11.0 - y) * 1.1
        if d_light > 3.5:
            col = C["cream"][6]
        elif d_light > -3.5:
            col = C["cream"][5]
        else:
            col = C["cream"][4]
        put_px(img, x, y, col)

    # Frosted outer silhouette outline (cream[0])
    frost_region = cake_top | cake_ext_wall
    for x, y in interior_outline(cake_body):
        if (x, y) in frost_region:
            put_px(img, x, y, C["cream"][0])

    # Crisp vertical edge where frosting stops at the V-cut on left (x=10) and right (x=23)
    for dy in range(0, CAKE_H + 1):
        put_px(img, 10, y_cut_line(10) + dy, C["cream"][0] if dy in (0, CAKE_H) else C["cream"][2])
        put_px(img, 23, y_cut_line(23) + dy, C["cream"][0] if dy in (0, CAKE_H) else C["cream"][2])

    # Paint the TWO exposed orange carrot-cake sponge layers & middle cream filling inside V-cut
    for x in range(11, 23):
        yc = y_cut_line(x)
        # Top icing lip overhanging the cut
        if x < 15:
            put_px(img, x, yc, C["cream"][4])
        elif x == 15:
            put_px(img, x, yc, C["cream"][3])
        else:
            put_px(img, x, yc, C["cream"][5] if x < 21 else C["cream"][4])

        for dy in range(1, CAKE_H + 1):
            py = yc + dy
            if dy in (1, 2, 3) or dy in (5, 6, 7):
                # Two distinct 3px-tall orange sponge layers
                if x < 15:
                    # Shaded left cut face (facing front-right)
                    base = C["orange"][2] if dy in (1, 5) else C["orange"][1]
                    if (x + dy * 2) % 4 == 0:
                        base = C["orange"][3]
                    put_px(img, x, py, base)
                elif x == 15:
                    # Central vertical corner crease
                    put_px(img, x, py, C["orange"][0] if dy in (3, 7) else C["orange"][1])
                else:
                    # Lit right cut face (facing front-left toward light)
                    base = C["orange"][4] if (dy in (1, 5) and x < 21) else C["orange"][3]
                    if (x * 3 + dy * 5) % 7 == 0:
                        base = C["orange"][2]  # walnut/carrot speck
                    elif (x + dy) % 5 == 0 and x < 21:
                        base = C["orange"][5]  # warm crumb highlight
                    put_px(img, x, py, base)
            elif dy == 4:
                # Middle cream cheese filling stripe separating the two orange layers
                if x < 15:
                    put_px(img, x, py, C["cream"][4])
                elif x == 15:
                    put_px(img, x, py, C["cream"][2])
                else:
                    put_px(img, x, py, C["cream"][6] if x < 20 else C["cream"][5])
            elif dy == CAKE_H:
                # Dark material outline along bottom of exposed sponge
                put_px(img, x, py, C["orange"][0])

    # Tiny orange cake crumbs on the exposed wooden board inside the cut wedge
    put_px(img, 16, 22, C["orange"][3])
    put_px(img, 17, 23, C["orange"][4])
    put_px(img, 20, 23, C["orange"][2])
    put_px(img, 13, 23, C["orange"][2])

    # Subtle frosting bevel highlight along upper-left rim of cake
    for x in range(7, 15):
        col_ys = [y for (cx, y) in cake_top if cx == x and (cx, y) not in interior_outline(cake_body)]
        if col_ys:
            put_px(img, x, min(col_ys), C["cream"][6])

    # 4. Chunky green icing tuft piped on top of the cake
    # Soft occlusion ring on frosting underneath tuft
    for ox, oy in [(11, 9), (12, 9), (13, 9), (14, 9), (15, 9), (16, 9), (17, 9), (18, 9)]:
        if (ox, oy) in cake_top:
            put_px(img, ox, oy, C["cream"][3])

    tuft_left = ellipse_set(11.8, 6.8, 2.3, 1.9)
    tuft_right = ellipse_set(17.2, 6.8, 2.3, 1.9)
    tuft_center = ellipse_set(14.5, 5.5, 2.5, 2.8)
    tuft_all = tuft_left | tuft_right | tuft_center

    for x, y in tuft_all:
        # Shade each piped lobe individually for chunky 3D icing volume
        if (x, y) in tuft_center:
            lx, ly = x - 14.5, y - 5.5
        elif (x, y) in tuft_left:
            lx, ly = x - 11.8, y - 6.8
        else:
            lx, ly = x - 17.2, y - 6.8

        score = -lx * 0.9 - ly * 1.1
        if score > 1.2:
            col = C["green"][5]
        elif score > 0.1:
            col = C["green"][4]
        elif score > -0.9:
            col = C["green"][3]
        else:
            col = C["green"][2]
        put_px(img, x, y, col)

    # Crease definition between center tuft dollop and side leaves
    for cy in (6, 7):
        put_px(img, 12, cy, C["green"][2])
        put_px(img, 17, cy, C["green"][1])
    put_px(img, 14, 4, C["green"][5])
    put_px(img, 13, 4, C["green"][5])
    put_px(img, 11, 6, C["green"][5])
    put_px(img, 16, 6, C["green"][4])

    for x, y in interior_outline(tuft_all):
        put_px(img, x, y, C["green"][0])

    # Keep RNG touched cleanly
    _ = rng.randint(0, 1)
    return img


def draw_bread_roll(img, cx, cy, rx, ry, slash_dir=1):
    roll = ellipse_set(cx, cy, rx, ry)
    for x, y in roll:
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        light = -nx * 0.75 - ny * 0.95
        if light > 0.65:
            col = C["yellow"][4]
        elif light > 0.20:
            col = C["orange"][4]
        elif light > -0.25:
            col = C["orange"][3]
        elif light > -0.65:
            col = C["orange"][2]
        else:
            col = C["orange"][1]
        put_px(img, x, y, col)

    for x, y in interior_outline(roll):
        put_px(img, x, y, C["orange"][0])

    # Scored pale golden bake slash across top dome of roll
    icx, icy = int(round(cx)), int(round(cy)) - 1
    for step in (-1, 0, 1):
        sx = icx + step * slash_dir
        sy = icy + (0 if step == 0 else (1 if step * slash_dir > 0 else 0))
        if (sx, sy) in roll and (sx, sy) not in interior_outline(roll):
            put_px(img, sx, sy, C["yellow"][5])
        if (sx, sy + 1) in roll and (sx, sy + 1) not in interior_outline(roll):
            put_px(img, sx, sy + 1, C["orange"][3])


def draw_pretzel_basket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(202)

    # 1. Contact shadow beneath shallow oval basket
    for x in range(6, 26):
        put_px(img, x, 30, C["ink"][0] if 8 <= x <= 23 else C["asphalt"][0])
    for x in range(9, 23):
        put_px(img, x, 29, C["ink"][0])

    # 2. Back rim and dark interior cavity of shallow oval wicker basket
    rim_outer = ellipse_set(15.5, 20.2, 13.5, 4.8)
    rim_inner = ellipse_set(15.5, 20.2, 11.3, 3.3)

    for x, y in rim_outer:
        if y <= 21:
            if (x, y) in rim_inner:
                put_px(img, x, y, C["cha"][0] if y < 19 else C["cha"][1])
            else:
                twist = (x + y) % 3
                if x < 16:
                    col = C["cha"][6] if twist == 0 else C["cha"][5]
                else:
                    col = C["cha"][5] if twist == 0 else C["cha"][3]
                put_px(img, x, y, col)

    for x, y in interior_outline(rim_outer):
        if y <= 21:
            put_px(img, x, y, C["cha"][0])

    # 3. Thick wicker handle struts & broad pretzel twist above the basket
    # Under-strand (left strut -> left pretzel lobe -> diagonal down-right) + bottom pretzel bar
    under_pts = [
        (3.8, 19.5),
        (3.8, 14.5),
        (4.8, 9.5),
        (5.4, 5.4),
        (7.5, 2.7),
        (11.0, 2.5),
        (13.8, 4.1),
        (15.5, 6.2),
        (18.0, 9.2),
        (20.6, 11.2),
    ]
    belly_pts = [
        (5.1, 8.8),
        (7.5, 11.0),
        (11.5, 11.8),
        (15.5, 12.0),
        (19.5, 11.8),
        (23.5, 11.0),
        (25.9, 8.8),
    ]
    over_pts = [
        (27.2, 19.5),
        (27.2, 14.5),
        (26.2, 9.5),
        (25.6, 5.4),
        (23.5, 2.7),
        (20.0, 2.5),
        (17.2, 4.1),
        (15.5, 6.2),
        (13.0, 9.2),
        (10.4, 11.2),
    ]

    R = 1.56
    reg_under = polyline_region(under_pts, R) | polyline_region(belly_pts, R)
    reg_over_full = polyline_region(over_pts, R)
    # Combined handle silhouette plus explicit over-crossing strand in center knot
    reg_base = reg_under | reg_over_full
    knot_window = {(x, y) for x in range(12, 20) for y in range(4, 11)}
    reg_over_knot = reg_over_full & knot_window

    def shade_wicker_rope(region, is_over=False):
        out = interior_outline(region)
        for x, y in region:
            if (x, y) in out:
                put_px(img, x, y, C["cha"][0])
                continue
            # Braided wicker rib pattern + top-left cylindrical lighting
            braid = (x + y) % 3
            top_lit = (x, y - 1) in out or (x - 1, y) in out
            bot_shd = (x, y + 1) in out or (x + 1, y) in out
            if top_lit and x < 22:
                col = C["cha"][7] if (braid == 0 and x < 16) else C["cha"][6]
            elif bot_shd:
                col = C["cha"][3] if x < 16 else C["cha"][2]
            else:
                if braid == 0:
                    col = C["cha"][6] if x < 17 else C["cha"][5]
                elif braid == 1:
                    col = C["cha"][5] if x < 17 else C["cha"][4]
                else:
                    col = C["cha"][3] if not is_over else C["cha"][4]
            put_px(img, x, y, col)

    shade_wicker_rope(reg_base, is_over=False)

    # Darken under-strand slightly right beside the central over-twist for crisp overlap depth
    for x, y in reg_under & knot_window:
        if (x, y) not in reg_over_knot and (x, y) not in interior_outline(reg_base):
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                if (x + dx, y + dy) in reg_over_knot:
                    put_px(img, x, y, C["cha"][1])
                    break

    # Paint the overlapping central pretzel twist strand on top
    out_over = interior_outline(reg_over_knot)
    for x, y in reg_over_knot:
        # Only draw dark outline along the sides crossing over the under-strand, keeping ends seamless
        is_side_edge = (x, y) in out_over and 5 <= y <= 9 and 13 <= x <= 18
        if (x, y) in interior_outline(reg_base) or is_side_edge:
            put_px(img, x, y, C["cha"][0])
        else:
            braid = (x - y) % 3
            if braid == 0:
                put_px(img, x, y, C["cha"][7] if x <= 16 else C["cha"][6])
            elif braid == 1:
                put_px(img, x, y, C["cha"][5])
            else:
                put_px(img, x, y, C["cha"][4])

    # 4. Three plump golden bread rolls nestled inside the shallow basket
    # Back-center roll first, then front-left and front-right rolls
    draw_bread_roll(img, 15.5, 17.2, 5.2, 3.4, slash_dir=1)
    draw_bread_roll(img, 9.8, 19.8, 5.2, 3.6, slash_dir=1)
    draw_bread_roll(img, 21.2, 19.8, 5.2, 3.6, slash_dir=-1)

    # 5. Front shallow woven wicker bowl & braided front rim overlapping bottom of rolls
    bowl_region = set()
    front_rim_band = set()
    for x in range(2, 30):
        nx = (x - 15.5) / 13.5
        if abs(nx) > 1.0:
            continue
        # Front arc of the oval basket rim
        y_rim_center = 20.2 + 4.5 * math.sqrt(max(0.0, 1.0 - nx * nx))
        y_rim_top = int(round(y_rim_center - 1.1))
        y_rim_bot = int(round(y_rim_center + 0.9))
        # Shallow bowl bottom curve
        y_bowl_bot = int(round(29.2 - 8.2 * (nx * nx)))

        for y in range(y_rim_top, y_rim_bot + 1):
            if y >= 20:
                front_rim_band.add((x, y))
        for y in range(y_rim_bot + 1, y_bowl_bot + 1):
            if y >= 21:
                bowl_region.add((x, y))

    front_basket = front_rim_band | bowl_region

    # Woven wicker checkerboard texture on shallow front bowl
    for x, y in bowl_region:
        cell_x = (x + (2 if (y % 2 == 1) else 0)) // 3
        is_ridge = ((x + (2 if (y % 2 == 1) else 0)) % 3) != 0
        horiz_Light = 15.5 - x
        if horiz_Light > 5:
            col = C["cha"][6] if is_ridge else C["cha"][4]
        elif horiz_Light > -3:
            col = C["cha"][5] if is_ridge else C["cha"][3]
        elif horiz_Light > -9:
            col = C["cha"][4] if is_ridge else C["cha"][2]
        else:
            col = C["cha"][2] if is_ridge else C["cha"][1]
        if (cell_x + y) % 4 == 0 and not is_ridge:
            col = C["cha"][1]
        put_px(img, x, y, col)

    # Rolled braided wicker front rim
    for x, y in front_rim_band:
        twist = (x + y) % 3
        if x < 11:
            col = C["cha"][7] if twist == 0 else C["cha"][6]
        elif x < 20:
            col = C["cha"][6] if twist == 0 else C["cha"][5]
        else:
            col = C["cha"][5] if twist == 0 else C["cha"][3]
        put_px(img, x, y, col)

    # Dark wicker outline around front rim & shallow bowl
    for x, y in interior_outline(front_basket):
        put_px(img, x, y, C["cha"][0])
    # Groove line separating rolled front rim from woven bowl below
    for x, y in front_rim_band:
        if (x, y + 1) in bowl_region and (x, y) not in interior_outline(front_basket):
            put_px(img, x, y + 1, C["cha"][2] if x < 16 else C["cha"][1])

    _ = rng.randint(0, 1)
    return img


def draw_boot_jug():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = random.Random(303)

    # 1. Contact shadow beneath broad boot sole
    shadow_pts = (
        ellipse_set(12.0, 27.5, 7.0, 2.7)
        | ellipse_set(22.5, 27.0, 7.2, 3.0)
    )
    for x, y in shadow_pts:
        if y >= 27:
            put_px(img, x, y, C["ink"][0] if 8 <= x <= 27 and y <= 29 else C["asphalt"][0])

    # 2. Broad boot sole (top welt shelf in 3/4 view + thick heel block & forefoot sole)
    sole_heel_top = ellipse_set(12.2, 24.5, 6.2, 3.2)
    sole_fore_top = ellipse_set(22.2, 24.0, 7.2, 3.6)
    sole_bridge = {(x, y) for x in range(13, 21) for y in range(22, 27)}
    sole_top = sole_heel_top | sole_fore_top | sole_bridge
    # Upturned toe curve lifts right tip of sole slightly
    sole_top = {(x, y - (1 if x >= 27 else 0)) for (x, y) in sole_top if x <= 29}

    sole_side = set()
    for x, y in sole_top:
        for dy in (1, 2):
            ny = y + dy
            # Distinct cobbler arch step between heel block (x <= 15) and forefoot sole (x >= 18)
            if 16 <= x <= 17 and dy == 2 and ny >= 28:
                continue
            if (x, ny) not in sole_top:
                sole_side.add((x, ny))
    sole_all = sole_top | sole_side

    for x, y in sole_top:
        if x < 14:
            col = C["wood"][5]
        elif x < 22:
            col = C["wood"][4]
        else:
            col = C["wood"][3]
        put_px(img, x, y, col)

    for x, y in sole_side:
        if x < 12:
            col = C["darkwood"][3]
        elif x <= 15:
            col = C["darkwood"][2]
        elif x <= 17:
            col = C["darkwood"][1]
        elif x < 24:
            col = C["darkwood"][2]
        else:
            col = C["darkwood"][1]
        put_px(img, x, y, col)

    for x, y in interior_outline(sole_all):
        put_px(img, x, y, C["darkwood"][0])

    # Welt stitching dots along projecting upper edge of broad boot sole
    for x, y in sole_top:
        if (x, y + 1) in sole_side and (x, y) not in interior_outline(sole_all):
            if x % 2 == 0:
                put_px(img, x, y, C["cha"][6])
            else:
                put_px(img, x, y, C["wood"][4] if x < 20 else C["wood"][3])

    # 3. Oversized heel loop protruding from upper-left back of boot shaft
    loop_outer = set()
    loop_hole = set()
    for y in range(5, 17):
        for x in range(2, 11):
            # Rounded D-shaped oversized ceramic heel loop
            d_out = ((x - 6.8) / 4.6) ** 2 + ((y - 10.5) / 5.4) ** 2
            d_in = ((x - 6.8) / 2.3) ** 2 + ((y - 10.5) / 2.8) ** 2
            if d_out <= 1.0:
                if d_in <= 1.0 and x <= 8:
                    loop_hole.add((x, y))
                else:
                    loop_outer.add((x, y))

    for x, y in loop_outer:
        light = (7.0 - x) * 0.6 + (10.5 - y) * 0.8
        if light > 3.2:
            col = C["green"][5]
        elif light > 1.0:
            col = C["green"][4]
        elif light > -1.5:
            col = C["green"][3]
        else:
            col = C["green"][2]
        put_px(img, x, y, col)

    for x, y in interior_outline(loop_outer):
        put_px(img, x, y, C["green"][0])

    # 4. Green glazed boot jug body (shaft + sloping instep + upturned toe)
    boot_body = set()

    # Vertical shaft with subtle organic ankle curve
    for y in range(7, 25):
        x_left = 9 if y < 16 else (10 if y < 19 else 9)
        x_right = 20 if y < 13 else 19
        if y >= 23:
            # Rounded base of heel sitting on broad sole
            heel_cap = ellipse_set(14.5, 22.5, 5.8, 3.0)
            for hx in range(8, 21):
                if (hx, y) in heel_cap:
                    boot_body.add((hx, y))
        else:
            for x in range(x_left, x_right + 1):
                boot_body.add((x, y))

    # Foot / vamp / instep extending right into upturned toe
    vamp_pts = [
        (16.0, 19.5),
        (19.5, 19.8),
        (23.0, 20.0),
        (25.8, 18.2),
        (26.8, 16.2),
    ]
    boot_body |= polyline_region(vamp_pts, 4.3)
    # Rounded heel-to-forefoot lower belly resting firmly on the broad sole
    boot_body |= ellipse_set(19.5, 22.2, 6.8, 3.2)
    boot_body |= ellipse_set(24.2, 21.0, 4.3, 3.6)
    # Upturned toe bulb rising on the right (x: 23..29, y: 13..21)
    toe_upturn = ellipse_set(26.0, 17.2, 3.4, 4.1)
    boot_body |= toe_upturn

    # Carve pouring notch silhouette right into the crown/tip of the upturned toe
    notch_cutout = {(28, 13), (29, 13), (28, 14), (29, 14), (29, 15)}
    boot_body -= notch_cutout
    # Ensure jutting lower pouring spout lip at (28..29, 16..18) and upper peak at (25..27, 13..14)
    for px_pt in [(25, 13), (26, 13), (27, 13), (25, 14), (26, 14), (27, 14), (28, 16), (29, 16), (28, 17), (29, 17), (28, 18)]:
        boot_body.add(px_pt)

    # Keep boot body strictly above sole's outer rim so the broad sole ledge stays visible
    clipped_boot = set()
    for x, y in boot_body:
        if y <= 25 and not (x >= 27 and y >= 23):
            clipped_boot.add((x, y))
    boot_body = clipped_boot

    # Shade green glazed boot body (3/4 top-down vamp top plane + cylindrical shaft + specular gloss)
    boot_outline = interior_outline(boot_body)
    for x, y in boot_body:
        if (x, y) in boot_outline:
            put_px(img, x, y, C["green"][0])
            continue

        if x <= 19 and y < 17:
            # Cylindrical vertical jug shaft (top-left lit)
            nx = (x - 14.5) / 5.5
            if nx < -0.45:
                col = C["green"][4]
            elif nx < 0.25:
                col = C["green"][3]
            elif nx < 0.68:
                col = C["green"][2]
            else:
                col = C["green"][1]
        else:
            # Foot & upturned toe: top vamp plane (y <= 19) clearly brighter than front-right lower face
            top_factor = (19.8 - y) * 0.8 + (22.0 - x) * 0.25
            if top_factor > 2.0:
                col = C["green"][4]
            elif top_factor > -0.6:
                col = C["green"][3]
            elif top_factor > -2.5:
                col = C["green"][2]
            else:
                col = C["green"][1]
        put_px(img, x, y, col)

    # Re-stitch clean connection between heel loop arms and left shaft wall
    for y_join in (6, 7, 14, 15):
        if (9, y_join) in boot_body and (8, y_join) in loop_outer:
            put_px(img, 9, y_join, C["green"][3] if y_join < 10 else C["green"][2])

    # Sculpt the 3D pouring notch channel in the upturned toe tip
    # Dark recessed interior channel inside the V-notch
    for nx, ny in [(26, 15), (27, 15), (27, 16)]:
        put_px(img, nx, ny, C["ink"][0] if ny == 15 else C["green"][0])
    put_px(img, 26, 16, C["green"][1])
    # Highlighted glazed pouring lips flanking the notch (upper-back peak & lower-front spout lip)
    put_px(img, 25, 14, C["green"][5])
    put_px(img, 26, 14, C["green"][4])
    put_px(img, 27, 17, C["green"][5])
    put_px(img, 28, 17, C["green"][4])
    put_px(img, 28, 15, C["green"][0])

    # 5. Open cuff at the top of the cider jug (thick glazed collar + dark hollow interior in 3/4 view)
    cuff_collar = ellipse_set(14.5, 6.4, 6.4, 3.4)
    cuff_band = {(x, y + 1) for (x, y) in cuff_collar}
    cuff_all = cuff_collar | cuff_band
    cuff_hollow = ellipse_set(14.5, 6.1, 4.2, 1.9)

    for x, y in cuff_all:
        if (x, y) in cuff_collar:
            light = (14.5 - x) * 0.5 + (6.4 - y) * 1.1
            if light > 2.2:
                col = C["green"][5]
            elif light > -0.8:
                col = C["green"][4]
            elif light > -3.2:
                col = C["green"][3]
            else:
                col = C["green"][2]
        else:
            col = C["green"][2] if x < 16 else C["green"][1]
        put_px(img, x, y, col)

    for x, y in interior_outline(cuff_all):
        put_px(img, x, y, C["green"][0])

    # Open cuff hollow interior (dark top-left inner wall, subtle bounce light on lower-right inner wall)
    hollow_out = interior_outline(cuff_hollow)
    for x, y in cuff_hollow:
        if y <= 5 or x <= 12:
            col = C["ink"][0]
        elif x <= 15 and y == 6:
            col = C["green"][0]
        elif x >= 16 and y >= 6:
            col = C["green"][2] if (x >= 17 and y == 7) else C["green"][1]
        else:
            col = C["green"][0]
        put_px(img, x, y, col)

    # Crisp glazed inner rim bevel around the open cuff mouth
    for x, y in hollow_out:
        if y >= 7:
            put_px(img, x, y, C["green"][4] if x < 16 else C["green"][3])

    # 6. Glossy ceramic glaze specular highlights on shaft, cuff, and instep
    for gy in range(11, 19):
        put_px(img, 11, gy, C["green"][5])
    put_px(img, 11, 12, C["cream"][6])
    put_px(img, 11, 13, C["cream"][6])
    put_px(img, 10, 4, C["cream"][6])
    # Specular gleam curving across top plane of boot vamp/instep
    for gx, gy in [(17, 17), (18, 17), (19, 17), (20, 17), (21, 17), (22, 16), (23, 16)]:
        put_px(img, gx, gy, C["green"][5])
    put_px(img, 19, 17, C["cream"][6])

    # Subtle ankle fold crease in glaze
    put_px(img, 17, 15, C["green"][2])
    put_px(img, 18, 15, C["green"][2])
    _ = draw
    _ = rng.randint(0, 1)
    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-carrot-cake": draw_carrot_cake(),
        "fa-market-pretzel-basket": draw_pretzel_basket(),
        "fa-market-boot-jug": draw_boot_jug(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()