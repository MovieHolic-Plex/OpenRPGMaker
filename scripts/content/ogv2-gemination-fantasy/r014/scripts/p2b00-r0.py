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


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_RAW.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, color)


def validate_image(img, sprite_id):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: Invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: Color {(r, g, b)} not in palette at ({x},{y})")


def draw_saguaro_cactus():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    fol = PAL["foliage"]
    soil = PAL["soil"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    yel = PAL["yellow"]
    straw = PAL["straw"]

    # Contact shadow & sandy root mound (3/4 perspective oval base)
    fill_ellipse(img, 16, 43, 12.5, 3.8, soil[0])
    fill_ellipse(img, 16, 42.5, 11.5, 3.3, soil[1])
    fill_ellipse(img, 15.5, 42, 10.5, 2.8, soil[2])
    fill_ellipse(img, 15, 41.5, 9.2, 2.3, cedar[3])
    fill_ellipse(img, 14.5, 41.0, 7.8, 1.8, cedar[4])
    fill_ellipse(img, 13.5, 40.7, 5.5, 1.2, cedar[5])

    # Small pebbles & root ridges on sandy mound
    for px_x, px_y, col in [
        (7, 43, soil[3]), (8, 43, cedar[4]), (23, 43, soil[2]), (24, 43, soil[1]),
        (10, 44, cedar[3]), (11, 44, cedar[4]), (19, 44, soil[2]), (20, 44, soil[3]),
        (14, 44, cedar[4]), (15, 44, cedar[3]), (6, 42, cedar[3]), (25, 42, soil[1]),
    ]:
        put_px(img, px_x, px_y, col)

    # Helper to draw vertical cylindrical cactus column with 3/4 top cap & deep vertical ribs
    def draw_cactus_column(cx, top_y, bot_y, rad, rib_offsets):
        # Outer dark outline cylinder
        for y in range(top_y, bot_y + 1):
            for x in range(int(cx - rad - 1), int(cx + rad + 2)):
                dx = abs(x - cx)
                if dx <= rad:
                    put_px(img, x, y, fol[0])
        # Rounded bottom join
        fill_ellipse(img, cx, bot_y, rad, max(1.5, rad * 0.45), fol[0])
        # Rounded top crown outline
        top_ry = max(2.0, rad * 0.62)
        fill_ellipse(img, cx, top_y, rad, top_ry, fol[0])

        # Interior body shading (left lit, right shaded, deep vertical ribs)
        for y in range(top_y, bot_y + 1):
            for x in range(int(cx - rad), int(cx + rad + 1)):
                dx = x - cx
                if abs(dx) <= rad - 1:
                    norm = dx / max(1.0, rad)
                    if norm < -0.45:
                        c = fol[4]
                    elif norm < 0.05:
                        c = fol[3]
                    elif norm < 0.55:
                        c = fol[2]
                    else:
                        c = fol[1]

                    # Vertical ribs & grooves
                    rel_x = int(round(dx))
                    if rel_x in rib_offsets:
                        # Deep groove shadow
                        c = fol[1] if norm < 0.2 else fol[0]
                    elif (rel_x - 1) in rib_offsets and norm < 0.4:
                        # Rib crest highlight on top-left lit side
                        c = fol[5] if norm < -0.15 else fol[4]
                    put_px(img, x, y, c)

        # Interior rounded bottom shading
        for x in range(int(cx - rad + 1), int(cx + rad)):
            dx = x - cx
            c = fol[2] if dx < 0 else fol[1]
            put_px(img, x, bot_y, c)

        # Distinct 3/4 top plane (crown surface clearly visible from above)
        in_rx = rad - 1.0
        in_ry = max(1.5, top_ry - 0.8)
        for y in range(int(top_y - in_ry - 1), int(top_y + in_ry + 2)):
            for x in range(int(cx - in_rx - 1), int(cx + in_rx + 2)):
                nx = (x - cx) / max(0.5, in_rx)
                ny = (y - top_y) / max(0.5, in_ry)
                if nx * nx + ny * ny <= 1.0:
                    # Top plane receives strong overhead top-left light
                    if nx + ny < -0.35:
                        c = fol[6]
                    elif nx + ny < 0.25:
                        c = fol[5]
                    elif nx + ny < 0.7:
                        c = fol[4]
                    else:
                        c = fol[3]
                    put_px(img, x, y, c)

        # Star-like rib convergence lines on the 3/4 top crown center
        put_px(img, int(cx), int(top_y), fol[2])

    # Left arm (lower elbow at y=29, rises to y=17, centered at x=6)
    # Horizontal connector elbow from x=6 to main trunk x=13 at y=27..31
    for y in range(26, 33):
        for x in range(5, 14):
            if y == 26 or y == 32:
                put_px(img, x, y, fol[0])
            elif y == 27:
                put_px(img, x, y, fol[5] if x < 10 else fol[4])
            elif y == 28:
                put_px(img, x, y, fol[4] if x < 10 else fol[3])
            elif y == 29:
                put_px(img, x, y, fol[2])
            elif y == 30:
                put_px(img, x, y, fol[3] if x < 10 else fol[2])
            else:
                put_px(img, x, y, fol[1])

    # Right arm (higher elbow at y=23, rises higher to y=11, centered at x=26)
    for y in range(21, 28):
        for x in range(19, 27):
            if y == 21 or y == 27:
                put_px(img, x, y, fol[0])
            elif y == 22:
                put_px(img, x, y, fol[4])
            elif y == 23:
                put_px(img, x, y, fol[3])
            elif y == 24:
                put_px(img, x, y, fol[1])
            elif y == 25:
                put_px(img, x, y, fol[2])
            else:
                put_px(img, x, y, fol[1])

    # Draw left upturned arm (x=6, top=17, bot=30, rad=3.5)
    draw_cactus_column(6, 17, 30, 3.5, [-1, 2])
    # Smooth outer elbow curve left
    put_px(img, 3, 30, fol[0])
    put_px(img, 4, 31, fol[0])
    put_px(img, 5, 31, fol[2])
    put_px(img, 10, 26, fol[1])

    # Draw right upturned arm (x=26, top=11, bot=25, rad=3.5)
    draw_cactus_column(26, 11, 25, 3.5, [-1, 2])
    # Smooth outer elbow curve right
    put_px(img, 29, 25, fol[0])
    put_px(img, 28, 26, fol[0])
    put_px(img, 27, 26, fol[1])
    put_px(img, 22, 21, fol[1])

    # Draw thick central trunk (x=16, top=8, bot=41, rad=5.5)
    draw_cactus_column(16, 8, 41, 5.5, [-3, 0, 3])

    # Cast shadows where arms join trunk & root mound meets trunk
    for y in range(27, 33):
        put_px(img, 11, y, fol[2])
    for y in range(22, 28):
        put_px(img, 21, y, fol[0])
        put_px(img, 20, y, fol[1])

    # Taper & root flare into sandy mound at y=40..42
    for x in range(11, 22):
        if x in (11, 21):
            put_px(img, x, 41, fol[0])
        elif x in (13, 16, 19):
            put_px(img, x, 41, fol[1])
        else:
            put_px(img, x, 41, fol[2] if x < 16 else fol[1])
    put_px(img, 12, 42, soil[2])
    put_px(img, 15, 42, cedar[4])
    put_px(img, 18, 42, soil[2])
    put_px(img, 20, 42, soil[1])

    # Tiny cream/straw spine glints along rib ridges
    spines = [
        (11, 14), (11, 20), (11, 34),
        (14, 13), (14, 23), (14, 33),
        (17, 16), (17, 27), (17, 36),
        (3, 20), (3, 25),
        (24, 14), (24, 19),
    ]
    for sx, sy in spines:
        put_px(img, sx, sy, straw[5])

    # Red flower on the main crown (centered around x=16, y=5..8, 3/4 view cup/petals)
    # Dark red flower base outline
    fill_ellipse(img, 16, 6.5, 4.2, 2.6, red[0])
    # Outer petals
    petal_coords = [
        (13, 6, red[3]), (12, 6, red[2]), (13, 5, red[4]), (14, 4, red[4]),
        (15, 4, red[5]), (16, 4, red[4]), (17, 4, red[3]), (18, 5, red[3]),
        (19, 6, red[2]), (19, 7, red[1]), (18, 7, red[2]), (17, 8, red[2]),
        (16, 8, red[3]), (15, 8, red[3]), (14, 7, red[4]), (13, 7, red[3]),
        (14, 5, red[5]), (15, 7, red[4]), (17, 7, red[3]), (18, 6, red[3]),
    ]
    for fx, fy, fc in petal_coords:
        put_px(img, fx, fy, fc)
    # Flower outlines around petals
    flower_outline = [
        (13, 4), (14, 3), (15, 3), (16, 3), (17, 3), (18, 4),
        (19, 5), (20, 6), (19, 8), (18, 8), (17, 9), (16, 9),
        (15, 9), (14, 8), (12, 7), (12, 5),
    ]
    for ox, oy in flower_outline:
        put_px(img, ox, oy, red[0])
    # Bright yellow stamen center inside the 3/4 flower cup
    put_px(img, 15, 5, yel[5])
    put_px(img, 16, 5, yel[4])
    put_px(img, 15, 6, yel[4])
    put_px(img, 16, 6, yel[3])
    put_px(img, 17, 5, red[4])
    put_px(img, 17, 6, red[2])

    return img


def draw_prickly_pear():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    teal = PAL["teal"]
    midori = PAL["midori"]
    soil = PAL["soil"]
    pink = PAL["pink"]
    maple = PAL["maple"]
    cream = PAL["cream"]

    # Ground contact shadow & low earthy base
    fill_ellipse(img, 16, 27.5, 13.0, 3.2, soil[0])
    fill_ellipse(img, 16, 27.0, 11.5, 2.6, soil[1])
    fill_ellipse(img, 15.5, 26.8, 9.5, 2.0, soil[2])

    # Helper to draw a thick 3/4 blue-green cactus pad (cladode)
    # Each pad has a broad visible top thickness rim (top plane) + broad front face
    def draw_pad(cx, cy, rx, ry, tilt_dx, shade_bias=0):
        # Collect interior mask
        pts = set()
        for y in range(int(cy - ry - 2), int(cy + ry + 3)):
            for x in range(int(cx - rx - 3), int(cx + rx + 4)):
                # Slightly obovate pad shape (wider near upper-middle, narrower at base)
                dy = (y - cy) / max(0.5, ry)
                taper = 1.0 - 0.18 * max(0.0, dy)
                shift_x = tilt_dx * (-dy)
                dx = (x - (cx + shift_x)) / max(0.5, rx * taper)
                if dx * dx + dy * dy <= 1.0:
                    pts.add((x, y))

        # Draw outline (teal[0])
        outline = set()
        for (x, y) in pts:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in pts:
                    outline.add((nx, ny))
        for (ox, oy) in outline:
            put_px(img, ox, oy, teal[0])

        # Fill pad with 3/4 top rim plane (upper 28-35% of pad thickness/bevel) & shaded front face
        for (x, y) in pts:
            dy = (y - cy) / max(0.5, ry)
            dx = (x - cx) / max(0.5, rx)
            # Check distance from top boundary at this column
            top_dist = 0
            while (x, y - top_dist - 1) in pts:
                top_dist += 1

            # 3/4 thick top plane bevel (2-3 px thick upper rim facing upwards)
            if top_dist <= 1 and dy < 0.25:
                idx = 5 - shade_bias if dx < 0.25 else 4 - shade_bias
            elif top_dist == 2 and dy < 0.15:
                idx = 4 - shade_bias if dx < 0.35 else 3 - shade_bias
            else:
                # Front face volume shading
                light = -dx * 0.55 - dy * 0.55
                if light > 0.25:
                    idx = 4 - shade_bias
                elif light > -0.2:
                    idx = 3 - shade_bias
                elif light > -0.55:
                    idx = 2 - shade_bias
                else:
                    idx = 1
            idx = max(1, min(5, idx))
            put_px(img, x, y, teal[idx])

        return pts

    # Back-center upright-angled pad
    draw_pad(15.5, 13.5, 5.5, 5.8, -0.5, shade_bias=1)

    # Left spreading lateral pad (angled left, low to ground)
    draw_pad(8.0, 19.5, 5.8, 5.2, -1.8, shade_bias=0)

    # Right spreading lateral pad (angled right, low to ground)
    draw_pad(23.5, 19.5, 5.6, 5.0, 1.8, shade_bias=1)

    # Cast dark blue-green contact shadows onto side pads behind the broad front pad
    fill_ellipse(img, 16.0, 21.0, 8.2, 5.8, teal[0])

    # Broad overlapping central front pad (prominent 3/4 thick top plane + wide front face)
    front_pts = draw_pad(16.0, 21.5, 7.6, 5.6, -0.3, shade_bias=0)

    # Emphasize thick 3/4 top plane on broad front pad so top surface reads clearly (25-35% height)
    fill_ellipse(img, 15.8, 17.6, 6.2, 1.8, teal[4])
    fill_ellipse(img, 15.2, 17.3, 4.8, 1.2, teal[5])
    # Subtle rim ridge separating top plane from front face
    for x in range(11, 22):
        put_px(img, x, 19, teal[3] if x < 17 else teal[2])

    # Helper to draw plump magenta prickly-pear fruit (tuna) on upper rims in 3/4 view
    def draw_fruit(fx, fy):
        # Outline in dark pink/maple
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 3:
                    put_px(img, fx + dx, fy + dy, pink[0])
        # Plump magenta body
        put_px(img, fx - 1, fy - 1, pink[4])
        put_px(img, fx, fy - 1, pink[3])
        put_px(img, fx + 1, fy - 1, pink[2])
        put_px(img, fx - 1, fy, pink[3])
        put_px(img, fx, fy, pink[2])
        put_px(img, fx + 1, fy, maple[2])
        put_px(img, fx, fy + 1, maple[2])
        put_px(img, fx - 1, fy + 1, pink[2])
        # 3/4 recessed umbilicus top crown on fruit
        put_px(img, fx, fy - 2, pink[1])
        put_px(img, fx - 1, fy - 2, pink[4])

    # Magenta fruits perched along upper rims of back, left, right, and front pads
    draw_fruit(13, 7)
    draw_fruit(18, 8)
    draw_fruit(6, 13)
    draw_fruit(25, 13)
    draw_fruit(21, 15)

    # Cream spine clusters (areoles + V/radiating spines) on the broad front pad & side pads
    front_areoles = [
        (12, 20), (16, 20), (20, 21),
        (11, 23), (15, 23), (19, 24),
        (14, 25), (17, 25),
    ]
    for ax, ay in front_areoles:
        if (ax, ay) in front_pts:
            put_px(img, ax, ay, cream[2])        # dark areole base dot
            put_px(img, ax - 1, ay - 1, cream[6])  # bright cream spine top-left
            put_px(img, ax, ay - 1, cream[5])      # cream spine up
            if (ax + 1, ay - 1) in front_pts:
                put_px(img, ax + 1, ay - 1, cream[4])

    # Smaller spine dots on side & back pads
    for sx, sy in [(6, 18), (9, 20), (7, 22), (14, 11), (17, 12), (23, 18), (26, 20), (24, 22)]:
        put_px(img, sx, sy, cream[5])
        put_px(img, sx, sy + 1, midori[2])

    return img


def draw_desert_rose_stone():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cream = PAL["cream"]
    cedar = PAL["cedar"]
    brick = PAL["brick"]
    cha = PAL["cha"]
    soil = PAL["soil"]

    # Ground contact shadow beneath stone rosette
    fill_ellipse(img, 16, 27.2, 13.0, 3.5, soil[0])
    fill_ellipse(img, 16, 26.5, 11.8, 2.8, brick[0])

    # Helper to draw a broad lenticular sand-colored gypsum blade with crisp pale bevel rim
    # and deep rust-colored cleft shading beneath/between blades
    def draw_blade(poly_top, thickness, face_shades, rim_shade, outline_col):
        img_tmp = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        d = ImageDraw.Draw(img_tmp)

        # Extrude front thickness downward for 3/4 depth
        for t in range(thickness, 0, -1):
            shifted = [(x, y + t) for (x, y) in poly_top]
            col = face_shades[min(len(face_shades) - 1, t - 1)]
            d.polygon(shifted, fill=col)

        # Top surface of the blade
        d.polygon(poly_top, fill=face_shades[0])

        # Composite onto main image with dark material outline & rust clefts
        px_tmp = img_tmp.load()
        interior = set()
        for y in range(32):
            for x in range(32):
                if px_tmp[x, y][3] == 255:
                    interior.add((x, y))

        # Outline around blade
        for (x, y) in interior:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < 32 and 0 <= ny < 32 and (nx, ny) not in interior:
                    put_px(img, nx, ny, outline_col)

        # Fill interior with top-left directional gradient + crystalline edge highlight
        min_y = min(y for (_, y) in interior)
        max_y = max(y for (_, y) in interior)
        min_x = min(x for (x, _) in interior)
        for (x, y) in interior:
            is_upper_rim = (x, y - 1) not in interior
            is_left_rim = (x - 1, y) not in interior
            if is_upper_rim or (is_left_rim and y < (min_y + max_y) // 2):
                put_px(img, x, y, rim_shade)
            else:
                put_px(img, x, y, px_tmp[x, y])

        return interior

    # Back-outer ring of broad sand gypsum blades
    # Back-left blade
    draw_blade(
        [(5, 13), (10, 7), (15, 9), (12, 15), (6, 16)],
        3,
        [cream[4], cedar[4], brick[2]],
        cream[6],
        cha[1],
    )
    # Back-center crown blade
    draw_blade(
        [(11, 7), (16, 5), (21, 7), (19, 12), (13, 12)],
        3,
        [cream[5], cream[3], cedar[3]],
        cream[6],
        cha[1],
    )
    # Back-right blade
    draw_blade(
        [(18, 9), (23, 7), (27, 12), (25, 16), (19, 15)],
        3,
        [cedar[5], cedar[3], brick[2]],
        cream[5],
        cha[1],
    )

    # Outer lateral blades (left & right wings)
    # Left broad blade
    draw_blade(
        [(3, 17), (8, 13), (13, 15), (11, 21), (5, 21)],
        4,
        [cream[4], cedar[4], brick[3], brick[1]],
        cream[6],
        brick[0],
    )
    # Right broad blade
    draw_blade(
        [(19, 15), (24, 13), (28, 17), (26, 21), (20, 21)],
        4,
        [cedar[4], cedar[3], brick[2], brick[1]],
        cream[5],
        brick[0],
    )

    # Deep rust-colored pocket core before overlapping front plates
    fill_ellipse(img, 16, 20, 9.5, 5.2, brick[1])
    fill_ellipse(img, 16, 19, 8.0, 4.0, brick[2])

    # Three prominent overlapping outer front gypsum plates with deep rust clefts between them
    # Front-left outer plate
    fl_pts = draw_blade(
        [(5, 20), (10, 17), (15, 19), (13, 24), (7, 24)],
        4,
        [cream[4], cedar[4], cedar[3], brick[2]],
        cream[6],
        brick[0],
    )
    # Front-right outer plate
    fr_pts = draw_blade(
        [(17, 19), (22, 17), (26, 20), (24, 24), (18, 24)],
        4,
        [cedar[5], cedar[3], brick[3], brick[1]],
        cream[5],
        brick[0],
    )
    # Front-center lower overlapping plate
    fc_pts = draw_blade(
        [(11, 20), (16, 18), (21, 20), (19, 25), (13, 25)],
        4,
        [cream[4], cedar[4], brick[3], brick[1]],
        cream[6],
        brick[0],
    )

    # Carve & accentuate deep rust-colored clefts between the outer front plates
    rust_clefts = [
        # Left cleft between left wing & front-left plate
        (6, 19, brick[1]), (7, 19, brick[2]), (8, 18, brick[2]),
        # Deep diagonal rust cleft between front-left and front-center plate
        (11, 21, brick[1]), (11, 22, brick[1]), (12, 20, brick[2]),
        (10, 22, brick[2]), (10, 23, brick[1]), (11, 23, brick[0]),
        (12, 24, brick[1]), (12, 25, brick[0]),
        # Deep diagonal rust cleft between front-center and front-right plate
        (20, 21, brick[1]), (20, 22, brick[0]), (19, 20, brick[2]),
        (21, 22, brick[1]), (21, 23, brick[0]), (20, 23, brick[0]),
        (19, 24, brick[1]), (19, 25, brick[0]),
        # Cleft under right wing
        (24, 19, brick[1]), (25, 19, brick[0]), (23, 18, brick[2]),
    ]
    for rx, ry, rcol in rust_clefts:
        put_px(img, rx, ry, rcol)

    # Mid-tier inner rosette petals angling upward around the center
    draw_blade(
        [(9, 14), (14, 11), (16, 14), (12, 17)],
        2,
        [cream[5], cedar[4]],
        cream[6],
        brick[1],
    )
    draw_blade(
        [(16, 14), (18, 11), (22, 14), (19, 17)],
        2,
        [cedar[5], brick[3]],
        cream[5],
        brick[1],
    )
    draw_blade(
        [(12, 16), (16, 15), (20, 16), (17, 18), (14, 18)],
        2,
        [cream[4], cedar[3]],
        cream[6],
        brick[2],
    )

    # Tight raised center (interlocking crisp vertical/crossed gypsum blades in 3/4 view)
    # Recessed warm rust crease around the tight inner bud
    fill_ellipse(img, 16, 13.5, 4.2, 2.8, brick[2])
    fill_ellipse(img, 16, 13.5, 3.2, 2.0, brick[1])

    # Inner tight raised petals (high contrast pale cream edges + warm sand faces)
    center_pixels = [
        # Inner left-curling petal
        (13, 13, cream[6]), (14, 12, cream[6]), (15, 12, cream[5]),
        (13, 14, cream[4]), (14, 13, cream[5]), (14, 14, cedar[4]),
        # Inner right-curling petal
        (17, 12, cream[6]), (18, 13, cream[5]), (18, 14, cedar[4]),
        (17, 13, cedar[5]), (17, 14, brick[3]),
        # Central raised crest ridge (X/spiral apex)
        (15, 11, cream[6]), (16, 11, cream[6]),
        (15, 13, brick[2]), (16, 12, cream[6]), (16, 13, cream[5]),
        (15, 14, cream[6]), (16, 14, cedar[4]), (16, 15, cream[5]),
    ]
    for cx, cy, ccol in center_pixels:
        put_px(img, cx, cy, ccol)

    # Sandy mineral sparkle / grain texture across broad front & lateral blades
    grains = [
        (7, 16, cream[5]), (8, 21, cedar[5]), (14, 22, cream[5]),
        (15, 23, cedar[5]), (17, 22, cedar[4]), (22, 21, cedar[4]),
        (24, 16, cedar[5]), (15, 8, cream[6]), (9, 10, cream[5]),
    ]
    for gx, gy, gcol in grains:
        put_px(img, gx, gy, gcol)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-saguaro-cactus": (draw_saguaro_cactus(), (32, 48)),
        "fa-prickly-pear": (draw_prickly_pear(), (32, 32)),
        "fa-desert-rose-stone": (draw_desert_rose_stone(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: Image mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()