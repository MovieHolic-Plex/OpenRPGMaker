import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PALETTE = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGBS = {c[:3] for ramp in PALETTE.values() for c in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def draw_ellipse_filled(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(0.1, rx)
            dy = (y - cy) / max(0.1, ry)
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, color)


def validate_image(img, name):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: Non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: Invalid RGB {(r,g,b)} at ({x},{y})")


def draw_rhubarb_umbrella_basket():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    wicker = PALETTE["cedar"]
    straw = PALETTE["straw"]
    strap = PALETTE["kinari"]
    cream = PALETTE["cream"]
    crimson = PALETTE["red"]
    maple = PALETTE["maple"]
    pink = PALETTE["pink"]
    leaf = PALETTE["foliage"]
    shadow_c = PALETTE["asphalt"][0]
    shadow_c2 = PALETTE["asphalt"][1]

    # Contact shadow at base (y=43..46)
    draw_ellipse_filled(img, 15.5, 45.0, 10.5, 2.2, shadow_c2)
    draw_ellipse_filled(img, 15.5, 44.8, 9.0, 1.6, shadow_c)

    # Back broad rhubarb leaves (behind stalks)
    def draw_leaf(cx, cy, rx, ry, tilt_x, tilt_y, base_idx=2):
        # Outline and body of large crinkled rhubarb leaf
        for y in range(cy - ry - 2, cy + ry + 3):
            for x in range(cx - rx - 2, cx + rx + 3):
                nx = (x - cx) / float(rx)
                ny = (y - cy) / float(ry)
                # Slightly heart/fan shaped wave
                wave = 0.12 * math.sin(nx * 4.5 + tilt_x) + 0.08 * math.cos(ny * 4.0)
                dist = nx * nx + ny * ny + wave
                if dist <= 1.05:
                    if dist > 0.78:
                        c = leaf[0]
                    else:
                        # Shade from top-left light
                        lit = -nx * 0.55 - ny * 0.55 + (0.15 if tilt_x < 0 else -0.05)
                        if lit > 0.35:
                            c = leaf[min(6, base_idx + 3)]
                        elif lit > 0.08:
                            c = leaf[min(6, base_idx + 2)]
                        elif lit > -0.22:
                            c = leaf[min(6, base_idx + 1)]
                        else:
                            c = leaf[max(1, base_idx)]
                    put_px(img, x, y, c)
        # Main central vein
        steps = max(abs(rx), abs(ry))
        for i in range(-steps + 2, steps - 1):
            vx = int(round(cx + i * tilt_x * 0.45))
            vy = int(round(cy + i * tilt_y * 0.45))
            if 0 <= vx < 32 and 0 <= vy < 48:
                cur = img.getpixel((vx, vy))
                if cur[3] == 255 and cur != leaf[0]:
                    put_px(img, vx, vy, leaf[min(6, base_idx + 3)])

    # Back-most leaves fanning out
    draw_leaf(9, 8, 7, 5, -1.0, -0.7, base_idx=1)
    draw_leaf(22, 8, 7, 5, 1.0, -0.7, base_idx=1)
    draw_leaf(16, 6, 7, 5, 0.0, -1.0, base_idx=2)

    # Back rim of tall square wicker carrier (3/4 top plane visible around y=21..27)
    # Carrier footprint: x=7..24, top opening y=21..27, bottom base y=41..45
    # Interior dark cavity of carrier
    d.rectangle([8, 22, 23, 27], fill=wicker[0])
    d.rectangle([9, 23, 22, 26], fill=PALETTE["darkwood"][1])

    # Back rim top highlight
    d.line([(8, 21), (23, 21)], fill=wicker[0])
    d.line([(8, 22), (23, 22)], fill=wicker[4])
    put_px(img, 7, 22, wicker[0])
    put_px(img, 24, 22, wicker[0])

    # Thick crimson rhubarb stalks standing inside carrier and fanning slightly outward
    # Each stalk: (bottom_x, bottom_y, top_x, top_y, width)
    stalks = [
        (11, 25, 8, 11, 3, maple),
        (19, 25, 22, 11, 3, maple),
        (15, 25, 15, 9, 3, crimson),
        (12, 26, 10, 14, 3, crimson),
        (18, 26, 20, 14, 3, crimson),
        (15, 26, 15, 13, 3, crimson),
    ]

    for bx, by, tx, ty, w, ramp in stalks:
        height = max(1, by - ty)
        for step in range(height + 1):
            t = step / float(height)
            cx = int(round(bx + (tx - bx) * t))
            cy = int(round(by - step))
            # Stalk transitions to pale pink/greenish near very top/bottom
            for dx in range(-1, w - 1):
                px = cx + dx
                if dx == -1:
                    col = ramp[0]  # left dark outline
                elif dx == 0:
                    # Lit left/center ridge of crimson stalk
                    if t > 0.85:
                        col = pink[4]
                    elif t < 0.15:
                        col = pink[3]
                    else:
                        col = ramp[4]
                elif dx == 1:
                    if t > 0.85:
                        col = ramp[3]
                    else:
                        col = ramp[2]
                else:
                    col = ramp[0]
                put_px(img, px, cy, col)
            # Right dark edge of each stalk
            put_px(img, cx + w - 1, cy, ramp[0])

    # Foreground broad green rhubarb leaves tipping outward Left, Right, Front-Left, Front-Right
    draw_leaf(6, 13, 6, 5, -1.3, 0.3, base_idx=2)
    draw_leaf(25, 13, 6, 5, 1.3, 0.3, base_idx=2)
    draw_leaf(12, 11, 6, 4, -0.6, 0.5, base_idx=3)
    draw_leaf(20, 12, 6, 4, 0.7, 0.5, base_idx=2)

    # Extra crisp leaf highlights & drooping tips so leaves read unmistakably
    for lx, ly, c in [
        (2, 14, leaf[0]), (2, 15, leaf[0]), (3, 14, leaf[5]), (4, 13, leaf[6]),
        (10, 10, leaf[6]), (11, 10, leaf[6]), (15, 4, leaf[6]), (16, 5, leaf[5]),
        (28, 14, leaf[3]), (29, 15, leaf[0]), (27, 13, leaf[4]),
        (19, 11, leaf[5]), (20, 11, leaf[5]),
    ]:
        put_px(img, lx, ly, c)

    # Tall square wicker carrier front & slight 3/4 side bevel
    # Carrier body spans y=25..44, x=7..24
    # Left pillar/edge x=7, front face x=8..21, right shaded side face x=22..24
    # First draw outer outline of carrier
    d.rectangle([7, 23, 24, 43], outline=wicker[0])
    # Slightly rounded/stepped bottom corners for 3/4 square perspective
    put_px(img, 7, 43, (0, 0, 0, 0))
    put_px(img, 24, 43, (0, 0, 0, 0))
    d.line([(8, 44), (23, 44)], fill=wicker[0])
    put_px(img, 8, 43, wicker[0])
    put_px(img, 23, 43, wicker[0])

    # Fill front wicker weave (x=8..20, y=27..43)
    for y in range(27, 44):
        for x in range(8, 21):
            # Checkerboard basket weave texture with top-left lighting
            in_left_light = x <= 12
            if (y - 27) % 2 == 0:
                # Horizontal reed row
                if (x + y) % 4 == 0:
                    c = wicker[1]
                elif in_left_light:
                    c = wicker[5] if (x % 2 == 0) else wicker[4]
                else:
                    c = wicker[4] if (x % 2 == 0) else wicker[3]
            else:
                # Vertical cross weave row
                if (x % 3 == 0):
                    c = wicker[2]
                elif in_left_light:
                    c = straw[4] if (x % 2 == 1) else wicker[4]
                else:
                    c = wicker[3] if (x % 2 == 1) else wicker[2]
            if y >= 41:
                # Darken near base
                c = wicker[2] if c in (wicker[4], wicker[5], straw[4]) else wicker[1]
            put_px(img, x, y, c)

    # Corner vertical wooden post highlight at x=8..9 and x=20
    for y in range(27, 43):
        put_px(img, 8, y, wicker[5] if y % 3 != 0 else wicker[4])
        put_px(img, 20, y, wicker[3] if y % 2 == 0 else wicker[2])

    # Shaded right plane of the square wicker carrier (x=21..23, y=25..43)
    for y in range(25, 43):
        for x in range(21, 24):
            if x == 21:
                c = wicker[2] if y % 2 == 0 else wicker[1]
            elif x == 22:
                c = wicker[2] if (y + 1) % 2 == 0 else wicker[1]
            else:
                c = wicker[1]
            put_px(img, x, y, c)

    # Front braided rim of square wicker basket (y=25..27, x=7..24) - 3/4 perspective lip
    d.rectangle([7, 25, 21, 27], outline=wicker[0], fill=wicker[4])
    for x in range(8, 21):
        put_px(img, x, 25, wicker[6] if x % 2 == 0 else wicker[5])
        put_px(img, x, 26, wicker[4] if x % 2 == 0 else wicker[3])
    # Right side rim slope (x=21..24, y=23..26)
    put_px(img, 22, 24, wicker[4])
    put_px(img, 23, 23, wicker[3])
    put_px(img, 22, 25, wicker[2])
    put_px(img, 23, 24, wicker[2])
    # Left side rim slope (x=7..8, y=23..25)
    put_px(img, 8, 23, wicker[5])
    put_px(img, 8, 24, wicker[6])

    # Bottom braided foot rim (y=42..43)
    for x in range(8, 21):
        put_px(img, x, 42, wicker[3] if x % 2 == 0 else wicker[2])
        put_px(img, x, 43, wicker[1])

    # Pale front carrying strap!
    # Anchored at top-left front post (x=9..10, y=27) and top-right front post (x=18..19, y=27),
    # looping down in a clear U-curve across the front face of the wicker carrier (down to y=39).
    # Also small brass/steel rivets at attachment points.
    strap_pts = [
        (9, 27), (9, 28), (9, 29), (9, 30), (9, 31), (10, 32), (10, 33),
        (10, 34), (11, 35), (11, 36), (12, 37), (13, 38), (14, 38),
        (15, 38), (16, 37), (17, 36), (17, 35), (18, 34), (18, 33),
        (18, 32), (19, 31), (19, 30), (19, 29), (19, 28), (19, 27),
    ]
    # Draw strap dark outline first (cream[0] / strap[0])
    for sx, sy in strap_pts:
        for ox in (-1, 0, 1, 2):
            for oy in (-1, 0, 1):
                put_px(img, sx + ox, sy + oy, cream[0])

    # Draw pale strap body (2px thick ribbon)
    for sx, sy in strap_pts:
        # Left pixel lighter, right pixel slightly shaded
        is_bottom = sy >= 37
        c1 = cream[6] if sx <= 14 and not is_bottom else cream[5]
        c2 = cream[5] if sx <= 14 else cream[3]
        put_px(img, sx, sy, c1)
        put_px(img, sx + 1, sy, c2)
        if is_bottom:
            put_px(img, sx, sy - 1, cream[6])

    # Buckle / stitching details & rivets at strap ends (y=27..28)
    put_px(img, 9, 27, PALETTE["steel"][5])
    put_px(img, 10, 27, cream[4])
    put_px(img, 19, 27, PALETTE["steel"][4])
    put_px(img, 20, 27, cream[3])
    # Small leather/canvas horizontal keeper loop on left strap
    put_px(img, 9, 31, cream[3])
    put_px(img, 10, 31, cream[2])

    return img


def draw_garlic_plait_stand():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    oak = PALETTE["wood"]
    dark_oak = PALETTE["darkwood"]
    garlic = PALETTE["white"]
    husk = PALETTE["kinari"]
    straw = PALETTE["straw"]
    shadow_c = PALETTE["asphalt"][0]
    shadow_c2 = PALETTE["asphalt"][1]

    # Contact shadow under 3-legged stand and resting front bulbs (y=27..30)
    draw_ellipse_filled(img, 16.0, 28.5, 12.0, 2.5, shadow_c2)
    draw_ellipse_filled(img, 16.0, 28.3, 10.0, 1.8, shadow_c)

    # Squat three-legged oak stand:
    # 1) Back-left leg (x=5..9, y=15..26) & Back-right leg (x=22..26, y=15..26)
    # 2) Thick round/oval oak top slab in 3/4 view (x=5..26, y=6..15 -> ~32% of sprite height!)
    # 3) Dark front central leg & projecting dark front foot at bottom center (x=13..18, y=15..29)

    # Draw back-left oak leg
    for i in range(11):
        ly = 15 + i
        lx = 8 - (i // 3)
        put_px(img, lx - 1, ly, oak[0])
        put_px(img, lx, ly, oak[4])
        put_px(img, lx + 1, ly, oak[3])
        put_px(img, lx + 2, ly, oak[1])
        put_px(img, lx + 3, ly, oak[0])
    # Back-left foot bottom cap
    for fx in range(4, 8):
        put_px(img, fx, 26, oak[0])

    # Draw back-right oak leg (more shaded)
    for i in range(11):
        ly = 15 + i
        lx = 22 + (i // 3)
        put_px(img, lx - 1, ly, oak[0])
        put_px(img, lx, ly, oak[3])
        put_px(img, lx + 1, ly, oak[2])
        put_px(img, lx + 2, ly, oak[1])
        put_px(img, lx + 3, ly, oak[0])
    for fx in range(24, 28):
        put_px(img, fx, 26, oak[0])

    # Horizontal stretcher brace between legs (y=20..21) for sturdy squat look
    d.rectangle([8, 20, 23, 21], fill=oak[2])
    d.line([(8, 19), (23, 19)], fill=oak[0])
    d.line([(8, 22), (23, 22)], fill=oak[0])

    # Squat oak stand top disc in 3/4 perspective:
    # Top plane ellipse: center (15.5, 9.5), rx=11.0, ry=4.5 (y=5..14)
    # Front slab thickness: 3px down (y=10..16)
    # Draw slab thickness first
    for dy in range(3, 0, -1):
        draw_ellipse_filled(img, 15.5, 9.5 + dy, 11.2, 4.6, oak[0])
    for y in range(10, 17):
        for x in range(4, 28):
            if img.getpixel((x, y))[3] == 255:
                # Edge check
                is_border = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1)):
                    if not (0 <= nx < 32 and 0 <= ny < 32) or img.getpixel((nx, ny))[3] == 0:
                        is_border = True
                        break
                if is_border:
                    put_px(img, x, y, oak[0])
                else:
                    # Front bevel shading: lighter left, darker right
                    if x < 11:
                        put_px(img, x, y, oak[4])
                    elif x < 18:
                        put_px(img, x, y, oak[3])
                    elif x < 23:
                        put_px(img, x, y, oak[2])
                    else:
                        put_px(img, x, y, oak[1])

    # Top plane of oak stand
    for y in range(4, 15):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.0
            dy = (y - 9.2) / 4.3
            dist = dx * dx + dy * dy
            if dist <= 1.0:
                if dist > 0.80:
                    put_px(img, x, y, oak[0])
                else:
                    # Wood grain rings + top-left lighting
                    grain = ((y * 3 + x // 4) % 4 == 0)
                    lit = -dx * 0.5 - dy * 0.5
                    if lit > 0.25:
                        c = oak[6] if not grain else oak[5]
                    elif lit > -0.15:
                        c = oak[5] if not grain else oak[4]
                    else:
                        c = oak[4] if not grain else oak[3]
                    put_px(img, x, y, c)

    # Dark front central leg & broad dark front foot (x=13..18, y=15..29)
    # Upper column under stand
    d.rectangle([13, 15, 18, 25], outline=dark_oak[0], fill=dark_oak[2])
    for y in range(16, 25):
        put_px(img, 14, y, dark_oak[4])
        put_px(img, 15, y, dark_oak[3])
        put_px(img, 16, y, dark_oak[2])
        put_px(img, 17, y, dark_oak[1])

    # Projecting dark front foot (3/4 block sticking forward at bottom center x=12..19, y=25..29)
    d.rectangle([12, 25, 19, 29], outline=dark_oak[0], fill=dark_oak[2])
    # Top plane of projecting dark front foot
    d.line([(13, 25), (18, 25)], fill=dark_oak[0])
    d.line([(13, 26), (16, 26)], fill=dark_oak[4])
    d.line([(17, 26), (18, 26)], fill=dark_oak[3])
    # Front face of dark front foot
    for x in range(13, 19):
        put_px(img, x, 27, dark_oak[3] if x < 16 else dark_oak[2])
        put_px(img, x, 28, dark_oak[2] if x < 16 else dark_oak[1])

    # Helper to draw a distinct, plump lobed white garlic bulb
    def draw_garlic_bulb(cx, cy, r_w, r_h, facing=0):
        # Outer dark husk/white outline
        for y in range(cy - r_h - 1, cy + r_h + 2):
            for x in range(cx - r_w - 1, cx + r_w + 2):
                nx = (x - cx) / max(0.5, float(r_w))
                ny = (y - cy) / max(0.5, float(r_h))
                # Plump bottom, slightly pinched top
                pinch = 1.0 - 0.18 * ny
                dist = (nx / max(0.6, pinch)) ** 2 + ny ** 2
                if dist <= 1.08:
                    if dist > 0.72:
                        # Outline: dark white/kinari ramp shade
                        c = garlic[0] if ny < 0.4 else husk[0]
                    else:
                        # Lobed vertical crease lines to read clearly as segmented garlic bulb!
                        is_crease = (abs(x - cx + facing) == 0 and ny > -0.4) or (abs(x - cx) == 2 and r_w >= 4 and ny > -0.2)
                        lit = -nx * 0.55 - ny * 0.55
                        if is_crease:
                            c = husk[2] if lit > 0 else garlic[1]
                        else:
                            if lit > 0.32:
                                c = garlic[6]
                            elif lit > 0.02:
                                c = garlic[5]
                            elif lit > -0.3:
                                c = garlic[4]
                            else:
                                c = garlic[2]
                    put_px(img, x, y, c)
        # Tiny root tuft or blush at bottom center of bulb
        put_px(img, cx, cy + r_h, husk[1])
        if r_w >= 3:
            put_px(img, cx - 1, cy - 1, garlic[6])

    # Braided golden straw / dried stem spine draped across top of oak stand connecting the two heavy plaits
    # Runs from left plait top (11, 8) across top center (15..16, 6..7) to right plait top (20, 8)
    braid_top = [
        (10, 9), (11, 8), (12, 7), (13, 7), (14, 6), (15, 6),
        (16, 6), (17, 7), (18, 7), (19, 8), (20, 9)
    ]
    for bx, by in braid_top:
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                put_px(img, bx + ox, by + oy, straw[0])
    for i, (bx, by) in enumerate(braid_top):
        put_px(img, bx, by, straw[5] if i % 2 == 0 else straw[4])
        put_px(img, bx, by + 1, straw[3] if i % 2 == 0 else straw[2])
    # Top tied loop knot in center of stand top
    put_px(img, 15, 5, straw[0])
    put_px(img, 16, 5, straw[0])
    put_px(img, 15, 6, straw[5])
    put_px(img, 16, 6, straw[4])

    # Braided straw stem cords hanging down front of stand for Left Plait & Right Plait
    for y in range(9, 25):
        lx = 10 + (y - 9) // 5
        rx = 21 - (y - 9) // 5
        for cx in (lx, rx):
            put_px(img, cx - 1, y, straw[0])
            put_px(img, cx, y, straw[4] if y % 2 == 0 else straw[3])
            put_px(img, cx + 1, y, straw[0])

    # Two heavy plaits of white garlic draping over the stand top and down the front,
    # converging inward slightly so the lowest lobed bulbs rest directly against the dark front foot (x=12..19, y=25..28)!

    # Upper bulbs resting on the top edge of the oak stand (3/4 drape over edge)
    draw_garlic_bulb(9, 9, 3, 2, facing=-1)
    draw_garlic_bulb(12, 8, 3, 2, facing=0)
    draw_garlic_bulb(19, 8, 3, 2, facing=0)
    draw_garlic_bulb(22, 9, 3, 2, facing=1)

    # Upper-mid alternating clustered bulbs hanging over front lip of stand
    draw_garlic_bulb(8, 13, 3, 3, facing=-1)
    draw_garlic_bulb(12, 13, 3, 3, facing=1)
    draw_garlic_bulb(19, 13, 3, 3, facing=-1)
    draw_garlic_bulb(23, 13, 3, 3, facing=1)

    # Mid-lower heavy bulbs in each plait
    draw_garlic_bulb(9, 18, 3, 3, facing=-1)
    draw_garlic_bulb(13, 18, 3, 3, facing=0)
    draw_garlic_bulb(18, 18, 3, 3, facing=0)
    draw_garlic_bulb(22, 18, 3, 3, facing=1)

    # Braided straw peek-through knots down the center of each plait
    for py in (11, 15, 20):
        put_px(img, 10, py, straw[4])
        put_px(img, 11, py + 1, straw[3])
        put_px(img, 21, py, straw[3])
        put_px(img, 20, py + 1, straw[2])

    # Lowest large lobed bulbs resting directly against the dark front foot!
    # Dark front foot is visible at x=13..18, y=25..29.
    # Place left lowest bulb at (11, 24) and right lowest bulb at (20, 24), plus inner resting bulbs at (13, 24) and (18, 24)
    # leaving the dark front foot clearly visible between/under them at x=14..17, y=25..29!
    draw_garlic_bulb(10, 23, 3, 3, facing=-1)
    draw_garlic_bulb(21, 23, 3, 3, facing=1)
    draw_garlic_bulb(12, 25, 3, 3, facing=0)
    draw_garlic_bulb(19, 25, 3, 3, facing=0)

    # Re-emphasize dark front foot center face & contact shadow where bulbs rest against it
    for y in range(26, 29):
        put_px(img, 15, y, dark_oak[3])
        put_px(img, 16, y, dark_oak[2])
    put_px(img, 14, 28, dark_oak[2])
    put_px(img, 17, 28, dark_oak[1])
    for x in range(13, 19):
        put_px(img, x, 29, dark_oak[0])

    return img


def draw_wrapped_toffee_log():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    board = PALETTE["wood"]
    cedar = PALETTE["cedar"]
    toffee_o = PALETTE["orange"]
    toffee_y = PALETTE["yellow"]
    floor_w = PALETTE["floorwood"]
    wrap = PALETTE["cream"]
    shadow_c = PALETTE["asphalt"][0]
    shadow_c2 = PALETTE["asphalt"][1]

    # Contact shadow under narrow wooden board (y=13..15, x=2..29)
    d.rectangle([3, 14, 28, 15], fill=shadow_c2)
    d.rectangle([4, 14, 27, 14], fill=shadow_c)
    put_px(img, 2, 14, shadow_c2)
    put_px(img, 29, 13, shadow_c2)

    # Narrow wooden board in 3/4 top-down perspective (slightly angled/foreshortened):
    # Near end on left-front, far end on right-back, or horizontal narrow board with clear top plane + front edge + right bevel.
    # Let's draw a crisp 3/4 narrow board spanning x=1..28, y=7..13:
    # Top plane: polygon from near-left (x=1..23, y=7..11) extending right to (x=27, y=6..10)
    # Front thickness: 2px tall front face (y=12..13) with wood grain and dark outline!
    board_top = [(2, 7), (26, 6), (28, 10), (1, 11)]
    d.polygon(board_top, fill=cedar[4], outline=board[0])

    # Shade board top plane cleanly with wood planks/grain
    for y in range(6, 12):
        for x in range(1, 29):
            c = img.getpixel((x, y))
            if c[3] == 255 and c != board[0]:
                grain = ((x + y * 3) % 7 == 0)
                if x < 10:
                    put_px(img, x, y, cedar[5] if not grain else cedar[4])
                elif x < 20:
                    put_px(img, x, y, cedar[4] if not grain else cedar[3])
                else:
                    put_px(img, x, y, cedar[3] if not grain else cedar[2])

    # Board front face thickness (y=11..13 across bottom of board)
    for x in range(1, 29):
        # Find lowest board_top pixel in column x
        bot_y = None
        for y in range(11, 5, -1):
            if img.getpixel((x, y))[3] == 255:
                bot_y = y
                break
        if bot_y is not None:
            put_px(img, x, bot_y, board[0])  # top-to-front crease/edge or clean bevel
            if 2 <= x <= 26:
                put_px(img, x, bot_y, cedar[5] if x < 12 else cedar[3])
            # Front vertical thickness (2px)
            f_col = board[4] if x < 12 else (board[3] if x < 22 else board[2])
            put_px(img, x, bot_y + 1, board[0] if x in (1, 28) else f_col)
            put_px(img, x, bot_y + 2, board[0])

    # Fix clean outer board corners
    put_px(img, 1, 11, board[0])
    put_px(img, 1, 12, board[0])
    put_px(img, 28, 10, board[0])
    put_px(img, 28, 11, board[0])

    # Thick amber toffee log lying on the narrow board!
    # Near end = left side (x=4..12): exposed glossy thick amber toffee cylinder + cream wrapper peeled back into flaps!
    # Middle section (x=11..21): thick log wrapped tightly in cream wax paper with folds.
    # Far end = right side (x=21..30): twisted tightly at x=21..23 and flaring out into a broad fan at x=23..30, y=1..10!

    # 1) Back flap of peeled cream wrapper behind near end of toffee log (x=5..12, y=2..5)
    back_peel = [(5, 4), (9, 2), (13, 3), (12, 6), (6, 6)]
    d.polygon(back_peel, fill=wrap[4], outline=wrap[0])
    put_px(img, 8, 3, wrap[6])
    put_px(img, 9, 3, wrap[6])
    put_px(img, 10, 3, wrap[5])
    put_px(img, 7, 4, wrap[5])

    # 2) Thick amber toffee log (exposed glossy near section x=4..13, y=4..10)
    # 3/4 cylinder: visible oval cross-section face at near-left end (x=4..7, y=4..10) + thick rounded top/front body (x=6..14, y=3..10)
    for y in range(3, 11):
        for x in range(4, 15):
            # Cylinder bounds tapering slightly in perspective toward right
            top_edge = 4 if x < 8 else 3
            bot_edge = 10
            if x == 4 and (y <= 4 or y >= 10):
                continue
            if y < top_edge or y > bot_edge:
                continue
            is_outline = (
                y == top_edge
                or y == bot_edge
                or x == 4
                or (x == 5 and (y == top_edge or y == bot_edge))
            )
            if is_outline:
                put_px(img, x, y, toffee_o[0])
            else:
                # Near flat/rounded cut end of amber toffee log (x=5..7) vs glossy top barrel (x=8..14)
                if x <= 7:
                    # Cut end face of rich amber toffee with swirl highlight
                    if (x, y) in ((5, 6), (6, 5), (6, 6)):
                        c = toffee_o[4]
                    elif y <= 7:
                        c = toffee_o[3]
                    else:
                        c = toffee_o[2]
                else:
                    # Glossy amber barrel: strong specular highlight strip along top-left!
                    if y == 4:
                        c = toffee_y[5] if x % 3 != 0 else toffee_o[5]
                    elif y == 5:
                        c = toffee_o[4]
                    elif y in (6, 7):
                        c = toffee_o[3]
                    elif y == 8:
                        c = toffee_o[2]
                    else:
                        c = toffee_o[1]
                put_px(img, x, y, c)

    # Extra caramel score lines / gloss specks on exposed amber toffee
    put_px(img, 9, 4, PALETTE["white"][6])
    put_px(img, 10, 4, toffee_y[5])
    put_px(img, 11, 5, toffee_o[5])
    put_px(img, 9, 7, floor_w[3])

    # 3) Wrapped middle section of the thick log (x=12..21, y=3..10)
    # Cream wrapper snugly hugging the thick cylinder, with diagonal fold edge where it peels back at x=11..14
    for y in range(3, 11):
        for x in range(12, 22):
            # Diagonal peel boundary on left: wrapper covers further left at bottom/middle, peeled open at top-left
            peel_x = 12 + (1 if y <= 5 else 0) + (1 if y == 4 else 0)
            if x < peel_x:
                continue
            top_y = 3
            bot_y = 10 if x < 19 else 9
            if y < top_y or y > bot_y:
                continue
            if y == top_y or y == bot_y or x == peel_x:
                # Peeled paper lip gets bright inner highlight next to dark outline
                if x == peel_x and top_y < y < bot_y:
                    put_px(img, x - 1, y, wrap[0])
                    put_px(img, x, y, wrap[6])
                else:
                    put_px(img, x, y, wrap[0])
            else:
                # Cylindrical shading on cream paper + subtle diagonal crinkle lines
                crinkle = ((x + y) % 5 == 0)
                if y == 4:
                    c = wrap[6] if not crinkle else wrap[5]
                elif y in (5, 6):
                    c = wrap[5] if not crinkle else wrap[4]
                elif y in (7, 8):
                    c = wrap[3] if not crinkle else wrap[2]
                else:
                    c = wrap[2]
                put_px(img, x, y, c)

    # 4) Front peeled-back cream wrapper curl drooping forward at near end (x=6..13, y=8..12)
    # Shows the underside/fold of the cream paper peeled down over the front edge of the log & board!
    front_peel = [
        (7, 10), (8, 9), (10, 8), (13, 8),
        (12, 11), (9, 12), (7, 11)
    ]
    d.polygon(front_peel, fill=wrap[4], outline=wrap[0])
    for px, py, pc in [
        (8, 10, wrap[6]), (9, 9, wrap[6]), (10, 9, wrap[5]), (11, 9, wrap[5]),
        (9, 10, wrap[5]), (10, 10, wrap[4]), (11, 10, wrap[3]),
        (8, 11, wrap[4]), (9, 11, wrap[3]), (10, 11, wrap[2]),
    ]:
        put_px(img, px, py, pc)

    # 5) Tight candy-wrapper twist neck at far end (x=21..23, y=5..8)
    for y in range(4, 9):
        for x in range(21, 24):
            if y in (4, 8):
                put_px(img, x, y, wrap[0])
            elif y == 5:
                put_px(img, x, y, wrap[5] if x == 22 else wrap[3])
            elif y == 6:
                put_px(img, x, y, wrap[2] if x == 22 else wrap[4])
            else:
                put_px(img, x, y, wrap[1])
    # Pinch top/bottom of twist so neck is narrow and unmistakable!
    put_px(img, 22, 4, (0, 0, 0, 0))
    put_px(img, 22, 5, wrap[0])
    put_px(img, 22, 8, (0, 0, 0, 0))
    put_px(img, 22, 7, wrap[0])
    put_px(img, 22, 6, wrap[5])

    # 6) Broad pleated fan of cream wrapper at far right end (x=23..30, y=1..10)
    # Flares out wide vertically (9-10px tall!) from the 3px narrow twist neck at x=22!
    fan_poly = [
        (23, 5), (26, 2), (29, 1), (30, 3),
        (30, 6), (30, 9), (28, 10), (25, 9), (23, 7)
    ]
    d.polygon(fan_poly, fill=wrap[4], outline=wrap[0])

    # Radiating fan pleats & crisp top-left highlights inside the broad fan
    for y in range(2, 10):
        for x in range(24, 30):
            cur = img.getpixel((x, y))
            if cur[3] == 255 and cur != wrap[0]:
                # Angle from twist origin (22, 6) creates pleated folds!
                dy = y - 6
                dx = max(1, x - 22)
                if dy <= -2:
                    c = wrap[6] if (x + y) % 2 == 0 else wrap[5]
                elif dy == -1:
                    c = wrap[3]  # pleat valley crease
                elif dy == 0:
                    c = wrap[6] if x < 29 else wrap[5]  # central bright pleat ridge
                elif dy == 1:
                    c = wrap[2]  # lower pleat valley crease
                elif dy == 2:
                    c = wrap[5] if x < 28 else wrap[4]  # lower pleat ridge
                else:
                    c = wrap[3]
                put_px(img, x, y, c)

    # Scalloped/notched outer fan edge on right (x=30) so it reads like pleated wax paper
    put_px(img, 30, 4, wrap[0])
    put_px(img, 29, 4, wrap[3])
    put_px(img, 30, 7, wrap[0])
    put_px(img, 29, 7, wrap[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-rhubarb-umbrella-basket": (draw_rhubarb_umbrella_basket, (32, 48)),
        "fa-market-garlic-plait-stand": (draw_garlic_plait_stand, (32, 32)),
        "fa-market-wrapped-toffee-log": (draw_wrapped_toffee_log, (32, 16)),
    }

    for sprite_id, (builder, expected_size) in sprites.items():
        img = builder()
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()