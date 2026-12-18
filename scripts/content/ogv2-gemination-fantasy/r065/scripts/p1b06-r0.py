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
VALID_RGBS = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)
        self.px = self.img.load()

    def set_px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def hline(self, x1, x2, y, color):
        if 0 <= y < self.h:
            xa = max(0, min(x1, x2))
            xb = min(self.w - 1, max(x1, x2))
            for x in range(xa, xb + 1):
                self.px[x, y] = color

    def vline(self, x, y1, y2, color):
        if 0 <= x < self.w:
            ya = max(0, min(y1, y2))
            yb = min(self.h - 1, max(y1, y2))
            for y in range(ya, yb + 1):
                self.px[x, y] = color

    def rect(self, x1, y1, x2, y2, fill=None, outline=None):
        self.draw.rectangle([x1, y1, x2, y2], fill=fill, outline=outline)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def draw_worn_giant_kneepad():
    c = PixelCanvas(32, 16)
    steel = PAL["steel"]
    cha = PAL["cha"]
    soil = PAL["soil"]
    earth = PAL["earth"]
    brick = PAL["brick"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]
    stone = PAL["stone"]

    # 1. Soft opaque contact shadow & dusty ground tufts underneath
    c.hline(2, 7, 11, asphalt[0])
    c.hline(3, 6, 12, pavement[0])
    c.hline(24, 29, 11, asphalt[0])
    c.hline(25, 28, 12, pavement[0])
    c.hline(8, 23, 14, asphalt[0])
    c.hline(10, 21, 15, asphalt[0])
    c.set_px(9, 15, pavement[0])
    c.set_px(22, 15, pavement[0])

    # Small dust grains around the resting kneepad
    for dx, dy, col in [
        (5, 12, soil[2]), (6, 12, earth[2]), (7, 13, earth[3]), (8, 13, soil[2]),
        (9, 14, stone[2]), (23, 14, soil[2]), (24, 13, earth[2]), (25, 12, soil[3]),
        (4, 5, stone[2]), (27, 12, stone[2]),
    ]:
        c.set_px(dx, dy, col)

    # 2. Broad leather straps spread sideways in 3/4 view (top plane + front edge)
    # Left strap (x=1..8, y=4..11)
    for x in range(1, 9):
        y_top = 4 if x >= 7 else (5 if x >= 5 else 6)
        y_bot = y_top + 5
        if x == 1:
            c.set_px(1, y_top + 1, cha[0])
            c.set_px(1, y_top + 2, cha[4])
            c.set_px(1, y_top + 3, cha[2])
            c.set_px(1, y_top + 4, cha[0])
        else:
            c.set_px(x, y_top, cha[0])
            c.set_px(x, y_top + 1, cha[5] if x <= 6 else cha[4])
            c.set_px(x, y_top + 2, cha[4] if x <= 6 else cha[3])
            c.set_px(x, y_top + 3, cha[3] if x <= 5 else cha[2])
            c.set_px(x, y_bot - 1, cha[1])
            c.set_px(x, y_bot, cha[0])

    # Left strap stitching & punch holes
    c.set_px(3, 7, cha[6])
    c.set_px(5, 6, cha[6])
    c.set_px(3, 8, cha[0])
    c.set_px(5, 7, cha[0])

    # Right strap (x=23..30, y=4..11) with heavy iron buckle
    for x in range(23, 31):
        y_top = 4 if x <= 24 else (5 if x <= 26 else 6)
        y_bot = y_top + 5
        if x == 30:
            c.set_px(30, y_top + 1, cha[0])
            c.set_px(30, y_top + 2, cha[3])
            c.set_px(30, y_top + 3, cha[1])
            c.set_px(30, y_top + 4, cha[0])
        else:
            c.set_px(x, y_top, cha[0])
            c.set_px(x, y_top + 1, cha[4] if x < 28 else cha[3])
            c.set_px(x, y_top + 2, cha[3] if x < 28 else cha[2])
            c.set_px(x, y_top + 3, cha[2])
            c.set_px(x, y_bot - 1, cha[1])
            c.set_px(x, y_bot, cha[0])

    # Iron buckle on right strap (x=25..27, y=5..10)
    c.rect(25, 5, 27, 10, outline=steel[0])
    c.hline(25, 26, 5, steel[5])
    c.set_px(27, 5, steel[3])
    c.vline(25, 6, 9, steel[4])
    c.vline(27, 6, 9, steel[2])
    c.hline(25, 27, 10, steel[0])
    c.set_px(26, 6, cha[2])
    c.set_px(26, 7, steel[5])
    c.set_px(26, 8, cha[3])
    c.set_px(26, 9, cha[1])
    c.set_px(28, 8, cha[0])  # extra strap hole

    # 3. Domed Iron Kneepad lying face-up (x=7..24, y=1..14)
    row_spans = {
        1: (11, 20),
        2: (9, 22),
        3: (8, 23),
        4: (7, 24),
        5: (7, 24),
        6: (7, 24),
        7: (7, 24),
        8: (7, 24),
        9: (7, 23),
        10: (8, 23),
        11: (8, 22),
        12: (9, 21),
        13: (10, 20),
        14: (12, 18),
    }

    for y, (xl, xr) in row_spans.items():
        for x in range(xl, xr + 1):
            is_border = (
                y == 1
                or y == 14
                or x == xl
                or x == xr
                or (y - 1 in row_spans and (x < row_spans[y - 1][0] or x > row_spans[y - 1][1]))
                or (y + 1 in row_spans and (x < row_spans[y + 1][0] or x > row_spans[y + 1][1]))
            )
            if is_border:
                c.set_px(x, y, steel[0])
                continue

            # 3/4 face-up domed top plane (y=2..8) + articulated front skirt/face (y=9..13)
            if y <= 8:
                if x <= 15:
                    dist_hi = abs(x - 12.2) + abs(y - 3.8) * 1.2
                    if dist_hi < 1.9:
                        col = steel[6]
                    elif dist_hi < 3.6:
                        col = steel[5]
                    elif dist_hi < 5.6:
                        col = steel[4]
                    else:
                        col = steel[3]
                else:
                    # Right facet shaded past central median ridge (x=15..16)
                    if x == 16 and y <= 6:
                        col = steel[2]
                    elif x <= 19 and y <= 5:
                        col = steel[3]
                    elif x <= 21 and y <= 7:
                        col = steel[2]
                    else:
                        col = steel[1]
            else:
                # Front depth face below articulated ridge groove
                groove_y = 9 if (x <= 11 or x >= 19) else 10
                if y == groove_y:
                    col = steel[1] if x >= 15 else steel[2]
                elif y == groove_y + 1:
                    col = steel[5] if x <= 13 else (steel[4] if x <= 15 else steel[2])
                else:
                    col = steel[3] if x <= 14 else (steel[2] if x <= 16 else steel[1])
            c.set_px(x, y, col)

    # Median armor ridge accent & side flange rivets
    for ry in range(2, 9):
        c.set_px(15, ry, steel[5] if ry <= 6 else steel[4])
    c.set_px(14, 9, steel[4])
    c.set_px(15, 9, steel[4])
    c.set_px(9, 5, steel[6])
    c.set_px(9, 6, steel[2])
    c.set_px(22, 5, steel[4])
    c.set_px(22, 6, steel[1])
    c.set_px(11, 11, steel[5])

    # Dust settled in lower-left rim crease
    c.set_px(10, 12, earth[3])
    c.set_px(11, 12, earth[2])
    c.set_px(12, 13, soil[3])

    # 4. Worn-through front-right corner revealing quilted brown padding (x=16..23, y=7..13)
    worn_rim = [
        (18, 7, steel[1]), (19, 7, brick[1]), (20, 7, brick[2]), (21, 7, steel[1]), (22, 7, steel[0]),
        (17, 8, brick[2]), (17, 9, steel[4]), (17, 10, brick[1]),
        (16, 11, brick[2]), (16, 12, steel[1]), (17, 13, steel[0]),
    ]
    for wx, wy, wcol in worn_rim:
        c.set_px(wx, wy, wcol)

    # Clear corner pixels where iron wore completely away and rebuild exposed brown padding
    for wy in range(8, 15):
        for wx in range(17, 25):
            if (wx >= 18 and wy <= 13) or (wx == 17 and wy >= 11):
                if wy == 14 and wx <= 18:
                    continue
                c.px[wx, wy] = (0, 0, 0, 0)

    # Restore contact shadow underneath worn padding corner
    c.hline(18, 22, 14, asphalt[0])

    # Quilted brown padding (soil/earth ramp, outlined in soil[0])
    padding_pixels = {
        # y=8
        (18, 8): soil[2], (19, 8): soil[4], (20, 8): soil[5], (21, 8): soil[3], (22, 8): soil[2], (23, 8): soil[0],
        # y=9
        (18, 9): soil[4], (19, 9): soil[5], (20, 9): soil[2], (21, 9): soil[4], (22, 9): soil[3], (23, 9): soil[0],
        # y=10
        (18, 10): soil[4], (19, 10): soil[2], (20, 10): soil[4], (21, 10): soil[5], (22, 10): soil[2], (23, 10): soil[0],
        # y=11
        (17, 11): soil[3], (18, 11): soil[5], (19, 11): soil[4], (20, 11): soil[2], (21, 11): soil[3], (22, 11): soil[0],
        # y=12
        (17, 12): soil[2], (18, 12): soil[3], (19, 12): soil[3], (20, 12): soil[1], (21, 12): soil[0],
        # y=13 (bottom outline of exposed padding)
        (17, 13): soil[0], (18, 13): soil[0], (19, 13): soil[0], (20, 13): soil[0],
    }
    for (px_x, px_y), col in padding_pixels.items():
        c.set_px(px_x, px_y, col)

    return c.img


