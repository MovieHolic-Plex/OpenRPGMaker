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


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


def set_px(img, x, y, hex_color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba(hex_color))


def fill_ellipse(img, cx, cy, rx, ry, hex_color):
    w, h = img.size
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    col = rgba(hex_color)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), col)


def fill_rect(img, x0, y0, x1, y1, hex_color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=rgba(hex_color))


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
                    f"{sprite_id}: color {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) not in palette"
                )


def draw_nesting_dolls():
    """
    fa-giant-peeking-nesting-dolls: 32x48 px.
    An open purple nesting statue of a robed wizard reveals a smaller gold wizard
    standing inside, with the hollow pointed upper half resting beside the round base.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    P = PALETTE

    # Purple statue ramp (darkest outline -> royal purple/violet -> soft lavender sheen)
    purp_out = P["ink"][0]       # #1a1226
    purp_d1 = P["ink"][1]        # #2b203f
    purp_d2 = P["ink"][2]        # #3d2f52
    purp_mid = P["rooftile"][1]  # #562945
    purp_m2 = P["concrete"][1]   # #544c68
    purp_l1 = P["pink"][1]       # #6a3050
    purp_l2 = P["white"][0]      # #6e6a84
    purp_hi = P["pink"][2]       # #984c6a
    purp_sp = P["white"][1]      # #9490a4

    # Gold statue ramp
    G = P["yellow"]  # 0..5 (#4a3020 -> #f8eca0)
    C = P["cream"]   # 0..6

    # 1. Soft opaque ground contact shadows under both pieces
    fill_ellipse(img, 9.0, 43.2, 8.2, 2.9, P["asphalt"][1])
    fill_ellipse(img, 22.4, 43.8, 7.6, 2.7, P["asphalt"][1])
    fill_ellipse(img, 9.0, 43.0, 6.8, 2.1, P["asphalt"][0])
    fill_ellipse(img, 22.4, 43.6, 6.2, 1.9, P["asphalt"][0])

    # 2. Left piece: Round purple wizard base (x=1..17, y=21..44)
    base_cx = 9.0
    for y in range(25, 45):
        t = (y - 25) / 19.0
        if y <= 41:
            hw = 7.3 + 1.15 * math.sin(t * math.pi * 0.88) - 1.5 * (t ** 2.6)
        else:
            # Elliptical rounded bottom resting cleanly on floor
            dy_b = (y - 41.0) / 3.3
            hw = 6.9 * math.sqrt(max(0.0, 1.0 - dy_b * dy_b * 0.72))
        x_left = int(round(base_cx - hw))
        x_right = int(round(base_cx + hw))
        for x in range(x_left, x_right + 1):
            is_edge = (x == x_left or x == x_right or y == 44)
            if y == 43 and (x <= x_left + 1 or x >= x_right - 1):
                is_edge = True
            if is_edge:
                set_px(img, x, y, purp_out)
                continue

            nx = (x - base_cx) / max(1.0, hw)
            ny = (y - 33.5) / 10.0

            # Bottom gold base trim ring near y=41..43
            bot_curve = 42.6 + 1.1 * math.sqrt(max(0.0, 1.0 - nx * nx))
            if bot_curve - 2.1 <= y <= bot_curve - 0.5:
                if nx < -0.25:
                    set_px(img, x, y, G[4])
                elif nx < 0.25:
                    set_px(img, x, y, G[3])
                else:
                    set_px(img, x, y, G[1])
                continue

            # Center golden wizard robe tabard / stole (x=8..10)
            if 8 <= x <= 10 and 29 <= y <= 41:
                if x == 8:
                    set_px(img, x, y, G[4] if y < 37 else G[3])
                elif x == 9:
                    if y in (32, 36, 39):
                        set_px(img, x, y, purp_mid)
                    else:
                        set_px(img, x, y, G[3] if y < 38 else G[2])
                else:
                    set_px(img, x, y, G[1])
                continue

            # Cylindrical + spherical top-left purple shading
            light = -0.62 * nx - 0.35 * ny
            if light > 0.34:
                col = purp_hi
            elif light > 0.16:
                col = purp_l2 if (x + y) % 2 == 0 else purp_l1
            elif light > -0.05:
                col = purp_mid
            elif light > -0.28:
                col = purp_d2
            else:
                col = purp_d1
            set_px(img, x, y, col)

    # Small golden star details on purple robe belly
    set_px(img, 4, 34, G[4])
    set_px(img, 5, 34, G[3])
    set_px(img, 4, 35, G[2])
    set_px(img, 13, 35, G[3])
    set_px(img, 14, 35, G[2])

    # Open 3/4 top plane of the round base (cx=9.0, cy=25.0, rx=7.4, ry=3.7)
    rim_cy = 25.0
    for y in range(21, 30):
        for x in range(1, 18):
            dx = (x - base_cx) / 7.4
            dy = (y - rim_cy) / 3.7
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.78:
                    # Outer purple shell thickness
                    if dy < 0.0:
                        set_px(img, x, y, purp_out if d2 > 0.88 else purp_l2)
                    else:
                        set_px(img, x, y, purp_out if d2 > 0.90 else purp_hi)
                elif d2 > 0.54:
                    # Wooden/gold inner nesting lip
                    set_px(img, x, y, C[4] if dx < 0.2 else C[2])
                else:
                    # Deep hollow dark interior
                    set_px(img, x, y, purp_out if (dy < 0.15 or dx < -0.1) else purp_d1)

    # 3. Smaller Gold Wizard standing inside the open base (x=3..15, y=2..27)
    # 3a. Golden robed torso rising from the hollow cavity (y=18..26)
    for y in range(18, 27):
        hw = 3.2 + (y - 18) * 0.22
        xl = int(round(base_cx - hw))
        xr = int(round(base_cx + hw))
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                set_px(img, x, y, G[0])
            else:
                nx = (x - base_cx) / max(1.0, hw)
                if nx < -0.35:
                    set_px(img, x, y, G[5] if y < 22 else G[4])
                elif nx < 0.15:
                    set_px(img, x, y, G[3])
                elif nx < 0.55:
                    set_px(img, x, y, G[2])
                else:
                    set_px(img, x, y, G[1])
    # Tiny royal purple collar V-trim on the gold wizard's chest
    set_px(img, 7, 22, purp_mid)
    set_px(img, 11, 22, purp_d1)
    set_px(img, 8, 23, purp_hi)
    set_px(img, 10, 23, purp_mid)
    set_px(img, 9, 24, purp_mid)

    # 3b. Gold wizard head, peeking eyes, and flowing golden-cream beard (y=13..22)
    for y in range(13, 18):
        for x in range(5, 14):
            if x in (5, 13):
                set_px(img, x, y, G[0])
            elif y == 13:
                set_px(img, x, y, G[1])  # hat brim shadow
            else:
                set_px(img, x, y, G[4] if x <= 8 else (G[3] if x <= 10 else G[2]))

    # Expressive peeking eyes under the hat brim
    set_px(img, 6, 15, C[6])
    set_px(img, 7, 15, purp_out)
    set_px(img, 10, 15, C[6])
    set_px(img, 11, 15, purp_out)
    set_px(img, 9, 16, G[4])  # small nose

    # Flowing sculpted golden-cream beard (y=17..22)
    beard_rows = [
        (17, 6, 12),
        (18, 6, 12),
        (19, 7, 11),
        (20, 7, 11),
        (21, 8, 10),
        (22, 8, 9),
    ]
    for by, bxl, bxr in beard_rows:
        for x in range(bxl, bxr + 1):
            if x == bxl:
                set_px(img, x, by, C[6] if by <= 19 else C[5])
            elif x <= 9:
                set_px(img, x, by, G[5] if (x + by) % 2 == 0 else C[4])
            else:
                set_px(img, x, by, C[3] if x < bxr else G[2])

    # 3c. Gold wizard 3/4 wide hat brim (cx=9.0, cy=12.0, rx=6.2, ry=2.3)
    for y in range(9, 15):
        for x in range(2, 16):
            dx = (x - base_cx) / 6.2
            dy = (y - 12.0) / 2.3
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.77:
                    set_px(img, x, y, G[0])
                else:
                    light = -0.55 * dx - 0.45 * dy
                    if light > 0.25:
                        set_px(img, x, y, G[5])
                    elif light > -0.05:
                        set_px(img, x, y, G[4])
                    elif light > -0.32:
                        set_px(img, x, y, G[3])
                    else:
                        set_px(img, x, y, G[2])

    # 3d. Gold wizard pointed conical hat crown (y=2..11)
    for y in range(2, 12):
        # Slight charming bend to the right near the tip
        bend = max(0.0, (7.0 - y) * 0.36)
        ccx = base_cx + bend
        chw = 0.65 + (y - 2) * 0.38
        xl = int(round(ccx - chw))
        xr = int(round(ccx + chw))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 2:
                set_px(img, x, y, G[0])
                continue
            nx = (x - ccx) / max(0.8, chw)
            if y in (9, 10):
                # Purple hatband with tiny gold buckle
                if x == 8:
                    set_px(img, x, y, G[5])
                elif nx < 0.0:
                    set_px(img, x, y, purp_hi)
                elif nx < 0.4:
                    set_px(img, x, y, purp_mid)
                else:
                    set_px(img, x, y, purp_d1)
            else:
                if nx < -0.25:
                    set_px(img, x, y, G[5])
                elif nx < 0.15:
                    set_px(img, x, y, G[4])
                elif nx < 0.50:
                    set_px(img, x, y, G[3])
                else:
                    set_px(img, x, y, G[2])

    # 3e. Re-establish front half of open purple base rim (y>=26) so gold wizard stands INSIDE
    for y in range(26, 30):
        for x in range(2, 17):
            dx = (x - base_cx) / 7.4
            dy = (y - rim_cy) / 3.7
            d2 = dx * dx + dy * dy
            if 0.54 < d2 <= 1.0 and dy > 0.18:
                if d2 > 0.84:
                    set_px(img, x, y, purp_out if dy > 0.82 else (purp_hi if dx < 0 else purp_mid))
                else:
                    set_px(img, x, y, C[4] if dx < 0.1 else C[2])

    # Split gold buckle right below the front rim seam
    set_px(img, 8, 29, G[4])
    set_px(img, 9, 29, G[3])
    set_px(img, 10, 29, G[1])

    # Adorable peeking golden hands gripping the front rim of the purple base
    for hx0 in (5, 12):
        set_px(img, hx0, 26, G[0])
        set_px(img, hx0 + 1, 26, G[0])
        set_px(img, hx0, 27, G[5] if hx0 == 5 else G[4])
        set_px(img, hx0 + 1, 27, G[3] if hx0 == 5 else G[2])
        set_px(img, hx0, 28, G[0])
        set_px(img, hx0 + 1, 28, G[0])

    # 4. Right piece: Hollow pointed upper half resting beside the round base (x=15..30, y=12..45)
    # Tilted slightly back-right so its pointed hat rises to (28, 12) and its hollow circular
    # bottom opening faces front-left at (cx=22.2, cy=40.2).
    for y in range(26, 42):
        t = (y - 26) / 15.0
        ucx = 23.4 - t * 1.2
        uhw = 4.6 + t * 1.75
        xl = int(round(ucx - uhw))
        xr = int(round(ucx + uhw))
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                set_px(img, x, y, purp_out)
                continue
            nx = (x - ucx) / max(1.0, uhw)
            if nx < -0.35:
                col = purp_hi if y < 36 else purp_l2
            elif nx < 0.05:
                col = purp_l1 if (x + y) % 2 == 0 else purp_mid
            elif nx < 0.45:
                col = purp_d2
            else:
                col = purp_d1
            set_px(img, x, y, col)

    # Sculpted purple-lavender wizard face, beard, and gold collar on the upper shell (y=27..35)
    for y in range(28, 31):
        for x in range(20, 27):
            set_px(img, x, y, purp_sp if x <= 22 else (purp_l2 if x <= 24 else purp_m2))
    # Carved statue eyes and nose
    set_px(img, 21, 29, purp_out)
    set_px(img, 25, 29, purp_out)
    set_px(img, 23, 30, P["white"][2])
    # Sculpted lavender beard + flanking gold robe collar lines
    u_beard = [
        (31, 20, 26),
        (32, 20, 25),
        (33, 21, 25),
        (34, 21, 24),
        (35, 22, 23),
    ]
    for by, bxl, bxr in u_beard:
        set_px(img, bxl - 1, by, G[3])
        set_px(img, bxr + 1, by, G[1])
        for x in range(bxl, bxr + 1):
            if x == bxl:
                set_px(img, x, by, P["white"][2])
            elif x <= 23:
                set_px(img, x, by, purp_sp)
            else:
                set_px(img, x, by, purp_l2)

    # Tilted 3/4 hollow circular bottom opening at base of upper shell (cx=22.2, cy=40.3)
    h_cx, h_cy = 22.2, 40.3
    for y in range(35, 46):
        for x in range(15, 30):
            # Tilted ellipse coordinates
            rx_raw = x - h_cx
            ry_raw = (y - h_cy) - 0.16 * rx_raw
            dx = rx_raw / 6.2
            dy = ry_raw / 4.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.77:
                    if dy < -0.2 and dx < 0.3:
                        set_px(img, x, y, purp_out if d2 > 0.89 else purp_l2)
                    else:
                        set_px(img, x, y, purp_out)
                elif d2 > 0.53:
                    # Pale inner wood/gold interlocking nesting ring
                    set_px(img, x, y, C[4] if (dx < 0.0 and dy < 0.2) else (C[3] if dy < 0.5 else C[1]))
                else:
                    # Unmistakable deep hollow interior cavity looking up into the shell
                    if dy < 0.15 or dx > -0.15:
                        set_px(img, x, y, purp_out)
                    elif dy < 0.55:
                        set_px(img, x, y, purp_d1)
                    else:
                        set_px(img, x, y, purp_d2)

    # Wide tilted 3/4 purple wizard hat brim on upper half (cx=23.4, cy=25.6)
    b_cx, b_cy = 23.4, 25.6
    for y in range(22, 30):
        for x in range(16, 31):
            rx_raw = x - b_cx
            ry_raw = (y - b_cy) - 0.20 * rx_raw
            dx = rx_raw / 7.1
            dy = ry_raw / 2.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.78:
                    set_px(img, x, y, purp_out)
                else:
                    light = -0.55 * dx - 0.45 * dy
                    if light > 0.28:
                        set_px(img, x, y, P["pink"][3])
                    elif light > 0.05:
                        set_px(img, x, y, purp_hi)
                    elif light > -0.22:
                        set_px(img, x, y, purp_mid)
                    else:
                        set_px(img, x, y, purp_d1)

    # Pointed purple wizard hat cone on upper half rising to (28, 12)
    for y in range(12, 26):
        t = (25.0 - y) / 13.0  # 0 at base (y=25), 1 at tip (y=12)
        pcx = 23.6 + (t ** 1.35) * 4.4
        phw = 4.5 * (1.0 - t * 0.85)
        xl = int(round(pcx - phw))
        xr = int(round(pcx + phw))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 12:
                set_px(img, x, y, purp_out)
                continue
            nx = (x - pcx) / max(0.8, phw)
            # Gold hatband near base of cone (y=22..24, sloped slightly)
            band_y = 22.8 + 0.18 * (x - 23.6)
            if band_y - 0.9 <= y <= band_y + 0.8:
                if nx < -0.2:
                    set_px(img, x, y, G[4])
                elif nx < 0.3:
                    set_px(img, x, y, G[3])
                else:
                    set_px(img, x, y, G[1])
            else:
                if nx < -0.30:
                    set_px(img, x, y, purp_sp if y < 19 else purp_hi)
                elif nx < 0.10:
                    set_px(img, x, y, purp_l1 if y < 20 else purp_mid)
                elif nx < 0.48:
                    set_px(img, x, y, purp_d2)
                else:
                    set_px(img, x, y, purp_d1)

    # Tiny gold star motif on the purple hat cone
    set_px(img, 24, 18, G[5])
    set_px(img, 25, 18, G[3])

    return img


def draw_rainbow_bookends():
    """
    fa-rainbow-bookends: 48x32 px.
    Two solid rainbow quarter-circles cradle three upright violet books on a low oak base,
    with the red outer bands sweeping down to the floor at both ends.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    P = PALETTE

    # 1. Soft opaque ground contact shadow across full footprint (x=1..46, y=28..30)
    fill_rect(img, 2, 28, 45, 30, P["asphalt"][1])
    set_px(img, 1, 29, P["asphalt"][1])
    set_px(img, 46, 29, P["asphalt"][1])
    fill_rect(img, 3, 29, 44, 29, P["asphalt"][0])
    fill_rect(img, 2, 30, 6, 30, P["asphalt"][0])
    fill_rect(img, 41, 30, 45, 30, P["asphalt"][0])

    # 2. Low oak base (x=6..41, 3/4 top deck y=17..24, front vertical oak plank y=25..28)
    oak_out = P["wood"][0]   # #1e1420
    oak = P["cedar"]         # 0..6 (#3b2634 -> #e6c898)

    # Top plane of low oak base (protrudes 2px forward in front of books/inner bands at y=23..24)
    for y in range(17, 25):
        for x in range(6, 42):
            if y == 17 or x in (6, 41):
                set_px(img, x, y, oak_out)
            elif y == 24:
                # Front-top oak bevel highlight
                set_px(img, x, y, oak[6] if x < 26 else oak[5])
            else:
                set_px(img, x, y, oak[4] if (x + y) % 5 != 0 else oak[3])

    # Front vertical face of low oak base (y=25..28)
    for y in range(25, 29):
        for x in range(6, 42):
            if y == 28 or x in (6, 41):
                set_px(img, x, y, oak_out)
            elif y == 25:
                set_px(img, x, y, oak[4] if x < 32 else oak[3])
            elif y == 26:
                grain = ((x * 3 + 1) % 7 == 0)
                if grain:
                    set_px(img, x, y, oak[2])
                else:
                    set_px(img, x, y, oak[3] if x < 30 else oak[2])
            else:  # y == 27
                set_px(img, x, y, oak[2] if x < 28 else oak[1])

    # 3. Three upright violet books in center (x=15..32, sitting on oak deck at y_front=23, dz=7)
    # Book definitions: (x0, x1, y_front_top, spine_ramp, gold_bands_y, has_emblem)
    books = [
        # Book 1 (Left): Deep indigo-violet
        (
            15, 20, 10,
            [P["ink"][0], P["navy"][2], P["navy"][3], P["navy"][4], P["navy"][5]],
            (13, 20),
            False,
        ),
        # Book 2 (Center, tallest): Royal plum-violet
        (
            21, 26, 8,
            [P["ink"][0], P["rooftile"][1], P["pink"][1], P["pink"][2], P["pink"][3]],
            (11, 19),
            True,
        ),
        # Book 3 (Right): Amethyst lavender-violet
        (
            27, 32, 11,
            [P["ink"][0], P["ink"][2], P["white"][0], P["white"][1], P["white"][2]],
            (14, 20),
            False,
        ),
    ]
    dz = 7
    C = P["cream"]
    G = P["yellow"]

    for x0, x1, y_ft, bramp, gbands, emblem in books:
        y_bt = y_ft - dz
        # 3a. 3/4 Top plane of book (cream page block framed by left & right violet cover boards)
        for y in range(y_bt, y_ft):
            for x in range(x0, x1 + 1):
                if y == y_bt:
                    set_px(img, x, y, bramp[0])
                elif x == x0:
                    set_px(img, x, y, bramp[3])  # lit left cover board
                elif x == x1:
                    set_px(img, x, y, bramp[0] if x1 == 32 else bramp[1])  # right cover board
                else:
                    # Recessed cream paper page block with vertical page striations
                    if x == x0 + 1:
                        set_px(img, x, y, C[6] if y < y_ft - 1 else C[5])
                    elif x == x1 - 1:
                        set_px(img, x, y, C[3])
                    else:
                        set_px(img, x, y, C[5] if y % 2 == 0 else C[4])

        # 3b. Front spine of book (y_ft .. 23)
        for y in range(y_ft, 24):
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1 or y == 23:
                    set_px(img, x, y, bramp[0])
                elif y == y_ft:
                    # Top spine arch highlight
                    set_px(img, x, y, bramp[4] if x <= x0 + 2 else bramp[3])
                elif y in gbands:
                    # Gold foil horizontal spine ribs
                    if x == x0 + 1:
                        set_px(img, x, y, G[4])
                    elif x <= x0 + 3:
                        set_px(img, x, y, G[3])
                    else:
                        set_px(img, x, y, G[1])
                else:
                    # Cylindrical book spine shading (top-left light)
                    rel = x - x0
                    if rel == 1:
                        set_px(img, x, y, bramp[3])
                    elif rel == 2:
                        set_px(img, x, y, bramp[4] if y < y_ft + 6 else bramp[3])
                    elif rel == 3:
                        set_px(img, x, y, bramp[2])
                    else:
                        set_px(img, x, y, bramp[1])

        if emblem:
            set_px(img, x0 + 2, 14, G[5])
            set_px(img, x0 + 3, 14, G[3])
            set_px(img, x0 + 2, 15, G[3])
            set_px(img, x0 + 3, 15, G[2])

    # 4. Two solid rainbow quarter-circles (dz=7 deep in 3/4 view)
    # Left quarter-circle: flat inner side at x=14 against Book 1, arc centered at (14.5, 23.5)
    # Right quarter-circle: flat inner side at x=33 against Book 3, arc centered at (32.5, 23.5)
    # Red outer bands (r in 10.1..12.6) sweep all the way down to the floor (y=29) at x=2..5 and x=42..45.
    R_MAX = 12.6
    RED = P["red"]
    ORG = P["orange"]
    YEL = P["yellow"]
    GRN = P["green"]
    BLU = P["blue"]

    def in_quarter_front(side, x, y):
        if side == "left":
            if x > 14 or x < 2:
                return False, 99.0
            if y <= 23:
                dx = 14.5 - x
                dy = 23.5 - y
                r = math.hypot(dx, dy)
                return (r <= R_MAX), r
            elif y <= 29 and 2 <= x <= 5:
                # Red outer band sweeping down to floor at left end
                r = 14.5 - x
                return True, r
            return False, 99.0
        else:
            if x < 33 or x > 45:
                return False, 99.0
            if y <= 23:
                dx = x - 32.5
                dy = 23.5 - y
                r = math.hypot(dx, dy)
                return (r <= R_MAX), r
            elif y <= 29 and 42 <= x <= 45:
                # Red outer band sweeping down to floor at right end
                r = x - 32.5
                return True, r
            return False, 99.0

    for side in ("left", "right"):
        x_range = range(2, 15) if side == "left" else range(33, 46)

        # 4a. 3/4 Extruded curved top & outer surface of the solid rainbow quarter-circle (z = 7..1)
        top_pixels = {}
        for z in range(dz, 0, -1):
            for y in range(2, 30):
                for x in x_range:
                    hit_front, _ = in_quarter_front(side, x, y)
                    if hit_front:
                        continue
                    hit_z, _ = in_quarter_front(side, x, y + z)
                    if hit_z:
                        top_pixels[(x, y)] = z  # keeps smallest z (closest to front bevel)

        top_set = set(top_pixels.keys())
        for (x, y), z in top_pixels.items():
            # Check if on outer perimeter of the 3D top/side red surface
            is_outer = False
            for nx_off, ny_off in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nb = (x + nx_off, y + ny_off)
                if nb not in top_set and not in_quarter_front(side, nb[0], nb[1])[0]:
                    # Adjacent to books at x=15 or x=32 uses dark outline too
                    is_outer = True
                    break
            if is_outer:
                set_px(img, x, y, RED[0])
                continue

            # Compute surface normal angle along the curved quarter-cylinder for top-left lighting
            if side == "left":
                horiz = (14.5 - x) / R_MAX  # 0 at top horizontal, 1 at left vertical
                if z == 1 and y < 20:
                    col = RED[5]  # crisp front-top bevel highlight
                elif horiz < 0.55:
                    col = RED[5] if z <= 4 else RED[4]
                elif horiz < 0.85:
                    col = RED[4]
                else:
                    col = RED[3]
            else:
                horiz = (x - 32.5) / R_MAX  # 0 at top horizontal, 1 at right vertical (shaded!)
                if z == 1 and horiz < 0.45:
                    col = RED[5]
                elif horiz < 0.38:
                    col = RED[4]
                elif horiz < 0.68:
                    col = RED[3]
                elif horiz < 0.88:
                    col = RED[2]
                else:
                    col = RED[1]
            set_px(img, x, y, col)

        # 4b. Front vertical face of the solid rainbow quarter-circle (5 concentric bands + floor sweep)
        for y in range(10, 30):
            for x in x_range:
                hit, r = in_quarter_front(side, x, y)
                if not hit:
                    continue

                # Select concentric rainbow band ramp
                if r > 10.05:
                    ramp = RED
                    band_t = (r - 10.05) / (R_MAX - 10.05)
                elif r > 7.65:
                    ramp = ORG
                    band_t = (r - 7.65) / 2.40
                elif r > 5.25:
                    ramp = YEL
                    band_t = (r - 5.25) / 2.40
                elif r > 2.85:
                    ramp = GRN
                    band_t = (r - 2.85) / 2.40
                else:
                    ramp = BLU
                    band_t = r / 2.85

                # Material-specific dark outlines at outer boundaries, floor, and oak/book seams
                if y == 29:
                    set_px(img, x, y, RED[0])
                    continue
                if side == "left" and x == 2:
                    set_px(img, x, y, RED[0])
                    continue
                if side == "right" and x == 45:
                    set_px(img, x, y, RED[0])
                    continue
                if side == "left" and x == 5 and y >= 24:
                    set_px(img, x, y, RED[0])
                    continue
                if side == "right" and x == 42 and y >= 24:
                    set_px(img, x, y, RED[0])
                    continue
                if y == 23 and ((side == "left" and x >= 6) or (side == "right" and x <= 41)):
                    set_px(img, x, y, ramp[1])
                    continue

                # Top-left lighting across the flat front face + subtle band bevel highlight
                if side == "left":
                    shade_bias = -0.15 * ((14 - x) / 12.0) - 0.25 * ((y - 11) / 18.0)
                else:
                    shade_bias = -0.32 * ((x - 33) / 12.0) - 0.25 * ((y - 11) / 18.0)

                if band_t > 0.78 and y <= 23:
                    # Upper/outer bevel of each concentric rainbow arch catches top light
                    idx = 5 if shade_bias > -0.22 else 4
                elif shade_bias > -0.14:
                    idx = 4
                elif shade_bias > -0.28:
                    idx = 3
                else:
                    idx = 2
                set_px(img, x, y, ramp[idx])

    return img


