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
ALLOWED_RGBS = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put_px(img, x, y, color)


def draw_camp_cot():
    """fa-canvas-camp-cot: 48x32 px.
    Khaki canvas stretches between two ash rails, with a wedge pillow at the high end
    and two broad X-shaped legs visible along the near side.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    asphalt = PAL["asphalt"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    straw = PAL["straw"]
    pillow = PAL["coolwhite"]
    steel = PAL["steel"]

    # 1. Soft opaque contact shadow on ground
    hline(img, 4, 43, 27, asphalt[1])
    hline(img, 3, 44, 28, asphalt[1])
    hline(img, 4, 43, 29, asphalt[1])
    fill_rect(img, 6, 28, 41, 29, asphalt[0])
    for fx0, fx1 in [(6, 9), (18, 21), (26, 29), (38, 41)]:
        hline(img, fx0, fx1, 30, asphalt[1])
        hline(img, fx0 + 1, fx1 - 1, 29, asphalt[0])

    # 2. Shadowed rear support legs peeking under the deck for 3/4 depth
    hline(img, 7, 40, 20, wood[0])
    for bx0 in (8, 27):
        for r in range(7):
            y = 20 + r
            ca = int(round(bx0 + 1 + r * (10.0 / 6.0)))
            cb = int(round(bx0 + 11 - r * (10.0 / 6.0)))
            for cx in (cb, ca):
                put_px(img, cx - 1, y, wood[0])
                put_px(img, cx, y, wood[1])
                put_px(img, cx + 1, y, wood[0])

    # 3. Back ash rail (y = 5..8)
    hline(img, 2, 45, 5, cedar[0])
    hline(img, 2, 22, 6, cedar[6])
    hline(img, 25, 44, 6, cedar[5])
    hline(img, 2, 22, 7, cedar[4])
    hline(img, 25, 44, 7, cedar[3])
    hline(img, 2, 45, 8, cedar[1])
    vline(img, 1, 6, 7, cedar[0])
    vline(img, 46, 6, 7, cedar[0])
    put_px(img, 1, 8, cedar[0])
    put_px(img, 46, 8, cedar[0])
    # Ash wood grain accents on back rail
    for gx in (9, 16, 19):
        put_px(img, gx, 7, cedar[3])
    for gx in (29, 35, 41):
        put_px(img, gx, 7, cedar[2])
    # Metal rail ferrules and center folding hinge
    put_px(img, 2, 6, steel[5])
    put_px(img, 2, 7, steel[3])
    put_px(img, 45, 6, steel[4])
    put_px(img, 45, 7, steel[2])
    fill_rect(img, 23, 6, 24, 7, steel[4])
    hline(img, 23, 24, 7, steel[2])

    # Left & right end spreader bars between the two ash rails
    fill_rect(img, 3, 8, 4, 16, cedar[3])
    vline(img, 2, 8, 16, cedar[0])
    vline(img, 3, 9, 15, cedar[5])
    fill_rect(img, 43, 8, 44, 16, cedar[2])
    vline(img, 45, 8, 16, cedar[0])
    vline(img, 43, 9, 15, cedar[3])

    # 4. Stretched khaki canvas top plane (x = 5..42, y = 8..15)
    hline(img, 5, 42, 8, straw[0])
    for y in range(9, 16):
        for x in range(5, 43):
            if y == 9:
                c = straw[2] if x > 30 else straw[3]
            elif y in (10, 11):
                if 15 <= x <= 29 and y == 10:
                    c = straw[5]
                elif x <= 34:
                    c = straw[4]
                else:
                    c = straw[3]
            elif y in (12, 13):
                c = straw[3] if x <= 35 else straw[2]
            elif y == 14:
                c = straw[2] if x <= 37 else straw[1]
            else:
                c = straw[1]
            put_px(img, x, y, c)

    # Center canvas reinforced seam & subtle tension creases
    vline(img, 23, 9, 14, straw[2])
    vline(img, 24, 9, 14, straw[4])
    for step in range(4):
        put_px(img, 38 - step * 2, 10 + step, straw[4])
        put_px(img, 28 + step * 2, 14 - step, straw[2])
    # Stitching loops along both rails
    for sx in range(7, 42, 4):
        if sx not in (23, 24):
            put_px(img, sx, 8, straw[4])
            put_px(img, sx, 15, straw[3])
    hline(img, 23, 24, 8, steel[1])

    # 5. Wedge pillow at the high end (left end: x = 4..16, y = 3..15)
    # Cast shadow on khaki canvas right of pillow
    vline(img, 16, 9, 14, straw[1])
    vline(img, 17, 10, 14, straw[2])
    hline(img, 6, 15, 15, straw[0])

    # Sloped top plane of wedge pillow (thick on left y=3..11, sloping right to x=15)
    draw.polygon([(5, 4), (7, 3), (15, 7), (15, 13), (6, 11), (5, 10)], fill=pillow[4])
    # Bright top-left ridge highlight on wedge crest
    hline(img, 6, 8, 4, pillow[5])
    vline(img, 6, 4, 10, pillow[5])
    vline(img, 7, 4, 10, pillow[5])
    # Mid-right slope shading down toward canvas
    for x in range(11, 15):
        top_y = 5 + (x - 9) // 2
        vline(img, x, top_y, 13, pillow[3])
    vline(img, 14, 7, 13, pillow[2])

    # Triangular front face of the wedge pillow (thick on left, tapering to a point at right)
    for x in range(6, 16):
        slope_y = 11 + (x - 6) // 3
        for y in range(slope_y, 15):
            put_px(img, x, y, pillow[2] if y == slope_y else pillow[1])

    # Crisp outline around wedge pillow using its own dark shade pillow[0]
    hline(img, 6, 8, 3, pillow[0])
    put_px(img, 9, 4, pillow[0])
    put_px(img, 10, 4, pillow[0])
    put_px(img, 11, 5, pillow[0])
    put_px(img, 12, 5, pillow[0])
    put_px(img, 13, 6, pillow[0])
    put_px(img, 14, 6, pillow[0])
    vline(img, 15, 7, 14, pillow[0])
    vline(img, 5, 4, 13, pillow[0])
    put_px(img, 6, 14, pillow[0])
    hline(img, 7, 14, 14, pillow[0])
    # Seam crease separating top slope from triangular front face
    for x in range(6, 15):
        seam_y = 10 + (x - 6) // 3
        put_px(img, x, seam_y, pillow[2] if x < 11 else pillow[1])

    # 6. Near/front ash rail (x = 1..46, y = 16..19)
    hline(img, 2, 22, 16, cedar[5])
    hline(img, 25, 45, 16, cedar[4])
    hline(img, 3, 22, 17, cedar[4])
    hline(img, 25, 44, 17, cedar[3])
    hline(img, 3, 22, 18, cedar[2])
    hline(img, 25, 44, 18, cedar[1])
    hline(img, 2, 45, 19, cedar[0])
    vline(img, 1, 16, 18, cedar[0])
    vline(img, 46, 16, 18, cedar[0])
    put_px(img, 2, 16, steel[5])
    put_px(img, 2, 17, steel[4])
    put_px(img, 2, 18, steel[2])
    put_px(img, 45, 16, steel[4])
    put_px(img, 45, 17, steel[3])
    put_px(img, 45, 18, steel[1])
    # Center rail hinge & grain ticks
    fill_rect(img, 23, 16, 24, 18, steel[3])
    hline(img, 23, 24, 16, steel[5])
    hline(img, 23, 24, 18, steel[1])
    for gx in (8, 14, 20):
        put_px(img, gx, 17, cedar[3])
    for gx in (29, 36, 41):
        put_px(img, gx, 17, cedar[2])

    # Steel leg brackets under front rail
    for bx in (7, 19, 27, 39):
        hline(img, bx, bx + 1, 18, steel[2])
        hline(img, bx, bx + 1, 19, steel[0])

    # 7. Two broad X-shaped ash legs along the near side (left: x=6..21, right: x=26..41)
    for x0, light_bias in [(6, 0), (26, -1)]:
        # Back strut of the near X: top-right to bottom-left (/)
        for r in range(10):
            y = 19 + r
            cb = int(round(x0 + 13 - r * (12.0 / 9.0)))
            put_px(img, cb - 1, y, cedar[0])
            put_px(img, cb, y, cedar[3 + light_bias])
            put_px(img, cb + 1, y, cedar[2 + light_bias])
            put_px(img, cb + 2, y, cedar[0])
        hline(img, x0, x0 + 2, 29, cedar[0])

        # Front strut of the near X crossing over: top-left to bottom-right (\)
        for r in range(10):
            y = 19 + r
            ca = int(round(x0 + 1 + r * (12.0 / 9.0)))
            put_px(img, ca - 1, y, cedar[0])
            put_px(img, ca, y, cedar[5 + light_bias])
            put_px(img, ca + 1, y, cedar[3 + light_bias])
            put_px(img, ca + 2, y, cedar[0])
        hline(img, x0 + 12, x0 + 14, 29, cedar[0])
        # Restore crisp rail bottom outline at y=19 where leg meets bracket
        put_px(img, x0, 19, cedar[0])
        put_px(img, x0 + 14, 19, cedar[0])

        # Steel pivot bolt at the X intersection
        fill_rect(img, x0 + 6, 23, x0 + 8, 24, steel[2])
        put_px(img, x0 + 7, 23, steel[6])
        put_px(img, x0 + 7, 24, steel[4])

    return img


def draw_pannier_saddle():
    """fa-pannier-saddle: 32x32 px.
    A red wool pad crests the arched wooden saddle tree, and two square leather panniers
    rest on the ground with broad buckled flaps facing forward.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    asphalt = PAL["asphalt"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    yellow = PAL["yellow"]

    # 1. Contact shadow beneath left & right panniers and center arch
    hline(img, 2, 13, 30, asphalt[1])
    hline(img, 18, 29, 30, asphalt[1])
    fill_rect(img, 1, 28, 14, 29, asphalt[1])
    fill_rect(img, 17, 28, 30, 29, asphalt[1])
    fill_rect(img, 2, 28, 13, 29, asphalt[0])
    fill_rect(img, 18, 28, 29, 29, asphalt[0])
    fill_rect(img, 13, 24, 18, 27, asphalt[1])
    fill_rect(img, 14, 23, 17, 26, asphalt[0])

    # 2. Deep hollow shadow under the saddle arch + connecting leather girth strap
    fill_rect(img, 13, 11, 18, 22, asphalt[0])
    hline(img, 13, 18, 20, darkwood[0])
    hline(img, 13, 18, 21, darkwood[3])
    hline(img, 13, 18, 22, darkwood[0])
    put_px(img, 15, 21, darkwood[4])

    # 3. Two square leather panniers resting on the ground (left: x=1..13, right: x=18..30)
    def draw_one_pannier(x0, bias):
        # 3/4 Top plane lid (y = 12..16)
        hline(img, x0 + 1, x0 + 11, 12, wood[0])
        for y in range(13, 17):
            put_px(img, x0, y, wood[0])
            put_px(img, x0 + 12, y, wood[0])
            for dx in range(1, 12):
                if y == 13:
                    c = wood[6 + bias] if dx <= 7 else wood[5 + bias]
                elif y in (14, 15):
                    c = wood[5 + bias] if dx <= 8 else wood[4 + bias]
                else:
                    # Rollover lip into the broad front flap
                    c = wood[6 + bias] if dx <= 6 else wood[5 + bias]
                put_px(img, x0 + dx, y, c)

        # Square front pouch body (y = 17..28, width = 13, height = 12)
        for y in range(17, 28):
            put_px(img, x0, y, wood[0])
            put_px(img, x0 + 12, y, wood[0])
            for dx in range(1, 12):
                if y == 24:
                    c = wood[1]
                else:
                    c = wood[3 + bias] if dx <= 6 else wood[2 + bias]
                put_px(img, x0 + dx, y, c)
        hline(img, x0 + 1, x0 + 11, 28, wood[0])
        put_px(img, x0 + 1, 27, wood[1])
        put_px(img, x0 + 11, 27, wood[1])

        # Broad forward-facing flap (x0+1 .. x0+11, y = 17..23)
        for y in range(17, 23):
            for dx in range(1, 12):
                if dx in (1, 11) and y == 22:
                    put_px(img, x0 + dx, y, wood[0])
                elif dx == 1:
                    put_px(img, x0 + dx, y, wood[5 + bias])
                elif dx == 11:
                    put_px(img, x0 + dx, y, wood[2 + bias])
                else:
                    if y <= 18 and dx <= 7:
                        c = wood[5 + bias]
                    elif dx <= 8:
                        c = wood[4 + bias]
                    else:
                        c = wood[3 + bias]
                    put_px(img, x0 + dx, y, c)
        # Stitch detail & rounded flap bottom outline
        hline(img, x0 + 2, x0 + 10, 23, wood[0])
        for dx in range(3, 10, 2):
            put_px(img, x0 + dx, 22, wood[3 + bias])

        # Vertical cinch strap over top & front face
        for y in range(13, 28):
            if y == 23:
                continue
            put_px(img, x0 + 5, y, darkwood[1])
            put_px(img, x0 + 6, y, darkwood[4] if y < 22 else darkwood[3])
            put_px(img, x0 + 7, y, darkwood[2])

        # Prominent brass buckle on front flap (5x4 at x0+4..x0+8, y=21..24)
        fill_rect(img, x0 + 4, 21, x0 + 8, 24, yellow[2])
        hline(img, x0 + 4, x0 + 7, 21, yellow[5])
        vline(img, x0 + 4, 21, 23, yellow[4])
        hline(img, x0 + 5, x0 + 8, 24, yellow[1])
        vline(img, x0 + 8, 22, 24, yellow[1])
        put_px(img, x0 + 8, 24, yellow[0])
        fill_rect(img, x0 + 5, 22, x0 + 7, 23, darkwood[1])
        put_px(img, x0 + 6, 22, yellow[5])
        put_px(img, x0 + 6, 23, yellow[4])

    draw_one_pannier(1, 0)
    draw_one_pannier(18, -1)

    # 4. Red wool pad cresting the top ridge of the arched saddle tree (x = 8..23, y = 2..11)
    arch_top = {
        8: 6, 9: 5, 10: 4, 11: 3, 12: 3,
        13: 2, 14: 2, 15: 2, 16: 2, 17: 2, 18: 2,
        19: 3, 20: 3, 21: 4, 22: 5, 23: 6,
    }
    arch_bot = {
        8: 11, 9: 11, 10: 10, 11: 9, 12: 9,
        13: 8, 14: 8, 15: 8, 16: 8, 17: 8, 18: 8,
        19: 9, 20: 9, 21: 10, 22: 11, 23: 11,
    }
    for x in range(8, 24):
        yt = arch_top[x]
        yb = arch_bot[x]
        for y in range(yt, yb + 1):
            if y == yt or y == yb or x in (8, 23):
                c = red[0]
            else:
                if x <= 14 and y <= yt + 2:
                    c = red[5]
                elif x <= 17 and y <= yt + 4:
                    c = red[4] if (x + y) % 2 == 0 else red[3]
                elif x <= 20:
                    c = red[3] if (x + y) % 2 == 0 else red[2]
                else:
                    c = red[2] if y < yb - 1 else red[1]
            put_px(img, x, y, c)
    # Gold wool trim stitch along lower skirt edges of pad
    for sx, sy in [(9, 10), (10, 9), (21, 9), (22, 10)]:
        put_px(img, sx, sy, yellow[3])

    # 5. Arched wooden saddle tree (front pommel arch + sidebars resting over panniers)
    # Rear cantle wooden horn tip peeking slightly behind top-back of wool pad
    hline(img, 14, 17, 1, cedar[0])
    put_px(img, 14, 2, cedar[5])
    put_px(img, 15, 2, cedar[6])
    put_px(img, 16, 2, cedar[5])
    put_px(img, 17, 2, cedar[4])

    # Front wooden arch (inverted-U fork framing the hollow tunnel)
    arch_rows = [
        (8, [(13, 18)]),
        (9, [(11, 20)]),
        (10, [(10, 21)]),
        (11, [(9, 13), (18, 22)]),
        (12, [(9, 13), (18, 22)]),
        (13, [(8, 12), (19, 23)]),
        (14, [(8, 12), (19, 23)]),
        (15, [(8, 12), (19, 23)]),
        (16, [(9, 12), (19, 22)]),
    ]
    for y, spans in arch_rows:
        for sx0, sx1 in spans:
            for x in range(sx0, sx1 + 1):
                is_edge = (
                    x == sx0
                    or x == sx1
                    or (y == 8 and 13 <= x <= 18)
                    or (y == 9 and x in (11, 12, 19, 20))
                    or (y == 10 and x in (10, 14, 15, 16, 17, 21))
                    or y == 16
                )
                if is_edge:
                    c = cedar[0]
                elif x <= 14 and y <= 11:
                    c = cedar[6]
                elif x <= 16:
                    c = cedar[5] if x < sx1 - 1 else cedar[3]
                else:
                    c = cedar[4] if x < sx1 - 1 else cedar[2]
                put_px(img, x, y, c)

    # Rigging straps tying saddle tree sidebars to panniers + brass arch rivets
    put_px(img, 11, 11, yellow[5])
    put_px(img, 20, 11, yellow[4])
    vline(img, 10, 15, 16, darkwood[2])
    vline(img, 21, 15, 16, darkwood[1])

    return img


def snowshoe_half_width(u, l_toe=9.0, l_tail=18.2, w_max=6.3):
    if u < -l_toe or u > l_tail:
        return -1.0
    if u <= 0.0:
        ratio = u / l_toe
        return w_max * math.sqrt(max(0.0, 1.0 - ratio * ratio))
    if u <= 13.0:
        t = u / 13.0
        return w_max * (1.0 - (t ** 1.32)) + 1.55 * t
    t2 = (u - 13.0) / (l_tail - 13.0)
    return 1.55 * (1.0 - 0.55 * t2)


def draw_reed_snowshoes():
    """fa-reed-snowshoes: 32x32 px.
    Two broad willow snowshoes lie crossed on the ground, their teardrop frames
    enclosing pale reed lattice with thick brown bindings across the centers.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    asphalt = PAL["asphalt"]
    willow = PAL["floorwood"]
    reed = PAL["cream"]
    straw = PAL["straw"]
    leather = PAL["darkwood"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]

    # Snowshoe 1 (lower): broad toe upper-left -> pointed tail lower-right
    s1 = (11.0, 13.5, 0.80, 0.60)
    # Snowshoe 2 (upper, crossed over): broad toe upper-right -> pointed tail lower-left
    s2 = (20.5, 12.8, -0.80, 0.60)

    def local_uv(px, py, spec):
        cx, cy, dx, dy = spec
        rx = px - cx
        ry = py - cy
        u = rx * dx + ry * dy
        v = -rx * dy + ry * dx
        return u, v

    def classify_point(px, py, spec):
        u, v = local_uv(px, py, spec)
        w = snowshoe_half_width(u)
        if w < 0.0 or abs(v) > w:
            return None, u, v, w
        if u >= 13.0:
            return "tail", u, v, w
        if abs(v) >= w - 1.95:
            return "frame", u, v, w
        if -1.6 <= u <= 1.8 and abs(v) <= w - 0.8:
            return "binding", u, v, w
        if -4.3 <= u <= -3.1 or 3.3 <= u <= 4.5:
            return "crossbar", u, v, w
        if -3.0 < u < -1.6 and abs(v) <= 1.4:
            return "toehole", u, v, w
        return "lattice", u, v, w

    # 1. Ground contact shadow under both snowshoes (opaque dark asphalt shades)
    for y in range(32):
        for x in range(32):
            k1_a, _, _, _ = classify_point(x, y - 2, s1)
            k1_b, _, _, _ = classify_point(x, y - 3, s1)
            k2_a, _, _, _ = classify_point(x, y - 3, s2)
            k2_b, _, _, _ = classify_point(x, y - 4, s2)
            if k1_a in ("frame", "tail", "binding") or k2_a in ("frame", "tail", "binding"):
                put_px(img, x, y, asphalt[0])
            elif k1_b in ("frame", "tail") or k2_b in ("frame", "tail"):
                if img.getpixel((x, y))[3] == 0:
                    put_px(img, x, y, asphalt[1])

    def render_snowshoe(spec, extrude_px):
        # 3/4 vertical front rim thickness first
        for depth in range(extrude_px, 0, -1):
            for y in range(32):
                for x in range(32):
                    kind, u, v, w = classify_point(x, y - depth, spec)
                    if kind in ("frame", "tail"):
                        if depth == extrude_px:
                            c = leather[0] if kind == "tail" else willow[0]
                        else:
                            c = leather[2] if kind == "tail" else willow[1]
                        put_px(img, x, y, c)

        # Top plane of snowshoe
        for y in range(32):
            for x in range(32):
                kind, u, v, w = classify_point(x, y, spec)
                if kind is None:
                    continue
                light = -(x - 15.5) * 0.6 - (y - 14.0) * 0.8

                if kind == "tail":
                    if abs(v) >= w - 0.75 or u >= 17.3:
                        c = leather[0]
                    elif int(round(u)) % 2 == 0:
                        c = leather[4] if light > -2 else leather[3]
                    else:
                        c = willow[3] if light > -2 else willow[2]
                    put_px(img, x, y, c)

                elif kind == "frame":
                    if abs(v) >= w - 0.82:
                        c = willow[0]
                    else:
                        if light > 3.5:
                            c = willow[5]
                        elif light > -2.5:
                            c = willow[4]
                        elif light > -8.0:
                            c = willow[3]
                        else:
                            c = willow[2]
                    put_px(img, x, y, c)

                elif kind == "crossbar":
                    c = willow[3] if light > -2.0 else willow[2]
                    if abs(u + 3.7) > 0.45 or abs(u - 3.9) > 0.45:
                        c = willow[1]
                    put_px(img, x, y, c)

                elif kind == "toehole":
                    put_px(img, x, y, asphalt[0])

                elif kind == "lattice":
                    if abs(v) >= w - 2.6:
                        c = straw[1]
                    elif (x + y) % 2 == 0:
                        if light > 2.5:
                            c = reed[6] if (x - y) % 4 == 0 else reed[5]
                        elif light > -4.0:
                            c = reed[5] if (x - y) % 4 == 0 else reed[4]
                        else:
                            c = reed[4] if (x - y) % 4 == 0 else reed[3]
                    else:
                        c = reed[2] if light > -1.0 else reed[1]
                    put_px(img, x, y, c)

                elif kind == "binding":
                    if u < -1.0 or u > 1.25 or abs(v) >= w - 1.2:
                        c = leather[0]
                    elif u < -0.2:
                        c = wood[4] if light > -2.0 else leather[4]
                    else:
                        c = leather[3] if light > -4.0 else leather[2]
                    put_px(img, x, y, c)

        # Raised 3D arched leather boot-cuff & heel loop across center
        cx, cy, dx, dy = spec
        bx = int(round(cx - 0.2 * dx))
        by = int(round(cy - 0.2 * dy))
        # Arched 3D leather cuff rising 2px above the center strap
        fill_rect(img, bx - 2, by - 3, bx + 2, by + 1, leather[0])
        fill_rect(img, bx - 1, by - 2, bx + 1, by, leather[4])
        hline(img, bx - 1, bx, by - 2, wood[5])
        put_px(img, bx + 1, by, leather[2])
        # Boot-toe opening & brass buckle dot
        put_px(img, bx - (1 if dx > 0 else -1), by - 1, leather[1])
        put_px(img, bx, by - 1, yellow[4])

    # 2. Render lower snowshoe
    render_snowshoe(s1, extrude_px=2)

    # 3. Cast palette-locked drop shadow from upper snowshoe onto lower snowshoe
    darken_map = {
        reed[6]: reed[2],
        reed[5]: reed[1],
        reed[4]: reed[1],
        reed[3]: reed[0],
        reed[2]: straw[0],
        reed[1]: straw[0],
        straw[1]: straw[0],
        willow[5]: willow[2],
        willow[4]: willow[1],
        willow[3]: willow[1],
        willow[2]: willow[0],
    }
    for y in range(32):
        for x in range(32):
            cur = img.getpixel((x, y))
            if cur[3] == 255:
                k_above, _, _, _ = classify_point(x, y - 2, s2)
                k_here, _, _, _ = classify_point(x, y - 1, s2)
                if k_above is not None or k_here is not None:
                    if cur in darken_map:
                        put_px(img, x, y, darken_map[cur])

    # 4. Render upper crossed snowshoe
    render_snowshoe(s2, extrude_px=2)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-canvas-camp-cot", (48, 32), draw_camp_cot()),
        ("fa-pannier-saddle", (32, 32), draw_pannier_saddle()),
        ("fa-reed-snowshoes", (32, 32), draw_reed_snowshoes()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()