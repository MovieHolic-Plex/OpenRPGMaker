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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


class PixelCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), color)

    def sample(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.img.getpixel((x, y))
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, color)

    def rect(self, x1, y1, x2, y2, color):
        self.draw.rectangle([x1, y1, x2, y2], fill=color)

    def poly(self, pts, color):
        self.draw.polygon(pts, fill=color)

    def outline_coords(self, coords, outline_color, only_empty=False):
        for x, y in coords:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in coords and 0 <= nx < self.w and 0 <= ny < self.h:
                    if not only_empty or self.sample(nx, ny)[3] == 0:
                        self.px(nx, ny, outline_color)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x},{y})"
                )


def draw_sandstone_jerboa_statue():
    c = PixelCanvas(32, 32)
    st = RAMPS["stone"]
    cd = RAMPS["cedar"]
    pv = RAMPS["pavement"]

    # 1. Soft opaque contact shadow under the square plinth
    c.hline(4, 27, 28, pv[1])
    c.hline(3, 28, 29, pv[1])
    c.hline(4, 27, 29, pv[0])
    c.hline(5, 26, 30, pv[1])
    c.hline(7, 24, 30, pv[0])

    # 2. Square stone plinth in strict 3/4 top-down perspective
    # Top plane: y = 14..19, x = 5..26
    c.hline(6, 25, 14, st[0])
    for y in range(15, 20):
        c.px(5, y, st[0])
        c.px(26, y, st[0])
        for x in range(6, 26):
            if x + (y - 15) * 2 < 24:
                col = st[5]
            elif x + (y - 15) < 27:
                col = st[4]
            else:
                col = st[3]
            c.px(x, y, col)
    # Sunlit front-left bevel highlight and subtle stone pitting on plinth top
    c.hline(6, 16, 19, st[6])
    c.vline(6, 15, 19, st[6])
    c.px(8, 16, st[4])
    c.px(22, 16, st[2])
    c.px(24, 18, st[2])

    # Cast shadow of jerboa onto plinth top plane
    for y in range(16, 20):
        for x in range(10, 24):
            if (x - 16.5) ** 2 / 42.0 + (y - 17.5) ** 2 / 4.5 <= 1.0:
                c.px(x, y, st[2] if x > 15 else st[3])

    # Upper cornice front edge: y = 20..21
    c.px(5, 20, st[0])
    c.px(26, 20, st[0])
    c.hline(6, 15, 20, st[5])
    c.hline(16, 21, 20, st[4])
    c.hline(22, 25, 20, st[3])

    c.px(5, 21, st[0])
    c.px(26, 21, st[0])
    c.hline(6, 25, 21, st[1])

    # Recessed plinth shaft front face: y = 22..25, x = 6..25
    for y in range(22, 26):
        c.px(6, y, st[0])
        c.px(25, y, st[0])
    c.hline(7, 24, 22, st[1])
    for y in range(23, 26):
        c.px(7, y, st[4] if y == 23 else st[3])
        c.px(8, y, st[3])
        c.px(23, y, st[2])
        c.px(24, y, st[1])
        for x in range(9, 23):
            c.px(x, y, st[2])
    # Recessed front tablet frame and carved relief
    c.hline(9, 21, 23, st[1])
    c.vline(9, 23, 25, st[1])
    c.vline(22, 24, 25, st[3])
    c.hline(14, 17, 24, st[3])
    c.px(15, 24, st[4])

    # Lower base footing: y = 26..29, x = 5..26
    c.px(5, 26, st[0])
    c.px(26, 26, st[0])
    c.hline(6, 15, 26, st[5])
    c.hline(16, 21, 26, st[4])
    c.hline(22, 25, 26, st[3])

    for y in (27, 28):
        c.px(5, y, st[0])
        c.px(26, y, st[0])
        c.hline(6, 12, y, st[3])
        c.hline(13, 20, y, st[2])
        c.hline(21, 25, y, st[1])
        # Masonry block joints
        c.px(11, y, st[1])
        c.px(19, y, st[1])
    c.px(6, 27, st[4])
    c.px(12, 27, st[4])
    c.hline(5, 26, 29, st[0])

    # 3. Sandstone Jerboa Statue using cedar ramp
    jerboa_pixels = {}

    def put_j(x, y, col):
        jerboa_pixels[(x, y)] = col

    # Plump upright body: x = 12..19, y = 10..16
    for y in range(10, 17):
        for x in range(12, 20):
            if y == 10 and (x == 12 or x == 19):
                continue
            if y == 16 and (x == 12 or x == 19):
                continue
            dx = x - 14.0
            dy = y - 11.5
            dist = math.hypot(dx * 0.9, dy)
            if dist < 2.0:
                col = cd[6] if x <= 13 else cd[5]
            elif dist < 3.8:
                col = cd[4]
            elif x >= 18 or y >= 15:
                col = cd[2]
            else:
                col = cd[3]
            put_j(x, y, col)

    # Crouched haunches and ankle joints on left and right sides
    for y in range(13, 17):
        put_j(11, y, cd[5] if y <= 14 else cd[4])
        put_j(20, y, cd[3] if y <= 14 else cd[2])
    put_j(10, 14, cd[5])
    put_j(10, 15, cd[4])
    put_j(21, 14, cd[2])
    put_j(21, 15, cd[1])

    # Oversized hind feet planted forward on plinth top plane
    # Left long hind foot: x = 8..13, y = 17..18
    for x in range(9, 14):
        put_j(x, 17, cd[5] if x <= 11 else cd[4])
    for x in range(8, 13):
        put_j(x, 18, cd[6] if x in (8, 10, 12) else cd[3])
    put_j(8, 17, cd[6])

    # Right long hind foot: x = 18..23, y = 17..18
    for x in range(18, 23):
        put_j(x, 17, cd[4] if x <= 20 else cd[3])
    for x in range(19, 24):
        put_j(x, 18, cd[5] if x in (19, 21, 23) else cd[2])

    # Rounded head in 3/4 view: x = 12..18, y = 5..9
    for y in range(5, 10):
        for x in range(12, 19):
            if y == 5 and (x == 12 or x == 18):
                continue
            if y == 9 and (x == 12 or x == 18):
                continue
            if y <= 6 and x <= 16:
                col = cd[6] if (x <= 15 and y == 5) else cd[5]
            elif x <= 14:
                col = cd[5]
            elif x <= 16:
                col = cd[4]
            else:
                col = cd[3]
            put_j(x, y, col)

    # Snout highlight, chin crease and carved sandstone eyes
    put_j(14, 8, cd[6])
    put_j(15, 8, cd[5])
    put_j(14, 9, cd[5])
    put_j(15, 9, cd[4])
    put_j(14, 10, cd[2])
    put_j(15, 10, cd[2])
    put_j(16, 10, cd[1])

    # Eyes
    put_j(13, 7, cd[0])
    put_j(12, 7, cd[2])
    put_j(13, 6, cd[6])
    put_j(17, 7, cd[0])
    put_j(18, 7, cd[2])
    put_j(17, 6, cd[5])

    # Tiny tucked forepaws against chest
    put_j(13, 12, cd[6])
    put_j(14, 12, cd[5])
    put_j(13, 13, cd[1])
    put_j(14, 13, cd[2])

    put_j(16, 12, cd[5])
    put_j(17, 12, cd[4])
    put_j(16, 13, cd[2])
    put_j(17, 13, cd[1])

    # Large upright jerboa ears flaring up-left and up-right
    left_ear = {
        (8, 2): cd[6], (9, 2): cd[6], (10, 2): cd[5],
        (8, 3): cd[6], (9, 3): cd[2], (10, 3): cd[3], (11, 3): cd[5],
        (8, 4): cd[5], (9, 4): cd[2], (10, 4): cd[2], (11, 4): cd[4],
        (10, 5): cd[4], (11, 5): cd[4], (12, 5): cd[5],
    }
    for pos, col in left_ear.items():
        put_j(pos[0], pos[1], col)

    right_ear = {
        (20, 2): cd[5], (21, 2): cd[5], (22, 2): cd[4],
        (19, 3): cd[4], (20, 3): cd[2], (21, 3): cd[1], (22, 3): cd[3],
        (19, 4): cd[3], (20, 4): cd[1], (21, 4): cd[2], (22, 4): cd[3],
        (18, 5): cd[4], (19, 5): cd[3], (20, 5): cd[3],
    }
    for pos, col in right_ear.items():
        put_j(pos[0], pos[1], col)

    # Sandstone weathered grain accents on body
    put_j(15, 14, cd[3])
    put_j(17, 11, cd[3])

    # Outline and paint main jerboa body before adding sweeping foreground tail
    body_coords = set(jerboa_pixels.keys())
    c.outline_coords(body_coords, cd[0])
    for (x, y), col in jerboa_pixels.items():
        c.px(x, y, col)

    # 4. Long tufted tail sweeping from behind rump around the front edge of plinth
    tail_pixels = {}
    tail_path = [
        # Emerging on right plinth top
        (21, 16, cd[3]), (22, 16, cd[4]),
        (23, 17, cd[4]), (24, 17, cd[3]),
        (24, 18, cd[4]), (25, 18, cd[2]),
        # Draping down over front-right cornice edge
        (24, 19, cd[4]), (25, 19, cd[2]),
        (24, 20, cd[4]), (25, 20, cd[2]),
        (23, 21, cd[4]), (24, 21, cd[2]),
        # Sweeping across front face of plinth from right to left
        (21, 22, cd[4]), (22, 22, cd[4]), (23, 22, cd[3]),
        (21, 23, cd[2]), (22, 23, cd[2]),
        (17, 22, cd[5]), (18, 22, cd[4]), (19, 22, cd[4]), (20, 22, cd[4]),
        (17, 23, cd[3]), (18, 23, cd[3]), (19, 23, cd[2]), (20, 23, cd[2]),
        (12, 22, cd[5]), (13, 22, cd[5]), (14, 22, cd[5]), (15, 22, cd[5]), (16, 22, cd[5]),
        (12, 23, cd[3]), (13, 23, cd[3]), (14, 23, cd[3]), (15, 23, cd[3]), (16, 23, cd[3]),
        # Dark carved collar band before tuft
        (10, 22, cd[2]), (11, 22, cd[2]),
        (10, 23, cd[1]), (11, 23, cd[1]),
        # Plump flared sandstone tail tuft on front-left
        (7, 21, cd[6]), (8, 21, cd[6]), (9, 21, cd[5]),
        (6, 22, cd[6]), (7, 22, cd[6]), (8, 22, cd[5]), (9, 22, cd[5]),
        (6, 23, cd[5]), (7, 23, cd[4]), (8, 23, cd[4]), (9, 23, cd[3]),
        (7, 24, cd[3]), (8, 24, cd[3]),
    ]
    for x, y, col in tail_path:
        tail_pixels[(x, y)] = col

    # Cast shadow of sweeping tail onto plinth front face
    c.hline(7, 22, 25, st[1])
    c.hline(10, 20, 25, st[0])

    tail_coords = set(tail_pixels.keys())
    c.outline_coords(tail_coords, cd[0])
    for (x, y), col in tail_pixels.items():
        c.px(x, y, col)

    return c.img


