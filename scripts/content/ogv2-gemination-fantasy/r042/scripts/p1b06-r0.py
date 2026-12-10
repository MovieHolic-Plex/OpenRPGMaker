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


C = {name: [hex_to_rgba(h) for h in shades] for name, shades in PALETTE.items()}
VALID_RGBS = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for h in shades
}


def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=col)


def draw_spiral_podium():
    """fa-library-spiral-podium: 32x48 px.
    Two thick walnut uprights twist once beneath a tilted cream reading board,
    leaving an open diamond above a wide flat foot.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    w = C["wood"]
    dw = C["darkwood"]
    cr = C["cream"]
    yl = C["yellow"]
    sh_core = C["ink"][0]
    sh_soft = C["pavement"][0]

    # 1. Soft opaque contact shadow under the wide flat foot
    hline(img, 6, 25, 46, sh_core)
    hline(img, 4, 5, 46, sh_soft)
    hline(img, 26, 27, 46, sh_soft)
    px(img, 3, 45, sh_soft)
    px(img, 28, 45, sh_soft)

    # 2. Wide flat walnut foot in 3/4 view (y = 36..45)
    # Top plane (y = 36..42) with chamfered rear corners
    foot_rows = [
        (36, 5, 26),
        (37, 4, 27),
        (38, 3, 28),
        (39, 3, 28),
        (40, 3, 28),
        (41, 3, 28),
        (42, 3, 28),
    ]
    for y, x0, x1 in foot_rows:
        if y == 36:
            hline(img, x0, x1, y, w[0])
        else:
            px(img, x0, y, w[0])
            px(img, x1, y, w[0])
            for x in range(x0 + 1, x1):
                # Top-left lighting + horizontal walnut grain
                if x < 11 and y <= 39:
                    col = w[5]
                elif x < 17:
                    col = w[4]
                elif x < 23:
                    col = w[3]
                else:
                    col = w[2]
                if (y == 38 and 5 <= x <= 9) or (y == 41 and 5 <= x <= 12):
                    col = w[6] if x <= 7 else w[5]
                if y == 40 and 16 <= x <= 25:
                    col = w[2]
                px(img, x, y, col)

    # Cast shadow on the flat foot directly around/right of upright join
    hline(img, 10, 23, 38, w[2])
    hline(img, 11, 24, 39, w[2])
    hline(img, 18, 25, 40, w[1])
    # Ambient light pooling beneath the open diamond onto the center of the foot
    hline(img, 14, 17, 39, w[4])
    hline(img, 13, 17, 40, w[4])

    # Front vertical edge thickness of the wide flat foot (y = 43..45)
    px(img, 3, 43, w[0])
    px(img, 28, 43, w[0])
    hline(img, 4, 13, 43, w[5])
    hline(img, 14, 21, 43, w[4])
    hline(img, 22, 27, 43, w[3])

    px(img, 3, 44, w[0])
    px(img, 28, 44, w[0])
    hline(img, 4, 12, 44, w[3])
    hline(img, 13, 20, 44, w[2])
    hline(img, 21, 27, 44, w[1])

    hline(img, 4, 27, 45, w[0])

    # 3. Carved base plinth collar seated in center of flat foot (y = 35..38)
    # Bottom join where the two diamond limbs converge
    hline(img, 9, 22, 38, w[0])
    px(img, 9, 37, w[0])
    px(img, 22, 37, w[0])
    hline(img, 10, 14, 37, w[4])
    hline(img, 15, 18, 37, w[3])
    hline(img, 19, 21, 37, w[2])

    px(img, 10, 36, w[0])
    px(img, 21, 36, w[0])
    hline(img, 11, 14, 36, w[5])
    hline(img, 15, 16, 36, w[2])
    hline(img, 17, 20, 36, w[3])

    px(img, 10, 35, w[0])
    px(img, 21, 35, w[0])
    hline(img, 11, 14, 35, w[4])
    hline(img, 15, 16, 35, w[0])  # V-notch seam at bottom apex of diamond
    hline(img, 17, 19, 35, w[3])
    px(img, 20, 35, w[2])

    # 4. Open Diamond segment of the two thick walnut uprights (y = 25..34)
    # Diamond widths row by row: 2, 4, 6, 8, 10, 10, 8, 6, 4, 2
    diamond_limbs = [
        (25, (9, 14), (17, 22)),
        (26, (8, 13), (18, 23)),
        (27, (7, 12), (19, 24)),
        (28, (6, 11), (20, 25)),
        (29, (5, 10), (21, 26)),
        (30, (5, 10), (21, 26)),
        (31, (6, 11), (20, 25)),
        (32, (7, 12), (19, 24)),
        (33, (8, 13), (18, 23)),
        (34, (9, 14), (17, 22)),
    ]
    for y, (lx0, lx1), (rx0, rx1) in diamond_limbs:
        # Left thick walnut limb (6 px wide)
        px(img, lx0, y, w[0])
        px(img, lx1, y, w[0])
        if y <= 30:
            px(img, lx0 + 1, y, w[6] if y >= 27 else w[5])
            px(img, lx0 + 2, y, w[5])
            px(img, lx0 + 3, y, w[3])
            px(img, lx0 + 4, y, w[2])
        else:
            # Lower-left curves inward (outer bottom-left shaded slightly, top-inner bevel lit)
            px(img, lx0 + 1, y, w[4])
            px(img, lx0 + 2, y, w[5])
            px(img, lx0 + 3, y, w[4])
            px(img, lx0 + 4, y, w[2])

        # Right thick walnut limb (6 px wide)
        px(img, rx0, y, w[0])
        px(img, rx1, y, w[0])
        if y <= 29:
            # Upper-right limb slopes down-right: upper-right ridge catches light, inner-left in shadow
            px(img, rx0 + 1, y, w[1])
            px(img, rx0 + 2, y, w[3])
            px(img, rx0 + 3, y, w[4])
            px(img, rx0 + 4, y, w[2])
        else:
            # Lower-right inner bevel faces top-left light directly
            px(img, rx0 + 1, y, w[5])
            px(img, rx0 + 2, y, w[4])
            px(img, rx0 + 3, y, w[3])
            px(img, rx0 + 4, y, w[1])

    # 5. Single Helical Twist beneath the reading board (y = 17..24)
    # Recessed dark walnut under-board mounting saddle (y = 17..19)
    hline(img, 7, 24, 17, dw[1])
    px(img, 6, 17, w[0])
    px(img, 25, 17, w[0])
    hline(img, 12, 19, 18, dw[1])
    hline(img, 13, 18, 19, dw[0])

    # Back upright strand (sweeps from upper-right 19..24 down-left behind front strand to 10..15)
    back_strand = [
        (18, 19, 24),
        (19, 18, 23),
        (20, 17, 22),
        (21, 15, 20),
        (22, 13, 18),
        (23, 11, 16),
        (24, 10, 15),
    ]
    for y, x0, x1 in back_strand:
        px(img, x0, y, w[0])
        px(img, x1, y, w[0])
        for i, x in enumerate(range(x0 + 1, x1)):
            if y <= 19:
                col = w[1] if y == 18 else (w[2] if i < 2 else w[1])
            elif 20 <= y <= 22:
                # Deep occlusion shadow as it tucks behind the front upright
                col = dw[1] if i < 2 else w[2]
            else:
                # Emerging onto the lit left shoulder above the diamond
                col = w[5] if i == 0 else (w[4] if i == 1 else w[2])
            px(img, x, y, col)

    # Front upright strand (sweeps from upper-left 7..12 diagonally down-right OVER back strand to 16..21)
    front_strand = [
        (18, 7, 12),
        (19, 8, 13),
        (20, 9, 15),
        (21, 11, 17),
        (22, 13, 19),
        (23, 14, 20),
        (24, 16, 21),
    ]
    for y, x0, x1 in front_strand:
        px(img, x0, y, w[0])
        px(img, x1, y, w[0])
        span = x1 - x0 - 1
        for i in range(span):
            x = x0 + 1 + i
            if y == 18:
                col = w[2] if i >= 2 else w[3]
            else:
                # Strong helical wood highlight turning across the front timber
                if i == 0:
                    col = w[3]
                elif i == 1:
                    col = w[6] if 20 <= y <= 23 else w[5]
                elif i == 2:
                    col = w[5] if 20 <= y <= 22 else w[4]
                elif i == 3:
                    col = w[3]
                else:
                    col = w[2]
            px(img, x, y, col)

    # Ensure crisp separation at center diamond apex (y = 24)
    px(img, 15, 24, w[0])
    px(img, 16, 24, w[0])

    # 6. Tilted Cream Reading Board (y = 2..16, ~33% of object height)
    # Slight 3/4 perspective flare from back edge (y=2, x=5..26) to front lip (y=14, x=3..28)
    board_rows = [
        (2, 5, 26),
        (3, 5, 26),
        (4, 5, 26),
        (5, 4, 27),
        (6, 4, 27),
        (7, 4, 27),
        (8, 4, 27),
        (9, 4, 27),
        (10, 3, 28),
        (11, 3, 28),
        (12, 3, 28),
        (13, 3, 28),
    ]
    for y, x0, x1 in board_rows:
        if y == 2:
            hline(img, x0, x1, y, cr[0])
            continue
        px(img, x0, y, cr[0])
        px(img, x1, y, cr[0])
        for x in range(x0 + 1, x1):
            # Top-left highlight gradient across tilted cream board
            diag = (x - 4) + (y - 3) * 1.4
            if y == 3 or x == x0 + 1:
                col = cr[6] if x < 23 else cr[5]
            elif diag < 14:
                col = cr[6] if diag < 7 else cr[5]
            elif diag < 24:
                col = cr[4]
            else:
                col = cr[3]
            px(img, x, y, col)

    # Subtle inlaid reading border & center folio groove on the cream board
    hline(img, 7, 24, 5, cr[3])
    hline(img, 6, 25, 11, cr[6])
    vline(img, 6, 6, 10, cr[3])
    vline(img, 25, 6, 10, cr[5])
    vline(img, 15, 5, 11, cr[3])
    vline(img, 16, 5, 11, cr[6])
    # Tiny brass page-holder clip at top center of board
    px(img, 15, 3, yl[4])
    px(img, 16, 3, yl[3])

    # Raised cream book-stop ledge along front of reading board (y = 14..16)
    px(img, 3, 14, cr[0])
    px(img, 28, 14, cr[0])
    hline(img, 4, 27, 14, cr[2])  # Crease behind raised front lip

    px(img, 3, 15, cr[0])
    px(img, 28, 15, cr[0])
    hline(img, 4, 19, 15, cr[6])  # Bright top highlight of front lip
    hline(img, 20, 27, 15, cr[4])

    px(img, 4, 16, cr[0])
    px(img, 27, 16, cr[0])
    hline(img, 5, 15, 16, cr[2])  # Front thickness of cream board
    hline(img, 16, 26, 16, cr[1])
    px(img, 3, 16, cr[0])
    px(img, 28, 16, cr[0])

    return img


def draw_brochure_pockets():
    """fa-library-brochure-pockets: 32x48 px.
    Three deep oxblood leather pockets step down a freestanding oak board,
    each showing the bright upper half of one slim clothbound book.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ok = C["cedar"]
    ox = C["maple"]
    wh = C["white"]
    cr = C["cream"]
    yl = C["yellow"]
    bl = C["blue"]
    gr = C["green"]
    rd = C["red"]
    sh_core = C["ink"][0]
    sh_soft = C["pavement"][0]

    # 1. Floor contact shadows under freestanding trestle feet (y = 45..46)
    hline(img, 2, 6, 46, sh_core)
    px(img, 1, 45, sh_soft)
    px(img, 7, 46, sh_soft)
    hline(img, 25, 29, 46, sh_core)
    px(img, 24, 46, sh_soft)
    px(img, 30, 45, sh_soft)
    # Subtle drop shadow near inner corners under raised board (middle stays open alpha=0)
    hline(img, 8, 9, 42, sh_soft)
    hline(img, 22, 23, 42, sh_soft)

    # 2. Freestanding Oak Trestle Feet protruding in 3/4 view (y = 41..45)
    # Left oak foot (x = 1..7)
    for y in (41, 42):
        px(img, 1, y, ok[0])
        px(img, 7, y, ok[0])
        hline(img, 2, 4, y, ok[6] if y == 41 else ok[5])
        hline(img, 5, 6, y, ok[4])
    for y in (43, 44):
        px(img, 1, y, ok[0])
        px(img, 7, y, ok[0])
        hline(img, 2, 4, y, ok[3] if y == 43 else ok[2])
        hline(img, 5, 6, y, ok[2] if y == 43 else ok[1])
    hline(img, 2, 6, 45, ok[0])

    # Right oak foot (x = 24..30)
    for y in (41, 42):
        px(img, 24, y, ok[0])
        px(img, 30, y, ok[0])
        hline(img, 25, 27, y, ok[4])
        hline(img, 28, 29, y, ok[3])
    for y in (43, 44):
        px(img, 24, y, ok[0])
        px(img, 30, y, ok[0])
        hline(img, 25, 27, y, ok[2])
        hline(img, 28, 29, y, ok[1])
    hline(img, 25, 29, 45, ok[0])

    # 3. 3/4 Top Plane of the Freestanding Oak Display Stand (y = 2..12, ~25% height)
    top_rows = [
        (2, 3, 28),
        (3, 2, 29),
        (4, 2, 29),
        (5, 2, 29),
        (6, 1, 30),
        (7, 1, 30),
        (8, 1, 30),
        (9, 1, 30),
        (10, 1, 30),
        (11, 1, 30),
    ]
    for y, x0, x1 in top_rows:
        if y == 2:
            hline(img, x0, x1, y, ok[0])
            continue
        px(img, x0, y, ok[0])
        px(img, x1, y, ok[0])
        for x in range(x0 + 1, x1):
            if y == 3:
                col = ok[6] if x < 21 else ok[5]
            elif y == 11:
                # Front bevel catchlight of top oak crown
                col = ok[6] if x < 18 else ok[5]
            elif y in (6, 9):
                # Oak plank joint lines across top plane
                col = ok[4] if x < 22 else ok[3]
            else:
                if x < 12:
                    col = ok[5]
                elif x < 23:
                    col = ok[4] if (x + y) % 7 == 0 else ok[5]
                else:
                    col = ok[4]
            px(img, x, y, col)

    # Under-crown molding shadow at y = 12
    px(img, 1, 12, ok[0])
    px(img, 30, 12, ok[0])
    hline(img, 2, 29, 12, ok[2])

    # 4. Front Face of the Freestanding Oak Board (y = 13..41, x = 1..30)
    for y in range(13, 39):
        # Left thick oak frame stile (x = 1..2)
        px(img, 1, y, ok[0])
        px(img, 2, y, ok[5] if y < 30 else ok[4])
        # Right thick oak frame stile (x = 29..30)
        px(img, 29, y, ok[2] if y > 20 else ok[3])
        px(img, 30, y, ok[0])
        # Inner vertical tongue-and-groove oak planks (x = 3..28)
        for x in range(3, 29):
            if y == 13:
                col = ok[2]
            elif x in (11, 20):
                # Plank seam lines neatly dividing the 3 pocket bays
                col = ok[2] if y > 28 else ok[3]
            elif x in (7, 16, 24):
                col = ok[3]
            else:
                if x < 12 and y < 28:
                    col = ok[5] if (y % 6 in (1, 2) and x % 3 == 0) else ok[4]
                elif x < 21:
                    col = ok[4]
                else:
                    col = ok[3] if y > 24 else ok[4]
            px(img, x, y, col)

    # Bottom horizontal oak frame rail (y = 39..41)
    px(img, 1, 39, ok[0])
    px(img, 30, 39, ok[0])
    hline(img, 2, 18, 39, ok[5])
    hline(img, 19, 29, 39, ok[4])

    px(img, 1, 40, ok[0])
    px(img, 30, 40, ok[0])
    hline(img, 2, 17, 40, ok[3])
    hline(img, 18, 29, 40, ok[2])

    hline(img, 8, 23, 41, ok[0])

    # Helper to draw one slim clothbound book upper half + one deep oxblood leather pocket
    def draw_pocket_and_book(px0, py0, book_ramp, label_col):
        # px0..px0+7 = 8px wide pocket, py0..py0+7 = 8px deep pocket
        # Slim clothbound book (6px wide: bx0..bx0+5 = px0+1..px0+6), protruding 7px above pocket
        bx0 = px0 + 1
        bx1 = px0 + 6
        by_top = py0 - 7

        # Cast shadow of book & pocket onto the golden oak board to the right and below
        if px0 + 8 <= 28:
            vline(img, px0 + 8, max(13, by_top + 2), py0 + 7, ok[1])
        if py0 + 8 <= 38:
            hline(img, px0 + 1, min(28, px0 + 8), py0 + 8, ok[1])

        # Book 3/4 top edge (2 rows: back cloth cover edge + crisp white page block)
        hline(img, bx0, bx1, by_top, book_ramp[0])
        px(img, bx0, by_top + 1, book_ramp[0])
        px(img, bx0 + 1, by_top + 1, book_ramp[5])  # Cloth spine fold highlight
        hline(img, bx0 + 2, bx1 - 1, by_top + 1, wh[6])  # Crisp white page-block top
        px(img, bx1, by_top + 1, book_ramp[1])

        # Book bright upper front clothbound cover (5 rows: by_top+2 .. py0-1)
        for by in range(by_top + 2, py0):
            px(img, bx0, by, book_ramp[0])
            px(img, bx0 + 1, by, book_ramp[5])  # Lit cloth spine ridge
            for bx in range(bx0 + 2, bx1):
                if by == by_top + 2:
                    col = book_ramp[5] if bx == bx0 + 2 else book_ramp[4]
                elif bx == bx1 - 1 and by >= py0 - 2:
                    col = book_ramp[3]
                else:
                    col = book_ramp[4]
                px(img, bx, by, col)
            px(img, bx1, by, book_ramp[0])

        # Small contrasting library title plate on upper half of book cover
        px(img, bx0 + 2, by_top + 3, label_col)
        px(img, bx0 + 3, by_top + 3, label_col)

        # Deep Oxblood Leather Pocket (8px wide x 8px tall: px0..px0+7, py0..py0+7)
        px1 = px0 + 7
        # Row 0: Rolled oxblood leather top rim
        px(img, px0, py0, ox[0])
        hline(img, px0 + 1, px0 + 4, py0, ox[4])
        hline(img, px0 + 5, px1 - 1, py0, ox[3])
        px(img, px1, py0, ox[0])

        # Row 1: Recessed crease below rolled rim + tiny brass corner rivets
        px(img, px0, py0 + 1, ox[0])
        px(img, px0 + 1, py0 + 1, yl[4])
        hline(img, px0 + 2, px1 - 2, py0 + 1, ox[1])
        px(img, px1 - 1, py0 + 1, yl[3])
        px(img, px1, py0 + 1, ox[0])

        # Rows 2..6: Deep sculpted oxblood leather pouch with side gusset shading
        for ly in range(py0 + 2, py0 + 7):
            px(img, px0, ly, ox[0])
            px(img, px1, ly, ox[0])
            for lx in range(px0 + 1, px1):
                rel_x = lx - (px0 + 1)
                rel_y = ly - (py0 + 2)
                if rel_x == 0:
                    col = ox[3] if rel_y < 4 else ox[2]
                elif rel_x in (1, 2) and rel_y <= 1:
                    col = ox[3]
                elif rel_x >= 4:
                    # Right leather gusset shadow showing pocket depth
                    col = ox[1]
                elif rel_y == 4:
                    # Subtle saddle-stitching dot pattern near bottom of leather pocket
                    col = ox[3] if (rel_x % 2 == 1) else ox[1]
                else:
                    col = ox[2]
                px(img, lx, ly, col)

        # Row 7: Bottom leather outline seam
        hline(img, px0, px1, py0 + 7, ox[0])

    # 5. Three stepped deep oxblood pockets stepping down left -> center -> right
    # Step 1 (high left): sky-blue slim clothbound book
    draw_pocket_and_book(3, 17, bl, cr[6])
    # Step 2 (mid center, +6px down): bright saffron-gold slim clothbound book
    draw_pocket_and_book(12, 23, yl, rd[2])
    # Step 3 (low right, +12px down): bright emerald-green slim clothbound book
    draw_pocket_and_book(21, 29, gr, cr[6])

    return img


