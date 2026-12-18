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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    v = h.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def put(img: Image.Image, x: int, y: int, rgb: tuple[int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def hspan(img: Image.Image, x0: int, x1: int, y: int, rgb: tuple[int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, rgb)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal color {(r, g, b)} at ({x},{y})")


def draw_cave_porters_knee_basket() -> Image.Image:
    """48x16 px: Long shallow wicker cargo basket on two polished runners,
    high curled nose (left) and dark open loading end (right) in 3/4 view."""
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    st = PAL["steel"]
    ch = PAL["cha"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the two runners
    hspan(img, 7, 45, 15, pav[0])
    hspan(img, 9, 43, 15, asp[0])
    hspan(img, 44, 46, 14, pav[0])
    put(img, 45, 11, pav[0])

    # 2. Back polished runner (offset up-right for 3/4 depth)
    # Back runner curled nose tip peeking behind the front nose
    hspan(img, 5, 7, 0, st[0])
    put(img, 4, 1, st[0])
    put(img, 5, 1, st[5])
    put(img, 6, 1, st[6])
    put(img, 7, 1, st[4])
    put(img, 8, 1, st[0])
    put(img, 4, 2, st[4])
    put(img, 5, 2, st[3])
    put(img, 8, 2, st[0])

    # Back runner tail extending out beneath the dark open loading end on the right
    hspan(img, 41, 45, 9, st[0])
    put(img, 41, 10, st[4])
    put(img, 42, 10, st[5])
    put(img, 43, 10, st[6])
    put(img, 44, 10, st[5])
    put(img, 45, 10, st[3])
    put(img, 46, 10, st[0])
    hspan(img, 42, 45, 11, st[0])

    # 3. Long shallow wicker cargo basket (3/4 top plane y=3..8, front wall y=8..11)
    # Back rim outline & braided wicker cord
    hspan(img, 10, 42, 3, ch[0])
    put(img, 43, 4, ch[0])
    for x in range(10, 43):
        shade = ch[6] if (x % 2 == 0) else ch[5]
        if x >= 36:
            shade = ch[5] if (x % 2 == 0) else ch[4]
        put(img, x, 4, shade)

    # Back interior wall & shallow woven bed (top plane clearly visible)
    for x in range(9, 43):
        # y=5: inner face of back wicker wall
        if x < 34:
            put(img, x, 5, ch[3] if (x % 2 == 0) else ch[2])
        elif x < 38:
            put(img, x, 5, ch[2] if (x % 2 == 0) else ch[1])
        else:
            put(img, x, 5, ch[0] if (x % 2 == 0) else dw[0])

        # y=6: upper half of shallow basket bed
        if x < 32:
            put(img, x, 6, ch[4] if ((x + 1) % 3 != 0) else ch[3])
        elif x < 36:
            put(img, x, 6, ch[2])
        elif x < 39:
            put(img, x, 6, ch[1])
        else:
            put(img, x, 6, dw[0])

        # y=7: lower half of shallow basket bed (darkening into front rim & open right end)
        if x < 31:
            put(img, x, 7, ch[3] if (x % 2 == 0) else ch[2])
        elif x < 35:
            put(img, x, 7, ch[2] if (x % 2 == 0) else ch[1])
        elif x < 38:
            put(img, x, 7, ch[0])
        else:
            put(img, x, 7, dw[0])

    # Back-right corner post of the open U-shaped loading channel
    put(img, 42, 5, ch[4])
    put(img, 42, 6, ch[3])
    put(img, 42, 7, ch[2])
    put(img, 43, 5, ch[0])
    put(img, 43, 6, ch[0])
    put(img, 43, 7, ch[0])
    put(img, 43, 8, ch[0])

    # Dark open loading end mouth & floor lip (x=37..43, y=7..10)
    for x in range(38, 43):
        put(img, x, 8, dw[0])
    for x in range(39, 42):
        put(img, x, 9, dw[0])
    put(img, 42, 8, ch[1])
    put(img, 42, 9, ch[0])
    put(img, 41, 10, ch[0])

    # High curled wicker nose on the left (x=4..11, y=2..10), curving inward like a hood
    hspan(img, 6, 10, 2, ch[0])
    put(img, 5, 3, ch[0])
    put(img, 6, 3, ch[7])
    put(img, 7, 3, ch[7])
    put(img, 8, 3, ch[6])
    put(img, 9, 3, ch[5])
    put(img, 10, 3, ch[4])
    put(img, 11, 3, ch[0])

    put(img, 4, 4, ch[0])
    put(img, 5, 4, ch[7])
    put(img, 6, 4, ch[6])
    put(img, 7, 4, ch[6])
    put(img, 8, 4, ch[4])
    put(img, 9, 4, ch[1])
    put(img, 10, 4, ch[0])

    put(img, 4, 5, ch[0])
    put(img, 5, 5, ch[6])
    put(img, 6, 5, ch[5])
    put(img, 7, 5, ch[4])
    put(img, 8, 5, ch[1])
    put(img, 9, 5, dw[0])

    put(img, 4, 6, ch[0])
    put(img, 5, 6, ch[6])
    put(img, 6, 6, ch[5])
    put(img, 7, 6, ch[4])
    put(img, 8, 6, ch[2])

    put(img, 5, 7, ch[6])
    put(img, 6, 7, ch[5])
    put(img, 7, 7, ch[4])
    put(img, 8, 7, ch[3])

    # Front braided rim (y=8, x=6..40)
    for x in range(6, 41):
        if x < 18:
            c = ch[7] if (x % 2 == 0) else ch[6]
        elif x < 31:
            c = ch[6] if (x % 2 == 0) else ch[5]
        else:
            c = ch[5] if (x % 2 == 0) else ch[4]
        put(img, x, 8, c)

    # Woven front wall of shallow wicker basket (y=9..11, x=6..40)
    for y in range(9, 12):
        for x in range(6, 41):
            checker = (x + y) % 2 == 0
            if y == 9:
                c = (ch[5] if checker else ch[3]) if x < 30 else (ch[4] if checker else ch[2])
            elif y == 10:
                c = (ch[4] if checker else ch[2]) if x < 30 else (ch[3] if checker else ch[1])
            else:
                c = (ch[2] if checker else ch[1]) if x < 30 else ch[1]
            put(img, x, y, c)

    # Front-right vertical end-post framing the dark open loading mouth
    put(img, 40, 8, ch[5])
    put(img, 40, 9, ch[4])
    put(img, 40, 10, ch[3])
    put(img, 40, 11, ch[1])
    for y in range(8, 12):
        put(img, 41, y, ch[0])

    # Three hardwood lashing ribs strapping the basket onto the runners
    for sx in (15, 25, 34):
        put(img, sx, 4, wd[5])
        put(img, sx, 8, wd[6])
        put(img, sx, 9, wd[4])
        put(img, sx, 10, wd[3])
        put(img, sx, 11, wd[1])
        put(img, sx - 1, 9, ch[2])
        put(img, sx + 1, 10, ch[1])

    # 4. Front polished steel runner + high curled nose prow
    # Curled nose tip at top-left (x=1..5, y=1..11)
    hspan(img, 2, 4, 1, st[0])
    put(img, 1, 2, st[0])
    put(img, 2, 2, st[6])
    put(img, 3, 2, st[6])
    put(img, 4, 2, st[4])
    put(img, 5, 2, st[0])

    put(img, 1, 3, st[0])
    put(img, 2, 3, st[6])
    put(img, 3, 3, st[4])
    put(img, 4, 3, st[0])

    nose_rows = [
        (4, 1, st[6], st[5], 4),
        (5, 1, st[6], st[4], 4),
        (6, 1, st[5], st[4], 4),
        (7, 2, st[6], st[4], 5),
        (8, 2, st[5], st[4], 5),
        (9, 3, st[5], st[3], 6),
        (10, 3, st[5], st[4], 6),
        (11, 4, st[5], st[4], 7),
    ]
    for y, xl, c1, c2, xr in nose_rows:
        put(img, xl, y, st[0])
        put(img, xl + 1, y, c1)
        if xl + 2 < xr:
            put(img, xl + 2, y, c2)
        put(img, xr, y, st[0])

    # Horizontal main runner bar directly beneath the basket (y=12..14, x=5..45)
    put(img, 5, 12, st[0])
    put(img, 6, 12, st[5])
    put(img, 7, 12, st[4])
    for x in range(8, 41):
        if x in (15, 25, 34):
            put(img, x, 12, wd[0])
        elif x in (10, 11, 19, 20, 29, 30):
            put(img, x, 12, st[3])
        else:
            put(img, x, 12, st[0])
    # Exposed polished top plane of front runner extending out at the loading end
    put(img, 41, 12, st[5])
    put(img, 42, 12, st[6])
    put(img, 43, 12, st[5])
    put(img, 44, 12, st[4])
    put(img, 45, 12, st[0])

    # Polished specular side face of front runner (y=13)
    put(img, 5, 13, st[0])
    sheen = [
        st[5], st[6], st[6], st[5], st[4], st[4], st[5], st[6], st[5], st[4],
        st[4], st[5], st[6], st[6], st[5], st[4], st[3], st[4], st[5], st[6],
        st[5], st[4], st[3], st[4], st[5], st[5], st[4], st[3], st[3], st[4],
        st[5], st[4], st[3], st[3], st[2], st[3], st[4], st[3], st[2],
    ]
    for idx, x in enumerate(range(6, 45)):
        put(img, x, 13, sheen[idx])
    put(img, 45, 13, st[0])

    # Runner bottom outline (y=14)
    draw.line([(6, 14), (44, 14)], fill=(*st[0], 255))

    return img


def draw_dented_shield_canopy_lamp() -> Image.Image:
    """32x32 px: Dented round shield forms a sloping shade over an amber floor
    lantern, metal boss visible on top and two iron feet below."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ku = PAL["kuro"]
    st = PAL["steel"]
    kw = PAL["kawara"]
    orng = PAL["orange"]
    yel = PAL["yellow"]
    ch = PAL["cha"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque floor contact shadow with subtle warm core bounce
    for y in range(27, 31):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.5
            dy = (y - 28.7) / 1.9
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if abs(x - 15.5) < 3.2 and y in (28, 29):
                    put(img, x, y, orng[0])
                elif d2 < 0.58:
                    put(img, x, y, ink[0])
                else:
                    put(img, x, y, pav[0])

    # 2. Two forged iron feet splayed left and right beneath the lantern
    # Left iron scroll foot (x=6..12, y=24..29)
    left_foot = [
        (10, 25, ku[0]), (11, 25, ku[3]), (12, 25, ku[0]),
        (9, 26, ku[0]), (10, 26, ku[4]), (11, 26, ku[2]), (12, 26, ku[0]),
        (6, 27, ku[0]), (7, 27, ku[5]), (8, 27, ku[0]), (9, 27, ku[5]), (10, 27, ku[3]), (11, 27, ku[0]),
        (6, 28, ku[0]), (7, 28, ku[4]), (8, 28, ku[4]), (9, 28, ku[3]), (10, 28, ku[2]),
        (7, 29, ku[0]), (8, 29, ku[0]), (9, 29, ku[0]), (10, 29, ku[0]),
    ]
    for x, y, c in left_foot:
        put(img, x, y, c)

    # Right iron scroll foot (x=19..25, y=24..29)
    right_foot = [
        (19, 25, ku[0]), (20, 25, ku[2]), (21, 25, ku[0]),
        (19, 26, ku[0]), (20, 26, ku[3]), (21, 26, ku[1]), (22, 26, ku[0]),
        (20, 27, ku[0]), (21, 27, ku[3]), (22, 27, ku[2]), (23, 27, ku[0]), (24, 27, ku[4]), (25, 27, ku[0]),
        (21, 28, ku[1]), (22, 28, ku[2]), (23, 28, ku[3]), (24, 28, ku[2]), (25, 28, ku[0]),
        (21, 29, ku[0]), (22, 29, ku[0]), (23, 29, ku[0]), (24, 29, ku[0]),
    ]
    for x, y, c in right_foot:
        put(img, x, y, c)

    # 3. Iron lantern base tray (x=9..22, y=23..25)
    hspan(img, 10, 21, 25, ku[0])
    put(img, 9, 24, ku[0])
    for x in range(10, 22):
        if x < 13:
            put(img, x, 24, ku[4])
        elif x < 18:
            put(img, x, 24, ku[3])
        else:
            put(img, x, 24, ku[1])
    put(img, 22, 24, ku[0])

    put(img, 9, 23, ku[0])
    put(img, 10, 23, ku[4])
    put(img, 11, 23, ch[4])
    for x in range(12, 19):
        put(img, x, 23, orng[3] if x < 16 else ch[5])
    put(img, 19, 23, ch[3])
    put(img, 20, 23, ku[2])
    put(img, 21, 23, ku[1])
    put(img, 22, 23, ku[0])

    # 4. Amber floor lantern glass housing & iron cage bars (x=9..22, y=14..22)
    for y in range(14, 23):
        put(img, 9, y, ku[0])
        put(img, 10, y, ku[3] if y > 16 else ku[1])
        put(img, 21, y, ku[1])
        put(img, 22, y, ku[0])
        for x in range(11, 21):
            if x == 15:
                # Front vertical iron cage bar with warm edge wrap
                put(img, x, y, ku[0] if y < 17 else orng[0])
                continue
            # Radial amber flame gradient with canopy cast shadow near top
            dist = math.hypot((x - 14.3) * 0.95, (y - 19.3) * 1.1)
            if y <= 15:
                c = orng[0] if x > 16 else orng[1]
            elif y == 16:
                c = orng[1] if dist > 3.6 else orng[2]
            else:
                if dist < 1.9:
                    c = yel[5]
                elif dist < 2.9:
                    c = yel[4]
                elif dist < 3.9:
                    c = orng[5]
                elif dist < 4.9:
                    c = orng[4]
                elif dist < 5.9:
                    c = orng[3]
                else:
                    c = orng[2]
            put(img, x, y, c)

    # 5. Sloping round dented shield canopy (3/4 tilted & sloping down toward front-right)
    def in_shield(px: int, py: int) -> tuple[bool, float, float, float]:
        dx = (px - 15.5) / 12.6
        y_center = 9.0 + 1.25 * dx
        dy = (py - y_center) / 6.1
        r = math.hypot(dx, dy)
        # Carve big crumpled V-dent on front-right rim
        dent1 = math.hypot((px - 23.4) / 2.2, (py - 13.4) / 1.9)
        if dent1 < 1.0:
            return (False, r, dx, dy)
        # Carve secondary battle nick on upper-right rim
        dent2 = math.hypot((px - 23.2) / 1.4, (py - 5.2) / 1.2)
        if dent2 < 1.0:
            return (False, r, dx, dy)
        return (r <= 1.0, r, dx, dy)

    shield_mask: set[tuple[int, int]] = set()
    shield_info: dict[tuple[int, int], tuple[float, float, float]] = {}
    for y in range(1, 18):
        for x in range(1, 31):
            inside, r, dx, dy = in_shield(x, y)
            if inside:
                shield_mask.add((x, y))
                shield_info[(x, y)] = (r, dx, dy)

    # Front/bottom 1px rim thickness + warm amber lantern reflection under front lip
    for (x, y) in list(shield_mask):
        _, dx, dy = shield_info[(x, y)]
        if dy > 0.15 and (x, y + 1) not in shield_mask:
            if 10 <= x <= 20 and dy > 0.55:
                put(img, x, y + 1, orng[1] if x > 17 else ch[3])
                if (x, y + 2) not in shield_mask and 11 <= x <= 19:
                    put(img, x, y + 1, st[0])
            else:
                put(img, x, y + 1, st[0])

    # Render shield top face: steel rim, battered blue-iron kawara plate, and dents
    for (x, y) in sorted(shield_mask):
        r, dx, dy = shield_info[(x, y)]
        is_edge = any((x + ox, y + oy) not in shield_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        light = -(dx * 0.7 + dy * 0.7)  # positive toward top-left
        dent1_dist = math.hypot((x - 23.4) / 2.2, (y - 13.4) / 1.9)
        dent2_dist = math.hypot((x - 23.2) / 1.4, (y - 5.2) / 1.2)

        if is_edge:
            # Dark material outline around shield rim, with warm under-lip tint at very front
            if dy > 0.78 and 11 <= x <= 19 and (x, y + 1) not in shield_mask:
                put(img, x, y, st[0])
            else:
                put(img, x, y, st[0])
        elif dent1_dist < 1.55:
            # Bent metal lip around the front-right rim dent
            put(img, x, y, st[6] if (x + y) % 2 == 0 else st[1])
        elif dent2_dist < 1.55:
            put(img, x, y, st[5] if x < 23 else st[1])
        elif r >= 0.78:
            # Riveted steel outer rim band
            if light > 0.45:
                c = st[6] if (x + y) % 4 == 0 else st[5]
            elif light > 0.0:
                c = st[4]
            elif light > -0.45:
                c = st[3]
            else:
                c = st[2]
            put(img, x, y, c)
        elif r >= 0.71:
            # Recessed seam groove inside steel rim
            put(img, x, y, kw[0] if light < 0.1 else kw[1])
        else:
            # Hammered kawara iron shield body with top-left dome lighting
            if light > 0.48:
                c = kw[6]
            elif light > 0.20:
                c = kw[5]
            elif light > -0.10:
                c = kw[4]
            elif light > -0.38:
                c = kw[3]
            else:
                c = kw[2]
            put(img, x, y, c)

    # Rivets spaced around the steel rim
    for rx, ry in ((6, 7), (10, 4), (16, 3), (21, 5), (26, 9), (19, 14), (12, 14), (7, 11)):
        if (rx, ry) in shield_mask:
            put(img, rx, ry, st[6])

    # Deep battle-axe dent gouge on the left-front shield slope (inverted cavity lighting)
    gouge_dark = [(8, 8), (9, 8), (9, 9), (10, 9), (10, 10)]
    gouge_mid = [(8, 9), (11, 10)]
    gouge_lit = [(8, 10), (9, 10), (10, 11), (11, 11)]
    for gx, gy in gouge_dark:
        put(img, gx, gy, kw[0])
    for gx, gy in gouge_mid:
        put(img, gx, gy, kw[1])
    for gx, gy in gouge_lit:
        put(img, gx, gy, kw[7])

    # Extra buckled crease lines radiating from the big front-right rim dent
    put(img, 20, 12, kw[0])
    put(img, 21, 12, st[6])
    put(img, 21, 11, kw[1])
    put(img, 22, 11, st[5])

    # Warm amber bounce-light pixels right on the front-most shield bevel
    for wx in range(12, 19):
        if (wx, 14) in shield_mask and (wx, 15) in shield_mask:
            put(img, wx, 14, ch[4] if wx < 16 else ch[3])

    # 6. Raised polished steel boss (umbo) on top of the sloping shield
    # Cast shadow of boss toward bottom-right on the shield dome
    for y in range(5, 11):
        for x in range(11, 21):
            sd = math.hypot((x - 16.0) / 4.2, (y - 8.1) / 2.6)
            if sd <= 1.0 and (x, y) in shield_mask:
                put(img, x, y, kw[0] if sd < 0.85 else kw[1])

    # Boss riveted flange
    for y in range(4, 11):
        for x in range(11, 20):
            fd = math.hypot((x - 15.2) / 4.0, (y - 7.4) / 2.5)
            if fd <= 1.0:
                if fd > 0.82:
                    put(img, x, y, st[0])
                else:
                    put(img, x, y, st[4] if (x + y < 22) else st[2])
    for bx, by in ((12, 7), (18, 8), (15, 5), (15, 9)):
        put(img, bx, by, st[5])

    # Raised hemispherical boss dome
    for y in range(4, 10):
        for x in range(12, 19):
            bdx = (x - 15.2) / 2.8
            bdy = (y - 6.7) / 2.1
            br = math.hypot(bdx, bdy)
            if br <= 1.0:
                if br > 0.80:
                    put(img, x, y, st[0])
                else:
                    bl = -(bdx * 0.72 + bdy * 0.72)
                    if bl > 0.42:
                        put(img, x, y, st[6])
                    elif bl > 0.10:
                        put(img, x, y, st[5])
                    elif bl > -0.25:
                        put(img, x, y, st[4])
                    else:
                        put(img, x, y, st[2])
    put(img, 14, 5, st[6])
    put(img, 14, 6, st[6])
    put(img, 15, 6, st[5])

    return img


def draw_iron_tripod_base(img: Image.Image) -> None:
    ku = PAL["kuro"]
    st = PAL["steel"]
    wd = PAL["wood"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # Soft opaque floor contact shadow (y=44..47)
    for y in range(44, 48):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.5
            dy = (y - 45.6) / 1.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put(img, x, y, ink[0] if d2 < 0.55 else asp[0])

    # Splayed iron legs & central oak spindle base collar (y=41..46)
    # Left leg
    for px, py, c in [
        (7, 45, ku[0]), (8, 45, ku[4]), (9, 45, ku[3]), (10, 45, ku[0]),
        (7, 46, ku[0]), (8, 46, ku[0]), (9, 46, ku[0]),
        (8, 44, ku[0]), (9, 44, ku[5]), (10, 44, ku[3]), (11, 44, ku[2]),
        (10, 43, ku[0]), (11, 43, ku[4]), (12, 43, ku[3]),
    ]:
        put(img, px, py, c)
    # Right leg
    for px, py, c in [
        (21, 45, ku[0]), (22, 45, ku[2]), (23, 45, ku[1]), (24, 45, ku[0]),
        (22, 46, ku[0]), (23, 46, ku[0]), (24, 46, ku[0]),
        (20, 44, ku[2]), (21, 44, ku[3]), (22, 44, ku[2]), (23, 44, ku[0]),
        (19, 43, ku[2]), (20, 43, ku[3]), (21, 43, ku[0]),
    ]:
        put(img, px, py, c)
    # Central spindle foot & iron clamp
    for y in range(42, 46):
        put(img, 13, y, wd[0])
        put(img, 14, y, wd[4])
        put(img, 15, y, wd[3])
        put(img, 16, y, wd[2])
        put(img, 17, y, wd[1])
        put(img, 18, y, wd[0])
    hspan(img, 13, 18, 46, ku[0])
    put(img, 14, 45, ku[4])
    put(img, 15, 45, st[5])
    put(img, 16, 45, ku[3])
    put(img, 17, 45, ku[2])


def draw_round_iron_tray(
    img: Image.Image,
    cy: float,
    rx: float,
    ry: float,
    has_upper_shadow: bool,
    front_notch: bool = False,
) -> None:
    """Draws one 3/4 round iron carousel tray with raised riveted rim, radial
    sector ribs, and central swivel collar."""
    ku = PAL["kuro"]
    st = PAL["steel"]
    cx = 15.5

    top_mask: set[tuple[int, int]] = set()
    info: dict[tuple[int, int], tuple[float, float, float, float]] = {}
    y_min = int(math.floor(cy - ry - 2))
    y_max = int(math.ceil(cy + ry + 4))
    for y in range(y_min, y_max):
        for x in range(1, 31):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.hypot(dx, dy)
            if r <= 1.0:
                ang = math.degrees(math.atan2(dy, dx)) % 360.0
                top_mask.add((x, y))
                info[(x, y)] = (r, dx, dy, ang)

    # 1. Top plane of iron tray (back rim + dark oiled iron floor + radial ribs)
    for (x, y) in sorted(top_mask):
        r, dx, dy, ang = info[(x, y)]
        is_edge = any((x + ox, y + oy) not in top_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            if dy < 0.0:
                put(img, x, y, ku[0])
            else:
                # Front inner/top lip of tray rim
                if front_notch and 64.0 <= ang <= 116.0:
                    put(img, x, y, ku[4] if dx < 0 else ku[3])
                else:
                    put(img, x, y, ku[6] if dx < -0.25 else (ku[5] if dx < 0.25 else ku[3]))
            continue

        # Back rim bevel
        if dy < 0.05 and r > 0.86:
            put(img, x, y, ku[5] if dx < -0.1 else (ku[4] if dx < 0.35 else ku[2]))
            continue

        # Tray interior floor
        light = -(dx * 0.6 + dy * 0.4)
        base_idx = 3 if light > 0.18 else (2 if light > -0.25 else 1)
        if has_upper_shadow and dy < 0.22 and abs(dx) < 0.68:
            base_idx = max(1, base_idx - 1)
        if r < 0.42:
            base_idx = 1

        # 6 radial iron divider ribs matching 60-degree carousel sectors
        rib = min(abs((ang - a + 180.0) % 360.0 - 180.0) for a in (0.0, 60.0, 120.0, 180.0, 240.0, 300.0))
        if rib < 5.5 and 0.30 < r < 0.88:
            c = ku[4] if dx < 0.15 else ku[3]
        else:
            c = ku[base_idx]
        put(img, x, y, c)

    # 2. Raised vertical front iron rim (2px tall band around front semicircle)
    front_cols: dict[int, int] = {}
    for (x, y) in top_mask:
        _, dx, dy, _ = info[(x, y)]
        if dy >= -0.05:
            if x not in front_cols or y > front_cols[x]:
                front_cols[x] = y

    for x, y_bot in front_cols.items():
        dx = (x - cx) / rx
        ang_front = math.degrees(math.atan2(max(0.01, (y_bot - cy) / ry), dx)) % 360.0
        is_side_end = (x - 1 not in front_cols) or (x + 1 not in front_cols)
        if is_side_end:
            put(img, x, y_bot + 1, ku[0])
            continue

        # Slightly lower lip across the empty front sector on the top tray so it opens cleanly
        if front_notch and 68.0 <= ang_front <= 112.0:
            put(img, x, y_bot, ku[4] if dx < 0 else ku[3])
            put(img, x, y_bot + 1, ku[2] if dx < 0 else ku[1])
            put(img, x, y_bot + 2, ku[0])
        else:
            if dx < -0.35:
                band_c = ku[4]
            elif dx < 0.20:
                band_c = ku[3]
            else:
                band_c = ku[2]
            put(img, x, y_bot + 1, band_c)
            put(img, x, y_bot + 2, ku[0])
            if x in (6, 11, 20, 25):
                put(img, x, y_bot + 1, st[5] if x < 16 else st[4])

    # 3. Central iron swivel hub collar around the spindle
    hy = int(round(cy))
    for y in range(hy - 1, hy + 3):
        for x in range(12, 20):
            hd = math.hypot((x - cx) / 3.8, (y - (cy + 0.3)) / 1.9)
            if hd <= 1.0:
                if hd > 0.76:
                    put(img, x, y, ku[0])
                else:
                    put(img, x, y, ku[5] if x < 15 else (ku[3] if x < 17 else ku[2]))


def draw_spindle_segment(img: Image.Image, y_top: int, y_bot: int, shadow_rows: int = 2) -> None:
    """Draws a cylindrical 6px-wide thick oak spindle segment."""
    wd = PAL["wood"]
    cd = PAL["cedar"]
    for y in range(y_top, y_bot + 1):
        in_shad = (y - y_top) < shadow_rows
        put(img, 13, y, wd[0])
        if in_shad:
            put(img, 14, y, wd[2])
            put(img, 15, y, wd[2])
            put(img, 16, y, wd[1])
            put(img, 17, y, wd[0])
        else:
            grain = (y % 4 == 0)
            put(img, 14, y, cd[5] if not grain else wd[6])
            put(img, 15, y, wd[5] if not grain else wd[4])
            put(img, 16, y, wd[3])
            put(img, 17, y, wd[1] if not grain else wd[2])
        put(img, 18, y, wd[0])
    # Curved base crease where spindle meets swivel collar
    hspan(img, 14, 17, y_bot + 1, wd[0])


def draw_wedge_loaf(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    a_start: float,
    a_end: float,
    cut_side: str = "none",
) -> None:
    """Draws one plump 3D wedge-shaped ration loaf extruded 2px above the top tray."""
    fw = PAL["floorwood"]
    cd = PAL["cedar"]
    cr = PAL["cream"]
    wd = PAL["wood"]

    # Footprint on the tray floor
    base_pts: set[tuple[int, int]] = set()
    pt_polar: dict[tuple[int, int], tuple[float, float, float, float]] = {}
    for y in range(3, 19):
        for x in range(2, 30):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.hypot(dx, dy)
            if 0.33 <= r <= 0.87:
                ang = math.degrees(math.atan2(dy, dx)) % 360.0
                in_ang = (a_start <= ang <= a_end)
                if in_ang:
                    base_pts.add((x, y))
                    pt_polar[(x, y)] = (r, ang, dx, dy)

    # Top crust surface shifted 2px up for loaf thickness
    top_pts = {(x, y - 2) for (x, y) in base_pts}

    # 1. Extruded 2px vertical side walls (crumb/toasted side visible facing empty front sector)
    for (bx, by) in sorted(base_pts, key=lambda p: p[1]):
        r, ang, dx, dy = pt_polar[(bx, by)]
        for lift in (0, 1):
            wy = by - lift
            if (bx, wy) in top_pts:
                continue
            is_bottom_contact = (lift == 0)
            if is_bottom_contact:
                put(img, bx, wy, fw[0])
                continue
            # Side wall coloring: highlight exposed cut wedge walls bordering the empty front sector
            if cut_side == "right_lit" and abs(ang - a_end) < 18.0:
                put(img, bx, wy, cr[4] if r < 0.72 else cd[5])
            elif cut_side == "left_shaded" and abs(ang - a_start) < 18.0:
                put(img, bx, wy, cd[3] if r < 0.72 else fw[2])
            else:
                put(img, bx, wy, fw[2] if dx < 0 else fw[1])

    # Outline left/right outer vertical edges of extruded walls
    for (bx, by) in base_pts:
        for ox in (-1, 1):
            if (bx + ox, by) not in base_pts and (bx, by - 1) not in top_pts:
                if 0 <= bx < img.width:
                    # Keep outline crisp at outer corners
                    if (bx + ox, by - 1) not in top_pts:
                        put(img, bx, by - 1, fw[0] if ox == 1 or bx < 6 else img.getpixel((bx, by - 1))[:3])

    # 2. Domed baked golden-brown top crust
    mid_ang = 0.5 * (a_start + a_end)
    for (tx, ty) in sorted(top_pts):
        r, ang, dx, dy = pt_polar[(tx, ty + 2)]
        n_up = (tx, ty - 1) not in top_pts
        n_dn = (tx, ty + 1) not in top_pts
        n_lt = (tx - 1, ty) not in top_pts
        n_rt = (tx + 1, ty) not in top_pts
        is_border = n_up or n_dn or n_lt or n_rt

        if is_border:
            # Dark crust outline on outer/seam edges; warm baked rollover along front cut lip
            if n_dn and not n_up and (tx, ty + 1) in {(bx, by - 1) for (bx, by) in base_pts}:
                if cut_side == "right_lit":
                    put(img, tx, ty, cd[5] if not (n_lt or n_rt) else fw[0])
                elif cut_side == "left_shaded":
                    put(img, tx, ty, fw[3] if not (n_lt or n_rt) else fw[0])
                else:
                    put(img, tx, ty, fw[2] if not (n_lt or n_rt) else fw[0])
            else:
                put(img, tx, ty, fw[0])
        else:
            # Baker's score slash near the middle of each wedge loaf
            if abs(ang - mid_ang) < 6.5 and 0.50 <= r <= 0.72:
                put(img, tx, ty, cr[5])
            else:
                light = -(dx * 0.65 + dy * 0.65)
                if light > 0.25:
                    c = fw[5]
                elif light > -0.10:
                    c = fw[4]
                else:
                    c = fw[3]
                put(img, tx, ty, c)

    # Extra crisp dark seam dot at the inner tip near spindle collar
    tip_x = int(round(cx + rx * 0.34 * math.cos(math.radians(mid_ang))))
    tip_y = int(round(cy + ry * 0.34 * math.sin(math.radians(mid_ang)))) - 2
    put(img, tip_x, tip_y, wd[0])


def draw_iron_ration_carousel() -> Image.Image:
    """32x48 px: Three round iron trays turn around a thick oak spindle, with
    wedge-shaped loaves filling the top tray and one empty sector opening front."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    wd = PAL["wood"]
    cd = PAL["cedar"]
    ku = PAL["kuro"]

    # Painter's algorithm bottom-to-top, back-to-front:
    # 1. Floor shadow & splayed iron tripod base
    draw_iron_tripod_base(img)

    # 2. Bottom round iron tray (cy=37.0)
    draw_round_iron_tray(img, cy=37.0, rx=13.0, ry=5.2, has_upper_shadow=True, front_notch=False)

    # 3. Thick oak spindle segment between middle and bottom trays
    draw_spindle_segment(img, y_top=30, y_bot=37, shadow_rows=2)

    # 4. Middle round iron tray (cy=24.5)
    draw_round_iron_tray(img, cy=24.5, rx=13.0, ry=5.2, has_upper_shadow=True, front_notch=False)

    # 5. Thick oak spindle segment between top and middle trays
    draw_spindle_segment(img, y_top=17, y_bot=24, shadow_rows=3)

    # 6. Top round iron tray (cy=11.5) - empty front sector (56..124 deg) stays open!
    top_cx, top_cy, top_rx, top_ry = 15.5, 11.5, 13.0, 5.8
    draw_round_iron_tray(img, cy=top_cy, rx=top_rx, ry=top_ry, has_upper_shadow=False, front_notch=True)

    # 7. Three back wedge-shaped loaves (drawn behind the central oak spindle finial)
    draw_wedge_loaf(img, top_cx, top_cy, top_rx, top_ry, 245.0, 295.0)  # Back-center
    draw_wedge_loaf(img, top_cx, top_cy, top_rx, top_ry, 185.0, 235.0)  # Back-left
    draw_wedge_loaf(img, top_cx, top_cy, top_rx, top_ry, 305.0, 355.0)  # Back-right

    # 8. Central iron swivel hub & thick oak spindle finial projecting above top tray
    for y in range(10, 13):
        for x in range(12, 20):
            hd = math.hypot((x - top_cx) / 3.9, (y - 11.3) / 1.8)
            if hd <= 1.0:
                put(img, x, y, ku[0] if hd > 0.75 else (ku[5] if x < 15 else ku[3]))

    draw_spindle_segment(img, y_top=3, y_bot=10, shadow_rows=0)
    # 3/4 top circular end-grain cap of the thick oak spindle (y=1..3)
    hspan(img, 14, 17, 1, wd[0])
    put(img, 13, 2, wd[0])
    put(img, 14, 2, cd[6])
    put(img, 15, 2, cd[5])
    put(img, 16, 2, cd[5])
    put(img, 17, 2, cd[4])
    put(img, 18, 2, wd[0])
    put(img, 13, 3, wd[0])
    put(img, 14, 3, cd[5])
    put(img, 15, 3, cd[4])
    put(img, 16, 3, wd[5])
    put(img, 17, 3, wd[3])
    put(img, 18, 3, wd[0])

    # 9. Two front wedge-shaped loaves framing the empty front sector (56..124 deg)
    draw_wedge_loaf(img, top_cx, top_cy, top_rx, top_ry, 125.0, 175.0, cut_side="left_shaded")
    draw_wedge_loaf(img, top_cx, top_cy, top_rx, top_ry, 5.0, 55.0, cut_side="right_lit")

    # Emphasize the bare dark iron floor & radial boundaries of the open front sector
    for y in range(12, 17):
        for x in range(12, 20):
            dx = (x - top_cx) / top_rx
            dy = (y - top_cy) / top_ry
            r = math.hypot(dx, dy)
            ang = math.degrees(math.atan2(dy, dx)) % 360.0
            if 0.36 <= r <= 0.86 and 63.0 <= ang <= 117.0:
                c = ku[2] if x < 16 else ku[1]
                if x == 15 and 0.45 <= r <= 0.78:
                    c = ku[3]
                put(img, x, y, c)

    return img


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cave-porters-knee-basket", (48, 16), draw_cave_porters_knee_basket()),
        ("fa-dented-shield-canopy-lamp", (32, 32), draw_dented_shield_canopy_lamp()),
        ("fa-iron-ration-carousel", (32, 48), draw_iron_ration_carousel()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()