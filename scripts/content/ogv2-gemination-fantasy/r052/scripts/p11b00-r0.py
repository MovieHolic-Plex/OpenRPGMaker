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
ALLOWED_RGBS = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_paddle_table():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    straw = PAL["straw"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow under the two crossed-leg trestles
    hline(img, 7, 17, 28, asphalt[2])
    hline(img, 24, 34, 28, asphalt[2])
    hline(img, 18, 23, 28, asphalt[2])

    hline(img, 5, 36, 29, asphalt[1])
    hline(img, 7, 17, 29, ink[0])
    hline(img, 24, 34, 29, ink[0])

    hline(img, 6, 17, 30, asphalt[1])
    hline(img, 23, 34, 30, asphalt[1])
    hline(img, 8, 15, 30, ink[0])
    hline(img, 25, 32, 30, ink[0])

    # 2. Recessed back X-legs (shifted +2 right, -2 up for 3/4 depth)
    for xc_back in (13, 30):
        for step in range(9):
            y = 18 + step
            xl = xc_back - 4 + step
            put(img, xl - 1, y, dwood[0])
            put(img, xl, y, dwood[1])
            put(img, xl + 1, y, dwood[2])
            put(img, xl + 2, y, dwood[0])

            xr = xc_back + 3 - step
            put(img, xr - 1, y, dwood[0])
            put(img, xr, y, dwood[3])
            put(img, xr + 1, y, dwood[1])
            put(img, xr + 2, y, dwood[0])
        hline(img, xc_back - 5, xc_back - 4, 27, dwood[0])
        hline(img, xc_back + 4, xc_back + 5, 27, dwood[0])

    # 3. Transverse trestle top bearer bars (visible under handle gaps & front overhang)
    for bx in (11, 28):
        vline(img, bx - 1, 5, 19, wood[0])
        vline(img, bx, 5, 19, wood[3])
        vline(img, bx + 1, 5, 19, wood[2])
        vline(img, bx + 2, 5, 19, wood[0])

    # 4. Longitudinal stretcher bar connecting left and right X-trestles
    hline(img, 11, 28, 22, wood[0])
    hline(img, 11, 28, 23, wood[4])
    hline(img, 12, 14, 23, wood[2])
    hline(img, 25, 27, 23, wood[2])
    hline(img, 11, 28, 24, wood[0])

    # 5. Front crossed wooden legs (two squat X-trestles at x=11 and x=28)
    for xc in (11, 28):
        # '\' strut (behind '/' strut)
        for step in range(10):
            y = 19 + step
            xl = xc - 4 + min(step, 8)
            put(img, xl - 1, y, wood[0])
            put(img, xl, y, wood[2])
            put(img, xl + 1, y, wood[4])
            put(img, xl + 2, y, wood[0])
        hline(img, xc + 4, xc + 5, 29, wood[0])

        # '/' strut (crossing in front, catching top-left light)
        for step in range(10):
            y = 19 + step
            xr = xc + 3 - min(step, 8)
            hi = wood[6] if step in (1, 2, 3) else wood[5]
            put(img, xr - 1, y, wood[0])
            put(img, xr, y, hi)
            put(img, xr + 1, y, wood[3])
            put(img, xr + 2, y, wood[0])
        hline(img, xc - 5, xc - 4, 29, wood[0])

        # Protruding bearer beam end right above the X-frame
        y_cap = 19 if xc == 11 else 18
        put(img, xc - 1, y_cap, wood[0])
        put(img, xc, y_cap, wood[5])
        put(img, xc + 1, y_cap, wood[3])
        put(img, xc + 2, y_cap, wood[0])
        hline(img, xc, xc + 1, y_cap + 1, wood[0])

        # Rope lashing at the X-pivot intersection
        put(img, xc - 1, 22, straw[4])
        put(img, xc, 22, straw[5])
        put(img, xc + 1, 22, straw[2])
        put(img, xc - 1, 23, straw[3])
        put(img, xc, 23, straw[4])
        put(img, xc + 1, 23, straw[1])

    # 6. Tabletop: four flat ash canoe paddles laid side by side (left-to-right)
    # Centers at y = 4, 8, 12, 16; blades x=2..26, throats x=25..28, handles x=28..45
    centers = [4, 8, 12, 16]

    for idx, yc in enumerate(centers):
        # Left rounded canoe blade tip (x = 2..4), creating scalloped 4-tip end
        put(img, 2, yc, cedar[0])
        put(img, 3, yc - 1, cedar[0])
        put(img, 3, yc, cedar[6])
        put(img, 3, yc + 1, cedar[0])

        put(img, 4, yc - 1, cedar[6])
        put(img, 4, yc, cedar[5])
        put(img, 4, yc + 1, cedar[4])
        if idx == 0:
            put(img, 4, yc - 2, cedar[0])
        if idx == 3:
            put(img, 4, yc + 2, cedar[3])
            put(img, 4, yc + 3, cedar[0])

        # Main broad ash paddle blade (x = 5..24)
        for x in range(5, 25):
            # Top bevel of blade
            top_col = cedar[6] if x < 18 else cedar[5]
            if (x + idx * 3) % 7 == 0:
                top_col = cream[5] if x < 15 else cedar[6]
            put(img, x, yc - 1, top_col)

            # Center spine ridge (tapered paddle rib running from throat into blade)
            if 13 <= x <= 24:
                spine_col = cream[5] if x < 19 and idx < 2 else cedar[6]
            else:
                spine_col = cedar[5] if (x + idx) % 5 != 0 else cedar[6]
            put(img, x, yc, spine_col)

            # Lower half of blade (subtle shadow below central spine ridge)
            if 15 <= x <= 24:
                bot_col = cedar[3] if x > 20 else cedar[4]
            else:
                bot_col = cedar[4] if (x + idx * 2) % 6 != 0 else cedar[5]
            put(img, x, yc + 1, bot_col)

        # Back contour swell on backmost paddle blade (idx == 0)
        if idx == 0:
            for x in range(5, 25):
                if 8 <= x <= 21:
                    put(img, x, 1, cedar[0])
                    put(img, x, 2, cream[5] if x < 16 else cedar[6])
                else:
                    put(img, x, 2, cedar[0])

        # Front contour swell & 3D blade edge thickness on frontmost blade (idx == 3)
        if idx == 3:
            for x in range(5, 25):
                if 8 <= x <= 21:
                    put(img, x, 18, cedar[4])
                    put(img, x, 19, cedar[3] if x < 16 else cedar[2])
                    put(img, x, 20, cedar[0])
                else:
                    put(img, x, 18, cedar[3] if x < 15 else cedar[2])
                    put(img, x, 19, cedar[0])

        # Seam lines separating adjacent blades (y = 6, 10, 14)
        if idx < 3:
            y_seam = yc + 2
            put(img, 4, y_seam, cedar[0])
            put(img, 5, y_seam, cedar[0])
            for x in range(6, 24):
                put(img, x, y_seam, cedar[1])
            put(img, 24, y_seam, cedar[0])

        # Blade shoulder tapering into narrow throat/neck (x = 25..27)
        # x = 25
        if idx == 0:
            put(img, 25, yc - 2, cedar[0])
        put(img, 25, yc - 1, cedar[5])
        put(img, 25, yc, cedar[6])
        put(img, 25, yc + 1, cedar[3])
        if idx < 3:
            put(img, 25, yc + 2, cedar[0])
        else:
            put(img, 25, 18, cedar[2])
            put(img, 25, 19, cedar[0])

        # x = 26 (narrows to 2px wood)
        put(img, 26, yc - 1, cedar[0])
        put(img, 26, yc, cedar[6])
        put(img, 26, yc + 1, cedar[4])
        put(img, 26, yc + 2, cedar[0] if idx < 3 else cedar[2])
        if idx == 3:
            put(img, 26, 19, cedar[0])

        # Long separated paddle handles sticking out the right end (x = 27..43)
        for x in range(27, 44):
            put(img, x, yc - 1, cedar[0])
            if x < 34:
                shaft_col = cedar[6]
            elif x < 41:
                shaft_col = cedar[5]
            else:
                shaft_col = cedar[4]
            put(img, x, yc, shaft_col)
            if idx < 3:
                put(img, x, yc + 1, cedar[0])
            else:
                # Frontmost shaft shows 1px shaded front face for 3D thickness
                put(img, x, yc + 1, cedar[2])
                put(img, x, yc + 2, cedar[0])

        # Perpendicular T-grips at the end of each paddle handle (x = 44..45)
        put(img, 44, yc - 2, cedar[0])
        put(img, 44, yc - 1, cedar[6])
        put(img, 44, yc, cedar[5])
        put(img, 44, yc + 1, cedar[3])
        put(img, 44, yc + 2, cedar[0])
        if idx == 3:
            put(img, 43, 18, cedar[0])

        put(img, 45, yc - 1, cedar[0])
        put(img, 45, yc, cedar[0])
        put(img, 45, yc + 1, cedar[0])

    return img


def draw_crosscut_log_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow beneath the upright log stool
    for y in range(23, 31):
        for x in range(2, 30):
            d = ((x - 16.3) / 12.8) ** 2 + ((y - 26.8) / 3.4) ** 2
            if d <= 0.62:
                put(img, x, y, ink[0])
            elif d <= 0.85:
                put(img, x, y, asphalt[1])
            elif d <= 1.0:
                put(img, x, y, asphalt[2])

    # Hand-tuned smooth pixel-art bottom curve for x = 4..27
    def y_bot_for(x):
        if x in (4, 27):
            return 24
        if x in (5, 26):
            return 25
        if x in (6, 7, 24, 25):
            return 26
        if x in (8, 9, 10, 21, 22, 23):
            return 27
        return 28

    # 2. Upright cylindrical bark trunk (x = 4..27, y = 7..y_bot)
    for x in range(4, 28):
        yb = y_bot_for(x)
        for y in range(8, yb + 1):
            if x == 4:
                col = wood[0]
            elif x == 27:
                col = dwood[0]
            elif y == yb:
                col = wood[0] if x <= 16 else dwood[0]
            else:
                if x == 5:
                    col = wood[2]
                elif x == 6:
                    col = wood[3]
                elif 7 <= x <= 11:
                    col = wood[5] if y < 22 else wood[4]
                elif 12 <= x <= 16:
                    col = wood[4] if y < 22 else wood[3]
                elif 17 <= x <= 20:
                    col = wood[3] if y < 21 else wood[2]
                elif 21 <= x <= 24:
                    col = wood[2] if y < 20 else wood[1]
                else:
                    col = wood[1]

                # Ground ambient occlusion along bottom 1px above outline
                if y == yb - 1:
                    if col == wood[5]:
                        col = wood[4]
                    elif col == wood[4]:
                        col = wood[3]
                    elif col == wood[3]:
                        col = wood[2]
                    elif col == wood[2]:
                        col = wood[1]
                    else:
                        col = wood[0]
            put(img, x, y, col)

    # 3. Sculpted vertical bark fissures & lit ridges for rugged bark texture
    # Fissure 1 (left highlight zone)
    for y in range(11, 24):
        fx = 7 if y < 17 or y > 21 else 6
        put(img, fx, y, wood[2])
        if 12 <= y <= 19:
            put(img, fx + 1, y, wood[6])
    put(img, 9, 14, wood[6])
    put(img, 9, 15, wood[6])
    put(img, 8, 20, wood[3])

    # Fissure 2 (left-center)
    for y in range(12, 27):
        fx = 11 if y < 18 or y > 23 else 12
        put(img, fx, y, wood[2] if y < 21 else wood[1])
        if 13 <= y <= 18:
            put(img, fx - 1, y, wood[6] if y < 16 else wood[5])
        if 14 <= y <= 21:
            put(img, fx + 1, y, wood[5] if y < 19 else wood[4])
    hline(img, 8, 10, 18, wood[3])

    # Fissure 3 (center front)
    for y in range(13, 27):
        fx = 15 if y < 18 or y > 24 else 16
        put(img, fx, y, wood[1])
        if 14 <= y <= 22:
            put(img, fx - 1, y, wood[4])
    hline(img, 13, 15, 22, wood[2])

    # Fissure 4 (right-center transition)
    for y in range(12, 27):
        fx = 19 if y < 17 or y > 22 else 18
        put(img, fx, y, wood[1] if y < 22 else wood[0])
        if 14 <= y <= 20:
            put(img, fx - 1, y, wood[3])

    # Fissure 5 (right shadow zone)
    for y in range(10, 25):
        fx = 24 if y < 15 or y > 21 else 23
        put(img, fx, y, wood[0])

    # 4. Small wedge notch sawn into the right side of the log (x = 19..27, y = 15..20)
    # Carve V-indentation out of right silhouette so the notch reads clearly at 1x
    put(img, 27, 15, (0, 0, 0, 0))
    for x in range(25, 28):
        put(img, x, 16, (0, 0, 0, 0))
    for x in range(24, 28):
        put(img, x, 17, (0, 0, 0, 0))
    put(img, 27, 18, (0, 0, 0, 0))

    # Upper bark cut edge & left bark cut boundary of the notch
    put(img, 20, 16, wood[0])
    put(img, 21, 15, wood[0])
    put(img, 22, 15, wood[0])
    put(img, 23, 15, wood[0])
    put(img, 24, 15, wood[0])
    put(img, 25, 15, wood[0])
    put(img, 26, 15, dwood[0])

    put(img, 19, 17, wood[0])
    put(img, 19, 18, wood[0])
    put(img, 19, 19, wood[0])

    # Upper slanted sawn wood plane (facing down-right, shaded fresh wood)
    put(img, 21, 16, cedar[3])
    put(img, 22, 16, cedar[3])
    put(img, 23, 16, cedar[2])
    put(img, 24, 16, cedar[0])

    put(img, 20, 17, cedar[3])
    put(img, 21, 17, cedar[2])
    put(img, 22, 17, cedar[2])
    put(img, 23, 17, cedar[0])

    # Inner kerf corner crease + bright upward-facing horizontal sawn shelf
    put(img, 20, 18, cedar[1])
    put(img, 21, 18, cedar[1])
    put(img, 22, 18, cedar[1])
    put(img, 23, 18, cedar[5])
    put(img, 24, 18, cedar[5])
    put(img, 25, 18, cedar[4])
    put(img, 26, 18, cedar[0])

    put(img, 20, 19, cedar[6])
    put(img, 21, 19, cedar[6])
    put(img, 22, 19, cedar[6])
    put(img, 23, 19, cedar[5])
    put(img, 24, 19, cedar[5])
    put(img, 25, 19, cedar[4])
    put(img, 26, 19, cedar[3])
    put(img, 27, 19, dwood[0])

    # Lower horizontal bark rim directly beneath the saw cut
    hline(img, 20, 23, 20, wood[0])
    hline(img, 24, 26, 20, dwood[0])

    # 5. Cut top cross-section plane (y = 3..12, x = 4..27) showing tree rings
    top_spans = {
        3: (11, 20),
        4: (8, 23),
        5: (6, 25),
        6: (5, 26),
        7: (4, 27),
        8: (4, 27),
        9: (5, 26),
        10: (6, 25),
        11: (8, 23),
        12: (11, 20),
    }
    wood_spans = {
        4: (11, 20),
        5: (8, 23),
        6: (7, 24),
        7: (6, 25),
        8: (6, 25),
        9: (7, 24),
        10: (8, 23),
        11: (11, 20),
    }

    # Outer bark collar surrounding the cut wood face
    for y, (x1, x2) in top_spans.items():
        for x in range(x1, x2 + 1):
            if y == 3:
                col = wood[0]
            elif y == 12:
                col = wood[2] if x < 15 else (wood[1] if x < 18 else wood[0])
            elif x == x1:
                col = wood[0]
            elif x == x2:
                col = dwood[0] if y >= 8 else wood[0]
            else:
                if y >= 9:
                    col = wood[3] if x < 13 else (wood[2] if x < 19 else wood[1])
                else:
                    col = wood[2] if x < 16 else wood[1]
            put(img, x, y, col)

    # Freshly sawn wood face (sapwood + heartwood + top-left directional light)
    for y, (wx1, wx2) in wood_spans.items():
        for x in range(wx1, wx2 + 1):
            r = math.sqrt(((x - 15.5) / 10.0) ** 2 + ((y - 7.5) / 3.8) ** 2)
            lit = -(x - 15.5) / 11.0 - (y - 7.5) / 4.5
            if r > 0.76:
                # Pale outer sapwood
                if lit > 0.15:
                    col = cream[5]
                elif lit > -0.45:
                    col = cedar[6]
                else:
                    col = cedar[5]
            else:
                # Warmer inner heartwood
                if lit > 0.30:
                    col = cedar[6]
                elif lit > -0.35:
                    col = cedar[5]
                else:
                    col = cedar[4]
            put(img, x, y, col)

    # Hand-crafted concentric elliptical tree rings (clean 1px pixel-art ovals)
    outer_ring = (
        [(x, 5) for x in range(11, 21)]
        + [(9, 6), (10, 6), (21, 6), (22, 6)]
        + [(8, 7), (23, 7), (8, 8), (23, 8)]
        + [(9, 9), (10, 9), (21, 9), (22, 9)]
        + [(x, 10) for x in range(11, 21)]
    )
    for rx, ry in outer_ring:
        put(img, rx, ry, cedar[4] if (rx < 15 and ry <= 7) else cedar[3])

    inner_ring = (
        [(x, 6) for x in range(13, 19)]
        + [(12, 7), (19, 7), (12, 8), (19, 8)]
        + [(x, 9) for x in range(13, 19)]
    )
    for rx, ry in inner_ring:
        put(img, rx, ry, cedar[3] if (rx < 15 and ry == 6) else cedar[2])

    # Dark center pith + subtle radial heartwood check crack
    put(img, 15, 7, cedar[1])
    put(img, 16, 7, cedar[2])
    put(img, 15, 8, cedar[3])
    put(img, 16, 8, cedar[3])

    put(img, 17, 8, cedar[1])
    put(img, 18, 8, cedar[2])
    put(img, 19, 9, cedar[2])
    put(img, 20, 9, cedar[3])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-paddle-table", (48, 32), draw_paddle_table()),
        ("fa-camp-crosscut-log-seat", (32, 32), draw_crosscut_log_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()