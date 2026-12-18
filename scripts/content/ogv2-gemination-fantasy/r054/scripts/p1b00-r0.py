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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PALETTE = {
    ramp: [hex_to_rgba(c) for c in shades]
    for ramp, shades in PALETTE_HEX.items()
}
ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for shades in PALETTE.values()
    for rgba in shades
}


def C(ramp, idx):
    return PALETTE[ramp][idx]


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def is_boundary_in_spans(spans, x, y):
    if y not in spans:
        return False
    x0, x1 = spans[y]
    if x < x0 or x > x1:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if ny not in spans:
            return True
        nx0, nx1 = spans[ny]
        if nx < nx0 or nx > nx1:
            return True
    return False


def draw_sandalwood_headrest():
    """32x16: Broad crescent of honey-colored sandalwood on a squat pedestal,
    with an indigo pad folded over the low middle."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadow under squat pedestal
    hline(img, 5, 26, 14, C("pavement", 0))
    hline(img, 6, 25, 14, C("ink", 0))
    hline(img, 7, 24, 15, C("pavement", 0))
    hline(img, 9, 22, 15, C("ink", 0))
    px(img, 6, 13, C("pavement", 0))
    px(img, 25, 13, C("pavement", 0))

    # 2. Squat sandalwood pedestal (cha ramp: honey-amber wood)
    draw.rectangle([10, 9, 21, 11], fill=C("cha", 3))
    draw.polygon([(8, 11), (23, 11), (24, 13), (22, 14), (9, 14), (7, 13)], fill=C("cha", 4))

    # Pedestal collar & shading (top-left light)
    hline(img, 11, 15, 9, C("cha", 2))
    hline(img, 16, 20, 9, C("cha", 1))
    hline(img, 11, 13, 10, C("cha", 6))
    hline(img, 14, 16, 10, C("cha", 5))
    hline(img, 17, 18, 10, C("cha", 4))
    hline(img, 19, 20, 10, C("cha", 2))

    # Squat flared plinth top bevel (3/4 plane) and front face
    hline(img, 10, 13, 11, C("cha", 7))
    hline(img, 14, 17, 11, C("cha", 6))
    hline(img, 18, 19, 11, C("cha", 5))
    hline(img, 20, 21, 11, C("cha", 4))

    hline(img, 8, 9, 12, C("cha", 6))
    hline(img, 10, 13, 12, C("cha", 5))
    hline(img, 14, 17, 12, C("cha", 4))
    hline(img, 18, 20, 12, C("cha", 3))
    hline(img, 21, 23, 12, C("cha", 2))

    hline(img, 9, 12, 13, C("cha", 4))
    hline(img, 13, 14, 13, C("cha", 3))
    hline(img, 15, 16, 13, C("cha", 2))  # subtle carved notch detail
    hline(img, 17, 19, 13, C("cha", 3))
    hline(img, 20, 22, 13, C("cha", 1))

    # Pedestal outline (cha[0])
    for y in (9, 10):
        px(img, 10, y, C("cha", 0))
        px(img, 21, y, C("cha", 0))
    px(img, 8, 11, C("cha", 0))
    px(img, 9, 11, C("cha", 0))
    px(img, 22, 11, C("cha", 0))
    px(img, 23, 11, C("cha", 0))
    px(img, 7, 12, C("cha", 0))
    px(img, 24, 12, C("cha", 0))
    px(img, 7, 13, C("cha", 0))
    px(img, 8, 13, C("cha", 0))
    px(img, 23, 13, C("cha", 0))
    px(img, 24, 13, C("cha", 0))
    hline(img, 9, 22, 14, C("cha", 0))

    # 3. Broad honey-sandalwood crescent cradle (x=1..30)
    # Per-column geometry: (y_top_outline, y_front_rim, y_bottom_outline)
    crescent_cols = {
        2: (1, 3, 5),
        3: (1, 4, 6),
        4: (1, 4, 7),
        5: (2, 5, 7),
        6: (2, 5, 8),
        7: (2, 5, 8),
        8: (3, 6, 9),
        9: (3, 6, 9),
        10: (3, 6, 9),
        11: (4, 7, 9),
        12: (4, 7, 9),
        13: (4, 7, 9),
        14: (4, 7, 9),
        15: (4, 7, 9),
        16: (4, 7, 9),
        17: (4, 7, 9),
        18: (4, 7, 9),
        19: (4, 7, 9),
        20: (4, 7, 9),
        21: (3, 6, 9),
        22: (3, 6, 9),
        23: (3, 6, 9),
        24: (2, 5, 8),
        25: (2, 5, 8),
        26: (2, 5, 7),
        27: (1, 4, 7),
        28: (1, 4, 6),
        29: (1, 3, 5),
    }

    # Outer horn tip end-caps
    for y in range(2, 5):
        px(img, 1, y, C("cha", 0))
        px(img, 30, y, C("cha", 0))

    for x, (yt, yr, yb) in crescent_cols.items():
        px(img, x, yt, C("cha", 0))
        # Top sleeping plane (visible 3/4 concave upper face)
        for y in range(yt + 1, yr + 1):
            if x <= 6:
                col = C("cha", 7) if (y == yr or (x in (3, 4) and y == 2)) else C("cha", 6)
            elif x <= 10:
                col = C("cha", 7) if y == yr else C("cha", 6)
            elif x <= 20:
                col = C("cha", 6)
            elif x <= 25:
                # Inner slope of right horn faces top-left light
                col = C("cha", 7) if (y == yr and x <= 23) else C("cha", 6)
            else:
                col = C("cha", 5) if y < yr else C("cha", 6)
            px(img, x, y, col)

        # Subtle sandalwood grain streak on visible horn tops
        if (x in (5, 6) and yr - 1 >= yt + 1):
            px(img, x, yr - 1, C("cha", 5))
        if (x in (25, 26) and yt + 1 < yr):
            px(img, x, yt + 1, C("cha", 4))

        # Front vertical face of crescent
        for y in range(yr + 1, yb):
            if x <= 5:
                col = C("cha", 5) if y == yr + 1 else C("cha", 4)
            elif x <= 10:
                col = C("cha", 5) if y == yr + 1 else C("cha", 3)
            elif x <= 20:
                col = C("cha", 4)
            elif x <= 25:
                col = C("cha", 4) if y == yr + 1 else C("cha", 2)
            else:
                col = C("cha", 3) if y == yr + 1 else C("cha", 2)
            px(img, x, y, col)

        # Carved decorative end-bosses on front of horns
        if x == 4 and yb > 5:
            px(img, 4, 5, C("cha", 6))
        if x == 27 and yb > 5:
            px(img, 27, 5, C("cha", 4))

        # Bottom outline of crescent arch outside pedestal waist
        if x < 11 or x > 20:
            px(img, x, yb, C("cha", 0))

    # 4. Folded indigo pad over the low middle (x=10..21, navy ramp)
    draw.rectangle([11, 4, 20, 8], fill=C("navy", 3))

    # Left & right pad outlines
    for y in range(4, 9):
        px(img, 10, y, C("navy", 0))
        px(img, 21, y, C("navy", 0))

    # Concave upper-back outline of pad (1px proud of wood dip)
    hline(img, 11, 13, 3, C("navy", 0))
    hline(img, 14, 17, 4, C("navy", 0))
    hline(img, 18, 20, 3, C("navy", 0))

    # Top plane of padded indigo cloth (3/4 perspective, lit top-left)
    for x in range(11, 14):
        px(img, x, 4, C("navy", 5) if x in (11, 12) else C("navy", 4))
        px(img, x, 5, C("navy", 4))
        px(img, x, 6, C("navy", 5))  # front fold crest highlight
    for x in range(14, 18):
        px(img, x, 5, C("navy", 4) if x <= 15 else C("navy", 3))
        px(img, x, 6, C("navy", 4) if x <= 16 else C("navy", 3))
        px(img, x, 7, C("navy", 5) if x <= 15 else C("navy", 4))  # front fold crest
    px(img, 16, 5, C("navy", 2))  # soft quilt crease in low middle
    for x in range(18, 21):
        px(img, x, 4, C("navy", 3) if x < 20 else C("navy", 2))
        px(img, x, 5, C("navy", 3) if x < 20 else C("navy", 2))
        px(img, x, 6, C("navy", 4) if x < 20 else C("navy", 3))

    # Front folded drape showing doubled-over cloth layer
    for x in range(11, 14):
        px(img, x, 7, C("navy", 2))
        px(img, x, 8, C("navy", 4) if x >= 12 else C("navy", 3))  # lower fold lip
        px(img, x, 9, C("navy", 0))
    for x in range(14, 18):
        px(img, x, 8, C("navy", 2) if x <= 15 else C("navy", 1))
        px(img, x, 9, C("navy", 4) if x <= 15 else C("navy", 3))  # lower fold lip
        px(img, x, 10, C("navy", 0))
    for x in range(18, 21):
        px(img, x, 7, C("navy", 1))
        px(img, x, 8, C("navy", 2) if x < 20 else C("navy", 1))
        px(img, x, 9, C("navy", 0))
    px(img, 13, 9, C("navy", 0))
    px(img, 18, 9, C("navy", 0))

    return img


def draw_split_pomegranate_seat():
    """32x32: Carved crimson pomegranate half forming a rounded chair,
    with its crown rising above the back and a cream seat recessed inside the thick rind."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow on floor
    hline(img, 8, 23, 30, C("pavement", 0))
    hline(img, 10, 21, 30, C("ink", 0))
    hline(img, 5, 26, 29, C("pavement", 0))
    hline(img, 7, 24, 29, C("ink", 0))
    px(img, 6, 28, C("pavement", 0))
    px(img, 7, 28, C("pavement", 0))
    px(img, 24, 28, C("pavement", 0))
    px(img, 25, 28, C("pavement", 0))

    # 2. Carved stabilizing foot ring under the rounded pomegranate belly
    draw.rectangle([9, 27, 22, 29], fill=C("red", 1))
    hline(img, 10, 21, 29, C("red", 0))
    px(img, 9, 28, C("red", 0))
    px(img, 22, 28, C("red", 0))
    hline(img, 10, 12, 28, C("red", 3))
    hline(img, 13, 16, 28, C("red", 2))
    hline(img, 17, 21, 28, C("red", 1))
    hline(img, 8, 23, 27, C("red", 0))
    hline(img, 10, 14, 27, C("red", 1))

    # 3. Rounded bulbous crimson pomegranate shell (y=6..26, x=2..29)
    shell_spans = {
        6: (10, 21),
        7: (8, 23),
        8: (6, 25),
        9: (5, 26),
        10: (4, 27),
        11: (4, 27),
        12: (3, 28),
        13: (3, 28),
        14: (2, 29),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (3, 28),
        21: (3, 28),
        22: (4, 27),
        23: (5, 26),
        24: (6, 25),
        25: (7, 24),
        26: (9, 22),
    }

    for y, (x0, x1) in shell_spans.items():
        for x in range(x0, x1 + 1):
            if is_boundary_in_spans(shell_spans, x, y):
                px(img, x, y, C("red", 0))
            else:
                # 3D spherical + pomegranate multi-lobed shading (top-left light)
                dx = (x - 10.5) / 14.0
                dy = (y - 13.5) / 12.0
                dist = math.sqrt(dx * dx + dy * dy)
                if dist < 0.38:
                    shade = 4
                elif dist < 0.78:
                    shade = 3
                elif dist < 1.12:
                    shade = 2
                else:
                    shade = 1
                if x >= 24 or y >= 25:
                    shade = min(shade, 2 if x < 21 else 1)
                px(img, x, y, C("red", shade))

    # Glossy outer crimson skin specular highlights & subtle fruit-lobe contours
    for sx, sy in ((4, 13), (4, 14), (4, 15), (5, 11), (5, 12), (6, 21), (7, 22)):
        px(img, sx, sy, C("red", 5))
    for gy in (23, 24, 25):
        px(img, 11, gy, C("red", 2))  # left-front fruit lobe crease
        px(img, 19, gy, C("red", 1))  # right-front fruit lobe crease
    # Organic pomegranate skin speckles on front belly
    for sx, sy, sh in ((9, 23, 4), (14, 24, 2), (16, 23, 3), (22, 22, 1), (26, 17, 1)):
        px(img, sx, sy, C("red", sh))

    # 4. Flared pomegranate crown (calyx) rising above the back (x=10..21, y=1..6)
    # Four distinct calyx points + dark inner 3/4 crown hollow + constricted neck
    px(img, 13, 1, C("red", 0))
    px(img, 14, 1, C("red", 0))
    px(img, 17, 1, C("red", 0))
    px(img, 18, 1, C("red", 0))

    # Row y=2
    px(img, 10, 2, C("red", 0))
    px(img, 12, 2, C("red", 0))
    px(img, 13, 2, C("red", 4))
    px(img, 14, 2, C("red", 3))
    px(img, 15, 2, C("red", 0))
    px(img, 16, 2, C("red", 0))
    px(img, 17, 2, C("red", 3))
    px(img, 18, 2, C("red", 2))
    px(img, 19, 2, C("red", 0))
    px(img, 21, 2, C("red", 0))

    # Row y=3 (calyx cup with dark interior throat)
    crown_r3 = [0, 4, 5, 3, 1, 0, 0, 1, 2, 3, 2, 0]
    for i, sh in enumerate(crown_r3):
        px(img, 10 + i, 3, C("red", sh))

    # Row y=4 (flared lower calyx bowl)
    crown_r4 = [0, 4, 4, 3, 3, 2, 2, 2, 2, 1, 1, 0]
    for i, sh in enumerate(crown_r4):
        px(img, 10 + i, 4, C("red", sh))

    # Row y=5 (constricted neck joining back shoulder)
    crown_r5 = [0, 4, 3, 3, 2, 2, 1, 1, 1, 0]
    for i, sh in enumerate(crown_r5):
        px(img, 11 + i, 5, C("red", sh))

    # Row y=6 (seamless transition into top-back rind)
    hline(img, 12, 14, 6, C("red", 3))
    hline(img, 15, 17, 6, C("red", 2))
    hline(img, 18, 19, 6, C("red", 1))

    # 5. Thick carved cut-rind plane framing the chair opening (3px thick wall)
    rind_outer = {
        7: (11, 20),
        8: (8, 23),
        9: (7, 24),
        10: (6, 25),
        11: (5, 26),
        12: (5, 26),
        13: (4, 27),
        14: (4, 27),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (5, 26),
        19: (5, 26),
        20: (6, 25),
        21: (8, 23),
        22: (10, 21),
    }

    cavity_spans = {
        10: (10, 21),
        11: (8, 23),
        12: (8, 23),
        13: (7, 24),
        14: (7, 24),
        15: (7, 24),
        16: (7, 24),
        17: (7, 24),
        18: (8, 23),
        19: (9, 22),
        20: (11, 20),
    }

    for y, (rx0, rx1) in rind_outer.items():
        for x in range(rx0, rx1 + 1):
            in_cav = y in cavity_spans and cavity_spans[y][0] <= x <= cavity_spans[y][1]
            if in_cav:
                continue
            on_rind_outer = is_boundary_in_spans(rind_outer, x, y)
            if on_rind_outer and y >= 20:
                # Crisp lower front bevel separating cut rind lip from round fruit belly
                px(img, x, y, C("red", 2 if x <= 16 else 1))
            elif on_rind_outer and y <= 9:
                px(img, x, y, C("red", 3 if x <= 17 else 2))
            else:
                # Flat/beveled thick cut rind surface
                if x <= 15 and y <= 19:
                    px(img, x, y, C("red", 4))
                elif y >= 20:
                    px(img, x, y, C("red", 4 if x <= 16 else 3))
                else:
                    px(img, x, y, C("red", 3))

    # Bright coral-pith inner bevel highlight on lit thick rind edge
    for bx, by in (
        (9, 9), (10, 9), (11, 9), (12, 9), (13, 9),
        (7, 10), (7, 11), (6, 12), (6, 13), (6, 14), (6, 15), (6, 16),
        (11, 21), (12, 21), (13, 21), (14, 21),
    ):
        px(img, bx, by, C("red", 5))

    # 6. Recessed interior rind wall (inverted bowl shadow: shaded top-left, lit right-back)
    for y in (10, 11, 12):
        cx0, cx1 = cavity_spans[y]
        for x in range(cx0, cx1 + 1):
            if y == 10:
                px(img, x, y, C("red", 0 if x <= 15 else 1))
            elif y == 11:
                if x in (cx0, cx1):
                    px(img, x, y, C("red", 0))
                else:
                    px(img, x, y, C("red", 1 if x <= 15 else 2))
            else:
                px(img, x, y, C("red", 1 if x <= 15 else 2))

    # 7. Recessed cream seat cushion inside thick rind (cream ramp)
    seat_spans = {
        12: (9, 22),
        13: (8, 23),
        14: (7, 24),
        15: (7, 24),
        16: (7, 24),
        17: (7, 24),
        18: (8, 23),
        19: (9, 22),
        20: (11, 20),
    }

    for y, (sx0, sx1) in seat_spans.items():
        for x in range(sx0, sx1 + 1):
            if is_boundary_in_spans(seat_spans, x, y):
                px(img, x, y, C("cream", 0))
            else:
                if y <= 14:
                    # Sculpted upper lumbar cushion inside cavity
                    col = C("cream", 5 if x <= 14 else 4)
                elif y <= 17:
                    # Broad horizontal 3/4 seat top plane
                    if x <= 14 and y in (15, 16):
                        col = C("cream", 6)
                    elif x <= 18:
                        col = C("cream", 5)
                    elif x <= 21:
                        col = C("cream", 4)
                    else:
                        col = C("cream", 3)
                elif y == 18:
                    col = C("cream", 4 if x <= 16 else 3)
                else:
                    # Front edge of cushion tucked behind thick front rind lip
                    col = C("cream", 2 if x <= 16 else 1)
                px(img, x, y, col)

    # Twin-lobed pomegranate pith septum notch at top-center of recessed cream seat
    px(img, 15, 12, C("red", 1))
    px(img, 16, 12, C("red", 2))
    px(img, 15, 13, C("cream", 0))
    px(img, 16, 13, C("cream", 0))
    px(img, 15, 14, C("cream", 2))
    px(img, 16, 14, C("cream", 3))

    # Upholstered cushion tuft dimples on the cream seat
    px(img, 12, 16, C("cream", 2))
    px(img, 12, 17, C("cream", 6))
    px(img, 19, 16, C("cream", 2))
    px(img, 19, 17, C("cream", 5))

    return img


