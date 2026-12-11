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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in RAMPS.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, color)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_gear_cookie(img, x0, y0, brightness=0):
    """Draw an 8x7 3/4 foreshortened golden gear-wheel cookie with notched edges and center hole."""
    yel = RAMPS["yellow"]
    wood = RAMPS["wood"]
    dwood = RAMPS["darkwood"]

    # 8x7 golden gear bitmap: 'G' = golden cookie, 'H' = center cog hole, '.' = notch/outside
    rows = [
        "...GG...",
        ".G.GG.G.",
        "..GGGG..",
        "GGGHHGGG",
        "..GGGG..",
        ".G.GG.G.",
        "...GG...",
    ]
    gold_pts = set()
    hole_pts = set()
    for gy, row in enumerate(rows):
        for gx, ch in enumerate(row):
            if ch == "G":
                gold_pts.add((gx, gy))
            elif ch == "H":
                hole_pts.add((gx, gy))

    thick_pts = {(gx, gy + 1) for (gx, gy) in gold_pts if (gx, gy + 1) not in gold_pts and (gx, gy + 1) not in hole_pts}
    solid_pts = gold_pts | thick_pts | hole_pts

    # 1px dark baked-crust outline & notches around every tooth
    outline_pts = set()
    for (sx, sy) in solid_pts:
        for nx, ny in ((sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)):
            if (nx, ny) not in solid_pts:
                outline_pts.add((nx, ny))

    for (ox, oy) in outline_pts:
        c = wood[0] if (oy >= 4 or ox >= 6) else yel[0]
        put(img, x0 + ox, y0 + oy, c)

    # 1px biscuit thickness underneath teeth/rim
    side_idx = max(1, min(5, 1 + brightness))
    for (tx, ty) in thick_pts:
        put(img, x0 + tx, y0 + ty, yel[side_idx])

    # Center cog hole
    for (hx, hy) in hole_pts:
        put(img, x0 + hx, y0 + hy, dwood[0])

    # Golden baked top surface with top-left light shading
    for (gx, gy) in gold_pts:
        s = gx + gy  # 1..12
        if s <= 4:
            idx = 5
        elif s <= 7:
            idx = 4
        elif s <= 9:
            idx = 3
        else:
            idx = 2
        idx = max(1, min(5, idx + brightness))
        put(img, x0 + gx, y0 + gy, yel[idx])


