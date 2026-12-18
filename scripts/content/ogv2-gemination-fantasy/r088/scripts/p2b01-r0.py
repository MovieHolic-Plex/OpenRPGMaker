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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    v = h.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(h) for shades in PALETTE.values() for h in shades
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def put(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hline(img: Image.Image, x0: int, x1: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, rgba)


def vline(img: Image.Image, x: int, y0: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, rgba)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=rgba)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


def draw_stein_bath() -> Image.Image:
    """
    fa-dwarven-iron-beer-stein-bath: 32x32 px.
    A bath-sized copper tankard sits on a flat iron foot, with an open oval
    of blue water and one enormous square handle rising above the side.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(101)

    # Copper ramp
    cop_out = col("brick", 0)    # #2e1830 darkest copper outline
    cop_dk2 = col("orange", 0)   # #4a2028
    cop_dk1 = col("orange", 1)   # #783420
    cop_mid = col("orange", 2)   # #a85420
    cop_lit = col("orange", 3)   # #d07a2c
    cop_hi1 = col("orange", 4)   # #e8a448
    cop_hi2 = col("orange", 5)   # #f6cc7c

    # Iron ramp
    irn_out = col("steel", 0)    # #1c1c2c
    irn_dk2 = col("steel", 1)    # #30303f
    irn_dk1 = col("steel", 2)    # #484a58
    irn_mid = col("steel", 3)    # #646874
    irn_lit = col("steel", 4)    # #848a92
    irn_hi1 = col("steel", 5)    # #a8aeb0
    irn_hi2 = col("steel", 6)    # #cdd2d0

    # Shadow colors
    shd_core = col("ink", 0)
    shd_soft = col("pavement", 0)

    cx = 11.5

    # 1. Soft opaque contact shadow under the flat iron foot
    for y in range(27, 31):
        for x in range(1, 24):
            dx = (x - cx) / 11.2
            dy = (y - 27.6) / 3.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(img, x, y, shd_core if d < 0.78 else shd_soft)

    # 2. Flat iron foot (wide plinth/flange base y=22..29, x=1..22)
    foot_rx = 10.8
    foot_ry = 3.3
    for x in range(1, 23):
        dx = (x - cx) / foot_rx
        if abs(dx) > 1.0:
            continue
        span = math.sqrt(max(0.0, 1.0 - dx * dx)) * foot_ry
        y_top = int(round(24.7 - span))
        y_shelf_bot = int(round(24.7 + span))
        y_bot = y_shelf_bot + 2

        # Determine horizontal cylindrical shading on iron foot
        if x <= 2:
            edge_c = irn_mid
        elif x <= 5:
            edge_c = irn_lit
        elif x <= 8:
            edge_c = irn_hi1
        elif x <= 13:
            edge_c = irn_mid
        elif x <= 17:
            edge_c = irn_dk1
        elif x <= 20:
            edge_c = irn_dk2
        else:
            edge_c = irn_out

        # Top flat shelf of the iron foot
        for y in range(y_top, y_shelf_bot + 1):
            if y == y_top or x == 1 or x == 22:
                put(img, x, y, irn_out)
            else:
                shelf_c = irn_hi1 if x < 10 else (irn_lit if x < 15 else irn_mid)
                put(img, x, y, shelf_c)

        # Front vertical thickness of the flat iron foot
        for y in range(y_shelf_bot, y_bot + 1):
            if y == y_bot or x == 1 or x == 22:
                put(img, x, y, irn_out)
            elif y == y_shelf_bot:
                lip_c = irn_hi2 if 4 <= x <= 8 else (irn_hi1 if x < 13 else irn_mid)
                put(img, x, y, lip_c)
            else:
                put(img, x, y, edge_c)

    # Iron rivets along the flat foot
    for rx_pos, r_col in [(4, irn_hi2), (9, irn_hi2), (14, irn_lit), (19, irn_mid)]:
        dx = (rx_pos - cx) / foot_rx
        y_rv = int(round(24.7 + math.sqrt(max(0.0, 1.0 - dx * dx)) * foot_ry)) + 1
        put(img, rx_pos, y_rv, r_col)

    # 3. Enormous square handle on right side rising well above the rim (x=20..30, y=2..23)
    # Draw outer solid block then carve inner cutout (x=24..26, y=6..19)
    rect(img, 20, 2, 30, 5, cop_out)     # Top horizontal arm
    rect(img, 27, 2, 30, 23, cop_out)    # Outer vertical post
    rect(img, 20, 2, 23, 11, cop_out)    # Inner rising post from upper side/rim
    rect(img, 20, 19, 30, 23, cop_out)   # Bottom horizontal return arm

    # Shade top horizontal arm (3/4 top face at y=3, front face at y=4)
    hline(img, 21, 29, 3, cop_hi2)
    put(img, 28, 3, cop_hi1)
    put(img, 29, 3, cop_lit)
    hline(img, 21, 28, 4, cop_lit)
    put(img, 29, 4, cop_mid)

    # Shade rising inner post (x=21..22, y=3..10)
    vline(img, 21, 3, 10, cop_hi1)
    vline(img, 22, 4, 10, cop_lit)

    # Shade outer vertical post (x=28..29, y=4..22)
    vline(img, 28, 4, 21, cop_hi1)
    vline(img, 29, 4, 22, cop_dk1)
    put(img, 28, 5, cop_lit)

    # Shade bottom horizontal return arm (y=19..23, x=21..29)
    hline(img, 21, 27, 20, cop_hi1)
    hline(img, 21, 28, 21, cop_mid)
    hline(img, 21, 29, 22, cop_dk1)

    # Carve clean square interior opening of handle
    for y in range(6, 19):
        for x in range(24, 27):
            img.putpixel((x, y), (0, 0, 0, 0))
    # Outline inner edges of cutout
    hline(img, 23, 27, 5, cop_out)
    hline(img, 23, 27, 19, cop_out)
    vline(img, 23, 5, 10, cop_out)
    vline(img, 27, 5, 19, cop_out)

    # 4. Copper tankard main cylindrical/slightly tapered body
    top_cy = 9.5
    bot_cy = 24.4
    top_rx, top_ry = 9.6, 4.5
    bot_rx, bot_ry = 9.9, 2.9

    for x in range(2, 22):
        dx_top = (x - cx) / top_rx
        dx_bot = (x - cx) / bot_rx
        y_start = int(round(top_cy + math.sqrt(max(0.0, 1.0 - dx_top * dx_top)) * top_ry)) - 1
        y_end = int(round(bot_cy + math.sqrt(max(0.0, 1.0 - dx_bot * dx_bot)) * bot_ry))

        # Cylindrical copper shading with top-left light
        if x == 2 or x == 21:
            base_c = cop_out
        elif x == 3:
            base_c = cop_mid
        elif x == 4:
            base_c = cop_lit
        elif 5 <= x <= 7:
            base_c = cop_hi1
        elif 8 <= x <= 11:
            base_c = cop_lit
        elif 12 <= x <= 15:
            base_c = cop_mid
        elif 16 <= x <= 18:
            base_c = cop_dk1
        else:
            base_c = cop_dk2

        curve_drop = int(round(math.sqrt(max(0.0, 1.0 - dx_bot * dx_bot)) * 2.4))
        rib1_y = 14 + curve_drop
        rib2_y = 19 + curve_drop

        for y in range(y_start, y_end + 1):
            if x == 2:
                put(img, x, y, cop_out)
                continue
            if x == 21:
                # Merge cleanly into handle mounts on right side
                if 6 <= y <= 10 or 19 <= y <= 22:
                    put(img, x, y, cop_dk2)
                else:
                    put(img, x, y, cop_out)
                continue
            if y == y_end:
                put(img, x, y, cop_out)
                continue

            c = base_c
            # Specular vertical sheen on lit left-front of copper bath
            if x == 6 and (y % 3 != 0):
                c = cop_hi2
            elif (x + y) % 5 == 0 and rng.random() < 0.45:
                # Subtle hammered copper facet texture
                if base_c == cop_hi1:
                    c = cop_lit
                elif base_c == cop_lit:
                    c = cop_hi1
                elif base_c == cop_mid:
                    c = cop_lit

            # Embossed horizontal copper bands
            if y == rib1_y or y == rib2_y:
                if x <= 8:
                    c = cop_hi2
                elif x <= 14:
                    c = cop_hi1
                elif x <= 18:
                    c = cop_mid
                else:
                    c = cop_dk1
            elif y == rib1_y + 1 or y == rib2_y + 1:
                c = cop_dk1 if x < 16 else cop_dk2

            put(img, x, y, c)

    # Forged iron handle mounting brackets bolted to the right side of tankard
    for by in (8, 20):
        rect(img, 20, by, 22, by + 2, irn_dk1)
        hline(img, 20, 22, by - 1, irn_out)
        hline(img, 20, 22, by + 3, irn_out)
        vline(img, 19, by, by + 2, irn_out)
        put(img, 20, by, irn_lit)
        put(img, 21, by + 1, irn_hi2)  # Iron bolt head

    # Re-verify rising handle post rises cleanly out of upper bracket above side rim
    vline(img, 20, 2, 7, cop_out)
    vline(img, 21, 3, 7, cop_hi1)
    vline(img, 22, 4, 7, cop_lit)
    vline(img, 23, 5, 7, cop_out)

    # 5. Open top copper rim and oval of blue bath water
    wat_dp = col("blue", 1)      # #1c3068
    wat_md = col("blue", 2)      # #2c4c90
    wat_lt = col("blue", 3)      # #4470b0
    wat_hi = col("blue", 4)      # #6c98cc
    wat_sp = col("blue", 5)      # #a0c0e0
    wat_fm = col("glass", 6)     # #c4e0e4

    for y in range(4, 15):
        for x in range(2, 22):
            dx_o = (x - cx) / top_rx
            dy_o = (y - top_cy) / top_ry
            do = dx_o * dx_o + dy_o * dy_o

            dx_i = (x - cx) / 7.7
            dy_i = (y - top_cy) / 3.2
            di = dx_i * dx_i + dy_i * dy_i

            if do <= 1.05:
                if di > 1.0:
                    # Copper rim top lip + outline
                    if do >= 0.80 or y == 4:
                        # Keep right side blended with rising handle at x=20..21, y=5..7
                        if 20 <= x <= 21 and 5 <= y <= 7:
                            put(img, x, y, cop_lit if x == 21 else cop_out)
                        else:
                            put(img, x, y, cop_out)
                    else:
                        if x + y < 18:
                            put(img, x, y, cop_hi2)
                        elif x < 14:
                            put(img, x, y, cop_hi1)
                        elif y > 10:
                            put(img, x, y, cop_lit)
                        else:
                            put(img, x, y, cop_mid)
                else:
                    # Inside the tankard opening: inner copper wall above water + blue water oval
                    dx_w = (x - cx) / 7.6
                    dy_w = (y - (top_cy + 1.0)) / 2.8
                    dw = dx_w * dx_w + dy_w * dy_w

                    if dw > 1.0 or y <= 6:
                        # Visible inner back copper wall above water level
                        if di > 0.78:
                            put(img, x, y, cop_dk2)
                        elif x < 9:
                            put(img, x, y, cop_dk1)
                        elif x < 15:
                            put(img, x, y, cop_mid)
                        else:
                            put(img, x, y, cop_lit)
                    else:
                        # Open oval of blue water
                        if y == 7 or (x <= 6 and y <= 9):
                            put(img, x, y, wat_dp)
                        elif x + y < 19:
                            put(img, x, y, wat_md)
                        elif x + y < 23:
                            put(img, x, y, wat_lt)
                        else:
                            put(img, x, y, wat_hi)

    # Crisp water surface ripples & meniscus highlights
    for wx in range(8, 13):
        put(img, wx, 9, wat_sp)
    put(img, 10, 9, wat_fm)
    for wx in range(12, 17):
        put(img, wx, 11, wat_sp)
    put(img, 14, 11, wat_fm)
    put(img, 7, 11, wat_sp)

    return img


def draw_wedge_bread_trolley() -> Image.Image:
    """
    fa-dwarven-wedge-bread-trolley: 48x32 px.
    Three tall triangular rye loaves stand crust-up in the notched bed of a
    low copper trolley, their pale cut faces visible above its broad iron wheels.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rng = random.Random(202)

    # Copper ramp
    cop_out = col("brick", 0)    # #2e1830
    cop_dk2 = col("orange", 0)   # #4a2028
    cop_dk1 = col("orange", 1)   # #783420
    cop_mid = col("orange", 2)   # #a85420
    cop_lit = col("orange", 3)   # #d07a2c
    cop_hi1 = col("orange", 4)   # #e8a448
    cop_hi2 = col("orange", 5)   # #f6cc7c

    # Iron ramp
    irn_out = col("steel", 0)    # #1c1c2c
    irn_dk2 = col("steel", 1)    # #30303f
    irn_dk1 = col("steel", 2)    # #484a58
    irn_mid = col("steel", 3)    # #646874
    irn_lit = col("steel", 4)    # #848a92
    irn_hi1 = col("steel", 5)    # #a8aeb0
    irn_hi2 = col("steel", 6)    # #cdd2d0

    # Rye crust ramp
    crs_out = col("darkwood", 0) # #140c14
    crs_dk2 = col("darkwood", 2) # #331e22
    crs_dk1 = col("darkwood", 3) # #462a28
    crs_mid = col("wood", 3)     # #633f2e
    crs_lit = col("wood", 4)     # #7e5536
    crs_hi1 = col("wood", 5)     # #9b6f44
    crs_hi2 = col("wood", 6)     # #b88c5c
    flr_lit = col("kinari", 3)   # #d6c4b4 flour score dust

    # Pale cut crumb ramp
    crm_por = col("cream", 1)    # #857466
    crm_shd = col("cream", 2)    # #ab9a78
    crm_mid = col("cream", 3)    # #cdbd92
    crm_lit = col("cream", 4)    # #e4d6a8
    crm_hi1 = col("cream", 5)    # #f2e8c4
    crm_hi2 = col("cream", 6)    # #faf3dc

    # Shadow
    shd_core = col("ink", 0)
    shd_soft = col("pavement", 0)

    # 1. Contact shadow beneath broad iron wheels & low trolley chassis
    hline(img, 5, 42, 29, shd_soft)
    hline(img, 6, 17, 29, shd_core)
    hline(img, 7, 16, 30, shd_core)
    put(img, 6, 30, shd_soft)
    put(img, 17, 30, shd_soft)

    hline(img, 30, 41, 29, shd_core)
    hline(img, 31, 40, 30, shd_core)
    put(img, 30, 30, shd_soft)
    put(img, 41, 30, shd_soft)

    # 2. Iron undercarriage axle & partial rear broad wheels for 3/4 depth
    rect(img, 14, 24, 33, 26, irn_dk2)
    hline(img, 14, 33, 26, irn_out)
    hline(img, 16, 29, 24, irn_dk1)

    for rwx in (14, 38):
        rect(img, rwx, 23, rwx + 4, 27, irn_dk2)
        vline(img, rwx + 4, 23, 27, irn_out)
        hline(img, rwx, rwx + 4, 27, irn_out)
        vline(img, rwx + 1, 24, 26, irn_dk1)

    # 3. Back wall, side walls, and interior floor of notched low copper trolley bed
    rect(img, 4, 12, 43, 21, cop_dk2)
    hline(img, 4, 43, 12, cop_out)
    hline(img, 5, 42, 13, cop_hi1)   # Back copper rail top plane
    hline(img, 5, 42, 14, cop_mid)

    # Left & right receding 3/4 copper bed side walls
    rect(img, 3, 13, 5, 22, cop_out)
    vline(img, 4, 13, 20, cop_hi2)
    vline(img, 5, 14, 20, cop_lit)

    rect(img, 42, 13, 44, 22, cop_out)
    vline(img, 42, 14, 20, cop_dk1)
    vline(img, 43, 13, 20, cop_lit)

    # Receding copper notch divider ribs between the 3 loaf slots
    for dx_div in (17, 30):
        vline(img, dx_div, 13, 20, cop_hi1)
        vline(img, dx_div + 1, 13, 20, cop_mid)

    # Forged iron pull-ring handle on left end & iron bumper bracket on right end
    rect(img, 1, 18, 3, 21, irn_out)
    put(img, 1, 19, irn_hi1)
    put(img, 2, 18, irn_hi2)
    put(img, 2, 20, irn_mid)

    rect(img, 44, 18, 46, 21, irn_out)
    put(img, 45, 18, irn_lit)
    put(img, 45, 19, irn_mid)

    # 4. Three tall triangular rye loaves standing crust-up in the notched bed
    # Each loaf has a 3/4 receding pitched dark rye crust top (depth=5px above front face)
    # and a tall upright triangular pale cut front face visible above the wheels.
    loaf_centers = [11, 24, 37]
    half_widths = [0, 1, 1, 2, 2, 2, 3, 3, 4, 4, 4, 5, 5]  # dy = 0..12 -> height 13px, base width 11px

    for lcx in loaf_centers:
        y_peak_front = 8
        depth = 5  # Receding crust height in 3/4 top-down view (y=3..8 at peak)

        # Compute front slope y for each x in [lcx - 5 .. lcx + 5]
        front_slope_y = {}
        for dy, hw in enumerate(half_widths):
            yf = y_peak_front + dy
            for x in range(lcx - hw, lcx + hw + 1):
                if x not in front_slope_y:
                    front_slope_y[x] = yf

        # Draw receding 3/4 pitched dark rye crust top surface ("crust-up")
        for x in range(lcx - 5, lcx + 6):
            yf = front_slope_y[x]
            yb = yf - depth
            for y in range(yb, yf + 1):
                if y == yb or (x == lcx - 5 and y <= yf) or (x == lcx + 5 and y <= yf):
                    put(img, x, y, crs_out)
                elif x == lcx:
                    # Top baked crust ridge crest
                    put(img, x, y, crs_hi2 if y < yf - 1 else crs_hi1)
                elif x < lcx:
                    # Top-left lit rye crust slope
                    put(img, x, y, crs_hi1 if x >= lcx - 2 else crs_lit)
                else:
                    # Right shaded rye crust slope
                    put(img, x, y, crs_dk1 if x <= lcx + 2 else crs_dk2)

        # Diagonal flour-dusted baker's score marks across the top rye crust
        for sy_off in (2, 4):
            put(img, lcx - 3, y_peak_front - depth + sy_off + 2, flr_lit)
            put(img, lcx - 2, y_peak_front - depth + sy_off + 1, flr_lit)
            put(img, lcx - 1, y_peak_front - depth + sy_off, crs_dk1)
            put(img, lcx + 1, y_peak_front - depth + sy_off + 1, crs_dk2)
            put(img, lcx + 2, y_peak_front - depth + sy_off + 2, crs_mid)

        # Draw tall triangular pale cut front face (y = 8..20)
        for dy, hw in enumerate(half_widths):
            y = y_peak_front + dy
            x_left = lcx - hw
            x_right = lcx + hw
            for x in range(x_left, x_right + 1):
                if dy == 0:
                    put(img, x, y, crs_dk1)
                elif x == x_left:
                    put(img, x, y, crs_mid if dy < 9 else crs_dk1)
                elif x == x_right:
                    put(img, x, y, crs_dk2 if dy < 9 else crs_out)
                else:
                    # Pale cut rye crumb interior shaded top-left to bottom-right
                    rel_x = x - lcx
                    if dy <= 4 and rel_x <= 0:
                        c = crm_hi2
                    elif rel_x < 0 and dy <= 9:
                        c = crm_hi1
                    elif rel_x <= 1 and dy <= 10:
                        c = crm_lit
                    elif dy <= 11:
                        c = crm_mid
                    else:
                        c = crm_shd
                    put(img, x, y, c)

        # Artisan rye crumb pores on the pale cut face
        pores = [(-1, 5, crm_shd), (1, 7, crm_por), (-2, 9, crm_shd), (2, 10, crm_shd), (0, 11, crm_por)]
        for px_off, py_off, p_col in pores:
            if rng.random() < 0.9:
                put(img, lcx + px_off, y_peak_front + py_off, p_col)

    # 5. Front notched copper trolley wall & low chassis beam (y=16..24)
    # Continuous low copper chassis beam at y=21..24
    rect(img, 3, 21, 44, 24, cop_out)
    hline(img, 4, 43, 21, cop_hi1)
    hline(img, 4, 43, 22, cop_lit)
    hline(img, 4, 43, 23, cop_dk1)

    # Stepped copper V/U notch lips under each loaf (y=20..21) framing the triangular loaf bases
    for lcx in loaf_centers:
        # Notch side shoulders rising toward divider posts
        put(img, lcx - 5, 19, cop_out)
        put(img, lcx - 5, 20, cop_hi1)
        put(img, lcx - 4, 20, cop_hi2)
        put(img, lcx + 5, 19, cop_out)
        put(img, lcx + 5, 20, cop_mid)
        put(img, lcx + 4, 20, cop_lit)
        hline(img, lcx - 3, lcx + 3, 21, cop_hi2)

    # Four raised copper notch posts along front rail (corners + between loaves, y=16..22)
    notch_posts = [(3, 5), (17, 18), (30, 31), (42, 44)]
    for px0, px1 in notch_posts:
        rect(img, px0, 16, px1, 22, cop_out)
        hline(img, px0, px1, 16, cop_out)
        for px in range(px0, px1 + 1):
            if px == 3 or px == 44:
                continue
            put(img, px, 17, cop_hi2 if px < 35 else cop_hi1)
            put(img, px, 18, cop_lit if px == px0 else cop_mid)
            put(img, px, 19, cop_lit if px == px0 else cop_mid)
            put(img, px, 20, cop_mid if px == px0 else cop_dk1)
        # Keep crisp dark vertical outline on inner notch walls
        if px0 > 3:
            vline(img, px0 - 1, 17, 19, cop_out)
        if px1 < 44:
            vline(img, px1 + 1, 17, 19, cop_out)

    # Copper rivets on front low chassis
    for rvx in (5, 21, 26, 42):
        put(img, rvx, 22, cop_hi2 if rvx < 30 else cop_hi1)

    # 6. Two broad iron wheels in foreground (each 11px wide x 9px tall: 3px broad tread + 8px disk)
    for wx0 in (6, 30):
        # Broad cylindrical iron tread on left side of wheel (wx0 .. wx0+3, y=21..29)
        for dy in range(9):
            y = 21 + dy
            inset = 2 if dy in (0, 8) else (1 if dy in (1, 7) else 0)
            tx_start = wx0 + inset
            tx_end = wx0 + 10 - inset

            for x in range(tx_start, tx_end + 1):
                is_border = (
                    dy in (0, 8)
                    or x == tx_start
                    or x == tx_end
                    or (dy in (1, 7) and (x == tx_start or x == tx_end))
                )
                if is_border:
                    put(img, x, y, irn_out)
                elif x < wx0 + 3 + (1 if dy in (1, 7) else 0):
                    # Broad outer iron tread barrel
                    if dy <= 2:
                        put(img, x, y, irn_hi2)
                    elif dy == 4:
                        put(img, x, y, irn_mid)  # Tread lug groove
                    elif dy <= 5:
                        put(img, x, y, irn_hi1)
                    elif dy == 6:
                        put(img, x, y, irn_lit)
                    else:
                        put(img, x, y, irn_dk1)
                else:
                    # Front circular iron wheel face & rim
                    fx = x - (wx0 + 6.5)
                    fy = y - 25.0
                    dist2 = fx * fx + fy * fy
                    if dist2 <= 1.6:
                        # Riveted axle hubcap
                        put(img, x, y, irn_hi2 if (fx <= 0 and fy <= 0) else irn_lit)
                    elif dist2 <= 6.2:
                        # Recessed dark iron wheel plate
                        put(img, x, y, irn_dk2 if (fx > 0 or fy > 0) else irn_dk1)
                    else:
                        # Heavy iron wheel rim bevel
                        put(img, x, y, irn_hi1 if (fx + fy < 0) else irn_mid)

            # Seam line separating broad tread cylinder from wheel front face
            seam_x = wx0 + 3 + (1 if dy in (1, 7) else 0)
            if 1 <= dy <= 7:
                put(img, seam_x, y, irn_dk2 if dy < 5 else irn_out)

    return img


