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


ALLOWED_RGB = {
    (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
    for shades in PALETTE.values()
    for h in shades
}


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


class SpriteCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def hline(self, x1, x2, y, color):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.put(x, y, color)

    def vline(self, x, y1, y2, color):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.put(x, y, color)

    def rect(self, x1, y1, x2, y2, color):
        self.draw.rectangle([x1, y1, x2, y2], fill=color)

    def fill_ellipse(self, cx, cy, rx, ry, color):
        for y in range(self.h):
            for x in range(self.w):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.put(x, y, color)

    def interior_outline(self, mask, outline_color):
        for x, y in mask:
            if (
                (x - 1, y) not in mask
                or (x + 1, y) not in mask
                or (x, y - 1) not in mask
                or (x, y + 1) not in mask
            ):
                self.put(x, y, outline_color)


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
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in palette")


def draw_berry_tart_trampoline():
    """32x16: Taut raspberry-red jumping mat spanning fluted tart-shell rim on three stubby biscuit feet."""
    cv = SpriteCanvas(32, 16)
    cx = 15.5

    # 1. Soft ground contact shadow and deep dark gap beneath the front tart edge
    cv.fill_ellipse(cx, 13.4, 12.6, 2.2, c("asphalt", 1))
    cv.fill_ellipse(cx, 13.2, 10.6, 1.9, c("ink", 0))
    cv.hline(8, 23, 12, c("ink", 0))
    cv.hline(8, 23, 13, c("ink", 0))
    cv.hline(9, 22, 14, c("ink", 0))

    # 2. Three stubby biscuit feet (front-left, recessed back-center, front-right)
    # Recessed center-back foot (x=14..17, y=11..14), leaving dark shadow y=15 below & wide gaps x=9..13, 18..22
    for y in range(11, 14):
        cv.put(14, y, c("cha", 0))
        cv.put(15, y, c("cha", 4))
        cv.put(16, y, c("cha", 3))
        cv.put(17, y, c("cha", 0))
    cv.hline(14, 17, 14, c("cha", 0))

    # Front-left stubby biscuit foot (x=4..8, y=10..15)
    for y in range(10, 15):
        cv.put(4, y, c("cha", 0))
        cv.put(5, y, c("cha", 6))
        cv.put(6, y, c("cha", 5))
        cv.put(7, y, c("cha", 4))
        cv.put(8, y, c("cha", 0))
    cv.put(4, 14, c("asphalt", 1))
    cv.put(5, 14, c("cha", 0))
    cv.put(6, 14, c("cha", 5))
    cv.put(7, 14, c("cha", 4))
    cv.put(8, 14, c("cha", 0))
    cv.hline(5, 7, 15, c("cha", 0))

    # Front-right stubby biscuit foot (x=23..27, y=10..15), shaded slightly darker
    for y in range(10, 15):
        cv.put(23, y, c("cha", 0))
        cv.put(24, y, c("cha", 4))
        cv.put(25, y, c("cha", 3))
        cv.put(26, y, c("cha", 2))
        cv.put(27, y, c("cha", 0))
    cv.put(23, 14, c("cha", 0))
    cv.put(24, 14, c("cha", 3))
    cv.put(25, 14, c("cha", 2))
    cv.put(26, 14, c("cha", 0))
    cv.put(27, 14, c("asphalt", 1))
    cv.hline(24, 26, 15, c("cha", 0))

    # 3. Fluted tart-shell rim (top plane y=0..8 + front fluted wall down to y=11)
    top_cy = 4.3
    top_rx = 14.3
    top_ry = 4.2

    tart_mask = set()
    top_mask = set()
    for x in range(1, 31):
        nx = (x - cx) / top_rx
        if abs(nx) > 1.0:
            continue
        half_h = top_ry * math.sqrt(max(0.0, 1.0 - nx * nx))
        # Subtle fluted scallop modulation along top and front lip
        flute_bump = 0.25 if (x % 3 == 1) else 0.0
        y_min = max(0, int(round(top_cy - half_h - flute_bump * 0.6)))
        y_top_max = int(round(top_cy + half_h + flute_bump * 0.5))
        wall_depth = int(round(3.1 * math.sqrt(max(0.0, 1.0 - 0.65 * nx * nx))))
        y_wall_max = min(11, y_top_max + wall_depth)

        for y in range(y_min, y_top_max + 1):
            top_mask.add((x, y))
            tart_mask.add((x, y))
        for y in range(y_top_max + 1, y_wall_max + 1):
            tart_mask.add((x, y))

    # Shade front fluted wall first, then top pastry rim
    for x, y in tart_mask:
        phase = x % 3  # 0: lit flute crest, 1: mid slope, 2: flute crease
        if (x, y) not in top_mask:
            if x < 12:
                sh = 6 if phase == 0 else (5 if phase == 1 else 3)
            elif x <= 20:
                sh = 5 if phase == 0 else (4 if phase == 1 else 2)
            else:
                sh = 4 if phase == 0 else (3 if phase == 1 else 1)
            cv.put(x, y, c("cha", sh))
        else:
            ang = math.atan2((y - top_cy) * 3.0, x - cx)
            crest = math.cos(ang * 12.0) > 0.15
            light_bias = -((x - cx) / 14.0) * 0.6 - ((y - top_cy) / 4.5) * 0.4
            if light_bias > 0.25:
                sh = 7 if crest else 6
            elif light_bias > -0.15:
                sh = 6 if crest else 5
            else:
                sh = 5 if crest else 4
            cv.put(x, y, c("cha", sh))

    # Outline entire tart shell with darkest pastry ramp color cha[0]
    cv.interior_outline(tart_mask, c("cha", 0))

    # Extra crisp flute highlights on front-left crust ridges
    for fx in (4, 7, 10, 13):
        cv.put(fx, 8, c("cha", 7))
        cv.put(fx, 9, c("cha", 6))
    cv.put(6, 1, c("cream", 5))
    cv.put(9, 1, c("cream", 5))

    # 4. Recessed spring groove & taut raspberry-red jumping mat
    channel_mask = set()
    mat_mask = set()
    for y in range(1, 9):
        for x in range(3, 29):
            dx_c = (x - cx) / 11.4
            dy_c = (y - 4.3) / 2.85
            if dx_c * dx_c + dy_c * dy_c <= 1.0:
                channel_mask.add((x, y))
            dx_m = (x - cx) / 10.3
            dy_m = (y - 4.4) / 2.25
            if dx_m * dx_m + dy_m * dy_m <= 1.0:
                mat_mask.add((x, y))

    for x, y in channel_mask - mat_mask:
        cv.put(x, y, c("maple", 0))
        # Tiny taut trampoline spring hooks bridging pastry rim and berry mat
        if (x + y * 2) % 3 == 0:
            hook_col = c("cream", 5) if (x < 17 and y <= 5) else c("steel", 4)
            cv.put(x, y, hook_col)

    for x, y in mat_mask:
        # Top-left lit taut raspberry surface shading
        d_light = (x - 8.5) * 0.08 + (y - 2.8) * 0.22
        if d_light < 0.45:
            col = c("red", 3)
        elif d_light < 0.95:
            col = c("maple", 3)
        elif d_light < 1.35:
            col = c("red", 2)
        else:
            col = c("maple", 2)
        cv.put(x, y, col)

    # Taut surface sheen on top-left of mat
    for sx, sy in ((8, 3), (9, 3), (10, 3), (7, 4), (8, 4)):
        if (sx, sy) in mat_mask:
            cv.put(sx, sy, c("pink", 3))
    cv.put(9, 3, c("pink", 4))

    # Foreshortened 3/4 center trampoline bounce-ring marker
    for tx, ty in ((15, 3), (16, 3)):
        cv.put(tx, ty, c("pink", 4))
    for tx, ty in ((13, 4), (18, 4), (13, 5), (18, 5)):
        cv.put(tx, ty, c("pink", 3))
    for tx, ty in ((15, 6), (16, 6)):
        cv.put(tx, ty, c("pink", 2))

    return cv.img


def draw_acorn_sand_timer():
    """32x32: Two broad brown acorn caps enclosing an hourglass of violet sand, flat base & bent stem."""
    cv = SpriteCanvas(32, 32)
    cx = 15.5

    # 1. Soft opaque contact shadow under the flat-seated lower cap
    cv.fill_ellipse(cx, 29.2, 11.8, 1.7, c("asphalt", 1))
    cv.fill_ellipse(cx, 29.0, 9.6, 1.2, c("ink", 0))

    # 2. Back half of lower acorn cap's hollow cup rim (cradling lower glass bulb)
    back_rim_mask = set()
    for y in range(20, 25):
        for x in range(4, 28):
            dx = (x - cx) / 11.6
            dy = (y - 22.8) / 2.6
            if dx * dx + dy * dy <= 1.0:
                back_rim_mask.add((x, y))
    for x, y in back_rim_mask:
        if x <= 7:
            cv.put(x, y, c("wood", 5))
        elif x >= 24:
            cv.put(x, y, c("wood", 3))
        elif x < 16:
            cv.put(x, y, c("wood", 1))
        else:
            cv.put(x, y, c("wood", 2))
    cv.interior_outline(back_rim_mask, c("wood", 0))

    # 3. Glass hourglass bulbs + violet sand
    bulb_half_widths = {
        11: 7.5,
        12: 8.5,
        13: 8.5,
        14: 7.5,
        15: 6.5,
        16: 4.5,
        17: 2.5,
        18: 2.5,
        19: 4.5,
        20: 6.5,
        21: 7.5,
        22: 8.5,
        23: 8.5,
        24: 7.5,
    }

    for y, hw in bulb_half_widths.items():
        xl = int(round(cx - hw))
        xr = int(round(cx + hw))
        # Glass interior shading
        for x in range(xl + 1, xr):
            rel = (x - (xl + 1)) / max(1, (xr - 1) - (xl + 1))
            if rel < 0.22:
                gcol = c("glass", 4)
            elif rel < 0.55:
                gcol = c("glass", 3)
            elif rel < 0.82:
                gcol = c("glass", 2)
            else:
                gcol = c("glass", 3) if x == xr - 1 else c("glass", 1)
            cv.put(x, y, gcol)

    # Upper bulb violet sand (with 3/4 elliptical sunken top pool at y=13..14)
    for y in range(13, 17):
        hw = bulb_half_widths[y]
        xl = int(round(cx - hw)) + 1
        xr = int(round(cx + hw)) - 1
        if y == 13:
            xl += 1
            xr -= 1
        for x in range(xl, xr + 1):
            rel = (x - xl) / max(1, xr - xl)
            if y == 13:
                # 3/4 top surface of sand funnel
                if 14 <= x <= 17:
                    scol = c("ink", 2)
                elif x < 14:
                    scol = c("white", 1) if x <= 11 else c("navy", 5)
                else:
                    scol = c("white", 0) if x <= 19 else c("rooftile", 1)
            else:
                grain = (x + y) % 2 == 0
                if rel < 0.22:
                    scol = c("white", 2) if grain else c("white", 1)
                elif rel < 0.45:
                    scol = c("navy", 5) if grain else c("white", 0)
                elif rel < 0.68:
                    scol = c("pink", 2) if grain else c("concrete", 1)
                elif rel < 0.86:
                    scol = c("rooftile", 1) if grain else c("ink", 2)
                else:
                    scol = c("ink", 1)
            cv.put(x, y, scol)

    # Falling stream of violet sand through the waist (y=17..19)
    cv.put(15, 17, c("white", 2))
    cv.put(16, 17, c("rooftile", 1))
    cv.put(15, 18, c("white", 1))
    cv.put(16, 18, c("ink", 2))
    cv.put(15, 19, c("white", 2))
    cv.put(16, 19, c("pink", 2))

    # Lower bulb conical mound of violet sand (y=20..24)
    cone_bounds = {
        20: (14, 17),
        21: (12, 19),
        22: (10, 21),
        23: (8, 23),
        24: (9, 22),
    }
    for y, (sxl, sxr) in cone_bounds.items():
        for x in range(sxl, sxr + 1):
            rel = (x - sxl) / max(1, sxr - sxl)
            grain = (x * 3 + y) % 2 == 0
            if rel < 0.20:
                scol = c("white", 2) if grain else c("white", 1)
            elif rel < 0.42:
                scol = c("navy", 5) if grain else c("white", 0)
            elif rel < 0.65:
                scol = c("pink", 2) if grain else c("concrete", 1)
            elif rel < 0.85:
                scol = c("rooftile", 1) if grain else c("ink", 2)
            else:
                scol = c("ink", 1)
            cv.put(x, y, scol)

    # Glass outlines and crisp curved specular highlights
    for y, hw in bulb_half_widths.items():
        xl = int(round(cx - hw))
        xr = int(round(cx + hw))
        cv.put(xl, y, c("glass", 1))
        cv.put(xr, y, c("glass", 0))

    for gx, gy, gcol in (
        (8, 12, c("white", 6)),
        (8, 13, c("glass", 6)),
        (9, 14, c("glass", 6)),
        (10, 15, c("glass", 5)),
        (14, 17, c("glass", 5)),
        (11, 19, c("glass", 6)),
        (10, 20, c("white", 6)),
        (9, 21, c("glass", 6)),
        (8, 22, c("glass", 5)),
    ):
        cv.put(gx, gy, gcol)

    # 4. Lower broad brown acorn cap front body, seated flat at y=29
    lower_cap_rows = {
        23: [(4, 6), (25, 27)],
        24: [(4, 27)],
        25: [(4, 27)],
        26: [(4, 27)],
        27: [(5, 26)],
        28: [(6, 25)],
        29: [(8, 23)],
    }
    lower_mask = set()
    for y, spans in lower_cap_rows.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                if y == 24 and 10 <= x <= 21:
                    continue
                lower_mask.add((x, y))
    # Fill front curved lip dip across center at y=24..25
    for x in range(10, 22):
        lower_mask.add((x, 25))

    for x, y in lower_mask:
        scale_bump = (x + y) % 2 == 0
        rel_x = (x - 4) / 23.0
        if y == 25 and 7 <= x <= 18:
            # Rolled front lip highlight
            sh = 6 if x <= 13 else 5
        elif rel_x < 0.30:
            sh = 6 if scale_bump else 4
        elif rel_x < 0.62:
            sh = 5 if scale_bump else 3
        elif rel_x < 0.85:
            sh = 4 if scale_bump else 2
        else:
            sh = 2 if scale_bump else 1
        cv.put(x, y, c("wood", sh))

    cv.interior_outline(lower_mask, c("wood", 0))

    # 5. Upper broad brown acorn cap (3/4 scaly dome y=4..10 + overhanging rim y=10..12)
    upper_cap_bounds = {
        4: (10, 21),
        5: (7, 24),
        6: (6, 25),
        7: (5, 26),
        8: (4, 27),
        9: (4, 27),
        10: (4, 27),
        11: (5, 26),
        12: (8, 23),
    }
    upper_mask = set()
    for y, (x1, x2) in upper_cap_bounds.items():
        for x in range(x1, x2 + 1):
            upper_mask.add((x, y))

    for x, y in upper_mask:
        scale_bump = (x + y) % 2 == 0
        d_tl = math.hypot((x - 10.5) / 9.5, (y - 6.2) / 4.2)
        if y >= 11:
            # Overhanging rolled rim front face
            if x < 13:
                sh = 6 if scale_bump else 4
            elif x < 20:
                sh = 5 if scale_bump else 3
            else:
                sh = 3 if scale_bump else 1
        else:
            if d_tl < 0.55:
                sh = 6 if scale_bump else 5
            elif d_tl < 1.05:
                sh = 5 if scale_bump else 4
            elif d_tl < 1.55:
                sh = 4 if scale_bump else 3
            else:
                sh = 3 if scale_bump else 2
        cv.put(x, y, c("wood", sh))
        if d_tl < 0.42 and scale_bump and y <= 8:
            cv.put(x, y, c("cedar", 5))

    cv.interior_outline(upper_mask, c("wood", 0))

    # Cast 1px under-cap shadow onto top of glass bulb
    for x in range(9, 23):
        cv.put(x, 13, c("glass", 1) if x < 16 else c("glass", 0))
    cv.put(9, 13, c("glass", 6))

    # Stem socket dimple in middle of upper cap's 3/4 top plane
    for sx in range(13, 18):
        cv.put(sx, 7, c("wood", 2))
    cv.put(14, 6, c("wood", 1))
    cv.put(17, 6, c("wood", 1))

    # Bent woody stem rising from (15..16, 6) and bending right to (21..22, 3..4)
    stem_mask = {
        (14, 6), (15, 6), (16, 6), (17, 6),
        (14, 5), (15, 5), (16, 5), (17, 5),
        (14, 4), (15, 4), (16, 4), (17, 4),
        (14, 3), (15, 3), (16, 3), (17, 3), (18, 3), (19, 3), (20, 3), (21, 3), (22, 3),
        (15, 2), (16, 2), (17, 2), (18, 2), (19, 2), (20, 2), (21, 2),
        (16, 1), (17, 1), (18, 1), (19, 1), (20, 1),
        (20, 4), (21, 4), (22, 4),
    }
    for x, y in stem_mask:
        cv.put(x, y, c("darkwood", 3))
    cv.interior_outline(stem_mask, c("darkwood", 0))
    # Highlight top-left bend and cut tip of stem
    for sx, sy in ((15, 5), (15, 4), (15, 3), (16, 2), (17, 2), (18, 2), (19, 2)):
        cv.put(sx, sy, c("darkwood", 5))
    for sx, sy in ((16, 5), (16, 4), (16, 3), (20, 2), (20, 3)):
        cv.put(sx, sy, c("darkwood", 4))
    cv.put(15, 6, c("darkwood", 4))
    cv.put(16, 6, c("darkwood", 3))
    cv.put(21, 3, c("cedar", 5))

    return cv.img


def draw_buttercup_handbell_cart():
    """32x32: Large inverted yellow buttercup swinging from forked handle of 2-wheeled twig cart, orange clapper above axle."""
    cv = SpriteCanvas(32, 32)

    # 1. Ground contact shadows under both wheels and softly beneath suspended cart/bell (leaving y=28 air gap under axle)
    cv.rect(1, 29, 7, 30, c("asphalt", 1))
    cv.rect(2, 29, 6, 30, c("ink", 0))
    cv.rect(24, 29, 30, 30, c("asphalt", 1))
    cv.rect(25, 29, 29, 30, c("ink", 0))
    cv.hline(9, 22, 30, c("asphalt", 1))
    cv.hline(12, 19, 30, c("ink", 0))
    cv.hline(13, 18, 29, c("asphalt", 1))

    # 2. Horizontal twig axle (y=25..27, x=6..25) connecting left & right wheel hubs
    cv.hline(6, 25, 25, c("wood", 0))
    cv.hline(6, 25, 27, c("wood", 0))
    for x in range(6, 26):
        sh = 6 if x < 12 else (5 if x < 18 else 4)
        cv.put(x, 26, c("wood", sh))
    # Rustic twine lashings where fork arms bind to the axle
    for lx in (7, 8, 23, 24):
        cv.put(lx, 26, c("cedar", 5) if lx < 16 else c("cedar", 4))

    # 3. Forked twig handle (arching up from axle lashings x=6..8 & x=23..25 to Y-junction y=4 and 3/4 handle grip y=1..3)
    fork_mask = set()
    # Left & right vertical-curved fork prongs (leaving x=8 and x=23 clear so bell at x=9..22 swings freely!)
    for y in range(9, 26):
        lx_shift = 0 if y < 22 else 1
        rx_shift = 0 if y < 22 else -1
        for dx in range(3):
            fork_mask.add((5 + lx_shift + dx, y))
            fork_mask.add((24 + rx_shift + dx, y))

    # Converging Y-fork arch above the bell (y=4..8)
    y_arch = {
        8: [(6, 8), (23, 25)],
        7: [(7, 9), (22, 24)],
        6: [(8, 11), (20, 23)],
        5: [(10, 14), (17, 21)],
        4: [(12, 19)],
    }
    for y, spans in y_arch.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                fork_mask.add((x, y))

    # 3/4 angled twig handle shaft & crossbar pull-grip at top-right (y=1..3)
    handle_spans = {
        3: [(15, 20), (22, 24)],
        2: [(17, 25)],
        1: [(19, 24)],
    }
    for y, spans in handle_spans.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                fork_mask.add((x, y))

    for x, y in fork_mask:
        sh = 6 if (x < 16 and y < 18) else (5 if x < 21 else 4)
        cv.put(x, y, c("wood", sh))
    cv.interior_outline(fork_mask, c("wood", 0))

    # Ensure crisp continuous twig core highlights along fork arms & handle grip
    for y in range(10, 22):
        cv.put(6, y, c("wood", 6) if y < 16 else c("wood", 5))
        cv.put(25, y, c("wood", 4) if y < 16 else c("wood", 3))
    cv.put(7, 22, c("wood", 5))
    cv.put(7, 23, c("wood", 5))
    cv.put(7, 24, c("wood", 5))
    cv.put(24, 22, c("wood", 3))
    cv.put(24, 23, c("wood", 3))
    cv.put(24, 24, c("wood", 3))
    for hx, hy in ((7, 8), (8, 7), (9, 6), (10, 6), (11, 5), (12, 5), (13, 5), (14, 4), (15, 4), (16, 4), (17, 3), (18, 3), (19, 2), (20, 2), (21, 2), (22, 2), (23, 2)):
        cv.put(hx, hy, c("wood", 6) if hx < 19 else c("cedar", 5))
    for hx, hy in ((22, 6), (21, 6), (20, 5), (19, 5), (18, 5), (17, 4), (18, 4)):
        cv.put(hx, hy, c("wood", 4))

    # Tiny woodland sprout leaf on left twig knot for unmistakable twig material read
    cv.put(4, 11, c("foliage", 0))
    cv.put(3, 10, c("foliage", 0))
    cv.put(4, 10, c("foliage", 6))
    cv.put(3, 11, c("foliage", 4))

    # Suspension ring under Y-crotch (x=15..16, y=5..6) holding the buttercup
    cv.put(15, 5, c("cedar", 5))
    cv.put(16, 5, c("wood", 4))
    cv.put(14, 5, c("wood", 0))
    cv.put(17, 5, c("wood", 0))

    # 4. Two 3D spoked twig wheels in 3/4 view (left x=1..6, right x=25..30, y=18..29)
    def draw_wheel(x0, is_left):
        w_mask = set()
        for y in range(18, 30):
            for x in range(x0, x0 + 6):
                if y in (18, 29) and x in (x0, x0 + 5):
                    continue
                w_mask.add((x, y))
        for x, y in w_mask:
            cv.put(x, y, c("wood", 4 if is_left else 3))
        cv.interior_outline(w_mask, c("wood", 0))

        # 3/4 outer tire thickness highlight & spoked inner wheel face
        if is_left:
            for y in range(19, 29):
                cv.put(x0 + 1, y, c("wood", 6 if y <= 22 else (5 if y <= 25 else 3)))
            cv.put(x0 + 2, 19, c("wood", 6))
            cv.put(x0 + 3, 19, c("wood", 5))
            # Spoke gaps & hub aligned with axle (y=24..26)
            for gx, gy in ((x0 + 3, 20), (x0 + 2, 21), (x0 + 4, 22), (x0 + 2, 27), (x0 + 3, 27)):
                cv.put(gx, gy, c("wood", 1))
            cv.put(x0 + 2, 24, c("cedar", 5))
            cv.put(x0 + 3, 24, c("wood", 5))
            cv.put(x0 + 2, 25, c("wood", 5))
            cv.put(x0 + 3, 25, c("wood", 4))
        else:
            for y in range(19, 29):
                cv.put(x0 + 4, y, c("wood", 4 if y <= 21 else (3 if y <= 25 else 2)))
            cv.put(x0 + 2, 19, c("wood", 6))
            cv.put(x0 + 3, 19, c("wood", 5))
            for gx, gy in ((x0 + 2, 20), (x0 + 3, 21), (x0 + 1, 22), (x0 + 2, 27), (x0 + 3, 27)):
                cv.put(gx, gy, c("wood", 1))
            cv.put(x0 + 2, 24, c("wood", 5))
            cv.put(x0 + 3, 24, c("cedar", 4))
            cv.put(x0 + 2, 25, c("wood", 4))
            cv.put(x0 + 3, 25, c("wood", 3))

    draw_wheel(1, True)
    draw_wheel(25, False)

    # 5. Orange clapper hanging from bell mouth at y=20..23 (leaving row y=24 clear right above y=25 axle)
    clapper_mask = set()
    for y in range(20, 24):
        for x in range(13, 19):
            if y in (20, 23) and x in (13, 18):
                continue
            clapper_mask.add((x, y))
    for x, y in clapper_mask:
        cv.put(x, y, c("orange", 3))
    cv.interior_outline(clapper_mask, c("orange", 0))
    # Bright spherical volume on orange clapper
    cv.put(14, 21, c("orange", 5))
    cv.put(15, 21, c("orange", 4))
    cv.put(16, 21, c("orange", 3))
    cv.put(17, 21, c("orange", 2))
    cv.put(14, 22, c("orange", 4))
    cv.put(15, 22, c("orange", 3))
    cv.put(16, 22, c("orange", 2))
    cv.put(17, 22, c("orange", 1))
    cv.put(15, 20, c("orange", 3))
    cv.put(16, 20, c("orange", 2))

    # 6. Large inverted yellow buttercup bell (y=7..19, x=9..22)
    bell_bounds = {
        7: (12, 19),
        8: (11, 20),
        9: (10, 21),
        10: (10, 21),
        11: (10, 21),
        12: (10, 21),
        13: (9, 22),
        14: (9, 22),
        15: (9, 22),
        16: (9, 22),
        17: (9, 22),
        18: (9, 22),
    }
    bell_mask = set()
    for y, (x1, x2) in bell_bounds.items():
        for x in range(x1, x2 + 1):
            bell_mask.add((x, y))
    # Three scalloped overlapping buttercup petal lobes at y=19
    for x in (10, 11, 12, 14, 15, 16, 17, 19, 20, 21):
        bell_mask.add((x, 19))

    for x, y in bell_mask:
        # 3/4 rounded top dome (y=7..12) + 3 overlapping front petals (y=13..19)
        if y <= 12:
            d_shine = math.hypot((x - 13.0) / 4.2, (y - 9.8) / 2.6)
            if d_shine < 0.75:
                sh = 5
            elif x < 17:
                sh = 4
            elif x < 20:
                sh = 3
            else:
                sh = 2
        else:
            if x <= 12:
                sh = 5 if x == 10 else 4
            elif x == 13:
                sh = 2  # Left overlapping petal crease
            elif x <= 17:
                sh = 5 if x == 14 else (4 if x <= 16 else 3)
            elif x == 18:
                sh = 1  # Right overlapping petal crease
            else:
                sh = 3 if x == 19 else (2 if x == 20 else 1)
        cv.put(x, y, c("yellow", sh))

    cv.interior_outline(bell_mask, c("yellow", 0))
    # Dark bell interior notches peeking between scalloped petals at y=19
    cv.put(13, 19, c("orange", 0))
    cv.put(18, 19, c("orange", 0))

    # 7. Green 3/4 calyx / sepal cap crowning the inverted buttercup (y=6..10)
    calyx_mask = {
        (14, 6), (15, 6), (16, 6), (17, 6),
        (12, 7), (13, 7), (14, 7), (15, 7), (16, 7), (17, 7), (18, 7), (19, 7),
        (11, 8), (12, 8), (13, 8), (14, 8), (15, 8), (16, 8), (17, 8), (18, 8), (19, 8), (20, 8),
        (11, 9), (12, 9), (15, 9), (16, 9), (19, 9), (20, 9),
    }
    for x, y in calyx_mask:
        if x <= 14:
            fsh = 6 if y == 7 else 5
        elif x <= 17:
            fsh = 4
        else:
            fsh = 3 if y == 7 else 2
        cv.put(x, y, c("foliage", fsh))
    # Outer top outline of green calyx in foliage[0], lower sepal tips outlined softly against yellow
    for gx, gy in ((14, 6), (15, 6), (16, 6), (17, 6), (12, 7), (13, 7), (18, 7), (19, 7), (11, 8), (20, 8), (11, 9), (20, 9)):
        cv.put(gx, gy, c("foliage", 0))
    cv.put(15, 6, c("foliage", 5))
    cv.put(16, 6, c("foliage", 4))
    cv.put(13, 8, c("foliage", 6))
    cv.put(15, 9, c("foliage", 4))
    cv.put(16, 9, c("foliage", 2))

    return cv.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-berry-tart-trampoline", (32, 16), draw_berry_tart_trampoline()),
        ("fa-acorn-sand-timer", (32, 32), draw_acorn_sand_timer()),
        ("fa-buttercup-handbell-cart", (32, 32), draw_buttercup_handbell_cart()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()