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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def draw_line_px(img, x0, y0, x1, y1, rgba):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put_px(img, x0, y0, rgba)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color ({r}, {g}, {b}) at ({x}, {y}) not in palette"
                )


def draw_teacup_seat(img, bx, by, ramp_name, handle_side):
    """Draw a 3/4 top-down open pastel teacup seat with saucer and outward loop handle."""
    ramp = PAL[ramp_name]
    white = PAL["white"]
    cream = PAL["cream"]
    wood = PAL["wood"]

    # Contact shadow of saucer on the wooden turntable
    for y in range(by - 2, by + 4):
        for x in range(bx - 7, bx + 8):
            d = ((x - (bx + 0.5)) / 6.5) ** 2 + ((y - (by + 1.0)) / 2.6) ** 2
            if d <= 1.0 and img.getpixel((x, y))[3] == 255:
                put_px(img, x, y, wood[1])

    # Porcelain saucer beneath teacup
    for y in range(by - 3, by + 3):
        for x in range(bx - 6, bx + 7):
            nx = (x - bx) / 6.2
            ny = (y - by) / 2.4
            d = nx * nx + ny * ny
            if d <= 1.0:
                # Check edge
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    enx = (x + ox - bx) / 6.2
                    eny = (y + oy - by) / 2.4
                    if enx * enx + eny * eny > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    put_px(img, x, y, white[0])
                else:
                    if nx + ny < -0.2:
                        put_px(img, x, y, white[6])
                    elif nx + ny < 0.35:
                        put_px(img, x, y, white[5])
                    else:
                        put_px(img, x, y, white[3])

    # Outward loop handle (for left and right cups, drawn before bowl so attachment is clean)
    if handle_side == "left":
        # Loop spanning x = bx-11 .. bx-6, y = by-7 .. by
        hx0 = bx - 11
        hy0 = by - 7
        pattern = [
            ".OOOO.",
            "OLLLLL",
            "OLOOOL",
            "OLO..O",
            "OLO..O",
            "OLOOOM",
            "OMMMMM",
            ".OOOO.",
        ]
        for py, row in enumerate(pattern):
            for px_i, ch in enumerate(row):
                if ch == "O":
                    put_px(img, hx0 + px_i, hy0 + py, ramp[0])
                elif ch == "L":
                    put_px(img, hx0 + px_i, hy0 + py, ramp[5] if py <= 2 else ramp[4])
                elif ch == "M":
                    put_px(img, hx0 + px_i, hy0 + py, ramp[2])
    elif handle_side == "right":
        hx0 = bx + 6
        hy0 = by - 7
        pattern = [
            ".OOOO.",
            "LLLLLO",
            "MOOOMO",
            "O..OMO",
            "O..OMO",
            "SDDDDO",
            "SSSSSO",
            ".OOOO.",
        ]
        for py, row in enumerate(pattern):
            for px_i, ch in enumerate(row):
                if ch == "O":
                    put_px(img, hx0 + px_i, hy0 + py, ramp[0])
                elif ch == "L":
                    put_px(img, hx0 + px_i, hy0 + py, ramp[5])
                elif ch == "M":
                    put_px(img, hx0 + px_i, hy0 + py, ramp[3])
                elif ch == "D":
                    put_px(img, hx0 + px_i, hy0 + py, ramp[0])
                elif ch == "S":
                    put_px(img, hx0 + px_i, hy0 + py, ramp[2])

    # Cup bowl body (3/4 rounded bowl from rim_y = by - 6 down to base by)
    rim_y = by - 6
    bowl_mask = set()
    for y in range(rim_y - 2, by + 2):
        for x in range(bx - 7, bx + 8):
            # Upper rim ellipse check
            rnx = (x - bx) / 6.1
            rny = (y - rim_y) / 2.5
            in_rim = (rnx * rnx + rny * rny) <= 1.0

            in_body = False
            if rim_y <= y <= by:
                t = (y - rim_y) / 6.0
                hw = 6.1 * math.sqrt(max(0.0, 1.0 - 0.52 * t * t))
                # Curved bottom contour matching 3/4 cylinder/bowl base
                bot_curve = by - 1.3 + 1.4 * math.sqrt(max(0.0, 1.0 - ((x - bx) / max(1.0, 4.3)) ** 2))
                if abs(x - bx) <= hw and y <= bot_curve + 0.35:
                    in_body = True
            if in_rim or in_body:
                bowl_mask.add((x, y))

    for (x, y) in bowl_mask:
        is_outline = any(
            (x + ox, y + oy) not in bowl_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            put_px(img, x, y, ramp[0])
            continue

        # Check if inside the top rim plane
        rnx = (x - bx) / 5.3
        rny = (y - rim_y) / 2.0
        rd = rnx * rnx + rny * rny
        if rd <= 1.15 and y <= rim_y + 2:
            # Open cup interior vs pastel porcelain lip
            inx = (x - bx) / 4.4
            iny = (y - (rim_y + 0.15)) / 1.45
            if inx * inx + iny * iny <= 1.0:
                # Inside open teacup seat: top-left inner wall is shaded, bottom-right inner wall catches light,
                # plus a cozy cream seat bench inside!
                if y >= rim_y + 1 and abs(x - bx) <= 2:
                    put_px(img, x, y, cream[5] if x >= bx else cream[3])
                elif x < bx - 1:
                    put_px(img, x, y, ramp[1])
                elif x <= bx + 1:
                    put_px(img, x, y, ramp[2])
                else:
                    put_px(img, x, y, ramp[4])
            else:
                # Porcelain lip highlight
                put_px(img, x, y, white[6] if (x - bx + y - rim_y) <= 1 else ramp[5])
        else:
            # Exterior plump pastel bowl shading (top-left light)
            nx = (x - bx) / 6.0
            ny = (y - rim_y) / 6.5
            light = -0.7 * nx - 0.35 * (ny - 0.4)
            # Decorative pastel trim dots along mid-belly
            if y == rim_y + 4 and (x - bx) % 3 == 0 and abs(x - bx) <= 4:
                put_px(img, x, y, white[6] if nx < 0.2 else white[4])
            elif light > 0.32:
                put_px(img, x, y, ramp[5])
            elif light > 0.05:
                put_px(img, x, y, ramp[4])
            elif light > -0.25:
                put_px(img, x, y, ramp[3])
            elif light > -0.52:
                put_px(img, x, y, ramp[2])
            else:
                put_px(img, x, y, ramp[1])

    # Outward front-angled 3/4 loop handle for the front teacup (showing open hole clearly)
    if handle_side == "front":
        hx0 = bx + 1
        hy0 = by - 3
        pattern = [
            "OOOO...",
            "LLLLOO.",
            "LOOOLLO",
            "OO..MLO",
            ".O..MMO",
            ".OOMMMO",
            "..OOOO.",
        ]
        for py, row in enumerate(pattern):
            for px_i, ch in enumerate(row):
                if ch == "O":
                    put_px(img, hx0 + px_i, hy0 + py, ramp[0])
                elif ch == "L":
                    put_px(img, hx0 + px_i, hy0 + py, ramp[5] if py <= 2 else ramp[4])
                elif ch == "M":
                    put_px(img, hx0 + px_i, hy0 + py, ramp[3] if px_i >= 4 else ramp[2])


def make_fairy_teacup_roundabout():
    """48x32: Three open pastel teacup seats on a scalloped wooden turntable around a low daisy hub."""
    W, H = 48, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    ink = PAL["ink"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    white = PAL["white"]
    yellow = PAL["yellow"]
    foliage = PAL["foliage"]

    cx, cy = 23.5, 18.0
    rx, ry = 19.5, 8.6

    def in_scalloped_top(px, py):
        dx = (px - cx) / rx
        dy = (py - cy) / ry
        r = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)
        limit = 1.0 + 0.06 * math.cos(12.0 * ang)
        return r <= limit, ang, r / max(0.01, limit)

    # 1. Soft opaque contact shadow under turntable
    for y in range(11, 32):
        for x in range(2, 46):
            dx = (x - (cx + 0.6)) / (rx + 1.0)
            dy = (y - (cy + 3.6)) / (ry + 0.6)
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            lim = 1.0 + 0.05 * math.cos(12.0 * ang)
            if r <= lim:
                put_px(img, x, y, ink[0] if r < lim - 0.08 else ink[1])

    # Precompute top mask and extruded 3px front rim mask
    top_mask = {}
    for y in range(7, 29):
        for x in range(2, 46):
            inside, ang, rnorm = in_scalloped_top(x, y)
            if inside:
                top_mask[(x, y)] = (ang, rnorm)

    rim_mask = set()
    for (x, y) in top_mask:
        for ext in (1, 2, 3):
            if (x, y + ext) not in top_mask:
                rim_mask.add((x, y + ext))

    all_turntable = set(top_mask.keys()) | rim_mask

    # 2. Draw extruded scalloped vertical wooden side
    for (x, y) in sorted(rim_mask):
        is_outer = any(
            (x + ox, y + oy) not in all_turntable
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer:
            put_px(img, x, y, wood[0])
        else:
            dx = (x - cx) / rx
            ang = math.atan2((y - 2 - cy) / ry, dx)
            lobe = math.cos(12.0 * ang)
            if lobe < -0.55:
                # Vertical scallop valley groove
                put_px(img, x, y, wood[1] if dx > 0 else wood[2])
            elif dx < -0.35:
                put_px(img, x, y, cedar[4] if lobe > 0.3 else wood[4])
            elif dx < 0.25:
                put_px(img, x, y, wood[4] if lobe > 0.3 else wood[3])
            else:
                put_px(img, x, y, wood[2] if lobe > 0.2 else wood[1])

    # 3. Draw top plane of wooden turntable with planks & rotary track groove
    for (x, y), (ang, rnorm) in top_mask.items():
        is_outer_sil = any(
            (x + ox, y + oy) not in all_turntable
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        is_front_bevel = (x, y + 1) in rim_mask

        if is_outer_sil:
            put_px(img, x, y, wood[0])
            continue

        dx = (x - cx) / rx
        dy = (y - cy) / ry
        light = -0.55 * dx - 0.55 * dy

        if is_front_bevel:
            if dx < -0.2:
                put_px(img, x, y, cedar[6])
            elif dx < 0.35:
                put_px(img, x, y, cedar[5])
            else:
                put_px(img, x, y, cedar[3])
            continue

        # Plank lines and circular turntable ring
        is_plank_seam = (y in (12, 16, 20, 24))
        is_joint = ((y // 4) % 2 == 0 and x in (14, 31)) or ((y // 4) % 2 == 1 and x in (19, 36))
        is_track = 0.58 <= rnorm <= 0.64

        if is_plank_seam or (is_joint and y % 4 != 0):
            put_px(img, x, y, wood[3] if light > -0.1 else wood[2])
        elif is_track:
            put_px(img, x, y, cedar[2] if light > 0 else wood[3])
        else:
            grain = ((x * 3 + y * 5) % 7 == 0)
            if light > 0.35:
                put_px(img, x, y, cedar[6] if not grain else cedar[5])
            elif light > 0.08:
                put_px(img, x, y, cedar[5] if not grain else cedar[4])
            elif light > -0.22:
                put_px(img, x, y, cedar[4] if not grain else cedar[3])
            else:
                put_px(img, x, y, cedar[3] if not grain else wood[4])

    # 4. Back-left pastel pink teacup seat & back-right pastel mint/teal teacup seat
    draw_teacup_seat(img, 12, 13, "pink", "left")
    draw_teacup_seat(img, 35, 13, "teal", "right")

    # 5. Low central daisy hub around (23.5, 14.5)
    # Shadow & low green calyx collar on turntable
    for y in range(13, 18):
        for x in range(19, 29):
            d = ((x - 23.5) / 5.0) ** 2 + ((y - 15.3) / 2.3) ** 2
            if d <= 1.0:
                put_px(img, x, y, wood[1])

    for y in range(14, 17):
        for x in range(20, 28):
            d = ((x - 23.5) / 3.8) ** 2 + ((y - 15.2) / 1.5) ** 2
            if d <= 1.0:
                put_px(img, x, y, foliage[0] if d > 0.7 else (foliage[4] if x < 24 else foliage[2]))

    # 8 distinct white daisy petals radiating cleanly around hub center (23.5, 14.0)
    petal_centers = [
        (19.5, 14.0),
        (27.5, 14.0),
        (20.6, 12.1),
        (26.4, 12.1),
        (23.5, 11.2),
        (20.6, 15.7),
        (26.4, 15.7),
        (23.5, 16.2),
    ]
    petal_mask = set()
    for px_c, py_c in petal_centers:
        for y in range(10, 18):
            for x in range(18, 30):
                if ((x - px_c) / 1.9) ** 2 + ((y - py_c) / 1.35) ** 2 <= 1.0:
                    petal_mask.add((x, y))
    # Fill inner ring connecting petals
    for y in range(11, 17):
        for x in range(20, 28):
            if ((x - 23.5) / 3.4) ** 2 + ((y - 13.8) / 2.2) ** 2 <= 1.0:
                petal_mask.add((x, y))

    for (x, y) in petal_mask:
        is_edge = any(
            (x + ox, y + oy) not in petal_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, x, y, white[0])
        else:
            if (x - 23.5) + (y - 13.8) < -0.5:
                put_px(img, x, y, white[6])
            elif (x - 23.5) + (y - 13.8) < 1.8:
                put_px(img, x, y, white[5])
            else:
                put_px(img, x, y, white[3])

    # Plump golden daisy center button
    for y in range(12, 16):
        for x in range(21, 27):
            nx = (x - 23.5) / 2.3
            ny = (y - 13.6) / 1.6
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d > 0.72:
                    put_px(img, x, y, yellow[1])
                elif nx + ny < -0.35:
                    put_px(img, x, y, yellow[5])
                elif nx + ny < 0.25:
                    put_px(img, x, y, yellow[4])
                else:
                    put_px(img, x, y, yellow[3])

    # 6. Front pastel sky-blue teacup seat with outward 3/4 front loop handle
    draw_teacup_seat(img, 23, 24, "blue", "front")

    return img


def make_peapod_spectacle_case():
    """32x16: Plump split pea pod lying open on two leaf feet, round amber spectacles filling pale front half."""
    W, H = 32, 16
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    ink = PAL["ink"]
    foliage = PAL["foliage"]
    moss = PAL["moss"]
    midori = PAL["midori"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]

    # 1. Soft contact shadow beneath pod and leaf feet
    for x in range(4, 28):
        put_px(img, x, 14, ink[0] if 6 <= x <= 25 else ink[1])
    for x in range(7, 25):
        put_px(img, x, 15, ink[1] if (x in (7, 24)) else ink[0])

    # 2. Two splayed green leaf feet (front-left and front-right)
    left_foot = [
        (4, "....OOOO"),
        (3, "..OOLLMO"),
        (2, ".OLLMVO."),
        (1, "OLMMOO.."),
        (0, ".OOO...."),
    ]
    # Map rows from y=11..15 for left foot at x=3..10
    lf_rows = [
        "....OOOO",
        "..OOLLMO",
        ".OLLMVO.",
        "OLLVOO..",
        ".OOO....",
    ]
    for dy, row in enumerate(lf_rows):
        y = 11 + dy
        for dx, ch in enumerate(row):
            x = 3 + dx
            if ch == "O":
                put_px(img, x, y, foliage[0])
            elif ch == "L":
                put_px(img, x, y, foliage[6] if dy <= 2 else foliage[5])
            elif ch == "M":
                put_px(img, x, y, foliage[4])
            elif ch == "V":
                put_px(img, x, y, foliage[2])

    rf_rows = [
        "OOOO....",
        "OMMLLOO.",
        ".OVMMLO.",
        "..OOVMMO",
        "....OOO.",
    ]
    for dy, row in enumerate(rf_rows):
        y = 11 + dy
        for dx, ch in enumerate(row):
            x = 21 + dx
            if ch == "O":
                put_px(img, x, y, foliage[0])
            elif ch == "L":
                put_px(img, x, y, foliage[5])
            elif ch == "M":
                put_px(img, x, y, foliage[3])
            elif ch == "V":
                put_px(img, x, y, foliage[1])

    # 3. Open back half of the split pea pod (tilted open lid, y = 0..6, x = 4..27)
    back_mask = set()
    for y in range(0, 7):
        for x in range(4, 28):
            nx = (x - 15.5) / 12.2
            ny = (y - 4.2) / 4.2
            if nx * nx + ny * ny <= 1.0:
                back_mask.add((x, y))

    for (x, y) in back_mask:
        is_edge = any(
            (x + ox, y + oy) not in back_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge and y <= 4:
            put_px(img, x, y, foliage[0])
        elif y == 1 or (y == 2 and (x <= 7 or x >= 24)):
            # Outer green crest of open back pod shell
            put_px(img, x, y, foliage[6] if x < 16 else (foliage[5] if x < 21 else foliage[4]))
        elif y >= 5:
            # Deep hinge crease between open halves
            put_px(img, x, y, moss[2])
        else:
            # Concave pale-green inner lining of back pod lid with subtle pea-socket dimples
            in_socket = any(((x - sx) ** 2 + (y - 3.2) ** 2) <= 2.3 for sx in (10, 15.5, 21))
            if in_socket:
                put_px(img, x, y, moss[3] if x > 15 else moss[4])
            else:
                put_px(img, x, y, midori[7] if x < 15 else moss[5])

    # 4. Pale front half bed & plump green front pod wall (y = 5..13, x = 3..28)
    front_mask = set()
    for y in range(5, 14):
        for x in range(3, 29):
            nx = (x - 15.5) / 13.0
            if y <= 9:
                ny = (y - 8.5) / 4.2
            else:
                ny = (y - 8.5) / 5.1
            if nx * nx + ny * ny <= 1.0:
                front_mask.add((x, y))

    for (x, y) in front_mask:
        is_outer = any(
            (x + ox, y + oy) not in front_mask and (x + ox, y + oy) not in back_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer:
            put_px(img, x, y, foliage[0])
            continue

        # Front green pod wall rising around the pale interior cradle
        nx = (x - 15.5) / 12.5
        rim_lip_y = 10.2 - 1.8 * (nx * nx)
        if y < rim_lip_y:
            # Pale front half interior pith lining
            dist_edge = rim_lip_y - y
            if y == 5 and (x, y) in back_mask:
                put_px(img, x, y, moss[2])
            elif dist_edge < 0.85 or abs(nx) > 0.82:
                put_px(img, x, y, straw[5] if x < 18 else moss[5])
            else:
                put_px(img, x, y, cream[6] if x < 14 else cream[5])
        else:
            # Plump curved green front face of the pea pod (3D swell + 3 subtle pod chambers)
            chamber_swell = 0.12 * math.cos((x - 15.5) * 0.6)
            vy = (y - rim_lip_y) / max(1.0, 13.0 - rim_lip_y)
            light = -0.45 * nx + 0.55 * (0.45 - vy) + chamber_swell
            if y < rim_lip_y + 0.85:
                put_px(img, x, y, foliage[6] if nx < 0.25 else foliage[5])
            elif light > 0.25:
                put_px(img, x, y, foliage[5])
            elif light > -0.02:
                put_px(img, x, y, foliage[4])
            elif light > -0.28:
                put_px(img, x, y, foliage[3])
            else:
                put_px(img, x, y, foliage[2])

    # 5. Curly pod stem/calyx on left (x = 1..4) & tapered pod beak on right (x = 28..30)
    stem_pts = [
        (1, 3, foliage[0]), (2, 3, foliage[0]),
        (1, 4, foliage[0]), (2, 4, foliage[6]), (3, 4, foliage[0]),
        (1, 5, foliage[0]), (2, 5, foliage[4]), (3, 5, foliage[5]), (4, 5, foliage[6]),
        (2, 6, foliage[0]), (3, 6, foliage[4]), (4, 6, foliage[5]),
        (2, 7, foliage[0]), (3, 7, foliage[3]), (4, 7, foliage[4]),
        (3, 8, foliage[0]), (4, 8, foliage[2]),
    ]
    for sx, sy, col in stem_pts:
        put_px(img, sx, sy, col)

    tip_pts = [
        (29, 5, foliage[0]), (30, 5, foliage[0]),
        (28, 6, foliage[5]), (29, 6, foliage[4]), (30, 6, foliage[0]),
        (28, 7, foliage[4]), (29, 7, foliage[3]), (30, 7, foliage[0]),
        (28, 8, foliage[2]), (29, 8, foliage[0]),
        (28, 9, foliage[0]),
    ]
    for tx, ty, col in tip_pts:
        put_px(img, tx, ty, col)

    # 6. Pair of large round amber spectacles filling the pale front half
    # Folded temple hinges tucked at outer sides of lenses
    put_px(img, 5, 6, orange[0])
    put_px(img, 6, 6, yellow[3])
    put_px(img, 6, 7, orange[0])

    put_px(img, 25, 6, yellow[2])
    put_px(img, 26, 6, orange[0])
    put_px(img, 25, 7, orange[0])

    # Arched nose bridge connecting the two large round lenses at x = 15..16
    put_px(img, 15, 5, yellow[4])
    put_px(img, 16, 5, yellow[3])
    put_px(img, 15, 6, orange[0])
    put_px(img, 16, 6, orange[0])

    # Two 8x7 pixel round amber lenses at x=7..14 and x=17..24, y=3..9
    lens_template = [
        "..FFff..",
        ".FHGAAf.",
        "FGHBBCAo",
        "FGBBCCDo",
        "FABCCCDo",
        ".oACCDo.",
        "..oooo..",
    ]
    for lx0 in (7, 17):
        for dy, row in enumerate(lens_template):
            y = 3 + dy
            for dx, ch in enumerate(row):
                x = lx0 + dx
                if ch == "F":
                    put_px(img, x, y, yellow[2] if dy <= 1 else orange[1])
                elif ch == "f":
                    put_px(img, x, y, orange[1])
                elif ch == "o":
                    put_px(img, x, y, orange[0])
                elif ch == "H":
                    put_px(img, x, y, cream[6])
                elif ch == "G":
                    put_px(img, x, y, yellow[5])
                elif ch == "A":
                    put_px(img, x, y, orange[3])
                elif ch == "B":
                    put_px(img, x, y, orange[4])
                elif ch == "C":
                    put_px(img, x, y, orange[5])
                elif ch == "D":
                    put_px(img, x, y, orange[2])

    return img


def make_thimble_balloon_basket():
    """32x48: Plump striped petal balloon on four taut stems above a broad brass thimble basket."""
    W, H = 32, 48
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    ink = PAL["ink"]
    pink = PAL["pink"]
    cream = PAL["cream"]
    white = PAL["white"]
    foliage = PAL["foliage"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    wood = PAL["wood"]

    cx = 15.5

    # 1. Grounded opaque contact shadow under the flat bottom of the broad thimble basket
    for y in range(43, 48):
        for x in range(4, 28):
            nx = (x - 15.8) / 10.6
            ny = (y - 45.2) / 2.2
            d = nx * nx + ny * ny
            if d <= 1.0:
                put_px(img, x, y, ink[0] if d < 0.78 else ink[1])

    # 2. Broad brass thimble basket - Part A: Back rolled rim & dark hollow interior (y = 30..36)
    rim_cy = 33.5
    for y in range(30, 38):
        for x in range(5, 27):
            nx = (x - cx) / 10.3
            ny = (y - rim_cy) / 3.4
            d = nx * nx + ny * ny
            if d <= 1.0:
                inx = (x - cx) / 8.1
                iny = (y - (rim_cy + 0.25)) / 2.15
                idist = inx * inx + iny * iny
                if idist <= 1.0:
                    # Hollow interior of thimble basket (shaded left, warm brass reflection right)
                    if inx < -0.25:
                        put_px(img, x, y, wood[0])
                    elif inx < 0.3:
                        put_px(img, x, y, yellow[0])
                    else:
                        put_px(img, x, y, yellow[1] if iny < 0.2 else orange[1])
                else:
                    # Back half of rolled brass lip
                    is_edge = any(
                        ((x + ox - cx) / 10.3) ** 2 + ((y + oy - rim_cy) / 3.4) ** 2 > 1.0
                        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    )
                    if is_edge:
                        put_px(img, x, y, yellow[0])
                    elif nx < -0.2:
                        put_px(img, x, y, yellow[5] if ny < 0 else yellow[4])
                    elif nx < 0.35:
                        put_px(img, x, y, yellow[4] if ny < 0 else yellow[3])
                    else:
                        put_px(img, x, y, yellow[2])

    # 3. Back two taut green stems (emerging from balloon throat down to inner back rim)
    for y in range(23, 33):
        # Back-left stem around x = 11..12
        put_px(img, 11, y, foliage[0])
        put_px(img, 12, y, foliage[3] if y > 25 else foliage[2])
        # Back-right stem around x = 19..20
        put_px(img, 19, y, foliage[3] if y > 25 else foliage[2])
        put_px(img, 20, y, foliage[0])

    # 4. Recessed dark underside throat of the petal balloon (y = 21..24)
    for y in range(21, 25):
        for x in range(8, 24):
            d = ((x - cx) / 7.8) ** 2 + ((y - 22.8) / 1.8) ** 2
            if d <= 1.0:
                put_px(img, x, y, pink[0] if x < 16 else cream[0])

    # 5. Plump 3D striped petal balloon in 3/4 top-down view (y = 1..25, x = 2..29)
    alpha_tilt = math.radians(42.0)
    ca, sa = math.cos(alpha_tilt), math.sin(alpha_tilt)

    def balloon_env_r(py):
        if py <= 12.0:
            t = (12.0 - py) / 11.0
            return 13.6 * math.sqrt(max(0.0, 1.0 - t * t))
        else:
            s = min(1.2, (py - 12.0) / 11.5)
            return 13.6 * max(0.2, 1.0 - 0.33 * (s ** 1.45))

    balloon_pixels = {}
    for y in range(1, 26):
        renv = balloon_env_r(y)
        if renv < 0.5:
            continue
        sy = max(-0.995, min(0.995, (y - 12.5) / 11.6))
        r_ring = math.sqrt(max(0.005, 1.0 - sy * sy))

        for x in range(2, 30):
            if abs(x - cx) > renv:
                continue
            ux = max(-0.999, min(0.999, (x - cx) / renv))
            sx = r_ring * ux
            sz = r_ring * math.sqrt(max(0.0, 1.0 - ux * ux))

            # Rotate to balloon's 3/4 top-down axis (north pole visible around (15.5, 5.2))
            bx_3d = sx
            bz_3d = sy * sa + sz * ca
            lon = math.atan2(bx_3d, bz_3d)

            # 10 alternating longitudinal petal gores around 360 degrees
            petal_puff = 0.5 * (1.0 + math.cos(10.0 * lon))
            sector = int(math.floor((lon + math.pi / 10.0) / (math.pi / 5.0))) % 10

            # Scalloped flower-petal lower skirt hem
            if y >= 20:
                front_drop = 1.45 * max(0.0, sz / max(0.15, r_ring))
                lobe_drop = 1.55 * (petal_puff ** 0.7)
                y_hem = 21.6 + front_drop + lobe_drop
                if y > y_hem:
                    continue

            # Surface normal lighting from top-left (-0.62, -0.58, 0.53) + local petal pillowing
            flute_nx = -0.18 * math.sin(10.0 * lon)
            light = (-0.62 * (sx + flute_nx) - 0.58 * sy + 0.53 * sz) + 0.10 * petal_puff
            balloon_pixels[(x, y)] = (sector, light, petal_puff)

    for (x, y), (sector, light, puff) in balloon_pixels.items():
        is_pink = (sector % 2 == 0)
        ramp = pink if is_pink else cream

        is_outline = any(
            (x + ox, y + oy) not in balloon_pixels
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            put_px(img, x, y, ramp[0])
            continue

        # Recessed seam crease between adjacent petal stripes
        is_seam = puff < 0.09 and y >= 7
        if is_seam:
            put_px(img, x, y, ramp[2] if light > 0.1 else ramp[1])
            continue

        if is_pink:
            if light > 0.62:
                put_px(img, x, y, white[6])
            elif light > 0.36:
                put_px(img, x, y, pink[5])
            elif light > 0.08:
                put_px(img, x, y, pink[4])
            elif light > -0.22:
                put_px(img, x, y, pink[3])
            elif light > -0.48:
                put_px(img, x, y, pink[2])
            else:
                put_px(img, x, y, pink[1])
        else:
            if light > 0.52:
                put_px(img, x, y, cream[6])
            elif light > 0.25:
                put_px(img, x, y, cream[5])
            elif light > -0.02:
                put_px(img, x, y, cream[4])
            elif light > -0.28:
                put_px(img, x, y, cream[3])
            elif light > -0.52:
                put_px(img, x, y, cream[2])
            else:
                put_px(img, x, y, cream[1])

    # Green 5-sepal calyx rosette on the visible top crown (15.5, 5.2) + tiny top bud stem
    sepal_angles = [-2.4, -1.2, -0.1, 1.0, 2.1]
    calyx_mask = set()
    for y in range(3, 9):
        for x in range(11, 21):
            dx = (x - cx) / 4.2
            dy = (y - 5.3) / 2.3
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            lobe = max(math.cos(ang - sa_i) for sa_i in sepal_angles)
            if r <= 0.55 + 0.45 * max(0.0, lobe ** 3):
                calyx_mask.add((x, y))

    for (x, y) in calyx_mask:
        is_edge = any(
            (x + ox, y + oy) not in calyx_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, x, y, foliage[0])
        elif (x - cx) + (y - 5.3) < -0.3:
            put_px(img, x, y, foliage[6])
        elif (x - cx) + (y - 5.3) < 1.2:
            put_px(img, x, y, foliage[5])
        else:
            put_px(img, x, y, foliage[3])

    # Little stem nub at crown center
    put_px(img, 15, 2, foliage[0])
    put_px(img, 16, 2, foliage[0])
    put_px(img, 15, 3, foliage[6])
    put_px(img, 16, 3, foliage[4])
    put_px(img, 15, 4, foliage[5])

    # 6. Broad brass thimble basket - Part B: Front dimpled body, front collar & flat bottom
    thimble_body = set()
    for y in range(34, 46):
        t = (y - 34.0) / 11.0
        # Gentle thimble taper from rx=9.3 below collar to broad flat bottom rx=8.4
        hw = 9.3 - 1.0 * t
        if y >= 43:
            # Heavy flat-seated bottom brass band
            hw = 8.6
        for x in range(5, 27):
            nx = (x - cx) / hw
            if abs(nx) <= 1.0:
                # Nearly flat sturdy bottom curve so it looks firmly planted
                bot_y = 44.3 + 1.05 * math.sqrt(max(0.0, 1.0 - nx * nx))
                top_front_y = rim_cy + 1.3 * math.sqrt(max(0.0, 1.0 - nx * nx))
                if top_front_y <= y <= bot_y:
                    thimble_body.add((x, y))

    # Add front arc of rolled brass top collar
    front_collar = set()
    for y in range(33, 38):
        for x in range(5, 27):
            nx = (x - cx) / 10.3
            ny = (y - rim_cy) / 3.4
            inx = (x - cx) / 8.1
            iny = (y - (rim_cy + 0.25)) / 2.15
            if nx * nx + ny * ny <= 1.0 and inx * inx + iny * iny > 1.0 and y >= rim_cy:
                front_collar.add((x, y))

    full_front_basket = thimble_body | front_collar

    for (x, y) in thimble_body:
        is_outer = any(
            (x + ox, y + oy) not in full_front_basket
            and (y + oy > rim_cy + 1 or abs(x + ox - cx) > 9.0)
            for ox, oy in ((-1, 0), (1, 0), (0, 1))
        )
        if is_outer:
            put_px(img, x, y, yellow[0])
            continue

        nx = (x - cx) / 8.8
        # Metallic brass cylinder shading (specular highlight left-front, rich gold core, dark right + bounce)
        if -0.62 <= nx <= -0.36:
            base_idx = 5
        elif -0.82 <= nx <= -0.08:
            base_idx = 4
        elif nx <= 0.34:
            base_idx = 3
        elif nx <= 0.62:
            base_idx = 2
        elif nx <= 0.84:
            base_idx = 1
        else:
            base_idx = 2  # subtle rim bounce light

        # Flat bottom solid brass foot band (y >= 43) with subtle horizontal groove at y == 43
        if y == 43:
            put_px(img, x, y, yellow[max(1, base_idx - 1)])
        elif y >= 44:
            put_px(img, x, y, yellow[base_idx])
        else:
            # Iconic staggered thimble dimples across y = 37..42
            row_idx = y - 37
            is_dimple_row = (0 <= row_idx <= 5) and (row_idx % 2 == 0)
            stag = (row_idx // 2) % 2
            is_pit = is_dimple_row and ((x + stag * 2) % 3 == 0) and abs(nx) < 0.78
            is_pit_catch = (1 <= row_idx <= 5) and (row_idx % 2 == 1) and ((x - 1 + ((row_idx - 1) // 2 % 2) * 2) % 3 == 0) and abs(nx) < 0.75

            if is_pit:
                put_px(img, x, y, yellow[max(0, base_idx - 2)])
            elif is_pit_catch:
                put_px(img, x, y, yellow[min(5, base_idx + 1)])
            else:
                put_px(img, x, y, yellow[base_idx])

    # Draw front rolled brass collar over top of thimble wall
    for (x, y) in front_collar:
        is_edge = any(
            ((x + ox - cx) / 10.3) ** 2 + ((y + oy - rim_cy) / 3.4) ** 2 > 1.0
            for ox, oy in ((-1, 0), (1, 0), (0, 1))
        )
        nx = (x - cx) / 10.3
        if is_edge and y >= rim_cy + 1.5:
            put_px(img, x, y, yellow[0])
        elif abs(x - cx) > 9.4:
            put_px(img, x, y, yellow[0])
        elif nx < -0.25:
            put_px(img, x, y, yellow[5])
        elif nx < 0.25:
            put_px(img, x, y, yellow[4])
        elif nx < 0.65:
            put_px(img, x, y, yellow[3])
        else:
            put_px(img, x, y, yellow[1])

    # 7. Front two taut green stems attaching balloon skirt to front brass collar
    for y in range(23, 36):
        t = (y - 23.0) / 12.0
        # Front-left taut stem: x shifts smoothly from 7.5 -> 8.8
        lx = int(round(7.4 + 1.3 * t))
        put_px(img, lx, y, foliage[0])
        put_px(img, lx + 1, y, foliage[6] if y < 29 else foliage[5])
        if y < 34:
            put_px(img, lx + 2, y, foliage[1])

        # Front-right taut stem: x shifts smoothly from 22.6 -> 21.2
        rx_s = int(round(22.6 - 1.3 * t))
        if y < 34:
            put_px(img, rx_s - 1, y, foliage[1])
        put_px(img, rx_s, y, foliage[5] if y < 28 else foliage[4])
        put_px(img, rx_s + 1, y, foliage[0])

    # Small brass eyelet ties where front stems anchor to the rolled thimble rim
    put_px(img, 9, 35, yellow[5])
    put_px(img, 10, 35, yellow[3])
    put_px(img, 9, 36, yellow[0])

    put_px(img, 21, 35, yellow[4])
    put_px(img, 22, 35, yellow[2])
    put_px(img, 22, 36, yellow[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-teacup-roundabout", (48, 32), make_fairy_teacup_roundabout),
        ("fa-peapod-spectacle-case", (32, 16), make_peapod_spectacle_case),
        ("fa-thimble-balloon-basket", (32, 48), make_thimble_balloon_basket),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(pathlib.Path(out_path), format="PNG")


if __name__ == "__main__":
    main()