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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGBS = {
    hex_to_rgb(c)
    for ramp in PALETTE.values()
    for c in ramp
}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set(self, x, y, hex_color):
        if 0 <= x < self.w and 0 <= y < self.h:
            if hex_color is None:
                self.px[x, y] = (0, 0, 0, 0)
            else:
                r, g, b = hex_to_rgb(hex_color)
                self.px[x, y] = (r, g, b, 255)

    def get_alpha(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y][3]
        return 0

    def hline(self, x1, x2, y, hex_color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, hex_color)

    def vline(self, x, y1, y2, hex_color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, hex_color)

    def rect(self, x1, y1, x2, y2, hex_color):
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, hex_color)

    def poly(self, pts, fill_hex, outline_hex=None):
        fill_rgba = (*hex_to_rgb(fill_hex), 255) if fill_hex else None
        out_rgba = (*hex_to_rgb(outline_hex), 255) if outline_hex else None
        self.draw.polygon(pts, fill=fill_rgba, outline=out_rgba)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_w
            y = idx // expected_w
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGBS:
            x = idx % expected_w
            y = idx // expected_w
            raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in palette")


def make_pinecone_camp_kettle():
    c = PixelCanvas(32, 32)
    cha = PALETTE["cha"]
    yel = PALETTE["yellow"]
    org = PALETTE["orange"]
    ink = PALETTE["ink"]

    # 1. Soft opaque contact shadow under the clay base
    c.hline(9, 22, 27, ink[1])
    c.hline(6, 25, 28, ink[1])
    c.hline(8, 23, 28, ink[0])
    c.hline(7, 24, 29, ink[1])
    c.hline(10, 21, 29, ink[0])
    c.hline(10, 21, 30, ink[1])

    # 2. Two square lifting ears protruding from upper sides (y=9..15)
    # Left square ear (x=1..5, y=9..15) with lit top thickness & pierced square hole
    c.hline(1, 5, 9, cha[0])
    c.hline(1, 5, 15, cha[0])
    c.vline(1, 9, 15, cha[0])
    c.hline(2, 5, 10, cha[6])
    c.set(2, 10, cha[7])
    c.hline(2, 5, 11, cha[5])
    c.hline(3, 4, 11, cha[0])
    c.set(2, 12, cha[5])
    c.set(3, 12, cha[0])
    c.set(4, 12, None)
    c.set(2, 13, cha[4])
    c.set(3, 13, cha[0])
    c.set(4, 13, None)
    c.hline(2, 5, 14, cha[3])
    c.hline(3, 4, 14, cha[1])

    # Right square ear (x=26..30, y=9..15) shaded on right side with pierced square hole
    c.hline(26, 30, 9, cha[0])
    c.hline(26, 30, 15, cha[0])
    c.vline(30, 9, 15, cha[0])
    c.hline(26, 29, 10, cha[4])
    c.hline(26, 29, 11, cha[3])
    c.hline(27, 28, 11, cha[0])
    c.set(27, 12, None)
    c.set(28, 12, cha[0])
    c.set(29, 12, cha[3])
    c.set(27, 13, None)
    c.set(28, 13, cha[0])
    c.set(29, 13, cha[2])
    c.hline(26, 29, 14, cha[1])

    # 3. Clay pot belly profile with pinecone scale silhouette scallops
    belly_bounds = {
        11: (5, 26),
        12: (5, 26),
        13: (5, 26),
        14: (5, 26),
        15: (4, 27),
        16: (4, 27),
        17: (3, 28),
        18: (4, 27),
        19: (4, 27),
        20: (3, 28),
        21: (4, 27),
        22: (4, 27),
        23: (5, 26),
        24: (5, 26),
        25: (6, 25),
        26: (7, 24),
        27: (9, 22),
        28: (11, 20),
    }

    # Base dark crevice fill inside belly
    for y, (xl, xr) in belly_bounds.items():
        for x in range(xl + 1, xr):
            c.set(x, y, cha[1] if x < 16 else cha[0])

    def set_belly(x, y, col):
        if y in belly_bounds:
            xl, xr = belly_bounds[y]
            if xl < x < xr and y < 28:
                c.set(x, y, col)

    def scale_palette(cx, top_y):
        # Global 3D cylindrical + vertical belly shading (top-left light)
        if cx <= 6:
            hi, mid, lo, sh = cha[6], cha[5], cha[4], cha[1]
        elif cx <= 12:
            hi, mid, lo, sh = (cha[7] if top_y <= 18 else cha[6]), cha[6], cha[5], cha[1]
        elif cx <= 17:
            hi, mid, lo, sh = cha[6], cha[5], cha[4], cha[1]
        elif cx <= 21:
            hi, mid, lo, sh = cha[4], cha[3], cha[2], cha[0]
        else:
            hi, mid, lo, sh = cha[3], cha[2], cha[1], cha[0]
        if top_y >= 24:
            # Slightly darker under the lower belly curve
            hi = cha[max(1, cha.index(hi) - 1)]
            mid = cha[max(1, cha.index(mid) - 1)]
            lo = cha[max(1, cha.index(lo) - 1)]
        return hi, mid, lo, sh

    def draw_pinecone_scale(cx, top_y):
        hi, mid, lo, sh = scale_palette(cx, top_y)
        # Overlapping V-tipped pinecone scale (drawn bottom-to-top rows)
        set_belly(cx, top_y, mid)
        set_belly(cx - 1, top_y + 1, hi)
        set_belly(cx, top_y + 1, hi)
        set_belly(cx + 1, top_y + 1, mid)
        set_belly(cx - 1, top_y + 2, mid)
        set_belly(cx, top_y + 2, mid)
        set_belly(cx + 1, top_y + 2, lo)
        set_belly(cx, top_y + 3, lo if cx >= 20 else mid)
        # V-shaped overlapping scale underside shadow
        set_belly(cx - 2, top_y + 2, sh)
        set_belly(cx + 2, top_y + 2, sh)
        set_belly(cx - 1, top_y + 3, sh)
        set_belly(cx + 1, top_y + 3, sh)
        set_belly(cx, top_y + 4, sh)

    # Staggered overlapping pinecone scale rows from bottom to top
    scale_rows = [
        (24, [8, 12, 16, 20, 24]),
        (21, [6, 10, 14, 18, 22, 26]),
        (18, [4, 8, 12, 16, 20, 24, 28]),
        (15, [6, 10, 14, 18, 22, 26]),
        (12, [4, 8, 12, 16, 20, 24, 28]),
    ]
    for top_y, centers in scale_rows:
        for cx in centers:
            draw_pinecone_scale(cx, top_y)

    # Crisp dark clay outline around the scalloped belly silhouette
    prev_xl, prev_xr = None, None
    for y in sorted(belly_bounds.keys()):
        xl, xr = belly_bounds[y]
        if y == 28:
            c.hline(xl, xr, y, cha[0])
        else:
            c.set(xl, y, cha[0])
            c.set(xr, y, cha[0])
            if prev_xl is not None:
                if xl > prev_xl + 1:
                    c.hline(prev_xl, xl, y - 1, cha[0])
                elif prev_xl > xl + 1:
                    c.hline(xl, prev_xl, y, cha[0])
                if xr < prev_xr - 1:
                    c.hline(xr, prev_xr, y - 1, cha[0])
                elif prev_xr < xr - 1:
                    c.hline(prev_xr, xr, y, cha[0])
        prev_xl, prev_xr = xl, xr

    # 4. Wide open 3/4 top-down clay mouth & golden broth (y=3..13, ~39% of height)
    cx_m, cy_m = 15.5, 8.0
    rx_out, ry_out = 10.6, 5.2
    rx_in, ry_in = 8.4, 3.5

    # Under-lip shadow cast onto top row of pinecone scales
    for x in range(7, 25):
        dy_front = 13.4 - cy_m
        val = ((x - cx_m) / rx_out) ** 2 + ((13 - cy_m) / ry_out) ** 2
        if 0.85 <= val <= 1.32:
            set_belly(x, 13, cha[1] if x < 17 else cha[0])
            set_belly(x, 14, cha[1] if x < 16 else cha[0])

    for y in range(2, 15):
        for x in range(4, 28):
            dx = x - cx_m
            dy = y - cy_m
            d_out = (dx / rx_out) ** 2 + (dy / ry_out) ** 2
            d_in = (dx / rx_in) ** 2 + (dy / ry_in) ** 2

            if d_out <= 1.0:
                # Check if pixel is on the outer 1px boundary of the rim ellipse
                is_outer_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if ((nx - cx_m) / rx_out) ** 2 + ((ny - cy_m) / ry_out) ** 2 > 1.0:
                        is_outer_edge = True
                        break

                if is_outer_edge:
                    c.set(x, y, cha[0])
                elif d_in > 1.0:
                    # Thick clay lip surface shaded from top-left
                    if y <= 7 and x <= 15:
                        col = cha[7] if (y == 4 and 9 <= x <= 12) else cha[6]
                    elif x <= 16:
                        col = cha[6] if y <= 11 else cha[5]
                    elif x <= 21:
                        col = cha[5] if y <= 7 else cha[4]
                    else:
                        col = cha[3] if y <= 8 else cha[2]
                    c.set(x, y, col)
                else:
                    # Inside the wide open mouth
                    is_inner_edge = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if ((nx - cx_m) / rx_in) ** 2 + ((ny - cy_m) / ry_in) ** 2 > 1.0:
                            is_inner_edge = True
                            break

                    # Broth ellipse sits slightly lower inside the mouth so back inner wall shows
                    d_broth = (dx / 8.0) ** 2 + ((y - 9.0) / 3.0) ** 2
                    if d_broth > 1.0 and y <= 8:
                        # Visible back inner clay wall (shaded on left, catching top-left light on right)
                        if is_inner_edge and y <= 6:
                            c.set(x, y, cha[1] if x < 17 else cha[2])
                        else:
                            if x < 12:
                                c.set(x, y, cha[1])
                            elif x < 17:
                                c.set(x, y, cha[2])
                            elif x < 21:
                                c.set(x, y, cha[3])
                            else:
                                c.set(x, y, cha[4])
                    else:
                        # Golden simmering broth filling the open mouth
                        if is_inner_edge and y >= 10:
                            c.set(x, y, org[2])
                        elif d_broth > 0.76 or y == 6:
                            c.set(x, y, org[3] if x < 15 else yel[2])
                        elif d_broth > 0.42:
                            c.set(x, y, org[4] if (x + y) % 3 == 0 else yel[3])
                        else:
                            c.set(x, y, yel[4])

    # Broth simmer ripples, herbs/bubbles, and bright golden surface highlights
    c.hline(11, 14, 8, yel[4])
    c.set(12, 8, yel[5])
    c.set(13, 8, yel[5])
    c.set(18, 8, yel[5])
    c.set(19, 9, yel[4])
    c.set(15, 9, org[4])
    c.set(16, 9, org[3])
    c.set(14, 10, yel[5])
    c.set(10, 9, org[3])

    return c.img


