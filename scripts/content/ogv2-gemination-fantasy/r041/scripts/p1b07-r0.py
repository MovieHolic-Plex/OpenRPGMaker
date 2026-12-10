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
VALID_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px_access = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, col)

    def rect(self, x1, y1, x2, y2, fill=None, outline=None):
        if fill is not None:
            for y in range(y1, y2 + 1):
                for x in range(x1, x2 + 1):
                    self.px(x, y, fill)
        if outline is not None:
            self.hline(x1, x2, y1, outline)
            self.hline(x1, x2, y2, outline)
            self.vline(x1, y1, y2, outline)
            self.vline(x2, y1, y2, outline)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    pix = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_pie_dish_sled():
    """
    fa-lodge-stoneware-pie-dish (32x32):
    A shallow wooden hand sled carries one broad berry pie,
    with a wedge missing from the fluted crust to expose its purple filling.
    """
    c = Canvas(32, 32)
    wood = PAL["wood"]
    conc = PAL["concrete"]
    tile = PAL["tile"]
    org = PAL["orange"]
    ink = PAL["ink"]
    asph = PAL["asphalt"]
    rt = PAL["rooftile"]
    pink = PAL["pink"]

    # 1. Ground contact shadow under sled runners and bed
    c.hline(5, 29, 30, ink[0])
    c.px(4, 30, asph[1])
    c.px(30, 30, asph[1])
    c.hline(3, 5, 29, asph[1])
    c.px(2, 28, asph[1])
    c.hline(6, 28, 27, ink[0])
    c.hline(6, 28, 26, asph[0])

    # 2. Back sled runner (curved left nose + rear tail)
    back_nose = [
        (5, 14, wood[3]), (5, 15, wood[0]),
        (4, 12, wood[0]), (4, 13, wood[5]), (4, 14, wood[0]),
        (3, 10, wood[0]), (3, 11, wood[5]), (3, 12, wood[4]), (3, 13, wood[0]),
        (2, 10, wood[0]), (2, 11, wood[6]), (2, 12, wood[0]),
    ]
    for x, y, col in back_nose:
        c.px(x, y, col)
    # Rear tip of back runner
    c.rect(29, 17, 30, 19, fill=wood[3], outline=wood[0])
    c.px(29, 18, wood[4])

    # Pull-handle crossbar connecting back runner tip (2,11) to front runner tip (1,19)
    handle_pts = [
        (2, 12, wood[6]), (3, 12, wood[0]),
        (2, 13, wood[5]), (3, 13, wood[0]),
        (1, 13, wood[0]), (1, 14, wood[0]), (2, 14, wood[5]), (3, 14, wood[0]),
        (1, 15, wood[6]), (2, 15, wood[3]), (0, 15, wood[0]), (3, 15, wood[0]),
        (0, 16, wood[0]), (1, 16, wood[5]), (2, 16, wood[0]),
        (0, 17, wood[0]), (1, 17, wood[5]), (2, 17, wood[0]),
        (0, 18, wood[0]), (1, 18, wood[4]), (2, 18, wood[0]),
    ]
    for x, y, col in handle_pts:
        c.px(x, y, col)

    # 3. Shallow wooden hand sled deck & low rails (x=5..29, y=11..25)
    # Back rail
    c.hline(5, 29, 11, wood[0])
    c.hline(6, 28, 12, wood[5])
    # Slatted wooden bed (3 horizontal planks)
    for y in range(13, 23):
        for x in range(6, 29):
            if y in (16, 19):
                c.px(x, y, wood[2])
            else:
                shade = wood[5] if x < 13 else (wood[4] if x < 23 else wood[3])
                c.px(x, y, shade)
    # Left and right shallow end-cleats of sled tray
    c.vline(5, 11, 25, wood[0])
    c.vline(6, 12, 23, wood[6])
    c.px(6, 16, wood[3])
    c.px(6, 19, wood[3])
    c.vline(28, 12, 23, wood[3])
    c.vline(29, 11, 25, wood[0])

    # Front shallow side rail (y=23..25)
    c.hline(6, 28, 23, wood[5])
    c.hline(6, 16, 23, wood[6])
    c.hline(6, 18, 24, wood[3])
    c.hline(19, 28, 24, wood[2])
    c.hline(5, 29, 25, wood[0])

    # Runner struts/blocks between sled bed (y=25) and front runner (y=28)
    for sx in (8, 17, 25):
        c.vline(sx - 1, 26, 27, wood[0])
        c.vline(sx, 26, 27, wood[4])
        c.vline(sx + 1, 26, 27, wood[2])
        c.vline(sx + 2, 26, 27, wood[0])

    # Front sled runner blade (y=28..29) + curved front nose on left (x=1..5, y=18..28)
    c.hline(5, 29, 28, wood[4])
    c.hline(5, 14, 28, wood[5])
    c.hline(5, 29, 29, wood[0])
    # Rear runner kick-up
    c.px(30, 27, wood[4])
    c.px(30, 26, wood[0])
    c.px(30, 28, wood[0])
    c.px(29, 27, wood[0])

    front_nose = [
        (4, 27, wood[5]), (4, 28, wood[3]), (4, 29, wood[0]), (5, 27, wood[0]),
        (3, 26, wood[5]), (3, 27, wood[3]), (3, 28, wood[0]), (4, 26, wood[0]),
        (2, 24, wood[5]), (2, 25, wood[5]), (2, 26, wood[2]), (2, 27, wood[0]), (3, 24, wood[0]), (3, 25, wood[0]),
        (1, 19, wood[6]), (1, 20, wood[6]), (1, 21, wood[5]), (1, 22, wood[5]), (1, 23, wood[4]), (1, 24, wood[0]),
        (0, 19, wood[0]), (0, 20, wood[0]), (0, 21, wood[0]), (0, 22, wood[0]), (0, 23, wood[0]),
        (2, 19, wood[0]), (2, 20, wood[0]), (2, 21, wood[0]), (2, 22, wood[0]), (2, 23, wood[0]),
    ]
    for x, y, col in front_nose:
        c.px(x, y, col)

    # Contact shadow of stoneware dish on the wooden sled slats
    for y in range(14, 23):
        for x in range(7, 28):
            dx = (x - 17.5) / 9.4
            dy = (y - 15.2) / 6.8
            if dx * dx + dy * dy <= 1.0:
                if y < 23:
                    c.px(x, y, wood[1] if dx < 0 else wood[0])

    # 4. Stoneware Pie Dish (3/4 bowl body + rim + interior cavity)
    cx, cy_top = 17.5, 10.5
    # Exterior stoneware wall from rim (cy=11.0, rx=9.6, ry=7.4) down to base (cy=14.0, rx=8.3, ry=6.6)
    dish_mask = set()
    for y in range(3, 23):
        for x in range(7, 29):
            inside = False
            for step in range(9):
                t = step / 8.0
                cy_s = 10.8 + t * 3.1
                rx_s = 9.7 - t * 1.4
                ry_s = 7.4 - t * 0.8
                nx = (x - cx) / rx_s
                ny = (y - cy_s) / ry_s
                if nx * nx + ny * ny <= 1.0:
                    inside = True
                    break
            if inside:
                dish_mask.add((x, y))

    # Fill exterior stoneware wall with top-left cylindrical shading + lodge blue band
    for (x, y) in dish_mask:
        has_out = any((x + dx, y + dy) not in dish_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if has_out:
            c.px(x, y, conc[0])
        else:
            # Distance from bottom edge at this x
            bot_y = max(yy for (xx, yy) in dish_mask if xx == x)
            dist_bot = bot_y - y
            nx = (x - cx) / 9.7
            if dist_bot == 2 and y >= 15:
                # Classic lodge blue stoneware stripe
                col = tile[4] if nx < -0.25 else (tile[3] if nx < 0.35 else tile[2])
            else:
                if nx < -0.4:
                    col = conc[6]
                elif nx < 0.05:
                    col = conc[5]
                elif nx < 0.45:
                    col = conc[4]
                else:
                    col = conc[2] if dist_bot <= 1 else conc[3]
            c.px(x, y, col)

    # Interior floor & inner wall of stoneware dish (visible inside missing wedge)
    for y in range(4, 20):
        for x in range(8, 28):
            nx_rim = (x - cx) / 9.1
            ny_rim = (y - 10.8) / 6.8
            if nx_rim * nx_rim + ny_rim * ny_rim <= 1.0:
                nx_flr = (x - cx) / 7.8
                ny_flr = (y - 13.3) / 5.5
                if nx_flr * nx_flr + ny_flr * ny_flr <= 1.0:
                    c.px(x, y, conc[5] if x < 22 else conc[4])
                else:
                    # Inner stoneware rim/wall
                    c.px(x, y, conc[6] if y <= 11 else conc[3])

    # 5. Broad Berry Pie with Missing Front-Right Wedge
    # Missing wedge sector in aspect-normalized coordinates around vertex (17.0, 10.5)
    vx, vy = 17.0, 10.5
    rx_pie, ry_pie = 9.5, 7.3

    def in_missing_wedge(px_x, px_y):
        dx = px_x - vx
        dy = (px_y - vy) * (rx_pie / ry_pie)
        if dx <= 0 and dy <= 0:
            return False
        ang = math.degrees(math.atan2(dy, dx))
        return -10.0 <= ang <= 64.0

    pie_top = set()
    for y in range(2, 19):
        for x in range(8, 28):
            nx = (x - cx) / rx_pie
            ny = (y - cy_top) / ry_pie
            if nx * nx + ny * ny <= 1.0 and not in_missing_wedge(x, y):
                pie_top.add((x, y))

    # First draw vertical 3D cut walls of purple berry filling + bottom crust inside the wedge
    # Upper/back cut wall (faces viewer directly along ang = -10 deg, x = 17..26)
    for x in range(17, 26):
        top_ys = [yy for (xx, yy) in pie_top if xx == x and yy <= 12]
        if not top_ys:
            continue
        y_cut = max(top_ys)
        max_depth = 4 if x <= 23 else 3
        for d in range(1, max_depth + 1):
            yy = y_cut + d
            # Stay inside dish cavity
            if ((x - cx) / 8.5) ** 2 + ((yy - 13.0) / 6.0) ** 2 > 1.08:
                continue
            if d == max_depth:
                c.px(x, yy, org[2] if x < 23 else rt[1])
            elif d == 1:
                c.px(x, yy, ink[1] if x % 2 == 0 else rt[1])
            else:
                # Plump purple berries with specular highlights
                if (x, d) in ((19, 2), (22, 2), (20, 3)):
                    c.px(x, yy, pink[3])
                elif (x, d) in ((18, 2), (21, 3), (23, 2), (24, 2)):
                    c.px(x, yy, pink[2])
                else:
                    c.px(x, yy, pink[1] if (x + d) % 2 == 0 else rt[1])

    # Left/lower cut wall along ang = +64 deg (from (17,11) down-right to (21,17))
    for y in range(11, 18):
        row_xs = [xx for (xx, yy) in pie_top if yy == y and xx >= 16]
        if not row_xs:
            continue
        x_edge = max(row_xs)
        is_rim = ((x_edge - cx) / rx_pie) ** 2 + ((y - cy_top) / ry_pie) ** 2 > 0.58
        for d in range(1, 4):
            yy = y + d
            xx = x_edge + 1
            if ((xx - cx) / 8.7) ** 2 + ((yy - 13.0) / 6.1) ** 2 > 1.05:
                continue
            if is_rim:
                c.px(xx, yy, org[3] if d == 1 else (org[2] if d == 2 else org[1]))
            else:
                if d == 3:
                    c.px(xx, yy, org[2])
                elif (xx + yy) % 3 == 0:
                    c.px(xx, yy, pink[2])
                else:
                    c.px(xx, yy, pink[1] if d == 2 else ink[1])

    # Small berry syrup pool & berry crumb on the exposed stoneware dish floor
    c.px(21, 14, rt[1])
    c.px(22, 14, pink[1])
    c.px(23, 14, pink[2])
    c.px(22, 15, rt[1])
    c.px(24, 15, pink[2])

    # Draw intact top pie crust & fluted scalloped perimeter
    for (x, y) in sorted(pie_top, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / rx_pie
        ny = (y - cy_top) / ry_pie
        r2 = nx * nx + ny * ny
        is_outer_edge = any((x + dx, y + dy) not in pie_top for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        adj_to_wedge = any(
            (x + dx, y + dy) not in pie_top and in_missing_wedge(x + dx, y + dy)
            and ((x + dx - cx) / rx_pie) ** 2 + ((y + dy - cy_top) / ry_pie) ** 2 <= 1.05
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )

        if is_outer_edge and not adj_to_wedge:
            # Dark crust outline on exterior silhouette, warm toasted outline against front stoneware rim
            if y <= 12 or x <= 9 or x >= 26:
                c.px(x, y, org[0])
            else:
                c.px(x, y, org[1])
        elif adj_to_wedge:
            # Crisp golden sliced pastry edge bordering the missing wedge
            c.px(x, y, org[5] if y <= 12 else org[4])
        elif r2 >= 0.56:
            # Fluted / crimped pie crust border (~15 scallops around perimeter)
            ang = math.atan2(ny, nx)
            flute = math.sin(ang * 15.0)
            light_bias = -0.55 * nx - 0.55 * ny
            val = light_bias + 0.38 * flute
            if val > 0.35:
                c.px(x, y, org[5])
            elif val > 0.0:
                c.px(x, y, org[4])
            elif val > -0.35:
                c.px(x, y, org[3])
            else:
                c.px(x, y, org[2])
        elif r2 >= 0.46:
            # Subtle crimped inner ring groove
            c.px(x, y, org[3] if (nx + ny) < -0.2 else org[2])
        else:
            # Golden domed inner pastry crust
            light = -0.6 * nx - 0.65 * ny
            if light > 0.32:
                c.px(x, y, org[5])
            elif light > -0.15:
                c.px(x, y, org[4])
            else:
                c.px(x, y, org[3])

    # Steam vent slits in intact top crust showing purple berry filling underneath
    vents = [
        [(13, 8, ink[1]), (14, 8, pink[1]), (14, 7, org[5]), (13, 9, org[2])],
        [(12, 11, rt[1]), (13, 12, pink[2]), (12, 12, org[2])],
        [(16, 6, ink[1]), (17, 6, pink[1]), (16, 5, org[5])],
    ]
    for vent in vents:
        for vx_p, vy_p, col in vent:
            if (vx_p, vy_p) in pie_top:
                c.px(vx_p, vy_p, col)

    # Highlight on exposed stoneware rim along the missing wedge outer edge
    for x, y in ((26, 11), (26, 12), (26, 13), (25, 14), (25, 15), (24, 16), (23, 17)):
        if c.get(x, y) != conc[0]:
            c.px(x, y, conc[5] if y < 15 else conc[4])

    return c.img


def draw_hunters_duffel_bench():
    """
    fa-hunters-duffel-bench (48x32):
    A long tan leather duffel sits in a four-legged pine cradle,
    with a flat padded top and two broad straps wrapping its rounded ends.
    """
    c = Canvas(48, 32)
    cedar = PAL["cedar"]      # Tan leather duffel
    wood = PAL["wood"]        # Broad dark leather end-straps
    yel = PAL["yellow"]       # Brass strap buckles
    straw = PAL["straw"]      # Pine cradle outlines & shadows
    cream = PAL["cream"]      # Blond pine highlights & grain
    ink = PAL["ink"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadows under the four legs & beneath cradle
    # Back-left and back-right foot shadows
    c.hline(4, 8, 26, asph[1])
    c.hline(5, 7, 26, ink[0])
    c.hline(39, 43, 26, asph[1])
    c.hline(40, 42, 26, ink[0])
    # Front-left and front-right foot shadows
    c.hline(8, 13, 30, asph[1])
    c.hline(9, 12, 30, ink[0])
    c.hline(8, 13, 29, asph[0])
    c.hline(34, 39, 30, asph[1])
    c.hline(35, 38, 30, ink[0])
    c.hline(34, 39, 29, asph[0])
    # Ambient shadow linking underneath the bench
    c.hline(13, 34, 29, asph[1])
    c.hline(16, 31, 29, asph[0])

    # 2. Back legs and side trestle stretchers of the four-legged pine cradle
    # Back-left leg (x=5..7, y=17..25)
    c.rect(5, 17, 7, 25, fill=straw[2], outline=straw[0])
    c.vline(6, 18, 24, cream[2])
    # Left side stretcher connecting back-left leg to front-left leg
    c.rect(7, 22, 9, 24, fill=straw[2], outline=straw[0])
    c.px(8, 23, cream[2])

    # Back-right leg (x=40..42, y=17..25)
    c.rect(40, 17, 42, 25, fill=straw[1], outline=straw[0])
    c.vline(41, 18, 24, straw[2])
    # Right side stretcher connecting back-right leg to front-right leg
    c.rect(38, 22, 40, 24, fill=straw[1], outline=straw[0])
    c.px(39, 23, straw[2])

    # 3. Long Tan Leather Duffel with Rounded Ends & Flat Padded Top (x=3..44, y=3..20)
    end_spans = {
        3: (9, 14),
        4: (7, 16),
        5: (5, 18),
        6: (4, 19),
        7: (4, 19),
        40: (4, 19),
        41: (4, 19),
        42: (5, 18),
        43: (7, 16),
        44: (9, 14),
    }
    duffel_mask = set()
    for x in range(3, 45):
        y1, y2 = end_spans.get(x, (3, 20))
        for y in range(y1, y2 + 1):
            duffel_mask.add((x, y))

    for (x, y) in duffel_mask:
        is_edge = any((x + dx, y + dy) not in duffel_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            c.px(x, y, cedar[0])
            continue

        # Left rounded bolster end (x=4..7)
        if x <= 7:
            if y <= 7:
                col = cedar[6] if x in (5, 6) else cedar[5]
            elif y <= 11:
                col = cedar[5] if x <= 6 else cedar[4]
            elif y <= 15:
                col = cedar[4] if x <= 5 else cedar[3]
            else:
                col = cedar[2] if y <= 17 else cedar[1]
            # Curved end-cap piping seam at x=7
            if x == 7 and 5 <= y <= 18:
                col = cedar[2] if y >= 11 else cedar[3]
            c.px(x, y, col)

        # Right rounded bolster end (x=40..43)
        elif x >= 40:
            if y <= 8:
                col = cedar[4]
            elif y <= 13:
                col = cedar[3]
            elif y <= 16:
                col = cedar[2]
            else:
                col = cedar[1]
            # Curved end-cap piping seam at x=40
            if x == 40 and 5 <= y <= 18:
                col = cedar[1] if y >= 11 else cedar[2]
            c.px(x, y, col)

        # Main body with flat padded top (y=4..10), welt ridge (y=10..11), and front belly (y=12..19)
        else:
            if y == 4:
                # Back stitched piping border of flat padded top
                col = cedar[6] if x < 30 else cedar[5]
            elif 5 <= y <= 9:
                # Flat padded top cushion surface
                if y <= 6 and x < 26:
                    col = cedar[6]
                elif x > 34 and y >= 8:
                    col = cedar[4]
                else:
                    col = cedar[5]
            elif y == 10:
                # Distinct front piping welt catching top-left light to define flat top plane
                col = cedar[6] if x < 33 else cedar[5]
            elif y == 11:
                # Deep crease directly below front welt of padded top
                col = cedar[2]
            elif y <= 13:
                col = cedar[4] if x < 35 else cedar[3]
            elif y == 14:
                # Horizontal hunter duffel side welt / stitch seam
                col = cedar[2] if x % 2 == 0 else cedar[3]
            elif y <= 16:
                col = cedar[3] if x < 35 else cedar[2]
            elif y <= 18:
                col = cedar[2]
            else:
                col = cedar[1]
            c.px(x, y, col)

    # Padded top quilting / tuft details across flat top cushion (between straps, x=15..32, y=5..9)
    for tx in (19, 24, 28):
        # Subtle cushion tuft dimples & stitched channels
        c.px(tx, 7, cedar[3])
        c.px(tx + 1, 7, cedar[6])
        c.px(tx, 5, cedar[4])
        c.px(tx, 9, cedar[4])
    for sx in range(15, 33, 2):
        if sx not in (19, 20, 24, 25, 28, 29):
            c.px(sx, 7, cedar[4])

    # 4. Two Broad Dark Leather Straps Wrapping the Rounded Ends
    # Left broad strap (x=8..12, curving 1px inward at top back y=3..5 to follow 3D end contour)
    # Right broad strap (x=35..39, curving 1px inward at top back y=3..5)
    def draw_broad_strap(x_base, curve_dir):
        for y in range(3, 20):
            shift = curve_dir if y <= 5 else 0
            x0 = x_base + shift
            x1 = x0 + 4  # 5px wide broad strap
            for x in range(x0, x1 + 1):
                if y == 3:
                    c.px(x, y, wood[0])
                elif x == x0 or x == x1:
                    c.px(x, y, wood[0])
                elif y <= 9:
                    # Across the flat padded top
                    c.px(x, y, wood[5] if (y <= 6 and x == x0 + 1) else wood[4])
                elif y == 10:
                    # Bright bend over front piping welt
                    c.px(x, y, wood[5])
                elif y <= 16:
                    c.px(x, y, wood[3] if x == x0 + 1 else wood[2])
                else:
                    c.px(x, y, wood[2] if y == 17 else wood[1])

        # Heavy brass buckle on front face of each broad strap (y=13..16)
        bx0 = x_base
        c.rect(bx0, 13, bx0 + 4, 16, outline=yel[2])
        c.hline(bx0, bx0 + 3, 13, yel[4])
        c.px(bx0, 13, yel[5])
        c.vline(bx0, 13, 15, yel[4])
        c.hline(bx0 + 1, bx0 + 4, 16, yel[1])
        c.vline(bx0 + 4, 14, 16, yel[1])
        # Center dark leather inside buckle + brass buckle prong
        c.rect(bx0 + 1, 14, bx0 + 3, 15, fill=wood[1])
        c.px(bx0 + 2, 14, yel[5])
        c.px(bx0 + 2, 15, yel[3])
        # Leather keeper loop below buckle
        c.hline(bx0 + 1, bx0 + 3, 18, wood[3])

    draw_broad_strap(8, 1)
    draw_broad_strap(35, -1)

    # 5. Foreground Elements of the Four-Legged Pine Cradle
    # Left angled cradle arm cupping left end from back-left leg (5..7, 17) to front-left post (9..12, 19)
    left_arm = [
        (5, 16, straw[0]), (6, 16, straw[0]),
        (5, 17, straw[0]), (6, 17, cream[4]), (7, 17, straw[0]),
        (6, 18, straw[0]), (7, 18, cream[4]), (8, 18, cream[3]), (9, 18, straw[0]),
        (7, 19, straw[0]), (8, 19, cream[3]), (9, 19, cream[4]),
    ]
    for x, y, col in left_arm:
        c.px(x, y, col)

    # Right angled cradle arm cupping right end from front-right post (35..38, 19) to back-right leg (40..42, 17)
    right_arm = [
        (41, 16, straw[0]), (42, 16, straw[0]),
        (40, 17, straw[0]), (41, 17, cream[2]), (42, 17, straw[0]),
        (38, 18, straw[0]), (39, 18, cream[2]), (40, 18, straw[3]), (41, 18, straw[0]),
        (38, 19, cream[2]), (39, 19, straw[3]), (40, 19, straw[0]),
    ]
    for x, y, col in right_arm:
        c.px(x, y, col)

    # Long horizontal front pine cradle rail (x=11..36, y=19..22)
    c.hline(11, 36, 19, straw[0])
    for x in range(12, 36):
        c.px(x, 20, cream[4] if x < 27 else cream[3])
        grain = cream[2] if (x // 4) % 2 == 0 else straw[3]
        if x >= 31:
            grain = straw[2]
        c.px(x, 21, grain)
    c.hline(11, 36, 22, straw[0])

    # Front-left pine cradle post & leg (x=9..12, y=17..29)
    c.rect(9, 18, 12, 29, fill=cream[3], outline=straw[0])
    c.hline(9, 11, 17, straw[0])
    c.px(10, 18, cream[5])
    c.vline(10, 19, 28, cream[4])
    c.vline(11, 19, 28, cream[2])
    c.px(10, 23, cream[3])

    # Front-right pine cradle post & leg (x=35..38, y=17..29)
    c.rect(35, 18, 38, 29, fill=cream[2], outline=straw[0])
    c.hline(36, 38, 17, straw[0])
    c.px(36, 18, cream[4])
    c.vline(36, 19, 28, cream[3])
    c.vline(37, 19, 28, straw[2])

    return c.img


def draw_biscuit_roller():
    """
    fa-lodge-biscuit-roller (32x16):
    A stout flour-dusted rolling pin rests across two forked supports
    on a low pine base, with both dark handles projecting beyond the ends.
    """
    c = Canvas(32, 16)
    straw = PAL["straw"]      # Pine base & forked supports
    cream = PAL["cream"]      # Blond pine highlights
    cha = PAL["cha"]          # Stout hardwood rolling pin barrel
    white = PAL["white"]      # Flour dusting
    dw = PAL["darkwood"]      # Projecting dark wood handles
    ink = PAL["ink"]
    asph = PAL["asphalt"]

    # 1. Ground contact shadow under the low pine base (y=15)
    c.hline(6, 26, 15, ink[0])
    c.px(5, 15, asph[1])
    c.px(26, 15, asph[1])
    c.px(27, 14, asph[1])

    # 2. Low Pine Base in 3/4 top-down view (x=5..26, y=10..14)
    c.hline(5, 26, 10, straw[0])
    c.vline(5, 10, 14, straw[0])
    c.vline(26, 10, 14, straw[0])
    c.hline(5, 26, 14, straw[0])

    # 3/4 top plane of low pine base (y=11..12)
    for x in range(6, 26):
        c.px(x, 11, cream[4] if x < 15 else cream[3])
        c.px(x, 12, cream[4] if x < 13 else (cream[3] if x < 21 else cream[2]))
    # Cast shadow of the stout barrel on the pine base top plane
    c.hline(9, 22, 10, straw[0])
    c.hline(9, 22, 11, straw[1])
    c.hline(11, 20, 12, straw[2])
    # Tiny fallen biscuit flour specks on the low pine base
    c.px(10, 12, white[4])
    c.px(14, 12, white[5])
    c.px(18, 12, white[3])
    c.px(22, 12, white[4])

    # Front vertical edge thickness of low pine base (y=13)
    for x in range(6, 26):
        col = straw[3] if x < 14 else (straw[2] if x < 21 else straw[1])
        c.px(x, 13, col)

    # 3. Back Prongs of the Two Forked Supports (behind axles)
    # Left fork back prong (x=5..7, y=2..5)
    c.hline(5, 6, 2, straw[0])
    c.px(5, 3, straw[0])
    c.px(6, 3, cream[3])
    c.px(7, 3, straw[0])
    c.px(5, 4, straw[0])
    c.px(6, 4, straw[2])
    c.px(7, 4, straw[0])

    # Right fork back prong (x=24..26, y=2..5)
    c.hline(25, 26, 2, straw[0])
    c.px(24, 3, straw[0])
    c.px(25, 3, cream[2])
    c.px(26, 3, straw[0])
    c.px(24, 4, straw[0])
    c.px(25, 4, straw[2])
    c.px(26, 4, straw[0])

    # 4. Both Dark Handles Projecting Beyond the Ends (x=1..7 and x=24..30)
    # Left dark handle grip (x=1..4, y=3..7) + axle neck (x=5..7, y=4..6)
    c.vline(1, 4, 6, dw[0])
    c.hline(2, 4, 3, dw[0])
    c.hline(2, 4, 4, dw[5])
    c.px(4, 4, dw[4])
    c.hline(2, 4, 5, dw[3])
    c.px(2, 5, dw[4])
    c.hline(2, 4, 6, dw[1])
    c.hline(2, 4, 7, dw[0])
    # Left axle resting inside left fork notch
    c.hline(5, 7, 4, dw[0])
    c.hline(5, 7, 5, dw[4])
    c.hline(5, 7, 6, dw[1])
    c.px(5, 6, dw[0])

    # Right axle resting inside right fork notch (x=24..26, y=4..6) + right handle grip (x=27..30, y=3..7)
    c.hline(24, 26, 4, dw[0])
    c.hline(24, 26, 5, dw[3])
    c.hline(24, 26, 6, dw[1])
    c.px(26, 6, dw[0])
    c.hline(27, 29, 3, dw[0])
    c.hline(27, 28, 4, dw[5])
    c.px(29, 4, dw[4])
    c.hline(27, 29, 5, dw[2])
    c.px(27, 5, dw[3])
    c.hline(27, 29, 6, dw[1])
    c.hline(27, 29, 7, dw[0])
    c.vline(30, 4, 6, dw[0])

    # 5. Stout Flour-Dusted Rolling Pin Barrel (x=8..23, y=1..9, 16px wide x 9px tall)
    c.hline(9, 22, 1, cha[0])
    c.hline(9, 22, 9, cha[0])
    c.vline(8, 2, 8, cha[0])
    c.vline(23, 2, 8, cha[0])

    for x in range(9, 23):
        right_dim = 1 if x >= 20 else 0
        c.px(x, 2, cha[6 - right_dim])
        c.px(x, 3, cha[7 - right_dim])
        c.px(x, 4, cha[6 - right_dim])
        c.px(x, 5, cha[5 - right_dim])
        c.px(x, 6, cha[4 - right_dim])
        c.px(x, 7, cha[3])
        c.px(x, 8, cha[2] if x < 19 else cha[1])

    # Turned bevel shading at barrel shoulders (x=9, x=22)
    c.vline(9, 3, 5, cha[6])
    c.vline(9, 6, 7, cha[4])
    c.vline(22, 3, 5, cha[4])
    c.vline(22, 6, 8, cha[2])

    # Volumetric white flour dusting across top plane and curved front of stout barrel
    flour_pixels = [
        # Top-back edge flour feathering (y=2)
        (11, 2, white[4]), (12, 2, white[5]), (13, 2, white[5]), (14, 2, white[6]),
        (15, 2, white[5]), (16, 2, white[5]), (17, 2, white[4]), (19, 2, white[4]),
        # Bright lit 3/4 top plane flour coat (y=3..4)
        (10, 3, white[5]), (11, 3, white[6]), (12, 3, white[6]), (13, 3, white[6]),
        (14, 3, white[6]), (15, 3, white[6]), (16, 3, white[5]), (17, 3, white[5]),
        (18, 3, white[4]), (19, 3, white[5]), (20, 3, white[4]),
        (10, 4, white[4]), (11, 4, white[5]), (12, 4, white[6]), (13, 4, white[6]),
        (14, 4, white[5]), (15, 4, white[6]), (16, 4, white[5]), (17, 4, white[4]),
        (18, 4, white[5]), (19, 4, white[4]), (20, 4, white[4]), (21, 4, white[3]),
        # Upper-front cylinder curve flour (y=5)
        (10, 5, white[3]), (11, 5, white[4]), (12, 5, white[5]), (13, 5, white[4]),
        (14, 5, white[4]), (15, 5, white[5]), (16, 5, white[4]), (17, 5, white[3]),
        (18, 5, white[4]), (19, 5, white[3]),
        # Mid-front shaded flour dusting (y=6)
        (11, 6, white[3]), (12, 6, white[3]), (13, 6, white[4]), (14, 6, white[3]),
        (15, 6, white[3]), (16, 6, white[3]), (18, 6, white[3]), (20, 6, white[2]),
        # Lower-front cylinder shadow flour specks (y=7)
        (12, 7, white[2]), (13, 7, white[2]), (15, 7, white[2]), (18, 7, white[2]),
    ]
    for fx, fy, col in flour_pixels:
        c.px(fx, fy, col)

    # 6. Front Prongs & Stems of the Two Forked Supports (cupping the pin in 3/4 view)
    # Left forked support front prong & base post (x=5..8, y=5..11)
    left_fork_front = [
        (7, 5, straw[0]), (8, 5, straw[0]),
        (6, 6, straw[0]), (7, 6, cream[5]), (8, 6, straw[0]),
        (5, 7, straw[0]), (6, 7, cream[3]), (7, 7, cream[4]), (8, 7, straw[0]),
        (5, 8, straw[0]), (6, 8, cream[4]), (7, 8, cream[3]), (8, 8, straw[0]),
        (5, 9, straw[0]), (6, 9, cream[4]), (7, 9, straw[3]), (8, 9, straw[0]),
        (5, 10, straw[0]), (6, 10, cream[3]), (7, 10, straw[2]), (8, 10, straw[0]),
        (6, 11, straw[0]), (7, 11, straw[0]),
    ]
    for x, y, col in left_fork_front:
        c.px(x, y, col)

    # Right forked support front prong & base post (x=23..26, y=5..11)
    right_fork_front = [
        (23, 5, straw[0]), (24, 5, straw[0]),
        (23, 6, straw[0]), (24, 6, cream[4]), (25, 6, straw[0]),
        (23, 7, straw[0]), (24, 7, cream[3]), (25, 7, straw[3]), (26, 7, straw[0]),
        (23, 8, straw[0]), (24, 8, cream[3]), (25, 8, straw[2]), (26, 8, straw[0]),
        (23, 9, straw[0]), (24, 9, cream[2]), (25, 9, straw[2]), (26, 9, straw[0]),
        (23, 10, straw[0]), (24, 10, straw[3]), (25, 10, straw[1]), (26, 10, straw[0]),
        (24, 11, straw[0]), (25, 11, straw[0]),
    ]
    for x, y, col in right_fork_front:
        c.px(x, y, col)

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-stoneware-pie-dish", 32, 32, draw_pie_dish_sled()),
        ("fa-hunters-duffel-bench", 48, 32, draw_hunters_duffel_bench()),
        ("fa-lodge-biscuit-roller", 32, 16, draw_biscuit_roller()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()