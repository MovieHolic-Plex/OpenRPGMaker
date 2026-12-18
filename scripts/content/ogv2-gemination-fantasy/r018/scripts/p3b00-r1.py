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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}


def hex_to_rgba(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {rgba[:3] for ramp in P.values() for rgba in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put_px(img, x, y, color)


def auto_outline(layer, outline_color):
    """Outlines any non-transparent region on layer using outline_color on external/border pixels."""
    w, h = layer.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    src = layer.load()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 255:
                is_edge = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if nx < 0 or nx >= w or ny < 0 or ny >= h or src[nx, ny][3] == 0:
                        is_edge = True
                        break
                dst[x, y] = outline_color if is_edge else src[x, y]
    return out


def composite_onto(base, layer):
    w, h = base.size
    b = base.load()
    l = layer.load()
    for y in range(h):
        for x in range(w):
            if l[x, y][3] == 255:
                b[x, y] = l[x, y]


def validate_sprite(img, name):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: Color ({r},{g},{b}) at ({x},{y}) not in palette")


def draw_slipper_orchid():
    """fa-elven-slipper-orchid: 32x32 px.
    Single oversized orchid rising from two low teal leaves, white hood above deep pink pouch,
    broad petals sweeping sideways.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    teal = P["teal"]
    white = P["white"]
    pink = P["pink"]
    yellow = P["yellow"]
    ink = P["ink"]
    foliage = P["foliage"]

    # 1. Soft opaque contact shadow on ground
    fill_ellipse(img, 15.5, 28.5, 12.5, 2.5, ink[1])
    fill_ellipse(img, 15.5, 28.5, 9.5, 1.6, ink[0])

    # 2. Two low teal leaves spreading sideways at base (3/4 top-down curved blades)
    leaves = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ld = ImageDraw.Draw(leaves)
    ld.polygon([(15, 26), (11, 22), (4, 21), (1, 24), (4, 28), (11, 29), (15, 28)], fill=teal[3])
    ld.polygon([(16, 26), (20, 22), (27, 21), (30, 24), (27, 28), (20, 29), (16, 28)], fill=teal[2])

    leaves = auto_outline(leaves, teal[0])
    lpx = leaves.load()
    for y in range(20, 31):
        for x in range(1, 31):
            if lpx[x, y][3] == 255 and lpx[x, y] != teal[0]:
                if x < 15:
                    if y <= 23:
                        lpx[x, y] = teal[4]
                    elif y == 24 and 4 <= x <= 11:
                        lpx[x, y] = teal[5]
                    elif y >= 27:
                        lpx[x, y] = teal[1]
                else:
                    if y <= 23 and x <= 26:
                        lpx[x, y] = teal[3]
                    elif y == 24 and 19 <= x <= 26:
                        lpx[x, y] = teal[4]
                    elif y >= 26 or x >= 27:
                        lpx[x, y] = teal[1]
    put_px(leaves, 15, 27, teal[1])
    put_px(leaves, 16, 27, teal[1])
    put_px(leaves, 15, 28, teal[0])
    put_px(leaves, 16, 28, teal[0])
    composite_onto(img, leaves)

    # 3. Arching stem rising behind/into flower
    stem = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    for y in range(13, 27):
        sx = 15 if y > 18 else 14
        put_px(stem, sx - 1, y, foliage[0])
        put_px(stem, sx, y, foliage[4] if y < 22 else foliage[3])
        put_px(stem, sx + 1, y, foliage[2])
        put_px(stem, sx + 2, y, foliage[0])
    composite_onto(img, stem)

    # 4. Pair of broad petals sweeping sideways
    wings = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wings)
    wd.polygon([(13, 12), (8, 9), (3, 10), (1, 13), (2, 17), (7, 18), (12, 16)], fill=pink[3])
    wd.polygon([(18, 12), (23, 9), (28, 10), (30, 13), (29, 17), (24, 18), (19, 16)], fill=pink[2])
    wings = auto_outline(wings, pink[0])

    wpx = wings.load()
    for y in range(8, 20):
        for x in range(1, 31):
            if wpx[x, y][3] == 255 and wpx[x, y] != pink[0]:
                if x < 15:
                    if y <= 11:
                        wpx[x, y] = pink[5]
                    elif y <= 13:
                        wpx[x, y] = pink[4]
                    elif y >= 16:
                        wpx[x, y] = pink[2]
                    if (x + y) % 4 == 0 and 4 <= x <= 10 and 12 <= y <= 15:
                        wpx[x, y] = pink[1]
                else:
                    if y <= 11 and x < 27:
                        wpx[x, y] = pink[4]
                    elif y <= 14:
                        wpx[x, y] = pink[3]
                    elif y >= 15:
                        wpx[x, y] = pink[1]
                    if (x + y) % 4 == 0 and 21 <= x <= 27 and 12 <= y <= 15:
                        wpx[x, y] = pink[1]
    composite_onto(img, wings)

    # 5. White dorsal hood curving over top (3/4 view showing rounded top dome + shaded inner arch)
    hood = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hood)
    hd.polygon([(15, 2), (19, 2), (22, 5), (22, 10), (19, 12), (12, 12), (9, 10), (9, 5), (12, 2)], fill=white[5])
    hood = auto_outline(hood, white[0])
    hpx = hood.load()
    for y in range(2, 13):
        for x in range(9, 23):
            if hpx[x, y][3] == 255 and hpx[x, y] != white[0]:
                if y <= 5 and x <= 17:
                    hpx[x, y] = white[6]
                elif y <= 7 and x <= 19:
                    hpx[x, y] = white[5]
                elif x >= 19 or y == 8:
                    hpx[x, y] = white[4]
                if y >= 9:
                    hpx[x, y] = white[2] if x >= 16 else white[3]
                if x == 15 and 3 <= y <= 7:
                    hpx[x, y] = white[6]
                if x == 16 and 4 <= y <= 8:
                    hpx[x, y] = white[4]
    composite_onto(img, hood)

    # 6. Deep pink slipper pouch in front (3/4 top opening into dark cavity + bulbous front face)
    pouch = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pouch)
    pd.polygon([(11, 12), (20, 12), (23, 16), (22, 22), (18, 25), (13, 25), (9, 22), (8, 16)], fill=pink[2])
    pouch = auto_outline(pouch, pink[0])
    ppx = pouch.load()
    for y in range(12, 26):
        for x in range(8, 24):
            if ppx[x, y][3] == 255 and ppx[x, y] != pink[0]:
                dist_hl = math.hypot(x - 12.5, y - 17.5)
                if dist_hl < 2.6:
                    ppx[x, y] = pink[4]
                elif dist_hl < 4.8:
                    ppx[x, y] = pink[3]
                elif x >= 18 or y >= 22:
                    ppx[x, y] = pink[1]
                else:
                    ppx[x, y] = pink[2]

    put_px(pouch, 12, 17, pink[5])
    put_px(pouch, 13, 17, pink[5])
    put_px(pouch, 12, 18, pink[4])

    for x in range(11, 21):
        put_px(pouch, x, 12, pink[4] if x < 17 else pink[3])
        if 12 <= x <= 19:
            put_px(pouch, x, 13, pink[0])
            put_px(pouch, x, 14, pink[0] if x > 13 else pink[1])
        if 11 <= x <= 20:
            put_px(pouch, x, 15, pink[4] if x < 16 else pink[3])

    put_px(pouch, 15, 12, yellow[5])
    put_px(pouch, 16, 12, yellow[4])
    put_px(pouch, 15, 13, yellow[4])
    put_px(pouch, 16, 13, yellow[3])

    composite_onto(img, pouch)
    return img


def draw_scroll_seat():
    """fa-elven-scroll-seat: 32x16 px.
    Two thick fiddlehead curls of polished chestnut support a low oval stool,
    with a butter-yellow cushion on top and open spirals visible at both ends.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wood = P["floorwood"]
    yellow = P["yellow"]
    cream = P["cream"]
    ink = P["ink"]

    # 1. Ground contact shadow
    for x in range(3, 29):
        put_px(img, x, 14, ink[1])
    for x in range(5, 27):
        put_px(img, x, 15, ink[1])
        put_px(img, x, 14, ink[0])

    # 2. Butter-yellow top oval cushion (3/4 top plane clearly visible y 1..7)
    cush = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    fill_ellipse(cush, 15.5, 4.5, 10.2, 3.6, yellow[4])
    cush = auto_outline(cush, yellow[0])
    cpx = cush.load()
    for y in range(1, 9):
        for x in range(5, 27):
            if cpx[x, y][3] == 255 and cpx[x, y] != yellow[0]:
                if y <= 3 and 8 <= x <= 20:
                    cpx[x, y] = yellow[5] if x <= 16 else yellow[4]
                elif y == 4 and 7 <= x <= 22:
                    cpx[x, y] = yellow[5] if x <= 14 else yellow[4]
                elif y == 5:
                    cpx[x, y] = yellow[4] if x <= 17 else yellow[3]
                elif y == 6:
                    cpx[x, y] = yellow[3] if x <= 18 else yellow[2]
                elif y >= 7:
                    cpx[x, y] = yellow[2]
    put_px(cush, 12, 4, yellow[3])
    put_px(cush, 11, 4, cream[6])
    put_px(cush, 19, 4, yellow[3])
    put_px(cush, 18, 4, yellow[5])
    composite_onto(img, cush)

    # 3. Polished chestnut apron & two thick fiddlehead curls with open spirals at both ends
    frame = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    for y in range(6, 11):
        for x in range(8, 24):
            if y == 6 and (x < 9 or x > 22):
                continue
            if y == 10 and 12 <= x <= 19:
                continue
            frame.putpixel((x, y), wood[3])

    def stamp_scroll(cx, cy, mirror=False):
        for dy in range(-6, 7):
            for dx in range(-6, 7):
                if math.hypot(dx, dy) <= 5.3:
                    px = cx + (-dx if mirror else dx)
                    py = cy + dy
                    put_px(frame, px, py, wood[3])

        open_pts = [
            (-1, -2), (0, -2), (1, -2), (2, -1),
            (2, 0), (2, 1), (1, 2), (0, 2), (-1, 2),
            (-2, 1), (-2, 0), (-2, -1)
        ]
        for dx, dy in open_pts:
            px = cx + (-dx if mirror else dx)
            py = cy + dy
            if 0 <= px < 32 and 0 <= py < 16:
                frame.putpixel((px, py), (0, 0, 0, 0))

        throat = [(2, -2), (3, -2), (3, -1)]
        for dx, dy in throat:
            px = cx + (-dx if mirror else dx)
            py = cy + dy
            if 0 <= px < 32 and 0 <= py < 16:
                frame.putpixel((px, py), (0, 0, 0, 0))

        core = [(0, 0), (-1, 0), (0, -1), (1, 0), (1, -1)]
        for dx, dy in core:
            px = cx + (-dx if mirror else dx)
            py = cy + dy
            put_px(frame, px, py, wood[4])

    stamp_scroll(6, 9, mirror=False)
    stamp_scroll(25, 9, mirror=True)

    for y in range(6, 10):
        put_px(frame, 10, y, wood[3])
        put_px(frame, 11, y, wood[3])
        put_px(frame, 20, y, wood[3])
        put_px(frame, 21, y, wood[3])

    frame = auto_outline(frame, wood[0])

    fpx = frame.load()
    for y in range(2, 16):
        for x in range(0, 32):
            if fpx[x, y][3] == 255 and fpx[x, y] != wood[0]:
                if x <= 11:
                    if y <= 6:
                        fpx[x, y] = wood[5] if x <= 6 else wood[4]
                    elif y <= 9:
                        fpx[x, y] = wood[4] if x <= 5 else wood[3]
                    elif y >= 12:
                        fpx[x, y] = wood[1]
                    else:
                        fpx[x, y] = wood[2]
                elif 11 < x < 20:
                    if y == 7:
                        fpx[x, y] = wood[1]
                    elif y == 8:
                        fpx[x, y] = wood[4] if x < 16 else wood[3]
                    else:
                        fpx[x, y] = wood[2]
                else:
                    if y <= 6 and x <= 26:
                        fpx[x, y] = wood[5] if x <= 24 else wood[4]
                    elif y <= 9:
                        fpx[x, y] = wood[4] if x <= 24 else wood[2]
                    elif y >= 12 or x >= 28:
                        fpx[x, y] = wood[1]
                    else:
                        fpx[x, y] = wood[2]

    put_px(frame, 4, 5, wood[5])
    put_px(frame, 5, 5, wood[5])
    put_px(frame, 6, 9, wood[5])
    put_px(frame, 24, 5, wood[4])
    put_px(frame, 25, 5, wood[5])
    put_px(frame, 25, 9, wood[4])

    composite_onto(img, frame)
    cpx = cush.load()
    for y in range(1, 8):
        for x in range(7, 25):
            if cpx[x, y][3] == 255:
                if 9 <= x <= 22 or y <= 5:
                    img.putpixel((x, y), cpx[x, y])
    for x in range(9, 23):
        if img.getpixel((x, 7)) == yellow[0]:
            img.putpixel((x, 7), wood[0])

    return img


def draw_wingseed_cradle():
    """fa-elven-wingseed-cradle: 48x32 px.
    A pale maple cradle shaped like a winged seed rests on two curved rockers,
    with a lavender quilt in the hollow and one high flared wing at the head.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    pale = P["cedar"]
    cream = P["cream"]
    navy = P["navy"]
    white = P["white"]
    pave = P["pavement"]
    ink = P["ink"]

    # 1. Ground contact shadow beneath the two curved rockers
    fill_ellipse(img, 24.5, 29.0, 18.5, 2.2, ink[1])
    fill_ellipse(img, 24.5, 29.0, 14.0, 1.3, ink[0])

    # 2. Curved rockers (back and front sleigh-rockers in 3/4 view)
    rockers = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    def draw_rocker_arc(y_offset, shade_top, shade_body):
        for x in range(8, 42):
            norm = (x - 24.5) / 16.5
            ry_curved = int(round(y_offset - 3.2 * (norm * norm)))
            put_px(rockers, x, ry_curved - 1, pale[0])
            put_px(rockers, x, ry_curved, shade_top)
            put_px(rockers, x, ry_curved + 1, shade_body)
            put_px(rockers, x, ry_curved + 2, pale[0])
        for tx, side in ((7, -1), (42, 1)):
            ty = y_offset - 4
            put_px(rockers, tx, ty, pale[0])
            put_px(rockers, tx, ty + 1, shade_top)
            put_px(rockers, tx - side, ty, shade_top)
            put_px(rockers, tx - side, ty - 1, pale[0])
            put_px(rockers, tx, ty + 2, pale[0])

    draw_rocker_arc(26, pale[3], pale[2])
    for sx in (15, 33):
        for sy in range(23, 28):
            put_px(rockers, sx - 1, sy, pale[0])
            put_px(rockers, sx, sy, pale[4])
            put_px(rockers, sx + 1, sy, pale[2])
            put_px(rockers, sx + 2, sy, pale[0])
    draw_rocker_arc(28, pale[5], pale[3])
    composite_onto(img, rockers)

    # 3. High flared samara wing at the head (left side)
    wing = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wing)
    wing_poly = [
        (17, 17), (11, 18), (6, 14), (3, 9), (2, 4),
        (5, 2), (11, 2), (17, 5), (21, 10), (21, 15)
    ]
    wd.polygon(wing_poly, fill=pale[5])
    wing = auto_outline(wing, pale[0])

    wpx = wing.load()
    for y in range(1, 20):
        for x in range(1, 23):
            if wpx[x, y][3] == 255 and wpx[x, y] != pale[0]:
                if y <= 4 or x <= 5:
                    wpx[x, y] = cream[5] if (x + y < 12) else pale[6]
                elif y <= 9 and x <= 14:
                    wpx[x, y] = pale[6]
                elif x >= 18 or y >= 14:
                    wpx[x, y] = pale[4]
                else:
                    wpx[x, y] = pale[5]

                dx = x - 16.0
                dy = y - 15.0
                angle = math.atan2(dy, dx)
                for va in (-2.55, -2.32, -2.08, -1.85):
                    if abs(angle - va) < 0.06 and math.hypot(dx, dy) > 3.5:
                        wpx[x, y] = pale[4] if y < 10 else pale[3]

    rib_pts = [(15, 13), (13, 11), (11, 9), (9, 7), (7, 5), (5, 4)]
    for rx, ry in rib_pts:
        put_px(wing, rx, ry, cream[6])
        put_px(wing, rx, ry + 1, pale[4])

    composite_onto(img, wing)

    # 4. Seed-pod cradle hull (3/4 view: open oval hollow + sculpted ribbed front wall)
    hull = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hull)
    hull_poly = [
        (11, 14), (16, 10), (26, 10), (36, 11), (43, 13), (45, 15),
        (43, 19), (38, 23), (30, 25), (19, 25), (13, 22), (10, 18)
    ]
    hd.polygon(hull_poly, fill=pale[4])
    hull = auto_outline(hull, pale[0])

    hpx = hull.load()
    for y in range(10, 26):
        for x in range(10, 46):
            if hpx[x, y][3] == 255 and hpx[x, y] != pale[0]:
                if y <= 12:
                    hpx[x, y] = pale[6] if x < 30 else pale[5]
                elif y >= 18:
                    if y == 18:
                        hpx[x, y] = cream[5] if x < 32 else pale[6]
                    elif y <= 20:
                        hpx[x, y] = pale[5] if x < 34 else pale[4]
                    elif y <= 22:
                        hpx[x, y] = pale[4] if x < 33 else pale[3]
                    else:
                        hpx[x, y] = pale[3] if x < 25 else pale[2]

                    if y in (20, 22) and 15 <= x <= 39 and (x + y) % 2 == 0:
                        if y == 20 and x < 30:
                            hpx[x, y] = pale[6]
                        elif y == 22 and x >= 26:
                            hpx[x, y] = pale[2]

    # 5. Interior hollow + plump lavender quilt & cream pillow tucked inside (3/4 top plane)
    for y in range(12, 18):
        for x in range(14, 42):
            nx = (x - 27.5) / 13.5
            ny = (y - 14.6) / 3.1
            if nx * nx + ny * ny <= 1.0:
                if y == 12:
                    hpx[x, y] = pale[2]
                else:
                    if x <= 20:
                        if y <= 14:
                            hpx[x, y] = cream[6]
                        elif y == 15:
                            hpx[x, y] = cream[5]
                        else:
                            hpx[x, y] = cream[3]
                    elif x == 21:
                        hpx[x, y] = ink[2]
                    else:
                        fold = (x - 22) % 5
                        if y == 13:
                            base_q = navy[5] if fold in (1, 2) else white[1]
                        elif y in (14, 15):
                            base_q = white[2] if fold == 1 else (navy[5] if fold in (2, 3) else white[0])
                        elif y == 16:
                            base_q = navy[4] if fold == 4 else white[0]
                        else:
                            base_q = pave[2]

                        if fold == 0 and y in (14, 16):
                            base_q = pave[2]
                        hpx[x, y] = base_q

    for x in range(13, 43):
        nx = (x - 27.5) / 14.5
        rim_y = int(round(17.2 + 1.2 * (1.0 - nx * nx)))
        put_px(hull, x, rim_y, pale[0])
        put_px(hull, x, rim_y + 1, cream[5] if x < 33 else pale[5])

    for y in range(11, 18):
        put_px(hull, 12, y, pale[5] if y < 15 else pale[4])
        put_px(hull, 13, y, pale[6] if y < 14 else pale[5])

    boss_pts = [
        (13, 17, pale[6]), (14, 17, cream[6]), (15, 18, pale[5]),
        (14, 19, pale[3]), (13, 18, pale[2])
    ]
    for bx, by, bc in boss_pts:
        put_px(hull, bx, by, bc)

    composite_onto(img, hull)
    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-elven-slipper-orchid": (draw_slipper_orchid(), (32, 32)),
        "fa-elven-scroll-seat": (draw_scroll_seat(), (32, 16)),
        "fa-elven-wingseed-cradle": (draw_wingseed_cradle(), (48, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()