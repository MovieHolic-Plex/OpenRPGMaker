import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def put_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hline_px(img, x1, x2, y, rgba):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put_px(img, x, y, rgba)


class MaterialLayer:
    def __init__(self, width, height, outline_rgba):
        self.w = width
        self.h = height
        self.outline = outline_rgba
        self.grid = [[None] * width for _ in range(height)]

    def put(self, x, y, rgba):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.grid[y][x] = rgba

    def hline(self, x1, x2, y, rgba):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.put(x, y, rgba)

    def vline(self, x, y1, y2, rgba):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.put(x, y, rgba)

    def rect(self, x1, y1, x2, y2, rgba):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.hline(x1, x2, y, rgba)

    def apply_to(self, img, add_outline=True):
        px = img.load()
        if add_outline and self.outline is not None:
            for y in range(self.h):
                for x in range(self.w):
                    if self.grid[y][x] is not None:
                        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                            nx, ny = x + dx, y + dy
                            if 0 <= nx < self.w and 0 <= ny < self.h:
                                if self.grid[ny][nx] is None:
                                    px[nx, ny] = self.outline
        for y in range(self.h):
            for x in range(self.w):
                c = self.grid[y][x]
                if c is not None:
                    px[x, y] = c


def build_cradle_pack_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    birch = RAMP["cedar"]
    cream = RAMP["cream"]
    red = RAMP["red"]
    strap = RAMP["wood"]
    steel = RAMP["steel"]
    pav = RAMP["pavement"]
    asp = RAMP["asphalt"]

    # Ground opaque contact shadow connecting splayed rear and front feet
    draw.rectangle([5, 25, 9, 26], fill=pav[0])
    draw.rectangle([22, 25, 26, 26], fill=pav[0])
    hline_px(img, 5, 26, 26, pav[1])
    hline_px(img, 6, 9, 26, asp[0])
    hline_px(img, 22, 25, 26, asp[0])
    hline_px(img, 4, 27, 27, pav[0])
    hline_px(img, 3, 28, 28, pav[1])
    hline_px(img, 4, 27, 28, pav[0])
    hline_px(img, 4, 8, 28, asp[0])
    hline_px(img, 23, 27, 28, asp[0])
    hline_px(img, 3, 28, 29, pav[1])
    hline_px(img, 4, 9, 29, asp[0])
    hline_px(img, 22, 27, 29, asp[0])
    hline_px(img, 10, 21, 29, pav[0])
    hline_px(img, 4, 8, 30, pav[0])
    hline_px(img, 23, 27, 30, pav[0])

    # Layer 1: Rear birch kickstand legs, rear rung, and arched top backrest
    rear_wood = MaterialLayer(32, 32, birch[0])
    # Top arched backrest rail (3/4 top plane clearly lit)
    rear_wood.hline(11, 20, 2, cream[5])
    rear_wood.hline(17, 20, 2, birch[6])
    rear_wood.hline(9, 22, 3, birch[6])
    rear_wood.hline(16, 22, 3, birch[5])
    rear_wood.hline(9, 22, 4, birch[4])
    rear_wood.hline(18, 22, 4, birch[3])
    # Backrest vertical posts & inner slats
    for y in range(4, 10):
        rear_wood.put(9, y, birch[6])
        rear_wood.put(10, y, birch[4])
        rear_wood.put(21, y, birch[4])
        rear_wood.put(22, y, birch[2])
    for y in range(4, 8):
        rear_wood.put(13, y, birch[4])
        rear_wood.put(18, y, birch[3])
    # Rear splayed kickstand legs
    for y in range(13, 26):
        t = (y - 13) / 12.0
        xl = int(round(9 - 3.0 * t))
        xr = int(round(22 + 3.0 * t))
        rear_wood.put(xl, y, birch[3])
        rear_wood.put(xl + 1, y, birch[2])
        rear_wood.put(xr - 1, y, birch[2])
        rear_wood.put(xr, y, birch[1])
    rear_wood.hline(5, 7, 25, birch[3])
    rear_wood.hline(24, 26, 25, birch[1])
    # Rear lower stabilizer crossbar
    rear_wood.hline(8, 23, 19, birch[3])
    rear_wood.hline(8, 23, 20, birch[2])
    rear_wood.apply_to(img, add_outline=True)

    # Layer 2: Scoop of red canvas for the baby (3/4 top concave bowl + front saddle pouch)
    canvas = MaterialLayer(32, 32, red[0])
    # Backrest top canvas sleeve wrap
    canvas.hline(10, 21, 5, red[5])
    canvas.hline(16, 21, 5, red[4])
    # 3/4 top-down open hollow mouth of the red canvas scoop (y=6..11)
    # Inverted inner bowl lighting: top-left inner wall shaded deep crimson, lower-right inner curve catches top-left light
    for y in range(6, 12):
        for x in range(9, 23):
            if y == 6 and (x < 10 or x > 21):
                continue
            dist_tl = (x - 10) + (y - 6)
            if y == 6:
                c = red[2] if x < 16 else red[1]
            elif dist_tl <= 4:
                c = red[1]
            elif dist_tl <= 7:
                c = red[2]
            elif dist_tl <= 11:
                c = red[3]
            else:
                c = red[4] if (x <= 20 and y <= 10) else red[2]
            canvas.put(x, y, c)
    # Deep central seat crease inside scoop
    canvas.hline(11, 16, 8, red[0])
    canvas.hline(12, 18, 9, red[1])
    canvas.hline(16, 20, 10, red[3])

    # Plump hanging front baby pouch (y=12..20) with contoured leg scoops
    for y in range(12, 21):
        if y <= 16:
            x0, x1 = 9, 22
        elif y == 17:
            x0, x1 = 10, 21
        elif y == 18:
            x0, x1 = 11, 20
        elif y == 19:
            x0, x1 = 12, 19
        else:
            x0, x1 = 13, 18
        for x in range(x0, x1 + 1):
            # Leg holes / saddle contour notches on lower sides
            if y in (18, 19) and (x in (11, 12) or x in (19, 20)):
                canvas.put(x, y, red[1])
                continue
            if x <= 14 and y <= 16:
                c = red[4]
            elif x <= 17 and y <= 18:
                c = red[3]
            elif x <= 19 and y <= 19:
                c = red[2]
            else:
                c = red[1]
            canvas.put(x, y, c)
    # Specular highlight and fabric fold seams on front red canvas pouch
    canvas.hline(12, 14, 14, red[5])
    canvas.put(13, 15, red[5])
    canvas.put(15, 16, red[2])
    canvas.put(16, 17, red[2])
    canvas.apply_to(img, add_outline=True)

    # Layer 3: Front birch seat hoop, armrests, main posts, stretcher, and splayed front feet
    front_wood = MaterialLayer(32, 32, birch[0])
    # Left & right 3/4 birch armrests angling forward from backrest to front safety bar
    for idx, y in enumerate(range(7, 12)):
        xl = 8 - (1 if idx >= 2 else 0)
        xr = 23 + (1 if idx >= 2 else 0)
        front_wood.put(xl, y, cream[5] if idx < 3 else birch[6])
        front_wood.put(xl + 1, y, birch[5])
        front_wood.put(xr - 1, y, birch[5])
        front_wood.put(xr, y, birch[3])
    # Front horizontal birch safety rail across front of scoop (y=11..12)
    front_wood.hline(7, 16, 11, cream[5])
    front_wood.hline(17, 24, 11, birch[6])
    front_wood.hline(7, 15, 12, birch[5])
    front_wood.hline(16, 24, 12, birch[4])

    # Main front birch posts splaying outward down to sturdy splayed front feet (y=12..28)
    for y in range(12, 29):
        t = (y - 12) / 16.0
        xl = int(round(7 - 2.4 * (t ** 1.15)))
        xr = int(round(24 + 2.4 * (t ** 1.15)))
        # Left post with pale birch highlight & subtle dark birch-bark lenticel ticks
        front_wood.put(xl, y, cream[5] if y < 20 else birch[6])
        front_wood.put(xl + 1, y, birch[4])
        if y in (16, 24):
            front_wood.put(xl + 1, y, birch[2])
        # Right post shaded darker on right
        front_wood.put(xr - 1, y, birch[5] if y < 20 else birch[4])
        front_wood.put(xr, y, birch[3])
        if y in (15, 23):
            front_wood.put(xr, y, birch[2])
    # Broad splayed front foot pads at y=28
    front_wood.hline(4, 6, 28, birch[5])
    front_wood.put(4, 28, birch[6])
    front_wood.hline(25, 27, 28, birch[3])
    front_wood.put(25, 28, birch[4])

    # Lower horizontal birch stretcher bar (y=22..23)
    front_wood.hline(7, 16, 22, birch[6])
    front_wood.hline(17, 24, 22, birch[5])
    front_wood.hline(7, 15, 23, birch[4])
    front_wood.hline(16, 24, 23, birch[3])
    front_wood.apply_to(img, add_outline=True)

    # Red canvas tabs stitched over the front birch safety bar
    for tx in (13, 14, 17, 18):
        put_px(img, tx, 11, red[5] if tx < 16 else red[4])
        put_px(img, tx, 12, red[3] if tx < 16 else red[2])
        put_px(img, tx, 10, red[0])

    # Layer 4: Two broad shoulder straps looped generously down the front
    straps = MaterialLayer(32, 32, strap[0])
    for y in range(12, 26):
        # Left broad strap (3px wide interior x=9..11)
        if y <= 14:
            c_l, c_m, c_r = strap[6], strap[5], strap[4]
        elif y <= 22:
            c_l, c_m, c_r = strap[5], strap[4], strap[3]
        else:
            c_l, c_m, c_r = strap[4], strap[3], strap[2]
        straps.put(9, y, c_l)
        straps.put(10, y, c_m)
        straps.put(11, y, c_r)

        # Right broad strap (3px wide interior x=20..22)
        if y <= 14:
            r_l, r_m, r_r = strap[5], strap[4], strap[3]
        elif y <= 22:
            r_l, r_m, r_r = strap[4], strap[3], strap[2]
        else:
            r_l, r_m, r_r = strap[3], strap[2], strap[1]
        straps.put(20, y, r_l)
        straps.put(21, y, r_m)
        straps.put(22, y, r_r)

    # Bottom U-turn of each strap loop & dark inner return band tucking back to lower rail
    straps.hline(10, 12, 26, strap[2])
    straps.put(10, 26, strap[3])
    straps.vline(12, 23, 25, strap[1])

    straps.hline(19, 21, 26, strap[1])
    straps.put(20, 26, strap[2])
    straps.vline(19, 23, 25, strap[1])
    straps.apply_to(img, add_outline=True)

    # Steel adjustment buckles on both broad front straps
    for bx in (9, 20):
        hline_px(img, bx, bx + 2, 18, steel[6] if bx == 9 else steel[5])
        put_px(img, bx, 19, steel[5])
        put_px(img, bx + 1, 19, steel[2])
        put_px(img, bx + 2, 19, steel[3])

    return img


