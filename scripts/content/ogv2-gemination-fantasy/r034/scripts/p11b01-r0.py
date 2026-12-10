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

def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}

def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), color)

def draw_line(img, x0, y0, x1, y1, color):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put_px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy

def validate_image(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: Invalid RGB {(r, g, b)} at ({x}, {y})")


def make_sand_buried_cart():
    # 48x32: Wooden freight cart tilted and half-sunk in a sand dune,
    # 3/4 top-down view: clearly defined spoked wheel, cart bed planks, handle/shafts sticking out of sand.
    W, H = 48, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cream = PAL["cream"]
    straw = PAL["straw"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    floorwood = PAL["floorwood"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    soil = PAL["soil"]

    # 1. Background Sand Dune Base (back mound behind cart)
    draw.polygon([(2, 22), (8, 17), (22, 15), (38, 17), (45, 22), (46, 27), (38, 30), (10, 30), (2, 26)], fill=cream[3])
    # Soft outer rim / contact shadow of sand mound
    draw_line(img, 2, 26, 10, 30, cream[0])
    draw_line(img, 10, 30, 38, 30, cream[0])
    draw_line(img, 38, 30, 46, 27, cream[0])
    draw_line(img, 2, 22, 8, 17, cream[1])
    draw_line(img, 8, 17, 22, 15, cream[1])
    draw_line(img, 22, 15, 38, 17, cream[1])
    draw_line(img, 38, 17, 45, 22, cream[1])
    draw_line(img, 45, 22, 46, 27, cream[0])
    draw_line(img, 2, 22, 2, 26, cream[1])

    # Top-left lit ridge on back sand mound
    draw.polygon([(4, 22), (9, 18), (21, 16), (30, 17), (24, 20), (8, 22)], fill=cream[5])
    draw.polygon([(8, 19), (18, 17), (24, 17), (16, 19)], fill=cream[6])

    # 2. Back Shaft / Handle (half buried, lower/behind)
    draw_line(img, 30, 14, 42, 11, wood[0])
    draw_line(img, 30, 15, 42, 12, floorwood[3])
    draw_line(img, 30, 16, 42, 13, wood[1])
    put_px(img, 43, 11, steel[1])
    put_px(img, 43, 12, steel[4])

    # 3. Tilted Wooden Cart Bed (3/4 top-down box listing down-left into sand)
    # Four top-rim corners of rectangular cart bed:
    # Back-Left (8, 11), Back-Right (31, 7), Front-Right (35, 16), Front-Left (12, 21)
    # First, interior floor of the cart bed (visible 3/4 top plane)
    bed_top_poly = [(8, 11), (31, 7), (35, 16), (12, 21)]
    draw.polygon(bed_top_poly, fill=wood[3])

    # Individual interior floorboards running length-wise (parallel to BL->BR)
    # Vector BL->BR is (+23, -4). Step down from back to front:
    plank_offsets = [
        (0, 0, cedar[4], wood[1]),
        (1, 2, floorwood[4], wood[2]),
        (2, 4, cedar[3], wood[1]),
        (3, 6, floorwood[3], wood[2]),
        (4, 8, cedar[4], wood[1]),
    ]
    for dx_s, dy_s, col_main, col_gap in plank_offsets:
        x0, y0 = 9 + dx_s, 11 + dy_s
        x1, y1 = 30 + dx_s, 7 + dy_s
        draw_line(img, x0, y0, x1, y1, col_main)
        draw_line(img, x0, y0 + 1, x1, y1 + 1, col_main)
        draw_line(img, x0, y0 + 2, x1, y1 + 2, col_gap)

    # Inside shadow cast by the back/left side-wall inside the bed
    draw_line(img, 9, 12, 30, 8, wood[2])
    draw_line(img, 9, 12, 12, 19, wood[1])
    draw_line(img, 10, 12, 13, 19, wood[2])

    # Back wall inner face / top rail (thick ochre wooden beam)
    draw_line(img, 8, 10, 31, 6, wood[0])
    draw_line(img, 8, 11, 31, 7, floorwood[5])
    draw_line(img, 9, 12, 31, 8, floorwood[3])

    # Left-back short headboard rail
    draw_line(img, 7, 11, 11, 20, wood[0])
    draw_line(img, 8, 11, 12, 20, floorwood[4])
    draw_line(img, 9, 12, 13, 20, wood[3])

    # Right end-board (front-right vertical face showing depth of tilted cart)
    # Corners: Top-Back (31,7), Top-Front (35,16), Bottom-Front (34,22), Bottom-Back (30,13)
    right_face = [(31, 7), (35, 16), (34, 22), (30, 13)]
    draw.polygon(right_face, fill=floorwood[2])
    # Plank seams on right face
    draw_line(img, 31, 9, 30, 14, wood[1])
    draw_line(img, 33, 12, 32, 18, wood[1])
    draw_line(img, 34, 15, 33, 21, wood[1])
    # Top rail highlight on right end-board
    draw_line(img, 31, 7, 35, 16, floorwood[4])
    draw_line(img, 31, 6, 36, 16, wood[0])
    draw_line(img, 35, 16, 34, 22, wood[0])

    # Front side-wall of cart (facing viewer, showing depth & vertical ribs before sinking into sand)
    # Top edge: (12, 20) -> (35, 16); Bottom visible edge before sand: (12, 25) -> (34, 22)
    front_face = [(12, 20), (35, 16), (34, 22), (12, 26)]
    draw.polygon(front_face, fill=floorwood[3])
    # Horizontal plank split on front wall
    draw_line(img, 12, 22, 34, 18, wood[2])
    draw_line(img, 12, 23, 34, 19, floorwood[4])
    draw_line(img, 12, 24, 34, 20, floorwood[2])
    # Top edge highlight of front side-wall
    draw_line(img, 12, 19, 35, 15, wood[1])
    draw_line(img, 12, 20, 35, 16, floorwood[5])
    # Vertical wooden battens / stake posts along front wall
    for px_x, py_y in [(14, 20), (20, 19), (26, 18), (32, 17)]:
        draw_line(img, px_x, py_y, px_x, py_y + 5, wood[1])
        draw_line(img, px_x + 1, py_y, px_x + 1, py_y + 5, cedar[4])
        put_px(img, px_x + 1, py_y - 1, steel[3])  # iron bolt cap

    # 4. Prominent Main Handle / Pulling Shaft sticking out to the right
    # Starts from under front-right frame (33, 18) angling up-right to (45, 14)
    draw_line(img, 33, 18, 45, 13, wood[0])
    draw_line(img, 33, 19, 45, 14, floorwood[5])
    draw_line(img, 33, 20, 45, 15, floorwood[3])
    draw_line(img, 33, 21, 45, 16, wood[0])
    # Iron hitch ring / cross-handle bar at tip of shaft
    draw_line(img, 44, 12, 46, 16, steel[1])
    put_px(img, 45, 12, steel[5])
    put_px(img, 45, 13, steel[4])
    put_px(img, 46, 15, steel[3])

    # 5. Tall Spoked Wooden Wheel (tilted & clearly visible rising above/in front of the tipped bed!)
    # Positioned around center (21, 13), radius ~9x9 so it reads unmistakably as a spoked wheel!
    cx, cy = 20, 13
    rx, ry = 8, 8

    # Contact shadow of wheel onto cart wall
    for a_deg in range(0, 360, 4):
        rad = math.radians(a_deg)
        wx = int(round(cx + 1 + rx * math.cos(rad)))
        wy = int(round(cy + 1 + ry * math.sin(rad)))
        if 11 <= wx <= 33 and 10 <= wy <= 24:
            put_px(img, wx, wy, wood[0])

    # Draw 8 crisp wooden spokes first (from hub to rim)
    spoke_angles = [0, 45, 90, 135, 180, 225, 270, 315]
    for ang in spoke_angles:
        rad = math.radians(ang)
        sx1 = cx + int(round((rx - 1) * math.cos(rad)))
        sy1 = cy + int(round((ry - 1) * math.sin(rad)))
        # Dark outline adjacent to spoke for clarity against planks
        if ang in (45, 135, 225, 315):
            draw_line(img, cx, cy + 1, sx1, sy1 + 1, wood[0])
        elif ang in (0, 180):
            draw_line(img, cx, cy + 1, sx1, sy1 + 1, wood[0])
        else:
            draw_line(img, cx + 1, cy, sx1 + 1, sy1, wood[0])
        col_spoke = cedar[5] if ang in (180, 225, 270, 135) else floorwood[3]
        draw_line(img, cx, cy, sx1, sy1, col_spoke)

    # Draw thick wooden felloe (wheel rim) + outer iron tire band
    for y in range(cy - ry - 2, cy + ry + 3):
        for x in range(cx - rx - 2, cx + rx + 3):
            dx = (x - cx)
            # Slight 3/4 tilt compression horizontally or vertically:
            # An upright wheel angled slightly in 3/4 view is slightly elliptical (rx=7.8, ry=8.5)
            dist = math.hypot(dx / 7.8, (y - cy) / 8.3)
            if 0.80 <= dist <= 1.07:
                # Outer iron tire edge
                if dist >= 0.96:
                    if dx + (y - cy) < -2:
                        put_px(img, x, y, steel[3])  # top-left glint on iron tire
                    elif dx + (y - cy) < 3:
                        put_px(img, x, y, steel[1])
                    else:
                        put_px(img, x, y, steel[0])
                # Wooden rim (felloe)
                elif dist >= 0.83:
                    if dx + (y - cy) < -3:
                        put_px(img, x, y, cedar[6])  # bright lit wood rim
                    elif dx + (y - cy) < 2:
                        put_px(img, x, y, floorwood[4])
                    else:
                        put_px(img, x, y, wood[3])
                # Inner dark outline of wooden rim
                else:
                    put_px(img, x, y, wood[0])

    # Wheel Hub (protruding 3D wooden axle hub in center)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                put_px(img, cx + dx, cy + dy, wood[1])
    draw.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=floorwood[4])
    put_px(img, cx - 1, cy - 1, cedar[6])
    put_px(img, cx, cy, steel[1])
    put_px(img, cx - 1, cy, steel[4])  # iron axle cap highlight

    # 6. Sand Drift Overlapping Lower Left & Bottom of Cart + Lower Rim of Wheel!
    # This makes the cart unmistakably "half sunk in a sand dune" rather than floating on top.
    foreground_sand = [
        (3, 24), (8, 20), (14, 19), (19, 21), (26, 22), (33, 21), (40, 23), (44, 26),
        (38, 29), (24, 30), (10, 29), (4, 27)
    ]
    draw.polygon(foreground_sand, fill=cream[4])

    # Sand spilled inside the left-lower corner of the tilted bed
    draw.polygon([(8, 17), (13, 15), (16, 19), (11, 21)], fill=cream[4])
    draw_line(img, 9, 17, 13, 15, cream[6])
    draw_line(img, 13, 16, 15, 19, cream[3])

    # Shade & highlight the foreground sand dune crest burying the wheel bottom & cart corner
    # Bright sunlit dune crest (top-left light)
    crest_pts = [(4, 24), (8, 20), (14, 19), (19, 21), (25, 22), (31, 21)]
    for i in range(len(crest_pts) - 1):
        x0, y0 = crest_pts[i]
        x1, y1 = crest_pts[i + 1]
        draw_line(img, x0, y0, x1, y1, cream[6])
        draw_line(img, x0, y0 + 1, x1, y1 + 1, cream[5])

    # Contact shadow in sand crease right where wheel & wood meet the sand
    draw_line(img, 14, 19, 19, 20, straw[2])
    draw_line(img, 20, 21, 33, 20, soil[3])
    put_px(img, 13, 19, soil[3])
    put_px(img, 25, 21, soil[2])

    # Right/bottom shaded slope of foreground sand dune
    draw.polygon([(18, 25), (34, 23), (44, 26), (38, 29), (22, 30), (14, 28)], fill=cream[3])
    draw.polygon([(24, 27), (39, 25), (44, 26), (38, 29), (24, 30)], fill=cream[2])

    # Crisp bottom outline of sand dune using darkest cream/straw shades
    draw_line(img, 3, 26, 10, 29, cream[0])
    draw_line(img, 10, 29, 24, 30, cream[0])
    draw_line(img, 24, 30, 38, 30, cream[0])
    draw_line(img, 38, 30, 45, 27, cream[0])

    # Subtle sand grain texture details (pebbles & ripples)
    ripples = [
        (7, 23, cream[5]), (8, 23, cream[5]), (11, 25, cream[2]), (12, 25, cream[2]),
        (16, 27, cream[2]), (17, 27, cream[2]), (28, 25, cream[4]), (29, 25, cream[4]),
        (35, 27, cream[1]), (36, 27, cream[1]), (40, 24, cream[4]), (6, 26, cream[2]),
    ]
    for rx_p, ry_p, rcol in ripples:
        put_px(img, rx_p, ry_p, rcol)

    return img


def draw_watermelon(img, cx, cy, r, foliage, green, white_pal):
    # Draws a crisp, round 3/4-lit green-striped watermelon with dark outline & bright specular highlight
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            dist_sq = dx * dx + dy * dy
            if dist_sq <= r * r + 1:
                px, py = cx + dx, cy + dy
                # Outline ring
                if dist_sq >= (r - 1) * (r - 1) + 1:
                    # Top-left outline slightly softer dark green, bottom-right deepest foliage[0]
                    if dx + dy < -1:
                        put_px(img, px, py, foliage[1])
                    else:
                        put_px(img, px, py, foliage[0])
                else:
                    # Lighting value from top-left (-0.7, -0.7)
                    light = (-dx * 0.65 - dy * 0.75) / max(1, r)
                    # Wavy longitudinal dark-green stripes curving around sphere
                    stripe_phase = dx + int(round(0.35 * dy * (dx / max(1, r))))
                    is_dark_stripe = (stripe_phase % 3 == 0)

                    if is_dark_stripe:
                        if light > 0.35:
                            col = foliage[3]
                        elif light > -0.2:
                            col = foliage[2]
                        else:
                            col = foliage[1]
                    else:
                        if light > 0.45:
                            col = foliage[6]
                        elif light > 0.10:
                            col = foliage[5]
                        elif light > -0.30:
                            col = foliage[4]
                        else:
                            col = foliage[2]
                    put_px(img, px, py, col)

    # Crisp specular shine on top-left and tiny stem dimple
    put_px(img, cx - r // 2, cy - r // 2, white_pal[5])
    put_px(img, cx - r // 2 + 1, cy - r // 2, foliage[6])
    put_px(img, cx + 1, cy - r + 2, PAL["wood"][2])  # stem spot


def make_caravan_watermelon_canopy():
    # 32x32: A pile of three round green-striped watermelons on a woven mat,
    # under a small straw sunshade held up by two wooden sticks in 3/4 top-down view.
    W, H = 32, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    straw = PAL["straw"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    floorwood = PAL["floorwood"]
    foliage = PAL["foliage"]
    green = PAL["green"]
    soil = PAL["soil"]
    white_pal = PAL["white"]

    # 1. Ground Contact Shadow under the mat & poles
    draw.polygon([(3, 27), (28, 27), (30, 29), (26, 30), (5, 30), (2, 29)], fill=soil[0])

    # 2. Woven Mat on the Ground (3/4 perspective trapezoid)
    # Top edge y=20, bottom edge y=29 -> ~9px tall top plane
    mat_pts = [(6, 20), (25, 20), (29, 28), (2, 28)]
    draw.polygon(mat_pts, fill=cream[3])

    # Woven checkerboard/stripe pattern on mat
    for my in range(21, 28):
        span_left = 6 - int((my - 20) * 4 / 8)
        span_right = 25 + int((my - 20) * 4 / 8)
        for mx in range(span_left + 1, span_right):
            if (mx + my) % 2 == 0:
                put_px(img, mx, my, cream[4] if my < 25 else cream[2])
            else:
                put_px(img, mx, my, straw[3] if my < 26 else straw[2])

    # Mat border & outline + fringes at left/right ends
    draw_line(img, 6, 20, 25, 20, straw[1])
    draw_line(img, 6, 20, 2, 28, straw[0])
    draw_line(img, 25, 20, 29, 28, straw[0])
    draw_line(img, 2, 28, 29, 28, straw[0])
    draw_line(img, 3, 29, 28, 29, soil[0])
    # Woven fringe tassels on left & right edges
    for fy in (22, 24, 26):
        lx = 6 - int((fy - 20) * 4 / 8) - 1
        rx_m = 25 + int((fy - 20) * 4 / 8) + 1
        put_px(img, lx, fy, straw[4])
        put_px(img, rx_m, fy, straw[2])

    # Cast shadow from the canopy and melons onto the mat
    draw.ellipse([7, 22, 24, 27], fill=straw[1])
    draw.ellipse([8, 23, 23, 27], fill=straw[0])

    # 3. Back/Left Wooden Support Stick (holding up left side of canopy)
    # Placed at x=4..5, going from mat corner y=25 up to canopy underside y=10
    draw_line(img, 4, 10, 4, 26, wood[0])
    draw_line(img, 5, 10, 5, 26, floorwood[4])
    draw_line(img, 6, 10, 6, 25, wood[2])
    put_px(img, 4, 26, soil[0])
    put_px(img, 5, 26, wood[1])

    # 4. Pile of Three Round Green-Striped Watermelons on the Mat!
    # Arrange in a tight, unmistakable pyramid/cluster:
    # - Back-top melon nestled slightly higher: (16, 18), r=5
    # - Front-left melon: (12, 22), r=5
    # - Front-right melon: (20, 22), r=5
    draw_watermelon(img, 16, 18, 5, foliage, green, white_pal)
    # Dark contact shadow pocket between top melon and front two melons
    draw_line(img, 12, 18, 20, 18, foliage[0])

    draw_watermelon(img, 12, 22, 5, foliage, green, white_pal)
    draw_watermelon(img, 19, 22, 5, foliage, green, white_pal)

    # Extra contact shadow right under the two front watermelons on the mat
    for sx in range(9, 23):
        put_px(img, sx, 27, straw[0])

    # 5. Front/Right Wooden Support Stick (holding up right side of canopy)
    # Placed at x=26..27, going from ground/mat corner y=27 up to canopy underside y=11
    draw_line(img, 25, 11, 25, 26, wood[1])
    draw_line(img, 26, 11, 26, 27, floorwood[4])
    draw_line(img, 27, 11, 27, 27, wood[0])
    # Twine lashing at top of right pole
    put_px(img, 25, 12, straw[4])
    put_px(img, 26, 12, straw[5])
    put_px(img, 26, 27, wood[0])

    # Wooden cross-beam / frame peeking directly under the straw canopy front edge
    draw_line(img, 4, 11, 27, 12, wood[1])
    draw_line(img, 5, 12, 26, 13, wood[0])

    # 6. Small Straw Sunshade Canopy at the Top (3/4 Top-Down Tilted Thatch Roof!)
    # Clearly shows top plane (y=2..10, ~9px tall!) + thick ragged thatch front overhang (y=10..13)
    # Canopy tilted slightly forward-right for dynamic caravan look:
    # Back ridge: (5, 2) to (25, 3)
    # Front eave: (2, 10) to (29, 11)
    canopy_top = [(5, 2), (25, 3), (29, 11), (2, 10)]
    draw.polygon(canopy_top, fill=straw[4])

    # Top-left sunlit straw plane vs right-side shaded straw slope
    draw.polygon([(5, 2), (17, 2), (19, 10), (2, 10)], fill=straw[5])
    draw.polygon([(18, 3), (25, 3), (29, 11), (19, 11)], fill=straw[3])

    # Bamboo/wood ridge pole along back/top crest of sunshade
    draw_line(img, 5, 2, 25, 3, straw[0])
    draw_line(img, 5, 3, 25, 4, cedar[5])

    # Layered straw thatch texture streaks fanning down from back ridge to front eave
    for tx in range(5, 26, 2):
        bx = 2 + int((tx - 5) * 27 / 20)
        by = 10 if bx < 16 else 11
        col_streak = cream[6] if tx < 15 else straw[4]
        col_groove = straw[3] if tx < 16 else straw[2]
        draw_line(img, tx, 4, bx, by - 1, col_streak)
        if tx + 1 <= 25:
            draw_line(img, tx + 1, 4, min(29, bx + 1), by - 1, col_groove)

    # Horizontal binding twine across mid-canopy holding the straw bundles flat
    draw_line(img, 4, 6, 27, 7, straw[1])
    draw_line(img, 4, 7, 27, 8, straw[4])

    # Thick front thatch fringe / overhang face (showing material thickness & jagged straw ends)
    for fx in range(2, 30):
        base_y = 10 if fx < 16 else 11
        fringe_drop = 2 if (fx % 3 != 0) else 3
        # Dark outline at very bottom tip of straw fringe
        put_px(img, fx, base_y + fringe_drop, straw[0])
        # Shaded front thickness of straw bundle
        for dy_f in range(0, fringe_drop):
            if fx < 14 and dy_f == 0:
                put_px(img, fx, base_y + dy_f, straw[5])
            elif dy_f == 0:
                put_px(img, fx, base_y + dy_f, straw[3])
            else:
                put_px(img, fx, base_y + dy_f, straw[2] if (fx % 2 == 0) else straw[1])

    # Left & right side outlines of canopy
    draw_line(img, 5, 2, 2, 10, straw[1])
    draw_line(img, 1, 10, 1, 11, straw[0])
    draw_line(img, 25, 3, 29, 11, straw[0])
    draw_line(img, 30, 11, 30, 12, straw[0])

    # Twine knots at front corners tying canopy to the two poles
    draw.rectangle([4, 9, 5, 10], fill=cedar[5])
    put_px(img, 4, 11, wood[0])
    draw.rectangle([26, 10, 27, 11], fill=cedar[4])
    put_px(img, 27, 12, wood[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-sand-buried-cart": (make_sand_buried_cart(), (48, 32)),
        "fa-caravan-watermelon-canopy": (make_caravan_watermelon_canopy(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: Expected mode RGBA, got {img.mode}")
        validate_image(img, sprite_id)
        img.save(out_dir / f"{sprite_id}.png")


if __name__ == "__main__":
    main()