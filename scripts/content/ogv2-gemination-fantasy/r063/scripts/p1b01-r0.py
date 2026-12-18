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


def hex_to_rgba(h, alpha=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


class PixelCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, col)

    def rect(self, x1, y1, x2, y2, col):
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, col)

    def ellipse_points(self, cx, cy, rx, ry):
        pts = set()
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / (rx + 0.25)
                dy = (y - cy) / (ry + 0.25)
                if dx * dx + dy * dy <= 1.0:
                    pts.add((x, y))
        return pts

    def apply_layer(self, color_map, outline_col=None):
        """Blit a dict of {(x, y): rgba} with an optional 4-connected 1px outer outline."""
        if outline_col is not None:
            for (x, y) in list(color_map.keys()):
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if (nx, ny) not in color_map:
                        self.set(nx, ny, outline_col)
        for (x, y), col in color_map.items():
            self.set(x, y, col)


def draw_upright_kettle_helmet(c, cx, cy_brim, rx_brim, ry_brim, dome_h, tilt_x=0.0):
    steel = PAL["steel"]
    brass = PAL["yellow"]
    layer = {}

    # 1. Wide flared kettle brim (sloping up from outer rim to dome neck)
    steps = 10
    for i in range(steps + 1):
        t = i / steps
        cy_t = cy_brim - 1.9 * t
        cx_t = cx + tilt_x * 0.25 * t
        rx_t = rx_brim - 2.4 * t
        ry_t = ry_brim - 0.9 * t
        for (x, y) in c.ellipse_points(cx_t, cy_t, rx_t, ry_t):
            dx = (x - cx_t) / max(1.0, rx_t)
            dy = (y - cy_t) / max(1.0, ry_t)
            # Top-left lighting across sloped brim
            light = -0.68 * dx - 0.35 * dy + 0.12 * (1.0 - t)
            if light > 0.42:
                col = steel[5]
            elif light > 0.14:
                col = steel[4]
            elif light > -0.15:
                col = steel[3]
            elif light > -0.42:
                col = steel[2]
            else:
                col = steel[1]
            # Subtle bright rim catch-light on front-left edge
            if i == 0 and -0.75 <= dx <= 0.05 and dy >= 0.35:
                col = steel[5]
            layer[(x, y)] = col

    # 2. Domed iron bowl rising above the brim
    cx_d = cx + tilt_x * 0.35
    cy_d = cy_brim - 2.1
    rx_d = rx_brim - 2.8
    ry_d = 1.85

    x_min = max(0, int(math.floor(cx_d - rx_d - 1)))
    x_max = min(c.w - 1, int(math.ceil(cx_d + rx_d + 1)))
    for x in range(x_min, x_max + 1):
        nx = (x - cx_d) / (rx_d + 0.22)
        if abs(nx) > 1.0:
            continue
        span = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top = int(math.ceil(cy_d - dome_h * span))
        y_bot = int(math.floor(cy_d + ry_d * span))
        for y in range(y_top, y_bot + 1):
            ny = (y - (cy_d - 0.25 * dome_h)) / max(1.0, dome_h * 0.85)
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx * 0.75 + ny * ny * 0.45)))
            dot = -0.60 * nx - 0.52 * ny + 0.52 * nz
            if dot > 0.74:
                col = steel[6]
            elif dot > 0.50:
                col = steel[5]
            elif dot > 0.24:
                col = steel[4]
            elif dot > -0.02:
                col = steel[3]
            elif dot > -0.28:
                col = steel[2]
            else:
                col = steel[1]
            layer[(x, y)] = col

        # Dark junction crease & dwarf brass-riveted collar band at base of dome
        if y_bot >= y_top:
            layer[(x, y_bot)] = steel[1] if nx > -0.2 else steel[2]
            band_y = y_bot - 1
            if band_y >= y_top:
                dx_int = int(round(x - cx_d))
                if dx_int in (-4, -1, 2, 5):
                    layer[(x, band_y)] = brass[4] if nx < 0.2 else brass[2]
                else:
                    layer[(x, band_y)] = steel[2] if nx < 0.1 else steel[1]

    # 3. Dwarven raised central crest ridge over the crown
    ridge_x = int(round(cx_d))
    y_crest_top = int(math.ceil(cy_d - dome_h))
    y_crest_bot = int(math.floor(cy_d + ry_d)) - 1
    for y in range(y_crest_top, y_crest_bot + 1):
        if (ridge_x, y) in layer:
            layer[(ridge_x, y)] = steel[5] if y < cy_d - 1 else steel[4]
        if (ridge_x + 1, y) in layer:
            layer[(ridge_x + 1, y)] = steel[2] if y > y_crest_top + 1 else steel[3]

    c.apply_layer(layer, outline_col=steel[0])


