import sys
import os
import math
import random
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
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(rx, 0.001)
            dy = (y - cy) / max(ry, 0.001)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def validate_image(img, name):
    if img.size != (32, 32):
        raise ValueError(f"{name}: wrong size {img.size}")
    if img.mode != "RGBA":
        raise ValueError(f"{name}: wrong mode {img.mode}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: bad alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: non-palette RGB {(r, g, b)} at ({x},{y})")


def draw_barrel_bath_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wd = PAL["wood"]       # 0..6
    cd = PAL["cedar"]      # 0..6 (slatted seat)
    cp = PAL["aka"]        # 0..7 (copper bands)
    sh = PAL["ink"]        # 0..2 (contact shadow)

    # Contact shadow at base
    fill_ellipse(img, 15.5, 28.5, 11.5, 2.8, sh[0])
    fill_ellipse(img, 15.5, 28.0, 10.5, 2.3, sh[1])

    # Stave column helper: barrel center x=15.5, width bulges slightly in middle
    def barrel_x_bounds(y):
        # y from 3 to 28
        # Slight fan out at rear top (y 3..13) and barrel bulge around y 18..22
        if y < 13:
            fan = (13 - y) * 0.22
            rx = 10.8 + fan * 0.6
        else:
            bulge = math.sin(((y - 12) / 16.0) * math.pi) * 1.3
            rx = 10.5 + bulge
        return int(round(15.5 - rx)), int(round(15.5 + rx))

    # Stave joint x positions
    stave_seams = {7, 10, 13, 16, 19, 22, 25}

    # 1. Rear tall staves fanning out (backrest shell seen from inside & top rim)
    # Rear arc covers y = 2..17
    for y in range(2, 19):
        x0, x1 = barrel_x_bounds(y)
        # Rear arc curve at top: center staves taller than sides, fanning outward
        for x in range(x0, x1 + 1):
            dx = (x - 15.5) / 12.0
            top_arch = 2.2 + (dx * dx) * 5.2
            if y < int(round(top_arch)):
                continue

            is_edge = (x == x0 or x == x1 or y == int(round(top_arch)))
            is_top_rim = (y == int(round(top_arch)) + 1)

            if is_edge:
                put(img, x, y, wd[0])
            elif is_top_rim:
                # Top thickness of fanned staves catch top-left light
                put(img, x, y, wd[6] if x < 18 else wd[5])
            else:
                # Concave interior of rear backrest staves: darker on left (facing right), lighter on right (facing top-left light)
                # Plus fanned seam lines radiating slightly
                fan_offset = int(round((x - 15.5) * ((16 - y) * 0.05)))
                sx = x - fan_offset
                if sx in stave_seams:
                    put(img, x, y, wd[1])
                else:
                    if x < 10:
                        col = wd[2]
                    elif x < 15:
                        col = wd[3]
                    elif x < 21:
                        col = wd[4]
                    else:
                        col = wd[3]
                    # Darker deeper down behind seat
                    if y > 13:
                        col = wd[max(1, wd.index(col) - 1)]
                    put(img, x, y, col)

    # Rear upper copper band wrapping outer top back (visible on left/right edges at y=8..10)
    for y in range(8, 11):
        x0, x1 = barrel_x_bounds(y)
        for x in (x0 - 1, x0, x0 + 1):
            put(img, x, y, cp[0] if x == x0 - 1 or y == 10 else cp[5])
        for x in (x1 - 1, x1, x1 + 1):
            put(img, x, y, cp[0] if x == x1 + 1 or y == 10 else cp[3])

    # 2. Deep interior tub darkness below the seat before drawing the slatted seat
    fill_ellipse(img, 15.5, 16.5, 9.8, 4.2, wd[0])
    fill_ellipse(img, 15.5, 16.5, 8.8, 3.4, wd[1])

    # 3. Exposed horizontal slatted wooden seat inside the cut-down front (3/4 top plane: y=12..19)
    # Four cedar slats running horizontally across the cask interior with dark gaps between slats
    slat_rows = [
        (13, 14),
        (15, 16),
        (17, 18),
    ]
    for idx, (sy0, sy1) in enumerate(slat_rows):
        for y in range(sy0, sy1 + 1):
            # Elliptical interior bounds around cy=16, rx=9.5, ry=4.2
            dy = (y - 15.8) / 4.3
            if abs(dy) <= 1.0:
                rx = math.sqrt(max(0.0, 1.0 - dy * dy)) * 9.5
                sx0 = int(round(15.5 - rx))
                sx1 = int(round(15.5 + rx))
                for x in range(sx0, sx1 + 1):
                    if x == sx0 or x == sx1:
                        put(img, x, y, cd[0])
                    elif y == sy0:
                        # Top surface of slat lit from top-left
                        if x < 13:
                            c = cd[5]
                        elif x < 20:
                            c = cd[4]
                        else:
                            c = cd[3]
                        # Wood grain speck
                        if (x + idx * 3) % 7 == 0:
                            c = cd[6] if x < 16 else cd[2]
                        put(img, x, y, c)
                    else:
                        # Front edge / bevel of slat + dark gap shadow underneath
                        c = cd[3] if x < 16 else cd[2]
                        put(img, x, y, c)
        # Gap line below each slat showing dark water/interior below
        gy = sy1 + 1
        dy = (gy - 15.8) / 4.3
        if abs(dy) <= 1.0:
            rx = math.sqrt(max(0.0, 1.0 - dy * dy)) * 9.2
            for x in range(int(round(15.5 - rx)), int(round(15.5 + rx)) + 1):
                put(img, x, gy, wd[0])

    # Side arm transitions where the barrel is cut down from high back to low front
    # Left arm step down (x 4..8, y 10..18), Right arm step down (x 23..27, y 10..18)
    for side in (-1, 1):
        for step in range(6):
            ax = 15.5 + side * (10.5 - step * 0.35)
            ay = 11 + step
            ix = int(round(ax))
            put(img, ix, ay, wd[0])
            put(img, ix - side, ay, wd[6] if side == -1 else wd[5])
            put(img, ix - side, ay + 1, wd[4] if side == -1 else wd[3])

    # 4. Front exterior cask wall (cut low across the front: rim at y=18..19 in center, curving up at sides, base at y=27..28)
    for x in range(4, 28):
        dx = (x - 15.5) / 11.5
        if abs(dx) > 1.0:
            continue
        # Low front cutout rim curve (3/4 ellipse front arc)
        rim_y = int(round(16.0 + math.sqrt(max(0.0, 1.0 - dx * dx)) * 3.2))
        # Bottom base curve
        bot_y = int(round(25.8 + math.sqrt(max(0.0, 1.0 - dx * dx)) * 2.5))

        for y in range(rim_y, bot_y + 1):
            bx0, bx1 = barrel_x_bounds(y)
            if x < bx0 or x > bx1:
                continue

            # Outline
            if x == bx0 or x == bx1 or y == bot_y:
                put(img, x, y, wd[0])
                continue

            # Cut front rim top thickness
            if y == rim_y:
                put(img, x, y, wd[0])
                continue
            if y == rim_y + 1:
                put(img, x, y, wd[6] if x < 17 else wd[5])
                continue

            # Cylindrical lighting from top-left across front barrel staves
            if x in stave_seams:
                col = wd[1] if x > 14 else wd[2]
            else:
                if x < 8:
                    col = wd[3]
                elif x < 13:
                    col = wd[5]
                elif x < 18:
                    col = wd[4]
                elif x < 23:
                    col = wd[3]
                else:
                    col = wd[2]
                if y >= bot_y - 1:
                    col = wd[max(1, wd.index(col) - 1)]
            put(img, x, y, col)

    # 5. Two thick riveted copper bands wrapping the front/sides of the cask
    # Upper-mid band (just below the front cutout) & lower band near base
    for band_base_y in (20.2, 24.5):
        for x in range(4, 28):
            bx0, bx1 = barrel_x_bounds(int(band_base_y))
            if x < bx0 - 1 or x > bx1 + 1:
                continue
            dx = (x - 15.5) / 12.0
            if abs(dx) > 1.02:
                continue
            cy = int(round(band_base_y + math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx))) * 2.1))
            for dy in (-1, 0, 1):
                py = cy + dy
                if x == bx0 - 1 or x == bx1 + 1:
                    put(img, x, py, cp[0])
                elif dy == -1:
                    # Top edge of copper band
                    if x < 14:
                        put(img, x, py, cp[6])
                    elif x < 20:
                        put(img, x, py, cp[5])
                    else:
                        put(img, x, py, cp[2])
                elif dy == 0:
                    # Main copper body + rivets
                    if x in (8, 13, 18, 23):
                        put(img, x, py, cp[7] if x < 16 else cp[5])
                    else:
                        if x < 9:
                            put(img, x, py, cp[4])
                        elif x < 15:
                            put(img, x, py, cp[5])
                        elif x < 21:
                            put(img, x, py, cp[3])
                        else:
                            put(img, x, py, cp[2])
                else:
                    # Bottom outline of copper band
                    put(img, x, py, cp[0] if x > 15 else cp[1])

    return img


