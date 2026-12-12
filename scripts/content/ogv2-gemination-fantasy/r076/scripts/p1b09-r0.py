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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(h) + (255,) for h in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE_HEX.values() for h in shades}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PAL[ramp][idx]


def put(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hspan(img: Image.Image, x0: int, x1: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, rgba)


def vspan(img: Image.Image, x: int, y0: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(img, x, y, rgba)


def draw_foxglove_bell(img: Image.Image, cx: int, top_y: int, tilt: int = 0) -> None:
    """Draws a 5x5 drooping pink foxglove bell flower with green calyx and spotted throat."""
    # Green calyx cap connecting to pedicel
    put(img, cx, top_y, col("foliage", 4))
    put(img, cx + (1 if tilt >= 0 else -1), top_y, col("foliage", 2))

    # Row 1: narrow upper bell hood
    y1 = top_y + 1
    put(img, cx - 1, y1, col("pink", 0))
    put(img, cx, y1, col("pink", 4))
    put(img, cx + 1, y1, col("pink", 3))
    put(img, cx + 2 if tilt > 0 else cx - 2 if tilt < 0 else cx + 1, y1, col("pink", 0))
    if tilt == 0:
        put(img, cx + 2, y1, col("pink", 0))
        put(img, cx + 1, y1, col("pink", 3))

    # Row 2: tubular middle body
    y2 = top_y + 2
    x_shift = 1 if tilt > 0 else (-1 if tilt < 0 else 0)
    bx = cx + x_shift
    put(img, bx - 2, y2, col("pink", 0))
    put(img, bx - 1, y2, col("pink", 5))
    put(img, bx, y2, col("pink", 4))
    put(img, bx + 1, y2, col("pink", 2))
    put(img, bx + 2, y2, col("pink", 0))

    # Row 3: flared bell skirt
    y3 = top_y + 3
    put(img, bx - 2, y3, col("pink", 0))
    put(img, bx - 1, y3, col("pink", 4))
    put(img, bx, y3, col("pink", 3))
    put(img, bx + 1, y3, col("pink", 2))
    put(img, bx + 2, y3, col("pink", 0))

    # Row 4: open bell mouth with speckled pale throat
    y4 = top_y + 4
    put(img, bx - 2, y4, col("pink", 0))
    put(img, bx - 1, y4, col("white", 5))
    put(img, bx, y4, col("pink", 1))
    put(img, bx + 1, y4, col("pink", 5))
    put(img, bx + 2, y4, col("pink", 0))

    # Lower lip outline under flared mouth
    y5 = top_y + 5
    put(img, bx - 1, y5, col("pink", 0))
    put(img, bx, y5, col("pink", 0))
    put(img, bx + 1, y5, col("pink", 0))


def make_boot_planter() -> Image.Image:
    """fa-lodge-foxglove-boot-planter: 32x32 worn brown riding boot planter with pink foxglove spray."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Ground contact shadow (heel-down + forefoot, lifting under arch & curled toe)
    hspan(img, 6, 13, 29, col("ink", 0))
    hspan(img, 7, 12, 30, col("asphalt", 0))
    hspan(img, 13, 15, 28, col("ink", 0))
    hspan(img, 13, 15, 29, col("asphalt", 0))
    hspan(img, 15, 24, 29, col("ink", 0))
    hspan(img, 16, 23, 30, col("asphalt", 0))
    hspan(img, 24, 26, 28, col("asphalt", 0))
    put(img, 26, 27, col("asphalt", 1))

    # 2. Boot shaft, ankle, vamp, heel, and curled-forward toe
    # Vertical column bounds x -> (top_y, bot_y) for boot lower body (below cuff y=15)
    boot_cols = {
        6: (23, 27),
        7: (15, 28),
        8: (15, 28),
        9: (15, 28),
        10: (15, 28),
        11: (15, 28),
        12: (15, 28),
        13: (15, 26),
        14: (15, 26),
        15: (15, 27),
        16: (15, 28),
        17: (15, 28),
        18: (15, 28),
        19: (19, 28),
        20: (20, 28),
        21: (21, 28),
        22: (21, 28),
        23: (21, 27),
        24: (20, 26),
        25: (19, 25),
        26: (19, 24),
        27: (20, 22),
    }

    for x, (ty, by) in boot_cols.items():
        for y in range(ty, by + 1):
            # Outlines
            is_left_edge = (x - 1 not in boot_cols) or (y < boot_cols[x - 1][0]) or (y > boot_cols[x - 1][1])
            is_right_edge = (x + 1 not in boot_cols) or (y < boot_cols[x + 1][0]) or (y > boot_cols[x + 1][1])
            if y == by:
                put(img, x, y, col("darkwood", 0))
            elif y == ty and x >= 19:
                put(img, x, y, col("wood", 0))
            elif is_left_edge or is_right_edge:
                if y >= by - 1:
                    put(img, x, y, col("darkwood", 0))
                else:
                    put(img, x, y, col("wood", 0))
            else:
                # Stacked heel & sole layers
                if x <= 12 and y >= 25:
                    if x == 12:
                        put(img, x, y, col("darkwood", 0))
                    elif y == 26:
                        put(img, x, y, col("darkwood", 4 if x <= 9 else 2))
                    else:
                        put(img, x, y, col("darkwood", 3 if x <= 9 else 1))
                elif y == by - 1:
                    # Thick leather sole
                    put(img, x, y, col("darkwood", 3 if x < 20 else 2))
                elif y == by - 2 and x >= 15:
                    # Stitched welt line
                    put(img, x, y, col("cha", 5) if x % 2 == 0 else col("wood", 2))
                else:
                    # Cylindrical & 3/4 top-plane leather shading
                    if x <= 18 and y <= 23:
                        # Vertical shaft + ankle
                        if x in (8, 9):
                            shade = 5
                        elif x in (10, 11):
                            shade = 6 if y < 20 else 5
                        elif x in (12, 13, 14):
                            shade = 4
                        elif x in (15, 16):
                            shade = 3
                        else:
                            shade = 2
                        put(img, x, y, col("wood", shade))
                    else:
                        # 3/4 instep top-plane & curled toe box
                        depth_from_top = y - ty
                        if depth_from_top == 1:
                            put(img, x, y, col("wood", 6 if x <= 25 else 5))
                        elif depth_from_top == 2:
                            put(img, x, y, col("wood", 5 if x <= 24 else 4))
                        elif depth_from_top == 3:
                            put(img, x, y, col("wood", 4 if x <= 22 else 3))
                        else:
                            put(img, x, y, col("wood", 3 if x <= 19 else 2))

    # Worn leather scuff marks, heel counter seam, and ankle slouch creases
    put(img, 25, 20, col("cha", 6))
    put(img, 26, 20, col("cha", 6))
    put(img, 24, 21, col("cha", 6))
    put(img, 19, 21, col("cha", 6))
    put(img, 20, 21, col("cha", 5))
    put(img, 9, 24, col("cha", 5))
    put(img, 10, 24, col("cha", 5))
    # Curved heel counter seam
    put(img, 8, 23, col("wood", 2))
    put(img, 9, 23, col("wood", 3))
    put(img, 11, 24, col("wood", 2))
    # Ankle flex creases
    hspan(img, 9, 15, 19, col("wood", 2))
    hspan(img, 10, 14, 18, col("cha", 5))
    hspan(img, 10, 16, 21, col("wood", 2))
    hspan(img, 11, 15, 20, col("wood", 5))
    # Dark leather ankle strap & small worn brass spur-buckle
    hspan(img, 8, 17, 22, col("darkwood", 2))
    put(img, 8, 22, col("darkwood", 4))
    put(img, 9, 22, col("darkwood", 3))
    put(img, 12, 22, col("yellow", 5))
    put(img, 13, 22, col("yellow", 3))
    put(img, 12, 23, col("yellow", 3))
    put(img, 13, 23, col("yellow", 1))
    # Under-cuff cast shadow on upper shaft
    hspan(img, 8, 17, 17, col("wood", 1))
    put(img, 9, 17, col("wood", 2))

    # 3. Wide open riding boot cuff in 3/4 top-down view (x=5..20, y=10..16)
    for y in range(10, 17):
        for x in range(5, 21):
            dx = (x - 12.5) / 7.6
            dy = (y - 13.0) / 3.3
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d >= 0.72:
                    put(img, x, y, col("wood", 0))
                else:
                    # Front folded cuff collar vs back rim
                    if y >= 14:
                        if x <= 10:
                            put(img, x, y, col("cha", 6) if y == 14 else col("wood", 5))
                        elif x <= 15:
                            put(img, x, y, col("wood", 5 if y == 14 else 4))
                        else:
                            put(img, x, y, col("wood", 3 if y == 14 else 2))
                    else:
                        put(img, x, y, col("wood", 3 if x <= 12 else 2))

    # Cuff outer outline cleanup and potting soil bed inside wide cuff mouth
    hspan(img, 8, 17, 10, col("wood", 0))
    hspan(img, 6, 19, 16, col("wood", 0))
    put(img, 5, 13, col("wood", 0))
    put(img, 20, 13, col("wood", 0))
    put(img, 5, 14, col("wood", 0))
    put(img, 20, 14, col("wood", 0))
    put(img, 6, 15, col("wood", 0))
    put(img, 19, 15, col("wood", 0))
    hspan(img, 8, 17, 15, col("wood", 5))
    hspan(img, 9, 13, 15, col("cha", 6))
    hspan(img, 15, 18, 15, col("wood", 3))

    # Potting soil filling the open cuff mouth (x=7..18, y=11..14)
    for y in range(11, 15):
        for x in range(7, 19):
            dx = (x - 12.5) / 5.6
            dy = (y - 12.6) / 1.9
            if dx * dx + dy * dy <= 1.0:
                if (x + y) % 3 == 0:
                    put(img, x, y, col("soil", 3))
                elif (x * 3 + y) % 4 == 0:
                    put(img, x, y, col("soil", 1))
                else:
                    put(img, x, y, col("soil", 2))
    hspan(img, 9, 16, 11, col("soil", 0))

    # 4. Basal foxglove green leaves sprouting out of the open cuff
    # Left draping leaf (x=3..9, y=10..14)
    left_leaf = [
        (5, 10, 0), (6, 10, 0), (7, 10, 0),
        (4, 11, 0), (5, 11, 5), (6, 11, 5), (7, 11, 4), (8, 11, 3),
        (3, 12, 0), (4, 12, 6), (5, 12, 4), (6, 12, 3), (7, 12, 2), (8, 12, 1),
        (3, 13, 0), (4, 13, 3), (5, 13, 2), (6, 13, 0),
        (4, 14, 0),
    ]
    for lx, ly, s in left_leaf:
        put(img, lx, ly, col("foliage", s))

    # Right spreading leaf (x=16..23, y=10..14)
    right_leaf = [
        (17, 10, 0), (18, 10, 0), (19, 10, 0), (20, 10, 0),
        (16, 11, 2), (17, 11, 4), (18, 11, 5), (19, 11, 4), (20, 11, 3), (21, 11, 0),
        (17, 12, 1), (18, 12, 3), (19, 12, 4), (20, 12, 3), (21, 12, 2), (22, 12, 0),
        (19, 13, 0), (20, 13, 2), (21, 13, 3), (22, 13, 2), (23, 13, 0),
        (21, 14, 0), (22, 14, 0),
    ]
    for lx, ly, s in right_leaf:
        put(img, lx, ly, col("foliage", s))

    # Small front-center leaf overlapping cuff lip (x=11..14, y=13..16)
    front_leaf = [
        (11, 13, 3), (12, 13, 4), (13, 13, 3),
        (10, 14, 0), (11, 14, 5), (12, 14, 4), (13, 14, 2), (14, 14, 0),
        (11, 15, 0), (12, 15, 3), (13, 15, 0),
    ]
    for lx, ly, s in front_leaf:
        put(img, lx, ly, col("foliage", s))

    # 5. Single arching foxglove stem rising from cuff and curving over boot
    stem_pts = [
        (12, 12), (12, 11), (11, 10), (11, 9), (11, 8),
        (11, 7), (11, 6), (12, 5), (12, 4), (13, 3),
        (14, 2), (15, 2), (16, 2), (17, 2), (18, 2),
        (19, 2), (20, 2), (21, 2), (22, 3), (23, 3),
    ]
    for sx, sy in stem_pts:
        put(img, sx, sy, col("foliage", 4))
        if sy >= 5:
            put(img, sx + 1, sy, col("foliage", 1))
            put(img, sx - 1, sy, col("foliage", 0))
        else:
            put(img, sx, sy - 1, col("foliage", 0))

    # Short green pedicels linking bells to the single spray stem
    put(img, 9, 5, col("foliage", 3))
    put(img, 10, 5, col("foliage", 2))
    put(img, 10, 2, col("foliage", 3))
    put(img, 11, 2, col("foliage", 2))
    put(img, 13, 5, col("foliage", 3))
    put(img, 14, 5, col("foliage", 3))
    put(img, 18, 3, col("foliage", 3))

    # Four hanging open pink bell flowers along the arching spray
    draw_foxglove_bell(img, 8, 5, tilt=-1)
    draw_foxglove_bell(img, 9, 1, tilt=-1)
    draw_foxglove_bell(img, 14, 6, tilt=0)
    draw_foxglove_bell(img, 19, 3, tilt=0)

    # Apical unopened pink foxglove buds at the arching spray tip (x=22..27, y=2..6)
    bud1 = [
        (23, 4, "foliage", 3),
        (23, 5, "pink", 0), (24, 4, "pink", 0), (25, 4, "pink", 0),
        (24, 5, "pink", 5), (25, 5, "pink", 3), (26, 5, "pink", 0),
        (24, 6, "pink", 0), (25, 6, "pink", 2), (26, 6, "pink", 0),
        (25, 7, "pink", 0),
    ]
    bud2 = [
        (24, 2, "foliage", 4),
        (25, 2, "pink", 0), (26, 2, "pink", 0),
        (25, 3, "pink", 5), (26, 3, "pink", 3), (27, 3, "pink", 0),
        (26, 4, "pink", 0),
    ]
    for bx, by, rmp, idx in bud1 + bud2:
        put(img, bx, by, col(rmp, idx))

    return img


def draw_coiled_russet_lead(img: Image.Image, cx: float, cy: float, clasp_side: str) -> None:
    """Draws a tight 3/4-oval spiral coil of russet leather dog lead with a steel clasp."""
    for y in range(int(cy - 4), int(cy + 5)):
        for x in range(int(cx - 5), int(cx + 6)):
            dx = (x - cx) / 5.1
            dy = (y - cy) / 3.3
            r = math.sqrt(dx * dx + dy * dy)
            if r <= 1.02:
                if r >= 0.86:
                    put(img, x, y, col("brick", 0))
                elif 0.50 <= r <= 0.64:
                    # Dark spiral groove separating outer and inner leather turns
                    ang = math.atan2(dy, dx)
                    if -0.4 <= ang <= 0.4 and clasp_side == "left":
                        put(img, x, y, col("brick", 4))
                    elif 2.6 <= abs(ang) and clasp_side == "right":
                        put(img, x, y, col("brick", 4))
                    else:
                        put(img, x, y, col("brick", 0 if dy > 0 else 1))
                elif r < 0.22:
                    # Dark center hole of coiled lead
                    put(img, x, y, col("brick", 0))
                else:
                    # Russet leather strap surface lit from top-left
                    light = -0.65 * dx - 0.75 * dy
                    if light > 0.35:
                        put(img, x, y, col("brick", 6))
                    elif light > 0.05:
                        put(img, x, y, col("brick", 5))
                    elif light > -0.30:
                        put(img, x, y, col("brick", 4))
                    else:
                        put(img, x, y, col("brick", 3 if r < 0.5 else 2))

    # Metal trigger-snap dog leash hook resting on the coil
    hx = int(cx + 2) if clasp_side == "left" else int(cx + 1)
    hy = int(cy + 1)
    put(img, hx, hy, col("steel", 1))
    put(img, hx + 1, hy, col("steel", 6))
    put(img, hx + 2, hy, col("steel", 4))
    put(img, hx + 1, hy + 1, col("steel", 3))
    put(img, hx + 2, hy + 1, col("steel", 1))


def make_leash_basket() -> Image.Image:
    """fa-lodge-leash-basket: 32x32 broad wicker basket, thick leather rein handle, 2 rolled russet leads, front brass buckle."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Ground contact shadow under broad basket base
    for y in range(27, 31):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.8
            dy = (y - 28.5) / 1.8
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(img, x, y, col("ink", 0) if d < 0.65 else col("asphalt", 0))

    # 2. Broad wicker basket front body (y=14..28, tapering from x=2..29 to x=6..25)
    for y in range(14, 29):
        t = max(0.0, (y - 14.0) / 14.0)
        half_w = 13.5 - 3.6 * (t ** 1.35)
        # Curve bottom smoothly on y=27..28
        if y == 27:
            half_w -= 1.2
        elif y == 28:
            half_w -= 3.6
        x_left = int(round(15.5 - half_w))
        x_right = int(round(15.5 + half_w))

        for x in range(x_left, x_right + 1):
            is_border = (x == x_left) or (x == x_right) or (y == 28)
            if y == 27 and (x <= x_left + 1 or x >= x_right - 1):
                is_border = True
            if is_border:
                put(img, x, y, col("straw", 0))
            else:
                # 3D cylinder light from top-left across wicker weave
                nx = (x - 15.5) / max(1.0, half_w)
                base_shade = 3
                if nx < -0.40:
                    base_shade = 4
                elif nx < 0.15:
                    base_shade = 3
                elif nx < 0.58:
                    base_shade = 2
                else:
                    base_shade = 1

                if y >= 26:
                    # Braided bottom wicker foot ring
                    weave_mod = 1 if (x + y) % 2 == 0 else -1
                    s = max(1, min(5, base_shade + weave_mod - (1 if y == 27 else 0)))
                    put(img, x, y, col("straw", s))
                else:
                    # Alternating woven horizontal wicker reed bundles & vertical stakes
                    row_grp = (y - 14) // 2
                    phase = (x + row_grp * 2) % 4
                    if (y - 14) % 2 == 0:
                        if phase in (0, 1):
                            s = min(5, base_shade + 1)
                        elif phase == 2:
                            s = base_shade
                        else:
                            s = max(0, base_shade - 1)
                    else:
                        if phase in (2, 3):
                            s = base_shade
                        else:
                            s = max(1, base_shade - 1)
                    put(img, x, y, col("straw", s))

    # 3. Basket 3/4 oval mouth top plane & braided wicker rim (x=2..29, y=9..19)
    # First fill dark basket interior cavity
    for y in range(10, 19):
        for x in range(3, 29):
            dx = (x - 15.5) / 11.8
            dy = (y - 14.0) / 3.9
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col("wood", 0) if y < 14 else col("straw", 0))

    # Back half of braided wicker rim (y=9..14) drawn behind leads
    for y in range(9, 15):
        for x in range(2, 30):
            dx_o = (x - 15.5) / 13.8
            dy_o = (y - 14.0) / 5.1
            dx_i = (x - 15.5) / 11.3
            dy_i = (y - 14.0) / 3.5
            do = dx_o * dx_o + dy_o * dy_o
            di = dx_i * dx_i + dy_i * dy_i
            if do <= 1.0 and di >= 0.92:
                if do >= 0.84 or di <= 1.04:
                    put(img, x, y, col("straw", 0))
                else:
                    twist = (x + y) % 3
                    base = 4 if x < 16 else 3
                    s = min(5, base + (1 if twist == 0 else (0 if twist == 1 else -1)))
                    put(img, x, y, col("straw", s))

    # 4. Two rolled russet dog leads filling the oval mouth side-by-side
    draw_coiled_russet_lead(img, 10.5, 14.0, "left")
    draw_coiled_russet_lead(img, 20.5, 14.0, "right")
    # Crisp dark separation shadow between the two rolled leads
    vspan(img, 15, 11, 17, col("brick", 0))
    put(img, 16, 12, col("brick", 1))
    put(img, 16, 16, col("brick", 0))

    # Front half of braided wicker rim (y=14..19) framing the bottom of the oval mouth
    for y in range(14, 20):
        for x in range(2, 30):
            dx_o = (x - 15.5) / 13.8
            dy_o = (y - 14.0) / 5.2
            dx_i = (x - 15.5) / 11.4
            dy_i = (y - 13.8) / 3.5
            do = dx_o * dx_o + dy_o * dy_o
            di = dx_i * dx_i + dy_i * dy_i
            if y >= 15 and do <= 1.0 and di >= 0.95:
                if do >= 0.85:
                    put(img, x, y, col("straw", 0))
                elif di <= 1.12 and y <= 17:
                    put(img, x, y, col("straw", 1))
                else:
                    twist = (x - y) % 3
                    base = 4 if x < 14 else (3 if x < 22 else 2)
                    s = max(1, min(5, base + (1 if twist == 0 else (0 if twist == 1 else -1))))
                    put(img, x, y, col("straw", s))
    # Shadow line directly underneath the protruding front braided rim
    for x in range(5, 27):
        ry = int(round(14.0 + 5.2 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 13.8) ** 2)))) + 1
        if 18 <= ry <= 20:
            put(img, x, ry, col("straw", 1 if x < 18 else 0))

    # 5. Vertical dark leather billet strap + gleaming brass buckle on the front face
    for y in range(18, 28):
        put(img, 13, y, col("wood", 0))
        put(img, 14, y, col("wood", 4 if y < 25 else 3))
        put(img, 15, y, col("wood", 3))
        put(img, 16, y, col("wood", 2))
        put(img, 17, y, col("wood", 2 if y < 25 else 1))
        put(img, 18, y, col("wood", 0))
    # Pointed strap tip at bottom
    put(img, 13, 27, col("straw", 2))
    put(img, 18, 27, col("straw", 1))
    hspan(img, 14, 17, 27, col("wood", 0))

    # Brass buckle on the front (x=12..19, y=20..25)
    hspan(img, 13, 18, 20, col("yellow", 0))
    hspan(img, 13, 18, 25, col("yellow", 0))
    vspan(img, 12, 21, 24, col("yellow", 0))
    vspan(img, 19, 21, 24, col("yellow", 0))
    # Top & left lit brass frame bars
    put(img, 13, 21, col("yellow", 5))
    put(img, 14, 21, col("yellow", 5))
    put(img, 15, 21, col("yellow", 4))
    put(img, 16, 21, col("yellow", 4))
    put(img, 17, 21, col("yellow", 3))
    put(img, 18, 21, col("yellow", 3))
    put(img, 13, 22, col("yellow", 4))
    put(img, 13, 23, col("yellow", 4))
    put(img, 13, 24, col("yellow", 3))
    # Right & bottom shaded brass frame bars
    put(img, 18, 22, col("yellow", 3))
    put(img, 18, 23, col("yellow", 2))
    put(img, 18, 24, col("yellow", 1))
    put(img, 14, 24, col("yellow", 3))
    put(img, 15, 24, col("yellow", 3))
    put(img, 16, 24, col("yellow", 2))
    put(img, 17, 24, col("yellow", 2))
    # Inner dark leather window & central brass buckle tongue/prong
    put(img, 14, 22, col("wood", 1))
    put(img, 14, 23, col("wood", 2))
    put(img, 17, 22, col("wood", 0))
    put(img, 17, 23, col("wood", 1))
    put(img, 15, 22, col("yellow", 5))
    put(img, 16, 22, col("yellow", 4))
    put(img, 15, 23, col("yellow", 4))
    put(img, 16, 23, col("yellow", 2))

    # 6. Thick leather rein handle arching over the basket (attaching at left/right rims)
    for x in range(3, 29):
        nx = (x - 15.5) / 12.5
        arch_cy = 3.5 + 10.0 * (nx * nx)
        y_top = int(round(arch_cy - 1.5))
        y_bot = y_top + 3
        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot:
                put(img, x, y, col("wood", 0))
            elif y == y_top + 1:
                # Lit upper bevel of thick leather rein
                if x < 13:
                    put(img, x, y, col("wood", 6) if x % 3 != 0 else col("cha", 6))
                elif x < 21:
                    put(img, x, y, col("wood", 5))
                else:
                    put(img, x, y, col("wood", 4))
            else:
                # Rich saddle-brown lower core of rein strap
                put(img, x, y, col("wood", 4 if x < 15 else (3 if x < 23 else 2)))

    # Vertical side outline closures & leather handle anchor tabs with brass rivets at x=2..5, 26..29
    for y in range(12, 17):
        put(img, 2, y, col("wood", 0))
        put(img, 3, y, col("wood", 5 if y < 15 else 4))
        put(img, 4, y, col("wood", 3))
        put(img, 5, y, col("wood", 0))

        put(img, 26, y, col("wood", 0))
        put(img, 27, y, col("wood", 3))
        put(img, 28, y, col("wood", 2))
        put(img, 29, y, col("wood", 0))
    hspan(img, 2, 5, 17, col("wood", 0))
    hspan(img, 26, 29, 17, col("wood", 0))
    # Brass handle rivets
    put(img, 3, 15, col("yellow", 5))
    put(img, 28, 15, col("yellow", 3))

    return img