def draw_oasis_reed_bath_chair():
    c = PixelCanvas(32, 32)
    tl = RAMPS["teal"]
    sw = RAMPS["straw"]
    og = RAMPS["orange"]
    pv = RAMPS["pavement"]

    # 1. Soft opaque contact shadow under stool legs and basin cradle
    c.hline(4, 27, 28, pv[1])
    c.hline(3, 28, 29, pv[1])
    c.hline(4, 9, 29, pv[0])
    c.hline(22, 27, 29, pv[0])
    c.hline(11, 20, 29, pv[0])
    c.hline(5, 26, 30, pv[1])
    c.hline(5, 8, 30, pv[0])
    c.hline(23, 26, 30, pv[0])

    # 2. Rear stool legs visible behind the copper basin
    for y in range(18, 24):
        c.px(7, y, tl[0])
        c.px(8, y, tl[1])
        c.px(9, y, tl[0])

        c.px(22, y, tl[0])
        c.px(23, y, tl[1])
        c.px(24, y, tl[0])

    # 3. Shallow hammered copper basin nestled between the stool legs
    basin_px = {}

    def put_b(x, y, col):
        basin_px[(x, y)] = col

    # Concave interior bowl: shaded left inner wall, sunlit right inner wall
    for x in range(11, 21):
        put_b(x, 20, og[2] if x < 16 else og[3])
    for y in (21, 22):
        for x in range(10, 22):
            if x <= 12:
                col = og[1]
            elif x <= 16:
                col = og[2]
            elif x <= 19:
                col = og[3] if y == 21 else og[4]
            else:
                col = og[4]
            put_b(x, y, col)
    put_b(19, 22, og[5])

    # Inner bowl floor and front rolled copper lip: y = 23..24
    put_b(9, 21, og[3])
    put_b(22, 21, og[3])
    put_b(9, 22, og[4])
    put_b(22, 22, og[2])

    for x in range(9, 23):
        if x <= 11:
            col = og[5]
        elif x <= 15:
            col = og[2]
        else:
            col = og[3]
        put_b(x, 23, col)

    # Gleaming front rolled copper rim at y = 24
    for x in range(9, 23):
        if x == 9 or x == 10:
            col = og[4]
        elif x <= 15:
            col = og[5]
        elif x <= 18:
            col = og[4]
        elif x <= 20:
            col = og[3]
        else:
            col = og[2]
        put_b(x, 24, col)

    # Shallow hammered copper exterior belly: y = 25..26
    belly_25 = [
        og[4], og[4], og[5], og[4], og[5], og[3], og[4],
        og[3], og[3], og[2], og[3], og[2], og[1], og[1],
    ]
    for idx, x in enumerate(range(9, 23)):
        put_b(x, 25, belly_25[idx])

    for x in range(10, 22):
        if x <= 12:
            col = og[3]
        elif x <= 16:
            col = og[2]
        else:
            col = og[1]
        put_b(x, 26, col)

    basin_coords = set(basin_px.keys())
    c.outline_coords(basin_coords, og[0])
    for (x, y), col in basin_px.items():
        c.px(x, y, col)

    # 4. Low turquoise bath stool: basin cradle, curved front legs and contoured seat
    stool_px = {}

    def put_s(x, y, col):
        stool_px[(x, y)] = col

    # Curved turquoise lower cradle stretchers and brackets cupping the copper basin
    for x in range(7, 13):
        put_s(x, 27, tl[3] if x <= 10 else tl[2])
    for x in range(19, 25):
        put_s(x, 27, tl[2] if x <= 21 else tl[1])
    for x in range(11, 21):
        put_s(x, 28, tl[3] if x <= 14 else (tl[2] if x <= 17 else tl[1]))

    # Left and right turquoise cupping prongs hugging the basin sides
    put_s(8, 25, tl[4])
    put_s(8, 26, tl[3])
    put_s(9, 25, tl[5])
    put_s(9, 26, tl[4])
    put_s(10, 26, tl[3])

    put_s(23, 25, tl[2])
    put_s(23, 26, tl[1])
    put_s(22, 25, tl[3])
    put_s(22, 26, tl[2])
    put_s(21, 26, tl[2])

    # Sturdy low curved front-left leg: x = 4..7, y = 18..28
    for y in range(18, 29):
        x_off = -1 if 21 <= y <= 25 else 0
        put_s(4 + x_off, y, tl[5] if y <= 23 else tl[4])
        put_s(5 + x_off, y, tl[4])
        put_s(6 + x_off, y, tl[3])
        if y <= 20 or y >= 26:
            put_s(7 + x_off, y, tl[2])

    # Sturdy low curved front-right leg: x = 24..27, y = 18..28
    for y in range(18, 29):
        x_off = 1 if 21 <= y <= 25 else 0
        if y <= 20 or y >= 26:
            put_s(24 + x_off, y, tl[2])
        put_s(25 + x_off, y, tl[3])
        put_s(26 + x_off, y, tl[2])
        put_s(27 + x_off, y, tl[1])

    # Wide 3/4 top-down turquoise seat top plane: x = 4..27, y = 12..17
    for y in range(12, 18):
        for x in range(4, 28):
            if y == 17 and 10 <= x <= 21:
                continue
            if y == 12 and (x <= 5 or x >= 26):
                continue
            if y == 12:
                col = tl[2]
            elif x <= 14:
                col = tl[4]
            elif x <= 21:
                col = tl[4] if y <= 15 else tl[3]
            else:
                col = tl[3]
            put_s(x, y, col)

    # Sunlit front-left bevel highlight on turquoise seat
    for x in range(5, 10):
        put_s(x, 17, tl[5])
    for x in range(10, 16):
        put_s(x, 16, tl[5])
    for x in range(16, 21):
        put_s(x, 16, tl[4])

    # Carved bath-stool drainage slats on seat top plane
    for sx1, sx2 in ((10, 12), (15, 16), (19, 21)):
        for sx in range(sx1, sx2 + 1):
            put_s(sx, 14, tl[1])
            put_s(sx, 15, tl[5] if sx <= 16 else tl[4])

    # Front apron thickness of seat: y = 17 in center, y = 18 on wings
    for x in range(10, 22):
        put_s(x, 17, tl[2] if x <= 16 else tl[1])
    for x in range(4, 10):
        put_s(x, 18, tl[3] if x <= 6 else tl[2])
    for x in range(22, 28):
        put_s(x, 18, tl[2] if x <= 23 else tl[1])

    stool_coords = set(stool_px.keys())
    c.outline_coords(stool_coords, tl[0])
    for (x, y), col in stool_px.items():
        c.px(x, y, col)

    # Clean contact shadow under seat apron onto back rim of copper basin
    c.hline(10, 21, 18, tl[0])

    # 5. Curved woven reed back rising behind the seat using straw ramp
    reed_px = {}

    def put_r(x, y, col):
        reed_px[(x, y)] = col

    for x in range(5, 27):
        dx = abs(x - 15.5)
        if dx <= 4.5:
            y_top = 3
        elif dx <= 7.5:
            y_top = 4
        elif dx <= 9.5:
            y_top = 5
        else:
            y_top = 7

        if dx <= 7.5:
            y_bot = 11
        elif dx <= 9.5:
            y_bot = 12
        else:
            y_bot = 14

        for y in range(y_top, y_bot + 1):
            # Thick braided top reed rim bundle
            if y <= y_top + 1:
                if (x + y) % 3 == 0:
                    col = sw[3] if x < 16 else sw[2]
                else:
                    col = sw[5] if x <= 18 else sw[4]
                put_r(x, y, col)
            # Front vertical bound reed posts
            elif x <= 6:
                col = sw[5] if x == 5 else (sw[2] if y % 3 == 0 else sw[4])
                put_r(x, y, col)
            elif x >= 25:
                col = sw[2] if y % 3 == 0 else (sw[4] if x == 25 else sw[3])
                put_r(x, y, col)
            else:
                # Concave woven reed interior: left curve shaded, right curve sunlit
                brick_warp = ((x + (y % 2) * 2) % 4 == 0)
                row_groove = (y % 2 == 1 and (x % 4 == 2))
                if x <= 10:
                    col = sw[1] if (brick_warp or row_groove) else sw[2]
                elif x <= 16:
                    col = sw[2] if (brick_warp or row_groove) else sw[3]
                elif x <= 21:
                    col = sw[3] if (brick_warp or row_groove) else sw[4]
                else:
                    col = sw[3] if brick_warp else (sw[5] if (x + y) % 2 == 0 else sw[4])
                put_r(x, y, col)

    reed_coords = set(reed_px.keys())
    c.outline_coords(reed_coords, sw[0])
    for (x, y), col in reed_px.items():
        c.px(x, y, col)

    return c.img