def draw_ink_swatch_book():
    """fa-library-ink-swatch-book: 32x16 px.
    A large square album lies open on the floor with four broad leaves staggered
    like steps, exposing solid blue, ocher, green and vermilion edges.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    dw = C["darkwood"]
    cr = C["cream"]
    bl = C["blue"]
    oc = C["yellow"]  # Raw & golden yellow-ocher ramp
    gr = C["green"]
    vm = C["red"]  # Warm cinnabar-vermilion ramp
    sh_core = C["ink"][0]
    sh_soft = C["pavement"][0]

    # 1. Floor contact shadow (y = 14..15) including arched spine hollow at x = 13..15
    hline(img, 3, 12, 15, sh_core)
    px(img, 2, 15, sh_soft)
    hline(img, 13, 15, 14, sh_core)
    hline(img, 13, 15, 15, sh_soft)
    hline(img, 16, 29, 15, sh_core)
    px(img, 30, 15, sh_soft)

    # 2. Open Large Square Album Hardcovers (x = 1..30, y = 1..14)
    # Slight 3/4 perspective taper on outer cover edges
    for y in range(1, 15):
        lx = 3 if y <= 2 else (2 if y <= 6 else 1)
        rx = 28 if y <= 2 else (29 if y <= 6 else 30)
        if y == 1:
            hline(img, lx, 13, 1, dw[0])
            hline(img, 15, rx, 1, dw[0])
        elif y == 14:
            hline(img, lx + 1, 12, 14, dw[0])
            hline(img, 16, rx, 14, dw[0])
        else:
            # Left board base fill
            px(img, lx, y, dw[0])
            for x in range(lx + 1, 14):
                px(img, x, y, dw[3] if y < 12 else dw[2])
            # Right board base fill (visible around back-right & bottom of staggered leaves)
            px(img, rx, y, dw[0])
            for x in range(15, rx):
                px(img, x, y, dw[2] if x < rx - 1 else dw[1])

    # Left hardcover front board bevel & thickness (y = 12..13)
    hline(img, 2, 8, 12, dw[4])
    hline(img, 9, 13, 12, dw[3])
    hline(img, 2, 12, 13, dw[2])
    px(img, 1, 13, dw[0])

    # Central spine binding & arched spine bridge (x = 14)
    px(img, 14, 2, dw[0])
    vline(img, 14, 3, 9, cr[1])
    vline(img, 14, 10, 11, cr[0])
    px(img, 14, 12, dw[3])
    px(img, 14, 13, dw[0])
    px(img, 13, 13, dw[0])
    px(img, 15, 13, dw[0])

    # 3. Left Open Album Wing: Broad Cream Page + Page-Block Front Thickness (y = 2..11)
    for y in range(2, 9):
        lx_page = 4 if y <= 3 else 3
        for x in range(lx_page, 14):
            if x == 13:
                col = cr[3]  # Gentle roll into spine gutter
            elif x == 12 and y >= 6:
                col = cr[4]
            elif y <= 4 and x <= 9:
                col = cr[6]
            else:
                col = cr[5]
            px(img, x, y, col)
        px(img, lx_page - 1, y, cr[0] if y >= 7 else dw[3])

    # Neat subtle archival ruling & 4 tiny reference ink dabs on left index page
    hline(img, 5, 11, 3, cr[3])
    px(img, 5, 5, bl[3])
    hline(img, 7, 11, 5, cr[3])
    px(img, 5, 6, oc[3])
    px(img, 5, 7, gr[3])
    hline(img, 7, 10, 7, cr[3])
    px(img, 5, 8, vm[3])

    # Left page-block front face strata (y = 9..11)
    hline(img, 3, 11, 9, cr[3])
    hline(img, 12, 13, 9, cr[2])
    hline(img, 3, 7, 10, cr[4])
    hline(img, 8, 12, 10, cr[2])
    px(img, 13, 10, cr[1])
    hline(img, 3, 13, 11, cr[0])

    # 4. Right Open Album Wing: Four Broad Leaves Staggered Like Steps (Painter's Order: Bottom -> Top)
    # Leaf 4 (Bottom broad leaf, x = 15..29, y = 5..13) -> Solid VERMILION edge
    rect(img, 15, 5, 28, 12, vm[3])
    # Lit top rim of exposed vermilion step (right fore-edge x=27..28 & front ledge y=12)
    vline(img, 27, 5, 12, vm[4])
    px(img, 27, 5, vm[5])
    px(img, 27, 6, vm[5])
    vline(img, 28, 5, 12, vm[3])
    hline(img, 15, 22, 12, vm[4])
    hline(img, 23, 27, 12, vm[3])
    # Shaded vertical step thickness & dark vermilion outline
    hline(img, 15, 28, 13, vm[2])
    px(img, 28, 13, vm[1])
    vline(img, 29, 5, 13, vm[0])
    hline(img, 27, 28, 4, vm[0])

    # Leaf 3 (3rd broad leaf, x = 15..26, y = 4..11) -> Solid GREEN edge
    rect(img, 15, 4, 25, 10, gr[3])
    vline(img, 24, 4, 10, gr[4])
    px(img, 24, 4, gr[5])
    px(img, 24, 5, gr[5])
    vline(img, 25, 4, 10, gr[3])
    hline(img, 15, 21, 10, gr[4])
    hline(img, 22, 25, 10, gr[3])
    # Shaded vertical step riser onto vermilion leaf below
    hline(img, 15, 25, 11, gr[1])
    vline(img, 26, 4, 11, gr[0])
    hline(img, 24, 25, 3, gr[0])

    # Leaf 2 (2nd broad leaf, x = 15..23, y = 3..9) -> Solid OCHER edge
    rect(img, 15, 3, 22, 8, oc[3])
    vline(img, 21, 3, 8, oc[4])
    px(img, 21, 3, oc[5])
    px(img, 21, 4, oc[5])
    vline(img, 22, 3, 8, oc[3])
    hline(img, 15, 19, 8, oc[4])
    hline(img, 20, 22, 8, oc[3])
    # Shaded vertical step riser onto green leaf below
    hline(img, 15, 22, 9, oc[1])
    vline(img, 23, 3, 9, oc[0])
    hline(img, 21, 22, 2, oc[0])

    # Leaf 1 (Top broad leaf, x = 15..20, y = 2..7) -> Broad cream sheet with Solid BLUE edge
    # Broad cream top surface matching open left page
    for y in range(2, 6):
        for x in range(15, 19):
            if x == 15:
                col = cr[4]
            elif y <= 3:
                col = cr[6]
            else:
                col = cr[5]
            px(img, x, y, col)
    hline(img, 15, 18, 1, cr[0])
    # Neat blue swatch stamp on top leaf
    px(img, 16, 3, bl[4])
    px(img, 17, 3, bl[3])

    # Solid BLUE outer edge of Leaf 1 (right fore-edge x = 19..20 & front step y = 6..7)
    px(img, 19, 1, bl[0])
    px(img, 20, 1, bl[0])
    vline(img, 19, 2, 6, bl[5])
    px(img, 19, 6, bl[4])
    vline(img, 20, 2, 7, bl[0])
    hline(img, 15, 18, 6, bl[4])
    px(img, 15, 6, bl[5])
    # Shaded vertical step riser onto ocher leaf below
    hline(img, 15, 19, 7, bl[1])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-spiral-podium", (32, 48), draw_spiral_podium()),
        ("fa-library-brochure-pockets", (32, 48), draw_brochure_pockets()),
        ("fa-library-ink-swatch-book", (32, 16), draw_ink_swatch_book()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()