def draw_stone_boot_locker() -> Image.Image:
    """
    fa-dwarven-stone-boot-locker: 32x48 px.
    A narrow basalt locker stands on splayed iron feet, with one tall square
    compartment above two open lower cubbies where copper-toed boots project forward.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    rng = random.Random(303)

    # Basalt stone ramp (asphalt + kuro)
    bas_out = col("kuro", 0)     # #14121f
    bas_cv  = col("kuro", 1)     # #201e30 deep cubby interior
    bas_dk2 = col("asphalt", 1)  # #2a2838
    bas_dk1 = col("asphalt", 2)  # #3a3848
    bas_mid = col("asphalt", 3)  # #4c4a5a
    bas_lit = col("asphalt", 4)  # #615f6e
    bas_hi1 = col("asphalt", 5)  # #787684
    bas_hi2 = col("kuro", 6)     # #949aa2 crisp top-left chisel edge

    # Iron ramp (for splayed feet, hinges, latch)
    irn_out = col("steel", 0)    # #1c1c2c
    irn_dk2 = col("steel", 1)    # #30303f
    irn_dk1 = col("steel", 2)    # #484a58
    irn_mid = col("steel", 3)    # #646874
    irn_lit = col("steel", 4)    # #848a92
    irn_hi1 = col("steel", 5)    # #a8aeb0
    irn_hi2 = col("steel", 6)    # #cdd2d0

    # Leather boot ramp
    lth_out = col("wood", 0)     # #1e1420
    lth_dk1 = col("wood", 1)     # #33202a
    lth_mid = col("wood", 2)     # #4a2e2c
    lth_lit = col("wood", 3)     # #633f2e
    lth_hi1 = col("wood", 4)     # #7e5536
    lth_hi2 = col("wood", 5)     # #9b6f44

    # Copper boot toe-cap ramp
    cop_out = col("brick", 0)    # #2e1830
    cop_dk1 = col("orange", 1)   # #783420
    cop_mid = col("orange", 2)   # #a85420
    cop_lit = col("orange", 3)   # #d07a2c
    cop_hi1 = col("orange", 4)   # #e8a448
    cop_hi2 = col("orange", 5)   # #f6cc7c

    # Shadow
    shd_core = col("ink", 0)
    shd_soft = col("pavement", 0)

    # 1. Contact shadow beneath splayed iron feet & narrow locker
    hline(img, 3, 28, 45, shd_soft)
    hline(img, 2, 7, 45, shd_core)
    hline(img, 3, 7, 46, shd_core)
    put(img, 2, 46, shd_soft)
    put(img, 8, 46, shd_soft)

    hline(img, 24, 29, 45, shd_core)
    hline(img, 24, 28, 46, shd_core)
    put(img, 23, 46, shd_soft)
    put(img, 29, 46, shd_soft)

    # 2. Rear splayed iron feet peeking slightly higher/inward for 3/4 depth
    rect(img, 8, 41, 10, 43, irn_dk2)
    hline(img, 8, 10, 43, irn_out)
    vline(img, 10, 41, 43, irn_out)

    rect(img, 21, 41, 23, 43, irn_dk2)
    hline(img, 21, 23, 43, irn_out)
    vline(img, 21, 41, 43, irn_out)

    # 3. Narrow basalt locker main monolith (x=5..26, y=2..41)
    # 3a. Top plane (y=2..12, ~27% of height, strict 3/4 top-down)
    rect(img, 5, 2, 26, 12, bas_out)
    # Chamfered top back corners
    img.putpixel((5, 2), (0, 0, 0, 0))
    img.putpixel((26, 2), (0, 0, 0, 0))
    put(img, 6, 2, bas_out)
    put(img, 25, 2, bas_out)
    put(img, 5, 3, bas_out)
    put(img, 26, 3, bas_out)

    for y in range(3, 12):
        for x in range(6, 26):
            if x + y < 22:
                c = bas_lit
            elif x + y < 30:
                c = bas_mid
            else:
                c = bas_dk1
            if (x * 7 + y * 13) % 17 == 0 and rng.random() < 0.6:
                c = bas_hi1 if c == bas_lit else bas_dk2
            put(img, x, y, c)

    # Chiseled inset dwarven border groove on top basalt slab
    hline(img, 8, 23, 5, bas_dk1)
    vline(img, 8, 5, 9, bas_dk1)
    hline(img, 8, 23, 9, bas_hi1)
    vline(img, 23, 5, 9, bas_hi1)

    # Front horizontal chisel ridge separating top plane from front face (y=12)
    hline(img, 6, 16, 12, bas_hi2)
    hline(img, 17, 22, 12, bas_hi1)
    hline(img, 23, 25, 12, bas_lit)

    # 3b. Front basalt body & pillars (y=13..41, x=5..26)
    rect(img, 5, 13, 26, 41, bas_out)

    # Left basalt pillar (x=6..7) & right basalt pillar (x=24..25)
    for y in range(13, 41):
        put(img, 6, y, bas_lit if y < 28 else bas_mid)
        put(img, 7, y, bas_mid if y < 28 else bas_dk1)
        put(img, 24, y, bas_dk1)
        put(img, 25, y, bas_dk2)

    # Dressed basalt masonry joints on outer pillars
    for jy in (19, 28, 35):
        hline(img, 6, 7, jy, bas_dk2)
        hline(img, 6, 7, jy + 1, bas_hi1)
        hline(img, 24, 25, jy, bas_out)
        hline(img, 24, 25, jy + 1, bas_mid)

    # Upper stone lintel (y=13)
    hline(img, 8, 23, 13, bas_mid)

    # 4. Upper tall square compartment (x=8..23, y=14..28 -> 16x15 square locker compartment)
    # Recessed compartment frame
    hline(img, 8, 23, 14, bas_out)
    vline(img, 8, 14, 28, bas_out)
    hline(img, 8, 23, 28, bas_lit)
    vline(img, 23, 14, 28, bas_mid)

    # Square basalt locker door (x=9..22, y=15..27)
    rect(img, 9, 15, 22, 27, bas_dk1)
    hline(img, 9, 21, 15, bas_mid)
    vline(img, 9, 15, 26, bas_mid)
    hline(img, 9, 22, 27, bas_dk2)
    vline(img, 22, 15, 27, bas_dk2)

    # Carved inner square dwarven panel on compartment door (x=11..20, y=17..25)
    hline(img, 11, 20, 17, bas_dk2)
    vline(img, 11, 17, 25, bas_dk2)
    hline(img, 12, 20, 25, bas_mid)
    vline(img, 20, 18, 25, bas_mid)

    # Locker ventilation slits inside upper square compartment
    hline(img, 13, 18, 19, bas_out)
    hline(img, 13, 18, 21, bas_out)

    # Forged iron strap hinges on left side of compartment door
    for hy in (17, 24):
        put(img, 8, hy, irn_dk1)
        put(img, 9, hy, irn_hi1)
        put(img, 10, hy, irn_lit)

    # Forged iron slide-latch handle on right side of compartment door
    rect(img, 19, 21, 21, 23, irn_dk2)
    put(img, 19, 21, irn_hi2)
    put(img, 20, 21, irn_hi1)
    put(img, 20, 22, irn_lit)

    # 5. Mid basalt shelf divider (y=29..30) & two open lower cubbies (y=31..39)
    hline(img, 6, 17, 29, bas_lit)
    hline(img, 18, 25, 29, bas_mid)
    hline(img, 6, 25, 30, bas_dk2)

    # Bottom basalt floor sill of locker (y=40..41)
    hline(img, 6, 16, 40, bas_lit)
    hline(img, 17, 25, 40, bas_mid)
    hline(img, 5, 26, 41, bas_out)

    # Open Left Cubby (x=8..14, y=31..39) & Open Right Cubby (x=17..23, y=31..39)
    for cub_x0, cub_x1 in [(8, 14), (17, 23)]:
        rect(img, cub_x0, 31, cub_x1, 39, bas_cv)
        # Deep ceiling/left cast shadow inside open cubby
        hline(img, cub_x0, cub_x1, 31, bas_out)
        hline(img, cub_x0, cub_x1, 32, bas_out)
        vline(img, cub_x0, 31, 38, bas_out)
        # Visible right inner stone wall & cubby floor corner
        vline(img, cub_x1, 33, 39, bas_dk2)
        hline(img, cub_x0 + 1, cub_x1, 39, bas_dk1)

    # Central basalt divider pillar between the two open cubbies (x=15..16, y=31..39)
    vline(img, 15, 31, 39, bas_mid)
    vline(img, 16, 31, 39, bas_dk2)

    # 6. Splayed iron feet at bottom corners angling outward (x=2..8 and x=23..29, y=40..45)
    # Left splayed iron foot
    rect(img, 4, 40, 7, 42, irn_out)
    put(img, 5, 40, irn_hi2)  # Corner rivet
    put(img, 6, 40, irn_lit)
    put(img, 5, 41, irn_hi1)
    put(img, 6, 41, irn_mid)
    # Outward diagonal splay to x=2..6 at y=42..45
    hline(img, 3, 7, 42, irn_out)
    put(img, 4, 42, irn_hi1)
    put(img, 5, 42, irn_lit)
    put(img, 6, 42, irn_dk1)

    hline(img, 2, 6, 43, irn_out)
    put(img, 3, 43, irn_hi2)
    put(img, 4, 43, irn_hi1)
    put(img, 5, 43, irn_mid)

    hline(img, 2, 6, 44, irn_out)
    put(img, 3, 44, irn_hi1)
    put(img, 4, 44, irn_lit)
    put(img, 5, 44, irn_dk1)
    hline(img, 2, 6, 45, irn_out)

    # Right splayed iron foot
    rect(img, 24, 40, 27, 42, irn_out)
    put(img, 25, 40, irn_lit)
    put(img, 26, 40, irn_hi1)  # Corner rivet
    put(img, 25, 41, irn_mid)
    put(img, 26, 41, irn_dk1)
    # Outward diagonal splay to x=25..29 at y=42..45
    hline(img, 24, 28, 42, irn_out)
    put(img, 25, 42, irn_dk1)
    put(img, 26, 42, irn_lit)
    put(img, 27, 42, irn_mid)

    hline(img, 25, 29, 43, irn_out)
    put(img, 26, 43, irn_mid)
    put(img, 27, 43, irn_lit)
    put(img, 28, 43, irn_dk1)

    hline(img, 25, 29, 44, irn_out)
    put(img, 26, 44, irn_dk1)
    put(img, 27, 44, irn_mid)
    put(img, 28, 44, irn_dk2)
    hline(img, 25, 29, 45, irn_out)

    # 7. Copper-toed dwarven boots projecting forward out of the two open lower cubbies
    # Drawn over the y=40..41 stone sill so the rounded copper toes clearly project forward!
    for bx in (8, 17):
        # Leather boot shaft & folded cuff inside cubby (y=33..37)
        hline(img, bx + 1, bx + 5, 33, lth_out)
        hline(img, bx + 1, bx + 4, 34, lth_hi2)
        put(img, bx + 5, 34, lth_mid)

        for y in (35, 36):
            put(img, bx + 1, y, lth_out)
            put(img, bx + 2, y, lth_hi1)
            put(img, bx + 3, y, lth_lit)
            put(img, bx + 4, y, lth_mid)
            put(img, bx + 5, y, lth_dk1)

        # Projecting rounded copper toe-cap jutting forward across front sill (y=37..41)
        hline(img, bx + 1, bx + 4, 37, cop_out)
        put(img, bx + 1, 37, cop_lit)
        put(img, bx + 2, 37, cop_hi1)
        put(img, bx + 3, 37, cop_lit)
        put(img, bx + 4, 37, cop_mid)

        # Upper dome of copper toe-cap (y=38..39)
        for y in (38, 39):
            put(img, bx, y, cop_out)
            put(img, bx + 5, y, cop_out)

        put(img, bx + 1, 38, cop_hi2)
        put(img, bx + 2, 38, cop_hi2)
        put(img, bx + 3, 38, cop_hi1)
        put(img, bx + 4, 38, cop_lit)

        put(img, bx + 1, 39, cop_hi1)
        put(img, bx + 2, 39, cop_lit)
        put(img, bx + 3, 39, cop_mid)
        put(img, bx + 4, 39, cop_dk1)

        # Lower front lip of copper toe-cap overlapping stone sill (y=40)
        put(img, bx, 40, cop_out)
        put(img, bx + 1, 40, cop_lit)
        put(img, bx + 2, 40, cop_mid)
        put(img, bx + 3, 40, cop_dk1)
        put(img, bx + 4, 40, cop_dk1)
        put(img, bx + 5, 40, cop_out)

        # Thick dark boot sole projecting forward at y=41..42
        hline(img, bx, bx + 5, 41, lth_out)
        hline(img, bx + 1, bx + 4, 42, shd_core)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-dwarven-iron-beer-stein-bath", (32, 32), draw_stein_bath()),
        ("fa-dwarven-wedge-bread-trolley", (48, 32), draw_wedge_bread_trolley()),
        ("fa-dwarven-stone-boot-locker", (32, 48), draw_stone_boot_locker()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()