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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {rgba[:3] for cols in PAL.values() for rgba in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"{sprite_id}: disallowed RGB {(r, g, b)} at ({x},{y})")


def draw_boot_topped_staff_bin():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    cha = PAL["cha"]
    dw = PAL["darkwood"]
    fw = PAL["floorwood"]
    ced = PAL["cedar"]
    stw = PAL["straw"]
    crm = PAL["cream"]
    yel = PAL["yellow"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under heel and forward-pointing toe
    hline(img, 6, 12, 41, pav[0])
    hline(img, 5, 13, 42, asp[0])
    px(img, 5, 42, pav[0])
    hline(img, 9, 26, 43, pav[0])
    hline(img, 9, 27, 44, asp[0])
    px(img, 9, 44, pav[0])
    px(img, 27, 44, pav[0])
    hline(img, 10, 26, 45, asp[0])
    px(img, 10, 45, pav[0])
    px(img, 26, 45, pav[0])
    hline(img, 13, 24, 46, pav[0])

    # 2. Back rim of tall leather boot cuff & dark hollow interior
    hline(img, 8, 19, 16, cha[0])
    hline(img, 6, 21, 17, cha[0])
    hline(img, 8, 13, 17, dw[1])
    hline(img, 14, 19, 17, dw[2])

    for y in range(18, 22):
        px(img, 5, y, cha[0])
        px(img, 6, y, cha[2])
        hline(img, 7, 13, y, dw[0])
        hline(img, 14, 20, y, dw[1])
        px(img, 21, y, cha[3])
        px(img, 22, y, cha[0])
    # Inner right rim catchlight
    hline(img, 15, 19, 18, dw[2])

    # Side boot pull-straps (ears)
    vline(img, 4, 18, 20, cha[0])
    px(img, 5, 17, cha[0])
    px(img, 5, 18, cha[5])
    px(img, 5, 19, cha[4])
    px(img, 5, 20, cha[0])

    vline(img, 23, 18, 20, cha[0])
    px(img, 22, 17, cha[0])
    px(img, 22, 18, cha[3])
    px(img, 22, 19, cha[2])
    px(img, 22, 20, cha[0])

    # 3. Three stout walking sticks emerging from inside the boot cuff

    # Stick 2 (center-back, tallest, amber floorwood, hooked crook curving left)
    for y in range(4, 23):
        px(img, 13, y, fw[0])
        px(img, 14, y, fw[5])
        px(img, 15, y, fw[3])
        px(img, 16, y, fw[0])
    # Subtle wood grain knots on center shaft
    for ky in (7, 11, 15, 19):
        px(img, 14, ky, fw[4])
        px(img, 15, ky + 1, fw[2])

    # Hook arch for Stick 2 (y=1..6, x=8..16, inner hole x=11..12)
    hline(img, 10, 14, 1, fw[0])
    row2 = [(9, fw[0]), (10, fw[5]), (11, fw[5]), (12, fw[4]), (13, fw[4]), (14, fw[3]), (15, fw[0])]
    for x, c in row2:
        px(img, x, 2, c)
    row3 = [(8, fw[0]), (9, fw[5]), (10, fw[4]), (11, fw[0]), (12, fw[0]), (13, fw[4]), (14, fw[4]), (15, fw[3]), (16, fw[0])]
    for x, c in row3:
        px(img, x, 3, c)
    for x, c in [(8, fw[0]), (9, fw[4]), (10, fw[2])]:
        px(img, x, 4, c)
    for x, c in [(8, fw[0]), (9, fw[3]), (10, fw[0])]:
        px(img, x, 5, c)
    px(img, 9, 6, fw[0])

    # Stick 1 (front-left, leaning slightly left, warm cedar, hooked crook curving left)
    for y in range(10, 23):
        if y <= 13:
            sx = 6
        elif y <= 17:
            sx = 7
        else:
            sx = 8
        px(img, sx, y, ced[0])
        px(img, sx + 1, y, ced[6] if y < 14 else ced[5])
        px(img, sx + 2, y, ced[4] if y < 18 else ced[3])
        px(img, sx + 3, y, ced[0])
    px(img, 8, 12, ced[3])
    px(img, 9, 16, ced[2])

    # Hook arch for Stick 1 (y=7..12, x=1..9, inner hole x=4..5)
    hline(img, 3, 7, 7, ced[0])
    for x, c in [(2, ced[0]), (3, ced[6]), (4, ced[6]), (5, ced[5]), (6, ced[4]), (7, ced[3]), (8, ced[0])]:
        px(img, x, 8, c)
    for x, c in [(1, ced[0]), (2, ced[6]), (3, ced[4]), (4, ced[0]), (5, ced[0]), (6, ced[4]), (7, ced[5]), (8, ced[3]), (9, ced[0])]:
        px(img, x, 9, c)
    for x, c in [(1, ced[0]), (2, ced[5]), (3, ced[3])]:
        px(img, x, 10, c)
    for x, c in [(1, ced[0]), (2, ced[4]), (3, ced[0])]:
        px(img, x, 11, c)
    px(img, 2, 12, ced[0])

    # Stick 3 (right, leaning slightly right, pale hickory/straw, hooked crook curving right)
    for y in range(8, 23):
        if y <= 13:
            sx = 18
        elif y <= 17:
            sx = 17
        else:
            sx = 16
        px(img, sx, y, stw[0])
        px(img, sx + 1, y, stw[5] if y < 18 else stw[4])
        px(img, sx + 2, y, stw[3] if y < 18 else stw[2])
        px(img, sx + 3, y, stw[0])
    # Cane node rings on Stick 3
    hline(img, 19, 20, 11, crm[5])
    hline(img, 19, 20, 12, stw[2])
    hline(img, 18, 19, 15, crm[5])
    hline(img, 18, 19, 16, stw[2])

    # Hook arch for Stick 3 (y=5..10, x=18..27, inner hole x=22..23)
    hline(img, 20, 25, 5, stw[0])
    for x, c in [(19, stw[0]), (20, crm[5]), (21, stw[5]), (22, stw[5]), (23, stw[4]), (24, stw[4]), (25, stw[3]), (26, stw[0])]:
        px(img, x, 6, c)
    for x, c in [(18, stw[0]), (19, crm[5]), (20, stw[4]), (21, stw[3]), (22, stw[0]), (23, stw[0]), (24, stw[4]), (25, stw[3]), (26, stw[2]), (27, stw[0])]:
        px(img, x, 7, c)
    for x, c in [(24, stw[0]), (25, stw[4]), (26, stw[2]), (27, stw[0])]:
        px(img, x, 8, c)
    for x, c in [(24, stw[0]), (25, stw[3]), (26, stw[2]), (27, stw[0])]:
        px(img, x, 9, c)
    hline(img, 25, 26, 10, stw[0])

    # 4. Tall leather boot shaft, folded top cuff, ankle strap, heel & forward rounded toe

    # Main boot shaft behind front cuff bottom (y=23..35, x=6..21)
    for y in range(23, 36):
        px(img, 6, y, cha[0])
        px(img, 7, y, cha[3])
        px(img, 8, y, cha[5])
        px(img, 9, y, cha[6] if 27 <= y <= 31 else cha[5])
        px(img, 10, y, cha[5])
        hline(img, 11, 14, y, cha[4])
        hline(img, 15, 17, y, cha[3])
        hline(img, 18, 19, y, cha[2])
        px(img, 20, y, cha[1])
        px(img, 21, y, cha[0])

    # Front folded leather cuff collar (clips bottom of sticks cleanly inside opening)
    for x in range(5, 23):
        if x in (5, 22):
            y_top, y_bot = 19, 23
        elif x in (6, 7, 20, 21):
            y_top, y_bot = 20, 24
        else:
            y_top, y_bot = 21, 25

        if x == 5 or x == 22:
            vline(img, x, y_top, y_bot, cha[0])
            continue

        # Cylindrical cuff shading
        if x <= 7:
            c_lip, c_body = cha[5], cha[4]
        elif x <= 12:
            c_lip, c_body = cha[6], cha[5]
        elif x <= 16:
            c_lip, c_body = cha[5], cha[4]
        elif x <= 19:
            c_lip, c_body = cha[4], cha[3]
        else:
            c_lip, c_body = cha[3], cha[2]

        px(img, x, y_top, cha[1])
        px(img, x, y_top + 1, c_lip)
        for yy in range(y_top + 2, y_bot):
            px(img, x, yy, c_body)
        px(img, x, y_bot, cha[0])
        # Subtle cast shadow directly under folded cuff overhang
        if 7 <= x <= 20:
            px(img, x, y_bot + 1, cha[2] if x <= 14 else cha[1])

    # Ankle flex creases just above strap
    hline(img, 10, 17, 31, cha[5])
    hline(img, 11, 18, 32, cha[2])

    # Stacked heel at back-left (y=36..41, x=6..11) and forward-pointing vamp & rounded toe (y=36..45)
    boot_spans = {
        36: (6, 23),
        37: (6, 25),
        38: (6, 26),
        39: (6, 26),
        40: (6, 26),
        41: (6, 26),
        42: (10, 25),
        43: (11, 24),
        44: (12, 23),
        45: (14, 21),
    }

    for y, (x1, x2) in boot_spans.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2:
                px(img, x, y, dw[0] if y >= 39 else cha[0])
                continue
            # Heel zone on back-left (x <= 10, y >= 38)
            if x <= 10 and y >= 39:
                if y == 41:
                    px(img, x, y, dw[0])
                elif y == 40:
                    px(img, x, y, dw[2] if x <= 8 else dw[1])
                else:
                    px(img, x, y, dw[3] if x <= 8 else dw[2])
                continue

            # Rounded toe dome & vamp leather shading
            dx = x - 15.5
            dy = (y - 38.5) * 1.25
            dist = math.hypot(dx, dy)
            if dist < 2.6 and y <= 39:
                col = cha[6]
            elif dist < 4.6 and y <= 40:
                col = cha[5]
            elif x <= 19 and y <= 41:
                col = cha[4]
            elif x <= 22 and y <= 42:
                col = cha[3]
            else:
                col = cha[2] if x <= 20 else cha[1]
            px(img, x, y, col)

    # Stitched toe-cap seam across instep/vamp
    for x, y in [(10, 38), (11, 37), (12, 37), (13, 36), (14, 36), (15, 36), (16, 36), (17, 36), (18, 37), (19, 37), (20, 38), (21, 39)]:
        px(img, x, y, cha[2])

    # Thick stitched leather welt & sole rim around forward-pointing rounded toe
    sole_bottom = [
        (10, 42), (11, 43), (12, 44), (13, 44),
        (14, 45), (15, 45), (16, 45), (17, 45), (18, 45), (19, 45), (20, 45), (21, 45),
        (22, 44), (23, 44), (24, 43), (25, 42), (26, 41),
    ]
    for idx, (sx, sy) in enumerate(sole_bottom):
        px(img, sx, sy, dw[0])
        if 11 <= sx <= 25:
            px(img, sx, sy - 1, dw[3] if sx <= 17 else dw[2])
            # Welt stitching dots above sole
            if idx % 2 == 1 and 12 <= sx <= 24:
                px(img, sx, sy - 2, cha[5] if sx <= 19 else cha[4])
            elif 12 <= sx <= 24:
                px(img, sx, sy - 2, dw[2] if sx <= 18 else dw[1])

    # Arch step between heel and front sole
    px(img, 9, 41, dw[0])
    px(img, 10, 41, dw[1])

    # Dark leather ankle strap & brass buckle (y=33..35)
    for x in range(7, 21):
        sy = 34 if 10 <= x <= 18 else 33
        px(img, x, sy, dw[3] if x <= 13 else dw[2])
        px(img, x, sy + 1, dw[1] if x >= 14 else dw[2])
    # Gleaming 3x3 brass buckle at outer-front ankle (x=16..18, y=33..35)
    rect(img, 16, 33, 18, 35, yel[3])
    px(img, 16, 33, yel[5])
    px(img, 17, 33, yel[4])
    px(img, 16, 34, yel[4])
    px(img, 17, 34, dw[1])
    px(img, 18, 35, yel[1])

    return img


def draw_saddleblanket_bench():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    crm = PAL["cream"]
    ced = PAL["cedar"]
    red = PAL["red"]
    mpl = PAL["maple"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadows under trestle legs & bench span
    hline(img, 4, 13, 27, pav[0])
    hline(img, 3, 12, 28, asp[0])
    px(img, 3, 28, pav[0])
    hline(img, 4, 10, 29, pav[0])

    hline(img, 34, 43, 27, pav[0])
    hline(img, 35, 44, 28, asp[0])
    px(img, 44, 28, pav[0])
    hline(img, 37, 43, 29, pav[0])

    hline(img, 12, 35, 28, pav[0])

    # 2. Trestle under-structure (back legs, wedged stretcher beam, splayed front legs)

    # Back trestle legs (darker shaded for 3/4 depth)
    for y in range(18, 27):
        lx = 10 if y < 22 else 9
        px(img, lx, y, ced[0])
        px(img, lx + 1, y, ced[3])
        px(img, lx + 2, y, ced[2])
        px(img, lx + 3, y, ced[0])

        rx = 34 if y < 22 else 35
        px(img, rx, y, ced[0])
        px(img, rx + 1, y, ced[3])
        px(img, rx + 2, y, ced[2])
        px(img, rx + 3, y, ced[0])
    hline(img, 9, 12, 26, ced[0])
    hline(img, 35, 38, 26, ced[0])

    # Horizontal trestle stretcher beam (x=4..43, y=22..24) with projecting tusk tenons
    hline(img, 4, 43, 22, ced[0])
    hline(img, 5, 42, 23, ced[4])
    hline(img, 5, 14, 23, crm[2])
    hline(img, 33, 35, 23, ced[2])  # shadow cast by blanket flap
    hline(img, 4, 43, 24, ced[0])
    vline(img, 4, 22, 24, ced[0])
    vline(img, 43, 22, 24, ced[0])
    px(img, 5, 22, crm[4])
    px(img, 42, 22, crm[3])

    # Front splayed trestle legs (y=18..28)
    for y in range(18, 29):
        if y <= 20:
            lx, rx = 7, 37
        elif y <= 24:
            lx, rx = 6, 38
        else:
            lx, rx = 5, 39

        if y == 28:
            hline(img, lx, lx + 3, y, ced[0])
            hline(img, rx, rx + 3, y, ced[0])
        else:
            px(img, lx, y, ced[0])
            px(img, lx + 1, y, crm[4] if y > 19 else ced[3])
            px(img, lx + 2, y, crm[3] if y > 19 else ced[2])
            px(img, lx + 3, y, ced[0])

            px(img, rx, y, ced[0])
            px(img, rx + 1, y, crm[4] if y > 19 else ced[3])
            px(img, rx + 2, y, ced[5] if y > 19 else ced[2])
            px(img, rx + 3, y, ced[0])

    # Tusk wedge pins on outer faces of trestle legs
    px(img, 5, 23, ced[1])
    px(img, 42, 23, ced[1])

    # 3. Pale trestle bench top plank (3/4 top plane y=6..15, front thickness y=16..18)
    hline(img, 3, 44, 6, ced[0])
    for y in range(7, 16):
        px(img, 2, y, ced[0])
        px(img, 45, y, ced[0])
        for x in range(3, 45):
            if y == 7 or x == 3:
                col = crm[6]
            elif x >= 40:
                col = crm[4]
            else:
                col = crm[5]
            px(img, x, y, col)

    # Subtle pale timber plank seam, wood grain & mortise tenon pegs
    for x in range(4, 44):
        if x % 3 != 0:
            px(img, x, 11, crm[4])
    hline(img, 6, 11, 8, crm[4])
    hline(img, 36, 41, 13, crm[3])
    hline(img, 5, 9, 14, crm[4])

    # Through-tenon mortise pegs on left and right exposed top plank ends
    for tx, ty in [(7, 9), (9, 13), (39, 9), (37, 13)]:
        px(img, tx, ty, ced[3])
        px(img, tx + 1, ty, ced[4])

    # Front bevel & thick vertical edge of pale timber bench slab (y=15..18)
    hline(img, 3, 39, 15, crm[6])
    hline(img, 40, 44, 15, crm[5])

    for y in (16, 17):
        px(img, 2, y, ced[0])
        px(img, 45, y, ced[0])
        for x in range(3, 45):
            if y == 16:
                col = crm[4] if x < 24 else crm[3]
            else:
                col = crm[3] if x < 24 else crm[2]
            if x in (3, 4, 43, 44):
                col = ced[5] if y == 16 else ced[4]
            px(img, x, y, col)
    hline(img, 3, 44, 18, ced[0])

    # Cast shadow from thick saddle blanket onto pale bench right of x=32
    for y in range(7, 16):
        px(img, 33, y, crm[3])
        px(img, 34, y, crm[4])
    for y in (16, 17):
        px(img, 33, y, ced[3])
        px(img, 34, y, ced[4])

    # 4. Thick red saddle blanket straddling center (x=15..32, y=5..26)

    # Top plane of blanket (sits 1px proud above bench plank at y=5)
    hline(img, 16, 31, 5, mpl[0])
    for y in range(6, 16):
        px(img, 15, y, mpl[0])
        px(img, 32, y, mpl[0])
        for x in range(16, 32):
            if y == 6:
                col = red[4] if x <= 28 else red[3]
            elif y == 14:
                col = red[5] if 17 <= x <= 25 else (red[4] if x <= 29 else red[3])
            elif y == 15:
                col = red[4] if x <= 22 else (red[3] if x <= 28 else red[2])
            else:
                if x <= 23 and (x + y) % 3 == 0:
                    col = red[4]
                elif x >= 29:
                    col = red[2]
                else:
                    col = red[3]
            px(img, x, y, col)

    # Hanging front flap (y=16..26) with rounded bottom corners & two cream stripes
    for y in range(16, 24):
        is_stripe = y in (18, 19, 22, 23)
        if is_stripe:
            px(img, 15, y, crm[0])
            px(img, 32, y, crm[0])
            for x in range(16, 32):
                if x <= 20:
                    col = crm[6] if (x + y) % 2 == 0 else crm[5]
                elif x <= 27:
                    col = crm[5]
                elif x <= 30:
                    col = crm[4]
                else:
                    col = crm[3]
                px(img, x, y, col)
        else:
            px(img, 15, y, mpl[0])
            px(img, 32, y, mpl[0])
            for x in range(16, 32):
                if x <= 19:
                    col = red[3]
                elif x <= 26:
                    col = red[2] if (x + y) % 4 != 0 else red[3]
                elif x <= 30:
                    col = mpl[3]
                else:
                    col = mpl[2]
                px(img, x, y, col)

    # Rounded bottom corners of hanging red flap (y=24..26)
    # Row 24: x=16..31
    px(img, 15, 23, mpl[0])
    px(img, 32, 23, mpl[0])
    px(img, 16, 24, mpl[0])
    px(img, 31, 24, mpl[0])
    for x in range(17, 31):
        col = red[3] if x <= 19 else (red[2] if x <= 26 else (mpl[3] if x <= 29 else mpl[2]))
        px(img, x, 24, col)

    # Row 25: x=17..30
    px(img, 17, 25, mpl[0])
    px(img, 18, 25, mpl[0])
    px(img, 29, 25, mpl[0])
    px(img, 30, 25, mpl[0])
    for x in range(19, 29):
        col = red[2] if x <= 22 else (mpl[3] if x <= 26 else mpl[2])
        px(img, x, 25, col)

    # Row 26: x=19..28 bottom rounded outline
    hline(img, 19, 28, 26, mpl[0])

    return img


def draw_single_canoe_seat(img, fx1, fx2, y_base, skew_fn, left_ext, right_ext):
    crm = PAL["cream"]
    ced = PAL["cedar"]
    stw = PAL["straw"]

    mx1 = fx1 - left_ext
    mx2 = fx2 + right_ext
    bottom_edge = {}

    for x in range(mx1, mx2 + 1):
        dy = skew_fn(x)
        y0 = y_base + dy
        in_frame = fx1 <= x <= fx2
        in_cane = (fx1 + 2) <= x <= (fx2 - 2)
        is_outer_tip = (x == mx1) or (x == mx2)
        is_frame_outer = (x == fx1) or (x == fx2)

        # Shade gradient from top-left light
        t = (x - mx1) / max(1, (mx2 - mx1))
        top_wood = crm[6] if t < 0.28 else (crm[5] if t < 0.78 else crm[4])
        front_wood = crm[3] if t < 0.55 else crm[2]

        # r=0: top outline of back rail & frame
        px(img, x, y0 + 0, ced[0])

        # r=1: pale wood top of back rail & back mounting ends
        if is_outer_tip:
            px(img, x, y0 + 1, ced[0])
        else:
            # Bolt hole near tip of back mounting ends
            if x in (mx1 + 2, mx2 - 2) and not in_frame:
                px(img, x, y0 + 1, ced[1])
            else:
                px(img, x, y0 + 1, top_wood)

        # r=2, 3, 4: middle span (jutting mounting gap outside frame; side struts & broad tan cane inside frame)
        if not in_frame:
            # r=2 closes bottom of back mounting rail; r=3 is open gap; r=4 opens top of front mounting rail
            px(img, x, y0 + 2, ced[0])
            px(img, x, y0 + 4, ced[0])
        else:
            for r in (2, 3, 4):
                if is_frame_outer:
                    # Frame outer side edge where mounting rails join
                    if r == 3:
                        px(img, x, y0 + r, ced[0])
                    else:
                        px(img, x, y0 + r, crm[4] if x == fx2 else crm[5])
                elif not in_cane:
                    # Inner pixel of pale wood side frame strut
                    if r == 2 and x in (fx1 + 1, fx2 - 1):
                        px(img, x, y0 + r, crm[4])
                    else:
                        px(img, x, y0 + r, top_wood)
                else:
                    # Broad woven tan cane panel (3 rows tall x 12 cols wide)
                    if r == 2 or x == fx1 + 2:
                        # Recessed inner shadow rim from pale wood frame
                        cane_col = ced[2] if (r == 2 and x == fx1 + 2) else ced[3]
                    else:
                        if (x + r) % 2 == 0:
                            cane_col = stw[4] if t < 0.5 else ced[5]
                        else:
                            cane_col = ced[4] if t < 0.65 else ced[3]
                    px(img, x, y0 + r, cane_col)

        # r=5: pale wood top of front rail & front mounting ends
        if is_outer_tip:
            px(img, x, y0 + 5, ced[0])
        else:
            if x in (mx1 + 2, mx2 - 2) and not in_frame:
                px(img, x, y0 + 5, ced[1])
            elif in_cane:
                # Subtle recess seam where cane meets front wood rail
                px(img, x, y0 + 5, top_wood)
            else:
                px(img, x, y0 + 5, top_wood)

        # r=6: front vertical thickness of pale wood frame & mounting ends
        if is_outer_tip:
            px(img, x, y0 + 6, ced[0])
        else:
            px(img, x, y0 + 6, front_wood)

        # r=7: bottom dark wood outline
        px(img, x, y0 + 7, ced[0])
        bottom_edge[x] = y0 + 7

    return bottom_edge


def apply_stack_drop_shadow(img, upper_bottom_edge):
    crm = PAL["cream"]
    ced = PAL["cedar"]
    stw = PAL["straw"]

    darken_map = {
        crm[6]: crm[3],
        crm[5]: crm[3],
        crm[4]: crm[2],
        crm[3]: ced[3],
        stw[4]: ced[2],
        ced[5]: ced[2],
        ced[4]: ced[2],
        ced[3]: ced[1],
    }
    pixels = img.load()
    for x, yb in upper_bottom_edge.items():
        sy = yb + 1
        if 0 <= x < img.width and 0 <= sy < img.height:
            cur = pixels[x, sy]
            if cur[3] == 255 and cur in darken_map:
                pixels[x, sy] = darken_map[cur]


def draw_stacked_canoe_seats():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadows under lowest points of bottom seat & jutting left ends
    hline(img, 2, 7, 13, pav[0])
    hline(img, 6, 14, 14, asp[0])
    px(img, 6, 14, pav[0])
    hline(img, 13, 23, 15, asp[0])
    px(img, 12, 15, pav[0])
    px(img, 21, 15, pav[0])
    px(img, 31, 15, pav[0])

    # 2. Seat 1 (bottom seat, shifted right x=10..25, skewed clockwise 0->1->2)
    draw_single_canoe_seat(
        img,
        fx1=10,
        fx2=25,
        y_base=6,
        skew_fn=lambda x: 0 if x <= 13 else (1 if x <= 21 else 2),
        left_ext=4,
        right_ext=5,
    )

    # 3. Seat 2 (middle seat, shifted left x=6..21, skewed counter-clockwise 2->1->0)
    bot2 = draw_single_canoe_seat(
        img,
        fx1=6,
        fx2=21,
        y_base=3,
        skew_fn=lambda x: 2 if x <= 9 else (1 if x <= 17 else 0),
        left_ext=5,
        right_ext=5,
    )
    apply_stack_drop_shadow(img, bot2)

    # 4. Seat 3 (top seat, centered x=8..23, skewed clockwise 0->1->2)
    bot3 = draw_single_canoe_seat(
        img,
        fx1=8,
        fx2=23,
        y_base=0,
        skew_fn=lambda x: 0 if x <= 10 else (1 if x <= 19 else 2),
        left_ext=5,
        right_ext=5,
    )
    apply_stack_drop_shadow(img, bot3)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-boot-topped-staff-bin", (32, 48), draw_boot_topped_staff_bin()),
        ("fa-lodge-saddleblanket-bench", (48, 32), draw_saddleblanket_bench()),
        ("fa-lodge-stacked-canoe-seats", (32, 16), draw_stacked_canoe_seats()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()