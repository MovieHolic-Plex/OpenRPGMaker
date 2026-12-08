import math
import os
import random
import sys
from PIL import Image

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


def hex_to_rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def set_px(img, x, y, rgb):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def get_px(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def draw_turntable():
    """Draw fa-dwarven-rail-turntable (48x32) in strict 3/4 top-down perspective."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rng = random.Random(101)

    stone = PAL["stone"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    ibushi = PAL["ibushi"]
    bronze = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]

    # 1. Opaque soft contact shadow under and beside the 3/4 stone floor slab
    for x in range(4, 46):
        col = pave[0] if x in (4, 5, 44, 45) else ink[0]
        set_px(img, x, 30, col)
    for y in range(4, 30):
        col = pave[0] if y in (4, 5, 28, 29) else ink[0]
        set_px(img, 46, y, col)

    # 2. Foreshortened square stone floor slab (top plane y=1..25, front vertical face y=26..29)
    for y in range(1, 26):
        for x in range(2, 46):
            if (x, y) in ((2, 1), (45, 1)):
                continue
            grad = ((x - 2) / 43.0) * 0.55 + ((y - 1) / 24.0) * 0.45
            if grad < 0.30:
                c = stone[4]
            elif grad < 0.68:
                c = stone[3]
            else:
                c = stone[2]

            n = rng.randint(0, 15)
            if n == 0 and grad < 0.55:
                c = stone[5]
            elif n == 1:
                c = stone[2] if grad < 0.5 else stone[1]
            set_px(img, x, y, c)

    # Ashlar masonry seams on top stone plane
    for y_seam in (7, 19):
        for x in range(3, 45):
            set_px(img, x, y_seam, stone[1])
            set_px(img, x, y_seam + 1, stone[5] if x < 28 else stone[4])

    for y in range(2, 7):
        for x_seam in (13, 27, 38):
            set_px(img, x_seam, y, stone[1])
            set_px(img, x_seam + 1, y, stone[5])
    for y in range(8, 19):
        for x_seam in (8, 40):
            set_px(img, x_seam, y, stone[1])
            set_px(img, x_seam + 1, y, stone[4])
    for y in range(20, 25):
        for x_seam in (11, 24, 36):
            set_px(img, x_seam, y, stone[1])
            set_px(img, x_seam + 1, y, stone[4])

    # Carved corner stone bolsters
    for bx, by in ((4, 3), (39, 3), (4, 21), (39, 21)):
        for dy in range(3):
            for dx in range(4):
                c = stone[5] if (dx == 0 or dy == 0) else stone[3]
                set_px(img, bx + dx, by + dy, c)
        set_px(img, bx + 2, by + 1, stone[1])

    # Stone slab top plane bevels & outlines
    for x in range(3, 45):
        set_px(img, x, 1, stone[0])
        set_px(img, x, 2, stone[5] if x < 30 else stone[4])
        set_px(img, x, 25, stone[5] if x < 27 else stone[4])
    for y in range(2, 26):
        set_px(img, 2, y, stone[0])
        set_px(img, 3, y, stone[5] if y < 18 else stone[4])
        set_px(img, 44, y, stone[2])
        set_px(img, 45, y, stone[0])

    # Front vertical face of stone floor slab (3/4 thickness y=26..29)
    for y in range(26, 30):
        for x in range(2, 46):
            if (x, y) in ((2, 29), (45, 29)):
                continue
            if x in (2, 45) or y == 29:
                set_px(img, x, y, stone[0])
            elif y == 26:
                set_px(img, x, y, stone[3] if x < 28 else stone[2])
            elif y == 27:
                set_px(img, x, y, stone[2] if x < 24 else stone[1])
            else:
                set_px(img, x, y, stone[1])

    for x_seam in (11, 24, 36):
        for y in range(26, 29):
            set_px(img, x_seam, y, stone[0])
        set_px(img, x_seam + 1, 26, stone[4])
        set_px(img, x_seam + 1, 27, stone[3])

    # 3. Bronze ground ring, recessed pit, thin iron ring rim, and flat iron turntable disc
    cx, cy = 23.5, 13.2
    rx, ry = 16.0, 10.5

    for y in range(2, 25):
        for x in range(6, 42):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = math.hypot(dx, dy)
            if d > 1.03:
                continue
            light = (dx + dy) * 0.5

            if d >= 0.97:
                # Dark bronze outer border set flush in stone
                set_px(img, x, y, bronze[0])
            elif d >= 0.88:
                # Flush bronze ground ring
                if light < -0.45:
                    c = bronze[5]
                elif light < -0.10:
                    c = bronze[4]
                elif light < 0.28:
                    c = bronze[3]
                elif light < 0.62:
                    c = bronze[2]
                else:
                    c = bronze[1]
                set_px(img, x, y, c)
            elif d >= 0.82:
                # Pit channel between ground ring and turntable rim (shows 3/4 north lip)
                if y < 8 and d >= 0.85:
                    set_px(img, x, y, bronze[1])
                else:
                    set_px(img, x, y, ink[0])
            elif d >= 0.72:
                # Disc's rim as a thin iron ring
                if d >= 0.785:
                    set_px(img, x, y, steel[0])
                else:
                    if light < -0.45:
                        c = steel[6]
                    elif light < -0.10:
                        c = steel[5]
                    elif light < 0.28:
                        c = steel[4]
                    elif light < 0.60:
                        c = steel[3]
                    else:
                        c = steel[2]
                    set_px(img, x, y, c)
            else:
                # Smooth forged iron turntable disc surface (4 large bolted sector plates, no grill bars)
                if d >= 0.69:
                    set_px(img, x, y, kuro[1] if light < 0 else kuro[4])
                else:
                    if light < -0.25:
                        c = kuro[4]
                    elif light < 0.30:
                        c = kuro[3]
                    else:
                        c = kuro[2]
                    if ((x * 13 + y * 29) % 17) == 0:
                        c = ibushi[3] if light < 0.2 else kuro[3]
                    # Subtle X sector plate seam
                    if abs((x - cx) * 0.65 - (y - cy)) < 0.42 or abs((x - cx) * 0.65 + (y - cy)) < 0.42:
                        c = kuro[1]
                    set_px(img, x, y, c)

    # 4 bronze ring anchor studs
    for sx, sy in ((12, 6), (35, 6), (12, 20), (35, 20)):
        set_px(img, sx, sy, bronze[5] if sx + sy < 45 else bronze[3])

    # 8 small rim rivets on the flat turntable plate
    for i in range(8):
        ang = math.radians(i * 45 + 22.5)
        rvx = int(round(cx + math.cos(ang) * rx * 0.63))
        rvy = int(round(cy + math.sin(ang) * ry * 0.63))
        set_px(img, rvx, rvy, kuro[5] if i in (3, 4, 5) else kuro[4])

    # Central turntable pivot hub
    for y in range(11, 16):
        for x in range(21, 27):
            dh = math.hypot((x - cx) / 2.3, (y - cy) / 1.7)
            if dh <= 1.05:
                if dh >= 0.72:
                    set_px(img, x, y, steel[0])
                else:
                    set_px(img, x, y, steel[4])
    set_px(img, 23, 13, steel[6])

    # Toothed gear sector exposed at the near edge (crescent inspection pocket)
    for y in range(21, 24):
        for x in range(17, 31):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if 0.80 <= d <= 0.94:
                set_px(img, x, y, ink[0])
            elif 0.94 < d <= 1.01:
                set_px(img, x, y, bronze[0] if d > 0.97 else bronze[1])

    for tx in (18, 20, 22, 24, 26, 28):
        # Protruding bronze/iron gear teeth meshing in the near-edge recess
        for ty in (21, 22):
            d = math.hypot((tx - cx) / rx, (ty - cy) / ry)
            if 0.80 <= d <= 0.93:
                set_px(img, tx, ty, bronze[4] if ty == 21 else bronze[2])

    # 4. Fixed approach track stubs on left and right stone edges + one straight pair of rails across disc
    rail_rows = (9, 16)
    for ry_top in rail_rows:
        # Left stone floor approach stub
        for x in range(3, 7):
            set_px(img, x, ry_top, steel[5])
            set_px(img, x, ry_top + 1, steel[2])
            set_px(img, x, ry_top + 2, stone[1])
        set_px(img, 7, ry_top, steel[0])
        set_px(img, 7, ry_top + 1, steel[0])

        # Right stone floor approach stub
        set_px(img, 40, ry_top, steel[0])
        set_px(img, 40, ry_top + 1, steel[0])
        for x in range(41, 45):
            set_px(img, x, ry_top, steel[5])
            set_px(img, x, ry_top + 1, steel[2])
            set_px(img, x, ry_top + 2, stone[1])

        # Straight parallel rails crossing the turntable disc's center
        xs = [
            x
            for x in range(8, 40)
            if math.hypot((x - cx) / rx, (ry_top + 0.5 - cy) / ry) <= 0.79
        ]
        x0, x1 = min(xs), max(xs)
        set_px(img, x0, ry_top, steel[0])
        set_px(img, x0, ry_top + 1, steel[0])
        set_px(img, x1, ry_top, steel[0])
        set_px(img, x1, ry_top + 1, steel[0])

        for x in range(x0 + 1, x1):
            set_px(img, x, ry_top, steel[6] if x < 25 else steel[5])
            web_col = steel[3] if x < 27 else steel[2]
            if x in (14, 19, 24, 29, 33):
                web_col = steel[4]
            set_px(img, x, ry_top + 1, web_col)
            if math.hypot((x - cx) / rx, (ry_top + 2 - cy) / ry) <= 0.75:
                set_px(img, x, ry_top + 2, kuro[0])

    # 5. Small spoked flanged mine-cart wheel resting upright on the upper rail (chocked in place)
    wx, wy = 29.0, 6.0
    rx_w, ry_w = 4.2, 3.8

    # Cast shadow onto rail and disc
    for sx in range(27, 33):
        set_px(img, sx, 11, ink[0])
    for sx in range(28, 32):
        set_px(img, sx, 10, steel[1])

    # Small wooden wheel chocks wedged on the upper rail
    set_px(img, 25, 9, wood[0])
    set_px(img, 26, 8, wood[0])
    set_px(img, 26, 9, cedar[4])
    set_px(img, 26, 10, wood[2])

    set_px(img, 32, 8, wood[0])
    set_px(img, 32, 9, cedar[3])
    set_px(img, 32, 10, wood[1])
    set_px(img, 33, 9, wood[0])

    # 3/4 back steel tread thickness behind upper wheel rim
    for y in range(1, 9):
        for x in range(24, 35):
            dt = math.hypot((x - wx) / rx_w, (y - (wy - 1.0)) / ry_w)
            if dt <= 1.02:
                if dt >= 0.80:
                    set_px(img, x, y, steel[0])
                else:
                    set_px(img, x, y, steel[4] if x <= 29 else steel[2])

    # Front circular flanged wheel face
    for y in range(2, 11):
        for x in range(24, 35):
            dw = math.hypot((x - wx) / rx_w, (y - wy) / ry_w)
            if dw <= 1.02:
                wlight = ((x - wx) / rx_w + (y - wy) / ry_w) * 0.5
                if dw >= 0.80:
                    set_px(img, x, y, steel[0])
                elif dw >= 0.54:
                    c = steel[6] if wlight < -0.25 else (steel[5] if wlight < 0.25 else steel[4])
                    set_px(img, x, y, c)
                else:
                    set_px(img, x, y, ink[0])

    # 4 crisp iron spokes + central brass grease hub (leaving 4 dark spoke holes)
    for sx, sy in ((27, 6), (28, 6), (30, 6), (31, 6), (29, 4), (29, 5), (29, 8)):
        set_px(img, sx, sy, steel[4] if sx + sy <= 35 else steel[3])
    set_px(img, 29, 6, bronze[5])
    set_px(img, 29, 7, bronze[2])

    return img


def draw_ventilation_fan():
    """Draw fa-dwarven-ventilation-fan (32x32) in strict 3/4 top-down perspective."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    steel = PAL["steel"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    pave = PAL["pavement"]
    brass = PAL["yellow"]
    cha = PAL["cha"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]

    # 1. Opaque soft contact shadow beneath splayed base and crank overhang
    for x in range(3, 26):
        set_px(img, x, 30, pave[0] if x in (3, 4, 24, 25) else ink[0])
    for x in range(9, 18):
        set_px(img, x, 29, ink[0])
    set_px(img, 26, 30, pave[0])
    set_px(img, 27, 30, pave[0])

    # 2. Heavy splayed iron pedestal feet / cradle base (y=25..29)
    for y in range(25, 30):
        splay = y - 25  # 0..4
        lx0 = max(2, 5 - splay)
        lx1 = 9
        for x in range(lx0, lx1 + 1):
            if x == lx0 or y == 29 or (x == lx1 and y >= 28):
                set_px(img, x, y, steel[0])
            elif x == lx0 + 1:
                set_px(img, x, y, steel[5] if y < 28 else steel[4])
            else:
                set_px(img, x, y, steel[3] if y < 28 else steel[2])

        rx0 = 17
        rx1 = min(24, 21 + splay)
        for x in range(rx0, rx1 + 1):
            if x == rx1 or y == 29 or (x == rx0 and y >= 28):
                set_px(img, x, y, steel[0])
            elif x == rx0 + 1 and y < 28:
                set_px(img, x, y, steel[3])
            else:
                set_px(img, x, y, steel[2] if x < rx1 - 1 else steel[1])

    # Connecting iron apron arch between feet
    for x in range(9, 18):
        set_px(img, x, 27, steel[1])
        set_px(img, x, 28, steel[0])

    # Anchor bolts on feet
    set_px(img, 4, 27, steel[5])
    set_px(img, 4, 28, steel[1])
    set_px(img, 22, 27, steel[4])
    set_px(img, 22, 28, steel[0])

    # 3. 3/4 top cylindrical barrel of the round iron fan housing
    cx = 13.0
    rx, ry = 11.0, 10.0
    cy_back, cy_front = 12.2, 18.0

    barrel_pixels = set()
    for y in range(2, 29):
        for x in range(2, 25):
            nx = (x - cx) / rx
            if abs(nx) > 1.0:
                continue
            span = ry * math.sqrt(max(0.0, 1.0 - nx * nx))
            y_min = cy_back - span
            y_max = cy_front + span
            if y_min - 0.35 <= y <= y_max + 0.35:
                barrel_pixels.add((x, y))

    for x, y in barrel_pixels:
        nx = (x - cx) / rx
        if nx < -0.68:
            c = steel[3]
        elif nx < -0.50:
            c = steel[5]
        elif nx < -0.28:
            c = steel[6]
        elif nx < 0.12:
            c = steel[4]
        elif nx < 0.48:
            c = steel[3]
        elif nx < 0.78:
            c = steel[2]
        else:
            c = steel[1]

        # Mid-barrel reinforcing iron strap band
        db = math.hypot(nx, (y - 15.0) / ry)
        if 0.90 <= db <= 1.02 and y < 15:
            c = kuro[3] if nx < 0.2 else kuro[2]
        set_px(img, x, y, c)

    # Outer outline of the barrel silhouette
    for x, y in barrel_pixels:
        if any((nx_p, ny_p) not in barrel_pixels for nx_p, ny_p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))):
            if y <= 27:
                set_px(img, x, y, steel[0])

    # Barrel strap rivets
    for rx_riv in (6, 10, 16, 20):
        ry_riv = int(round(15.0 - ry * math.sqrt(max(0.0, 1.0 - ((rx_riv - cx) / rx) ** 2)))) + 1
        set_px(img, rx_riv, ry_riv, steel[5] if rx_riv < 14 else steel[4])

    # Single centered top exhaust duct flange on the 3/4 top barrel
    for y in range(2, 6):
        for x in range(9, 18):
            if x in (9, 17):
                set_px(img, x, y, steel[0])
            elif y == 5:
                set_px(img, x, y, steel[1])
            else:
                set_px(img, x, y, steel[4] if x < 13 else (steel[3] if x < 15 else steel[2]))

    for y in range(1, 5):
        for x in range(9, 18):
            dc = math.hypot((x - 13.0) / 4.3, (y - 2.6) / 1.6)
            if dc <= 1.08:
                if dc >= 0.78:
                    set_px(img, x, y, steel[0])
                elif dc >= 0.48:
                    set_px(img, x, y, steel[5] if x <= 13 else steel[4])
                else:
                    set_px(img, x, y, ink[0])

    # 4. Upright round front housing bezel & deep intake chamber
    for y in range(7, 29):
        for x in range(2, 25):
            dx = (x - cx) / rx
            dy = (y - cy_front) / ry
            df = math.hypot(dx, dy)
            if df > 1.02:
                continue
            flight = (dx + dy) * 0.5
            if df >= 0.92:
                set_px(img, x, y, steel[0])
            elif df >= 0.77:
                if flight < -0.45:
                    c = steel[6]
                elif flight < -0.10:
                    c = steel[5]
                elif flight < 0.25:
                    c = steel[4]
                elif flight < 0.60:
                    c = steel[3]
                else:
                    c = steel[2]
                set_px(img, x, y, c)
            elif df >= 0.72:
                set_px(img, x, y, kuro[0])
            else:
                # Deep dark fan chamber interior with 3/4 upper inner throat wall
                d_throat = math.hypot(dx, (y - (cy_front - 1.2)) / ry)
                if y <= 12 and d_throat >= 0.62:
                    set_px(img, x, y, kuro[1])
                else:
                    set_px(img, x, y, ink[0])

    # 7 asymmetric rivets around the front iron bezel
    for deg in (25, 77, 129, 181, 233, 285, 337):
        ang = math.radians(deg)
        rvx = int(round(cx + math.cos(ang) * rx * 0.84))
        rvy = int(round(cy_front + math.sin(ang) * ry * 0.84))
        set_px(img, rvx, rvy, steel[6] if deg in (181, 233, 285) else steel[4])

    # 5. Large many-bladed fan wheel (8 thin radiating bronze/copper-brass blades)
    blade_angles = [22.5 + i * 45.0 for i in range(8)]

    # Trailing bevel pass first so bright leading edges never get overwritten
    for deg in blade_angles:
        rad0 = math.radians(deg)
        s = 4.4
        while s <= 6.8:
            rad_trail = rad0 + 0.14 * ((s - 1.8) / 5.5) + 0.22
            tx = int(round(cx + s * math.cos(rad_trail) * 1.05))
            ty = int(round(cy_front + s * math.sin(rad_trail) * 0.96))
            if math.hypot((tx - cx) / rx, (ty - cy_front) / ry) < 0.72:
                cur = get_px(img, tx, ty)[:3]
                if cur in (ink[0], kuro[1]):
                    set_px(img, tx, ty, cha[4])
            s += 0.25

    # Thin crisp leading vane pass for all 8 blades
    for deg in blade_angles:
        rad0 = math.radians(deg)
        s = 1.8
        while s <= 7.2:
            rad = rad0 + 0.14 * ((s - 1.8) / 5.5)
            bx = int(round(cx + s * math.cos(rad) * 1.05))
            by = int(round(cy_front + s * math.sin(rad) * 0.96))
            if math.hypot((bx - cx) / rx, (by - cy_front) / ry) < 0.72:
                blight = (bx - cx) + (by - cy_front)
                if blight < -3 and 3.0 <= s <= 5.6:
                    c = brass[5]
                elif blight <= 1:
                    c = brass[4]
                else:
                    c = brass[3]
                set_px(img, bx, by, c)
            s += 0.2

    # 6. Protective front wire grill over the 8-bladed fan wheel
    # Vertical & horizontal thin steel grill crossbars (blades sit cleanly at 22.5 deg offsets)
    for y in range(11, 26):
        if math.hypot(0.0, (y - cy_front) / ry) < 0.72:
            c = steel[5] if y <= 15 else (steel[4] if y <= 21 else steel[3])
            set_px(img, 13, y, c)
    for x in range(5, 22):
        if math.hypot((x - cx) / rx, 0.0) < 0.72:
            c = steel[5] if x <= 10 else (steel[4] if x <= 16 else steel[3])
            set_px(img, x, 18, c)

    # Strictly 1px-thin concentric wire guard ring (inner 4-boundary of ellipse)
    rx_g, ry_g = 5.2, 4.7

    def in_guard(px, py):
        return math.hypot((px - cx) / rx_g, (py - cy_front) / ry_g) <= 1.0

    for y in range(12, 25):
        for x in range(6, 21):
            if in_guard(x, y) and any(
                not in_guard(nx_p, ny_p) for nx_p, ny_p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            ):
                c = steel[4] if (x - cx) + (y - cy_front) <= 0 else steel[3]
                set_px(img, x, y, c)

    # Single central fan hub / grill cap at (13, 18)
    for hx, hy in ((12, 17), (14, 17), (12, 19), (14, 19)):
        set_px(img, hx, hy, steel[1])
    set_px(img, 13, 17, steel[5])
    set_px(img, 12, 18, steel[5])
    set_px(img, 14, 18, steel[3])
    set_px(img, 13, 19, steel[3])
    set_px(img, 13, 18, brass[5])

    # 7. Side gearbox boss and hand crank on the right side (x=24..30, y=10..20)
    # Gearbox boss
    set_px(img, 24, 15, steel[0])
    set_px(img, 25, 15, steel[0])
    set_px(img, 24, 16, steel[4])
    set_px(img, 25, 16, steel[4])
    set_px(img, 24, 17, steel[2])
    set_px(img, 25, 17, steel[3])
    set_px(img, 24, 18, steel[2])
    set_px(img, 25, 18, steel[2])
    set_px(img, 24, 19, steel[1])
    set_px(img, 25, 19, steel[1])
    set_px(img, 24, 20, steel[0])
    set_px(img, 25, 20, steel[0])

    # Axle and vertical iron crank arm
    for cy_arm in range(11, 17):
        set_px(img, 26, cy_arm, steel[0])
    set_px(img, 26, 17, steel[4])
    set_px(img, 26, 18, steel[2])
    set_px(img, 26, 19, steel[0])

    set_px(img, 27, 11, steel[5])
    set_px(img, 27, 12, steel[4])
    set_px(img, 27, 13, steel[4])
    set_px(img, 27, 14, steel[4])
    set_px(img, 27, 15, steel[4])
    set_px(img, 27, 16, steel[3])
    set_px(img, 27, 17, steel[3])
    set_px(img, 27, 18, steel[2])
    set_px(img, 27, 19, steel[0])

    for cy_arm in range(14, 20):
        set_px(img, 28, cy_arm, steel[0])

    # Wooden crank handle grip extending right at top
    for wx_g in (27, 28, 29):
        set_px(img, wx_g, 10, wood[0])
    set_px(img, 28, 11, cedar[5])
    set_px(img, 29, 11, cedar[4])
    set_px(img, 30, 11, wood[0])
    set_px(img, 28, 12, cedar[3])
    set_px(img, 29, 12, wood[3])
    set_px(img, 30, 12, wood[0])
    set_px(img, 28, 13, wood[0])
    set_px(img, 29, 13, wood[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    random.seed(42)

    sprites = [
        ("fa-dwarven-rail-turntable", (48, 32), draw_turntable()),
        ("fa-dwarven-ventilation-fan", (32, 32), draw_ventilation_fan()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()