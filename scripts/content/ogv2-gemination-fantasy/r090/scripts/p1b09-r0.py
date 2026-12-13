import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(1337)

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


def hex_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_valid_rgb():
    valid = set()
    for shades in PALETTE.values():
        for h in shades:
            c = hex_rgba(h)
            valid.add((c[0], c[1], c[2]))
    return valid


def c(ramp, idx):
    return hex_rgba(PALETTE[ramp][idx])


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def bline(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        px(img, x, y, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def rect_fill(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def draw_wizards_twist_cabinet():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Violet cabinet wood & plum grain tones
    v0 = c("ink", 0)       # #1a1226 outline
    v1 = c("ink", 1)       # #2b203f deep violet shadow
    v2 = c("ink", 2)       # #3d2f52 mid-dark violet
    v3 = c("concrete", 1)  # #544c68 mid violet
    v4 = c("navy", 4)      # #5a68a8 rich arcane violet-indigo
    v5 = c("white", 0)     # #6e6a84 lit violet plane
    v6 = c("navy", 5)      # #8690c4 bright lavender-violet bevel
    v7 = c("white", 1)     # #9490a4 specular highlight
    vp = c("pink", 1)      # #6a3050 warm plum woodgrain

    # Gold trim & upper drawer edging
    g0 = c("yellow", 0)
    g1 = c("yellow", 1)
    g2 = c("yellow", 2)
    g3 = c("yellow", 3)
    g4 = c("yellow", 4)
    g5 = c("yellow", 5)

    # Opaque floor contact shadow
    sh0 = c("asphalt", 0)
    sh1 = c("pavement", 0)

    # 1. Ground contact shadow under all four feet and base
    hline(img, 3, 28, 40, sh1)
    rect_fill(img, 2, 41, 29, 44, sh1)
    rect_fill(img, 4, 41, 27, 44, sh0)
    hline(img, 4, 27, 45, sh1)
    hline(img, 4, 9, 45, sh0)
    hline(img, 22, 27, 45, sh0)
    hline(img, 5, 8, 46, sh1)
    hline(img, 23, 26, 46, sh1)

    # 2. Rear feet peeking out at sides in 3/4 view (feet #1 and #2)
    # Rear-left foot
    rect_fill(img, 2, 38, 4, 41, v0)
    px(img, 3, 39, v5)
    px(img, 4, 39, v3)
    px(img, 3, 40, v3)
    px(img, 4, 40, v2)
    # Rear-right foot
    rect_fill(img, 27, 38, 29, 41, v0)
    px(img, 27, 39, v2)
    px(img, 28, 39, v2)
    px(img, 27, 40, v1)
    px(img, 28, 40, v1)

    # 3. Square lower cabinet 3/4 top deck (peeks out at square corners beneath twisted waist)
    draw.polygon([(6, 24), (25, 24), (27, 27), (4, 27)], fill=v4, outline=v0)
    for y in range(25, 27):
        hline(img, 6, 13, y, v5)
        hline(img, 14, 20, y, v3)
        hline(img, 21, 25, y, v2)
    px(img, 5, 26, v6)

    # 4. Square lower cabinet front body & two horizontal lower drawers
    rect_fill(img, 4, 27, 27, 41, v0)
    # Horizontal top molding ledge of lower square cabinet
    hline(img, 5, 13, 27, v6)
    hline(img, 14, 20, 27, v5)
    hline(img, 21, 26, 27, v3)
    px(img, 5, 27, g4)
    px(img, 26, 27, g2)

    # Vertical side stiles of lower cabinet
    vline(img, 5, 28, 40, v5)
    vline(img, 6, 28, 40, v3)
    vline(img, 25, 28, 40, v2)
    vline(img, 26, 28, 40, v1)
    rect_fill(img, 7, 28, 24, 40, v2)
    hline(img, 6, 25, 28, v1)

    # Horizontal Lower Drawer 1 (y = 29..33)
    hline(img, 7, 16, 29, v5)
    hline(img, 17, 23, 29, v3)
    vline(img, 7, 29, 32, v5)
    hline(img, 7, 24, 33, v0)
    vline(img, 24, 29, 33, v0)
    for y in range(30, 33):
        hline(img, 8, 12, y, v4)
        hline(img, 13, 18, y, v3)
        hline(img, 19, 23, y, v2)
    px(img, 10, 31, vp)
    px(img, 11, 31, vp)
    px(img, 20, 30, vp)
    # Center gold pull on Lower Drawer 1
    px(img, 15, 31, g5)
    px(img, 16, 31, g3)
    px(img, 15, 32, g0)
    px(img, 16, 32, g0)

    # Divider rail between lower drawers (y = 34)
    hline(img, 6, 13, 34, v4)
    hline(img, 14, 20, 34, v3)
    hline(img, 21, 25, 34, v2)

    # Horizontal Lower Drawer 2 (y = 35..39)
    hline(img, 7, 15, 35, v4)
    hline(img, 16, 23, 35, v3)
    vline(img, 7, 35, 38, v4)
    hline(img, 7, 24, 39, v0)
    vline(img, 24, 35, 39, v0)
    for y in range(36, 39):
        hline(img, 8, 13, y, v3)
        hline(img, 14, 19, y, v2)
        hline(img, 20, 23, y, v1)
    px(img, 9, 37, vp)
    px(img, 10, 37, vp)
    px(img, 18, 36, vp)
    # Center gold pull on Lower Drawer 2
    px(img, 15, 37, g4)
    px(img, 16, 37, g2)
    px(img, 15, 38, g0)
    px(img, 16, 38, g0)

    # Bottom rail & scalloped apron gap
    hline(img, 5, 13, 40, v3)
    hline(img, 14, 21, 40, v2)
    hline(img, 22, 26, 40, v1)
    hline(img, 9, 22, 41, v0)
    px(img, 9, 42, v0)
    px(img, 10, 42, sh0)
    px(img, 21, 42, sh0)
    px(img, 22, 42, v0)

    # Front feet (feet #3 and #4)
    # Front-left foot (x = 4..8, y = 41..45)
    rect_fill(img, 4, 41, 8, 45, v0)
    vline(img, 5, 41, 43, v5)
    vline(img, 6, 41, 43, v3)
    vline(img, 7, 41, 43, v2)
    px(img, 5, 44, g4)
    px(img, 6, 44, g3)
    px(img, 7, 44, g1)

    # Front-right foot (x = 23..27, y = 41..45)
    rect_fill(img, 23, 41, 27, 45, v0)
    vline(img, 24, 41, 43, v3)
    vline(img, 25, 41, 43, v2)
    vline(img, 26, 41, 43, v1)
    px(img, 24, 44, g3)
    px(img, 25, 44, g2)
    px(img, 26, 44, g1)

    # 5. Twisting middle torso (y = 17..26): diagonal torsion facets sweeping sideways
    for y in range(17, 27):
        t = (y - 17) / 9.0
        xl = int(round(3 + 3.2 * math.sin(t * math.pi * 0.72)))
        xr = int(round(28 - 2.8 * math.sin(t * math.pi * 0.78)))

        r1 = xl + 2 + int(round(4.5 * t))
        r2 = xl + 6 + int(round(6.0 * t))
        r3 = xl + 11 + int(round(6.0 * t))

        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                col = v0
            elif x == xl + 1:
                col = v6
            elif x < r1:
                col = v5
            elif x == r1:
                col = v2
            elif x == r1 + 1:
                col = v5
            elif x < r2:
                col = v4 if (x + y) % 3 != 0 else vp
            elif x == r2:
                col = v1
            elif x == r2 + 1:
                col = v3
            elif x < r3:
                col = v2
            elif x == r3:
                col = v0
            else:
                col = v1
            px(img, x, y, col)

        if y == 26:
            for x in range(xl + 1, xr):
                px(img, x, y, v1 if x < 16 else v0)

    # 6. Twisted upper cabinet section (y = 2..23)
    # 3/4 rotated top plane vertices: Back(11,2), Left(2,8), Front(20,14), Right(29,8)
    top_poly = [(11, 2), (29, 8), (20, 14), (2, 8)]
    draw.polygon(top_poly, fill=v5, outline=v0)

    # Shade top plane with top-left light gradient and inset decorative panel
    for y in range(3, 14):
        for x in range(3, 29):
            if img.getpixel((x, y)) == v5:
                if x + y > 28:
                    px(img, x, y, v3)
                elif x + y > 22:
                    px(img, x, y, v4)

    # Inset decorative bevel on rotated top lid
    inset_poly = [(11, 4), (25, 8), (20, 12), (6, 8)]
    bline(img, 11, 4, 6, 8, v2)
    bline(img, 11, 4, 25, 8, v2)
    bline(img, 6, 8, 20, 12, v6)
    bline(img, 25, 8, 20, 12, v3)
    # Top-left rim highlight along rotated lid
    bline(img, 10, 3, 3, 8, v7)
    bline(img, 3, 8, 19, 13, v6)
    # Gold corner studs on rotated top plane
    px(img, 11, 4, g4)
    px(img, 6, 8, g5)
    px(img, 20, 12, g3)
    px(img, 25, 8, g2)
    # Clean outer outline of top lid
    bline(img, 11, 2, 2, 8, v0)
    bline(img, 2, 8, 20, 14, v0)
    bline(img, 20, 14, 29, 8, v0)
    bline(img, 11, 2, 29, 8, v0)

    # Diagonal Front-Left Face (x = 2..20) containing the Gold-Edged Upper Drawer
    for x in range(2, 21):
        yt = 8 + (x - 2) // 3
        yb = yt + 9
        for y in range(yt, yb + 1):
            if x == 2 or y == yt or y == yb:
                px(img, x, y, v0)
            elif x == 3:
                px(img, x, y, v6 if y < yt + 6 else v5)
            elif x == 20:
                px(img, x, y, v5)
            elif y == yt + 1:
                px(img, x, y, v5 if x < 13 else v4)
            elif y == yb - 1:
                px(img, x, y, v2)
            else:
                px(img, x, y, v3)
        # Cast shadow directly beneath overhanging diagonal upper face onto twisted waist
        if yb + 1 <= 26:
            px(img, x, yb + 1, v0 if x > 5 else v1)

    # Gold-Edged Diagonal Upper Drawer (x = 4..18, sloping at exact 3:1 diagonal across lower drawers)
    for x in range(4, 19):
        yt = 8 + (x - 2) // 3
        dt = yt + 2
        db = yt + 7
        for y in range(dt, db + 1):
            if x == 4:
                px(img, x, y, g5 if y == dt else g4)
            elif x == 18:
                px(img, x, y, g3 if y == dt else g1)
            elif y == dt:
                px(img, x, y, g5 if x < 9 else (g4 if x < 15 else g3))
            elif y == db:
                px(img, x, y, g3 if x < 10 else (g2 if x < 15 else g1))
            else:
                # Violet drawer interior inside gold edging
                if y == dt + 1:
                    px(img, x, y, v4 if x < 13 else v3)
                elif y == db - 1:
                    px(img, x, y, v2)
                else:
                    px(img, x, y, vp if x in (7, 8, 14) else v3)
        # Crisp dark gold shadow line directly under bottom gold edge
        px(img, x, db + 1, g0)
    # Dark gold outline seam at right edge of diagonal drawer
    vline(img, 19, 13 + 2, 13 + 7, g0)

    # Gleaming gold pull in center of diagonal upper drawer (around x = 10..12)
    px(img, 10, 15, g4)
    px(img, 11, 15, g5)
    px(img, 12, 15, g3)
    px(img, 10, 16, g0)
    px(img, 11, 16, g2)
    px(img, 12, 16, g0)

    # Angled Right Side Face of twisted upper cabinet (x = 21..29), shaded darker
    for x in range(21, 30):
        yt = int(round(14 - (x - 20) * 6.0 / 9.0))
        yb = yt + 9
        for y in range(yt, yb + 1):
            if x == 29 or y == yt or y == yb:
                px(img, x, y, v0)
            elif 22 <= x <= 27 and (yt + 2) <= y <= (yb - 2):
                # Recessed side panel
                if y == yt + 2 or x == 22:
                    px(img, x, y, v0)
                else:
                    px(img, x, y, v2)
            else:
                px(img, x, y, v1)
        if yb + 1 <= 25 and x < 29:
            px(img, x, yb + 1, v0)

    return img


def draw_comet_handbell():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Silver bell metallic ramp
    s0 = c("steel", 0)      # #1c1c2c dark steel outline
    s1 = c("steel", 1)      # #30303f deep steel shadow
    s2 = c("steel", 2)      # #484a58 dark steel
    s3 = c("steel", 3)      # #646874 mid-dark steel
    s4 = c("steel", 4)      # #848a92 mid-light silver
    s5 = c("steel", 5)      # #a8aeb0 bright silver
    s6 = c("steel", 6)      # #cdd2d0 polished silver
    s7 = c("white", 6)      # #fcfaf4 pure specular gleam
    cw3 = c("coolwhite", 3) # #c4cad6 cool sky reflection

    # Gold star handle ramp
    g0 = c("yellow", 0)     # #4a3020 dark gold outline
    g1 = c("yellow", 1)     # #7a5420 dark gold thickness
    g2 = c("yellow", 2)     # #aa8024 mid gold
    g3 = c("yellow", 3)     # #d4ac38 bright gold
    g4 = c("yellow", 4)     # #ecd060 lit gold top face
    g5 = c("yellow", 5)     # #f8eca0 specular gold gleam

    # Contact shadow
    sh0 = c("asphalt", 0)
    sh1 = c("pavement", 0)

    # 1. Soft opaque contact shadow beneath broad mouth-down bell rim (cx = 12, x = 2..22)
    for y in range(25, 31):
        for x in range(2, 24):
            nx = (x - 12.5) / 10.8
            ny = (y - 27.3) / 3.2
            d = nx * nx + ny * ny
            if d <= 0.72:
                px(img, x, y, sh0)
            elif d <= 1.0:
                px(img, x, y, sh1)

    # 2. Broad silver bell resting mouth-down in 3/4 view (x = 2..22, y = 13..28)
    # Profile half-widths by row from crown (y=13) down to flared skirt (y=24)
    row_spans = {
        13: (9, 15),
        14: (7, 17),
        15: (6, 18),
        16: (5, 19),
        17: (5, 19),
        18: (4, 20),
        19: (4, 20),
        20: (4, 20),
        21: (3, 21),
        22: (3, 21),
        23: (2, 22),
        24: (2, 22),
    }

    # Compute 3/4 elliptical bottom curve y_bot(x) for mouth-down rim (x = 2..22)
    y_bot = {}
    for x in range(2, 23):
        dx = abs(x - 12.0) / 10.3
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_bot[x] = int(round(23.7 + 4.4 * arc))

    # Determine top y for each column x = 2..22
    y_top_col = {}
    for x in range(2, 23):
        ys = [yr for yr, (xl, xr) in row_spans.items() if xl <= x <= xr]
        y_top_col[x] = min(ys)

    # Fill bell body with cylindrical + 3/4 dome top-left silver lighting
    for x in range(2, 23):
        yt = y_top_col[x]
        yb = y_bot[x]
        # Normalized horizontal position across bell (-1.0 left .. +1.0 right)
        u = (x - 12.0) / 10.0
        for y in range(yt, yb + 1):
            # Vertical zone: dome top plane (y <= 18), mid waist, flared rim (yb-2 .. yb)
            is_rim_lip = (y == yb - 1)
            is_rim_crease = (y == yb - 2)
            is_waist_band = (y == yb - 6)

            if x == 2 or x == 22 or y == yb:
                col = s0
            elif y == yt:
                col = s0
            else:
                # Check if pixel is on left/right outer silhouette of upper dome
                xl_row, xr_row = row_spans.get(y, (2, 22))
                if x == xl_row or x == xr_row:
                    col = s0
                elif is_rim_lip:
                    # Rolled mouth-down silver rim shelf catching strong 3/4 top light
                    if u < -0.55:
                        col = s5
                    elif u < -0.05:
                        col = s7
                    elif u < 0.35:
                        col = s6
                    elif u < 0.70:
                        col = s4
                    else:
                        col = s2
                elif is_rim_crease:
                    col = s3 if u < -0.2 else (s2 if u < 0.45 else s1)
                elif is_waist_band:
                    # Subtle engraved decorative ring following 3/4 ellipse curvature
                    if u < -0.25:
                        col = cw3
                    elif u < 0.25:
                        col = s3
                    else:
                        col = s1
                else:
                    # Main silver dome & skirt shading (light from top-left + right bounce light)
                    dome_boost = 0.18 if y <= 17 else (0.08 if y <= 19 else 0.0)
                    lit = -u + dome_boost
                    if u > 0.72 and x < xr_row - 1:
                        col = s2  # subtle metallic bounce reflection near right edge
                    elif lit > 0.62:
                        col = s6
                    elif lit > 0.36:
                        col = s7 if (15 <= y <= 19 and 6 <= x <= 9) else cw3
                    elif lit > 0.12:
                        col = s5
                    elif lit > -0.18:
                        col = s4
                    elif lit > -0.48:
                        col = s3
                    elif lit > -0.72:
                        col = s2
                    else:
                        col = s1
            px(img, x, y, col)

    # Extra crisp specular gleam streak on upper-left 3/4 dome surface
    px(img, 8, 15, s7)
    px(img, 7, 16, s7)
    px(img, 8, 16, s7)
    px(img, 7, 17, s7)
    px(img, 6, 18, s6)

    # Cast shadow from gold star collar onto silver dome crown
    hline(img, 12, 16, 15, s2)
    px(img, 14, 15, s1)
    px(img, 15, 15, s1)
    px(img, 16, 14, s1)

    # 3. Gold collar / ferrule mounting star handle onto bell crown (x = 9..15, y = 12..14)
    hline(img, 10, 14, 12, g0)
    hline(img, 9, 15, 13, g0)
    hline(img, 10, 14, 14, g0)
    px(img, 10, 13, g4)
    px(img, 11, 13, g5)
    px(img, 12, 13, g3)
    px(img, 13, 13, g2)
    px(img, 14, 13, g1)
    px(img, 11, 14, g3)
    px(img, 12, 14, g2)
    px(img, 13, 14, g1)

    # 4. Tilted 3D Gold Star Handle with Two Swept-Back Points extending beyond bell rim (x > 22)
    star_top = [
        (10, 1),   # Top-left tilted star point
        (14, 4),   # Upper inner valley
        (22, 3),   # Upper swept-back arm mid-arch
        (30, 3),   # Upper swept-back point tip (extends 8px past bell rim x=22)
        (23, 5),   # Upper swept-back arm underside
        (17, 6),   # Deep V-cleft upper corner
        (17, 7),   # Deep V-cleft lower corner
        (23, 9),   # Lower swept-back arm top curve
        (29, 11),  # Lower swept-back point tip (extends 7px past bell rim x=22)
        (21, 11),  # Lower swept-back arm underside
        (15, 9),   # Lower-right inner valley
        (12, 12),  # Bottom stem point anchored into gold collar
        (9, 9),    # Lower-left inner valley
        (4, 7),    # Left tilted star point (stays inside bell left rim x=2)
        (9, 5),    # Upper-left inner valley
    ]

    # Extruded 3D thickness layers (+2px on main hub, +1px across swept-back points) for 3/4 view
    star_thick_deep = [
        (x, y + (1 if x >= 22 else 2)) for (x, y) in star_top
    ]
    star_thick_mid = [(x, y + 1) for (x, y) in star_top]

    draw.polygon(star_thick_deep, fill=g0, outline=g0)
    draw.polygon(star_thick_mid, fill=g1, outline=g0)
    # Warm mid-gold on left-facing extruded thickness
    bline(img, 4, 8, 9, 10, g2)
    bline(img, 9, 10, 12, 12, g2)

    # Top plane of tilted gold star handle (clearly visible 3/4 top face)
    draw.polygon(star_top, fill=g4, outline=g0)

    # Faceted gold shading, comet ridges, and specular highlights on star top face
    bline(img, 10, 2, 12, 6, g5)
    bline(img, 5, 7, 11, 7, g5)
    bline(img, 12, 6, 27, 4, g5)
    bline(img, 14, 5, 28, 4, g4)
    bline(img, 13, 7, 26, 10, g4)
    bline(img, 14, 8, 27, 11, g3)
    bline(img, 10, 8, 12, 11, g3)

    # Crisp gold tips on both swept-back points so they read razor-sharp past x=22
    px(img, 28, 3, g0)
    px(img, 29, 3, g4)
    px(img, 30, 3, g0)
    px(img, 28, 4, g3)
    px(img, 29, 4, g0)

    px(img, 27, 10, g0)
    px(img, 27, 11, g4)
    px(img, 28, 11, g3)
    px(img, 29, 11, g0)
    px(img, 27, 12, g1)
    px(img, 28, 12, g0)

    # Central raised star jewel/boss gleam
    px(img, 11, 6, g5)
    px(img, 12, 6, g5)
    px(img, 11, 7, g5)
    px(img, 12, 7, g4)
    px(img, 13, 7, g3)

    return img


def draw_rainbow_candle_stump():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    # Violet flame ramp
    vf1 = c("ink", 1)       # #2b203f dark violet flame outline
    vf2 = c("ink", 2)       # #3d2f52 deep violet flame tip
    vf3 = c("pink", 1)      # #6a3050 warm plum-violet edge
    vf4 = c("navy", 4)      # #5a68a8 rich violet body
    vf5 = c("navy", 5)      # #8690c4 bright lavender-violet
    vf6 = c("white", 3)     # #d0ccd4 pale lilac inner glow
    vf7 = c("white", 6)     # #fcfaf4 hot inner core
    wick = c("darkwood", 0) # #140c14 charred wick

    # Blue top wax pool & deep blue front drip
    bl0 = c("blue", 0)      # #101a40 darkest blue outline
    bl1 = c("blue", 1)      # #1c3068 deep blue drip core & shadow
    bl2 = c("blue", 2)      # #2c4c90 rich mid-deep blue
    bl3 = c("blue", 3)      # #4470b0 bright top wax blue
    bl4 = c("blue", 4)      # #6c98cc sky blue highlight & drip glint
    bl5 = c("blue", 5)      # #a0c0e0 top-left wax rim gleam

    # Broad emerald green band
    gr0 = c("green", 0)
    gr1 = c("green", 1)
    gr2 = c("green", 2)
    gr3 = c("green", 3)
    gr4 = c("green", 4)
    gr5 = c("green", 5)

    # Broad golden yellow band
    yl0 = c("yellow", 0)
    yl1 = c("yellow", 1)
    yl2 = c("yellow", 2)
    yl3 = c("yellow", 3)
    yl4 = c("yellow", 4)
    yl5 = c("yellow", 5)

    # Lower warm red/coral band & flat spread-out wax foot
    rd0 = c("red", 0)
    rd1 = c("red", 1)
    rd2 = c("red", 2)
    rd3 = c("red", 3)
    rd4 = c("red", 4)
    rd5 = c("red", 5)

    # Ground contact shadow
    sh0 = c("asphalt", 0)
    sh1 = c("pavement", 0)

    # Row 15: Opaque contact shadow under flat wax foot
    px(img, 2, 15, sh1)
    hline(img, 3, 12, 15, sh0)
    px(img, 13, 15, sh1)

    # Rows 12..14: Broad flat wax foot (x = 1..14) around squat base (x = 3..12)
    # Row 14: Flat bottom edge of wax foot
    px(img, 1, 14, sh1)
    px(img, 2, 14, rd0)
    px(img, 3, 14, rd2)
    px(img, 4, 14, rd3)
    px(img, 5, 14, rd3)
    px(img, 6, 14, rd2)
    px(img, 7, 14, rd2)
    px(img, 8, 14, rd1)
    px(img, 9, 14, rd1)
    px(img, 10, 14, rd1)
    px(img, 11, 14, rd0)
    px(img, 12, 14, rd0)
    px(img, 13, 14, rd0)
    px(img, 14, 14, sh0)

    # Row 13: Wide flat wax foot shelf & lower red band
    px(img, 1, 13, rd0)
    px(img, 2, 13, rd5)
    px(img, 3, 13, rd4)
    px(img, 4, 13, rd4)
    px(img, 5, 13, rd5)
    px(img, 6, 13, rd4)
    px(img, 7, 13, rd3)
    px(img, 8, 13, rd3)
    px(img, 9, 13, rd2)
    px(img, 10, 13, rd2)
    px(img, 11, 13, rd1)
    px(img, 12, 13, rd2)
    px(img, 13, 13, rd1)
    px(img, 14, 13, rd0)

    # Row 12: Back rim of flat wax foot flaring out + red band on cylinder
    px(img, 2, 12, rd0)
    px(img, 3, 12, rd4)
    px(img, 4, 12, rd4)
    px(img, 5, 12, rd5)
    px(img, 6, 12, rd4)
    px(img, 7, 12, rd3)
    px(img, 8, 12, rd3)
    px(img, 9, 12, rd2)
    px(img, 10, 12, rd2)
    px(img, 11, 12, rd1)
    px(img, 12, 12, rd2)
    px(img, 13, 12, rd0)

    # Rows 10..11: Broad Yellow band (x = 3..12)
    for y, left_c, hi_c in [(10, yl4, yl5), (11, yl3, yl4)]:
        px(img, 3, y, yl0)
        px(img, 4, y, left_c)
        px(img, 5, y, hi_c)
        px(img, 6, y, yl4)
        px(img, 7, y, yl3)
        px(img, 8, y, yl3)
        px(img, 9, y, yl3)
        px(img, 10, y, yl2)
        px(img, 11, y, yl1)
        px(img, 12, y, yl0)

    # Rows 8..9: Broad Green band (x = 3..12)
    for y, left_c, hi_c in [(8, gr4, gr5), (9, gr3, gr4)]:
        px(img, 3, y, gr0)
        px(img, 4, y, left_c)
        px(img, 5, y, hi_c)
        px(img, 6, y, gr4)
        px(img, 7, y, gr3)
        px(img, 8, y, gr3)
        px(img, 9, y, gr3)
        px(img, 10, y, gr2)
        px(img, 11, y, gr1)
        px(img, 12, y, gr0)

    # Rows 4..7: 3/4 Top wax plane & upper Blue band (x = 3..12)
    # Row 7: Upper blue band below top rim
    px(img, 3, 7, bl0)
    px(img, 4, 7, bl3)
    px(img, 5, 7, bl4)
    px(img, 6, 7, bl3)
    px(img, 7, 7, bl2)
    px(img, 8, 7, bl2)
    px(img, 9, 7, bl2)
    px(img, 10, 7, bl1)
    px(img, 11, 7, bl1)
    px(img, 12, 7, bl0)

    # Row 6: Front lip of 3/4 elliptical top plane
    px(img, 3, 6, bl0)
    px(img, 4, 6, bl4)
    px(img, 5, 6, bl5)
    px(img, 6, 6, bl4)
    px(img, 7, 6, bl3)
    px(img, 8, 6, bl3)
    px(img, 9, 6, bl4)
    px(img, 10, 6, bl3)
    px(img, 11, 6, bl2)
    px(img, 12, 6, bl0)

    # Row 5: Concave melted wax basin & single wick
    px(img, 3, 5, bl0)
    px(img, 4, 5, bl5)
    px(img, 5, 5, bl3)
    px(img, 6, 5, bl2)
    px(img, 7, 5, wick)
    px(img, 8, 5, bl2)
    px(img, 9, 5, bl3)
    px(img, 10, 5, bl3)
    px(img, 11, 5, bl2)
    px(img, 12, 5, bl0)

    # Row 4: Back rim of 3/4 top wax plane
    px(img, 4, 4, bl0)
    px(img, 5, 4, bl4)
    px(img, 6, 4, bl4)
    px(img, 9, 4, bl3)
    px(img, 10, 4, bl2)
    px(img, 11, 4, bl0)

    # Deep blue front drip spilling from front lip (y = 7..11, x = 6..8) over green & yellow bands
    px(img, 6, 7, bl2)
    px(img, 7, 7, bl1)
    px(img, 8, 7, bl0)

    px(img, 6, 8, bl2)
    px(img, 7, 8, bl1)
    px(img, 8, 8, bl0)

    px(img, 6, 9, bl2)
    px(img, 7, 9, bl1)
    px(img, 8, 9, bl0)

    # Bulbous deep blue droplet head at y = 10..11
    px(img, 6, 10, bl4)  # tiny specular glint on deep blue droplet
    px(img, 7, 10, bl1)
    px(img, 8, 10, bl0)

    px(img, 6, 11, bl1)
    px(img, 7, 11, bl0)
    px(img, 8, 11, yl2)  # subtle drip shadow on yellow wax

    # Single violet flame rising above top plane (rows 0..4)
    px(img, 8, 0, vf2)

    px(img, 7, 1, vf1)
    px(img, 8, 1, vf4)
    px(img, 9, 1, vf3)

    px(img, 6, 2, vf1)
    px(img, 7, 2, vf5)
    px(img, 8, 2, vf6)
    px(img, 9, 2, vf4)

    px(img, 6, 3, vf1)
    px(img, 7, 3, vf7)
    px(img, 8, 3, vf5)
    px(img, 9, 3, vf3)

    px(img, 6, 4, vf3)
    px(img, 7, 4, vf6)
    px(img, 8, 4, vf4)

    return img


def validate_sprite(img, expected_size, valid_rgb, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_pixels = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_pixels += 1
                if (r, g, b) not in valid_rgb:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_pixels == 0:
        raise ValueError(f"{sprite_id}: image contains no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)
    valid_rgb = build_valid_rgb()

    sprites = [
        ("fa-wizards-twist-cabinet", (32, 48), draw_wizards_twist_cabinet()),
        ("fa-comet-handbell", (32, 32), draw_comet_handbell()),
        ("fa-rainbow-candle-stump", (16, 16), draw_rainbow_candle_stump()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, valid_rgb, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()