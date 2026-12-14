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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, col):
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
            self.put(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.put(x, y, col)

    def rect(self, x1, y1, x2, y2, col):
        for y in range(y1, y2 + 1):
            self.hline(x1, x2, y, col)

    def ellipse(self, cx, cy, rx, ry, col):
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.put(x, y, col)

    def line(self, x0, y0, x1, y1, col):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_samara_leg(c, x0, y0, x1, y1, is_back=False):
    """Draws a broad maple/sycamore samara wing tapering to a plump brown seed pod foot at (x1, y1)."""
    straw = PAL["straw"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]

    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    tx = dx / length
    ty = dy / length

    # Normal pointing downward/underneath so stiff woody rib runs along the upper spine
    # and the broad veined papery wing curves out underneath like a real samara blade.
    if dx > 0:
        nx, ny = -ty, tx
    else:
        nx, ny = ty, -tx
    if ny < 0:
        nx, ny = -nx, -ny

    x_min = max(0, int(min(x0, x1) - 6))
    x_max = min(c.w - 1, int(max(x0, x1) + 6))
    y_min = max(0, int(min(y0, y1) - 5))
    y_max = min(c.h - 1, int(max(y0, y1) + 6))

    # 1. Broad curved papery samara wing blade + dorsal woody spine
    for py in range(y_min, y_max + 1):
        for px in range(x_min, x_max + 1):
            rx = px - x0
            ry = py - y0
            u = rx * tx + ry * ty
            v = rx * nx + ry * ny
            t = u / length
            if -0.02 <= t <= 0.86:
                nt = max(0.0, min(1.0, t / 0.86))
                s_min = -1.15
                s_max = 0.85 + 3.15 * math.sin(math.pi * (nt ** 0.82))
                if s_min <= v <= s_max:
                    if v < s_min + 0.9:
                        c.put(px, py, wood[0] if is_back else wood[1])
                    elif v > s_max - 0.88 or nt < 0.04:
                        c.put(px, py, straw[0])
                    elif v < s_min + 1.75:
                        # Stiff woody leading rib of the samara
                        c.put(px, py, wood[2] if is_back else cedar[3])
                    else:
                        # Broad papery wing with delicate branching veins
                        vein = (int(round(u * 0.95 - v * 0.65)) % 3 == 0)
                        if is_back:
                            col = straw[1] if vein else (straw[2] if px > 15 else straw[3])
                        else:
                            if vein:
                                col = straw[2] if px > 16 else cedar[4]
                            else:
                                if nt < 0.45 and px < 18:
                                    col = straw[5]
                                elif px < 16 or v < 1.8:
                                    col = straw[4]
                                else:
                                    col = straw[3]
                        c.put(px, py, col)

    # 2. Plump rounded brown seed pod (nutlet) at (x1, y1) forming the foot
    rx_pod = 2.6 if not is_back else 2.3
    ry_pod = 2.15 if not is_back else 1.95
    for py in range(int(y1 - 4), int(y1 + 5)):
        for px in range(int(x1 - 4), int(x1 + 5)):
            ddx = (px - x1) / rx_pod
            ddy = (py - y1) / ry_pod
            d2 = ddx * ddx + ddy * ddy
            if d2 <= 1.0:
                if d2 >= 0.62:
                    c.put(px, py, wood[0])
                else:
                    if is_back:
                        if ddx < -0.15 and ddy < -0.1:
                            c.put(px, py, wood[4])
                        elif ddx < 0.25 and ddy < 0.25:
                            c.put(px, py, wood[3])
                        else:
                            c.put(px, py, wood[1])
                    else:
                        if ddx < -0.18 and ddy < -0.15:
                            c.put(px, py, cedar[4])
                        elif ddx < 0.2 and ddy < 0.15:
                            c.put(px, py, wood[4])
                        elif ddx < 0.45 and ddy < 0.45:
                            c.put(px, py, wood[3])
                        else:
                            c.put(px, py, wood[2])


def make_sycamore_chair():
    """fa-sycamore-seed-scissors-chair: 32x32 px."""
    c = Canvas(32, 32)
    asphalt = PAL["asphalt"]
    foliage = PAL["foliage"]
    green = PAL["green"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    yellow = PAL["yellow"]

    # 1. Soft opaque contact shadows under the 4 seed feet and beneath the seat
    c.ellipse(15.5, 25.0, 9.0, 2.6, asphalt[1])
    c.ellipse(6.0, 22.8, 3.3, 1.4, asphalt[1])
    c.ellipse(25.0, 22.8, 3.3, 1.4, asphalt[1])
    c.ellipse(6.0, 22.8, 2.0, 0.9, asphalt[0])
    c.ellipse(25.0, 22.8, 2.0, 0.9, asphalt[0])

    c.ellipse(5.5, 28.8, 3.8, 1.5, asphalt[1])
    c.ellipse(26.0, 28.8, 3.8, 1.5, asphalt[1])
    c.ellipse(5.5, 28.8, 2.3, 0.9, asphalt[0])
    c.ellipse(26.0, 28.8, 2.3, 0.9, asphalt[0])

    # 2. Back pair of crossed maple seeds (recessed higher in 3/4 depth)
    draw_samara_leg(c, 8.0, 10.5, 25.0, 21.5, is_back=True)
    draw_samara_leg(c, 23.0, 10.5, 6.0, 21.5, is_back=True)
    # Back scissor pivot pin
    c.put(15, 16, wood[1])
    c.put(16, 16, yellow[2])

    # 3. Front pair of crossed maple seeds (foreground scissors X-frame)
    draw_samara_leg(c, 6.0, 13.5, 26.0, 27.2, is_back=False)
    draw_samara_leg(c, 25.0, 13.5, 5.2, 27.2, is_back=False)
    # Front scissor pivot rivet
    c.rect(15, 20, 16, 21, wood[0])
    c.put(15, 20, yellow[4])
    c.put(16, 20, yellow[3])
    c.put(15, 21, yellow[2])

    # 4. Square green canvas seat in 3/4 top-down perspective (y = 3..14, ~41% of object height)
    # Trapezoid top plane: back edge y=3 (x=6..25) widening to front edge y=12 (x=3..28)
    for y in range(3, 13):
        t = (y - 3) / 9.0
        xl = int(round(6.0 - 2.5 * t))
        xr = int(round(25.0 + 2.5 * t))
        for x in range(xl, xr + 1):
            # Left and right woody stem dowel rails supporting the canvas
            if x == xl or x == xr:
                c.put(x, y, wood[0])
            elif x == xl + 1:
                c.put(x, y, cedar[4] if y < 10 else cedar[3])
            elif x == xr - 1:
                c.put(x, y, cedar[2] if y > 6 else cedar[3])
            elif y == 3:
                c.put(x, y, foliage[0])
            else:
                # Green canvas top surface with subtle hammock dip in center
                cx_dist = abs(x - 15.5) / 10.0
                cy_dist = abs(y - 7.8) / 4.5
                bowl = cx_dist * 0.65 + cy_dist * 0.45
                if y == 4 and x < 21:
                    col = foliage[5]
                elif x <= xl + 3 and y <= 10:
                    col = foliage[5] if (x + y) % 2 == 0 else foliage[4]
                elif bowl < 0.42:
                    # Slight shaded dip in center of taut canvas seat
                    col = foliage[3]
                elif x > 20 and y > 8:
                    col = foliage[3]
                else:
                    col = foliage[4]
                c.put(x, y, col)

    # Stitched highlight seam along left/back canvas wrap
    for y in range(5, 12, 2):
        t = (y - 3) / 9.0
        xl = int(round(6.0 - 2.5 * t))
        c.put(xl + 2, y, foliage[6])
        c.put(int(round(25.0 + 2.5 * t)) - 2, y, foliage[2])

    # Front thickness apron / folded canvas lip (y = 12..14) with slight middle sag to y=15
    for x in range(3, 29):
        sag = 1 if 10 <= x <= 21 else 0
        if x in (3, 28):
            c.put(x, 12, wood[0])
            c.put(x, 13, wood[0])
        elif x in (4, 27):
            # Front end-caps of the wooden side rails
            c.put(x, 12, cedar[4] if x == 4 else cedar[2])
            c.put(x, 13, wood[3] if x == 4 else wood[2])
            c.put(x, 14, wood[0])
        else:
            # Top ridge of front canvas fold
            c.put(x, 11 + sag, green[4] if x < 18 else foliage[4])
            # Stitched front apron face
            stitch = (x % 3 == 0)
            c.put(x, 12 + sag, foliage[4] if stitch and x < 20 else foliage[2])
            c.put(x, 13 + sag, foliage[1])
            c.put(x, 14 + sag, foliage[0])

    return c.img


def make_strawberry_cello_case():
    """fa-strawberry-jam-cello-case: 32x48 px."""
    c = Canvas(32, 48)
    asphalt = PAL["asphalt"]
    red = PAL["red"]
    maple = PAL["maple"]
    foliage = PAL["foliage"]
    green = PAL["green"]
    cream = PAL["cream"]
    kinari = PAL["kinari"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    floorwood = PAL["floorwood"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]

    # 1. Ground contact shadow beneath the broad standing base
    c.ellipse(15.5, 45.0, 11.5, 2.0, asphalt[1])
    c.ellipse(15.5, 45.2, 8.5, 1.2, asphalt[0])

    # Helper for cello-shaped strawberry case half-width standing on its broad lower-bout end
    def case_hw(y):
        if y < 3 or y > 44:
            return 0.0
        if y == 3:
            return 6.5
        if y == 4:
            return 8.5
        if y == 5:
            return 10.0
        if y in (6, 7):
            return 11.0
        if 8 <= y <= 20:
            # Upper bout shoulders
            return 11.5
        if 21 <= y <= 28:
            # C-bout waist pinch
            waist = {21: 11.0, 22: 10.5, 23: 10.0, 24: 9.8, 25: 9.8, 26: 10.0, 27: 10.5, 28: 11.2}
            return waist[y]
        if 29 <= y <= 41:
            # Broad lower-bout standing end
            broad = {
                29: 11.8, 30: 12.2, 31: 12.5, 32: 12.5, 33: 12.5, 34: 12.5,
                35: 12.5, 36: 12.5, 37: 12.5, 38: 12.5, 39: 12.2, 40: 12.0, 41: 11.5
            }
            return broad[y]
        if y == 42:
            return 10.8
        if y == 43:
            return 9.2
        return 6.8

    # 2. Strawberry-red outer shell (3/4 top dome y=3..14 + thick side walls + broad bottom base y=41..44)
    for y in range(3, 45):
        hw = case_hw(y)
        xl = int(math.ceil(15.5 - hw))
        xr = int(math.floor(15.5 + hw))
        for x in range(xl, xr + 1):
            is_edge = (x == xl or x == xr or y == 3 or y == 44)
            if not is_edge:
                hw_up = case_hw(y - 1)
                hw_dn = case_hw(y + 1)
                if x < int(math.ceil(15.5 - hw_up)) or x > int(math.floor(15.5 + hw_up)):
                    is_edge = True
                if x < int(math.ceil(15.5 - hw_dn)) or x > int(math.floor(15.5 + hw_dn)):
                    is_edge = True
            if is_edge:
                c.put(x, y, red[0])
            else:
                # Top-left directional lighting across the 3/4 dome and side walls
                nx = (x - 15.5) / max(1.0, hw)
                if y <= 13:
                    # Clearly visible 3/4 top dome plane (~27% of height before clasp)
                    if nx < -0.35 and y <= 9:
                        col = red[5] if (nx < -0.55 and 5 <= y <= 7) else red[4]
                    elif nx < 0.25 and y <= 11:
                        col = red[3]
                    elif nx < 0.6:
                        col = red[2]
                    else:
                        col = red[1]
                else:
                    # Front-facing thick side walls and broad bottom rim
                    if nx < -0.55:
                        col = red[4] if y < 35 else red[3]
                    elif nx < 0.15:
                        col = red[3] if y < 42 else red[2]
                    elif nx < 0.65:
                        col = red[2]
                    else:
                        col = red[1]
                c.put(x, y, col)

    # Front lip overhang line separating the 3/4 top dome (y=3..13) from the open front face
    for x in range(6, 26):
        arch_y = 13 if 9 <= x <= 22 else 14
        c.put(x, arch_y, red[1] if x < 16 else red[0])

    # Strawberry seed pips dotted across the 3/4 red top dome, side walls, and broad bottom rim
    seed_coords = [
        (7, 7), (10, 11), (21, 11), (24, 8), (6, 11), (24, 12),
        (5, 17), (5, 22), (7, 26), (4, 32), (5, 37), (4, 40),
        (26, 17), (25, 21), (24, 26), (27, 31), (26, 36), (27, 40),
        (9, 43), (14, 43), (19, 43), (23, 42),
    ]
    for sx, sy in seed_coords:
        c.put(sx, sy - 1, maple[1])
        c.put(sx, sy, yellow[4] if sx < 20 else cream[4])

    # 3. Recessed pale cream/kinari lining inside the open case (y = 14..41)
    for y in range(14, 42):
        arch_top = 14 if 9 <= y_dummy(y) else 14
        hw = case_hw(y)
        # Keep 3px red wall on left, 3.5px on right (3/4 right exterior thickness)
        in_xl = int(math.ceil(15.5 - hw)) + 3
        in_xr = int(math.floor(15.5 + hw)) - 3
        if y == 14:
            in_xl += 2
            in_xr -= 2
        elif y in (15, 41):
            in_xl += 1
            in_xr -= 1
        for x in range(in_xl, in_xr + 1):
            if x == in_xl or x == in_xr or y == 14 or y == 41:
                # Inner rim bevel
                c.put(x, y, red[1] if (x == in_xl or y == 14) else cream[1])
            else:
                # 3/4 interior cavity lighting:
                # Top overhang casts shadow at y=15..16; left wall casts 3/4 recess shadow on left;
                # bottom cushion floor (y=39..40) faces upward and catches warm light!
                if y == 15:
                    col = cream[1]
                elif y == 16 or x == in_xl + 1:
                    col = cream[2]
                elif x == in_xl + 2:
                    col = cream[3]
                elif y >= 39:
                    # Upward-facing plush bottom floor plane of the open case
                    col = cream[5] if x < 19 else cream[4]
                else:
                    # Quilted plush jam-cream lining
                    tuft = ((x + y) % 5 == 0 and (x - y) % 5 == 0)
                    if tuft:
                        col = kinari[3]
                    elif x > in_xr - 2:
                        col = cream[4]
                    else:
                        col = cream[6] if (x < 17 and y < 30) else cream[5]
                c.put(x, y, col)

    # 4. Leaf-green strawberry calyx clasp crowning the 3/4 top dome & latching over front rim
    # Sculpted 5-sepal leafy green cap across y=2..10, x=8..23 + front clasp tongue x=14..17, y=9..14
    leaf_pixels = [
        # Left upper & lower sepals
        (11, 3), (12, 3), (13, 3), (14, 3), (17, 3), (18, 3), (19, 3), (20, 3),
        (9, 4), (10, 4), (11, 4), (12, 4), (13, 4), (14, 4), (15, 4), (16, 4), (17, 4), (18, 4), (19, 4), (20, 4), (21, 4), (22, 4),
        (8, 5), (9, 5), (10, 5), (11, 5), (12, 5), (13, 5), (14, 5), (15, 5), (16, 5), (17, 5), (18, 5), (19, 5), (20, 5), (21, 5), (22, 5), (23, 5),
        (9, 6), (10, 6), (11, 6), (12, 6), (13, 6), (14, 6), (15, 6), (16, 6), (17, 6), (18, 6), (19, 6), (20, 6), (21, 6), (22, 6),
        (8, 7), (9, 7), (10, 7), (11, 7), (13, 7), (14, 7), (15, 7), (16, 7), (17, 7), (18, 7), (20, 7), (21, 7), (22, 7), (23, 7),
        (7, 8), (8, 8), (9, 8), (10, 8), (14, 8), (15, 8), (16, 8), (17, 8), (21, 8), (22, 8), (23, 8), (24, 8),
        (8, 9), (9, 9), (14, 9), (15, 9), (16, 9), (17, 9), (22, 9), (23, 9),
    ]
    leaf_set = set(leaf_pixels)
    # Stem nub at very top (y=2..3)
    stem_pts = [(15, 2), (16, 2), (16, 3), (15, 3)]
    for pt in stem_pts:
        leaf_set.add(pt)
    # Front hinged clasp strap folding over the front rim (y=10..14)
    for cy in range(10, 15):
        for cx in range(14, 18):
            leaf_set.add((cx, cy))

    for (lx, ly) in leaf_set:
        # Check 4-neighborhood for leaf-green dark outline (foliage[0])
        nbrs = [(lx - 1, ly), (lx + 1, ly), (lx, ly - 1), (lx, ly + 1)]
        if any(n not in leaf_set for n in nbrs):
            c.put(lx, ly, foliage[0])
        else:
            if ly <= 3:
                c.put(lx, ly, foliage[6])
            elif lx < 14 and ly <= 7:
                c.put(lx, ly, foliage[6] if ly == 5 and lx < 12 else foliage[5])
            elif lx <= 17 and ly <= 9:
                c.put(lx, ly, foliage[4] if lx <= 15 else foliage[3])
            elif ly >= 10:
                # Front vertical clasp strap & metallic green/gold snap catch
                if ly in (12, 13) and lx in (15, 16):
                    c.put(lx, ly, yellow[4] if lx == 15 else yellow[3])
                else:
                    c.put(lx, ly, green[4] if lx == 15 else green[2])
            else:
                c.put(lx, ly, foliage[3] if lx < 21 else foliage[2])

    # 5. Honey-colored cello nested snugly inside the pale lining (y = 15..41)
    # Cello body silhouette (y = 22..39): upper bout, C-bout waist, broad lower bout
    cello_hw_map = {
        22: 3.5,
        23: 5.0,
        24: 5.5,
        25: 5.5,
        26: 5.0,
        27: 3.8,  # upper C-bout corner
        28: 3.2,  # C-bout waist
        29: 3.2,
        30: 3.8,  # lower C-bout corner
        31: 5.2,
        32: 6.0,
        33: 6.5,
        34: 6.5,
        35: 6.5,
        36: 6.5,
        37: 6.0,
        38: 5.0,
        39: 3.5,
    }

    for y, chw in cello_hw_map.items():
        cxl = int(math.ceil(15.5 - chw))
        cxr = int(math.floor(15.5 + chw))
        for x in range(cxl, cxr + 1):
            is_c_edge = (x == cxl or x == cxr or y in (22, 39))
            if not is_c_edge:
                up_hw = cello_hw_map.get(y - 1, 0.0)
                dn_hw = cello_hw_map.get(y + 1, 0.0)
                if x < int(math.ceil(15.5 - up_hw)) or x > int(math.floor(15.5 + up_hw)):
                    is_c_edge = True
                if x < int(math.ceil(15.5 - dn_hw)) or x > int(math.floor(15.5 + dn_hw)):
                    is_c_edge = True
            if is_c_edge:
                c.put(x, y, floorwood[0])
            elif x == cxr - 1 or y == 38:
                # 3/4 visible honey-amber side rib thickness on right/bottom of cello
                c.put(x, y, floorwood[2])
            else:
                # Warm golden-honey top plate with top-left specular gleam
                nx = (x - 15.5) / max(1.0, chw)
                if nx < -0.35 and y in (24, 25, 32, 33, 34):
                    col = yellow[4] if (nx < -0.55 and y in (24, 32)) else orange[4]
                elif nx < 0.15 and y < 37:
                    col = orange[4] if y < 27 else orange[3]
                elif nx < 0.55:
                    col = floorwood[4] if y < 34 else floorwood[3]
                else:
                    col = orange[2]
                c.put(x, y, col)

    # Carved honey scroll & pegbox (y = 15..20) + 4 tuning pegs
    c.rect(14, 15, 17, 16, floorwood[0])
    c.put(15, 15, yellow[4])
    c.put(16, 15, orange[3])
    c.put(15, 16, orange[4])
    c.put(16, 16, floorwood[3])

    # Pegbox & tuning pegs sticking out on left (x=13) and right (x=18)
    c.rect(14, 17, 17, 20, darkwood[0])
    c.rect(15, 17, 16, 20, darkwood[2])
    for py in (17, 19):
        c.put(13, py, darkwood[1])
        c.put(12, py, floorwood[4])
        c.put(18, py, darkwood[1])
        c.put(19, py, floorwood[3])

    # Neck & ebony fingerboard extending over upper bout (y = 20..28)
    for y in range(20, 29):
        c.put(14, y, darkwood[0])
        c.put(15, y, darkwood[2] if y % 2 == 0 else steel[5])
        c.put(16, y, darkwood[1])
        c.put(17, y, darkwood[0])

    # Classic dark f-holes flanking the bridge (y = 28..32)
    for fy in range(28, 33):
        c.put(12, fy, floorwood[0])
        c.put(19, fy, floorwood[0])
    c.put(13, 28, floorwood[0])
    c.put(11, 32, floorwood[0])
    c.put(18, 28, floorwood[0])
    c.put(20, 32, floorwood[0])

    # Pale maple bridge (y = 30) & subtle strings down to tailpiece
    c.hline(14, 17, 30, cream[5])
    c.hline(14, 17, 31, floorwood[2])
    c.put(15, 29, cream[4])
    c.put(16, 29, steel[5])
    c.put(15, 32, cream[4])
    c.put(16, 32, steel[5])

    # Ebony tailpiece (y = 33..38)
    for ty in range(33, 37):
        c.put(14, ty, darkwood[0])
        c.put(15, ty, darkwood[2])
        c.put(16, ty, darkwood[1])
        c.put(17, ty, darkwood[0])
    c.put(15, 37, darkwood[1])
    c.put(16, 37, darkwood[0])
    c.put(15, 38, darkwood[0])
    c.put(16, 38, darkwood[0])

    # Silver endpin resting on the bottom plush cushion (y = 40..41)
    c.put(15, 40, steel[6])
    c.put(16, 40, steel[2])
    c.put(15, 41, steel[4])
    c.put(16, 41, steel[0])

    return c.img


def y_dummy(y):
    return y


def draw_button_wheel(c, cx, cy, r, tread_dx, is_back=False):
    """Draws a broad 3D 4-hole sewing button wheel with cylindrical tread and stitched holes."""
    cha = PAL["cha"]
    cream = PAL["cream"]
    green = PAL["green"]

    # 1. Broad cylindrical button tread (3D wheel width offset by tread_dx)
    steps = [tread_dx, int(round(tread_dx * 0.5))] if abs(tread_dx) >= 2 else [tread_dx]
    for dx_off in steps:
        for py in range(int(cy - r - 2), int(cy + r + 3)):
            for px in range(int(cx - r - 3), int(cx + r + 4)):
                ddx = (px - (cx + dx_off)) / r
                ddy = (py - cy) / r
                d2 = ddx * ddx + ddy * ddy
                if d2 <= 1.0:
                    if d2 >= 0.72:
                        c.put(px, py, cha[0])
                    else:
                        c.put(px, py, cha[1] if py > cy else cha[2])

    # 2. Main circular button face (raised rim flange + recessed inner dish)
    for py in range(int(cy - r - 2), int(cy + r + 3)):
        for px in range(int(cx - r - 2), int(cx + r + 3)):
            ddx = (px - cx) / r
            ddy = (py - cy) / r
            d2 = ddx * ddx + ddy * ddy
            if d2 <= 1.0:
                if d2 >= 0.74:
                    c.put(px, py, cha[0])
                elif d2 >= 0.44:
                    # Raised button rim flange
                    if ddx + ddy < -0.25:
                        c.put(px, py, cha[5] if is_back else cha[6])
                    elif ddx + ddy < 0.35:
                        c.put(px, py, cha[4] if is_back else cha[5])
                    else:
                        c.put(px, py, cha[2] if is_back else cha[3])
                else:
                    # Recessed inner button dish (concave bevel: darker top-left, lighter bottom-right)
                    if ddx + ddy < -0.1:
                        c.put(px, py, cha[2] if is_back else cha[3])
                    else:
                        c.put(px, py, cha[3] if is_back else cha[4])

    # 3. Four distinct sewing-button holes + center thread stitch
    icx = int(round(cx))
    icy = int(round(cy))
    holes = [(icx - 1, icy - 1), (icx + 1, icy - 1), (icx - 1, icy + 1), (icx + 1, icy + 1)]
    for hx, hy in holes:
        c.put(hx, hy, cha[0])
    # Cross thread tying the button wheel onto its axle hub
    c.put(icx, icy, green[4] if not is_back else green[3])
    c.put(icx, icy - 1, cream[4] if is_back else cream[5])
    c.put(icx, icy + 1, cream[3] if is_back else cream[4])


def make_thimble_cable_car():
    """fa-thimble-cable-car: 48x32 px."""
    c = Canvas(48, 32)
    asphalt = PAL["asphalt"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    green = PAL["green"]

    # 1. Ground contact shadow under chassis and all four button wheels
    c.ellipse(23.5, 28.0, 19.5, 2.5, asphalt[1])
    c.ellipse(7.5, 24.0, 5.2, 1.5, asphalt[1])
    c.ellipse(39.5, 24.0, 5.2, 1.5, asphalt[1])
    c.ellipse(15.0, 29.2, 5.8, 1.6, asphalt[0])
    c.ellipse(32.0, 29.2, 5.8, 1.6, asphalt[0])
    c.ellipse(23.5, 28.2, 12.0, 1.5, asphalt[0])

    # 2. Rear pair of broad button wheels (protruding clearly on left & right of tapered thimble)
    draw_button_wheel(c, 7.0, 19.0, 5.1, tread_dx=-2, is_back=True)
    draw_button_wheel(c, 40.0, 19.0, 5.1, tread_dx=2, is_back=True)

    # Steel undercarriage axle bars linking the wheels to the thimble hull
    c.rect(9, 19, 13, 21, steel[1])
    c.hline(9, 13, 19, steel[3])
    c.rect(34, 19, 38, 21, steel[1])
    c.hline(34, 38, 19, steel[2])

    # 3. Open silver thimble body (tapered frustum cup with 3/4 elliptical open top plane)
    # Top rim ellipse centered at (23.5, 11.5), rx=14.5, ry=4.8 (y = 7..16 -> ~36% top plane height)
    # Bottom curve centered at (23.5, 23.0), rx=11.8, ry=3.2 (y = 20..26)
    top_cx, top_cy, top_rx, top_ry = 23.5, 11.5, 14.5, 4.8
    bot_cx, bot_cy, bot_rx, bot_ry = 23.5, 22.8, 11.8, 3.3

    # Build exterior thimble hull below the top rim centerline (y = 11..26)
    hull_mask = set()
    for y in range(7, 27):
        for x in range(8, 40):
            # Inside top rim ellipse?
            dt = ((x - top_cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2
            db = ((x - bot_cx) / bot_rx) ** 2 + ((y - bot_cy) / bot_ry) ** 2
            if dt <= 1.0 or db <= 1.0:
                hull_mask.add((x, y))
            elif top_cy <= y <= bot_cy:
                t = (y - top_cy) / (bot_cy - top_cy)
                cur_rx = top_rx * (1.0 - t) + bot_rx * t
                if abs(x - 23.5) <= cur_rx:
                    hull_mask.add((x, y))

    for (x, y) in hull_mask:
        nbrs = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        if any(n not in hull_mask for n in nbrs):
            c.put(x, y, steel[0])
        else:
            t = max(0.0, min(1.0, (y - top_cy) / max(1.0, bot_cy - top_cy)))
            cur_rx = top_rx * (1.0 - t) + bot_rx * t
            nx = (x - 23.5) / cur_rx  # -1.0 (left) to +1.0 (right)
            # Cylindrical metallic silver shading lit from top-left
            if nx < -0.78:
                base_idx = 3
            elif nx < -0.32:
                base_idx = 6
            elif nx < 0.08:
                base_idx = 5
            elif nx < 0.45:
                base_idx = 4
            elif nx < 0.76:
                base_idx = 3
            else:
                base_idx = 2
            col = coolwhite[4] if (base_idx == 6 and -0.62 < nx < -0.42 and y < 23) else steel[base_idx]
            c.put(x, y, col)

    # Rolled silver thimble collar band around the upper exterior (right below front top rim)
    for x in range(10, 38):
        front_rim_y = int(round(top_cy + top_ry * math.sqrt(max(0.0, 1.0 - ((x - top_cx) / top_rx) ** 2))))
        groove_y = front_rim_y + 2
        if (x, groove_y) in hull_mask and groove_y < 25:
            nx = (x - 23.5) / top_rx
            # Vertical knurling ticks on the rolled collar + dark collar groove beneath
            if x % 2 == 0 and (x, front_rim_y + 1) in hull_mask:
                c.put(x, front_rim_y + 1, steel[5] if nx < 0 else steel[2])
            c.put(x, groove_y, steel[2] if nx < -0.1 else steel[1])

    # Signature staggered honeycomb grid of concave sewing-thimble dimples across exterior wall
    for row_idx, dy_off in enumerate([4, 6, 8]):
        for dx_step in range(-9, 10, 3):
            x = int(round(23.5 + dx_step + (1.5 if row_idx % 2 == 1 else 0.0)))
            if abs(x - 23.5) > 9.8:
                continue
            front_rim_y = int(round(top_cy + top_ry * math.sqrt(max(0.0, 1.0 - ((x - top_cx) / top_rx) ** 2))))
            py = front_rim_y + dy_off
            if py <= 24 and (x, py) in hull_mask and (x + 1, py + 1) in hull_mask:
                nx = (x - 23.5) / 12.5
                if nx < -0.25:
                    pit_dark, pit_hi = steel[3], coolwhite[5]
                elif nx < 0.25:
                    pit_dark, pit_hi = steel[2], steel[6]
                else:
                    pit_dark, pit_hi = steel[1], steel[4]
                # Concave pit: dark top-left inner shadow, bright bottom-right rim catchlight
                c.put(x, py, pit_dark)
                c.put(x + 1, py, steel[2] if nx > 0.2 else steel[3])
                c.put(x, py + 1, steel[3] if nx < 0 else steel[2])
                c.put(x + 1, py + 1, pit_hi)

    # 4. 3/4 Top Plane: Rolled silver rim & deep open interior cavity (y = 7..16)
    in_rx, in_ry = 12.2, 3.3
    for y in range(7, 17):
        for x in range(9, 39):
            dt_out = ((x - top_cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2
            dt_in = ((x - top_cx) / in_rx) ** 2 + ((y - top_cy) / in_ry) ** 2
            if dt_out <= 1.0:
                if dt_out >= 0.84:
                    c.put(x, y, steel[0])
                elif dt_in > 1.0:
                    # Rolled metallic top rim plane
                    if x < 24 and y <= 11:
                        c.put(x, y, coolwhite[5] if x < 19 else steel[6])
                    elif y >= 14:
                        c.put(x, y, steel[5] if x < 23 else steel[3])
                    else:
                        c.put(x, y, steel[4])
                elif dt_in >= 0.78:
                    # Inner rim outline separating silver rim from hollow interior
                    c.put(x, y, steel[0] if y <= 12 else steel[1])
                else:
                    # Concave hollow silver interior wall (shadowed on left, catching light on right-back!)
                    nx = (x - top_cx) / in_rx
                    if nx < -0.35:
                        c.put(x, y, steel[1])
                    elif nx < 0.2:
                        c.put(x, y, steel[2])
                    elif nx < 0.65:
                        c.put(x, y, steel[3])
                    else:
                        c.put(x, y, steel[4])

    # 5. Wooden plank seat mounted across the inside of the open thimble (y = 10..13)
    for y in range(10, 14):
        for x in range(12, 36):
            dt_in = ((x - top_cx) / (in_rx - 0.5)) ** 2 + ((y - top_cy) / (in_ry - 0.25)) ** 2
            if dt_in <= 1.0:
                if y == 10:
                    c.put(x, y, wood[1])
                elif y in (11, 12):
                    # Top plane of wooden plank seat with wood grain & silver mounting rivets
                    if x in (13, 34) and y == 11:
                        c.put(x, y, steel[5])
                    elif y == 11:
                        c.put(x, y, cedar[6] if x < 20 else (cedar[5] if x < 29 else cedar[4]))
                    else:
                        grain = (x in (16, 17, 26, 27))
                        c.put(x, y, cedar[3] if grain else (cedar[5] if x < 22 else cedar[4]))
                elif y == 13:
                    # Front vertical edge thickness of the plank bench
                    c.put(x, y, wood[2] if x < 24 else wood[1])

    # Deep interior floor shadow in front of the plank seat (y = 14)
    for x in range(17, 31):
        dt_in = ((x - top_cx) / (in_rx - 0.8)) ** 2 + ((14 - top_cy) / (in_ry - 0.3)) ** 2
        if dt_in <= 1.0:
            c.put(x, 14, steel[0])

    # 6. Green T-shaped pump handle rising out of the center floor and standing above the rim (y = 2..14)
    # Steel pivot housing at base (y = 13..14)
    c.rect(21, 13, 26, 14, steel[0])
    c.put(22, 13, steel[4])
    c.put(25, 13, steel[2])

    # Vertical green pump shaft (x = 22..25, y = 4..14) rising cleanly past the back rim (y = 7)
    for y in range(5, 15):
        c.put(22, y, green[0])
        c.put(23, y, green[4] if y < 12 else green[3])
        c.put(24, y, green[2] if y < 12 else green[1])
        c.put(25, y, green[0])

    # Horizontal green T-bar standing completely clear in open air above the rim (x = 14..33, y = 2..4)
    c.rect(14, 2, 33, 4, green[0])
    # Center T-collar junction
    c.rect(21, 2, 26, 5, green[0])
    c.hline(15, 32, 3, green[3])
    c.hline(15, 25, 3, green[4])
    # Top-left bright specular sheen along T-bar & flared end grips
    c.hline(15, 22, 2, green[1])
    c.put(15, 2, green[0])
    c.hline(16, 23, 3, green[5])
    c.put(23, 4, green[4])
    c.put(24, 4, green[2])
    # End grip caps on the T-handle (x=14..16 and x=31..33)
    c.rect(14, 1, 16, 4, green[0])
    c.put(15, 2, green[5])
    c.put(15, 3, green[3])
    c.rect(31, 1, 33, 4, green[0])
    c.put(32, 2, green[4])
    c.put(32, 3, green[2])

    # 7. Front pair of broad button wheels mounted in foreground
    # Steel axle stub plates
    c.rect(19, 23, 28, 25, steel[0])
    c.hline(20, 27, 24, steel[2])

    draw_button_wheel(c, 15.0, 24.0, 5.2, tread_dx=-2, is_back=False)
    draw_button_wheel(c, 32.0, 24.0, 5.2, tread_dx=2, is_back=False)

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sycamore-seed-scissors-chair", (32, 32), make_sycamore_chair()),
        ("fa-strawberry-jam-cello-case", (32, 48), make_strawberry_cello_case()),
        ("fa-thimble-cable-car", (48, 32), make_thimble_cable_car()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()