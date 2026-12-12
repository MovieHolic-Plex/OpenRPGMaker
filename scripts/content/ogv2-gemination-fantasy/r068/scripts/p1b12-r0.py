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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def pset(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[int(x), int(y)] = col

    def pget(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[int(x), int(y)]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(int(x1), int(x2) + 1):
            self.pset(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            self.pset(x, y, col)

    def rect(self, x1, y1, x2, y2, col):
        for y in range(int(y1), int(y2) + 1):
            self.hline(x1, x2, y, col)

    def poly(self, pts, fill, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def outline_region(canvas, coords, outline_col):
    coord_set = set(coords)
    for (x, y) in coord_set:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in coord_set:
                canvas.pset(nx, ny, outline_col)


def draw_pedal_boat():
    c = SpriteCanvas(48, 32)
    blue = PAL["blue"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    red = PAL["red"]
    steel = PAL["steel"]
    straw = PAL["straw"]
    earth = PAL["earth"]
    soil = PAL["soil"]

    rng = random.Random(101)

    # 1. Sculpted sand resting bed and contact shadows beneath both hulls
    for y in range(10, 31):
        for x in range(2, 46):
            in_far_sand = (10 <= y <= 16) and (4 <= x <= 44) and (
                ((x - 24.0) / 20.5) ** 2 + ((y - 13.0) / 3.4) ** 2 <= 1.0
            )
            in_mid_sand = (13 <= y <= 22) and (5 <= x <= 42)
            in_near_sand = (23 <= y <= 30) and (2 <= x <= 45) and (
                ((x - 23.5) / 22.0) ** 2 + ((y - 26.8) / 3.8) ** 2 <= 1.0
            )
            in_wheel_sand = (25 <= y <= 30) and (7 <= x <= 23) and (
                ((x - 14.0) / 8.5) ** 2 + ((y - 27.5) / 3.0) ** 2 <= 1.0
            )
            if in_far_sand or in_mid_sand or in_near_sand or in_wheel_sand:
                if y >= 29 or x >= 44 or (y == 28 and x >= 38):
                    col = soil[1]
                elif y == 10 or (y <= 12 and x <= 14) or (y == 24 and x <= 10):
                    col = straw[4]
                elif (x + y * 3) % 7 == 0 and y < 28:
                    col = straw[5] if x < 26 else straw[3]
                elif y >= 27:
                    col = earth[2] if (x + y) % 2 == 0 else earth[3]
                else:
                    col = straw[3] if rng.random() < 0.55 else earth[4]
                c.pset(x, y, col)

    # Sand border softening / dark sand edge
    sand_pts = [
        (x, y)
        for y in range(c.h)
        for x in range(c.w)
        if c.pget(x, y)[3] == 255
    ]
    for (x, y) in sand_pts:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < c.w and 0 <= ny < c.h and c.pget(nx, ny)[3] == 0:
                if dy >= 0 or dx > 0:
                    c.pset(x, y, earth[0] if y < 28 else soil[1])
                else:
                    c.pset(x, y, earth[2])

    # Deep contact shadows on sand under hulls
    c.rect(6, 11, 41, 13, soil[0])
    c.rect(7, 14, 39, 14, soil[1])
    c.rect(16, 14, 32, 17, soil[1])
    c.rect(5, 25, 41, 27, soil[0])
    c.hline(7, 39, 28, soil[1])

    # 2. Far blue wooden hull (y=2..12, x=5..43)
    far_top_spans = {
        2: (7, 33),
        3: (6, 36),
        4: (6, 39),
        5: (6, 41),
        6: (6, 42),
    }
    far_side_spans = {
        7: (6, 42),
        8: (6, 42),
        9: (6, 41),
        10: (7, 39),
        11: (8, 37),
    }
    for y, (x1, x2) in far_top_spans.items():
        for x in range(x1, x2 + 1):
            if y == 2 or x == x1 or x == x2:
                c.pset(x, y, blue[0])
            elif y == 3:
                c.pset(x, y, blue[5] if x < 31 else blue[4])
            elif y == 5:
                c.pset(x, y, blue[3])
            elif y == 6:
                c.pset(x, y, blue[5] if x < 28 else blue[4])
            else:
                c.pset(x, y, blue[3] if x in (14, 24, 33) else blue[4])

    for y, (x1, x2) in far_side_spans.items():
        for x in range(x1, x2 + 1):
            if y == 11 or x == x1 or x == x2:
                c.pset(x, y, blue[0])
            elif y == 7:
                c.pset(x, y, blue[2] if x in (13, 22, 32) else blue[3])
            elif y == 8:
                c.pset(x, y, blue[3] if x < 34 else blue[2])
            elif y == 9:
                c.pset(x, y, blue[1])
            else:
                c.pset(x, y, blue[2] if x < 28 else blue[1])

    # Wooden stempost and transom trim on far hull
    c.vline(5, 3, 9, wood[0])
    c.vline(6, 3, 9, wood[3])
    c.pset(6, 3, wood[5])
    c.pset(42, 5, wood[0])
    c.pset(42, 6, wood[5])
    c.pset(42, 7, wood[3])
    c.pset(43, 6, wood[0])
    c.pset(43, 7, wood[0])

    # 3. Connecting wooden bridge deck & steel pedals between hulls (x=15..34, y=8..17)
    c.rect(15, 8, 33, 17, wood[0])
    for y in range(9, 17):
        for x in range(16, 33):
            if x >= 28:
                # Recessed footwell in front of saddle
                c.pset(x, y, wood[1] if y < 12 or x == 28 else wood[2])
            else:
                if y % 2 == 0:
                    c.pset(x, y, wood[4] if x < 23 else wood[3])
                else:
                    c.pset(x, y, wood[3] if x < 22 else wood[2])

    # Small pedal crank inside footwell (x=29..32, y=10..15)
    c.hline(29, 31, 12, steel[2])
    c.pset(30, 10, steel[0])
    c.pset(31, 10, steel[5])
    c.pset(30, 11, steel[4])
    c.pset(31, 14, steel[3])
    c.pset(32, 14, steel[4])
    c.pset(31, 15, steel[0])

    # 4. Sculpted cream saddle between the two hulls (x=18..28, y=6..15)
    saddle_coords = []
    for y in range(6, 16):
        for x in range(18, 29):
            in_backrest = (18 <= x <= 21) and (6 <= y <= 14) and not (x == 18 and y in (6, 14))
            in_seat = (21 <= x <= 27) and (8 <= y <= 15) and not (x == 27 and y in (8, 15))
            in_nose = (x == 28) and (10 <= y <= 13)
            if in_backrest or in_seat or in_nose:
                saddle_coords.append((x, y))

    saddle_set = set(saddle_coords)
    for (x, y) in saddle_coords:
        is_border = any((x + dx, y + dy) not in saddle_set for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            c.pset(x, y, cream[0])
        elif x <= 20:
            # Raised rear saddle bolster
            if y <= 8:
                c.pset(x, y, cream[6])
            elif y <= 11:
                c.pset(x, y, cream[5])
            else:
                c.pset(x, y, cream[3])
        else:
            # 3/4 top seat cushion + front skirt
            if y == 9:
                c.pset(x, y, cream[6] if x <= 25 else cream[5])
            elif y in (10, 12):
                c.pset(x, y, cream[5] if x <= 26 else cream[4])
            elif y == 11:
                # Contoured center saddle groove
                c.pset(x, y, cream[4] if 22 <= x <= 26 else cream[5])
            elif y == 13:
                c.pset(x, y, cream[3] if x <= 25 else cream[2])
            else:
                c.pset(x, y, cream[2] if x <= 24 else cream[1])

    # 5. Near blue wooden hull (y=15..26, x=3..44)
    near_top_spans = {
        15: (5, 35),
        16: (4, 38),
        17: (4, 41),
        18: (4, 42),
        19: (4, 43),
        20: (4, 44),
    }
    near_side_spans = {
        21: (4, 43),
        22: (4, 43),
        23: (4, 42),
        24: (5, 40),
        25: (6, 38),
        26: (8, 35),
    }
    for y, (x1, x2) in near_top_spans.items():
        for x in range(x1, x2 + 1):
            if y == 15 or x == x1 or x == x2:
                c.pset(x, y, blue[0])
            elif y == 16:
                c.pset(x, y, blue[5] if x < 33 else blue[4])
            elif y == 18:
                c.pset(x, y, blue[3])
            elif y == 20:
                c.pset(x, y, blue[5] if x < 30 else blue[4])
            else:
                c.pset(x, y, blue[3] if x in (12, 23, 33) else (blue[5] if x > 38 else blue[4]))

    for y, (x1, x2) in near_side_spans.items():
        for x in range(x1, x2 + 1):
            if y == 26 or x == x1 or x == x2:
                c.pset(x, y, blue[0])
            elif y == 21:
                c.pset(x, y, blue[2] if x in (11, 25, 35) else blue[3])
            elif y == 22:
                c.pset(x, y, blue[3] if x < 35 else blue[2])
            elif y == 23:
                c.pset(x, y, blue[1])
            elif y == 24:
                c.pset(x, y, blue[2] if x < 31 else blue[1])
            else:
                c.pset(x, y, blue[1])

    # Wooden transom & bow stem cap on near hull
    c.vline(3, 16, 23, wood[0])
    c.vline(4, 16, 23, wood[4])
    c.pset(4, 16, wood[6])
    c.vline(5, 21, 23, wood[2])
    c.pset(43, 18, wood[0])
    c.pset(43, 19, wood[5])
    c.pset(43, 20, wood[4])
    c.pset(43, 21, wood[3])
    c.pset(44, 19, wood[0])
    c.pset(44, 20, wood[0])
    c.pset(44, 21, wood[0])

    # Small bow mooring cleat on near deck
    c.pset(38, 17, steel[5])
    c.pset(39, 17, steel[6])
    c.pset(38, 18, steel[1])

    # 6. Broad red paddle blades rising along the near side (centered at hub cx=14, cy=21)
    cx, cy = 14, 21
    # Steel wheel hoop behind blades
    for y in range(15, 28):
        for x in range(8, 21):
            dist = math.hypot(x - cx, y - cy)
            if 4.3 <= dist <= 5.4:
                c.pset(x, y, steel[0] if dist > 4.9 else steel[2])

    def draw_broad_blade(interior_pts, shade_mode):
        iset = set(interior_pts)
        outline_region(c, iset, red[0])
        min_y = min(py for _, py in iset)
        min_x = min(px for px, _ in iset)
        for (px, py) in iset:
            if shade_mode == "top":
                if py == min_y:
                    col = red[5]
                elif px <= min_x + 1 and py <= min_y + 2:
                    col = red[4]
                elif px == min_x + 2:
                    col = red[3]
                else:
                    col = red[2]
            elif shade_mode == "upleft":
                if py == min_y or px == min_x:
                    col = red[5]
                elif (px - min_x) + (py - min_y) <= 3:
                    col = red[4]
                else:
                    col = red[3]
            elif shade_mode == "upright":
                if py == min_y:
                    col = red[5]
                elif py == min_y + 1:
                    col = red[4]
                elif px <= min_x + 1:
                    col = red[3]
                else:
                    col = red[2]
            elif shade_mode == "downleft":
                if py == min_y:
                    col = red[4]
                elif px <= min_x + 1 and py <= min_y + 2:
                    col = red[3]
                else:
                    col = red[2]
            elif shade_mode == "downright":
                if py == min_y:
                    col = red[3]
                elif py <= min_y + 2 and px <= min_x + 1:
                    col = red[2]
                else:
                    col = red[1]
            else:  # bottom
                if px == min_x:
                    col = red[3]
                elif py <= min_y + 1:
                    col = red[2]
                else:
                    col = red[1]
            c.pset(px, py, col)

    # 6 broad rectangular 3D red paddle boards around the near-side wheel
    # Bottom blade (tucked against sand)
    draw_broad_blade([(x, y) for y in range(25, 29) for x in range(13, 16)], "bottom")
    # Lower-right broad blade
    draw_broad_blade([(x, y) for y in range(23, 27) for x in range(18, 22)], "downright")
    # Lower-left broad blade
    draw_broad_blade([(x, y) for y in range(23, 27) for x in range(7, 11)], "downleft")
    # Upper-right rising broad blade
    draw_broad_blade([(x, y) for y in range(15, 19) for x in range(18, 22)], "upright")
    # Upper-left rising broad blade
    draw_broad_blade([(x, y) for y in range(15, 19) for x in range(7, 11)], "upleft")
    # Top vertical rising broad blade (rising high above near hull gunwale)
    draw_broad_blade([(x, y) for y in range(12, 17) for x in range(13, 16)], "top")

    # Steel spoke arms & central hub flange
    for sx, sy in ((14, 18), (11, 19), (17, 19), (11, 23), (17, 23), (14, 24)):
        c.pset(sx, sy, steel[3])
    hub_pts = [
        (x, y)
        for y in range(19, 24)
        for x in range(12, 17)
        if abs(x - 14) + abs(y - 21) <= 3
    ]
    for (x, y) in hub_pts:
        if abs(x - 14) + abs(y - 21) == 3:
            c.pset(x, y, steel[0])
        elif x <= 14 and y <= 21:
            c.pset(x, y, steel[6] if (x == 13 and y == 20) else steel[5])
        elif x == 14 and y == 21:
            c.pset(x, y, steel[4])
        else:
            c.pset(x, y, steel[2])

    return c.img


def draw_cloth_shears_statue():
    c = SpriteCanvas(32, 48)
    stone = PAL["stone"]
    pavement = PAL["pavement"]
    cha = PAL["cha"]
    yellow = PAL["yellow"]

    # 1. Ground contact shadow under plinth
    c.hline(6, 27, 46, pavement[0])
    c.hline(4, 28, 45, stone[0])
    c.hline(26, 28, 44, pavement[0])
    c.pset(3, 45, pavement[0])

    # 2. Square stone plinth in strict 3/4 top-down view (y=29..45, x=5..26)
    # Top square surface (y=29..35: 7px tall ~ 41% of plinth height)
    top_spans = {
        29: (6, 25),
        30: (6, 25),
        31: (6, 25),
        32: (5, 26),
        33: (5, 26),
        34: (5, 26),
        35: (5, 26),
    }
    for y, (x1, x2) in top_spans.items():
        for x in range(x1, x2 + 1):
            if y == 29 or x == x1 or x == x2:
                c.pset(x, y, stone[0])
            elif y == 30:
                c.pset(x, y, stone[6] if x < 21 else stone[5])
            elif y == 35:
                c.pset(x, y, stone[6] if x < 18 else stone[5])
            elif x == x1 + 1:
                c.pset(x, y, stone[6])
            else:
                if (x * 5 + y * 3) % 11 == 0:
                    c.pset(x, y, stone[4])
                else:
                    c.pset(x, y, stone[5])

    # Cast shadows across plinth top from the standing shear blades
    c.hline(10, 14, 33, stone[2])
    c.hline(11, 15, 34, stone[3])
    c.hline(21, 25, 33, stone[2])
    c.hline(22, 25, 34, stone[3])

    # Plinth front face (y=36..45)
    # Upper cornice molding (y=36..37)
    c.hline(5, 26, 36, stone[0])
    for x in range(6, 26):
        c.pset(x, 36, stone[4] if x < 18 else stone[3])
    c.hline(6, 25, 37, stone[1])
    c.pset(5, 37, stone[0])
    c.pset(26, 37, stone[0])

    # Main stone block body (y=38..42, x=6..25)
    for y in range(38, 43):
        for x in range(6, 26):
            if x in (6, 25):
                c.pset(x, y, stone[0])
            elif x == 7:
                c.pset(x, y, stone[4])
            elif x >= 21:
                c.pset(x, y, stone[2])
            else:
                c.pset(x, y, stone[3] if (x + y) % 7 != 0 else stone[2])

    # Recessed chiseled front panel (x=9..22, y=39..41)
    c.hline(9, 22, 39, stone[1])
    c.vline(9, 39, 41, stone[1])
    c.hline(10, 22, 41, stone[4])
    c.vline(22, 40, 41, stone[4])
    for x in range(10, 22):
        c.pset(x, 40, stone[1] if x in (12, 14, 16, 19) else stone[2])

    # Stepped plinth base foot (y=43..45, x=5..26)
    for x in range(5, 27):
        if x in (5, 26):
            c.pset(x, 43, stone[0])
            c.pset(x, 44, stone[0])
        else:
            c.pset(x, 43, stone[5] if x < 14 else (stone[4] if x < 21 else stone[3]))
            c.pset(x, 44, stone[3] if x < 14 else (stone[2] if x < 21 else stone[1]))
    c.hline(5, 26, 45, stone[0])

    # 3. Cast-bronze tip mounting pads on plinth top (tips down at x=9..10 and x=21..22)
    for bx in (8, 20):
        c.rect(bx, 32, bx + 3, 34, cha[0])
        c.pset(bx + 1, 32, cha[5])
        c.pset(bx + 2, 32, cha[4])
        c.pset(bx + 1, 33, cha[4])
        c.pset(bx + 2, 33, cha[2])

    # 4. Open bronze sailcloth shear blades standing tips down (y=19..33)
    left_blade_rows = {
        19: (13, 17),
        20: (12, 16),
        21: (12, 16),
        22: (11, 15),
        23: (11, 15),
        24: (10, 14),
        25: (10, 14),
        26: (10, 13),
        27: (9, 13),
        28: (9, 12),
        29: (9, 12),
        30: (9, 11),
        31: (9, 11),
        32: (9, 10),
        33: (9, 10),
    }
    for y, (x1, x2) in left_blade_rows.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 33:
                c.pset(x, y, cha[0])
            elif x == x1 + 1:
                c.pset(x, y, cha[6] if y < 27 else cha[5])
            elif x == x2 - 1 and x2 - x1 >= 3:
                c.pset(x, y, cha[3])
            else:
                c.pset(x, y, cha[4])
    c.pset(9, 32, cha[5])

    right_blade_rows = {
        19: (14, 18),
        20: (15, 19),
        21: (15, 19),
        22: (16, 20),
        23: (16, 20),
        24: (17, 21),
        25: (17, 21),
        26: (18, 21),
        27: (18, 22),
        28: (19, 22),
        29: (19, 22),
        30: (20, 22),
        31: (20, 22),
        32: (21, 22),
        33: (21, 22),
    }
    for y, (x1, x2) in right_blade_rows.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 33:
                c.pset(x, y, cha[0])
            elif x == x1 + 1:
                # Inner cutting bevel facing top-left light
                c.pset(x, y, cha[6] if y < 26 else cha[5])
            elif x == x2 - 1 and x2 - x1 >= 3:
                c.pset(x, y, cha[2])
            else:
                c.pset(x, y, cha[4] if y < 26 else cha[3])
    c.pset(21, 32, cha[4])

    # 5. Two broad bronze handle loops & crossing shanks above the pivot (y=2..19)
    loop_pixels = set()
    for y in range(2, 20):
        for x in range(2, 30):
            # Left broad D-bow handle loop (outer x=3..14, y=2..16; hole x=6..10, y=6..12)
            in_left_outer = (
                ((x - 8.6) / 5.7) ** 2 + ((y - 9.0) / 7.2) ** 2 <= 1.0
            )
            in_left_hole = (
                ((x - 8.3) / 2.6) ** 2 + ((y - 9.2) / 3.5) ** 2 <= 1.0
            )
            in_left_spur = (x in (2, 3)) and (11 <= y <= 13)
            in_left_shank = (11 <= x <= 15) and (14 <= y <= 19) and (x - (y - 14) * 0.4 <= 15.2)

            # Right broad D-bow handle loop (mirror around 15.5)
            mx = 31 - x
            in_right_outer = (
                ((mx - 8.6) / 5.7) ** 2 + ((y - 9.0) / 7.2) ** 2 <= 1.0
            )
            in_right_hole = (
                ((mx - 8.3) / 2.6) ** 2 + ((y - 9.2) / 3.5) ** 2 <= 1.0
            )
            in_right_spur = (mx in (2, 3)) and (11 <= y <= 13)
            in_right_shank = (11 <= mx <= 15) and (14 <= y <= 19) and (mx - (y - 14) * 0.4 <= 15.2)

            if ((in_left_outer or in_left_spur or in_left_shank) and not in_left_hole) or (
                (in_right_outer or in_right_spur or in_right_shank) and not in_right_hole
            ):
                loop_pixels.add((x, y))

    for (x, y) in loop_pixels:
        is_edge = any(
            (x + dx, y + dy) not in loop_pixels
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            c.pset(x, y, cha[0])
            continue

        # 3/4 top-plane highlight on upper arches and upward-facing lower inner loop bars
        above_is_edge = (x, y - 1) in loop_pixels and (x, y - 2) not in loop_pixels
        if y == 3:
            c.pset(x, y, cha[7] if (x < 11 or 19 <= x <= 23) else cha[6])
        elif y == 4:
            c.pset(x, y, cha[6] if x < 24 else cha[5])
        elif above_is_edge and 12 <= y <= 14:
            # Upward-facing top plane inside the bottom of each loop hole
            c.pset(x, y, cha[6] if x < 16 else cha[5])
        elif x < 16:
            # Left handle loop volume
            if x <= 5:
                c.pset(x, y, cha[6] if y <= 9 else cha[5])
            elif x >= 12:
                c.pset(x, y, cha[5] if y <= 9 else cha[3])
            else:
                c.pset(x, y, cha[4] if y <= 14 else cha[3])
        else:
            # Right handle loop volume
            if x <= 19:
                c.pset(x, y, cha[5] if y <= 10 else cha[4])
            elif x >= 26:
                c.pset(x, y, cha[3] if y <= 9 else cha[2])
            else:
                c.pset(x, y, cha[4] if y <= 14 else cha[2])

    # Crisp crossing crease between front shank and back shank just above pivot
    c.pset(15, 16, cha[0])
    c.pset(16, 16, cha[0])

    # 6. Bright brass pivot facing forward (x=13..18, y=17..22)
    for y in range(17, 23):
        for x in range(13, 19):
            if (x in (13, 18)) and (y in (17, 22)):
                continue
            is_rim = (
                x in (13, 18)
                or y in (17, 22)
                or (x in (14, 17) and y in (17, 22))
            )
            if is_rim:
                c.pset(x, y, yellow[0])
            elif (x, y) in ((14, 18), (15, 18), (14, 19)):
                c.pset(x, y, yellow[5])
            elif (x, y) in ((15, 20), (16, 19)):
                # Subtle screw-slot accent across the bright brass bolt
                c.pset(x, y, yellow[2])
            elif x + y <= 34:
                c.pset(x, y, yellow[4])
            elif x + y <= 36:
                c.pset(x, y, yellow[3])
            else:
                c.pset(x, y, yellow[1])

    return c.img


def draw_souvenir_pennants():
    c = SpriteCanvas(32, 32)
    kuro = PAL["kuro"]
    pavement = PAL["pavement"]
    straw = PAL["straw"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]

    # 1. Ground contact shadow under basket
    c.hline(9, 23, 30, pavement[0])
    c.hline(7, 24, 29, kuro[0])
    c.pset(24, 30, pavement[0])

    # 2. Back rope-bound rim and dark 3/4 basket mouth interior (y=15..20, x=6..25)
    c.hline(8, 23, 15, straw[0])
    for x in range(7, 25):
        if x in (7, 24):
            c.pset(x, 16, straw[0])
        else:
            twist = x % 3
            c.pset(x, 16, straw[3] if twist == 0 else (straw[2] if twist == 1 else straw[1]))

    for y in range(17, 21):
        for x in range(7, 25):
            c.pset(x, y, kuro[0] if (y <= 18 or x <= 16) else kuro[1])

    # 3. Three short wooden staffs leaning out from inside the basket
    def draw_staff_segment(x_center, y_top, y_bot, lean_fn):
        for y in range(y_top, y_bot + 1):
            xc = lean_fn(y)
            c.pset(xc - 1, y, wood[0])
            c.pset(xc, y, wood[5] if y < y_bot - 2 else wood[3])
            c.pset(xc + 1, y, wood[0])
        # Turned wooden finial knob at top
        kt = lean_fn(y_top)
        c.hline(kt - 1, kt + 1, y_top - 1, wood[0])
        c.pset(kt - 1, y_top, wood[0])
        c.pset(kt, y_top, wood[6])
        c.pset(kt + 1, y_top, wood[4])
        c.pset(kt + 2 if kt < 21 else kt + 1, y_top, wood[0])
        if kt < 21:
            c.pset(kt + 1, y_top, wood[4])
            c.pset(kt + 2, y_top, wood[0])
            c.pset(kt + 1, y_top - 1, wood[0])

    # Left staff: leans left from basket mouth (x=10 at y=19 -> x=9 at y=5)
    for y in range(5, 20):
        xc = 9 if y <= 11 else 10
        c.pset(xc - 1, y, wood[0])
        c.pset(xc, y, wood[5] if y <= 15 else wood[3])
        c.pset(xc + 1, y, wood[0])
    c.hline(8, 10, 3, wood[0])
    c.pset(7, 4, wood[0])
    c.pset(8, 4, wood[6])
    c.pset(9, 4, wood[4])
    c.pset(10, 4, wood[0])

    # Center-tall staff: upright/slight lean at x=14 (y=2..19)
    for y in range(2, 20):
        xc = 14
        c.pset(xc - 1, y, wood[0])
        c.pset(xc, y, wood[5] if y <= 15 else wood[3])
        c.pset(xc + 1, y, wood[0])
    c.hline(13, 15, 0, wood[0])
    c.pset(13, 1, wood[0])
    c.pset(14, 1, wood[6])
    c.pset(15, 1, wood[0])

    # Right staff: leans right from basket mouth (x=19 at y=17..19 -> x=21 at y=10..14)
    for y in range(10, 20):
        xc = 21 if y <= 14 else (20 if y <= 16 else 19)
        c.pset(xc - 1, y, wood[0])
        c.pset(xc, y, wood[5] if y <= 15 else wood[3])
        c.pset(xc + 1, y, wood[0])
    c.hline(20, 22, 8, wood[0])
    c.pset(20, 9, wood[0])
    c.pset(21, 9, wood[6])
    c.pset(22, 9, wood[0])

    # 4. Three separate stiff yellow triangular pennants above the rope-bound front rim
    # Pennant 1 (left, projecting left: x=1..7, y=5..11)
    p1_rows = {
        5: (6, 7),
        6: (4, 7),
        7: (2, 7),
        8: (1, 7),
        9: (2, 7),
        10: (4, 7),
        11: (6, 7),
    }
    p1_pts = {(x, y) for y, (x1, x2) in p1_rows.items() for x in range(x1, x2 + 1)}
    for (x, y) in p1_pts:
        is_border = any(
            (x + dx, y + dy) not in p1_pts and not (dx == 1 and x == 7)
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            c.pset(x, y, yellow[0])
        elif x == 7:
            c.pset(x, y, cream[5] if y <= 8 else cream[4])
        elif y <= 7:
            c.pset(x, y, yellow[5] if y == 6 or x >= 5 else yellow[4])
        elif y == 8:
            c.pset(x, y, yellow[4])
        elif y == 9:
            c.pset(x, y, yellow[3])
        else:
            c.pset(x, y, yellow[2])

    # Pennant 2 (center-top, projecting right: x=16..25, y=1..9 -> keep y=1..7 for crisp clearance)
    p2_rows = {
        1: (16, 17),
        2: (16, 19),
        3: (16, 22),
        4: (16, 25),
        5: (16, 22),
        6: (16, 19),
        7: (16, 17),
    }
    p2_pts = {(x, y) for y, (x1, x2) in p2_rows.items() for x in range(x1, x2 + 1)}
    for (x, y) in p2_pts:
        is_border = any(
            (x + dx, y + dy) not in p2_pts and not (dx == -1 and x == 16)
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            c.pset(x, y, yellow[0])
        elif x == 16:
            c.pset(x, y, cream[5] if y <= 4 else cream[4])
        elif y <= 3:
            c.pset(x, y, yellow[5] if y == 2 or x <= 18 else yellow[4])
        elif y == 4:
            c.pset(x, y, yellow[4] if x <= 21 else yellow[3])
        elif y == 5:
            c.pset(x, y, yellow[3])
        else:
            c.pset(x, y, yellow[2])

    # Pennant 3 (right, projecting right: x=23..30, y=10..16, flush against right staff)
    p3_rows = {
        10: (23, 24),
        11: (23, 26),
        12: (23, 28),
        13: (23, 30),
        14: (23, 28),
        15: (22, 26),
        16: (22, 24),
    }
    p3_pts = {(x, y) for y, (x1, x2) in p3_rows.items() for x in range(x1, x2 + 1)}
    for (x, y) in p3_pts:
        hoist_x = 23 if y <= 14 else 22
        is_border = any(
            (x + dx, y + dy) not in p3_pts and not (dx == -1 and x == hoist_x)
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            c.pset(x, y, yellow[0])
        elif x == hoist_x:
            c.pset(x, y, cream[5] if y <= 13 else cream[4])
        elif y <= 12:
            c.pset(x, y, yellow[5] if y == 11 or x <= 25 else yellow[4])
        elif y == 13:
            c.pset(x, y, yellow[4] if x <= 26 else yellow[3])
        elif y == 14:
            c.pset(x, y, yellow[3])
        else:
            c.pset(x, y, yellow[2])

    # 5. Tar-black woven wicker basket body (y=20..29)
    basket_spans = {
        20: (6, 25),
        21: (6, 25),
        22: (7, 24),
        23: (7, 24),
        24: (7, 24),
        25: (7, 24),
        26: (8, 23),
        27: (8, 23),
        28: (8, 23),
        29: (9, 22),
    }
    for y, (x1, x2) in basket_spans.items():
        for x in range(x1, x2 + 1):
            if y == 29 or x == x1 or x == x2:
                c.pset(x, y, kuro[0])
            elif y == 28:
                # Braided tar-black bottom foot ring
                c.pset(x, y, kuro[3] if (x % 2 == 0 and x < 16) else (kuro[2] if x % 2 == 0 else kuro[1]))
            else:
                # Cylindrical top-left lighting + alternating basketweave tarred reed pattern
                if x <= 11:
                    base = 3
                elif x <= 17:
                    base = 2
                else:
                    base = 1
                phase = (x + (y % 2) * 2) % 3
                if phase == 0:
                    idx = max(0, base - 1)
                elif phase == 1:
                    idx = min(4, base + 1)
                    if x <= 11 and y <= 24 and (x + y) % 2 == 0:
                        idx = 4
                else:
                    idx = base
                c.pset(x, y, kuro[idx])

    # 6. Rope-bound front rim curving across the basket mouth (drawn in front of staff bases)
    for x in range(5, 27):
        if x in (5, 26):
            y_top = 16
        elif x in (6, 25):
            y_top = 17
        elif x in (7, 8, 23, 24):
            y_top = 18
        else:
            y_top = 19

        c.pset(x, y_top, straw[0])
        c.pset(x, y_top + 3, straw[0])

        twist = (x + y_top) % 3
        if twist == 0:
            # Diagonal rope twist crease
            c.pset(x, y_top + 1, straw[2] if x < 16 else straw[1])
            c.pset(x, y_top + 2, straw[1])
        elif twist == 1:
            c.pset(x, y_top + 1, straw[5] if x < 16 else straw[4])
            c.pset(x, y_top + 2, straw[3] if x < 18 else straw[2])
        else:
            c.pset(x, y_top + 1, straw[4] if x < 18 else straw[3])
            c.pset(x, y_top + 2, straw[2] if x < 18 else straw[1])

    # Side outline caps of the rope rim
    c.vline(5, 16, 19, straw[0])
    c.vline(26, 16, 19, straw[0])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-quayside-pedal-boat", (48, 32), draw_pedal_boat()),
        ("fa-sailmakers-cloth-shears-statue", (32, 48), draw_cloth_shears_statue()),
        ("fa-reefers-yellow-souvenir-pennants", (32, 32), draw_souvenir_pennants()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()