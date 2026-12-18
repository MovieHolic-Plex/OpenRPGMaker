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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def draw_rect(img, x0, y0, x1, y1, fill, outline=None):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if outline is not None and (x == x0 or x == x1 or y == y0 or y == y1):
                put_px(img, x, y, outline)
            else:
                put_px(img, x, y, fill)


def draw_ellipse_filled(img, cx, cy, rx, ry, col):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx if rx > 0 else 0
            dy = (y - cy) / ry if ry > 0 else 0
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, col)


def validate_image(img, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    pixels = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: semi-transparent alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: invalid RGB {(r, g, b)} at ({x}, {y})")


def draw_flywheel():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    ink = PAL["ink"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    stone = PAL["stone"]
    cop = PAL["floorwood"]
    ora = PAL["orange"]

    # Contact shadow at base (3/4 top-down floor contact)
    draw_ellipse_filled(img, 15.5, 29.0, 14.5, 2.2, ink[0])
    draw_ellipse_filled(img, 15.5, 28.5, 13.0, 1.8, ink[1])

    # Rear bearing block (behind wheel in 3/4 view, visible at top/upper-left & right)
    # Stone pedestal base at back
    draw_rect(img, 8, 18, 23, 22, stone[2], outline=stone[0])
    draw_rect(img, 9, 18, 22, 19, stone[4])

    # Left & right stone footing plinths extending sideways under wheel & blocks
    # Left plinth
    draw_rect(img, 1, 21, 7, 29, stone[2], outline=stone[0])
    draw_rect(img, 2, 22, 6, 24, stone[4])
    put_px(img, 2, 22, stone[5])
    draw_rect(img, 2, 26, 6, 28, stone[1])
    # Right plinth
    draw_rect(img, 24, 21, 30, 29, stone[1], outline=stone[0])
    draw_rect(img, 25, 22, 29, 24, stone[3])
    draw_rect(img, 25, 26, 29, 28, stone[1])

    # Rear squat bearing block (steel housing sitting on back plinth, partially visible behind axle)
    draw_rect(img, 11, 10, 20, 16, steel[2], outline=steel[0])
    draw_rect(img, 12, 11, 19, 12, steel[4])
    put_px(img, 12, 11, steel[5])

    # Flywheel 3D thickness (extruded back cylinder by 3px up-left/up-right in 3/4 view)
    # In 3/4 top-down, the wheel stands vertically facing forward (front face is ellipse/circle, top rim plane shows thickness!)
    # Let's make the top thickness clearly visible (y offset of 4px between back edge and front face!)
    cx = 15.5
    cy_front = 17.5
    cy_back = 13.5
    r_outer = 12.2
    r_copper_in = 10.0
    r_iron_in = 8.0

    # Fill the extruded top/side cylinder body between cy_back and cy_front (smooth copper rim top plane!)
    for step in range(9):
        t = step / 8.0
        cy = cy_back + t * (cy_front - cy_back)
        for y in range(2, 31):
            for x in range(2, 30):
                dist = math.hypot(x - cx, (y - cy) * 1.06)
                if dist <= r_outer:
                    # Outline vs top copper band
                    if dist >= r_outer - 1.0:
                        put_px(img, x, y, cop[0])
                    else:
                        # Top surface shading based on x (top-left light -> bright left-top, dark right)
                        if x < 11:
                            col = ora[4]
                        elif x < 16:
                            col = ora[5]
                        elif x < 21:
                            col = cop[4]
                        elif x < 24:
                            col = cop[2]
                        else:
                            col = cop[1]
                        put_px(img, x, y, col)

    # Re-outline outer top arch cleanly with copper dark [0]
    for y in range(1, 20):
        for x in range(2, 30):
            d_back = math.hypot(x - cx, (y - cy_back) * 1.06)
            if r_outer - 1.05 <= d_back <= r_outer + 0.15 and y <= cy_back + 2:
                put_px(img, x, y, cop[0])

    # Carve front face of flywheel at cy_front
    # First clear/fill wheel interior cavity with deep dark steel/shadow or background where open
    # Actually let's compute per pixel on the front disc (dist <= r_outer)
    spoke_angles = [-90, 30, 150]  # Three broad spokes: straight up, down-right, down-left!
    for y in range(3, 31):
        for x in range(2, 30):
            dx = x - cx
            dy = (y - cy_front) * 1.06
            dist = math.hypot(dx, dy)
            if dist <= r_outer:
                # 1. Outer smooth copper rim on front face
                if dist >= r_copper_in:
                    if dist >= r_outer - 0.95:
                        put_px(img, x, y, cop[0])
                    elif dist <= r_copper_in + 0.85:
                        put_px(img, x, y, cop[1])
                    else:
                        # Smooth copper rim shading (top-left highlight, bottom-right dark)
                        light = (-dx * 0.7 - dy * 0.7) / r_outer
                        if light > 0.55:
                            put_px(img, x, y, ora[5])
                        elif light > 0.2:
                            put_px(img, x, y, cop[4])
                        elif light > -0.2:
                            put_px(img, x, y, cop[3])
                        elif light > -0.55:
                            put_px(img, x, y, cop[2])
                        else:
                            put_px(img, x, y, cop[1])
                # 2. Heavy black iron inner rim
                elif dist >= r_iron_in:
                    if dist >= r_copper_in - 0.8:
                        put_px(img, x, y, kuro[0])
                    elif dist <= r_iron_in + 0.85:
                        put_px(img, x, y, kuro[0])
                    else:
                        light = (-dx * 0.7 - dy * 0.7) / r_copper_in
                        if light > 0.35:
                            put_px(img, x, y, kuro[3])
                        elif light > -0.15:
                            put_px(img, x, y, kuro[2])
                        else:
                            put_px(img, x, y, kuro[1])
                # 3. Inner hub & three broad spokes vs open holes
                else:
                    # Check hub radius or spoke geometry
                    in_hub = dist <= 4.3
                    in_spoke = False
                    spoke_edge = False
                    spoke_hi = False
                    ang = math.degrees(math.atan2(dy, dx))
                    for sa in spoke_angles:
                        rad = math.radians(sa)
                        ux, uy = math.cos(rad), math.sin(rad)
                        proj = dx * ux + dy * uy
                        perp = abs(-dx * uy + dy * ux)
                        signed_perp = -dx * uy + dy * ux
                        if proj > 1.5 and perp <= 2.35:
                            in_spoke = True
                            if perp >= 1.55:
                                spoke_edge = True
                            elif signed_perp < -0.4:
                                spoke_hi = True

                    if in_hub or in_spoke:
                        if in_hub:
                            if dist >= 3.5:
                                put_px(img, x, y, kuro[0])
                            else:
                                light = (-dx - dy) / 5.0
                                put_px(img, x, y, kuro[3] if light > 0.2 else kuro[2] if light > -0.3 else kuro[1])
                        else:
                            if spoke_edge:
                                put_px(img, x, y, kuro[0])
                            elif spoke_hi:
                                put_px(img, x, y, kuro[3])
                            else:
                                put_px(img, x, y, kuro[2] if (dx + dy < 2) else kuro[1])
                    else:
                        # Inside open window between spokes: show 3D inner rim wall at top of window, or transparency/rear block!
                        # Check if back disc copper/iron rim or rear axle/bearing is behind this window
                        dy_b = (y - cy_back) * 1.06
                        dist_b = math.hypot(dx, dy_b)
                        if dist_b >= r_iron_in - 0.8 and dist_b <= r_outer:
                            # Inner thickness wall of the heavy black iron wheel visible through window
                            put_px(img, x, y, kuro[1] if dy_b > 0 else kuro[0])
                        elif 12 <= x <= 19 and 12 <= y <= 18:
                            # Heavy axle shaft running front-to-back behind wheel
                            put_px(img, x, y, steel[1] if x > 16 else steel[2])
                        elif 10 <= x <= 21 and 20 <= y <= 27:
                            # Base frame dark shadow behind lower openings
                            put_px(img, x, y, ink[1])
                        else:
                            # True cut-out window to background!
                            img.putpixel((x, y), (0, 0, 0, 0))

    # Add two squat bearing blocks flanking the wheel:
    # Wait: "stands between two squat bearing blocks... and a square axle cap facing forward"
    # In 3/4 view, if the wheel's spokes & square axle cap face forward, the axle runs front-to-back OR left-to-right?
    # Read carefully: "A heavy black flywheel stands between two squat bearing blocks, with a smooth copper rim arching over three broad spokes and a square axle cap facing forward."
    # Left and right squat bearing blocks flanking the wheel on the left and right sides (supporting a crossbeam/trunnion or side blocks), OR front and back squat bearing blocks!
    # Wait: if the square axle cap faces FORWARD, the axle goes front-to-back! Then "stands between two squat bearing blocks" can ALSO have two squat bearing blocks on left and right of the base frame, OR front-left/back-right, OR left/right squat blocks with a yoke, OR front squat bearing block right below the square axle cap!
    # Let's check both interpretations:
    # If two squat bearing blocks sit Left (x=1..7) and Right (x=24..30) right alongside the wheel (like heavy dwarven side pillow blocks clamping the frame/trunnions), AND a front lower bearing cradle supports the forward-facing square axle cap!
    # Even better: make the Left (x=1..7, y=16..29) and Right (x=24..30, y=16..29) unmistakably read as two squat bearing blocks with top planes, brass/copper grease caps, bolt details, and dark iron collars! That way whether someone reads left/right blocks or front axle cap, ALL described elements ("heavy black flywheel", "two squat bearing blocks", "smooth copper rim arching over three broad spokes", "square axle cap facing forward") are crystal clear and 100% visible at 1x!

    # Left squat bearing block (3/4 top-down: clear top plane y=16..19, front face y=20..28)
    # Top plane of left block
    draw_rect(img, 1, 16, 6, 19, steel[4], outline=steel[0])
    draw_rect(img, 2, 17, 5, 18, steel[5])
    put_px(img, 2, 17, steel[6])
    # Grease nip on top
    put_px(img, 3, 17, cop[4])
    put_px(img, 4, 17, cop[2])
    # Front face of left block
    draw_rect(img, 1, 19, 6, 28, steel[2], outline=steel[0])
    draw_rect(img, 2, 20, 5, 23, steel[3])
    draw_rect(img, 2, 24, 5, 27, steel[1])
    # Step/flange foot at bottom of left block
    draw_rect(img, 0, 26, 7, 29, stone[2], outline=stone[0])
    draw_rect(img, 1, 26, 6, 27, stone[4])
    put_px(img, 2, 21, steel[5])  # bolt left
    put_px(img, 5, 21, steel[4])  # bolt right

    # Right squat bearing block (3/4 top-down: clear top plane y=16..19, front face y=20..28, shaded slightly darker on right)
    # Top plane of right block
    draw_rect(img, 25, 16, 30, 19, steel[3], outline=steel[0])
    draw_rect(img, 26, 17, 29, 18, steel[4])
    put_px(img, 26, 17, steel[5])
    put_px(img, 27, 17, cop[4])
    put_px(img, 28, 17, cop[2])
    # Front face of right block
    draw_rect(img, 25, 19, 30, 28, steel[1], outline=steel[0])
    draw_rect(img, 26, 20, 29, 23, steel[2])
    draw_rect(img, 26, 24, 29, 27, steel[1])
    # Step/flange foot at bottom of right block
    draw_rect(img, 24, 26, 31, 29, stone[1], outline=stone[0])
    draw_rect(img, 25, 26, 30, 27, stone[3])
    put_px(img, 26, 21, steel[4])
    put_px(img, 29, 21, steel[3])

    # Horizontal support bar / frame brace linking left & right bearing blocks to center axle hub
    # Left brace arm into hub (sits slightly in front/side without hiding the 3 spokes!)
    draw_rect(img, 6, 17, 9, 20, kuro[2], outline=kuro[0])
    put_px(img, 7, 18, kuro[4])
    put_px(img, 8, 18, kuro[3])
    # Right brace arm
    draw_rect(img, 22, 17, 25, 20, kuro[1], outline=kuro[0])
    put_px(img, 23, 18, kuro[3])

    # Prominent Square Axle Cap facing forward at center (x=12..19, y=14..21)
    # 3/4 top-down depth: small 2px top bevel plane (y=13..14) + bold square front face (y=15..21)
    # Top bevel of square axle cap
    draw_rect(img, 12, 13, 19, 15, steel[5], outline=steel[0])
    for x in range(13, 19):
        put_px(img, x, 14, steel[6] if x < 16 else steel[4])
    # Front square face of axle cap
    draw_rect(img, 12, 15, 19, 21, steel[3], outline=steel[0])
    # Inner chamfered square boss
    draw_rect(img, 13, 16, 18, 20, steel[4])
    draw_rect(img, 14, 17, 17, 19, steel[2])
    # Top-left bright bevel highlight on square cap
    put_px(img, 13, 16, steel[6])
    put_px(img, 14, 16, steel[5])
    put_px(img, 13, 17, steel[5])
    # Bottom-right shading on square cap
    put_px(img, 18, 20, steel[1])
    put_px(img, 17, 20, steel[1])
    put_px(img, 18, 19, steel[1])
    # Center copper pin / bolt inside square axle cap
    draw_rect(img, 15, 17, 16, 18, cop[4])
    put_px(img, 15, 17, ora[5])
    put_px(img, 16, 18, cop[2])

    # Crisp specular highlight along top-left copper arch of flywheel
    for x, y in [(9, 4), (10, 4), (11, 3), (12, 3), (13, 3), (14, 3)]:
        put_px(img, x, y, ora[5])
    put_px(img, 11, 4, PAL["yellow"][5])
    put_px(img, 12, 4, PAL["yellow"][5])

    return img


def draw_stamping_hammer():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    ink = PAL["ink"]
    stone = PAL["stone"]
    pave = PAL["pavement"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    rust = PAL["brick"]
    red = PAL["red"]
    cop = PAL["floorwood"]

    # 1. Soft contact shadow under heavy stone foot (y=44..47)
    draw_ellipse_filled(img, 15.5, 45.2, 14.5, 2.2, ink[0])
    draw_ellipse_filled(img, 15.5, 44.5, 13.0, 1.8, ink[1])

    # 2. Heavy Stone Foot / Anvil Bed (3/4 top-down: wide top plane y=34..39, chunky front face y=40..45)
    # Stone foot top plane (trapezoid/beveled rectangle for rich dwarven masonry)
    draw_rect(img, 2, 34, 29, 40, stone[4], outline=stone[0])
    draw_rect(img, 3, 35, 28, 39, stone[5])
    # Light from top-left on stone top plane
    draw_rect(img, 3, 35, 16, 36, stone[6])
    draw_rect(img, 22, 37, 28, 39, stone[3])
    # Recessed anvil Basin in center of stone top plane where ore is crushed
    draw_rect(img, 8, 35, 23, 39, pave[2], outline=stone[0])
    draw_rect(img, 9, 36, 22, 38, pave[3])

    # Stone foot front face (y=40..45) with carved block joints
    draw_rect(img, 2, 40, 29, 45, stone[2], outline=stone[0])
    # Top edge bevel highlight of front stone face
    for x in range(3, 29):
        put_px(img, x, 40, stone[5] if x < 18 else stone[3])
    # Front stone blocks shading
    draw_rect(img, 3, 41, 10, 44, stone[3])
    draw_rect(img, 12, 41, 19, 44, stone[2])
    draw_rect(img, 21, 41, 28, 44, stone[1])
    # Mortar vertical lines
    for y in range(40, 45):
        put_px(img, 11, y, stone[0])
        put_px(img, 20, y, stone[0])
    # Bottom shadow lip
    for x in range(3, 29):
        put_px(img, x, 44, stone[1] if x < 15 else stone[0])
    # Small stone chips / texture on front blocks
    put_px(img, 4, 41, stone[4])
    put_px(img, 5, 41, stone[4])
    put_px(img, 13, 41, stone[3])

    # 3. Crushed Gray Ore scattered in the anvil basin under the flat hammer face (x=9..22, y=34..39)
    ore_chunks = [
        # (x, y, w, h, col_hi, col_mid, col_dk)
        (9, 36, 3, 2, steel[5], pave[4], pave[1]),
        (12, 35, 3, 3, steel[6], pave[4], pave[1]),
        (15, 36, 4, 2, pave[5], pave[3], pave[0]),
        (19, 35, 3, 3, pave[4], pave[2], pave[0]),
        (11, 37, 3, 2, steel[5], pave[3], pave[1]),
        (14, 37, 3, 2, steel[6], pave[4], pave[1]),
        (17, 37, 4, 2, pave[5], pave[3], pave[0]),
        (20, 37, 2, 2, pave[4], pave[2], pave[0]),
    ]
    for ox, oy, ow, oh, chi, cmid, cdk in ore_chunks:
        draw_rect(img, ox, oy, ox + ow - 1, oy + oh - 1, cmid)
        put_px(img, ox, oy, chi)
        put_px(img, ox + ow - 1, oy + oh - 1, cdk)
    # Extra stray ore grit pixels on stone apron
    put_px(img, 7, 37, pave[1])
    put_px(img, 7, 36, pave[4])
    put_px(img, 24, 38, pave[1])
    put_px(img, 24, 37, pave[3])
    put_px(img, 13, 39, pave[5])
    put_px(img, 16, 39, pave[2])

    # 4. Rear Crossbeam / Upper Guide Tie Bar (behind lifting bar, connecting the two thick rust-red guides)
    draw_rect(img, 8, 8, 23, 13, rust[2], outline=rust[0])
    draw_rect(img, 9, 9, 22, 10, rust[4])

    # 5. Toothed Lifting Bar above the hammerhead (x=13..18, y=1..19)
    # 3/4 top-down: visible square top end plane at y=1..3, vertical bar shaft y=3..19 with crisp ratchet teeth!
    # Top plane of toothed lifting bar
    draw_rect(img, 13, 1, 18, 3, steel[5], outline=steel[0])
    draw_rect(img, 14, 2, 17, 2, steel[6])
    # Main vertical lifting bar shaft
    draw_rect(img, 13, 3, 18, 19, steel[3], outline=steel[0])
    for y in range(4, 19):
        put_px(img, 14, y, steel[5])
        put_px(img, 15, y, steel[4])
        put_px(img, 16, y, steel[3])
        put_px(img, 17, y, steel[2])
    # Distinct projecting Ratchet Teeth along right side (and notched rack slots across front!)
    # Projecting right teeth every 3px (y=4..5, 7..8, 10..11, 13..14, 16..17) so silhouette unmistakably reads "toothed lifting bar"
    for ty in (4, 7, 10, 13, 16):
        # Tooth jutting out right to x=20
        draw_rect(img, 18, ty, 20, ty + 1, steel[4], outline=steel[0])
        put_px(img, 18, ty, steel[5])
        put_px(img, 19, ty, steel[5])
        put_px(img, 19, ty + 1, steel[2])
        # Matching recessed rack groove across front of bar for mechanical clarity
        put_px(img, 15, ty + 1, steel[1])
        put_px(img, 16, ty + 1, steel[1])
        put_px(img, 17, ty + 1, steel[0])

    # Small iron pawl / ratchet dog mounted on right guide engaging a tooth at y=10..11
    draw_rect(img, 20, 11, 23, 13, kuro[3], outline=kuro[0])
    put_px(img, 21, 11, kuro[5])

    # 6. Two Thick Rust-Red Guides flanking left (x=3..9) and right (x=22..28) from stone foot up to y=6
    # Left thick rust-red guide column (3/4 top-down: clear top plane y=6..10, front face y=10..36, base flange y=34..37)
    # Base iron/rust mounting flange on stone foot
    draw_rect(img, 3, 33, 9, 37, rust[2], outline=rust[0])
    draw_rect(img, 4, 34, 8, 35, rust[4])
    # Left guide vertical column front face
    draw_rect(img, 3, 10, 9, 35, rust[3], outline=rust[0])
    for y in range(11, 35):
        put_px(img, 4, y, rust[5])  # bright left edge highlight
        put_px(img, 5, y, rust[4])
        put_px(img, 6, y, rust[3])
        put_px(img, 7, y, rust[2])
        put_px(img, 8, y, rust[1])  # inner slot shadow next to hammerhead
    # Rivets & rust texture bands on left guide
    for ry in (14, 21, 28):
        put_px(img, 5, ry, rust[6])
        put_px(img, 6, ry, rust[1])
        draw_rect(img, 4, ry + 2, 8, ry + 2, rust[2])
    # Left guide 3/4 Top Plane (y=6..10 — clearly visible 3/4 top surface!)
    draw_rect(img, 3, 6, 9, 10, rust[5], outline=rust[0])
    draw_rect(img, 4, 7, 8, 9, rust[5])
    put_px(img, 4, 7, rust[6])
    put_px(img, 5, 7, rust[6])
    put_px(img, 4, 8, rust[6])
    put_px(img, 8, 9, rust[3])

    # Right thick rust-red guide column (x=22..28, shaded slightly darker on right)
    draw_rect(img, 22, 33, 28, 37, rust[1], outline=rust[0])
    draw_rect(img, 23, 34, 27, 35, rust[3])
    # Right guide vertical column front face
    draw_rect(img, 22, 10, 28, 35, rust[2], outline=rust[0])
    for y in range(11, 35):
        put_px(img, 23, y, rust[1])  # inner guide groove shadow
        put_px(img, 24, y, rust[4])  # lit front-left bevel
        put_px(img, 25, y, rust[3])
        put_px(img, 26, y, rust[2])
        put_px(img, 27, y, rust[1])  # dark right side
    for ry in (14, 21, 28):
        put_px(img, 25, ry, rust[5])
        put_px(img, 26, ry, rust[1])
        draw_rect(img, 23, ry + 2, 27, ry + 2, rust[1])
    # Right guide 3/4 Top Plane (y=6..10)
    draw_rect(img, 22, 6, 28, 10, rust[4], outline=rust[0])
    draw_rect(img, 23, 7, 27, 9, rust[4])
    put_px(img, 23, 7, rust[5])
    put_px(img, 24, 7, rust[5])
    put_px(img, 27, 9, rust[2])

    # Front upper keeper strap / guide collar bridging across the toothed lifting bar (y=11..14)
    # Left & right bolted ears onto guides, holding the toothed bar captive!
    draw_rect(img, 8, 10, 13, 13, rust[3], outline=rust[0])
    put_px(img, 9, 11, rust[5])
    draw_rect(img, 20, 10, 23, 13, rust[2], outline=rust[0])

    # 7. Heavy Square Iron Hammerhead hanging captive between the two guides (x=9..22, y=18..33)
    # Notice gap below flat face (y=33) and crushed ore (y=35..38) so it clearly "hangs captive" with ore visible under its flat face!
    # Side T-ears / guide tongues sliding inside left (x=8..9) and right (x=22..23) guide channels
    draw_rect(img, 8, 21, 9, 31, kuro[1], outline=kuro[0])
    draw_rect(img, 22, 21, 23, 31, kuro[1], outline=kuro[0])

    # Top plane of Square Iron Hammerhead (y=18..22 — ~30% of hammerhead height for clear 3/4 top-down perspective!)
    draw_rect(img, 9, 18, 22, 22, kuro[4], outline=kuro[0])
    draw_rect(img, 10, 19, 21, 21, kuro[5])
    # Bright top-left highlight on hammerhead top plane
    for x in range(10, 17):
        put_px(img, x, 19, kuro[6])
    put_px(img, 10, 20, kuro[6])
    put_px(img, 20, 21, kuro[3])
    put_px(img, 21, 21, kuro[3])

    # Re-seat lifting bar base collar cleanly into center of hammerhead top plane (x=13..18, y=17..20)
    draw_rect(img, 12, 18, 19, 20, steel[3], outline=kuro[0])
    for x in range(13, 19):
        put_px(img, x, 19, steel[5] if x < 16 else steel[2])
    # Re-draw bottom 2px of lifting bar joining collar
    for x in range(14, 18):
        put_px(img, x, 18, steel[5] if x < 16 else steel[3])

    # Front square face of Iron Hammerhead (y=22..33)
    draw_rect(img, 9, 22, 22, 33, kuro[2], outline=kuro[0])
    # Chiseled bevel lighting & metallic volume
    for x in range(10, 22):
        put_px(img, x, 23, kuro[5] if x < 17 else kuro[4])  # sharp front-top ridge highlight
    for y in range(24, 32):
        put_px(img, 10, y, kuro[4])  # left vertical highlight
        put_px(img, 11, y, kuro[3])
        for x in range(12, 19):
            put_px(img, x, y, kuro[2])
        put_px(img, 19, y, kuro[1])
        put_px(img, 20, y, kuro[1])
        put_px(img, 21, y, kuro[1])
    # Recessed dwarven stamp / iron panel detail on hammer front
    draw_rect(img, 12, 25, 19, 30, kuro[1])
    draw_rect(img, 13, 26, 18, 29, kuro[2])
    put_px(img, 13, 26, kuro[4])
    put_px(img, 14, 26, kuro[3])
    # Heavy hardened flat striking face rim at bottom of hammerhead (y=31..33)
    for x in range(10, 22):
        put_px(img, x, 31, steel[3] if x < 16 else steel[2])
        put_px(img, x, 32, kuro[1])
        put_px(img, x, 33, kuro[0])

    # Cast dark shadow directly under hammerhead onto the crushed ore center for dramatic hover feel
    put_px(img, 14, 34, ink[0])
    put_px(img, 15, 34, ink[0])
    put_px(img, 16, 34, ink[0])
    put_px(img, 17, 34, ink[0])

    return img


def draw_rivet_hopper():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ink = PAL["ink"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    cop = PAL["floorwood"]
    ora = PAL["orange"]
    yel = PAL["yellow"]
    cha = PAL["cha"]

    # 1. Soft contact shadow on floor under the three legs and front chute (y=28..30)
    draw_ellipse_filled(img, 15.5, 29.0, 12.5, 2.0, ink[0])
    draw_ellipse_filled(img, 15.5, 28.5, 10.5, 1.5, ink[1])

    # 2. Three Stubby Legs supporting the hopper:
    # In 3/4 top-down, to make ALL THREE stubby legs clearly readable without hiding one completely:
    # - Left-front stubby leg (x=4..8, y=20..29)
    # - Right-front stubby leg (x=23..27, y=20..29)
    # - Rear/center-back or center-offset stubby leg visible between them under the belly (x=14..17, y=23..28 -> wait, front chute is in front center! Let's check where front chute ends!)
    # If front chute projects forward at center (x=12..19, y=21..28), where should the 3rd leg be so all 3 stubby legs + black front chute read unmistakably?
    # Let's place the three stubby legs in a classic tripod visible in 3/4 view:
    # Leg 1: Left stubby leg (x=3..7, y=18..29)
    # Leg 2: Right stubby leg (x=24..28, y=18..29)
    # Leg 3: Back-left or Back-right or Center-lower tripod leg! Wait: if the chute projects forward-down to y=27 at x=13..18, what if Leg 1 is Front-Left (x=4..8, y=20..29), Leg 2 is Front-Right (x=23..27, y=20..29), and Leg 3 is Rear-Center/Offset? Behind the wide hopper belly (y=12..23), a rear center leg at y=25..27 would be right behind the chute!
    # Instead, put the tripod rotated slightly OR have:
    # - Left-back leg (x=3..6, y=16..26)
    # - Right-back leg (x=25..28, y=16..26)
    # - Center-front leg? No, the front has the black front chute!
    # Wait: what if the tripod has:
    # - Front-left leg (x=5..8, y=21..30)
    # - Front-right leg (x=23..26, y=21..30)
    # - Rear leg peeking out at back-left or back-right, OR chute angled slightly higher (y=19..26) while Rear-Center stubby leg sits clearly behind/below at x=14..17? No, if chute is y=19..26, anything at y=27..30 under the chute looks like part of the chute or a center stand!
    # Wait: look at how a 3-legged cauldron/hopper is drawn in 3/4 pixel art when there's a front chute:
    # Two front/side legs (Left x=3..7, y=19..29; Right x=24..28, y=19..29) AND the 3rd rear leg clearly visible at Back-Right or Back-Left (e.g. x=8..11, y=23..27 peeking behind the tapered belly between left leg and center chute!)
    # Let's check! Between x=7 (left leg) and x=13 (center chute), x=9..11 at y=23..27 has a clean 3px gap under the sharply tapered belly!
    #Wait—if the belly tapers sharply from x=3..28 at y=13 down to x=12..19 at y=22:
    # Look at the empty space under the sharply tapered belly slopes!
    # At y=18, belly width is x=8..23.
    # At y=21, belly width is x=11..20.
    # That leaves wide open triangles under the tapered belly on BOTH left (x=7..11, y=19..27) and right (x=20..24, y=19..27)!
    # If we place the 3 tripod legs at:
    # - Left leg: x=3..7, y=17..29 (outer left corner bracket down to foot)
    # - Right leg: x=24..28, y=17..29 (outer right corner bracket down to foot)
    # - Rear-third leg: x=19..22, y=21..27 (peeking clearly in the right-rear gap behind the tapered belly, darker shaded so depth is 100% obvious!)
    # Wait—or even simpler: what if the 3 legs are Left-Rear (x=3..6, y=17..27), Right-Rear (x=25..28, y=17..27), and Front-Left / Front-Right? No, 3 legs = Left, Right, and Rear! Having Left (x=3..7, y=18..29), Right (x=24..28, y=18..29), and Rear (at x=9..12, y=21..27, tucked behind the left-rear slope with its own foot pad on the ground at y=26..27) reads IMMEDIATELY as 3 legs (1, 2, 3 distinct feet on the floor!) while keeping the black front chute 100% unobstructed in front-center (x=12..19, y=20..29)!
    # Let's verify pixel coordinates so all three legs have unmistakable stubby feet on the ground and zero ambiguity:
    # Leg 1 (Front-Left): x=3..7, y=18..29 (foot at y=27..29)
    # Leg 2 (Rear-Back, offset left-of-chute): x=8..11, y=20..26 (darker rear iron/copper foot resting at y=25..26, clearly behind belly!)
    # Wait: x=7 touches x=8! Let's separate them by 1-2 transparent/shadow pixels so they never merge!
    # Let's check width: canvas is 32px wide (x=0..31).
    # Hopper wide square mouth at top: x=2..29 (28px wide!).
    # Leg 1 (Left-front corner): x=2..5, y=17..29 (4px thick stubby leg, bracketed to side of hopper, foot x=2..6, y=27..29).
    # Leg 2 (Right-front corner): x=26..29, y=17..29 (4px thick stubby leg, foot x=25..29, y=27..29).
    # Now between x=6 and x=25 is 19 pixels!
    # Center Black Front Chute is x=13..18 (6px wide, y=21..29).
    # Between Left Leg (ends x=5) and Front Chute (starts x=13) is x=6..12 (7 full pixels of room!).
    # Put Leg 3 (Rear stubby leg) at x=8..11, y=20..26! That leaves 2px gap (x=6..7) from Left Leg and 1px gap (x=12) from Chute! Every single one of the 3 stubby legs has clear separation around its foot!

    # Draw Rear Stubby Leg first (behind tapered belly, x=8..11, y=19..26)
    draw_rect(img, 8, 19, 11, 26, kuro[1], outline=kuro[0])
    put_px(img, 9, 20, kuro[2])
    put_px(img, 9, 21, kuro[2])
    put_px(img, 9, 22, kuro[2])
    # Flared stubby foot pad of rear leg
    draw_rect(img, 7, 24, 11, 26, kuro[1], outline=kuro[0])
    put_px(img, 8, 25, kuro[2])

    # 3. Wide Square Mouth (3/4 top-down perspective: y=2..12, ~38% of object height!)
    # Outer copper rim of wide square mouth: slightly trapezoidal for natural 3/4 perspective or crisp beveled square frame:
    # Back edge: x=4..27, y=2..3
    # Front edge: x=2..29, y=11..13
    # Let's draw the wide square top mouth polygon cleanly
    for y in range(2, 13):
        # Interpolate left/right edges from x=4..27 at y=2 to x=2..29 at y=12
        t = (y - 2) / 10.0
        xl = int(round(4 - 2 * t))
        xr = int(round(27 + 2 * t))
        for x in range(xl, xr + 1):
            # Rim border thickness = 2px top/bottom, 2px left/right
            is_outer = (y == 2 or y == 12 or x == xl or x == xr)
            is_rim = (y <= 3 or y >= 11 or x <= xl + 1 or x >= xr - 1)
            if is_outer:
                put_px(img, x, y, cop[0])
            elif is_rim:
                # Top-left lit copper rim
                if y == 3 or x == xl + 1:
                    put_px(img, x, y, ora[5] if x < 20 else ora[4])
                elif y == 11:
                    put_px(img, x, y, ora[5] if x < 16 else cop[4])
                else:
                    put_px(img, x, y, cop[3])
            else:
                # Interior dark hopper basin before heaping rivets
                put_px(img, x, y, cop[1] if x > 15 else cop[2])

    # 4. Heaped with Round Rivet Heads inside & mounding slightly above the wide square mouth!
    # Steel/iron round dome rivet heads piled higher in center (y=2..10, x=5..26)
    # Draw back-to-front rows of 3x3 / 4x3 round domed rivet heads so each individual round head pops at 1x!
    rivets = [
        # Back row (mounding up at y=1..4 in middle!)
        (11, 2), (15, 1), (19, 2),
        (7, 3), (13, 3), (17, 3), (22, 3),
        # Upper-mid row
        (6, 5), (10, 4), (15, 4), (20, 4), (24, 5),
        # Center heaped row
        (8, 6), (12, 6), (17, 5), (22, 6),
        (5, 7), (10, 7), (14, 7), (19, 7), (25, 7),
        # Front row nestled against front copper lip (y=8..10)
        (7, 8), (12, 8), (16, 8), (21, 8), (24, 9),
        (9, 9), (14, 9), (19, 9),
    ]
    for rx, ry in rivets:
        # 3x3 round rivet head with dark outline/crevice, mid steel dome, bright top-left specular dot
        # Base 3x3 dome (cross + corners clipped or dark-shaded so it reads round!)
        put_px(img, rx, ry - 1, steel[0])
        put_px(img, rx - 1, ry, steel[0])
        put_px(img, rx + 2, ry, steel[0])
        put_px(img, rx + 2, ry + 1, steel[0])
        put_px(img, rx, ry + 2, steel[0])
        put_px(img, rx + 1, ry + 2, steel[0])
        # 2x2 core dome
        put_px(img, rx, ry, steel[6])      # top-left bright highlight
        put_px(img, rx + 1, ry, steel[4])  # top-right mid-light
        put_px(img, rx, ry + 1, steel[4])  # bottom-left mid-light
        put_px(img, rx + 1, ry + 1, steel[2])  # bottom-right shadow

    # Restore crisp front inner & outer copper rim lip in front of the rivet heap (y=11..13, x=2..29)
    for x in range(2, 30):
        put_px(img, x, 11, cop[0] if (x == 2 or x == 29) else (yel[4] if x < 14 else ora[4] if x < 23 else cop[3]))
        put_px(img, x, 12, cop[0] if (x == 2 or x == 29) else (ora[4] if x < 16 else cop[3] if x < 24 else cop[2]))
        put_px(img, x, 13, cop[0])

    # 5. Sharply Tapered Copper Belly (y=14..22)
    # Tapers sharply from x=3..28 at y=14 down to x=12..19 at y=22!
    for y in range(14, 23):
        t = (y - 14) / 8.0
        xl = int(round(3 + 9 * t))
        xr = int(round(28 - 9 * t))
        w = max(1, xr - xl)
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 22:
                put_px(img, x, y, cop[0])
            else:
                # 4-facet / planar + cylindrical copper shading with top-left light
                rel = (x - xl) / float(w)
                if rel < 0.18:
                    col = ora[4]
                elif rel < 0.38:
                    col = ora[5] if y < 18 else ora[4]
                elif rel < 0.62:
                    col = cop[4]
                elif rel < 0.82:
                    col = cop[2]
                else:
                    col = cop[1]
                put_px(img, x, y, col)
        # Seam line & copper rivets down the front-left and front-right hopper corners
        seam_l = xl + max(2, int(round(w * 0.25)))
        seam_r = xl + min(w - 2, int(round(w * 0.75)))
        if y < 22:
            put_px(img, seam_l, y, cop[3])
            put_px(img, seam_r, y, cop[1])
            if y in (15, 18, 20):
                put_px(img, seam_l - 1, y, yel[4])
                put_px(img, seam_r - 1, y, cop[4])

    # Horizontal reinforcing copper collar band at top of belly (y=14)
    for x in range(4, 28):
        put_px(img, x, 14, cop[3] if x < 16 else cop[2])

    # 6. Front-Left and Front-Right Stubby Legs bolted to the hopper sides (drawn over belly edges)
    # Left Stubby Leg (x=2..6, y=16..29)
    # Copper/iron shoulder bracket at y=16..19
    draw_rect(img, 2, 16, 6, 20, kuro[3], outline=kuro[0])
    put_px(img, 3, 17, kuro[5])
    put_px(img, 4, 17, cop[4])  # copper rivet on bracket
    # Squat vertical leg column y=20..27
    draw_rect(img, 2, 20, 5, 27, kuro[2], outline=kuro[0])
    for y in range(21, 27):
        put_px(img, 3, y, kuro[4])
        put_px(img, 4, y, kuro[2])
    # Chunky stubby foot pad y=27..29
    draw_rect(img, 1, 27, 6, 29, kuro[2], outline=kuro[0])
    put_px(img, 2, 28, kuro[4])
    put_px(img, 3, 28, kuro[3])

    # Right Stubby Leg (x=25..29, y=16..29)
    draw_rect(img, 25, 16, 29, 20, kuro[2], outline=kuro[0])
    put_px(img, 26, 17, kuro[4])
    put_px(img, 27, 17, cop[3])  # copper rivet on bracket
    # Squat vertical leg column y=20..27
    draw_rect(img, 26, 20, 29, 27, kuro[1], outline=kuro[0])
    for y in range(21, 27):
        put_px(img, 27, y, kuro[3])
        put_px(img, 28, y, kuro[1])
    # Chunky stubby foot pad y=27..29
    draw_rect(img, 25, 27, 30, 29, kuro[1], outline=kuro[0])
    put_px(img, 26, 28, kuro[3])
    put_px(img, 27, 28, kuro[2])

    # 7. Black Front Chute at bottom of sharply tapered belly (x=12..19, y=20..29)
    # 3/4 top-down: bolted black iron collar at y=20..22, angled top hood plane jutting forward y=22..25, open dark trough mouth facing forward at y=25..29!
    # Mounting collar around bottom of copper belly
    draw_rect(img, 11, 20, 20, 22, kuro[2], outline=kuro[0])
    for x in range(12, 20):
        put_px(img, x, 21, kuro[4] if x < 16 else kuro[2])
    put_px(img, 12, 21, cop[4])  # corner bolt
    put_px(img, 19, 21, cop[3])  # corner bolt

    # Forward-angled top plane / cheeks of black front chute (y=22..25)
    draw_rect(img, 12, 22, 19, 25, kuro[3], outline=kuro[0])
    for x in range(13, 19):
        put_px(img, x, 23, kuro[4] if x < 16 else kuro[3])
        put_px(img, x, 24, kuro[3] if x < 16 else kuro[2])

    # Open U-shaped black front chute spout facing forward (y=25..29)
    draw_rect(img, 12, 25, 19, 29, kuro[1], outline=kuro[0])
    # Left & right thick black iron chute walls
    for y in range(25, 29):
        put_px(img, 13, y, kuro[4])  # lit left rim of chute
        put_px(img, 18, y, kuro[2])  # right rim of chute
    # Dark interior chute throat + one bright steel rivet about to drop out!
    draw_rect(img, 14, 25, 17, 28, kuro[0])
    # Lip at bottom edge of chute trough
    for x in range(13, 19):
        put_px(img, x, 28, kuro[3] if x < 16 else kuro[2])
    # Single gleaming rivet head sitting inside the black chute mouth ready to dispense
    put_px(img, 15, 26, steel[6])
    put_px(img, 16, 26, steel[4])
    put_px(img, 15, 27, steel[3])
    put_px(img, 16, 27, steel[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-flywheel": (draw_flywheel(), (32, 32)),
        "fa-dwarven-stamping-hammer": (draw_stamping_hammer(), (32, 48)),
        "fa-dwarven-rivet-hopper": (draw_rivet_hopper(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()