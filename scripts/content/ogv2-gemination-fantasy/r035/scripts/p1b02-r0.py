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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, color)


def ellipse_fill(img, cx, cy, rx, ry, color):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx if rx > 0 else 0
            dy = (y - cy) / ry if ry > 0 else 0
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, color)


def validate_image(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} not in palette at ({x}, {y})")


def draw_split_lotus_root():
    """
    32x16 px: A thick tan lotus root lies across two knobby joints,
    with its ivory cut end facing forward around a ring of large dark holes.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    skin = P["cedar"]      # [0..6] tan lotus root skin
    knot = P["soil"]       # [0..5] darker fibrous joint crevices
    flesh = P["cream"]     # [0..6] ivory cut flesh
    shadow = P["pavement"] # [0..6] ground contact shadow

    # Soft ground contact shadow (opaque dark pixels under lobes & cut end)
    hline(img, 3, 28, 14, shadow[1])
    hline(img, 5, 27, 15, shadow[0])
    hline(img, 18, 28, 13, shadow[1])
    put(img, 2, 13, shadow[1])
    put(img, 29, 13, shadow[1])

    # Define upper and lower profile of the lotus root across x = 1..22
    # Back-left tapered stem tip (x=1..3), Lobe 1 (x=4..10), Joint 1 (x=11..12),
    # Lobe 2 (x=13..19), Joint 2 / collar into front-right cut face (x=20..21).
    profile = {
        1:  (6, 8),
        2:  (5, 9),
        3:  (3, 11),
        4:  (2, 12),
        5:  (1, 13),
        6:  (1, 13),
        7:  (1, 13),
        8:  (1, 13),
        9:  (2, 13),
        10: (3, 12),
        11: (4, 11),  # Knobby joint 1
        12: (3, 12),
        13: (2, 13),
        14: (1, 14),
        15: (1, 14),
        16: (1, 14),
        17: (1, 14),
        18: (2, 14),
        19: (3, 13),
        20: (3, 13),  # Knobby joint 2 before cut segment
        21: (2, 14),
        22: (2, 14),
    }

    # Paint cylindrical 3/4 top-down body of the tan lotus root
    for x, (y_top, y_bot) in profile.items():
        height = y_bot - y_top
        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot:
                put(img, x, y, skin[0])
            else:
                rel = (y - y_top) / max(1, height)
                # 3/4 top-down shading: bright top plane (25-45%), mid front curve, dark bottom
                if rel <= 0.25:
                    c = skin[5]
                elif rel <= 0.45:
                    c = skin[4]
                elif rel <= 0.70:
                    c = skin[3]
                elif rel <= 0.86:
                    c = skin[2]
                else:
                    c = skin[1]
                put(img, x, y, c)

    # Left stem tip outline & dark woody nub
    vline(img, 1, 6, 8, skin[0])
    put(img, 2, 6, knot[2])
    put(img, 2, 7, knot[1])
    put(img, 2, 8, skin[0])

    # Specular top-left highlight streaks on the two rounded lobes
    hline(img, 5, 8, 3, skin[6])
    put(img, 6, 2, skin[5])
    hline(img, 14, 17, 3, skin[6])
    put(img, 15, 2, skin[5])

    # Subtle lengthwise speckles/pores on tan lotus skin
    for px, py in [(5, 7), (7, 9), (9, 6), (14, 8), (16, 10), (18, 7)]:
        put(img, px, py, skin[2])
    for px, py in [(6, 5), (8, 5), (15, 5), (17, 6)]:
        put(img, px, py, skin[4])

    # Knobby Joint 1 (around x=10..12): dark constricted ring + knobby rootlet bumps
    vline(img, 11, 5, 10, knot[1])
    put(img, 11, 4, knot[0])
    put(img, 11, 11, knot[0])
    put(img, 10, 5, knot[2])
    put(img, 10, 9, knot[2])
    put(img, 12, 6, skin[2])
    put(img, 12, 10, knot[1])
    # Small knobby rootlet nubs protruding at joint 1
    put(img, 11, 3, skin[0])
    put(img, 10, 4, knot[3])
    put(img, 12, 12, skin[0])
    put(img, 11, 12, skin[0])

    # Knobby Joint 2 (around x=19..20): second constricted ring with bumps
    vline(img, 20, 4, 12, knot[1])
    put(img, 20, 3, knot[0])
    put(img, 20, 13, knot[0])
    put(img, 19, 5, knot[2])
    put(img, 19, 8, knot[2])
    put(img, 19, 11, knot[1])
    put(img, 20, 2, skin[0])
    put(img, 21, 5, skin[4])

    # Short 3rd segment shoulder (x=21..23) leading to the forward-facing cut end
    for x in (21, 22, 23):
        put(img, x, 2, skin[0])
        put(img, x, 3, skin[5])
        put(img, x, 4, skin[4])
        put(img, x, 13, skin[1])
        put(img, x, 14, skin[0])

    # Forward-right facing ivory cut cross-section (x=21..30, y=2..14)
    # Drawn as a tilted 3/4 oval disc facing forward-right
    cx, cy = 25.5, 8.0
    rx, ry = 4.6, 6.2
    for y in range(1, 15):
        for x in range(21, 31):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.76:
                    # Thin tan skin rim / dark outline around cut face
                    if dx > 0.2 or dy > 0.35:
                        put(img, x, y, skin[0])
                    else:
                        put(img, x, y, flesh[0])
                else:
                    # Ivory flesh shaded top-left light to bottom-right warm cream
                    shade_val = dx * 0.45 + dy * 0.55
                    if shade_val < -0.25:
                        put(img, x, y, flesh[6])
                    elif shade_val < 0.15:
                        put(img, x, y, flesh[5])
                    elif shade_val < 0.45:
                        put(img, x, y, flesh[4])
                    else:
                        put(img, x, y, flesh[3])

    # Crisp outer rim outline on right/bottom of cut end
    for py in range(4, 13):
        if img.getpixel((30, py))[3] == 255:
            put(img, 30, py, skin[0])
    put(img, 25, 2, skin[0])
    put(img, 26, 2, skin[0])
    put(img, 25, 14, skin[0])
    put(img, 26, 14, skin[0])

    # Ring of 7 large dark holes + 1 smaller central pore inside the ivory cut face
    # Each hole gets a dark interior (knot[0] / flesh[0]) and a subtle rim shadow/highlight
    ring_holes = [
        (25, 4),   # top
        (28, 5),   # top-right
        (28, 8),   # mid-right
        (27, 11),  # bottom-right
        (25, 12),  # bottom
        (23, 10),  # bottom-left
        (23, 6),   # top-left
    ]
    for hx, hy in ring_holes:
        put(img, hx, hy, knot[0])
        # Make holes read unmistakably large (2-3 px) with inner tunnel depth
        if hx <= 26:
            put(img, hx + 1, hy, flesh[0])
        else:
            put(img, hx - 1, hy, flesh[0])
        # Subtle bright ivory rim catch-light on bottom-right edge of hole
        if img.getpixel((hx, hy + 1))[3] == 255 and img.getpixel((hx, hy + 1)) != knot[0]:
            put(img, hx, hy + 1, flesh[6])

    # Central small vascular hole
    put(img, 26, 8, knot[0])
    put(img, 25, 8, flesh[2])

    return img


def draw_citrus_oil_press():
    """
    32x32 px: A hinged bronze cup stands open above a ridged yellow cone,
    with half an orange on the cone and a wide pouring lip projecting from the front foot.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    bronze = P["cha"]       # [0..7] warm aged bronze body, arch, hinged cup & lever
    brass = P["floorwood"]  # [0..5] rich golden-bronze accents
    cone_y = P["yellow"]    # [0..5] ridged yellow ceramic/brass reamer cone
    citrus = P["orange"]    # [0..5] half orange rind & juicy pulp
    pith = P["cream"]       # [0..6] pale orange pith ring & juice highlights
    shadow = P["pavement"]  # [0..6] contact shadow

    # 1. Ground contact shadow under arched bronze base & projecting front pouring lip
    ellipse_fill(img, 16, 28, 11.5, 2.8, shadow[1])
    ellipse_fill(img, 15, 30, 5.5, 1.5, shadow[0])
    hline(img, 12, 18, 31, shadow[0])

    # 2. Heavy bronze tripod/pedestal base (y=23..29) in 3/4 view
    # Left & right splayed bronze feet
    rect(img, 5, 25, 9, 28, bronze[2])
    hline(img, 5, 9, 25, bronze[4])
    hline(img, 5, 9, 28, bronze[0])
    vline(img, 5, 25, 28, bronze[0])
    put(img, 6, 26, bronze[5])

    rect(img, 22, 25, 26, 28, bronze[1])
    hline(img, 22, 26, 25, bronze[3])
    hline(img, 22, 26, 28, bronze[0])
    vline(img, 26, 25, 28, bronze[0])

    # Central pedestal column / catch-basin under cone (x=9..22, y=18..27)
    ellipse_fill(img, 15.5, 25.0, 6.8, 2.8, bronze[2])
    ellipse_fill(img, 15.5, 24.5, 6.2, 2.3, bronze[3])
    # Outline pedestal base
    for x in range(9, 23):
        put(img, x, 27, bronze[0])
    put(img, 8, 26, bronze[0])
    put(img, 23, 26, bronze[0])

    # Catch-basin bowl body (x=8..23, y=17..24)
    for y in range(17, 25):
        span = 8 if y < 22 else 7
        x0 = 16 - span
        x1 = 15 + span
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                put(img, x, y, bronze[0])
            else:
                rel = (x - x0) / max(1, x1 - x0)
                if rel < 0.22:
                    c = bronze[5]
                elif rel < 0.45:
                    c = bronze[6] if y < 20 else bronze[5]
                elif rel < 0.72:
                    c = bronze[4]
                else:
                    c = bronze[2]
                put(img, x, y, c)
    hline(img, 9, 22, 24, bronze[0])

    # 3/4 Top plane of the catch-basin rim (ellipse around y=16..19)
    ellipse_fill(img, 15.5, 17.5, 8.2, 3.0, bronze[0])
    ellipse_fill(img, 15.5, 17.5, 7.3, 2.3, bronze[5])
    # Top-left rim highlight
    hline(img, 10, 16, 15, bronze[6])
    put(img, 9, 16, bronze[6])
    # Dark interior well filled with pressed golden citrus oil/juice
    ellipse_fill(img, 15.5, 17.7, 5.8, 1.7, bronze[1])
    hline(img, 11, 19, 18, citrus[3])
    hline(img, 12, 18, 19, citrus[4])

    # 3. Wide pouring lip projecting forward from the front foot / front basin (x=11..19, y=22..30)
    # Front foot pillar + wide trough spout projecting forward-down
    for y in range(21, 30):
        half_w = 4 if y < 27 else 3
        x0, x1 = 15 - half_w, 15 + half_w
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 29:
                put(img, x, y, bronze[0])
            elif x == x0 + 1:
                put(img, x, y, bronze[6])  # bright left raised rim of pouring lip
            elif x == x1 - 1:
                put(img, x, y, bronze[3])  # shaded right raised rim of pouring lip
            else:
                # Open concave channel down the wide pouring lip with a trickle of citrus oil
                if y <= 26:
                    put(img, x, y, bronze[2])
                else:
                    put(img, x, y, bronze[4])
    # Channel opening connecting basin to wide pouring lip
    rect(img, 13, 19, 17, 25, bronze[1])
    vline(img, 12, 20, 27, bronze[6])
    vline(img, 18, 20, 27, bronze[3])
    vline(img, 11, 21, 28, bronze[0])
    vline(img, 19, 21, 28, bronze[0])
    # Flared wide lip front edge at y=28..30
    hline(img, 11, 19, 28, bronze[5])
    put(img, 11, 28, bronze[0])
    put(img, 19, 28, bronze[0])
    hline(img, 12, 18, 29, bronze[2])
    hline(img, 12, 18, 30, bronze[0])
    # Golden citrus oil bead inside the pouring trough
    vline(img, 15, 20, 26, citrus[4])
    put(img, 14, 24, citrus[5])
    put(img, 15, 27, citrus[5])

    # 4. Rear vertical bronze spine/post supporting the hinge (x=22..25, y=7..18)
    for y in range(7, 18):
        put(img, 22, y, bronze[0])
        put(img, 23, y, bronze[5])
        put(img, 24, y, bronze[3])
        put(img, 25, y, bronze[0])
    hline(img, 22, 25, 7, bronze[0])

    # 5. Ridged yellow reamer cone rising from center of basin (x=10..21, y=12..19)
    # Visible lower skirt of the ridged yellow cone below the half-orange
    for y in range(13, 19):
        half = 2 + (y - 12)
        x0 = 15 - half
        x1 = 16 + half
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                put(img, x, y, cone_y[0])
            else:
                # Alternating vertical ridges on the yellow cone
                ridge = (x + (0 if y < 16 else 0)) % 2 == 0
                if x < 14:
                    put(img, x, y, cone_y[5] if ridge else cone_y[3])
                elif x <= 17:
                    put(img, x, y, cone_y[4] if ridge else cone_y[2])
                else:
                    put(img, x, y, cone_y[3] if ridge else cone_y[1])
    # Scalloped bottom edge of the ridged yellow cone sitting in the basin
    for x in range(10, 22):
        put(img, x, 19, cone_y[0] if x % 2 == 0 else cone_y[2])

    # 6. Half an orange impaled/resting on top of the ridged yellow cone (x=10..21, y=9..15)
    # Drawn tilted slightly so we see the dome of bright orange peel AND a rim of pith/pulp
    # Bottom scalloped edge where orange sits pressed onto cone ridges
    for y in range(10, 15):
        for x in range(10, 21):
            dx = (x - 15.2) / 5.3
            dy = (y - 12.8) / 3.2
            if dx * dx + dy * dy <= 1.0:
                if y == 14:
                    # Pale pith band & juicy flesh pressed over the yellow cone
                    put(img, x, y, pith[5] if x < 16 else pith[3])
                else:
                    # Rounded 3/4 orange peel dome
                    if dx * dx + dy * dy > 0.75:
                        put(img, x, y, citrus[0])
                    elif x < 14 and y < 12:
                        put(img, x, y, citrus[5])
                    elif x < 17 and y < 13:
                        put(img, x, y, citrus[4])
                    elif x < 19:
                        put(img, x, y, citrus[3])
                    else:
                        put(img, x, y, citrus[2])
    # Top outline & dimpled orange peel texture + small green/brown calyx button
    hline(img, 13, 17, 9, citrus[0])
    put(img, 11, 10, citrus[0])
    put(img, 12, 10, citrus[0])
    put(img, 18, 10, citrus[0])
    put(img, 19, 10, citrus[0])
    put(img, 10, 13, citrus[0])
    put(img, 20, 13, citrus[0])
    hline(img, 11, 19, 14, pith[5])
    put(img, 10, 14, citrus[0])
    put(img, 20, 14, citrus[0])
    hline(img, 12, 18, 15, citrus[3])  # visible juicy orange pulp skirt
    put(img, 15, 10, brass[2])         # navel/stem dimple on top of orange half
    put(img, 13, 11, citrus[5])
    put(img, 17, 12, citrus[2])
    # Yellow cone tip poking slightly or visible ridge notches beneath pulp
    put(img, 13, 15, cone_y[4])
    put(img, 15, 15, cone_y[5])
    put(img, 17, 15, cone_y[3])

    # 7. Hinged bronze presser cup standing OPEN above the cone (x=8..23, y=1..9)
    # Tilted up & back to the right on the hinge at (22, 7), showing outer bronze dome
    # on top-left and dark concave inner cup underside facing the orange!
    # Hinge knuckle on right post (x=21..25, y=6..9)
    rect(img, 21, 6, 25, 9, bronze[0])
    rect(img, 22, 7, 24, 8, bronze[5])
    put(img, 23, 7, pith[5])  # brass hinge pin highlight

    # Open cup dome & underside (centered around x=15, y=5, tilted upward-left)
    for y in range(2, 9):
        for x in range(8, 22):
            # Tilted oval for the raised bronze cup
            tx = (x - 15.0) * 0.92 + (y - 5.2) * 0.38
            ty = -(x - 15.0) * 0.38 + (y - 5.2) * 0.92
            d = (tx / 6.4) ** 2 + (ty / 3.0) ** 2
            if d <= 1.0:
                if d > 0.74:
                    put(img, x, y, bronze[0])
                elif ty < 0.2:
                    # Top plane of bronze cup dome (lit from top-left)
                    if tx < -1.5:
                        put(img, x, y, bronze[7])
                    elif tx < 1.8:
                        put(img, x, y, bronze[6])
                    else:
                        put(img, x, y, bronze[4])
                else:
                    # Concave open underside of the hinged bronze cup
                    put(img, x, y, bronze[1] if tx > -1.0 else bronze[2])

    # Clear dark concave mouth opening of the hinged cup (underside rim)
    hline(img, 10, 16, 6, bronze[1])
    hline(img, 11, 18, 7, bronze[1])
    hline(img, 9, 14, 5, bronze[5])   # bright front lip of the open bronze cup
    hline(img, 14, 19, 6, bronze[4])
    hline(img, 11, 18, 8, bronze[0])

    # Small lever handle / finial projecting up-left from the hinged bronze cup (x=3..10, y=1..4)
    hline(img, 4, 9, 1, bronze[0])
    hline(img, 3, 10, 2, bronze[6])
    put(img, 3, 2, bronze[0])
    put(img, 10, 2, bronze[4])
    hline(img, 4, 9, 3, bronze[3])
    put(img, 3, 3, bronze[0])
    hline(img, 5, 8, 4, bronze[0])

    return img


