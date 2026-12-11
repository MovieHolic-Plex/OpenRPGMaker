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

TRANSPARENT = (0, 0, 0, 0)


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for cols in PAL.values() for c in cols}


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.pix = self.img.load()

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.pix[x, y]
        return TRANSPARENT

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


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Pixel {idx} has non-binary alpha {a}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"Pixel {idx} RGB {(r, g, b)} not in locked palette")


def draw_slate_board_fanned(c, y_top, y_bot, base_x0, base_x1, lean_dir, lean_rate, side_lit):
    """Draw a thick 3/4-view slate board with 45-deg clipped corners and top thickness plane."""
    sl = PAL["kawara"]
    for y in range(y_top, y_bot + 1):
        dy = y - y_top
        shift = (dy // lean_rate) * lean_dir
        x0 = base_x0 + shift
        x1 = base_x1 + shift
        if dy == 0:
            rx0, rx1 = x0 + 2, x1 - 2
        elif dy == 1:
            rx0, rx1 = x0 + 1, x1 - 1
        else:
            rx0, rx1 = x0, x1

        for x in range(rx0, rx1 + 1):
            if dy == 0 or x == rx0 or x == rx1:
                c.set(x, y, sl[0])
            elif dy == 1:
                # Upper row of 3/4 top thickness plane
                c.set(x, y, sl[6] if (side_lit >= 0 and x < (rx0 + rx1) // 2 + 1) else sl[5])
            elif dy == 2:
                # Lower row of 3/4 top thickness plane
                c.set(x, y, sl[5] if side_lit >= 0 else sl[4])
            elif dy == 3:
                # Front-top crisp bevel transition
                c.set(x, y, sl[6] if (side_lit >= 0 and x <= (rx0 + rx1) // 2) else sl[4])
            else:
                # Front slate writing surface + side bevels
                if x == rx0 + 1:
                    c.set(x, y, sl[5] if side_lit >= 0 else sl[3])
                elif x == rx1 - 1:
                    c.set(x, y, sl[2] if side_lit <= 0 else sl[3])
                else:
                    if side_lit > 0:
                        base_col = sl[4] if dy < 10 else sl[3]
                    elif side_lit == 0:
                        base_col = sl[4] if (x - rx0) <= (rx1 - rx0) // 2 else sl[3]
                    else:
                        base_col = sl[3] if dy < 9 else sl[2]
                    c.set(x, y, base_col)

        # Etched chalk/slate record lines on front face
        if dy in (6, 9, 12, 15) and (rx1 - rx0) >= 6 and y < y_bot - 1:
            lx0 = rx0 + 2
            lx1 = rx1 - 2
            line_hi = sl[6] if side_lit >= 0 else sl[5]
            line_lo = sl[2] if side_lit >= 0 else sl[1]
            for lx in range(lx0, lx1 + 1):
                if (lx + dy) % 4 != 0:
                    c.set(lx, y, line_hi if dy == 6 else sl[5] if side_lit >= 0 else sl[4])
                    if y + 1 < y_bot:
                        c.set(lx, y + 1, line_lo)


def build_slate_record_rack():
    """32x32: Five thick slate writing boards stand in a fan inside a squat brass rack,
    with their clipped corners rising above a heavy riveted front foot."""
    c = SpriteCanvas(32, 32)
    br = PAL["yellow"]
    dk = PAL["kuro"]
    sh = PAL["asphalt"]

    # 1. Soft opaque contact shadow under base and flared feet
    c.hline(3, 28, 28, sh[1])
    c.hline(5, 26, 28, dk[0])
    c.hline(2, 29, 29, sh[1])
    c.hline(4, 27, 29, dk[0])
    c.hline(2, 8, 30, sh[1])
    c.hline(3, 7, 30, dk[0])
    c.hline(23, 29, 30, sh[1])
    c.hline(24, 28, 30, dk[0])
    c.hline(9, 22, 30, sh[1])

    # 2. Squat brass rack back rail & open interior trough
    c.hline(4, 27, 13, br[0])
    c.hline(4, 16, 14, br[3])
    c.hline(17, 27, 14, br[2])
    c.rect(4, 15, 27, 19, dk[0])

    # Left squat brass side post (3/4 top cap + front cheek)
    c.hline(2, 5, 14, br[0])
    for y in (15, 16):
        c.set(1, y, br[0])
        c.hline(2, 4, y, br[4])
        c.set(5, y, br[0])
    c.set(2, 15, br[5])
    c.set(1, 17, br[0])
    c.hline(2, 4, 17, br[3])
    c.set(5, 17, br[0])
    for y in range(18, 21):
        c.set(1, y, br[0])
        c.set(2, y, br[3])
        c.set(3, y, br[2])
        c.set(4, y, br[2])
        c.set(5, y, br[0])

    # Right squat brass side post (3/4 top cap + front cheek)
    c.hline(26, 29, 14, br[0])
    for y in (15, 16):
        c.set(26, y, br[0])
        c.hline(27, 29, y, br[3])
        c.set(30, y, br[0])
    c.set(27, 15, br[4])
    c.set(26, 17, br[0])
    c.hline(27, 29, 17, br[2])
    c.set(30, 17, br[0])
    for y in range(18, 21):
        c.set(26, y, br[0])
        c.set(27, y, br[2])
        c.set(28, y, br[1])
        c.set(29, y, br[1])
        c.set(30, y, br[0])

    # 3. Five thick slate writing boards standing in a symmetric fan
    # Outer pair (#1 far-left, #5 far-right)
    draw_slate_board_fanned(c, y_top=7, y_bot=19, base_x0=1, base_x1=8, lean_dir=1, lean_rate=4, side_lit=1)
    draw_slate_board_fanned(c, y_top=7, y_bot=19, base_x0=23, base_x1=30, lean_dir=-1, lean_rate=4, side_lit=-1)

    # Mid pair (#2 mid-left, #4 mid-right)
    draw_slate_board_fanned(c, y_top=4, y_bot=19, base_x0=6, base_x1=13, lean_dir=1, lean_rate=6, side_lit=1)
    draw_slate_board_fanned(c, y_top=4, y_bot=19, base_x0=18, base_x1=25, lean_dir=-1, lean_rate=6, side_lit=-1)

    # Center proud board (#3 upright)
    draw_slate_board_fanned(c, y_top=2, y_bot=19, base_x0=11, base_x1=20, lean_dir=0, lean_rate=99, side_lit=0)

    # Brass rack slot-divider teeth gripping between the 5 boards
    for dx, hi in ((7, br[4]), (11, br[4]), (20, br[3]), (24, br[3])):
        c.set(dx, 17, br[0])
        c.set(dx, 18, hi)
        c.set(dx, 19, br[2])

    # 4. Heavy riveted brass front foot (3/4 top ledge + thick front apron + flared feet)
    # Dark inner slot seam where boards enter the rack base
    c.hline(2, 29, 19, br[0])

    # 3/4 Top plane of the heavy front foot (y=20..21)
    c.set(1, 20, br[0])
    c.hline(2, 11, 20, br[4])
    c.hline(12, 21, 20, br[3])
    c.hline(22, 29, 20, br[2])
    c.set(30, 20, br[0])

    c.set(1, 21, br[0])
    c.hline(2, 10, 21, br[5])
    c.hline(11, 20, 21, br[4])
    c.hline(21, 29, 21, br[3])
    c.set(30, 21, br[0])

    # Vertical front face of heavy riveted front foot (y=22..27, corner feet protruding to y=28)
    for y in range(22, 28):
        c.set(1, y, br[0])
        c.set(30, y, br[0])
        for x in range(2, 30):
            if y == 22:
                col = br[3] if x < 19 else br[2]
            elif y in (23, 24):
                col = br[3] if x < 8 else (br[2] if x < 22 else br[1])
            elif y == 25:
                col = br[2] if x < 14 else br[1]
            else:
                col = br[1]
            c.set(x, y, col)

    # Stepped flared corner feet (x=1..7 and x=24..30 step down to y=28; center arch outline at y=27)
    c.hline(8, 23, 27, br[0])
    c.vline(7, 25, 27, br[0])
    c.vline(24, 25, 27, br[0])
    # Left flared foot lower face & outline
    c.set(1, 27, br[0])
    c.hline(2, 6, 26, br[3])
    c.hline(2, 6, 27, br[2])
    c.hline(1, 7, 28, br[0])
    # Right flared foot lower face & outline
    c.hline(25, 29, 26, br[2])
    c.hline(25, 29, 27, br[1])
    c.hline(24, 30, 28, br[0])

    # Heavy brass rivets across the front foot and flared corner blocks
    for rx, ry, bright in ((4, 24, True), (9, 23, True), (13, 23, True), (18, 23, True), (22, 23, False), (27, 24, False)):
        c.set(rx, ry, br[5] if bright else br[4])
        c.set(rx + 1, ry, br[3] if bright else br[2])
        c.set(rx, ry + 1, br[1] if bright else br[0])
        c.set(rx + 1, ry + 1, br[0])

    return c.img


def draw_flanged_wheel(c, cx, cy, radius, flange_side, foreground=True):
    """Draw a flanged iron rail wheel tucked under the cart."""
    st = PAL["steel"]
    # Flange rim protrudes 1px wider on the inner rail side
    fx_off = flange_side
    r_flange = radius + 0.6
    for y in range(cy - radius - 1, cy + radius + 2):
        for x in range(cx - radius - 2, cx + radius + 3):
            dx_f = x - (cx + fx_off)
            dy_f = y - cy
            dist_f = math.hypot(dx_f, dy_f)
            if dist_f <= r_flange:
                if dist_f >= r_flange - 0.95:
                    c.set(x, y, st[0])
                else:
                    c.set(x, y, st[4] if (foreground and dy_f <= 0) else (st[3] if foreground else st[2]))

    # Main wheel tread & recessed center web
    for y in range(cy - radius, cy + radius + 1):
        for x in range(cx - radius, cx + radius + 1):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist <= radius + 0.25:
                if dist >= radius - 0.85:
                    c.set(x, y, st[0])
                elif dist >= radius - 1.85:
                    if foreground:
                        col = st[5] if (dx <= 0 and dy <= 0) else (st[3] if dy <= 1 else st[2])
                    else:
                        col = st[3] if (dx <= 0 and dy <= 0) else st[2]
                    c.set(x, y, col)
                else:
                    c.set(x, y, st[1])

    # Center axle bolt
    c.set(cx, cy, st[5] if foreground else st[3])
    if foreground:
        c.set(cx + 1, cy + 1, st[0])


def draw_copper_soup_pot(c, x0):
    """Draw a lidded copper soup pot (width 12px: x0..x0+11) with two square loop handles
    rising over the rim (left handle x0-4..x0, right handle x0+11..x0+15)."""
    cp = PAL["orange"]

    # 1. Square loop handle on LEFT (x0-4 .. x0, y=2..10) with open 1x3 hole at x0-1, y=5..7
    hx = x0 - 4
    c.hline(hx + 1, hx + 4, 2, cp[0])
    c.set(hx, 3, cp[0])
    c.set(hx + 1, 3, cp[5])
    c.set(hx + 2, 3, cp[4])
    c.set(hx + 3, 3, cp[4])
    c.set(hx + 4, 3, cp[0])

    c.set(hx, 4, cp[0])
    c.set(hx + 1, 4, cp[4])
    c.set(hx + 2, 4, cp[0])
    c.set(hx + 3, 4, cp[0])
    c.set(hx + 4, 4, cp[0])

    for y in (5, 6, 7):
        c.set(hx, y, cp[0])
        c.set(hx + 1, y, cp[4] if y < 7 else cp[3])
        c.set(hx + 2, y, cp[0])
        c.set(hx + 3, y, TRANSPARENT)  # Genuine open hole inside square loop
        c.set(hx + 4, y, cp[0])

    c.set(hx, 8, cp[0])
    c.set(hx + 1, 8, cp[3])
    c.set(hx + 2, 8, cp[0])
    c.set(hx + 3, 8, cp[0])
    c.set(hx + 4, 8, cp[0])

    c.set(hx, 9, cp[0])
    c.set(hx + 1, 9, cp[3])
    c.set(hx + 2, 9, cp[3])
    c.set(hx + 3, 9, cp[2])
    c.hline(hx + 1, hx + 3, 10, cp[0])

    # 2. Square loop handle on RIGHT (x0+11 .. x0+15, y=2..10) with open 1x3 hole at x0+12, y=5..7
    rx = x0 + 11
    c.hline(rx, rx + 3, 2, cp[0])
    c.set(rx, 3, cp[0])
    c.set(rx + 1, 3, cp[4])
    c.set(rx + 2, 3, cp[4])
    c.set(rx + 3, 3, cp[3])
    c.set(rx + 4, 3, cp[0])

    c.set(rx, 4, cp[0])
    c.set(rx + 1, 4, cp[0])
    c.set(rx + 2, 4, cp[0])
    c.set(rx + 3, 4, cp[3])
    c.set(rx + 4, 4, cp[0])

    for y in (5, 6, 7):
        c.set(rx, y, cp[0])
        c.set(rx + 1, y, TRANSPARENT)  # Genuine open hole inside square loop
        c.set(rx + 2, y, cp[0])
        c.set(rx + 3, y, cp[3] if y == 5 else cp[2])
        c.set(rx + 4, y, cp[0])

    c.set(rx, 8, cp[0])
    c.set(rx + 1, 8, cp[0])
    c.set(rx + 2, 8, cp[0])
    c.set(rx + 3, 8, cp[2])
    c.set(rx + 4, 8, cp[0])

    c.set(rx + 1, 9, cp[2])
    c.set(rx + 2, 9, cp[2])
    c.set(rx + 3, 9, cp[1])
    c.set(rx + 4, 9, cp[0])
    c.hline(rx + 1, rx + 3, 10, cp[0])

    # 3. Cylindrical copper pot belly nestled into the iron cart well (y=8..17)
    cyl_ramp = [cp[0], cp[2], cp[4], cp[5], cp[4], cp[3], cp[3], cp[2], cp[1], cp[1], cp[2], cp[0]]
    for y in range(8, 18):
        for dx in range(12):
            if y == 17 and dx in (0, 1, 10, 11):
                if dx in (1, 10):
                    c.set(x0 + dx, y, cp[0])
                continue
            col = cyl_ramp[dx]
            if dx == 3 and y > 13:
                col = cp[4]
            if y == 16 and dx in (1, 10):
                col = cp[1]
            c.set(x0 + dx, y, col)
    c.hline(x0 + 2, x0 + 9, 17, cp[0])

    # 4. Thick rolled copper pot rim & 3/4 elliptical domed lid (y=5..11)
    # Back rim outline
    c.hline(x0 + 2, x0 + 9, 5, cp[0])
    c.set(x0 + 1, 6, cp[0])
    c.set(x0 + 10, 6, cp[0])

    # Lid 3/4 dome fill (y=6..9)
    for y in range(6, 10):
        lx0 = x0 + (2 if y in (6, 9) else 1)
        lx1 = x0 + (9 if y in (6, 9) else 10)
        for x in range(lx0, lx1 + 1):
            dx = x - x0
            if dx <= 4 and y <= 7:
                col = cp[5] if (dx in (3, 4) and y == 6) else cp[4]
            elif dx <= 7 and y <= 8:
                col = cp[3]
            else:
                col = cp[2]
            c.set(x, y, col)

    # Lid seam & front rolled copper lip (y=9..11)
    c.set(x0 + 1, 9, cp[1])
    c.set(x0 + 10, 9, cp[0])
    c.hline(x0 + 2, x0 + 9, 9, cp[1])

    # Bright front rolled rim collar at y=10, dark under-collar shadow at y=11
    rim_cols = [cp[0], cp[3], cp[4], cp[5], cp[5], cp[4], cp[3], cp[3], cp[2], cp[2], cp[1], cp[0]]
    for dx in range(12):
        if dx in (0, 11):
            c.set(x0 + dx, 10, cp[0])
        else:
            c.set(x0 + dx, 10, rim_cols[dx])
    c.hline(x0 + 2, x0 + 5, 11, cp[1])
    c.hline(x0 + 6, x0 + 9, 11, cp[0])

    # 5. Center top lid loop handle (x0+4..x0+7, y=3..6)
    c.hline(x0 + 4, x0 + 7, 3, cp[0])
    c.set(x0 + 4, 4, cp[0])
    c.set(x0 + 5, 4, cp[5])
    c.set(x0 + 6, 4, cp[4])
    c.set(x0 + 7, 4, cp[0])
    c.set(x0 + 4, 5, cp[1])
    c.set(x0 + 5, 5, cp[0])
    c.set(x0 + 6, 5, cp[0])
    c.set(x0 + 7, 5, cp[0])


def build_rail_lunch_cart():
    """48x32: Two lidded copper soup pots sit side by side in a low iron cart,
    their square loop handles rising over the rim and four flanged wheels tucked underneath."""
    c = SpriteCanvas(48, 32)
    st = PAL["steel"]
    dk = PAL["kuro"]
    sh = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the cart and four rail wheels
    c.hline(6, 41, 28, sh[1])
    c.hline(9, 38, 28, dk[0])
    c.hline(5, 42, 29, sh[1])
    c.hline(7, 40, 29, dk[0])
    c.hline(7, 13, 30, sh[1])
    c.hline(8, 12, 30, dk[0])
    c.hline(34, 40, 30, sh[1])
    c.hline(35, 39, 30, dk[0])

    # 2. Rear pair of flanged wheels tucked underneath in depth (y=21..27)
    draw_flanged_wheel(c, cx=17, cy=24, radius=3, flange_side=1, foreground=False)
    draw_flanged_wheel(c, cx=30, cy=24, radius=3, flange_side=-1, foreground=False)

    # Rear iron axle bar tucked under chassis
    c.hline(19, 28, 25, st[0])
    c.hline(20, 27, 24, st[1])

    # 3. Low iron cart body (3/4 top deck + recessed pot cradle + low riveted front apron)
    # Side coupling bumpers / rail buffers
    for bx, top_c, mid_c in ((1, st[4], st[2]), (45, st[3], st[1])):
        c.hline(bx, bx + 1, 16, st[0])
        c.hline(bx, bx + 1, 17, top_c)
        c.hline(bx, bx + 1, 18, mid_c)
        c.hline(bx, bx + 1, 19, st[1])
        c.hline(bx, bx + 1, 20, st[0])
    c.vline(0, 17, 19, st[0])
    c.vline(47, 17, 19, st[0])

    # Cart 3/4 top plane (x=2..45, y=12..18)
    c.hline(3, 44, 12, st[0])
    c.set(2, 13, st[0])
    c.hline(3, 24, 13, st[4])
    c.hline(25, 44, 13, st[3])
    c.set(45, 13, st[0])

    for y in range(14, 18):
        c.set(2, y, st[0])
        c.set(45, y, st[0])
        # Left & right thick iron end decks
        c.hline(3, 5, y, st[4] if y < 16 else st[3])
        c.set(6, y, st[1])
        c.set(41, y, st[2])
        c.hline(42, 44, y, st[3] if y < 16 else st[2])
        # Dark recessed interior pot bays
        c.hline(7, 22, y, dk[0] if y < 17 else st[0])
        c.hline(25, 40, y, dk[0] if y < 17 else st[0])
        # Central forged iron crossbar divider between the two pots
        c.set(23, y, st[4] if y < 16 else st[3])
        c.set(24, y, st[2])

    # Front top bevel lip of the low iron cart (y=18)
    c.set(2, 18, st[0])
    c.hline(3, 16, 18, st[5])
    c.hline(17, 32, 18, st[4])
    c.hline(33, 44, 18, st[3])
    c.set(45, 18, st[0])

    # Low riveted iron front apron (y=19..24)
    for y in range(19, 24):
        c.set(2, y, st[0])
        c.set(45, y, st[0])
        for x in range(3, 45):
            if y == 19:
                col = st[3] if x < 26 else st[2]
            elif y == 20:
                col = st[2] if x < 30 else st[1]
            elif y == 21:
                col = st[1]
            elif y == 22:
                col = st[3] if x < 22 else st[2]
            else:
                col = st[1]
            c.set(x, y, col)
    c.hline(3, 44, 24, st[0])

    # Forged iron rivets along cart front plate
    for rx in (5, 13, 21, 26, 34, 42):
        c.set(rx, 20, st[5] if rx < 30 else st[4])
        c.set(rx, 21, st[0])

    # 4. Foreground pair of flanged wheels tucked under front wheel brackets (y=23..29)
    draw_flanged_wheel(c, cx=10, cy=26, radius=3, flange_side=1, foreground=True)
    draw_flanged_wheel(c, cx=37, cy=26, radius=3, flange_side=-1, foreground=True)

    # Re-assert crisp cart bottom sill & wheel-arch overhang at y=23..24 so wheels tuck underneath
    c.hline(6, 14, 23, st[2])
    c.hline(6, 14, 24, st[0])
    c.hline(33, 41, 23, st[1])
    c.hline(33, 41, 24, st[0])

    # 5. Two lidded copper soup pots side by side with square loop handles rising over the rim
    draw_copper_soup_pot(c, x0=7)
    draw_copper_soup_pot(c, x0=29)

    return c.img


def draw_copper_block_leg(c, x0, x1, is_left):
    """Draw a heavy 3/4-view rectangular copper block leg with inner side plane and stepped plinth."""
    cp = PAL["orange"]
    y_top = 17
    y_bot = 29

    if is_left:
        # Front face x0..x1-2, corner ridge x1-2, 3/4 inner right face x1-1..x1
        for y in range(y_top, y_bot):
            c.set(x0, y, cp[0])
            for x in range(x0 + 1, x1 - 2):
                c.set(x, y, cp[4] if x == x0 + 1 else cp[3])
            c.set(x1 - 2, y, cp[4])
            c.set(x1 - 1, y, cp[1])
            c.set(x1, y, cp[0])

        # Recessed dwarven rectangular relief on front block face
        c.hline(x0 + 2, x1 - 4, 22, cp[1])
        c.hline(x0 + 2, x1 - 4, 25, cp[4])
        for y in (23, 24):
            c.set(x0 + 2, y, cp[1])
            c.hline(x0 + 3, x1 - 5, y, cp[2])
            c.set(x1 - 4, y, cp[4])

        # Stepped outer copper plinth base (y=27..29)
        c.set(x0 - 1, 27, cp[0])
        c.set(x0 - 1, 28, cp[0])
        c.hline(x0, x1 - 2, 27, cp[4])
        c.set(x0, 27, cp[5])
        c.hline(x0, x1 - 2, 28, cp[2])
        c.set(x1 - 1, 27, cp[2])
        c.set(x1 - 1, 28, cp[0])
        c.hline(x0 - 1, x1 - 2, 29, cp[0])
    else:
        # 3/4 inner left face x0..x0+1 (lit from top-left), ridge x0+2, front face x0+3..x1
        for y in range(y_top, y_bot):
            c.set(x0, y, cp[0])
            c.set(x0 + 1, y, cp[3])
            c.set(x0 + 2, y, cp[4])
            for x in range(x0 + 3, x1):
                c.set(x, y, cp[2] if x < x1 - 2 else cp[1])
            c.set(x1, y, cp[0])

        # Recessed dwarven rectangular relief on front block face
        c.hline(x0 + 4, x1 - 2, 22, cp[1])
        c.hline(x0 + 4, x1 - 2, 25, cp[3])
        for y in (23, 24):
            c.set(x0 + 4, y, cp[1])
            c.hline(x0 + 5, x1 - 3, y, cp[1])
            c.set(x1 - 2, y, cp[3])

        # Stepped outer copper plinth base (y=27..29)
        c.set(x1 + 1, 27, cp[0])
        c.set(x1 + 1, 28, cp[0])
        c.set(x0 + 1, 27, cp[3])
        c.set(x0 + 1, 28, cp[0])
        c.hline(x0 + 2, x1, 27, cp[3])
        c.set(x0 + 2, 27, cp[4])
        c.hline(x0 + 2, x1, 28, cp[1])
        c.hline(x0 + 2, x1 + 1, 29, cp[0])


def build_split_ring_desk():
    """48x32: A horseshoe-shaped slate desktop rests on two copper block legs,
    with a deep opening for the clerk and a thick brass band around the curved front."""
    c = SpriteCanvas(48, 32)
    sl = PAL["kawara"]
    br = PAL["yellow"]
    cp = PAL["orange"]
    dk = PAL["kuro"]
    sh = PAL["asphalt"]

    # 1. Ground contact shadow under the two copper block legs & soft arch shadow
    c.hline(4, 17, 29, sh[1])
    c.hline(5, 16, 29, dk[0])
    c.hline(5, 16, 30, sh[1])
    c.hline(6, 15, 30, dk[0])

    c.hline(30, 43, 29, sh[1])
    c.hline(31, 42, 29, dk[0])
    c.hline(31, 42, 30, sh[1])
    c.hline(32, 41, 30, dk[0])

    c.hline(17, 30, 28, sh[1])

    # 2. Two heavy copper block legs supporting left and right lobes
    draw_copper_block_leg(c, x0=6, x1=16, is_left=True)
    draw_copper_block_leg(c, x0=31, x1=41, is_left=False)

    # 3. Compute horseshoe / split-ring top plane mask (x=3..44, y=3..15)
    cx, cy = 23.5, 9.0
    rx, ry = 20.8, 6.0
    irx, iry = 8.8, 3.5
    icy = 7.8

    top_mask = [[False] * 48 for _ in range(32)]
    for y in range(3, 17):
        for x in range(3, 45):
            outer_d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if outer_d <= 1.0:
                inner_d = ((x - cx) / irx) ** 2 + ((y - icy) / iry) ** 2
                in_rear_split = (16.5 <= x <= 30.5) and (y <= icy)
                if inner_d > 1.0 and not in_rear_split:
                    top_mask[y][x] = True

    # 4. Inner vertical slate walls inside the deep clerk opening (3/4 slab thickness)
    for x in range(14, 34):
        for y in range(3, 10):
            if top_mask[y][x] and not top_mask[y + 1][x]:
                for dy in range(1, 7):
                    wy = y + dy
                    if wy >= 31 or top_mask[wy][x]:
                        break
                    if dy == 6 or (wy + 1 < 32 and top_mask[wy + 1][x]):
                        c.set(x, wy, sl[0])
                    elif x in (16, 17, 30, 31):
                        # Inner split end cheeks
                        if x < 24:
                            c.set(x, wy, sl[0] if x == 17 else sl[1])
                        else:
                            c.set(x, wy, sl[0] if x == 30 else (sl[3] if dy < 4 else sl[2]))
                    else:
                        c.set(x, wy, sl[1] if x < 24 else sl[2])

    # 5. Curved front apron with thick 6px outlined brass band wrapping x=3..44
    y_bot_for_x = {}
    for x in range(3, 45):
        ys = [y for y in range(32) if top_mask[y][x]]
        if ys:
            y_bot_for_x[x] = max(ys)

    for x, yb in y_bot_for_x.items():
        # Cast shadow onto copper block legs directly beneath the overhang
        for sdy in (8, 9):
            existing = c.get(x, yb + sdy)
            if existing != TRANSPARENT and existing not in (sh[1], dk[0]):
                c.set(x, yb + sdy, cp[0] if sdy == 8 else cp[1])

        if x in (3, 44):
            for dy in range(1, 7):
                c.set(x, yb + dy, br[0])
            c.set(x, yb + 7, sl[0])
            continue

        # dy=1..6: Thick brass band (1px top outline + 4px curved gleaming brass + 1px bottom outline)
        c.set(x, yb + 1, br[0])

        if x <= 7:
            c2, c3, c4, c5 = br[3], br[2], br[2], br[1]
        elif x <= 14:
            spec = x in (10, 11, 12)
            c2 = br[5]
            c3 = br[5] if spec else br[4]
            c4 = br[4]
            c5 = br[3]
        elif x <= 25:
            c2, c3, c4, c5 = br[4], br[3], br[3], br[2]
        elif x <= 34:
            c2, c3, c4, c5 = br[3], br[2], br[2], br[1]
        elif x <= 41:
            c2, c3, c4, c5 = br[2], br[1], br[1], br[1]
        else:
            c2, c3, c4, c5 = br[2], br[2], br[2], br[1]

        c.set(x, yb + 2, c2)
        c.set(x, yb + 3, c3)
        c.set(x, yb + 4, c4)
        c.set(x, yb + 5, c5)
        c.set(x, yb + 6, br[0])
        # Lower 1px slate base lip beneath brass band
        c.set(x, yb + 7, sl[0])

    # Embossed brass rivets spaced evenly around the curved brass band
    for rx in (6, 13, 20, 27, 34, 41):
        yb = y_bot_for_x[rx]
        c.set(rx, yb + 3, br[5] if rx < 30 else br[4])
        c.set(rx, yb + 4, br[1] if rx < 30 else br[0])

    # 6. Render the horseshoe slate top surface
    for y in range(3, 17):
        for x in range(3, 45):
            if not top_mask[y][x]:
                continue
            is_edge = (
                not top_mask[y - 1][x]
                or not top_mask[y + 1][x]
                or not top_mask[y][x - 1]
                or not top_mask[y][x + 1]
            )
            if is_edge:
                # Crisp bright front bevel where slate top meets the brass band seam
                if y == y_bot_for_x.get(x, -1) and 4 <= x <= 43:
                    col = sl[6] if x <= 15 else (sl[5] if x <= 28 else sl[4])
                    c.set(x, y, col)
                else:
                    c.set(x, y, sl[0])
            else:
                # Smooth top-left to bottom-right slate stone shading
                light_score = (x - 3) * 0.65 + (y - 3) * 0.85
                if light_score < 10.5:
                    col = sl[5]
                elif light_score < 21.5:
                    col = sl[4]
                else:
                    col = sl[3]

                # Top-left outer bevel highlight & chiseled inner border groove
                if not top_mask[y - 1][x - 1] and x < 24:
                    col = sl[6]
                outer_d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if 0.68 <= outer_d <= 0.77 and y >= 7:
                    col = sl[2] if x >= 24 else sl[3]
                c.set(x, y, col)

    # Subtle dwarven clerk tally scribe marks on the left-front slate work area
    c.hline(12, 15, 11, sl[5])
    c.hline(13, 16, 12, sl[2])
    c.set(31, 12, sl[4])
    c.set(32, 12, sl[2])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarf-slate-record-rack", (32, 32), build_slate_record_rack()),
        ("fa-dwarf-rail-lunch-cart", (48, 32), build_rail_lunch_cart()),
        ("fa-dwarf-split-ring-desk", (48, 32), build_split_ring_desk()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()