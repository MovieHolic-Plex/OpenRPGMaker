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


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGBS = {rgba[:3] for shades in PAL.values() for rgba in shades}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def ellipse_mask(w, h, cx, cy, rx, ry, angle_deg=0.0):
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    pts = set()
    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = y - cy
            tx = dx * ca + dy * sa
            ty = -dx * sa + dy * ca
            if (tx / rx) ** 2 + (ty / ry) ** 2 <= 1.0:
                pts.add((x, y))
    return pts


def is_border(pt, mask):
    x, y = pt
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_tunnel_lamp_sled():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    fwood = PAL["floorwood"]
    steel = PAL["steel"]
    aka = PAL["aka"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under runners and sled deck
    for pt in ellipse_mask(w, h, 9.0, 28.0, 6.2, 2.3):
        put(img, pt[0], pt[1], asphalt[0])
    for pt in ellipse_mask(w, h, 38.0, 28.0, 6.2, 2.3):
        put(img, pt[0], pt[1], asphalt[0])
    for pt in ellipse_mask(w, h, 23.5, 25.5, 17.5, 2.2):
        put(img, pt[0], pt[1], asphalt[0])
    for pt in ellipse_mask(w, h, 9.0, 28.0, 4.4, 1.4):
        put(img, pt[0], pt[1], ink[0])
    for pt in ellipse_mask(w, h, 38.0, 28.0, 4.4, 1.4):
        put(img, pt[0], pt[1], ink[0])
    for pt in ellipse_mask(w, h, 23.5, 25.3, 14.0, 1.3):
        put(img, pt[0], pt[1], ink[0])

    # 2. Rear/outer side rails of the two low oak runners extending behind deck
    # Left runner rear rail
    fill_rect(img, 3, 17, 9, 24, wood[0])
    fill_rect(img, 4, 18, 8, 19, wood[5])
    fill_rect(img, 4, 20, 8, 22, wood[3])
    hline(img, 4, 7, 23, steel[1])
    # Right runner rear rail
    fill_rect(img, 38, 17, 44, 24, wood[0])
    fill_rect(img, 39, 18, 43, 19, wood[4])
    fill_rect(img, 39, 20, 43, 22, wood[2])
    hline(img, 40, 43, 23, steel[0])

    # 3. Broad low oak sled cross-deck
    fill_rect(img, 3, 18, 44, 24, wood[0])
    hline(img, 3, 3, 18, (0, 0, 0, 0))
    hline(img, 44, 44, 18, (0, 0, 0, 0))
    put(img, 4, 18, wood[0])
    put(img, 43, 18, wood[0])

    # Top plane of oak cross-deck (y=19..21)
    for y in range(19, 22):
        for x in range(4, 44):
            dist_center = abs(x - 23.5)
            if dist_center < 4.5:
                c = orange[4] if y == 20 else fwood[5]
            elif dist_center < 8.5:
                c = fwood[4] if (x + y) % 3 != 0 else fwood[5]
            else:
                if y == 19:
                    c = wood[6] if x < 24 else wood[5]
                elif y == 20:
                    c = wood[5] if x < 30 else wood[4]
                else:
                    c = wood[4] if x < 26 else wood[3]
            put(img, x, y, c)
    # Wood plank grain lines on top plane
    hline(img, 6, 15, 20, wood[4])
    hline(img, 32, 40, 20, wood[3])
    hline(img, 5, 11, 19, cedar[5])

    # Front vertical face of oak cross-deck (y=22..23)
    for x in range(4, 44):
        dist_center = abs(x - 23.5)
        if dist_center < 6.0:
            put(img, x, 22, fwood[3])
            put(img, x, 23, fwood[2])
        else:
            put(img, x, 22, wood[3] if x < 24 else wood[2])
            put(img, x, 23, wood[2] if x < 24 else wood[1])

    # Iron binding straps fastening deck to runners
    for bx in (7, 11, 36, 40):
        vline(img, bx, 19, 23, steel[2] if bx < 24 else steel[1])
        put(img, bx, 19, steel[4] if bx < 24 else steel[3])

    # 4. Upturned front ski prows of the two low oak runners protruding forward
    def draw_runner_prow(x0, is_left):
        # Runner body y=22..29, width 7 (x0..x0+6)
        fill_rect(img, x0, 23, x0 + 6, 28, wood[0])
        hline(img, x0 + 1, x0 + 5, 22, wood[0])
        hline(img, x0 + 1, x0 + 5, 29, steel[0])
        # Upturned wooden scroll tip & front timber face
        for rx in range(1, 6):
            px = x0 + rx
            if is_left:
                top_c = cedar[5] if rx <= 3 else wood[5]
                mid_c = wood[5] if rx <= 2 else (wood[4] if rx <= 4 else wood[3])
                low_c = wood[4] if rx <= 2 else (wood[3] if rx <= 4 else wood[2])
                shoe_c = steel[3] if rx <= 3 else steel[2]
            else:
                top_c = wood[5] if rx <= 3 else wood[4]
                mid_c = wood[4] if rx <= 2 else (wood[3] if rx <= 4 else wood[2])
                low_c = wood[3] if rx <= 2 else (wood[2] if rx <= 4 else wood[1])
                shoe_c = steel[2] if rx <= 3 else steel[1]
            put(img, px, 23, top_c)
            put(img, px, 24, mid_c)
            put(img, px, 25, mid_c)
            put(img, px, 26, low_c)
            put(img, px, 27, wood[2] if is_left else wood[1])
            put(img, px, 28, shoe_c)
        # Iron prow cap plate & rivet
        hline(img, x0 + 2, x0 + 4, 23, steel[4] if is_left else steel[3])
        put(img, x0 + 3, 24, steel[5] if is_left else steel[4])

    draw_runner_prow(6, True)
    draw_runner_prow(35, False)

    # 5. Iron mounting yokes under the two reflector dishes
    for yk_x in (9, 35):
        fill_rect(img, yk_x, 18, yk_x + 4, 20, steel[0])
        hline(img, yk_x + 1, yk_x + 3, 19, steel[3])
        put(img, yk_x + 2, 19, steel[5])

    # 6. Two broad copper reflector dishes with shallow scooped faces angled forward
    def draw_copper_dish(is_left):
        if is_left:
            back_mask = ellipse_mask(w, h, 9.6, 11.4, 7.6, 8.0, -14.0)
            face_mask = ellipse_mask(w, h, 11.0, 12.1, 6.6, 7.1, -14.0)
            scoop_mask = ellipse_mask(w, h, 11.1, 12.2, 5.4, 5.9, -14.0)
            cx_s, cy_s = 11.1, 12.2
        else:
            back_mask = ellipse_mask(w, h, 37.4, 11.4, 7.6, 8.0, 14.0)
            face_mask = ellipse_mask(w, h, 36.0, 12.1, 6.6, 7.1, 14.0)
            scoop_mask = ellipse_mask(w, h, 35.9, 12.2, 5.4, 5.9, 14.0)
            cx_s, cy_s = 35.9, 12.2

        full_mask = back_mask | face_mask

        # Paint outer convex copper housing
        for x, y in full_mask:
            if is_border((x, y), full_mask):
                put(img, x, y, aka[0])
            else:
                nx = (x - cx_s) / 7.5
                ny = (y - cy_s) / 8.0
                light = -0.65 * nx - 0.75 * ny
                if light > 0.55:
                    c = aka[7]
                elif light > 0.25:
                    c = aka[6]
                elif light > -0.05:
                    c = aka[5]
                elif light > -0.35:
                    c = aka[3]
                else:
                    c = aka[2] if is_left else aka[1]
                put(img, x, y, c)

        # Paint front rim bevel around the shallow scoop
        for x, y in face_mask:
            if is_border((x, y), full_mask):
                put(img, x, y, aka[0])
            elif (x, y) not in scoop_mask:
                nx = (x - cx_s) / 6.6
                ny = (y - cy_s) / 7.1
                if nx + ny < -0.25:
                    c = aka[7] if is_left else aka[6]
                elif nx + ny < 0.35:
                    c = aka[5]
                else:
                    c = aka[3] if is_left else aka[2]
                put(img, x, y, c)

        # Paint shallow concave scooped face (inverted curvature + warm amber bounce from center lamp)
        for x, y in scoop_mask:
            dx = (x - cx_s) / 5.4
            dy = (y - cy_s) / 5.9
            # Concave surface receives top-left light on its bottom-right inner slope
            concave_tl = 0.55 * dx + 0.65 * dy
            # Proximity to central amber lamp (x ~ 23.5, y ~ 13.5)
            lamp_glow = (dx if is_left else -dx) * 0.85 + (0.25 - abs(dy - 0.15)) * 0.45

            if lamp_glow > 0.58:
                c = orange[5] if concave_tl > -0.1 else orange[4]
            elif lamp_glow > 0.32:
                c = orange[4] if concave_tl > 0.05 else aka[6]
            else:
                if concave_tl > 0.48:
                    c = aka[7]
                elif concave_tl > 0.18:
                    c = aka[6]
                elif concave_tl > -0.15:
                    c = aka[5]
                elif concave_tl > -0.48:
                    c = aka[4]
                else:
                    c = aka[2]
            # Subtle radial hammered copper facet lines
            if abs(dx + dy * (0.4 if is_left else -0.4)) < 0.11 and lamp_glow <= 0.4:
                c = aka[3] if concave_tl < 0 else aka[6]
            put(img, x, y, c)

        # Central copper reflector boss inside each dish
        bx = int(round(cx_s))
        by = int(round(cy_s))
        put(img, bx, by, aka[7])
        put(img, bx - 1, by, aka[5])
        put(img, bx + 1, by, aka[2])
        put(img, bx, by + 1, aka[1])

    draw_copper_dish(True)
    draw_copper_dish(False)

    # 7. Central single amber lamp flanked by the two dishes (x=18..29, y=2..21)
    # Heavy steel base collar on oak deck (y=18..21)
    base_mask = ellipse_mask(w, h, 23.5, 19.6, 5.2, 1.9)
    for x, y in base_mask:
        if is_border((x, y), base_mask):
            put(img, x, y, steel[0])
        else:
            if x < 23:
                put(img, x, y, steel[4] if y <= 19 else steel[3])
            elif x < 26:
                put(img, x, y, orange[3] if y == 18 else steel[2])
            else:
                put(img, x, y, steel[1])

    # Glowing amber glass lantern housing (x=19..28, y=7..18)
    for y in range(8, 19):
        for x in range(19, 29):
            if x in (19, 28):
                put(img, x, y, orange[0])
            elif y == 18:
                put(img, x, y, orange[0] if x in (20, 27) else orange[2])
            else:
                dx = abs(x - 23.5)
                dy = abs(y - 13.0)
                dist = math.hypot(dx / 4.2, dy / 5.2)
                if dist < 0.36:
                    c = cream[6]
                elif dist < 0.58:
                    c = yellow[5]
                elif dist < 0.78:
                    c = yellow[4]
                elif dist < 0.96:
                    c = orange[4]
                else:
                    c = orange[3] if x < 24 else orange[2]
                put(img, x, y, c)

    # Specular glass highlight on upper-left of amber cylinder & subtle iron corner ribs
    vline(img, 21, 9, 12, cream[6])
    put(img, 20, 10, yellow[5])
    vline(img, 19, 9, 17, orange[0])
    vline(img, 28, 9, 17, orange[0])

    # 3/4 top hood/cap of central lamp (y=4..8, x=18..29) showing clear top plane
    cap_mask = ellipse_mask(w, h, 23.5, 6.4, 5.6, 2.3)
    for x, y in cap_mask:
        if is_border((x, y), cap_mask):
            put(img, x, y, steel[0])
        else:
            nx = (x - 23.5) / 5.6
            ny = (y - 6.4) / 2.3
            if nx + ny < -0.35:
                put(img, x, y, steel[6])
            elif nx + ny < 0.15:
                put(img, x, y, steel[5])
            elif nx + ny < 0.55:
                put(img, x, y, steel[3])
            else:
                put(img, x, y, steel[2])

    # Brass top vent finial & handle ring (y=2..5)
    fill_rect(img, 22, 2, 25, 4, yellow[0])
    put(img, 22, 3, yellow[5])
    put(img, 23, 3, yellow[4])
    put(img, 24, 3, yellow[3])
    put(img, 23, 2, yellow[4])

    return img


def draw_giant_broken_hourglass():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    yellow = PAL["yellow"]
    straw = PAL["straw"]
    glass = PAL["glass"]
    white = PAL["white"]
    cwhite = PAL["coolwhite"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under both end caps, diagonal frame, and sand mound
    shadow_outer = (
        ellipse_mask(w, h, 8.0, 18.2, 5.8, 2.1)
        | ellipse_mask(w, h, 16.0, 21.5, 6.5, 2.2)
        | ellipse_mask(w, h, 24.0, 25.8, 5.8, 2.2)
        | ellipse_mask(w, h, 14.2, 28.2, 7.8, 2.3)
    )
    shadow_inner = (
        ellipse_mask(w, h, 8.0, 18.0, 4.2, 1.3)
        | ellipse_mask(w, h, 24.0, 25.6, 4.2, 1.3)
        | ellipse_mask(w, h, 14.2, 28.0, 6.0, 1.4)
    )
    for x, y in shadow_outer:
        put(img, x, y, pavement[0])
    for x, y in shadow_inner:
        put(img, x, y, ink[0])

    # Helper to draw a tilted 3D broad brass end cap
    def draw_brass_cap(cx_back, cy_back, cx_front, cy_front, show_front_plate):
        # Major axis tilted perpendicular to diagonal hourglass axis
        ang = 24.0
        rx, ry = 3.7, 7.6
        back_m = ellipse_mask(w, h, cx_back, cy_back, rx, ry, ang)
        mid_m = ellipse_mask(
            w, h, 0.5 * (cx_back + cx_front), 0.5 * (cy_back + cy_front), rx, ry, ang
        )
        front_m = ellipse_mask(w, h, cx_front, cy_front, rx, ry, ang)
        cap_m = back_m | mid_m | front_m

        for x, y in cap_m:
            if is_border((x, y), cap_m):
                put(img, x, y, yellow[0])
            elif (x, y) not in front_m:
                # Curved brass rim thickness (top-left lit, bottom shaded)
                rel_y = (y - cy_back) / ry
                if rel_y < -0.45:
                    c = yellow[5]
                elif rel_y < 0.0:
                    c = yellow[4]
                elif rel_y < 0.45:
                    c = yellow[3]
                else:
                    c = yellow[1]
                put(img, x, y, c)
            else:
                # Broad circular/beveled face of the end cap
                dx = (x - cx_front) / rx
                dy = (y - cy_front) / ry
                rad = math.radians(ang)
                tx = dx * math.cos(rad) + (y - cy_front) / rx * 0.0
                # Elliptical radial distance on front face
                ca, sa = math.cos(rad), math.sin(rad)
                ex = ((x - cx_front) * ca + (y - cy_front) * sa) / rx
                ey = (-(x - cx_front) * sa + (y - cy_front) * ca) / ry
                r_norm = math.hypot(ex, ey)
                if r_norm > 0.72:
                    c = yellow[4] if ey < -0.1 else (yellow[3] if ey < 0.35 else yellow[2])
                elif r_norm > 0.36:
                    c = straw[3] if ey < 0.0 else (straw[2] if show_front_plate else straw[1])
                else:
                    c = yellow[4] if (ex + ey) < 0 else yellow[2]
                put(img, x, y, c)

    # Helper for diagonal brass tie-rod connecting the two broad end caps
    def draw_brass_rod(x0, y0, x1, y1, bright=True):
        steps = max(abs(x1 - x0), abs(y1 - y0)) * 2
        pts = set()
        for i in range(steps + 1):
            t = i / max(1, steps)
            px = int(round(x0 + (x1 - x0) * t))
            py = int(round(y0 + (y1 - y0) * t))
            pts.add((px, py))
            pts.add((px, py + 1))
        full = set()
        for px, py in pts:
            for ox, oy in ((0, 0), (0, -1), (0, 1), (-1, 0), (1, 0)):
                full.add((px + ox, py + oy))
        for px, py in full:
            if (px, py) not in pts:
                if img.getpixel((px, py))[3] == 0 or bright:
                    put(img, px, py, yellow[0])
        for px, py in pts:
            top_pixel = (px, py - 1) not in pts
            if bright:
                put(img, px, py, yellow[4] if top_pixel else yellow[2])
            else:
                put(img, px, py, straw[3] if top_pixel else yellow[1])

    # 2. Far broad brass end cap (upper-left) & back tie-rod
    draw_brass_cap(7.2, 9.6, 9.2, 10.7, False)
    draw_brass_rod(11, 5, 26, 13, bright=False)

    # 3. Diagonal hourglass glass bulbs (far bulb intact with trapped sand, near bulb missing a wedge)
    ax, ay = 9.0, 10.6
    bx, by = 23.2, 18.2
    dx_ab, dy_ab = bx - ax, by - ay
    axis_len = math.hypot(dx_ab, dy_ab)  # ~16.11
    ux, uy = dx_ab / axis_len, dy_ab / axis_len
    nx, ny = -uy, ux  # points down-left toward front/viewer
    t_max = 14.2
    t_waist = 7.1

    bulb_full = set()
    bulb_intact = set()
    wedge_cavity = set()

    for y in range(h):
        for x in range(w):
            t = (x - ax) * ux + (y - ay) * uy
            s = (x - ax) * nx + (y - ay) * ny
            if 0.0 <= t <= t_max:
                if t <= t_waist:
                    u = t / t_waist
                    rad = 1.9 + 3.35 * math.sin(math.pi * (0.18 + 0.82 * u))
                else:
                    v = (t_max - t) / (t_max - t_waist)
                    rad = 1.9 + 3.55 * math.sin(math.pi * (0.18 + 0.82 * v))
                if abs(s) <= rad:
                    bulb_full.add((x, y))
                    # Missing triangular wedge on near bulb (t > t_waist, front/lower-left s > -1.3)
                    in_wedge = (
                        t > t_waist + 0.6
                        and s > -1.3
                        and abs(t - 10.7 - 0.14 * (s + 1.3)) <= 0.50 * (s + 1.3) + 0.32
                    )
                    if not in_wedge:
                        bulb_intact.add((x, y))
                    elif abs(s) <= rad * 0.72:
                        # Visible back inner cavity behind the missing front wedge
                        wedge_cavity.add((x, y))

    # Paint dark hollow cavity inside the broken wedge opening
    for x, y in wedge_cavity:
        t = (x - ax) * ux + (y - ay) * uy
        s = (x - ax) * nx + (y - ay) * ny
        put(img, x, y, glass[0] if s < 0.8 else glass[1])

    # Paint intact glass of far bulb, waist, and unbroken portion of near bulb
    for x, y in bulb_intact:
        t = (x - ax) * ux + (y - ay) * uy
        s = (x - ax) * nx + (y - ay) * ny
        if t <= t_waist:
            u = t / t_waist
            rad = 1.9 + 3.35 * math.sin(math.pi * (0.18 + 0.82 * u))
        else:
            v = (t_max - t) / (t_max - t_waist)
            rad = 1.9 + 3.55 * math.sin(math.pi * (0.18 + 0.82 * v))

        # Check if pixel borders the missing wedge fracture line!
        adj_wedge = any(
            ((x + ox, y + oy) in bulb_full and (x + ox, y + oy) not in bulb_intact)
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )

        if adj_wedge:
            # Crisp bright jagged broken-glass fracture edge
            put(img, x, y, glass[6] if (x + y) % 2 == 0 else glass[5])
        elif is_border((x, y), bulb_intact):
            put(img, x, y, glass[0])
        else:
            s_norm = s / max(1.0, rad)
            # Far bulb holds a small horizontal pocket of residual white sand seen through glass
            if t < t_waist - 0.9 and y >= 13 and s > -0.2:
                if y == 13:
                    c = cwhite[4]
                elif s_norm < 0.45:
                    c = cwhite[3]
                else:
                    c = cwhite[2]
            else:
                # Curved specular highlight along upper ridge (s_norm in [-0.72, -0.35])
                if -0.75 <= s_norm <= -0.40:
                    c = glass[6] if s_norm < -0.54 else glass[5]
                elif s_norm < -0.10:
                    c = glass[4]
                elif s_norm < 0.35:
                    c = glass[3]
                elif s_norm < 0.70:
                    c = glass[2]
                else:
                    c = glass[1]
            put(img, x, y, c)

    # 4. Lower-front brass tie-rod (drawn BEFORE spilling sand so sand spills over it!)
    draw_brass_rod(5, 16, 20, 24, bright=True)

    # 5. Top foreground brass tie-rod & Near broad brass end cap (bottom-right)
    draw_brass_rod(8, 3, 23, 11, bright=True)
    draw_brass_cap(22.5, 17.5, 24.8, 18.7, True)

    # Decorative brass cap nut and rod finials on near end cap face
    put(img, 25, 18, yellow[5])
    put(img, 25, 19, yellow[4])
    put(img, 26, 19, yellow[2])
    put(img, 24, 12, yellow[5])
    put(img, 21, 24, yellow[4])

    # 6. Compact mound of white sand spilling forward out of the missing wedge
    sand_mask = set()
    for y in range(17, 29):
        for x in range(6, 23):
            # Pouring stream emerging from the broken wedge cavity around (17.5, 18) -> (15, 22)
            stream_cx = 17.5 - 0.55 * max(0, y - 17)
            stream_hw = 1.4 + 0.38 * max(0, y - 17)
            in_stream = 17 <= y <= 23 and abs(x - stream_cx) <= stream_hw

            # Plump compact mound on ground centered at (14.0, 25.3)
            dx_m = (x - 14.0) / 7.2
            dy_m = (y - 25.6) / (4.6 if y <= 25.6 else 2.6)
            # Slight peak cone shape
            cone_r = dx_m * dx_m + dy_m * dy_m
            in_mound = y >= 21 and cone_r <= 1.0
            if in_stream or in_mound:
                sand_mask.add((x, y))

    for x, y in sand_mask:
        # Seamless mouth inside the broken bulb opening (don't draw dark outline across pouring throat)
        in_throat = 17 <= y <= 19 and 16 <= x <= 19
        if is_border((x, y), sand_mask) and not in_throat:
            put(img, x, y, white[0])
        else:
            # Top-left lighting across the conical sand mound + granular texture
            lx = (x - 13.8) / 7.0
            ly = (y - 23.5) / 4.5
            shade = -0.68 * lx - 0.52 * ly
            grain = ((x * 7 + y * 13) % 11 == 0)
            if shade > 0.32:
                c = white[6]
            elif shade > 0.05:
                c = white[5] if not grain else white[6]
            elif shade > -0.22:
                c = white[4] if not grain else white[3]
            elif shade > -0.48:
                c = white[3] if not grain else white[2]
            else:
                c = white[2] if y < 27 else white[1]
            put(img, x, y, c)

    # Two tiny broken glass shards near the spilled sand mound
    put(img, 5, 25, glass[0])
    put(img, 6, 25, glass[6])
    put(img, 22, 27, glass[5])
    put(img, 23, 27, glass[0])

    return img


def draw_cave_pool_lily_pad_seat():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    stone = PAL["ibushi"]
    green = PAL["green"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadows under the three squat feet
    for cx, cy, rx in ((5.5, 13.8, 3.6), (14.5, 14.4, 4.0), (25.5, 13.2, 3.6)):
        for x, y in ellipse_mask(w, h, cx, cy, rx, 1.3):
            put(img, x, y, asphalt[0])
        for x, y in ellipse_mask(w, h, cx, cy, rx - 1.1, 0.9):
            put(img, x, y, kuro[0])

    # Deep under-seat recess shadow high under the stone slab between feet
    fill_rect(img, 8, 10, 12, 11, kuro[0])
    fill_rect(img, 17, 9, 22, 11, kuro[0])

    # 2. Three squat gray stone feet (left, center-front, right under upper-right lobe)
    def draw_squat_foot(x0, y0, x1, y1, bias):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y == y1:
                    put(img, x, y, stone[0])
                elif y == y0:
                    put(img, x, y, stone[1])
                else:
                    frac = (x - x0) / max(1, x1 - x0)
                    if frac < 0.34:
                        c = stone[5 + bias]
                    elif frac < 0.62:
                        c = stone[4 + bias]
                    else:
                        c = stone[2 + bias]
                    put(img, x, y, c)
        # Round bottom outer corners slightly onto shadow
        put(img, x0, y1, asphalt[0])
        put(img, x1, y1, asphalt[0])
        put(img, x0 + 1, y1, stone[0])
        put(img, x1 - 1, y1, stone[0])

    draw_squat_foot(3, 9, 8, 13, 0)     # Left squat foot
    draw_squat_foot(12, 10, 17, 14, 0)  # Center-front squat foot
    draw_squat_foot(23, 8, 28, 12, -1)  # Right squat foot (under right lobe across V-notch)

    # 3. Top plane mask of broad stone lily pad with one deep V-shaped notch on front-right
    def in_v_notch(x, y):
        # Deep V-shaped notch vertex at (18.4, 3.7), opening wide through front-right edge
        return (
            y >= 3.8
            and x >= 18.4 + 0.24 * (y - 3.7)
            and y >= 3.7 + 0.21 * (x - 18.4)
        )

    top_mask = set()
    for y in range(0, 9):
        for x in range(1, 31):
            if ((x - 15.5) / 14.5) ** 2 + ((y - 4.2) / 4.2) ** 2 <= 1.0:
                if not in_v_notch(x, y):
                    top_mask.add((x, y))

    # 4. Vertical carved front stone face (3px slab thickness dropping from top_mask)
    slab_thickness = 3
    front_face = set()
    for x, y in top_mask:
        for dy in range(1, slab_thickness + 1):
            if (x, y + dy) not in top_mask and y + dy < h:
                front_face.add((x, y + dy))

    full_pad = top_mask | front_face

    # Paint vertical stone front apron & inner V-notch cleft wall
    for x, y in front_face:
        # Bottom edge or outer left/right edge of the stone slab gets stone[0] outline
        is_bottom_edge = (x, y + 1) not in full_pad
        is_side_edge = (x - 1, y) not in full_pad or (x + 1, y) not in full_pad
        # Notch corner crease at x == 19..20
        in_notch_cleft = x >= 19 and y <= 9

        if is_bottom_edge or (is_side_edge and (x <= 2 or x >= 29)):
            put(img, x, y, stone[0])
        elif in_notch_cleft:
            # Shaded vertical wall inside the deep V-shaped notch
            put(img, x, y, stone[1] if x < 24 else stone[2])
        else:
            # Front curved stone apron shaded left-to-right with subtle radial chiseled facets
            if x < 6:
                c = stone[5]
            elif x < 12:
                c = stone[4]
            elif x < 17:
                c = stone[3]
            else:
                c = stone[2]
            # Chiseled vertical lily-pad vein grooves on front face
            if x in (7, 13):
                c = stone[2]
            # Top under-lip highlight/bevel transition
            if (x, y - 1) in top_mask and x < 15:
                c = stone[4] if x >= 8 else stone[5]
            put(img, x, y, c)

    # Crisp 1px vertical dark corner crease right at the V-notch front drop
    for y in range(5, 11):
        if (19, y) in front_face:
            put(img, 19, y, stone[0])

    # 5. Paint scooped gray stone top surface & raised rim around the basin and V-notch
    water_mask = set()
    for x, y in top_mask:
        in_inner_ellipse = ((x - 15.2) / 11.8) ** 2 + ((y - 4.1) / 2.55) ** 2 <= 1.0
        near_notch = (
            y >= 2.6
            and x >= 16.8 + 0.24 * (y - 2.5)
            and y >= 2.5 + 0.21 * (x - 16.8)
        )
        if in_inner_ellipse and not near_notch:
            water_mask.add((x, y))

    for x, y in top_mask:
        # Outer perimeter at back/sides or sharp V-notch lip outline
        top_or_outer_border = (
            (x - 1, y) not in full_pad
            or (x + 1, y) not in full_pad
            or (x, y - 1) not in full_pad
        )
        if top_or_outer_border:
            put(img, x, y, stone[0])
        elif (x, y) not in water_mask:
            # Raised carved stone lily-pad seat rim
            nx = (x - 15.5) / 14.5
            ny = (y - 4.2) / 4.2
            if ny < -0.45 and nx < 0.35:
                c = stone[7] if nx < -0.1 else stone[6]
            elif nx < -0.35:
                c = stone[6]
            elif ny > 0.35:
                c = stone[5] if x < 14 else stone[4]
            else:
                c = stone[5] if x < 21 else stone[4]
            # Subtle radial carved lily-pad veins on top stone rim
            if (x == 7 and y >= 6) or (x == 13 and y >= 6) or (x == 25 and y == 4):
                c = stone[3]
            put(img, x, y, c)

    # 6. Paint the thin pool of green water held inside the scooped stone top
    for x, y in water_mask:
        # Inner scoop shadow along top-left submerged stone edge (green[0]/green[1])
        north_edge = (x, y - 1) not in water_mask
        west_edge = (x - 1, y) not in water_mask
        south_edge = (x, y + 1) not in water_mask
        if north_edge and y <= 2:
            c = green[0] if x < 16 else green[1]
        elif north_edge or west_edge:
            c = green[1]
        elif south_edge and x >= 9:
            # Light penetrating thin water onto the lower-right scooped stone basin floor
            c = green[4]
        else:
            if y <= 3:
                c = green[2] if x < 17 else green[3]
            elif y == 4:
                c = green[3] if x < 13 else green[4]
            else:
                c = green[4]
        put(img, x, y, c)

    # Crisp surface water sheen / ripple highlights
    for wx, wy in ((8, 3), (9, 3), (10, 3), (12, 3), (21, 3), (22, 3), (11, 5)):
        if (wx, wy) in water_mask:
            put(img, wx, wy, green[5])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tunnel-lamp-sled", (48, 32), draw_tunnel_lamp_sled()),
        ("fa-giant-broken-hourglass", (32, 32), draw_giant_broken_hourglass()),
        ("fa-cave-pool-lily-pad-seat", (32, 16), draw_cave_pool_lily_pad_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()