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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.grid = [[(0, 0, 0, 0) for _ in range(w)] for _ in range(h)]

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.grid[y][x] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.grid[y][x]
        return (0, 0, 0, 0)

    def hline(self, x0, x1, y, col):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x, y0, y1, col):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0, y0, x1, y1, col):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def draw_masked_shape(self, mask, shade_fn, outline_col):
        cleaned = set(mask)
        changed = True
        while changed:
            changed = False
            to_remove = []
            for (x, y) in cleaned:
                nbrs = (
                    ((x - 1, y) in cleaned)
                    + ((x + 1, y) in cleaned)
                    + ((x, y - 1) in cleaned)
                    + ((x, y + 1) in cleaned)
                )
                if nbrs <= 1 and len(cleaned) > 4:
                    to_remove.append((x, y))
            if to_remove:
                for pt in to_remove:
                    cleaned.discard(pt)
                changed = True

        for (x, y) in cleaned:
            is_border = (
                ((x - 1, y) not in cleaned)
                or ((x + 1, y) not in cleaned)
                or ((x, y - 1) not in cleaned)
                or ((x, y + 1) not in cleaned)
            )
            if is_border:
                self.set(x, y, outline_col)
            else:
                self.set(x, y, shade_fn(x, y))
        return cleaned

    def to_image(self):
        img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        # Also invoke ImageDraw once cleanly to exercise standard Pillow drawing support
        _ = ImageDraw.Draw(img)
        flat = [self.grid[y][x] for y in range(self.h) for x in range(self.w)]
        img.putdata(flat)
        return img


def dist_to_segment(px, py, x0, y0, x1, y1):
    dx = x1 - x0
    dy = y1 - y0
    l2 = dx * dx + dy * dy
    if l2 == 0:
        return math.hypot(px - x0, py - y0), 0.0
    t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / l2))
    proj_x = x0 + t * dx
    proj_y = y0 + t * dy
    return math.hypot(px - proj_x, py - proj_y), t