def make_rolled_slat_camp_table():
    c = PixelCanvas(48, 32)
    cream = PALETTE["cream"]
    wood = PALETTE["wood"]
    steel = PALETTE["steel"]
    ink = PALETTE["ink"]

    # 1. Soft ground contact shadows under rear feet (y=25..26) and front feet (y=28..30)
    for fx in (9, 18, 30, 39):
        c.hline(fx - 2, fx + 2, 26, ink[1])
        c.hline(fx - 1, fx + 1, 26, ink[0])

    c.hline(7, 41, 29, ink[1])
    for fx in (7, 19, 29, 41):
        c.hline(fx - 2, fx + 2, 28, ink[1])
        c.hline(fx - 2, fx + 2, 29, ink[0])
        c.hline(fx - 1, fx + 1, 30, ink[1])

    # Helper to draw crossed oak X-legs cleanly without anti-aliasing
    def draw_x_legs(x_left, y_top, span, is_front=True):
        # Back-slanting beam (\) drawn first
        for i in range(span + 1):
            y = y_top + i
            cx = x_left + i
            if i == span:
                c.hline(cx - 1, cx + 2, y, wood[0])
            else:
                c.set(cx - 1, y, wood[0])
                c.set(cx, y, wood[3] if is_front else wood[1])
                c.set(cx + 1, y, wood[4] if is_front else wood[2])
                c.set(cx + 2, y, wood[0])

        # Forward-slanting beam (/) crossing in front
        x_right = x_left + span
        for i in range(span + 1):
            y = y_top + i
            cx = x_right - i
            if i == span:
                c.hline(cx - 2, cx + 1, y, wood[0])
            else:
                c.set(cx - 2, y, wood[0])
                if is_front:
                    hi = wood[6] if i < 5 else wood[5]
                    c.set(cx - 1, y, hi)
                    c.set(cx, y, wood[4])
                else:
                    c.set(cx - 1, y, wood[2])
                    c.set(cx, y, wood[1])
                c.set(cx + 1, y, wood[0])

        # Metal pivot pin at scissor crossing
        mid = span // 2
        px_x = x_left + mid
        px_y = y_top + mid
        c.set(px_x, px_y, steel[5] if is_front else steel[2])

    # 2. Recessed rear crossed oak X-legs (for 3/4 depth, visible behind & through right frame)
    draw_x_legs(9, 15, 10, is_front=False)
    draw_x_legs(30, 13, 12, is_front=False)
    # Upper rear post joining exposed right back rail
    c.vline(39, 9, 13, wood[0])
    c.vline(40, 9, 13, wood[2])
    c.vline(41, 9, 13, wood[0])

    # 3. Exposed oak table rails (back rail, right end crossbar, and front support apron)
    # Back oak support rail (exposed on right half x=35..44 where slats are rolled up)
    c.hline(35, 44, 7, wood[0])
    c.hline(35, 43, 8, wood[5])
    c.hline(36, 40, 8, wood[6])
    c.hline(35, 41, 9, wood[2])
    c.hline(35, 41, 10, wood[0])

    # Right end oak side rail connecting back rail to front rail (x=41..44, y=7..18)
    c.vline(41, 9, 16, wood[0])
    c.vline(42, 8, 16, wood[6])
    c.vline(43, 8, 16, wood[4])
    c.vline(44, 7, 18, wood[0])

    # Front oak support rail spanning under the table (x=5..44, y=15..18)
    c.hline(36, 43, 15, wood[0])
    c.hline(36, 43, 16, wood[5])
    c.hline(37, 41, 16, wood[6])
    c.hline(5, 43, 17, wood[3])
    c.hline(6, 22, 17, wood[4])
    c.hline(37, 42, 17, wood[4])
    c.hline(5, 44, 18, wood[0])
    c.set(5, 17, wood[0])

    # 4. Front crossed oak X-legs (left pair x=6..20, right pair x=28..42, y=18..29)
    draw_x_legs(7, 18, 11, is_front=True)
    draw_x_legs(29, 18, 11, is_front=True)

    # Re-establish clean oak front apron bottom outline over top of leg joints
    c.hline(5, 24, 18, wood[0])
    c.hline(37, 44, 18, wood[0])

    # 5. Unrolled left half of tabletop: 5 pale wooden slats (x=3..24, y=6..17)
    c.hline(3, 24, 6, cream[0])
    c.hline(3, 24, 17, cream[0])
    c.vline(3, 6, 17, cream[0])

    slat_starts = [4, 8, 12, 16, 20]
    for idx, sx in enumerate(slat_starts):
        in_roll_shadow = (idx == 4)
        for y in range(7, 15):
            if in_roll_shadow:
                c.set(sx, y, cream[4] if y < 11 else cream[3])
                c.set(sx + 1, y, cream[3])
                c.set(sx + 2, y, cream[2])
            else:
                c.set(sx, y, cream[6] if y < 11 else cream[5])
                c.set(sx + 1, y, cream[5])
                c.set(sx + 2, y, cream[4])

        # Subtle wood grain & strap stitch accents on pale slats
        if not in_roll_shadow:
            c.set(sx + 1, 9 + (idx % 2) * 2, cream[4])
            c.set(sx, 12 - (idx % 2), cream[6])

        # Front end-grain thickness of each slat (y=15..16)
        c.set(sx, 15, cream[3] if in_roll_shadow else cream[4])
        c.set(sx + 1, 15, cream[2] if in_roll_shadow else cream[3])
        c.set(sx + 2, 15, cream[2])
        c.set(sx, 16, cream[2] if in_roll_shadow else cream[3])
        c.set(sx + 1, 16, cream[2])
        c.set(sx + 2, 16, cream[1] if in_roll_shadow else cream[2])

        # Groove between adjacent slats
        gx = sx + 3
        if gx <= 19:
            for y in range(7, 15):
                c.set(gx, y, cream[1])
            # Webbing strap peeking in the slat gaps at y=9 and y=13
            c.set(gx, 9, wood[3])
            c.set(gx, 13, wood[3])
            c.set(gx, 15, cream[0])
            c.set(gx, 16, cream[0])

    # Transition strip at x=23..26, y=15..16 feeding flat slats smoothly into bottom of spiral roll
    c.hline(23, 26, 15, cream[3])
    c.hline(23, 27, 16, cream[2])
    c.hline(23, 27, 17, cream[0])

    # 6. Thick rolled spiral on right half: 3/4 receding cylinder top barrel (x=23..38, y=2..8)
    barrel_rows = {
        2: (28, 33),
        3: (26, 35),
        4: (25, 36),
        5: (24, 37),
        6: (23, 38),
        7: (23, 38),
        8: (23, 38),
    }
    for y, (xl, xr) in barrel_rows.items():
        for x in range(xl, xr + 1):
            if y == 2 or x == xl or x == xr or (y == 3 and x in (26, 27, 34, 35)) or (y == 4 and x in (25, 36)) or (y == 5 and x in (24, 37)):
                c.set(x, y, cream[0])
            else:
                if x <= 29:
                    c.set(x, y, cream[6])
                elif x <= 33:
                    c.set(x, y, cream[5])
                elif x <= 35:
                    c.set(x, y, cream[4])
                else:
                    c.set(x, y, cream[3])

    # Lengthwise slat seams running front-to-back along the top of the rolled cylinder
    for sx_line, y_start in ((26, 4), (29, 3), (32, 3), (35, 4)):
        for y in range(y_start, 7):
            c.set(sx_line, y, cream[2])

    # 7. Front circular face of the thick rolled spiral facing the viewer (x=23..38, y=5..18)
    disc_rows = {
        5: (28, 33),
        6: (26, 35),
        7: (25, 36),
        8: (24, 37),
        9: (23, 38),
        10: (23, 38),
        11: (23, 38),
        12: (23, 38),
        13: (23, 38),
        14: (23, 38),
        15: (24, 37),
        16: (25, 36),
        17: (26, 35),
        18: (28, 33),
    }

    # Fill spiral end-grain cross-section with top-left to bottom-right 3D shading
    for y, (xl, xr) in disc_rows.items():
        for x in range(xl, xr + 1):
            score = (x - 30.5) * 0.8 + (y - 11.5) * 0.9
            if score < -4.5:
                col = cream[6]
            elif score < -0.5:
                col = cream[5]
            elif score < 3.5:
                col = cream[4]
            else:
                col = cream[3]
            c.set(x, y, col)

    # Outer outline and front-top rim bevel of the spiral cross-section
    for x in range(28, 34):
        c.set(x, 5, cream[2])
        c.set(x, 18, cream[0])
    for x in (26, 27, 34, 35):
        c.set(x, 6, cream[2])
        c.set(x, 17, cream[0])
    c.set(25, 7, cream[1])
    c.set(36, 7, cream[2])
    c.set(25, 16, cream[2])
    c.set(36, 16, cream[0])
    c.set(24, 8, cream[0])
    c.set(37, 8, cream[0])
    c.set(24, 15, cream[3])  # Smooth bottom-left entry from flat slats
    c.set(37, 15, cream[0])
    for y in range(9, 15):
        c.set(23, y, cream[0])
        c.set(38, y, cream[0])

    # Radial slat-segment ticks across the rolled spiral ribbon
    radial_ticks = [
        (24, 11), (25, 11),
        (28, 6), (28, 7),
        (33, 6), (33, 7),
        (36, 11), (37, 11),
        (35, 15), (36, 15),
        (31, 16), (31, 17),
        (27, 12), (28, 12),
        (31, 9), (31, 10),
        (33, 12), (34, 12),
    ]
    for tx, ty in radial_ticks:
        c.set(tx, ty, cream[2])

    # Unbroken 2+ turn dark spiral coil groove with 2px pale wood spacing everywhere
    spiral_pts = [
        # Outer turn rising from flat tabletop entry
        (27, 15), (26, 14), (26, 13), (26, 12), (26, 11), (26, 10),
        (27, 9), (28, 8), (29, 8), (30, 8), (31, 8), (32, 8), (33, 8),
        (34, 9), (35, 10), (35, 11), (35, 12), (35, 13),
        (34, 14), (33, 15), (32, 15), (31, 15), (30, 15),
        # Inner turn winding into the rolled core
        (29, 14), (29, 13), (29, 12), (29, 11),
        (30, 11), (31, 11), (32, 11),
        (32, 12), (32, 13), (31, 13),
    ]
    for sx, sy in spiral_pts:
        c.set(sx, sy, cream[0])

    # Bright core highlight inside center of spiral
    c.set(30, 12, cream[5])
    c.set(31, 12, cream[4])

    return c.img