def build_skillet_sling():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    leather = RAMP["soil"]
    cream = RAMP["cream"]
    iron = RAMP["kuro"]
    chestnut = RAMP["floorwood"]
    steel = RAMP["steel"]
    pav = RAMP["pavement"]
    asp = RAMP["asphalt"]

    # Ground opaque contact shadow under wide triangular pack base
    hline_px(img, 5, 26, 27, pav[0])
    hline_px(img, 3, 28, 28, pav[1])
    hline_px(img, 4, 27, 28, asp[0])
    hline_px(img, 3, 28, 29, pav[0])
    hline_px(img, 5, 26, 29, asp[0])
    hline_px(img, 5, 26, 30, pav[1])
    hline_px(img, 7, 24, 30, pav[0])

    # Layer 1: Triangular leather pack frame with 3/4 top yoke & thick sloped side walls
    frame = MaterialLayer(32, 32, leather[0])
    # Top 3/4 flat/sloped leather apex yoke behind the skillet handle
    frame.hline(12, 19, 6, leather[5])
    frame.hline(17, 19, 6, leather[4])
    frame.hline(11, 20, 7, leather[5])
    frame.hline(16, 20, 7, leather[4])
    frame.hline(11, 20, 8, leather[4])
    frame.hline(17, 20, 8, leather[3])
    # Recessed handle saddle notch on top yoke
    frame.hline(14, 17, 7, leather[2])
    frame.hline(14, 17, 8, leather[1])

    # Sloped triangular pack frame walls widening from top yoke (y=8) to wide base (y=27)
    for y in range(8, 28):
        t = (y - 8) / 19.0
        xl = int(round(11 - 7.0 * t))
        xr = int(round(20 + 7.0 * t))
        for x in range(xl, xr + 1):
            if x <= xl + 1:
                # Top-left lit outer sloped plane of left triangular leather rail
                frame.put(x, y, leather[5] if y < 19 else leather[4])
            elif x <= xl + 3:
                frame.put(x, y, leather[3])
            elif x >= xr - 1:
                # Shaded right-side thickness plane of triangular pack
                frame.put(x, y, leather[1] if x == xr else leather[2])
            elif x >= xr - 3:
                frame.put(x, y, leather[3] if y < 18 else leather[2])
            else:
                # Dark recessed leather pack cradle backing
                frame.put(x, y, leather[1] if x > 15 else leather[2])

        # Light rawhide saddle stitching along left and right triangular frame rails
        if y in (10, 13, 16, 19, 22, 25):
            frame.put(xl + 2, y, cream[4])
            frame.put(xr - 2, y, cream[2])

    frame.apply_to(img, add_outline=True)

    # Layer 2: Black cast-iron skillet riding upright-tilted with rising handle & 3/4 top barrel
    skillet = MaterialLayer(32, 32, iron[0])

    # Long cast-iron handle rising high above the rim (y=2..10), 3D beveled shaft + flared eye tip
    for x in range(14, 18):
        skillet.put(x, 2, iron[6] if x <= 15 else iron[4])
    for y in (3, 4):
        skillet.put(13, y, iron[6])
        skillet.put(14, y, iron[5])
        skillet.put(15, y, iron[3])
        skillet.put(16, y, iron[3])
        skillet.put(17, y, iron[4])
        skillet.put(18, y, iron[2])
    for y in range(5, 10):
        skillet.put(14, y, iron[6] if y < 8 else iron[5])
        skillet.put(15, y, iron[4])
        skillet.put(16, y, iron[3])
        skillet.put(17, y, iron[1])
    # Flared handle root meeting the top barrel wall (y=9..11)
    for x in range(13, 19):
        skillet.put(x, 10, iron[5] if x <= 15 else iron[2])

    # 3/4 Top exterior cylindrical barrel wall of the upright-tilted skillet (center=(15.5, 16.6))
    for y in range(10, 24):
        for x in range(7, 25):
            nx = (x - 15.5) / 7.5
            ny = (y - 16.6) / 6.2
            if nx * nx + ny * ny <= 1.0:
                if x <= 13 and y <= 13:
                    c = iron[6] if (10 <= x <= 12 and y == 11) else iron[5]
                elif x <= 17:
                    c = iron[4]
                elif x <= 20:
                    c = iron[3]
                else:
                    c = iron[2] if y < 14 else iron[1]
                skillet.put(x, y, c)

    # Front circular pan rim & recessed round cooking face (center=(15.5, 19.8))
    for y in range(13, 27):
        for x in range(7, 25):
            nx = (x - 15.5) / 7.7
            ny = (y - 19.8) / 6.6
            d2 = nx * nx + ny * ny
            # Classic side pour spouts on left and right rim
            is_left_spout = (x == 7 and y in (19, 20))
            is_right_spout = (x == 24 and y in (19, 20))
            if d2 <= 1.0 or is_left_spout or is_right_spout:
                inx = (x - 15.5) / 6.1
                iny = (y - 20.1) / 5.1
                id2 = inx * inx + iny * iny
                if id2 > 1.0 or is_left_spout or is_right_spout:
                    # Raised cast-iron skillet rim lip
                    if (x - 15.5) + (y - 19.8) < -1.5:
                        c = iron[6]
                    elif (x - 15.5) + (y - 19.8) < 2.5:
                        c = iron[5] if x < 16 else iron[4]
                    else:
                        c = iron[3] if x < 18 else iron[2]
                    skillet.put(x, y, c)
                else:
                    # Recessed round face of the black skillet
                    # Deep cast shadow right below the upper-left inner rim wall shows pan depth
                    top_rim_inner = ((x - 15.5) / 6.1) ** 2 + ((y - 21.3) / 5.1) ** 2 > 1.0
                    if top_rim_inner and y <= 17:
                        c = iron[0] if x >= 12 else iron[1]
                    else:
                        diag = (x - 12) + (y - 17)
                        if 1 <= diag <= 4 and x <= 15 and y <= 20:
                            c = iron[3]
                        elif diag <= 8:
                            c = iron[2]
                        else:
                            c = iron[1]
                    skillet.put(x, y, c)
    # Subtle seasoned-iron specular glint on round face
    skillet.put(12, 18, iron[4])
    skillet.put(13, 17, iron[4])
    skillet.apply_to(img, add_outline=True)

    # Carve genuine see-through teardrop hanging hole in flared handle tip with dark iron rim
    put_px(img, 15, 3, (0, 0, 0, 0))
    for hx, hy in ((14, 3), (16, 3), (15, 2), (15, 4)):
        put_px(img, hx, hy, iron[0])
    put_px(img, 16, 4, iron[1])

    # Layer 3: Lower front leather cradle pocket/lip overlapping the skillet's bottom edge
    cradle_lip = MaterialLayer(32, 32, leather[0])
    cradle_lip.hline(4, 16, 26, leather[5])
    cradle_lip.hline(17, 27, 26, leather[4])
    cradle_lip.hline(4, 16, 27, leather[3])
    cradle_lip.hline(17, 27, 27, leather[2])
    cradle_lip.hline(5, 16, 28, leather[2])
    cradle_lip.hline(17, 26, 28, leather[1])
    for sx in (8, 11, 14, 17, 20, 23):
        cradle_lip.put(sx, 27, cream[4] if sx < 17 else cream[2])
    cradle_lip.apply_to(img, add_outline=True)
    # Corner rivets on leather cradle base
    put_px(img, 6, 27, steel[5])
    put_px(img, 25, 27, steel[4])

    # Layer 4: Chestnut strap crossing the skillet's round face diagonally
    cstrap = MaterialLayer(32, 32, chestnut[0])
    for x in range(6, 26):
        t = (x - 6) / 19.0
        y_base = int(round(16.2 + 4.8 * t))
        # Step 1px up-forward where the strap climbs over the raised skillet rim onto its face
        on_skillet = 8 <= x <= 23
        y_top = y_base - (1 if on_skillet else 0)
        if x <= 14:
            ct, cm, cb = chestnut[5], chestnut[4], chestnut[2]
        elif x <= 21:
            ct, cm, cb = chestnut[4], chestnut[3], chestnut[2]
        else:
            ct, cm, cb = chestnut[3], chestnut[2], chestnut[1]
        cstrap.put(x, y_top, ct)
        cstrap.put(x, y_top + 1, cm)
        cstrap.put(x, y_top + 2, cb)
        if x in (19, 21):
            cstrap.put(x, y_top + 1, chestnut[1])
    cstrap.apply_to(img, add_outline=True)

    # Steel buckle centered on the chestnut strap over the skillet face
    bx, by = 15, 17
    for dx in range(3):
        for dy in range(4):
            if dx in (0, 2) or dy in (0, 3):
                c = steel[6] if (dx + dy <= 2) else steel[4]
                put_px(img, bx + dx, by + dy, c)
    put_px(img, bx + 1, by + 1, steel[5])
    put_px(img, bx + 1, by + 2, chestnut[2])
    put_px(img, bx - 1, by + 1, steel[0])
    put_px(img, bx + 3, by + 2, steel[0])

    return img


