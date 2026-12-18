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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}

DARKEN_MAP = {}
for _ramp_cols in PAL.values():
    for _idx in range(len(_ramp_cols)):
        _c = _ramp_cols[_idx]
        if _c not in DARKEN_MAP:
            DARKEN_MAP[_c] = _ramp_cols[max(0, _idx - 2)]


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=color)


def dilate4(mask, w, h):
    out = set(mask)
    for x, y in mask:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                out.add((nx, ny))
    return out


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: non-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def build_carpet_beater_frame():
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    red = PAL["red"]
    maple = PAL["maple"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    teal = PAL["teal"]
    navy = PAL["navy"]
    straw = PAL["straw"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows
    rect(draw, 3, 40, 9, 45, asphalt[1])
    rect(draw, 4, 42, 8, 44, asphalt[0])
    rect(draw, 38, 40, 44, 45, asphalt[1])
    rect(draw, 39, 42, 43, 44, asphalt[0])
    rect(draw, 10, 42, 37, 44, asphalt[1])
    rect(draw, 11, 43, 17, 46, asphalt[1])
    rect(draw, 12, 44, 15, 45, asphalt[0])
    px(img, 3, 45, (0, 0, 0, 0))
    px(img, 9, 45, (0, 0, 0, 0))
    px(img, 38, 45, (0, 0, 0, 0))
    px(img, 44, 45, (0, 0, 0, 0))
    px(img, 11, 46, (0, 0, 0, 0))
    px(img, 17, 46, (0, 0, 0, 0))

    # 2. Lower timber stabilizer rail behind fringe
    hline(img, 8, 39, 35, wood[0])
    hline(img, 8, 39, 36, wood[3])
    hline(img, 8, 39, 37, wood[2])
    hline(img, 8, 39, 38, wood[0])

    # 3. Freestanding timber sled feet (3/4 top plane + front end-grain face)
    for is_right, fx0 in ((False, 3), (True, 38)):
        fx1 = fx0 + 6
        # Back heel + front runner top plane (y=36..41)
        hline(img, fx0 + 1, fx1 - 1, 35, wood[0])
        for y in range(36, 42):
            px(img, fx0, y, wood[0])
            px(img, fx1, y, wood[0])
            for dx in range(1, 6):
                if not is_right:
                    shade = wood[6] if dx <= 2 else (wood[5] if dx <= 4 else wood[4])
                else:
                    shade = wood[5] if dx <= 2 else (wood[4] if dx <= 4 else wood[3])
                px(img, fx0 + dx, y, shade)
        # Front vertical face of sled runner (y=42..43)
        for y in (42, 43):
            px(img, fx0, y, wood[0])
            px(img, fx1, y, wood[0])
            for dx in range(1, 6):
                if not is_right:
                    shade = wood[3] if (y == 42 and dx <= 3) else wood[2]
                else:
                    shade = wood[2] if (y == 42 and dx <= 3) else wood[1]
                px(img, fx0 + dx, y, shade)
        hline(img, fx0 + 1, fx1 - 1, 44, wood[0])

    # 4. Vertical timber posts (left x=4..8, right x=39..43, y=5..39)
    for is_right, px0 in ((False, 4), (True, 39)):
        px1 = px0 + 4
        # 3/4 post top cap (y=5..8)
        hline(img, px0 + 1, px1 - 1, 5, wood[0])
        for y in (6, 7):
            px(img, px0, y, wood[0])
            px(img, px1, y, wood[0])
            px(img, px0 + 1, y, wood[6] if not is_right else wood[5])
            px(img, px0 + 2, y, wood[6] if (not is_right and y == 6) else wood[5])
            px(img, px0 + 3, y, wood[5] if not is_right else wood[4])
        px(img, px0, 8, wood[0])
        px(img, px1, 8, wood[0])
        hline(img, px0 + 1, px1 - 1, 8, wood[3] if not is_right else wood[2])
        # Post vertical front face (y=9..39)
        for y in range(9, 40):
            px(img, px0, y, wood[0])
            px(img, px1, y, wood[0])
            if not is_right:
                c1, c2, c3 = wood[5], wood[4], wood[3]
                if y in (18, 29):
                    c1 = wood[4]
                if y in (15, 24, 33):
                    c3 = wood[2]
            else:
                c1, c2, c3 = wood[4], wood[3], wood[2]
                if y in (17, 27):
                    c1 = wood[3]
                if y in (14, 23, 32):
                    c3 = wood[1]
            px(img, px0 + 1, y, c1)
            px(img, px0 + 2, y, c2)
            px(img, px0 + 3, y, c3)
        hline(img, px0 + 1, px1 - 1, 39, wood[1])

    # 5. Top horizontal timber rail (tenon ends + exposed inner rail spans y=9..14)
    # Left protruding tenon (x=1..4)
    hline(img, 2, 4, 9, wood[0])
    for y in (10, 11):
        px(img, 1, y, wood[0])
        px(img, 2, y, wood[6])
        px(img, 3, y, wood[5])
        px(img, 4, y, wood[0])
    for y in (12, 13):
        px(img, 1, y, wood[0])
        px(img, 2, y, wood[4])
        px(img, 3, y, wood[3])
        px(img, 4, y, wood[0])
    hline(img, 2, 4, 14, wood[0])

    # Right protruding tenon (x=43..46)
    hline(img, 43, 45, 9, wood[0])
    for y in (10, 11):
        px(img, 43, y, wood[0])
        px(img, 44, y, wood[5])
        px(img, 45, y, wood[4])
        px(img, 46, y, wood[0])
    for y in (12, 13):
        px(img, 43, y, wood[0])
        px(img, 44, y, wood[3])
        px(img, 45, y, wood[2])
        px(img, 46, y, wood[0])
    hline(img, 43, 45, 14, wood[0])

    # Inner rail spans visible between posts and rug (x=8..10 and x=37..39)
    for rx0, rx1, top_c, mid_c, bot_c in (
        (8, 10, wood[6], wood[4], wood[3]),
        (37, 39, wood[4], wood[2], wood[1]),
    ):
        hline(img, rx0, rx1, 9, wood[0])
        hline(img, rx0, rx1, 10, top_c)
        hline(img, rx0, rx1, 11, top_c)
        hline(img, rx0, rx1, 12, mid_c)
        hline(img, rx0, rx1, 13, bot_c)
        hline(img, rx0, rx1, 14, wood[0])

    # 6. Thick red rug folded over the rail (x=10..37, top fold y=5..15, front face y=16..37)
    # Hint of rear folded flap peeking on right side & behind bottom fringe
    vline(img, 38, 13, 38, maple[0])
    vline(img, 37, 38, 39, maple[1])
    hline(img, 11, 36, 39, maple[0])

    # Rug main outline
    hline(img, 11, 36, 5, red[0])
    vline(img, 10, 6, 37, red[0])
    vline(img, 37, 6, 37, red[0])

    # Top fold plane (y=6..15, 10px tall = ~28% of rug+fringe height)
    for y in range(6, 16):
        for x in range(11, 37):
            if y == 6:
                c = red[3] if x < 30 else red[2]
            elif y in (7, 8, 9, 10, 11):
                if x < 24 and y in (8, 9, 10):
                    c = red[5]
                elif x < 33:
                    c = red[4]
                else:
                    c = red[3]
            elif y in (12, 13, 14):
                # Rounded thick front fold crest
                if y == 12 and x < 27:
                    c = red[5]
                elif x < 29:
                    c = red[4]
                else:
                    c = red[3]
            else:
                c = red[3] if x < 26 else red[2]
            px(img, x, y, c)

    # Foreshortened woven borders & motifs continuing over the top fold plane
    for y in range(6, 16):
        bright = y in (8, 9, 10, 11, 12)
        for bx in (12, 13):
            if (y + bx) % 2 == 0:
                px(img, bx, y, cream[6] if bright else cream[4])
            else:
                px(img, bx, y, yellow[4] if bright else yellow[3])
        for bx in (34, 35):
            if (y + bx) % 2 == 0:
                px(img, bx, y, cream[5] if bright else cream[3])
            else:
                px(img, bx, y, yellow[3] if bright else yellow[2])
        px(img, 14, y, navy[3] if bright else navy[2])
        px(img, 33, y, navy[2] if bright else navy[1])

    # Foreshortened oasis band across top fold center (y=8..12, x=17..30)
    for cx in (19, 24, 28):
        px(img, cx, 9, cream[5])
        px(img, cx - 1, 10, yellow[4])
        px(img, cx, 10, teal[4])
        px(img, cx + 1, 10, yellow[3])
        px(img, cx, 11, cream[4])

    # Front hanging face of red rug (y=16..37)
    for y in range(16, 38):
        for x in range(11, 37):
            d_val = (x - 11) + (y - 16) * 1.15
            if d_val < 18:
                c = red[4] if (y <= 18 and (x + y) % 5 == 0) else red[3]
            elif d_val < 33:
                c = red[2]
            else:
                c = red[1]
            px(img, x, y, c)

    # Front face side & bottom cream/gold geometric border (x=12..13, x=34..35, y=35..36)
    for y in range(16, 37):
        for bx, is_left in ((12, True), (13, True), (34, False), (35, False)):
            pat = (y + bx) % 3
            if pat == 0:
                c = cream[5] if (is_left and y < 29) else cream[3]
            elif pat == 1:
                c = yellow[3] if (is_left and y < 29) else yellow[2]
            else:
                c = red[2] if is_left else red[1]
            px(img, bx, y, c)
    for x in range(12, 36):
        for by in (35, 36):
            pat = (x + by) % 3
            if pat == 0:
                c = cream[4] if x < 25 else cream[3]
            elif pat == 1:
                c = yellow[3] if x < 25 else yellow[1]
            else:
                c = red[2] if x < 25 else red[1]
            px(img, x, by, c)

    # Inner indigo frame line on front face
    vline(img, 14, 16, 34, navy[2])
    vline(img, 33, 16, 34, navy[1])
    hline(img, 14, 33, 34, navy[1])

    # Central Oasis Diamond Medallion on front face (center ~23.5, 25)
    for y in range(18, 33):
        for x in range(16, 32):
            md = abs(x - 23.5) + abs(y - 25.0)
            lit = (x + y) < 49
            if md <= 1.2:
                px(img, x, y, yellow[4] if lit else yellow[3])
            elif md <= 2.4:
                px(img, x, y, navy[3] if lit else navy[1])
            elif md <= 4.3:
                px(img, x, y, teal[4] if lit else teal[2])
            elif md <= 5.6:
                px(img, x, y, cream[5] if lit else cream[3])
            elif md <= 6.5 and (abs(x - 23.5) < 1.2 or abs(y - 25.0) < 1.2):
                px(img, x, y, yellow[3] if lit else yellow[2])

    # Four corner rosette stars inside rug field
    for sx, sy in ((17, 19), (30, 19), (17, 31), (30, 31)):
        lit = sx < 24 and sy < 25
        px(img, sx, sy, teal[4] if lit else teal[2])
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            px(img, sx + dx, sy + dy, cream[4] if lit else cream[3])

    # 7. Fringed front bottom edge (y=38..42, x=10..37)
    px(img, 10, 38, cream[0])
    px(img, 37, 38, cream[0])
    for x in range(11, 37):
        knot_c = (cream[5] if x % 2 == 1 else cream[3]) if x < 26 else (cream[4] if x % 2 == 1 else cream[2])
        px(img, x, 38, knot_c)
        if x % 2 == 1:
            tassel_end = 42 if (x % 4 == 1) else 41
            for ty in range(39, tassel_end):
                tc = cream[5] if (x < 24 and ty == 39) else (cream[4] if x < 27 else cream[3])
                px(img, x, ty, tc)
            px(img, x, tassel_end, cream[0])
        else:
            px(img, x, 39, cream[0])
            px(img, x, 40, cream[0])

    # 8. Large looped wicker beater leaning diagonally across the fringed front
    # Build mathematically guaranteed open-window 3-loop trefoil + diagonal shaft
    ux, uy = 0.65, -0.76
    vx, vy = 0.76, 0.65

    loops = [
        # (cx, cy, open_ru, open_rv)
        (33.6, 17.6, 2.25, 1.45),  # Large top loop
        (27.5, 19.6, 1.45, 1.25),  # Upper-left side loop
        (34.2, 24.4, 1.45, 1.25),  # Lower-right side loop
    ]

    open_windows = set()
    for y in range(10, 32):
        for x in range(21, 43):
            for lcx, lcy, oru, orv in loops:
                dx, dy = x - lcx, y - lcy
                du = dx * ux + dy * uy
                dv = dx * vx + dy * vy
                if (du / oru) ** 2 + (dv / orv) ** 2 <= 1.0:
                    open_windows.add((x, y))

    inner_outline = dilate4(open_windows, 48, 48) - open_windows
    cane_step1 = dilate4(inner_outline, 48, 48) - open_windows - inner_outline
    cane_loops = (cane_step1 | dilate4(cane_step1, 48, 48)) - open_windows - inner_outline

    # Diagonal shaft from bottom-left ground (13, 44) up-right to collar (26, 28)
    shaft_pixels = set()
    steps = 32
    for i in range(steps + 1):
        t = i / steps
        sx = int(round(13.0 + t * 14.5))
        sy = int(round(44.0 - t * 17.5))
        shaft_pixels.add((sx, sy))
        shaft_pixels.add((sx + 1, sy))
        if t < 0.14:
            shaft_pixels.add((sx, sy + 1))

    cane_body = (cane_loops | shaft_pixels) - open_windows - inner_outline
    outer_outline = dilate4(cane_body, 48, 48) - open_windows - inner_outline - cane_body
    beater_all = inner_outline | cane_body | outer_outline

    # Cast diagonal shadow of the open-looped beater onto the rug & fringe underneath
    rug_targets = set()
    for bx, by in beater_all:
        sdx = 1 + max(0, (44 - by) // 11)
        sdy = 1 + max(0, (44 - by) // 15)
        tx, ty = bx + sdx, by + sdy
        if 10 <= tx <= 37 and 6 <= ty <= 42 and (tx, ty) not in beater_all:
            rug_targets.add((tx, ty))

    for tx, ty in rug_targets:
        cur = img.getpixel((tx, ty))
        if cur[3] == 255 and cur in DARKEN_MAP:
            px(img, tx, ty, DARKEN_MAP[cur])

    # Render beater outlines (straw[0])
    for x, y in inner_outline | outer_outline:
        px(img, x, y, straw[0])

    # Render braided wicker cane body with top-left directional normal shading
    for x, y in cane_body:
        has_tl = ((x - 1, y) not in cane_body) or ((x, y - 1) not in cane_body)
        has_br = ((x + 1, y) not in cane_body) or ((x, y + 1) not in cane_body)
        weave = (x + y) % 2 == 0
        if has_tl and not has_br:
            c = straw[5] if weave else straw[4]
        elif has_br and not has_tl:
            c = straw[2] if weave else straw[1]
        else:
            c = straw[4] if weave else straw[3]
        px(img, x, y, c)

    # Braided rattan/wood collar binding at neck (around 25..28, 26..29) and handle grip ring
    collar_pts = [
        (24, 27, wood[0]), (25, 26, wood[0]), (26, 26, wood[0]),
        (25, 27, wood[6]), (26, 27, wood[5]), (27, 27, wood[4]), (28, 27, wood[0]),
        (24, 28, wood[0]), (25, 28, wood[5]), (26, 28, wood[4]), (27, 28, wood[3]), (28, 28, wood[0]),
        (25, 29, wood[0]), (26, 29, wood[3]), (27, 29, wood[2]), (28, 29, wood[0]),
        (26, 30, wood[0]), (27, 30, wood[0]),
    ]
    for cx, cy, col in collar_pts:
        px(img, cx, cy, col)

    # Bottom handle pommel wrap
    px(img, 14, 42, wood[5])
    px(img, 15, 42, wood[3])
    px(img, 13, 43, straw[4])
    px(img, 14, 43, straw[2])

    return img


def build_fig_leaf_basin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    teal = PAL["teal"]
    asphalt = PAL["asphalt"]

    # 5-lobed palmate fig-leaf top plane spans (y=3..15, ~44% of 25px basin height)
    top_spans = {
        3: [(15, 16)],                      # stem petiole back tip
        4: [(6, 10), (14, 17), (21, 25)],   # cordate base notches + upper lobe shoulders
        5: [(3, 28)],                       # joined upper lobes
        6: [(2, 29)],
        7: [(1, 30)],                       # widest upper-left & upper-right lobes
        8: [(2, 29)],
        9: [(6, 25)],                       # deep 4px lateral sinuses
        10: [(3, 28)],                      # lower-side lobes flare outward
        11: [(2, 29)],
        12: [(3, 28)],
        13: [(5, 9), (11, 20), (22, 26)],   # front notches at x=10, 21 framing apical lobe
        14: [(11, 20)],                     # central apical fig lobe
        15: [(13, 18)],                     # rounded front tip
    }

    # Turquoise water spans enclosed cleanly inside >=1-2px sandstone top rim
    water_spans = {
        6: [(5, 11), (20, 26)],
        7: [(4, 27)],
        8: [(7, 24)],
        9: [(8, 23)],
        10: [(7, 24)],
        11: [(5, 26)],
        12: [(6, 8), (12, 19), (23, 25)],
        13: [(13, 18)],
    }

    top_mask = set()
    for y, spans in top_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                top_mask.add((x, y))

    water_mask = set()
    for y, spans in water_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                water_mask.add((x, y))

    # Extrude 6px thick sculpted vertical sandstone front lip below downward rim edges
    wall_mask = set()
    wall_origin_y = {}
    for x, y in sorted(top_mask, key=lambda p: p[1]):
        if (x, y + 1) not in top_mask:
            for dy in range(1, 7):
                wy = y + dy
                if (x, wy) not in top_mask:
                    wall_mask.add((x, wy))
                    wall_origin_y[(x, wy)] = y

    # Three sturdy sandstone block feet (left lobe, center-front lobe, right lobe)
    feet_boxes = [
        (4, 19, 8, 25, "left"),
        (13, 21, 18, 27, "center"),
        (23, 19, 27, 25, "right"),
    ]
    feet_mask = set()
    for x0, y0, x1, y1, _tag in feet_boxes:
        for fy in range(y0, y1 + 1):
            for fx in range(x0, x1 + 1):
                feet_mask.add((fx, fy))

    # 1. Ground contact shadows under overhang & three block feet
    for y in range(23, 29):
        for x in range(3, 29):
            in_left_pad = 3 <= x <= 9 and 24 <= y <= 26
            in_mid_pad = 11 <= x <= 20 and 25 <= y <= 28
            in_right_pad = 22 <= x <= 28 and 24 <= y <= 26
            in_bridge = 8 <= x <= 23 and 23 <= y <= 25
            if in_left_pad or in_mid_pad or in_right_pad or in_bridge:
                is_core = (
                    (4 <= x <= 8 and y == 25)
                    or (13 <= x <= 18 and 26 <= y <= 27)
                    or (23 <= x <= 27 and y == 25)
                    or (10 <= x <= 21 and y == 24)
                )
                px(img, x, y, asphalt[0] if is_core else asphalt[1])
    px(img, 11, 28, (0, 0, 0, 0))
    px(img, 20, 28, (0, 0, 0, 0))

    # 2. Render three sandstone block feet first (tucked cleanly under the thick lip)
    for x0, y0, x1, y1, tag in feet_boxes:
        for fy in range(y0, y1 + 1):
            for fx in range(x0, x1 + 1):
                if fx in (x0, x1) or fy == y1:
                    c = cedar[0]
                elif fy == y0 or (fy == y0 + 1 and (fx, fy - 1) in wall_mask):
                    c = cedar[1]
                else:
                    if tag == "left":
                        c = cedar[5] if fx == x0 + 1 else (cedar[4] if fx == x0 + 2 else cedar[2])
                    elif tag == "center":
                        c = cedar[4] if fx <= 15 else (cedar[3] if fx == 16 else cedar[2])
                    else:
                        c = cedar[3] if fx == x0 + 1 else (cedar[2] if fx == x0 + 2 else cedar[1])
                px(img, fx, fy, c)

    # 3. Render thick sculpted sandstone front lip (wall_mask)
    basin_mask = top_mask | wall_mask
    for x, y in sorted(wall_mask, key=lambda p: p[1]):
        is_outer = any(
            (nx, ny) not in (basin_mask | feet_mask)
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        is_bottom_lip = (x, y + 1) not in basin_mask
        if is_outer or is_bottom_lip:
            px(img, x, y, cedar[0])
            continue

        ry = y - wall_origin_y[(x, y)]
        # Vertical lobe-sinus crease columns at x=10..11 and x=20..21
        is_crease = x in (10, 21) or (x in (5, 26) and y <= 13)
        if is_crease:
            c = cedar[1] if x >= 20 else cedar[2]
        else:
            # Top-left to bottom-right cylindrical lobe shading
            if x < 10:
                base_idx = 4 if x <= 6 else 3
            elif x <= 20:
                base_idx = 4 if x <= 14 else (3 if x <= 17 else 2)
            else:
                base_idx = 3 if x <= 24 else 2

            # Chiseled horizontal molding groove at ry == 3, bright lower bevel at ry == 4
            if ry == 1:
                idx = max(1, base_idx - 1)
            elif ry == 3:
                idx = max(1, base_idx - 1)
            elif ry == 4 and x < 18:
                idx = min(5, base_idx + 1)
            else:
                idx = base_idx
            c = cedar[idx]
        px(img, x, y, c)

    # 4. Render sandstone top rim plane (top_mask - water_mask)
    for x, y in top_mask - water_mask:
        is_outer_top = any(
            (nx, ny) not in basin_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outer_top:
            px(img, x, y, cedar[0])
            continue

        # Front lip bevel where top plane drops into vertical front wall
        if (x, y + 1) in wall_mask:
            c = cedar[6] if x <= 17 else (cedar[5] if x <= 24 else cedar[4])
        else:
            if (x + y) <= 22:
                c = cedar[6]
            elif (x + y) <= 32:
                c = cedar[5]
            else:
                c = cedar[4]
        px(img, x, y, c)

    # Stem midrib carve detail at top back
    px(img, 15, 4, cedar[5])
    px(img, 16, 4, cedar[3])
    px(img, 15, 5, cedar[5])
    px(img, 16, 5, cedar[3])

    # 5. Render turquoise water filling the 5-lobed interior cavity above the front lip
    vein_pixels = {
        (15, 8), (15, 9), (15, 10), (15, 11),
        (12, 8), (10, 8), (8, 7),
        (18, 8), (20, 8), (23, 7),
        (12, 10), (9, 11), (7, 11),
        (18, 10), (21, 11), (24, 11),
    }
    sparkle_pixels = {
        (6, 7), (7, 7), (12, 7), (13, 7),
        (9, 9), (10, 9),
        (6, 11), (7, 11), (13, 12), (14, 12),
    }
    for x, y in water_mask:
        # Submerged inner back sandstone rim shadow along upper edge of water
        if (x, y - 1) not in water_mask:
            c = teal[1] if x >= 18 else teal[2]
        elif (x, y) in sparkle_pixels:
            c = teal[5]
        elif (x, y) in vein_pixels:
            c = teal[2]
        elif (x - 1, y) not in water_mask and x < 18:
            c = teal[5]
        else:
            c = teal[4] if (x + y) < 27 else teal[3]
        px(img, x, y, c)

    return img


def build_sandstone_date_bookends():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cedar = PAL["cedar"]
    navy = PAL["navy"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow
    rect(draw, 1, 28, 30, 29, asphalt[1])
    rect(draw, 2, 28, 29, 29, asphalt[0])
    hline(img, 3, 28, 30, asphalt[1])

    # 2. Single broad indigo book in center (x=10..21, y=9..28; top plane y=9..14 = 30% height)
    rect(draw, 10, 9, 21, 28, navy[0])

    # Back cover board thickness on 3/4 top plane (y=10)
    hline(img, 11, 18, 10, navy[4])
    hline(img, 19, 20, 10, navy[3])

    # Thick cream page block on 3/4 top plane (y=11..13)
    for py in (11, 12, 13):
        px(img, 11, py, navy[5] if py == 11 else navy[4])  # curved spine leather wrap
        for bx in range(12, 21):
            if py == 12:
                c = cream[3] if bx < 18 else cream[2]
            else:
                c = cream[5] if bx < 17 else cream[4]
            px(img, bx, py, c)
        px(img, 21, py, cream[0])

    # Front indigo board top bevel (y=14)
    hline(img, 11, 17, 14, navy[5])
    hline(img, 18, 20, 14, navy[4])

    # Broad front indigo cover face (x=11..20, y=15..27)
    for y in range(15, 28):
        # Raised spine round on left (x=11) + spine hinge groove (x=12)
        px(img, 11, y, navy[4] if y < 22 else navy[3])
        px(img, 12, y, navy[1])
        for x in range(13, 21):
            s = x + y
            if s < 34:
                c = navy[3]
            elif s < 41:
                c = navy[2]
            else:
                c = navy[1]
            px(img, x, y, c)

    # Gold-tooled spine bands
    for by in (17, 21, 25):
        px(img, 11, by, yellow[3])
        px(img, 12, by, yellow[1])

    # Gold embossed central cartouche & corner studs on broad indigo cover
    px(img, 14, 16, yellow[3])
    px(img, 19, 16, yellow[2])
    px(img, 14, 26, yellow[2])
    px(img, 19, 26, yellow[1])

    hline(img, 16, 17, 18, yellow[4])
    vline(img, 15, 19, 22, yellow[3])
    px(img, 15, 19, yellow[4])
    vline(img, 18, 19, 22, yellow[2])
    hline(img, 16, 17, 23, yellow[1])
    px(img, 16, 20, yellow[4])
    px(img, 17, 21, yellow[2])

    # Subtle overhang shadow on book top corners cast by projecting palm crowns
    px(img, 11, 10, navy[2])
    px(img, 12, 11, cream[3])
    px(img, 11, 15, navy[2])
    px(img, 19, 11, cream[2])
    px(img, 20, 11, cream[2])
    px(img, 20, 10, navy[1])

    # 3. Flat sandstone pedestal feet flanking the book (left x=1..9, right x=22..30, y=23..28)
    # Left flat foot
    hline(img, 2, 4, 23, cedar[0])
    px(img, 1, 24, cedar[0])
    hline(img, 2, 4, 24, cedar[6])
    px(img, 1, 25, cedar[0])
    hline(img, 2, 5, 25, cedar[6])
    hline(img, 6, 8, 25, cedar[5])
    px(img, 9, 25, cedar[4])
    for fy, c_l, c_m, c_r in ((26, cedar[4], cedar[3], cedar[2]), (27, cedar[3], cedar[2], cedar[1])):
        px(img, 1, fy, cedar[0])
        hline(img, 2, 4, fy, c_l)
        hline(img, 5, 7, fy, c_m)
        hline(img, 8, 9, fy, c_r)
    hline(img, 1, 9, 28, cedar[0])

    # Right flat foot
    hline(img, 27, 29, 23, cedar[0])
    hline(img, 27, 29, 24, cedar[4])
    px(img, 30, 24, cedar[0])
    hline(img, 22, 24, 25, cedar[4])
    hline(img, 25, 29, 25, cedar[3])
    px(img, 30, 25, cedar[0])
    for fy, c_l, c_m, c_r in ((26, cedar[3], cedar[2], cedar[1]), (27, cedar[2], cedar[1], cedar[1])):
        hline(img, 22, 24, fy, c_l)
        hline(img, 25, 27, fy, c_m)
        hline(img, 28, 29, fy, c_r)
        px(img, 30, fy, cedar[0])
    hline(img, 22, 30, 28, cedar[0])

    # 4. Squat carved sandstone palm trunks & date clusters (y=11..24)
    # Left trunk (x=4..9, waist x=5..9 at y=16..19, flush stone backing rib at x=9)
    for y in range(12, 25):
        x_start = 5 if 16 <= y <= 19 else 4
        px(img, x_start, y, cedar[0])
        px(img, 9, y, cedar[2] if y < 22 else cedar[1])  # L-bookend stone backing slab
        groove = y in (14, 17, 20, 23)
        for tx in range(x_start + 1, 9):
            if groove:
                c = cedar[2] if tx <= 6 else cedar[1]
            else:
                c = cedar[6] if (tx == x_start + 1 and y < 20) else (cedar[5] if tx <= 6 else cedar[3])
            px(img, tx, y, c)

    # Right trunk (x=22..27, waist x=22..26 at y=16..19, flush stone backing rib at x=22)
    for y in range(12, 25):
        x_end = 26 if 16 <= y <= 19 else 27
        px(img, x_end, y, cedar[0])
        px(img, 22, y, cedar[3] if y < 20 else cedar[2])  # L-bookend stone backing slab
        groove = y in (14, 17, 20, 23)
        for tx in range(23, x_end):
            if groove:
                c = cedar[2] if tx == 23 else cedar[1]
            else:
                c = cedar[4] if tx <= 24 else (cedar[3] if tx == 25 else cedar[2])
            px(img, tx, y, c)

    # Sculpted sandstone date clusters tucked under each palm crown (y=11..13)
    date_bunches = [
        # Left outer bunch
        (3, 11, 0), (3, 12, 0), (4, 13, 0),
        (4, 11, 5), (5, 11, 4), (4, 12, 3), (5, 12, 2),
        # Left inner bunch (against book)
        (10, 11, 0), (10, 12, 0), (9, 13, 0),
        (8, 11, 4), (9, 11, 3), (8, 12, 2), (9, 12, 1),
        # Right inner bunch (against book)
        (21, 11, 0), (21, 12, 0), (22, 13, 0),
        (22, 11, 4), (23, 11, 3), (22, 12, 2), (23, 12, 1),
        # Right outer bunch
        (28, 11, 0), (28, 12, 0), (27, 13, 0),
        (26, 11, 4), (27, 11, 2), (26, 12, 2), (27, 12, 1),
    ]
    for dx, dy, c_idx in date_bunches:
        px(img, dx, dy, cedar[c_idx])

    # 5. Carved sandstone palm crowns projecting beyond the book's top corners (y=3..11)
    # Left crown spans x=1..13 (projects 6px above book y=9, out to x=1, and over corner x=10..13)
    left_crown_rows = [
        "..000..000...",  # y=3
        ".06650065540.",  # y=4  (3/4 sunlit top plane)
        "0666535665430",  # y=5  (broad 3/4 top plane + carved frond groove)
        "0655424554320",  # y=6
        ".03654554300.",  # y=7  (lateral frond notch + upper-right frond overhang)
        "065543454320.",  # y=8  (lower front fronds flaring out & over book corner)
        "054432343210.",  # y=9
        "043203203210.",  # y=10 (serrated frond tips)
        ".0210210010..",  # y=11 (drooping tips + shaded crown throat into trunk)
    ]

    # Right crown spans x=18..30 (mirrored silhouette, top-left directional lighting)
    right_crown_rows = [
        "...000..000..",  # y=3
        ".06654005540.",  # y=4  (3/4 top plane, brighter on left frond)
        "0665432554430",  # y=5
        "0554321443320",  # y=6
        ".00554344320.",  # y=7
        ".055432443210",  # y=8
        ".044321332210",  # y=9
        ".043203203210",  # y=10
        "..0202100210.",  # y=11
    ]

    for row_idx, row_str in enumerate(left_crown_rows):
        y = 3 + row_idx
        for col_idx, ch in enumerate(row_str):
            if ch != ".":
                px(img, 1 + col_idx, y, cedar[int(ch)])

    for row_idx, row_str in enumerate(right_crown_rows):
        y = 3 + row_idx
        for col_idx, ch in enumerate(row_str):
            if ch != ".":
                px(img, 18 + col_idx, y, cedar[int(ch)])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-oasis-carpet-beater-frame", (48, 48), build_carpet_beater_frame()),
        ("fa-desert-fig-leaf-basin", (32, 32), build_fig_leaf_basin()),
        ("fa-sandstone-date-bookends", (32, 32), build_sandstone_date_bookends()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()