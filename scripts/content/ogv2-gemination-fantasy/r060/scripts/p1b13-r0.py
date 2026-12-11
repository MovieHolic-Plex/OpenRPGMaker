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


def composite_outlined_layer(img, layer, outline_col):
    w, h = img.size
    for (x, y) in layer:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in layer:
                img.putpixel((nx, ny), outline_col)
    for (x, y), col in layer.items():
        if 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x},{y})")


def draw_fireside_chestnut_pan():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    pavement = PAL["pavement"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    kuro = PAL["kuro"]
    cha = PAL["cha"]

    # 1. Soft two-tone opaque contact shadow beneath stand and tilted pan
    for y in range(25, 31):
        for x in range(3, 23):
            d_main = ((x - 12.2) / 8.8) ** 2 + ((y - 27.8) / 2.2) ** 2
            d_left = ((x - 5.6) / 3.0) ** 2 + ((y - 28.8) / 1.3) ** 2
            d_right = ((x - 18.8) / 3.0) ** 2 + ((y - 28.8) / 1.3) ** 2
            d = min(d_main, d_left, d_right)
            if d <= 0.50:
                put_px(img, x, y, ink[0])
            elif d <= 1.0:
                put_px(img, x, y, pavement[0])

    # 2. Low forked stand: rear support, splayed front legs, and lower fork yoke
    stand_base = {}
    # Rear center foot peeking behind hub
    for rx, ry in ((12, 26), (13, 26), (12, 27)):
        stand_base[(rx, ry)] = steel[1]

    # Left splayed leg
    left_leg = [
        (10, 24, steel[3]), (10, 25, steel[2]),
        (8, 25, steel[4]), (9, 25, steel[3]), (9, 26, steel[2]),
        (7, 26, steel[4]), (8, 26, steel[3]), (7, 27, steel[2]),
        (5, 27, steel[4]), (6, 27, steel[3]), (5, 28, steel[3]), (6, 28, steel[2]),
    ]
    for lx, ly, col in left_leg:
        stand_base[(lx, ly)] = col

    # Right splayed leg
    right_leg = [
        (14, 24, steel[2]), (14, 25, steel[1]),
        (15, 25, steel[3]), (16, 25, steel[2]), (15, 26, steel[1]),
        (16, 26, steel[3]), (17, 26, steel[2]), (17, 27, steel[1]),
        (18, 27, steel[3]), (19, 27, steel[2]), (18, 28, steel[2]), (19, 28, steel[1]),
    ]
    for rx, ry, col in right_leg:
        stand_base[(rx, ry)] = col

    # Central collar hub & lower U-fork yoke cradling pan underside
    for hx in range(11, 14):
        stand_base[(hx, 23)] = steel[3]
        stand_base[(hx, 24)] = steel[4] if hx == 11 else (steel[3] if hx == 12 else steel[2])
        stand_base[(hx, 25)] = steel[2] if hx <= 12 else steel[1]

    yoke_pts = [
        (8, 23, steel[4]), (9, 23, steel[3]), (10, 23, steel[3]), (9, 24, steel[2]), (10, 24, steel[2]),
        (6, 22, steel[4]), (7, 22, steel[3]), (7, 23, steel[2]), (8, 24, steel[1]),
        (4, 21, steel[4]), (5, 21, steel[3]), (5, 22, steel[2]), (6, 23, steel[1]),
        (14, 23, steel[3]), (15, 23, steel[2]), (16, 23, steel[2]), (14, 24, steel[1]), (15, 24, steel[1]),
        (17, 22, steel[3]), (18, 22, steel[2]), (17, 23, steel[1]),
        (19, 21, steel[3]), (20, 21, steel[2]), (19, 22, steel[1]),
    ]
    for yx, yy, col in yoke_pts:
        stand_base[(yx, yy)] = col

    composite_outlined_layer(img, stand_base, steel[0])

    # 3. Broad wooden handle projecting to the right side (3/4 top + front thickness)
    handle = {}
    for x in range(21, 30):
        cy = 12.2 - 0.22 * (x - 21)
        if x <= 22:
            y_top = int(round(cy - 1.5))
            y_bot = int(round(cy + 1.6))
        elif x <= 28:
            y_top = int(round(cy - 2.3))
            y_bot = int(round(cy + 2.3))
        else:
            y_top = int(round(cy - 1.6))
            y_bot = int(round(cy + 1.6))

        span = max(1, y_bot - y_top)
        for y in range(y_top, y_bot + 1):
            dy = y - y_top
            if dy == 0:
                handle[(x, y)] = wood[6] if 24 <= x <= 27 else wood[5]
            elif dy == 1:
                handle[(x, y)] = wood[3] if 24 <= x <= 26 else wood[4]
            elif dy <= span - 2:
                handle[(x, y)] = wood[5] if x <= 25 else wood[4]
            elif dy == span - 1:
                handle[(x, y)] = wood[2]
            else:
                handle[(x, y)] = wood[1]

    # Small recessed hanging hole near the end of the broad handle
    handle[(28, 10)] = wood[0]
    handle[(28, 11)] = wood[2]
    composite_outlined_layer(img, handle, wood[0])

    # Iron socket collar attaching handle to pan
    collar = {}
    for x in range(19, 23):
        for y in range(11, 15):
            if y == 11:
                collar[(x, y)] = kuro[4]
            elif y == 12:
                collar[(x, y)] = kuro[3]
            elif y == 13:
                collar[(x, y)] = kuro[2]
            else:
                collar[(x, y)] = kuro[1]
    collar[(21, 12)] = kuro[6]  # metallic rivet glint
    composite_outlined_layer(img, collar, kuro[0])

    # 4. Round black roasting pan resting at a forward tilt
    pan = {}
    cx_pan, cy_rim = 12.0, 12.4
    rx_rim, ry_rim = 8.4, 6.7
    for y in range(5, 23):
        for x in range(3, 21):
            d_rim = ((x - cx_pan) / rx_rim) ** 2 + ((y - cy_rim) / ry_rim) ** 2
            d_belly = ((x - cx_pan) / 8.0) ** 2 + ((y - 14.8) / 6.7) ** 2
            if d_rim <= 1.0 or (y >= 13 and d_belly <= 1.0):
                d_inner = ((x - cx_pan) / 7.1) ** 2 + ((y - 12.7) / 5.4) ** 2
                if d_rim > 1.0:
                    # Front exterior curved bowl wall
                    if x <= 8:
                        pan[(x, y)] = kuro[3] if y <= 19 else kuro[2]
                    elif x <= 14:
                        pan[(x, y)] = kuro[2] if y <= 19 else kuro[1]
                    else:
                        pan[(x, y)] = kuro[1]
                elif d_inner > 1.0:
                    # Metallic rim & near lip
                    if y <= 11 and x <= 13:
                        if 7 <= x <= 9 and y <= 7:
                            pan[(x, y)] = kuro[6]
                        else:
                            pan[(x, y)] = kuro[5]
                    elif y >= 17:
                        pan[(x, y)] = kuro[4] if x <= 13 else kuro[3]
                    else:
                        pan[(x, y)] = kuro[4] if x <= 15 else kuro[3]
                else:
                    # Concave blackened iron interior
                    if y <= 9 and x <= 12:
                        pan[(x, y)] = kuro[0] if y <= 8 else kuro[1]
                    elif x >= 15 and 9 <= y <= 14:
                        pan[(x, y)] = kuro[3]
                    elif x <= 8 and y <= 13:
                        pan[(x, y)] = kuro[1]
                    else:
                        pan[(x, y)] = kuro[2]

    # Traditional chestnut-roaster perforations visible in upper pan floor
    for hx, hy in ((9, 9), (12, 8), (15, 9), (11, 10), (14, 10), (17, 11)):
        pan[(hx, hy)] = kuro[0]
        if (hx + 1, hy) in pan:
            pan[(hx + 1, hy)] = kuro[3]

    composite_outlined_layer(img, pan, kuro[0])

    # 5. Glossy chestnuts heaped at the near lip
    # Warm dark bed under the heap inside the lower pan bowl
    for y in range(11, 19):
        for x in range(6, 19):
            if ((x - 12.0) / 6.0) ** 2 + ((y - 14.8) / 3.5) ** 2 <= 1.0:
                put_px(img, x, y, cha[0])

    chestnuts = [
        # Back tier inside tilted bowl
        (8.8, 12.6, 2.0, 1.7),
        (12.2, 11.9, 2.1, 1.7),
        (15.4, 12.7, 2.0, 1.7),
        # Middle heaped tier
        (7.3, 14.8, 2.1, 1.8),
        (10.6, 14.2, 2.2, 1.8),
        (13.9, 14.3, 2.2, 1.8),
        (16.8, 15.0, 2.0, 1.7),
        # Front row heaped right against the near lip
        (9.0, 16.5, 2.2, 1.8),
        (12.3, 16.7, 2.3, 1.8),
        (15.5, 16.4, 2.1, 1.8),
    ]

    for idx, (nx, ny, rx, ry) in enumerate(chestnuts):
        x0, x1 = int(math.floor(nx - rx - 1)), int(math.ceil(nx + rx + 1))
        y0, y1 = int(math.floor(ny - ry - 1)), int(math.ceil(ny + ry + 1))
        nut_px = {}
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d = ((x - nx) / rx) ** 2 + ((y - ny) / ry) ** 2
                if d <= 1.0:
                    dx = (x - nx) / rx
                    dy = (y - ny) / ry
                    lit = -0.65 * dx - 0.75 * dy
                    if lit > 0.40:
                        nut_px[(x, y)] = cha[5]
                    elif lit > 0.0:
                        nut_px[(x, y)] = cha[4]
                    elif lit > -0.42:
                        nut_px[(x, y)] = cha[3]
                    else:
                        nut_px[(x, y)] = cha[2]

        # Outline/crevice around individual chestnut so each nut reads distinctly
        for (x, y) in nut_px:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                px, py = x + ox, y + oy
                if (px, py) not in nut_px and py <= 18:
                    put_px(img, px, py, cha[0])
        for (x, y), col in nut_px.items():
            put_px(img, x, y, col)

        # Pale roasted hilum accent on select front chestnuts & crisp glossy pinpoint
        if idx in (4, 7, 8, 9):
            put_px(img, int(round(nx + 0.4)), int(round(ny + 0.8)), cha[6])
        put_px(img, int(round(nx - 0.6)), int(round(ny - 0.6)), cha[7])

    # Crisp near-lip rim of the black pan holding the front chestnuts in place
    for x in range(7, 18):
        lip_y = 19 if 8 <= x <= 16 else 18
        put_px(img, x, lip_y, kuro[4] if x <= 13 else kuro[3])

    # 6. Foreground upward fork prongs of the stand cradling the pan's sides
    prongs_fg = {}
    left_prong = [
        (3, 14, steel[5]), (2, 15, steel[5]), (3, 15, steel[4]),
        (2, 16, steel[5]), (3, 16, steel[3]),
        (2, 17, steel[4]), (3, 17, steel[3]),
        (2, 18, steel[4]), (3, 18, steel[2]),
        (3, 19, steel[4]), (4, 19, steel[2]),
        (3, 20, steel[4]), (4, 20, steel[3]),
    ]
    right_prong = [
        (21, 15, steel[4]), (21, 16, steel[4]), (22, 16, steel[2]),
        (21, 17, steel[3]), (22, 17, steel[2]),
        (21, 18, steel[3]), (22, 18, steel[1]),
        (20, 19, steel[3]), (21, 19, steel[2]),
        (20, 20, steel[3]), (21, 20, steel[2]),
    ]
    for px, py, col in left_prong + right_prong:
        prongs_fg[(px, py)] = col

    composite_outlined_layer(img, prongs_fg, steel[0])
    # Smooth weld junction between foreground fork arms and lower fork yoke
    put_px(img, 4, 21, steel[4])
    put_px(img, 5, 21, steel[3])
    put_px(img, 20, 21, steel[3])
    put_px(img, 19, 21, steel[3])

    return img


def draw_pastie_crimp_bench():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    pavement = PAL["pavement"]
    darkwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]

    # 1. Opaque two-tone ground contact shadow beneath the two trestles and bench
    for y in range(27, 31):
        for x in range(5, 43):
            dl = ((x - 13.0) / 6.8) ** 2 + ((y - 28.9) / 1.6) ** 2
            dr = ((x - 34.0) / 6.8) ** 2 + ((y - 28.9) / 1.6) ** 2
            dc = ((x - 23.5) / 13.0) ** 2 + ((y - 28.6) / 1.2) ** 2
            d = min(dl, dr)
            if d <= 0.48:
                put_px(img, x, y, ink[0])
            elif d <= 1.0 or dc <= 0.85:
                put_px(img, x, y, pavement[0])

    # 2. Recessed dark oak support rail & two dark oak A-frame trestles beneath straight front
    apron = {}
    for x in range(8, 40):
        apron[(x, 20)] = darkwood[1]
        if 10 <= x <= 37:
            apron[(x, 21)] = darkwood[2] if x <= 23 else darkwood[1]
    composite_outlined_layer(img, apron, darkwood[0])

    # Rear recessed third legs of each trestle for 3/4 depth
    rear_legs = {}
    for tx in (13, 34):
        for y in range(21, 27):
            rx = tx + 1 + (y - 21) // 3
            rear_legs[(rx, y)] = darkwood[2]
            rear_legs[(rx + 1, y)] = darkwood[1]
    composite_outlined_layer(img, rear_legs, darkwood[0])

    # Foreground splayed A-frame trestles with horizontal pegged stretchers
    trestles = {}
    for tx in (13, 34):
        # Top bearer saddle block
        for x in range(tx - 4, tx + 5):
            trestles[(x, 20)] = darkwood[3] if x <= tx else darkwood[2]
            trestles[(x, 21)] = darkwood[4] if x < tx - 1 else (darkwood[3] if x <= tx + 1 else darkwood[2])

        # Splayed left and right oak legs
        for y in range(21, 29):
            shift = (y - 21) * 0.36
            lx0 = int(round(tx - 2.6 - shift))
            lx1 = int(round(tx - 1.0 - shift))
            for idx, x in enumerate(range(lx0, lx1 + 1)):
                if idx == 0:
                    trestles[(x, y)] = darkwood[5] if 22 <= y <= 24 else darkwood[4]
                else:
                    trestles[(x, y)] = darkwood[3] if y <= 26 else darkwood[2]

            rx0 = int(round(tx + 1.0 + shift))
            rx1 = int(round(tx + 2.6 + shift))
            for idx, x in enumerate(range(rx0, rx1 + 1)):
                if idx == 0:
                    trestles[(x, y)] = darkwood[3] if y <= 26 else darkwood[2]
                else:
                    trestles[(x, y)] = darkwood[2] if y <= 24 else darkwood[1]

        # Horizontal tie crossbar / stretcher
        for x in range(tx - 3, tx + 4):
            trestles[(x, 25)] = darkwood[4] if x <= tx else darkwood[3]
            trestles[(x, 26)] = darkwood[2] if x <= tx else darkwood[1]

        # Bright oak mortise tenon pegs
        trestles[(tx - 3, 25)] = darkwood[5]
        trestles[(tx + 3, 25)] = darkwood[5]

    composite_outlined_layer(img, trestles, darkwood[0])

    # 3. Stuffed ochre half-moon cushion with chunky crimped pasty edge & straight front
    cushion = {}

    # 11 overlapping chunky rope-crimps sweeping around the half-moon arc
    num_crimps = 11
    for k in range(num_crimps):
        theta = 1.01 * math.pi - k * (1.02 * math.pi / (num_crimps - 1))
        lx = 23.5 + 18.2 * math.cos(theta)
        ly = 15.3 - 10.5 * math.sin(theta)
        ang = -(theta - 0.5 * math.pi) * 0.72 - 0.32
        ca, sa = math.cos(ang), math.sin(ang)

        for y in range(3, 20):
            for x in range(3, 45):
                dx = x - lx
                dy = y - ly
                ux = dx * ca - dy * sa
                uy = dx * sa + dy * ca
                d = (ux / 2.95) ** 2 + (uy / 2.40) ** 2

                # Corner crimps extend down cleanly to meet the straight front thickness
                in_corner_pad = (k in (0, num_crimps - 1)) and (abs(dx) <= 2.4) and (ly <= y <= 18.8)
                if d <= 1.0 or in_corner_pad:
                    if (x, y) in cushion and d >= 0.58 and not in_corner_pad:
                        # Deep overlapping pastry pinch-fold between adjacent crimps
                        cushion[(x, y)] = yellow[0] if d >= 0.85 else orange[1]
                    else:
                        lit = -0.23 * dx - 0.34 * dy + (0.22 if k <= 6 else -0.06)
                        if in_corner_pad and y >= 17:
                            cushion[(x, y)] = yellow[2] if y == 17 else (orange[2] if y == 18 else yellow[1])
                        elif lit > 0.52:
                            cushion[(x, y)] = yellow[5]
                        elif lit > 0.16:
                            cushion[(x, y)] = yellow[4]
                        elif lit > -0.18:
                            cushion[(x, y)] = yellow[3]
                        elif lit > -0.45:
                            cushion[(x, y)] = yellow[2]
                        else:
                            cushion[(x, y)] = orange[2]

    # Plump stuffed half-moon top plane nestled inside the crimped border
    for y in range(6, 16):
        for x in range(6, 42):
            d_dome = ((x - 23.5) / 15.6) ** 2 + ((y - 15.2) / 8.5) ** 2
            if d_dome <= 1.0:
                if d_dome >= 0.82 and y <= 14:
                    # Tucked crust seam where plump cushion meets chunky crimp rim
                    if x <= 24:
                        cushion[(x, y)] = yellow[1] if d_dome >= 0.91 else orange[2]
                    else:
                        cushion[(x, y)] = orange[2] if d_dome >= 0.90 else yellow[2]
                else:
                    dl = math.hypot((x - 17.5) / 9.4, (y - 9.8) / 4.5)
                    if dl < 0.36:
                        cushion[(x, y)] = yellow[5]
                    elif dl < 0.95:
                        cushion[(x, y)] = yellow[4]
                    elif dl < 1.65:
                        cushion[(x, y)] = yellow[3]
                    else:
                        cushion[(x, y)] = yellow[2]

    # Straight stuffed front face of the cushion (y = 15..19, bottom outline at y = 20)
    for x in range(6, 42):
        # y=15: crisp straight front brow roll
        if 11 <= x <= 19:
            cushion[(x, 15)] = yellow[5]
        elif x <= 29:
            cushion[(x, 15)] = yellow[4]
        else:
            cushion[(x, 15)] = yellow[3]

        # y=16..19: rounded vertical front depth
        cushion[(x, 16)] = yellow[3] if x <= 30 else yellow[2]
        cushion[(x, 17)] = yellow[2] if x <= 25 else (orange[2] if x <= 36 else yellow[1])
        cushion[(x, 18)] = orange[2] if x <= 21 else (yellow[1] if x <= 35 else orange[1])
        cushion[(x, 19)] = yellow[1] if x <= 27 else orange[1]

    # Subtle stuffed upholstery tension pleats along the straight front
    for px in (12, 20, 28, 35):
        cushion[(px, 16)] = yellow[2] if px <= 28 else orange[2]
        cushion[(px, 17)] = orange[2] if px <= 28 else yellow[1]
        cushion[(px, 18)] = yellow[1] if px <= 28 else orange[1]
        cushion[(px - 1, 16)] = yellow[4] if px <= 28 else yellow[3]

    # Traditional baked-pasty diagonal vent slits / tufted cushion stitches on top dome
    for sx, sy in ((16, 10), (23, 9), (30, 10)):
        cushion[(sx, sy)] = orange[1]
        cushion[(sx + 1, sy + 1)] = orange[1]
        cushion[(sx, sy + 1)] = yellow[1]
        cushion[(sx - 1, sy)] = yellow[5] if sx <= 23 else yellow[4]

    composite_outlined_layer(img, cushion, yellow[0])
    return img