def draw_bread_pillow():
    """32x16: Long oval floor cushion resembling a puffed flatbread,
    with toasted patches on the ochre top and two thick indigo tassels at either end."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under oval cushion and resting tassels
    hline(img, 6, 25, 14, C("pavement", 0))
    hline(img, 8, 23, 14, C("ink", 0))
    hline(img, 2, 29, 13, C("pavement", 0))
    hline(img, 3, 28, 13, C("ink", 0))

    # 2. Long oval puffed flatbread cushion body (x=4..27, y=2..13)
    bread_spans = {
        2: (10, 21),
        3: (7, 24),
        4: (6, 25),
        5: (5, 26),
        6: (4, 27),
        7: (4, 27),
        8: (4, 27),
        9: (4, 27),
        10: (5, 26),
        11: (6, 25),
        12: (7, 24),
        13: (10, 21),
    }

    draw.polygon(
        [(10, 2), (21, 2), (27, 6), (27, 9), (21, 13), (10, 13), (4, 9), (4, 6)],
        fill=C("yellow", 3),
    )

    for y, (x0, x1) in bread_spans.items():
        for x in range(x0, x1 + 1):
            if is_boundary_in_spans(bread_spans, x, y):
                px(img, x, y, C("yellow", 0))
                continue

            # Front equatorial seam dividing 3/4 ochre top dome from puffed front wall
            if x <= 6 or x >= 25:
                y_seam = 6
            elif x <= 9 or x >= 22:
                y_seam = 7
            else:
                y_seam = 8

            if y < y_seam:
                # Visible 3/4 puffed ochre top plane (~42% of height)
                if y <= 4 and 8 <= x <= 15:
                    col = C("yellow", 5) if (y == 3 and 10 <= x <= 13) else C("yellow", 4)
                elif x <= 17 and y <= 6:
                    col = C("yellow", 4) if (x + y <= 19) else C("yellow", 3)
                elif x <= 21:
                    col = C("orange", 4) if y <= 5 else C("yellow", 3)
                else:
                    col = C("orange", 3) if y <= 5 else C("yellow", 2)
                px(img, x, y, col)
            elif y == y_seam:
                # Lighter baked flatbread equatorial puff-band / piped cushion seam
                if x <= 13:
                    col = C("yellow", 4)
                elif x <= 19:
                    col = C("yellow", 3)
                else:
                    col = C("orange", 3)
                if x in (10, 14, 18, 22):
                    col = C("yellow", 2)  # subtle dough-seam pleat dimples
                px(img, x, y, col)
            else:
                # Rounded front & bottom crust depth
                depth = y - y_seam
                if depth == 1:
                    if x <= 12:
                        col = C("yellow", 3)
                    elif x <= 19:
                        col = C("orange", 3)
                    else:
                        col = C("yellow", 2)
                elif depth == 2:
                    if x <= 13:
                        col = C("yellow", 2)
                    elif x <= 20:
                        col = C("orange", 2)
                    else:
                        col = C("yellow", 1)
                else:
                    col = C("yellow", 1)
                px(img, x, y, col)

    # 3. Organic toasted flatbread blister patches on the ochre top plane
    # Patch A: left-middle blister (x=8..11, y=4..6)
    px(img, 8, 4, C("yellow", 5))
    px(img, 9, 4, C("yellow", 5))
    px(img, 8, 5, C("orange", 2))
    px(img, 9, 5, C("yellow", 1))
    px(img, 10, 5, C("yellow", 0))
    px(img, 11, 5, C("orange", 2))
    px(img, 9, 6, C("orange", 2))
    px(img, 10, 6, C("yellow", 1))
    px(img, 11, 6, C("orange", 3))

    # Patch B: upper-center-right blister (x=15..19, y=3..5)
    px(img, 15, 3, C("yellow", 5))
    px(img, 16, 3, C("yellow", 4))
    px(img, 15, 4, C("orange", 2))
    px(img, 16, 4, C("yellow", 1))
    px(img, 17, 4, C("yellow", 0))
    px(img, 18, 4, C("yellow", 1))
    px(img, 19, 4, C("orange", 2))
    px(img, 16, 5, C("orange", 2))
    px(img, 17, 5, C("yellow", 0))
    px(img, 18, 5, C("orange", 2))

    # Patch C: right-side blister (x=21..23, y=5..6) & small center toast spot
    px(img, 21, 5, C("orange", 2))
    px(img, 22, 5, C("yellow", 0))
    px(img, 23, 5, C("yellow", 1))
    px(img, 21, 6, C("orange", 3))
    px(img, 22, 6, C("yellow", 1))
    px(img, 13, 6, C("orange", 2))
    px(img, 14, 6, C("yellow", 1))
    px(img, 14, 7, C("orange", 2))

    # 4. Two thick indigo tassels at either end (navy ramp)
    # Left tassel (x=1..6, y=6..12): plump cinched knot + bifurcated thick fringe brush
    for y in (7, 8, 9):
        px(img, 6, y, C("navy", 0))
    px(img, 4, 6, C("navy", 0))
    px(img, 5, 6, C("navy", 0))
    px(img, 4, 7, C("navy", 5))
    px(img, 5, 7, C("navy", 4))
    px(img, 4, 8, C("navy", 4))
    px(img, 5, 8, C("navy", 3))
    px(img, 4, 9, C("navy", 2))
    px(img, 5, 9, C("navy", 1))
    px(img, 4, 10, C("navy", 0))
    px(img, 5, 10, C("navy", 0))

    # Left thick brush body
    px(img, 2, 6, C("navy", 0))
    px(img, 3, 6, C("navy", 0))
    px(img, 1, 7, C("navy", 0))
    px(img, 2, 7, C("navy", 5))
    px(img, 3, 7, C("navy", 5))
    px(img, 1, 8, C("navy", 0))
    px(img, 2, 8, C("navy", 4))
    px(img, 3, 8, C("navy", 3))
    px(img, 2, 9, C("navy", 0))  # fringe split notch
    px(img, 3, 9, C("navy", 2))
    px(img, 1, 10, C("navy", 0))
    px(img, 2, 10, C("navy", 4))
    px(img, 3, 10, C("navy", 3))
    px(img, 1, 11, C("navy", 0))
    px(img, 2, 11, C("navy", 2))
    px(img, 3, 11, C("navy", 1))
    px(img, 4, 11, C("navy", 0))
    px(img, 2, 12, C("navy", 0))
    px(img, 3, 12, C("navy", 0))

    # Right tassel (x=25..30, y=6..12): symmetric silhouette, shaded for top-left light
    for y in (7, 8, 9):
        px(img, 25, y, C("navy", 0))
    px(img, 26, 6, C("navy", 0))
    px(img, 27, 6, C("navy", 0))
    px(img, 26, 7, C("navy", 4))
    px(img, 27, 7, C("navy", 3))
    px(img, 26, 8, C("navy", 3))
    px(img, 27, 8, C("navy", 2))
    px(img, 26, 9, C("navy", 2))
    px(img, 27, 9, C("navy", 1))
    px(img, 26, 10, C("navy", 0))
    px(img, 27, 10, C("navy", 0))

    # Right thick brush body
    px(img, 28, 6, C("navy", 0))
    px(img, 29, 6, C("navy", 0))
    px(img, 28, 7, C("navy", 4))
    px(img, 29, 7, C("navy", 4))
    px(img, 30, 7, C("navy", 0))
    px(img, 28, 8, C("navy", 3))
    px(img, 29, 8, C("navy", 3))
    px(img, 30, 8, C("navy", 0))
    px(img, 28, 9, C("navy", 1))
    px(img, 29, 9, C("navy", 0))  # fringe split notch
    px(img, 28, 10, C("navy", 3))
    px(img, 29, 10, C("navy", 2))
    px(img, 30, 10, C("navy", 0))
    px(img, 27, 11, C("navy", 0))
    px(img, 28, 11, C("navy", 1))
    px(img, 29, 11, C("navy", 1))
    px(img, 30, 11, C("navy", 0))
    px(img, 28, 12, C("navy", 0))
    px(img, 29, 12, C("navy", 0))

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_pixels = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_pixels += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_pixels == 0:
        raise ValueError(f"{sprite_id}: image contains no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(2026)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-desert-sandalwood-headrest", (32, 16), draw_sandalwood_headrest()),
        ("fa-desert-split-pomegranate-seat", (32, 32), draw_split_pomegranate_seat()),
        ("fa-desert-bread-pillow", (32, 16), draw_bread_pillow()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()