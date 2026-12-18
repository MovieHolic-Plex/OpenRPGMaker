import sys
import os
import math
import random
import pathlib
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

P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}

def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((int(x), int(y)), col)

def rect(img, x0, y0, x1, y1, col):
    for yy in range(int(y0), int(y1) + 1):
        for xx in range(int(x0), int(x1) + 1):
            px(img, xx, yy, col)

def line(img, x0, y0, x1, y1, col):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy

def ellipse_fill(img, cx, cy, rx, ry, col):
    for yy in range(int(cy - ry - 1), int(cy + ry + 2)):
        for xx in range(int(cx - rx - 1), int(cx + rx + 2)):
            nx = (xx - cx) / max(0.5, rx)
            ny = (yy - cy) / max(0.5, ry)
            if nx * nx + ny * ny <= 1.0:
                px(img, xx, yy, col)

def validate_sprite(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: Non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: Invalid RGB {(r,g,b)} at ({x},{y})")


def draw_snowshoe_single(img, cx, top_y, shoe_h=34, max_rx=6.2):
    """Draws a broad teardrop snowshoe leaning slightly backward in 3/4 view."""
    cedar = P["cedar"]
    amber = P["floorwood"]
    orange = P["orange"]
    red = P["red"]
    wood = P["wood"]

    def half_w(t):
        # Broad teardrop: rounded nose at top, widest at t~0.35, tapered tail at bottom
        if t < 0.0:
            return 0.0
        if t < 0.36:
            u = t / 0.36
            return max_rx * math.sin(u * math.pi * 0.5) ** 0.72
        elif t <= 0.86:
            u = (t - 0.36) / 0.50
            return max(1.3, max_rx * (1.0 - 0.76 * (u ** 1.15)))
        else:
            # Tail stem
            return 1.25

    # 1. Interior amber crosswebbing + dark gaps
    for dy in range(2, shoe_h - 3):
        t = dy / float(shoe_h - 1)
        hw = half_w(t)
        y = top_y + dy
        if hw <= 1.6:
            continue
        ix0 = int(math.ceil(cx - hw + 1.5))
        ix1 = int(math.floor(cx + hw - 1.5))
        for x in range(ix0, ix1 + 1):
            # Diagonal lattice crosswebbing
            d1 = (x + y) % 3
            d2 = (x - y) % 3
            if y in (top_y + 9, top_y + 10, top_y + 22):
                # Structural ash crossbars inside frame
                col = cedar[4] if x < cx else cedar[2]
                if y == top_y + 9:
                    col = cedar[5] if x <= cx else cedar[3]
                px(img, x, y, col)
            elif top_y + 11 <= y <= top_y + 13 and abs(x - cx) <= 2:
                # Toe-hole opening under binding
                px(img, x, y, wood[0])
            else:
                if d1 == 0 or d2 == 0:
                    # Amber rawhide strands, lit from top-left
                    if (x - cx) < -1 and dy < shoe_h * 0.55:
                        col = orange[4] if (d1 == 0 and d2 == 0) else amber[4]
                    elif (x - cx) > 2 or dy > shoe_h * 0.68:
                        col = amber[2]
                    else:
                        col = amber[3]
                    px(img, x, y, col)
                else:
                    # Small dark lattice shadow/interstice
                    px(img, x, y, amber[1] if x < cx else wood[1])

    # 2. Bent ash rim (3/4 thickness: top-left lit rim, dark outer/right drop edge)
    for dy in range(0, shoe_h):
        t = dy / float(shoe_h - 1)
        hw = half_w(t)
        y = top_y + dy
        x_left = int(round(cx - hw))
        x_right = int(round(cx + hw))

        if dy == 0:
            for x in range(x_left, x_right + 1):
                px(img, x, y, cedar[0])
        elif dy == 1:
            px(img, x_left, y, cedar[0])
            for x in range(x_left + 1, x_right):
                px(img, x, y, cedar[5] if x <= cx else cedar[4])
            px(img, x_right, y, cedar[0])
        elif t > 0.86:
            # Pinched ash tail with rawhide lashing
            for x in range(x_left, x_right + 1):
                if x == x_left or x == x_right or dy == shoe_h - 1:
                    px(img, x, y, cedar[0])
                else:
                    if dy in (shoe_h - 4, shoe_h - 3):
                        px(img, x, y, amber[3])
                    else:
                        px(img, x, y, cedar[4] if x <= cx else cedar[2])
        else:
            # Left rim wall (lit top-left)
            px(img, x_left, y, cedar[0])
            px(img, x_left + 1, y, cedar[5] if dy < shoe_h * 0.5 else cedar[4])
            if hw > 3.2:
                px(img, x_left + 2, y, cedar[3])

            # Right rim wall (shaded right + 3D side thickness)
            if hw > 3.2:
                px(img, x_right - 2, y, cedar[2])
            px(img, x_right - 1, y, cedar[3] if dy < shoe_h * 0.35 else cedar[1])
            px(img, x_right, y, cedar[0])

    # Top nose bright highlight
    px(img, int(cx - 2), top_y + 1, cedar[6])
    px(img, int(cx - 1), top_y + 1, cedar[6])
    px(img, int(cx - 3), top_y + 2, cedar[6])

    # 3. Red forward-facing bindings (harness + toe strap + heel loop)
    by = top_y + 13
    bx = int(round(cx))
    # Shadow under binding
    rect(img, bx - 3, by + 4, bx + 3, by + 5, red[0])
    # Side wings anchored to crossbars
    line(img, bx - 4, by, bx + 4, by, red[2])
    line(img, bx - 4, by + 1, bx + 4, by + 1, red[1])
    # Raised 3/4 toe cup & straps facing forward
    rect(img, bx - 3, by - 1, bx + 2, by + 3, red[3])
    rect(img, bx - 2, by - 1, bx + 1, by, red[4])
    px(img, bx - 2, by - 1, red[5])  # specular top-left strap highlight
    px(img, bx + 2, by + 1, red[2])
    px(img, bx + 2, by + 2, red[1])
    # Outline around binding harness
    for xx in range(bx - 3, bx + 3):
        px(img, xx, by - 2, red[0])
    px(img, bx - 4, by - 1, red[0])
    px(img, bx + 3, by - 1, red[0])
    px(img, bx + 3, by + 2, red[0])
    # Center buckle / boot notch
    px(img, bx, by + 1, cedar[5])
    px(img, bx - 1, by + 2, red[1])
    # Heel loop arching down
    px(img, bx - 2, by + 4, red[3])
    px(img, bx + 2, by + 4, red[2])
    px(img, bx - 2, by + 5, red[2])
    px(img, bx + 1, by + 5, red[1])
    px(img, bx - 1, by + 6, red[3])
    px(img, bx, by + 6, red[2])
    px(img, bx - 1, by + 7, red[0])
    px(img, bx, by + 7, red[0])


def make_snowshoe_rack():
    """fa-snowshoe-rack: 32x48 px. Two broad teardrop snowshoes lean upright in a low pine stand."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wood = P["wood"]
    darkwood = P["darkwood"]
    ink = P["ink"]

    # Contact shadow on ground (opaque dark ramp shades)
    ellipse_fill(img, 16, 44, 13.5, 2.6, ink[0])
    ellipse_fill(img, 16, 43, 12.5, 2.2, darkwood[0])

    # Back rail of low pine stand (3/4 top-down box frame)
    # Top plane of back rail: y=30..32
    rect(img, 3, 29, 28, 35, wood[0])
    rect(img, 4, 30, 27, 31, wood[5])
    line(img, 4, 30, 25, 30, wood[6])  # top-left lit edge
    rect(img, 4, 32, 27, 34, wood[2])  # inner back face shaded

    # Left & Right side trestle posts (back corners)
    rect(img, 2, 28, 5, 42, wood[0])
    rect(img, 3, 29, 4, 30, wood[6])  # post top plane
    rect(img, 3, 31, 4, 41, wood[4])  # post front

    rect(img, 26, 28, 29, 42, wood[0])
    rect(img, 27, 29, 28, 30, wood[5])  # post top plane
    rect(img, 27, 31, 28, 41, wood[3])  # post front

    # Bottom trough floor of pine stand (visible between shoes)
    rect(img, 4, 35, 27, 39, wood[1])
    line(img, 5, 36, 26, 36, wood[2])

    # Side Connecting End Boards (3/4 depth connecting back post to front post)
    # Left end board: x=2..5, y=31..44
    rect(img, 2, 31, 5, 44, wood[0])
    rect(img, 3, 32, 4, 35, wood[5])  # angled top edge of side board
    rect(img, 3, 36, 4, 43, wood[4])

    # Right end board: x=26..29, y=31..44
    rect(img, 26, 31, 29, 44, wood[0])
    rect(img, 27, 32, 28, 35, wood[4])
    rect(img, 27, 36, 28, 43, wood[2])

    # Center wooden divider slat inside trough
    rect(img, 15, 30, 16, 39, wood[0])
    px(img, 15, 31, wood[5])
    px(img, 16, 31, wood[4])
    line(img, 15, 32, 15, 38, wood[3])

    # Draw the two broad teardrop snowshoes leaning upright into the stand
    # Left snowshoe centered around x=9.5, Right snowshoe centered around x=22.0
    draw_snowshoe_single(img, 9.5, 3, shoe_h=36, max_rx=6.2)
    draw_snowshoe_single(img, 22.0, 4, shoe_h=35, max_rx=6.2)

    # Front rail & front feet of the low pine stand (overlapping the snowshoe tails!)
    # Front rail top plane (3/4 top-down clearly visible) y=36..38, front face y=39..43
    rect(img, 2, 35, 29, 44, wood[0])
    # Left front post cap
    rect(img, 2, 34, 5, 45, wood[0])
    rect(img, 3, 35, 4, 36, wood[6])
    rect(img, 3, 37, 4, 44, wood[4])
    px(img, 3, 37, wood[5])

    # Right front post cap
    rect(img, 26, 34, 29, 45, wood[0])
    rect(img, 27, 35, 28, 36, wood[5])
    rect(img, 27, 37, 28, 44, wood[2])
    px(img, 27, 37, wood[3])

    # Front horizontal pine rail
    # Top plane (y=36..37)
    rect(img, 5, 36, 26, 37, wood[5])
    line(img, 5, 36, 23, 36, wood[6])  # bright top-left highlight
    # Cast shadow slightly under snowshoes on rail top
    for sx in (8, 9, 10, 21, 22, 23):
        px(img, sx, 36, wood[4])
        px(img, sx, 37, wood[3])

    # Front vertical face of pine rail (y=38..42)
    rect(img, 5, 38, 26, 42, wood[4])
    line(img, 5, 38, 25, 38, wood[5])  # bevel highlight
    line(img, 5, 40, 18, 40, wood[3])  # wood grain streak
    line(img, 14, 41, 26, 41, wood[3])
    line(img, 5, 42, 26, 42, wood[2])  # bottom underside shade
    # Peg / dowel joinery detail on front posts
    px(img, 4, 39, wood[2])
    px(img, 4, 41, wood[2])
    px(img, 27, 39, wood[1])
    px(img, 27, 41, wood[1])

    # Gap under middle of stand showing dark shadow between feet
    rect(img, 7, 44, 24, 45, darkwood[0])
    line(img, 6, 43, 25, 43, wood[0])

    return img


def draw_ice_box(img, x, y, w, depth, front_h, skew=-3):
    """
    Draws a square-cut 3/4 top-down translucent blue ice block.
    Top plane is a slight parallelogram skewed by `skew` so top, front, and right side read cleanly.
    """
    glass = P["glass"]
    cw = P["coolwhite"]
    blue = P["blue"]

    # Coordinates:
    # Front-top edge: (x, y + depth) to (x + w - 1, y + depth)
    # Back-top edge:  (x - skew, y) to (x - skew + w - 1, y)
    # Front-bottom:   (x, y + depth + front_h) to (x + w - 1, y + depth + front_h)
    # Right-back-bottom: (x - skew + w - 1, y + front_h)

    # 1. Top Plane
    for dy in range(0, depth + 1):
        t = dy / float(max(1, depth))
        row_y = y + dy
        ox = int(round(-skew * (1.0 - t)))
        x0 = x + ox
        x1 = x + ox + w - 1
        for xx in range(x0, x1 + 1):
            if dy == 0 or xx == x0 or xx == x1:
                px(img, xx, row_y, glass[0])
            elif dy == 1:
                px(img, xx, row_y, cw[4] if xx < x0 + w * 0.7 else glass[5])
            elif xx == x0 + 1:
                px(img, xx, row_y, cw[5])
            else:
                # Smooth icy top sheen gradient
                u = (xx - x0) / float(max(1, w))
                if u + t * 0.4 < 0.65:
                    col = glass[6]
                elif u + t * 0.4 < 1.05:
                    col = glass[5]
                else:
                    col = glass[4]
                px(img, xx, row_y, col)

    # 2. Front Face
    fy0 = y + depth
    fy1 = fy0 + front_h
    for yy in range(fy0, fy1 + 1):
        v = (yy - fy0) / float(max(1, front_h))
        for xx in range(x, x + w):
            u = (xx - x) / float(max(1, w - 1))
            if xx == x or xx == x + w - 1 or yy == fy1:
                px(img, xx, yy, glass[0])
            elif yy == fy0:
                # Crisp bright front-top bevel edge
                px(img, xx, yy, cw[5] if u < 0.75 else glass[6])
            elif yy == fy0 + 1:
                px(img, xx, yy, glass[6] if u < 0.6 else glass[5])
            elif xx == x + 1:
                px(img, xx, yy, glass[6] if v < 0.65 else glass[5])
            else:
                # Translucent ice body gradient (darker deeper & toward bottom-right)
                val = u * 0.45 + v * 0.65
                # Subtle internal ice refraction bands
                band = ((xx - x) + (yy - fy0) * 2) % 9
                if val < 0.38:
                    col = glass[5] if band != 0 else glass[6]
                elif val < 0.72:
                    col = glass[4] if band != 1 else glass[5]
                elif val < 0.94:
                    col = glass[3]
                else:
                    col = glass[2]
                px(img, xx, yy, col)

    # 3. Right Side Face (shaded 3/4 depth)
    if skew < 0:
        side_w = -skew
        for sx_off in range(1, side_w + 1):
            xx = x + w - 1 + sx_off
            t = sx_off / float(side_w)
            top_sy = int(round(y + depth * (1.0 - t)))
            bot_sy = top_sy + front_h
            for yy in range(top_sy, bot_sy + 1):
                if sx_off == side_w or yy == top_sy or yy == bot_sy:
                    px(img, xx, yy, glass[0])
                elif yy == top_sy + 1:
                    px(img, xx, yy, glass[4])
                else:
                    v = (yy - top_sy) / float(max(1, front_h))
                    px(img, xx, yy, glass[2] if v < 0.55 else glass[1])


def draw_straw_patch(img, cx, cy, rx, ry, seed_val, dense=True):
    """Draws Golden/Tan packing straw strands across upper ice faces."""
    rng = random.Random(seed_val)
    straw = P["straw"]

    # Base mat of straw in center
    if dense:
        for yy in range(int(cy - ry + 1), int(cy + ry)):
            for xx in range(int(cx - rx + 1), int(cx + rx)):
                nx = (xx - cx) / max(1.0, rx)
                ny = (yy - cy) / max(1.0, ry)
                if nx * nx + ny * ny <= 0.72:
                    c = straw[3] if (xx + yy) % 2 == 0 else straw[2]
                    if nx + ny < -0.2:
                        c = straw[4]
                    px(img, xx, yy, c)

    # Crisscrossing individual straw stalks overhanging edges slightly
    count = 16 if dense else 10
    for i in range(count):
        ang = rng.uniform(-0.65, 0.65) + (0.3 if i % 2 == 0 else -0.3)
        sx = cx + rng.uniform(-rx * 0.6, rx * 0.6)
        sy = cy + rng.uniform(-ry * 0.5, ry * 0.5)
        hlen = rng.uniform(2.5, rx * 0.85)
        x0 = int(round(sx - math.cos(ang) * hlen))
        y0 = int(round(sy - math.sin(ang) * hlen * 0.55))
        x1 = int(round(sx + math.cos(ang) * hlen))
        y1 = int(round(sy + math.sin(ang) * hlen * 0.55))
        shade = straw[5] if i % 4 == 0 else (straw[4] if i % 2 == 0 else straw[3])
        # Slight dark underside pixel at tips for crispness
        px(img, x0, y0 + 1, straw[0])
        px(img, x1, y1 + 1, straw[1])
        line(img, x0, y0, x1, y1, shade)

    # Outline key dark straw shadow accents so straw pops cleanly against bright ice
    for yy in range(int(cy - ry), int(cy + ry + 1)):
        for xx in range(int(cx - rx), int(cx + rx + 1)):
            if img.getpixel((xx, yy)) in (straw[3], straw[4], straw[5]):
                # Add subtle bottom shadow speck inside mat
                if (xx * 7 + yy * 13) % 11 == 0 and yy + 1 < img.size[1]:
                    cur_below = img.getpixel((xx, yy + 1))
                    if cur_below not in straw:
                        px(img, xx, yy + 1, straw[1])


def make_ice_block_stack():
    """fa-ice-block-stack: 48x32 px. Three square-cut blue ice blocks in a stepped stack, straw on top, white diagonal fracture in largest front block."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    glass = P["glass"]
    white = P["white"]
    cw = P["coolwhite"]
    ink = P["ink"]
    tile = P["tile"]

    # Ground contact shadow under stepped stack
    ellipse_fill(img, 25, 28, 20.5, 3.0, ink[0])
    ellipse_fill(img, 18, 29, 14.5, 2.2, glass[0])
    rect(img, 5, 28, 43, 29, glass[0])

    # BLOCK 1 (Back-Right lower stepped block): x=24, y=10, w=18, depth=6, front_h=11, skew=-3
    # Occupies x=24..44, y=10..27
    draw_ice_box(img, x=24, y=10, w=18, depth=6, front_h=11, skew=-3)

    # BLOCK 2 (Upper-Left stepped block sitting high): x=12, y=3, w=17, depth=6, front_h=10, skew=-3
    # Occupies x=12..31, y=3..19
    # Contact shadow of Block 2 onto Block 1
    rect(img, 24, 15, 32, 20, glass[1])
    draw_ice_box(img, x=12, y=3, w=17, depth=6, front_h=10, skew=-3)

    # Packing straw across upper face of Block 2 and Block 1's exposed step
    draw_straw_patch(img, cx=22, cy=6, rx=7.5, ry=2.6, seed_val=101, dense=True)
    draw_straw_patch(img, cx=36, cy=13, rx=5.5, ry=2.2, seed_val=202, dense=False)

    # BLOCK 3 (Largest Front-Left block): x=4, y=11, w=23, depth=7, front_h=11, skew=-3
    # Occupies x=4..29, y=11..29 (Top plane is 7px out of 18px total block height ~ 39%)
    # Cast shadow of Block 3's right side onto Block 1's front face
    rect(img, 27, 17, 31, 27, glass[1])
    line(img, 31, 17, 31, 26, glass[2])

    draw_ice_box(img, x=4, y=11, w=23, depth=7, front_h=11, skew=-3)

    # Subtle ambient shadow where Block 2 sits behind/above Block 3's back edge
    line(img, 10, 12, 26, 12, glass[4])

    # Straw scattered across the upper face of the largest front block (top plane y=11..18)
    draw_straw_patch(img, cx=16, cy=14.5, rx=8.5, ry=2.6, seed_val=303, dense=True)
    # A couple overhanging wisps of straw dripping over the front-top ice bevel (y=18..20)
    straw = P["straw"]
    line(img, 11, 17, 10, 20, straw[4])
    px(img, 10, 21, straw[1])
    line(img, 19, 17, 21, 19, straw[5])
    px(img, 21, 20, straw[1])

    # White diagonal internal fracture visible inside the largest front block!
    # Front face of largest block is x=5..25, y=19..28
    # Deep refraction dark shadow plane adjacent to the white fracture plane
    frac_pts = [
        (8, 20), (9, 20), (10, 21), (11, 22), (12, 22), (13, 23),
        (14, 24), (15, 24), (16, 25), (17, 26), (18, 26), (19, 27), (20, 27)
    ]
    for fx, fy in frac_pts:
        px(img, fx, fy + 1, glass[2])     # internal depth shadow below crack
        px(img, fx + 1, fy - 1, cw[4])    # icy internal plane reflection above crack
    for fx, fy in frac_pts:
        px(img, fx, fy, white[6])         # crisp bright white diagonal fracture

    # Secondary branching micro-fissures off the main diagonal fracture
    px(img, 13, 22, white[5])
    px(img, 14, 21, cw[5])
    px(img, 15, 21, cw[4])
    px(img, 16, 26, white[5])
    px(img, 15, 27, cw[4])
    # Faint trace of the fracture plane continuing back into the translucent top plane
    px(img, 7, 19, white[6])
    px(img, 8, 17, cw[5])
    px(img, 9, 16, cw[4])

    # Crisp specular corner gleams on all 3 ice blocks
    px(img, 5, 18, white[6])
    px(img, 6, 18, white[6])
    px(img, 13, 9, white[6])
    px(img, 25, 16, white[6])

    return img


def make_snow_roller():
    """fa-snow-roller: 48x32 px. Wide spruce drum between two wooden tow shafts, snow caught on upper slats, dark axle pin centered in near circular end."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cedar = P["cedar"]      # spruce drum slats (warm golden spruce)
    wood = P["wood"]        # sturdy wooden tow shafts & frame
    darkwood = P["darkwood"]
    steel = P["steel"]      # dark iron axle pin & hardware
    white = P["white"]      # bright snow
    cw = P["coolwhite"]     # shaded snow
    ink = P["ink"]

    # 1. Ground contact shadow under drum & resting tow shafts
    ellipse_fill(img, 19, 27, 15.0, 3.2, ink[0])
    ellipse_fill(img, 19, 26, 13.5, 2.5, darkwood[0])
    # Shadow under resting front tow shaft tips (bottom-right)
    ellipse_fill(img, 41, 27, 5.5, 1.6, ink[0])

    # 2. Far/Back Tow Shaft (extends from behind far drum end x=9,y=11 forward-right to x=45,y=21)
    # Drawn BEFORE drum so the drum naturally occludes its rear half
    line(img, 7, 10, 45, 20, wood[0])
    line(img, 7, 11, 45, 21, wood[5])  # lit top edge of shaft
    line(img, 7, 12, 45, 22, wood[3])  # side face of shaft
    line(img, 7, 13, 45, 23, wood[0])  # bottom outline
    # Rear cross-frame timber behind drum connecting the two shafts at the axle line
    line(img, 6, 9, 26, 16, wood[0])
    line(img, 6, 10, 26, 17, wood[5])
    line(img, 6, 11, 26, 18, wood[3])

    # 3. Wide Spruce Drum (3/4 cylinder axis from far-left (10, 14) to near-right (26, 18))
    # Radius: rx_end = 5.5, ry_end = 8.5 (tall rounded circular end viewed in 3/4)
    c0x, c0y = 10.0, 14.5
    c1x, c1y = 26.0, 18.0
    rx, ry = 5.5, 8.5

    # Drum barrel body made of 12 distinct spruce slats wrapped around the cylinder
    num_slats = 12
    # Sweep densely along cylinder axis u in [0, 1] and angle theta
    # Fill outline & interior of barrel first
    steps_u = 40
    for iu in range(steps_u + 1):
        u = iu / float(steps_u)
        cx = c0x + (c1x - c0x) * u
        cy = c0y + (c1y - c0y) * u
        for yy in range(int(cy - ry - 1), int(cy + ry + 2)):
            dy = (yy - cy) / ry
            if abs(dy) <= 1.0:
                dx_span = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
                # Only draw the barrel body + far cap curve
                x_start = int(round(cx - dx_span))
                x_end = int(round(cx + dx_span))
                for xx in range(x_start, x_end + 1):
                    # Angle around cylinder front/top surface: dy in [-1 (top), +1 (bottom)]
                    theta = math.asin(max(-1.0, min(1.0, dy)))  # -pi/2 (top) to +pi/2 (bottom)
                    slat_f = (theta + math.pi * 0.5) / math.pi * 7.0
                    slat_idx = int(slat_f)
                    slat_frac = slat_f - slat_idx

                    # Top-left lighting across cylinder curvature
                    if slat_frac < 0.14:
                        # Dark seam groove between spruce slats!
                        col = cedar[1] if dy < 0.2 else cedar[0]
                    else:
                        if dy < -0.55:
                            col = cedar[6] if u < 0.65 else cedar[5]
                        elif dy < -0.15:
                            col = cedar[5]
                        elif dy < 0.30:
                            col = cedar[4]
                        elif dy < 0.68:
                            col = cedar[3]
                        else:
                            col = cedar[2]
                        # Wood grain variation
                        if ((xx + slat_idx * 3) % 7 == 0) and col != cedar[6]:
                            col = cedar[max(1, cedar.index(col) - 1)]
                    px(img, xx, yy, col)

    # Clean dark outer contour around the barrel silhouette (cedar[0])
    w_img, h_img = img.size
    barrel_mask = set()
    for yy in range(h_img):
        for xx in range(w_img):
            if img.getpixel((xx, yy)) in cedar:
                barrel_mask.add((xx, yy))
    for (xx, yy) in barrel_mask:
        for nx, ny in ((xx - 1, yy), (xx + 1, yy), (xx, yy - 1), (xx, yy + 1)):
            if (nx, ny) not in barrel_mask:
                px(img, xx, yy, cedar[0])
                break

    # Two dark iron hoop bands strapping the spruce slats near the ends of the drum
    for u_band in (0.14, 0.84):
        bcx = c0x + (c1x - c0x) * u_band
        bcy = c0y + (c1y - c0y) * u_band
        for deg in range(105, 265, 3):
            rad = math.radians(deg)
            bx = int(round(bcx + rx * math.cos(rad)))
            by = int(round(bcy + ry * math.sin(rad)))
            dy = math.sin(rad)
            bcol = steel[4] if dy < -0.4 else (steel[2] if dy < 0.3 else steel[1])
            px(img, bx, by, bcol)

    # 4. Near Circular End of Spruce Drum at (c1x=26, c1y=18)
    # Clearly drawn as a circular/elliptical wooden bulkhead recessed 1px with vertical/radial planks
    for yy in range(int(c1y - ry - 1), int(c1y + ry + 2)):
        for xx in range(int(c1x - rx - 1), int(c1x + rx + 2)):
            nx = (xx - c1x) / rx
            ny = (yy - c1y) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.78:
                    # Outer spruce rim bevel of near circular end
                    if d2 >= 0.90:
                        px(img, xx, yy, cedar[0])
                    else:
                        px(img, xx, yy, cedar[5] if (nx + ny) < -0.2 else cedar[2])
                else:
                    # End-disc spruce planks (shaded slightly right-facing plane in 3/4 view)
                    plank_seam = ((xx - int(c1x)) % 3 == 0)
                    if plank_seam:
                        px(img, xx, yy, cedar[1])
                    else:
                        if nx + ny < -0.35:
                            px(img, xx, yy, cedar[4])
                        elif nx + ny < 0.35:
                            px(img, xx, yy, cedar[3])
                        else:
                            px(img, xx, yy, cedar[2])

    # 5. Snow caught on the upper slats of the wide spruce drum!
    # Upper surface runs from far-top (10, 6) to near-top (26, 9.5) across the top 3-4 slats
    for iu in range(3, 36):
        u = iu / 38.0
        cx = c0x + (c1x - c0x) * u
        cy = c0y + (c1y - c0y) * u
        # Clumped snow patches caught along the upper slat grooves
        for slat_ang in (-1.35, -1.02, -0.68, -0.35):
            # Organic snow patch modulation so it reads as caught snow along slats, not a solid blanket
            wave = math.sin(u * 11.0 + slat_ang * 5.0)
            if slat_ang > -0.5 and wave < -0.15:
                continue
            sx = int(round(cx + rx * math.cos(math.pi - math.acos(0.0) + 0.0) - rx * 0.65 * math.cos(slat_ang + 1.57)))
            # Simpler exact surface coordinate on upper-left/top arc of barrel:
            sy = int(round(cy + ry * math.sin(slat_ang)))
            dx_arc = rx * math.sqrt(max(0.0, 1.0 - math.sin(slat_ang) ** 2))
            sx = int(round(cx - dx_arc * 0.55))

            if slat_ang < -0.85:
                # Crest snow (brightest top-left light)
                px(img, sx, sy, white[6])
                px(img, sx + 1, sy, white[6] if u < 0.7 else white[5])
                px(img, sx, sy + 1, cw[4])
            else:
                # Lower caught snow ridge in slat groove
                px(img, sx, sy, white[5])
                px(img, sx, sy + 1, cw[3])

    # Extra crisp snow drifts settled across the very top crest of the drum
    for step in range(0, 15):
        t = step / 14.0
        tx = int(round(9 + 15 * t))
        ty = int(round(6 + 3.4 * t))
        px(img, tx, ty, cw[2])          # soft snow outline against background
        px(img, tx, ty + 1, white[6])   # bright snow top
        px(img, tx + 1, ty + 1, white[6])
        px(img, tx, ty + 2, white[5] if step % 3 != 0 else cw[4])
        if step in (2, 3, 6, 7, 8, 11, 12):
            px(img, tx - 1, ty + 3, white[6])
            px(img, tx - 1, ty + 4, cw[3])

    # 6. Dark Axle Pin & Iron Collar centered in the near circular end (26, 18)
    ax, ay = int(round(c1x)), int(round(c1y))
    # Iron washer plate
    rect(img, ax - 2, ay - 2, ax + 2, ay + 2, steel[0])
    rect(img, ax - 1, ay - 2, ax + 1, ay + 2, steel[2])
    rect(img, ax - 2, ay - 1, ax + 2, ay + 1, steel[2])
    px(img, ax - 1, ay - 1, steel[4])  # top-left metallic glint on washer
    # Dark protruding center axle pin + cotter pin shadow
    rect(img, ax - 1, ay, ax + 1, ay + 1, steel[0])
    px(img, ax, ay, steel[3])          # pin tip highlight
    px(img, ax + 1, ay + 1, ink[0])    # deep dark pin shadow

    # 7. Near/Front Wooden Tow Shaft & Hitch Crossbar
    # Starts at an iron bracket over/around the near axle, angles forward-right parallel/converging with far shaft
    # Near shaft runs from (27, 19) down-right to (42, 26) so the drum's circular end & axle pin stay 100% unobstructed!
    # Iron hitch strap linking axle collar to near tow shaft (passing cleanly below/right of axle center)
    line(img, ax + 1, ay + 1, 29, 20, steel[1])
    px(img, ax + 2, ay, steel[3])
    px(img, 28, 20, steel[0])

    # Near Wooden Tow Shaft: (28, 19) -> (42, 26)
    line(img, 28, 18, 43, 25, wood[0])  # top dark outline
    line(img, 28, 19, 43, 26, wood[6])  # bright top plane of shaft
    line(img, 28, 20, 43, 27, wood[4])  # front face of shaft
    line(img, 28, 21, 42, 28, wood[2])  # lower shaded edge
    line(img, 28, 22, 42, 29, wood[0])  # bottom dark outline
    # End cap of near tow shaft
    px(img, 43, 26, wood[3])
    px(img, 43, 27, wood[1])
    px(img, 44, 26, wood[0])
    px(img, 44, 27, wood[0])

    # Wooden Singletree / Cross-brace tying the two tow shafts together near the front (x=36..41)
    line(img, 36, 22, 41, 19, wood[0])
    line(img, 37, 22, 42, 19, wood[5])
    line(img, 37, 23, 42, 20, wood[3])
    line(img, 38, 23, 42, 21, wood[0])
    # Iron hitch ring in middle of front cross-brace
    px(img, 40, 21, steel[0])
    px(img, 41, 21, steel[4])
    px(img, 41, 22, steel[1])

    # Re-touch far shaft tip cap so both shaft ends look crisp
    px(img, 45, 21, wood[3])
    px(img, 46, 21, wood[0])
    px(img, 46, 22, wood[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-snowshoe-rack": (make_snowshoe_rack(), (32, 48)),
        "fa-ice-block-stack": (make_ice_block_stack(), (48, 32)),
        "fa-snow-roller": (make_snow_roller(), (48, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: Expected RGBA mode, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()