def draw_caravan_copper_bread_dome():
    c = PixelCanvas(32, 16)
    wd = RAMPS["wood"]
    yl = RAMPS["yellow"]
    og = RAMPS["orange"]
    pv = RAMPS["pavement"]

    # 1. Soft opaque contact shadow under round board and tipped dome
    c.hline(4, 29, 14, pv[1])
    c.hline(6, 28, 14, pv[0])
    c.hline(5, 29, 15, pv[1])
    c.hline(8, 27, 15, pv[0])

    # 2. Round wooden board in 3/4 top-down perspective: x = 2..23, y = 6..13
    board_px = {}
    cx_b, cy_b = 12.5, 9.2
    rx_b, ry_b = 10.2, 3.4
    for y in range(6, 14):
        for x in range(2, 24):
            val_top = ((x - cx_b) / rx_b) ** 2 + ((y - cy_b) / ry_b) ** 2
            val_bot = ((x - cx_b) / rx_b) ** 2 + ((y - (cy_b + 1.1)) / ry_b) ** 2
            if val_top <= 1.0:
                if x >= 14:
                    col = wd[2] if y % 2 == 0 else wd[3]
                elif y == 12 and x <= 11:
                    col = wd[6]
                elif (y == 8 or y == 10) and (x + y) % 3 != 0:
                    col = wd[4]
                else:
                    col = wd[5] if x <= 10 else wd[4]
                board_px[(x, y)] = col
            elif y >= 10 and val_bot <= 1.0:
                board_px[(x, y)] = wd[2] if x <= 11 else wd[1]

    board_coords = set(board_px.keys())
    c.outline_coords(board_coords, wd[0])
    for (x, y), col in board_px.items():
        c.px(x, y, col)

    # 3. Golden flatbread sitting on board with puffed front-left edge exposed
    bread_px = {}
    cx_f, cy_f = 11.2, 9.0
    rx_f, ry_f = 6.4, 2.5
    for y in range(7, 12):
        for x in range(5, 18):
            d = ((x - cx_f) / rx_f) ** 2 + ((y - cy_f) / ry_f) ** 2
            if d <= 1.05:
                if d >= 0.48 or x <= 6 or y >= 10:
                    if y == 11:
                        col = yl[3] if x <= 11 else yl[2]
                    elif x <= 10 and y <= 10:
                        col = yl[5] if (x <= 7 or (y == 10 and x <= 10)) else yl[4]
                    else:
                        col = yl[4] if x <= 13 else yl[3]
                else:
                    if (x, y) in ((8, 8), (11, 9), (13, 8)):
                        col = yl[1]
                    elif (x + y) % 2 == 0:
                        col = yl[3]
                    else:
                        col = yl[4]
                bread_px[(x, y)] = col

    bread_coords = set(bread_px.keys())
    c.outline_coords(bread_coords, yl[0])
    for (x, y), col in bread_px.items():
        c.px(x, y, col)

    # Cast shadow of flatbread front edge onto wooden board
    c.hline(6, 14, 12, yl[0])
    c.hline(7, 15, 13, wd[1])

    # 4. Hammered copper dome with large loop handle, tipped against the round board
    # Shadowed hollow interior visible beneath the lifted left lip over the bread
    for y in range(8, 12):
        for x in range(12, 21):
            if 0.35 * (x - 12) + 8.0 <= y <= 0.35 * (x - 12) + 9.6:
                c.px(x, y, og[0] if x <= 16 else og[1])

    dome_px = {}
    mx, my = 20.0, 10.0
    ux, uy = 0.9487, 0.3162
    nx_v, ny_v = 0.3162, -0.9487
    a_rad, b_rad = 9.5, 6.5

    for y in range(2, 15):
        for x in range(11, 31):
            dx = x - mx
            dy = y - my
            s = dx * ux + dy * uy
            t = dx * nx_v + dy * ny_v

            # Rolled copper base flange
            if -0.45 <= t <= 0.75 and abs(s) <= a_rad + 0.3:
                if s < -2.5:
                    col = og[5]
                elif s < 2.5:
                    col = og[4]
                elif s < 6.5:
                    col = og[3]
                else:
                    col = og[2]
                dome_px[(x, y)] = col
                continue

            if t > 0.75:
                eq = (s / a_rad) ** 2 + (t / b_rad) ** 2
                if eq <= 1.0:
                    if t <= 1.45:
                        dome_px[(x, y)] = og[2] if s < 0 else og[1]
                        continue

                    un = s / a_rad
                    vn = t / b_rad
                    wn = math.sqrt(max(0.0, 1.0 - un * un - vn * vn))
                    snx = un * ux + vn * nx_v
                    sny = un * uy + vn * ny_v
                    snz = wn

                    illum = snx * (-0.58) + sny * (-0.62) + snz * 0.53

                    fx = (x + (y % 2) * 2) % 3
                    fy = y % 2
                    if fx == 0 and fy == 0:
                        illum -= 0.13
                    elif fx == 1 and fy == 1:
                        illum += 0.14
                    elif fx == 2 and fy == 0:
                        illum += 0.06

                    if illum > 0.62:
                        col = og[5]
                    elif illum > 0.36:
                        col = og[4]
                    elif illum > 0.08:
                        col = og[3]
                    elif illum > -0.18:
                        col = og[2]
                    else:
                        col = og[1]
                    dome_px[(x, y)] = col

    # Large loop handle arching above the tilted crown with a clear hollow gap inside
    handle_px = {
        (21, 2): og[4], (21, 3): og[4],
        (22, 1): og[5], (23, 1): og[5], (24, 1): og[4],
        (25, 1): og[4], (26, 1): og[3], (27, 1): og[3],
        (28, 2): og[3], (28, 3): og[2], (28, 4): og[2],
        (27, 5): og[2],
    }
    for pos, col in handle_px.items():
        dome_px[pos] = col

    # Keep the interior window of the loop handle clear and transparent
    hole_window = {(23, 3), (24, 3), (25, 3), (26, 3), (25, 4), (26, 4)}
    for hp in hole_window:
        dome_px.pop(hp, None)

    dome_coords = set(dome_px.keys())
    c.outline_coords(dome_coords, og[0])
    for (x, y), col in dome_px.items():
        c.px(x, y, col)

    for hx, hy in ((23, 3), (24, 3), (25, 3), (26, 3), (25, 4), (26, 4)):
        adj_copper = any(
            (nx, ny) in dome_coords
            for nx, ny in ((hx - 1, hy), (hx + 1, hy), (hx, hy - 1), (hx, hy + 1))
        )
        if not adj_copper:
            c.px(hx, hy, (0, 0, 0, 0))

    # Crisp 4-pixel transparent gap inside the large loop handle
    for hx, hy in ((23, 3), (24, 3), (25, 3), (25, 4)):
        c.px(hx, hy, (0, 0, 0, 0))
    for ox, oy in (
        (22, 2), (23, 2), (24, 2), (25, 2), (26, 2),
        (22, 3), (26, 3), (26, 4),
        (23, 4), (24, 4), (25, 5), (26, 5),
    ):
        if (ox, oy) not in handle_px:
            c.px(ox, oy, og[0])

    return c.img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Missing output directory argument")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sandstone-jerboa-statue", (32, 32), draw_sandstone_jerboa_statue()),
        ("fa-oasis-reed-bath-chair", (32, 32), draw_oasis_reed_bath_chair()),
        ("fa-caravan-copper-bread-dome", (32, 16), draw_caravan_copper_bread_dome()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()