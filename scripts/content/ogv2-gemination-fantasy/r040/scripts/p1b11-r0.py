import math
import os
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


ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for ramp in PALETTE.values()
    for c in ramp
}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((int(x), int(y)), hex_to_rgba(color))

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(int(x1), int(x2) + 1):
            self.px(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            self.px(x, y, color)

    def rect(self, x1, y1, x2, y2, color):
        self.draw.rectangle([int(x1), int(y1), int(x2), int(y2)], fill=hex_to_rgba(color))

    def line(self, x0, y0, x1, y1, color):
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def build_stargazer_sleeping_cap():
    c = PixelCanvas(32, 16)
    bl = PALETTE["blue"]
    cr = PALETTE["cream"]
    yl = PALETTE["yellow"]
    ink = PALETTE["ink"]
    pav = PALETTE["pavement"]

    # 1. Ground contact shadow (opaque dark ramp pixels)
    c.hline(3, 17, 14, ink[0])
    c.px(2, 14, pav[0])
    c.hline(5, 14, 15, pav[0])
    c.hline(18, 24, 13, ink[0])
    c.hline(17, 23, 14, pav[0])
    c.hline(25, 29, 14, ink[0])
    c.px(30, 14, pav[0])
    c.hline(26, 29, 15, pav[0])

    # 2. Elliptical cream rolled brim (3/4 top-down torus base wrapping the blue crown)
    # Back-left and back-right wrap edges
    c.px(1, 9, cr[0])
    c.px(1, 10, cr[0])
    c.px(1, 11, cr[0])
    c.px(2, 8, cr[0])
    c.px(2, 9, cr[5])
    c.px(2, 10, cr[6])
    c.px(2, 11, cr[4])
    c.px(2, 12, cr[0])

    c.px(17, 8, cr[0])
    c.px(17, 9, cr[2])
    c.px(17, 10, cr[1])
    c.px(17, 11, cr[1])
    c.px(17, 12, cr[0])
    c.px(18, 9, cr[0])
    c.px(18, 10, cr[0])
    c.px(18, 11, cr[0])

    # Left and right shoulder curves of front brim
    c.px(3, 9, cr[0])
    c.px(3, 10, cr[6])
    c.px(3, 11, cr[5])
    c.px(3, 12, cr[3])
    c.px(3, 13, cr[0])

    c.px(4, 10, cr[0])
    c.px(4, 11, cr[6])
    c.px(4, 12, cr[4])
    c.px(4, 13, cr[0])

    c.px(15, 10, cr[0])
    c.px(15, 11, cr[3])
    c.px(15, 12, cr[2])
    c.px(15, 13, cr[0])

    c.px(16, 9, cr[0])
    c.px(16, 10, cr[3])
    c.px(16, 11, cr[2])
    c.px(16, 12, cr[1])
    c.px(16, 13, cr[0])

    # Center front span of rolled cream brim (x=5..14, showing top roll plane + front depth)
    c.hline(5, 14, 10, cr[0])
    c.hline(5, 14, 14, cr[0])
    for x in range(5, 15):
        if x <= 8:
            top_c, mid_c, bot_c = cr[6], cr[5], cr[3]
        elif x <= 11:
            top_c, mid_c, bot_c = cr[5], cr[4], cr[2]
        else:
            top_c, mid_c, bot_c = cr[4], cr[3], cr[1]
        c.px(x, 11, top_c)
        c.px(x, 12, mid_c)
        c.px(x, 13, bot_c)

    # Diagonal rolled-brim puff creases for plush rolled texture
    c.px(6, 11, cr[5])
    c.px(7, 12, cr[3])
    c.px(7, 13, cr[2])
    c.px(10, 11, cr[4])
    c.px(11, 12, cr[2])
    c.px(11, 13, cr[1])
    c.px(13, 11, cr[3])
    c.px(14, 12, cr[1])

    # 3. Giant padded blue nightcap dome + folded tail
    # Padded dome outline (blue[0])
    c.hline(6, 13, 1, bl[0])
    c.hline(4, 5, 2, bl[0])
    c.hline(14, 16, 2, bl[0])
    c.px(3, 3, bl[0])
    c.hline(17, 18, 3, bl[0])
    for y in range(4, 8):
        c.px(2, y, bl[0])
    c.px(3, 8, bl[0])

    # Dome top plane (y=2..5, ~40% of cap height, lit from top-left)
    c.hline(6, 11, 2, bl[5])
    c.hline(12, 13, 2, bl[4])

    c.px(4, 3, bl[4])
    c.hline(5, 10, 3, bl[5])
    c.hline(11, 14, 3, bl[4])
    c.hline(15, 16, 3, bl[3])

    c.px(3, 4, bl[4])
    c.hline(4, 9, 4, bl[5])
    c.hline(10, 13, 4, bl[4])
    c.hline(14, 16, 4, bl[3])

    c.hline(3, 7, 5, bl[4])
    c.hline(8, 12, 5, bl[4])
    c.hline(13, 15, 5, bl[3])
    c.px(5, 5, bl[5])
    c.px(9, 5, bl[5])

    # Dome front face (y=6..9, curving into brim crease)
    c.hline(3, 6, 6, bl[4])
    c.hline(7, 11, 6, bl[3])
    c.hline(12, 15, 6, bl[2])

    c.hline(3, 5, 7, bl[3])
    c.hline(6, 10, 7, bl[3])
    c.hline(11, 14, 7, bl[2])
    c.px(15, 7, bl[1])

    c.hline(4, 8, 8, bl[2])
    c.hline(9, 13, 8, bl[2])
    c.hline(14, 15, 8, bl[1])

    c.hline(4, 9, 9, bl[2])
    c.hline(10, 14, 9, bl[1])
    c.px(15, 9, bl[1])

    # Quilted/padded rib seams & puff highlights across the dome
    c.px(7, 2, bl[4])
    c.px(6, 4, bl[4])
    c.px(6, 5, bl[3])
    c.px(5, 6, bl[3])
    c.px(5, 7, bl[2])
    c.px(5, 8, bl[1])

    c.px(11, 2, bl[3])
    c.px(11, 4, bl[3])
    c.px(10, 5, bl[3])
    c.px(10, 6, bl[2])
    c.px(10, 7, bl[2])
    c.px(10, 8, bl[1])

    c.px(14, 4, bl[2])
    c.px(14, 5, bl[2])
    c.px(13, 6, bl[1])

    # Upper drooping bend of the long cone folding down-right (x=16..22, y=4..8)
    c.hline(19, 20, 4, bl[0])
    c.px(21, 5, bl[0])
    c.px(22, 6, bl[0])
    c.px(22, 7, bl[0])

    c.hline(17, 18, 4, bl[4])
    c.hline(16, 19, 5, bl[4])
    c.px(20, 5, bl[3])
    c.hline(16, 18, 6, bl[3])
    c.hline(19, 20, 6, bl[3])
    c.px(21, 6, bl[2])
    c.px(16, 7, bl[2])
    c.hline(17, 19, 7, bl[2])
    c.hline(20, 21, 7, bl[1])

    # Deep crease where upper cone folds over lower tail on the floor
    c.px(16, 8, bl[1])
    c.hline(17, 20, 8, bl[0])
    c.px(21, 8, bl[0])

    # Lower folded tail resting along the floor (x=17..23, y=9..12)
    c.px(22, 9, bl[0])
    c.px(23, 10, bl[0])
    c.hline(17, 23, 12, bl[0])

    # Top plane of folded tail on floor
    c.px(17, 9, bl[3])
    c.hline(18, 20, 9, bl[4])
    c.px(21, 9, bl[3])
    c.px(19, 9, bl[5])

    # Front shaded wall of folded tail tapering into tip at (23, 11)
    c.px(16, 10, bl[1])
    c.px(17, 10, bl[2])
    c.hline(18, 20, 10, bl[3])
    c.hline(21, 22, 10, bl[2])

    c.px(17, 11, bl[1])
    c.hline(18, 20, 11, bl[2])
    c.hline(21, 22, 11, bl[1])
    c.px(23, 11, bl[2])

    # 4. Gold tassel knot + 5-pointed gold star tassel on the floor (x=24..30, y=8..14)
    # Gold cord knot linking blue tip (23, 11) to star
    c.px(24, 10, yl[0])
    c.px(24, 11, yl[4])
    c.px(24, 12, yl[0])

    # Crisp 5-point star outline (yellow[0])
    star_outline = [
        (27, 8),
        (25, 9), (26, 9), (28, 9), (29, 9),
        (24, 10), (30, 10),
        (25, 11), (29, 11), (30, 11),
        (24, 12), (27, 12), (30, 12),
        (24, 13), (26, 13), (28, 13), (30, 13),
        (25, 14), (29, 14),
    ]
    for sx, sy in star_outline:
        c.px(sx, sy, yl[0])

    # Star 3/4 top plane & front-edge gold shading
    c.px(27, 9, yl[5])
    c.px(25, 10, yl[5])
    c.px(26, 10, yl[5])
    c.px(27, 10, yl[4])
    c.px(28, 10, yl[4])
    c.px(29, 10, yl[3])

    c.px(26, 11, yl[4])
    c.px(27, 11, yl[4])
    c.px(28, 11, yl[3])

    c.px(25, 12, yl[4])
    c.px(26, 12, yl[3])
    c.px(28, 12, yl[2])
    c.px(29, 12, yl[3])

    # 3/4 thickness on bottom-left and bottom-right star points resting on the floor
    c.px(25, 13, yl[2])
    c.px(29, 13, yl[1])

    return c.img


def shade_copper_column(nx, is_upper=False):
    if nx < -0.62:
        return 3
    if nx < -0.20:
        return 5 if is_upper else 4
    if nx < 0.16:
        return 4 if is_upper else 3
    if nx < 0.54:
        return 2
    if nx < 0.80:
        return 1
    return 2


def draw_upright_copper_cup(c, cx, top_cy, height_wall):
    cp = PALETTE["orange"]
    ink = PALETTE["ink"]
    pav = PALETTE["pavement"]

    top_rx = 4.25
    top_ry = 2.05
    bot_rx = 5.15
    rim_rx = 5.65
    bot_cy = top_cy + height_wall

    # Ground contact shadow underneath mouth rim
    for x in range(int(math.floor(cx - rim_rx)), int(math.ceil(cx + rim_rx)) + 1):
        nx = (x - cx) / rim_rx
        if abs(nx) <= 1.0:
            rim_y = int(round(bot_cy + 1.9 * math.sqrt(max(0.0, 1.0 - nx * nx)))) + 1
            c.px(x, rim_y + 1, ink[0] if abs(nx) < 0.72 else pav[0])

    # Collect interior fill map {(x, y): shade_idx (1..5)}
    fill = {}

    # Conical copper wall
    for y in range(int(math.floor(top_cy)), int(math.ceil(bot_cy + 2.2)) + 1):
        for x in range(int(math.floor(cx - rim_rx - 1)), int(math.ceil(cx + rim_rx + 1)) + 1):
            t_raw = (y - top_cy) / max(1.0, height_wall)
            t_clamped = max(0.0, min(1.0, t_raw))
            rx = top_rx + (bot_rx - top_rx) * t_clamped
            nx = (x - cx) / rx
            if abs(nx) <= 1.0:
                front_drop = 1.75 * math.sqrt(max(0.0, 1.0 - nx * nx))
                y_min_wall = top_cy + 0.4 * front_drop
                y_max_wall = bot_cy + front_drop
                if y_min_wall <= y <= y_max_wall:
                    shade = shade_copper_column(nx, is_upper=(t_clamped < 0.45))
                    if -0.52 <= nx < -0.24 and t_clamped < 0.75:
                        shade = 5

                    # Two decorative spun-copper bead rings curving across front face
                    ring1_y = top_cy + height_wall * 0.42 + 1.45 * math.sqrt(max(0.0, 1.0 - nx * nx))
                    ring2_y = top_cy + height_wall * 0.68 + 1.55 * math.sqrt(max(0.0, 1.0 - nx * nx))
                    if abs(y - ring1_y) < 0.52 or abs(y - ring2_y) < 0.52:
                        shade = min(5, shade + 1)
                    elif 0.52 <= (y - ring1_y) < 1.35 or 0.52 <= (y - ring2_y) < 1.35:
                        shade = max(1, shade - 1)

                    fill[(x, y)] = shade

    # Flared rolled mouth rim at the bottom
    for x in range(int(math.floor(cx - rim_rx - 1)), int(math.ceil(cx + rim_rx + 1)) + 1):
        nx = (x - cx) / rim_rx
        if abs(nx) <= 1.0:
            curve_y = bot_cy + 1.85 * math.sqrt(max(0.0, 1.0 - nx * nx))
            y_lip_top = int(round(curve_y - 0.6))
            y_lip_bot = int(round(curve_y + 0.5))
            top_s = min(5, shade_copper_column(nx, True) + 1)
            bot_s = max(1, shade_copper_column(nx, False) - 1)
            fill[(x, y_lip_top)] = top_s
            fill[(x, y_lip_bot)] = bot_s

    # 3/4 elliptical closed top plane with recessed nesting step
    top_pixels = set()
    for y in range(int(math.floor(top_cy - top_ry - 1)), int(math.ceil(top_cy + top_ry + 1)) + 1):
        for x in range(int(math.floor(cx - top_rx - 1)), int(math.ceil(cx + top_rx + 1)) + 1):
            dx = (x - cx) / top_rx
            dy = (y - top_cy) / top_ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                top_pixels.add((x, y))
                # Stepped concentric nesting recess
                in_recess = ((x - cx) / (top_rx * 0.62)) ** 2 + ((y - top_cy) / (top_ry * 0.58)) ** 2 <= 1.0
                if in_recess:
                    if dx + dy < -0.15:
                        fill[(x, y)] = 2  # Recessed inner rim shadow on top-left
                    elif dx + dy < 0.45:
                        fill[(x, y)] = 4
                    else:
                        fill[(x, y)] = 3
                else:
                    if dx + dy < -0.25:
                        fill[(x, y)] = 5
                    elif dx < 0.35:
                        fill[(x, y)] = 4
                    else:
                        fill[(x, y)] = 3

    # Crisp front highlight rim separating top plane from front cylindrical wall
    for (x, y) in list(top_pixels):
        if (x, y + 1) not in top_pixels and (x, y + 1) in fill:
            nx = (x - cx) / top_rx
            fill[(x, y)] = 5 if nx < 0.25 else 4

    # 1px material-matched outline (orange[0]) around cup silhouette
    for (x, y) in list(fill.keys()):
        for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (ox, oy) not in fill:
                c.px(ox, oy, cp[0])

    for (x, y), s in fill.items():
        c.px(x, y, cp[s])


def draw_tilted_cup_and_scarlet_ball(c):
    cp = PALETTE["orange"]
    rd = PALETTE["red"]
    ink = PALETTE["ink"]
    pav = PALETTE["pavement"]

    # Tilted cup geometry: left rim lifted over scarlet ball, right rim resting on floor
    cx0, cy0 = 18.6, 12.0
    ang = math.radians(21.5)
    ca, sa = math.cos(ang), math.sin(ang)
    wall_len = 13.0

    top_rx, top_ry = 4.25, 1.95
    bot_rx = 5.15
    rim_rx, rim_ry = 5.75, 1.95

    mx = cx0 - wall_len * sa
    my = cy0 + wall_len * ca

    # 1. Floor contact shadow spanning beneath scarlet ball, lifted cavity, and right rim pivot
    c.hline(8, 20, 29, ink[0])
    c.px(7, 29, pav[0])
    c.px(21, 29, pav[0])
    c.hline(10, 19, 30, pav[0])
    c.hline(15, 20, 28, pav[0])
    c.hline(18, 20, 28, ink[0])

    # 2. Dark hollow underside mouth cavity of the tilted copper cup (behind the ball)
    for y in range(20, 29):
        for x in range(6, 23):
            dx = x - mx
            dy = y - my
            u = dx * ca + dy * sa
            v_off = -dx * sa + dy * ca
            d2 = (u / rim_rx) ** 2 + (v_off / (rim_ry * 1.05)) ** 2
            if d2 <= 1.0:
                c.px(x, y, ink[0] if d2 < 0.68 else cp[0])

    # 3. Single vivid scarlet ball (x=9..14, y=23..28) resting on ground and propping left rim up
    ball_rows = [
        (23, "..0000.."),
        (24, ".054310."),
        (25, ".043320."),
        (26, ".033210."),
        (27, ".022110."),
        (28, "..0000.."),
    ]
    for by, pattern in ball_rows:
        for idx, ch in enumerate(pattern):
            if ch != ".":
                c.px(8 + idx, by, rd[int(ch)])

    # 4. Tilted copper cup body, tilted top plane, and front rolled rim arching over the ball
    fill = {}
    top_pixels = set()

    for y in range(8, 29):
        for x in range(6, 26):
            dx = x - cx0
            dy = y - cy0
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca

            # Conical wall in tilted coordinates
            if -0.5 <= v <= wall_len + 1.8:
                t = max(0.0, min(1.0, v / wall_len))
                rx = top_rx + (bot_rx - top_rx) * t
                nx = u / rx
                if abs(nx) <= 1.0:
                    # Front wall stops along the upper/front arc of the open mouth so the ball beneath stays visible
                    front_arch = -0.95 * math.sqrt(max(0.0, 1.0 - nx * nx))
                    v_max = wall_len + front_arch
                    if 0.0 <= v <= v_max:
                        shade = shade_copper_column(nx, is_upper=(t < 0.45))
                        if -0.50 <= nx < -0.22 and t < 0.78:
                            shade = 5

                        r1_v = wall_len * 0.40 + 1.15 * math.sqrt(max(0.0, 1.0 - nx * nx))
                        r2_v = wall_len * 0.67 + 1.25 * math.sqrt(max(0.0, 1.0 - nx * nx))
                        if abs(v - r1_v) < 0.52 or abs(v - r2_v) < 0.52:
                            shade = min(5, shade + 1)
                        elif 0.52 <= (v - r1_v) < 1.30 or 0.52 <= (v - r2_v) < 1.30:
                            shade = max(1, shade - 1)

                        fill[(x, y)] = shade

            # Front rolled copper mouth lip arching over top of scarlet ball down to right ground pivot
            nx_rim = u / rim_rx
            if abs(nx_rim) <= 1.02:
                nx_c = max(-1.0, min(1.0, nx_rim))
                lip_v = wall_len - 0.85 * math.sqrt(max(0.0, 1.0 - nx_c * nx_c))
                if abs(v - lip_v) <= 0.75:
                    fill[(x, y)] = min(5, shade_copper_column(nx_c, True) + 1)

            # Tilted 3/4 elliptical top plane with concentric nesting step
            d_top = (u / top_rx) ** 2 + (v / top_ry) ** 2
            if d_top <= 1.0:
                top_pixels.add((x, y))
                du = u / top_rx
                dv = v / top_ry
                in_rec = (u / (top_rx * 0.62)) ** 2 + (v / (top_ry * 0.58)) ** 2 <= 1.0
                if in_rec:
                    if du + dv < -0.15:
                        fill[(x, y)] = 2
                    elif du + dv < 0.45:
                        fill[(x, y)] = 4
                    else:
                        fill[(x, y)] = 3
                else:
                    if du + dv < -0.20:
                        fill[(x, y)] = 5
                    elif du < 0.35:
                        fill[(x, y)] = 4
                    else:
                        fill[(x, y)] = 3

    for (x, y) in list(top_pixels):
        if (x, y + 1) not in top_pixels and (x, y + 1) in fill:
            fill[(x, y)] = 5 if x < 19 else 4

    # 1px copper outline (orange[0]) around tilted cup silhouette
    for (x, y) in list(fill.keys()):
        for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (ox, oy) not in fill:
                c.px(ox, oy, cp[0])

    for (x, y), s in fill.items():
        c.px(x, y, cp[s])


def build_magicians_nesting_cups():
    c = PixelCanvas(32, 32)
    # Back-right and back-left upright mouth-down knee-high copper cups
    draw_upright_copper_cup(c, cx=24.5, top_cy=4.3, height_wall=12.4)
    draw_upright_copper_cup(c, cx=6.5, top_cy=5.3, height_wall=12.4)
    # Foreground tilted copper cup propped over the single scarlet ball
    draw_tilted_cup_and_scarlet_ball(c)
    return c.img


def draw_short_navy_trestle(c, x_left, y_top, is_front=True):
    nv = PALETTE["navy"]
    # x_left..x_left+8 (9px wide), short sturdy A-frame trestle with 3/4 top saddle beam
    xl = x_left
    yt = y_top
    yb = yt + 14  # 15px tall short trestle

    # Stretcher crossbar between the two splayed legs
    ym = yt + 9
    c.hline(xl + 2, xl + 6, ym - 1, nv[0])
    c.hline(xl + 2, xl + 6, ym, nv[4] if is_front else nv[3])
    c.hline(xl + 2, xl + 6, ym + 1, nv[2] if is_front else nv[1])
    c.hline(xl + 2, xl + 6, ym + 2, nv[0])

    # Left and right splayed legs
    for dy in range(4, 15):
        y = yt + dy
        shift = 1 if dy >= 9 else 0
        lx0 = xl + 1 - shift
        rx0 = xl + 5 + shift

        # Left leg (3px wide + outlines)
        c.px(lx0, y, nv[0])
        c.px(lx0 + 1, y, nv[4] if is_front else nv[3])
        c.px(lx0 + 2, y, nv[2] if is_front else nv[1])
        c.px(lx0 + 3, y, nv[0])

        # Right leg (3px wide + outlines)
        c.px(rx0, y, nv[0])
        c.px(rx0 + 1, y, nv[3] if is_front else nv[2])
        c.px(rx0 + 2, y, nv[1])
        c.px(rx0 + 3, y, nv[0])

    c.hline(xl, xl + 3, yb, nv[0])
    c.hline(xl + 6, xl + 9, yb, nv[0])

    # Top horizontal 3/4 saddle beam (5px tall: outline + 2px top plane + 1px front face + outline)
    c.hline(xl + 1, xl + 8, yt, nv[0])
    # Top plane row 1
    c.px(xl, yt + 1, nv[0])
    c.hline(xl + 1, xl + 4, yt + 1, nv[5])
    c.hline(xl + 5, xl + 8, yt + 1, nv[4])
    c.px(xl + 9, yt + 1, nv[0])
    # Top plane row 2 (bevel ridge)
    c.px(xl, yt + 2, nv[0])
    c.hline(xl + 1, xl + 4, yt + 2, nv[4])
    c.hline(xl + 5, xl + 8, yt + 2, nv[3])
    c.px(xl + 9, yt + 2, nv[0])
    # Front face of saddle beam
    c.px(xl, yt + 3, nv[0])
    c.hline(xl + 1, xl + 5, yt + 3, nv[2])
    c.hline(xl + 6, xl + 8, yt + 3, nv[1])
    c.px(xl + 9, yt + 3, nv[0])
    # Bottom outline of beam
    c.hline(xl + 1, xl + 8, yt + 4, nv[0])


def in_teardrop_ring(px, py, cx, cy, ux, uy, vx, vy):
    dx = px - cx
    dy = py - cy
    r = dx * ux + dy * uy
    w = dx * vx + dy * vy

    r_start, r_end = 1.4, 10.3
    if r < r_start or r > r_end:
        return False, False, 0.0, 0.0

    t = (r - r_start) / (r_end - r_start)
    w_out = 0.85 * (1.0 - t) + 7.95 * (t ** 0.74) * ((1.0 - t) ** 0.45)
    if abs(w) > w_out:
        return False, False, t, w

    h_start, h_end = 3.75, 8.65
    in_hole = False
    if h_start < r < h_end:
        th = (r - h_start) / (h_end - h_start)
        w_in = 4.95 * (th ** 0.70) * ((1.0 - th) ** 0.48)
        if abs(w) < w_in:
            in_hole = True

    return (not in_hole), in_hole, t, w


def draw_broad_ribbon_loop(c, cx, cy, angle_deg, ramp):
    ang = math.radians(angle_deg)
    ux, uy = math.cos(ang), math.sin(ang)
    vx, vy = -uy, ux

    # 3/4 ribbon breadth extrusion vector (back-right along wheel axle)
    bx, by = 1.65, -1.10
    samples = [0.0, 0.25, 0.5, 0.75, 1.0]

    fill = {}
    for y in range(1, 31):
        for x in range(1, 31):
            hit_front = False
            hit_back = False
            best_s = 2.0
            best_t = 0.0
            best_w = 0.0
            front_is_hole = False

            on_f, hole_f, tf, wf = in_teardrop_ring(x, y, cx, cy, ux, uy, vx, vy)
            if hole_f:
                front_is_hole = True

            for s in samples:
                sx = x - s * bx
                sy = y - s * by
                on_r, _, tr, wr = in_teardrop_ring(sx, sy, cx, cy, ux, uy, vx, vy)
                if on_r:
                    if s <= 0.26:
                        hit_front = True
                    else:
                        hit_back = True
                    if s < best_s:
                        best_s = s
                        best_t = tr
                        best_w = wr

            if hit_front or hit_back:
                # Determine 3/4 top-left lighting across the broad ribbon loop
                # Normal direction in screen space relative to loop center
                loop_mid_x = cx + ux * 6.0 + best_s * bx
                loop_mid_y = cy + uy * 6.0 + best_s * by
                nx = x - loop_mid_x
                ny = y - loop_mid_y
                light_dot = (-0.72 * nx - 0.69 * ny) / 4.2

                if front_is_hole and not hit_front:
                    # Shaded inner wall of the broad ribbon seen through the front loop opening
                    shade = 2 if light_dot > -0.15 else 1
                else:
                    # Outer/top broad surface & front ribbon fold
                    if light_dot > 0.52:
                        shade = 5
                    elif light_dot > 0.12:
                        shade = 4
                    elif light_dot > -0.32:
                        shade = 3
                    else:
                        shade = 2

                    # Brighten the broad extruded top-facing arch of the ribbon
                    if best_s > 0.25 and ny < -0.5:
                        shade = min(5, shade + 1)

                fill[(x, y)] = shade

    # 1px material-matched outline (ramp[0]) on both outer boundary and inner loop hole
    for (x, y) in list(fill.keys()):
        for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (ox, oy) not in fill:
                c.px(ox, oy, ramp[0])

    for (x, y), s in fill.items():
        c.px(x, y, ramp[s])


def build_rainbow_ribbon_wheel():
    c = PixelCanvas(32, 32)
    ink = PALETTE["ink"]
    pav = PALETTE["pavement"]
    st = PALETTE["steel"]
    wd = PALETTE["wood"]
    yl = PALETTE["yellow"]

    # 1. Ground contact shadows under back-right trestle, hanging wheel loops, and front-left trestle
    c.hline(21, 30, 25, pav[0])
    c.hline(22, 24, 25, ink[0])
    c.hline(27, 30, 25, ink[0])

    c.hline(10, 22, 28, pav[0])
    c.hline(12, 19, 28, ink[0])

    c.hline(1, 10, 29, ink[0])
    c.hline(2, 9, 30, pav[0])

    # 2. Back-right short navy trestle (x=21..30, y=10..24)
    draw_short_navy_trestle(c, x_left=21, y_top=10, is_front=False)

    # 3. Rear half of steel axle resting on back-right trestle saddle
    c.line(17, 13, 25, 10, st[0])
    c.line(17, 14, 25, 11, st[5])
    c.line(17, 15, 25, 12, st[2])
    c.line(17, 16, 25, 13, st[0])
    c.px(26, 10, st[0])
    c.px(26, 11, st[6])
    c.px(26, 12, st[0])

    # 4. Four broad rainbow ribbon loops radiating as paddles from hub (15.3, 14.2)
    hub_x, hub_y = 15.3, 14.2
    # Back/upper paddles drawn first, front/lower paddles drawn next for natural 3/4 overlap
    draw_broad_ribbon_loop(c, hub_x, hub_y, -48.0, PALETTE["yellow"])   # Upper-right: Yellow
    draw_broad_ribbon_loop(c, hub_x, hub_y, -133.0, PALETTE["red"])     # Upper-left: Red
    draw_broad_ribbon_loop(c, hub_x, hub_y, 38.0, PALETTE["green"])     # Lower-right: Green
    draw_broad_ribbon_loop(c, hub_x, hub_y, 115.0, PALETTE["glass"])    # Lower-left: Sky-Blue

    # 5. Central 3/4 cylindrical wooden & brass wheel hub clamping the 4 ribbon loops
    hub_fill = {}
    for y in range(11, 18):
        for x in range(12, 20):
            # Extruded cylinder from back (16.5, 13.5) to front (14.8, 14.5)
            d_back = ((x - 16.3) / 2.2) ** 2 + ((y - 13.5) / 2.3) ** 2
            d_front = ((x - 14.8) / 2.2) ** 2 + ((y - 14.4) / 2.3) ** 2
            if d_front <= 1.0:
                if (x - 14.8) + (y - 14.4) < -0.6:
                    hub_fill[(x, y)] = (yl, 5)
                elif (x - 14.8) < 0.5:
                    hub_fill[(x, y)] = (yl, 4)
                else:
                    hub_fill[(x, y)] = (yl, 2)
            elif d_back <= 1.0:
                hub_fill[(x, y)] = (wd, 5 if y <= 13 else 3)

    for (x, y) in list(hub_fill.keys()):
        for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (ox, oy) not in hub_fill:
                c.px(ox, oy, wd[0])
    for (x, y), (rmp, s) in hub_fill.items():
        c.px(x, y, rmp[s])

    # 6. Front-left short navy trestle (x=1..10, y=15..29) + front steel axle journal
    draw_short_navy_trestle(c, x_left=1, y_top=15, is_front=True)

    # Front steel axle running from center of wheel hub onto front-left navy trestle saddle
    c.line(5, 15, 14, 13, st[0])
    c.line(5, 16, 14, 14, st[6])
    c.line(5, 17, 14, 15, st[3])
    c.line(5, 18, 14, 16, st[0])
    # Axle end cap resting on the front-left navy saddle top plane
    c.px(4, 16, st[0])
    c.px(4, 17, st[0])
    c.px(5, 16, st[6])
    c.px(5, 17, st[4])
    c.px(14, 14, st[5])
    c.px(15, 14, st[3])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-stargazer-sleeping-cap", (32, 16), build_stargazer_sleeping_cap),
        ("fa-magicians-nesting-cups", (32, 32), build_magicians_nesting_cups),
        ("fa-rainbow-ribbon-wheel", (32, 32), build_rainbow_ribbon_wheel),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        validate_image(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()