def build_trail_corn_popper():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    iron = RAMP["kuro"]
    steel = RAMP["steel"]
    white = RAMP["white"]
    yellow = RAMP["yellow"]
    pav = RAMP["pavement"]
    asp = RAMP["asphalt"]

    # Ground opaque contact shadow under shallow pan and flat-spread side handles
    hline_px(img, 2, 7, 13, pav[0])
    hline_px(img, 24, 29, 13, pav[0])
    put_px(img, 1, 12, pav[1])
    put_px(img, 30, 12, pav[1])
    hline_px(img, 7, 24, 13, asp[0])
    hline_px(img, 7, 24, 14, pav[0])
    hline_px(img, 9, 22, 14, asp[0])
    hline_px(img, 9, 22, 15, pav[1])
    hline_px(img, 11, 20, 15, pav[0])

    # Layer 1: Left and right forged iron loop handles spread flat along the ground
    handles = MaterialLayer(32, 16, iron[0])
    # Left flat loop handle (x=2..7, y=10..11; outline reaches x=1..7, y=9..12)
    handles.hline(2, 5, 10, iron[5])
    handles.hline(6, 7, 10, iron[4])
    handles.put(2, 11, iron[4])
    handles.hline(3, 5, 11, iron[1])
    handles.hline(6, 7, 11, iron[3])
    # Right flat loop handle (x=24..29, y=10..11; outline reaches x=24..30, y=9..12)
    handles.hline(24, 26, 10, iron[4])
    handles.hline(27, 29, 10, iron[3])
    handles.hline(24, 25, 11, iron[3])
    handles.hline(26, 28, 11, iron[1])
    handles.put(29, 11, iron[2])
    handles.apply_to(img, add_outline=True)

    # Layer 2: Shallow iron pan resting flat on the ground (rear & base bowl)
    pan_back = MaterialLayer(32, 16, iron[0])
    pan_back.hline(10, 21, 8, iron[3])
    pan_back.hline(8, 23, 9, iron[2])
    pan_back.put(8, 9, iron[5])
    pan_back.put(23, 9, iron[3])
    pan_back.hline(8, 23, 10, iron[1])
    pan_back.put(8, 10, iron[6])
    pan_back.put(23, 10, iron[3])
    pan_back.hline(8, 23, 11, iron[2])
    pan_back.hline(8, 23, 12, iron[4])
    pan_back.hline(9, 22, 13, iron[2])
    pan_back.apply_to(img, add_outline=True)

    # Layer 3: Heap of white popcorn mounded inside the shallow pan
    popcorn = MaterialLayer(32, 16, white[0])
    row_spans = {
        5: (10, 15),
        6: (9, 20),
        7: (9, 22),
        8: (8, 22),
        9: (8, 23),
        10: (8, 23),
        11: (9, 22),
    }
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            if x <= 14 and y <= 8:
                c = white[5]
            elif x <= 18 and y <= 10:
                c = white[4]
            elif x <= 20:
                c = white[3]
            else:
                c = white[2]
            popcorn.put(x, y, c)

    # Sculpt individual puffy popcorn clusters (highlights, dimples, and golden kernel centers)
    bright_puffs = [
        (10, 5), (11, 5), (10, 6),
        (13, 5), (14, 6), (13, 6),
        (9, 7), (9, 8), (10, 8),
        (12, 8), (11, 9), (12, 9),
        (15, 8), (14, 9), (15, 9),
        (18, 9),
    ]
    for px_x, px_y in bright_puffs:
        popcorn.put(px_x, px_y, white[6])

    crevices = [
        (12, 6), (12, 7), (16, 7), (11, 7),
        (10, 10), (13, 10), (17, 9), (17, 10),
        (20, 9), (20, 10), (22, 10), (14, 11), (19, 11),
    ]
    for cx, cy in crevices:
        popcorn.put(cx, cy, white[2] if cx < 19 else white[1])

    # Shadow cast onto rear-right slope of popcorn by the overhanging tipped-back mesh lid
    for sx in range(16, 22):
        if popcorn.grid[6][sx] is not None:
            popcorn.put(sx, 6, white[2])
        if popcorn.grid[7][sx] is not None and sx >= 17:
            popcorn.put(sx, 7, white[2] if sx < 20 else white[1])

    # Buttery golden popped-kernel hull flecks inside the puffs
    popcorn.put(11, 6, yellow[4])
    popcorn.put(15, 7, yellow[3])
    popcorn.put(12, 10, yellow[4])
    popcorn.put(16, 9, yellow[2])
    popcorn.put(19, 8, yellow[3])
    popcorn.apply_to(img, add_outline=True)

    # Layer 4: Hinged wire-mesh lid tipped back over the rear-right of the popcorn heap
    lid = MaterialLayer(32, 16, steel[0])
    lid_spans = {
        1: (14, 21),
        2: (12, 23),
        3: (11, 24),
        4: (11, 24),
        5: (12, 23),
    }
    for y, (x0, x1) in lid_spans.items():
        for x in range(x0, x1 + 1):
            is_rim = (y == 1) or (y == 5) or (x == x0) or (x == x1) or (y == 2 and x in (x0 + 1, x1 - 1))
            if is_rim:
                if x + y <= 18:
                    c = steel[6]
                elif x <= 20 and y < 5:
                    c = steel[5]
                else:
                    c = steel[4] if y < 5 else steel[3]
                lid.put(x, y, c)
            else:
                # Criss-cross steel wire mesh grid; lower holes dimly reveal white popcorn underneath
                if (x + y) % 2 == 0:
                    lid.put(x, y, steel[5] if x < 18 else steel[4])
                else:
                    if y >= 4 and 13 <= x <= 21:
                        lid.put(x, y, white[2] if x < 18 else white[1])
                    else:
                        lid.put(x, y, steel[1])
    lid.apply_to(img, add_outline=True)

    # Small wire lid lift-tab at top of mesh lid (y=0..1)
    put_px(img, 17, 0, steel[0])
    put_px(img, 18, 0, steel[0])
    put_px(img, 17, 1, steel[6])
    put_px(img, 18, 1, steel[5])

    # Two steel hinge rings clamping the tipped-back lid to the rear-right pan rim
    for hx, hy in ((13, 6), (22, 6)):
        put_px(img, hx, hy, steel[6] if hx < 18 else steel[5])
        put_px(img, hx, hy + 1, steel[3])

    # Foreground front puff overlap on left-center so popcorn mounds plumply in front of hinge
    put_px(img, 11, 5, white[6])
    put_px(img, 10, 5, white[6])
    put_px(img, 13, 6, white[6])
    put_px(img, 14, 6, white[5])

    # Front rim lip & shallow curved front wall of the iron pan wrapping in front of popcorn base
    hline_px(img, 8, 13, 12, iron[6])
    hline_px(img, 14, 18, 12, iron[5])
    hline_px(img, 19, 21, 12, iron[4])
    hline_px(img, 22, 23, 12, iron[3])
    put_px(img, 7, 12, iron[0])
    put_px(img, 24, 12, iron[0])

    hline_px(img, 10, 12, 13, iron[4])
    hline_px(img, 13, 16, 13, iron[3])
    hline_px(img, 17, 19, 13, iron[2])
    hline_px(img, 20, 21, 13, iron[1])
    put_px(img, 8, 13, iron[0])
    put_px(img, 9, 13, iron[0])
    put_px(img, 22, 13, iron[0])
    put_px(img, 23, 13, iron[0])
    hline_px(img, 10, 21, 14, iron[0])

    return img


def validate_sprite(sprite_id, img, expected_size):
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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cradle-pack-chair", (32, 32), build_cradle_pack_chair()),
        ("fa-skillet-sling", (32, 32), build_skillet_sling()),
        ("fa-trail-corn-popper", (32, 16), build_trail_corn_popper()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()