def draw_pigment_crayon_sheaf():
    """
    32x16 px: Five thick sticks of ochre, chalk and brick-red pigment lie bound in canvas
    with their blunt colored ends projecting in a staggered fan.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ochre = P["yellow"]     # [0..5] warm golden ochre pigment sticks
    chalk = P["white"]      # [0..6] creamy-white chalk stick
    brick = P["brick"]      # [0..6] deep terracotta brick-red pigment sticks
    canvas = P["cream"]     # [0..6] coarse unbleached canvas wrap
    twine = P["wood"]       # [0..6] dark binding cord over the canvas
    shadow = P["pavement"]  # [0..6] soft ground contact shadow

    # 1. Soft ground shadow under the sheaf & staggered projecting tips
    hline(img, 3, 28, 14, shadow[1])
    hline(img, 5, 25, 15, shadow[0])
    hline(img, 22, 29, 13, shadow[1])
    put(img, 2, 12, shadow[1])

    # Helper to draw a thick 3/4 top-down pigment stick along a slightly angled path
    # Each stick has a bright top plane, mid front side, and its own dark ramp outline.
    def draw_stick(x_start, y_start, x_end, y_end, ramp, top_idx, mid_idx, shd_idx):
        steps = max(abs(x_end - x_start), 1)
        for i in range(steps + 1):
            t = i / steps
            x = int(round(x_start + (x_end - x_start) * t))
            yc = int(round(y_start + (y_end - y_start) * t))
            # 4px thick stick: top outline yc-2, top plane yc-1, front face yc, bottom outline yc+1
            put(img, x, yc - 2, ramp[0])
            put(img, x, yc - 1, ramp[top_idx])
            put(img, x, yc,     ramp[mid_idx])
            put(img, x, yc + 1, ramp[0])
        # Blunt 3/4 rounded end cap on the right (x_end, yc_end)
        yc = y_end
        # Left bevel of blunt tip face + 2px wide flat chalky end face
        put(img, x_end,     yc - 2, ramp[0])
        put(img, x_end,     yc - 1, ramp[min(len(ramp) - 1, top_idx + 1)])
        put(img, x_end,     yc,     ramp[top_idx])
        put(img, x_end,     yc + 1, ramp[0])

        put(img, x_end + 1, yc - 2, ramp[0])
        put(img, x_end + 1, yc - 1, ramp[top_idx])
        put(img, x_end + 1, yc,     ramp[shd_idx])
        put(img, x_end + 1, yc + 1, ramp[0])

        # Rounded front-right cap outline
        put(img, x_end + 2, yc - 1, ramp[0])
        put(img, x_end + 2, yc,     ramp[0])

    # Draw back/left butts of sticks peeking out behind the canvas wrap (x=1..7)
    # Staggered back ends so the bundle reads clearly as bound individual sticks
    back_sticks = [
        (3, 4,  8, 5,  ochre, 4, 3, 2),
        (2, 6,  8, 6,  brick, 5, 3, 2),
        (1, 8,  8, 8,  chalk, 5, 4, 2),
        (2, 10, 8, 10, ochre, 4, 2, 1),
        (4, 12, 8, 11, brick, 4, 3, 1),
    ]
    for xs, ys, xe, ye, rmp, ti, mi, si in back_sticks:
        steps = max(xe - xs, 1)
        for i in range(steps + 1):
            x = xs + i
            yc = int(round(ys + (ye - ys) * (i / steps)))
            put(img, x, yc - 1, rmp[0])
            put(img, x, yc,     rmp[ti])
            put(img, x, yc + 1, rmp[mi])
            put(img, x, yc + 2, rmp[0])
        # Left butt outline
        yc0 = ys
        vline(img, xs, yc0 - 1, yc0 + 2, rmp[0])

    # 2. Five thick sticks fanning out to the right in a staggered fan (back-to-front order for 3/4 overlap!)
    # Stick 1 (back-most, top): Ochre stick fanning up-right to x=25, y=3
    draw_stick(17, 4, 25, 3, ochre, 4, 3, 2)

    # Stick 2 (upper-mid): Brick-red stick projecting furthest to x=28, y=5
    draw_stick(17, 6, 28, 5, brick, 5, 4, 2)

    # Stick 3 (center): Thick white chalk stick projecting to x=29, y=8
    draw_stick(17, 8, 29, 8, chalk, 5, 4, 2)
    # Extra chalk dust highlight on top plane of white chalk stick
    hline(img, 20, 28, 7, chalk[6])

    # Stick 4 (lower-mid): Golden ochre stick projecting to x=27, y=11
    draw_stick(17, 10, 27, 11, ochre, 4, 3, 2)
    hline(img, 20, 26, 10, ochre[5])

    # Stick 5 (front-most, bottom): Deep brick-red stick fanning forward-right to x=24, y=13
    draw_stick(16, 11, 24, 13, brick, 5, 3, 2)

    # 3. Coarse canvas wrapper tightly binding the middle of the sheaf (x=6..19, y=2..14)
    # 3/4 perspective: rounded top plane of folded canvas (y=3..6), front face with folds & twine (y=7..13)
    for x in range(6, 20):
        # Slight waist constriction where the twine cinches the canvas at x=11..14
        cinch = 1 if 11 <= x <= 13 else 0
        y_top = 2 + (1 if x in (6, 19) else 0) + (0 if cinch == 0 else 0)
        y_bot = 14 - (1 if x in (6, 7) else 0)

        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot or x == 6:
                put(img, x, y, canvas[0])
            elif x == 19 and (y <= y_top + 1 or y >= y_bot - 1):
                put(img, x, y, canvas[0])
            else:
                rel = (y - y_top) / max(1, y_bot - y_top)
                # Woven canvas texture (subtle checkerboard weave on top/front)
                weave = ((x + y) % 2 == 0)
                if rel <= 0.25:
                    c = canvas[6] if weave else canvas[5]
                elif rel <= 0.48:
                    c = canvas[5] if weave else canvas[4]
                elif rel <= 0.72:
                    c = canvas[4] if weave else canvas[3]
                elif rel <= 0.88:
                    c = canvas[2]
                else:
                    c = canvas[1]
                put(img, x, y, c)

    # Diagonal overlapped canvas fold across the top-front face + dark right cuff edge
    for x in range(8, 18):
        fy = 6 + (x - 8) // 3
        put(img, x, fy, canvas[2])
        put(img, x, fy - 1, canvas[6])

    # Scalloped right mouth of the canvas wrap hugging each of the 5 emerging sticks (x=18..19)
    for py in [3, 5, 7, 9, 11, 13]:
        put(img, 19, py, canvas[0])
    for py in [4, 6, 8, 10, 12]:
        put(img, 19, py, canvas[3])
        put(img, 18, py, canvas[5])

    # Double wrap of dark brown binding cord/twine around the middle of the canvas (x=11..13)
    for tx in (11, 13):
        put(img, tx, 2, twine[0])
        put(img, tx, 3, twine[5])
        put(img, tx, 4, twine[4])
        for ty in range(5, 12):
            put(img, tx, ty, twine[3] if ty < 9 else twine[2])
        put(img, tx, 12, twine[1])
        put(img, tx, 13, twine[0])
        put(img, tx, 14, twine[0])
    # Shadow trough between the two twine loops & knot in front
    vline(img, 12, 3, 13, canvas[1])
    put(img, 12, 8, twine[0])
    put(img, 12, 9, twine[4])   # prominent square knot on front-top of canvas
    put(img, 13, 9, twine[5])
    put(img, 11, 10, twine[1])
    put(img, 12, 10, twine[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-split-lotus-root": (draw_split_lotus_root(), (32, 16)),
        "fa-citrus-oil-press": (draw_citrus_oil_press(), (32, 32)),
        "fa-pigment-crayon-sheaf": (draw_pigment_crayon_sheaf(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()