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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put_px(img, x, y, col)


def draw_shadow_oval(img, cx, cy, rx, ry):
    fill_ellipse(img, cx, cy, rx, ry, PAL["pavement"][1])
    if rx > 1.5 and ry > 0.8:
        fill_ellipse(img, cx, cy, rx - 1.4, max(0.7, ry - 0.6), PAL["pavement"][0])


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-fairy-button-cymbals (32x32)
# ---------------------------------------------------------------------------
def draw_fairy_button_cymbals():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    yel = PAL["yellow"]
    fol = PAL["foliage"]

    # 1. Soft opaque contact shadows under both stands
    draw_shadow_oval(img, 8.0, 28.5, 5.6, 1.9)
    draw_shadow_oval(img, 23.0, 28.5, 5.6, 1.9)
    fill_rect(img, 13, 28, 18, 29, PAL["pavement"][1])

    # 2. Forked wooden twig stands (built from thick pixel masks for clean outlines)
    def add_disk(mask, cx, cy, r):
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if 0 <= x < 32 and 0 <= y < 32:
                    if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                        mask.add((x, y))

    def add_seg(mask, x0, y0, x1, y1, r):
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 3), 1)
        for i in range(steps + 1):
            t = i / steps
            add_disk(mask, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r)

    twig_mask = set()
    # Left stand: root toes, sturdy trunk, Y-fork cradling left tilted button
    add_seg(twig_mask, 4.0, 28.0, 7.5, 26.5, 1.3)
    add_seg(twig_mask, 11.5, 28.5, 8.0, 26.5, 1.3)
    add_seg(twig_mask, 7.7, 27.0, 7.7, 21.5, 1.7)
    add_seg(twig_mask, 7.5, 22.0, 3.6, 15.0, 1.4)
    add_seg(twig_mask, 8.0, 22.0, 12.2, 18.0, 1.4)

    # Right stand: root toes, sturdy trunk, Y-fork cradling right tilted button
    add_seg(twig_mask, 19.5, 28.5, 23.0, 26.5, 1.3)
    add_seg(twig_mask, 27.0, 28.0, 23.5, 26.5, 1.3)
    add_seg(twig_mask, 23.3, 27.0, 23.3, 21.5, 1.7)
    add_seg(twig_mask, 23.0, 22.0, 18.8, 18.0, 1.4)
    add_seg(twig_mask, 23.5, 22.0, 27.4, 15.0, 1.4)

    for (x, y) in twig_mask:
        is_edge = any((x + dx, y + dy) not in twig_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, wood[0])
        else:
            # Shade left-to-right across local branch width with bark texture
            left_open = (x - 1, y) not in twig_mask or (x - 2, y) not in twig_mask
            top_open = (x, y - 1) not in twig_mask or (x, y - 2) not in twig_mask
            if left_open and top_open:
                put_px(img, x, y, wood[5])
            elif left_open:
                put_px(img, x, y, wood[4] if (x + y) % 3 != 0 else wood[5])
            elif (x + 2, y) not in twig_mask:
                put_px(img, x, y, wood[2] if y < 26 else wood[1])
            else:
                put_px(img, x, y, wood[3])

    # Small fairy sprout leaves on the outer twigs
    leaf_l = [
        (3, 22, fol[0]), (4, 22, fol[0]), (2, 23, fol[0]), (5, 23, fol[0]),
        (3, 24, fol[0]), (4, 24, fol[0]), (5, 24, fol[0]),
        (3, 23, fol[5]), (4, 23, fol[3]),
    ]
    leaf_r = [
        (27, 22, fol[0]), (28, 22, fol[0]), (26, 23, fol[0]), (29, 23, fol[0]),
        (26, 24, fol[0]), (27, 24, fol[0]), (28, 24, fol[0]),
        (27, 23, fol[4]), (28, 23, fol[2]),
    ]
    for lx, ly, lc in leaf_l + leaf_r:
        put_px(img, lx, ly, lc)

    # 3. Two wide brass buttons tilted inward toward each other with thick front golden rims
    def draw_tilted_brass_button(cx, cy, theta, holes):
        cos_t = math.cos(theta)
        sin_t = math.sin(theta)
        rx, ry = 6.9, 4.5
        rim_depth = 4

        top_mask = {}
        for y in range(2, 24):
            for x in range(0, 32):
                dx = x - cx
                dy = y - cy
                u = dx * cos_t + dy * sin_t
                v = -dx * sin_t + dy * cos_t
                rn = math.sqrt((u / rx) ** 2 + (v / ry) ** 2)
                if rn <= 1.0:
                    top_mask[(x, y)] = (u, v, rn)

        rim_mask = {}
        for y in range(2, 25):
            for x in range(0, 32):
                if (x, y) not in top_mask:
                    for d in range(1, rim_depth + 1):
                        if (x, y - d) in top_mask:
                            rim_mask[(x, y)] = d
                            break

        union_mask = set(top_mask.keys()) | set(rim_mask.keys())

        # Render top plane
        for (x, y), (u, v, rn) in top_mask.items():
            is_outer = any((x + dx, y + dy) not in union_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            is_front_lip = (x, y + 1) in rim_mask
            if is_outer:
                put_px(img, x, y, yel[0])
            elif is_front_lip:
                # Bright beveled front lip separating top plane from thick vertical golden rim
                if x - cx < 1.5:
                    put_px(img, x, y, yel[5])
                elif x - cx < 4.2:
                    put_px(img, x, y, yel[4])
                else:
                    put_px(img, x, y, yel[3])
            elif rn > 0.60:
                # Raised outer button bezel (lit from top-left)
                light_dir = (x - cx) * 0.65 + (y - cy) * 0.95
                if light_dir < -2.2:
                    put_px(img, x, y, yel[5])
                elif light_dir < 1.2:
                    put_px(img, x, y, yel[4])
                elif light_dir < 3.8:
                    put_px(img, x, y, yel[3])
                else:
                    put_px(img, x, y, yel[2])
            else:
                # Sunken inner dish (concave shading: darker upper-left wall, brighter lower-right floor)
                dish_dir = (x - cx) * 0.6 + (y - cy) * 0.9
                if rn > 0.44 and dish_dir < -0.6:
                    put_px(img, x, y, yel[2])
                elif dish_dir > 1.4:
                    put_px(img, x, y, yel[4])
                else:
                    put_px(img, x, y, yel[3])

        # Render thick golden front rim facing forward
        for (x, y), d in rim_mask.items():
            is_outer = any((x + dx, y + dy) not in union_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_outer or d == rim_depth:
                put_px(img, x, y, yel[0])
            else:
                rel_x = (x - cx) / rx
                if d == 2:
                    # Machined golden rim groove across the thick cylinder edge
                    if -0.65 <= rel_x <= -0.15:
                        col = yel[4]
                    elif rel_x < 0.25:
                        col = yel[3]
                    elif rel_x < 0.60:
                        col = yel[2]
                    else:
                        col = yel[1]
                else:
                    # Specular brass cylinder wall
                    if -0.65 <= rel_x <= -0.15:
                        col = yel[5] if d == 1 else yel[4]
                    elif rel_x < 0.28:
                        col = yel[4] if d == 1 else yel[3]
                    elif rel_x < 0.62:
                        col = yel[2]
                    else:
                        col = yel[1]
                put_px(img, x, y, col)

        # Render 4 distinct dark buttonholes across each top face
        for hx, hy in holes:
            put_px(img, hx, hy, wood[0])
            put_px(img, hx + 1, hy, yel[0])
            # Crisp bottom-right rim glint on each hole
            if (hx + 1, hy + 1) in top_mask:
                put_px(img, hx + 1, hy + 1, yel[5])

    left_holes = [(6, 7), (10, 8), (5, 9), (9, 10)]
    right_holes = [(24, 7), (20, 8), (25, 9), (21, 10)]

    draw_tilted_brass_button(8.0, 9.3, 0.34, left_holes)
    draw_tilted_brass_button(23.0, 9.3, -0.34, right_holes)

    # 4. Small front twig fork tips clasping the bottom rims of the buttons
    clasps = [
        # Left outer & inner fork tips
        (2, 14, wood[0]), (3, 13, wood[0]), (4, 14, wood[0]), (3, 14, wood[5]), (3, 15, wood[4]),
        (11, 17, wood[0]), (12, 16, wood[0]), (13, 17, wood[0]), (12, 17, wood[4]), (12, 18, wood[3]),
        # Right inner & outer fork tips
        (18, 17, wood[0]), (19, 16, wood[0]), (20, 17, wood[0]), (19, 17, wood[4]), (19, 18, wood[3]),
        (27, 14, wood[0]), (28, 13, wood[0]), (29, 14, wood[0]), (28, 14, wood[4]), (28, 15, wood[2]),
    ]
    for cx_p, cy_p, cc in clasps:
        put_px(img, cx_p, cy_p, cc)

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-daisy-pedal-car (48x32)
# ---------------------------------------------------------------------------
def draw_daisy_pedal_car():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wht = PAL["white"]
    yel = PAL["yellow"]
    fol = PAL["foliage"]
    mos = PAL["moss"]
    wood = PAL["wood"]
    strw = PAL["straw"]

    # Helper for ribbed green seed wheels (with 3D side tread thickness & wooden seed hub)
    def draw_seed_wheel(cx, cy, rx, ry, tread_w, is_far=False):
        # 3D tread cylinder shifted right
        tread_pts = set()
        face_pts = {}
        for y in range(int(cy - ry - 2), int(cy + ry + 3)):
            for x in range(int(cx - rx - 2), int(cx + rx + tread_w + 3)):
                if 0 <= x < 48 and 0 <= y < 32:
                    d_face = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
                    if d_face <= 1.0:
                        face_pts[(x, y)] = d_face
                    else:
                        for tw in range(1, tread_w + 1):
                            if (((x - tw - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) <= 1.0:
                                tread_pts.add((x, y))
                                break

        all_pts = set(face_pts.keys()) | tread_pts
        for (x, y) in tread_pts:
            edge = any((x + dx, y + dy) not in all_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if edge:
                put_px(img, x, y, fol[0])
            else:
                put_px(img, x, y, fol[2] if y < cy else fol[1])

        for (x, y), d in face_pts.items():
            edge = any((x + dx, y + dy) not in all_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            on_seam = (x + 1, y) in tread_pts
            if edge:
                put_px(img, x, y, fol[0])
            elif on_seam and d > 0.78:
                put_px(img, x, y, fol[1])
            else:
                # Radial ribbed seed ridges + top-left lighting
                ang = math.atan2(y - cy, x - cx)
                rib = int(round((ang + math.pi) / (math.pi / 4.0))) % 2 == 0
                light = (x - cx) * 0.7 + (y - cy) * 0.85
                if is_far:
                    if light < -1.0:
                        col = fol[5] if rib else fol[4]
                    elif light < 1.2:
                        col = fol[4] if rib else fol[3]
                    else:
                        col = fol[2]
                else:
                    if light < -1.5:
                        col = fol[6] if rib else fol[5]
                    elif light < 0.8:
                        col = fol[5] if rib else fol[4]
                    elif light < 2.4:
                        col = fol[4] if rib else fol[3]
                    else:
                        col = fol[2] if rib else fol[1]
                put_px(img, x, y, col)

        # Seed core / wooden axle hubcap
        hx, hy = int(round(cx)), int(round(cy))
        if is_far:
            put_px(img, hx - 1, hy, wood[4])
            put_px(img, hx, hy, strw[4])
            put_px(img, hx, hy + 1, wood[1])
        else:
            fill_rect(img, hx - 1, hy - 1, hx + 1, hy + 1, wood[0])
            put_px(img, hx - 1, hy - 1, strw[4])
            put_px(img, hx, hy - 1, wood[5])
            put_px(img, hx - 1, hy, wood[4])
            put_px(img, hx, hy, wood[3])

    # 1. Soft ground contact shadow under car body, nose, and wheels
    draw_shadow_oval(img, 25.5, 28.2, 18.0, 2.2)
    draw_shadow_oval(img, 13.5, 28.8, 5.5, 1.8)
    draw_shadow_oval(img, 35.5, 28.8, 5.5, 1.8)
    fill_ellipse(img, 8.0, 26.5, 4.5, 1.2, PAL["pavement"][1])

    # 2. Far-side green seed wheels (protruding clearly on upper-left & upper-right outboard axles)
    draw_seed_wheel(13.5, 9.2, 3.9, 3.8, 1, is_far=True)
    draw_seed_wheel(36.5, 9.2, 3.9, 3.8, 1, is_far=True)
    # Outboard wooden axle struts connecting far wheels to chassis
    fill_rect(img, 13, 11, 15, 13, wood[0])
    put_px(img, 14, 12, wood[3])
    fill_rect(img, 35, 11, 37, 13, wood[0])
    put_px(img, 36, 12, wood[3])

    # 3. Far-side & rear cupped white daisy petals (back rim of open cockpit)
    def draw_petal_blob(cx, cy, rx, ry, theta, inner_concave=False):
        ct, st = math.cos(theta), math.sin(theta)
        pts = {}
        for y in range(0, 32):
            for x in range(0, 48):
                dx, dy = x - cx, y - cy
                u = dx * ct + dy * st
                v = -dx * st + dy * ct
                rn = math.sqrt((u / rx) ** 2 + (v / ry) ** 2)
                if rn <= 1.0:
                    pts[(x, y)] = (u, v, rn)
        for (x, y), (u, v, rn) in pts.items():
            edge = any((x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if edge:
                put_px(img, x, y, wht[0])
            else:
                if inner_concave:
                    # Upper rim bright, deeper inside cockpit darker
                    if y <= cy - ry * 0.35:
                        put_px(img, x, y, wht[6] if x < cx + 1 else wht[5])
                    elif y <= cy:
                        put_px(img, x, y, wht[4])
                    elif y <= cy + ry * 0.4:
                        put_px(img, x, y, wht[3])
                    else:
                        put_px(img, x, y, wht[2])
                else:
                    light = (x - cx) * 0.5 + (y - cy) * 0.9
                    if light < -1.5:
                        put_px(img, x, y, wht[6])
                    elif light < 0.5:
                        put_px(img, x, y, wht[5])
                    elif light < 2.2:
                        put_px(img, x, y, wht[4])
                    else:
                        put_px(img, x, y, wht[3])

    # Back-center arch of cupped petals (between the two far wheels so far wheels stay crisp!)
    draw_petal_blob(19.5, 10.5, 3.4, 4.5, -0.15, inner_concave=True)
    draw_petal_blob(25.0, 9.8, 3.8, 4.8, 0.0, inner_concave=True)
    draw_petal_blob(30.5, 10.5, 3.4, 4.5, 0.15, inner_concave=True)

    # Rear-tail cupped daisy petals curving around the right rear end of the car
    draw_petal_blob(41.0, 12.0, 4.5, 3.2, -0.35, inner_concave=False)
    draw_petal_blob(42.2, 15.8, 4.6, 3.2, 0.05, inner_concave=False)
    draw_petal_blob(40.8, 19.2, 4.5, 3.0, 0.35, inner_concave=False)

    # 4. Open cockpit hollow (dark green daisy receptacle floor)
    for y in range(11, 20):
        for x in range(14, 40):
            if ((x - 27.0) / 13.0) ** 2 + ((y - 15.2) / 4.3) ** 2 <= 1.0:
                if y <= 12:
                    put_px(img, x, y, wht[1])
                elif y == 13:
                    put_px(img, x, y, mos[0])
                elif (x + y) % 2 == 0:
                    put_px(img, x, y, mos[1])
                else:
                    put_px(img, x, y, fol[1])

    # Foot pedals & twig steering wheel inside front cockpit
    # Pedals down in footwell
    put_px(img, 16, 16, wood[0])
    put_px(img, 17, 16, wood[5])
    put_px(img, 17, 17, wood[3])
    put_px(img, 18, 17, wood[0])
    # Steering column & wheel angled toward driver seat
    for sx, sy, sc in [
        (16, 15, wood[3]), (17, 14, wood[4]), (18, 13, wood[4]), (19, 12, wood[5]),
        (18, 10, wood[0]), (19, 9, wood[0]), (20, 10, wood[0]),
        (19, 10, wood[6]), (20, 11, wood[5]), (20, 12, wood[4]),
        (19, 13, wood[3]), (21, 11, wood[0]), (20, 13, wood[0]),
    ]:
        put_px(img, sx, sy, sc)

    # 5. Plump yellow daisy-pollen seat right in the center of the open cockpit
    seat_mask = set()
    # Backrest bolster (right side of seat, facing forward-left)
    for y in range(8, 18):
        for x in range(26, 33):
            if ((x - 29.3) / 3.1) ** 2 + ((y - 12.8) / 4.6) ** 2 <= 1.0:
                seat_mask.add((x, y))
    # Bottom seat cushion extending forward-left
    for y in range(13, 19):
        for x in range(21, 30):
            if ((x - 25.5) / 4.2) ** 2 + ((y - 15.6) / 2.6) ** 2 <= 1.0:
                seat_mask.add((x, y))

    for (x, y) in seat_mask:
        edge = any((x + dx, y + dy) not in seat_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            put_px(img, x, y, yel[0])
        else:
            # Separate backrest vs seat cushion crease + pollen-tuft dimple texture
            if x == 27 and 13 <= y <= 16:
                put_px(img, x, y, yel[2])
            elif y <= 10 or (x <= 24 and y == 14):
                put_px(img, x, y, yel[5])
            elif x <= 29 and y <= 14:
                put_px(img, x, y, yel[4] if (x + y) % 3 != 0 else yel[3])
            elif y >= 16 or x >= 30:
                put_px(img, x, y, yel[2] if (x + y) % 2 == 0 else yel[1])
            else:
                put_px(img, x, y, yel[3])

    # 6. Two white petals swept forward as a pointed nose (x=2..16, y=11..22)
    # Upper/far nose petal & lower/near nose petal converging to sharp nose point at x=2, y=16
    nose_upper = set()
    nose_lower = set()
    for x in range(2, 17):
        t = (x - 2) / 14.0  # 0 at tip (x=2), 1 at body join (x=16)
        y_top = int(round(16.0 - 5.2 * (t ** 0.72)))
        y_seam = int(round(16.0 - 0.8 * t))
        y_bot = int(round(16.5 + 5.5 * (t ** 0.78)))
        for y in range(y_top, y_seam + 1):
            nose_upper.add((x, y))
        for y in range(y_seam + 1, y_bot + 1):
            nose_lower.add((x, y))

    nose_all = nose_upper | nose_lower
    for (x, y) in nose_upper:
        if (x - 1, y) not in nose_all or (x, y - 1) not in nose_all:
            put_px(img, x, y, wht[0])
        elif (x, y + 1) in nose_lower:
            # Distinct overlap seam dividing the two swept-forward nose petals
            put_px(img, x, y, wht[1] if x > 5 else wht[0])
        elif (x, y - 2) not in nose_all:
            put_px(img, x, y, wht[6])
        else:
            put_px(img, x, y, wht[5] if x < 11 else wht[4])

    for (x, y) in nose_lower:
        if (x - 1, y) not in nose_all or (x, y + 1) not in nose_all:
            put_px(img, x, y, wht[0])
        elif (x, y - 1) in nose_upper:
            # Bright top bevel of the foreground swept-forward petal
            put_px(img, x, y, wht[6])
        elif (x, y + 2) not in nose_all:
            put_px(img, x, y, wht[2])
        else:
            put_px(img, x, y, wht[5] if y <= 18 else wht[4])

    # Crisp pointed nose tip outline pixel
    put_px(img, 2, 16, wht[0])
    put_px(img, 3, 16, wht[6])

    # 7. Near-side cupped white daisy hull petals (overlapping scalloped front wall)
    hull_petals = [
        (17.0, 16.5, 4.2),
        (22.5, 16.8, 4.2),
        (28.0, 16.8, 4.2),
        (33.5, 16.8, 4.2),
        (38.8, 16.3, 4.0),
    ]
    hull_mask = {}
    for idx, (pcx, pcy_top, prx) in enumerate(hull_petals):
        for x in range(int(pcx - prx), int(pcx + prx + 1)):
            dx_n = (x - pcx) / prx
            if abs(dx_n) <= 1.0:
                arch = int(round(pcy_top + 1.4 * (dx_n ** 2)))
                bot = int(round(23.5 - 0.8 * (((x - 28.0) / 14.0) ** 2)))
                for y in range(arch, bot + 1):
                    hull_mask[(x, y)] = (idx, pcx, arch, bot)

    for (x, y), (idx, pcx, arch, bot) in hull_mask.items():
        if y == arch:
            # Crisp inner rim outline separating near petals from dark cockpit & yellow seat
            put_px(img, x, y, wht[0])
        elif y == bot or (x - 1, y) not in hull_mask or (x + 1, y) not in hull_mask:
            put_px(img, x, y, wht[0])
        elif y == arch + 1:
            put_px(img, x, y, wht[6])
        else:
            # Petal overlap seam crease on the left edge of each overlapping petal
            is_petal_seam = idx > 0 and abs(x - (pcx - 3.0)) < 0.7 and y < bot - 1
            if is_petal_seam:
                put_px(img, x, y, wht[2])
            elif y == arch + 2:
                put_px(img, x, y, wht[5])
            elif y <= bot - 3:
                put_px(img, x, y, wht[4])
            elif y == bot - 2:
                put_px(img, x, y, wht[3])
            else:
                put_px(img, x, y, wht[2])

    # Green calyx / sepal underbody strip beneath the cupped petals
    for x in range(17, 34):
        put_px(img, x, 23, fol[3] if x < 26 else fol[2])
        put_px(img, x, 24, fol[0])

    # 8. Near-side green seed wheels in foreground (chunky 3D ribbed botanical wheels)
    draw_seed_wheel(13.5, 23.8, 4.4, 4.4, 2, is_far=False)
    draw_seed_wheel(35.0, 23.8, 4.4, 4.4, 2, is_far=False)

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-fairy-berry-ink-press (32x32)
# ---------------------------------------------------------------------------
def draw_fairy_berry_ink_press():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    ced = PAL["cedar"]
    dwood = PAL["darkwood"]
    cha = PAL["cha"]
    pnk = PAL["pink"]
    red = PAL["red"]
    rtile = PAL["rooftile"]
    ink = PAL["ink"]
    navy = PAL["navy"]
    wht = PAL["white"]
    conc = PAL["concrete"]

    # 1. Soft opaque contact shadows under press feet and central acorn cup
    draw_shadow_oval(img, 5.5, 28.0, 4.2, 1.6)
    draw_shadow_oval(img, 26.0, 28.0, 4.2, 1.6)
    draw_shadow_oval(img, 15.5, 29.2, 6.8, 1.8)

    # 2. Sturdy 3/4 wooden side posts & stepped bases
    def draw_post(x0, is_left):
        # Vertical post shaft (5 px wide: outline, front-left, front-mid, side-depth, outline)
        for y in range(5, 26):
            put_px(img, x0, y, wood[0])
            if is_left:
                put_px(img, x0 + 1, y, wood[5] if y % 5 != 0 else wood[4])
                put_px(img, x0 + 2, y, wood[4] if y % 4 != 0 else wood[3])
                put_px(img, x0 + 3, y, wood[2])
            else:
                put_px(img, x0 + 1, y, wood[4] if y % 5 != 0 else wood[3])
                put_px(img, x0 + 2, y, wood[3])
                put_px(img, x0 + 3, y, wood[1])
            put_px(img, x0 + 4, y, wood[0])

        # Stepped 3/4 foot base
        bx0, bx1 = x0 - 1, x0 + 5
        fill_rect(img, bx0, 25, bx1, 28, wood[0])
        for x in range(bx0 + 1, bx1):
            put_px(img, x, 25, wood[5] if is_left else wood[4])
            put_px(img, x, 26, wood[4] if x < bx0 + 3 else wood[3])
            put_px(img, x, 27, wood[2] if x < bx0 + 3 else wood[1])

    draw_post(3, True)
    draw_post(24, False)

    # 3. Slotted wooden press bed (y=19..22) with central front draining spout
    fill_rect(img, 7, 19, 24, 22, wood[0])
    for x in range(8, 24):
        put_px(img, x, 19, wood[5] if x < 16 else wood[4])
        put_px(img, x, 20, wood[4] if x < 16 else wood[3])
        put_px(img, x, 21, wood[2] if x < 16 else wood[1])

    # Top crossbeam of press frame (y=2..7, clear 3/4 top plane + front face)
    fill_rect(img, 2, 2, 29, 7, wood[0])
    for x in range(3, 29):
        # 3/4 top plane (2 px visible height)
        put_px(img, x, 3, wood[6] if x < 14 else (wood[5] if x < 23 else wood[4]))
        put_px(img, x, 4, wood[5] if x < 16 else wood[4])
        # Front face (2 px height)
        put_px(img, x, 5, wood[4] if x < 15 else (wood[3] if x < 24 else wood[2]))
        put_px(img, x, 6, wood[3] if x < 15 else (wood[2] if x < 24 else wood[1]))
    # Shaded right end-face of crossbeam
    put_px(img, 28, 4, wood[3])
    put_px(img, 28, 5, wood[1])
    put_px(img, 28, 6, wood[1])

    # Threaded central screw spindle (y=7..9, x=14..17)
    for y in range(7, 10):
        put_px(img, 14, y, dwood[0])
        put_px(img, 15, y, wood[5] if y % 2 == 1 else wood[2])
        put_px(img, 16, y, wood[3] if y % 2 == 1 else wood[1])
        put_px(img, 17, y, dwood[0])

    # 4. Broad wooden press plate (x=7..24, y=9..13) in warm cedar ramp for clear material contrast
    fill_rect(img, 7, 9, 24, 13, ced[0])
    # 3/4 top plane of press plate (y=9..10)
    for x in range(8, 24):
        put_px(img, x, 9, ced[6] if x < 15 else ced[5])
        put_px(img, x, 10, ced[5] if x < 17 else ced[4])
    # Bright front-top bevel & vertical front edge of press plate (y=11..12)
    for x in range(8, 24):
        put_px(img, x, 11, ced[6] if x < 13 else (ced[5] if x < 20 else ced[4]))
        put_px(img, x, 12, ced[4] if x < 13 else (ced[3] if x < 20 else ced[2]))
    # Screw mounting collar resting on center of press plate top plane
    fill_rect(img, 13, 9, 18, 10, wood[0])
    put_px(img, 14, 9, wood[5])
    put_px(img, 15, 9, wood[5])
    put_px(img, 16, 9, wood[4])
    put_px(img, 17, 9, wood[3])

    # 5. Stout wooden lever tipped forward toward the viewer (cedar ramp)
    # Cast drop shadow on top crossbeam behind the forward-projecting lever
    for sx, sy in [(11, 6), (12, 6), (13, 6), (14, 6), (12, 7), (13, 7), (14, 7)]:
        put_px(img, sx, sy, wood[0] if sy == 7 else wood[1])

    # Central screw hub block atop crossbeam (x=13..18, y=1..5)
    fill_rect(img, 13, 1, 18, 5, wood[0])
    for x in range(14, 18):
        put_px(img, x, 2, wood[6] if x < 16 else wood[5])
        put_px(img, x, 3, wood[4] if x < 16 else wood[3])
        put_px(img, x, 4, wood[3] if x < 16 else wood[2])

    # Short rear counterweight tail of lever peeking back-right (x=18..21, y=1..3)
    fill_rect(img, 18, 1, 21, 3, ced[0])
    put_px(img, 19, 2, ced[5])
    put_px(img, 20, 2, ced[4])

    # Stout forward-tipped lever shaft projecting down-left toward viewer (from hub to front knob x=7..12, y=5..8)
    lever_pts = set()
    steps = 20
    for i in range(steps + 1):
        t = i / steps
        lx = 15.5 + (9.2 - 15.5) * t
        ly = 2.6 + (6.5 - 2.6) * t
        rad = 1.85 + 0.35 * t
        for y in range(0, 12):
            for x in range(5, 20):
                if (x - lx) ** 2 + (y - ly) ** 2 <= rad * rad:
                    lever_pts.add((x, y))

    for (x, y) in lever_pts:
        edge = any((x + dx, y + dy) not in lever_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            put_px(img, x, y, ced[0])
        elif x <= 10 and y >= 5:
            # Front end-grain knob facing viewer
            if x == 9 and y == 7:
                put_px(img, x, y, ced[2])
            elif y <= 6 and x <= 9:
                put_px(img, x, y, ced[5])
            else:
                put_px(img, x, y, ced[4] if x <= 9 else ced[3])
        else:
            # Top plane vs right side plane of stout lever shaft
            if (x, y - 1) not in lever_pts or (x - 1, y - 1) not in lever_pts:
                put_px(img, x, y, ced[6])
            elif (x, y + 1) not in lever_pts or (x + 1, y + 1) not in lever_pts:
                put_px(img, x, y, ced[2])
            else:
                put_px(img, x, y, ced[5] if x < 13 else ced[4])

    # 6. Single giant raspberry sitting compressed beneath the broad press plate (x=9..22, y=13..20)
    drupelets = [
        # Upper tier pressed right under y=13 plate
        (11, 14), (14, 14), (17, 14), (20, 14),
        # Middle bulging tier
        (10, 16), (13, 16), (16, 16), (19, 16), (21, 16),
        # Lower tier resting on press bed
        (11, 18), (14, 18), (17, 18), (20, 18),
    ]

    berry_mask = set()
    for dcx, dcy in drupelets:
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 4:
                    by = dcy + dy
                    bx = dcx + dx
                    if 13 <= by <= 20:
                        berry_mask.add((bx, by))

    # Base berry silhouette & outline
    for (x, y) in berry_mask:
        edge = any((x + dx, y + dy) not in berry_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            put_px(img, x, y, pnk[0] if x < 18 else red[0])
        else:
            put_px(img, x, y, rtile[1] if x > 17 else pnk[1])

    # Paint individual plump glossy drupelets (ordered right-to-left, top-to-bottom for crisp overlap)
    for dcx, dcy in sorted(drupelets, key=lambda p: (p[1], -p[0])):
        is_lit_side = dcx <= 14
        is_mid_side = 14 < dcx <= 18
        is_top_squish = dcy == 14

        # 3x3 core of each drupelet (leaving dark crevices at corners)
        core_coords = [
            (dcx, dcy - 1),
            (dcx - 1, dcy), (dcx, dcy), (dcx + 1, dcy),
            (dcx, dcy + 1), (dcx - 1, dcy - 1),
        ]
        for px_x, px_y in core_coords:
            if (px_x, px_y) not in berry_mask:
                continue
            on_outer = any((px_x + dx, px_y + dy) not in berry_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if on_outer and px_y > 13:
                continue

            if px_x == dcx - 1 and px_y == dcy - 1:
                if is_top_squish:
                    col = pnk[3] if is_lit_side else pnk[2]
                else:
                    col = pnk[4] if is_lit_side else (pnk[3] if is_mid_side else pnk[2])
            elif (px_x == dcx and px_y == dcy - 1) or (px_x == dcx - 1 and px_y == dcy):
                col = pnk[3] if is_lit_side else (pnk[2] if is_mid_side else pnk[1])
            elif px_x == dcx and px_y == dcy:
                col = pnk[2] if (is_lit_side or is_mid_side) else pnk[1]
            else:
                col = pnk[1] if is_lit_side else rtile[1]
            put_px(img, px_x, px_y, col)

    # Restore clean bottom outline of press plate at y=13 so plate visibly squishes the berry
    for x in range(7, 25):
        put_px(img, x, 13, ced[0])

    # 7. Acorn cup below with violet ink pooling inside (x=9..22, y=22..30)
    # Build acorn cup silhouette
    cup_mask = set()
    for y in range(22, 30):
        for x in range(9, 23):
            if y <= 25:
                # Upper rim ellipse (3/4 top opening)
                if ((x - 15.5) / 6.6) ** 2 + ((y - 24.0) / 2.3) ** 2 <= 1.0:
                    cup_mask.add((x, y))
            else:
                # Rounded acorn-cap dome tapering below rim
                if ((x - 15.5) / 6.6) ** 2 + ((y - 24.5) / 5.1) ** 2 <= 1.0:
                    cup_mask.add((x, y))
    # Tiny woody stem nub at bottom of acorn cap
    cup_mask.add((15, 30))
    cup_mask.add((16, 30))

    for (x, y) in cup_mask:
        edge = any((x + dx, y + dy) not in cup_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            put_px(img, x, y, cha[0])
        else:
            # Cross-hatched scaly acorn cap exterior texture
            checker = (x + y) % 2 == 0
            if x <= 12:
                put_px(img, x, y, cha[5] if checker else cha[4])
            elif x <= 16:
                put_px(img, x, y, cha[4] if checker else cha[3])
            elif x <= 19:
                put_px(img, x, y, cha[3] if checker else cha[2])
            else:
                put_px(img, x, y, cha[2] if checker else cha[1])

    # Warm lit front rim lip of the acorn cup (around y=25..26) before filling the ink pool
    for x in range(10, 22):
        if (x, 26) in cup_mask and (x, 25) in cup_mask:
            if 11 <= x <= 20:
                put_px(img, x, 26, cha[5] if x < 16 else cha[4])

    # Pooling violet ink filling the 3/4 top opening of the acorn cup (x=10..21, y=23..25)
    pool_pts = {}
    for y in range(22, 27):
        for x in range(10, 22):
            rn = math.sqrt(((x - 15.5) / 5.4) ** 2 + ((y - 24.1) / 1.65) ** 2)
            if rn <= 1.0:
                pool_pts[(x, y)] = rn

    for (x, y), rn in pool_pts.items():
        if rn > 0.78:
            put_px(img, x, y, ink[0] if y <= 23 else ink[1])
        elif rn > 0.52:
            put_px(img, x, y, ink[2] if x < 17 else rtile[1])
        else:
            put_px(img, x, y, conc[1])

    # Glossy violet ripple ring & lavender-violet liquid sheen on the pooled ink
    put_px(img, 12, 24, navy[4])
    put_px(img, 13, 24, navy[5])
    put_px(img, 14, 25, wht[0])
    put_px(img, 15, 25, navy[4])
    put_px(img, 16, 25, navy[5])
    put_px(img, 17, 25, wht[0])
    put_px(img, 18, 24, navy[4])
    put_px(img, 14, 23, ink[2])
    put_px(img, 17, 23, rtile[1])

    # Carved front spout on press bed & trickling violet berry ink stream dripping into the pool
    put_px(img, 14, 20, wood[0])
    put_px(img, 17, 20, wood[0])
    put_px(img, 14, 21, wood[0])
    put_px(img, 17, 21, wood[0])
    # Violet ink oozing from berry through spout and falling straight into the acorn cup
    put_px(img, 15, 20, rtile[1])
    put_px(img, 16, 20, ink[1])
    put_px(img, 15, 21, navy[4])
    put_px(img, 16, 21, ink[2])
    put_px(img, 15, 22, navy[5])
    put_px(img, 16, 22, ink[1])
    put_px(img, 15, 23, navy[5])
    put_px(img, 16, 23, navy[4])
    put_px(img, 15, 24, wht[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-button-cymbals", (32, 32), draw_fairy_button_cymbals()),
        ("fa-daisy-pedal-car", (48, 32), draw_daisy_pedal_car()),
        ("fa-fairy-berry-ink-press", (32, 32), draw_fairy_berry_ink_press()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()