def draw_cog_pastry_tin():
    """32x32 open round biscuit tin in 3/4 view filled with golden gear cookies, copper lid leaning against it."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = RAMPS["steel"]
    orange = RAMPS["orange"]
    brick = RAMPS["brick"]
    ink = RAMPS["ink"]
    asphalt = RAMPS["asphalt"]

    cx = 11.0
    rx = 10.2
    ry = 4.9
    cy_top = 10.5
    cy_bot = 23.0

    # 1. Ground contact shadow under both the round tin and the leaning copper lid
    for y in range(25, 30):
        for x in range(1, 31):
            d_tin = ((x - 11.2) / 10.4) ** 2 + ((y - 24.4) / 4.8) ** 2
            d_lid = ((x - 26.8) / 3.8) ** 2 + ((y - 27.6) / 1.8) ** 2
            if d_tin <= 1.0 or d_lid <= 1.0:
                if d_tin <= 0.78 or d_lid <= 0.65:
                    put(img, x, y, ink[0])
                else:
                    put(img, x, y, asphalt[1])

    def rim_dy(x):
        u = (x - cx) / rx
        if abs(u) >= 1.0:
            return 0
        return int(round(ry * math.sqrt(max(0.0, 1.0 - u * u))))

    def shade_cylinder_pixel(x, y, y_front_rim, y_bottom):
        if x == 1 or x == 21 or y == y_bottom:
            return steel[0]
        # Cylindrical vertical shading (top-left light source)
        if x == 2:
            base = 3
        elif x in (3, 4):
            base = 4
        elif x in (5, 6, 7):
            base = 6 if (x == 6 and y <= y_front_rim + 4) else 5
        elif x in (8, 9, 10):
            base = 4
        elif x in (11, 12, 13, 14):
            base = 3
        elif x in (15, 16, 17):
            base = 2
        else:
            base = 1

        rel_y = y - y_front_rim
        # Rolled rim shadow immediately beneath front lip
        if rel_y == 1:
            return steel[max(1, base - 2)]
        # Decorative copper band around the tin wall
        if rel_y == 5:
            if x in (4, 5, 6, 7, 8):
                return orange[4]
            elif x in (2, 3, 9, 10, 11, 12, 13):
                return orange[3]
            elif x in (14, 15, 16, 17):
                return orange[2]
            else:
                return brick[1]
        if rel_y == 6:
            if x in (5, 11, 16):
                # Subtle copper rivets along the band
                return orange[5] if x == 5 else (orange[4] if x == 11 else orange[2])
            if x in (4, 6, 7, 8):
                return orange[3]
            elif x in (2, 3, 9, 10, 12, 13):
                return orange[2]
            elif x in (14, 15, 17):
                return brick[3]
            else:
                return brick[1]
        # Subtle base lip highlight
        if y == y_bottom - 1 and 3 <= x <= 15:
            return steel[min(5, base)]
        return steel[base]

    # 2. Tin cylindrical front wall
    for x in range(1, 22):
        dy = rim_dy(x)
        yf = int(round(cy_top)) + dy
        yb = int(round(cy_bot)) + dy
        for y in range(int(round(cy_top)), yb + 1):
            if y > yf:
                put(img, x, y, shade_cylinder_pixel(x, y, yf, yb))

    # 3. Tin open elliptical top rim & dark shadowed interior
    for y in range(4, 17):
        for x in range(1, 22):
            d_out = ((x - cx) / rx) ** 2 + ((y - cy_top) / (ry + 0.35)) ** 2
            d_in = ((x - cx) / (rx - 1.7)) ** 2 + ((y - (cy_top + 0.15)) / (ry - 1.15)) ** 2
            if d_in <= 1.0:
                # Deep shadowed tin interior with slight top-left light hitting far right inner wall
                if x >= 17 and y <= 12:
                    put(img, x, y, steel[2])
                elif x >= 14 and y <= 13:
                    put(img, x, y, steel[1])
                else:
                    put(img, x, y, steel[0])
            elif d_out <= 1.0:
                if d_out >= 0.84:
                    c = steel[1] if (x + y < 18) else steel[0]
                else:
                    if x <= 8 and y <= 11:
                        c = steel[6]
                    elif x <= 14:
                        c = steel[5]
                    elif x <= 18:
                        c = steel[4]
                    else:
                        c = steel[3]
                put(img, x, y, c)

    # 4. Golden notched gear-wheel cookies mounded inside the open tin
    draw_gear_cookie(img, 7, 4, brightness=-1)  # Deep back-center cookie cresting rim
    draw_gear_cookie(img, 3, 6, brightness=0)   # Mid-left gear cookie (center hole visible)
    draw_gear_cookie(img, 12, 6, brightness=0)  # Mid-right gear cookie (center hole visible)
    draw_gear_cookie(img, 7, 7, brightness=0)   # Front-center hero gear cookie (all 8 teeth visible)

    # 5. Re-establish the front half of the tin's rolled steel rim & front wall in front of the cookies
    for x in range(1, 22):
        dy = rim_dy(x)
        yf = int(round(cy_top)) + dy
        yb = int(round(cy_bot)) + dy
        # Front rolled rim lip (2px thick in center, tapering at sides)
        y_lip = yf - 1 if 4 <= x <= 18 else yf
        if y_lip >= 11:
            if x in (1, 21):
                lip_c = steel[0]
            elif x <= 9:
                lip_c = steel[6]
            elif x <= 14:
                lip_c = steel[5]
            elif x <= 18:
                lip_c = steel[4]
            else:
                lip_c = steel[3]
            put(img, x, y_lip, lip_c)
        if yf >= 11 and yf != y_lip:
            edge_c = steel[0] if x in (1, 21) else (steel[4] if x <= 11 else (steel[3] if x <= 16 else steel[1]))
            put(img, x, yf, edge_c)
        for y in range(yf + 1, yb + 1):
            put(img, x, y, shade_cylinder_pixel(x, y, yf, yb))

    # 6. Contact shadow cast by the leaning lid onto the right wall of the tin
    for y in range(9, 27):
        for x in range(18, 22):
            r, g, b, a = img.getpixel((x, y))
            if a == 255 and x >= 19:
                if x == 21:
                    put(img, x, y, steel[0])
                elif x == 20 and y >= 11:
                    put(img, x, y, steel[0] if y >= 16 else steel[1])

    # 7. Round copper lid leaning at an angle against the right side of the tin
    cx_lid = 25.8
    cy_lid = 18.0
    a_lid = 9.6
    b_lid = 3.5
    theta = math.radians(-14.0)
    ux, uy = math.sin(theta), -math.cos(theta)  # Bottom-to-top major axis
    vx, vy = math.cos(theta), math.sin(theta)   # Across-lean minor axis (pointing right)
    flange_shift = 1.7

    # 7a. Back copper flange lip of the leaning lid (resting against the tin)
    cx_fl = cx_lid - flange_shift * vx
    cy_fl = cy_lid - flange_shift * vy
    for y in range(7, 29):
        for x in range(19, 31):
            # Test union of swept flange cylinder between back circle and outer face
            in_flange = False
            best_tu = 0.0
            best_r2 = 9.0
            for step in (0.0, 0.35, 0.7, 1.0):
                scx = cx_fl + step * flange_shift * vx
                scy = cy_fl + step * flange_shift * vy
                dx = x - scx
                dy = y - scy
                tu = (dx * ux + dy * uy) / a_lid
                tv = (dx * vx + dy * vy) / b_lid
                r2 = tu * tu + tv * tv
                if r2 <= 1.0:
                    in_flange = True
                    if r2 < best_r2:
                        best_r2 = r2
                        best_tu = tu
            if in_flange:
                if best_r2 >= 0.80:
                    put(img, x, y, brick[0])
                else:
                    if best_tu > 0.35:
                        put(img, x, y, orange[2])
                    elif best_tu > -0.25:
                        put(img, x, y, orange[1])
                    else:
                        put(img, x, y, brick[1])

    # 7b. Outer circular copper face of the leaning lid
    for y in range(7, 29):
        for x in range(20, 31):
            dx = x - cx_lid
            dy = y - cy_lid
            tu = (dx * ux + dy * uy) / a_lid
            tv = (dx * vx + dy * vy) / b_lid
            r2 = tu * tu + tv * tv
            if r2 <= 1.0:
                sheen = tu - 0.45 * tv
                if r2 >= 0.80:
                    # Outer rim outline & bright top-left copper edge bevel
                    if tv < -0.15 and tu > -0.35:
                        c = orange[5] if tu > 0.25 else orange[4]
                    elif tv < 0.2 and tu > 0.55:
                        c = orange[3]
                    else:
                        c = brick[0]
                elif 0.46 <= r2 <= 0.62:
                    # Stamped concentric copper lid groove
                    if tv < 0.0 and tu > 0.0:
                        c = orange[1]
                    elif tv > 0.15 and tu < 0.1:
                        c = orange[4]
                    else:
                        c = orange[2]
                else:
                    # Domed metallic diagonal copper sheen
                    if 0.22 <= sheen <= 0.62:
                        c = orange[5] if 0.36 <= sheen <= 0.50 else orange[4]
                    elif sheen > 0.62 or (-0.22 <= sheen < 0.22):
                        c = orange[3]
                    elif -0.62 <= sheen < -0.22:
                        c = orange[2]
                    else:
                        c = brick[3] if tv < 0.3 else orange[1]
                put(img, x, y, c)

    # 7c. Small copper center handle/boss on the outer face of the lid
    put(img, 26, 17, orange[5])
    put(img, 27, 17, orange[3])
    put(img, 25, 18, brick[0])
    put(img, 26, 18, orange[2])
    put(img, 27, 18, brick[1])

    return img


def draw_granite_trundle():
    """48x32 low stone bed in 3/4 view with red blanket & pillow on top, small iron wheels at feet, no round shapes on front panel."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rng = random.Random(4207)

    pave = RAMPS["pavement"]
    conc = RAMPS["concrete"]
    steel = RAMPS["steel"]
    red = RAMPS["red"]
    cream = RAMPS["cream"]
    white = RAMPS["white"]
    ink = RAMPS["ink"]
    asphalt = RAMPS["asphalt"]

    # 1. Grounded contact shadow under the low bed and beneath the wheeled corner feet
    fill_rect(img, 8, 26, 39, 27, ink[0])
    fill_rect(img, 7, 28, 40, 28, asphalt[0])
    for x in (7, 40):
        put(img, x, 28, asphalt[1])
    # Contact shadow pads directly under left & right caster wheels
    fill_rect(img, 3, 29, 9, 29, asphalt[0])
    fill_rect(img, 4, 30, 8, 30, asphalt[1])
    put(img, 5, 30, ink[0])
    put(img, 6, 30, ink[0])
    put(img, 7, 30, ink[0])

    fill_rect(img, 38, 29, 44, 29, asphalt[0])
    fill_rect(img, 39, 30, 43, 30, asphalt[1])
    put(img, 40, 30, ink[0])
    put(img, 41, 30, ink[0])
    put(img, 42, 30, ink[0])

    # 2. Small iron caster wheels strictly under the left and right feet (y = 26..29)
    def draw_foot_wheel(wx):
        # Mounting plate & fork top at y = 26
        put(img, wx, 26, steel[0])
        put(img, wx + 1, 26, steel[4])
        put(img, wx + 2, 26, steel[3])
        put(img, wx + 3, 26, steel[2])
        put(img, wx + 4, 26, steel[0])
        # Caster fork & axle glint at y = 27
        put(img, wx, 27, steel[0])
        put(img, wx + 1, 27, steel[4])
        put(img, wx + 2, 27, steel[5])
        put(img, wx + 3, 27, steel[2])
        put(img, wx + 4, 27, steel[0])
        # Small iron roller tread at y = 28
        put(img, wx, 28, steel[0])
        put(img, wx + 1, 28, steel[3])
        put(img, wx + 2, 28, steel[2])
        put(img, wx + 3, 28, steel[1])
        put(img, wx + 4, 28, steel[0])
        # Rounded 3px wheel bottom outline at y = 29
        put(img, wx + 1, 29, steel[0])
        put(img, wx + 2, 29, steel[0])
        put(img, wx + 3, 29, steel[0])

    draw_foot_wheel(4)
    draw_foot_wheel(39)

    # 3. Back granite side rail (x = 8..39, y = 5..8)
    fill_rect(img, 8, 5, 39, 5, pave[0])
    for x in range(9, 39):
        top_c = pave[6] if x < 22 else pave[5]
        mid_c = pave[5] if x < 26 else pave[4]
        if x in (18, 30):
            # Straight vertical stone block joints
            top_c = pave[3]
            mid_c = pave[2]
        put(img, x, 6, top_c)
        put(img, x, 7, mid_c)
        put(img, x, 8, pave[1])

    # 4. Front granite side panel (x = 9..38, y = 19..25) — strictly straight masonry, NO round shapes
    for x in range(9, 39):
        put(img, x, 19, pave[6] if x < 18 else pave[5])  # Top stone bevel lip
        put(img, x, 20, pave[4] if x < 24 else pave[3])
        put(img, x, 21, pave[4] if x < 24 else pave[3])
        put(img, x, 22, pave[4] if x < 26 else pave[3])  # Straight horizontal chiseled ridge
        put(img, x, 23, pave[3] if x < 25 else pave[2])
        put(img, x, 24, pave[1])                         # Lower stone shadow bevel
        put(img, x, 25, pave[0])                         # Bottom granite outline

    # Subtle granite speckle (single linear horizontal 1px flecks, never circles) & straight vertical block seams
    for _ in range(14):
        sx = rng.randint(10, 37)
        sy = rng.choice((22, 23))
        if sx not in (16, 17, 27, 28, 34, 35):
            put(img, sx, sy, pave[2] if sx > 22 else pave[3])

    for jx in (16, 27, 34):
        for jy in range(19, 25):
            put(img, jx, jy, pave[1])
        put(img, jx + 1, 22, pave[5])

    # 5. Mattress / woven sheet exposed at head of bed (x = 9..19, y = 8..18)
    for y in range(8, 19):
        for x in range(9, 20):
            if y == 8:
                c = cream[0]
            elif x == 9:
                c = cream[2]  # Cast shadow from taller headboard
            elif y >= 17:
                c = cream[3]
            else:
                c = cream[4]
            put(img, x, y, c)
    fill_rect(img, 9, 18, 17, 18, cream[1])

    # 6. Plump pillow resting on top of the sheet on the left (x = 10..16, y = 7..16)
    # Soft pillow cast shadow on the sheet
    for y in range(9, 17):
        put(img, 17, y, cream[2])
    for x in range(11, 17):
        put(img, x, 17, cream[2])

    corners = {(10, 7), (16, 7), (10, 16), (16, 16)}
    for y in range(7, 17):
        for x in range(10, 17):
            if (x, y) in corners:
                continue
            is_border = (
                x == 10 or x == 16 or y == 7 or y == 16
                or (x == 11 and y in (8, 15) and False)
            )
            if is_border:
                put(img, x, y, cream[0])
            else:
                if x <= 13 and y <= 11:
                    c = white[6] if (x <= 12 and y <= 10) else cream[6]
                elif x <= 14 and y <= 13:
                    c = cream[5]
                elif x == 15 or y == 15:
                    c = cream[3] if (x == 15 and y >= 13) else cream[4]
                else:
                    c = cream[4]
                put(img, x, y, c)
    # Rounded corner outline pixels after corner trim
    for cx_p, cy_p in ((11, 8), (15, 8), (11, 15), (15, 15)):
        pass
    put(img, 11, 7, cream[0])
    put(img, 15, 7, cream[0])
    put(img, 10, 8, cream[0])
    put(img, 16, 8, cream[0])
    put(img, 10, 15, cream[0])
    put(img, 16, 15, cream[0])
    put(img, 11, 16, cream[0])
    put(img, 15, 16, cream[0])
    # Gentle pillow center crease
    put(img, 13, 11, cream[4])
    put(img, 13, 12, cream[4])

    # 7. Crisp folded turn-down sheet collar (x = 18..19, y = 8..19)
    put(img, 18, 8, cream[0])
    put(img, 19, 8, cream[0])
    for y in range(9, 19):
        put(img, 18, y, cream[5] if y <= 15 else cream[4])
        put(img, 19, y, cream[6] if y <= 14 else cream[5])
    put(img, 18, 19, cream[0])
    put(img, 19, 19, cream[0])

    # 8. Rust-red quilted blanket covering the top plane & draping 2px over the front rail (x = 20..38, y = 8..20)
    for y in range(8, 21):
        for x in range(20, 39):
            if x == 38 and y >= 19:
                continue
            if y == 8 or x == 20 or (x == 38 and y <= 18) or y == 20:
                put(img, x, y, red[0])
                continue

            if y <= 17:
                # Top horizontal plane of the quilted red blanket
                if x in (25, 30, 35):
                    # Quilted vertical channel seams
                    c = red[2] if y <= 15 else red[1]
                elif x in (26, 31, 36) and y <= 14:
                    # Puffed quilt rib highlight to the right of each seam
                    c = red[5] if y in (10, 11) and x < 36 else red[4]
                else:
                    if y <= 12 and x <= 33:
                        c = red[5] if (y == 10 and x in (22, 23, 27, 28)) else red[4]
                    elif y <= 15 and x <= 35:
                        c = red[3]
                    else:
                        c = red[2] if x >= 36 else red[3]
                # Subtle horizontal quilt stitch line
                if y == 13 and (x % 2 == 1) and x not in (25, 30, 35):
                    c = red[2]
                put(img, x, y, c)
            elif y == 18:
                # Rounded front shoulder catch-light where blanket turns down over mattress edge
                c = red[2] if x in (25, 30, 35) else (red[4] if x <= 31 else red[3])
                put(img, x, y, c)
            elif y == 19:
                # Draped front hem hanging over stone lip
                c = red[1] if (x in (25, 30, 35) or x >= 34) else red[2]
                put(img, x, y, c)

    # 1px shadow cast by the draped blanket hem onto the front granite panel at y = 21
    for x in range(20, 38):
        put(img, x, 21, pave[1])

    # 9. Squared granite Headboard (Left: x = 3..8, y = 3..25)
    fill_rect(img, 3, 3, 8, 25, pave[0])
    for y in range(13, 25):
        put(img, 8, y, pave[1])
    # Top plane of headboard (x = 4..7, y = 4..11)
    for y in range(4, 12):
        for x in range(4, 8):
            if x == 4 or y == 4:
                c = pave[6]
            elif x in (5, 6) and 6 <= y <= 9:
                c = pave[4]  # Recessed rectangular chisel groove
            else:
                c = pave[5]
            put(img, x, y, c)
    # Bright front horizontal chiseled edge of headboard (y = 12)
    put(img, 4, 12, conc[6])
    put(img, 5, 12, conc[6])
    put(img, 6, 12, pave[6])
    put(img, 7, 12, pave[5])
    # Front vertical pillar face of headboard (x = 4..7, y = 13..24)
    for y in range(13, 25):
        for x in range(4, 8):
            if y == 17 or y == 22:
                c = pave[1]
            elif y == 18:
                c = pave[5] if x == 4 else (pave[4] if x <= 6 else pave[3])
            else:
                if x == 4:
                    c = pave[4] if y < 21 else pave[3]
                elif x in (5, 6):
                    c = pave[3] if y < 21 else pave[2]
                else:
                    c = pave[2] if y < 21 else pave[1]
            put(img, x, y, c)

    # 10. Squared granite Footboard (Right: x = 39..44, y = 5..25 — 2px lower than headboard)
    fill_rect(img, 39, 5, 44, 25, pave[0])
    for y in range(8, 25):
        put(img, 39, y, pave[1])
    # Top plane of footboard (x = 40..43, y = 6..13)
    for y in range(6, 14):
        for x in range(40, 44):
            if x == 40 or (y == 6 and x <= 42):
                c = pave[6] if (x == 40 and y <= 9) else pave[5]
            elif x in (41, 42) and 8 <= y <= 11:
                c = pave[3]  # Recessed rectangular chisel groove
            else:
                c = pave[4]
            put(img, x, y, c)
    # Front horizontal chiseled edge of footboard (y = 14)
    put(img, 40, 14, pave[6])
    put(img, 41, 14, pave[6])
    put(img, 42, 14, pave[5])
    put(img, 43, 14, pave[4])
    # Front vertical pillar face of footboard (x = 40..43, y = 15..24, shaded slightly darker on right side)
    for y in range(15, 25):
        for x in range(40, 44):
            if y == 18 or y == 22:
                c = pave[1]
            elif y == 19:
                c = pave[4] if x == 40 else (pave[3] if x <= 42 else pave[2])
            else:
                if x == 40:
                    c = pave[3]
                elif x in (41, 42):
                    c = pave[2]
                else:
                    c = pave[1]
            put(img, x, y, c)

    # Unused ImageDraw touch check not needed, but ImageDraw is imported per contract
    _ = ImageDraw.Draw(img)
    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-cog-pastry-tin", 32, 32, draw_cog_pastry_tin()),
        ("fa-dwarven-granite-trundle", 48, 32, draw_granite_trundle()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()