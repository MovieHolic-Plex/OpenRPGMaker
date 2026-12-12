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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hspan(img, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, color)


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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_palmwood_leg(img, x0, y_top, y_bot):
    wood = PAL["wood"]
    for y in range(y_top, y_bot):
        put_px(img, x0, y, wood[0])
        put_px(img, x0 + 4, y, wood[0])
        ring = (y - y_top) % 2 == 1
        if y == y_top:
            put_px(img, x0 + 1, y, wood[2])
            put_px(img, x0 + 2, y, wood[1])
            put_px(img, x0 + 3, y, wood[1])
        elif y == y_bot - 1:
            put_px(img, x0 + 1, y, wood[3])
            put_px(img, x0 + 2, y, wood[2])
            put_px(img, x0 + 3, y, wood[1])
        else:
            put_px(img, x0 + 1, y, wood[4] if ring else wood[5])
            put_px(img, x0 + 2, y, wood[3] if ring else wood[4])
            put_px(img, x0 + 3, y, wood[1] if ring else wood[2])
    # Blunt flat-rounded foot outline
    for dx in (1, 2, 3):
        put_px(img, x0 + dx, y_bot, wood[0])


def build_oasis_banana_fan_cot():
    """48x32: Fan-shaped woven cot widening from narrow foot to palm-green headrest,
    with three blunt palmwood legs visible beneath the fringed edge."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    straw = PAL["straw"]
    foliage = PAL["foliage"]
    cedar = PAL["cedar"]
    asphalt = PAL["asphalt"]

    # Top plane vertical bounds (y_top, y_bot) across x = 2..45:
    # Wide fan headrest on left (x=2..18), tapering smoothly to narrow foot on right (x=45).
    top_bounds = {
        2: (8, 14),
        3: (6, 16),
        4: (4, 17),
        5: (3, 18),
        6: (3, 19),
        7: (2, 19),
        8: (2, 19),
        9: (2, 19),
        10: (2, 19),
        11: (2, 19),
        12: (3, 19),
        13: (3, 19),
        14: (3, 19),
        15: (3, 18),
        16: (3, 18),
        17: (3, 18),
        18: (4, 18),
        19: (4, 18),
        20: (4, 18),
        21: (4, 17),
        22: (4, 17),
        23: (4, 17),
        24: (5, 17),
        25: (5, 17),
        26: (5, 17),
        27: (5, 16),
        28: (5, 16),
        29: (5, 16),
        30: (6, 16),
        31: (6, 16),
        32: (6, 16),
        33: (6, 15),
        34: (6, 15),
        35: (6, 15),
        36: (7, 15),
        37: (7, 15),
        38: (7, 15),
        39: (7, 14),
        40: (7, 14),
        41: (7, 14),
        42: (8, 14),
        43: (8, 14),
        44: (9, 13),
        45: (10, 12),
    }

    # 1. Ground contact shadow under cot overhang and three blunt legs
    for x in range(5, 44):
        _, yb = top_bounds[x]
        sy = yb + 7
        put_px(img, x, sy, asphalt[1])
        put_px(img, x, sy + 1, asphalt[0])
    fill_ellipse(img, 10.0, 28.3, 4.3, 1.8, asphalt[1])
    fill_ellipse(img, 10.0, 28.3, 3.1, 1.1, asphalt[0])
    fill_ellipse(img, 25.0, 26.3, 4.2, 1.7, asphalt[1])
    fill_ellipse(img, 25.0, 26.3, 3.0, 1.0, asphalt[0])
    fill_ellipse(img, 39.0, 24.3, 4.1, 1.7, asphalt[1])
    fill_ellipse(img, 39.0, 24.3, 2.9, 1.0, asphalt[0])

    # 2. Three blunt palmwood legs visible beneath the fringed edge
    draw_palmwood_leg(img, 8, 21, 28)
    draw_palmwood_leg(img, 23, 19, 26)
    draw_palmwood_leg(img, 37, 16, 24)

    # 3. Front woven rail and dangling fringed skirt along bottom edge of top plane
    put_px(img, 2, 15, foliage[0])
    put_px(img, 2, 16, straw[0])
    put_px(img, 45, 13, straw[0])
    put_px(img, 45, 14, straw[0])

    for x in range(3, 45):
        _, yb = top_bounds[x]
        if x in (3, 44):
            for dy in range(1, 5):
                put_px(img, x, yb + dy, straw[0])
            continue

        # Braided rattan support rail (2px)
        rail_hi = straw[4] if (x % 2 == 0 and x < 34) else straw[3]
        if x >= 36 and x % 2 == 1:
            rail_hi = straw[2]
        put_px(img, x, yb + 1, rail_hi)
        put_px(img, x, yb + 2, cedar[2] if x % 2 == 0 else straw[1])

        # Fringed tassels hanging below rail
        end_trim = 1 if (x <= 4 or x >= 43) else 0
        mod = x % 3
        if mod == 1:
            # Notch gap between straw tassels
            put_px(img, x, yb + 3, straw[1])
            put_px(img, x, yb + 4, straw[0])
        elif mod == 2:
            # Lit left strand of tassel pair
            t1 = straw[5] if x < 20 else straw[4]
            t2 = straw[3] if x < 34 else straw[2]
            if end_trim:
                put_px(img, x, yb + 3, t1)
                put_px(img, x, yb + 4, straw[0])
            else:
                put_px(img, x, yb + 3, t1)
                put_px(img, x, yb + 4, t2)
                put_px(img, x, yb + 5, straw[0])
        else:
            # Shaded right strand of tassel pair
            t1 = straw[4] if x < 20 else straw[3]
            t2 = straw[2] if x < 34 else straw[1]
            if end_trim:
                put_px(img, x, yb + 3, t1)
                put_px(img, x, yb + 4, straw[0])
            else:
                put_px(img, x, yb + 3, t1)
                put_px(img, x, yb + 4, t2)
                put_px(img, x, yb + 5, straw[0])

    # 4. Top plane: woven straw sleeping bed tapering to bound narrow foot
    for x in range(11, 46):
        yt, yb = top_bounds[x]
        for y in range(yt, yb + 1):
            is_outer_top = (y == yt) or (
                x < 45 and y < top_bounds[x + 1][0]
            ) or (x > 2 and y < top_bounds[x - 1][0])
            is_outer_right = x == 45
            is_front_crease = y == yb

            # Palm-fiber binding wrap near the narrow foot (x = 39..41)
            if 39 <= x <= 41:
                if is_outer_top:
                    put_px(img, x, y, foliage[0])
                elif is_front_crease:
                    put_px(img, x, y, foliage[1])
                elif y == yt + 1:
                    put_px(img, x, y, foliage[5] if x == 39 else foliage[4])
                elif y == yb - 1:
                    put_px(img, x, y, foliage[2])
                else:
                    put_px(img, x, y, foliage[4] if (x + y) % 2 == 0 else foliage[3])
                continue

            if is_outer_top or is_outer_right:
                put_px(img, x, y, straw[0])
            elif is_front_crease:
                put_px(img, x, y, straw[1] if x < 44 else straw[0])
            elif y == yt + 1:
                put_px(img, x, y, straw[5] if x < 32 else straw[4])
            elif y == yb - 1:
                put_px(img, x, y, straw[4] if x < 28 else straw[3])
            else:
                # Herringbone straw weave + converging fan ribs toward (46, 11)
                dy_rib = y - 10.8
                dx_rib = 46.0 - x
                angle = math.atan2(dy_rib, max(1.0, dx_rib))
                on_rib = abs((angle * 11.0) - round(angle * 11.0)) < 0.16
                weave = ((x // 2) + y) % 3
                if on_rib:
                    col = straw[5] if (x < 26 and y <= 10) else straw[4]
                elif weave == 0:
                    col = straw[4] if (x + y < 38) else straw[3]
                elif weave == 1:
                    col = straw[3]
                else:
                    col = straw[2] if (x > 28 or y > 13) else straw[3]
                put_px(img, x, y, col)

    # 5. Palm-green banana-leaf fan headrest on the wide left end (x = 2..18)
    for x in range(2, 20):
        yt, yb = top_bounds[x]
        for y in range(yt, yb + 1):
            x_head_end = int(round(18.4 - 0.082 * ((y - 10.5) ** 2)))
            if x > x_head_end + 1:
                continue
            if x == x_head_end + 1:
                # Cast shadow from plump palm-leaf headrest onto straw weave
                if yt < y < yb:
                    put_px(img, x, y, straw[1])
                continue

            on_top_edge = (
                (y == yt)
                or (x == 2)
                or (x > 2 and (y < top_bounds[x - 1][0] or y > top_bounds[x - 1][1]))
            )
            on_bot_edge = y == yb
            on_right_seam = x == x_head_end

            if on_top_edge:
                put_px(img, x, y, foliage[0])
            elif on_bot_edge:
                put_px(img, x, y, foliage[0] if x <= 4 else foliage[1])
            elif on_right_seam:
                put_px(img, x, y, foliage[0] if y > 11 else foliage[1])
            elif x == x_head_end - 1:
                # Rolled green leaf bolster edge
                put_px(img, x, y, foliage[5] if y <= 10 else foliage[3])
            else:
                # Radiating banana-fan leaf veins from hub (18, 10.5)
                vx = 18.0 - x
                vy = y - 10.5
                ang = math.degrees(math.atan2(vy, max(0.5, vx)))
                rib_angles = (-52.0, -26.0, 0.0, 26.0, 52.0)
                min_rib_dist = min(abs(ang - ra) for ra in rib_angles)
                pleat_angles = (-39.0, -13.0, 13.0, 39.0)
                min_pleat_dist = min(abs(ang - pa) for pa in pleat_angles)

                if abs(vy) <= 0.6 and x >= 4:
                    # Central banana-leaf midrib
                    col = foliage[6] if x <= 14 else foliage[5]
                elif min_rib_dist < 4.5:
                    col = foliage[6] if y <= 10 else foliage[4]
                elif min_pleat_dist < 3.5:
                    col = foliage[2] if y <= 11 else foliage[1]
                else:
                    if y <= 7 and x <= 13:
                        col = foliage[5]
                    elif y <= 11:
                        col = foliage[4]
                    elif y <= 15:
                        col = foliage[3]
                    else:
                        col = foliage[2]
                put_px(img, x, y, col)

    # Subtle banana-leaf fan notches on left outer margin
    put_px(img, 4, 5, foliage[0])
    put_px(img, 5, 6, foliage[2])
    put_px(img, 3, 10, foliage[0])
    put_px(img, 4, 10, foliage[2])
    put_px(img, 4, 15, foliage[0])
    put_px(img, 5, 14, foliage[1])

    return img


def draw_curved_rocker(img, x_start, is_right_side):
    wood = PAL["wood"]
    fwood = PAL["floorwood"]
    # 11px wide curved datewood rocker with upturned scrolled ends + 2 vertical struts
    # Local profile (y_top, y_bot) for dx = 0..10 (dx=0 is outer end, dx=10 is inner end)
    local_arc = {
        0: (22, 24),
        1: (23, 26),
        2: (24, 27),
        3: (25, 28),
        4: (25, 28),
        5: (25, 28),
        6: (25, 28),
        7: (25, 28),
        8: (24, 27),
        9: (23, 26),
        10: (23, 25),
    }

    # Vertical datewood struts connecting cradle base to rocker
    strut_offsets = (3, 4, 7, 8)
    for dx in strut_offsets:
        x = (x_start + 10 - dx) if is_right_side else (x_start + dx)
        is_edge = dx in (3, 7)
        for y in range(20, 26):
            if dx in (3, 7):
                put_px(img, x, y, wood[0] if not is_right_side else fwood[2])
            else:
                put_px(img, x, y, fwood[3] if not is_right_side else wood[0])
        if is_edge:
            x_left = min(
                (x_start + 10 - dx) if is_right_side else (x_start + dx),
                (x_start + 10 - (dx + 1)) if is_right_side else (x_start + dx + 1),
            )
            for y in range(20, 26):
                put_px(img, x_left - 1, y, wood[0])
                put_px(img, x_left, y, fwood[3] if not is_right_side else fwood[2])
                put_px(img, x_left + 1, y, wood[2] if not is_right_side else wood[1])
                put_px(img, x_left + 2, y, wood[0])

    # Curved rocker runner
    for dx in range(11):
        x = (x_start + 10 - dx) if is_right_side else (x_start + dx)
        yt, yb = local_arc[dx]
        for y in range(yt, yb + 1):
            if dx in (0, 10) or y == yt or y == yb:
                put_px(img, x, y, wood[0])
            elif y == yt + 1:
                # Top plane of curved datewood runner
                if dx <= 2:
                    col = fwood[5] if not is_right_side else fwood[4]
                else:
                    col = fwood[4] if not is_right_side else fwood[3]
                put_px(img, x, y, col)
            else:
                # Shaded front face of runner
                col = fwood[2] if not is_right_side else wood[2]
                put_px(img, x, y, col)

    # Highlight dot on curled outer scroll tip
    tip_x = (x_start + 9) if is_right_side else (x_start + 1)
    put_px(img, tip_x, 24, fwood[5] if not is_right_side else fwood[4])


def build_caravan_lemon_cradle():
    """32x32: Yellow lemon-shaped cradle with pointed ends and a deep oval opening
    lined with indigo cloth above two curved datewood rockers."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    yellow = PAL["yellow"]
    navy = PAL["navy"]
    blue = PAL["blue"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow beneath both rockers and cradle belly
    fill_ellipse(img, 8.5, 28.4, 5.2, 1.8, asphalt[1])
    fill_ellipse(img, 8.5, 28.4, 3.8, 1.1, asphalt[0])
    fill_ellipse(img, 22.5, 28.4, 5.2, 1.8, asphalt[1])
    fill_ellipse(img, 22.5, 28.4, 3.8, 1.1, asphalt[0])
    hspan(img, 28, 12, 19, asphalt[1])
    hspan(img, 27, 13, 18, asphalt[1])

    # 2. Two curved datewood rockers (left: x=3..13, right: x=18..28)
    draw_curved_rocker(img, 3, is_right_side=False)
    draw_curved_rocker(img, 18, is_right_side=True)

    # 3. Lemon-shaped cradle body (x = 1..30) with characteristic pointed umbo ends
    # Symmetric half-profile (top_y, rim_front_y, bottom_y) for d = min(x, 31 - x)
    half_lemon = {
        1: (10, 11, 12),
        2: (9, 11, 13),
        3: (9, 12, 14),
        4: (8, 12, 16),
        5: (6, 13, 18),
        6: (5, 13, 20),
        7: (4, 14, 21),
        8: (4, 14, 22),
        9: (4, 14, 22),
        10: (3, 15, 22),
        11: (3, 15, 23),
        12: (3, 15, 23),
        13: (3, 15, 23),
        14: (3, 15, 23),
        15: (3, 15, 23),
    }

    lemon_bounds = {}
    for x in range(1, 31):
        d = x if x <= 15 else (31 - x)
        lemon_bounds[x] = half_lemon[d]

    citrus_pores = {
        (6, 16),
        (9, 18),
        (12, 17),
        (14, 20),
        (17, 18),
        (20, 20),
        (22, 17),
        (25, 16),
        (11, 21),
        (18, 21),
    }

    for x in range(1, 31):
        yt, yrim, yb = lemon_bounds[x]
        for y in range(yt, yb + 1):
            is_outline = (
                x in (1, 30)
                or y == yt
                or y == yb
                or (x > 1 and (y < lemon_bounds[x - 1][0] or y > lemon_bounds[x - 1][2]))
                or (x < 30 and (y < lemon_bounds[x + 1][0] or y > lemon_bounds[x + 1][2]))
            )
            if is_outline:
                put_px(img, x, y, yellow[0])
                continue

            # Pointed lemon tips (x = 2..4 and x = 27..29)
            if x <= 4:
                if y <= 10:
                    put_px(img, x, y, yellow[5])
                elif y <= 12:
                    put_px(img, x, y, yellow[4])
                else:
                    put_px(img, x, y, yellow[3])
                continue
            if x >= 27:
                if y <= 10:
                    put_px(img, x, y, yellow[3])
                elif y <= 12:
                    put_px(img, x, y, yellow[2])
                else:
                    put_px(img, x, y, yellow[1])
                continue

            # Top plane of lemon shell around the hollow opening
            if y < yrim:
                if y == yt + 1 and x <= 19:
                    put_px(img, x, y, yellow[5])
                elif x <= 21:
                    put_px(img, x, y, yellow[4])
                else:
                    put_px(img, x, y, yellow[3])
            elif y == yrim:
                # Crisp 3D rim lip separating top plane from curved front belly
                if 7 <= x <= 16:
                    put_px(img, x, y, yellow[5])
                elif x <= 23:
                    put_px(img, x, y, yellow[4])
                else:
                    put_px(img, x, y, yellow[3])
            else:
                # Rounded 3D front belly of the yellow lemon cradle
                dist = math.hypot((x - 9.5) * 0.85, (y - 16.0) * 1.35)
                if y == yb - 1 and x >= 10:
                    idx = 1
                elif dist < 3.2:
                    idx = 5
                elif dist < 7.8:
                    idx = 4
                elif dist < 12.8:
                    idx = 3
                elif dist < 16.2:
                    idx = 2
                else:
                    idx = 1

                # Subtle longitudinal citrus rib highlight + rind dimple pores
                if y == yrim + 3 and 8 <= x <= 20 and idx < 5:
                    idx = min(4, idx + 1)
                if (x, y) in citrus_pores and idx >= 2:
                    idx -= 1
                put_px(img, x, y, yellow[idx])

    # 4. Deep oval opening (x = 6..25, y = 5..13) lined with pleated indigo cloth
    open_half = {
        6: (8, 10),
        7: (7, 11),
        8: (6, 12),
        9: (6, 12),
        10: (5, 13),
        11: (5, 13),
        12: (5, 13),
        13: (5, 13),
        14: (5, 13),
        15: (5, 13),
    }
    open_bounds = {}
    for x in range(6, 26):
        d = x if x <= 15 else (31 - x)
        open_bounds[x] = open_half[d]

    for x in range(6, 26):
        ot, ob = open_bounds[x]
        for y in range(ot, ob + 1):
            is_left_right_rim = (
                x in (6, 25)
                or y < open_bounds.get(x - 1, (99, -1))[0]
                or y > open_bounds.get(x - 1, (99, -1))[1]
                or y < open_bounds.get(x + 1, (99, -1))[0]
                or y > open_bounds.get(x + 1, (99, -1))[1]
            )
            if y == ot:
                # Dark overhanging back-rim outline of deep cavity
                put_px(img, x, y, navy[0])
            elif y == ob:
                # Padded indigo cloth piping folded over front inner lip
                if 10 <= x <= 16:
                    put_px(img, x, y, navy[5])
                elif 8 <= x <= 21:
                    put_px(img, x, y, navy[4])
                else:
                    put_px(img, x, y, navy[3])
            elif is_left_right_rim:
                put_px(img, x, y, navy[0] if x < 16 else navy[2])
            else:
                # Interior depth: top-left wall casts shadow; back-right wall & folded mattress catch light
                pleat = (x in (10, 13, 16, 19, 22))
                if y == ot + 1 and x <= 18:
                    col = navy[0]
                elif y <= ot + 2 and x <= 14:
                    col = navy[1]
                elif 7 <= x <= 11 and 8 <= y <= 11:
                    # Soft folded indigo cloth head-bolster inside left end of cradle
                    if y == 8:
                        col = navy[4]
                    elif x == 11:
                        col = navy[1]
                    else:
                        col = navy[3]
                elif y >= ob - 2 and 11 <= x <= 22:
                    # Deep padded indigo mattress floor
                    col = navy[2] if ((x + y) % 2 == 0 or pleat) else navy[3]
                else:
                    # Inner back-right indigo cloth wall lit from top-left
                    if x >= 20:
                        col = navy[3] if pleat else navy[4]
                    elif x >= 15:
                        col = navy[2] if pleat else navy[3]
                    else:
                        col = navy[1] if pleat else blue[1]
                put_px(img, x, y, col)

    # Extra crisp fold highlight on indigo cloth lining
    put_px(img, 21, 8, navy[5])
    put_px(img, 22, 9, navy[5])
    put_px(img, 8, 9, navy[4])
    put_px(img, 9, 9, navy[5])

    return img


def paint_ochre_row(img, y, spans):
    """Paint horizontal spans [(x0, x1, color), ...] on row y."""
    for x0, x1, col in spans:
        for x in range(x0, x1 + 1):
            put_px(img, x, y, col)


def build_sandstone_meerkat_pair():
    """32x48: Two ochre sandstone meerkat statues standing upright at different heights
    on a single square plinth, their thick tails bracing the backs of their heels."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cha = PAL["cha"]
    cedar = PAL["cedar"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow beneath and to bottom-right of square plinth
    hspan(img, 46, 2, 29, asphalt[1])
    hspan(img, 45, 1, 30, asphalt[1])
    hspan(img, 45, 3, 29, asphalt[0])
    hspan(img, 44, 1, 30, asphalt[1])
    put_px(img, 30, 43, asphalt[1])
    put_px(img, 30, 42, asphalt[1])

    # 2. Single square ochre sandstone plinth in strict 3/4 top-down view
    # Upper square top plane: x = 2..29, y = 31..38 (28px wide x 8px deep foreshortened square)
    hspan(img, 31, 2, 29, cha[0])
    for y in range(32, 38):
        put_px(img, 2, y, cha[0])
        put_px(img, 29, y, cha[0])
        for x in range(3, 29):
            if y == 32 and x <= 22:
                col = cha[7]
            elif x + y < 44:
                col = cha[6]
            elif x + y < 56:
                col = cha[5]
            else:
                col = cha[4]
            put_px(img, x, y, col)

    # Weathered sandstone speckles on plinth top
    for sx, sy, scol in (
        (4, 34, cha[7]),
        (16, 33, cedar[5]),
        (27, 33, cha[4]),
        (15, 37, cha[6]),
        (26, 36, cha[3]),
    ):
        put_px(img, sx, sy, scol)

    # Cast shadows from both statues onto plinth top surface
    hspan(img, 35, 6, 16, cha[3])
    hspan(img, 35, 9, 15, cha[2])
    hspan(img, 36, 10, 15, cha[3])
    hspan(img, 36, 18, 28, cha[3])
    hspan(img, 36, 20, 27, cha[2])
    hspan(img, 37, 20, 27, cha[3])

    # Plinth top cornice front lip (y = 38)
    put_px(img, 2, 38, cha[0])
    hspan(img, 38, 3, 18, cha[7])
    hspan(img, 38, 19, 28, cha[6])
    put_px(img, 29, 38, cha[0])

    # Plinth front vertical block face (x = 2..29, y = 39..41) with carved sunken panel
    for y in range(39, 42):
        put_px(img, 2, y, cha[0])
        put_px(img, 29, y, cha[0])
        for x in range(3, 29):
            if y == 39:
                col = cha[3] if x <= 17 else cha[2]
            else:
                if x <= 12:
                    col = cha[5]
                elif x <= 22:
                    col = cha[4]
                else:
                    col = cha[3]
            put_px(img, x, y, col)

    # Sunken carved sandstone relief panel & block joint on front face
    hspan(img, 40, 5, 26, cha[2])
    hspan(img, 41, 5, 15, cha[6])
    hspan(img, 41, 16, 26, cha[5])
    put_px(img, 5, 41, cha[2])
    put_px(img, 26, 41, cha[3])
    put_px(img, 16, 40, cha[1])
    put_px(img, 16, 41, cha[2])

    # Wider bottom plinth base foot (x = 1..30, y = 42..45)
    put_px(img, 1, 42, cha[0])
    hspan(img, 42, 2, 18, cha[6])
    hspan(img, 42, 19, 29, cha[5])
    put_px(img, 30, 42, cha[0])

    for y in (43, 44):
        put_px(img, 1, y, cha[0])
        put_px(img, 30, y, cha[0])
        for x in range(2, 30):
            if x <= 11:
                col = cha[4] if y == 43 else cha[3]
            elif x <= 21:
                col = cha[3] if y == 43 else cha[2]
            else:
                col = cha[2] if y == 43 else cha[1]
            put_px(img, x, y, col)
    # Small carved stone weathering cracks on base
    put_px(img, 9, 43, cha[2])
    put_px(img, 9, 44, cha[1])
    put_px(img, 23, 42, cha[3])
    put_px(img, 23, 43, cha[1])
    hspan(img, 45, 1, 30, cha[0])

    # 3. Taller Left Meerkat Statue (y = 2..35, facing 3/4 front-right)
    # Thick tail sweeps down-left (x = 4..9) to brace firmly behind the heels (x = 9, y = 31..34).
    O = cha[0]
    left_rows = {
        2: [(9, 12, O)],
        3: [(8, 8, O), (9, 11, cha[7]), (12, 12, cha[6]), (13, 13, O)],
        4: [(7, 7, O), (8, 10, cha[7]), (11, 12, cha[6]), (13, 13, cha[5]), (14, 14, O)],
        5: [
            (6, 6, O),
            (7, 7, cha[5]),
            (8, 9, cha[6]),
            (10, 11, cha[1]),
            (12, 13, cha[6]),
            (14, 14, cha[1]),
            (15, 15, O),
        ],
        6: [
            (6, 6, O),
            (7, 7, cha[2]),
            (8, 9, cha[5]),
            (10, 10, cha[1]),
            (11, 11, cha[4]),
            (12, 14, cha[6]),
            (15, 15, cha[5]),
            (16, 16, O),
        ],
        7: [
            (6, 6, O),
            (7, 9, cha[5]),
            (10, 11, cha[4]),
            (12, 14, cha[5]),
            (15, 15, cha[1]),
            (16, 16, O),
        ],
        8: [(7, 7, O), (8, 10, cha[5]), (11, 13, cha[3]), (14, 14, cha[2]), (15, 15, O)],
        9: [(8, 8, O), (9, 10, cha[5]), (11, 12, cha[2]), (13, 13, O)],
        10: [(8, 8, O), (9, 10, cha[6]), (11, 11, cha[4]), (12, 12, cha[3]), (13, 13, O)],
        11: [(7, 7, O), (8, 10, cha[6]), (11, 12, cha[4]), (13, 13, O)],
        12: [(7, 7, O), (8, 9, cha[7]), (10, 11, cha[5]), (12, 12, cha[4]), (13, 13, O)],
        13: [(7, 7, O), (8, 9, cha[6]), (10, 12, cha[5]), (13, 13, cha[4]), (14, 14, O)],
        14: [
            (7, 7, O),
            (8, 9, cha[6]),
            (10, 10, cha[3]),
            (11, 13, cha[6]),
            (14, 14, cha[4]),
            (15, 15, O),
        ],
        15: [
            (7, 7, O),
            (8, 9, cha[6]),
            (10, 10, cha[4]),
            (11, 11, cha[2]),
            (12, 13, cha[5]),
            (14, 14, cha[4]),
            (15, 15, O),
        ],
        16: [
            (7, 7, O),
            (8, 9, cha[6]),
            (10, 11, cha[4]),
            (12, 12, cha[5]),
            (13, 13, cha[2]),
            (14, 14, cha[4]),
            (15, 15, O),
        ],
        17: [
            (7, 7, O),
            (8, 9, cha[6]),
            (10, 11, cha[4]),
            (12, 12, cha[4]),
            (13, 13, cha[2]),
            (14, 14, cha[3]),
            (15, 15, O),
        ],
        18: [(7, 7, O), (8, 9, cha[5]), (10, 11, cha[4]), (12, 14, O)],
        19: [(7, 7, O), (8, 9, cha[6]), (10, 11, cha[4]), (12, 12, cha[2]), (13, 13, O)],
        20: [(7, 7, O), (8, 9, cha[6]), (10, 11, cha[5]), (12, 12, cha[3]), (13, 13, O)],
        21: [(7, 7, O), (8, 9, cha[6]), (10, 11, cha[4]), (12, 12, cha[3]), (13, 13, O)],
        22: [(7, 7, O), (8, 9, cha[6]), (10, 11, cha[5]), (12, 12, cha[3]), (13, 13, O)],
        23: [(7, 7, O), (8, 9, cha[6]), (10, 11, cha[5]), (12, 12, cha[3]), (13, 13, O)],
        24: [(6, 6, O), (7, 9, cha[6]), (10, 11, cha[5]), (12, 12, cha[3]), (13, 13, O)],
        25: [
            (6, 6, O),
            (7, 8, cha[6]),
            (9, 9, cha[3]),
            (10, 11, cha[5]),
            (12, 12, cha[3]),
            (13, 13, O),
        ],
        26: [
            (5, 5, O),
            (6, 7, cha[6]),
            (8, 8, cha[4]),
            (9, 9, cha[2]),
            (10, 11, cha[5]),
            (12, 12, cha[3]),
            (13, 13, O),
        ],
        27: [
            (5, 5, O),
            (6, 7, cha[6]),
            (8, 8, cha[3]),
            (9, 9, cha[1]),
            (10, 11, cha[5]),
            (12, 12, cha[3]),
            (13, 13, O),
        ],
        28: [
            (4, 4, O),
            (5, 6, cha[6]),
            (7, 7, cha[4]),
            (8, 9, O),
            (10, 11, cha[5]),
            (12, 12, cha[3]),
            (13, 13, O),
        ],
        29: [
            (4, 4, O),
            (5, 6, cha[6]),
            (7, 7, cha[3]),
            (8, 9, O),
            (10, 11, cha[5]),
            (12, 12, cha[3]),
            (13, 13, O),
        ],
        30: [
            (4, 4, O),
            (5, 6, cha[6]),
            (7, 7, cha[3]),
            (8, 9, O),
            (10, 11, cha[5]),
            (12, 12, cha[3]),
            (13, 13, O),
        ],
        31: [
            (4, 4, O),
            (5, 6, cha[6]),
            (7, 7, cha[4]),
            (8, 8, cha[3]),
            (9, 9, cha[1]),
            (10, 11, cha[5]),
            (12, 12, cha[3]),
            (13, 13, O),
        ],
        32: [
            (4, 4, O),
            (5, 6, cha[6]),
            (7, 8, cha[4]),
            (9, 9, cha[1]),
            (10, 12, cha[5]),
            (13, 13, cha[4]),
            (14, 14, O),
        ],
        33: [
            (4, 4, O),
            (5, 6, cha[5]),
            (7, 8, cha[4]),
            (9, 9, cha[1]),
            (10, 12, cha[5]),
            (13, 14, cha[6]),
            (15, 15, O),
        ],
        34: [
            (5, 9, O),
            (10, 11, cha[3]),
            (12, 14, cha[4]),
            (15, 15, O),
        ],
        35: [(9, 14, O)],
    }

    for y, spans in left_rows.items():
        paint_ochre_row(img, y, spans)

    # 4. Shorter Right Meerkat Statue (y = 10..36, facing 3/4 front-left)
    # Thick tail sweeps down-right (x = 23..27) to brace firmly behind the heels (x = 23, y = 32..35).
    right_rows = {
        10: [(20, 23, O)],
        11: [(19, 19, O), (20, 21, cha[7]), (22, 23, cha[6]), (24, 24, O)],
        12: [(18, 18, O), (19, 21, cha[6]), (22, 23, cha[5]), (24, 24, cha[4]), (25, 25, O)],
        13: [
            (18, 18, O),
            (19, 19, cha[6]),
            (20, 21, cha[1]),
            (22, 23, cha[5]),
            (24, 24, cha[4]),
            (25, 25, O),
        ],
        14: [
            (17, 17, O),
            (18, 18, cha[1]),
            (19, 19, cha[6]),
            (20, 20, cha[4]),
            (21, 21, cha[1]),
            (22, 23, cha[4]),
            (24, 24, cha[2]),
            (25, 25, O),
        ],
        15: [(17, 17, O), (18, 20, cha[5]), (21, 22, cha[4]), (23, 23, cha[3]), (24, 24, O)],
        16: [(19, 19, O), (20, 21, cha[3]), (22, 22, cha[4]), (23, 23, O)],
        17: [(19, 19, O), (20, 21, cha[5]), (22, 22, cha[4]), (23, 23, cha[3]), (24, 24, O)],
        18: [(19, 19, O), (20, 21, cha[6]), (22, 23, cha[5]), (24, 24, cha[3]), (25, 25, O)],
        19: [(18, 18, O), (19, 21, cha[6]), (22, 23, cha[5]), (24, 24, cha[3]), (25, 25, O)],
        20: [
            (18, 18, O),
            (19, 20, cha[6]),
            (21, 21, cha[2]),
            (22, 23, cha[4]),
            (24, 24, cha[3]),
            (25, 25, O),
        ],
        21: [
            (18, 18, O),
            (19, 19, cha[5]),
            (20, 20, cha[2]),
            (21, 21, cha[5]),
            (22, 22, cha[4]),
            (23, 24, cha[3]),
            (25, 25, O),
        ],
        22: [
            (18, 18, O),
            (19, 19, cha[4]),
            (20, 20, cha[2]),
            (21, 21, cha[4]),
            (22, 22, cha[4]),
            (23, 24, cha[3]),
            (25, 25, O),
        ],
        23: [(19, 21, O), (22, 22, cha[4]), (23, 24, cha[3]), (25, 25, O)],
        24: [(19, 19, O), (20, 20, cha[3]), (21, 22, cha[5]), (23, 24, cha[3]), (25, 25, O)],
        25: [(19, 19, O), (20, 21, cha[6]), (22, 23, cha[4]), (24, 24, cha[3]), (25, 25, O)],
        26: [(19, 19, O), (20, 21, cha[5]), (22, 23, cha[4]), (24, 24, cha[3]), (25, 25, O)],
        27: [
            (19, 19, O),
            (20, 21, cha[5]),
            (22, 22, cha[4]),
            (23, 23, cha[2]),
            (24, 25, cha[5]),
            (26, 26, O),
        ],
        28: [
            (19, 19, O),
            (20, 21, cha[5]),
            (22, 22, cha[3]),
            (23, 23, cha[1]),
            (24, 25, cha[5]),
            (26, 26, cha[3]),
            (27, 27, O),
        ],
        29: [
            (19, 19, O),
            (20, 21, cha[5]),
            (22, 22, cha[3]),
            (23, 24, O),
            (25, 25, cha[5]),
            (26, 26, cha[3]),
            (27, 27, O),
        ],
        30: [
            (19, 19, O),
            (20, 21, cha[5]),
            (22, 22, cha[3]),
            (23, 24, O),
            (25, 25, cha[5]),
            (26, 26, cha[3]),
            (27, 27, O),
        ],
        31: [
            (19, 19, O),
            (20, 21, cha[5]),
            (22, 22, cha[3]),
            (23, 24, O),
            (25, 25, cha[5]),
            (26, 26, cha[3]),
            (27, 27, O),
        ],
        32: [
            (19, 19, O),
            (20, 21, cha[5]),
            (22, 22, cha[3]),
            (23, 23, cha[1]),
            (24, 25, cha[5]),
            (26, 26, cha[3]),
            (27, 27, O),
        ],
        33: [
            (18, 18, O),
            (19, 21, cha[5]),
            (22, 22, cha[4]),
            (23, 23, cha[1]),
            (24, 25, cha[4]),
            (26, 26, cha[3]),
            (27, 27, O),
        ],
        34: [
            (17, 17, O),
            (18, 19, cha[6]),
            (20, 22, cha[4]),
            (23, 23, cha[1]),
            (24, 25, cha[4]),
            (26, 26, cha[2]),
            (27, 27, O),
        ],
        35: [
            (17, 17, O),
            (18, 20, cha[4]),
            (21, 22, cha[3]),
            (23, 27, O),
        ],
        36: [(18, 22, O)],
    }

    for y, spans in right_rows.items():
        paint_ochre_row(img, y, spans)

    # 5. Ochre sandstone carved strata & weathering details across both statues
    sandstone_flecks = [
        (9, 13, yellow[4]),
        (10, 20, yellow[3]),
        (8, 22, cedar[5]),
        (11, 24, cha[3]),
        (6, 29, yellow[4]),
        (10, 30, cedar[4]),
        (21, 18, yellow[4]),
        (22, 25, cedar[4]),
        (23, 21, cha[2]),
        (25, 30, cedar[5]),
    ]
    for fx, fy, fcol in sandstone_flecks:
        put_px(img, fx, fy, fcol)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-oasis-banana-fan-cot", (48, 32), build_oasis_banana_fan_cot()),
        ("fa-caravan-lemon-cradle", (32, 32), build_caravan_lemon_cradle()),
        ("fa-sandstone-meerkat-pair", (32, 48), build_sandstone_meerkat_pair()),
    ]

    for sprite_id, expected_size, img in sprites:
        # Touch ImageDraw to confirm standard Pillow draw compatibility
        _ = ImageDraw.Draw(img)
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()