def draw_granite_soup_tureen():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    gr = PAL["kuro"]       # 0..7 dark granite
    br = PAL["yellow"]     # 0..5 brass feet
    sp = PAL["orange"]     # 0..5 orange soup
    hb = PAL["foliage"]    # herb garnish specks
    sh = PAL["ink"]        # contact shadow

    # Contact shadow under tureen and three feet
    fill_ellipse(img, 15.5, 28.0, 11.5, 2.8, sh[0])
    fill_ellipse(img, 15.5, 27.5, 9.8, 2.2, sh[1])

    # Helper to draw a chunky dwarven brass foot (3 visible: front-left, front-right, and center-front/rear tripod arrangement: left-front x=8, right-front x=23, center-front-low or back-peek; for unmistakable 3-foot tripod read in 3/4 view: left foot x=7..10 y=25..28, center-front foot x=14..17 y=26..29, right foot x=21..24 y=25..28)
    feet = [
        (7, 24, True),    # Left brass foot (lit)
        (22, 24, False),  # Right brass foot (shaded)
        (14, 26, True),   # Center front brass foot
    ]
    for fx, fy, lit in feet:
        # 4x4 stepped clawed/blocky dwarven brass foot
        for dy in range(4):
            for dx in range(4):
                px, py = fx + dx, fy + dy
                if dx == 0 or dx == 3 or dy == 3 or dy == 0:
                    put(img, px, py, br[0])
                else:
                    if dy == 1 and dx == 1:
                        put(img, px, py, br[5] if lit else br[4])
                    elif dx == 1:
                        put(img, px, py, br[4] if lit else br[3])
                    else:
                        put(img, px, py, br[2] if lit else br[1])
        # Little outward toe flare at bottom
        toe_x = fx - 1 if fx < 12 else (fx + 4 if fx > 18 else fx + 1)
        put(img, toe_x, fy + 2, br[0])
        put(img, toe_x, fy + 3, br[0])
        if fx < 12:
            put(img, fx, fy + 2, br[4])
        elif fx > 18:
            put(img, fx + 3, fy + 2, br[2])

    # Square ear handles sticking out left (x=1..5, y=13..18) and right (x=26..30, y=13..18)
    # Left square ear handle (3/4 top edge + hole/recess + front face)
    for y in range(13, 19):
        for x in range(1, 6):
            if y == 13 or y == 18 or x == 1:
                put(img, x, y, gr[0])
            elif y == 14:
                put(img, x, y, gr[5] if x < 4 else gr[4])  # top plane of square handle
            elif x in (3, 4) and y in (15, 16):
                put(img, x, y, gr[0])  # square loop hole center
            elif y == 17:
                put(img, x, y, gr[2])  # lower bar front face
            else:
                put(img, x, y, gr[4])

    # Right square ear handle
    for y in range(13, 19):
        for x in range(26, 31):
            if y == 13 or y == 18 or x == 30:
                put(img, x, y, gr[0])
            elif y == 14:
                put(img, x, y, gr[4] if x < 29 else gr[3])
            elif x in (27, 28) and y in (15, 16):
                put(img, x, y, gr[0])
            elif y == 17:
                put(img, x, y, gr[1])
            else:
                put(img, x, y, gr[2])

    # Wide dark granite tureen bowl body
    # Top mouth ellipse centered at (15.5, 13.0), rx=11.0, ry=5.0
    # Bowl belly curves down to y=26
    rng = random.Random(42)
    for y in range(12, 27):
        # Width profile of wide granite bowl
        if y <= 15:
            rx = 11.2
        else:
            t = (y - 15) / 11.0
            rx = 11.2 * math.sqrt(max(0.15, 1.0 - 0.62 * (t ** 1.7)))
        x0 = int(round(15.5 - rx))
        x1 = int(round(15.5 + rx))

        for x in range(x0, x1 + 1):
            dx = (x - 15.5) / max(rx, 1.0)
            # Bottom contour curvature
            bot_curve = 24.5 + math.sqrt(max(0.0, 1.0 - dx * dx)) * 2.0
            if y > int(round(bot_curve)):
                continue

            is_outline = (x == x0 or x == x1 or y == int(round(bot_curve)))
            if is_outline:
                put(img, x, y, gr[0])
                continue

            # Carved dwarven geometric band around belly (y 19..21)
            nx = (x - 15.5) / 11.0
            ny = (y - 16.0) / 10.0
            # Light from top-left
            light = -0.65 * nx - 0.35 * ny
            if light > 0.32:
                idx = 4
            elif light > 0.05:
                idx = 3
            elif light > -0.25:
                idx = 2
            else:
                idx = 1

            # Subtle granite speckle texture
            speck = rng.randint(0, 10)
            if speck == 0:
                idx = min(5, idx + 1)
            elif speck == 1:
                idx = max(1, idx - 1)

            # Carved recessed rim collar / dwarven square fret pattern around y=19..20
            fret_y = int(round(18.5 + math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx))) * 2.2))
            if y == fret_y:
                idx = max(1, idx - 1)
            elif y == fret_y + 1:
                if (x // 2) % 2 == 0:
                    idx = min(5, idx + 1)

            put(img, x, y, gr[idx])

    # Top open rim of the granite tureen (3/4 ellipse at cx=15.5, cy=13.0, rx=11.0, ry=4.8)
    for y in range(7, 19):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.0
            dy = (y - 13.0) / 4.8
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d > 0.80:
                    # Thick granite lip outline & flat rim plane
                    if d > 0.94:
                        put(img, x, y, gr[0])
                    else:
                        put(img, x, y, gr[5] if (x + y < 29) else gr[3])
                else:
                    # Inside wall above soup level
                    put(img, x, y, gr[1])

    # Glowing hot orange soup filling the open bowl (visible prominently along the front crescent!)
    # Soup surface ellipse slightly recessed at cy=13.6, rx=9.2, ry=3.8
    for y in range(9, 18):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.2
            dy = (y - 13.6) / 3.8
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.86 and y < 14:
                    put(img, x, y, sp[1])  # inner rim meniscus shadow
                else:
                    # Rich orange soup gradient + glossy highlights & chunks
                    if d < 0.35:
                        col = sp[4]
                    elif x < 16:
                        col = sp[3]
                    else:
                        col = sp[2]
                    # Bright soup highlights & simmer ripples along exposed front
                    if (x in (11, 12, 13) and y == 15) or (x in (17, 18) and y == 16):
                        col = sp[5]
                    elif (x == 15 and y == 15) or (x == 20 and y == 14):
                        col = hb[4]  # tiny floating herb fleck
                    elif (x == 9 and y == 14):
                        col = sp[4]
                    put(img, x, y, col)

    # Re-enforce front inner & outer granite lip below the exposed orange soup so the bowl rim clearly wraps in front of the soup
    for x in range(5, 27):
        dx = (x - 15.5) / 11.0
        if abs(dx) <= 1.0:
            front_rim_y = int(round(13.0 + math.sqrt(max(0.0, 1.0 - dx * dx)) * 4.7))
            put(img, x, front_rim_y - 1, gr[5] if x < 17 else gr[4])
            put(img, x, front_rim_y, gr[0])

    # Offset heavy granite lid shifted toward the back-right / back-left so orange soup is boldly exposed along the front!
    # Offset center: cx=16.5, cy=9.6 (shifted up/back by ~3.5px and slightly right by 1px), rx=9.6, ry=4.0
    # Draw cast shadow of the offset lid onto the orange soup right below its front edge
    for x in range(7, 26):
        dx = (x - 16.5) / 9.6
        if abs(dx) <= 1.0:
            lid_front_y = int(round(9.6 + math.sqrt(max(0.0, 1.0 - dx * dx)) * 4.0))
            for sy in (lid_front_y + 1,):
                # Darken soup pixel right under lid overhang
                sdx = (x - 15.5) / 9.2
                sdy = (sy - 13.6) / 3.8
                if sdx * sdx + sdy * sdy <= 0.95:
                    put(img, x, sy, sp[1])

    # Stepped domed dark granite lid
    for y in range(4, 15):
        for x in range(6, 27):
            dx = (x - 16.5) / 9.6
            dy = (y - 9.6) / 4.0
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.84:
                    put(img, x, y, gr[0])
                else:
                    # Stepped tier dome shading from top-left
                    light = -0.6 * dx - 0.55 * dy
                    if d < 0.35:
                        # Upper tier plateau of lid
                        c = gr[5] if light > -0.1 else gr[4]
                    elif d < 0.45:
                        # Step ring crease
                        c = gr[1]
                    else:
                        if light > 0.25:
                            c = gr[5]
                        elif light > -0.05:
                            c = gr[4]
                        elif light > -0.35:
                            c = gr[3]
                        else:
                            c = gr[2]
                    put(img, x, y, c)

    # Chunky square granite/brass-accented handle knob on top of the offset lid (x=15..18, y=4..7)
    for y in range(4, 8):
        for x in range(14, 19):
            if y == 4 or y == 7 or x == 14 or x == 18:
                put(img, x, y, gr[0])
            elif y == 5:
                put(img, x, y, br[5] if x < 17 else br[3])  # brass inlay cap on knob
            else:
                put(img, x, y, gr[3] if x < 17 else gr[2])

    return img


def draw_boot_shaped_planter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ir = PAL["steel"]      # 0..6 forged dark iron boot
    dk = PAL["asphalt"]    # extra dark iron sole shades
    cp = PAL["aka"]        # 0..7 square copper toe cap
    sl = PAL["soil"]       # 0..5 potting soil inside cuff
    lf = PAL["foliage"]    # 0..6 bright green leaves
    gr = PAL["green"]      # 0..5 vibrant leaf highlights
    sh = PAL["ink"]        # contact shadow

    # Boot faces forward-right in strict 3/4 top-down view:
    # Shaft sits on left-rear (x=6..18), flat sole rests along bottom (y=26..29, x=5..28),
    # Chunky square copper toe projects forward to the right-front (x=18..28, y=19..28),
    # Bright green leaves spill generously over the wide iron cuff at top (y=3..16).

    # 1. Ground contact shadow under flat sole
    for y in range(27, 31):
        for x in range(4, 30):
            if (y == 30 and (x < 7 or x > 27)) or (y == 27 and x > 28):
                continue
            put(img, x, y, sh[0] if y == 30 or x in (4, 29) else sh[1])

    # 2. Thick flat iron sole (heel block x=5..12, arch notch x=13..15, fore-sole under copper toe x=16..28)
    for y in range(25, 30):
        for x in range(5, 29):
            # Slight dwarven heel gap arch at y=29, x=13..15
            if y == 29 and 13 <= x <= 15:
                continue
            if y == 29 or x == 5 or x == 28 or y == 25:
                put(img, x, y, dk[0])
            elif y == 28:
                # Sole tread teeth
                put(img, x, y, dk[1] if x % 2 == 0 else dk[2])
            else:
                put(img, x, y, dk[3] if x < 16 else dk[2])

    # 3. Iron boot lower heel, ankle, and instep behind the copper toe (x=5..20, y=15..26)
    for y in range(15, 27):
        x_end = 18 + max(0, (y - 16))
        x_end = min(x_end, 21)
        x_start = 5 if y >= 20 else 6
        for x in range(x_start, x_end + 1):
            if x == x_start or y == 26:
                put(img, x, y, ir[0])
            else:
                # 3/4 cylindrical shading on iron boot heel/ankle + armor plate seam
                if x < 9:
                    c = ir[4]
                elif x < 13:
                    c = ir[3]
                elif x < 17:
                    c = ir[2]
                else:
                    c = ir[1]
                # Horizontal riveted heel guard plate at y=21
                if y == 21:
                    c = ir[0]
                elif y == 22 and x in (8, 12, 16):
                    c = ir[5]  # iron rivets
                put(img, x, y, c)

    # 4. Projecting square copper toe box (3/4 top plane + boxy front vertical face + left side bevel)
    # Projects forward from x=17..28, y=18..27 (strictly rectangular/square-toed dwarven plate)
    # Top flat/angled plane of square copper toe: y=18..22, x=17..28
    top_poly = [(16, 20), (23, 18), (28, 20), (21, 23)]
    draw = ImageDraw.Draw(img)
    draw.polygon(top_poly, fill=cp[5])

    # Front-right square vertical face of copper toe:
    front_poly = [(21, 23), (28, 20), (28, 26), (21, 27)]
    draw.polygon(front_poly, fill=cp[3])

    # Front-left side cheek of copper toe connecting back to iron instep:
    side_poly = [(16, 20), (21, 23), (21, 27), (16, 25)]
    draw.polygon(side_poly, fill=cp[4])

    # Crisp pixel detailing, outlines, specular corner edge, and copper rivets on the square toe
    # Outline outer perimeter in cp[0]
    draw.line([(16, 20), (23, 18), (28, 20), (28, 26), (21, 27), (16, 25), (16, 20)], fill=cp[0])
    # Bright top-left crease highlights along the square box edges
    draw.line([(17, 21), (21, 23)], fill=cp[6])
    draw.line([(21, 23), (27, 20)], fill=cp[6])
    draw.line([(17, 20), (23, 19)], fill=cp[6])
    # Vertical corner ridge of square toe at x=21, y=23..26
    for y in range(23, 27):
        put(img, 21, y, cp[6] if y == 23 else cp[5])
    # Shade bottom-right of front toe plate darker
    for y in range(24, 26):
        for x in range(24, 28):
            put(img, x, y, cp[2])
    # Copper rivets along back seam of toe cap
    for rx, ry in [(17, 22), (17, 24), (19, 20), (22, 19)]:
        put(img, rx, ry, cp[7])

    # 5. Tall oversized iron boot shaft & thick folded cuff (x=5..19, y=9..19)
    for y in range(11, 20):
        cuff = (y <= 15)
        x0 = 5 if cuff else 6
        x1 = 19 if cuff else 18
        for x in range(x0, x1 + 1):
            # Curved bottom lip of the folded iron cuff at y=15..16
            cuff_lip_y = 14 + int(round(math.sqrt(max(0.0, 1.0 - ((x - 12.0) / 7.5) ** 2)) * 2.0))
            if x == x0 or x == x1:
                put(img, x, y, ir[0])
            elif y == cuff_lip_y:
                put(img, x, y, ir[0])
            else:
                if x < 9:
                    c = ir[5] if cuff else ir[4]
                elif x < 13:
                    c = ir[4] if cuff else ir[3]
                elif x < 16:
                    c = ir[3] if cuff else ir[2]
                else:
                    c = ir[2] if cuff else ir[1]
                # Cuff decorative rivets
                if cuff and y == cuff_lip_y - 1 and x in (7, 11, 15, 17):
                    c = ir[6] if x < 14 else ir[4]
                put(img, x, y, c)

    # 6. 3/4 Top opening of the boot cuff & dark soil bed (center cx=12.0, cy=10.5, rx=7.0, ry=3.2)
    fill_ellipse(img, 12.0, 10.5, 7.2, 3.3, ir[0])
    fill_ellipse(img, 12.0, 10.5, 6.4, 2.6, ir[4])
    fill_ellipse(img, 12.0, 10.7, 5.5, 2.0, sl[1])
    fill_ellipse(img, 11.5, 10.7, 4.2, 1.4, sl[2])
    put(img, 10, 11, sl[3])
    put(img, 13, 11, sl[0])

    # 7. Lush bright green leaves spilling generously out of and over the iron cuff!
    # Helper to draw an outlined multi-shaded leaf cluster / frond
    leaf_clusters = [
        # Back-top tall leaves rising out of planter
        [(10, 8), (8, 5), (9, 2), (12, 3), (12, 7)],
        [(13, 8), (13, 3), (16, 2), (17, 5), (15, 8)],
        # Left trailing leaf spilling over left cuff rim
        [(8, 10), (4, 8), (2, 10), (3, 13), (6, 13)],
        # Front-left cascading leaf drooping down over the front cuff
        [(10, 11), (7, 12), (6, 16), (9, 17), (11, 14)],
        # Center-front bright broadleaf spilling right over the front cuff lip
        [(12, 10), (11, 14), (13, 18), (16, 16), (15, 11)],
        # Right trailing leaf spilling over right cuff toward the instep
        [(15, 10), (18, 8), (22, 10), (21, 14), (17, 13)],
        # Upper-left crown leaf
        [(9, 9), (5, 5), (7, 3), (10, 6)],
    ]

    # First pass: dark leaf base & outlines (lf[0])
    leaf_mask = set()
    for poly in leaf_clusters:
        tmp = Image.new("L", (32, 32), 0)
        td = ImageDraw.Draw(tmp)
        td.polygon(poly, fill=255)
        for y in range(32):
            for x in range(32):
                if tmp.getpixel((x, y)) > 0:
                    leaf_mask.add((x, y))

    # Draw shadow cast by spilling leaves onto the iron cuff right underneath them
    for (lx, ly) in leaf_mask:
        if (lx, ly + 1) not in leaf_mask and 12 <= ly + 1 <= 19 and 6 <= lx <= 18:
            cur = img.getpixel((lx, ly + 1))
            if cur[3] == 255 and cur != ir[0]:
                put(img, lx, ly + 1, ir[0] if lx > 13 else ir[1])

    # Render individual leaves in painter's order (back to front) so each leaf blade reads distinctly
    for idx, poly in enumerate(leaf_clusters):
        tmp = Image.new("L", (32, 32), 0)
        td = ImageDraw.Draw(tmp)
        td.polygon(poly, fill=255)

        pts = [(x, y) for y in range(32) for x in range(32) if tmp.getpixel((x, y)) > 0]
        if not pts:
            continue
        min_x = min(p[0] for p in pts)
        max_x = max(p[0] for p in pts)
        min_y = min(p[1] for p in pts)
        max_y = max(p[1] for p in pts)

        for (x, y) in pts:
            # Check if border of THIS leaf polygon
            is_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < 32 and 0 <= ny < 32) or tmp.getpixel((nx, ny)) == 0:
                    is_border = True
                    break

            if is_border:
                # Top-left edges get dark green outline lf[1] or lf[0]
                put(img, x, y, lf[0] if (x > (min_x + max_x) // 2 or y == max_y) else lf[1])
            else:
                # Bright vibrant green interior shaded from top-left
                rel_x = (x - min_x) / max(1, max_x - min_x)
                rel_y = (y - min_y) / max(1, max_y - min_y)
                light = 1.0 - (0.55 * rel_x + 0.45 * rel_y)
                if light > 0.68:
                    put(img, x, y, lf[6])
                elif light > 0.48:
                    put(img, x, y, lf[5])
                elif light > 0.28:
                    put(img, x, y, lf[4])
                else:
                    put(img, x, y, lf[3])

        # Add a crisp bright midrib highlight pixel on key foreground leaves
        cx = sum(p[0] for p in pts) // len(pts)
        cy = sum(p[1] for p in pts) // len(pts)
        put(img, cx, cy, gr[5] if idx in (2, 4, 5) else lf[6])
        if idx == 4:
            put(img, cx, cy + 1, lf[5])
            put(img, cx - 1, cy - 1, lf[6])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-barrel-bath-chair": draw_barrel_bath_chair(),
        "fa-dwarven-granite-soup-tureen": draw_granite_soup_tureen(),
        "fa-dwarven-boot-shaped-planter": draw_boot_shaped_planter(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()