def draw_cave_water_clock_bucket():
    c = PixelCanvas(32, 32)
    orange = PAL["orange"]
    brick = PAL["brick"]
    teal = PAL["teal"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    glass = PAL["glass"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Contact shadow beneath squat copper pail
    for y in range(28, 31):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.5
            dy = (y - 29.2) / 1.6
            d = dx * dx + dy * dy
            if d <= 0.72:
                c.set_px(x, y, ink[0])
            elif d <= 1.0:
                c.set_px(x, y, asphalt[0])

    # 2. Squat Copper Pail Body (x=3..28, y=15..29)
    pail_spans = {
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (3, 28),
        23: (4, 27),
        24: (4, 27),
        25: (4, 27),
        26: (5, 26),
        27: (6, 25),
        28: (8, 23),
        29: (11, 20),
    }

    for y, (xl, xr) in pail_spans.items():
        w = xr - xl
        for x in range(xl, xr + 1):
            is_edge = (
                y == 29
                or x == xl
                or x == xr
                or (y + 1 in pail_spans and (x < pail_spans[y + 1][0] or x > pail_spans[y + 1][1]))
            )
            if is_edge:
                c.set_px(x, y, orange[0])
                continue

            u = (x - xl) / max(1, w)
            # Cylindrical top-left lit copper ramp
            if u < 0.11:
                idx = 2
            elif u < 0.22:
                idx = 4
            elif u < 0.33:
                idx = 5 if (y % 3 != 0) else 4
            elif u < 0.54:
                idx = 3
            elif u < 0.74:
                idx = 2
            elif u < 0.89:
                idx = 1
            else:
                c.set_px(x, y, brick[1])
                continue

            col = orange[idx]
            # Subtle hammered copper variation
            if idx == 3 and ((x + y) % 5 == 0):
                col = brick[4]
            c.set_px(x, y, col)

    # Curved 3/4 decorative copper belly band + rivets (y=23..26)
    for x in range(5, 27):
        curve = int(round(1.6 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 11.5) ** 2))))
        yb = 23 + curve
        u = (x - 4) / 23.0
        band_hi = orange[5] if u < 0.35 else (orange[4] if u < 0.6 else orange[2])
        band_mid = orange[4] if u < 0.30 else (orange[3] if u < 0.58 else orange[1])
        c.set_px(x, yb, band_hi)
        c.set_px(x, yb + 1, band_mid)
        if yb + 2 < 29 and pail_spans.get(yb + 2, (99, 0))[0] < x < pail_spans.get(yb + 2, (99, 0))[1]:
            c.set_px(x, yb + 2, orange[1] if u < 0.5 else brick[1])
        if x in (8, 13, 18, 23):
            c.set_px(x, yb, orange[5] if u < 0.65 else orange[3])

    # Touch of damp cave verdigris patina near lower seam
    for vx, vy, vcol in [
        (8, 27, teal[1]), (9, 27, teal[2]), (10, 27, teal[1]),
        (20, 27, teal[1]), (21, 26, teal[2]), (14, 28, teal[1]),
    ]:
        c.set_px(vx, vy, vcol)

    # 3. Squat Pail 3/4 Top Plane (x=4..27, y=12..19) & Dark Lower Water Surface
    cx, cy = 15.5, 15.5
    rx_out, ry_out = 11.6, 3.7
    rx_in, ry_in = 9.8, 2.5

    for y in range(11, 20):
        for x in range(3, 29):
            do = ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
            if do <= 1.0:
                di = ((x - cx) / rx_in) ** 2 + ((y - (cy + 0.2)) / ry_in) ** 2
                if di <= 1.0:
                    # Inside opening: inner copper back wall at y=13, dark water at y=14..17
                    if y <= 13:
                        # Inner back wall catches top-left light on its right half
                        c.set_px(x, y, orange[1] if x < 14 else (orange[2] if x < 20 else orange[3]))
                    else:
                        # Deep dark cave water surface
                        if y == 14 and (x < 9 or x > 22):
                            c.set_px(x, y, navy[0])
                        elif x > 17 or y == 14:
                            c.set_px(x, y, navy[0])
                        elif (x + y) % 4 == 0:
                            c.set_px(x, y, glass[1])
                        else:
                            c.set_px(x, y, glass[0])
                else:
                    # Rolled copper rim of the squat pail
                    if do > 0.80 and y <= 15:
                        c.set_px(x, y, orange[0])
                    elif y >= 18 and do > 0.84:
                        c.set_px(x, y, orange[0])
                    else:
                        if y <= 15:
                            c.set_px(x, y, orange[4] if x < 15 else (orange[3] if x < 21 else orange[2]))
                        else:
                            # Front rolled copper rim
                            c.set_px(
                                x,
                                y,
                                orange[5] if 7 <= x <= 14 else (orange[4] if x <= 20 else orange[2]),
                            )

    # Clean 1px overhang shadow directly beneath front rolled copper lip
    for x in range(7, 25):
        for y in range(18, 21):
            if c.px[x, y - 1] in (orange[5], orange[4], orange[2]) and y >= 19:
                if c.px[x, y] != orange[0]:
                    break
                c.set_px(x, y, orange[0])
                break

    # 4. Two High Copper Handles rising from pail sides to clasp the upper bowl
    # Left riveted lug & high upright handle (x=3..9, y=3..20)
    c.rect(3, 15, 5, 20, fill=orange[3], outline=orange[0])
    c.set_px(4, 16, orange[5])
    c.set_px(4, 19, orange[2])
    # Upright post
    for y in range(4, 16):
        c.set_px(4, y, orange[0])
        c.set_px(5, y, orange[5] if y <= 11 else orange[4])
        c.set_px(6, y, orange[3])
        c.set_px(7, y, orange[0])
    # Rounded top ear finial & horizontal pin holding bowl (y=3..6)
    c.hline(5, 6, 3, orange[0])
    c.set_px(5, 4, orange[5])
    c.set_px(6, 4, orange[4])
    c.hline(7, 9, 4, orange[0])
    c.hline(7, 9, 5, orange[4])
    c.hline(7, 9, 6, orange[0])

    # Right riveted lug & high upright handle (x=22..28, y=3..20)
    c.rect(26, 15, 28, 20, fill=orange[1], outline=orange[0])
    c.set_px(27, 16, orange[3])
    c.set_px(27, 19, brick[1])
    for y in range(4, 16):
        c.set_px(24, y, orange[0])
        c.set_px(25, y, orange[3] if y <= 10 else orange[2])
        c.set_px(26, y, orange[1])
        c.set_px(27, y, orange[0])
    c.hline(25, 26, 3, orange[0])
    c.set_px(25, 4, orange[4])
    c.set_px(26, 4, orange[2])
    c.hline(22, 24, 4, orange[0])
    c.hline(22, 24, 5, orange[3])
    c.hline(22, 24, 6, orange[0])

    # 5. Thick Blue Drip & Surface-Breaking Splash Ripples in Lower Dark Water
    # Concentric broken water rings on dark surface (y=15..17, x=9..22)
    ripple_pts = [
        (10, 15, blue[3]), (9, 16, blue[4]), (10, 16, blue[2]), (10, 17, blue[3]), (11, 17, blue[3]),
        (12, 15, blue[2]), (19, 15, blue[2]),
        (21, 15, blue[2]), (22, 16, blue[3]), (21, 16, blue[1]), (21, 17, blue[2]), (20, 17, blue[3]),
        (13, 17, blue[4]), (14, 17, blue[5]), (15, 17, glass[6]), (16, 17, blue[5]), (17, 17, blue[4]), (18, 17, blue[3]),
    ]
    for rx_p, ry_p, rcol in ripple_pts:
        c.set_px(rx_p, ry_p, rcol)

    # Impact crown breaking the dark water surface around (14..17, 15..16)
    splash_pts = [
        (12, 14, blue[5]), (19, 14, blue[4]),
        (13, 15, glass[6]), (13, 16, blue[5]),
        (14, 16, glass[6]), (15, 16, glass[6]), (16, 16, blue[5]), (17, 16, blue[4]),
        (18, 16, blue[4]), (18, 15, blue[5]),
    ]
    for sx, sy, scol in splash_pts:
        c.set_px(sx, sy, scol)

    # Thick falling blue drip column/droplet (x=14..17, y=10..15)
    drip_rows = {
        10: [(15, blue[4]), (16, blue[2])],
        11: [(14, blue[3]), (15, glass[6]), (16, blue[3]), (17, blue[1])],
        12: [(14, blue[5]), (15, glass[6]), (16, blue[4]), (17, blue[1])],
        13: [(14, blue[5]), (15, glass[6]), (16, blue[3]), (17, blue[1])],
        14: [(14, blue[4]), (15, blue[5]), (16, blue[3]), (17, blue[2])],
        15: [(14, blue[5]), (15, glass[6]), (16, blue[4]), (17, blue[2])],
    }
    for dy, segs in drip_rows.items():
        for dx, dcol in segs:
            c.set_px(dx, dy, dcol)

    # 6. Smaller Pierced Copper Bowl suspended between the handles (x=9..22, y=1..10)
    bowl_spans = {
        4: (9, 22),
        5: (9, 22),
        6: (10, 21),
        7: (10, 21),
        8: (11, 20),
        9: (13, 18),
        10: (14, 17),
    }
    for y, (xl, xr) in bowl_spans.items():
        w = xr - xl
        for x in range(xl, xr + 1):
            is_edge = (
                (y == 10 and x in (14, 17))
                or x == xl
                or x == xr
                or (y + 1 in bowl_spans and (x < bowl_spans[y + 1][0] or x > bowl_spans[y + 1][1]))
            )
            if is_edge:
                c.set_px(x, y, orange[0])
                continue
            u = (x - xl) / max(1, w)
            if u < 0.25:
                col = orange[4]
            elif u < 0.42:
                col = orange[5] if y <= 7 else orange[4]
            elif u < 0.68:
                col = orange[3]
            elif u < 0.85:
                col = orange[2]
            else:
                col = orange[1]
            c.set_px(x, y, col)

    # Pierced bottom drip spout & visible bowl perforations
    c.set_px(15, 10, blue[4])
    c.set_px(16, 10, blue[2])
    for hx, hy, hcol in [
        (12, 7, orange[0]), (13, 7, blue[3]),
        (15, 7, orange[0]), (16, 7, blue[4]),
        (18, 7, orange[0]),
        (14, 8, orange[0]), (17, 8, orange[0]),
    ]:
        c.set_px(hx, hy, hcol)

    # Upper bowl 3/4 top rim & water surface (x=9..22, y=1..5)
    bcx, bcy = 15.5, 3.0
    brx_out, bry_out = 6.6, 2.2
    brx_in, bry_in = 4.9, 1.15
    for y in range(1, 6):
        for x in range(9, 23):
            do = ((x - bcx) / brx_out) ** 2 + ((y - bcy) / bry_out) ** 2
            if do <= 1.0:
                di = ((x - bcx) / brx_in) ** 2 + ((y - (bcy + 0.1)) / bry_in) ** 2
                if di <= 1.0:
                    if x <= 13 and y == 3:
                        c.set_px(x, y, glass[4])
                    elif y == 2:
                        c.set_px(x, y, navy[1])
                    else:
                        c.set_px(x, y, blue[2] if x < 17 else glass[1])
                else:
                    if do > 0.72 and y <= 2:
                        c.set_px(x, y, orange[0])
                    elif y == 5 and do > 0.78:
                        c.set_px(x, y, orange[0])
                    else:
                        c.set_px(
                            x,
                            y,
                            orange[5] if x <= 14 else (orange[4] if x <= 18 else orange[2]),
                        )

    return c.img


