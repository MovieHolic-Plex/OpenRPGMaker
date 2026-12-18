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


C = {ramp: [hex_to_rgba(h) for h in cols] for ramp, cols in PALETTE.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp_cols in C.values()
    for rgba in ramp_cols
}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w=32, h=32):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px_access = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return TRANSPARENT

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

    def rect(self, x1, y1, x2, y2, col):
        self.draw.rectangle([x1, y1, x2, y2], fill=col)

    def poly(self, pts, col):
        self.draw.polygon(pts, fill=col)


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def violin_half_width(s):
    if s < 0.0 or s > 26.0:
        return -1.0
    if s <= 1.7:
        u = (1.7 - s) / 1.7
        return 2.15 * math.sqrt(max(0.0, 1.0 - u * u))
    if s <= 3.3:
        return 2.15 + (1.80 - 2.15) * smoothstep((s - 1.7) / 1.6)
    if s <= 8.8:
        return 1.80 + 0.18 * ((s - 3.3) / 5.5)
    if s <= 11.7:
        return 1.98 + (5.25 - 1.98) * smoothstep((s - 8.8) / 2.9)
    if s <= 15.8:
        return 5.25 + (2.78 - 5.25) * smoothstep((s - 11.7) / 4.1)
    if s <= 21.3:
        return 2.78 + (6.55 - 2.78) * smoothstep((s - 15.8) / 5.5)
    u = (s - 21.3) / 4.7
    return 6.55 * math.sqrt(max(0.0, 1.0 - u * u))