def draw_bedwarmer_rack():
    c = Canvas(32, 48)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cwhite = PAL["coolwhite"]
    white = PAL["white"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under the low oak rack
    for y in range(43, 47):
        for x in range(1, 31):
            dx = (x - 15.5) / 14.5
            dy = (y - 44.6) / 2.1
            d = dx * dx + dy * dy
            if d <= 0.58:
                c.set(x, y, asphalt[0])
            elif d <= 1.0:
                c.set(x, y, pavement[0])

    # 2. Back elements of the low oak rack (3/4 top-down keeper bar + recessed trough)
    # Back upper keeper rail (y=26..31, x=5..26)
    c.hline(5, 26, 26, wood[0])
    c.hline(5, 16, 27, cedar[5])
    c.hline(17, 26, 27, cedar[4])
    c.hline(5, 15, 28, cedar[4])
    c.hline(16, 26, 28, cedar[3])
    c.hline(5, 26, 29, wood[3])
    c.hline(5, 26, 30, wood[2])
    c.hline(5, 26, 31, wood[0])

    # Recessed lower trough floor & back lip (y=35..40, x=5..26)
    c.hline(5, 26, 35, wood[0])
    c.hline(5, 15, 36, cedar[3])
    c.hline(16, 26, 36, cedar[2])
    c.rect(5, 37, 26, 39, wood[1])
    c.hline(6, 25, 37, wood[2])

    # Center wooden divider post between the two warmer slots (x=15..16, y=26..39)
    c.rect(15, 26, 16, 27, cedar[5])
    c.set(15, 26, wood[0])
    c.set(16, 26, wood[0])
    c.vline(15, 28, 38, wood[3])
    c.vline(16, 28, 38, wood[1])

    # 3. Helper to draw each bedwarmer (long dark handle + brass ferrule + 3/4 domed copper pan)
    def draw_handle(y_top, y_bot, x_top, x_bot, ring_rows):
        for y in range(y_top, y_bot + 1):
            t = (y - y_top) / max(1, (y_bot - y_top))
            xc = x_top + t * (x_bot - x_top)
            xl = int(round(xc - 1.5))
            c.set(xl, y, dwood[0])
            if y in ring_rows:
                c.set(xl + 1, y, dwood[4])
                c.set(xl + 2, y, dwood[1])
            else:
                c.set(xl + 1, y, dwood[5] if t < 0.65 else dwood[4])
                c.set(xl + 2, y, dwood[3] if t < 0.45 else dwood[2])
            c.set(xl + 3, y, dwood[0])

        # Turned 3/4 finial knob + brass hang tip at top of handle
        kx = int(round(x_top - 1.5))
        # Brass top eyelet/cap
        c.set(kx + 1, y_top - 2, orange[0])
        c.set(kx + 2, y_top - 2, orange[0])
        c.set(kx + 1, y_top - 1, yellow[5])
        c.set(kx + 2, y_top - 1, orange[3])
        c.set(kx, y_top - 1, dwood[0])
        c.set(kx + 3, y_top - 1, dwood[0])
        # Wooden rounded finial top plane
        c.set(kx, y_top, dwood[0])
        c.set(kx + 1, y_top, dwood[5])
        c.set(kx + 2, y_top, dwood[4])
        c.set(kx + 3, y_top, dwood[0])

    # Left handle: gentle tilt up-left (x=10.2 at y=24 -> x=6.6 at y=4)
    draw_handle(4, 23, 6.6, 10.1, {7, 13, 19})
    # Right handle: stronger tilt up-right (x=20.8 at y=24 -> x=27.2 at y=7)
    draw_handle(7, 24, 27.2, 21.0, {10, 15, 20})

    def draw_ferrule(xc, y_top):
        xl = int(round(xc - 1.5))
        c.hline(xl, xl + 3, y_top, orange[0])
        for dy, (c1, c2) in enumerate([(yellow[5], orange[4]), (yellow[4], orange[3]), (orange[4], orange[2])]):
            yy = y_top + 1 + dy
            c.set(xl, yy, orange[0])
            c.set(xl + 1, yy, c1)
            c.set(xl + 2, yy, c2)
            c.set(xl + 3, yy, orange[0])

    draw_ferrule(10.1, 23)
    draw_ferrule(21.0, 24)

    def draw_copper_pan(cx, cy):
        # Back pan deep bowl/rim shifted slightly up-left (-0.4, -1.1) for 3/4 depth
        back_mask = set()
        for y in range(int(cy - 8), int(cy + 7)):
            for x in range(int(cx - 7), int(cx + 8)):
                dx = (x - (cx - 0.3)) / 5.35
                dy = (y - (cy - 1.0)) / 5.5
                if dx * dx + dy * dy <= 1.0:
                    back_mask.add((x, y))

        def shade_back(x, y):
            if x < cx:
                return yellow[4] if y < cy - 3 else orange[4]
            return orange[2]

        c.draw_masked_shape(back_mask, shade_back, orange[0])

        # Forward-facing convex domed copper/brass lid
        lid_mask = set()
        for y in range(int(cy - 7), int(cy + 8)):
            for x in range(int(cx - 7), int(cx + 8)):
                dx = (x - cx) / 5.25
                dy = (y - cy) / 5.45
                if dx * dx + dy * dy <= 1.0:
                    lid_mask.add((x, y))

        def shade_lid(x, y):
            lx = (x - (cx - 1.7)) / 5.2
            ly = (y - (cy - 1.9)) / 5.4
            d = math.hypot(lx, ly)
            if d < 0.28:
                return yellow[5]
            if d < 0.55:
                return yellow[4]
            if d < 0.82:
                return orange[5]
            if d < 1.08:
                return orange[4]
            if d < 1.38:
                return orange[3]
            if d < 1.68:
                return orange[2]
            return orange[1]

        c.draw_masked_shape(lid_mask, shade_lid, orange[0])

        # Chased antique rosette & pierced holes on the dome
        ix = int(round(cx))
        iy = int(round(cy))
        c.set(ix, iy, yellow[4])
        c.set(ix - 1, iy - 1, yellow[5])
        for ox, oy in [(-2, 0), (2, 0), (0, -2), (0, 2), (-2, 2), (2, -2)]:
            c.set(ix + ox, iy + oy, orange[1])
        c.set(ix + 1, iy + 2, orange[3])

    draw_copper_pan(10.0, 33.8)
    draw_copper_pan(21.0, 34.0)

    # 4. Foreground parts of the low oak rack (posts with 3/4 caps, front rail overlapping pan bottoms, sleigh feet)
    # Left upright oak post (x=2..5, y=25..44)
    c.rect(2, 25, 5, 44, wood[0])
    # 3/4 top cap of left post
    c.set(3, 26, cedar[5])
    c.set(4, 26, cedar[5])
    c.set(3, 27, cedar[4])
    c.set(4, 27, cedar[4])
    c.hline(2, 5, 28, wood[0])
    for y in range(29, 44):
        c.set(3, y, wood[5] if y < 37 else wood[4])
        c.set(4, y, wood[3] if y < 39 else wood[2])
    # Forward-protruding left sleigh foot (x=1..6, y=42..45)
    c.rect(1, 42, 6, 45, wood[0])
    c.hline(2, 5, 42, cedar[5])
    c.hline(2, 5, 43, wood[4])
    c.hline(2, 5, 44, wood[2])

    # Right upright oak post (x=26..29, y=25..44)
    c.rect(26, 25, 29, 44, wood[0])
    # 3/4 top cap of right post
    c.set(27, 26, cedar[4])
    c.set(28, 26, cedar[4])
    c.set(27, 27, cedar[3])
    c.set(28, 27, cedar[3])
    c.hline(26, 29, 28, wood[0])
    for y in range(29, 44):
        c.set(27, y, wood[4] if y < 36 else wood[3])
        c.set(28, y, wood[2] if y < 39 else wood[1])
    # Forward-protruding right sleigh foot (x=25..30, y=42..45)
    c.rect(25, 42, 30, 45, wood[0])
    c.hline(26, 29, 42, cedar[4])
    c.hline(26, 29, 43, wood[3])
    c.hline(26, 29, 44, wood[2])

    # Front trough keeper rail passing IN FRONT of the bottom 2px of both pans (x=5..26, y=38..43)
    c.hline(5, 26, 38, wood[0])
    # 3/4 top plane of front rail
    for x in range(5, 27):
        c.set(x, 39, cedar[5] if x < 17 else cedar[4])
        c.set(x, 40, cedar[4] if x < 15 else cedar[3])
    # Wood grain & joinery pegs on front apron
    for x in range(5, 27):
        c.set(x, 41, wood[4] if x < 18 else wood[3])
        c.set(x, 42, wood[3] if x < 14 else wood[2])
    c.set(9, 41, wood[5])
    c.set(10, 41, wood[5])
    c.set(19, 42, wood[1])
    c.set(20, 42, wood[1])
    c.set(4, 40, wood[1])
    c.set(27, 40, wood[1])
    c.hline(5, 26, 43, wood[0])

    # 5. Subtle winter frost accents on the brass rims and oak rack ledges
    frost_pts = [
        (3, 26, white[6]), (4, 26, cwhite[5]), (3, 27, cwhite[3]),
        (27, 26, cwhite[5]), (28, 26, cwhite[3]),
        (6, 39, white[6]), (7, 39, cwhite[5]), (8, 39, cwhite[3]), (6, 40, cwhite[3]),
        (23, 39, cwhite[3]), (24, 39, cwhite[5]), (25, 39, white[6]), (25, 40, cwhite[2]),
        (12, 28, cwhite[5]), (13, 29, cwhite[3]),
        (23, 28, white[6]), (24, 29, cwhite[4]),
    ]
    for fx, fy, fcol in frost_pts:
        c.set(fx, fy, fcol)

    return c.to_image()


def draw_winter_quince_bough():
    c = Canvas(32, 32)
    dwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    straw = PAL["straw"]
    white = PAL["white"]
    cwhite = PAL["coolwhite"]
    foliage = PAL["foliage"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # 1. Opaque contact shadow beneath the snow crescent and low forked bough
    for y in range(26, 31):
        for x in range(8, 30):
            dx = (x - 19.5) / 10.5
            dy = (y - 28.0) / 2.2
            d = dx * dx + dy * dy
            if d <= 0.55:
                c.set(x, y, asphalt[0])
            elif d <= 1.0:
                c.set(x, y, pavement[0])
    for x in range(3, 10):
        c.set(x, 19, pavement[1])
        if 4 <= x <= 8:
            c.set(x, 18, pavement[0])

    # 2. Small dark winter leaves flanking the bough for lush botanical silhouette
    def draw_leaf(pts_center, cx, cy, rx, ry, angle_deg):
        ang = math.radians(angle_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        mask = set()
        for y in range(max(0, int(cy - 6)), min(32, int(cy + 7))):
            for x in range(max(0, int(cx - 6)), min(32, int(cx + 7))):
                ux = (x - cx) * ca + (y - cy) * sa
                uy = -(x - cx) * sa + (y - cy) * ca
                nx = ux / rx
                ny = uy / ry
                if nx * nx + ny * ny <= 1.0 - 0.18 * abs(nx):
                    mask.add((x, y))

        def shade_leaf(x, y):
            if y < cy:
                return foliage[4] if x < cx else foliage[3]
            return foliage[2] if x < cx else foliage[1]

        c.draw_masked_shape(mask, shade_leaf, foliage[0])
        for vx, vy, vcol in pts_center:
            c.set(vx, vy, vcol)

    draw_leaf([(4, 10, foliage[5]), (5, 11, foliage[4])], 4.8, 10.5, 3.2, 2.2, 25)
    draw_leaf([(25, 6, foliage[5]), (26, 6, foliage[4])], 25.8, 6.2, 3.4, 2.2, -20)

    # 3. Back portion of the crescent of white snow (horns behind the lower quince)
    snow_mask = set()
    for y in range(18, 30):
        for x in range(8, 31):
            ox = (x - 19.5) / 10.3
            oy = (y - 23.3) / 5.6
            ix = (x - 19.8) / 5.7
            iy = (y - 18.6) / 3.5
            if (ox * ox + oy * oy <= 1.0) and (ix * ix + iy * iy > 1.0) and y >= 18:
                snow_mask.add((x, y))

    def shade_snow(x, y):
        # Check distance to bottom outline for 3/4 front face thickness
        has_below2 = (x, y + 2) in snow_mask
        in_cradle = ((x - 20.5) / 5.8) ** 2 + ((y - 22.3) / 2.5) ** 2 <= 1.0
        if not has_below2 and y >= 24:
            return cwhite[2] if x < 21 else cwhite[1]
        if in_cradle:
            return cwhite[3] if x >= 20 else cwhite[4]
        if x < 18 and y <= 25:
            return white[6]
        if x < 24 and y <= 25:
            return white[5]
        return cwhite[4]

    c.draw_masked_shape(snow_mask, shade_snow, cwhite[0])

    # 4. Low fork of dark wood bending beneath the two heavy quinces
    branch_segments = [
        # Main low left trunk bending down into the fork
        (2.2, 13.2, 5.5, 15.2, 2.2, 2.1),
        (5.5, 15.2, 8.8, 15.6, 2.1, 2.0),
        # Upper fork limb bending beneath Upper Quince and extending right
        (8.8, 15.2, 13.5, 13.6, 1.8, 1.6),
        (13.5, 13.6, 19.2, 10.0, 1.6, 1.4),
        (19.2, 10.0, 25.5, 7.2, 1.4, 1.15),
        (25.5, 7.2, 28.8, 7.8, 1.15, 0.9),
        # Lower fork limb sagging beneath Lower Quince toward the snow crescent
        (8.8, 15.8, 13.0, 19.5, 1.7, 1.5),
        (13.0, 19.5, 17.8, 21.4, 1.5, 1.3),
        # Twig tip peeking out on the right side above the snow horn
        (25.0, 18.2, 29.0, 16.8, 1.1, 0.85),
    ]

    wood_mask = set()
    wood_local_dy = {}
    for x in range(1, 31):
        for y in range(2, 28):
            best_score = 999.0
            best_ny = 0.0
            for (x0, y0, x1, y1, r0, r1) in branch_segments:
                d, t = dist_to_segment(x, y, x0, y0, x1, y1)
                rad = r0 + t * (r1 - r0)
                if d <= rad:
                    proj_y = y0 + t * (y1 - y0)
                    ny = (y - proj_y) / max(0.8, rad)
                    if d / rad < best_score:
                        best_score = d / rad
                        best_ny = ny
            if best_score <= 1.0:
                wood_mask.add((x, y))
                wood_local_dy[(x, y)] = best_ny

    def shade_wood(x, y):
        ny = wood_local_dy.get((x, y), 0.0)
        # Clear 3/4 top bark surface lit from top-left
        if ny < -0.15:
            return dwood[5] if (x + y) % 3 != 0 else dwood[4]
        if ny < 0.30:
            return dwood[4] if x < 16 else dwood[3]
        return dwood[2] if x < 18 else dwood[1]

    c.draw_masked_shape(wood_mask, shade_wood, dwood[0])

    # 5. Two large plump yellow quinces in 3/4 top-down view
    def draw_quince(cx, cy, rx_base, ry_base):
        qmask = set()
        for y in range(max(0, int(cy - 8)), min(32, int(cy + 8))):
            for x in range(max(0, int(cx - 8)), min(32, int(cx + 8))):
                dy = (y - cy) / ry_base
                if abs(dy) > 1.02:
                    continue
                # Pear-apple quince profile: narrower shoulder crown at top, plump wide lower belly
                if dy < -0.25:
                    taper = 0.80 + 0.45 * (dy + 0.25) * 0.4
                else:
                    taper = 1.0 + 0.08 * math.sin(dy * 2.5)
                rx = rx_base * max(0.62, taper)
                dx = (x - cx) / rx
                # Subtle organic quince lobing
                lobe = 0.03 * math.cos(math.atan2(dy, dx) * 4.0)
                if dx * dx + dy * dy <= 1.0 + lobe:
                    qmask.add((x, y))

        def shade_quince(x, y):
            # 3/4 top crown plane (upper ~35% around stem hollow) + swollen front face
            lx = (x - (cx - 1.8)) / rx_base
            ly = (y - (cy - 2.1)) / ry_base
            d = math.hypot(lx, ly)
            if d < 0.38:
                return yellow[5]
            if y < cy - 1.2 and x < cx + 2.2:
                return yellow[5] if x < cx else yellow[4]
            if d < 0.78:
                return yellow[4]
            if d < 1.15:
                # Subtle warm ripe quince cheek speckle
                if int(x + y) % 7 == 0 and y > cy:
                    return orange[4]
                return yellow[3]
            if d < 1.48:
                return yellow[2]
            return yellow[1]

        cleaned = c.draw_masked_shape(qmask, shade_quince, yellow[0])

        # 3/4 sunken top stem-calyx hollow & darkwood stem stub
        sx = int(round(cx))
        sy = int(round(cy - ry_base * 0.52))
        c.set(sx - 1, sy, straw[2])
        c.set(sx, sy, yellow[1])
        c.set(sx + 1, sy, yellow[2])
        c.set(sx, sy + 1, yellow[5])
        c.set(sx - 1, sy + 1, yellow[5])
        # Tiny woody stem rising out of the 3/4 top dimple
        c.set(sx, sy - 1, dwood[1])
        c.set(sx, sy - 2, dwood[4])
        c.set(sx + 1, sy - 2, dwood[0])
        return cleaned

    # Upper quince resting above the upper fork bend
    draw_quince(12.5, 8.0, 5.5, 5.6)
    # Lower quince resting heavy in the lower fork & snow crescent
    draw_quince(20.5, 17.2, 5.6, 5.6)

    # 6. Front lip of the snow crescent overlapping the bottom 2px of the lower quince
    front_lip = [
        (16, 22, white[6]), (17, 22, white[6]), (18, 23, white[5]), (19, 23, white[5]),
        (20, 23, cwhite[4]), (21, 23, cwhite[4]), (22, 23, white[5]), (23, 22, white[5]),
        (24, 22, cwhite[4]),
        (16, 23, white[5]), (17, 23, cwhite[4]), (18, 24, cwhite[3]), (19, 24, cwhite[3]),
        (20, 24, cwhite[3]), (21, 24, cwhite[3]), (22, 24, cwhite[4]), (23, 23, cwhite[4]),
    ]
    for fx, fy, fcol in front_lip:
        c.set(fx, fy, fcol)

    return c.to_image()


def draw_pinecone_wool_pompon():
    c = Canvas(32, 32)
    cha = PAL["cha"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under the squat floor cushion
    for y in range(25, 30):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.2
            dy = (y - 27.3) / 2.2
            d = dx * dx + dy * dy
            if d <= 0.55:
                c.set(x, y, asphalt[0])
            elif d <= 1.0:
                c.set(x, y, pavement[0])

    # 2. Inner dark brown felt cushion core so scale overlaps have zero gaps
    for y in range(9, 27):
        for x in range(5, 27):
            dx = (x - 15.5) / 9.8
            dy = (y - 18.2) / 8.0
            if dx * dx + dy * dy <= 1.0:
                c.set(x, y, cha[1])

    # Helper to draw an individual plump spade-shaped overlapping brown felt scale
    def draw_scale(cx, cy, rx, ry, tilt_dx, light_shift):
        mask = set()
        for y in range(max(0, int(cy - ry - 2)), min(32, int(cy + ry + 2))):
            v = (y - cy) / ry
            if v < -0.95 or v > 1.02:
                continue
            # Rounded upper base tapering to a plump pinecone petal tip at v = +1.0
            t = (v + 1.0) * 0.5
            row_cx = cx + tilt_dx * t
            profile = math.sqrt(max(0.0, 1.0 - v * v)) * (1.06 - 0.18 * v)
            hw = rx * profile
            for x in range(max(0, int(row_cx - hw - 2)), min(32, int(row_cx + hw + 2))):
                if abs(x - row_cx) <= hw:
                    mask.add((x, y))

        def shade_scale(x, y):
            nx = (x - cx) / max(1.0, rx)
            ny = (y - cy) / max(1.0, ry)
            # Top-left light across the 3/4 sloping top plane of the felt scale
            val = 3.6 + light_shift - 0.85 * nx - 0.55 * ny
            # Felt thickness bevel highlight near lower-left lit edge of scale
            if ny > 0.35 and nx < 0.15 and light_shift >= -0.2:
                val += 0.75
            # Subtle wool-felt surface texture
            if (x * 3 + y * 5) % 11 == 0:
                val += 0.45
            idx = max(1, min(6, int(round(val))))
            return cha[idx]

        # Cast 1px soft drop-shadow onto lower tier right below the scale tip
        for (mx, my) in mask:
            if (mx, my + 1) not in mask and my + 1 < 28:
                prev = c.get(mx, my + 1)
                if prev[3] == 255 and prev not in (asphalt[0], pavement[0], cha[0]):
                    c.set(mx, my + 1, cha[1])

        c.draw_masked_shape(mask, shade_scale, cha[0])

    # 3. TIER 3 (Bottom skirt tier resting on floor, y=19..28, x=4..27)
    draw_scale(7.4, 22.0, 3.5, 3.7, -1.2, 0.8)    # Far-left
    draw_scale(23.6, 22.0, 3.5, 3.7, 1.2, -1.1)   # Far-right
    draw_scale(11.2, 23.4, 3.8, 3.9, -0.6, 0.5)   # Front-left
    draw_scale(19.8, 23.4, 3.8, 3.9, 0.6, -0.6)   # Front-right
    draw_scale(15.5, 24.0, 4.1, 4.0, 0.0, 0.1)    # Front-center

    # 4. TIER 2 (Middle widest squat tier, staggered brick-wise, y=13..23, x=3..28)
    draw_scale(6.3, 16.6, 3.5, 3.6, -1.3, 1.1)    # Outer-left
    draw_scale(24.7, 16.6, 3.5, 3.6, 1.3, -1.0)   # Outer-right
    draw_scale(9.6, 18.0, 3.8, 3.8, -0.8, 0.8)    # Mid-left
    draw_scale(21.4, 18.0, 3.8, 3.8, 0.8, -0.6)   # Mid-right
    draw_scale(13.4, 18.8, 3.9, 3.9, -0.3, 0.5)   # Center-left
    draw_scale(17.6, 18.8, 3.9, 3.9, 0.3, -0.2)   # Center-right

    # 5. TIER 1 (Upper 3/4 collar tier wrapping around the pompom tip, y=8..18, x=5..26)
    draw_scale(8.4, 11.0, 3.3, 3.1, -1.2, 1.1)    # Back-left 3/4 rim scale
    draw_scale(22.6, 11.0, 3.3, 3.1, 1.2, -0.8)   # Back-right 3/4 rim scale
    draw_scale(11.0, 13.0, 3.7, 3.6, -0.7, 0.9)   # Upper-left front
    draw_scale(20.0, 13.0, 3.7, 3.6, 0.7, -0.4)   # Upper-right front
    draw_scale(15.5, 13.8, 4.0, 3.8, 0.0, 0.3)    # Upper-center front

    # Cast dark occlusion shadow under the oversized pompom onto Tier 1's top planes
    for y in range(11, 14):
        for x in range(10, 22):
            dx = (x - 15.5) / 5.8
            dy = (y - 12.0) / 1.6
            if dx * dx + dy * dy <= 1.0:
                c.set(x, y, cha[1] if y == 13 else cha[0])

    # 6. Single oversized fluffy cream wool pompom at the tip (x=9..22, y=2..12)
    pom_cx, pom_cy = 15.5, 7.1
    pom_rx, pom_ry = 6.5, 5.2
    pom_mask = set()
    for y in range(1, 14):
        for x in range(8, 24):
            dx = (x - pom_cx) / pom_rx
            dy = (y - pom_cy) / pom_ry
            ang = math.atan2(dy, dx)
            # Fluffy scalloped yarn perimeter
            fluff = 1.0 + 0.07 * math.cos(ang * 10.0 + 0.4)
            if math.hypot(dx, dy) <= fluff:
                pom_mask.add((x, y))

    def shade_pompom(x, y):
        lx = (x - (pom_cx - 2.0)) / pom_rx
        ly = (y - (pom_cy - 1.8)) / pom_ry
        d = math.hypot(lx, ly)
        # Radial yarn-tuft strand modulation from tie center
        ang = math.atan2(y - (pom_cy - 0.4), x - (pom_cx - 0.3))
        tuft = 0.42 * math.cos(ang * 9.0)
        val = 6.1 - 3.1 * d + tuft
        idx = max(1, min(6, int(round(val))))
        return cream[idx]

    c.draw_masked_shape(pom_mask, shade_pompom, cream[0])

    # Hand-tuned crisp yarn-tuft clefts & central tie-dimple details on the pompom
    pom_details = [
        (14, 6, cream[3]), (15, 6, cream[4]), (13, 5, cream[6]), (14, 4, cream[6]),
        (12, 5, cream[6]), (16, 4, cream[6]), (17, 5, cream[5]), (12, 7, cream[5]),
        (15, 8, cream[4]), (17, 7, cream[3]), (18, 9, cream[2]), (19, 8, cream[2]),
        (13, 9, cream[3]), (16, 10, cream[2]),
    ]
    for px, py, pcol in pom_details:
        c.set(px, py, pcol)

    return c.to_image()


def validate_and_save(img, out_path, expected_size):
    if img.size != expected_size:
        raise ValueError(f"Sprite {out_path} has size {img.size}, expected {expected_size}")
    if img.mode != "RGBA":
        raise ValueError(f"Sprite {out_path} must be RGBA, got {img.mode}")

    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y}) in {out_path}")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y}) in {out_path}")
    if opaque_count == 0:
        raise ValueError(f"Sprite {out_path} is completely transparent")

    img.save(str(out_path), "PNG")


def main():
    random.seed(1634)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-frosted-brass-bedwarmer-rack", (32, 48), draw_bedwarmer_rack()),
        ("fa-winter-quince-bough", (32, 32), draw_winter_quince_bough()),
        ("fa-pinecone-wool-pompon", (32, 32), draw_pinecone_wool_pompon()),
    ]

    for sprite_id, expected_size, img in sprites:
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        validate_and_save(img, out_path, expected_size)


if __name__ == "__main__":
    main()