def make_dwarf_kettle_helmet_rack():
    c = PixelCanvas(32, 48)
    ink = PAL["ink"]
    brass = PAL["yellow"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    wood = PAL["wood"]

    # 1. Soft opaque contact shadow on floor
    for (x, y) in c.ellipse_points(15.5, 43.8, 9.5, 2.3):
        c.set(x, y, ink[1])
    for (x, y) in c.ellipse_points(11.0, 42.2, 6.2, 1.8):
        c.set(x, y, ink[1])
    for (x, y) in c.ellipse_points(15.5, 43.6, 7.2, 1.5):
        c.set(x, y, ink[0])
    for (x, y) in c.ellipse_points(11.2, 42.0, 4.2, 1.0):
        c.set(x, y, ink[0])

    # 2. Brass tree stand (base disc, claw feet, turned central column, branches)
    stand = {}

    # Stepped circular brass base in 3/4 view
    for (x, y) in c.ellipse_points(16.0, 42.8, 7.2, 2.1):
        stand[(x, y)] = brass[1] if x > 16 else brass[2]
    for (x, y) in c.ellipse_points(16.0, 41.8, 7.0, 2.0):
        dx = (x - 16.0) / 7.0
        dy = (y - 41.8) / 2.0
        val = -0.65 * dx - 0.35 * dy
        if val > 0.35:
            stand[(x, y)] = brass[5]
        elif val > 0.05:
            stand[(x, y)] = brass[4]
        elif val > -0.28:
            stand[(x, y)] = brass[3]
        else:
            stand[(x, y)] = brass[2]

    # Raised center boss collar around pole foot
    for (x, y) in c.ellipse_points(15.8, 40.5, 3.3, 1.3):
        stand[(x, y)] = brass[4] if x <= 15 else (brass[3] if x <= 17 else brass[2])
    stand[(14, 40)] = brass[5]

    # Three dwarf brass ball feet around base rim
    for fx, fy, shade in ((9, 43, brass[4]), (16, 45, brass[3]), (23, 43, brass[2])):
        stand[(fx, fy)] = shade
        stand[(fx, fy - 1)] = brass[5] if fx <= 16 else brass[3]

    # Central vertical brass pole (x=15..16 interior, outlined to x=14..17)
    for y in range(11, 41):
        stand[(15, y)] = brass[4] if y % 7 != 0 else brass[5]
        stand[(16, y)] = brass[2]

    # Turned brass rings along central pole
    for ry in (17, 26, 35):
        stand[(14, ry)] = brass[5]
        stand[(15, ry)] = brass[4]
        stand[(16, ry)] = brass[3]
        stand[(17, ry)] = brass[1]

    # Upper-left small side peg & ball finial peeking out
    for px, py, col in ((13, 17, brass[3]), (12, 16, brass[4]), (11, 15, brass[4]), (10, 14, brass[5]), (10, 15, brass[3])):
        stand[(px, py)] = col

    # Middle-right curved branch supporting Helmet 2
    for px, py, col in (
        (17, 25, brass[2]), (18, 25, brass[3]), (18, 24, brass[4]),
        (19, 24, brass[3]), (19, 23, brass[4]), (20, 23, brass[3]),
        (21, 22, brass[4]),
    ):
        stand[(px, py)] = col

    # Lower-right empty curved brass hook & ball finial (shows tree stand silhouette clearly)
    for px, py, col in (
        (17, 34, brass[2]), (18, 34, brass[3]), (19, 34, brass[2]),
        (19, 33, brass[4]), (20, 33, brass[3]), (21, 33, brass[2]),
        (21, 32, brass[4]), (22, 32, brass[3]),
        (22, 30, brass[5]), (23, 30, brass[4]), (22, 31, brass[4]), (23, 31, brass[2]),
    ):
        stand[(px, py)] = col

    # Lower-left branch extending into the lowest tilted helmet
    for px, py, col in (
        (14, 34, brass[3]), (13, 34, brass[4]), (13, 33, brass[4]), (12, 33, brass[3]), (11, 32, brass[4])
    ):
        stand[(px, py)] = col

    c.apply_layer(stand, outline_col=brass[0])

    # 3. Top Helmet (highest, brim down on top peg)
    draw_upright_kettle_helmet(c, cx=14.2, cy_brim=10.4, rx_brim=9.0, ry_brim=2.7, dome_h=6.2, tilt_x=-0.2)

    # 4. Middle Helmet (middle height, nested on right branch, brim down)
    draw_upright_kettle_helmet(c, cx=20.2, cy_brim=22.4, rx_brim=8.8, ry_brim=2.7, dome_h=6.0, tilt_x=0.4)

    # 5. Lowest Helmet (tilted on lower-left peg so its open underside & padded interior face viewer)
    # Symmetry axis points down-right (+e2); major ellipse axis runs along (+e1)
    cos_a = 0.788
    sin_a = -0.616
    cx0, cy0 = 11.2, 34.2

    low_dome = {}
    # Exterior dome projecting toward upper-left behind the tilted brim
    for y in range(23, 38):
        for x in range(1, 16):
            dx = x - 10.6
            dy = y - 33.8
            u = dx * cos_a + dy * sin_a
            v = -dx * sin_a + dy * cos_a
            # v < 0 is toward crown apex
            if -7.4 <= v <= 0.5:
                t = max(0.0, min(1.0, -v / 7.4))
                max_u = 5.5 * math.sqrt(max(0.0, 1.0 - t * t))
                if abs(u) <= max_u:
                    # Top-left lighting on tilted iron dome
                    nu = u / 5.5
                    light = -0.35 * nu - 0.55 * (v / 7.4) - 0.35 * ((x - 8.0) / 6.0)
                    if light > 0.52:
                        col = steel[6]
                    elif light > 0.30:
                        col = steel[5]
                    elif light > 0.08:
                        col = steel[4]
                    elif light > -0.15:
                        col = steel[3]
                    else:
                        col = steel[2]
                    # Brass-riveted crown band just behind the brim
                    if -1.9 <= v <= -0.9:
                        if int(round(u)) in (-3, 0, 3):
                            col = brass[4] if u < 1 else brass[2]
                        else:
                            col = steel[2] if u < 0 else steel[1]
                    low_dome[(x, y)] = col

    c.apply_layer(low_dome, outline_col=steel[0])

    # Tilted wide brim ring + quilted padded interior
    low_brim = {}
    pad_interior = {}
    a_brim, b_brim = 7.4, 4.7
    a_open, b_open = 5.1, 3.3

    for y in range(25, 43):
        for x in range(2, 21):
            dx = x - cx0
            dy = y - cy0
            u = dx * cos_a + dy * sin_a
            v = -dx * sin_a + dy * cos_a

            # Slight offset for interior cavity center
            u_in = u - 0.1
            v_in = v - 0.25
            d_brim = (u / a_brim) ** 2 + (v / b_brim) ** 2
            d_open = (u_in / a_open) ** 2 + (v_in / b_open) ** 2

            if d_open <= 1.0:
                # Inside the helmet mouth: leather sweatband rim + quilted padded cushions
                if d_open >= 0.74:
                    pad_interior[(x, y)] = wood[2] if (u_in < 0 and v_in > -0.5) else wood[1]
                else:
                    # Cross-stitched quilt seams dividing 4 plump padded segments
                    seam = abs(u_in) < 0.58 or abs(v_in) < 0.48
                    if abs(u_in) < 0.58 and abs(v_in) < 0.48:
                        pad_interior[(x, y)] = cream[0]
                    elif seam:
                        pad_interior[(x, y)] = cream[1] if v_in < 0.2 else cream[2]
                    else:
                        # Upper recess is shaded under rim overhang; lower cushions catch soft light
                        cushion_light = 0.28 * v_in - 0.18 * u_in
                        if cushion_light > 0.35:
                            pad_interior[(x, y)] = cream[6]
                        elif cushion_light > 0.05:
                            pad_interior[(x, y)] = cream[5]
                        elif cushion_light > -0.28:
                            pad_interior[(x, y)] = cream[4]
                        else:
                            pad_interior[(x, y)] = cream[3]
            elif d_brim <= 1.0:
                # Underside & rolled rim of the tilted wide iron kettle brim
                if d_brim >= 0.80 and (x - cx0) + (y - cy0) < 1.5:
                    col = steel[5] if x < 9 else steel[4]
                elif v < -0.8:
                    col = steel[2] if u > 0 else steel[3]
                elif u < -1.5:
                    col = steel[4]
                elif u > 2.2:
                    col = steel[1]
                else:
                    col = steel[3] if v > 0.5 else steel[2]
                low_brim[(x, y)] = col

    c.apply_layer(low_brim, outline_col=steel[0])
    # Dark inner iron rim separating underside brim from leather/padded liner
    for (x, y), col in pad_interior.items():
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in pad_interior and (nx, ny) in low_brim:
                c.set(nx, ny, steel[0])
    for (x, y), col in pad_interior.items():
        c.set(x, y, col)

    return c.img


def make_granite_flour_scoop_bin():
    rng = random.Random(101)
    c = PixelCanvas(32, 32)
    granite = PAL["concrete"]
    pave = PAL["pavement"]
    asphalt = PAL["asphalt"]
    flour = PAL["white"]
    copper = PAL["orange"]

    # 1. Ground contact shadow (opaque dark pixels only)
    c.rect(4, 27, 27, 28, pave[0])
    c.rect(5, 27, 26, 28, asphalt[0])
    c.hline(3, 28, 27, pave[0])
    c.rect(11, 28, 20, 29, asphalt[0])
    c.hline(12, 19, 30, pave[0])

    # 2. Square granite bin body in strict 3/4 top-down view
    bin_map = {}

    # Top flat back deck (x=5..26, y=3..7)
    for y in range(3, 8):
        for x in range(5, 27):
            if y == 3:
                col = granite[6] if x < 20 else granite[5]
            elif y == 7:
                col = granite[4] if x < 18 else granite[3]
            else:
                col = granite[5] if x < 19 else granite[4]
                r = rng.random()
                if r < 0.14:
                    col = granite[6]
                elif r < 0.28:
                    col = granite[3]
            bin_map[(x, y)] = col

    # Slanted side cheeks & deep interior cavity (y=8..15)
    for y in range(8, 16):
        # Left thick granite cheek (x=5..6) sloping forward & down
        bin_map[(5, y)] = granite[5] if y < 12 else granite[4]
        bin_map[(6, y)] = granite[3] if y < 13 else granite[4]

        # Right thick granite cheek (x=25..26) sloping forward & down
        bin_map[(25, y)] = granite[1]
        bin_map[(26, y)] = granite[4] if y < 11 else granite[3]

        # Recessed granite interior back & diagonal side wedges proving slanted mouth depth
        slope_depth = max(0, 14 - y)
        for x in range(7, 25):
            if x >= 25 - max(1, slope_depth // 2):
                # Inner-right granite wall faces top-left light
                bin_map[(x, y)] = granite[3] if y > 9 else granite[2]
            elif x < 7 + max(1, slope_depth // 3):
                # Inner-left granite wall in cast shadow
                bin_map[(x, y)] = granite[0] if y < 10 else granite[1]
            else:
                # Deep back granite wall behind flour mound
                bin_map[(x, y)] = granite[1] if y > 8 else granite[0]

    # Front lip & sturdy lower front granite face (y=16..24, x=5..26)
    for y in range(16, 25):
        for x in range(5, 27):
            if y == 16:
                col = granite[6] if x < 17 else granite[5]
            elif y == 17:
                col = granite[2] if 7 <= x <= 24 else granite[3]
            else:
                # Corner pillars & recessed carved panel
                if x in (5, 6):
                    col = granite[4]
                elif x in (25, 26):
                    col = granite[1] if x == 26 else granite[2]
                elif x == 7 and 18 <= y <= 23:
                    col = granite[1]
                elif y == 18 and 7 <= x <= 24:
                    col = granite[1]
                else:
                    col = granite[3] if x < 17 else granite[2]
                    r = rng.random()
                    if r < 0.14:
                        col = granite[4] if x < 20 else granite[3]
                    elif r < 0.27:
                        col = granite[1]
                    elif r < 0.34:
                        col = pave[2]
            bin_map[(x, y)] = col

    # Heavy bottom plinth base (x=4..27, y=24..26)
    for x in range(4, 28):
        bin_map[(x, 24)] = granite[5] if x < 15 else (granite[4] if x < 23 else granite[3])
        bin_map[(x, 25)] = granite[3] if x < 15 else (granite[2] if x < 23 else granite[1])
        bin_map[(x, 26)] = granite[2] if x < 14 else granite[1]

    c.apply_layer(bin_map, outline_col=granite[0])

    # 3. Plump white flour mound visible inside the wide slanted mouth (x=7..24, y=8..15)
    for y in range(8, 16):
        for x in range(7, 25):
            # Two overlapping soft domes forming a scooped heap of flour
            d1 = ((x - 13.5) / 6.8) ** 2 + ((y - 14.2) / 6.2) ** 2
            d2 = ((x - 19.5) / 5.4) ** 2 + ((y - 14.8) / 4.8) ** 2
            if d1 <= 1.0 or d2 <= 1.0 or y >= 14:
                if y == 8 and (x < 10 or x > 17):
                    continue
                if y == 9 and (x < 8 or x > 21):
                    continue
                # Shade mound from snowy top-left crest to soft grey-white lower-right folds
                nx = (x - 14.5) / 8.5
                ny = (y - 11.5) / 4.5
                light = -0.58 * nx - 0.48 * ny
                # Subtle scooped hollow in front-right of mound
                scoop = ((x - 17.5) / 3.2) ** 2 + ((y - 12.8) / 2.0) ** 2
                if scoop < 1.0:
                    col = flour[3] if x > 17 else flour[4]
                elif light > 0.30:
                    col = flour[6]
                elif light > 0.02:
                    col = flour[5]
                elif light > -0.28:
                    col = flour[4]
                elif light > -0.52:
                    col = flour[3]
                else:
                    col = flour[2]

                # Crisp soft contour edge against the dark granite interior
                if x == 7 or (y <= 9 and d1 > 0.78):
                    col = flour[5] if x < 16 else flour[3]
                elif x == 24:
                    col = flour[2]
                c.set(x, y, col)

    # Dark lip shadow line right behind front granite rim + tiny flour dusting on lip
    c.hline(7, 24, 15, flour[3])
    c.hline(9, 17, 15, flour[4])
    c.set(11, 16, flour[6])
    c.set(12, 16, flour[5])
    c.set(13, 17, flour[4])

    # 4. Short copper chute protruding from the low front (x=10..21, y=19..29)
    chute = {}

    # Riveted copper mounting flange bolted to low granite front (x=11..20, y=20..24)
    for y in range(20, 25):
        for x in range(11, 21):
            chute[(x, y)] = copper[3] if x < 15 else (copper[2] if x < 18 else copper[1])
    # Flange top bevel & corner rivets
    for x in range(11, 21):
        chute[(x, 20)] = copper[4] if x < 16 else copper[3]
    chute[(11, 21)] = copper[5]
    chute[(20, 21)] = copper[3]

    # Arched copper hood transition (x=12..19, y=21..22)
    for x in range(12, 20):
        chute[(x, 21)] = copper[5] if x < 15 else (copper[4] if x < 18 else copper[2])

    # Protruding angled U-shaped copper trough chute (x=12..19, y=22..28)
    for y in range(22, 29):
        if y == 28:
            for x in range(13, 19):
                chute[(x, y)] = copper[3] if x < 16 else copper[1]
            continue
        # Left copper chute wall
        chute[(12, y)] = copper[5] if y < 26 else copper[4]
        chute[(13, y)] = copper[2]
        # Right copper chute wall
        chute[(18, y)] = copper[3] if y > 23 else copper[2]
        chute[(19, y)] = copper[1]
        # Copper trough interior bed
        for x in range(14, 18):
            if y == 22:
                chute[(x, y)] = copper[0]
            elif y == 23:
                chute[(x, y)] = copper[1]
            elif y == 27:
                chute[(x, y)] = copper[4] if x < 16 else copper[2]
            else:
                chute[(x, y)] = copper[2]

    c.apply_layer(chute, outline_col=copper[0])

    # White flour trickle resting inside the protruding copper chute
    c.set(15, 24, flour[4])
    c.set(16, 24, flour[3])
    c.set(14, 25, flour[5])
    c.set(15, 25, flour[6])
    c.set(16, 25, flour[4])
    c.set(15, 26, flour[6])
    c.set(16, 26, flour[5])
    c.set(17, 26, flour[3])

    return c.img


def make_iron_sausage_stuffer():
    rng = random.Random(202)
    c = PixelCanvas(48, 32)
    ink = PAL["ink"]
    pave = PAL["pavement"]
    asphalt = PAL["asphalt"]
    wood = PAL["wood"]
    steel = PAL["steel"]
    sausage = PAL["brick"]
    pink = PAL["pink"]
    cream = PAL["cream"]

    # 1. Opaque contact shadow beneath plank base and overhanging crank
    c.rect(9, 27, 45, 28, pave[0])
    c.rect(10, 27, 44, 28, asphalt[0])
    c.hline(11, 43, 28, ink[0])
    c.hline(12, 42, 29, pave[0])
    for (x, y) in c.ellipse_points(6.0, 25.0, 2.8, 1.2):
        c.set(x, y, pave[0])

    # 2. Wooden plank base in strict 3/4 top-down view (x=8..45, y=15..27)
    plank = {}
    for y in range(16, 27):
        for x in range(9, 45):
            if y == 16:
                col = wood[6] if x < 34 else wood[5]
            elif y < 20:
                col = wood[5] if x < 36 else wood[4]
                if (x + y * 3) % 11 == 0:
                    col = wood[4]
                elif rng.random() < 0.08:
                    col = wood[6]
            elif y == 20:
                # Horizontal seam between two thick planks
                col = wood[2] if x % 9 != 0 else wood[1]
            elif y == 21:
                col = wood[6] if x < 28 else wood[5]
            elif y <= 23:
                col = wood[5] if x < 26 else wood[4]
                if (x * 2 + y) % 10 == 0:
                    col = wood[3]
            elif y == 24:
                # Front bevel arris separating top plane from front vertical face
                col = wood[6] if x < 22 else (wood[5] if x < 36 else wood[4])
            else:
                # Front vertical face showing plank thickness
                col = wood[3] if (y == 25 and x < 28) else wood[2]
                if x > 38 or (y == 26 and x > 26):
                    col = wood[1]
                if x in (13, 30) and y == 25:
                    col = wood[1]

            # Deep cast shadow directly beneath the squat iron cylinder
            if 13 <= x <= 31 and 18 <= y <= 22:
                col = wood[1] if 19 <= y <= 21 else wood[2]
            # Cast shadow on wood under the sausage loop on the right
            if 33 <= x <= 43 and 18 <= y <= 24:
                if col in (wood[5], wood[6]):
                    col = wood[3]
            plank[(x, y)] = col

    c.apply_layer(plank, outline_col=wood[0])

    # 3. Cast-iron mounting saddles bolting cylinder to the plank base
    saddles = {}
    for sx in (16, 27):
        for dx in range(-2, 3):
            saddles[(sx + dx, 21)] = steel[3] if dx < 0 else steel[2]
            saddles[(sx + dx, 22)] = steel[2] if dx < 0 else steel[1]
        for dx in range(-1, 2):
            saddles[(sx + dx, 19)] = steel[2]
            saddles[(sx + dx, 20)] = steel[3] if dx <= 0 else steel[1]
        # Bright bolt heads on saddle feet
        saddles[(sx - 2, 21)] = steel[5]
        saddles[(sx + 2, 21)] = steel[4]
    c.apply_layer(saddles, outline_col=steel[0])

    # 4. Squat sideways iron cylinder + bolted flanges + tapered spout
    iron = {}

    # Main horizontal cylinder barrel (x=14..29, y=5..17)
    for y in range(5, 18):
        for x in range(14, 30):
            if y == 5:
                col = steel[3]
            elif y == 6:
                col = steel[6] if x < 25 else steel[5]
            elif y == 7:
                col = steel[5] if x < 26 else steel[4]
            elif y <= 10:
                col = steel[4]
                if (x * 5 + y * 3) % 13 == 0:
                    col = steel[3]
            elif y <= 13:
                col = steel[3]
            elif y <= 15:
                col = steel[2]
            else:
                col = steel[1]
            iron[(x, y)] = col

    # Central reinforcing rib & top hinge/latch lug (x=21..22)
    for y in range(5, 18):
        iron[(21, y)] = steel[6] if y in (6, 7) else (steel[5] if y < 11 else (steel[3] if y < 15 else steel[2]))
        iron[(22, y)] = steel[3] if y < 9 else (steel[2] if y < 14 else steel[1])
    iron[(20, 4)] = steel[4]
    iron[(21, 3)] = steel[6]
    iron[(21, 4)] = steel[5]
    iron[(22, 3)] = steel[4]
    iron[(22, 4)] = steel[3]

    # Bolted left back flange (x=12..14, curved 3/4 end-cap)
    for y in range(4, 19):
        sh = steel[5] if y < 8 else (steel[4] if y < 12 else (steel[2] if y < 16 else steel[1]))
        iron[(13, y)] = sh
        iron[(14, y)] = steel[2] if y > 7 else steel[3]
        if 6 <= y <= 16:
            iron[(12, y)] = steel[4] if y < 11 else steel[2]
    for ry in (6, 10, 15):
        iron[(13, ry)] = steel[6] if ry < 12 else steel[4]

    # Bolted right front flange (x=29..30, y=4..18)
    for y in range(4, 19):
        iron[(29, y)] = steel[5] if y < 8 else (steel[3] if y < 13 else (steel[2] if y < 16 else steel[1]))
        if 5 <= y <= 17:
            iron[(30, y)] = steel[4] if y < 9 else (steel[3] if y < 13 else steel[1])
    for ry in (6, 11, 15):
        iron[(29, ry)] = steel[6] if ry < 10 else steel[4]

    # Tapered conical spout protruding rightwards (x=31..39)
    spout_slices = [
        (31, 7, 15),
        (32, 8, 15),
        (33, 8, 14),
        (34, 9, 14),
        (35, 9, 13),
        (36, 10, 13),
        (37, 10, 12),
        (38, 11, 12),
        (39, 11, 12),
    ]
    for sx, yt, yb in spout_slices:
        span = max(1, yb - yt)
        for y in range(yt, yb + 1):
            rel = (y - yt) / span
            if rel <= 0.25:
                col = steel[6] if sx < 35 else steel[5]
            elif rel <= 0.55:
                col = steel[4]
            elif rel <= 0.80:
                col = steel[3] if sx < 36 else steel[2]
            else:
                col = steel[1]
            iron[(sx, y)] = col

    # Threaded piston screw rod & rear bearing collar at back (x=7..11, y=10..12)
    for y in range(9, 14):
        iron[(11, y)] = steel[4] if y < 11 else steel[2]
    for x in range(7, 11):
        is_crest = (x % 2 == 0)
        iron[(x, 10)] = steel[5] if is_crest else steel[3]
        iron[(x, 11)] = steel[4] if is_crest else steel[2]
        iron[(x, 12)] = steel[2] if is_crest else steel[1]

    c.apply_layer(iron, outline_col=steel[0])

    # 5. Broad spoked hand crank flywheel at the back + wooden grip handle (x=1..9, y=2..21)
    crank = {}
    cx_w, cy_w = 6.0, 11.5
    rx_w, ry_w = 2.8, 8.6
    for y in range(2, 22):
        for x in range(3, 10):
            dx = (x - cx_w) / rx_w
            dy = (y - cy_w) / ry_w
            d = dx * dx + dy * dy
            # Hollow spoked wheel: outer rim + central hub/bar + S-spokes
            in_rim = 0.42 <= d <= 1.05
            in_hub = abs(y - 11.5) <= 1.6 and abs(x - 6.0) <= 1.8
            if in_rim or in_hub:
                light = -0.55 * dx - 0.50 * dy
                if light > 0.38:
                    col = steel[6]
                elif light > 0.12:
                    col = steel[5]
                elif light > -0.18:
                    col = steel[4]
                elif light > -0.45:
                    col = steel[3]
                else:
                    col = steel[2]
                crank[(x, y)] = col

    c.apply_layer(crank, outline_col=steel[0])

    # Turned wooden crank grip projecting left from upper-front wheel rim (x=1..5, y=5..8)
    handle = {}
    for x in range(2, 6):
        handle[(x, 6)] = wood[6] if x < 5 else wood[5]
        handle[(x, 7)] = wood[4] if x < 5 else wood[3]
    c.apply_layer(handle, outline_col=wood[0])
    c.set(1, 6, steel[5])
    c.set(1, 7, steel[2])

    # 6. One plump loop of sausage beneath the tapered spout (x=32..44, y=12..25)
    # Coils smoothly from spout tip down-right around a clear open loop center on the plank
    path_pts = [
        (39.5, 12.0, 1.3),
        (41.2, 13.5, 1.6),
        (42.4, 15.8, 1.8),
        (42.6, 18.5, 1.9),
        (41.6, 21.0, 2.0),
        (39.5, 22.6, 2.0),
        (37.0, 22.8, 2.0),
        (34.8, 21.6, 1.9),
        (33.6, 19.5, 1.8),
        (34.2, 17.3, 1.7),
        (35.6, 16.4, 1.4),
    ]

    meat = {}
    for y in range(11, 26):
        for x in range(32, 46):
            # Keep an unambiguous open hole in the center of the loop (x=36..40, y=18..20)
            best_norm = 999.0
            best_seg = None
            for px, py, rad in path_pts:
                dist = math.hypot(x - px, y - py) / rad
                if dist < best_norm:
                    best_norm = dist
                    best_seg = (px, py, rad)
            if best_norm <= 1.0 and best_seg is not None:
                px, py, rad = best_seg
                nx = (x - px) / rad
                ny = (y - py) / rad
                # Plump cylindrical casing volume lit from top-left
                dot = -0.58 * nx - 0.62 * ny + 0.42 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
                if dot > 0.62:
                    col = sausage[6]
                elif dot > 0.36:
                    col = sausage[5]
                elif dot > 0.08:
                    col = sausage[4]
                elif dot > -0.22:
                    col = sausage[3]
                elif dot > -0.48:
                    col = sausage[2]
                else:
                    col = sausage[1]
                meat[(x, y)] = col

    # Carve out inner hole cleanly so the wooden board shows right through the loop center
    for hy in (18, 19, 20):
        for hx in (36, 37, 38, 39, 40):
            if hy == 20 and hx in (36, 40):
                continue
            if hy == 18 and hx == 40:
                continue
            meat.pop((hx, hy), None)

    # Keep crisp separation directly beneath the mid-spout so spout taper reads cleanly
    for hx in (35, 36, 37, 38):
        meat.pop((hx, 14), None)
    meat.pop((38, 15), None)

    c.apply_layer(meat, outline_col=sausage[0])

    # Glossy casing/fat highlights & tied butcher's twine at pinched sausage end
    c.set(33, 19, pink[5])
    c.set(37, 22, pink[5])
    c.set(42, 16, pink[5])
    c.set(37, 16, cream[5])
    c.set(37, 17, cream[3])

    # Dark wood contact shadow right beneath front belly of sausage loop
    for sx in range(35, 43):
        if c.get(sx, 25) != sausage[0]:
            c.set(sx, 25, wood[1])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarf-kettle-helmet-rack", (32, 48), make_dwarf_kettle_helmet_rack),
        ("fa-granite-flour-scoop-bin", (32, 32), make_granite_flour_scoop_bin),
        ("fa-iron-sausage-stuffer", (48, 32), make_iron_sausage_stuffer),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()