def build_ice_violin_case():
    cv = Canvas(32, 32)
    rng = random.Random(101)

    # 1. Diagonal snow drift bed beneath and around the violin case
    snow_blobs = [
        (7.2, 10.6, 5.0, 3.3),
        (10.8, 13.4, 5.6, 3.9),
        (13.8, 17.6, 7.6, 4.8),
        (11.6, 19.8, 5.4, 3.8),
        (18.5, 20.6, 8.2, 5.2),
        (22.2, 22.8, 7.6, 4.9),
        (16.2, 24.0, 6.2, 3.6),
        (25.2, 19.6, 4.7, 4.2),
    ]
    snow_mask = set()
    snow_field = {}
    for y in range(32):
        for x in range(32):
            best = 0.0
            for cx, cy, rx, ry in snow_blobs:
                d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2
                if d < 1.0:
                    val = 1.0 - d
                    if val > best:
                        best = val
            if best > 0.0:
                snow_mask.add((x, y))
                snow_field[(x, y)] = best

    # Soft opaque contact shadow just under the lower snow rim
    for (x, y) in list(snow_mask):
        if (x, y + 1) not in snow_mask and y + 1 < 31:
            cv.px(x, y + 1, C["coolwhite"][0])
            if (x + 1, y + 1) not in snow_mask and x + 1 < 31 and y > 20:
                cv.px(x + 1, y + 1, C["pavement"][2])

    for (x, y) in snow_mask:
        is_edge = any(
            (x + dx, y + dy) not in snow_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            if (x, y + 1) not in snow_mask or (x + 1, y) not in snow_mask:
                cv.px(x, y, C["coolwhite"][0])
            else:
                cv.px(x, y, C["coolwhite"][1])
        else:
            # Shade snow drifts from top-left bright to bottom-right cool shade
            light = (36 - (x * 0.7 + y * 0.95)) / 22.0 + snow_field[(x, y)] * 0.45
            if rng.random() < 0.08:
                light += 0.08
            if light > 1.22:
                cv.px(x, y, C["white"][6])
            elif light > 1.02:
                cv.px(x, y, C["coolwhite"][5])
            elif light > 0.82:
                cv.px(x, y, C["coolwhite"][4])
            elif light > 0.62:
                cv.px(x, y, C["coolwhite"][3])
            else:
                cv.px(x, y, C["coolwhite"][2])

    # 2. Closed 3/4 top-down diagonal blue ice violin case
    ca = math.cos(math.radians(36.0))
    sa = math.sin(math.radians(36.0))
    ky = 0.78
    x0, y0 = 5.2, 4.6
    wall_h = 5

    def screen_to_violin(px_f, py_f):
        gx = px_f - x0
        gy = (py_f - y0) / ky
        s = gx * ca + gy * sa
        t = -gx * sa + gy * ca
        return s, t

    def in_lid_float(px_f, py_f):
        s, t = screen_to_violin(px_f, py_f)
        hw = violin_half_width(s)
        if hw < 0.0:
            return False, s, t, hw
        return abs(t) <= hw, s, t, hw

    lid_info = {}
    for y in range(32):
        for x in range(32):
            ok, s, t, hw = in_lid_float(x + 0.5, y + 0.5)
            if ok:
                lid_info[(x, y)] = (s, t, hw)

    wall_info = {}
    for y in range(32):
        for x in range(32):
            if (x, y) in lid_info:
                continue
            for dy in range(1, wall_h + 1):
                if (x, y - dy) in lid_info:
                    s, t, hw = lid_info[(x, y - dy)]
                    wall_info[(x, y)] = (dy, s, t, hw)
                    break

    case_all = set(lid_info.keys()) | set(wall_info.keys())

    # Contact shadow in snow directly beneath the ice case wall
    for (x, y) in case_all:
        for sy in (y + 1, y + 2):
            if (x, sy) in snow_mask and (x, sy) not in case_all:
                cv.px(x, sy, C["coolwhite"][0] if sy == y + 1 else C["coolwhite"][1])
        if (x + 1, y + 1) in snow_mask and (x + 1, y + 1) not in case_all:
            cv.px(x + 1, y + 1, C["coolwhite"][0])

    # Render top plane (domed blue ice lid)
    for (x, y), (s, t, hw) in lid_info.items():
        norm_t = t / max(0.35, hw)
        outer_edge = any(
            (x + dx, y + dy) not in case_all
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        front_rim = (x, y + 1) in wall_info or (x - 1, y + 1) in wall_info and (x, y + 1) not in lid_info

        if outer_edge:
            cv.px(x, y, C["glass"][0] if (x + y < 28) else C["blue"][0])
        elif (x, y + 1) in wall_info:
            # Crisp 3/4 bevel rim separating top lid plane from vertical case wall
            if s < 16.5:
                cv.px(x, y, C["glass"][6])
            elif s < 22.5:
                cv.px(x, y, C["glass"][5])
            else:
                cv.px(x, y, C["blue"][4])
        else:
            # Domed ice lid shading + crystalline diagonal ice facets
            dome = 1.0 - 0.55 * (norm_t * norm_t)
            tl_bias = (26.0 - s) / 26.0 * 0.32 - norm_t * 0.24
            facet = ((x * 2 + y) % 7 == 0) and (norm_t < 0.35)
            glint_band = abs((x - y) - 5) <= 1 or abs((x - y) - 10) <= 0
            score = dome + tl_bias

            if glint_band and score > 0.78 and abs(norm_t) < 0.65:
                cv.px(x, y, C["glass"][6])
            elif facet and score > 0.72:
                cv.px(x, y, C["blue"][5])
            elif score > 0.98:
                cv.px(x, y, C["glass"][5])
            elif score > 0.84:
                cv.px(x, y, C["blue"][5])
            elif score > 0.68:
                cv.px(x, y, C["blue"][4])
            elif score > 0.52:
                cv.px(x, y, C["glass"][4])
            else:
                cv.px(x, y, C["blue"][3])

    # Extra crystalline specular glints on neck, upper bout, and lower bout lid
    for gx, gy, gcol in [
        (8, 6, C["white"][6]),
        (9, 7, C["glass"][6]),
        (14, 8, C["white"][6]),
        (15, 8, C["glass"][6]),
        (15, 9, C["glass"][6]),
        (21, 12, C["white"][6]),
        (22, 12, C["glass"][6]),
        (22, 13, C["glass"][6]),
        (20, 13, C["blue"][5]),
    ]:
        if (gx, gy) in lid_info and (gx, gy + 1) in lid_info:
            cv.px(gx, gy, gcol)

    # Render vertical front/side wall of the closed case (depth, seam & clasps)
    for (x, y), (dy, s, t, hw) in wall_info.items():
        outer_edge = any(
            (x + dx, y + oy) not in case_all
            for dx, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if outer_edge:
            cv.px(x, y, C["glass"][0] if s < 19.0 else C["blue"][0])
            continue

        # Closed lid horizontal seam at dy == 2
        if dy == 2:
            cv.px(x, y, C["glass"][1] if s < 18.0 else C["blue"][1])
        elif dy == 1:
            # Upper lid overhang vertical lip
            if s < 13.5:
                cv.px(x, y, C["glass"][4])
            elif s < 21.0:
                cv.px(x, y, C["blue"][3])
            else:
                cv.px(x, y, C["glass"][3])
        elif dy == 3:
            if s < 12.5:
                cv.px(x, y, C["blue"][3])
            elif s < 20.5:
                cv.px(x, y, C["glass"][3])
            else:
                cv.px(x, y, C["blue"][2])
        else:
            if s < 14.0:
                cv.px(x, y, C["glass"][2])
            else:
                cv.px(x, y, C["blue"][1])

    # Small steel latches clamping the closed seam on upper bout and lower bout
    for lx, ly in [(11, 14), (20, 20)]:
        if (lx, ly) in wall_info:
            cv.px(lx, ly - 1, C["steel"][5])
            cv.px(lx, ly, C["steel"][3])

    # 3. Thick dark carry handle on the front-left pinched waist side wall
    # Bridges from upper-bout flank (13, 16) across the pinched waist to lower-bout flank (17, 19),
    # leaving (14..15, 17) and (15..16, 18) open so the pinched ice waist reads clearly behind it.
    handle_pixels = [
        # Upper bracket mount
        (12, 15, C["kuro"][0]), (13, 15, C["kuro"][0]),
        (11, 16, C["kuro"][0]), (12, 16, C["kuro"][4]), (13, 16, C["steel"][5]), (14, 16, C["kuro"][0]),
        # Thick arched dark grip bar
        (10, 17, C["kuro"][0]), (11, 17, C["kuro"][4]), (12, 17, C["kuro"][2]), (13, 17, C["kuro"][0]),
        (10, 18, C["kuro"][0]), (11, 18, C["kuro"][4]), (12, 18, C["kuro"][3]), (13, 18, C["kuro"][1]), (14, 18, C["kuro"][0]),
        (11, 19, C["kuro"][0]), (12, 19, C["kuro"][3]), (13, 19, C["kuro"][4]), (14, 19, C["kuro"][2]),
        (15, 19, C["kuro"][0]), (16, 19, C["kuro"][0]), (17, 19, C["steel"][4]), (18, 19, C["kuro"][0]),
        (12, 20, C["kuro"][0]), (13, 20, C["kuro"][2]), (14, 20, C["kuro"][3]), (15, 20, C["kuro"][2]), (16, 20, C["kuro"][1]), (17, 20, C["kuro"][0]),
        (13, 21, C["kuro"][0]), (14, 21, C["kuro"][0]), (15, 21, C["kuro"][0]), (16, 21, C["kuro"][0]),
    ]
    for hx, hy, hcol in handle_pixels:
        cv.px(hx, hy, hcol)

    # Contact shadow of thick dark handle on snow beneath it
    for sx, sy in [(11, 20), (12, 21), (13, 22), (14, 22), (15, 22), (16, 22)]:
        if (sx, sy) in snow_mask:
            cv.px(sx, sy, C["coolwhite"][0])

    # Subtle foreground snow puffs nestling the lower tail edge & head tip
    snow_overlap = [
        (21, 23, C["coolwhite"][1]), (22, 23, C["white"][6]), (23, 23, C["coolwhite"][5]), (24, 22, C["coolwhite"][4]),
        (21, 24, C["white"][6]), (22, 24, C["coolwhite"][5]), (23, 24, C["coolwhite"][4]),
        (5, 9, C["white"][6]), (6, 10, C["coolwhite"][4]),
    ]
    for sx, sy, scol in snow_overlap:
        cv.px(sx, sy, scol)

    return cv.img


def build_mitten_fire_screen():
    cv = Canvas(32, 32)
    rng = random.Random(202)

    # 1. Soft opaque contact shadow on the hearth floor under the two iron feet & screen
    shadow_rows = [
        (28, 7, 27, C["pavement"][1]),
        (29, 6, 14, C["pavement"][0]),
        (29, 15, 19, C["pavement"][1]),
        (29, 20, 28, C["pavement"][0]),
        (30, 7, 13, C["pavement"][1]),
        (30, 21, 27, C["pavement"][1]),
    ]
    for sy, x1, x2, col in shadow_rows:
        cv.hline(x1, x2, sy, col)

    # 2. Upright broad copper mitten body (x = 8..26, center x = 17)
    # 3/4 top-down perspective: 6px deep rounded top plane (y = 2..8+) above hammered front face
    def arch_offset(x):
        dx = abs(x - 17)
        table = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 1, 6: 1, 7: 2, 8: 4, 9: 6}
        return table.get(dx, 8)

    for x in range(8, 27):
        ao = arch_offset(x)
        y_top = 2 + ao
        y_rim = 7 + int(ao * 0.75)
        y_bot = 19

        for y in range(y_top, y_bot + 1):
            # Left and right outlines of copper palm
            if x == 8 or x == 26 or y == y_top:
                cv.px(x, y, C["orange"][0])
                continue

            if y < y_rim:
                # Clearly visible 3/4 top plane of the thick copper mitten dome
                tl = (26 - x) * 0.06 + (y_rim - y) * 0.08
                if tl > 1.05:
                    cv.px(x, y, C["orange"][5])
                elif tl > 0.72:
                    cv.px(x, y, C["orange"][4])
                elif tl > 0.42:
                    cv.px(x, y, C["orange"][3])
                else:
                    cv.px(x, y, C["rooftile"][4])
            elif y == y_rim:
                # Bright top-front bevel edge separating top plane from front face
                if x <= 17:
                    cv.px(x, y, C["orange"][5])
                elif x <= 22:
                    cv.px(x, y, C["orange"][4])
                else:
                    cv.px(x, y, C["orange"][3])
            else:
                # Hammered copper front face shaded top-left to bottom-right
                shade = (25 - x) * 0.055 + (19 - y) * 0.045
                if rng.random() < 0.14:
                    shade += 0.08 if ((x + y) % 2 == 0) else -0.07
                if x == 9:
                    cv.px(x, y, C["orange"][4] if y < 16 else C["orange"][3])
                elif x == 25:
                    cv.px(x, y, C["orange"][1])
                elif shade > 0.95:
                    cv.px(x, y, C["orange"][4])
                elif shade > 0.65:
                    cv.px(x, y, C["orange"][3])
                elif shade > 0.42:
                    cv.px(x, y, C["rooftile"][4])
                elif shade > 0.24:
                    cv.px(x, y, C["orange"][2])
                else:
                    cv.px(x, y, C["orange"][1])

    # Embossed inner hearth panel seam & copper rivets on the mitten front face
    for x in range(11, 24):
        ao_in = max(0, (abs(x - 17) - 3) // 2)
        yt = 10 + ao_in
        cv.px(x, yt, C["orange"][1])
        cv.px(x, yt + 1, C["orange"][4] if x < 19 else C["orange"][3])
    cv.vline(11, 12, 17, C["orange"][1])
    cv.vline(12, 12, 17, C["orange"][4])
    cv.vline(23, 12, 17, C["orange"][1])
    cv.hline(12, 22, 17, C["orange"][1])

    # Decorative copper rivets along the screen perimeter
    for rx, ry in [(10, 11), (13, 9), (17, 9), (21, 9), (24, 11), (10, 16), (24, 16)]:
        cv.px(rx, ry, C["orange"][5] if rx < 20 else C["orange"][4])

    # 3. Projecting copper thumb on the left side (x = 2..8, y = 9..18)
    # Leaves a crisp transparent V-notch at x = 6..7, y = 9..11 so the thumb reads unmistakably.
    thumb_pixels = [
        # Row 9: rounded thumb crown outline
        (3, 9, C["orange"][0]), (4, 9, C["orange"][0]),
        # Row 10: 3/4 top plane of thumb tip
        (2, 10, C["orange"][0]), (3, 10, C["orange"][5]), (4, 10, C["orange"][4]), (5, 10, C["orange"][0]),
        # Row 11: widening 3/4 top plane of thumb
        (2, 11, C["orange"][0]), (3, 11, C["orange"][4]), (4, 11, C["orange"][4]), (5, 11, C["orange"][3]), (6, 11, C["orange"][0]),
        # Row 12: front-top bevel of thumb tip + top plane bridging into palm
        (2, 12, C["orange"][0]), (3, 12, C["orange"][5]), (4, 12, C["orange"][5]), (5, 12, C["orange"][4]), (6, 12, C["orange"][3]), (7, 12, C["orange"][0]),
        # Row 13: thumb front face + bevel joining palm
        (2, 13, C["orange"][0]), (3, 13, C["orange"][4]), (4, 13, C["orange"][4]), (5, 13, C["orange"][5]),
        (6, 13, C["orange"][4]), (7, 13, C["orange"][3]), (8, 13, C["orange"][1]),
        # Row 14: shaded curved front of thumb
        (2, 14, C["orange"][0]), (3, 14, C["orange"][3]), (4, 14, C["orange"][3]), (5, 14, C["rooftile"][4]),
        (6, 14, C["orange"][3]), (7, 14, C["orange"][2]), (8, 14, C["orange"][1]),
        # Row 15
        (3, 15, C["orange"][0]), (4, 15, C["orange"][2]), (5, 15, C["orange"][2]), (6, 15, C["orange"][2]),
        (7, 15, C["orange"][1]), (8, 15, C["orange"][1]),
        # Row 16
        (4, 16, C["orange"][0]), (5, 16, C["orange"][1]), (6, 16, C["orange"][1]), (7, 16, C["orange"][1]), (8, 16, C["orange"][1]),
        # Row 17: underside outline of thumb
        (5, 17, C["orange"][0]), (6, 17, C["orange"][0]), (7, 17, C["orange"][1]), (8, 17, C["orange"][1]),
        # Row 18: base tuck into cuff
        (7, 18, C["orange"][0]),
    ]
    for tx, ty, tcol in thumb_pixels:
        cv.px(tx, ty, tcol)

    # 4. Broad flared copper cuff (x = 6..28, y = 19..26) with 3/4 top ledge & 3 wide vent slots
    # y = 19: cuff top plane back seam
    cv.px(6, 19, C["orange"][0])
    cv.px(7, 19, C["orange"][4])
    for x in range(8, 27):
        cv.px(x, 19, C["orange"][1] if x > 14 else C["brick"][2])
    cv.px(27, 19, C["orange"][2])
    cv.px(28, 19, C["orange"][0])

    # y = 20: bright protruding 3/4 cuff top ledge
    cv.px(6, 20, C["orange"][0])
    for x in range(7, 28):
        if x <= 15:
            cv.px(x, 20, C["orange"][5])
        elif x <= 22:
            cv.px(x, 20, C["orange"][4])
        else:
            cv.px(x, 20, C["orange"][3])
    cv.px(28, 20, C["orange"][0])

    # y = 21..25: cuff front face body
    for y in range(21, 26):
        cv.px(6, y, C["orange"][0])
        cv.px(28, y, C["orange"][0])
        for x in range(7, 28):
            if x <= 11:
                col = C["orange"][4] if y <= 22 else C["orange"][3]
            elif x <= 19:
                col = C["orange"][3] if y <= 23 else C["rooftile"][4]
            elif x <= 24:
                col = C["orange"][2]
            else:
                col = C["orange"][1]
            cv.px(x, y, col)

    # y = 26: cuff bottom copper outline
    cv.hline(6, 28, 26, C["orange"][0])

    # Three wide vent slots across the cuff: (8..12), (15..19), (22..26), each 5px wide x 2px tall
    slot_ranges = [
        (8, 12, C["orange"][5]),
        (15, 19, C["orange"][4]),
        (22, 26, C["orange"][3]),
    ]
    for sx1, sx2, lip_col in slot_ranges:
        for sx in range(sx1, sx2 + 1):
            # Deep pierced slot opening
            cv.px(sx, 22, C["orange"][0] if sx == sx1 else C["ink"][0])
            cv.px(sx, 23, C["brick"][0] if sx == sx1 else C["ink"][1])
            # Upward-facing pierced copper thickness lip below each wide vent slot
            cv.px(sx, 24, lip_col)

    # 5. Two sturdy wrought-iron feet in 3/4 view (steel ramp, outlined in steel[0])
    def draw_iron_foot(fx):
        # Bracket bolted onto lower cuff face (y = 25..26) + forward-splayed 3/4 iron foot (y = 27..29)
        cv.hline(fx + 1, fx + 3, 25, C["steel"][0])
        cv.px(fx, 26, C["steel"][0])
        cv.px(fx + 1, 26, C["steel"][4])
        cv.px(fx + 2, 26, C["steel"][5])  # iron rivet highlight
        cv.px(fx + 3, 26, C["steel"][2])
        cv.px(fx + 4, 26, C["steel"][0])

        # Visible 3/4 top plane of iron foot extending forward
        cv.px(fx, 27, C["steel"][0])
        cv.px(fx + 1, 27, C["steel"][5])
        cv.px(fx + 2, 27, C["steel"][4])
        cv.px(fx + 3, 27, C["steel"][3])
        cv.px(fx + 4, 27, C["steel"][0])

        # Front toe bevel & dark steel outline
        cv.px(fx, 28, C["steel"][0])
        cv.px(fx + 1, 28, C["steel"][3])
        cv.px(fx + 2, 28, C["steel"][2])
        cv.px(fx + 3, 28, C["steel"][1])
        cv.px(fx + 4, 28, C["steel"][0])

        cv.hline(fx, fx + 4, 29, C["steel"][0])

    draw_iron_foot(8)
    draw_iron_foot(22)

    return cv.img


def build_snow_capped_cider_jug():
    cv = Canvas(32, 32)
    rng = random.Random(303)

    # 1. Background snow bed around base of the squat jug (y = 21..30, x = 2..28)
    snow_ellipses = [
        (12.5, 25.6, 10.8, 4.1),
        (7.2, 25.8, 5.5, 3.3),
        (19.8, 26.0, 7.6, 3.4),
        (13.0, 27.0, 9.2, 3.0),
    ]
    snow_mask = set()
    for y in range(20, 31):
        for x in range(1, 30):
            inside = False
            for cx, cy, rx, ry in snow_ellipses:
                if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                    inside = True
                    break
            if inside:
                snow_mask.add((x, y))

    # Opaque contact shadow beneath the snow mound
    for (x, y) in list(snow_mask):
        if (x, y + 1) not in snow_mask and y + 1 <= 30:
            cv.px(x, y + 1, C["coolwhite"][0])

    for (x, y) in snow_mask:
        edge = any(
            (x + dx, y + dy) not in snow_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if edge:
            cv.px(x, y, C["coolwhite"][0] if (y >= 26 or x >= 20) else C["coolwhite"][1])
        else:
            val = (26 - x) * 0.045 + (29 - y) * 0.14
            if val > 1.28:
                cv.px(x, y, C["white"][6])
            elif val > 1.02:
                cv.px(x, y, C["coolwhite"][5])
            elif val > 0.76:
                cv.px(x, y, C["coolwhite"][4])
            elif val > 0.52:
                cv.px(x, y, C["coolwhite"][3])
            else:
                cv.px(x, y, C["coolwhite"][2])

    # 2. Squat amber cider jug (centered at x = 12, spanning x = 3..21, y = 8..24)
    # Row spans: (y -> (x_left, x_right))
    jug_rows = {
        8: (9, 15),    # rolled mouth rim top
        9: (8, 16),    # rolled mouth collar front
        10: (9, 15),   # short pinched neck
        11: (7, 17),   # upper shoulder flare
        12: (5, 19),   # 3/4 top shoulder plane
        13: (4, 20),   # broad top shoulder plane
        14: (3, 21),   # shoulder ridge
        15: (3, 21),   # upper squat belly
        16: (3, 21),   # mid squat belly
        17: (3, 21),   # widest squat belly
        18: (3, 21),   # widest squat belly
        19: (3, 21),   # lower squat belly
        20: (3, 21),   # lower squat belly
        21: (4, 20),   # base curve into snow
        22: (5, 19),   # base curve
        23: (6, 18),   # nestled in snow
        24: (8, 16),   # bottom contact crease
    }

    jug_mask = set()
    for y, (xl, xr) in jug_rows.items():
        for x in range(xl, xr + 1):
            jug_mask.add((x, y))

    # Snow contact shadow crease around jug base
    for x in range(4, 22):
        for y in range(22, 27):
            if (x, y) in snow_mask and (x, y) not in jug_mask:
                if (x, y - 1) in jug_mask or (x - 1, y) in jug_mask or (x + 1, y) in jug_mask:
                    cv.px(x, y, C["coolwhite"][1] if x < 12 else C["coolwhite"][0])

    for (x, y) in sorted(jug_mask):
        xl, xr = jug_rows[y]
        is_outline = (
            x == xl
            or x == xr
            or (x, y - 1) not in jug_mask
            or (x, y + 1) not in jug_mask
        )
        if is_outline:
            cv.px(x, y, C["floorwood"][0] if (x >= 13 or y >= 21) else C["orange"][0])
            continue

        # Rolled lip collar (y = 9) and neck pinch (y = 10)
        if y == 9:
            if x <= 11:
                cv.px(x, y, C["orange"][5])
            elif x <= 13:
                cv.px(x, y, C["orange"][4])
            else:
                cv.px(x, y, C["orange"][2])
            continue
        if y == 10:
            cv.px(x, y, C["orange"][2] if x <= 12 else C["orange"][1])
            continue

        # 3/4 elliptical shoulder molding curve separating visible top shoulder dome from front belly
        dx_norm = (x - 12.0) / 8.5
        y_shoulder_curve = 14.2 + 2.1 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))

        if y <= y_shoulder_curve:
            # Clearly visible 3/4 top shoulder plane (~38% of jug height), lit from top-left
            dist_hl = math.hypot((x - 8.2) / 3.2, (y - 12.6) / 1.8)
            if dist_hl < 0.72:
                cv.px(x, y, C["cream"][6])
            elif dist_hl < 1.15:
                cv.px(x, y, C["yellow"][5])
            elif dist_hl < 1.75:
                cv.px(x, y, C["orange"][5])
            elif x <= 14:
                cv.px(x, y, C["orange"][4])
            elif x <= 17:
                cv.px(x, y, C["orange"][3])
            else:
                cv.px(x, y, C["orange"][2])
        else:
            # Squat front belly with translucent amber shading + warm golden cider core glow
            belly_glow = math.hypot((x - 10.5) / 4.2, (y - 19.2) / 2.6)
            if abs(y - y_shoulder_curve) < 0.95:
                # Crisp 3/4 elliptical shoulder ridge highlight/shadow
                cv.px(x, y, C["orange"][4] if x < 14 else (C["orange"][2] if x < 18 else C["orange"][1]))
            elif x == xl + 1 and 15 <= y <= 20:
                # Left glass edge Fresnel reflection
                cv.px(x, y, C["orange"][4] if y < 19 else C["orange"][3])
            elif belly_glow < 0.85:
                cv.px(x, y, C["yellow"][4])
            elif belly_glow < 1.30:
                cv.px(x, y, C["orange"][4])
            elif x <= 15 and y <= 21:
                cv.px(x, y, C["orange"][3])
            elif x <= 18 and y <= 22:
                cv.px(x, y, C["orange"][2])
            else:
                cv.px(x, y, C["orange"][1] if (x + y) % 3 != 0 else C["brick"][2])

    # 3. Cork stopper seated in jug mouth (x = 10..14, y = 6..8)
    for y in range(6, 9):
        for x in range(10, 15):
            if x == 10 or x == 14:
                cv.px(x, y, C["cedar"][0])
            elif x == 11:
                cv.px(x, y, C["cedar"][5])
            elif x == 12:
                cv.px(x, y, C["cedar"][4])
            else:
                cv.px(x, y, C["cedar"][2])
    # Dark elliptical inner mouth crease around base of cork
    for x in range(10, 15):
        cv.px(x, 8, C["orange"][0] if x in (10, 14) else C["cedar"][3])

    # 4. Plump white snow mound capping the cork (x = 8..16, y = 2..6)
    snow_cap = [
        # Row 2: rounded snow dome crown
        (10, 2, C["coolwhite"][1]), (11, 2, C["coolwhite"][1]), (12, 2, C["coolwhite"][1]),
        (13, 2, C["coolwhite"][1]), (14, 2, C["coolwhite"][0]),
        # Row 3: bright top-left snow highlight
        (9, 3, C["coolwhite"][1]), (10, 3, C["white"][6]), (11, 3, C["white"][6]), (12, 3, C["white"][6]),
        (13, 3, C["coolwhite"][5]), (14, 3, C["coolwhite"][4]), (15, 3, C["coolwhite"][0]),
        # Row 4: full snow mound width
        (8, 4, C["coolwhite"][1]), (9, 4, C["white"][6]), (10, 4, C["white"][6]), (11, 4, C["coolwhite"][5]),
        (12, 4, C["coolwhite"][5]), (13, 4, C["coolwhite"][4]), (14, 4, C["coolwhite"][3]),
        (15, 4, C["coolwhite"][2]), (16, 4, C["coolwhite"][0]),
        # Row 5: lower shaded puff resting on cork
        (8, 5, C["coolwhite"][0]), (9, 5, C["coolwhite"][4]), (10, 5, C["coolwhite"][3]),
        (11, 5, C["coolwhite"][3]), (12, 5, C["coolwhite"][2]), (13, 5, C["coolwhite"][2]),
        (14, 5, C["coolwhite"][1]), (15, 5, C["coolwhite"][1]), (16, 5, C["coolwhite"][0]),
        # Row 6: soft overhanging side drips framing visible cork at x = 10..14, y = 6..8
        (9, 6, C["coolwhite"][0]), (11, 6, C["coolwhite"][0]), (12, 6, C["coolwhite"][0]),
        (13, 6, C["coolwhite"][0]), (15, 6, C["coolwhite"][0]),
    ]
    for sx, sy, scol in snow_cap:
        cv.px(sx, sy, scol)

    # 5. Thick amber loop handle on the right side (x = 16..29, y = 9..22)
    # Clear the interior hole (y = 12..19, x = 20..25) to pure transparent first
    for hy in range(12, 20):
        xl_hole = 20 if hy == 12 else (21 if hy == 13 else 22)
        for hx in range(xl_hole, 26):
            cv.px(hx, hy, TRANSPARENT)

    # Top arch of loop handle (y = 9..11) with visible 3/4 top plane
    cv.hline(17, 25, 9, C["floorwood"][0])
    cv.px(17, 10, C["orange"][4])
    for hx in range(18, 26):
        cv.px(hx, 10, C["orange"][5] if hx <= 22 else C["orange"][4])
    cv.px(26, 10, C["orange"][3])
    cv.px(27, 10, C["floorwood"][0])

    cv.px(18, 11, C["orange"][3])
    cv.px(19, 11, C["orange"][2])
    cv.px(20, 11, C["floorwood"][0])
    # Frosty ice root gripping underside of top handle arch (x = 21..25)
    cv.px(21, 11, C["glass"][2])
    cv.px(22, 11, C["coolwhite"][5])
    cv.px(23, 11, C["glass"][6])
    cv.px(24, 11, C["glass"][4])
    cv.px(25, 11, C["glass"][2])
    cv.px(26, 11, C["orange"][4])
    cv.px(27, 11, C["orange"][3])
    cv.px(28, 11, C["floorwood"][0])

    # Vertical outer loop strap (x = 26..29, y = 12..19)
    for hy in range(12, 20):
        cv.px(26, hy, C["floorwood"][0])
        cv.px(27, hy, C["orange"][4] if hy <= 15 else C["orange"][3])
        cv.px(28, hy, C["orange"][3] if hy <= 14 else (C["orange"][2] if hy <= 17 else C["orange"][1]))
        cv.px(29, hy, C["floorwood"][0])

    # Lower return arch of loop handle joining lower belly (y = 20..22)
    cv.hline(22, 25, 20, C["floorwood"][0])
    cv.px(26, 20, C["orange"][3])
    cv.px(27, 20, C["orange"][2])
    cv.px(28, 20, C["floorwood"][0])

    cv.px(21, 21, C["orange"][2])
    for hx in range(22, 27):
        cv.px(hx, 21, C["orange"][2] if hx <= 24 else C["orange"][1])
    cv.px(27, 21, C["floorwood"][0])
    cv.hline(21, 26, 22, C["floorwood"][0])

    # 6. Single thick icicle hanging down from the top arch, filling half the loop handle
    # Leaves transparent loop opening at (20,12), (25,15), (22,16), (25,16), (22,17), (24..25,17), and rows 18..19
    icicle_pixels = [
        # y = 12 (5px wide thick base)
        (21, 12, C["glass"][1]), (22, 12, C["white"][6]), (23, 12, C["glass"][6]),
        (24, 12, C["glass"][4]), (25, 12, C["glass"][1]),
        # y = 13 (5px wide upper shaft)
        (21, 13, C["glass"][1]), (22, 13, C["white"][6]), (23, 13, C["glass"][5]),
        (24, 13, C["glass"][3]), (25, 13, C["glass"][1]),
        # y = 14 (4px wide mid shaft)
        (22, 14, C["glass"][1]), (23, 14, C["glass"][6]), (24, 14, C["glass"][4]), (25, 14, C["glass"][1]),
        # y = 15 (3px wide taper; x = 25 stays transparent)
        (22, 15, C["glass"][1]), (23, 15, C["white"][6]), (24, 15, C["glass"][2]),
        # y = 16 (2px wide taper; x = 22, 25 stay transparent)
        (23, 16, C["glass"][5]), (24, 16, C["glass"][1]),
        # y = 17 (1px sharp icicle point; rows 18..19 below remain open transparent loop space)
        (23, 17, C["glass"][1]),
    ]
    for ix, iy, icol in icicle_pixels:
        cv.px(ix, iy, icol)

    # 7. Foreground snow drift puffs nestling the bottom front curve of the cider jug
    fg_snow = [
        (5, 22, C["coolwhite"][1]), (6, 23, C["white"][6]), (7, 23, C["white"][6]),
        (8, 24, C["coolwhite"][1]), (9, 24, C["white"][6]), (10, 24, C["white"][6]),
        (11, 24, C["coolwhite"][5]), (12, 24, C["coolwhite"][4]), (13, 24, C["coolwhite"][4]),
        (14, 24, C["coolwhite"][3]), (15, 24, C["coolwhite"][3]), (16, 24, C["coolwhite"][2]),
        (17, 23, C["coolwhite"][3]), (18, 23, C["coolwhite"][2]),
        (7, 24, C["white"][6]), (8, 25, C["white"][6]), (9, 25, C["coolwhite"][5]),
        (10, 25, C["coolwhite"][5]), (11, 25, C["coolwhite"][4]),
    ]
    for sx, sy, scol in fg_snow:
        cv.px(sx, sy, scol)

    return cv.img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected size (32, 32), got {img.size}")

    px = img.load()
    opaque_count = 0
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image contains no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-ice-violin-case": build_ice_violin_case(),
        "fa-mitten-fire-screen": build_mitten_fire_screen(),
        "fa-snow-capped-cider-jug": build_snow_capped_cider_jug(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()