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


def ramp(name):
    return [hex_to_rgba(c) for c in PALETTE[name]]


ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for shades in PALETTE.values()
    for c in shades
}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=col)


def poly(img, pts, col):
    draw = ImageDraw.Draw(img)
    draw.polygon(pts, fill=col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_cold_food_safe():
    """32x48 px: Upright russet food safe on four short feet, flat overhanging top,
    two broad black mesh front panels revealing pale rounds of bread."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    B = ramp("brick")      # 7 shades of russet
    K = ramp("kuro")       # black mesh & dark interior
    CR = ramp("cream")     # pale bread rounds
    ST = ramp("steel")     # small latch accent
    SH0 = hex_to_rgba(PALETTE["asphalt"][0])
    SH1 = hex_to_rgba(PALETTE["pavement"][0])

    # 1. Soft opaque contact shadow under the cabinet and four short feet
    rect(img, 3, 43, 28, 45, SH1)
    rect(img, 5, 43, 26, 45, SH0)
    hline(img, 2, 7, 45, SH1)
    hline(img, 24, 29, 45, SH1)
    hline(img, 3, 6, 46, SH0)
    hline(img, 25, 28, 46, SH0)
    put(img, 2, 46, SH1)
    put(img, 7, 46, SH1)
    put(img, 24, 46, SH1)
    put(img, 29, 46, SH1)

    # 2. Four short feet (two rear feet visible inset in 3/4 depth, two front feet in front)
    # Rear-left foot
    rect(img, 8, 42, 10, 44, B[0])
    vline(img, 9, 42, 43, B[2])
    # Rear-right foot
    rect(img, 21, 42, 23, 44, B[0])
    vline(img, 22, 42, 43, B[1])
    # Front-left foot
    rect(img, 3, 42, 6, 45, B[0])
    vline(img, 4, 42, 44, B[5])
    vline(img, 5, 42, 44, B[3])
    # Front-right foot
    rect(img, 25, 42, 28, 45, B[0])
    vline(img, 26, 42, 44, B[4])
    vline(img, 27, 42, 44, B[2])

    # 3. Main upright russet cabinet body (x=3..28, y=17..42)
    rect(img, 3, 17, 28, 42, B[0])
    rect(img, 4, 17, 27, 41, B[4])

    # Left lit vertical stile & right shaded vertical stile
    vline(img, 4, 18, 41, B[5])
    vline(img, 5, 18, 41, B[4])
    vline(img, 26, 18, 41, B[3])
    vline(img, 27, 18, 41, B[2])

    # Subtle wood grain ticks on vertical stiles
    for gy in (21, 27, 34, 39):
        put(img, 4, gy, B[6])
        put(img, 5, gy + 1, B[3])
        put(img, 26, gy, B[2])

    # Overhang cast shadow across upper cabinet rail
    hline(img, 4, 27, 17, B[1])
    hline(img, 4, 27, 18, B[3])
    hline(img, 4, 9, 18, B[4])

    # Middle divider rail (y=29..30) and bottom rail (y=41)
    hline(img, 4, 25, 29, B[5])
    hline(img, 23, 27, 29, B[4])
    put(img, 27, 29, B[2])
    hline(img, 4, 27, 30, B[3])
    put(img, 4, 30, B[5])
    put(img, 27, 30, B[2])

    hline(img, 4, 27, 41, B[3])
    hline(img, 4, 8, 41, B[4])
    hline(img, 24, 27, 41, B[2])

    # Helper to draw a broad black mesh panel revealing pale rounds of bread
    def draw_mesh_panel(y_top, loaves):
        # Outer black iron mesh frame (20x10 px: x=6..25, y=y_top..y_top+9)
        rect(img, 6, y_top, 25, y_top + 9, K[0])
        hline(img, 7, 25, y_top + 9, K[1])
        vline(img, 25, y_top + 1, y_top + 9, K[1])

        # Build an off-screen map for the interior behind the mesh (x=7..24, y=y_top+1..y_top+8)
        y0 = y_top + 1
        y1 = y_top + 8
        bread_map = {}

        for cx, cy, rx, ry in loaves:
            for py in range(y0, y1 + 1):
                for px in range(7, 25):
                    dx = (px - cx) / rx
                    dy = (py - cy) / ry
                    # Plump round boule sitting flat on the shelf floor y1
                    if dx * dx + dy * dy <= 1.0 and py <= y1:
                        # Top-left directional shading across the pale round loaf
                        light = -0.65 * dx - 0.75 * dy
                        if light > 0.42:
                            col = CR[6]
                        elif light > 0.05:
                            col = CR[5]
                        elif light > -0.38:
                            col = CR[4]
                        else:
                            col = CR[3]
                        # Small baker's score slash across top of boule
                        if abs((px - cx) + (py - (cy - 1.0))) < 0.55 and py <= cy:
                            col = CR[2]
                        bread_map[(px, py)] = col

        # Composite black mesh screen over the dark interior and pale bread rounds
        for py in range(y0, y1 + 1):
            for px in range(7, 25):
                is_wire = ((px + py) % 2 == 0)
                if (px, py) in bread_map:
                    if is_wire:
                        # Black mesh wire crossing directly in front of pale bread
                        put(img, px, py, K[0])
                    else:
                        # Pale bread visible through the mesh opening
                        put(img, px, py, bread_map[(px, py)])
                else:
                    if is_wire:
                        # Subtle top-left catchlight on black wire mesh
                        wire_col = K[2] if (px + py) < (16 + y0 + 5) else K[1]
                        put(img, px, py, wire_col)
                    else:
                        put(img, px, py, K[0])

    # Upper broad black mesh panel (y=19..28) with two pale rounds of bread
    draw_mesh_panel(19, [
        (11.0, 25.0, 3.6, 3.6),
        (19.5, 24.8, 3.9, 3.8),
    ])

    # Lower broad black mesh panel (y=31..40) with two pale rounds of bread
    draw_mesh_panel(31, [
        (11.3, 36.8, 3.9, 3.8),
        (19.8, 37.1, 3.5, 3.5),
    ])

    # Small steel turn-button latch on center wood rail
    put(img, 15, 29, ST[6])
    put(img, 16, 29, ST[4])
    put(img, 15, 30, ST[2])
    put(img, 16, 30, ST[0])

    # 4. Flat overhanging russet top (x=1..30, y=2..16)
    # 3/4 top plane occupies y=2..13 (~30% of sprite height) + front slab rim y=14..16
    rect(img, 1, 3, 30, 16, B[0])
    hline(img, 2, 29, 2, B[0])

    # Top horizontal wood plane (y=3..13)
    rect(img, 2, 3, 29, 13, B[4])
    rect(img, 2, 3, 18, 9, B[5])
    rect(img, 21, 9, 29, 13, B[3])

    # Top-left bright bevel highlight
    hline(img, 2, 26, 3, B[6])
    hline(img, 27, 29, 3, B[5])
    vline(img, 2, 3, 12, B[6])
    put(img, 2, 13, B[5])
    vline(img, 29, 4, 13, B[3])

    # Plank seams and subtle wood grain across the flat top
    hline(img, 3, 29, 6, B[2])
    hline(img, 3, 23, 7, B[5])
    hline(img, 4, 12, 7, B[6])

    hline(img, 3, 29, 10, B[2])
    hline(img, 3, 19, 11, B[5])

    hline(img, 8, 13, 5, B[4])
    hline(img, 19, 25, 8, B[3])
    hline(img, 10, 16, 12, B[3])

    # Overhanging front slab thickness (y=14..16)
    hline(img, 2, 22, 14, B[5])
    hline(img, 1, 8, 14, B[6])
    put(img, 1, 14, B[0])
    hline(img, 23, 29, 14, B[4])

    hline(img, 2, 12, 15, B[4])
    hline(img, 13, 24, 15, B[3])
    hline(img, 25, 29, 15, B[2])
    hline(img, 1, 30, 16, B[0])

    return img


def draw_trail_biscuit_tin():
    """32x32 px: Square blue tin sitting open on the floor with its hinged lid tipped upright,
    exposing chunky golden trail biscuits above a broad rolled silver front rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    BL = ramp("blue")      # blue painted tin
    ST = ramp("steel")     # silver rolled rim & hinges
    YL = ramp("yellow")    # chunky golden trail biscuits
    SH0 = hex_to_rgba(PALETTE["asphalt"][0])
    SH1 = hex_to_rgba(PALETTE["pavement"][0])

    # 1. Soft opaque contact shadow on floor
    hline(img, 3, 28, 29, SH1)
    hline(img, 4, 27, 30, SH1)
    hline(img, 5, 26, 30, SH0)

    # 2. Hinged blue lid tipped upright at the back (x=4..27, y=1..11)
    rect(img, 4, 2, 27, 11, BL[0])
    hline(img, 5, 26, 1, BL[0])

    # Top rolled edge of the upright blue lid
    hline(img, 5, 16, 2, BL[5])
    hline(img, 17, 24, 2, BL[4])
    hline(img, 25, 26, 2, BL[3])

    # Upright lid inner border
    vline(img, 5, 3, 10, BL[4])
    vline(img, 26, 3, 10, BL[1])
    hline(img, 6, 25, 3, BL[2])

    # Recessed stamped inner lid face with metallic blue sheen
    rect(img, 6, 4, 25, 10, BL[2])
    hline(img, 6, 24, 4, BL[1])
    vline(img, 6, 4, 9, BL[1])
    vline(img, 25, 5, 9, BL[4])
    for py in range(5, 10):
        for px in range(7, 25):
            s = px + py
            if 15 <= s <= 19:
                put(img, px, py, BL[3])
            elif s == 20 or s == 14:
                put(img, px, py, BL[2])
            if s == 17 and 5 <= py <= 8:
                put(img, px, py, BL[4])

    # 3. Open top mouth of the square tin & rolled silver side rims (y=11..18)
    hline(img, 4, 27, 11, ST[0])
    hline(img, 5, 26, 11, ST[3])
    rect(img, 5, 12, 26, 18, ST[0])

    # Two silver hinge knuckles along the back rim
    for hx in (7, 22):
        rect(img, hx, 10, hx + 2, 11, ST[0])
        put(img, hx + 1, 10, ST[6])
        put(img, hx + 1, 11, ST[4])

    # Helper for chunky golden trail biscuits (baked square/cushion hardtack biscuits)
    def draw_biscuit(x1, y1, x2, y2, dock_pts):
        # Outline with trimmed top corners for baked chunky look
        rect(img, x1, y1 + 1, x2, y2, YL[0])
        hline(img, x1 + 1, x2 - 1, y1, YL[0])

        # Chunky toasted vertical thickness edge (2px thick)
        for sy in (y2 - 2, y2 - 1):
            for sx in range(x1 + 1, x2):
                col = YL[2] if sx < (x1 + x2) // 2 else YL[1]
                put(img, sx, sy, col)

        # Golden top plane
        rect(img, x1 + 1, y1 + 1, x2 - 1, y2 - 3, YL[4])
        # Top-left light highlight & right-side golden warmth
        hline(img, x1 + 1, x2 - 2, y1 + 1, YL[5])
        vline(img, x1 + 1, y1 + 1, y2 - 3, YL[5])
        vline(img, x2 - 1, y1 + 2, y2 - 3, YL[3])
        hline(img, x1 + 2, x2 - 1, y2 - 3, YL[3])

        # Classic trail-biscuit docking pinholes & crumb highlight
        for dx, dy in dock_pts:
            put(img, dx, dy, YL[1])
            if dx + 1 < x2 - 1:
                put(img, dx + 1, dy, YL[5])

    # Pack 6 chunky golden trail biscuits mounding above the open rim (back-to-front)
    draw_biscuit(5, 10, 12, 16, [(7, 12), (9, 12)])
    draw_biscuit(18, 10, 26, 16, [(20, 12), (23, 12)])
    draw_biscuit(11, 9, 19, 15, [(13, 11), (16, 11)])

    draw_biscuit(5, 13, 13, 19, [(7, 15), (10, 15)])
    draw_biscuit(18, 13, 26, 19, [(20, 15), (23, 15)])
    draw_biscuit(11, 12, 19, 19, [(13, 14), (16, 14), (14, 15)])

    # Rolled silver left & right side rims framing the open tin mouth
    vline(img, 3, 12, 18, ST[0])
    put(img, 4, 11, ST[0])
    vline(img, 4, 12, 18, ST[6])
    vline(img, 5, 13, 18, ST[3])

    vline(img, 28, 12, 18, ST[0])
    put(img, 27, 11, ST[0])
    vline(img, 27, 12, 18, ST[4])
    vline(img, 26, 13, 18, ST[1])

    # 4. Broad rolled silver front rim (x=3..28, y=18..21)
    # Inner lip crease behind the front roll
    hline(img, 5, 26, 18, ST[1])
    put(img, 3, 18, ST[0])
    put(img, 4, 18, ST[5])
    put(img, 27, 18, ST[3])
    put(img, 28, 18, ST[0])

    # Top of broad cylindrical silver roll (y=19)
    put(img, 3, 19, ST[0])
    hline(img, 4, 18, 19, ST[6])
    hline(img, 19, 25, 19, ST[5])
    hline(img, 26, 27, 19, ST[4])
    put(img, 28, 19, ST[0])

    # Mid-front face of broad silver roll (y=20)
    put(img, 3, 20, ST[0])
    hline(img, 4, 11, 20, ST[5])
    hline(img, 12, 22, 20, ST[4])
    hline(img, 23, 27, 20, ST[3])
    put(img, 28, 20, ST[0])

    # Rounded underside of broad silver roll (y=21)
    put(img, 3, 21, ST[0])
    put(img, 4, 21, ST[1])
    hline(img, 5, 19, 21, ST[2])
    hline(img, 20, 26, 21, ST[1])
    put(img, 27, 21, ST[0])
    put(img, 28, 21, ST[0])

    # 5. Square blue tin front face (x=4..27, y=22..29)
    rect(img, 4, 22, 27, 29, BL[0])

    # Cast shadow directly under the overhanging silver rim
    hline(img, 5, 26, 22, BL[1])
    put(img, 5, 22, BL[2])

    # Main blue enameled tin front shading
    vline(img, 5, 23, 27, BL[5])
    put(img, 5, 28, BL[4])
    vline(img, 6, 23, 28, BL[4])
    rect(img, 7, 23, 18, 28, BL[3])
    rect(img, 19, 23, 25, 28, BL[2])
    vline(img, 26, 23, 28, BL[1])

    # Stamped rectangular front tin detail
    hline(img, 8, 22, 24, BL[1])
    vline(img, 8, 24, 26, BL[1])
    hline(img, 9, 23, 27, BL[4])
    vline(img, 23, 25, 27, BL[4])
    hline(img, 10, 16, 25, BL[4])

    return img


def draw_net_mending_reel():
    """48x32 px: Wide wooden reel resting horizontally in two triangular feet,
    with dark green netting wound around the top and one broad strip of diamond mesh
    reaching the floor in front."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    W = ramp("wood")       # wooden reel & two triangular feet
    G = ramp("green")      # dark green wound netting & diamond mesh
    SH0 = hex_to_rgba(PALETTE["asphalt"][0])
    SH1 = hex_to_rgba(PALETTE["pavement"][0])

    # Bilateral symmetry centered at x = 23 (leaves crisp margins within 48x32)
    # 1. Soft opaque contact shadows under the two triangular feet and floor-reaching mesh
    rect(img, 1, 28, 9, 29, SH1)
    hline(img, 2, 8, 29, SH0)

    rect(img, 37, 28, 45, 29, SH1)
    hline(img, 38, 44, 29, SH0)

    hline(img, 13, 33, 29, SH0)
    hline(img, 14, 32, 30, SH1)
    hline(img, 16, 30, 30, SH0)

    # 2. Horizontal wooden reel (axle, slatted drum ends, and circular spool flanges)
    # Horizontal wooden axle spanning between the two triangular feet (x=5..41, y=10..13)
    hline(img, 5, 41, 10, W[0])
    hline(img, 5, 41, 11, W[5])
    hline(img, 5, 41, 12, W[3])
    hline(img, 5, 41, 13, W[0])

    # Bare wooden slatted drum ends visible inside each flange (x=11..12 and x=34..35, y=5..19)
    for dx1, dx2, is_right in ((11, 12, False), (34, 35, True)):
        rect(img, dx1, 5, dx2, 19, W[0])
        top_c = W[5] if is_right else W[6]
        upper_c = W[4] if is_right else W[5]
        mid_c = W[3] if is_right else W[4]
        low_c = W[2]
        hline(img, dx1, dx2, 6, top_c)
        hline(img, dx1, dx2, 7, upper_c)
        hline(img, dx1, dx2, 8, W[1])
        hline(img, dx1, dx2, 9, upper_c)
        hline(img, dx1, dx2, 10, mid_c)
        hline(img, dx1, dx2, 11, mid_c)
        hline(img, dx1, dx2, 12, W[0])
        hline(img, dx1, dx2, 13, mid_c)
        hline(img, dx1, dx2, 14, W[3])
        hline(img, dx1, dx2, 15, low_c)
        hline(img, dx1, dx2, 16, W[0])
        hline(img, dx1, dx2, 17, low_c)
        hline(img, dx1, dx2, 18, W[1])

    # Left (x=8..10) and right (x=36..38) circular wooden reel flanges in 3/4 view (y=3..21)
    for fx, is_right in ((8, False), (36, True)):
        put(img, fx + 1, 3, W[0])
        hline(img, fx, fx + 2, 4, W[0])
        put(img, fx + 1, 4, W[5] if is_right else W[6])
        for fy in range(5, 20):
            put(img, fx, fy, W[0])
            put(img, fx + 2, fy, W[0])
            if fy <= 8:
                col = W[5] if is_right else W[6]
            elif fy <= 13:
                col = W[4] if is_right else W[5]
            elif fy <= 16:
                col = W[3]
            else:
                col = W[2] if not is_right else W[1]
            put(img, fx + 1, fy, col)
            # Slight thickness bevel on inner/outer rim of flange
            if 6 <= fy <= 17:
                if not is_right:
                    put(img, fx + 2, fy, W[4] if fy <= 12 else W[2])
                else:
                    put(img, fx, fy, W[4] if fy <= 12 else W[2])
        hline(img, fx, fx + 2, 20, W[0])
        put(img, fx + 1, 20, W[1])
        put(img, fx + 1, 21, W[0])

    # 3. Dark green netting wound thickly around the top of the reel (x=13..33, y=4..18)
    # Top plane of wound cylinder spans y=4..12 (~32% of sprite height)
    rect(img, 13, 5, 33, 18, G[0])
    hline(img, 14, 32, 4, G[0])

    for py in range(5, 18):
        for px in range(14, 33):
            # Base cylindrical 3/4 lighting
            if py <= 7:
                base_idx = 3 if px <= 26 else 2
            elif py <= 11:
                base_idx = 2
            elif py <= 15:
                base_idx = 1
            else:
                base_idx = 0

            # Layered wound twine & mesh coil texture wrapping over the reel
            coil = (px + (py // 2)) % 3
            idx = base_idx
            if coil == 0 and py <= 13:
                idx = min(3, base_idx + 1)
            elif coil == 2 and py >= 7:
                idx = max(0, base_idx - 1)

            # Diamond knot texture across the wound roll
            if (px + py) % 4 == 0 and (px - py) % 4 == 0 and 5 <= py <= 11 and px <= 29:
                idx = 4 if py <= 8 and px <= 25 else 3

            put(img, px, py, G[idx])

    # Scalloped dark outline along top & sides of wound bundle
    for px in range(14, 33):
        put(img, px, 4, G[0])
    vline(img, 13, 5, 18, G[0])
    vline(img, 33, 5, 18, G[0])

    # 4. Broad strip of diamond mesh reaching the floor in front (x=13..33, y=14..29)
    # Period-6 diamond lattice across dx = 0..18 (x = 14..32): 3 symmetric columns of diamonds.
    # For y >= 19 (below the wound drum), open diamond holes remain transparent (alpha=0).
    for py in range(14, 28):
        dy = py - 15
        # Left & right selvage border cords with dark outer outline
        put(img, 13, py, G[0])
        put(img, 33, py, G[0])
        put(img, 14, py, G[3] if dy % 6 == 0 else G[2])
        put(img, 32, py, G[2] if dy % 6 == 0 else G[1])

        for px in range(15, 32):
            dx = px - 14
            u = (dx + dy) % 6
            v = (dx - dy) % 6
            is_strand = (u == 0 or v == 0)
            is_knot = (u == 0 and v == 0)
            is_outline = (not is_strand) and (u == 1 or v == 5)

            if is_knot:
                col = G[3] if px <= 28 and py <= 25 else G[2]
                put(img, px, py, col)
            elif is_strand:
                col = G[2] if px <= 27 else G[1]
                put(img, px, py, col)
            elif is_outline:
                put(img, px, py, G[0])
            else:
                # Inside diamond hole: above y=18 show dark shaded roll behind; below y=18 stay transparent
                if py <= 17:
                    put(img, px, py, G[1] if py <= 15 else G[0])
                elif py == 18:
                    put(img, px, py, G[0])

    # Bottom of the broad diamond mesh strip reaching & draping slightly forward on the floor (y=28..29)
    put(img, 12, 28, G[0])
    put(img, 34, 28, G[0])
    for px in range(13, 34):
        dx = px - 14
        if dx % 3 == 0:
            put(img, px, 28, G[3] if px <= 27 else G[2])
        elif dx % 3 == 1:
            put(img, px, 28, G[2])
        else:
            put(img, px, 28, G[1])
        put(img, px, 29, G[0])
    put(img, 13, 28, G[2])
    put(img, 33, 28, G[1])

    # 5. Two triangular wooden feet (left centered at x=5, right centered at x=41, y=10..28)
    def draw_triangular_foot(cx, is_right):
        # Half-width progression from apex cradle (y=10) down to wide floor base (y=28)
        def hw_for_y(py):
            if py <= 12:
                return 1
            if py <= 17:
                return 2
            if py <= 22:
                return 3
            return 4

        for py in range(10, 29):
            hw = hw_for_y(py)
            x_left = cx - hw
            x_right = cx + hw
            for px in range(x_left, x_right + 1):
                # Outer perimeter outline
                is_edge = (px == x_left or px == x_right or py == 28)
                # Transition step pixels along the diagonal triangle slopes
                if py > 10 and hw_for_y(py - 1) < hw and (px == x_left or px == x_right):
                    is_edge = True
                if is_edge:
                    put(img, px, py, W[0])
                else:
                    # 3/4 top-left sloped wooden bevel & shaded front triangle face
                    if px == x_left + 1:
                        put(img, px, py, W[6] if not is_right else W[5])
                    elif px == x_right - 1:
                        put(img, px, py, W[3] if not is_right else W[2])
                    else:
                        put(img, px, py, W[4] if px <= cx else W[3])

        # Recessed A-frame inner triangle panel & sturdy lower cross-brace
        for py in range(18, 23):
            span = 1 if py >= 20 else 0
            for px in range(cx - span, cx + span + 1):
                put(img, px, py, W[2] if px <= cx else W[1])
        hline(img, cx - 2, cx + 2, 23, W[1])
        hline(img, cx - 2, cx + 2, 24, W[5])
        hline(img, cx - 2, cx + 2, 25, W[4])
        hline(img, cx - 2, cx + 2, 26, W[3])

        # Small arch cutout under base center so each triangular foot rests on crisp corner pads
        for px in range(cx - 1, cx + 2):
            put(img, px, 27, W[0])
            put(img, px, 28, SH0)

        # U-shaped cradle notch at apex holding the horizontal wooden axle (y=10..13)
        put(img, cx - 1, 10, W[0])
        put(img, cx + 1, 10, W[0])
        put(img, cx, 10, W[0])
        put(img, cx - 1, 11, W[0])
        put(img, cx + 1, 11, W[0])
        put(img, cx, 11, W[6] if not is_right else W[5])
        put(img, cx, 12, W[4] if not is_right else W[3])
        hline(img, cx - 1, cx + 1, 13, W[0])

    draw_triangular_foot(5, is_right=False)
    draw_triangular_foot(41, is_right=True)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cold-food-safe", (32, 48), draw_cold_food_safe),
        ("fa-trail-biscuit-tin", (32, 32), draw_trail_biscuit_tin),
        ("fa-net-mending-reel", (48, 32), draw_net_mending_reel),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()