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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)
        self.px = self.img.load()

    def set(self, x, y, color_hex):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = hex_to_rgba(color_hex)

    def get_alpha(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y][3]
        return 0

    def hline(self, x1, x2, y, color_hex):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, color_hex)

    def vline(self, x, y1, y2, color_hex):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, color_hex)

    def rect(self, x1, y1, x2, y2, color_hex):
        self.draw.rectangle([x1, y1, x2, y2], fill=hex_to_rgba(color_hex))


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid image mode: {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Invalid size: expected {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"Disallowed RGB {(r, g, b)} at ({x}, {y})")
    if opaque == 0:
        raise ValueError("Generated empty sprite")


def draw_conical_hood(c, cx, apex_y, cone_h, top_r, bot_r, soot_seed):
    kuro = PALETTE["kuro"]
    yellow = PALETTE["yellow"]
    rng = random.Random(soot_seed)

    rim_r = bot_r + 1.1
    x_min = int(math.ceil(cx - rim_r))
    x_max = int(math.floor(cx + rim_r))

    col_bounds = {}
    for x in range(x_min, x_max + 1):
        dx = x - cx
        adx = abs(dx)
        if adx <= top_r:
            y_top = apex_y + 1
        else:
            frac = min(1.0, (adx - top_r) / max(0.5, rim_r - top_r))
            y_top = apex_y + 1 + int(round(frac * cone_h))

        nx = max(-1.0, min(1.0, dx / rim_r))
        dip = int(round(2.1 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        y_rim_bot = apex_y + 1 + cone_h + dip + 1
        col_bounds[x] = (y_top, y_rim_bot, nx, adx)

    # Cast soft 1px drop shadow onto underlying hood/cradle
    for x, (y_top, y_rim_bot, nx, adx) in col_bounds.items():
        if c.get_alpha(x, y_rim_bot + 1) == 255:
            c.set(x, y_rim_bot + 1, kuro[0])
        if c.get_alpha(x, y_top - 1) == 255 and adx > top_r + 0.5:
            c.set(x, y_top - 1, kuro[0])

    # Fill soot-black cone and flared brass rim column-by-column
    for x in range(x_min, x_max + 1):
        y_top, y_rim_bot, nx, adx = col_bounds[x]
        y_rim_mid = y_rim_bot - 1
        y_rim_top = y_rim_bot - 2
        is_outer_col = (x == x_min) or (x == x_max)

        # Ensure continuous diagonal cone outline across steeper steps
        neighbor_top = y_top
        if x > x_min and dx < 0:
            neighbor_top = max(neighbor_top, col_bounds[x - 1][0])
        if x < x_max and (x - cx) > 0:
            neighbor_top = max(neighbor_top, col_bounds[x + 1][0])

        for y in range(y_top, y_rim_top):
            if is_outer_col or y <= max(y_top, neighbor_top - 1):
                c.set(x, y, kuro[0])
            else:
                local_r = max(1.8, top_r + (bot_r - top_r) * ((y - apex_y) / max(1.0, float(cone_h))))
                u = (x - cx) / local_r
                if u < -0.72:
                    shade = 2
                elif u < -0.50:
                    shade = 4
                elif u < -0.20:
                    shade = 5
                elif u < 0.14:
                    shade = 3
                elif u < 0.48:
                    shade = 2
                else:
                    shade = 1

                # Upper-left specular iron sheen + lower flare crease + soot speckles
                if -0.46 <= u <= -0.26 and (apex_y + 2) <= y <= (apex_y + 4):
                    shade = 6
                elif y == y_rim_top - 1 and shade > 1:
                    shade -= 1
                elif rng.random() < 0.16 and shade >= 2:
                    shade -= 1

                c.set(x, y, kuro[shade])

        # Flared brass rim (3px tall curved band)
        if is_outer_col:
            c.set(x, y_rim_top, yellow[0])
            c.set(x, y_rim_mid, yellow[3] if nx < 0 else yellow[1])
            c.set(x, y_rim_bot, yellow[0])
        else:
            if nx < -0.62:
                top_b, mid_b = 3, 2
            elif nx < -0.22:
                top_b, mid_b = 5, 4
            elif nx < 0.18:
                top_b, mid_b = 4, 3
            elif nx < 0.56:
                top_b, mid_b = 3, 2
            else:
                top_b, mid_b = 2, 1

            c.set(x, y_rim_top, yellow[top_b])
            c.set(x, y_rim_mid, yellow[mid_b])
            c.set(x, y_rim_bot, yellow[0])

    # Brass rivets along flared rim
    cxi = int(round(cx))
    for rx_off in (-4, 0, 4):
        rx = cxi + rx_off
        if rx in col_bounds and x_min < rx < x_max:
            _, rbot, rnx, _ = col_bounds[rx]
            c.set(rx, rbot - 1, yellow[5] if rnx <= 0.1 else yellow[3])

    # Top 3/4 soot-black vent cap & brass neck ring
    c.hline(cxi - 1, cxi + 1, apex_y - 2, kuro[0])
    c.set(cxi - 2, apex_y - 1, kuro[0])
    c.set(cxi - 1, apex_y - 1, kuro[5])
    c.set(cxi, apex_y - 1, kuro[0])      # dark vent hole on 3/4 top disc
    c.set(cxi + 1, apex_y - 1, kuro[3])
    c.set(cxi + 2, apex_y - 1, kuro[0])

    c.set(cxi - 2, apex_y, yellow[0])
    c.set(cxi - 1, apex_y, yellow[4])
    c.set(cxi, apex_y, yellow[3])
    c.set(cxi + 1, apex_y, yellow[2])
    c.set(cxi + 2, apex_y, yellow[0])


def draw_spare_lantern_hoods():
    c = PixelCanvas(32, 32)
    wood = PALETTE["wood"]
    kuro = PALETTE["kuro"]
    ink = PALETTE["ink"]
    pave = PALETTE["pavement"]

    # Ground contact shadow
    c.hline(7, 24, 28, ink[0])
    c.hline(3, 8, 29, ink[0])
    c.hline(9, 22, 29, pave[0])
    c.hline(23, 28, 29, ink[0])
    c.hline(3, 7, 30, pave[0])
    c.hline(24, 28, 30, pave[0])

    # Low oak cradle: back rail & back corner posts (3/4 perspective)
    c.rect(4, 10, 27, 15, wood[0])
    c.hline(5, 6, 11, wood[5])
    c.hline(25, 26, 11, wood[4])
    c.hline(8, 23, 11, wood[4])
    c.hline(8, 23, 12, wood[2])

    # Interior dark cradle trough bed & bottom oak slats
    c.rect(5, 13, 26, 26, kuro[0])
    for sx1, sx2 in ((8, 11), (14, 17), (20, 23)):
        c.rect(sx1, 26, sx2, 27, wood[0])
        c.hline(sx1 + 1, sx2 - 1, 26, wood[2])
        c.hline(sx1 + 1, sx2 - 1, 27, wood[1])

    # Left oak side rail stepping forward in 3/4 view (y=12..21)
    c.rect(3, 12, 6, 15, wood[0])
    c.vline(4, 12, 14, wood[5])
    c.vline(5, 12, 14, wood[4])
    c.rect(2, 15, 6, 21, wood[0])
    c.vline(3, 15, 18, wood[6])
    c.vline(4, 15, 18, wood[5])
    c.vline(5, 16, 18, wood[2])

    # Right oak side rail stepping forward in 3/4 view (y=12..21)
    c.rect(25, 12, 28, 15, wood[0])
    c.vline(26, 12, 14, wood[3])
    c.vline(27, 12, 14, wood[4])
    c.rect(25, 15, 29, 21, wood[0])
    c.vline(26, 16, 18, wood[2])
    c.vline(27, 15, 18, wood[4])
    c.vline(28, 15, 18, wood[5])

    # Dark hollow under-skirts of back hoods resting inside cradle
    c.rect(6, 15, 11, 21, kuro[1])
    c.vline(7, 16, 21, kuro[2])
    c.rect(20, 15, 25, 21, kuro[0])
    c.vline(21, 16, 20, kuro[1])

    # Three soot-black conical hoods overlapping like scales (2 back, 1 center-front)
    draw_conical_hood(c, cx=10.0, apex_y=4, cone_h=7, top_r=1.6, bot_r=6.1, soot_seed=101)
    draw_conical_hood(c, cx=21.0, apex_y=4, cone_h=7, top_r=1.6, bot_r=6.1, soot_seed=202)
    draw_conical_hood(c, cx=15.5, apex_y=9, cone_h=8, top_r=1.8, bot_r=7.4, soot_seed=303)

    # Front corner posts (x=2..6 and x=25..29, y=19..28)
    c.rect(2, 19, 6, 28, wood[0])
    c.hline(3, 5, 20, wood[6])
    c.set(5, 20, wood[5])
    for py in range(21, 28):
        c.set(3, py, wood[5] if py < 26 else wood[4])
        c.set(4, py, wood[4] if py < 26 else wood[3])
        c.set(5, py, wood[3] if py < 26 else wood[2])

    c.rect(25, 19, 29, 28, wood[0])
    c.hline(26, 28, 20, wood[4])
    c.set(26, 20, wood[5])
    for py in range(21, 28):
        c.set(26, py, wood[3] if py < 26 else wood[2])
        c.set(27, py, wood[2])
        c.set(28, py, wood[1])

    # Front oak crossbar (y=22..26, clearly below all three flared brass rims)
    c.hline(6, 25, 22, wood[6])
    c.hline(17, 25, 22, wood[5])
    c.hline(6, 15, 23, wood[5])
    c.hline(16, 25, 23, wood[4])
    # Wood grain highlights on top plane
    c.set(10, 22, wood[5])
    c.set(19, 22, wood[6])

    # Front face of crossbar (y=24..25) + bottom outline (y=26)
    c.hline(6, 13, 24, wood[4])
    c.hline(14, 21, 24, wood[3])
    c.hline(22, 25, 24, wood[2])
    c.hline(6, 14, 25, wood[3])
    c.hline(15, 25, 25, wood[2])
    # Wood grain & joinery pegs
    c.hline(11, 14, 24, wood[3])
    c.hline(18, 21, 25, wood[1])
    c.set(4, 24, wood[6])
    c.set(4, 25, wood[2])
    c.set(27, 24, wood[4])
    c.set(27, 25, wood[1])
    c.hline(6, 25, 26, wood[0])

    return c.img


def draw_giants_clay_whistle():
    c = PixelCanvas(32, 16)
    aka = PALETTE["aka"]
    cha = PALETTE["cha"]
    ink = PALETTE["ink"]
    pave = PALETTE["pavement"]

    # Ground contact shadow under broad resting belly & overhanging blunt mouthpiece
    c.hline(3, 8, 13, pave[0])
    c.hline(7, 28, 14, ink[0])
    c.hline(10, 26, 15, pave[0])

    # Boulder-sized ocarina chamber row spans (y -> (x_left, x_right))
    body_spans = {
        1: (13, 22),
        2: (10, 25),
        3: (9, 27),
        4: (8, 28),
        5: (7, 29),
        6: (7, 30),
        7: (7, 30),
        8: (7, 30),
        9: (7, 30),
        10: (7, 30),
        11: (8, 29),
        12: (9, 28),
        13: (11, 26),
        14: (13, 24),
    }

    # Mask for boulder body + blunt left mouthpiece (x=1..8, y=5..11)
    mask = set()
    for y, (xl, xr) in body_spans.items():
        for x in range(xl, xr + 1):
            mask.add((x, y))

    mouth_spans = {
        5: (2, 8),
        6: (1, 8),
        7: (1, 8),
        8: (1, 8),
        9: (1, 8),
        10: (1, 8),
        11: (2, 8),
    }
    for y, (xl, xr) in mouth_spans.items():
        for x in range(xl, xr + 1):
            mask.add((x, y))

    # Shade boulder body & blunt mouthpiece in 3/4 top-down view
    for (x, y) in sorted(mask):
        is_outline = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in mask:
                is_outline = True
                break

        if is_outline:
            c.set(x, y, aka[0])
            continue

        if x <= 8 and 6 <= y <= 10:
            # Blunt mouthpiece pointing left: clear top plane (y=6..7) + front face (y=8..10)
            if x == 2:
                # 3/4 left blunt tip bevel
                c.set(x, y, aka[5] if y <= 7 else aka[3])
            elif x == 8:
                # Sculpted clay collar ridge joining mouthpiece to boulder chamber
                c.set(x, y, aka[4] if y <= 7 else (aka[3] if y <= 9 else aka[2]))
            else:
                if y == 6:
                    c.set(x, y, aka[6])
                elif y == 7:
                    c.set(x, y, aka[5])
                elif y == 8:
                    c.set(x, y, aka[4])
                elif y == 9:
                    c.set(x, y, aka[3])
                else:
                    c.set(x, y, aka[2])
        else:
            # Main boulder chamber: broad 3/4 domed top (y=2..7) + heavy rounded front belly (y=8..13)
            nx = (x - 18.5) / 11.5
            ny = (y - 7.5) / 6.5
            # Top-left lighting vector
            light = -0.38 * nx - 0.72 * ny
            if y <= 7:
                # Domed top surface
                if light > 0.34:
                    shade = 6
                elif light > 0.05:
                    shade = 5
                else:
                    shade = 4
                if 12 <= x <= 16 and y in (2, 3) and light > 0.42:
                    shade = 7
            elif y == 8:
                # Shoulder equator catching top light on left-center
                shade = 5 if x <= 20 else (4 if x <= 26 else 3)
            else:
                # Thick rounded front terracotta belly
                if y == 9:
                    shade = 4 if x <= 22 else (3 if x <= 27 else 2)
                elif y == 10:
                    shade = 4 if x <= 16 else (3 if x <= 24 else 2)
                elif y == 11:
                    shade = 3 if x <= 18 else (2 if x <= 25 else 1)
                elif y == 12:
                    shade = 2 if x <= 19 else 1
                else:
                    shade = 1
            c.set(x, y, aka[shade])

    # Blunt mouthpiece windway / blowhole slot on left blunt face
    c.set(1, 8, aka[0])
    c.set(2, 8, ink[0])
    c.set(2, 7, aka[2])
    c.set(2, 9, aka[5])

    # Subtle carved earthen band & boulder clay mineral flecks across front belly
    for gx in range(11, 27, 3):
        c.set(gx, 9, aka[5] if gx < 21 else aka[4])
        c.set(gx + 1, 10, cha[3] if gx < 22 else aka[2])
    c.set(15, 11, cha[4])
    c.set(23, 7, cha[5])
    c.set(10, 7, aka[6])

    # Three dark acoustic holes across the domed top plane
    holes = [(12, 5), (18, 4), (24, 5)]
    for hx, hy in holes:
        # Upper-left recessed clay lip
        c.set(hx, hy - 1, aka[2])
        c.set(hx + 1, hy - 1, aka[3])
        c.set(hx - 1, hy, aka[3])
        # Deep 2x2 dark hole core
        c.set(hx, hy, ink[0])
        c.set(hx + 1, hy, ink[0])
        c.set(hx, hy + 1, ink[0])
        c.set(hx + 1, hy + 1, aka[0])
        # Lower-right sunlit clay rim bevel
        c.set(hx, hy + 2, aka[6])
        c.set(hx + 1, hy + 2, aka[7] if hx <= 18 else aka[6])
        c.set(hx + 2, hy + 1, aka[6])

    return c.img


def draw_cave_felt_water_carrier():
    c = PixelCanvas(32, 32)
    wood = PALETTE["wood"]
    blue = PALETTE["blue"]
    ibushi = PALETTE["ibushi"]
    straw = PALETTE["straw"]
    ink = PALETTE["ink"]
    pave = PALETTE["pavement"]

    # Soft opaque contact shadows under back feet, front feet, and low bulging sling
    c.hline(3, 6, 23, pave[0])
    c.hline(25, 28, 23, pave[0])
    c.hline(1, 6, 29, ink[0])
    c.hline(25, 30, 29, ink[0])
    c.hline(2, 5, 30, pave[0])
    c.hline(26, 29, 30, pave[0])
    c.hline(10, 21, 29, ink[0])
    c.hline(11, 20, 30, pave[0])

    # 1. Back A-frame legs, back crossbar & 3/4 side wooden stretchers
    for y in range(6, 23):
        t = (y - 6) / 16.0
        lx = int(round(9 - 6.0 * t))
        rx = 31 - lx
        # Back-left leg
        c.set(lx, y, wood[0])
        c.set(lx + 1, y, wood[3] if y < 18 else wood[2])
        c.set(lx + 2, y, wood[0])
        # Back-right leg
        c.set(rx - 2, y, wood[0])
        c.set(rx - 1, y, wood[2] if y < 16 else wood[1])
        c.set(rx, y, wood[0])
    c.hline(3, 5, 22, wood[0])
    c.hline(26, 28, 22, wood[0])

    # Back top rail behind flask neck
    c.rect(9, 6, 22, 8, wood[0])
    c.hline(10, 21, 7, wood[3])

    # Left & right 3/4 side stretchers connecting back legs to front legs
    c.rect(4, 16, 7, 18, wood[0])
    c.hline(5, 6, 17, wood[5])
    c.rect(24, 16, 27, 18, wood[0])
    c.hline(25, 26, 17, wood[4])

    # 2. Broad blue flask (mouth y=5..7, broad upper dome y=8..10, wide belly y=14..22)
    flask_spans = {
        6: (11, 20),
        7: (11, 20),
        8: (10, 21),
        9: (8, 23),
        10: (7, 24),
        11: (7, 24),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (7, 24),
        20: (7, 24),
        21: (8, 23),
    }
    for y, (xl, xr) in flask_spans.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr or (y == 6 and x in (11, 20)):
                c.set(x, y, blue[0])
                continue
            nx = (x - 15.5) / 9.5
            ny = (y - 14.0) / 8.0
            dist_hl = math.hypot(nx + 0.42, ny + 0.32)
            if dist_hl < 0.25:
                shade = 5
            elif dist_hl < 0.56:
                shade = 4
            elif dist_hl < 0.92:
                shade = 3
            elif dist_hl < 1.25:
                shade = 2
            else:
                shade = 1
            # Cast shadow directly beneath front crossbar
            if y == 15 and shade > 1:
                shade -= 1
            c.set(x, y, blue[shade])

    # Thick rolled blue flask lip at y=6..7 around cork base
    c.hline(12, 14, 6, blue[4])
    c.hline(17, 19, 6, blue[2])
    c.set(12, 7, blue[5])
    c.hline(13, 15, 7, blue[4])
    c.hline(16, 17, 7, blue[3])
    c.hline(18, 19, 7, blue[2])
    c.hline(12, 19, 8, blue[2])
    c.hline(12, 14, 8, blue[4])

    # Crisp glossy window highlight on lower broad blue belly
    c.set(10, 16, blue[5])
    c.set(11, 16, blue[5])
    c.set(10, 17, blue[5])
    c.set(10, 18, blue[4])

    # 3. Cork stopper clearly ABOVE the crossbar (y=2..6, x=13..18)
    c.hline(14, 17, 2, straw[0])
    c.set(13, 3, straw[0])
    c.set(14, 3, straw[5])
    c.set(15, 3, straw[5])
    c.set(16, 3, straw[4])
    c.set(17, 3, straw[4])
    c.set(18, 3, straw[0])

    c.set(13, 4, straw[0])
    c.set(14, 4, straw[4])
    c.set(15, 4, straw[4])
    c.set(16, 4, straw[3])
    c.set(17, 4, straw[4])
    c.set(18, 4, straw[0])

    c.set(13, 5, straw[0])
    c.set(14, 5, straw[3])
    c.set(15, 5, straw[3])
    c.set(16, 5, straw[2])
    c.set(17, 5, straw[1])
    c.set(18, 5, straw[0])

    c.set(14, 6, straw[2])
    c.set(15, 6, straw[2])
    c.set(16, 6, straw[1])
    c.set(17, 6, straw[0])

    # 4. Thick gray felt sling cradling the flask & bulging low between the front feet
    # Side felt suspension straps descending from crossbar (y=15..19)
    for y in range(15, 20):
        # Left strap hugging outer flank of flask
        c.set(7, y, ibushi[0])
        c.set(8, y, ibushi[5])
        c.set(9, y, ibushi[3])
        c.set(10, y, blue[0])
        # Right strap hugging outer flank of flask
        c.set(21, y, blue[0])
        c.set(22, y, ibushi[4])
        c.set(23, y, ibushi[2])
        c.set(24, y, ibushi[0])

    # Bulging felt belly spans (y=19..29, bulging down to y=29 between front feet x=1..5 and x=26..30)
    sling_spans = {
        19: (7, 24),
        20: (7, 24),
        21: (7, 24),
        22: (7, 24),
        23: (7, 24),
        24: (7, 24),
        25: (8, 23),
        26: (8, 23),
        27: (9, 22),
        28: (10, 21),
        29: (12, 19),
    }

    for x in range(7, 25):
        nx = (x - 15.5) / 8.5
        # Curved U-cutout top of sling pocket so broad blue flask belly shows above it
        rim_y = 18 + int(round(2.2 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        for y in range(rim_y, 30):
            if y not in sling_spans:
                continue
            xl, xr = sling_spans[y]
            if x < xl or x > xr:
                continue

            # Bottom/side outline of bulging felt sling
            next_xl, next_xr = sling_spans.get(y + 1, (99, -1))
            if y == 29 or x == xl or x == xr or x < next_xl or x > next_xr:
                c.set(x, y, ibushi[0])
                continue

            if y == rim_y:
                # Crisp dark upper lip seam against blue flask
                c.set(x, y, ibushi[1])
            elif y in (rim_y + 1, rim_y + 2):
                # Thick cushioned rolled gray felt collar
                if nx < -0.15:
                    c.set(x, y, ibushi[6])
                elif nx < 0.35:
                    c.set(x, y, ibushi[5])
                else:
                    c.set(x, y, ibushi[4])
            elif y == rim_y + 3:
                # Stitched collar seam groove
                is_stitch = (x % 3 == 0)
                c.set(x, y, ibushi[1] if is_stitch else ibushi[3])
            else:
                # Heavy rounded wool-felt belly shaded from top-left
                ny = (y - 23.5) / 5.5
                light = -0.45 * nx - 0.55 * ny
                if light > 0.24:
                    shade = 5
                elif light > -0.02:
                    shade = 4
                elif light > -0.28:
                    shade = 3
                elif light > -0.52:
                    shade = 2
                else:
                    shade = 1
                # Tension fold highlights radiating from strap corners
                if (x - y == -12 or x - y == -13) and 22 <= y <= 25:
                    shade = min(6, shade + 1)
                c.set(x, y, ibushi[shade])

    # 5. Squat front wooden A-frame legs & wide-set blocky front feet
    for y in range(7, 26):
        t = (y - 7) / 18.0
        lx = int(round(7 - 5.2 * t))
        rx = 31 - lx

        # Left slanted A-frame leg (4px wide, sunlit 3/4 outer-top bevel)
        c.set(lx, y, wood[0])
        c.set(lx + 1, y, wood[6] if y < 17 else wood[5])
        c.set(lx + 2, y, wood[4] if y < 20 else wood[3])
        c.set(lx + 3, y, wood[0])

        # Right slanted A-frame leg (4px wide, shaded right side)
        c.set(rx - 3, y, wood[0])
        c.set(rx - 2, y, wood[4] if y < 17 else wood[3])
        c.set(rx - 1, y, wood[2])
        c.set(rx, y, wood[0])

    # Flat-cut 3/4 timber tops of the squat A-frame legs (y=6..7)
    c.hline(7, 10, 6, wood[0])
    c.hline(8, 9, 7, wood[6])
    c.hline(21, 24, 6, wood[0])
    c.hline(22, 23, 7, wood[5])

    # Sturdy front-left foot (x=1..5, y=26..28)
    c.rect(1, 26, 5, 28, wood[0])
    c.set(2, 26, wood[5])
    c.set(3, 26, wood[5])
    c.set(4, 26, wood[4])
    c.set(2, 27, wood[4])
    c.set(3, 27, wood[3])
    c.set(4, 27, wood[2])

    # Sturdy front-right foot (x=26..30, y=26..28)
    c.rect(26, 26, 30, 28, wood[0])
    c.set(27, 26, wood[4])
    c.set(28, 26, wood[3])
    c.set(29, 26, wood[2])
    c.set(27, 27, wood[3])
    c.set(28, 27, wood[2])
    c.set(29, 27, wood[1])

    # 6. Horizontal front crossbar (y=10..14) + gray felt strap loops wrapping over it
    c.hline(6, 25, 10, wood[0])
    c.hline(7, 16, 11, wood[6])
    c.hline(17, 24, 11, wood[5])
    c.hline(7, 15, 12, wood[5])
    c.hline(16, 24, 12, wood[4])
    c.hline(7, 15, 13, wood[3])
    c.hline(16, 24, 13, wood[2])
    c.hline(6, 25, 14, wood[0])
    c.set(6, 11, wood[0])
    c.set(6, 12, wood[0])
    c.set(6, 13, wood[0])
    c.set(25, 11, wood[0])
    c.set(25, 12, wood[0])
    c.set(25, 13, wood[0])

    # Joinery pegs where crossbar meets A-frame legs
    c.set(7, 12, wood[6])
    c.set(7, 13, wood[1])
    c.set(24, 12, wood[4])
    c.set(24, 13, wood[1])

    # Felt sling straps wrapping cleanly over the crossbar (x=8..10 and x=21..23)
    for sx1, sx2, is_left in ((8, 10, True), (21, 23, False)):
        c.hline(sx1, sx2, 10, ibushi[0])
        c.set(sx1, 11, ibushi[0])
        c.set(sx1 + 1, 11, ibushi[6] if is_left else ibushi[5])
        c.set(sx2, 11, ibushi[0])

        c.set(sx1, 12, ibushi[0])
        c.set(sx1 + 1, 12, ibushi[5] if is_left else ibushi[4])
        c.set(sx2, 12, ibushi[0])

        c.set(sx1, 13, ibushi[0])
        c.set(sx1 + 1, 13, ibushi[4] if is_left else ibushi[3])
        c.set(sx2, 13, ibushi[0])

        c.set(sx1, 14, ibushi[0])
        c.set(sx1 + 1, 14, ibushi[3] if is_left else ibushi[2])
        c.set(sx2, 14, ibushi[0])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = str(pathlib.Path(sys.argv[1]))
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-spare-lantern-hoods", (32, 32), draw_spare_lantern_hoods()),
        ("fa-giants-clay-whistle", (32, 16), draw_giants_clay_whistle()),
        ("fa-cave-felt-water-carrier", (32, 32), draw_cave_felt_water_carrier()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()