def make_trail_biscuit_satchel():
    c = PixelCanvas(32, 32)
    red = PALETTE["red"]
    cha = PALETTE["cha"]
    wood = PALETTE["wood"]
    yel = PALETTE["yellow"]
    ink = PALETTE["ink"]

    # 1. Ground contact shadows under saddlebag base (y=22..24) and spread front flap (y=28..30)
    c.hline(2, 6, 23, ink[1])
    c.hline(3, 6, 22, ink[0])
    c.hline(25, 29, 23, ink[1])
    c.hline(25, 28, 22, ink[0])

    c.hline(6, 26, 29, ink[1])
    c.hline(8, 24, 29, ink[0])
    c.hline(12, 20, 30, ink[1])
    c.hline(14, 18, 30, ink[0])

    # 2. Back rim and dark open mouth interior of the red saddlebag (y=10..14)
    # Keeping back rim at y=10 ensures all 3 biscuit holes (y=6..8) open directly to transparent air
    c.hline(4, 27, 10, red[0])
    c.hline(3, 28, 11, red[2])
    c.set(3, 11, red[0])
    c.set(28, 11, red[0])
    c.rect(3, 12, 28, 14, red[0])
    c.rect(5, 11, 26, 13, ink[0])

    # 3. Three thick ring biscuits standing edgewise above the open lip with visible holes
    def draw_ring_biscuit(x0, y0):
        # 10x11 angled 3/4 thick ring biscuit:
        # 2px top-left lit thickness edge + golden front ring face + 2x2 see-through center hole
        rows = [
            "..000000..",  # dy=0: top outline
            ".07776650.",  # dy=1: bright top-left thick rim
            "0764666540",  # dy=2: thick edge + bevel + upper ring arch
            "0756600540",  # dy=3: top outline of hole
            "06460..040",  # dy=4: 2x2 transparent hole row 1
            "06450..040",  # dy=5: 2x2 transparent hole row 2
            "0535500430",  # dy=6: bottom outline of hole
            "0535554430",  # dy=7: lower ring arch (fully visible above bag front lip)
            "0434444320",  # dy=8: lower ring thickness
            ".03343320.",  # dy=9: base tucked inside open saddlebag mouth
        ]
        for dy, pattern in enumerate(rows):
            for dx, ch in enumerate(pattern):
                px_x = x0 + dx
                px_y = y0 + dy
                if ch == ".":
                    if 4 <= dx <= 7 and 3 <= dy <= 6:
                        # Explicitly punch clear transparent center hole
                        c.set(px_x, px_y, None)
                else:
                    idx = int(ch)
                    c.set(px_x, px_y, cha[idx])

        # Subtle baked hardtack docking dots on ring face
        c.set(x0 + 4, y0 + 2, cha[4])
        c.set(x0 + 7, y0 + 3, cha[3])
        c.set(x0 + 4, y0 + 7, cha[3])
        c.set(x0 + 6, y0 + 7, cha[3])

    # Left and right biscuits drawn first, center biscuit 1px higher & slightly forward
    draw_ring_biscuit(2, 3)
    draw_ring_biscuit(20, 3)
    draw_ring_biscuit(11, 2)

    # 4. Saddlebag side D-ring strap loops (left x=1..2, right x=29..30)
    c.vline(1, 15, 17, wood[0])
    c.set(2, 15, wood[0])
    c.set(2, 16, yel[4])
    c.set(2, 17, wood[0])

    c.vline(30, 15, 17, wood[0])
    c.set(29, 15, wood[0])
    c.set(29, 16, yel[2])
    c.set(29, 17, wood[0])

    # 5. Plump red saddlebag pouch body, 3/4 left side gusset & open front lip (y=12..22)
    # Left 3/4 side gusset (x=2..6, y=11..22) catching top-left light
    c.vline(2, 12, 21, red[0])
    c.set(3, 11, red[0])
    c.set(3, 22, red[0])
    for y in range(12, 22):
        for x in range(3, 6):
            c.set(x, y, red[4] if y <= 17 else red[3])
        c.set(6, y, red[1])  # Gusset piping seam
    c.set(4, 13, red[5])
    c.set(4, 14, red[5])
    c.hline(4, 6, 22, red[0])

    # Curved open front lip overlapping the base of the 3 upright biscuits (y=12..14)
    for x in range(6, 28):
        lip_y = 12 if (x <= 7 or x >= 25) else 13
        c.set(x, lip_y, red[0])  # Crisp inner lip outline against biscuits
        if x <= 14:
            c.set(x, lip_y + 1, red[5])
        elif x <= 23:
            c.set(x, lip_y + 1, red[4])
        else:
            c.set(x, lip_y + 1, red[3])

    # Main front belly of the red saddlebag (x=7..28, y=14..21)
    for y in range(14, 22):
        for x in range(7, 28):
            lip_y = 12 if (x <= 7 or x >= 25) else 13
            if y <= lip_y + 1:
                continue
            if x >= 26 or y == 21:
                col = red[1]
            elif x >= 21 or y == 20:
                col = red[2]
            elif x <= 13 and y <= 16:
                col = red[4]
            else:
                col = red[3]
            c.set(x, y, col)

    # Right outer outline of saddlebag body
    c.vline(28, 12, 21, red[0])
    c.set(27, 22, red[0])

    # Front leather latch patch & golden catch stud (matching the unbuckled ground flap)
    c.rect(15, 17, 17, 19, wood[1])
    c.hline(15, 17, 17, wood[4])
    c.set(16, 18, yel[5])

    # 6. Loose saddlebag flap spread forward across the ground (y=21..29, x=5..27)
    flap_rows = {
        21: (7, 25),
        22: (6, 26),
        23: (6, 26),
        24: (5, 27),
        25: (5, 27),
        26: (5, 27),
        27: (6, 26),
        28: (8, 24),
    }

    for y, (xl, xr) in flap_rows.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                c.set(x, y, red[0])
            elif y == 21:
                c.set(x, y, red[1])  # Fold crease shadow at base of bag
            elif y == 22:
                c.set(x, y, red[2] if x < 21 else red[1])
            elif y == 28:
                c.set(x, y, red[0])
            elif y == 27:
                if x in (6, 7, 25, 26):
                    c.set(x, y, red[0])
                else:
                    c.set(x, y, red[2])  # Front 1px thickness bevel on ground
            else:
                # Upward-facing loose flap catching top-left light on the ground plane
                if x <= 13 and 24 <= y <= 25:
                    col = red[5] if (9 <= x <= 12 and y == 24) else red[4]
                elif x <= 19:
                    col = red[4]
                elif x <= 23:
                    col = red[3]
                else:
                    col = red[2]
                c.set(x, y, col)

    # Subtle stitched leather border dots along the spread-out flap
    for sx in range(8, 25, 2):
        if sx not in (14, 15, 16, 17, 18):
            c.set(sx, 26, red[2])

    # Leather closure strap & golden brass buckle lying flat at the front tip on the ground
    c.vline(14, 24, 26, wood[0])
    c.vline(18, 24, 26, wood[0])
    for y in range(24, 27):
        c.set(15, y, wood[5])
        c.set(16, y, wood[4])
        c.set(17, y, wood[3])

    # Brass buckle resting at y=27..29 on the ground
    c.hline(14, 18, 27, yel[4])
    c.set(14, 27, yel[0])
    c.set(15, 27, yel[5])
    c.set(18, 27, yel[0])

    c.set(14, 28, yel[0])
    c.set(15, 28, yel[4])
    c.set(16, 28, wood[3])  # Strap tongue inside buckle
    c.set(17, 28, yel[3])
    c.set(18, 28, yel[0])

    c.hline(14, 18, 29, yel[0])
    c.set(16, 29, wood[0])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pinecone-camp-kettle", (32, 32), make_pinecone_camp_kettle()),
        ("fa-rolled-slat-camp-table", (48, 32), make_rolled_slat_camp_table()),
        ("fa-trail-biscuit-satchel", (32, 32), make_trail_biscuit_satchel()),
    ]

    for sprite_id, (w, h), img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()