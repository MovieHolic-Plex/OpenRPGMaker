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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def put_px(px, w: int, h: int, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def draw_parrot_play_stand() -> Image.Image:
    random.seed(42)
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    wood = PAL["wood"]
    cha = PAL["cha"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    red = PAL["red"]
    teal = PAL["teal"]
    yellow = PAL["yellow"]
    straw = PAL["straw"]
    orange = PAL["orange"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under the round wooden base (shifted down-right)
    for y in range(34, 46):
        for x in range(3, 30):
            dist_sq = ((x - 15.8) / 13.4) ** 2 + ((y - 39.5) / 5.7) ** 2
            if dist_sq <= 1.0:
                if dist_sq > 0.84:
                    put_px(px, w, h, x, y, pavement[0])
                else:
                    put_px(px, w, h, x, y, ink[0])

    # 2. Round 3/4 wooden catch-tray base (visible recessed top plane + raised rim + front depth)
    cx, cy = 15.0, 36.0
    rx_out, ry_out = 13.2, 5.6
    depth = 3

    top_mask = set()
    col_bounds = {}
    for x in range(2, 29):
        ys = []
        for y in range(30, 43):
            if ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2 <= 1.0:
                top_mask.add((x, y))
                ys.append(y)
        if ys:
            col_bounds[x] = (min(ys), max(ys))

    base_total_mask = set(top_mask)
    for x, (_, y_max) in col_bounds.items():
        for dy in range(1, depth + 1):
            base_total_mask.add((x, y_max + dy))

    inner_tray_mask = set()
    for x, y in top_mask:
        if ((x - cx) / 10.8) ** 2 + ((y - 36.1) / 3.7) ** 2 <= 1.0:
            inner_tray_mask.add((x, y))

    # Draw vertical front side wall of the round wooden base
    for x, (_, y_max) in col_bounds.items():
        for dy in range(1, depth + 1):
            y = y_max + dy
            is_edge = (
                dy == depth
                or (x - 1, y) not in base_total_mask
                or (x + 1, y) not in base_total_mask
            )
            if is_edge:
                put_px(px, w, h, x, y, wood[0])
            else:
                if x <= 8:
                    c = wood[4] if dy == 1 else wood[3]
                elif x <= 16:
                    c = wood[3] if dy == 1 else wood[2]
                elif x <= 22:
                    c = wood[2] if dy == 1 else wood[1]
                else:
                    c = wood[1]
                put_px(px, w, h, x, y, c)

    # Subtle front grain details on the thick wooden base side
    put_px(px, w, h, 10, col_bounds[10][1] + 1, wood[4])
    put_px(px, w, h, 11, col_bounds[11][1] + 1, wood[4])
    put_px(px, w, h, 14, col_bounds[14][1] + 2, wood[1])
    put_px(px, w, h, 15, col_bounds[15][1] + 2, wood[1])

    # Draw top plane of the round wooden base (outer rim + recessed tray floor)
    for x, y in sorted(top_mask):
        _, y_max = col_bounds[x]
        is_outer_outline = (
            (x - 1, y) not in base_total_mask
            or (x + 1, y) not in base_total_mask
            or (x, y - 1) not in base_total_mask
        )
        if is_outer_outline:
            put_px(px, w, h, x, y, wood[0])
            continue

        if (x, y) not in inner_tray_mask:
            # Raised wooden tray rim
            if y == y_max:
                # Front bevel turning into the front vertical wall
                if x <= 12:
                    put_px(px, w, h, x, y, wood[4])
                elif x <= 20:
                    put_px(px, w, h, x, y, wood[3])
                else:
                    put_px(px, w, h, x, y, wood[2])
            else:
                if x <= 12 and y <= 37:
                    put_px(px, w, h, x, y, wood[6])
                elif x <= 19:
                    put_px(px, w, h, x, y, wood[5])
                elif x <= 24:
                    put_px(px, w, h, x, y, wood[4])
                else:
                    put_px(px, w, h, x, y, wood[3])
        else:
            # Recessed circular wooden tray floor
            if (x, y - 1) not in inner_tray_mask:
                # Inner rim vertical step
                if x <= 18:
                    put_px(px, w, h, x, y, wood[1])
                else:
                    put_px(px, w, h, x, y, wood[3])
            elif (x - 1, y) not in inner_tray_mask and x < 9:
                put_px(px, w, h, x, y, wood[1])
            elif (x, y - 2) not in inner_tray_mask and x <= 16:
                put_px(px, w, h, x, y, wood[2])
            else:
                put_px(px, w, h, x, y, wood[4] if x <= 16 else wood[3])

    # Wood grain & post cast shadow across the recessed tray floor
    for gx in range(7, 11):
        if (gx, 36) in inner_tray_mask:
            put_px(px, w, h, gx, 36, wood[5])
    for gx in range(12, 15):
        if (gx, 38) in inner_tray_mask:
            put_px(px, w, h, gx, 38, wood[5])
    for sy in range(36, 39):
        for sx in range(17, 23):
            if (sx, sy) in inner_tray_mask and (sx - 18) + (sy - 36) <= 4:
                put_px(px, w, h, sx, sy, wood[1] if sx <= 19 and sy <= 37 else wood[2])

    # Tiny scattered birdseed specks inside the catch tray
    put_px(px, w, h, 12, 38, yellow[4])
    put_px(px, w, h, 21, 35, straw[4])
    put_px(px, w, h, 20, 38, yellow[3])
    put_px(px, w, h, 8, 37, straw[5])

    # 3. Turned central wooden socket/hub + tall straight central post
    hub_mask = set()
    for y in range(34, 39):
        for x in range(11, 20):
            if ((x - 15.0) / 4.2) ** 2 + ((y - 36.2) / 1.8) ** 2 <= 1.0:
                hub_mask.add((x, y))
    for x, y in hub_mask:
        is_hub_edge = (
            (x - 1, y) not in hub_mask
            or (x + 1, y) not in hub_mask
            or (x, y + 1) not in hub_mask
        )
        if is_hub_edge and y >= 35:
            put_px(px, w, h, x, y, cha[0])
        else:
            if x <= 12:
                put_px(px, w, h, x, y, cha[5])
            elif x <= 14:
                put_px(px, w, h, x, y, cha[6])
            elif x == 15:
                put_px(px, w, h, x, y, cha[4])
            elif x <= 17:
                put_px(px, w, h, x, y, cha[2])
            else:
                put_px(px, w, h, x, y, cha[1])

    # Upper hub ring transition into the 5px straight column
    draw.rectangle([12, 34, 18, 35], fill=cha[4])
    put_px(px, w, h, 12, 34, cha[0])
    put_px(px, w, h, 12, 35, cha[0])
    put_px(px, w, h, 13, 34, cha[5])
    put_px(px, w, h, 13, 35, cha[5])
    put_px(px, w, h, 14, 35, cha[6])
    put_px(px, w, h, 16, 34, cha[3])
    put_px(px, w, h, 16, 35, cha[2])
    put_px(px, w, h, 17, 34, cha[2])
    put_px(px, w, h, 17, 35, cha[1])
    put_px(px, w, h, 18, 34, cha[0])
    put_px(px, w, h, 18, 35, cha[0])

    # Tall straight central wooden post (x = 13..17, y = 8..34)
    for y in range(8, 35):
        put_px(px, w, h, 13, y, cha[0])
        put_px(px, w, h, 14, y, cha[6] if y in (11, 12, 13, 14, 19, 20, 21, 28, 29, 30) else cha[5])
        put_px(px, w, h, 15, y, cha[3] if y in (15, 22, 31, 34) else cha[4])
        put_px(px, w, h, 16, y, cha[1] if y in (9, 10, 25, 26) else cha[2])
        put_px(px, w, h, 17, y, cha[0])

    # 4. Side-mounted stainless steel seed dish (clamped to right side of post at y = 21..27)
    # 3/4 curved steel mounting band around the central post + short bracket arm
    put_px(px, w, h, 13, 23, steel[0])
    put_px(px, w, h, 13, 24, steel[0])
    put_px(px, w, h, 17, 23, steel[0])
    put_px(px, w, h, 14, 23, steel[1])
    put_px(px, w, h, 15, 23, steel[1])
    put_px(px, w, h, 16, 23, steel[1])
    put_px(px, w, h, 14, 24, steel[5])
    put_px(px, w, h, 15, 24, steel[4])
    put_px(px, w, h, 16, 24, steel[2])
    put_px(px, w, h, 14, 25, steel[0])
    put_px(px, w, h, 15, 25, steel[0])
    put_px(px, w, h, 16, 25, steel[0])
    # Bracket arm (x = 17..19)
    for bx in (17, 18, 19):
        put_px(px, w, h, bx, 23, steel[0])
        put_px(px, w, h, bx, 24, steel[4] if bx < 19 else steel[3])
        put_px(px, w, h, bx, 25, steel[0])

    # Steel seed dish bowl with visible 3/4 top seed opening (x = 19..29, y = 21..27)
    for sx in range(21, 28):
        put_px(px, w, h, sx, 21, steel[0])

    # Row 22: upper bowl opening + birdseed
    row22 = {
        20: steel[0],
        21: steel[5],
        22: yellow[4],
        23: yellow[5],
        24: straw[4],
        25: yellow[3],
        26: straw[3],
        27: steel[3],
        28: steel[0],
    }
    for sx, col in row22.items():
        put_px(px, w, h, sx, 22, col)

    # Row 23: widest seed opening filled with golden millet & seed mix
    row23 = {
        19: steel[0],
        20: steel[6],
        21: yellow[5],
        22: yellow[4],
        23: orange[3],
        24: yellow[5],
        25: straw[4],
        26: yellow[3],
        27: yellow[2],
        28: steel[3],
        29: steel[0],
    }
    for sx, col in row23.items():
        put_px(px, w, h, sx, 23, col)

    # Row 24: front elliptical metallic rim of the seed bowl
    row24 = {
        19: steel[0],
        20: steel[5],
        21: steel[6],
        22: steel[6],
        23: steel[6],
        24: steel[4],
        25: steel[4],
        26: steel[3],
        27: steel[2],
        28: steel[2],
        29: steel[0],
    }
    for sx, col in row24.items():
        put_px(px, w, h, sx, 24, col)

    # Row 25: upper curved metallic front wall
    row25 = {
        19: steel[0],
        20: steel[3],
        21: steel[6],
        22: steel[6],
        23: steel[4],
        24: steel[4],
        25: steel[3],
        26: steel[2],
        27: steel[1],
        28: steel[1],
        29: steel[0],
    }
    for sx, col in row25.items():
        put_px(px, w, h, sx, 25, col)

    # Row 26: lower curved metallic front wall
    row26 = {
        20: steel[0],
        21: steel[4],
        22: steel[5],
        23: steel[3],
        24: steel[3],
        25: steel[2],
        26: steel[1],
        27: steel[1],
        28: steel[0],
    }
    for sx, col in row26.items():
        put_px(px, w, h, sx, 26, col)

    # Row 27: curved bottom outline of bowl
    for sx in range(21, 28):
        put_px(px, w, h, sx, 27, steel[0])

    # 5. Horizontal wooden perch bar on top (x = 2..28, y = 3..7) + central steel T-joint
    for x in range(3, 28):
        put_px(px, w, h, x, 3, cedar[0])
        put_px(px, w, h, x, 4, cedar[6] if x <= 21 else cedar[5])
        put_px(px, w, h, x, 5, cedar[4] if x <= 23 else cedar[3])
        put_px(px, w, h, x, 6, cedar[2])
        put_px(px, w, h, x, 7, cedar[0])

    # Rounded dowel ends (3/4 lit left end-cap + shaded right end)
    for y in (4, 5, 6):
        put_px(px, w, h, 2, y, cedar[0])
        put_px(px, w, h, 28, y, cedar[0])
    put_px(px, w, h, 3, 5, cedar[5])
    put_px(px, w, h, 3, 6, cedar[3])
    put_px(px, w, h, 27, 4, cedar[4])
    put_px(px, w, h, 27, 5, cedar[2])

    # Subtle bird-grip wood texture ticks on top horizontal perch bar
    for gx in (5, 9, 19, 23, 26):
        put_px(px, w, h, gx, 4, cedar[4])
        put_px(px, w, h, gx, 5, cedar[3])

    # Central steel T-joint bracket clamping top perch bar to vertical post (x = 13..17, y = 2..9)
    for x in (14, 15, 16):
        put_px(px, w, h, x, 2, steel[0])
    for y in range(3, 9):
        put_px(px, w, h, 13, y, steel[0])
        put_px(px, w, h, 14, y, steel[6] if y in (3, 4) else steel[5])
        put_px(px, w, h, 15, y, steel[5] if y == 3 else steel[4])
        put_px(px, w, h, 16, y, steel[3] if y <= 4 else steel[2])
        put_px(px, w, h, 17, y, steel[0])
    # Center rivet & 3/4 curved bottom rim of T-collar
    put_px(px, w, h, 15, 5, steel[1])
    put_px(px, w, h, 15, 6, steel[6])
    for x in (14, 15, 16):
        put_px(px, w, h, x, 9, steel[0])

    # 6. Small angled red ladder on left side (connecting top perch bar down into tray floor)
    # Top steel hooks clasping the horizontal perch bar (x = 6 and x = 11, y = 5..7)
    for hx in (6, 11):
        put_px(px, w, h, hx, 5, steel[0])
        put_px(px, w, h, hx, 6, steel[5])
        put_px(px, w, h, hx, 7, steel[3])

    rung_centers = {12, 18, 24, 30}
    rung_outlines = {11, 13, 17, 19, 23, 25, 29, 31}

    for y in range(8, 37):
        x0 = 5 if y <= 20 else 4
        # Left rail (x0 .. x0+2) & Right rail (x0+5 .. x0+7)
        if y == 36:
            # Bottom rail caps planted on recessed tray floor
            for rx in (x0, x0 + 1, x0 + 2, x0 + 5, x0 + 6, x0 + 7):
                put_px(px, w, h, rx, y, red[0])
            # 1px contact shadow of ladder feet on tray floor
            put_px(px, w, h, x0 + 1, 37, wood[1])
            put_px(px, w, h, x0 + 2, 37, wood[1])
            put_px(px, w, h, x0 + 6, 37, wood[1])
            put_px(px, w, h, x0 + 7, 37, wood[1])
            continue

        put_px(px, w, h, x0, y, red[0])
        put_px(px, w, h, x0 + 1, y, red[5] if y % 6 != 1 else red[4])
        put_px(px, w, h, x0 + 2, y, red[0])

        put_px(px, w, h, x0 + 5, y, red[0])
        put_px(px, w, h, x0 + 6, y, red[4] if y % 6 != 1 else red[3])
        put_px(px, w, h, x0 + 7, y, red[0])

        if y in rung_outlines:
            put_px(px, w, h, x0 + 3, y, red[0])
            put_px(px, w, h, x0 + 4, y, red[0])
        elif y in rung_centers:
            # Mortised horizontal rung joining seamlessly into both red rails
            put_px(px, w, h, x0 + 2, y, red[3])
            put_px(px, w, h, x0 + 3, y, red[5])
            put_px(px, w, h, x0 + 4, y, red[4])
            put_px(px, w, h, x0 + 5, y, red[2])

    # Top rail outline caps right under the steel hooks
    put_px(px, w, h, 5, 7, red[0])
    put_px(px, w, h, 7, 7, red[0])
    put_px(px, w, h, 10, 7, red[0])
    put_px(px, w, h, 12, 7, red[0])

    # 7. Hanging ring toy dangling under the right side of the top perch bar (x = 19..27, y = 8..17)
    # Steel suspension link at y = 8
    put_px(px, w, h, 22, 8, steel[0])
    put_px(px, w, h, 23, 8, steel[5])
    put_px(px, w, h, 24, 8, steel[0])

    # 9x9 hollow teal ring with 3x3 transparent center hole (x = 22..24, y = 12..14)
    ring_rows = {
        9: {21: teal[0], 22: teal[0], 23: teal[4], 24: teal[0], 25: teal[0]},
        10: {
            20: teal[0],
            21: teal[5],
            22: teal[5],
            23: teal[5],
            24: teal[4],
            25: teal[3],
            26: teal[0],
        },
        11: {
            19: teal[0],
            20: teal[5],
            21: teal[4],
            22: teal[0],
            23: teal[0],
            24: teal[0],
            25: teal[3],
            26: teal[2],
            27: teal[0],
        },
        12: {19: teal[0], 20: teal[5], 21: teal[0], 25: teal[0], 26: teal[3], 27: teal[0]},
        13: {19: teal[0], 20: teal[4], 21: teal[0], 25: teal[0], 26: teal[2], 27: teal[0]},
        14: {19: teal[0], 20: teal[4], 21: teal[0], 25: teal[0], 26: teal[2], 27: teal[0]},
        15: {
            19: teal[0],
            20: teal[3],
            21: teal[3],
            22: teal[0],
            23: teal[0],
            24: teal[0],
            25: teal[2],
            26: teal[1],
            27: teal[0],
        },
        16: {
            20: teal[0],
            21: teal[3],
            22: teal[2],
            23: teal[2],
            24: teal[2],
            25: teal[1],
            26: teal[0],
        },
        17: {21: teal[0], 22: teal[0], 23: teal[0], 24: teal[0], 25: teal[0]},
    }
    for ry, cols_map in ring_rows.items():
        for rx, col in cols_map.items():
            put_px(px, w, h, rx, ry, col)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-parrot-play-stand"
    sprite = draw_parrot_play_stand()
    validate_sprite(sprite, (32, 48))

    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()