def pewter_cyl_shade(ibushi, nx, boost=0):
    if -0.65 <= nx <= -0.22:
        idx = 5
    elif nx < -0.65:
        idx = 4
    elif nx <= 0.16:
        idx = 4
    elif nx <= 0.50:
        idx = 3
    elif nx <= 0.80:
        idx = 2
    else:
        idx = 1
    idx = max(1, min(7, idx + boost))
    return ibushi[idx]


def draw_pewter_jug_pyramid():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    pavement = PAL["pavement"]
    wood = PAL["wood"]
    ibushi = PAL["ibushi"]

    # 1. Soft two-tone opaque ground shadow beneath the low wooden board
    for x in range(4, 28):
        put_px(img, x, 30, pavement[0])
    for x in range(2, 30):
        put_px(img, x, 29, ink[0] if 4 <= x <= 27 else pavement[0])

    # 2. Low wooden board in 3/4 top-down view (top plane y=22..25, front thickness y=26..27, low feet y=28)
    board = {}
    row_spans = {
        22: (5, 26),
        23: (4, 27),
        24: (3, 28),
        25: (3, 28),
        26: (3, 28),
        27: (3, 28),
    }
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            if y <= 24:
                board[(x, y)] = wood[5] if x <= 14 else wood[4]
            elif y == 25:
                board[(x, y)] = wood[6] if x <= 11 else (wood[5] if x <= 21 else wood[4])
            elif y == 26:
                board[(x, y)] = wood[3] if x <= 16 else wood[2]
            else:
                board[(x, y)] = wood[2] if x <= 13 else wood[1]

    # Wood grain lines & contact shadows cast by the two lower jugs onto the board top
    for gx in range(7, 13):
        board[(gx, 22)] = wood[3]
    for gx in range(19, 25):
        board[(gx, 23)] = wood[3]
    for sx in range(7, 25):
        board[(sx, 24)] = wood[2] if sx in (7, 24) else wood[1]
        if 8 <= sx <= 23:
            board[(sx, 25)] = wood[3] if sx <= 15 else wood[2]

    # Two low cleat feet under the board ends
    for fx in (5, 6, 7, 24, 25, 26):
        board[(fx, 28)] = wood[2] if fx <= 15 else wood[1]

    composite_outlined_layer(img, board, wood[0])

    # 3. Bottom-left squat pewter jug + clear left handle loop (open 2x3 hole at x=4..5, y=18..20)
    left_jug = {}
    left_profile = {
        14: (8, 13, 0),
        15: (7, 14, 0),
        16: (8, 13, 1),
        17: (7, 14, 1),
        18: (7, 15, 0),
        19: (7, 15, 0),
        20: (7, 15, 1),   # horizontal turned-pewter belly band
        21: (7, 15, -1),
        22: (7, 15, 0),
        23: (7, 14, 0),
        24: (7, 14, 1),   # flared pewter foot ring
    }
    for y, (x0, x1, boost) in left_profile.items():
        cx = 0.5 * (x0 + x1)
        hw = max(1.0, 0.5 * (x1 - x0))
        for x in range(x0, x1 + 1):
            nx = (x - cx) / hw
            if y == 14:
                left_jug[(x, y)] = ibushi[4] if x <= 10 else ibushi[3]
            elif y == 15:
                if x == x0:
                    left_jug[(x, y)] = ibushi[5]
                elif x == x1:
                    left_jug[(x, y)] = ibushi[3]
                else:
                    # Dark hollow mouth interior in 3/4 view
                    left_jug[(x, y)] = ibushi[0] if x <= 11 else ibushi[1]
            elif y == 16:
                # Front mouth lip + short neck
                left_jug[(x, y)] = ibushi[6] if x <= 9 else (ibushi[5] if x <= 11 else ibushi[3])
            else:
                left_jug[(x, y)] = pewter_cyl_shade(ibushi, nx, boost)

    # Specular glint on top-left shoulder
    left_jug[(8, 17)] = ibushi[7]
    left_jug[(9, 18)] = ibushi[7]

    # Left handle strap forming an unmistakable open 2x3 loop at x=4..5, y=18..20
    for hx, col in ((3, ibushi[6]), (4, ibushi[6]), (5, ibushi[5]), (6, ibushi[4]), (7, ibushi[4])):
        left_jug[(hx, 16)] = col
    for hy, col in ((17, ibushi[6]), (18, ibushi[5]), (19, ibushi[4]), (20, ibushi[4]), (21, ibushi[3])):
        left_jug[(2, hy)] = col
    for hx, col in ((3, ibushi[3]), (4, ibushi[2]), (5, ibushi[2]), (6, ibushi[2])):
        left_jug[(hx, 22)] = col

    composite_outlined_layer(img, left_jug, ibushi[0])

    # 4. Bottom-right squat pewter jug + clear opposite right handle loop (open 2x3 hole at x=26..27, y=18..20)
    right_jug = {}
    right_profile = {
        14: (18, 23, 0),
        15: (17, 24, 0),
        16: (18, 23, 1),
        17: (17, 24, 1),
        18: (17, 24, 0),
        19: (17, 24, 0),
        20: (17, 24, 1),  # horizontal turned-pewter belly band
        21: (17, 24, -1),
        22: (17, 24, 0),
        23: (17, 24, 0),
        24: (17, 24, 1),  # flared pewter foot ring
    }
    for y, (x0, x1, boost) in right_profile.items():
        cx = 0.5 * (x0 + x1)
        hw = max(1.0, 0.5 * (x1 - x0))
        for x in range(x0, x1 + 1):
            nx = (x - cx) / hw
            if y == 14:
                right_jug[(x, y)] = ibushi[4] if x <= 20 else ibushi[3]
            elif y == 15:
                if x == x0:
                    right_jug[(x, y)] = ibushi[5]
                elif x == x1:
                    right_jug[(x, y)] = ibushi[2]
                else:
                    right_jug[(x, y)] = ibushi[0] if x <= 21 else ibushi[1]
            elif y == 16:
                right_jug[(x, y)] = ibushi[6] if x <= 19 else (ibushi[5] if x <= 21 else ibushi[3])
            else:
                right_jug[(x, y)] = pewter_cyl_shade(ibushi, nx, boost)

    right_jug[(18, 17)] = ibushi[7]
    right_jug[(19, 18)] = ibushi[6]

    # Right handle strap forming an unmistakable open 2x3 loop at x=26..27, y=18..20
    for hx, col in ((24, ibushi[4]), (25, ibushi[4]), (26, ibushi[5]), (27, ibushi[5]), (28, ibushi[4])):
        right_jug[(hx, 16)] = col
    for hy, col in ((17, ibushi[4]), (18, ibushi[3]), (19, ibushi[3]), (20, ibushi[2]), (21, ibushi[1])):
        right_jug[(29, hy)] = col
    for hx, col in ((25, ibushi[2]), (26, ibushi[2]), (27, ibushi[1]), (28, ibushi[1])):
        right_jug[(hx, 22)] = col

    composite_outlined_layer(img, right_jug, ibushi[0])

    # Contact occlusion on lower jug rims right below the top jug
    for sx in (12, 13):
        put_px(img, sx, 16, ibushi[2])
    for sx in (18, 19):
        put_px(img, sx, 16, ibushi[2])

    # 5. Top inverted squat pewter jug balanced atop the two lower jugs
    # Upside-down geometry: upturned flat solid base disk at top (y=3..5), fat squat belly high (y=6..9),
    # pinched narrow neck below (y=11..12), and flared mouth rim + front spout resting upside-down (y=13..14).
    top_jug = {}
    top_profile = {
        3: (13, 18, 0),
        4: (12, 19, 0),
        5: (13, 18, 1),
        6: (12, 19, 1),
        7: (11, 20, 0),
        8: (11, 20, 1),   # horizontal turned-pewter belly band high up
        9: (11, 20, 0),
        10: (12, 19, -1),
        11: (13, 18, -1), # narrow pinched inverted neck
        12: (13, 18, 0),
        13: (12, 19, 1),  # flared mouth collar resting upside-down on lower jugs
        14: (13, 18, 0),
    }
    for y, (x0, x1, boost) in top_profile.items():
        cx = 0.5 * (x0 + x1)
        hw = max(1.0, 0.5 * (x1 - x0))
        for x in range(x0, x1 + 1):
            nx = (x - cx) / hw
            if y == 3:
                # Back edge of upturned foot ring
                top_jug[(x, y)] = ibushi[6] if x <= 15 else ibushi[4]
            elif y == 4:
                # Upturned flat solid metal base disk inside foot ring (no dark opening!)
                if x == x0:
                    top_jug[(x, y)] = ibushi[6]
                elif x == x1:
                    top_jug[(x, y)] = ibushi[3]
                elif x == 15:
                    top_jug[(x, y)] = ibushi[3]  # subtle stamped pewter touchmark
                else:
                    top_jug[(x, y)] = ibushi[5] if x <= 16 else ibushi[4]
            elif y == 5:
                # Front bevel of upturned foot-ring base
                top_jug[(x, y)] = ibushi[6] if x <= 14 else (ibushi[5] if x <= 16 else ibushi[3])
            else:
                top_jug[(x, y)] = pewter_cyl_shade(ibushi, nx, boost)

    # Downward-pointing front pouring lip of the inverted mouth rim
    top_jug[(15, 14)] = ibushi[5]
    top_jug[(16, 14)] = ibushi[3]

    # Bright top-left specular gleam on upper inverted belly
    top_jug[(13, 6)] = ibushi[7]
    top_jug[(12, 7)] = ibushi[7]
    top_jug[(13, 7)] = ibushi[6]

    composite_outlined_layer(img, top_jug, ibushi[0])
    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fireside-chestnut-pan", (32, 32), draw_fireside_chestnut_pan()),
        ("fa-pastie-crimp-bench", (48, 32), draw_pastie_crimp_bench()),
        ("fa-pewter-jug-pyramid", (32, 32), draw_pewter_jug_pyramid()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()