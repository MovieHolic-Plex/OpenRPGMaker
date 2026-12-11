import math
import os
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


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def build_sailors_collar():
    """32x16: Folded ivory sailor shirt with broad square navy collar and sideways short sleeves."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    crm = PAL["cream"]
    nvy = PAL["navy"]
    asp = PAL["asphalt"]

    # Soft opaque contact shadow under sleeves and folded shirt torso
    hline(img, 2, 6, 12, asp[0])
    px(img, 1, 11, asp[1])
    hline(img, 25, 29, 12, asp[0])
    px(img, 30, 11, asp[1])
    hline(img, 7, 24, 14, asp[0])
    px(img, 6, 14, asp[1])
    px(img, 25, 14, asp[1])
    px(img, 25, 13, asp[0])

    # --- Left short sleeve projecting sideways (x=1..6, y=4..11) ---
    hline(img, 3, 6, 4, crm[0])
    px(img, 2, 5, crm[0])
    vline(img, 1, 6, 10, crm[0])
    hline(img, 2, 6, 11, crm[0])

    # Top plane of left sleeve (lit from top-left + navy cuff stripe at x=3)
    hline(img, 4, 6, 5, crm[6])
    px(img, 3, 5, nvy[4])

    px(img, 2, 6, crm[5])
    px(img, 3, 6, nvy[4])
    hline(img, 4, 5, 6, crm[6])
    px(img, 6, 6, crm[5])

    px(img, 2, 7, crm[5])
    px(img, 3, 7, nvy[3])
    hline(img, 4, 5, 7, crm[5])
    px(img, 6, 7, crm[4])

    px(img, 2, 8, crm[4])
    px(img, 3, 8, nvy[3])
    hline(img, 4, 5, 8, crm[4])
    px(img, 6, 8, crm[3])

    # Front thickness of left sleeve (y=9..10)
    px(img, 2, 9, crm[3])
    px(img, 3, 9, nvy[2])
    hline(img, 4, 6, 9, crm[3])

    px(img, 2, 10, crm[2])
    px(img, 3, 10, nvy[1])
    hline(img, 4, 6, 10, crm[2])

    # --- Right short sleeve projecting sideways (x=25..30, y=4..11) ---
    hline(img, 25, 28, 4, crm[0])
    px(img, 29, 5, crm[0])
    vline(img, 30, 6, 10, crm[0])
    hline(img, 25, 29, 11, crm[0])

    # Top plane of right sleeve (shaded right + navy cuff stripe at x=28)
    hline(img, 25, 27, 5, crm[5])
    px(img, 28, 5, nvy[3])

    px(img, 25, 6, crm[4])
    hline(img, 26, 27, 6, crm[5])
    px(img, 28, 6, nvy[3])
    px(img, 29, 6, crm[4])

    px(img, 25, 7, crm[3])
    hline(img, 26, 27, 7, crm[4])
    px(img, 28, 7, nvy[2])
    px(img, 29, 7, crm[4])

    px(img, 25, 8, crm[3])
    hline(img, 26, 27, 8, crm[3])
    px(img, 28, 8, nvy[2])
    px(img, 29, 8, crm[3])

    # Front thickness of right sleeve (y=9..10)
    hline(img, 25, 27, 9, crm[2])
    px(img, 28, 9, nvy[1])
    px(img, 29, 9, crm[2])

    hline(img, 25, 27, 10, crm[1])
    px(img, 28, 10, nvy[1])
    px(img, 29, 10, crm[1])

    # --- Main folded ivory shirt torso (x=6..25, y=2..13) ---
    hline(img, 7, 24, 2, crm[0])
    vline(img, 6, 3, 12, crm[0])
    vline(img, 25, 3, 12, crm[0])
    hline(img, 7, 24, 13, crm[0])

    # Top surface of ivory shirt (shoulders flanking collar + lower top strip y=9)
    vline(img, 7, 3, 8, crm[6])
    px(img, 7, 8, crm[5])
    vline(img, 24, 3, 6, crm[4])
    vline(img, 24, 7, 8, crm[3])

    # Shirt top plane just below the spread navy collar (y=9, with soft collar shadow)
    px(img, 7, 9, crm[5])
    hline(img, 8, 14, 9, crm[3])
    hline(img, 15, 23, 9, crm[2])
    px(img, 24, 9, crm[3])

    # Front face of folded ivory shirt showing stacked cloth fold layers (y=10..12)
    # Upper folded roll crest (y=10)
    hline(img, 7, 13, 10, crm[6])
    hline(img, 14, 19, 10, crm[5])
    hline(img, 20, 24, 10, crm[4])

    # Mid horizontal fold crease separating stacked layers (y=11)
    hline(img, 7, 8, 11, crm[4])
    hline(img, 9, 15, 11, crm[2])
    hline(img, 16, 17, 11, crm[3])
    hline(img, 18, 24, 11, crm[1])

    # Bottom folded cloth layer (y=12)
    hline(img, 7, 12, 12, crm[4])
    hline(img, 13, 19, 12, crm[3])
    hline(img, 20, 24, 12, crm[2])

    # --- Broad square navy collar spread across the top (x=8..23, y=1..8) ---
    hline(img, 9, 13, 1, nvy[0])
    hline(img, 18, 22, 1, nvy[0])
    vline(img, 8, 2, 8, nvy[0])
    vline(img, 23, 2, 8, nvy[0])
    hline(img, 8, 23, 8, nvy[0])

    # Base navy shading inside the broad square collar (x=9..22, y=2..7)
    for y in range(2, 8):
        for x in range(9, 23):
            if x + y <= 14:
                c = nvy[4]
            elif x + y <= 22:
                c = nvy[3]
            elif x + y <= 27:
                c = nvy[2]
            else:
                c = nvy[1]
            px(img, x, y, c)

    # Top-left sheen & gentle cloth ripple on navy collar
    px(img, 11, 2, nvy[5])
    px(img, 12, 2, nvy[5])
    px(img, 11, 3, nvy[5])
    px(img, 17, 4, nvy[2])
    px(img, 18, 5, nvy[2])

    # Classic ivory sailor border trim stripe inset 1px inside the square collar edges
    vline(img, 10, 3, 6, crm[6])
    hline(img, 10, 14, 6, crm[6])
    hline(img, 15, 18, 6, crm[5])
    hline(img, 19, 21, 6, crm[4])
    vline(img, 21, 3, 5, crm[4])

    # Subtle V-neck opening at top center of the spread collar
    px(img, 14, 1, crm[5])
    hline(img, 15, 16, 1, crm[4])
    px(img, 17, 1, crm[3])
    px(img, 14, 2, nvy[0])
    hline(img, 15, 16, 2, crm[3])
    px(img, 17, 2, nvy[0])
    hline(img, 15, 16, 3, nvy[0])

    return img


def build_coffee_cooler():
    """32x32: Copper coffee pot sitting in an open blue ice tub with chipped white rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blu = PAL["blue"]
    wht = PAL["white"]
    stl = PAL["steel"]
    gls = PAL["glass"]
    org = PAL["orange"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the tub
    for y in range(28, 31):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.8
            dy = (y - 29.0) / 1.8
            d = dx * dx + dy * dy
            if d <= 1.0:
                px(img, x, y, asp[0] if d < 0.72 else asp[1])

    # 2. Blue ice tub front wall (tapered cylinder in 3/4 view, y=16..29)
    cx = 15.5
    for y in range(16, 30):
        t = (y - 16.0) / 11.0
        half_w = 12.2 - 2.3 * min(t, 1.0)
        for x in range(3, 29):
            dx = (x - cx) / half_w
            if abs(dx) > 1.0:
                continue
            # Curved bottom ellipse of tub
            bot_y = 26.2 + 2.8 * math.sqrt(max(0.0, 1.0 - dx * dx))
            if y > round(bot_y):
                continue
            is_left_out = abs(x - (cx - half_w)) < 0.95
            is_right_out = abs(x - (cx + half_w)) < 0.95
            is_bot_out = y >= round(bot_y)
            if is_left_out or is_right_out or is_bot_out:
                px(img, x, y, blu[0])
            else:
                # Cylindrical top-left lighting across blue tub wall
                if dx < -0.72:
                    c = blu[3]
                elif dx < -0.35:
                    c = blu[5] if y < 24 else blu[4]
                elif dx < 0.08:
                    c = blu[4]
                elif dx < 0.45:
                    c = blu[3]
                elif dx < 0.75:
                    c = blu[2]
                else:
                    c = blu[1]

                # Curved horizontal tub hoop ribs
                curve = 2.2 * math.sqrt(max(0.0, 1.0 - dx * dx))
                ry1 = round(19.6 + curve)
                ry2 = round(23.6 + curve)
                if y == ry1 or y == ry2:
                    c = blu[1] if dx > 0.1 else blu[2]
                elif y == ry1 + 1 or y == ry2 + 1:
                    c = blu[5] if dx < -0.2 else (blu[4] if dx < 0.35 else blu[2])

                px(img, x, y, c)

    # Small side tub lug handles
    vline(img, 2, 18, 20, blu[0])
    vline(img, 3, 18, 20, blu[3])
    px(img, 3, 17, blu[0])
    px(img, 3, 21, blu[0])

    vline(img, 29, 18, 20, blu[0])
    vline(img, 28, 18, 20, blu[1])
    px(img, 28, 17, blu[0])
    px(img, 28, 21, blu[0])

    # 3. Tub top opening ellipse & BACK half of chipped white rim (y=11..16)
    rim_cy = 16.0
    for y in range(11, 17):
        for x in range(3, 29):
            dx_o = (x - cx) / 12.6
            dy_o = (y - rim_cy) / 5.2
            do = dx_o * dx_o + dy_o * dy_o

            dx_i = (x - cx) / 10.4
            dy_i = (y - (rim_cy + 0.3)) / 3.6
            di = dx_i * dx_i + dy_i * dy_i

            if do <= 1.0 and di >= 1.0:
                if do > 0.85 and y <= 14:
                    px(img, x, y, blu[0])
                elif di < 1.22:
                    px(img, x, y, wht[2] if x < 16 else wht[1])
                else:
                    px(img, x, y, wht[6] if x < 15 else (wht[5] if x < 22 else wht[4]))
            elif di < 1.0:
                # Tub interior back wall & base ice bed
                if y <= 13:
                    px(img, x, y, blu[1] if x > 15 else blu[2])
                else:
                    px(img, x, y, gls[4] if (x + y) % 2 == 0 else gls[5])

    # Chip on the back-left white rim
    px(img, 5, 14, stl[1])
    px(img, 6, 14, wht[2])
    px(img, 5, 15, stl[0])

    # 4. Packed crushed ice across the open tub top plane (back & side ice chunks)
    ice_chunks = [
        (6, 15, 2, 2, True),
        (8, 14, 2, 2, False),
        (7, 17, 3, 2, True),
        (21, 14, 2, 2, False),
        (23, 15, 2, 2, True),
        (21, 17, 3, 2, False),
        (9, 16, 2, 2, False),
        (20, 16, 2, 2, True),
    ]
    for ix, iy, iw, ih, bright in ice_chunks:
        for dy in range(ih):
            for dx in range(iw):
                if dx == 0 and dy == 0:
                    c = wht[6] if bright else gls[6]
                elif dy == 0:
                    c = gls[6]
                elif dx == 0:
                    c = gls[5]
                else:
                    c = gls[3]
                px(img, ix + dx, iy + dy, c)

    # 5. Copper coffee pot sitting upright in the ice (center x=10..21, y=2..18)
    # Main tapered copper body (y=7..18)
    for y in range(7, 19):
        left_x = 11 if y <= 10 else 10
        right_x = 20 if y <= 10 else 21
        if y == 7:
            left_x, right_x = 10, 21  # upper flared lip collar
        for x in range(left_x, right_x + 1):
            if x == left_x or x == right_x:
                px(img, x, y, org[0])
            else:
                rel = (x - left_x) / float(right_x - left_x)
                if rel < 0.20:
                    c = org[3]
                elif rel < 0.42:
                    c = org[5] if y % 5 != 0 else org[4]
                elif rel < 0.62:
                    c = org[3]
                elif rel < 0.80:
                    c = org[2]
                else:
                    c = org[1]
                if y == 8:
                    # Shadow crease directly under upper collar lip
                    c = org[1] if rel > 0.5 else org[2]
                px(img, x, y, c)

    # 3/4 Top plane of domed copper coffee pot lid (y=4..7, x=10..21)
    hline(img, 12, 19, 4, org[0])
    px(img, 11, 5, org[0])
    hline(img, 12, 15, 5, org[5])
    hline(img, 16, 18, 5, org[4])
    px(img, 19, 5, org[3])
    px(img, 20, 5, org[0])

    px(img, 10, 6, org[0])
    px(img, 11, 6, org[4])
    hline(img, 12, 15, 6, org[4])
    hline(img, 16, 18, 6, org[3])
    hline(img, 19, 20, 6, org[2])
    px(img, 21, 6, org[0])

    px(img, 10, 7, org[0])
    hline(img, 11, 13, 7, org[3])
    hline(img, 14, 18, 7, org[0])  # front lid seam
    hline(img, 19, 20, 7, org[1])
    px(img, 21, 7, org[0])

    # Lid top finial knob (x=15..16, y=2..4)
    hline(img, 15, 16, 2, org[0])
    px(img, 14, 3, org[0])
    px(img, 15, 3, org[5])
    px(img, 16, 3, org[3])
    px(img, 17, 3, org[0])
    px(img, 15, 4, org[2])
    px(img, 16, 4, org[1])

    # Hooked spout rising on the LEFT above the chipped white rim (x=2..10, y=5..15)
    spout_pixels = [
        # Base joining lower pot body
        (8, 15, 0), (9, 15, 3), (10, 15, 2),
        (8, 14, 0), (9, 14, 4), (10, 14, 3),
        (7, 13, 0), (8, 13, 4), (9, 13, 3), (10, 13, 2),
        # Rising neck
        (7, 12, 0), (8, 12, 5), (9, 12, 3), (10, 12, 0),
        (6, 11, 0), (7, 11, 5), (8, 11, 3), (9, 11, 0),
        (6, 10, 0), (7, 10, 5), (8, 10, 3), (9, 10, 0),
        (5, 9, 0), (6, 9, 5), (7, 9, 3), (8, 9, 0),
        (5, 8, 0), (6, 8, 5), (7, 8, 3), (8, 8, 0),
        # Hooked gooseneck arch & downward tip
        (3, 8, 0), (2, 8, 0),
        (2, 7, 0), (3, 7, 4), (4, 7, 0), (5, 7, 2), (6, 7, 4), (7, 7, 0),
        (3, 6, 0), (4, 6, 5), (5, 6, 5), (6, 6, 3), (7, 6, 0),
        (4, 5, 0), (5, 5, 0), (6, 5, 0),
    ]
    for sx, sy, si in spout_pixels:
        px(img, sx, sy, org[si])

    # High loop handle rising on the RIGHT opposite the spout (x=21..28, y=4..15)
    # Top high arch of loop
    hline(img, 23, 26, 4, org[0])
    px(img, 22, 5, org[0])
    px(img, 23, 5, org[4])
    px(img, 24, 5, org[5])
    hline(img, 25, 26, 5, org[4])
    px(img, 27, 5, org[0])

    # Upper join & open loop window (x=22..25, y=7..12 stays open!)
    px(img, 21, 6, org[3])
    px(img, 22, 6, org[4])
    hline(img, 23, 25, 6, org[0])
    px(img, 26, 6, org[4])
    px(img, 27, 6, org[2])
    px(img, 28, 6, org[0])

    px(img, 22, 7, org[0])
    for hy in range(7, 12):
        px(img, 26, hy, org[0])
        px(img, 27, hy, org[4] if hy <= 8 else (org[3] if hy <= 10 else org[2]))
        px(img, 28, hy, org[0])

    # Lower sweep returning to pot body
    px(img, 25, 12, org[0])
    px(img, 26, 12, org[3])
    px(img, 27, 12, org[1])
    px(img, 28, 12, org[0])

    hline(img, 22, 24, 13, org[0])
    px(img, 25, 13, org[3])
    px(img, 26, 13, org[2])
    px(img, 27, 13, org[0])

    px(img, 21, 14, org[2])
    hline(img, 22, 24, 14, org[3])
    px(img, 25, 14, org[2])
    px(img, 26, 14, org[0])

    hline(img, 22, 25, 15, org[0])

    # 6. Foreground crushed ice cubes overlapping the buried lower belly of the copper pot
    fg_ice = [
        # Left-front ice facets
        (9, 17, gls[5]), (10, 17, wht[6]), (11, 17, gls[6]),
        (9, 18, gls[4]), (10, 18, gls[6]), (11, 18, gls[4]), (12, 18, wht[6]),
        # Center-front ice facets burying pot base
        (13, 18, gls[6]), (14, 17, wht[6]), (15, 17, gls[6]),
        (14, 18, gls[5]), (15, 18, gls[3]), (16, 18, wht[6]), (17, 18, gls[6]),
        (12, 19, gls[4]), (13, 19, gls[5]), (14, 19, gls[3]), (15, 19, gls[5]), (16, 19, gls[4]),
        # Right-front ice facets
        (18, 17, gls[5]), (19, 17, gls[6]),
        (18, 18, gls[3]), (19, 18, gls[5]), (20, 18, gls[4]), (21, 18, gls[3]),
        (17, 19, gls[3]), (18, 19, gls[4]), (19, 19, gls[2]),
    ]
    for ix, iy, ic in fg_ice:
        px(img, ix, iy, ic)

    # Cold shadow crease where copper pot meets ice
    px(img, 12, 17, gls[2])
    px(img, 13, 17, gls[3])
    px(img, 16, 17, gls[2])
    px(img, 17, 17, gls[2])
    px(img, 20, 17, gls[2])

    # 7. FRONT half of the chipped white rim wrapping across y=16..21
    for y in range(16, 22):
        for x in range(3, 29):
            dx_o = (x - cx) / 12.6
            dy_o = (y - rim_cy) / 5.2
            do = dx_o * dx_o + dy_o * dy_o

            dx_i = (x - cx) / 10.4
            dy_i = (y - (rim_cy + 0.3)) / 3.6
            di = dx_i * dx_i + dy_i * dy_i

            if do <= 1.0 and di >= 1.0:
                if do > 0.84 and y >= 19:
                    px(img, x, y, wht[1] if x < 18 else wht[0])
                elif di < 1.24 and y <= 19:
                    px(img, x, y, wht[5] if x < 16 else wht[4])
                else:
                    if x < 13:
                        px(img, x, y, wht[6])
                    elif x < 20:
                        px(img, x, y, wht[5])
                    else:
                        px(img, x, y, wht[4] if y < 19 else wht[3])

    # Distinct dark enamel chips on the front white rim
    # Front-left chip
    px(img, 9, 20, stl[1])
    px(img, 10, 20, stl[0])
    px(img, 11, 20, wht[2])
    px(img, 10, 19, wht[2])
    # Front-right chip
    px(img, 20, 19, stl[1])
    px(img, 21, 19, stl[0])
    px(img, 21, 20, stl[1])
    px(img, 22, 19, wht[2])

    return img


def build_whelk_chair():
    """32x32: Carved chalk-white whelk shell sideways on two oak feet, rising spiral behind teal seat."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wht = PAL["white"]
    cnc = PAL["concrete"]
    tel = PAL["teal"]
    wod = PAL["wood"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the two oak feet and shell base
    hline(img, 5, 12, 29, asp[0])
    hline(img, 6, 11, 30, asp[1])
    hline(img, 18, 25, 29, asp[0])
    hline(img, 19, 24, 30, asp[1])
    hline(img, 12, 18, 28, asp[0])
    hline(img, 13, 17, 29, asp[1])

    # 2. Two carved oak feet supporting the sideways shell (left: x=6..11, right: x=19..24)
    # Left oak foot
    rect(img, 6, 25, 11, 28, wod[0])
    hline(img, 7, 10, 25, wod[3])
    px(img, 7, 26, wod[6])
    px(img, 8, 26, wod[5])
    hline(img, 9, 10, 26, wod[4])
    px(img, 7, 27, wod[5])
    px(img, 8, 27, wod[4])
    px(img, 9, 27, wod[3])
    px(img, 10, 27, wod[2])
    px(img, 6, 26, (0, 0, 0, 0))
    px(img, 6, 25, (0, 0, 0, 0))
    px(img, 6, 27, wod[0])

    # Right oak foot
    rect(img, 19, 25, 24, 28, wod[0])
    hline(img, 20, 23, 25, wod[2])
    px(img, 20, 26, wod[5])
    px(img, 21, 26, wod[4])
    hline(img, 22, 23, 26, wod[3])
    px(img, 20, 27, wod[4])
    px(img, 21, 27, wod[3])
    px(img, 22, 27, wod[2])
    px(img, 23, 27, wod[1])
    px(img, 24, 26, (0, 0, 0, 0))
    px(img, 24, 25, (0, 0, 0, 0))
    px(img, 24, 27, wod[0])

    # Helper to draw a shaded chalk-white whorl ellipse with dark outline & suture
    def draw_whorl(cx, cy, rx, ry, suture_right=False):
        for y in range(int(cy - ry - 2), int(cy + ry + 3)):
            for x in range(int(cx - rx - 2), int(cx + rx + 3)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d = dx * dx + dy * dy
                if d <= 1.0:
                    if d > 0.78:
                        if suture_right and dx > 0.35:
                            px(img, x, y, cnc[1] if dy < 0.2 else cnc[0])
                        else:
                            px(img, x, y, cnc[0])
                    else:
                        light = -0.62 * dx - 0.78 * dy
                        if light > 0.42:
                            c = wht[6]
                        elif light > 0.12:
                            c = wht[5]
                        elif light > -0.18:
                            c = wht[4]
                        elif light > -0.45:
                            c = wht[3]
                        else:
                            c = wht[2]
                        px(img, x, y, c)

    # 3. Rising spiral behind the seat (4 stepped whorls from upper-right apex to large body whorl)
    # Whorl 4: Spire apex tip at top-right (x=25..29, y=2..7)
    draw_whorl(26.5, 5.2, 2.6, 2.5, suture_right=False)
    px(img, 29, 3, cnc[0])
    px(img, 28, 3, cnc[0])
    px(img, 28, 4, wht[5])
    px(img, 29, 4, cnc[0])

    # Whorl 3: Stepped spiral segment (x=21..26, y=3..10)
    draw_whorl(23.5, 6.8, 3.4, 3.8, suture_right=True)
    # Carved shoulder tubercle knob on Whorl 3
    px(img, 23, 4, wht[6])
    px(img, 23, 5, wht[6])
    px(img, 24, 5, wht[3])

    # Whorl 2: Larger rising spiral segment behind right side of seat (x=15..22, y=4..13)
    draw_whorl(18.6, 8.6, 4.4, 4.8, suture_right=True)
    # Carved whelk shoulder knobs & rib on Whorl 2
    px(img, 17, 5, wht[6])
    px(img, 18, 5, wht[6])
    px(img, 18, 6, wht[3])
    px(img, 20, 6, wht[6])
    px(img, 20, 7, wht[3])
    vline(img, 19, 8, 10, wht[3])

    # Whorl 1: Massive main body whorl wrapping behind seat & sideways to left siphonal arm
    draw_whorl(12.2, 13.8, 7.6, 8.0, suture_right=True)

    # Tapered left siphonal canal / curved left shell armrest (x=2..8, y=13..23)
    draw_whorl(6.2, 17.5, 4.2, 4.8, suture_right=False)
    # Sculpt tapered sideways canal point at x=2..4, y=17..21
    px(img, 2, 18, cnc[0])
    px(img, 2, 19, cnc[0])
    px(img, 3, 17, cnc[0])
    px(img, 3, 18, wht[6])
    px(img, 3, 19, wht[4])
    px(img, 3, 20, cnc[0])
    px(img, 4, 17, wht[6])
    px(img, 4, 18, wht[5])
    px(img, 4, 19, wht[3])
    px(img, 4, 20, wht[2])
    px(img, 4, 21, cnc[0])

    # Flared right outer aperture lip / right shell armrest (x=19..25, y=11..23)
    draw_whorl(21.2, 17.2, 4.2, 5.8, suture_right=False)

    # Unify main shell exterior shading & carved longitudinal whelk ribs across back dome
    for y in range(7, 14):
        for x in range(6, 17):
            dx = (x - 11.5) / 6.8
            dy = (y - 11.5) / 6.2
            if dx * dx + dy * dy < 0.72:
                light = -0.6 * dx - 0.8 * dy
                c = wht[6] if light > 0.30 else (wht[5] if light > 0.0 else wht[4])
                px(img, x, y, c)

    # Carved radial growth ribs & shoulder tubercles on Whorl 1 backrest
    rib_coords = [
        # Rib 1 (left)
        (8, 8, wht[6]), (7, 9, wht[6]), (7, 10, wht[5]),
        (9, 8, wht[3]), (8, 9, wht[3]), (8, 10, wht[3]),
        # Rib 2 (center-left)
        (11, 7, wht[6]), (11, 8, wht[6]), (10, 9, wht[6]), (10, 10, wht[5]),
        (12, 8, wht[3]), (11, 9, wht[3]), (11, 10, wht[3]),
        # Rib 3 (center-right)
        (14, 8, wht[6]), (14, 9, wht[5]), (13, 10, wht[5]),
        (15, 8, wht[3]), (15, 9, wht[3]), (14, 10, wht[3]),
    ]
    for rx_p, ry_p, rc in rib_coords:
        px(img, rx_p, ry_p, rc)

    # Re-sharpen spiral suture grooves between Whorl 1 -> 2 -> 3 -> 4 so rising spiral reads unmistakably
    suture_1_2 = [(15, 6), (16, 7), (16, 8), (17, 9), (17, 10), (17, 11)]
    for sx, sy in suture_1_2:
        px(img, sx, sy, cnc[1])
        px(img, sx + 1, sy, wht[5])

    suture_2_3 = [(20, 4), (21, 5), (21, 6), (22, 7), (22, 8), (22, 9), (22, 10)]
    for sx, sy in suture_2_3:
        px(img, sx, sy, cnc[1])
        px(img, sx + 1, sy, wht[5] if sy < 8 else wht[4])

    suture_3_4 = [(24, 3), (25, 4), (25, 5), (26, 6), (26, 7)]
    for sx, sy in suture_3_4:
        px(img, sx, sy, cnc[1])
        px(img, sx + 1, sy, wht[5] if sy < 6 else wht[3])

    # 4. Broad shell opening (aperture cavity + sculpted upper & side chalk lip framing the seat)
    # Overarching sculpted upper chalk lip edge (y=11..12, x=8..22)
    hline(img, 9, 15, 11, wht[6])
    hline(img, 16, 21, 11, wht[5])
    hline(img, 8, 14, 12, wht[4])
    hline(img, 15, 22, 12, wht[3])

    # Deep recessed inner shell cavity shadow behind & beside the teal seat (y=13..21, x=7..23)
    for y in range(13, 22):
        for x in range(7, 24):
            dx = (x - 15.0) / 8.5
            dy = (y - 17.5) / 5.2
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, tel[0] if y >= 14 else cnc[0])

    # Sculpted inner left and right aperture rim walls hugging the cavity
    vline(img, 6, 14, 20, wht[5])
    vline(img, 7, 14, 19, wht[3])
    vline(img, 23, 14, 20, wht[4])
    vline(img, 24, 14, 20, wht[3])

    # 5. Teal seat cushion tucked snugly inside the broad shell opening (x=8..22, y=14..22)
    # Top 3/4 sitting surface of the plush teal seat (y=14..18)
    hline(img, 9, 21, 14, tel[2])
    hline(img, 10, 14, 14, tel[3])

    for y in range(15, 19):
        for x in range(8, 23):
            if (x == 8 or x == 22) and y == 15:
                continue
            if x == 8 or x == 22:
                px(img, x, y, tel[0])
            else:
                if y == 18:
                    # Plump front crown roll of the seat top plane
                    c = tel[5] if x <= 15 else (tel[4] if x <= 19 else tel[3])
                elif x <= 14:
                    c = tel[5] if y <= 16 else tel[4]
                elif x <= 19:
                    c = tel[4]
                else:
                    c = tel[3]
                px(img, x, y, c)

    # Two upholstery button-tuft dimples on the top plane of the teal seat
    px(img, 12, 16, tel[2])
    px(img, 12, 17, tel[5])
    px(img, 18, 16, tel[2])
    px(img, 18, 17, tel[5])

    # Front vertical cushion bolster face (y=19..21) showing 3/4 seat depth
    for y in range(19, 22):
        for x in range(8, 23):
            if x == 8 or x == 22:
                px(img, x, y, tel[0])
            else:
                if y == 19:
                    c = tel[4] if x <= 12 else (tel[3] if x <= 18 else tel[2])
                elif y == 20:
                    c = tel[3] if x <= 11 else (tel[2] if x <= 17 else tel[1])
                else:
                    c = tel[2] if x <= 12 else tel[1]
                px(img, x, y, c)

    # Tucked lower cushion seam inside shell lip (y=22)
    hline(img, 9, 21, 22, tel[0])

    # 6. Lower chalk-white shell lip / cradle belly wrapping in front of cushion base (y=22..25)
    # Upper bevel of lower shell lip cradling the teal cushion
    hline(img, 6, 8, 22, wht[5])
    hline(img, 22, 23, 22, wht[3])

    hline(img, 7, 13, 23, wht[5])
    hline(img, 14, 19, 23, wht[4])
    hline(img, 20, 23, 23, wht[3])
    px(img, 6, 23, cnc[0])
    px(img, 24, 23, cnc[0])

    # Rounded lower chalk belly (y=24)
    px(img, 6, 24, cnc[0])
    hline(img, 7, 12, 24, wht[3])
    hline(img, 13, 18, 24, wht[2])
    hline(img, 19, 22, 24, wht[0])
    px(img, 23, 24, cnc[0])

    # Bottom outer outline of the sideways chalk shell resting on the two oak feet (y=25)
    hline(img, 7, 22, 25, cnc[0])

    return img


def validate_sprite(name, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-sailors-collar", (32, 16), build_sailors_collar()),
        ("fa-harbor-coffee-cooler", (32, 32), build_coffee_cooler()),
        ("fa-harbor-whelk-chair", (32, 32), build_whelk_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()