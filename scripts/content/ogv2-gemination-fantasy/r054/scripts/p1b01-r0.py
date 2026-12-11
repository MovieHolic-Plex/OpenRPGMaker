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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}
CLEAR = (0, 0, 0, 0)


def C(ramp, idx):
    return PAL[ramp][idx]


class PixelCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.put(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.put(x, y, col)

    def rect(self, x1, y1, x2, y2, fill=None, outline=None):
        self.draw.rectangle([x1, y1, x2, y2], fill=fill, outline=outline)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid image mode: {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) is outside the locked palette")


def draw_crescent_bookstand():
    cv = PixelCanvas(32, 32)

    # 1. Ground contact shadows strictly under left & right splayed feet
    # leaving the center transparent for the diamond of daylight
    cv.hline(3, 12, 29, C("pavement", 0))
    cv.hline(4, 10, 30, C("pavement", 0))
    cv.hline(4, 11, 28, C("ink", 0))
    cv.hline(5, 9, 29, C("ink", 0))

    cv.hline(19, 28, 29, C("pavement", 0))
    cv.hline(21, 27, 30, C("pavement", 0))
    cv.hline(20, 27, 28, C("ink", 0))
    cv.hline(22, 26, 29, C("ink", 0))

    # 2. Upper rear crescent-cut walnut board tips rising behind the open book
    # Left rear horn (part of Board B going top-left to bottom-right)
    left_horn = [
        (2, 5, 6),
        (3, 4, 6),
        (4, 3, 6),
        (5, 3, 7),
        (6, 3, 7),
    ]
    for y, x1, x2 in left_horn:
        for x in range(x1, x2 + 1):
            if y == 2 or x == x1 or x == x2:
                cv.put(x, y, C("wood", 0))
            elif x == x1 + 1:
                cv.put(x, y, C("wood", 5))
            else:
                cv.put(x, y, C("wood", 4))
    cv.put(5, 3, C("wood", 6))

    # Right rear horn (part of Board A going top-right to bottom-left)
    right_horn = [
        (2, 25, 26),
        (3, 25, 27),
        (4, 25, 28),
        (5, 24, 28),
        (6, 24, 28),
    ]
    for y, x1, x2 in right_horn:
        for x in range(x1, x2 + 1):
            if y == 2 or x == x1 or x == x2:
                cv.put(x, y, C("wood", 0))
            elif x == x1 + 1:
                cv.put(x, y, C("wood", 4))
            else:
                cv.put(x, y, C("wood", 3))

    # 3. Crossed broad walnut boards below book (y = 15..28)
    # Row spans for left & right broad crescent-cut legs framing an exact central diamond of daylight
    leg_rows = {
        15: [(6, 15), (16, 25)],
        16: [(7, 24)],
        17: [(8, 23)],
        18: [(7, 24)],
        19: [(6, 25)],
        20: [(5, 15), (16, 26)],
        21: [(4, 14), (17, 27)],   # daylight x: 15..16 (2px)
        22: [(3, 13), (18, 28)],   # daylight x: 14..17 (4px)
        23: [(3, 12), (19, 28)],   # daylight x: 13..18 (6px)
        24: [(3, 11), (20, 28)],   # daylight x: 12..19 (8px)
        25: [(3, 12), (19, 28)],   # daylight x: 13..18 (6px)
        26: [(3, 13), (18, 28)],   # daylight x: 14..17 (4px)
        27: [(4, 14), (17, 27)],   # daylight x: 15..16 (2px)
        28: [(4, 7), (13, 15), (16, 18), (24, 27)],  # crescent foot pads & inner tips closing the diamond
    }

    # Base fill for walnut boards: Board B (top-left -> bottom-right) shaded slightly deeper,
    # Board A (top-right -> bottom-left) crossing in front with top-left sunlit bevel
    for y, segs in leg_rows.items():
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                # Determine whether pixel belongs to front-crossing Board A (diagonal x + y ~ 33)
                # or rear-crossing Board B
                in_board_a = (x <= 15 and y >= 17) or (12 <= x <= 20 and 16 <= y <= 20 and (x + y) <= 37)
                if in_board_a:
                    if x <= x1 + 2:
                        col = C("wood", 5)
                    elif x <= x1 + 5:
                        col = C("wood", 4)
                    else:
                        col = C("wood", 3)
                else:
                    if x <= x1 + 2 and x > 16:
                        col = C("wood", 3)
                    elif x >= x2 - 2:
                        col = C("wood", 1)
                    else:
                        col = C("wood", 2)
                cv.put(x, y, col)

    # Add wood grain, carved crescent inner reliefs, and X-crossing overlap shadow
    # Diagonal sunlit top bevel of front Board A sweeping from right-center to lower-left foot
    bevel_a = [
        (19, 16), (18, 16), (17, 17), (16, 17), (15, 18), (14, 18),
        (13, 19), (12, 19), (11, 20), (10, 20), (9, 21), (8, 21),
        (7, 22), (6, 22), (5, 23), (5, 24), (4, 25),
    ]
    for bx, by in bevel_a:
        cv.put(bx, by, C("wood", 5))
    for bx, by in [(16, 17), (14, 18), (12, 19), (10, 20), (8, 21), (6, 22)]:
        cv.put(bx, by, C("wood", 6))

    # Carved crescent decorative groove inside left board face and right board face
    for gx, gy in [(6, 25), (7, 24), (8, 24), (9, 24), (10, 25), (11, 26)]:
        cv.put(gx, gy, C("wood", 2))
        cv.put(gx, gy - 1, C("wood", 5))
    for gx, gy in [(20, 26), (21, 25), (22, 24), (23, 24), (24, 24), (25, 25)]:
        cv.put(gx, gy, C("wood", 1))
        cv.put(gx, gy - 1, C("wood", 4))

    # Cast shadow where front Board A overlaps Board B at the X-joint
    for sx, sy in [(18, 18), (17, 19), (18, 19), (17, 20), (18, 20), (19, 20), (11, 16), (12, 17)]:
        cv.put(sx, sy, C("wood", 0))
    for sx, sy in [(19, 19), (20, 20), (19, 21), (20, 21)]:
        cv.put(sx, sy, C("wood", 1))

    # Outline all walnut board edges cleanly with wood[0]
    for y in range(15, 29):
        for x in range(2, 30):
            if cv.get(x, y) != CLEAR:
                # Check 4-neighbors for transparency to place crisp material outline
                if (
                    cv.get(x - 1, y) == CLEAR
                    or cv.get(x + 1, y) == CLEAR
                    or cv.get(x, y - 1) == CLEAR
                    or cv.get(x, y + 1) == CLEAR
                ):
                    cv.put(x, y, C("wood", 0))

    # Reinforce diamond top vertex at (15..16, 20) and bottom tips at (15..16, 28)
    cv.put(15, 20, C("wood", 0))
    cv.put(16, 20, C("wood", 0))
    # Guarantee the central diamond of daylight is 100% transparent
    diamond_spans = [
        (21, 15, 16),
        (22, 14, 17),
        (23, 13, 18),
        (24, 12, 19),
        (25, 13, 18),
        (26, 14, 17),
        (27, 15, 16),
    ]
    for dy, dx1, dx2 in diamond_spans:
        for dx in range(dx1, dx2 + 1):
            cv.put(dx, dy, CLEAR)

    # 4. Open Indigo Book resting in the upper V-cradle (x = 4..27, y = 3..17)
    # Arched gull-wing profile for 3/4 open codex
    top_arch = {
        4: 5, 5: 5,
        6: 4, 7: 4,
        8: 3, 9: 3, 10: 3, 11: 3, 12: 3,
        13: 4, 14: 4,
        15: 5, 16: 5,
        17: 4, 18: 4,
        19: 3, 20: 3, 21: 3, 22: 3, 23: 3,
        24: 4, 25: 4,
        26: 5, 27: 5,
    }
    bot_arch = {
        4: 16, 5: 16,
        6: 16, 7: 15,
        8: 15, 9: 15, 10: 15, 11: 15, 12: 15,
        13: 15, 14: 16,
        15: 17, 16: 17,
        17: 16, 18: 15,
        19: 15, 20: 15, 21: 15, 22: 15, 23: 15,
        24: 15, 25: 16,
        26: 16, 27: 16,
    }

    for x in range(4, 28):
        ty = top_arch[x]
        by = bot_arch[x]

        # Outer left & right indigo hardcovers (x = 4..5 and x = 26..27)
        if x in (4, 5):
            for y in range(ty, by + 1):
                if x == 4 or y == ty or y == by:
                    cv.put(x, y, C("navy", 0))
                else:
                    cv.put(x, y, C("navy", 4) if y < 11 else C("navy", 3))
            # Brass corner mounts
            cv.put(5, ty + 1, C("yellow", 4))
            cv.put(5, by - 1, C("yellow", 4))
        elif x in (26, 27):
            for y in range(ty, by + 1):
                if x == 27 or y == ty or y == by:
                    cv.put(x, y, C("navy", 0))
                else:
                    cv.put(x, y, C("navy", 2) if y > 10 else C("navy", 3))
            cv.put(26, ty + 1, C("yellow", 3))
            cv.put(26, by - 1, C("yellow", 3))
        else:
            # Open parchment pages + thick front page block + bottom indigo binding lip
            # Top outline of open book
            cv.put(x, ty, C("navy", 0) if x in (15, 16) else C("cream", 0))

            # Bottom 2 rows: thick indigo leather binding visible in 3/4 front view
            cv.put(x, by, C("navy", 0))
            if x < 15:
                cv.put(x, by - 1, C("navy", 4) if x < 11 else C("navy", 3))
            elif x in (15, 16):
                cv.put(x, by - 1, C("navy", 2))
            else:
                cv.put(x, by - 1, C("navy", 3) if x < 21 else C("navy", 2))

            # Next 2 rows up (by - 3, by - 2): thick page-block fore-edge striations
            if x in (15, 16):
                cv.put(x, by - 2, C("navy", 3))
                cv.put(x, by - 3, C("cream", 1))
            elif x < 15:
                cv.put(x, by - 2, C("cream", 2))
                cv.put(x, by - 3, C("cream", 4))
            else:
                cv.put(x, by - 2, C("cream", 1))
                cv.put(x, by - 3, C("cream", 3))

            # Upper open page surface (ty + 1 .. by - 4)
            for y in range(ty + 1, by - 3):
                if x == 15:
                    col = C("cream", 2)
                elif x == 16:
                    col = C("cream", 1)
                elif x < 15:
                    if x <= 11 and y <= ty + 3:
                        col = C("cream", 6)
                    elif x == 14:
                        col = C("cream", 4)
                    else:
                        col = C("cream", 5)
                else:
                    if x == 17:
                        col = C("cream", 3)
                    elif 19 <= x <= 22 and y <= ty + 2:
                        col = C("cream", 5)
                    elif x == 25:
                        col = C("cream", 3)
                    else:
                        col = C("cream", 4)
                cv.put(x, y, col)

    # Indigo & gold illuminated headers and calligraphic text lines on the open pages
    # Left page illumination
    cv.hline(8, 12, 5, C("navy", 3))
    cv.put(10, 5, C("yellow", 5))
    cv.put(9, 6, C("navy", 4))
    cv.put(10, 6, C("yellow", 4))
    cv.put(11, 6, C("navy", 4))
    for lx in (8, 9, 11, 12, 13):
        cv.put(lx, 8, C("cream", 2))
    for lx in (8, 10, 11, 13):
        cv.put(lx, 10, C("cream", 2))
    cv.put(13, 8, C("navy", 3))

    # Right page illumination
    cv.hline(19, 23, 5, C("navy", 2))
    cv.put(21, 5, C("yellow", 4))
    cv.put(20, 6, C("navy", 3))
    cv.put(21, 6, C("yellow", 3))
    cv.put(22, 6, C("navy", 3))
    for rx in (18, 19, 20, 22, 23):
        cv.put(rx, 8, C("cream", 2))
    for rx in (18, 20, 21, 23):
        cv.put(rx, 10, C("cream", 2))
    cv.put(18, 8, C("red", 3))

    # Golden ribbon bookmark spilling slightly down the spine notch
    cv.put(15, 15, C("yellow", 3))
    cv.put(15, 16, C("yellow", 4))
    cv.put(15, 17, C("yellow", 5))
    cv.put(16, 17, C("yellow", 3))
    cv.put(15, 18, C("yellow", 2))

    # Front walnut crescent book-stop spurs cradling the lower front edge of the indigo book
    for sx, sy, col in [
        (6, 15, C("wood", 0)), (7, 14, C("wood", 0)), (8, 15, C("wood", 0)),
        (6, 16, C("wood", 0)), (7, 15, C("wood", 6)), (7, 16, C("wood", 4)), (8, 16, C("wood", 0)),
        (23, 15, C("wood", 0)), (24, 14, C("wood", 0)), (25, 15, C("wood", 0)),
        (23, 16, C("wood", 0)), (24, 15, C("wood", 5)), (24, 16, C("wood", 3)), (25, 16, C("wood", 0)),
    ]:
        cv.put(sx, sy, col)

    return cv.img


def draw_fan_drawer(cv, y_back, y_corner, arc_drop, front_h, x_back_l, x_back_r, x_front_l, x_front_r, spice_ramp, seed_offset):
    rng = random.Random(100 + seed_offset)
    cx = 15.5
    half_w = max(1.0, (x_front_r - x_front_l) / 2.0)

    rim_y_map = {}
    top_y_map = {}

    for x in range(x_front_l, x_front_r + 1):
        u = (x - cx) / half_w
        y_rim = int(round(y_corner + arc_drop * max(0.0, 1.0 - u * u)))
        rim_y_map[x] = y_rim

        if x < x_back_l:
            t = (x_back_l - x) / float(max(1, x_back_l - x_front_l))
            y_top = int(round(y_back + t * (y_corner - y_back)))
        elif x > x_back_r:
            t = (x - x_back_r) / float(max(1, x_front_r - x_back_r))
            y_top = int(round(y_back + t * (y_corner - y_back)))
        else:
            y_top = y_back
        top_y_map[x] = y_top

    # 1. Fill the broad fan-shaped spice wedge & flared diagonal wooden side rims
    peak_x = 13.0
    peak_y = y_back + (y_corner + arc_drop - y_back) * 0.48

    for x in range(x_front_l, x_front_r + 1):
        y_top = top_y_map[x]
        y_rim = rim_y_map[x]
        u = (x - cx) / half_w

        for y in range(y_top, y_rim):
            # Flared left & right radial wooden drawer side rails
            is_left_outer = (x == x_front_l) or (x < x_back_l and y == y_top)
            is_right_outer = (x == x_front_r) or (x > x_back_r and y == y_top)
            is_left_rail = (x == x_front_l + 1) or (x < x_back_l and y == y_top + 1)
            is_right_rail = (x == x_front_r - 1) or (x > x_back_r and y == y_top + 1)

            if is_left_outer or is_right_outer:
                cv.put(x, y, C("orange", 0))
            elif is_left_rail:
                cv.put(x, y, C("orange", 5) if y < y_rim - 1 else C("orange", 4))
            elif is_right_rail:
                cv.put(x, y, C("orange", 2) if y < y_rim - 1 else C("orange", 1))
            else:
                # Broad mounded spice wedge lit from top-left
                dx = (x - peak_x) / half_w
                dy = (y - peak_y) / max(1.0, float(y_rim - y_back))
                dist = math.sqrt(dx * dx * 1.3 + dy * dy * 1.5)
                slope_light = -0.55 * dx - 0.35 * dy

                if y <= y_back + 1:
                    # Overhang shadow cast by cabinet/upper drawer
                    s_idx = 1 if x < 18 else 0
                else:
                    val = 3.4 + slope_light * 2.2 - dist * 1.4 + (rng.random() - 0.5) * 0.55
                    s_idx = max(1, min(5, int(round(val))))
                cv.put(x, y, C(spice_ramp, s_idx))

    # Crisp diagonal crease where spice meets the curved front wooden lip
    for x in range(x_front_l + 2, x_front_r - 1):
        y_rim = rim_y_map[x]
        if y_rim - 1 > top_y_map[x] + 1:
            if x > 21:
                cv.put(x, y_rim - 1, C(spice_ramp, 1))

    # 2. Curved convex ochre drawer front board below y_rim
    for x in range(x_front_l, x_front_r + 1):
        y_rim = rim_y_map[x]
        y_bot = y_rim + front_h
        u = (x - cx) / half_w

        for y in range(y_rim, y_bot + 1):
            if x == x_front_l or x == x_front_r or y == y_bot:
                cv.put(x, y, C("orange", 0))
            elif y == y_rim:
                # Curved top bevel of the ochre drawer front
                if u < -0.15:
                    cv.put(x, y, C("orange", 5))
                elif u < 0.45:
                    cv.put(x, y, C("orange", 4))
                else:
                    cv.put(x, y, C("orange", 3))
            else:
                # Cylindrical top-left shaded ochre drawer front
                if u < -0.55:
                    col = C("orange", 3)
                elif u < -0.05:
                    col = C("orange", 4)
                elif u < 0.42:
                    col = C("orange", 3)
                elif u < 0.78:
                    col = C("orange", 2)
                else:
                    col = C("orange", 1)
                if y == y_bot - 1 and u > 0.25:
                    col = C("orange", 1)
                cv.put(x, y, col)

    # 3. Gleaming brass front pull centered on the curved drawer face
    py = rim_y_map[15] + 2
    # Shadow / mounting recess under brass pull
    cv.hline(13, 18, py + 1, C("yellow", 0))
    cv.put(12, py, C("orange", 1))
    cv.put(19, py, C("orange", 0))
    # Brass escutcheon studs & curved bail pull
    cv.put(13, py - 1, C("yellow", 3))
    cv.put(18, py - 1, C("yellow", 2))
    cv.put(13, py, C("yellow", 4))
    cv.put(14, py, C("yellow", 5))
    cv.put(15, py, C("yellow", 5))
    cv.put(16, py, C("yellow", 4))
    cv.put(17, py, C("yellow", 3))
    cv.put(18, py, C("yellow", 1))


def draw_caravan_spice_drawers():
    cv = PixelCanvas(32, 48)

    # 1. Ground contact shadows under squat cabinet side feet and lowest fan drawer
    cv.hline(3, 8, 37, C("pavement", 0))
    cv.hline(4, 7, 36, C("ink", 0))
    cv.hline(23, 28, 37, C("pavement", 0))
    cv.hline(24, 27, 36, C("ink", 0))

    for x in range(3, 29):
        u = (x - 15.5) / 13.5
        yb = int(round(38 + 3 * max(0.0, 1.0 - u * u))) + 4
        cv.put(x, yb + 1, C("ink", 0) if 7 <= x <= 24 else C("pavement", 0))
        if 6 <= x <= 25:
            cv.put(x, yb + 2, C("pavement", 0))

    # 2. Squat Ochre Cabinet Carcass (x: 3..28, y: 2..36) + side caravan rings
    # Squat corner feet (y: 33..36)
    for y in range(33, 37):
        # Left foot
        for x in range(3, 8):
            if x == 3 or x == 7 or y == 36:
                cv.put(x, y, C("orange", 0))
            elif x == 4:
                cv.put(x, y, C("orange", 4))
            else:
                cv.put(x, y, C("orange", 2))
        # Right foot
        for x in range(24, 29):
            if x == 24 or x == 28 or y == 36:
                cv.put(x, y, C("orange", 0))
            elif x == 25:
                cv.put(x, y, C("orange", 2))
            else:
                cv.put(x, y, C("orange", 1))

    # Side cabinet walls & dark interior bay (y: 12..34)
    cv.rect(3, 12, 28, 34, fill=C("orange", 0))
    for y in range(13, 34):
        # Left ochre cabinet cheek
        cv.put(3, y, C("orange", 0))
        cv.put(4, y, C("orange", 4))
        cv.put(5, y, C("orange", 3))
        cv.put(6, y, C("orange", 1))
        # Right ochre cabinet cheek
        cv.put(25, y, C("orange", 1))
        cv.put(26, y, C("orange", 2))
        cv.put(27, y, C("orange", 1))
        cv.put(28, y, C("orange", 0))

    # Caravan brass side carrying rings (x: 1..2 and x: 29..30)
    for y in range(18, 23):
        cv.put(2, y, C("yellow", 0))
        cv.put(29, y, C("yellow", 0))
    cv.put(2, 18, C("yellow", 4))
    cv.put(1, 19, C("yellow", 0))
    cv.put(1, 20, C("yellow", 5))
    cv.put(1, 21, C("yellow", 3))
    cv.put(1, 22, C("yellow", 0))
    cv.put(2, 21, C("yellow", 4))

    cv.put(29, 18, C("yellow", 2))
    cv.put(30, 19, C("yellow", 0))
    cv.put(30, 20, C("yellow", 3))
    cv.put(30, 21, C("yellow", 1))
    cv.put(30, 22, C("yellow", 0))
    cv.put(29, 21, C("yellow", 2))

    # 3. Three cascading fan-shaped spice drawers (painter's order: bottom -> middle -> top)
    # Bottom fan drawer: broad BROWN spice wedge (roasted cumin/clove/cinnamon)
    draw_fan_drawer(
        cv,
        y_back=31, y_corner=38, arc_drop=3, front_h=4,
        x_back_l=6, x_back_r=25, x_front_l=2, x_front_r=29,
        spice_ramp="wood", seed_offset=3,
    )

    # Middle fan drawer: broad YELLOW spice wedge (turmeric/saffron)
    draw_fan_drawer(
        cv,
        y_back=20, y_corner=27, arc_drop=3, front_h=4,
        x_back_l=7, x_back_r=24, x_front_l=4, x_front_r=27,
        spice_ramp="yellow", seed_offset=2,
    )

    # Top fan drawer: broad RED spice wedge (sumac/paprika/chili)
    draw_fan_drawer(
        cv,
        y_back=12, y_corner=17, arc_drop=2, front_h=4,
        x_back_l=8, x_back_r=23, x_front_l=5, x_front_r=26,
        spice_ramp="red", seed_offset=1,
    )

    # 4. Squat Ochre Cabinet 3/4 Top Plane & Overhanging Front Cornice (y: 2..13)
    cv.hline(5, 26, 2, C("orange", 0))
    for y in range(3, 12):
        x1 = 4 if y == 3 else 3
        x2 = 27 if y == 3 else 28
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2:
                cv.put(x, y, C("orange", 0))
            elif y == 3:
                cv.put(x, y, C("orange", 5) if x < 21 else C("orange", 4))
            elif x == x1 + 1:
                cv.put(x, y, C("orange", 5))
            elif x == x2 - 1:
                cv.put(x, y, C("orange", 2))
            else:
                cv.put(x, y, C("orange", 4) if x < 18 else C("orange", 3))

    # Top plank seam & inlaid caravan diamond motif on the 3/4 lid
    cv.hline(5, 26, 7, C("orange", 2))
    cv.hline(5, 20, 8, C("orange", 5))
    # Subtle brass inlay lozenge in center of cabinet top
    for bx, by, bcol in [
        (15, 5, C("yellow", 4)), (16, 5, C("yellow", 3)),
        (14, 6, C("yellow", 5)), (15, 6, C("orange", 3)), (16, 6, C("orange", 2)), (17, 6, C("yellow", 2)),
        (15, 7, C("yellow", 3)), (16, 7, C("yellow", 2)),
    ]:
        cv.put(bx, by, bcol)

    # Brass caravan corner brackets on the cabinet top plane
    corners = [
        [(4, 3, 5), (5, 3, 4), (4, 4, 4)],
        [(27, 3, 2), (26, 3, 3), (27, 4, 2)],
        [(4, 11, 5), (5, 11, 4), (4, 10, 4)],
        [(27, 11, 2), (26, 11, 3), (27, 10, 1)],
    ]
    for grp in corners:
        for bx, by, bi in grp:
            cv.put(bx, by, C("yellow", bi))

    # Front overhanging cornice lip of cabinet top (y = 12..13)
    cv.put(3, 12, C("orange", 0))
    cv.hline(4, 18, 12, C("orange", 5))
    cv.hline(19, 27, 12, C("orange", 4))
    cv.put(28, 12, C("orange", 0))

    cv.put(3, 13, C("orange", 0))
    cv.hline(4, 6, 13, C("orange", 2))
    cv.hline(7, 24, 13, C("orange", 0))
    cv.hline(25, 27, 13, C("orange", 1))
    cv.put(28, 13, C("orange", 0))

    return cv.img


def draw_sunshade_bonnet():
    cv = PixelCanvas(32, 16)

    # 1. Soft opaque contact shadow under broad brim and spilling neck cloth
    cv.hline(4, 15, 13, C("soil", 0))
    cv.hline(6, 14, 14, C("soil", 0))
    cv.hline(16, 28, 14, C("ink", 0))
    cv.hline(19, 26, 15, C("pavement", 0))
    cv.hline(26, 29, 13, C("ink", 0))

    # 2. Spilling Indigo Neck Cloth (drawn beneath the split rear brim so it shows through the V-notch)
    cloth_rows = {
        5: (19, 24),
        6: (17, 27),
        7: (16, 29),
        8: (16, 30),
        9: (16, 30),
        10: (15, 30),
        11: (15, 29),
        12: (15, 28),
        13: (16, 26),
        14: (18, 24),
    }
    for y, (x1, x2) in cloth_rows.items():
        for x in range(x1, x2 + 1):
            cv.put(x, y, C("navy", 3))

    # Shade 3 rippling radial fabric folds & deep shadow under overhanging split straw brim
    for y, (x1, x2) in cloth_rows.items():
        for x in range(x1, x2 + 1):
            # Cast shadow directly beneath straw brim & inside V-split throat
            if x <= 21 and y <= 11:
                col = C("navy", 1) if x <= 19 or y == 7 else C("navy", 2)
            else:
                # Radial ripple waves fanning out to the right/lower-right
                wave = (y - 6) * 1.4 - (x - 22) * 0.35
                phase = wave % 3.0
                if phase < 1.0:
                    col = C("navy", 4)
                elif phase < 2.0:
                    col = C("navy", 3)
                else:
                    col = C("navy", 2)
            if y >= 13:
                col = C("navy", 2)
            cv.put(x, y, col)

    # Sunlit highlights on top ridges of the spilling indigo folds
    for hx, hy in [(25, 6), (26, 7), (27, 7), (24, 9), (25, 9), (26, 9), (27, 10), (20, 12), (21, 12), (22, 12)]:
        cv.put(hx, hy, C("navy", 4))
    for hx, hy in [(25, 7), (24, 9), (25, 9), (21, 12)]:
        cv.put(hx, hy, C("navy", 5))
    # Deep fold troughs
    for tx, ty in [(22, 8), (23, 8), (24, 8), (25, 8), (22, 11), (23, 11), (24, 11), (25, 11)]:
        cv.put(tx, ty, C("navy", 1))

    # Outline indigo neck cloth with navy[0]
    cloth_pixels = {(x, y) for y, (x1, x2) in cloth_rows.items() for x in range(x1, x2 + 1)}
    for x, y in cloth_pixels:
        if (
            (x - 1, y) not in cloth_pixels
            or (x + 1, y) not in cloth_pixels
            or (x, y - 1) not in cloth_pixels
            or (x, y + 1) not in cloth_pixels
        ):
            cv.put(x, y, C("navy", 0))

    # 3. Broad Palm-Straw Brim with unmistakable V-shaped Split Rear Brim (right side)
    # Left side (x = 1..11) is the sweeping broad front visor; right side (x = 17..24) splits into two lobes
    brim_rows = {
        3: [(8, 21)],
        4: [(5, 23)],
        5: [(3, 24)],      # upper rear brim lobe extends to x = 24
        6: [(2, 23)],      # bottom edge of upper rear lobe
        7: [(1, 18)],      # V-split cuts inward! (x = 19..24 exposes indigo cloth)
        8: [(1, 16)],      # V-split apex right behind crown! (x = 17..24 exposes indigo cloth)
        9: [(1, 20)],      # lower rear brim lobe flares back out
        10: [(2, 23)],     # lower rear brim lobe tip reaches x = 23
        11: [(3, 22)],     # broad front sweep + lower rear lobe
        12: [(5, 19)],     # thick woven front straw rim overlapping cloth below
        13: [(8, 14)],     # foremost curved brim lip
    }

    brim_pixels = set()
    for y, segs in brim_rows.items():
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                brim_pixels.add((x, y))

    for x, y in brim_pixels:
        # Woven palm-straw shading with top-left sunlight
        checker = (x + y) % 2
        if x <= 8 and y <= 9:
            col = C("straw", 5) if (checker == 0 and x <= 6 and y <= 8) else C("straw", 4)
        elif y <= 6 and x <= 20:
            col = C("straw", 4) if checker == 0 else C("straw", 3)
        elif x >= 17 and y >= 9:
            # Lower split rear lobe slightly shaded
            col = C("straw", 3) if checker == 0 else C("straw", 2)
        else:
            col = C("straw", 3) if (checker == 0 and y <= 10) else C("straw", 2)

        # 3/4 front brim thickness shading just inside the bottom outline
        if (x, y + 1) not in brim_pixels or (x, y + 2) not in brim_pixels and y >= 11:
            col = C("straw", 2) if x < 10 else C("straw", 1)

        cv.put(x, y, col)

    # Crisp straw[0] outline around the entire palm-straw brim INCLUDING the split V-notch edges
    for x, y in brim_pixels:
        if (
            (x - 1, y) not in brim_pixels
            or (x + 1, y) not in brim_pixels
            or (x, y - 1) not in brim_pixels
            or (x, y + 1) not in brim_pixels
        ):
            cv.put(x, y, C("straw", 0))

    # Contact crease shadow on brim around the crown base
    for cx_b in range(7, 16):
        cv.put(cx_b, 9, C("straw", 1) if cx_b >= 11 else C("straw", 2))

    # 4. Crown-Up Rounded Palm-Straw Dome + Indigo Hatband (x: 7..17, y: 1..8)
    crown_rows = {
        1: (10, 14),
        2: (8, 16),
        3: (7, 16),
        4: (7, 17),
        5: (7, 17),
        6: (7, 17),
        7: (7, 16),
        8: (9, 15),
    }
    crown_pixels = {(x, y) for y, (x1, x2) in crown_rows.items() for x in range(x1, x2 + 1)}

    for x, y in crown_pixels:
        checker = (x + y) % 2
        if y == 1 or (x == crown_rows[y][0] and y <= 6) or (x == crown_rows[y][1] and y <= 6):
            cv.put(x, y, C("straw", 0))
        elif y <= 5:
            # Rounded 3D dome lit from top-left
            if x <= 11 and y <= 3:
                col = C("straw", 5) if (checker == 0 or (x <= 10 and y == 2)) else C("straw", 4)
            elif x <= 12:
                col = C("straw", 4) if checker == 0 else C("straw", 3)
            elif x <= 14:
                col = C("straw", 3) if y <= 3 else C("straw", 2)
            else:
                col = C("straw", 2) if y <= 3 else C("straw", 1)
            cv.put(x, y, col)
        elif y == 6:
            # Transition into indigo hatband wrapping around the crown base
            if x in (8, 15, 16):
                cv.put(x, y, C("navy", 3) if x == 8 else C("navy", 1))
            else:
                cv.put(x, y, C("straw", 3) if x <= 11 else C("straw", 2))
        elif y == 7:
            # Indigo cloth band cinching the crown and tying into the split rear
            if x == 7 or x == 16:
                cv.put(x, y, C("navy", 0))
            elif x <= 10:
                cv.put(x, y, C("navy", 4))
            elif x <= 13:
                cv.put(x, y, C("navy", 3))
            else:
                cv.put(x, y, C("navy", 2))
        elif y == 8:
            # Front curve of the indigo crown band
            if x == 9 or x == 15:
                cv.put(x, y, C("navy", 0))
            elif x <= 11:
                cv.put(x, y, C("navy", 3))
            else:
                cv.put(x, y, C("navy", 2))

    # Top-left bright straw glint on crown dome
    cv.put(9, 2, C("straw", 5))
    cv.put(10, 2, C("straw", 5))
    cv.put(9, 3, C("straw", 5))

    return cv.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-desert-crescent-bookstand", (32, 32), draw_crescent_bookstand()),
        ("fa-desert-caravan-spice-drawers", (32, 48), draw_caravan_spice_drawers()),
        ("fa-desert-sunshade-bonnet", (32, 16), draw_sunshade_bonnet()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()