def make_cedar_bank_bed() -> Image.Image:
    """fa-lodge-cedar-bank-bed: 32x32 deep cedar drawer on squat feet, low scooped front, iron pull, green wool oval pad."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Contact shadow beneath squat feet and recessed under-drawer clearance
    hspan(img, 3, 8, 29, col("ink", 0))
    hspan(img, 4, 7, 30, col("asphalt", 0))
    hspan(img, 23, 28, 29, col("ink", 0))
    hspan(img, 24, 27, 30, col("asphalt", 0))
    hspan(img, 8, 23, 27, col("ink", 0))
    hspan(img, 8, 23, 28, col("asphalt", 0))
    hspan(img, 9, 22, 29, col("asphalt", 1))

    # 2. Squat turned cedar bun feet at front-left (x=3..7) and front-right (x=24..28), y=26..29
    for fx0, is_left in ((3, True), (24, False)):
        vspan(img, fx0, 27, 28, col("cedar", 0))
        vspan(img, fx0 + 4, 27, 28, col("cedar", 0))
        hspan(img, fx0 + 1, fx0 + 3, 29, col("cedar", 0))
        if is_left:
            put(img, fx0 + 1, 27, col("cedar", 5))
            put(img, fx0 + 2, 27, col("cedar", 4))
            put(img, fx0 + 3, 27, col("cedar", 2))
            put(img, fx0 + 1, 28, col("cedar", 4))
            put(img, fx0 + 2, 28, col("cedar", 3))
            put(img, fx0 + 3, 28, col("cedar", 1))
        else:
            put(img, fx0 + 1, 27, col("cedar", 4))
            put(img, fx0 + 2, 27, col("cedar", 3))
            put(img, fx0 + 3, 27, col("cedar", 1))
            put(img, fx0 + 1, 28, col("cedar", 3))
            put(img, fx0 + 2, 28, col("cedar", 2))
            put(img, fx0 + 3, 28, col("cedar", 1))

    # 3. Deep cedar drawer back wall, side wall top planes, and dark interior corners (x=2..29, y=5..16)
    hspan(img, 3, 28, 5, col("cedar", 0))
    put(img, 2, 6, col("cedar", 0))
    put(img, 29, 6, col("cedar", 0))
    for x in range(3, 29):
        if x < 14:
            put(img, x, 6, col("cedar", 6 if x % 4 != 0 else 5))
        elif x < 23:
            put(img, x, 6, col("cedar", 5))
        else:
            put(img, x, 6, col("cedar", 4))
    hspan(img, 4, 27, 7, col("cedar", 1))

    # Deep drawer interior wooden cavity (visible in corners around oval wool pad)
    for y in range(8, 17):
        for x in range(5, 27):
            put(img, x, y, col("cedar", 1 if x > 8 and y < 11 else 0))

    # Left & right side wall 3/4 top edges (y=6..13)
    for y in range(6, 14):
        put(img, 2, y, col("cedar", 0))
        put(img, 3, y, col("cedar", 6 if y < 10 else 5))
        put(img, 4, y, col("cedar", 0))

        put(img, 27, y, col("cedar", 0))
        put(img, 28, y, col("cedar", 4 if y < 10 else 3))
        put(img, 29, y, col("cedar", 0))
    # Corner joinery detail on top side rails
    put(img, 3, 7, col("cedar", 3))
    put(img, 3, 12, col("cedar", 3))
    put(img, 28, 7, col("cedar", 2))
    put(img, 28, 12, col("cedar", 2))

    # 4. Thick oval pad of green wool nestled in the drawer (x=5..26, y=7..18)
    # First draw thick vertical front bolster of the wool pad (y=11..18) so it shows through the scoop
    for y in range(11, 19):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.8
            dy = (y - 13.5) / 4.4
            if dx * dx + dy * dy <= 1.0:
                if x <= 11:
                    put(img, x, y, col("midori", 3))
                elif x <= 19:
                    put(img, x, y, col("midori", 2))
                else:
                    put(img, x, y, col("midori", 1))

    # Next draw plump top oval crown of the green wool pad (y=7..15) with piped welt seam
    for y in range(7, 16):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.8
            dy = (y - 11.2) / 4.1
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d >= 0.83 and y <= 13:
                    put(img, x, y, col("midori", 0))
                elif d >= 0.78 and y >= 13:
                    # Plump piped wool welt seam separating top crown from thick bolster edge
                    put(img, x, y, col("midori", 5 if x < 16 else 4))
                else:
                    # Directional top-left wool shading + subtle woven texture
                    light = -0.55 * dx - 0.75 * dy
                    tex = 0.06 if (x + y) % 2 == 0 else -0.04
                    val = light + tex
                    if val > 0.42:
                        put(img, x, y, col("midori", 6))
                    elif val > 0.14:
                        put(img, x, y, col("midori", 5))
                    elif val > -0.22:
                        put(img, x, y, col("midori", 4))
                    else:
                        put(img, x, y, col("midori", 3))

    # Three cozy quilted wool tuft dimples across the cushion crown
    for tx, ty in ((10, 11), (15, 11), (21, 11)):
        put(img, tx, ty, col("midori", 1))
        put(img, tx - 1, ty, col("midori", 2))
        put(img, tx + 1, ty + 1, col("midori", 6 if tx < 18 else 5))
        put(img, tx, ty + 1, col("midori", 5 if tx < 18 else 4))

    # 5. Front face of the deep cedar drawer with LOW SCOOPED FRONT (x=2..29, y=13..26)
    def scoop_top_y(x_pos: int) -> int:
        if x_pos <= 7 or x_pos >= 24:
            return 13
        if x_pos in (8, 23):
            return 14
        if x_pos in (9, 22):
            return 15
        if x_pos in (10, 11, 20, 21):
            return 16
        return 17

    for x in range(2, 30):
        ty = scoop_top_y(x)
        for y in range(ty, 27):
            if x == 2 or x == 29 or y == 26:
                put(img, x, y, col("cedar", 0))
            elif y == ty:
                put(img, x, y, col("cedar", 0))
            elif y == ty + 1:
                # Upward-facing beveled rim of front board and low curved scoop
                if x < 15:
                    put(img, x, y, col("cedar", 6 if x in (4, 5, 6, 12, 13, 14) else 5))
                elif x < 23:
                    put(img, x, y, col("cedar", 5))
                else:
                    put(img, x, y, col("cedar", 4))
            else:
                # Vertical front cedar plank face with top-left to bottom-right shading & wood grain
                if x < 11:
                    base = 4
                elif x < 21:
                    base = 3
                else:
                    base = 2

                # Subtle horizontal cedar heartwood grain streaks
                if y == 19 and 5 <= x <= 10:
                    s = 5
                elif y == 22 and 6 <= x <= 11:
                    s = 5
                elif y == 21 and 20 <= x <= 26:
                    s = 1
                elif y == 25:
                    # Moulded bottom drawer trim rail
                    s = min(5, base + 1) if x < 18 else base
                else:
                    s = base
                put(img, x, y, col("cedar", s))

    # Smooth inner outline along the curved vertical drop walls of the scoop (x=8..11 and x=20..23)
    put(img, 8, 15, col("cedar", 5))
    put(img, 9, 16, col("cedar", 5))
    put(img, 22, 16, col("cedar", 3))
    put(img, 23, 15, col("cedar", 3))

    # Exposed antique drawer dovetail joints along left (x=3..4) and right (x=27..28) front stiles
    for dy in (16, 19, 22, 24):
        put(img, 3, dy, col("cedar", 2))
        put(img, 4, dy, col("cedar", 2))
        put(img, 3, dy + 1 if dy < 24 else dy - 1, col("cedar", 5))
        put(img, 27, dy, col("cedar", 1))
        put(img, 28, dy, col("cedar", 1))

    # 6. Wrought-iron drawer pull centered below the low scoop (x=12..19, y=20..23)
    hspan(img, 13, 18, 20, col("steel", 0))
    put(img, 12, 21, col("steel", 0))
    put(img, 13, 21, col("steel", 4))
    put(img, 14, 21, col("steel", 5))
    put(img, 15, 21, col("steel", 5))
    put(img, 16, 21, col("steel", 4))
    put(img, 17, 21, col("steel", 3))
    put(img, 18, 21, col("steel", 3))
    put(img, 19, 21, col("steel", 0))

    put(img, 12, 22, col("steel", 0))
    put(img, 13, 22, col("steel", 2))
    put(img, 14, 22, col("steel", 3))
    put(img, 15, 22, col("steel", 3))
    put(img, 16, 22, col("steel", 2))
    put(img, 17, 22, col("steel", 2))
    put(img, 18, 22, col("steel", 1))
    put(img, 19, 22, col("steel", 0))

    # Dark recessed grip pocket under the iron cup/bail pull + cast shadow on cedar front
    hspan(img, 13, 18, 23, col("steel", 0))
    hspan(img, 14, 17, 24, col("cedar", 1))

    return img


def validate_sprite(sprite_id: str, img: Image.Image) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected size (32, 32), got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main() -> None:
    random.seed(16034)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to ensure PIL drawing module availability per contract
    _ = ImageDraw

    sprites = {
        "fa-lodge-foxglove-boot-planter": make_boot_planter(),
        "fa-lodge-leash-basket": make_leash_basket(),
        "fa-lodge-cedar-bank-bed": make_cedar_bank_bed(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()