def draw_dungeon_supply_cocoon():
    c = PixelCanvas(32, 32)
    kuro = PAL["kuro"]
    blue = PAL["blue"]
    tile = PAL["tile"]
    glass = PAL["glass"]
    navy = PAL["navy"]
    straw = PAL["straw"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the vessel & bottom hoop
    for y in range(28, 31):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.6
            dy = (y - 29.3) / 1.5
            d = dx * dx + dy * dy
            if d <= 0.72:
                c.set_px(x, y, ink[0])
            elif d <= 1.0:
                c.set_px(x, y, asphalt[0])

    # 2. Wide-Mouthed Black Water Vessel Body (x=5..26, y=8..29)
    vessel_spans = {
        8: (7, 24),
        9: (7, 24),
        10: (6, 25),
        11: (6, 25),
        12: (5, 26),
        13: (5, 26),
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (5, 26),
        22: (6, 25),
        23: (6, 25),
        24: (6, 25),
        25: (7, 24),
        26: (7, 24),
        27: (8, 23),
        28: (9, 22),
        29: (11, 20),
    }

    for y, (xl, xr) in vessel_spans.items():
        w = xr - xl
        for x in range(xl, xr + 1):
            is_edge = (
                y == 29
                or x == xl
                or x == xr
                or (y + 1 in vessel_spans and (x < vessel_spans[y + 1][0] or x > vessel_spans[y + 1][1]))
            )
            if is_edge:
                c.set_px(x, y, kuro[0])
                continue

            u = (x - xl) / max(1, w)
            if u < 0.12:
                col = kuro[2]
            elif u < 0.24:
                col = kuro[4]
            elif u < 0.34:
                col = kuro[5] if y <= 16 else kuro[4]
            elif u < 0.56:
                col = kuro[3] if y <= 14 else kuro[2]
            elif u < 0.80:
                col = kuro[1]
            else:
                col = kuro[0] if u > 0.90 else kuro[1]
            c.set_px(x, y, col)

    # Specular highlight on upper-left black stoneware shoulder
    c.set_px(9, 10, kuro[6])
    c.set_px(10, 10, kuro[5])

    # 3. Chipped Blue Glaze on the Vessel's Belly (y=14..24, revealed through the front gap)
    # Paint rich cobalt blue glaze across the belly, leaving chipped dark stoneware patches
    chip_mask = {
        # Upper-left glaze chip revealing black stoneware
        (11, 15), (12, 15), (11, 16),
        # Central jagged chip right inside the front gap
        (15, 17), (16, 17),
        (14, 18), (15, 18), (16, 18), (17, 18),
        (15, 19), (16, 19),
        # Lower-right glaze chip
        (19, 21), (20, 21), (19, 22),
        # Irregular chipped upper/lower border notches
        (13, 14), (14, 14), (18, 14), (19, 15),
        (11, 23), (12, 23), (16, 23), (17, 23), (18, 23),
    }

    for y in range(14, 24):
        xl, xr = vessel_spans[y]
        w = xr - xl
        for x in range(8, 24):
            if (x, y) in chip_mask:
                # Matte unglazed dark black/charcoal ceramic inside the chip
                c.set_px(x, y, kuro[2] if (x + y) % 2 == 0 else kuro[1])
                continue

            u = (x - xl) / max(1, w)
            if u < 0.25:
                gcol = blue[3]
            elif u < 0.38:
                gcol = blue[5] if y in (16, 17, 18) else blue[4]
            elif u < 0.62:
                gcol = blue[3]
            elif u < 0.78:
                gcol = blue[2]
            else:
                gcol = blue[1]
            c.set_px(x, y, gcol)

    # Crisp 3D chip fracture rims (bright light-catching glaze thickness on bottom/right of chips, dark undercut on top/left)
    glaze_fracture_hi = [
        (12, 16, blue[5]), (13, 15, tile[6]),
        (14, 19, glass[6]), (15, 20, blue[5]), (16, 20, blue[5]), (17, 19, tile[6]), (18, 18, blue[4]),
        (18, 22, blue[4]), (20, 22, blue[4]),
        (12, 17, glass[6]), (12, 18, glass[6]),  # wet glaze sheen on intact left curve
    ]
    for fx, fy, fcol in glaze_fracture_hi:
        c.set_px(fx, fy, fcol)

    glaze_undercuts = [
        (14, 17, blue[0]), (15, 16, blue[0]), (16, 16, blue[0]), (17, 17, blue[0]),
        (19, 20, blue[0]),
    ]
    for ux, uy, ucol in glaze_undercuts:
        c.set_px(ux, uy, ucol)

    # 4. Wide-Mouthed Top Plane (x=6..25, y=2..9) in strict 3/4 view
    mcx, mcy = 15.5, 5.5
    mrx_out, mry_out = 9.7, 3.8
    mrx_in, mry_in = 7.2, 2.2
    for y in range(2, 10):
        for x in range(6, 26):
            do = ((x - mcx) / mrx_out) ** 2 + ((y - mcy) / mry_out) ** 2
            if do <= 1.0:
                di = ((x - mcx) / mrx_in) ** 2 + ((y - (mcy + 0.15)) / mry_in) ** 2
                if di <= 1.0:
                    if y <= 4:
                        c.set_px(x, y, kuro[1] if x < 16 else kuro[2])
                    else:
                        # Dark water inside the wide mouth
                        if x in (11, 12, 13) and y == 6:
                            c.set_px(x, y, glass[5])
                        elif x in (10, 14, 15) and y == 6:
                            c.set_px(x, y, glass[3])
                        elif y == 5 or x > 18:
                            c.set_px(x, y, navy[0])
                        else:
                            c.set_px(x, y, glass[1])
                else:
                    # Thick rolled black stoneware lip
                    if (do > 0.78 and y <= 4) or (y >= 8 and do > 0.80):
                        c.set_px(x, y, kuro[0])
                    else:
                        if x <= 12 and y in (3, 7):
                            c.set_px(x, y, kuro[6] if x in (9, 10) else kuro[5])
                        elif x <= 16:
                            c.set_px(x, y, kuro[4] if y >= 5 else kuro[3])
                        elif x <= 21:
                            c.set_px(x, y, kuro[3] if y >= 6 else kuro[2])
                        else:
                            c.set_px(x, y, kuro[1])

    # Lip overhang shadow onto upper neck
    for x in range(10, 22):
        if c.px[x, 9] == kuro[0] and y < 31:
            c.set_px(x, 10, kuro[0])

    # 5. Side Vertical Willow Cocoon Lashings connecting the three hoops (x=3..6 & x=25..28)
    for y in range(10, 26):
        # Left vertical willow rib
        c.set_px(3, y, straw[0])
        c.set_px(4, y, straw[4] if y % 2 == 0 else straw[3])
        c.set_px(5, y, straw[2])
        c.set_px(6, y, straw[0])
        # Right vertical willow rib
        c.set_px(25, y, straw[0])
        c.set_px(26, y, straw[2] if y % 2 == 0 else straw[1])
        c.set_px(27, y, straw[1])
        c.set_px(28, y, straw[0])

    # Helper to draw a thick 4px twisted willow hoop in 3/4 perspective
    def draw_willow_hoop(x_min, x_max, y_side, dip, gap_range=None):
        cx_h = 15.5
        half_w = (x_max - x_min) / 2.0
        for x in range(x_min, x_max + 1):
            if gap_range is not None and gap_range[0] <= x <= gap_range[1]:
                continue
            norm = (x - cx_h) / max(1.0, half_w)
            curve = int(round(dip * math.sqrt(max(0.0, 1.0 - min(1.0, norm * norm)))))
            yt = y_side + curve

            # Left/right outer rounded hoop cap outline
            if x == x_min or x == x_max:
                for dy in range(0, 4):
                    c.set_px(x, yt + dy, straw[0])
                continue

            u = (x - x_min) / max(1.0, (x_max - x_min))
            twist = (x + y_side) % 3 == 0
            if u < 0.25:
                top_c = straw[5] if twist else straw[4]
                bot_c = straw[3]
            elif u < 0.55:
                top_c = straw[5] if not twist else straw[4]
                bot_c = straw[3] if twist else straw[2]
            elif u < 0.80:
                top_c = straw[3] if not twist else straw[4]
                bot_c = straw[2] if not twist else straw[1]
            else:
                top_c = straw[2]
                bot_c = straw[1]

            c.set_px(x, yt, straw[0])
            c.set_px(x, yt + 1, top_c)
            c.set_px(x, yt + 2, bot_c)
            c.set_px(x, yt + 3, straw[0])

            # Cast 1px contact shadow from hoop onto vessel directly underneath
            ys = yt + 4
            if ys <= 28:
                vspan = vessel_spans.get(ys)
                if vspan and vspan[0] < x < vspan[1]:
                    cur = c.px[x, ys]
                    if cur in (blue[1], blue[2], blue[3], blue[4], blue[5], tile[6], glass[6]):
                        c.set_px(x, ys, blue[0])
                    elif cur != straw[0]:
                        c.set_px(x, ys, kuro[0])

    # 6. Three Thick Willow Hoops:
    # Hoop 1: Top shoulder hoop (continuous)
    draw_willow_hoop(3, 28, y_side=9, dip=2.2, gap_range=None)

    # Hoop 2: Middle belly hoop WITH LARGE FRONT GAP (x=11..20 open, revealing chipped blue glaze!)
    draw_willow_hoop(2, 29, y_side=15, dip=2.4, gap_range=(11, 20))

    # Sculpt snapped/frayed willow ends bordering the front gap (x=9..11 and x=20..22)
    # Left broken willow end
    c.vline(10, 17, 20, straw[0])
    c.set_px(10, 17, straw[5])
    c.set_px(11, 17, straw[0])
    c.set_px(9, 18, straw[4])
    c.set_px(10, 18, straw[0])
    c.set_px(10, 19, straw[4])
    c.set_px(11, 19, straw[0])
    c.set_px(11, 18, blue[0])  # cast shadow of broken left tip onto blue glaze

    # Right broken willow end
    c.vline(21, 17, 20, straw[0])
    c.set_px(21, 18, straw[3])
    c.set_px(20, 18, straw[0])
    c.set_px(21, 19, straw[2])
    c.set_px(20, 19, straw[0])

    # Hoop 3: Thick base hoop (continuous)
    draw_willow_hoop(3, 28, y_side=22, dip=3.0, gap_range=None)

    # Vertical binding knots where side lashings wrap over the three hoops
    for ky in (10, 16, 23):
        c.set_px(5, ky, straw[5])
        c.set_px(5, ky + 1, straw[3])
        c.set_px(26, ky, straw[3])
        c.set_px(26, ky + 1, straw[1])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in the locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-worn-giant-kneepad", (32, 16), draw_worn_giant_kneepad()),
        ("fa-cave-water-clock-bucket", (32, 32), draw_cave_water_clock_bucket()),
        ("fa-dungeon-supply-cocoon", (32, 32), draw_dungeon_supply_cocoon()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()