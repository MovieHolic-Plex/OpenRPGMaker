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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def iround(v):
    return int(math.floor(v + 0.5))


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0) or (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{name}: illegal RGB {(r, g, b)} at ({x}, {y})")


def draw_bent_copper_bathtub():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cop = PAL["orange"]
    cha = PAL["cha"]
    iron = PAL["kuro"]
    sh_core = PAL["ink"][0]
    sh_soft = PAL["asphalt"][1]

    # Grounded contact shadow beneath tub belly and intact black feet
    draw.rectangle([9, 28, 38, 29], fill=sh_soft)
    draw.rectangle([8, 29, 17, 30], fill=sh_soft)
    draw.rectangle([30, 29, 39, 30], fill=sh_soft)
    draw.rectangle([10, 28, 16, 29], fill=sh_core)
    draw.rectangle([31, 28, 37, 29], fill=sh_core)
    draw.rectangle([16, 27, 31, 28], fill=sh_core)

    # Rim and buckled body column profiles
    y_back = {}
    y_front = {}
    y_bot = {}

    for x in range(3, 45):
        nx = (x - 23.5) / 20.5
        dy = 6.2 * math.sqrt(max(0.0, 1.0 - nx * nx))
        y_back[x] = iround(9.5 - dy)
        if 17 <= x <= 31:
            # Deep inward V-buckle centered at x=24
            y_front[x] = 9 + abs(x - 24)
        else:
            y_front[x] = min(16, iround(10.0 + dy))

    for x in range(4, 44):
        nx_b = (x - 23.5) / 19.8
        rad = math.sqrt(max(0.0, 1.0 - nx_b * nx_b))
        yb = iround(13.0 + 13.2 * (rad ** 0.75))
        if 19 <= x <= 29:
            pinch = max(0, 3 - abs(x - 24) // 2)
            yb -= pinch
        y_bot[x] = yb

    # 1. Hollow copper tub interior (top plane visible ~40% of height)
    for x in range(4, 44):
        yt = y_back[x] + 2
        yb_in = y_front[x]
        for y in range(yt, yb_in + 1):
            # Inside hollow basin: left wall blocked from top-left light, right wall catches warm bounce
            if x < 14:
                col = cha[0] if y < yt + 3 else cha[1]
            elif x < 24:
                if x >= 20 and y >= yb_in - 2:
                    # Shadow pushed inward by buckled wall
                    col = cha[0]
                else:
                    col = cha[1] if (x + y) % 5 != 0 else cop[0]
            elif x < 35:
                col = cop[1] if y < yt + 4 else cha[1]
            else:
                col = cop[2] if y < yt + 4 else cop[1]
            put(img, x, y, col)

    # Subtle dark drain ring on tub floor (left-inner side)
    put(img, 12, 12, cha[0])
    put(img, 13, 12, iron[2])
    put(img, 14, 12, cha[0])
    put(img, 13, 13, cha[0])

    # 2. Back and side rolled copper lip (3px thick)
    for x in range(3, 45):
        yt = y_back[x]
        put(img, x, yt, cop[0])
        if x < 18:
            top_c = cop[5] if 7 <= x <= 13 else cop[4]
        elif x < 33:
            top_c = cop[4] if x < 26 else cop[3]
        else:
            top_c = cop[3] if x < 40 else cop[2]
        put(img, x, yt + 1, top_c)
        if yt + 2 < y_front[x]:
            inner_lip = cop[0] if x < 22 else cop[1]
            put(img, x, yt + 2, inner_lip)

    # 3. Front copper exterior wall with sharp inward V-buckle shading
    for x in range(4, 44):
        yf_start = y_front[x] + 2
        yb = y_bot[x]
        for y in range(yf_start, yb + 1):
            is_border = (
                x == 4
                or x == 43
                or y == yb
                or (x > 4 and y > y_bot[x - 1])
                or (x < 43 and y > y_bot[x + 1])
            )
            if is_border:
                put(img, x, y, cop[0])
                continue

            # Under-lip shadow directly beneath rolled rim
            if y == yf_start:
                put(img, x, y, cop[0] if x >= 17 else cop[1])
                continue

            # Surface shading: cylinder lobes + sharp concave V-dent planes
            if x <= 7:
                c = cop[2]
            elif x <= 13:
                c = cop[4] if (9 <= x <= 11 and y < yb - 2) else cop[3]
            elif x <= 16:
                # Outer left fold ridge before buckle
                c = cop[4] if x == 16 else cop[3]
            elif x <= 23:
                # Left inner slope of V-buckle turns away from top-left light -> deep shadow
                if x >= 22:
                    c = cop[0] if x == 23 and y % 2 == 0 else cop[1]
                else:
                    c = cop[1] if x >= 19 else cop[2]
            elif x == 24:
                # Central sharp buckled crease line
                c = cop[0]
            elif x <= 29:
                # Right inner slope of V-buckle faces top-left light -> bright planar reflection
                if x in (25, 26):
                    c = cop[5] if (x == 25 and y < yf_start + 5) else cop[4]
                else:
                    c = cop[3]
            elif x <= 32:
                # Outer right fold ridge turning around right lobe
                c = cop[2] if x == 32 else cop[3]
            elif x <= 38:
                c = cop[2] if y < yb - 2 else cop[1]
            else:
                c = cop[1]

            # Subtle hammered copper texture / horizontal seam band
            if y == yb - 1 and c in (cop[3], cop[4]):
                c = cop[2]
            elif (x * 3 + y * 5) % 13 == 0 and c == cop[3]:
                c = cop[4]

            put(img, x, y, c)

    # 4. Front rolled copper lip pulled into deep V
    for x in range(3, 45):
        yf = y_front[x]
        # Inner edge of front lip
        if x not in (3, 44):
            put(img, x, yf, cop[0])

        # Rolled top crown of front lip
        if x in (3, 44):
            put(img, x, yf, cop[0])
            put(img, x, yf + 1, cop[3] if x == 3 else cop[1])
            put(img, x, yf + 2, cop[0])
        else:
            if 6 <= x <= 16:
                crown = cop[5] if 9 <= x <= 14 else cop[4]
            elif 17 <= x <= 23:
                # V-slope pulled inward away from light
                crown = cop[2] if x <= 21 else cop[1]
            elif x == 24:
                # Deep V pinch vertex
                crown = cop[2]
            elif 25 <= x <= 30:
                # V-slope facing top-left light
                crown = cop[5] if x in (25, 26) else cop[4]
            elif 31 <= x <= 37:
                crown = cop[3]
            else:
                crown = cop[2]
            put(img, x, yf + 1, crown)
            # Outer lip bevel / outline
            lower_lip = cop[0] if (x >= 36 or 18 <= x <= 24) else cop[1]
            if x in (4, 43):
                lower_lip = cop[0]
            put(img, x, yf + 2, lower_lip)

    # 5. Two intact black cast-iron claw feet below the buckled front
    def draw_black_foot(x0, splay_dir):
        # Mounting scroll bracket gripping lower tub wall (y=24..26)
        for dx in range(5):
            for dy_f in range(3):
                px, py = x0 + dx, 24 + dy_f
                if dy_f == 0 and dx in (0, 4):
                    continue
                if dx == 0 or dx == 4 or dy_f == 0:
                    put(img, px, py, iron[0])
                elif dx == 1 and dy_f == 1:
                    put(img, px, py, iron[3])
                else:
                    put(img, px, py, iron[2] if dx <= 2 else iron[1])
        # Ankle and splayed claw ball on ground (y=27..29)
        ax = x0 + (0 if splay_dir < 0 else 1)
        for dx in range(4):
            px = ax + dx
            col27 = iron[0] if dx in (0, 3) else (iron[3] if dx == 1 else iron[1])
            put(img, px, 27, col27)
        cx0 = x0 + (-1 if splay_dir < 0 else 1)
        for dx in range(5):
            px = cx0 + dx
            put(img, px, 28, iron[0] if dx in (0, 4) else (iron[3] if dx == 1 else iron[2]))
            put(img, px, 29, iron[0])

    draw_black_foot(11, -1)
    draw_black_foot(32, 1)

    return img


def make_star_poly(cx, cy, r_out, r_in):
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def draw_thick_star_trivet(img, cx, cy, r_out, r_in, r_hole, y_clip, shade_bias=0):
    st = PAL["steel"]
    poly_front = make_star_poly(cx, cy, r_out, r_in)
    # Extruded 3/4 back-top layers for thick forged iron edge
    poly_back1 = make_star_poly(cx - 0.5, cy - 1.0, r_out, r_in)
    poly_back2 = make_star_poly(cx - 0.8, cy - 1.7, r_out, r_in)

    front_set = set()
    thick_set = set()

    for y in range(1, y_clip + 1):
        for x in range(1, 31):
            px, py = x + 0.5, y + 0.5
            d_front = math.hypot(px - cx, py - cy)
            in_f = point_in_poly(px, py, poly_front) and (d_front >= r_hole)

            d_b1 = math.hypot(px - (cx - 0.5), py - (cy - 1.0))
            in_b1 = point_in_poly(px, py, poly_back1) and (d_b1 >= r_hole)

            d_b2 = math.hypot(px - (cx - 0.8), py - (cy - 1.7))
            in_b2 = point_in_poly(px, py, poly_back2) and (d_b2 >= r_hole)

            if in_f:
                front_set.add((x, y))
            elif in_b1 or in_b2:
                thick_set.add((x, y))

    solid = front_set | thick_set

    # 1px dark iron outline (steel[0]) around trivet above slot line
    outline = set()
    for (x, y) in solid:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < 32 and 0 <= ny <= y_clip and (nx, ny) not in solid:
                outline.add((nx, ny))

    for (x, y) in outline:
        put(img, x, y, st[0])

    # Shade 3D top/left thickness plane
    for (x, y) in thick_set:
        if x <= cx + 1 and y <= cy:
            col = st[5] if shade_bias == 0 else st[4]
        else:
            col = st[4] if shade_bias == 0 else st[3]
        put(img, x, y, col)

    # Shade front vertical iron face
    for (x, y) in front_set:
        # Highlight bevel adjacent to top-left thickness plane
        on_top_bevel = ((x, y - 1) in thick_set) or ((x - 1, y) in thick_set)
        dx = x - cx
        dy = y - cy
        if on_top_bevel and dx < 3:
            idx = 4 - shade_bias
        elif dx + dy < -2:
            idx = 3 - shade_bias
        elif dx + dy < 4:
            idx = 2 - shade_bias
        else:
            idx = 1
        idx = max(1, min(5, idx))
        # Textured cast-iron speckle
        if (x * 7 + y * 3) % 11 == 0 and idx >= 2:
            idx = min(4, idx + 1)
        put(img, x, y, st[idx])


def draw_trivet_rack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wd = PAL["wood"]
    sh_core = PAL["ink"][0]
    sh_soft = PAL["asphalt"][1]

    # Grounded contact shadow under wooden rack feet
    draw.rectangle([4, 29, 27, 30], fill=sh_soft)
    draw.rectangle([5, 29, 10, 30], fill=sh_core)
    draw.rectangle([21, 29, 26, 30], fill=sh_core)
    draw.rectangle([9, 28, 22, 29], fill=sh_core)

    # 1. Back rail & top plane base of wooden slot rack (x=3..28, y=12..21)
    # Back rail top plane (y=12..13)
    draw.rectangle([3, 12, 28, 13], fill=wd[0])
    for x in range(4, 28):
        put(img, x, 13, wd[5] if x < 20 else wd[4])

    # Rear slot trough (y=14..15)
    draw.rectangle([3, 14, 28, 15], fill=wd[0])
    for x in range(6, 26):
        put(img, x, 14, wd[1])
        put(img, x, 15, wd[0])

    # 2. Rear thick star-shaped iron trivet standing edgewise in rear slot (y <= 15)
    draw_thick_star_trivet(img, cx=12.5, cy=11.8, r_out=7.9, r_in=4.1, r_hole=1.9, y_clip=15, shade_bias=1)

    # 3. Middle wooden slot divider rail (y=16..17) & front slot trough (y=18..19)
    for x in range(5, 27):
        put(img, x, 16, wd[0])
        put(img, x, 17, wd[5] if x < 18 else wd[4])
    for x in range(6, 26):
        put(img, x, 18, wd[1])
        put(img, x, 19, wd[0])

    # Left and right slotted wooden cheek posts top plane (x=3..5 and x=26..28, y=12..21)
    for y in range(12, 22):
        # Left cheek post
        put(img, 3, y, wd[0])
        if y in (12, 21):
            put(img, 4, y, wd[0])
            put(img, 5, y, wd[0])
        elif y in (15, 19):
            # Visible mortise slot notches on inner cheek edge
            put(img, 4, y, wd[5])
            put(img, 5, y, wd[1])
        else:
            put(img, 4, y, wd[6] if y == 13 else wd[5])
            put(img, 5, y, wd[4])

        # Right cheek post
        put(img, 28, y, wd[0])
        if y in (12, 21):
            put(img, 26, y, wd[0])
            put(img, 27, y, wd[0])
        elif y in (15, 19):
            put(img, 26, y, wd[1])
            put(img, 27, y, wd[4])
        else:
            put(img, 26, y, wd[3])
            put(img, 27, y, wd[4])

    # 4. Front thick star-shaped iron trivet standing edgewise in front slot (y <= 19)
    draw_thick_star_trivet(img, cx=18.8, cy=15.6, r_out=8.0, r_in=4.2, r_hole=1.9, y_clip=19, shade_bias=0)

    # 5. Front wooden board top bevel (y=20..21) and front face (y=22..29)
    for x in range(3, 29):
        if x in (3, 28):
            put(img, x, 20, wd[0])
            put(img, x, 21, wd[0])
        else:
            put(img, x, 20, wd[0])
            top_c = wd[6] if x < 14 else (wd[5] if x < 23 else wd[4])
            put(img, x, 21, top_c)

    for y in range(22, 30):
        for x in range(3, 29):
            # Cutout arch under center of rack at y=28..29 leaving two sturdy feet
            if y == 29 and (x < 4 or x > 27 or 9 <= x <= 22):
                continue
            if y == 28 and 9 <= x <= 22:
                put(img, x, y, wd[0])
                continue
            if y == 29:
                put(img, x, y, wd[0])
                continue
            if x in (3, 28) or (y == 28 and x in (4, 8, 23, 27)):
                put(img, x, y, wd[0])
                continue

            # Vertical end-post joint seams at x=5 and x=26
            if x == 5:
                put(img, x, y, wd[2] if y > 22 else wd[3])
                continue
            if x == 26:
                put(img, x, y, wd[1])
                continue

            # Front plank wood grain and top-left directional shading
            if y == 22:
                col = wd[5] if x < 18 else wd[4]
            elif x < 4:
                col = wd[4]
            elif x > 26:
                col = wd[2]
            else:
                base_idx = 4 if x < 17 else (3 if x < 23 else 2)
                # Horizontal wood grain streaks
                if (y == 24 and 8 <= x <= 19) or (y == 26 and 12 <= x <= 24):
                    base_idx = max(1, base_idx - 1)
                elif y == 23 and 7 <= x <= 14:
                    base_idx = min(5, base_idx + 1)
                col = wd[base_idx]
            put(img, x, y, col)

    # Dark wooden mortise dowel pins on front face
    put(img, 7, 24, wd[1])
    put(img, 7, 26, wd[1])
    put(img, 24, 24, wd[0])
    put(img, 24, 26, wd[0])

    return img


def draw_wire_brush_head(img, cx, cy, angle_deg, half_w, top_d, bristle_h, block_h, light_shift=0):
    st = PAL["steel"]
    wd = PAL["wood"]

    rad = math.radians(angle_deg)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)

    bristle_top = set()
    bristle_front = set()
    wood_block = set()
    uv_map = {}

    for y in range(1, 22):
        for x in range(1, 31):
            dx = (x + 0.5) - cx
            dy = (y + 0.5) - cy
            # Inverse rotate into brush-local coordinates
            u = dx * cos_a + dy * sin_a
            v = -dx * sin_a + dy * cos_a

            if -half_w <= u <= half_w and -top_d <= v < 0:
                bristle_top.add((x, y))
                uv_map[(x, y)] = (u, v)
            elif -half_w <= u <= half_w and 0 <= v < bristle_h:
                bristle_front.add((x, y))
                uv_map[(x, y)] = (u, v)
            elif -(half_w + 0.45) <= u <= (half_w + 0.45) and bristle_h <= v < bristle_h + block_h:
                wood_block.add((x, y))
                uv_map[(x, y)] = (u, v)

    all_bristle = bristle_top | bristle_front
    all_solid = all_bristle | wood_block

    # Material-specific outlines: steel[0] around gray bristles, wood[0] around brush block
    for (x, y) in wood_block:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < 32 and 0 <= ny < 32 and (nx, ny) not in all_solid:
                put(img, nx, ny, wd[0])

    for (x, y) in all_bristle:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < 32 and 0 <= ny < 32 and (nx, ny) not in all_solid:
                put(img, nx, ny, st[0])

    # Render wooden brush backing collar
    for (x, y) in wood_block:
        u, v = uv_map[(x, y)]
        if v < bristle_h + 0.7:
            put(img, x, y, wd[0])
        elif u < -1.0:
            put(img, x, y, wd[4])
        elif u < 1.8:
            put(img, x, y, wd[3])
        else:
            put(img, x, y, wd[2])

    # Render 3/4 top plane of dense wire bristle tips
    for (x, y) in bristle_top:
        u, v = uv_map[(x, y)]
        col_i = int(math.floor((u + half_w) * 1.5))
        row_i = int(math.floor((v + top_d) * 1.5))
        if u < 0 and (col_i + row_i) % 3 == 0 and light_shift >= 0:
            c = st[6]
        elif (col_i + row_i) % 2 == 0:
            c = st[5 + min(0, light_shift)]
        else:
            c = st[4 + min(0, light_shift)]
        put(img, x, y, c)

    # Render rectangular front face with parallel vertical wire striations
    for (x, y) in bristle_front:
        u, v = uv_map[(x, y)]
        wire_col = int(math.floor(u + half_w + 0.2))
        is_ridge = (wire_col % 2 == 0)

        # Left-to-right directional lighting across rectangular bristle block
        if u < -half_w * 0.35:
            base = 4 if is_ridge else 3
        elif u < half_w * 0.35:
            base = 4 if is_ridge else 2
        else:
            base = 3 if is_ridge else 1

        base += light_shift
        # Crisp bright wire edge near top plane, slight shadow at ferrule base
        if v < 1.1 and is_ridge:
            base += 1
        elif v > bristle_h - 1.1:
            base -= 1

        base = max(1, min(6, base))
        put(img, x, y, st[base])


def draw_smiths_swarf_brush_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cop = PAL["orange"]
    blk = PAL["kuro"]
    cha = PAL["cha"]
    st = PAL["steel"]
    sh_core = PAL["ink"][0]
    sh_soft = PAL["asphalt"][1]

    # Grounded contact shadow beneath squat copper basket
    draw.rectangle([7, 28, 24, 29], fill=sh_soft)
    draw.rectangle([9, 29, 22, 30], fill=sh_soft)
    draw.rectangle([9, 28, 22, 29], fill=sh_core)

    # 1. Back half of blackened woven rim & dark swarf-filled basket interior (y=13..18)
    for x in range(4, 28):
        nx = (x - 15.5) / 11.5
        rad = math.sqrt(max(0.0, 1.0 - nx * nx))
        yb_center = 16.3 - 2.6 * rad
        yt = iround(yb_center - 1.0)
        yb = iround(yb_center + 1.2)
        for y in range(yt, yb + 1):
            if y == yt or x in (4, 27):
                put(img, x, y, blk[0])
            else:
                knot = (x + y) % 3
                if knot == 0:
                    put(img, x, y, blk[1])
                else:
                    put(img, x, y, blk[3] if x < 15 else blk[2])

    # Dark swarf interior pit
    for y in range(14, 19):
        for x in range(6, 26):
            nx = (x - 15.5) / 9.8
            ny = (y - 16.5) / 2.4
            if nx * nx + ny * ny <= 1.0:
                if (x * 5 + y * 3) % 11 == 0:
                    put(img, x, y, st[2])
                elif (x * 3 + y * 7) % 13 == 0:
                    put(img, x, y, cha[1])
                else:
                    put(img, x, y, blk[0] if y > 15 else blk[1])

    # 2. Three broad wire-brush heads fanning out with rectangular gray bristles
    # Left and right angled brush heads first, center tall upright brush head between/slightly forward
    draw_wire_brush_head(
        img, cx=7.0, cy=7.4, angle_deg=-21.0, half_w=2.9, top_d=1.9, bristle_h=6.8, block_h=2.4, light_shift=0
    )
    draw_wire_brush_head(
        img, cx=24.2, cy=7.4, angle_deg=21.0, half_w=2.9, top_d=1.9, bristle_h=6.8, block_h=2.4, light_shift=-1
    )
    draw_wire_brush_head(
        img, cx=15.5, cy=5.2, angle_deg=0.0, half_w=3.3, top_d=2.0, bristle_h=7.6, block_h=2.5, light_shift=0
    )

    # 3. Squat woven copper basket front body (y=17..28)
    half_widths = {
        17: 11,
        18: 11,
        19: 11,
        20: 12,
        21: 12,
        22: 12,
        23: 11,
        24: 11,
        25: 10,
        26: 9,
        27: 7,
        28: 5,
    }
    for y in range(17, 29):
        hw = half_widths[y]
        xl = 16 - hw
        xr = 15 + hw
        for x in range(xl, xr + 1):
            # Skip upper-middle zone above front rim curve so brush blocks sit inside basket
            nx_rim = (x - 15.5) / 11.5
            y_rim_front = 16.5 + 2.8 * math.sqrt(max(0.0, 1.0 - min(1.0, nx_rim * nx_rim)))
            if y < iround(y_rim_front):
                continue

            is_outline = (
                x == xl
                or x == xr
                or y == 28
                or (y < 28 and (x < 16 - half_widths[y + 1] or x > 15 + half_widths[y + 1]))
            )
            if is_outline:
                put(img, x, y, cop[0])
                continue

            # Over-under woven copper basket strips (2px tall courses, 3px staggered weave blocks)
            row = (y - 19) // 2
            stagger = (row % 2) * 2
            weave_pos = (x + stagger) % 3
            is_row_seam = ((y - 19) % 2 == 1)

            nx = (x - 15.5) / 11.5
            if nx < -0.25:
                shade = 3
            elif nx < 0.25:
                shade = 2
            else:
                shade = 1

            # Soot/shadow transition directly under blackened rim
            if y <= iround(y_rim_front) + 1:
                shade = max(0, shade - 1)
            elif y >= 26:
                shade = max(1, shade - 1)

            if weave_pos == 0:
                # Vertical weave tuck shadow
                shade = max(0, shade - 1)
            elif weave_pos == 1 and not is_row_seam and y < 26 and nx < 0.35:
                # Crown highlight on woven copper strip
                shade = min(4, shade + 1)
            elif is_row_seam and weave_pos == 2:
                shade = max(1, shade - 1)

            put(img, x, y, cop[shade])

    # 4. Front half of blackened woven rim wrapping cleanly across brush bases (y=16..20)
    for x in range(4, 28):
        nx = (x - 15.5) / 11.5
        rad = math.sqrt(max(0.0, 1.0 - nx * nx))
        yf_center = 16.5 + 2.8 * rad
        yt = iround(yf_center - 1.1)
        yb = iround(yf_center + 1.2)
        for y in range(yt, yb + 1):
            if x in (4, 27):
                put(img, x, y, blk[0])
            elif y == yt or y == yb:
                put(img, x, y, blk[0])
            else:
                # Braided soot-blackened copper rim texture
                braid = (x + y) % 4
                if braid == 0:
                    col = cha[1] if 8 <= x <= 20 else blk[1]
                elif braid == 1:
                    col = blk[3] if x < 17 else blk[2]
                elif braid == 2:
                    col = blk[2] if x < 21 else blk[1]
                else:
                    col = blk[1]
                put(img, x, y, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-bent-copper-bathtub", (48, 32), draw_bent_copper_bathtub()),
        ("fa-trivet-rack", (32, 32), draw_trivet_rack()),
        ("fa-smiths-swarf-brush-bin", (32, 32), draw_smiths_swarf_brush_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()