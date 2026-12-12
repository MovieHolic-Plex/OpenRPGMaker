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


def px(img, x, y, col):
    if col is None:
        return
    w, h = img.size
    ix, iy = int(x), int(y)
    if 0 <= ix < w and 0 <= iy < h:
        img.putpixel((ix, iy), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(int(x1), int(x2) + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(int(y1), int(y2) + 1):
        px(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([int(x1), int(y1), int(x2), int(y2)], fill=col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    opaque = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel {idx}")
        if a == 255:
            opaque += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in palette"
                )
    if opaque == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_cask_end_banjo():
    # 32x48 px: floor stand holding a banjo with a round oak cask end body,
    # broad iron hoop framing pale planks beneath a short dark neck.
    rng = random.Random(101)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    cedar = PAL["cedar"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow on floor under stand
    for y in range(40, 47):
        for x in range(3, 29):
            dl = ((x - 7.0) / 4.2) ** 2 + ((y - 43.8) / 2.6) ** 2
            dr = ((x - 25.0) / 4.2) ** 2 + ((y - 43.8) / 2.6) ** 2
            dc = ((x - 16.0) / 9.5) ** 2 + ((y - 42.2) / 2.5) ** 2
            d = min(dl, dr, dc)
            if d <= 0.62:
                px(img, x, y, ink[0])
            elif d <= 1.0:
                px(img, x, y, pavement[0])

    # 2. Rear/base elements of the wooden floor stand (3/4 top-down view)
    # Upper neck yoke cradling the neck from behind (y=12..16)
    hline(img, 10, 22, 13, wood[0])
    hline(img, 10, 22, 15, wood[0])
    for x in range(11, 22):
        px(img, x, 14, wood[5] if x < 16 else wood[3])
    # Fork prongs curving forward around neck
    for x_p, c_top in ((10, wood[5]), (11, wood[6]), (21, wood[4]), (22, wood[3])):
        px(img, x_p, 12, wood[0])
        px(img, x_p, 13, c_top)
    px(img, 9, 13, wood[0])
    px(img, 9, 14, wood[0])
    px(img, 23, 13, wood[0])
    px(img, 23, 14, wood[0])

    # Rear spine post behind banjo neck/cask
    rect(img, 15, 15, 17, 20, wood[2])
    vline(img, 14, 15, 20, wood[0])
    vline(img, 18, 15, 20, wood[0])

    # Stand rear crossbar on floor (y=34..37)
    hline(img, 8, 24, 34, wood[0])
    hline(img, 8, 16, 35, wood[5])
    hline(img, 17, 24, 35, wood[4])
    hline(img, 8, 16, 36, wood[3])
    hline(img, 17, 24, 36, wood[2])
    hline(img, 8, 24, 37, wood[0])

    # Left and right 3/4 perspective base runners coming forward (y=33..45)
    for y in range(33, 46):
        if y <= 36:
            lx0, lx1 = 6, 9
            rx0, rx1 = 23, 26
        elif y <= 40:
            lx0, lx1 = 5, 9
            rx0, rx1 = 23, 27
        else:
            lx0, lx1 = 4, 8
            rx0, rx1 = 24, 28

        if y == 33 or y == 45:
            hline(img, lx0, lx1, y, wood[0])
            hline(img, rx0, rx1, y, wood[0])
        elif y <= 42:
            # Top plane of wooden runners
            px(img, lx0, y, wood[0])
            px(img, lx1, y, wood[0])
            for x in range(lx0 + 1, lx1):
                px(img, x, y, wood[6] if x == lx0 + 1 and y < 39 else wood[5])
            px(img, rx0, y, wood[0])
            px(img, rx1, y, wood[0])
            for x in range(rx0 + 1, rx1):
                px(img, x, y, wood[4] if x == rx0 + 1 else wood[3])
        else:
            # Front end-grain thickness face of runners (y=43..44)
            px(img, lx0, y, wood[0])
            px(img, lx1, y, wood[0])
            for x in range(lx0 + 1, lx1):
                px(img, x, y, wood[3] if y == 43 else wood[2])
            px(img, rx0, y, wood[0])
            px(img, rx1, y, wood[0])
            for x in range(rx0 + 1, rx1):
                px(img, x, y, wood[2] if y == 43 else wood[1])

    # Horizontal outline capping front transition between top plane and front face
    hline(img, 5, 7, 42, wood[4])
    hline(img, 25, 27, 42, wood[2])

    # 3. 3/4 Cask-End Drum Depth (visible top plane of oak staves + iron hoop rim)
    cx = 16.0
    cy_back = 26.8
    cy_front = 30.5
    rx = 10.2
    ry_back = 9.0
    ry_front = 9.5

    for y in range(17, 37):
        for x in range(5, 28):
            db = math.hypot((x - cx) / rx, (y - cy_back) / ry_back)
            df = math.hypot((x - cx) / rx, (y - cy_front) / ry_front)
            # Only fill the 3/4 cylinder depth wall behind/above the front face
            if db <= 1.0 and df > 0.92 and y < 31:
                if db >= 0.90:
                    # Outline according to stave back edge vs iron band
                    px(img, x, y, floorwood[0] if y <= 19 else steel[0])
                else:
                    # Back half of top rim = oak stave ends; front half = broad iron hoop wrap
                    if y <= cy_back - math.sqrt(max(0.0, 1.0 - ((x - cx) / rx) ** 2)) * ry_back + 2.1:
                        if x in (9, 13, 19, 23):
                            col = floorwood[1]
                        elif x < 16:
                            col = floorwood[5] if x < 13 else floorwood[4]
                        else:
                            col = floorwood[3] if x < 21 else floorwood[2]
                        px(img, x, y, col)
                    else:
                        if x < 13:
                            col = steel[6] if (x in (10, 11) and y <= 21) else steel[5]
                        elif x < 18:
                            col = steel[4]
                        elif x < 22:
                            col = steel[3]
                        else:
                            col = steel[2]
                        px(img, x, y, col)

    # 4. Front Face of Round Oak Cask End: Broad Iron Hoop framing Pale Planks
    for y in range(20, 41):
        for x in range(5, 28):
            nx = (x - cx) / rx
            ny = (y - cy_front) / ry_front
            d = math.hypot(nx, ny)
            if d <= 1.0:
                light = -nx * 0.72 - ny * 0.68
                if d >= 0.90:
                    px(img, x, y, steel[0])
                elif d >= 0.69:
                    # Broad iron hoop (2.2px wide all around)
                    if d < 0.75:
                        # Inner bevel lip framing the recessed pale planks
                        col = steel[1] if light > 0.0 else steel[4]
                    else:
                        if light > 0.52:
                            col = steel[6]
                        elif light > 0.22:
                            col = steel[5]
                        elif light > -0.15:
                            col = steel[4]
                        elif light > -0.48:
                            col = steel[3]
                        else:
                            col = steel[2] if light > -0.75 else steel[1]
                    px(img, x, y, col)
                else:
                    # Pale oak cask-head planks inside the hoop
                    # 3 vertical planks with seams at x=11 and x=21 (clear of center strings 14,16,18)
                    in_hoop_shadow = (d > 0.57) and (nx + ny < -0.15)
                    if x in (11, 21):
                        col = cedar[3] if light >= 0.0 else cedar[2]
                    elif in_hoop_shadow:
                        col = cream[2] if light > 0.1 else cedar[4]
                    elif x in (12, 22) and light > -0.2:
                        col = cream[6] if light > 0.2 else cream[5]
                    else:
                        grain = rng.randint(0, 9)
                        if light > 0.28:
                            col = cream[6] if grain == 0 else cream[5]
                        elif light > -0.18:
                            col = cedar[6] if grain == 1 else cream[4]
                        else:
                            col = cedar[5] if grain < 3 else cream[3]
                    px(img, x, y, col)

    # Rivets along the broad iron hoop
    rivets = [(8, 26, True), (24, 26, False), (7, 31, True), (25, 31, False), (10, 37, True), (22, 37, False)]
    for rx_p, ry_p, bright in rivets:
        px(img, rx_p, ry_p, steel[6] if bright else steel[4])
        px(img, rx_p + 1, ry_p + 1, steel[1])

    # 5. Short Dark Neck, Headstock, Brass Tuning Pegs, Bridge, Tailpiece, Strings
    # Brass tuning pegs on left and right of headstock
    for py in (4, 7):
        # Left peg
        px(img, 9, py, yellow[0])
        px(img, 10, py - 1, yellow[0])
        px(img, 10, py, yellow[5])
        px(img, 11, py, yellow[3])
        px(img, 10, py + 1, yellow[0])
        px(img, 11, py + 1, yellow[1])
        # Right peg
        px(img, 23, py, yellow[0])
        px(img, 22, py - 1, yellow[0])
        px(img, 21, py, yellow[4])
        px(img, 22, py, yellow[2])
        px(img, 21, py + 1, yellow[1])
        px(img, 22, py + 1, yellow[0])

    # Headstock (x=12..20, y=2..9) with visible 3/4 top edge plane
    hline(img, 13, 19, 2, darkwood[0])
    px(img, 12, 3, darkwood[0])
    hline(img, 13, 16, 3, darkwood[5])
    hline(img, 17, 19, 3, darkwood[4])
    px(img, 20, 3, darkwood[0])
    for y in range(4, 9):
        px(img, 12, y, darkwood[0])
        px(img, 13, y, darkwood[4])
        for x in range(14, 19):
            px(img, x, y, darkwood[2])
        px(img, 19, y, darkwood[1])
        px(img, 20, y, darkwood[0])
    # Tuning posts on peghead face
    for px_p, py_p in ((14, 4), (18, 4), (14, 7), (18, 7)):
        px(img, px_p, py_p, yellow[4])

    # Pale bone nut at y=9
    px(img, 13, 9, darkwood[0])
    hline(img, 14, 18, 9, cream[5])
    px(img, 19, 9, darkwood[0])

    # Short dark neck (x=13..19, y=10..22) joining top of cask hoop
    for y in range(10, 22):
        px(img, 13, y, darkwood[0])
        if y in (12, 15, 18, 20):
            # Fret wires
            hline(img, 14, 17, y, steel[4])
            px(img, 18, y, steel[3])
        else:
            px(img, 14, y, darkwood[4])
            px(img, 15, y, darkwood[2])
            px(img, 16, y, darkwood[2])
            px(img, 17, y, darkwood[2])
            px(img, 18, y, darkwood[1])
        px(img, 19, y, darkwood[0])
    # Neck heel cap overlapping upper hoop (y=22)
    px(img, 14, 22, darkwood[0])
    hline(img, 15, 17, 22, darkwood[3])
    px(img, 18, 22, darkwood[0])

    # Dark wood bridge on pale planks (y=33..34, x=12..20) + cast shadow
    hline(img, 13, 20, 35, cedar[3])
    px(img, 12, 33, darkwood[0])
    hline(img, 13, 16, 33, darkwood[5])
    hline(img, 17, 19, 33, darkwood[3])
    px(img, 20, 33, darkwood[0])
    px(img, 12, 34, darkwood[0])
    px(img, 13, 34, darkwood[2])
    px(img, 19, 34, darkwood[1])
    px(img, 20, 34, darkwood[0])

    # Iron tailpiece clamped to bottom of hoop (x=14..18, y=37..40)
    for y in range(37, 40):
        px(img, 14, y, steel[0])
        px(img, 18, y, steel[0])
        for x in range(15, 18):
            px(img, x, y, steel[5] if y == 37 else steel[3])
    hline(img, 14, 18, 40, steel[0])

    # 3 symmetric strings (x=14, 16, 18) from nut down to tailpiece
    for sx in (14, 16, 18):
        for y in range(10, 22):
            px(img, sx, y, steel[5] if y not in (12, 15, 18, 20) else steel[6])
        for y in range(23, 37):
            if y == 33:
                px(img, sx, y, cream[6])
            else:
                px(img, sx, y, pavement[3] if sx == 18 else steel[3])

    # 6. Foreground wooden cradle hooks of the floor stand holding the cask end
    for x0 in (8, 21):
        is_left = x0 < 16
        hline(img, x0 + 1, x0 + 2, 37, wood[0])
        for y in range(38, 43):
            px(img, x0, y, wood[0])
            px(img, x0 + 3, y, wood[0])
            if y == 38:
                px(img, x0 + 1, y, wood[6] if is_left else wood[5])
                px(img, x0 + 2, y, wood[5] if is_left else wood[4])
            elif y <= 40:
                px(img, x0 + 1, y, wood[5] if is_left else wood[4])
                px(img, x0 + 2, y, wood[4] if is_left else wood[3])
            else:
                px(img, x0 + 1, y, wood[4] if is_left else wood[3])
                px(img, x0 + 2, y, wood[3] if is_left else wood[2])
        hline(img, x0 + 1, x0 + 2, 43, wood[0])

    return img


def draw_single_pork_pie(img, x0, y_top, y_bot):
    # Tall straight-sided 8px-wide cylindrical pork pie with pinched golden crown
    floorwood = PAL["floorwood"]
    cha = PAL["cha"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]

    # Straight vertical pastry sides (y_top+3 .. y_bot)
    for y in range(y_top + 2, y_bot):
        px(img, x0, y, floorwood[0])
        px(img, x0 + 7, y, cha[0])
        if y >= y_top + 3:
            overhang = y == y_top + 4
            if y == y_bot - 1:
                cols = [floorwood[3], floorwood[4], floorwood[3], floorwood[2], floorwood[1], cha[1]]
            elif overhang:
                cols = [floorwood[3], floorwood[4], floorwood[3], floorwood[2], floorwood[1], cha[1]]
            else:
                cols = [floorwood[4], floorwood[5], floorwood[4], floorwood[3], floorwood[2], cha[2]]
            for i, col in enumerate(cols):
                px(img, x0 + 1 + i, y, col)

    hline(img, x0 + 1, x0 + 6, y_bot, cha[0])

    # Top 3/4 oval pinched golden crown (y_top .. y_top+3)
    hline(img, x0 + 1, x0 + 6, y_top, yellow[0])
    px(img, x0, y_top + 1, yellow[0])
    px(img, x0 + 7, y_top + 1, cha[0])

    # Back crimped golden collar (alternating bright pinched pleats & glazed folds)
    back_crown = [yellow[5], orange[3], yellow[5], orange[3], yellow[4], yellow[2]]
    for i, col in enumerate(back_crown):
        px(img, x0 + 1 + i, y_top + 1, col)

    # Glazed golden dome center + central dark steam vent hole
    mid_crown = [yellow[4], orange[4], cha[1], orange[4], orange[3], yellow[3]]
    for i, col in enumerate(mid_crown):
        px(img, x0 + 1 + i, y_top + 2, col)

    # Front crimped golden collar overhanging the straight pastry wall
    front_crown = [orange[3], yellow[5], orange[3], yellow[4], orange[2], yellow[4]]
    for i, col in enumerate(front_crown):
        px(img, x0 + 1 + i, y_top + 3, col)


def draw_pork_pie_hamper():
    # 32x32 px: square wicker hamper with its lid folded down the front,
    # revealing three tall straight-sided pies with pinched golden crowns.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    straw = PAL["straw"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    white = PAL["white"]
    coolwhite = PAL["coolwhite"]
    tile = PAL["tile"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow on floor (y=27..30)
    hline(img, 4, 27, 28, pavement[0])
    hline(img, 3, 28, 29, pavement[0])
    hline(img, 5, 26, 29, ink[0])
    hline(img, 5, 26, 30, pavement[0])
    hline(img, 8, 23, 30, ink[0])

    # 2. Square wicker hamper back & side walls in 3/4 top-down perspective (x=3..28, y=2..27)
    # Back braided rim (y=2..4)
    hline(img, 4, 27, 2, straw[0])
    px(img, 3, 3, straw[0])
    px(img, 28, 3, straw[0])
    for x in range(4, 28):
        braid = (x % 3 == 0)
        if x < 16:
            px(img, x, 3, straw[3] if braid else straw[5])
            px(img, x, 4, straw[3])
        else:
            px(img, x, 3, straw[2] if braid else straw[4])
            px(img, x, 4, straw[2])

    # Side walls & 3/4 receding top side rims (y=4..27)
    for y in range(4, 28):
        px(img, 3, y, straw[0])
        px(img, 28, y, straw[0])
        if y <= 16:
            # Left top braided rim (x=4..5) and right top braided rim (x=26..27)
            px(img, 4, y, straw[5] if y % 3 != 0 else straw[3])
            px(img, 5, y, straw[4] if y % 2 == 0 else straw[3])
            px(img, 26, y, straw[3] if y % 2 == 0 else straw[2])
            px(img, 27, y, straw[2] if y % 3 != 0 else straw[1])
        else:
            # Lower hamper side corners peeking behind the folded front lid
            px(img, 4, y, straw[3])
            px(img, 27, y, straw[1])

    # Woven side rope handles at x=1..2 and x=29..30 (y=14..19)
    for hy in range(15, 19):
        px(img, 1, hy, straw[0])
        px(img, 2, hy, straw[4] if hy < 17 else straw[3])
        px(img, 29, hy, straw[2] if hy < 17 else straw[1])
        px(img, 30, hy, straw[0])
    px(img, 2, 14, straw[0])
    px(img, 2, 19, straw[0])
    px(img, 29, 14, straw[0])
    px(img, 29, 19, straw[0])

    # 3. Crisp picnic linen cloth lining inside the square wicker hamper (x=5..26, y=4..16)
    for y in range(4, 17):
        for x in range(5, 27):
            if (x == 5 or x == 26) and y < 14:
                continue
            check = ((x + y) % 3 == 0)
            if y <= 7:
                col = tile[5] if check else white[5]
            elif y <= 12:
                col = coolwhite[2] if check else white[4]
            else:
                col = coolwhite[1] if check else coolwhite[3]
            px(img, x, y, col)

    # Small linen corners folding over front-left and front-right basket edges
    px(img, 5, 15, white[6])
    px(img, 6, 15, white[5])
    px(img, 5, 16, coolwhite[3])
    px(img, 25, 15, white[4])
    px(img, 26, 15, coolwhite[3])
    px(img, 26, 16, coolwhite[2])

    # 4. Three tall straight-sided pork pies with pinched golden crowns
    # Back-left pie (x=5..12, y=3..15) and back-right pie (x=19..26, y=3..15)
    draw_single_pork_pie(img, 5, 3, 15)
    draw_single_pork_pie(img, 19, 3, 15)
    # Front-center pie slightly staggered forward (x=12..19, y=5..17)
    draw_single_pork_pie(img, 12, 5, 17)

    # 5. Front hamper rim & wicker lid folded down the front (x=4..27, y=16..28)
    # Braided front rim crease at y=16..17 (dips slightly at center so all 3 tall pie walls show clearly)
    for x in range(4, 28):
        if x < 12 or x > 19:
            px(img, x, 16, straw[4] if x < 16 else straw[3])
        px(img, x, 17, straw[2] if x >= 16 else straw[3])

    # Lid outer outline hanging down the front (x=4..27, y=17..28)
    vline(img, 4, 17, 27, straw[0])
    vline(img, 27, 17, 27, straw[0])
    hline(img, 4, 27, 28, straw[0])

    # Braided frame of the folded-down lid
    for y in range(18, 28):
        px(img, 5, y, straw[5] if y < 23 else straw[4])
        px(img, 26, y, straw[2] if y < 23 else straw[1])
    for x in range(5, 27):
        px(img, x, 27, straw[3] if (x % 2 == 0 and x < 18) else straw[2])

    # Woven wicker reed basketwork across the folded-down lid face (x=6..25, y=18..26)
    for y in range(18, 27):
        for x in range(6, 26):
            bx = (x - 6) // 2
            by = y - 18
            over = ((bx + by) % 2 == 0)
            lit = (x + y < 39)
            if over:
                col = straw[5] if (lit and y == 18) else (straw[4] if lit else straw[3])
            else:
                col = straw[2] if lit else straw[1]
            px(img, x, y, col)

    # Two dark leather hinge straps joining hamper rim to folded lid (x=8..9 and x=22..23)
    for hx in (8, 22):
        for hy in range(15, 19):
            px(img, hx, hy, darkwood[0] if hy in (15, 18) else darkwood[4])
            px(img, hx + 1, hy, darkwood[0] if hy in (15, 18) else darkwood[2])

    # Upturned leather fastening strap & metal clasp hanging at bottom center of folded lid
    for y in range(24, 29):
        px(img, 14, y, darkwood[0])
        px(img, 17, y, darkwood[0])
        px(img, 15, y, darkwood[4] if y < 27 else steel[6])
        px(img, 16, y, darkwood[2] if y < 27 else steel[3])
    px(img, 15, 28, steel[4])
    px(img, 16, 28, steel[2])
    hline(img, 14, 17, 29, darkwood[0])

    return img


def draw_cart_wheel(img, cx, cy, is_front):
    wood = PAL["wood"]
    steel = PAL["steel"]

    r = 6.0
    for y in range(cy - 8, cy + 8):
        for x in range(cx - 8, cx + 8):
            dist = math.hypot(x - cx, y - cy)
            # 3D tire tread thickness on upper-back edge
            if is_front and y < cy and dist > r + 0.35:
                dist_back = math.hypot(x - cx, y - (cy - 1.0))
                if dist_back <= r + 0.35:
                    if dist_back >= r - 0.55:
                        px(img, x, y, steel[0])
                    else:
                        px(img, x, y, steel[4] if x <= cx else steel[3])
                    continue

            if dist > r + 0.35:
                continue

            lit = (x - cx) + (y - cy) <= 0
            if dist >= 5.35:
                px(img, x, y, steel[0])
            elif dist >= 4.45:
                px(img, x, y, steel[5] if (x < cx and y < cy) else (steel[4] if lit else steel[2]))
            elif dist >= 3.45:
                px(img, x, y, wood[5] if lit else wood[3])
            elif dist >= 1.65:
                dx = abs(x - cx)
                dy = abs(y - cy)
                on_spoke = (dx == 0) or (dy == 0) or (dx == dy)
                if on_spoke:
                    px(img, x, y, wood[4] if lit else wood[2])
                elif dist >= 3.05:
                    px(img, x, y, wood[0])
                # else: leave open transparent spoke window!
            else:
                if dist >= 1.15:
                    px(img, x, y, steel[0])
                else:
                    px(img, x, y, steel[6] if (x <= cx and y <= cy) else steel[3])


def draw_mushroom_stew_bread_cart():
    # 48x32 px: two-wheeled oak cart carrying one hollow oval loaf filled with
    # mushroom stew, with the cut crust lid propped upright against the rear handle.
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    wood = PAL["wood"]
    floorwood = PAL["floorwood"]
    cha = PAL["cha"]
    orange = PAL["orange"]
    cream = PAL["cream"]
    cedar = PAL["cedar"]
    soil = PAL["soil"]
    earth = PAL["earth"]
    kinari = PAL["kinari"]
    stone = PAL["stone"]
    foliage = PAL["foliage"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow under front prop leg, cart, and wheels (y=26..30)
    for y in range(27, 31):
        for x in range(5, 36):
            d_leg = ((x - 8.5) / 3.8) ** 2 + ((y - 28.2) / 1.6) ** 2
            d_whl = ((x - 22.0) / 7.5) ** 2 + ((y - 29.2) / 1.8) ** 2
            d_mid = ((x - 19.0) / 13.0) ** 2 + ((y - 28.0) / 1.5) ** 2
            d = min(d_leg, d_whl, d_mid)
            if d <= 0.58:
                px(img, x, y, ink[0])
            elif d <= 1.0:
                px(img, x, y, pavement[0])

    # 2. Far spoked oak wheel peeking clearly above the rear rail of the cart
    draw_cart_wheel(img, 22, 8, is_front=False)

    # 3. Oak cart bed (3/4 top plane) & rear handle frame
    # Far front skid leg peeking behind
    rect(img, 11, 24, 12, 26, wood[1])
    vline(img, 10, 24, 26, wood[0])
    vline(img, 13, 24, 26, wood[0])
    hline(img, 10, 13, 27, wood[0])

    # Cart rear rail (x=4..38, y=8..10)
    hline(img, 4, 38, 8, wood[0])
    px(img, 4, 9, wood[0])
    hline(img, 5, 26, 9, wood[5])
    hline(img, 27, 37, 9, wood[4])
    px(img, 38, 9, wood[0])
    hline(img, 5, 37, 10, wood[2])

    # Cart bed planked oak floor (x=4..38, y=10..20)
    for y in range(10, 20):
        px(img, 4, y, wood[0])
        px(img, 5, y, wood[5] if y < 16 else wood[4])
        for x in range(6, 37):
            if y in (13, 16, 19):
                col = wood[1]
            else:
                col = wood[4] if x < 20 else wood[3]
            px(img, x, y, col)
        px(img, 37, y, wood[3])
        px(img, 38, y, wood[0])

    # Far rear handle shaft (sloping from (38,9) to (44,7)) + rear push-bar (x=43..45, y=6..19)
    for x in range(38, 45):
        hy = 9 - (x - 38) // 3
        px(img, x, hy - 1, wood[0])
        px(img, x, hy, wood[5])
        px(img, x, hy + 1, wood[3])
        px(img, x, hy + 2, wood[0])

    # Rear cylindrical push-bar handle at x=43..45, y=6..19
    hline(img, 43, 45, 6, wood[0])
    for y in range(7, 19):
        px(img, 43, y, wood[0])
        px(img, 44, y, wood[6] if y < 12 else wood[5])
        px(img, 45, y, wood[4] if y < 13 else wood[3])
        px(img, 46, y, wood[0])
    hline(img, 43, 45, 19, wood[0])

    # 4. Giant Hollow Oval Loaf Filled with Mushroom Stew (x=7..33, y=5..20)
    for y in range(5, 21):
        for x in range(7, 34):
            du = math.hypot((x - 20.0) / 13.0, (y - 11.2) / 6.2)
            dl = math.hypot((x - 20.0) / 12.4, (y - 14.2) / 6.3)
            d = min(du, dl)
            if d <= 1.0:
                if d >= 0.90:
                    px(img, x, y, floorwood[0] if (x + y < 34) else cha[0])
                else:
                    nx = (x - 20.0) / 13.0
                    ny = (y - 12.5) / 7.5
                    light = -nx * 0.55 - ny * 0.75
                    if light > 0.35:
                        col = floorwood[5]
                    elif light > 0.08:
                        col = orange[4] if y < 14 else floorwood[4]
                    elif light > -0.22:
                        col = floorwood[3]
                    elif light > -0.50:
                        col = floorwood[2]
                    else:
                        col = floorwood[1]
                    px(img, x, y, col)

    # Diagonal baker's score slashes on the front crust belly of the loaf (y=16..18)
    for sx in (13, 19, 25):
        px(img, sx, 16, cedar[6])
        px(img, sx + 1, 16, floorwood[1])
        px(img, sx + 1, 17, cedar[5])
        px(img, sx + 2, 17, floorwood[1])
        px(img, sx + 2, 18, floorwood[1])

    # Cut pale bread crumb rim framing the hollowed top opening (x=9..31, y=6..16)
    for y in range(6, 17):
        for x in range(9, 32):
            dc = math.hypot((x - 20.0) / 10.8, (y - 11.1) / 4.6)
            if dc <= 1.0:
                if dc >= 0.88:
                    px(img, x, y, orange[2] if x > 20 else floorwood[3])
                else:
                    lit = (x - 20.0) + (y - 11.0) < 1.0
                    px(img, x, y, cream[6] if (x < 17 and y < 11) else (cream[5] if lit else cream[4]))

    # Hollow cavity inner bread wall & steaming mushroom stew pool (x=11..29, y=8..15)
    for y in range(8, 16):
        for x in range(11, 30):
            ds = math.hypot((x - 20.0) / 9.0, (y - 11.5) / 3.5)
            if ds <= 1.0:
                # Upper inner toasted bread wall above stew meniscus
                ds_stew = math.hypot((x - 20.0) / 8.8, (y - 12.0) / 3.2)
                if ds_stew > 1.0 and y <= 10:
                    px(img, x, y, cream[2] if x < 21 else cedar[4])
                else:
                    # Rich savory mushroom gravy
                    if ds_stew > 0.80 and (y <= 10 or x <= 13):
                        col = soil[1] if y <= 9 else soil[2]
                    elif (x + y) % 5 == 0:
                        col = cha[5]
                    elif x < 20:
                        col = soil[3]
                    else:
                        col = cha[4] if y < 13 else soil[2]
                    px(img, x, y, col)

    # Glossy broth highlights
    px(img, 17, 11, cha[6])
    px(img, 22, 13, cha[6])

    # Distinct mushroom pieces & herb garnish in the stew
    # 1) Left pale T-shaped sliced mushroom (x=13..16, y=10..12)
    px(img, 14, 10, earth[4])
    px(img, 15, 10, earth[3])
    px(img, 13, 11, cream[6])
    px(img, 14, 11, cream[5])
    px(img, 15, 11, cream[5])
    px(img, 16, 11, cream[3])
    px(img, 14, 12, cream[5])
    px(img, 15, 12, cream[3])

    # 2) Back-center plump brown mushroom cap (x=18..21, y=9..11)
    px(img, 19, 9, kinari[4])
    px(img, 20, 9, earth[4])
    px(img, 18, 10, earth[4])
    px(img, 19, 10, earth[3])
    px(img, 20, 10, soil[3])
    px(img, 21, 10, soil[1])
    px(img, 19, 11, cream[4])
    px(img, 20, 11, soil[1])

    # 3) Right sliced white button mushroom (x=23..26, y=11..13)
    px(img, 24, 11, cream[6])
    px(img, 25, 11, cream[5])
    px(img, 23, 12, cream[5])
    px(img, 24, 12, stone[2])
    px(img, 25, 12, cream[4])
    px(img, 26, 12, cream[3])
    px(img, 24, 13, cream[4])

    # 4) Front-mid small chestnut cap (x=17..19, y=13..14)
    px(img, 17, 13, earth[5])
    px(img, 18, 13, earth[3])
    px(img, 19, 13, soil[2])
    px(img, 18, 14, soil[1])

    # 5) Fresh green parsley/chive flecks
    px(img, 16, 10, foliage[5])
    px(img, 21, 12, foliage[5])
    px(img, 22, 12, foliage[3])
    px(img, 15, 13, foliage[4])

    # 5. Cut Crust Lid Propped Upright Against the Rear Handle (x=34..42, y=4..18)
    # Shadow where upright lid rests on cart planks
    hline(img, 34, 38, 18, wood[1])
    hline(img, 34, 37, 19, wood[0])

    # Outer golden-brown domed crust back of the upright lid (leaning right against handle)
    for y in range(4, 19):
        cx_lid = 38.8 - (y - 5.0) * 0.18
        for x in range(34, 44):
            d_dome = math.hypot((x - (cx_lid + 1.5)) / 3.1, (y - 11.3) / 6.8)
            if d_dome <= 1.0:
                if d_dome >= 0.83:
                    px(img, x, y, cha[0])
                else:
                    if y < 9:
                        col = floorwood[5] if x < cx_lid + 2.0 else floorwood[4]
                    elif y < 14:
                        col = floorwood[4] if x < cx_lid + 1.8 else floorwood[3]
                    else:
                        col = floorwood[2]
                    px(img, x, y, col)

    # Top crust knot/handle bump on back of lid
    px(img, 42, 9, floorwood[4])
    px(img, 43, 9, cha[0])
    px(img, 42, 10, floorwood[2])
    px(img, 43, 10, cha[0])

    # Cut pale crumb underside of the propped lid facing front-left toward the loaf
    for y in range(5, 19):
        cx_lid = 38.8 - (y - 5.0) * 0.18
        for x in range(34, 42):
            d_cut = math.hypot((x - (cx_lid - 0.3)) / 2.5, (y - 11.4) / 6.3)
            if d_cut <= 1.0:
                if d_cut >= 0.78:
                    if x <= cx_lid - 1.5:
                        px(img, x, y, floorwood[0])
                    else:
                        px(img, x, y, floorwood[4] if y < 11 else floorwood[2])
                else:
                    if (x, y) in ((38, 8), (37, 11), (37, 14)):
                        col = cream[2]
                    elif y < 10:
                        col = cream[6] if x <= cx_lid else cream[5]
                    elif y < 15:
                        col = cream[5] if x <= cx_lid - 0.5 else cream[4]
                    else:
                        col = cream[3]
                    px(img, x, y, col)

    # Near rear handle shaft overlapping the lower-right front edge (x=38..45, y=16..20)
    for x in range(38, 45):
        hy = 19 - (x - 38) // 3
        px(img, x, hy - 1, wood[0])
        px(img, x, hy, wood[5] if x < 42 else wood[4])
        px(img, x, hy + 1, wood[2])
        px(img, x, hy + 2, wood[0])

    # 6. Cart Front Side-Board, Iron Corner Brackets, Resting Leg, and Foreground Wheel
    hline(img, 5, 25, 20, wood[5])
    hline(img, 26, 37, 20, wood[4])
    px(img, 4, 20, wood[0])
    px(img, 38, 20, wood[0])
    for y in range(21, 24):
        px(img, 4, y, wood[0])
        px(img, 38, y, wood[0])
        for x in range(5, 38):
            if 16 <= x <= 28:
                # Shaded side-board behind foreground wheel spokes
                col = wood[1]
            elif y == 22:
                col = wood[1]
            elif y == 21:
                col = wood[3] if x < 28 else wood[2]
            else:
                col = wood[2] if x < 28 else wood[1]
            px(img, x, y, col)
    hline(img, 4, 38, 24, wood[0])

    # Iron corner brackets on the oak cart bed
    for bx in (5, 36):
        for by in range(20, 24):
            px(img, bx, by, steel[4] if by == 20 else steel[2])
            px(img, bx + 1, by, steel[1] if by == 22 else steel[3])
        px(img, bx, 21, steel[5])

    # Front-left oak resting support leg (x=7..10, y=24..28)
    for y in range(24, 28):
        px(img, 7, y, wood[0])
        px(img, 8, y, wood[4] if y < 27 else steel[3])
        px(img, 9, y, wood[2] if y < 27 else steel[2])
        px(img, 10, y, wood[0])
    hline(img, 7, 10, 28, steel[0])

    # Foreground spoked oak wheel (cx=22, cy=24)
    draw_cart_wheel(img, 22, 24, is_front=True)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tavern-cask-end-banjo", (32, 48), draw_cask_end_banjo()),
        ("fa-pork-pie-hamper", (32, 32), draw_pork_pie_hamper()),
        ("fa-mushroom-stew-bread-cart", (48, 32), draw_mushroom_stew_bread_cart()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()