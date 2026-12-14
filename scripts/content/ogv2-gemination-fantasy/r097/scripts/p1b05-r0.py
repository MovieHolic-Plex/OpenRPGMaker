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


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for shades in PAL.values()
    for rgba in shades
}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            put(img, x, y, col)


def oval_set(cx, cy, rx, ry, w, h):
    pts = set()
    for y in range(h):
        for x in range(w):
            val = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if val <= 1.0:
                pts.add((x, y))
    return pts


def boundary_4(pts):
    b = set()
    for x, y in pts:
        if (
            (x - 1, y) not in pts
            or (x + 1, y) not in pts
            or (x, y - 1) not in pts
            or (x, y + 1) not in pts
        ):
            b.add((x, y))
    return b


def draw_ribbon_reel_seat():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    red = PAL["red"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under stool base and ribbon tail
    sh_pts = oval_set(16.0, 23.2, 12.2, 4.8, w, h)
    sh_inner = oval_set(15.8, 23.0, 10.2, 3.6, w, h)
    for x, y in sh_pts:
        put(img, x, y, asphalt[0])
    for x, y in sh_inner:
        put(img, x, y, pavement[0])

    # Ribbon floor path spans (x -> (y_top, y_bot))
    ribbon_cols = {
        9: (19, 24),
        10: (20, 25),
        11: (20, 25),
        12: (21, 26),
        13: (22, 27),
        14: (23, 28),
        15: (23, 28),
        16: (24, 29),
        17: (24, 29),
        18: (24, 29),
        19: (24, 29),
        20: (23, 28),
        21: (23, 28),
        22: (23, 28),
        23: (24, 29),
        24: (24, 29),
        25: (24, 29),
        26: (24, 29),
        27: (23, 29),
    }
    for rx, (_, yb) in ribbon_cols.items():
        if rx >= 13 and yb + 1 < h:
            put(img, rx, yb + 1, asphalt[0])
    put(img, 28, 30, asphalt[0])
    put(img, 29, 30, asphalt[0])

    # 2. Bottom wooden flange disk (top oval + 2px extruded front rim)
    bot_top = oval_set(15.5, 20.5, 11.6, 4.6, w, h)
    bot_cyl = set(bot_top)
    for dy in (1.0, 2.0):
        bot_cyl |= oval_set(15.5, 20.5 + dy, 11.6, 4.6, w, h)
    bot_out = boundary_4(bot_cyl)
    bot_top_out = boundary_4(bot_top)

    for x, y in bot_cyl:
        if (x, y) in bot_out:
            put(img, x, y, wood[0])
        elif (x, y) not in bot_top:
            # Front cylindrical thickness of bottom disk
            if x <= 7:
                c = wood[3]
            elif x <= 12:
                c = wood[5]
            elif x <= 17:
                c = wood[4]
            elif x <= 21:
                c = wood[3]
            elif x <= 24:
                c = wood[2]
            else:
                c = wood[1]
            put(img, x, y, c)
        else:
            # Top face of bottom wooden flange
            if x <= 10 and y <= 21:
                c = wood[5]
            elif x <= 16:
                c = wood[4]
            elif x <= 21:
                c = wood[3]
            else:
                c = wood[2]
            if (x, y) in bot_top_out and y > 20:
                c = wood[5] if x < 15 else wood[3]
            put(img, x, y, c)
    # Subtle wood grain & core shadow on bottom flange
    for x, y in oval_set(15.8, 20.4, 8.9, 3.5, w, h):
        if (x, y) in bot_top and (x, y) not in bot_out:
            put(img, x, y, wood[1] if x >= 15 else wood[2])
    hline(img, 5, 8, 20, wood[4])
    hline(img, 22, 25, 21, wood[1])

    # 3. Central spool core tightly wound with red bookmark ribbon
    core_pts = set()
    for cy_step in range(11, 21):
        core_pts |= oval_set(15.5, float(cy_step), 8.2, 3.0, w, h)
    core_out = boundary_4(core_pts)
    for x, y in core_pts:
        if (x, y) in core_out:
            put(img, x, y, red[0])
        else:
            # Cylindrical shading + horizontal ribbon winding grooves
            if x <= 9:
                shade = 2
            elif x <= 13:
                shade = 4
            elif x <= 17:
                shade = 3
            elif x <= 20:
                shade = 2
            else:
                shade = 1
            # Curved wrap groove following cylinder contour
            curve_y = y - int(round(1.4 * math.sin(((x - 8) / 15.0) * math.pi)))
            if curve_y % 3 == 0:
                shade = max(1, shade - 1)
            if y <= 16:
                # Overhang shadow under top wooden disk
                shade = max(0, shade - 2)
            put(img, x, y, red[shade])

    # 4. Broad top wooden disk of the reel (y=4..17)
    top_disk = oval_set(15.5, 9.5, 11.6, 5.2, w, h)
    top_cyl = set(top_disk)
    for dy in (1.0, 2.0):
        top_cyl |= oval_set(15.5, 9.5 + dy, 11.6, 5.2, w, h)
    top_out = boundary_4(top_cyl)
    top_rim_b = boundary_4(top_disk)

    for x, y in top_cyl:
        if (x, y) in top_out:
            put(img, x, y, wood[0])
        elif (x, y) not in top_disk:
            # Front cylindrical edge of top disk
            if x <= 7:
                c = wood[3]
            elif x <= 10:
                c = wood[5]
            elif x <= 13:
                c = wood[6]
            elif x <= 18:
                c = wood[4]
            elif x <= 22:
                c = wood[3]
            elif x <= 25:
                c = wood[2]
            else:
                c = wood[1]
            # Wood plank grain tick
            if (x + y) % 7 == 0 and 8 <= x <= 23:
                c = wood[3] if x < 16 else wood[1]
            put(img, x, y, c)
        else:
            # Exposed wooden rim around the blue cushion
            dist_tl = math.hypot((x - 10.0) / 11.0, (y - 6.0) / 6.0)
            if dist_tl < 0.75:
                c = cedar[5]
            elif dist_tl < 1.15:
                c = wood[5]
            elif dist_tl < 1.55:
                c = wood[4]
            else:
                c = wood[3] if x < 21 else wood[2]
            if (x, y) in top_rim_b and y >= 11:
                c = wood[5] if x < 15 else (wood[3] if x < 22 else wood[2])
            put(img, x, y, c)

    # 5. Plump blue padded seat cushion on top of the broad wooden disk
    pad_base = oval_set(15.5, 8.8, 9.8, 4.3, w, h)
    pad_dome = oval_set(15.5, 7.6, 9.6, 4.2, w, h) | pad_base
    pad_out = boundary_4(pad_dome)

    for x, y in pad_dome:
        if (x, y) in pad_out:
            # Outline blue fabric with darkest blue/navy shade
            if y >= 11 and x >= 17:
                put(img, x, y, navy[0])
            else:
                put(img, x, y, blue[0])
        else:
            # Smooth 3/4 top-left pillow shading
            d = math.hypot((x - 12.0) / 8.5, (y - 5.6) / 3.8)
            if d < 0.36:
                c = blue[5]
            elif d < 0.78:
                c = blue[4]
            elif d < 1.18:
                c = blue[3]
            elif d < 1.52:
                c = blue[2]
            else:
                c = blue[1]
            put(img, x, y, c)

    # Upholstered button tufts on the blue seat cushion
    for tx, ty in ((12, 6), (19, 6), (12, 9), (19, 9)):
        put(img, tx, ty, blue[1])
        put(img, tx - 1, ty, blue[2] if tx > 15 else blue[3])
        put(img, tx, ty - 1, blue[5] if tx < 15 and ty < 8 else blue[4])
    # Center subtle stitch cross
    put(img, 15, 7, blue[2])
    put(img, 16, 8, blue[2])

    # 6. Single wide red bookmark ribbon unwinding across the floor
    # Cast slight shadow onto bottom wooden flange where ribbon drapes over
    put(img, 8, 22, wood[1])
    put(img, 8, 23, wood[1])
    put(img, 14, 22, wood[1])

    for rx, (yt, yb) in ribbon_cols.items():
        for ry in range(yt, yb + 1):
            if ry == yt or ry == yb:
                # Top & bottom ribbon borders
                if rx <= 11 and ry == yt:
                    put(img, rx, ry, red[1])
                else:
                    put(img, rx, ry, red[0])
            else:
                # Satin sheen over flange arch (x=10..13) and floor ripple (x=20..22)
                if 10 <= rx <= 13:
                    c = red[5] if ry == yt + 1 else red[4]
                elif 14 <= rx <= 16:
                    c = red[2] if ry >= yb - 1 else red[3]
                elif 20 <= rx <= 22:
                    c = red[5] if ry <= yt + 2 else red[4]
                elif rx == 27 and ry == 26:
                    # Tip of swallowtail V-notch
                    c = red[0]
                else:
                    c = red[4] if ry <= yt + 2 else red[3]
                put(img, rx, ry, c)
    # Left border of ribbon drape over flange
    vline(img, 9, 21, 24, red[0])

    # Forked swallowtail V-notch bookmark end at x=28..30
    # Upper prong
    put(img, 28, 23, red[0])
    put(img, 28, 24, red[4])
    put(img, 28, 25, red[0])
    put(img, 29, 23, red[0])
    put(img, 29, 24, red[3])
    put(img, 29, 25, red[0])
    put(img, 30, 23, red[0])
    put(img, 30, 24, red[0])

    # Lower prong
    put(img, 28, 27, red[0])
    put(img, 28, 28, red[3])
    put(img, 28, 29, red[0])
    put(img, 29, 28, red[0])
    put(img, 29, 29, red[2])
    put(img, 29, 30, red[0])
    put(img, 30, 29, red[0])
    put(img, 30, 30, asphalt[0])

    return img


def draw_upright_blue_book(img, x1, x2, y_top, y_bot, ramp, top_depth=3, band_ys=()):
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    # 3/4 top plane of upright book: y_top .. y_top + top_depth
    y_spine_top = y_top + top_depth
    # Outer left/right/top/bottom outline
    hline(img, x1, x2, y_top, ramp[0])
    hline(img, x1, x2, y_bot, ramp[0])
    vline(img, x1, y_top, y_bot, ramp[0])

    # Top plane showing pale page edges wrapped by blue boards
    for y in range(y_top + 1, y_spine_top):
        for x in range(x1 + 1, x2 + 1):
            if x == x2:
                put(img, x, y, ramp[0])
            else:
                put(img, x, y, cream[5] if y == y_top + 1 else cream[4])
    # Front spine separation ridge
    hline(img, x1 + 1, x2 - 1, y_spine_top, ramp[4])
    put(img, x2, y_spine_top, ramp[0])

    # Front spine face
    for y in range(y_spine_top + 1, y_bot):
        for x in range(x1 + 1, x2 + 1):
            if x == x2 and (x2 - x1) >= 2:
                # Right spine crease
                c = ramp[1] if y < y_bot - 1 else ramp[0]
            elif x == x1 + 1:
                c = ramp[4] if y < y_spine_top + 3 else ramp[3]
            else:
                c = ramp[3] if y < y_spine_top + 4 else ramp[2]
            put(img, x, y, c)

    # Gold/cream spine bands
    for by in band_ys:
        if y_spine_top < by < y_bot:
            for x in range(x1 + 1, max(x1 + 2, x2)):
                put(img, x, by, yellow[4] if x == x1 + 1 else yellow[3])


def draw_flat_red_volume(img, x1, y1, x2, y2, ramp, has_emblem=False):
    # Broad flat book in 3/4 view:
    # Top cover plane: y1 .. y2 - 2
    # Front page block + bottom cover lip: y2 - 1 .. y2
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    y_cover_bot = y2 - 2

    # Outline
    hline(img, x1, x2, y1, ramp[0])
    hline(img, x1, x2, y2, ramp[0])
    vline(img, x1, y1, y2, ramp[0])
    vline(img, x2, y1, y2, ramp[0])

    # Broad flat top cover
    for y in range(y1 + 1, y_cover_bot + 1):
        for x in range(x1 + 1, x2):
            if x == x1 + 1:
                # Rounded left spine edge
                c = ramp[4] if y <= y1 + 2 else ramp[3]
            elif y == y1 + 1 and x <= x1 + 5:
                c = ramp[5] if len(ramp) > 5 else ramp[4]
            elif x + y <= x1 + y1 + 7:
                c = ramp[4]
            elif y == y_cover_bot:
                # Front cover bevel above page block
                c = ramp[2]
            else:
                c = ramp[3]
            put(img, x, y, c)

    # Gold spine ribs on left spine & optional cover emblem
    put(img, x1 + 1, y1 + 2, yellow[4])
    if y_cover_bot - y1 >= 3:
        put(img, x1 + 1, y_cover_bot - 1, yellow[3])
    if has_emblem:
        cx = (x1 + x2) // 2
        cy = (y1 + 1 + y_cover_bot) // 2
        put(img, cx, cy, yellow[4])
        put(img, cx + 1, cy, yellow[3])

    # Front & right cream page block (y2 - 1) above lower red board edge
    for x in range(x1 + 2, x2):
        put(img, x, y2 - 1, cream[5] if x < (x1 + x2) // 2 + 1 else cream[4])
    # Spine curves down at left front corner
    put(img, x1 + 1, y2 - 1, ramp[2])
    # Right side page thickness peeking inside right border
    for y in range(y1 + 2, y2):
        put(img, x2 - 1, y, cream[4] if y < y2 - 1 else cream[3])
    put(img, x2, y2 - 1, cream[0])


def draw_bent_book_shelf():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    tile = PAL["tile"]
    red = PAL["red"]
    maple = PAL["maple"]
    aka = PAL["aka"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Opaque contact shadow following the low zigzag footprint
    # Left taller arm base at y=25, middle Z-step y=25..29, right lower arm base at y=29
    rect(img, 2, 25, 22, 26, asphalt[0])
    hline(img, 4, 20, 25, pavement[0])
    for i in range(5):
        rect(img, 20 + i, 25 + i, 25 + i, 26 + i, asphalt[0])
    rect(img, 24, 29, 45, 30, asphalt[0])
    hline(img, 26, 43, 29, pavement[0])

    # 2. TALLER LEFT OAK ARM (x=2..21, y=4..25)
    # Back oak bookstop rail & top plank lip (3/4 top plane y=4..8)
    rect(img, 2, 4, 22, 25, wood[0])
    # Left oak side post top plane (x=3..4, y=5..9) & front face (y=10..24)
    rect(img, 3, 5, 4, 9, wood[5])
    put(img, 3, 5, cedar[5])
    hline(img, 3, 4, 10, wood[6])
    rect(img, 3, 11, 4, 24, wood[4])
    vline(img, 4, 12, 24, wood[3])

    # Back top rail across taller shelf behind books (x=5..20, y=4..7)
    hline(img, 5, 20, 4, wood[0])
    hline(img, 5, 20, 5, wood[5])
    hline(img, 5, 20, 6, wood[4])
    hline(img, 5, 20, 7, wood[2])

    # Upper oak shelf deck under upright blue books (x=5..20, y=11..16)
    rect(img, 5, 11, 20, 14, wood[4])
    hline(img, 5, 20, 15, wood[5])
    hline(img, 5, 12, 15, cedar[4])
    hline(img, 5, 20, 16, wood[0])

    # Lower open oak shelf bay on taller arm (x=5..20, y=17..23)
    rect(img, 5, 17, 20, 21, wood[2])
    hline(img, 5, 20, 17, wood[1])
    hline(img, 5, 20, 18, wood[1])
    # Vertical oak back-panel plank grooves
    for px in (8, 12, 16):
        vline(img, px, 18, 21, wood[1])
    # Lit lower oak shelf floor inside bay
    hline(img, 5, 20, 22, wood[3])
    hline(img, 5, 16, 23, wood[4])
    hline(img, 17, 20, 23, wood[3])
    # Bottom oak plinth + recessed kickspace between feet
    hline(img, 3, 20, 24, wood[3])
    hline(img, 2, 7, 25, wood[0])
    hline(img, 8, 16, 24, wood[0])
    hline(img, 8, 16, 25, asphalt[0])
    hline(img, 17, 21, 25, wood[0])

    # 3. UPRIGHT BLUE BOOKS ON TALLER ARM (x=5..20, standing on upper shelf deck)
    draw_upright_blue_book(img, 5, 7, 3, 14, blue, top_depth=3, band_ys=(8, 12))
    draw_upright_blue_book(img, 8, 10, 5, 14, navy, top_depth=3, band_ys=(10,))
    draw_upright_blue_book(img, 10, 13, 2, 14, blue, top_depth=3, band_ys=(7, 11))
    draw_upright_blue_book(img, 13, 15, 4, 14, tile, top_depth=3, band_ys=(9, 12))
    draw_upright_blue_book(img, 15, 18, 3, 14, navy, top_depth=3, band_ys=(8, 11))
    draw_upright_blue_book(img, 18, 20, 4, 14, blue, top_depth=3, band_ys=(9,))
    # Contact shadow of blue books on upper shelf front lip
    hline(img, 6, 19, 15, wood[3])
    hline(img, 5, 8, 15, wood[4])

    # 4. CENTER ZIGZAG OAK JOINT (x=20..26) stepping diagonally forward AND down
    # Center-back oak post flanking the upright blue books (x=20..22, y=5..25)
    hline(img, 20, 22, 4, wood[0])
    rect(img, 21, 5, 22, 9, wood[5])
    hline(img, 21, 22, 10, wood[6])
    rect(img, 21, 11, 22, 24, wood[3])
    vline(img, 22, 5, 10, wood[0])

    # Diagonal middle Z-return shelf wing stepping forward (y+4) and down (y_top 9 -> 13)
    for step in range(4):
        sx = 21 + step
        sy_top = 8 + step
        sy_front = 14 + step
        sy_bot = 25 + step
        vline(img, sx, sy_top, sy_bot, wood[0])
        vline(img, sx + 2, sy_top, sy_bot, wood[0])
        put(img, sx + 1, sy_top, wood[0])
        # Angled oak top plane of Z-joint
        for ty in range(sy_top + 1, sy_front):
            put(img, sx + 1, ty, cedar[5] if ty == sy_top + 1 else wood[5])
        put(img, sx + 1, sy_front, wood[6])
        # Front oak riser face of Z-joint
        for fy in range(sy_front + 1, sy_bot):
            put(img, sx + 1, fy, wood[3] if fy < sy_bot - 2 else wood[2])
        put(img, sx + 1, sy_bot, wood[0])

    # 5. LOWER RIGHT OAK ARM (x=24..45, y=13..29)
    rect(img, 24, 13, 45, 29, wood[0])

    # Broad 3/4 oak top plane of lower arm (x=25..44, y=14..19)
    for y in range(14, 20):
        for x in range(25, 45):
            if y == 14:
                c = wood[5] if x < 38 else wood[4]
            elif y == 19:
                c = cedar[4] if x < 35 else wood[5]
            else:
                c = wood[5] if (x + y * 3) % 11 != 0 else wood[4]
                if x >= 40:
                    c = wood[4]
            put(img, x, y, c)

    # Raised right oak end-cheek lip (x=43..44, y=12..19) matching left carpentry
    hline(img, 43, 45, 11, wood[0])
    vline(img, 42, 12, 18, wood[0])
    vline(img, 45, 12, 29, wood[0])
    rect(img, 43, 12, 44, 16, wood[5])
    hline(img, 43, 44, 17, wood[6])
    rect(img, 43, 18, 44, 28, wood[3])
    vline(img, 44, 19, 28, wood[2])

    # Front oak fascia of lower arm top board (y=20..21)
    hline(img, 25, 42, 20, wood[4])
    hline(img, 25, 33, 20, wood[5])
    hline(img, 27, 42, 21, wood[0])

    # Left front corner post of lower arm (x=25..26, y=20..28)
    rect(img, 25, 20, 26, 28, wood[4])
    vline(img, 26, 21, 28, wood[3])
    vline(img, 27, 21, 28, wood[0])

    # Open lower oak shelf bay on right arm (x=28..42, y=22..27)
    rect(img, 28, 22, 42, 25, wood[2])
    hline(img, 28, 42, 22, wood[1])
    hline(img, 28, 42, 23, wood[1])
    for px in (31, 35, 39):
        vline(img, px, 23, 25, wood[1])
    # Lit bottom shelf board of lower arm
    hline(img, 28, 42, 26, wood[3])
    hline(img, 28, 38, 27, wood[4])
    hline(img, 39, 42, 27, wood[3])
    vline(img, 42, 21, 27, wood[0])

    # Bottom plinth & feet of lower arm (y=28..29)
    hline(img, 25, 44, 28, wood[3])
    hline(img, 24, 29, 29, wood[0])
    hline(img, 30, 39, 28, wood[0])
    hline(img, 30, 39, 29, asphalt[0])
    hline(img, 40, 45, 29, wood[0])

    # 6. THREE BROAD RED VOLUMES LYING FLAT ON THE LOWER ARM
    # Subtle contact shadows of flat volumes on the oak top plane
    hline(img, 27, 35, 19, wood[3])
    hline(img, 36, 43, 19, wood[3])

    # Volume 1 (bottom-left broad red folio lying flat on oak top: x=26..34, y=13..18)
    draw_flat_red_volume(img, 26, 13, 34, 18, maple, has_emblem=False)

    # Volume 2 (stacked flat atop Volume 1, shifted 1px right & 4px up: x=27..35, y=9..15)
    hline(img, 27, 34, 16, maple[1])  # Cast shadow onto Volume 1
    draw_flat_red_volume(img, 27, 9, 35, 15, red, has_emblem=True)

    # Volume 3 (broad red volume lying flat beside them on the right: x=36..43, y=12..18)
    draw_flat_red_volume(img, 36, 12, 43, 18, aka, has_emblem=True)

    return img


def draw_inkwell_washstand():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    white = PAL["white"]
    coolwhite = PAL["coolwhite"]
    glass = PAL["glass"]
    ink = PAL["ink"]
    kuro = PAL["kuro"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow on floor under washstand legs
    sh_pts = oval_set(15.5, 28.5, 12.6, 2.3, w, h)
    for x, y in sh_pts:
        put(img, x, y, asphalt[0])
    hline(img, 6, 25, 28, pavement[0])

    # 2. SQUAT OAK WASHSTAND (x=3..28, y=10..29)
    # Back gallery rail behind tabletop (x=5..26, y=10..11)
    hline(img, 5, 26, 9, wood[0])
    hline(img, 5, 26, 10, wood[5])
    vline(img, 4, 10, 11, wood[0])
    vline(img, 27, 10, 11, wood[0])

    # Back legs & lower undertier oak shelf (drawn before front legs)
    # Back-left leg (x=7..8, y=22..27) and back-right leg (x=23..24, y=22..27)
    rect(img, 7, 22, 8, 27, wood[1])
    vline(img, 6, 22, 27, wood[0])
    rect(img, 23, 22, 24, 27, wood[1])
    vline(img, 25, 22, 27, wood[0])

    # Lower oak undertier shelf between legs (x=6..25, y=24..27)
    hline(img, 6, 25, 23, wood[0])
    rect(img, 6, 24, 25, 26, wood[3])
    hline(img, 6, 25, 24, wood[2])
    hline(img, 7, 17, 26, wood[4])
    hline(img, 6, 25, 27, wood[0])
    # Tiny spilled ink drop on lower oak shelf
    put(img, 14, 25, ink[0])
    put(img, 15, 25, ink[1])

    # Broad 3/4 oak washstand tabletop (x=3..28, y=11..18)
    rect(img, 3, 11, 28, 18, wood[0])
    for y in range(12, 18):
        for x in range(4, 28):
            if y == 12 and x < 20:
                c = cedar[5]
            elif x < 11 and y < 16:
                c = wood[6]
            elif x < 21:
                c = wood[5] if (x + y * 2) % 9 != 0 else wood[4]
            else:
                c = wood[4] if y < 16 else wood[3]
            put(img, x, y, c)
    # Bright front-left tabletop bevel (y=18)
    hline(img, 4, 18, 18, cedar[4])
    hline(img, 19, 27, 18, wood[4])

    # Front oak apron with drawer & brass knob (x=4..27, y=19..22)
    rect(img, 4, 19, 27, 22, wood[0])
    rect(img, 5, 19, 26, 21, wood[3])
    vline(img, 5, 19, 21, wood[4])
    vline(img, 26, 19, 21, wood[2])
    # Recessed drawer panel (x=8..23, y=19..21)
    hline(img, 8, 23, 19, wood[1])
    rect(img, 8, 20, 23, 21, wood[4])
    hline(img, 18, 23, 20, wood[3])
    hline(img, 18, 23, 21, wood[2])
    # Small brass drawer pull
    put(img, 15, 20, yellow[5])
    put(img, 16, 20, yellow[3])

    # Squat front oak legs (left x=4..6, right x=25..27, y=22..29)
    rect(img, 4, 22, 6, 29, wood[0])
    vline(img, 5, 22, 28, wood[5])
    vline(img, 6, 22, 28, wood[3])
    put(img, 5, 22, wood[3])

    rect(img, 25, 22, 27, 29, wood[0])
    vline(img, 25, 22, 28, wood[3])
    vline(img, 26, 22, 28, wood[2])
    put(img, 26, 22, wood[1])

    # 3. PALE OVAL PORCELAIN BASIN ON THE WASHSTAND (x=5..26, y=7..17)
    # Basin contact shadow on oak tabletop
    for x, y in oval_set(15.8, 15.6, 10.2, 2.8, w, h):
        if 4 <= x <= 27 and 13 <= y <= 17:
            put(img, x, y, wood[2] if x < 14 else wood[1])

    # Exterior lower bowl curve (tapered base oval + rim oval)
    basin_rim = oval_set(15.5, 11.0, 10.5, 4.2, w, h)
    basin_mid = oval_set(15.5, 12.4, 9.8, 4.0, w, h)
    basin_low = oval_set(15.5, 13.6, 8.6, 3.6, w, h)
    basin_all = basin_rim | basin_mid | basin_low
    basin_out = boundary_4(basin_all)
    basin_rim_out = boundary_4(basin_rim)

    for x, y in basin_all:
        if (x, y) in basin_out:
            put(img, x, y, white[0])
        elif (x, y) not in basin_rim:
            # Exterior sloped porcelain belly of the oval basin
            if x <= 9:
                c = white[4]
            elif x <= 14:
                c = white[5]
            elif x <= 19:
                c = white[3]
            elif x <= 22:
                c = white[2]
            else:
                c = white[1]
            put(img, x, y, c)
        else:
            # Pale broad porcelain top rim
            if x + y <= 23:
                c = white[6]
            elif x <= 18:
                c = white[5]
            else:
                c = white[4]
            if (x, y) in basin_rim_out and y >= 13:
                c = white[6] if x < 14 else (white[4] if x < 21 else white[3])
            put(img, x, y, c)

    # Concave interior hollow of the pale oval basin
    basin_inner = oval_set(15.5, 11.2, 8.2, 2.9, w, h)
    basin_inner_b = boundary_4(basin_inner)
    for x, y in basin_inner:
        if (x, y) in basin_inner_b and y <= 10:
            put(img, x, y, coolwhite[1])
        elif x <= 13 and y <= 11:
            # Top-left inner wall shaded beneath rim lip
            put(img, x, y, coolwhite[2])
        elif x >= 18:
            # Inner-right bowl wall catching top-left light
            put(img, x, y, white[5] if y >= 11 else white[4])
        else:
            put(img, x, y, coolwhite[3])

    # Dark black-violet ink pooled inside the left/bottom of the pale basin
    for x, y in oval_set(13.2, 12.2, 4.8, 1.6, w, h):
        if (x, y) in basin_inner:
            put(img, x, y, ink[0] if x < 15 else ink[1])
    put(img, 10, 12, ink[2])

    # 4. LARGE SQUARE INKWELL TIPPED INTO BASIN, BROAD BLACK MOUTH FACING FORWARD OVER RIM
    # Square glass block body tilted forward:
    # Rear-top tilted square facet (x=10..21, y=2..6) + side square walls + front square shoulder (x=10..21, y=6..15)
    draw = ImageDraw.Draw(img)

    # Outer silhouette of the tipped square glass inkwell block
    # Back-top edge at y=2 (x=12..19), widening along square perspective edges to front square shoulder (x=10..21, y=6..14)
    poly_glass = [
        (12, 2),
        (19, 2),
        (21, 5),
        (21, 13),
        (19, 15),
        (12, 15),
        (10, 13),
        (10, 5),
    ]
    draw.polygon(poly_glass, fill=glass[2], outline=glass[0])

    # Tilted top-back square facet (y=3..5, x=12..19) catching bright top-left light
    rect(img, 12, 3, 19, 5, glass[5])
    hline(img, 12, 16, 3, glass[6])
    put(img, 12, 4, glass[6])
    hline(img, 17, 19, 5, glass[4])

    # Crisp square ridge where tilted top plane meets front square face (y=6)
    hline(img, 11, 17, 6, glass[6])
    hline(img, 18, 20, 6, glass[4])

    # Left bevel wall of square inkwell (x=11, y=5..13) - lit
    vline(img, 11, 5, 13, glass[5])
    put(img, 11, 5, glass[6])
    put(img, 11, 13, glass[4])

    # Right bevel wall of square inkwell (x=20, y=5..13) - shaded with dark ink inside base
    vline(img, 20, 5, 9, glass[2])
    vline(img, 20, 10, 13, glass[1])

    # Front square shoulder face (x=12..19, y=7..14) leaning forward over the basin rim
    for y in range(7, 15):
        for x in range(12, 20):
            if x + y <= 21:
                c = glass[5]
            elif x <= 15 and y <= 11:
                c = glass[4]
            elif x >= 18 or y >= 13:
                c = glass[1]
            else:
                c = glass[3]
            put(img, x, y, c)
    # Sharp square glass corner highlights on front shoulder
    put(img, 12, 7, glass[6])
    put(img, 19, 7, glass[4])
    put(img, 12, 14, glass[3])

    # Protruding square/rounded neck collar overhanging the front porcelain rim (x=12..19, y=8..15)
    rect(img, 12, 8, 19, 15, glass[0])
    # Chiseled corner pixels of thick mouth rim so collar reads crisp & bold
    put(img, 12, 8, glass[4])
    put(img, 19, 8, glass[2])
    # Bright glass lip ring framing the broad black mouth
    hline(img, 13, 18, 8, glass[5])
    hline(img, 13, 15, 8, glass[6])
    vline(img, 12, 9, 14, glass[5])
    vline(img, 19, 9, 14, glass[1])
    hline(img, 13, 18, 15, glass[1])
    put(img, 12, 15, white[2])
    put(img, 19, 15, white[1])

    # BROAD BLACK MOUTH FACING FORWARD OVER THE RIM (x=13..18, y=9..14 -> 6x6 dark opening)
    rect(img, 13, 9, 18, 14, kuro[0])
    # Subtle inner depth rim inside the black mouth
    hline(img, 14, 17, 9, ink[0])
    vline(img, 13, 10, 13, ink[0])
    put(img, 17, 13, ink[1])
    put(img, 18, 12, ink[1])
    put(img, 18, 13, ink[1])

    # Thick glossy black ink spilling/dripping from the broad mouth down over the pale basin front rim
    hline(img, 14, 16, 15, kuro[0])
    put(img, 15, 16, kuro[0])
    put(img, 16, 16, ink[0])
    put(img, 15, 17, ink[0])
    put(img, 14, 15, ink[2])  # Wet ink meniscus glint on the rim lip

    # Cast shadow of overhanging inkwell mouth onto the pale basin exterior
    put(img, 13, 16, white[1])
    put(img, 17, 16, white[1])
    put(img, 18, 16, white[1])

    return img


def validate_sprite(img, sprite_id, expected_size):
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
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
            if a == 0 and (r != 0 or g != 0 or b != 0):
                img.putpixel((x, y), (0, 0, 0, 0))


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-ribbon-reel-seat", (32, 32), draw_ribbon_reel_seat()),
        ("fa-library-bent-book-shelf", (48, 32), draw_bent_book_shelf()),
        ("fa-library-inkwell-washstand", (32, 32), draw_inkwell_washstand()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()