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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


class PixelCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, color):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px[ix, iy] = color

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(int(x1), int(x2) + 1):
            self.put(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            self.put(x, y, color)

    def rect(self, x1, y1, x2, y2, color):
        for y in range(int(y1), int(y2) + 1):
            self.hline(x1, x2, y, color)

    def line(self, x1, y1, x2, y2, color):
        self.draw.line([(int(x1), int(y1)), (int(x2), int(y2))], fill=color, width=1)

    def ellipse_shadow(self, cx, cy, rx, ry, outer_col, inner_col):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d = nx * nx + ny * ny
                if d <= 0.55:
                    self.put(x, y, inner_col)
                elif d <= 1.0:
                    self.put(x, y, outer_col)


def is_mask_border(mask, x, y):
    if (x, y) not in mask:
        return False
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def draw_mushroom_quilt_chest():
    c = PixelCanvas(32, 32)

    # 1. Contact shadow under the birch base
    c.ellipse_shadow(15.5, 28.2, 11.8, 2.3, PAL["asphalt"][1], PAL["asphalt"][0])

    # 2. Short fluted birch base (x = 4..27, y = 18..28) with two short bun feet
    base_mask = set()
    y_rim_map = {}
    y_bot_map = {}
    for x in range(4, 28):
        dx = (x - 15.5) / 11.5
        curve = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_rim = int(round(18.4 + 2.6 * curve))
        y_bot = int(round(25.2 + 2.8 * curve))
        if x in (7, 8, 9, 22, 23, 24):
            y_bot = max(y_bot, 28)
        y_rim_map[x] = y_rim
        y_bot_map[x] = y_bot
        for y in range(y_rim, y_bot + 1):
            base_mask.add((x, y))

    for (x, y) in sorted(base_mask):
        y_rim = y_rim_map[x]
        y_bot = y_bot_map[x]
        if is_mask_border(base_mask, x, y) and y != y_rim:
            c.put(x, y, PAL["stone"][0])
            continue

        # Rim molding along the top of the front birch wall
        if y == y_rim:
            if x in (4, 27):
                c.put(x, y, PAL["stone"][0])
            elif x < 12:
                c.put(x, y, PAL["white"][5])
            elif x < 20:
                c.put(x, y, PAL["stone"][6])
            else:
                c.put(x, y, PAL["stone"][4])
            continue

        # Under-rim groove shadow
        if y == y_rim + 1:
            c.put(x, y, PAL["stone"][3] if x < 16 else PAL["stone"][2])
            continue

        # Fluted vertical birch ribs across the tub face
        dx = (x - 15.5) / 11.5
        flute_phase = (x - 5) % 3  # 0 = lit crest, 1 = mid rib, 2 = vertical flute groove
        base_shade = 6 if dx < -0.35 else (5 if dx < 0.25 else (4 if dx < 0.65 else 3))
        if flute_phase == 0:
            shade = min(7, base_shade + 1)
        elif flute_phase == 1:
            shade = base_shade
        else:
            shade = max(1, base_shade - 2)

        if y >= y_bot - 1:
            shade = max(1, shade - 1)

        if shade == 7:
            c.put(x, y, PAL["white"][5])
        else:
            c.put(x, y, PAL["stone"][shade])

    # Tiny horizontal birch bark lenticel marks
    c.hline(8, 9, 24, PAL["stone"][2])
    c.hline(13, 14, 26, PAL["stone"][2])
    c.hline(19, 20, 24, PAL["stone"][1])

    # Small golden elven clasp on front rim
    c.rect(14, 20, 17, 23, PAL["yellow"][0])
    c.put(15, 21, PAL["yellow"][5])
    c.put(16, 21, PAL["yellow"][4])
    c.put(15, 22, PAL["yellow"][3])
    c.put(16, 22, PAL["yellow"][2])

    # 3. Open chest interior cavity & folded cream quilts (x = 5..26, y = 12..20)
    for x in range(5, 27):
        y_rim = y_rim_map[x]
        for y in range(12, y_rim):
            c.put(x, y, PAL["cream"][0])

    # Lower folded cream quilt layer (y = 17..y_rim-1)
    for x in range(6, 26):
        y_rim = y_rim_map[x]
        dx = (x - 15.5) / 10.0
        y_mid_fold = int(round(16.2 + 1.4 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        for y in range(y_mid_fold, y_rim):
            if x == 6 or x == 25:
                c.put(x, y, PAL["cream"][0])
            elif y == y_mid_fold:
                c.put(x, y, PAL["cream"][1] if x < 18 else PAL["cream"][0])
            else:
                if x < 12:
                    col = PAL["cream"][5] if y == y_mid_fold + 1 else PAL["cream"][4]
                elif x < 19:
                    col = PAL["cream"][4] if y == y_mid_fold + 1 else PAL["cream"][3]
                else:
                    col = PAL["cream"][3] if y == y_mid_fold + 1 else PAL["cream"][2]
                c.put(x, y, col)

        # Upper plump folded cream quilt layer (top plane + front rolled fold, y = 12..y_mid_fold-1)
        for y in range(12, y_mid_fold):
            if x == 6 or x == 25:
                c.put(x, y, PAL["cream"][0])
            elif y <= 13:
                c.put(x, y, PAL["cream"][5] if x < 16 else PAL["cream"][4])
            elif y == 14:
                if x < 13:
                    c.put(x, y, PAL["cream"][6])
                elif x < 20:
                    c.put(x, y, PAL["cream"][5])
                else:
                    c.put(x, y, PAL["cream"][3])
            else:
                if x < 11:
                    c.put(x, y, PAL["cream"][5])
                elif x < 19:
                    c.put(x, y, PAL["cream"][4])
                else:
                    c.put(x, y, PAL["cream"][2])

    # Rolled U-fold edge details & delicate quilt stitch dimples on the cream quilts
    c.hline(7, 9, 15, PAL["cream"][2])
    c.hline(21, 23, 16, PAL["cream"][1])
    for sx, sy in ((10, 14), (13, 15), (16, 15), (19, 14), (11, 18), (15, 19), (19, 18)):
        c.put(sx, sy, PAL["cream"][2])

    # Wooden prop strut on the right holding the mushroom cap lid open
    for idx, y in enumerate(range(11, 19)):
        px_x = 23 if idx < 4 else 24
        c.put(px_x - 1, y, PAL["cedar"][0])
        c.put(px_x, y, PAL["cedar"][5] if idx < 5 else PAL["cedar"][4])
        c.put(px_x + 1, y, PAL["cedar"][0])

    # 4. Propped-open mushroom-cap lid: underside pale gills (y = 8..13) + broad russet dome (y = 1..11)
    y_top_map = {}
    y_lip_map = {}
    y_gill_map = {}
    for x in range(2, 30):
        dx = (x - 15.5) / 13.5
        curve = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_top_map[x] = int(round(11.0 - 10.0 * curve))
        y_lip_map[x] = int(round(11.4 - 3.4 * curve))
        y_gill_map[x] = int(round(12.2 + 1.3 * curve))

    # Concave gill-lined underside crescent (x = 4..27)
    gill_mask = set()
    for x in range(4, 28):
        for y in range(y_lip_map[x] + 1, y_gill_map[x] + 1):
            gill_mask.add((x, y))

    for (x, y) in sorted(gill_mask):
        if y == y_gill_map[x] or x in (4, 27):
            c.put(x, y, PAL["kinari"][0])
        else:
            dx = (x - 15.5) / 12.0
            ang_slot = int(round(math.atan2(15.5 - y, x - 15.5) * 14.0))
            is_gill_line = (ang_slot % 2 == 0)
            if is_gill_line:
                c.put(x, y, PAL["kinari"][1] if dx < 0.3 else PAL["kinari"][0])
            else:
                c.put(x, y, PAL["kinari"][4] if dx < -0.2 else (PAL["kinari"][3] if dx < 0.4 else PAL["kinari"][2]))

    # Broad domed russet mushroom cap top (x = 2..29)
    cap_mask = set()
    for x in range(2, 30):
        for y in range(y_top_map[x], y_lip_map[x] + 1):
            cap_mask.add((x, y))

    for (x, y) in sorted(cap_mask):
        if is_mask_border(cap_mask, x, y):
            c.put(x, y, PAL["brick"][0])
            continue

        # 3D spherical lighting from top-left (focus around x=10.5, y=4.0)
        lx = (x - 10.5) / 13.5
        ly = (y - 4.0) / 7.5
        dist = math.sqrt(lx * lx + ly * ly)

        if dist < 0.24:
            col = PAL["aka"][7]
        elif dist < 0.48:
            col = PAL["brick"][6]
        elif dist < 0.78:
            col = PAL["brick"][5]
        elif dist < 1.08:
            col = PAL["brick"][4]
        elif dist < 1.38:
            col = PAL["brick"][3]
        else:
            col = PAL["brick"][2] if x < 26 else PAL["brick"][1]

        # Subtle russet cap margin striations just above the front lip
        if y == y_lip_map[x] - 1:
            if (x % 3) == 0:
                col = PAL["brick"][2] if x > 16 else PAL["brick"][3]
            elif x < 16:
                col = PAL["brick"][5]

        c.put(x, y, col)

    # Organic warm russet-buff cap flecks for tactile mushroom surface detail
    for fx, fy, fcol in (
        (8, 5, PAL["aka"][7]),
        (9, 5, PAL["brick"][6]),
        (14, 3, PAL["aka"][7]),
        (18, 4, PAL["brick"][6]),
        (19, 4, PAL["brick"][5]),
        (22, 6, PAL["brick"][5]),
        (6, 8, PAL["brick"][6]),
    ):
        if (fx, fy) in cap_mask and not is_mask_border(cap_mask, fx, fy):
            c.put(fx, fy, fcol)

    return c.img


def draw_iris_water_clock():
    c = PixelCanvas(32, 48)

    # 1. Contact shadow under silver iris tripod base
    c.ellipse_shadow(15.5, 44.8, 10.8, 1.9, PAL["asphalt"][1], PAL["asphalt"][0])

    # 2. Rear silver cradle rings behind the upper & lower bowls
    for x in range(8, 24):
        c.put(x, 8, PAL["steel"][0])
        c.put(x, 9, PAL["steel"][3] if x < 16 else PAL["steel"][2])
    for x in range(5, 27):
        c.put(x, 26, PAL["steel"][0])
        c.put(x, 27, PAL["steel"][3] if x < 16 else PAL["steel"][2])

    # 3. Wide lower blue glass bowl (x = 5..26, y = 26..42)
    lower_mask = set()
    for y in range(30, 43):
        t = (y - 30) / 12.0
        hw = 10.5 * math.sqrt(max(0.18, 1.0 - 0.78 * (t ** 1.65)))
        x1 = int(round(15.5 - hw))
        x2 = int(round(15.5 + hw))
        for x in range(x1, x2 + 1):
            lower_mask.add((x, y))

    # Top ellipse of lower wide bowl (center 15.5, 30.0, rx=10.5, ry=4.0)
    for y in range(26, 35):
        for x in range(5, 27):
            nx = (x - 15.5) / 10.5
            ny = (y - 30.0) / 4.0
            if nx * nx + ny * ny <= 1.0:
                lower_mask.add((x, y))

    for (x, y) in sorted(lower_mask):
        if is_mask_border(lower_mask, x, y):
            c.put(x, y, PAL["blue"][0])
            continue

        nx = (x - 15.5) / 10.5
        ny = (y - 30.0) / 4.0
        ed = nx * nx + ny * ny

        # Top opening & water surface (3/4 ellipse clearly visible)
        if ed <= 1.0 and y <= 34:
            if ed >= 0.72:
                # Crystalline blue glass rim
                c.put(x, y, PAL["glass"][6] if (x < 15 or y > 31) else PAL["glass"][5])
            else:
                # Water surface with concentric elliptical ripples
                rnx = (x - 15.5) / 8.5
                rny = (y - 30.5) / 2.7
                rd = math.sqrt(rnx * rnx + rny * rny)
                if 0.22 <= rd <= 0.38:
                    c.put(x, y, PAL["glass"][6])
                elif 0.62 <= rd <= 0.80:
                    c.put(x, y, PAL["glass"][5] if x < 17 else PAL["blue"][5])
                else:
                    if y < 29:
                        c.put(x, y, PAL["blue"][2])
                    elif x < 14:
                        c.put(x, y, PAL["glass"][4])
                    elif x < 20:
                        c.put(x, y, PAL["blue"][3])
                    else:
                        c.put(x, y, PAL["blue"][2])
        else:
            # Wide curved glass belly filled with luminous deep blue water
            if nx < -0.55:
                col = PAL["blue"][4]
            elif nx < -0.15:
                col = PAL["glass"][3]
            elif nx < 0.35:
                col = PAL["blue"][3] if y < 39 else PAL["blue"][2]
            elif nx < 0.72:
                col = PAL["blue"][2]
            else:
                col = PAL["blue"][1]
            if y >= 41:
                col = PAL["blue"][1] if nx > 0 else PAL["glass"][2]
            c.put(x, y, col)

    # Curved left specular highlight & etched water-hour graduation ticks on lower bowl
    for hy, hx in ((34, 7), (35, 7), (36, 8), (37, 8), (38, 9), (39, 10)):
        c.put(hx, hy, PAL["glass"][6])
        c.put(hx + 1, hy, PAL["blue"][5])
    for ty in (35, 37, 39, 41):
        c.put(18, ty, PAL["glass"][5])
        if ty in (37, 41):
            c.put(19, ty, PAL["glass"][5])

    # 4. Short falling water stream from upper bowl spout into lower bowl center
    for y in range(19, 31):
        c.put(14, y, PAL["glass"][1])
        c.put(15, y, PAL["glass"][6] if (y % 3 != 2) else PAL["glass"][5])
        c.put(16, y, PAL["blue"][4] if (y % 2 == 0) else PAL["glass"][4])
        c.put(17, y, PAL["blue"][0])
    # Splash droplets at water entry
    c.put(15, 30, PAL["glass"][6])
    c.put(16, 30, PAL["glass"][6])
    c.put(13, 29, PAL["glass"][6])
    c.put(18, 29, PAL["glass"][5])

    # 5. Upper smaller blue glass bowl (x = 9..22, y = 8..19)
    upper_mask = set()
    for y in range(10, 19):
        t = (y - 10) / 8.0
        hw = 6.5 * math.sqrt(max(0.08, 1.0 - 0.88 * (t ** 1.5)))
        x1 = int(round(15.5 - hw))
        x2 = int(round(15.5 + hw))
        for x in range(x1, x2 + 1):
            upper_mask.add((x, y))
    for x in range(14, 18):
        upper_mask.add((x, 19))

    for y in range(8, 14):
        for x in range(9, 23):
            nx = (x - 15.5) / 6.5
            ny = (y - 10.5) / 2.5
            if nx * nx + ny * ny <= 1.0:
                upper_mask.add((x, y))

    for (x, y) in sorted(upper_mask):
        if is_mask_border(upper_mask, x, y):
            if y == 19 and x in (15, 16):
                c.put(x, y, PAL["glass"][6] if x == 15 else PAL["blue"][4])
            else:
                c.put(x, y, PAL["blue"][0])
            continue

        nx = (x - 15.5) / 6.5
        ny = (y - 10.5) / 2.5
        ed = nx * nx + ny * ny
        if ed <= 1.0 and y <= 13:
            if ed >= 0.62:
                c.put(x, y, PAL["glass"][6] if (x < 16 or y >= 12) else PAL["glass"][5])
            else:
                c.put(x, y, PAL["glass"][5] if (14 <= x <= 16 and y == 11) else (PAL["glass"][4] if x < 16 else PAL["blue"][3]))
        else:
            if nx < -0.35:
                col = PAL["blue"][4]
            elif nx < 0.2:
                col = PAL["glass"][3] if y < 16 else PAL["blue"][3]
            elif nx < 0.6:
                col = PAL["blue"][2]
            else:
                col = PAL["blue"][1]
            c.put(x, y, col)

    # Specular gleam on upper glass bowl
    for hy in (13, 14, 15):
        c.put(11, hy, PAL["glass"][6])
        c.put(12, hy, PAL["blue"][5])

    # 6. Silver iris-stem frame (stems, iris sword-leaves, blossom crown & tripod petal feet)
    frame_mask = set()

    def add_stem_disc(cx, cy, r=1):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if abs(dx) + abs(dy) <= r + (1 if r > 1 else 0):
                    frame_mask.add((int(cx + dx), int(cy + dy)))

    # Left & right sweeping Art-Nouveau iris stems from top crown (y=5) to base feet (y=44)
    stem_x_by_y = {
        5: 12, 6: 10, 7: 8, 8: 7, 9: 7, 10: 7, 11: 7, 12: 7, 13: 7,
        14: 8, 15: 8, 16: 8, 17: 7, 18: 7, 19: 7, 20: 7, 21: 6, 22: 6,
        23: 6, 24: 6, 25: 5, 26: 5, 27: 4, 28: 4, 29: 4, 30: 4, 31: 4,
        32: 4, 33: 4, 34: 4, 35: 4, 36: 4, 37: 5, 38: 5, 39: 6, 40: 7,
        41: 8, 42: 8, 43: 7, 44: 6,
    }
    for y, lx in stem_x_by_y.items():
        rx = 31 - lx
        for sx in (lx - 1, lx, lx + 1):
            frame_mask.add((sx, y))
        for sx in (rx - 1, rx, rx + 1):
            frame_mask.add((sx, y))

    # Side calyx clasps gripping upper bowl (y = 13..15) and lower bowl base cradle (y = 42..44)
    for y in (13, 14, 15):
        for x in (8, 9, 10, 21, 22, 23):
            frame_mask.add((x, y))

    # Upright silver iris sword-leaf blades flanking the middle stream (y = 15..26)
    for idx, y in enumerate(range(15, 27)):
        lx = 3 if idx > 2 else 4
        rx = 31 - lx
        frame_mask.add((lx, y))
        frame_mask.add((lx + 1, y))
        frame_mask.add((rx, y))
        frame_mask.add((rx - 1, y))

    # Base cradle ring & three iris-petal feet (y = 41..45)
    for x in range(6, 26):
        y_ring = 42 if (x < 10 or x > 21) else 43
        for dy in (-1, 0, 1):
            frame_mask.add((x, y_ring + dy))
    # Center front iris sepal foot & curled side feet
    for y in range(42, 46):
        for x in (5, 6, 7, 8, 14, 15, 16, 17, 23, 24, 25, 26):
            if y < 45 or x in (6, 7, 15, 16, 24, 25):
                frame_mask.add((x, y))

    # Top sculpted silver iris blossom crown (y = 1..6, x = 10..21)
    iris_crown_rows = {
        1: range(15, 17),
        2: range(14, 18),
        3: list(range(11, 13)) + list(range(14, 18)) + list(range(19, 21)),
        4: range(10, 22),
        5: list(range(10, 14)) + list(range(14, 18)) + list(range(18, 22)),
        6: list(range(10, 12)) + list(range(15, 17)) + list(range(20, 22)),
    }
    for y, xs in iris_crown_rows.items():
        for x in xs:
            frame_mask.add((x, y))

    for (x, y) in sorted(frame_mask):
        if is_mask_border(frame_mask, x, y):
            c.put(x, y, PAL["steel"][0])
        else:
            if x < 12:
                col = PAL["coolwhite"][5] if (y < 24 and x <= 7) else PAL["steel"][6]
            elif x < 18:
                col = PAL["coolwhite"][5] if y <= 4 else PAL["steel"][5]
            elif x < 24:
                col = PAL["steel"][4]
            else:
                col = PAL["steel"][4] if y < 22 else PAL["steel"][3]
            if y >= 43:
                col = PAL["steel"][5] if x < 15 else PAL["steel"][3]
            c.put(x, y, col)

    # Sapphire-blue iris jewel inlay inside the silver top blossom
    c.put(15, 3, PAL["blue"][5])
    c.put(16, 3, PAL["blue"][3])
    c.put(15, 4, PAL["blue"][4])
    c.put(16, 4, PAL["blue"][2])

    return c.img


def draw_leaf_sedan_stool():
    c = PixelCanvas(48, 32)

    # 1. Ground contact shadow strictly under the four resting feet & low chair chassis
    c.ellipse_shadow(23.5, 27.6, 13.5, 2.2, PAL["asphalt"][1], PAL["asphalt"][0])
    c.ellipse_shadow(11.5, 26.2, 3.2, 1.3, PAL["asphalt"][1], PAL["asphalt"][0])
    c.ellipse_shadow(35.5, 26.2, 3.2, 1.3, PAL["asphalt"][1], PAL["asphalt"][0])
    c.ellipse_shadow(16.5, 29.0, 3.4, 1.3, PAL["asphalt"][1], PAL["asphalt"][0])
    c.ellipse_shadow(30.5, 29.0, 3.4, 1.3, PAL["asphalt"][1], PAL["asphalt"][0])

    def draw_wood_foot(x1, y1, x2, y2, toe_dir):
        foot_mask = set()
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                foot_mask.add((x, y))
        # Carved outward scroll toe at the bottom of the short resting foot
        toe_x = x1 - 1 if toe_dir < 0 else x2 + 1
        foot_mask.add((toe_x, y2 - 1))
        foot_mask.add((toe_x, y2))

        for (x, y) in sorted(foot_mask):
            if is_mask_border(foot_mask, x, y):
                c.put(x, y, PAL["wood"][0])
            else:
                if x <= x1 + 1:
                    c.put(x, y, PAL["wood"][5] if y < y2 - 1 else PAL["wood"][4])
                else:
                    c.put(x, y, PAL["wood"][3] if y < y2 - 1 else PAL["wood"][2])

    # 2. Rear two short resting feet (x = 10..13 and x = 34..37, resting at y = 26)
    draw_wood_foot(10, 15, 13, 26, -1)
    draw_wood_foot(34, 15, 37, 26, 1)

    def draw_carrying_pole(x1, x2, y_top, grip_offsets, ring_xs):
        # 4px thick cylindrical pale wood carrying pole
        for x in range(x1, x2 + 1):
            if x in (x1, x2):
                c.put(x, y_top + 1, PAL["cream"][0])
                c.put(x, y_top + 2, PAL["cream"][0])
                continue
            c.put(x, y_top, PAL["cream"][0])
            c.put(x, y_top + 3, PAL["cream"][0])

            t = (x - x1) / float(x2 - x1)
            top_col = PAL["cream"][6] if t < 0.42 else (PAL["cream"][5] if t < 0.78 else PAL["cream"][4])
            bot_col = PAL["cream"][4] if t < 0.35 else (PAL["cream"][3] if t < 0.75 else PAL["cream"][2])
            c.put(x, y_top + 1, top_col)
            c.put(x, y_top + 2, bot_col)

        # Turned finial grip bands near the ends of the carrying poles
        for gx in grip_offsets:
            for dx in (0, 1):
                c.put(gx + dx, y_top, PAL["cedar"][0])
                c.put(gx + dx, y_top + 1, PAL["cedar"][4])
                c.put(gx + dx, y_top + 2, PAL["cedar"][2])
                c.put(gx + dx, y_top + 3, PAL["cedar"][0])

        # Bronze mounting rings securing the pole to the chair chassis
        for rx in ring_xs:
            for dx in (0, 1):
                c.put(rx + dx, y_top, PAL["yellow"][0])
                c.put(rx + dx, y_top + 1, PAL["yellow"][5] if dx == 0 else PAL["yellow"][4])
                c.put(rx + dx, y_top + 2, PAL["yellow"][3] if dx == 0 else PAL["yellow"][2])
                c.put(rx + dx, y_top + 3, PAL["yellow"][0])

    # 3. Rear pale carrying pole (y = 12..15, x = 3..44, projecting well beyond the feet)
    draw_carrying_pole(3, 44, 12, (7, 39), (11, 35))

    # 4. Scalloped oak-leaf back (x = 13..34, y = 1..14)
    leaf_spans = {
        1: (22, 25),   # Apical oak lobe tip
        2: (20, 27),   # Apical oak lobe
        3: (20, 27),
        4: (21, 26),   # Upper rounded sinus
        5: (16, 31),   # Upper lateral oak lobes
        6: (14, 33),
        7: (15, 32),
        8: (18, 29),   # Deep middle oak-leaf sinus
        9: (14, 33),   # Lower lateral oak lobes
        10: (13, 34),
        11: (14, 33),
        12: (16, 31),
        13: (18, 29),  # Tapering leaf base
        14: (19, 28),
    }
    leaf_mask = set()
    for y, (lx1, lx2) in leaf_spans.items():
        for x in range(lx1, lx2 + 1):
            leaf_mask.add((x, y))

    for (x, y) in sorted(leaf_mask):
        if is_mask_border(leaf_mask, x, y):
            c.put(x, y, PAL["moss"][0])
            continue

        # 3/4 top-edge thickness highlight on upper scallop rims
        if (x, y - 1) not in leaf_mask or is_mask_border(leaf_mask, x, y - 1):
            c.put(x, y, PAL["moss"][5] if x < 26 else PAL["moss"][4])
            continue

        # Central oak midrib & diagonal lateral lobe veins
        if x in (23, 24) and 3 <= y <= 13:
            c.put(x, y, PAL["cedar"][5] if x == 23 else PAL["cedar"][3])
            continue

        if (y == 6 and x in (18, 19, 28, 29)) or (y == 7 and x in (20, 21, 26, 27)):
            c.put(x, y, PAL["cedar"][4] if x < 24 else PAL["cedar"][3])
            continue
        if (y == 10 and x in (17, 18, 29, 30)) or (y == 11 and x in (19, 20, 27, 28)):
            c.put(x, y, PAL["cedar"][4] if x < 24 else PAL["cedar"][3])
            continue

        # Rich elven green-gold oak leaf surface shading (top-left lit)
        if x < 19:
            col = PAL["moss"][4] if y < 10 else PAL["moss"][3]
        elif x < 25:
            col = PAL["moss"][3] if y < 9 else PAL["foliage"][3]
        elif x < 30:
            col = PAL["moss"][2]
        else:
            col = PAL["moss"][1]
        c.put(x, y, col)

    # 5. Low chair seat top plane (y = 13..19, x = 13..34) & carved wood apron (y = 20..23)
    seat_mask = set()
    for y in range(13, 24):
        t = max(0.0, min(1.0, (y - 13) / 6.0))
        x1 = int(round(15.0 - 2.0 * t))
        x2 = int(round(32.0 + 2.0 * t))
        if y == 23:
            # Subtle arched elven cutout under the center of the front apron
            for x in range(x1, x2 + 1):
                if not (20 <= x <= 27):
                    seat_mask.add((x, y))
        else:
            for x in range(x1, x2 + 1):
                seat_mask.add((x, y))

    for (x, y) in sorted(seat_mask):
        if is_mask_border(seat_mask, x, y):
            c.put(x, y, PAL["wood"][0])
            continue

        if y <= 18:
            # Visible 3/4 top plane: wooden side rails framing a woven golden-straw cushion
            if x <= 15 or x >= 32 or y == 13:
                c.put(x, y, PAL["wood"][5] if x < 24 else PAL["wood"][3])
            else:
                weave = (x + y) % 2
                if x < 21:
                    col = PAL["straw"][5] if weave == 0 else PAL["straw"][4]
                elif x < 28:
                    col = PAL["straw"][4] if weave == 0 else PAL["straw"][3]
                else:
                    col = PAL["straw"][3] if weave == 0 else PAL["straw"][2]
                if y == 14 and 18 <= x <= 29:
                    # Slight contact shade cast by the oak-leaf backrest onto rear of cushion
                    col = PAL["straw"][2]
                c.put(x, y, col)
        else:
            # Carved wooden front apron below the seat plane
            c.put(x, y, PAL["wood"][4] if x < 22 else (PAL["wood"][3] if x < 29 else PAL["wood"][2]))

    # 6. Front two short resting feet (x = 15..18 and x = 29..32, resting at y = 29)
    draw_wood_foot(15, 22, 18, 29, -1)
    draw_wood_foot(29, 22, 32, 29, 1)

    # 7. Front pale carrying pole (y = 19..22, x = 1..46, separated by 3px air gap from rear pole)
    draw_carrying_pole(1, 46, 19, (5, 41), (15, 31))

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(
                f"{sprite_id}: palette violation RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at pixel index {idx}"
            )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-mushroom-quilt-chest", (32, 32), draw_mushroom_quilt_chest()),
        ("fa-elven-iris-water-clock", (32, 48), draw_iris_water_clock()),
        ("fa-elven-leaf-sedan-stool", (48, 32), draw_leaf_sedan_stool()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()