def draw_mitten_reading_chair():
    """
    fa-mitten-reading-chair: 32x48 px.
    A single violet velvet glove makes an upright chair, with four rounded fingertips
    forming the back, a projecting thumb for one arm and a broad cuff at floor level.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    P = PALETTE

    # Plush royal violet velvet material ramp (darkest violet outline -> royal purple -> lavender velvet sheen)
    V0 = P["ink"][0]       # #1a1226 outline & deep velvet creases
    V1 = P["ink"][1]       # #2b203f deep shadow
    V2 = P["ink"][2]       # #3d2f52 dark cool violet
    V3 = P["rooftile"][1]  # #562945 rich royal violet-plum core
    V4 = P["concrete"][1]  # #544c68 mid cool violet
    V5 = P["white"][0]     # #6e6a84 plush light violet
    V6 = P["white"][1]     # #9490a4 velvet grazing sheen
    V7 = P["white"][2]     # #b4b0be bright top-left velvet highlight

    # 1. Soft opaque ground contact shadow (cx=15.5, cy=44.0)
    fill_ellipse(img, 15.5, 44.0, 13.6, 2.8, P["asphalt"][1])
    fill_ellipse(img, 15.5, 43.7, 12.2, 2.0, P["asphalt"][0])

    # 2. Broad velvet cuff at floor level (x=2..29, y=33..45)
    cuff_cx = 15.5
    # 2a. Broad pleated lower cuff skirt resting at floor level (y=36..45)
    for y in range(36, 46):
        # Curved 3/4 elliptical bottom contour along floor
        if y <= 42:
            hw = 12.8 + (y - 36) * 0.12
        else:
            dy_b = (y - 42.0) / 3.2
            hw = 13.5 * math.sqrt(max(0.0, 1.0 - dy_b * dy_b * 0.76))
        xl = int(round(cuff_cx - hw))
        xr = int(round(cuff_cx + hw))
        for x in range(xl, xr + 1):
            nx = (x - cuff_cx) / max(1.0, hw)
            bot_edge = 42.4 + 2.4 * math.sqrt(max(0.0, 1.0 - nx * nx))
            if y > bot_edge + 0.4:
                continue
            if x == xl or x == xr or y >= bot_edge - 0.55:
                set_px(img, x, y, V0)
                continue

            # Vertical plush velvet cuff ribs every 4 pixels + cylindrical top-left shading
            rib_phase = (x - 4) % 4
            if rib_phase == 0 and 38 <= y <= bot_edge - 1.2:
                col = V2 if nx < 0.2 else V1
            elif nx < -0.45:
                col = V6 if rib_phase == 1 else V5
            elif nx < -0.05:
                col = V5 if rib_phase == 1 else V4
            elif nx < 0.35:
                col = V3 if rib_phase != 3 else V2
            elif nx < 0.68:
                col = V2
            else:
                col = V1
            set_px(img, x, y, col)

    # 2b. Plump 3/4 rolled upper cuff rim encircling the wrist base (y=33..38)
    for x in range(2, 30):
        nx = (x - cuff_cx) / 13.5
        if abs(nx) > 1.0:
            continue
        # 3/4 perspective curve: dips 2px lower in center-front
        roll_cy = 34.6 + 2.1 * math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top = int(round(roll_cy - 1.7))
        y_bot = int(round(roll_cy + 1.7))
        for y in range(y_top, y_bot + 1):
            if x in (2, 29) or y == y_top or y == y_bot:
                set_px(img, x, y, V0)
            elif y == y_top + 1:
                # Top plane of rolled cuff catching top-left velvet sheen
                if nx < -0.25:
                    set_px(img, x, y, V7)
                elif nx < 0.25:
                    set_px(img, x, y, V6)
                elif nx < 0.65:
                    set_px(img, x, y, V5)
                else:
                    set_px(img, x, y, V4)
            else:
                if nx < -0.15:
                    set_px(img, x, y, V5)
                elif nx < 0.35:
                    set_px(img, x, y, V3)
                else:
                    set_px(img, x, y, V2)

    # 3. Backrest: Four upright velvet fingers with rounded 3/4 fingertips (x=6..27, y=2..25)
    # Natural hand arch: Index (x=6..11, top=5), Middle (x=11..16, top=2),
    # Ring (x=16..21, top=4), Pinky (x=21..26, top=7) + 1px 3D side depth on right (x=27)
    fingers = [
        (6, 11, 5),
        (11, 16, 2),
        (16, 21, 4),
        (21, 26, 7),
    ]

    # Shaded 3D right side-wall of pinky finger backrest (x=26..27)
    for y in range(9, 26):
        set_px(img, 26, y, V1)
        set_px(img, 27, y, V0)
    set_px(img, 26, 8, V0)

    for idx, (fx0, fx1, fy_top) in enumerate(fingers):
        fcx = 0.5 * (fx0 + fx1)
        fhw = 0.5 * (fx1 - fx0)
        for y in range(fy_top, 25):
            # Rounded fingertip arch over top 3 rows
            if y < fy_top + 3:
                dy_t = (fy_top + 2.6 - y) / 2.8
                cur_hw = fhw * math.sqrt(max(0.0, 1.0 - dy_t * dy_t * 0.78))
            else:
                cur_hw = fhw
            xl = int(round(fcx - cur_hw))
            xr = int(round(fcx + cur_hw))
            for x in range(xl, xr + 1):
                if y == fy_top or (y == fy_top + 1 and (x == xl or x == xr)):
                    set_px(img, x, y, V0)
                    continue
                if idx == 0 and x == fx0:
                    set_px(img, x, y, V0)
                    continue
                if idx == 3 and x == fx1:
                    set_px(img, x, y, V1 if y > fy_top + 2 else V0)
                    continue
                # Shared vertical seam crease between adjacent fingers
                if x == fx0 and idx > 0:
                    seam_start = max(fy_top, fingers[idx - 1][2]) + 2
                    if y >= seam_start:
                        set_px(img, x, y, V0 if y < 21 else V1)
                        continue
                    else:
                        set_px(img, x, y, V0)
                        continue
                if x == fx1 and idx < 3:
                    seam_start = max(fy_top, fingers[idx + 1][2]) + 2
                    if y < seam_start:
                        set_px(img, x, y, V0)
                        continue

                rel_x = (x - fcx) / max(1.0, fhw)
                # 3/4 Top rounded dome of each fingertip (top 5px of each finger!)
                if y <= fy_top + 5:
                    if rel_x < 0.15 and y <= fy_top + 3:
                        col = V7
                    elif rel_x < 0.45:
                        col = V6
                    else:
                        col = V5
                # Subtle horizontal plush finger-joint crease halfway down
                elif y == fy_top + 10 and abs(rel_x) < 0.55:
                    col = V2 if rel_x > 0 else V4
                else:
                    # Padded vertical velvet finger cushion shading
                    if rel_x < -0.25:
                        col = V6 if y < fy_top + 12 else V5
                    elif rel_x < 0.15:
                        col = V5 if (x + y) % 2 == 0 else V4
                    elif rel_x < 0.50:
                        col = V3
                    else:
                        col = V2
                set_px(img, x, y, col)

    # 4. Plush horizontal palm seat cushion (x=6..27, y=22..35) - prominent 10px 3/4 top seat plane!
    seat_cx = 16.5
    for y in range(22, 36):
        if y <= 30:
            # 3/4 Horizontal palm seat top surface widening slightly forward
            xl = 7
            xr = 26 if y < 26 else 27
        else:
            # Rounded plush front cushion lip tucking down into the rolled cuff
            t_lip = (y - 30) / 5.2
            hw_s = 10.3 * math.sqrt(max(0.0, 1.0 - t_lip * t_lip * 0.45))
            xl = int(round(seat_cx - hw_s))
            xr = int(round(seat_cx + hw_s))

        for x in range(xl, xr + 1):
            if x == xr:
                set_px(img, x, y, V0)
                continue
            if y == 35:
                set_px(img, x, y, V0)
                continue

            nx = (x - seat_cx) / 10.0
            if y == 22:
                # Deep tuck crease where the four backrest fingers meet the palm seat
                set_px(img, x, y, V1 if x < 24 else V0)
            elif y == 23:
                set_px(img, x, y, V2 if nx < 0.2 else V1)
            elif y <= 29:
                # Broad horizontal 3/4 velvet seat cushion plane lit from top-left
                # Curved glove palm crease / tufting line across the seat
                crease_y = int(round(25.2 + 0.36 * (x - 10) + 0.02 * ((x - 10) ** 2)))
                if 11 <= x <= 20 and y == crease_y:
                    col = V2
                elif 11 <= x <= 20 and y == crease_y + 1:
                    col = V6  # plush catchlight right below the palm stitch
                elif nx < -0.15 and y >= 25:
                    col = V6
                elif nx < 0.35:
                    col = V5
                elif nx < 0.70:
                    col = V4
                else:
                    col = V2
                set_px(img, x, y, col)
            elif y in (30, 31):
                # Grazing velvet sheen along the rounded front crown of the seat cushion
                if nx < -0.1:
                    col = V7 if y == 30 else V6
                elif nx < 0.4:
                    col = V6 if y == 30 else V5
                elif nx < 0.75:
                    col = V4
                else:
                    col = V2
                set_px(img, x, y, col)
            else:
                # Front vertical rounded thickness of the palm cushion (y=32..34) above the cuff
                if y == 32:
                    col = V4 if nx < 0.1 else (V3 if nx < 0.55 else V2)
                elif y == 33:
                    col = V3 if nx < 0.2 else V2
                else:
                    col = V1
                set_px(img, x, y, col)

    # 5. Projecting thumb forming one chunky curved armrest on the left (x=1..9, y=16..34)
    # Separated from the index finger (x>=6) by a clear glove notch at x=5..6, y=16..19,
    # curving up-left and forward-right alongside the palm seat.
    thumb_rows = [
        # (y, xl, xr, top_plane_rows)
        (16, 2, 4, True),
        (17, 1, 5, True),
        (18, 1, 5, True),
        (19, 1, 6, True),
        (20, 1, 7, True),
        (21, 1, 8, True),
        (22, 1, 9, True),
        (23, 1, 9, True),
        (24, 1, 9, False),
        (25, 1, 9, False),
        (26, 2, 9, False),
        (27, 2, 9, False),
        (28, 2, 9, False),
        (29, 2, 9, False),
        (30, 3, 8, False),
        (31, 3, 8, False),
        (32, 3, 7, False),
        (33, 4, 7, False),
    ]
    row_map = {r[0]: (r[1], r[2]) for r in thumb_rows}
    for y, xl, xr, is_top in thumb_rows:
        prev_l, prev_r = row_map.get(y - 1, (99, -99))
        next_l, next_r = row_map.get(y + 1, (99, -99))
        for x in range(xl, xr + 1):
            # Clean outer & inner armrest wrap outline
            is_top_bound = (x < prev_l or x > prev_r)
            is_bot_bound = (x < next_l or x > next_r)
            if x == xl or x == xr or y == 16 or y == 33 or is_top_bound or is_bot_bound:
                # Soften lower-inner palm transition slightly at y=30..32
                if x == xr and 29 <= y <= 32:
                    set_px(img, x, y, V1)
                else:
                    set_px(img, x, y, V0)
                continue

            tcx = 0.5 * (xl + xr)
            thw = max(1.0, 0.5 * (xr - xl))
            tnx = (x - tcx) / thw

            if is_top:
                # 3/4 Top plane & rounded projecting thumb tip catching strong top-left light
                if y <= 21 and tnx < 0.25:
                    col = V7
                elif tnx < 0.45:
                    col = V6
                else:
                    col = V5
            else:
                # Rounded front & underside belly of the projecting thumb armrest
                tny = (y - 24) / 9.0
                if tny < 0.30 and tnx < 0.15:
                    col = V6
                elif tny < 0.55 and tnx < 0.35:
                    col = V5 if tnx < -0.1 else V4
                elif tny < 0.80:
                    col = V3 if tnx < 0.25 else V2
                else:
                    col = V1
            set_px(img, x, y, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giant-peeking-nesting-dolls", (32, 48), draw_nesting_dolls),
        ("fa-rainbow-bookends", (48, 32), draw_rainbow_bookends),
        ("fa-mitten-reading-chair", (32, 48), draw_mitten_reading_chair),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()