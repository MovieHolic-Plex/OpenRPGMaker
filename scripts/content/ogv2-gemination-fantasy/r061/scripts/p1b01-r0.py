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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_sawblade_cradle():
    """fa-sawblade-cradle: Blue-steel sawblade in low oak cradle, coarse teeth & square central hole clear above front rail."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    tile = PAL["tile"]
    wood = PAL["wood"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the low oak cradle
    hline(img, 2, 29, 29, pave[0])
    hline(img, 3, 28, 30, pave[0])
    hline(img, 3, 9, 29, ink[0])
    hline(img, 22, 28, 29, ink[0])
    hline(img, 4, 8, 30, ink[0])
    hline(img, 23, 27, 30, ink[0])
    hline(img, 9, 22, 28, pave[0])
    hline(img, 10, 21, 29, ink[0])

    # 2. Rear oak rail & slot cavity (3/4 top plane behind the blade)
    rect(img, 7, 14, 24, 20, wood[0])
    hline(img, 8, 15, 15, wood[5])
    hline(img, 16, 23, 15, wood[4])
    hline(img, 8, 16, 16, wood[5])
    hline(img, 17, 23, 16, wood[4])
    put(img, 11, 15, wood[4])
    put(img, 19, 16, wood[3])
    hline(img, 8, 23, 17, wood[1])
    rect(img, 8, 18, 23, 20, wood[0])

    # 3. Blue-steel circular sawblade with coarse directional teeth (slightly foreshortened for 3/4 view)
    cx, cy = 15.5, 11.5
    raw_mask = set()
    for y in range(1, 23):
        for x in range(3, 29):
            dx = (x - cx) / 1.06
            dy = (y - cy) / 0.96
            dist = math.hypot(dx, dy)
            if y >= 19 and abs(x - cx) <= 8.5:
                # Lower section tucked cleanly into the cradle slot
                if dist <= 9.2:
                    raw_mask.add((x, y))
                continue
            angle = math.atan2(dy, dx)
            u = ((angle + math.pi) / (2.0 * math.pi) * 14.0) % 1.0
            if u < 0.28:
                tooth = u / 0.28
            elif u < 0.80:
                tooth = (0.80 - u) / 0.52
            else:
                tooth = 0.0
            r_limit = 8.35 + 2.30 * tooth
            if dist <= r_limit:
                raw_mask.add((x, y))

    # Keep single 4-connected component so no tooth tip floats diagonally
    blade_mask = set()
    queue = [(15, 7)]
    blade_mask.add((15, 7))
    while queue:
        px, py = queue.pop()
        for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
            if (nx, ny) in raw_mask and (nx, ny) not in blade_mask:
                blade_mask.add((nx, ny))
                queue.append((nx, ny))

    # Carve 4x4 square central hole (x=14..17, y=10..13), well above front rail (y=19)
    hole_open = {(x, y) for y in range(10, 14) for x in range(14, 18)}
    blade_mask -= hole_open

    # 1px 3/4 plate thickness on the right/back edge of the blade
    back_mask = {(x + 1, y) for (x, y) in blade_mask if y <= 18 and (x + 1, y) not in hole_open}
    for x, y in back_mask:
        if (x, y) not in blade_mask:
            put(img, x, y, tile[0] if (x + 1, y) not in back_mask else tile[1])

    # Shade the blue-steel sawblade body and outline with tile[0]
    for x, y in blade_mask:
        is_edge = any(
            (nx, ny) not in blade_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge and y < 20:
            put(img, x, y, tile[0])
            continue

        # Diagonal metallic reflection sheen + top-left lighting
        diag = (x - cx) + (y - cy)
        band = (x - cx) * 0.75 + (y - cy) * 0.95
        if -6.2 <= band <= -3.4:
            col = tile[6] if x < 15 and y < 11 else tile[5]
        elif -8.5 <= band < -6.2 or (-3.4 < band <= -1.0):
            col = tile[4]
        elif 3.2 <= band <= 5.4:
            col = tile[4] if diag < 6 else tile[3]
        elif diag < -1.5:
            col = tile[4]
        elif diag < 4.5:
            col = tile[3]
        else:
            col = tile[2]

        # Ambient shadow right above the cradle slot
        if y >= 17:
            col = tile[2] if x < 17 else tile[1]
        put(img, x, y, col)

    # Crisp square central arbor hole border & machined collar bevel (y=8..15, clear above y=19 front rail)
    hline(img, 12, 18, 8, tile[5])
    vline(img, 12, 8, 14, tile[5])
    hline(img, 13, 19, 15, tile[2])
    vline(img, 19, 9, 15, tile[2])
    rect(img, 13, 9, 18, 14, tile[0])
    for x, y in hole_open:
        put(img, x, y, TRANSPARENT)

    # 4. Left & right heavy oak cradle posts (top plane y=14..18, front face y=19..29)
    # Left post (x=3..8)
    rect(img, 3, 14, 8, 29, wood[0])
    rect(img, 4, 15, 7, 17, wood[5])
    hline(img, 4, 6, 15, wood[6])
    put(img, 6, 16, wood[4])
    hline(img, 4, 7, 18, wood[6])  # Front-top bevel catching light
    vline(img, 4, 19, 28, wood[5])
    vline(img, 5, 19, 28, wood[4])
    vline(img, 6, 19, 28, wood[4])
    vline(img, 7, 19, 28, wood[3])
    hline(img, 4, 7, 28, wood[2])
    put(img, 5, 25, wood[3])
    put(img, 6, 21, wood[3])

    # Right post (x=23..28)
    rect(img, 23, 14, 28, 29, wood[0])
    rect(img, 24, 15, 27, 17, wood[4])
    hline(img, 24, 26, 15, wood[5])
    put(img, 26, 16, wood[3])
    hline(img, 24, 27, 18, wood[5])
    vline(img, 24, 19, 28, wood[4])
    vline(img, 25, 19, 28, wood[3])
    vline(img, 26, 19, 28, wood[2])
    vline(img, 27, 19, 28, wood[2])
    hline(img, 24, 27, 28, wood[1])
    put(img, 25, 24, wood[2])

    # 5. Front oak rail (top plane y=19..21, front face y=22..27)
    rect(img, 8, 19, 23, 27, wood[0])
    # Top plane of front rail
    hline(img, 8, 15, 20, wood[5])
    hline(img, 16, 23, 20, wood[4])
    hline(img, 8, 16, 21, wood[6])
    hline(img, 17, 23, 21, wood[5])
    # Front plank face of rail with oak grain
    hline(img, 8, 16, 22, wood[4])
    hline(img, 17, 23, 22, wood[3])
    hline(img, 8, 14, 23, wood[5])
    hline(img, 15, 20, 23, wood[4])
    hline(img, 21, 23, 23, wood[3])
    hline(img, 8, 13, 24, wood[3])
    hline(img, 14, 23, 24, wood[2])
    hline(img, 8, 17, 25, wood[3])
    hline(img, 18, 23, 25, wood[2])
    hline(img, 8, 15, 26, wood[2])
    hline(img, 16, 23, 26, wood[1])
    # Mortise joint seams where front rail meets posts
    vline(img, 8, 20, 26, wood[2])
    vline(img, 23, 20, 26, wood[1])

    # Iron joinery bolts on left and right oak posts
    put(img, 5, 22, steel[5])
    put(img, 6, 22, steel[3])
    put(img, 5, 23, steel[2])
    put(img, 6, 23, steel[0])

    put(img, 25, 22, steel[4])
    put(img, 26, 22, steel[2])
    put(img, 25, 23, steel[1])
    put(img, 26, 23, steel[0])

    return img


def draw_riveted_barrow_wheel():
    """fa-riveted-barrow-wheel: Solid iron wheel upright between oak chocks, square-ended axle from shallow copper hub."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    steel = PAL["steel"]
    copper = PAL["orange"]
    wood = PAL["wood"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under wheel and flanking oak chocks
    hline(img, 1, 29, 28, pave[0])
    hline(img, 2, 28, 29, pave[0])
    hline(img, 10, 20, 30, pave[0])
    hline(img, 2, 11, 28, ink[0])
    hline(img, 19, 28, 28, ink[0])
    hline(img, 3, 27, 29, ink[0])
    hline(img, 12, 18, 30, ink[0])

    # 2. Rear 3/4 top planes of the left & right oak chocks (behind the wheel's mid-lower flank)
    # Left chock rear shoulder (x=1..7, y=16..21)
    rect(img, 1, 16, 7, 21, wood[0])
    rect(img, 2, 17, 6, 20, wood[5])
    hline(img, 2, 5, 17, wood[6])
    # Right chock rear shoulder (x=23..29, y=16..21)
    rect(img, 23, 16, 29, 21, wood[0])
    rect(img, 24, 17, 28, 20, wood[4])
    hline(img, 24, 27, 17, wood[5])

    # 3. Solid iron barrow wheel: 3/4 top tread band (y=2..17) + circular front face (centered at 15, 17)
    cx, cy = 15.0, 17.0
    r_wheel = 10.6

    front_mask = set()
    tread_mask = set()
    for y in range(1, 30):
        for x in range(1, 30):
            if math.hypot(x - cx, y - cy) <= r_wheel:
                front_mask.add((x, y))
            for dz in (1, 2, 3, 4):
                if y <= 17 and math.hypot(x - cx, y - (cy - dz)) <= r_wheel:
                    tread_mask.add((x, y))

    full_wheel = front_mask | tread_mask

    # Render 3/4 top iron tire tread
    for x, y in tread_mask - front_mask:
        is_outer = any(
            (nx, ny) not in full_wheel
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outer:
            put(img, x, y, steel[0])
        else:
            if x <= 11:
                col = steel[6] if (8 <= x <= 11 and y <= 6) else steel[5]
            elif x <= 16:
                col = steel[5] if y <= 5 else steel[4]
            elif x <= 21:
                col = steel[3]
            else:
                col = steel[2] if y <= 11 else steel[1]
            # Transverse tire seam marks across the top tread
            if x in (9, 16, 21) and y <= 8:
                col = steel[3] if x < 17 else steel[2]
            put(img, x, y, col)

    # Render front face of the solid iron barrow wheel
    for x, y in front_mask:
        d = math.hypot(x - cx, y - cy)
        is_outer = any(
            (nx, ny) not in full_wheel
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outer:
            put(img, x, y, steel[0])
            continue

        # Top bevel edge where front face meets the 3/4 top tread
        is_front_rim_edge = any(
            (nx, ny) not in front_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_front_rim_edge and y < 17:
            put(img, x, y, steel[6] if x <= 15 else (steel[4] if x <= 21 else steel[3]))
            continue

        diag = (x - cx) + (y - cy)
        if d > 8.5:
            # Thick raised outer iron tire flange
            if diag < -5:
                col = steel[5]
            elif diag < 3:
                col = steel[4]
            elif diag < 9:
                col = steel[3]
            else:
                col = steel[2]
        elif d > 7.7:
            # Sunken step groove inside tire rim
            col = steel[1] if diag < 2 else steel[4]
        else:
            # Solid iron plate disc with subtle cross-seam & sheen
            if x == 15 or y == 17:
                col = steel[1] if diag >= 0 else steel[2]
            elif -4.5 <= (x - cx) * 0.8 + (y - cy) <= -1.5:
                col = steel[4]
            elif diag < -1:
                col = steel[3]
            elif diag < 6:
                col = steel[2]
            else:
                col = steel[1]
        put(img, x, y, col)

    # Ring of 8 raised iron rivets around the solid disc
    rivets = [
        (15, 10),
        (20, 12),
        (22, 17),
        (20, 22),
        (15, 24),
        (10, 22),
        (8, 17),
        (10, 12),
    ]
    for rx, ry in rivets:
        put(img, rx, ry, steel[6] if (rx + ry) <= 32 else steel[5])
        put(img, rx, ry + 1, steel[0])

    # 4. Left & right oak wedge chocks cradling the lower wheel curve
    # Left oak chock (x=1..11, y=18..28): tall outer block tapering inward to wedge toe under wheel
    left_top_back = {1: 18, 2: 17, 3: 17, 4: 17, 5: 18, 6: 20, 7: 22, 8: 23, 9: 25, 10: 26, 11: 27}
    left_top_front = {1: 21, 2: 20, 3: 20, 4: 20, 5: 21, 6: 22, 7: 23, 8: 24, 9: 25, 10: 26, 11: 27}
    for x in range(1, 12):
        yb = left_top_back[x]
        yf = left_top_front[x]
        for y in range(yb, 29):
            if x == 1 or x == 11 or y == 28 or y == yb:
                put(img, x, y, wood[0])
            elif y < yf:
                # 3/4 top wedge surface
                put(img, x, y, wood[6] if (x <= 4 and y == yb + 1) else wood[5])
            elif y == yf:
                # Front-top bevel ridge catching light
                put(img, x, y, wood[6] if x <= 7 else wood[5])
            else:
                # Front oak vertical face with grain
                if y == 27:
                    put(img, x, y, wood[2])
                elif (x + y) % 5 == 0:
                    put(img, x, y, wood[3])
                else:
                    put(img, x, y, wood[4] if x <= 6 else wood[3])

    # Right oak chock (x=19..29, y=18..28): symmetric wedge cradling bottom-right wheel rim
    for x in range(19, 30):
        mx = 30 - x
        yb = left_top_back[mx]
        yf = left_top_front[mx]
        for y in range(yb, 29):
            if x == 29 or x == 19 or y == 28 or y == yb:
                put(img, x, y, wood[0])
            elif y < yf:
                put(img, x, y, wood[5] if x <= 25 else wood[4])
            elif y == yf:
                put(img, x, y, wood[5] if x <= 25 else wood[4])
            else:
                if y == 27 or x >= 27:
                    put(img, x, y, wood[1] if y == 27 else wood[2])
                elif (x + y) % 5 == 0:
                    put(img, x, y, wood[2])
                else:
                    put(img, x, y, wood[3])

    # 5. Shallow copper-colored central hub (r=4.6 around (15, 17), with 1px 3/4 top collar)
    hub_mask = set()
    for y in range(11, 23):
        for x in range(10, 21):
            if math.hypot(x - 15.0, y - 17.0) <= 4.6 or (y >= 12 and math.hypot(x - 15.0, y - 16.0) <= 4.5):
                hub_mask.add((x, y))

    for x, y in hub_mask:
        is_edge = any(
            (nx, ny) not in hub_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put(img, x, y, copper[0])
        else:
            diag = (x - 15) + (y - 17)
            if y <= 13 and x <= 16:
                col = copper[5]
            elif diag <= -2:
                col = copper[5]
            elif diag <= 0:
                col = copper[4]
            elif diag <= 3:
                col = copper[3]
            else:
                col = copper[2] if diag <= 5 else copper[1]
            put(img, x, y, col)

    # 6. Thick square-ended iron axle projecting forward in 3/4 view from the copper hub
    # Drop shadow cast by projecting axle onto bottom of copper hub
    hline(img, 14, 18, 22, copper[0])
    put(img, 18, 20, copper[1])
    put(img, 18, 21, copper[0])

    # Axle outer box (x=13..17, y=15..21): top plane y=16..17, 3x3 square front face y=18..20
    rect(img, 13, 15, 17, 21, steel[0])
    # Horizontal top plane of square bar (bright overhead light)
    hline(img, 14, 15, 16, steel[6])
    put(img, 16, 16, steel[5])
    hline(img, 14, 15, 17, steel[6])
    put(img, 16, 17, steel[5])
    # Crisp 3x3 square front end face (x=14..16, y=18..20)
    put(img, 14, 18, steel[4])
    put(img, 15, 18, steel[3])
    put(img, 16, 18, steel[3])
    put(img, 14, 19, steel[3])
    put(img, 15, 19, steel[2])
    put(img, 16, 19, steel[2])
    put(img, 14, 20, steel[2])
    put(img, 15, 20, steel[2])
    put(img, 16, 20, steel[1])

    return img


def draw_copper_coal_hod():
    """fa-copper-coal-hod: Squat black coal chest, ribbed half-cylinder copper lid, black coal lumps behind low brass threshold."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    kuro = PAL["kuro"]
    copper = PAL["orange"]
    brass = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow beneath the squat chest and corner feet
    hline(img, 2, 29, 29, pave[0])
    hline(img, 3, 28, 30, pave[0])
    hline(img, 3, 8, 29, ink[0])
    hline(img, 23, 28, 29, ink[0])
    hline(img, 4, 8, 30, ink[0])
    hline(img, 23, 27, 30, ink[0])
    hline(img, 9, 22, 29, ink[0])

    # 2. Squat black iron chest chassis & curved side cheeks (x=3..28, y=5..29)
    # Upper curved iron side plates flanking the half-cylinder lid
    for y in range(6, 14):
        x_left = 4 if y == 6 else 3
        x_right = 27 if y == 6 else 28
        put(img, x_left, y, kuro[0])
        put(img, 4, y, kuro[0] if y == 6 else kuro[3])
        put(img, 27, y, kuro[0] if y == 6 else kuro[1])
        put(img, x_right, y, kuro[0])

    # Sloped 3/4 black side walls flanking the open coal mouth (y=14..19)
    for y in range(14, 20):
        put(img, 3, y, kuro[0])
        put(img, 4, y, kuro[4] if y <= 16 else kuro[3])
        put(img, 5, y, kuro[0])
        put(img, 26, y, kuro[0])
        put(img, 27, y, kuro[2] if y <= 16 else kuro[1])
        put(img, 28, y, kuro[0])

    # Squat black chest lower front body & corner bracket feet (y=20..29)
    rect(img, 3, 20, 28, 28, kuro[0])
    # Corner feet reaching y=29
    rect(img, 3, 27, 8, 29, kuro[0])
    rect(img, 23, 27, 28, 29, kuro[0])
    rect(img, 4, 27, 7, 28, kuro[2])
    put(img, 4, 27, kuro[3])
    rect(img, 24, 27, 27, 28, kuro[1])

    # Left & right vertical chest pillars below mouth
    vline(img, 4, 20, 27, kuro[3])
    vline(img, 27, 20, 27, kuro[1])

    # Squat front iron apron below brass threshold (y=24..27)
    hline(img, 5, 17, 24, kuro[3])
    hline(img, 18, 26, 24, kuro[2])
    rect(img, 5, 25, 26, 27, kuro[2])
    # Recessed dark cast-iron front panel
    rect(img, 7, 25, 24, 26, kuro[1])
    vline(img, 6, 25, 26, kuro[2])
    vline(img, 25, 25, 26, kuro[0])
    hline(img, 7, 18, 27, kuro[3])
    hline(img, 19, 24, 27, kuro[2])

    # 3. Ribbed copper roll-top lid (rolled back into a half cylinder at x=5..26, y=4..13)
    hline(img, 6, 25, 4, copper[0])
    put(img, 5, 5, copper[0])
    put(img, 26, 5, copper[0])
    for y in range(6, 14):
        put(img, 5, y, copper[0])
        put(img, 26, y, copper[0])

    # Sculpt 4 horizontal tambour ribs curving over the half-cylinder with top-left specular band
    for x in range(6, 26):
        is_spec = 8 <= x <= 13
        is_left = x <= 17
        is_far_right = x >= 22

        # Rib 1: rear curve (y=5..6)
        put(img, x, 5, copper[4] if is_spec else (copper[3] if is_left else copper[2]))
        put(img, x, 6, copper[1] if x <= 19 else copper[0])

        # Rib 2: upper crown catching peak light (y=7..9)
        put(img, x, 7, copper[5] if is_spec else (copper[4] if x <= 21 else copper[3]))
        put(img, x, 8, copper[4] if is_left else (copper[3] if not is_far_right else copper[2]))
        put(img, x, 9, copper[1] if x <= 18 else copper[0])

        # Rib 3: front-upper curve (y=10..11)
        put(img, x, 10, copper[5] if (9 <= x <= 11) else (copper[4] if is_left else (copper[3] if not is_far_right else copper[2])))
        put(img, x, 11, copper[1] if x <= 17 else copper[0])

        # Rib 4: front rolled lip of cylinder (y=12..13)
        put(img, x, 12, copper[4] if is_spec else (copper[3] if is_left else (copper[2] if x <= 23 else copper[1])))
        put(img, x, 13, copper[0])

    # Small copper roll-top pull handle centered on bottom lip (x=14..17, y=12..14)
    hline(img, 14, 17, 12, copper[5])
    hline(img, 14, 17, 13, copper[3])
    put(img, 13, 13, copper[0])
    put(img, 18, 13, copper[0])

    # 4. Open coal cavity & exposed chunky black coal lumps (x=6..25, y=14..19)
    rect(img, 6, 14, 25, 19, kuro[0])

    # Re-establish handle bottom outline over cavity top
    hline(img, 14, 17, 14, copper[0])

    # Hand-sculpted faceted anthracite coal lumps (back row + front mounded row)
    lumps = [
        # (x0, y0, w, h, glint)
        (6, 14, 4, 3, True),
        (11, 14, 3, 3, False),
        (18, 14, 4, 3, True),
        (22, 14, 3, 3, False),
        (8, 16, 4, 3, True),
        (13, 15, 4, 4, True),
        (17, 16, 4, 3, True),
        (21, 16, 4, 3, True),
        (6, 17, 3, 2, False),
        (11, 17, 3, 2, True),
        (15, 17, 3, 2, True),
        (19, 17, 3, 2, False),
    ]
    for lx, ly, lw, lh, has_glint in lumps:
        for dy in range(lh):
            for dx in range(lw):
                px, py = lx + dx, ly + dy
                if not (6 <= px <= 25 and 14 <= py <= 18):
                    continue
                if (px in range(14, 18)) and py == 14:
                    continue
                # Leave 1px dark crevice on bottom-right corners so lumps separate clearly
                if dx == lw - 1 and dy == lh - 1:
                    put(img, px, py, kuro[0])
                elif dx == 0 and dy == 0:
                    put(img, px, py, kuro[5] if has_glint else kuro[4])
                elif dx + dy <= 1:
                    put(img, px, py, kuro[3])
                elif dx == lw - 1 or dy == lh - 1:
                    put(img, px, py, kuro[1])
                else:
                    put(img, px, py, kuro[2])

    # 5. Low brass threshold retaining the coal lumps across the front mouth (x=4..27, y=19..23)
    rect(img, 4, 19, 27, 23, brass[0])
    # Let 3 coal peaks poke into y=19 right behind the gleaming y=20 brass top lip
    for cx_peak in (9, 14, 20):
        put(img, cx_peak, 19, kuro[2])
        put(img, cx_peak + 1, 19, kuro[1])

    # Gleaming top lip of the low brass threshold (y=20)
    hline(img, 5, 16, 20, brass[5])
    hline(img, 17, 26, 20, brass[4])
    put(img, 7, 20, brass[5])

    # Vertical front plate of the low brass threshold (y=21..22)
    hline(img, 5, 13, 21, brass[4])
    hline(img, 14, 21, 21, brass[3])
    hline(img, 22, 26, 21, brass[2])

    hline(img, 5, 16, 22, brass[2])
    hline(img, 17, 26, 22, brass[1])

    # Brass threshold rivets
    for rx in (7, 13, 18, 24):
        put(img, rx, 21, brass[5] if rx < 20 else brass[4])
        put(img, rx, 22, brass[1] if rx < 20 else brass[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-sawblade-cradle": draw_sawblade_cradle(),
        "fa-riveted-barrow-wheel": draw_riveted_barrow_wheel(),
        "fa-copper-coal-hod": draw_copper_coal_hod(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()